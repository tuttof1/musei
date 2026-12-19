# v2 (qualità Williams v4): come build_sale.py, più arredo cotto, trame Poly Haven, panorami, schermo e ostacoli.
# Monta un museo a sale: mappe di luce (scala comune), sale, vetture, foto, pagina unica; poi cifra i file 3D.
# uso: CHIAVE_MUSEI=<hash dell'archivio> python3 build_hd.py lotus /home/claude/lavoro/cotte_lotus /home/claude/musei/lotus-v1 [luce_k]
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
    if f.startswith('arredo_L') and f.endswith('.glb'):
        a, b, c = os.path.join(tmp, 'a_' + f), os.path.join(tmp, 'b_' + f), os.path.join(tmp, 'c_' + f)
        subprocess.run([GT, 'resize', os.path.join(cotte, f), a, '--width', '1024', '--height', '1024'], check=True, capture_output=True)
        subprocess.run([GT, 'webp', a, b, '--quality', '86'], check=True, capture_output=True)
        subprocess.run([GT, 'meshopt', b, c], check=True, capture_output=True)
        cifra(c, os.path.join(out, f[:-4] + '.cif'))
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
    tmpf = os.path.join(out, '_foto.tmp')
    if dst.startswith('logo_'):      # loghi a colori, png con la trasparenza
        im = Image.open(src).convert('RGBA'); im.thumbnail((1024, 1024)); im.save(tmpf, 'PNG')
    else:                            # foto in bianco e nero, appena calde, al massimo 1600 px
        im = Image.open(src).convert('L'); im = ImageOps.autocontrast(im, cutoff=0.5)
        im.thumbnail((1600, 1600)); im = ImageOps.colorize(im, '#141210', '#f4efe4'); im.save(tmpf, 'WEBP', quality=84)
    if dst.endswith('.cif'): cifra(tmpf, os.path.join(out, dst))
    else: shutil.copy(tmpf, os.path.join(out, dst))
    os.remove(tmpf)
# 5. pagina
DATI['luce'] = {'k': k_luce, 'scala': scala}
DATI['mb'] = mb
stile = open(os.path.join(QUI, 'stile_hd.html')).read()
conf = json.load(open(os.path.join(QUI, 'pagina_%s.json' % nome)))
Q = conf.get('qualita', {})
DATI['qualita'] = Q.get('opzioni', {'guadagno_arredo': 1.0})
DATI['arredo'] = sorted(int(f[8:-4]) for f in os.listdir(cotte) if f.startswith('arredo_L') and f.endswith('.glb'))
DATI['ostacoli'] = json.load(open(os.path.join(cotte, 'ostacoli.json'))) if os.path.exists(os.path.join(cotte, 'ostacoli.json')) else {}
# trame Poly Haven (CC0): copiate e ridotte a 1024 o 2048 px
DATI['pbr'] = {}
for chiave, d in Q.get('pbr', {}).items():
    voce = {k: v for k, v in d.items() if k not in ('diff', 'nor', 'rough', 'px')}
    for k in ('diff', 'nor', 'rough'):
        if d.get(k):
            im = Image.open(d[k]).convert('RGB'); px = d.get('px', 1024)
            if im.size[0] > px: im = im.resize((px, px), Image.LANCZOS)
            nf = 'pbr_%s_%s.webp' % (chiave, k); im.save(os.path.join(out, nf), quality=88 if k == 'diff' else 92, method=6); voce[k] = nf
    DATI['pbr'][chiave] = voce
# panorami (vista HD) e foto dello schermo grande
fp = os.path.join(QUI, 'panorami_%s.json' % nome)
if os.path.exists(fp):
    pano = [p for p in json.load(open(fp)) if os.path.exists(os.path.join(cotte, 'pano', p['file']))]
    for p in pano: shutil.copy(os.path.join(cotte, 'pano', p['file']), os.path.join(out, p['file']))
    if pano: DATI['panorami'] = pano
DATI['schermo'] = [f for f in Q.get('schermo', []) if os.path.exists(os.path.join(out, f))]
codice = open(os.path.join(QUI, 'motore_a_hd.js')).read().replace('%%DATI%%', json.dumps(DATI, separators=(',', ':'))) + museo_js + open(os.path.join(QUI, 'qualita_sale.js')).read() + open(os.path.join(QUI, 'motore_b_hd.js')).read()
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
