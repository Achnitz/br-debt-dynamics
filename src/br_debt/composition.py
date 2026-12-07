"""Composition of the federal debt held by the market, by indexer.

Shares come from the SGS "participação por indexador" series (Selic,
fixed-rate, FX). The SGS has no share series for IPCA-linked bonds, so that
share is the NTN-B stock divided by the total stock held by the market; both
are in R$ million and come from the same BCB table. Whatever is left (IGP-M,
TR, others) is reported as "other".

All shares refer to *federal securities held by the market* (DPMFi em
mercado). Repo operations of the central bank (compromissadas) are not
included, although they also pay the Selic, so the Selic exposure below is a
lower bound for the whole public sector.
"""

from __future__ import annotations

import pandas as pd

SHARES = ["selic", "pre", "ipca", "fx", "other"]
REQUIRED = ["dpmf_selic_share", "dpmf_pre_share", "dpmf_fx_share", "dpmf_ntnb", "dpmf_market", "gdp_12m"]


def available(panel: pd.DataFrame) -> bool:
    """True when the panel carries the composition series."""
    return all(c in panel for c in REQUIRED) and not panel[REQUIRED].dropna().empty


def composition(panel: pd.DataFrame) -> pd.DataFrame:
    """Monthly shares by indexer, in % of the stock held by the market.

    Columns: ``selic``, ``pre``, ``ipca``, ``fx``, ``other``; they add up to 100.
    """
    x = panel[REQUIRED].dropna()
    out = pd.DataFrame(
        {
            "selic": x["dpmf_selic_share"],
            "pre": x["dpmf_pre_share"],
            "ipca": 100 * x["dpmf_ntnb"] / x["dpmf_market"],
            "fx": x["dpmf_fx_share"],
        }
    )
    out["other"] = (100 - out.sum(axis=1)).clip(lower=0)
    return out[SHARES]


def selic_exposure(panel: pd.DataFrame) -> pd.DataFrame:
    """Debt held by the market and its Selic-linked part, in % of GDP.

    ``per_pp`` is the extra annual interest, in % of GDP, from a 1 p.p. rise in
    the Selic once it reaches the Selic-linked stock (which reprices within a
    month). Columns: ``market``, ``selic``, ``per_pp``.
    """
    x = panel[REQUIRED].dropna()
    market = 100 * x["dpmf_market"] / x["gdp_12m"]
    selic = market * x["dpmf_selic_share"] / 100
    return pd.DataFrame({"market": market, "selic": selic, "per_pp": selic / 100})
