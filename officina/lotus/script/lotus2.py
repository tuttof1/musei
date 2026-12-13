# Lotus v2: stessa sala della v1 (lotus.py) con l'arredo, 128 campioni e mappe a 2048 px.
# uso: python3 lotus2.py [cartella] [campioni] [solo=L0,L1]
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys_argv = sys.argv[:]; sys.argv = sys.argv[:1]
import lotus as LO
sys.argv = sys_argv
from lib2 import costruisci_e_cuoci2
import arredo_lotus

out = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/lavoro/cotte2_lotus'
campioni = int(sys.argv[2]) if len(sys.argv) > 2 else 128
solo = sys.argv[3].split(',') if len(sys.argv) > 3 else None
os.makedirs(out, exist_ok=True)
D = dict(LO.DATI)
for n, p in D['posti'].items():
    if n.endswith(('I1', 'I2', 'I3')): p['verso'] = [-1, 0]
json.dump(D, open(os.path.join(out, 'dati.json'), 'w'), indent=1)
dims = {'pavimento': (2048, 1280), 'pareti': (2048, 2048), 'soffitto': (1536, 1024), 'pedane': (1024, 512)}
da = (2048, 2048)
if campioni < 32: dims = {k: (v[0] // 4, v[1] // 4) for k, v in dims.items()}; da = (512, 512)
costruisci_e_cuoci2(LO.s, out, dims, campioni=campioni, cielo=(0.62, 0.70, 0.82), forza_cielo=1.2, sole=((0.55, 0.42, 0.3), 3.0, 1.5), solo=solo,
                    arredo=lambda: arredo_lotus.costruisci(D['posti']), dim_arredo=da)
print('FINE', flush=True)
