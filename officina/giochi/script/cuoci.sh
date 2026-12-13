#!/bin/bash
cd /home/claude/lavoro_giochi
echo "INIZIO sera $(date +%T)"
python3 script/sala_giochi.py -- sera cottura/v1 64 2>&1 | grep --line-buffered -E "CUOCIO|FATTO|ESPORTATO|Error|Traceback" | while read l; do echo "$(date +%T) $l"; done
echo "INIZIO giorno $(date +%T)"
ESPORTA=0 python3 script/sala_giochi.py -- giorno cottura/v1 64 2>&1 | grep --line-buffered -E "CUOCIO|FATTO|Error|Traceback" | while read l; do echo "$(date +%T) $l"; done
echo "FINE $(date +%T)"
