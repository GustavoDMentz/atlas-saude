#!/bin/sh
# Refaz todas as análises da Fase IV a partir do acervo já baixado (cerca de 4 minutos)
cd "$(dirname "$0")/src" || exit 1; PY=../../.venv/bin/python; set -e
for s in 04_base 05_classificar 06_validar 07_probabilidades 15_agregado 08_textos 09_economia 10_multinivel 13_reavaliar_tjdft 14_validar_codigos 16_robustez_stf 11_figuras 12_relatorios; do echo "== $s $(date +%T)"; $PY $s.py > ../logs/$s.txt 2>&1 || { echo "FALHOU $s"; tail -5 ../logs/$s.txt; exit 1; }; done; echo FIM
