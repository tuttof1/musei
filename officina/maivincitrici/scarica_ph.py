# Scarica modelli Poly Haven (CC0) in glTF 1k: ph/mod/<id>/<id>.gltf  (con curl)
import json, os, sys, subprocess
OUT = sys.argv[1]
def get(url, dest=None):
    if dest: subprocess.run(['curl', '-s', '-f', '-o', dest, url], check=True); return
    return subprocess.run(['curl', '-s', '-f', url], check=True, capture_output=True).stdout
for n in sys.argv[2:]:
    d = os.path.join(OUT, n)
    if os.path.exists(os.path.join(d, n + '.gltf')): continue
    os.makedirs(d, exist_ok=True)
    f = json.loads(get(f'https://api.polyhaven.com/files/{n}'))
    g = f['gltf']['1k']['gltf']
    get(g['url'], os.path.join(d, n + '.gltf'))
    for rel, v in g.get('include', {}).items():
        p = os.path.join(d, rel); os.makedirs(os.path.dirname(p), exist_ok=True); get(v['url'], p)
    json.dump(f, open(os.path.join(OUT, n + '.json'), 'w'))
    print('ok', n, flush=True)
