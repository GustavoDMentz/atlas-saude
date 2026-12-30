# Projeto Atlas
Base auditável das decisões da CONITEC (2012-2026) e de seus parâmetros clínicos, econômicos e orçamentários.

**Comece por** `relatorios/01_relatorio_cientifico.html`; depois `02_qualidade_cobertura_limitacoes`, `03_propostas_investigacao` e `04_dicionario_dados`.

- `acervo/` -> `/mnt/dados_linux/datasets/atlas` (originais em `bruto/`, texto por página em `texto/`)
- `data/` bases, manifesto com SHA-256, validações e resultados | `figuras/` | `src/` pipeline

## Reproduzir
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # requer pdftotext (poppler-utils)
.venv/bin/python src/01_inventario.py
.venv/bin/python src/02_coletar.py 4 planilha_oficial limiar diretriz_metodologica legislacao relatorio_final portaria dossie
.venv/bin/python src/02b_repescar.py      # repete respostas HTML transitórias do portal
.venv/bin/python src/06_contexto.py       # IBGE e BCB
./src/rodar.sh                            # texto, extração, consolidação, validação, análise e relatórios
```
Ordem: 03 texto, 04 normalização, 04b demandas, 05 parâmetros, 07 consolidação, 08 e 11 validações, 09 análise, 12 integridade, 13 relatórios. `10_amostra.py` sorteia relatórios para leitura manual.

Os nomes das planilhas estão fixados em `04_normalizar.py` (versão de 17/12/2026); para atualizar, troque a data. O gabarito manual está em `11_validar_manual.py`.
`src/pessoas_fisicas.txt` (nomes a ocultar, um por linha, em minúsculas) não é versionado; pode ficar vazio.
