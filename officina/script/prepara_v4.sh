#!/bin/bash
# Williams v4: sala 1 nuova (arredo, luce alta definizione pulita con OpenImageDenoise), sale 2 e 3 come la v2
set -e
cd /home/claude/lavoro
D=$1; C=${2:-cottura/williams_v4}
for k in s1 s2 s3; do npx gltf-transform meshopt $C/${k}_sala_grezza.glb $D/${k}_sala.glb > /dev/null 2>&1; done
T=/tmp/arredo_tmp; mkdir -p $T
npx gltf-transform resize $C/s1_arredo_grezzo.glb $T/a.glb --width 1024 --height 1024 > /dev/null 2>&1
npx gltf-transform webp $T/a.glb $T/b.glb --quality 85 > /dev/null 2>&1
npx gltf-transform meshopt $T/b.glb $D/s1_arredo.glb > /dev/null 2>&1
SCALA=0.43000219081875335 OIDN=s1 python3 script/luce_in_webp.py $C $C/webp s1,s2,s3
cp $C/webp/*_lm_*.webp $D/
cp ph/pronte/pbr_*.webp $D/
mkdir -p $D && cp $C/webp/luce_info.json $C/webp/luce_info.json 2>/dev/null || true
ls -la $D/s1_arredo.glb $D/*lm_arredo* 
