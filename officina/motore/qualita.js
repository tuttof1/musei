// ------------------------------------------------------------------ QUALITÀ (v4): materiali veri, arredo cotto, effetti, riflessi del pavimento, vernice lucida,
// vista HD (panorami calcolati in Blender) e foto. Su telefono gli effetti pesanti restano spenti (si accendono col tasto HD).
const QUALITA_ATTIVA = !!DATI.qualita;
const ALTA = (() => {
  if (!QUALITA_ATTIVA) return false;
  const q = parametri.get('q');
  if (q === 'alta') return true; if (q === 'bassa') return false;
  try { const s = localStorage.getItem('tf1_qualita'); if (s) return s === 'alta'; } catch (e) { }
  return !mobile;
})();
var PP = null;                                   // effetti (composer di postprocessing), pronti dopo il caricamento
const PAVIMENTI = [];                            // materiali dei pavimenti con il riflesso vero
const GUADAGNO_ARREDO = (DATI.colori.guadagno_arredo || 1.3);

// ---------------------------------------------------------------- materiali veri (Poly Haven, CC0) su pavimento e pareti
function trama(url, srgb, rip) {
  return caricaTex(url).then(t => { t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rip, rip); t.anisotropy = ANISO; t.needsUpdate = true; return t; });
}
async function materialiVeri(k, m) {
  if (!DATI.pbr || !DATI.pbr[k]) return;
  const [pd, pn, prr, mu] = await Promise.all([trama('./pbr_pav_diff.webp', true, 1 / 3), trama('./pbr_pav_nor.webp', false, 1 / 3), trama('./pbr_pav_rough.webp', false, 1 / 3), trama('./pbr_muro.webp', true, 1 / 2.5)]);
  const p = m.pav;
  p.map = pd; p.normalMap = pn; p.normalScale.set(0.55, 0.55); p.roughnessMap = prr; p.roughness = 1.0; p.needsUpdate = true;
  for (const w of [m.muro, m.fascia, m.col, m.leggio]) if (w) { w.map = mu; w.needsUpdate = true; }
  if (ALTA) riflessoVero(p);
}

// ---------------------------------------------------------------- disegni sulle superfici dell'arredo (stendardi, podio, fondale, lavagna dei box)
const STI = DATI.stendardi || {}; const BLU_W = STI.fondo || '#0b1f4a', AZZ_W = STI.accento || '#1f6fd1', CHIARO_W = STI.chiaro || '#8fbaf2', FIRMA_W = STI.firma || 'WILLIAMS';
const STENDARDI = [
  ['9', 'TITOLI COSTRUTTORI', ['1980 · 1981', '1986 · 1987', '1992 · 1993', '1994 · 1996', '1997']],
  ['7', 'TITOLI PILOTI', ['Jones 1980', 'Rosberg 1982', 'Piquet 1987', 'Mansell 1992', 'Prost 1993', 'Hill 1996', 'Villeneuve 1997']],
  ['114', 'VITTORIE', ['la prima', 'Silverstone 1979', 'con Regazzoni', '', "l'ultima", 'Barcellona 2012', 'con Maldonado']],
  ['1977', 'NASCE LA SQUADRA', ['Frank Williams', 'e Patrick Head', 'fondano la', 'Williams Grand Prix', 'Engineering']],
];
const STENDARDI_SALE = {
  s2: [['1996', 'DAMON HILL CAMPIONE DEL MONDO', ['8 vittorie', 'con la FW18', 'motore Renault V10']],
       ['1997', 'JACQUES VILLENEUVE CAMPIONE', ['7 vittorie', 'con la FW19', 'motore Renault V10']],
       ['2', 'TITOLI COSTRUTTORI', ['1996 · 1997', 'con Hill, Villeneuve', 'e Frentzen']],
       ['10', 'VITTORIE CON BMW', ['2001 – 2004', 'Ralf Schumacher', 'Juan Pablo Montoya']]],
  s3: [['SIR FRANK', 'WILLIAMS · 1942 – 2021', ['fondò la squadra', 'nel 1977', 'con Patrick Head']],
       ['2012', "L'ULTIMA VITTORIA", ['Barcellona', 'con Pastor Maldonado']],
       ['GROVE', 'LA CASA WILLIAMS', ['in Oxfordshire', 'dal 1996']],
       ['2025', 'DI NUOVO SUL PODIO', ['Carlos Sainz', '3° a Baku', '3° in Qatar']]],
  rb: [['6', 'TITOLI COSTRUTTORI', ['2010 · 2011', '2012 · 2013', '2022 · 2023']],
       ['8', 'TITOLI PILOTI', ['Vettel', '2010 – 2013', 'Verstappen', '2021 – 2024']],
       ['135', 'VITTORIE', ['la prima', 'Cina 2009', 'con Sebastian Vettel']],
       ['21', 'SU 22 GARE', ['la stagione 2023', 'la più vincente', 'di sempre']]],
};
function disegnoArredo(nome) {
  // le facce dell'arredo arrivano dal glb: uv come nel glTF (in alto v = 0), quindi la trama non va capovolta
  const mk = (w, h, f) => { const t = testo(w, h, f); t.flipY = false; return t; };
  if (nome.startsWith('T_stendardo_')) {
    const parti = nome.slice(12).split('_');
    const [num, tit, righe] = parti.length > 1 ? STENDARDI_SALE[parti[0]][+parti[1]] : STENDARDI[+parti[0]];
    return mk(640, 1480, (g, W, H) => {
      g.fillStyle = BLU_W; g.fillRect(0, 0, W, H);
      g.fillStyle = AZZ_W; g.fillRect(0, 0, W, 26); g.fillRect(0, H - 26, W, 26);
      g.fillStyle = '#ffffff'; g.fillRect(70, 130, 10, 150);
      let fs = num.length > 3 ? 190 : 250; g.font = '700 ' + fs + 'px "Barlow Condensed"';
      while (g.measureText(num).width > W - 90 && fs > 60) { fs -= 8; g.font = '700 ' + fs + 'px "Barlow Condensed"'; }
      g.fillStyle = '#ffffff'; g.textAlign = 'center'; g.fillText(num, W / 2, 520);
      g.font = '700 58px "Barlow Condensed"'; g.fillStyle = CHIARO_W; a_capo_c(g, tit, W / 2, 640, W - 100, 64);
      g.font = '500 46px "Barlow"'; g.fillStyle = '#ffffff'; righe.forEach((r, i) => g.fillText(r, W / 2, 860 + i * 70));
      g.font = '600 30px "Barlow Condensed"'; g.fillStyle = CHIARO_W; g.letterSpacing = '6px'; g.fillText(FIRMA_W, W / 2, H - 80);
    });
  }
  if (nome.startsWith('T_podio_')) {
    const n = nome.slice(8);
    return mk(512, 300, (g, W, H) => { g.fillStyle = '#f4f4f2'; g.fillRect(0, 0, W, H); g.fillStyle = BLU_W; g.font = '700 230px "Barlow Condensed"'; g.textAlign = 'center'; g.fillText(n, W / 2, H / 2 + 82); });
  }
  if (nome === 'T_fondale') {
    return mk(1380, 720, (g, W, H) => {
      g.fillStyle = BLU_W; g.fillRect(0, 0, W, H);
      g.fillStyle = AZZ_W; g.fillRect(0, H - 34, W, 34);
      g.textAlign = 'center'; g.fillStyle = '#ffffff'; g.font = '700 190px "Barlow Condensed"'; g.letterSpacing = '18px'; g.fillText('WILLIAMS', W / 2, 300);
      g.letterSpacing = '4px'; g.font = '600 62px "Barlow Condensed"'; g.fillStyle = '#8fbaf2'; g.fillText('IL PODIO DEI CAMPIONI DEL MONDO', W / 2, 420);
      g.font = '500 46px "Barlow"'; g.fillStyle = '#ffffff'; g.letterSpacing = '0px'; g.fillText('Jones 1980 · Rosberg 1982 · Piquet 1987 · Mansell 1992', W / 2, 540);
      g.fillText('Prost 1993 · Hill 1996 · Villeneuve 1997', W / 2, 610);
    });
  }
  if (nome === 'T_lavagna') {
    return mk(420, 600, (g, W, H) => {
      g.fillStyle = '#111214'; g.fillRect(0, 0, W, H);
      g.font = '700 120px "Barlow Condensed"'; g.textAlign = 'center';
      [['P1', '#ffd12e'], ['WIL', '#ffffff'], ['+4.2', '#ffffff'], ['L 12', '#ffd12e']].forEach(([t, c], i) => { g.fillStyle = c; g.fillText(t, W / 2, 128 + i * 140); });
    });
  }
  return null;
}
function a_capo_c(g, t, x, y, maxW, lh) {
  const parole = t.split(' '); let riga = '', yy = y;
  for (const p of parole) { const prova = riga ? riga + ' ' + p : p; if (g.measureText(prova).width > maxW && riga) { g.fillText(riga, x, yy); yy += lh; riga = p; } else riga = prova; }
  if (riga) g.fillText(riga, x, yy); return yy;
}

// ---------------------------------------------------------------- schermo grande: le foto della sala, una ogni 8 secondi
const SCHERMI = {};
const TITOLI_SCHERMO = DATI.titoli_schermo || {};
function schermoFoto(k) {
  if (SCHERMI[k]) return SCHERMI[k];
  const tit = TITOLI_SCHERMO[k] || 'WILLIAMS';
  const c = cnv(1280, 720), g = c.getContext('2d');
  g.fillStyle = '#05070c'; g.fillRect(0, 0, 1280, 720);
  g.fillStyle = '#ffffff'; g.font = '700 96px "Barlow Condensed"'; g.textAlign = 'center'; g.fillText(tit, 640, 380);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; SCHERMI[k] = t;
  const lista = (DATI.schermo && (Array.isArray(DATI.schermo) ? DATI.schermo : DATI.schermo[k])) || [];
  Promise.all(lista.map(f => new Promise(ok => { const im = new Image(); im.onload = () => ok(im); im.onerror = () => ok(null); im.src = './' + f; }))).then(ims => {
    const foto = ims.filter(Boolean); if (!foto.length) return; let i = 0;
    const gira = () => {
      const im = foto[i++ % foto.length];
      const s = Math.max(1280 / im.width, 720 / im.height), w = im.width * s, h = im.height * s;
      g.fillStyle = '#000'; g.fillRect(0, 0, 1280, 720); g.drawImage(im, (1280 - w) / 2, (720 - h) / 2, w, h);
      const gr = g.createLinearGradient(0, 560, 0, 720); gr.addColorStop(0, 'rgba(5,10,30,0)'); gr.addColorStop(1, 'rgba(5,10,30,.85)'); g.fillStyle = gr; g.fillRect(0, 560, 1280, 160);
      g.fillStyle = '#ffffff'; g.font = '700 44px "Barlow Condensed"'; g.textAlign = 'left'; g.letterSpacing = '4px'; g.fillText(tit, 40, 686); g.letterSpacing = '0px';
      t.needsUpdate = true; sporco = true;
    };
    gira(); setInterval(gira, 8000);
  });
  return t;
}
// monitor dei tempi sul muretto e schermi del simulatore (disegnati, non cambiano)
let TEX_TEMPI = null, TEX_PISTA = null;
function schermoTempi() {
  if (TEX_TEMPI) return TEX_TEMPI;
  const c = cnv(560, 340), g = c.getContext('2d');
  g.fillStyle = '#040810'; g.fillRect(0, 0, 560, 340);
  g.fillStyle = '#1f6fd1'; g.fillRect(0, 0, 560, 44); g.fillStyle = '#fff'; g.font = '700 30px "Barlow Condensed"'; g.fillText('GIRO 41 / 58', 18, 32);
  const r = [['1', 'WIL', '1:21.834', '#ffd12e'], ['2', '+2.4', '1:22.102', '#ffffff'], ['3', '+5.1', '1:22.230', '#ffffff'], ['4', '+9.8', '1:22.611', '#ffffff'], ['5', '+12.3', '1:22.904', '#ffffff']];
  g.font = '600 34px "Barlow Condensed"';
  r.forEach(([p, n, t, col], i) => { g.fillStyle = i % 2 ? '#0a1222' : '#0d1830'; g.fillRect(0, 50 + i * 56, 560, 54); g.fillStyle = col; g.fillText(p, 18, 88 + i * 56); g.fillText(n, 70, 88 + i * 56); g.fillStyle = '#7fe08a'; g.fillText(t, 380, 88 + i * 56); });
  TEX_TEMPI = new THREE.CanvasTexture(c); TEX_TEMPI.colorSpace = THREE.SRGBColorSpace; TEX_TEMPI.flipY = false; return TEX_TEMPI;
}
function schermoPista() {
  if (TEX_PISTA) return TEX_PISTA;
  const c = cnv(640, 360), g = c.getContext('2d');
  const cielo = g.createLinearGradient(0, 0, 0, 170); cielo.addColorStop(0, '#5b8fd6'); cielo.addColorStop(1, '#bcd6f2'); g.fillStyle = cielo; g.fillRect(0, 0, 640, 170);
  g.fillStyle = '#3f7d3a'; g.fillRect(0, 170, 640, 190);
  g.fillStyle = '#4a4d52'; g.beginPath(); g.moveTo(300, 170); g.lineTo(340, 170); g.lineTo(600, 360); g.lineTo(40, 360); g.closePath(); g.fill();
  for (let i = 0; i < 9; i++) { const y0 = 170 + i * 22, y1 = y0 + 11; const a = (y0 - 170) / 190, b = (y1 - 170) / 190;
    g.fillStyle = i % 2 ? '#ffffff' : '#d11'; g.beginPath(); g.moveTo(300 - a * 260, y0); g.lineTo(300 - b * 260, y1); g.lineTo(300 - b * 260 - 18 * b, y1); g.lineTo(300 - a * 260 - 18 * a, y0); g.fill(); }
  g.fillStyle = '#0a0a0a'; g.fillRect(250, 300, 140, 60); g.fillStyle = '#7fe08a'; g.font = '700 28px "Barlow Condensed"'; g.textAlign = 'center'; g.fillText('287 km/h', 320, 340);
  TEX_PISTA = new THREE.CanvasTexture(c); TEX_PISTA.colorSpace = THREE.SRGBColorSpace; TEX_PISTA.flipY = false; return TEX_PISTA;
}

function senzaVuoti(o) { for (const k of Object.keys(o)) if (o[k] === undefined || o[k] === null) delete o[k]; return o; }
// ---------------------------------------------------------------- arredo della sala (geometria e luce cotte in Blender)
async function arredoSala(k) {
  if (!DATI.arredo || !DATI.arredo[k]) return;
  const geo = DATI.geo[k];
  const [g, lm] = await Promise.all([caricaGLB('./' + geo + '_arredo.glb'), caricaTex('./' + geo + '_lm_arredo.webp')]);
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
              lightMap: lm, lightMapIntensity: LUCE * GUADAGNO_ARREDO, envMapIntensity: 0.6, alphaTest: om.alphaTest, side: om.side }), k);
      if (om.normalMap) m.normalScale.copy(om.normalScale);
    } else if (n.startsWith('V_')) { m = vetro; o.renderOrder = 2; o.userData.noRay = true; }
    else if (n.startsWith('S_')) { m = new THREE.MeshBasicMaterial({ map: n.startsWith('S_tempi') ? schermoTempi() : n.startsWith('S_pista') ? schermoPista() : schermoFoto(k) }); }
    else { m = om; m.metalness = Math.min(0.5, m.metalness); m.envMapIntensity = 1.0; matSala[k].push(m); }
    cache[n] = m; o.material = m;
  }
  g.scene.traverse(o => { if (o.isMesh) o.userData.arredo = true; });
  // pezzi da girare sul posto (es. il simulatore, perché dal corridoio si vedano gli schermi accesi)
  for (const R of ((DATI.gira_arredo || {})[k] || [])) {
    const perno = new THREE.Group(); perno.position.set(R.x, 0, R.z); g.scene.add(perno); g.scene.updateMatrixWorld(true);
    const da = []; g.scene.traverse(o => { if (o !== perno && o.name && o.name.startsWith(R.prefisso) && !(o.parent && o.parent.name && o.parent.name.startsWith(R.prefisso))) da.push(o); });
    for (const o of da) perno.attach(o);
    perno.rotation.y = R.ang;
  }
  sala.add(g.scene);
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
  m.envMapIntensity = (DATI.colori.riflessi || 0.8) * 0.45;
  const prima = m.onBeforeCompile, chiave = m.customProgramCacheKey;
  m.onBeforeCompile = (sh, r) => {
    prima(sh, r);
    sh.uniforms.tRifl = { value: RIF.rt.texture }; sh.uniforms.mRifl = { value: RIF.mat }; sh.uniforms.fRifl = { value: DATI.colori.forza_riflesso || 0.55 };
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
  // si nascondono i pavimenti (e il cielo sotto: niente) mentre si disegna la scena riflessa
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
  if (PANO.attivo) { const tm = renderer.toneMapping; renderer.toneMapping = THREE.NoToneMapping; PANO.cam.rotation.copy(camera.rotation); PANO.cam.aspect = camera.aspect; PANO.cam.fov = camera.fov; PANO.cam.updateProjectionMatrix(); renderer.render(PANO.scena, PANO.cam); renderer.toneMapping = tm; return; }
  if (ALTA && RIF.attivo && salaAttuale === 's1') aggiornaRiflesso(camera);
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
  const t = await caricaTex('./' + p.file); t.colorSpace = THREE.SRGBColorSpace; t.mapping = THREE.EquirectangularReflectionMapping; t.anisotropy = ANISO;
  if (PANO.sfera) { PANO.scena.remove(PANO.sfera); PANO.sfera.material.map.dispose(); }
  const g = new THREE.SphereGeometry(50, 96, 48); g.scale(-1, 1, 1);
  PANO.sfera = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map: t, toneMapped: false }));
  PANO.sfera.rotation.y = p.giro || 0;
  PANO.scena.add(PANO.sfera);
  PANO.attivo = true; PANO.dove = { stato }; stato = 'pano'; document.body.classList.add('pano');
  $('joy').hidden = true; $('btnGuida').hidden = true; $('btnVista').hidden = true; $('btnChiudiVista').hidden = false;
  piccola('Vista HD: trascina per guardarti intorno'); setTimeout(() => piccola(''), 2600);
  sporco = true;
}
function chiudiPanorama() {
  if (!PANO.attivo) return;
  PANO.attivo = false; stato = 'libero'; document.body.classList.remove('pano');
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
  const a = document.createElement('a'); a.href = url; a.download = 'tutto-f1-museo-williams.jpg'; document.body.appendChild(a); a.click(); a.remove();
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
avviaQualita();
