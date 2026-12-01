"""Dictionary of Banco Central do Brasil SGS series used in the project.

Every entry records the SGS code, the official name as published by the
BCB (validated against the SGS / dadosabertos.bcb.gov.br metadata on
2026-12-01), the unit, the native frequency and the transformation applied
when building the monthly panel.

Sign conventions matter here: NFSP ("Necessidades de Financiamento do Setor
Público") is reported with **positive = deficit**. The derived variables in
:mod:`br_debt.data` flip it so that the primary balance is positive for a
surplus.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Transform = Literal["level", "monthly_last"]


@dataclass(frozen=True)
class SGSSeries:
    key: str
    code: int
    official_name: str
    description: str
    unit: str
    frequency: Literal["monthly", "daily"]
    transform: Transform
    """``level``: monthly series used as published.
    ``monthly_last``: daily series reduced to the last observation of each month."""


SERIES: dict[str, SGSSeries] = {
    s.key: s
    for s in [
        SGSSeries(
            key="dbgg",
            code=13762,
            official_name=(
                "Dívida bruta do governo geral (% PIB) - "
                "Metodologia utilizada a partir de 2008"
            ),
            description="General government gross debt (DBGG), % of GDP",
            unit="% GDP",
            frequency="monthly",
            transform="level",
        ),
        SGSSeries(
            key="primary_nfsp",
            code=5793,
            official_name=(
                "NFSP sem desvalorização cambial (% PIB) - Fluxo acumulado em "
                "12 meses - Resultado primário - Total - Setor público consolidado"
            ),
            description="Primary NFSP, consolidated public sector, 12-month flow (positive = deficit)",
            unit="% GDP",
            frequency="monthly",
            transform="level",
        ),
        SGSSeries(
            key="nominal_nfsp",
            code=5727,
            official_name=(
                "NFSP sem desvalorização cambial (% PIB) - Fluxo acumulado em "
                "12 meses - Resultado nominal - Total - Setor público consolidado"
            ),
            description="Nominal NFSP, consolidated public sector, 12-month flow (positive = deficit)",
            unit="% GDP",
            frequency="monthly",
            transform="level",
        ),
        SGSSeries(
            key="dlsp",
            code=4513,
            official_name=(
                "Dívida Líquida do Setor Público (% PIB) - Total - "
                "Setor público consolidado"
            ),
            description="Consolidated public sector net debt (DLSP), % of GDP",
            unit="% GDP",
            frequency="monthly",
            transform="level",
        ),
        SGSSeries(
            key="gdp_12m",
            code=4382,
            official_name="PIB acumulado dos últimos 12 meses - Valores correntes (R$ milhões)",
            description="Nominal GDP, rolling 12-month sum, current prices",
            unit="R$ million",
            frequency="monthly",
            transform="level",
        ),
        SGSSeries(
            key="ipca",
            code=433,
            official_name="Índice nacional de preços ao consumidor-amplo (IPCA)",
            description="IPCA consumer price index, monthly % change",
            unit="% m/m",
            frequency="monthly",
            transform="level",
        ),
        SGSSeries(
            key="selic",
            code=432,
            official_name="Taxa de juros - Meta Selic definida pelo Copom",
            description="Selic policy rate target (end of month)",
            unit="% p.a.",
            frequency="daily",
            transform="monthly_last",
        ),
    ]
}


def codes() -> dict[str, int]:
    """Map of series key -> SGS code."""
    return {k: s.code for k, s in SERIES.items()}
