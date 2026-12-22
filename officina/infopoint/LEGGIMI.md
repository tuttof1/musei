# officina/infopoint — Interno dell'Info point (infopoint-v1)

Padiglione di 10 × 7 m in nero e legno, fatto secondo la tavola d'interni approvata da Luca (22/12/2026): travi di legno lamellare incrociate da travi d'acciaio nero, parete di fondo in listelli di legno, bancone curvo bianco con la fascia rossa, 4 totem, schermo grande, conto alla rovescia, mappa della piazza con l'elenco dei musei, panca rossa, depliant, tavolini con gli sgabelli rossi e piante. Stesso metodo del negozio dei poster: luce cotta in Blender (giorno e sera), trame Poly Haven (CC0), file cifrati con la chiave dell'archivio.

**Gli schermi** li disegna la pagina, solo con dati veri: conto alla rovescia alla prima gara del 2027 (GP del Bahrain, 14 marzo, 16:00 italiane), stagione 2027 (24 GP e 10 Sprint), meteo dal vivo sul circuito (Open-Meteo), mappa della piazza (posizioni da piazza-v20, in `mappa_piazza.json`), biglietti ufficiali (tickets.formula1.com). Quando il centro notizie sarà acceso, basta riempire `collegamenti` in DATI (per esempio `{"risultati": "../../archivio/news/..."}`): toccando il totem si apre quella pagina.

## Rifare
Nella v1 la vista HD a 360° non c'è: nei panorami gli schermi venivano bianchi (li disegna la pagina, non Blender).

1. `python3 infopoint.py -- cotta 160` (con `GPU=1` usa la scheda video; `RIMB` = rimbalzi; terzo argomento `1` solo geometria, `a` anteprime, `p` solo panorami).
2. Copia in `cotta` il modello della pianta: `mod_potted_plant_02.glb` (gltf-transform copy + resize 1024 + webp dal gltf di `../ph/mod`).
3. `CHIAVE_MUSEI=… ESP_GIORNO=3.4 ESP_SERA=1.3 python3 costruisci_infopoint.py cotta ../../infopoint-v2` (nuova versione, mai sovrascrivere).
4. `CHIAVE_MUSEI=… python3 prova_infopoint.py ../../infopoint-v2 foto` per le foto di prova da telefono e PC.

La password non si scrive mai nei file: passa solo dalle variabili d'ambiente.
