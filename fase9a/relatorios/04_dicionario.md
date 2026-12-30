# Dicionário de dados

Arquivos em `data/`.

### `base_ix_b_medicamentos.csv`
Uma linha por medicamento, para a IX-B.

Colunas: med, plataforma, desenvolvedor_original, controlador_tecnologia, grupo_no_brasil, titulares_registro_cmed, n_titulares, primeira_lista_cmed, fornecedores, n_fornecedores, parcela_intermediarios, primeira_compra, ifa_e_fabrica, aprovacao_eua, aprovacao_ue, patente_br, vencimento_br, exclusividade_orfa_eua, patente_eua_ultima, concorrente_mesmo_ativo, biossimilares_ue, sem_concorrente, min, median, max, size, pais_min, pf, pmvg, asp_eua, pf_sobre_min, pf_sobre_mediana, pmvg_sobre_min, pmvg_sobre_mediana, ms_sobre_min, ms_sobre_mediana, outros_sobre_min, outros_sobre_mediana, ms_sobre_asp, custo_ano, dq, jud, preco_ms, preco_outros, n_ms, n_outros, unidades_ms, unidades_outros, compras_2010_2026_mi, parcela_ministerio, ensaios, industria, com_governo, receita_acumulada_lida_usd_mi, ultimo_ano, cobertura.

### `compras_limpa.parquet`
Compras de 2010 a 2026, com fornecedor, fabricante e grupo.

Colunas: nome_pdm, descricao, catmat, substancia, fabricante, laboratorio, marca, fornecedor, cnpj_fornecedor, esfera, uf, regiao, ano, data, qtd, preco, preco_real, valor_nominal, valor_real, fonte, modalidade, modalidade_cod, forma, tipo_compra, n_ref, mediana_ref, unidade, un_norm, n_unid, instituicao, cnpj_inst, orgao_cod, uasg, id_compra, id_item, judicial_texto, razao_teto, teto_un, comparavel_cmed, fator_ipca, classe_teto, comprador, extremo, med, g_forn, nat_forn, raiz, g_fab, base_fab, judicial, tipo_valor.

### `cadeia_medicamentos.csv`
Desenvolvedor, controlador, titular, fornecedores.

Colunas: med, plataforma, desenvolvedor_original, controlador_tecnologia, grupo_no_brasil, titulares_registro_cmed, n_titulares, primeira_lista_cmed, fornecedores, n_fornecedores, parcela_intermediarios, primeira_compra, ifa_e_fabrica.

### `fluxos_prioritarios.csv`
Valor por medicamento, fornecedor, comprador e região.

Colunas: med, g_fab, g_forn, comprador, judicial, tipo_valor, regiao, compras, valor_real_mi.

### `matriz_fluxos.csv`
Comprador, fornecedor e fabricante, em R$ mi.

Colunas: comprador, g_forn, g_fab, valor_mi.

### `ranking_beneficiarios.csv`
50 maiores por período e papel.

Colunas: periodo, papel, posicao, grupo, valor_mi, parcela, acumulado, nome.

### `pagos_ms_grupo_ano.csv`
Pago pelo Ministério por grupo e ano.

Colunas: ano, grupo, natureza, v, real.

### `registrado_x_pago_ms.csv`
Conferência entre as duas fontes.

Colunas: grupo, registrado_mi, pago_mi, pago_sobre_registrado.

### `concentracao_mercados.csv`
HHI, CR1 e CR3 por mercado e definição.

Colunas: mercado, valor, n, hhi, cr1, cr3, n_forn, hhi_forn, cr1_forn, definicao, periodo.

### `concentracao_recortes.csv`
Concentração por região, comprador e modalidade.

Colunas: dimensao, valor, total_bi, cr5_grupos, hhi_grupos, hhi_dentro_pdm, parcela_1_fabricante.

### `cronologia.csv`
Aprovações, patente, exclusividade e concorrentes.

Colunas: med, plataforma, aprovacao_eua, aprovacao_ue, primeira_lista_cmed, primeira_compra, patente_br, vencimento_br, exclusividade_orfa_eua, patente_eua_ultima, concorrente_mesmo_ativo, biossimilares_ue, sem_concorrente.

### `patentes_br_novas.csv`
Patentes brasileiras lidas nesta fase.

Colunas: medicamento, semente, titulo_semente, br, documento, titulo, titular, deposito, concessao, situacao, vencimento, base_vencimento, confianca, ultimos_despachos, acao_judicial, vencimento_antes_adi, semente_adequada.

### `desenvolvimento.csv`
Custos de desenvolvimento e sua natureza.

Colunas: med, item, valor, unidade, fonte, natureza.

### `eventos_societarios.csv`
Aquisições, licenças e royalties.

Colunas: med, tipo, ano, evento, valor, unidade, fonte, qualidade.

### `ensaios_nih.csv`
Ensaios clínicos e projetos do NIH.

Colunas: med, ensaios, industria, com_governo, participantes, primeiro, n, nih_total, nih_mi, nih_ini, nih_nuc.

### `custos_industriais.csv`
Custos de fabricação e classe A a F.

Colunas: med, plataforma, medida, valor_texto, valor, unidade, fonte, classe, nota.

### `financas.csv`
Indicadores anuais por empresa.

Colunas: empresa, ano, moeda, aquisicoes, caixa_operacional, custo_vendas, dividendos, investimento_fixo, lucro_liquido, lucro_operacional, p_d, receita, recompras, vendas_adm, margem_bruta, margem_operacional, margem_liquida, pd_receita, vendas_adm_receita, fluxo_livre, devolvido_acionistas, tipo.

### `receitas_produto.csv`
Vendas mundiais por produto e ano.

Colunas: med, ano, valor_mi, moeda, fonte, cobertura.

### `precos_internacionais.csv`
Preços por país, tipo e unidade.

Colunas: med, unidade, pais, tipo, valor, moeda, data, fonte, imposto, brl, comparavel_lista, brl_ppc, pct_pib_pc, x_gasto_publico_saude_pc.

### `precos_brasil.csv`
Preço pago pelo Ministério e pelos demais.

Colunas: med, quem, n, preco, minimo, p25, p75, ultimo_ano, unidades, valor_mi.

### `posicao_brasil.csv`
Brasil sobre o menor e o mediano estrangeiro.

Colunas: med, min, median, max, size, pais_min, ms, outros, pf, pmvg, asp_eua, pf_sobre_min, pf_sobre_mediana, pmvg_sobre_min, pmvg_sobre_mediana, ms_sobre_min, ms_sobre_mediana, outros_sobre_min, outros_sobre_mediana, ms_sobre_asp.

### `desconto_x_fabricantes.csv`
Pago sobre teto por número de fabricantes.

Colunas: faixa, n, substancias, mediana, p25, p75, valor, mediana_por_substancia.

### `acima_do_limite_para_revisao.csv`
Casos a revisar; não são irregularidades.

Colunas: ano, catmat, substancia, preco, qtd, valor_real, comparavel_cmed, razao_teto, pmvg0_un, pf18_un, pf0_un, cap, judicial_texto, tipo_compra, esfera, uf, modalidade, forma, fonte, laboratorio, data, mediana_ref, classe, razao_pf18.

### `excluidos_quantidade.csv`
Compras retiradas por quantidade implausível.

Colunas: ano, fonte, nome_pdm, fornecedor, instituicao, qtd, q90, preco, valor_real.

### `fornecedores_receita.csv`
60 maiores fornecedores na Receita Federal.

Colunas: raiz, grupo_atribuido, valor_mi, razao, cnae, uf, situacao, socios_pj.

### `manifesto_fase9a.csv`
URL, hash e data de cada arquivo baixado.

Colunas: fonte, url, arquivo, sha256, bytes, coletado_em.
