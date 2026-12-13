
// =================================================================== MOTORE (parte 2): livelli, ascensore, collezione, movimento, interfaccia
const ACCENTO = new THREE.Color(MUSEO.accento);
const PERNI = {}, CLIC = [];
const LIVELLO_PRONTO = {};
for (let k = 0; k < NL; k++) {
  const y0 = Y(k), y1 = DATI.soffitti ? DATI.soffitti[k] : Y(k) + 7;
  BP['L' + k] = { pos: new THREE.Vector3(DATI.dim[0] / 2, y0 + 2.4, DATI.dim[1] / 2), min: new THREE.Vector3(0, y0, 0), max: new THREE.Vector3(DATI.dim[0], y1, DATI.dim[1]) };
}
BP.cabina = { pos: new THREE.Vector3(0, 1.3, 1.55), min: new THREE.Vector3(-1.05, 0, 0.4), max: new THREE.Vector3(1.05, 2.5, 2.7) };

// ------------------------------------------------------------------ un livello: geometria e luce cotte in Blender (un glb e quattro mappe di luce)
async function costruisciLivello(k, prog) {
  const L = 'L' + k;
  if (LIVELLO_PRONTO[L] || LIVELLO_PRONTO[L + 'in']) return; LIVELLO_PRONTO[L + 'in'] = true;
  const f = n => './' + L + '_' + n;
  const [g, lmPav, lmMuri, lmPed, lmSoff] = await Promise.all([caricaGLB('./sala_' + L + '.glb', prog), caricaTex(f('lm_pavimento.webp')), caricaTex(f('lm_pareti.webp')), caricaTex(f('lm_pedane.webp')), caricaTex(f('lm_soffitto.webp'))]);
  for (const t of [lmPav, lmMuri, lmPed, lmSoff]) { t.channel = 1; t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; }
  const LM = { pavimento: lmPav, pareti: lmMuri, pedane: lmPed, soffitto: lmSoff, colonne: lmMuri };
  const lista = []; g.scene.traverse(o => { if (o.isMesh) lista.push(o); });
  const cache = {};
  for (const o of lista) {
    const [nome, col] = o.name.split('__'), base = nome.split('_')[0];
    const chiave = base + (col || '');
    if (!cache[chiave]) cache[chiave] = MUSEO.materiale(k, base, col ? new THREE.Color('#' + col) : null, LM[base] || lmMuri);
    o.material = cache[chiave];
    if (base === 'pavimento') o.userData.pavimento = true;
  }
  sala.add(g.scene);
  await qualitaLivello(k, g.scene);
  for (const [nome, p] of Object.entries(DATI.posti)) {
    if (p.livello !== k) continue;
    const perno = new THREE.Group(); perno.position.set(p.x, p.y + p.h, p.z);
    perno.rotation.y = p.forma === 'rett' ? p.rot : Math.atan2(-p.verso[0], -p.verso[1]); sala.add(perno);
    const area = p.forma === 'rett'
      ? new THREE.Mesh(new THREE.BoxGeometry(p.d * 0.95, 2.2, p.w * 0.95), new THREE.MeshBasicMaterial({ visible: false }))
      : new THREE.Mesh(new THREE.CylinderGeometry(p.r * 0.95, p.r * 0.95, 2.2, 24), new THREE.MeshBasicMaterial({ visible: false }));
    area.position.y = 1.0; area.userData.fermata = nome; perno.add(area); CLIC.push(area);
    PERNI[nome] = { perno, giro: new THREE.Group(), ang: 0, vel: 0 };
    perno.add(PERNI[nome].giro);
    // alone di luce sul pavimento e filo di luce sotto la pedana (come nelle tavole)
    const al = p.forma === 'rett' ? alone(p.d + 1.4, p.w + 1.4, false, MUSEO.luceLed, 0.32) : alone(2 * p.r + 1.6, 2 * p.r + 1.6, true, MUSEO.luceLed, 0.32);
    al.position.set(p.x, p.y + 0.006, p.z); if (p.forma === 'rett') al.rotation.z = p.rot; sala.add(al);
    const mLed = new THREE.MeshBasicMaterial({ color: new THREE.Color(MUSEO.luceLed).multiplyScalar(1.6) });
    if (p.forma === 'rett') {
      const g2 = new THREE.Group(); g2.position.set(p.x, p.y, p.z); g2.rotation.y = p.rot; sala.add(g2);
      for (const [w, d, x, z] of [[p.d + 0.02, 0.02, 0, p.w / 2 + 0.005], [p.d + 0.02, 0.02, 0, -p.w / 2 - 0.005], [0.02, p.w + 0.02, p.d / 2 + 0.005, 0], [0.02, p.w + 0.02, -p.d / 2 - 0.005, 0]]) scatola(w, 0.025, d, mLed, x, 0.03, z, g2).userData.noRay = true;
    } else {
      const r = new THREE.Mesh(new THREE.CylinderGeometry(p.r + 0.012, p.r + 0.012, 0.03, 96, 1, true), mLed); r.position.set(p.x, p.y + 0.03, p.z); r.userData.noRay = true; sala.add(r);
    }
  }
  leggii(k);
  MUSEO.extra(k);
  for (const s of SCHEDE) if (s.tipo === 'pannello' && DATI.posti[s.posto].livello === k) pannelloPosto(s.posto);
  creaAnelli(k);
  LIVELLO_PRONTO[L] = true;
  sporco = true;
}

// leggii: uno per posto, girati verso il corridoio
function leggii(k) {
  const mBase = new THREE.MeshStandardMaterial({ color: 0xf2f1ee, roughness: 0.6 });
  for (const [nome, p] of Object.entries(DATI.posti)) {
    if (p.livello !== k) continue;
    const v = POSTO[nome]; if (!v) continue;
    const [x, z, r] = p.leggio, y = p.y;
    const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = r; sala.add(g);
    scatola(0.5, 0.86, 0.12, mBase, 0, 0.43, -0.04, g).userData.noRay = true;
    const lastra = scatola(0.56, 0.68, 0.06, mBase, 0, 0.98, 0.0, g); lastra.rotation.x = -0.35; lastra.userData.noRay = true;
    const m = MT(440, 620, (gg, W, H) => {
      gg.fillStyle = '#fbfaf7'; gg.fillRect(0, 0, W, H);
      gg.fillStyle = MUSEO.accentoCss; gg.fillRect(36, 44, 9, 58);
      gg.fillStyle = INCH; gg.font = '700 58px "Barlow Condensed"';
      let yy = a_capo(gg, v.tipo === 'auto' ? v.modello : v.titolo, 58, 96, 350, 60);
      gg.font = '600 44px "Barlow Condensed"'; gg.fillStyle = GRIGIO; gg.fillText(v.tipo === 'auto' ? String(v.anno) : v.etichetta, 58, yy + 6);
      gg.font = '500 30px "Barlow"'; gg.fillStyle = '#2b2a26';
      const righe = v.tipo === 'auto' ? v.piloti.slice(0, 4).map(t => t.replace(/ \(.*\)/, '')) : (v.leggio || []);
      righe.forEach((t, i) => gg.fillText(t, 40, yy + 90 + i * 42));
      if (v.campione) { gg.fillStyle = MUSEO.accentoTesto; gg.font = '700 30px "Barlow Condensed"'; gg.fillText(v.campione, 40, H - 92); }
      gg.fillStyle = MUSEO.accentoTesto; gg.font = '600 26px "Barlow Condensed"'; gg.letterSpacing = '4px'; gg.fillText(v.tipo === 'auto' ? 'TOCCA LA VETTURA' : 'TOCCA IL PANNELLO', 40, H - 40);
    }, 0.96);
    const pm = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.62), m); pm.position.set(0, 0.98, 0.032); pm.rotation.x = -0.35; pm.userData.noRay = true; g.add(pm);
  }
}

// pannello in piedi sulla pedana dei posti senza vettura (contenuti veri)
function pannelloPosto(nome) {
  const p = DATI.posti[nome], v = POSTO[nome], P = PERNI[nome];
  const gr = new THREE.Group(); gr.rotation.y = Math.atan2(p.verso[0], p.verso[1]) - P.perno.rotation.y;
  const mBianco = new THREE.MeshBasicMaterial({ color: 0xdedcd6 });
  const mBase = new THREE.MeshStandardMaterial({ color: 0x2a2a2a, roughness: 0.4, metalness: 0.5 });
  const W = 2.0, Hh = 2.3, y0 = 0.14;
  const piede = new THREE.Mesh(new THREE.BoxGeometry(1.3, y0, 0.5), mBase); piede.position.y = y0 / 2; gr.add(piede);
  const lastra = new THREE.Mesh(new THREE.BoxGeometry(W, Hh, 0.08), mBianco); lastra.position.y = y0 + Hh / 2; gr.add(lastra);
  const fronte = new THREE.MeshBasicMaterial({ map: testo(1000, 1150, (g, Wc, Hc) => {
    g.fillStyle = '#fbfaf6'; g.fillRect(0, 0, Wc, Hc);
    g.fillStyle = v.colore || MUSEO.accentoCss; g.fillRect(0, 0, Wc, 22);
    g.fillRect(70, 110, 12, 70);
    g.fillStyle = INCH; g.font = '600 46px "Barlow Condensed"'; g.letterSpacing = '9px'; g.fillText(v.etichetta.toUpperCase(), 100, 162); g.letterSpacing = '0px';
    v.disegna(g, Wc, Hc);
  }), color: new THREE.Color(0.95, 0.95, 0.95), toneMapped: true });
  for (const lato of (p.forma === 'cerchio' ? [1, -1] : [1])) {
    const faccia = new THREE.Mesh(new THREE.PlaneGeometry(W - 0.08, Hh - 0.08), fronte); faccia.position.set(0, y0 + Hh / 2, lato * 0.041); if (lato < 0) faccia.rotation.y = Math.PI; gr.add(faccia);
  }
  const ombra = ombraContatto(0.9, 1.9); ombra.material.opacity = 0.8; gr.add(ombra);
  gr.traverse(o => { if (o.isMesh) o.userData.noRay = true; });
  P.giro.add(gr);
  INFO[nome] = { lung: 1.6, alt: y0 + Hh, larg: W };
}

// ------------------------------------------------------------------ ascensore: la cabina della v4 (opaca o di vetro) che va da un livello all'altro
// Sistema locale della cabina: porta sul piano z = 0,2, cabina verso +z (0,4 .. 2,75), si esce verso -z.
const ASC = MUSEO.ascensore;     // { x, z, rot, vetro, fermate: [y], partenza }
cabina.position.set(ASC.x, ASC.partenza, ASC.z); cabina.rotation.y = ASC.rot;
const aMondo = (lx, ly, lz) => new THREE.Vector3(lx, ly, lz).applyAxisAngle(new THREE.Vector3(0, 1, 0), ASC.rot).add(new THREE.Vector3(ASC.x, 0, ASC.z)).setY(ly);
const PORTA = aMondo(0, 0, -0.9);                 // davanti alla porta, fuori
const USCITA = aMondo(0, 0, -2.4);                // dove ci si ferma uscendo
const VERSO_SALA = (() => { const d = aMondo(0, 0, -1).sub(aMondo(0, 0, 0)); return Math.atan2(-d.x, -d.z); })();   // yaw guardando verso la sala
const displays = [];
function creaDisplay() {
  const c = cnv(256, 128), g = c.getContext('2d'), t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const d = { c, g, t, piano: '0', freccia: 0 };
  d.disegna = () => {
    g.fillStyle = '#050505'; g.fillRect(0, 0, 256, 128);
    g.fillStyle = '#ff2a2a'; g.font = '700 ' + (d.piano.length > 2 ? 60 : 96) + 'px "Barlow Condensed"'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText(d.piano.replace('-', '−'), 150, 70);
    if (d.freccia) { g.beginPath(); if (d.freccia < 0) { g.moveTo(46, 50); g.lineTo(86, 50); g.lineTo(66, 82); } else { g.moveTo(46, 82); g.lineTo(86, 82); g.lineTo(66, 50); } g.closePath(); g.fill(); }
    t.needsUpdate = true;
  };
  d.disegna(); displays.push(d);
  return new THREE.MeshBasicMaterial({ map: t, color: new THREE.Color(1.6, 1.6, 1.6) });
}
function impostaPiano(p, freccia) { for (const d of displays) { if (d.piano !== p || d.freccia !== freccia) { d.piano = p; d.freccia = freccia; d.disegna(); } } sporco = true; }
let porte = [], bottoni = {};
function costruisciCabina() {
  const vetro = ASC.vetro;
  const mAcc = M({ color: 0xcfd3d8, map: T.spazz.map, roughnessMap: T.spazz.rough, roughness: 1.45, metalness: 1 });
  const mScuro = M({ color: 0x0b0b0c, roughness: 0.5 });
  const mPav = M({ map: T.granito, roughness: 0.45, color: 0xffffff });
  T.granito.repeat.set(1 / 0.6, 1 / 0.6);
  const mSpecchio = M({ color: 0x8c9096, roughness: 0.06, metalness: 1 });
  const mBianco = M({ color: 0xeeebe4, roughness: 0.8 });
  const mVetroC = new THREE.MeshPhysicalMaterial({ color: 0xe4efee, roughness: 0.05, metalness: 0, transparent: true, opacity: 0.14, depthWrite: false, side: THREE.DoubleSide });
  const c = cabina;
  const fondo = new THREE.Mesh(new THREE.BoxGeometry(2.3, 0.1, 2.5), mPav); fondo.position.set(0, -0.05, 1.55); c.add(fondo);
  { const uv = fondo.geometry.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 2.3 / 0.6, uv.getY(i) * 2.5 / 0.6); }
  scatola(2.3, 0.1, 2.5, mBianco, 0, 2.55, 1.55, c);
  const pann = (w, h, x, y, z, rx, mat = mAcc) => { const g = new THREE.BoxGeometry(rx ? 0.02 : w, h, rx ? w : 0.02); const m = new THREE.Mesh(g, mat); m.position.set(x, y, z); c.add(m); return m; };
  if (!vetro) {
    scatola(0.1, 2.6, 2.5, mScuro, -1.1, 1.3, 1.55, c); scatola(0.1, 2.6, 2.5, mScuro, 1.1, 1.3, 1.55, c); scatola(2.3, 2.6, 0.1, mScuro, 0, 1.3, 2.75, c);
    const mLam = M({ color: 0x9d9890, map: T.spazz.map, roughness: 0.42, metalness: 0.0 });
    for (const lato of [-1, 1]) { let zz = 0.4; for (const Lp of [0.72, 0.72, 0.72]) { pann(Lp - 0.012, 2.36, lato * 1.04, 1.24, zz + Lp / 2, true, mLam); zz += Lp; } }
    pann(2.06, 1.04, 0, 0.56, 2.69);
    const sp = new THREE.Mesh(new THREE.BoxGeometry(1.7, 1.2, 0.02), mSpecchio); sp.position.set(0, 1.7, 2.69); c.add(sp);
    pann(0.17, 1.24, -0.94, 1.7, 2.69); pann(0.17, 1.24, 0.94, 1.7, 2.69);
  } else {
    // cabina di vetro: pareti trasparenti con montanti e corrimano d'acciaio; dietro, una colonna scura con la pulsantiera
    for (const [w, x, z, rx] of [[2.5, -1.13, 1.55, true], [2.5, 1.13, 1.55, true], [2.26, 0, 2.78, false]]) {
      const g = new THREE.Mesh(new THREE.PlaneGeometry(w, 2.5), mVetroC); g.position.set(x, 1.25, z); if (rx) g.rotation.y = Math.PI / 2; g.renderOrder = 3; g.userData.noRay = true; c.add(g);
    }
    for (const [x, z] of [[-1.13, 0.32], [1.13, 0.32], [-1.13, 2.78], [1.13, 2.78]]) scatola(0.06, 2.5, 0.06, mAcc, x, 1.25, z, c);
    for (const y of [0.04, 2.47]) { scatola(2.32, 0.06, 0.06, mAcc, 0, y, 2.78, c); scatola(0.06, 0.06, 2.5, mAcc, -1.13, y, 1.55, c); scatola(0.06, 0.06, 2.5, mAcc, 1.13, y, 1.55, c); }
  }
  const plafone = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 1.8), new THREE.MeshBasicMaterial({ color: new THREE.Color(0xfff3e2).multiplyScalar(4) })); plafone.rotation.x = Math.PI / 2; plafone.position.set(0, 2.497, 1.6); c.add(plafone);
  scatola(1.7, 0.01, 1.9, mScuro, 0, 2.499, 1.6, c);
  const mCorr = M({ color: 0xe4e6ea, roughness: 0.18, metalness: 1 });
  const corr = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 1.8, 16), mCorr); corr.rotation.z = Math.PI / 2; corr.position.set(0, 0.92, 2.6); c.add(corr);
  const corr2 = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 1.7, 16), mCorr); corr2.rotation.x = Math.PI / 2; corr2.position.set(-0.96, 0.92, 1.6); c.add(corr2);
  pann(0.42, 2.36, -0.84, 1.24, 0.41); pann(0.42, 2.36, 0.84, 1.24, 0.41);
  pann(2.06, 0.12, 0, 2.44, 0.41);
  scatola(0.4, 0.13, 0.012, mScuro, 0, 2.43, 0.43, c);
  const di = piano(0.24, 0.12, creaDisplay(), 0, 2.43, 0.437, 0, 0, c); di.userData.noRay = true;
  const mPorta = vetro ? new THREE.MeshPhysicalMaterial({ color: 0xdfeceb, roughness: 0.05, transparent: true, opacity: 0.22, depthWrite: false, side: THREE.DoubleSide }) : mAcc;
  for (const s of [-1, 1]) {
    const p = new THREE.Mesh(new THREE.BoxGeometry(0.62, 2.3, 0.04), mPorta); p.position.set(s * 0.3, 1.15, 0.2); c.add(p); p.renderOrder = vetro ? 3 : 0;
    const bordo = new THREE.Mesh(new THREE.BoxGeometry(0.03, 2.3, 0.045), vetro ? mAcc : mScuro); bordo.position.set(-s * 0.3, 0, 0); p.add(bordo);
    porte.push({ m: p, s });
  }
  // pulsantiera (parete destra, vicino alla porta): un tasto per livello, il più alto in cima
  T.mTasto = M({ color: 0x141518, roughness: 0.22, metalness: 0.1 });
  const px = 1.028, pz = 0.86, n = NL, hp = 0.5 + n * 0.135;
  const placca = new THREE.Mesh(new THREE.BoxGeometry(0.012, hp, 0.36), M({ color: 0x18191b, roughness: 0.25, metalness: 0.2 })); placca.position.set(px, 1.32, pz); c.add(placca);
  const bordoPl = new THREE.Mesh(new THREE.BoxGeometry(0.008, hp + 0.02, 0.38), mAcc); bordoPl.position.set(px + 0.004, 1.32, pz); c.add(bordoPl);
  const ytop = 1.32 + hp / 2;
  const dsp = piano(0.24, 0.12, creaDisplay(), px - 0.0075, ytop - 0.1, pz, -Math.PI / 2, 0, c); dsp.userData.noRay = true;
  const titolo = testo(512, 128, g => { g.font = '600 44px "Barlow Condensed"'; g.letterSpacing = '8px'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#bdb8ae'; g.fillText('SCEGLI IL PIANO', 260, 64); });
  piano(0.26, 0.065, new THREE.MeshBasicMaterial({ map: titolo, transparent: true, depthWrite: false }), px - 0.0075, ytop - 0.21, pz, -Math.PI / 2, 0, c);
  const tasto = (k, y) => {
    const lv = MUSEO.livelli[k];
    const g = new THREE.Group(); g.position.set(px - 0.008, y, pz); g.rotation.y = -Math.PI / 2; c.add(g);
    const corpo = new THREE.Mesh(new RoundedBoxGeometry(0.27, 0.105, 0.016, 3, 0.006), T.mTasto); corpo.position.z = 0.008; g.add(corpo);
    const al = new THREE.Mesh(new RoundedBoxGeometry(0.29, 0.125, 0.004, 3, 0.012), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.5, 0.5, 0.52) })); al.position.z = 0.002; g.add(al);
    const tt = testo(540, 210, gg => {
      gg.textAlign = 'center'; gg.textBaseline = 'middle'; gg.fillStyle = '#f4f1ea';
      let fs = 96; gg.font = '700 ' + fs + 'px "Barlow Condensed"'; gg.letterSpacing = '8px';
      while (gg.measureText(lv.tasto).width > 500 && fs > 40) { fs -= 4; gg.font = '700 ' + fs + 'px "Barlow Condensed"'; }
      gg.fillText(lv.tasto, 272, 84);
      gg.font = '500 36px "Barlow"'; gg.letterSpacing = '1px'; gg.fillStyle = '#a8a49b'; gg.fillText(lv.sotto, 270, 166);
    });
    const fronte = new THREE.Mesh(new THREE.PlaneGeometry(0.27, 0.105), new THREE.MeshBasicMaterial({ map: tt, transparent: true, depthWrite: false })); fronte.position.z = 0.0165; g.add(fronte);
    const area = new THREE.Mesh(new THREE.PlaneGeometry(0.4, 0.13), new THREE.MeshBasicMaterial({ visible: false })); area.position.z = 0.02; g.add(area);
    const b = { g, corpo, alone: al, fronte, area, k };
    for (const o of [area, corpo, fronte]) o.userData.bottone = k;
    bottoni[k] = b;
  };
  for (let k = NL - 1, i = 0; k >= 0; k--, i++) tasto(k, ytop - 0.33 - i * 0.135);
  const nota = testo(512, 96, g => { g.font = 'italic 34px "Source Serif 4"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#8f8a80'; g.fillText('Archivio Tutto F1', 256, 48); });
  piano(0.2, 0.0375, new THREE.MeshBasicMaterial({ map: nota, transparent: true, depthWrite: false }), px - 0.0075, 1.32 - hp / 2 + 0.05, pz, -Math.PI / 2, 0, c);
  const l = new THREE.SpotLight(0xfff1df, 34, 0, 0.85, 0.9, 2); l.position.set(0, 2.45, 1.6); l.target.position.set(0, 0, 1.6); c.add(l, l.target);
  const l2 = new THREE.PointLight(0xfff1df, 2.2, 2.4, 2); l2.position.set(0, 1.4, 2.45); c.add(l2);
}
function accendiBottone(k, on) {
  const b = bottoni[k]; if (!b) return;
  b.alone.material.color.set(on ? ACCENTO.clone().multiplyScalar(1.5) : new THREE.Color(0.5, 0.5, 0.52));
  b.corpo.position.z = on ? 0.005 : 0.008; b.fronte.position.z = on ? 0.0135 : 0.0165;
  sporco = true;
}
let portaAperta = 0;
function impostaPorte(k) { for (const p of porte) p.m.position.x = p.s * (0.3 + 0.64 * k); portaAperta = k; sporco = true; }

// ------------------------------------------------------------------ COLLEZIONE -> schede e posti
const POSTO = {};
const SCHEDE = [MUSEO.ingresso];
for (const nome of MUSEO.ordine) {
  const r = COLLEZIONE.find(c => c.posto === nome); if (!r) continue;
  const p = DATI.posti[nome]; if (!p) { console.warn('posto inesistente', nome); continue; }
  const s = Object.assign({ id: nome, ped: nome, posto: nome }, r.scheda);
  s.dir = p.forma === 'rett' ? [p.verso[0], p.verso[1]] : [p.verso[0], p.verso[1]];
  s.livello = p.livello;
  if (r.glb) { s.tipo = 'auto'; s.file = './auto_' + r.glb + '.glb'; s.mb = (DATI.mb && DATI.mb[r.glb]) || 2; s.giro = r.giro || 0; s.lung = r.lung; s.id = r.glb; s.mod = MOD[r.glb]; s.verso = r.verso; s.metal = r.metal; }
  else { s.tipo = 'pannello'; s.pannello = r.pannello; }
  POSTO[nome] = s; SCHEDE.push(s);
}
const AUTO = {}, INFO = {};
for (const nome of Object.keys(DATI.posti)) INFO[nome] = { lung: 4.5, alt: 1.05, larg: 2.0 };
const AUTOS = SCHEDE.filter(s => s.posto);

// ------------------------------------------------------------------ caricamento delle vetture: prima il livello in cui si è, dalla più vicina
const STATO_AUTO = {};
let vettureArrivate = 0;
const NUM_AUTO = SCHEDE.filter(s => s.tipo === 'auto').length;
const coda = { errori: [] }, GEN = {};
function versoMuso(orient, L) {
  orient.updateMatrixWorld(true);
  const inv = new THREE.Matrix4().copy(orient.matrixWorld).invert(), v = new THREE.Vector3(); let hp = 0, hm = 0;
  orient.traverse(o => {
    if (!o.isMesh || !o.geometry.attributes.position) return;
    const pa = o.geometry.attributes.position, m = new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld), passo = Math.max(1, Math.floor(pa.count / 4000));
    for (let i = 0; i < pa.count; i += passo) { v.fromBufferAttribute(pa, i).applyMatrix4(m); if (v.z > L / 4) hp = Math.max(hp, v.y); else if (v.z < -L / 4) hm = Math.max(hm, v.y); }
  });
  return hp > hm ? 0 : Math.PI;
}
// grigi e argento: il metallo non va oltre 0,5 (come la McLaren MP4-20 West), altrimenti in sala diventano specchi scuri
function sistemaMateriali(root, tetto = 0.5) {
  root.traverse(o => {
    if (!o.isMesh || !o.material) return;
    for (const m of (Array.isArray(o.material) ? o.material : [o.material])) {
      const n = (m.name || '').toLowerCase();
      if (/mirror|specch|chrome|cromo/.test(n)) continue;
      if (m.metalness > tetto) m.metalness = tetto;
      m.envMapIntensity = 1.0;
    }
  });
}
async function caricaAuto(s, mostra) {
  STATO_AUTO[s.ped] = 'arriva'; const gen = GEN[s.ped] = (GEN[s.ped] || 0) + 1;
  try {
    const g = await caricaGLB(s.file, k => mostra && mostra(k), s.mb);
    if (STATO_AUTO[s.ped] !== 'arriva' || GEN[s.ped] !== gen) return;
    const root = g.scene, P = PERNI[s.ped];
    sistemaMateriali(root, s.metal ?? 0.5); vernice(root);
    root.updateMatrixWorld(true);
    let box = new THREE.Box3().setFromObject(root), dim = box.getSize(new THREE.Vector3());
    if (s.lung) { root.scale.multiplyScalar(s.lung / Math.max(dim.x, dim.z)); root.updateMatrixWorld(true); box = new THREE.Box3().setFromObject(root); dim = box.getSize(new THREE.Vector3()); }
    const c = box.getCenter(new THREE.Vector3());
    root.position.set(-c.x * 1, -box.min.y, -c.z);
    const orient = new THREE.Group(); orient.add(root);
    orient.rotation.y = (dim.x > dim.z ? Math.PI / 2 : 0);
    orient.rotation.y += (s.verso !== undefined ? s.verso : versoMuso(orient, Math.max(dim.x, dim.z))) + s.giro;
    const L = Math.max(dim.x, dim.z), Wd = Math.min(dim.x, dim.z);
    P.giro.add(ombraContatto(L + 0.55, Wd + 0.45));
    if (DATI.posti[s.ped].forma === 'cerchio') P.giro.rotation.y = P.ang = -0.6;
    P.giro.add(orient); AUTO[s.ped] = orient;
    INFO[s.ped] = { lung: L, alt: dim.y, larg: Wd };
    STATO_AUTO[s.ped] = 'ok'; vettureArrivate++;
    console.log('Vettura arrivata:', s.modello, s.file, 'lunga', L.toFixed(2), 'm');
  } catch (e) {
    STATO_AUTO[s.ped] = 'errore'; coda.errori.push(s.modello);
    console.error('Vettura NON caricata:', s.modello, s.file, e);
  }
  sporco = true;
}
async function caricaLivello(k) {
  if (!LIVELLO_PRONTO['L' + k]) await costruisciLivello(k);
  const da = () => SCHEDE.filter(s => s.tipo === 'auto' && s.livello === k && !STATO_AUTO[s.ped]);
  const tot = SCHEDE.filter(s => s.tipo === 'auto' && s.livello === k).reduce((a, s) => a + s.mb, 0);
  let fatto = SCHEDE.filter(s => s.tipo === 'auto' && s.livello === k && STATO_AUTO[s.ped]).reduce((a, s) => a + s.mb, 0);
  let resto;
  while ((resto = da()).length) {
    if (coda['L' + k + 'Annulla']) break;
    const p = posaAttuale().p;
    resto.sort((a, b) => Math.hypot(DATI.posti[a.ped].x - p.x, DATI.posti[a.ped].z - p.z) - Math.hypot(DATI.posti[b.ped].x - p.x, DATI.posti[b.ped].z - p.z));
    const s = resto[0];
    const mostra = q => piccola('Arrivano le vetture ' + MUSEO.livelli[k].del + '… ' + Math.min(99, Math.round((fatto + q * s.mb) / Math.max(tot, 0.1) * 100)) + '%  ·  ' + vettureArrivate + ' di ' + NUM_AUTO);
    mostra(0);
    await caricaAuto(s, mostra);
    fatto += s.mb;
  }
  if (coda['L' + k + 'Annulla']) return;
  renderer.compile(scene, camera);
  aggiornaRiflessi(k);
  if (coda.errori.length) piccola(coda.errori.join(', ') + (coda.errori.length > 1 ? ' non sono arrivate' : ' non è arrivata') + ': controlla la connessione e ricarica la pagina', true);
  else if (tot) { piccola(MUSEO.livelli[k].nome + ': tutte le vetture sono arrivate'); setTimeout(() => piccola(''), 2500); }
}
function chiediLivello(k) {
  const K = 'L' + k;
  if (coda[K]) return coda[K];
  coda[K + 'Annulla'] = false;
  const pr = coda[K] = caricaLivello(k).then(() => { if (coda[K] !== pr) return; window['vettureCaricate' + K] = true; });
  return pr;
}
function scaricaLivello(k) {
  const K = 'L' + k;
  coda[K + 'Annulla'] = true;
  for (const s of SCHEDE) {
    if (s.tipo !== 'auto' || s.livello !== k) continue;
    if (STATO_AUTO[s.ped] === 'arriva') { delete STATO_AUTO[s.ped]; GEN[s.ped] = (GEN[s.ped] || 0) + 1; continue; }
    if (STATO_AUTO[s.ped] !== 'ok') continue;
    const P = PERNI[s.ped];
    for (const o of [...P.giro.children]) {
      if (!AUTO[s.ped] || (o !== AUTO[s.ped] && !(o.material && o.material.map === trOmbra))) continue;
      P.giro.remove(o);
      o.traverse(m => {
        if (m.geometry && m !== o) m.geometry.dispose();
        const mm = m.material ? (Array.isArray(m.material) ? m.material : [m.material]) : [];
        for (const x of mm) { for (const v of Object.values(x)) if (v && v.isTexture && v !== trOmbra) v.dispose(); if (x.map !== trOmbra) x.dispose(); }
      });
    }
    delete AUTO[s.ped]; delete STATO_AUTO[s.ped]; vettureArrivate--;
    INFO[s.ped] = { lung: 4.5, alt: 1.05, larg: 2.0 };
  }
  coda[K] = null; window['vettureCaricate' + K] = false; sporco = true;
  console.log('Vetture del livello ' + k + ' tolte dalla memoria');
}
let ultimoControllo = 0, livAttuale = 0;
function controllaVicinanza(now) {
  if (now - ultimoControllo < 500) return; ultimoControllo = now;
  if (!coda.primoFatto) return;
  const p = posaAttuale().p, k = livelloDiY(p.y - 1.0);
  const tappa = guida !== null ? SCHEDE[guida] : null;
  for (let j = 0; j < NL; j++) {
    const d = Math.abs(j - k), serve = tappa && tappa.livello === j;
    if ((d <= MUSEO.vicini || serve) && !coda['L' + j] && LIVELLO_PRONTO['L' + j]) chiediLivello(j);
    if (d > MUSEO.vicini + 1 && coda['L' + j] && !serve) scaricaLivello(j);
  }
  if (k !== livAttuale && envLiv[k]) { livAttuale = k; scene.environment = envLiv[k]; sporco = true; }
  if (stato === 'libero' || stato === 'osserva' || stato === 'giro') { $('pianoNome').hidden = false; $('pianoNome').textContent = MUSEO.livelli[k].nome; }
}
function piccola(t, errore) { const p = $('piccola'); if (!t) { p.style.opacity = 0; return; } p.textContent = t; p.classList.toggle('errore', !!errore); p.style.opacity = 1; }

// ------------------------------------------------------------------ riflessi (uno per livello)
const pmrem = new THREE.PMREMGenerator(renderer);
function cattura(p, dim, solo) {
  const crt = new THREE.WebGLCubeRenderTarget(dim, { type: THREE.HalfFloatType });
  const cc = new THREE.CubeCamera(0.05, 1500, crt); cc.position.copy(p); scene.add(cc);
  const nascosti = [];
  if (solo) for (const o of scene.children) if (o !== solo && o !== cc && o.visible) { o.visible = false; nascosti.push(o); }
  cc.update(renderer, scene); scene.remove(cc);
  for (const o of nascosti) o.visible = true;
  const pm = pmrem.fromCubemap(crt.texture); crt.dispose();
  return pm.texture;
}
const envLiv = {};
let envCab = null;
function aggiornaRiflessi(k) {
  const dim = mobile ? 256 : 512, vecchio = envLiv[k];
  envLiv[k] = cattura(BP['L' + k].pos, dim);
  for (const m of matLiv['L' + k] || []) { m.envMap = envLiv[k]; m.needsUpdate = true; }
  if (k === livAttuale) scene.environment = envLiv[k];
  if (vecchio) vecchio.dispose();
  sporco = true;
}

// ------------------------------------------------------------------ inquadratura
const off = { x: 0, y: 0, tx: 0, ty: 0 };
function dimensiona() {
  const w = innerWidth, h = innerHeight, a = w / h;
  camera.aspect = a; camera.fov = a < 0.8 ? 66 : (a < 1.2 ? 60 : 52);
  applicaOffset(); renderer.setPixelRatio(pr); renderer.setSize(w, h, false); if (typeof PP !== 'undefined') ridimensionaQualita(); sporco = true;
}
function applicaOffset() {
  const w = innerWidth, h = innerHeight;
  if (off.x > 0.002 || off.y > 0.002) camera.setViewOffset(w, h, w * off.x, h * off.y, w, h); else camera.clearViewOffset();
  camera.updateProjectionMatrix();
}
function misuraInfo() {
  const el = $('info');
  if (!el.classList.contains('vis')) { off.tx = off.ty = 0; return; }
  const r = el.getBoundingClientRect(), alto = el.offsetHeight;
  if (r.left > innerWidth * 0.3) { const c = clamp((innerWidth - r.left + 8) / innerWidth, 0, 0.6); off.tx = c * 0.5; off.ty = 0; }
  else { const c = clamp((alto + 16) / innerHeight, 0, 0.6); off.ty = c * 0.5; off.tx = 0; }
}
addEventListener('resize', () => { dimensiona(); misuraInfo(); if (oss) { oss.lim = limiteD(oss.az, oss.s.ped); } sporco = true; });

// ------------------------------------------------------------------ stato e movimento
const OCCHI = 1.65;
let stato = 'carica', yaw = 0, pitch = 0, quotaPiano = ASC.partenza;   // quotaPiano: il pavimento sotto i piedi
const pos = new THREE.Vector3();
const scossa = new THREE.Vector3();
let anim = null, volo = null, oss = null, guida = null;
const salvato = { pos: new THREE.Vector3(), yaw: 0, pitch: 0, q: 0, ok: false };
function guardaVerso(p, da = pos) { const dx = p.x - da.x, dy = p.y - da.y, dz = p.z - da.z; return { yaw: Math.atan2(-dx, -dz), pitch: Math.atan2(dy, Math.hypot(dx, dz)) }; }

// --- dove si può camminare: aree rettangolari (con la loro quota, o una rampa per la scala), pareti (segmenti) e ostacoli tondi
const RAGGIO = 0.3, MARG = RAGGIO + 0.2;
const AREE = MUSEO.aree, SEGMENTI = MUSEO.segmenti, CERCHI = MUSEO.cerchi;
function quotaArea(a, x, z) {
  if (!a.rampa) return a.y;
  const r = a.rampa, t = clamp(((r.asse === 'z' ? z : x) - r.a) / (r.b - r.a), 0, 1);
  return lerp(r.ya, r.yb, t);
}
function areaDi(x, z, q, tol = 0.6) {
  let best = null, bd = 1e9;
  for (const a of AREE) {
    if (x < a.x0 - 1e-4 || x > a.x1 + 1e-4 || z < a.z0 - 1e-4 || z > a.z1 + 1e-4) continue;
    const d = Math.abs(quotaArea(a, x, z) - q); if (d < tol && d < bd) { bd = d; best = a; }
  }
  return best;
}
function vicinoAree(q, quota) {   // il punto più vicino dentro un'area alla stessa quota
  let best = null, bd = 1e9;
  for (const a of AREE) {
    const x = clamp(q.x, a.x0, a.x1), z = clamp(q.z, a.z0, a.z1), qq = quotaArea(a, x, z);
    if (Math.abs(qq - quota) > 0.6) continue;
    const d = Math.hypot(x - q.x, z - q.z); if (d < bd) { bd = d; best = [x, z]; }
  }
  return best;
}
function segApplica(s, quota) { return quota > s[4] - 0.4 && quota < s[5] + 0.4; }
function spingiSegmento(q, s, r) {
  const [ax, az, bx, bz] = s, dx = bx - ax, dz = bz - az, L2 = dx * dx + dz * dz;
  const t = clamp(((q.x - ax) * dx + (q.z - az) * dz) / L2, 0, 1), px = ax + dx * t, pz = az + dz * t;
  const ex = q.x - px, ez = q.z - pz, d = Math.hypot(ex, ez);
  if (d >= r) return false;
  if (d < 1e-5) { const nx = -dz / Math.sqrt(L2), nz = dx / Math.sqrt(L2); q.x = px + nx * r; q.z = pz + nz * r; }
  else { q.x = px + ex / d * r; q.z = pz + ez / d * r; }
  return true;
}
function bordoPedana(nome, x, z) {
  const p = DATI.posti[nome];
  if (p.forma === 'cerchio') return Math.hypot(x - p.x, z - p.z) - p.r;
  const c = Math.cos(p.rot), s = Math.sin(p.rot), dx = x - p.x, dz = z - p.z;
  const lx = dx * c - dz * s, lz = dx * s + dz * c, ax = Math.abs(lx) - p.d / 2, az = Math.abs(lz) - p.w / 2;
  return Math.hypot(Math.max(ax, 0), Math.max(az, 0)) + Math.min(Math.max(ax, az), 0);
}
const MARGINE_PED = RAGGIO + 0.12;
function fuoriPedana(nome, q, m) {
  const p = DATI.posti[nome], d = bordoPedana(nome, q.x, q.z);
  if (d >= m) return;
  if (p.forma === 'cerchio') { const dx = q.x - p.x, dz = q.z - p.z, D = Math.hypot(dx, dz) || 1e-4; q.x = p.x + dx / D * (p.r + m); q.z = p.z + dz / D * (p.r + m); return; }
  const c = Math.cos(p.rot), s = Math.sin(p.rot), dx = q.x - p.x, dz = q.z - p.z;
  let lx = dx * c - dz * s, lz = dx * s + dz * c;
  const hx = p.d / 2 + m, hz = p.w / 2 + m;
  if (hx - Math.abs(lx) < hz - Math.abs(lz)) lx = Math.sign(lx || 1) * hx; else lz = Math.sign(lz || 1) * hz;
  q.x = p.x + lx * c + lz * s; q.z = p.z - lx * s + lz * c;
}
const pedaneDi = quota => Object.keys(DATI.posti).filter(n => Math.abs(DATI.posti[n].y - quota) < 0.8);
const leggiiDi = quota => Object.values(DATI.posti).filter(p => Math.abs(p.y - quota) < 0.8).map(p => [p.leggio[0], p.leggio[1], 0.32 + RAGGIO]);
// sistema un punto: fuori da pareti, pedane, leggii e ostacoli; dentro le aree alla stessa quota. Restituisce la nuova quota (o null)
function sistema(q, quota) {
  const peds = pedaneDi(quota), leg = leggiiDi(quota);
  for (let it = 0; it < 4; it++) {
    for (const s of SEGMENTI) if (segApplica(s, quota)) spingiSegmento(q, s, MARG);
    for (const [x, z, r, y0, y1] of CERCHI) { if (quota < y0 - 0.4 || quota > y1 + 0.4) continue; const dx = q.x - x, dz = q.z - z, d = Math.hypot(dx, dz), rr = r + RAGGIO; if (d < rr) { if (d < 1e-4) q.x = x + rr; else { q.x = x + dx / d * rr; q.z = z + dz / d * rr; } } }
    for (const [x, z, r] of leg) { const dx = q.x - x, dz = q.z - z, d = Math.hypot(dx, dz); if (d < r) { if (d < 1e-4) q.x = x + r; else { q.x = x + dx / d * r; q.z = z + dz / d * r; } } }
    for (const n of peds) fuoriPedana(n, q, MARGINE_PED);
    if (!areaDi(q.x, q.z, quota)) { const v = vicinoAree(q, quota); if (!v) return null; q.x = v[0]; q.z = v[1]; }
  }
  const a = areaDi(q.x, q.z, quota); if (!a) return null;
  for (const s of SEGMENTI) if (segApplica(s, quota) && spingiSegmento(q.clone(), s, MARG - 0.02)) return null;
  for (const n of peds) if (bordoPedana(n, q.x, q.z) < MARGINE_PED - 0.02) return null;
  return quotaArea(a, q.x, q.z);
}
function puntoLibero(p, quota) {
  const q = p.clone(); const r = sistema(q, quota); if (r !== null) return { q, quota: r };
  for (let d = 0.5; d < 12; d += 0.5) for (let a = 0; a < 6.28; a += 0.4) { const t = new THREE.Vector3(p.x + Math.sin(a) * d, 0, p.z + Math.cos(a) * d); const rr = sistema(t, quota); if (rr !== null) return { q: t, quota: rr }; }
  return { q: USCITA.clone(), quota: Y(0) };
}

// ------------------------------------------------------------------ ascensore: entrare, scegliere il piano, andare, uscire
let fermataCabina = -1;   // livello a cui è ferma la cabina (-1 = sotto, all'archivio)
function interno() { return aMondo(0.12, cabina.position.y + OCCHI, 1.35); }
const PANNELLO_L = () => aMondo(1.02, cabina.position.y + 1.25, 0.86);
function nascondiTutto() {
  $('joy').hidden = true; $('btnGuida').hidden = true; $('btnTorna').hidden = true;
  $('info').classList.remove('vis', 'aperta', 'conGuida'); misuraInfo();
  mostraEtichetta(null);
}
function inCabina(k) {
  if (k !== undefined) { cabina.position.y = Y(k); fermataCabina = k; impostaPorte(1); impostaPiano(MUSEO.livelli[k].display, 0); }
  pos.copy(interno());
  const v = guardaVerso(PANNELLO_L()); yaw = v.yaw; pitch = v.pitch;
  for (const k2 in bottoni) accendiBottone(+k2, false);
  stato = 'pannello'; volo = null; oss = null; guida = null; salvato.ok = false;
  nascondiTutto(); $('btnAscensore').hidden = true; $('pianoNome').hidden = true;
  dimensiona();
  sugg(fermataCabina < 0 ? 'Tocca un piano sulla pulsantiera' : 'Scegli il piano sulla pulsantiera');
  sporco = true;
}
function premi(k) {
  if (stato !== 'pannello') return;
  if (k === fermataCabina) { accendiBottone(k, true); suono.bip(); nascondiSugg(); stato = 'uscita'; anim = { t: 0, da: pos.clone(), yaw0: yaw, pitch0: pitch }; setTimeout(() => accendiBottone(k, false), 400); return; }
  stato = 'corsa'; accendiBottone(k, true); suono.bip(); nascondiSugg();
  chiediLivelloSubito(k);
  anim = { t: 0, yaw0: yaw, pitch0: pitch, y0: cabina.position.y, y1: Y(k), k, porte0: portaAperta };
}
function chiediLivelloSubito(k) { if (!LIVELLO_PRONTO['L' + k]) costruisciLivello(k).then(() => aggiornaRiflessi(k)); if (coda.primoFatto) chiediLivello(k); }
function entraLibero(primaVolta) {
  stato = 'libero'; volo = null; oss = null; guida = null;
  $('info').classList.remove('vis', 'aperta', 'conGuida'); misuraInfo();
  $('joy').hidden = false; $('btnGuida').hidden = false; $('btnTorna').hidden = true; $('btnAscensore').hidden = false;
  canvas.style.cursor = 'grab';
  if (primaVolta) sugg(mobile ? 'Muovi il cerchio in basso per camminare · trascina il dito per guardarti intorno' : 'W A S D o frecce per camminare · trascina col mouse per guardarti intorno', 6500);
  sporco = true;
}
// tornare all'ascensore: la cabina arriva al livello in cui si è, si entra
function chiamaAscensore() {
  const k = livelloDiY(quotaPiano);
  cabina.position.y = Y(k); fermataCabina = k; impostaPorte(1); impostaPiano(MUSEO.livelli[k].display, 0);
  const dentro = interno(), g = guardaVerso(PANNELLO_L(), dentro);
  $('info').classList.remove('vis', 'aperta', 'conGuida'); misuraInfo(); mostraEtichetta(null);
  vola({ p: dentro, yaw: g.yaw, pitch: g.pitch }, () => { inCabina(); });
}

// ------------------------------------------------------------------ voli della telecamera
function ostacoli(quota) { return Object.values(DATI.posti).filter(p => Math.abs(p.y - quota) < 0.8).map(p => [p.x, p.z, (p.forma === 'cerchio' ? p.r : p.w / 2) + 0.7]); }
// v2: libero per chi vola (visita guidata): dentro un'area del piano, fuori dalle pedane, dall'arredo e dai muri
function liberoVolo(x, z, quota, m = 0.45) {
  if (!areaDi(x, z, quota, 0.3)) return false;
  for (const n of pedaneDi(quota)) if (bordoPedana(n, x, z) < m) return false;
  for (const [ox, oz, r, y] of OSTACOLI_ARREDO) if (Math.abs(y - quota) < 0.8 && Math.hypot(x - ox, z - oz) < r + m) return false;
  for (const [cx, cz, r, y0, y1] of CERCHI) if (quota > y0 - 0.4 && quota < y1 + 0.4 && Math.hypot(x - cx, z - cz) < r + m) return false;
  const q = new THREE.Vector3(x, 0, z);
  for (const s of SEGMENTI) if (segApplica(s, quota) && spingiSegmento(q.clone(), s, m)) return false;
  return true;
}
function lineaLibera(a, b, quota) {
  const L = Math.hypot(b.x - a.x, b.z - a.z), n = Math.max(2, Math.ceil(L / 0.25));
  for (let i = 1; i < n; i++) { const t = i / n; if (!liberoVolo(a.x + (b.x - a.x) * t, a.z + (b.z - a.z) * t, quota)) return false; }
  return true;
}
function stradaGriglia(a, b, quota) {
  const P = 0.5, xs = [], zs = [];
  for (const ar of AREE) if (Math.abs(quotaArea(ar, (ar.x0 + ar.x1) / 2, (ar.z0 + ar.z1) / 2) - quota) < 0.6) { xs.push(ar.x0, ar.x1); zs.push(ar.z0, ar.z1); }
  if (!xs.length) return null;
  const x0 = Math.min(...xs), z0 = Math.min(...zs), NX = Math.ceil((Math.max(...xs) - x0) / P) + 1, NZ = Math.ceil((Math.max(...zs) - z0) / P) + 1;
  const cella = (x, z) => [clamp(Math.round((x - x0) / P), 0, NX - 1), clamp(Math.round((z - z0) / P), 0, NZ - 1)];
  const lib = new Int8Array(NX * NZ).fill(-1);
  const ok = (i, j) => { const id = j * NX + i; if (lib[id] < 0) lib[id] = liberoVolo(x0 + i * P, z0 + j * P, quota) ? 1 : 0; return lib[id] === 1; };
  const [ai, aj] = cella(a.x, a.z), [bi, bj] = cella(b.x, b.z);
  const g = new Float32Array(NX * NZ).fill(1e9), da = new Int32Array(NX * NZ).fill(-1), chiuso = new Uint8Array(NX * NZ);
  const aperti = [[Math.hypot(bi - ai, bj - aj), ai, aj]]; g[aj * NX + ai] = 0;
  let trovato = false, it = 0;
  while (aperti.length && it++ < 40000) {
    let bk = 0; for (let k = 1; k < aperti.length; k++) if (aperti[k][0] < aperti[bk][0]) bk = k;
    const [, i, j] = aperti.splice(bk, 1)[0], id = j * NX + i;
    if (chiuso[id]) continue; chiuso[id] = 1;
    if (i === bi && j === bj) { trovato = true; break; }
    for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]) {
      const ni = i + di, nj = j + dj; if (ni < 0 || nj < 0 || ni >= NX || nj >= NZ) continue;
      const nid = nj * NX + ni; if (chiuso[nid]) continue;
      const fine = (ni === bi && nj === bj);
      if (!fine && !ok(ni, nj) && Math.hypot(ni - ai, nj - aj) > 2.5) continue;
      const ng = g[id] + Math.hypot(di, dj);
      if (ng < g[nid]) { g[nid] = ng; da[nid] = id; aperti.push([ng + Math.hypot(bi - ni, bj - nj), ni, nj]); }
    }
  }
  if (!trovato) return null;
  const celle = []; for (let id = bj * NX + bi; id >= 0; id = da[id]) celle.push(new THREE.Vector3(x0 + (id % NX) * P, 0, z0 + Math.floor(id / NX) * P));
  celle.reverse();
  // tolgo i punti inutili (linea libera tra i punti tenuti)
  const tenuti = [a.clone()]; let i = 0;
  while (i < celle.length - 1) { let j = celle.length - 1; while (j > i + 1 && !lineaLibera(celle[i], celle[j], quota)) j--; tenuti.push(celle[j].clone()); i = j; }
  tenuti[tenuti.length - 1] = b.clone();
  for (let k = 1; k < tenuti.length - 1; k++) tenuti[k].y = lerp(a.y, b.y, k / (tenuti.length - 1));
  return tenuti;
}
function percorso(a, b) {
  const qa = a.y - OCCHI, qb = b.y - OCCHI;
  if (Math.abs(qa - qb) > 1.5 || stato === 'pannello' || stato === 'uscita') {
    const mezzo = MUSEO.volo ? MUSEO.volo(a, b) : [];
    return new THREE.CatmullRomCurve3([a.clone(), ...mezzo, b.clone()], false, 'centripetal');
  }
  const ql = Y(livelloDiY(qa + 0.6));
  if (!lineaLibera(a, b, ql)) { const strada = stradaGriglia(a, b, ql); if (strada && strada.length > 2) return new THREE.CatmullRomCurve3(strada, false, 'centripetal', 0.2); }
  const m = a.clone().add(b).multiplyScalar(0.5);
  for (let it = 0; it < 4; it++) {
    for (const [x, z, r] of ostacoli(qa)) {
      for (const k of [0.25, 0.5, 0.75]) {
        const p = k === 0.5 ? m : (k < 0.5 ? a.clone().lerp(m, k * 2) : m.clone().lerp(b, (k - 0.5) * 2));
        const dx = p.x - x, dz = p.z - z, d = Math.hypot(dx, dz);
        if (d < r && Math.hypot(a.x - x, a.z - z) > r * 0.9 && Math.hypot(b.x - x, b.z - z) > r * 0.9) {
          const ux = d > 1e-3 ? dx / d : 1, uz = d > 1e-3 ? dz / d : 0; m.x += ux * (r - d) * 1.6; m.z += uz * (r - d) * 1.6;
        }
      }
    }
  }
  return new THREE.CatmullRomCurve3([a.clone(), m, b.clone()], false, 'centripetal');
}
function posaAttuale() {
  if (stato === 'osserva' && oss) { const p = posOsserva(); const g = guardaVerso(oss.T, p); return { p, yaw: g.yaw, pitch: g.pitch }; }
  return { p: pos.clone(), yaw, pitch };
}
function vola(a, poi) {
  const da = posaAttuale();
  const curva = percorso(da.p, a.p), L = curva.getLength();
  volo = { curva, t: 0, dur: clamp(0.9 + L * 0.1, 1.0, 5.0), da, a, poi };
  stato = 'volo'; mostraEtichetta(null); $('joy').hidden = true; $('btnGuida').hidden = true;
}

// ------------------------------------------------------------------ modalità «osserva»
const Q = new THREE.Vector3();
function posOsserva(o = oss, d) { d = d ?? dEff(o); const c = Math.cos(o.el); return Q.set(o.T.x + Math.sin(o.az) * c * d, o.T.y + Math.sin(o.el) * d, o.T.z + Math.cos(o.az) * c * d).clone(); }
// pedana a parete: la vista gira intorno all'auto solo sul davanti (±75°), così l'auto non entra mai nel muro
function giraVista(da) {
  const lim = 75 * Math.PI / 180;
  let rel = Math.atan2(Math.sin(oss.az + da - oss.fronte), Math.cos(oss.az + da - oss.fronte));
  if (rel > lim || rel < -lim) { rel = clamp(rel, -lim, lim); oss.vaz = 0; }
  oss.az = oss.fronte + rel; oss.lim = limiteD(oss.az, oss.s.ped);
}
function limiteD(az, ped) {
  const p0 = DATI.posti[ped], sx = Math.sin(az), sz = Math.cos(az), quota = p0.y;
  const peds = pedaneDi(quota);
  for (let t = 0.5; t < 14; t += 0.1) {
    const px = p0.x + sx * t, pz = p0.z + sz * t;
    if (!areaDi(px, pz, quota, 0.3)) return t - 0.15;
    const q = new THREE.Vector3(px, 0, pz);
    for (const s of SEGMENTI) if (segApplica(s, quota) && spingiSegmento(q.clone(), s, 0.35)) return t - 0.15;
    for (const n of peds) if (n !== ped && bordoPedana(n, px, pz) < 0.25) return t - 0.15;
    for (const [ox, oz, r, y] of OSTACOLI_ARREDO) if (r > 0.3 && Math.abs(y - quota) < 0.8 && Math.hypot(px - ox, pz - oz) < r + 0.3) return t - 0.15;
  }
  return 14;
}
function dMin(o = oss) {
  const v = INFO[o.s.ped], P = PERNI[o.s.ped];
  const ang = P ? P.ang + P.perno.rotation.y : 0;
  const cosb = Math.abs(Math.sin(ang) * Math.sin(o.az) + Math.cos(ang) * Math.cos(o.az)), sinb = Math.sqrt(Math.max(0, 1 - cosb * cosb));
  const ext = 0.5 * (v.lung * cosb + (v.larg + 0.05) * sinb);
  return (ext + 0.75) / Math.cos(o.el);
}
function dFit(o) {
  const v = INFO[o.s.ped];
  const vfov = camera.fov * Math.PI / 180, tv = Math.tan(vfov / 2), th = tv * camera.aspect;
  return Math.max((0.5 * v.lung + 0.45) / th, 1.4 / tv);
}
const lontano = o => Math.min(Math.max(o.fit * 1.45, 7.5), o.lim);
function dMax(o = oss) { return Math.max(dMin(o) + 0.3, lontano(o)); }
function dEff(o = oss) { return clamp(o.d, dMin(o), Math.max(dMin(o), lontano(o))); }
function salva() { if (stato === 'libero') { salvato.pos.copy(pos); salvato.yaw = yaw; salvato.pitch = pitch; salvato.q = quotaPiano; salvato.ok = true; } }
function entraOsserva(s, daGuida) {
  if (STATO_AUTO[s.ped] !== 'ok') { chiediLivelloSubito(s.livello); if (STATO_AUTO[s.ped] !== 'errore') piccola('Arriva la ' + s.modello + '…'); }
  salva();
  const da = posaAttuale().p, p = DATI.posti[s.ped];
  const T0 = new THREE.Vector3(p.x, p.y + p.h + 0.5, p.z);
  const cand = [];
  if (!daGuida && Math.abs(da.y - OCCHI - p.y) < 1) cand.push(Math.atan2(da.x - p.x, da.z - p.z));
  cand.push(Math.atan2(s.dir[0], s.dir[1]));
  const serve = p.forma === 'rett' ? 5.2 : 8.0;
  if (p.forma !== 'rett') { const a0 = cand[0]; for (let k = 1; k <= 8; k++) for (const sg of [1, -1]) cand.push(a0 + sg * k * Math.PI / 8); }
  let az = cand[0], best = -1;
  for (const a of cand) { const l = limiteD(a, s.ped); if (l >= serve) { az = a; best = l; break; } if (l > best) { best = l; az = a; } }
  const parete = p.forma === 'rett', fronte = Math.atan2(p.verso[0], p.verso[1]);
  if (parete) { const P = PERNI[s.ped]; if (P) { P.ang = 0; P.vel = 0; P.giro.rotation.y = 0; } }
  const o = { s, T: T0, az, el: 0.2, d: 0, fit: 0, lim: limiteD(az, s.ped), parete, fronte, vaz: 0 };
  if (parete) { const lim = 75 * Math.PI / 180, rel = clamp(Math.atan2(Math.sin(o.az - fronte), Math.cos(o.az - fronte)), -lim, lim); o.az = fronte + rel; o.lim = limiteD(o.az, s.ped); }
  o.fit = dFit(o); o.d = Math.min(Math.max(o.fit * 1.25, 6.0), o.lim);
  if (guida === null) $('info').classList.remove('conGuida');
  mostraInfo(s);
  const fine = posOsserva(o, dEff(o)), g = guardaVerso(T0, fine);
  vola({ p: fine, yaw: g.yaw, pitch: g.pitch }, () => {
    oss = o; stato = 'osserva'; quotaPiano = p.y; $('btnTorna').hidden = false; canvas.style.cursor = 'grab';
    if (!suggOsserva) { suggOsserva = true; sugg((o.parete ? 'Trascina per girarle intorno' : 'Trascina per girarla') + (mobile ? ' · due dita per lo zoom' : ' · rotella per lo zoom'), 5000); }
  });
  oss = null;
  $('tornaTesto').textContent = guida !== null ? 'Esci dalla visita' : 'Torna al museo';
}
let suggOsserva = false;
function guardaPannello(s, daGuida) {
  salva();
  const p = DATI.posti[s.posto];
  const T0 = new THREE.Vector3(p.x, p.y + p.h + 1.35, p.z);
  const dd = (p.forma === 'rett' ? p.d / 2 : p.r) + 3.0;
  const dove = new THREE.Vector3(p.x + p.verso[0] * dd, p.y + OCCHI, p.z + p.verso[1] * dd);
  if (!daGuida) $('info').classList.remove('conGuida');
  mostraInfo(s);
  const g = guardaVerso(T0, dove);
  vola({ p: dove, yaw: g.yaw, pitch: g.pitch }, () => { pos.copy(dove); quotaPiano = p.y; yaw = g.yaw; pitch = g.pitch; stato = 'giro'; $('btnTorna').hidden = false; });
  oss = null;
  $('tornaTesto').textContent = guida !== null ? 'Esci dalla visita' : 'Torna al museo';
}
function tornaAlMuseo() {
  $('info').classList.remove('aperta', 'conGuida', 'vis'); misuraInfo();
  $('btnTorna').hidden = true; nascondiSugg();
  guida = null;
  let p, y, pi, q;
  if (salvato.ok) { p = salvato.pos.clone(); y = salvato.yaw; pi = salvato.pitch; q = salvato.q; }
  else { const a = posaAttuale(); q = livelloQuota(a.p.y); const l = puntoLibero(a.p, q); p = l.q; q = l.quota; p.y = q + OCCHI; y = a.yaw; pi = 0; }
  vola({ p, yaw: y, pitch: pi }, () => { pos.copy(p); quotaPiano = q; yaw = y; pitch = pi; entraLibero(false); });
  oss = null;
}
function livelloQuota(yOcchi) { return Y(livelloDiY(yOcchi - OCCHI + 0.5)); }

// ------------------------------------------------------------------ visita guidata
function vaiGuida(i) {
  salva();
  guida = (i + SCHEDE.length) % SCHEDE.length;
  const s = SCHEDE[guida];
  $('info').classList.add('conGuida');
  $('punti').innerHTML = '<span class="barra"><i style="width:' + Math.round((guida + 1) / SCHEDE.length * 100) + '%"></i></span>';
  if (s.livello !== undefined) chiediLivelloSubito(s.livello);
  $('tappaNome').textContent = 'Visita guidata · ' + (guida + 1) + ' di ' + SCHEDE.length;
  $('btnTorna').hidden = false; $('tornaTesto').textContent = 'Esci dalla visita';
  if (s.tipo === 'auto') { entraOsserva(s, true); return; }
  if (s.tipo === 'pannello') { guardaPannello(s, true); return; }
  mostraInfo(s);
  const p = new THREE.Vector3(...s.cam), g = guardaVerso(new THREE.Vector3(...s.guarda), p);
  vola({ p, yaw: g.yaw, pitch: g.pitch }, () => { pos.copy(p); quotaPiano = livelloQuota(p.y); yaw = g.yaw; pitch = g.pitch; stato = 'giro'; });
  oss = null;
}

// ------------------------------------------------------------------ evidenza della vettura vicina
const ANELLI = {};
function creaAnelli(k) {
  for (const s of AUTOS) {
    if (s.livello !== k) continue;
    const p = DATI.posti[s.ped];
    let geo;
    if (p.forma === 'cerchio') geo = new THREE.RingGeometry(p.r + 0.06, p.r + 0.16, 96);
    else {
      const sh = new THREE.Shape(), a = p.d / 2 + 0.16, b = p.w / 2 + 0.16, c = p.d / 2 + 0.06, d = p.w / 2 + 0.06;
      sh.moveTo(-a, -b); sh.lineTo(a, -b); sh.lineTo(a, b); sh.lineTo(-a, b); sh.lineTo(-a, -b);
      const h = new THREE.Path(); h.moveTo(-c, -d); h.lineTo(-c, d); h.lineTo(c, d); h.lineTo(c, -d); h.lineTo(-c, -d); sh.holes.push(h);
      geo = new THREE.ShapeGeometry(sh);
    }
    const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: ACCENTO, transparent: true, opacity: 0, depthWrite: false, toneMapped: false, side: THREE.DoubleSide }));
    const gr = new THREE.Group(); gr.position.set(p.x, p.y + 0.008, p.z); gr.rotation.y = p.forma === 'rett' ? p.rot : 0;
    m.rotation.x = -Math.PI / 2; m.visible = false; m.userData.noRay = true; m.renderOrder = 2; gr.add(m);
    scene.add(gr); ANELLI[s.ped] = { m, k: 0 };
  }
}
let vicina = null;
const ETICHETTA_ASC = { id: 'ascensore' };
function cercaVicina() {
  if (stato !== 'libero') return null;
  const fx = -Math.sin(yaw), fz = -Math.cos(yaw);
  // l'ascensore
  { const dx = PORTA.x - pos.x, dz = PORTA.z - pos.z, D = Math.hypot(dx, dz); if (D < 3.2 && (fx * dx + fz * dz) / Math.max(D, 0.01) > 0.3) return ETICHETTA_ASC; }
  let best = null, bs = 1e9;
  for (const s of AUTOS) {
    const p = DATI.posti[s.ped]; if (Math.abs(p.y - quotaPiano) > 0.8) continue;
    const dx = p.x - pos.x, dz = p.z - pos.z, D = Math.hypot(dx, dz), bordo = bordoPedana(s.ped, pos.x, pos.z);
    if (bordo > 3.6) continue;
    const dot = (fx * dx + fz * dz) / D; if (dot < 0.5) continue;
    const sc = bordo - dot * 2; if (sc < bs) { bs = sc; best = s; }
  }
  return best;
}
function mostraEtichetta(s) {
  vicina = s;
  if (!s) { $('etichetta').classList.remove('vis'); return; }
  if (s === ETICHETTA_ASC) { $('eNome').textContent = 'Ascensore'; $('eAzione').textContent = 'Tocca per cambiare piano'; }
  else { $('eNome').textContent = s.tipo === 'auto' ? s.modello + ' · ' + s.anno : s.titolo; $('eAzione').textContent = s.tipo === 'auto' ? 'Tocca per vedere' : 'Tocca per leggere'; }
  $('etichetta').classList.add('vis');
}
const PR = new THREE.Vector3();
function piazzaEtichetta() {
  if (!vicina) return;
  if (vicina === ETICHETTA_ASC) PR.set(PORTA.x, quotaPiano + 2.6, PORTA.z).project(camera);
  else { const p = DATI.posti[vicina.ped], v = INFO[vicina.ped]; PR.set(p.x, p.y + p.h + v.alt + 0.35, p.z).project(camera); }
  let sx = (PR.x * 0.5 + 0.5) * innerWidth, sy = (-PR.y * 0.5 + 0.5) * innerHeight;
  if (PR.z > 1) sy = innerHeight * 0.4;
  sx = clamp(sx, 90, innerWidth - 90); sy = clamp(sy, 140, innerHeight - 170);
  $('etichetta').style.left = sx + 'px'; $('etichetta').style.top = sy + 'px';
}

// ------------------------------------------------------------------ comandi: joystick, tastiera, dita
const joy = { id: null, x: 0, y: 0, cx: 0, cy: 0 };
const JR = 46;
function muoviJoy(e) {
  let dx = e.clientX - joy.cx, dy = e.clientY - joy.cy; const L = Math.hypot(dx, dy);
  if (L > JR) { dx *= JR / L; dy *= JR / L; }
  $('pomello').style.transform = 'translate(' + dx + 'px,' + dy + 'px)';
  joy.x = dx / JR; joy.y = -dy / JR;
}
$('joy').addEventListener('pointerdown', e => {
  e.preventDefault(); e.stopPropagation(); if (joy.id !== null) return;
  try { $('joy').setPointerCapture(e.pointerId); } catch (_) { }
  const r = $('joy').getBoundingClientRect(); joy.cx = r.left + r.width / 2; joy.cy = r.top + r.height / 2; joy.id = e.pointerId;
  $('joy').classList.add('usato'); muoviJoy(e); nascondiSugg(); suono.sblocca();
});
$('joy').addEventListener('pointermove', e => { if (e.pointerId === joy.id) { e.preventDefault(); muoviJoy(e); } });
const lasciaJoy = e => { if (e.pointerId !== joy.id) return; joy.id = null; joy.x = joy.y = 0; $('pomello').style.transform = ''; $('joy').classList.remove('usato'); };
$('joy').addEventListener('pointerup', lasciaJoy); $('joy').addEventListener('pointercancel', lasciaJoy);
const tasti = new Set();
addEventListener('keydown', e => {
  const k = e.key.length === 1 ? e.key.toLowerCase() : e.key;
  tasti.add(k);
  if (k === 'Escape') { if (stato === 'osserva' || stato === 'giro') tornaAlMuseo(); else if ($('info').classList.contains('aperta')) apriInfo(false); }
  if (guida !== null && (stato === 'osserva' || stato === 'giro') && (k === 'PageDown' || k === 'n')) vaiGuida(guida + 1);
  if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', ' '].includes(k)) e.preventDefault();
});
addEventListener('keyup', e => tasti.delete(e.key.length === 1 ? e.key.toLowerCase() : e.key));
addEventListener('blur', () => tasti.clear());
const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
const dita = new Map();
let pizzico = null, inerzia = { tm: 0 };
function distDita() { const [a, b] = [...dita.values()]; return Math.hypot(a.x - b.x, a.y - b.y); }
canvas.addEventListener('pointerdown', e => {
  e.preventDefault();
  try { canvas.setPointerCapture(e.pointerId); } catch (_) { }
  dita.set(e.pointerId, { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t0: performance.now(), mosso: false });
  if (dita.size === 2 && stato === 'osserva') { pizzico = { d0: Math.max(20, distDita()), dd: dEff() }; for (const d of dita.values()) d.mosso = true; }
  if (stato === 'osserva') { const P = PERNI[oss.s.ped]; P.vel = 0; oss.vaz = 0; inerzia.tm = 0; }
  if (stato === 'libero' || stato === 'osserva' || stato === 'giro') canvas.style.cursor = 'grabbing';
  suono.sblocca();
});
canvas.addEventListener('pointermove', e => {
  const d = dita.get(e.pointerId);
  if (!d) { if (e.pointerType === 'mouse' && stato === 'libero') canvas.style.cursor = colpisci(e.clientX, e.clientY) ? 'pointer' : 'grab'; return; }
  const dx = e.clientX - d.x, dy = e.clientY - d.y; d.x = e.clientX; d.y = e.clientY;
  if (dita.size >= 2) { if (pizzico && stato === 'osserva') { oss.d = clamp(pizzico.dd * pizzico.d0 / Math.max(20, distDita()), dMin(), dMax()); sporco = true; } return; }
  if (!d.mosso && Math.hypot(e.clientX - d.x0, e.clientY - d.y0) > 9) d.mosso = true;
  if (!d.mosso) return;
  if (stato === 'osserva') {
    const P = PERNI[oss.s.ped], k = 5.2 / Math.min(innerWidth, 900), now = performance.now();
    if (oss.parete) { giraVista(-dx * k * 0.8); oss.vaz = -dx * k * 0.8 / Math.max(0.008, (now - (inerzia.tm || d.t0)) / 1000); inerzia.tm = now; oss.el = clamp(oss.el + dy * 0.004, 0.03, 0.8); sporco = true; return; }
    P.ang += dx * k; P.vel = dx * k / Math.max(0.008, (now - (inerzia.tm || d.t0)) / 1000); inerzia.tm = now;
    P.giro.rotation.y = P.ang; oss.el = clamp(oss.el + dy * 0.004, 0.03, 0.8); sporco = true;
  } else if (stato === 'libero' || stato === 'giro' || stato === 'pannello' || stato === 'pano') {
    const k = (camera.fov * Math.PI / 180) / innerHeight * 1.05;
    yaw += dx * k; pitch = clamp(pitch + dy * k, stato === 'pannello' ? -1.0 : -0.75, stato === 'pannello' ? 1.0 : 0.75); sporco = true;
  }
});
const fineDito = e => {
  const d = dita.get(e.pointerId); if (!d) return;
  dita.delete(e.pointerId);
  if (dita.size < 2) pizzico = null;
  if (stato === 'osserva' && d.mosso && dita.size === 0 && oss.parete) { if (performance.now() - inerzia.tm > 80) oss.vaz = 0; oss.vaz = clamp(oss.vaz, -3, 3); }
  else if (stato === 'osserva' && d.mosso && dita.size === 0) { const P = PERNI[oss.s.ped]; if (performance.now() - inerzia.tm > 80) P.vel = 0; P.vel = clamp(P.vel, -4, 4); }
  if (!d.mosso && e.type === 'pointerup' && performance.now() - d.t0 < 600) tocco(e.clientX, e.clientY);
  if (dita.size === 0) canvas.style.cursor = 'grab';
  sporco = true;
};
canvas.addEventListener('pointerup', fineDito); canvas.addEventListener('pointercancel', fineDito);
canvas.addEventListener('contextmenu', e => e.preventDefault());
canvas.addEventListener('wheel', e => { e.preventDefault(); if (stato !== 'osserva') return; oss.d = clamp(dEff() * Math.exp(e.deltaY * 0.0012), dMin(), dMax()); sporco = true; }, { passive: false });
function colpisci(cx, cy) {
  ndc.set(cx / innerWidth * 2 - 1, -(cy / innerHeight) * 2 + 1); ray.setFromCamera(ndc, camera);
  const h = ray.intersectObjects(CLIC, false)[0];
  return h && h.distance < 16 ? h.object.userData.fermata : null;
}
function tocco(cx, cy) {
  if (stato === 'pannello') {
    ndc.set(cx / innerWidth * 2 - 1, -(cy / innerHeight) * 2 + 1); ray.setFromCamera(ndc, camera);
    const aree = Object.values(bottoni).flatMap(b => [b.area, b.corpo, b.fronte]);
    const h = ray.intersectObjects(aree, false)[0];
    if (h) premi(h.object.userData.bottone); else sugg('Tocca un piano sulla pulsantiera');
    return;
  }
  if (stato === 'libero' || stato === 'giro') {
    const ped = colpisci(cx, cy);
    if (ped) { const s = SCHEDE.find(s => s.ped === ped); if (!s) return; if (guida !== null) vaiGuida(SCHEDE.indexOf(s)); else if (s.tipo === 'auto') entraOsserva(s); else guardaPannello(s); }
  }
  if (stato === 'osserva' && $('info').classList.contains('aperta')) apriInfo(false);
}
$('etichetta').addEventListener('click', () => {
  if (!vicina || stato !== 'libero') return;
  if (vicina === ETICHETTA_ASC) chiamaAscensore(); else if (vicina.tipo === 'auto') entraOsserva(vicina); else guardaPannello(vicina);
});

// ------------------------------------------------------------------ scheda compatta
function mostraInfo(s) {
  $('sNome').textContent = s.tipo === 'auto' ? s.modello + ' · ' + s.anno : s.titolo;
  $('sSotto').textContent = s.tipo === 'auto' ? s.breve : s.kicker;
  let h = '<div class="dentro"><p id="kicker">' + s.kicker + '</p>';
  if (s.tipo === 'auto') {
    h += '<p class="gira"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12a8 8 0 0 1 14-5.3M20 12a8 8 0 0 1-14 5.3"/><path d="M18 3v4h-4M6 21v-4h4"/></svg>' + (mobile ? 'Trascina per farla girare · due dita per avvicinarti' : 'Trascina per farla girare · rotella per avvicinarti') + '</p>';
    h += '<dl><dt>Anno</dt><dd>' + s.anno + '</dd><dt>Piloti</dt><dd>' + s.piloti.join(', ') + '</dd><dt>Motore</dt><dd>' + s.motore + '</dd></dl>';
    h += '<ul>' + s.risultati.map(r => '<li>' + r + '</li>').join('') + '</ul>';
    if (s.nota) h += '<p class="nota">' + s.nota + '</p>';
    h += '<p class="fonte">' + (s.fonte || MUSEO.fonteAuto) + (s.mod ? ' Modello 3D: ' + s.mod[1] + ' (Sketchfab), ' + s.mod[3] + (s.mod[2] ? '; ' + s.mod[2] : '') + '.' : '') + '</p>';
  } else h += s.html;
  h += '<button class="chiudi" id="chiudiInfo">Chiudi la scheda</button></div>';
  $('corpo').innerHTML = h; $('corpo').scrollTop = 0;
  $('chiudiInfo').onclick = () => apriInfo(false);
  $('info').classList.remove('aperta'); $('sApriT').textContent = 'Leggi';
  $('info').classList.add('vis');
  requestAnimationFrame(() => { $('info').style.setProperty('--hguida', ($('info').classList.contains('conGuida') ? $('guida').offsetHeight : 0) + 'px'); misuraInfo(); sporco = true; });
}
function apriInfo(si) {
  $('info').classList.toggle('aperta', si); $('sApriT').textContent = si ? 'Chiudi' : 'Leggi';
  if (si) $('corpo').scrollTop = 0;
  setTimeout(() => { misuraInfo(); sporco = true; }, 420);
}
$('striscia').onclick = () => apriInfo(!$('info').classList.contains('aperta'));
$('info').addEventListener('transitionend', () => { misuraInfo(); sporco = true; });
$('prec').onclick = () => { if (guida !== null) vaiGuida(guida - 1); };
$('succ').onclick = () => { if (guida !== null) vaiGuida(guida + 1); };
$('btnTorna').onclick = tornaAlMuseo;
$('btnGuida').onclick = () => { if (stato === 'libero') { nascondiSugg(); vaiGuida(0); } };

// ------------------------------------------------------------------ suggerimenti, finestre, crediti, podcast
let timerSugg;
function sugg(t, ms) { const s = $('sugg'); s.textContent = t; s.classList.add('vis'); clearTimeout(timerSugg); if (ms) timerSugg = setTimeout(nascondiSugg, ms); }
function nascondiSugg() { $('sugg').classList.remove('vis'); }
function finestra(html) { $('finestraCorpo').innerHTML = html + '<button id="chiudiF">Chiudi</button>'; $('finestra').classList.add('vis'); $('chiudiF').onclick = () => $('finestra').classList.remove('vis'); }
$('finestra').addEventListener('click', e => { if (e.target.id === 'finestra') $('finestra').classList.remove('vis'); });
$('btnCrediti').onclick = () => finestra('<h2>Crediti</h2><p><b>Modelli 3D delle vetture</b> (su Sketchfab): ' + Object.values(MOD).map(([id, aut, nota, lic, nome]) => '<a href="https://sketchfab.com/3d-models/' + id + '" target="_blank" rel="noopener">' + nome + '</a> · ' + aut + ', ' + lic + (nota ? ' (' + nota + ')' : '')).join('<br>') + '</p><p>Per il sito i modelli sono stati compressi e, dove serviva, riportati alla misura vera.</p>' + (FOTO_CREDITI.length ? '<p><b>Foto d\'epoca</b> (in bianco e nero sulle pareti):<br>' + FOTO_CREDITI.map(([a, b]) => a + ' · ' + b).join('<br>') + '</p>' : '') + MUSEO.creditiFine);
const podcast = { audio: null };
if (MUSEO.podcast) fetch(MUSEO.podcast, { method: 'HEAD' }).then(r => { if (r.ok) $('btnPodcast').hidden = false; }).catch(() => { });
$('btnPodcast').onclick = () => {
  if (!podcast.audio) {
    podcast.audio = new Audio(); podcast.audio.preload = 'auto'; podcast.audio.volume = 0.55;
    podcast.audio.addEventListener('error', () => { $('btnPodcast').classList.remove('attivo'); sugg('Il podcast non si riesce a caricare', 3500); });
    podcast.audio.src = MUSEO.podcast;
  }
  if (podcast.audio.paused) { const p = podcast.audio.play(); if (p && p.catch) p.catch(() => { }); $('btnPodcast').classList.add('attivo'); sugg(MUSEO.podcastTesto + ' · tocca di nuovo per la pausa', 3000); }
  else { podcast.audio.pause(); $('btnPodcast').classList.remove('attivo'); }
};
$('btnAscensore').onclick = () => { if (stato === 'libero') chiamaAscensore(); else if (stato === 'osserva' || stato === 'giro') { $('velo').classList.add('vis'); setTimeout(() => { const k = livelloDiY((oss ? oss.T.y : pos.y) - 1.2); guida = null; oss = null; $('btnTorna').hidden = true; inCabina(k); setTimeout(() => $('velo').classList.remove('vis'), 80); }, 480); } };
const suono = {
  ctx: null, hum: null,
  sblocca() { if (!this.ctx) { try { this.ctx = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { } } if (this.ctx && this.ctx.state === 'suspended') this.ctx.resume(); },
  tono(f, dur, vol, tipo = 'sine', att = 0.005) { if (!this.ctx) return; const c = this.ctx, o = c.createOscillator(), g = c.createGain(); o.type = tipo; o.frequency.value = f; g.gain.setValueAtTime(0, c.currentTime); g.gain.linearRampToValueAtTime(vol, c.currentTime + att); g.gain.exponentialRampToValueAtTime(0.0001, c.currentTime + dur); o.connect(g).connect(c.destination); o.start(); o.stop(c.currentTime + dur + 0.05); },
  bip() { this.sblocca(); this.tono(1240, 0.12, 0.05, 'sine'); },
  ding() { this.tono(1318.5, 1.6, 0.07); setTimeout(() => this.tono(1046.5, 1.9, 0.065), 260); },
  ronzio(on) {
    if (!this.ctx) return; const c = this.ctx;
    if (on) { const o = c.createOscillator(), f = c.createBiquadFilter(), g = c.createGain(); o.type = 'sawtooth'; o.frequency.value = 52; f.type = 'lowpass'; f.frequency.value = 180; g.gain.setValueAtTime(0, c.currentTime); g.gain.linearRampToValueAtTime(0.03, c.currentTime + 0.6); o.connect(f).connect(g).connect(c.destination); o.start(); this.hum = { o, g }; }
    else if (this.hum) { const { o, g } = this.hum; g.gain.linearRampToValueAtTime(0, c.currentTime + 0.5); o.stop(c.currentTime + 0.6); this.hum = null; }
  }
};

// ------------------------------------------------------------------ ogni fotogramma
const vel = new THREE.Vector2();
const VMAX = 1.7, VCORSA = 3.0;
function aggiorna(dt) {
  controllaVicinanza(performance.now());
  if (stato === 'corsa') {
    // porte che si chiudono, la cabina che va, il «ding», le porte che si aprono
    const a = anim; a.t += dt; const t = a.t;
    const chiudi = a.porte0 > 0.01 ? clamp(t / 1.2, 0, 1) : 1;
    if (a.porte0 > 0.01) impostaPorte(a.porte0 * (1 - liscio(chiudi)));
    const t0 = a.porte0 > 0.01 ? 1.4 : 0.4, dy = a.y1 - a.y0, dur = clamp(Math.abs(dy) / 2.6, 2.2, 7.0);
    const k = clamp((t - t0) / dur, 0, 1), e = morbido(k);
    cabina.position.y = a.y0 + dy * e;
    pos.copy(interno());
    const vv = k > 0 && k < 1 ? Math.min(1, Math.min(k, 1 - k) * 6) : 0;
    scossa.set(Math.sin(t * 31.7) * 0.0009 * vv, Math.sin(t * 41.3) * 0.0016 * vv + Math.sin(t * 17.1) * 0.001 * vv, 0);
    if (!a.partito && t > t0) { a.partito = true; suono.ronzio(true); }
    if (a.partito && k >= 1 && !a.fermo) { a.fermo = true; suono.ronzio(false); }
    // il display: il piano che si sta attraversando
    const yc = cabina.position.y; let lv = -1; for (let j = 0; j < NL; j++) if (yc >= Y(j) - 1.5) lv = j;
    impostaPiano(lv < 0 ? MUSEO.displaySotto : MUSEO.livelli[lv].display, k > 0 && k < 1 ? Math.sign(dy) : 0);
    const yaw0 = a.yaw0; yaw = yaw0 + angDiff(yaw0, VERSO_SALA) * liscio(clamp((t - t0 - dur * 0.6) / 1.2, 0, 1)); pitch = lerp(a.pitch0, 0.02, liscio(clamp((t - t0 - dur * 0.6) / 1.2, 0, 1)));
    if (k >= 1 && !a.ding) { a.ding = true; a.tding = t; suono.ding(); fermataCabina = a.k; }
    if (a.ding) impostaPorte(liscio(clamp((t - a.tding - 0.35) / 1.9, 0, 1)));
    if (a.ding && t - a.tding > 1.8) { stato = 'uscita'; scossa.set(0, 0, 0); accendiBottone(a.k, false); anim = { t: 0, da: pos.clone(), yaw0: yaw, pitch0: pitch }; }
    sporco = true;
  } else if (stato === 'uscita') {
    const a = anim; a.t += dt; const k = morbido(clamp(a.t / 2.2, 0, 1));
    const fine = USCITA.clone(); fine.y = cabina.position.y + OCCHI;
    pos.lerpVectors(a.da, fine, k); pitch = lerp(a.pitch0, -0.06, k); yaw = a.yaw0 + angDiff(a.yaw0, VERSO_SALA) * k;
    if (k >= 1) { quotaPiano = Y(fermataCabina); const prima = !coda.uscitoUnaVolta; coda.uscitoUnaVolta = true; entraLibero(prima); }
    sporco = true;
  } else if (stato === 'volo' && volo) {
    const c = volo; c.t += dt;
    const k = Math.min(1, c.t / c.dur), e = morbido(k);
    pos.copy(c.curva.getPointAt(e));
    const ko = morbido(clamp(k * 1.1, 0, 1));
    yaw = c.da.yaw + angDiff(c.da.yaw, c.a.yaw) * ko; pitch = lerp(c.da.pitch, c.a.pitch, ko);
    if (k >= 1) { volo = null; c.poi(); }
    sporco = true;
  } else if (stato === 'libero') {
    let jx = joy.x, jy = joy.y; const jl = Math.hypot(jx, jy);
    if (jl < 0.14) { jx = jy = 0; } else { const f = Math.pow((jl - 0.14) / 0.86, 1.4) / jl; jx *= f; jy *= f; }
    const ky = (tasti.has('w') || tasti.has('ArrowUp') ? 1 : 0) - (tasti.has('s') || tasti.has('ArrowDown') ? 1 : 0);
    const kx = (tasti.has('d') ? 1 : 0) - (tasti.has('a') ? 1 : 0);
    const gira = (tasti.has('ArrowLeft') ? 1 : 0) - (tasti.has('ArrowRight') ? 1 : 0) + (tasti.has('q') ? 1 : 0) - (tasti.has('e') ? 1 : 0);
    if (gira) { yaw += gira * 1.6 * dt; sporco = true; }
    const vm = tasti.has('Shift') ? VCORSA : VMAX;
    const tx = clamp(jx + kx, -1, 1) * vm * 0.85, ty = clamp(jy + ky, -1, 1) * vm;
    const kk = 1 - Math.exp(-dt * 7);
    vel.x += (tx - vel.x) * kk; vel.y += (ty - vel.y) * kk;
    if (Math.abs(vel.x) < 0.003 && Math.abs(vel.y) < 0.003 && !tx && !ty) vel.set(0, 0);
    if (vel.x || vel.y) {
      const fx = -Math.sin(yaw), fz = -Math.cos(yaw), rx = Math.cos(yaw), rz = -Math.sin(yaw);
      const nuovo = pos.clone(); nuovo.x += (fx * vel.y + rx * vel.x) * dt; nuovo.z += (fz * vel.y + rz * vel.x) * dt;
      const q = sistema(nuovo, quotaPiano);
      if (q !== null) { pos.x = nuovo.x; pos.z = nuovo.z; quotaPiano = q; } else vel.multiplyScalar(0.5);
      pos.y = quotaPiano + OCCHI;
      sporco = true;
    }
  }
  const vv = cercaVicina();
  if (vv !== vicina) mostraEtichetta(vv);
  for (const [ped, A] of Object.entries(ANELLI)) {
    const obiettivo = (vicina && vicina.ped === ped) ? 0.75 : 0;
    if (Math.abs(A.k - obiettivo) > 0.01) { A.k += (obiettivo - A.k) * (1 - Math.exp(-dt * 6)); A.m.material.opacity = A.k; A.m.visible = A.k > 0.02; sporco = true; }
  }
  if (stato === 'osserva' && oss && oss.parete && Math.abs(oss.vaz) > 0.0005 && !dita.size) { giraVista(oss.vaz * dt); oss.vaz *= Math.pow(0.04, dt); sporco = true; }
  for (const P of Object.values(PERNI)) {
    if (Math.abs(P.vel) > 0.0005 && !(stato === 'osserva' && dita.size)) { P.ang += P.vel * dt; P.vel *= Math.pow(0.04, dt); P.giro.rotation.y = P.ang; sporco = true; }
  }
  if (Math.abs(off.x - off.tx) > 0.001 || Math.abs(off.y - off.ty) > 0.001) {
    const k = 1 - Math.exp(-dt * 8); off.x += (off.tx - off.x) * k; off.y += (off.ty - off.y) * k;
    if (Math.abs(off.x - off.tx) <= 0.001) off.x = off.tx; if (Math.abs(off.y - off.ty) <= 0.001) off.y = off.ty;
    applicaOffset(); sporco = true;
  }
  if (MUSEO.ogniFotogramma) MUSEO.ogniFotogramma(dt);
}
const PROVA = parametri.has('prova');
let ultimo = performance.now(), frameLenti = 0, frameTot = 0;
function disegna(dt) {
  if (stato === 'osserva' && oss) { const p = posOsserva(); camera.position.copy(p); const g = guardaVerso(oss.T, p); camera.rotation.set(g.pitch, g.yaw, 0, 'YXZ'); }
  else { camera.position.copy(pos).add(scossa); camera.rotation.set(clamp(pitch, -1.3, 1.3), yaw, 0, 'YXZ'); }
  camera.updateMatrixWorld();
  piazzaEtichetta();
  renderizza();
  if (stato === 'volo' || stato === 'corsa' || (stato === 'libero' && (vel.x || vel.y))) { frameTot++; if (dt > 0.045) frameLenti++; if (frameTot >= 40) { if (frameLenti > 22 && pr > 0.9) { pr = Math.max(0.9, pr - 0.25); dimensiona(); } frameTot = frameLenti = 0; } }
}
function ciclo(now) {
  requestAnimationFrame(ciclo);
  const dt = Math.min(0.05, (now - ultimo) / 1000); ultimo = now;
  if (stato === 'carica') return;
  aggiorna(dt);
  if (!sporco) return;
  sporco = false; disegna(dt);
}
async function avvia() {
  try {
    avanz(4, 'Caratteri…');
    await Promise.race([Promise.all(['700 40px "Barlow Condensed"', '600 40px "Barlow Condensed"', '400 20px "Barlow"', '500 20px "Barlow"', 'italic 20px "Source Serif 4"', '20px "Source Serif 4"'].map(f => document.fonts.load(f))), new Promise(r => setTimeout(r, 4000))]);
    avanz(8, 'Ascensore…'); await pausa();
    T.spazz = trameSpazzolato(); T.granito = trameGranito();
    avanz(12, MUSEO.testoEsterno); await pausa();
    MUSEO.esterno();
    const k0 = MUSEO.primoLivello || 0;
    avanz(16, MUSEO.livelli[k0].nome + '…');
    await costruisciLivello(k0, k => avanz(16 + k * 30));
    avanz(48, 'Ascensore di vetro e scritte…'); await pausa();
    costruisciCabina(); MUSEO.ascensoreFisso();
    scene.add(new THREE.HemisphereLight(0xfff6ea, 0x8a8478, 0.6));
    dimensiona();
    avanz(70, 'Luci e riflessi…'); await pausa();
    impostaPorte(0); impostaPiano(MUSEO.displaySotto, 0);
    if (MUSEO.riflessiEsterno) MUSEO.riflessiEsterno();
    aggiornaRiflessi(k0);
    envCab = cattura(aMondo(0, Y(0) + 1.3, 1.55), 128);
    for (const m of matCabina) { m.envMap = envCab; m.needsUpdate = true; }
    avanz(90, 'Ultimi ritocchi…'); await pausa();
    inCabina();
    camera.position.copy(pos); camera.rotation.set(pitch, yaw, 0, 'YXZ');
    renderer.compile(scene, camera); renderer.render(scene, camera);
    avanz(100, 'Pronto');
    stato = 'pannello'; sporco = true;
    $('carica').classList.add('via');
    window.museoPronto = true;
    // le vetture del primo livello (dalla più vicina), poi gli altri livelli (leggeri) e le loro vetture quando ci si avvicina
    chiediLivello(k0).then(async () => {
      coda.primoFatto = true;
      for (let k = 0; k < NL; k++) if (k !== k0) { await costruisciLivello(k); aggiornaRiflessi(k); }
      window.saleTuttePronte = true;
    });
  } catch (e) {
    console.error(e);
    $('errore').style.display = 'flex'; $('errore').textContent = 'Errore nel caricamento del museo: ' + e.message;
  }
}
if (!PROVA) requestAnimationFrame(ciclo);
avvia();

// per le prove (con ?prova il ciclo è fermo: si disegnano solo i fotogrammi richiesti)
window.museo = {
  get stato() { return stato; }, get posizione() { return [pos.x, pos.y, pos.z, yaw, pitch, quotaPiano]; }, get oss() { return oss && { d: dEff(), min: dMin(), max: dMax(), el: oss.el, lim: oss.lim, fit: oss.fit }; },
  get vicina() { return vicina && vicina.id; }, get guida() { return guida; },
  premi, vaiGuida, entraOsserva: id => entraOsserva(SCHEDE.find(s => s.id === id)), tornaAlMuseo, apriInfo, scene, esterno, renderer, PERNI, AUTO, DATI,
  passo(n = 1, dt = 1 / 30) { for (let k = 0; k < n; k++) aggiorna(dt); disegna(dt); sporco = false; },
  salta(t) { for (let k = 0; k < t / 0.05; k++) aggiorna(0.05); sporco = true; },
  apriSubito(k = 0) { cabina.position.y = Y(k); fermataCabina = k; impostaPorte(1); impostaPiano(MUSEO.livelli[k].display, 0); nascondiSugg(); pos.copy(USCITA); quotaPiano = Y(k); pos.y = Y(k) + OCCHI; yaw = VERSO_SALA; pitch = -0.06; dimensiona(); entraLibero(false); },
  sistema: (x, z, q) => { const v = new THREE.Vector3(x, 0, z); const r = sistema(v, q); return [v.x, v.z, r]; },
  metti(x, z, y, p, q) { if (q !== undefined) quotaPiano = q; pos.set(x, quotaPiano + OCCHI, z); yaw = y; pitch = p || 0; sporco = true; },
  alto(x, h, z, y, p) { pos.set(x, h, z); yaw = y; pitch = p || 0; sporco = true; },
  guarda(x, z, tx, ty, tz, q) { if (q !== undefined) quotaPiano = q; pos.set(x, quotaPiano + OCCHI, z); const g = guardaVerso(new THREE.Vector3(tx, ty, tz)); yaw = g.yaw; pitch = g.pitch; sporco = true; },
  guardaPannello: id => guardaPannello(POSTO[id]), chiamaAscensore, inCabina,
  ruota(ped, a) { const P = PERNI[ped]; P.ang = a; P.vel = 0; P.giro.rotation.y = a; sporco = true; },
  get arrivate() { return vettureArrivate; }, INFO, POSTO, LIVELLO_PRONTO, chiediLivello,
  joy(x, y) { joy.x = x; joy.y = y; },
  get nSchede() { return SCHEDE.length; },
  libero: (x, z, q) => liberoVolo(x, z, q, 0.15), get ostacoliArredo() { return OSTACOLI_ARREDO; },
  pano(id) { const p = (DATI.panorami || []).find(p => p.id === id); if (p) return apriPanorama(p); }, chiudiPano() { chiudiPanorama(); }, get panoVicino() { return PANO.vicino && PANO.vicino.id; }, foto: () => scattaFoto()
};
