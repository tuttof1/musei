// prova headless della sala giochi: server locale, three.js locale al posto del CDN, foto delle viste richieste
// uso: CHIAVE_MUSEI=... node prova_giochi.mjs <cartella> <uscita> '<viste json>' [larghezza] [altezza]
import { chromium } from 'playwright';
import http from 'http'; import fs from 'fs'; import path from 'path';
const [cart, uscita, viste, w, h] = [process.argv[2], process.argv[3], JSON.parse(process.argv[4]), +(process.argv[5] || 1280), +(process.argv[6] || 720)];
const tipi = { '.html': 'text/html', '.js': 'text/javascript' };
const srv = http.createServer((q, s) => { const p = path.join(cart, decodeURIComponent(q.url.split('?')[0])); fs.readFile(p, (e, d) => { if (e) { s.writeHead(404); s.end(); return; } s.writeHead(200, { 'Content-Type': tipi[path.extname(p)] || 'application/octet-stream' }); s.end(d); }); }).listen(0);
const port = srv.address().port;
const NM = '/home/claude/lavoro_giochi/node_modules/';
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] });
const mob = w < 600;
const pg = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1, hasTouch: mob, isMobile: mob });
const log = [];
pg.on('console', m => log.push(m.type() + ': ' + m.text())); pg.on('pageerror', e => log.push('PAGEERROR: ' + e.message));
for (const [pkg, ver] of [['three', '0.170.0'], ['postprocessing', '6.39.6'], ['n8ao', '2.1.1']])
  await pg.route(`https://cdn.jsdelivr.net/npm/${pkg}@${ver}/**`, r => { const rel = r.request().url().split(`${pkg}@${ver}/`)[1]; r.fulfill({ path: NM + pkg + '/' + rel, contentType: 'text/javascript' }); });
await pg.goto(`http://localhost:${port}/`);
await pg.evaluate(hx => localStorage.setItem('staticrypt_passphrase', hx), process.env.CHIAVE_MUSEI);
await pg.goto(`http://localhost:${port}/index.html?prova&pr=1` + (process.env.Q ? '&q=' + process.env.Q : '') + (process.env.LUCE ? '&luce=' + process.env.LUCE : ''));
try { await pg.waitForFunction(() => window.salaPronta, null, { timeout: 300000 }); } catch (e) { console.log('NON PRONTA'); console.log(log.join('\n')); await b.close(); srv.close(); process.exit(1); }
if (process.env.Q === 'alta') await pg.waitForFunction(() => window.sala.effetti, null, { timeout: 60000 }).catch(() => console.log('effetti non accesi'));
for (const v of viste) {
  await pg.evaluate(v.js);
  for (let i = 0; i < (v.passi || 1); i++) await pg.evaluate(() => window.sala.passo(1));
  await pg.waitForTimeout(v.pausa || 800);
  await pg.evaluate(() => window.sala.passo(1));
  await pg.screenshot({ path: path.join(uscita, v.nome + '.png') });
  console.log('foto', v.nome);
}
console.log(log.slice(0, 60).join('\n'));
await b.close(); srv.close();
