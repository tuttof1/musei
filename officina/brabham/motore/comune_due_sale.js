
// =================================================================== PARTI COMUNI DEI MUSEI A DUE SALE (Brabham v1, Tyrrell v1)
// Due sale sullo stesso piano unite da un varco; ascensore di vetro nella parete ovest della sala 1.
const PI = Math.PI;
const SP_MURO = DATI.sale[1][0] - DATI.sale[0][1];
function salaDi(x, z) { return x < DATI.sale[0][1] + SP_MURO / 2 ? 0 : 1; }
// il volo da una sala all'altra passa dal centro del varco, all'altezza degli occhi
function passaggio(a, b) {
  const [vx0, vx1, vz0, vz1] = DATI.varco, zc = (vz0 + vz1) / 2, y = (a.y + b.y) / 2, s = a.x < b.x ? 1 : -1, xm = (vx0 + vx1) / 2;
  return [new THREE.Vector3(xm - s * 3.2, y, zc), new THREE.Vector3(xm + s * 3.2, y, zc)];
}
// aree calpestabili, pareti (segmenti) e ostacoli: le sale, il varco, il vano dell'ascensore, lesene o montanti
function areeESegmenti(extraLesene) {
  const D = DATI.dim[1], [s0, s1] = DATI.sale, [vx0, vx1, vz0, vz1] = DATI.varco, V = DATI.vano, H = DATI.gronda;
  const aree = [{ x0: s0[0], x1: s0[1], z0: 0, z1: D, y: 0 }, { x0: s1[0], x1: s1[1], z0: 0, z1: D, y: 0 }, { x0: vx0 - 0.01, x1: vx1 + 0.01, z0: vz0, z1: vz1, y: 0 }];
  const seg = [];
  for (const [x0, x1] of [s0, s1]) seg.push([x0, 0, x1, 0, 0, 0], [x0, D, x1, D, 0, 0]);
  seg.push([s0[0], 0, s0[0], D, 0, 0], [s1[1], 0, s1[1], D, 0, 0]);
  for (const x of [vx0, vx1]) seg.push([x, 0, x, vz0, 0, 0], [x, vz1, x, D, 0, 0]);
  seg.push([vx0, vz0, vx1, vz0, 0, 0], [vx0, vz1, vx1, vz1, 0, 0]);
  // vano di vetro dell'ascensore (chiuso anche davanti alla porta: si entra solo toccando «Ascensore»)
  seg.push([V.x0, V.z0, V.x1, V.z0, 0, 0], [V.x0, V.z1, V.x1, V.z1, 0, 0], [V.x1, V.z0, V.x1, V.z1, 0, 0]);
  for (const [x, z, w, d] of extraLesene) {
    const zf = z < D / 2 ? z + d / 2 : z - d / 2;
    seg.push([x - w / 2, zf, x + w / 2, zf, 0, 0]);
  }
  return { aree, seg };
}

// ------------------------------------------------------------------ trame generate (in metri: una trama copre 4 x 4 m)
// trasposta = per le pareti lungo z (le UV di Blender lì sono (altezza, z) invece di (x, altezza))
function trameMattoni(tipo, trasposta) {
  const N = 1024, c = cnv(N, N), g = c.getContext('2d');
  const righe = 52, BH = N / righe, BW = BH * 3.3;   // mattone 25 x 7,7 cm circa (4 m / 52 righe)
  const malta = tipo === 'rosso' ? '#b9aa94' : '#d9d6cf';
  g.fillStyle = malta; g.fillRect(0, 0, N, N);
  for (let r = 0; r < righe; r++) {
    const off = (r % 2) * BW / 2;
    for (let x = -BW; x < N + BW; x += BW) {
      const id = r * 97 + Math.round((x + off) / BW), h = hash(id, 3, 11), h2 = hash(id, 5, 13);
      let col;
      if (tipo === 'rosso') { const t = h * 60 - 30; col = `rgb(${clamp(150 + t + h2 * 20, 0, 255)},${clamp(70 + t * 0.6, 0, 255)},${clamp(52 + t * 0.4, 0, 255)})`; }
      else { const t = h * 14 - 7; col = `rgb(${236 + t},${234 + t},${228 + t})`; }
      g.fillStyle = col; g.fillRect(x + off + 1.6, r * BH + 1.6, BW - 3.2, BH - 3.2);
    }
  }
  // grana: piccole macchie
  const im = g.getImageData(0, 0, N, N), d = im.data;
  for (let i = 0; i < d.length; i += 4) { const n = (Math.random() - 0.5) * (tipo === 'rosso' ? 18 : 7); d[i] += n; d[i + 1] += n; d[i + 2] += n; }
  g.putImageData(im, 0, 0);
  const fin = trasposta ? trasponi(c) : c;
  const t = new THREE.CanvasTexture(fin); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1 / 4, 1 / 4); t.anisotropy = ANISO;
  return t;
}
function trasponi(c) { const o = cnv(c.height, c.width), g = o.getContext('2d'); g.setTransform(0, 1, 1, 0, 0, 0); g.drawImage(c, 0, 0); return o; }
// assi verticali di legno (pareti del deposito Tyrrell): tavole da 25 cm, toni diversi, fughe scure
function trameAssi(trasposta, scuro = 0) {
  const N = 1024, c = cnv(N, N), g = c.getContext('2d'), im = g.createImageData(N, N), d = im.data;
  const nA = 16, AW = N / nA;
  for (let x = 0; x < N; x++) {
    const a = Math.floor(x / AW), tono = (hash(a, 2, 31) - 0.5) * 34, fuga = (x % AW) < 2.2;
    for (let y = 0; y < N; y++) {
      const ven = vnoiseP(x / 3.0, y / 60, a + 5, 1000) * 22 + vnoiseP(x / 9, y / 14, a + 50, 1000) * 8;
      let r = 196 + tono + ven - scuro, gg = 150 + tono * 0.85 + ven * 0.8 - scuro * 0.8, b = 104 + tono * 0.6 + ven * 0.55 - scuro * 0.6;
      if (fuga) { r *= 0.42; gg *= 0.42; b *= 0.42; }
      const i = (y * N + x) * 4; d[i] = r; d[i + 1] = gg; d[i + 2] = b; d[i + 3] = 255;
    }
  }
  g.putImageData(im, 0, 0);
  const fin = trasposta ? trasponi(c) : c;
  const t = new THREE.CanvasTexture(fin); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1 / 4, 1 / 4); t.anisotropy = ANISO;
  return t;
}
// tavolato del pavimento (Tyrrell): tavole larghe 30 cm lungo x, lunghe 3,2 m, sfalsate
function trameTavolato() {
  const N = 1024, c = cnv(N, N), g = c.getContext('2d'), im = g.createImageData(N, N), d = im.data;
  const righe = 16, H = N / righe, L = N / 1.25;
  for (let y = 0; y < N; y++) {
    const r = Math.floor(y / H), off = hash(r, 4, 9) * L;
    for (let x = 0; x < N; x++) {
      const xx = (x + off) % N, id = r * 7 + Math.floor(xx / L), tono = (hash(id, 6, 3) - 0.5) * 40;
      const ven = vnoiseP(xx / 70, y / 2.0, id % 40 + 3, 1000) * 20 + vnoiseP(xx / 14, y / 1.3, id % 40 + 90, 1000) * 9;
      let rr = 188 + tono + ven, gg = 138 + tono * 0.85 + ven * 0.8, bb = 92 + tono * 0.6 + ven * 0.55;
      if ((y % H) < 2 || (xx % L) < 2.5) { rr *= 0.5; gg *= 0.5; bb *= 0.5; }
      const i = (y * N + x) * 4; d[i] = rr; d[i + 1] = gg; d[i + 2] = bb; d[i + 3] = 255;
    }
  }
  g.putImageData(im, 0, 0);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1 / 4.8, 1 / 4.8); t.anisotropy = ANISO;
  return t;
}
// calcestruzzo lucidato (Brabham): grigio chiaro mosso, giunti ogni 6 m
function trameCemento() {
  const N = 1024, c = cnv(N, N), g = c.getContext('2d'), im = g.createImageData(N, N), d = im.data;
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const n = vnoiseP(x / 90, y / 90, 41, 1024 / 90) * 0.55 + vnoiseP(x / 22, y / 22, 42, 1024 / 22) * 0.3 + vnoiseP(x / 6, y / 6, 43, 1024 / 6) * 0.15;
    let v = 214 + (n - 0.5) * 26 + (Math.random() - 0.5) * 5;
    if (Math.random() > 0.9985) v -= 40;
    if (x < 2 || y < 2) v -= 55;
    const i = (y * N + x) * 4; d[i] = v; d[i + 1] = v; d[i + 2] = v - 2; d[i + 3] = 255;
  }
  g.putImageData(im, 0, 0);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1 / 6, 1 / 6); t.anisotropy = ANISO;
  return t;
}
// vetro di finestra visto da dentro: cielo chiaro con alberi in basso (fuori dall'officina), con l'intelaiatura a riquadri
function trameFinestra(w, h, colonne, righe, telaio) {
  const W = 512, H = Math.round(512 * h / w), c = cnv(W, H), g = c.getContext('2d');
  const gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#dfeaf4'); gr.addColorStop(0.62, '#f2f5f4'); gr.addColorStop(1, '#e6ece4'); g.fillStyle = gr; g.fillRect(0, 0, W, H);
  // alberi lontani
  for (let i = 0; i < 40; i++) { const x = hash(i, 1, 77) * W, r = 18 + hash(i, 2, 77) * 40, y = H * (0.78 + hash(i, 3, 77) * 0.12); g.fillStyle = `rgba(${110 + hash(i, 4, 7) * 30},${140 + hash(i, 5, 7) * 30},${110 + hash(i, 6, 7) * 20},0.55)`; g.beginPath(); g.arc(x, y, r, 0, 2 * PI); g.fill(); }
  g.fillStyle = telaio; const sp = Math.max(4, W * 0.012);
  for (let i = 0; i <= colonne; i++) g.fillRect(i * (W - sp) / colonne, 0, sp, H);
  for (let j = 0; j <= righe; j++) g.fillRect(0, j * (H - sp) / righe, W, sp);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = ANISO; return t;
}

// ------------------------------------------------------------------ finestre e lucernari (dal vivo, sopra i buchi delle pareti e del tetto)
function finestreVive(colonneM, telaio, chiaro = 1.25) {
  const D = DATI.dim[1];
  for (let k = 0; k < 2; k++) {
    const F = DATI.finestre[k], [x0, x1] = DATI.sale[k];
    const metti = (u0, u1, v0, v1, cx, cz, ry) => {
      const w = u1 - u0, h = v1 - v0;
      const m = new THREE.MeshBasicMaterial({ map: trameFinestra(w, h, Math.max(1, Math.round(w / colonneM)), Math.max(1, Math.round(h / colonneM)), telaio), color: new THREE.Color(chiaro, chiaro, chiaro), toneMapped: true });
      const p = piano(w, h, m, cx, (v0 + v1) / 2, cz, ry); p.userData.noRay = true;
    };
    for (const [u0, u1, v0, v1] of F.n) metti(u0, u1, v0, v1, (u0 + u1) / 2, -0.06, 0);
    for (const [u0, u1, v0, v1] of F.s) metti(u0, u1, v0, v1, (u0 + u1) / 2, D + 0.06, PI);
    for (const [u0, u1, v0, v1] of F.o) metti(u0, u1, v0, v1, x0 - 0.06, (u0 + u1) / 2, PI / 2);
    for (const [u0, u1, v0, v1] of F.e) metti(u0, u1, v0, v1, x1 + 0.06, (u0 + u1) / 2, -PI / 2);
  }
}
function lucernariVivi(telaio, chiaro = 1.35) {
  const D = DATI.dim[1], H = DATI.gronda, HC = DATI.hr;
  const mT = new THREE.MeshBasicMaterial({ color: new THREE.Color(telaio) });
  for (let k = 0; k < 2; k++) for (const [x0, x1, t0, t1] of DATI.lucernari[k]) {
    for (const falda of [0, 1]) {
      const P = t => new THREE.Vector3(0, H + (HC - H) * t, falda === 0 ? D / 2 * t : D - D / 2 * t);
      const a = P(t0), b = P(t1), lung = a.distanceTo(b), w = x1 - x0;
      const m = new THREE.MeshBasicMaterial({ map: trameFinestra(w, lung, Math.round(w / 1.0), Math.max(1, Math.round(lung / 1.2)), telaio), color: new THREE.Color(chiaro, chiaro, chiaro * 1.03), side: THREE.DoubleSide });
      const p = new THREE.Mesh(new THREE.PlaneGeometry(w, lung), m);
      const c = a.clone().add(b).multiplyScalar(0.5); p.position.set((x0 + x1) / 2, c.y + 0.02, c.z);
      const ax = new THREE.Vector3(1, 0, 0), ay = b.clone().sub(a).normalize(), az = new THREE.Vector3().crossVectors(ax, ay);
      p.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(ax, ay, az));
      p.userData.noRay = true; sala.add(p);
    }
  }
}
// lampada industriale a sospensione: cavo, campana smaltata, lampadina accesa
function lampade(colCampana, yLamp) {
  const mC = new THREE.MeshStandardMaterial({ color: colCampana, roughness: 0.45, metalness: 0.3, side: THREE.DoubleSide });
  const mL = new THREE.MeshBasicMaterial({ color: new THREE.Color(0xfff0d0).multiplyScalar(2.4) });
  const mFilo = new THREE.MeshBasicMaterial({ color: 0x202020 });
  const camp = new THREE.CylinderGeometry(0.12, 0.62, 0.42, 28, 1, true), lamp = new THREE.SphereGeometry(0.15, 16, 10);
  const D = DATI.dim[1], H = DATI.gronda, HC = DATI.hr;
  for (let k = 0; k < 2; k++) for (const [x, z] of DATI.lampade[k]) {
    const yt = H + (HC - H) * (1 - Math.abs(z - D / 2) / (D / 2));
    const c = new THREE.Mesh(camp, mC); c.position.set(x, yLamp + 0.3, z); c.userData.noRay = true; sala.add(c);
    const l = new THREE.Mesh(lamp, mL); l.position.set(x, yLamp + 0.14, z); l.userData.noRay = true; sala.add(l);
    const f = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, yt - yLamp - 0.5, 5), mFilo); f.position.set(x, (yt + yLamp + 0.5) / 2, z); f.userData.noRay = true; sala.add(f);
  }
}
// vano di vetro dell'ascensore (davanti alla parete ovest della sala 1) e pozzo scuro sotto il pavimento
function vanoVetro(mAcc, scritta) {
  const V = DATI.vano, y1 = 3.4, cx = (V.x0 + V.x1) / 2, cz = (V.z0 + V.z1) / 2, w = V.x1 - V.x0, d = V.z1 - V.z0;
  const mV = new THREE.MeshPhysicalMaterial({ color: 0xdfeceb, roughness: 0.05, metalness: 0, transparent: true, opacity: 0.16, depthWrite: false, side: THREE.DoubleSide });
  for (const [ww, x, z, ry] of [[w, cx, V.z0, 0], [w, cx, V.z1, 0]]) { const p = piano(ww, y1, mV, x, y1 / 2, z, ry); p.renderOrder = 3; p.userData.noRay = true; }
  for (const [z0, z1] of [[V.z0, PORTA_Z0()], [PORTA_Z1(), V.z1]]) { const p = piano(z1 - z0, y1, mV, V.x1, y1 / 2, (z0 + z1) / 2, PI / 2); p.renderOrder = 3; p.userData.noRay = true; }
  { const p = piano(PORTA_Z1() - PORTA_Z0(), y1 - 2.55, mV, V.x1, (y1 + 2.55) / 2, cz, PI / 2); p.renderOrder = 3; p.userData.noRay = true; }
  for (const [x, z] of [[V.x1, V.z0], [V.x1, V.z1], [V.x0, V.z0], [V.x0, V.z1], [V.x1, PORTA_Z0()], [V.x1, PORTA_Z1()]]) scatola(0.07, y1, 0.07, mAcc, x, y1 / 2, z).userData.noRay = true;
  for (const y of [0.04, 2.55, y1]) { scatola(w, 0.06, 0.06, mAcc, cx, y, V.z0).userData.noRay = true; scatola(w, 0.06, 0.06, mAcc, cx, y, V.z1).userData.noRay = true; scatola(0.06, 0.06, d, mAcc, V.x1, y, cz).userData.noRay = true; }
  const tetto = scatola(w + 0.1, 0.12, d + 0.1, mAcc, cx, y1 + 0.06, cz); tetto.userData.noRay = true;
  // pozzo sotto il pavimento (scuro), così salendo non si vede il «vuoto»
  const pozzo = new THREE.Mesh(new THREE.BoxGeometry(w, 9.5, d), new THREE.MeshBasicMaterial({ color: 0x1c1c1c, side: THREE.BackSide })); pozzo.position.set(cx, -4.76, cz); pozzo.userData.noRay = true; sala.add(pozzo);
  // display e scritta sopra la porta
  const pg = new THREE.Group(); pg.position.set(V.x1 + 0.04, 0, cz); pg.rotation.y = PI / 2; sala.add(pg);
  const dsp = piano(0.36, 0.18, creaDisplay(), 0, 2.78, 0.012, 0, 0, pg); dsp.userData.noRay = true;
  if (scritta) { const s = piano(w + 0.02, 0.78, MT(800, Math.round(800 * 0.78 / (w + 0.02)), scritta, 0.95), V.x1 + 0.05, 3.0, cz, PI / 2); s.userData.noRay = true; }
}
const PORTA_Z0 = () => DATI.porta.z - 0.68, PORTA_Z1 = () => DATI.porta.z + 0.68;

// ------------------------------------------------------------------ arredi d'officina (dal vivo): scatole semplici con trame dipinte
const ARREDI = [];   // cerchi d'ingombro per le collisioni
function ostacoloRett(x, z, w, d) { const r = Math.max(w, d) / 2; if (Math.max(w, d) / Math.min(w, d) < 1.8) ARREDI.push([x, z, r + 0.05, 0, 0]); else { const n = Math.ceil(Math.max(w, d) / Math.min(w, d)); for (let i = 0; i < n; i++) { const t = (i + 0.5) / n - 0.5; ARREDI.push([x + (w > d ? t * w : 0), z + (w > d ? 0 : t * d), Math.min(w, d) / 2 + 0.08, 0, 0]); } } }
function gruppoA(x, z, ry) { const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; sala.add(g); return g; }
const MAT = {};
function matA(nome, p) { if (!MAT[nome]) MAT[nome] = new THREE.MeshStandardMaterial(Object.assign({ roughness: 0.7, metalness: 0 }, p)); return MAT[nome]; }
function trameAttrezzi() {   // pannello forato con attrezzi appesi (sagome scure)
  return testo(512, 256, (g, W, H) => {
    g.fillStyle = '#c9b48d'; g.fillRect(0, 0, W, H);
    g.fillStyle = 'rgba(60,45,25,0.45)'; for (let y = 10; y < H; y += 16) for (let x = 10; x < W; x += 16) { g.beginPath(); g.arc(x, y, 2, 0, 2 * PI); g.fill(); }
    for (let i = 0; i < 26; i++) {
      const x = 20 + (i % 13) * 37, y = 30 + Math.floor(i / 13) * 110, t = i % 5;
      g.fillStyle = ['#3a3a3c', '#7a2a1c', '#4a4f55', '#2d3e5c', '#5a5a5a'][t];
      if (t === 0) { g.fillRect(x, y, 7, 70); g.fillRect(x - 8, y, 23, 12); }
      else if (t === 1) { g.fillRect(x, y + 30, 8, 50); g.fillRect(x - 5, y, 18, 32); }
      else if (t === 2) { g.beginPath(); g.arc(x + 4, y + 12, 11, 0, 2 * PI); g.fill(); g.fillRect(x, y + 20, 8, 55); }
      else if (t === 3) { g.fillRect(x - 6, y, 20, 18); g.fillRect(x + 1, y + 18, 6, 55); }
      else { g.fillRect(x, y, 5, 80); }
    }
  });
}
function banco(x, z, ry, lung = 2.6) {   // banco da lavoro di legno con morsa e pannello degli attrezzi dietro
  const g = gruppoA(x, z, ry), mL = matA('legnoBanco', { color: 0x8a6440, roughness: 0.8 }), mF = matA('ferroScuro', { color: 0x3b3d40, roughness: 0.5, metalness: 0.4 });
  scatola(lung, 0.08, 0.8, mL, 0, 0.9, 0, g);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) scatola(0.08, 0.9, 0.08, mL, sx * (lung / 2 - 0.1), 0.45, sz * 0.32, g);
  scatola(lung - 0.2, 0.04, 0.7, mL, 0, 0.25, 0, g);
  scatola(0.25, 0.18, 0.2, mF, lung / 2 - 0.35, 1.03, 0.25, g);
  const p = new THREE.Mesh(new THREE.PlaneGeometry(lung, 1.1), new THREE.MeshStandardMaterial({ map: trameAttrezzi(), roughness: 0.85 })); p.position.set(0, 1.65, -0.38); g.add(p);
  g.traverse(o => { o.userData.noRay = true; });
  ostacoloRett(x, z, Math.abs(Math.cos(ry)) * lung + Math.abs(Math.sin(ry)) * 0.8, Math.abs(Math.sin(ry)) * lung + Math.abs(Math.cos(ry)) * 0.8);
}
function cassettiera(x, z, ry, colore = 0xb0221b) {   // carrello portautensili rosso
  const g = gruppoA(x, z, ry), m = matA('cass' + colore, { color: colore, roughness: 0.35, metalness: 0.3 }), mM = matA('maniglia', { color: 0xc8ccd0, roughness: 0.3, metalness: 0.5 });
  scatola(0.9, 1.2, 0.55, m, 0, 0.66, 0, g);
  for (let i = 0; i < 6; i++) { scatola(0.84, 0.012, 0.01, matA('fuga', { color: 0x4a0c08 }), 0, 0.2 + i * 0.18, 0.28, g); scatola(0.4, 0.025, 0.03, mM, 0, 0.28 + i * 0.18, 0.29, g); }
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) { const r = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.04, 12), matA('ruota', { color: 0x111111 })); r.rotation.z = PI / 2; r.position.set(sx * 0.36, 0.05, sz * 0.2); g.add(r); }
  g.traverse(o => { o.userData.noRay = true; });
  ARREDI.push([x, z, 0.6, 0, 0]);
}
function scaffale(x, z, ry, lung = 2.0, alto = 2.4, colore = 0x6b4b2e) {   // scaffale con scatole e barattoli
  const g = gruppoA(x, z, ry), m = matA('scaff' + colore, { color: colore, roughness: 0.8 });
  for (const sx of [-1, 1]) scatola(0.05, alto, 0.5, m, sx * lung / 2, alto / 2, 0, g);
  for (let i = 0; i < 4; i++) {
    const y = 0.15 + i * (alto - 0.2) / 3.4; scatola(lung, 0.03, 0.5, m, 0, y, 0, g);
    for (let j = 0; j < 6; j++) { if (hash(i, j, 5) < 0.25) continue; const w = 0.18 + hash(i, j, 6) * 0.25, h = 0.15 + hash(i, j, 7) * 0.3; scatola(w, h, 0.3, matA('scat' + (i * 6 + j) % 5, { color: [0x8d7a5b, 0x4e5d6c, 0x9a3b2e, 0x6c6c66, 0xb8a77c][(i * 6 + j) % 5], roughness: 0.8 }), -lung / 2 + 0.2 + j * lung / 6.3, y + h / 2 + 0.015, 0, g); }
  }
  g.traverse(o => { o.userData.noRay = true; });
  ostacoloRett(x, z, Math.abs(Math.cos(ry)) * lung + Math.abs(Math.sin(ry)) * 0.5, Math.abs(Math.sin(ry)) * lung + Math.abs(Math.cos(ry)) * 0.5);
}
function gomme(x, z, n = 4) {   // pila di gomme da corsa (lisce)
  const m = matA('gomma', { color: 0x161616, roughness: 0.85 }), mC = matA('cerchio', { color: 0x9a9da1, roughness: 0.4, metalness: 0.5 });
  for (let i = 0; i < n; i++) {
    const t = new THREE.Mesh(new THREE.TorusGeometry(0.3, 0.16, 12, 28), m); t.rotation.x = PI / 2; t.scale.set(1, 1, 1.25); t.position.set(x, 0.2 + i * 0.4, z); t.userData.noRay = true; sala.add(t);
    const c = new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.26, 0.3, 20), mC); c.position.set(x, 0.2 + i * 0.4, z); c.userData.noRay = true; sala.add(c);
  }
  ARREDI.push([x, z, 0.55, 0, 0]);
}
function trapano(x, z, ry) {   // trapano a colonna verde d'officina
  const g = gruppoA(x, z, ry), m = matA('verdeMacchina', { color: 0x4f6b55, roughness: 0.45, metalness: 0.25 }), mF = matA('ferroScuro', { color: 0x3b3d40, roughness: 0.5, metalness: 0.4 });
  scatola(0.6, 0.12, 0.5, m, 0, 0.06, 0, g);
  const col = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 1.8, 14), mF); col.position.set(0, 0.95, -0.12); g.add(col);
  scatola(0.4, 0.06, 0.4, m, 0, 0.9, 0.05, g); scatola(0.32, 0.4, 0.55, m, 0, 1.75, 0.05, g); scatola(0.22, 0.25, 0.3, m, 0, 2.05, -0.2, g);
  const mand = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.25, 10), mF); mand.position.set(0, 1.45, 0.2); g.add(mand);
  g.traverse(o => { o.userData.noRay = true; });
  ARREDI.push([x, z, 0.5, 0, 0]);
}
function fusto(x, z, colore = 0x2f4f7a) {
  const f = new THREE.Mesh(new THREE.CylinderGeometry(0.29, 0.29, 0.88, 22), matA('fusto' + colore, { color: colore, roughness: 0.45, metalness: 0.3 })); f.position.set(x, 0.44, z); f.userData.noRay = true; sala.add(f);
  for (const y of [0.3, 0.6]) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.295, 0.015, 6, 22), matA('fusto' + colore)); r.rotation.x = PI / 2; r.position.set(x, y, z); sala.add(r); }
  ARREDI.push([x, z, 0.35, 0, 0]);
}
// pannello di testo appeso alla parete (sopra una parete P = { k, o, n } del motore: u lungo la parete, y da terra)
function cartello(P, w, h, u, y, disegna, chiaro = 0.96, eps = 0.03) { return suParete(P, w, h, u, y, MT(1600, Math.round(1600 * h / w), disegna, chiaro), eps); }
// foto vera in bianco e nero con cornice e didascalia (dati e crediti nella finestra «Crediti»)
function fotoParete(P, file, ar, dida, u0, u1, yc, boxH) { fotoSuParete(P, [F(file, ar, dida)], u0, u1, yc, boxH, sala, 0.95); }
const F = (file, ar, dida) => ({ file, ar, dida });
// targa sul fronte delle pedane a parete (come nella tavola Tyrrell: «Tyrrell 001 · 1970»)
function targhe(testoDi, fondo, inchiostro) {
  for (const [nome, p] of Object.entries(DATI.posti)) {
    if (p.forma !== 'rett') continue;
    const t = testoDi(nome); if (!t) continue;
    const m = MT(1024, 96, (g, W, H) => { g.fillStyle = inchiostro; g.font = '600 ' + Math.round(H * 0.6) + 'px "Barlow Condensed"'; g.letterSpacing = '6px'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(t.toUpperCase(), W / 2, H * 0.55); g.letterSpacing = '0px'; }, 0.95);
    const pl = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 0.4), m);
    pl.position.set(p.x + p.verso[0] * (p.d / 2 + 0.006), p.h * 0.5, p.z + p.verso[1] * (p.d / 2 + 0.006)); pl.rotation.y = Math.atan2(p.verso[0], p.verso[1]); pl.userData.noRay = true; sala.add(pl);
  }
}
// pannelli dei posti senza vettura: impaginazione comune (titolo grande, sottotitolo, tre righe, frase in corsivo)
function pannelloStd(nome, sotto, righe, frase, inchiostro = '#1b1b1b') {
  return g => {
    g.fillStyle = inchiostro; g.font = '700 ' + (nome.length > 9 ? 118 : 150) + 'px "Barlow Condensed"'; g.fillText(nome, 66, 370);
    g.font = '600 70px "Barlow Condensed"'; a_capo(g, sotto, 70, 470, 860, 72);
    g.font = '500 48px "Barlow"'; righe.forEach((r, i) => g.fillText(r, 76, 640 + i * 66));
    if (frase) { g.font = 'italic 44px "Source Serif 4"'; g.fillStyle = '#3a3833'; a_capo(g, frase, 76, 870, 840, 58); }
  };
}
