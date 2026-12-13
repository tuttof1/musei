import { chromium } from 'playwright'; import http from 'http'; import fs from 'fs'; import path from 'path';
const cart=process.argv[2];
const srv=http.createServer((q,s)=>{const p=path.join(cart,decodeURIComponent(q.url.split('?')[0]));fs.readFile(p,(e,d)=>{if(e){s.writeHead(404);s.end();return;}s.writeHead(200,{'Content-Type':p.endsWith('.html')?'text/html':'application/octet-stream'});s.end(d);});}).listen(0);
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const pg=await b.newPage();
await pg.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**',r=>{const rel=r.request().url().split('three@0.170.0/')[1];r.fulfill({path:'/home/claude/lavoro/node_modules/three/'+rel,contentType:'text/javascript'});});
await pg.goto(`http://localhost:${srv.address().port}/index.html?prova`); await pg.waitForFunction(()=>window.museoPronto,null,{timeout:240000});
const r=await pg.evaluate(()=>{const sc=window.museo.scene; const out=[];
 for (const y of [0.3,1.0,1.65,2.2]) for (const x of [-0.5,0,0.5]) {
  const o={x,y,z:16.75}; const T=sc.children; 
  const ray=new (sc.constructor.prototype.constructor===undefined?Object:Object)();
 } return 'ok';});
// usa three dalla pagina tramite import dinamico
await pg.evaluate(()=>window.museo.apriSubito()); const r2=await pg.evaluate(async()=>{const THREE=await import('three'); const sc=window.museo.scene; sc.updateMatrixWorld(true); const res=[];
 for (const y of [0.3,1.0,1.65,2.2]) for (const x of [-0.6,-0.3,0,0.3,0.6]) {
  const rc=new THREE.Raycaster(new THREE.Vector3(x,y,16.75), new THREE.Vector3(0,0,-1), 0, 5.5);
  const h=rc.intersectObjects(sc.children,true).filter(i=>i.object.visible && !(i.object.material&&i.object.material.visible===false));
  res.push([x,y,h.map(i=>(i.object.name||i.object.type)+'@'+i.distance.toFixed(2)+(i.object.material&&i.object.material.transparent?'(vetro)':'')).slice(0,6).join(' ')]);
 } return res;});
console.log(r2.map(a=>a.join(' | ')).join('\n')); await b.close(); srv.close();
