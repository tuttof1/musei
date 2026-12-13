# Museo Brawn GP v2 — rapporto (13/12/2026)

Indirizzo: https://tuttof1.github.io/musei/brawn-v2/ (la v1 resta com'è).

## Cosa c'è di nuovo (come la Sala 1 del Williams v4)
- **Materiali veri Poly Haven (CC0)**: pavimento in cemento chiaro lucido e intonaco bianco sulle pareti (gli stessi del Williams v4: galleria bianca minimale).
- **Luce cotta in alta definizione**: Blender Cycles, 128 campioni, mappe 2048 (pavimento, pareti, arredo; pedane e soffitto 1024), pulite con OpenImageDenoise. Cottura in 58 minuti.
- **Arredo cotto con la luce** (bianco, nero e giallo fluo):
  - paletti cromati con cordoni neri attorno alla pedana girevole, aperti verso il leggio;
  - 4 stendardi appesi: campione piloti (Button, 95 punti, 6 vittorie, 4 pole), campione costruttori (172 punti, 8 vittorie, 15 podi), le 6 vittorie di Button, le 2 di Barrichello;
  - 3 vetrine: casco, trofeo, il «doppio diffusore» con il cartellino che lo spiega;
  - angolo box (resina scura, bordo fluo, cassettiera, carrello, attrezzi, gomme, lavagna «BUT P1 AUS 2009 58 GIRI»);
  - motore V8 sul cavalletto, ala posteriore, schermo con le 8 vittorie una dopo l'altra, 2 panche, 3 piante.
- **Ostacoli**: l'arredo non si attraversa, né col joystick né con la visita guidata.
- **Tasto HD**: ombre di contatto, bagliore, riflesso del pavimento, vernice lucida. Acceso su computer, spento su telefono.
- **Vista HD**: 2 panorami a 360° (ingresso e galleria), Cycles 128 campioni, 3072 × 1536. Le etichette delle vetture si nascondono.
- **Tasto 📷** per la foto (come nel Williams v4 non compare sugli schermi stretti, sotto i 440 pixel).

## Dati verificati
Jolpica-F1, stagione 2009: 17 gare, 8 vittorie (Button: Australia, Malesia, Bahrein, Spagna, Monaco, Turchia; Barrichello: Valencia, Monza), 15 podi, 5 pole (Button 4, Barrichello 1), 4 giri più veloci, 172 punti. Button campione con 95 punti, Vettel 84, Barrichello 77. Date e posizioni di partenza delle vittorie dalla stessa fonte.

## Schermo
Le foto di Wikimedia Commons non erano scaricabili: il server ha rifiutato tutte le richieste. Per questo lo schermo mostra grafiche nostre con dati veri: la nascita della squadra, le 8 vittorie una per una e il titolo. Le regole lo permettono: «grafiche fatte da noi con anni, nomi e numeri veri».

## Verifiche (computer 1280×720 e telefono 390×844)
- Nessun errore in console, nessun file mancante.
- Joystick spinto contro 271 punti dell'arredo: nessuna volta dentro.
- Visita guidata: nessun passaggio dentro l'arredo.
- Vista HD: il tasto compare vicino ai 2 punti, la vista si apre e le etichette sono nascoste.
- Foto in officina/rapporti/brawn_v2/.

## Attrezzi
In officina/maivincitrici/ e officina/brawn/ (copie adattate, i file comuni non sono stati toccati):
- cuoci.py (cottura)
- arredo_lib.py
- arredo_brawn.py
- qualita_sale.js (qualita.js per il motore a sale)
- contenuti_v2.js
- monta.py
- prepara.py
- panorama_sale.py
- esporta_sala.mjs
- verifica.mjs
- scarica_ph.py: riscarica i modelli Poly Haven. Usati: metal_tool_chest, industrial_storage_cart, metal_toolbox, combination_wrench, potted_plant_02.
