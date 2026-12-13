
// =================================================================== MUSEO BRABHAM v2: come la v1 (officina inglese, due sale) col «salto di qualità» del Williams v4:
// materiali veri Poly Haven, luce cotta in alta definizione, arredo cotto in Blender (paletti, vetrine, podio, schermo, stendardi, angolo box...), tasto HD, vista HD, foto.
// Sala 1: 1962-1977 (isole BT19 e BT20, le campioni 1966-67). Sala 2: 1978-1992 (isole BT49 e BT52, le campioni di Piquet).
const BLU = '#1f3a73', BLU_SCURO = '#16295a', VERDE = '#1d5c3a';
//%%DATI%%

const MUSEO = {
  titolo: 'Museo Brabham', accento: 0x1f3a73, accentoCss: BLU, accentoTesto: BLU, luceLed: 0xffe4c2,
  livelli: [
    { nome: 'Sala 1 · 1962 – 1977', del: 'della sala 1', tasto: 'MUSEO', sotto: 'Sala 1 · 1962 – 1977', display: '1' },
    { nome: 'Sala 2 · 1978 – 1992', del: 'della sala 2', display: '1' }],
  displaySotto: '-1', vicini: 1, primoLivello: 0, testoEsterno: 'L\'officina…',
  titoloPulsantiera: 'BRABHAM · MUSEO', suggPulsantiera: 'Tocca «MUSEO» sulla pulsantiera', etichettaAscensore: 'Tocca per tornare all\'ascensore',
  salaDi, passaggio,
  ordine: ORDINE,
  fonteAuto: 'Dati: Wikipedia inglese (scheda della vettura e stagioni), controllati sugli arrivi di Jolpica-F1.',
  podcast: '/brabham/podcast/brabham.m4a', podcastTesto: 'Podcast della Brabham',
  creditiFine: CREDITI_FINE,
  ascensore: { x: DATI.vano.x1 + 0.15, z: DATI.porta.z, rot: -PI / 2, vetro: true, partenza: -7.4 },
  ingresso: INGRESSO,
  aree: [], segmenti: [], cerchi: (DATI.ostacoli ? [].concat(...Object.values(DATI.ostacoli)) : []).map(c => [c[0], c[1], c[2], 0, 0]),
  materiale(k, base, col, lm) {
    const L = 'L' + k;
    if (base === 'pavimento') return pavimentoVero(M({ color: 0xffffff, lightMap: lm, lightMapIntensity: LUCE, roughness: 1.0, metalness: 0, envMapIntensity: 0.6 }, L), MUSEO.hd.pav);
    if (base === 'pedane') return M({ color: 0xe4e4e2, lightMap: lm, lightMapIntensity: LUCE, roughness: 0.38, metalness: 0, envMapIntensity: 0.45 }, L);
    if (base === 'soffitto') return new THREE.MeshBasicMaterial({ color: 0xf4f3f0, lightMap: lm, lightMapIntensity: LUCE * 1.05 });
    // pareti: mattoni dipinti di bianco, fascia blu, lesene di mattoni rossi (il colore del gruppo dice quale)
    const TIPI = [['ccc9c2', 'bianco', 0], ['ccc9c3', 'bianco', 1], ['1a2b5c', 'blu', 0], ['1a2b5d', 'blu', 1], ['753321', 'rosso', 0], ['753323', 'rosso', 1]];
    let tipo = TIPI[0];
    if (col) { let bd = 1e9; for (const t of TIPI) { const c = new THREE.Color('#' + t[0]), d = Math.abs(c.r - col.r) + Math.abs(c.g - col.g) + Math.abs(c.b - col.b); if (d < bd) { bd = d; tipo = t; } } }
    // mattoni veri (Poly Haven, CC0): imbiancati per il bianco e la fascia blu (tinta), rossi a vista per le lesene
    const tinta = tipo[1] === 'blu' ? new THREE.Color(0.12, 0.2, 0.47) : tipo[1] === 'rosso' ? new THREE.Color(1.05, 1.05, 1.05) : new THREE.Color(1.1, 1.1, 1.1);
    const m = new THREE.MeshBasicMaterial({ color: tinta, lightMap: lm, lightMapIntensity: LUCE * 1.02 });
    return muroVero(m, tipo[1] === 'rosso' ? 'pbr_mattoni_rossi.webp' : 'pbr_mattoni_bianchi.webp', 1 / 2.5, !!tipo[2]);
  },
  extra(k) { extraBrabham(k); },
  esterno() { },
  ascensoreFisso() { ascensoreBrabham(); },
  volo(a, b) { return [new THREE.Vector3((a.x + b.x) / 2 + 2, Math.max(a.y, b.y) + 0.6, 14)]; }
};
{
  const { aree, seg } = areeESegmenti(DATI.lesene);
  MUSEO.aree.push(...aree); MUSEO.segmenti.push(...seg);
}

// ------------------------------------------------------------------ capriate d'acciaio grigio chiaro (come nella tavola)
let mAcciaio = null;
function trave(a, b, s, m) {
  const L = a.distanceTo(b), t = new THREE.Mesh(new THREE.BoxGeometry(s, s, L), m);
  t.position.copy(a).add(b).multiplyScalar(0.5); t.lookAt(b); t.userData.noRay = true; sala.add(t); return t;
}
function capriateAcciaio() {
  const D = DATI.dim[1], H = DATI.gronda, HC = DATI.hr, m = mAcciaio;
  for (const [x0, x1] of DATI.sale) {
    for (let x = x0 + 2.0; x < x1 - 1; x += 6.6) {
      const V = (z, y) => new THREE.Vector3(x, y, z);
      const yb = H - 0.25, n = 6;
      trave(V(0.2, yb), V(D - 0.2, yb), 0.16, m);
      trave(V(0.2, H - 0.05), V(D / 2, HC - 0.2), 0.2, m); trave(V(D / 2, HC - 0.2), V(D - 0.2, H - 0.05), 0.2, m);
      for (let i = 1; i < n; i++) {
        const z = D / 2 * i / n, yt = H - 0.05 + (HC - 0.2 - H + 0.05) * i / n;
        trave(V(z, yb), V(z, yt), 0.08, m); trave(V(D - z, yb), V(D - z, yt), 0.08, m);
        const z2 = D / 2 * (i + 1) / n, yt2 = H - 0.05 + (HC - 0.2 - H + 0.05) * (i + 1) / n;
        if (i < n - 1 || true) { trave(V(z, yb), V(z2, yt2), 0.07, m); trave(V(D - z, yb), V(D - z2, yt2), 0.07, m); }
      }
      trave(V(D / 2, yb), V(D / 2, HC - 0.2), 0.1, m);
    }
    // arcarecci lungo la sala
    for (const t of [0.25, 0.55, 0.85]) for (const f of [0, 1]) {
      const z = f === 0 ? D / 2 * t : D - D / 2 * t, y = H + (HC - H) * t - 0.25;
      trave(new THREE.Vector3(x0 + 0.3, y, z), new THREE.Vector3(x1 - 0.3, y, z), 0.12, m);
    }
  }
}
// ------------------------------------------------------------------ il B nella corona d'alloro (grafica nostra, non il marchio ufficiale) e le scritte
function alloro(g, cx, cy, R, colore) {
  g.save(); g.strokeStyle = colore; g.fillStyle = colore; g.lineWidth = R * 0.05;
  for (const s of [-1, 1]) {
    g.beginPath(); g.arc(cx, cy, R, PI / 2 + s * 0.35, PI / 2 + s * 2.6, s < 0); g.stroke();
    for (let i = 0; i < 9; i++) {
      const a = PI / 2 + s * (0.5 + i * 0.24), x = cx + Math.cos(a) * R, y = cy + Math.sin(a) * R;
      g.save(); g.translate(x, y); g.rotate(a + s * 0.9); g.beginPath(); g.ellipse(0, 0, R * 0.07, R * 0.19, 0, 0, 2 * PI); g.fill(); g.restore();
    }
  }
  g.font = '700 ' + Math.round(R * 1.25) + 'px "Barlow Condensed"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('B', cx, cy + R * 0.05);
  g.restore();
}
function scrittaBrabham(g, W, H, sotto) {
  g.fillStyle = BLU_SCURO; g.font = 'italic 700 ' + Math.round(H * 0.42) + 'px "Barlow Condensed"'; g.textAlign = 'center'; g.letterSpacing = Math.round(H * 0.01) + 'px';
  g.fillText('BRABHAM', W / 2, H * 0.44);
  g.font = '600 ' + Math.round(H * 0.15) + 'px "Barlow Condensed"'; g.letterSpacing = Math.round(H * 0.05) + 'px'; g.fillText('RACING CARS', W / 2, H * 0.66);
  g.font = '600 ' + Math.round(H * 0.16) + 'px "Barlow Condensed"'; g.letterSpacing = Math.round(H * 0.03) + 'px'; g.fillText(sotto, W / 2, H * 0.88); g.letterSpacing = '0px';
}
// pannello «a progetto» (fondo blu, righe bianche): testi veri, nessun disegno inventato
function pannelloBlu(P, w, h, u, y, titolo, righe) {
  cartello(P, w, h, u, y, (g, W, Hh) => {
    g.fillStyle = '#1c2f5e'; g.fillRect(0, 0, W, Hh);
    g.strokeStyle = 'rgba(255,255,255,0.13)'; g.lineWidth = 1; for (let x = 0; x < W; x += 40) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, Hh); g.stroke(); } for (let yy = 0; yy < Hh; yy += 40) { g.beginPath(); g.moveTo(0, yy); g.lineTo(W, yy); g.stroke(); }
    g.strokeStyle = 'rgba(255,255,255,0.8)'; g.lineWidth = 4; g.strokeRect(18, 18, W - 36, Hh - 36);
    g.fillStyle = '#ffffff'; g.font = '700 ' + Math.round(Hh * 0.13) + 'px "Barlow Condensed"'; g.letterSpacing = '4px'; g.fillText(titolo.toUpperCase(), 54, Hh * 0.2); g.letterSpacing = '0px';
    g.font = '500 ' + Math.round(Hh * 0.068) + 'px "Barlow"'; g.fillStyle = '#e8edf7';
    let yy = Hh * 0.34; for (const r of righe) yy = a_capo(g, r, 54, yy, W - 108, Hh * 0.088) + Hh * 0.025;
  }, 1.0);
}
function tavoloDisegno(x, z, ry) {   // il tavolo da disegno di Gordon Murray (arredo: il foglio ha solo linee di costruzione e la targhetta)
  const g = gruppoA(x, z, ry), mL = matA('legnoChiaro', { color: 0xb08a5e, roughness: 0.7 }), mF = matA('ferroScuro', { color: 0x3b3d40, roughness: 0.5, metalness: 0.4 });
  for (const sx of [-1, 1]) { scatola(0.06, 0.95, 0.06, mF, sx * 0.75, 0.47, -0.3, g); scatola(0.06, 1.2, 0.06, mF, sx * 0.75, 0.6, 0.3, g); }
  const piano = new THREE.Group(); piano.position.set(0, 1.08, 0); piano.rotation.x = -0.42; g.add(piano);
  scatola(1.7, 0.04, 1.1, mL, 0, 0, 0, piano);
  const foglio = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 0.9), new THREE.MeshStandardMaterial({ roughness: 0.9, map: testo(700, 450, (gg, W, H) => {
    gg.fillStyle = '#f4f1e6'; gg.fillRect(0, 0, W, H); gg.strokeStyle = '#2b4a8a'; gg.lineWidth = 1.5;
    for (let i = 0; i < 18; i++) { gg.beginPath(); gg.moveTo(40 + i * 35, 40); gg.lineTo(40 + i * 35, H - 80); gg.stroke(); }
    gg.lineWidth = 2.5; gg.beginPath(); gg.moveTo(60, 220); gg.bezierCurveTo(200, 150, 480, 150, 640, 230); gg.stroke(); gg.strokeRect(250, 170, 160, 90);
    gg.fillStyle = '#2b4a8a'; gg.font = '600 24px "Barlow Condensed"'; gg.fillText('STUDIO · G. MURRAY', W - 250, H - 30);
  }) }));
  foglio.rotation.x = -PI / 2; foglio.position.y = 0.025; piano.add(foglio);
  const sg = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.05, 20), matA('sgabello', { color: 0x2a2a2a, roughness: 0.6 })); sg.position.set(0, 0.62, 0.9); g.add(sg);
  const gs = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.6, 8), mF); gs.position.set(0, 0.3, 0.9); g.add(gs);
  const lampada = new THREE.Mesh(new THREE.ConeGeometry(0.14, 0.2, 16, 1, true), matA('verdeMacchina', { color: 0x4f6b55 })); lampada.position.set(0.7, 1.75, -0.2); lampada.rotation.z = 0.5; g.add(lampada);
  g.traverse(o => { o.userData.noRay = true; });
  ARREDI.push([x, z, 1.0, 0, 0]);
}
// ------------------------------------------------------------------ pareti di ogni sala (foto vere in b/n, scritte e pannelli fatti da noi)
function extraBrabham(k) {
  const D = DATI.dim[1], [x0, x1] = DATI.sale[k];
  if (!mAcciaio) { mAcciaio = new THREE.MeshStandardMaterial({ color: 0xc9ccd0, roughness: 0.5, metalness: 0.4 }); }
  const N = { k, o: [x0, 0], n: [0, 1] }, S = { k, o: [x1, D], n: [0, -1] }, O = { k, o: [x0, D], n: [1, 0] }, E = { k, o: [x1, 0], n: [-1, 0] };
  const yF = 5.75, hF = 2.55;
  if (k === 0) {
    fotoParete(N, 'foto_jack1966.webp', 1.52, 'Jack Brabham con la Brabham-Repco · GP d\'Olanda 1966', 4.0, 17.0, yF, hF);
    cartello(N, 13.5, 3.0, 26.8, 5.8, (g, W, H) => scrittaBrabham(g, W, H, '1962 – 1992'), 0.98);
    cartello(S, 13.0, 3.0, 10.0, 5.75, (g, W, H) => {
      alloro(g, H * 0.5, H * 0.5, H * 0.36, BLU_SCURO);
      g.fillStyle = BLU_SCURO; g.font = '700 ' + Math.round(H * 0.2) + 'px "Barlow Condensed"'; g.letterSpacing = '6px'; g.fillText('CAMPIONI DEL MONDO', H * 1.05, H * 0.34); g.letterSpacing = '0px';
      g.font = '500 ' + Math.round(H * 0.105) + 'px "Barlow"'; g.fillStyle = '#28314a';
      TITOLI_BRABHAM.forEach((t, i) => g.fillText(t, H * 1.05, H * (0.55 + i * 0.15)));
    }, 0.97);
    fotoParete(S, 'foto_bt19.webp', 1.5, 'La BT19 di Jack Brabham oggi · Adelaide Motorsport Festival 2026', 20.0, 33.0, yF, hF);
    pannelloBlu(E, 7.6, 3.4, 5.0, 2.6, PANNELLO_E0[0], PANNELLO_E0[1]);
    pannelloBlu(E, 7.6, 3.4, 23.0, 2.6, PANNELLO_E1[0], PANNELLO_E1[1]);
    cartello(E, 7.6, 1.0, 14.0, 6.35, (g, W, H) => { g.fillStyle = BLU_SCURO; g.font = '700 ' + Math.round(H * 0.62) + 'px "Barlow Condensed"'; g.textAlign = 'center'; g.letterSpacing = '8px'; g.fillText('SALA 2 · 1978 – 1992  →', W / 2, H * 0.72); }, 0.97);
    cartello(O, 9.0, 1.7, 14.0, 8.15, (g, W, H) => scrittaBrabham(g, W, H, 'PRIVATE MUSEUM'), 0.98);
  } else {
    fotoParete(N, 'foto_piquet1980.webp', 1.5, 'Nelson Piquet, Brabham BT49 · GP di Monaco 1980', 4.0, 17.0, yF, hF);
    pannelloBlu(N, 12.6, 3.0, 27.0, 5.75, PANNELLO_MURRAY[0], PANNELLO_MURRAY[1]);
    cartello(S, 13.0, 3.0, 10.0, 5.75, (g, W, H) => {
      g.fillStyle = BLU_SCURO; g.font = '700 ' + Math.round(H * 0.34) + 'px "Barlow Condensed"'; g.fillText(NUMERI_BRABHAM[0], 6, H * 0.36);
      g.font = '500 ' + Math.round(H * 0.11) + 'px "Barlow"'; g.fillStyle = '#28314a'; let yy = H * 0.56; for (const r of NUMERI_BRABHAM.slice(1)) yy = a_capo(g, r, 8, yy, W - 16, H * 0.14);
    }, 0.97);
    cartello(S, 13.0, 3.0, 26.5, 5.8, (g, W, H) => scrittaBrabham(g, W, H, '1978 – 1992'), 0.98);
    cartello(O, 7.6, 1.0, 14.0, 6.35, (g, W, H) => { g.fillStyle = BLU_SCURO; g.font = '700 ' + Math.round(H * 0.62) + 'px "Barlow Condensed"'; g.textAlign = 'center'; g.letterSpacing = '8px'; g.fillText('←  SALA 1 · 1962 – 1977', W / 2, H * 0.72); }, 0.97);
    finestreVive(1.0, '#2a2c2e', 1.3); lucernariVivi('#2a2c2e'); lampade(0x31443a, 6.3); capriateAcciaio(); architravi();
  }
  for (const c of ARREDI.splice(0)) MUSEO.cerchi.push(c);
}
// sul varco: due putrelle d'acciaio (spalle e architrave)
function architravi() {
  const [vx0, vx1, vz0, vz1, vh] = DATI.varco, m = mAcciaio;
  for (const z of [vz0, vz1]) for (const x of [vx0 - 0.08, vx1 + 0.08]) scatola(0.16, vh, 0.32, m, x, vh / 2, z).userData.noRay = true;
  for (const x of [vx0 - 0.08, vx1 + 0.08]) scatola(0.16, 0.42, vz1 - vz0 + 0.32, m, x, vh + 0.21, (vz0 + vz1) / 2).userData.noRay = true;
}
// anello di vetro attorno alle isole (come nella tavola)
function ringhieraIsola(p) {
  const r = p.r + 0.32, h = 0.85;
  const mV = new THREE.MeshPhysicalMaterial({ color: 0xdfeceb, roughness: 0.05, transparent: true, opacity: 0.13, depthWrite: false, side: THREE.DoubleSide });
  const v = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, 96, 1, true), mV); v.position.set(p.x, h / 2 + 0.02, p.z); v.renderOrder = 3; v.userData.noRay = true; sala.add(v);
  const c = new THREE.Mesh(new THREE.TorusGeometry(r, 0.025, 8, 96), mAcciaio); c.rotation.x = PI / 2; c.position.set(p.x, h + 0.02, p.z); c.userData.noRay = true; sala.add(c);
}
function ascensoreBrabham() {
  vanoVetro(mAcciaio || new THREE.MeshStandardMaterial({ color: 0xc9ccd0, roughness: 0.5, metalness: 0.4 }), (g, W, H) => {
    g.fillStyle = '#1c2f5e'; g.fillRect(0, 0, W, H);
    alloro(g, H * 0.55, H * 0.5, H * 0.34, '#ffffff');
    g.fillStyle = '#ffffff'; g.font = 'italic 700 ' + Math.round(H * 0.42) + 'px "Barlow Condensed"'; g.letterSpacing = '4px'; g.fillText('BRABHAM', H * 1.05, H * 0.56);
    g.font = '600 ' + Math.round(H * 0.17) + 'px "Barlow Condensed"'; g.letterSpacing = '5px'; g.fillText('PRIVATE MUSEUM · 1962 – 1992', H * 1.07, H * 0.84); g.letterSpacing = '0px';
  });
}

// ------------------------------------------------------------------ testi dell'arredo (dati da Wikipedia inglese e Jolpica-F1, vedi dati_vetture_v1.md)
MUSEO.hd = {
  firma: 'BRABHAM', schermo: 'BRABHAM · 1962 – 1992', fileFoto: 'tutto-f1-museo-brabham.jpg', guadagno: 1.25, riflesso: 0.5,
  colori: { fondo: '#16295a', accento: '#3f6fd0', chiaro: '#a9c1ef' },
  pav: { diff: 'pbr_pav_diff.webp', nor: 'pbr_pav_nor.webp', rough: 'pbr_pav_rough.webp', rip: 1 / 3, rilievo: 0.55 },
  stendardi: [
    ['1962', 'NASCE LA SQUADRA', ['Jack Brabham', 'e Ron Tauranac', 'fondano la', 'Motor Racing', 'Developments']],
    ['2', 'TITOLI COSTRUTTORI', ['1966', '1967', '', 'con il motore', 'Repco V8']],
    ['1966', 'CAMPIONE CON LA SUA AUTO', ['Jack Brabham:', 'l\'unico campione', 'del mondo con', 'una vettura che', 'porta il suo nome']],
    ['8', 'VITTORIE CON LA REPCO', ['1966: quattro', 'Jack Brabham', '', '1967: quattro', 'Hulme e Brabham']],
    ['35', 'VITTORIE', ['la prima', 'Francia 1964', 'con Gurney', '', 'l\'ultima', 'Francia 1985', 'con Piquet']],
    ['4', 'TITOLI PILOTI', ['Brabham 1966', 'Hulme 1967', 'Piquet 1981', 'Piquet 1983']],
    ['1983', 'PRIMO TITOLO TURBO', ['Nelson Piquet', 'con la BT52', 'e il motore', 'BMW turbo']],
    ['1', 'GARA DELLA «FAN CAR»', ['la BT46B', 'corre una volta:', 'Svezia 1978', 'e vince', 'con Lauda']],
  ],
  fondale: ['IL PODIO DEI CAMPIONI DEL MONDO', 'Jack Brabham 1966 · Denny Hulme 1967', 'Nelson Piquet 1981 · 1983'],
  lavagna: [['P1', '#ffd12e'], ['PIQ', '#ffffff'], ['BT52', '#ffffff'], ['L 12', '#ffd12e']],
  foglio(g, W, H) {   // il tavolo di Gordon Murray: solo linee di costruzione e la targhetta (nessun disegno inventato)
    g.fillStyle = '#f4f1e6'; g.fillRect(0, 0, W, H); g.strokeStyle = '#2b4a8a'; g.lineWidth = 2;
    for (let i = 0; i < 34; i++) { g.beginPath(); g.moveTo(60 + i * 38, 60); g.lineTo(60 + i * 38, H - 150); g.stroke(); }
    g.lineWidth = 4; g.beginPath(); g.moveTo(110, 430); g.bezierCurveTo(420, 300, 960, 300, 1290, 450); g.stroke(); g.strokeRect(500, 330, 320, 170);
    g.strokeRect(W - 470, H - 130, 430, 100); g.fillStyle = '#2b4a8a'; g.font = '600 46px "Barlow Condensed"'; g.fillText('STUDIO · G. MURRAY', W - 450, H - 62);
  },
};
