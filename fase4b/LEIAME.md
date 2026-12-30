# Atlas, coleta complementar da Fase IV (33 tribunais, 2019-2026)
Comece por `relatorios/01_taxas_33_tribunais.html`. `./rodar_analises.sh` refaz os cálculos. Depende da Fase IV, só para leitura.
- `data/taxas.csv`: taxas por tribunal e ano. `antes_depois.csv`: comparação 2022, jul/2023-ago/2024 e 2025. `queda_trimestral.csv`: série de SP e RS. `volume_tribunal.csv`: ações por ano.
- `data/processos.parquet`: um processo por linha, com pseudônimo; não divulgar junto com o `.sal`.
- Bruto em `/mnt/dados_linux/datasets/atlas/fase4b/bruto`; manifesto com hashes em `data/manifesto_fase4b*.csv`. Sete arquivos incompletos de SP foram substituídos e guardados em `parciais/`.
