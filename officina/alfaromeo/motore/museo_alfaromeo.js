// =================================================================== MUSEO ALFA ROMEO v1 (tavola 2 di Luca, 19/12/2026)
// Una sala grande crema e rosso Alfa con l'ottone, molto luminosa, foto in bianco e nero alle pareti.
// Lato nord: la squadra ufficiale 1979-1985 (logo del 1982). Lato sud: il nome Alfa Romeo sulle Sauber 2019-2023 (logo del 2015).
// Al centro le due isole: la 158 campione 1950 e la 159 campione 1951. Ascensore di vetro sulla testata ovest.
// Dati: Wikipedia inglese (schede delle vetture) e arrivi Jolpica-F1. Le vetture senza modello 3D hanno il pannello con i dati veri:
// quando arriva il modello basta cambiare glb: null in glb: '<nome>' (file auto_<nome>.glb).
const PI = Math.PI;
const ROSSO_A = '#9e1b20', ROSSO_AS = '#6e1014', OTTONE_A = '#b8924a', CREMA_A = '#f1e6cf';
const MOD = {
  // modelli 3D: [pagina, autore, nota, licenza, nome]. Origine dubbia: solo per il museo, mai nel gioco (regola di Luca del 12/12/2026)
  a177: ['https://fongugp4.blogspot.com/p/f1-pre-1980s.html', 'Kerleyf1 (base di btone, vetture aggiunte da Kanino)', 'stagione «F1 1979» v2.0 per Grand Prix 4', 'uso privato', 'Alfa Romeo 177'],
  a179: ['https://fongugp4.blogspot.com/p/f1-pre-1980s.html', 'Kerleyf1 (base di btone, vetture aggiunte da Kanino)', 'stagione «F1 1979» v2.0 per Grand Prix 4', 'uso privato', 'Alfa Romeo 179'],
  a182: ['https://www.assettoworld.com', 'autore indicato nel mod (non verificato)', 'mod per Assetto Corsa «F1 1982 Alfa Romeo 182» scaricato da assettoworld.com', 'uso privato', 'Alfa Romeo 182'],
  a183t: ['https://www.assettoworld.com', 'autore indicato nel mod (non verificato)', 'mod per Assetto Corsa «Alfa Romeo 183T» scaricato da assettoworld.com', 'uso privato', 'Alfa Romeo 183T'],
  a184t: ['https://www.assettoworld.com', 'autore indicato nel mod (non verificato)', 'mod per Assetto Corsa «Alfa Romeo 184T» scaricato da assettoworld.com', 'uso privato', 'Alfa Romeo 184T']
};
const FOTO_CREDITI = [
  ['L\'Alfa Romeo 158 del 1950', 'David Merrett, Wikimedia Commons, CC BY 4.0'],
  ['Luigi Fagioli, Alfa Romeo 159 · GP di Francia, 1° luglio 1951', 'fotografo sconosciuto, Wikimedia Commons, pubblico dominio'],
  ['Bruno Giacomelli, Alfa Romeo 177 · Zolder, maggio 1979', 'Ladislaus Hoffner, Wikimedia Commons, CC BY-SA 4.0'],
  ['Alfa Romeo 179, n. 23 di Bruno Giacomelli', 'Rugars2, Wikimedia Commons, CC BY-SA 3.0'],
  ['Alfa Romeo 182', 'Andrew Basterfield, Wikimedia Commons, CC BY-SA 2.0'],
  ['Alfa Romeo 183T · Goodwood Festival of Speed 2012', 'Nic Redhead, Wikimedia Commons, CC BY-SA 2.0'],
  ['Eddie Cheever, Alfa Romeo 184T · GP di Dallas 1984', 'twm1340, Wikimedia Commons, CC BY-SA 2.0'],
  ['Eddie Cheever, Alfa Romeo 185T · GP d\'Europa 1985', 'Jerry Lewis-Evans, Wikimedia Commons, CC BY-SA 2.0'],
  ['Antonio Giovinazzi, Alfa Romeo C38 · GP d\'Austria 2019', 'Lukas Raich, Wikimedia Commons, CC BY-SA 4.0'],
  ['Kimi Räikkönen, Alfa Romeo C39 · test 2020', 'Alberto-g-rovi, Wikimedia Commons, CC BY 3.0'],
  ['Kimi Räikkönen, Alfa Romeo C41 · GP d\'Austria 2021', 'Lukas Raich, Wikimedia Commons, CC BY-SA 4.0'],
  ['Valtteri Bottas, Alfa Romeo C42 · GP dell\'Emilia-Romagna 2022', 'Wastrick, Wikimedia Commons, CC BY-SA 4.0'],
  ['Valtteri Bottas, Alfa Romeo C43 · GP d\'Italia 2023', 'Eustace Bagge, Wikimedia Commons, CC BY-SA 4.0'],
  ['Loghi Alfa Romeo del 1950, 1982 e 2015', 'dall\'immagine dei loghi storici fornita da Luca']
];
const F = (file, ar, dida) => ({ file, ar, dida });
const pann = (titolo, etichetta, leggio, kicker, html, grande, riga, righe, colore) => ({ titolo, etichetta, leggio, kicker, html, colore,
  disegna(g) {
    g.fillStyle = '#1b1b1b'; let fs = 150; g.font = '700 ' + fs + 'px "Barlow Condensed"'; while (g.measureText(grande).width > 860 && fs > 70) { fs -= 6; g.font = '700 ' + fs + 'px "Barlow Condensed"'; }
    g.fillText(grande, 66, 370);
    g.font = '600 66px "Barlow Condensed"'; const y = a_capo(g, riga, 70, 480, 860, 72);
    g.font = '500 46px "Barlow"'; righe.forEach((r, i) => g.fillText(r, 76, Math.max(640, y + 70) + i * 64));
  } });
const W_ = 'Wikipedia inglese', J_ = 'arrivi Jolpica-F1';
const fonte = (voce, j) => '<p class="fonte">' + W_ + ' «' + voce + '»' + (j ? '; ' + J_ + ' ' + j : '') + '.</p>';
const dl = righe => '<dl>' + righe.map(([a, b]) => '<dt>' + a + '</dt><dd>' + b + '</dd>').join('') + '</dl>';

const COLLEZIONE = [
  // ================= ISOLE: l'Alfetta campione del mondo
  { posto: 'I1', glb: null, scheda: Object.assign(pann('Alfa Romeo 158 «Alfetta» · 1950', 'Campione del mondo 1950', ['Giuseppe Farina', '6 GP, 6 vittorie', '1950'], 'Alfa Romeo 158 · 1950',
    dl([['Progetto', 'Gioachino Colombo, con Alberto Massimino'], ['Motore', '8 cilindri in linea, 1,5 litri, con compressore'], ['Mondiale 1950', '6 Gran Premi, 6 vittorie: Farina (Gran Bretagna, Svizzera, Italia) e Fangio (Monaco, Belgio, Francia)'], ['Titolo piloti', 'Giuseppe «Nino» Farina']]) +
    '<p class="nota">Nata nel 1938 come vetturetta, vince il primo Gran Premio della storia del mondiale, a Silverstone il 13 maggio 1950, con Farina.</p>' + fonte('Alfa Romeo 158/159 Alfetta', '1950'),
    '158', 'Il primo mondiale: Farina 1950', ['6 Gran Premi, 6 vittorie', 'Silverstone, 13 maggio 1950'], ROSSO_A), { campione: 'CAMPIONE 1950' }) },
  { posto: 'I2', glb: null, scheda: Object.assign(pann('Alfa Romeo 159 «Alfetta» · 1951', 'Campione del mondo 1951', ['Juan Manuel Fangio', '7 GP, 4 vittorie', '1951'], 'Alfa Romeo 159 · 1951',
    dl([['Progetto', 'reparto corse Alfa Romeo, sviluppo della 158'], ['Novità', 'retrotreno De Dion'], ['Mondiale 1951', '7 Gran Premi, 4 vittorie: Fangio (Svizzera, Spagna), Farina (Belgio), Fangio e Fagioli insieme in Francia'], ['Titolo piloti', 'Juan Manuel Fangio']]) +
    '<p class="nota">L\'ultima evoluzione dell\'Alfetta. Con la 158 fa 10 vittorie in 13 Gran Premi del mondiale; a fine 1951 l\'Alfa Romeo si ritira.</p>' + fonte('Alfa Romeo 158/159 Alfetta', '1951'),
    '159', 'Fangio campione 1951', ['7 Gran Premi, 4 vittorie', 'L\'ultima Alfetta'], ROSSO_A), { campione: 'CAMPIONE 1951' }) },
  // ================= LATO NORD: la squadra ufficiale 1979-1985
  { posto: 'N0', glb: 'a177', metal: 0.35, scheda: pann('Alfa Romeo 177 · 1979', 'Il ritorno della squadra', ['Bruno Giacomelli', 'Vittorio Brambilla', '1979'], 'Alfa Romeo 177 · 1979',
    dl([['Progetto', 'Carlo Chiti e Robert Choulet'], ['Motore', 'Alfa Romeo 115-12, 12 cilindri contrapposti, 3 litri'], ['Debutto', 'GP del Belgio 1979, con Bruno Giacomelli'], ['In gara', '3 Gran Premi, nessun punto']]) +
    '<p class="nota">Con la 177 l\'Alfa Romeo torna nel mondiale come squadra, ventotto anni dopo l\'Alfetta.</p>' + fonte('Alfa Romeo 177'),
    '177', 'Il ritorno dopo 28 anni', ['3 Gran Premi nel 1979', 'Progetto di Carlo Chiti'], ROSSO_A) },
  { posto: 'N1', glb: 'a179', metal: 0.35, scheda: pann('Alfa Romeo 179 · 1979-1982', 'Una pole e un podio', ['Bruno Giacomelli', '63 Gran Premi', '1979-1982'], 'Alfa Romeo 179 · 1979-1982',
    dl([['Progetto', 'Carlo Chiti e Robert Choulet'], ['Motore', 'Alfa Romeo 1260, V12 a 60°, 3 litri'], ['In gara', '63 Gran Premi (versioni 179, 179B, 179C, 179D), 1 pole'], ['Pole', 'Bruno Giacomelli, GP degli Stati Uniti 1980'], ['Podio', 'Giacomelli 3° al GP di Caesars Palace 1981'], ['Piloti', 'Giacomelli, Brambilla, Depailler, de Cesaris, Andretti']]) +
    fonte('Alfa Romeo 179', '1980-1981'),
    '179', 'Giacomelli in pole nel 1980', ['63 Gran Premi', '3° a Las Vegas nel 1981'], ROSSO_A) },
  { posto: 'N2', glb: 'a182', metal: 0.35, scheda: pann('Alfa Romeo 182 · 1982', 'Telaio in fibra di carbonio', ['Andrea de Cesaris', 'Bruno Giacomelli', '1982'], 'Alfa Romeo 182 · 1982',
    dl([['Progetto', 'Gérard Ducarouge (direttore tecnico) e Mario Tollentino'], ['Telaio', 'monoscocca in fibra di carbonio'], ['Motore', 'Alfa Romeo 1260, V12 a 60°, 3 litri'], ['In gara', '15 Gran Premi, 1 pole'], ['Pole', 'Andrea de Cesaris, GP degli Stati Uniti Ovest 1982'], ['Podio', 'de Cesaris 3° a Monaco 1982']]) +
    fonte('Alfa Romeo 182', '1982'),
    '182', 'De Cesaris in pole a Long Beach', ['15 Gran Premi', '3° a Monaco nel 1982'], ROSSO_A) },
  { posto: 'N3', glb: 'a183t', metal: 0.35, scheda: pann('Alfa Romeo 183T · 1983', 'Il primo turbo Alfa Romeo', ['Andrea de Cesaris', 'Mauro Baldi', '1983'], 'Alfa Romeo 183T · 1983',
    dl([['Progetto', 'Gérard Ducarouge e Mario Tollentino'], ['Motore', 'Alfa Romeo 890T, V8 turbo, 1,5 litri'], ['In gara', '15 Gran Premi, 1 giro più veloce'], ['Migliori risultati', 'de Cesaris 2° in Germania e in Sudafrica'], ['Punti della squadra', '18 nel 1983']]) +
    fonte('Alfa Romeo 183T', '1983'),
    '183T', 'Due secondi posti nel 1983', ['de Cesaris 2° in Germania', 'e in Sudafrica'], ROSSO_A) },
  { posto: 'N4', glb: 'a184t', metal: 0.35, scheda: pann('Alfa Romeo 184T · 1984-1985', 'Patrese sul podio a Monza', ['Riccardo Patrese', 'Eddie Cheever', '1984-1985'], 'Alfa Romeo 184T · 1984',
    dl([['Progetto', 'Luigi Marmiroli (direttore tecnico) e Mario Tollentino'], ['Motore', 'Alfa Romeo 890T, V8 turbo, 1,5 litri'], ['In gara', '25 Gran Premi (con la 184TB del 1985), 1 podio'], ['Podio', 'Riccardo Patrese 3° al GP d\'Italia 1984']]) +
    fonte('Alfa Romeo 184T', '1984'),
    '184T', 'Patrese 3° a Monza 1984', ['25 Gran Premi', 'Livrea Benetton'], ROSSO_A) },
  { posto: 'E0', glb: null, scheda: pann('Alfa Romeo 185T · 1985', 'L\'ultima squadra ufficiale', ['Riccardo Patrese', 'Eddie Cheever', '1985'], 'Alfa Romeo 185T · 1985',
    dl([['Progetto', 'Mario Tollentino e John Gentry'], ['Motore', 'Alfa Romeo 890T, V8 turbo, 1,5 litri'], ['In gara', '8 Gran Premi, nessun punto (miglior arrivo: 9°, Cheever a Detroit e Patrese in Gran Bretagna)']]) +
    '<p class="nota">Nel 1985 finisce la squadra ufficiale Alfa Romeo: il nome tornerà in Formula 1 nel 2019.</p>' + fonte('Alfa Romeo 185T'),
    '185T', 'La fine della squadra', ['8 Gran Premi nel 1985', 'Patrese e Cheever'], ROSSO_A) },
  // ================= LATO SUD: il nome Alfa Romeo sulle Sauber 2019-2023
  { posto: 'S1', glb: null, scheda: pann('Alfa Romeo Racing C38 · 2019', 'Räikkönen 4° in Brasile', ['Kimi Räikkönen', 'Antonio Giovinazzi', '2019'], 'Alfa Romeo C38 · 2019',
    dl([['Costruttore', 'Sauber, con il nome Alfa Romeo Racing'], ['Progetto', 'Simone Resta (direttore tecnico) e Luca Furbatto'], ['Motore', 'Ferrari 064, V6 turbo ibrido, 1,6 litri'], ['In gara', '21 Gran Premi, 57 punti'], ['Miglior risultato', 'Kimi Räikkönen 4° al GP del Brasile 2019']]) +
    fonte('Alfa Romeo Racing C38', '2019'),
    'C38', 'Il ritorno del nome Alfa Romeo', ['21 Gran Premi, 57 punti', 'Räikkönen 4° in Brasile'], ROSSO_A) },
  { posto: 'S2', glb: null, scheda: pann('Alfa Romeo Racing C39 · 2020', 'Una stagione difficile', ['Kimi Räikkönen', 'Antonio Giovinazzi', '2020'], 'Alfa Romeo C39 · 2020',
    dl([['Costruttore', 'Sauber, con il nome Alfa Romeo Racing'], ['Progetto', 'Jan Monchaux (direttore tecnico) e Luca Furbatto'], ['Motore', 'Ferrari 065, V6 turbo ibrido, 1,6 litri'], ['In gara', '17 Gran Premi, 8 punti'], ['Miglior risultato', '9°: Giovinazzi in Austria, Räikkönen in Toscana e in Emilia-Romagna']]) +
    fonte('Alfa Romeo Racing C39', '2020'),
    'C39', 'Il mondiale del 2020', ['17 Gran Premi, 8 punti', 'Räikkönen e Giovinazzi'], ROSSO_A) },
  { posto: 'S3', glb: null, scheda: pann('Alfa Romeo Racing C41 · 2021', 'L\'ultima di Räikkönen', ['Kimi Räikkönen', 'Antonio Giovinazzi', '2021'], 'Alfa Romeo C41 · 2021',
    dl([['Costruttore', 'Sauber, con il nome Alfa Romeo Racing'], ['Progetto', 'Jan Monchaux (direttore tecnico) e Luca Furbatto'], ['Motore', 'Ferrari 065/6, V6 turbo ibrido, 1,6 litri'], ['In gara', '22 Gran Premi'], ['Miglior risultato', 'Räikkönen 8° in Russia e in Messico'], ['Piloti', 'Räikkönen, Giovinazzi e Robert Kubica (2 gare al posto di Räikkönen)']]) +
    '<p class="nota">Il 2021 è l\'ultima stagione in Formula 1 di Kimi Räikkönen.</p>' + fonte('Alfa Romeo Racing C41', '2021'),
    'C41', 'L\'ultima stagione di Kimi', ['22 Gran Premi', 'Räikkönen 8° in Russia'], ROSSO_A) },
  { posto: 'S4', glb: null, scheda: pann('Alfa Romeo C42 · 2022', 'Bottas 5° a Imola', ['Valtteri Bottas', 'Zhou Guanyu', '2022'], 'Alfa Romeo C42 · 2022',
    dl([['Costruttore', 'Sauber, con il nome Alfa Romeo'], ['Progetto', 'Jan Monchaux (direttore tecnico) e Luca Furbatto'], ['Motore', 'Ferrari 066/7, V6 turbo ibrido, 1,6 litri'], ['In gara', '22 Gran Premi, 1 giro più veloce'], ['Miglior risultato', 'Valtteri Bottas 5° al GP dell\'Emilia-Romagna']]) +
    fonte('Alfa Romeo C42', '2022'),
    'C42', 'Bottas 5° a Imola', ['22 Gran Premi', 'Bottas e Zhou'], ROSSO_A) },
  { posto: 'S0', glb: null, scheda: pann('Alfa Romeo C43 · 2023', 'L\'ultima Alfa Romeo', ['Valtteri Bottas', 'Zhou Guanyu', '2023'], 'Alfa Romeo C43 · 2023',
    dl([['Costruttore', 'Sauber, con il nome Alfa Romeo'], ['Progetto', 'Jan Monchaux (direttore tecnico) ed Eric Gandelin'], ['Motore', 'Ferrari, V6 turbo ibrido, 1,6 litri'], ['In gara', '22 Gran Premi, 1 giro più veloce'], ['Miglior risultato', 'Bottas 8° in Bahrein e in Qatar']]) +
    '<p class="nota">Dal 2024 la squadra non porta più il nome Alfa Romeo.</p>' + fonte('Alfa Romeo C43', '2023'),
    'C43', 'L\'ultima con il nome Alfa', ['22 Gran Premi', 'Bottas 8° in Bahrein'], ROSSO_A) }
];
// foto (bianco e nero) sopra ogni pedana
const FOTO_POSTO = {
  N0: F('foto_177.cif', 1.55, 'Giacomelli · Zolder 1979'), N1: F('foto_179.cif', 1.33, 'Alfa Romeo 179'), N2: F('foto_182.cif', 1.5, 'Alfa Romeo 182'),
  N3: F('foto_183t.cif', 1.5, 'Alfa Romeo 183T'), N4: F('foto_184t.cif', 1.56, 'Cheever · Dallas 1984'), E0: F('foto_185t.cif', 1.55, 'Cheever · Brands Hatch 1985'),
  S1: F('foto_c38.cif', 1.78, 'Giovinazzi · Austria 2019'), S2: F('foto_c39.cif', 1.42, 'Räikkönen · 2020'), S3: F('foto_c41.cif', 1.78, 'Räikkönen · Austria 2021'),
  S4: F('foto_c42.cif', 1.6, 'Bottas · Imola 2022'), S0: F('foto_c43.cif', 1.5, 'Bottas · Monza 2023')
};
const MUSEO = {
  titolo: 'Museo Alfa Romeo', accento: 0x9e1b20, accentoCss: ROSSO_A, accentoTesto: ROSSO_AS, luceLed: 0xffe2b8,
  livelli: [{ nome: 'La sala Alfa Romeo', del: 'della sala', tasto: 'MUSEO', sotto: 'Alfa Romeo · 1950 – 2023', display: '0' }],
  fermate: [0],
  displaySotto: '-1', vicini: 1, primoLivello: 0, testoEsterno: 'La sala…',
  ordine: ['I1', 'I2', 'N0', 'N1', 'N2', 'N3', 'N4', 'E0', 'S1', 'S2', 'S3', 'S4', 'S0'],
  varchi: [],
  fonteAuto: 'Dati: Wikipedia inglese (scheda della vettura), con gli arrivi di Jolpica-F1.',
  podcast: '/alfa-romeo/podcast/alfa-romeo.m4a', podcastTesto: 'Podcast Alfa Romeo',
  creditiFine: '<p><b>Dati</b>: Wikipedia inglese (schede delle vetture), arrivi Jolpica-F1 (CC BY-NC-SA 4.0). Dal 2019 al 2023 le vetture sono costruite dalla Sauber e portano il nome Alfa Romeo.</p><p><b>Edificio, luci e visita</b>: Tutto F1, dalla tavola di stile di Luca (crema, rosso Alfa e ottone). Trame dei materiali: Poly Haven (CC0).</p>',
  ascensore: { x: DATI.porta.x, z: DATI.porta.z, rot: -PI / 2, vetro: true, partenza: -7.4 },
  ingresso: { id: 'ingresso', tipo: 'sala', nome: 'Il museo', cam: [7, 1.75, 13], guarda: [20, 1.6, 13], kicker: 'Museo Alfa Romeo', titolo: 'Museo Alfa Romeo',
    html: '<ul><li>Al centro le due Alfetta campioni del mondo: la 158 di Farina (1950) e la 159 di Fangio (1951).</li><li>A sinistra, sotto il logo del 1982, la squadra ufficiale dal 1979 al 1985.</li><li>A destra, sotto il logo del 2015, le vetture della Sauber con il nome Alfa Romeo, dal 2019 al 2023.</li><li>Ogni posto ha il suo pannello con i numeri veri: tocca un pannello per leggere la scheda.</li></ul>' },
  aree: [], segmenti: [], cerchi: [],
  materiale(k, base, col, lm) {
    const L = 'L' + k;
    const lin = c => c ? new THREE.Color().setRGB(...c.clone().convertLinearToSRGB().toArray()) : null;
    if (base === 'pavimento') { const m = M({ color: 0xffffff, map: T.marmo || (T.marmo = trameMarmo()), lightMap: lm, lightMapIntensity: LUCE, roughness: 0.18, metalness: 0, envMapIntensity: 0.8 }, L); pavimentoVero(m, 'pav'); return m; }
    if (base === 'pedane') return M({ color: lin(col) || new THREE.Color(0.06, 0.06, 0.065), lightMap: lm, lightMapIntensity: LUCE, roughness: 0.3, metalness: 0, envMapIntensity: 0.7 }, L);
    if (base === 'soffitto') return new THREE.MeshBasicMaterial({ color: new THREE.Color().setRGB(0.93, 0.9, 0.84), lightMap: lm, lightMapIntensity: LUCE });
    const mm = new THREE.MeshBasicMaterial({ color: lin(col) || new THREE.Color().setRGB(0.86, 0.81, 0.7), lightMap: lm, lightMapIntensity: LUCE });
    if (!col) muroVero(mm); return mm;
  },
  disegnoArredo() { return null; },
  extra(k) { extraAlfa(k); },
  esterno() { },
  ascensoreFisso() { pozzoAlfa(); }
};
{
  const D = DATI.dim, P = DATI.pozzo;
  MUSEO.aree.push({ x0: 0, x1: D[0], z0: 0, z1: D[1], y: 0 });
  MUSEO.segmenti.push([0, 0, D[0], 0, 0, 0], [0, D[1], D[0], D[1], 0, 0], [0, 0, 0, D[1], 0, 0], [D[0], 0, D[0], D[1], 0, 0]);
  MUSEO.segmenti.push([P.x0, P.z0, P.x1, P.z0, 0, 0], [P.x0, P.z1, P.x1, P.z1, 0, 0], [P.x1, P.z0, P.x1, P.z1, 0, 0]);
}

// ------------------------------------------------------------------ trama del pavimento: marmo crema a lastre 1,2 x 1,2 m con le fughe sottili
function trameMarmo() {
  const N = 1024, c = cnv(N, N), g = c.getContext('2d');
  for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) {
    const t = (hash(i, j, 7) - 0.5) * 14;
    g.fillStyle = 'rgb(' + (236 + t) + ',' + (226 + t) + ',' + (206 + t) + ')'; g.fillRect(i * N / 2, j * N / 2, N / 2, N / 2);
    for (let v = 0; v < 26; v++) {   // venature morbide
      g.strokeStyle = 'rgba(160,140,110,' + (0.04 + hash(v, i, j) * 0.06) + ')'; g.lineWidth = 1 + hash(v, j, i) * 2.5; g.beginPath();
      let x = i * N / 2 + hash(v, 1, i + j) * N / 2, y = j * N / 2;
      g.moveTo(x, y); for (let s = 0; s < 8; s++) { x += (hash(v, s, 3) - 0.5) * 70; y += N / 16; g.lineTo(x, y); } g.stroke();
    }
  }
  g.strokeStyle = 'rgba(120,100,75,0.55)'; g.lineWidth = 3; for (let k = 0; k <= 2; k++) { g.beginPath(); g.moveTo(k * N / 2, 0); g.lineTo(k * N / 2, N); g.stroke(); g.beginPath(); g.moveTo(0, k * N / 2); g.lineTo(N, k * N / 2); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1 / 2.4, 1 / 2.4); t.anisotropy = ANISO;
  return t;
}
// ------------------------------------------------------------------ materiali dell'arredo non cotto
let MAT = null;
function materialiAlfa() {
  if (MAT) return MAT;
  MAT = {
    ottone: new THREE.MeshStandardMaterial({ color: 0xc9a14e, roughness: 0.3, metalness: 0.5 }),
    rosso: new THREE.MeshStandardMaterial({ color: 0x8a1418, roughness: 0.4, metalness: 0 }),
    nero: new THREE.MeshStandardMaterial({ color: 0x151515, roughness: 0.45, metalness: 0.2 }),
    pelle: new THREE.MeshStandardMaterial({ color: 0x6a1a16, roughness: 0.55, metalness: 0 }),
    foglia: new THREE.MeshStandardMaterial({ color: 0x2f5a2a, roughness: 0.8 }),
    vaso: new THREE.MeshStandardMaterial({ color: 0xe8e0cf, roughness: 0.5 })
  };
  return MAT;
}
// foto in bianco e nero con la cornice d'ottone e la didascalia sotto
function fotoOtt(P, f, uc, yc, h) {
  const ar = f.ar || 1.5, w = h * ar;
  suParete(P, w + 0.22, h + 0.22, uc, yc, new THREE.MeshBasicMaterial({ color: 0xb08a43 }), 0.01);
  suParete(P, w + 0.06, h + 0.06, uc, yc, new THREE.MeshBasicMaterial({ color: 0x161616 }), 0.012);
  suParete(P, w, h, uc, yc, new THREE.MeshBasicMaterial({ map: fotoTex(f.file), color: new THREE.Color(0.95, 0.94, 0.91) }), 0.014);
  if (f.dida) suParete(P, Math.max(w, 2.6), 0.22, uc, yc - h / 2 - 0.28, MT(1000, Math.round(1000 * 0.22 / Math.max(w, 2.6)), (g, W, H) => {
    g.fillStyle = '#5a1a12'; g.font = 'italic 600 ' + Math.round(H * 0.56) + 'px "Source Serif 4"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(f.dida, W / 2, H * 0.52);
  }, 1), 0.014);
}
// logo grande sulla parete (disco con la cornice d'ottone in rilievo)
function logoParete(P, file, uc, yc, r) {
  const m = materialiAlfa(), ux = P.n[1], uz = -P.n[0];
  const x = P.o[0] + ux * uc, z = P.o[1] + uz * uc;
  const g = new THREE.Group(); g.position.set(x + P.n[0] * 0.2, yc, z + P.n[1] * 0.2); g.rotation.y = Math.atan2(P.n[0], P.n[1]); sala.add(g);
  const anello = new THREE.Mesh(new THREE.TorusGeometry(r + 0.06, 0.07, 12, 96), m.ottone); anello.position.z = 0.07; g.add(anello);
  const fondo = new THREE.Mesh(new THREE.CircleGeometry(r + 0.06, 96), new THREE.MeshBasicMaterial({ color: 0x2a2a2a })); fondo.position.z = 0.02; g.add(fondo);
  const disco = new THREE.Mesh(new THREE.CircleGeometry(r, 96), new THREE.MeshBasicMaterial({ map: fotoTex(file), transparent: true, alphaTest: 0.4 })); disco.position.z = 0.05; g.add(disco);
  g.traverse(o => { o.userData.noRay = true; });
}
// scritta d'epoca sulla parete (lettere ottone su crema)
function scrittaParete(P, uc, y, w, riga1, riga2) {
  // targa crema con il filo d'ottone, staccata dal muro (sta davanti alla lesena rossa)
  suParete(P, w, w * 0.2, uc, y, MT(1600, 320, (g, W, H) => {
    g.fillStyle = '#b08a43'; g.fillRect(0, 0, W, H); g.fillStyle = '#f3ead6'; g.fillRect(8, 8, W - 16, H - 16);
    g.strokeStyle = '#b08a43'; g.lineWidth = 3; g.strokeRect(22, 22, W - 44, H - 44);
    g.fillStyle = '#7a1418'; g.textAlign = 'center'; g.font = '600 ' + Math.round(H * 0.36) + 'px "Source Serif 4"'; g.letterSpacing = '10px'; g.fillText(riga1, W / 2, H * 0.5); g.letterSpacing = '0px';
    g.fillStyle = '#8a6a22'; g.font = 'italic ' + Math.round(H * 0.19) + 'px "Source Serif 4"'; g.fillText(riga2, W / 2, H * 0.8);
  }, 1), 0.2);
}
function pianta(x, z) {
  const m = materialiAlfa(), g = new THREE.Group(); g.position.set(x, 0, z); sala.add(g);
  const v = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.26, 0.7, 20), m.vaso); v.position.y = 0.35; g.add(v);
  const fil = new THREE.Mesh(new THREE.TorusGeometry(0.34, 0.02, 6, 32), m.ottone); fil.rotation.x = PI / 2; fil.position.y = 0.68; g.add(fil);
  for (let i = 0; i < 11; i++) { const f = new THREE.Mesh(new THREE.IcosahedronGeometry(0.34, 1), m.foglia); f.position.set((hash(i, 1, 9) - 0.5) * 0.55, 1.0 + hash(i, 2, 9) * 1.0, (hash(i, 3, 9) - 0.5) * 0.55); f.scale.set(1, 1.3, 1); g.add(f); }
  g.traverse(o => { o.userData.noRay = true; });
  MUSEO.cerchi.push([x, z, 0.45, 0, 0]);
}
function panca(x, z, ry) {
  const m = materialiAlfa(), g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; sala.add(g);
  scatola(2.4, 0.12, 0.6, m.pelle, 0, 0.46, 0, g);
  for (const s of [-1, 1]) scatola(0.08, 0.4, 0.5, m.ottone, s * 1.05, 0.2, 0, g);
  g.traverse(o => { o.userData.noRay = true; });
  MUSEO.cerchi.push([x, z, 1.25, 0, 0]);
}
// cordone rosso su colonnine d'ottone davanti alle isole
function cordoneIsola(nome) {
  const p = DATI.posti[nome], m = materialiAlfa(), R = p.rr + 0.45;
  const base = Math.atan2(p.verso[1], p.verso[0]);
  for (let i = 0; i < 18; i++) {
    const a = base + 0.5 + i / 17 * (PI * 2 - 1.0);
    const c = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.05, 0.9, 10), m.ottone); c.position.set(p.x + Math.cos(a) * R, 0.45, p.z + Math.sin(a) * R); c.userData.noRay = true; sala.add(c);
    const s = new THREE.Mesh(new THREE.SphereGeometry(0.05, 10, 8), m.ottone); s.position.set(p.x + Math.cos(a) * R, 0.92, p.z + Math.sin(a) * R); s.userData.noRay = true; sala.add(s);
    MUSEO.cerchi.push([p.x + Math.cos(a) * R, p.z + Math.sin(a) * R, 0.06, 0, 0]);
  }
  const pts = []; for (let i = 0; i <= 80; i++) { const a = base + 0.5 + i / 80 * (PI * 2 - 1.0), sag = 0.06 * Math.abs(Math.sin(i / 80 * 17 * PI)); pts.push(new THREE.Vector3(p.x + Math.cos(a) * R, 0.86 - sag, p.z + Math.sin(a) * R)); }
  const cord = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 160, 0.025, 6), m.rosso); cord.userData.noRay = true; sala.add(cord);
  const intarsio = new THREE.Mesh(new THREE.RingGeometry(p.rr + 0.9, p.rr + 1.05, 96), new THREE.MeshStandardMaterial({ color: 0x8a1418, roughness: 0.35 })); intarsio.rotation.x = -PI / 2; intarsio.position.set(p.x, 0.006, p.z); intarsio.userData.noRay = true; sala.add(intarsio);
}

function extraAlfa(k) {
  const X = DATI.dim[0], D = DATI.dim[1];
  const Nw = { k, o: [0, 0], n: [0, 1] }, Sw = { k, o: [X, D], n: [0, -1] }, Ow = { k, o: [0, D], n: [1, 0] }, Ew = { k, o: [X, 0], n: [-1, 0] };
  // foto sopra le pedane (nord e sud: u lungo la parete; sud parte da x = X)
  const P = DATI.posti;
  for (const [id, f] of Object.entries(FOTO_POSTO)) {
    const p = P[id]; if (!p) continue;
    if (id === 'E0') fotoOtt(Ew, f, p.z, 4.4, 2.4);
    else if (id === 'N0' || id === 'S0') fotoOtt(Ow, f, D - p.z, 4.4, 2.0);
    else if (p.verso[1] > 0) fotoOtt(Nw, f, p.x, 4.4, 2.4);
    else fotoOtt(Sw, f, X - p.x, 4.4, 2.4);
  }
  // i due loghi grandi, ciascuno sopra la sua epoca, e le scritte
  logoParete(Nw, 'logo_1982.cif', 27.5, 4.5, 1.35);
  logoParete(Sw, 'logo_2015.cif', X - 27.5, 4.5, 1.35);
  scrittaParete(Nw, 27.5, 2.35, 4.4, 'ALFA ROMEO', '1979 – 1985 · la squadra ufficiale');
  scrittaParete(Sw, X - 27.5, 2.35, 4.4, 'ALFA ROMEO', '2019 – 2023 · le Sauber con il nome Alfa');
  // testata est: il titolo del museo e le due Alfetta
  const Fe = (u, y, w, h, disegna) => suParete(Ew, w, h, u, y, MT(Math.round(1600 * w / Math.max(w, h)), Math.round(1600 * h / Math.max(w, h)), disegna, 1), 0.014);
  Fe(D - 6.0, 4.6, 6.6, 1.3, (g, W, H) => { g.fillStyle = '#7a1418'; g.textAlign = 'center'; g.font = '600 ' + Math.round(H * 0.5) + 'px "Source Serif 4"'; g.letterSpacing = '12px'; g.fillText('ALFA ROMEO', W / 2, H * 0.58); g.letterSpacing = '0px'; g.fillStyle = '#8a6a22'; g.font = 'italic ' + Math.round(H * 0.22) + 'px "Source Serif 4"'; g.fillText('nel mondiale di Formula 1 · 1950 – 2023', W / 2, H * 0.9); });
  Fe(6.0, 4.6, 6.6, 1.3, (g, W, H) => { g.fillStyle = '#7a1418'; g.textAlign = 'center'; g.font = '600 ' + Math.round(H * 0.36) + 'px "Source Serif 4"'; g.letterSpacing = '8px'; g.fillText('1950 · 1951', W / 2, H * 0.46); g.letterSpacing = '0px'; g.fillStyle = '#8a6a22'; g.font = 'italic ' + Math.round(H * 0.22) + 'px "Source Serif 4"'; g.fillText('i primi due mondiali: Farina e Fangio', W / 2, H * 0.82); });
  // testata est, sotto i titoli: le foto della 158 e della 159 (le due Alfetta delle isole)
  fotoOtt(Ew, F('foto_159.cif', 1.46, 'Fagioli, Alfa Romeo 159 · Francia 1951'), 6.0, 2.35, 1.7);
  fotoOtt(Ew, F('foto_158.cif', 0.86, 'L\'Alfa Romeo 158 del 1950'), D - 6.0, 2.45, 1.9);
  // le isole: cordone e intarsio rosso
  cordoneIsola('I1'); cordoneIsola('I2');
  // panche al centro (fuori dal corridoio) e piante negli angoli
  panca(26.5, 7.6, 0); panca(26.5, D - 7.6, 0);
  for (const [x, z] of [[6.0, 1.2], [X - 1.2, 1.2], [X - 1.2, D - 1.2], [6.0, D - 1.2]]) pianta(x, z);
}
// ------------------------------------------------------------------ il pozzo di vetro dell'ascensore con la cornice d'ottone (testata ovest)
function pozzoAlfa() {
  const m = materialiAlfa(), P = DATI.pozzo, H = DATI.soffitti[0], g = new THREE.Group(); sala.add(g);
  const mV = new THREE.MeshPhysicalMaterial({ color: 0xe8efe8, roughness: 0.05, transparent: true, opacity: 0.12, depthWrite: false, side: THREE.DoubleSide });
  const cx = (P.x0 + P.x1) / 2, cz = (P.z0 + P.z1) / 2, w = P.x1 - P.x0, d = P.z1 - P.z0;
  const vetro = (W, Hh, x, y, z, ry) => { const v = piano(W, Hh, mV, x, y, z, ry, 0, g); v.renderOrder = 3; };
  vetro(w, H, cx, H / 2, P.z0, 0); vetro(w, H, cx, H / 2, P.z1, 0);
  const pw = DATI.porta.w + 0.12, a = (d - pw) / 2;
  vetro(a, H, P.x1, H / 2, P.z0 + a / 2, PI / 2); vetro(a, H, P.x1, H / 2, P.z1 - a / 2, PI / 2); vetro(pw, H - 2.5, P.x1, 2.5 + (H - 2.5) / 2, cz, PI / 2);
  for (const [x, z] of [[P.x0, P.z0], [P.x1, P.z0], [P.x0, P.z1], [P.x1, P.z1], [P.x1, cz - pw / 2], [P.x1, cz + pw / 2]]) scatola(0.09, H, 0.09, m.ottone, x, H / 2, z, g);
  for (const y of [0.05, 2.5, 5.0, H - 0.05]) { scatola(w, 0.08, 0.08, m.ottone, cx, y, P.z0, g); scatola(w, 0.08, 0.08, m.ottone, cx, y, P.z1, g); scatola(0.08, 0.08, d, m.ottone, P.x1, y, cz, g); }
  const buio = new THREE.MeshBasicMaterial({ color: 0x0d0d0d, side: THREE.DoubleSide });
  scatola(w, 8, 0.05, buio, cx, -4.02, P.z0, g); scatola(w, 8, 0.05, buio, cx, -4.02, P.z1, g); scatola(0.05, 8, d, buio, P.x0, -4.02, cz, g); scatola(0.05, 8, d, buio, P.x1, -4.02, cz, g);
  const pg = new THREE.Group(); pg.position.set(P.x1 + 0.03, 0, cz); pg.rotation.y = PI / 2; g.add(pg);
  piano(0.36, 0.18, creaDisplay(), 0, 2.72, 0.02, 0, 0, pg);
  g.traverse(o => { o.userData.noRay = true; });
}
