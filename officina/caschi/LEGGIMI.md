# officina/caschi — Museo dei caschi v2 (versione leggera)

Solo tasto HD (effetti e riflesso del pavimento), Vista HD (3 panorami) e foto, sulla pagina della v1. Nessun arredo nuovo.
- `patch_caschi.py`: dalla v1 alla v2 (copia i file cifrati della v1 e aggiunge il modulo `qualita_caschi.js`).
- `esporta_caschi.mjs` + `panorama_caschi.py`: panorami con la luce cotta del sito usata come emissione (Cycles + OIDN).
- `cifra_pano.py`: i panorami sono cifrati (.webpx) come i caschi; la chiave arriva solo da CHIAVE_MUSEI.
