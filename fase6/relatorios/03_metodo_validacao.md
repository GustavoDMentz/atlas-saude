# Atlas, Fase VI: método, validação e limitações
## Extração
1. Em cada página que trata de QALY, procuro três números em que **custo ÷ QALY = razão**, dentro do arredondamento publicado.
2. Escolho o caso-base por regras: coerência com os totais, nome do medicamento na linha e razão citada no resumo.
3. **Li a linha de origem de todos os casos selecionados** e abri a página quando havia dúvida.

## Validação
| Amostra cega | Trio correto | Caso-base correto |
|---|---|---|
| 1ª, 34 casos | 30 (88%) | 27 (79%) |
| 2ª, 30 casos inéditos, regras revistas | 26 (87%); 28 (93%) aceitando erro de custo até 0,5% | 24 (80%) |

O acerto do caso-base no automático ficou em cerca de 80%, por isso revisei tudo: 19 casos corrigidos ou incluídos à mão e 17 excluídos. **A base final revisada não passou por nova amostra cega**, e o revisor fui eu mesmo. As 105 avaliações só com a razão vêm da Fase I (precisão de 89%) e não foram relidas.

- **Teste de previsão:** no nivolumabe, a reta de dois preços previu R$ 225.211 por QALY para um terceiro; o relatório publica R$ 225.200.
- **Testes automáticos:** 10, em `testes/test_f6.py`.

## Comparação com a Fase II
| Caso | Fase II, outros compradores | Fase VI, administrativo | Motivo |
|---|---|---|---|
| Olaparibe 150 mg | 168 mil | 189 mil | valores nominais, na Fase II; reais de nov/2026 e compras desde 2023, aqui |
| Blinatumomabe | 200 mil | 247 mil | valores nominais, na Fase II; reais de nov/2026 e compras desde 2023, aqui |
| Mepolizumabe 40 mg | 495 mil | 506 mil | valores nominais, na Fase II; reais de nov/2026 e compras desde 2023, aqui |
| Finerenona | 10 mil | 9 mil | valores nominais, na Fase II; reais de nov/2026 e compras desde 2023, aqui |
| Edaravona | 65 mil | 182 mil | valores nominais, na Fase II; reais de nov/2026 e compras desde 2023, aqui |
| Nivolumabe 40 mg | 414 mil | 427 mil | valores nominais, na Fase II; reais de nov/2026 e compras desde 2023, aqui |

A edaravona administrativa tem uma única compra; não deve ser interpretada.

A Fase II usava retas de dois preços, que continuam válidas. No nivolumabe, ela partia de dois preços quase iguais; aqui uso dois mais distantes. Nada foi alterado naquela fase.

## Excluídos na revisão
| Relatório | Motivo |
|---|---|
| 12f8165f49 | QALY total 35-43: unidade implausível |
| 2352a670c2 | várias tecnologias |
| 2d302c9b44 | linha de outra tecnologia |
| 340383f4ce | desfecho clínico lido como QALY |
| 42ae5d0e9f | coincidência aritmética |
| 491fcd6e95 | linha de outra tecnologia |
| 794dd6cbb8 | razão média, não incremental |
| 84ea8e2a3d | custo total lido como RCEI |
| 96c63985cb | duplicata |
| c2e0ff13fa | cenário não identificado |
| c91c649388 | estudo estrangeiro |
| e2598d8306 | RCEI por ano de vida |
| e5c04dfec7 | anos de vida lidos como QALY |
| e7f5a75da3 | direção invertida |
| f1ea00fd5b | RCEI não confirmada |
| f7098bd1a9 | linha de outra estratégia |
| f808351c2c | tecnologia é o comparador |

## O que não foi feito
- **Parâmetros internos dos modelos** (utilidades, adesão, eventos adversos, extrapolação de sobrevida): não estruturados. Horizonte, desconto e tipo de modelo vêm da Fase I.
- **Separação entre modelo do fabricante e reanálise da CONITEC:** só a origem da demanda foi usada; muitos relatórios misturam os dois.
- **Modelos internacionais (NICE, CDA-AMC, PBAC):** não coletados. Atalureno, volanesorsena, metreleptina, galsulfase e elosulfase seguem sem razão nacional utilizável.
- **Genéricos e biossimilares, PNCP estadual e raridade da doença:** não entraram no recálculo.
- **QALYs esperados das obrigações judiciais por tribunal:** a base do CNJ não informa o medicamento.
- **Economia de negociação em reais:** não estimada; exigiria o número de pacientes por indicação.
