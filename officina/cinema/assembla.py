# Monta cinema-vN: mappe di luce, modelli compressi, trame, video, pagina. Cifra tutto se c'è CHIAVE_MUSEI (mai scritta su file).
import os, sys, json, glob, shutil, subprocess, io, math
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, '/home/claude/musei/officina/script'); import oidn_lm
import ctypes
oidn_lm.O.oidnReleaseFilter.argtypes = [ctypes.c_void_p]; oidn_lm.O.oidnReleaseDevice.argtypes = [ctypes.c_void_p]
def pulisci(a):
    O = oidn_lm.O; a = np.ascontiguousarray(a[:, :, :3], dtype=np.float32); out = np.empty_like(a); H, W = a.shape[:2]
    d = O.oidnNewDevice(1); O.oidnCommitDevice(d); f = O.oidnNewFilter(d, b'RT')
    O.oidnSetSharedFilterImage(f, b'color', a.ctypes.data, 3, W, H, 0, 0, 0); O.oidnSetSharedFilterImage(f, b'output', out.ctypes.data, 3, W, H, 0, 0, 0)
    O.oidnSetFilterBool(f, b'hdr', True); O.oidnSetFilterInt(f, b'maxMemoryMB', 600); O.oidnCommitFilter(f); O.oidnExecuteFilter(f)
    O.oidnReleaseFilter(f); O.oidnReleaseDevice(d); return out
C = '/home/claude/cin/'; COT = os.environ.get('COTTURA', C + 'cottura'); OUT = sys.argv[1]; ESP = float(os.environ.get('ESP', '1.0'))
os.makedirs(OUT, exist_ok=True); T = '/tmp/cin_tmp'; os.makedirs(T, exist_ok=True)
CH = os.environ.get('CHIAVE_MUSEI')
if CH:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM; K = AESGCM(bytes.fromhex(CH))
def salva(nome, dati):
    if CH: iv = os.urandom(12); dati = b'TF1C' + iv + K.encrypt(iv, dati, None)
    open(os.path.join(OUT, nome), 'wb').write(dati)
def webp(img_rgb, q=86):
    b = io.BytesIO(); Image.fromarray(img_rgb).save(b, 'WEBP', quality=q, method=6); return b.getvalue()
# ---------------------------------------------------------------- mappe di luce
LMS = {'foyer': ['f_pav', 'f_strutt', 'f_arredo'], 'sala': ['s_pav_acc', 's_strutt_acc', 's_arredo_acc', 's_pav_pro', 's_strutt_pro', 's_arredo_pro']}
SC = {}
for stanza, nomi in LMS.items():
    v = np.concatenate([x[x.sum(2) > 1e-6].ravel() for x in (np.load(f'{COT}/lm_{n}.npy') for n in nomi if not n.endswith('_pro'))])
    SC[stanza] = 0.95 / float(np.percentile(v, float(os.environ.get('PERC', '99.3'))))
    for n in nomi:
        a = np.load(f'{COT}/lm_{n}.npy')[::-1]; m = (a.sum(2) > 1e-7).astype(np.uint8)
        if n.endswith('_pro'): a = a * float(os.environ.get('PRO', '0.06'))
        a = np.maximum(pulisci(a), 0) * m[:, :, None]
        e = np.clip(a * SC[stanza], 0, 1) ** (1 / 2.2); d = (e * 255 + 0.5).astype(np.uint8)
        mf = m.astype(np.float32); sig = 0.8
        num = cv2.GaussianBlur(d.astype(np.float32) * mf[:, :, None], (0, 0), sig); den = cv2.GaussianBlur(mf, (0, 0), sig)[:, :, None]
        d = np.where(m[:, :, None] > 0, np.clip(num / np.maximum(den, 1e-4), 0, 255), d).astype(np.uint8)
        mm = cv2.erode(m, np.ones((3, 3), np.uint8)); buco = (mm == 0).astype(np.uint8)
        # estende il colore oltre i bordi delle isole (dilatazioni successive, leggere in memoria)
        dd = d.copy(); mk = mm.copy()
        for _ in range(10):
            dil = cv2.dilate(dd * mk[:, :, None], np.ones((3, 3), np.uint8)); cnt = cv2.dilate(mk, np.ones((3, 3), np.uint8))
            nuovo = (cnt > 0) & (mk == 0); dd[nuovo] = dil[nuovo]; mk = cnt
        d = dd
        salva(f'lm_{n}.webpx', webp(d, 90)); print('luce', n, flush=True)
# ---------------------------------------------------------------- modelli
def gt(*a): subprocess.run(['npx', 'gltf-transform', *a], cwd=C, check=True, capture_output=True)
for n in ('foyer', 'sala', 'poltrona'):
    src = f'{COT}/{n}_grezzo.glb' if n == 'foyer' else f'{COT}/{n}_grezza.glb'
    gt('meshopt', src, f'{T}/{n}.glb'); salva(f'{n}.glbx', open(f'{T}/{n}.glb', 'rb').read())
gt('copy', C + 'ph/pianta/potted_plant_02.gltf', f'{T}/p0.glb'); gt('resize', f'{T}/p0.glb', f'{T}/p1.glb', '--width', '1024', '--height', '1024')
gt('webp', f'{T}/p1.glb', f'{T}/p2.glb', '--quality', '82'); gt('meshopt', f'{T}/p2.glb', f'{T}/p3.glb'); salva('pianta.glbx', open(f'{T}/p3.glb', 'rb').read())
# ---------------------------------------------------------------- trame
TR = {'moquette': ('moquette_diff.png', 1536), 'noce': ('dark_paneled_wood_diff.jpg', 1024), 'legno': ('rosewood_veneer1_diff.jpg', 1024),
      'marmo': ('marble_01_diff.jpg', 1024), 'velluto': ('velour_velvet_diff.jpg', 1024), 'bordeaux': ('velour_velvet_diff.jpg', 1024)}
trame = {}
for k, (f, s) in TR.items():
    im = Image.open(C + 'ph/' + f).convert('RGB').resize((s, s), Image.LANCZOS); salva(f'tex_{k}.webpx', webp(np.array(im), 84)); trame[k] = f'tex_{k}.webpx'
loc = []
for f in sorted(glob.glob(C + 'locandine/*.webp')):
    n = 'loc_' + os.path.basename(f)[10:-5] + '.webpx'; salva(n, open(f, 'rb').read()); loc.append(n)
salva('corridoio.mp4x', open(C + os.environ.get('VIDEO_CORRIDOIO', 'video/corridoio_prova.mp4'), 'rb').read())
salva('film.mp4x', open(C + os.environ.get('VIDEO_FILM', 'video/film_prova.mp4'), 'rb').read())
# panorami
pano = []
for p in json.load(open(C + 'panorami.json')) if os.path.exists(C + 'panorami.json') else []:
    f = C + 'panorami/' + p['id'] + '.png'
    if not os.path.exists(f): continue
    im = Image.open(f).convert('RGB'); b = io.BytesIO(); im.save(b, 'WEBP', quality=84, method=6); salva(f'pano_{p["id"]}.webpx', b.getvalue())
    pano.append(dict(p, file=f'pano_{p["id"]}.webpx'))
if CH: shutil.copy('/home/claude/musei/caschi-v2/chiave.bin', OUT)
# ---------------------------------------------------------------- pagina
pianta = json.load(open(f'{COT}/pianta_cinema.json'))
DATI = dict(versione=os.path.basename(OUT.rstrip('/')), cifrato=bool(CH), sale='cbd1226a5660d77224790cfa7681e40a', pianta=pianta,
            luce={'foyer': round(math.pi / SC['foyer'] * ESP, 4), 'sala': round(math.pi / SC['sala'] * ESP * float(os.environ.get('ESPS', '1')), 4)},
            esposizione=float(os.environ.get('TONO', '1.0')), trame=trame, locandine=loc, video={'corridoio': 'corridoio.mp4x', 'film': 'film.mp4x'},
            panorami=pano, rotPano=float(os.environ.get('ROTPANO', '1.5707963')), piazza=os.environ.get('PIAZZA', 'https://tuttof1.github.io/piazza/piazza-v8/'),
            crediti=json.load(open(C + 'crediti.json')))
src = open('/home/claude/musei/caschi-v2/index.html', encoding='utf8').read()
testa = src[:src.index('</style>')].replace('<title>Museo dei caschi · Tutto F1</title>', '<title>Cinema · Tutto F1</title>').replace('content="#f8f6ee"', 'content="#2a0c12"')
assert 'Cinema · Tutto F1' in testa
IM = '{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.min.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}'
html = (testa + open(C + 'pagina/stile.css').read() + '</style>\n<script type="importmap">\n' + IM + '\n</script>\n</head>\n<body>\n' + open(C + 'pagina/corpo.html').read()
        + '<script type="module">\n' + open(C + 'pagina/motore.js').read().replace('/*@DATI@*/', json.dumps(DATI, ensure_ascii=False, separators=(',', ':'))) + '\n</script>\n</body>\n</html>\n')
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf8').write(html)
print('scritto', OUT, 'cifrato' if CH else 'IN CHIARO (solo prova locale)', DATI['luce'])
