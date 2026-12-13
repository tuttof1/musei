# officina/poster — Negozio dei poster (poster-v1)

Il negozio è una bottega di 14 × 11 m con il tetto a falde, fatta secondo la tavola di progetto. Usa lo stesso metodo dei musei: luce cotta in Blender, di giorno e di sera, trame Poly Haven (CC0) e file cifrati con la chiave dell'archivio.

**I poster** sono le vetture del garage dell'archivio. Su un fondo pieno con il colore della squadra c'è il disegno di profilo, già controllato, con il nome e l'anno. Dove manca il disegno, la cornice resta vuota e dice «in preparazione».

## Aggiungere i poster nuovi (quando il garage riceve altri disegni)
Vale la regola di sempre: ogni versione va in una cartella nuova (poster-v2, v3…). La luce non va ricalcolata: basta riusare la cartella `cotta`.
1. `STATICRYPT_PASSWORD=… python3 garage_elenco.py` legge il garage di tutte le pagine pilota dell'archivio. Le pagine sono decifrate solo in memoria e lo script scrive `garage_elenco.json`.
2. Scarica dal magazzino i `.bin` delle immagini nuove (`archivio/media/`) e decifrali (`decifra_archivio.binf`).
3. `python3 fa_poster.py garage_elenco.json disegni_in_chiaro poster_pronti` rifà i poster: 2000 × 1000 per aprire e salvare, 1024 × 512 per le cornici.
4. `CHIAVE_MUSEI=… python3 costruisci_poster.py cotta poster_pronti ../../poster-v2` prepara la pagina. Le cornici prendono da sole i poster che prima mancavano.

## File
- `negozio.py`: costruisce la bottega in Blender, cuoce la luce di giorno e di sera e calcola i panorami (con l'opzione `p` fa solo i panorami).
- `costruisci_poster.py`: trasforma le mappe di luce in webp (con OpenImageDenoise), comprime la sala (meshopt), cifra tutto e monta `index.html`.
- `corpo_poster.html`: la pagina, cioè movimento, poster aperto con «Salva» in PNG, «Sfoglia», giorno e sera, HD, vista HD e foto.
- `prova_negozio.py`: fa le foto di prova da telefono e da PC.
- `crediti_polyhaven.json`: autori dei modelli e delle trame.

La password non si scrive mai nei file: passa solo dalle variabili d'ambiente. Il metallo non va oltre 0,5.
