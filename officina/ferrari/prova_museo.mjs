// prova headless: server locale, three.js locale al posto del CDN, screenshot delle viste richieste
import { chromium } from 'playwright';
import http from 'http'; import fs from 'fs'; import path from 'path';
const [cart, uscita, viste, w, h] = [process.argv[2], process.argv[3], JSON.parse(process.argv[4]), +(process.argv[5] || 1280), +(process.argv[6] || 720)];
const tipi = { '.html': 'text/html', '.js': 'text/javascript', '.webp': 'image/webp', '.glb': 'model/gltf-binary', '.m4a': 'audio/mp4' };
const srv = http.createServer((q, s) => { const p = path.join(cart, decodeURIComponent(q.url.split('?')[0])); fs.readFile(p, (e, d) => { if (e) { s.writeHead(404); s.end(); return; } s.writeHead(200, { 'Content-Type': tipi[path.extname(p)] || 'application/octet-stream' }); s.end(d); }); }).listen(0);
const port = srv.address().port;
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const pg = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1, hasTouch: w < 600, isMobile: w < 600 });
const log = [];
pg.on('console', m => log.push(m.type() + ': ' + m.text())); pg.on('pageerror', e => log.push('PAGEERROR: ' + e.message));
await pg.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**', r => { const rel = r.request().url().split('three@0.170.0/')[1]; r.fulfill({ path: '' + (process.env.NM || '/home/claude/lav/node/node_modules') + '/three/' + rel, contentType: 'text/javascript' }); });
await pg.route('https://cdn.jsdelivr.net/npm/postprocessing@6.39.6/**', r => { const rel = r.request().url().split('postprocessing@6.39.6/')[1]; r.fulfill({ path: '' + (process.env.NM || '/home/claude/lav/node/node_modules') + '/postprocessing/' + rel, contentType: 'text/javascript' }); });
await pg.route('https://cdn.jsdelivr.net/npm/n8ao@2.1.1/**', r => { const rel = r.request().url().split('n8ao@2.1.1/')[1]; r.fulfill({ path: '' + (process.env.NM || '/home/claude/lav/node/node_modules') + '/n8ao/' + rel, contentType: 'text/javascript' }); });
await pg.goto(`http://localhost:${port}/index.html?prova&pr=1` + (process.env.Q ? '&q=' + process.env.Q : ''));
try { await pg.waitForFunction(() => window.museoPronto, null, { timeout: 240000 }); } catch (e) { console.log('NON PRONTO'); console.log(log.join('\n')); await b.close(); srv.close(); process.exit(1); }
await pg.evaluate(() => window.museo.apriSubito());
const t0 = Date.now();
try { await pg.waitForFunction(() => window.vettureCaricateS1 || window.vettureCaricate, null, { timeout: 300000 }); } catch (e) { console.log('vetture s1 non arrivate in tempo'); }
console.log('vetture s1 in', (Date.now() - t0) / 1000, 's');
for (const v of viste) {
  await pg.evaluate(v.js);
  if (v.attesa) await pg.waitForFunction(v.attesa, null, { timeout: 300000 }).catch(() => console.log('attesa scaduta', v.nome));
  for (let i = 0; i < (v.passi || 1); i++) await pg.evaluate(() => window.museo.passo(1));
  await pg.waitForTimeout(v.pausa || 1200);
  await pg.evaluate(() => window.museo.passo(1));
  await pg.screenshot({ path: path.join(uscita, v.nome + '.png') });
  console.log('foto', v.nome);
}
console.log(log.filter(l => !l.includes('Vettura arrivata') && !l.includes('GPU stall')).slice(0, 80).join('\n'));
await b.close(); srv.close();
