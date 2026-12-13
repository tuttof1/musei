#!/bin/bash
# McLaren v3: copia i file della v2 (vetture, foto, geometria delle sale), comprime l'arredo, converte le mappe di luce, monta la pagina.
# Uso: prepara_mclaren.sh cartella_cottura cartella_uscita   (OIDN=s1,s2,s3 per pulire le mappe con OpenImageDenoise)
set -e
C=$1; D=$2; Q=$(dirname $(readlink -f $0)); V2=/home/claude/musei/mclaren-v2; L=/home/claude/lavoro
mkdir -p $D
cp $V2/auto_*.glb $V2/foto_*.webp $V2/s?_sala.glb $D/
cd $L
T=/tmp/arredo_mcl; mkdir -p $T
for k in s1 s2 s3; do
  npx gltf-transform resize $C/${k}_arredo_grezzo.glb $T/a.glb --width 1024 --height 1024 > /dev/null 2>&1
  npx gltf-transform webp $T/a.glb $T/b.glb --quality 85 > /dev/null 2>&1
  npx gltf-transform meshopt $T/b.glb $D/${k}_arredo.glb > /dev/null 2>&1
done
# scala comune calcolata su tutte le sale, poi una sala alla volta (meno memoria)
SCALA=$(python3 -c "import numpy as np,sys; v=np.concatenate([(lambda p: p[p.sum(2)>1e-6].ravel())(np.load('$C/'+k+'_lm_pavimento.npy')) for k in ('s1','s2','s3')]); print(0.92/float(np.percentile(v,99.6)))")
for k in s1 s2 s3; do SCALA=$SCALA python3 $Q/luce_in_webp.py $C $C/webp/$k $k; mv $C/webp/$k/*.webp $C/webp/; cp $C/webp/$k/luce_info.json $C/webp/luce_info.json; done
cp $C/webp/*_lm_*.webp $C/webp/luce_info.json $C/
cp $C/webp/*_lm_*.webp $D/
cp /home/claude/musei/officina/ph/pronte/pbr_*.webp $D/
for k in s1 s2 s3; do cp $C/${k}_ostacoli.json $C/webp/ 2>/dev/null || true; done
[ -f $C/panorami.json ] && cp $C/panorami.json $C/webp/ && cp $C/pano_*.webp $D/ 2>/dev/null || true
python3 $Q/monta_mclaren.py $V2 $C/webp $D
ls -la $D | awk '{s+=$5} END {print "peso totale MB:", s/1048576}'
