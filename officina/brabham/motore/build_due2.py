# v2 (salto di qualità): come build_due.py, più arredo cotto (cifrato), trame vere Poly Haven, ostacoli, schermo, panorami della vista HD.
# Monta un museo a due sale (Brabham v2, Tyrrell v2): mappe di luce, sale e vetture CIFRATE, foto, pagina unica index.html
# uso: TF1_PW=<password dell'archivio> python3 build_due2.py brabham /home/claude/lavoro_due/brabham /home/claude/musei/brabham-v1 [luce_k]
# La password NON è scritta in nessun file: si passa solo come variabile d'ambiente al momento del montaggio.
import sys, os, json, subprocess, re, hashlib
import numpy as np
from PIL import Image, ImageOps
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
nome, cotte, out = sys.argv[1], sys.argv[2], sys.argv[3]
k_luce = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
QUI = os.path.dirname(os.path.abspath(__file__))
os.makedirs(out, exist_ok=True)
DATI = json.load(open(os.path.join(cotte, 'dati.json')))

# chiave: la password macinata come fa StatiCrypt 3.5 (stesso sale dell'archivio)
SALE = 'cbd1226a5660d77224790cfa7681e40a'
pw = os.environ['TF1_PW']
h = hashlib.pbkdf2_hmac('sha1', pw.encode(), SALE.encode(), 1000, 32).hex()
h = hashlib.pbkdf2_hmac('sha256', h.encode(), SALE.encode(), 14000, 32).hex()
h = hashlib.pbkdf2_hmac('sha256', h.encode(), SALE.encode(), 585000, 32).hex()
assert h.startswith('e5a79260'), 'la password non corrisponde a quella del QR'
aes = AESGCM(bytes.fromhex(h))
def cifra(src, dst):
    iv = os.urandom(12)
    open(dst, 'wb').write(b'TF1C' + iv + aes.encrypt(iv, open(src, 'rb').read(), None))
open('/tmp/_chiave.txt', 'w').write('Tutto F1 · musei')
cifra('/tmp/_chiave.txt', os.path.join(out, 'chiave.bin')); os.remove('/tmp/_chiave.txt')

# 1. mappe di luce: una scala per tutto il museo (il 92° percentile del pavimento della sala 1 = 0,30 lineare)
pav = np.load(os.path.join(cotte, 'pulito_L0_pavimento.npy'))
scala = 0.30 / max(1e-6, float(np.percentile(pav, 92)))
for f in sorted(os.listdir(cotte)):
    if not f.startswith('pulito_'): continue
    L, base = f[7:-4].split('_', 1)
    px = np.clip(np.load(os.path.join(cotte, f)) * scala, 0, 1)
    srgb = np.where(px <= 0.0031308, px * 12.92, 1.055 * np.power(px, 1 / 2.4) - 0.055)
    Image.fromarray((srgb * 255 + 0.5).astype(np.uint8)[::-1]).save(os.path.join(out, '%s_lm_%s.webp' % (L, base)), quality=86, method=6)
# 2. sale e arredo: glb compressi con meshopt (l'arredo anche con le trame in webp ridotte), poi cifrati
for f in sorted(os.listdir(cotte)):
    if f.endswith('_arredo.glb'):
        tmp = '/tmp/_' + f
        subprocess.run(['gltf-transform', 'resize', os.path.join(cotte, f), tmp, '--width', '1024', '--height', '1024'], check=True, capture_output=True)
        subprocess.run(['gltf-transform', 'meshopt', tmp, tmp], check=True, capture_output=True)
        cifra(tmp, os.path.join(out, f + 'x')); os.remove(tmp)
    if f.startswith('sala_L') and f.endswith('.glb'):
        tmp = '/tmp/_' + f
        subprocess.run(['gltf-transform', 'meshopt', os.path.join(cotte, f), tmp], check=True, capture_output=True)
        cifra(tmp, os.path.join(out, f + 'x')); os.remove(tmp)
# 3. vetture usate (già compresse in /home/claude/lavoro_due/auto), cifrate
museo_js = open(os.path.join(QUI, 'dati_%s.js' % nome)).read()
glbs = sorted(set(re.findall(r"glb: '([a-z0-9]+)'", museo_js)))
mb = {}
for g in glbs:
    src = '/home/claude/lavoro_due/auto/auto_%s.glb' % g
    cifra(src, os.path.join(out, 'auto_%s.glbx' % g)); mb[g] = round(os.path.getsize(src) / 1048576, 2)
# 4. foto in bianco e nero, al massimo 1600 px
FOTO = json.load(open(os.path.join(QUI, 'foto_%s.json' % nome)))
for dst, src in FOTO.items():
    im = Image.open(src).convert('L'); im = ImageOps.autocontrast(im, cutoff=0.5)
    im.thumbnail((1600, 1600)); im.convert('RGB').save(os.path.join(out, dst), quality=84)
# 4b. trame vere (Poly Haven, CC0)
TEX = '/home/claude/lavoro_due/ph/tex/'
TRAME = {'brabham': {'pbr_mattoni_bianchi.webp': 'whitewashed_brick_diff.jpg', 'pbr_mattoni_rossi.webp': 'brick_wall_02_diff.jpg'},
         'tyrrell': {'pbr_assi_muro.webp': 'roof_planks_diff.jpg', 'pbr_assi_scure.webp': 'weathered_planks_diff.jpg'}}
for dst, src in TRAME.get(nome, {}).items():
    im = Image.open(TEX + src).convert('RGB'); im.thumbnail((1024, 1024))
    if 'bianchi' in dst:   # mattoni imbiancati: grigi e spenti nella foto; qui diventano bianchi di calce, con la grana e le fughe
        L = np.asarray(im.convert('L'), np.float32); L = 222 + (L - L.mean()) * 0.75
        a = np.clip(np.stack([L, L * 0.99, L * 0.965], -1), 0, 255).astype(np.uint8); im = Image.fromarray(a)
    im.save(os.path.join(out, dst), quality=86)
PAV = {'brabham': None, 'tyrrell': 'wood_floor_worn'}[nome]
if PAV is None:
    for f in ('pbr_pav_diff.webp', 'pbr_pav_nor.webp', 'pbr_pav_rough.webp'):
        open(os.path.join(out, f), 'wb').write(open('/home/claude/lavoro/ph/pronte/' + f, 'rb').read())
else:
    for k in ('diff', 'nor', 'rough'):
        im = Image.open(TEX + PAV + '_' + k + '.jpg').convert('RGB'); im.thumbnail((2048, 2048)); im.save(os.path.join(out, 'pbr_pav_' + k + '.webp'), quality=88)
# 4c. panorami della vista HD (se già calcolati)
pano = os.path.join(cotte, 'panorami.json')
if os.path.exists(pano):
    DATI['panorami'] = json.load(open(pano))
    for p in DATI['panorami']:
        im = Image.open(os.path.join(cotte, 'pano', p['file'].replace('.webp', '.png'))).convert('RGB')
        g = float(os.environ.get('PANO_GUADAGNO', '1'))   # il legno scuro esce più buio che nel sito: si schiarisce (in luce lineare, spalla morbida)
        if g != 1:
            a = np.asarray(im, np.float32) / 255; a = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4) * g
            a = a / (1 + np.maximum(a - 0.8, 0) * 0.6)
            a = np.clip(np.where(a <= 0.0031308, a * 12.92, 1.055 * np.power(np.clip(a, 0, None), 1 / 2.4) - 0.055), 0, 1)
            im = Image.fromarray((a * 255 + 0.5).astype(np.uint8))
        im.save(os.path.join(out, p['file']), quality=88, method=6)
# 5. pagina
DATI['qualita'] = True
DATI['arredo'] = [os.path.exists(os.path.join(cotte, 'L%d_arredo.glb' % k)) for k in range(len(DATI['sale']))]
DATI['ostacoli'] = json.load(open(os.path.join(cotte, 'ostacoli.json')))
DATI['schermo'] = sorted(FOTO.keys())
DATI['luce'] = {'k': k_luce, 'scala': scala}
DATI['mb'] = mb
stile = open(os.path.join(QUI, 'stile2.html')).read()
conf = json.load(open(os.path.join(QUI, 'pagina_%s.json' % nome)))
codice = open(os.path.join(QUI, 'motore_a.js')).read().replace('%%DATI%%', json.dumps(DATI, separators=(',', ':'))) \
    + open(os.path.join(QUI, 'comune_due_sale.js')).read() \
    + open(os.path.join(QUI, 'museo_%s2.js' % nome)).read().replace('//%%DATI%%', museo_js) + open(os.path.join(QUI, 'qualita_due.js')).read() + open(os.path.join(QUI, 'motore_b2.js')).read()
pag = stile.replace('%%FONTS%%', open('/home/claude/lavoro_due/fonts.css').read()).replace('%%TITOLO%%', conf['titolo']).replace('%%ACCENTO%%', conf['accento']) \
    .replace('%%TITOLO_CARICA%%', conf['titolo_carica']).replace('%%RIGHE%%', ''.join('<i style="background:%s%s"></i>' % (c, ';box-shadow:inset 0 0 0 1px #d9d4c8' if c.lower() in ('#ffffff', '#fff') else '') for c in conf['righe'])) \
    .replace('%%CODICE%%', codice)
assert pw not in pag and h not in pag
open(os.path.join(out, 'index.html'), 'w').write(pag)
tot = sum(os.path.getsize(os.path.join(out, f)) for f in os.listdir(out))
print('scala luce', round(scala, 4), 'vetture', len(glbs), 'peso totale %.1f MB' % (tot / 1048576))
