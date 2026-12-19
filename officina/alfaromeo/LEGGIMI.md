# officina/alfaromeo — sorgenti del Museo Alfa Romeo (19/12/2026)

- `esterno/`: la facciata per la piazza (`texture.py` → `facciata.py` → `finisci.mjs` → `impacchetta.py`). Uscita: `alfaromeo-esterno-vN/`.
- `script/alfaromeo.py`: la sala (52 x 26 m, 13 posti) e la cottura della luce in Blender (`lib.py` con OpenImageDenoise di Blender, filtro RT in HDR; `ripulisci.py` rifà solo la pulizia).
- `motore/`: il museo nella pagina (motore a sale della Lotus/Pionieri v2). `motore_a_sale.js` qui carica anche le foto cifrate (`.cif`); `build_hd.py` cifra foto e loghi. Montaggio: `python3 patch_hd.py` e poi `CHIAVE_MUSEI=<hash> python3 build_hd.py alfaromeo <cotte> <uscita> 3.0`.
- `dati/`: crediti delle foto (Wikimedia Commons), schede Wikipedia estratte, risultati per stagione da Jolpica, loghi ritagliati dall'immagine di Luca.
- La chiave non è mai scritta nei file: arriva solo dalla variabile CHIAVE_MUSEI.
