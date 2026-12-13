# Museo delle Mai vincitrici v2 — rapporto (13/12/2026)

Indirizzo: https://tuttof1.github.io/musei/maivincitrici-v2/ (la v1 resta com'è).

## Cosa c'è di nuovo in tutte e 6 le sale (come la Sala 1 del Williams v4)
- **Materiali veri Poly Haven (CC0)**: parquet di rovere «Oak Wood Planks» (Dimitrios Savva) e intonaco bianco sulle pareti.
- **Luce cotta in alta definizione**: Cycles, 128 campioni, mappe 2048 (pavimento, pareti, arredo; pedane e soffitto 1024), pulite con OpenImageDenoise. Circa 1 ora per sala, una sala alla volta.
  - Luci della cottura: i faretti sui binari, il lucernario (cielo e sole) e la luce della sala vicina che entra dai varchi.
- **Arredo cotto con la luce, nei colori di ogni sala**:
  - paletti con cordoni davanti a ogni pedana di parete e attorno a ogni isola;
  - vetrine con casco e volante, motori, ali posteriori e ruote nei varchi tra le pedane;
  - 4 stendardi appesi per sala con il miglior risultato vero delle squadre;
  - piante ai lati dell'ingresso;
  - schermo a parete con panca davanti;
  - un angolo d'epoca a sud-est.
- **Angoli d'epoca**:
  - Sala 1 (1975-1991): officina con banco di legno, gomme senza coperte, carrello attrezzi e lavagna «SEN P2 MONACO 1984».
  - Sala 2 (1991-2002): muretto dei box con 3 monitor a tubo, sgabelli, gomme con le coperte e lavagna «PAT P2 SVEZIA 1978».
  - Sala 3 (2002-2006): spazio ospiti dei grandi marchi, con moquette, divani, tavolino, poltrona e bancone.
  - Sala 4 (2008-2010): tavolo dei tecnici con i portatili, gomme e lavagna «FIS P2 BELGIO 2009».
  - Sala 5 (2011-2012): gomme Pirelli con le bande rossa, gialla, bianca e azzurra, e i pannelli che spiegano il KERS e il DRS.
  - Sala 6 (2014-2026): power unit ibrida sul cavalletto, simulatore con 3 schermi e pannello sull'ibrido (anche le regole del 2026).
- **Stendardi**: i dati sono quelli della v1 (Jolpica-F1 e Wikipedia inglese) e non c'è mai la scritta «in arrivo».
  - Sala 1: Fittipaldi, Toleman, Leyton House, Larrousse.
  - Sala 2: Arrows, Prost, Footwork, Minardi.
  - Sala 3: Toyota, BAR, Jaguar, Super Aguri.
  - Sala 4: Force India, Sauber, Super Aguri, Lotus Racing.
  - Sala 5: Sauber, Force India, Marussia, Caterham.
  - Sala 6: Aston Martin, Haas, Audi, Caterham.
- **Schermi**: in ogni sala, una scheda per squadra (anni, miglior risultato, chi), con grafiche nostre e dati veri. Le foto di Wikimedia Commons non erano scaricabili perché il server rifiutava le richieste.
- **Ostacoli**: l'arredo non si attraversa, né col joystick né con la visita guidata. La visita guidata piega il volo attorno agli ostacoli.
- **Tasto HD** (ombre di contatto, bagliore, riflesso del pavimento, vernice lucida): acceso su computer, spento su telefono.
- **Vista HD**: 12 panorami a 360°, 2 per sala (ingresso e angolo d'epoca), Cycles 64 campioni con OpenImageDenoise, 3072 × 1536. Le etichette delle vetture si nascondono.
- **Tasto 📷**: come nel Williams v4.

## Memoria (telefono)
Con le mappe 2048 in tutte le 6 sale il telefono si sarebbe bloccato. Per questo:
- la luce in alta definizione si carica solo nella sala dove si è (le altre hanno una luce leggera da 512);
- l'arredo si carica nella sala dove si è e nelle due vicine, perché si vedono dai varchi;
- le vetture restano in memoria solo nella sala dove si è e nelle vicine (nella v1 erano due sale per parte).

## Verifiche
Vedi «Risultati delle verifiche» qui sotto (computer 1280×720 e telefono 390×844).

## Risultati delle verifiche (13/12/2026 sera)
- Joystick spinto contro l'arredo di ogni sala, da quattro lati: mai dentro, in nessuna delle 6 sale.
- Visita guidata, tutte le tappe di ogni sala: nessun volo dentro l'arredo.
  - All'inizio la telecamera di «osserva» finiva dentro la lavagna della sala 2 e vicino alla panca della sala 3. L'ho corretto: ora la telecamera si ferma prima dell'arredo.
- Vista HD: in ogni sala compare il tasto vicino ai 2 punti, la vista si apre e le etichette delle vetture sono nascoste.
- Computer 1280×720 e telefono 390×844 (sale 1 e 6): nessun errore della pagina.
- Il computer di prova (grafica software, senza scheda video) a volte perde la grafica dopo aver caricato molte sale. Due materiali di vetture già presenti nella v1 (Force India VJM01, Sauber C29) danno un avviso sugli shader solo su questa grafica software.
- Le scritte sulle canvas restano in memoria normale, così non spariscono quando la memoria scarseggia.
- I panorami delle sale 2, 3 e 4 erano usciti con i pannelli bianchi (esportazione fatta con poca memoria): li ho rifatti esportando una sala alla volta.
- Foto in officina/rapporti/maivincitrici_v2/.

## Pesi
96 MB in tutto (la v1 ne aveva 75; quasi tutto sono le 39 vetture della v1). Per ogni sala:
- arredo 1,5-3 MB;
- 5 mappe di luce HD e 4 leggere;
- 2 panorami (circa 130 KB l'uno).
- 13/12 sera: i 6 panorami delle sale 2, 3 e 4 sono stati rifatti con i pannelli e gli stendardi giusti. La sala 3 aveva le scritte bianche perché le canvas si svuotavano durante l'esportazione: ora viene esportata subito, prima delle vetture, che si esportano a parte.
