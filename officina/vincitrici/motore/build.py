# Monta un museo: mappe di luce (scala comune), sale, vetture, foto, pagina unica index.html
# uso: python3 build.py renault /home/claude/lavoro/v2/renault /home/claude/musei/renault-v2 [luce_k]   (v2: qualità come il Williams v4)
import sys, os, json, shutil, subprocess, re
import numpy as np
from PIL import Image, ImageOps
nome, cotte, out = sys.argv[1], sys.argv[2], sys.argv[3]
k_luce = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
QUI = os.path.dirname(os.path.abspath(__file__))
os.makedirs(out, exist_ok=True)
DATI = json.load(open(os.path.join(cotte, 'dati.json')))

# 1. mappe di luce: una scala per tutto il museo (il 92° percentile del pavimento del piano terra = 0,30 lineare)
pav = np.load(os.path.join(cotte, 'pulito_L0_pavimento.npy'))
scala = 0.30 / max(1e-6, float(np.percentile(pav, 92)))
for f in sorted(os.listdir(cotte)):
    if not f.startswith('pulito_'): continue
    L, base = f[7:-4].split('_', 1)
    px = np.clip(np.load(os.path.join(cotte, f)) * scala, 0, 1)
    srgb = np.where(px <= 0.0031308, px * 12.92, 1.055 * np.power(px, 1 / 2.4) - 0.055)
    im = Image.fromarray((srgb * 255 + 0.5).astype(np.uint8)[::-1])
    im.save(os.path.join(out, '%s_lm_%s.webp' % (L, base)), quality=86, method=6)
# 1b. v2: arredo (glb con i suoi materiali, compresso) e materiali veri Poly Haven
arredo = []
for f in sorted(os.listdir(cotte)):
    if f.startswith('arredo_L') and f.endswith('.glb'):
        subprocess.run(['node', os.path.join(QUI, 'riduci_piante.mjs'), os.path.join(cotte, f), '/tmp/arr_0.glb', '0.2'], check=True, capture_output=True)   # piante più leggere (memoria dei telefoni)
        for a, b, extra in (('/tmp/arr_0.glb', '/tmp/arr_a.glb', ['resize', '--width', '512', '--height', '512']), ('/tmp/arr_a.glb', '/tmp/arr_b.glb', ['webp', '--quality', '85']), ('/tmp/arr_b.glb', os.path.join(out, f), ['meshopt'])):
            subprocess.run(['gltf-transform', extra[0], a, b] + extra[1:], check=True, capture_output=True)
        arredo.append(int(f[8:-4]))
for f in os.listdir('/home/claude/musei/officina/ph/pronte'):
    shutil.copy(os.path.join('/home/claude/musei/officina/ph/pronte', f), os.path.join(out, f))
DATI['qualita'] = True; DATI['arredo'] = arredo
PANO = os.path.join(QUI, 'panorami_%s.json' % nome)
if os.path.exists(PANO):
    DATI['panorami'] = [p for p in json.load(open(PANO)) if os.path.exists(os.path.join(cotte, 'pano', p['file']))]
    for p in DATI['panorami']: shutil.copy(os.path.join(cotte, 'pano', p['file']), os.path.join(out, p['file']))
# 2. sale (glb di Blender, compressi con meshopt; le due UV restano)
for f in sorted(os.listdir(cotte)):
    if f.startswith('sala_L') and f.endswith('.glb'):
        subprocess.run(['gltf-transform', 'meshopt', os.path.join(cotte, f), os.path.join(out, f)], check=True, capture_output=True)
# 3. vetture usate
museo_js = open(os.path.join(QUI, 'museo_%s.js' % nome)).read()
glbs = sorted(set(re.findall(r"glb: '([a-z0-9]+)'", museo_js)))
mb = {}
for g in glbs:
    src = '/home/claude/lavoro/auto/auto_%s.glb' % g
    shutil.copy(src, os.path.join(out, 'auto_%s.glb' % g)); mb[g] = round(os.path.getsize(src) / 1048576, 2)
# 4. foto in bianco e nero (come sulle pareti McLaren), al massimo 1600 px
FOTO = json.load(open(os.path.join(QUI, 'foto_%s.json' % nome)))
for dst, src in FOTO.items():
    im = Image.open(src).convert('L'); im = ImageOps.autocontrast(im, cutoff=0.5)
    im.thumbnail((1600, 1600)); im.convert('RGB').save(os.path.join(out, dst), quality=84)
# 5. pagina
DATI['luce'] = {'k': k_luce / scala * scala, 'scala': scala}
DATI['luce']['k'] = k_luce
DATI['mb'] = mb
DATI['schermo'] = json.load(open(os.path.join(QUI, 'pagina_%s.json' % nome))).get('schermo', [])
stile = open(os.path.join(QUI, 'stile.html')).read()
conf = json.load(open(os.path.join(QUI, 'pagina_%s.json' % nome)))
codice = open(os.path.join(QUI, 'motore_a.js')).read().replace('%%DATI%%', json.dumps(DATI, separators=(',', ':'))) + museo_js + open(os.path.join(QUI, 'motore_b.js')).read() + open(os.path.join(QUI, 'qualita_piani.js')).read()
h = stile.replace('%%FONTS%%', open(os.path.join(QUI, 'fonts.css')).read()).replace('%%TITOLO%%', conf['titolo']).replace('%%ACCENTO%%', conf['accento']) \
    .replace('%%TITOLO_CARICA%%', conf['titolo_carica']).replace('%%RIGHE%%', ''.join('<i style="background:%s%s"></i>' % (c, ';box-shadow:inset 0 0 0 1px #d9d4c8' if c.lower() in ('#ffffff', '#fff') else '') for c in conf['righe'])) \
    .replace('%%CODICE%%', codice)
open(os.path.join(out, 'index.html'), 'w').write(h)
tot = sum(os.path.getsize(os.path.join(out, f)) for f in os.listdir(out))
print('scala luce', round(scala, 4), 'vetture', len(glbs), 'peso totale %.1f MB' % (tot / 1048576))
