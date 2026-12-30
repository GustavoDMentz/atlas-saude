# Atlas, Fase VII: dicionário de dados
## `execucao_fns.parquet`
Execução do Fundo Nacional de Saúde por ação, plano, grupo e fonte, 2015-26 (SIOP). 5054 linhas. Colunas: `uo`, `ac`, `acl`, `poc`, `pol`, `gnd`, `fonte`, `ploa`, `dini`, `datual`, `emp`, `liq`, `pago`, `ano`, `jud`.

## `serie_planos.csv`
Planos da ação 4705. 31 linhas. Colunas: `ano`, `poc`, `pol`, `ploa`, `dini`, `datual`, `emp`, `liq`, `pago`.

## `alteracoes.parquet`
Atos de alteração orçamentária, 2023-26. 121657 linhas. Colunas: `ano`, `classificacao_alteracao`, `tipo_instrumento_legal`, `numero_documento`, `data_publicacao_instrumento_legal`, `esfera`, `orgao`, `unidade`, `funcao`, `subfuncao`, `programa`, `acao`, `localizador`, `plano_orcamentario`, `categoria_economica`, `grupo_despesa`, `modalidade`, `fonte`, `idoc`, `iduso`, `resultado_primario`, `tipo_credito`, `val_acrescimo`, `val_reducao`, `liq`, `jud`, `ms`.

## `origem_destino.csv`
Matriz origem-destino por ato e fonte, com limites. 167 linhas. Colunas: `ano`, `ato`, `instrumento`, `data`, `fonte`, `sentido`, `judicial`, `orgao`, `acao`, `plano`, `contrapartida`, `total_contrapartidas`, `minimo`, `maximo`, `proporcional`, `saldo_fonte`.

## `origens_2023.csv`
Resumo de 2023. 9 linhas. Colunas: `rub`, `acao`, `plano`, `corte`, `minimo`, `maximo`, `prop`.

## `conciliacao_dotacao.csv`
Dotação inicial, atos, trocas internas, final. 4 linhas. Colunas: `ano`, `inicial`, `atual`, `variacao`, `por_atos`, `sem_ato_publicado`.

## `movimento_interno_4705.csv`
Trocas entre planos da 4705. 22 linhas. Colunas: `ano`, `poc`, `var`, `atos`, `interno`.

## `elemento91_ms.csv`
Elemento sentenças judiciais por ação do Ministério. 423 linhas. Colunas: `uo`, `ac`, `acl`, `poc`, `el`, `emp`, `liq`, `pago`, `ano`.

## `metas_fisicas.csv`
Metas físicas do SIOP, 2019-25. 6093 linhas. Colunas: `acao`, `tituloacao`, `descricaoproduto`, `descricaounidademedida`, `localizador`, `qtdemetaloa`, `dotacaoinicial`, `dotacaoatual`, `liquidado`, `reprogramadofisico`, `realizadoloa`, `realizadorap`, `codigo_po`, `titulo_po`, `descricaoproduto_po`, `descricaounidademedida_po`, `metaloaproposta_po`, `dotacaoinicial_po`, `liquidado_po`, `realizado_po`, `qtdemetaatual_po`, `qtdemetaatual`, `ano`, `autorizado`.

## `textos_judicializacao_siop.csv`
Textos dos gestores que citam 'judicia'. 128 linhas. Colunas: `ano`, `acao`, `titulo`, `po`, `po_t`, `campo`, `pergunta`, `texto`.

## `precos_publicos.csv`
Preços por natureza (aquisição, SUS, repasse). 29 linhas. Colunas: `item`, `unidade`, `preco`, `natureza`, `fonte`.

## `preco_vacinas.csv`
Preço por dose nos contratos do Ministério. 13 linhas. Colunas: `vacina`, `doses_mi`, `valor_mi`, `preco_dose`, `minimo`, `maximo`, `ultimo`, `anos`, `n`.

## `equivalencias.csv`
Equivalências físicas. 609 linhas. Colunas: `despesa`, `valor`, `item`, `natureza`, `equivalente`.

## `estados_capitais_sentencas.csv`
Sentenças pagas, estados e capitais (R$ mi). 77 linhas. Colunas: `uf`, `ano`, `mes`, `saude`, `sent_saude`, `sent_fora`.

## `sentencas_estados_fonte.csv`
Sentenças por fonte e subfunção. 323 linhas. Colunas: `uf`, `ano`, `f3`, `sf`, `v`.

## `dotacao_estados.csv`
Dotação inicial e final por grupo. 188 linhas. Colunas: `uf`, `ano`, `grupo`, `inicial`, `atual`, `var`.

## `dotacao_sentencas_estados.csv`
Dotação de sentenças e grupos que perderam. 20 linhas. Colunas: `uf`, `ano`, `inicial`, `atual`, `var`, `var_total`, `perderam`.

## `painel_estados.csv`
Painel por habitante, 2023-25. 81 linhas. Colunas: `uf`, `ano`, `jud`, `resto`, `proprio`, `invest`, `vig`, `ab`, `af`, `pop`.

## `passivo_medicamento.csv`
Gasto futuro por medicamento. 84 linhas. Colunas: `medicamento`, `classe`, `gasto_anual_mi`, `compras`, `patente_br`, `vp_0`, `vp_0_min`, `vp_0_max`, `vp_3`, `vp_3_min`, `vp_3_max`, `vp_5`, `vp_5_min`, `vp_5_max`, `vp_7`, `vp_7_min`, `vp_7_max`, `tratamentos_eq_min`, `tratamentos_eq_max`.

## `projecao_2050.csv`
Projeção anual por cenário. 72 linhas. Colunas: `cenario`, `ano`, `p5`, `p50`, `p95`, `entradas`, `estoque_atual`.

## `limites_interfederativos.csv`
Simulação de limites. 24 linhas. Colunas: `populacao`, `n`, `limite_sm`, `limite_reais`, `processos_acima`, `processos_mudam`, `custo_uniao`, `uniao_ic5`, `uniao_ic95`, `custo_uniao_teto13`, `transferido_pp`.

## `uniao_mensal.csv`
Desembolso federal mensal. 40 linhas. Colunas: `mes`, `liq`, `pago`, `rap`, `emp`, `desembolso`, `real26`.

## `qaly_beneficio.csv`
Benefício líquido por limiar e preço. 96 linhas. Colunas: `medicamento`, `limiar`, `preco`, `qaly`, `custo_incremental_mi`, `rcei`, `bml_mi`, `bls_qaly`.
