// (versione per il museo dei caschi: un punto alla volta, i caschi «veri» guardano il punto; luce cotta passata come emissione)
// (copia adattata ai musei a sale da officina/script/esporta_scena.mjs) Esporta in .glb la scena del museo così come la vede il sito (sala, arredo, vetture, pannelli con i loro disegni), per i panorami in Blender.
// Uso: node esporta_scena.mjs cartella_museo uscita.glb
import { chromium } from 'playwright';
import http from 'http'; import fs from 'fs'; import path from 'path';
const [cart, uscita, px, pz] = [process.argv[2], process.argv[3], +process.argv[4], +process.argv[5]];
const tipi = { '.html': 'text/html', '.js': 'text/javascript', '.webp': 'image/webp', '.glb': 'model/gltf-binary', '.cif': 'application/octet-stream', '.glbx': 'application/octet-stream', '.webpx': 'application/octet-stream', '.jsonx': 'application/octet-stream', '.bin': 'application/octet-stream' };
const srv = http.createServer((q, s) => { const p = path.join(cart, decodeURIComponent(q.url.split('?')[0])); fs.readFile(p, (e, d) => { if (e) { s.writeHead(404); s.end(); return; } s.writeHead(200, { 'Content-Type': tipi[path.extname(p)] || 'application/octet-stream' }); s.end(d); }); }).listen(0);
const port = srv.address().port;
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--js-flags=--max-old-space-size=4096'] });
const ctx = await b.newContext({ viewport: { width: 640, height: 360 } });
await ctx.addInitScript(`localStorage.setItem('staticrypt_passphrase', '${process.env.CHIAVE_MUSEI}')`);
const pg = await ctx.newPage();
pg.on('pageerror', e => console.log('PAGEERROR', e.message));
const rotta = (pk, dir) => pg.route(`https://cdn.jsdelivr.net/npm/${pk}/**`, r => { const rel = r.request().url().split(pk + '/')[1]; r.fulfill({ path: '/home/claude/lavoro/node_modules/' + dir + '/' + rel, contentType: 'text/javascript' }); });
await rotta('three@0.170.0', 'three'); await rotta('postprocessing@6.39.6', 'postprocessing'); await rotta('n8ao@2.1.1', 'n8ao');
const pezzi = [];
await pg.exposeFunction('pezzo', s => { pezzi.push(Buffer.from(s, 'base64')); });
await pg.goto(`http://localhost:${port}/index.html?prova&pr=1&q=bassa`);
await pg.waitForFunction(() => window.museoPronto, null, { timeout: 240000 });
await pg.evaluate(([x, z]) => { window.museo.dentro(); window.museo.metti(x, z, 0, 0); window.museo.passo(2); }, [px, pz]);
await pg.waitForTimeout(15000);
await pg.evaluate(() => { window.museo.passo(2); });
await pg.waitForTimeout(3000);
const info = await pg.evaluate(async () => {
  const THREE = await import('three');
  const { GLTFExporter } = await import('three/addons/exporters/GLTFExporter.js');
  const sc = window.museo.scene;
  // fuori dall'esportazione: le aree invisibili da toccare, le ombre finte sotto le vetture (in Blender le ombre sono vere), le cose trasparenti a zero
  sc.traverse(o => { if (!o.isMesh) return; const m = Array.isArray(o.material) ? o.material[0] : o.material;
    if (o.userData.ombra || (m && (m.visible === false || (m.transparent && m.opacity < 0.02)))) o.visible = false; });
  // nomi dei materiali con il tipo: diffuso (MeshBasic: in Blender diventa un materiale opaco illuminato), luce (emette), pbr
  let i = 0; const visti = new Map();
  sc.traverse(o => {
    if (!o.isMesh || !o.visible) return;
    const m = Array.isArray(o.material) ? o.material[0] : o.material; if (!m) return;
    if (visti.has(m)) { o.material = visti.get(m); return; }
    let n;
    if (m.lightMap) {
      const base = m.isMeshBasicMaterial;
      n = new THREE.MeshStandardMaterial({ color: m.color, map: m.map || null, emissive: 0xffffff, emissiveMap: m.lightMap, roughness: m.roughness ?? 0.9, metalness: 0 });
      n.name = `m${i++}|lm|${(m.lightMapIntensity / (base ? 1 : Math.PI)).toFixed(4)}`;
    } else if (m.isMeshBasicMaterial) {
      n = m; n.name = `m${i++}|luce|${Math.max(m.color.r, m.color.g, m.color.b).toFixed(3)}`;
    } else { n = m; n.name = `m${i++}|pbr|`; }
    visti.set(m, n); o.material = n;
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
