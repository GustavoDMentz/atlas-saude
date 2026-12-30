#!/bin/sh
# espera a coleta terminar (ou 3 h) e refaz as análises
cd "$(dirname "$0")" || exit 1; i=0
while pgrep -f "0[12]_(processos|jurisprudencia).py" >/dev/null && [ $i -lt 160 ]; do sleep 15; i=$((i+1)); done
pkill -f 01_processos.py; ls /mnt/dados_linux/datasets/atlas/fase4/bruto/processos_v2 | wc -l; grep -E "FALHOU|PARCIAL|FIM" logs/01.log | tail; ./rodar_analises.sh
