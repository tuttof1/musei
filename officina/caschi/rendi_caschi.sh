cd /home/claude/lavoro/caschi
mkdir -p pano
for p in "centro 0 5.5" "sinistra -6.5 -1.0" "destra 6.5 -1.0"; do set -- $p
  node esporta_caschi.mjs /tmp/caschi_v2_prova scena_$1.glb $2 $3
  ESP=0.8 python3 panorama_caschi.py -- scena_$1.glb pano/$1.png 2560 48 $2 1.65 $3 | grep FATTO
done
echo FINE_PANO
