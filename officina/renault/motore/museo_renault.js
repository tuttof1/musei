
// =================================================================== MUSEO RENAULT v2 (v1 + arredo, materiali veri, HD, vista HD, foto): showroom parigino su due livelli (tavola_renault.png)
const PI = Math.PI;
const GIALLO = '#f2c21f', GIALLO_SCURO = '#b88a00', NERO_R = '#141414';
const MOD = {
  r202: ['cbe7eb771ead4589adc2ff3264275a00', 'Dave Love («Tyler_Dave»)', '', 'CC BY 4.0', '2002 Renault R202'],
  r23: ['bfc4b8cb1422443b8ea76a9fb172bd49', 'Dave Love («Tyler_Dave»)', 'riportato alla misura vera', 'CC BY 4.0', '2003 Renault R23'],
  r24: ['e2e0866d169f4a19bc0feea7d963f301', 'Dave Love («Tyler_Dave»)', 'riportato alla misura vera', 'CC BY 4.0', '2004 Renault R24'],
  r25: ['0d58fe125f5b41a2b8482576723120c4', 'Dave Love («Tyler_Dave»)', '', 'CC BY 4.0', '2005 Renault R25'],
  r26: ['23a73ec3a9234017b393362fc58b6c10', 'Dave Love («Tyler_Dave»)', '', 'CC BY 4.0', '2006 Renault R26'],
  r28: ['ce19a4094d7c4003ba7adeee79ea0900', 'Dave Love («Tyler_Dave»)', '', 'CC BY 4.0', '2008 Renault R28'],
  r29: ['0986bda764f04e3b8c8597186b07cda9', 'Dave Love («Tyler_Dave»)', '', 'CC BY 4.0', '2009 Renault R29'],
  r30a: ['6f47b7df946d4b4fa564bba361e1b520', 'Dave Love («Tyler_Dave»)', 'dei due modelli della R30 è il più dettagliato', 'CC BY 4.0', '2010 Renault R30'],
  r31: ['5016dd981afa484493aad6d291051e01', 'Dave Love («Tyler_Dave»)', '', 'CC BY 4.0', '2011 Renault R31'],
  rs18: ['36ff37c900c8472c98da40a7f7256fc7', 'Dave Love («Tyler_Dave»)', '', 'CC BY 4.0', '2018 Renault R.S.18']
};
const FOTO_CREDITI = [
  ['Jean-Pierre Jabouille, Renault RS10 · 1979', 'fonte non nota (foto del Volume 2 di «Tutto F1»)'],
  ['Giancarlo Fisichella, Renault R26 · 2006', 'fonte da confermare (foto del Volume 2 di «Tutto F1»)'],
  ['Motore Renault di Formula 1', 'AutoHebdo']
];
const F = (file, ar, dida) => ({ file, ar, dida });
const COLLEZIONE = [
  // ---------------- PIANO TERRA · 2002-2011 (parete nord, parete ovest, isole delle campioni)
  { posto: 'T1', glb: 'r202', scheda: {
    modello: 'Renault R202', anno: 2002, kicker: '2002 · il ritorno della Renault', motore: 'Renault RS22, V10 a 111°, 3 litri',
    piloti: ['Jenson Button', 'Jarno Trulli'], breve: '23 punti · 4ª costruttori',
    risultati: ['Nessun podio: i migliori arrivi sono i quarti posti di Button in Malesia e in Brasile e quello di Trulli a Monaco.', 'Stagione 2002: 23 punti (14 di Button, 9 di Trulli), 4ª tra i costruttori.', 'Il collaudatore della squadra è un giovane spagnolo: Fernando Alonso.'],
    nota: 'Le due bancate del V10 sono aperte a 111 gradi: il motore è così basso che, secondo Wikipedia, dà alla vettura il baricentro più basso di tutta la Formula 1 di quell\'anno.' } },
  { posto: 'T2', glb: 'r23', lung: 4.6, scheda: {
    modello: 'Renault R23', anno: 2003, kicker: '2003 · la prima vittoria di Alonso', motore: 'Renault RS23, V10 a 111°, 3 litri',
    piloti: ['Jarno Trulli', 'Fernando Alonso'], breve: '1 vittoria · 5 podi · 4ª costruttori',
    risultati: ['Alonso vince il GP d\'Ungheria: è la prima vittoria di un pilota spagnolo e la prima della Renault come costruttore dal GP d\'Austria 1983 di Alain Prost.', 'In Malesia Alonso fa la sua prima pole: in quel momento è il più giovane di sempre a riuscirci.', 'Stagione: 1 vittoria, 2 pole, 5 podi, 88 punti, 4ª tra i costruttori.'],
    nota: 'Dal GP di Gran Bretagna corre la versione R23B, con l\'aerodinamica rivista.' } },
  { posto: 'T3', glb: 'r24', lung: 4.6, scheda: {
    modello: 'Renault R24', anno: 2004, kicker: '2004 · Trulli vince a Monaco', motore: 'Renault RS24, V10 a 72°, 3 litri',
    piloti: ['Jarno Trulli', 'Fernando Alonso', 'Jacques Villeneuve (3 GP)'], breve: '1 vittoria · 3 pole · 3ª costruttori',
    risultati: ['Jarno Trulli vince il GP di Monaco.', 'Stagione: 1 vittoria, 3 pole, 105 punti, 3ª tra i costruttori dietro Ferrari e BAR.', 'Nelle ultime tre gare Jacques Villeneuve prende il posto di Trulli.'],
    nota: 'Il V10 passa da 111 a 72 gradi. Con una R24 lo «Stig» della trasmissione inglese Top Gear gira la pista di prova in 59,0 secondi: sotto il casco c\'era il collaudatore Heikki Kovalainen (Wikipedia).' } },
  { posto: 'TI1', glb: 'r25', scheda: {
    modello: 'Renault R25', anno: 2005, kicker: '2005 · campione del mondo', motore: 'Renault RS25, V10 a 72°, 3 litri', campione: 'CAMPIONE 2005',
    piloti: ['Fernando Alonso', 'Giancarlo Fisichella'], breve: 'Campione piloti e costruttori · 8 vittorie',
    risultati: ['Fernando Alonso campione del mondo: vince in Malesia, Bahrein, San Marino, Europa, Francia, Germania e Cina.', 'Fisichella vince la prima gara, in Australia.', 'Stagione: 8 vittorie, 7 pole, 15 podi, 191 punti: il primo titolo costruttori della Renault.'],
    nota: 'È l\'ultima vettura con il motore V10 a vincere i due titoli, e la prima campione costruttori dal 1991 non disegnata né da Adrian Newey né da Rory Byrne (Wikipedia). Sta su un\'isola, come la R26.' } },
  { posto: 'TI2', glb: 'r26', scheda: {
    modello: 'Renault R26', anno: 2006, kicker: '2006 · di nuovo campione', motore: 'Renault RS26, V8 a 90°, 2,4 litri', campione: 'CAMPIONE 2006',
    piloti: ['Fernando Alonso', 'Giancarlo Fisichella'], breve: 'Campione piloti e costruttori · 8 vittorie',
    risultati: ['Alonso campione del mondo per la seconda volta, 13 punti davanti a Michael Schumacher: vince in Bahrein, Australia, Spagna, Monaco, Gran Bretagna, Canada e Giappone.', 'Fisichella vince in Malesia.', 'Stagione: 8 vittorie su 18 gare, 7 pole, 19 podi, 206 punti; campione costruttori con 5 punti sulla Ferrari.'],
    nota: 'Dal GP di Germania la FIA vieta lo smorzatore di massa (in inglese «mass damper»), un peso montato su molle nel muso che teneva la vettura più ferma sui cordoli: secondo la Renault valeva 3 decimi al giro. Il telaio R26-03, che ha corso tutte le gare, è nella collezione storica della Renault a Parigi (Wikipedia).' } },
  { posto: 'T4', glb: 'r28', scheda: {
    modello: 'Renault R28', anno: 2008, kicker: '2008 · due vittorie di Alonso', motore: 'Renault RS27, V8 a 90°, 2,4 litri',
    piloti: ['Fernando Alonso', 'Nelson Piquet Jr.'], breve: '2 vittorie · 4 podi · 4ª costruttori',
    risultati: ['Fernando Alonso vince a Singapore e in Giappone.', 'Stagione: 2 vittorie, 4 podi, 80 punti, 4ª tra i costruttori.'],
    nota: 'Corre con i colori della banca olandese ING: la squadra si chiama «ING Renault F1 Team».' } },
  { posto: 'T5', glb: 'r29', scheda: {
    modello: 'Renault R29', anno: 2009, kicker: '2009 · arriva il KERS', motore: 'Renault RS27, V8 a 90°, 2,4 litri, con KERS',
    piloti: ['Fernando Alonso', 'Nelson Piquet Jr.', 'Romain Grosjean'], breve: '1 podio · 26 punti · 8ª costruttori',
    risultati: ['L\'unico podio è il terzo posto di Alonso a Singapore.', 'Stagione: 1 pole, 1 podio, 26 punti, tutti di Alonso; 8ª tra i costruttori.'],
    nota: 'Ha il KERS: un sistema che recupera l\'energia della frenata e la restituisce come spinta in più quando il pilota preme un pulsante.' } },
  { posto: 'T6', glb: 'r30a', scheda: {
    modello: 'Renault R30', anno: 2010, kicker: '2010 · Kubica sul podio', motore: 'Renault RS27, V8 a 90°, 2,4 litri',
    piloti: ['Robert Kubica', 'Vitaly Petrov'], breve: '3 podi · 163 punti · 5ª costruttori',
    risultati: ['I tre podi sono tutti di Kubica: secondo in Australia, terzo a Monaco e in Belgio.', 'Petrov, al primo anno in Formula 1, fa il giro più veloce in Turchia.', 'Stagione: 163 punti, 5ª tra i costruttori.'],
    nota: 'Dal GP del Belgio ha il condotto F (F-duct): un passaggio d\'aria che, chiuso dal pilota, fa «stallare» l\'ala posteriore sui rettilinei e toglie resistenza.' } },
  { posto: 'T7', glb: 'r31', scheda: {
    modello: 'Renault R31', anno: 2011, kicker: '2011 · Lotus Renault GP', motore: 'Renault RS27, V8 a 90°, 2,4 litri',
    piloti: ['Vitaly Petrov', 'Nick Heidfeld (11 GP)', 'Bruno Senna (8 GP)'], breve: '2 podi · 73 punti · 5ª costruttori',
    risultati: ['Petrov è terzo in Australia, il suo primo podio; Heidfeld è terzo in Malesia.', 'Robert Kubica doveva correre, ma prima della stagione si ferisce in un incidente di rally: arriva Heidfeld, e dal GP del Belgio Bruno Senna.', 'Stagione: 73 punti, 5ª tra i costruttori.'],
    nota: 'Gli scarichi soffiano in avanti, sotto le fiancate, per spingere aria sotto la vettura: il progettista James Allison ha poi ammesso che l\'idea non aveva funzionato (Wikipedia). Nel 2011 la squadra si chiama «Lotus Renault GP».' } },
  // ---------------- SOPPALCO · 1977-1985 e 2016-2020
  { posto: 'S1', pannello: 'rs01', scheda: {
    titolo: 'Renault RS01 · 1977', etichetta: 'La prima turbo', kicker: 'Posto per la Renault RS01', leggio: ['Silverstone 1977', 'la prima turbo', 'Jabouille'],
    html: '<dl><dt>Pilota</dt><dd>Jean-Pierre Jabouille; dal 1979 anche René Arnoux</dd><dt>Debutto</dt><dd>GP di Gran Bretagna 1977</dd><dt>Motore</dt><dd>Renault-Gordini EF1, V6 turbo, 1,5 litri</dd><dt>In gara</dt><dd>25 gare iscritte, 1 pole (Jabouille in Sudafrica, a Kyalami, nel 1979)</dd><dt>Primi punti</dt><dd>Quarto posto al GP degli Stati Uniti 1978, a Watkins Glen</dd></dl><p class="nota">È la prima Formula 1 con il motore turbo. Le squadre rivali la chiamavano «la teiera gialla», perché spesso si rompeva in una nuvola di fumo bianco (Wikipedia).</p><p class="fonte">Wikipedia inglese «Renault RS01».</p>',
    disegna(g) {
      g.fillStyle = NERO_R; g.font = '700 150px "Barlow Condensed"'; g.fillText('RS01', 66, 370);
      g.font = '600 74px "Barlow Condensed"'; g.fillText('La prima turbo', 70, 480);
      g.font = '500 50px "Barlow"'; g.fillText('Debutto: Silverstone 1977', 76, 590); g.fillText('Primi punti: Watkins Glen 1978', 76, 660);
      g.font = 'italic 46px "Source Serif 4"'; g.fillStyle = '#3a3833'; a_capo(g, 'Per i rivali era «la teiera gialla»: si rompeva spesso in una nuvola di fumo.', 76, 800, 840, 60);
    } } },
  { posto: 'S2', pannello: 'rs10', scheda: {
    titolo: 'Renault RS10 · 1979', etichetta: 'La prima vittoria turbo', kicker: 'Posto per la Renault RS10', leggio: ['Digione 1979', 'Jabouille', 'prima vittoria'],
    html: '<dl><dt>Piloti</dt><dd>Jean-Pierre Jabouille, René Arnoux</dd><dt>Motore</dt><dd>Renault-Gordini, V6 a due turbine, 1,5 litri</dd><dt>Vittoria</dt><dd>GP di Francia 1979 a Digione, con Jabouille</dd><dt>Pole</dt><dd>5, tutte nelle ultime otto gare del 1979</dd></dl><p class="nota">È la prima vettura con il motore turbo a vincere un Gran Premio. Wikipedia ricorda che a Digione vince davanti al suo pubblico una vettura tutta francese: telaio, motore, gomme e perfino la benzina (Elf).</p><p class="fonte">Wikipedia inglese «Renault RS10».</p>',
    disegna(g) {
      g.fillStyle = NERO_R; g.font = '700 150px "Barlow Condensed"'; g.fillText('RS10', 66, 370);
      g.font = '600 74px "Barlow Condensed"'; g.fillText('La prima vittoria turbo', 70, 480);
      g.font = '500 50px "Barlow"'; g.fillText('Digione, GP di Francia 1979', 76, 590); g.fillText('Jean-Pierre Jabouille', 76, 660);
      g.font = 'italic 46px "Source Serif 4"'; g.fillStyle = '#3a3833'; a_capo(g, 'Telaio, motore, gomme e benzina: tutto francese.', 76, 800, 840, 60);
    } } },
  { posto: 'S3', pannello: 're30', scheda: {
    titolo: 'Renault RE30 · 1981', etichetta: 'Le vittorie di Prost', kicker: 'Posto per la Renault RE30', leggio: ['Prost 1981', '3 vittorie', '7 con la RE30B'],
    html: '<dl><dt>Piloti</dt><dd>Alain Prost, René Arnoux (1981 e 1982); nel 1983 Prost ed Eddie Cheever con la RE30C</dd><dt>Motore</dt><dd>Renault-Gordini EF1, V6 turbo, 1,5 litri</dd><dt>1981</dt><dd>3 vittorie, tutte di Prost: Francia, Olanda, Italia. Renault 3ª tra i costruttori</dd><dt>1982</dt><dd>Con la RE30B 4 vittorie: Prost in Brasile e in Sudafrica, Arnoux in Francia e in Italia. Renault 3ª tra i costruttori</dd><dt>In tutto</dt><dd>7 vittorie e 16 pole</dd></dl><p class="nota">È stata la Renault più vincente fino ai titoli di Alonso del 2005 e del 2006 (Wikipedia).</p><p class="fonte">Wikipedia inglese «Renault RE30».</p>',
    disegna(g) {
      g.fillStyle = NERO_R; g.font = '700 150px "Barlow Condensed"'; g.fillText('RE30', 66, 370);
      g.font = '600 74px "Barlow Condensed"'; g.fillText('7 vittorie, 16 pole', 70, 480);
      g.font = '500 50px "Barlow"'; g.fillText('1981: Prost vince 3 gare', 76, 590); g.fillText('1982: altre 4 con la RE30B', 76, 660);
      g.font = 'italic 46px "Source Serif 4"'; g.fillStyle = '#3a3833'; a_capo(g, 'La Renault più vincente fino ai titoli del 2005 e del 2006.', 76, 800, 840, 60);
    } } },
  { posto: 'S4', glb: 'rs18', scheda: {
    modello: 'Renault R.S.18', anno: 2018, kicker: '2018 · la Renault di nuovo costruttore', motore: 'Renault R.E.18, V6 turbo ibrido, 1,6 litri',
    piloti: ['Nico Hülkenberg', 'Carlos Sainz Jr.'], breve: '122 punti · 4ª costruttori',
    risultati: ['Il miglior arrivo è il quinto posto di Sainz in Azerbaigian; Hülkenberg è sesto in Bahrein e in Cina.', 'Stagione: 122 punti, 4ª tra i costruttori, subito dietro Mercedes, Ferrari e Red Bull.'],
    nota: 'Nel 2016 la Renault ricompra la squadra di Enstone e torna costruttore fino al 2020; dal 2021 la squadra si chiama Alpine. Nel 2021 Fernando Alonso guida una R.S.18 con i colori dell\'Alpine A521 sul circuito di Le Mans (Wikipedia).' } }
];

const PANNELLI_TESTO = { vittorie: 35, pole: 51 };
const MUSEO = {
  // v2: arredo e qualità (numeri verificati su Jolpica-F1: 35 vittorie, 51 pole, titoli 2005 e 2006)
  qualita: {
    firma: 'RENAULT F1', nomeFoto: 'museo-renault', schermo: 'RENAULT F1 · 1977 – 2020',
    colori: { fondo: '#141414', riga: '#f2c21f', testo: '#ffffff', tenue: '#f2c21f' },
    stendardi: [
      ['2', 'TITOLI COSTRUTTORI', ['2005', '2006']],
      ['2', 'TITOLI PILOTI', ['Fernando Alonso', '2005 · 2006']],
      ['35', 'VITTORIE', ['la prima', 'Digione 1979', 'con Jabouille', '', "l'ultima", 'Fuji 2008', 'con Alonso']],
      ['51', 'POLE POSITION', ['la prima', 'Kyalami 1979', 'con Jabouille']],
      ['1977', 'IL PRIMO TURBO', ['Silverstone 1977', 'Jean-Pierre', 'Jabouille', 'RS01, V6 turbo', '1,5 litri']]],
    fondale: { titolo: 'RENAULT', sotto: 'CAMPIONI DEL MONDO 2005 · 2006', righe: ['Fernando Alonso, campione piloti 2005 e 2006', 'Renault, campione costruttori 2005 e 2006'] },
    lavagna: ['P1', 'ALO', 'R25', 'BOX'],
  },
  titolo: 'Museo Renault', accento: 0xf2c21f, accentoCss: GIALLO, accentoTesto: GIALLO_SCURO, luceLed: 0xfff1d6,
  livelli: [
    { nome: 'Piano terra', del: 'del piano terra', tasto: 'PIANO TERRA', sotto: '2002 – 2011', display: '0' },
    { nome: 'Soppalco', del: 'del soppalco', tasto: 'SOPPALCO', sotto: '1977–85 · 2016–20', display: '1' }],
  displaySotto: '-1', vicini: 1, primoLivello: 0, testoEsterno: 'Il boulevard…',
  ordine: ['T1', 'T2', 'T3', 'TI1', 'TI2', 'T4', 'T5', 'T6', 'T7', 'S1', 'S2', 'S3', 'S4'],
  fonteAuto: 'Dati della stagione: Wikipedia inglese (scheda della vettura), controllati sugli arrivi di Jolpica-F1.',
  podcast: '/renault/podcast/renault.m4a', podcastTesto: 'Podcast della Renault',
  creditiFine: '<p><b>Dati</b>: Wikipedia inglese (schede delle vetture e «Renault in Formula One»), controllati con gli arrivi di Jolpica-F1.</p><p><b>Sala, luci e visita</b>: Tutto F1. Lo showroom è ispirato alla tavola di stile approvata da Luca; la losanga e le scritte «Renault F1» sono grafiche semplici disegnate da noi, non il marchio ufficiale.</p>',
  ascensore: { x: 0, z: DATI.porta.z, rot: -PI / 2, vetro: false, partenza: -7.4 },
  ingresso: { id: 'ingresso', tipo: 'sala', nome: 'Il museo', cam: [6.5, 1.75, 16.5], guarda: [28, 2.0, 25], kicker: 'Piano terra', titolo: 'Museo Renault',
    html: '<ul><li>Uno showroom su due livelli con la vetrina sul boulevard. Al piano terra le Renault dal 2002 al 2011 e, sulle due isole, le campioni del mondo R25 (2005) e R26 (2006).</li><li>Al soppalco, con la scala sospesa o l\'ascensore, gli anni del turbo (1977-1985) e la R.S.18 del 2018.</li><li>Usa le frecce qui sotto per passare da una tappa all\'altra, oppure tocca direttamente una vettura o un pannello.</li><li>Davanti a una vettura, trascina il dito per farla girare sulla pedana e usa due dita per avvicinarti.</li></ul>' },
  aree: [
    { x0: 0, x1: 53, z0: 0, z1: 38, y: 0 }, { x0: 53, x1: 56, z0: 0, z1: 12.6, y: 0 }, { x0: 53, x1: 56, z0: 27, z1: 38, y: 0 },
    { x0: DATI.scala.x0, x1: DATI.scala.x1, z0: DATI.scala.zt, z1: DATI.scala.zb, rampa: { asse: 'z', a: DATI.scala.zb, b: DATI.scala.zt, ya: 0, yb: DATI.livelli[1] } },
    { x0: 0, x1: 56, z0: 0, z1: 12, y: DATI.livelli[1] }, { x0: DATI.scala.x0, x1: DATI.scala.x1, z0: 11.9, z1: DATI.scala.zt + 0.01, y: DATI.livelli[1] }
  ],
  segmenti: [],
  cerchi: [],
  materiale(k, base, col, lm) {
    const L = 'L' + k;
    if (base === 'pavimento') { if (!T.resina) T.resina = trameResina(222); return M({ color: 0xeeeeec, map: T.resina, lightMap: lm, lightMapIntensity: LUCE, roughness: 0.1, metalness: 0, envMapIntensity: 0.8 }, L); }
    if (base === 'pedane') return M({ color: 0x1a1a1a, lightMap: lm, lightMapIntensity: LUCE, roughness: 0.22, metalness: 0, envMapIntensity: 0.6 }, L);
    if (base === 'soffitto') return new THREE.MeshBasicMaterial({ color: 0xffffff, lightMap: lm, lightMapIntensity: LUCE * 1.05 });
    return new THREE.MeshBasicMaterial({ color: col || new THREE.Color(0xf7f7f5), lightMap: lm, lightMapIntensity: LUCE * 1.05 });
  },
  extra(k) { extraRenault(k); },
  esterno() { boulevard(); },
  ascensoreFisso() { vanoRenault(); },
  // volo tra i piani: passa negli spazi tra gli stendardi appesi (x 13, 23,5, 32,5, 43, 49,5)
  volo(a, b) { const xm = (a.x + b.x) / 2, x = [7.5, 18.25, 28, 37.75, 46.25, 53].reduce((m, v) => Math.abs(v - xm) < Math.abs(m - xm) ? v : m); return [new THREE.Vector3(x, Math.max(a.y, b.y) + 1.2, 15.5)]; }
};
{
  const D = DATI.dim, Y1 = DATI.livelli[1], sc = DATI.scala, t = DATI.totem;
  MUSEO.segmenti.push([0, 0, D[0], 0, 0, Y1], [0, 0, 0, D[1], 0, Y1], [D[0], 0, D[0], D[1], 0, Y1], [0, D[1], D[0], D[1], 0, 0],
    [sc.x0, sc.zt, sc.x0, sc.zb, 0.2, Y1 - 0.2], [sc.x1, sc.zt, sc.x1, sc.zb, 0.2, Y1 - 0.2], [sc.x0, sc.zt + 0.6, sc.x0, sc.zb, 0, 0],
    [0, DATI.zg, sc.x0, DATI.zg, Y1, Y1], [sc.x1, DATI.zg, D[0], DATI.zg, Y1, Y1],
    [23.6, 9.6, 32.4, 9.6, Y1, Y1], [23.6, 9.6, 23.6, 12, Y1, Y1], [32.4, 9.6, 32.4, 12, Y1, Y1],
    [t.x0, t.z0, t.x1, t.z0, 0, 0], [t.x1, t.z0, t.x1, t.z1, 0, 0], [t.x1, t.z1, t.x0, t.z1, 0, 0], [t.x0, t.z1, t.x0, t.z0, 0, 0]);
  // il vano di vetro dell'ascensore (mezzo cilindro davanti alla porta, su tutti e due i livelli), aperto solo davanti alla porta
  const R = DATI.vano_r;
  for (let a = -PI / 2; a <= PI / 2 + 1e-3; a += 0.12) { if (Math.abs(a) < 0.62) continue; MUSEO.cerchi.push([Math.cos(a) * R, DATI.porta.z + Math.sin(a) * R, 0.06, 0, Y1]); }
}

// ------------------------------------------------------------------ grafiche delle pareti (fatte da noi: scritte, numeri, fasce gialle, foto vere)
// la losanga: due rombi concentrici (grafica semplice, non il marchio ufficiale)
function losanga(g, cx, cy, h, colore) {
  g.save(); g.strokeStyle = colore; g.lineJoin = 'miter';
  for (const [k, lw] of [[1, h * 0.09], [0.58, h * 0.07]]) { g.lineWidth = lw; g.beginPath(); g.moveTo(cx, cy - h / 2 * k); g.lineTo(cx + h * 0.33 * k, cy); g.lineTo(cx, cy + h / 2 * k); g.lineTo(cx - h * 0.33 * k, cy); g.closePath(); g.stroke(); }
  g.restore();
}
function fasciaGialla(P, u, w, y0, h, inclina = 0.35) {
  const m = new THREE.MeshBasicMaterial({ map: testo(512, 1024, (g, W, H) => {
    g.fillStyle = GIALLO; g.beginPath(); const d = W * inclina; g.moveTo(d, 0); g.lineTo(W, 0); g.lineTo(W - d, H); g.lineTo(0, H); g.closePath(); g.fill();
  }), color: new THREE.Color(0.92, 0.92, 0.92), transparent: true, depthWrite: false });
  suParete(P, w, h, u + w / 2, y0 + h / 2, m, 0.008);
}
function scrittaEpoca(P, u, w, y, h, anni, sotto) {
  suParete(P, w, h, u + w / 2, y, MT(1600, Math.round(1600 * h / w), (g, W, H) => {
    g.fillStyle = INCH; g.textBaseline = 'alphabetic';
    g.font = '700 ' + Math.round(H * 0.34) + 'px "Barlow Condensed"'; g.letterSpacing = Math.round(H * 0.01) + 'px'; g.fillText('RENAULT F1', 6, H * 0.36);
    g.font = '600 ' + Math.round(H * 0.3) + 'px "Barlow Condensed"'; g.fillText(anni, 8, H * 0.7); g.letterSpacing = '0px';
    if (sotto) { g.fillStyle = GRIGIO; g.font = '500 ' + Math.round(H * 0.09) + 'px "Barlow"'; g.fillText(sotto, 10, H * 0.92); }
  }, 0.97), 0.012);
}
function extraRenault(k) {
  const D = DATI.dim, Y1 = DATI.livelli[1];
  if (k === 0) {
    const N = { k: 0, o: [0, 0], n: [0, 1] };            // parete nord del piano terra (sotto il soppalco)
    scrittaEpoca(N, 1.2, 11.5, 5.0, 3.6, '2002 – 2011', 'Il ritorno come costruttore e i due titoli');
    // corona d'alloro stilizzata e «champions du monde»
    suParete(N, 6.0, 1.4, 6.9, 2.75, MT(1200, 280, (g, W, H) => {
      g.fillStyle = GIALLO_SCURO; g.font = '700 ' + Math.round(H * 0.36) + 'px "Barlow Condensed"'; g.letterSpacing = '6px'; g.textAlign = 'center'; g.fillText('CHAMPIONS DU MONDE', W / 2, H * 0.45);
      g.font = '600 ' + Math.round(H * 0.32) + 'px "Barlow Condensed"'; g.fillText('2005 – 2006', W / 2, H * 0.86); g.letterSpacing = '0px';
      g.strokeStyle = GIALLO_SCURO; g.lineWidth = 5; for (const s of [-1, 1]) { const cx = W / 2 + s * W * 0.42; for (let i = 0; i < 6; i++) { const a = -1.2 + i * 0.42; g.beginPath(); g.ellipse(cx + s * Math.cos(a) * 26, H * 0.55 - Math.sin(a) * 60, 9, 22, s * a, 0, PI * 2); g.stroke(); } }
    }, 0.97), 0.012);
    fotoSuParete(N, [F('foto_r26.webp', 1.5, 'Giancarlo Fisichella, Renault R26 · 2006')], 14.5, 26.5, 4.4, 4.6);
    fasciaGialla(N, 28.0, 3.2, 0.0, DATI.soffitti[0]);
    suParete(N, 15, 3.4, 39.5, 4.9, MT(1800, 408, (g, W, H) => {
      g.fillStyle = INCH; g.font = '700 ' + Math.round(H * 0.42) + 'px "Barlow Condensed"';
      g.fillText(PANNELLI_TESTO.vittorie + ' vittorie · ' + PANNELLI_TESTO.pole + ' pole', 4, H * 0.42);
      g.font = '500 ' + Math.round(H * 0.13) + 'px "Barlow"'; g.fillStyle = '#2b2a26';
      g.fillText('Titoli costruttori 2005 e 2006 · Alonso campione 2005 e 2006', 6, H * 0.66);
      g.font = 'italic ' + Math.round(H * 0.1) + 'px "Source Serif 4"'; g.fillStyle = GRIGIO;
      g.fillText('Renault costruttore: 1977-1985, 2002-2011, 2016-2020 (Wikipedia)', 6, H * 0.88);
    }, 0.97), 0.012);
    const O = { k: 0, o: [0, D[1]], n: [1, 0] };          // parete ovest, doppia altezza
    fasciaGialla(O, 1.0, 3.6, 0.0, DATI.hr, 0.25);
    scrittaEpoca(O, 6.0, 12, 9.6, 3.8, '2008 – 2011', 'ING, Kubica, Lotus Renault GP');
    // il setto giallo «RENAULT F1 · Musée privé» (le facce verso l'ingresso e verso la sala)
    const t = DATI.totem;
    for (const [P, Lw] of [[{ k: 0, o: [t.x0, t.z1 + 0.001], n: [0, 1] }, t.x1 - t.x0], [{ k: 0, o: [t.x1, t.z0 - 0.001], n: [0, -1] }, t.x1 - t.x0]]) {
      suParete(P, Lw - 0.2, 5.6, Lw / 2, 3.6, MT(512, 1102, (g, W, H) => {
        losanga(g, W / 2, H * 0.17, H * 0.2, NERO_R);
        g.fillStyle = NERO_R; g.textAlign = 'center'; g.font = '700 ' + Math.round(W * 0.27) + 'px "Barlow Condensed"'; g.fillText('RENAULT', W / 2, H * 0.4); g.fillText('F1', W / 2, H * 0.52);
        g.font = '500 ' + Math.round(W * 0.09) + 'px "Barlow"'; g.letterSpacing = '4px'; g.fillText('MUSÉE PRIVÉ', W / 2, H * 0.61); g.letterSpacing = '0px';
      }, 1), 0.006);
    }
    vetrina(); binari(0);
  } else {
    const N = { k: 1, o: [0, 0], n: [0, 1] };            // parete nord del soppalco
    scrittaEpoca(N, 1.8, 10.5, 4.9, 2.9, '1977 – 1985', 'Gli anni del turbo');
    fotoSuParete(N, [F('foto_rs10.webp', 1.82, 'Jean-Pierre Jabouille, Renault RS10 · 1979')], 13.5, 26.5, 4.3, 3.9);
    fasciaGialla(N, 29.0, 2.6, 0.0, 7.0);
    suParete(N, 9.5, 3.0, 36.6, 5.4, MT(1500, 474, (g, W, H) => {
      g.fillStyle = INCH; g.font = '700 ' + Math.round(H * 0.36) + 'px "Barlow Condensed"'; g.fillText('Il primo turbo', 4, H * 0.36);
      g.font = '500 ' + Math.round(H * 0.12) + 'px "Barlow"'; g.fillStyle = '#2b2a26';
      a_capo(g, 'Nel 1977 la RS01 è la prima Formula 1 con il motore turbo; nel 1979 la RS10 vince a Digione la prima gara di una turbo.', 6, H * 0.56, W - 12, H * 0.15);
    }, 0.97), 0.012);
    scrittaEpoca(N, 42.0, 9.0, 4.9, 2.7, '2016 – 2020', 'Di nuovo costruttore');
    fotoSuParete(N, [F('foto_motore.webp', 1.5, 'Motore Renault di Formula 1')], 52.2, 55.6, 4.2, 2.4);
    parapetto(0, DATI.zg, DATI.scala.x0, DATI.zg, Y1);
    parapetto(DATI.scala.x1, DATI.zg, D[0], DATI.zg, Y1);
    scala(); binari(1); salotto();
  }
}
// il salotto del soppalco (come nella tavola: «lounge privato»), affacciato sulla sala
function salotto() {
  const y = DATI.livelli[1], mD = new THREE.MeshStandardMaterial({ color: 0x2d2d2f, roughness: 0.85 }), mC = new THREE.MeshStandardMaterial({ color: 0x3b3b3e, roughness: 0.8 }), mT = new THREE.MeshStandardMaterial({ color: 0xf2c21f, roughness: 0.4 });
  for (const x of [25.2, 30.8]) {
    scatola(3.0, 0.42, 0.95, mD, x, y + 0.21, 10.2); scatola(3.0, 0.45, 0.22, mC, x, y + 0.62, 9.82); scatola(0.2, 0.62, 0.95, mC, x - 1.42, y + 0.31, 10.2); scatola(0.2, 0.62, 0.95, mC, x + 1.42, y + 0.31, 10.2);
  }
  const t = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 0.06, 32), mT); t.position.set(28, y + 0.42, 10.4); sala.add(t);
  const g = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.4, 10), mD); g.position.set(28, y + 0.2, 10.4); sala.add(g);
}
// ------------------------------------------------------------------ vetro, acciaio, scala, binari dei faretti
let mVetro = null, mAcciaio = null;
function materialiVetro() {
  if (mVetro) return;
  mVetro = new THREE.MeshStandardMaterial({ color: 0xd6e4ea, roughness: 0.04, metalness: 0, transparent: true, opacity: 0.07, depthWrite: false, side: THREE.DoubleSide, envMapIntensity: 0.35 });
  mAcciaio = new THREE.MeshStandardMaterial({ color: 0xb9bdc2, roughness: 0.3, metalness: 0.5 });
}
function parapetto(ax, az, bx, bz, y) {
  materialiVetro();
  const L = Math.hypot(bx - ax, bz - az), cx = (ax + bx) / 2, cz = (az + bz) / 2, r = Math.atan2(bx - ax, bz - az) + PI / 2;
  const v = piano(L, 1.05, mVetro, cx, y + 0.55, cz, r); v.renderOrder = 3; v.userData.noRay = true;
  const c = scatola(L, 0.05, 0.07, mAcciaio, cx, y + 1.1, cz); c.rotation.y = r; c.userData.noRay = true;
  const n = Math.max(1, Math.round(L / 1.6));
  for (let i = 0; i <= n; i++) { const t = i / n, p = scatola(0.04, 1.1, 0.04, mAcciaio, ax + (bx - ax) * t, y + 0.55, az + (bz - az) * t); p.userData.noRay = true; }
}
function vetrina() {
  materialiVetro();
  const D = DATI.dim, H = DATI.hr, z = D[1];
  const v = piano(D[0], H, mVetro, D[0] / 2, H / 2, z - 0.02, PI); v.renderOrder = 3; v.userData.noRay = true;
  const mT = new THREE.MeshBasicMaterial({ color: 0x3a3c3e });
  for (let i = 0; i <= 14; i++) scatola(0.1, H, 0.16, mT, i * D[0] / 14, H / 2, z, sala).userData.noRay = true;
  for (const y of [0.06, 4.4, DATI.soffitti[0], H - 0.25]) scatola(D[0], 0.1, 0.14, mT, D[0] / 2, y, z, sala).userData.noRay = true;
}
function scala() {
  materialiVetro();
  const sc = DATI.scala, Y1 = DATI.livelli[1], n = 44, L = sc.zb - sc.zt, d = L / n;
  const mG = new THREE.MeshStandardMaterial({ color: 0x2b2b2b, roughness: 0.5 }), mL = new THREE.MeshBasicMaterial({ color: new THREE.Color(1, 0.95, 0.85).multiplyScalar(1.3) });
  const geo = new THREE.BoxGeometry(sc.x1 - sc.x0, 0.06, d + 0.02), im = new THREE.InstancedMesh(geo, mG, n), m4 = new THREE.Matrix4();
  for (let k = 0; k < n; k++) { const z = sc.zb - d * (k + 0.5), y = Y1 * (k + 1) / n - 0.03; m4.makeTranslation((sc.x0 + sc.x1) / 2, y, z); im.setMatrixAt(k, m4); }
  im.userData.noRay = true; sala.add(im);
  // longherone nero e striscia di luce sotto i gradini
  const lungo = Math.hypot(L, Y1), ang = Math.atan2(Y1, L);
  for (const x of [sc.x0 - 0.06, sc.x1 + 0.06]) { const s = scatola(0.1, 0.42, lungo, new THREE.MeshStandardMaterial({ color: 0x151515, roughness: 0.4 }), x, Y1 / 2 - 0.12, (sc.zb + sc.zt) / 2); s.rotation.x = ang; s.userData.noRay = true; }
  const st = scatola(0.04, 0.02, lungo, mL, sc.x0 - 0.12, Y1 / 2 - 0.34, (sc.zb + sc.zt) / 2); st.rotation.x = ang; st.userData.noRay = true;
  // parapetto di vetro sul lato verso la sala
  const v = new THREE.Mesh(new THREE.PlaneGeometry(lungo, 1.05), mVetro); v.position.set(sc.x0 - 0.02, Y1 / 2 + 0.55, (sc.zb + sc.zt) / 2); v.rotation.set(-ang, PI / 2, 0, 'YXZ'); v.renderOrder = 3; v.userData.noRay = true; sala.add(v);
  const c = scatola(0.06, 0.05, lungo, mAcciaio, sc.x0 - 0.02, Y1 / 2 + 1.1, (sc.zb + sc.zt) / 2); c.rotation.x = ang; c.userData.noRay = true;
}
function binari(k) {
  // binari neri sotto il soffitto con i faretti (la loro luce è già cotta)
  const D = DATI.dim, mB = new THREE.MeshBasicMaterial({ color: 0x161616 }), mF = new THREE.MeshBasicMaterial({ color: new THREE.Color(1, 0.97, 0.9).multiplyScalar(1.8) });
  const righe = k === 0 ? [[DATI.soffitti[0], [3.5, 9.0]], [DATI.hr, [16.0, 22.5, 29.0, 35.0]]] : [[DATI.hr, [3.0, 8.5]]];
  for (const [y, zz] of righe) for (const z of zz) {
    scatola(D[0] - 6, 0.05, 0.06, mB, D[0] / 2, y - 0.04, z).userData.noRay = true;
    for (let x = 5; x < D[0] - 3; x += 3.85) { const f = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.08, 0.22, 10), mB); f.position.set(x, y - 0.2, z); f.userData.noRay = true; sala.add(f); const l = new THREE.Mesh(new THREE.CircleGeometry(0.06, 12), mF); l.rotation.x = PI / 2; l.position.set(x, y - 0.312, z); l.userData.noRay = true; sala.add(l); }
  }
}
// ------------------------------------------------------------------ il vano di vetro dell'ascensore e le porte sulle pareti
function vanoRenault() {
  materialiVetro();
  const R = DATI.vano_r, z0 = DATI.porta.z, H = DATI.hr, g = new THREE.Group(); sala.add(g);
  const mV = new THREE.MeshPhysicalMaterial({ color: 0xdfeceb, roughness: 0.05, metalness: 0, transparent: true, opacity: 0.16, depthWrite: false, side: THREE.DoubleSide });
  const ap = 0.62;
  const arco = (a0, a1, y0, y1) => { const geo = new THREE.CylinderGeometry(R, R, y1 - y0, 32, 1, true, a0, a1 - a0); const m = new THREE.Mesh(geo, mV); m.position.set(0, (y0 + y1) / 2, z0); m.renderOrder = 3; m.userData.noRay = true; g.add(m); };
  // CylinderGeometry: angolo 0 su +z, cresce verso +x. La porta guarda +x (angolo PI/2): vetro da 0 a PI, tranne la porta
  for (const y of DATI.livelli) { arco(0, PI / 2 - ap, y, y + 3.0); arco(PI / 2 + ap, PI, y, y + 3.0); arco(PI / 2 - ap, PI / 2 + ap, y + 2.5, y + 3.0); }
  arco(0, PI, 3.0, DATI.livelli[1]); arco(0, PI, DATI.livelli[1] + 3.0, H);
  for (const y of [...DATI.livelli.map(v => v + 0.04), ...DATI.livelli.map(v => v + 2.5), DATI.soffitti[0], H - 0.15]) { const t = new THREE.Mesh(new THREE.TorusGeometry(R, 0.045, 8, 48, PI), mAcciaio); t.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(new THREE.Vector3(0, 0, 1), new THREE.Vector3(1, 0, 0), new THREE.Vector3(0, 1, 0))); t.position.set(0, y, z0); t.userData.noRay = true; g.add(t); }
  for (const a of [0.02, 0.55, PI / 2 - ap, PI / 2 + ap, PI - 0.55, PI - 0.02]) { const c = new THREE.Mesh(new THREE.BoxGeometry(0.07, H, 0.07), mAcciaio); c.position.set(Math.sin(a) * R, H / 2, z0 + Math.cos(a) * R); c.userData.noRay = true; g.add(c); }
  // a ogni livello: cornice d'acciaio della porta, display rosso e la scritta ASCENSORE
  for (let k = 0; k < NL; k++) {
    const y = Y(k), pg = new THREE.Group(); pg.position.set(0, y, z0); pg.rotation.y = PI / 2; sala.add(pg);
    scatola(0.08, 2.42, 0.06, mAcciaio, -0.64, 1.21, 0.02, pg); scatola(0.08, 2.42, 0.06, mAcciaio, 0.64, 1.21, 0.02, pg); scatola(1.36, 0.08, 0.06, mAcciaio, 0, 2.38, 0.02, pg);
    const dsp = piano(0.36, 0.18, creaDisplay(), 0, 2.72, 0.035, 0, 0, pg); dsp.userData.noRay = true;
    scatola(0.42, 0.24, 0.02, new THREE.MeshBasicMaterial({ color: 0x111111 }), 0, 2.72, 0.02, pg);
    const scr = testo(512, 96, g2 => { g2.font = '600 56px "Barlow Condensed"'; g2.letterSpacing = '12px'; g2.textAlign = 'center'; g2.textBaseline = 'middle'; g2.fillStyle = '#8a857b'; g2.fillText('ASCENSORE', 262, 50); });
    piano(1.0, 0.19, new THREE.MeshBasicMaterial({ map: scr, transparent: true, depthWrite: false }), 0, 3.0, 0.02, 0, 0, pg).userData.noRay = true;
    // il vano dietro la porta (scuro), perché la cabina non si veda «sospesa» quando è a un altro piano
    scatola(1.3, 2.5, 0.05, new THREE.MeshBasicMaterial({ color: 0x0c0c0c }), 0, 1.25, -2.9, pg);
  }
}
// ------------------------------------------------------------------ fuori: il boulevard parigino (cielo, alberi, palazzi di pietra con i balconi)
function facciataTex() {
  const W = 2048, H = 1024, c = cnv(W, H), g = c.getContext('2d');
  g.fillStyle = '#d9ccb2'; g.fillRect(0, 0, W, H);
  // tetto in ardesia (mansarda) con abbaini
  g.fillStyle = '#5d6670'; g.fillRect(0, 0, W, H * 0.16);
  for (let x = 30; x < W; x += 128) { g.fillStyle = '#e8ddc7'; g.fillRect(x + 24, H * 0.05, 52, H * 0.11); g.fillStyle = '#3c4650'; g.fillRect(x + 32, H * 0.07, 36, H * 0.08); }
  // cornicione
  g.fillStyle = '#c9bb9f'; g.fillRect(0, H * 0.16, W, 14);
  for (let p = 0; p < 6; p++) {
    const y0 = H * 0.2 + p * H * 0.13;
    for (let x = 30; x < W; x += 128) {
      g.fillStyle = '#2f3a44'; g.fillRect(x + 30, y0, 44, H * 0.09);
      g.fillStyle = 'rgba(255,255,255,0.18)'; g.fillRect(x + 32, y0 + 2, 18, H * 0.085);
      if (p === 1 || p === 4) { g.strokeStyle = '#1e1e1e'; g.lineWidth = 3; g.strokeRect(x + 22, y0 + H * 0.07, 60, H * 0.03); for (let k = 0; k < 6; k++) { g.beginPath(); g.moveTo(x + 24 + k * 11, y0 + H * 0.07); g.lineTo(x + 24 + k * 11, y0 + H * 0.1); g.stroke(); } }
      g.fillStyle = '#cbbd9f'; g.fillRect(x + 26, y0 - 6, 52, 6);
    }
  }
  // piano terra con le vetrine dei negozi
  g.fillStyle = '#c8b99a'; g.fillRect(0, H * 0.9, W, H * 0.1);
  for (let x = 20; x < W; x += 256) { g.fillStyle = '#3d4a50'; g.fillRect(x, H * 0.91, 200, H * 0.09); g.fillStyle = ['#7a1f24', '#244a6b', '#2f5a3b', '#6b4b24'][(x / 256 | 0) % 4]; g.fillRect(x, H * 0.905, 200, 12); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = THREE.RepeatWrapping; t.anisotropy = ANISO; return t;
}
function boulevard() {
  const D = DATI.dim, zv = D[1];
  // cielo
  const cielo = cnv(1024, 512), gc = cielo.getContext('2d'), gr = gc.createLinearGradient(0, 0, 0, 512);
  gr.addColorStop(0, '#7fa8d6'); gr.addColorStop(0.5, '#b9d0e8'); gr.addColorStop(1, '#eef1ef'); gc.fillStyle = gr; gc.fillRect(0, 0, 1024, 512);
  for (let i = 0; i < 120; i++) { const x = Math.random() * 1024, y = 40 + Math.random() * 160, r = 10 + Math.random() * 26, gg = gc.createRadialGradient(x, y, 0, x, y, r); gg.addColorStop(0, 'rgba(255,255,255,0.5)'); gg.addColorStop(1, 'rgba(255,255,255,0)'); gc.fillStyle = gg; gc.beginPath(); gc.ellipse(x, y, r * 2.2, r * 0.6, 0, 0, PI * 2); gc.fill(); }
  const ct = new THREE.CanvasTexture(cielo); ct.colorSpace = THREE.SRGBColorSpace;
  const cupola = new THREE.Mesh(new THREE.SphereGeometry(900, 32, 16), new THREE.MeshBasicMaterial({ map: ct, side: THREE.BackSide, depthWrite: false, fog: false })); cupola.position.set(D[0] / 2, -60, zv); cupola.userData.noRay = true; esterno.add(cupola);
  // marciapiede, strada, marciapiede di fronte
  const pz = (z0, z1, col, y = -0.02) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(400, z1 - z0), new THREE.MeshBasicMaterial({ color: col })); m.rotation.x = -PI / 2; m.position.set(D[0] / 2, y, (z0 + z1) / 2); m.userData.noRay = true; esterno.add(m); };
  pz(zv, zv + 7, 0xbdb7ab); pz(zv + 7, zv + 27, 0x4c4f53, -0.12); pz(zv + 27, zv + 34, 0xbdb7ab);
  for (let x = -180; x < 240; x += 6) { const s = new THREE.Mesh(new THREE.PlaneGeometry(3, 0.18), new THREE.MeshBasicMaterial({ color: 0xe9e6dc })); s.rotation.x = -PI / 2; s.position.set(x, -0.1, zv + 17); esterno.add(s); }
  // palazzi di fronte e ai lati
  const fac = facciataTex(); fac.repeat.set(4, 1);
  const pal = new THREE.Mesh(new THREE.PlaneGeometry(420, 26), new THREE.MeshBasicMaterial({ map: fac })); pal.position.set(D[0] / 2, 13, zv + 34); pal.rotation.y = PI; pal.userData.noRay = true; esterno.add(pal);
  // alberi del boulevard (platani): tronco e chioma a palle
  const chioma = new THREE.IcosahedronGeometry(1, 2), mC = new THREE.MeshBasicMaterial({ color: 0x55703c }), mC2 = new THREE.MeshBasicMaterial({ color: 0x46602f }), mT = new THREE.MeshBasicMaterial({ color: 0x6a5f50 });
  for (const zz of [zv + 5.5, zv + 28.5]) for (let x = -60; x < 120; x += 9) {
    const h = 9 + Math.random() * 2;
    const t = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.25, h * 0.55, 6), mT); t.position.set(x, h * 0.27, zz); esterno.add(t);
    for (let k = 0; k < 3; k++) { const c = new THREE.Mesh(chioma, k % 2 ? mC : mC2); c.scale.set(2.6 + Math.random(), 2.2 + Math.random() * 0.8, 2.6 + Math.random()); c.position.set(x + (Math.random() - 0.5) * 2, h * 0.68 + Math.random() * 1.5, zz + (Math.random() - 0.5) * 2); esterno.add(c); }
  }
  // lampioni
  const mL = new THREE.MeshBasicMaterial({ color: 0x1d2a26 }), mLuce = new THREE.MeshBasicMaterial({ color: 0xfff3d0 });
  for (let x = -40; x < 110; x += 18) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.1, 4.2, 8), mL); p.position.set(x + 4.5, 2.1, zv + 6.6); esterno.add(p); const l = new THREE.Mesh(new THREE.SphereGeometry(0.22, 10, 8), mLuce); l.position.set(x + 4.5, 4.3, zv + 6.6); esterno.add(l); }
  esterno.traverse(o => { o.userData.noRay = true; });
}
