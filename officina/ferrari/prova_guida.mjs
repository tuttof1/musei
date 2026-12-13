// Prova della visita guidata e del joystick: si fa tutta la visita fotogramma per fotogramma e si controlla che la camera
// non entri mai nell'arredo (cerchi di DATI.ostacoli, sotto i 2,2 m). Poi si cammina col joystick contro l'arredo.
// Uso: node prova_guida.mjs cartella_museo
import { chromium } from 'playwright';
import http from 'http'; import fs from 'fs'; import path from 'path';
const cart = process.argv[2]; const NM = process.env.NM || '/home/claude/lav/node/node_modules';
const tipi = { '.html': 'text/html', '.js': 'text/javascript', '.webp': 'image/webp', '.glb': 'model/gltf-binary', '.m4a': 'audio/mp4', '.png': 'image/png' };
const srv = http.createServer((q, s) => { const p = path.join(cart, decodeURIComponent(q.url.split('?')[0])); fs.readFile(p, (e, d) => { if (e) { s.writeHead(404); s.end(); return; } s.writeHead(200, { 'Content-Type': tipi[path.extname(p)] || 'application/octet-stream' }); s.end(d); }); }).listen(0);
const port = srv.address().port;
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const pg = await b.newPage({ viewport: { width: 640, height: 360 } });
const log = []; pg.on('pageerror', e => log.push('PAGEERROR: ' + e.message)); pg.on('console', m => { if (m.type() === 'error') log.push('ERR: ' + m.text()); });
pg.on('requestfailed', r => log.push('FALLITA: ' + r.url())); pg.on('response', r => { if (r.status() >= 400) log.push('HTTP ' + r.status() + ' ' + r.url()); });
for (const [pk, dir] of [['three@0.170.0', 'three'], ['postprocessing@6.39.6', 'postprocessing'], ['n8ao@2.1.1', 'n8ao']])
  await pg.route(`https://cdn.jsdelivr.net/npm/${pk}/**`, r => { const rel = r.request().url().split(pk + '/')[1]; r.fulfill({ path: NM + '/' + dir + '/' + rel, contentType: 'text/javascript' }); });
await pg.goto(`http://localhost:${port}/index.html?prova&pr=1&q=bassa`);
await pg.waitForFunction(() => window.museoPronto, null, { timeout: 240000 });
await pg.evaluate(() => window.museo.apriSubito());
await pg.waitForFunction(() => window.vettureCaricateS1 || window.vettureCaricate, null, { timeout: 300000 }).catch(() => {});
const ris = await pg.evaluate(async () => {
  const M = window.museo, O = M.DATI.ostacoli || [], urti = [];
  const n = (window.museo.DATI && 0) || 0;
  const tappe = document.querySelectorAll('#punti i').length;
  let tot = 0;
  for (let i = 0; i < 60; i++) {
    M.vaiGuida(i);
    for (let f = 0; f < 110; f++) {
      M.passo(1, 1 / 30);
      const c = M.camera.position;
      if (c.y < 2.2) for (const [x, z, r] of O) { const d = Math.hypot(c.x - x, c.z - z); if (d < r) { urti.push([i, f, +c.x.toFixed(2), +c.y.toFixed(2), +c.z.toFixed(2), x, z, +d.toFixed(2)]); break; } }
      if (M.vista() !== 'volo' && f > 40) break;
    }
    tot++;
    if (M.guida === 0 && i > 0) break;
    await new Promise(r => setTimeout(r, 0));
  }
  return { tappe: tot, urti: urti.slice(0, 30), nurti: urti.length };
});
console.log('VISITA', JSON.stringify(ris));
// joystick: dall'ingresso si cammina in varie direzioni e si controlla che non si entri nell'arredo
const joy = await pg.evaluate(async () => {
  const M = window.museo, O = M.DATI.ostacoli || [], dentro = [];
  M.tornaAlMuseo && M.tornaAlMuseo();
  for (let k = 0; k < 120; k++) M.passo(1, 1 / 30);
  M.apriSubito();
  for (let dir = 0; dir < 16; dir++) {
    M.apriSubito(); const a = dir / 16 * Math.PI * 2;
    for (let f = 0; f < 400; f++) {
      M.joy(Math.sin(a + f * 0.004), -Math.cos(a + f * 0.004)); M.passo(1, 1 / 30);
      const [x, y, z] = M.posizione;
      for (const [ox, oz, r] of O) if (Math.hypot(x - ox, z - oz) < r - 0.05) { dentro.push([dir, f, +x.toFixed(2), +z.toFixed(2), ox, oz]); break; }
    }
  }
  M.joy(0, 0);
  return { dentro: dentro.slice(0, 20), n: dentro.length };
});
console.log('JOYSTICK', JSON.stringify(joy));
console.log(log.slice(0, 30).join('\n'));
await b.close(); srv.close();
