# Dicionário

Todos os campos estão em `data/dicionario_campos.csv`. O inventário das bases anteriores (302 arquivos) está em `data/inventario_bases.csv`.

| Tabela | Linhas | Conteúdo |
|---|---|---|
| `mestre.dim_ativo` | 7.050 | Um princípio ativo ou associação por linha; ATC, biológico, presença em cada fonte |
| `mestre.dim_formulacao` | 8.313 | Ativo, éster, concentração e forma |
| `mestre.dim_apresentacao` | 61.605 | Um GGREM por linha; EAN, registro, unidades na embalagem |
| `mestre.dim_produto` | 33.016 | Um registro da Anvisa (9 dígitos) por linha |
| `mestre.ponte_catmat` | 12.456 | CATMAT para ativo e formulação, com status, método, evidência e alternativa |
| `mestre.ponte_identificadores` | 215.405 | GGREM, EAN, registro e CATMAT para os níveis da base mestra |
| `mestre.ponte_nomes` | 7.212 | Nomes usados nas demais bases para o ativo |
| `mestre.ponte_ativo_componente` | 19.010 | Componentes de cada associação |
| `compras.aquisicoes` | 953.350 | Compras de 2010 a 2026 com ativo, formulação e registro |
| `compras.aquisicoes_unicas` | 952.301 | O mesmo, sem as repetidas entre sistemas; usar para somar valores |
| `compras.repetidas` | 1.307 | Pares BPS x Compras.gov, com status |
| `compras.licitacoes` | 522.123 | Itens de licitação de 2022 a 2026; filtrar ordem_resultado = 1 para contar itens |
| `compras.precos_cmed` | 785.539 | Preços máximos por lista |
| `saude.conitec_ativo` | 966 | Recomendação da CONITEC para ativo |
| `saude.decisao_ativo` | 11.741 | Decisão judicial para ativo |
| `saude.processos` | 188.469 | Processos do DataJud, sem medicamento |
| `saude.avaliacoes_qaly` | 324 | Avaliações econômicas da Fase VI |

## Valores de status

- **confirmado:** duas evidências independentes concordam (nas pontes de nomes, nome exato).
- **provável:** uma evidência forte.
- **ambíguo:** evidências em conflito ou mais de um candidato; ver a coluna de alternativa.
- **não identificado:** nenhum correspondente localizado. Não significa que não exista.

## Classificação das bases

- **Originais:** arquivos baixados, em `datasets/atlas/*/bruto`, com hash nos manifestos.
- **Derivadas:** tabelas tratadas em `fase*/data`.
- **Resultados:** saídas de análise, que não devem alimentar novas análises sem conferência.
- **Definitivas para uso:** as do DuckDB desta fase.
