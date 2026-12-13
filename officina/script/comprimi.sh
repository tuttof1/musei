#!/bin/bash
# $1 = glb originale, $2 = nome breve
set -e
cd /home/claude/lavoro
npx gltf-transform optimize "$1" /tmp/c_$2.glb --compress meshopt --texture-compress webp --texture-size 1024 > /tmp/c_$2.log 2>&1
node script/metallo.mjs /tmp/c_$2.glb auto_compresse/auto_$2.glb >> /tmp/c_$2.log 2>&1
echo "$2 $(stat -c %s auto_compresse/auto_$2.glb)"
