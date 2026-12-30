# Atlas, Fase V: validação, errata e lacunas
## Errata da Fase II
| Item | Fase II | Correto |
|---|---|---|
| Elevidys em 2025 | R$ 3,99 bi (2 registros de 136 doses) | R$ 102,7 mi com a Roche (contrato 159/2025), além de R$ 53 mi ou R$ 95 mi com a Uniphar |
| Ministério em 2025, base Compras | R$ 14,56 bi | R$ 10,67 bi |
| Recusados pela CONITEC ou antes da decisão, MS centralizado | inclui o valor acima | reduzir R$ 4,12 bi (reais) |

- **Origem:** um dos registros é ata de registro de preços, que fixa um teto. A ata 116/2025 mostra quantidade empenhada zero.
- **O contrato não é o gasto total com Elevidys:** a imprensa relata R$ 352 mi empenhados até agosto de 2025, o que pode incluir depósitos judiciais. Não consegui conferir em fonte primária.
- **É mais amplo que o Elevidys:** registros de preço são 19% a 40% do valor do Ministério de 2021 a 2025 e 88% em 2026. As somas da Fase II devem ser lidas como **valor homologado, não gasto**.
- **Outros repetidos:** 21 registros acima de R$ 20 mi, somando R$ 1,25 bi, estão em `candidatos_duplicidade_grandes.csv`. São suspeitos, não confirmados.
- **Não muda:** preços medianos, prêmio judicial e os 76% (que param em 2021).
- **Fase III:** nenhum número muda. O relatório dela diz que um dos registros entrou nas projeções, mas a tabela publicada não inclui o Elevidys.

## Validação
| Item | Resultado |
|---|---|
| Marcador de setor judicial | O contrato 246/2023 define COPJUD como coordenação de demandas judiciais. 30 de 30 contratos sorteados são de medicamentos |
| Itens x valor global do contrato | 99% dos contratos dentro de ±2% |
| Contratos x empenho, 2024 | R$ 1,38 bi x R$ 1,43 bi (4%) |
| Gasto federal anual | AGU e CMED publicam os mesmos totais anuais |
| Matriz contábil x balanço dos estados | mediana 1,04 |
| Posologias | 29 de 37 lidas em relatório da CONITEC; as demais vêm de conhecimento de bula, não conferido |

**Não validado de forma independente:** eu mesmo codifiquei e conferi as posologias; não houve segunda leitura.

## Resultados negativos
- Não foi possível ligar processo a compra.
- O prêmio judicial não aparece nos medicamentos caros.
- A concessão não varia com o custo até R$ 600 mil por ano; acima disso há só 22 processos.
- O efeito fiscal dos Temas 6 e 1234 não foi identificado.

## Lacunas
- **Estados:** AM, BA, CE, MA, PA, PE, RJ, RR, SE, SP quase não usam o elemento contábil de sentenças na Saúde; para eles o valor foi suposto. A série dos 27 cobre só 2023 a 2025. Os portais de transparência estaduais não foram varridos um a um.
- **Bloqueios e depósitos:** só valores parciais de MG, MS e RS.
- **Fora de medicamentos:** cirurgias, internações, fórmulas e insumos não foram estimados.
- **Custos:** faltam administração, exames e perdas; medicamentos de menor custo não estão na base.
- **CATMAT:** não separa seringas de 45 e 90 mg de ustequinumabe nem frascos de 40 e 100 mg de nivolumabe.
- **Fontes não acessadas:** PNCP estadual, SIOPS detalhado, auditorias do TCU posteriores a 2017.

## Minutas de pedido de acesso à informação (não enviadas)
**Ao Ministério da Saúde (DJUD):** "Solicito, em formato aberto e sem dados pessoais, de 2015 a 2026: gasto anual com decisões judiciais por medicamento e forma de cumprimento (compra, depósito, estoque regular, ressarcimento); número de ações e de pacientes atendidos; quantidade entregue; e a metodologia que explica a diferença entre os R$ 2,73 bi informados para 2024 e a execução do plano orçamentário 'atendimento de sentenças judiciais'."

**Às secretarias estaduais de saúde:** "Solicito, em formato aberto e sem dados pessoais, de 2019 a 2026: despesa empenhada, liquidada e paga com decisões judiciais, separada em medicamentos, procedimentos e outros; valores bloqueados ou depositados; valores ressarcidos pela União; número de pacientes ativos por medicamento; e datas de decisão, compra e entrega."

**Ao Fundo Nacional de Saúde:** "Solicito a relação, por ano, dos pagamentos no elemento 91 da ação 8585 em 2023–2025, com a natureza das ações, sem dados pessoais."
