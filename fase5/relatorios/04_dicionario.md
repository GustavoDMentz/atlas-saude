# Atlas, Fase V: dicionário
| Arquivo em `data/` | Conteúdo |
|---|---|
| contratos_judiciais_ms.csv | Contratos do setor de judicialização do MS; valorGlobal = contratado |
| contratos_judiciais_itens.csv | Itens: fármaco, quantidade, preço, situação na CONITEC (`sit`) |
| contratos_judiciais_farmaco.csv | R$ mi por fármaco e ano |
| execucao_federal.csv, serie_plano_judicial.csv | Empenhado, liquidado, pago e restos a pagar pagos |
| sentencas_estados.csv | Elemento 91 na Saúde: sentencas_custeio (pago), pc (por habitante), confere_dca |
| siconfi_estados.csv | Saúde e subfunção 303 por estado e estágio |
| custos_tratamento.csv | Custo por indicação; `conferida` = posologia lida em documento; `fonte` = relatório e página |
| posologia_trechos.csv | Trechos localizados automaticamente |
| decisoes_custo.parquet | Decisões da Fase IV com faixa de custo; pid é pseudônimo |
| premio_preco.csv, contrafactual_preco.json | Prêmio de preço e cenários |
| res_modelos.json | Modelos 1 a 5: [p5, mediana, p95] |
| projecao.csv | Cenários por ano, R$ bi de 2026 |
| acoes_novas_ano.csv | Ações novas por ano e tribunal, estimativa DataJud |
| errata_fase2*.{json,csv}, candidatos_duplicidade_grandes.csv | Correções da Fase II |
| manifesto_fase5.csv, manifesto_msc.csv | URL, SHA-256 e data |