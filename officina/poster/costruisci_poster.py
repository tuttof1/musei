# Monta il Negozio dei poster: luce cotta -> webp, file cifrati (TF1C + AES-GCM, chiave dell'archivio da CHIAVE_MUSEI), dati e pagina.
# Uso: CHIAVE_MUSEI=<hash> python3 costruisci_poster.py cartella_cotta cartella_poster cartella_uscita
# La password non si scrive mai: CHIAVE_MUSEI è la password «macinata» (64 cifre esadecimali), passata solo come variabile d'ambiente.
import os, sys, json, io, csv, re, math, glob, shutil, subprocess, ctypes, random
import numpy as np, cv2
from PIL import Image
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
COT, POS, OUT = sys.argv[1:4]
QUI = os.path.dirname(os.path.abspath(__file__))
PH = os.environ.get('PH', '/home/claude/lp/ph')
H = os.environ['CHIAVE_MUSEI']; assert len(H) == 64, 'manca la chiave (CHIAVE_MUSEI)'
K = AESGCM(bytes.fromhex(H))
os.makedirs(OUT, exist_ok=True); os.makedirs(OUT + '/poster', exist_ok=True)
def cifra(dati, dst):
    iv = os.urandom(12); open(dst, 'wb').write(b'TF1C' + iv + K.encrypt(iv, dati, None))
def webp(img_rgb, q=86):
    ok, b = cv2.imencode('.webp', img_rgb, [cv2.IMWRITE_WEBP_QUALITY, q]); return b.tobytes()

# ------------------------------------------------------------------ 1. mappe di luce: OpenImageDenoise, scala comune per momento, webp sRGB
LIB = '/usr/local/lib/python3.11/dist-packages/bpy/lib/'
for n in ('libtbb.so.2', 'libOpenImageDenoise_core.so.2.3.0'):
    try: ctypes.CDLL(LIB + n, mode=ctypes.RTLD_GLOBAL)
    except OSError: pass
O = ctypes.CDLL(LIB + 'libOpenImageDenoise.so.2')
O.oidnNewDevice.restype = ctypes.c_void_p; O.oidnNewFilter.restype = ctypes.c_void_p; O.oidnNewFilter.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
O.oidnCommitDevice.argtypes = [ctypes.c_void_p]
O.oidnSetSharedFilterImage.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_size_t, ctypes.c_size_t, ctypes.c_size_t, ctypes.c_size_t, ctypes.c_size_t]
O.oidnSetFilterBool.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_bool]; O.oidnSetFilterInt.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int]; O.oidnCommitFilter.argtypes = [ctypes.c_void_p]; O.oidnExecuteFilter.argtypes = [ctypes.c_void_p]
def pulisci(a):
    a = np.ascontiguousarray(a[:, :, :3], dtype=np.float32); out = np.empty_like(a); Hh, W = a.shape[:2]
    d = O.oidnNewDevice(1); O.oidnCommitDevice(d); f = O.oidnNewFilter(d, b'RT')
    O.oidnSetSharedFilterImage(f, b'color', a.ctypes.data, 3, W, Hh, 0, 0, 0); O.oidnSetSharedFilterImage(f, b'output', out.ctypes.data, 3, W, Hh, 0, 0, 0)
    O.oidnSetFilterBool(f, b'hdr', True); O.oidnSetFilterInt(f, b'maxMemoryMB', 500); O.oidnSetFilterInt(f, b'numThreads', 1) if False else None; O.oidnCommitFilter(f); O.oidnExecuteFilter(f); return out
GR = ['pavimento', 'pareti', 'tetto', 'arredo', 'fondi']
luce = {}
for mom in ('giorno', 'sera'):
    A = {g: np.load(f'{COT}/{mom}_lm_{g}.npy')[::-1] for g in GR}
    v = np.concatenate([A[g][A[g].sum(2) > 1e-6].ravel() for g in ('pavimento', 'pareti', 'arredo')])
    scala = 0.9 / float(np.percentile(v, 99.3))
    for g in GR:
        a = A[g]; m = (a.sum(2) > 1e-7).astype(np.uint8)
        a = np.maximum(pulisci(a), 0) * m[:, :, None]
        e = np.clip(a * scala, 0, 1) ** (1 / 2.2); d = (e * 255 + 0.5).astype(np.uint8)
        mf = m.astype(np.float32); sig = {'pareti': 1.0, 'tetto': 1.2}.get(g, 0.5)
        num = cv2.GaussianBlur(d.astype(np.float32) * mf[:, :, None], (0, 0), sig); den = cv2.GaussianBlur(mf, (0, 0), sig)[:, :, None]
        d = np.where(m[:, :, None] > 0, np.clip(num / np.maximum(den, 1e-4), 0, 255), d).astype(np.uint8)
        mm = cv2.erode(m, np.ones((3, 3), np.uint8)); buco = (mm == 0).astype(np.uint8)
        if buco.any() and mm.any(): d = cv2.inpaint(np.ascontiguousarray(d), buco, 3, cv2.INPAINT_TELEA)
        cifra(webp(np.ascontiguousarray(d[:, :, ::-1]), 88), f'{OUT}/lm_{mom}_{g}.webpx')
        if g == 'pavimento': cv2.imwrite(f'/tmp/lm_{mom}_{g}.jpg', d[:, :, ::-1])
    luce[mom] = {'k': round(math.pi / scala * float(os.environ.get('ESP_' + mom.upper(), '5.2' if mom == 'giorno' else '1.56')), 4), 'scala': scala}
    print('luce', mom, luce[mom], flush=True)

# ------------------------------------------------------------------ 2. sala: via le immagini dal glb (le trame le carica il sito), compressione meshopt, cifratura
g = f'{COT}/sala_grezza.glb'
subprocess.run(['gltf-transform', 'copy', g, '/tmp/sala_a.glb'], check=True, capture_output=True)
def senza_immagini(src, dst):
    b = open(src, 'rb').read(); import struct
    n = struct.unpack('<I', b[12:16])[0]; js = json.loads(b[20:20 + n]); bin_ = b[20 + n + 8:]
    for m in js.get('materials', []):
        pbr = m.get('pbrMetallicRoughness', {}); pbr.pop('baseColorTexture', None); pbr.pop('metallicRoughnessTexture', None)
        for k in ('normalTexture', 'occlusionTexture', 'emissiveTexture'): m.pop(k, None)
    for k in ('textures', 'images', 'samplers'): js.pop(k, None)
    js2 = json.dumps(js, separators=(',', ':')).encode(); js2 += b' ' * ((4 - len(js2) % 4) % 4)
    out = b'glTF' + struct.pack('<II', 2, 12 + 8 + len(js2) + 8 + len(bin_)) + struct.pack('<I', len(js2)) + b'JSON' + js2 + struct.pack('<I', len(bin_)) + b'BIN\x00' + bin_
    open(dst, 'wb').write(out)
senza_immagini('/tmp/sala_a.glb', '/tmp/sala_b.glb')
subprocess.run(['gltf-transform', 'prune', '/tmp/sala_b.glb', '/tmp/sala_c.glb', '--keep-attributes', 'true', '--keep-leaves', 'true'], check=True, capture_output=True)
subprocess.run(['gltf-transform', 'meshopt', '/tmp/sala_c.glb', '/tmp/sala_d.glb', '--level', 'medium'], check=True, capture_output=True)
sala = open('/tmp/sala_d.glb', 'rb').read(); cifra(sala, f'{OUT}/sala.glbx'); MB_SALA = round(len(sala) / 1048576, 2)
print('sala', MB_SALA, 'MB', flush=True)
# modelli di Poly Haven (cassa e piante): trame ridotte a 1k e compressi
for f in glob.glob(f'{COT}/mod_*.glb'):
    t = '/tmp/' + os.path.basename(f)
    subprocess.run(['gltf-transform', 'meshopt', f, t, '--level', 'medium'], check=True, capture_output=True)
    cifra(open(t, 'rb').read(), f'{OUT}/' + os.path.basename(f) + 'x')
# trame vere (Poly Haven, CC0)
TR = {'parquet': 'old_wood_floor', 'intonaco': 'beige_wall_001', 'tavole_tetto': 'roof_planks', 'travi': 'dark_wooden_planks', 'legno': 'wood_table_worn'}
for n, a in TR.items():
    im = Image.open(f'{PH}/{a}/diff.jpg').convert('RGB').resize((1024, 1024), Image.LANCZOS)
    if n == 'parquet':
        from PIL import ImageEnhance; im = ImageEnhance.Brightness(im).enhance(1.25)
    b = io.BytesIO(); im.save(b, 'WEBP', quality=86, method=6)
    cifra(b.getvalue(), f'{OUT}/t_{n}.webpx')
# panorami della vista HD
PANO = []
for nome, x, z in (('ingresso', 0.0, 3.9), ('centro', 0.0, -0.9)):
    fl = {}
    for mom in ('giorno', 'sera'):
        p = f'{COT}/pano_{mom}_{nome}.png'
        if os.path.exists(p):
            b = io.BytesIO(); Image.open(p).convert('RGB').save(b, 'WEBP', quality=84, method=6); cifra(b.getvalue(), f'{OUT}/pano_{mom}_{nome}.webpx'); fl[mom] = f'pano_{mom}_{nome}.webpx'
    if len(fl) == 2: PANO.append({'id': nome, 'x': x, 'z': z, 'file': fl, 'giro': -math.pi / 2, 'nome': {'ingresso': 'Dall\'ingresso', 'centro': 'Al centro'}[nome]})

# ------------------------------------------------------------------ 3. poster (cifrati) e catalogo
cat = json.load(open(f'{POS}/poster.json'))
for p in cat:
    for suf in ('_g', '_p'): cifra(open(f'{POS}/{p["id"]}{suf}.webp', 'rb').read(), f'{OUT}/poster/{p["id"]}{suf}.webpx')
el = json.load(open(os.environ.get('ELENCO', '/home/claude/lp/garage_elenco.json')))
mancano = sum(1 for x in el if not x['media'])
posti = json.load(open(f'{COT}/posti.json'))
# pareti: le monoposto dei titoli costruttori, 25 scelte lungo gli anni (dove il disegno non c'è ancora: «in preparazione»)
righe = list(csv.DictReader(open(os.environ.get('TITOLI', '/home/claude/tuttof1-dati/documenti/censimento_vetture/vetture_titoli_costruttori_v1.csv'))))
def cerca(r):
    mods = [re.sub(r'[✓✗?].*', '', m).strip() for m in r['modelli'].split(',')]
    for mod in mods:
        tok = re.sub(r'\s+', '', mod).lower()
        for p in cat:
            nm = re.sub(r'\s+', '', p['nome']).lower()
            sq = r['squadra'].replace('Team ', '').split()[0].lower()
            if r['anno'] in p['anni'] and (nm.endswith(tok) or tok in nm.split('-')[-1] or nm.endswith(tok.replace('/', '')) or nm == sq) and sq in (p['squadra'] + p['nome']).lower():
                return p, mods[0]
    return None, mods[0]
scelte = [righe[round(i * (len(righe) - 1) / 24)] for i in range(25)]
ord_c = sorted(posti['cornici'], key=lambda c: ({-1: 0, 0: 1, 1: 2}[int(round(math.copysign(1, c['x']))) if abs(c['x']) > 6 else 0], -c['y'] if abs(c['x']) > 6 else -c['y'], c['z'] if c['x'] < -6 else (-c['z'] if c['x'] > 6 else c['x'])))
# ordine di visita: parete sinistra (dal fondo verso l'ingresso? no: dall'ingresso verso il fondo), fondo, parete destra
sx = sorted([c for c in posti['cornici'] if c['x'] < -6], key=lambda c: (-c['z'], -c['y']))
fd = sorted([c for c in posti['cornici'] if abs(c['x']) <= 6], key=lambda c: (-c['y'], c['x']))
dx = sorted([c for c in posti['cornici'] if c['x'] > 6], key=lambda c: (c['z'], -c['y']))
ordine = sx + fd + dx
PP = {}; usati = set()
for c, r in zip(ordine, scelte):
    p, mod = cerca(r)
    if p: PP[c['id']] = {'poster': p['id'], 'nome': p['nome'], 'anno': r['anno']}; usati.add(p['id'])
    else: PP[c['id']] = {'poster': None, 'nome': r['squadra'] + ' ' + mod, 'anno': r['anno']}
print('cornici con poster', sum(1 for v in PP.values() if v['poster']), 'di', len(PP), flush=True)
for k, v in PP.items():
    if not v['poster']: print('  in preparazione:', k, v['nome'], v['anno'])
rnd = random.Random(2026); liberi = [p for p in cat if p['id'] not in usati]
for e in posti['espositori']:
    p = rnd.choice(liberi); liberi.remove(p); PP[e['id'] + '_0'] = {'poster': p['id'], 'nome': p['nome'], 'anno': p['anni'][0]}

json.dump(PP, open(f'{COT}/assegnazione.json', 'w'), ensure_ascii=False, indent=0)
cred = json.load(open(f'{PH}/crediti.json'))
CRED = ('<h2>Crediti</h2><p><b>I poster</b> sono le monoposto del garage dell\'archivio Tutto F1: i disegni di profilo del Volume 3 e quelli preparati per il garage, '
        'controllati vettura per vettura. Sul poster c\'è solo il disegno, con il colore della squadra, il nome e l\'anno. Le vetture che non hanno ancora il disegno restano «in preparazione».</p>'
        '<p><b>Modelli e trame</b> (Poly Haven, licenza CC0):</p><p>' + '<br>'.join(f'{v["nome"]} — {", ".join(v["autori"])} · <a href="{v["url"]}" target="_blank" rel="noopener">polyhaven.com</a>' for v in cred.values()) +
        '</p><p><b>Bottega</b>: pareti, travi, banco, espositori, scaffali, scala e lampade costruiti in Blender per Tutto F1, seguendo la tavola di progetto; luce calcolata in Blender (Cycles) e ripulita con OpenImageDenoise.</p>'
        '<p><b>Motore 3D</b>: three.js (MIT), postprocessing (Zlib), N8AO (CC0).</p>')
CONT = {'poster': cat, 'posti': PP, 'mancano': mancano, 'crediti': CRED,
        'nota_sfoglia': f'Questi sono i poster pronti. Le altre {mancano} monoposto del garage arrivano man mano che il garage riceve il disegno.'}
cifra(json.dumps(CONT, ensure_ascii=False).encode(), f'{OUT}/dati.jsonx')
shutil.copy(os.environ.get('CHIAVE_BIN', '/home/claude/musei/caschi-v2/chiave.bin'), f'{OUT}/chiave.bin')

# ------------------------------------------------------------------ 4. dati della pagina e montaggio
def srgb(c):
    return int(''.join('%02x' % int(round(255 * (1.055 * max(0, min(1, v)) ** (1 / 2.4) - 0.055 if v > 0.0031308 else 255 * 12.92 * v))) for v in c), 16)
COL = {'zoccolo': (0.05, 0.12, 0.085), 'cornice': (0.22, 0.13, 0.07), 'filetto': (0.83, 0.69, 0.22), 'ottone': (0.83, 0.69, 0.22), 'cartone': (0.66, 0.52, 0.36), 'carta': (0.92, 0.9, 0.84),
       'carta_rossa': (0.78, 0.16, 0.16), 'carta_blu': (0.15, 0.32, 0.62), 'carta_gialla': (0.83, 0.68, 0.22), 'verde': (0.11, 0.24, 0.18), 'fondo_poster': (0.8, 0.78, 0.72), 'nero': (0.03, 0.03, 0.03),
       'intonaco': (1.0, 0.95, 0.84), 'legno_chiaro': (1.0, 1.0, 1.0), 'parquet': (1, 1, 1), 'tavole_tetto': (1, 1, 1), 'travi': (1, 1, 1), 'legno': (1, 1, 1)}
TRAME = {'parquet': {'trama': 'parquet', 'rep': 0.5}, 'intonaco': {'trama': 'intonaco', 'rep': 0.4}, 'tavole_tetto': {'trama': 'tavole_tetto', 'rep': 0.5}, 'travi': {'trama': 'travi', 'rep': 0.6},
         'legno': {'trama': 'legno', 'rep': 0.8}, 'legno_chiaro': {'trama': 'legno', 'rep': 0.8}}
BX, BZ = -0.4, -3.55
OST = [{'x0': BX - 1.55, 'x1': BX + 1.55, 'z0': BZ - 0.5, 'z1': BZ + 0.5},                       # banco
       {'x0': 2.9, 'x1': 3.75, 'z0': -5.5, 'z1': -3.9},                                          # scala
       {'x0': 1.42, 'x1': 2.28, 'z0': -3.92, 'z1': -3.48},                                       # porta-tubi vicino al banco
       {'x0': 6.2, 'x1': 7.0, 'z0': -3.22, 'z1': -2.38}, {'x0': -7.0, 'x1': -6.2, 'z0': -3.22, 'z1': -2.38},
       {'x': -6.3, 'z': 4.75, 'r': 0.45}, {'x': 6.3, 'z': 4.75, 'r': 0.42}]
for e in posti['espositori']:
    c, s = math.cos(e['rot']), math.sin(e['rot'])
    for d in (-0.32, 0.32): OST.append({'x': e['x'] + d * c, 'z': e['z'] - d * s, 'r': 0.42})
DATI = {'versione': 'poster-v1', 'sale': 'cbd1226a5660d77224790cfa7681e40a', 'luce': luce, 'colori': {k: srgb(v) for k, v in COL.items()}, 'trame': TRAME,
        'posti': posti, 'lim': {'x': 6.55, 'z0': -4.75, 'z1': 5.15}, 'ostacoli': OST, 'panorami': PANO, 'mb_sala': MB_SALA}
testa = open(os.environ.get('TESTA', '/home/claude/musei/caschi-v2/index.html'), encoding='utf8').read().split('\n')[:125]
testa = '\n'.join(testa).replace('<title>Museo dei caschi · Tutto F1</title>', '<title>Il negozio dei poster · Tutto F1</title>').replace('<meta name="theme-color" content="#f8f6ee">', '<meta name="theme-color" content="#f5ecd9">')
corpo = open(os.path.join(QUI, 'corpo_poster.html'), encoding='utf8').read().replace('/*@DATI@*/', json.dumps(DATI, ensure_ascii=False, separators=(',', ':')))
imp = '<script type="importmap">\n{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.min.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/","three/examples/jsm/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/","postprocessing":"https://cdn.jsdelivr.net/npm/postprocessing@6.39.6/build/index.js","n8ao":"https://cdn.jsdelivr.net/npm/n8ao@2.1.1/dist/N8AO.js"}}\n</script>\n'
corpo = corpo.replace('</style>\n</head>', '</style>\n' + imp + '</head>', 1)
open(f'{OUT}/index.html', 'w', encoding='utf8').write(testa + '\n' + corpo)
# controllo: nessun file in chiaro tranne la pagina, la chiave di prova e niente password
for f in glob.glob(f'{OUT}/**/*', recursive=True):
    if os.path.isdir(f) or f.endswith(('index.html', 'chiave.bin')): continue
    assert open(f, 'rb').read(4) == b'TF1C', 'file non cifrato: ' + f
pw = os.environ.get('STATICRYPT_PASSWORD')
if pw:
    for f in glob.glob(f'{OUT}/**/*', recursive=True):
        if os.path.isfile(f): assert pw.encode() not in open(f, 'rb').read(), 'password nel file ' + f
print('PRONTO', OUT, sum(os.path.getsize(f) for f in glob.glob(f'{OUT}/**/*', recursive=True) if os.path.isfile(f)) // 1048576, 'MB', flush=True)
