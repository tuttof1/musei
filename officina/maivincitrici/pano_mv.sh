#!/bin/bash
export PYTHONDONTWRITEBYTECODE=1 MUSEO=mv ESP=0.6 LUCE=2.8748 AUTO_DIR=/home/claude/lavoro/auto_dec
for k in ${SALE:-0 1 2 3 4 5}; do
  x0=$(python3 -c "import json;print(json.load(open('dati_mv_v1.json'))['sale'][$k][0])")
  a=$(python3 -c "print($x0+4.6)"); b=$(python3 -c "print($x0+37.6)"); n=$((k+1))
  echo "INIZIO sala $n $(date +%T)"
  SALA=$k python3 /home/claude/musei/officina/maivincitrici/panorama_sale.py -- cottura/mv/scena_L$k.glb dati_mv_v1.json cottura/mv/pano 3072 64 s${n}a:$a:1.65:17 s${n}b:$b:1.65:21.6 2>&1 | grep -E "FATTO|Error|Traceback"
done
echo "FINE $(date +%T)"
