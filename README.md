# br-debt-dynamics

[![Open the app](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://br-debt-dynamics.streamlit.app)

**Live app:** https://br-debt-dynamics.streamlit.app ·
**Paper (PT):** [docs/paper.md](docs/paper.md) · [PDF](docs/paper.pdf) ·
**Write-up (PT):** [Substack](https://achnitz.substack.com/p/para-estabilizar-a-divida-o-proximo)

**Is Brazil's public debt on a sustainable path?** A dashboard of the
interest–growth differential (r − g), the debt-stabilising primary balance
and 10-year debt projections, built only on public Banco Central do Brasil
data.

![Simulator tab](docs/img/simulator.png)

## The question

The debt-to-GDP ratio moves with three variables: the effective interest rate
on debt (r), GDP growth (g) and the primary balance (pb):

$$
d_t = \frac{1 + r_t}{1 + g_t}\, d_{t-1} - pb_t
$$

When r < g, debt shrinks as a share of GDP even with a zero primary balance
(Domar, 1944; Blanchard, 2019). When r > g, only primary surpluses keep it
from rising. This project measures which regime Brazil is in, how large the
fiscal effort needed to stabilise debt is, and where debt goes under
alternative scenarios.

**Snapshot (October 2026, net debt):**

| | |
|---|---|
| Real r − g | 6.2 pp |
| Primary balance (12m) | −0.4% of GDP |
| Debt-stabilising primary balance | 4.0% of GDP |
| Primary gap | 4.4 pp of GDP |
| Months with r > g, 2003–2026 | 75% |

![History tab](docs/img/history.png)

## What the app shows

- **History.**
  - r vs. g, real or nominal, with r > g periods shaded.
  - Actual vs. debt-stabilising primary balance, with the gap as bars.
  - Gross (DBGG) and net (DLSP) debt.
  - *(v1.1)* Annual decomposition of the change in debt into interest,
    growth, primary and stock-flow effects.
  - *(v1.2)* Composition of federal debt held by the market by indexer
    (Selic, fixed rate, IPCA, FX) and what a 1 pp higher Selic costs in
    interest, in % of GDP.
- **Simulator.**
  - Sliders for r, g, pb and initial debt.
  - Base, optimistic and stress scenarios.
  - The primary balance needed to stabilise debt.
  - A deterministic path and a Monte Carlo fan chart: 1,000 paths with
    correlated r–g shocks, p10–p90 and p25–p75 bands.
  - *(v1.2)* Paths instead of constants: the real rate converging to a
    neutral level in N years (the box then also shows the stabilising
    primary at the neutral rate), a primary ramp to a target, or the PLDO
    2027 targets.
  - *(v1.2)* Optional risk-premium feedback: the real rate rises by β basis
    points for each point of debt above the start.
  - *(v1.2)* A share link that reopens the simulator with the same
    parameters, and PNG export of the chart with the scenario printed on it.
- **Peers** *(v1.2)*. Brazil against 11 emerging and 2 advanced economies
  (IMF Fiscal Monitor and WEO, October 2026): gross debt in 2026 and 2031,
  and interest paid versus growth.
- **Methodology.** The full [methodology](docs/methodology.md), rendered.

The interface switches between Portuguese and English.

## How to run

Requires Python 3.11+.

```bash
git clone https://github.com/Achnitz/br-debt-dynamics.git
cd br-debt-dynamics
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

python -m br_debt.data --metadata   # check official SGS names for every code
python -m br_debt.data --refresh    # download all series into data/*.parquet
streamlit run app.py
```

Without network access the app falls back to the bundled sample
(`data/sample.parquet`, 2015–2024).

Run the tests:

```bash
pytest              # offline: identities, data checks, projections, app smoke tests
pytest -m network   # live check of official SGS series names
```

The tests check the identities the methodology relies on:
- pb\* = 0 when r = g;
- debt stays constant at pb\* (tolerance 1e-9);
- monotonic paths when pb = 0;
- (1+i)/(1+γ) = (1+r)/(1+g) with a common deflator;
- sign agreement of nominal and real differentials in the data.

### Deploy on Streamlit Community Cloud

The app is deployed at
<https://br-debt-dynamics.streamlit.app>. To deploy
your own copy:

1. Push the repository to GitHub.
2. On [share.streamlit.io](https://share.streamlit.io), create an app pointing
   to `app.py` on the main branch.
3. Dependencies come from `requirements.txt`. `app.py` adds `src/` to the
   path, so no package install step is needed.

The data cache is not committed. On first load the app downloads the series
from the SGS API, then caches them for 24 hours.

## Data sources

All series are public, from the Banco Central do Brasil
[SGS](https://www3.bcb.gov.br/sgspub). Official names were checked against
SGS metadata before any calculation.

| Key | SGS code | Series | Unit |
|---|---|---|---|
| `dbgg` | 13762 | General government gross debt (2008 methodology) | % GDP |
| `dlsp` | 4513 | Consolidated public sector net debt | % GDP |
| `primary_nfsp` | 5793 | NFSP excl. FX devaluation, 12m flow, primary result | % GDP |
| `nominal_nfsp` | 5727 | NFSP excl. FX devaluation, 12m flow, nominal result | % GDP |
| `gdp_12m` | 4382 | GDP, 12-month sum, current prices | R$ million |
| `ipca` | 433 | IPCA consumer price index | % m/m |
| `selic` | 432 | Selic policy rate target (end of month) | % p.a. |
| `dpmf_selic_share` | 4177 | Federal debt held by market, Selic-linked share | % |
| `dpmf_pre_share` | 4178 | Federal debt held by market, fixed-rate share | % |
| `dpmf_fx_share` | 4173 | Federal debt held by market, FX-linked share | % |
| `dpmf_ntnb` | 10642 | Federal debt held by market, NTN-B (IPCA) stock | R$ million |
| `dpmf_market` | 4154 | Federal debt held by market, total stock | R$ million |

Peer comparison: IMF DataMapper, October 2026 vintage, committed in
`data/imf_peers.csv` (`G_XWDG_G01_GDP_PT`, `GGXONLB_G01_GDP_PT`,
`GGXCNL_G01_GDP_PT`, `NGDP_RPCH`). Refresh with
`python -m br_debt.international --refresh`.

LDO targets: PLDO 2027, sent to Congress in April 2026 (central government,
0.50% / 1.00% / 1.25% / 1.50% of GDP in 2027–2030). They live in
`LDO_TARGETS` in `src/br_debt/projection.py`; edit them when a new LDO comes
out.

## Methodology in brief

- **Primary balance:** pb = −NFSP primary. The NFSP is reported with positive
  = deficit.
- **Interest:** nominal NFSP − primary NFSP, 12-month flow, % of GDP.
- **Implicit nominal rate:** 12-month interest / average DLSP over the
  previous 12 months. Both are net concepts.
- **Nominal growth:** year-on-year change of 12-month nominal GDP.
- **Real terms:** r and g are deflated by the same 12-month IPCA, so the
  differential has the same sign in nominal and real terms.
- **Debt-stabilising primary:** pb\* = d · (r − g)/(1 + g). The primary gap is
  pb\* − pb.
- **Projections:** d[t+1] = d[t] · (1 + r)/(1 + g) − pb. Scenario shifts:

  | Scenario | r | g | pb |
  |---|---|---|---|
  | Optimistic | −1 pp | +1 pp | +1 pp |
  | Stress | +2 pp | −1.5 pp | −0.5 pp |

  The Monte Carlo draws r and g from a bivariate normal calibrated on history
  and pb from an independent normal.

- **Decomposition (v1.1):** Δd = r/(1+g)·d₋₁ − g/(1+g)·d₋₁ − pb + sfa, December
  to December. The stock-flow adjustment (sfa) is the residual. It is
  dominated by the exchange rate: NFSP exclude FX revaluation, and Brazil is
  a net FX creditor. Examples:
  - 2002: +11.3 pp, when depreciation raised FX-linked debt.
  - 2015: −5.7 pp and 2020: −4.9 pp, when depreciation raised the value of
    reserves.

  The real and nominal splits share the same total and residual; only the
  interest/growth split differs.

  ![Decomposition](docs/img/decomposition.png)

Full equations and caveats: [docs/methodology.md](docs/methodology.md).

## Limitations

- **Reserve carry.** The implicit rate on net debt is inflated by the carry
  cost of FX reserves. Its October 2026 value is 13.5% nominal and about 8.5%
  real. Projections on net debt are therefore closer to an upper bound.
- **Gross debt mixes concepts.** The gross-debt view applies the net-debt rate
  to DBGG and is flagged as an approximation.
- **Swap results.** Central bank FX swap results enter nominal interest. This
  pushed the 2015 implicit rate to 25.6%.
- **Exogenous inputs.** r, g and pb are exogenous by default. The optional
  risk-premium feedback is linear and hits the whole stock at once, so it is
  an upper bound on speed. Monte Carlo shocks are independent across years.
- **LDO targets vs. this dashboard.** The targets cover the central
  government and exclude part of court-ordered payments; the dashboard uses
  the consolidated public sector.
- **Selic exposure is a floor.** It covers securities held by the market
  only; central bank repos also pay the Selic.
- **Not a forecast.** This is an educational sensitivity tool, not an official
  forecast. See the National Treasury and the IFI for official projections.

## Paper

The analysis is written up as an academic-style paper, in Portuguese, with
an English abstract:
[*Sustentabilidade da dívida pública brasileira e a condição r < g*](docs/paper.md)
([PDF](docs/paper.pdf)).

It covers:
- a literature review (Domar, Bohn, Blanchard, Escolano);
- the methodology;
- data construction;
- results with four figures;
- limitations and a research agenda.

To rebuild the PDF from the Markdown source:

```bash
pip install -e ".[paper]" && playwright install chromium
python scripts/build_paper.py
```

## Project layout

```
app.py                  Streamlit app
src/br_debt/series.py   SGS series dictionary (code, official name, unit, transform)
src/br_debt/data.py     download, validation, parquet cache, metadata check
src/br_debt/debt.py     identities: implicit rate, r − g, pb*, primary gap
src/br_debt/projection.py  scenarios, Monte Carlo, fan chart
src/br_debt/decomposition.py  annual decomposition of debt changes (v1.1)
src/br_debt/composition.py    debt composition by indexer, Selic exposure (v1.2)
src/br_debt/international.py  IMF peer comparison (v1.2)
data/imf_peers.csv      IMF snapshot, October 2026 vintage
docs/methodology.md     full methodology
docs/paper.md, paper.pdf  academic paper (PT, English abstract)
scripts/build_paper.py  rebuilds the paper PDF
tests/                  pytest suite
```

## Resumo em português

**Pergunta.** A dívida pública brasileira está numa trajetória sustentável?
O painel mede o diferencial entre juros e crescimento (r − g), o resultado
primário que estabiliza a dívida e projeta a razão dívida/PIB por dez anos.
Usa apenas dados públicos do SGS do Banco Central.

**Resultados (outubro de 2026, dívida líquida):**

- O juro real superou o crescimento real em 75% dos meses desde 2003.
- Hoje r − g é de 6,2 p.p.
- Estabilizar a DLSP exigiria superávit primário de 4,0% do PIB. O resultado
  observado é um déficit de 0,4%, o que dá um gap de 4,4 p.p.
- A decomposição anual (v1.1) mostra que o efeito juros eleva a dívida
  líquida em 2 a 5 p.p. do PIB por ano. O ajuste patrimonial é dominado pelo
  câmbio.

**Novidades da v1.2:**

- Trajetórias no simulador: juro convergindo ao neutro, rampa de primário
  ou metas do PLDO 2027.
- Prêmio de risco opcional, que sobe com a dívida.
- Link que reabre o simulador com o mesmo cenário e exportação do gráfico
  em PNG.
- Composição da dívida federal em mercado por indexador e o custo de 1 p.p.
  de Selic.
- Comparação com emergentes pelos dados do FMI (out/2026).

**App online:** https://br-debt-dynamics.streamlit.app

**Como rodar:**
- `pip install -e ".[dev]"`
- `python -m br_debt.data --refresh`
- `streamlit run app.py`

O app tem versões em português e inglês.

**Ressalvas:**
- A taxa implícita sobre a dívida líquida é inflada pelo custo de
  carregamento das reservas internacionais. Por isso, as projeções sobre a
  DLSP funcionam como limite superior.
- A trajetória da dívida bruta é uma aproximação.
- A ferramenta é educacional e não substitui as projeções do Tesouro Nacional
  e da IFI.

O artigo completo, em português, está em [docs/paper.md](docs/paper.md)
([PDF](docs/paper.pdf)). A metodologia, em inglês, está em
[docs/methodology.md](docs/methodology.md).

## References

- Blanchard, O. (2019). Public Debt and Low Interest Rates. *American
  Economic Review*, 109(4), 1197–1229.
- Domar, E. (1944). The "Burden of the Debt" and the National Income.
  *American Economic Review*, 34(4), 798–827.

## License

MIT. See [LICENSE](LICENSE).
