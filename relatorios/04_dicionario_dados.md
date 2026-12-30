# Dicionário de dados
Chaves: `linha_planilha` (linha do Excel oficial) e `id` (10 primeiros caracteres do SHA-1 da URL do PDF).

| Arquivo em data/ | Unidade | Conteúdo |
|---|---|---|
| inventario_urls.csv | URL | URL, data do sitemap, classe, ano |
| manifesto.csv | tentativa de download | URL, arquivo, SHA-256, bytes, tipo, status, data de coleta. Vale a última linha por URL |
| manifesto_externo.csv | arquivo | Séries do IBGE e do BCB |
| recomendacoes.csv | linha oficial | Decisões normalizadas |
| demandas.csv | processo | Painel de demandas; nomes de pessoas físicas ocultados |
| ligacao.csv, ligacao_demandas.csv | linha oficial | Ligação com PDF e com demanda, método e escore |
| parametros_ocorrencias.csv.gz | ocorrência | Todo valor encontrado: `id, parametro, pagina, no_resumo, secao, valor_num, valor_texto, unidade, trecho` |
| relatorios_parametros.csv | relatório | Consolidação |
| base_analitica.csv | linha oficial | Decisão + parâmetros do relatório |
| base_relatorios_analise.csv | relatório | Base usada nas análises (sem PCDT) |
| resultados.json, tab_*.csv | - | Resultados numéricos |

## Variáveis derivadas
| Variável | Origem | Definição |
|---|---|---|
| universo_acesso | inferida | Incorporar ou ampliar, exceto Protocolos e Diretrizes |
| rec_positiva, decisao_positiva | observada | Falso quando o texto oficial começa com "Não" |
| tipo_demandante, area | inferida | Regras de texto em 04_normalizar.py |
| dias_ate_decisao | calculada | Data da decisão menos data do protocolo, dias corridos |
| rcei_qaly, rcei_avg | observada | Valor principal em R$ nominais: melhor nível disponível, mediana inferior dos valores distintos |
| *_nivel | - | 1 compêndio econômico; 2 recomendação final ou consulta pública; 3 resumo executivo; 4 corpo do relatório |
| *_min, *_max, *_pagina, *_trecho | observada | Faixa dos cenários e localização. Página é a física do PDF |
| rcei_qaly_explicita | - | Verdadeiro se a unidade está colada ao valor; falso se deduzida da frase |
| dominante_resumo | observada | Resumo ou compêndio descreve a tecnologia como dominante |
| io5a, io1a | observada | Impacto incremental em 5 anos e no 1º ano; negativo = economia |
| horizonte_ae | observada | Anos, ou "vida_toda" |
| taxa_desconto | observada | % ao ano mais frequente nas seções econômicas |
| limiares_citados | observada | Valores de limiar citados, separados por barra |
| rec_inicial_pdf | observada | Direção da recomendação preliminar |
| decisao_homogenea | calculada | Todas as tecnologias do relatório tiveram a mesma decisão |
| pib_ref, fator_ipca | estimada | PIB per capita do ano (último disponível para anos recentes); fator até nov/2026 |

Vazio significa "não encontrado"; nada foi imputado.
