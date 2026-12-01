"""Annual decomposition of debt-ratio changes (methodology §4).

    Δd_t = r/(1+g)·d_{t-1}  −  g/(1+g)·d_{t-1}  −  pb_t  +  sfa_t
           interest effect     growth effect      primary   stock-flow adjustment

Years run December to December. Flows (r, g, pb) are the 12-month values
observed in December, so they cover the same calendar year as Δd. The
stock-flow adjustment is the residual: everything the identity does not
explain (FX revaluation, recognised liabilities, privatisation, central bank
repo operations, timing and statistical discrepancies).

``split="real"`` (default, as in the methodology) uses real r and g;
``split="nominal"`` uses nominal i and γ. The two give the **same** sum of
interest and growth effects, and hence the same residual, because
(1+i)/(1+γ) = (1+r)/(1+g) with a common deflator (§1). Only the split
between the two effects changes: in nominal terms the inflation erosion of
the debt shows up inside the growth effect.
"""

from __future__ import annotations

import pandas as pd

COMPONENTS = ["interest", "growth", "primary", "sfa"]


def decompose(ind: pd.DataFrame, debt: str = "net", split: str = "real") -> pd.DataFrame:
    """Decompose the annual change in the debt ratio.

    ``ind`` is the monthly panel of :func:`br_debt.debt.build_indicators`
    (decimal fractions). ``debt`` is ``"net"`` (DLSP, consistent with the
    implicit rate) or ``"gross"`` (DBGG, approximation: applies the net-debt
    rate to gross debt). Returns one row per year with columns ``d_prev``,
    ``d``, ``delta`` and the four components, all as fractions of GDP.
    Only complete years with every input available are kept.
    """
    col = {"net": "d_net", "gross": "d_gross"}[debt]
    rate, growth = {"real": ("r", "g"), "nominal": ("i", "gamma")}[split]

    dec = ind[ind.index.month == 12]
    dec.index = dec.index.year
    dec.index.name = "year"
    # consecutive Decembers only: shift by calendar year, not by row
    d_prev = dec[col].reindex(dec.index - 1).set_axis(dec.index)

    x, y = dec[rate], dec[growth]
    out = pd.DataFrame(
        {
            "d_prev": d_prev,
            "d": dec[col],
            "interest": x / (1 + y) * d_prev,
            "growth": -y / (1 + y) * d_prev,
            "primary": -dec["pb"],
        }
    )
    out["delta"] = out["d"] - out["d_prev"]
    out["sfa"] = out["delta"] - out[["interest", "growth", "primary"]].sum(axis=1)
    return out.dropna()[["d_prev", "d", "delta", *COMPONENTS]]
