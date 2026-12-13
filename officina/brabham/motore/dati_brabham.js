const MOD = {
  bt46b: ['18e99a321aca4670a56659b498a2236d', 'Dave Love («Tyler_Dave»)', 'origine da verificare: su Sketchfab ci sono altri due caricamenti identici di altri utenti', 'CC BY 4.0', '1978 Brabham BT46B'],
  bt52: ['fb5eb650f4584192bf7d6b25d39d3688', 'Dave Love («Tyler_Dave»)', 'origine da verificare: è uguale al modello di MattDoesBlender, che lo pubblica con licenza CC BY-NC-SA', 'CC BY 4.0', '1983 Brabham BT52']
};
const FOTO_CREDITI = [
  ['Jack Brabham, GP d\'Olanda 1966', 'Eric Koch / Anefo, Wikimedia Commons, CC BY-SA 3.0 nl'],
  ['La BT19 all\'Adelaide Motorsport Festival 2026', 'Yu Chu Chin, Wikimedia Commons, CC BY-SA 4.0'],
  ['Nelson Piquet, Brabham BT49, Monaco 1980', 'Carlomarzetti, Wikimedia Commons, CC BY 4.0']
];
const P_ = (titolo, etichetta, kicker, leggio, html, nome, sotto, righe, frase, colore) => ({ titolo, etichetta, kicker, leggio, html, colore, disegna: pannelloStd(nome, sotto, righe, frase) });
const dl = coppie => '<dl>' + coppie.map(([a, b]) => '<dt>' + a + '</dt><dd>' + b + '</dd>').join('') + '</dl>';
const COLLEZIONE = [
  // ---------------- SALA 1 · 1962-1977
  { posto: 'BT19', pannello: 'bt19', scheda: P_('Brabham BT19 · 1966', 'Campione del mondo 1966', 'Posto per la Brabham BT19 · campione 1966', ['1966', 'Jack Brabham', '«Old Nail»'],
    dl([['Progettista', 'Ron Tauranac'], ['Motore', 'Repco 620, V8 a 90°, 3 litri'], ['Pilota', 'Jack Brabham'], ['Mondiale', '1966 e 1967'], ['Vittorie', '4, tutte nel 1966 con Jack Brabham: Francia, Gran Bretagna, Olanda, Germania'], ['Pole', '3'], ['Titoli', 'piloti 1966 (Jack Brabham) e costruttori 1966']]) +
    '<p class="nota">Jack Brabham la chiamava «Old Nail». È la prima vettura con il nome del suo pilota a vincere una gara del Mondiale. Ne fu costruito un solo esemplare: oggi è della Repco ed è esposta dal 2008 al National Sports Museum di Melbourne (Wikipedia).</p>',
    'BT19', 'Campione del mondo 1966', ['4 vittorie con Jack Brabham', 'Motore Repco V8, 3 litri', 'Progetto di Ron Tauranac'], 'L\'unico pilota campione su una vettura che porta il suo nome.', VERDE) },
  { posto: 'BT20', pannello: 'bt20', scheda: P_('Brabham BT20 · 1966-1967', 'Le campioni del 1967', 'Posto per la Brabham BT20', ['1966 – 1967', 'Denny Hulme', 'Monaco 1967'],
    dl([['Progettista', 'Ron Tauranac'], ['Motore', 'Repco-Brabham V8, 3 litri'], ['Piloti', 'Denny Hulme, Jack Brabham'], ['Debutto', 'GP di Francia 1966'], ['Vittorie', '1: GP di Monaco 1967 con Denny Hulme'], ['Pole', '2'], ['Titoli', 'ha corso negli anni dei titoli costruttori 1966 e 1967']]) +
    '<p class="nota">Nelle sue prime 10 gare ha fatto 7 podi e una vittoria. Nel 1967 Denny Hulme è campione del mondo e la Brabham vince il secondo titolo costruttori di fila (Wikipedia).</p>',
    'BT20', 'Campione costruttori 1966 e 1967', ['Vittoria a Monaco 1967 con Hulme', '7 podi nelle prime 10 gare', 'Motore Repco V8, 3 litri'], 'Denny Hulme campione del mondo 1967.', VERDE) },
  { posto: 'BT24', pannello: 'bt24', scheda: P_('Brabham BT24 · 1967', 'Hulme campione 1967', 'Posto per la Brabham BT24', ['1967 – 1968', 'Brabham, Hulme', '3 vittorie'],
    dl([['Progettista', 'Ron Tauranac'], ['Motore', 'Repco-Brabham RB740, V8 a 90°, 3 litri'], ['Piloti', 'Jack Brabham, Denny Hulme; nel 1968 Jochen Rindt e Dan Gurney'], ['Debutto', 'GP del Belgio 1967'], ['Vittorie', '3 nel 1967: Francia e Canada con Jack Brabham, Germania con Denny Hulme'], ['Titoli', 'piloti 1967 (Hulme) e costruttori 1967, con la BT19 e la BT20']]) +
    '<p class="nota">Nasce dalla Formula 2 BT23: leggera e compatta, con il telaio a traliccio di tubi a cui Tauranac restava fedele. Hanno corso solo tre telai (Wikipedia).</p>',
    'BT24', 'Il titolo di Denny Hulme', ['3 vittorie nel 1967', 'Francia, Germania, Canada', 'Telaio a traliccio di tubi'], 'Leggera e compatta, nata dalla Formula 2 BT23.', VERDE) },
  { posto: 'BT33', pannello: 'bt33', scheda: P_('Brabham BT33 · 1970', 'La prima monoscocca', 'Posto per la Brabham BT33', ['1970 – 1971', 'Jack Brabham', 'Sudafrica 1970'],
    dl([['Progettista', 'Ron Tauranac'], ['Motore', 'Ford Cosworth DFV, V8 a 90°, 3 litri'], ['Piloti', 'Jack Brabham e Rolf Stommelen (1970); Graham Hill e Tim Schenken (1971)'], ['Debutto', 'GP del Sudafrica 1970'], ['Vittorie', '1: GP del Sudafrica 1970, alla prima gara, con Jack Brabham partito in pole'], ['Pole', '2']]) +
    '<p class="nota">È la prima monoscocca di Tauranac in Formula 1, imposta dalle nuove regole sui serbatoi. L\'ultima gara del Mondiale la fa a Monaco nel 1972 con Wilson Fittipaldi (Wikipedia).</p>',
    'BT33', 'L\'ultima vittoria di Jack', ['Sudafrica 1970, alla prima gara', 'Prima monoscocca di Tauranac', 'Motore Ford Cosworth DFV'], 'Jack Brabham vince partendo dalla pole.', BLU) },
  { posto: 'BT44', pannello: 'bt44', scheda: P_('Brabham BT44 · 1974-1975', 'La prima di Gordon Murray', 'Posto per la Brabham BT44 e BT44B', ['1974 – 1975', 'Reutemann, Pace', '5 vittorie'],
    dl([['Progettista', 'Gordon Murray'], ['Motore', 'Ford Cosworth DFV, V8, 3 litri'], ['Piloti', 'Carlos Reutemann, Carlos Pace'], ['Debutto', 'GP d\'Argentina 1974'], ['Vittorie', '5: Sudafrica, Austria e Stati Uniti 1974 con Reutemann; Brasile 1975 con Pace, Germania 1975 con Reutemann'], ['Pole', '2'], ['1975', 'Brabham 2ª tra i costruttori, Reutemann 3° tra i piloti']]) +
    '<p class="nota">La vittoria in Brasile nel 1975 è l\'unica della carriera di Carlos Pace, nel Gran Premio di casa (Wikipedia).</p>',
    'BT44', 'Il disegno di Gordon Murray', ['5 vittorie nel 1974-75', 'Reutemann e Pace', 'Motore Ford Cosworth DFV'], 'Pace vince in Brasile, nel suo Gran Premio di casa.', BLU) },
  { posto: 'BT45', pannello: 'bt45', scheda: P_('Brabham BT45 · 1976-1978', 'Il 12 cilindri Alfa Romeo', 'Posto per la Brabham BT45', ['1976 – 1978', 'Pace, Watson', 'motore Alfa Romeo'],
    dl([['Progettista', 'Gordon Murray; motore di Carlo Chiti (Alfa Romeo)'], ['Motore', 'Alfa Romeo 115-12, 12 cilindri piatto (boxer), circa 500 cv'], ['Piloti', 'Carlos Pace, Carlos Reutemann (1976); John Watson, Hans-Joachim Stuck (1977); Niki Lauda (BT45C, 1978)'], ['Debutto', 'GP del Brasile 1976'], ['Pole', '1: John Watson al GP di Monaco 1977']]) +
    '<p class="nota">È la prima Brabham con il motore Alfa Romeo. Nel 1977 Carlos Pace è secondo alla prima gara e in Sudafrica guida per 13 giri con la BT45B; pochi giorni dopo muore in un incidente aereo (Wikipedia).</p>',
    'BT45', 'Arriva l\'Alfa Romeo', ['Motore 12 cilindri piatto', 'Pole a Monaco 1977 (Watson)', 'Progetto di Gordon Murray'], 'La prima Brabham con il motore Alfa Romeo.', '#c8102e') },
  // ---------------- SALA 2 · 1978-1992
  { posto: 'BT46B', glb: 'bt46b', scheda: {
    modello: 'Brabham BT46B', anno: 1978, kicker: '1978 · la vettura col ventilatore', motore: 'Alfa Romeo 12 cilindri piatto, 2995 cm³, circa 520 cv',
    piloti: ['Niki Lauda', 'John Watson'], breve: 'Una sola gara, una vittoria: Svezia 1978',
    risultati: ['Al GP di Svezia 1978, l\'unica gara della BT46B, vince Niki Lauda.', 'Con la BT46 normale Lauda vince anche il GP d\'Italia 1978.', 'Progetto di Gordon Murray, con David Cox per la versione B.'],
    nota: 'Dietro ha un grande ventilatore: ufficialmente serviva a raffreddare il motore, in realtà aspirava l\'aria da sotto la vettura e la teneva incollata alla pista. Dopo la vittoria in Svezia la Brabham la ritirò per decisione di Bernie Ecclestone, anche se la FIA ne permetteva l\'uso (Wikipedia).' } },
  { posto: 'BT49', pannello: 'bt49', scheda: P_('Brabham BT49 · 1981', 'Piquet campione 1981', 'Posto per la Brabham BT49 · campione 1981', ['1979 – 1982', 'Nelson Piquet', 'campione 1981'],
    dl([['Progettisti', 'Gordon Murray (direttore tecnico), David North'], ['Motore', 'Ford Cosworth DFV, V8 a 90°, 3 litri'], ['Piloti', 'Nelson Piquet, Ricardo Zunino, Héctor Rebaque, Riccardo Patrese'], ['Debutto', 'GP del Canada 1979'], ['Vittorie', '7: Long Beach, Olanda e Italia 1980; Argentina, San Marino e Germania 1981 (tutte Piquet); Monaco 1982 (Patrese)'], ['Pole', '6'], ['Titoli', 'piloti 1981 (Nelson Piquet)']]) +
    '<p class="nota">Fu costruita in sole sei settimane, quando Ecclestone ruppe con l\'Alfa Romeo. Nel 1981 la BT49C usava una sospensione idropneumatica che abbassava la vettura in pista. Ne furono costruite 17 (Wikipedia).</p>',
    'BT49', 'Nelson Piquet campione 1981', ['7 vittorie nel 1980-82', 'Costruita in sei settimane', 'Motore Ford Cosworth DFV'], 'Il primo dei due titoli di Piquet con la Brabham.', BLU) },
  { posto: 'BT52', glb: 'bt52', scheda: {
    modello: 'Brabham BT52', anno: 1983, kicker: '1983 · il primo titolo con il turbo', motore: 'BMW M12/13, 4 cilindri in linea, 1,5 litri, turbo', campione: 'CAMPIONE 1983',
    piloti: ['Nelson Piquet', 'Riccardo Patrese'], breve: 'Piquet campione del mondo · 4 vittorie',
    risultati: ['Piquet vince in Brasile, in Italia e al GP d\'Europa; Patrese vince in Sudafrica.', 'Nelson Piquet è campione del mondo: è il primo titolo vinto con un motore turbo.', 'Stagione: 4 vittorie e 2 pole; dopo il GP del Canada arriva la BT52B, che vince 3 delle ultime 7 gare.'],
    nota: 'Gordon Murray la disegna da capo in sei settimane, quando vengono vietate le vetture a effetto suolo: tre BT51 già pronte furono buttate. Circa il 70% del peso sta sul posteriore, da qui la forma «a freccia» (Wikipedia).' } },
  { posto: 'BT55', pannello: 'bt55', scheda: P_('Brabham BT55 · 1986', 'La «sogliola»', 'Posto per la Brabham BT55', ['1986', 'Patrese, de Angelis', 'la «sogliola»'],
    dl([['Progettisti', 'Gordon Murray (direttore tecnico), David North; motore di Paul Rosche (BMW)'], ['Motore', 'BMW M12/13, 4 cilindri in linea, 1,5 litri, turbo, montato inclinato su un fianco'], ['Piloti', 'Riccardo Patrese, Elio de Angelis, poi Derek Warwick'], ['Debutto', 'GP del Brasile 1986']]) +
    '<p class="nota">Bassissima, per portare aria pulita all\'alettone posteriore: per questo la chiamavano «sogliola». È la prima Brabham con la monoscocca tutta in materiale composito. A Monza Warwick tocca 347 km/h. Elio de Angelis muore nei test al Paul Ricard (Wikipedia).</p>',
    'BT55', 'La «sogliola» del 1986', ['Motore BMW turbo inclinato', 'Monoscocca in composito', '347 km/h a Monza (Warwick)'], 'Così bassa da sembrare sdraiata sulla pista.', BLU) }
];
const ORDINE = ['BT24', 'BT19', 'BT33', 'BT44', 'BT20', 'BT45', 'BT46B', 'BT49', 'BT52', 'BT55'];
const INGRESSO = { id: 'ingresso', tipo: 'sala', nome: 'Il museo', cam: [6.4, 1.75, 14.0], guarda: [26, 2.2, 14], kicker: 'Sala 1 · 1962 – 1977', titolo: 'Museo Brabham',
  html: '<ul><li>Un\'officina inglese degli anni \'60-\'70: mattoni dipinti di bianco con la fascia blu, lesene di mattoni rossi, banchi di lavoro e luce calda.</li><li>Sala 1 (1962-1977): sulle isole la BT19 e la BT20, le campioni del 1966 e 1967. Sala 2 (1978-1992), oltre il varco: la BT46B col ventilatore e, sulle isole, la BT49 e la BT52 dei titoli di Nelson Piquet.</li><li>Brabham: 35 vittorie, 2 titoli costruttori (1966, 1967) e 4 titoli piloti: Jack Brabham 1966, Denny Hulme 1967, Nelson Piquet 1981 e 1983 (Wikipedia, controllato su Jolpica-F1).</li></ul>' };
const CREDITI_FINE = '<p><b>Dati</b>: Wikipedia inglese (voci delle vetture e «Brabham»), vittorie controllate su Jolpica-F1.</p><p><b>Sala, luci e visita</b>: Tutto F1, dalla tavola di stile approvata da Luca. Il B nella corona d\'alloro e le scritte sono grafiche nostre, non i marchi ufficiali. I modelli 3D sono cifrati con la chiave dell\'archivio.</p>';
const TITOLI_BRABHAM = ['Costruttori: 1966 · 1967', 'Piloti: Jack Brabham 1966 · Denny Hulme 1967', 'Nelson Piquet 1981 · 1983'];
const NUMERI_BRABHAM = ['35 vittorie', 'Dal 1962 al 1992 (assente nel 1988): 2 titoli costruttori e 4 titoli piloti.', 'Jack Brabham è l\'unico campione del mondo su una vettura con il suo nome (Wikipedia).'];
const PANNELLO_E0 = ['1962 · Motor Racing Developments', ['La squadra nasce nel 1962 come Motor Racing Developments, fondata da Jack Brabham e Ron Tauranac.', 'Esordio nel Mondiale al GP di Germania 1962.', 'Le prime vittorie sono di Dan Gurney nel 1964, in Francia e in Messico.']];
const PANNELLO_E1 = ['1966 – 1967 · il V8 Repco', ['Nel 1966 arriva il motore australiano Repco, un V8 di 3 litri.', 'Due titoli costruttori di fila e due titoli piloti: Jack Brabham nel 1966, Denny Hulme nel 1967.', 'Con la Repco la Brabham vince 8 gare.']];
const PANNELLO_MURRAY = ['Gordon Murray · lo studio', ['Disegna la BT44 (1974), la BT46B col ventilatore (1978), la BT49 (1979) e la BT52 (1983), con David North come capo progettista nelle ultime.', 'Sotto Bernie Ecclestone la squadra porta in F1 i freni in carbonio e torna al rifornimento in gara (GP di Gran Bretagna 1982).']];
