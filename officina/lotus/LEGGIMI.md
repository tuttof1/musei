# officina/lotus — sorgenti del Museo Lotus v2 (e attrezzi condivisi con Pionieri v2)

Copie mie degli attrezzi della Williams v4, adattate ai musei «a sale» (i file comuni in officina/ restano com'erano).

- `script/lib2.py`: costruisce le sale e cuoce la luce (128 campioni, mappe 2048, OpenImageDenoise) con l'ARREDO nella scena (fa ombra) e cotto in un atlante per sala.
- `script/arredo_comune.py`: pezzi d'arredo (copia adattata di officina/script/arredo_williams.py più pezzi nuovi: casco aperto, volante di legno, ruota a raggi, motore in linea, stendardi, schermo appeso).
- `script/arredo_lotus.py`, `lotus2.py`: arredo e cottura della Lotus v2. `arredo_pionieri.py`, `pionieri2.py`: Pionieri v2.
- `script/esporta_sale.mjs` + `panorama_sale.py`: Vista HD (scena esportata dal sito, luci della cottura, Cycles + OIDN).
- `motore/qualita_sale.js` + `patch_hd.py`: tasto HD, effetti, riflesso vero, vernice, ostacoli dell'arredo (anche per la visita guidata), Vista HD, foto.
- `motore/build_hd.py`: monta la pagina e cifra i file 3D. La chiave arriva solo dalla variabile CHIAVE_MUSEI (mai nei file).
- Modelli e trame: Poly Haven (CC0), scaricati con `script/scarica_ph.py`.
