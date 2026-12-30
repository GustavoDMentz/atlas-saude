# Projeto Atlas: relatório científico exploratório
**Decisões da CONITEC, 2012–2026.** Dados coletados em 23/12/2026. Estudo observacional e exploratório: as hipóteses surgiram dos próprios dados, não houve pré-registro nem correção para comparações múltiplas. Nada aqui estabelece causa.

## Síntese
1. **A origem do pedido está associada à decisão, com distância variável.** Demandas internas tiveram 74% (IC 95% 70%–78%; n=494) de decisões favoráveis; externas, 44% (IC 95% 39%–49%; n=410). A distância era grande até 2016, quase sumiu entre 2019 e 2024 e reabriu em 2025–26 (Figura 1).
2. **A recomendação inicial desfavorável é reversível; a favorável quase nunca cai.** 110 de 392 iniciais desfavoráveis (28%) terminaram favoráveis, contra 5 de 237 no sentido oposto (2%). Em 2024–26 a reversão chegou a 42% (IC 95% 33%–51%; n=117).
3. **A RCEI passou a acompanhar mais de perto a decisão após os limiares de nov/2022**, resultado estável em 6 definições, mas com explicações alternativas plausíveis.
4. **O limiar não funciona como corte automático.** Depois de 2022, 32% (IC 95% 23%–44%; n=71) dos relatórios com todos os cenários acima de R$ 120 mil/QALY ainda tiveram decisão favorável, em linha com a própria regra, que admite outros critérios.
5. **O valor citado parece congelado.** A CONITEC concordou em 2022 em atualizar o limiar anualmente pelo PIB per capita; em 2026, 24 dos 36 relatórios que citam algum valor ainda citam R$ 40 mil, enquanto o PIB per capita de 2024 foi de R$ 55.410.
6. **Prazos:** 38% dos processos decididos passaram de 270 dias; em 2026, 67%.

## 1. Dados e método
- **Decisões:** planilha oficial de 17/12/2026 (1.308 linhas). O universo principal são 934 decisões de incorporar ou ampliar, sem PCDT nem pedidos de exclusão.
- **Demandas:** painel oficial com 1.280 processos, ligado às decisões por data e nome.
- **Relatórios:** 1191 arquivos de relatórios finais; 95% das decisões do universo foram ligadas ao seu PDF (759 relatórios distintos).
- **Parâmetros:** extraídos por regras, sempre com página, seção e trecho literal. Com vários cenários, usa-se a mediana observada e guardam-se mínimo e máximo.
- **Observado, estimado, inferido:** decisões, datas e valores transcritos são *observados*; valores em reais de nov/2026 (IPCA) e múltiplos do PIB per capita são *estimados*; tipo de demandante, área reagrupada e ligações entre bases são *inferidos* por regra.
- **Exclusões:** 21 relatórios com decisões opostas para tecnologias diferentes ficam fora das análises de RCEI, impacto e reversão.

## 2. Decisões
![Figura 1](../figuras/fig01_taxa_por_origem.png)

No conjunto, 61% das decisões foram favoráveis. Procedimentos: 90% (IC 95% 84%–94%; n=161); medicamentos: 55% (IC 95% 51%–58%; n=712). Em regressão logística com erros agrupados por relatório, demanda externa teve razão de chances 0,42 (0,30–0,59), infectologia 4,4 (2,4–8,1) e o ano não mostrou tendência (0,99 por ano).

O Ministério divergiu da CONITEC em apenas 2 linhas de 1.308.

**Cuidado com a taxa:** 100 processos foram retirados pelo demandante (85 de demanda interna) e não aparecem nela. Demandas internas também já passam por triagem dentro do governo antes do protocolo. A diferença entre origens mistura seleção, tipo de tecnologia e mérito.

![Figura 2](../figuras/fig02_taxa_por_area.png)

## 3. Reversão após consulta pública
| Período | Desfavorável → favorável | Favorável → desfavorável |
|---|---|---|
| 2012–14 | 4% (IC 95% 1%–15%; n=44) | 0% (IC 95% 0%–13%; n=25) |
| 2015–17 | 20% (IC 95% 11%–36%; n=39) | 0% (IC 95% 0%–11%; n=32) |
| 2018–20 | 30% (IC 95% 21%–41%; n=80) | 3% (IC 95% 0%–14%; n=35) |
| 2021–23 | 24% (IC 95% 17%–33%; n=112) | 2% (IC 95% 0%–8%; n=67) |
| 2024–26 | 42% (IC 95% 33%–51%; n=117) | 4% (IC 95% 1%–11%; n=78) |

O que muda entre as duas votações inclui novas propostas de preço, evidência adicional, restrição de população e manifestações da sociedade. Uma busca simples por menções a novo preço não separou os casos revertidos dos demais, portanto **estes dados não mostram qual fator explica a reversão**.

## 4. Avaliação econômica
![Figura 4](../figuras/fig04_metodos.png)

A detecção de custo-utilidade subiu de 2% (2012–14) para 67% (2024–26); a de sensibilidade probabilística, de 10% para 84%. Parte da alta pode vir da padronização do texto, já que "não detectado" não significa "não feito".

**RCEI por QALY** (226 relatórios). Mediana de 1,3× o PIB per capita nas decisões favoráveis e 6,0× nas desfavoráveis. Tomando um relatório de cada grupo ao acaso, a chance de o favorável ter a menor RCEI é de 71%: há associação, com muita sobreposição.

![Figura 5](../figuras/fig05_rcei_decisao.png)
![Figura 6](../figuras/fig06_taxa_faixa_rcei.png)

**Antes e depois dos limiares.** Razão de chances de decisão favorável a cada RCEI dez vezes maior:

| Definição da RCEI | n | RC até nov/2022 (IC 95%) | RC após nov/2022 (IC 95%) | p da diferença |
|---|---|---|---|---|
| Mediana dos cenários (principal) | 221 | 0,86 (0,59–1,26) | 0,39 (0,21–0,73) | 0,032 |
| Menor cenário | 221 | 0,87 (0,59–1,27) | 0,43 (0,25–0,74) | 0,034 |
| Maior cenário | 221 | 0,73 (0,49–1,09) | 0,25 (0,14–0,45) | 0,002 |
| Inclui valores só do corpo do relatório | 252 | 0,81 (0,56–1,18) | 0,39 (0,22–0,69) | 0,035 |
| Só 2018 em diante | 213 | 0,89 (0,60–1,32) | 0,39 (0,21–0,72) | 0,025 |
| Sem extremos (0,02× a 60× PIB pc) | 191 | 0,80 (0,46–1,40) | 0,30 (0,16–0,56) | 0,019 |

Explicações alternativas ao limiar: a Lei 14.313/2022 entrou em vigor meses antes; os relatórios passaram a trazer mais RCEI por QALY e com melhor qualidade; o tipo de tecnologia avaliada mudou; e o grupo anterior é pequeno e heterogêneo. Um desenho causal exigiria mais do que esta comparação.

**Após nov/2022, considerando todos os cenários do relatório:**

| Cenários de RCEI por QALY | Decisões favoráveis |
|---|---|
| todos ≤40 mil | 83% (IC 95% 68%–92%; n=36) |
| todos entre 40 e 120 mil | 72% (IC 95% 49%–88%; n=18) |
| todos >120 mil | 32% (IC 95% 23%–44%; n=71) |
| cenários cruzam um limiar | 47% (IC 95% 26%–69%; n=17) |

A leitura dos 29 casos aparentemente discordantes numa rodada anterior da base encontrou ao menos 3 artefatos (tecnologia dominante ou "economia por QALY perdido"). Eles **não** foram removidos: corrigir só os discordantes inflaria a concordância com o limiar.

**Aglomeração junto aos limiares.** Entre 96 e 120 mil há 11 RCEIs e entre 120 e 144 mil, 7; junto a 40 mil, 4 e 2. Números pequenos demais para concluir se os preços são calibrados para caber no limiar.

## 5. Impacto orçamentário
![Figura 7](../figuras/fig07_impacto.png)

Mediana em cinco anos (reais de nov/2026): R$ 9,3 mi nas favoráveis (n=279) e R$ 130,7 mi nas desfavoráveis (n=204). A previsão era de economia em 27% e 17%. A precisão desta variável é de 69%: vale como ordem de grandeza. O levantamento oficial de 2020–2024 (medicamentos, impacto anual máximo) aponta na mesma direção: R$ 9,1 mi contra R$ 78,5 mi.

## 6. Prazos
![Figura 3](../figuras/fig03_prazos.png)

A Lei 12.401/2011 prevê 180 dias, prorrogáveis por 90. A mediana foi de 235 dias (174 nas internas e 281 nas externas; n=1.073). A conta usa dias corridos entre as datas do painel e não desconta suspensões, então mede duração, não ilegalidade. A CGU também relatou percentual elevado de processos acima de 180 dias.

## 7. Evolução institucional
| Marco | O que muda | Fonte no acervo |
|---|---|---|
| 2006–2008 | CITEC, antecessora da CONITEC (Portarias 152/2006, 3.323/2006 e 2.587/2008) | legislacao |
| 2011 | Lei 12.401 cria a CONITEC, exige evidência e avaliação econômica e fixa prazos; Decreto 7.646 a regulamenta | legislacao |
| 2014 | 2ª edição da diretriz de avaliação econômica | diretriz_metodologica |
| 2021–2022 | Oficinas, consulta pública 41/2022 e recomendação final de limiares: referência de 1 PIB per capita (R$ 40 mil/QALY) e até 3× para doença rara, grave, pediátrica ou endêmica em população de baixa renda; ultrarraras e terapias avançadas ficaram para critérios futuros | limiar |
| 2025 | Decreto 12.716: comitês com 17 membros votantes, incluindo organização da sociedade civil rotativa e NATS | legislacao |
| 2026 | 3ª edição da diretriz econômica; Portaria GM/MS 11.981 (acompanhamento da oferta das tecnologias incorporadas); proposta de limiar de impacto orçamentário | diretriz_metodologica, legislacao, limiar |

A 3ª edição discute desconto diferente para custos e benefícios, mas registra que a prática brasileira é a mesma taxa para ambos. Pelo menos um relatório de 2026 (nº 1.144, elafibranor, p. 15) já apresenta um cenário com 5% só sobre custos, e a RCUI cai de R$ 258.592 para R$ 124.502 por QALY. **A escolha do desconto, sozinha, pode aproximar uma tecnologia do limiar.**

## 8. Limites principais
- Só 37% dos relatórios têm RCEI por QALY, e a ausência não é aleatória: 48% nas demandas externas contra 27% nas internas.
- A RCEI registrada pode ser do demandante ou do parecerista, em cenários diferentes, e muda com o preço negociado.
- O PIB per capita de 2025 e 2026 ainda não estava publicado; usou-se 2024, o que superestima os múltiplos recentes.
- Os votos, os argumentos do plenário e a oferta efetiva no SUS não foram modelados.
Detalhes em `02_qualidade_cobertura_limitacoes.md`.

## Referências externas consultadas
Lidas em resumo ou trecho, não na íntegra: Curado e Silva 2025, *Epidemiol Serv Saúde* ([PMC12435967](https://pmc.ncbi.nlm.nih.gov/articles/PMC12435967)); impacto do limiar em doenças raras ([PMC11719179](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11719179/)); análise de consultas públicas de 2020 ([Saúde e Sociedade 2023](https://scielosp.org/pdf/sausoc/2023.v32suppl1/e230417pt/en)); [auditoria da CGU](https://www.gov.br/conitec/pt-br/midias/auditorias/relatorio_avaliacao_cgu-processo-de-incorporacao-de-tecnologias-em-saude.pdf). Séries: IBGE/SIDRA 6784 e BCB/SGS 433.
