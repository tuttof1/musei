import { chromium } from 'playwright';
import http from 'http'; import fs from 'fs'; import path from 'path'; import { execSync } from 'child_process';
const cart = process.argv[2];
const tipi = { '.html': 'text/html', '.js': 'text/javascript', '.webp': 'image/webp', '.glb': 'model/gltf-binary' };
const srv = http.createServer((q, s) => { const p = path.join(cart, decodeURIComponent(q.url.split('?')[0])); fs.readFile(p, (e, d) => { if (e) { s.writeHead(404); s.end(); return; } s.writeHead(200, { 'Content-Type': tipi[path.extname(p)] || 'application/octet-stream' }); s.end(d); }); }).listen(0);
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const pg = await b.newPage({ viewport: { width: 1280, height: 720 } });
for (const [pk, dir] of [['three@0.170.0', 'three'], ['postprocessing@6.39.6', 'postprocessing'], ['n8ao@2.1.1', 'n8ao']])
  await pg.route(`https://cdn.jsdelivr.net/npm/${pk}/**`, r => { const rel = r.request().url().split(pk + '/')[1]; r.fulfill({ path: '/home/claude/lavoro/node_modules/' + dir + '/' + rel, contentType: 'text/javascript' }); });
const rss = () => { const o = execSync("ps -eo rss,comm | awk '/chrome/{s+=$1} END{print int(s/1024)}'").toString().trim(); return o + ' MB'; };
const info = async t => console.log(t, rss(), JSON.stringify(await pg.evaluate(() => window.museo.renderer.info.memory)));
await pg.goto(`http://localhost:${srv.address().port}/index.html?prova&pr=1` + (process.env.Q ? '&q=' + process.env.Q : ''));
await pg.waitForFunction(() => window.museoPronto, null, { timeout: 240000 }); await info('pronto');
await pg.evaluate(() => window.museo.apriSubito(0));
await pg.waitForFunction(() => window.saleTuttePronte, null, { timeout: 300000 }); await info('sale pronte');
await pg.waitForFunction(() => window.vettureCaricateL0, null, { timeout: 300000 }); await info('vetture L0');
await pg.evaluate(() => { window.museo.passo(1); }); await info('dopo un disegno');
await b.close(); srv.close();
