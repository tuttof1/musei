# Monta la Sala giochi (giochi-v1): mappe di luce -> webp (pulite con OpenImageDenoise), sala -> glb compresso,
# schermi e video dei giochi, tutto cifrato con la chiave dell'archivio (dalla variabile CHIAVE_MUSEI, mai nei file), e la pagina.
# Uso: CHIAVE_MUSEI=<hash> python3 monta_giochi.py <cartella_cottura> <cartella_uscita>
import os, sys, json, math, subprocess, shutil, io
import numpy as np, cv2
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
QUI = os.path.dirname(os.path.abspath(__file__)); RADICE = os.path.dirname(QUI)
sys.path.insert(0, QUI); import oidn_lm
H = os.environ.get('CHIAVE_MUSEI'); assert H and len(H) == 64, 'manca la chiave (variabile CHIAVE_MUSEI)'
K = AESGCM(bytes.fromhex(H))
COT, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True); os.makedirs(f'{OUT}/media', exist_ok=True)
def cifra(dati, dst):
    iv = os.urandom(12); open(dst, 'wb').write(b'TF1C' + iv + K.encrypt(iv, dati, None)); return len(dati)

# ---------------------------------------------------------------- luce
GRUPPI = ['pavimento', 'pareti', 'soffitto', 'arredo']
luce = {}
for scen in ('giorno', 'sera'):
    if not all(os.path.exists(f'{COT}/lm_{g}_{scen}.npy') for g in GRUPPI): print('manca la luce', scen); continue
    luce[scen] = {'k': {}}
    for g in GRUPPI:
        a = np.load(f'{COT}/lm_{g}_{scen}.npy')[::-1]
        # ogni gruppo ha la sua scala (i neon fanno pareti molto più chiare del pavimento): niente bruciature
        v = a[a.sum(2) > 1e-6].ravel(); scala = 0.92 / float(np.percentile(v, 99.7))
        luce[scen]['k'][g] = round(math.pi / scala, 4)
        m = (a.sum(2) > 1e-7).astype(np.uint8)
        a = np.maximum(oidn_lm.pulisci(np.ascontiguousarray(a)), 0) * m[:, :, None]
        e = np.clip(a * scala, 0, 1) ** (1 / 2.2); d = (e * 255 + 0.5).astype(np.uint8)
        sig = {'pareti': 1.0, 'soffitto': 1.2}.get(g, 0.5)
        mf = m.astype(np.float32)
        num = cv2.GaussianBlur(d.astype(np.float32) * mf[:, :, None], (0, 0), sig); den = cv2.GaussianBlur(mf, (0, 0), sig)[:, :, None]
        d = np.where(m[:, :, None] > 0, np.clip(num / np.maximum(den, 1e-4), 0, 255), d).astype(np.uint8)
        mm = cv2.erode(m, np.ones((3, 3), np.uint8)); buco = (mm == 0).astype(np.uint8)
        if buco.any() and mm.any(): d = cv2.inpaint(np.ascontiguousarray(d), buco, 3, cv2.INPAINT_TELEA)
        for suf, f in (('', 1), ('_m', 2)):
            dd = d if f == 1 else cv2.resize(d, (d.shape[1] // 2, d.shape[0] // 2), interpolation=cv2.INTER_AREA)
            ok, b = cv2.imencode('.webp', np.ascontiguousarray(dd[:, :, ::-1]), [cv2.IMWRITE_WEBP_QUALITY, 88])
            cifra(b.tobytes(), f'{OUT}/lm_{g}_{scen}{suf}.webpx')
            if f == 1: cv2.imwrite(f'{COT}/anteprima_lm_{g}_{scen}.png', np.ascontiguousarray(dd[:, :, ::-1]))
        print('luce', scen, g, d.shape)
print('scale', luce)

# ---------------------------------------------------------------- sala: glb compresso (meshopt, trame webp piccole) e cifrato
tmp = '/tmp/giochi_glb'; os.makedirs(tmp, exist_ok=True)
NPX = ['npx', '--prefix', RADICE, 'gltf-transform']
subprocess.run(NPX + ['resize', f'{COT}/sala_grezza.glb', f'{tmp}/a.glb', '--width', '1024', '--height', '1024'], check=True, capture_output=True)
subprocess.run(NPX + ['webp', f'{tmp}/a.glb', f'{tmp}/b.glb', '--quality', '82'], check=True, capture_output=True)
subprocess.run(NPX + ['meshopt', f'{tmp}/b.glb', f'{tmp}/c.glb'], check=True, capture_output=True)
mb = cifra(open(f'{tmp}/c.glb', 'rb').read(), f'{OUT}/sala.glbx') / 1048576
print('sala', round(mb, 2), 'MB')

# ---------------------------------------------------------------- schermi e video dei giochi
MED = os.path.join(RADICE, 'giochi', 'media')
for f in sorted(os.listdir(MED)):
    cifra(open(os.path.join(MED, f), 'rb').read(), f'{OUT}/media/{f}x')
# panorami della Vista HD (calcolati in Blender): webp cifrati
PANODIR = os.path.join(os.path.dirname(os.path.abspath(COT)), 'pano')
for f in sorted(os.listdir(PANODIR)) if os.path.isdir(PANODIR) else []:
    if f.startswith('pano_') and f.endswith('.png'):
        ok, b = cv2.imencode('.webp', cv2.imread(os.path.join(PANODIR, f)), [cv2.IMWRITE_WEBP_QUALITY, 86])
        cifra(b.tobytes(), f'{OUT}/{f[:-4]}.webpx'); print('panorama', f)
shutil.copy('/home/claude/musei/caschi-v2/chiave.bin', f'{OUT}/chiave.bin')     # «Tutto F1 · musei», cifrato con la stessa chiave

# ---------------------------------------------------------------- dati per la pagina
P = json.load(open(f'{COT}/posti.json'))
MAC = json.load(open(os.path.join(QUI, 'macchine_v1.json')))
SCHERMO = {'semaforo': 'semaforo', 'pannello_luci': 'pannello_luci', 'casco_nascosto': 'casco_nascosto', 'che_pista': 'che_pista', 'pilota_misterioso': 'pilota_misterioso',
           'di_piu_di_meno': 'di_piu_di_meno', 'strada_campione': 'strada_campione', 'quiz_campioni': 'quiz', 'quiz_generali': 'quiz'}
TESTI = {
    'semaforo': 'Cinque luci rosse, poi il buio: quanto ci metti a scattare?',
    'pannello_luci': 'Trenta secondi e dodici luci che si accendono a caso: toccale più in fretta che puoi.',
    'casco_nascosto': 'Del casco vedi solo una striscia: di chi è? Tre tentativi, e a ogni errore la striscia si allarga.',
    'che_pista': 'Un pezzo di tracciato, disegnato come nel Volume 3: cinque tentativi per riconoscere la pista.',
    'pilota_misterioso': 'Uno dei piloti dei libri si nasconde dietro le caselle: sei tentativi per scoprire chi è.',
    'di_piu_di_meno': 'Due piloti e un numero nascosto: chi ha vinto di più, chi ha corso di più? Vai avanti finché non sbagli.',
    'strada_campione': 'Le squadre di una carriera, una tappa alla volta: di chi è questa strada?',
    'quiz_campioni': 'Tocca un campione e accendi il suo podio: facile, medio o difficile.',
    'quiz_generali': 'Dieci domande a partita su campioni, squadre, piste e record.',
}
macc = {}
for k, m in MAC['macchine'].items():
    m = dict(m); m['schermo'] = SCHERMO.get(m['gioco']); m['testo'] = TESTI.get(m['gioco'], '')
    macc[k] = m
COLORI = ['#d98c05', '#0d40bf', '#b30d0d', '#0d8033', '#8c1a99', '#d94d05', '#0d73b3', '#bf9905', '#990540', '#1a1a8c', '#cc1a1a', '#0d8c8c']
CREDITI = ('<h3>Sala giochi · crediti</h3><ul>'
           '<li>Sala, cabinati, simulatori, flipper, banco e insegne: modellati da zero per Tutto F1 (Blender); la luce del giorno e della sera è calcolata in Blender (Cycles) e pulita con OpenImageDenoise.</li>'
           '<li>Grafiche dei cabinati, moquette, murale, tabellone e schermi animati: disegnate nel codice della pagina. Nomi e grafiche sono inventati: nessun marchio di videogiochi.</li>'
           '<li>Sugli schermi: immagini e brevi filmati dei giochi della sezione «Gioca» dell\'archivio Tutto F1.</li>'
           '<li>Piante in vaso: «Potted Plant 02», Poly Haven (polyhaven.com), licenza CC0.</li>'
           '<li>Programmi: three.js (MIT), postprocessing (Zlib), N8AO (CC0), meshoptimizer (MIT). Caratteri Barlow e Barlow Condensed (SIL OFL).</li>'
           '</ul><p>Il tabellone «Record del giorno» mostra i tempi del Semaforo di partenza giocati oggi su questo telefono.</p>')
DATI = {'versione': 'giochi-v1', 'sale': 'cbd1226a5660d77224790cfa7681e40a', 'sala': P['sala'], 'posti': P['posti'], 'piante': P['piante'],
        'macchine': macc, 'base': MAC['base'], 'colori': COLORI, 'luce': {s: {'k': v['k'], 'esp': {'sera': 1.25, 'giorno': 1.15}[s]} for s, v in luce.items()}, 'mb_sala': round(mb, 2),
        'panorami': [p for p in json.load(open(os.path.join(QUI, 'panorami_v1.json'))) if all(os.path.exists(os.path.join(PANODIR, f"{p['file']}_{s}.png")) for s in ('giorno', 'sera'))],
        'crediti': CREDITI, 'qualita': {'file_foto': 'sala-giochi'}}

# ---------------------------------------------------------------- pagina: testa e stile dei musei (caratteri inclusi), corpo e programma della sala
base = open('/home/claude/musei/caschi-v2/index.html', encoding='utf-8').read()
testa = base[:base.index('</style>')]
testa = testa.replace('<title>Museo dei caschi · Tutto F1</title>', '<title>Sala giochi · Tutto F1</title>').replace('<meta name="theme-color" content="#f8f6ee">', '<meta name="theme-color" content="#0b0b14">')
STILE = open(os.path.join(RADICE, 'pagina', 'stile.css'), encoding='utf-8').read()
CORPO = open(os.path.join(RADICE, 'pagina', 'corpo.html'), encoding='utf-8').read()
IMPORT = base[base.index('<script type="importmap">'):base.index('</head>')]
JS = open(os.path.join(RADICE, 'pagina', 'sala_giochi.js'), encoding='utf-8').read().replace('__DATI__', json.dumps(DATI, ensure_ascii=False))
html = testa + STILE + '</style>\n' + IMPORT + '</head>\n<body>\n' + CORPO + '\n<script type="module">\n' + JS + '\n</script>\n</body>\n</html>\n'
assert H not in html
open(f'{OUT}/index.html', 'w', encoding='utf-8').write(html)
tot = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(OUT) for f in fs) / 1048576
print('pagina pronta', OUT, round(tot, 1), 'MB in tutto')
