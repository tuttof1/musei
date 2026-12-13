// ------------------------------------------------------------------ QUALITÀ (v2 per il motore «a sale e piani»): copia adattata di officina/motore/qualita.js
// Materiali veri (Poly Haven, CC0), arredo cotto con la luce, effetti, riflesso del pavimento, vernice lucida, vista HD e foto.
// Su telefono gli effetti pesanti restano spenti (si accendono col tasto HD).
const QUALITA_ATTIVA = !!DATI.qualita;
const QD = DATI.qual || {};
const ALTA = (() => {
  if (!QUALITA_ATTIVA) return false;
  const q = parametri.get('q');
  if (q === 'alta') return true; if (q === 'bassa') return false;
  try { const s = localStorage.getItem('tf1_qualita'); if (s) return s === 'alta'; } catch (e) { }
  return !mobile;
})();
var PP = null;
const PAVIMENTI = [];
const GUADAGNO_ARREDO = QD.guadagno_arredo || 1.3;

// ---------------------------------------------------------------- materiali veri su pavimento e pareti
function trama(url, srgb, rip) {
  return caricaTex(url).then(t => { t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rip, rip); t.anisotropy = ANISO; t.needsUpdate = true; return t; });
}
const PBR = {};
async function preparaPBR() {
  if (!QUALITA_ATTIVA) return;
  try {
    const rp = 1 / (QD.metri_pav || 3), rm = 1 / (QD.metri_muro || 2.5);
    [PBR.pd, PBR.pn, PBR.pr, PBR.mu] = await Promise.all([trama('./pbr_pav_diff.webp', true, rp), trama('./pbr_pav_nor.webp', false, rp), trama('./pbr_pav_rough.webp', false, rp), trama('./pbr_muro.webp', true, rm)]);
  } catch (e) { console.error('Materiali veri non arrivati:', e); }
}
{
  const vecchio = MUSEO.materiale.bind(MUSEO);
  MUSEO.materiale = (k, base, col, lm) => {
    if (!QUALITA_ATTIVA || !PBR.pd) return vecchio(k, base, col, lm);
    const L = 'L' + k;
    if (base === 'pavimento') {
      const m = M({ color: QD.tinta_pav || 0xffffff, map: PBR.pd, normalMap: PBR.pn, roughnessMap: PBR.pr, roughness: QD.rough_pav || 1.0, metalness: 0,
        lightMap: lm, lightMapIntensity: LUCE * (QD.guadagno_pav || 1.0), envMapIntensity: QD.env_pav || 0.4 }, L);
      m.normalScale.set(0.55, 0.55);
      if (ALTA) riflessoVero(m);
      return m;
    }
    if (base === 'pareti' || base === 'soffitto' || base === 'colonne') {
      const m = vecchio(k, base, col, lm);
      if (m.isMeshBasicMaterial && !(col && QD.pareti_senza_trama && QD.pareti_senza_trama.includes(col.getHexString()))) { m.map = PBR.mu; m.needsUpdate = true; }
      return m;
    }
    return vecchio(k, base, col, lm);
  };
}

// ---------------------------------------------------------------- arredo della sala (geometria e luce cotte in Blender)
async function arredoLivello(k) {
  if (!DATI.arredo || !DATI.arredo[k]) return;
  const L = 'L' + k;
  const [g, lm] = await Promise.all([caricaGLB('./' + L + '_arredo.glb'), caricaTex('./' + L + '_lm_arredo.webp')]);
  lm.channel = 1; lm.flipY = false; lm.colorSpace = THREE.SRGBColorSpace;
  const cache = {};
  const vetro = new THREE.MeshStandardMaterial({ color: 0xeef5f7, transparent: true, opacity: 0.1, roughness: 0.02, metalness: 0, envMapIntensity: 1.4, depthWrite: false });
  (matLiv[L] = matLiv[L] || []).push(vetro);
  const lista = []; g.scene.traverse(o => { if (o.isMesh) lista.push(o); });
  for (const o of lista) {
    const om = o.material, n = om.name || '';
    if (cache[n]) { o.material = cache[n]; continue; }
    let m;
    if (n.startsWith('A_') || n.startsWith('T_')) {
      const map = n.startsWith('T_') ? disegnoArredo(n) : om.map;
      m = M(senzaVuoti({ color: n.startsWith('T_') ? 0xffffff : om.color, map, normalMap: om.normalMap, roughness: om.roughness, roughnessMap: om.roughnessMap, metalness: Math.min(0.5, om.metalness), metalnessMap: om.metalnessMap,
              lightMap: lm, lightMapIntensity: LUCE * GUADAGNO_ARREDO * (n.startsWith('T_') ? (QD.guadagno_disegni || 1.0) : 1.0), envMapIntensity: 0.6, alphaTest: om.alphaTest, side: om.side }), L);
      if (om.normalMap) m.normalScale.copy(om.normalScale);
    } else if (n.startsWith('V_')) { m = vetro; o.renderOrder = 2; o.userData.noRay = true; }
    else if (n.startsWith('S_')) { m = new THREE.MeshBasicMaterial({ map: schermoDi(n, k), toneMapped: true }); }
    else { m = om; m.metalness = Math.min(0.5, m.metalness); m.envMapIntensity = 1.0; matLiv[L].push(m); }
    cache[n] = m; o.material = m;
  }
  g.scene.traverse(o => { if (o.isMesh) { o.userData.arredo = true; o.userData.noRay = true; } });
  g.scene.userData.lmArredo = lm;
  sala.add(g.scene);
  return g.scene;
}

// ---------------------------------------------------------------- memoria (telefono): luce in alta definizione e arredo solo nella sala dove si è e nelle vicine;
// le sale lontane restano con la luce leggera (512) e senza arredo. Con una sola sala si carica tutto subito.
const LUCE_LIV = {}, ARR = {};
const LMSUF = (QUALITA_ATTIVA && NL > 1) ? '_p' : '';
function registraLuce(k, LM, mats) {
  const r = LUCE_LIV[k] = { mats: [], piccole: LM, hd: null, stato: LMSUF ? 'piccola' : 'hd' };
  for (const m of mats) for (const [c, t] of Object.entries(LM)) if (m.lightMap === t) { r.mats.push([m, c]); break; }
}
function liberaGruppo(gr, k) {
  const via = new Set();
  gr.traverse(o => {
    if (o.geometry) o.geometry.dispose();
    for (const m of (o.material ? (Array.isArray(o.material) ? o.material : [o.material]) : [])) {
      via.add(m);
      for (const v of Object.values(m)) if (v && v.isTexture && !Object.values(SCHERMI).some(S => S.t === v) && !(typeof SIM !== 'undefined' && SIM.includes(v))) v.dispose();
      m.dispose();
    }
  });
  const L = 'L' + k; if (matLiv[L]) matLiv[L] = matLiv[L].filter(m => !via.has(m));
}
async function alzaLivello(k, soloArredo) {
  const r = LUCE_LIV[k], L = 'L' + k, compiti = [];
  if (r && r.stato === 'piccola' && !soloArredo) compiti.push((async () => {
    r.stato = 'arriva';
    try {
      const nomi = ['pavimento', 'pareti', 'pedane', 'soffitto'];
      const tex = await Promise.all(nomi.map(n => caricaTex('./' + L + '_lm_' + n + '.webp')));
      if (r.stato !== 'arriva') { tex.forEach(t => t.dispose()); return; }
      const hd = {};
      nomi.forEach((n, i) => { const t = tex[i]; t.channel = 1; t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = ANISO; hd[n] = t; });
      hd.colonne = hd.pareti; r.hd = hd;
      for (const [m, c] of r.mats) m.lightMap = hd[c];
      r.stato = 'hd'; sporco = true;
    } catch (e) { r.stato = 'piccola'; console.error('Luce HD non arrivata:', L, e); }
  })());
  const a = ARR[k] || (ARR[k] = { stato: 'no' });
  if (a.stato === 'no' && DATI.arredo && DATI.arredo[k]) compiti.push((async () => {
    a.stato = 'arriva';
    try {
      const gr = await arredoLivello(k);
      if (a.stato !== 'arriva') { sala.remove(gr); liberaGruppo(gr, k); return; }
      a.gruppo = gr; a.stato = 'si'; sporco = true;
      for (const m of matLiv[L] || []) if (envLiv[k]) { m.envMap = envLiv[k]; m.needsUpdate = true; }
    } catch (e) { a.stato = 'no'; console.error('Arredo non arrivato:', L, e); }
  })());
  await Promise.all(compiti);
}
function abbassaLivello(k, soloLuce) {
  const r = LUCE_LIV[k];
  if (r && LMSUF) {
    if (r.stato === 'hd') { for (const [m, c] of r.mats) m.lightMap = r.piccole[c]; for (const [n, t] of Object.entries(r.hd)) if (n !== 'colonne') t.dispose(); r.hd = null; sporco = true; }
    r.stato = 'piccola';
  }
  const a = ARR[k];
  if (a && NL > 1 && !soloLuce) {
    if (a.stato === 'si') { sala.remove(a.gruppo); liberaGruppo(a.gruppo, k); a.gruppo = null; sporco = true; console.log('Arredo della sala ' + (k + 1) + ' tolto dalla memoria'); }
    a.stato = 'no';
  }
}
function gestisciMemoria(k, tappa) {
  for (let j = 0; j < NL; j++) {
    const d = Math.abs(j - k), serve = tappa && tappa.livello === j;
    // luce in alta definizione solo nella sala dove si è; arredo anche nelle vicine (si vede dai varchi)
    if (d === 0 || serve) alzaLivello(j); else if (d === 1) { abbassaLivello(j, true); alzaLivello(j, true); } else abbassaLivello(j);
  }
}
function senzaVuoti(o) { for (const k of Object.keys(o)) if (o[k] === undefined || o[k] === null) delete o[k]; return o; }
function a_capo_c(g, t, x, y, maxW, lh) {
  const parole = t.split(' '); let riga = '', yy = y;
  for (const p of parole) { const prova = riga ? riga + ' ' + p : p; if (g.measureText(prova).width > maxW && riga) { g.fillText(riga, x, yy); yy += lh; riga = p; } else riga = prova; }
  if (riga) g.fillText(riga, x, yy); return yy;
}
// i disegni sull'arredo arrivano dal glb con le uv del glTF (in alto v = 0): la trama non va capovolta
const disegnoTex = (w, h, f) => { const t = testo(w, h, f); t.flipY = false; return t; };

// ---------------------------------------------------------------- schermi: le foto della sala, una ogni 8 secondi (con autore e licenza)
const SCHERMI = {};
function schermoFoto(chiave, titolo, lista) {
  if (SCHERMI[chiave]) return SCHERMI[chiave].t;
  const c = cnv(1280, 720), g = c.getContext('2d');
  g.fillStyle = '#05070c'; g.fillRect(0, 0, 1280, 720);
  g.fillStyle = '#ffffff'; g.font = '700 84px "Barlow Condensed"'; g.textAlign = 'center'; g.fillText(titolo, 640, 380);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.flipY = false;
  const S = SCHERMI[chiave] = { t, i: 0 };
  Promise.all((lista || []).map(f => new Promise(ok => { const im = new Image(); im.onload = () => ok([im, f]); im.onerror = () => ok(null); im.src = './' + f.file; }))).then(ims => {
    const foto = ims.filter(Boolean); if (!foto.length) return;
    const gira = () => {
      const [im, f] = foto[S.i++ % foto.length];
      const s = Math.max(1280 / im.width, 720 / im.height), w = im.width * s, h = im.height * s;
      g.fillStyle = '#000'; g.fillRect(0, 0, 1280, 720); g.drawImage(im, (1280 - w) / 2, (720 - h) / 2, w, h);
      const gr = g.createLinearGradient(0, 520, 0, 720); gr.addColorStop(0, 'rgba(5,8,12,0)'); gr.addColorStop(1, 'rgba(5,8,12,.88)'); g.fillStyle = gr; g.fillRect(0, 520, 1280, 200);
      g.textAlign = 'left'; g.fillStyle = '#ffffff'; g.font = '700 40px "Barlow Condensed"'; g.letterSpacing = '3px'; g.fillText(f.dida || titolo, 40, 660); g.letterSpacing = '0px';
      g.font = '500 20px "Barlow"'; g.fillStyle = 'rgba(255,255,255,.8)'; g.fillText('Foto: ' + f.autore + ' · ' + f.licenza + ' · Wikimedia Commons', 40, 696);
      t.needsUpdate = true; sporco = true;
    };
    gira(); setInterval(gira, 8000);
  });
  return t;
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
    p.clearcoat = 0.85; p.clearcoatRoughness = 0.07; p.envMapIntensity = 1.0; p.metalness = Math.min(0.5, p.metalness);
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
  m.envMapIntensity = (QD.riflessi || 0.8) * 0.45;
  const prima = m.onBeforeCompile, chiave = m.customProgramCacheKey;
  m.onBeforeCompile = (sh, r) => {
    prima(sh, r);
    sh.uniforms.tRifl = { value: RIF.rt.texture }; sh.uniforms.mRifl = { value: RIF.mat }; sh.uniforms.fRifl = { value: QD.forza_riflesso || 0.55 };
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
  const y0 = Y(livelloDiY(_vR.p.y - OCCHI + 0.5, _vR.p.x));   // il pavimento del livello in cui si è
  c.position.set(_vR.p.x, 2 * y0 - _vR.p.y, _vR.p.z);
  _vR.u.set(0, 1, 0).applyQuaternion(cam.quaternion); _vR.u.y *= -1;
  c.up.copy(_vR.u); c.lookAt(_vR.t.x, 2 * y0 - _vR.t.y, _vR.t.z);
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
    comp.setSize(w, h, false);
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
  if (ALTA && RIF.attivo && (stato === 'libero' || stato === 'giro' || stato === 'osserva' || stato === 'volo' || stato === 'corsa')) aggiornaRiflesso(camera);
  if (PP) PP.comp.render(); else renderer.render(scene, camera);
}

// ---------------------------------------------------------------- vista HD: panorami a 360° calcolati in Blender (come una foto)
const PANO = { attivo: false, scena: new THREE.Scene(), cam: new THREE.PerspectiveCamera(60, 1, 0.1, 100), sfera: null, vicino: null, dove: null };
PANO.cam.rotation.order = 'YXZ';
function controllaPanorami() {
  if (!DATI.panorami || PANO.attivo) return;
  let best = null, bd = 3.4;
  if (stato === 'libero') for (const p of DATI.panorami) { if (Math.abs(Y(p.livello || 0) - quotaPiano) > 0.8) continue; const d = Math.hypot(pos.x - p.x, pos.z - p.z); if (d < bd) { bd = d; best = p; } }
  if (best !== PANO.vicino) { PANO.vicino = best; $('btnVista').hidden = !best; }
}
async function apriPanorama(p) {
  piccola('Arriva la vista HD…');
  const t = await caricaTex('./' + p.file); t.colorSpace = THREE.SRGBColorSpace; t.mapping = THREE.EquirectangularReflectionMapping; t.anisotropy = ANISO;
  if (PANO.sfera) { PANO.scena.remove(PANO.sfera); PANO.sfera.material.map.dispose(); }
  const g = new THREE.SphereGeometry(50, 96, 48); g.scale(-1, 1, 1);
  PANO.sfera = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map: t, toneMapped: false }));
  PANO.sfera.rotation.y = p.giro || 0;
  PANO.scena.add(PANO.sfera);
  PANO.attivo = true; PANO.dove = { stato, yaw, pitch }; stato = 'pano';
  mostraEtichetta(null); document.body.classList.add('vistaHD');   // niente etichette delle vetture mentre la vista è aperta
  $('joy').hidden = true; $('btnGuida').hidden = true; $('btnVista').hidden = true; $('btnChiudiVista').hidden = false;
  piccola('Vista HD: trascina per guardarti intorno'); setTimeout(() => piccola(''), 2600);
  sporco = true;
}
function chiudiPanorama() {
  if (!PANO.attivo) return;
  PANO.attivo = false; stato = 'libero'; document.body.classList.remove('vistaHD');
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
  const a = document.createElement('a'); a.href = url; a.download = 'tutto-f1-' + (QD.nome_foto || 'museo') + '.jpg'; document.body.appendChild(a); a.click(); a.remove();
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
  preparaEffetti();
}

// ---------------------------------------------------------------- ostacoli dell'arredo: per chi cammina (joystick) e per la visita guidata
for (const [k, lista] of Object.entries(DATI.ostacoli || {})) for (const [x, z, r] of lista) MUSEO.cerchi.push([x, z, r, Y(+k) - 1, Y(+k) + 8]);
// la visita guidata gira attorno a pedane, paletti e arredo: ogni tratto bloccato si piega fuori dall'ostacolo (fino a 4 volte)
function bloccoSu(a, b, quota) {
  const obs = ostacoli(quota);
  const L = Math.hypot(b.x - a.x, b.z - a.z), n = Math.max(2, Math.ceil(L / 0.4));
  for (let i = 1; i < n; i++) {
    const t = i / n, x = a.x + (b.x - a.x) * t, z = a.z + (b.z - a.z) * t;
    for (const [ox, oz, r] of obs) {
      if (Math.hypot(a.x - ox, a.z - oz) < r || Math.hypot(b.x - ox, b.z - oz) < r) continue;
      const d = Math.hypot(x - ox, z - oz); if (d < r) return { t, ox, oz, r, d };
    }
  }
  return null;
}
function aggira(pts, quota, prof = 0) {
  if (prof > 4) return pts;
  const out = [pts[0]];
  for (let i = 1; i < pts.length; i++) {
    const a = out[out.length - 1], b = pts[i], c = bloccoSu(a, b, quota);
    if (!c) { out.push(b); continue; }
    const m = a.clone().lerp(b, c.t);
    let ux = m.x - c.ox, uz = m.z - c.oz, d = Math.hypot(ux, uz);
    if (d < 1e-3) { ux = -(b.z - a.z); uz = b.x - a.x; d = Math.hypot(ux, uz) || 1; }
    m.x = c.ox + ux / d * (c.r + 0.5); m.z = c.oz + uz / d * (c.r + 0.5);
    const meta = aggira([a, m, b], quota, prof + 1);
    out.push(...meta.slice(1));
  }
  return out;
}
// ---------------------------------------------------------------- schermi con grafiche nostre (anni, nomi e numeri veri), una ogni 7 secondi
function schermoGrafico(chiave, slides, colore = '#ffffff') {
  if (SCHERMI[chiave]) return SCHERMI[chiave].t;
  const c = cnv(1280, 720), g = c.getContext('2d');
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.flipY = false;
  const S = SCHERMI[chiave] = { t, i: 0 };
  const gira = () => {
    const sl = slides[S.i++ % slides.length], col = sl.colore || colore;
    const gr = g.createLinearGradient(0, 0, 1280, 720); gr.addColorStop(0, '#0b0d12'); gr.addColorStop(1, '#1c1f27'); g.fillStyle = gr; g.fillRect(0, 0, 1280, 720);
    g.fillStyle = col; g.fillRect(0, 0, 1280, 14); g.fillRect(70, 90, 12, 120);
    g.textAlign = 'left'; g.fillStyle = col; g.font = '600 40px "Barlow Condensed"'; g.letterSpacing = '8px'; g.fillText((sl.kicker || '').toUpperCase(), 110, 130); g.letterSpacing = '0px';
    g.fillStyle = '#ffffff'; let fs = 104; g.font = '700 ' + fs + 'px "Barlow Condensed"'; while (g.measureText(sl.titolo).width > 1100 && fs > 50) { fs -= 4; g.font = '700 ' + fs + 'px "Barlow Condensed"'; } g.fillText(sl.titolo, 106, 220);
    if (sl.grande) { g.fillStyle = col; g.font = '700 230px "Barlow Condensed"'; g.textAlign = 'right'; g.fillText(sl.grande, 1210, 640); g.textAlign = 'left'; }
    g.fillStyle = 'rgba(255,255,255,.88)'; g.font = '500 40px "Barlow"';
    let y = 320; for (const r of (sl.righe || [])) { y = a_capo(g, r, 110, y, sl.grande ? 760 : 1060, 50) + 12; }
    g.fillStyle = 'rgba(255,255,255,.45)'; g.font = '500 20px "Barlow"'; g.fillText(sl.fonte || 'Dati: Jolpica-F1 e Wikipedia inglese', 110, 690);
    t.needsUpdate = true; sporco = true;
  };
  gira(); setInterval(gira, 7000);
  return t;
}
