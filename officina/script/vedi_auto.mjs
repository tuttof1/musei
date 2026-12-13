import { chromium } from 'playwright';
import http from 'http'; import fs from 'fs'; import path from 'path';
const root='/home/claude/lavoro/viewer';
const srv=http.createServer((q,s)=>{const p=path.join(root,decodeURIComponent(q.url.split('?')[0]));fs.readFile(p,(e,d)=>{if(e){s.writeHead(404);s.end();return;}s.writeHead(200,{'Content-Type':p.endsWith('.html')?'text/html':p.endsWith('.js')?'text/javascript':'application/octet-stream'});s.end(d);});}).listen(8765);
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const pg=await b.newPage({viewport:{width:1200,height:520}});
pg.on('console',m=>{if(m.type()==='error')console.log('ERR',m.text())});
await pg.goto('http://localhost:8765/index.html'); await pg.waitForFunction(()=>window.pronto);
for(const n of process.argv.slice(2)){
  for(const [suf,az] of [['a',Math.PI/2],['b',0.7]]){
    const dim=await pg.evaluate(([f,a])=>window.mostra(f,a),['auto/auto_'+n+'.glb',az]);
    await pg.locator('canvas').screenshot({path:`/home/claude/lavoro/anteprime/v_${n}_${suf}.png`});
    if(suf==='a') console.log(n,dim);
  }
}
await b.close(); srv.close();
