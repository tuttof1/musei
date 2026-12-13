# Numeri degli stendardi Ferrari e Benetton, calcolati da Jolpica-F1 (vittorie, titoli piloti e costruttori). Cache in /home/claude/lav/jolpica.
import json, os, sys, time, urllib.request
BASE = 'https://api.jolpi.ca/ergast/f1/'; CACHE = '/home/claude/lav/jolpica/'
def get(path):
    f = CACHE + path.replace('/', '_').replace('?', '_') + '.json'
    if os.path.exists(f): return json.load(open(f))
    for k in range(6):
        try:
            with urllib.request.urlopen(BASE + path, timeout=40) as r: d = json.load(r)
            json.dump(d, open(f, 'w')); time.sleep(0.5); return d
        except Exception as e: print('ritento', path, e, file=sys.stderr); time.sleep(4 + 5 * k)
    raise RuntimeError(path)
def vittorie(sq):
    out, off = [], 0
    while True:
        d = get(f'constructors/{sq}/results/1.json?limit=100&offset={off}')['MRData']
        for r in d['RaceTable']['Races']:
            for x in r['Results']: out.append((int(r['season']), int(r['round']), r['raceName'], x['Driver']['givenName'] + ' ' + x['Driver']['familyName']))
        off += 100
        if off >= int(d['total']): break
    return sorted(set(out))
def campioni(anno_fine=2026):
    pil, cos = [], []
    for y in range(1950, anno_fine + 1):
        for l in get(f'{y}/driverStandings/1.json')['MRData']['StandingsTable']['StandingsLists']:
            for x in l['DriverStandings']: pil.append((y, x['Driver']['givenName'] + ' ' + x['Driver']['familyName'], [c['constructorId'] for c in x['Constructors']]))
        if y >= 1958:
            for l in get(f'{y}/constructorStandings/1.json')['MRData']['StandingsTable']['StandingsLists']:
                for x in l['ConstructorStandings']: cos.append((y, x['Constructor']['constructorId']))
    return pil, cos
PIL, COS = campioni()
def campioni_piloti(sq): return [(y, n) for y, n, cs in PIL if sq in cs]
def campioni_costr(sq): return [y for y, c in COS if c == sq]
R = {}
for sq in ('ferrari', 'benetton'):
    v = vittorie(sq); v = sorted({(a, b, c, d) for a, b, c, d in v if not any((a, b) == (x[0], x[1]) and d > x[3] for x in v)})   # una vittoria per gara (vetture condivise)
    R[sq] = dict(vittorie=v, piloti=campioni_piloti(sq), costruttori=campioni_costr(sq))
    print(sq, 'vittorie', len(v), 'prima', v[0], 'ultima', v[-1]); print('  piloti', R[sq]['piloti']); print('  costruttori', R[sq]['costruttori'])
json.dump(R, open('/home/claude/lav/numeri_v1.json', 'w'), ensure_ascii=False, indent=0)
