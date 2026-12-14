# officina/cinema — Cinema v1 (foyer + sala)

Attrezzi con cui è stato fatto `cinema-v1`. Non è una pagina da visitare.

- `cinema.py`: costruisce foyer (14 × 18 m) e sala (12 × 18 m, alta 9,5 m) in Blender e cuoce la luce (Cycles): foyer acceso; sala accesa e sala in proiezione (luce dallo schermo). Esporta foyer, sala e una poltrona (nel sito diventa 126 copie).
- `vista.py` + `rendi_pano.sh` + `panorami.json`: le 3 foto a 360° della «Vista HD» (con `DETTAGLI=1` aggiunge locandine, insegne e piante).
- `moquette.py`: disegno della moquette (motivi dorati nostri su trama Poly Haven CC0).
- `locandine.py`: locandine generiche per decennio (monoposto stilizzate, niente volti né titoli veri).
- `video_prova.py`: i due video segnaposto (conto alla rovescia sullo schermo, corridoio «in arrivo»).
- `assembla.py`: monta la cartella `cinema-vN` (mappe di luce pulite con OpenImageDenoise, modelli compressi, trame, video, pagina). Cifra tutto se trova la chiave in `CHIAVE_MUSEI`; la password non va mai nei file.
- `pagina/`: corpo, stile e motore della pagina (three.js).
- `prova.mjs`: foto di prova con Playwright.

Per cambiare i video: `VIDEO_CORRIDOIO=… VIDEO_FILM=… python3 assembla.py cinema-v2` (mp4 H.264).

Regole di sempre: nuove versioni in cartelle nuove; niente a pagamento; metallo non oltre 0,5; mai la password nei file.
