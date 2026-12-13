
// =================================================================== MUSEO TYRRELL v2: come la v1 (deposito di legname, due sale) col «salto di qualità» del Williams v4:
// legno vero Poly Haven, luce cotta in alta definizione, arredo cotto in Blender (paletti, vetrine, podio, schermo, stendardi, angolo box, legname), tasto HD, vista HD, foto.
// Sala 1: 1969-1977 (isole Matra MS80, 003, 006). Sala 2: 1976-1998, al centro la P34 a sei ruote in evidenza.
const NAVY = '#0f2350', BLU_T = '#1d3f8f';
//%%DATI%%

const MUSEO = {
  titolo: 'Museo Tyrrell', accento: 0x1d3f8f, accentoCss: BLU_T, accentoTesto: BLU_T, luceLed: 0xffd9a8,
  livelli: [
    { nome: 'Sala 1 · 1969 – 1977', del: 'della sala 1', tasto: 'MUSEO', sotto: 'Sala 1 · 1969 – 1977', display: '1' },
    { nome: 'Sala 2 · 1976 – 1998', del: 'della sala 2', display: '1' }],
  displaySotto: '-1', vicini: 1, primoLivello: 0, testoEsterno: 'Il deposito di legname…',
  titoloPulsantiera: 'TYRRELL · MUSEO', suggPulsantiera: 'Tocca «MUSEO» sulla pulsantiera', etichettaAscensore: 'Tocca per tornare all\'ascensore',
  salaDi, passaggio,
  ordine: ORDINE,
  fonteAuto: 'Dati: Wikipedia inglese (scheda della vettura e stagioni), controllati sugli arrivi di Jolpica-F1.',
  podcast: '/tyrrell/podcast/tyrrell.m4a', podcastTesto: 'Podcast della Tyrrell',
  creditiFine: CREDITI_FINE,
  ascensore: { x: DATI.vano.x1 + 0.15, z: DATI.porta.z, rot: -PI / 2, vetro: true, partenza: -7.4 },
  ingresso: INGRESSO,
  aree: [], segmenti: [], cerchi: (DATI.ostacoli ? [].concat(...Object.values(DATI.ostacoli)) : []).map(c => [c[0], c[1], c[2], 0, 0]),
  materiale(k, base, col, lm) {
    const L = 'L' + k;
    if (base === 'pavimento') return pavimentoVero(M({ color: 0xffffff, lightMap: lm, lightMapIntensity: LUCE, roughness: 1.0, metalness: 0, envMapIntensity: 0.3 }, L), MUSEO.hd.pav);
    if (base === 'pedane') return M({ color: 0x232325, lightMap: lm, lightMapIntensity: LUCE, roughness: 0.35, metalness: 0, envMapIntensity: 0.5 }, L);
    if (base === 'soffitto') { if (!T.tetto) { T.tetto = trameAssi(false, 20); T.tetto.repeat.set(1 / 4, 1 / 4); } return new THREE.MeshBasicMaterial({ map: T.tetto, color: new THREE.Color(1, 1, 1), lightMap: lm, lightMapIntensity: LUCE * 1.05 }); }
    // pareti: assi di legno (Z e X) e montanti più scuri
    const TIPI = [['754f31', 'assi', 0], ['754f32', 'assi', 1], ['4c301c', 'mont', 0], ['4c301e', 'mont', 1]];
    let tipo = TIPI[0];
    if (col) { let bd = 1e9; for (const t of TIPI) { const c = new THREE.Color('#' + t[0]), d = Math.abs(c.r - col.r) + Math.abs(c.g - col.g) + Math.abs(c.b - col.b); if (d < bd) { bd = d; tipo = t; } } }
    // assi vere (Poly Haven, CC0): tavole chiare per le pareti, tavole vecchie e scure per i montanti
    const m = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.05, 1.05, 1.05), lightMap: lm, lightMapIntensity: LUCE * 1.02 });
    return muroVero(m, tipo[1] === 'mont' ? 'pbr_assi_scure.webp' : 'pbr_assi_muro.webp', 1 / 2.5, !!tipo[2]);
  },
  extra(k) { extraTyrrell(k); },
  esterno() { },
  ascensoreFisso() { ascensoreTyrrell(); },
  volo(a, b) { return [new THREE.Vector3((a.x + b.x) / 2 + 2, Math.max(a.y, b.y) + 0.6, 14)]; }
};
{
  const { aree, seg } = areeESegmenti(DATI.montanti);
  MUSEO.aree.push(...aree); MUSEO.segmenti.push(...seg);
}
let mLegno = null, mLegnoScuro = null, mFerro = null;
function materialiLegno() {
  if (mLegno) return;
  mLegno = new THREE.MeshStandardMaterial({ map: trameAssi(false, 30), color: 0xffffff, roughness: 0.85 });
  mLegnoScuro = new THREE.MeshStandardMaterial({ color: 0x5a3c22, roughness: 0.85 });
  mFerro = new THREE.MeshStandardMaterial({ color: 0x3a3c3e, roughness: 0.5, metalness: 0.45 });
}
function trave(a, b, s, m) {
  const L = a.distanceTo(b), t = new THREE.Mesh(new THREE.BoxGeometry(s, s, L), m);
  t.position.copy(a).add(b).multiplyScalar(0.5); t.lookAt(b); t.userData.noRay = true; sala.add(t); return t;
}
// capriate di legno a monaco (tirante, puntoni, monaco, saette) sopra i montanti, e arcarecci lungo la sala
function capriateLegno() {
  const D = DATI.dim[1], H = DATI.gronda, HC = DATI.hr;
  for (const [x0, x1] of DATI.sale) {
    for (let x = x0 + 6.0; x < x1 - 1; x += 6.0) {
      const V = (z, y) => new THREE.Vector3(x, y, z), yt = H - 0.15;
      trave(V(0.15, yt), V(D - 0.15, yt), 0.3, mLegnoScuro);
      trave(V(0.15, H + 0.05), V(D / 2, HC - 0.25), 0.32, mLegnoScuro); trave(V(D / 2, HC - 0.25), V(D - 0.15, H + 0.05), 0.32, mLegnoScuro);
      trave(V(D / 2, yt), V(D / 2, HC - 0.25), 0.26, mLegnoScuro);
      for (const s of [-1, 1]) { const zp = D / 2 + s * D / 4.2, yp = H + (HC - H) * (1 - Math.abs(zp - D / 2) / (D / 2)) - 0.2; trave(V(D / 2, yt + 0.4), V(zp, yp), 0.2, mLegnoScuro); }
    }
    for (const t of [0.2, 0.45, 0.7]) for (const f of [0, 1]) {
      const z = f === 0 ? D / 2 * t : D - D / 2 * t, y = H + (HC - H) * t - 0.28;
      trave(new THREE.Vector3(x0 + 0.2, y, z), new THREE.Vector3(x1 - 0.2, y, z), 0.18, mLegnoScuro);
    }
    trave(new THREE.Vector3(x0 + 0.2, HC - 0.35, D / 2), new THREE.Vector3(x1 - 0.2, HC - 0.35, D / 2), 0.26, mLegnoScuro);
  }
}
// cataste di assi (come agli angoli della tavola): tavole impilate con i listelli
function catasta(x, z, ry, lung = 3.0, alto = 1.6) {
  const g = gruppoA(x, z, ry);
  const strati = Math.round(alto / 0.16);
  for (let i = 0; i < strati; i++) {
    const y = 0.08 + i * 0.16;
    if (i % 3 === 2) { for (const sx of [-1, 0, 1]) scatola(0.08, 0.06, 1.2, mLegnoScuro, sx * lung * 0.38, y, 0, g); continue; }
    for (let j = 0; j < 5; j++) scatola(lung * (0.96 + hash(i, j, 3) * 0.08), 0.1, 0.22, mLegno, (hash(i, j, 4) - 0.5) * 0.12, y, -0.48 + j * 0.24, g);
  }
  g.traverse(o => { o.userData.noRay = true; });
  ostacoloRett(x, z, Math.abs(Math.cos(ry)) * lung + Math.abs(Math.sin(ry)) * 1.25, Math.abs(Math.sin(ry)) * lung + Math.abs(Math.cos(ry)) * 1.25);
}
function ruotaCarro(x, z, ry) {   // vecchia ruota di carro appoggiata alla parete (tavola, parete ovest)
  const g = gruppoA(x, z, ry);
  const cer = new THREE.Mesh(new THREE.TorusGeometry(0.62, 0.05, 8, 40), mLegnoScuro); g.add(cer);
  const fer = new THREE.Mesh(new THREE.TorusGeometry(0.665, 0.02, 6, 40), mFerro); g.add(fer);
  const mozzo = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.18, 14), mLegnoScuro); mozzo.rotation.x = PI / 2; g.add(mozzo);
  for (let i = 0; i < 12; i++) { const r = new THREE.Mesh(new THREE.BoxGeometry(0.035, 0.6, 0.035), mLegnoScuro); r.rotation.z = i * PI / 6; r.position.set(Math.sin(i * PI / 6) * -0.31, Math.cos(i * PI / 6) * 0.31, 0); g.add(r); }
  g.position.y = 0.68; g.rotation.x = -0.12;
  g.traverse(o => { o.userData.noRay = true; });
  ARREDI.push([x, z, 0.4, 0, 0]);
}
// striscione blu con la scritta (grafica nostra)
function striscione(P, w, h, u, y, riga1, riga2) {
  cartello(P, w, h, u, y, (g, W, H) => {
    g.fillStyle = NAVY; g.fillRect(0, 0, W, H);
    g.strokeStyle = 'rgba(255,255,255,0.5)'; g.lineWidth = 3; g.strokeRect(14, 14, W - 28, H - 28);
    g.fillStyle = '#ffffff'; g.textAlign = 'center'; g.font = 'italic 700 ' + Math.round(H * (riga2 ? 0.46 : 0.6)) + 'px "Barlow Condensed"'; g.letterSpacing = '2px';
    g.fillText(riga1, W / 2, H * (riga2 ? 0.55 : 0.7));
    if (riga2) { g.font = '600 ' + Math.round(H * 0.17) + 'px "Barlow Condensed"'; g.letterSpacing = '8px'; g.fillText(riga2, W / 2, H * 0.83); }
    g.letterSpacing = '0px';
  }, 1.0, 0.05);
}
function tabellone(P, w, h, u, y, titolo, righe) {
  cartello(P, w, h, u, y, (g, W, Hh) => {
    g.fillStyle = NAVY; g.fillRect(0, 0, W, Hh);
    g.fillStyle = '#ffffff'; g.font = '700 ' + Math.round(Hh * 0.13) + 'px "Barlow Condensed"'; g.letterSpacing = '3px'; g.fillText(titolo.toUpperCase(), 50, Hh * 0.2); g.letterSpacing = '0px';
    g.fillStyle = '#d8e0f0'; g.font = '500 ' + Math.round(Hh * 0.068) + 'px "Barlow"';
    let yy = Hh * 0.34; for (const r of righe) yy = a_capo(g, r, 50, yy, W - 100, Hh * 0.088) + Hh * 0.025;
  }, 1.0, 0.05);
}
// il portone del deposito tra le due sale: cornice di travi e l'anta scorrevole aperta, appoggiata alla parete
function portone() {
  const [vx0, vx1, vz0, vz1, vh] = DATI.varco;
  for (const x of [vx0 - 0.1, vx1 + 0.1]) {
    for (const z of [vz0 - 0.15, vz1 + 0.15]) scatola(0.24, vh + 0.3, 0.3, mLegnoScuro, x, (vh + 0.3) / 2, z).userData.noRay = true;
    scatola(0.24, 0.4, vz1 - vz0 + 0.6, mLegnoScuro, x, vh + 0.2, (vz0 + vz1) / 2).userData.noRay = true;
  }
  // anta scorrevole aperta (lato sala 1), con il binario in alto
  const g = new THREE.Group(); g.position.set(vx0 - 0.16, 0, vz1 + 4.4); sala.add(g);
  const anta = new THREE.Mesh(new THREE.BoxGeometry(0.08, vh - 0.1, 8.2), new THREE.MeshStandardMaterial({ map: trameAssi(true, 25), roughness: 0.85 })); anta.position.y = (vh - 0.1) / 2 + 0.05; g.add(anta);
  for (const y of [0.6, vh / 2, vh - 0.7]) scatola(0.1, 0.18, 8.1, mLegnoScuro, -0.04, y, 0, g);
  scatola(0.1, 0.12, 17, mFerro, -0.06, vh + 0.05, -4.2, g);
  g.traverse(o => { o.userData.noRay = true; });
  MUSEO.segmenti.push([vx0 - 0.3, vz1 + 0.2, vx0 - 0.3, vz1 + 8.6, 0, 0]);
}
function extraTyrrell(k) {
  materialiLegno();
  const D = DATI.dim[1], [x0, x1] = DATI.sale[k];
  const N = { k, o: [x0, 0], n: [0, 1] }, S = { k, o: [x1, D], n: [0, -1] }, O = { k, o: [x0, D], n: [1, 0] }, E = { k, o: [x1, 0], n: [-1, 0] };
  if (k === 0) {
    fotoParete(N, 'foto_ken1973.webp', 1.57, 'Ken Tyrrell ai box · Zolder 1973', 13.2, 19.8, 3.3, 1.9);
    striscione(N, 6.4, 1.6, 31.5, 3.4, 'Tyrrell', 'RACING ORGANISATION');
    tabellone(S, 11.0, 3.4, 24.0, 2.9, PANNELLO_KEN[0], PANNELLO_KEN[1]);
    fotoParete(S, 'foto_ken_p34.webp', 1.45, 'Ken Tyrrell con la sei ruote · Silverstone', 32.0, 40.0, 3.0, 2.3);
    striscione(O, 9.0, 1.4, 14.0, 6.4, 'Tyrrell', 'PRIVATE MUSEUM · 1970 – 1998');
    striscione(E, 7.4, 0.9, 14.0, 6.45, 'Sala 2 · 1976 – 1998  →');
    catasta(3.2, D - 1.0, 0, 3.6, 1.8); catasta(45.2, D - 1.0, 0, 3.6, 1.4); catasta(45.6, 1.0, 0, 3.0, 2.0); catasta(1.2, 4.2, PI / 2, 2.8, 1.2);
    ruotaCarro(11.0, D - 0.35, 0);
    finestreVive(0.6, '#3b2a1a', 1.25); lucernariVivi('#3b2a1a', 1.3); lampade(0x1f2a25, 6.0); capriateLegno(); portone();
  } else {
    striscione(N, 4.6, 1.4, x0 === 0 ? 0 : 62.6 - x0, 3.4, 'Tyrrell');
    striscione(N, 4.6, 1.4, 74.6 - x0, 3.4, 'Tyrrell');
    tabellone(O, 6.2, 3.6, D - 4.2, 3.0, NUMERI_TYRRELL[0], NUMERI_TYRRELL.slice(1));   // sulla parete ovest: davanti alla sud ora c'è l'angolo box
    striscione(E, 10.0, 2.0, 14.0, 7.9, 'Tyrrell', '1970 – 1998');
    striscione(O, 7.4, 0.9, 14.0, 6.45, '←  Sala 1 · 1969 – 1977');
    // la P34 «in evidenza»: lo striscione appeso sopra l'isola
    const p = DATI.posti.P34;
    const sc = new THREE.Mesh(new THREE.PlaneGeometry(7.0, 1.3), MT(1600, 297, (g, W, H) => {
      g.fillStyle = NAVY; g.fillRect(0, 0, W, H); g.fillStyle = '#ffffff'; g.textAlign = 'center'; g.font = '700 ' + Math.round(H * 0.5) + 'px "Barlow Condensed"'; g.letterSpacing = '14px'; g.fillText('SEI RUOTE · P34', W / 2, H * 0.68); g.letterSpacing = '0px';
    }, 1.0));
    sc.material.side = THREE.DoubleSide; sc.position.set(p.x, 7.6, p.z); sc.userData.noRay = true; sala.add(sc);
    for (const s of [-1, 1]) { const f = new THREE.Mesh(new THREE.CylinderGeometry(0.01, 0.01, 1.2, 4), new THREE.MeshBasicMaterial({ color: 0x222222 })); f.position.set(p.x + s * 3.2, 8.85, p.z); sala.add(f); }
  }
  targhe(n => ({ T001: 'Tyrrell 001 · 1970', T002: 'Tyrrell 002 · 1971', T007: 'Tyrrell 007 · 1974', T008: 'Tyrrell 008 · 1978', T015: 'Tyrrell 015 · 1986', T019: 'Tyrrell 019 · 1990', T021: 'Tyrrell 021 · 1993', T022: 'Tyrrell 022 · 1994' })[n] && DATI.posti[n].livello === k ? ({ T001: 'Tyrrell 001 · 1970', T002: 'Tyrrell 002 · 1971', T007: 'Tyrrell 007 · 1974', T008: 'Tyrrell 008 · 1978', T015: 'Tyrrell 015 · 1986', T019: 'Tyrrell 019 · 1990', T021: 'Tyrrell 021 · 1993', T022: 'Tyrrell 022 · 1994' })[n] : null, '#1d1d1f', '#efe9dc');
  for (const c of ARREDI.splice(0)) MUSEO.cerchi.push(c);
}
function ascensoreTyrrell() {
  materialiLegno();
  vanoVetro(mFerro, (g, W, H) => {
    g.fillStyle = NAVY; g.fillRect(0, 0, W, H);
    g.fillStyle = '#ffffff'; g.textAlign = 'center'; g.font = 'italic 700 ' + Math.round(H * 0.45) + 'px "Barlow Condensed"'; g.fillText('Tyrrell', W / 2, H * 0.55);
    g.font = '600 ' + Math.round(H * 0.16) + 'px "Barlow Condensed"'; g.letterSpacing = '6px'; g.fillText('PRIVATE MUSEUM · 1970 – 1998', W / 2, H * 0.84); g.letterSpacing = '0px';
  });
}

// ------------------------------------------------------------------ testi dell'arredo (Wikipedia inglese e Jolpica-F1, controllati il 13/12/2026)
MUSEO.hd = {
  firma: 'TYRRELL', schermo: 'TYRRELL · 1970 – 1998', fileFoto: 'tutto-f1-museo-tyrrell.jpg', guadagno: 1.25, riflesso: 0.3,
  colori: { fondo: '#0f2350', accento: '#2f66c8', chiaro: '#a9c1ef' },
  pav: { diff: 'pbr_pav_diff.webp', nor: 'pbr_pav_nor.webp', rough: 'pbr_pav_rough.webp', rip: 1 / 2.5, rilievo: 0.6, ruvido: 1.0 },
  stendardi: [
    ['1970', 'LA PRIMA TYRRELL', ['la 001 esordisce', 'al GP del Canada', '1970']],
    ['1', 'TITOLO COSTRUTTORI', ['1971', '', 'sette vittorie', 'in una stagione']],
    ['2', 'TITOLI PILOTI', ['Jackie Stewart', '1971', '1973']],
    ['«CHOPPER»', 'KEN TYRRELL', ['commerciante', 'di legname:', 'per questo lo', 'chiamavano', '«Chopper»']],
    ['23', 'VITTORIE', ['Stewart 15', 'Scheckter 4', 'Alboreto 2', 'Cevert 1', 'Depailler 1']],
    ['6', 'RUOTE DELLA P34', ['Svezia 1976:', 'vince Scheckter', 'davanti a', 'Depailler']],
    ['1983', 'L\'ULTIMA VITTORIA', ['Alboreto a Detroit:', 'è anche l\'ultima', 'del motore', 'Cosworth DFV']],
    ['29', 'STAGIONI IN F1', ['dal 1970', 'al 1998']],
  ],
  fondale: ['IL PODIO DEI CAMPIONI DEL MONDO', 'Jackie Stewart 1971 · 1973', 'Campioni costruttori 1971'],
  lavagna: [['P1', '#ffd12e'], ['ALB', '#ffffff'], ['TYR', '#ffffff'], ['L 60', '#ffd12e']],
};
