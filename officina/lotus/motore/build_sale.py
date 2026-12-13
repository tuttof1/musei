# Monta un museo a sale: mappe di luce (scala comune), sale, vetture, foto, pagina unica; poi cifra i file 3D.
# uso: CHIAVE_MUSEI=<hash dell'archivio> python3 build_sale.py lotus /home/claude/lavoro/cotte_lotus /home/claude/musei/lotus-v1 [luce_k]
# La chiave arriva solo dalla variabile d'ambiente: non viene mai scritta in un file.
import sys, os, json, shutil, subprocess, re, hashlib
import numpy as np
from PIL import Image, ImageOps
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
nome, cotte, out = sys.argv[1], sys.argv[2], sys.argv[3]
k_luce = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
QUI = os.path.dirname(os.path.abspath(__file__))
H = os.environ.get('CHIAVE_MUSEI')
assert H and len(H) == 64, 'manca la chiave (variabile CHIAVE_MUSEI)'
CH = AESGCM(hashlib.sha256(('tuttof1-musei:' + H).encode()).digest())
def cifra(src, dst):
    iv = os.urandom(12)
    open(dst, 'wb').write(iv + CH.encrypt(iv, open(src, 'rb').read(), None))
os.makedirs(out, exist_ok=True)
DATI = json.load(open(os.path.join(cotte, 'dati.json')))
GT = '/home/claude/lavoro/node_modules/.bin/gltf-transform'

# 1. mappe di luce: una scala per tutto il museo (92° percentile del pavimento della prima sala = 0,30)
pav = np.load(os.path.join(cotte, 'pulito_L0_pavimento.npy'))
scala = 0.30 / max(1e-6, float(np.percentile(pav, 92)))
for f in sorted(os.listdir(cotte)):
    if not f.startswith('pulito_'): continue
    L, base = f[7:-4].split('_', 1)
    px = np.clip(np.load(os.path.join(cotte, f)) * scala, 0, 1)
    srgb = np.where(px <= 0.0031308, px * 12.92, 1.055 * np.power(px, 1 / 2.4) - 0.055)
    Image.fromarray((srgb * 255 + 0.5).astype(np.uint8)[::-1]).save(os.path.join(out, '%s_lm_%s.webp' % (L, base)), quality=86, method=6)
# 2. sale (glb di Blender compressi con meshopt) -> cifrate
tmp = os.path.join(out, '_tmp'); os.makedirs(tmp, exist_ok=True)
for f in sorted(os.listdir(cotte)):
    if f.startswith('sala_L') and f.endswith('.glb'):
        subprocess.run([GT, 'meshopt', os.path.join(cotte, f), os.path.join(tmp, f)], check=True, capture_output=True)
        cifra(os.path.join(tmp, f), os.path.join(out, f[:-4] + '.cif'))
# 3. vetture usate -> cifrate
museo_js = open(os.path.join(QUI, 'museo_%s.js' % nome)).read()
glbs = sorted(set(re.findall(r"glb: '([a-z0-9]+)'", museo_js)))
mb = {}
for g in glbs:
    src = '/home/claude/lavoro/auto/auto_%s.glb' % g
    cifra(src, os.path.join(out, 'auto_%s.cif' % g)); mb[g] = round(os.path.getsize(src) / 1048576, 2)
shutil.rmtree(tmp)
open(os.path.join(out, 'verifica.cif'), 'wb').write(b'')
cifra_txt = os.path.join(out, '_v.txt'); open(cifra_txt, 'w').write('tuttof1-musei'); cifra(cifra_txt, os.path.join(out, 'verifica.cif')); os.remove(cifra_txt)
# 4. foto in bianco e nero, al massimo 1600 px
FOTO = json.load(open(os.path.join(QUI, 'foto_%s.json' % nome)))
for dst, src in FOTO.items():
    im = Image.open(src).convert('L'); im = ImageOps.autocontrast(im, cutoff=0.5)
    im.thumbnail((1600, 1600)); im.convert('RGB').save(os.path.join(out, dst), quality=84)
# 5. pagina
DATI['luce'] = {'k': k_luce, 'scala': scala}
DATI['mb'] = mb
stile = open(os.path.join(QUI, 'stile.html')).read()
conf = json.load(open(os.path.join(QUI, 'pagina_%s.json' % nome)))
codice = open(os.path.join(QUI, 'motore_a_sale.js')).read().replace('%%DATI%%', json.dumps(DATI, separators=(',', ':'))) + museo_js + open(os.path.join(QUI, 'motore_b_sale.js')).read()
h = stile.replace('%%FONTS%%', open('/home/claude/lavoro/fonts.css').read()).replace('%%TITOLO%%', conf['titolo']).replace('%%ACCENTO%%', conf['accento']) \
    .replace('%%TITOLO_CARICA%%', conf['titolo_carica']).replace('%%RIGHE%%', ''.join('<i style="background:%s%s"></i>' % (c, ';box-shadow:inset 0 0 0 1px #d9d4c8' if c.lower() in ('#ffffff', '#fff') else '') for c in conf['righe'])) \
    .replace('%%CODICE%%', codice)
assert H not in h
open(os.path.join(out, 'index.html'), 'w').write(h)
# controllo: nessun file contiene la chiave in chiaro
for f in os.listdir(out):
    p = os.path.join(out, f)
    if f.endswith(('.html', '.json', '.txt')): assert H not in open(p, errors='ignore').read(), f
tot = sum(os.path.getsize(os.path.join(out, f)) for f in os.listdir(out))
print('scala luce', round(scala, 4), 'vetture', len(glbs), 'peso totale %.1f MB' % (tot / 1048576))
