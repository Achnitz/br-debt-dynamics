"""Streamlit dashboard: Brazilian public debt sustainability (r < g).

Run locally with ``streamlit run app.py``.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))  # works without `pip install -e .` (e.g. Streamlit Cloud)

import pandas as pd  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from br_debt.data import last_updated, load_panel, load_sample, refresh  # noqa: E402
from br_debt.debt import build_indicators, stabilizing_primary  # noqa: E402
from br_debt.decomposition import COMPONENTS, decompose  # noqa: E402
from br_debt.projection import (  # noqa: E402
    SCENARIOS,
    Inputs,
    base_inputs,
    calibrate_shocks,
    fan_chart,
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
def get_data(version: int = 0):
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


def chart(fig: go.Figure, title: str, ytitle: str, height: int = 420) -> None:
    """Render a figure with its title as page text, so it wraps on narrow screens."""
    st.markdown(f"##### {title}")
    st.plotly_chart(
        styled(fig, ytitle, height), width="stretch",
        config={"displayModeBar": False, "responsive": True},
    )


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


def tab_history(ind: pd.DataFrame) -> None:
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


def _apply_scenario(ind: pd.DataFrame) -> None:
    """Callback: reset the sliders to the selected scenario and debt concept."""
    inp = SCENARIOS[st.session_state.sim_scenario].apply(base_inputs(ind, st.session_state.sim_concept))
    st.session_state.sl_r = round(inp.r * 100, 1)
    st.session_state.sl_g = round(inp.g * 100, 1)
    st.session_state.sl_pb = round(inp.pb * 100, 1)
    st.session_state.sl_d0 = round(inp.d0 * 100, 1)


def tab_simulator(ind: pd.DataFrame) -> None:
    if "sl_r" not in st.session_state:
        st.session_state.sim_concept = "net"
        st.session_state.sim_scenario = "base"
        _apply_scenario(ind)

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

    inp = Inputs(d0=d0 / 100, r=r / 100, g=g / 100, pb=pb / 100)
    pb_star = stabilizing_primary(inp.d0, inp.r, inp.g) * 100

    with right:
        st.markdown(
            f"""<div style="border-left:4px solid {BLUE};padding:6px 14px;margin-bottom:8px">
            <div style="color:{INK2};font-size:0.95rem">{tr('needed')}</div>
            <div style="color:{INK};font-size:2.2rem;font-weight:600;line-height:1.2">
            {fmt(pb_star)}% {tr('pct_gdp').replace('% ', '')}</div>
            <div style="color:{INK2};font-size:0.9rem">
            {tr('needed_vs').format(pb=fmt(pb) + '%', gap=fmt(pb_star - pb))}</div></div>""",
            unsafe_allow_html=True,
        )
        st.caption(tr("needed_note"))

        shocks = calibrate_shocks(ind)
        paths = simulate(inp, shocks, n_paths=1000, seed=0)
        fan = fan_chart(paths) * 100
        det = project(**vars(inp)) * 100
        year0 = ind.index[-1].year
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
        fig.add_trace(line(xs, det, tr("deterministic"), BLUE, width=3))
        fig.add_hline(y=d0, line=dict(color=GREY, width=1, dash="dash"),
                      annotation_text=tr("start"), annotation_position="bottom right",
                      annotation_font_color=INK2)
        fig.update_xaxes(dtick=2, range=[year0 - 0.3, year0 + len(det) - 0.6])
        chart(fig, tr("s_title"), tr("pct_gdp"), height=460)

        c = st.columns(3)
        c[0].metric(tr("deterministic") + " · " + tr("in10"), f"{fmt(det.iloc[-1])}%", f"{fmt(det.iloc[-1] - d0)} {tr('pp')}", delta_color="inverse")
        c[1].metric(tr("median") + " · " + tr("in10"), f"{fmt(fan['p50'].iloc[-1])}%")
        c[2].metric(tr("prob_up"), f"{fmt((paths[:, -1] > inp.d0).mean() * 100)}%")
        st.caption(tr("not_forecast"))
        with st.expander(tr("mc_exp")):
            st.write(tr("mc_text").format(
                sr=fmt(shocks.sd_r * 100), sg=fmt(shocks.sd_g * 100),
                spb=fmt(shocks.sd_pb * 100), c=fmt(shocks.corr_rg, 2),
            ))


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
        f"**{tr('sources')}:** Banco Central do Brasil, SGS — {codes}.  \n"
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
        st.session_state.lang = "pt"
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

    panel, ind, updated, source = get_data(st.session_state.data_version)

    t1, t2, t3 = st.tabs([tr("tab_hist"), tr("tab_sim"), tr("tab_meth")])
    with t1:
        tab_history(ind)
    with t2:
        tab_simulator(ind)
    with t3:
        tab_methodology()
    footer(updated, source)


main()
