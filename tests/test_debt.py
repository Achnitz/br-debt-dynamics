import numpy as np
import pandas as pd
import pytest

from br_debt.debt import (
    build_indicators,
    deflate,
    growth_adjusted_factor,
    implicit_nominal_rate,
    inflation_12m,
    nominal_gdp_growth,
    primary_gap,
    real_growth,
    real_rate,
    stabilizing_primary,
)

rng = np.random.default_rng(42)


# --- identities ------------------------------------------------------------- #


@pytest.mark.parametrize("d", [0.3, 0.7, 1.2])
@pytest.mark.parametrize("x", [-0.02, 0.0, 0.04, 0.11])
def test_stabilizing_primary_is_zero_when_r_equals_g(d, x):
    assert stabilizing_primary(d, x, x) == pytest.approx(0.0, abs=1e-15)


def test_stabilizing_primary_sign_follows_r_minus_g():
    assert stabilizing_primary(0.7, 0.06, 0.02) > 0
    assert stabilizing_primary(0.7, 0.01, 0.03) < 0


def test_stabilizing_primary_holds_ratio_constant_one_step():
    d, r, g = 0.7, 0.065, 0.021
    pb = stabilizing_primary(d, r, g)
    assert d * growth_adjusted_factor(r, g) - pb == pytest.approx(d, abs=1e-12)


def test_nominal_real_equivalence_with_common_deflator():
    i = rng.uniform(0.0, 0.20, 1000)
    gamma = rng.uniform(-0.05, 0.20, 1000)
    pi = rng.uniform(-0.01, 0.15, 1000)
    r, g = real_rate(i, pi), real_growth(gamma, pi)
    np.testing.assert_allclose((1 + i) / (1 + gamma), (1 + r) / (1 + g), rtol=0, atol=1e-12)
    # hence the stabilising primary is identical in nominal and real terms
    np.testing.assert_allclose(
        stabilizing_primary(0.7, i, gamma), stabilizing_primary(0.7, r, g), atol=1e-12
    )
    assert (np.sign(i - gamma) == np.sign(r - g)).all()


def test_deflate_simple_case():
    assert deflate(0.10, 0.10) == pytest.approx(0.0)
    assert deflate(0.155, 0.05) == pytest.approx(0.10)


def test_primary_gap_positive_means_missing_effort():
    assert primary_gap(0.02, -0.005) == pytest.approx(0.025)


# --- series constructions --------------------------------------------------- #


def _ms(values, start="2020-01-01"):
    idx = pd.date_range(start, periods=len(values), freq="MS")
    return pd.Series(np.asarray(values, dtype=float), index=idx)


def test_implicit_rate_uses_previous_12_month_average():
    debt = _ms(np.arange(1, 26))  # d = 1, 2, ..., 25
    interest = _ms(np.full(25, 1.3))
    i = implicit_nominal_rate(interest, debt)
    assert i.iloc[:12].isna().all()
    # at position 12 the window is d_0..d_11 = 1..12, mean 6.5
    assert i.iloc[12] == pytest.approx(1.3 / 6.5)
    assert i.iloc[24] == pytest.approx(1.3 / np.mean(np.arange(13, 25)))


def test_nominal_gdp_growth_is_year_on_year():
    gdp = _ms(100 * 1.01 ** np.arange(30))  # 1% a month
    gamma = nominal_gdp_growth(gdp)
    assert gamma.iloc[:12].isna().all()
    assert gamma.dropna().to_numpy() == pytest.approx(1.01**12 - 1)


def test_inflation_12m_compounds_monthly_rates():
    ipca = _ms(np.full(24, 0.5))
    pi = inflation_12m(ipca)
    assert pi.iloc[11] == pytest.approx(1.005**12 - 1)
    assert pi.iloc[:11].isna().all()


# --- on the real data sample ------------------------------------------------ #


@pytest.fixture(scope="module")
def ind(panel):
    return build_indicators(panel)


def test_nominal_and_real_differentials_share_sign(ind):
    both = ind[["rg_nominal", "rg_real"]].dropna()
    assert len(both) > 60
    assert (np.sign(both["rg_nominal"]) == np.sign(both["rg_real"])).all()


def test_indicator_ranges_are_plausible(ind):
    x = ind.dropna()
    assert x["i"].between(0.0, 0.30).all()
    assert x["gamma"].between(-0.05, 0.30).all()
    assert x["pi"].between(0.0, 0.15).all()


def test_gap_identity(ind):
    pd.testing.assert_series_equal(
        ind["gap_net"], ind["pb_star_net"] - ind["pb"], check_names=False
    )
