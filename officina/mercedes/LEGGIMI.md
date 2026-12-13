# Officina Mercedes v4

Il «salto di qualità» del Williams v4 nella sala unica (ovale) della Mercedes. La base è la pagina della v3, che ha un motore diverso dal Williams: `monta_mercedes.py` la copia e ci innesta il modulo qualità. Molti pezzi stanno in `../mclaren/`.

- `arredo_mercedes.py`: l'arredo della sala. La W196 sta al posto d'onore, con un mezzo giro di paletti e cordoni verde acqua e un anello appeso con la scritta. Ci sono anche paletti davanti alle vetture lungo la parete, vetrine (casco, trofeo, volante anni '50), schermo con le foto, motore V6 ibrido, alettone, banco dei box con 3 monitor e gomme, ruota, podio, panche, 4 stendardi e piante. Contiene anche l'elenco degli ostacoli.
- `cuoci_mercedes.py`: cottura in Cycles a 128 campioni, con le mappe della v3 (pareti 2560, pavimento 1664×2432, pedane 1536) più l'arredo a 2048. Le luci sono faretti sulle pedane (più forte sulla W196), luci morbide dal soffitto e LED.
- `qualita_mercedes.js`: copia adattata di `motore/qualita.js`. Contiene stendardi e monitor con numeri verificati e l'anello d'onore (la scritta solo all'esterno). Il pavimento è in granito lucido, l'acciaio spazzolato resta in rilievo sull'intonaco Poly Haven e il podio è senza fondale, per non coprire il grande pannello dei campioni.
- `ph/`: granito «Granite Tile» di Charlotte Baglioni (Poly Haven, CC0).
- `prepara_mercedes.sh`: copia i file della v3, comprime l'arredo, converte le mappe e monta la pagina.
- Panorami: `../mclaren/esporta_sala.mjs` (con sala = `sala`) e `../mclaren/panorama_mcl.py` (con MUSEO=mercedes ESP=2.2). Il risultato è in `panorami_mercedes.json`.
