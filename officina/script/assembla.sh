#!/bin/bash
# $1 = williams|redbull ; costruisce /home/claude/musei/<museo>-v1/
set -e
cd /home/claude/lavoro
M=$1; V=${2:-v1}; C=${3:-cottura/$M}; D=/home/claude/musei/$M-$V
mkdir -p $D
if [ "$M" = williams ]; then S=s1,s2,s3; IDS="fw07 fw08c fw14 fw16 fw19 fw24 fw27 fw28 fw30 fw32 fw34 fw35 fw48"; else S=s1; IDS="rb1 rb2 rb3 rb6 rb7 rb8b rb9 rb10 rb12 rb14 rb15 rb16b rb19 rb20 rb22"; fi
script/prepara_sala.sh $C $D $S
COTTURA=/home/claude/lavoro/$C python3 script/costruisci_museo.py $M $D
for i in $IDS; do cp auto_compresse/auto_$i.glb $D/; done
cp foto_pronte/$M/*.webp $D/
du -sh $D; ls $D | wc -l
