#!/bin/bash
# Dopo la cottura: comprime sala e arredo, pulisce le mappe di luce (OpenImageDenoise) e le salva in webp.
# Uso: prepara.sh cartella_cottura "s1 s2 s3" [SCALA]
set -e
C=$1; SALE=$2; GT=${GT:-/home/claude/lav/node/node_modules/.bin/gltf-transform}
QUI=$(dirname $(readlink -f $0))
mkdir -p $C/pronti $C/webp
for k in $SALE; do
  $GT meshopt $C/${k}_sala_grezza.glb $C/pronti/${k}_sala.glb > /dev/null 2>&1
  T=/tmp/arredo_$k; mkdir -p $T
  $GT resize $C/${k}_arredo_grezzo.glb $T/a.glb --width 1024 --height 1024 > /dev/null 2>&1
  $GT webp $T/a.glb $T/b.glb --quality 85 > /dev/null 2>&1
  $GT meshopt $T/b.glb $C/pronti/${k}_arredo.glb > /dev/null 2>&1
done
LISTA=$(echo $SALE | tr ' ' ',')
SCALA=${3:-} OIDN=$LISTA python3 $QUI/luce_in_webp.py $C $C/webp $LISTA
ls -la $C/pronti $C/webp
