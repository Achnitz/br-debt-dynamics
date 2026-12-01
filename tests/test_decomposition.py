import numpy as np
import pandas as pd
import pytest

from br_debt.debt import build_indicators, real_growth, real_rate
from br_debt.decomposition import COMPONENTS, decompose


def _synthetic(years=8, sfa=None, seed=1):
    """December-only indicator panel whose debt follows the identity exactly (+ optional sfa)."""
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2010-12-01", periods=years, freq="12MS")
    i = rng.uniform(0.06, 0.15, years)
    gamma = rng.uniform(0.02, 0.14, years)
    pi = rng.uniform(0.02, 0.08, years)
    pb = rng.uniform(-0.03, 0.03, years)
    extra = np.zeros(years) if sfa is None else np.asarray(sfa, dtype=float)
    d = np.empty(years)
    d[0] = 0.6
    for t in range(1, years):
        d[t] = d[t - 1] * (1 + i[t]) / (1 + gamma[t]) - pb[t] + extra[t]
    return pd.DataFrame(
        {"d_net": d, "d_gross": d + 0.2, "pb": pb, "i": i, "gamma": gamma, "pi": pi,
         "r": real_rate(i, pi), "g": real_growth(gamma, pi)},
        index=idx,
    )


def test_components_sum_to_change():
    dec = decompose(_synthetic())
    np.testing.assert_allclose(dec[COMPONENTS].sum(axis=1), dec["delta"], atol=1e-14)


def test_residual_is_zero_when_identity_holds():
    dec = decompose(_synthetic())
    np.testing.assert_allclose(dec["sfa"], 0.0, atol=1e-12)
    assert len(dec) == 7  # first year has no d_prev


def test_residual_recovers_injected_stock_flow_adjustment():
    shock = [0, 0.01, 0, -0.02, 0, 0, 0.005, 0]
    dec = decompose(_synthetic(sfa=shock))
    np.testing.assert_allclose(dec["sfa"].to_numpy(), shock[1:], atol=1e-12)


def test_real_and_nominal_splits_share_total_and_residual():
    ind = _synthetic(sfa=[0, 0.01, 0, -0.02, 0, 0, 0.005, 0])
    real, nom = decompose(ind, split="real"), decompose(ind, split="nominal")
    np.testing.assert_allclose(
        real["interest"] + real["growth"], nom["interest"] + nom["growth"], atol=1e-12
    )
    np.testing.assert_allclose(real["sfa"], nom["sfa"], atol=1e-12)
    # with positive inflation the nominal split is larger on both sides
    assert (nom["interest"] > real["interest"]).all()
    assert (nom["growth"] < real["growth"]).all()


def test_gap_in_years_is_not_bridged():
    ind = _synthetic().drop(pd.Timestamp("2013-12-01"))
    years = decompose(ind).index.tolist()
    assert 2013 not in years and 2014 not in years  # 2014 has no Dec-2013 stock


def test_on_data_sample(panel):
    dec = decompose(build_indicators(panel))
    assert dec.index.min() == 2016 and dec.index.max() == 2024
    # 2020: the primary deficit (9.2% of GDP) pushed debt up
    assert dec.loc[2020, "primary"] == pytest.approx(0.092, abs=0.002)
    np.testing.assert_allclose(dec[COMPONENTS].sum(axis=1), dec["delta"], atol=1e-12)
