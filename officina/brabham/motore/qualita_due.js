// ------------------------------------------------------------------ QUALITÀ per i musei a due sale (Brabham v2, Tyrrell v2): copia adattata di officina/motore/qualita.js
// (il file comune non si tocca). Materiali veri, arredo cotto, effetti, riflesso del pavimento, vernice lucida, vista HD (panorami di Blender) e foto.
// I testi della squadra (stendardi, fondale, lavagna, schermo) arrivano da MUSEO.hd. Su telefono gli effetti pesanti restano spenti (tasto HD per accenderli).
const QUALITA_ATTIVA = !!DATI.qualita;
const ALTA = (() => {
  if (!QUALITA_ATTIVA) return false;
  const q = parametri.get('q');
  if (q === 'alta') return true; if (q === 'bassa') return false;
  try { const s = localStorage.getItem('tf1_qualita'); if (s) return s === 'alta'; } catch (e) { }
  return !mobile;
})();
var PP = null;
const PAVIMENTI = [];
const HD = MUSEO.hd;

// ---------------------------------------------------------------- trame vere (Poly Haven, CC0)
const TRAME = {};
function trama(file, srgb, rip, ruota) {
  const chiave = file + '|' + rip + '|' + (ruota ? 1 : 0);
  if (!TRAME[chiave]) TRAME[chiave] = caricaTex('./' + file).then(t => {
    t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rip, rip); t.anisotropy = ANISO;
    if (ruota) { t.rotation = PI / 2; }
    t.needsUpdate = true; sporco = true; return t;
  });
  return TRAME[chiave];
}
// pavimento: cemento lucido con grana (mappa, rilievo, ruvidezza) e, in qualità alta, il riflesso vero
function pavimentoVero(m, p) {
  Promise.all([trama(p.diff, true, p.rip), trama(p.nor, false, p.rip), trama(p.rough, false, p.rip)]).then(([d, n, r]) => {
    m.map = d; m.normalMap = n; m.normalScale.set(p.rilievo || 0.55, p.rilievo || 0.55); m.roughnessMap = r; m.roughness = p.ruvido || 1.0; m.needsUpdate = true; sporco = true;
  });
  if (ALTA) riflessoVero(m);
  return m;
}
// pareti: la trama vera al posto di quella disegnata (le pareti lungo z hanno le uv girate: la trama si gira di 90°)
function muroVero(m, file, rip, ruota) { trama(file, true, rip, ruota).then(t => { m.map = t; m.needsUpdate = true; sporco = true; }); return m; }

// ---------------------------------------------------------------- disegni sulle superfici dell'arredo (stendardi, podio, fondale, lavagna, foglio)
function disegnoArredo(nome) {
  const mk = (w, h, f) => { const t = testo(w, h, f); t.flipY = false; return t; };
  const C = HD.colori;
  if (nome.startsWith('T_stendardo_')) {
    const [num, tit, righe] = HD.stendardi[+nome.slice(12)];
    return mk(640, 1480, (g, W, H) => {
      g.fillStyle = C.fondo; g.fillRect(0, 0, W, H);
      g.fillStyle = C.accento; g.fillRect(0, 0, W, 26); g.fillRect(0, H - 26, W, 26);
      g.fillStyle = '#ffffff'; g.fillRect(70, 130, 10, 150);
      g.font = '700 ' + (num.length > 6 ? 112 : num.length > 3 ? 190 : 250) + 'px "Barlow Condensed"'; g.fillStyle = '#ffffff'; g.textAlign = 'center'; g.fillText(num, W / 2, 520);
      g.font = '700 58px "Barlow Condensed"'; g.fillStyle = C.chiaro; a_capo_c(g, tit, W / 2, 640, W - 100, 64);
      g.font = '500 44px "Barlow"'; g.fillStyle = '#ffffff'; righe.forEach((r, i) => g.fillText(r, W / 2, 860 + i * 68));
      g.font = '600 30px "Barlow Condensed"'; g.fillStyle = C.chiaro; g.letterSpacing = '6px'; g.fillText(HD.firma, W / 2, H - 80); g.letterSpacing = '0px';
    });
  }
  if (nome.startsWith('T_podio_')) {
    const n = nome.slice(8);
    return mk(512, 300, (g, W, H) => { g.fillStyle = '#f4f4f2'; g.fillRect(0, 0, W, H); g.fillStyle = C.fondo; g.font = '700 230px "Barlow Condensed"'; g.textAlign = 'center'; g.fillText(n, W / 2, H / 2 + 82); });
  }
  if (nome === 'T_fondale') {
    return mk(1380, 720, (g, W, H) => {
      g.fillStyle = C.fondo; g.fillRect(0, 0, W, H);
      g.fillStyle = C.accento; g.fillRect(0, H - 34, W, 34);
      g.textAlign = 'center'; g.fillStyle = '#ffffff'; g.font = '700 ' + (HD.firma.length > 8 ? 160 : 190) + 'px "Barlow Condensed"'; g.letterSpacing = '18px'; g.fillText(HD.firma, W / 2, 250);
      g.letterSpacing = '4px'; g.font = '600 62px "Barlow Condensed"'; g.fillStyle = C.chiaro; g.fillText(HD.fondale[0], W / 2, 350);
      g.font = '500 46px "Barlow"'; g.fillStyle = '#ffffff'; g.letterSpacing = '0px';
      HD.fondale.slice(1).forEach((r, i) => g.fillText(r, W / 2, 440 + i * 64));
    });
  }
  if (nome === 'T_lavagna') {
    return mk(420, 600, (g, W, H) => {
      g.fillStyle = '#111214'; g.fillRect(0, 0, W, H);
      g.font = '700 120px "Barlow Condensed"'; g.textAlign = 'center';
      HD.lavagna.forEach(([t, c], i) => { g.fillStyle = c; g.fillText(t, W / 2, 128 + i * 140); });
    });
  }
  if (nome === 'T_foglio' && HD.foglio) return mk(1400, 900, HD.foglio);
  return null;
}
function a_capo_c(g, t, x, y, maxW, lh) {
  const parole = t.split(' '); let riga = '', yy = y;
  for (const p of parole) { const prova = riga ? riga + ' ' + p : p; if (g.measureText(prova).width > maxW && riga) { g.fillText(riga, x, yy); yy += lh; riga = p; } else riga = prova; }
  if (riga) g.fillText(riga, x, yy); return yy;
}

// ---------------------------------------------------------------- schermo grande: le foto del museo, una ogni 8 secondi
const SCHERMO = { tex: null, i: 0, foto: [], c: null };
function schermoFoto() {
  const c = cnv(1280, 720), g = c.getContext('2d');
  g.fillStyle = '#05070c'; g.fillRect(0, 0, 1280, 720);
  g.fillStyle = '#ffffff'; g.font = '700 96px "Barlow Condensed"'; g.textAlign = 'center'; g.fillText(HD.schermo, 640, 380);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; SCHERMO.tex = t; SCHERMO.c = c;
  const lista = DATI.schermo || [];
  Promise.all(lista.map(f => new Promise(ok => { const im = new Image(); im.onload = () => ok(im); im.onerror = () => ok(null); im.src = './' + f; }))).then(ims => {
    SCHERMO.foto = ims.filter(Boolean); if (!SCHERMO.foto.length) return;
    const gira = () => {
      const im = SCHERMO.foto[SCHERMO.i++ % SCHERMO.foto.length];
      const s = Math.max(1280 / im.width, 720 / im.height), w = im.width * s, h = im.height * s;
      g.fillStyle = '#000'; g.fillRect(0, 0, 1280, 720); g.drawImage(im, (1280 - w) / 2, (720 - h) / 2, w, h);
      const gr = g.createLinearGradient(0, 560, 0, 720); gr.addColorStop(0, 'rgba(5,10,30,0)'); gr.addColorStop(1, 'rgba(5,10,30,.85)'); g.fillStyle = gr; g.fillRect(0, 560, 1280, 160);
      g.fillStyle = '#ffffff'; g.font = '700 44px "Barlow Condensed"'; g.textAlign = 'left'; g.letterSpacing = '4px'; g.fillText(HD.schermo, 40, 686); g.letterSpacing = '0px';
      t.needsUpdate = true; sporco = true;
    };
    gira(); setInterval(gira, 8000);
  });
  return t;
}

function senzaVuoti(o) { for (const k of Object.keys(o)) if (o[k] === undefined || o[k] === null) delete o[k]; return o; }
// ---------------------------------------------------------------- arredo di una sala (geometria e luce cotte in Blender, file cifrati come la sala)
async function arredoSala(k) {
  if (!DATI.arredo || !DATI.arredo[k]) return;
  const L = 'L' + k;
  const [g, lm] = await Promise.all([caricaGLB('./' + L + '_arredo.glbx'), caricaTex('./' + L + '_lm_arredo.webp')]);
  lm.channel = 1; lm.flipY = false; lm.colorSpace = THREE.SRGBColorSpace;
  const cache = {};
  const vetro = new THREE.MeshStandardMaterial({ color: 0xeef5f7, transparent: true, opacity: 0.1, roughness: 0.02, metalness: 0, envMapIntensity: 1.4, depthWrite: false });
  const lista = []; g.scene.traverse(o => { if (o.isMesh) lista.push(o); });
  for (const o of lista) {
    const om = o.material, n = om.name || '';
    if (cache[n]) { o.material = cache[n]; continue; }
    let m;
    if (n.startsWith('A_') || n.startsWith('T_')) {
      const map = n.startsWith('T_') ? disegnoArredo(n) : om.map;
      m = M(senzaVuoti({ color: n.startsWith('T_') ? 0xffffff : om.color, map, normalMap: om.normalMap, roughness: om.roughness, roughnessMap: om.roughnessMap, metalness: Math.min(0.5, om.metalness), metalnessMap: om.metalnessMap,
              lightMap: lm, lightMapIntensity: LUCE * (HD.guadagno || 1.25), envMapIntensity: 0.6, alphaTest: om.alphaTest, side: om.side }), L);
      if (om.normalMap) m.normalScale.copy(om.normalScale);
    } else if (n.startsWith('V_')) { m = vetro; o.renderOrder = 2; o.userData.noRay = true; }
    else if (n.startsWith('S_')) { m = new THREE.MeshBasicMaterial({ map: SCHERMO.tex || schermoFoto() }); }
    else { m = om; m.metalness = Math.min(0.5, m.metalness); m.envMapIntensity = 1.0; (matLiv[L] = matLiv[L] || []).push(m); }
    cache[n] = m; o.material = m;
  }
  g.scene.traverse(o => { if (o.isMesh) { o.userData.arredo = true; o.userData.noRay = true; } });
  sala.add(g.scene);
  sporco = true;
}

// ---------------------------------------------------------------- vernice lucida sulle vetture (strato trasparente sopra il colore)
function vernice(root) {
  if (!ALTA) return;
  root.traverse(o => {
    if (!o.isMesh || Array.isArray(o.material)) return;
    const m = o.material;
    if (!m || !m.isMeshStandardMaterial || m.isMeshPhysicalMaterial || m.transparent || m.roughness > 0.62) return;
    const p = new THREE.MeshPhysicalMaterial();
    THREE.MeshStandardMaterial.prototype.copy.call(p, m);
    p.defines = { STANDARD: '', PHYSICAL: '' };
    p.clearcoat = 0.85; p.clearcoatRoughness = 0.07; p.envMapIntensity = 1.0;
    o.material = p; m.dispose();
  });
}

// ---------------------------------------------------------------- riflesso vero del pavimento (la scena vista dal basso, come in uno specchio)
var RIF = { rt: null, cam: new THREE.PerspectiveCamera(), mat: new THREE.Matrix4(), attivo: false };
function riflessoVero(m) {
  if (!RIF.rt) {
    RIF.rt = new THREE.WebGLRenderTarget(16, 16, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter });
    dimensionaRiflesso();
  }
  const prima = m.onBeforeCompile, chiave = m.customProgramCacheKey;
  m.onBeforeCompile = (sh, r) => {
    prima(sh, r);
    sh.uniforms.tRifl = { value: RIF.rt.texture }; sh.uniforms.mRifl = { value: RIF.mat }; sh.uniforms.fRifl = { value: HD.riflesso || 0.5 };
    sh.fragmentShader = 'uniform sampler2D tRifl; uniform mat4 mRifl; uniform float fRifl;\n' + sh.fragmentShader.replace('#include <opaque_fragment>', `
      {
        vec4 cR = mRifl * vec4( vBpW, 1.0 );
        vec2 uvR = cR.xy / cR.w + normal.xz * 0.025;
        float lod = clamp( roughnessFactor * 9.0, 0.0, 6.0 );
        vec3 rif = textureLod( tRifl, uvR, lod ).rgb;
        float fres = 0.05 + 0.95 * pow( 1.0 - saturate( dot( normal, normalize( vViewPosition ) ) ), 4.0 );
        outgoingLight += rif * fRifl * fres * ( 1.0 - smoothstep( 0.2, 0.75, roughnessFactor ) );
      }
      #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => chiave() + '-rifl';
  m.needsUpdate = true;
  PAVIMENTI.push(m); RIF.attivo = true;
}
function dimensionaRiflesso() {
  if (!RIF || !RIF.rt) return;
  const s = renderer.getDrawingBufferSize(new THREE.Vector2());
  RIF.rt.setSize(Math.max(64, Math.round(s.x * 0.5)), Math.max(64, Math.round(s.y * 0.5)));
}
const _vR = { p: new THREE.Vector3(), t: new THREE.Vector3(), u: new THREE.Vector3(), d: new THREE.Vector3() };
function aggiornaRiflesso(cam) {
  const c = RIF.cam;
  c.copy(cam, false);
  cam.getWorldPosition(_vR.p); cam.getWorldDirection(_vR.d);
  _vR.t.copy(_vR.p).add(_vR.d);
  c.position.set(_vR.p.x, -_vR.p.y, _vR.p.z);
  _vR.u.set(0, 1, 0).applyQuaternion(cam.quaternion); _vR.u.y *= -1;
  c.up.copy(_vR.u); c.lookAt(_vR.t.x, -_vR.t.y, _vR.t.z);
  c.projectionMatrix.copy(cam.projectionMatrix); c.updateMatrixWorld(); c.matrixWorldInverse.copy(c.matrixWorld).invert();
  RIF.mat.set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse);
  const nascosti = [];
  sala.traverse(o => { if (o.isMesh && o.userData.pavimento && o.visible) { o.visible = false; nascosti.push(o); } });
  const tm = renderer.toneMapping; renderer.toneMapping = THREE.NoToneMapping;
  renderer.setRenderTarget(RIF.rt); renderer.clear(); renderer.render(scene, c); renderer.setRenderTarget(null);
  renderer.toneMapping = tm;
  for (const o of nascosti) o.visible = true;
}

// ---------------------------------------------------------------- effetti: ombre di contatto (N8AO), bagliore, toni
async function preparaEffetti() {
  if (!ALTA) return;
  try {
    const [pp, n8] = await Promise.all([import('postprocessing'), import('n8ao')]);
    const w = innerWidth, h = innerHeight;
    const comp = new pp.EffectComposer(renderer, { frameBufferType: THREE.HalfFloatType, multisampling: Math.min(4, renderer.capabilities.maxSamples || 0) });
    comp.addPass(new pp.RenderPass(scene, camera));
    const ao = new n8.N8AOPostPass(scene, camera, w, h);
    Object.assign(ao.configuration, { aoRadius: 1.6, distanceFalloff: 0.8, intensity: 2.4, aoSamples: 16, denoiseSamples: 8, denoiseRadius: 10, halfRes: true, gammaCorrection: false, color: new THREE.Color(0x0a0c12) });
    comp.addPass(ao);
    const bloom = new pp.BloomEffect({ intensity: 0.55, luminanceThreshold: 0.92, luminanceSmoothing: 0.12, mipmapBlur: true, radius: 0.7 });
    const toni = new pp.ToneMappingEffect({ mode: pp.ToneMappingMode.NEUTRAL });
    comp.addPass(new pp.EffectPass(camera, bloom, toni));
    renderer.toneMapping = THREE.NoToneMapping;
    comp.setSize(innerWidth, innerHeight, false);
    PP = { comp, ao };
    sporco = true;
    console.log('Effetti accesi (qualità alta)');
  } catch (e) { console.error('Effetti non disponibili:', e); PP = null; }
}
function ridimensionaQualita() {
  if (PP) { PP.comp.setSize(innerWidth, innerHeight, false); }
  dimensionaRiflesso();
}
function renderizza() {
  if (PANO.attivo) { const tm = renderer.toneMapping; renderer.toneMapping = THREE.NoToneMapping; PANO.cam.rotation.set(clamp(pitch, -1.3, 1.3), yaw, 0, 'YXZ'); PANO.cam.aspect = camera.aspect; PANO.cam.fov = camera.fov; PANO.cam.updateProjectionMatrix(); renderer.render(PANO.scena, PANO.cam); renderer.toneMapping = tm; return; }
  if (ALTA && RIF.attivo && stato !== 'pannello' && stato !== 'carica') aggiornaRiflesso(camera);
  if (PP) PP.comp.render(); else renderer.render(scene, camera);
}

// ---------------------------------------------------------------- vista HD: panorami a 360° calcolati in Blender (come una foto)
const PANO = { attivo: false, scena: new THREE.Scene(), cam: new THREE.PerspectiveCamera(60, 1, 0.1, 100), sfera: null, vicino: null, dove: null };
PANO.cam.rotation.order = 'YXZ';
function controllaPanorami() {
  if (!DATI.panorami || PANO.attivo) return;
  let best = null, bd = 3.2;
  if (stato === 'libero') for (const p of DATI.panorami) { const d = Math.hypot(pos.x - p.x, pos.z - p.z); if (d < bd) { bd = d; best = p; } }
  if (best !== PANO.vicino) { PANO.vicino = best; $('btnVista').hidden = !best; }
}
async function apriPanorama(p) {
  piccola('Arriva la vista HD…');
  const t = await caricaTex('./' + p.file); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = ANISO;
  if (PANO.sfera) { PANO.scena.remove(PANO.sfera); PANO.sfera.material.map.dispose(); }
  const g = new THREE.SphereGeometry(50, 96, 48); g.scale(-1, 1, 1);
  PANO.sfera = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map: t, toneMapped: false }));
  PANO.sfera.rotation.y = p.giro || 0;
  PANO.scena.add(PANO.sfera);
  PANO.attivo = true; PANO.dove = { x: pos.x, z: pos.z }; stato = 'pano';
  mostraEtichetta(null);                       // l'etichetta dell'auto vicina («Tocca per vedere») non resta sopra la vista HD
  $('joy').hidden = true; $('btnGuida').hidden = true; $('btnVista').hidden = true; $('btnChiudiVista').hidden = false;
  piccola('Vista HD: trascina per guardarti intorno'); setTimeout(() => piccola(''), 2600);
  sporco = true;
}
function chiudiPanorama() {
  if (!PANO.attivo) return;
  PANO.attivo = false; stato = 'libero';
  $('joy').hidden = false; $('btnGuida').hidden = false; $('btnChiudiVista').hidden = true; PANO.vicino = null;
  sporco = true;
}

// ---------------------------------------------------------------- foto: l'inquadratura attuale a risoluzione doppia, da salvare
async function scattaFoto() {
  const prima = pr, w = innerWidth, h = innerHeight;
  piccola('Scatto la foto…');
  await new Promise(r => setTimeout(r, 30));
  renderer.setPixelRatio(Math.min(3, prima * 2)); renderer.setSize(w, h, false); if (PP) PP.comp.setSize(w, h, false); dimensionaRiflesso();
  disegna(0);
  const url = canvas.toDataURL('image/jpeg', 0.93);
  renderer.setPixelRatio(prima); renderer.setSize(w, h, false); if (PP) PP.comp.setSize(w, h, false); dimensionaRiflesso();
  sporco = true;
  const a = document.createElement('a'); a.href = url; a.download = HD.fileFoto; document.body.appendChild(a); a.click(); a.remove();
  piccola('Foto salvata'); setTimeout(() => piccola(''), 2000);
}

function avviaQualita() {
  if (!QUALITA_ATTIVA) return;
  const hd = $('btnHD');
  if (hd) {
    hd.hidden = false; hd.classList.toggle('attivo', ALTA); hd.title = ALTA ? 'Qualità alta accesa' : 'Qualità alta spenta';
    hd.onclick = () => { try { localStorage.setItem('tf1_qualita', ALTA ? 'bassa' : 'alta'); } catch (e) { } const u = new URL(location.href); u.searchParams.delete('q'); location.href = u.toString(); };
  }
  if ($('btnFoto')) { $('btnFoto').hidden = false; $('btnFoto').onclick = scattaFoto; }
  if ($('btnVista')) $('btnVista').onclick = () => { if (PANO.vicino) apriPanorama(PANO.vicino); };
  if ($('btnChiudiVista')) $('btnChiudiVista').onclick = chiudiPanorama;
  setInterval(controllaPanorami, 400);
}
