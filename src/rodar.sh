#!/bin/bash
# Reprocessa tudo a partir dos PDFs já coletados
set -e; cd "$(dirname "$0")/.."; . .venv/bin/activate
python src/03_texto.py relatorio_final | tail -3; python src/05_parametros.py & (python src/04_normalizar.py | sed -n "1,3p;6p"; python src/04b_ligar_demandas.py | head -3); wait
python src/07_consolidar.py; python src/08_validar_anexoA.py | tail -1; python src/09_analise.py > logs/analise.txt
python src/11_validar_manual.py > /dev/null; python src/12_integridade.py | tail -1; python src/13_relatorios.py > /dev/null; echo pronto
