import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

// Sala giochi «Tutto F1» (giochi-v1). Stesso motore dei musei: luce cotta in Blender (giorno e sera), file cifrati con la chiave
// dell'archivio, giro libero con joystick, tasto HD (effetti), vista HD (panorami calcolati in Blender) e foto.
// Le macchine si toccano: si va davanti (o ci si siede, nei simulatori) e il tasto «Gioca» apre il gioco del sito.
const DATI = __DATI__;
const $ = id => document.getElementById(id);
const pausa = () => new Promise(r => setTimeout(r, 0));
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const lerp = (a, b, k) => a + (b - a) * k;
const morbido = k => k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
const angDiff = (a, b) => { let d = b - a; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return d; };
const E = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
let quota = 0;
const avanz = (p, t) => { quota = Math.max(quota, p); $('barraCarica').style.width = quota + '%'; if (t) $('caricaTesto').textContent = t; };
const S = DATI.sala, XH = S.XH, ZH = S.ZH;

// ------------------------------------------------------------------ renderer
const canvas = $('scena');
const mobile = matchMedia('(pointer:coarse)').matches;
const parametri = new URLSearchParams(location.search);
let renderer;
try { renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: false }); }
catch (e) { $('errore').style.display = 'flex'; $('errore').textContent = 'Questo telefono non riesce a mostrare la sala in 3D (WebGL non disponibile).'; throw e; }
let pr = Math.min(devicePixelRatio || 1, mobile ? 1.35 : 2);
if (parametri.get('pr')) pr = parseFloat(parametri.get('pr'));
renderer.setPixelRatio(pr); renderer.setSize(innerWidth, innerHeight, false);
renderer.toneMapping = THREE.NeutralToneMapping;
renderer.toneMappingExposure = parseFloat(parametri.get('esp') || '1.0');
renderer.outputColorSpace = THREE.SRGBColorSpace;
const ANISO = Math.min(8, renderer.capabilities.getMaxAnisotropy());
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(62, innerWidth / innerHeight, 0.03, 400);
camera.rotation.order = 'YXZ';
let sporco = true;

// ------------------------------------------------------------------ file cifrati (stessa chiave dell'archivio Tutto F1: password e sale di StatiCrypt)
// Formato: «TF1C» + 12 byte di iv + AES-GCM. La chiave è la password «macinata» da StatiCrypt (64 cifre esadecimali),
// la stessa che l'archivio tiene nel telefono (localStorage «staticrypt_passphrase») e che il QR del libro porta nel link.
let CHIAVE = null;
const SALE_ARCHIVIO = DATI.sale;
async function decifra(buf) {
  const u = new Uint8Array(buf);
  if (!(u[0] === 84 && u[1] === 70 && u[2] === 49 && u[3] === 67)) return buf;
  if (!CHIAVE) throw new Error('chiave mancante');
  return crypto.subtle.decrypt({ name: 'AES-GCM', iv: u.subarray(4, 16) }, CHIAVE, u.subarray(16));
}
async function scarica(url, prog, mb) {
  const r = await fetch(url); if (!r.ok) throw new Error('HTTP ' + r.status + ' ' + url);
  const tot = (+r.headers.get('content-length')) || (mb ? mb * 1048576 : 0);
  if (!r.body || !r.body.getReader) { const b = await r.arrayBuffer(); if (prog) prog(1); return b; }
  const rd = r.body.getReader(), parti = []; let n = 0;
  for (;;) { const { done, value } = await rd.read(); if (done) break; parti.push(value); n += value.length; if (prog && tot) prog(Math.min(0.99, n / tot)); }
  const out = new Uint8Array(n); let o = 0; for (const p of parti) { out.set(p, o); o += p.length; }
  return out.buffer;
}
const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder);
function caricaGLB(url, prog, mb) { return scarica(url, prog, mb).then(decifra).then(buf => new Promise((ok, ko) => loader.parse(buf, './', ok, ko))); }
async function caricaImg(url, capovolta) {
  const buf = await scarica(url).then(decifra);
  return createImageBitmap(new Blob([buf], { type: 'image/webp' }), { imageOrientation: capovolta ? 'flipY' : 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
}
function trama(bmp, srgb = true) { const t = new THREE.Texture(bmp); t.flipY = false; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = ANISO; t.needsUpdate = true; return t; }
const esa = b => Array.from(new Uint8Array(b), x => x.toString(16).padStart(2, '0')).join('');
async function pbkdf2(pw, it, h) { const k = await crypto.subtle.importKey('raw', new TextEncoder().encode(pw), 'PBKDF2', false, ['deriveBits']); return esa(await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: h, iterations: it, salt: new TextEncoder().encode(SALE_ARCHIVIO) }, k, 256)); }
async function macina(pw) { let x = await pbkdf2(pw, 1000, 'SHA-1'); x = await pbkdf2(x, 14000, 'SHA-256'); return pbkdf2(x, 585000, 'SHA-256'); }
async function provaChiave(hex) {
  try {
    CHIAVE = await crypto.subtle.importKey('raw', new Uint8Array(hex.match(/../g).map(h => parseInt(h, 16))), 'AES-GCM', false, ['decrypt']);
    const t = new TextDecoder().decode(await decifra(await scarica('./chiave.bin')));
    if (t === 'Tutto F1 · musei') return true;
  } catch (e) { }
  CHIAVE = null; return false;
}
function ricorda(hex) { try { localStorage.setItem('staticrypt_passphrase', hex); } catch (e) { } }
async function chiediChiave() {
  const m = location.hash.match(/staticrypt_pwd=([0-9a-f]{64})/);
  let salvata = null; try { salvata = localStorage.getItem('staticrypt_passphrase'); } catch (e) { }
  for (const hex of [m && m[1], salvata]) if (hex && /^[0-9a-f]{64}$/.test(hex) && await provaChiave(hex)) { ricorda(hex); if (m) history.replaceState(null, '', location.pathname + location.search); return; }
  $('chiave').hidden = false; $('caricaTesto').textContent = 'Serve la password dell\'archivio';
  await new Promise(fine => {
    const vai = async () => {
      const pw = $('chiaveIn').value; if (!pw) return;
      $('chiaveOk').disabled = true; $('chiaveErr').textContent = 'Controllo…';
      const hex = await macina(pw);
      if (await provaChiave(hex)) { ricorda(hex); $('chiave').hidden = true; fine(); }
      else { $('chiaveErr').textContent = 'Password sbagliata: riprova.'; $('chiaveOk').disabled = false; }
    };
    $('chiaveOk').onclick = vai; $('chiaveIn').onkeydown = e => { if (e.key === 'Enter') vai(); };
  });
}

// ------------------------------------------------------------------ giorno o sera: l'ora vera di Roma (o ?luce=giorno|sera)
function oraRoma() { try { return +new Intl.DateTimeFormat('it-IT', { hour: 'numeric', hour12: false, timeZone: 'Europe/Rome' }).format(new Date()) % 24; } catch (e) { return new Date().getHours(); } }
let SCEN = parametri.get('luce') || ((oraRoma() >= 8 && oraRoma() < 17) ? 'giorno' : 'sera');

// ------------------------------------------------------------------ disegni (fatti nel codice: nessun marchio vero)
function cnv(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }
// i disegni vanno su UV del glb (origine in alto a sinistra): niente capovolgimento
function ctex(c, rip) { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = ANISO; t.flipY = false; if (rip) t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; }
function rnd(s) { let x = s | 0 || 1; return () => { x ^= x << 13; x ^= x >>> 17; x ^= x << 5; return ((x >>> 0) % 100000) / 100000; }; }
const FONT = '"Barlow Condensed", "Arial Narrow", sans-serif';
const NEONCOL = ['#ff00cc', '#00e5ff', '#ffd600', '#39ff14', '#ff6a00', '#b44dff'];
function moquette() {
  // moquette scura con segni fluorescenti (si ripete ogni 2 m)
  const N = mobile ? 512 : 1024, c = cnv(N, N), g = c.getContext('2d'), r = rnd(7);
  g.fillStyle = '#2a2c44'; g.fillRect(0, 0, N, N);
  for (let i = 0; i < 9000; i++) { g.fillStyle = r() < 0.5 ? 'rgba(255,255,255,0.025)' : 'rgba(0,0,0,0.05)'; g.fillRect(r() * N, r() * N, 2, 2); }
  g.lineCap = 'round'; g.lineJoin = 'round';
  for (let i = 0; i < 46; i++) {
    const x = r() * N, y = r() * N, s = N * (0.025 + r() * 0.03), col = NEONCOL[(r() * NEONCOL.length) | 0], tipo = (r() * 5) | 0;
    g.strokeStyle = col; g.fillStyle = col; g.lineWidth = N * 0.006;
    for (const dx of [-N, 0, N]) for (const dy of [-N, 0, N]) {
      g.save(); g.translate(x + dx, y + dy); g.rotate(r() * 6.28);
      g.beginPath();
      if (tipo === 0) { g.moveTo(-s, 0); for (let k = 1; k <= 4; k++) g.quadraticCurveTo(-s + (k - 0.5) * s / 2, (k % 2 ? -1 : 1) * s * 0.5, -s + k * s / 2, 0); g.stroke(); }
      else if (tipo === 1) { g.moveTo(-s * 0.6, -s * 0.6); g.lineTo(s * 0.1, -s * 0.1); g.lineTo(-s * 0.1, s * 0.1); g.lineTo(s * 0.6, s * 0.6); g.stroke(); }
      else if (tipo === 2) { g.arc(0, 0, s * 0.45, 0, Math.PI * 1.4); g.stroke(); }
      else if (tipo === 3) { for (let k = 0; k < 5; k++) { const a = k * 1.2566; g.lineTo(Math.cos(a) * s * 0.5, Math.sin(a) * s * 0.5); g.lineTo(Math.cos(a + 0.628) * s * 0.2, Math.sin(a + 0.628) * s * 0.2); } g.closePath(); g.stroke(); }
      else { g.moveTo(-s * 0.5, 0); g.lineTo(s * 0.5, 0); g.moveTo(0, -s * 0.5); g.lineTo(0, s * 0.5); g.stroke(); }
      g.restore();
    }
  }
  const t = ctex(c, true); t.repeat.set(0.5, 0.5); return t;
}
// fianco di un cabinato: grafica anni '80-'90 inventata (strada al tramonto, monoposto stilizzata, titolo)
function fianco(i, titolo, colHex) {
  const W = mobile ? 256 : 512, H = W * 2, c = cnv(W, H), g = c.getContext('2d'), r = rnd(100 + i * 7);
  const col = new THREE.Color(colHex), base = '#' + col.getHexString(), scuro = '#' + col.clone().multiplyScalar(0.35).getHexString(), chiaro = '#' + col.clone().lerp(new THREE.Color(1, 1, 1), 0.45).getHexString();
  // fondo a fasce
  const gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, scuro); gr.addColorStop(0.55, base); gr.addColorStop(1, scuro);
  g.fillStyle = gr; g.fillRect(0, 0, W, H);
  // il fianco ha la forma del mobile: in alto (y < 0.45 H) c'è lo schermo di lato. Disegno: sole a righe, strada, auto, titolo
  const cx = W * 0.5, sy = H * 0.36;
  const sole = g.createLinearGradient(0, sy - W * 0.3, 0, sy + W * 0.1); sole.addColorStop(0, '#ffe14d'); sole.addColorStop(1, '#ff2fa0');
  g.fillStyle = sole; g.beginPath(); g.arc(cx, sy, W * 0.3, Math.PI, 0); g.fill();
  g.fillStyle = scuro; for (let k = 0; k < 6; k++) g.fillRect(cx - W * 0.32, sy - k * W * 0.045 - 4, W * 0.64, 2 + k * 0.6);
  // strada in prospettiva con le linee
  g.fillStyle = '#111'; g.beginPath(); g.moveTo(cx - W * 0.04, sy); g.lineTo(cx + W * 0.04, sy); g.lineTo(W * 0.98, H * 0.78); g.lineTo(W * 0.02, H * 0.78); g.fill();
  for (let k = 0; k < 9; k++) { const t0 = Math.pow(k / 9, 1.7), t1 = Math.pow((k + 0.45) / 9, 1.7); const y0 = sy + (H * 0.78 - sy) * t0, y1 = sy + (H * 0.78 - sy) * t1; const w0 = W * (0.008 + 0.02 * t0), w1 = W * (0.008 + 0.02 * t1); g.fillStyle = '#fff'; g.beginPath(); g.moveTo(cx - w0, y0); g.lineTo(cx + w0, y0); g.lineTo(cx + w1, y1); g.lineTo(cx - w1, y1); g.fill(); }
  // cordoli
  for (let k = 0; k < 14; k++) { const t0 = Math.pow(k / 14, 1.6), t1 = Math.pow((k + 1) / 14, 1.6); g.fillStyle = k % 2 ? '#fff' : '#e10600';
    for (const sgn of [-1, 1]) { const xa = cx + sgn * (W * 0.04 + (W * 0.48 - W * 0.04) * t0), xb = cx + sgn * (W * 0.04 + (W * 0.48 - W * 0.04) * t1); const ya = sy + (H * 0.78 - sy) * t0, yb = sy + (H * 0.78 - sy) * t1; g.beginPath(); g.moveTo(xa, ya); g.lineTo(xb, yb); g.lineTo(xb + sgn * W * 0.03 * t1, yb); g.lineTo(xa + sgn * W * 0.03 * t0, ya); g.fill(); } }
  // monoposto stilizzata vista da dietro
  const ay = H * 0.69, s = W * 0.34;
  g.fillStyle = '#0d0d0d'; g.fillRect(cx - s * 0.62, ay - s * 0.05, s * 0.26, s * 0.3); g.fillRect(cx + s * 0.36, ay - s * 0.05, s * 0.26, s * 0.3);
  g.fillStyle = chiaro; g.fillRect(cx - s * 0.5, ay - s * 0.38, s, s * 0.1); g.fillStyle = base; g.fillRect(cx - s * 0.5, ay - s * 0.3, s, s * 0.04);
  g.fillStyle = '#222'; g.fillRect(cx - s * 0.04, ay - s * 0.3, s * 0.08, s * 0.14);
  g.fillStyle = chiaro; g.beginPath(); g.moveTo(cx - s * 0.32, ay + s * 0.18); g.lineTo(cx - s * 0.18, ay - s * 0.16); g.lineTo(cx + s * 0.18, ay - s * 0.16); g.lineTo(cx + s * 0.32, ay + s * 0.18); g.fill();
  g.fillStyle = '#ff2a2a'; g.fillRect(cx - s * 0.05, ay + s * 0.1, s * 0.1, s * 0.05);
  g.fillStyle = '#111'; g.beginPath(); g.arc(cx, ay - s * 0.12, s * 0.07, 0, 7); g.fill();
  // fasce di velocità
  g.globalAlpha = 0.85; for (let k = 0; k < 5; k++) { g.fillStyle = NEONCOL[(i + k) % NEONCOL.length]; g.fillRect(0, H * (0.8 + k * 0.025), W, H * 0.012); } g.globalAlpha = 1;
  // titolo in verticale lungo il fianco basso
  g.save(); g.translate(W * 0.5, H * 0.9); g.fillStyle = '#fff'; g.strokeStyle = '#000'; g.lineWidth = W * 0.02;
  let fs = W * 0.16; g.font = `700 ${fs}px ${FONT}`; while (g.measureText(titolo).width > W * 0.92 && fs > 10) { fs -= 2; g.font = `700 ${fs}px ${FONT}`; }
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.strokeText(titolo, 0, 0); g.fillText(titolo, 0, 0); g.restore();
  // bordo a T (profilo)
  g.strokeStyle = chiaro; g.lineWidth = W * 0.02; g.strokeRect(W * 0.01, H * 0.005, W * 0.98, H * 0.99);
  return ctex(c);
}
function insegna(titolo, colHex) {
  const W = mobile ? 512 : 1024, H = W * 0.22, c = cnv(W, H), g = c.getContext('2d');
  const col = new THREE.Color(colHex);
  g.fillStyle = '#05050a'; g.fillRect(0, 0, W, H);
  // scacchi ai lati
  const q = H / 4; for (let a = 0; a < 4; a++) for (let b = 0; b < 3; b++) { g.fillStyle = (a + b) % 2 ? '#fff' : '#000'; g.fillRect(b * q, a * q, q, q); g.fillRect(W - (b + 1) * q, a * q, q, q); }
  let fs = H * 0.62; g.font = `700 ${fs}px ${FONT}`; while (g.measureText(titolo).width > W - 7 * q && fs > 10) { fs -= 2; g.font = `700 ${fs}px ${FONT}`; }
  g.textAlign = 'center'; g.textBaseline = 'middle';
  g.shadowColor = '#' + col.getHexString(); g.shadowBlur = H * 0.2; g.fillStyle = '#fff'; g.fillText(titolo, W / 2, H * 0.54); g.shadowBlur = 0;
  g.strokeStyle = '#' + col.clone().lerp(new THREE.Color(1, 1, 1), 0.3).getHexString(); g.lineWidth = H * 0.05; g.strokeRect(3 * q + 4, H * 0.08, W - 6 * q - 8, H * 0.84);
  return ctex(c);
}
function cartello(W, H, disegna) { const c = cnv(W, H); disegna(c.getContext('2d'), W, H); return c; }
function insegnaBanco() {
  return ctex(cartello(1024, 390, (g, W, H) => {
    g.fillStyle = '#07070c'; g.fillRect(0, 0, W, H);
    g.strokeStyle = '#00e5ff'; g.lineWidth = 10; g.shadowColor = '#00e5ff'; g.shadowBlur = 24; g.strokeRect(18, 18, W - 36, H - 36); g.shadowBlur = 0;
    g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle';
    for (const [t, y] of [['BANCO', 0.27], ['GETTONI', 0.52], ['E CAMBIO', 0.77]]) { g.font = `700 ${H * 0.23}px ${FONT}`; g.shadowColor = '#ffffff'; g.shadowBlur = 14; g.fillText(t, W / 2, H * y); }
  }));
}
// tabellone «RECORD DEL GIORNO»: i tempi veri del Semaforo di partenza salvati su questo telefono (oggi), altrimenti righe vuote
function leggiRecord() {
  const righe = [];
  try {
    const o = JSON.parse(localStorage.getItem('tuttof1_semaforo_v1') || 'null');
    const oggi = new Date().toDateString();
    if (o && Array.isArray(o.ultime)) for (const p of o.ultime) {
      const t = typeof p === 'number' ? p : (p && (p.t ?? p.tempo ?? p.ms ?? p.r));
      const quando = p && typeof p === 'object' ? (p.d ?? p.data ?? p.quando ?? p.when) : null;
      if (typeof t !== 'number' || !(t > 0)) continue;
      if (quando && new Date(quando).toDateString() !== oggi) continue;
      righe.push(t > 20 ? t / 1000 : t);
    }
  } catch (e) { }
  return righe.sort((a, b) => a - b).slice(0, 4);
}
const TAB = { c: null, t: null };
function disegnaTabellone() {
  const W = 1024, H = 540, c = TAB.c || (TAB.c = cnv(W, H)), g = c.getContext('2d');
  g.fillStyle = '#060608'; g.fillRect(0, 0, W, H);
  g.fillStyle = '#ffd600'; g.font = `700 ${H * 0.15}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.shadowColor = '#ffd600'; g.shadowBlur = 18;
  g.fillText('RECORD DEL GIORNO', W / 2, H * 0.14); g.shadowBlur = 0;
  g.fillStyle = '#ffd600'; g.fillRect(W * 0.08, H * 0.25, W * 0.84, 4);
  g.font = `600 ${H * 0.065}px ${FONT}`; g.fillStyle = '#bba64a'; g.fillText('SEMAFORO DI PARTENZA · I TUOI TEMPI DI OGGI', W / 2, H * 0.32);
  const r = leggiRecord();
  g.textAlign = 'left'; g.font = `700 ${H * 0.11}px "Courier New", monospace`;
  for (let k = 0; k < 4; k++) {
    const y = H * (0.47 + k * 0.135);
    g.fillStyle = '#ffd600'; g.fillText(String(k + 1), W * 0.14, y);
    g.fillText(r[k] ? r[k].toFixed(3).replace('.', ',') + ' s' : '-,--- s', W * 0.42, y);
  }
  if (!r.length) { g.textAlign = 'center'; g.font = `500 ${H * 0.05}px ${FONT}`; g.fillStyle = '#8a7a35'; g.fillText('Gioca al cabinato «Semaforo» per entrare in classifica', W / 2, H * 0.96); }
  if (TAB.t) TAB.t.needsUpdate = true;
  return c;
}
function murale() {
  return ctex(cartello(1024, 576, (g, W, H) => {
    const r = rnd(33); g.fillStyle = '#0b0b16'; g.fillRect(0, 0, W, H);
    g.lineCap = 'round';
    for (let k = 0; k < 18; k++) { g.strokeStyle = NEONCOL[k % NEONCOL.length]; g.lineWidth = 6 + r() * 10; g.shadowColor = g.strokeStyle; g.shadowBlur = 20; g.beginPath(); let x = r() * W, y = r() * H; g.moveTo(x, y); for (let j = 0; j < 4; j++) { x += (r() - 0.5) * 380; y += (r() - 0.5) * 260; g.quadraticCurveTo(x + (r() - 0.5) * 200, y + (r() - 0.5) * 200, x, y); } g.stroke(); }
    g.shadowBlur = 0;
    // bandiera a scacchi che sventola
    for (let a = 0; a < 6; a++) for (let b = 0; b < 9; b++) { g.fillStyle = (a + b) % 2 ? '#fff' : '#111'; const x = W * 0.58 + b * 34, y = H * 0.18 + a * 34 + Math.sin(b * 0.7) * 16; g.fillRect(x, y, 34, 34); }
    g.save(); g.translate(W * 0.3, H * 0.52); g.rotate(-0.12); g.font = `700 ${H * 0.2}px ${FONT}`; g.textAlign = 'center';
    g.strokeStyle = '#ff00cc'; g.lineWidth = 10; g.shadowColor = '#ff00cc'; g.shadowBlur = 30; g.strokeText('SALA', 0, -H * 0.06); g.strokeStyle = '#00e5ff'; g.shadowColor = '#00e5ff'; g.strokeText('GIOCHI', 0, H * 0.14);
    g.fillStyle = '#fff'; g.shadowBlur = 0; g.fillText('SALA', 0, -H * 0.06); g.fillText('GIOCHI', 0, H * 0.14); g.restore();
    g.fillStyle = '#ffd600'; g.beginPath(); g.moveTo(W * 0.52, H * 0.62); g.lineTo(W * 0.6, H * 0.62); g.lineTo(W * 0.55, H * 0.74); g.lineTo(W * 0.62, H * 0.74); g.lineTo(W * 0.5, H * 0.95); g.lineTo(W * 0.54, H * 0.79); g.lineTo(W * 0.48, H * 0.79); g.fill();
  }));
}
function scacchi() { return ctex(cartello(512, 512, (g, W, H) => { const n = 8; for (let a = 0; a < n; a++) for (let b = 0; b < n; b++) { g.fillStyle = (a + b) % 2 ? '#f2f2f2' : '#111'; g.fillRect(b * W / n, a * H / n, W / n + 1, H / n + 1); } })); }
function pianoFlipper(i) {
  return ctex(cartello(256, 512, (g, W, H) => {
    const r = rnd(500 + i); const gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, i ? '#1a2a8a' : '#8a1a1a'); gr.addColorStop(1, '#120a20'); g.fillStyle = gr; g.fillRect(0, 0, W, H);
    for (let k = 0; k < 6; k++) { g.fillStyle = NEONCOL[(k + i) % 6]; g.beginPath(); g.arc(30 + r() * (W - 60), 60 + r() * (H * 0.55), 14 + r() * 10, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(0, 0, 0, 0, 7); }
    g.strokeStyle = '#ffd600'; g.lineWidth = 6; g.beginPath(); g.arc(W / 2, H * 0.2, W * 0.4, Math.PI, 0); g.stroke();
    g.fillStyle = '#ddd'; g.save(); g.translate(W * 0.3, H * 0.88); g.rotate(0.4); g.fillRect(-36, -6, 52, 12); g.restore(); g.save(); g.translate(W * 0.7, H * 0.88); g.rotate(-0.4); g.fillRect(-16, -6, 52, 12); g.restore();
    g.fillStyle = '#ff2a2a'; g.fillRect(W * 0.2, H * 0.7, 10, 30); g.fillRect(W * 0.78, H * 0.7, 10, 30);
  }));
}
function vetroFlipper(i, titolo) {
  return ctex(cartello(512, 512, (g, W, H) => {
    const gr = g.createRadialGradient(W / 2, H * 0.45, 10, W / 2, H * 0.45, W * 0.7); gr.addColorStop(0, i ? '#ff8a00' : '#ff2fa0'); gr.addColorStop(1, '#1a0030'); g.fillStyle = gr; g.fillRect(0, 0, W, H);
    for (let k = 0; k < 24; k++) { g.strokeStyle = 'rgba(255,255,255,0.25)'; g.lineWidth = 3; g.beginPath(); g.moveTo(W / 2, H * 0.45); const a = k / 24 * 6.28; g.lineTo(W / 2 + Math.cos(a) * W, H * 0.45 + Math.sin(a) * W); g.stroke(); }
    g.font = `700 ${H * 0.17}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#fff'; g.strokeStyle = '#000'; g.lineWidth = 10;
    const p = titolo.split(' '); p.forEach((t, k) => { g.strokeText(t, W / 2, H * (0.36 + k * 0.2)); g.fillText(t, W / 2, H * (0.36 + k * 0.2)); });
    g.fillStyle = '#000'; g.fillRect(W * 0.3, H * 0.86, W * 0.4, H * 0.08); g.fillStyle = '#ff3b00'; g.font = `700 ${H * 0.06}px "Courier New", monospace`; g.fillText('000000', W / 2, H * 0.9);
  }));
}

// ------------------------------------------------------------------ schermi animati disegnati (Fai un giro, Replay, Prossimamente)
// un solo foglio largo per i tre schermi di ogni simulatore (sinistro, centrale, destro), aggiornato 12 volte al secondo
const ATT = { c: cnv(mobile ? 768 : 1152, mobile ? 150 : 225), t: null, t3: [], ultimo: 0 };
function disegnaAttract(tempo) {
  const c = ATT.c, g = c.getContext('2d'), W = c.width, H = c.height;
  const gr = g.createLinearGradient(0, 0, 0, H * 0.5); gr.addColorStop(0, '#2a0f5a'); gr.addColorStop(1, '#ff5fa0'); g.fillStyle = gr; g.fillRect(0, 0, W, H * 0.5);
  // montagne lontane
  g.fillStyle = '#3b1a66'; g.beginPath(); g.moveTo(0, H * 0.5); for (let x = 0; x <= W; x += W / 24) g.lineTo(x, H * (0.38 + 0.06 * Math.sin(x * 0.013 + 1) + 0.03 * Math.sin(x * 0.05))); g.lineTo(W, H * 0.5); g.fill();
  g.fillStyle = '#1d6b2a'; g.fillRect(0, H * 0.5, W, H * 0.5);
  // strada in prospettiva che curva (stile corse anni '80)
  const cur = Math.sin(tempo * 0.35) * 0.35, cx = W / 2;
  for (let y = H * 0.5; y < H; y += 2) {
    const z = (y - H * 0.5) / (H * 0.5), lw = W * (0.03 + 0.42 * z), off = cur * W * Math.pow(1 - z, 2) * 0.9, fase = Math.floor((1 / (z + 0.05)) * 3 + tempo * 14) % 2;
    g.fillStyle = fase ? '#1f8a33' : '#187029'; g.fillRect(0, y, W, 2);
    g.fillStyle = fase ? '#e10600' : '#fff'; g.fillRect(cx + off - lw * 1.12, y, lw * 2.24, 2);
    g.fillStyle = fase ? '#4a4a52' : '#55555e'; g.fillRect(cx + off - lw, y, lw * 2, 2);
    if (fase) { g.fillStyle = '#ddd'; g.fillRect(cx + off - lw * 0.02, y, lw * 0.04, 2); }
  }
  // monoposto vista da dietro
  const s = H * 0.42, ay = H * 0.86;
  g.fillStyle = '#111'; g.fillRect(cx - s * 0.62, ay - s * 0.05, s * 0.26, s * 0.3); g.fillRect(cx + s * 0.36, ay - s * 0.05, s * 0.26, s * 0.3);
  g.fillStyle = '#e10600'; g.fillRect(cx - s * 0.5, ay - s * 0.38, s, s * 0.1);
  g.beginPath(); g.moveTo(cx - s * 0.32, ay + s * 0.18); g.lineTo(cx - s * 0.18, ay - s * 0.16); g.lineTo(cx + s * 0.18, ay - s * 0.16); g.lineTo(cx + s * 0.32, ay + s * 0.18); g.fill();
  g.fillStyle = '#ffd600'; g.beginPath(); g.arc(cx, ay - s * 0.12, s * 0.07, 0, 7); g.fill();
  // scritte
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `700 ${H * 0.2}px ${FONT}`; g.fillStyle = '#fff'; g.strokeStyle = '#000'; g.lineWidth = H * 0.025;
  g.strokeText('FAI UN GIRO', W / 2, H * 0.17); g.fillText('FAI UN GIRO', W / 2, H * 0.17);
  if (Math.floor(tempo * 1.6) % 2) { g.font = `700 ${H * 0.09}px ${FONT}`; g.fillStyle = '#ffd600'; g.fillText('IN ARRIVO · IMOLA', W / 2, H * 0.33); }
  // HUD: tempo sul giro (decorativo, scorre come in un gioco)
  g.textAlign = 'left'; g.font = `700 ${H * 0.07}px "Courier New", monospace`; g.fillStyle = '#fff';
  const t = (tempo % 95); g.fillText('GIRO ' + String(Math.floor(t / 60)).padStart(1, '0') + ':' + (t % 60).toFixed(1).padStart(4, '0'), W * 0.69, H * 0.08);
  if (ATT.t) ATT.t.needsUpdate = true;
}
function schermoScritta(titolo, sotto, col) {
  const c = cnv(480, 360), g = c.getContext('2d');
  const t = ctex(c); t.userData = { disegna(tempo) {
    g.fillStyle = '#04040a'; g.fillRect(0, 0, 480, 360);
    for (let k = 0; k < 40; k++) { const y = (k * 37 + tempo * 60) % 360; g.fillStyle = 'rgba(255,255,255,0.05)'; g.fillRect(0, y, 480, 2); }
    g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `700 62px ${FONT}`; g.fillStyle = col; g.shadowColor = col; g.shadowBlur = 20; g.fillText(titolo, 240, 150); g.shadowBlur = 0;
    if (Math.floor(tempo * 1.4) % 2) { g.font = `600 30px ${FONT}`; g.fillStyle = '#fff'; g.fillText(sotto, 240, 232); }
    t.needsUpdate = true;
  } };
  t.userData.disegna(0); return t;
}

// ------------------------------------------------------------------ la sala
const MAT = {}, CLIC = [], SCHERMI = {}, ANIMATI = [];
const LUCE = { mats: [], tex: {} };
let MAT_LAMPADE = null, MAT_PIANTE = [], VETRO = null, FUORI = null;
const MACC = DATI.macchine;
function colMacchina(n) { return DATI.colori[(n - 1) % DATI.colori.length]; }
function matLuce(colore, forza) { const m = new THREE.MeshBasicMaterial({ color: new THREE.Color(colore).multiplyScalar(forza) }); return m; }
function conLuce(m, gruppo) { m.userData.gruppo = gruppo; LUCE.mats.push(m); return m; }
// schermi: immagine ferma con righe e un leggero tremolio (shader), il video quando ci si avvicina
const T_SCHERMO = { value: 0 };
function matSchermo(map) {
  const m = new THREE.MeshBasicMaterial({ map, toneMapped: false });
  m.onBeforeCompile = sh => {
    sh.uniforms.tempo = T_SCHERMO;
    sh.fragmentShader = 'uniform float tempo;\n' + sh.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
      #ifdef USE_MAP
      { float riga = 0.86 + 0.14 * step( 0.5, fract( vMapUv.y * 180.0 ) );
        float bordo = smoothstep( 0.0, 0.06, vMapUv.x ) * smoothstep( 1.0, 0.94, vMapUv.x ) * smoothstep( 0.0, 0.08, vMapUv.y ) * smoothstep( 1.0, 0.92, vMapUv.y );
        float onda = 0.94 + 0.06 * sin( vMapUv.y * 9.0 - tempo * 3.0 );
        diffuseColor.rgb *= riga * onda * ( 0.55 + 0.45 * bordo ) * 1.15; }
      #endif`);
  };
  return m;
}
async function costruisciSala(prog) {
  const gltf = await caricaGLB('./sala.glbx', k => prog(k * 0.7), DATI.mb_sala);
  const root = gltf.scene;
  const mMoq = conLuce(new THREE.MeshStandardMaterial({ map: moquette(), roughness: 0.95, metalness: 0 }), 'pavimento');
  // colori lineari, gli stessi usati in Blender per la cottura (così luce e materiali tornano)
  const colori = {
    pannello_scuro: [[0.05, 0.052, 0.06], 0.38, 0], zoccolo: [[0.02, 0.02, 0.022], 0.5, 0], tetto: [[0.07, 0.07, 0.075], 0.75, 0], capriata: [[0.03, 0.03, 0.032], 0.45, 0.4], infisso: [[0.04, 0.04, 0.045], 0.4, 0.4],
    a_nero: [[0.02, 0.02, 0.022], 0.42, 0], a_nero_opaco: [[0.015, 0.015, 0.017], 0.8, 0], a_gomma: [[0.012, 0.012, 0.014], 0.9, 0], a_metallo: [[0.32, 0.32, 0.34], 0.32, 0.5], a_sedile_rosso: [[0.6, 0.02, 0.02], 0.48, 0],
    a_pedana: [[0.03, 0.03, 0.035], 0.28, 0.2], a_banco: [[0.75, 0.75, 0.76], 0.22, 0], lampade: [[0.02, 0.02, 0.022], 0.45, 0.3]
  };
  const lin = c => new THREE.Color().setRGB(c[0], c[1], c[2], THREE.LinearSRGBColorSpace);
  let nSchermo = 0;
  root.traverse(o => {
    if (!o.isMesh) return;
    const nome = o.material.name || '', gruppo = (o.userData && o.userData.gruppo) || (o.parent && o.parent.userData && o.parent.userData.gruppo) || '';
    o.matrixAutoUpdate = false; o.updateMatrix();
    let m = null;
    const num = (nome.match(/_(\d\d)/) || [])[1];
    if (nome === 'moquette') m = mMoq;
    else if (nome.startsWith('neon_')) { const c = { neon_fucsia: 0xff00cc, neon_azzurro: 0x00e5ff, neon_giallo: 0xffd600 }[nome] || 0xffffff; m = MAT[nome] || (MAT[nome] = matLuce(c, 2.2)); o.userData.neon = true; }
    else if (nome === 'l_led_blu') m = MAT[nome] || (MAT[nome] = matLuce(0x1a5cff, 2.6));
    else if (nome.startsWith('l_')) { const c = { l_pulsante_rosso: 0xff2020, l_pulsante_giallo: 0xffd000, l_pulsante_blu: 0x2a6bff, l_gettoniera: 0xff7a00 }[nome] || 0xffffff; m = MAT[nome] || (MAT[nome] = matLuce(c, 1.2)); }
    else if (nome.startsWith('cab_fianco_')) { const n = +num, id = 'C' + num; m = MAT[nome] || (MAT[nome] = conLuce(new THREE.MeshStandardMaterial({ map: fianco(n, MACC[id].insegna || MACC[id].titolo.toUpperCase(), colMacchina(n)), roughness: 0.4, metalness: 0 }), 'arredo')); }
    else if (nome.startsWith('cab_mobile_')) { m = MAT[nome] || (MAT[nome] = conLuce(new THREE.MeshStandardMaterial({ color: lin([0.02, 0.02, 0.025]), roughness: 0.45, metalness: 0 }), 'arredo')); }
    else if (nome.startsWith('cab_insegna_')) { const n = +num, id = 'C' + num; m = MAT[nome] || (MAT[nome] = new THREE.MeshBasicMaterial({ map: insegna(MACC[id].insegna || MACC[id].titolo.toUpperCase(), colMacchina(n)), toneMapped: false })); }
    else if (nome.startsWith('cab_schermo_')) { const id = 'C' + num; m = MAT[nome] || (MAT[nome] = matSchermo(null)); SCHERMI[id] = { mat: m, mesh: o, id }; }
    else if (nome.startsWith('sim_schermo_')) {
      const k = nome.slice(-1), t = ATT.t || (ATT.t = ctex(ATT.c));
      const tt = t.clone(); tt.repeat.set(1 / 3, 1); tt.offset.set({ s: 0, c: 1 / 3, d: 2 / 3 }[k], 0); ATT.t3.push(tt);
      m = matSchermo(tt);
    }
    else if (nome.startsWith('fl_mobile_')) m = MAT[nome] || (MAT[nome] = conLuce(new THREE.MeshStandardMaterial({ color: lin(num === '01' ? [0.5, 0.06, 0.05] : [0.05, 0.08, 0.5]), roughness: 0.35, metalness: 0 }), 'arredo'));
    else if (nome.startsWith('fl_piano_')) m = new THREE.MeshBasicMaterial({ map: pianoFlipper(+num - 1), toneMapped: false });
    else if (nome.startsWith('fl_vetro_')) m = new THREE.MeshBasicMaterial({ map: vetroFlipper(+num - 1, MACC['F' + num].titolo.replace(/^Flipper «|»$/g, '').toUpperCase()), toneMapped: false });
    else if (nome === 'insegna_banco') m = new THREE.MeshBasicMaterial({ map: insegnaBanco(), toneMapped: false });
    else if (nome === 'tabellone') { TAB.t = ctex(disegnaTabellone()); m = new THREE.MeshBasicMaterial({ map: TAB.t, toneMapped: false }); }
    else if (nome === 'murale') m = new THREE.MeshBasicMaterial({ map: murale(), color: 0xdddddd });
    else if (nome === 'scacchi') m = conLuce(new THREE.MeshStandardMaterial({ map: scacchi(), roughness: 0.6 }), 'arredo');
    else if (nome === 'banco_schermo' || nome === 'cambiamonete') { const t = schermoScritta(nome === 'cambiamonete' ? 'CAMBIO' : 'GETTONI', nome === 'cambiamonete' ? '1 € = 1 GETTONE' : 'BENVENUTO', nome === 'cambiamonete' ? '#ffb000' : '#00e5ff'); ANIMATI.push(t); m = matSchermo(t); }
    else if (nome === 'lampade_luce') { m = MAT_LAMPADE = new THREE.MeshBasicMaterial({ color: 0xfff1dd }); }
    else if (nome.startsWith('ph_')) { const mm = o.material; const b = new THREE.MeshBasicMaterial({ map: mm.map || null, color: 0xffffff, alphaTest: mm.alphaTest || 0.5, side: THREE.DoubleSide, transparent: false }); if (b.map) b.map.colorSpace = THREE.SRGBColorSpace; MAT_PIANTE.push(b); m = b; }
    else if (colori[nome] || colori[nome.replace(/_\d\d$/, '')]) {
      const [c, r, mt] = colori[nome] || colori[nome.replace(/_\d\d$/, '')];
      m = MAT[nome] || (MAT[nome] = conLuce(new THREE.MeshStandardMaterial({ color: lin(c), roughness: r, metalness: Math.min(0.5, mt) }), gruppo || 'arredo'));
    }
    else { m = MAT[nome] || (MAT[nome] = conLuce(new THREE.MeshStandardMaterial({ color: 0x333333, roughness: 0.6 }), gruppo || 'arredo')); console.warn('materiale non previsto', nome); }
    if (m.userData.gruppo && gruppo && m.userData.gruppo !== gruppo) { const c = MAT[nome + '#' + gruppo] || (MAT[nome + '#' + gruppo] = conLuce(m.clone(), gruppo)); m = c; }
    if (!m.name) m.name = nome;
    o.material = m;
  });
  root.updateMatrixWorld(true);
  scene.add(root);
  // vetri della facciata, porta e fondale esterno (piazza di giorno, sera blu con i lampioni)
  const vetro = new THREE.MeshBasicMaterial({ color: 0xbfd8ff, transparent: true, opacity: 0.08, depthWrite: false });
  const [VX0, VX1, V0, V1] = S.vetrata;
  for (const sgn of [-1, 1]) { const p = new THREE.Mesh(new THREE.PlaneGeometry(VX1 - VX0, V1 - V0), vetro); p.position.set(sgn * (VX0 + VX1) / 2, (V0 + V1) / 2, ZH + 0.12); scene.add(p); }
  VETRO = vetro;
  const fu = cnv(1024, 512); FUORI = { c: fu, t: ctex(fu) };
  const sf = new THREE.Mesh(new THREE.PlaneGeometry(60, 18), new THREE.MeshBasicMaterial({ map: FUORI.t, toneMapped: false }));
  sf.position.set(0, 6, ZH + 14); sf.rotation.y = Math.PI; scene.add(sf);
  const terra = new THREE.Mesh(new THREE.PlaneGeometry(60, 14), new THREE.MeshBasicMaterial({ color: 0x777777 })); terra.rotation.x = -Math.PI / 2; terra.position.set(0, -0.01, ZH + 7); scene.add(terra); FUORI.terra = terra;
  // porte a vetri (si aprono all'ingresso)
  PORTE.l = new THREE.Mesh(new THREE.BoxGeometry(S.porta - 0.04, 2.72, 0.03), vetro); PORTE.r = PORTE.l.clone();
  for (const p of [PORTE.l, PORTE.r]) { const tel = new THREE.Mesh(new THREE.BoxGeometry(S.porta - 0.02, 2.76, 0.02), new THREE.MeshBasicMaterial({ color: 0x15161a, wireframe: false })); tel.scale.set(1, 1, 0.5); p.add(new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(S.porta - 0.04, 2.72, 0.03)), new THREE.LineBasicMaterial({ color: 0x2a2b30 }))); scene.add(p); }
  impostaPorte(0);
  // aree da toccare: una scatola invisibile per ogni macchina
  for (const p of DATI.posti) {
    const dim = p.tipo === 'simulatore' ? [2.3, 1.7, 2.0] : p.tipo === 'flipper' ? [0.8, 1.9, 1.4] : [0.8, 2.15, 0.75];
    const a = new THREE.Mesh(new THREE.BoxGeometry(...dim), new THREE.MeshBasicMaterial({ visible: false }));
    a.position.set(p.x, dim[1] / 2, p.z); a.rotation.y = p.rot; a.userData.fermata = p.id; CLIC.push(a); scene.add(a);
  }
}
const PORTE = { l: null, r: null };
function impostaPorte(k) { if (!PORTE.l) return; const w = S.porta; PORTE.l.position.set(-w / 2 - k * (w - 0.1), 1.37, ZH + 0.12); PORTE.r.position.set(w / 2 + k * (w - 0.1), 1.37, ZH + 0.12); }

// luce cotta: carico le mappe del momento (giorno o sera); su telefono la versione leggera
async function caricaLuce(scen, prog) {
  const gruppi = ['pavimento', 'pareti', 'soffitto', 'arredo'], suf = mobile ? '_m' : '';
  const nuove = {}; let n = 0;
  await Promise.all(gruppi.map(async g => { const t = trama(await caricaImg(`./lm_${g}_${scen}${suf}.webpx`), true); t.channel = 1; t.anisotropy = 1; nuove[g] = t; n++; if (prog) prog(n / gruppi.length); }));
  const k = DATI.luce[scen].k, esp = DATI.luce[scen].esp || 1;
  for (const m of LUCE.mats) { m.lightMap = nuove[m.userData.gruppo] || null; m.lightMapIntensity = (k[m.userData.gruppo] || 1) * esp; m.needsUpdate = true; }
  for (const t of Object.values(LUCE.tex)) t.dispose();
  LUCE.tex = nuove; SCEN = scen;
  const giorno = scen === 'giorno';
  if (MAT_LAMPADE) MAT_LAMPADE.color.set(giorno ? 0xfff1dd : 0x111111).multiplyScalar(giorno ? 2.2 : 1);
  for (const m of MAT_PIANTE) m.color.setScalar(giorno ? 0.85 : 0.28).lerp(new THREE.Color(giorno ? 1 : 0.6, giorno ? 1 : 0.4, 1), 0.2);
  disegnaFuori(giorno);
  if (FUORI) FUORI.terra.material.color.set(giorno ? 0x9a978f : 0x101420);
  $('btnLuce').innerHTML = giorno ? ICONA_LUNA : ICONA_SOLE; $('btnLuce').title = giorno ? 'Passa alla sera' : 'Passa al giorno';
  if (typeof catturaAmbiente === 'function') catturaAmbiente();
  sporco = true;
}
function disegnaFuori(giorno) {
  if (!FUORI) return;
  const c = FUORI.c, g = c.getContext('2d'), W = c.width, H = c.height, r = rnd(9);
  const cielo = g.createLinearGradient(0, 0, 0, H);
  if (giorno) { cielo.addColorStop(0, '#7fb2ef'); cielo.addColorStop(0.7, '#cfe2f5'); cielo.addColorStop(1, '#e8eef2'); } else { cielo.addColorStop(0, '#05081a'); cielo.addColorStop(0.7, '#0f1635'); cielo.addColorStop(1, '#1a1c30'); }
  g.fillStyle = cielo; g.fillRect(0, 0, W, H);
  // alberi e lampioni della piazza (sagome)
  for (let k = 0; k < 16; k++) { const x = r() * W, h = H * (0.25 + r() * 0.15); g.fillStyle = giorno ? '#5d7f4f' : '#0a0e18'; g.beginPath(); g.ellipse(x, H * 0.72 - h * 0.6, h * 0.35, h * 0.45, 0, 0, 7); g.fill(); g.fillStyle = giorno ? '#4a3a2a' : '#05070c'; g.fillRect(x - 4, H * 0.72 - h * 0.3, 8, h * 0.3); }
  g.fillStyle = giorno ? '#b9b2a4' : '#151827'; g.fillRect(0, H * 0.72, W, H * 0.28);
  for (let k = 0; k < 7; k++) { const x = (k + 0.5) * W / 7; g.fillStyle = '#222'; g.fillRect(x - 2, H * 0.48, 4, H * 0.24); if (!giorno) { const gl = g.createRadialGradient(x, H * 0.48, 2, x, H * 0.48, 40); gl.addColorStop(0, 'rgba(255,210,140,1)'); gl.addColorStop(1, 'rgba(255,210,140,0)'); g.fillStyle = gl; g.fillRect(x - 40, H * 0.48 - 40, 80, 80); } }
  FUORI.t.needsUpdate = true;
}
const ICONA_SOLE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>';
const ICONA_LUNA = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/></svg>';

// riflessi (pannelli lucidi, banco, pedane): ambiente catturato al centro della sala
let ENV = null;
function catturaAmbiente() {
  try {
    const rt = new THREE.WebGLCubeRenderTarget(mobile ? 128 : 256, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
    const cc = new THREE.CubeCamera(0.1, 100, rt); cc.position.set(0, 1.6, 0);
    const pmrem = new THREE.PMREMGenerator(renderer);
    for (const p of CLIC) p.visible = false;
    cc.update(renderer, scene);
    const env = pmrem.fromCubemap(rt.texture).texture;
    if (ENV) ENV.dispose(); ENV = env; rt.dispose(); pmrem.dispose();
    for (const m of LUCE.mats) { m.envMap = env; m.envMapIntensity = m.roughness < 0.5 ? 0.6 : 0.15; m.needsUpdate = true; }
  } catch (e) { console.warn('ambiente', e); }
  sporco = true;
}

// ------------------------------------------------------------------ schermi: immagine del gioco (lontano), video (vicino)
const IMMAGINI = {}, VIDEO = { el: null, id: null, url: {}, tex: null };
async function preparaSchermi() {
  const giochi = new Set(Object.values(MACC).map(m => m.schermo).filter(Boolean));
  await Promise.all([...giochi].map(async g => { try { IMMAGINI[g] = trama(await caricaImg(`./media/schermo_${g}.webpx`, false)); } catch (e) { console.warn('schermo', g, e); } }));
  for (const [id, s] of Object.entries(SCHERMI)) {
    const m = MACC[id];
    if (m.schermo && IMMAGINI[m.schermo]) s.ferma = IMMAGINI[m.schermo];
    else { const t = schermoScritta(m.insegna || m.titolo.toUpperCase(), m.gioco === 'replay' ? 'PRESTO' : 'PROSSIMAMENTE', colMacchina(+id.slice(1)) ); ANIMATI.push(t); s.ferma = t; }
    s.mat.map = s.ferma; s.mat.needsUpdate = true;
  }
  const v = document.createElement('video'); v.muted = true; v.loop = true; v.playsInline = true; v.setAttribute('playsinline', ''); v.crossOrigin = 'anonymous'; VIDEO.el = v;
}
async function accendiVideo(id) {
  if (VIDEO.id === id) return;
  const vecchio = VIDEO.id; VIDEO.id = id;
  if (vecchio && SCHERMI[vecchio]) { SCHERMI[vecchio].mat.map = SCHERMI[vecchio].ferma; SCHERMI[vecchio].mat.needsUpdate = true; }
  if (!id) { VIDEO.el.pause(); return; }
  const g = MACC[id].schermo; if (!g) return;
  try {
    if (!VIDEO.url[g]) { const b = await scarica(`./media/video_${g}.mp4x`).then(decifra); VIDEO.url[g] = URL.createObjectURL(new Blob([b], { type: 'video/mp4' })); }
    if (VIDEO.id !== id) return;
    VIDEO.el.src = VIDEO.url[g]; await VIDEO.el.play().catch(() => { });
    if (!VIDEO.tex) { VIDEO.tex = new THREE.VideoTexture(VIDEO.el); VIDEO.tex.colorSpace = THREE.SRGBColorSpace; VIDEO.tex.flipY = false; }
    if (VIDEO.id !== id) return;
    SCHERMI[id].mat.map = VIDEO.tex; SCHERMI[id].mat.needsUpdate = true;
  } catch (e) { console.warn('video', g, e); }
}

// ------------------------------------------------------------------ stato e movimento
const OCCHI = 1.62;
let stato = 'carica', yaw = 0, pitch = 0;
const pos = new THREE.Vector3(0, OCCHI, ZH + 0.15);
let anim = null, volo = null, scelta = null;
const salvato = { pos: new THREE.Vector3(), yaw: 0, pitch: 0, ok: false };
function guardaVerso(p, da = pos) { const dx = p.x - da.x, dy = p.y - da.y, dz = p.z - da.z; return { yaw: Math.atan2(-dx, -dz), pitch: Math.atan2(dy, Math.hypot(dx, dz)) }; }
const RAGGIO = 0.28;
const OST = [];   // ostacoli: [x0, z0, x1, z1]
function preparaOstacoli() {
  for (const p of DATI.posti) {
    const w = p.tipo === 'simulatore' ? [2.3, 2.0] : p.tipo === 'flipper' ? [0.75, 1.35] : [0.8, 0.75];
    const ruota = Math.abs(Math.sin(p.rot)) > 0.5, hx = (ruota ? w[1] : w[0]) / 2, hz = (ruota ? w[0] : w[1]) / 2;
    OST.push([p.x - hx, p.z - hz, p.x + hx, p.z + hz]);
  }
  OST.push([-1.95, -ZH, 1.95, -6.4]);                 // banco e cambiamonete
  for (const [x, z] of DATI.piante) OST.push([x - 0.45, z - 0.45, x + 0.45, z + 0.45]);
}
function sistema(q) {
  for (let it = 0; it < 3; it++) {
    q.x = clamp(q.x, -XH + 0.35, XH - 0.35); q.z = clamp(q.z, -ZH + 0.35, ZH - 0.35);
    for (const [x0, z0, x1, z1] of OST) {
      const cx = clamp(q.x, x0, x1), cz = clamp(q.z, z0, z1), dx = q.x - cx, dz = q.z - cz, d = Math.hypot(dx, dz);
      if (d < RAGGIO) {
        if (d > 1e-5) { q.x = cx + dx / d * RAGGIO; q.z = cz + dz / d * RAGGIO; }
        else { const e = [q.x - x0, x1 - q.x, q.z - z0, z1 - q.z], m = Math.min(...e), k = e.indexOf(m); if (k === 0) q.x = x0 - RAGGIO; else if (k === 1) q.x = x1 + RAGGIO; else if (k === 2) q.z = z0 - RAGGIO; else q.z = z1 + RAGGIO; }
      }
    }
  }
}
function nascondiTutto() { $('joy').hidden = true; $('btnTorna').hidden = true; $('scheda').classList.remove('vis'); mostraEtichetta(null); }
function davanti() { pos.set(0, OCCHI, ZH - 0.45); yaw = 0; pitch = -0.02; impostaPorte(0); stato = 'fuori'; nascondiTutto(); $('btnEntra').hidden = false; sporco = true; }
function entra() { if (stato !== 'fuori') return; $('btnEntra').hidden = true; stato = 'entrata'; anim = { t: 0, z0: pos.z }; }
function entraLibero(primaVolta) {
  stato = 'libero'; volo = null; scelta = null;
  $('scheda').classList.remove('vis'); $('joy').hidden = false; $('btnTorna').hidden = true; canvas.style.cursor = 'grab';
  if (primaVolta) sugg(mobile ? 'Muovi il cerchio in basso per camminare · trascina il dito per guardarti intorno · tocca una macchina per giocare' : 'W A S D o frecce per camminare · trascina col mouse per guardarti intorno · clic su una macchina per giocare', 7500);
  sporco = true;
}
function posaAttuale() { return { p: camera.position.clone(), yaw: camera.rotation.y, pitch: camera.rotation.x }; }
function vola(a, poi) {
  const da = posaAttuale(), D = da.p.distanceTo(a.p);
  const m = da.p.clone().lerp(a.p, 0.5); m.y = Math.max(da.p.y, a.p.y) + Math.min(0.5, D * 0.05);
  volo = { t: 0, dur: clamp(0.8 + D * 0.1, 0.9, 2.4), curva: new THREE.CatmullRomCurve3([da.p, m, a.p]), da, a, poi };
  stato = 'volo'; mostraEtichetta(null);
}
function vista(p) {
  // dove mettersi per guardare la macchina e dove guardare
  const [fx, fz] = p.verso;
  if (p.tipo === 'simulatore') { const occhio = new THREE.Vector3(...p.sedile); occhio.y += 0.1; occhio.z += 0.12; return { p: occhio, T: new THREE.Vector3(p.x, 1.42, p.z - 1.05) }; }
  if (p.tipo === 'flipper') { const d = innerWidth < innerHeight ? 1.7 : 1.25; return { p: new THREE.Vector3(p.x + fx * d, 1.65, p.z + fz * d), T: new THREE.Vector3(p.x - fx * 0.2, 1.05, p.z - fz * 0.2) }; }
  const T = new THREE.Vector3(...p.tocco), d = innerWidth < innerHeight ? 1.75 : 1.2;
  return { p: new THREE.Vector3(p.x + fx * d, 1.55, p.z + fz * d), T };
}
function scegli(id) {
  const p = DATI.posti.find(q => q.id === id); if (!p) return;
  if (stato === 'libero') { salvato.pos.copy(pos); salvato.yaw = yaw; salvato.pitch = pitch; salvato.ok = true; }
  const v = vista(p), g = guardaVerso(v.T, v.p);
  scelta = p; mostraScheda(p); $('joy').hidden = true; vel.set(0, 0); joy.x = joy.y = 0;
  vola({ p: v.p, yaw: g.yaw, pitch: g.pitch }, () => { pos.copy(v.p); yaw = g.yaw; pitch = g.pitch; stato = 'macchina'; $('btnTorna').hidden = false; });
  if (MACC[id] && MACC[id].schermo) accendiVideo(id);
}
function tornaInSala() {
  $('scheda').classList.remove('vis'); $('btnTorna').hidden = true; nascondiSugg(); scelta = null;
  let p, y, pi;
  if (salvato.ok) { p = salvato.pos.clone(); y = salvato.yaw; pi = salvato.pitch; } else { p = camera.position.clone(); p.y = OCCHI; sistema(p); y = camera.rotation.y; pi = 0; }
  sistema(p);
  vola({ p, yaw: y, pitch: pi }, () => { pos.copy(p); yaw = y; pitch = pi; entraLibero(false); });
}
// scheda in basso: nome del gioco, due righe, tasto «Gioca» (o la nota «In arrivo»)
function mostraScheda(p) {
  const m = MACC[p.id] || {};
  $('kNome').textContent = m.titolo || '';
  $('kTesto').textContent = m.testo || m.stato || '';
  const b = $('kGioca');
  if (m.url) { b.hidden = false; $('kNota').hidden = true; b.onclick = () => apriGioco(m); }
  else { b.hidden = true; $('kNota').hidden = false; $('kNota').textContent = m.gioco === 'fai_un_giro' ? 'In arrivo' : m.gioco === 'replay' ? 'Presto' : m.gioco === 'flipper' ? 'Da guardare' : 'Prossimamente'; }
  $('kTipo').textContent = p.tipo === 'simulatore' ? 'Simulatore di guida' : p.tipo === 'flipper' ? 'Flipper' : 'Cabinato';
  $('scheda').classList.add('vis');
}
function apriGioco(m) {
  const url = new URL(m.url, DATI.base).toString();
  const w = window.open(url, '_blank');
  if (!w) location.href = url;
}

// ------------------------------------------------------------------ macchina vicina: etichetta «Tocca per giocare»
let vicina = null;
function cercaVicina() {
  if (stato !== 'libero') return null;
  const fx = -Math.sin(yaw), fz = -Math.cos(yaw); let best = null, bs = 1e9;
  for (const p of DATI.posti) {
    const dx = p.x - pos.x, dz = p.z - pos.z, D = Math.hypot(dx, dz);
    if (D > (p.tipo === 'simulatore' ? 3.4 : 2.6)) continue;
    const dot = (fx * dx + fz * dz) / D; if (dot < 0.62) continue;
    const sc = D - dot * 2; if (sc < bs) { bs = sc; best = p; }
  }
  return best;
}
function mostraEtichetta(p) {
  vicina = p; if (!p) { $('etichetta').classList.remove('vis'); return; }
  const m = MACC[p.id] || {};
  $('eNome').textContent = m.titolo || ''; $('eAzione').textContent = m.url ? 'Tocca per giocare' : 'Tocca per vedere';
  $('etichetta').classList.add('vis');
}
const PR = new THREE.Vector3();
function piazzaEtichetta() {
  if (!vicina) return;
  PR.set(...(vicina.tipo === 'simulatore' ? [vicina.x, 1.95, vicina.z - 1.0] : [vicina.x, vicina.tipo === 'flipper' ? 2.1 : 2.3, vicina.z])); PR.project(camera);
  let sx = (PR.x * 0.5 + 0.5) * innerWidth, sy = (-PR.y * 0.5 + 0.5) * innerHeight;
  if (PR.z > 1) sy = innerHeight * 0.4;
  sx = clamp(sx, 90, innerWidth - 90); sy = clamp(sy, 140, innerHeight - 170);
  $('etichetta').style.left = sx + 'px'; $('etichetta').style.top = sy + 'px';
}
// video: si accende sullo schermo del cabinato più vicino che si sta guardando
let ultimoVideo = 0;
function controllaVideo(now) {
  if (now - ultimoVideo < 350) return; ultimoVideo = now;
  if (stato === 'macchina' || stato === 'volo') return;
  if (stato !== 'libero') { if (VIDEO.id) accendiVideo(null); return; }
  const fx = -Math.sin(yaw), fz = -Math.cos(yaw); let best = null, bs = 1e9;
  for (const p of DATI.posti) {
    if (p.tipo !== 'cabinato' || !MACC[p.id].schermo) continue;
    const dx = p.x - pos.x, dz = p.z - pos.z, D = Math.hypot(dx, dz); if (D > 3.6) continue;
    const dot = (fx * dx + fz * dz) / D; if (dot < 0.55) continue;
    if (D < bs) { bs = D; best = p.id; }
  }
  accendiVideo(best);
}

// ------------------------------------------------------------------ comandi: joystick, tastiera, dita
const joy = { id: null, x: 0, y: 0, cx: 0, cy: 0 }, JR = 46;
function muoviJoy(e) { let dx = e.clientX - joy.cx, dy = e.clientY - joy.cy; const L = Math.hypot(dx, dy); if (L > JR) { dx *= JR / L; dy *= JR / L; } $('pomello').style.transform = 'translate(' + dx + 'px,' + dy + 'px)'; joy.x = dx / JR; joy.y = -dy / JR; }
$('joy').addEventListener('pointerdown', e => { e.preventDefault(); e.stopPropagation(); if (joy.id !== null) return; try { $('joy').setPointerCapture(e.pointerId); } catch (_) { } const r = $('joy').getBoundingClientRect(); joy.cx = r.left + r.width / 2; joy.cy = r.top + r.height / 2; joy.id = e.pointerId; $('joy').classList.add('usato'); muoviJoy(e); nascondiSugg(); });
$('joy').addEventListener('pointermove', e => { if (e.pointerId === joy.id) { e.preventDefault(); muoviJoy(e); } });
const lasciaJoy = e => { if (e.pointerId !== joy.id) return; joy.id = null; joy.x = joy.y = 0; $('pomello').style.transform = ''; $('joy').classList.remove('usato'); };
$('joy').addEventListener('pointerup', lasciaJoy); $('joy').addEventListener('pointercancel', lasciaJoy);
const tasti = new Set();
addEventListener('keydown', e => {
  const k = e.key.length === 1 ? e.key.toLowerCase() : e.key; tasti.add(k);
  if (k === 'Escape') { if (PANO.attivo) chiudiPanorama(); else if (stato === 'macchina') tornaInSala(); }
  if (stato === 'fuori' && (k === 'Enter' || k === ' ')) entra();
  if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', ' '].includes(k)) e.preventDefault();
});
addEventListener('keyup', e => tasti.delete(e.key.length === 1 ? e.key.toLowerCase() : e.key));
addEventListener('blur', () => tasti.clear());
const ray = new THREE.Raycaster(), ndc = new THREE.Vector2(), dita = new Map();
canvas.addEventListener('pointerdown', e => { e.preventDefault(); try { canvas.setPointerCapture(e.pointerId); } catch (_) { } dita.set(e.pointerId, { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t0: performance.now(), mosso: false }); canvas.style.cursor = 'grabbing'; });
canvas.addEventListener('pointermove', e => {
  const d = dita.get(e.pointerId);
  if (!d) { if (e.pointerType === 'mouse' && stato === 'libero') canvas.style.cursor = colpisci(e.clientX, e.clientY) ? 'pointer' : 'grab'; return; }
  const dx = e.clientX - d.x, dy = e.clientY - d.y; d.x = e.clientX; d.y = e.clientY;
  if (!d.mosso && Math.hypot(e.clientX - d.x0, e.clientY - d.y0) > 9) d.mosso = true;
  if (!d.mosso || dita.size > 1) return;
  if (['libero', 'macchina', 'fuori', 'pano'].includes(stato)) { const k = (camera.fov * Math.PI / 180) / innerHeight * 1.05; yaw += dx * k; pitch = clamp(pitch + dy * k, stato === 'pano' ? -1.1 : -0.8, stato === 'pano' ? 1.1 : 0.9); sporco = true; }
});
const fine = e => {
  const d = dita.get(e.pointerId); if (!d) return; dita.delete(e.pointerId);
  if (!d.mosso && e.type === 'pointerup' && performance.now() - d.t0 < 600) tocco(e.clientX, e.clientY);
  if (dita.size === 0) canvas.style.cursor = 'grab'; sporco = true;
};
canvas.addEventListener('pointerup', fine); canvas.addEventListener('pointercancel', fine); canvas.addEventListener('contextmenu', e => e.preventDefault());
function colpisci(cx, cy) { ndc.set(cx / innerWidth * 2 - 1, -(cy / innerHeight) * 2 + 1); ray.setFromCamera(ndc, camera); const h = ray.intersectObjects(CLIC, false)[0]; return h && h.distance < 14 ? h.object.userData.fermata : null; }
function tocco(cx, cy) {
  if (stato === 'fuori') { entra(); return; }
  if (stato === 'libero' || stato === 'macchina') { const id = colpisci(cx, cy); if (id && (!scelta || scelta.id !== id)) scegli(id); }
}
$('etichetta').addEventListener('click', () => { if (vicina && stato === 'libero') scegli(vicina.id); });
$('btnEntra').onclick = entra;
$('btnTorna').onclick = tornaInSala;
$('btnLuce').onclick = async () => { const nuova = SCEN === 'giorno' ? 'sera' : 'giorno'; piccola(nuova === 'giorno' ? 'Arriva il giorno…' : 'Arriva la sera…'); try { await caricaLuce(nuova); piccola(''); } catch (e) { piccola('Non riesco a cambiare la luce', true); } };

// ------------------------------------------------------------------ suggerimenti, finestre, crediti
let timerSugg;
function sugg(t, ms) { const s = $('sugg'); s.textContent = t; s.classList.add('vis'); clearTimeout(timerSugg); if (ms) timerSugg = setTimeout(nascondiSugg, ms); }
function nascondiSugg() { $('sugg').classList.remove('vis'); }
function piccola(t, errore) { const p = $('piccola'); if (!t) { p.style.opacity = 0; return; } p.textContent = t; p.classList.toggle('errore', !!errore); p.style.opacity = 1; }
function finestra(html) { $('finestraCorpo').innerHTML = html + '<button id="chiudiF">Chiudi</button>'; $('finestra').classList.add('vis'); $('chiudiF').onclick = () => $('finestra').classList.remove('vis'); }
$('finestra').addEventListener('click', e => { if (e.target.id === 'finestra') $('finestra').classList.remove('vis'); });
$('btnCrediti').onclick = () => finestra(DATI.crediti);

// ------------------------------------------------------------------ fotogramma per fotogramma
const vel = new THREE.Vector2(), VMAX = 1.5, VCORSA = 2.6;
function aggiorna(dt) {
  if (stato === 'entrata') {
    const a = anim; a.t += dt;
    impostaPorte(morbido(clamp(a.t / 1.2, 0, 1)));
    const k = morbido(clamp((a.t - 0.5) / 2.4, 0, 1));
    pos.z = lerp(a.z0, ZH - 2.6, k);
    if (a.t > 3.0) { impostaPorte(0); entraLibero(true); }
    sporco = true;
  } else if (stato === 'volo' && volo) {
    const c = volo; c.t += dt; const k = Math.min(1, c.t / c.dur), e = morbido(k);
    pos.copy(c.curva.getPointAt(e)); const ko = morbido(clamp(k * 1.1, 0, 1));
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
    const vm = tasti.has('Shift') ? VCORSA : VMAX, tx = clamp(jx + kx, -1, 1) * vm * 0.85, ty = clamp(jy + ky, -1, 1) * vm, kk = 1 - Math.exp(-dt * 7);
    vel.x += (tx - vel.x) * kk; vel.y += (ty - vel.y) * kk;
    if (Math.abs(vel.x) < 0.003 && Math.abs(vel.y) < 0.003 && !tx && !ty) vel.set(0, 0);
    if (vel.x || vel.y) { const fx = -Math.sin(yaw), fz = -Math.cos(yaw), rx = Math.cos(yaw), rz = -Math.sin(yaw); const q = pos.clone(); q.x += (fx * vel.y + rx * vel.x) * dt; q.z += (fz * vel.y + rz * vel.x) * dt; sistema(q); pos.x = q.x; pos.z = q.z; pos.y = OCCHI; sporco = true; }
  }
  const vv = cercaVicina(); if (vv !== vicina) mostraEtichetta(vv);
}
const PROVA = parametri.has('prova');
let ultimo = performance.now(), ultimoSchermo = 0, frameLenti = 0, frameTot = 0, tempo = 0;
function dimensiona() { renderer.setPixelRatio(pr); renderer.setSize(innerWidth, innerHeight, false); camera.aspect = innerWidth / innerHeight; camera.fov = innerWidth < innerHeight ? 72 : 62; camera.updateProjectionMatrix(); try { ridimensionaQualita(); } catch (e) { } sporco = true; }
addEventListener('resize', dimensiona);
function animaSchermi(t) {
  T_SCHERMO.value = t;
  disegnaAttract(t); for (const a of ATT.t3) a.needsUpdate = true;
  for (const a of ANIMATI) a.userData.disegna(t);
}
function disegna(dt) {
  camera.position.copy(pos); camera.rotation.set(clamp(pitch, -1.3, 1.3), yaw, 0, 'YXZ'); camera.updateMatrixWorld();
  piazzaEtichetta();
  renderizza();
  if (stato === 'volo' || stato === 'entrata' || (stato === 'libero' && (vel.x || vel.y))) { frameTot++; if (dt > 0.045) frameLenti++; if (frameTot >= 40) { if (frameLenti > 22 && pr > 0.85) { pr = Math.max(0.85, pr - 0.2); dimensiona(); } frameTot = frameLenti = 0; } }
}
function ciclo(now) {
  requestAnimationFrame(ciclo);
  const dt = Math.min(0.05, (now - ultimo) / 1000); ultimo = now; tempo += dt;
  if (stato === 'carica' || document.hidden) return;
  aggiorna(dt); controllaVideo(now);
  // gli schermi si muovono: 12 aggiornamenti al secondo (il video va per conto suo)
  if (now - ultimoSchermo > 83 && !PANO.attivo) { ultimoSchermo = now; animaSchermi(tempo); sporco = true; }
  if (VIDEO.id && !VIDEO.el.paused) sporco = true;
  if (!sporco) return; sporco = false; disegna(dt);
}
setInterval(() => { if (TAB.t && stato !== 'carica') disegnaTabellone(); }, 15000);
addEventListener('focus', () => { if (TAB.t) disegnaTabellone(); });

// ------------------------------------------------------------------ QUALITÀ: tasto HD (effetti), vista HD (panorami calcolati in Blender), foto
const QUALITA = DATI.qualita || {};
const ALTA = (() => {
  const q = parametri.get('q'); if (q === 'alta') return true; if (q === 'bassa') return false;
  try { const s = localStorage.getItem('tf1_qualita'); if (s) return s === 'alta'; } catch (e) { }
  return !mobile;
})();
var PP = null;
async function preparaEffetti() {
  if (!ALTA) return;
  try {
    const [pp, n8] = await Promise.all([import('postprocessing'), import('n8ao')]);
    const w = innerWidth, h = innerHeight;
    const comp = new pp.EffectComposer(renderer, { frameBufferType: THREE.HalfFloatType, multisampling: Math.min(4, renderer.capabilities.maxSamples || 0) });
    comp.addPass(new pp.RenderPass(scene, camera));
    const ao = new n8.N8AOPostPass(scene, camera, w, h);
    Object.assign(ao.configuration, { aoRadius: 1.2, distanceFalloff: 0.8, intensity: 2.0, aoSamples: 16, denoiseSamples: 8, denoiseRadius: 10, halfRes: true, gammaCorrection: false, color: new THREE.Color(0x05050a) });
    comp.addPass(ao);
    // il bagliore dei neon e degli schermi è il cuore della sala giochi
    const bloom = new pp.BloomEffect({ intensity: 1.15, luminanceThreshold: 0.7, luminanceSmoothing: 0.2, mipmapBlur: true, radius: 0.75 });
    const toni = new pp.ToneMappingEffect({ mode: pp.ToneMappingMode.NEUTRAL });
    comp.addPass(new pp.EffectPass(camera, bloom, toni));
    renderer.toneMapping = THREE.NoToneMapping;
    comp.setSize(w, h, false);
    PP = { comp, ao }; sporco = true;
  } catch (e) { console.error('Effetti non disponibili:', e); PP = null; }
}
function ridimensionaQualita() { if (PP) PP.comp.setSize(innerWidth, innerHeight, false); }
function renderizza() {
  if (PANO.attivo) { $('etichetta').classList.remove('vis'); const tm = renderer.toneMapping; renderer.toneMapping = THREE.NoToneMapping; PANO.cam.rotation.set(clamp(pitch, -1.3, 1.3), yaw, 0, 'YXZ'); PANO.cam.aspect = camera.aspect; PANO.cam.fov = camera.fov; PANO.cam.updateProjectionMatrix(); renderer.render(PANO.scena, PANO.cam); renderer.toneMapping = tm; return; }
  if (PP) PP.comp.render(); else renderer.render(scene, camera);
}
const PANO = { attivo: false, scena: new THREE.Scene(), cam: new THREE.PerspectiveCamera(60, 1, 0.1, 100), sfera: null, vicino: null };
PANO.cam.rotation.order = 'YXZ';
function controllaPanorami() {
  if (!DATI.panorami || !DATI.panorami.length || PANO.attivo) return;
  let best = null, bd = 3.0;
  if (stato === 'libero') for (const p of DATI.panorami) { const d = Math.hypot(pos.x - p.x, pos.z - p.z); if (d < bd) { bd = d; best = p; } }
  if (best !== PANO.vicino) { PANO.vicino = best; $('btnVista').hidden = !best; }
}
async function apriPanorama(p) {
  piccola('Arriva la vista HD…');
  let t;
  try { t = trama(await caricaImg(`./${p.file}_${SCEN}.webpx`, true)); t.flipY = false; } catch (e) { piccola('La vista HD non si riesce a caricare', true); return; }
  if (stato !== 'libero') { piccola(''); return; }
  if (PANO.sfera) { PANO.scena.remove(PANO.sfera); PANO.sfera.material.map.dispose(); }
  const g = new THREE.SphereGeometry(50, 96, 48); g.scale(-1, 1, 1);
  PANO.sfera = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map: t, toneMapped: false }));
  PANO.sfera.rotation.y = p.giro || 0; PANO.scena.add(PANO.sfera);
  PANO.attivo = true; stato = 'pano'; vel.set(0, 0); joy.x = joy.y = 0;
  mostraEtichetta(null); for (const id of ['joy', 'btnVista']) $(id).hidden = true;
  $('btnChiudiVista').hidden = false;
  piccola('Vista HD: trascina per guardarti intorno'); setTimeout(() => piccola(''), 2600);
  sporco = true;
}
function chiudiPanorama() { if (!PANO.attivo) return; PANO.attivo = false; stato = 'libero'; $('joy').hidden = false; $('btnChiudiVista').hidden = true; PANO.vicino = null; sporco = true; }
async function scattaFoto() {
  const prima = pr, w = innerWidth, h = innerHeight;
  piccola('Scatto la foto…'); await new Promise(r => setTimeout(r, 30));
  renderer.setPixelRatio(Math.min(3, prima * 2)); renderer.setSize(w, h, false); if (PP) PP.comp.setSize(w, h, false);
  disegna(0);
  const url = canvas.toDataURL('image/jpeg', 0.93);
  renderer.setPixelRatio(prima); renderer.setSize(w, h, false); if (PP) PP.comp.setSize(w, h, false); sporco = true;
  const a = document.createElement('a'); a.href = url; a.download = 'tutto-f1-sala-giochi.jpg'; document.body.appendChild(a); a.click(); a.remove();
  piccola('Foto salvata'); setTimeout(() => piccola(''), 2000);
}
function avviaQualita() {
  const hd = $('btnHD');
  hd.hidden = false; hd.classList.toggle('attivo', ALTA); hd.title = ALTA ? 'Qualità alta accesa' : 'Qualità alta spenta';
  hd.onclick = () => { try { localStorage.setItem('tf1_qualita', ALTA ? 'bassa' : 'alta'); } catch (e) { } const u = new URL(location.href); u.searchParams.delete('q'); location.href = u.toString(); };
  $('btnFoto').hidden = false; $('btnFoto').onclick = scattaFoto;
  $('btnVista').onclick = () => { if (PANO.vicino) apriPanorama(PANO.vicino); };
  $('btnChiudiVista').onclick = chiudiPanorama;
  setInterval(controllaPanorami, 400);
  preparaEffetti();
}

async function avvia() {
  try {
    avanz(3, 'Caratteri…');
    await Promise.race([Promise.all(['700 40px "Barlow Condensed"', '600 40px "Barlow Condensed"', '400 20px "Barlow"', '500 20px "Barlow"'].map(f => document.fonts.load(f))), new Promise(r => setTimeout(r, 4000))]);
    avanz(5, 'Chiave dell\'archivio…');
    await chiediChiave();
    avanz(8, 'La sala…');
    await costruisciSala(k => avanz(8 + k * 50, 'La sala…'));
    avanz(60, SCEN === 'giorno' ? 'La luce del giorno…' : 'La luce della sera…');
    await caricaLuce(SCEN, k => avanz(60 + k * 20));
    avanz(82, 'Gli schermi…');
    await preparaSchermi(); preparaOstacoli();
    animaSchermi(0);
    avanz(94, 'Neon e riflessi…'); await pausa();
    dimensiona(); catturaAmbiente(); davanti();
    camera.position.copy(pos); camera.rotation.set(pitch, yaw, 0, 'YXZ');
    renderer.compile(scene, camera); renderer.render(scene, camera);
    avanz(100, 'Pronto');
    $('carica').classList.add('via');
    $('btnLuce').hidden = false;
    avviaQualita();
    window.salaPronta = true;
  } catch (e) {
    console.error(e);
    $('errore').style.display = 'flex'; $('errore').textContent = 'Errore nel caricamento della sala giochi: ' + e.message;
  }
}
if (!PROVA) requestAnimationFrame(ciclo);
avvia();

// per le prove (con ?prova il ciclo è fermo: si disegnano solo i fotogrammi richiesti)
window.sala = {
  get stato() { return stato; }, get posizione() { return [pos.x, pos.y, pos.z, yaw, pitch]; }, entra, scegli, tornaInSala, DATI, scene, renderer,
  passo(n = 1, dt = 1 / 30) { for (let k = 0; k < n; k++) { aggiorna(dt); tempo += dt; } animaSchermi(tempo); disegna(dt); sporco = false; },
  dentro() { impostaPorte(0); nascondiSugg(); $('btnEntra').hidden = true; pos.set(0, OCCHI, ZH - 2.6); yaw = 0; pitch = -0.02; entraLibero(false); },
  metti(x, z, y, p) { pos.set(x, OCCHI, z); yaw = y; pitch = p || 0; sporco = true; },
  guarda(x, y, z, tx, ty, tz) { pos.set(x, y, z); const g = guardaVerso(new THREE.Vector3(tx, ty, tz)); yaw = g.yaw; pitch = g.pitch; sporco = true; },
  luce: s => caricaLuce(s), video: id => accendiVideo(id),
  apriPanorama: id => apriPanorama(DATI.panorami.find(p => p.id === id)), chiudiPanorama,
  get alta() { return ALTA; }, get effetti() { return !!PP; },
  // per i panorami in Blender: i disegni fatti nel codice, come immagini (nome del materiale -> png)
  disegni() { const o = {}; scene.traverse(m => { if (!m.isMesh || !m.material || !m.material.map) return; const im = m.material.map.image; if (im && im.toDataURL) { const k = (m.material.name || '').startsWith('sim_schermo_') ? 'ATT' : m.material.name; if (k && !o[k]) o[k] = im.toDataURL('image/png'); } }); return o; }
};
