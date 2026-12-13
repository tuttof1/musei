
// =================================================================== MUSEO DEI PIONIERI v1 (1950-1960): sala d'onore in stile club inglese (tavola_pionieri.png)
// Tre sale collegate da varchi: 1950-1953 · 1954-1957 · 1958-1960. Al centro di ogni sala la rotonda con la campione dell'epoca,
// lungo le pareti le nicchie ad arco con il fondo nel colore della scuderia. Dati: Wikipedia inglese, controllati con Jolpica-F1.
// Le vetture arriveranno: per ognuna basta cambiare glb: null in glb: '<nome>' (e mettere il file auto_<nome>.glb).
const PI = Math.PI;
const ORO_P = '#c8a24e', ORO_PS = '#8a6a22', NOCE_CSS = '#2a1408', CREMA_P = '#efe6cf';
const MOD = {
  // modelli già trovati, da scaricare (Mappa dei buchi e Verifica A): si attivano quando il file arriva
  w196: ['bc9f149fce8d449a988e5039f4da97cd', 'The_Nuke_Remolacha', '', 'CC BY 4.0', 'Mercedes W196'],
  f500: ['https://overtake.gg/downloads/1952-ferrari-500-f1-f2.65555', 'Revival Racing League e Historic Sim Studios (modello di Guillermino, rifinito da Anton Ezatl)', 'mod per Assetto Corsa', 'uso privato', '1952 Ferrari 500 F1/F2'],
  t43: ['https://overtake.gg/downloads/cooper-t43.73125', 'GzeroD', 'mod per Assetto Corsa', 'uso privato', 'Cooper T43'],
  p25: ['https://www.overtake.gg/downloads/brm-type-25.72173/', 'GzeroD', 'mod per Assetto Corsa', 'uso privato', 'BRM Type 25'],
  vw5: ['https://www.modland.net/assetto-corsa-mods/cars/vanwall-vw-grand-prix-1958.html', 'GzeroD', 'mod per Assetto Corsa; il file richiama «legion»', 'uso privato', 'Vanwall GP']
};
const FOTO_CREDITI = [
  ['Nino Farina con l\'Alfa Romeo 158', 'fonte non nota (foto del Volume 2 di «Tutto F1»)'],
  ['L\'Alfa Romeo 158 «Alfetta»', 'fonte non nota (foto del Volume 2 di «Tutto F1»)'],
  ['La squadra Maserati · Aintree 1957', 'Wikimedia Commons (foto del Volume 2 di «Tutto F1»)'],
  ['Juan Manuel Fangio, Mercedes W196 · Nürburgring 1954', 'Wikimedia Commons, file «Großer Preis von Europa 1954 Nürburgring» (foto del Volume 2 di «Tutto F1»)'],
  ['Juan Manuel Fangio e Alfred Neubauer · Zandvoort 1955', 'Wikimedia Commons, file «Juan Manuel Fangio and Alfred Neubauer 1955 Dutch GP»'],
  ['Stirling Moss, Vanwall · Zandvoort 1958', 'Nationaal Archief (Anefo), Wikimedia Commons'],
  ['La Vanwall VW5 a Donington', 'Wikimedia Commons, file «Vanwall VW5 Donington»'],
  ['Stirling Moss, Cooper della Rob Walker · Zandvoort 1959', 'Nationaal Archief (Anefo), Wikimedia Commons'],
  ['La BRM V16 (Type 15) · Goodwood 2014', 'Wikimedia Commons, file «BRM Type 15 at Goodwood 2014»']
];
const F = (file, ar, dida) => ({ file, ar, dida });
const pann = (titolo, etichetta, leggio, kicker, html, grande, riga, righe, colore) => ({ titolo, etichetta, leggio, kicker, html, colore,
  disegna(g) {
    g.fillStyle = '#1b1b1b'; let fs = 150; g.font = '700 ' + fs + 'px "Barlow Condensed"'; while (g.measureText(grande).width > 860 && fs > 70) { fs -= 6; g.font = '700 ' + fs + 'px "Barlow Condensed"'; }
    g.fillText(grande, 66, 370);
    g.font = '600 66px "Barlow Condensed"'; const y = a_capo(g, riga, 70, 480, 860, 72);
    g.font = '500 46px "Barlow"'; righe.forEach((r, i) => g.fillText(r, 76, Math.max(640, y + 70) + i * 64));
  } });
const W_ = 'Wikipedia inglese';
const ROSSO_I = '#9b1b14', VERDE_B = '#1e4d2b', BLU_F = '#1e3a7a', ARG = '#7b7f84';
const COLLEZIONE = [
  // ================= SALA 1 · 1950-1953: Alfa Romeo e Ferrari
  { posto: 'P0_R', glb: null, pannello: 'a158', scheda: Object.assign(pann('Alfa Romeo 158/159 «Alfetta» · 1950-1951', 'Campione del mondo 1950 e 1951', ['Farina 1950', 'Fangio 1951', '10 vittorie'], 'Posto per l\'Alfa Romeo 158/159',
    '<dl><dt>Motore</dt><dd>8 cilindri in linea, 1,5 litri, con compressore</dd><dt>Mondiale</dt><dd>13 Gran Premi (1950-1951), 10 vittorie, 10 pole</dd><dt>Titoli piloti</dt><dd>1950 Giuseppe «Nino» Farina, 1951 Juan Manuel Fangio</dd><dt>Lunghezza</dt><dd>4,28 metri</dd></dl><p class="nota">Nata nel 1938 come vetturetta, vince il primo Gran Premio del mondiale, a Silverstone il 13 maggio 1950, con Farina. Nel 1950 vince tutte le gare europee del campionato. La 159 del 1951 è la sua ultima evoluzione.</p><p class="fonte">' + W_ + ' «Alfa Romeo 158/159 Alfetta».</p>',
    '158/159', 'L\'Alfetta: i primi due mondiali', ['Farina 1950, Fangio 1951', '13 Gran Premi, 10 vittorie'], ROSSO_I), { campione: 'CAMPIONE 1950 E 1951' }) },
  { posto: 'P0_N1', glb: null, pannello: 'f375', scheda: pann('Ferrari 375 F1 · 1950-1951', 'La prima vittoria Ferrari', ['Silverstone 1951', 'González', 'V12 4,5 litri'], 'Posto per la Ferrari 375 F1',
    '<dl><dt>Debutto</dt><dd>GP del Belgio 1950</dd><dt>Motore</dt><dd>V12, 4,5 litri, di Aurelio Lampredi</dd><dt>In gara</dt><dd>10 Gran Premi, 3 vittorie, 3 pole</dd><dt>Vittorie</dt><dd>1951: José Froilán González in Gran Bretagna, Alberto Ascari in Germania e in Italia</dd></dl><p class="nota">A Silverstone, il 14 luglio 1951, González porta alla Ferrari la prima vittoria nel mondiale e batte le Alfa Romeo.</p><p class="fonte">' + W_ + ' «Ferrari 375 F1».</p>',
    '375', 'Silverstone 1951: la prima Ferrari', ['González, poi Ascari due volte', 'V12 di Aurelio Lampredi'], ROSSO_I) },
  { posto: 'P0_N2', glb: null, pannello: 'f500', scheda: Object.assign(pann('Ferrari 500 · 1952-1953', 'Ascari campione 1952 e 1953', ['Alberto Ascari', '14 vittorie', 'su 19 GP'], 'Posto per la Ferrari 500',
    '<dl><dt>Debutto</dt><dd>GP di Svizzera 1952</dd><dt>Motore</dt><dd>4 cilindri, 2 litri (il mondiale si corre con le Formula 2)</dd><dt>In gara</dt><dd>19 Gran Premi, 14 vittorie, 13 pole</dd><dt>Titoli piloti</dt><dd>Alberto Ascari 1952 e 1953</dd></dl><p class="nota">Con la 500 Ascari vince sette gare del mondiale di fila: un record rimasto fino al 2013, quando lo batte Sebastian Vettel.</p><p class="fonte">' + W_ + ' «Ferrari 500».</p>',
    '500', 'Alberto Ascari campione due volte', ['19 Gran Premi, 14 vittorie', '7 vittorie di fila'], ROSSO_I), { campione: 'CAMPIONE 1952 E 1953' }) },
  { posto: 'P0_S1', glb: null, pannello: 'a6gcm', scheda: pann('Maserati A6GCM · 1952-1953', 'Fangio vince a Monza', ['Monza 1953', 'Fangio', '6 cilindri'], 'Posto per la Maserati A6GCM',
    '<dl><dt>Costruite</dt><dd>12 vetture, dal 1951 al 1953</dd><dt>Motore</dt><dd>6 cilindri in linea, 2 litri</dd><dt>Vittoria</dt><dd>GP d\'Italia 1953 a Monza, con Juan Manuel Fangio</dd><dt>Progetto 1953</dt><dd>Gioacchino Colombo</dd></dl><p class="nota">Nata per la Formula 2, è la «madre» della 250F: alcune A6GCM diventano 250F nel 1954.</p><p class="fonte">' + W_ + ' «Maserati A6GCM».</p>',
    'A6GCM', 'Monza 1953: vince Fangio', ['6 cilindri, 2 litri', 'Diventerà la 250F'], BLU_F) },
  // ================= SALA 2 · 1954-1957: Mercedes, Maserati, Lancia-Ferrari, Vanwall
  { posto: 'P1_R', glb: null, pannello: 'w196', scheda: Object.assign(pann('Mercedes-Benz W196 · 1954-1955', 'Fangio campione 1954 e 1955', ['Fangio', 'Moss', '9 vittorie su 12'], 'Posto per la Mercedes W196',
    '<dl><dt>Debutto</dt><dd>GP di Francia 1954 a Reims: primo Fangio, secondo Karl Kling</dd><dt>Motore</dt><dd>8 cilindri in linea, 2,5 litri, con l\'iniezione diretta della benzina</dd><dt>In gara</dt><dd>12 Gran Premi, 9 vittorie, 8 pole, 9 giri più veloci</dd><dt>Titoli piloti</dt><dd>Juan Manuel Fangio 1954 e 1955</dd></dl><p class="nota">A Reims debutta con la carrozzeria carenata «Type Monza», che copre anche le ruote. Le valvole sono comandate senza molle (desmodromiche). Nel 1955 Stirling Moss vince il GP di Gran Bretagna ad Aintree.</p><p class="fonte">' + W_ + ' «Mercedes-Benz W196».</p>',
    'W196', 'La Freccia d\'argento di Fangio', ['12 Gran Premi, 9 vittorie', 'Fangio campione 1954 e 1955'], ARG), { campione: 'CAMPIONE 1954 E 1955' }) },
  { posto: 'P1_N1', glb: null, pannello: 'm250f', scheda: Object.assign(pann('Maserati 250F · 1954-1958', 'Fangio campione 1957', ['Fangio', 'Nürburgring 1957', '8 vittorie'], 'Posto per la Maserati 250F',
    '<dl><dt>Debutto</dt><dd>GP d\'Argentina 1954, con la vittoria di Fangio</dd><dt>Motore</dt><dd>6 cilindri in linea, 2,5 litri</dd><dt>In gara</dt><dd>46 Gran Premi, 8 vittorie, 8 pole</dd><dt>Titoli piloti</dt><dd>2: Fangio nel 1954 (le prime gare, prima di passare alla Mercedes) e nel 1957</dd></dl><p class="nota">Nel 1957 Fangio vince quattro gare con la 250F; l\'ultima, al Nürburgring, è l\'ultima vittoria della sua carriera.</p><p class="fonte">' + W_ + ' «Maserati 250F».</p>',
    '250F', 'Fangio campione 1957', ['46 Gran Premi, 8 vittorie', 'Ultima vittoria di Fangio: Nürburgring'], BLU_F), { campione: 'CAMPIONE 1957' }) },
  { posto: 'P1_N2', glb: null, pannello: 'd50', scheda: Object.assign(pann('Lancia-Ferrari D50 · 1954-1957', 'Fangio campione 1956', ['Vittorio Jano', 'Lancia', 'poi Ferrari'], 'Posto per la Lancia-Ferrari D50',
    '<dl><dt>Progettista</dt><dd>Vittorio Jano, per la Lancia</dd><dt>Debutto</dt><dd>GP di Spagna 1954</dd><dt>In gara</dt><dd>14 Gran Premi (4 con la Lancia, 10 con la Ferrari), 5 vittorie, 8 pole</dd><dt>Titolo piloti</dt><dd>Juan Manuel Fangio 1956, con la Ferrari</dd></dl><p class="nota">Il motore V8 fa da parte del telaio ed è montato di sbieco, per tenere la vettura bassa; i serbatoi sono nelle fiancate. Quando la Lancia lascia le corse, nel 1955, le vetture passano alla Ferrari. Due D50 sono esposte in musei italiani.</p><p class="fonte">' + W_ + ' «Lancia D50».</p>',
    'D50', 'Fangio campione 1956', ['Progetto di Vittorio Jano', '14 Gran Premi, 5 vittorie'], ROSSO_I), { campione: 'CAMPIONE 1956' }) },
  { posto: 'P1_S1', glb: null, pannello: 'vw5', scheda: Object.assign(pann('Vanwall VW5 · 1957-1958', 'Primo mondiale costruttori', ['Moss e Brooks', 'Aintree 1957', 'costruttori 1958'], 'Posto per la Vanwall VW5',
    '<dl><dt>Squadra</dt><dd>Vanwall, di Tony Vandervell</dd><dt>Progetto</dt><dd>Telaio di Colin Chapman, carrozzeria di Frank Costin</dd><dt>1957</dt><dd>GP di Gran Bretagna ad Aintree: Moss e Brooks si danno il cambio sulla VW5 e vincono</dd><dt>1958</dt><dd>Sei vittorie (tre di Moss, tre di Brooks): il primo mondiale costruttori della storia</dd></dl><p class="nota">Ad Aintree 1957 è la prima vettura costruita in Gran Bretagna a vincere una gara del mondiale. Il nome unisce Vandervell e «Thinwall», i cuscinetti prodotti dalla sua fabbrica.</p><p class="fonte">' + W_ + ' «Vanwall».</p>',
    'VW5', 'Il primo mondiale costruttori', ['Aintree 1957: prima vittoria inglese', '1958: 6 vittorie, Moss e Brooks'], VERDE_B), { campione: 'COSTRUTTORI 1958' }) },
  // ================= SALA 3 · 1958-1960: la rivoluzione del motore dietro
  { posto: 'P2_R', glb: null, pannello: 't51', scheda: Object.assign(pann('Cooper T51 · 1959', 'Brabham campione 1959', ['Jack Brabham', 'motore dietro', 'Coventry Climax'], 'Posto per la Cooper T51',
    '<dl><dt>Motore</dt><dd>Coventry Climax, 4 cilindri, 2,5 litri, dietro il pilota</dd><dt>1959</dt><dd>Jack Brabham vince a Monaco e in Gran Bretagna ed è campione del mondo; la Cooper-Climax vince il mondiale costruttori</dd><dt>Altre vittorie 1959</dt><dd>Stirling Moss (squadra Rob Walker) in Portogallo e in Italia; Bruce McLaren negli Stati Uniti</dd></dl><p class="nota">È la prima vettura con il motore dietro il pilota a vincere il mondiale: dopo di lei tutte le Formula 1 lo metteranno lì.</p><p class="fonte">' + W_ + ' «Cooper T51».</p>',
    'T51', 'Il motore dietro vince il mondiale', ['Brabham campione 1959', 'Titolo costruttori Cooper-Climax'], VERDE_B), { campione: 'CAMPIONE 1959' }) },
  { posto: 'P2_N1', glb: null, pannello: 't43', scheda: pann('Cooper T43 · 1957-1958', 'La prima vittoria col motore dietro', ['Argentina 1958', 'Stirling Moss', 'Rob Walker'], 'Posto per la Cooper T43',
    '<dl><dt>Motore</dt><dd>Coventry Climax, 4 cilindri, dietro il pilota</dd><dt>Vittoria</dt><dd>GP d\'Argentina 1958, con Stirling Moss e la squadra privata di Rob Walker</dd></dl><p class="nota">È la prima volta che una vettura con il motore dietro il pilota vince una gara del mondiale.</p><p class="fonte">' + W_ + ' «Cooper T43».</p>',
    'T43', 'Buenos Aires 1958: la prima col motore dietro', ['Stirling Moss, Rob Walker', 'Motore Coventry Climax'], VERDE_B) },
  { posto: 'P2_N2', glb: null, pannello: 'p25', scheda: pann('BRM P25 · 1956-1960', 'La prima vittoria BRM', ['Zandvoort 1959', 'Jo Bonnier', '4 cilindri'], 'Posto per la BRM P25',
    '<dl><dt>Squadra</dt><dd>British Racing Motors (BRM), di Bourne</dd><dt>Debutto</dt><dd>GP di Gran Bretagna 1956</dd><dt>In gara</dt><dd>25 Gran Premi, 1 vittoria, 1 pole</dd><dt>Motore</dt><dd>4 cilindri, 2,5 litri</dd><dt>Vittoria</dt><dd>GP d\'Olanda 1959 a Zandvoort, con Jo Bonnier</dd></dl><p class="nota">È la prima vittoria della BRM nel mondiale; il titolo arriverà nel 1962 con Graham Hill.</p><p class="fonte">' + W_ + ' «BRM P25».</p>',
    'P25', 'Zandvoort 1959: la prima della BRM', ['Jo Bonnier', 'Il titolo arriverà nel 1962'], VERDE_B) },
  { posto: 'P2_S1', glb: null, pannello: 'f246', scheda: Object.assign(pann('Ferrari 246 F1 «Dino» · 1958-1960', 'Hawthorn campione 1958', ['Mike Hawthorn', 'V6 Dino', 'Monza 1960'], 'Posto per la Ferrari 246 F1',
    '<dl><dt>Debutto</dt><dd>GP d\'Argentina 1958</dd><dt>Motore</dt><dd>V6 «Dino», 2,4 litri, davanti al pilota</dd><dt>In gara</dt><dd>25 Gran Premi, 5 vittorie, 7 pole</dd><dt>1958</dt><dd>Mike Hawthorn campione del mondo, con una vittoria (Francia) e tanti piazzamenti; Peter Collins vince in Gran Bretagna</dd><dt>1960</dt><dd>Phil Hill vince il GP d\'Italia a Monza</dd></dl><p class="nota">Il nome ricorda Alfredo «Dino» Ferrari, il figlio di Enzo. È la prima vettura con il motore V6 a vincere un Gran Premio (Reims 1958) e l\'ultima con il motore davanti a vincerne uno.</p><p class="fonte">' + W_ + ' «Ferrari 246 F1».</p>',
    '246', 'Mike Hawthorn campione 1958', ['L\'ultima vittoria col motore davanti', 'Monza 1960, Phil Hill'], ROSSO_I), { campione: 'CAMPIONE 1958' }) },
  { posto: 'P2_S2', glb: null, pannello: 't53', scheda: Object.assign(pann('Cooper T53 · 1960', 'Brabham campione 1960', ['Jack Brabham', '5 vittorie', 'di fila'], 'Posto per la Cooper T53',
    '<dl><dt>Motore</dt><dd>Coventry Climax, 4 cilindri, 2,5 litri, dietro il pilota</dd><dt>In gara</dt><dd>22 Gran Premi, 5 vittorie, 3 pole</dd><dt>1960</dt><dd>Jack Brabham vince cinque gare di fila (Olanda, Belgio, Francia, Gran Bretagna, Portogallo) ed è di nuovo campione; la Cooper-Climax vince il mondiale costruttori</dd></dl><p class="nota">Più bassa della T51: la chiamavano «Lowline».</p><p class="fonte">' + W_ + ' «Cooper T53».</p>',
    'T53', 'Brabham di nuovo campione', ['5 vittorie di fila nel 1960', 'Titolo costruttori Cooper-Climax'], VERDE_B), { campione: 'CAMPIONE 1960' }) }
];
const MUSEO = {
  titolo: 'Museo dei Pionieri', accento: 0xc8a24e, accentoCss: ORO_P, accentoTesto: ORO_PS, luceLed: 0xffd49a,
  livelli: [
    { nome: 'Sala 1 · 1950-1953', del: 'della sala 1', tasto: 'MUSEO', sotto: 'Pionieri · 3 sale', display: '0' },
    { nome: 'Sala 2 · 1954-1957', del: 'della sala 2', tasto: '2', sotto: '', display: '0' },
    { nome: 'Sala 3 · 1958-1960', del: 'della sala 3', tasto: '3', sotto: '', display: '0' }],
  fermate: [0],
  displaySotto: '-1', vicini: 1, primoLivello: 0, testoEsterno: 'Il giardino…',
  ordine: ['P0_R', 'P0_N1', 'P0_N2', 'P0_S1', 'P1_R', 'P1_N1', 'P1_N2', 'P1_S1', 'P2_N1', 'P2_N2', 'P2_R', 'P2_S1', 'P2_S2'],
  varchi: [[DATI.sale[0][1], (DATI.varco[0] + DATI.varco[1]) / 2], [DATI.sale[1][1], (DATI.varco[0] + DATI.varco[1]) / 2]],
  fonteAuto: 'Dati: Wikipedia inglese (scheda della vettura), controllati con gli arrivi di Jolpica-F1.',
  podcast: '/pionieri/podcast/pionieri.m4a', podcastTesto: 'Podcast dei pionieri',
  creditiFine: '<p><b>Dati</b>: Wikipedia inglese (schede delle vetture), controllati con gli arrivi di Jolpica-F1. Il mondiale costruttori esiste dal 1958.</p><p><b>Edificio, luci e visita</b>: Tutto F1, dalla tavola di stile approvata da Luca (sala d\'onore, scelta A). Ogni posto ha il suo pannello con i dati veri della vettura.</p>',
  ascensore: { x: DATI.porta.x, z: DATI.porta.z, rot: -PI / 2, vetro: true, partenza: -7.4 },
  ingresso: { id: 'ingresso', tipo: 'sala', nome: 'Il museo', cam: [7, 1.75, 12], guarda: [20, 1.6, 12], kicker: 'Sala 1', titolo: 'Museo dei Pionieri',
    html: '<ul><li>Le prime campioni e i primi vincitori del mondiale di Formula 1, dal 1950 al 1960, in una sala d\'onore in tre sale: 1950-1953, 1954-1957, 1958-1960.</li><li>Al centro di ogni sala la rotonda con la campione dell\'epoca; nelle nicchie ad arco le altre vetture, con il fondo nel colore della scuderia.</li><li>Nella terza sala, sulla parete di fondo, l\'albo d\'oro dei campioni del mondo dal 1950 al 1960.</li><li>Ogni posto ha il suo pannello con la storia e i numeri veri della vettura: tocca un pannello per leggere la scheda.</li></ul>' },
  aree: [], segmenti: [], cerchi: [],
  materiale(k, base, col, lm) {
    const L = 'L' + k;
    const lin = c => c ? new THREE.Color().setRGB(...c.clone().convertLinearToSRGB().toArray()) : null;
    if (base === 'pavimento') { if (!T.spina) T.spina = trameSpina(); const m = M({ color: 0xffffff, map: T.spina, lightMap: lm, lightMapIntensity: LUCE, roughness: 0.32, metalness: 0, envMapIntensity: 0.6 }, L); pavimentoVero(m, 'pav'); return m; }
    if (base === 'pedane') return M({ color: new THREE.Color().setRGB(0.16, 0.085, 0.04), lightMap: lm, lightMapIntensity: LUCE, roughness: 0.35, metalness: 0, envMapIntensity: 0.6 }, L);
    if (base === 'soffitto') return new THREE.MeshBasicMaterial({ color: new THREE.Color().setRGB(0.80, 0.78, 0.74), lightMap: lm, lightMapIntensity: LUCE });
    const mm = new THREE.MeshBasicMaterial({ color: lin(col) || new THREE.Color().setRGB(0.105, 0.052, 0.024), lightMap: lm, lightMapIntensity: LUCE });
    if (!col) muroVero(mm, 'legno'); else muroVero(mm); return mm;
  },
  disegnoArredo(nome) { return disegnoPionieri(nome); },
  extra(k) { extraPionieri(k); },
  esterno() { giardino(); },
  ascensoreFisso() { pozzoPionieri(); }
};
{
  const D = DATI.dim, S = DATI.sale, [v0, v1] = DATI.varco, P = DATI.pozzo, N = DATI.nicchia;
  MUSEO.aree.push({ x0: 0, x1: D[0], z0: 0, z1: D[1], y: 0 });
  for (const s of S) for (const c of DATI.xn) MUSEO.aree.push({ x0: s[0] + c - N.w / 2, x1: s[0] + c + N.w / 2, z0: -N.prof, z1: 0.01, y: 0 }, { x0: s[0] + c - N.w / 2, x1: s[0] + c + N.w / 2, z0: D[1] - 0.01, z1: D[1] + N.prof, y: 0 });
  MUSEO.segmenti.push([0, 0, 0, D[1], 0, 0], [D[0], 0, D[0], D[1], 0, 0]);
  // pareti lunghe con le aperture delle nicchie
  for (const zw of [0, D[1]]) {
    let a = 0; const tagli = [];
    for (const s of S) for (const c of DATI.xn) tagli.push([s[0] + c - N.w / 2, s[0] + c + N.w / 2]);
    tagli.sort((p, q) => p[0] - q[0]);
    for (const [b0, b1] of tagli) { MUSEO.segmenti.push([a, zw, b0, zw, 0, 0]); const zf = zw === 0 ? -N.prof : D[1] + N.prof; MUSEO.segmenti.push([b0, zw, b0, zf, 0, 0], [b1, zw, b1, zf, 0, 0], [b0, zf, b1, zf, 0, 0]); a = b1; }
    MUSEO.segmenti.push([a, zw, D[0], zw, 0, 0]);
  }
  for (const x of [S[0][1], S[1][1]]) MUSEO.segmenti.push([x, 0, x, v0, 0, 0], [x, v1, x, D[1], 0, 0]);
  MUSEO.segmenti.push([P.x0, P.z0, P.x1, P.z0, 0, 0], [P.x0, P.z1, P.x1, P.z1, 0, 0], [P.x1, P.z0, P.x1, P.z1, 0, 0]);
}

// ------------------------------------------------------------------ trame: parquet di rovere a spina di pesce (ripetuto ogni 2,4 m)
function trameSpina() {
  const N = 1024, c = cnv(N, N), g = c.getContext('2d');
  g.fillStyle = '#7a4a26'; g.fillRect(0, 0, N, N);
  const L = N / 4, H = N / 16;   // listello 0,6 x 0,15 m
  for (let col = -2; col < 6; col++) for (let r = -6; r < 22; r++) {
    for (const dir of [0, 1]) {
      g.save();
      const x = col * L * 0.70710678 * 2 + (dir ? L * 0.70710678 : 0), y = r * H * 1.41421356 + (dir ? 0 : 0);
      g.translate(x, y); g.rotate(dir ? -PI / 4 : PI / 4);
      const id = (col * 31 + r * 7 + dir * 3) & 1023, t = (hash(id, 3, 11) - 0.5) * 36;
      const gr = g.createLinearGradient(0, 0, L, 0); gr.addColorStop(0, 'rgb(' + (150 + t) + ',' + (92 + t * 0.7) + ',' + (50 + t * 0.4) + ')'); gr.addColorStop(1, 'rgb(' + (138 + t) + ',' + (84 + t * 0.7) + ',' + (45 + t * 0.4) + ')');
      g.fillStyle = gr; g.fillRect(0, 0, L, H);
      g.strokeStyle = 'rgba(40,20,8,0.55)'; g.lineWidth = 2; g.strokeRect(0, 0, L, H);
      for (let v = 0; v < 6; v++) { g.strokeStyle = 'rgba(70,40,18,' + (0.08 + hash(id, v, 5) * 0.08) + ')'; g.lineWidth = 1; g.beginPath(); const yy = H * (0.15 + v * 0.14); g.moveTo(0, yy); g.bezierCurveTo(L * 0.3, yy + 2, L * 0.6, yy - 2, L, yy + 1); g.stroke(); }
      g.restore();
    }
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1 / 2.4, 1 / 2.4); t.anisotropy = ANISO;
  return t;
}
// ------------------------------------------------------------------ boiserie: cornici dei pannelli (trama trasparente sopra il noce cotto)
let trBoiserie = null;
function boiserie(P, u0, u1, y0, y1) {
  if (!trBoiserie) trBoiserie = testo(512, 1024, (g, W, H) => {
    g.clearRect(0, 0, W, H);
    const riq = (x, y, w, h) => { g.strokeStyle = 'rgba(20,8,2,0.55)'; g.lineWidth = 7; g.strokeRect(x, y, w, h); g.strokeStyle = 'rgba(210,160,90,0.22)'; g.lineWidth = 3; g.strokeRect(x + 6, y + 6, w - 12, h - 12); };
    riq(40, 70, W - 80, H * 0.42); riq(40, H * 0.55, W - 80, H * 0.3);
    g.fillStyle = 'rgba(200,160,80,0.5)'; g.fillRect(0, H * 0.905, W, 8);   // filo d'ottone sopra lo zoccolo
    g.fillStyle = 'rgba(15,6,2,0.5)'; g.fillRect(0, H * 0.92, W, H * 0.08); // zoccolo scuro
  });
  const L = u1 - u0, n = Math.max(1, Math.round(L / 1.7)), w = L / n;
  for (let i = 0; i < n; i++) suParete(P, w, y1 - y0, u0 + w * (i + 0.5), (y0 + y1) / 2, new THREE.MeshBasicMaterial({ map: trBoiserie, transparent: true, depthWrite: false }), 0.008);
}
// targa d'ottone con il nome della scuderia e gli anni (come nella tavola)
function targa(P, uc, y, w, riga1, riga2) {
  suParete(P, w, w * 0.32, uc, y, MT(900, 288, (g, W, H) => {
    const gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#d9b768'); gr.addColorStop(0.5, '#b8923f'); gr.addColorStop(1, '#8f6c25');
    g.fillStyle = '#3a2a10'; g.fillRect(0, 0, W, H); g.fillStyle = gr; g.fillRect(8, 8, W - 16, H - 16);
    g.strokeStyle = '#5c4515'; g.lineWidth = 3; g.strokeRect(22, 22, W - 44, H - 44);
    g.fillStyle = '#2a1d08'; g.textAlign = 'center'; g.font = '600 ' + Math.round(H * 0.3) + 'px "Source Serif 4"'; g.letterSpacing = '4px'; g.fillText(riga1, W / 2, H * 0.5); g.letterSpacing = '0px';
    g.font = '500 ' + Math.round(H * 0.22) + 'px "Source Serif 4"'; g.fillText(riga2, W / 2, H * 0.8);
  }, 1), 0.014);
}
function fotoOro(P, f, uc, yc, h) {
  const ar = f.ar || 1.5, w = h * ar;
  suParete(P, w + 0.2, h + 0.2, uc, yc, new THREE.MeshBasicMaterial({ color: 0xa88437 }), 0.01);
  suParete(P, w + 0.08, h + 0.08, uc, yc, new THREE.MeshBasicMaterial({ color: 0x2a1a0a }), 0.012);
  suParete(P, w, h, uc, yc, new THREE.MeshBasicMaterial({ map: fotoTex(f.file), color: new THREE.Color(0.9, 0.88, 0.84) }), 0.014);
  if (f.dida) suParete(P, Math.max(w, 2.6), 0.2, uc, yc - h / 2 - 0.24, MT(1000, Math.round(1000 * 0.2 / Math.max(w, 2.6)), (g, W, H) => {
    g.fillStyle = '#e8d9b0'; g.font = 'italic ' + Math.round(H * 0.55) + 'px "Source Serif 4"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(f.dida, W / 2, H * 0.52);
  }, 1), 0.014);
}
// la nicchia «a tema» (senza vettura): un grande pannello di lettere dorate e una foto
function nicchiaTema(P, uc, titolo, sotto, foto) {
  suParete(P, 6.2, 2.0, uc, 3.45, MT(1500, 484, (g, W, H) => {
    g.fillStyle = '#f0dfae'; g.textAlign = 'center'; g.font = '600 ' + Math.round(H * 0.24) + 'px "Source Serif 4"'; g.fillText(titolo, W / 2, H * 0.32);
    g.font = 'italic ' + Math.round(H * 0.12) + 'px "Source Serif 4"'; a_capo(g, sotto, W / 2, H * 0.58, W * 0.9, H * 0.15);
  }, 1), 0.012);
  if (foto) fotoOro(P, foto, uc, 1.3, 1.35);
}
// ------------------------------------------------------------------ arredi (non cotti): lampadari, applique, divani, tavolini, lampade, piante, tappeti
let MAT = null;
function materialiClub() {
  if (MAT) return MAT;
  MAT = {
    ottone: new THREE.MeshStandardMaterial({ color: 0xc9a14e, roughness: 0.3, metalness: 0.5 }),
    pelle: new THREE.MeshStandardMaterial({ color: 0x5a2a14, roughness: 0.55, metalness: 0 }),
    noce: new THREE.MeshStandardMaterial({ color: 0x3a1c0c, roughness: 0.4, metalness: 0 }),
    cristallo: new THREE.MeshBasicMaterial({ color: new THREE.Color(1, 0.93, 0.8).multiplyScalar(1.6) }),
    paralume: new THREE.MeshBasicMaterial({ color: new THREE.Color(1, 0.88, 0.66).multiplyScalar(1.25) }),
    foglia: new THREE.MeshStandardMaterial({ color: 0x2f5a2a, roughness: 0.8 }),
    vaso: new THREE.MeshStandardMaterial({ color: 0x2b2b2b, roughness: 0.5 }),
    fiore: new THREE.MeshBasicMaterial({ color: 0xf3efe6 }),
    vetro: new THREE.MeshStandardMaterial({ color: 0xd6e4ea, roughness: 0.04, metalness: 0, transparent: true, opacity: 0.1, depthWrite: false, side: THREE.DoubleSide })
  };
  return MAT;
}
function lampadario(x, z, y, grande) {
  const m = materialiClub(), g = new THREE.Group(); g.position.set(x, y, z); sala.add(g);
  const r = grande ? 1.0 : 0.7;
  const cat = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, DATI.soffitti[0] - y, 6), m.ottone); cat.position.y = (DATI.soffitti[0] - y) / 2; g.add(cat);
  for (const [rr, yy] of [[r, 0], [r * 0.65, 0.35], [r * 0.35, 0.65]]) {
    const anello = new THREE.Mesh(new THREE.TorusGeometry(rr, 0.025, 6, 40), m.ottone); anello.rotation.x = PI / 2; anello.position.y = yy; g.add(anello);
    const n = Math.round(rr * 14);
    for (let i = 0; i < n; i++) { const a = i / n * PI * 2; const b = new THREE.Mesh(new THREE.SphereGeometry(0.05, 8, 6), m.cristallo); b.position.set(Math.cos(a) * rr, yy + 0.08, Math.sin(a) * rr); g.add(b); const d = new THREE.Mesh(new THREE.OctahedronGeometry(0.035), m.cristallo); d.position.set(Math.cos(a) * rr, yy - 0.12, Math.sin(a) * rr); g.add(d); }
  }
  g.traverse(o => { o.userData.noRay = true; });
}
function applique(P, uc, y) {
  const m = materialiClub(), ux = P.n[1], uz = -P.n[0], x = P.o[0] + ux * uc + P.n[0] * 0.12, z = P.o[1] + uz * uc + P.n[1] * 0.12;
  const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = Math.atan2(P.n[0], P.n[1]); sala.add(g);
  scatola(0.12, 0.24, 0.04, m.ottone, 0, 0, -0.1, g);
  for (const s of [-1, 1]) { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.3, 6), m.ottone); b.rotation.z = PI / 2 * 0.6 * s; b.position.set(s * 0.12, 0.05, 0); g.add(b); const p = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.1, 0.14, 14, 1, true), m.paralume); p.position.set(s * 0.22, 0.2, 0); g.add(p); }
  g.traverse(o => { o.userData.noRay = true; });
}
function divano(x, z, ry) {
  const m = materialiClub(), g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; sala.add(g);
  scatola(2.2, 0.42, 0.95, m.pelle, 0, 0.21, 0, g); scatola(2.2, 0.5, 0.22, m.pelle, 0, 0.62, -0.38, g);
  for (const s of [-1, 1]) { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.17, 0.95, 16), m.pelle); b.rotation.x = PI / 2; b.position.set(s * 1.05, 0.6, 0); g.add(b); scatola(0.3, 0.45, 0.95, m.pelle, s * 1.05, 0.3, 0, g); }
  for (let i = 0; i < 3; i++) scatola(0.66, 0.14, 0.7, m.pelle, -0.7 + i * 0.7, 0.48, 0.05, g);
  g.traverse(o => { o.userData.noRay = true; });
  MUSEO.cerchi.push([x, z, 1.25, 0, 0]);
}
function poltrona(x, z, ry) {
  const m = materialiClub(), g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; sala.add(g);
  scatola(0.95, 0.42, 0.9, m.pelle, 0, 0.21, 0, g); scatola(0.95, 0.5, 0.2, m.pelle, 0, 0.62, -0.35, g);
  for (const s of [-1, 1]) scatola(0.2, 0.62, 0.9, m.pelle, s * 0.42, 0.31, 0, g);
  g.traverse(o => { o.userData.noRay = true; });
  MUSEO.cerchi.push([x, z, 0.6, 0, 0]);
}
function tavolino(x, z, lampada, fiori) {
  const m = materialiClub(), g = new THREE.Group(); g.position.set(x, 0, z); sala.add(g);
  const t = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.05, 24), m.noce); t.position.y = 0.55; g.add(t);
  const p = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.08, 0.53, 10), m.noce); p.position.y = 0.27; g.add(p);
  if (lampada) { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.06, 0.4, 10), m.ottone); b.position.y = 0.78; g.add(b); const pa = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.22, 0.24, 18, 1, true), m.paralume); pa.position.y = 1.05; g.add(pa); }
  if (fiori) { const v = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.06, 0.22, 12), m.ottone); v.position.set(0.18, 0.69, 0.1); g.add(v); for (let i = 0; i < 12; i++) { const f = new THREE.Mesh(new THREE.SphereGeometry(0.055, 8, 6), m.fiore); f.position.set(0.18 + (hash(i, 1, 3) - 0.5) * 0.28, 0.86 + hash(i, 2, 3) * 0.16, 0.1 + (hash(i, 3, 3) - 0.5) * 0.28); g.add(f); } }
  g.traverse(o => { o.userData.noRay = true; });
  MUSEO.cerchi.push([x, z, 0.45, 0, 0]);
}
function pianta(x, z) {
  const m = materialiClub(), g = new THREE.Group(); g.position.set(x, 0, z); sala.add(g);
  const v = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.22, 0.55, 16), m.vaso); v.position.y = 0.27; g.add(v);
  for (let i = 0; i < 9; i++) { const f = new THREE.Mesh(new THREE.IcosahedronGeometry(0.32, 1), m.foglia); f.position.set((hash(i, 1, 9) - 0.5) * 0.5, 0.9 + hash(i, 2, 9) * 0.9, (hash(i, 3, 9) - 0.5) * 0.5); f.scale.set(1, 1.3, 1); g.add(f); }
  g.traverse(o => { o.userData.noRay = true; });
  MUSEO.cerchi.push([x, z, 0.4, 0, 0]);
}
function tappeto(x, z, w, d, ry = 0) {
  const t = testo(512, 512 * d / w, (g, W, H) => {
    g.fillStyle = '#6b1c16'; g.fillRect(0, 0, W, H); g.strokeStyle = '#c9a45a'; g.lineWidth = 8; g.strokeRect(14, 14, W - 28, H - 28); g.strokeStyle = '#1f2a44'; g.lineWidth = 14; g.strokeRect(34, 34, W - 68, H - 68);
    g.fillStyle = 'rgba(201,164,90,0.35)'; for (let i = 0; i < 40; i++) { g.beginPath(); g.arc(60 + hash(i, 1, 2) * (W - 120), 60 + hash(i, 2, 2) * (H - 120), 8 + hash(i, 3, 2) * 12, 0, PI * 2); g.fill(); }
    g.strokeStyle = '#c9a45a'; g.lineWidth = 5; g.beginPath(); g.ellipse(W / 2, H / 2, W * 0.22, H * 0.22, 0, 0, PI * 2); g.stroke();
  });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshStandardMaterial({ map: t, roughness: 0.95 })); m.rotation.set(-PI / 2, 0, ry); m.position.set(x, 0.008, z); m.userData.noRay = true; sala.add(m);
}
// rotonda: ringhiera d'ottone e intarsio sul pavimento
function rotondaArredi(nome) {
  const p = DATI.posti[nome], m = materialiClub(), R = p.rr + 0.3;
  const ring = new THREE.Mesh(new THREE.TorusGeometry(R, 0.03, 8, 96, PI * 2 - 0.9), m.ottone); ring.rotation.x = PI / 2; ring.rotation.z = Math.atan2(p.verso[1], p.verso[0]) + 0.45; ring.position.set(p.x, 0.95, p.z); ring.userData.noRay = true; sala.add(ring);
  for (let i = 0; i < 24; i++) { const a = Math.atan2(p.verso[1], p.verso[0]) + 0.45 + i / 23 * (PI * 2 - 0.9); const c = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.022, 0.95, 8), m.ottone); c.position.set(p.x + Math.cos(a) * R, 0.475, p.z + Math.sin(a) * R); c.userData.noRay = true; sala.add(c); }
  const intarsio = new THREE.Mesh(new THREE.RingGeometry(p.rr + 0.9, p.rr + 1.15, 96), new THREE.MeshStandardMaterial({ color: 0xd8c9a6, roughness: 0.4 })); intarsio.rotation.x = -PI / 2; intarsio.position.set(p.x, 0.006, p.z); intarsio.userData.noRay = true; sala.add(intarsio);
  const intarsio2 = new THREE.Mesh(new THREE.RingGeometry(p.rr + 1.25, p.rr + 1.32, 96), new THREE.MeshStandardMaterial({ color: 0x2a1407, roughness: 0.4 })); intarsio2.rotation.x = -PI / 2; intarsio2.position.set(p.x, 0.006, p.z); intarsio2.userData.noRay = true; sala.add(intarsio2);
  for (let i = 0; i < 24; i++) MUSEO.cerchi.push([p.x + Math.cos(i / 24 * PI * 2) * R, p.z + Math.sin(i / 24 * PI * 2) * R, 0.05, 0, 0]);
}
// il libro aperto dell'albo d'oro su un leggio di noce (come nella tavola)
function libroAlbo(x, z, ry) {
  const m = materialiClub(), g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; sala.add(g);
  scatola(0.5, 0.95, 0.4, m.noce, 0, 0.475, 0, g); const piano2 = scatola(0.8, 0.06, 0.6, m.noce, 0, 1.0, 0, g); piano2.rotation.x = -0.3;
  const pag = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 0.48), MT(700, 480, (gg, W, H) => {
    gg.fillStyle = '#f3ead2'; gg.fillRect(0, 0, W, H); gg.fillStyle = '#c7b991'; gg.fillRect(W / 2 - 2, 0, 4, H);
    gg.fillStyle = '#6b4e1a'; gg.textAlign = 'center'; gg.font = '600 40px "Source Serif 4"'; gg.fillText('ALBO', W * 0.25, H * 0.42); gg.fillText('D\'ORO', W * 0.25, H * 0.55);
    gg.font = '500 26px "Source Serif 4"'; ['CAMPIONI', 'DEL MONDO', '1950 – 1960'].forEach((t, i) => gg.fillText(t, W * 0.75, H * (0.38 + i * 0.1)));
  }, 1)); pag.position.set(0, 1.04, 0.02); pag.rotation.set(-PI / 2 + 0.3, 0, 0); g.add(pag);
  g.traverse(o => { o.userData.noRay = true; });
  MUSEO.cerchi.push([x, z, 0.45, 0, 0]);
}
// finestre ad arco sulle testate: telaio bianco, vetro, il giardino fuori
function finestraArco(x, zc, verso) {
  const m = materialiClub(), g = new THREE.Group(); g.position.set(x, 0, zc); g.rotation.y = verso > 0 ? PI / 2 : -PI / 2; sala.add(g);
  const w = 2.4, y0 = 1.0, yr = 4.4, f = 1.2, mT = new THREE.MeshStandardMaterial({ color: 0xeeeae2, roughness: 0.5 });
  const r = (w * w / 4 + f * f) / (2 * f), yc = yr + f - r;
  const forma = new THREE.Shape(); forma.moveTo(-w / 2, y0); forma.lineTo(w / 2, y0); forma.lineTo(w / 2, yr); forma.absarc(0, yc, r, Math.asin((yr - yc) / r), PI - Math.asin((yr - yc) / r), false); forma.lineTo(-w / 2, y0);
  const vetro = new THREE.Mesh(new THREE.ShapeGeometry(forma, 24), m.vetro); vetro.position.z = -0.02; vetro.renderOrder = 3; g.add(vetro);
  for (const xx of [-w / 2, -w / 6, w / 6, w / 2]) scatola(0.07, yr - y0, 0.08, mT, xx, (y0 + yr) / 2, 0, g);
  for (const yy of [y0, y0 + 1.15, y0 + 2.3, yr]) scatola(w, 0.07, 0.08, mT, 0, yy, 0, g);
  const pts = []; for (let i = 0; i <= 24; i++) { const a = Math.asin((yr - yc) / r) + (PI - 2 * Math.asin((yr - yc) / r)) * i / 24; pts.push(new THREE.Vector3(Math.cos(a) * r, yc + Math.sin(a) * r, 0)); }
  const arco = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 32, 0.05, 6), mT); g.add(arco);
  scatola(w + 0.3, 0.1, 0.35, mT, 0, y0 - 0.05, 0.12, g);   // davanzale
  g.traverse(o => { o.userData.noRay = true; });
}
function extraPionieri(k) {
  const D = DATI.dim[1], S = DATI.sale[k], x0 = S[0], N = DATI.nicchia, xn = DATI.xn;
  const Nw = { k, o: [x0, 0], n: [0, 1] }, Sw = { k, o: [S[1], D], n: [0, -1] };
  // boiserie sulle pareti lunghe (fuori dalle nicchie)
  const tagli = xn.map(c => [c - N.w / 2, c + N.w / 2]);
  let a = 0; for (const [b0, b1] of tagli) { boiserie(Nw, a + 0.1, b0 - 0.1, 0, 5.6); a = b1; } boiserie(Nw, a + 0.1, 39.9, 0, 5.6);
  a = 0; for (const [b0, b1] of tagli.map(([p, q]) => [40 - q, 40 - p]).sort((p, q) => p[0] - q[0])) { boiserie(Sw, a + 0.1, b0 - 0.1, 0, 5.6); a = b1; } boiserie(Sw, a + 0.1, 39.9, 0, 5.6);
  // fondo delle nicchie: targa, foto (dove ci sono) — P = fondo della nicchia
  const fondoN = c => ({ k, o: [x0 + c - N.w / 2, -N.prof], n: [0, 1] }), fondoS = c => ({ k, o: [x0 + c + N.w / 2, D + N.prof], n: [0, -1] });
  const T = [
    [['ALFA ROMEO', '1950 · 1951'], ['FERRARI', '1951'], ['FERRARI', '1952 · 1953'], ['MASERATI', '1953'], ['SILVERSTONE', '13 MAGGIO 1950']],
    [['MERCEDES-BENZ', '1954 · 1955'], ['MASERATI', '1954 – 1957'], ['LANCIA-FERRARI', '1956'], ['VANWALL', '1957 · 1958'], ['JUAN MANUEL FANGIO', '1951 – 1957']],
    [['COOPER', '1959'], ['COOPER', '1958'], ['B.R.M.', '1959'], ['FERRARI', '1958'], ['COOPER', '1960']]][k];
  const foto = [
    [null, null, null, F('foto_maserati.webp', 1.5, 'La squadra Maserati · Aintree 1957'), null],
    [null, null, null, F('foto_vanwall_moss.webp', 1.26, 'Stirling Moss, Vanwall · Zandvoort 1958'), null],
    [null, F('foto_cooper_moss.webp', 1.5, 'Moss, Cooper della Rob Walker · Zandvoort 1959'), F('foto_brm.webp', 1.5, 'La BRM V16 (Type 15) · Goodwood 2014'), null, null]][k];
  // nicchie: N1, N2 (nord), S1, S2 (sud); il quinto elemento è la rotonda
  const nic = [[fondoN(xn[0]), 0], [fondoN(xn[1]), 1], [fondoS(xn[0]), 2], [fondoS(xn[1]), 3]];
  for (const [P, j] of nic) {
    targa(P, N.w / 2, 4.85, 2.1, T[j + 1][0], T[j + 1][1]);
    const f = foto[j + 1];
    if (f) fotoOro(P, f, N.w / 2 + (j % 2 ? 1.9 : -1.9), 3.0, 1.0);
  }
  // le nicchie «a tema» (senza vettura) nelle sale 1 e 2
  if (k === 0) nicchiaTema(fondoS(xn[1]), N.w / 2, 'Silverstone, 13 maggio 1950', 'Il primo Gran Premio del mondiale di Formula 1: vince Nino Farina con l\'Alfa Romeo 158.', F('foto_alfa.webp', 1.43, 'Nino Farina con l\'Alfa Romeo 158'));
  if (k === 1) nicchiaTema(fondoS(xn[1]), N.w / 2, 'Juan Manuel Fangio', 'Cinque volte campione del mondo (1951, 1954, 1955, 1956, 1957) con quattro squadre: Alfa Romeo, Maserati, Mercedes e Ferrari.', F('foto_fangio_neubauer.webp', 1.28, 'Fangio e Alfred Neubauer · Zandvoort 1955'));
  // foto tra le nicchie (cornice d'oro), ai lati dell'applique centrale
  const fra = [[F('foto_alfetta.webp', 1.77, 'L\'Alfa Romeo 158 «Alfetta»'), null], [F('foto_w196.webp', 1.54, 'Fangio, Mercedes W196 · Nürburgring 1954'), F('foto_vw5.webp', 1.34, 'La Vanwall VW5 a Donington')], [null, null]][k];
  if (fra[0]) fotoOro(Nw, fra[0], 15.0, 3.4, 1.6);
  if (fra[1]) fotoOro(Sw, fra[1], 15.0, 3.4, 1.6);
  // applique tra le nicchie, lampadari, arredi
  for (const u of [2.5, 20.0, 37.5]) { applique(Nw, u, 3.3); applique(Sw, 40 - u, 3.3); }
  lampadario(x0 + 20, D / 2, DATI.soffitti[0] - 2.2, true); lampadario(x0 + 7, D / 2, DATI.soffitti[0] - 2.0, false); lampadario(x0 + 33, D / 2, DATI.soffitti[0] - 2.0, false);
  rotondaArredi('P' + k + '_R');
  // salottini: davanti alle pareti di testa e tra le nicchie (fuori dal corridoio centrale)
  // v2: salotti, vetrine e paletti sono nell'arredo cotto (Blender); qui restano i tappeti sotto i salotti
  { const ry = Math.atan2(16.6, 8.4), fx = Math.sin(ry) * 0.6, fz = Math.cos(ry) * 0.6; tappeto(x0 + 3.4 + fx, 3.6 + fz, 3.8, 2.8, ry); tappeto(x0 + 36.6 - fx, D - 3.6 - fz, 3.8, 2.8, ry); }
  if (k === 2) { alboOro(); libroAlbo(x0 + 26.5, D / 2, -PI / 2); }
  // testate: finestre, scritte, inviti verso le altre sale
  if (k === 0) {
    for (const zc of [4.6, 19.4]) finestraArco(0.02, zc, 1);
    const O = { k, o: [0, D], n: [1, 0] };
    suParete(O, 5.4, 1.1, 12.0, 6.35, MT(1500, 306, (g, W, H) => { g.fillStyle = '#e8d3a0'; g.textAlign = 'center'; g.font = '600 ' + Math.round(H * 0.42) + 'px "Source Serif 4"'; g.letterSpacing = '8px'; g.fillText('SALA D\'ONORE', W / 2, H * 0.48); g.font = 'italic ' + Math.round(H * 0.24) + 'px "Source Serif 4"'; g.letterSpacing = '2px'; g.fillText('I pionieri della Formula 1 · 1950 – 1960', W / 2, H * 0.86); }, 1), 0.012);
  }
  const invito = (P, uc, sopra, titolo, sotto) => suParete(P, 4.8, 3.0, uc, 3.0, MT(1100, 688, (g, W, H) => {
    g.fillStyle = '#2b160a'; g.fillRect(0, 0, W, H); g.strokeStyle = '#b8923f'; g.lineWidth = 6; g.strokeRect(14, 14, W - 28, H - 28);
    g.fillStyle = '#c8a24e'; g.textAlign = 'center'; g.font = '600 ' + Math.round(H * 0.08) + 'px "Source Serif 4"'; g.letterSpacing = '6px'; g.fillText(sopra, W / 2, H * 0.22); g.letterSpacing = '0px';
    g.fillStyle = '#f0dfae'; g.font = '600 ' + Math.round(H * 0.15) + 'px "Source Serif 4"'; g.fillText(titolo, W / 2, H * 0.46);
    g.font = 'italic ' + Math.round(H * 0.07) + 'px "Source Serif 4"'; a_capo(g, sotto, W / 2, H * 0.66, W * 0.84, H * 0.09);
  }, 1), 0.012);
  if (k < 2) { const P = { k, o: [S[1], 0], n: [-1, 0] }; invito(P, 4.2, 'SALA ' + (k + 2) + ' →', k === 0 ? '1954 – 1957' : '1958 – 1960', k === 0 ? 'Mercedes, Maserati, Lancia-Ferrari e Vanwall: gli anni di Fangio.' : 'Il motore dietro il pilota: Cooper, BRM e il primo mondiale costruttori.'); invito(P, D - 4.2, 'SALA ' + (k + 2) + ' →', k === 0 ? '1954 – 1957' : '1958 – 1960', k === 0 ? 'Quattro titoli di Fangio in quattro anni.' : 'In fondo, l\'albo d\'oro dei campioni.'); }
  if (k > 0) { const P = { k, o: [x0, D], n: [1, 0] }; invito(P, 4.2, '← SALA ' + k, k === 1 ? '1950 – 1953' : '1954 – 1957', k === 1 ? 'Alfa Romeo e Ferrari: Farina, Fangio, Ascari.' : 'Gli anni di Fangio.'); invito(P, D - 4.2, '← SALA ' + k, k === 1 ? '1950 – 1953' : '1954 – 1957', k === 1 ? 'L\'ascensore è in fondo alla prima sala.' : 'Mercedes, Maserati, Lancia-Ferrari, Vanwall.'); }
}
// l'albo d'oro (parete di fondo della sala 3, tra le due finestre): boiserie con le lettere dorate, la credenza e la coppa
function alboOro() {
  const X = DATI.dim[0], D = DATI.dim[1], P = { k: 2, o: [X, 0], n: [-1, 0] };
  for (const zc of [4.6, 19.4]) finestraArco(X - 0.02, zc, -1);
  const righe = [['1950', 'Giuseppe Farina', 'Alfa Romeo', ''], ['1951', 'Juan Manuel Fangio', 'Alfa Romeo', ''], ['1952', 'Alberto Ascari', 'Ferrari', ''], ['1953', 'Alberto Ascari', 'Ferrari', ''],
    ['1954', 'Juan Manuel Fangio', 'Maserati · Mercedes', ''], ['1955', 'Juan Manuel Fangio', 'Mercedes', ''], ['1956', 'Juan Manuel Fangio', 'Lancia-Ferrari', ''], ['1957', 'Juan Manuel Fangio', 'Maserati', ''],
    ['1958', 'Mike Hawthorn', 'Ferrari', 'Vanwall'], ['1959', 'Jack Brabham', 'Cooper', 'Cooper-Climax'], ['1960', 'Jack Brabham', 'Cooper', 'Cooper-Climax']];
  suParete(P, 7.6, 5.3, D / 2, 3.65, MT(1400, 976, (g, W, H) => {
    g.fillStyle = '#2a1408'; g.fillRect(0, 0, W, H); g.strokeStyle = '#b8923f'; g.lineWidth = 8; g.strokeRect(18, 18, W - 36, H - 36); g.lineWidth = 2; g.strokeRect(34, 34, W - 68, H - 68);
    g.fillStyle = '#e2c27a'; g.textAlign = 'center'; g.font = '600 ' + Math.round(H * 0.07) + 'px "Source Serif 4"'; g.letterSpacing = '8px'; g.fillText('ALBO D\'ORO', W / 2, H * 0.12); g.letterSpacing = '0px';
    g.font = 'italic ' + Math.round(H * 0.032) + 'px "Source Serif 4"'; g.fillText('Campioni del mondo piloti e, dal 1958, costruttori', W / 2, H * 0.175);
    alloroP(g, W / 2, H * 0.1, H * 0.16);
    g.textAlign = 'left'; g.font = '600 ' + Math.round(H * 0.034) + 'px "Source Serif 4"';
    g.fillStyle = '#b8923f'; g.fillText('ANNO', W * 0.08, H * 0.24); g.fillText('PILOTA', W * 0.2, H * 0.24); g.fillText('SQUADRA', W * 0.52, H * 0.24); g.fillText('COSTRUTTORI', W * 0.76, H * 0.24);
    righe.forEach(([a, p, v, c], i) => { const y = H * (0.31 + i * 0.062); g.fillStyle = '#e8cf8e'; g.font = '600 ' + Math.round(H * 0.04) + 'px "Source Serif 4"'; g.fillText(a, W * 0.08, y); g.fillStyle = '#f0e2bc'; g.font = '500 ' + Math.round(H * 0.037) + 'px "Source Serif 4"'; g.fillText(p, W * 0.2, y); g.fillText(v, W * 0.52, y); g.fillText(c, W * 0.76, y); g.strokeStyle = 'rgba(184,146,63,0.35)'; g.lineWidth = 1; g.beginPath(); g.moveTo(W * 0.07, y + H * 0.018); g.lineTo(W * 0.93, y + H * 0.018); g.stroke(); });
  }, 1), 0.012);
  const m = materialiClub();
  scatola(0.55, 0.85, 3.4, m.noce, X - 0.3, 0.425, D / 2).userData.noRay = true;
  const c1 = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.08, 0.3, 20), m.ottone); c1.position.set(X - 0.3, 1.0, D / 2); sala.add(c1);
  const c2 = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.12, 0.2, 14), m.ottone); c2.position.set(X - 0.3, 0.95 - 0.12, D / 2); sala.add(c2);
  for (const s of [-1, 1]) { const ma = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.018, 6, 16, PI), m.ottone); ma.position.set(X - 0.3, 1.05, D / 2 + s * 0.2); ma.rotation.set(0, 0, s * PI / 2); sala.add(ma); }
  for (const zz of [D / 2 - 1.3, D / 2 + 1.3]) { const v = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.08, 0.3, 12), m.fiore); v.position.set(X - 0.3, 1.0, zz); sala.add(v); for (let i = 0; i < 10; i++) { const f = new THREE.Mesh(new THREE.SphereGeometry(0.07, 8, 6), m.fiore); f.position.set(X - 0.3 + (hash(i, 1, 7) - 0.5) * 0.3, 1.2 + hash(i, 2, 7) * 0.2, zz + (hash(i, 3, 7) - 0.5) * 0.3); sala.add(f); } }
  MUSEO.cerchi.push([X - 0.3, D / 2, 1.8, 0, 0]);
}
function alloroP(g, cx, cy, h) {
  g.save(); g.fillStyle = '#c8a24e';
  for (const s of [-1, 1]) for (let i = 0; i < 7; i++) { const a = PI / 2 + s * (0.5 + i * 0.22), x = cx + s * h * 2.4 + Math.cos(a) * h * 0.3, y = cy + Math.sin(a) * h * 0.3; g.beginPath(); g.ellipse(x, y, h * 0.03, h * 0.075, a + s * 0.6, 0, PI * 2); g.fill(); }
  g.restore();
}
// ------------------------------------------------------------------ il pozzo di vetro dell'ascensore con la cornice d'ottone (sala 1, lato ovest)
function pozzoPionieri() {
  const m = materialiClub(), P = DATI.pozzo, H = DATI.soffitti[0], g = new THREE.Group(); sala.add(g);
  const mV = new THREE.MeshPhysicalMaterial({ color: 0xe8efe8, roughness: 0.05, transparent: true, opacity: 0.12, depthWrite: false, side: THREE.DoubleSide });
  const cx = (P.x0 + P.x1) / 2, cz = (P.z0 + P.z1) / 2, w = P.x1 - P.x0, d = P.z1 - P.z0;
  const vetro = (W, Hh, x, y, z, ry) => { const v = piano(W, Hh, mV, x, y, z, ry, 0, g); v.renderOrder = 3; };
  vetro(w, H, cx, H / 2, P.z0, 0); vetro(w, H, cx, H / 2, P.z1, 0);
  const pw = DATI.porta.w + 0.12, a = (d - pw) / 2;
  vetro(a, H, P.x1, H / 2, P.z0 + a / 2, PI / 2); vetro(a, H, P.x1, H / 2, P.z1 - a / 2, PI / 2); vetro(pw, H - 2.5, P.x1, 2.5 + (H - 2.5) / 2, cz, PI / 2);
  for (const [x, z] of [[P.x0, P.z0], [P.x1, P.z0], [P.x0, P.z1], [P.x1, P.z1], [P.x1, cz - pw / 2], [P.x1, cz + pw / 2]]) scatola(0.09, H, 0.09, m.ottone, x, H / 2, z, g);
  for (const y of [0.05, 2.5, 5.0, H - 0.05]) { scatola(w, 0.08, 0.08, m.ottone, cx, y, P.z0, g); scatola(w, 0.08, 0.08, m.ottone, cx, y, P.z1, g); scatola(0.08, 0.08, d, m.ottone, P.x1, y, cz, g); }
  // la scritta F1 con l'alloro inciso sul vetro (come nella tavola)
  for (const zz of [P.z0 + a / 2, P.z1 - a / 2]) { const t = piano(0.8, 0.8, MT(400, 400, (gg, W, Hh) => { gg.strokeStyle = 'rgba(230,200,120,0.75)'; gg.lineWidth = 6; gg.beginPath(); gg.arc(W / 2, Hh / 2, W * 0.38, 0.4, PI - 0.4, false); gg.stroke(); gg.fillStyle = 'rgba(230,200,120,0.8)'; gg.textAlign = 'center'; gg.font = '600 120px "Source Serif 4"'; gg.fillText('F1', W / 2, Hh * 0.62); }, 1), P.x1 + 0.02, 1.6, zz, PI / 2, 0, g); t.renderOrder = 4; }
  const buio = new THREE.MeshBasicMaterial({ color: 0x0d0d0d, side: THREE.DoubleSide });
  scatola(w, 8, 0.05, buio, cx, -4.02, P.z0, g); scatola(w, 8, 0.05, buio, cx, -4.02, P.z1, g); scatola(0.05, 8, d, buio, P.x0, -4.02, cz, g); scatola(0.05, 8, d, buio, P.x1, -4.02, cz, g);
  const pg = new THREE.Group(); pg.position.set(P.x1 + 0.03, 0, cz); pg.rotation.y = PI / 2; g.add(pg);
  piano(0.36, 0.18, creaDisplay(), 0, 2.72, 0.02, 0, 0, pg);
  g.traverse(o => { o.userData.noRay = true; });
}
// ------------------------------------------------------------------ fuori dalle finestre: il giardino all'inglese
function giardino() {
  const X = DATI.dim[0], D = DATI.dim[1];
  const cielo = cnv(1024, 512), gc = cielo.getContext('2d'), gr = gc.createLinearGradient(0, 0, 0, 512);
  gr.addColorStop(0, '#7ea4cf'); gr.addColorStop(0.55, '#c3d6e8'); gr.addColorStop(1, '#eef1ea'); gc.fillStyle = gr; gc.fillRect(0, 0, 1024, 512);
  for (let i = 0; i < 100; i++) { const x = Math.random() * 1024, y = 40 + Math.random() * 180, r = 10 + Math.random() * 26, gg = gc.createRadialGradient(x, y, 0, x, y, r); gg.addColorStop(0, 'rgba(255,255,255,0.5)'); gg.addColorStop(1, 'rgba(255,255,255,0)'); gc.fillStyle = gg; gc.beginPath(); gc.ellipse(x, y, r * 2.2, r * 0.6, 0, 0, PI * 2); gc.fill(); }
  const ct = new THREE.CanvasTexture(cielo); ct.colorSpace = THREE.SRGBColorSpace;
  const cupola = new THREE.Mesh(new THREE.SphereGeometry(900, 32, 16), new THREE.MeshBasicMaterial({ map: ct, side: THREE.BackSide, depthWrite: false, fog: false })); cupola.position.set(X / 2, -60, D / 2); esterno.add(cupola);
  const prato = new THREE.Mesh(new THREE.PlaneGeometry(1200, 1200), new THREE.MeshBasicMaterial({ color: 0x5f7d3e })); prato.rotation.x = -PI / 2; prato.position.set(X / 2, -0.05, D / 2); esterno.add(prato);
  const chioma = new THREE.IcosahedronGeometry(1, 2), mC = new THREE.MeshBasicMaterial({ color: 0x4f6b35 }), mC2 = new THREE.MeshBasicMaterial({ color: 0x3f5a2a }), mT = new THREE.MeshBasicMaterial({ color: 0x5e5244 });
  for (const xx of [-24, -38, X + 24, X + 38]) for (let z = -40; z < D + 40; z += 8) {
    const h = 8 + Math.random() * 4, x = xx + (Math.random() - 0.5) * 4;
    const t = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.3, h * 0.5, 6), mT); t.position.set(x, h * 0.25, z); esterno.add(t);
    for (let k = 0; k < 3; k++) { const c = new THREE.Mesh(chioma, k % 2 ? mC : mC2); c.scale.set(3 + Math.random(), 2.6 + Math.random(), 3 + Math.random()); c.position.set(x + (Math.random() - 0.5) * 2, h * 0.65 + Math.random() * 1.5, z + (Math.random() - 0.5) * 2); esterno.add(c); }
  }
  esterno.traverse(o => { o.userData.noRay = true; });
}

// ------------------------------------------------------------------ v2: gli stendardi di velluto (arredo cotto). Numeri da Wikipedia inglese.
const STENDARDI_P = {
  stendardo_L0a: ['1950', 'IL PRIMO GRAN PREMIO DEL MONDIALE', ['Silverstone', '13 maggio 1950', 'vince Giuseppe Farina', 'Alfa Romeo 158']],
  stendardo_L0b: ['2', "TITOLI PILOTI DELL'ALFETTA", ['Farina 1950', 'con la 158', 'Fangio 1951', 'con la 159']],
  stendardo_L1a: ['5', 'TITOLI DI FANGIO', ['1951 · 1954', '1955 · 1956', '1957', '24 vittorie']],
  stendardo_L1b: ['1958', 'IL PRIMO TITOLO COSTRUTTORI', ['Vanwall', 'tre vittorie di Moss', 'e tre di Brooks']],
  stendardo_L2a: ['2', 'TITOLI DELLA COOPER-CLIMAX', ['1959 · 1960', 'Jack Brabham', 'campione del mondo', 'il motore dietro']],
  stendardo_L2b: ['11', 'CAMPIONATI DAL 1950 AL 1960', ['cinque campioni:', 'Farina, Fangio,', 'Ascari, Hawthorn', 'e Brabham']],
};
function disegnoPionieri(nome) {
  const v = STENDARDI_P[nome.replace(/^T_/, '')]; if (!v) return null;
  const [num, tit, righe] = v;
  const t = testo(600, 1120, (g, W, H) => {
    const gr = g.createLinearGradient(0, 0, W, 0); gr.addColorStop(0, '#4a0f0b'); gr.addColorStop(0.5, '#6e1812'); gr.addColorStop(1, '#4a0f0b');
    g.fillStyle = gr; g.fillRect(0, 0, W, H);
    g.strokeStyle = ORO_P; g.lineWidth = 8; g.strokeRect(22, 22, W - 44, H - 44); g.lineWidth = 2; g.strokeRect(40, 40, W - 80, H - 80);
    g.fillStyle = ORO_P; g.textAlign = 'center';
    g.font = '600 ' + (num.length > 2 ? 170 : 230) + 'px "Source Serif 4"'; g.fillText(num, W / 2, 300);
    g.font = '600 44px "Source Serif 4"'; g.fillStyle = '#ecd9a6';
    const parole = tit.split(' '); let riga = '', y = 400;
    for (const p of parole) { const prova = riga ? riga + ' ' + p : p; if (g.measureText(prova).width > W - 120 && riga) { g.fillText(riga, W / 2, y); y += 52; riga = p; } else riga = prova; }
    g.fillText(riga, W / 2, y);
    g.fillStyle = ORO_P; g.fillRect(W / 2 - 60, y + 34, 120, 3);
    g.font = 'italic 40px "Source Serif 4"'; g.fillStyle = '#f3e7c6'; righe.forEach((r, i) => g.fillText(r, W / 2, y + 110 + i * 56));
    g.font = '600 26px "Source Serif 4"'; g.fillStyle = ORO_P; g.letterSpacing = '6px'; g.fillText('I PIONIERI · 1950 – 1960', W / 2, H - 76); g.letterSpacing = '0px';
  });
  t.flipY = false; return t;
}
