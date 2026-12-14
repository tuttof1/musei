#!/bin/bash
cd /home/claude/cin
python3 -c "
import json
for p in json.load(open('panorami.json')): print(p['id'], p['stato'], p['x'], p['y'], p['z'], p['yaw'])" | while read id st x y z yaw; do
  DETTAGLI=1 python3 vista.py -- cottura/cinema.blend $st $x $y $z $yaw 0 90 panorami/$id.png 64 4096 2048 pano > panorami/$id.log 2>&1
  echo FATTO $id >> panorami/stato.txt
done
echo FINE >> panorami/stato.txt
