# scarica (con cache) i risultati di una squadra in una stagione da Jolpica-F1 e calcola i numeri della scheda
import json, os, time, urllib.request, sys
BASE = 'https://api.jolpi.ca/ergast/f1/'
CACHE = '/home/claude/lavoro/dati/jolpica/'
def get(path):
    f = CACHE + path.replace('/', '_').replace('?', '_') + '.json'
    if os.path.exists(f): return json.load(open(f))
    for k in range(5):
        try:
            with urllib.request.urlopen(BASE + path, timeout=30) as r: d = json.load(r)
            json.dump(d, open(f, 'w')); time.sleep(0.4); return d
        except Exception as e:
            print('ritento', path, e, file=sys.stderr); time.sleep(3 + 4 * k)
    raise RuntimeError(path)
def tutte(path):
    out, off = [], 0
    while True:
        d = get(f'{path}{"&" if "?" in path else "?"}limit=100&offset={off}')['MRData']
        races = d['RaceTable']['Races']
        out += races; off += 100
        if off >= int(d['total']): break
    # unisci gare spezzate tra le pagine
    m = {}
    for r in out:
        k = (r['season'], r['round'])
        if k in m: m[k]['Results'] += r['Results']
        else: m[k] = r
    return list(m.values())
def stagione(anno, squadra):
    gare = tutte(f'{anno}/constructors/{squadra}/results.json')
    vitt = [(g['raceName'], r['Driver']['givenName'] + ' ' + r['Driver']['familyName']) for g in gare for r in g['Results'] if r['position'] == '1']
    pole = [(g['raceName'], r['Driver']['givenName'] + ' ' + r['Driver']['familyName']) for g in gare for r in g['Results'] if r['grid'] == '1']
    podi = sum(1 for g in gare for r in g['Results'] if r['position'] in ('1', '2', '3'))
    piloti = {}
    for g in gare:
        for r in g['Results']:
            n = r['Driver']['givenName'] + ' ' + r['Driver']['familyName']; piloti[n] = piloti.get(n, 0) + 1
    st = get(f'{anno}/constructors/{squadra}/constructorStandings.json')['MRData']['StandingsTable']['StandingsLists']
    pos = pts = None
    if st: s = st[-1]['ConstructorStandings'][0]; pos, pts = s['position'], s['points']
    return dict(anno=anno, gare=len(gare), vittorie=vitt, pole=pole, podi=podi, piloti=piloti, posizione=pos, punti=pts)
if __name__ == '__main__':
    squadra = sys.argv[1]; anni = [int(a) for a in sys.argv[2:]]
    ris = {a: stagione(a, squadra) for a in anni}
    json.dump(ris, open(f'/home/claude/lavoro/dati/stagioni_{squadra}_v1.json', 'w'), ensure_ascii=False, indent=1)
    for a, s in ris.items():
        print(a, 'GP', s['gare'], 'V', len(s['vittorie']), 'P', len(s['pole']), 'podi', s['podi'], 'pos', s['posizione'], 'pt', s['punti'], '|', ', '.join(f'{k} ({v})' for k, v in s['piloti'].items()))
        print('   vittorie:', '; '.join(f'{d} {g.replace(" Grand Prix","")}' for g, d in s['vittorie']))
