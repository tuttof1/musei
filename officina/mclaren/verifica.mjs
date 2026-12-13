// Verifica di un museo col «salto di qualità»: errori, ostacoli (joystick), visita guidata che non attraversa l'arredo, Vista HD senza etichette.
// Uso: node verifica.mjs cartella_museo cartella_foto larghezza altezza [q=alta|bassa] [sala_test]
import { chromium } from 'playwright';
import http from 'http'; import fs from 'fs'; import path from 'path';
const [cart, uscita, W, H, Q] = [process.argv[2], process.argv[3], +(process.argv[4] || 1280), +(process.argv[5] || 720), process.argv[6] || ''];
fs.mkdirSync(uscita, { recursive: true });
const tipi = { '.html': 'text/html', '.js': 'text/javascript', '.webp': 'image/webp', '.glb': 'model/gltf-binary', '.m4a': 'audio/mp4' };
const srv = http.createServer((q, s) => { const p = path.join(cart, decodeURIComponent(q.url.split('?')[0])); fs.readFile(p, (e, d) => { if (e) { s.writeHead(404); s.end(); return; } s.writeHead(200, { 'Content-Type': tipi[path.extname(p)] || 'application/octet-stream' }); s.end(d); }); }).listen(0);
const port = srv.address().port;
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const tel = W < 600;
const pg = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1, hasTouch: tel, isMobile: tel });
const log = [];
pg.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') log.push(m.type() + ': ' + m.text()); });
pg.on('pageerror', e => log.push('PAGEERROR: ' + e.message));
pg.on('requestfailed', r => log.push('RICHIESTA FALLITA: ' + r.url()));
pg.on('response', r => { if (r.status() >= 400 && !r.url().includes('favicon')) log.push('HTTP ' + r.status() + ' ' + r.url()); });
for (const [pk, dir] of [['three@0.170.0', 'three'], ['postprocessing@6.39.6', 'postprocessing'], ['n8ao@2.1.1', 'n8ao']])
  await pg.route(`https://cdn.jsdelivr.net/npm/${pk}/**`, r => { const rel = r.request().url().split(pk + '/')[1]; r.fulfill({ path: '/home/claude/lavoro/node_modules/' + dir + '/' + rel, contentType: 'text/javascript' }); });
await pg.goto(`http://localhost:${port}/index.html?prova&pr=1` + (Q ? '&q=' + Q : ''));
await pg.waitForFunction(() => window.museoPronto, null, { timeout: 240000 });
await pg.evaluate(() => window.museo.apriSubito());
await pg.waitForFunction(() => window.vettureCaricateS1 || window.vettureCaricate, null, { timeout: 300000 }).catch(() => log.push('vetture non arrivate in tempo'));
const T0 = Date.now(); const nota = m => console.log(((Date.now() - T0) / 1000).toFixed(0) + 's', m);
nota('pronto');
const R = { ostacoli: 0, ostacoli_ko: [], joystick: [], guida: { tappe: 0, punti: 0, dentro_arredo: [] }, vista: [] };
// 1) ogni ostacolo: il visitatore messo lì viene spinto fuori
const ost = await pg.evaluate(() => window.museo.DATI.ostacoli);
R.ostacoli = ost.length;
for (const [x, z, r] of ost) {
  const [qx, qz, ok] = await pg.evaluate(([x, z]) => window.museo.sistema(x, z), [x, z]);
  if (Math.hypot(qx - x, qz - z) < r) R.ostacoli_ko.push([x, z, r, qx, qz, ok]);
}
nota('ostacoli fatti');
// 2) joystick: si cammina dritti verso alcuni pezzi d'arredo (tasto W) e non si deve entrare
const bersagli = ost.filter((_, i) => i % Math.max(1, Math.floor(ost.length / 8)) === 0).slice(0, 8);
for (const [x, z, r] of bersagli) {
  await pg.evaluate(([x, z]) => { const a = Math.random() * 6.28; const d = 4.5; const p = window.museo.sistema(x + Math.sin(a) * d, z + Math.cos(a) * d); window.museo.guarda(p[0], p[1], x, 1.2, z); }, [x, z]);
  await pg.keyboard.down('w');
  let minD = 99;
  for (let i = 0; i < 60; i++) { await pg.evaluate(() => window.museo.passo(1)); const [px, , pz] = await pg.evaluate(() => window.museo.posizione); minD = Math.min(minD, Math.hypot(px - x, pz - z)); }
  await pg.keyboard.up('w');
  R.joystick.push({ x, z, r, minD: +minD.toFixed(2), ok: minD >= r - 0.02 });
}
nota('joystick fatto');
// 3) visita guidata: tutte le tappe, controllando a ogni passo che la camera non attraversi l'arredo
const nTappe = await pg.evaluate(() => { window.museo.vaiGuida(0); return window.museo.nSchede || 30; });
for (let t = 0; t < Math.min(nTappe, 40); t++) {
  if (t) await pg.evaluate(i => window.museo.vaiGuida(i), t);
  for (let i = 0; i < 60; i++) {
    await pg.evaluate(() => window.museo.passo(6, 1 / 30));
    const [px, py, pz] = await pg.evaluate(() => window.museo.posizione);
    const st = await pg.evaluate(() => window.museo.stato);
    R.guida.punti++;
    if (st === 'volo') for (const [x, z, r] of ost) if (Math.hypot(px - x, pz - z) < r - 0.05) { R.guida.dentro_arredo.push([t, +px.toFixed(1), +pz.toFixed(1), x, z, r]); break; }
    if (st !== 'volo') break;
  }
  R.guida.tappe++; nota('tappa ' + t + ' ' + (await pg.evaluate(() => window.museo.stato)));
}
await pg.evaluate(() => window.museo.tornaAlMuseo && window.museo.tornaAlMuseo());
for (let i = 0; i < 80; i++) await pg.evaluate(() => window.museo.passo(2));
// 4) Vista HD: si apre, le etichette spariscono, si chiude
const pano = await pg.evaluate(() => (window.museo.DATI.panorami || []).map(p => p.id));
for (const id of pano) {
  await pg.evaluate(id => window.museo.vistaHD(id), id);
  await pg.waitForTimeout(2500); await pg.evaluate(() => window.museo.passo(2));
  const et = await pg.evaluate(() => document.getElementById('etichetta').classList.contains('vis'));
  const chiudi = await pg.evaluate(() => !document.getElementById('btnChiudiVista').hidden);
  await pg.screenshot({ path: path.join(uscita, `vista_${id}_${W}.jpg`), quality: 80 });
  R.vista.push({ id, etichetta_visibile: et, bottone_chiudi: chiudi });
  await pg.evaluate(() => window.museo.chiudiVistaHD()); await pg.evaluate(() => window.museo.passo(2));
}
R.errori = log.filter(l => !/GPU stall|Vettura arrivata|ReadPixels/.test(l));
fs.writeFileSync(path.join(uscita, `verifica_${W}x${H}${Q ? '_' + Q : ''}.json`), JSON.stringify(R, null, 1));
console.log(JSON.stringify({ ostacoli: R.ostacoli, ostacoli_ko: R.ostacoli_ko.length, joystick_ko: R.joystick.filter(j => !j.ok).length, joystick: R.joystick.length, guida_tappe: R.guida.tappe, guida_dentro: R.guida.dentro_arredo.length, vista: R.vista, errori: R.errori.slice(0, 15) }, null, 1));
await b.close(); srv.close();
