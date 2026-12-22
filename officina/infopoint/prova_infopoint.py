# Foto di prova dell'info point (Playwright): telefono e PC, giorno e sera. Chiave da CHIAVE_MUSEI.
# Uso: CHIAVE_MUSEI=... python3 prova_infopoint.py cartella_pagina cartella_foto
import asyncio, os, sys, subprocess, time
from playwright.async_api import async_playwright
PAG, FOTO = sys.argv[1], sys.argv[2]; os.makedirs(FOTO, exist_ok=True)
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8766', '--directory', os.path.dirname(os.path.abspath(PAG))], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1); URL = 'http://localhost:8766/' + os.path.basename(os.path.abspath(PAG)) + '/'
VISTE = [('ingresso', 0, 2.75, 0, -0.03), ('fondo', -1.6, 1.3, 0.3, 0.02), ('sinistra', 1.6, -0.4, 1.5708, 0.0), ('destra', -1.2, 0.4, -1.5708, 0.0), ('vetrate', 2.6, -2.0, 3.1416, -0.02), ('soffitto', 0.0, 2.6, 0.0, 0.45), ('totem', 0.95, -1.15, 0.0, -0.12)]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        for nome, vp, mob in [x for x in (('tel', {'width': 390, 'height': 844}, True), ('pc', {'width': 1366, 'height': 768}, False)) if x[0] in os.environ.get('SCHERMI', 'tel,pc')]:
            ctx = await b.new_context(viewport=vp, device_scale_factor=2 if mob else 1, is_mobile=mob, has_touch=mob)
            await ctx.add_init_script("localStorage.setItem('staticrypt_passphrase', '%s')" % os.environ['CHIAVE_MUSEI'])
            pg = await ctx.new_page(); err = []
            pg.on('console', lambda m: err.append(m.text) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: err.append(str(e)))
            for mom in sys.argv[3].split(',') if len(sys.argv) > 3 else ('giorno', 'sera'):
                await pg.goto(URL + '?prova&q=' + os.environ.get('Q', 'bassa') + '&pr=1&luce=' + mom + os.environ.get('EXTRA', '')); await pg.wait_for_function('window.infopointPronto === true', timeout=240000)
                await pg.evaluate('infopoint.dentro()'); await pg.wait_for_timeout(1200)
                for v in [v for v in VISTE if v[0] in os.environ.get('VISTE', ','.join(x[0] for x in VISTE))]:
                    await pg.evaluate(f'infopoint.metti({v[1]},{v[2]},{v[3]},{v[4]}); infopoint.passo(1)'); await pg.wait_for_timeout(300)
                    await pg.screenshot(path=f'{FOTO}/{nome}_{mom}_{v[0]}.jpg', type='jpeg', quality=82)
                if mom == 'giorno' and not os.environ.get('VISTE'):
                    for k in ('totem_calendario', 'totem_meteo', 'mappa', 'totem_biglietti'):
                        await pg.evaluate(f"infopoint.apri('{k}')"); await pg.wait_for_timeout(3500); await pg.screenshot(path=f'{FOTO}/{nome}_apri_{k}.jpg', type='jpeg', quality=82)
                        await pg.evaluate("infopoint.chiudi()")
                if os.environ.get('PANO'):
                    await pg.evaluate("infopoint.metti(0,2.7,0,0); infopoint.apriPanorama('ingresso')"); await pg.wait_for_timeout(5000)
                    await pg.evaluate('infopoint.passo(1)'); await pg.wait_for_timeout(400); await pg.screenshot(path=f'{FOTO}/{nome}_{mom}_vistahd.jpg', type='jpeg', quality=82)
                    await pg.evaluate("infopoint.chiudiPanorama()")
            print(nome, 'errori:', [e for e in err if 'GPU stall' not in e][:8])
            await ctx.close()
        await b.close()
asyncio.run(main()); srv.terminate()
