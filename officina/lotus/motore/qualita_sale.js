
// ------------------------------------------------------------------ QUALITÀ (v2 dei musei a sale): porta del modulo qualità della Williams v4
// (officina/motore/qualita.js, che resta com'è): materiali veri (Poly Haven, CC0), arredo cotto con la luce della sala, effetti, riflesso vero
// del pavimento, vernice lucida, vista HD (panorami calcolati in Blender), foto. Su telefono gli effetti pesanti restano spenti (tasto HD).
const QUALITA = DATI.qualita || {};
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
const GUADAGNO_ARREDO = QUALITA.guadagno_arredo || 1.0;
// ostacoli dell'arredo (cerchi x, z, r, altezza): non si attraversano camminando, con la visita guidata o con l'inquadratura
const OST_ARREDO = [];
for (const lista of Object.values(DATI.ostacoli || {})) for (const [x, z, r, h] of lista) { OST_ARREDO.push([x, z, r, h]); MUSEO.cerchi.push([x, z, r, 0, 0]); }

// ---------------------------------------------------------------- materiali veri su pavimento e pareti (trame Poly Haven CC0, nella cartella del museo)
function trama(url, srgb, rip) {
  return caricaTex(url).then(t => { t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rip, rip); t.anisotropy = ANISO; t.needsUpdate = true; return t; });
}
const PBR = {};
function pbr(quale) {
  if (!PBR[quale]) {
    const d = (DATI.pbr || {})[quale]; if (!d) return Promise.resolve(null);
    PBR[quale] = Promise.all([d.diff ? trama('./' + d.diff, true, d.rip) : null, d.nor ? trama('./' + d.nor, false, d.rip) : null, d.rough ? trama('./' + d.rough, false, d.rip) : null]).then(([diff, nor, rough]) => ({ diff, nor, rough, d }));
  }
  return PBR[quale];
}
// il pavimento: grana vera (colore, rilievo e lucentezza) e, con l'HD, il riflesso vero
function pavimentoVero(m, quale) {
  pbr(quale).then(t => {
    if (!t) return;
    if (t.diff) m.map = t.diff;
    if (t.nor) { m.normalMap = t.nor; m.normalScale.set(t.d.rilievo || 0.5, t.d.rilievo || 0.5); }
    if (t.rough) { m.roughnessMap = t.rough; m.roughness = t.d.ruvido || 1.0; }
    if (t.d.tinta) m.color.set(t.d.tinta);
    m.needsUpdate = true; sporco = true;
  });
  if (ALTA) riflessoVero(m);
}
// le pareti: l'intonaco (la grana moltiplica il colore della parete)
function muroVero(m, quale = 'muro') {
  pbr(quale).then(t => { if (!t || !t.diff) return; m.map = t.diff; m.needsUpdate = true; sporco = true; });
}

// ---------------------------------------------------------------- schermo grande: le foto della sala, una ogni 8 secondi
const SCHERMO = { tex: null, i: 0, foto: [] };
function schermoFoto() {
  const W = 1280, H = 720, c = cnv(W, H), g = c.getContext('2d'), titolo = QUALITA.schermo_titolo || MUSEO.nome || '';
  g.fillStyle = '#05070c'; g.fillRect(0, 0, W, H);
  g.fillStyle = '#ffffff'; g.font = '700 88px "Barlow Condensed"'; g.textAlign = 'center'; g.fillText(titolo, W / 2, 380);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; SCHERMO.tex = t;
  const lista = DATI.schermo || [];
  Promise.all(lista.map(f => new Promise(ok => { const im = new Image(); im.onload = () => ok(im); im.onerror = () => ok(null); im.src = './' + f; }))).then(ims => {
    SCHERMO.foto = ims.filter(Boolean); if (!SCHERMO.foto.length) return;
    const gira = () => {
      const im = SCHERMO.foto[SCHERMO.i++ % SCHERMO.foto.length];
      const s = Math.max(W / im.width, H / im.height), w = im.width * s, h = im.height * s;
      g.fillStyle = '#000'; g.fillRect(0, 0, W, H); g.drawImage(im, (W - w) / 2, (H - h) / 2, w, h);
      const gr = g.createLinearGradient(0, 560, 0, 720); gr.addColorStop(0, 'rgba(5,5,5,0)'); gr.addColorStop(1, 'rgba(5,5,5,.85)'); g.fillStyle = gr; g.fillRect(0, 560, W, 160);
      g.fillStyle = '#ffffff'; g.font = '700 44px "Barlow Condensed"'; g.textAlign = 'left'; g.letterSpacing = '4px'; g.fillText(titolo, 40, 686); g.letterSpacing = '0px';
      t.needsUpdate = true; sporco = true;
    };
    gira(); setInterval(gira, 8000);
  });
  return t;
}

function senzaVuoti(o) { for (const k of Object.keys(o)) if (o[k] === undefined || o[k] === null) delete o[k]; return o; }
// ---------------------------------------------------------------- arredo della sala (geometria e luce cotte in Blender)
async function arredoSala(k) {
  if (!DATI.arredo || !DATI.arredo.includes(k)) return;
  const L = 'L' + k;
  const [g, lm] = await Promise.all([caricaGLB('./arredo_' + L + '.glb'), caricaTex('./' + L + '_lm_arredo.webp')]);
  lm.channel = 1; lm.flipY = false; lm.colorSpace = THREE.SRGBColorSpace;
  const cache = {};
  const vetro = new THREE.MeshStandardMaterial({ name: 'V_vetro', color: 0xeef5f7, transparent: true, opacity: 0.1, roughness: 0.02, metalness: 0, envMapIntensity: 1.4, depthWrite: false });
  const lista = []; g.scene.traverse(o => { if (o.isMesh) lista.push(o); });
  for (const o of lista) {
    const om = o.material, n = om.name || '';
    if (cache[n]) { o.material = cache[n]; continue; }
    let m;
    if (n.startsWith('A_') || n.startsWith('T_')) {
      const map = n.startsWith('T_') ? MUSEO.disegnoArredo(n) : om.map;
      m = M(senzaVuoti({ color: n.startsWith('T_') ? 0xffffff : om.color, map, normalMap: om.normalMap, roughness: om.roughness, roughnessMap: om.roughnessMap, metalness: Math.min(0.5, om.metalness), metalnessMap: om.metalnessMap,
              lightMap: lm, lightMapIntensity: LUCE * GUADAGNO_ARREDO, envMapIntensity: 0.6, alphaTest: om.alphaTest, side: om.side }), L);
      if (om.normalMap) m.normalScale.copy(om.normalScale);
    } else if (n.startsWith('V_')) { m = vetro; o.renderOrder = 2; }
    else if (n.startsWith('S_')) { m = new THREE.MeshBasicMaterial({ map: SCHERMO.tex || schermoFoto(), toneMapped: false }); }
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
    p.clearcoat = 0.85; p.clearcoatRoughness = 0.07; p.envMapIntensity = m.envMapIntensity;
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
    sh.uniforms.tRifl = { value: RIF.rt.texture }; sh.uniforms.mRifl = { value: RIF.mat }; sh.uniforms.fRifl = { value: QUALITA.forza_riflesso || 0.55 };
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
    Object.assign(ao.configuration, { aoRadius: 1.6, distanceFalloff: 0.8, intensity: QUALITA.ao || 2.4, aoSamples: 16, denoiseSamples: 8, denoiseRadius: 10, halfRes: true, gammaCorrection: false, color: new THREE.Color(0x0a0c12) });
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
  if (PP) PP.comp.setSize(innerWidth, innerHeight, false);
  dimensionaRiflesso();
}
function renderizza() {
  if (PANO.attivo) { const tm = renderer.toneMapping; renderer.toneMapping = THREE.NoToneMapping; PANO.cam.rotation.copy(camera.rotation); PANO.cam.aspect = camera.aspect; PANO.cam.fov = camera.fov; PANO.cam.updateProjectionMatrix(); renderer.render(PANO.scena, PANO.cam); renderer.toneMapping = tm; return; }
  if (ALTA && RIF.attivo && stato !== 'carica' && stato !== 'pannello' && stato !== 'corsa') aggiornaRiflesso(camera);
  if (PP) PP.comp.render(); else renderer.render(scene, camera);
}

// ---------------------------------------------------------------- vista HD: panorami a 360° calcolati in Blender (come una foto)
const PANO = { attivo: false, scena: new THREE.Scene(), cam: new THREE.PerspectiveCamera(60, 1, 0.1, 100), sfera: null, vicino: null };
PANO.cam.rotation.order = 'YXZ';
function controllaPanorami() {
  if (!DATI.panorami || PANO.attivo) return;
  let best = null, bd = 3.2;
  if (stato === 'libero') for (const p of DATI.panorami) { const d = Math.hypot(pos.x - p.x, pos.z - p.z); if (d < bd) { bd = d; best = p; } }
  if (best !== PANO.vicino) { PANO.vicino = best; $('btnVista').hidden = !best; }
}
async function apriPanorama(p) {
  piccola('Arriva la vista HD…');
  let t;
  try { t = await caricaTex('./' + p.file); } catch (e) { piccola('La vista HD non si riesce a caricare', true); return; }
  if (stato !== 'libero') { piccola(''); return; }
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = ANISO;
  if (PANO.sfera) { PANO.scena.remove(PANO.sfera); PANO.sfera.material.map.dispose(); }
  const g = new THREE.SphereGeometry(50, 96, 48); g.scale(-1, 1, 1);
  PANO.sfera = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map: t, toneMapped: false }));
  PANO.sfera.rotation.y = p.giro || 0;
  PANO.scena.add(PANO.sfera);
  PANO.attivo = true; stato = 'pano'; vel.set(0, 0); joy.x = joy.y = 0;
  mostraEtichetta(null); $('etichetta').classList.remove('vis');
  for (const id of ['joy', 'btnGuida', 'btnVista', 'btnAscensore']) if ($(id)) $(id).hidden = true;
  $('btnChiudiVista').hidden = false;
  piccola('Vista HD: trascina per guardarti intorno'); setTimeout(() => piccola(''), 2600);
  sporco = true;
}
function chiudiPanorama() {
  if (!PANO.attivo) return;
  PANO.attivo = false; stato = 'libero';
  $('joy').hidden = false; $('btnGuida').hidden = false; if ($('btnAscensore')) $('btnAscensore').hidden = false; $('btnChiudiVista').hidden = true; PANO.vicino = null;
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
  const a = document.createElement('a'); a.href = url; a.download = 'tutto-f1-museo-' + (QUALITA.file_foto || 'museo') + '.jpg'; document.body.appendChild(a); a.click(); a.remove();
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
