# Officina dei musei 3D «Tutto F1»

Qui ci sono gli attrezzi con cui è stato fatto il **Museo Williams v4**, cioè la Sala 1 col «salto di qualità». Non è una pagina da visitare.

- `script/`
  - `sala.py`: costruisce la sala in Blender e cuoce la luce (con `ARREDO=1 ALTA=1` aggiunge l'arredo).
  - `arredo_williams.py`: l'arredo della Sala 1 del Williams, da copiare e adattare per ogni sala.
  - `oidn_lm.py`: pulisce le mappe di luce con OpenImageDenoise.
  - `luce_in_webp.py`, `prepara_v4.sh`, `costruisci_museo.py` (con `QUALITA=1`): preparano i file e montano la pagina.
  - `esporta_scena.mjs` e `panorama.py`: servono per la «Vista HD». Il primo esporta la scena dal sito, il secondo calcola i panorami in Cycles.
  - `prova_museo.mjs`: fa le foto di prova con Playwright.
- `motore/`: il motore del museo. `qualita.js` contiene materiali veri, arredo, effetti, riflessi, vista HD e foto.
- `pianta/`: le piante delle sale (Williams e Red Bull).
- `ph/`: texture e modelli da Poly Haven, licenza CC0.
- `dati/`: dati e crediti.

Le regole del progetto restano quelle di sempre:

- nuove versioni, mai sovrascrivere;
- niente a pagamento;
- metallo non oltre 0,5;
- mai la password nei file.
