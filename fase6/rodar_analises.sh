#!/usr/bin/env bash
# Refaz a Fase VI a partir do corpus da Fase I, dos preços da Fase II, dos textos da Fase IV e de fase4b/data/res_nacional.json
set -e; cd "$(dirname "$0")/src"; export PYTHONDONTWRITEBYTECODE=1; P=../../.venv/bin/python
for s in 01_trios 02_base 03_reconstruir 04_consolidar 05_componente 06_revisao 07_recalculo 07b_apos_decisao 08_analises 08b_robustez_2024 09_figuras 10_relatorios; do $P $s.py > ../logs/$s.log 2>&1 || { tail -5 ../logs/$s.log; exit 1; }; done; $P ../testes/test_f6.py | tail -1; echo TUDO_OK
