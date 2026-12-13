// ------------------------------------------------------------------ QUALITÀ (Mercedes v4, dal Williams v4): materiali veri, arredo cotto, effetti, riflessi del pavimento, vernice lucida,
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
  const RP = DATI.colori.rip_pav || 1 / 3;
  const [pd, pn, prr, mu] = await Promise.all([trama('./pbr_pav_diff.webp', true, RP), trama('./pbr_pav_nor.webp', false, RP), trama('./pbr_pav_rough.webp', false, RP), trama('./pbr_muro.webp', true, 1 / 2.5)]);
  const p = m.pav;
  p.map = pd; p.normalMap = pn; p.normalScale.set(0.55, 0.55); p.roughnessMap = prr; p.roughness = DATI.colori.rough_pav || 1.0; p.needsUpdate = true;
  for (const w of [m.muro, m.fascia, m.col, m.leggio]) if (w) { w.map = mu; w.needsUpdate = true; }
  if (m.muro && m.spazzolato) { m.muro.bumpMap = m.spazzolato; m.muro.bumpScale = 0.5; m.muro.needsUpdate = true; }   // le righe dell'acciaio spazzolato restano in rilievo
  if (ALTA) riflessoVero(p);
}

// ---------------------------------------------------------------- disegni sulle superfici dell'arredo (stendardi, podio, fondale, monitor, corona d'onore)
// Numeri verificati su Jolpica-F1 e Wikipedia inglese (13/12/2026): 144 vittorie (9 nel 1954-1955, 135 dal 2012 al 2026),
// 9 titoli costruttori (2014-2021, 2026; nel 1954-1955 il titolo costruttori non esisteva), 10 titoli piloti (Fangio 1954 e 1955 compresi).
const C = { fondo: '#0d0e10', riga: '#00d2be', testo: '#ffffff', tenue: '#9fe9df', firma: '#9aa0a8' };
const STENDARDI = [
  ['10', 'TITOLI PILOTI', ['Fangio 1954 · 1955', 'Hamilton 2014 · 2015', 'Rosberg 2016', 'Hamilton 2017 · 2018', 'Hamilton 2019 · 2020', 'Antonelli 2026']],
  ['9', 'TITOLI COSTRUTTORI', ['2014 · 2015 · 2016', '2017 · 2018 · 2019', '2020 · 2021', '2026']],
  ['144', 'VITTORIE', ['la prima', 'Reims 1954', 'con Fangio', '', "l'ultima", 'Qatar 2026', 'con Antonelli']],
  ['8', 'DI FILA', ['titoli costruttori', 'dal 2014', 'al 2021']],
];
const VITT = [[2010, 0], [2011, 0], [2012, 1], [2013, 3], [2014, 16], [2015, 16], [2016, 19], [2017, 12], [2018, 11], [2019, 15], [2020, 13], [2021, 9], [2022, 1], [2023, 0], [2024, 4], [2025, 2], [2026, 13]];
function disegnoArredo(nome) {
  const mk = (w, h, f) => { const t = testo(w, h, f); t.flipY = false; return t; };
  if (nome.startsWith('T_stendardo_')) {
    const [num, tit, righe] = STENDARDI[+nome.split('_').pop()];
    return mk(640, 1480, (g, W, H) => {
      g.fillStyle = C.fondo; g.fillRect(0, 0, W, H);
      g.fillStyle = C.riga; g.fillRect(0, 0, W, 18); g.fillRect(0, H - 18, W, 18);
      g.fillStyle = C.riga; g.fillRect(70, 130, 10, 150);
      g.font = '700 250px "Barlow Condensed"'; g.fillStyle = C.testo; g.textAlign = 'center'; g.fillText(num, W / 2, 520);
      g.font = '700 58px "Barlow Condensed"'; g.fillStyle = C.tenue; a_capo_c(g, tit, W / 2, 640, W - 100, 64);
      g.font = '500 46px "Barlow"'; g.fillStyle = C.testo; righe.forEach((r, i) => g.fillText(r, W / 2, 860 + i * 70));
      g.font = '600 30px "Barlow Condensed"'; g.fillStyle = C.firma; g.letterSpacing = '6px'; g.fillText('MERCEDES', W / 2, H - 80);
    });
  }
  if (nome.startsWith('T_podio_')) {
    const n = nome.split('_')[2];
    return mk(512, 300, (g, W, H) => { g.fillStyle = '#1a1b1e'; g.fillRect(0, 0, W, H); g.fillStyle = '#00d2be'; g.font = '700 230px "Barlow Condensed"'; g.textAlign = 'center'; g.fillText(n, W / 2, H / 2 + 82); });
  }
  if (nome.startsWith('T_fondale_')) {
    return mk(1380, 720, (g, W, H) => {
      g.fillStyle = C.fondo; g.fillRect(0, 0, W, H);
      g.fillStyle = C.riga; g.fillRect(0, H - 24, W, 24);
      g.textAlign = 'center'; g.fillStyle = C.testo; g.font = '700 160px "Barlow Condensed"'; g.letterSpacing = '18px'; g.fillText('MERCEDES', W / 2, 210);
      g.letterSpacing = '4px'; g.font = '600 54px "Barlow Condensed"'; g.fillStyle = C.tenue; g.fillText('I CAMPIONI DEL MONDO', W / 2, 308);
      g.font = '500 44px "Barlow"'; g.fillStyle = C.testo; g.letterSpacing = '0px';
      g.fillText('Fangio 1954 · 1955 · Hamilton 2014 · 2015 · 2017 · 2018 · 2019 · 2020', W / 2, 405);
      g.fillText('Rosberg 2016 · Antonelli 2026', W / 2, 467);
    });
  }
  if (nome.startsWith('T_monitor_')) {
    const i = +nome.split('_').pop();
    return mk(720, 420, (g, W, H) => {
      g.fillStyle = '#07090b'; g.fillRect(0, 0, W, H); g.textAlign = 'left';
      g.fillStyle = '#00d2be'; g.fillRect(0, 0, W, 8);
      if (i === 0) {
        g.fillStyle = '#ffffff'; g.font = '700 34px "Barlow Condensed"'; g.fillText('VITTORIE PER STAGIONE · 2010 – 2026', 24, 52);
        const bw = (W - 60) / VITT.length;
        VITT.forEach(([a, v], j) => {
          const h = v * 15, x = 30 + j * bw;
          g.fillStyle = v ? '#00d2be' : '#22262b'; g.fillRect(x + 3, H - 52 - Math.max(3, h), bw - 6, Math.max(3, h));
          if (v) { g.fillStyle = '#ffffff'; g.font = '600 20px "Barlow"'; g.textAlign = 'center'; g.fillText(String(v), x + bw / 2, H - 60 - h); }
          if (j % 2 === 0) { g.fillStyle = '#9aa0aa'; g.font = '500 18px "Barlow"'; g.textAlign = 'center'; g.fillText(String(a).slice(2), x + bw / 2, H - 24); }
          g.textAlign = 'left';
        });
      } else if (i === 1) {
        g.fillStyle = '#9aa0aa'; g.font = '600 28px "Barlow Condensed"'; g.fillText('TITOLI COSTRUTTORI', 24, 66);
        g.fillStyle = '#ffffff'; g.font = '700 84px "Barlow Condensed"'; g.fillText('2014 – 2021 · 2026', 24, 160);
        g.fillStyle = '#9aa0aa'; g.font = '600 28px "Barlow Condensed"'; g.fillText('CAMPIONE DEL MONDO 2026', 24, 250);
        g.fillStyle = '#00d2be'; g.font = '700 70px "Barlow Condensed"'; g.fillText('KIMI ANTONELLI', 24, 330);
      } else {
        g.fillStyle = '#ffffff'; g.font = '700 170px "Barlow Condensed"'; g.fillText('144', 24, 200);
        g.fillStyle = '#9aa0aa'; g.font = '600 34px "Barlow Condensed"'; g.fillText('VITTORIE · 1954 – 2026', 30, 250);
        g.fillStyle = '#00d2be'; g.font = '600 34px "Barlow Condensed"'; g.fillText('9 TITOLI COSTRUTTORI · 10 TITOLI PILOTI', 30, 330);
      }
    });
  }
  if (nome === 'T_corona') {
    // la fascia gira due volte la scritta intorno alla W196
    return ((t) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1, -1); t.offset.set(0, 1);   // la v arriva capovolta da Blender
      return t; })(mk(4096, 256, (g, W, H) => {
      g.fillStyle = '#0d0e10'; g.fillRect(0, 0, W, H);
      g.fillStyle = '#00d2be'; g.fillRect(0, 10, W, 6); g.fillRect(0, H - 16, W, 6);
      g.fillStyle = '#ffffff'; g.font = '700 120px "Barlow Condensed"'; g.textAlign = 'center'; g.letterSpacing = '10px';
      g.fillText('MERCEDES-BENZ W196 · FANGIO CAMPIONE DEL MONDO 1954 · 1955', W / 2, 172); g.letterSpacing = '0px';
    }));
  }
  return null;
}
function a_capo_c(g, t, x, y, maxW, lh) {
  const parole = t.split(' '); let riga = '', yy = y;
  for (const p of parole) { const prova = riga ? riga + ' ' + p : p; if (g.measureText(prova).width > maxW && riga) { g.fillText(riga, x, yy); yy += lh; riga = p; } else riga = prova; }
  if (riga) g.fillText(riga, x, yy); return yy;
}

// ---------------------------------------------------------------- schermo grande: le foto della sala, una ogni 8 secondi (uno schermo per sala)
const SCHERMI = {};
const TITOLO_SCHERMO = { sala: 'MERCEDES · 1954 – 2026' };
function schermoFoto(k) {
  if (SCHERMI[k]) return SCHERMI[k];
  const c = cnv(1280, 720), g = c.getContext('2d');
  g.fillStyle = '#05070c'; g.fillRect(0, 0, 1280, 720);
  g.fillStyle = '#ffffff'; g.font = '700 96px "Barlow Condensed"'; g.textAlign = 'center'; g.fillText(TITOLO_SCHERMO[k], 640, 380);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; SCHERMI[k] = t;
  const lista = (DATI.schermo || {})[k] || [];
  let i = 0;
  Promise.all(lista.map(f => new Promise(ok => { const im = new Image(); im.onload = () => ok(im); im.onerror = () => ok(null); im.src = './' + f; }))).then(ims => {
    const foto = ims.filter(Boolean); if (!foto.length) return;
    const gira = () => {
      const im = foto[i++ % foto.length];
      const s = Math.max(1280 / im.width, 720 / im.height), w = im.width * s, h = im.height * s;
      g.fillStyle = '#000'; g.fillRect(0, 0, 1280, 720); g.drawImage(im, (1280 - w) / 2, (720 - h) / 2, w, h);
      const gr = g.createLinearGradient(0, 560, 0, 720); gr.addColorStop(0, 'rgba(10,10,10,0)'); gr.addColorStop(1, 'rgba(10,10,10,.85)'); g.fillStyle = gr; g.fillRect(0, 560, 1280, 160);
      g.fillStyle = '#00d2be'; g.fillRect(40, 640, 70, 6);
      g.fillStyle = '#ffffff'; g.font = '700 44px "Barlow Condensed"'; g.textAlign = 'left'; g.letterSpacing = '4px'; g.fillText(TITOLO_SCHERMO[k], 40, 700); g.letterSpacing = '0px';
      t.needsUpdate = true; sporco = true;
    };
    gira(); setInterval(gira, 8000);
  });
  return t;
}

function senzaVuoti(o) { for (const k of Object.keys(o)) if (o[k] === undefined || o[k] === null) delete o[k]; return o; }
// ---------------------------------------------------------------- arredo della sala (geometria e luce cotte in Blender)
async function arredoSala(k) {
  if (!DATI.arredo || !DATI.arredo[k]) return;
  const geo = DATI.geo[k];
  const [g, lm] = await Promise.all([caricaGLB('./' + geo + '_arredo.glb'), caricaTex('./' + geo + '_lm_arredo.webp')]);
  g.scene.name = 'arredo_' + k;
  lm.channel = 1; lm.flipY = false; lm.colorSpace = THREE.SRGBColorSpace;
  const cache = {};
  const vetro = new THREE.MeshStandardMaterial({ color: 0xeef5f7, transparent: true, opacity: 0.1, roughness: 0.02, metalness: 0, envMapIntensity: 1.4, depthWrite: false });
  const lista = []; g.scene.traverse(o => { if (o.isMesh) lista.push(o); });
  for (const o of lista) {
    const om = o.material, n = om.name || '';
    if (n === 'T_corona') {   // la scritta solo sulla faccia esterna dell'anello: dentro si vedrebbe a specchio
      const c = DATI.posti.C1, P_ = o.geometry.attributes.position, N_ = o.geometry.attributes.normal, U_ = o.geometry.attributes.uv;
      o.updateMatrixWorld(true); const v = new THREE.Vector3(), nv = new THREE.Vector3(), nm = new THREE.Matrix3().getNormalMatrix(o.matrixWorld);
      for (let i = 0; i < P_.count; i++) { v.fromBufferAttribute(P_, i).applyMatrix4(o.matrixWorld); nv.fromBufferAttribute(N_, i).applyMatrix3(nm); if (nv.x * (v.x - c.x) + nv.z * (v.z - c.z) < 0) U_.setX(i, 0.0005); }
      U_.needsUpdate = true;
    }
    if (n === 'A_pav_box' || n === 'A_giallo') {   // facce piane a terra: normali tutte verso l'alto (alcune arrivavano girate)
      const nn = o.geometry.attributes.normal; if (nn) { for (let i = 0; i < nn.count; i++) nn.setXYZ(i, 0, 1, 0); nn.needsUpdate = true; }
    }
    if (cache[n]) { o.material = cache[n]; continue; }
    let m;
    if (n === 'A_pav_box' || n === 'A_giallo') {   // pavimento dei box e strisce gialle: tante facce piccole, la luce cotta viene a macchie; meglio senza
      m = M(senzaVuoti({ color: om.color, roughness: 0.35, metalness: 0, envMapIntensity: 0.9, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4, side: THREE.DoubleSide }), k);   // sopra il pavimento: niente sfarfallio
    } else if (n.startsWith('A_') || n.startsWith('T_')) {
      const map = n.startsWith('T_') ? disegnoArredo(n) : om.map;
      m = M(senzaVuoti({ color: n.startsWith('T_') ? 0xffffff : om.color, map, normalMap: om.normalMap, roughness: om.roughness, roughnessMap: om.roughnessMap, metalness: Math.min(0.5, om.metalness), metalnessMap: om.metalnessMap,
              lightMap: lm, lightMapIntensity: LUCE * GUADAGNO_ARREDO, envMapIntensity: 0.6, alphaTest: om.alphaTest, side: om.side }), k);
      if (om.normalMap) m.normalScale.copy(om.normalScale);
    } else if (n.startsWith('V_')) { m = vetro; o.renderOrder = 2; o.userData.noRay = true; }
    else if (n.startsWith('S_')) { m = new THREE.MeshBasicMaterial({ map: schermoFoto(k) }); }
    else { m = om; m.metalness = Math.min(0.5, m.metalness); m.envMapIntensity = 1.0; (Array.isArray(matSala) ? matSala : matSala[k]).push(m); }
    cache[n] = m; o.material = m;
  }
  g.scene.traverse(o => { if (o.isMesh) o.userData.arredo = true; if (/^fondale/.test(o.name)) o.visible = false; });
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
  if (ALTA && RIF.attivo) aggiornaRiflesso(camera);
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
  PANO.attivo = true; PANO.dove = { stato }; stato = 'pano';
  window.__pano = true; $('etichetta').classList.remove('vis');   // con la vista HD aperta le etichette delle vetture si nascondono
  $('joy').hidden = true; $('btnGuida').hidden = true; $('btnVista').hidden = true; $('btnChiudiVista').hidden = false;
  piccola('Vista HD: trascina per guardarti intorno'); setTimeout(() => piccola(''), 2600);
  sporco = true;
}
function chiudiPanorama() {
  if (!PANO.attivo) return;
  PANO.attivo = false; stato = 'libero'; window.__pano = false; vicina = undefined;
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
  const a = document.createElement('a'); a.href = url; a.download = 'tutto-f1-museo-mercedes.jpg'; document.body.appendChild(a); a.click(); a.remove();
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
