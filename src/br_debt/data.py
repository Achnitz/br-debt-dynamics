"""Download, validation and parquet cache of the SGS series.

Usage::

    python -m br_debt.data --metadata   # print the official SGS metadata table
    python -m br_debt.data --refresh    # download everything and rebuild the cache

In code, :func:`load_panel` returns the monthly panel (from cache when
available) with the raw series plus the sign-corrected derived variables:

* ``primary_balance = -primary_nfsp``  (% GDP, 12m; positive = surplus)
* ``interest_12m = nominal_nfsp - primary_nfsp``  (% GDP, 12m; nominal interest)
"""

from __future__ import annotations

import argparse
import html
import json
import re
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from .series import SERIES, SGSSeries

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
META_FILE = "metadata.json"
SAMPLE_FILE = "sample.parquet"
MONTHLY = "MS"  # SGS stamps monthly observations on the first day of the month

DERIVED = ["primary_balance", "interest_12m"]


class DataValidationError(ValueError):
    """Raised when a downloaded series fails a structural check."""


# --------------------------------------------------------------------------- #
# Metadata
# --------------------------------------------------------------------------- #

_CKAN = "https://dadosabertos.bcb.gov.br/api/3/action/package_search"
_SGS_PAGE = (
    "https://www3.bcb.gov.br/sgspub/consultarvalores/consultarValoresSeries.do"
    "?method=consultarGraficoPorId&hdOidSeriesSelecionadas={code}"
)
_FREQ = {"M": "mensal", "D": "diária", "A": "anual", "T": "trimestral"}


def _http_get(url: str, timeout: int = 40) -> bytes:
    req = urllib.request.Request(
        url, headers={"Accept-Language": "pt-BR", "User-Agent": "br-debt-dynamics"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def _metadata_ckan(code: int) -> dict | None:
    q = urllib.parse.urlencode({"fq": f"codigo_sgs:{code}", "rows": 5})
    payload = json.loads(_http_get(f"{_CKAN}?{q}"))
    for pkg in payload["result"]["results"]:
        if str(pkg.get("codigo_sgs")) == str(code):
            return {
                "name": pkg["title"],
                "unit": pkg.get("unidade_medida"),
                "frequency": (pkg.get("periodicidade") or "").lower(),
                "start": pkg.get("inicio_periodo"),
                "source": "dadosabertos",
            }
    return None


def _metadata_sgs_page(code: int) -> dict | None:
    raw = _http_get(_SGS_PAGE.format(code=code)).decode("latin-1")
    text = re.sub(r"<script.*?</script>|<style.*?</style>", "", raw, flags=re.S)
    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", text)))
    # Row layout: <code> <name> <unit> <freq letter> <dd/mm/yyyy> <last value>
    m = re.search(
        rf"\b{code} (.+?) ((?:R\$|Var\.|%|Percentual|Índice|Unidade).*?) ([MDAT]) (\d{{2}}/\d{{2}}/\d{{4}})",
        text,
    )
    if not m:
        return None
    name, unit, freq, start = m.groups()
    return {
        "name": name.strip(),
        "unit": unit.strip(),
        "frequency": _FREQ.get(freq, freq),
        "start": start,
        "source": "sgs",
    }


def fetch_metadata(series: dict[str, SGSSeries] = SERIES) -> pd.DataFrame:
    """Query the official metadata of each SGS code.

    Tries the BCB open-data catalogue (CKAN) first and falls back to the SGS
    public query page for codes not catalogued there. The ``name_matches``
    column compares the official name with the one recorded in
    :mod:`br_debt.series`.
    """
    rows = []
    for key, s in series.items():
        meta = None
        for getter in (_metadata_ckan, _metadata_sgs_page):
            try:
                meta = getter(s.code)
            except Exception:  # network / parsing: try next source
                meta = None
            if meta:
                break
        meta = meta or {"name": None, "unit": None, "frequency": None, "start": None, "source": None}
        rows.append(
            {
                "key": key,
                "code": s.code,
                **meta,
                "name_matches": meta["name"] is not None
                and _norm(meta["name"]) == _norm(s.official_name),
            }
        )
    return pd.DataFrame(rows).set_index("key")


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().casefold()


# --------------------------------------------------------------------------- #
# Download and validation
# --------------------------------------------------------------------------- #


def download_series(s: SGSSeries, start: str = "1980-01-01") -> pd.Series:
    """Download one SGS series and return it on a monthly (month-start) index."""
    from bcb import sgs  # imported lazily so the cache works offline

    df = sgs.get({s.key: s.code}, start=start)
    return to_monthly(df[s.key], s)


def to_monthly(x: pd.Series, s: SGSSeries) -> pd.Series:
    x = pd.to_numeric(x, errors="coerce").dropna().sort_index()
    x.index = pd.DatetimeIndex(x.index).as_unit("ns")
    if s.transform == "monthly_last":
        x = x.resample(MONTHLY).last().dropna()
    elif s.transform != "level":
        raise ValueError(f"unknown transform {s.transform!r}")
    x.index = x.index.to_period("M").to_timestamp(how="start")
    x.index.name = "date"
    x.name = s.key
    return x.astype("float64")


def validate_series(x: pd.Series, s: SGSSeries) -> None:
    """Structural checks: monthly month-start index, unique, sorted, no gaps, finite."""
    if x.empty:
        raise DataValidationError(f"{s.key} ({s.code}): empty series")
    idx = x.index
    if not isinstance(idx, pd.DatetimeIndex):
        raise DataValidationError(f"{s.key}: index is not a DatetimeIndex")
    if not idx.is_unique or not idx.is_monotonic_increasing:
        raise DataValidationError(f"{s.key}: index not unique/sorted")
    if not (idx.day == 1).all():
        raise DataValidationError(f"{s.key}: dates are not month-start")
    expected = pd.date_range(idx[0], idx[-1], freq=MONTHLY)
    missing = expected.difference(idx)
    if len(missing):
        raise DataValidationError(
            f"{s.key} ({s.code}): {len(missing)} missing month(s), e.g. {missing[:3].strftime('%Y-%m').tolist()}"
        )
    if not pd.api.types.is_float_dtype(x) or x.isna().any():
        raise DataValidationError(f"{s.key}: non-numeric or missing values")


# --------------------------------------------------------------------------- #
# Panel
# --------------------------------------------------------------------------- #


def build_panel(raw: dict[str, pd.Series]) -> pd.DataFrame:
    """Align all series on one monthly index and add sign-corrected variables.

    Months after the last observation of every *monthly* series are dropped
    (a daily series such as the Selic is already observed in the current,
    not yet published, month).
    """
    panel = pd.concat(raw, axis=1, sort=True)
    full = pd.date_range(panel.index[0], panel.index[-1], freq=MONTHLY, name="date")
    panel = panel.reindex(full)

    monthly_keys = [k for k in raw if SERIES[k].frequency == "monthly"]
    last_monthly = max(raw[k].index[-1] for k in monthly_keys)
    panel = panel.loc[:last_monthly]

    # NFSP: positive = deficit. Flip so that primary_balance > 0 is a surplus.
    panel["primary_balance"] = -panel["primary_nfsp"]
    # Nominal NFSP = interest - primary balance  =>  interest = nominal - primary NFSP
    panel["interest_12m"] = panel["nominal_nfsp"] - panel["primary_nfsp"]
    panel.index.freq = MONTHLY
    return panel


# --------------------------------------------------------------------------- #
# Cache
# --------------------------------------------------------------------------- #


def _series_path(data_dir: Path, key: str) -> Path:
    return data_dir / f"sgs_{key}.parquet"


def refresh(data_dir: Path = DATA_DIR) -> pd.DataFrame:
    """Download every series, validate it, overwrite the cache and return the panel."""
    data_dir.mkdir(parents=True, exist_ok=True)
    raw: dict[str, pd.Series] = {}
    for key, s in SERIES.items():
        x = download_series(s)
        validate_series(x, s)
        raw[key] = x

    for key, x in raw.items():
        x.to_frame().to_parquet(_series_path(data_dir, key))

    meta = {
        "last_updated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "series": {
            key: {
                "code": SERIES[key].code,
                "first": x.index[0].strftime("%Y-%m"),
                "last": x.index[-1].strftime("%Y-%m"),
                "n_obs": int(x.size),
            }
            for key, x in raw.items()
        },
    }
    (data_dir / META_FILE).write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return build_panel(raw)


def load_raw(data_dir: Path = DATA_DIR) -> dict[str, pd.Series]:
    """Read the cached series. Raises FileNotFoundError if any is missing."""
    raw = {}
    for key, s in SERIES.items():
        x = pd.read_parquet(_series_path(data_dir, key))[key]
        validate_series(x, s)
        raw[key] = x
    return raw


def load_panel(data_dir: Path = DATA_DIR, force_refresh: bool = False) -> pd.DataFrame:
    """Monthly panel from the cache, downloading first if the cache is missing."""
    if force_refresh:
        return refresh(data_dir)
    try:
        return build_panel(load_raw(data_dir))
    except FileNotFoundError:
        return refresh(data_dir)


def load_sample(data_dir: Path = DATA_DIR) -> pd.DataFrame:
    """Small committed panel extract, used by the tests and as an offline fallback."""
    panel = pd.read_parquet(data_dir / SAMPLE_FILE)
    panel.index.freq = MONTHLY
    return panel


def write_sample(
    panel: pd.DataFrame, start: str = "2015-01", end: str = "2024-12", data_dir: Path = DATA_DIR
) -> Path:
    path = data_dir / SAMPLE_FILE
    panel.loc[start:end].to_parquet(path)
    return path


def last_updated(data_dir: Path = DATA_DIR) -> datetime | None:
    """Timestamp (UTC) of the last :func:`refresh`, or None if never refreshed."""
    try:
        meta = json.loads((data_dir / META_FILE).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    return datetime.fromisoformat(meta["last_updated"])


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--metadata", action="store_true", help="print official SGS metadata")
    p.add_argument("--refresh", action="store_true", help="download and rebuild the cache")
    p.add_argument("--sample", action="store_true", help="also rewrite data/sample.parquet")
    args = p.parse_args(argv)

    if args.metadata:
        meta = fetch_metadata()
        with pd.option_context("display.max_colwidth", 120, "display.width", 250):
            print(meta.drop(columns="source").to_string())
        bad = meta.index[~meta["name_matches"]].tolist()
        if bad:
            raise SystemExit(f"Official name does not match series.py for: {bad}")
    if args.refresh:
        panel = refresh()
        print(f"Cache rebuilt in {DATA_DIR} at {last_updated()}: {panel.shape}")
        if args.sample:
            print(f"Sample written to {write_sample(panel)}")


if __name__ == "__main__":
    main()
