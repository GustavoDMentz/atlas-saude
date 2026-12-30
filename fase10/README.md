# Atlas, Fase X: base mestra de medicamentos e infraestrutura integrada
Comece por `relatorios/01_executivo.html`. Método e qualidade em `02`, análises em `03`, dicionário em `05`.

## Usar
```python
import duckdb
c = duckdb.connect("fase10/atlas.duckdb", read_only=True)
c.execute("select a.nome, count(*) n from compras.aquisicoes k join mestre.dim_ativo a using(id_ativo) group by 1 order by 2 desc limit 10").fetchdf()
```
- **`mestre`**: base mestra e tabelas de correspondência. **`compras`**: aquisições, licitações e CMED. **`saude`**: CONITEC, decisões, QALY, patentes, NatJus. As duas áreas só se ligam pela `mestre`.
- Filtre sempre por `status_ativo` e `status_formulacao`. `confirmada` exige texto e registro da Anvisa concordando; `provável`, só uma evidência.
- Em preços, exclua ou trate as linhas com `alerta` preenchido (unidade incompatível, preço de embalagem).
- Para somar valores, use `compras.aquisicoes_unicas`. `coincide_com_ata` marca registros do BPS iguais a uma ata: podem ser teto, não gasto.
- Em `compras.licitacoes`, use `ordem_resultado = 1` para contar itens.
- As visões têm caminho absoluto para os Parquet das fases anteriores. Se mover o projeto, rode `src/06_duckdb.py`.

## Refazer
`./rodar_analises.sh` (cerca de 3 min, termina em TUDO_OK) ou `--completo`, que relê as listas da CMED. Requer `requirements.txt` além do ambiente do Atlas. Cada etapa grava seu resultado: para retomar, rode só o script que falta. Testes: `../.venv/bin/python -m pytest -q testes`.

## Proveniência
Fontes novas em `data/manifesto_fase10.csv` (URL, data, SHA-256), arquivos em `/mnt/dados_linux/datasets/atlas/fase10/bruto`. Decisões em `DECISOES.md`. Fases I a IX-B só foram lidas.

## Pendente de revisão humana
Amostras em `data/amostra_final_lida.csv` e demais `data/amostra*`, equivalências em `src/farmaco.py` (`ALIAS`), lista oficial da DCB.

## Auditoria
`src/11_auditoria.py` (componentes, registro, fusoes, separacoes) refaz as varreduras. `src/12_amostra_final.py` sorteou a amostra final e não deve ser rodado de novo: o sorteio depende das regras da época.
