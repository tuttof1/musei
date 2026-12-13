# Prepara la cartella della v2: sala e arredo compressi, mappe di luce in webp (pulite con OpenImageDenoise), materiali veri,
# vetture della v1, dati nuovi (extra.json) e la pagina montata con monta.py.
# Uso: python3 prepara.py brawn|mv cottura cartella_v1 cartella_v2 contenuti.js impostazioni.json [--oidn]
import json, os, sys, glob, shutil, subprocess, math
QUI = os.path.dirname(os.path.abspath(__file__)); OFF = os.path.join(QUI, '..')
MUSEO, COTT, V1, V2, CONT, IMP = sys.argv[1:7]
OIDN = '--oidn' in sys.argv
imp = json.load(open(IMP, encoding='utf8'))
os.makedirs(V2, exist_ok=True)
GT = ['npx', '--prefix', '/home/claude/lavoro', 'gltf-transform']
def gt(*a): subprocess.run(GT + list(a), check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd='/home/claude/lavoro')
livelli = sorted(int(os.path.basename(f)[1:].split('_')[0]) for f in glob.glob(f'{COTT}/L*_sala_grezza.glb'))
# ---- geometria della sala e arredo
for k in livelli:
    gt('meshopt', f'{COTT}/L{k}_sala_grezza.glb', f'{V2}/sala_L{k}.glb')
    t = f'/tmp/arr_{MUSEO}_{k}'
    gt('resize', f'{COTT}/L{k}_arredo_grezzo.glb', t + 'a.glb', '--width', str(imp.get('tex_arredo', 1024)), '--height', str(imp.get('tex_arredo', 1024)))
    gt('webp', t + 'a.glb', t + 'b.glb', '--quality', '85')
    gt('meshopt', t + 'b.glb', f'{V2}/L{k}_arredo.glb')
# ---- mappe di luce: stessa scala per tutte le sale del museo (così la luce è uguale passando da una sala all'altra)
env = dict(os.environ)
import numpy as np
if imp.get('scala'): scala = float(imp['scala'])
else:   # una scala sola per tutte le sale (così la luce è uguale passando da una sala all'altra)
    v = np.concatenate([p[p.sum(2) > 1e-6].ravel() for p in (np.load(f'{COTT}/L{k}_lm_pavimento.npy') for k in livelli)])
    scala = 0.92 / float(np.percentile(v, 99.6)); del v
env['SCALA'] = str(scala)
for k in livelli:   # una sala per processo: OpenImageDenoise libera la memoria a ogni sala
    if OIDN: env['OIDN'] = f'L{k}'
    subprocess.run(['python3', os.path.join(OFF, 'script', 'luce_in_webp.py'), COTT, f'{COTT}/webp', f'L{k}'], check=True, env=env)
    os.replace(f'{COTT}/webp/luce_info.json', f'{COTT}/webp/luce_info_L{k}.json')
info = {'scala': scala}

import cv2
for f in glob.glob(f'{COTT}/webp/L*_lm_*.webp'):
    shutil.copy(f, V2)
    if len(livelli) > 1 and '_arredo' not in f:   # luce leggera (512) per le sale lontane
        a = cv2.imread(f); cv2.imwrite(os.path.join(V2, os.path.basename(f)[:-5] + '_p.webp'), cv2.resize(a, (512, 512), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 85])
# ---- materiali veri (Poly Haven, CC0) e vetture della v1
for n, f in imp['pbr'].items(): shutil.copy(f, f'{V2}/{n}')
for f in glob.glob(f'{V1}/auto_*.glb'): shutil.copy(f, V2)
for f in imp.get('copia', []): shutil.copy(f, V2)
# ---- dati nuovi
ost = {str(k): json.load(open(f'{COTT}/L{k}_ostacoli.json'))['ostacoli'] for k in livelli}
D = {'luce': {'k': round(math.pi / info['scala'] * imp.get('esp', 0.5), 4), 'scala': info['scala']}, 'qualita': True, 'qual': imp.get('qual', {}),
     'arredo': {str(k): True for k in livelli}, 'ostacoli': ost}
for c in ('panorami', 'schermo', 'schermi'):
    if c in imp: D[c] = imp[c]
extra = {'DATI': D, 'sostituzioni': imp.get('sostituzioni', [])}
json.dump(extra, open(f'{COTT}/extra.json', 'w', encoding='utf8'), ensure_ascii=False)
subprocess.run(['python3', os.path.join(QUI, 'monta.py'), f'{V1}/index.html', f'{V2}/index.html', f'{COTT}/extra.json', CONT], check=True)
print('luce', D['luce'])
