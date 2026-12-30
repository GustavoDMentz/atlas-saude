# Atlas, Fase VII: método, validação e lacunas
## Classes de evidência
- **A:** transferência documentada como destinada à judicialização. Nenhuma encontrada.
- **B:** mesmo ato e mesma fonte de recursos, sem justificativa explícita.
- **C:** associação estatística ou simultaneidade.
- **D:** equivalência financeira.

## Parâmetros do modelo
| Parâmetro | Valor | Natureza |
|---|---|---|
| Gasto por medicamento | média de 2024 a 2026 dos contratos judiciais | Observado |
| Base nacional de 2026 | Fase V, 2024 corrigido, × 0,95 a 1,08 | Estimado |
| Saída anual, crônicos | 5% a 18% (carteira federal) | **Suposto** |
| Saída anual, oncológicos | 40% a 80% | **Suposto** |
| Saída anual, estoque nacional | 10% a 30% | **Suposto** |
| Parte recorrente do gasto estadual | 70% a 95% | **Suposto** |
| Queda de preço com concorrente | 20% a 50%, 1 a 5 anos após a patente | Estimado (Fase III) |
| Mortalidade | não separada; óbito registrado em 3,5% das ações estaduais e 4,7% das federais | Observado, incompleto |

Mortalidade, interrupção, revogação, troca de tratamento e incorporação ao SUS entram **juntas** na taxa de saída, porque nenhuma fonte pública as separa. Dose por idade e peso não foi modelada na projeção. As faixas de 90% refletem as premissas, não erro amostral.

## Validações
- **Execução:** o pago pelo plano 0004 coincide entre SIOP e Portal da Transparência em 2023, 2024 e 2025.
- **Remanejamentos:** as trocas internas da ação 4705 somam zero em cada ano.
- **Estados:** matriz contábil e balanço diferem em 3% a 4% (Fase V).
- **SIGTAP:** o valor da hemodiálise confere com a portaria de maio de 2026.
- **Modelo:** estoque e fluxo conferidos por identidade; testes automáticos em `testes/`.
- **Não feito:** auditoria por pessoa ou equipe independente.

## Divergências em relação às fases anteriores
- **Projeção 2027–2035:** R$ 71 bi aqui, R$ 84 bi na Fase V. O modelo novo separa entradas e saídas; nenhum dos dois é previsão.
- **Contratos vigentes e contingência:** repetidos da Fase V, sem recálculo.
- As fases congeladas não foram alteradas.

## Correções durante a fase
- A primeira matriz de origem partia a rubrica de vacinas em duas linhas e zerava o mínimo; corrigido.
- A incerteza da permanência era sorteada por medicamento, o que estreitava a faixa; passou a ser comum.
- Estados que não detalham a dotação por elemento foram excluídos da comparação.

## Lacunas
- SIAFI e Tesouro Gerencial exigem credencial. Atos por plano, só de 2023 em diante.
- Pedidos internos do DJUD, bloqueios judiciais federais e valores recuperados: não localizados em fonte pública.
- Dotação de 2024 em 12 estados e de 2025 nos que responderam; a API do Tesouro é lenta e a coleta foi priorizada.
- Estoques de vacinas, cobertura e atrasos de entrega não foram reconstruídos por imunizante.
- Remanejamentos estaduais por decreto não foram lidos.
- Dados federais mensais de janeiro a julho de 2026 ausentes.

## Minutas de pedido de informação (não enviadas)
1. **Ministério da Saúde:** pedidos de recursos do DJUD às secretarias desde 2020, com valor, data, plano de origem e de destino, sem dados pessoais.
2. **Ministério da Saúde:** número anual de pacientes atendidos por decisão judicial, por medicamento, com entradas, saídas e motivo da saída, em dados agregados.
3. **Secretarias estaduais de Saúde:** dotação inicial e final para decisões judiciais, atos de suplementação e fontes anuladas, de 2019 a 2026.
4. **Secretaria-Geral do STF e comissão interfederativa:** estudos que embasaram o limite de 210 salários mínimos.

## Fontes principais
[SIOP, dados abertos](https://orcamento.dados.gov.br/siopdoc/doku.php/acesso_publico:dados_abertos) · [Portaria 282/2023](https://www.in.gov.br/web/dou/-/portaria-gm/mpo-n-282-de-9-de-outubro-de-2023-515462246) · [Portaria 316/2023](https://www.in.gov.br/en/web/dou/-/portaria-gm/mpo-n-316-de-3-de-novembro-de-2023-520679591) · [Portaria 319/2023](https://www.in.gov.br/en/web/dou/-/portaria-gm/mpo-n-319-de-7-de-novembro-de-2023-521374446) · [Portaria 6.212/2024](https://bvsms.saude.gov.br/bvs/saudelegis/gm/2024/prt6212_20_12_2024.html) · [Portaria 7.676/2025](https://www.lex.com.br/portaria-ms-no-7-676-de-14-de-agosto-de-2025/) · [TCU, vacinas](https://portal.tcu.gov.br/data/files/D0/34/50/FB/11886910CEFACB59E18818A8/Programa%20Nacional%20de%20Imunizacoes%20_PNI_.pdf) · [TCU, judicialização, segundo a imprensa](https://futurodasaude.com.br/tcu-cobra-medidas-para-reduzir-judicializacao-de-medicamentos-ja-incorporados-ao-sus/) · [TJSC, economia declarada](https://www.tjsc.jus.br/web/imprensa/-/novo-modelo-para-demandas-de-saude-adotado-no-tjsc-reduz-judicializacao-e-gasto-publico) · [Tesouro, matriz contábil](https://apidatalake.tesouro.gov.br/ords/siconfi/tt/msc_orcamentaria)
