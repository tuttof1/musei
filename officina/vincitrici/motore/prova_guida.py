# Visita guidata: segue ogni volo e conta i punti che passano dentro l'arredo o le pedane (a metà volo)
import asyncio, sys, os, json, functools, threading, http.server
from playwright.async_api import async_playwright
sys.argv += []
cart = sys.argv[1]
porta = 8850
srv = http.server.ThreadingHTTPServer(('127.0.0.1', porta), functools.partial(http.server.SimpleHTTPRequestHandler, directory=cart))
srv.RequestHandlerClass.log_message = lambda *a: None
threading.Thread(target=srv.serve_forever, daemon=True).start()
NM = '/home/claude/lavoro/node_modules/'
async def rotta(route):
    u = route.request.url
    for pk, d in (('three@0.170.0/', 'three'), ('postprocessing@6.39.6/', 'postprocessing'), ('n8ao@2.1.1/', 'n8ao')):
        if pk in u: p = u.split(pk)[1]; break
    await route.fulfill(path=os.path.join(NM, d, p.replace('build/three.module.min.js', 'build/three.module.js')), headers={'content-type': 'application/javascript'})
JS = """async () => {
  const r = [];
  for (let i = 0; i < museo.nSchede; i++) {
    museo.vaiGuida(i); const punti = [];
    for (let k = 0; k < 200; k++) { museo.salta(0.04); if (museo.stato !== 'volo') break; const p = museo.posizione; punti.push([p[0], p[2], p[1] - 1.65]); }
    let urti = 0; const a = Math.floor(punti.length * 0.2), b = Math.ceil(punti.length * 0.8);
    for (let k = a; k < b; k++) { const [x, z, q] = punti[k]; const lv = museo.DATI.livelli.reduce((m, y) => Math.abs(y - q) < Math.abs(m - q) ? y : m, 0); if (!museo.libero(x, z, lv)) urti++; }
    for (let k = 0; k < 60 && museo.stato === 'volo'; k++) museo.salta(0.1);
    const det = []; for (let k = a; k < b; k++) { const [x, z, q] = punti[k]; const lv = museo.DATI.livelli.reduce((m, y) => Math.abs(y - q) < Math.abs(m - q) ? y : m, 0); if (!museo.libero(x, z, lv)) det.push([+x.toFixed(1), +z.toFixed(1), +q.toFixed(1)]); }
    r.push([i, museo.stato, punti.length, urti, JSON.stringify(det.slice(0, 3)), JSON.stringify([punti[0], punti[punti.length-1]].map(p => p && p.map(v => +v.toFixed(1))))]);
  }
  return r;
}"""
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 1280, 'height': 800})
        await pg.route('https://cdn.jsdelivr.net/**', rotta)
        err = []; pg.on('pageerror', lambda e: err.append(str(e)))
        await pg.goto('http://127.0.0.1:%d/index.html?prova&pr=1&q=bassa' % porta)
        await pg.wait_for_function('window.museoPronto === true', timeout=180000)
        await pg.evaluate('museo.apriSubito(0)')
        r = await pg.evaluate(JS)
        tot = sum(x[3] for x in r)
        for x in r:
            if x[3]: print('  tappa', x)
        print('tappe', len(r), 'punti dentro arredo a metà volo:', tot, 'errori', err[:3])
        await b.close()
asyncio.run(main())
