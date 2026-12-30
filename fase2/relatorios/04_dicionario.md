# Dicionário de dados, Fase II
| Arquivo (fase2/data) | Unidade | Conteúdo |
|---|---|---|
| manifesto_fase2.csv | arquivo baixado | Fonte, URL, SHA-256, bytes, data |
| bps_unificado.parquet | compra declarada | BPS 1997–2026 em esquema único |
| compras_unificado.parquet | item homologado | Preços do Compras.gov.br |
| cmed_precos.parquet | apresentação × lista | PF e PMVG por embalagem e por unidade |
| **aquisicoes.parquet** | compra | Base longitudinal: BPS + Compras.gov.br, sem duplicatas, com CMED |
| aquisicoes_teto.parquet | compra, mesma ordem | Validação do vínculo e classe em relação ao teto |
| vinculo_conitec_pdm.csv | recomendação × princípio | Vínculo CONITEC–CATMAT |
| proposto_x_pago.csv | apresentação | Preço oferecido e preços homologados |
| rcei_recalculada.csv, impacto_x_compra.csv | caso | Reconstruções e comparação de impacto |
| tab_*.csv, res_*.json | – | Resultados |

| Variável (aquisicoes) | Definição |
|---|---|
| fonte | BPS ou COMPRAS |
| catmat, pdm, nome_pdm | Item e princípio ativo no catálogo federal |
| preco, qtd | Preço unitário nominal e quantidade comprada |
| preco_real, fator_ipca | Reais de nov/2026 |
| un_norm, tipo_unid | Unidade padronizada; forma (comprimido) ou recipiente (frasco, ampola) |
| tipo_compra | Administrativa ou judicial; vazio = desconhecida. No COMPRAS vem de busca por texto no objeto |
| tipo_origem, marca_verificada | Marca original e se foi conferida na planilha antiga (2020–2022) |
| registro, apresentacao, n_unid | Registro Anvisa, apresentação e unidades por embalagem na CMED |
| teto_un, teto_tipo, razao_teto | Teto por unidade, PF ou PMVG, e preço ÷ teto |
| valor_suspeito | Preço a mais de 10× da mediana do item em 3 anos (n≥5) ou valor acima de R$ 5 bi |
| uasg | Unidade compradora; 250005 = compra centralizada do Ministério |

Classes de teto: dentro (até 1,05×); acima (1,05–3×); provável preço da embalagem; acima de 3× não explicado; não comparável.
