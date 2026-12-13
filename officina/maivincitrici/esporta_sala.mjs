// Esporta in .glb la scena di UNA sala del museo così come la vede il sito (sala, arredo, vetture, pannelli), per i panorami in Blender.
// Uso: node esporta_sala.mjs cartella_museo k uscita.glb
import { chromium } from 'playwright';
import http from 'http'; import fs from 'fs'; import path from 'path';
const [cart, K, uscita] = [process.argv[2], +process.argv[3], process.argv[4]];
const tipi = { '.html': 'text/html', '.js': 'text/javascript', '.webp': 'image/webp', '.glb': 'model/gltf-binary' };
const srv = http.createServer((q, s) => { const p = path.join(cart, decodeURIComponent(q.url.split('?')[0])); fs.readFile(p, (e, d) => { if (e) { s.writeHead(404); s.end(); return; } s.writeHead(200, { 'Content-Type': tipi[path.extname(p)] || 'application/octet-stream' }); s.end(d); }); }).listen(0);
const port = srv.address().port;
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--js-flags=--max-old-space-size=4096'] });
const pg = await b.newPage({ viewport: { width: 640, height: 360 } });
pg.on('pageerror', e => console.log('PAGEERROR', e.message));
const rotta = (pk, dir) => pg.route(`https://cdn.jsdelivr.net/npm/${pk}/**`, r => { const rel = r.request().url().split(pk + '/')[1]; r.fulfill({ path: '/home/claude/lavoro/node_modules/' + dir + '/' + rel, contentType: 'text/javascript' }); });
await rotta('three@0.170.0', 'three'); await rotta('postprocessing@6.39.6', 'postprocessing'); await rotta('n8ao@2.1.1', 'n8ao');
const pezzi = [];
await pg.exposeFunction('pezzo', s => { pezzi.push(Buffer.from(s, 'base64')); });
await pg.goto(`http://localhost:${port}/index.html?prova&pr=1&q=alta`);
await pg.waitForFunction(() => window.museoPronto, null, { timeout: 240000 });
await pg.evaluate(k => window.museo.apriSubito(0), K);
await pg.waitForFunction(() => window.saleTuttePronte || window.museo.DATI.livelli.length === 1, null, { timeout: 300000 });
await pg.evaluate(k => window.museo.chiediLivello(k), K);
await pg.waitForFunction(k => window['vettureCaricateL' + k], K, { timeout: 300000 });
await pg.waitForTimeout(3000);
const info = await pg.evaluate(async (K) => {
  const THREE = await import('three');
  const { GLTFExporter } = await import('three/addons/exporters/GLTFExporter.js');
  const sc = window.museo.scene, D = window.museo.DATI;
  const [xa, xb] = D.sale ? D.sale[K] : [-50, 50];
  const box = new THREE.Box3(), c = new THREE.Vector3();
  sc.updateMatrixWorld(true);
  sc.traverse(o => { if (!o.isMesh) return; const m = Array.isArray(o.material) ? o.material[0] : o.material;
    box.setFromObject(o); box.getCenter(c);
    const fuori = D.sale && (box.max.x < xa - 1.5 || box.min.x > xb + 1.5);
    if (fuori || o.userData.ombra || (m && (m.visible === false || (m.transparent && m.opacity < 0.02)))) o.visible = false; });
  let i = 0; const visti = new Map();
  sc.traverse(o => {
    if (!o.isMesh || !o.visible) return;
    const mm = Array.isArray(o.material) ? o.material : [o.material];
    for (const m of mm) {
      if (visti.has(m)) continue;
      let tipo = 'pbr';
      if (m.isMeshBasicMaterial) {
        const lum = Math.max(m.color.r, m.color.g, m.color.b);
        tipo = (lum > 1.05 || (m.map && m.map.isCanvasTexture && /schermo|sim/i.test(m.name || ''))) ? 'luce' : 'diffuso';
        if (m.toneMapped === false) tipo = 'luce';
      }
      if (m.blending === THREE.AdditiveBlending) tipo = 'luce';
      const g = (m.lightMapIntensity || 1);
      visti.set(m, true); m.name = `m${i++}|${tipo}|${o.name || ''}|${g.toFixed(3)}`;
    }
  });
  const ex = new GLTFExporter();
  const buf = await ex.parseAsync(sc, { binary: true, onlyVisible: true, maxTextureSize: 2048 });
  const u8 = new Uint8Array(buf), N = 4 << 20;
  for (let k = 0; k < u8.length; k += N) {
    let s = ''; const p = u8.subarray(k, k + N);
    for (let j = 0; j < p.length; j += 32768) s += String.fromCharCode.apply(null, p.subarray(j, j + 32768));
    await window.pezzo(btoa(s));
  }
  return { byte: u8.length, materiali: i };
}, K);
fs.writeFileSync(uscita, Buffer.concat(pezzi));
console.log('esportato', uscita, info);
await b.close(); srv.close();
