# Salto di qualità — Museo Ferrari v3 e Museo Benetton v8 (13/12/2026, v1)

Chat dedicata solo a Ferrari e Benetton. Gli altri musei e i file comuni di `officina/` non sono stati toccati.

## Indirizzi
- https://tuttof1.github.io/musei/ferrari-v3/ (3 sale)
- https://tuttof1.github.io/musei/benetton-v8/ (1 sala)
- ferrari-v2 e benetton-v7 restano dove sono. Nessun indirizzo dei QR è cambiato.

## Come è stato adattato il motore
- Ferrari v2 e Benetton v7 hanno una versione più vecchia del motore del Williams (senza `qualita.js`) e i loro file Blender originali non esistono più.
- La luce è stata rifatta partendo dalla geometria già pubblicata (`sala.glb` decompresso), così forma, pannelli, pedane e colori approvati restano identici. Script: `officina/ferrari/rifai_sala.py`.
- `qualita.js` è copiato e adattato in `officina/ferrari/qualita_squadre.js` e vale per tutti e due i musei:
  - stendardi, fondale, lavagna e schermo sono presi da `DATI.qa`, sala per sala;
  - il riflesso del pavimento funziona in tutte le sale;
  - il pavimento usa le trame del museo;
  - durante la Vista HD le etichette delle vetture sono nascoste.
- Gli innesti nella pagina li fanno `costruisci_ferrari.py` e `costruisci_benetton.py`:
  - materiali veri e arredo cotto;
  - ostacoli dell'arredo per il joystick e per la visita guidata;
  - vernice lucida, tasto HD, Vista HD, tasto 📷.

## Cottura
- Cycles su CPU, 128 campioni, una sala alla volta.
- Mappe: pareti 2048, pavimento 2048, arredo 2048, pedane 1024. Pulite con OpenImageDenoise (`officina/ferrari/oidn_lm.py`).
- Luci: una luce ad area per ogni piastra luminosa del soffitto, più un faretto per ogni pannello.
- Tempi: circa 1 ora e 50 per ogni sala Ferrari, circa 1 ora e 45 per la Benetton.
- Forza della luce: LUCE 3,2 per la Ferrari e 4,6 per la Benetton. Guadagno muri 1,55 per la Ferrari e 1,9 per la Benetton, per avere sale luminose come prima.

## Arredo
- **Ferrari Sala 1 (1952-1994)**:
  - paletti in ottone con cordoni rossi;
  - 3 vetrine (trofeo, volante in legno, casco) e la ruota d'epoca;
  - angolo box anni '70 con lavagna «P1 FER»;
  - motore 12 cilindri piatto e alettone alto anni '70;
  - schermo con 11 foto d'epoca, panche, 4 piante, 4 stendardi.
- **Ferrari Sala 2 (1997-2006)**:
  - podio dei campioni con fondale «Schumacher 2000-2004» e trofeo;
  - motore V10, alettone, angolo box, schermo con 2 foto, 3 vetrine e la ruota;
  - panche, piante, 4 stendardi.
- **Ferrari Sala 3 (2008-2026)**:
  - schermo al centro con 7 foto e panca;
  - angolo box moderno, motore V6 turbo ibrido, alettone;
  - 4 vetrine e 2 ruote, panche, piante, 4 stendardi.
- **Benetton**:
  - paletti con cordoni verdi;
  - vetrina con casco e panca all'ingresso;
  - angolo box anni '90 sotto il logo con motore V10 e gomme;
  - 2 schermi a muro sopra i leggii, 3 piante;
  - 4 stendardi verdi appesi in alto, a 2,5 m, rivolti al corridoio.
  - Arredo leggero, perché la sala è piccola: il corridoio centrale resta libero.
- Tutto lo scudo Ferrari è senza cavallino, come prima (scudo giallo con il tricolore).

## Numeri degli stendardi (verificati)
- Fonti: Jolpica-F1, campioni stagione per stagione e vittorie gara per gara (`officina/ferrari/numeri.py`), più la parete d'onore della v2 calcolata fino ad Abu Dhabi 2026.
- **Ferrari**:
  - Sala 1: 9 titoli piloti (Ascari 1952-53, Fangio 1956, Hawthorn 1958, Phil Hill 1961, Surtees 1964, Lauda 1975-77, Scheckter 1979); 8 titoli costruttori (1961, 1964, 1975, 1976, 1977, 1979, 1982, 1983); 104 vittorie dal 1951 al 1994, la prima a Silverstone 1951 con González; primo Mondiale a Monaco 1950, Ascari 2° con la 125 F1.
  - Sala 2: 6 titoli costruttori di fila (1999-2004); 5 titoli piloti di Schumacher (2000-2004); 84 vittorie dal 1997 al 2006 (69 Schumacher, 9 Barrichello, 4 Irvine, 2 Massa); 72 vittorie di Schumacher con la Ferrari (1996-2006).
  - Sala 3: 16 titoli costruttori (l'ultimo nel 2008); 15 titoli piloti (l'ultimo Räikkönen 2007); 250 vittorie in tutto (1951-2026); 49 vittorie dal 2008 al 2026.
  - Attenzione: Jolpica elenca due vincitori per l'Argentina 1956, perché Fangio e Musso condivisero la stessa vettura. Si conta una vittoria per gara: 250, non 251.
- **Benetton**: 2 titoli piloti (Schumacher 1994 e 1995); 1 titolo costruttori (1995, con 11 vittorie nell'anno); 27 vittorie (19 Schumacher, 3 Piquet, 2 Berger, 2 Herbert, 1 Nannini); prima vittoria Messico 1986 con Berger, ultima Germania 1997 con Berger.

## Materiali e licenze
- Poly Haven CC0:
  - pavimento e muri Ferrari: le stesse trame del Williams (`officina/ph/pronte`);
  - parquet Benetton: «Laminate Floor 02» (Dario Barresi, Charlotte Baglioni), ricolorato color miele;
  - modelli: piante, cassette e carrelli degli attrezzi, chiave, pinze.
- Foto degli schermi Ferrari: solo foto già presenti nella v2, con i loro crediti.
- Benetton: nell'archivio non ci sono foto Benetton con i crediti. Lo schermo mostra quindi cartelli disegnati da noi con anni e fatti veri. Nessuna immagine inventata.
- Metallo sempre non oltre 0,5. Niente a pagamento. Nessuna password nei file.

## Vista HD
- 8 panorami a 360° (3072 × 1536) calcolati in Cycles con le stesse luci della cottura:
  - Ferrari: Sala 1 ingresso e centro, Sala 2 podio e fondo, Sala 3 ingresso e parete d'onore;
  - Benetton: ingresso e centro.
- Le scene vengono esportate dal sito (`esporta_scena.mjs` della cartella ferrari, che porta il visitatore nella sala giusta) e i panorami calcolati con `panorama_squadre.py`.
- Per la Sala 2 si esporta solo la sala stessa, perché la scena intera non sta in 8 GB. Dai varchi verso le sale vicine si vede quindi un'apertura scura.

## Problemi aperti
- Lo schermo grande nei panorami Ferrari appare scuro: è una trama disegnata dal sito, che l'esportazione non porta con sé.
- Il motore e l'alettone sono stilizzati (fatti con forme semplici), come nel Williams.

## Verifiche fatte (13/12/2026)
- Ferrari v3:
  - visita guidata con 27 tappe, fatta fotogramma per fotogramma: la camera non entra mai nell'arredo (passa a 1,83 m, sopra panche e alettone);
  - joystick: 16 direzioni × 400 passi, nessun ingresso nell'arredo;
  - Vista HD aperta e chiusa, con le etichette nascoste;
  - modalità osserva e foto 📷 provate;
  - foto da computer (1280 × 720) e da telefono (390 × 844), con il tasto HD spento sul telefono.
- Benetton v8:
  - visita guidata con 10 tappe e joystick senza urti;
  - Vista HD e foto da computer e da telefono;
  - sul telefono stretto il titolo «Museo Benetton» è nascosto, così i 4 tasti in alto stanno tutti.
- Unico errore di rete nelle prove: il podcast Ferrari (`/ferrari/podcast/ferrari.m4a`) ha un indirizzo assoluto, che esiste solo sul sito vero. Era così anche nella v2.
- Peso: ferrari-v3 60 MB (3 sale), benetton-v8 16 MB.
