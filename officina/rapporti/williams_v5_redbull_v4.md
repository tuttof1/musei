# Williams v5 e Red Bull v4: salto di qualità (13/12/2026)

- Williams v5: arredo per epoca nelle Sale 2 e 3 (muretto dei box, simulatore, power unit, ala anteriore, vetrine, stendardi verificati su Jolpica), luce HD + OpenImageDenoise, 8 punti Vista HD. In Vista HD le etichette delle auto sono nascoste.
- Red Bull v4: arredo della cupola (cordoni sul lato lungo delle pedane, lasciando libero il lato del leggio; pit stop, power unit, simulatore, vetrine), stendardi Red Bull (6 costruttori, 8 piloti, 135 vittorie a fine 2026, 21 su 22 nel 2023), 2 punti Vista HD.

## Correzioni agli attrezzi (utili a tutte le chat)
- `esporta_scena.mjs`: aspetta prima le vetture della Sala 1, poi va nel punto DOVE e aspetta quelle della sala SALA (SALA vuota = tutte le vetture).
- `panorama.py`: toglie la sfera del cielo finto del sito (copriva sole e cielo); accende tutte le lampade della pianta; per la cupola niente lampade. Esposizione con ESP (Red Bull 0.34).
- `qualita.js`: stendardi per sala (`T_stendardo_<sala>_<n>`), colori e firma degli stendardi da `DATI.stendardi`, schermi per sala (`DATI.schermo[sala]`, `DATI.titoli_schermo`), `S_tempi` (monitor dei tempi) e `S_pista` (simulatore), `DATI.gira_arredo` per girare un pezzo sul posto.
- Le mappe di luce: OIDN con `maxMemoryMB 900`, altrimenti con la cottura in corso il computer finisce la memoria.
