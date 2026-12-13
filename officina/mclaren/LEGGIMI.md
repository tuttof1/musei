# Officina McLaren v3 (e pezzi comuni usati anche dalla Mercedes v4)

Il «salto di qualità» del Williams v4 portato nelle 3 sale della McLaren. Il motore della McLaren v2 è quello da cui è nato il motore del Williams, quindi la pagina della v2 resta la base: `monta_mclaren.py` la copia e ci innesta il modulo qualità.

- `scompatta.mjs`: toglie la compressione meshopt dalla geometria delle sale della v2, perché Blender possa leggerla.
- `arredo_base.py`: i pezzi d'arredo del Williams (copia di `script/arredo_williams.py` senza la sala Williams).
- `arredo_mclaren.py`: l'arredo delle 3 sale, cioè paletti con cordoni, vetrine, panche, piante, stendardi, podio con fondale, schermo, angolo box con motore (DFV, V10, V6 ibrido) e alettone, banco con i monitor (Sala 3). Contiene anche l'elenco degli ostacoli.
- `cuoci_mclaren.py`: cottura in Cycles di una sala alla volta, a 128 campioni, con mappe 2048 (pavimento 1536×3072) e l'arredo. Le seconde UV delle sale restano quelle della v2.
- `oidn_lm.py` (libera la memoria a ogni mappa) e `luce_in_webp.py`: puliscono le mappe con OpenImageDenoise e le convertono in webp.
- `qualita_mclaren.js`: copia adattata di `motore/qualita.js`. Contiene i disegni degli stendardi, del fondale, della lavagna e dei monitor (numeri verificati), uno schermo con le foto per ogni sala, il riflesso in tutte le sale e le etichette nascoste durante la Vista HD.
- `percorso_arredo.js`: fa girare intorno all'arredo il volo della visita guidata. Vale anche per la Mercedes.
- `esporta_sala.mjs` e `panorama_mcl.py`: scena dal sito e panorami Vista HD in Cycles (3072×1536, 40 campioni, OIDN). Fuori dalla vetrata ci sono un cielo vero e l'acqua.
- `prepara_mclaren.sh`: copia i file della v2, comprime l'arredo, converte le mappe e monta la pagina.
- `verifica.mjs`: prova ostacoli, joystick, visita guidata, Vista HD ed errori.
- Dati: `vittorie_mcl_mer.json` e `campioni.json` (Jolpica-F1, 13/12/2026); `punti_panorami.json`, `panorami_mclaren.json`.

Ordine di lavoro: `cuoci_mclaren.py` su s1, s2 e s3, una alla volta. Poi `OIDN=s1,s2,s3 prepara_mclaren.sh cottura uscita`, `esporta_sala.mjs` + `panorama_mcl.py` per ogni sala, e infine di nuovo `prepara_mclaren.sh`.
