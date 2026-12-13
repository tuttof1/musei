#!/bin/bash
cd /home/claude/lavoro
for k in s1 s2 s3; do
  echo "INIZIO williams $k $(date +%T)"
  python3 script/sala.py -- pianta/pianta_williams_v1.json $k cottura/williams 64 2>&1 | grep -E "CUOCIO|FATTO|ESPORTATO|Error|Traceback" 
done
echo "INIZIO redbull $(date +%T)"
python3 script/sala.py -- pianta/pianta_redbull_v1.json s1 cottura/redbull 64 2>&1 | grep -E "CUOCIO|FATTO|ESPORTATO|Error|Traceback"
echo "FINE $(date +%T)"
