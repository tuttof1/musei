# Officina — musei a due sale (Brabham v2, Tyrrell v2)

Copie adattate degli attrezzi comuni di `officina/` (che non si toccano), per il «salto di qualità» del Williams v4 sui musei a due sale.
Fatte il 13 dicembre 2026.

## Cosa c'è
- `blender/lib.py`, `blender/due_sale.py`: costruzione delle sale come nella v1.
- `blender/lib2.py`: cottura v2. Arredo cotto con la luce della sala, 128 campioni sulla sala (64 sull'arredo), mappe da 2048 px, OpenImageDenoise. Salva anche `ostacoli.json` (cerchi x, z, r per sala) e `luci.json` (per i panorami).
- `blender/arredo_comune.py`: pezzi d'arredo. Usa le primitive di `officina/script/arredo_williams.py` (letto, non modificato) e i modelli Poly Haven (CC0).
- `blender/<museo>.py`, `blender/<museo>2.py`: la sala (v1) e l'arredo della v2.
- `motore/`: parti della pagina. `qualita_due.js` è la copia adattata di `officina/motore/qualita.js`. I testi della squadra stanno in `MUSEO.hd`, dentro `museo_<museo>2.js`.
- `motore/build_due2.py`: monta la pagina. Le sale, l'arredo e le vetture sono cifrati con la chiave dell'archivio. La password si passa solo con la variabile `TF1_PW` e non è scritta in nessun file.
- `pano/esporta_due.mjs` + `pano/panorama_due.py`: la «Vista HD», cioè panorami a 360° in Blender Cycles (2 per sala).

## Uso
1. `python3 blender/brabham2.py <cartella cottura> 128`: circa 2 ore e 15 minuti con 2 processori. Mentre gira non lanciare altri lavori pesanti: il computer ha 8 GB.
2. `TF1_PW=… python3 motore/build_due2.py brabham <cartella cottura> <uscita> 4.6`
3. Panorami: `TF1_PW=… node pano/esporta_due.mjs <uscita> scena.glb`, poi `blender -b -P pano/panorama_due.py -- scena.glb <cottura>/luci.json <cottura>/pano 4096 256 id:x:1.65:z …`. Poi rimonta la pagina (passo 2).

## Fonti dei numeri sugli stendardi
Wikipedia inglese (voci Brabham, Tyrrell Racing, Ken Tyrrell) e Jolpica-F1 (`/constructors/<id>/results/1.json`), controllati il 12 e il 13 dicembre 2026.
