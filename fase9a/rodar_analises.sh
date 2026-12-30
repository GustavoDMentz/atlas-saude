#!/usr/bin/env bash
# Refaz a Fase IX-A a partir do acervo (cerca de 3 min). Coleta retomável: 01, 02, 06, 08, 14.
set -euo pipefail; cd "$(dirname "$0")/src"; p(){ ../../.venv/bin/python -W ignore "$1" > "../logs/${1%.py}.txt" 2>&1 || { echo "FALHOU $1"; tail -6 "../logs/${1%.py}.txt"; exit 1; }; }
[ "${1:-}" = "--sem-base" ] || p 03_fluxos.py
p 04_concentracao.py; p 09_precos_int.py; p 05_financas.py; p 10_curadas.py; p 11_valor.py; p 12_pagos.py; p 13_cronologia.py; p 15_base_ixb.py
for f in 16_painel.py 17_relatorios.py; do [ -f $f ] && p $f; done
[ -f ../testes/testes.py ] && { ../../.venv/bin/python -W ignore ../testes/testes.py | grep -E "FALHA|testes ok"; }; echo TUDO_OK
