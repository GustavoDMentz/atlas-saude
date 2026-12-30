# Relatório exploratório

**Nada aqui é confirmatório.** Foram feitas cinco explorações, e todas estão relatadas, com ou sem resultado. Os intervalos não foram ajustados para múltiplas comparações.

## A. Valor de referência e pregão sem vencedor

**Pergunta:** itens com referência abaixo do preço de mercado fracassam mais?

Foram 99.923 itens de pregão de comprimidos e cápsulas; 71.385 têm preço de comparação, a mediana paga no trimestre anterior pela mesma formulação (mínimo de 5 resultados).

![Pregões sem vencedor por nível do valor de referência](../figuras/referencia_fracasso.png)

- Itens abaixo do mercado são 15% do total e 33% dos fracassos.
- No mesmo comprador, formulação e mês, uma referência 20% abaixo do mercado se associa a cerca de 8 pontos percentuais a mais de fracasso.

| Recorte | Itens | Associação por unidade de log abaixo do mercado, em pontos |
|---|---|---|
| só fracassado (houve proposta) | 64.435 | 37,0 (IC 95%: 28,9 a 45,0) |
| só deserto (sem proposta) | 60.717 | 12,8 (IC 95%: 8,7 a 16,8) |
| referência dentro do teto da CMED | 63.237 | 37,7 (IC 95%: 30,7 a 44,8) |
| 3 ou mais laboratórios | 54.058 | 49,8 (IC 95%: 41,6 a 57,9) |
| até 2023 | 2.435 | 59,5 (IC 95%: 44,8 a 74,1) |
| 2024 em diante | 65.854 | 36,5 (IC 95%: 29,0 a 43,9) |
| placebo (referência embaralhada no mês) | 68.289 | -0,7 (IC 95%: -2,8 a 1,5) |

**Leitura:** a associação aparece até onde há três ou mais laboratórios e onde a referência respeita o teto da CMED. **Ameaças:** compradores com referência baixa podem diferir em prazo de pagamento, local de entrega ou lote, e isso não é observado.

## B. Decisão da CONITEC e preço

**Pergunta:** depois da primeira decisão, medicamentos aprovados e rejeitados seguem caminhos diferentes nas compras fora do Ministério?

![Diferença de preço entre aprovados e rejeitados](../figuras/conitec_preco.png)

**Resultado nulo.** Não há diferença detectável de preço (177 ativos aprovados e 146 rejeitados) nem de número de compradores. Os intervalos são largos, de cerca de ±20%: um efeito moderado passaria despercebido. Aquisições centralizadas, principal via da incorporação, ficaram fora.

## C. Situação na CONITEC na data da decisão judicial

| Situação na data | Decisões | Medicamentos | Concessão | IC 95% |
|---|---|---|---|---|
| só decisões favoráveis | 540 | 71 | 79,4% | 75,8 a 82,6 |
| decisões mistas | 753 | 58 | 76,6% | 73,5 a 79,5 |
| ainda não avaliado na data | 344 | 59 | 73,5% | 68,6 a 77,9 |
| só decisões desfavoráveis | 1.308 | 86 | 62,8% | 60,2 a 65,4 |
| nunca avaliado | 740 | 181 | 62,6% | 59,0 a 66,0 |

Comparando no mesmo tribunal e ano, só decisões favoráveis se associam a 12,1 (IC 95%: 5,7 a 18,6) pontos a mais de concessão em relação a medicamentos nunca avaliados. **Rejeição pela CONITEC não se associa a menos concessão** do que nunca ter sido avaliado: -0,1 (IC 95%: -5,5 a 5,2) pontos. Dentro do mesmo medicamento, os dados não permitem concluir.

O resultado combina com o de Wang et al. (2020), que não encontrou evidência de que a criação da CONITEC tenha aumentado a deferência dos juízes ([Social Science & Medicine](https://pmc.ncbi.nlm.nih.gov/articles/PMC7769796)).

## D. Um medicamento, vários códigos

144 formulações são compradas sob mais de um código CATMAT. Entre códigos da mesma formulação, unidade e ano, o preço mediano difere 11% na mediana e 62% no décimo mais disperso. Dimensão pequena: serve como nota metodológica, não como artigo.

## E. Perfil terapêutico das compras judiciais

Antineoplásicos e imunomoduladores (ATC L) são 62% do valor judicial e 34% do administrativo. Anti-infecciosos fazem o inverso. Vale para as compras identificadas como judiciais, que não são todas.
