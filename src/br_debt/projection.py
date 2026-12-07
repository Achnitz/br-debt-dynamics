"""Debt-ratio projections: deterministic scenarios and a Monte Carlo fan chart.

All quantities are decimal fractions and annual. Projections use the
recursion of methodology §1 in real terms:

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


def project(d0: float, r, g, pb, years: int = YEARS, premium: float = 0.0) -> pd.Series:
    """Project the debt ratio for ``years`` years.

    ``r``, ``g`` and ``pb`` are scalars (held constant) or arrays with one value
    per projected year. ``premium`` is the risk-premium feedback: each year the
    real rate is ``r[t] + premium · (d[t] − d0)`` (see :func:`premium_rate`).
    Returns a Series indexed 0…years, with ``d0`` at 0.
    """
    r_, g_, pb_ = (_as_path(v, years, n) for v, n in ((r, "r"), (g, "g"), (pb, "pb")))
    d = np.empty(years + 1)
    d[0] = d0
    for t in range(years):
        rt = premium_rate(r_[t], d[t], d0, premium)
        d[t + 1] = d[t] * growth_adjusted_factor(rt, g_[t]) - pb_[t]
    return pd.Series(d, index=pd.RangeIndex(years + 1, name="year"), name="d")


# --------------------------------------------------------------------------- #
# Paths and risk-premium feedback
# --------------------------------------------------------------------------- #

# Central-government primary targets in the PLDO 2027 (sent to Congress on
# 15 April 2026): 0.50% of GDP in 2027, 1.00% in 2028, 1.25% in 2029 and
# 1.50% in 2030. Decimal fractions. Edit when a new LDO is published.
LDO_TARGETS: dict[int, float] = {2027: 0.005, 2028: 0.010, 2029: 0.0125, 2030: 0.015}
LDO_SOURCE = "PLDO 2027, Anexo IV.2 (abr/2026)"


def glide(start: float, end: float, n: int, years: int = YEARS) -> np.ndarray:
    """Linear path from ``start`` that reaches ``end`` in year ``n`` and stays there.

    Year 1 is the first projected year. ``n = 0`` jumps to ``end`` at once.
    """
    if n <= 0:
        return np.full(years, float(end))
    w = np.minimum(np.arange(1, years + 1) / n, 1.0)
    return start + (end - start) * w


def ldo_path(pb0: float, first_year: int, years: int = YEARS, targets: dict[int, float] = LDO_TARGETS) -> np.ndarray:
    """Primary balance path that follows the LDO targets.

    Years before the first target keep ``pb0``; years after the last target
    hold the last one. ``first_year`` is the calendar year of projection year 1.
    """
    last_t = max(targets)
    return np.array([targets.get(min(y, last_t), pb0) for y in range(first_year, first_year + years)])


def premium_rate(r, d, d0, premium: float):
    """Real rate with debt feedback: ``r + premium · (d − d0)``.

    ``premium`` is in rate points per point of debt/GDP (decimal): 0.04 means
    +4 basis points of real rate for each 1 p.p. of debt above the starting
    level. It applies to the whole stock at once, so it is an upper bound on
    how fast the premium reaches the effective rate.
    """
    return r + premium * (d - d0)


# --------------------------------------------------------------------------- #
# Scenarios
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class Inputs:
    """Inputs of a projection, in decimal fractions.

    ``r``, ``g`` and ``pb`` are scalars or per-year paths (see :func:`project`).
    """

    d0: float
    r: float | np.ndarray
    g: float | np.ndarray
    pb: float | np.ndarray
    premium: float = 0.0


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
    Shocks are i.i.d. across years. Per-year paths in ``inputs`` shift the
    centre of the draws year by year, and ``inputs.premium`` adds the same
    debt feedback as :func:`project`.
    """
    rng = np.random.default_rng(seed)
    eps_rg = rng.multivariate_normal(np.zeros(2), shocks.cov_rg(), size=(n_paths, years))
    r = _as_path(inputs.r, years, "r") + eps_rg[..., 0]
    g = _as_path(inputs.g, years, "g") + eps_rg[..., 1]
    pb = _as_path(inputs.pb, years, "pb") + shocks.sd_pb * rng.standard_normal((n_paths, years))

    d = np.empty((n_paths, years + 1))
    d[:, 0] = inputs.d0
    for t in range(years):
        rt = premium_rate(r[:, t], d[:, t], inputs.d0, inputs.premium)
        d[:, t + 1] = d[:, t] * growth_adjusted_factor(rt, g[:, t]) - pb[:, t]
    return d


def fan_chart(paths: np.ndarray, percentiles=PERCENTILES) -> pd.DataFrame:
    """Percentiles of simulated paths by year (columns ``p10``, ``p25``, …)."""
    q = np.percentile(paths, percentiles, axis=0).T
    return pd.DataFrame(
        q,
        index=pd.RangeIndex(paths.shape[1], name="year"),
        columns=[f"p{p}" for p in percentiles],
    )
