# Atlas, Fase VI: dicionário
| Arquivo em `data/` | Conteúdo |
|---|---|
| avaliacoes.csv | Base principal: dc e dq (incrementais), rcei (impressa), rcei_calc, rcei_real, quadrante, origem (extraído, reconstruído, só RCEI), revisao, alerta, pagina |
| cenarios.csv | Todos os trios coerentes, com cenários alternativos; não revisados |
| rcei_recalculadas.csv | Uma linha por medicamento e tipo de preço; rcei_min e rcei_max só diferem na fidelidade C |
| limiares_precos.csv | preco_max_Xk, desconto_Xk e bmli_Xk (benefício monetário líquido) para 8 limiares; rcei_dq_80/120 = QALY ±20% |
| exposicao_contratos_judiciais.csv | Contratos por fármaco com menor e maior razão |
| qaly_condicional_judicial.csv | QALYs modelados, condicionais à entrega |
| componente_farmaceutico.csv | Custo do medicamento impresso no modelo |
| validacao_cega_1.csv, validacao_cega_2.csv | Erros encontrados; casos não listados estavam corretos |
| excluidos_revisao.csv | Exclusões e motivos |
| resultados.json | Estatísticas dos relatórios |