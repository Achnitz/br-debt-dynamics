"""Debt-dynamics identities and indicators.

Every function works in **decimal fractions** (5% = 0.05; a debt ratio of
70% of GDP = 0.70). The panel built in :mod:`br_debt.data` is in percent;
:func:`build_indicators` does the conversion once.

Section numbers (§) refer to ``docs/methodology.md``:

* §1    ``d_t = (1+i)/(1+γ) · d_{t-1} − pb_t``
* §1    ``(1+i)/(1+γ) = (1+r)/(1+g)`` with a common deflator π (real terms)
* §3    ``pb* = (r − g)/(1 + g) · d_{t-1}`` and primary gap ``= pb* − pb``
"""

from __future__ import annotations

from typing import TypeVar

import numpy as np
import pandas as pd

ArrayLike = TypeVar("ArrayLike", float, np.ndarray, pd.Series)

WINDOW = 12  # months in a 12-month flow


# --------------------------------------------------------------------------- #
# Rates
# --------------------------------------------------------------------------- #


def implicit_nominal_rate(interest_12m: pd.Series, net_debt: pd.Series) -> pd.Series:
    """Implicit nominal interest rate on net debt (methodology §5, row *i*).

    ``i_t = interest_t / mean(d_{t-12}, …, d_{t-1})``

    ``interest_12m`` is NFSP nominal interest accrued over months t−11…t (%
    or fraction of GDP) and ``net_debt`` is DLSP (same unit). The stocks
    d_{t-12}…d_{t-1} are the opening balances of each month in the window, so
    flow and stocks cover the same 12 months. Both sides are *net* concepts
    (methodology §6, caveat 1).

    Note: dividing a ratio by a ratio is exact only if the GDP denominators
    coincide; BCB scales both by 12-month GDP at current prices, so the
    mismatch is second order and is absorbed by the residual (§6, caveat 5).
    """
    avg_debt = net_debt.shift(1).rolling(WINDOW, min_periods=WINDOW).mean()
    return (interest_12m / avg_debt).rename("i")


def nominal_gdp_growth(gdp_12m: pd.Series) -> pd.Series:
    """Nominal GDP growth γ: year-on-year change of 12-month nominal GDP (§5, row γ)."""
    return (gdp_12m / gdp_12m.shift(WINDOW) - 1).rename("gamma")


def inflation_12m(ipca_monthly_pct: pd.Series) -> pd.Series:
    """12-month IPCA inflation π, compounded from monthly % changes (§5, row π)."""
    gross = (1 + ipca_monthly_pct / 100).rolling(WINDOW, min_periods=WINDOW).apply(
        np.prod, raw=True
    )
    return (gross - 1).rename("pi")


def deflate(nominal: ArrayLike, pi: ArrayLike) -> ArrayLike:
    """Real rate from a nominal one: ``(1+x)/(1+π) − 1`` (§1, real terms)."""
    return (1 + nominal) / (1 + pi) - 1


def real_rate(i: ArrayLike, pi: ArrayLike) -> ArrayLike:
    """Real interest rate ``1+r = (1+i)/(1+π)``. Use the same π as :func:`real_growth`."""
    return deflate(i, pi)


def real_growth(gamma: ArrayLike, pi: ArrayLike) -> ArrayLike:
    """Real GDP growth ``1+g = (1+γ)/(1+π)``. Use the same π as :func:`real_rate`."""
    return deflate(gamma, pi)


def r_minus_g(r: ArrayLike, g: ArrayLike) -> ArrayLike:
    """Interest–growth differential ``r − g`` (§2).

    With a common deflator, ``sign(i − γ) = sign(r − g)`` exactly, because
    ``(1+i)/(1+γ) = (1+r)/(1+g)`` (§1, real terms) and 1+π > 0.
    """
    return r - g


def growth_adjusted_factor(r: ArrayLike, g: ArrayLike) -> ArrayLike:
    """``(1+r)/(1+g)``: the factor that multiplies last period's ratio in the §1 recursion."""
    return (1 + r) / (1 + g)


# --------------------------------------------------------------------------- #
# Stabilising primary balance
# --------------------------------------------------------------------------- #


def stabilizing_primary(d: ArrayLike, r: ArrayLike, g: ArrayLike) -> ArrayLike:
    """Debt-stabilising primary balance ``pb* = d · (r − g)/(1 + g)`` (§3).

    ``d`` is the debt ratio at the start of the period (d_{t-1}). Works with
    nominal (i, γ) or real (r, g) pairs: by §1 (real terms) the result is the same
    when both are deflated by the same π.
    """
    return d * (r - g) / (1 + g)


def primary_gap(pb_star: ArrayLike, pb: ArrayLike) -> ArrayLike:
    """Primary gap ``pb* − pb`` (§3). Positive = missing fiscal effort, debt rising."""
    return pb_star - pb


# --------------------------------------------------------------------------- #
# Indicator panel
# --------------------------------------------------------------------------- #


def build_indicators(panel: pd.DataFrame) -> pd.DataFrame:
    """Monthly indicator panel (all in decimal fractions) from the SGS panel (in %).

    Columns:

    * ``d_net``, ``d_gross``: DLSP and DBGG
    * ``pb``: primary balance, 12m (positive = surplus); ``interest``: 12m nominal interest
    * ``i``, ``gamma``, ``pi``: implicit nominal rate, nominal GDP growth, 12m IPCA
    * ``r``, ``g``: real rate and real growth (same deflator π)
    * ``rg_nominal`` = i − γ, ``rg_real`` = r − g
    * ``pb_star_net``, ``gap_net``: stabilising primary and gap on net debt
      (d_{t-1} = DLSP twelve months earlier, the opening stock of the window)
    * ``pb_star_gross``, ``gap_gross``: same on gross debt — an **approximation**
      that applies the net-debt rate to DBGG (§6, caveat 1)
    """
    out = pd.DataFrame(index=panel.index)
    out["d_net"] = panel["dlsp"] / 100
    out["d_gross"] = panel["dbgg"] / 100
    out["pb"] = panel["primary_balance"] / 100
    out["interest"] = panel["interest_12m"] / 100

    out["i"] = implicit_nominal_rate(out["interest"], out["d_net"])
    out["gamma"] = nominal_gdp_growth(panel["gdp_12m"])
    out["pi"] = inflation_12m(panel["ipca"])
    out["r"] = real_rate(out["i"], out["pi"])
    out["g"] = real_growth(out["gamma"], out["pi"])
    out["rg_nominal"] = r_minus_g(out["i"], out["gamma"])
    out["rg_real"] = r_minus_g(out["r"], out["g"])

    for concept, col in (("net", "d_net"), ("gross", "d_gross")):
        d_lag = out[col].shift(WINDOW)
        out[f"pb_star_{concept}"] = stabilizing_primary(d_lag, out["r"], out["g"])
        out[f"gap_{concept}"] = primary_gap(out[f"pb_star_{concept}"], out["pb"])
    return out
