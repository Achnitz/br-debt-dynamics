# Sustentabilidade da dívida pública brasileira e a condição r < g

*Uma análise com dados públicos do Banco Central do Brasil (SGS)*

Felipe · dezembro de 2026 · [versão em PDF](paper.pdf)

---

## Resumo

Este artigo avalia a sustentabilidade da dívida pública brasileira à luz da condição r < g, usando apenas séries públicas do SGS do Banco Central do Brasil entre 2003 e 2026. A partir da restrição orçamentária do governo, calculam-se a taxa implícita de juros sobre a dívida líquida, o diferencial entre juros e crescimento, o resultado primário estabilizador e o gap primário, além de decompor a variação anual da dívida. Projeta-se ainda a razão dívida/PIB em cenários determinísticos e por simulação de Monte Carlo. O juro real superou o crescimento real em 75% dos meses da amostra. Em outubro de 2026, o superávit necessário para estabilizar a dívida líquida era de cerca de 4,0% do PIB, contra um déficit observado de 0,4%. Os juros somaram cerca de 3 p.p. do PIB por ano à dívida líquida; a partir de 2014, o crescimento menor e os déficits primários transformaram uma queda de 21,0 p.p. (2002–2013) em alta de 34,7 p.p. (2014–2025). Mantidas as condições correntes, a dívida sobe em todos os cenários. Todo o código e os testes de identidade contábil estão disponíveis em repositório aberto.

**Palavras-chave:** dívida pública; sustentabilidade fiscal; condição de Domar; resultado primário; Brasil.

**Classificação JEL:** E62, H62, H63, H68.

## Abstract

This paper assesses the sustainability of Brazil's public debt in light of the r < g condition, using only public Banco Central do Brasil SGS data for 2003–2026. From the government budget constraint, it computes the implicit interest rate on net debt, the interest–growth differential, the debt-stabilising primary balance and the primary gap, and it decomposes annual changes in the debt ratio. It also projects the debt ratio under deterministic scenarios and a Monte Carlo simulation. The real interest rate exceeded real growth in 75% of the months in the sample. In October 2026, stabilising net debt required a primary surplus of about 4.0% of GDP, against an observed deficit of 0.4%. Interest added about 3 pp of GDP a year to net debt; after 2014, weaker growth and primary deficits turned a 21.0 pp decline (2002–2013) into a 34.7 pp increase (2014–2025). Under current conditions, debt rises in every scenario. All code and accounting-identity tests are available in an open repository.

**Keywords:** public debt; fiscal sustainability; Domar condition; primary balance; Brazil.

## 1 Introdução

A trajetória da razão dívida/PIB depende de três variáveis: a taxa de juros efetiva sobre a dívida ($r$), o crescimento do PIB ($g$) e o resultado primário do governo ($pb$). Quando $r < g$, a dívida tende a cair como proporção do PIB mesmo sem superávit primário. Quando $r > g$, só superávits primários impedem que ela cresça de forma explosiva.

A condição $r < g$ voltou ao centro do debate após o discurso presidencial de Blanchard (2019) à American Economic Association. O autor mostrou que, nos Estados Unidos, a taxa de juros dos títulos públicos ficou abaixo do crescimento nominal na maior parte do pós-guerra. Isso reduz o custo fiscal da dívida. A conclusão não se transfere automaticamente para economias emergentes, em que prêmios de risco elevados costumam manter $r$ acima de $g$.

O Brasil é um caso relevante. A dívida bruta do governo geral passou de 51,5% do PIB em dezembro de 2013 para 83,7% em outubro de 2026, e a taxa básica de juros esteve entre as mais altas do mundo em boa parte do período.

**Pergunta de pesquisa.** Sob quais condições de juros, crescimento e resultado primário a razão dívida/PIB brasileira se estabiliza, e qual a distância entre o primário observado e o primário que estabilizaria a dívida?

**Contribuição.** O trabalho constrói, apenas com séries públicas do Sistema Gerenciador de Séries Temporais (SGS) do Banco Central do Brasil, um painel reprodutível de sustentabilidade da dívida. O painel combina quatro elementos: (i) medidas históricas do diferencial $r - g$; (ii) o primário estabilizador e o gap primário; (iii) a decomposição anual da variação da dívida; (iv) projeções determinísticas por cenário e um *fan chart* estocástico. Todo o código, os testes de identidade contábil e os dados estão em um repositório aberto, o que permite replicação integral.

**Estrutura.** A seção 2 revisa a literatura. A seção 3 apresenta a metodologia e a seção 4, os dados. A seção 5 traz os resultados e a seção 6 discute as limitações. A seção 7 conclui.

## 2 Referencial teórico

### 2.1 Restrição orçamentária e condição de Domar

A análise parte da restrição orçamentária do governo: a dívida de hoje é a dívida de ontem acrescida de juros, menos o resultado primário. Domar (1944) mostrou que, com déficits constantes em proporção da renda, a razão dívida/renda converge para um valor finito sempre que a economia cresce. O "fardo" da dívida depende, portanto, mais do crescimento do que do tamanho do déficit. Expressa em termos modernos, essa é a condição de que o diferencial entre juros e crescimento ($r - g$) seja negativo.

### 2.2 Sustentabilidade e solvência

Uma segunda linha avalia a sustentabilidade pela reação do governo à dívida. Bohn (1998) propõe testar se o resultado primário aumenta quando a dívida sobe. Uma resposta positiva e significativa basta para a solvência, mesmo que $r > g$ em alguns períodos. Escolano (2010) organiza as identidades contábeis usadas por organismos como o FMI: o primário estabilizador, a decomposição da variação da dívida e o tratamento do ajuste patrimonial. Este trabalho segue essa abordagem contábil.

### 2.3 O debate r < g

Blanchard (2019) argumenta que $r < g$ foi a regra, e não a exceção, nas economias avançadas. Nesse ambiente, o custo fiscal da dívida pública é menor do que o normalmente suposto. Mauro et al. (2015) e Escolano, Shabunina e Woo (2017) mostram que diferenciais negativos também foram frequentes em emergentes, mas associados a repressão financeira, inflação inesperada ou convergência de renda. Nem sempre refletem condições de mercado sustentáveis.

### 2.4 O caso brasileiro

No Brasil, a combinação de juros reais elevados e crescimento modesto tornou $r > g$ a situação predominante desde a estabilização de 1994. Por isso, a política fiscal brasileira foi ancorada em metas de resultado primário (a partir de 1999), no teto de gastos (2016) e no regime fiscal sustentável (2023). Os relatórios da Instituição Fiscal Independente (IFI) e do Tesouro Nacional usam a mesma aritmética da dívida aqui empregada para projetar a DBGG. Este trabalho complementa essas fontes com uma ferramenta aberta e reprodutível.

## 3 Metodologia

### 3.1 Dinâmica da dívida

Seja $D_t$ o estoque nominal da dívida, $Y_t$ o PIB nominal, $i_t$ a taxa de juros nominal efetiva e $PB_t$ o resultado primário (positivo = superávit). Ignorando ajustes patrimoniais, a restrição orçamentária do governo é:

$$
D_t = (1 + i_t)\,D_{t-1} - PB_t
$$

Dividindo por $Y_t = (1 + \gamma_t)\,Y_{t-1}$, em que $\gamma_t$ é o crescimento nominal do PIB, e usando letras minúsculas para razões em relação ao PIB:

$$
d_t = \frac{1 + i_t}{1 + \gamma_t}\, d_{t-1} - pb_t
\qquad\Longrightarrow\qquad
\Delta d_t = \frac{i_t - \gamma_t}{1 + \gamma_t}\, d_{t-1} - pb_t
$$

### 3.2 Equivalência entre termos nominais e reais

Definindo as taxas reais com um deflator comum $\pi_t$, ou seja, $1 + r_t = (1 + i_t)/(1 + \pi_t)$ e $1 + g_t = (1 + \gamma_t)/(1 + \pi_t)$, o deflator se cancela:

$$
\frac{1 + i_t}{1 + \gamma_t} = \frac{1 + r_t}{1 + g_t}
$$

Portanto, o sinal do diferencial é o mesmo em termos nominais e reais, desde que os dois lados usem o mesmo deflator. Essa identidade é verificada nos testes automatizados do repositório com tolerância de $10^{-12}$.

### 3.3 Primário estabilizador e gap primário

Impondo $\Delta d_t = 0$, obtém-se o resultado primário que mantém a razão dívida/PIB constante:

$$
pb^{*}_t = \frac{r_t - g_t}{1 + g_t}\, d_{t-1}
$$

O gap primário é a diferença entre o primário estabilizador e o primário observado ($pb^{*} - pb$). Um gap positivo indica que, nas condições correntes, a dívida está em trajetória de alta, e mede em pontos do PIB o esforço fiscal adicional necessário para estabilizá-la. Nos dados mensais, a dívida do período anterior é a de doze meses antes, ou seja, o estoque inicial da janela de doze meses dos fluxos.

### 3.4 Projeção determinística e cenários

A projeção anual itera $d_{t+1} = d_t\,(1 + r)/(1 + g) - pb$ por dez anos, com $r$, $g$ e $pb$ constantes ou definidos ano a ano. Três cenários são definidos a partir de um caso-base:

| Cenário | r real | g real | pb |
| --- | --- | --- | --- |
| Base | média dos últimos 12 meses | média dos últimos 12 meses | último observado |
| Otimista | base − 1 p.p. | base + 1 p.p. | base + 1 p.p. do PIB |
| Estresse | base + 2 p.p. | base − 1,5 p.p. | base − 0,5 p.p. do PIB |

### 3.5 Simulação de Monte Carlo

Para representar a incerteza, simulam-se 1.000 trajetórias. A cada ano, $(r, g)$ é sorteado de uma normal bivariada centrada nos valores do cenário, com desvios-padrão e correlação estimados na amostra histórica. O primário recebe um choque normal independente. Os choques são independentes entre anos. O resultado é resumido pelos percentis 10, 25, 50, 75 e 90 de $d_t$ em cada ano (*fan chart*).

A calibração usa as observações mensais das séries de doze meses. Cada observação já é uma taxa anual, de modo que o desvio-padrão está em escala anual. As janelas sobrepostas não viesam a estimativa, mas a tornam menos precisa do que o número de meses sugere.

### 3.6 Decomposição da variação da dívida

A variação anual da razão dívida/PIB, de dezembro a dezembro, é decomposta em quatro termos:

$$
\Delta d_t =
\underbrace{\frac{r_t}{1+g_t}\, d_{t-1}}_{\text{juros}}
\;\underbrace{-\,\frac{g_t}{1+g_t}\, d_{t-1}}_{\text{crescimento}}
\;\underbrace{-\,pb_t}_{\text{primário}}
\;+\;\underbrace{sfa_t}_{\text{ajuste patrimonial}}
$$

Os fluxos $r$, $g$ e $pb$ são os valores acumulados em 12 meses observados em dezembro, que cobrem o mesmo ano civil da variação da dívida. O ajuste patrimonial ($sfa$) é obtido como resíduo. Ele capta o que a identidade não explica: variação cambial de ativos e passivos, reconhecimento de passivos, privatizações e descasamentos de defasagem.

Com deflator comum, a soma dos efeitos juros e crescimento é a mesma nos recortes real e nominal, e o resíduo também. Muda apenas a divisão entre os dois efeitos: no recorte nominal, a erosão da dívida pela inflação aparece dentro do efeito crescimento.

## 4 Dados

Todas as séries são mensais, públicas e obtidas do SGS do Banco Central do Brasil. A amostra vai até outubro de 2026. Antes de qualquer cálculo, o nome oficial de cada código foi conferido nos metadados do SGS e do portal de dados abertos do BCB. Essa checagem é reexecutada por um teste automatizado.

| Variável | Código SGS | Série oficial | Unidade | Início |
| --- | --- | --- | --- | --- |
| d bruta | 13762 | Dívida bruta do governo geral (metodologia a partir de 2008) | % PIB | dez/2006 |
| d líquida | 4513 | Dívida Líquida do Setor Público, setor público consolidado | % PIB | dez/2001 |
| NFSP primária | 5793 | NFSP sem desvalorização cambial, resultado primário, 12 meses | % PIB | nov/2002 |
| NFSP nominal | 5727 | NFSP sem desvalorização cambial, resultado nominal, 12 meses | % PIB | nov/2002 |
| PIB | 4382 | PIB acumulado dos últimos 12 meses, valores correntes | R\$ milhões | jan/1990 |
| IPCA | 433 | Índice nacional de preços ao consumidor amplo | var. % mensal | jan/1980 |
| Selic | 432 | Meta Selic definida pelo Copom (último dia do mês) | % a.a. | mar/1999 |

**Construção das variáveis.**

- **Resultado primário.** As NFSP são publicadas com sinal positivo para déficit. O primário é definido como $pb = -\text{NFSP}_{\text{primária}}$, de modo que $pb > 0$ é superávit.
- **Juros nominais.** Juros de 12 meses = NFSP nominal − NFSP primária (5727 − 5793), em % do PIB.
- **Taxa implícita.** $i$ = juros de 12 meses divididos pela média da DLSP nos 12 meses anteriores. Juros e dívida são ambos conceitos líquidos.
- **Crescimento nominal.** $\gamma$ = variação interanual do PIB acumulado em 12 meses.
- **Inflação.** $\pi$ = IPCA acumulado em 12 meses, composto a partir das variações mensais. É o deflator comum de $r$ e $g$.

**Validação.** O *pipeline* verifica se cada série tem índice mensal contínuo, sem meses faltantes, e se todas compartilham o mesmo calendário. Testes de sinal confirmam superávit primário em 2021 (0,7% do PIB) e 2022 (1,2% do PIB) e déficit em 2020 (9,2% do PIB), conforme as estatísticas oficiais.

Como a DBGG começa em dezembro de 2006 e as NFSP em novembro de 2002, a amostra efetiva das medidas sobre dívida líquida vai de 2003 a 2026. A das medidas sobre dívida bruta começa em 2007.

## 5 Resultados

### 5.1 O diferencial r − g

O Brasil viveu sob $r > g$ em 75% dos meses entre 2003 e 2026. Os períodos de $r < g$ foram curtos e associados a choques de crescimento nominal: a recuperação de 2010 e a inflação alta de 2021, que inflou o PIB nominal mais do que os juros.

**Figura 1 – Diferencial r − g real, em p.p.**

![Figura 1: diferencial r − g real por ano, 2003 a outubro de 2026](img/paper/fig1-r-minus-g.png)

*Fonte: SGS/BCB (5727, 5793, 4513, 4382, 433). r = taxa implícita sobre a DLSP; r e g deflacionados pelo IPCA 12 meses. Dezembro de cada ano, 2003–2025, e outubro de 2026.*

O pico de 2015 (19,8 p.p.) combina recessão, com crescimento real de −6,3%, e uma taxa implícita nominal de 25,6%. Esta última inclui as perdas do Banco Central com swaps cambiais, contabilizadas em juros nominais. Em outubro de 2026, a taxa implícita real sobre a dívida líquida é de 8,5% e o crescimento real, de 2,2%.

### 5.2 Primário estabilizador e gap primário

Até 2013, os superávits primários de 2% a 3,7% do PIB superavam o primário estabilizador, e a dívida líquida caiu de 46,5% para 30,5% do PIB entre 2006 e 2013. A partir de 2014 a relação se inverteu: o primário virou déficit enquanto $r - g$ subia.

**Figura 2 – Primário observado e primário estabilizador, % do PIB**

![Figura 2: primário observado contra primário estabilizador, 2003 a outubro de 2026](img/paper/fig2-primary-gap.png)

*Fonte: SGS/BCB. pb = −NFSP primária 12 meses (5793); pb\* = (r − g)/(1 + g) × DLSP de 12 meses antes. Dezembro de cada ano, 2003–2025, e outubro de 2026.*

A única exceção recente é 2021–2022, quando $r < g$ tornou o primário estabilizador negativo e os pequenos superávits bastaram para reduzir a dívida. Em outubro de 2026, estabilizar a DLSP exigiria um superávit de 4,0% do PIB, contra um déficit observado de 0,4%. Aplicando a mesma taxa à dívida bruta, o primário necessário sobe para 4,8% do PIB (aproximação; ver seção 6).

### 5.3 Projeções

No cenário-base, com $r$ = 8,3% e $g$ = 2,9% em termos reais e déficit primário de 0,4% do PIB, a DLSP passa de 69,7% para 121,1% do PIB em dez anos. Mesmo no cenário otimista, com $r - g$ ainda de 3,4 p.p. e superávit de 0,6%, ela sobe para 89%.

**Figura 3 – DLSP projetada por cenário e Monte Carlo, % do PIB**

![Figura 3: trajetórias projetadas da DLSP por cenário com faixas do Monte Carlo](img/paper/fig3-projections.png)

*Fonte: projeção do autor com dados do SGS/BCB. Base: r = 8,3% e g = 2,9% (reais, média de nov/2025 a out/2026), pb = −0,4% do PIB, d0 = DLSP de out/2026. Choques calibrados em 2003–2026.*

Na simulação, a calibração histórica dá desvios-padrão de 3,4 p.p. para $r$, 3,5 p.p. para $g$ e 2,8 p.p. para $pb$. A correlação entre $r$ e $g$ é de −0,11 na amostra completa e de −0,38 desde 2010. O sinal negativo indica que recessões tendem a coincidir com juros reais mais altos, o que amplia o diferencial. Em 99,8% das 1.000 trajetórias, a dívida termina o horizonte acima do nível atual.

Esses números devem ser lidos como um exercício de sensibilidade, não como previsão. A taxa implícita sobre a dívida líquida é inflada pelo custo de carregamento das reservas internacionais (seção 6). Por isso, a trajetória-base tende a superestimar a dinâmica explosiva.

### 5.4 Decomposição da variação da dívida

A decomposição anual separa a variação da DLSP em efeito juros, efeito crescimento, resultado primário e ajuste patrimonial (resíduo). Somada por período, ela mostra a mudança de regime de 2014. Até 2013, superávits primários e crescimento mais do que compensaram os juros, e a dívida líquida caiu 21,0 p.p. do PIB. De 2014 a 2025, os juros e os déficits primários a elevaram em 34,7 p.p.

**Figura 4 – Decomposição da variação da DLSP por período, p.p. do PIB**

![Figura 4: pontes da variação da DLSP em 2002–2013 e 2014–2025](img/paper/fig4-decomposition-bridge.png)

*Fonte: SGS/BCB, cálculo do autor. Soma das decomposições anuais (dezembro contra dezembro) da DLSP, recorte real; ajuste patrimonial = resíduo.*

O efeito juros é o mais estável: elevou a DLSP em 3,0 p.p. do PIB por ano, em média. O que mudou depois de 2014 foram os outros dois termos. O efeito crescimento caiu de −28,5 para −12,9 p.p., e o primário passou de redutor (−35,0 p.p.) a fonte de alta (+19,4 p.p.).

O ajuste patrimonial é dominado pelo câmbio, porque as NFSP usadas excluem a desvalorização cambial. Em 2002, a depreciação aumentou a dívida indexada ao dólar (+11,3 p.p.). Em 2015 e 2020, já credor líquido em moeda estrangeira por causa das reservas, o país teve a dívida líquida reduzida pela depreciação (−5,7 e −4,9 p.p.).

A soma dos efeitos juros e crescimento é idêntica nos recortes real e nominal, assim como o resíduo, porque $(1 + i)/(1 + \gamma) = (1 + r)/(1 + g)$. Só a divisão entre os dois efeitos muda: no recorte nominal, a erosão da dívida pela inflação aparece dentro do efeito crescimento.

## 6 Discussão e limitações

O resultado principal é robusto à escolha entre dívida bruta e líquida: nos dois conceitos, o primário corrente fica cerca de 4 a 5 p.p. do PIB abaixo do necessário para estabilizar a dívida. A magnitude, porém, depende de escolhas de medida que merecem cautela.

1. **Dívida bruta e líquida.** Os juros das NFSP referem-se à dívida líquida do setor público consolidado. Por isso a taxa implícita é calculada sobre a DLSP. Aplicá-la à DBGG mistura conceitos; o trabalho reporta os dois resultados, mas trata a trajetória da dívida bruta como aproximação.
2. **Custo de carregamento das reservas.** O Brasil mantém reservas internacionais elevadas, que rendem muito menos do que custa a dívida doméstica. Como a DLSP desconta esses ativos, a taxa implícita sobre ela (13,5% nominal em outubro de 2026) pode ficar bem acima do custo médio da dívida bruta. Esse é o principal motivo para ler as projeções como limite superior.
3. **Operações com swaps cambiais.** O resultado do Banco Central com swaps entra em juros nominais. Em 2015 isso elevou a taxa implícita a 25,6%, um valor que não reflete o custo de financiamento do Tesouro.
4. **Cobertura.** O primário cobre o setor público consolidado, inclusive estatais e Banco Central, e não coincide exatamente com a cobertura da DBGG (governo geral).
5. **Deflator.** As taxas reais usam o IPCA, e não o deflator do PIB, que só é trimestral. Como $r$ e $g$ usam o mesmo IPCA, a equivalência entre termos nominais e reais vale exatamente, e o sinal do diferencial não depende do deflator. O que é aproximado é o nível de cada variável real: em 2021, o crescimento deflacionado pelo IPCA chega a 7,6%, bem acima do crescimento real oficial, porque o deflator do PIB subiu mais que o IPCA com o choque de commodities.
6. **Defasagens.** Fluxos de doze meses são comparados com estoques médios ou de início de período. Pequenos descasamentos ficam no resíduo.
7. **Exogeneidade.** As projeções tratam $r$, $g$ e $pb$ como exógenos. Na prática, o prêmio de risco sobe com a dívida e com a perda de credibilidade fiscal, de modo que $r$ é parcialmente endógeno a $d$. Além disso, os choques do Monte Carlo são independentes entre anos, o que ignora a persistência de $r$ e $g$.

O simulador é uma ferramenta educacional de análise de sensibilidade. Não substitui as projeções oficiais do Tesouro Nacional e da IFI.

## 7 Conclusão

O Brasil não vive o regime $r < g$ descrito por Blanchard (2019) para as economias avançadas. Entre 2003 e 2026, o juro real implícito sobre a dívida líquida superou o crescimento real em 75% dos meses. As exceções foram episódios curtos de crescimento nominal elevado.

Nesse ambiente, o resultado primário é a variável de política decisiva. Em outubro de 2026, estabilizar a dívida líquida exigiria um superávit de cerca de 4% do PIB, contra um déficit observado de 0,4%. Mantidas as condições correntes, a dívida sobe em todos os cenários analisados, ainda que a magnitude da alta seja sensível à medida de taxa de juros adotada.

A decomposição mostra que o problema não está só no nível dos juros, que somaram cerca de 3 p.p. do PIB por ano à dívida líquida desde 2002. O que mudou a partir de 2014 foi a perda das duas forças que compensavam esse custo: o crescimento e os superávits primários.

**Agenda de pesquisa.**

- Abrir o ajuste patrimonial em câmbio, reconhecimento de passivos e demais itens, usando as séries de fatores condicionantes da DLSP publicadas pelo BCB.
- Calcular a taxa implícita sobre a dívida bruta com séries de juros apropriados do governo geral, eliminando o custo das reservas.
- Introduzir uma regra de reação do prêmio de risco à dívida e testar a função de reação fiscal de Bohn (1998) para o Brasil.
- Substituir os choques independentes por um VAR para $r$, $g$ e $pb$, capturando persistência e correlações entre anos.

## Disponibilidade de código e dados

Código, dados e testes estão em [github.com/Achnitz/br-debt-dynamics](https://github.com/Achnitz/br-debt-dynamics) (versão 1.1.1, licença MIT). O painel interativo está em [br-debt-dynamics.streamlit.app](https://br-debt-dynamics-ry7mweuaxta3hm6p4ah8v6.streamlit.app). Todas as séries vêm do SGS do Banco Central e podem ser atualizadas com o comando `python -m br_debt.data --refresh`. Os resultados deste artigo usam dados até outubro de 2026.

## Referências

BANCO CENTRAL DO BRASIL. **Sistema Gerenciador de Séries Temporais (SGS)**. Brasília: BCB. Disponível em: <https://www3.bcb.gov.br/sgspub>. Acesso em: 1 dez. 2026.

BANCO CENTRAL DO BRASIL. **Estatísticas fiscais: notas metodológicas**. Brasília: BCB.

BLANCHARD, O. Public debt and low interest rates. **American Economic Review**, v. 109, n. 4, p. 1197–1229, 2019.

BOHN, H. The behavior of U.S. public debt and deficits. **Quarterly Journal of Economics**, v. 113, n. 3, p. 949–963, 1998.

DOMAR, E. D. The "burden of the debt" and the national income. **American Economic Review**, v. 34, n. 4, p. 798–827, 1944.

ESCOLANO, J. **A practical guide to public debt dynamics, fiscal sustainability, and cyclical adjustment of budgetary aggregates**. Washington, DC: International Monetary Fund, 2010. (Technical Notes and Manuals, 10/02).

ESCOLANO, J.; SHABUNINA, A.; WOO, J. The puzzle of persistently negative interest-rate–growth differentials: financial repression or income catch-up? **Fiscal Studies**, v. 38, p. 179–217, 2017.

MAURO, P.; ROMEU, R.; BINDER, A.; ZAMAN, A. A modern history of fiscal prudence and profligacy. **Journal of Monetary Economics**, v. 76, p. 55–70, 2015.
