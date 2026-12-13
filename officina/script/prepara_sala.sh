#!/bin/bash
# $1 = cartella cottura (con <k>_sala_grezza.glb), $2 = cartella uscita, $3 = elenco sale (s1,s2,s3)
set -e
cd /home/claude/lavoro
for k in ${3//,/ }; do
  npx gltf-transform meshopt $1/${k}_sala_grezza.glb $2/${k}_sala.glb > /dev/null 2>&1
done
python3 script/luce_in_webp.py $1 $1/webp $3
cp $1/webp/*_lm_*.webp $2/
cp $1/webp/luce_info.json $1/webp/luce_info.json 2>/dev/null || true
