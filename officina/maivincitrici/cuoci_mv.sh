#!/bin/bash
# una sola cottura alla volta, una sala dopo l'altra
export PH=/home/claude/lavoro/ph/mod PYTHONDONTWRITEBYTECODE=1
for k in 0 1 2 3 4 5; do
  echo "INIZIO L$k $(date +%T)"
  python3 /home/claude/musei/officina/maivincitrici/cuoci.py -- mv $k grezzi/mv_L$k.glb dati_mv_v1.json cottura/mv 128 2>&1 | grep -E "CUOCIO|FATTO|ESPORTATO|Error|Traceback"
done
echo "FINE $(date +%T)"
