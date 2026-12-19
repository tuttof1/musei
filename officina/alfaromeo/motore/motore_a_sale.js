import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

// Motore dei musei a SALE sullo stesso piano, collegate da varchi (Tutto F1), con i file 3D cifrati.
// Derivato dal motore su più livelli (Renault, Vincitrici). Stampo: museo McLaren v1 (giro libero, osserva, scheda compatta, visita guidata,
// ascensore con la cabina della v4, caricamento per sala, luce cotta in Blender). Qui le "sale" sono i livelli (piani o soppalco).
const DATI = %%DATI%%;
const $ = id => document.getElementById(id);
const pausa = () => new Promise(r => setTimeout(r, 0));
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const lerp = (a, b, k) => a + (b - a) * k;
const liscio = k => k * k * (3 - 2 * k);
const morbido = k => k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
const angDiff = (a, b) => { let d = b - a; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return d; };
let quota = 0;
const avanz = (p, t) => { quota = Math.max(quota, p); $('barraCarica').style.width = quota + '%'; if (t) $('caricaTesto').textContent = t; };

// ------------------------------------------------------------------ renderer
const canvas = $('scena');
const mobile = matchMedia('(pointer:coarse)').matches;
const parametri = new URLSearchParams(location.search);
let renderer;
try {
  renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
} catch (e) {
  $('errore').style.display = 'flex';
  $('errore').textContent = 'Questo telefono non riesce a mostrare il museo in 3D (WebGL non disponibile).';
  throw e;
}
let pr = Math.min(devicePixelRatio || 1, mobile ? 1.5 : 2);
if (parametri.get('pr')) pr = parseFloat(parametri.get('pr'));
renderer.setPixelRatio(pr);
renderer.setSize(innerWidth, innerHeight, false);
renderer.toneMapping = THREE.NeutralToneMapping;
renderer.toneMappingExposure = parseFloat(parametri.get('esp') || '1.0');
renderer.outputColorSpace = THREE.SRGBColorSpace;
const ANISO = Math.min(8, renderer.capabilities.getMaxAnisotropy());
const scene = new THREE.Scene();
scene.background = new THREE.Color(0xdfe9f3);
const camera = new THREE.PerspectiveCamera(60, innerWidth / innerHeight, 0.04, 2400);
camera.rotation.order = 'YXZ';
let sporco = true;

// ------------------------------------------------------------------ trame generate
function hash(x, y, s) { let h = Math.imul(x | 0, 374761393) ^ Math.imul(y | 0, 668265263) ^ Math.imul(s | 0, 1442695041); h = Math.imul(h ^ (h >>> 13), 1274126177); h ^= h >>> 16; return (h >>> 0) / 4294967296; }
function vnoise(x, y, s) { const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi; const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf); const a = hash(xi, yi, s), b = hash(xi + 1, yi, s), c = hash(xi, yi + 1, s), d = hash(xi + 1, yi + 1, s); return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v; }
function vnoiseP(x, y, s, P) { const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi; const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf); const m = k => ((k % P) + P) % P; const a = hash(m(xi), m(yi), s), b = hash(m(xi + 1), m(yi), s), c = hash(m(xi), m(yi + 1), s), d = hash(m(xi + 1), m(yi + 1), s); return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v; }
function cnv(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }
function tex(c, srgb = true, rx = 1, ry = 1) { const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.anisotropy = ANISO; return t; }
function testo(w, h, disegna, srgb = true) { const c = cnv(w, h), g = c.getContext('2d'); disegna(g, w, h); const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = ANISO; return t; }
function trameSpazzolato() {
  const N = 512, c = cnv(N, N), g = c.getContext('2d'), im = g.createImageData(N, N), d = im.data;
  const cr = cnv(N, N), gr = cr.getContext('2d'), imr = gr.createImageData(N, N), dr = imr.data;
  for (let y = 0; y < N; y++) {
    const base = hash(0, y, 3), base2 = hash(1, y >> 2, 7);
    for (let x = 0; x < N; x++) {
      const n = vnoise((x * 0.015) % (N * 0.015), y * 0.9, 9);
      const v = 210 + (base - 0.5) * 14 + (base2 - 0.5) * 8 + (n - 0.5) * 10 + (Math.random() - 0.5) * 4, i = (y * N + x) * 4;
      d[i] = v; d[i + 1] = v + 1; d[i + 2] = v + 3; d[i + 3] = 255;
      const r = clamp(0.26 + (base - 0.5) * 0.05 + (n - 0.5) * 0.04, 0.1, 0.5) * 255;
      dr[i] = dr[i + 1] = dr[i + 2] = r; dr[i + 3] = 255;
    }
  }
  g.putImageData(im, 0, 0); gr.putImageData(imr, 0, 0);
  return { map: tex(c, true, 1, 3), rough: tex(cr, false, 1, 3) };
}
function trameGranito() {
  const N = 512, c = cnv(N, N), g = c.getContext('2d'), im = g.createImageData(N, N), d = im.data;
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const r = Math.random(), i = (y * N + x) * 4;
    let v = 34 + (vnoise((x / 16) % 32, (y / 16) % 32, 4) - 0.5) * 12;
    if (r > 0.985) v += 70 * Math.random(); else if (r < 0.04) v -= 14;
    d[i] = v; d[i + 1] = v; d[i + 2] = v + 2; d[i + 3] = 255;
  }
  g.putImageData(im, 0, 0);
  g.fillStyle = '#121212'; g.fillRect(0, 0, N, 2); g.fillRect(0, 0, 2, N);
  return tex(c);
}
// resina chiara colata (Renault), ripetibile ogni 4 m
function trameResina(base = 226) {
  const N = 512, c = cnv(N, N), g = c.getContext('2d'), im = g.createImageData(N, N), d = im.data;
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const n = vnoiseP(x / 64, y / 64, 21, 8) * 0.6 + vnoiseP(x / 16, y / 16, 22, 32) * 0.4;
    const v = base + (n - 0.5) * 9 + (Math.random() - 0.5) * 2, i = (y * N + x) * 4;
    d[i] = v; d[i + 1] = v; d[i + 2] = v - 1; d[i + 3] = 255;
  }
  g.putImageData(im, 0, 0);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1 / 4, 1 / 4); t.anisotropy = ANISO;
  return t;
}
// parquet di rovere chiaro a listoni lunghi (Vincitrici): una trama ripetuta ogni 4,8 m (listoni da 1,2 x 0,2 m, sfalsati)
function trameParquet() {
  const N = 1024, c = cnv(N, N), g = c.getContext('2d'), im = g.createImageData(N, N), d = im.data;
  const L = N / 4, H = N / 24;   // 4 listoni in lunghezza, 24 in larghezza per trama
  for (let y = 0; y < N; y++) {
    const r = Math.floor(y / H), off = hash(r, 3, 77) * L;
    for (let x = 0; x < N; x++) {
      const xx = (x + off) % N, col = Math.floor(xx / L), id = r * 13 + col;
      const tono = (hash(id, 5, 9) - 0.5) * 22, ven = vnoiseP(xx / 90, y / 2.2, id % 50 + 7, 1000) * 14 + vnoiseP(xx / 20, y / 1.2, id % 50 + 70, 1000) * 6;
      let rr = 216 + tono + ven, gg = 192 + tono * 0.9 + ven * 0.85, bb = 158 + tono * 0.7 + ven * 0.6;
      const bordoY = (y % H) < 1.2, bordoX = (xx % L) < 1.5;
      if (bordoY || bordoX) { rr -= 38; gg -= 36; bb -= 30; }
      const i = (y * N + x) * 4; d[i] = rr; d[i + 1] = gg; d[i + 2] = bb; d[i + 3] = 255;
    }
  }
  g.putImageData(im, 0, 0);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1 / 4.8, 1 / 4.8); t.anisotropy = ANISO;
  return t;
}

// ------------------------------------------------------------------ riflessi proiettati su una scatola (un livello = una scatola)
const BP = {};
const ENVPATCH = THREE.ShaderChunk.envmap_physical_pars_fragment.replace(
  'reflectVec = inverseTransformDirection( reflectVec, viewMatrix );',
  'reflectVec = inverseTransformDirection( reflectVec, viewMatrix );\n\t\t\treflectVec = bpCorr( reflectVec );');
const SOLO_RIFLESSI = THREE.ShaderChunk.lights_fragment_maps.replace('iblIrradiance += getIBLIrradiance( geometryNormal );', '');
const SENZA_LUCI = THREE.ShaderChunk.lights_fragment_begin.replaceAll('RE_Direct( directLight', 'if ( false ) RE_Direct( directLight').replaceAll('irradiance += getHemisphereLightIrradiance', 'irradiance += 0.0 * getHemisphereLightIrradiance');
function proietta(m, gruppo, soloRiflessi) {
  const u = BP[gruppo];
  m.onBeforeCompile = sh => {
    sh.uniforms.bpPos = { value: u.pos }; sh.uniforms.bpMin = { value: u.min }; sh.uniforms.bpMax = { value: u.max };
    sh.vertexShader = 'varying vec3 vBpW;\n' + sh.vertexShader.replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\n\tvBpW = ( modelMatrix * vec4( transformed, 1.0 ) ).xyz;');
    let f = sh.fragmentShader.replace('#include <envmap_physical_pars_fragment>', ENVPATCH);
    if (soloRiflessi) f = f.replace('#include <lights_fragment_maps>', SOLO_RIFLESSI).replace('#include <lights_fragment_begin>', SENZA_LUCI);
    sh.fragmentShader = 'uniform vec3 bpPos; uniform vec3 bpMin; uniform vec3 bpMax; varying vec3 vBpW;\nvec3 bpCorr( vec3 d ){ vec3 a = ( bpMax - vBpW ) / d; vec3 b = ( bpMin - vBpW ) / d; vec3 c = max( a, b ); float f = min( min( c.x, c.y ), c.z ); return vBpW + d * f - bpPos; }\n' + f;
  };
  m.customProgramCacheKey = () => 'bp-' + gruppo + (soloRiflessi ? '-lm' : '');
}
const matLiv = {}, matCabina = [];
function M(p, gruppo = 'cabina', soloRiflessi) {
  const m = new THREE.MeshStandardMaterial(p);
  if (gruppo === 'cabina') matCabina.push(m); else (matLiv[gruppo] = matLiv[gruppo] || []).push(m);
  proietta(m, gruppo, soloRiflessi ?? (gruppo !== 'cabina'));
  return m;
}
const LUCE = parseFloat(parametri.get('luce') || '0') || DATI.luce.k;

// ------------------------------------------------------------------ geometrie di comodo
const sala = new THREE.Group(), cabina = new THREE.Group(), esterno = new THREE.Group();
scene.add(sala, cabina, esterno);
function scatola(w, h, d, mat, x, y, z, padre = sala) { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); padre.add(m); return m; }
function piano(w, h, mat, x, y, z, ry = 0, rx = 0, padre = sala) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat); m.position.set(x, y, z); m.rotation.set(rx, ry, 0, 'YXZ'); padre.add(m); return m; }
let T = {};
const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder);
const texLoader = new THREE.TextureLoader();
// ------------------------------------------------------------------ file 3D cifrati (stessa chiave dell'archivio: la password non è scritta da nessuna parte)
let CHIAVE = null;
const SALE_ARCHIVIO = 'cbd1226a5660d77224790cfa7681e40a';
async function chiaveDa(h) { const d = await crypto.subtle.digest('SHA-256', new TextEncoder().encode('tuttof1-musei:' + h)); return crypto.subtle.importKey('raw', d, 'AES-GCM', false, ['decrypt']); }
async function decifra(buf) { return crypto.subtle.decrypt({ name: 'AES-GCM', iv: new Uint8Array(buf, 0, 12) }, CHIAVE, new Uint8Array(buf, 12)); }
async function scarica(url, prog, mb) {
  const r = await fetch(url); if (!r.ok) throw new Error(url + ': ' + r.status);
  const tot = +r.headers.get('content-length') || (mb ? mb * 1048576 : 0);
  if (!r.body || !r.body.getReader) return r.arrayBuffer();
  const rd = r.body.getReader(), parti = []; let n = 0;
  for (;;) { const { done, value } = await rd.read(); if (done) break; parti.push(value); n += value.length; if (prog && tot) prog(Math.min(0.99, n / tot)); }
  const b = new Uint8Array(n); let o = 0; for (const p of parti) { b.set(p, o); o += p.length; } return b.buffer;
}
function caricaGLB(url, prog, mb) { return (async () => { const buf = await decifra(await scarica(url.replace(/\.glb$/, '.cif'), prog, mb)); return await new Promise((ok, ko) => loader.parse(buf, './', ok, ko)); })(); }
async function pbkdf2(pw, salt, it, hash) {
  const k = await crypto.subtle.importKey('raw', new TextEncoder().encode(pw), 'PBKDF2', false, ['deriveBits']);
  const b = await crypto.subtle.deriveBits({ name: 'PBKDF2', hash, iterations: it, salt: new TextEncoder().encode(salt) }, k, 256);
  return [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join('');
}
async function hashArchivio(pw) { let h = await pbkdf2(pw, SALE_ARCHIVIO, 1000, 'SHA-1'); h = await pbkdf2(h, SALE_ARCHIVIO, 14000, 'SHA-256'); return pbkdf2(h, SALE_ARCHIVIO, 585000, 'SHA-256'); }
async function provaChiave(h) { try { CHIAVE = await chiaveDa(h); const t = new TextDecoder().decode(await decifra(await scarica('./verifica.cif'))); return t === 'tuttof1-musei'; } catch (e) { CHIAVE = null; return false; } }
async function sblocca() {
  let h = null; try { h = localStorage.getItem('staticrypt_passphrase'); } catch (e) { }
  if (h && await provaChiave(h)) return;
  const v = document.createElement('div'); v.id = 'chiaveMuseo';
  v.style.cssText = 'position:fixed;inset:0;z-index:60;background:#f8f6ee;display:flex;align-items:center;justify-content:center;padding:24px;font-family:Barlow,system-ui,sans-serif';
  v.innerHTML = '<form style="max-width:340px;width:100%;text-align:center"><div style="font:700 26px Barlow Condensed,sans-serif;letter-spacing:.04em;margin-bottom:10px">ARCHIVIO TUTTO F1</div>' +
    '<p style="color:#5b5850;margin:0 0 16px">Il museo è privato. Scrivi la password dell\'archivio (quella del codice QR del libro).</p>' +
    '<input type="password" autocomplete="current-password" style="width:100%;box-sizing:border-box;font-size:18px;padding:12px;border:1px solid #bbb;border-radius:10px">' +
    '<button style="margin-top:12px;width:100%;font:600 18px Barlow Condensed,sans-serif;letter-spacing:.06em;padding:12px;border:0;border-radius:10px;background:#1b1b1b;color:#fff">ENTRA</button>' +
    '<p class="m" style="color:#b3121a;min-height:1.2em;margin:10px 0 0"></p></form>';
  document.body.appendChild(v);
  await new Promise(fine => {
    const f = v.querySelector('form'), inp = v.querySelector('input'), m = v.querySelector('.m');
    f.onsubmit = async e => {
      e.preventDefault(); m.style.color = '#5b5850'; m.textContent = 'Controllo…';
      const hh = await hashArchivio(inp.value);
      if (await provaChiave(hh)) { try { localStorage.setItem('staticrypt_passphrase', hh); } catch (e2) { } v.remove(); fine(); }
      else { m.style.color = '#b3121a'; m.textContent = 'Password sbagliata, riprova.'; }
    };
    setTimeout(() => inp.focus(), 50);
  });
}
function caricaTex(url) { return new Promise((ok, ko) => texLoader.load(url, ok, undefined, ko)); }
function a_capo(g, t, x, y, larg, riga) {
  const parole = t.split(' '); let r = '', n = 0;
  for (const p of parole) { const prova = r ? r + ' ' + p : p; if (g.measureText(prova).width > larg && r) { g.fillText(r, x, y + n * riga); n++; r = p; } else r = prova; }
  if (r) { g.fillText(r, x, y + n * riga); n++; }
  return y + n * riga;
}
const MT = (W, H, disegna, chiaro = 1) => new THREE.MeshBasicMaterial({ map: testo(W, H, disegna), color: new THREE.Color(chiaro, chiaro, chiaro), transparent: true, depthWrite: false, toneMapped: true });
const INCH = '#1b1b1b', GRIGIO = '#5b5850';
const texFoto = {};
function fotoTex(file) {
  if (!texFoto[file]) {
    if (file.endsWith('.cif')) {   // foto cifrate con la chiave dell'archivio (Museo Alfa Romeo)
      const t = new THREE.Texture(); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = ANISO; texFoto[file] = t;
      scarica('./' + file).then(decifra).then(b => createImageBitmap(new Blob([b], { type: file.includes('.png') ? 'image/png' : 'image/webp' }), { imageOrientation: 'flipY' }))
        .then(bmp => { t.image = bmp; t.needsUpdate = true; sporco = true; }).catch(e => console.error('foto', file, e));
    } else { texFoto[file] = texLoader.load('./' + file, () => { sporco = true; }); texFoto[file].colorSpace = THREE.SRGBColorSpace; texFoto[file].anisotropy = ANISO; }
  }
  return texFoto[file];
}

// pannello su una parete: P = { k (livello), o: [x, z] estremo sinistro (per chi guarda) sulla parete, n: [nx, nz] verso chi guarda, L lunghezza }
// u = metri lungo la parete da sinistra, y = metri da terra del livello
function suParete(P, w, h, u, y, mat, eps = 0.012, padre = sala) {
  const ux = P.n[1], uz = -P.n[0];
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat);
  m.position.set(P.o[0] + ux * u + P.n[0] * eps, Y(P.k) + y, P.o[1] + uz * u + P.n[1] * eps);
  m.rotation.y = Math.atan2(P.n[0], P.n[1]);
  m.userData.noRay = true; padre.add(m); return m;
}
// foto in bianco e nero sulla parete, con un filo grigio e la didascalia sotto
function fotoSuParete(P, ff, u0, u1, yc, boxH, padre = sala, chiaro = 0.95) {
  const gap = 0.45, boxW = (u1 - u0 - gap * (ff.length - 1)) / ff.length;
  let u = u0;
  for (const f of ff) {
    const ar = f.ar || 1.5; let w = Math.min(boxW, boxH * ar), h = w / ar; if (h > boxH) { h = boxH; w = h * ar; }
    const uc = u + boxW / 2;
    suParete(P, w + 0.06, h + 0.06, uc, yc, new THREE.MeshBasicMaterial({ color: 0xd9d7d2 }), 0.01, padre);
    suParete(P, w, h, uc, yc, new THREE.MeshBasicMaterial({ map: fotoTex(f.file), color: new THREE.Color(chiaro, chiaro, chiaro) }), 0.014, padre);
    if (f.dida) suParete(P, boxW, 0.26, uc, yc - h / 2 - 0.22, MT(1024, Math.round(1024 * 0.26 / boxW), (g, W, H) => {
      g.fillStyle = GRIGIO; g.font = '500 ' + Math.round(H * 0.5) + 'px "Barlow"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(f.dida, W / 2, H * 0.5);
    }, 0.95), 0.014, padre);
    u += boxW + gap;
  }
}
// ombra di contatto morbida (una sola trama)
let trOmbra = null;
function ombraContatto(lung, larg) {
  if (!trOmbra) {
    const N = 256, c = cnv(N, N), g = c.getContext('2d'), im = g.createImageData(N, N), d = im.data;
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const u = Math.abs((x + 0.5) / N * 2 - 1), v = Math.abs((y + 0.5) / N * 2 - 1);
      const du = Math.max(0, u - 0.55) / 0.45, dv = Math.max(0, v - 0.45) / 0.55, r = Math.min(1, Math.hypot(du, dv));
      const a = Math.pow(1 - liscio(r), 1.6) * (0.78 - 0.18 * Math.max(u, v));
      const i = (y * N + x) * 4; d[i] = d[i + 1] = d[i + 2] = 0; d[i + 3] = a * 255;
    }
    g.putImageData(im, 0, 0);
    trOmbra = new THREE.CanvasTexture(c);
  }
  const m = new THREE.Mesh(new THREE.PlaneGeometry(larg, lung), new THREE.MeshBasicMaterial({ map: trOmbra, transparent: true, depthWrite: false, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -2 }));
  m.rotation.x = -Math.PI / 2; m.position.y = 0.004; m.renderOrder = 1; m.userData.noRay = true;
  return m;
}
// alone di luce sul pavimento attorno alle pedane (la luce che esce da sotto la pedana)
let trAlone = null;
function alone(w, d, tondo, colore = 0xfff0d8, forza = 0.55) {
  if (!trAlone) {
    trAlone = {};
    for (const t of ['rett', 'tondo']) {
      const N = 256, c = cnv(N, N), g = c.getContext('2d'), im = g.createImageData(N, N), dd = im.data;
      for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
        const u = Math.abs((x + 0.5) / N * 2 - 1), v = Math.abs((y + 0.5) / N * 2 - 1);
        let r;
        if (t === 'tondo') r = Math.hypot(u, v); else { const du = Math.max(0, u - 0.72) / 0.28, dv = Math.max(0, v - 0.72) / 0.28; r = 0.72 + 0.28 * Math.min(1, Math.hypot(du, dv)); if (u < 0.72 && v < 0.72) r = 0.72; }
        const a = r < 0.72 ? 1 : Math.pow(1 - (r - 0.72) / 0.28, 2.2);
        const i = (y * N + x) * 4; dd[i] = dd[i + 1] = dd[i + 2] = 255; dd[i + 3] = clamp(a, 0, 1) * 255;
      }
      g.putImageData(im, 0, 0); trAlone[t] = new THREE.CanvasTexture(c);
    }
  }
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshBasicMaterial({ map: trAlone[tondo ? 'tondo' : 'rett'], color: new THREE.Color(colore).multiplyScalar(forza), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false }));
  m.rotation.x = -Math.PI / 2; m.renderOrder = 1; m.userData.noRay = true;
  return m;
}
// ------------------------------------------------------------------ livelli
const NL = DATI.livelli.length;
const Y = k => DATI.livelli[k];
const livelloDiY = y => 0;      // un solo piano: tutte le sale sono a quota 0
// la sala in cui si trova un punto (le sale sono rettangoli lungo x: [x0, x1, z0, z1])
const salaDi = (x, z) => { let b = 0, bd = 1e9; DATI.sale.forEach((s, k) => { const dx = Math.max(s[0] - x, 0, x - s[1]), dz = Math.max(s[2] - z, 0, z - s[3]), d = Math.hypot(dx, dz); if (d < bd - 1e-6) { bd = d; b = k; } }); return b; };
