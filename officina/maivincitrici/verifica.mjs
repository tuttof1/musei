// Verifica di un museo «a sale e piani» v2: errori in console, joystick contro l'arredo, visita guidata che non attraversa l'arredo,
// Vista HD (etichette nascoste), foto da computer o da telefono.
// Uso: node verifica.mjs cartella uscita_png larghezza altezza [sale]
import { chromium } from 'playwright';
import http from 'http'; import fs from 'fs'; import path from 'path';
const [cart, usc, w, h] = [process.argv[2], process.argv[3], +process.argv[4], +process.argv[5]];
const tipi = { '.html': 'text/html', '.js': 'text/javascript', '.webp': 'image/webp', '.glb': 'model/gltf-binary' };
const srv = http.createServer((q, s) => { const p = path.join(cart, decodeURIComponent(q.url.split('?')[0])); fs.readFile(p, (e, d) => { if (e) { s.writeHead(404); s.end(); return; } s.writeHead(200, { 'Content-Type': tipi[path.extname(p)] || 'application/octet-stream' }); s.end(d); }); }).listen(0);
const port = srv.address().port;
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const tel = w < 600;
const pg = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1, hasTouch: tel, isMobile: tel });
const log = [], err = [];
pg.on('console', m => { log.push(m.type() + ': ' + m.text()); if (m.type() === 'error') err.push(m.text()); }); pg.on('pageerror', e => err.push('PAGEERROR: ' + e.message));
pg.on('requestfailed', r => { if (!r.url().includes('jsdelivr')) err.push('RICHIESTA FALLITA: ' + r.url()); });
for (const [pk, dir] of [['three@0.170.0', 'three'], ['postprocessing@6.39.6', 'postprocessing'], ['n8ao@2.1.1', 'n8ao']])
  await pg.route(`https://cdn.jsdelivr.net/npm/${pk}/**`, r => { const rel = r.request().url().split(pk + '/')[1]; r.fulfill({ path: '/home/claude/lavoro/node_modules/' + dir + '/' + rel, contentType: 'text/javascript' }); });
await pg.route('**/*.glb', async r => { const u = new URL(r.request().url()); const p = path.join(cart, decodeURIComponent(u.pathname)); if (!fs.existsSync(p)) { err.push('MANCA ' + u.pathname); } await r.continue(); });
const risultati = {};
await pg.exposeFunction('__foto', async n => { await pg.screenshot({ path: path.join(usc, n + '.png') }); });
if (process.env.VISTE) await pg.addInitScript(v => { window.FOTO_PROVA = JSON.parse(v); }, fs.readFileSync(process.env.VISTE, 'utf8'));
await pg.goto(`http://localhost:${port}/index.html?prova&pr=1` + (process.env.Q ? '&q=' + process.env.Q : ''));
await pg.waitForFunction(() => window.museoPronto, null, { timeout: 240000 });
const nl = await pg.evaluate(() => window.museo.DATI.livelli.length);
const sale = process.argv[6] ? process.argv[6].split(',').map(Number) : [...Array(nl).keys()];
await pg.evaluate(() => window.museo.apriSubito(0));
await pg.waitForFunction(() => window.saleTuttePronte, null, { timeout: 300000 }).catch(() => err.push('sale non pronte'));
const foto = async n => { await pg.evaluate(() => window.museo.passo(1)); await pg.waitForTimeout(700); await pg.evaluate(() => window.museo.passo(1)); await pg.screenshot({ path: path.join(usc, n + '.png') }); };
for (const k of sale) {
  const r = risultati[k] = {};
  // si entra nella sala come un visitatore: la memoria tiene solo questa sala e le vicine
  await pg.evaluate(async k => { const M = window.museo, D = M.DATI; const x = D.sale ? D.sale[k][0] + 10 : 12; M.metti(x, D.sale ? 17 : 12, 0, 0, D.livelli[k]);
    for (let i = 0; i < 6; i++) { M.passo(1); await new Promise(r => setTimeout(r, 550)); } await M.alza(k); M.chiediLivello(k); }, k);
  await pg.waitForFunction(k => window['vettureCaricateL' + k], k, { timeout: 300000 }).catch(() => err.push('vetture L' + k + ' non arrivate'));
  // ---- joystick contro ogni ostacolo dell'arredo: si parte a 2 m e si spinge contro; alla fine si deve restare fuori
  r.joystick = await pg.evaluate(k => {
    const M = window.museo, D = M.DATI, ost = (D.ostacoli || {})[k] || [], y0 = D.livelli[k];
    let dentro = 0, provati = 0;
    for (let i = 0; i < ost.length; i += Math.max(1, Math.floor(ost.length / 40))) {
      const [x, z, rr] = ost[i];
      for (const a of [0, 1.57, 3.14, 4.71]) {
        const sx = x + Math.cos(a) * (rr + 1.6), sz = z + Math.sin(a) * (rr + 1.6);
        const s = M.sistema(sx, sz, y0); if (s[2] === null) continue;
        M.metti(s[0], s[1], Math.atan2(-(x - s[0]), -(z - s[1])), 0, y0); M.joy(0, -1);
        for (let t = 0; t < 70; t++) M.salta(0.05);
        M.joy(0, 0);
        const p = M.posizione; provati++;
        for (const [ox, oz, orr] of ost) if (Math.hypot(p[0] - ox, p[2] - oz) < orr - 0.02) { dentro++; break; }
      }
    }
    return { provati, dentro };
  }, k);
  // ---- visita guidata: ogni tappa della sala, i punti del volo non devono passare dentro l'arredo
  r.guida = await pg.evaluate(async k => {
    const M = window.museo, D = M.DATI, ost = (D.ostacoli || {})[k] || [];
    const tappe = M.schede ? M.schede.map((s, i) => [s, i]).filter(([s]) => s.livello === k) : [];
    let colpi = 0, voli = 0, finite = 0;
    { const x = D.sale ? D.sale[k][0] + 23 : 15; M.metti(x, D.sale ? 17 : 12, 0, 0, D.livelli[k]); const s = M.sistema(x, D.sale ? 17 : 12, D.livelli[k]); M.metti(s[0], s[1], 0, 0, D.livelli[k]); }
    for (const [, i] of tappe) {
      M.vaiGuida(i); voli++;
      for (let t = 0; t < 160 && M.stato === 'volo'; t++) {
        M.passo(1, 1 / 30); const p = M.camera;
        if (p[1] - D.livelli[k] < 2.2) for (const [ox, oz, orr] of ost) if (orr > 0.3 && Math.hypot(p[0] - ox, p[2] - oz) < orr - 0.05) { colpi++; (window.__colpi = window.__colpi || []).push([i, M.schede[i].ped || M.schede[i].id, p.map(v => +v.toFixed(2)), [ox, oz, orr]]); break; }
      }
      if (M.stato === 'osserva' || M.stato === 'giro') finite++;
    }
    M.tornaAlMuseo(); M.salta(6);
    return { voli, finite, colpi, dove: (window.__colpi || []).slice(0, 12) };
  }, k);
  if (process.env.SOLO_GUIDA) continue;
  // ---- vista HD: vicino a ogni panorama della sala compare il tasto; aperto, niente etichette
  r.vista = await pg.evaluate(async k => {
    const M = window.museo, D = M.DATI, out = [];
    for (const p of (D.panorami || []).filter(p => (p.livello || 0) === k)) {
      M.metti(p.x + 0.6, p.z, 0, 0, D.livelli[k]); await new Promise(r => setTimeout(r, 900));
      const tasto = !document.getElementById('btnVista').hidden;
      if (tasto) document.getElementById('btnVista').click();
      await new Promise(r => setTimeout(r, 2500));
      const et = getComputedStyle(document.getElementById('etichetta')).display === 'none' || !document.getElementById('etichetta').classList.contains('vis');
      out.push({ id: p.id, tasto, aperta: M.stato === 'pano', etichetteNascoste: et });
      M.passo(1); await new Promise(r => setTimeout(r, 300));
      if (window.__foto) await window.__foto('vista_' + p.id);
      document.getElementById('btnChiudiVista').click(); await new Promise(r => setTimeout(r, 300));
    }
    return out;
  }, k);
  // ---- foto di controllo della sala
  for (const [n, v] of Object.entries(await pg.evaluate(k => (window.FOTO_PROVA || {})[k] || {}, k))) { await pg.evaluate(v); await foto(`L${k}_${n}`); }
}
risultati.memoria = await pg.evaluate(() => ({ hd: Object.entries(window.museo.LUCE_LIV).filter(([k, r]) => r.stato === 'hd').map(([k]) => +k), arredo: Object.entries(window.museo.ARR).filter(([k, a]) => a.stato === 'si').map(([k]) => +k), mem: performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1048576) : null }));
console.log(JSON.stringify(risultati, null, 1));
console.log('ERRORI:', err.length ? err.join('\n') : 'nessuno');
console.log(log.filter(l => /error|warn/i.test(l) && !l.includes('GPU stall')).slice(0, 30).join('\n'));
await b.close(); srv.close();
