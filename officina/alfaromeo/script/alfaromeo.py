# Museo Alfa Romeo v1: una sala grande, crema e rosso Alfa con ottone, molto luminosa (tavola 2 di Luca, 19/12/2026).
# Tavola: sala 40 x 18 m. Qui 52 x 26 m per rispettare le regole dello spazio di Luca (>= 5 m tra le pedane,
# corridoio >= 7 m, >= 5 m tra pedane di parete e isole): con 13 posti in 40 x 18 le pedane si toccherebbero.
# Ascensore di vetro sulla testata ovest. Lato nord = 1979-1985 (logo 1982), lato sud = 2019-2023 (logo 2015),
# al centro le due isole con la 158 (1950) e la 159 (1951).
import sys, json, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

LX, D = 52.0, 26.0
HS = 7.5
POZZO = dict(x0=0.25, x1=3.3, z0=11.5, z1=14.5)
PORTA = dict(x=3.3, z=13.0, w=1.28, h=2.42)
CREMA = (0.74, 0.66, 0.50)
CREMA_CH = (0.80, 0.74, 0.60)
ROSSO = (0.36, 0.018, 0.022)
OTTONE = (0.55, 0.40, 0.15)
PAV = (0.62, 0.56, 0.46)          # marmo beige lucido
SOFF = (0.84, 0.80, 0.72)
GRAFITE = (0.035, 0.035, 0.038)

s = Sala('alfaromeo')
posti = {}
L = 'L0'

# ---------------- pavimento (buco del pozzo dell'ascensore), soffitto con cassettoni chiari
p = POZZO
s.pavimento(L + '/pavimento', 0, LX, 0, p['z0'], 0.0, PAV); s.pavimento(L + '/pavimento', 0, LX, p['z1'], D, 0.0, PAV)
s.pavimento(L + '/pavimento', p['x1'], LX, p['z0'], p['z1'], 0.0, PAV); s.pavimento(L + '/pavimento', 0, p['x0'], p['z0'], p['z1'], 0.0, PAV)
s.pavimento(L + '/soffitto', 0, LX, 0, D, HS, SOFF, su=False)
tr, ht = 0.4, 0.35
for xb in [4.0 * i for i in range(1, 13)]:
    s.scatola(L + '/soffitto', xb - tr / 2, xb + tr / 2, HS - ht, HS, 0, D, SOFF, facce=['giu', '+x', '-x'])
for zb in [6.5, 13.0, 19.5]:
    s.scatola(L + '/soffitto', 0, LX, HS - ht, HS, zb - tr / 2, zb + tr / 2, SOFF, facce=['giu', '+z', '-z'])

# ---------------- pareti: crema, fascia rossa alta sotto il soffitto, zoccolo rosso scuro, lesene rosse tra le pedane
def parete_z(z, verso):
    a, b = (0.0, LX) if verso > 0 else (LX, 0.0)
    s.parete(L + '/pareti', a, z, b, z, 0.35, 6.6, CREMA)
    s.parete(L + '/pareti/rosso', a, z, b, z, 6.6, HS, ROSSO)
    s.parete(L + '/pareti/zoccolo', a, z, b, z, 0.0, 0.35, ROSSO)
def parete_x(x, verso, tagli=()):
    zz = sorted(set([0.0, D] + [t for c in tagli for t in c]))
    for i in range(len(zz) - 1):
        za, zb = zz[i], zz[i + 1]; dentro = any(c[0] <= (za + zb) / 2 <= c[1] for c in tagli)
        y0 = PORTA['h'] if dentro else 0.35
        if verso > 0: s.parete(L + '/pareti', x, zb, x, za, y0, 6.6, CREMA)
        else: s.parete(L + '/pareti', x, za, x, zb, y0, 6.6, CREMA)
        if not dentro:
            if verso > 0: s.parete(L + '/pareti/zoccolo', x, zb, x, za, 0.0, 0.35, ROSSO)
            else: s.parete(L + '/pareti/zoccolo', x, za, x, zb, 0.0, 0.35, ROSSO)
    if verso > 0: s.parete(L + '/pareti/rosso', x, D, x, 0.0, 6.6, HS, ROSSO)
    else: s.parete(L + '/pareti/rosso', x, 0.0, x, D, 6.6, HS, ROSSO)
parete_z(0.0, 1)
parete_z(D, -1)
# pareti con la normale giusta: parete(ax, az, bx, bz) guarda a sinistra del verso a->b (come in pionieri)
parete_x(0.0, 1, tagli=[(PORTA['z'] - PORTA['w'] / 2, PORTA['z'] + PORTA['w'] / 2)])
parete_x(LX, -1)
# filo d'ottone tra crema e rosso, tutto intorno
for (x0, x1, z0, z1, f) in [(0, LX, 0, 0.05, '+z'), (0, LX, D - 0.05, D, '-z'), (0, 0.05, 0, D, '+x'), (LX - 0.05, LX, 0, D, '-x')]:
    s.scatola(L + '/pareti/ottone', x0, x1, 6.55, 6.62, z0, z1, OTTONE, facce=[f, 'giu'])

# lesene rosse in rilievo: tra una pedana e l'altra sulle pareti lunghe e ai lati della testata est
XL = [2.4, 16.5, 27.5, 38.5, 49.6]
for xc in XL:
    for (z0, z1, f) in [(0.0, 0.18, '+z'), (D - 0.18, D, '-z')]:
        s.scatola(L + '/pareti/rosso', xc - 0.6, xc + 0.6, 0.0, 6.6, z0, z1, ROSSO, facce=[f, '+x', '-x'])
for zc in [3.0, 23.0]:
    s.scatola(L + '/pareti/rosso', LX - 0.18, LX, 0.0, 6.6, zc - 0.6, zc + 0.6, ROSSO, facce=['-x', '+z', '-z'])

# ---------------- pedane: rettangoli scuri con il bordo d'ottone lungo le pareti, isole tonde a due gradini
W_, D_, H_ = 6.0, 2.8, 0.3
def pedana_parete(nome, cx, cz, rot, verso, lx, lz):
    if abs(rot) < 1e-6:   # vettura lungo z (pareti est/ovest)
        x0, x1, z0, z1 = cx - D_ / 2, cx + D_ / 2, cz - W_ / 2, cz + W_ / 2
    else:
        x0, x1, z0, z1 = cx - W_ / 2, cx + W_ / 2, cz - D_ / 2, cz + D_ / 2
    s.scatola(L + '/pedane', x0, x1, 0, H_, z0, z1, GRAFITE, facce=['su', '+x', '-x', '+z', '-z'])
    s.scatola(L + '/pedane/ottone', x0 - 0.05, x1 + 0.05, 0, 0.06, z0 - 0.05, z1 + 0.05, OTTONE, facce=['su', '+x', '-x', '+z', '-z'])
    posti[nome] = dict(livello=0, x=cx, z=cz, y=0.0, h=H_, w=W_, d=D_, r=3.51, tipo='parete', forma='rett', rot=rot, verso=list(verso),
                       leggio=[lx, lz, math.atan2(verso[0], verso[1])])
def isola(nome, cx, cz, verso):
    s.cilindro(L + '/pedane', cx, cz, 3.3, 0.0, 0.16, n=72, colore=GRAFITE)
    s.cilindro(L + '/pedane/rosso', cx, cz, 3.0, 0.16, 0.34, n=72, colore=ROSSO)
    s.cilindro(L + '/pedane', cx, cz, 2.85, 0.34, 0.36, n=72, colore=GRAFITE)
    lx, lz = cx + verso[0] * (3.3 + 0.95), cz + verso[1] * (3.3 + 0.95)
    posti[nome] = dict(livello=0, x=cx, z=cz, y=0.0, h=0.36, r=2.85, tipo='isola', forma='cerchio', rot=0, verso=list(verso),
                       leggio=[lx, lz, math.atan2(verso[0], verso[1])], rr=3.3)
ZN, ZS = 0.2 + D_ / 2 + 0.05, D - 0.2 - D_ / 2 - 0.05
XN = [11.0, 22.0, 33.0, 44.0]
# nord (1979-1985), da ovest a est
pedana_parete('N0', 1.7, 5.0, 0.0, (1, 0), 1.7 + 2.2, 5.0 + 3.6)        # parete ovest, verso nord
for i, x in enumerate(XN): pedana_parete('N%d' % (i + 1), x, ZN, math.pi / 2, (0, 1), x + 3.6, ZN + 2.2)
pedana_parete('E0', LX - 1.7, 13.0, 0.0, (-1, 0), LX - 1.7 - 2.2, 13.0 + 3.6)   # testata est
# sud (2019-2023), da est a ovest
for i, x in enumerate(reversed(XN)): pedana_parete('S%d' % (i + 1), x, ZS, math.pi / 2, (0, -1), x - 3.6, ZS - 2.2)
pedana_parete('S0', 1.7, 21.0, 0.0, (1, 0), 1.7 + 2.2, 21.0 - 3.6)      # parete ovest, verso sud
isola('I1', 20.0, 13.0, (-1, 0))
isola('I2', 33.0, 13.0, (1, 0))

# ---------------- solidi (ombre): pozzo dell'ascensore
for (x, z) in [(p['x0'], p['z0']), (p['x1'], p['z0']), (p['x0'], p['z1']), (p['x1'], p['z1'])]:
    s.solido(x - 0.06, x + 0.06, 0, HS, z - 0.06, z + 0.06, (0.55, 0.42, 0.15))

# ---------------- luci: «molto luminoso». Pannelli nel soffitto tra i cassettoni + luce radente sulle pareti
CALDA = (1.0, 0.90, 0.76)
for xl in [6.0, 14.0, 22.0, 30.0, 38.0, 46.0]:
    for zl in [3.25, 9.75, 16.25, 22.75]:
        s.luce((xl, HS - 0.05, zl), (0, -1, 0), 2.4, 2.4, 520, CALDA)
# lame di luce sulle pareti (illuminano foto e loghi)
for xa in [6.0, 11.0, 16.5, 22.0, 27.5, 33.0, 38.5, 44.0, 49.0]:
    s.luce((xa, 6.3, 0.6), (0, -0.6, -1), 1.6, 0.4, 150, (1.0, 0.92, 0.8))
    s.luce((xa, 6.3, D - 0.6), (0, -0.6, 1), 1.6, 0.4, 150, (1.0, 0.92, 0.8))
for zl in [5.0, 13.0, 21.0]:
    s.luce((LX - 0.6, 6.3, zl), (1, -0.6, 0), 1.6, 0.4, 150, (1.0, 0.92, 0.8))
    s.luce((0.6, 6.3, zl), (-1, -0.6, 0), 1.6, 0.4, 110, (1.0, 0.92, 0.8))

DATI = dict(dim=[LX, D], sale=[[0.0, LX, 0.0, D]], livelli=[0.0], soffitti=[HS], hs=HS, varco=[0, 0, 0], porta=PORTA, pozzo=POZZO,
            posti=posti, xl=XL, xn=XN)

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/lavoro/cotte_alfa'
    campioni = int(sys.argv[2]) if len(sys.argv) > 2 else 64
    os.makedirs(out, exist_ok=True)
    json.dump(DATI, open(os.path.join(out, 'dati.json'), 'w'), indent=1)
    dims = {'pavimento': (2048, 1024), 'pareti': (2048, 2048), 'soffitto': (2048, 1024), 'pedane': (1024, 512)}
    if campioni < 64: dims = {k: (v[0] // 4, v[1] // 4) for k, v in dims.items()}
    costruisci_e_cuoci(s, out, dims, campioni=campioni, cielo=(0.62, 0.72, 0.86), forza_cielo=0.3)
    print('FINE', flush=True)
