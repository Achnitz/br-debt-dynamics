"""Brazil against emerging-market and selected advanced peers (IMF data).

The comparison uses the IMF DataMapper API, October 2026 vintage:

* ``G_XWDG_G01_GDP_PT``: general government gross debt, % of GDP (Fiscal Monitor);
* ``GGXONLB_G01_GDP_PT``: general government primary balance, % of GDP (Fiscal Monitor);
* ``GGXCNL_G01_GDP_PT``: general government overall balance, % of GDP (Fiscal Monitor);
* ``NGDP_RPCH``: real GDP growth, % (WEO).

Interest paid is derived as primary balance minus overall balance. The IMF
gross-debt concept for Brazil includes the central bank's repo operations, so
it is higher than the DBGG published by the BCB.

The snapshot is committed in ``data/imf_peers.csv``; rebuild it with
``python -m br_debt.international --refresh`` (needs network access to imf.org).
"""

from __future__ import annotations

import argparse
import json
import urllib.request
from pathlib import Path

import pandas as pd

DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "imf_peers.csv"
VINTAGE = "FMI, Fiscal Monitor e WEO, out/2026"
VINTAGE_EN = "IMF, Fiscal Monitor and WEO, Oct 2026"
API = "https://www.imf.org/external/datamapper/api/v1"
INDICATORS = {
    "debt": "G_XWDG_G01_GDP_PT",
    "primary": "GGXONLB_G01_GDP_PT",
    "overall": "GGXCNL_G01_GDP_PT",
    "growth": "NGDP_RPCH",
}
YEARS = list(range(2026, 2032))

# ISO3 -> (pt, en, group). Group "em" = emerging, "adv" = advanced reference.
COUNTRIES: dict[str, tuple[str, str, str]] = {
    "BRA": ("Brasil", "Brazil", "em"),
    "MEX": ("México", "Mexico", "em"),
    "COL": ("Colômbia", "Colombia", "em"),
    "CHL": ("Chile", "Chile", "em"),
    "PER": ("Peru", "Peru", "em"),
    "ZAF": ("África do Sul", "South Africa", "em"),
    "IND": ("Índia", "India", "em"),
    "IDN": ("Indonésia", "Indonesia", "em"),
    "TUR": ("Turquia", "Türkiye", "em"),
    "CHN": ("China", "China", "em"),
    "HUN": ("Hungria", "Hungary", "em"),
    "POL": ("Polônia", "Poland", "em"),
    "USA": ("EUA", "United States", "adv"),
    "ITA": ("Itália", "Italy", "adv"),
}


def load(path: Path = DATA_FILE) -> pd.DataFrame:
    """Long table (indicator, iso3, year columns) as committed."""
    return pd.read_csv(path)


def snapshot(raw: pd.DataFrame | None = None, year: int = 2026, horizon: int = 2031) -> pd.DataFrame:
    """One row per country with the variables the app plots.

    Columns: ``debt`` (year), ``debt_h`` (horizon), ``change`` (pp),
    ``primary``, ``interest`` (= primary − overall), ``growth`` (average
    ``year``…``horizon``), ``group``. Indexed by ISO3.
    """
    raw = load() if raw is None else raw
    w = raw.set_index(["indicator", "iso3"])
    y, h = str(year), str(horizon)
    span = [str(t) for t in range(year, horizon + 1)]

    def get(key: str, col: str) -> pd.Series:
        return w.loc[INDICATORS[key], col]

    out = pd.DataFrame(
        {
            "debt": get("debt", y),
            "debt_h": get("debt", h),
            "primary": get("primary", y),
            "interest": get("primary", y) - get("overall", y),
            "growth": w.loc[INDICATORS["growth"], span].mean(axis=1),
        }
    )
    out["change"] = out["debt_h"] - out["debt"]
    out["group"] = [COUNTRIES[c][2] for c in out.index]
    return out


def name(iso3: str, lang: str = "pt") -> str:
    pt, en, _ = COUNTRIES[iso3]
    return pt if lang == "pt" else en


def refresh(path: Path = DATA_FILE) -> pd.DataFrame:
    """Download the indicators for :data:`COUNTRIES` and overwrite the CSV."""
    rows = []
    periods = ",".join(map(str, YEARS))
    for code in INDICATORS.values():
        url = f"{API}/{code}/{'/'.join(COUNTRIES)}?periods={periods}"
        req = urllib.request.Request(url, headers={"User-Agent": "br-debt-dynamics"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            values = json.loads(resp.read())["values"][code]
        for iso in COUNTRIES:
            v = values.get(iso, {})
            rows.append([code, iso, *[v.get(str(t)) for t in YEARS]])
    df = pd.DataFrame(rows, columns=["indicator", "iso3", *map(str, YEARS)])
    df.to_csv(path, index=False, float_format="%.2f")
    return df


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="IMF peer comparison data")
    p.add_argument("--refresh", action="store_true", help="download and rewrite data/imf_peers.csv")
    if p.parse_args().refresh:
        print(refresh())
