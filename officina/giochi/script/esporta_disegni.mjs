// salva i disegni fatti nel codice della pagina (insegne, fianchi, moquette, schermi animati…) per i panorami in Blender
import { chromium } from 'playwright';
import http from 'http'; import fs from 'fs'; import path from 'path';
const [cart, uscita] = [process.argv[2], process.argv[3]];
fs.mkdirSync(uscita, { recursive: true });
const srv = http.createServer((q, s) => { const p = path.join(cart, decodeURIComponent(q.url.split('?')[0])); fs.readFile(p, (e, d) => { if (e) { s.writeHead(404); s.end(); return; } s.writeHead(200, { 'Content-Type': p.endsWith('.html') ? 'text/html' : 'application/octet-stream' }); s.end(d); }); }).listen(0);
const port = srv.address().port, NM = '/home/claude/lavoro_giochi/node_modules/';
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const pg = await b.newPage({ viewport: { width: 1280, height: 720 } });
for (const [pkg, ver] of [['three', '0.170.0'], ['postprocessing', '6.39.6'], ['n8ao', '2.1.1']])
  await pg.route(`https://cdn.jsdelivr.net/npm/${pkg}@${ver}/**`, r => { const rel = r.request().url().split(`${pkg}@${ver}/`)[1]; r.fulfill({ path: NM + pkg + '/' + rel, contentType: 'text/javascript' }); });
await pg.goto(`http://localhost:${port}/`); await pg.evaluate(hx => localStorage.setItem('staticrypt_passphrase', hx), process.env.CHIAVE_MUSEI);
await pg.goto(`http://localhost:${port}/index.html?prova&pr=1&q=bassa&luce=sera`);
await pg.waitForFunction(() => window.salaPronta, null, { timeout: 300000 });
await pg.evaluate(() => window.sala.passo(1, 1.3));
const d = await pg.evaluate(() => window.sala.disegni());
const mappa = {};
for (const [k, url] of Object.entries(d)) { const f = path.join(uscita, k + '.png'); fs.writeFileSync(f, Buffer.from(url.split(',')[1], 'base64')); mappa[k] = f; }
// schermi dei giochi: le immagini ferme
const DATI = await pg.evaluate(() => window.sala.DATI);
for (const [id, m] of Object.entries(DATI.macchine)) if (id.startsWith('C') && m.schermo) mappa['cab_schermo_' + id.slice(1)] = '/home/claude/lavoro_giochi/giochi/media/schermo_' + m.schermo + '.webp';
fs.writeFileSync(path.join(uscita, 'disegni.json'), JSON.stringify(mappa, null, 1));
fs.copyFileSync('/home/claude/lavoro_giochi/script/panorami_v1.json', path.join(uscita, 'panorami.json'));
console.log(Object.keys(mappa).length, 'disegni');
await b.close(); srv.close();
