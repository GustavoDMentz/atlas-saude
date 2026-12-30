# Dicionário de dados, Fase IV
| Arquivo (fase4/data) | Unidade | Conteúdo |
|---|---|---|
| processos.parquet | processo | Tutela, sentença, recurso, encerramento, prazos, peso amostral |
| decisoes.parquet | decisão | Resultado, evidências usadas, NatJus, CONITEC, menções, medicamentos |
| decisoes_analise.parquet, decisoes_economia.csv | decisão | Versões analíticas; economia só com um medicamento identificado |
| prob_tribunal.csv, incidencia_tribunal.csv | tribunal | Probabilidades com IC e n; incidência acumulada |
| serie_processos.csv, mencoes_tribunal_semestre.csv | período | Séries |
| matriz_cobertura.csv | tribunal | Fontes, período, qualidade |
| medicamento_economia.csv | medicamento | Decisões, preço, valor mediano de compra, taxa |
| mapa_movimentos.json, tpu_movimentos.json | código | Uso na análise; nome e hierarquia oficiais |
| validacao_*.csv, res_*.json | – | Validações e resultados |
| manifesto_fase4.csv | arquivo | URL, SHA-256, data |

| Variável | Definição |
|---|---|
| peso | Processos representados por cada processo da amostra |
| tut1 | Primeira decisão de tutela antes da sentença: sim, parcial, nao |
| sent | Primeira sentença de mérito: proc, parc, improc |
| g2 | Primeiro resultado de recurso de mesmo número |
| obito | Extinção por morte ou ação intransmissível |
| exec_autonoma | Execução sem fase de conhecimento registrada; fora da análise |
| acesso | Resultado para o paciente após a decisão; vazio = não classificado |
| via | Evidências que sustentam a classificação |
| pbar | Probabilidade média de concessão após a imputação |
