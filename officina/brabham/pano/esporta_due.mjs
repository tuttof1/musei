// (copia per i musei a due sale Brabham/Tyrrell v2: file cifrati, chiave dalla variabile TF1_PW, entrambe le sale e tutte le vetture)
// Esporta in .glb la scena del museo così come la vede il sito (sala, arredo, vetture, pannelli con i loro disegni), per i panorami in Blender.
// Uso: node esporta_scena.mjs cartella_museo uscita.glb
import { chromium } from 'playwright';
import http from 'http'; import crypto from 'crypto'; import fs from 'fs'; import path from 'path';
const [cart, uscita] = [process.argv[2], process.argv[3]];
const SALE = 'cbd1226a5660d77224790cfa7681e40a';
let h = crypto.pbkdf2Sync(process.env.TF1_PW, SALE, 1000, 32, 'sha1').toString('hex');
h = crypto.pbkdf2Sync(h, SALE, 14000, 32, 'sha256').toString('hex'); h = crypto.pbkdf2Sync(h, SALE, 585000, 32, 'sha256').toString('hex');
const tipi = { '.html': 'text/html', '.js': 'text/javascript', '.webp': 'image/webp', '.glb': 'model/gltf-binary' };
const srv = http.createServer((q, s) => { const p = path.join(cart, decodeURIComponent(q.url.split('?')[0])); fs.readFile(p, (e, d) => { if (e) { s.writeHead(404); s.end(); return; } s.writeHead(200, { 'Content-Type': tipi[path.extname(p)] || 'application/octet-stream' }); s.end(d); }); }).listen(0);
const port = srv.address().port;
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--js-flags=--max-old-space-size=4096'] });
const ctx = await b.newContext({ viewport: { width: 640, height: 360 } });
await ctx.addInitScript(k => { try { localStorage.setItem('staticrypt_passphrase', k); } catch (e) { } }, h);
const pg = await ctx.newPage();
pg.on('pageerror', e => console.log('PAGEERROR', e.message));
const rotta = (pk, dir) => pg.route(`https://cdn.jsdelivr.net/npm/${pk}/**`, r => { const rel = r.request().url().split(pk + '/')[1]; r.fulfill({ path: '/home/claude/lavoro_due/node_modules/' + dir + '/' + rel, contentType: 'text/javascript' }); });
await rotta('three@0.170.0', 'three'); await rotta('postprocessing@6.39.6', 'postprocessing'); await rotta('n8ao@2.1.1', 'n8ao');
const pezzi = [];
await pg.exposeFunction('pezzo', s => { pezzi.push(Buffer.from(s, 'base64')); });
await pg.goto(`http://localhost:${port}/index.html?prova&pr=1&q=bassa`);
await pg.waitForFunction(() => window.museoPronto, null, { timeout: 240000 });
await pg.evaluate(() => window.museo.apriSubito());
await pg.evaluate(() => window.museo.chiediLivello(1));
await pg.waitForFunction(() => window.museo.LIVELLO_PRONTO.L1 === true && window.saleTuttePronte, null, { timeout: 300000 });
await pg.evaluate(async () => { await window.museo.chiediLivello(0); await window.museo.chiediLivello(1); });
await pg.waitForFunction(() => window.vettureCaricateL0 && window.vettureCaricateL1, null, { timeout: 300000 });
await pg.waitForTimeout(3000);
const info = await pg.evaluate(async () => {
  const THREE = await import('three');
  const { GLTFExporter } = await import('three/addons/exporters/GLTFExporter.js');
  const sc = window.museo.scene;
  // fuori dall'esportazione: le aree invisibili da toccare, le ombre finte sotto le vetture (in Blender le ombre sono vere), le cose trasparenti a zero
  sc.traverse(o => { if (!o.isMesh) return; const m = Array.isArray(o.material) ? o.material[0] : o.material;
    if (o.userData.ombra || (m && (m.visible === false || (m.transparent && m.opacity < 0.02) || m.blending === THREE.AdditiveBlending || (m.isMeshBasicMaterial && m.transparent && m.depthWrite === false)))) o.visible = false; });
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
  const buf = await ex.parseAsync(sc, { binary: true, onlyVisible: true, maxTextureSize: 4096 });
  const u8 = new Uint8Array(buf), N = 4 << 20;
  for (let k = 0; k < u8.length; k += N) {
    let s = ''; const p = u8.subarray(k, k + N);
    for (let j = 0; j < p.length; j += 32768) s += String.fromCharCode.apply(null, p.subarray(j, j + 32768));
    await window.pezzo(btoa(s));
  }
  return { byte: u8.length, materiali: i };
});
fs.writeFileSync(uscita, Buffer.concat(pezzi));
console.log('esportato', uscita, info);
await b.close(); srv.close();
