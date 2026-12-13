<script type="module">
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

/*@DATI@*/
const SALE = DATI.sale_elenco;
const NOME_SALA = DATI.nome_sala;
const DX = DATI.ascensore.x;                      // la porta dell'ascensore è a x = DX
const DZ = DATI.ascensore.dz || 0;                // la cabina sta dentro la struttura di vetro, davanti al muro z = 18 (spostata di DZ)
const VANO_R = DATI.ascensore.vano || 1.85;       // vano di vetro rotondo davanti alla porta (cupola)
const ZUSCITA = DATI.zuscita;                     // dove ci si ferma uscendo dall'ascensore (fuori dal vano di vetro)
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
const camera = new THREE.PerspectiveCamera(60, innerWidth / innerHeight, 0.04, 2200);
camera.rotation.order = 'YXZ';
let sporco = true;

// ------------------------------------------------------------------ trame generate (cabina, scritte)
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

// ------------------------------------------------------------------ materiali
/*@SCATOLA@*/
const BP = {
  ...Object.fromEntries(SALE.map(k => [k, scatolaSala(k)])),
  cabina: { pos: new THREE.Vector3(DX, 1.3, 19.55 + DZ), min: new THREE.Vector3(DX - 1.05, 0, 18.4 + DZ), max: new THREE.Vector3(DX + 1.05, 2.5, 20.7 + DZ) }
};
const ENVPATCH = THREE.ShaderChunk.envmap_physical_pars_fragment.replace(
  'reflectVec = inverseTransformDirection( reflectVec, viewMatrix );',
  'reflectVec = inverseTransformDirection( reflectVec, viewMatrix );\n\t\t\treflectVec = bpCorr( reflectVec );');
// con la mappa di luce cotta, l'ambiente deve dare solo i riflessi (la luce diffusa è già nella mappa)
const SOLO_RIFLESSI = THREE.ShaderChunk.lights_fragment_maps.replace('iblIrradiance += getIBLIrradiance( geometryNormal );', '');
// e le luci "vere" (cabina, cielo) non toccano pavimento e pedane: la loro luce è già cotta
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
const matSala = { s1: [], s2: [], s3: [] }, matCabina = [];
function M(p, gruppo = 'cabina') { const m = new THREE.MeshStandardMaterial(p); (gruppo === 'cabina' ? matCabina : matSala[gruppo]).push(m); proietta(m, gruppo, gruppo !== 'cabina'); return m; }
const LUCE = parseFloat(parametri.get('luce') || '0') || DATI.luce.k; // forza della luce cotta

// ------------------------------------------------------------------ geometrie di comodo
const sala = new THREE.Group(), cabina = new THREE.Group(), portale = new THREE.Group(), esterno = new THREE.Group();
cabina.position.set(DX, 0, DZ); portale.position.set(DX, 0, DZ);
scene.add(sala, cabina, portale, esterno);
function scatola(w, h, d, mat, x, y, z, padre = sala) { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); padre.add(m); return m; }
function piano(w, h, mat, x, y, z, ry = 0, rx = 0, padre = sala) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat); m.position.set(x, y, z); m.rotation.set(rx, ry, 0, 'YXZ'); padre.add(m); return m; }
/*@COLORI@*/
let T = {};

// ------------------------------------------------------------------ caricamento con avanzamento
const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder);
const texLoader = new THREE.TextureLoader();
function caricaGLB(url, prog, mb) { return new Promise((ok, ko) => loader.load(url, ok, e => { if (!prog) return; if (e.total) prog(e.loaded / e.total); else if (mb) prog(Math.min(0.99, e.loaded / (mb * 1048576))); }, ko)); }
function caricaTex(url) { return new Promise((ok, ko) => texLoader.load(url, ok, undefined, ko)); }


// ------------------------------------------------------------------ le tre sale (geometria e luce cotte in Blender, una cottura per sala)
// Le pedane dello stesso tipo sono tutte uguali e la luce cotta non contiene le vetture. Su ogni posto c'è un "perno" sopra la pedana:
// lì si appoggiano la vettura (che gira in modalità osserva) con la sua ombra di contatto, oppure il pannello dei posti senza vettura.
const PERNI = {}, CLIC = [];
const GUADAGNO_BASE = parseFloat(parametri.get('muri') || '0') || 1.06; // pareti e soffitto un filo più chiari (interni bianchissimi)
const SALONE_PRONTO = { s1: false, s2: false, s3: false };
function trameResina() {
  // resina chiara colata: tinta unita appena mossa, ripetibile ogni 4 m, nessuna giunta
  const N = 512, c = cnv(N, N), g = c.getContext('2d'), im = g.createImageData(N, N), d = im.data;
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const n = vnoiseP(x / 64, y / 64, 21, 8) * 0.6 + vnoiseP(x / 16, y / 16, 22, 32) * 0.4;
    const v = 226 + (n - 0.5) * 9 + (Math.random() - 0.5) * 2, i = (y * N + x) * 4;
    d[i] = v; d[i + 1] = v; d[i + 2] = v - 1; d[i + 3] = 255;
  }
  g.putImageData(im, 0, 0);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1 / 4, 1 / 4); t.anisotropy = ANISO;
  return t;
}
/*@COSTRUISCI_SALONE@*/

// ombra di contatto morbida (una sola trama, uguale per tutte le vetture): non è cotta, gira con la vettura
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
  const m = new THREE.Mesh(new THREE.PlaneGeometry(larg, lung), new THREE.MeshBasicMaterial({ map: trOmbra, transparent: true, depthWrite: false, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -2 })); m.userData.ombra = true;
  m.rotation.x = -Math.PI / 2; m.position.y = 0.004; m.renderOrder = 1; m.userData.noRay = true;
  return m;
}

function a_capo(g, t, x, y, larg, riga) {
  const parole = t.split(' '); let r = '', n = 0;
  for (const p of parole) { const prova = r ? r + ' ' + p : p; if (g.measureText(prova).width > larg && r) { g.fillText(r, x, y + n * riga); n++; r = p; } else r = prova; }
  if (r) { g.fillText(r, x, y + n * riga); n++; }
  return y + n * riga;
}
// ------------------------------------------------------------------ scritte, pareti di foto in bianco e nero, leggii
const texFoto = {};
function fotoTex(file) { if (!texFoto[file]) { texFoto[file] = texLoader.load('./' + file, () => { sporco = true; }); texFoto[file].colorSpace = THREE.SRGBColorSpace; texFoto[file].anisotropy = ANISO; } return texFoto[file]; }
const lungh = pp => Math.hypot(pp.x1 - pp.x0, pp.z1 - pp.z0);
// piano "dipinto" su un pannello: u (lungo il pannello, da sinistra a destra per chi guarda) e y (altezza) in metri
function suPannello(pp, w, h, u, y, mat, eps = 0.012) {
  // pannello piano: u si misura da (x0,z0) verso (x1,z1), da sinistra a destra per chi guarda; n è la normale verso chi guarda
  const L = lungh(pp), ux = (pp.x1 - pp.x0) / L, uz = (pp.z1 - pp.z0) / L, n = pp.n;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat);
  m.position.set(pp.x0 + ux * u + n[0] * eps, y, pp.z0 + uz * u + n[1] * eps); m.rotation.y = Math.atan2(n[0], n[1]);
  m.userData.noRay = true; sala.add(m); return m;
}
const MT = (W, H, disegna, chiaro = 1) => new THREE.MeshBasicMaterial({ map: testo(W, H, disegna), color: new THREE.Color(chiaro, chiaro, chiaro), transparent: true, depthWrite: false, toneMapped: true });
const INCH = '#1b1b1b', GRIGIO = '#5b5850';
// foto in bianco e nero sulla parete bianca, con un filo grigio chiaro e la didascalia sotto
function fotoSuParete(pp, ff, u0, u1, yc, boxH) {
  const gap = 0.45, boxW = (u1 - u0 - gap * (ff.length - 1)) / ff.length;
  let u = u0;
  for (const f of ff) {
    const ar = f.ar || 1.5; let w = Math.min(boxW, boxH * ar), h = w / ar; if (h > boxH) { h = boxH; w = h * ar; }
    const uc = u + boxW / 2;
    suPannello(pp, w + 0.06, h + 0.06, uc, yc, new THREE.MeshBasicMaterial({ color: 0xd9d7d2 }), 0.01);
    suPannello(pp, w, h, uc, yc, new THREE.MeshBasicMaterial({ map: fotoTex(f.file), color: new THREE.Color(0.95, 0.95, 0.95) }), 0.014);
    suPannello(pp, boxW, 0.26, uc, yc - h / 2 - 0.22, MT(1024, Math.round(1024 * 0.26 / boxW), (g, W, H) => {
      g.fillStyle = GRIGIO; g.font = '500 ' + Math.round(H * 0.5) + 'px "Barlow"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(f.dida, W / 2, H * 0.5);
    }, 0.95), 0.014);
    u += boxW + gap;
  }
}
function pannelloDecennio(nome, c) {
  const pp = DATI.pannelli[nome]; if (!pp || !c) return;
  const L = lungh(pp), alto = pp.y1 - pp.y0;
  // fascia alta: l'anno grande in papaya e una riga di numeri veri
  suPannello(pp, L - 0.6, 0.95, L / 2, pp.y1 - 0.55, MT(2048, Math.round(2048 * 0.95 / (L - 0.6)), (g, W, H) => {
    g.textBaseline = 'alphabetic';
    const dec = c.dec || ''; g.fillStyle = PAPAYA; g.font = '700 ' + Math.round(H * 0.9) + 'px "Barlow Condensed"'; g.fillText(dec, 0, H * 0.86);
    const x = dec ? g.measureText(dec).width + H * 0.3 : 0;
    if (c.riga) { g.font = '500 ' + Math.round(H * 0.27) + 'px "Barlow"'; g.fillStyle = INCH; a_capo(g, c.riga, x, H * 0.44, W - x - 10, H * 0.32); }
  }, 0.97));
  const ff = c.foto || [];
  if (ff.length) fotoSuParete(pp, ff, 0.3, L - 0.3, pp.y0 + (alto - 1.05) / 2 + 0.2, alto - 1.3);
  else if (c.grande) {
    suPannello(pp, L - 0.8, alto - 1.5, L / 2, pp.y0 + (alto - 1.2) / 2, MT(2048, Math.round(2048 * (alto - 1.5) / (L - 0.8)), (g, W, H) => {
      g.fillStyle = INCH; g.font = '700 ' + Math.round(H * 0.42) + 'px "Barlow Condensed"'; g.fillText(c.grande, 0, H * 0.42);
      g.font = '500 ' + Math.round(H * 0.11) + 'px "Barlow"'; let y = H * 0.62;
      for (const r of c.righe || []) y = a_capo(g, r, 4, y, W - 8, H * 0.14);
    }, 0.97));
  }
}
// invito alla sala dopo (o ritorno alla sala prima), con la freccia papaya
function invito(pp, piccolo, grande, anni, testoLungo, avanti) {
  const L = lungh(pp), h = Math.min(4.2, pp.y1 - pp.y0);
  suPannello(pp, L - 0.4, h, L / 2, pp.y0 + h / 2 + 0.6, MT(1600, Math.round(1600 * h / (L - 0.4)), (g, W, H) => {
    g.fillStyle = GRIGIO; g.font = '600 ' + Math.round(H * 0.07) + 'px "Barlow Condensed"'; g.letterSpacing = Math.round(H * 0.012) + 'px'; g.fillText(piccolo, 20, H * 0.14); g.letterSpacing = '0px';
    g.fillStyle = INCH; g.font = '700 ' + Math.round(H * 0.26) + 'px "Barlow Condensed"'; g.fillText(grande, 16, H * 0.42);
    g.fillStyle = PAPAYA; g.font = '700 ' + Math.round(H * 0.15) + 'px "Barlow Condensed"'; g.fillText(anni, 20, H * 0.6);
    g.fillStyle = INCH; g.font = '500 ' + Math.round(H * 0.058) + 'px "Barlow"'; a_capo(g, testoLungo, 20, H * 0.72, W - 60, H * 0.075);
    g.fillStyle = PAPAYA; const y = H * 0.93, a = avanti ? 1 : -1, x0 = avanti ? W - 330 : 330;
    g.beginPath(); g.moveTo(x0, y - 18); g.lineTo(x0 + a * 180, y - 18); g.lineTo(x0 + a * 180, y - 52); g.lineTo(x0 + a * 290, y); g.lineTo(x0 + a * 180, y + 52); g.lineTo(x0 + a * 180, y + 18); g.lineTo(x0, y + 18); g.closePath(); g.fill();
  }), 0.012);
}
/*@LEGGII@*/

// pannello in piedi sulla pedana dei posti senza vettura (contenuti veri, presi dai dati del progetto)
function pannelloPosto(nome) {
  const p = DATI.posti[nome], v = POSTO[nome], P = PERNI[nome];
  const gr = new THREE.Group(); gr.rotation.y = Math.atan2(p.verso[0], p.verso[1]) - P.perno.rotation.y;
  const mBianco = new THREE.MeshBasicMaterial({ color: 0xdedcd6 });
  const mBase = new THREE.MeshStandardMaterial({ color: 0x2a2a2a, roughness: 0.4, metalness: 0.6 });
  const W = 2.0, Hh = 2.3, y0 = 0.14;
  const piede = new THREE.Mesh(new THREE.BoxGeometry(1.3, y0, 0.5), mBase); piede.position.y = y0 / 2; gr.add(piede);
  const lastra = new THREE.Mesh(new THREE.BoxGeometry(W, Hh, 0.08), mBianco); lastra.position.y = y0 + Hh / 2; gr.add(lastra);
  const fronte = new THREE.MeshBasicMaterial({ map: testo(1000, 1150, (g, Wc, Hc) => {
    g.fillStyle = '#fbfaf6'; g.fillRect(0, 0, Wc, Hc);
    g.fillStyle = PAPAYA; g.fillRect(0, 0, Wc, 22);
    g.fillStyle = PAPAYA; g.fillRect(70, 110, 12, 70);
    g.fillStyle = INCH; g.font = '600 46px "Barlow Condensed"'; g.letterSpacing = '9px'; g.fillText(v.etichetta.toUpperCase(), 100, 162); g.letterSpacing = '0px';
    v.disegna(g, Wc, Hc);
  }), color: new THREE.Color(0.95, 0.95, 0.95), toneMapped: true });
  for (const lato of (p.tipo === 'isola' ? [1, -1] : [1])) {   // sulle isole il pannello si legge dai due lati
    const faccia = new THREE.Mesh(new THREE.PlaneGeometry(W - 0.08, Hh - 0.08), fronte); faccia.position.set(0, y0 + Hh / 2, lato * 0.041); if (lato < 0) faccia.rotation.y = Math.PI; gr.add(faccia);
  }
  const ombra = ombraContatto(0.9, 1.9); ombra.material.opacity = 0.8; gr.add(ombra);
  gr.traverse(o => { if (o.isMesh) o.userData.noRay = true; });
  P.giro.add(gr);
  INFO[nome] = { lung: 1.6, alt: y0 + Hh, larg: W };
}

// ------------------------------------------------------------------ cabina dell'ascensore (dalla v4)
const displays = [];
function creaDisplay() {
  const c = cnv(256, 128), g = c.getContext('2d'), t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const d = { c, g, t, piano: '0', freccia: false };
  d.disegna = () => {
    g.fillStyle = '#050505'; g.fillRect(0, 0, 256, 128);
    g.fillStyle = '#ff2a2a'; g.font = '700 96px "Barlow Condensed"'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText(d.piano.replace('-', '−'), 150, 70);
    if (d.freccia) { g.beginPath(); g.moveTo(46, 50); g.lineTo(86, 50); g.lineTo(66, 82); g.closePath(); g.fill(); }
    t.needsUpdate = true;
  };
  d.disegna(); displays.push(d);
  return new THREE.MeshBasicMaterial({ map: t, color: new THREE.Color(1.6, 1.6, 1.6) });
}
function impostaPiano(p, freccia) { for (const d of displays) { if (d.piano !== p || d.freccia !== freccia) { d.piano = p; d.freccia = freccia; d.disegna(); } } sporco = true; }

function portaleSala() {
  const mAcc = M({ color: 0xd9dce0, map: T.spazz.map, roughness: 0.35, metalness: 1 });
  // cornice in acciaio attorno alla porta e spalle del vano
  scatola(0.08, 2.42, 0.06, mAcc, -0.64, 1.21, 17.98, portale); scatola(0.08, 2.42, 0.06, mAcc, 0.64, 1.21, 17.98, portale);
  scatola(1.36, 0.08, 0.06, mAcc, 0, 2.38, 17.98, portale);
  const mVano = M({ color: 0x8f9296, map: T.spazz.map, roughness: 0.4, metalness: 1 });
  scatola(0.04, 2.34, 0.42, mVano, -0.62, 1.17, 18.2, portale); scatola(0.04, 2.34, 0.42, mVano, 0.62, 1.17, 18.2, portale);
  scatola(1.28, 0.04, 0.42, mVano, 0, 2.36, 18.2, portale);
  scatola(1.24, 0.02, 0.42, M({ color: 0x9a9da2, roughness: 0.3, metalness: 1 }), 0, 0.01, 18.2, portale);
  const disp = piano(0.36, 0.18, creaDisplay(), 0, 2.72, 17.972, Math.PI, 0, portale); disp.userData.noRay = true;
  scatola(0.42, 0.24, 0.02, new THREE.MeshBasicMaterial({ color: 0x111111 }), 0, 2.72, 17.99, portale);
  const scr = testo(512, 96, g => { g.font = '600 56px "Barlow Condensed"'; g.letterSpacing = '12px'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#8a857b'; g.fillText('ASCENSORE', 262, 50); });
  piano(1.0, 0.19, new THREE.MeshBasicMaterial({ map: scr, transparent: true, depthWrite: false }), 0, 3.0, 17.99, Math.PI, 0, portale).userData.noRay = true;
}

let porte = [], bottoni = {};
function costruisciCabina() {
  const mAcc = M({ color: 0xcfd3d8, map: T.spazz.map, roughnessMap: T.spazz.rough, roughness: 1.45, metalness: 1 });
  const mScuro = M({ color: 0x0b0b0c, roughness: 0.5 });
  const mPav = M({ map: T.granito, roughness: 0.45, color: 0xffffff });
  T.granito.repeat.set(1 / 0.6, 1 / 0.6);
  const mSpecchio = M({ color: 0x8c9096, roughness: 0.06, metalness: 1 });
  const mBianco = M({ color: 0xeeebe4, roughness: 0.8 });
  const c = cabina;
  const fondo = new THREE.Mesh(new THREE.BoxGeometry(2.3, 0.1, 2.5), mPav); fondo.position.set(0, -0.05, 19.55); c.add(fondo);
  { const uv = fondo.geometry.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 2.3 / 0.6, uv.getY(i) * 2.5 / 0.6); }
  scatola(2.3, 0.1, 2.5, mBianco, 0, 2.55, 19.55, c);
  scatola(0.1, 2.6, 2.5, mScuro, -1.1, 1.3, 19.55, c);
  scatola(0.1, 2.6, 2.5, mScuro, 1.1, 1.3, 19.55, c);
  scatola(2.3, 2.6, 0.1, mScuro, 0, 1.3, 20.75, c);
  const mLam = M({ color: 0x9d9890, map: T.spazz.map, roughness: 0.42, metalness: 0.0 });
  const pann = (w, h, x, y, z, rx, mat = mAcc) => { const g = new THREE.BoxGeometry(rx ? 0.02 : w, h, rx ? w : 0.02); const m = new THREE.Mesh(g, mat); m.position.set(x, y, z); c.add(m); return m; };
  for (const lato of [-1, 1]) { let zz = 18.4; for (const L of [0.72, 0.72, 0.72]) { pann(L - 0.012, 2.36, lato * 1.04, 1.24, zz + L / 2, true, mLam); zz += L; } }
  pann(2.06, 1.04, 0, 0.56, 20.69);
  const sp = new THREE.Mesh(new THREE.BoxGeometry(1.7, 1.2, 0.02), mSpecchio); sp.position.set(0, 1.7, 20.69); c.add(sp);
  pann(0.17, 1.24, -0.94, 1.7, 20.69); pann(0.17, 1.24, 0.94, 1.7, 20.69);
  const plafone = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 1.8), new THREE.MeshBasicMaterial({ color: new THREE.Color(0xfff3e2).multiplyScalar(4) })); plafone.rotation.x = Math.PI / 2; plafone.position.set(0, 2.497, 19.6); c.add(plafone);
  scatola(1.7, 0.01, 1.9, mScuro, 0, 2.499, 19.6, c);
  const mCorr = M({ color: 0xe4e6ea, roughness: 0.18, metalness: 1 });
  const corr = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 1.8, 16), mCorr); corr.rotation.z = Math.PI / 2; corr.position.set(0, 0.92, 20.6); c.add(corr);
  const corr2 = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 1.7, 16), mCorr); corr2.rotation.x = Math.PI / 2; corr2.position.set(-0.96, 0.92, 19.6); c.add(corr2);
  for (const p of [[-0.8, 20.65], [0.8, 20.65]]) { const s = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.07, 8), mCorr); s.rotation.x = Math.PI / 2; s.position.set(p[0], 0.92, p[1]); c.add(s); }
  for (const zz of [18.95, 20.25]) { const s = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.07, 8), mCorr); s.rotation.z = Math.PI / 2; s.position.set(-1.0, 0.92, zz); c.add(s); }
  pann(0.42, 2.36, -0.84, 1.24, 18.41); pann(0.42, 2.36, 0.84, 1.24, 18.41);
  pann(2.06, 0.12, 0, 2.44, 18.41);
  scatola(0.4, 0.13, 0.012, mScuro, 0, 2.43, 18.43, c);
  const di = piano(0.24, 0.12, creaDisplay(), 0, 2.43, 18.437, 0, 0, c); di.userData.noRay = true;
  for (const s of [-1, 1]) {
    const p = new THREE.Mesh(new THREE.BoxGeometry(0.62, 2.3, 0.04), mAcc); p.position.set(s * 0.3, 1.15, 18.2); c.add(p);
    const bordo = new THREE.Mesh(new THREE.BoxGeometry(0.012, 2.3, 0.045), mScuro); bordo.position.set(-s * 0.305, 0, 0); p.add(bordo);
    porte.push({ m: p, s });
  }
  // pulsantiera (parete destra, vicino alla porta)
  T.mTasto = M({ color: 0x141518, roughness: 0.22, metalness: 0.1 });
  const px = 1.028, pz = 18.86;
  const placca = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.92, 0.36), M({ color: 0x18191b, roughness: 0.25, metalness: 0.2 })); placca.position.set(px, 1.25, pz); c.add(placca);
  const bordoPl = new THREE.Mesh(new THREE.BoxGeometry(0.008, 0.94, 0.38), mAcc); bordoPl.position.set(px + 0.004, 1.25, pz); c.add(bordoPl);
  const dsp = piano(0.24, 0.12, creaDisplay(), px - 0.0075, 1.56, pz, -Math.PI / 2, 0, c); dsp.userData.noRay = true;
  const titolo = testo(512, 128, g => { g.font = '600 44px "Barlow Condensed"'; g.letterSpacing = '8px'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#bdb8ae'; g.fillText('SCEGLI IL PIANO', 260, 64); });
  piano(0.26, 0.065, new THREE.MeshBasicMaterial({ map: titolo, transparent: true, depthWrite: false }), px - 0.0075, 1.43, pz, -Math.PI / 2, 0, c);
  const tasto = (nome, sotto, y) => {
    const g = new THREE.Group(); g.position.set(px - 0.008, y, pz); g.rotation.y = -Math.PI / 2; c.add(g);
    const corpo = new THREE.Mesh(new RoundedBoxGeometry(0.27, 0.095, 0.016, 3, 0.006), T.mTasto); corpo.position.z = 0.008; g.add(corpo);
    const alone = new THREE.Mesh(new RoundedBoxGeometry(0.29, 0.115, 0.004, 3, 0.012), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.5, 0.5, 0.52) })); alone.position.z = 0.002; g.add(alone);
    const tt = testo(540, 190, gg => { gg.font = '700 96px "Barlow Condensed"'; gg.letterSpacing = '10px'; gg.textAlign = 'center'; gg.textBaseline = 'middle'; gg.fillStyle = '#f4f1ea'; gg.fillText(nome, 275, 80); gg.font = '500 38px "Barlow"'; gg.letterSpacing = '2px'; gg.fillStyle = '#a8a49b'; gg.fillText(sotto, 270, 152); });
    const fronte = new THREE.Mesh(new THREE.PlaneGeometry(0.27, 0.095), new THREE.MeshBasicMaterial({ map: tt, transparent: true, depthWrite: false })); fronte.position.z = 0.0165; g.add(fronte);
    const area = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.3), new THREE.MeshBasicMaterial({ visible: false })); area.position.z = 0.02; g.add(area);
    const b = { g, corpo, alone, fronte, area, nome: nome.toLowerCase() };
    area.userData.bottone = b.nome; corpo.userData.bottone = b.nome; fronte.userData.bottone = b.nome;
    bottoni[b.nome] = b; return b;
  };
  tasto('MUSEO', 'Sala delle vetture', 1.22);
  const nota = testo(512, 96, g => { g.font = 'italic 34px "Source Serif 4"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#8f8a80'; g.fillText('Archivio Tutto F1', 256, 48); });
  piano(0.2, 0.0375, new THREE.MeshBasicMaterial({ map: nota, transparent: true, depthWrite: false }), px - 0.0075, 0.86, pz, -Math.PI / 2, 0, c);
  // luce della cabina (cono stretto: illumina la cabina, appena un filo di luce esce dalla porta)
  const l = new THREE.SpotLight(0xfff1df, 34, 0, 0.85, 0.9, 2); l.position.set(0, 2.45, 19.6); l.target.position.set(0, 0, 19.6); c.add(l, l.target);
  const l2 = new THREE.PointLight(0xfff1df, 2.2, 2.4, 2); l2.position.set(0, 1.4, 20.45); c.add(l2);
}
function accendiBottone(nome, on) {
  const b = bottoni[nome]; if (!b) return;
  b.alone.material.color.set(on ? new THREE.Color(ACCENTO).multiplyScalar(1.5) : new THREE.Color(0.5, 0.5, 0.52));
  b.corpo.position.z = on ? 0.005 : 0.008; b.fronte.position.z = on ? 0.0135 : 0.0165;
  sporco = true;
}
let portaAperta = 0;
function impostaPorte(k) { for (const p of porte) p.m.position.x = p.s * (0.3 + 0.64 * k); portaAperta = k; sporco = true; }
/*@MUSEO@*/
for (const nome of ORDINE) {
  const r = COLLEZIONE.find(c => c.posto === nome); if (!r) continue;
  const s = Object.assign({ id: nome, ped: nome, posto: nome }, r.scheda);
  const p = DATI.posti[nome];
  // da dove guardarla: dal corridoio, un po' verso l'inizio della sala (le isole dal lato da cui si arriva)
  s.dir = p.verso.slice();
  s.salone = p.salone;
  if (r.glb) { s.tipo = 'auto'; s.file = './auto_' + r.glb + '.glb'; s.mb = (DATI.mb && DATI.mb[r.glb]) || r.mb || 2; s.giro = (DATI.giro && DATI.giro[r.glb] !== undefined) ? DATI.giro[r.glb] : (r.giro || 0); s.scala = (DATI.scala && DATI.scala[r.glb]) || r.scala || 1; s.lung = DATI.lung && DATI.lung[r.glb]; s.id = r.glb; s.mod = MOD[r.glb]; }
  else { s.tipo = 'pannello'; s.pannello = r.pannello; }
  POSTO[nome] = s; SCHEDE.push(s);
}
const AUTO = {}, INFO = {};
for (const nome of Object.keys(DATI.posti)) INFO[nome] = { lung: 4.5, alt: 1.05, larg: 2.0 };


// ------------------------------------------------------------------ caricamento progressivo: prima la sala in cui si è (vetture vicine prima), poi le altre
// La Sala 1 e le sue vetture arrivano subito, dalla più vicina all'ascensore; le sale 2 e 3 (la sala è leggera) arrivano subito dopo,
// le loro vetture quando ci si avvicina al varco o quando la visita guidata ci porta. Le vetture di una sala lontana si tolgono dalla
// memoria (sul telefono la memoria conta). Avanzamento sempre visibile, messaggio chiaro se un file non arriva.
const STATO_AUTO = {};   // posto -> 'attesa' | 'arriva' | 'ok' | 'errore'
let vettureArrivate = 0;
const NUM_AUTO = SCHEDE.filter(s => s.tipo === 'auto').length;
const coda = { lavoro: null, errori: [] }, GEN = {};
/*@SALONEDI@*/
// il muso: l'ala posteriore è la parte più alta in fondo alla vettura; il muso deve guardare verso -z del perno (l'inizio della sala)
function versoMuso(orient, L) {
  orient.updateMatrixWorld(true);
  const inv = new THREE.Matrix4().copy(orient.matrixWorld).invert(), v = new THREE.Vector3(); let hp = 0, hm = 0;
  orient.traverse(o => {
    if (!o.isMesh || !o.geometry.attributes.position) return;
    const pa = o.geometry.attributes.position, m = new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld), passo = Math.max(1, Math.floor(pa.count / 4000));
    for (let i = 0; i < pa.count; i += passo) { v.fromBufferAttribute(pa, i).applyMatrix4(m); if (v.z > L / 4) hp = Math.max(hp, v.y); else if (v.z < -L / 4) hm = Math.max(hm, v.y); }
  });
  return hp > hm ? 0 : Math.PI;   // se l'ala posteriore è a +z il muso è già a -z
}
async function caricaAuto(s, mostra) {
  STATO_AUTO[s.ped] = 'arriva'; const gen = GEN[s.ped] = (GEN[s.ped] || 0) + 1;
  try {
    const g = await caricaGLB(s.file, k => mostra && mostra(k), s.mb);
    if (STATO_AUTO[s.ped] !== 'arriva' || GEN[s.ped] !== gen) return;   // nel frattempo la sala è stata scaricata
    const root = g.scene, P = PERNI[s.ped];
    root.traverse(o => { if (o.isMesh) { o.frustumCulled = true; if (o.material) o.material.envMapIntensity = 1.0; } });
    vernice(root);
    root.scale.setScalar(s.scala || 1);
    root.updateMatrixWorld(true);
    let box = new THREE.Box3().setFromObject(root), dim = box.getSize(new THREE.Vector3());
    if (s.lung) { root.scale.multiplyScalar(s.lung / Math.max(dim.x, dim.z)); root.updateMatrixWorld(true); box = new THREE.Box3().setFromObject(root); dim = box.getSize(new THREE.Vector3()); }
    const c = box.getCenter(new THREE.Vector3());
    root.position.set(-c.x, -box.min.y, -c.z);
    const orient = new THREE.Group(); orient.add(root);
    orient.rotation.y = (dim.x > dim.z ? Math.PI / 2 : 0);   // lunghezza lungo l'asse z del perno (che segue l'arco): di profilo
    orient.rotation.y += versoMuso(orient, Math.max(dim.x, dim.z)) + s.giro;   // muso verso l'inizio della sala (verso chi arriva)
    const L = Math.max(dim.x, dim.z), Wd = Math.min(dim.x, dim.z);
    P.giro.add(ombraContatto(L + 0.55, Wd + 0.45));
    if (DATI.posti[s.ped].tipo === 'isola') P.giro.rotation.y = P.ang = -0.6;   // sulle isole: di tre quarti verso chi arriva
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
// carica tutte le vetture di una sala, dalla più vicina al visitatore
async function caricaSalone(k) {
  if (!SALONE_PRONTO[k]) await costruisciSalone(k);
  const da = () => SCHEDE.filter(s => s.tipo === 'auto' && s.salone === k && !STATO_AUTO[s.ped]);
  const tot = SCHEDE.filter(s => s.tipo === 'auto' && s.salone === k).reduce((a, s) => a + s.mb, 0);
  let fatto = SCHEDE.filter(s => s.tipo === 'auto' && s.salone === k && STATO_AUTO[s.ped]).reduce((a, s) => a + s.mb, 0);
  const nomeS = 'della ' + NOME_SALA[k].split(' · ')[0].replace('Sala', 'sala');
  let resto;
  while ((resto = da()).length) {
    if (coda[k + 'Annulla']) break;
    const p = posaAttuale().p;
    resto.sort((a, b) => Math.hypot(DATI.posti[a.ped].x - p.x, DATI.posti[a.ped].z - p.z) - Math.hypot(DATI.posti[b.ped].x - p.x, DATI.posti[b.ped].z - p.z));
    const s = resto[0];
    const mostra = q => piccola('Arrivano le vetture ' + nomeS + '… ' + Math.min(99, Math.round((fatto + q * s.mb) / tot * 100)) + '%  ·  ' + vettureArrivate + ' di ' + NUM_AUTO);
    mostra(0);
    await caricaAuto(s, mostra);
    fatto += s.mb;
  }
  if (coda[k + 'Annulla']) return;
  renderer.compile(scene, camera);
  aggiornaRiflessi(k);   // i riflessi della sala ora comprendono anche le vetture
  if (coda.errori.length) piccola(coda.errori.join(', ') + (coda.errori.length > 1 ? ' non sono arrivate' : ' non è arrivata') + ': controlla la connessione e ricarica la pagina', true);
  else { piccola(NOME_SALA[k].split(' · ')[0] + ': tutte le vetture sono arrivate'); setTimeout(() => piccola(''), 2500); }
}
function chiediSalone(k) {
  if (coda[k]) return coda[k];
  coda[k + 'Carica'] = true; coda[k + 'Annulla'] = false;
  const pr = coda[k] = caricaSalone(k).then(() => {
    if (coda[k] !== pr) return;   // nel frattempo la sala è stata scaricata
    coda[k + 'Carica'] = false; window['vettureCaricate' + k.toUpperCase()] = true;
    if (SALE.every(x => SALONE_PRONTO[x]) && vettureArrivate + coda.errori.length >= NUM_AUTO) window.vettureCaricate = true;
  });
  return pr;
}
// ogni mezzo secondo: avvicinandosi a un varco arrivano le vetture della sala accanto; le vetture di una sala lontana
// si tolgono dalla memoria (restano al massimo le vetture di due sale). Se si torna indietro, il browser ha già i file
// e le vetture ricompaiono in pochi istanti.
let ultimoControllo = 0, salaAttuale = 's1';
function scaricaSalone(k) {
  coda[k + 'Annulla'] = true;
  for (const s of SCHEDE) {
    if (s.tipo !== 'auto' || s.salone !== k) continue;
    if (STATO_AUTO[s.ped] === 'arriva') { delete STATO_AUTO[s.ped]; GEN[s.ped] = (GEN[s.ped] || 0) + 1; continue; }
    if (STATO_AUTO[s.ped] !== 'ok') continue;
    const P = PERNI[s.ped];
    for (const o of [...P.giro.children]) {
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
  coda[k] = null; coda[k + 'Carica'] = false; window['vettureCaricate' + k.toUpperCase()] = false; window.vettureCaricate = false; sporco = true;
  console.log('Vetture della ' + k + ' tolte dalla memoria');
}
/*@VICINANZA@*/
function piccola(t, errore) { const p = $('piccola'); if (!t) { p.style.opacity = 0; return; } p.textContent = t; p.classList.toggle('errore', !!errore); p.style.opacity = 1; }


// ------------------------------------------------------------------ riflessi (catturati per sala, dopo la luce; il lago riflette solo il paesaggio)
const pmrem = new THREE.PMREMGenerator(renderer);
function cattura(p, dim, solo) {
  const crt = new THREE.WebGLCubeRenderTarget(dim, { type: THREE.HalfFloatType });
  const cc = new THREE.CubeCamera(0.05, 1000, crt); cc.position.copy(p); scene.add(cc);
  const nascosti = [];
  if (solo) for (const o of scene.children) if (o !== solo && o !== cc && o.visible) { o.visible = false; nascosti.push(o); }
  cc.update(renderer, scene); scene.remove(cc);
  for (const o of nascosti) o.visible = true;
  const pm = pmrem.fromCubemap(crt.texture); crt.dispose();
  return pm.texture;
}
const envSala = {};
let envCab = null, envLago = null;
function aggiornaRiflessi(k) {
  const dim = mobile ? 256 : 512;
  const vecchio = envSala[k];
  envSala[k] = cattura(BP[k].pos, dim);
  for (const m of matSala[k]) { m.envMap = envSala[k]; m.needsUpdate = true; }
  if (k === salaAttuale) scene.environment = envSala[k];
  if (vecchio) vecchio.dispose();
  sporco = true;
}


// ------------------------------------------------------------------ inquadratura (la scheda aperta sposta il centro della vista nella parte libera)
const off = { x: 0, y: 0, tx: 0, ty: 0 };
let liberaX = 1, liberaY = 1;
function dimensiona() {
  const w = innerWidth, h = innerHeight, a = w / h;
  camera.aspect = a;
  camera.fov = a < 0.8 ? 66 : (a < 1.2 ? 60 : 52);
  applicaOffset();
  renderer.setPixelRatio(pr); renderer.setSize(w, h, false); ridimensionaQualita();
  sporco = true;
}
function applicaOffset() {
  const w = innerWidth, h = innerHeight;
  if (off.x > 0.002 || off.y > 0.002) camera.setViewOffset(w, h, w * off.x, h * off.y, w, h); else camera.clearViewOffset();
  camera.updateProjectionMatrix();
}
function misuraInfo() {
  const el = $('info');
  if (!el.classList.contains('vis')) { off.tx = off.ty = 0; liberaX = liberaY = 1; return; }
  const r = el.getBoundingClientRect(), alto = el.offsetHeight;
  if (r.left > innerWidth * 0.3) { const c = clamp((innerWidth - r.left + 8) / innerWidth, 0, 0.6); off.tx = c * 0.5; off.ty = 0; liberaX = 1 - c; liberaY = 1; }
  else { const c = clamp((alto + 16) / innerHeight, 0, 0.6); off.ty = c * 0.5; off.tx = 0; liberaY = 1 - c; liberaX = 1; }
}
addEventListener('resize', () => { dimensiona(); misuraInfo(); if (oss) { oss.lim = limiteD(oss.az, oss.s.ped); } sporco = true; });


// ------------------------------------------------------------------ stato e movimento
const OCCHI = 1.65;
let stato = 'carica', yaw = 0, pitch = 0;
const pos = new THREE.Vector3(DX + 0.12, OCCHI, 19.35 + DZ);
const PANNELLO = new THREE.Vector3(DX + 1.02, 1.22, 18.86 + DZ);
const scossa = new THREE.Vector3();
let anim = null, volo = null, oss = null, guida = null;
const salvato = { pos: new THREE.Vector3(DX, OCCHI, ZUSCITA), yaw: 0, pitch: 0, ok: false };
function guardaVerso(p, da = pos) { const dx = p.x - da.x, dy = p.y - da.y, dz = p.z - da.z; return { yaw: Math.atan2(-dx, -dz), pitch: Math.atan2(dy, Math.hypot(dx, dz)) }; }
const AUTOS = SCHEDE.filter(s => s.posto); // tutti i posti: vetture e pannelli

// pareti curve, muri tra le sale con i varchi, pedane, leggii, vano di vetro dell'ascensore: il visitatore è un cerchio di 30 cm
const RAGGIO = 0.3, VW = DATI.varco[0] / 2;
// bordo di una pedana: distanza con segno (negativa dentro); rettangoli girati lungo l'arco, isole rotonde
function bordoPedana(nome, x, z) {
  const p = DATI.posti[nome];
  if (p.forma === 'cerchio') return Math.hypot(x - p.x, z - p.z) - p.r;
  const c = Math.cos(p.rot), s = Math.sin(p.rot), dx = x - p.x, dz = z - p.z;
  const lx = dx * c - dz * s, lz = dx * s + dz * c, ax = Math.abs(lx) - p.d / 2, az = Math.abs(lz) - p.w / 2;
  return Math.hypot(Math.max(ax, 0), Math.max(az, 0)) + Math.min(Math.max(ax, az), 0);
}
const OST = [...Object.values(DATI.posti).map(p => [p.leggio[0], p.leggio[1], 0.32 + RAGGIO]), ...(DATI.ostacoli || []).map(([x, z, r]) => [x, z, r + RAGGIO])];
const MARGINE_PED = RAGGIO + 0.12;
// spinge fuori dalla pedana un punto che ci è entrato (con il margine)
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
/*@MOVIMENTO@*/
// il punto libero più vicino (per uscire dalla visita guidata in un posto valido)
function puntoLibero(p) {
  const q = p.clone(); q.y = OCCHI;
  if (sistema(q)) return q;
  for (let r = 0.5; r < 10; r += 0.5) for (let a = 0; a < 6.28; a += 0.4) { const t = new THREE.Vector3(p.x + Math.sin(a) * r, OCCHI, p.z + Math.cos(a) * r); if (dentroSala(t) && !inOstacolo(t)) return t; }
  return new THREE.Vector3(DX, OCCHI, ZUSCITA);
}

// ------------------------------------------------------------------ ingresso: cabina, discesa, uscita
function nascondiTutto() {
  $('joy').hidden = true; $('btnGuida').hidden = true; $('btnTorna').hidden = true;
  $('info').classList.remove('vis', 'aperta', 'conGuida'); misuraInfo();
  mostraEtichetta(null);
}
function inCabina() {
  pos.set(DX + 0.12, OCCHI, 19.35 + DZ);
  const v = guardaVerso(PANNELLO); yaw = v.yaw; pitch = v.pitch;
  impostaPorte(0); impostaPiano('0', false); accendiBottone('museo', false);
  stato = 'pannello'; volo = null; oss = null; guida = null; salvato.ok = false;
  nascondiTutto(); $('btnAscensore').hidden = true;
  dimensiona();
  sugg('Tocca «MUSEO» sulla pulsantiera per scendere');
  sporco = true;
}
function premi() {
  if (stato !== 'pannello') return;
  stato = 'discesa'; accendiBottone('museo', true); suono.bip(); nascondiSugg();
  anim = { t: 0, yaw0: yaw, pitch0: pitch };
}
function entraLibero(primaVolta) {
  stato = 'libero'; volo = null; oss = null; guida = null;
  $('info').classList.remove('vis', 'aperta', 'conGuida'); misuraInfo();
  $('joy').hidden = false; $('btnGuida').hidden = false; $('btnTorna').hidden = true; $('btnAscensore').hidden = false;
  canvas.style.cursor = 'grab';
  if (primaVolta) sugg(mobile ? 'Muovi il cerchio in basso per camminare · trascina il dito per guardarti intorno' : 'W A S D o frecce per camminare · trascina col mouse per guardarti intorno', 6500);
  sporco = true;
}

// ------------------------------------------------------------------ voli della telecamera (tra un punto e l'altro, girando attorno alle pedane e passando dai varchi)
/*@PERCORSO@*/
function posaAttuale() {
  if (stato === 'osserva' && oss) { const p = posOsserva(); const g = guardaVerso(oss.T, p); return { p, yaw: g.yaw, pitch: g.pitch }; }
  return { p: pos.clone(), yaw, pitch };
}
// vola fino alla posa "a" (p, yaw, pitch) e poi chiama "poi"
function vola(a, poi) {
  const da = posaAttuale();
  const curva = percorso(da.p, a.p), L = curva.getLength();
  volo = { curva, t: 0, dur: clamp(0.9 + L * 0.11, 1.0, 4.5), da, a, poi };
  stato = 'volo'; mostraEtichetta(null); $('joy').hidden = true; $('btnGuida').hidden = true;
}

// ------------------------------------------------------------------ modalità «osserva»
const Q = new THREE.Vector3();
function posOsserva(o = oss, d) {
  d = d ?? dEff(o); const c = Math.cos(o.el);
  return Q.set(o.T.x + Math.sin(o.az) * c * d, o.T.y + Math.sin(o.el) * d, o.T.z + Math.cos(o.az) * c * d).clone();
}
// distanza massima prima di toccare una parete, un muro o un'altra pedana
/*@LIMITED@*/
// distanza minima: dipende da come è girata la vettura (il muso è più lungo del fianco)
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
  const meta = 0.5 * v.lung + 0.45;
  return Math.max(meta / th, 1.4 / tv);
}
const lontano = o => Math.min(Math.max(o.fit * 1.45, 7.5), o.lim); // la vettura intera, con la pedana
function dMax(o = oss) { return Math.max(dMin(o) + 0.3, lontano(o)); }
function dEff(o = oss) { return clamp(o.d, dMin(o), Math.max(dMin(o), lontano(o))); }

function entraOsserva(s, daGuida) {
  if (STATO_AUTO[s.ped] !== 'ok') { chiediSalone(s.salone); if (STATO_AUTO[s.ped] !== 'errore') piccola('Arriva la ' + s.modello + '…'); }
  if (stato === 'libero') { salvato.pos.copy(pos); salvato.yaw = yaw; salvato.pitch = pitch; salvato.ok = true; }
  const da = posaAttuale().p;
  const p = DATI.posti[s.ped];
  const T = new THREE.Vector3(p.x, p.h + 0.5, p.z);
  const cand = [];
  if (!daGuida) cand.push(Math.atan2(da.x - p.x, da.z - p.z));
  cand.push(Math.atan2(s.dir[0], s.dir[1]));
  // sulle isole ci vuole più spazio libero davanti (si guarda la vettura intera sopra le altre pedane): si provano anche altre direzioni
  const serve = p.tipo !== 'isola' ? 5.2 : 8.0;
  if (p.tipo === 'isola') { const a0 = cand[0]; for (let k = 1; k <= 8; k++) for (const sg of [1, -1]) cand.push(a0 + sg * k * Math.PI / 8); }
  let az = cand[0], best = -1;
  for (const a of cand) { const l = limiteD(a, s.ped); if (l >= serve) { az = a; best = l; break; } if (l > best) { best = l; az = a; } }
  const o = { s, T, az, el: 0.2, d: 0, fit: 0, lim: limiteD(az, s.ped) };
  o.fit = dFit(o); o.d = Math.min(Math.max(o.fit * 1.25, 6.0), o.lim);
  if (guida === null) $('info').classList.remove('conGuida');
  mostraInfo(s);
  const fine = posOsserva(o, dEff(o)), g = guardaVerso(T, fine);
  vola({ p: fine, yaw: g.yaw, pitch: g.pitch }, () => {
    oss = o; stato = 'osserva'; $('btnTorna').hidden = false; canvas.style.cursor = 'grab';
    if (!suggOsserva) { suggOsserva = true; sugg(mobile ? 'Trascina per girarla · due dita per lo zoom' : 'Trascina per girarla · rotella per lo zoom', 5000); }
  });
  oss = null;
  $('tornaTesto').textContent = guida !== null ? 'Esci dalla visita' : 'Torna al museo';
}
let suggOsserva = false;
// posti senza vettura: ci si mette davanti al pannello, nel corridoio, e si apre la scheda
function guardaPannello(s, daGuida) {
  if (stato === 'libero') { salvato.pos.copy(pos); salvato.yaw = yaw; salvato.pitch = pitch; salvato.ok = true; }
  const p = DATI.posti[s.posto];
  const T = new THREE.Vector3(p.x, p.h + 1.35, p.z);
  const dd = (p.forma === 'rett' ? p.d / 2 : p.r) + 3.0;
  const dove = new THREE.Vector3(p.x + p.verso[0] * dd, OCCHI, p.z + p.verso[1] * dd);
  if (!daGuida) $('info').classList.remove('conGuida');
  mostraInfo(s);
  const g = guardaVerso(T, dove);
  vola({ p: dove, yaw: g.yaw, pitch: g.pitch }, () => { pos.copy(dove); yaw = g.yaw; pitch = g.pitch; stato = 'giro'; $('btnTorna').hidden = false; });
  oss = null;
  $('tornaTesto').textContent = guida !== null ? 'Esci dalla visita' : 'Torna al museo';
}
function tornaAlMuseo() {
  $('info').classList.remove('aperta', 'conGuida', 'vis'); misuraInfo();
  $('btnTorna').hidden = true; nascondiSugg();
  guida = null;
  const p = salvato.ok ? salvato.pos.clone() : puntoLibero(posaAttuale().p);
  const y = salvato.ok ? salvato.yaw : posaAttuale().yaw, pi = salvato.ok ? salvato.pitch : 0;
  vola({ p, yaw: y, pitch: pi }, () => { pos.copy(p); yaw = y; pitch = pi; entraLibero(false); });
  oss = null;
}

// ------------------------------------------------------------------ visita guidata (opzione secondaria)
function vaiGuida(i) {
  if (guida === null && stato === 'libero') { salvato.pos.copy(pos); salvato.yaw = yaw; salvato.pitch = pitch; salvato.ok = true; }
  guida = (i + SCHEDE.length) % SCHEDE.length;
  const s = SCHEDE[guida];
  $('info').classList.add('conGuida');
  $('punti').innerHTML = SCHEDE.length > 12 ? '<span class="barra"><i style="width:' + Math.round((guida + 1) / SCHEDE.length * 100) + '%"></i></span>' : SCHEDE.map((_, k) => '<i' + (k === guida ? ' class="on"' : '') + '></i>').join('');
  if (s.salone && SALONE_PRONTO[s.salone]) chiediSalone(s.salone);
  $('tappaNome').textContent = 'Visita guidata · ' + (guida + 1) + ' di ' + SCHEDE.length;
  $('btnTorna').hidden = false; $('tornaTesto').textContent = 'Esci dalla visita';
  if (s.tipo === 'auto') { entraOsserva(s, true); return; }
  if (s.tipo === 'pannello') { guardaPannello(s, true); return; }
  mostraInfo(s);
  const p = new THREE.Vector3(...s.cam), g = guardaVerso(new THREE.Vector3(...s.guarda), p);
  vola({ p, yaw: g.yaw, pitch: g.pitch }, () => { pos.copy(p); yaw = g.yaw; pitch = g.pitch; stato = 'giro'; });
  oss = null;
}

// ------------------------------------------------------------------ evidenza della vettura vicina (anello papaya attorno alla pedana)
const ANELLI = {};
function creaAnelli(k) {
  for (const s of AUTOS) {
    if (s.salone !== k) continue;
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
    const gr = new THREE.Group(); gr.position.set(p.x, 0.006, p.z); gr.rotation.y = p.forma === 'rett' ? p.rot : 0;
    m.rotation.x = -Math.PI / 2; m.visible = false; m.userData.noRay = true; m.renderOrder = 2; gr.add(m);
    scene.add(gr); ANELLI[s.ped] = { m, k: 0 };
  }
}
let vicina = null;
function cercaVicina() {
  if (stato !== 'libero') return null;
  const fx = -Math.sin(yaw), fz = -Math.cos(yaw);
  let best = null, bs = 1e9;
  for (const s of AUTOS) {
    const p = DATI.posti[s.ped];
    const dx = p.x - pos.x, dz = p.z - pos.z, D = Math.hypot(dx, dz), bordo = bordoPedana(s.ped, pos.x, pos.z);
    if (bordo > 3.6) continue;
    const dot = (fx * dx + fz * dz) / D;
    if (dot < 0.5) continue;
    const sc = bordo - dot * 2;
    if (sc < bs) { bs = sc; best = s; }
  }
  return best;
}
function mostraEtichetta(s) {
  vicina = s;
  if (!s) { $('etichetta').classList.remove('vis'); return; }
  $('eNome').textContent = s.tipo === 'auto' ? s.modello + ' · ' + s.anno : s.titolo;
  $('eAzione').textContent = s.tipo === 'auto' ? 'Tocca per vedere' : 'Tocca per leggere';
  $('etichetta').classList.add('vis');
}
const PR = new THREE.Vector3();
function piazzaEtichetta() {
  if (!vicina) return;
  const p = DATI.posti[vicina.ped], v = INFO[vicina.ped];
  PR.set(p.x, p.h + v.alt + 0.35, p.z).project(camera);
  let sx = (PR.x * 0.5 + 0.5) * innerWidth, sy = (-PR.y * 0.5 + 0.5) * innerHeight;
  if (PR.z > 1) sy = innerHeight * 0.4;
  sx = clamp(sx, 90, innerWidth - 90); sy = clamp(sy, 140, innerHeight - 170);
  $('etichetta').style.left = sx + 'px'; $('etichetta').style.top = sy + 'px';
}

// ------------------------------------------------------------------ comandi: joystick, tastiera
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

// ------------------------------------------------------------------ comandi col dito sullo schermo: guardare, girare la vettura, pizzico
const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
const dita = new Map();
let pizzico = null, inerzia = { tm: 0 };
function distDita() { const [a, b] = [...dita.values()]; return Math.hypot(a.x - b.x, a.y - b.y); }
canvas.addEventListener('pointerdown', e => {
  e.preventDefault();
  try { canvas.setPointerCapture(e.pointerId); } catch (_) { }
  dita.set(e.pointerId, { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t0: performance.now(), mosso: false });
  if (dita.size === 2 && stato === 'osserva') { pizzico = { d0: Math.max(20, distDita()), dd: dEff() }; for (const d of dita.values()) d.mosso = true; }
  if (stato === 'osserva') { const P = PERNI[oss.s.ped]; P.vel = 0; inerzia.tm = 0; }
  if (stato === 'libero' || stato === 'osserva' || stato === 'giro') canvas.style.cursor = 'grabbing';
  suono.sblocca();
});
canvas.addEventListener('pointermove', e => {
  const d = dita.get(e.pointerId);
  if (!d) { if (e.pointerType === 'mouse' && stato === 'libero') canvas.style.cursor = colpisci(e.clientX, e.clientY) ? 'pointer' : 'grab'; return; }
  const dx = e.clientX - d.x, dy = e.clientY - d.y; d.x = e.clientX; d.y = e.clientY;
  if (dita.size >= 2) {
    if (pizzico && stato === 'osserva') { oss.d = clamp(pizzico.dd * pizzico.d0 / Math.max(20, distDita()), dMin(), dMax()); sporco = true; }
    return;
  }
  if (!d.mosso && Math.hypot(e.clientX - d.x0, e.clientY - d.y0) > 9) d.mosso = true;
  if (!d.mosso) return;
  if (stato === 'osserva') {
    const P = PERNI[oss.s.ped], k = 5.2 / Math.min(innerWidth, 900), now = performance.now();
    P.ang += dx * k; P.vel = dx * k / Math.max(0.008, (now - (inerzia.tm || d.t0)) / 1000); inerzia.tm = now;
    P.giro.rotation.y = P.ang;
    oss.el = clamp(oss.el + dy * 0.004, 0.03, 0.8);
    sporco = true;
  } else if (stato === 'libero' || stato === 'giro' || stato === 'pannello' || stato === 'pano') {
    const k = (camera.fov * Math.PI / 180) / innerHeight * 1.05;
    yaw += dx * k; pitch = clamp(pitch + dy * k, stato === 'pannello' ? -1.0 : -0.6, stato === 'pannello' ? 1.0 : 0.6);
    sporco = true;
  }
});
const fine = e => {
  const d = dita.get(e.pointerId); if (!d) return;
  dita.delete(e.pointerId);
  if (dita.size < 2) pizzico = null;
  if (stato === 'osserva' && d.mosso && dita.size === 0) { const P = PERNI[oss.s.ped]; if (performance.now() - inerzia.tm > 80) P.vel = 0; P.vel = clamp(P.vel, -4, 4); }
  if (!d.mosso && e.type === 'pointerup' && performance.now() - d.t0 < 600) tocco(e.clientX, e.clientY);
  if (dita.size === 0) canvas.style.cursor = 'grab';
  sporco = true;
};
canvas.addEventListener('pointerup', fine);
canvas.addEventListener('pointercancel', fine);
canvas.addEventListener('contextmenu', e => e.preventDefault());
canvas.addEventListener('wheel', e => {
  e.preventDefault();
  if (stato !== 'osserva') return;
  oss.d = clamp(dEff() * Math.exp(e.deltaY * 0.0012), dMin(), dMax()); sporco = true;
}, { passive: false });

function colpisci(cx, cy) {
  ndc.set(cx / innerWidth * 2 - 1, -(cy / innerHeight) * 2 + 1);
  ray.setFromCamera(ndc, camera);
  const h = ray.intersectObjects(CLIC, false)[0];
  return h && h.distance < 14 ? h.object.userData.fermata : null;
}
function tocco(cx, cy) {
  if (stato === 'pannello') {
    ndc.set(cx / innerWidth * 2 - 1, -(cy / innerHeight) * 2 + 1); ray.setFromCamera(ndc, camera);
    const aree = Object.values(bottoni).flatMap(b => [b.area, b.corpo, b.fronte]);
    const h = ray.intersectObjects(aree, false)[0];
    if (h) premi(); else sugg('Tocca «MUSEO» sulla pulsantiera per scendere');
    return;
  }
  if (stato === 'libero' || stato === 'giro') {
    const ped = colpisci(cx, cy);
    if (ped) { const s = SCHEDE.find(s => s.ped === ped); if (!s) return; if (guida !== null) vaiGuida(SCHEDE.indexOf(s)); else if (s.tipo === 'auto') entraOsserva(s); else guardaPannello(s); }
  }
  if (stato === 'osserva' && $('info').classList.contains('aperta')) apriInfo(false);
}
$('etichetta').addEventListener('click', () => { if (vicina && stato === 'libero') { if (vicina.tipo === 'auto') entraOsserva(vicina); else guardaPannello(vicina); } });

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
    h += '<p class="fonte">Stagione calcolata sugli arrivi di Jolpica-F1 e controllata con Wikipedia; vettura (motore, GP, vittorie, pole): Wikipedia inglese.' + (s.mod ? ' Modello 3D: ' + s.mod[1] + ' (Sketchfab), ' + s.mod[3] + (s.mod[2] ? '; ' + s.mod[2] : '') + '.' : '') + '</p>';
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

// ------------------------------------------------------------------ suggerimenti, finestre, crediti
let timerSugg;
function sugg(t, ms) { const s = $('sugg'); s.textContent = t; s.classList.add('vis'); clearTimeout(timerSugg); if (ms) timerSugg = setTimeout(nascondiSugg, ms); }
function nascondiSugg() { $('sugg').classList.remove('vis'); }
function finestra(html) { $('finestraCorpo').innerHTML = html + '<button id="chiudiF">Chiudi</button>'; $('finestra').classList.add('vis'); $('chiudiF').onclick = () => $('finestra').classList.remove('vis'); }
$('finestra').addEventListener('click', e => { if (e.target.id === 'finestra') $('finestra').classList.remove('vis'); });
/*@CREDITI@*/
$('btnAscensore').onclick = () => {
  $('velo').classList.add('vis');
  setTimeout(() => { inCabina(); setTimeout(() => $('velo').classList.remove('vis'), 80); }, 480);
};

// suoni dell'ascensore (sintetizzati, molto bassi)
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

// ------------------------------------------------------------------ aggiornamento di ogni fotogramma
const vel = new THREE.Vector2(); // x: di lato, y: avanti (m/s)
const VMAX = 1.6, VCORSA = 2.8;
function aggiorna(dt) {
  controllaVicinanza(performance.now());
  if (stato === 'discesa') {
    const a = anim; a.t += dt; const t = a.t;
    const k = liscio(clamp((t - 0.35) / 1.5, 0, 1));
    yaw = a.yaw0 + angDiff(a.yaw0, 0) * k; pitch = lerp(a.pitch0, 0.02, k);
    if (k > 0.5) { pos.x = lerp(DX + 0.12, DX, (k - 0.5) * 2); pos.z = lerp(19.35 + DZ, 19.75 + DZ, (k - 0.5) * 2); }
    const v = t < 1.6 ? 0 : t < 2.4 ? liscio((t - 1.6) / 0.8) : t < 4.6 ? 1 : t < 5.4 ? 1 - liscio((t - 4.6) / 0.8) : 0;
    const colpo = Math.exp(-Math.pow((t - 1.75) / 0.09, 2)) - 0.8 * Math.exp(-Math.pow((t - 5.45) / 0.1, 2));
    scossa.set(Math.sin(t * 31.7) * 0.0009 * v, Math.sin(t * 41.3) * 0.0016 * v + Math.sin(t * 17.1) * 0.001 * v - colpo * 0.012, 0);
    if (!a.partito && t > 1.6) { a.partito = true; suono.ronzio(true); }
    if (a.partito && t > 5.3 && !a.fermo) { a.fermo = true; suono.ronzio(false); }
    impostaPiano(t < 2.9 ? '0' : t < 4.5 ? '-1' : '-2', t > 1.6 && t < 5.4 && (Math.floor(t * 2.5) % 2 === 0));
    if (t > 5.6 && !a.ding) { a.ding = true; suono.ding(); }
    impostaPorte(liscio(clamp((t - 5.95) / 1.9, 0, 1)));
    if (t > 7.2) { stato = 'uscita'; scossa.set(0, 0, 0); accendiBottone('museo', false); anim = { t: 0, z0: pos.z, p0: pitch }; }
    sporco = true;
  } else if (stato === 'uscita') {
    // si esce dalla cabina con qualche passo
    const a = anim; a.t += dt; const k = morbido(clamp(a.t / 2.2, 0, 1));
    pos.x = lerp(pos.x, DX, 0.1); pos.z = lerp(a.z0, ZUSCITA, k); pitch = lerp(a.p0, -0.06, k); yaw = lerp(yaw, 0, 0.1);
    if (k >= 1) { yaw = 0; entraLibero(true); }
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
    // joystick (curva morbida per i piccoli spostamenti) + tastiera
    let jx = joy.x, jy = joy.y; const jl = Math.hypot(jx, jy);
    if (jl < 0.14) { jx = jy = 0; } else { const f = Math.pow((jl - 0.14) / 0.86, 1.4) / jl; jx *= f; jy *= f; }
    let ky = (tasti.has('w') || tasti.has('ArrowUp') ? 1 : 0) - (tasti.has('s') || tasti.has('ArrowDown') ? 1 : 0);
    let kx = (tasti.has('d') ? 1 : 0) - (tasti.has('a') ? 1 : 0);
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
      if (sistema(nuovo)) { pos.x = nuovo.x; pos.z = nuovo.z; } else vel.multiplyScalar(0.5);
      pos.y = OCCHI;
      sporco = true;
    }
  }
  // vettura vicina: anello rosso e etichetta
  const vv = cercaVicina();
  if (vv !== vicina) mostraEtichetta(vv);
  for (const [ped, A] of Object.entries(ANELLI)) {
    const obiettivo = (vicina && vicina.ped === ped) || (stato === 'osserva' && oss && oss.s.ped === ped && false) ? 0.75 : 0;
    if (Math.abs(A.k - obiettivo) > 0.01) { A.k += (obiettivo - A.k) * (1 - Math.exp(-dt * 6)); A.m.material.opacity = A.k; A.m.visible = A.k > 0.02; sporco = true; }
  }
  // inerzia delle pedane che girano
  for (const P of Object.values(PERNI)) {
    if (Math.abs(P.vel) > 0.0005 && !(stato === 'osserva' && dita.size)) { P.ang += P.vel * dt; P.vel *= Math.pow(0.04, dt); P.giro.rotation.y = P.ang; sporco = true; }
  }
  // spostamento morbido della vista quando la scheda si apre o si chiude
  if (Math.abs(off.x - off.tx) > 0.001 || Math.abs(off.y - off.ty) > 0.001) {
    const k = 1 - Math.exp(-dt * 8); off.x += (off.tx - off.x) * k; off.y += (off.ty - off.y) * k;
    if (Math.abs(off.x - off.tx) <= 0.001) off.x = off.tx; if (Math.abs(off.y - off.ty) <= 0.001) off.y = off.ty;
    applicaOffset(); sporco = true;
  }
}

// ------------------------------------------------------------------ ciclo
const PROVA = parametri.has('prova');
let ultimo = performance.now(), frameLenti = 0, frameTot = 0;
function disegna(dt) {
  if (stato === 'osserva' && oss) { const p = posOsserva(); camera.position.copy(p); const g = guardaVerso(oss.T, p); camera.rotation.set(g.pitch, g.yaw, 0, 'YXZ'); }
  else { camera.position.copy(pos).add(scossa); camera.rotation.set(clamp(pitch, -1.3, 1.3), yaw, 0, 'YXZ'); }
  camera.updateMatrixWorld();
  piazzaEtichetta();
  renderizza();
  // qualità automatica: se il telefono fatica, scende la risoluzione
  if (stato === 'volo' || stato === 'discesa' || (stato === 'libero' && (vel.x || vel.y))) { frameTot++; if (dt > 0.045) frameLenti++; if (frameTot >= 40) { if (frameLenti > 22 && pr > 0.9) { pr = Math.max(0.9, pr - 0.25); dimensiona(); } frameTot = frameLenti = 0; } }
}
function ciclo(now) {
  requestAnimationFrame(ciclo);
  const dt = Math.min(0.05, (now - ultimo) / 1000); ultimo = now;
  if (stato === 'carica') return;
  aggiorna(dt);
  if (!sporco) return;
  sporco = false;
  disegna(dt);
}

/*@QUALITA@*/
/*@AVVIA@*/
if (!PROVA) requestAnimationFrame(ciclo);
avvia();

// per le prove (con ?prova il ciclo è fermo: si disegnano solo i fotogrammi richiesti)
window.museo = {
  get stato() { return stato; }, get posizione() { return [pos.x, pos.y, pos.z, yaw, pitch]; }, get oss() { return oss && { d: dEff(), min: dMin(), max: dMax(), el: oss.el, lim: oss.lim, fit: oss.fit }; },
  get vicina() { return vicina && vicina.id; }, get guida() { return guida; },
  premi, vaiGuida, entraOsserva: id => entraOsserva(SCHEDE.find(s => s.id === id)), tornaAlMuseo, apriInfo, scene, renderer, PERNI, AUTO,
  passo(n = 1, dt = 1 / 30) { for (let k = 0; k < n; k++) aggiorna(dt); disegna(dt); sporco = false; },
  salta(t) { for (let k = 0; k < t / 0.05; k++) aggiorna(0.05); sporco = true; },
  apriSubito() { impostaPorte(1); impostaPiano('-2', false); nascondiSugg(); pos.set(DX, OCCHI, ZUSCITA); yaw = 0; pitch = -0.06; dimensiona(); entraLibero(false); },
  DATI, sistema: (x, z) => { const q = new THREE.Vector3(x, OCCHI, z); const ok = sistema(q); return [q.x, q.z, ok]; },
  metti(x, z, y, p) { pos.set(x, OCCHI, z); yaw = y; pitch = p || 0; sporco = true; },
  alto(x, h, z, y, p) { pos.set(x, h, z); yaw = y; pitch = p || 0; sporco = true; },   // solo per le foto di prova (vista dall'alto)
  guarda(x, z, tx, ty, tz) { pos.set(x, OCCHI, z); const g = guardaVerso(new THREE.Vector3(tx, ty, tz)); yaw = g.yaw; pitch = g.pitch; sporco = true; },
  guardaPannello: id => guardaPannello(POSTO[id]),
  ruota(ped, a) { const P = PERNI[ped]; P.ang = a; P.vel = 0; P.giro.rotation.y = a; sporco = true; },
  get arrivate() { return vettureArrivate; }, INFO, POSTO,
  joy(x, y) { joy.x = x; joy.y = y; }
};
</script>
</body>
