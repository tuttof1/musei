# Scarica da Poly Haven (CC0) modelli glTF a 1k e texture a 2k (diff, nor_gl, rough)
import json, sys, os, urllib.request
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'TuttoF1-museo'}), timeout=60).read()
tipo, nomi = sys.argv[1], sys.argv[2:]
for n in nomi:
    f = json.loads(get('https://api.polyhaven.com/files/' + n))
    if tipo == 'mod':
        d = os.path.join('mod', n); os.makedirs(os.path.join(d, 'textures'), exist_ok=True)
        g = f['gltf']['1k']['gltf']
        open(os.path.join(d, n + '.gltf'), 'wb').write(get(g['url']))
        for rel, v in g['include'].items():
            p = os.path.join(d, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(get(v['url']))
        print('ok modello', n, flush=True)
    else:
        d = os.path.join('tex', n); os.makedirs(d, exist_ok=True)
        for k, chiave in [('diff', 'Diffuse'), ('nor', 'nor_gl'), ('rough', 'Rough')]:
            if chiave in f: open(os.path.join(d, k + '.jpg'), 'wb').write(get(f[chiave]['2k']['jpg']['url']))
        print('ok trama', n, flush=True)
