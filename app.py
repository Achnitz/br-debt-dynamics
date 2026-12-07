"""Streamlit dashboard: Brazilian public debt sustainability (r < g).

Run locally with ``streamlit run app.py``.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))  # works without `pip install -e .` (e.g. Streamlit Cloud)

# Streamlit Cloud keeps the Python process alive across git pulls: app.py is re-run with the new
# code, but `br_debt` stays cached in sys.modules with the old one, and new names fail to import.
# Dropping the package from the cache makes every run import the code on disk.
for _mod in [m for m in sys.modules if m == "br_debt" or m.startswith("br_debt.")]:
    del sys.modules[_mod]

import pandas as pd  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from urllib.parse import urlencode  # noqa: E402

from br_debt import international as intl  # noqa: E402
from br_debt.composition import SHARES, available, composition, selic_exposure  # noqa: E402
from br_debt.data import last_updated, load_panel, load_sample, refresh  # noqa: E402
from br_debt.debt import build_indicators, stabilizing_primary  # noqa: E402
from br_debt.decomposition import COMPONENTS, decompose  # noqa: E402
from br_debt.projection import (  # noqa: E402
    LDO_SOURCE,
    LDO_TARGETS,
    SCENARIOS,
    Inputs,
    base_inputs,
    calibrate_shocks,
    fan_chart,
    glide,
    ldo_path,
    project,
    simulate,
)
from br_debt.series import SERIES  # noqa: E402

# --------------------------------------------------------------------------- #
# Palette (validated reference palette, light mode)
# --------------------------------------------------------------------------- #
BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
GREY, INK, INK2 = "#8a8a8a", "#191919", "#666666"
GRID, AXIS = "#e7e7e7", "#c2c2c2"
CRITICAL, GOOD = "#dc3c3d", "#0aac23"
PURPLE = "#8e5bd6"

APP_URL = "https://br-debt-dynamics.streamlit.app"

# --------------------------------------------------------------------------- #
# Texts (PT / EN)
# --------------------------------------------------------------------------- #
T = {
    "title": {
        "pt": "Dinâmica da dívida pública brasileira",
        "en": "Brazilian public debt dynamics",
    },
    "subtitle": {
        "pt": "A dívida cai sozinha quando o juro real (r) fica abaixo do crescimento real (g). "
        "Painel construído só com dados públicos do Banco Central (SGS).",
        "en": "Debt falls on its own when the real interest rate (r) is below real growth (g). "
        "Built only on public Banco Central do Brasil (SGS) data.",
    },
    "tab_hist": {"pt": "Histórico", "en": "History"},
    "tab_sim": {"pt": "Simulador", "en": "Simulator"},
    "tab_meth": {"pt": "Metodologia", "en": "Methodology"},
    "lang": {"pt": "Idioma", "en": "Language"},
    "refresh": {"pt": "Atualizar dados do SGS", "en": "Refresh SGS data"},
    "refreshed": {"pt": "Dados atualizados.", "en": "Data refreshed."},
    "refresh_fail": {"pt": "Falha ao baixar do SGS: ", "en": "SGS download failed: "},
    "sample_warn": {
        "pt": "Sem acesso ao SGS: exibindo a amostra embarcada (2015–2024).",
        "en": "SGS unreachable: showing the bundled sample (2015–2024).",
    },
    # metrics
    "m_rg": {"pt": "r − g real", "en": "Real r − g"},
    "m_pb": {"pt": "Primário (12m)", "en": "Primary balance (12m)"},
    "m_pbs": {"pt": "Primário estabilizador", "en": "Debt-stabilising primary"},
    "m_gap": {"pt": "Gap primário", "en": "Primary gap"},
    "pp": {"pt": "p.p.", "en": "pp"},
    "pct_gdp": {"pt": "% do PIB", "en": "% of GDP"},
    # history
    "measure": {"pt": "Medida", "en": "Measure"},
    "real": {"pt": "Real (deflator IPCA)", "en": "Real (IPCA deflator)"},
    "nominal": {"pt": "Nominal", "en": "Nominal"},
    "debt_concept": {"pt": "Conceito de dívida", "en": "Debt concept"},
    "net": {"pt": "Líquida (DLSP)", "en": "Net (DLSP)"},
    "gross": {"pt": "Bruta (DBGG, aproximação)", "en": "Gross (DBGG, approximation)"},
    "h1_title": {
        "pt": "Juro implícito vs. crescimento do PIB (12 meses)",
        "en": "Implicit interest rate vs. GDP growth (12 months)",
    },
    "h1_note": {
        "pt": "Sombreado vermelho: períodos com r > g, quando a dívida sobe sem superávit primário. "
        "r = juros nominais 12m / DLSP média dos 12 meses anteriores.",
        "en": "Red shading: periods with r > g, when debt rises without a primary surplus. "
        "r = 12m nominal interest / average DLSP over the previous 12 months.",
    },
    "rate": {"pt": "Juro implícito (r)", "en": "Implicit rate (r)"},
    "growth": {"pt": "Crescimento do PIB (g)", "en": "GDP growth (g)"},
    "h2_title": {
        "pt": "Primário efetivo vs. primário que estabiliza a dívida",
        "en": "Actual vs. debt-stabilising primary balance",
    },
    "h2_note": {
        "pt": "Barras: gap = pb* − pb. Vermelho = falta esforço fiscal (dívida em alta); verde = folga.",
        "en": "Bars: gap = pb* − pb. Red = missing fiscal effort (debt rising); green = slack.",
    },
    "pb": {"pt": "Primário efetivo (pb)", "en": "Actual primary (pb)"},
    "pbs": {"pt": "Primário estabilizador (pb*)", "en": "Stabilising primary (pb*)"},
    "gap": {"pt": "Gap (pb* − pb)", "en": "Gap (pb* − pb)"},
    "gross_warn": {
        "pt": "Dívida bruta: aplica à DBGG a taxa implícita da dívida líquida, misturando conceitos "
        "(metodologia, ressalva 1). Use como aproximação.",
        "en": "Gross debt applies the net-debt implicit rate to DBGG, mixing concepts "
        "(methodology, caveat 1). Treat as an approximation.",
    },
    "h3_title": {"pt": "Dívida bruta e líquida", "en": "Gross and net debt"},
    "h4_title": {
        "pt": "O que move a dívida: decomposição da variação anual",
        "en": "What moves debt: decomposition of the annual change",
    },
    "h4_note": {
        "pt": "Dezembro contra dezembro. Δd = efeito juros + efeito crescimento − primário + ajuste "
        "patrimonial (resíduo). O ajuste patrimonial capta sobretudo o câmbio: as NFSP excluem a "
        "desvalorização cambial, e o Brasil é credor líquido em moeda estrangeira (reservas).",
        "en": "December to December. Δd = interest effect + growth effect − primary + stock-flow "
        "adjustment (residual). The adjustment mostly captures the exchange rate: NFSP exclude FX "
        "revaluation, and Brazil is a net FX creditor (reserves).",
    },
    "split": {"pt": "Recorte", "en": "Split"},
    "split_real": {"pt": "Real (metodologia)", "en": "Real (methodology)"},
    "split_nominal": {"pt": "Nominal", "en": "Nominal"},
    "c_interest": {"pt": "Efeito juros", "en": "Interest effect"},
    "c_growth": {"pt": "Efeito crescimento", "en": "Growth effect"},
    "c_primary": {"pt": "Resultado primário", "en": "Primary balance"},
    "c_sfa": {"pt": "Ajuste patrimonial", "en": "Stock-flow adjustment"},
    "c_delta": {"pt": "Variação da dívida (Δd)", "en": "Change in debt (Δd)"},
    "table": {"pt": "Ver tabela", "en": "Show table"},
    "year": {"pt": "Ano", "en": "Year"},
    "dbgg": {"pt": "Bruta do governo geral (DBGG)", "en": "General government gross (DBGG)"},
    "dlsp": {"pt": "Líquida do setor público (DLSP)", "en": "Public sector net (DLSP)"},
    # simulator
    "scenario": {"pt": "Cenário", "en": "Scenario"},
    "sl_r": {"pt": "Juro real r (% a.a.)", "en": "Real interest rate r (% p.a.)"},
    "sl_g": {"pt": "Crescimento real g (% a.a.)", "en": "Real growth g (% p.a.)"},
    "sl_pb": {"pt": "Primário pb (% do PIB)", "en": "Primary balance pb (% of GDP)"},
    "sl_d0": {"pt": "Dívida inicial d0 (% do PIB)", "en": "Initial debt d0 (% of GDP)"},
    "needed": {
        "pt": "Primário necessário para estabilizar",
        "en": "Primary balance needed to stabilise debt",
    },
    "needed_vs": {
        "pt": "contra {pb} escolhido: gap de {gap} p.p.",
        "en": "vs. {pb} chosen: gap of {gap} pp",
    },
    "needed_note": {
        "pt": "pb* = d0 · (r − g)/(1 + g) com os valores dos controles. No Histórico, pb* usa r e g do "
        "último mês e a dívida de 12 meses antes; no cenário-base aqui, r e g são médias dos últimos 12 meses.",
        "en": "pb* = d0 · (r − g)/(1 + g) with the slider values. The History tab uses the last month's "
        "r and g and debt 12 months earlier; the base case here averages r and g over the last 12 months.",
    },
    "s_title": {"pt": "Dívida projetada, 10 anos", "en": "Projected debt, 10 years"},
    "deterministic": {"pt": "Trajetória determinística", "en": "Deterministic path"},
    "median": {"pt": "Mediana (Monte Carlo)", "en": "Median (Monte Carlo)"},
    "band90": {"pt": "p10–p90", "en": "p10–p90"},
    "band75": {"pt": "p25–p75", "en": "p25–p75"},
    "start": {"pt": "Nível inicial", "en": "Starting level"},
    "in10": {"pt": "Em 10 anos", "en": "In 10 years"},
    "prob_up": {"pt": "Trajetórias acima do nível inicial", "en": "Paths ending above start"},
    "mc_exp": {"pt": "Como o fan chart é calculado", "en": "How the fan chart is computed"},
    "mc_text": {
        "pt": "1.000 trajetórias. A cada ano, (r, g) é sorteado de uma normal bivariada centrada nos "
        "valores escolhidos, com desvios-padrão e correlação históricos; pb recebe um choque "
        "normal independente. Calibração: s.d.(r) = {sr} p.p., s.d.(g) = {sg} p.p., "
        "s.d.(pb) = {spb} p.p., corr(r, g) = {c}.",
        "en": "1,000 paths. Each year (r, g) is drawn from a bivariate normal centred on the chosen "
        "values with historical standard deviations and correlation; pb gets an independent "
        "normal shock. Calibration: s.d.(r) = {sr} pp, s.d.(g) = {sg} pp, "
        "s.d.(pb) = {spb} pp, corr(r, g) = {c}.",
    },
    "not_forecast": {
        "pt": "Ferramenta educacional de sensibilidade, não é previsão. r, g e pb são exógenos.",
        "en": "Educational sensitivity tool, not a forecast. r, g and pb are exogenous.",
    },
    "years_from": {"pt": "Anos", "en": "Years"},
    # trajectories (v1.2)
    "paths": {"pt": "Trajetórias", "en": "Paths"},
    "paths_note": {
        "pt": "Os controles acima dão o ponto de partida. Aqui você define como r e o primário andam nos 10 anos.",
        "en": "The sliders above set the starting point. Here you set how r and the primary balance move over 10 years.",
    },
    "r_mode": {"pt": "Juro real", "en": "Real rate"},
    "r_const": {"pt": "Constante", "en": "Constant"},
    "r_conv": {"pt": "Converge ao neutro", "en": "Converges to neutral"},
    "sl_rn": {"pt": "Juro real neutro (% a.a.)", "en": "Neutral real rate (% p.a.)"},
    "sl_ry": {"pt": "Anos até convergir (juro)", "en": "Years to converge (rate)"},
    "pb_mode": {"pt": "Resultado primário", "en": "Primary balance"},
    "pb_const": {"pt": "Constante", "en": "Constant"},
    "pb_ramp": {"pt": "Rampa até um alvo", "en": "Ramp to a target"},
    "pb_ldo": {"pt": "Metas da LDO", "en": "LDO targets"},
    "sl_pe": {"pt": "Primário alvo (% do PIB)", "en": "Target primary (% of GDP)"},
    "sl_py": {"pt": "Anos até o alvo (primário)", "en": "Years to target (primary)"},
    "ldo_note": {
        "pt": "Metas do governo central no {src}: {path}; depois disso, fica no último valor. A meta é do "
        "governo central e desconta parte dos precatórios; o painel usa o setor público consolidado. Use como referência.",
        "en": "Central-government targets in the {src}: {path}; held at the last value afterwards. The target "
        "covers the central government and excludes part of court-ordered payments; the dashboard uses the "
        "consolidated public sector. Treat as a reference.",
    },
    "sl_prem": {
        "pt": "Prêmio de risco (p.b. de juro por p.p. de dívida)",
        "en": "Risk premium (bp of rate per pp of debt)",
    },
    "prem_help": {
        "pt": "Cada ponto percentual de dívida acima do nível inicial soma esse número de pontos-base ao juro real. "
        "Laubach (2009) estima de 3 a 4 p.b. por p.p. de dívida para os EUA; Baldacci e Kumar (2010) acham efeitos "
        "maiores quando a situação fiscal inicial é pior. Zero desliga o efeito.",
        "en": "Each percentage point of debt above the starting level adds this many basis points to the real rate. "
        "Laubach (2009) estimates 3 to 4 bp per pp of debt for the US; Baldacci and Kumar (2010) find larger effects "
        "when initial fiscal conditions are worse. Zero turns it off.",
    },
    "needed_end": {
        "pt": "Com o juro no neutro ({rn}%): {v}% do PIB",
        "en": "With the rate at neutral ({rn}%): {v}% of GDP",
    },
    "pb_end": {
        "pt": "Primário no fim da trajetória: {v}% do PIB",
        "en": "Primary balance at the end of the path: {v}% of GDP",
    },
    "constant_path": {"pt": "Sem trajetória (tudo constante)", "en": "No paths (all constant)"},
    "share": {"pt": "Compartilhar este cenário", "en": "Share this scenario"},
    "share_note": {
        "pt": "O link abre o simulador já com estes parâmetros. Para baixar o gráfico em PNG, use o ícone de câmera "
        "no canto do gráfico.",
        "en": "The link opens the simulator with these parameters. To download the chart as PNG, use the camera "
        "icon on the chart.",
    },
    "export_src": {
        "pt": "Fonte: BCB/SGS; simulação br-debt-dynamics.streamlit.app",
        "en": "Source: BCB/SGS; simulation at br-debt-dynamics.streamlit.app",
    },
    # composition (v1.2)
    "h5_title": {
        "pt": "Composição da dívida federal em mercado, por indexador",
        "en": "Federal debt held by the market, by indexer",
    },
    "h5_note": {
        "pt": "Participação no estoque de títulos federais em mercado (DPMFi). IPCA = estoque de NTN-B / total em mercado. "
        "Não inclui as operações compromissadas do BC, que também pagam Selic: a exposição à Selic de todo o setor "
        "público é maior.",
        "en": "Share of federal securities held by the market (DPMFi). IPCA = NTN-B stock / total held by the market. "
        "Excludes central bank repos, which also pay the Selic, so the public sector's total Selic exposure is larger.",
    },
    "k_selic": {"pt": "Selic (LFT)", "en": "Selic (LFT)"},
    "k_pre": {"pt": "Prefixado", "en": "Fixed rate"},
    "k_ipca": {"pt": "IPCA (NTN-B)", "en": "IPCA (NTN-B)"},
    "k_fx": {"pt": "Câmbio", "en": "FX"},
    "k_other": {"pt": "Outros", "en": "Other"},
    "m_selic_share": {"pt": "Atrelada à Selic", "en": "Selic-linked"},
    "m_market": {"pt": "DPMFi em mercado", "en": "Debt held by market"},
    "m_per_pp": {"pt": "Selic +1 p.p. custa", "en": "Selic +1 pp costs"},
    "per_pp_unit": {"pt": "% do PIB ao ano", "en": "% of GDP a year"},
    "share_of_stock": {"pt": "% do estoque", "en": "% of stock"},
    # international (v1.2)
    "tab_intl": {"pt": "Comparação", "en": "Peers"},
    "i1_title": {
        "pt": "Dívida bruta do governo geral: 2026 e projeção do FMI para 2031",
        "en": "General government gross debt: 2026 and IMF projection for 2031",
    },
    "i1_note": {
        "pt": "Barra = 2026; losango = 2031. O conceito do FMI inclui as compromissadas do BC na dívida do Brasil, "
        "por isso o número fica acima da DBGG publicada pelo BCB.",
        "en": "Bar = 2026; diamond = 2031. The IMF concept includes central bank repos in Brazil's debt, so the "
        "figure is above the DBGG published by the BCB.",
    },
    "i2_title": {
        "pt": "Quanto cada país gasta com juros (2026)",
        "en": "How much each country spends on interest (2026)",
    },
    "i2_note": {
        "pt": "Juros = resultado primário − resultado nominal, em % do PIB. O tamanho da bolha é a dívida bruta.",
        "en": "Interest = primary balance − overall balance, % of GDP. Bubble size is gross debt.",
    },
    "x_growth": {"pt": "Crescimento real médio 2026–2031 (% a.a.)", "en": "Average real growth 2026–2031 (% p.a.)"},
    "y_interest": {"pt": "Juros pagos (% do PIB)", "en": "Interest paid (% of GDP)"},
    "debt_2026": {"pt": "2026", "en": "2026"},
    "debt_2031": {"pt": "2031 (projeção)", "en": "2031 (projection)"},
    "ci_country": {"pt": "País", "en": "Country"},
    "ci_debt": {"pt": "Dívida 2026", "en": "Debt 2026"},
    "ci_debt_h": {"pt": "Dívida 2031", "en": "Debt 2031"},
    "ci_change": {"pt": "Variação (p.p.)", "en": "Change (pp)"},
    "ci_primary": {"pt": "Primário 2026", "en": "Primary 2026"},
    "ci_int": {"pt": "Juros 2026", "en": "Interest 2026"},
    "ci_g": {"pt": "PIB real (média)", "en": "Real GDP (avg)"},
    "intl_src": {"pt": "Fonte: ", "en": "Source: "},
    # methodology / footer
    "meth_note": {
        "pt": "Tradução da metodologia original em inglês (docs/methodology.md).",
        "en": "",
    },
    "f_dbgg": {"pt": "dívida bruta, DBGG", "en": "gross debt, DBGG"},
    "f_primary_nfsp": {"pt": "NFSP primária", "en": "primary NFSP"},
    "f_nominal_nfsp": {"pt": "NFSP nominal", "en": "nominal NFSP"},
    "f_dlsp": {"pt": "dívida líquida, DLSP", "en": "net debt, DLSP"},
    "f_gdp_12m": {"pt": "PIB 12 meses", "en": "12-month GDP"},
    "f_ipca": {"pt": "IPCA", "en": "IPCA"},
    "f_selic": {"pt": "meta Selic", "en": "Selic target"},
    "f_dpmf_selic_share": {"pt": "DPMFi % Selic", "en": "DPMFi % Selic"},
    "f_dpmf_pre_share": {"pt": "DPMFi % prefixado", "en": "DPMFi % fixed rate"},
    "f_dpmf_fx_share": {"pt": "DPMFi % câmbio", "en": "DPMFi % FX"},
    "f_dpmf_ntnb": {"pt": "estoque NTN-B", "en": "NTN-B stock"},
    "f_dpmf_market": {"pt": "DPMFi em mercado", "en": "DPMFi held by market"},
    "tab_title": {
        "pt": "Dívida pública do Brasil · r < g",
        "en": "Brazil public debt · r < g",
    },
    "sources": {"pt": "Fontes", "en": "Sources"},
    "updated": {"pt": "Última atualização dos dados", "en": "Data last updated"},
    "last_obs": {"pt": "último dado", "en": "last observation"},
}


def lang() -> str:
    return st.session_state.get("lang") or "pt"


def tr(key: str) -> str:
    return T[key][lang()]


def fmt(x: float, nd: int = 1) -> str:
    s = f"{x:,.{nd}f}"
    if lang() == "pt":
        s = s.replace(",", "§").replace(".", ",").replace("§", ".")
    return s


# --------------------------------------------------------------------------- #
# Data
# --------------------------------------------------------------------------- #


@st.cache_data(ttl=24 * 3600, show_spinner=False)
def get_data(version: int = 0, keys: tuple[str, ...] = tuple(SERIES)):
    """``keys`` is part of the cache key: adding a series to SERIES invalidates old caches."""
    try:
        panel, source = load_panel(), "sgs"
    except Exception:  # offline and no cache: fall back to the committed sample
        panel, source = load_sample(), "sample"
    return panel, build_indicators(panel), last_updated(), source


# --------------------------------------------------------------------------- #
# Plot helpers
# --------------------------------------------------------------------------- #


def styled(fig: go.Figure, ytitle: str, height: int = 420) -> go.Figure:
    fig.update_layout(
        height=height,
        margin=dict(l=10, r=10, t=10, b=10),
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(color=INK2, size=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0,
                    font=dict(size=11), itemwidth=30),
        hovermode="x unified",
        separators=",." if lang() == "pt" else ".,",
    )
    fig.update_xaxes(showgrid=False, linecolor=AXIS, ticks="outside", tickcolor=AXIS)
    fig.update_yaxes(
        title=dict(text=ytitle, font=dict(size=11)),
        gridcolor=GRID,
        zerolinecolor=AXIS,
        zerolinewidth=1,
    )
    return fig


def chart(fig: go.Figure, title: str, ytitle: str, height: int = 420, export: str | None = None,
          subtitle: str = "", source: str = "") -> None:
    """Render a figure with its title as page text, so it wraps on narrow screens.

    With ``export`` (a file name) the chart gets a camera button that saves a
    PNG. The PNG is taken from the chart as drawn, so title, ``subtitle`` and
    ``source`` are drawn inside the figure instead of as page text.
    """
    fig = styled(fig, ytitle, height)
    if not export:
        st.markdown(f"##### {title}")
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False, "responsive": True})
        return

    head = f"<b>{title}</b>" + (f"<br><span style='font-size:12px;color:{INK2}'>{subtitle}</span>" if subtitle else "")
    fig.update_layout(
        title=dict(text=head, x=0.01, xanchor="left", y=0.97, yanchor="top",
                   font=dict(family="Georgia, serif", size=16, color=INK)),
        margin=dict(t=95 if subtitle else 70, b=60),
        legend=dict(y=1.0, yanchor="bottom"),
    )
    if source:
        fig.add_annotation(text=source, xref="paper", yref="paper", x=0, y=0, yshift=-45,
                           xanchor="left", yanchor="top", showarrow=False, font=dict(size=10, color=INK2))
    st.plotly_chart(fig, width="stretch", config={
        "displayModeBar": True, "displaylogo": False, "responsive": True,
        "modeBarButtonsToRemove": ["zoom2d", "pan2d", "select2d", "lasso2d", "zoomIn2d", "zoomOut2d",
                                   "autoScale2d", "resetScale2d", "toggleSpikelines",
                                   "hoverClosestCartesian", "hoverCompareCartesian"],
        "toImageButtonOptions": {"format": "png", "filename": export, "width": 1200, "height": 750, "scale": 2},
    })


def runs(mask: pd.Series) -> list[tuple[pd.Timestamp, pd.Timestamp]]:
    """Contiguous True runs of a boolean monthly series, as (start, end-of-run) pairs."""
    out, start, prev = [], None, None
    for ts, flag in mask.items():
        if flag and start is None:
            start = ts
        if not flag and start is not None:
            out.append((start, ts))
            start = None
        prev = ts
    if start is not None:
        out.append((start, prev + pd.offsets.MonthBegin(1)))
    return out


def line(x, y, name, color, width=2.0, dash=None, hover="%{y:.1f}%"):
    return go.Scatter(
        x=x, y=y, name=name, mode="lines",
        line=dict(color=color, width=width, dash=dash),
        hovertemplate=hover + f"<extra>{name}</extra>",
    )


# --------------------------------------------------------------------------- #
# Tabs
# --------------------------------------------------------------------------- #


def sticky_radio(store: str, label: str, options: list[str], on_change=None) -> str:
    """Horizontal radio whose choice survives a language switch.

    Streamlit recreates a widget when its label changes, which drops a keyed
    value. The choice is kept in ``st.session_state[store]`` instead, and the
    widget key includes the language.
    """
    if store not in st.session_state:
        st.session_state[store] = options[0]
    choice = st.radio(
        label, options, index=options.index(st.session_state[store]),
        format_func=tr, horizontal=True, key=f"{store}__{lang()}",
    )
    if choice != st.session_state[store]:
        st.session_state[store] = choice
        if on_change:
            on_change()
    return choice


def tab_history(ind: pd.DataFrame, panel: pd.DataFrame) -> None:
    last = ind.dropna(subset=["gap_net"]).iloc[-1]
    c = st.columns(4)
    c[0].metric(tr("m_rg"), f"{fmt(last.rg_real * 100)} {tr('pp')}")
    c[1].metric(tr("m_pb"), f"{fmt(last.pb * 100)}% {tr('pct_gdp').replace('% ', '')}")
    c[2].metric(tr("m_pbs"), f"{fmt(last.pb_star_net * 100)}% {tr('pct_gdp').replace('% ', '')}")
    c[3].metric(tr("m_gap"), f"{fmt(last.gap_net * 100)} {tr('pp')}")
    st.caption(f"{tr('last_obs')}: {last.name:%m/%Y} · {tr('net')}")

    # 1. r vs g
    real = sticky_radio("h_measure", tr("measure"), ["real", "nominal"]) == "real"
    rcol, gcol, rg = ("r", "g", "rg_real") if real else ("i", "gamma", "rg_nominal")
    x = ind[[rcol, gcol]].dropna()
    fig = go.Figure()
    for a, b in runs(ind.loc[x.index, rg] > 0):
        fig.add_vrect(x0=a, x1=b, fillcolor=CRITICAL, opacity=0.08, line_width=0, layer="below")
    fig.add_trace(line(x.index, x[rcol] * 100, tr("rate"), BLUE))
    fig.add_trace(line(x.index, x[gcol] * 100, tr("growth"), ORANGE))
    chart(fig, tr("h1_title"), "% a.a." if lang() == "pt" else "% p.a.")
    st.caption(tr("h1_note"))

    # 2. primary vs stabilising
    k = sticky_radio("h_concept", tr("debt_concept"), ["net", "gross"])
    y = ind[["pb", f"pb_star_{k}", f"gap_{k}"]].dropna() * 100
    gap = y[f"gap_{k}"]
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=y.index, y=gap, name=tr("gap"), showlegend=False,
        marker=dict(color=[CRITICAL if v > 0 else GOOD for v in gap], opacity=0.45, line_width=0),
        hovertemplate="%{y:.1f} p.p.<extra>" + tr("gap") + "</extra>",
    ))
    fig.add_trace(line(y.index, y["pb"], tr("pb"), BLUE, width=2.5))
    fig.add_trace(line(y.index, y[f"pb_star_{k}"], tr("pbs"), GREY, dash="dash"))
    fig.update_layout(bargap=0)
    chart(fig, tr("h2_title"), tr("pct_gdp"))
    st.caption(tr("h2_note"))
    if k == "gross":
        st.info(tr("gross_warn"))

    # 3. debt levels
    d = (ind[["d_gross", "d_net"]] * 100).dropna(how="all")
    fig = go.Figure()
    fig.add_trace(line(d.index, d["d_gross"], tr("dbgg"), BLUE))
    fig.add_trace(line(d.index, d["d_net"], tr("dlsp"), ORANGE))
    chart(fig, tr("h3_title"), tr("pct_gdp"))

    # 4. decomposition (v1.1)
    split = sticky_radio("h_split", tr("split"), ["split_real", "split_nominal"])
    dec = decompose(ind, debt=k, split=split.removeprefix("split_")) * 100
    colors = dict(zip(COMPONENTS, [BLUE, ORANGE, AQUA, YELLOW]))
    fig = go.Figure()
    for c in COMPONENTS:
        name = tr(f"c_{c}")
        fig.add_trace(go.Bar(
            x=dec.index, y=dec[c], name=name, marker=dict(color=colors[c], line=dict(color="white", width=1)),
            hovertemplate="%{y:+.1f} p.p.<extra>" + name + "</extra>",
        ))
    fig.add_trace(go.Scatter(
        x=dec.index, y=dec["delta"], name=tr("c_delta"), mode="markers",
        marker=dict(symbol="diamond", size=9, color=INK, line=dict(color="white", width=1.5)),
        hovertemplate="%{y:+.1f} p.p.<extra>" + tr("c_delta") + "</extra>",
    ))
    fig.update_layout(barmode="relative", bargap=0.25)
    fig.update_xaxes(dtick=2)
    chart(fig, tr("h4_title") + f" · {tr(k)}", tr("pp"), height=460)
    st.caption(tr("h4_note"))
    with st.expander(tr("table")):
        tbl = dec.rename(columns={"d_prev": "d(t−1)", "d": "d(t)", "delta": "Δd",
                                  **{c: tr(f"c_{c}") for c in COMPONENTS}})
        tbl.index.name = tr("year")
        st.dataframe(tbl.sort_index(ascending=False).style.format("{:.1f}"), width="stretch")

    # 5. composition by indexer (v1.2)
    if available(panel):
        history_composition(panel)


def history_composition(panel: pd.DataFrame) -> None:
    comp = composition(panel)
    exp = selic_exposure(panel)
    last = exp.index[-1]
    colors = dict(zip(SHARES, [CRITICAL, BLUE, AQUA, YELLOW, GREY]))
    fig = go.Figure()
    for k in SHARES:
        name = tr(f"k_{k}")
        fig.add_trace(go.Scatter(
            x=comp.index, y=comp[k], name=name, mode="lines", stackgroup="one",
            line=dict(width=0.5, color=colors[k]), fillcolor=colors[k],
            hovertemplate="%{y:.1f}%<extra>" + name + "</extra>",
        ))
    fig.update_yaxes(range=[0, 100])
    chart(fig, tr("h5_title"), tr("share_of_stock"), height=440, export="br-debt-indexadores",
          subtitle=f"{tr('last_obs')}: {last:%m/%Y}", source="BCB/SGS 4177, 4178, 4173, 10642, 4154")
    c = st.columns(3)
    c[0].metric(tr("m_selic_share"), f"{fmt(comp.loc[last, 'selic'])}% {tr('share_of_stock').replace('% ', '')}")
    c[1].metric(tr("m_market"), f"{fmt(exp.loc[last, 'market'])}% {tr('pct_gdp').replace('% ', '')}")
    c[2].metric(tr("m_per_pp"), f"{fmt(exp.loc[last, 'per_pp'], 2)}% {tr('per_pp_unit').replace('% ', '')}")
    st.caption(tr("h5_note"))


def _apply_scenario(ind: pd.DataFrame) -> None:
    """Callback: reset the sliders to the selected scenario and debt concept."""
    inp = SCENARIOS[st.session_state.sim_scenario].apply(base_inputs(ind, st.session_state.sim_concept))
    st.session_state.sl_r = round(inp.r * 100, 1)
    st.session_state.sl_g = round(inp.g * 100, 1)
    st.session_state.sl_pb = round(inp.pb * 100, 1)
    st.session_state.sl_d0 = round(inp.d0 * 100, 1)


# Simulator state that travels in the share link: URL key -> (session key, type, min, max).
QUERY = {
    "r": ("sl_r", float, -5.0, 20.0),
    "g": ("sl_g", float, -5.0, 10.0),
    "pb": ("sl_pb", float, -10.0, 10.0),
    "d0": ("sl_d0", float, 20.0, 150.0),
    "rn": ("sl_rn", float, -2.0, 12.0),
    "ry": ("sl_ry", int, 1, 10),
    "pe": ("sl_pe", float, -5.0, 8.0),
    "py": ("sl_py", int, 1, 10),
    "pr": ("sl_prem", float, 0.0, 10.0),
}
MODES = {
    "c": ("sim_concept", ["net", "gross"]),
    "rm": ("sim_rmode", ["r_const", "r_conv"]),
    "pm": ("sim_pbmode", ["pb_const", "pb_ramp", "pb_ldo"]),
}
SHORT = {"r_const": "const", "r_conv": "conv", "pb_const": "const", "pb_ramp": "ramp", "pb_ldo": "ldo"}


def _init_simulator(ind: pd.DataFrame) -> None:
    """First run of a session: base case, then any parameters from the URL."""
    st.session_state.sim_concept = "net"
    st.session_state.sim_scenario = "base"
    st.session_state.sim_rmode = "r_const"
    st.session_state.sim_pbmode = "pb_const"
    st.session_state.sl_rn, st.session_state.sl_ry = 5.0, 4
    st.session_state.sl_pe, st.session_state.sl_py = 2.0, 4
    st.session_state.sl_prem = 0.0
    qp = st.query_params
    if qp.get("c") in ("net", "gross"):
        st.session_state.sim_concept = qp["c"]
    _apply_scenario(ind)
    for q, (store, options) in MODES.items():
        if q == "c":
            continue
        match = [o for o in options if SHORT[o] == qp.get(q)]
        if match:
            st.session_state[store] = match[0]
    for q, (key, typ, lo, hi) in QUERY.items():
        try:
            st.session_state[key] = min(max(typ(float(qp[q])), lo), hi)
        except (KeyError, ValueError):
            pass


def share_link() -> str:
    params = {"tab": "sim", "lang": lang()}
    for q, (store, _) in MODES.items():
        v = st.session_state[store]
        params[q] = SHORT.get(v, v)
    for q, (key, typ, _, _) in QUERY.items():
        v = st.session_state[key]
        params[q] = str(int(v)) if typ is int else f"{v:g}"
    return f"{APP_URL}/?{urlencode(params)}"


def tab_simulator(ind: pd.DataFrame) -> None:
    if "sl_r" not in st.session_state:
        _init_simulator(ind)

    year0 = ind.index[-1].year
    left, right = st.columns([1, 2], gap="large")
    with left:
        sticky_radio("sim_concept", tr("debt_concept"), ["net", "gross"], lambda: _apply_scenario(ind))
        st.selectbox(
            tr("scenario"), list(SCENARIOS), key="sim_scenario",
            format_func=lambda k: getattr(SCENARIOS[k], f"label_{lang()}"),
            on_change=_apply_scenario, args=(ind,),
        )
        r = st.slider(tr("sl_r"), -5.0, 20.0, step=0.1, format="%.1f", key="sl_r")
        g = st.slider(tr("sl_g"), -5.0, 10.0, step=0.1, format="%.1f", key="sl_g")
        pb = st.slider(tr("sl_pb"), -10.0, 10.0, step=0.1, format="%.1f", key="sl_pb")
        d0 = st.slider(tr("sl_d0"), 20.0, 150.0, step=0.5, format="%.1f", key="sl_d0")
        if st.session_state.sim_concept == "gross":
            st.info(tr("gross_warn"))

        st.markdown(f"**{tr('paths')}**")
        st.caption(tr("paths_note"))
        rmode = sticky_radio("sim_rmode", tr("r_mode"), ["r_const", "r_conv"])
        if rmode == "r_conv":
            rn = st.slider(tr("sl_rn"), -2.0, 12.0, step=0.1, format="%.1f", key="sl_rn")
            ry = st.slider(tr("sl_ry"), 1, 10, key="sl_ry")
        pbmode = sticky_radio("sim_pbmode", tr("pb_mode"), ["pb_const", "pb_ramp", "pb_ldo"])
        if pbmode == "pb_ramp":
            pe = st.slider(tr("sl_pe"), -5.0, 8.0, step=0.1, format="%.1f", key="sl_pe")
            py = st.slider(tr("sl_py"), 1, 10, key="sl_py")
        elif pbmode == "pb_ldo":
            path = "; ".join(f"{y}: {fmt(v * 100, 2)}%" for y, v in LDO_TARGETS.items())
            st.caption(tr("ldo_note").format(src=LDO_SOURCE, path=path))
        prem = st.slider(tr("sl_prem"), 0.0, 10.0, step=0.5, format="%.1f", key="sl_prem",
                         help=tr("prem_help"))

    r_path = glide(r / 100, rn / 100, ry) if rmode == "r_conv" else r / 100
    if pbmode == "pb_ramp":
        pb_path = glide(pb / 100, pe / 100, py)
    elif pbmode == "pb_ldo":
        pb_path = ldo_path(pb / 100, year0 + 1)
    else:
        pb_path = pb / 100
    inp = Inputs(d0=d0 / 100, r=r_path, g=g / 100, pb=pb_path, premium=prem / 100)
    custom = rmode != "r_const" or pbmode != "pb_const" or prem > 0
    pb_star = stabilizing_primary(d0 / 100, r / 100, g / 100) * 100

    with right:
        extra = ""
        if rmode == "r_conv":
            v = stabilizing_primary(d0 / 100, rn / 100, g / 100) * 100
            extra += f"<div style='color:{INK};font-size:1rem;margin-top:4px'>{tr('needed_end').format(rn=fmt(rn), v=fmt(v))}</div>"
        if pbmode != "pb_const":
            extra += f"<div style='color:{INK2};font-size:0.9rem'>{tr('pb_end').format(v=fmt(float(pb_path[-1]) * 100))}</div>"
        st.markdown(
            f"""<div style="border-left:4px solid {BLUE};padding:6px 14px;margin-bottom:8px">
            <div style="color:{INK2};font-size:0.95rem">{tr('needed')}</div>
            <div style="color:{INK};font-size:2.2rem;font-weight:600;line-height:1.2">
            {fmt(pb_star)}% {tr('pct_gdp').replace('% ', '')}</div>
            <div style="color:{INK2};font-size:0.9rem">
            {tr('needed_vs').format(pb=fmt(pb) + '%', gap=fmt(pb_star - pb))}</div>{extra}</div>""",
            unsafe_allow_html=True,
        )
        st.caption(tr("needed_note"))

        shocks = calibrate_shocks(ind)
        paths = simulate(inp, shocks, n_paths=1000, seed=0)
        fan = fan_chart(paths) * 100
        det = project(**vars(inp)) * 100
        xs = [year0 + t for t in det.index]

        fig = go.Figure()
        for lo_, hi_, alpha, name in (("p10", "p90", 0.12, tr("band90")), ("p25", "p75", 0.25, tr("band75"))):
            fig.add_trace(go.Scatter(x=xs, y=fan[hi_], mode="lines", line=dict(width=0),
                                     showlegend=False, hoverinfo="skip"))
            fig.add_trace(go.Scatter(
                x=xs, y=fan[lo_], mode="lines", line=dict(width=0), fill="tonexty",
                fillcolor=f"rgba(37,125,224,{alpha})", name=name,
                customdata=fan[hi_], hovertemplate="%{y:.1f}% – %{customdata:.1f}%<extra>" + name + "</extra>",
            ))
        fig.add_trace(line(xs, fan["p50"], tr("median"), BLUE, width=1.5, dash="dot"))
        if custom:
            flat = project(d0 / 100, r / 100, g / 100, pb / 100) * 100
            fig.add_trace(line(xs, flat, tr("constant_path"), GREY, width=1.5, dash="dash"))
        fig.add_trace(line(xs, det, tr("deterministic"), BLUE, width=3))
        fig.add_hline(y=d0, line=dict(color=GREY, width=1, dash="dash"),
                      annotation_text=tr("start"), annotation_position="bottom right",
                      annotation_font_color=INK2)
        fig.update_xaxes(dtick=2, range=[year0 - 0.3, year0 + len(det) - 0.6])
        chart(fig, tr("s_title") + f" · {tr(st.session_state.sim_concept)}", tr("pct_gdp"), height=500,
              export="br-debt-cenario", subtitle=scenario_label(r, g, pb, d0, rmode, pbmode, prem),
              source=tr("export_src"))

        c = st.columns(3)
        c[0].metric(tr("deterministic") + " · " + tr("in10"), f"{fmt(det.iloc[-1])}%", f"{fmt(det.iloc[-1] - d0)} {tr('pp')}", delta_color="inverse")
        c[1].metric(tr("median") + " · " + tr("in10"), f"{fmt(fan['p50'].iloc[-1])}%")
        c[2].metric(tr("prob_up"), f"{fmt((paths[:, -1] > inp.d0).mean() * 100)}%")
        st.caption(tr("not_forecast"))
        with st.expander(tr("share")):
            st.code(share_link(), language=None, wrap_lines=True)
            st.caption(tr("share_note"))
        with st.expander(tr("mc_exp")):
            st.write(tr("mc_text").format(
                sr=fmt(shocks.sd_r * 100), sg=fmt(shocks.sd_g * 100),
                spb=fmt(shocks.sd_pb * 100), c=fmt(shocks.corr_rg, 2),
            ))


def scenario_label(r, g, pb, d0, rmode, pbmode, prem) -> str:
    """One-line description of the scenario, printed on the exported PNG."""
    ss = st.session_state
    rtxt = f"r {fmt(r)}%"
    if rmode == "r_conv":
        rtxt += f" → {fmt(ss.sl_rn)}% ({ss.sl_ry} {'anos' if lang() == 'pt' else 'yrs'})"
    pbtxt = f"pb {fmt(pb)}%"
    if pbmode == "pb_ramp":
        pbtxt += f" → {fmt(ss.sl_pe)}% ({ss.sl_py} {'anos' if lang() == 'pt' else 'yrs'})"
    elif pbmode == "pb_ldo":
        pbtxt += " → LDO"
    parts = [rtxt, f"g {fmt(g)}%", pbtxt, f"d0 {fmt(d0)}%"]
    if prem > 0:
        parts.append(f"{'prêmio' if lang() == 'pt' else 'premium'} {fmt(prem)} bp/pp")
    return " · ".join(parts)


def tab_international() -> None:
    lg = lang()
    snap = intl.snapshot().sort_values("debt")
    names = [intl.name(c, lg) for c in snap.index]
    is_br = snap.index == "BRA"
    src = tr("intl_src") + (intl.VINTAGE if lg == "pt" else intl.VINTAGE_EN)

    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=names, x=snap["debt"], orientation="h", name=tr("debt_2026"),
        marker=dict(color=[ORANGE if b else BLUE for b in is_br], opacity=0.85, line_width=0),
        hovertemplate="%{x:.1f}%<extra>2026</extra>",
    ))
    fig.add_trace(go.Scatter(
        y=names, x=snap["debt_h"], mode="markers", name=tr("debt_2031"),
        marker=dict(symbol="diamond", size=10, color=INK, line=dict(color="white", width=1.5)),
        hovertemplate="%{x:.1f}%<extra>2031</extra>",
    ))
    fig.update_layout(hovermode="y unified", bargap=0.35)
    fig.update_yaxes(gridcolor="rgba(0,0,0,0)")
    fig.update_xaxes(title=dict(text=tr("pct_gdp"), font=dict(size=11)), showgrid=True, gridcolor=GRID)
    chart(fig, tr("i1_title"), "", height=520, export="br-debt-comparacao-divida", source=src)
    st.caption(tr("i1_note"))

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=snap["growth"], y=snap["interest"], mode="markers+text", text=names,
        textposition="top center", textfont=dict(size=11, color=INK2), showlegend=False,
        marker=dict(size=snap["debt"] / 4, sizemin=6, color=[ORANGE if b else BLUE for b in is_br],
                    opacity=0.75, line=dict(color="white", width=1)),
        customdata=snap["debt"],
        hovertemplate="%{text}<br>" + tr("y_interest") + ": %{y:.1f}%<br>g: %{x:.1f}%<br>"
        + tr("ci_debt") + ": %{customdata:.0f}%<extra></extra>",
    ))
    fig.update_layout(hovermode="closest")
    fig.update_xaxes(title=dict(text=tr("x_growth"), font=dict(size=11)))
    chart(fig, tr("i2_title"), tr("y_interest"), height=480, export="br-debt-comparacao-juros", source=src)
    st.caption(tr("i2_note"))

    with st.expander(tr("table")):
        tbl = snap.sort_values("debt", ascending=False)
        tbl = pd.DataFrame({
            tr("ci_country"): [intl.name(c, lg) for c in tbl.index],
            tr("ci_debt"): tbl["debt"], tr("ci_debt_h"): tbl["debt_h"], tr("ci_change"): tbl["change"],
            tr("ci_primary"): tbl["primary"], tr("ci_int"): tbl["interest"], tr("ci_g"): tbl["growth"],
        }).set_index(tr("ci_country"))
        st.dataframe(tbl.style.format("{:.1f}"), width="stretch")


def tab_methodology() -> None:
    if tr("meth_note"):
        st.caption(tr("meth_note"))
    name = "methodology.pt.md" if lang() == "pt" else "methodology.md"
    st.markdown((ROOT / "docs" / name).read_text(encoding="utf-8"))


def footer(updated, source: str) -> None:
    st.divider()
    codes = " · ".join(f"{SERIES[k].code} ({tr('f_' + k)})" for k in SERIES)
    when = f"{updated:%d/%m/%Y %H:%M} UTC" if updated else "—"
    st.caption(
        f"**{tr('sources')}:** Banco Central do Brasil, SGS — {codes}. "
        f"{intl.VINTAGE if lang() == 'pt' else intl.VINTAGE_EN}. {LDO_SOURCE}.  \n"
        f"**{tr('updated')}:** {when}. "
        "[github.com/Achnitz/br-debt-dynamics](https://github.com/Achnitz/br-debt-dynamics) · MIT"
    )
    if source == "sample":
        st.warning(tr("sample_warn"))


# --------------------------------------------------------------------------- #
# Page
# --------------------------------------------------------------------------- #


def main() -> None:
    st.set_page_config(
        page_title=tr("tab_title"),
        page_icon=str(ROOT / "assets" / "favicon.png"),
        layout="wide",
    )
    if "lang" not in st.session_state:
        st.session_state.lang = "en" if st.query_params.get("lang") == "en" else "pt"
    if "data_version" not in st.session_state:
        st.session_state.data_version = 0

    head, ctrl = st.columns([4, 1])
    with ctrl:
        st.segmented_control(
            tr("lang"), ["pt", "en"], key="lang", format_func=str.upper,
            selection_mode="single", label_visibility="collapsed",
        )
        if st.button(tr("refresh"), width="stretch"):
            try:
                refresh()
                st.session_state.data_version += 1
                st.toast(tr("refreshed"))
            except Exception as e:  # network problems should not kill the app
                st.error(tr("refresh_fail") + str(e))
    with head:
        st.title(tr("title"))
        st.write(tr("subtitle"))

    panel, ind, updated, source = get_data(st.session_state.data_version, tuple(SERIES))

    labels = [tr("tab_hist"), tr("tab_sim"), tr("tab_intl"), tr("tab_meth")]
    start = {"sim": 1, "peers": 2}.get(st.query_params.get("tab", ""), 0)
    t1, t2, t3, t4 = st.tabs(labels, default=labels[start])
    with t1:
        tab_history(ind, panel)
    with t2:
        tab_simulator(ind)
    with t3:
        tab_international()
    with t4:
        tab_methodology()
    footer(updated, source)


main()
