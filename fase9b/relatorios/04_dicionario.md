# Dicionário de dados

Arquivos em `data/`. Preços em reais de 2026; `coef` em logaritmo; `efeito_pct` em porcentagem.

### `painel_precos.parquet`
Base comparativa de preços, uma linha por compra.

Colunas: catmat, un_norm, ano, data, qtd, preco_real, valor_real, comprador, regiao, fonte, forma, modalidade, tipo_compra, judicial, g_fab, base_fab, g_forn, nat_forn, med, nome_pdm, uf, item, n_fab, n_forn, trim.

### `pares_centralizado.csv`
Ministério e demais, por item e ano.

Colunas: item, ano, p_ms, q_ms, v_ms, n_ms, p_out, q_out, v_out, n_out, p25_out, r, nivel, nome_pdm, med, n_fab, g_fab.

### `prioritarios_ms_x_outros.csv`
O mesmo, medicamentos prioritários.

Colunas: med, item, ms, ms_ultimo, adm, jud, est, n_ms, n_out, q_ms, q_out, v_ms_mi, v_out_mi, razao_adm_ms.

### `modelos_preco_a.csv`
Regressões de preço (bloco a).

Colunas: modelo, amostra, variavel, coef, ep, lo, hi, n, itens, r2_dentro, efeito_pct.

### `modelos_preco_b.csv`
Regressões de preço (bloco b).

Colunas: modelo, amostra, variavel, coef, ep, lo, hi, n, itens, r2_dentro, efeito_pct.

### `entradas_cmed.csv`
Data do 2º, 3º e 4º grupo por substância.

Colunas: s, inicio, n0, n_final, e2, e3, e4, incumbente, tipo.

### `evento_entrada.csv`
Estudo de evento.

Colunas: rel, efeito_pct, lo, hi, n, substancias, grupo, medida.

### `entrada_por_substancia.csv`
Efeito por substância.

Colunas: s, ef, itens, n, tipo, efeito_pct, incumbente, e2, n_final, primeira_compra_entrante.

### `licitacoes_itens.parquet`
Itens de licitação.

Colunas: idCompra, idCompraItem, unidadeOrgaoCodigoUnidade, orgaoEntidadeCnpj, numeroItemPncp, descricaoResumida, codItemCatalogo, codigoPdm, nomePdm, unidadeMedida, orcamentoSigiloso, criterioJulgamentoNome, situacaoCompraItemNome, tipoBeneficioNome, quantidade, valorUnitarioEstimado, temResultado, codFornecedor, nomeFornecedor, quantidadeResultado, valorUnitarioResultado, dataInclusaoPncp, dataResultado, mod, ano, sit.

### `estrategias.csv`
Economia por estratégia.

Colunas: estrategia, base_ano_mi, coberto, economia_ano_mi, pct_da_base, liquida_ano_mi, liquida_pct, pct_do_coberto, judicial_ano_mi, judicial_pct, judicial_coberto.

### `estrategias_recortes.csv`
Economia por medicamento, estado e comprador.

Colunas: estrategia, recorte, chave, economia_ano_mi, gasto_ano_mi.

### `trajetoria_ministerio.csv`
Variação do preço do Ministério.

Colunas: item, nome, anos, p0, p1, var, aa, um_fab, v_ano_mi.

### `monopolio_bilateral.csv`
Fabricante único e Ministério como comprador principal.

Colunas: item, v, nome, fab, vms, parc, aa, var, anos.

### `potencial_concorrencia.csv`
Gasto, patente e economia potencial.

Colunas: medicamento, gasto_ano_mi, parcela_ministerio, fabricantes, fabricantes_nas_compras, situacao, vencimento, concorrente_registrado, potencial_min_mi, potencial_mi, potencial_max_mi, classe.

### `estrategias_6_7.csv`
Referência internacional e preço por QALY.

Colunas: estrategia, medicamento, comprador, razao, gasto_ano_mi, economia_ano_mi, viavel.

### `acordos_risco.csv`
Acordos, cláusulas e fonte.

Colunas: pais, tecnologia, tipo, situacao, clausulas, fonte, qualidade_da_fonte.

### `contratos_simulados.csv`
Contratos por resultado.

Colunas: contrato, falha_anual, desconto, custo_adm, custo_vp, economia_pct, economia_por_risco_pct, falha_48m, custo_por_sucesso.

### `rcei_cenarios.csv`
Custo por QALY, benefício líquido e preço máximo.

Colunas: medicamento, fidelidade, cenario, preco, dq, dc, rcei, bmli_120k, bmli_500k, blis_120k, blis_500k, preco_max_120k, preco_max_500k, base_do_calculo.

### `orcamento_constante.csv`
Tratamentos adicionais.

Colunas: reducao, doenca, reducao_pct, tratados, tratamentos_adicionais, economia_mi, lacuna_p75, cobre_p75.

### `projecoes.csv`
Projeções anuais.

Colunas: bloco, cenario, ano, p5, p50, p95.

### `amostra_auditoria_pares.csv`
Pares lidos na auditoria.

Colunas: item, ano, fab, desc, un_ms, un_out, p_ms, p_out, r, n_out.
