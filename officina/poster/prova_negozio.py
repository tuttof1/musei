# Foto di prova del negozio (Playwright): telefono e PC, giorno e sera. Chiave da CHIAVE_MUSEI.
# Uso: CHIAVE_MUSEI=... python3 prova_negozio.py cartella_pagina cartella_foto
import asyncio, os, sys, subprocess, time
from playwright.async_api import async_playwright
PAG, FOTO = sys.argv[1], sys.argv[2]; os.makedirs(FOTO, exist_ok=True)
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8765', '--directory', os.path.dirname(os.path.abspath(PAG))], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1); URL = 'http://localhost:8765/' + os.path.basename(os.path.abspath(PAG)) + '/'
VISTE = [('ingresso', 0, 3.6, 0, -0.03), ('banco', 1.6, 0.9, 0.25, -0.02), ('parete_sx', 1.0, 0.0, 1.5708, 0.0), ('parete_dx', -1.0, -0.5, -1.5708, 0.02), ('espositori', 0.0, 3.0, 0.0, -0.35), ('fondo_alto', 0.0, 1.0, 0.0, 0.32)]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        for nome, vp, mob in [x for x in (('tel', {'width': 390, 'height': 844}, True), ('pc', {'width': 1366, 'height': 768}, False)) if x[0] in os.environ.get('SCHERMI', 'tel,pc')]:
            ctx = await b.new_context(viewport=vp, device_scale_factor=2 if mob else 1, is_mobile=mob, has_touch=mob)
            await ctx.add_init_script("localStorage.setItem('staticrypt_passphrase', '%s')" % os.environ['CHIAVE_MUSEI'])
            pg = await ctx.new_page(); err = []
            pg.on('console', lambda m: err.append(m.text) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: err.append(str(e)))
            for mom in sys.argv[3].split(',') if len(sys.argv) > 3 else ('giorno', 'sera'):
                await pg.goto(URL + '?prova&q=' + os.environ.get('Q', 'bassa') + '&pr=1&luce=' + mom + os.environ.get('EXTRA', '')); await pg.wait_for_function('window.negozioPronto === true', timeout=240000)
                await pg.evaluate('negozio.dentro()'); await pg.wait_for_timeout(1200)
                for v in [v for v in VISTE if v[0] in os.environ.get('VISTE', ','.join(x[0] for x in VISTE))]:
                    await pg.evaluate(f'negozio.metti({v[1]},{v[2]},{v[3]},{v[4]}); negozio.passo(1)'); await pg.wait_for_timeout(300)
                    await pg.screenshot(path=f'{FOTO}/{nome}_{mom}_{v[0]}.jpg', type='jpeg', quality=82)
                if mom == 'giorno' and not os.environ.get('VISTE'):
                    await pg.evaluate("negozio.apriDaCornice('C01')"); await pg.wait_for_timeout(2500); await pg.screenshot(path=f'{FOTO}/{nome}_poster_aperto.jpg', type='jpeg', quality=82)
                    await pg.evaluate("negozio.chiudiPoster(); negozio.apriSfoglia()"); await pg.wait_for_timeout(2500); await pg.screenshot(path=f'{FOTO}/{nome}_sfoglia.jpg', type='jpeg', quality=82)
                    await pg.evaluate("negozio.chiudiSfoglia()")
                if os.environ.get('PANO'):
                    await pg.evaluate("negozio.metti(0,3.9,0,0); negozio.apriPanorama('ingresso')"); await pg.wait_for_timeout(5000)
                    await pg.evaluate('negozio.passo(1)'); await pg.wait_for_timeout(400); await pg.screenshot(path=f'{FOTO}/{nome}_{mom}_vistahd.jpg', type='jpeg', quality=82)
                    await pg.evaluate("negozio.chiudiPanorama()")
            print(nome, 'errori:', [e for e in err if 'GPU stall' not in e][:8])
            await ctx.close()
        await b.close()
asyncio.run(main()); srv.terminate()
