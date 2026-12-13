//@@COLORI
const ACCENTO = 0xe1063a;    // rosso Red Bull: anelli sulle pedane
const PAPAYA = '#d8102f';    // (nome storico della variabile) colore delle scritte d'accento: rosso
const GIALLO = '#ffc72c', NOTTE = '#121a3a';

//@@ALLESTIMENTO
// ------------------------------------------------------------------ fuori: cielo e piazza chiara (niente alberi e niente aereo: scelta A approvata)
function cieloTex() {
  const W = 2048, H = 1024, c = cnv(W, H), g = c.getContext('2d');
  const gr = g.createLinearGradient(0, 0, 0, H / 2);
  gr.addColorStop(0, '#4f86cf'); gr.addColorStop(0.55, '#8fb7e6'); gr.addColorStop(0.95, '#dde8f2'); gr.addColorStop(1, '#e9eef2');
  g.fillStyle = gr; g.fillRect(0, 0, W, H / 2); g.fillStyle = '#b8b6ae'; g.fillRect(0, H / 2, W, H / 2);
  for (let i = 0; i < 220; i++) {
    const x = Math.random() * W, y = H * (0.06 + Math.pow(Math.random(), 0.8) * 0.36), r = 12 + Math.random() * 36;
    const gg = g.createRadialGradient(x, y, 0, x, y, r); gg.addColorStop(0, 'rgba(255,255,255,0.55)'); gg.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = gg; g.beginPath(); g.ellipse(x, y, r * 2.4, r * 0.6, 0, 0, Math.PI * 2); g.fill();
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
function piazzaTex() {
  const N = 512, c = cnv(N, N), g = c.getContext('2d'), im = g.createImageData(N, N), d = im.data;
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const n = vnoiseP(x / 32, y / 32, 61, 16) * 0.6 + vnoiseP(x / 8, y / 8, 62, 64) * 0.4, i = (y * N + x) * 4, giunto = (x % 128 < 2 || y % 128 < 2) ? -18 : 0;
    const v = 196 + n * 22 + giunto; d[i] = v; d[i + 1] = v - 2; d[i + 2] = v - 7; d[i + 3] = 255;
  }
  g.putImageData(im, 0, 0); return tex(c, true, 1, 1);
}
let mVetroCupola = null;
function costruisciEsterno() {
  const cielo = new THREE.Mesh(new THREE.SphereGeometry(900, 48, 24), new THREE.MeshBasicMaterial({ map: cieloTex(), side: THREE.BackSide, depthWrite: false, fog: false }));
  cielo.position.set(0, -2, DATI.OZ); cielo.renderOrder = -2; cielo.userData.noRay = true; esterno.add(cielo);
  const pt = piazzaTex(); pt.repeat.set(60, 60);
  const piazza = new THREE.Mesh(new THREE.CircleGeometry(420, 64), new THREE.MeshBasicMaterial({ map: pt, color: 0xd8d6cf }));
  piazza.rotation.x = -Math.PI / 2; piazza.position.set(0, -0.03, DATI.OZ); piazza.userData.noRay = true; esterno.add(piazza);
  cupolaDiVetro();
}
// la cupola: vetrata verticale fino a HW, poi un quarto di ellissoide fino a HD; montanti, costole e anelli d'acciaio chiaro
function puntoCupola(a, t) {
  if (t <= 0) return [DATI.A * Math.cos(a), 0, DATI.OZ + DATI.B * Math.sin(a)];
  const u = t * Math.PI / 2, f = Math.cos(u);
  return [DATI.A * f * Math.cos(a), DATI.HW + (DATI.HD - DATI.HW) * Math.sin(u), DATI.OZ + DATI.B * f * Math.sin(a)];
}
function cupolaDiVetro() {
  const NA = 112, NT = 16, pos = [], idx = [];
  // vetrata verticale (2 file) + cupola (NT file)
  const righe = [];
  for (let j = 0; j <= 2; j++) righe.push(a => { const [x, , z] = puntoCupola(a, 0); return [x, DATI.HW * j / 2, z]; });
  for (let j = 1; j <= NT; j++) righe.push(a => puntoCupola(a, j / NT));
  for (let j = 0; j < righe.length; j++) for (let i = 0; i <= NA; i++) pos.push(...righe[j](2 * Math.PI * i / NA));
  for (let j = 0; j < righe.length - 1; j++) for (let i = 0; i < NA; i++) { const a = j * (NA + 1) + i, b = a + NA + 1; idx.push(a, b, a + 1, a + 1, b, b + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
  mVetroCupola = new THREE.MeshStandardMaterial({ color: 0xcfe0ea, roughness: 0.04, metalness: 0, transparent: true, opacity: 0.07, depthWrite: false, side: THREE.DoubleSide, envMapIntensity: 0.5 });
  const v = new THREE.Mesh(g, mVetroCupola); v.renderOrder = 3; v.userData.noRay = true; sala.add(v);
  // acciaio: costole dalla base alla cima e anelli
  const mAcc = new THREE.MeshBasicMaterial({ color: 0xc4c8cd }), mAccS = new THREE.MeshBasicMaterial({ color: 0x9fa4aa });
  const box = new THREE.BoxGeometry(1, 1, 1), segs = [];
  // niente acciaio dentro il vano di vetro dell'ascensore (la cabina sta lì)
  const nelVano = p => Math.abs(p[0] - DX) < VANO_R + 0.4 && p[2] > 18 - VANO_R - 0.4 && p[1] < DATI.HW + 1.7;
  const seg = (p, q, sp) => { if (nelVano(p) && nelVano(q)) return; segs.push([p, q, sp]); };
  const NC = DATI.costole;
  for (let i = 0; i < NC; i++) {
    const a = 2 * Math.PI * i / NC;
    seg(puntoCupola(a, 0), [puntoCupola(a, 0)[0], DATI.HW, puntoCupola(a, 0)[2]], 0.14);
    let prev = [puntoCupola(a, 0)[0], DATI.HW, puntoCupola(a, 0)[2]];
    for (let j = 1; j <= 12; j++) { const q = puntoCupola(a, j / 12); seg(prev, q, 0.13); prev = q; }
    // montanti secondari della vetrata (tra una costola e l'altra)
  }
  for (const y of DATI.anelli) {
    const t = y <= DATI.HW ? 0 : Math.asin(Math.min(1, (y - DATI.HW) / (DATI.HD - DATI.HW))) / (Math.PI / 2), n = 96;
    for (let i = 0; i < n; i++) {
      const a0 = 2 * Math.PI * i / n, a1 = 2 * Math.PI * (i + 1) / n;
      const p = puntoCupola(a0, t), q = puntoCupola(a1, t); if (t === 0) { p[1] = y; q[1] = y; }
      seg(p, q, y <= DATI.HW ? 0.12 : 0.1);
    }
  }
  // traversi della vetrata a 2,5 m
  for (let i = 0; i < 96; i++) { const p = puntoCupola(2 * Math.PI * i / 96, 0), q = puntoCupola(2 * Math.PI * (i + 1) / 96, 0); p[1] = q[1] = 2.5; seg(p, q, 0.05); }
  const im = new THREE.InstancedMesh(box, mAcc, segs.length), m4 = new THREE.Matrix4(), qq = new THREE.Quaternion(), su = new THREE.Vector3(0, 1, 0), d = new THREE.Vector3();
  segs.forEach(([p, q, sp], i) => {
    d.set(q[0] - p[0], q[1] - p[1], q[2] - p[2]); const L = d.length(); d.normalize(); qq.setFromUnitVectors(su, d);
    m4.compose(new THREE.Vector3((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2), qq, new THREE.Vector3(sp, L + 0.02, sp)); im.setMatrixAt(i, m4);
  });
  im.userData.noRay = true; sala.add(im);
}
function riflessiEsterno() {
  const env = cattura(new THREE.Vector3(0, 6, DATI.OZ), mobile ? 128 : 256, esterno);
  if (mVetroCupola) { mVetroCupola.envMap = env; mVetroCupola.needsUpdate = true; }
}
const FATTO_ALLESTIMENTO = {};
function allestimento(k) {
  if (FATTO_ALLESTIMENTO[k]) return; FATTO_ALLESTIMENTO[k] = true;
  // le scritte degli anni sul fianco delle isole (verso chi arriva) e i numeri dei posti
  for (const [nome, p] of Object.entries(DATI.posti)) {
    if (p.salone !== k || p.tipo !== 'isola') continue;
    const anno = nome.slice(1), arco = 1.1;
    const mat = new THREE.MeshBasicMaterial({ map: testo(1024, 160, (g, W, H) => {
      g.fillStyle = '#f3f3f1'; g.fillRect(0, 0, W, H); g.fillStyle = '#1b1b1b'; g.textAlign = 'center'; g.font = '700 128px "Barlow Condensed"'; g.letterSpacing = '6px'; g.fillText(anno, W / 2, 124);
    }), toneMapped: true });
    const ge = new THREE.CylinderGeometry(p.r + 0.012, p.r + 0.012, p.h * 0.72, 32, 1, true, Math.PI / 2 - arco / 2 + Math.PI, arco);
    const m = new THREE.Mesh(ge, mat); m.position.set(p.x, p.h * 0.52, p.z); m.rotation.y = Math.PI; m.userData.noRay = true;
    // la faccia guarda verso +z (verso l'ascensore): il cilindro aperto parte da +x; ruotiamo in modo che il centro dell'arco sia a +z
    m.rotation.y = 0; sala.add(m);
  }
  if (k !== 's1') return;
  // il logo sul pavimento, tra l'ascensore e le isole (grafica semplice fatta da noi, non il marchio ufficiale)
  const logo = new THREE.Mesh(new THREE.PlaneGeometry(11, 4.2), new THREE.MeshBasicMaterial({ map: testo(2048, 782, (g, W, H) => {
    g.clearRect(0, 0, W, H); g.textAlign = 'center';
    g.fillStyle = GIALLO; g.beginPath(); g.arc(W / 2, H * 0.24, H * 0.15, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#d8102f'; g.font = '700 ' + Math.round(H * 0.2) + 'px "Barlow Condensed"'; g.letterSpacing = Math.round(H * 0.02) + 'px'; g.fillText('RED BULL RACING', W / 2, H * 0.62);
    g.fillStyle = '#ffffff'; g.font = '600 ' + Math.round(H * 0.1) + 'px "Barlow Condensed"'; g.fillText('F1 MUSEUM · 2005 – 2026', W / 2, H * 0.82);
    g.fillStyle = '#26314f'; g.fillText('F1 MUSEUM · 2005 – 2026', W / 2 + 3, H * 0.82 + 3);
    g.fillStyle = '#1d2747'; g.fillText('F1 MUSEUM · 2005 – 2026', W / 2, H * 0.82);
  }), transparent: true, depthWrite: false, toneMapped: true, polygonOffset: true, polygonOffsetFactor: -2 }));
  logo.rotation.x = -Math.PI / 2; logo.position.set(0, 0.006, 8.5); logo.userData.noRay = true; logo.renderOrder = 1; sala.add(logo);
  // il totem nero vicino all'ascensore (dalla tavola v2)
  const [tx, tz] = [6.5, 15.2];
  const tot = new THREE.Mesh(new THREE.BoxGeometry(2.2, 4.4, 0.5), new THREE.MeshBasicMaterial({ color: 0x15171c })); tot.position.set(tx, 2.2, tz); tot.rotation.y = -0.35; tot.userData.noRay = true; sala.add(tot);
  const fr = new THREE.Mesh(new THREE.PlaneGeometry(2.1, 4.3), new THREE.MeshBasicMaterial({ map: testo(520, 1064, (g, W, H) => {
    g.fillStyle = '#15171c'; g.fillRect(0, 0, W, H); g.textAlign = 'center';
    g.fillStyle = '#d8102f'; g.font = '700 86px "Barlow Condensed"'; g.fillText('RED BULL', W / 2, 240);
    g.fillStyle = '#ffffff'; g.font = '600 60px "Barlow Condensed"'; g.letterSpacing = '14px'; g.fillText('RACING', W / 2 + 7, 320); g.letterSpacing = '0px';
    g.fillStyle = GIALLO; g.fillRect(W / 2 - 60, 360, 120, 6);
    g.fillStyle = '#ffffff'; g.font = '500 54px "Barlow Condensed"'; g.fillText('F1 MUSEUM', W / 2, 480); g.font = '600 62px "Barlow Condensed"'; g.fillText('2005 – 2026', W / 2, 560);
    g.font = '500 30px "Barlow"'; g.fillStyle = '#b9bcc4';
    [TOTALI.vittorie + ' vittorie', TOTALI.cos + ' titoli costruttori', TOTALI.pil + ' titoli piloti'].forEach((t, i) => g.fillText(t, W / 2, 690 + i * 48));
    const gr = g.createLinearGradient(0, 0, W, 0); gr.addColorStop(0, 'rgba(216,16,47,0)'); gr.addColorStop(0.5, '#d8102f'); gr.addColorStop(1, 'rgba(216,16,47,0)');
    g.fillStyle = gr; g.fillRect(0, 920, W, 10);
  }), toneMapped: true }));
  fr.position.set(tx - Math.sin(0.35) * 0.26, 2.2, tz - Math.cos(0.35) * 0.26); fr.rotation.y = Math.PI - 0.35; fr.userData.noRay = true; sala.add(fr);
  OST.push([tx, tz, 1.3 + RAGGIO]);
}

// ------------------------------------------------------------------ ascensore di vetro: vano rotondo sul bordo sud della cupola, con la cabina dentro
const VANO_APERTURA = Math.asin(0.8 / VANO_R);   // porta larga 1,6 m
const OST_VANO = [];
function ascensoreDiVetro() {
  const Z = 18, Ht = DATI.HW + 1.6, g = new THREE.Group(); sala.add(g);
  const mTel = M({ color: 0x9a9ea3, map: T.spazz.map, roughness: 0.3, metalness: 0.5 }, 's1');
  const mVetro = new THREE.MeshPhysicalMaterial({ color: 0xdfeceb, roughness: 0.05, metalness: 0, transparent: true, opacity: 0.16, envMapIntensity: 1.2, depthWrite: false, side: THREE.DoubleSide });
  matSala.s1.push(mVetro);
  const pt = (a, r = VANO_R) => [DX + Math.cos(a) * r, Z - Math.sin(a) * r];
  const vetro = (a0, a1, y0, y1) => {
    const n = 24, pos = [], uv = [], idx = [];
    for (let i = 0; i <= n; i++) { const a = a0 + (a1 - a0) * i / n, [x, z] = pt(a); pos.push(x, y0, z, x, y1, z); uv.push(i / n, 0, i / n, 1); if (i < n) { const b = i * 2; idx.push(b, b + 2, b + 1, b + 1, b + 2, b + 3); } }
    const ge = new THREE.BufferGeometry(); ge.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); ge.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); ge.setIndex(idx); ge.computeVertexNormals();
    const o = new THREE.Mesh(ge, mVetro); o.renderOrder = 3; o.userData.noRay = true; g.add(o);
  };
  const aP = Math.PI / 2;
  vetro(0, aP - VANO_APERTURA, 0, Ht); vetro(aP + VANO_APERTURA, Math.PI, 0, Ht); vetro(aP - VANO_APERTURA, aP + VANO_APERTURA, 2.5, Ht);
  const tetto = new THREE.Mesh(new THREE.CircleGeometry(VANO_R, 32, 0, Math.PI), mVetro); tetto.rotation.x = -Math.PI / 2; tetto.position.set(DX, Ht, Z); tetto.userData.noRay = true; g.add(tetto);
  for (const y of [0.05, 2.5, Ht - 0.05]) { const t = new THREE.Mesh(new THREE.TorusGeometry(VANO_R, 0.045, 8, 48, Math.PI), mTel); t.rotation.x = -Math.PI / 2; t.position.set(DX, y, Z); t.userData.noRay = true; g.add(t); }
  for (const a of [0.02, 0.55, aP - VANO_APERTURA, aP + VANO_APERTURA, Math.PI - 0.55, Math.PI - 0.02]) { const [x, z] = pt(a); const c = new THREE.Mesh(new THREE.BoxGeometry(0.07, Ht, 0.07), mTel); c.position.set(x, Ht / 2, z); c.userData.noRay = true; g.add(c); }
  const pav = new THREE.Mesh(new THREE.CircleGeometry(VANO_R - 0.02, 48, 0, Math.PI), M({ color: 0x9a9da2, map: T.spazz.map, roughness: 0.35, metalness: 0.5 }, 's1'));
  pav.rotation.x = -Math.PI / 2; pav.position.set(DX, 0.008, Z); pav.userData.noRay = true; g.add(pav);
  for (let a = 0.05; a < Math.PI; a += 0.08) { const [x, z] = pt(a); OST_VANO.push([x, z, 0.06 + RAGGIO]); }   // anche la porta: nella cabina si entra solo con il bottone
}
function varchi() { }

// ------------------------------------------------------------------ pannelli e schermi in piedi lungo la vetrata (tavola v1: «2005 – 2013 · VETTEL · WEBBER», foto delle vittorie, colonne degli anni)
const COL_ZONA = { s1: '#1f6bff', s2: '#e3172f', s3: '#ffc21a' };
function cornice(sc, prof = 0.22) {
  // il retro scuro dello schermo e i due piedi
  const L = Math.hypot(sc.x1 - sc.x0, sc.z1 - sc.z0), cx = (sc.x0 + sc.x1) / 2, cz = (sc.z0 + sc.z1) / 2, h = sc.y1 - sc.y0, ry = Math.atan2(sc.n[0], sc.n[1]);
  const b = new THREE.Mesh(new THREE.BoxGeometry(L + 0.16, h + 0.16, prof), new THREE.MeshBasicMaterial({ color: 0x16181d }));
  b.position.set(cx - sc.n[0] * (prof / 2 + 0.005), sc.y0 + h / 2, cz - sc.n[1] * (prof / 2 + 0.005)); b.rotation.y = ry; b.userData.noRay = true; sala.add(b);
  const ux = (sc.x1 - sc.x0) / L, uz = (sc.z1 - sc.z0) / L;
  for (const s of [-1, 1]) {
    const pz = new THREE.Mesh(new THREE.BoxGeometry(0.12, sc.y0, 0.12), new THREE.MeshBasicMaterial({ color: 0x2a2d33 }));
    pz.position.set(cx + ux * s * L * 0.36 - sc.n[0] * 0.12, sc.y0 / 2, cz + uz * s * L * 0.36 - sc.n[1] * 0.12); pz.userData.noRay = true; sala.add(pz);
  }
  // linea di luce del colore della zona alla base dello schermo
  const led = new THREE.Mesh(new THREE.PlaneGeometry(L, 0.05), new THREE.MeshBasicMaterial({ color: new THREE.Color(COL_ZONA[sc.salone]).multiplyScalar(1.5) }));
  led.position.set(cx + sc.n[0] * 0.02, sc.y0 - 0.06, cz + sc.n[1] * 0.02); led.rotation.y = ry; led.userData.noRay = true; sala.add(led);
}
const CHIARO = 1.05;
function schermo(nome, c) {
  const sc = DATI.schermi[nome]; if (!sc || !c) return;
  cornice(sc);
  const L = lungh(sc), H = sc.y1 - sc.y0, yc = (sc.y0 + sc.y1) / 2, ZC = COL_ZONA[sc.salone];
  if (c.auto) {
    const v = POSTO[c.auto];
    suPannello(sc, L, H, L / 2, yc, MT(1000, Math.round(1000 * H / L), (g, W, Hh) => {
      const gr = g.createLinearGradient(0, 0, 0, Hh); gr.addColorStop(0, '#1a2550'); gr.addColorStop(1, '#0c1230');
      g.fillStyle = gr; g.fillRect(0, 0, W, Hh);
      g.fillStyle = ZC; g.fillRect(0, Hh - 30, W, 30);
      g.fillStyle = 'rgba(255,255,255,0.07)'; g.font = '700 ' + Math.round(W * 0.42) + 'px "Barlow Condensed"'; g.textAlign = 'center'; g.fillText(String(v.anno), W / 2, Hh * 0.62); g.textAlign = 'left';
      g.fillStyle = ZC; g.fillRect(60, 90, 12, 90);
      g.fillStyle = '#ffffff'; g.font = '700 ' + Math.round(W * 0.11) + 'px "Barlow Condensed"'; g.fillText(v.modello.toUpperCase(), 92, 170);
      g.font = '600 ' + Math.round(W * 0.07) + 'px "Barlow Condensed"'; g.fillStyle = '#c9cfe0'; g.fillText(String(v.anno), 92, 250);
      g.font = '500 ' + Math.round(W * 0.036) + 'px "Barlow"'; g.fillStyle = '#e3e6ef';
      let y = Hh * 0.72; for (const p of v.piloti.slice(0, 3)) { g.fillText(p, 92, y); y += W * 0.05; }
      g.font = '600 ' + Math.round(W * 0.045) + 'px "Barlow Condensed"'; g.fillStyle = v.campione ? GIALLO : '#ffffff'; a_capo(g, v.campione || v.breve, 92, Hh - 70, W - 150, W * 0.05);
    }, 1.0), 0.006);
  } else if (c.neutro) {
    suPannello(sc, L, H, L / 2, yc, MT(800, Math.round(800 * H / L), (g, W, Hh) => {
      const gr = g.createLinearGradient(0, 0, W, Hh); gr.addColorStop(0, '#121a3a'); gr.addColorStop(1, '#1d2a5c');
      g.fillStyle = gr; g.fillRect(0, 0, W, Hh);
      g.fillStyle = ZC; g.globalAlpha = 0.85; g.fillRect(0, Hh * 0.62, W, 14); g.globalAlpha = 1;
      g.textAlign = 'center'; g.fillStyle = '#ffffff'; g.font = '700 ' + Math.round(W * 0.12) + 'px "Barlow Condensed"'; g.fillText('RED BULL', W / 2, Hh * 0.5);
      g.font = '600 ' + Math.round(W * 0.06) + 'px "Barlow Condensed"'; g.letterSpacing = '10px'; g.fillText('RACING', W / 2 + 5, Hh * 0.56); g.letterSpacing = '0px';
      g.fillStyle = '#aeb6cc'; g.font = '500 ' + Math.round(W * 0.045) + 'px "Barlow Condensed"'; g.fillText(NOME_SALA[sc.salone].split(' · ')[1], W / 2, Hh * 0.72);
    }, 1.0), 0.006);
  } else if (c.anni && c.piloti) {
    suPannello(sc, L, H, L / 2, yc, MT(1100, Math.round(1100 * H / L), (g, W, Hh) => {
      g.fillStyle = '#f6f6f4'; g.fillRect(0, 0, W, Hh);
      g.fillStyle = ZC; g.fillRect(0, Hh - 26, W, 26);
      g.fillStyle = '#121a3a'; g.textAlign = 'center'; g.font = '700 ' + Math.round(W * 0.15) + 'px "Barlow Condensed"'; g.fillText(c.anni, W / 2, Hh * 0.22);
      let y = Hh * 0.38;
      for (const [nomeP, sotto] of c.piloti) {
        g.font = '700 ' + Math.round(W * 0.085) + 'px "Barlow Condensed"'; g.fillStyle = '#121a3a'; g.fillText(nomeP, W / 2, y);
        g.font = '500 ' + Math.round(W * 0.042) + 'px "Barlow"'; g.fillStyle = '#4a4d57'; g.fillText(sotto, W / 2, y + W * 0.06); y += W * 0.17;
      }
      g.font = 'italic ' + Math.round(W * 0.03) + 'px "Source Serif 4"'; g.fillStyle = '#6b6e76'; a_capo(g, c.nota, W * 0.08, Hh - 90, W * 0.84, W * 0.04);
    }, CHIARO), 0.006);
  } else if (c.righe && !c.grande) {
    suPannello(sc, L, H, L / 2, yc, MT(600, Math.round(600 * H / L), (g, W, Hh) => {
      g.fillStyle = '#f6f6f4'; g.fillRect(0, 0, W, Hh); g.fillStyle = COL_ZONA[sc.salone]; g.fillRect(0, 0, W, 16);
      const n = c.righe.length, passo = (Hh - 80) / n;
      c.righe.forEach(([anno, txt], i) => {
        const y = 70 + i * passo + passo * 0.55;
        g.fillStyle = '#121a3a'; g.font = '700 ' + Math.round(passo * 0.42) + 'px "Barlow Condensed"'; g.fillText(anno, 40, y);
        g.fillStyle = '#4a4d57'; g.font = '500 ' + Math.round(passo * 0.3) + 'px "Barlow"'; g.fillText(txt, 40 + passo * 1.15, y);
      });
    }, CHIARO), 0.006);
  } else if (c.foto) {
    // schermo con la foto vera a tutto campo e la didascalia in una striscia scura
    const ar = c.foto.ar, wF = Math.min(L, (H - 0.36) * ar), hF = wF / ar;
    suPannello(sc, L, H, L / 2, yc, new THREE.MeshBasicMaterial({ color: 0x0c0e13 }), 0.004);
    suPannello(sc, wF, hF, L / 2, sc.y1 - hF / 2 - 0.04, new THREE.MeshBasicMaterial({ map: fotoTex(c.foto.file), color: new THREE.Color(1.08, 1.08, 1.08) }), 0.008);
    suPannello(sc, L - 0.2, 0.3, L / 2, sc.y0 + 0.17, MT(1400, Math.round(1400 * 0.3 / (L - 0.2)), (g, W, Hh) => {
      g.fillStyle = '#dfe2e8'; g.font = '500 ' + Math.round(Hh * 0.55) + 'px "Barlow"'; g.textBaseline = 'middle'; g.fillText(c.foto.dida, 10, Hh / 2);
      g.fillStyle = COL_ZONA[sc.salone]; g.fillRect(W - 120, Hh * 0.42, 110, Hh * 0.16);
    }, 1.0), 0.01);
  } else if (c.grande) {
    suPannello(sc, L, H, L / 2, yc, MT(1400, Math.round(1400 * H / L), (g, W, Hh) => {
      g.fillStyle = '#121a3a'; g.fillRect(0, 0, W, Hh);
      g.fillStyle = COL_ZONA[sc.salone]; g.fillRect(0, 0, 20, Hh);
      g.fillStyle = '#ffffff'; g.font = '700 ' + Math.round(Hh * 0.3) + 'px "Barlow Condensed"'; g.fillText(c.grande, 70, Hh * 0.36);
      g.font = '500 ' + Math.round(Hh * 0.075) + 'px "Barlow"'; g.fillStyle = '#d8dbe3'; let y = Hh * 0.54;
      for (const r of c.righe) y = a_capo(g, r, 74, y, W - 130, Hh * 0.095) + Hh * 0.03;
    }, 1.0), 0.006);
  }
}
// ogni pannello della parete continua riceve un contenuto: dietro ogni vettura la sua scheda grande, poi titolo della zona, anni, foto, numeri; il resto è grafica della squadra
let ASSEGNATI = null;
function assegnaSchermi() {
  ASSEGNATI = {};
  const nomi = Object.keys(DATI.schermi), d2 = (a, x, z) => (a.x0 + a.x1) / 2 - x, dz2 = (a, x, z) => (a.z0 + a.z1) / 2 - z;
  for (const [posto, p] of Object.entries(DATI.posti)) {
    if (p.tipo !== 'parete') continue;
    let best = null, bd = 1e9;
    for (const n of nomi) { if (ASSEGNATI[n]) continue; const sc = DATI.schermi[n], d = Math.hypot(d2(sc, p.x, p.z), dz2(sc, p.x, p.z)); if (d < bd) { bd = d; best = n; } }
    ASSEGNATI[best] = { auto: posto };
  }
  for (const k of SALE) {
    const coda = (CODE[k] || []).slice();
    const liberi = nomi.filter(n => DATI.schermi[n].salone === k && !ASSEGNATI[n]).sort((a, b) => DATI.schermi[a].i - DATI.schermi[b].i);
    // il titolo va sul primo pannello libero della zona (da dove si arriva), gli altri in ordine
    for (const n of liberi) ASSEGNATI[n] = coda.length ? coda.shift() : { neutro: true };
  }
}
function scritte(k) {
  if (!ASSEGNATI) assegnaSchermi();
  for (const [nome, sc] of Object.entries(DATI.schermi)) if (sc.salone === k) schermo(nome, ASSEGNATI[nome]);
  if (k === 's1') anelloSopra();
}
// la trave scura sopra la parete di pannelli (chiude la parete in alto, come nella tavola)
function anelloSopra() {
  const n = 160, pos = [], idx = [], y0 = 6.05, y1 = 6.35, d = 0.85;
  for (let i = 0; i <= n; i++) {
    const a = 2 * Math.PI * i / n, x = DATI.A * Math.cos(a), z = DATI.OZ + DATI.B * Math.sin(a);
    const nx = -Math.cos(a) / DATI.A, nz = -Math.sin(a) / DATI.B, l = Math.hypot(nx, nz), px = x + nx / l * d, pz = z + nz / l * d;
    pos.push(px, y0, pz, px, y1, pz); if (i < n) { const b = i * 2; idx.push(b, b + 2, b + 1, b + 1, b + 2, b + 3); }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx);
  const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: 0x14171d, side: THREE.DoubleSide })); m.userData.noRay = true; sala.add(m);
}
//@@MUSEO
const TOTALI = { vittorie: 135, cos: 6, pil: 8 };
const MOD = {
  rb1: ['894994be744a4621b2d997a690ddc57d', 'Dave Love («Tyler_Dave»)', '', 'CC BY 4.0', '2005 Red Bull RB1'],
  rb2: ['7832bf9ea39d44c296d5c14bbf85759c', 'Dave Love («Tyler_Dave»)', 'stessa base della serie «cim_2008» di MattDoesBlender, CC BY-NC-SA 4.0', 'CC BY 4.0', '2006 Redbull RB2'],
  rb3: ['29d106867882476da70c3d9164f1bdb3', 'Dave Love («Tyler_Dave»)', 'quasi uguale a «cim_2008_redbull» di MattDoesBlender, CC BY-NC-SA 4.0: potrebbe essere la RB4 del 2008, molto simile', 'CC BY 4.0', '2008 Redbull RB3'],
  rb6: ['8101ba0f8e344d72afc63caf854e57ec', 'Dave Love («Tyler_Dave»)', '', 'CC BY 4.0', '2010 Redbull RB6'],
  rb7: ['8fea3279f3134f64904c1187ebb9dcf8', 'Dave Love («Tyler_Dave»)', '', 'CC BY 4.0', '2011 Redbull RB7'],
  rb8b: ['b74446dcd93a49879546d756e3093b3f', 'Dave Love («Tyler_Dave»)', '', 'CC BY 4.0', '2012 Red Bull RB8'],
  rb9: ['ff47341a98b648f9ac3915b00eb7a3a4', 'Dave Love («Tyler_Dave»)', 'presa dal pacchetto «[FREE!] 2013 F1 Pack»', 'CC BY 4.0', '[FREE!] 2013 F1 Pack'],
  rb10: ['dc2372e6510340c7a58efe91b8afcbfd', 'Dave Love («Tyler_Dave»)', '', 'CC BY 4.0', '2014 Redbull RB10'],
  rb12: ['d9b5ce8c5d234deeb9cb57f5029dad57', 'Dave Love («Tyler_Dave»)', '', 'CC BY 4.0', '2016 Redbull RB12'],
  rb14: ['65e1f548c47247cd932d2c751c413601', 'Dave Love («Tyler_Dave»)', '', 'CC BY 4.0', '2018 Redbull RB14'],
  rb15: ['0658bbd909f840afb8e32274b1e57662', 'Dave Love («Tyler_Dave»)', '', 'CC BY 4.0', '2019 Redbull RB15'],
  rb16b: ['81f071aa2dd04403b0b408c1b0d7b813', 'Dave Love («Tyler_Dave»)', '', 'CC BY 4.0', '2021 Redbull RB16B'],
  rb19: ['e4afe46f3aab4b23a418da06fc163821', 'Redgrund', '', 'CC BY 4.0', 'Oracle Red Bull F1 Car RB19 2023'],
  rb20: ['4315ff70ec694ef0b7ebfb84145ef48c', 'Dave Love («Tyler_Dave»)', 'DA VERIFICARE: la stessa mesh è pubblicata anche da Barbo_65 con licenza CC BY-NC-ND (nel controllo del 10/12/2026 la copia di Barbo_65 risulta successiva); il posto è pronto per essere sostituito', 'CC BY 4.0', '2024 Redbull RB20'],
  rb22: ['0a3d24a58e0549d591a5a48c22eec383', 'Dave Love («Tyler_Dave»)', 'stessa base di «f1 2026» di MattDoesBlender, CC BY-NC-SA 4.0', 'CC BY 4.0', '2026 Redbull RB22']
};
const COLLEZIONE = [
  // ---------------- ZONA BLU · 2005-2013 (a sinistra) e isole 2010-2013
  { posto: 'B1', glb: 'rb1', scheda: {
    modello: 'Red Bull RB1', anno: 2005, kicker: '2005 · la prima Red Bull', motore: 'Cosworth TJ2005, V10, 3 litri',
    piloti: ['David Coulthard', 'Christian Klien (15 GP)', 'Vitantonio Liuzzi (4 GP)'], breve: '34 punti · 7ª costruttori',
    risultati: ['Stagione 2005: nessun podio, 34 punti, 7ª tra i costruttori.', 'Al GP di Monaco corre con la livrea del film «Star Wars: Episodio III».'],
    nota: 'Doveva chiamarsi Jaguar R6: la Red Bull compra la squadra Jaguar alla fine del 2004 e la RB1 è l\'ultima vettura costruita dalla Jaguar (Wikipedia).' } },
  { posto: 'B2', glb: 'rb2', scheda: {
    modello: 'Red Bull RB2', anno: 2006, kicker: '2006 · il primo podio', motore: 'Ferrari 056, V8, 2,4 litri',
    piloti: ['David Coulthard', 'Christian Klien (15 GP)', 'Robert Doornbos (3 GP)'], breve: '1 podio · 16 punti · 7ª costruttori',
    risultati: ['A Monaco David Coulthard arriva 3°: è il primo podio della Red Bull.', 'Stagione 2006: 1 podio, 16 punti, 7ª tra i costruttori.'],
    nota: 'A Monaco la RB2 corre con la livrea del film «Superman Returns».' } },
  { posto: 'B3', glb: 'rb3', scheda: {
    modello: 'Red Bull RB3', anno: 2007, kicker: '2007 · la prima di Adrian Newey', motore: 'Renault RS27, V8, 2,4 litri',
    piloti: ['Mark Webber', 'David Coulthard'], breve: '1 podio · 24 punti · 5ª costruttori',
    risultati: ['Mark Webber arriva 3° al GP d\'Europa, al Nürburgring.', 'Stagione 2007: 1 podio, 24 punti, 5ª tra i costruttori.'],
    nota: 'È la prima Red Bull disegnata da Adrian Newey e la prima con il motore Renault (Wikipedia).' } },
  { posto: 'I2010', glb: 'rb6', scheda: {
    modello: 'Red Bull RB6', anno: 2010, kicker: '2010 · il primo titolo', motore: 'Renault RS27-2010, V8, 2,4 litri', campione: 'CAMPIONE 2010',
    piloti: ['Sebastian Vettel', 'Mark Webber'], breve: 'Campione piloti e costruttori · 9 vittorie · 15 pole',
    risultati: ['Vettel vince in Malesia, a Valencia, in Giappone, in Brasile e ad Abu Dhabi; Webber in Spagna, a Monaco, in Gran Bretagna e in Ungheria.', 'Stagione 2010: 9 vittorie, 15 pole, 20 podi, 498 punti.', 'Sebastian Vettel campione del mondo per la prima volta, Red Bull campione costruttori.'] } },
  { posto: 'I2011', glb: 'rb7', scheda: {
    modello: 'Red Bull RB7', anno: 2011, kicker: '2011 · 18 pole', motore: 'Renault RS27-2011, V8, 2,4 litri', campione: 'CAMPIONE 2011',
    piloti: ['Sebastian Vettel', 'Mark Webber'], breve: 'Campione piloti e costruttori · 12 vittorie · 18 pole',
    risultati: ['Vettel vince 11 gare, Webber l\'ultima, in Brasile.', 'Stagione 2011: 12 vittorie, 18 pole su 19 gare, 27 podi, 650 punti.', 'Vettel campione per la seconda volta, Red Bull campione costruttori.'] } },
  { posto: 'I2012', glb: 'rb8b', scheda: {
    modello: 'Red Bull RB8', anno: 2012, kicker: '2012 · il terzo titolo', motore: 'Renault RS27-2012, V8, 2,4 litri', campione: 'CAMPIONE 2012',
    piloti: ['Sebastian Vettel', 'Mark Webber'], breve: 'Campione piloti e costruttori · 7 vittorie · 8 pole',
    risultati: ['Vettel vince in Bahrein, a Singapore, in Giappone, in Corea e in India; Webber a Monaco e in Gran Bretagna.', 'Stagione 2012: 7 vittorie, 8 pole, 14 podi, 460 punti.', 'Vettel campione per la terza volta, Red Bull campione costruttori per la terza volta di fila.'] } },
  { posto: 'I2013', glb: 'rb9', scheda: {
    modello: 'Red Bull RB9', anno: 2013, kicker: '2013 · nove vittorie di fila', motore: 'Renault RS27-2013, V8, 2,4 litri', campione: 'CAMPIONE 2013',
    piloti: ['Sebastian Vettel', 'Mark Webber'], breve: 'Campione piloti e costruttori · 13 vittorie · 11 pole',
    risultati: ['Sebastian Vettel vince 13 gare, le ultime nove di fila: dal Belgio al Brasile.', 'Stagione 2013: 13 vittorie, 11 pole, 24 podi, 596 punti.', 'Vettel campione per la quarta volta, Red Bull campione costruttori per la quarta volta di fila.'],
    nota: 'Nove vittorie di fila nella stessa stagione: un record per quei tempi (Wikipedia).' } },
  // ---------------- ZONA ROSSA · 2014-2021 (in fondo)
  { posto: 'R1', glb: 'rb10', scheda: {
    modello: 'Red Bull RB10', anno: 2014, kicker: '2014 · arriva Ricciardo', motore: 'Renault Energy F1-2014, V6 turbo ibrido, 1,6 litri',
    piloti: ['Sebastian Vettel', 'Daniel Ricciardo'], breve: '3 vittorie · 12 podi · 2ª costruttori',
    risultati: ['Daniel Ricciardo vince le sue prime tre gare: Canada, Ungheria e Belgio.', 'Stagione 2014: 3 vittorie, nessuna pole, 12 podi, 405 punti, 2ª tra i costruttori.'],
    nota: 'La prima Red Bull con il motore turbo ibrido: è lunga 5,07 metri (Wikipedia).' } },
  { posto: 'R2', glb: 'rb12', scheda: {
    modello: 'Red Bull RB12', anno: 2016, kicker: '2016 · Verstappen vince al debutto', motore: 'Renault R.E.16 (chiamato TAG Heuer), V6 turbo ibrido, 1,6 litri',
    piloti: ['Daniel Ricciardo', 'Max Verstappen (17 GP)', 'Daniil Kvyat (4 GP)'], breve: '2 vittorie · 16 podi · 2ª costruttori',
    risultati: ['Al GP di Spagna, la sua prima gara con la Red Bull, Max Verstappen vince: è il più giovane vincitore di sempre (Wikipedia).', 'Ricciardo vince in Malesia.', 'Stagione 2016: 2 vittorie, 1 pole, 16 podi, 468 punti, 2ª tra i costruttori.'] } },
  { posto: 'R3', glb: 'rb14', scheda: {
    modello: 'Red Bull RB14', anno: 2018, kicker: '2018', motore: 'Renault R.E.18 (chiamato TAG Heuer), V6 turbo ibrido, 1,6 litri',
    piloti: ['Daniel Ricciardo', 'Max Verstappen'], breve: '4 vittorie · 2 pole · 3ª costruttori',
    risultati: ['Ricciardo vince in Cina e a Monaco; Verstappen in Austria e in Messico.', 'Stagione 2018: 4 vittorie, 2 pole, 13 podi, 419 punti, 3ª tra i costruttori.'] } },
  { posto: 'R4', glb: 'rb15', scheda: {
    modello: 'Red Bull RB15', anno: 2019, kicker: '2019 · arriva la Honda', motore: 'Honda RA619H, V6 turbo ibrido, 1,6 litri',
    piloti: ['Max Verstappen', 'Pierre Gasly (12 GP)', 'Alexander Albon (9 GP)'], breve: '3 vittorie · 2 pole · 3ª costruttori',
    risultati: ['Verstappen vince in Austria, in Germania e in Brasile.', 'In Austria è la prima vittoria della Honda dal 2006 (Wikipedia).', 'Stagione 2019: 3 vittorie, 2 pole, 9 podi, 417 punti, 3ª tra i costruttori.'] } },
  { posto: 'R5', glb: 'rb16b', scheda: {
    modello: 'Red Bull RB16B', anno: 2021, kicker: '2021 · Verstappen campione', motore: 'Honda RA621H, V6 turbo ibrido, 1,6 litri', campione: 'CAMPIONE 2021',
    piloti: ['Max Verstappen', 'Sergio Pérez'], breve: 'Campione piloti · 11 vittorie · 10 pole',
    risultati: ['Max Verstappen vince 10 gare e diventa campione del mondo all\'ultima gara, ad Abu Dhabi.', 'Pérez vince in Azerbaigian.', 'Stagione 2021: 11 vittorie, 10 pole, 23 podi, 585,5 punti, 2ª tra i costruttori (campione la Mercedes).'],
    nota: 'In Turchia corre bianca e rossa, con la scritta «Arigato», per salutare la Honda che lascia la Formula 1.' } },
  // ---------------- ZONA GIALLA · 2022-2026 (a destra) e isole 2022-2023
  { posto: 'I2022', pannello: 'rb18', scheda: {
    titolo: 'Red Bull RB18 · 2022', etichetta: 'Campione 2022', kicker: 'Posto per la RB18', leggio: ['Verstappen', 'campione 2022', '17 vittorie'],
    html: '<dl><dt>Piloti</dt><dd>Max Verstappen, Sergio Pérez</dd><dt>Motore</dt><dd>Red Bull RBPTH001, V6 turbo ibrido, 1,6 litri</dd><dt>Stagione</dt><dd>17 vittorie su 22 gare (15 di Verstappen, Pérez a Monaco e a Singapore), 8 pole, 28 podi, 759 punti</dd><dt>Titoli</dt><dd>Campione costruttori; Max Verstappen campione del mondo per la seconda volta</dd></dl><p class="nota">La prima Red Bull delle regole 2022, con l\'effetto suolo. Il modello 3D di questa vettura non c\'è ancora (una RB18 c\'è solo per il gioco GP4): il posto è pronto.</p><p class="fonte">Vittorie, pole e punti calcolati sugli arrivi di Jolpica-F1; vettura e titoli: Wikipedia inglese «Red Bull RB18».</p>',
    disegna(g) {
      g.fillStyle = INCH; g.font = '700 150px "Barlow Condensed"'; g.fillText('RB18', 66, 370);
      g.font = '600 74px "Barlow Condensed"'; g.fillText('Campione 2022', 70, 480);
      g.font = '500 50px "Barlow"'; g.fillText('Verstappen campione', 76, 600); g.fillText('17 vittorie su 22 gare', 76, 670);
      g.font = 'italic 46px "Source Serif 4"'; g.fillStyle = '#3a3833'; a_capo(g, '15 di Verstappen, 2 di Pérez.', 76, 810, 840, 60);
    } } },
  { posto: 'I2023', glb: 'rb19', scheda: {
    modello: 'Red Bull RB19', anno: 2023, kicker: '2023 · 21 vittorie su 22', motore: 'Honda RBPTH001, V6 turbo ibrido, 1,6 litri', campione: 'CAMPIONE 2023',
    piloti: ['Max Verstappen', 'Sergio Pérez'], breve: 'Campione piloti e costruttori · 21 vittorie su 22 gare',
    risultati: ['Verstappen vince 19 gare, Pérez 2 (Arabia Saudita e Azerbaigian): l\'unica persa è Singapore.', 'Stagione 2023: 21 vittorie, 14 pole, 30 podi, 860 punti.', 'Verstappen campione per la terza volta, Red Bull campione costruttori.'],
    nota: 'A Miami corre con una livrea disegnata da un tifoso, con lampi rosa, azzurri e viola: Verstappen 1°, Pérez 2°.' } },
  { posto: 'G1', glb: 'rb20', scheda: {
    modello: 'Red Bull RB20', anno: 2024, kicker: '2024 · Verstappen campione', motore: 'Honda RBPTH002, V6 turbo ibrido, 1,6 litri', campione: 'CAMPIONE 2024',
    piloti: ['Max Verstappen', 'Sergio Pérez'], breve: 'Campione piloti · 9 vittorie · 8 pole',
    risultati: ['Max Verstappen vince 9 gare, tra cui il GP di San Paolo partendo 17°, e diventa campione per la quarta volta.', 'Stagione 2024: 9 vittorie, 8 pole, 18 podi, 589 punti, 3ª tra i costruttori (campione la McLaren).'],
    nota: 'A Silverstone corre con la livrea «Stallion red» scelta tra i disegni dei tifosi.' } },
  { posto: 'G2', glb: 'rb22', scheda: {
    modello: 'Red Bull RB22', anno: 2026, kicker: '2026 · la Red Bull di oggi', motore: 'Red Bull Ford, V6 turbo ibrido, 1,6 litri',
    piloti: ['Max Verstappen', 'Isack Hadjar (20 GP)', 'Liam Lawson (3 GP)'], breve: '5 vittorie · 4 pole · 3ª costruttori',
    risultati: ['Verstappen vince 5 gare: Bahrein (corso a Sepang, in Malesia), Singapore, Messico, Las Vegas e Abu Dhabi.', 'Stagione 2026: 5 vittorie, 4 pole, 17 podi, 485 punti, 3ª tra i costruttori (con la penalità data a Norris dopo il GP di Abu Dhabi).'],
    nota: 'La prima Red Bull con il motore fatto in casa insieme alla Ford, e la prima delle regole 2026 (Volume 3 di «Tutto F1»).' } }
];
const FT = (file, ar, dida) => ({ foto: { file, ar, dida } });
const CODE = {
  s1: [{ anni: '2005 – 2013', piloti: [['VETTEL', '38 vittorie · campione 2010, 2011, 2012, 2013'], ['WEBBER', '9 vittorie (2009 – 2012)'], ['COULTHARD', 'il primo podio, Monaco 2006']], nota: 'Vittorie con la Red Bull calcolate sugli arrivi di Jolpica-F1.' },
    FT('foto_ax_2010.webp', 1.11, 'Vettel, RB6 · Abu Dhabi 2010, la gara del primo titolo'), FT('foto_ax_2010b.webp', 1.5, 'Vettel, RB6 · Montréal 2010'),
    { righe: [['2005', '7ª'], ['2006', '7ª · 1 podio'], ['2007', '5ª'], ['2008', '7ª'], ['2009', '2ª · 6 vittorie'], ['2010', 'CAMPIONE'], ['2011', 'CAMPIONE'], ['2012', 'CAMPIONE'], ['2013', 'CAMPIONE']] },
    FT('foto_ax_2011.webp', 1.5, 'Vettel, RB7 · Montréal 2011'), FT('foto_ax_2012.webp', 1.5, 'Vettel, RB8 · Suzuka 2012, in pole'),
    FT('foto_ax_2013.webp', 1.51, 'Vettel, RB9 · Suzuka 2013'), FT('foto_ax_2013b.webp', 1.33, 'Vettel, RB9 · Spa 2013'), FT('foto_ax_2011b.webp', 1.5, 'Vettel, RB7 · Suzuka 2011')],
  s2: [{ anni: '2014 – 2021', piloti: [['RICCIARDO', '7 vittorie (2014 – 2018)'], ['VERSTAPPEN', 'dal 2016 · campione 2021']], nota: 'Vittorie con la Red Bull calcolate sugli arrivi di Jolpica-F1.' },
    { grande: '2014', righe: ['Daniel Ricciardo vince le sue prime tre gare: Canada, Ungheria e Belgio.'] },
    { righe: [['2014', '2ª · 3 vittorie'], ['2015', '4ª'], ['2016', '2ª · 2 vittorie'], ['2017', '3ª · 3 vittorie'], ['2018', '3ª · 4 vittorie'], ['2019', '3ª · 3 vittorie'], ['2020', '2ª · 2 vittorie'], ['2021', '2ª · Verstappen campione']] },
    { grande: '2016', righe: ['Max Verstappen vince al GP di Spagna, la sua prima gara con la Red Bull: è il più giovane vincitore di sempre (Wikipedia).'] },
    { grande: '2018', righe: ['Ricciardo vince in Cina e a Monaco; Verstappen in Austria e in Messico.'] },
    { grande: '2019', righe: ['Arriva il motore Honda: in Austria Verstappen vince, ed è la prima vittoria della Honda dal 2006 (Wikipedia).'] },
    FT('foto_ax_2021.webp', 1.78, 'Verstappen, RB16B · Spielberg 2021'),
    { grande: '2021', righe: ['Max Verstappen campione del mondo per la prima volta, all\'ultima gara, ad Abu Dhabi.'] },
    FT('foto_ax_2021b.webp', 1.78, 'Verstappen, RB16B · Austin 2021'),
    { grande: '76', righe: ['vittorie di Max Verstappen con la Red Bull, dal 2016 al 2026.'] }],
  s3: [{ anni: '2022 – 2026', piloti: [['VERSTAPPEN', 'campione 2021, 2022, 2023, 2024'], ['PÉREZ', '5 vittorie con la Red Bull']], nota: 'Vittorie con la Red Bull calcolate sugli arrivi di Jolpica-F1.' },
    FT('foto_ax_2022b.webp', 1.5, 'Verstappen, RB18 · Suzuka 2022'),
    { righe: [['2022', 'CAMPIONE'], ['2023', 'CAMPIONE'], ['2024', '3ª · 9 vittorie'], ['2025', '3ª · 8 vittorie'], ['2026', '3ª · 5 vittorie']] },
    FT('foto_ax_2023.webp', 1.78, 'Verstappen, RB19 · Spielberg 2023'), FT('foto_ax_2024.webp', 1.5, 'Verstappen, RB20 · Shanghai 2024'),
    FT('foto_ax_2022.webp', 1.78, 'Verstappen, RB18 · Spielberg 2022'), FT('foto_ax_2024b.webp', 1.5, 'Verstappen, RB20 · Spa 2024'),
    { grande: '135', righe: ['vittorie della Red Bull dal 2005 al 2026: 6 titoli costruttori e 8 titoli piloti.'] }]
};
const PANNELLI_CONTENUTO = {};
const ORDINE = ['B1', 'B2', 'B3', 'I2010', 'I2011', 'I2012', 'I2013', 'R1', 'R2', 'R3', 'R4', 'R5', 'I2022', 'I2023', 'G1', 'G2'];
const POSTO = {};
const SCHEDE = [{ id: 'ingresso', tipo: 'sala', nome: 'Il museo', cam: [3.5, 2.6, ZUSCITA - 1.2], guarda: [0, 0.8, -10],
  kicker: 'Piano −2', titolo: 'Museo Red Bull Racing',
  html: '<ul><li>Una grande cupola di vetro: a sinistra la zona blu (2005 – 2013), in fondo la zona rossa (2014 – 2021), a destra la zona gialla (2022 – 2026).</li><li>Al centro le sei campioni del mondo costruttori, dal 2010 al 2013 e il 2022 e il 2023: cinque vetture e il pannello della RB18.</li><li>Usa le frecce qui sotto per passare da una tappa all\'altra, oppure tocca direttamente una vettura o un pannello.</li><li>Davanti a una vettura, trascina il dito per farla girare sulla pedana e usa due dita per avvicinarti.</li><li>Con «Esci dalla visita» torni a camminare liberamente.</li></ul>' }];
//@@CREDITI
const FOTO_CREDITI = /*@FOTO_CREDITI@*/;
$('btnCrediti').onclick = () => finestra('<h2>Crediti</h2><p><b>Modelli 3D delle vetture</b> (su Sketchfab, licenza <a href="https://creativecommons.org/licenses/by/4.0/deed.it" target="_blank" rel="noopener">CC BY 4.0</a> salvo dove scritto): ' + Object.values(MOD).map(([id, aut, nota, lic, nome]) => '<a href="https://sketchfab.com/3d-models/' + id + '" target="_blank" rel="noopener">' + nome + '</a> · ' + aut + (lic !== 'CC BY 4.0' ? ', ' + lic : '') + (nota ? ' (' + nota + ')' : '')).join('<br>') + '</p><p>Per il sito i modelli sono stati compressi e, dove serviva, riportati alla misura vera: RB7, RB9, RB15 e RB19 erano in una scala sbagliata; la RB10 e la RB15 sono alla lunghezza scritta su Wikipedia, le altre alla lunghezza delle Red Bull della stessa epoca.</p><p><b>Foto</b> (da Wikimedia Commons):<br>' + FOTO_CREDITI.map(([a, b]) => a + ' · ' + b).join('<br>') + '</p><p><b>Dati</b>: arrivi di Jolpica-F1 (CC BY-NC-SA 4.0) controllati con Wikipedia, con la penalità di Norris ad Abu Dhabi 2026; schede delle vetture: Wikipedia inglese; livree speciali: ricerca del progetto (formula1.com e altre fonti).</p><p><b>Cupola, luci e visita</b>: Tutto F1. Le scritte «Red Bull Racing» e «F1 Museum» sono grafiche semplici disegnate da noi, non il marchio ufficiale.</p>');
const PODCAST = '/redbull/podcast/redbull.m4a';
