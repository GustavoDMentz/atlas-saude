#!/usr/bin/env bash
# Refaz análises, relatórios, painel e testes a partir dos dados já baixados. Coletas (01, 04, 05, 07) são retomáveis e ficam à parte.
set -euo pipefail; cd "$(dirname "$0")/src"; p(){ ../../.venv/bin/python -W ignore "$1" > "../logs/${1%.py}.txt" 2>&1 || { echo "FALHOU $1"; tail -5 "../logs/${1%.py}.txt"; exit 1; }; }
p 02_alteracoes.py; p 05_elemento91.py; p 03_origem_destino.py; p 06_etapa1.py
p 08_metas.py & a=$!; p 10_precos.py; p 11_equivalencias.py; p 12_atuarial.py; p 13_stf_limites.py; wait $a
p 14_estados.py; p 15_integracao.py; p 16_dotacao.py; p 17_painel.py; p 18_relatorios.py; ../../.venv/bin/python ../testes/testes.py | tail -1; echo TUDO_OK
