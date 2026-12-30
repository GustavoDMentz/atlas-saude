#!/usr/bin/env bash
# Refaz as análises da Fase V a partir do acervo (coletores: 01, 02, 03, 04, 06)
set -e; cd "$(dirname "$0")/src"; export PYTHONDONTWRITEBYTECODE=1
for s in 05_execucao_federal 08_custos 09_premio 10_contratos_base 11_correcao_fase2 12_conitec 13_base_integrada 15_msc_analise 14_modelos 16_figuras 17_relatorios; do echo "== $s"; ../../.venv/bin/python $s.py > ../logs/${s%%_*}.log 2>&1 || { tail -5 ../logs/${s%%_*}.log; exit 1; }; done; echo TUDO_OK
