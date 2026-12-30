#!/usr/bin/env bash
# Refaz a IX-B a partir do acervo (cerca de 2 min). Coleta retomável: src/01_licitacoes.py. Dois processos por vez, por causa da memória (8 GB).
set -euo pipefail; cd "$(dirname "$0")/src"
p(){ ../../.venv/bin/python -W ignore "$@" > "../logs/${1%.py}_${2:-}.txt" 2>&1 || { echo "FALHOU $*"; tail -5 "../logs/${1%.py}_${2:-}.txt"; exit 1; }; }
par(){ for x in "$@"; do bash -c "$(declare -f p); p $x" & done; for j in $(jobs -p); do wait $j; done; }
p 02_precos.py base; par "02_precos.py modelos a" "02_precos.py pares"; mv ../logs/02_precos_modelos.txt ../logs/02_precos_modelos_a.txt; par "02_precos.py modelos b" "03_entrada.py"
par "05_estrategias.py" "04_licit.py"; par "06_contratos.py" "07_qaly.py" "10_potencial.py"; par "09_poder.py" "08_projecoes.py"; par "12_auditoria.py sens" "12_auditoria.py amostra"
p 11_painel.py; p 13_relatorios.py; ../../.venv/bin/python -W ignore ../testes/testes.py; echo TUDO_OK
