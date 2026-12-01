import numpy as np
import pytest

from br_debt.debt import build_indicators, stabilizing_primary
from br_debt.projection import (
    SCENARIOS,
    Inputs,
    Shocks,
    base_inputs,
    calibrate_shocks,
    fan_chart,
    project,
    project_scenarios,
    simulate,
)


# --- deterministic identities ----------------------------------------------- #


@pytest.mark.parametrize("r,g", [(0.06, 0.02), (0.01, 0.03), (0.04, 0.04), (0.09, -0.01)])
def test_stabilizing_primary_keeps_ratio_constant(r, g):
    d0 = 0.75
    path = project(d0, r, g, stabilizing_primary(d0, r, g), years=30)
    np.testing.assert_allclose(path.to_numpy(), d0, rtol=0, atol=1e-9)


def test_zero_primary_with_r_below_g_falls_monotonically():
    path = project(0.8, r=0.01, g=0.03, pb=0.0, years=20).to_numpy()
    assert (np.diff(path) < 0).all()
    assert path[-1] == pytest.approx(0.8 * (1.01 / 1.03) ** 20)


def test_zero_primary_with_r_above_g_rises_monotonically():
    path = project(0.8, r=0.06, g=0.02, pb=0.0, years=20).to_numpy()
    assert (np.diff(path) > 0).all()


def test_project_accepts_year_vectors():
    r = np.linspace(0.08, 0.04, 5)
    g = np.full(5, 0.02)
    pb = [0.0, 0.005, 0.01, 0.015, 0.02]
    path = project(0.7, r, g, pb, years=5)
    expected = 0.7
    for t in range(5):
        expected = expected * (1 + r[t]) / (1 + g[t]) - pb[t]
    assert path.iloc[-1] == pytest.approx(expected)
    assert len(path) == 6 and path.iloc[0] == 0.7


def test_project_rejects_wrong_vector_length():
    with pytest.raises(ValueError, match="length"):
        project(0.7, [0.05, 0.05], 0.02, 0.0, years=5)


# --- scenarios -------------------------------------------------------------- #


def test_scenarios_order_paths():
    base = Inputs(d0=0.7, r=0.07, g=0.02, pb=0.0)
    paths = project_scenarios(base)
    last = paths.iloc[-1]
    assert last["optimistic"] < last["base"] < last["stress"]
    assert (paths.iloc[0] == 0.7).all()


def test_scenario_shifts_match_specification():
    base = Inputs(d0=0.7, r=0.07, g=0.02, pb=0.0)
    opt, stress = SCENARIOS["optimistic"].apply(base), SCENARIOS["stress"].apply(base)
    assert (opt.r, opt.g, opt.pb) == pytest.approx((0.06, 0.03, 0.01))
    assert (stress.r, stress.g, stress.pb) == pytest.approx((0.09, 0.005, -0.005))


def test_base_inputs_from_data(panel):
    ind = build_indicators(panel)
    b = base_inputs(ind)
    last12 = ind[["r", "g"]].dropna().tail(12).mean()
    assert b.r == pytest.approx(last12["r"]) and b.g == pytest.approx(last12["g"])
    assert b.pb == pytest.approx(ind["pb"].iloc[-1])
    assert b.d0 == pytest.approx(ind["d_net"].iloc[-1])
    assert base_inputs(ind, debt="gross").d0 == pytest.approx(ind["d_gross"].iloc[-1])


# --- Monte Carlo ------------------------------------------------------------ #

INP = Inputs(d0=0.7, r=0.06, g=0.02, pb=0.01)


def test_zero_shocks_reproduce_deterministic_path():
    paths = simulate(INP, Shocks(0.0, 0.0, 0.0, 0.0), n_paths=50)
    det = project(**vars(INP)).to_numpy()
    np.testing.assert_allclose(paths, np.tile(det, (50, 1)), atol=1e-12)


def test_simulation_is_reproducible_with_seed():
    s = Shocks(0.02, 0.02, 0.01, -0.3)
    np.testing.assert_array_equal(simulate(INP, s, seed=7), simulate(INP, s, seed=7))


def test_simulated_shocks_have_target_correlation():
    s = Shocks(0.03, 0.02, 0.01, -0.6)
    rng = np.random.default_rng(0)
    draws = rng.multivariate_normal(np.zeros(2), s.cov_rg(), size=200_000)
    assert np.corrcoef(draws.T)[0, 1] == pytest.approx(-0.6, abs=0.01)


def test_fan_chart_percentiles_are_ordered_and_widen():
    paths = simulate(INP, Shocks(0.02, 0.02, 0.01, -0.3), n_paths=1000)
    fan = fan_chart(paths)
    assert list(fan.columns) == ["p10", "p25", "p50", "p75", "p90"]
    assert (fan.diff(axis=1).iloc[:, 1:] >= 0).all().all()
    width = fan["p90"] - fan["p10"]
    assert width.iloc[0] == pytest.approx(0.0) and width.iloc[-1] > width.iloc[1]


def test_calibration_on_sample(panel):
    s = calibrate_shocks(build_indicators(panel))
    assert 0 < s.sd_r < 0.2 and 0 < s.sd_g < 0.2 and 0 < s.sd_pb < 0.1
    assert -1 <= s.corr_rg <= 1
