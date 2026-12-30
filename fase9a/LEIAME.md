# Atlas, Fase IX-A: economia industrial dos medicamentos de alto custo
Concluída e congelada em 2026-12-27 (`data/fase9a_arquivos.sha256`, conferir da raiz do Atlas).
- **Ler:** `relatorios/01_executivo`, `02_cientifico`, `03_metodo_validacao`, `04_dicionario`, `painel.html`.
- **Refazer:** `./rodar_analises.sh` (cerca de 3 min, termina em TUDO_OK). `--sem-base` pula a limpeza das compras.
- **Coletar (retomável):** `src/01_pagamentos.py` (CGU, 2014 a nov/2026; o portal recusa com erro 405 após muitos downloads seguidos: pausar), `02_coleta.py`, `06_relatorios_sec.py`, `08_patentes.py`, `14_receita.py`.
- **Para a IX-B:** `data/base_ix_b_medicamentos.csv` e `data/compras_limpa.parquet`.
- **Dados brutos:** `/mnt/dados_linux/datasets/atlas/fase9a/bruto`, com hashes em `data/manifesto_fase9a.csv`. Alguns documentos em `docs/` e `cmed/*.doc.pdf` foram baixados à parte; hashes em `data/manifesto_avulsos.csv`.
