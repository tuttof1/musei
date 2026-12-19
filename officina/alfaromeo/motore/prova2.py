# Prova di un museo in Chromium senza schermo: viste fisse, screenshot telefono (390x844) e computer (1280x800)
# uso: python3 prova.py <cartella del museo> <file viste.json> <prefisso uscita> [telefono|computer|entrambi]
import asyncio, json, sys, os, http.server, threading, functools
from playwright.async_api import async_playwright
cartella, viste_f, pref = sys.argv[1], sys.argv[2], sys.argv[3]
modo = sys.argv[4] if len(sys.argv) > 4 else 'entrambi'
VISTE = json.load(open(viste_f))
porta = 8790 + (abs(hash(cartella)) % 50)
srv = http.server.ThreadingHTTPServer(('127.0.0.1', porta), functools.partial(http.server.SimpleHTTPRequestHandler, directory=cartella))
srv.RequestHandlerClass.log_message = lambda *a: None
threading.Thread(target=srv.serve_forever, daemon=True).start()
THREE = '/home/claude/lavoro/node_modules/three'
NM = '/home/claude/lavoro/node_modules'
async def rotta(route):
    u = route.request.url
    for pacco, dove in (('postprocessing@6.39.6/', 'postprocessing/'), ('n8ao@2.1.1/', 'n8ao/')):
        if pacco in u:
            await route.fulfill(path=os.path.join(NM, dove + u.split(pacco)[1]), headers={'content-type': 'application/javascript', 'access-control-allow-origin': '*'}); return
    p = u.split('three@0.170.0/')[1]
    p = p.replace('build/three.module.min.js', 'build/three.module.js')
    f = os.path.join(THREE, p)
    await route.fulfill(path=f, headers={'content-type': 'application/javascript', 'access-control-allow-origin': '*'})
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        formati = {'telefono': dict(viewport={'width': 390, 'height': 844}, device_scale_factor=1, is_mobile=True, has_touch=True), 'computer': dict(viewport={'width': 1280, 'height': 800})}
        for nomef, fmt in formati.items():
            if modo != 'entrambi' and modo != nomef: continue
            ctx = await b.new_context(**fmt)
            pg = await ctx.new_page()
            if os.environ.get('CHIAVE_MUSEI'): await pg.add_init_script("localStorage.setItem('staticrypt_passphrase', '%s')" % os.environ['CHIAVE_MUSEI'])
            await pg.route('https://cdn.jsdelivr.net/**', rotta)
            errori = []
            pg.on('console', lambda m: errori.append(m.text) if m.type in ('error', 'warning') else None)
            pg.on('pageerror', lambda e: errori.append('PAGEERROR ' + str(e)))
            await pg.goto('http://127.0.0.1:%d/index.html?prova&pr=1%s' % (porta, os.environ.get('EXTRA', '')))
            await pg.wait_for_function('window.museoPronto === true || document.getElementById("errore").style.display === "flex"', timeout=180000)
            for v in VISTE:
                if v.get('solo') and v['solo'] != nomef: continue
                for js in v.get('js', []):
                    await pg.evaluate(js)
                if v.get('attendi'):
                    try: await pg.wait_for_function(v['attendi'], timeout=240000)
                    except Exception as e: errori.append('attesa scaduta: ' + v['attendi'])
                await pg.evaluate('museo.passo(%d)' % v.get('passi', 2))
                await pg.screenshot(path='%s_%s_%s.png' % (pref, nomef, v['nome']))
            info = await pg.evaluate('JSON.stringify({stato: museo.stato, pos: museo.posizione, arrivate: museo.arrivate})')
            print(nomef, info)
            for e in errori[:15]: print('  !', e[:300])
            await ctx.close()
        await b.close()
asyncio.run(main())
