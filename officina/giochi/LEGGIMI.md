# officina/giochi — Sala giochi v1 (interno)

Pagina: https://tuttof1.github.io/musei/giochi-v1/ (cartella `giochi-v1`). Stesso metodo dei musei (Williams v4, caschi-v2): luce cotta in Blender, materiali veri, tasto HD, Vista HD, foto, file cifrati con la chiave dell'archivio.

## Pezzi
- `script/sala_giochi.py`: costruisce in Blender la sala 22 × 16 m (h 7 m, capriate nere a vista) con tutto l'arredo: 12 cabinati, 4 simulatori su pedane con luce blu, 2 flipper, banco gettoni e cambio, tabellone «Record del giorno», murale, neon fucsia/azzurro/giallo, vetrata d'ingresso, lampade, 4 piante (Poly Haven, CC0). Cuoce la luce per «giorno» o «sera» (Cycles CPU). Con `ANTEPRIMA=1` fa solo una foto di controllo; con `PANO=<cartella>` calcola i panorami della Vista HD con i disegni della pagina.
- `script/cuoci.sh`: cottura completa (sera, poi giorno). `script/panorami.sh`: i panorami (3 punti × giorno e sera).
- `script/macchine_v1.json`: **quale gioco va su quale macchina** (C01–C12 cabinati, S01–S04 simulatori, F01–F02 flipper). Per cambiare un gioco o mettere l'indirizzo di «Fai un giro» si cambia solo qui (campo `url`, relativo a `base`) e si rimonta la pagina.
- `script/monta_giochi.py`: mappe di luce → webp (OpenImageDenoise), sala → glb compresso (meshopt), schermi e video, cifratura e pagina. La chiave arriva solo dalla variabile `CHIAVE_MUSEI` (mai nei file).
- `script/registra2.mjs`: registra 8 s di ogni gioco della sezione «Gioca» dell'archivio per gli schermi dei cabinati (immagine da lontano, video da vicino).
- `script/esporta_disegni.mjs`: salva i disegni fatti nel codice (insegne, fianchi, moquette…) per i panorami.
- `script/prova_giochi.mjs`: foto di prova con Playwright (telefono e PC).
- `pagina/`: il programma della sala (`sala_giochi.js`), lo stile e il corpo della pagina.

## Regole
Nuove versioni in cartelle nuove · niente a pagamento · metallo ≤ 0,5 · mai la password nei file · nessun marchio di videogiochi (nomi e grafiche inventati) · crediti nel tasto «i» della pagina.
