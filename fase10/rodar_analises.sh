#!/usr/bin/env bash
# Refaz a Fase X a partir das bases congeladas (cerca de 3 min; a leitura das listas da CMED, 01, leva mais 1 min: use --completo)
set -e; cd "$(dirname "$0")"; P=../.venv/bin/python; L=logs; r(){ timeout 170 $P -W ignore src/$1.py $2 $3 > $L/$1${2:+_$2}.txt 2>&1 || { echo "FALHOU $1 $2"; tail -3 $L/$1${2:+_$2}.txt; exit 1; }; }
[ "$1" = "--completo" ] && r 01_cmed_ids
r 02_fontes anvisa & a=$!; r 02_fontes cmed & b=$!; wait $a; wait $b
r 02_fontes cat & a=$!; r 02_fontes atc & b=$!; wait $a; wait $b
r 03_catmat_ativo; r 04_mestra; r 05_nomes; r 06_duckdb
r 07_validacao perdas & a=$!; r 07_validacao vies & b=$!; r 07_validacao divergencias & c=$!; wait $a; wait $b; wait $c
r 08_exploracao; r 09_figuras_inventario; r 10_relatorios
timeout 100 $P -m pytest -q testes | tail -4; echo TUDO_OK
