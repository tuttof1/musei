
// =================================================================== MUSEO DELLE VINCITRICI SENZA TITOLO v3 (v2 + arredo, materiali veri, HD, vista HD, foto) (tavola_vincitrici_senza_titolo.png)
// 4 piani attorno all'atrio a tutta altezza, ascensore di vetro al centro, un colore per piano.
const PI = Math.PI;
const TD = 'Dave Love («Tyler_Dave»)';
const MOD = {
  ra272: ['cbff45067f8c44e2b71f8ca7e4036d3c', TD, '', 'CC BY 4.0', '1965 Honda RA272'],
  j191vrc: ['09b29f942fda43c7904745203ee77717', TD, '', 'CC BY 4.0', 'vrc_1991_jordan_191_a'],
  ej11: ['c0c761df6f2244aa9f5936cfef02163f', TD, '', 'CC BY 4.0', '2001 Jordan EJ11'],
  ej12: ['bce93554b3dd46ed9e80b79d299d10b6', TD, '', 'CC BY 4.0', '2002 Jordan EJ12'],
  ej15: ['42587147465547eeba3a80d0fd21d459', TD, '', 'CC BY 4.0', '2005 Jordan EJ15'],
  str1: ['4b244d24f9b447598917597a6178eb34', TD, 'riportato alla misura vera', 'CC BY 4.0', '2006 Scuderia Toro Rosso STR1'],
  f106cim: ['a5f24ddc5de741708c91185568544c35', TD, '', 'CC BY 4.0', 'Cim_2006_bmw_sauber'],
  ra106: ['f6b9ce724c054b93af6e8acaede6aadf', TD, '', 'CC BY 4.0', '2008 Honda RA106'],
  str3: ['35f64cdaf8cd48b78ae7e0beb41814af', TD, '', 'CC BY 4.0', '2008 Toro Rosso STR3'],
  f108: ['5bf3feb19ea24856af8deae8789c088e', TD, '', 'CC BY 4.0', '2008 BMW Sauber F1.08'],
  ra108: ['4c33e6f7501041cc99f19c2447732403', TD, '', 'CC BY 4.0', '2008 Honda RA108'],
  str4: ['4f26608bbee54724ac05bd917c7a400f', TD, 'derivato da «gp_2009_rb5» di MattDoesBlender, CC BY-NC-SA 4.0; riportato alla misura vera', 'CC BY 4.0', '2009 Toro Rosso STR4'],
  f109: ['8a9b80a1a2544537b8917049dc1aa7f5', TD, 'riportato alla misura vera', 'CC BY 4.0', '2009 BMW Sauber F1.09'],
  str5: ['fc589ec41ed14ad0819e78d8bb8a8cbd', TD, '', 'CC BY 4.0', '2010 Toro Rosso STR5'],
  str6: ['18c734c84cc1433d8edb68fb41da37dc', TD, '', 'CC BY 4.0', '2011 Toro Rosso STR6'],
  str7: ['1d3b28e636a7488dbaea1e869e58d6a6', TD, '', 'CC BY 4.0', '2012 Toro Rosso STR7'],
  e20: ['5eb582824df349be970af27042d1d4f9', TD, '', 'CC BY 4.0', '2012 Lotus E20'],
  e21: ['3b7c78c908264ccfa5153e9d6e1b77b9', TD, 'riportato alla misura vera', 'CC BY 4.0', '2013 Lotus E21'],
  e23: ['c0b6a41cf50c4743978df5f58834be2c', TD, '', 'CC BY 4.0', '2015 Lotus E23 Hybrid'],
  a521: ['6f24d76750484fb794f82a99582dd864', 'Metazeon', 'riportato alla misura vera', 'CC BY 4.0', 'Alpine A521 Formula One car Alpine F1 Team']
};
const FOTO_CREDITI = [
  ['Nino Farina con l\'Alfa Romeo 158', 'fonte non nota (foto del Volume 2 di «Tutto F1»)'],
  ['La squadra Maserati · Aintree 1957', 'Wikimedia Commons (foto del Volume 2 di «Tutto F1»)'],
  ['Joakim Bonnier, Porsche 804 · Nürburgring 1962', 'Lothar Spurzem, Wikimedia Commons, CC BY-SA 2.0 de'],
  ['La Eagle Mk1 · Goodwood 2018', 'Flickr, Wikimedia Commons, CC BY 2.0'],
  ['Ronnie Peterson, March · Zandvoort 1976', 'Nationaal Archief (Anefo), Wikimedia Commons'],
  ['La Hesketh 308B · Goodwood 2008', 'Brian Snelson, Wikimedia Commons, CC BY 2.0'],
  ['John Watson, Penske PC4 · 1976', 'Motorsport Images'],
  ['Peter Revson, Shadow DN3 · Race of Champions 1974', 'Martin Lee, Wikimedia Commons, CC BY-SA 2.0'],
  ['Jody Scheckter, Wolf · Monaco 1977', 'Jean-Philippe Lelièvre, Wikimedia Commons, CC BY-SA 4.0'],
  ['Didier Pironi, Ligier JS11/15 · Monaco 1980', 'Carlo Marzetti, Wikimedia Commons, CC BY 4.0'],
  ['La Jordan 191 · Goodwood 2014', 'Nic Redhead, Wikimedia Commons, CC BY-SA 2.0'],
  ['La Jordan 198 · GP di Gran Bretagna 1998', 'williamsdb, Wikimedia Commons, CC BY-SA 2.0'],
  ['Rubens Barrichello, Stewart SF01 · 1997', 'Rick Dikeman, Wikimedia Commons, CC BY-SA 3.0'],
  ['Jenson Button, Honda RA106 · Montréal 2006', 'TMWolf, Wikimedia Commons, CC BY-SA 2.0'],
  ['Kubica davanti a Heidfeld · Montréal 2008', 'Mark McArdle, Wikimedia Commons, CC BY-SA 2.0'],
  ['Sebastian Vettel, Toro Rosso STR3 · Spa 2008', 'Mark McArdle, Wikimedia Commons, CC BY-SA 2.0'],
  ['Kimi Räikkönen, Lotus E20 · Monza 2012', 'Francesco Crippa, Wikimedia Commons, CC BY 2.0'],
  ['Daniil Kvyat, AlphaTauri AT01 · Mugello 2020', 'Eustace Bagge, Wikimedia Commons, CC BY-SA 4.0'],
  ['Esteban Ocon, Alpine A521 · Austria 2021', 'Lukas Raich, Wikimedia Commons, CC BY-SA 4.0'],
  ['Sergio Pérez, Racing Point · Ungheria 2019', 'Michał Obrochta, Wikimedia Commons, CC BY-SA 4.0']
];
const F = (file, ar, dida) => ({ file, ar, dida });
const COL = ['#e9b722', '#bc2329', '#245cad', '#33854f'];
// pannello in piedi per le squadre che arriveranno: nome grande, una riga, tre dati
const pann = (titolo, etichetta, leggio, kicker, html, grande, riga, righe, colore) => ({ titolo, etichetta, leggio, kicker, html, colore,
  disegna(g) {
    g.fillStyle = '#1b1b1b'; let fs = 150; g.font = '700 ' + fs + 'px "Barlow Condensed"'; while (g.measureText(grande).width > 860 && fs > 70) { fs -= 6; g.font = '700 ' + fs + 'px "Barlow Condensed"'; }
    g.fillText(grande, 66, 370);
    g.font = '600 70px "Barlow Condensed"'; a_capo(g, riga, 70, 480, 860, 74);
    g.font = '500 48px "Barlow"'; righe.forEach((r, i) => g.fillText(r, 76, 640 + i * 68));
    g.font = 'italic 40px "Source Serif 4"'; g.fillStyle = '#5b5850'; g.fillText('La vettura arriverà più avanti', 76, 1060);
  } });
const COLLEZIONE = [
  // ---------------- PIANO TERRA · anni '50-'70
  { posto: 'P0N1', pannello: 'alfa', scheda: pann('Alfa Romeo 158 e 159 · 1950-1951', 'Alfa Romeo', ['158 e 159', 'Farina 1950', 'Fangio 1951'], 'Posto per l\'Alfa Romeo 158/159',
    '<dl><dt>Motore</dt><dd>8 cilindri in linea con compressore, 1,5 litri</dd><dt>Piloti</dt><dd>Nino Farina, Juan Manuel Fangio, Luigi Fagioli</dd><dt>1950</dt><dd>Vince tutte le gare a cui partecipa; Farina è il primo campione del mondo</dd><dt>1951</dt><dd>Vince 4 gare su 7; Fangio campione del mondo</dd></dl><p class="nota">Il mondiale costruttori nasce solo nel 1958: per questo l\'Alfa Romeo, con due titoli piloti, sta tra le vincitrici senza titolo costruttori.</p><p class="fonte">Wikipedia inglese «Alfa Romeo 158/159 Alfetta».</p>',
    'ALFA ROMEO', 'L\'«Alfetta» dei primi due mondiali', ['Farina campione 1950', 'Fangio campione 1951'], COL[0]) },
  { posto: 'P0N2', pannello: 'maserati', scheda: pann('Maserati 250F · 1954-1958', 'Maserati', ['250F', 'Fangio', 'Moss'], 'Posto per la Maserati 250F',
    '<dl><dt>Motore</dt><dd>6 cilindri in linea, 2,5 litri (nel 1957 anche un V12)</dd><dt>Piloti</dt><dd>Juan Manuel Fangio, Stirling Moss e molti privati</dd><dt>In gara</dt><dd>46 gare del mondiale, 8 vittorie</dd><dt>1957</dt><dd>Al GP di Germania, al Nürburgring, Fangio recupera 48 secondi in 22 giri e passa Mike Hawthorn all\'ultimo giro</dd></dl><p class="nota">Moss vince con la 250F a Monaco e a Monza nel 1956, e la ricorderà come la migliore Formula 1 a motore anteriore che abbia guidato (Wikipedia).</p><p class="fonte">Wikipedia inglese «Maserati 250F».</p>',
    'MASERATI', 'La 250F di Fangio e Moss', ['46 gare, 8 vittorie', 'Nürburgring 1957'], COL[0]) },
  { posto: 'P0N3', pannello: 'porsche', scheda: pann('Porsche 804 · 1962', 'Porsche', ['804', 'Rouen 1962', 'Dan Gurney'], 'Posto per la Porsche 804',
    '<dl><dt>Motore</dt><dd>Porsche 753, 8 cilindri contrapposti raffreddati ad aria, 1,5 litri</dd><dt>Piloti</dt><dd>Dan Gurney, Jo Bonnier</dd><dt>Vittoria</dt><dd>GP di Francia 1962 a Rouen, con Gurney partito sesto</dd><dt>1962</dt><dd>Porsche 5ª tra i costruttori con 18 punti</dd></dl><p class="nota">È l\'unica vittoria della Porsche come costruttore di Formula 1 (Wikipedia).</p><p class="fonte">Wikipedia inglese «Porsche 804».</p>',
    'PORSCHE', 'L\'unica vittoria: Rouen 1962', ['Dan Gurney', 'motore boxer a 8 cilindri'], COL[0]) },
  { posto: 'P0I1', glb: 'ra272', scheda: {
    modello: 'Honda RA272', anno: 1965, kicker: '1965 · la prima vittoria giapponese', motore: 'Honda RA272E, V12, 1,5 litri, montato di traverso',
    piloti: ['Richie Ginther', 'Ronnie Bucknum'], breve: '1 vittoria · Messico 1965', campione: 'VINCE IN MESSICO 1965',
    risultati: ['Richie Ginther vince il GP del Messico 1965 in testa dal primo all\'ultimo dei 65 giri, davanti a Dan Gurney.', 'È la prima vittoria di una vettura, di un motore e di una squadra giapponesi.', 'È anche la prima vittoria in Formula 1 delle gomme Goodyear.'],
    nota: 'Il V12 è montato di traverso, cioè con l\'albero motore di lato anziché per lungo. Sta su un\'isola perché è una vettura vincente.' } },
  { posto: 'P0N4', pannello: 'eagle', scheda: pann('Eagle Mk1 · 1967', 'Eagle', ['Mk1', 'Spa 1967', 'Dan Gurney'], 'Posto per la Eagle Mk1',
    '<dl><dt>Progettista</dt><dd>Len Terry</dd><dt>Motore</dt><dd>Gurney-Weslake, V12, 3 litri</dd><dt>Vittoria</dt><dd>GP del Belgio 1967 a Spa, con Dan Gurney</dd></dl><p class="nota">È ancora l\'unica vittoria in Formula 1 di una vettura costruita negli Stati Uniti, se non si conta la 500 Miglia di Indianapolis. Gurney vince con una vettura sua, come avevano fatto solo Jack Brabham e, più tardi, Bruce McLaren (Wikipedia).</p><p class="fonte">Wikipedia inglese «Eagle Mk1».</p>',
    'EAGLE', 'La vettura americana di Dan Gurney', ['Spa 1967', 'motore V12 Weslake'], COL[0]) },
  { posto: 'P0E1', pannello: 'march', scheda: pann('March · 1970-1976', 'March', ['701, 751, 761', '3 vittorie', 'Stewart, Brambilla, Peterson'], 'Posto per la March',
    '<dl><dt>Fondatori</dt><dd>Max Mosley, Alan Rees, Graham Coaker e Robin Herd: il nome è fatto con le loro iniziali</dd><dt>Vittorie</dt><dd>Jackie Stewart, GP di Spagna 1970 (March 701 della Tyrrell); Vittorio Brambilla, GP d\'Austria 1975 (751), sotto la pioggia, con la gara interrotta e mezzi punti; Ronnie Peterson, GP d\'Italia 1976 a Monza</dd></dl><p class="fonte">Wikipedia inglese «March Engineering».</p>',
    'MARCH', 'Tre vittorie in tre epoche', ['Stewart 1970 · Brambilla 1975', 'Peterson, Monza 1976'], COL[0]) },
  { posto: 'P0E2', pannello: 'hesketh', scheda: pann('Hesketh 308 · 1975', 'Hesketh', ['308', 'Zandvoort 1975', 'James Hunt'], 'Posto per la Hesketh 308',
    '<dl><dt>Progettista</dt><dd>Harvey Postlethwaite</dd><dt>Motore</dt><dd>Ford-Cosworth DFV, V8, 3 litri</dd><dt>Vittoria</dt><dd>GP d\'Olanda 1975 a Zandvoort: la prima vittoria di James Hunt e l\'unica della squadra</dd></dl><p class="nota">La squadra di Lord Hesketh corre senza sponsor; alla fine del 1975 chiude perché lui non può più pagarla da solo (Wikipedia).</p><p class="fonte">Wikipedia inglese «Hesketh 308».</p>',
    'HESKETH', 'La squadra di Lord Hesketh', ['Hunt vince a Zandvoort 1975', 'senza sponsor'], COL[0]) },
  { posto: 'P0S4', pannello: 'penske', scheda: pann('Penske PC4 · 1976', 'Penske', ['PC4', 'Austria 1976', 'John Watson'], 'Posto per la Penske PC4',
    '<dl><dt>Progettista</dt><dd>Geoff Ferris</dd><dt>Motore</dt><dd>Ford-Cosworth DFV, V8, 3 litri</dd><dt>Vittoria</dt><dd>GP d\'Austria 1976: la prima vittoria di John Watson e della Penske, partito secondo</dd></dl><p class="nota">Secondo Wikipedia è l\'ultima vittoria di una squadra con la licenza degli Stati Uniti.</p><p class="fonte">Wikipedia inglese «Penske PC4».</p>',
    'PENSKE', 'La vittoria di Watson', ['Austria 1976', 'squadra americana'], COL[0]) },
  { posto: 'P0S3', pannello: 'shadow', scheda: pann('Shadow DN8 · 1977', 'Shadow', ['DN8', 'Austria 1977', 'Alan Jones'], 'Posto per la Shadow DN8',
    '<dl><dt>Progettisti</dt><dd>Tony Southgate; finita da Dave Wass</dd><dt>Motore</dt><dd>Ford-Cosworth DFV, V8, 3 litri</dd><dt>Vittoria</dt><dd>GP d\'Austria 1977, con Alan Jones partito 14°: passa in testa quando la McLaren di James Hunt ha un guasto al motore</dd></dl><p class="nota">Alan Jones era arrivato in squadra al posto di Tom Pryce, morto al GP del Sudafrica di quell\'anno. È l\'unica vittoria della Shadow (Wikipedia).</p><p class="fonte">Wikipedia inglese «Shadow DN8».</p>',
    'SHADOW', 'L\'unica vittoria: Austria 1977', ['Alan Jones, partito 14°'], COL[0]) },
  { posto: 'P0S2', pannello: 'wolf', scheda: pann('Wolf WR1 · 1977', 'Wolf', ['WR1', 'Scheckter', '3 vittorie 1977'], 'Posto per la Wolf WR1',
    '<dl><dt>Progettista</dt><dd>Harvey Postlethwaite</dd><dt>Motore</dt><dd>Ford-Cosworth DFV, V8, 3 litri</dd><dt>1977</dt><dd>Jody Scheckter vince all\'esordio, in Argentina, poi a Monaco e in Canada; è secondo nel mondiale. Wolf 4ª tra i costruttori con 55 punti</dd></dl><p class="fonte">Wikipedia inglese «Wolf WR1».</p>',
    'WOLF', 'Vince alla prima gara', ['Argentina, Monaco, Canada 1977', 'Scheckter 2° nel mondiale'], COL[0]) },
  // ---------------- PRIMO PIANO · 1977-2005
  { posto: 'P1N1', pannello: 'ligier', scheda: pann('Ligier · 1976-1996', 'Ligier', ['9 vittorie', 'Laffite', 'Panis'], 'Posto per la Ligier',
    '<dl><dt>Fondatore</dt><dd>Guy Ligier, ex pilota ed ex giocatore di rugby</dd><dt>In Formula 1</dt><dd>Dal 1976 al 1996: 332 gare iscritte, 9 vittorie</dd><dt>Prima vittoria</dt><dd>Jacques Laffite, GP di Svezia 1977 (motore Matra V12)</dd><dt>Ultima vittoria</dt><dd>Olivier Panis, GP di Monaco 1996, in una gara finita da sole tre vetture</dd><dt>Miglior risultato</dt><dd>2ª tra i costruttori nel 1980</dd></dl><p class="fonte">Wikipedia inglese «Équipe Ligier».</p>',
    'LIGIER', 'La squadra blu di Guy Ligier', ['9 vittorie', 'da Laffite 1977 a Panis 1996'], COL[1]) },
  { posto: 'P1N2', glb: 'j191vrc', scheda: {
    modello: 'Jordan 191', anno: 1991, kicker: '1991 · l\'esordio di Michael Schumacher', motore: 'Ford-Cosworth HB, V8, 3,5 litri',
    piloti: ['Andrea de Cesaris', 'Bertrand Gachot', 'Michael Schumacher (1 GP)', 'Roberto Moreno', 'Alessandro Zanardi'], breve: '13 punti · 5ª costruttori',
    risultati: ['La prima Jordan: la disegna Gary Anderson. I migliori arrivi sono i quarti posti di de Cesaris in Canada e in Messico.', 'Al GP del Belgio, a Spa, Michael Schumacher debutta in Formula 1 al posto di Gachot: si qualifica settimo, ma la frizione lo tradisce al primo giro.', 'Stagione: 13 punti, 5ª tra i costruttori.'],
    nota: 'Il verde è il colore dello sponsor 7Up. La 191 è stata la vettura dell\'anno 1991 per la rivista inglese Autosport (Wikipedia).' } },
  { posto: 'P1N3', pannello: 'stewart', scheda: pann('Stewart SF3 · 1999', 'Stewart', ['SF3', 'Nürburgring 1999', 'Herbert'], 'Posto per la Stewart SF3',
    '<dl><dt>Motore</dt><dd>Ford-Cosworth CR-1, V10, 3 litri</dd><dt>Piloti</dt><dd>Rubens Barrichello, Johnny Herbert</dd><dt>Vittoria</dt><dd>GP d\'Europa 1999 al Nürburgring: Herbert vince partendo 14°, Barrichello è terzo</dd><dt>1999</dt><dd>1 vittoria, 1 pole, 4 podi, 4ª tra i costruttori</dd></dl><p class="nota">La squadra di Jackie e Paul Stewart corre dal 1997 al 1999; la Ford la compra e dal 2000 diventa Jaguar Racing (Wikipedia).</p><p class="fonte">Wikipedia inglese «Stewart SF3».</p>',
    'STEWART', 'La squadra di Jackie Stewart', ['Herbert vince nel 1999', 'poi diventa Jaguar'], COL[1]) },
  { posto: 'P1N4', glb: 'ej11', metal: 0.12, scheda: {
    modello: 'Jordan EJ11', anno: 2001, kicker: '2001 · il motore Honda ufficiale', motore: 'Honda RA001E, V10, 3 litri',
    piloti: ['Jarno Trulli', 'Heinz-Harald Frentzen (10 GP)', 'Jean Alesi (5 GP)', 'Ricardo Zonta (2 GP)'], breve: '19 punti · 5ª costruttori',
    risultati: ['I migliori arrivi sono i quarti posti di Frentzen in Malesia e di Trulli in Spagna e negli Stati Uniti.', 'Dopo il GP di Gran Bretagna Frentzen lascia la squadra: dal GP d\'Ungheria arriva Jean Alesi.', 'Stagione: 19 punti, 5ª tra i costruttori.'],
    nota: 'La Jordan ha vinto 4 gare in tutto: Damon Hill a Spa nel 1998 (con Ralf Schumacher secondo), Frentzen due volte nel 1999 e Giancarlo Fisichella in Brasile nel 2003. Nel 1999 è 3ª tra i costruttori (Wikipedia).' } },
  { posto: 'P1S4', glb: 'ej12', scheda: {
    modello: 'Jordan EJ12', anno: 2002, kicker: '2002 · in giallo DHL', motore: 'Honda RA002E, V10, 3 litri',
    piloti: ['Giancarlo Fisichella', 'Takuma Sato'], breve: '9 punti · 6ª costruttori',
    risultati: ['Fisichella, tornato dopo quattro anni alla Benetton, arriva tre volte quinto.', 'Takuma Sato debutta in Formula 1 e prende punti a Suzuka, davanti al pubblico di casa.', 'Stagione: 9 punti, 6ª tra i costruttori, davanti alla BAR.'],
    nota: 'La DHL è sponsor insieme alla Benson & Hedges per un solo anno (Wikipedia).' } },
  { posto: 'P1S3', glb: 'ej15', metal: 0.12, scheda: {
    modello: 'Jordan EJ15', anno: 2005, kicker: '2005 · l\'ultima Jordan', motore: 'Toyota RVX-05, V10, 3 litri',
    piloti: ['Tiago Monteiro', 'Narain Karthikeyan'], breve: '1 podio · 12 punti · 9ª costruttori',
    risultati: ['Al GP degli Stati Uniti, corso da sole sei vetture, Monteiro è terzo e Karthikeyan quarto.', 'Stagione: 1 podio, 12 punti, 9ª tra i costruttori.'],
    nota: 'All\'inizio del 2005 la squadra viene venduta al gruppo Midland: dal 2006 si chiama MF1 Racing. L\'ultima gara della Jordan è il GP di Cina 2005 (Wikipedia).' } },
  // ---------------- SECONDO PIANO · 2006-2011
  { posto: 'P2N1', glb: 'str1', lung: 4.6, scheda: {
    modello: 'Toro Rosso STR1', anno: 2006, kicker: '2006 · la prima Toro Rosso', motore: 'Cosworth TJ2005, V10, 3 litri, limitato',
    piloti: ['Vitantonio Liuzzi', 'Scott Speed'], breve: '1 punto · 9ª costruttori',
    risultati: ['L\'unico punto è l\'ottavo posto di Liuzzi al GP degli Stati Uniti.', 'Stagione: 1 punto, 9ª tra i costruttori.'],
    nota: 'La Red Bull compra la Minardi alla fine del 2005 e la chiama Toro Rosso, la traduzione italiana del suo nome. La STR1 è quasi uguale alla Red Bull RB1 dell\'anno prima ed è l\'ultima Formula 1 con il V10 (Wikipedia).' } },
  { posto: 'P2N2', glb: 'f106cim', scheda: {
    modello: 'BMW Sauber F1.06', anno: 2006, kicker: '2006 · nasce la BMW Sauber', motore: 'BMW P86, V8, 2,4 litri',
    piloti: ['Nick Heidfeld', 'Jacques Villeneuve (12 GP)', 'Robert Kubica (6 GP)'], breve: '2 podi · 36 punti · 5ª costruttori',
    risultati: ['Heidfeld è sul podio in Ungheria, Kubica a Monza.', 'Dopo il GP di Germania Robert Kubica prende il posto di Jacques Villeneuve.', 'Stagione: 36 punti, 5ª tra i costruttori.'],
    nota: 'Nel giugno 2005 la BMW compra la Sauber: nel 2006 corre per la prima volta come squadra completa. In Francia vengono vietate le due «antenne» davanti all\'abitacolo (Wikipedia).' } },
  { posto: 'P2I1', glb: 'ra106', scheda: {
    modello: 'Honda RA106', anno: 2006, kicker: '2006 · Button vince in Ungheria', motore: 'Honda RA806E, V8, 2,4 litri', campione: 'VINCE IN UNGHERIA 2006',
    piloti: ['Rubens Barrichello', 'Jenson Button'], breve: '1 vittoria · 3 podi · 4ª costruttori',
    risultati: ['Jenson Button vince il GP d\'Ungheria, la sua prima vittoria in Formula 1, partendo 14° dopo una penalità di dieci posti per il cambio del motore.', 'Stagione: 1 vittoria, 1 pole, 3 podi, 86 punti, 4ª tra i costruttori.'],
    nota: 'Nel 2006 la Honda torna a correre con una squadra tutta sua per la prima volta dal 1968. Le vittorie della Honda come costruttore sono 3: Messico 1965, Monza 1967 e Ungheria 2006 (Wikipedia).' } },
  { posto: 'P2I3', glb: 'str3', scheda: {
    modello: 'Toro Rosso STR3', anno: 2008, kicker: '2008 · Vettel vince a Monza', motore: 'Ferrari 056, V8, 2,4 litri', campione: 'VINCE A MONZA 2008',
    piloti: ['Sebastian Vettel', 'Sébastien Bourdais'], breve: '1 vittoria · 1 pole · 6ª costruttori',
    risultati: ['Al GP d\'Italia, a Monza, Sebastian Vettel fa la pole e vince: la prima volta per lui e per la squadra.', 'Stagione: 39 punti, 6ª tra i costruttori.'],
    nota: 'La squadra di Faenza, nata dalla Minardi, vince prima della Red Bull «madre». Nel 2015 con la Toro Rosso debutta anche Max Verstappen, a 17 anni (Wikipedia).' } },
  { posto: 'P2I2', glb: 'f108', scheda: {
    modello: 'BMW Sauber F1.08', anno: 2008, kicker: '2008 · Kubica vince in Canada', motore: 'BMW P86/8, V8, 2,4 litri', campione: 'VINCE IN CANADA 2008',
    piloti: ['Robert Kubica', 'Nick Heidfeld'], breve: '1 vittoria · 11 podi · 3ª costruttori',
    risultati: ['Al GP del Canada Robert Kubica vince e Nick Heidfeld è secondo: una doppietta.', 'In Bahrein Kubica fa la pole, la prima e unica della squadra, con 27 millesimi su Massa.', 'Stagione: 1 vittoria, 1 pole, 11 podi, 135 punti, 3ª tra i costruttori.'],
    nota: 'È l\'unica vittoria della BMW Sauber, che nel 2007 era arrivata seconda tra i costruttori dopo l\'esclusione della McLaren (Wikipedia).' } },
  { posto: 'P2N3', glb: 'ra108', scheda: {
    modello: 'Honda RA108', anno: 2008, kicker: '2008 · l\'ultima Honda', motore: 'Honda RA808E, V8, 2,4 litri',
    piloti: ['Jenson Button', 'Rubens Barrichello'], breve: '1 podio · 14 punti · 9ª costruttori',
    risultati: ['L\'unico podio è il terzo posto di Barrichello al GP di Gran Bretagna.', 'Stagione: 14 punti, 9ª tra i costruttori.'],
    nota: 'La livrea con la Terra ricorda la campagna «Earth Dreams». Alla fine del 2008 la Honda lascia la Formula 1: la squadra viene venduta a Ross Brawn e nel 2009, come Brawn GP, vince il mondiale (Wikipedia).' } },
  { posto: 'P2N4', glb: 'str4', lung: 4.7, scheda: {
    modello: 'Toro Rosso STR4', anno: 2009, kicker: '2009 · arriva Buemi', motore: 'Ferrari 056, V8, 2,4 litri',
    piloti: ['Sébastien Buemi', 'Sébastien Bourdais (9 GP)', 'Jaime Alguersuari (8 GP)'], breve: '8 punti · 10ª costruttori',
    risultati: ['I migliori arrivi sono i settimi posti di Buemi in Australia e in Brasile.', 'Dal GP d\'Ungheria Jaime Alguersuari prende il posto di Bourdais.', 'Stagione: 8 punti, 10ª tra i costruttori.'],
    nota: 'È una Red Bull RB5 con il motore dell\'anno prima: l\'ultima Toro Rosso costruita dalla Red Bull (Wikipedia).' } },
  { posto: 'P2S4', glb: 'f109', lung: 4.7, metal: 0.12, scheda: {
    modello: 'BMW Sauber F1.09', anno: 2009, kicker: '2009 · l\'ultima BMW', motore: 'BMW P86/9, V8, 2,4 litri, con KERS',
    piloti: ['Robert Kubica', 'Nick Heidfeld'], breve: '2 podi · 36 punti · 6ª costruttori',
    risultati: ['Heidfeld è secondo in Malesia, Kubica secondo in Brasile.', 'Stagione: 36 punti, 6ª tra i costruttori.'],
    nota: 'Durante la stagione la BMW annuncia che il 2009 sarà il suo ultimo anno in Formula 1. Ha il KERS, che recupera l\'energia in frenata e la restituisce come spinta (Wikipedia).' } },
  { posto: 'P2S3', glb: 'str5', scheda: {
    modello: 'Toro Rosso STR5', anno: 2010, kicker: '2010 · fatta a Faenza', motore: 'Ferrari 056, V8, 2,4 litri',
    piloti: ['Sébastien Buemi', 'Jaime Alguersuari'], breve: '13 punti · 9ª costruttori',
    risultati: ['Alguersuari prende i primi punti in Malesia; Buemi è ottavo in Canada.', 'Stagione: 13 punti, 9ª tra i costruttori.'],
    nota: 'È la prima Toro Rosso progettata e costruita dalla squadra, a Faenza: fino al 2009 le vetture erano uguali a quelle della Red Bull (Wikipedia).' } },
  { posto: 'P2S2', glb: 'str6', scheda: {
    modello: 'Toro Rosso STR6', anno: 2011, kicker: '2011', motore: 'Ferrari 056, V8, 2,4 litri',
    piloti: ['Jaime Alguersuari', 'Sébastien Buemi'], breve: '41 punti · 8ª costruttori',
    risultati: ['Alguersuari è settimo in Italia e in Corea; Buemi fa 15 punti.', 'Stagione: 41 punti, 8ª tra i costruttori.'],
    nota: 'Il collaudatore Daniel Ricciardo guida nelle prime prove libere del venerdì (Wikipedia).' } },
  // ---------------- TERZO PIANO · 2012-2024
  { posto: 'P3N1', glb: 'str7', scheda: {
    modello: 'Toro Rosso STR7', anno: 2012, kicker: '2012 · Ricciardo e Vergne', motore: 'Ferrari 056, V8, 2,4 litri, con KERS',
    piloti: ['Daniel Ricciardo', 'Jean-Éric Vergne'], breve: '26 punti · 9ª costruttori',
    risultati: ['Il miglior arrivo è l\'ottavo posto, ottenuto quattro volte da Vergne.', 'Stagione: 26 punti, 9ª tra i costruttori.'] } },
  { posto: 'P3I1', glb: 'e20', scheda: {
    modello: 'Lotus E20', anno: 2012, kicker: '2012 · Räikkönen vince ad Abu Dhabi', motore: 'Renault RS27, V8, 2,4 litri, con KERS', campione: 'VINCE AD ABU DHABI 2012',
    piloti: ['Kimi Räikkönen', 'Romain Grosjean', 'Jérôme d\'Ambrosio (1 GP)'], breve: '1 vittoria · 10 podi · 4ª costruttori',
    risultati: ['Ad Abu Dhabi Räikkönen passa secondo al via e va in testa quando la McLaren di Hamilton si ferma; resiste fino alla fine ad Alonso.', 'Räikkönen, campione del mondo 2007, era tornato in Formula 1 dopo due anni di rally.', 'Stagione: 1 vittoria, 10 podi, 303 punti, 4ª tra i costruttori.'],
    nota: 'La Lotus F1 Team è la squadra di Enstone (prima Benetton e Renault) con il nome Lotus dal 2012 al 2015 (Wikipedia).' } },
  { posto: 'P3I2', glb: 'e21', lung: 5.1, scheda: {
    modello: 'Lotus E21', anno: 2013, kicker: '2013 · Räikkönen vince in Australia', motore: 'Renault RS27, V8, 2,4 litri, con KERS', campione: 'VINCE IN AUSTRALIA 2013',
    piloti: ['Kimi Räikkönen', 'Romain Grosjean', 'Heikki Kovalainen (2 GP)'], breve: '1 vittoria · 14 podi · 4ª costruttori',
    risultati: ['Kimi Räikkönen vince la prima gara della stagione, in Australia.', 'Nelle ultime due gare Heikki Kovalainen prende il posto di Räikkönen.', 'Stagione: 1 vittoria, 14 podi, 315 punti, 4ª tra i costruttori.'],
    nota: 'Le vittorie della Lotus F1 Team sono due, tutte e due di Räikkönen; i podi in quattro anni sono 25 (Wikipedia).' } },
  { posto: 'P3N2', glb: 'e23', scheda: {
    modello: 'Lotus E23 Hybrid', anno: 2015, kicker: '2015 · l\'ultima Lotus', motore: 'Mercedes PU106B Hybrid, V6 turbo, 1,6 litri',
    piloti: ['Romain Grosjean', 'Pastor Maldonado'], breve: '1 podio · 78 punti · 6ª costruttori',
    risultati: ['Grosjean è terzo al GP del Belgio.', 'Stagione: 78 punti, 6ª tra i costruttori.'],
    nota: 'Alla fine del 2015 la Renault ricompra la squadra, che dal 2016 si chiama di nuovo Renault (Wikipedia).' } },
  { posto: 'P3N3', pannello: 'at01', scheda: pann('AlphaTauri AT01 · 2020', 'AlphaTauri', ['AT01', 'Monza 2020', 'Pierre Gasly'], 'Posto per la AlphaTauri AT01',
    '<dl><dt>Motore</dt><dd>Honda RA620H, V6 turbo ibrido, 1,6 litri</dd><dt>Piloti</dt><dd>Pierre Gasly, Daniil Kvyat</dd><dt>Vittoria</dt><dd>GP d\'Italia 2020 a Monza, con Pierre Gasly: l\'unica della squadra con il nome AlphaTauri</dd><dt>2020</dt><dd>1 vittoria, 107 punti, 7ª tra i costruttori</dd></dl><p class="nota">Nel 2020 la Toro Rosso cambia nome in AlphaTauri, il marchio di abbigliamento della Red Bull. Il modello 3D che avevamo era una scansione da foto rovinata, per questo qui c\'è un pannello.</p><p class="fonte">Wikipedia inglese «AlphaTauri AT01».</p>',
    'ALPHATAURI AT01', 'Gasly vince a Monza 2020', ['107 punti', '7ª tra i costruttori'], COL[3]) },
  { posto: 'P3N4', pannello: 'rp20', scheda: pann('Racing Point RP20 · 2020', 'Racing Point', ['RP20', 'Sakhir 2020', 'Sergio Pérez'], 'Posto per la Racing Point RP20',
    '<dl><dt>Motore</dt><dd>Mercedes, V6 turbo ibrido, 1,6 litri (con il nome BWT Mercedes)</dd><dt>Piloti</dt><dd>Sergio Pérez, Lance Stroll; Nico Hülkenberg in tre gare al loro posto</dd><dt>Vittoria</dt><dd>GP di Sakhir 2020, con Sergio Pérez: la prima e unica della squadra</dd><dt>Pole</dt><dd>Lance Stroll, GP di Turchia 2020</dd><dt>2020</dt><dd>4 podi, 195 punti, 4ª tra i costruttori</dd></dl><p class="nota">La chiamavano la «Mercedes rosa» perché assomigliava alla Mercedes W10 del 2019. Per le prese d\'aria dei freni posteriori, copiate dai disegni Mercedes, la FIA le toglie 15 punti e le dà una multa (Wikipedia). Nel 2021 la squadra diventa Aston Martin.</p><p class="fonte">Wikipedia inglese «Racing Point RP20» e «Racing Point F1 Team».</p>',
    'RACING POINT', 'Pérez vince a Sakhir 2020', ['la «Mercedes rosa»', 'dal 2021 Aston Martin'], COL[3]) },
  { posto: 'P3I3', glb: 'a521', lung: 5.6, scheda: {
    modello: 'Alpine A521', anno: 2021, kicker: '2021 · Ocon vince in Ungheria', motore: 'Renault E-Tech 20B, V6 turbo ibrido, 1,6 litri', campione: 'VINCE IN UNGHERIA 2021',
    piloti: ['Fernando Alonso', 'Esteban Ocon'], breve: '1 vittoria · 2 podi · 5ª costruttori',
    risultati: ['Esteban Ocon vince il GP d\'Ungheria, la sua prima vittoria; Alonso è quarto.', 'In Qatar Alonso è terzo: il suo primo podio dal GP d\'Ungheria 2014.', 'Stagione: 1 vittoria, 2 podi, 155 punti, 5ª tra i costruttori.'],
    nota: 'Dal 2021 la squadra della Renault si chiama Alpine, il marchio sportivo della casa francese (Wikipedia).' } },
  { posto: 'P3S4', pannello: 'a524', scheda: pann('Alpine A524 · 2024', 'Alpine', ['A524', 'Brasile 2024', 'doppio podio'], 'Posto per la Alpine A524',
    '<dl><dt>Motore</dt><dd>Renault E-Tech RE24, V6 turbo ibrido, 1,6 litri</dd><dt>Piloti</dt><dd>Pierre Gasly, Esteban Ocon; Jack Doohan ad Abu Dhabi</dd><dt>2024</dt><dd>2 podi, 65 punti, 6ª tra i costruttori</dd><dt>Brasile</dt><dd>Al GP di San Paolo Ocon è secondo e Gasly terzo: il primo doppio podio della squadra</dd></dl><p class="nota">Il modello 3D che avevamo con il nome «A424» è il prototipo dell\'Alpine per la 24 Ore di Le Mans, non la Formula 1: per questo qui c\'è un pannello.</p><p class="fonte">Wikipedia inglese «Alpine A524».</p>',
    'ALPINE A524', 'Doppio podio in Brasile 2024', ['Ocon 2° · Gasly 3°'], COL[3]) }
];
const MUSEO = {
  // v3: arredo e qualità. Numeri degli stendardi verificati su Jolpica-F1 (vittorie per costruttore, prima e ultima)
  qualita: {
    firma: 'VINCITRICI SENZA TITOLO', nomeFoto: 'museo-vincitrici', schermo: 'LE VINCITRICI SENZA TITOLO',
    colori: { fondo: '#1b1b1b', riga: '#d8141c', testo: '#ffffff', tenue: '#f3d27a' },
    stendardi: [
      ['10', 'VITTORIE ALFA ROMEO', ['1950 · 1951', 'la prima', 'Silverstone 1950', 'con Farina'], '#6b520f'],
      ['9', 'VITTORIE MASERATI', ['la prima', 'Monza 1953', '', "l'ultima", 'Nürburgring 1957', 'tutte e due', 'con Fangio'], '#6b520f'],
      ['3', 'VITTORIE WOLF', ['nel 1977', 'tutte con', 'Jody Scheckter'], '#6b520f'],
      ['1975', 'HESKETH', ['Zandvoort 1975', 'James Hunt', "l'unica vittoria", 'della squadra'], '#6b520f'],
      ['9', 'VITTORIE LIGIER', ['la prima', 'Anderstorp 1977', 'con Laffite', '', "l'ultima", 'Monaco 1996', 'con Panis'], '#6e1216'],
      ['4', 'VITTORIE JORDAN', ['la prima', 'Spa 1998', 'con Hill', '', "l'ultima", 'Interlagos 2003', 'con Fisichella'], '#6e1216'],
      ['1999', 'STEWART', ['Nürburgring 1999', 'Johnny Herbert', "l'unica vittoria", 'della squadra'], '#6e1216'],
      ['1991', 'JORDAN 191', ['Spa 1991', 'il debutto di', 'Michael', 'Schumacher'], '#6e1216'],
      ['2006', 'HONDA', ['Budapest 2006', 'Jenson Button', 'la sua prima', 'vittoria'], '#173a6b'],
      ['2008', 'BMW SAUBER', ['Montréal 2008', 'Robert Kubica', 'primo, Heidfeld', 'secondo'], '#173a6b'],
      ['2008', 'TORO ROSSO', ['Monza 2008', 'Sebastian Vettel', 'sotto la pioggia'], '#173a6b'],
      ['3', 'VITTORIE HONDA', ['Messico 1965', 'Monza 1967', 'Budapest 2006'], '#173a6b'],
      ['2', 'VITTORIE LOTUS', ['Abu Dhabi 2012', 'Melbourne 2013', 'tutte e due con', 'Kimi Räikkönen'], '#1d4a2c'],
      ['2020', 'ALPHATAURI', ['Monza 2020', 'Pierre Gasly'], '#1d4a2c'],
      ['2020', 'RACING POINT', ['Sakhir 2020', 'Sergio Pérez'], '#1d4a2c'],
      ['2021', 'ALPINE', ['Budapest 2021', 'Esteban Ocon'], '#1d4a2c']],
    fondale: { titolo: 'VINCITRICI', sotto: 'GRAN PREMI VINTI, MAI IL MONDIALE COSTRUTTORI', righe: ['Le squadre che hanno vinto Gran Premi', 'senza mai vincere il mondiale costruttori'] },
    lavagna: ['P1', 'WIN', 'GP', 'BOX'],
  },
  titolo: 'Le vincitrici senza titolo', accento: 0xd8141c, accentoCss: '#d8141c', accentoTesto: '#b3121a', luceLed: 0xfff1d6,
  livelli: [
    { nome: 'Piano terra · anni \'50-\'70', del: 'del piano terra', tasto: 'PT', sotto: 'Anni \'50 – \'70', display: '0' },
    { nome: 'Primo piano · 1977-2005', del: 'del primo piano', tasto: '1', sotto: '1977 – 2005', display: '1' },
    { nome: 'Secondo piano · 2006-2011', del: 'del secondo piano', tasto: '2', sotto: '2006 – 2011', display: '2' },
    { nome: 'Terzo piano · 2012-2024', del: 'del terzo piano', tasto: '3', sotto: '2012 – 2024', display: '3' }],
  displaySotto: '-1', vicini: 1, primoLivello: 0, testoEsterno: 'Il parco…',
  ordine: ['P0N1', 'P0N2', 'P0N3', 'P0I1', 'P0N4', 'P0E1', 'P0E2', 'P0S4', 'P0S3', 'P0S2', 'P1N1', 'P1N2', 'P1N3', 'P1N4', 'P1S4', 'P1S3', 'P2N1', 'P2N2', 'P2I1', 'P2I3', 'P2I2', 'P2N3', 'P2N4', 'P2S4', 'P2S3', 'P2S2', 'P3N1', 'P3I1', 'P3I2', 'P3N2', 'P3N3', 'P3N4', 'P3I3', 'P3S4'],
  fonteAuto: 'Dati della stagione: Wikipedia inglese (scheda della vettura), controllati sugli arrivi di Jolpica-F1.',
  podcast: null, podcastTesto: '',
  creditiFine: '<p><b>Dati</b>: Wikipedia inglese (schede delle vetture e delle squadre), controllati con gli arrivi di Jolpica-F1.</p><p><b>Edificio, luci e visita</b>: Tutto F1, dalla tavola di stile approvata da Luca. Le squadre sono quelle che hanno vinto almeno un Gran Premio senza mai vincere il mondiale costruttori (come la Wikipedia inglese).</p>',
  ascensore: { x: DATI.cabina.x, z: DATI.cabina.z + 1.55, rot: PI, vetro: true, partenza: -7.4 },
  ingresso: { id: 'ingresso', tipo: 'sala', nome: 'Il museo', cam: [28, 1.75, 36], guarda: [28, 9, 20], kicker: 'Piano terra', titolo: 'Le vincitrici senza titolo',
    html: '<ul><li>Le squadre che hanno vinto almeno un Gran Premio senza mai vincere il mondiale costruttori: dall\'Alfa Romeo del 1950 all\'Alpine.</li><li>Quattro piani attorno all\'atrio, uno per epoca: il giallo per gli anni \'50-\'70, il rosso per il 1977-2005, il blu per il 2006-2011, il verde per il 2012-2024. Si sale con l\'ascensore di vetro al centro.</li><li>Sulle isole rotonde le vetture che hanno vinto una gara. I pannelli tengono il posto alle vetture che arriveranno.</li><li>Davanti a una vettura, trascina il dito per farla girare e usa due dita per avvicinarti.</li></ul>' },
  aree: [], segmenti: [], cerchi: [],
  materiale(k, base, col, lm) {
    const L = 'L' + k;
    if (base === 'pavimento') { if (!T.parquet) T.parquet = trameParquet(); return M({ color: 0xffffff, map: T.parquet, lightMap: lm, lightMapIntensity: LUCE, roughness: 0.42, metalness: 0, envMapIntensity: 0.35 }, L); }
    if (base === 'pedane') return M({ color: 0x3a3a3c, lightMap: lm, lightMapIntensity: LUCE, roughness: 0.5, metalness: 0, envMapIntensity: 0.4 }, L);
    if (base === 'soffitto') return new THREE.MeshBasicMaterial({ color: 0xffffff, lightMap: lm, lightMapIntensity: LUCE * 1.05 });
    return new THREE.MeshBasicMaterial({ color: col || new THREE.Color(0xf7f7f5), lightMap: lm, lightMapIntensity: LUCE * (col ? 1.0 : 1.05) });
  },
  extra(k) { extraVincitrici(k); },
  esterno() { parco(); },
  ascensoreFisso() { pozzoDiVetro(); },
  // volo tra i piani: lungo il lato ovest dell'atrio (x 22,5), lontano dal pozzo di vetro dell'ascensore (28, 22)
  volo(a, b) { const p = [[22.5, 27], [22.5, 17]]; if (Math.hypot(a.x - 22.5, a.z - 17) < Math.hypot(a.x - 22.5, a.z - 27)) p.reverse(); return [new THREE.Vector3(p[0][0], a.y + (b.y - a.y) * 0.3, p[0][1]), new THREE.Vector3(p[1][0], a.y + (b.y - a.y) * 0.7, p[1][1])]; }
};
{
  const D = DATI.dim, [ax0, ax1, az0, az1] = DATI.atrio, top = DATI.livelli[DATI.livelli.length - 1], P = DATI.ponte, C = DATI.cabina;
  MUSEO.aree.push({ x0: 0, x1: D[0], z0: 0, z1: D[1], y: 0 });
  for (let k = 1; k < DATI.livelli.length; k++) {
    const y = DATI.livelli[k];
    MUSEO.aree.push({ x0: 0, x1: D[0], z0: 0, z1: az0, y }, { x0: 0, x1: D[0], z0: az1, z1: D[1], y }, { x0: 0, x1: ax0, z0: az0, z1: az1, y }, { x0: ax1, x1: D[0], z0: az0, z1: az1, y },
      { x0: P.x0, x1: P.x1, z0: P.z0, z1: az1 + 0.01, y });
  }
  MUSEO.segmenti.push([0, 0, D[0], 0, 0, top], [0, 0, 0, D[1], 0, top], [D[0], 0, D[0], D[1], 0, top], [0, D[1], D[0], D[1], 0, top],
    [ax0, az0, ax1, az0, DATI.livelli[1], top], [ax0, az1, P.x0, az1, DATI.livelli[1], top], [P.x1, az1, ax1, az1, DATI.livelli[1], top],
    [ax0, az0, ax0, az1, DATI.livelli[1], top], [ax1, az0, ax1, az1, DATI.livelli[1], top],
    [P.x0, P.z0, P.x0, az1, DATI.livelli[1], top], [P.x1, P.z0, P.x1, az1, DATI.livelli[1], top]);
  const t = DATI.totem;
  MUSEO.segmenti.push([t.x0, t.z0, t.x1, t.z0, 0, 0], [t.x1, t.z0, t.x1, t.z1, 0, 0], [t.x1, t.z1, t.x0, t.z1, 0, 0], [t.x0, t.z1, t.x0, t.z0, 0, 0]);
  for (const [x, z] of [[ax0, az0], [ax1, az0], [ax0, az1], [ax1, az1]]) MUSEO.cerchi.push([x, z, 0.45, 0, top]);
  // il cilindro di vetro dell'ascensore: aperto solo verso sud (la passerella)
  for (let a = 0; a < 2 * PI; a += 0.14) { const dx = Math.cos(a), dz = Math.sin(a); if (dz > 0.8) continue; MUSEO.cerchi.push([C.x + dx * (C.r + 0.15), C.z + dz * (C.r + 0.15), 0.06, 0, top]); }
  // bancone e sedute al piano terra
  MUSEO.cerchi.push([16.5, 24.5, 1.6, 0, 0], [39.0, 31.0, 0.55, 0, 0], [40.6, 32.2, 0.55, 0, 0]);
}

// ------------------------------------------------------------------ pareti di ogni piano: la parete colorata dell'epoca, le foto delle squadre, i parapetti
const EPOCHE = [
  { anni: '\'50 – \'70', titolo: 'PIONIERI E OUTSIDER', testo: 'Alfa Romeo, Maserati, Porsche, Honda, Eagle, March, Hesketh, Penske, Shadow e Wolf: hanno vinto Gran Premi, ma non il mondiale costruttori (che esiste dal 1958).', scuro: true },
  { anni: '1977 – 2005', titolo: 'INNOVAZIONE E CARATTERE', testo: 'La Ligier di Guy Ligier, la Stewart di Jackie Stewart e la Jordan di Eddie Jordan: squadre piccole capaci di battere le grandi.' },
  { anni: '2006 – 2011', titolo: 'NUOVI PROTAGONISTI', testo: 'La Honda di nuovo con una squadra sua, la BMW Sauber e la Toro Rosso: tre vittorie tra il 2006 e il 2008.' },
  { anni: '2012 – 2024', titolo: 'VITTORIE A SORPRESA', testo: 'La Lotus di Räikkönen, l\'AlphaTauri di Gasly a Monza, la Racing Point di Pérez e l\'Alpine di Ocon.' }];
// foto sopra le pedane: posto -> foto
const FOTO_POSTO = {
  P0N1: F('foto_alfa.webp', 1.43, 'Nino Farina, Alfa Romeo 158'), P0N2: F('foto_maserati.webp', 1.5, 'La squadra Maserati · Aintree 1957'), P0N3: F('foto_porsche.webp', 1.5, 'Bonnier, Porsche 804 · Nürburgring 1962'),
  P0N4: F('foto_eagle.webp', 1.5, 'La Eagle Mk1 · Goodwood 2018'), P0E1: F('foto_march.webp', 1.5, 'Peterson, March · Zandvoort 1976'), P0E2: F('foto_hesketh.webp', 1.5, 'La Hesketh 308B · Goodwood 2008'),
  P0S4: F('foto_penske.webp', 1.78, 'Watson, Penske PC4 · 1976'), P0S3: F('foto_shadow.webp', 1.45, 'Revson, Shadow DN3 · 1974'), P0S2: F('foto_wolf.webp', 1.5, 'Scheckter, Wolf · Monaco 1977'),
  P1N1: F('foto_ligier.webp', 1.5, 'Pironi, Ligier · Monaco 1980'), P1N2: F('foto_jordan191.webp', 1.51, 'La Jordan 191 · Goodwood 2014'), P1N3: F('foto_stewart.webp', 1.5, 'Barrichello, Stewart SF01 · 1997'),
  P1N4: F('foto_jordan198.webp', 1.45, 'La Jordan 198 · Silverstone 1998'),
  P2N1: F('foto_tororosso.webp', 1.5, 'Vettel, Toro Rosso STR3 · Spa 2008'), P2N2: F('foto_bmw.webp', 1.5, 'Kubica e Heidfeld · Montréal 2008'), P2N3: F('foto_honda.webp', 1.5, 'Button, Honda RA106 · Montréal 2006'),
  P3N1: F('foto_alphatauri.webp', 1.5, 'Kvyat, AlphaTauri AT01 · Mugello 2020'), P3N2: F('foto_lotus.webp', 1.5, 'Räikkönen, Lotus E20 · Monza 2012'), P3N4: F('foto_racingpoint.webp', 1.5, 'Pérez, Racing Point · Ungheria 2019'),
  P3S4: F('foto_alpine.webp', 1.78, 'Ocon, Alpine A521 · Austria 2021')
};
let mVetro = null, mAcciaio = null;
function materialiVetro() {
  if (mVetro) return;
  mVetro = new THREE.MeshStandardMaterial({ color: 0xd6e4ea, roughness: 0.04, metalness: 0, transparent: true, opacity: 0.08, depthWrite: false, side: THREE.DoubleSide, envMapIntensity: 0.35 });
  mAcciaio = new THREE.MeshStandardMaterial({ color: 0xc4c8cc, roughness: 0.3, metalness: 0.5 });
}
function parapetto(ax, az, bx, bz, y) {
  materialiVetro();
  const L = Math.hypot(bx - ax, bz - az), cx = (ax + bx) / 2, cz = (az + bz) / 2, r = Math.atan2(bx - ax, bz - az) + PI / 2;
  const v = piano(L, 1.05, mVetro, cx, y + 0.55, cz, r); v.renderOrder = 3; v.userData.noRay = true;
  const c = scatola(L, 0.05, 0.08, mAcciaio, cx, y + 1.1, cz); c.rotation.y = r; c.userData.noRay = true;
  const n = Math.max(1, Math.round(L / 1.8));
  for (let i = 0; i <= n; i++) scatola(0.045, 1.1, 0.045, mAcciaio, ax + (bx - ax) * i / n, y + 0.55, az + (bz - az) * i / n).userData.noRay = true;
}
function extraVincitrici(k) {
  const D = DATI.dim, y = Y(k), hp = DATI.hp, pc = DATI.parete_col, ep = EPOCHE[k], [ax0, ax1, az0, az1] = DATI.atrio, P = DATI.ponte;
  const N = { k, o: [0, 0], n: [0, 1] }, S = { k, o: [D[0], D[1]], n: [0, -1] }, E = { k, o: [D[0], 0], n: [-1, 0] };
  // parete colorata: gli anni grandi in alto, sotto il pannello bianco con titolo e testo (come nella tavola)
  const w = pc.x1 - pc.x0;
  suParete(N, w - 0.8, 2.0, pc.x0 + w / 2, hp - 1.45, MT(1600, Math.round(1600 * 2.0 / (w - 0.8)), (g, W, H) => {
    g.fillStyle = ep.scuro ? '#2a2216' : '#ffffff'; g.font = '700 ' + Math.round(H * 0.82) + 'px "Barlow Condensed"'; g.fillText(ep.anni, 6, H * 0.8);
  }, 0.97), 0.012);
  suParete(N, w - 1.6, 3.4, pc.x0 + w / 2, 2.55, new THREE.MeshBasicMaterial({ color: 0xf6f4ef }), 0.01);
  suParete(N, w - 2.0, 3.0, pc.x0 + w / 2, 2.55, MT(1600, Math.round(1600 * 3.0 / (w - 2.0)), (g, W, H) => {
    g.fillStyle = COL[k]; g.fillRect(0, 0, 14, H * 0.3);
    g.fillStyle = INCH; g.font = '700 ' + Math.round(H * 0.13) + 'px "Barlow Condensed"'; g.letterSpacing = '6px'; g.fillText(ep.titolo, 34, H * 0.16); g.letterSpacing = '0px';
    g.font = '500 ' + Math.round(H * 0.075) + 'px "Barlow"'; g.fillStyle = '#2b2a26'; a_capo(g, ep.testo, 34, H * 0.36, W - 60, H * 0.105);
  }, 0.96), 0.014);
  // foto delle squadre sopra le pedane (in bianco e nero, con la didascalia)
  for (const [posto, f] of Object.entries(FOTO_POSTO)) {
    const p = DATI.posti[posto]; if (!p || p.livello !== k) continue;
    let P2, u;
    if (p.verso[1] > 0.5) { P2 = N; u = p.x; } else if (p.verso[1] < -0.5) { P2 = S; u = D[0] - p.x; } else { P2 = E; u = p.z; }
    fotoSuParete(P2, [f], u - 3.0, u + 3.0, 4.35, 3.3);
  }
  // una fascia colorata in alto lungo le pareti bianche (il colore del piano)
  const mF = new THREE.MeshBasicMaterial({ color: new THREE.Color(COL[k]).multiplyScalar(0.92) });
  for (const [P2, L] of [[S, D[0]], [E, D[1]]]) suParete(P2, L - 0.2, 0.16, L / 2, hp - 0.5, mF, 0.008);
  // parapetti di vetro sull'atrio e sulla passerella
  if (k > 0) {
    parapetto(ax0, az0, ax1, az0, y); parapetto(ax0, az1, P.x0, az1, y); parapetto(P.x1, az1, ax1, az1, y); parapetto(ax0, az0, ax0, az1, y); parapetto(ax1, az0, ax1, az1, y);
    parapetto(P.x0, P.z0, P.x0, az1, y); parapetto(P.x1, P.z0, P.x1, az1, y);
  } else pianoTerra();
  finestre(k); binari(k);
}
function finestre(k) {
  materialiVetro();
  const D = DATI.dim, f = DATI.finestre, y = Y(k), mT = new THREE.MeshBasicMaterial({ color: 0x55595d });
  const v = piano(f.z1 - f.z0, 5.4, mVetro, D[0] - 0.03, y + 3.6, (f.z0 + f.z1) / 2, -PI / 2); v.renderOrder = 3; v.userData.noRay = true;
  for (let z = f.z0; z <= f.z1 + 1e-3; z += 4) scatola(0.12, 5.4, 0.08, mT, D[0] - 0.05, y + 3.6, z).userData.noRay = true;
  for (const yy of [y + 0.9, y + 3.6, y + 6.3]) scatola(0.12, 0.08, f.z1 - f.z0, mT, D[0] - 0.05, yy, (f.z0 + f.z1) / 2).userData.noRay = true;
}
function binari(k) {
  const D = DATI.dim, y = Y(k) + DATI.hp, mB = new THREE.MeshBasicMaterial({ color: 0x1a1a1a }), mF = new THREE.MeshBasicMaterial({ color: new THREE.Color(1, 0.97, 0.9).multiplyScalar(1.8) });
  for (const z of [4.5, 10.5, 33.5, 39.5]) {
    scatola(D[0] - 8, 0.05, 0.06, mB, D[0] / 2, y - 0.04, z).userData.noRay = true;
    for (let x = 6; x < D[0] - 5; x += 4.2) { const f = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.08, 0.22, 10), mB); f.position.set(x, y - 0.2, z); f.userData.noRay = true; sala.add(f); const l = new THREE.Mesh(new THREE.CircleGeometry(0.06, 12), mF); l.rotation.x = PI / 2; l.position.set(x, y - 0.312, z); l.userData.noRay = true; sala.add(l); }
  }
}
function pianoTerra() {
  // il totem bianco con la scritta (come nella tavola) e la bandiera a scacchi
  const t = DATI.totem;
  for (const [P2, L] of [[{ k: 0, o: [t.x1 + 0.001, t.z0], n: [1, 0] }, t.z1 - t.z0], [{ k: 0, o: [t.x0 - 0.001, t.z1], n: [-1, 0] }, t.z1 - t.z0]]) {
    suParete(P2, L - 0.8, 5.0, L / 2, 3.1, MT(1024, 1600, (g, W, H) => {
      g.fillStyle = '#1b1b1b'; g.font = '600 ' + Math.round(W * 0.08) + 'px "Barlow Condensed"'; g.letterSpacing = '6px'; g.fillText('PRIVATE', 30, H * 0.12); g.letterSpacing = '0px';
      for (let i = 0; i < 4; i++) for (let j = 0; j < 3; j++) if ((i + j) % 2 === 0) g.fillRect(W * 0.42 + i * 26, H * 0.06 + j * 26, 26, 26);
      g.font = '700 ' + Math.round(W * 0.16) + 'px "Barlow Condensed"'; g.fillText('F1', 30, H * 0.24); g.fillText('HERITAGE', 30, H * 0.34); g.fillText('MUSEUM', 30, H * 0.44);
      g.font = '600 ' + Math.round(W * 0.055) + 'px "Barlow Condensed"'; g.letterSpacing = '3px';
      ['LE SCUDERIE', 'CHE HANNO', 'VINTO', 'GRAN PREMI', 'SENZA MAI', 'VINCERE', 'IL MONDIALE', 'COSTRUTTORI'].forEach((r, i) => g.fillText(r, 32, H * 0.55 + i * H * 0.045));
      g.letterSpacing = '0px'; g.lineWidth = 6; for (let i = 0; i < 5; i++) { g.beginPath(); g.moveTo(W * 0.6 + i * 28, H * 0.97); g.lineTo(W * 0.68 + i * 28, H * 0.9); g.stroke(); }
    }, 0.97), 0.01);
  }
  // bancone curvo dell'accoglienza e due sedute rotonde
  const mB = new THREE.MeshStandardMaterial({ color: 0xe9e6df, roughness: 0.5 }), mP = new THREE.MeshStandardMaterial({ color: 0x9a948a, roughness: 0.6 }), mS = new THREE.MeshStandardMaterial({ color: 0x3f3d3a, roughness: 0.8 });
  const banco = new THREE.Mesh(new THREE.CylinderGeometry(1.6, 1.6, 1.05, 40, 1, true, -0.9, 1.8), mB); banco.position.set(16.5, 0.525, 24.5); banco.material.side = THREE.DoubleSide; sala.add(banco);
  const piano2 = new THREE.Mesh(new THREE.RingGeometry(1.25, 1.68, 40, 1, -0.9 + PI / 2, 1.8), mP); piano2.rotation.x = -PI / 2; piano2.position.set(16.5, 1.06, 24.5); sala.add(piano2);
  for (const [x, z] of [[39.0, 31.0], [40.6, 32.2]]) { const s = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 0.42, 28), mS); s.position.set(x, 0.21, z); sala.add(s); }
  // vaso di fiori gialli sul bancone e una lampada
  const vaso = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.08, 0.3, 14), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.2 })); vaso.position.set(15.7, 1.2, 23.6); sala.add(vaso);
  for (let i = 0; i < 9; i++) { const f = new THREE.Mesh(new THREE.SphereGeometry(0.06, 8, 6), new THREE.MeshBasicMaterial({ color: 0xf1c232 })); f.position.set(15.7 + (Math.random() - 0.5) * 0.3, 1.45 + Math.random() * 0.25, 23.6 + (Math.random() - 0.5) * 0.3); sala.add(f); }
}
// ------------------------------------------------------------------ il pozzo di vetro dell'ascensore, il lucernario sull'atrio
function pozzoDiVetro() {
  materialiVetro();
  const C = DATI.cabina, R = C.r + 0.12, top = DATI.tetto, g = new THREE.Group(); sala.add(g);
  const mV = new THREE.MeshPhysicalMaterial({ color: 0xdfeceb, roughness: 0.05, transparent: true, opacity: 0.12, depthWrite: false, side: THREE.DoubleSide });
  // vetro dal piano terra al tetto; sotto il pavimento il pozzo è scuro (si sale dall'archivio)
  const cil = new THREE.Mesh(new THREE.CylinderGeometry(R, R, top, 48, 1, true), mV); cil.position.set(C.x, top / 2, C.z); cil.renderOrder = 3; cil.userData.noRay = true; g.add(cil);
  const buio = new THREE.Mesh(new THREE.CylinderGeometry(R + 0.02, R + 0.02, 8, 32, 1, true), new THREE.MeshBasicMaterial({ color: 0x101010, side: THREE.DoubleSide })); buio.position.set(C.x, -4.02, C.z); g.add(buio);
  for (const y of [...DATI.livelli.map(v => v + 0.03), ...DATI.livelli.map(v => v + 2.6), top - 0.1]) { const t = new THREE.Mesh(new THREE.TorusGeometry(R, 0.05, 8, 64), mAcciaio); t.rotation.x = PI / 2; t.position.set(C.x, y, C.z); t.userData.noRay = true; g.add(t); }
  for (let a = 0; a < 8; a++) { const t = a * PI / 4 + PI / 8, x = C.x + Math.cos(t) * R, z = C.z + Math.sin(t) * R; const c = new THREE.Mesh(new THREE.BoxGeometry(0.07, top, 0.07), mAcciaio); c.position.set(x, top / 2, z); c.userData.noRay = true; g.add(c); }
  // lucernario: vetro e travi a griglia sopra l'atrio
  const [ax0, ax1, az0, az1] = DATI.atrio;
  const lv = piano(ax1 - ax0, az1 - az0, mVetro, (ax0 + ax1) / 2, top + 0.02, (az0 + az1) / 2, 0, -PI / 2); lv.renderOrder = 3;
  const mT = new THREE.MeshBasicMaterial({ color: 0xe8e8e6 });
  for (let x = ax0; x <= ax1 + 1e-3; x += 1.75) scatola(0.12, 0.3, az1 - az0, mT, x, top + 0.15, (az0 + az1) / 2).userData.noRay = true;
  for (let z = az0; z <= az1 + 1e-3; z += 3.5) scatola(ax1 - ax0, 0.3, 0.12, mT, (ax0 + ax1) / 2, top + 0.15, z).userData.noRay = true;
}
// ------------------------------------------------------------------ fuori: cielo e parco con gli alberi (si vede dalle finestre e dal lucernario)
function parco() {
  const D = DATI.dim;
  const cielo = cnv(1024, 512), gc = cielo.getContext('2d'), gr = gc.createLinearGradient(0, 0, 0, 512);
  gr.addColorStop(0, '#6f9fd8'); gr.addColorStop(0.5, '#b2cdea'); gr.addColorStop(1, '#eef2f2'); gc.fillStyle = gr; gc.fillRect(0, 0, 1024, 512);
  for (let i = 0; i < 140; i++) { const x = Math.random() * 1024, y = 30 + Math.random() * 200, r = 10 + Math.random() * 26, gg = gc.createRadialGradient(x, y, 0, x, y, r); gg.addColorStop(0, 'rgba(255,255,255,0.55)'); gg.addColorStop(1, 'rgba(255,255,255,0)'); gc.fillStyle = gg; gc.beginPath(); gc.ellipse(x, y, r * 2.2, r * 0.6, 0, 0, PI * 2); gc.fill(); }
  const ct = new THREE.CanvasTexture(cielo); ct.colorSpace = THREE.SRGBColorSpace;
  const cupola = new THREE.Mesh(new THREE.SphereGeometry(900, 32, 16), new THREE.MeshBasicMaterial({ map: ct, side: THREE.BackSide, depthWrite: false, fog: false })); cupola.position.set(D[0] / 2, -100, D[1] / 2); esterno.add(cupola);
  const prato = new THREE.Mesh(new THREE.PlaneGeometry(600, 600), new THREE.MeshBasicMaterial({ color: 0x7f9a5c })); prato.rotation.x = -PI / 2; prato.position.set(D[0] / 2, -0.3, D[1] / 2); esterno.add(prato);
  const chioma = new THREE.IcosahedronGeometry(1, 2), verdi = [0x46703a, 0x3b5e30, 0x557a3e, 0x30522b], mT = new THREE.MeshBasicMaterial({ color: 0x5e5244 });
  for (let i = 0; i < 70; i++) {
    const x = D[0] + 8 + Math.random() * 60, z = -20 + Math.random() * (D[1] + 40), h = 10 + Math.random() * 8;
    const t = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.3, h * 0.5, 6), mT); t.position.set(x, h * 0.25, z); esterno.add(t);
    for (let k = 0; k < 3; k++) { const c = new THREE.Mesh(chioma, new THREE.MeshBasicMaterial({ color: verdi[(i + k) % 4] })); c.scale.set(3 + Math.random() * 1.5, 2.6 + Math.random(), 3 + Math.random() * 1.5); c.position.set(x + (Math.random() - 0.5) * 3, h * 0.65 + Math.random() * 2, z + (Math.random() - 0.5) * 3); esterno.add(c); }
  }
  esterno.traverse(o => { o.userData.noRay = true; });
}
