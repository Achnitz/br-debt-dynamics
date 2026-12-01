# Methodology

## 1. Debt dynamics

Let $D_t$ be the nominal stock of public debt, $Y_t$ nominal GDP, $i_t$ the
effective nominal interest rate on debt, and $PB_t$ the primary balance
(revenue minus non-interest spending; positive = surplus). Ignoring
stock-flow adjustments, the government budget constraint is:

$$
D_t = (1 + i_t)\,D_{t-1} - PB_t
$$

Dividing by $Y_t = (1+\gamma_t)\,Y_{t-1}$, where $\gamma_t$ is nominal GDP
growth, and writing lowercase letters for ratios to GDP:

$$
d_t = \frac{1 + i_t}{1 + \gamma_t}\, d_{t-1} - pb_t
$$

The change in the debt ratio is therefore:

$$
\Delta d_t = \frac{i_t - \gamma_t}{1 + \gamma_t}\, d_{t-1} - pb_t
$$

### Real terms

Define real rates with the **same** deflator $\pi_t$:
$1 + r_t = \frac{1+i_t}{1+\pi_t}$ and $1 + g_t = \frac{1+\gamma_t}{1+\pi_t}$.
The deflator cancels out:

$$
\frac{1+i_t}{1+\gamma_t} = \frac{1+r_t}{1+g_t}
\quad\Longrightarrow\quad
d_t = \frac{1 + r_t}{1 + g_t}\, d_{t-1} - pb_t
$$

So the *interest–growth differential* is the same whether measured in
nominal or real terms, as long as both sides use the same deflator.

## 2. The r < g condition

Set $pb = 0$ and hold $r$ and $g$ constant. Then
$d_t = \left(\frac{1+r}{1+g}\right)^t d_0$.

- If $r < g$, the ratio shrinks towards zero **even with zero primary
  surplus**: the economy "grows out" of its debt, and a government can run
  small primary deficits and still keep the ratio stable.
- If $r > g$, the ratio grows exponentially unless the government runs
  primary surpluses.

This is the classic Domar condition, brought back to the centre of the
debate by Blanchard (2019, *Public Debt and Low Interest Rates*, AEA
Presidential Address). For emerging markets such as Brazil, $r > g$ has been
the norm for most of the period, which makes the primary balance the key
policy variable.

## 3. Debt-stabilising primary balance

Setting $\Delta d_t = 0$:

$$
pb^{*}_t = \frac{r_t - g_t}{1 + g_t}\, d_{t-1}
$$

The **primary gap** is $pb^{*}_t - pb_t$: the additional fiscal effort (in
% of GDP) needed to stop the debt ratio from rising. A positive gap means
debt is on a rising path under current conditions.

## 4. Decomposition of debt changes

$$
\Delta d_t =
\underbrace{\frac{r_t}{1+g_t}\, d_{t-1}}_{\text{interest effect}}
\;\underbrace{-\,\frac{g_t}{1+g_t}\, d_{t-1}}_{\text{growth effect}}
\;\underbrace{-\,pb_t}_{\text{primary balance}}
\;+\;\underbrace{sfa_t}_{\text{stock-flow adjustment}}
$$

The stock-flow adjustment (residual) captures everything not explained by
the identity: exchange-rate revaluation of FX-linked debt and assets,
recognition of contingent liabilities ("skeletons"), privatisation revenue,
changes in central bank repo operations, and statistical discrepancies.

## 5. Data and construction

All series come from the Banco Central do Brasil SGS (codes in the README).

| Variable | Construction |
|---|---|
| $d$ (gross) | DBGG, % of GDP (SGS 13762) |
| $d$ (net) | DLSP, % of GDP (SGS 4513) |
| $pb$ | minus NFSP primary result, 12-month flow, % of GDP (SGS 5793). NFSP is reported with positive = deficit; we flip the sign. |
| interest | NFSP nominal minus NFSP primary, 12-month flow, % of GDP (5727 − 5793) |
| $i$ (implicit) | 12-month interest / average net debt over the previous 12 months |
| $\gamma$ | year-on-year growth of 12-month nominal GDP (SGS 4382) |
| $\pi$ | 12-month IPCA (SGS 433) |

## 6. Caveats

1. **Gross vs net concepts.** NFSP interest refers to the consolidated public
   sector's **net** debt, so the implicit rate is computed against DLSP.
   Applying that rate to **gross** debt (DBGG) mixes concepts; we show both
   but flag the gross-debt path as an approximation.
2. **Reserve carry distorts the implicit rate on net debt.** Brazil holds
   large FX reserves that earn far less than domestic debt costs. Because
   net debt nets out these low-yielding assets, the implicit rate on DLSP
   can look much higher than the average cost of gross debt.
3. **Coverage mismatch.** The primary balance (consolidated public sector,
   including state-owned firms and the central bank) does not exactly match
   the coverage of DBGG (general government). Differences are small but
   non-zero.
4. **Deflator.** Real rates use the IPCA rather than the GDP deflator, which
   is only available quarterly. Because both $r$ and $g$ are deflated by the
   same IPCA, the nominal/real equivalence in section 1 holds exactly: the
   growth-adjusted factor, the stabilising primary balance and the sign of
   the differential are the same in nominal and real terms. What is
   approximate is the *level* of each real variable. IPCA-deflated growth
   differs from official real GDP growth whenever consumer prices and the GDP
   deflator diverge: in 2021, for example, it reaches 7.6%, well above
   official real growth, because the GDP deflator rose faster than the IPCA
   amid the commodity price shock.
5. **Timing.** 12-month flows are compared with end-of-period or average
   stocks; small timing mismatches are absorbed by the residual.
6. **Exogenous r and g.** Projections treat $r$, $g$ and $pb$ as exogenous.
   In reality the risk premium rises with debt and fiscal credibility, so
   $r$ is partly endogenous to $d$. A feedback rule is on the roadmap.
7. **Not a forecast.** The simulator is an educational tool to explore
   sensitivities, not an official projection. For official views, see the
   National Treasury and the IFI (Instituição Fiscal Independente).

## References

- Blanchard, O. (2019). Public Debt and Low Interest Rates. *American
  Economic Review*, 109(4), 1197–1229.
- Domar, E. (1944). The "Burden of the Debt" and the National Income.
  *American Economic Review*, 34(4), 798–827.
- Banco Central do Brasil. Estatísticas fiscais: notas metodológicas.
