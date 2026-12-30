# Atlas, Fase VIII: epidemiologia, desigualdade territorial e demanda não observada
Concluída e congelada em 2026-12-24 (`data/fase8_arquivos.sha256`, conferir da raiz do Atlas).
- **Ler:** `relatorios/01_executivo`, `02_cientifico`, `03_metodo_validacao`, `04_dicionario`, `painel.html`.
- **Refazer:** `./rodar_analises.sh` (cerca de 1 min, termina em TUDO_OK). Usa dados das Fases II a VII.
- **Coletar (retomável):** `src/01_datasus.py` (FTP do DATASUS, trava às vezes), `02_contexto.py`; extração em `03_apac.py` e `04_cnes_sim.py`. Coordenadas, malha dos estados, tabela da ANS e PDFs foram baixados à parte; hashes em `data/manifesto_avulsos.csv`.
- **Dados:** `/mnt/dados_linux/datasets/atlas/fase8` (`bruto/` originais, `proc/` extratos). `proc/apac` tem o identificador criptografado do DATASUS em hash: não publicar nem cruzar com outras bases.
- **Bibliotecas novas:** datasus-dbc, dbfread.
