#!/bin/bash
cd /home/claude/lavoro_giochi
for s in sera giorno; do
  echo "INIZIO $s $(date +%T)"
  PANO=cottura/pano PANO_W=2048 python3 script/sala_giochi.py -- $s cottura/pano 64 2>&1 | grep --line-buffered -E "PANORAMA|Error|Traceback" | while read l; do echo "$(date +%T) $l"; done
done
echo "FINE $(date +%T)"
