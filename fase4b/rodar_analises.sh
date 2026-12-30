#!/usr/bin/env bash
# Recalcula tudo a partir do acervo já baixado (a coleta é src/01_trimestral.py e src/03_todos.py)
set -e; cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1; P=../.venv/bin/python
for s in 02_taxas 05_queda 06_nacional 08_volume_excesso 07_validar_codigos 09_relatorio; do $P src/$s.py > logs/$s.log 2>&1 || { tail -5 logs/$s.log; exit 1; }; done; echo TUDO_OK
