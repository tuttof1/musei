// Esporta in .glb la scena del museo così come la vede il sito (sala, arredo, vetture, pannelli con i loro disegni), per i panorami in Blender.
// Uso: node esporta_scena.mjs cartella_museo uscita.glb
import { chromium } from 'playwright';
import http from 'http'; import fs from 'fs'; import path from 'path';
const [cart, uscita] = [process.argv[2], process.argv[3]];
const tipi = { '.html': 'text/html', '.js': 'text/javascript', '.webp': 'image/webp', '.glb': 'model/gltf-binary' };
const srv = http.createServer((q, s) => { const p = path.join(cart, decodeURIComponent(q.url.split('?')[0])); fs.readFile(p, (e, d) => { if (e) { s.writeHead(404); s.end(); return; } s.writeHead(200, { 'Content-Type': tipi[path.extname(p)] || 'application/octet-stream' }); s.end(d); }); }).listen(0);
const port = srv.address().port;
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--js-flags=--max-old-space-size=4096'] });
const pg = await b.newPage({ viewport: { width: 640, height: 360 } });
pg.on('pageerror', e => console.log('PAGEERROR', e.message));
const rotta = (pk, dir) => pg.route(`https://cdn.jsdelivr.net/npm/${pk}/**`, r => { const rel = r.request().url().split(pk + '/')[1]; r.fulfill({ path: '' + (process.env.NM || '/home/claude/lav/node/node_modules') + '/' + dir + '/' + rel, contentType: 'text/javascript' }); });
await rotta('three@0.170.0', 'three'); await rotta('postprocessing@6.39.6', 'postprocessing'); await rotta('n8ao@2.1.1', 'n8ao');
const pezzi = [];
await pg.exposeFunction('pezzo', s => { pezzi.push(Buffer.from(s, 'base64')); });
await pg.goto(`http://localhost:${port}/index.html?prova&pr=1&q=alta`);
await pg.waitForFunction(() => window.museoPronto, null, { timeout: 240000 });
await pg.evaluate(() => window.museo.apriSubito());
if (!process.env.SALA) await pg.waitForFunction(() => window.vettureCaricateS1 || window.vettureCaricate, null, { timeout: 300000 });
// Ferrari: per i panorami delle sale 2 e 3 si cammina fino alla sala (SALA=s2:x:z) e si aspettano le sue vetture
if (process.env.SALA) {
  const [k, x, z] = process.env.SALA.split(':');
  for (let t = 0; t < 600; t++) {
    await pg.evaluate(([x, z]) => { window.museo.metti(+x, +z, 0, 0); window.museo.passo(2); }, [x, z]);
    if (await pg.evaluate(k => window['vettureCaricate' + k.toUpperCase()], k)) break;
    await pg.waitForTimeout(500);
  }
  // si aspetta che le vetture delle sale lontane escano dalla memoria (scena più leggera da esportare)
  for (let t = 0; t < +(process.env.ATTESA || 0); t++) { await pg.evaluate(() => window.museo.passo(2)); await pg.waitForTimeout(500); }
}
await pg.waitForTimeout(3000);
const ZR = (process.env.ZRANGE || '').split(',').filter(Boolean).map(Number); ZR[2] = +(process.env.TEX || 4096);
const info = await pg.evaluate(async (ZR) => {
  const THREE = await import('three');
  const { GLTFExporter } = await import('three/addons/exporters/GLTFExporter.js');
  const sc = window.museo.scene;
  // solo la sala che serve (le altre restano fuori: la scena intera non sta in memoria)
  if (!isNaN(ZR[0]) && !isNaN(ZR[1])) { const bb = new THREE.Box3(), c = new THREE.Vector3(); sc.updateMatrixWorld(true);
    sc.traverse(o => { if (!o.isMesh || !o.visible) return; bb.setFromObject(o); bb.getCenter(c); if (c.z < ZR[0] - 3 || c.z > ZR[1] + 3) o.visible = false; }); }
  // fuori dall'esportazione: le aree invisibili da toccare, le ombre finte sotto le vetture (in Blender le ombre sono vere), le cose trasparenti a zero
  sc.traverse(o => { if (!o.isMesh) return; const m = Array.isArray(o.material) ? o.material[0] : o.material;
    if (o.userData.ombra || (m && (m.visible === false || (m.transparent && m.opacity < 0.02)))) o.visible = false; });
  // nomi dei materiali con il tipo: diffuso (MeshBasic: in Blender diventa un materiale opaco illuminato), luce (emette), pbr
  let i = 0; const visti = new Map();
  sc.traverse(o => {
    if (!o.isMesh || !o.visible) return;
    const mm = Array.isArray(o.material) ? o.material : [o.material];
    for (const m of mm) {
      if (visti.has(m)) continue;
      let tipo = 'pbr';
      if (m.isMeshBasicMaterial) {
        const lum = Math.max(m.color.r, m.color.g, m.color.b);
        tipo = (lum > 1.05 || (m.map && m.map.isCanvasTexture && o.parent && /schermo/i.test(o.name))) ? 'luce' : 'diffuso';
        if (m.toneMapped === false) tipo = 'luce';
      }
      const g = (m.lightMapIntensity || 1);
      visti.set(m, true); m.userData.nomeVecchio = m.name; m.name = `m${i++}|${tipo}|${o.name || ''}|${g.toFixed(3)}`;
    }
  });
  const ex = new GLTFExporter();
  const buf = await ex.parseAsync(sc, { binary: true, onlyVisible: true, maxTextureSize: ZR[2] || 4096 });
  const u8 = new Uint8Array(buf), N = 4 << 20;
  for (let k = 0; k < u8.length; k += N) {
    let s = ''; const p = u8.subarray(k, k + N);
    for (let j = 0; j < p.length; j += 32768) s += String.fromCharCode.apply(null, p.subarray(j, j + 32768));
    await window.pezzo(btoa(s));
  }
  return { byte: u8.length, materiali: i };
}, ZR);
fs.writeFileSync(uscita, Buffer.concat(pezzi));
console.log('esportato', uscita, info);
await b.close(); srv.close();
