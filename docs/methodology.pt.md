# Metodologia

## 1. Dinâmica da dívida

Seja $D_t$ o estoque nominal da dívida pública, $Y_t$ o PIB nominal, $i_t$ a
taxa de juros nominal efetiva sobre a dívida e $PB_t$ o resultado primário
(receitas menos despesas não financeiras; positivo = superávit). Ignorando
ajustes patrimoniais, a restrição orçamentária do governo é:

$$
D_t = (1 + i_t)\,D_{t-1} - PB_t
$$

Dividindo por $Y_t = (1+\gamma_t)\,Y_{t-1}$, em que $\gamma_t$ é o crescimento
nominal do PIB, e usando letras minúsculas para razões em relação ao PIB:

$$
d_t = \frac{1 + i_t}{1 + \gamma_t}\, d_{t-1} - pb_t
$$

A variação da razão dívida/PIB é, portanto:

$$
\Delta d_t = \frac{i_t - \gamma_t}{1 + \gamma_t}\, d_{t-1} - pb_t
$$

### Termos reais

Defina as taxas reais com o **mesmo** deflator $\pi_t$:
$1 + r_t = \frac{1+i_t}{1+\pi_t}$ e $1 + g_t = \frac{1+\gamma_t}{1+\pi_t}$.
O deflator se cancela:

$$
\frac{1+i_t}{1+\gamma_t} = \frac{1+r_t}{1+g_t}
\quad\Longrightarrow\quad
d_t = \frac{1 + r_t}{1 + g_t}\, d_{t-1} - pb_t
$$

Assim, o *diferencial entre juros e crescimento* é o mesmo em termos
nominais e reais, desde que os dois lados usem o mesmo deflator.

## 2. A condição r < g

Faça $pb = 0$ e mantenha $r$ e $g$ constantes. Então
$d_t = \left(\frac{1+r}{1+g}\right)^t d_0$.

- Se $r < g$, a razão encolhe em direção a zero **mesmo com superávit
  primário nulo**: a economia "cresce para fora" da dívida, e o governo pode
  ter pequenos déficits primários e ainda manter a razão estável.
- Se $r > g$, a razão cresce exponencialmente, a menos que o governo faça
  superávits primários.

Essa é a clássica condição de Domar, trazida de volta ao centro do debate
por Blanchard (2019, *Public Debt and Low Interest Rates*, discurso
presidencial na AEA). Em economias emergentes como o Brasil, $r > g$ foi a
regra na maior parte do período, o que torna o resultado primário a variável
de política decisiva.

## 3. Resultado primário que estabiliza a dívida

Impondo $\Delta d_t = 0$:

$$
pb^{*}_t = \frac{r_t - g_t}{1 + g_t}\, d_{t-1}
$$

O **gap primário** é $pb^{*}_t - pb_t$: o esforço fiscal adicional (em % do
PIB) necessário para impedir que a razão dívida/PIB suba. Um gap positivo
indica que a dívida está em trajetória de alta nas condições correntes.

## 4. Decomposição da variação da dívida

$$
\Delta d_t =
\underbrace{\frac{r_t}{1+g_t}\, d_{t-1}}_{\text{efeito juros}}
\;\underbrace{-\,\frac{g_t}{1+g_t}\, d_{t-1}}_{\text{efeito crescimento}}
\;\underbrace{-\,pb_t}_{\text{resultado primário}}
\;+\;\underbrace{sfa_t}_{\text{ajuste patrimonial}}
$$

O ajuste patrimonial (resíduo) capta tudo o que a identidade não explica:
reavaliação cambial de dívidas e ativos indexados ao câmbio, reconhecimento
de passivos contingentes ("esqueletos"), receitas de privatização, mudanças
nas operações compromissadas do Banco Central e discrepâncias estatísticas.

## 5. Dados e construção

Todas as séries vêm do SGS do Banco Central do Brasil (códigos no README).

| Variável | Construção |
|---|---|
| $d$ (bruta) | DBGG, % do PIB (SGS 13762) |
| $d$ (líquida) | DLSP, % do PIB (SGS 4513) |
| $pb$ | menos o resultado primário das NFSP, fluxo de 12 meses, % do PIB (SGS 5793). As NFSP são publicadas com positivo = déficit; o sinal é invertido. |
| juros | NFSP nominal menos NFSP primária, fluxo de 12 meses, % do PIB (5727 − 5793) |
| $i$ (implícita) | juros de 12 meses / dívida líquida média dos 12 meses anteriores |
| $\gamma$ | variação interanual do PIB nominal acumulado em 12 meses (SGS 4382) |
| $\pi$ | IPCA acumulado em 12 meses (SGS 433) |

## 6. Ressalvas

1. **Conceitos bruto e líquido.** Os juros das NFSP referem-se à dívida
   **líquida** do setor público consolidado, por isso a taxa implícita é
   calculada sobre a DLSP. Aplicar essa taxa à dívida **bruta** (DBGG)
   mistura conceitos; mostramos as duas, mas sinalizamos a trajetória da
   dívida bruta como aproximação.
2. **O custo das reservas distorce a taxa implícita sobre a dívida
   líquida.** O Brasil mantém reservas cambiais elevadas, que rendem muito
   menos do que custa a dívida doméstica. Como a dívida líquida desconta
   esses ativos de baixo rendimento, a taxa implícita sobre a DLSP pode
   parecer bem mais alta do que o custo médio da dívida bruta.
3. **Diferença de cobertura.** O resultado primário (setor público
   consolidado, incluindo estatais e o Banco Central) não coincide
   exatamente com a cobertura da DBGG (governo geral). As diferenças são
   pequenas, mas não nulas.
4. **Deflator.** As taxas reais usam o IPCA, e não o deflator do PIB, que só
   é trimestral. Como $r$ e $g$ são deflacionados pelo mesmo IPCA, a
   equivalência entre termos nominais e reais da seção 1 vale exatamente: o
   fator ajustado pelo crescimento, o primário que estabiliza a dívida e o
   sinal do diferencial são os mesmos em termos nominais e reais. O que é
   aproximado é o *nível* de cada variável real. O crescimento deflacionado
   pelo IPCA difere do crescimento real oficial do PIB sempre que os preços
   ao consumidor e o deflator do PIB divergem: em 2021, por exemplo, ele
   chega a 7,6%, bem acima do crescimento real oficial, porque o deflator do
   PIB subiu mais que o IPCA com o choque de commodities.
5. **Defasagens.** Fluxos de 12 meses são comparados com estoques de fim de
   período ou médios; pequenos descasamentos de tempo ficam no resíduo.
6. **r e g exógenos.** Por padrão, as projeções tratam $r$, $g$ e $pb$ como
   exógenos. Na prática, o prêmio de risco sobe com a dívida e com a perda
   de credibilidade fiscal, de modo que $r$ é parcialmente endógeno a $d$.
   Desde a v1.2, o simulador tem uma retroalimentação linear opcional
   (seção 7), desligada por padrão.
7. **Não é previsão.** O simulador é uma ferramenta educacional para
   explorar sensibilidades, não uma projeção oficial. Para visões oficiais,
   consulte o Tesouro Nacional e a IFI (Instituição Fiscal Independente).

## 7. Trajetórias, prêmio de risco e comparação (v1.2)

**Trajetórias.** O simulador aceita um valor por ano para $r$ e $pb$.

- *Juro convergindo ao neutro:* $r_t = r_0 + (r^n - r_0)\min(t/N, 1)$, uma
  reta que chega ao juro real neutro $r^n$ no ano $N$ e fica nele. O quadro
  mostra também o $pb^*$ calculado com $r^n$, que é o número do debate
  "1,7% contra 5,5%": o esforço necessário quando o juro normaliza.
- *Rampa de primário:* a mesma regra linear, do $pb$ atual até um alvo.
- *Metas da LDO:* metas de primário do governo central no PLDO 2027
  (abril de 2026): 0,50% do PIB em 2027, 1,00% em 2028, 1,25% em 2029 e
  1,50% em 2030, mantida depois disso. A meta é do governo central e
  desconta parte dos precatórios, enquanto o painel usa o setor público
  consolidado. É uma trajetória de referência.

**Prêmio de risco.** Com retroalimentação $\beta$, o juro de cada ano é
$r_t + \beta\,(d_t - d_0)$. $\beta$ entra em pontos-base de juro real por
ponto percentual de dívida (4 p.b./p.p. equivale a $\beta = 0{,}04$). O
efeito atinge todo o estoque de uma vez, então é um limite superior para a
velocidade com que o prêmio chega à taxa efetiva. Laubach (2009) estima de 3
a 4 p.b. por p.p. para os EUA; Baldacci e Kumar (2010) acham efeitos maiores
quando a situação fiscal inicial é pior. O Monte Carlo aplica a mesma regra
em cada trajetória.

**Composição por indexador.** As participações no estoque de títulos
federais em mercado (DPMFi) vêm das séries SGS 4177 (Selic), 4178
(prefixado) e 4173 (câmbio). O SGS não tem série de participação dos
títulos atrelados ao IPCA, então essa fatia é o estoque de NTN-B (10642)
sobre o total em mercado (4154); o resto (IGP-M, TR) vira "outros". A
exposição à Selic é o estoque atrelado à Selic em % do PIB; uma Selic 1 p.p.
mais alta soma esse valor dividido por 100 aos juros anuais. As
compromissadas do BC também pagam Selic e não entram na conta, então a
exposição é um piso.

**Comparação internacional.** FMI DataMapper, safra de outubro de 2026:
dívida bruta e resultado primário do governo geral (Fiscal Monitor),
resultado nominal (Fiscal Monitor) e crescimento real (WEO). Juros =
primário − nominal. O conceito de dívida bruta do FMI inclui as
compromissadas do BC no caso do Brasil, por isso supera a DBGG. A base fica
em `data/imf_peers.csv` e é refeita com
`python -m br_debt.international --refresh`.

## Referências

- Baldacci, E., & Kumar, M. S. (2010). Fiscal Deficits, Public Debt, and
  Sovereign Bond Yields. IMF Working Paper 10/184.
- Blanchard, O. (2019). Public Debt and Low Interest Rates. *American
  Economic Review*, 109(4), 1197–1229.
- Laubach, T. (2009). New Evidence on the Interest Rate Effects of Budget
  Deficits and Debt. *Journal of the European Economic Association*, 7(4),
  858–885.
- Domar, E. (1944). The "Burden of the Debt" and the National Income.
  *American Economic Review*, 34(4), 798–827.
- Banco Central do Brasil. Estatísticas fiscais: notas metodológicas.
