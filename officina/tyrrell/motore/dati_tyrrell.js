const MOD = {
  t002: ['4ef6de140b2d4e99aa2da5fef5a8ab15', 'Dave Love («Tyler_Dave»)', 'il modello era in scala sbagliata: riportato a circa 3,9 m', 'CC BY 4.0', '1972 Tyrrell 002'],
  t015: ['17fa9b71321647bf99545328bd1e0ddd', 'Dave Love («Tyler_Dave»)', '', 'CC BY 4.0', '1986 Tyrrell 015']
};
const FOTO_CREDITI = [
  ['Ken Tyrrell ai box, GP d\'Europa a Zolder 1973', 'Derek Alexander Gill, Wikimedia Commons'],
  ['Ken Tyrrell con la sei ruote nel paddock di Silverstone', 'Derek Alexander Gill, Wikimedia Commons']
];
const P_ = (titolo, etichetta, kicker, leggio, html, nome, sotto, righe, frase, colore) => ({ titolo, etichetta, kicker, leggio, html, colore, disegna: pannelloStd(nome, sotto, righe, frase, '#0f2350') });
const dl = coppie => '<dl>' + coppie.map(([a, b]) => '<dt>' + a + '</dt><dd>' + b + '</dd>').join('') + '</dl>';
const DFV = 'Ford Cosworth DFV, V8 a 90°, 3 litri';
const COLLEZIONE = [
  // ---------------- SALA 1 · 1969-1977
  { posto: 'MS80', pannello: 'ms80', scheda: P_('Matra MS80 · 1969', 'Prima della Tyrrell: la Matra', 'Posto per la Matra MS80 · campione 1969', ['1969', 'Jackie Stewart', 'costruttore: Matra'],
    dl([['Costruttore', 'Matra (Francia). La faceva correre la squadra di Ken Tyrrell, «Matra International»'], ['Progettisti', 'Gérard Ducarouge, Bernard Boyer'], ['Motore', DFV], ['Piloti', 'Jackie Stewart, Jean-Pierre Beltoise'], ['Vittorie', '5 nel 1969, tutte di Stewart: Spagna, Olanda, Francia, Gran Bretagna, Italia'], ['Titoli', 'piloti 1969 (Stewart) e costruttori 1969 (Matra)']]) +
    '<p class="nota">Nel 1969 Ken Tyrrell non costruiva ancora vetture sue: comprava i telai dalla Matra. Per questo il titolo costruttori del 1969 è della Matra, non della Tyrrell. I serbatoi stavano nei fianchi, all\'altezza del pilota, e davano alla vettura la forma «a bottiglia». Stewart la definì la Formula 1 più facile da guidare che avesse mai portato (Wikipedia).</p>',
    'MS80', 'Matra · campione 1969', ['5 vittorie con Jackie Stewart', 'Squadra: Matra International', 'Motore Ford Cosworth DFV'], 'Il costruttore è la Matra: Tyrrell la faceva correre.', '#2b6cb0') },
  { posto: 'T001', pannello: 't001', scheda: P_('Tyrrell 001 · 1970', 'La prima Tyrrell', 'Posto per la Tyrrell 001', ['1970 – 1971', 'Jackie Stewart', 'pole al debutto'],
    dl([['Progettista', 'Derek Gardner'], ['Motore', DFV], ['Piloti', 'Jackie Stewart; Peter Revson in una gara'], ['Debutto', 'GP del Canada 1970, con la pole di Stewart'], ['Pole', '2: Canada 1970 e Sudafrica 1971']]) +
    '<p class="nota">Gardner la progettò in segreto, a casa sua: Ken Tyrrell la pagò più di 22.000 sterline di tasca propria. Fu completata nella rimessa di legno di Ockham, nel deposito di legname della famiglia (Wikipedia).</p>',
    '001', 'Nata nella rimessa di legno', ['Progetto segreto di Derek Gardner', 'Pole al debutto, Canada 1970', 'Motore Ford Cosworth DFV'], 'La prima vettura costruita da Ken Tyrrell.') },
  { posto: 'T002', glb: 't002', lung: 3.9, scheda: {
    modello: 'Tyrrell 002', anno: 1971, kicker: '1971 · la vittoria di Cevert', motore: DFV,
    piloti: ['François Cevert'], breve: '1 vittoria: GP degli Stati Uniti 1971',
    risultati: ['François Cevert vince il GP degli Stati Uniti 1971 a Watkins Glen: è la sua unica vittoria.', 'Con la 002 corre dal GP del Sudafrica 1971 fino al 1972.', 'Contribuisce al titolo costruttori 1971 della Tyrrell.'],
    nota: 'Progetto di Derek Gardner. La monoscocca è più lunga di quella della 003 perché Cevert era più alto di Stewart. Watkins Glen è anche il circuito dove Cevert morirà due anni dopo (Wikipedia).' } },
  { posto: 'T003', pannello: 't003', scheda: P_('Tyrrell 003 · 1971', 'Campione del mondo 1971', 'Posto per la Tyrrell 003 · campione 1971', ['1971 – 1972', 'Jackie Stewart', 'campione 1971'],
    dl([['Progettista', 'Derek Gardner'], ['Motore', DFV], ['Pilota', 'Jackie Stewart'], ['Debutto', 'GP di Spagna 1971, vinto alla prima gara'], ['Vittorie', '8: nel 1971 Spagna, Monaco, Francia, Gran Bretagna, Germania, Canada; nel 1972 Argentina e Francia'], ['Pole', '6'], ['Titoli', 'piloti 1971 (Stewart) e costruttori 1971: l\'unico titolo costruttori della Tyrrell']]) +
    '<p class="nota">È il telaio più vincente della storia Tyrrell. Oggi è esposta al National Museum of Scotland di Edimburgo (Wikipedia).</p>',
    '003', 'Campione del mondo 1971', ['8 vittorie con Jackie Stewart', 'Unico titolo costruttori Tyrrell', 'Progetto di Derek Gardner'], 'Oggi è al museo nazionale scozzese di Edimburgo.') },
  { posto: 'T006', pannello: 't006', scheda: P_('Tyrrell 006 · 1973', 'Stewart campione 1973', 'Posto per la Tyrrell 006 · campione 1973', ['1972 – 1974', 'Jackie Stewart', 'campione 1973'],
    dl([['Progettista', 'Derek Gardner'], ['Motore', DFV], ['Piloti', 'Jackie Stewart, François Cevert; nel 1974 Jody Scheckter, Patrick Depailler'], ['Debutto', 'GP del Canada 1972'], ['Vittorie', '5 nel 1973, tutte di Stewart: Sudafrica, Belgio, Monaco, Olanda, Germania'], ['Pole', '3'], ['Titoli', 'piloti 1973 (Stewart, il terzo e ultimo); tra i costruttori vince la Lotus']]) +
    '<p class="nota">È la prima Tyrrell costruita in più esemplari. Cevert morì con la 006/3 nelle prove del GP degli Stati Uniti 1973 e Stewart lasciò la Formula 1. La 006/2 è di nuovo di Stewart, che la guida in eventi come Goodwood (Wikipedia).</p>',
    '006', 'Il terzo titolo di Stewart', ['5 vittorie nel 1973', 'Campione piloti 1973', 'Progetto di Derek Gardner'], 'L\'ultima stagione di Jackie Stewart.') },
  { posto: 'T007', pannello: 't007', scheda: P_('Tyrrell 007 · 1974', 'Le vittorie di Scheckter', 'Posto per la Tyrrell 007', ['1974 – 1976', 'Jody Scheckter', '3 vittorie'],
    dl([['Progettista', 'Derek Gardner'], ['Motore', DFV], ['Piloti', 'Jody Scheckter, Patrick Depailler'], ['Debutto', 'GP di Spagna 1974'], ['Vittorie', '3, tutte di Scheckter: Svezia e Gran Bretagna 1974, Sudafrica 1975'], ['Pole', '1']]) +
    '<p class="nota">In Svezia nel 1974 fa doppietta: Scheckter primo, Depailler secondo. Nel 1974, 48 dei 52 punti della Tyrrell arrivano dalla 007 (Wikipedia).</p>',
    '007', 'Jody Scheckter vince', ['3 vittorie nel 1974-75', 'Doppietta in Svezia 1974', 'Motore Ford Cosworth DFV'], 'La nuova Tyrrell dopo l\'addio di Stewart.') },
  // ---------------- SALA 2 · 1976-1998
  { posto: 'P34', pannello: 'p34', scheda: P_('Tyrrell P34 · 1976', 'La sei ruote', 'In evidenza: la Tyrrell P34 a sei ruote', ['1976 – 1977', 'Scheckter, Depailler', 'sei ruote'],
    dl([['Progettista', 'Derek Gardner'], ['Motore', DFV], ['Piloti', 'Jody Scheckter, Patrick Depailler (1976); Ronnie Peterson, Depailler (1977, P34B)'], ['Debutto', 'GP di Spagna 1976'], ['Vittorie', '1: GP di Svezia 1976, Scheckter primo e Depailler secondo'], ['Pole', '1']]) +
    '<p class="nota">Davanti ha quattro ruote piccole, da 10 pollici (254 mm), nascoste dietro l\'alettone per avere meno resistenza all\'aria. Scheckter è l\'unico pilota ad aver vinto una gara con una vettura a sei ruote. Quando fu presentata, a settembre 1975, molti pensarono a uno scherzo pubblicitario. Oggi le regole impongono quattro ruote (Wikipedia).</p>',
    'P34', 'La Formula 1 a sei ruote', ['Doppietta in Svezia 1976', '4 ruote anteriori da 10 pollici', 'Progetto di Derek Gardner'], 'L\'unica sei ruote ad aver vinto un Gran Premio.', '#c8102e') },
  { posto: 'T008', pannello: 't008', scheda: P_('Tyrrell 008 · 1978', 'Depailler vince a Monaco', 'Posto per la Tyrrell 008', ['1978', 'Patrick Depailler', 'Monaco 1978'],
    dl([['Progettista', 'Maurice Philippe'], ['Motore', 'Ford Cosworth DFV, V8, 3 litri'], ['Piloti', 'Patrick Depailler, Didier Pironi'], ['Debutto', 'GP d\'Argentina 1978'], ['Vittorie', '1: GP di Monaco 1978, la prima vittoria di Depailler']]) +
    '<p class="nota">Era nata con i radiatori sotto la vettura e un piccolo ventilatore dietro, poi abbandonato perché la vettura scaldava troppo. David Cox, assistente di Gordon Murray, vide le prove e ne parlò al suo capo: da lì nasce l\'idea della Brabham BT46B (Wikipedia).</p>',
    '008', 'La prima vittoria di Depailler', ['Monaco 1978', 'Progetto di Maurice Philippe', 'Motore Ford Cosworth DFV'], 'Il suo ventilatore ispirò la Brabham BT46B.') },
  { posto: 'T015', glb: 't015', scheda: {
    modello: 'Tyrrell 015', anno: 1986, kicker: '1986 · l\'ultima Tyrrell turbo', motore: 'Renault Gordini EF15, V6 a 90°, 1,5 litri, turbo',
    piloti: ['Martin Brundle', 'Philippe Streiff'], breve: 'Brundle 4° e Streiff 5° in Australia',
    risultati: ['Il miglior risultato arriva in Australia 1986: Brundle quarto, Streiff quinto, tutti e due rimasti senza benzina.', 'Debutto al GP di Monaco 1986.', 'Progetto di Maurice Philippe (direttore tecnico) e Brian Lisles.'],
    nota: 'È l\'ultima Tyrrell con il motore turbo. In Francia nel 1986 la vettura di Streiff prese fuoco davanti ai box e andò distrutta (Wikipedia).' } },
  { posto: 'T019', pannello: 't019', scheda: P_('Tyrrell 019 · 1990', 'Il muso alto', 'Posto per la Tyrrell 019', ['1990', 'Jean Alesi', 'muso rialzato'],
    dl([['Progettisti', 'Harvey Postlethwaite, Jean-Claude Migeot'], ['Motore', 'Ford Cosworth DFR, V8 a 90°, 3,5 litri'], ['Piloti', 'Jean Alesi, Satoru Nakajima'], ['Debutto', 'GP di San Marino 1990'], ['Migliore', 'Alesi secondo a Monaco 1990']]) +
    '<p class="nota">Porta in Formula 1 il muso rialzato con l\'ala anteriore «ad ali di gabbiano»: dopo, lo copiano tutte le squadre (Wikipedia).</p>',
    '019', 'Il muso che tutti copiarono', ['Alesi 2° a Monaco 1990', 'Ala anteriore «a gabbiano»', 'Motore Ford Cosworth DFR'], 'Un\'idea di Postlethwaite e Migeot.') },
  { posto: 'T021', pannello: 't021', scheda: P_('Tyrrell 021 · 1993', 'Il V10 Yamaha', 'Posto per la Tyrrell 021', ['1993', 'Katayama, de Cesaris', 'motore Yamaha'],
    dl([['Progettista', 'Mike Coughlan'], ['Motore', 'Yamaha OX10A, V10 a 72°, 3,5 litri'], ['Piloti', 'Ukyo Katayama, Andrea de Cesaris'], ['Debutto', 'GP di Gran Bretagna 1993']]) +
    '<p class="nota">Nel 1994 la sostituisce la 022 di Harvey Postlethwaite (Wikipedia).</p>',
    '021', 'Arriva il V10 Yamaha', ['Debutto a Silverstone 1993', 'Katayama e de Cesaris', 'Progetto di Mike Coughlan'], '') },
  { posto: 'T022', pannello: 't022', scheda: P_('Tyrrell 022 · 1994', 'L\'ultimo podio', 'Posto per la Tyrrell 022', ['1994', 'Mark Blundell', 'ultimo podio'],
    dl([['Progettisti', 'Harvey Postlethwaite, Mike Gascoyne, Jean-Claude Migeot'], ['Motore', 'Yamaha OX10B, V10, 3,5 litri'], ['Piloti', 'Ukyo Katayama, Mark Blundell'], ['Debutto', 'GP del Brasile 1994'], ['Migliore', 'Blundell terzo al GP di Spagna 1994']]) +
    '<p class="nota">Il terzo posto di Blundell in Spagna è l\'ultimo podio della storia della Tyrrell (Wikipedia, controllato su Jolpica-F1).</p>',
    '022', 'L\'ultimo podio Tyrrell', ['Blundell 3° in Spagna 1994', 'Motore Yamaha V10', 'Progetto di Postlethwaite'], '') }
];
const ORDINE = ['MS80', 'T001', 'T003', 'T002', 'T006', 'T007', 'P34', 'T008', 'T015', 'T019', 'T021', 'T022'];
const INGRESSO = { id: 'ingresso', tipo: 'sala', nome: 'Il museo', cam: [6.4, 1.75, 14.0], guarda: [30, 2.2, 14], kicker: 'Sala 1 · 1969 – 1977', titolo: 'Museo Tyrrell',
  html: '<ul><li>Un deposito di legname inglese, come quello di Ockham dove Ken Tyrrell, commerciante di legname (lo chiamavano «Chopper», il taglialegna), faceva lavorare la sua squadra in una rimessa di legno (Wikipedia).</li><li>Sala 1 (1969-1977): sulle isole la Matra MS80 del 1969, la 003 campione del 1971 e la 006 del terzo titolo di Stewart. Sala 2 (1976-1998), oltre il portone: al centro, in evidenza, la P34 a sei ruote.</li><li>Tyrrell costruttore dal 1970 al 1998: 23 vittorie, 1 titolo costruttori (1971) e 2 titoli piloti (Stewart 1971 e 1973).</li></ul>' };
const CREDITI_FINE = '<p><b>Dati</b>: Wikipedia inglese (voci delle vetture, «Tyrrell Racing» e «Ken Tyrrell»), vittorie controllate su Jolpica-F1. Come sulla Wikipedia inglese, il titolo del 1969 è della Matra: la Tyrrell è costruttore dal GP del Canada 1970.</p><p><b>Sala, luci e visita</b>: Tutto F1, dalla tavola di stile approvata da Luca. Le scritte «Tyrrell» sono grafiche nostre, non il marchio ufficiale. I modelli 3D sono cifrati con la chiave dell\'archivio.</p>';
const NUMERI_TYRRELL = ['23 vittorie', 'Costruttore dal GP del Canada 1970 al 1998: 1 titolo costruttori (1971) e 2 titoli piloti con Jackie Stewart (1971, 1973).', 'L\'ultima vittoria, di Michele Alboreto a Detroit nel 1983, è anche l\'ultima del motore Ford Cosworth DFV (Wikipedia).'];
const PANNELLO_KEN = ['Ken Tyrrell · «Chopper»', ['Dopo la guerra, in cui era nella Royal Air Force, Ken Tyrrell fa il commerciante di legname: per questo lo chiamano «Chopper», il taglialegna.', 'Nel 1959 smette di correre e fa lavorare la sua squadra nella rimessa di legno della ditta di famiglia, la Tyrrell Brothers.', 'Scopre Jackie Stewart nel 1964, dopo una prova (Wikipedia).']];
