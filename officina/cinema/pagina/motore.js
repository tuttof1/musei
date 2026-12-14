import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { SMAAPass } from 'three/addons/postprocessing/SMAAPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const DATI = /*@DATI@*/;
const P = DATI.pianta;
const $ = id => document.getElementById(id);
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;
const liscio = t => t * t * (3 - 2 * t);

// ------------------------------------------------------------------ cifratura (come gli altri musei: stessa chiave dell'archivio)
let CHIAVE = null;
async function decifra(buf) {
  const u = new Uint8Array(buf);
  if (!(u[0] === 84 && u[1] === 70 && u[2] === 49 && u[3] === 67)) return buf;
  if (!CHIAVE) throw new Error('chiave mancante');
  return crypto.subtle.decrypt({ name: 'AES-GCM', iv: u.subarray(4, 16) }, CHIAVE, u.subarray(16));
}
async function scarica(url, prog) {
  const r = await fetch(url); if (!r.ok) throw new Error('HTTP ' + r.status + ' ' + url);
  const tot = +r.headers.get('content-length') || 0;
  if (!r.body || !r.body.getReader) { const b = await r.arrayBuffer(); if (prog) prog(1); return b; }
  const rd = r.body.getReader(), parti = []; let n = 0;
  for (;;) { const { done, value } = await rd.read(); if (done) break; parti.push(value); n += value.length; if (prog && tot) prog(Math.min(0.99, n / tot)); }
  const out = new Uint8Array(n); let o = 0; for (const p of parti) { out.set(p, o); o += p.length; }
  if (prog) prog(1);
  return out.buffer;
}
const esa = b => Array.from(new Uint8Array(b), x => x.toString(16).padStart(2, '0')).join('');
async function pbkdf2(pw, it, h) { const k = await crypto.subtle.importKey('raw', new TextEncoder().encode(pw), 'PBKDF2', false, ['deriveBits']); return esa(await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: h, iterations: it, salt: new TextEncoder().encode(DATI.sale) }, k, 256)); }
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
  if (!DATI.cifrato) return;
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
const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder);
async function caricaGLB(url, prog) { const buf = await scarica(url, prog).then(decifra); return new Promise((ok, ko) => loader.parse(buf, './', ok, ko)); }
async function caricaBmp(url, capovolta) { const buf = await scarica(url).then(decifra); return createImageBitmap(new Blob([buf], { type: 'image/webp' }), { imageOrientation: capovolta ? 'flipY' : 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); }
async function caricaVideo(url) { const buf = await scarica(url).then(decifra); return URL.createObjectURL(new Blob([buf], { type: 'video/mp4' })); }

// ------------------------------------------------------------------ motore
const canvas = $('scena');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = DATI.esposizione;
renderer.outputColorSpace = THREE.SRGBColorSpace;
const ANISO = Math.min(8, renderer.capabilities.getMaxAnisotropy());
const scene = new THREE.Scene(); scene.background = new THREE.Color(0x0b0607);
const camera = new THREE.PerspectiveCamera(70, 1, 0.05, 200);
let ALTA = false, PR = Math.min(devicePixelRatio || 1, 1.5), composer = null, bloom = null;
function dimensiona() {
  renderer.setPixelRatio(ALTA ? Math.min(devicePixelRatio || 1, 2) : PR); renderer.setSize(innerWidth, innerHeight, false);
  camera.aspect = innerWidth / innerHeight; camera.fov = innerWidth < innerHeight ? 74 : 62; camera.updateProjectionMatrix();
  if (composer) { composer.setPixelRatio(renderer.getPixelRatio()); composer.setSize(innerWidth, innerHeight); }
}
addEventListener('resize', dimensiona);

function trama(bmp, srgb = true, rip = 1) {
  const t = new THREE.Texture(bmp); t.flipY = false; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = ANISO;
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rip, rip); t.needsUpdate = true; return t;
}
function trLuce(bmp) { const t = new THREE.Texture(bmp); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.channel = 1; t.needsUpdate = true; return t; }
// matcap caldo disegnato qui (per poltrone, sipario e piante: niente luci in scena)
function matcap(c1, c2, c3) {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
  const gr = g.createRadialGradient(110, 90, 10, 128, 128, 130); gr.addColorStop(0, c1); gr.addColorStop(0.55, c2); gr.addColorStop(1, c3);
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
const MATCAP = matcap('#fff3e0', '#c9a98a', '#3a2620');

// ------------------------------------------------------------------ stato della luce in sala: 0 = accesa, 1 = proiezione
const U = { mixLM: { value: 0 }, tinta: { value: new THREE.Color(1, 1, 1) } };
const DINAMICI = [];   // { mat, base: Color, acc, pro }  luminosità che segue lo stato
function dinamico(mat, acc, pro, stanza = 'sala') { DINAMICI.push({ mat, base: mat.color.clone(), acc, pro, stanza }); return mat; }

const TEX = {}, LM = {}; let ENV = null;
const COL = { crema: 0xe6cfa2, oro: 0xc29a52, laccarossa: 0x9a0d10, bianco: 0xe8e6e0, nero: 0x141212, vetrocupo: 0x0a0c10, popcorn: 0xf3d47a, vaso: 0xc9bfae, schermo: 0xf2f2f2 };
const RIP = { moquette: 1 / 0.62, noce: 1 / 1.2, legno: 1 / 1.5, marmo: 1 / 1.5, velluto: 1 / 0.8, bordeaux: 1 / 0.8 };
const CACHE = {};
function materiale(base, gruppo) {
  const k = base + '|' + gruppo; if (CACHE[k]) return CACHE[k];
  let m;
  if (base === 'globo' || base === 'luceSoff') {
    m = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.0, 0.86, 0.62).multiplyScalar(base === 'globo' ? 2.2 : 2.6), toneMapped: true });
    if (gruppo.startsWith('s_')) dinamico(m, 1, 0.03);
  } else if (base === 'gradino') m = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.0, 0.6, 0.22).multiplyScalar(1.6) });
  else if (base === 'uscita') m = new THREE.MeshBasicMaterial({ color: new THREE.Color(0.1, 1.0, 0.35).multiplyScalar(1.4) });
  else {
    const p = { color: new THREE.Color(COL[base] ?? 0xffffff), roughness: 0.75, metalness: 0 };
    if (TEX[base]) p.map = TEX[base];
    if (base === 'velluto') { p.color = new THREE.Color(0.75, 0.35, 0.38).multiplyScalar(1.35); p.roughness = 0.9; }
    if (base === 'bordeaux') { p.color = new THREE.Color(0.5, 0.2, 0.25).multiplyScalar(1.4); p.roughness = 0.9; }
    if (base === 'oro') { p.metalness = 0.5; p.roughness = 0.32; }
    if (base === 'marmo') p.roughness = 0.28;
    if (base === 'legno' || base === 'laccarossa') p.roughness = 0.38;
    if (base === 'legno' && gruppo === 's_pav') p.color = new THREE.Color(0.28, 0.26, 0.25);
    if (base === 'noce') p.roughness = 0.5;
    if (base === 'moquette') { p.roughness = 0.95; p.color = new THREE.Color(0.62, 0.5, 0.5); }
    m = new THREE.MeshStandardMaterial(p);
    if (ENV && (base === 'oro' || base === 'marmo' || base === 'legno' || base === 'laccarossa')) { m.envMap = ENV; m.envMapIntensity = base === 'oro' ? 0.5 : 0.15; }
    const lmA = LM[gruppo + (gruppo.startsWith('s_') ? '_acc' : '')], lmB = LM[gruppo + '_pro'];
    m.lightMap = lmA; m.lightMapIntensity = DATI.luce[gruppo.startsWith('s_') ? 'sala' : 'foyer'];
    if (lmB) {
      m.onBeforeCompile = sh => {
        sh.uniforms.lightMap2 = { value: lmB }; sh.uniforms.mixLM = U.mixLM; sh.uniforms.tintaSchermo = U.tinta;
        sh.fragmentShader = 'uniform sampler2D lightMap2; uniform float mixLM; uniform vec3 tintaSchermo;\n' + sh.fragmentShader.replace('#include <lights_fragment_maps>',
          THREE.ShaderChunk.lights_fragment_maps.replace('vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );',
            'vec4 lightMapTexel = mix( texture2D( lightMap, vLightMapUv ), texture2D( lightMap2, vLightMapUv ) * vec4( tintaSchermo, 1.0 ), mixLM );'));
      };
      m.customProgramCacheKey = () => 'lm2';
    }
  }
  CACHE[k] = m; return m;
}
function vesti(root) {
  const schermi = [];
  root.traverse(o => {
    if (!o.isMesh) return;
    const gruppo = o.name.split('__')[0];
    const base = (o.material.name || '').replace(/^X_/, '').replace(/\.\d+$/, '');
    o.material = materiale(base, gruppo); o.matrixAutoUpdate = false; o.updateMatrix();
    if (base === 'schermo') schermi.push(o);
  });
  return schermi;
}

// ------------------------------------------------------------------ elementi disegnati nel sito: insegne, locandine, vetri, fuori dalla porta
function insegna(testo, w, h, fondo = '#2a1208', col = '#e8c068') {
  const c = document.createElement('canvas'); const R = 128; c.width = Math.round(w * R * 2); c.height = Math.round(h * R * 2); const g = c.getContext('2d');
  g.fillStyle = fondo; g.fillRect(0, 0, c.width, c.height);
  g.fillStyle = col; g.font = `700 ${Math.round(c.height * 0.72)}px "Barlow Condensed", sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
  if ('letterSpacing' in g) g.letterSpacing = Math.round(c.height * 0.08) + 'px';
  g.fillText(testo, c.width / 2, c.height * 0.54);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = ANISO; return t;
}
function piano(w, h, mat, x, y, z, ry) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat); m.position.set(x, y, z); m.rotation.y = ry; m.matrixAutoUpdate = false; m.updateMatrix(); return m; }
const FOYER = new THREE.Group(), SALA = new THREE.Group(); scene.add(FOYER, SALA); SALA.visible = false;
const LOC = [];
function arredaFoyer() {
  for (const s of P.insegne) FOYER.add(piano(s.w, s.h, new THREE.MeshBasicMaterial({ map: insegna(s.testo, s.w, s.h), color: new THREE.Color(1.15, 1.1, 1.05) }), s.x, s.y, s.z, s.ry));
  P.poster.forEach((p, i) => {
    const g = p.stanza === 'foyer' ? FOYER : SALA;
    const m = new THREE.MeshBasicMaterial({ map: LOC[i % LOC.length], color: new THREE.Color(0.9, 0.86, 0.8) });
    if (p.stanza === 'sala') dinamico(m, 0.85, 0.12);
    g.add(piano(p.w, p.h, m, p.x, p.y, p.z, p.ry));
  });
  for (const u of P.uscite) SALA.add(piano(u.w * 0.92, u.h * 0.8, new THREE.MeshBasicMaterial({ map: insegna('USCITA', u.w, u.h, '#0c6b2e', '#eafff0'), color: new THREE.Color(1.3, 1.3, 1.3) }), u.x, u.y, u.z, u.ry));
  // vetri
  const vetro = new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: 0.1, roughness: 0.05, metalness: 0, envMap: ENV, envMapIntensity: 0.9, depthWrite: false });
  for (const v of P.vetri) {
    if (v.tipo === 'popcorn') { const b = new THREE.Mesh(new THREE.BoxGeometry(v.w, v.h, v.d), vetro); b.position.set(v.x, v.y, v.z); FOYER.add(b); }
    else if (v.tipo === 'ingresso') {
      FOYER.add(piano(v.w, v.h, vetro, v.x, v.y, v.z, 0));
      // fuori: la piazza di giorno o di sera (ora vera)
      const c = document.createElement('canvas'); c.width = 512; c.height = 256; const g = c.getContext('2d');
      const ora = new Date().getHours() + new Date().getMinutes() / 60, giorno = ora > 7.5 && ora < 17.3;
      const gr = g.createLinearGradient(0, 0, 0, 256);
      if (giorno) { gr.addColorStop(0, '#7fb2e8'); gr.addColorStop(0.62, '#d9e7f2'); gr.addColorStop(0.63, '#6f8f55'); gr.addColorStop(1, '#8c8a80'); }
      else { gr.addColorStop(0, '#0b1230'); gr.addColorStop(0.62, '#2b2a45'); gr.addColorStop(0.63, '#1a1d18'); gr.addColorStop(1, '#2a2620'); }
      g.fillStyle = gr; g.fillRect(0, 0, 512, 256);
      for (let i = 0; i < 6; i++) { const x = 40 + i * 86; g.fillStyle = giorno ? '#3d4a35' : '#111'; g.fillRect(x, 120, 4, 42); if (!giorno) { const r = g.createRadialGradient(x + 2, 120, 1, x + 2, 120, 22); r.addColorStop(0, 'rgba(255,220,150,.95)'); r.addColorStop(1, 'rgba(255,200,120,0)'); g.fillStyle = r; g.fillRect(x - 22, 98, 48, 44); } }
      const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
      FOYER.add(piano(9, 4.5, new THREE.MeshBasicMaterial({ map: t }), 0, 1.8, -2.2, 0));
    } else FOYER.add(piano(v.w, v.h, vetro, v.x, v.y, v.z, v.ry));
  }
}

// ------------------------------------------------------------------ poltrone (una geometria, 126 copie)
const POLT = [];
const posti = []; P.file.forEach(([z, y], fila) => P.posti_x.forEach(x => posti.push({ x, y, z, fila })));
function poltrone(gltf) {
  gltf.scene.updateMatrixWorld(true);
  gltf.scene.traverse(o => {
    if (!o.isMesh) return;
    const base = (o.material.name || '').replace(/^X_/, '').replace(/\.\d+$/, '');
    const g = o.geometry.clone(); g.applyMatrix4(o.matrixWorld);
    const col = { velluto: new THREE.Color(0.72, 0.1, 0.12), legno: new THREE.Color(0.45, 0.22, 0.1), nero: new THREE.Color(0.1, 0.09, 0.09), oro: new THREE.Color(0.85, 0.65, 0.3) }[base] || new THREE.Color(1, 1, 1);
    const m = dinamico(new THREE.MeshMatcapMaterial({ matcap: MATCAP, color: col, map: base === 'velluto' ? TEX.velluto : null }), 1, 0.16);
    const im = new THREE.InstancedMesh(g, m, posti.length); const d = new THREE.Object3D();
    posti.forEach((p, i) => { d.position.set(p.x, p.y, p.z); d.updateMatrix(); im.setMatrixAt(i, d.matrix); im.setColorAt(i, new THREE.Color(1, 1, 1)); });
    im.frustumCulled = false; SALA.add(im); POLT.push(im);
  });
}
function coloraPoltrone(mx) {
  // in proiezione le prime file prendono più luce dallo schermo
  posti.forEach((p, i) => {
    const vicino = clamp(1.35 - (P.schermo.z - p.z) / 9, 0.3, 1.25);
    const f = lerp(1, vicino, mx);
    for (const im of POLT) im.setColorAt(i, new THREE.Color(f, f, f));
  });
  for (const im of POLT) im.instanceColor.needsUpdate = true;
}

// ------------------------------------------------------------------ sipario a pieghe che si apre (due metà)
const SIP = { aperto: 0, meta: [] };
function sipario() {
  const S = P.schermo, x0 = -5.75, x1 = 5.75, y0 = P.palco[1], y1 = 7.9, zc = S.z - 0.3, NX = 120, NY = 6;
  const mat = dinamico(new THREE.MeshMatcapMaterial({ matcap: MATCAP, map: TEX.bordeaux, color: new THREE.Color(0.62, 0.12, 0.16), side: THREE.DoubleSide, vertexColors: true }), 1, 0.35);
  for (const lato of [-1, 1]) {
    const g = new THREE.PlaneGeometry(1, 1, NX, NY);
    const pos = g.attributes.position; g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(pos.count * 3), 3));
    const uv = g.attributes.uv;
    for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 4.2, uv.getY(i) * 5.5);
    const m = new THREE.Mesh(g, mat); m.frustumCulled = false; SALA.add(m);
    SIP.meta.push({ lato, g, u: Array.from({ length: pos.count }, (_, i) => pos.getX(i) + 0.5), v: Array.from({ length: pos.count }, (_, i) => pos.getY(i) + 0.5), x0, x1, y0, y1, zc });
  }
  aggiornaSipario();
}
function aggiornaSipario() {
  const o = liscio(SIP.aperto);
  for (const h of SIP.meta) {
    const pos = h.g.attributes.position, col = h.g.attributes.color, W = 5.75, fuori = h.lato * W;
    const largo = W * (1 - 0.86 * o);
    for (let i = 0; i < pos.count; i++) {
      const u = h.u[i], v = h.v[i];       // u: 0 = centro, 1 = bordo esterno (per la metà destra), al contrario per la sinistra
      const uu = h.lato > 0 ? u : 1 - u;
      const x = fuori - h.lato * (1 - uu) * largo;
      const amp = 0.06 + 0.22 * o, k = 2 * Math.PI * (13 * (1 - uu));
      const fase = k + v * 0.25 * o;
      const z = h.zc - amp * (0.5 + 0.5 * Math.sin(fase * (1 + 2.2 * o)));
      const y = h.y0 + 0.02 + v * (h.y1 - h.y0) + (o > 0 ? -0.12 * o * Math.sin(Math.PI * uu) * (1 - v) : 0);
      pos.setXYZ(i, x, y, z);
      const s = 0.62 + 0.38 * Math.cos(fase * (1 + 2.2 * o));
      col.setXYZ(i, s, s, s);
    }
    pos.needsUpdate = true; col.needsUpdate = true; h.g.computeVertexNormals();
  }
}

// ------------------------------------------------------------------ schermo, video, fascio del proiettore
let SCHERMO = null, matSchermoVideo = null, vidTex = null;
const vidFilm = $('vidFilm'), vidCorr = $('vidCorr');
const campione = document.createElement('canvas'); campione.width = campione.height = 4; const cg = campione.getContext('2d', { willReadFrequently: true });
let fascio = null;
function preparaSchermo(mesh) {
  SCHERMO = mesh; SCHERMO.userData.matLuce = mesh.material;
  vidTex = new THREE.VideoTexture(vidFilm); vidTex.colorSpace = THREE.SRGBColorSpace;
  // le UV in metri: le rifacciamo da 0 a 1 sullo schermo
  const g = mesh.geometry, p = g.attributes.position, uv = g.attributes.uv, S = P.schermo;
  mesh.updateMatrixWorld(true); const w = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) { w.fromBufferAttribute(p, i).applyMatrix4(mesh.matrixWorld); uv.setXY(i, 1 - (w.x - S.x0) / (S.x1 - S.x0), 1 - (w.y - S.y0) / (S.y1 - S.y0)); }
  uv.needsUpdate = true;
  matSchermoVideo = new THREE.MeshBasicMaterial({ map: vidTex, color: new THREE.Color(1.25, 1.25, 1.25) });
  vidTex.flipY = false;
  // fascio dalla cabina
  const c = P.cabina, gg = new THREE.BufferGeometry();
  const v = [c.x, c.y, c.z, S.x0, S.y0, S.z, S.x1, S.y0, S.z, S.x1, S.y1, S.z, S.x0, S.y1, S.z];
  gg.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); gg.setIndex([0, 1, 2, 0, 2, 3, 0, 3, 4, 0, 4, 1]);
  gg.setAttribute('a', new THREE.Float32BufferAttribute([1, 0.15, 0.15, 0.15, 0.15], 1));
  const fm = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    uniforms: { forza: { value: 0 }, tinta: U.tinta },
    vertexShader: 'attribute float a; varying float va; void main(){ va = a; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: 'uniform float forza; uniform vec3 tinta; varying float va; void main(){ gl_FragColor = vec4(tinta * forza * va * 0.11, 1.0); }' });
  fascio = new THREE.Mesh(gg, fm); fascio.frustumCulled = false; SALA.add(fascio);
}
let ultimoCampione = 0;
function campionaVideo(t) {
  if (!vidFilm.videoWidth || t - ultimoCampione < 120) return; ultimoCampione = t;
  try { cg.drawImage(vidFilm, 0, 0, 4, 4); const d = cg.getImageData(0, 0, 4, 4).data; let r = 0, g = 0, b = 0; for (let i = 0; i < 64; i += 4) { r += d[i]; g += d[i + 1]; b += d[i + 2]; }
    const m = Math.max(r, g, b) / 16 / 255; const k = 0.35 + 0.9 * m; U.tinta.value.setRGB(lerp(1, r / 16 / 255 / Math.max(m, 0.05), 0.5) * k, lerp(1, g / 16 / 255 / Math.max(m, 0.05), 0.5) * k, lerp(1, b / 16 / 255 / Math.max(m, 0.05), 0.5) * k); } catch (e) { }
}

// ------------------------------------------------------------------ pannelli d'aiuto
let tSugg = 0;
function sugg(t, ms = 4200) { const s = $('sugg'); s.textContent = t; s.classList.add('vis'); clearTimeout(tSugg); tSugg = setTimeout(() => s.classList.remove('vis'), ms); }
function piccola(t, ms = 2600) { const s = $('piccola'); s.textContent = t; s.style.opacity = 1; s.style.display = 'block'; clearTimeout(piccola.t); piccola.t = setTimeout(() => { s.style.opacity = 0; }, ms); }

// ------------------------------------------------------------------ movimento
let stato = 'foyer';            // foyer | video | seduto | sala | pano
const cam = { x: 0, z: 1.4, y: 1.62, yaw: 0, pitch: -0.03 };
const OSTF = [ // ostacoli del foyer: cerchi [x, z, r] e rettangoli [x0, z0, x1, z1]
  ...[[-4.5, 4.5], [-4.5, 9.5], [4.5, 4.5], [4.5, 9.5]].map(([x, z]) => ({ c: [x, z, 0.62] })),
  { r: [-9, 5.3, -6.95, 8.75] }, { r: [7.05, 5.3, 9, 8.75] }, { r: [-6.05, 4.55, -5.75, 6.05] }, { r: [-6.05, 7.95, -5.75, 9.45] },
  { c: [-2.4, 6.0, 0.5] }, { c: [2.4, 8.2, 0.5] },
  ...P.piante.map(p => ({ c: [p.x, p.z, 0.5] }))];
const OSTS = [{ r: [-6.15, 16.35, -0.72, 23.05] }, { r: [0.72, 16.35, 6.15, 23.05] }];
function libero(x, z, ost, b) {
  if (x < b[0] || x > b[2] || z < b[1] || z > b[3]) return false;
  for (const o of ost) {
    if (o.c && Math.hypot(x - o.c[0], z - o.c[1]) < o.c[2] + 0.22) return false;
    if (o.r && x > o.r[0] - 0.22 && x < o.r[2] + 0.22 && z > o.r[1] - 0.22 && z < o.r[3] + 0.22) return false;
  }
  return true;
}
function quotaSala(z) {
  const f0 = P.file[0][0] - 0.475; if (z >= f0) return 0;
  if (z < P.zretro) return P.yretro;
  return Math.min(P.yretro, 0.3 * (1 + Math.floor((f0 - z) / 0.95)));
}
const joy = { x: 0, y: 0, id: null };
(function joystick() {
  const j = $('joy'), pm = $('pomello');
  const muovi = e => { const r = j.getBoundingClientRect(); let dx = (e.clientX - r.left - r.width / 2) / (r.width / 2), dy = (e.clientY - r.top - r.height / 2) / (r.height / 2); const l = Math.hypot(dx, dy); if (l > 1) { dx /= l; dy /= l; } joy.x = dx; joy.y = dy; pm.style.transform = `translate(${dx * 34}px,${dy * 34}px)`; };
  j.addEventListener('pointerdown', e => { joy.id = e.pointerId; j.setPointerCapture(e.pointerId); j.classList.add('usato'); muovi(e); e.stopPropagation(); });
  j.addEventListener('pointermove', e => { if (e.pointerId === joy.id) muovi(e); });
  const fine = e => { if (e.pointerId !== joy.id) return; joy.id = null; joy.x = joy.y = 0; pm.style.transform = ''; j.classList.remove('usato'); };
  j.addEventListener('pointerup', fine); j.addEventListener('pointercancel', fine);
})();
const tasti = {};
addEventListener('keydown', e => { tasti[e.key.toLowerCase()] = true; }); addEventListener('keyup', e => { tasti[e.key.toLowerCase()] = false; });
let trascina = null, mosso = 0;
canvas.addEventListener('pointerdown', e => { trascina = { id: e.pointerId, x: e.clientX, y: e.clientY }; mosso = 0; canvas.setPointerCapture(e.pointerId); });
canvas.addEventListener('pointermove', e => {
  if (!trascina || e.pointerId !== trascina.id) return;
  const dx = e.clientX - trascina.x, dy = e.clientY - trascina.y; trascina.x = e.clientX; trascina.y = e.clientY; mosso += Math.abs(dx) + Math.abs(dy);
  const k = (camera.fov * Math.PI / 180) / innerHeight * 1.1;
  cam.yaw += dx * k; cam.pitch = clamp(cam.pitch + dy * k, stato === 'pano' ? -1.2 : -0.8, stato === 'pano' ? 1.2 : 0.9);
  if (stato === 'seduto') { cam.yaw = clamp(cam.yaw, -1.3, 1.3); }
});
canvas.addEventListener('pointerup', e => { if (trascina && e.pointerId === trascina.id) { if (mosso < 8) tocco(e); trascina = null; } });

// ------------------------------------------------------------------ tocchi: porte rosse, uscite, schermo
const ray = new THREE.Raycaster(); const BERSAGLI = [];
function bersaglio(nome, x, y, z, w, h, ry, azione, stanza) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ visible: false })); m.position.set(x, y, z); m.rotation.y = ry; m.userData = { nome, azione, stanza };
  (stanza === 'foyer' ? FOYER : SALA).add(m); BERSAGLI.push(m); return m;
}
function tocco(e) {
  if (stato === 'pano' || stato === 'video') return;
  const v = new THREE.Vector2(e.clientX / innerWidth * 2 - 1, -e.clientY / innerHeight * 2 + 1); ray.setFromCamera(v, camera);
  const h = ray.intersectObjects(BERSAGLI.filter(b => b.userData.stanza === (SALA.visible ? 'sala' : 'foyer')), false)[0];
  if (h && h.distance < 12) h.object.userData.azione();
}

// ------------------------------------------------------------------ passaggi: porte → video del corridoio → seduti in sala
let urlCorr = null, urlFilm = null, salaPronta = null;
async function entraInSala() {
  if (stato === 'video') return;
  stato = 'video'; $('joy').hidden = true; $('btnVista').hidden = true; $('etichetta').classList.remove('vis');
  // sblocca l'audio del film con il tocco (Chrome lo ricorda)
  if (vidFilm.src) { vidFilm.muted = true; vidFilm.play().then(() => { if (!inProiezione) { vidFilm.pause(); vidFilm.currentTime = 0; } vidFilm.muted = false; }).catch(() => { vidFilm.muted = false; }); }
  $('schermoVideo').hidden = false; vidCorr.src = urlCorr; vidCorr.currentTime = 0;
  try { await vidCorr.play(); } catch (e) { vidCorr.muted = true; vidCorr.play().catch(() => { }); }
  await new Promise(ok => { vidCorr.onended = ok; $('btnSalta').onclick = ok; });
  vidCorr.pause();
  await salaPronta;
  $('schermoVideo').hidden = true;
  siediti(true);
}
const POSTO = (() => { const fila = 4, x = -1.0; return { x, z: P.file[fila][0], y: P.file[fila][1] }; })();
let sequenza = null;
function siediti(arrivo) {
  FOYER.visible = false; SALA.visible = true; stato = 'seduto';
  cam.x = POSTO.x; cam.z = POSTO.z - 0.12; cam.y = POSTO.y + 1.12; cam.yaw = 0; cam.pitch = 0.05;
  $('titolo').textContent = 'Cinema · Sala'; $('joy').hidden = true; $('comandiSala').hidden = false; $('btnTorna').hidden = false; $('alzatiT').textContent = 'Alzati';
  $('btnVista').hidden = !DATI.panorami.length;
  if (arrivo) { sugg(innerWidth < innerHeight ? 'Benvenuto in sala! Gira il telefono in orizzontale per vedere tutto lo schermo' : 'Benvenuto in sala: tra poco si spengono le luci e si apre il sipario', 6000); clearTimeout(sequenza); sequenza = setTimeout(() => proietta(true), 3200); }
}
function alzati() {
  if (stato === 'seduto') { stato = 'sala'; $('joy').hidden = false; $('alzatiT').textContent = 'Siediti'; cam.x = 0; cam.z = POSTO.z; sugg('Usa il cerchio per camminare in sala'); }
  else if (stato === 'sala') siediti(false);
}
function tornaFoyer() {
  clearTimeout(sequenza); fermaFilm(); luciSala(true);
  SALA.visible = false; FOYER.visible = true; stato = 'foyer';
  cam.x = 0; cam.z = 12.2; cam.y = 1.62; cam.yaw = Math.PI; cam.pitch = -0.03;
  $('titolo').textContent = 'Cinema · Foyer'; $('comandiSala').hidden = true; $('btnTorna').hidden = true; $('joy').hidden = false; document.body.classList.remove('buio');
}
// ------------------------------------------------------------------ proiezione: luci che calano, sipario, film
const ANIM = { mix: 0, mixTo: 0, sip: 0, sipTo: 0 };
function luciSala(accese) { ANIM.mixTo = accese ? 0 : 1; $('luciT').textContent = accese ? 'Spegni le luci' : 'Accendi le luci'; }
let inProiezione = false;
async function proietta(auto) {
  if (inProiezione) { fermaFilm(); return; }
  inProiezione = true; $('playT').textContent = 'Pausa';
  luciSala(false); ANIM.sipTo = 1;
  setTimeout(async () => {
    if (!inProiezione) return;
    SCHERMO.material = matSchermoVideo;
    try { await vidFilm.play(); } catch (e) { vidFilm.muted = true; vidFilm.play().catch(() => { }); sugg('Tocca lo schermo per sentire l\'audio'); }
  }, 4200);
}
function fermaFilm() { inProiezione = false; vidFilm.pause(); $('playT').textContent = 'Proietta'; }

// ------------------------------------------------------------------ Vista HD (panorami calcolati in Blender)
const PANO = { attivo: null, sfera: null, salva: null };
async function apriPanorama(p) {
  if (!p) return;
  piccola('Carico la vista HD…', 8000);
  const bmp = await caricaBmp(p.file, true); const t = new THREE.Texture(bmp); t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; t.needsUpdate = true; t.anisotropy = ANISO;
  if (!PANO.sfera) { PANO.sfera = new THREE.Mesh(new THREE.SphereGeometry(40, 96, 48), new THREE.MeshBasicMaterial({ side: THREE.BackSide, toneMapped: false })); PANO.sfera.scale.x = -1; PANO.sfera.rotation.y = DATI.rotPano; scene.add(PANO.sfera); }
  PANO.sfera.material.map = t; PANO.sfera.material.needsUpdate = true; PANO.sfera.visible = true;
  PANO.salva = { stato, ...cam, foyer: FOYER.visible, sala: SALA.visible };
  FOYER.visible = SALA.visible = false; PANO.attivo = p; stato = 'pano';
  cam.yaw = p.yaw || 0; cam.pitch = 0;
  $('btnVista').hidden = true; $('btnChiudiVista').hidden = false; $('joy').hidden = true; $('comandiSala').hidden = true; $('btnTorna').hidden = true;
  piccola('Vista HD: trascina per guardarti intorno');
}
function chiudiPanorama() {
  const s = PANO.salva; PANO.sfera.visible = false; PANO.attivo = null;
  FOYER.visible = s.foyer; SALA.visible = s.sala; Object.assign(cam, { x: s.x, z: s.z, y: s.y, yaw: s.yaw, pitch: s.pitch }); stato = s.stato;
  $('btnChiudiVista').hidden = true;
  if (stato === 'foyer') $('joy').hidden = false; else { $('comandiSala').hidden = false; $('btnTorna').hidden = false; if (stato === 'sala') $('joy').hidden = false; }
}
function panoramaVicino() {
  if (!DATI.panorami.length || stato === 'pano' || stato === 'video') return null;
  if (stato === 'seduto') return DATI.panorami.find(p => p.id === 'sala_fila');
  let best = null, d = 3.2;
  for (const p of DATI.panorami) { if ((p.stanza === 'foyer') !== (stato === 'foyer')) continue; const dd = Math.hypot(cam.x - p.x, cam.z - p.z); if (dd < d) { d = dd; best = p; } }
  return best;
}

// ------------------------------------------------------------------ HD (effetti) e foto
function preparaEffetti() {
  composer = new EffectComposer(renderer); composer.addPass(new RenderPass(scene, camera));
  bloom = new UnrealBloomPass(new THREE.Vector2(innerWidth, innerHeight), 0.16, 0.45, 0.93); composer.addPass(bloom);
  composer.addPass(new SMAAPass(innerWidth * renderer.getPixelRatio(), innerHeight * renderer.getPixelRatio())); composer.addPass(new OutputPass());
}
$('btnHD').onclick = () => { ALTA = !ALTA; $('btnHD').classList.toggle('attivo', ALTA); if (ALTA && !composer) preparaEffetti(); dimensiona(); piccola(ALTA ? 'Qualità alta: luci morbide e più dettagli' : 'Qualità normale'); };
$('btnFoto').onclick = () => {
  disegna(); canvas.toBlob(b => { const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = 'cinema-tutto-f1.png'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); }, 'image/png');
  piccola('Foto salvata');
};
$('btnCrediti').onclick = () => {
  $('finestraCorpo').innerHTML = '<h3>Cinema · crediti</h3>' + DATI.crediti.map(([t, l]) => `<h4>${t}</h4><ul>${l.map(x => `<li>${x}</li>`).join('')}</ul>`).join('') + '<button class="chiudi" id="chiudiF">Chiudi</button>';
  $('finestra').classList.add('vis'); $('chiudiF').onclick = () => $('finestra').classList.remove('vis');
};
$('btnVista').onclick = () => apriPanorama(panoramaVicino());
$('btnChiudiVista').onclick = chiudiPanorama;
$('btnTorna').onclick = tornaFoyer;
$('btnAlzati').onclick = alzati;
$('btnLuci').onclick = () => luciSala(ANIM.mixTo > 0.5);
$('btnPlay').onclick = () => { clearTimeout(sequenza); proietta(false); };

// ------------------------------------------------------------------ ciclo
const etich = $('etichetta'); let vicina = null;
function aggiorna(dt, t) {
  if (stato === 'foyer' || stato === 'sala') {
    let f = -joy.y, s = joy.x;
    if (tasti['w'] || tasti['arrowup']) f = 1; if (tasti['s'] || tasti['arrowdown']) f = -1;
    if (tasti['a']) s = -1; if (tasti['d']) s = 1;
    if (tasti['arrowleft']) cam.yaw -= dt * 1.6; if (tasti['arrowright']) cam.yaw += dt * 1.6;
    const v = 2.1 * dt, sy = Math.sin(cam.yaw), cy = Math.cos(cam.yaw);
    const dx = (sy * f + cy * s) * v, dz = (cy * f - sy * s) * v;
    const ost = stato === 'foyer' ? OSTF : OSTS, b = stato === 'foyer' ? [-8.65, 0.45, 8.65, 13.6] : [-8.65, 14.55, 8.65, 23.55];
    if (libero(cam.x + dx, cam.z, ost, b)) cam.x += dx;
    if (libero(cam.x, cam.z + dz, ost, b)) cam.z += dz;
    if (stato === 'sala') cam.y = lerp(cam.y, quotaSala(cam.z) + 1.62, Math.min(1, dt * 8));
  }
  // vicinanza: porte rosse e uscite
  vicina = null;
  if (stato === 'foyer') { for (const b of BERSAGLI) if (b.userData.stanza === 'foyer' && Math.hypot(b.position.x - cam.x, b.position.z - cam.z) < 4.2) vicina = b; }
  if (stato === 'sala') { for (const b of BERSAGLI) if (b.userData.stanza === 'sala' && b.userData.nome !== 'schermo' && Math.hypot(b.position.x - cam.x, b.position.z - cam.z) < 3.2) vicina = b; }
  // luce della sala
  const sp = dt / 4.0;
  ANIM.mix += clamp(ANIM.mixTo - ANIM.mix, -sp, sp);
  const ss = dt / 5.5; const prima = ANIM.sip;
  ANIM.sip += clamp(ANIM.sipTo - ANIM.sip, -ss, ss);
  if (ANIM.sip !== prima) { SIP.aperto = ANIM.sip; aggiornaSipario(); }
  const mx = liscio(ANIM.mix); U.mixLM.value = mx;
  if (Math.abs(mx - (aggiorna.ultimo ?? -1)) > 0.002) {
    aggiorna.ultimo = mx;
    for (const d of DINAMICI) { if (d.stanza !== 'sala') continue; const k = lerp(d.acc, d.pro, mx); d.mat.color.copy(d.base).multiplyScalar(k); }
    coloraPoltrone(mx);
    document.body.classList.toggle('buio', SALA.visible && mx > 0.5);
  }
  if (fascio) fascio.material.uniforms.forza.value = inProiezione && !vidFilm.paused ? mx : 0;
  if (!inProiezione || vidFilm.paused) U.tinta.value.lerp(new THREE.Color(0.85, 0.88, 0.95), Math.min(1, dt * 2)); else campionaVideo(t);
  const pv = panoramaVicino(); $('btnVista').hidden = !pv || stato === 'pano';
}
function piazzaEtichetta() {
  if (!vicina) { etich.classList.remove('vis'); return; }
  const p = vicina.position.clone(); p.y += 1.7; p.project(camera);
  if (p.z > 1 || Math.abs(p.x) > 1.1) { etich.classList.remove('vis'); return; }
  $('eNome').textContent = vicina.userData.nome; $('eAzione').textContent = vicina.userData.testo || 'Tocca per entrare';
  etich.style.left = (p.x * 0.5 + 0.5) * innerWidth + 'px'; etich.style.top = (-p.y * 0.5 + 0.5) * innerHeight + 'px'; etich.classList.add('vis');
  etich.onclick = () => vicina && vicina.userData.azione();
}
function disegna() {
  camera.position.set(stato === 'pano' ? 0 : cam.x, stato === 'pano' ? 0 : cam.y, stato === 'pano' ? 0 : cam.z);
  if (PANO.sfera && stato === 'pano') PANO.sfera.position.set(0, 0, 0);
  camera.rotation.set(cam.pitch, Math.PI - cam.yaw, 0, 'YXZ');
  // yaw 0 = guardare verso +z (lo schermo)
  const d = new THREE.Vector3(Math.sin(cam.yaw) * Math.cos(cam.pitch), Math.sin(cam.pitch), Math.cos(cam.yaw) * Math.cos(cam.pitch));
  camera.lookAt(camera.position.clone().add(d));
  if (ALTA && composer) composer.render(); else renderer.render(scene, camera);
}
let tPrec = performance.now();
function ciclo(t) {
  const dt = Math.min(0.05, (t - tPrec) / 1000); tPrec = t;
  if (stato !== 'video') { aggiorna(dt, t); disegna(); piazzaEtichetta(); }
  requestAnimationFrame(ciclo);
}

// ------------------------------------------------------------------ avvio
async function avvia() {
  dimensiona();
  await chiediChiave();
  const bar = $('barraCarica'); let fatto = 0; const tot = 6;
  const passo = (t) => { fatto++; bar.style.width = Math.round(100 * fatto / tot) + '%'; if (t) $('caricaTesto').textContent = t; };
  $('caricaTesto').textContent = 'Apro il foyer…';
  // ambiente per i riflessi dell'ottone
  const pm = new THREE.PMREMGenerator(renderer);
  const { RoomEnvironment } = await import('three/addons/environments/RoomEnvironment.js');
  ENV = pm.fromScene(new RoomEnvironment(), 0.04).texture;
  const T = DATI.trame;
  const bmps = await Promise.all(Object.entries(T).map(async ([k, f]) => [k, await caricaBmp(f)]));
  for (const [k, b] of bmps) TEX[k] = trama(b, true, RIP[k] || 1);
  passo('Luci del foyer…');
  for (const g of ['f_pav', 'f_strutt', 'f_arredo']) LM[g] = trLuce(await caricaBmp(`lm_${g}.webpx`));
  for (let i = 0; i < DATI.locandine.length; i++) { const t = trama(await caricaBmp(DATI.locandine[i], true), true, 1); t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; LOC.push(t); }
  passo('Arredo…');
  const foyer = await caricaGLB('foyer.glbx', p => { bar.style.width = Math.round(100 * (fatto + p) / tot) + '%'; });
  vesti(foyer.scene); FOYER.add(foyer.scene);
  arredaFoyer();
  // piante (Poly Haven, CC0): solo le foglie sui nostri vasi
  caricaGLB('pianta.glbx').then(g => {
    const foglie = []; g.scene.updateMatrixWorld(true);
    g.scene.traverse(o => { if (o.isMesh && /leaves|low/.test(o.name)) foglie.push(o); });
    for (const f of foglie) {
      const m = new THREE.MeshMatcapMaterial({ matcap: MATCAP, map: f.material.map, alphaTest: 0.5, side: THREE.DoubleSide, color: new THREE.Color(0.95, 0.95, 0.9) });
      const geo = f.geometry.clone(); geo.applyMatrix4(f.matrixWorld); geo.computeBoundingBox(); const bb = geo.boundingBox;
      const cx = (bb.min.x + bb.max.x) / 2, cz = (bb.min.z + bb.max.z) / 2; geo.translate(-cx, -bb.min.y, -cz);
      const s = 1.25 / (bb.max.y - bb.min.y);
      for (const p of P.piante) { const c = new THREE.Mesh(geo, m); c.scale.setScalar(s); c.position.set(p.x, p.y - 0.05, p.z); c.rotation.y = p.x * 3.1; FOYER.add(c); }
    }
  }).catch(e => console.error('piante', e));
  for (const [i, b] of [[-3.5, 0], [3.5, 1]]) bersaglio('Sala', i, 1.3, P.ZF1 - 0.15, 2.2, 2.6, Math.PI, entraInSala, 'foyer');
  BERSAGLI.forEach(b => { if (b.userData.stanza === 'foyer') b.userData.testo = 'Tocca le porte per entrare'; });
  bersaglio('Uscita in piazza', 0, 1.4, 0.15, 4, 2.9, 0, () => { location.href = DATI.piazza; }, 'foyer').userData.testo = 'Tocca per uscire';
  passo('Pronto');
  urlCorr = await caricaVideo(DATI.video.corridoio);
  // la sala si prepara mentre si gira nel foyer
  salaPronta = (async () => {
    for (const g of ['s_pav', 's_strutt', 's_arredo']) { LM[g + '_acc'] = trLuce(await caricaBmp(`lm_${g}_acc.webpx`)); LM[g + '_pro'] = trLuce(await caricaBmp(`lm_${g}_pro.webpx`)); }
    const sala = await caricaGLB('sala.glbx'); const sch = vesti(sala.scene); SALA.add(sala.scene);
    preparaSchermo(sch[0]);
    poltrone(await caricaGLB('poltrona.glbx')); coloraPoltrone(0);
    sipario();
    urlFilm = await caricaVideo(DATI.video.film); vidFilm.src = urlFilm; vidFilm.loop = true;
    for (const u of P.uscite) bersaglio('Uscita', u.x, u.y - 1.4, u.z, 1.4, 2.3, u.ry, tornaFoyer, 'sala').userData.testo = 'Torna al foyer';
    const S = P.schermo; bersaglio('schermo', 0, (S.y0 + S.y1) / 2, S.z - 0.35, S.x1 - S.x0, S.y1 - S.y0, Math.PI, () => { if (vidFilm.muted) { vidFilm.muted = false; piccola('Audio acceso'); } }, 'sala');
    // la sala va compilata una volta (niente scatto all'arrivo)
    SALA.visible = true; renderer.compile(scene, camera); SALA.visible = false;
  })();
  salaPronta.catch(e => { console.error(e); });
  $('carica').classList.add('via'); setTimeout(() => $('carica').remove(), 900);
  $('joy').hidden = false; cam.yaw = 0;
  sugg('Benvenuto al cinema! Le porte rosse in fondo portano in sala', 5200);
  window.museoPronto = true;
  requestAnimationFrame(ciclo);
}
window.CINEMA = { scene, camera, renderer, cam, entraInSala, siediti, alzati, tornaFoyer, proietta, luciSala, apriPanorama: id => apriPanorama(DATI.panorami.find(p => p.id === id)), chiudiPanorama, disegna, ANIM, get stato() { return stato; }, get salaPronta() { return salaPronta; }, vidFilm, U, get schermo() { return SCHERMO; } };
avvia().catch(e => { console.error(e); const d = $('errore'); d.style.display = 'flex'; d.textContent = 'Il cinema non si è aperto: ' + (e.message || e); });
