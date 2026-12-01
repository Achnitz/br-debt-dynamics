"""Debt-ratio projections: deterministic scenarios and a Monte Carlo fan chart.

All quantities are decimal fractions and annual. Projections use the
recursion of methodology eq. (1.2) in real terms (eq. 1.4):

    d[t+1] = d[t] · (1 + r) / (1 + g) − pb

r, g and pb are treated as exogenous (methodology §6, caveat 6).
"""

from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np
import pandas as pd

from .debt import growth_adjusted_factor

YEARS = 10
PERCENTILES = (10, 25, 50, 75, 90)


# --------------------------------------------------------------------------- #
# Deterministic projection
# --------------------------------------------------------------------------- #


def _as_path(x, years: int, name: str) -> np.ndarray:
    arr = np.broadcast_to(np.asarray(x, dtype=float), (years,)) if np.ndim(x) == 0 else np.asarray(x, dtype=float)
    if arr.shape != (years,):
        raise ValueError(f"{name} must be a scalar or have length years={years}, got shape {arr.shape}")
    return arr


def project(d0: float, r, g, pb, years: int = YEARS) -> pd.Series:
    """Project the debt ratio for ``years`` years.

    ``r``, ``g`` and ``pb`` are scalars (held constant) or arrays with one value
    per projected year. Returns a Series indexed 0…years, with ``d0`` at 0.
    """
    r_, g_, pb_ = (_as_path(v, years, n) for v, n in ((r, "r"), (g, "g"), (pb, "pb")))
    d = np.empty(years + 1)
    d[0] = d0
    for t in range(years):
        d[t + 1] = d[t] * growth_adjusted_factor(r_[t], g_[t]) - pb_[t]
    return pd.Series(d, index=pd.RangeIndex(years + 1, name="year"), name="d")


# --------------------------------------------------------------------------- #
# Scenarios
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class Inputs:
    """Inputs of a projection, in decimal fractions."""

    d0: float
    r: float
    g: float
    pb: float


@dataclass(frozen=True)
class Scenario:
    """Shifts applied to the base inputs (decimal fractions: 1 p.p. = 0.01)."""

    label_en: str
    label_pt: str
    dr: float = 0.0
    dg: float = 0.0
    dpb: float = 0.0

    def apply(self, base: Inputs) -> Inputs:
        return replace(base, r=base.r + self.dr, g=base.g + self.dg, pb=base.pb + self.dpb)


# Edit freely: shifts relative to the base case.
SCENARIOS: dict[str, Scenario] = {
    "base": Scenario("Base", "Base"),
    "optimistic": Scenario("Optimistic", "Otimista", dr=-0.01, dg=+0.01, dpb=+0.01),
    "stress": Scenario("Stress", "Estresse", dr=+0.02, dg=-0.015, dpb=-0.005),
}


def base_inputs(ind: pd.DataFrame, debt: str = "net", window: int = 12) -> Inputs:
    """Base case from the indicator panel of :func:`br_debt.debt.build_indicators`.

    r and g = average of the last ``window`` monthly observations of the real
    12-month rates; pb and d0 = last observation. ``debt`` is ``"net"`` (DLSP,
    consistent with the implicit rate) or ``"gross"`` (DBGG, approximation).
    """
    col = {"net": "d_net", "gross": "d_gross"}[debt]
    rg = ind[["r", "g"]].dropna().tail(window)
    return Inputs(
        d0=float(ind[col].dropna().iloc[-1]),
        r=float(rg["r"].mean()),
        g=float(rg["g"].mean()),
        pb=float(ind["pb"].dropna().iloc[-1]),
    )


def project_scenarios(base: Inputs, years: int = YEARS, scenarios=SCENARIOS) -> pd.DataFrame:
    """One deterministic path per scenario (columns = scenario keys)."""
    return pd.DataFrame(
        {k: project(**vars(s.apply(base)), years=years) for k, s in scenarios.items()}
    )


# --------------------------------------------------------------------------- #
# Monte Carlo fan chart
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class Shocks:
    """Standard deviations of annual shocks and the r–g correlation."""

    sd_r: float
    sd_g: float
    sd_pb: float
    corr_rg: float

    def cov_rg(self) -> np.ndarray:
        c = self.corr_rg * self.sd_r * self.sd_g
        return np.array([[self.sd_r**2, c], [c, self.sd_g**2]])


def calibrate_shocks(ind: pd.DataFrame, start: str | None = None, end: str | None = None) -> Shocks:
    """Historical s.d. of r, g and pb and the correlation between r and g.

    Uses the monthly observations of the 12-month series in ``[start, end]``.
    Each observation is an annual rate, so the s.d. is on an annual scale;
    overlapping windows do not bias it but make it less precise than the
    count of months suggests.
    """
    x = ind.loc[start:end, ["r", "g", "pb"]].dropna()
    return Shocks(
        sd_r=float(x["r"].std()),
        sd_g=float(x["g"].std()),
        sd_pb=float(x["pb"].std()),
        corr_rg=float(x["r"].corr(x["g"])),
    )


def simulate(
    inputs: Inputs,
    shocks: Shocks,
    years: int = YEARS,
    n_paths: int = 1000,
    seed: int | None = 0,
) -> np.ndarray:
    """Simulate ``n_paths`` debt paths, shape (n_paths, years + 1).

    Each year draws (r, g) from a bivariate normal centred on the scenario
    values with the historical covariance, and pb from an independent normal.
    Shocks are i.i.d. across years.
    """
    rng = np.random.default_rng(seed)
    eps_rg = rng.multivariate_normal(np.zeros(2), shocks.cov_rg(), size=(n_paths, years))
    r = inputs.r + eps_rg[..., 0]
    g = inputs.g + eps_rg[..., 1]
    pb = inputs.pb + shocks.sd_pb * rng.standard_normal((n_paths, years))

    d = np.empty((n_paths, years + 1))
    d[:, 0] = inputs.d0
    for t in range(years):
        d[:, t + 1] = d[:, t] * growth_adjusted_factor(r[:, t], g[:, t]) - pb[:, t]
    return d


def fan_chart(paths: np.ndarray, percentiles=PERCENTILES) -> pd.DataFrame:
    """Percentiles of simulated paths by year (columns ``p10``, ``p25``, …)."""
    q = np.percentile(paths, percentiles, axis=0).T
    return pd.DataFrame(
        q,
        index=pd.RangeIndex(paths.shape[1], name="year"),
        columns=[f"p{p}" for p in percentiles],
    )
