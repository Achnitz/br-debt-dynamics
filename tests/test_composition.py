import pandas as pd
import pytest

from br_debt.composition import SHARES, available, composition, selic_exposure
from br_debt.international import COUNTRIES, load, snapshot


def test_sample_has_composition(panel):
    assert available(panel)


def test_shares_add_up_to_100(panel):
    comp = composition(panel)
    assert list(comp.columns) == SHARES
    assert comp.sum(axis=1).to_numpy() == pytest.approx(100, abs=1e-9)
    assert (comp >= 0).all().all()


def test_known_values_dec_2024(panel):
    comp = composition(panel).loc["2024-12-01"]
    # Tesouro RMD, dez/2024: LFT ~48%, prefixados ~23%, IPCA ~27%.
    assert comp["selic"] == pytest.approx(48.5, abs=0.1)
    assert comp["ipca"] == pytest.approx(27.0, abs=0.5)
    assert comp["other"] < 3


def test_selic_exposure_units(panel):
    exp = selic_exposure(panel).loc["2024-12-01"]
    assert 50 < exp["market"] < 70  # DPMFi em mercado, % of GDP
    assert exp["per_pp"] == pytest.approx(exp["selic"] / 100)
    assert 0.2 < exp["per_pp"] < 0.4


def test_missing_columns_disable_composition(panel):
    assert not available(panel.drop(columns=["dpmf_ntnb"]))


def test_imf_snapshot_shape_and_identity():
    raw = load()
    snap = snapshot(raw)
    assert set(snap.index) == set(COUNTRIES)
    assert not snap[["debt", "debt_h", "primary", "interest", "growth"]].isna().any().any()
    w = raw.set_index(["indicator", "iso3"])
    bra = snap.loc["BRA"]
    assert bra["interest"] == pytest.approx(
        w.loc[("GGXONLB_G01_GDP_PT", "BRA"), "2026"] - w.loc[("GGXCNL_G01_GDP_PT", "BRA"), "2026"]
    )
    assert bra["change"] == pytest.approx(bra["debt_h"] - bra["debt"])
    # Brazil has the largest interest bill of the group in the Oct/2026 vintage.
    assert snap["interest"].idxmax() == "BRA"


def test_imf_csv_is_well_formed():
    raw = load()
    assert list(raw.columns[:2]) == ["indicator", "iso3"]
    assert raw.groupby("indicator").size().eq(len(COUNTRIES)).all()
    assert isinstance(raw, pd.DataFrame)
