# Musei Brabham v2 e Tyrrell v2 — rapporto (13 dicembre 2026)

Questa chat ha lavorato solo su Brabham e Tyrrell. Mercedes e Benetton li fa un'altra chat.
Il rapporto sta qui perché il progetto Claude è pieno.

## Indirizzi
- https://tuttof1.github.io/musei/brabham-v2/ (commit b211a0e)
- https://tuttof1.github.io/musei/tyrrell-v2/ (commit 22cfb80)
- Le versioni v1 restano com'erano. Non ho cambiato nessun collegamento e nessun indirizzo dei QR.

## Cosa c'è (come nella Sala 1 del Williams v4)
- **Materiali veri Poly Haven (CC0):**
  - Brabham: mattoni imbiancati con la fascia blu, lesene di mattoni rossi, cemento lucido (le stesse trame del Williams);
  - Tyrrell: tavole di legno alle pareti, montanti scuri, pavimento di tavole.
- **Luce cotta:**
  - sala con 128 campioni, mappe 2048 per pareti e pavimento, 1024 per soffitto e pedane;
  - arredo con 64 campioni e mappe 1536;
  - tutto pulito con OpenImageDenoise.
- **Arredo cotto con la luce della sala:**
  - paletti con cordoni davanti alle pedane e ad anello attorno alle isole;
  - vetrine con trofeo, casco e volante; ruota in esposizione;
  - podio con fondale, schermo con le foto del museo, panche, piante;
  - 8 stendardi per museo;
  - angolo box (Brabham senza termocoperte, Tyrrell con);
  - motore DFV e alettone.
  - In più, Brabham: lo studio di Gordon Murray (tavolo da disegno, scrivania, lavagna).
  - In più, Tyrrell: il legname di «Chopper» (casse, botti, ceppo con l'ascia).
- **Ostacoli:** l'arredo non si attraversa, né col joystick né con la visita guidata. Anche la telecamera di «osserva» si ferma prima.
- **Tasto HD:** ombre N8AO, bagliore, riflesso vero del pavimento, vernice lucida. Acceso da solo su computer, spento su telefono.
- **Tasto 📷** per salvare la foto (su telefoni stretti è nascosto, come nel Williams).
- **4 «Vista HD» per museo** (2 per sala, Blender Cycles, 3072×1536). Mentre la vista è aperta l'etichetta dell'auto («Tocca per vedere») è nascosta.

## Numeri sugli stendardi (fonti: Wikipedia inglese e Jolpica-F1)
- **Brabham:**
  - 1962 nasce MRD (Brabham e Tauranac);
  - 2 titoli costruttori (1966, 1967) con il Repco V8;
  - 1966: Jack è l'unico campione con una vettura che porta il suo nome;
  - 8 vittorie con la Repco;
  - 35 vittorie (la prima in Francia nel 1964 con Gurney, l'ultima in Francia nel 1985 con Piquet);
  - 4 titoli piloti;
  - 1983, primo titolo turbo (Piquet, BT52 con motore BMW);
  - BT46B «fan car»: una gara e una vittoria (Svezia 1978, Lauda).
- **Tyrrell:**
  - 1970, la 001 esordisce in Canada;
  - 1 titolo costruttori (1971, sette vittorie);
  - 2 titoli piloti (Stewart 1971 e 1973);
  - «Chopper»: Ken Tyrrell era commerciante di legname (Wikipedia, voce Ken Tyrrell);
  - 23 vittorie (Stewart 15, Scheckter 4, Alboreto 2, Cevert 1, Depailler 1: Jolpica);
  - P34 a sei ruote: vittoria in Svezia nel 1976, Scheckter davanti a Depailler;
  - 1983 Detroit: ultima vittoria Tyrrell e ultima del Cosworth DFV;
  - 29 stagioni in F1 (1970–1998).

## Prove fatte
- **Locali, sul computer:** sale, arredo, podio, schermo, box, vetture BT52 e 015 col tasto HD; Vista HD aperta e chiusa, con l'etichetta nascosta.
- **Locali, sul telefono:** HD spento, joystick fermato dai paletti, visita guidata.
- **Sul sito pubblicato:** i due musei si caricano su computer e telefono, la password viene accettata e il joystick funziona.
- Unico «errore» in console: il controllo del podcast, che dà 404 perché il podcast Tyrrell non esiste ancora. Il tasto compare da solo quando ci sarà.

## Attrezzi
`officina/brabham/` e `officina/tyrrell/` (copie: i file comuni di `officina/` non sono stati toccati). Il LEGGIMI spiega l'uso. La password non è in nessun file.

## Cosa manca / note
- M1: i link al Brabham v2 e al Tyrrell v2 dal garage o dalla piazza vanno aggiunti da chi gestisce quelle pagine (oggi puntano alle v1).
- M2: le 4 viste HD del Tyrrell erano più scure del sito. Le ho schiarite al montaggio (`PANO_GUADAGNO=3.5`). Se serve più qualità, si possono ricalcolare con più esposizione (ESP circa 0.7).
- M3: le piante vicino al varco nella sala 1 del Brabham sono piccole (modello potted_plant_04). Si possono cambiare in una v3.
