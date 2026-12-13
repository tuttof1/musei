
// =================================================================== MUSEO LOTUS v1: hangar ad arco in tre sale (tavola_lotus.png)
// S0 «Colin Chapman 1958-1971» (verde e giallo) · S1 «John Player Special 1972-1987» (nero e oro) · S2 «1988-1994 e il nome Lotus dopo il 1994»
// con il portone vetrato sulla pista. Dati: Wikipedia inglese (scheda di ogni vettura), controllati con Jolpica-F1.
const PI = Math.PI;
const VERDE = '#0e3b22', GIALLO_L = '#e3b21c', ORO = '#c9a24a', ORO_SCURO = '#8f6f22', NERO_L = '#111111';
const TD = 'Dave Love («Tyler_Dave»)';
const MOD = {
  l49c: ['d08e707e8d4442469f3bfacd5d5d3441', 'dark_igorek', 'origine del modello da verificare; riportato alla misura vera', 'CC BY 4.0', 'Formula 1 || Lotus 49c'],
  l72d: ['3b1fafbc153746aebad4a245f4acdd52', TD, 'riportato alla misura vera', 'CC BY 4.0', '1972 Lotus 72D'],
  l79: ['cd0c94db4b81455aa85817f1886d2ff6', 'lemusyael908', 'il modello è senza colori: lo abbiamo colorato noi di nero, con i cerchi oro', 'CC BY 4.0', 'LOTUS 79 F1'],
  l88: ['fead306fe5cf4f41a7802fdec7c19c4b', TD, 'riportato alla misura vera', 'CC BY 4.0', '1981 Lotus 88'],
  t127: ['2eccbabbadf34f0db567c19d687a0d5e', TD, '', 'CC BY 4.0', '2010 Lotus T127'],
  t128: ['3d158f34ec824115b353824b8500bda1', TD, '', 'CC BY 4.0', '2011 Lotus T128'],
  e20: ['5eb582824df349be970af27042d1d4f9', TD, '', 'CC BY 4.0', '2012 Lotus E20'],
  e21: ['3b7c78c908264ccfa5153e9d6e1b77b9', TD, 'riportato alla misura vera', 'CC BY 4.0', '2013 Lotus E21'],
  e23: ['c0b6a41cf50c4743978df5f58834be2c', TD, '', 'CC BY 4.0', '2015 Lotus E23 Hybrid']
};
const FOTO_CREDITI = [
  ['Colin Chapman con le cuffie ai box', 'fonte non nota (foto del Volume 2 di «Tutto F1»)'],
  ['Colin Chapman con la giacca STP a Indianapolis', 'fonte non nota (foto del Volume 2 di «Tutto F1»)'],
  ['Jim Clark e Colin Chapman · Indianapolis 1965', 'fonte non nota (foto del Volume 2 di «Tutto F1»)'],
  ['Colin Chapman ai box sotto l\'ombrello', 'fonte non nota (foto del Volume 2 di «Tutto F1»)'],
  ['La Lotus 88 del 1981', 'fonte non nota (foto del Volume 2 di «Tutto F1»)'],
  ['La squadra del 1985 con la 97T', 'Classic Team Lotus (foto del Volume 2 di «Tutto F1»)'],
  ['La Lotus 107B · Spa 1993', 'fonte non nota (foto del Volume 2 di «Tutto F1»)'],
  ['Hethel, la sede della Lotus', 'fonte non nota (foto del Volume 2 di «Tutto F1»)'],
  ['Kimi Räikkönen, Lotus E20 · Monza 2012', 'Francesco Crippa, Wikimedia Commons, CC BY 2.0']
];
const F = (file, ar, dida) => ({ file, ar, dida });
// pannello in piedi sui posti senza modello 3D: nome grande, una riga, tre dati (contenuti veri, da Wikipedia)
const pann = (titolo, etichetta, leggio, kicker, html, grande, riga, righe, colore) => ({ titolo, etichetta, leggio, kicker, html, colore,
  disegna(g) {
    g.fillStyle = '#1b1b1b'; let fs = 150; g.font = '700 ' + fs + 'px "Barlow Condensed"'; while (g.measureText(grande).width > 860 && fs > 70) { fs -= 6; g.font = '700 ' + fs + 'px "Barlow Condensed"'; }
    g.fillText(grande, 66, 370);
    g.font = '600 66px "Barlow Condensed"'; const y = a_capo(g, riga, 70, 480, 860, 72);
    g.font = '500 46px "Barlow"'; righe.forEach((r, i) => g.fillText(r, 76, Math.max(640, y + 70) + i * 64));
  } });
const W_ = 'Wikipedia inglese';
const COLLEZIONE = [
  // ================= SALA 1 · COLIN CHAPMAN 1958-1971 (verde e giallo)
  { posto: 'A_N1', glb: null, pannello: 'l12', scheda: pann('Lotus 12 · 1958', 'La prima Lotus di F1', ['Monaco 1958', 'la prima', 'monoposto'], 'Posto per la Lotus 12',
    '<dl><dt>Debutto</dt><dd>GP di Monaco 1958</dd><dt>Progettista</dt><dd>Colin Chapman</dd><dt>In gara</dt><dd>9 Gran Premi (1958-1959), nessuna vittoria</dd><dt>Peso</dt><dd>320 kg</dd></dl><p class="nota">È la prima monoposto costruita da Colin Chapman: nata per la Formula 2, debutta in Formula 1 a Monaco nel 1958.</p><p class="fonte">' + W_ + ' «Lotus 12».</p>',
    '12', 'La prima monoposto di Chapman', ['Debutto: Monaco 1958', '9 Gran Premi, peso 320 kg'], VERDE) },
  { posto: 'A_N2', glb: null, pannello: 'l18', scheda: pann('Lotus 18 · 1960', 'La prima vittoria', ['Monaco 1960', 'Stirling Moss', 'motore dietro'], 'Posto per la Lotus 18',
    '<dl><dt>Debutto</dt><dd>GP d\'Argentina 1960</dd><dt>Progettista</dt><dd>Colin Chapman</dd><dt>In gara</dt><dd>23 Gran Premi, 4 vittorie, 9 podi</dd><dt>Prima vittoria</dt><dd>GP di Monaco 1960, con Stirling Moss (squadra privata di Rob Walker)</dd></dl><p class="nota">È la prima Lotus di Formula 1 con il motore dietro il pilota. Le sue quattro vittorie sono tutte di Stirling Moss con la squadra di Rob Walker.</p><p class="fonte">' + W_ + ' «Lotus 18».</p>',
    '18', 'Monaco 1960: la prima vittoria di una Lotus', ['Stirling Moss, squadra Rob Walker', '23 Gran Premi, 4 vittorie'], VERDE) },
  { posto: 'A_N3', glb: null, pannello: 'l21', scheda: pann('Lotus 21 · 1961', 'La prima vittoria della squadra', ['Watkins Glen', '1961', 'Innes Ireland'], 'Posto per la Lotus 21',
    '<dl><dt>Anno</dt><dd>1961</dd><dt>Progettista</dt><dd>Colin Chapman</dd><dt>Vittoria</dt><dd>GP degli Stati Uniti 1961 a Watkins Glen, con Innes Ireland</dd></dl><p class="nota">Con la 21 arriva la prima vittoria in un Gran Premio del mondiale per la squadra ufficiale, il Team Lotus.</p><p class="fonte">' + W_ + ' «Lotus 21».</p>',
    '21', 'La prima vittoria del Team Lotus', ['Watkins Glen 1961', 'Innes Ireland'], VERDE) },
  { posto: 'A_I1', glb: null, pannello: 'l25', scheda: Object.assign(pann('Lotus 25 · 1962-1965', 'Campione del mondo 1963', ['Jim Clark', 'campione 1963', '14 vittorie'], 'Posto per la Lotus 25',
    '<dl><dt>Debutto</dt><dd>GP d\'Olanda 1962</dd><dt>Progettista</dt><dd>Colin Chapman</dd><dt>In gara</dt><dd>49 Gran Premi, 14 vittorie, 14 pole, 18 podi</dd><dt>Titoli</dt><dd>Mondiale piloti e costruttori 1963 (Jim Clark); i punti della 25 contano anche per il titolo costruttori 1965</dd></dl><p class="nota">È la prima Formula 1 con la scocca portante (monoscocca): la carrozzeria stessa fa da telaio, al posto del traliccio di tubi. Con la 25 Jim Clark vince il mondiale 1963.</p><p class="fonte">' + W_ + ' «Lotus 25».</p>',
    '25', 'La prima monoscocca: Clark campione 1963', ['49 Gran Premi, 14 vittorie, 14 pole', 'Titoli 1963 (e punti per il 1965)'], VERDE), { campione: 'CAMPIONE 1963' }) },
  { posto: 'A_I2', glb: null, pannello: 'l33', scheda: Object.assign(pann('Lotus 33 · 1964-1967', 'Campione del mondo 1965', ['Jim Clark', 'campione 1965', '5 vittorie'], 'Posto per la Lotus 33',
    '<dl><dt>Progettisti</dt><dd>Colin Chapman e Len Terry</dd><dt>In gara</dt><dd>27 Gran Premi, 5 vittorie, 10 pole, 8 podi</dd><dt>Titoli</dt><dd>Mondiale piloti e costruttori 1965 (Jim Clark)</dd></dl><p class="nota">È lo sviluppo della 25. Nel 1965 Jim Clark vince cinque Gran Premi con la 33 e diventa campione per la seconda volta.</p><p class="fonte">' + W_ + ' «Lotus 33».</p>',
    '33', 'Jim Clark campione 1965', ['27 Gran Premi, 5 vittorie, 10 pole', 'Titoli piloti e costruttori 1965'], VERDE), { campione: 'CAMPIONE 1965' }) },
  { posto: 'A_I3', glb: 'l49c', scheda: {
    modello: 'Lotus 49', anno: '1967-1970', kicker: 'Lotus 49 · qui nella versione 49C del 1970', motore: 'Ford Cosworth DFV, V8, 3 litri', campione: 'CAMPIONE 1968 E 1970',
    piloti: ['Jim Clark', 'Graham Hill', 'Jochen Rindt', 'Jackie Oliver'], breve: '12 vittorie · 19 pole · 2 titoli',
    risultati: ['Jim Clark vince al debutto, al GP d\'Olanda 1967.', 'Nel 1968 Graham Hill è campione del mondo con la 49 e la 49B.', 'Con la 49C, nel 1970, Jochen Rindt vince il GP di Monaco.', 'In tutto: 42 Gran Premi, 12 vittorie, 19 pole, 23 podi; titoli piloti e costruttori nel 1968 e nel 1970 (nel 1970 insieme alla 72).'],
    nota: 'Il motore Cosworth DFV fa da parte del telaio: le sospensioni posteriori sono attaccate direttamente al motore. Con la 49B arrivano le ali sostenute da montanti, per spingere la vettura verso terra (Wikipedia).' } },
  { posto: 'A_S1', glb: null, pannello: 'l49a', scheda: pann('Lotus 49 · 1967', 'Il debutto del DFV', ['Zandvoort 1967', 'Jim Clark', 'vince al debutto'], 'Posto per la Lotus 49 del 1967',
    '<dl><dt>Debutto</dt><dd>GP d\'Olanda 1967 a Zandvoort, con vittoria di Jim Clark</dd><dt>Progettisti</dt><dd>Colin Chapman e Maurice Philippe</dd><dt>Motore</dt><dd>Ford Cosworth DFV, V8, 3 litri</dd><dt>1967</dt><dd>Clark vince anche in Gran Bretagna, negli Stati Uniti e in Messico</dd></dl><p class="nota">È la 49 verde e gialla delle origini, prima dei colori Gold Leaf del 1968.</p><p class="fonte">' + W_ + ' «Lotus 49».</p>',
    '49', 'Zandvoort 1967: vince al debutto', ['Jim Clark, motore Cosworth DFV', 'Progetto Chapman e Philippe'], VERDE) },
  { posto: 'A_S2', glb: null, pannello: 'l63', scheda: pann('Lotus 63 · 1969', 'La trazione integrale', ['1969', '4 ruote motrici', 'Mario Andretti'], 'Posto per la Lotus 63',
    '<dl><dt>Anno</dt><dd>1969</dd><dt>Progettisti</dt><dd>Colin Chapman e Maurice Philippe</dd><dt>Trazione</dt><dd>Su tutte e quattro le ruote</dd><dt>Piloti</dt><dd>John Miles, che la sviluppa, e Mario Andretti</dd></dl><p class="nota">Una prova della Lotus con la trazione integrale, per mettere a terra la potenza del motore: non vince nessuna gara e la squadra torna alla 49.</p><p class="fonte">' + W_ + ' «Lotus 63».</p>',
    '63', 'Quattro ruote motrici', ['Stagione 1969', 'Nessuna vittoria: si torna alla 49'], VERDE) },
  { posto: 'A_S3', glb: null, pannello: 'l72c', scheda: pann('Lotus 72C · 1970', 'Rindt campione 1970', ['Jochen Rindt', '4 vittorie', 'di fila'], 'Posto per la Lotus 72C',
    '<dl><dt>Debutto della 72</dt><dd>GP di Spagna 1970</dd><dt>Progettisti</dt><dd>Colin Chapman e Maurice Philippe</dd><dt>1970</dt><dd>Jochen Rindt vince in Olanda, Francia, Gran Bretagna e Germania; Emerson Fittipaldi vince negli Stati Uniti</dd><dt>Titoli</dt><dd>Piloti (Rindt) e costruttori 1970</dd></dl><p class="nota">Rindt muore nelle prove del GP d\'Italia a Monza: è l\'unico campione del mondo proclamato dopo la morte. I radiatori passano dal muso alle fiancate e i freni sono dentro la scocca.</p><p class="fonte">' + W_ + ' «Lotus 72».</p>',
    '72C', 'Jochen Rindt campione 1970', ['4 vittorie di fila nel 1970', 'Fittipaldi vince a Watkins Glen'], VERDE) },
  // ================= SALA 2 · JOHN PLAYER SPECIAL 1972-1987 (nero e oro)
  { posto: 'B_I1', glb: 'l72d', lung: 4.2, scheda: {
    modello: 'Lotus 72D', anno: 1972, kicker: 'Lotus 72 · qui nei colori John Player Special del 1972', motore: 'Ford Cosworth DFV, V8, 3 litri', campione: 'CAMPIONE 1970 · 1972 · 1973',
    piloti: ['Emerson Fittipaldi', 'Dave Walker', 'Ronnie Peterson (1973)', 'Jacky Ickx (1974-75)'], breve: '20 vittorie · 3 titoli costruttori',
    risultati: ['1972: Emerson Fittipaldi vince cinque Gran Premi ed è campione del mondo, a 25 anni, il più giovane fino ad allora.', '1973: con Fittipaldi e Ronnie Peterson la Lotus vince di nuovo il mondiale costruttori.', 'La 72 corre dal 1970 al 1975: 75 Gran Premi, 20 vittorie, 17 pole, 39 podi; titoli costruttori 1970, 1972 e 1973.'],
    nota: 'Rispetto alle vetture di prima ha i radiatori nelle fiancate, i freni dentro la scocca e la forma a cuneo (Wikipedia). Dal 1972 è nera e oro, con i colori della John Player Special.' } },
  { posto: 'B_I2', glb: 'l79', lung: 4.4, scheda: {
    modello: 'Lotus 79', anno: 1978, kicker: '1978 · l\'ultima Lotus campione del mondo', motore: 'Ford Cosworth DFV, V8, 3 litri', campione: 'CAMPIONE 1978',
    piloti: ['Mario Andretti', 'Ronnie Peterson', 'Carlos Reutemann (1979)'], breve: '6 vittorie · 10 pole · campione 1978',
    risultati: ['Mario Andretti è campione del mondo 1978: con la 79 vince in Belgio, Spagna, Francia, Germania e Olanda.', 'Ronnie Peterson vince il GP d\'Austria.', 'In tutto: 26 Gran Premi, 6 vittorie, 10 pole, 15 podi; il titolo costruttori 1978 è l\'ultimo della Lotus.'],
    nota: 'È la prima Formula 1 costruita tutta attorno all\'effetto suolo: le fiancate a forma di ala rovesciata «risucchiano» la vettura verso la pista. La chiamavano «Black Beauty», la bellezza nera.' } },
  { posto: 'B_N1', glb: null, pannello: 'l77', scheda: pann('Lotus 77 · 1976', 'Andretti vince al Fuji', ['Fuji 1976', 'Mario Andretti', '1 vittoria'], 'Posto per la Lotus 77',
    '<dl><dt>Debutto</dt><dd>GP del Brasile 1976</dd><dt>Progettisti</dt><dd>Colin Chapman, Geoff Aldridge e Martin Ogilvie</dd><dt>In gara</dt><dd>16 Gran Premi, 1 vittoria, 1 pole, 5 podi</dd><dt>Vittoria</dt><dd>GP del Giappone 1976 al Fuji, con Mario Andretti</dd></dl><p class="nota">Una vettura «di passaggio» dopo la 72: ne sono state costruite tre, tutte ancora esistenti (Wikipedia, 2018).</p><p class="fonte">' + W_ + ' «Lotus 77».</p>',
    '77', 'Mario Andretti vince al Fuji 1976', ['16 Gran Premi, 1 vittoria, 1 pole', 'Progetto Chapman, Aldridge, Ogilvie'], NERO_L) },
  { posto: 'B_N2', glb: null, pannello: 'l78', scheda: pann('Lotus 78 · 1977-1978', 'La prima «wing car»', ['effetto suolo', 'Andretti', '7 vittorie'], 'Posto per la Lotus 78',
    '<dl><dt>Debutto</dt><dd>GP d\'Argentina 1977</dd><dt>Progettisti</dt><dd>Peter Wright, Colin Chapman, Martin Ogilvie, Tony Rudd</dd><dt>In gara</dt><dd>33 Gran Premi, 7 vittorie, 9 pole, 11 podi</dd></dl><p class="nota">È la prima Formula 1 a effetto suolo: sotto le fiancate l\'aria scorre veloce e la vettura viene «schiacciata» a terra. La 79 dell\'isola qui accanto porta l\'idea fino in fondo.</p><p class="fonte">' + W_ + ' «Lotus 78».</p>',
    '78', 'La prima Formula 1 a effetto suolo', ['33 Gran Premi, 7 vittorie, 9 pole', 'Progetto di Peter Wright e Chapman'], NERO_L) },
  { posto: 'B_N3', glb: 'l88', lung: 4.4, scheda: {
    modello: 'Lotus 88', anno: 1981, kicker: '1981 · la vettura vietata', motore: 'Ford Cosworth DFV, V8, 3 litri',
    piloti: ['Elio de Angelis', 'Nigel Mansell'], breve: 'Mai in gara: non ammessa',
    risultati: ['Si presenta alle prime prove del GP degli Stati Uniti Ovest 1981, a Long Beach, ma non viene mai ammessa in gara.', 'Ha due telai: uno interno per il pilota e uno esterno, con la carrozzeria, che si abbassa con la velocità e spinge verso terra.'],
    nota: 'È la prima Formula 1 con la scocca in fibra di carbonio a presentarsi a un Gran Premio; la McLaren MP4, anche lei in carbonio, arriva due gare dopo in Argentina (Wikipedia).' } },
  { posto: 'B_S1', glb: null, pannello: 'l97t', scheda: pann('Lotus 97T · 1985', 'Le prime vittorie di Senna', ['Estoril 1985', 'Ayrton Senna', 'sotto la pioggia'], 'Posto per la Lotus 97T',
    '<dl><dt>Anno</dt><dd>1985</dd><dt>Progettista</dt><dd>Gérard Ducarouge</dd><dt>Motore</dt><dd>Renault, V6 turbo, 1,5 litri</dd><dt>Piloti</dt><dd>Ayrton Senna, Elio de Angelis</dd><dt>Vittorie</dt><dd>Senna in Portogallo (Estoril, sotto la pioggia) e in Belgio; de Angelis a San Marino</dd></dl><p class="nota">A Estoril Ayrton Senna conquista la sua prima pole e la sua prima vittoria in Formula 1.</p><p class="fonte">' + W_ + ' «Lotus 97T».</p>',
    '97T', 'Estoril 1985: la prima di Senna', ['Senna e de Angelis', 'Motore Renault turbo'], NERO_L) },
  { posto: 'B_S2', glb: null, pannello: 'l98t', scheda: pann('Lotus 98T · 1986', 'Otto pole di Senna', ['Jerez e Detroit', 'Ayrton Senna', '8 pole'], 'Posto per la Lotus 98T',
    '<dl><dt>Debutto</dt><dd>GP del Brasile 1986</dd><dt>Progettisti</dt><dd>Gérard Ducarouge e Martin Ogilvie</dd><dt>Piloti</dt><dd>Ayrton Senna, Johnny Dumfries</dd><dt>In gara</dt><dd>16 Gran Premi, 2 vittorie, 8 pole, 8 podi</dd></dl><p class="nota">Le due vittorie sono di Senna, in Spagna (Jerez) e negli Stati Uniti (Detroit). È l\'ultima Lotus nera e oro della John Player Special.</p><p class="fonte">' + W_ + ' «Lotus 98T».</p>',
    '98T', 'Senna: 2 vittorie e 8 pole', ['16 Gran Premi, 8 podi', 'Ultima Lotus nera e oro'], NERO_L) },
  { posto: 'B_S3', glb: null, pannello: 'l99t', scheda: pann('Lotus 99T · 1987', 'Le sospensioni attive', ['Monaco e Detroit', 'Ayrton Senna', 'motore Honda'], 'Posto per la Lotus 99T',
    '<dl><dt>Debutto</dt><dd>GP del Brasile 1987</dd><dt>Progettista</dt><dd>Gérard Ducarouge</dd><dt>Motore</dt><dd>Honda, V6 turbo, 1,5 litri</dd><dt>Piloti</dt><dd>Ayrton Senna, Satoru Nakajima</dd><dt>In gara</dt><dd>16 Gran Premi, 2 vittorie, 1 pole, 8 podi</dd></dl><p class="nota">Ha le sospensioni attive, comandate da un computer. Le vittorie di Senna a Monaco e a Detroit sono le ultime del Team Lotus. È gialla, con i colori della Camel.</p><p class="fonte">' + W_ + ' «Lotus 99T».</p>',
    '99T', 'Le ultime vittorie del Team Lotus', ['Senna vince a Monaco e Detroit', 'Sospensioni attive, motore Honda'], '#e1b400') },
  // ================= SALA 3 · 1988-1994 E IL NOME LOTUS DOPO IL 1994
  { posto: 'C_N1', glb: null, pannello: 'l100t', scheda: pann('Lotus 100T · 1988', 'Il campione Piquet', ['1988', 'Nelson Piquet', '3 podi'], 'Posto per la Lotus 100T',
    '<dl><dt>Debutto</dt><dd>GP del Brasile 1988</dd><dt>Progettisti</dt><dd>Gérard Ducarouge e Martin Ogilvie</dd><dt>Motore</dt><dd>Honda, V6 turbo, 1,5 litri (lo stesso della McLaren di quell\'anno)</dd><dt>Piloti</dt><dd>Nelson Piquet (campione in carica), Satoru Nakajima</dd><dt>In gara</dt><dd>16 Gran Premi, 3 podi, nessuna vittoria</dd></dl><p class="nota">È lo sviluppo della 99T, ma senza le sospensioni attive.</p><p class="fonte">' + W_ + ' «Lotus 100T».</p>',
    '100T', 'Nelson Piquet e il motore Honda', ['16 Gran Premi, 3 podi', 'Piloti Piquet e Nakajima'], '#e1b400') },
  { posto: 'C_N2', glb: null, pannello: 'l107', scheda: pann('Lotus 107B · 1993', 'L\'ultimo periodo buono', ['1993', 'Johnny Herbert', 'Alessandro Zanardi'], 'Posto per la Lotus 107B',
    '<dl><dt>Debutto della 107</dt><dd>GP di San Marino 1992</dd><dt>Progettisti</dt><dd>Peter Wright, Chris Murphy, Mark Hennings</dd><dt>In gara</dt><dd>Con le versioni 107, 107B e 107C: 34 Gran Premi (1992-1994), nessuna vittoria</dd><dt>Piloti 1993</dt><dd>Johnny Herbert, Alessandro Zanardi, Pedro Lamy</dd></dl><p class="nota">Secondo Wikipedia la 107 porta un ultimo, breve periodo di competitività per il Team Lotus.</p><p class="fonte">' + W_ + ' «Lotus 107».</p>',
    '107B', 'Herbert e Zanardi', ['34 Gran Premi con 107, 107B e 107C', 'Progetto di Peter Wright e Chris Murphy'], '#1f5a3a') },
  { posto: 'C_N3', glb: null, pannello: 'l109', scheda: pann('Lotus 109 · 1994', 'L\'ultima del Team Lotus', ['1994', 'Johnny Herbert', 'l\'ultima'], 'Posto per la Lotus 109',
    '<dl><dt>Debutto</dt><dd>GP di Spagna 1994</dd><dt>Ultima gara</dt><dd>GP d\'Australia 1994</dd><dt>In gara</dt><dd>12 Gran Premi, nessun podio</dd><dt>Motore</dt><dd>Mugen-Honda, V10</dd></dl><p class="nota">È l\'ultima vettura del Team Lotus originale: a fine 1994 la squadra finisce in amministrazione controllata e chiude.</p><p class="fonte">' + W_ + ' «Lotus 109».</p>',
    '109', 'L\'ultima del Team Lotus (1994)', ['12 Gran Premi', 'Poi la squadra chiude'], '#1f5a3a') },
  { posto: 'C_N4', glb: 't127', scheda: {
    modello: 'Lotus T127', anno: 2010, kicker: '2010 · Lotus Racing, una squadra nuova', motore: 'Cosworth CA2010, V8, 2,4 litri',
    piloti: ['Jarno Trulli', 'Heikki Kovalainen'], breve: '19 Gran Premi · nessun punto',
    risultati: ['Presentata a Londra il 12 febbraio 2010; corre tutto il campionato senza punti.', 'Il miglior arrivo è il 12° posto di Kovalainen, in Giappone e in Corea: prima delle squadre nuove.', 'Lotus Racing chiude decima tra i costruttori.'],
    nota: 'Lotus Racing è una squadra nuova, con capitali malesi, che usa il nome Lotus: non è il Team Lotus di Chapman. Dal 2012 la stessa squadra si chiama Caterham (Wikipedia).' } },
  { posto: 'C_S1', glb: 't128', scheda: {
    modello: 'Lotus T128', anno: 2011, kicker: '2011 · si chiama «Team Lotus»', motore: 'Renault RS27, V8, 2,4 litri',
    piloti: ['Jarno Trulli', 'Heikki Kovalainen', 'Karun Chandhok (1 GP)'], breve: 'Nessun punto · 10ª costruttori',
    risultati: ['Nel 2011 la squadra di Lotus Racing corre con il nome «Team Lotus»; sull\'uso del nome c\'è anche una causa in tribunale con il gruppo Lotus.', 'Nessun punto nel campionato: 10ª tra i costruttori.', 'Karun Chandhok corre il GP di Germania al posto di Trulli.'],
    nota: 'Nello stesso anno c\'è anche la «Lotus Renault GP» (la squadra di Enstone): due squadre con il nome Lotus nello stesso campionato.' } },
  { posto: 'C_S2', glb: 'e20', scheda: {
    modello: 'Lotus E20', anno: 2012, kicker: '2012 · Räikkönen vince ad Abu Dhabi', motore: 'Renault RS27, V8, 2,4 litri, con KERS',
    piloti: ['Kimi Räikkönen', 'Romain Grosjean', 'Jérôme d\'Ambrosio (1 GP)'], breve: '1 vittoria · 10 podi · 4ª costruttori',
    risultati: ['Ad Abu Dhabi Räikkönen passa secondo al via e va in testa quando la McLaren di Hamilton si ferma; resiste fino alla fine ad Alonso.', 'Räikkönen, campione del mondo 2007, era tornato in Formula 1 dopo due anni di rally.', 'Stagione: 1 vittoria, 10 podi, 303 punti, 4ª tra i costruttori.'],
    nota: 'La Lotus F1 Team è la squadra di Enstone (prima Benetton e Renault) con il nome Lotus dal 2012 al 2015 (Wikipedia).' } },
  { posto: 'C_S3', glb: 'e21', lung: 5.1, scheda: {
    modello: 'Lotus E21', anno: 2013, kicker: '2013 · Räikkönen vince in Australia', motore: 'Renault RS27, V8, 2,4 litri, con KERS',
    piloti: ['Kimi Räikkönen', 'Romain Grosjean', 'Heikki Kovalainen (2 GP)'], breve: '1 vittoria · 14 podi · 4ª costruttori',
    risultati: ['Kimi Räikkönen vince la prima gara della stagione, in Australia.', 'Nelle ultime due gare Heikki Kovalainen prende il posto di Räikkönen.', 'Stagione: 1 vittoria, 14 podi, 315 punti, 4ª tra i costruttori.'],
    nota: 'Le vittorie della Lotus F1 Team sono due, tutte e due di Räikkönen; i podi in quattro anni sono 25 (Wikipedia).' } },
  { posto: 'C_S4', glb: 'e23', scheda: {
    modello: 'Lotus E23 Hybrid', anno: 2015, kicker: '2015 · l\'ultima Lotus', motore: 'Mercedes PU106B Hybrid, V6 turbo, 1,6 litri',
    piloti: ['Romain Grosjean', 'Pastor Maldonado'], breve: '1 podio · 78 punti · 6ª costruttori',
    risultati: ['Grosjean è terzo al GP del Belgio.', 'Stagione: 78 punti, 6ª tra i costruttori.'],
    nota: 'Alla fine del 2015 la Renault ricompra la squadra, che dal 2016 si chiama di nuovo Renault (Wikipedia).' } }
];
const MUSEO = {
  titolo: 'Museo Lotus', accento: 0xc9a24a, accentoCss: ORO, accentoTesto: ORO_SCURO, luceLed: 0xffe3b0,
  livelli: [
    { nome: 'Sala 1 · Colin Chapman 1958-1971', del: 'della sala 1', tasto: 'MUSEO', sotto: 'Lotus · 3 sale', display: '0' },
    { nome: 'Sala 2 · John Player Special 1972-1987', del: 'della sala 2', tasto: '2', sotto: '', display: '0' },
    { nome: 'Sala 3 · 1988-1994 e 2010-2015', del: 'della sala 3', tasto: '3', sotto: '', display: '0' }],
  fermate: [0],
  displaySotto: '-1', vicini: 1, primoLivello: 0, testoEsterno: 'L\'aeroporto…',
  ordine: ['A_N1', 'A_N2', 'A_N3', 'A_I1', 'A_I2', 'A_I3', 'A_S3', 'A_S2', 'A_S1', 'B_I1', 'B_N1', 'B_N2', 'B_I2', 'B_N3', 'B_S3', 'B_S2', 'B_S1',
    'C_N1', 'C_N2', 'C_N3', 'C_N4', 'C_S4', 'C_S3', 'C_S2', 'C_S1'],
  varchi: [[DATI.sale[0][1], (DATI.varco[0] + DATI.varco[1]) / 2], [DATI.sale[1][1], (DATI.varco[0] + DATI.varco[1]) / 2]],
  fonteAuto: 'Dati: Wikipedia inglese (scheda della vettura), controllati con gli arrivi di Jolpica-F1.',
  podcast: '/lotus/podcast/lotus.m4a', podcastTesto: 'Podcast della Lotus',
  creditiFine: '<p><b>Dati</b>: Wikipedia inglese (schede delle vetture e voce «Team Lotus»), controllati con gli arrivi di Jolpica-F1. Le squadre sono distinte come nella Wikipedia inglese: Team Lotus (1958-1994), Lotus Racing e «Team Lotus» (2010-2011, oggi Caterham), Lotus F1 Team (2012-2015, la squadra di Enstone).</p><p><b>Edificio, luci e visita</b>: Tutto F1, dalla tavola di stile approvata da Luca. Il tondo con la scritta LOTUS è una grafica semplice fatta da noi, non il marchio ufficiale.</p>',
  ascensore: { x: DATI.porta.x, z: DATI.porta.z, rot: -PI / 2, vetro: true, partenza: -7.4 },
  ingresso: { id: 'ingresso', tipo: 'sala', nome: 'Il museo', cam: [9, 1.75, 16.5], guarda: [40, 3.0, 16.5], kicker: 'Sala 1', titolo: 'Museo Lotus',
    html: '<ul><li>Un vecchio hangar d\'aeroporto in tre sale: i verdi e i gialli di Colin Chapman (1958-1971), il nero e oro della John Player Special (1972-1987), poi gli ultimi anni del Team Lotus e le squadre che hanno usato il nome Lotus dal 2010 al 2015.</li><li>Sulle isole rotonde le campioni del mondo: 25, 33, 49, 72 e 79. I titoli costruttori della Lotus sono sette: 1963, 1965, 1968, 1970, 1972, 1973 e 1978.</li><li>Alcuni posti hanno un pannello in piedi con la storia e i numeri della vettura.</li><li>Davanti a una vettura, trascina il dito per farla girare e usa due dita per avvicinarti.</li></ul>' },
  aree: [], segmenti: [], cerchi: [],
  materiale(k, base, col, lm) {
    const L = 'L' + k;
    // i colori delle pareti arrivano dal nome del materiale di Blender (valori lineari scritti in esadecimale)
    const lin = c => c ? new THREE.Color().setRGB(...c.clone().convertLinearToSRGB().toArray()) : null;
    if (base === 'pavimento') { if (!T.resinaScura) T.resinaScura = trameResina(115); const m = M({ color: 0xffffff, map: T.resinaScura, lightMap: lm, lightMapIntensity: LUCE, roughness: 0.16, metalness: 0, envMapIntensity: 1.0 }, L); pavimentoVero(m, 'pav'); return m; }
    if (base === 'pedane') return M({ color: 0x1c1c1d, lightMap: lm, lightMapIntensity: LUCE, roughness: 0.25, metalness: 0, envMapIntensity: 0.7 }, L);
    if (base === 'soffitto') return new THREE.MeshBasicMaterial({ color: new THREE.Color().setRGB(0.30, 0.31, 0.32), lightMap: lm, lightMapIntensity: LUCE });
    const mm = new THREE.MeshBasicMaterial({ color: lin(col) || (k === 0 ? new THREE.Color().setRGB(0.018, 0.105, 0.058) : new THREE.Color().setRGB(0.028, 0.027, 0.026)), lightMap: lm, lightMapIntensity: LUCE });
    muroVero(mm); return mm;
  },
  disegnoArredo(nome) { return disegnoLotus(nome); },
  extra(k) { extraLotus(k); },
  esterno() { aeroporto(); },
  ascensoreFisso() { pozzoLotus(); }
};
{
  const D = DATI.dim, S = DATI.sale, [v0, v1] = DATI.varco, P = DATI.pozzo;
  MUSEO.aree.push({ x0: 0, x1: D[0], z0: 0, z1: D[1], y: 0 });
  MUSEO.segmenti.push([0, 0, D[0], 0, 0, 0], [0, D[1], D[0], D[1], 0, 0], [0, 0, 0, D[1], 0, 0], [D[0], 0, D[0], D[1], 0, 0]);
  for (const x of [S[0][1], S[1][1]]) MUSEO.segmenti.push([x, 0, x, v0, 0, 0], [x, v1, x, D[1], 0, 0]);
  // il pozzo di vetro dell'ascensore
  MUSEO.segmenti.push([P.x0, P.z0, P.x1, P.z0, 0, 0], [P.x0, P.z1, P.x1, P.z1, 0, 0], [P.x1, P.z0, P.x1, P.z1, 0, 0]);
}

// ------------------------------------------------------------------ grafiche delle pareti (fatte da noi: scritte, numeri, foto vere in bianco e nero)
// il tondo giallo e verde con la scritta LOTUS (grafica semplice, non il marchio ufficiale)
function tondoLotus(g, cx, cy, r) {
  g.save();
  g.fillStyle = VERDE; g.beginPath(); g.arc(cx, cy, r, 0, PI * 2); g.fill();
  g.fillStyle = GIALLO_L; g.beginPath(); g.arc(cx, cy, r * 0.86, 0, PI * 2); g.fill();
  g.strokeStyle = VERDE; g.lineWidth = r * 0.035; g.beginPath(); g.arc(cx, cy, r * 0.78, 0, PI * 2); g.stroke();
  g.fillStyle = VERDE; g.font = '700 ' + Math.round(r * 0.42) + 'px "Barlow Condensed"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.letterSpacing = Math.round(r * 0.03) + 'px';
  g.fillText('LOTUS', cx, cy + r * 0.04); g.letterSpacing = '0px';
  g.restore();
}
function alloro(g, cx, cy, h, colore) {
  g.save(); g.strokeStyle = colore; g.fillStyle = colore; g.lineWidth = h * 0.02;
  for (const s of [-1, 1]) {
    g.beginPath(); g.arc(cx, cy, h * 0.5, PI / 2 + s * 0.25, PI / 2 + s * 2.2, s < 0); g.stroke();
    for (let i = 0; i < 9; i++) { const a = PI / 2 + s * (0.45 + i * 0.2), x = cx + Math.cos(a) * h * 0.5, y = cy + Math.sin(a) * h * 0.5; g.beginPath(); g.ellipse(x, y, h * 0.035, h * 0.085, a + s * 0.6, 0, PI * 2); g.fill(); }
  }
  g.restore();
}
// scritta d'epoca: anni grandi e una riga
function scrittaSala(P, u, w, y, h, sopra, anni, sotto, colTesto, colAnni) {
  suParete(P, w, h, u + w / 2, y, MT(1600, Math.round(1600 * h / w), (g, W, H) => {
    g.textBaseline = 'alphabetic';
    g.fillStyle = colTesto; g.font = '600 ' + Math.round(H * 0.18) + 'px "Barlow Condensed"'; g.letterSpacing = Math.round(H * 0.012) + 'px'; g.fillText(sopra, 6, H * 0.22);
    g.fillStyle = colAnni; g.font = '700 ' + Math.round(H * 0.42) + 'px "Barlow Condensed"'; g.letterSpacing = '0px'; g.fillText(anni, 4, H * 0.68);
    if (sotto) { g.fillStyle = colTesto; g.font = '500 ' + Math.round(H * 0.1) + 'px "Barlow"'; a_capo(g, sotto, 8, H * 0.86, W - 16, H * 0.12); }
  }, 0.97), 0.012);
}
// foto con la cornice dorata (nero e oro) o crema (verde)
function fotoCornice(P, f, uc, yc, h, cornice = 0xc9a24a) {
  const ar = f.ar || 1.5, w = h * ar;
  suParete(P, w + 0.16, h + 0.16, uc, yc, new THREE.MeshBasicMaterial({ color: cornice }), 0.01);
  suParete(P, w, h, uc, yc, new THREE.MeshBasicMaterial({ map: fotoTex(f.file), color: new THREE.Color(0.93, 0.93, 0.93) }), 0.014);
  if (f.dida) suParete(P, Math.max(w, 3.2), 0.24, uc, yc - h / 2 - 0.26, MT(1100, Math.round(1100 * 0.24 / Math.max(w, 3.2)), (g, W, H) => {
    g.fillStyle = cornice === 0xc9a24a ? '#d9c08a' : '#f1e6bf'; g.font = '500 ' + Math.round(H * 0.55) + 'px "Barlow"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(f.dida, W / 2, H * 0.52);
  }, 1), 0.014);
}
// disegno di progetto (grafica nostra): la Lotus 25 vista dall'alto e di lato, con le misure vere scritte da Wikipedia
function disegnoProgetto(P, uc, yc, w, h, titolo, righe) {
  suParete(P, w, h, uc, yc, MT(1600, Math.round(1600 * h / w), (g, W, H) => {
    g.fillStyle = '#123a5a'; g.fillRect(0, 0, W, H);
    g.strokeStyle = 'rgba(255,255,255,0.12)'; g.lineWidth = 1; for (let x = 0; x < W; x += 40) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, H); g.stroke(); } for (let y = 0; y < H; y += 40) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); }
    g.strokeStyle = '#e8f1f7'; g.lineWidth = 3; g.lineJoin = 'round';
    // vista di lato: sigaro, ruote, roll-bar
    const y0 = H * 0.42, x0 = W * 0.12, L = W * 0.76;
    g.beginPath(); g.moveTo(x0, y0); g.bezierCurveTo(x0 + L * 0.1, y0 - H * 0.08, x0 + L * 0.35, y0 - H * 0.1, x0 + L * 0.5, y0 - H * 0.13); g.lineTo(x0 + L * 0.62, y0 - H * 0.2); g.lineTo(x0 + L * 0.66, y0 - H * 0.12); g.lineTo(x0 + L * 0.98, y0 - H * 0.1); g.lineTo(x0 + L, y0 + H * 0.02); g.lineTo(x0 + L * 0.05, y0 + H * 0.04); g.closePath(); g.stroke();
    for (const t of [0.18, 0.8]) { g.beginPath(); g.arc(x0 + L * t, y0 + H * 0.02, H * 0.1, 0, PI * 2); g.stroke(); g.beginPath(); g.arc(x0 + L * t, y0 + H * 0.02, H * 0.05, 0, PI * 2); g.stroke(); }
    g.setLineDash([12, 8]); g.beginPath(); g.moveTo(x0 + L * 0.18, y0 + H * 0.17); g.lineTo(x0 + L * 0.8, y0 + H * 0.17); g.stroke(); g.setLineDash([]);
    g.fillStyle = '#e8f1f7'; g.font = '500 ' + Math.round(H * 0.045) + 'px "Barlow"'; g.textAlign = 'center'; g.fillText('passo', x0 + L * 0.49, y0 + H * 0.23);
    g.textAlign = 'left'; g.font = '700 ' + Math.round(H * 0.08) + 'px "Barlow Condensed"'; g.fillText(titolo, W * 0.05, H * 0.12);
    g.font = '500 ' + Math.round(H * 0.05) + 'px "Barlow"'; righe.forEach((r, i) => g.fillText(r, W * 0.05, H * 0.72 + i * H * 0.075));
  }, 0.95), 0.012);
}
// pannello di passaggio sui tramezzi (verso la sala dopo / prima)
function invito(P, uc, yc, w, h, piccolo, grande, sotto, fondo, testo, accento) {
  suParete(P, w, h, uc, yc, MT(1200, Math.round(1200 * h / w), (g, W, H) => {
    g.fillStyle = fondo; g.fillRect(0, 0, W, H);
    g.fillStyle = accento; g.fillRect(0, 0, W, H * 0.035);
    g.fillStyle = accento; g.font = '600 ' + Math.round(H * 0.07) + 'px "Barlow Condensed"'; g.letterSpacing = '6px'; g.fillText(piccolo, W * 0.07, H * 0.2); g.letterSpacing = '0px';
    g.fillStyle = testo; g.font = '700 ' + Math.round(H * 0.15) + 'px "Barlow Condensed"'; a_capo(g, grande, W * 0.07, H * 0.42, W * 0.86, H * 0.16);
    g.font = '500 ' + Math.round(H * 0.06) + 'px "Barlow"'; g.fillStyle = testo; a_capo(g, sotto, W * 0.07, H * 0.8, W * 0.86, H * 0.075);
  }, 0.98), 0.012);
}
function extraLotus(k) {
  const D = DATI.dim[1], S = DATI.sale[k], HW = DATI.hw;
  const N = { k, o: [S[0], 0], n: [0, 1] }, Sd = { k, o: [S[1], D], n: [0, -1] }, Lw = S[1] - S[0];
  capriate(k); lineaOro(k); faretti(k);
  if (k === 0) {
    // ---- PARETE NORD: Colin Chapman e la filosofia Lotus (come nella tavola), foto vere e il disegno di progetto
    fotoCornice(N, F('foto_chapman_cuffie.webp', 1.25, 'Colin Chapman ai box'), 5.0, 3.6, 3.6, 0xe9dfc0);
    suParete(N, 10.5, 2.6, 13.6, 4.4, MT(1600, 396, (g, W, H) => {
      g.fillStyle = '#f2e9cf'; g.font = '700 ' + Math.round(H * 0.3) + 'px "Barlow Condensed"'; g.letterSpacing = '4px'; g.fillText('COLIN CHAPMAN', 8, H * 0.32); g.letterSpacing = '0px';
      g.font = '600 ' + Math.round(H * 0.2) + 'px "Barlow Condensed"'; g.fillText('E LA FILOSOFIA LOTUS', 10, H * 0.58);
      g.font = '500 ' + Math.round(H * 0.11) + 'px "Barlow"'; g.fillStyle = '#d7cfb5'; a_capo(g, 'Ingegnere, fondatore della Lotus (1952) e del Team Lotus: vetture leggere e piene di idee nuove.', 12, H * 0.8, W - 24, H * 0.13);
    }, 1), 0.012);
    fotoCornice(N, F('foto_chapman_stp.webp', 0.75, 'Chapman a Indianapolis, giacca STP'), 21.5, 3.9, 2.6, 0xe9dfc0);
    disegnoProgetto(N, 31.0, 4.0, 7.0, 3.4, 'LOTUS 25 · 1962', ['La prima monoscocca della Formula 1', 'Progetto: Colin Chapman', '49 Gran Premi, 14 vittorie']);
    fotoCornice(N, F('foto_indy1965.webp', 1.09, 'Jim Clark e Colin Chapman · Indianapolis 1965'), 41.5, 4.0, 2.7, 0xe9dfc0);
    // ---- PARETE SUD: Team Lotus, i titoli di Clark e Hill
    scrittaSala(Sd, 2.0, 12.0, 4.3, 3.0, 'TEAM LOTUS', '1958 – 1971', 'Gli anni verdi e gialli: Jim Clark, Graham Hill, Jochen Rindt. Titoli costruttori 1963, 1965, 1968 e 1970.', '#f2e9cf', GIALLO_L);
    suParete(Sd, 7.5, 3.0, 22.0, 4.2, MT(1500, 600, (g, W, H) => {
      g.fillStyle = '#f2e9cf'; g.font = '700 ' + Math.round(H * 0.17) + 'px "Barlow Condensed"'; g.fillText('I CAMPIONI DEL MONDO', 8, H * 0.2);
      g.font = '600 ' + Math.round(H * 0.13) + 'px "Barlow Condensed"'; g.fillStyle = GIALLO_L;
      [['1963', 'Jim Clark · Lotus 25'], ['1965', 'Jim Clark · Lotus 33'], ['1968', 'Graham Hill · Lotus 49'], ['1970', 'Jochen Rindt · Lotus 72']].forEach(([a, t], i) => { g.fillStyle = GIALLO_L; g.fillText(a, 10, H * (0.42 + i * 0.17)); g.fillStyle = '#f2e9cf'; g.fillText(t, W * 0.2, H * (0.42 + i * 0.17)); });
    }, 1), 0.012);
    tondoSuParete(Sd, 36.0, 4.0, 3.2);
    suParete(Sd, 8.0, 1.0, 45.0, 4.0, MT(1400, 175, (g, W, H) => { g.fillStyle = '#f2e9cf'; g.font = '600 ' + Math.round(H * 0.5) + 'px "Barlow Condensed"'; g.letterSpacing = '6px'; g.fillText('HETHEL · NORFOLK', 8, H * 0.65); }, 1), 0.012);
    fotoCornice(Sd, F('foto_hethel.webp', 1.78, 'Hethel, la sede della Lotus'), 45.0, 2.0 + 0.0, 1.6, 0xe9dfc0);
    // ---- PARETE OVEST (ingresso): il tondo grande e il nome del museo, come nella tavola
    const O = { k, o: [0, D], n: [1, 0] };
    tondoSuParete(O, 7.0, 3.6, 3.8);
    suParete(O, 7.5, 3.2, 24.8, 3.6, MT(1500, 640, (g, W, H) => {
      g.fillStyle = GIALLO_L; g.font = '700 ' + Math.round(H * 0.2) + 'px "Barlow Condensed"'; g.letterSpacing = '8px'; g.fillText('LOTUS', 8, H * 0.24); g.fillText('FORMULA 1', 8, H * 0.46); g.letterSpacing = '0px';
      g.fillStyle = '#f2e9cf'; g.font = '600 ' + Math.round(H * 0.12) + 'px "Barlow Condensed"'; g.fillText('1958 – 1994', 10, H * 0.7); g.fillText('2010 – 2015', 10, H * 0.88);
    }, 1), 0.012);
    // ---- TRAMEZZO verso la sala 2
    const T = { k, o: [S[1], 0], n: [-1, 0] };
    invito(T, 5.2, 3.5, 7.0, 4.2, 'SALA 2 →', 'John Player Special', 'Nero e oro, 1972-1987: Fittipaldi, Andretti, Senna. Le campioni 72 e 79.', '#101010', '#f3ead0', ORO);
    invito(T, 27.8, 3.5, 7.0, 4.2, 'SALA 2 →', 'L\'effetto suolo', 'La 78 e la 79 di Peter Wright e Chapman: la vettura «schiacciata» a terra dall\'aria.', '#101010', '#f3ead0', ORO);
  } else if (k === 1) {
    // ---- PARETE NORD: John Player Special (come nella parete est della tavola)
    scrittaSala(N, 2.0, 12.0, 4.3, 3.0, 'TEAM LOTUS', '1972 – 1987', 'I colori neri e oro della John Player Special: Fittipaldi, Peterson, Andretti, de Angelis, Senna.', '#efe3c2', ORO);
    suParete(N, 6.5, 2.4, 20.0, 4.4, MT(1400, 517, (g, W, H) => {
      g.fillStyle = ORO; g.font = 'italic 600 ' + Math.round(H * 0.34) + 'px "Source Serif 4"'; g.fillText('John Player Special', 6, H * 0.55);
      g.font = '500 ' + Math.round(H * 0.11) + 'px "Barlow"'; g.fillStyle = '#d9c99a'; g.fillText('lo sponsor e i colori della Lotus dal 1972', 10, H * 0.82);
    }, 1), 0.012);
    fotoCornice(N, F('foto_chapman_ombrello.webp', 1.0, 'Colin Chapman ai box, accanto alla Lotus numero 5'), 33.0, 4.0, 2.9);
    fotoCornice(N, F('foto_lotus88.webp', 1.5, 'La Lotus 88 del 1981, con due telai'), 45.5, 4.0, 2.6);
    // ---- PARETE SUD: Campioni del mondo (alloro) e la squadra del 1985
    suParete(Sd, 7.0, 4.0, 6.0, 3.6, MT(1200, 686, (g, W, H) => {
      alloro(g, W / 2, H * 0.5, H * 0.92, ORO);
      g.fillStyle = ORO; g.textAlign = 'center'; g.font = '700 ' + Math.round(H * 0.1) + 'px "Barlow Condensed"'; g.letterSpacing = '5px'; g.fillText('CAMPIONI', W / 2, H * 0.3); g.fillText('DEL MONDO', W / 2, H * 0.41); g.letterSpacing = '0px';
      g.font = '600 ' + Math.round(H * 0.09) + 'px "Barlow Condensed"'; g.fillText('1963 · 1965 · 1968', W / 2, H * 0.58); g.fillText('1970 · 1972 · 1973', W / 2, H * 0.69); g.fillText('1978', W / 2, H * 0.8);
    }, 1), 0.012);
    fotoCornice(Sd, F('foto_squadra1985.webp', 1.91, 'La squadra del 1985 con la 97T'), 20.0, 4.0, 2.7);
    suParete(Sd, 11.0, 2.4, 36.0, 4.3, MT(1600, 349, (g, W, H) => {
      g.fillStyle = '#efe3c2'; g.font = '700 ' + Math.round(H * 0.32) + 'px "Barlow Condensed"'; g.fillText('79 VITTORIE · 7 TITOLI', 6, H * 0.38);
      g.font = '500 ' + Math.round(H * 0.14) + 'px "Barlow"'; g.fillStyle = '#d9c99a'; a_capo(g, 'Dal 1958 al 1994 le Lotus vincono 79 Gran Premi del mondiale (anche con squadre private, come quella di Rob Walker), sette mondiali costruttori e sei mondiali piloti (Clark due volte, Hill, Rindt, Fittipaldi, Andretti).', 8, H * 0.62, W - 16, H * 0.17);
    }, 1), 0.012);
    // ---- TRAMEZZI
    const T0 = { k, o: [S[0], D], n: [1, 0] }, T1 = { k, o: [S[1], 0], n: [-1, 0] };
    invito(T0, 5.2, 3.5, 7.0, 4.2, '← SALA 1', 'Colin Chapman', 'Verde e giallo, 1958-1971: Clark, Hill, Rindt e le campioni 25, 33, 49.', VERDE, '#f2e9cf', GIALLO_L);
    invito(T0, 27.8, 3.5, 7.0, 4.2, '← SALA 1', 'Le prime idee', 'Il motore dietro, la monoscocca, il motore che fa da telaio.', VERDE, '#f2e9cf', GIALLO_L);
    invito(T1, 5.2, 3.5, 7.0, 4.2, 'SALA 3 →', '1988-1994 e 2010-2015', 'Gli ultimi anni del Team Lotus e le squadre che hanno usato il nome Lotus.', '#101010', '#f3ead0', ORO);
    invito(T1, 27.8, 3.5, 7.0, 4.2, 'SALA 3 →', 'Il portone sulla pista', 'In fondo, la grande vetrata dell\'hangar.', '#101010', '#f3ead0', ORO);
  } else {
    // ---- PARETE NORD: gli ultimi anni del Team Lotus
    scrittaSala(N, 2.0, 11.0, 4.3, 3.0, 'TEAM LOTUS', '1988 – 1994', 'Piquet, Herbert, Zanardi: gli ultimi anni della squadra di Chapman, che chiude a fine 1994.', '#efe3c2', ORO);
    fotoCornice(N, F('foto_107b.webp', 1.5, 'La Lotus 107B · Spa 1993'), 19.5, 4.0, 2.7);
    // ---- PARETE SUD: il nome Lotus dopo il 1994 (le squadre distinte come nella Wikipedia inglese)
    suParete(Sd, 13.0, 3.3, 8.0, 4.3, MT(1600, 406, (g, W, H) => {
      g.fillStyle = ORO; g.font = '700 ' + Math.round(H * 0.24) + 'px "Barlow Condensed"'; g.letterSpacing = '4px'; g.fillText('IL NOME LOTUS · 2010 – 2015', 6, H * 0.26); g.letterSpacing = '0px';
      g.fillStyle = '#efe3c2'; g.font = '500 ' + Math.round(H * 0.105) + 'px "Barlow"';
      let y = a_capo(g, '2010-2011: Lotus Racing, poi «Team Lotus» — una squadra nuova, con capitali malesi (dal 2012 si chiama Caterham).', 8, H * 0.5, W - 16, H * 0.13);
      a_capo(g, '2012-2015: Lotus F1 Team — la squadra di Enstone, prima Benetton e Renault.', 8, y + H * 0.02, W - 16, H * 0.13);
    }, 1), 0.012);
    fotoCornice(Sd, F('foto_e20.webp', 1.5, 'Kimi Räikkönen, Lotus E20 · Monza 2012'), 24.0, 4.0, 2.7);
    const T0 = { k, o: [S[0], D], n: [1, 0] };
    invito(T0, 5.2, 3.5, 7.0, 4.2, '← SALA 2', 'John Player Special', 'Le campioni 72 e 79, Senna e la 88 vietata.', '#101010', '#f3ead0', ORO);
    invito(T0, 27.8, 3.5, 7.0, 4.2, '← SALA 2', 'Nero e oro', '1972-1987', '#101010', '#f3ead0', ORO);
    portone();
  }
}
function tondoSuParete(P, uc, yc, d) {
  suParete(P, d, d, uc, yc, MT(1024, 1024, (g, W, H) => tondoLotus(g, W / 2, H / 2, W * 0.48), 1), 0.012);
}
// ------------------------------------------------------------------ capriate d'acciaio sotto la volta (un traliccio ad arco ogni 6,5 m)
let mAcciaio = null, mVetro = null;
function materialiVetro() {
  if (mVetro) return;
  mVetro = new THREE.MeshStandardMaterial({ color: 0xd6e4ea, roughness: 0.04, metalness: 0, transparent: true, opacity: 0.08, depthWrite: false, side: THREE.DoubleSide, envMapIntensity: 0.35 });
  mAcciaio = new THREE.MeshStandardMaterial({ color: 0xb9bdc2, roughness: 0.32, metalness: 0.5 });
}
const yVolta = z => { const D = DATI.dim[1], F = DATI.freccia, R = (D * D / 4 + F * F) / (2 * F), YC = DATI.top - R; return z <= 0 || z >= D ? DATI.hw : YC + Math.sqrt(Math.max(0, R * R - (z - D / 2) ** 2)); };
function capriate(k) {
  const S = DATI.sale[k], D = DATI.dim[1], n = Math.floor((S[1] - S[0]) / 6.5), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
  const pezzi = [];
  const asta = (a, b, sp) => pezzi.push([a, b, sp]);
  for (let j = 1; j <= n; j++) {
    const x = S[0] + (S[1] - S[0]) * j / (n + 1), NS = 26;
    let pE = null, pI = null;
    for (let i = 0; i <= NS; i++) {
      const z = D * i / NS, yE = yVolta(z) - 0.12, yI = yE - 0.55 - (i === 0 || i === NS ? 0 : 0);
      const e = new THREE.Vector3(x, yE, z), ii = new THREE.Vector3(x, Math.max(yI, 0.1), z);
      if (pE) { asta(pE, e, 0.11); asta(pI, ii, 0.09); asta(i % 2 ? pE : pI, i % 2 ? ii : e, 0.05); }
      pE = e; pI = ii;
    }
        // le capriate partono dalla cima delle pareti (così i pilastri non coprono pannelli e foto)
  }
  const mT = new THREE.MeshStandardMaterial({ color: 0x5b6066, roughness: 0.5, metalness: 0.45 });
  const im = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), mT, pezzi.length);
  pezzi.forEach(([a, b, sp], i) => {
    const d = b.clone().sub(a), L = d.length(); q.setFromUnitVectors(up, d.normalize()); sc.set(sp, L, sp);
    m4.compose(a.clone().add(b).multiplyScalar(0.5), q, sc); im.setMatrixAt(i, m4);
  });
  im.userData.noRay = true; sala.add(im);
}
// la linea dorata del percorso sul pavimento (come nella tavola): un anello attorno alle isole
function lineaOro(k) {
  const S = DATI.sale[k], D = DATI.dim[1];
  const x0 = S[0] + (k === 0 ? 7.5 : 4.5), x1 = S[1] - 4.5, z0 = 9.4, z1 = D - 9.4, r = 4.5;
  const forma = new THREE.Shape(); forma.moveTo(x0 + r, z0); forma.lineTo(x1 - r, z0); forma.absarc(x1 - r, z0 + r, r, -PI / 2, 0); forma.lineTo(x1, z1 - r); forma.absarc(x1 - r, z1 - r, r, 0, PI / 2); forma.lineTo(x0 + r, z1); forma.absarc(x0 + r, z1 - r, r, PI / 2, PI); forma.lineTo(x0, z0 + r); forma.absarc(x0 + r, z0 + r, r, PI, PI * 1.5);
  const pts = forma.getSpacedPoints(400);
  const mO = new THREE.MeshBasicMaterial({ color: new THREE.Color(0xd8b25c).multiplyScalar(0.9) });
  const geo = new THREE.BufferGeometry(), pos = [], w = 0.05;
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i], b = pts[i + 1], dx = b.x - a.x, dz = b.y - a.y, L = Math.hypot(dx, dz) || 1, nx = -dz / L * w, nz = dx / L * w;
    pos.push(a.x + nx, 0.007, a.y + nz, b.x + nx, 0.007, b.y + nz, b.x - nx, 0.007, b.y - nz, a.x + nx, 0.007, a.y + nz, b.x - nx, 0.007, b.y - nz, a.x - nx, 0.007, a.y - nz);
  }
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  const m = new THREE.Mesh(geo, mO); m.userData.noRay = true; sala.add(m);
}
// i faretti appesi (la loro luce è già cotta): piccoli cilindri scuri con il disco acceso
function faretti(k) {
  const S = DATI.sale[k], D = DATI.dim[1], n = Math.floor((S[1] - S[0]) / 6.5);
  const mB = new THREE.MeshBasicMaterial({ color: 0x1a1a1a }), mL = new THREE.MeshBasicMaterial({ color: new THREE.Color(1, 0.95, 0.85).multiplyScalar(1.8) });
  const corpo = new THREE.CylinderGeometry(0.16, 0.2, 0.38, 14), disco = new THREE.CircleGeometry(0.15, 16);
  const tot = (n + 1) * 3, ic = new THREE.InstancedMesh(corpo, mB, tot), il = new THREE.InstancedMesh(disco, mL, tot), m4 = new THREE.Matrix4(), rx = new THREE.Matrix4().makeRotationX(PI / 2);
  let i = 0;
  for (let j = 0; j <= n; j++) {
    const x = S[0] + 3.25 + (S[1] - S[0] - 6.5) * j / n;
    for (const z of [8.0, D / 2, D - 8.0]) { const y = yVolta(z) - 0.8; m4.makeTranslation(x, y + 0.12, z); ic.setMatrixAt(i, m4); m4.makeTranslation(x, y - 0.075, z).multiply(rx); il.setMatrixAt(i, m4); i++; }
  }
  ic.userData.noRay = il.userData.noRay = true; sala.add(ic, il);
}
// ------------------------------------------------------------------ il portone vetrato sulla pista (sala 3, lato est)
function portone() {
  materialiVetro();
  const X = DATI.dim[0], D = DATI.dim[1], nv = 44, g = new THREE.Group(); sala.add(g);
  // vetro: una «tenda» che segue il profilo della volta
  const pos = [];
  for (let i = 0; i < nv; i++) {
    const za = D * i / nv, zb = D * (i + 1) / nv, ya = yVolta(za), yb = yVolta(zb);
    pos.push(X - 0.03, 0.35, za, X - 0.03, 0.35, zb, X - 0.03, yb, zb, X - 0.03, 0.35, za, X - 0.03, yb, zb, X - 0.03, ya, za);
  }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.computeVertexNormals();
  const v = new THREE.Mesh(geo, mVetro); v.renderOrder = 3; v.userData.noRay = true; g.add(v);
  const mT = new THREE.MeshBasicMaterial({ color: 0x24272a });
  for (let i = 0; i <= 22; i += 2) { const z = D * i / 22, h = yVolta(z); scatola(0.16, h, 0.14, mT, X, h / 2, z, g).userData.noRay = true; }
  for (const y of [3.2, 7.4, 10.6]) { let za = null; for (let i = 0; i <= 200; i++) { const z = D * i / 200; if (yVolta(z) > y + 0.1) { if (za === null) za = z; } } if (za !== null) scatola(0.16, 0.14, D - 2 * za, mT, X, y, D / 2, g).userData.noRay = true; }
  // il bordo ad arco
  const pts = []; for (let i = 0; i <= 64; i++) { const z = D * i / 64; pts.push(new THREE.Vector3(X, yVolta(z) - 0.05, z)); }
  const arco = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 96, 0.12, 6), mT); arco.userData.noRay = true; g.add(arco);
}
// ------------------------------------------------------------------ il pozzo di vetro dell'ascensore (dentro la sala 1, lato ovest)
function pozzoLotus() {
  materialiVetro();
  const P = DATI.pozzo, H = 7.2, g = new THREE.Group(); sala.add(g);
  const mV = new THREE.MeshPhysicalMaterial({ color: 0xdfeceb, roughness: 0.05, transparent: true, opacity: 0.13, depthWrite: false, side: THREE.DoubleSide });
  const cx = (P.x0 + P.x1) / 2, cz = (P.z0 + P.z1) / 2, w = P.x1 - P.x0, d = P.z1 - P.z0;
  const vetro = (W, x, z, ry) => { const m = piano(W, H, mV, x, H / 2, z, ry, 0, g); m.renderOrder = 3; m.userData.noRay = true; };
  vetro(w, cx, P.z0, 0); vetro(w, cx, P.z1, 0);
  // lato della porta: vetro ai lati della porta e sopra
  const pw = DATI.porta.w + 0.12, a = (d - pw) / 2;
  vetro(a, P.x1, P.z0 + a / 2, PI / 2); vetro(a, P.x1, P.z1 - a / 2, PI / 2);
  { const m = piano(pw, H - 2.5, mV, P.x1, 2.5 + (H - 2.5) / 2, cz, PI / 2, 0, g); m.renderOrder = 3; m.userData.noRay = true; }
  // montanti e traversi (acciaio), il tetto del pozzo
  for (const [x, z] of [[P.x0, P.z0], [P.x1, P.z0], [P.x0, P.z1], [P.x1, P.z1], [P.x1, cz - pw / 2], [P.x1, cz + pw / 2]]) scatola(0.08, H, 0.08, mAcciaio, x, H / 2, z, g).userData.noRay = true;
  for (const y of [0.04, 2.5, H]) { scatola(w, 0.08, 0.08, mAcciaio, cx, y, P.z0, g); scatola(w, 0.08, 0.08, mAcciaio, cx, y, P.z1, g); scatola(0.08, 0.08, d, mAcciaio, P.x1, y, cz, g); scatola(0.08, 0.08, d, mAcciaio, P.x0, y, cz, g); }
  scatola(w, 0.12, d, new THREE.MeshStandardMaterial({ color: 0x2a2c2e, roughness: 0.5 }), cx, H + 0.06, cz, g);
  // sotto il pavimento il pozzo è buio (si sale dall'archivio)
  const buio = new THREE.MeshBasicMaterial({ color: 0x0d0d0d, side: THREE.DoubleSide });
  scatola(w, 8, 0.05, buio, cx, -4.02, P.z0, g); scatola(w, 8, 0.05, buio, cx, -4.02, P.z1, g); scatola(0.05, 8, d, buio, P.x0, -4.02, cz, g); scatola(0.05, 8, d, buio, P.x1, -4.02, cz, g);
  // la scritta sopra la porta e il display
  const pg = new THREE.Group(); pg.position.set(P.x1 + 0.03, 0, cz); pg.rotation.y = PI / 2; g.add(pg);
  const dsp = piano(0.36, 0.18, creaDisplay(), 0, 2.72, 0.02, 0, 0, pg); dsp.userData.noRay = true;
  const scr = testo(512, 96, g2 => { g2.font = '600 56px "Barlow Condensed"'; g2.letterSpacing = '12px'; g2.textAlign = 'center'; g2.textBaseline = 'middle'; g2.fillStyle = '#d8c48a'; g2.fillText('ASCENSORE', 262, 50); });
  piano(1.0, 0.19, new THREE.MeshBasicMaterial({ map: scr, transparent: true, depthWrite: false }), 0, 3.0, 0.02, 0, 0, pg).userData.noRay = true;
  g.traverse(o => { o.userData.noRay = true; });
}
// ------------------------------------------------------------------ fuori dal portone: l'aeroporto al tramonto, la pista e la torre di controllo
function aeroporto() {
  const X = DATI.dim[0], D = DATI.dim[1];
  const cielo = cnv(1024, 512), gc = cielo.getContext('2d'), gr = gc.createLinearGradient(0, 0, 0, 512);
  gr.addColorStop(0, '#3e5a86'); gr.addColorStop(0.45, '#9fb3cf'); gr.addColorStop(0.62, '#f0c79a'); gr.addColorStop(0.72, '#f5d9b8'); gr.addColorStop(1, '#d9d4c8');
  gc.fillStyle = gr; gc.fillRect(0, 0, 1024, 512);
  for (let i = 0; i < 90; i++) { const x = Math.random() * 1024, y = 60 + Math.random() * 180, r = 12 + Math.random() * 30, gg = gc.createRadialGradient(x, y, 0, x, y, r); gg.addColorStop(0, 'rgba(255,236,214,0.45)'); gg.addColorStop(1, 'rgba(255,236,214,0)'); gc.fillStyle = gg; gc.beginPath(); gc.ellipse(x, y, r * 2.4, r * 0.5, 0, 0, PI * 2); gc.fill(); }
  const ct = new THREE.CanvasTexture(cielo); ct.colorSpace = THREE.SRGBColorSpace;
  const cupola = new THREE.Mesh(new THREE.SphereGeometry(1200, 32, 16), new THREE.MeshBasicMaterial({ map: ct, side: THREE.BackSide, depthWrite: false, fog: false })); cupola.position.set(X, -120, D / 2); esterno.add(cupola);
  const pz = (x0, x1, z0, z1, col, y = -0.02) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, z1 - z0), new THREE.MeshBasicMaterial({ color: col })); m.rotation.x = -PI / 2; m.position.set((x0 + x1) / 2, y, (z0 + z1) / 2); esterno.add(m); };
  pz(X, X + 900, -500, 500, 0x6e7a52, -0.05);              // prato
  pz(X, X + 30, -10, D + 10, 0x8f8e88, -0.03);             // piazzale davanti al portone
  pz(X + 60, X + 105, -400, 400, 0x45474a, -0.02);         // pista
  for (let z = -380; z < 400; z += 30) pz(X + 82, X + 83, z, z + 15, 0xeeeeea, -0.01);
  // torre di controllo
  const mT = new THREE.MeshBasicMaterial({ color: 0xd9d4c8 }), mV = new THREE.MeshBasicMaterial({ color: 0x2c3a46 });
  const fusto = new THREE.Mesh(new THREE.CylinderGeometry(3, 3.6, 26, 20), mT); fusto.position.set(X + 160, 13, -70); esterno.add(fusto);
  const cab = new THREE.Mesh(new THREE.CylinderGeometry(6, 5, 4, 20), mV); cab.position.set(X + 160, 28, -70); esterno.add(cab);
  const tet = new THREE.Mesh(new THREE.CylinderGeometry(6.6, 6.6, 0.6, 20), mT); tet.position.set(X + 160, 30.3, -70); esterno.add(tet);
  // file di alberi lontani
  const chioma = new THREE.IcosahedronGeometry(1, 1), mC = new THREE.MeshBasicMaterial({ color: 0x4d5b3a });
  for (let z = -400; z < 420; z += 9) { const c = new THREE.Mesh(chioma, mC); c.scale.set(5 + Math.random() * 2, 4 + Math.random() * 2, 5); c.position.set(X + 420 + Math.random() * 20, 3, z); esterno.add(c); }
  esterno.traverse(o => { o.userData.noRay = true; });
}

// ------------------------------------------------------------------ v2: i disegni sull'arredo cotto (stendardi, podio, fondale, lavagna dei box)
// numeri da Wikipedia inglese (voce «Team Lotus»): 7 titoli costruttori, 6 titoli piloti, 79 vittorie della Lotus come costruttore (74 della Team Lotus)
const STENDARDI_LOTUS = {
  stendardo_L0a: ['7', 'TITOLI COSTRUTTORI', ['1963 · 1965', '1968 · 1970', '1972 · 1973', '1978'], 'verde'],
  stendardo_L0b: ['6', 'TITOLI PILOTI', ['Clark 1963', 'Clark 1965', 'Hill 1968', 'Rindt 1970', 'Fittipaldi 1972', 'Andretti 1978'], 'verde'],
  stendardo_L1a: ['79', 'VITTORIE DELLA LOTUS', ['la prima', 'Monaco 1960', 'Moss (Rob Walker)', '', "l'ultima", 'Detroit 1987', 'Senna'], 'nero'],
  stendardo_L1b: ['1958', 'IL DEBUTTO', ['Monaco 1958', 'con la Lotus 12', '', "l'ultima corsa", 'della Team Lotus', 'Adelaide 1994'], 'nero'],
  stendardo_L2a: ['1952', 'NASCE LA LOTUS', ['Colin Chapman', 'fonda la', 'Lotus Engineering', 'a Hornsey,', 'vicino a Londra'], 'nero'],
  stendardo_L2b: ['2', 'VITTORIE DELLA LOTUS F1 TEAM', ['Abu Dhabi 2012', 'Australia 2013', 'con Kimi Räikkönen'], 'nero'],
};
function disegnoLotus(nome) {
  const chiave = nome.replace(/^T_/, '');
  const mk = (w, h, f) => { const t = testo(w, h, f); t.flipY = false; return t; };
  if (STENDARDI_LOTUS[chiave]) {
    const [num, tit, righe, tema] = STENDARDI_LOTUS[chiave], v = tema === 'verde';
    const fondo = v ? VERDE : '#0d0d0d', acc = v ? GIALLO_L : ORO, chiaro = v ? '#f2e9cf' : '#efe3c2';
    return mk(640, 1480, (g, W, H) => {
      g.fillStyle = fondo; g.fillRect(0, 0, W, H);
      g.fillStyle = acc; g.fillRect(0, 0, W, 26); g.fillRect(0, H - 26, W, 26);
      g.strokeStyle = acc; g.lineWidth = 4; g.strokeRect(34, 60, W - 68, H - 120);
      g.font = '700 ' + (num.length > 3 ? 190 : 250) + 'px "Barlow Condensed"'; g.fillStyle = acc; g.textAlign = 'center'; g.fillText(num, W / 2, 400);
      g.font = '700 58px "Barlow Condensed"'; g.fillStyle = chiaro; const y = a_capo_c(g, tit, W / 2, 520, W - 120, 64);
      g.font = '500 46px "Barlow"'; g.fillStyle = chiaro; righe.forEach((r, i) => g.fillText(r, W / 2, y + 140 + i * 70));
      g.font = '600 30px "Barlow Condensed"'; g.fillStyle = acc; g.letterSpacing = '6px'; g.fillText('TEAM LOTUS', W / 2, H - 90); g.letterSpacing = '0px';
    });
  }
  if (nome.startsWith('T_podio_')) {
    const n = nome.slice(8);
    return mk(512, 300, (g, W, H) => { g.fillStyle = '#0d0d0d'; g.fillRect(0, 0, W, H); g.fillStyle = ORO; g.font = '700 230px "Barlow Condensed"'; g.textAlign = 'center'; g.fillText(n, W / 2, H / 2 + 82); });
  }
  if (nome === 'T_fondale') {
    return mk(1380, 720, (g, W, H) => {
      g.fillStyle = '#0d0d0d'; g.fillRect(0, 0, W, H);
      g.fillStyle = ORO; g.fillRect(0, H - 30, W, 30); g.fillRect(0, 0, W, 10);
      g.textAlign = 'center'; g.fillStyle = ORO; g.font = '700 170px "Barlow Condensed"'; g.letterSpacing = '22px'; g.fillText('LOTUS', W / 2, 260);
      g.letterSpacing = '4px'; g.font = '600 58px "Barlow Condensed"'; g.fillStyle = '#efe3c2'; g.fillText('I CAMPIONI DEL MONDO', W / 2, 380);
      g.font = '500 44px "Barlow"'; g.letterSpacing = '0px'; g.fillText('Clark 1963 · Clark 1965 · Hill 1968', W / 2, 500);
      g.fillText('Rindt 1970 · Fittipaldi 1972 · Andretti 1978', W / 2, 570);
    });
  }
  if (nome === 'T_lavagna') {
    return mk(420, 600, (g, W, H) => {
      g.fillStyle = '#111214'; g.fillRect(0, 0, W, H);
      g.font = '700 120px "Barlow Condensed"'; g.textAlign = 'center';
      [['LOTUS', ORO], ['BOX', '#ffffff'], ['IN', '#ffd12e']].forEach(([t, c], i) => { g.fillStyle = c; g.fillText(t, W / 2, 170 + i * 165); });
    });
  }
  return null;
}
function a_capo_c(g, t, x, y, maxW, lh) {
  const parole = t.split(' '); let riga = '', yy = y;
  for (const p of parole) { const prova = riga ? riga + ' ' + p : p; if (g.measureText(prova).width > maxW && riga) { g.fillText(riga, x, yy); yy += lh; riga = p; } else riga = prova; }
  if (riga) g.fillText(riga, x, yy); return yy;
}
