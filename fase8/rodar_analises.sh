#!/usr/bin/env bash
# Refaz base, modelos, simulações, relatórios, painel e testes a partir dos extratos. Coleta: 01, 02; extração: 03, 04 (retomáveis).
set -euo pipefail; cd "$(dirname "$0")/src"; p(){ ../../.venv/bin/python -W ignore "$1" > "../logs/${1%.py}.txt" 2>&1 || { echo "FALHOU $1"; tail -6 "../logs/${1%.py}.txt"; exit 1; }; }
p 05_base_uf.py; p 06_epidemio.py; p 07_permanencia.py & a=$!; p 08_modelos.py; wait $a; p 09_simulacao.py; p 10_painel.py & a=$!; p 11_relatorios.py; wait $a; ../../.venv/bin/python ../testes/testes.py | grep -E "FALHA|testes ok"; echo TUDO_OK
