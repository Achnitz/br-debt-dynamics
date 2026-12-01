import numpy as np
import pandas as pd
import pytest

from br_debt.data import (
    DataValidationError,
    build_panel,
    fetch_metadata,
    to_monthly,
    validate_series,
)
from br_debt.series import SERIES

RAW_KEYS = list(SERIES)


# --- series dictionary ------------------------------------------------------ #


def test_series_codes_are_unique_and_keys_consistent():
    codes = [s.code for s in SERIES.values()]
    assert len(codes) == len(set(codes))
    assert all(k == s.key for k, s in SERIES.items())


# --- signs ------------------------------------------------------------------ #


def test_primary_balance_is_sign_flipped_nfsp(panel):
    pd.testing.assert_series_equal(
        panel["primary_balance"], -panel["primary_nfsp"], check_names=False
    )


def test_primary_surplus_2021_2022_is_positive(panel):
    # Brazil ran consolidated primary surpluses in 2021 (0.7% GDP) and 2022 (1.3% GDP).
    assert panel.loc["2021-12-01", "primary_balance"] > 0
    assert (panel.loc["2022-01":"2022-12", "primary_balance"] > 0).all()


def test_primary_deficit_2020_is_negative(panel):
    # Pandemic year: large primary deficit.
    assert panel.loc["2020-12-01", "primary_balance"] < -5


def test_interest_identity_and_sign(panel):
    expected = panel["nominal_nfsp"] - panel["primary_nfsp"]
    pd.testing.assert_series_equal(panel["interest_12m"], expected, check_names=False)
    # Net nominal interest on public debt has been strictly positive throughout.
    assert (panel["interest_12m"].dropna() > 0).all()


# --- calendar / alignment --------------------------------------------------- #


def test_panel_index_is_contiguous_monthly(panel):
    idx = panel.index
    assert isinstance(idx, pd.DatetimeIndex)
    assert idx.is_unique and idx.is_monotonic_increasing
    assert (idx.day == 1).all()
    expected = pd.date_range(idx[0], idx[-1], freq="MS")
    assert idx.equals(expected)


@pytest.mark.parametrize("key", RAW_KEYS)
def test_no_internal_gaps_in_each_series(panel, key):
    x = panel[key]
    first, last = x.first_valid_index(), x.last_valid_index()
    assert x.loc[first:last].notna().all(), f"{key} has missing months inside its span"


def test_all_series_cover_the_sample_window(panel):
    # Every series starts before 2015, so the sample should have no NaN at all.
    assert panel[RAW_KEYS].notna().all().all()


def test_derived_columns_share_index_with_inputs(panel):
    both = panel[["primary_nfsp", "nominal_nfsp"]].notna().all(axis=1)
    assert (panel["interest_12m"].notna() == both).all()


# --- validation and transforms (synthetic) ---------------------------------- #


def _monthly(values, start="2020-01-01", key="dlsp"):
    idx = pd.date_range(start, periods=len(values), freq="MS", name="date")
    return pd.Series(np.asarray(values, dtype=float), index=idx, name=key)


def test_validate_rejects_missing_month():
    x = _monthly([1, 2, 3, 4]).drop(pd.Timestamp("2020-03-01"))
    with pytest.raises(DataValidationError, match="missing month"):
        validate_series(x, SERIES["dlsp"])


def test_validate_rejects_non_month_start():
    x = _monthly([1, 2, 3])
    x.index = x.index + pd.Timedelta(days=14)
    with pytest.raises(DataValidationError, match="month-start"):
        validate_series(x, SERIES["dlsp"])


def test_validate_accepts_clean_series():
    validate_series(_monthly([1, 2, 3]), SERIES["dlsp"])


def test_daily_series_reduced_to_last_value_of_month():
    idx = pd.to_datetime(["2024-01-05", "2024-01-31", "2024-02-01", "2024-02-20"])
    daily = pd.Series([11.75, 11.25, 11.25, 10.75], index=idx)
    m = to_monthly(daily, SERIES["selic"])
    assert m.index.tolist() == [pd.Timestamp("2024-01-01"), pd.Timestamp("2024-02-01")]
    assert m.tolist() == [11.25, 10.75]


def test_build_panel_drops_months_only_covered_by_daily_series():
    raw = {k: _monthly([1.0, 2.0, 3.0], key=k) for k in RAW_KEYS if k != "selic"}
    raw["selic"] = _monthly([10.0, 10.0, 10.0, 10.0], key="selic")  # one extra month
    p = build_panel(raw)
    assert p.index[-1] == pd.Timestamp("2020-03-01")
    assert p.index.freqstr == "MS"


# --- live metadata check (opt-in: pytest -m network) ------------------------ #


@pytest.mark.network
def test_official_names_match_series_dictionary():
    meta = fetch_metadata()
    assert meta["name_matches"].all(), meta.loc[~meta["name_matches"], "name"].to_dict()
