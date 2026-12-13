# Rapporto: McLaren v3 e Mercedes v4 (13/12/2026)

Questa chat ha lavorato solo su McLaren e Mercedes. Gli altri musei, i file comuni di `officina/` e gli indirizzi stampati nei QR non sono stati toccati.

- https://tuttof1.github.io/musei/mclaren-v3/ (3 sale, 54 MB)
- https://tuttof1.github.io/musei/mercedes-v4/ (1 sala, 20 MB)

## Cosa c'è in ogni sala (come la Sala 1 del Williams v4)

| Elemento | McLaren v3 (3 sale) | Mercedes v4 |
|---|---|---|
| Materiali Poly Haven CC0 | resina del pavimento e intonaco dei muri (gli stessi del Williams) | granito «Granite Tile» lucido sul pavimento, intonaco sull'acciaio (le righe spazzolate restano in rilievo) |
| Luce cotta HD | 128 campioni, mappe 2048 (pavimento 1536×3072), OpenImageDenoise | 128 campioni, mappe 2560 / 1664×2432 / 1536, arredo 2048, OpenImageDenoise |
| Paletti e cordoni | papaya (S1 e S3), neri (S2) | verde acqua, mezzo giro intorno alla W196 e davanti alle vetture |
| Vetrine | casco, trofeo e volante in ogni sala (volante d'epoca in S1) | casco, trofeo, volante anni '50 |
| Panche e piante | sì | sì |
| Stendardi con numeri veri | 4 per sala | 4 |
| Angolo box, motore, alettone | S1: box anni '70, Cosworth V8, alettone alto. S2: box anni 2000, Mercedes V10, alettone moderno. S3: box moderno, V6 ibrido, alettone, banco dei box con 3 monitor (grafico delle vittorie 2010-2026) | V6 ibrido, alettone, banco dei box con 3 monitor (vittorie 2010-2026), gomme, ruota |
| Schermo con le foto | uno per sala (foto della sala già presenti, crediti invariati) | sì (le 6 foto della v3) |
| Podio dei campioni | uno per sala, con il fondale | senza fondale: in fondo c'è già il grande pannello dei campioni, che il fondale copriva |
| Posto d'onore | — | W196 sull'isola C1, con il faretto più forte e l'anello appeso con la scritta «Mercedes-Benz W196 · Fangio campione del mondo 1954 · 1955» |
| Colori | S1 papaya, bianco e rosso senza scritte; S2 argento e nero; S3 papaya, antracite e azzurro. Nessun marchio di sponsor | nero, acciaio, verde acqua |
| Ostacoli | 264 (joystick e visita guidata) | 76 |
| Tasto HD | ombre di contatto, bagliore, riflesso del pavimento in tutte le sale, vernice lucida; acceso su computer, spento su telefono | uguale |
| Vista HD | 6 panorami in Cycles (2 per sala, 3072×1536); fuori dalla vetrata ci sono un cielo vero e l'acqua | 2 panorami (ingresso con la W196, podio) |
| Foto 📷 | sì | sì |

## Numeri verificati (Jolpica-F1 e Wikipedia inglese, 13/12/2026)

**McLaren**
- 206 vittorie: 99 nel 1966-1992, 65 nel 1993-2009, 42 nel 2010-2026. Le 4 vittorie del 1968-69 su Jolpica risultano sotto «mclaren-ford».
- 10 titoli costruttori: 1974, 1984, 1985, 1988-1991, 1998, 2024, 2025.
- 13 titoli piloti: Fittipaldi 1974, Hunt 1976, Lauda 1984, Prost 1985, 1986 e 1989, Senna 1988, 1990 e 1991, Häkkinen 1998 e 1999, Hamilton 2008, Norris 2025.
- Prima vittoria: Spa 1968, con Bruce McLaren. Prima vittoria con Mercedes: Melbourne 1997, con Coulthard. Ultima vittoria: Interlagos 2026, con Norris.
- Squadra fondata nel 1963, esordio a Monaco nel 1966, motori Mercedes dal 1995 (Wikipedia).

**Mercedes**
- 144 vittorie. La prima: Reims 1954, con Fangio. L'ultima: Qatar 2026, con Antonelli.
- 9 titoli costruttori: 2014-2021 e 2026. Nel 1954-55 il titolo costruttori non esisteva.
- 10 titoli piloti: Fangio 1954 e 1955, Hamilton 2014, 2015 e 2017-2020, Rosberg 2016, Antonelli 2026.

## Verifiche (Playwright, Chrome headless)

- McLaren: 264 ostacoli e 8 prove col joystick, nessun passaggio. Visita guidata di 24 tappe, nessun volo dentro l'arredo. Vista HD: 6 panorami su 6, etichette nascoste e tasto «Chiudi» presente. Nessun errore della pagina.
- Mercedes: 8 prove col joystick, nessun passaggio. Visita guidata di 13 tappe, nessun volo dentro l'arredo. Vista HD: 2 panorami su 2, etichette nascoste. Nessun errore. Due falsi allarmi nella prova automatica: un visitatore messo proprio dentro il podio, tra due cerchi che si sovrappongono, non viene spinto fuori, ma camminando non ci si entra.
- Sito pubblicato, aperto dall'indirizzo vero da computer e da telefono: tutto si carica. L'unico 404 è il podcast `/mclaren/podcast/mclaren.m4a`, che non esiste ancora: era così anche nella v2 e il tasto resta nascosto.
- Sul telefono le vetture Mercedes restano ben visibili: c'è un po' più di riflesso e i faretti cotti sulle pedane.

## Cose da sapere

- La geometria delle sale è quella delle versioni precedenti (le seconde UV sono uguali): è stata ricotta la luce con l'arredo.
- Nella McLaren le Sale 2 e 3 hanno chiazze di sole sul pavimento nei panorami (luce del pomeriggio dalla vetrata). È voluto e si può togliere.
- Le livree delle vetture sono quelle dei modelli 3D di prima (alcune hanno marchi di sponsor dell'epoca). L'arredo invece non ha marchi.
- Il pavimento dei box e le strisce gialle non usano la luce cotta: venivano a macchie.
- Le foto di prova sono in `rapporti/mclaren_mercedes/`.
