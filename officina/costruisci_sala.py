# Monta l'Info point: luce cotta -> webp, file cifrati (TF1C + AES-GCM, chiave dell'archivio da CHIAVE_MUSEI), dati e pagina.
# Uso: CHIAVE_MUSEI=<hash> python3 costruisci_infopoint.py cartella_cotta cartella_uscita
# La password non si scrive mai: CHIAVE_MUSEI è la password «macinata» (64 cifre esadecimali), passata solo come variabile d'ambiente.
import os, sys, json, io, csv, re, math, glob, shutil, subprocess, ctypes, random
import numpy as np, cv2
from PIL import Image
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
COT, OUT, CONFF = sys.argv[1:4]
QUI = os.path.dirname(os.path.abspath(__file__))
PH = os.environ.get('PH', os.path.join(QUI, 'ph', 'tex'))
CONF = {}; exec(open(CONFF).read(), CONF); CONF = CONF['CONF']
H = os.environ['CHIAVE_MUSEI']; assert len(H) == 64, 'manca la chiave (CHIAVE_MUSEI)'
K = AESGCM(bytes.fromhex(H))
os.makedirs(OUT, exist_ok=True)
def cifra(dati, dst):
    iv = os.urandom(12); open(dst, 'wb').write(b'TF1C' + iv + K.encrypt(iv, dati, None))
def webp(img_rgb, q=86):
    ok, b = cv2.imencode('.webp', img_rgb, [cv2.IMWRITE_WEBP_QUALITY, q]); return b.tobytes()

# ------------------------------------------------------------------ 1. mappe di luce: OpenImageDenoise, scala comune per momento, webp sRGB
import glob as _g
LIB = os.environ.get('BPY_LIB') or (_g.glob('/usr/local/lib/python3*/*-packages/bpy/lib/libOpenImageDenoise.so.2') or [''])[0].rsplit('/', 1)[0] + '/'
for n in [os.path.basename(x) for x in _g.glob(LIB + 'libtbb.so*') + _g.glob(LIB + 'libOpenImageDenoise_core.so*') + _g.glob(LIB + 'libOpenImageDenoise_device_cpu.so*')]:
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
GR = ['pavimento', 'pareti', 'tetto', 'arredo']
luce = {}
for mom in ('giorno', 'sera'):
    A = {g: np.load(f'{COT}/{mom}_lm_{g}.npy')[::-1] for g in GR}
    v = np.concatenate([A[g][A[g].sum(2) > 1e-6].ravel() for g in ('pavimento', 'pareti', 'arredo')])
    scala = 0.9 / float(np.percentile(v, 99.3))
    for g in GR:
        a = A[g]; m = (a.sum(2) > 1e-7).astype(np.uint8)
        a = np.maximum(pulisci(a), 0) * m[:, :, None]
        e = np.clip(a * scala, 0, 1) ** (1 / 2.2); d = (e * 255 + 0.5).astype(np.uint8)
        mf = m.astype(np.float32); sig = {'pareti': 0.8, 'tetto': 0.8}.get(g, 0.5)
        num = cv2.GaussianBlur(d.astype(np.float32) * mf[:, :, None], (0, 0), sig); den = cv2.GaussianBlur(mf, (0, 0), sig)[:, :, None]
        d = np.where(m[:, :, None] > 0, np.clip(num / np.maximum(den, 1e-4), 0, 255), d).astype(np.uint8)
        mm = cv2.erode(m, np.ones((3, 3), np.uint8)); buco = (mm == 0).astype(np.uint8)
        if buco.any() and mm.any(): d = cv2.inpaint(np.ascontiguousarray(d), buco, 3, cv2.INPAINT_TELEA)
        cifra(webp(np.ascontiguousarray(d[:, :, ::-1]), 88), f'{OUT}/lm_{mom}_{g}.webpx')
        if g == 'pavimento': cv2.imwrite(f'/tmp/lm_{mom}_{g}.jpg', d[:, :, ::-1])
    luce[mom] = {'k': round(math.pi / scala * float(os.environ.get('ESP_' + mom.upper(), str(CONF['esposizione'][mom]))), 4), 'scala': scala}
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
for n, (a, rep) in CONF['trame'].items():
    im = Image.open(f'{PH}/{a}/diff.jpg').convert('RGB').resize((1024, 1024), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'WEBP', quality=86, method=6)
    cifra(b.getvalue(), f'{OUT}/t_{n}.webpx')
# panorami della vista HD
PANO = []
for nome, x, z in CONF.get('panorami', []):
    fl = {}
    for mom in ('giorno', 'sera'):
        p = f'{COT}/pano_{mom}_{nome}.png'
        if os.path.exists(p):
            b = io.BytesIO(); Image.open(p).convert('RGB').save(b, 'WEBP', quality=84, method=6); cifra(b.getvalue(), f'{OUT}/pano_{mom}_{nome}.webpx'); fl[mom] = f'pano_{mom}_{nome}.webpx'
    if len(fl) == 2: PANO.append({'id': nome, 'x': x, 'z': z, 'file': fl, 'giro': -math.pi / 2, 'nome': nome})

# ------------------------------------------------------------------ 3. contenuti (cifrati): crediti e mappa della piazza
posti = json.load(open(f'{COT}/posti.json'))
CONT = {'crediti': CONF['crediti'], 'pannelli': CONF['pannelli']}
cifra(json.dumps(CONT, ensure_ascii=False).encode(), f'{OUT}/dati.jsonx')
shutil.copy(os.environ.get('CHIAVE_BIN', '/home/claude/musei/caschi-v2/chiave.bin'), f'{OUT}/chiave.bin')

# ------------------------------------------------------------------ 4. dati della pagina e montaggio
def srgb(c):
    return int(''.join('%02x' % int(round(255 * (1.055 * max(0, min(1, v)) ** (1 / 2.4) - 0.055 if v > 0.0031308 else 255 * 12.92 * v))) for v in c), 16)
DATI = {'versione': CONF['versione'], 'sale': 'cbd1226a5660d77224790cfa7681e40a', 'luce': luce, 'colori': {k: srgb(v) for k, v in CONF['colori'].items()},
        'trame': {k: {'trama': t, 'rep': r} for k, (t, r) in CONF['mat_trame'].items()}, 'metalli': CONF['metalli'], 'emissivi': CONF['emissivi'],
        'posti': posti, 'lim': CONF['lim'], 'ostacoli': CONF['ostacoli'](posti), 'panorami': PANO, 'mb_sala': MB_SALA, 'ingresso': CONF['ingresso'],
        'testi': CONF['testi'], 'stile': CONF['stile'], 'cubo_y': CONF.get('cubo_y', 2.0), 'piazza': CONF['piazza'], 'emi': CONF.get('emi')}
testa = open(os.environ.get('TESTA', '/home/claude/musei/caschi-v2/index.html'), encoding='utf8').read().split('\n')[:125]
testa = '\n'.join(testa).replace('<title>Museo dei caschi · Tutto F1</title>', '<title>' + CONF['testi']['titolo'] + ' · Tutto F1</title>').replace('<meta name="theme-color" content="#f8f6ee">', '<meta name="theme-color" content="#1c1e22">')
corpo = open(os.path.join(QUI, 'corpo_sala.html'), encoding='utf8').read().replace('/*@DATI@*/', json.dumps(DATI, ensure_ascii=False, separators=(',', ':')))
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
