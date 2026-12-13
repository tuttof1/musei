#!/bin/bash
# Mercedes v4: copia i file della v3 (vetture, foto, geometria della sala), comprime l'arredo, converte le mappe di luce, monta la pagina.
# Uso: prepara_mercedes.sh cartella_cottura cartella_uscita   (OIDN=sala per pulire le mappe con OpenImageDenoise)
set -e
C=$1; D=$2; Q=$(dirname $(readlink -f $0)); V3=/home/claude/musei/mercedes-v3; L=/home/claude/lavoro
mkdir -p $D
cp $V3/auto_*.glb $V3/foto_*.webp $V3/sala.glb $D/
cd $L
T=/tmp/arredo_mer; mkdir -p $T
npx gltf-transform resize $C/sala_arredo_grezzo.glb $T/a.glb --width 1024 --height 1024 > /dev/null 2>&1
npx gltf-transform webp $T/a.glb $T/b.glb --quality 85 > /dev/null 2>&1
npx gltf-transform meshopt $T/b.glb $D/sala_arredo.glb > /dev/null 2>&1
python3 /home/claude/musei/officina/mclaren/luce_in_webp.py $C $C/webp sala
cp $C/sala_ostacoli.json $C/webp/
for g in pavimento pareti pedane; do cp $C/webp/sala_lm_$g.webp $D/lm_$g.webp; done
cp $C/webp/sala_lm_arredo.webp $D/
cp $Q/ph/pbr_pav_*.webp $D/; cp /home/claude/musei/officina/ph/pronte/pbr_muro.webp $D/
[ -f $C/panorami.json ] && cp $C/panorami.json $C/webp/ && cp $C/pano_*.webp $D/ 2>/dev/null || true
python3 $Q/monta_mercedes.py $V3 $C/webp $D
ls -la $D | awk '{s+=$5} END {print "peso totale MB:", s/1048576}'
