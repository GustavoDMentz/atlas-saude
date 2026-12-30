# Atlas, Fase VII: orçamento, custo de oportunidade e gasto futuro da judicialização
Concluída e congelada em 2026-12-24 (`data/fase7_arquivos.sha256`, conferir da raiz do Atlas).
- **Ler:** `relatorios/01_executivo`, `02_cientifico`, `03_metodo_validacao`, `04_dicionario`, `etapa1_orcamento_federal`, `painel.html`.
- **Refazer:** `./rodar_analises.sh` (cerca de 45 s, termina em TUDO_OK). Usa dados das Fases II a VI.
- **Coletar de novo (retomável):** `src/01_siop.py`, `04_documentos.py`, `05_elemento91.py`, `07_msc.py`. SIGTAP: arquivo em `bruto/sigtap`. Dados em `/mnt/dados_linux/datasets/atlas/fase7`; proveniência em `data/manifesto_fase7.csv` e `manifesto_msc.csv`.
- **Bibliotecas:** pandas, numpy, scipy, statsmodels, matplotlib, markdown, pyarrow, requests.
