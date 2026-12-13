# Museo Lotus v1: hangar ad arco in tre sale collegate da varchi (tavola_lotus.png)
# Sale una dopo l'altra lungo x: S0 = Chapman 1958-1971 (verde e giallo), S1 = John Player Special 1972-1987 (nero e oro),
# S2 = 1988-1994 e 2010-2015 (nero e oro) con il grande portone vetrato sulla pista.
# Ogni sala: pareti diritte alte 6 m, volta a botte fino a 13,5 m, pavimento scuro lucido, pedane rotonde.
# Spazi (regole comuni v2): >= 5 m tra le pedane, corridoio libero >= 7 m, soffitto >= 7 m.
import sys, json, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

D = 33.0                 # profondità (z)
SALE = [(0.0, 52.0), (52.0, 104.0), (104.0, 152.0)]
HW = 6.0                 # pareti diritte
FRECCIA = 7.5            # altezza della volta sopra le pareti
TOP = HW + FRECCIA
NV = 22                  # spicchi della volta
VARCO = (10.5, 22.5, 7.0)   # varco tra le sale: z0, z1, altezza
PORTA = dict(x=3.3, z=16.5, w=1.28, h=2.42)   # porta della cabina (la cabina di vetro è dentro la sala, verso ovest)
POZZO = dict(x0=0.25, x1=3.3, z0=15.0, z1=18.0)

R = (D * D / 4 + FRECCIA * FRECCIA) / (2 * FRECCIA)
YC = TOP - R
def yv(z):               # altezza della volta in z
    return YC + math.sqrt(max(0.0, R * R - (z - D / 2) ** 2))
ZV = [D * i / NV for i in range(NV + 1)]

VERDE = (0.018, 0.105, 0.058)
GIALLO = (0.86, 0.66, 0.06)
NERO = (0.028, 0.027, 0.026)
ORO = (0.55, 0.40, 0.12)
VOLTA = (0.30, 0.31, 0.32)
PAV = (0.15, 0.15, 0.155)
PED = (0.05, 0.05, 0.052)
CEMENTO = (0.34, 0.34, 0.33)

s = Sala('lotus')
posti = {}

def pedana_tonda(nome, k, cx, cz, r, h, tipo, verso, lato_leggio=1.0):
    s.cilindro('L%d/pedane' % k, cx, cz, r, 0.0, h, n=72, colore=PED)
    tg = (verso[1], -verso[0])
    if tipo == 'isola':
        lx, lz = cx + verso[0] * (r + 0.85), cz + verso[1] * (r + 0.85)
    else:   # sulle pedane di parete il leggio sta davanti, un po' di lato (non copre la vettura)
        lx = cx + verso[0] * (r + 0.6) + tg[0] * lato_leggio * 1.9
        lz = cz + verso[1] * (r + 0.6) + tg[1] * lato_leggio * 1.9
    posti[nome] = dict(livello=k, x=cx, z=cz, y=0.0, h=h, r=r, tipo=tipo, forma='cerchio', rot=0, verso=list(verso),
                       leggio=[lx, lz, math.atan2(verso[0], verso[1])])

for k, (x0, x1) in enumerate(SALE):
    L = 'L%d' % k
    colm = VERDE if k == 0 else NERO
    # ---------------- pavimento (con il buco del pozzo dell'ascensore nella sala 0)
    if k == 0:
        p = POZZO
        s.pavimento(L + '/pavimento', x0, x1, 0, p['z0'], 0.0, PAV)
        s.pavimento(L + '/pavimento', x0, x1, p['z1'], D, 0.0, PAV)
        s.pavimento(L + '/pavimento', p['x1'], x1, p['z0'], p['z1'], 0.0, PAV)
        s.pavimento(L + '/pavimento', x0, p['x0'], p['z0'], p['z1'], 0.0, PAV)
    else:
        s.pavimento(L + '/pavimento', x0, x1, 0, D, 0.0, PAV)
    # ---------------- pareti lunghe (nord z=0, sud z=D): colore della sala; in S0 la fascia gialla
    for (za, verso) in [(0.0, 1), (D, -1)]:
        a, b = (x0, x1) if verso > 0 else (x1, x0)
        if k == 0:
            s.parete(L + '/pareti', a, za, b, za, 0.0, 1.95, colm)
            s.parete(L + '/pareti/giallo', a, za, b, za, 1.95, 2.55, GIALLO)
            s.parete(L + '/pareti', a, za, b, za, 2.55, HW, colm)
        else:
            s.parete(L + '/pareti', a, za, b, za, 0.0, HW - 0.35, colm)
            s.parete(L + '/pareti/oro', a, za, b, za, HW - 0.35, HW - 0.2, ORO)
            s.parete(L + '/pareti', a, za, b, za, HW - 0.2, HW, colm)
    # ---------------- volta a botte (soffitto, cotta)
    for i in range(NV):
        za, zb = ZV[i], ZV[i + 1]
        if za == 0.0: ya = HW
        else: ya = yv(za)
        yb = yv(zb) if zb < D else HW
        # faccia rivolta verso il basso/l'interno
        s.quad(L + '/soffitto', [(x1, ya, za), (x1, yb, zb), (x0, yb, zb), (x0, ya, za)], VOLTA)
    # i fianchi della volta sopra le pareti (raccordo tra parete e volta: niente)

# ---------------- testate e tramezzi (profilo della volta): sezione a x, faccia verso +x (verso=+1) o -x
def testata(L, x, verso, colore, buco=None, porta=None, sotto_colore=None):
    """buco = (z0, z1, h): apertura (varco); porta = (z, w, h): porta dell'ascensore."""
    for i in range(NV):
        za, zb = ZV[i], ZV[i + 1]
        ta, tb = (yv(za) if za > 0 else HW), (yv(zb) if zb < D else HW)
        ytop_a, ytop_b = ta, tb
        def q(z0, z1, y0, y1a, y1b, col):
            pts = [(x, y0, z0), (x, y0, z1), (x, y1b, z1), (x, y1a, z0)]
            s.quad(L + '/pareti', pts[::-1] if verso > 0 else pts, col)
        # parte bassa (fino a HW) e timpano (da HW alla volta)
        if buco and za >= buco[0] - 1e-6 and zb <= buco[1] + 1e-6:
            q(za, zb, buco[2], max(ta, buco[2]), max(tb, buco[2]), colore)
            continue
        if porta and za < porta[0] + porta[1] / 2 and zb > porta[0] - porta[1] / 2:
            pz0, pz1 = porta[0] - porta[1] / 2, porta[0] + porta[1] / 2
            if za < pz0: q(za, pz0, 0, HW, HW, colore)
            if zb > pz1: q(pz1, zb, 0, HW, HW, colore)
            q(max(za, pz0), min(zb, pz1), porta[2], HW, HW, colore)
            q(za, zb, HW, ta, tb, colore)
            continue
        q(za, zb, 0, ta, tb, colore)

# il buco del varco cade a cavallo degli spicchi: lo allineo agli spicchi più vicini
def allinea(z):
    return min(ZV, key=lambda v: abs(v - z))
VZ0, VZ1 = allinea(VARCO[0]), allinea(VARCO[1])
BUCO = (VZ0, VZ1, VARCO[2])
# ovest della sala 0 (x = 0): parete verde
testata('L0', 0.0, 1, VERDE)
# tramezzi tra le sale (due facce, una per sala) con il varco
testata('L0', SALE[0][1], -1, VERDE, buco=BUCO)
testata('L1', SALE[1][0], 1, NERO, buco=BUCO)
testata('L1', SALE[1][1], -1, NERO, buco=BUCO)
testata('L2', SALE[2][0], 1, NERO, buco=BUCO)
# est della sala 2: il grande portone vetrato (cotti solo lo zoccolo e la cornice; il vetro è dal vivo)
XE = SALE[2][1]
for i in range(NV):
    za, zb = ZV[i], ZV[i + 1]
    s.quad('L2/pareti', [(XE, 0.0, zb), (XE, 0.0, za), (XE, 0.35, za), (XE, 0.35, zb)], CEMENTO)
# spessore del varco (stipiti e architrave) per sala
for (xm, kA, kB) in [(SALE[0][1], 0, 1), (SALE[1][1], 1, 2)]:
    for (k, xa, xb) in [(kA, xm - 0.25, xm), (kB, xm, xm + 0.25)]:
        L = 'L%d' % k; c = VERDE if k == 0 else NERO
        s.scatola(L + '/pareti', xa, xb, 0, VARCO[2], VZ0 - 0.01, VZ0, c, facce=['+z'])
        s.scatola(L + '/pareti', xa, xb, 0, VARCO[2], VZ1, VZ1 + 0.01, c, facce=['-z'])
        s.scatola(L + '/pareti', xa, xb, VARCO[2], VARCO[2] + 0.01, VZ0, VZ1, c, facce=['giu'])

# ---------------- pedane
# S0 (52 m): 3 pedane per parete lunga, 3 isole al centro (25, 33, 49: le campioni dell'epoca di Chapman)
ZN, ZS, ZI = 4.4, D - 4.4, D / 2
for i, x in enumerate([8.0, 26.0, 44.0]):
    pedana_tonda('A_N%d' % (i + 1), 0, x, ZN, 3.0, 0.3, 'parete', (0, 1), 1 if i != 1 else -1)
    pedana_tonda('A_S%d' % (i + 1), 0, x, ZS, 3.0, 0.3, 'parete', (0, -1), -1 if i != 1 else 1)
for i, x in enumerate([13.5, 26.0, 38.5]):
    pedana_tonda('A_I%d' % (i + 1), 0, x, ZI, 3.6, 0.36, 'isola', (-1, 0))
# S1 (52 m): 3 + 3 pedane, 2 isole (72 e 79)
for i, x in enumerate([60.0, 78.0, 96.0]):
    pedana_tonda('B_N%d' % (i + 1), 1, x, ZN, 3.0, 0.3, 'parete', (0, 1), 1 if i != 1 else -1)
    pedana_tonda('B_S%d' % (i + 1), 1, x, ZS, 3.0, 0.3, 'parete', (0, -1), -1 if i != 1 else 1)
for i, x in enumerate([69.0, 87.0]):
    pedana_tonda('B_I%d' % (i + 1), 1, x, ZI, 3.6, 0.36, 'isola', (-1, 0))
# S2 (48 m): 4 pedane per parete, centro libero davanti al portone
for i, x in enumerate([111.0, 122.5, 134.0, 145.5]):
    pedana_tonda('C_N%d' % (i + 1), 2, x, ZN, 3.0, 0.3, 'parete', (0, 1), 1)
    pedana_tonda('C_S%d' % (i + 1), 2, x, ZS, 3.0, 0.3, 'parete', (0, -1), -1)

# ---------------- solidi che fanno ombra ma sono dal vivo: pozzo dell'ascensore (cornice), telaio del portone, fuori
p = POZZO
for (x, z) in [(p['x0'], p['z0']), (p['x1'], p['z0']), (p['x0'], p['z1']), (p['x1'], p['z1'])]:
    s.solido(x - 0.06, x + 0.06, 0, 7.2, z - 0.06, z + 0.06, (0.2, 0.2, 0.2))
s.solido(p['x0'], p['x1'], 7.1, 7.3, p['z0'], p['z1'], (0.2, 0.2, 0.2))
s.solido(-3.0, -0.02, -1, TOP, 0, D, (0.05, 0.05, 0.05))                         # dietro la parete ovest
for z in [ZV[i] for i in range(0, NV + 1, 2)]:                                    # montanti del portone
    s.solido(XE - 0.08, XE + 0.08, 0, yv(z) if 0 < z < D else HW, z - 0.07, z + 0.07, (0.15, 0.15, 0.15))
for y in [3.2, 7.4, 10.6]:
    s.solido(XE - 0.08, XE + 0.08, y - 0.07, y + 0.07, 0.2, D - 0.2, (0.15, 0.15, 0.15))
s.solido(XE, XE + 400, -0.4, -0.02, -200, 230, (0.28, 0.30, 0.24))                 # prato e pista fuori
# capriate d'acciaio: archi a traliccio sotto la volta, ogni 6,5 m (fanno ombra sulla volta)
for (x0, x1) in SALE:
    n = int((x1 - x0) / 6.5)
    for j in range(1, n + 1):
        x = x0 + (x1 - x0) * j / (n + 1)
        for i in range(NV):
            za, zb = ZV[i], ZV[i + 1]
            ya = (yv(za) if za > 0 else HW) - 0.55; yb = (yv(zb) if zb < D else HW) - 0.55
            s.solido(x - 0.09, x + 0.09, min(ya, yb) - 0.12, max(ya, yb) + 0.1, za, zb, (0.25, 0.26, 0.27))

# ---------------- luci
# file di faretti sotto la volta (tre file per sala)
for (x0, x1) in SALE:
    n = int((x1 - x0) / 6.5)
    for j in range(n + 1):
        x = x0 + 3.25 + (x1 - x0 - 6.5) * j / n
        for z in [8.0, D / 2, D - 8.0]:
            s.luce((x, yv(z) - 0.8, z), (0, -1, 0), 1.6, 1.6, 520, (1.0, 0.93, 0.82))
# luce radente sulle pareti lunghe (i pannelli e le foto)
for (x0, x1) in SALE:
    for x in [x0 + 4 + 8.8 * j for j in range(int((x1 - x0 - 6) / 8.8) + 1)]:
        s.luce((x, HW - 0.25, 1.4), (0, -1, 0.45), 4.5, 0.5, 240, (1.0, 0.92, 0.8))
        s.luce((x, HW - 0.25, D - 1.4), (0, -1, -0.45), 4.5, 0.5, 240, (1.0, 0.92, 0.8))
# luce indiretta verso la volta (gole luminose sopra le pareti, come i riflessi caldi della tavola)
for (x0, x1) in SALE:
    for x in [x0 + 3.25 + 6.5 * j for j in range(int((x1 - x0) / 6.5))]:
        s.luce((x, HW + 0.15, 0.9), (0, 1, 0.55), 4.0, 0.4, 300, (1.0, 0.86, 0.66))
        s.luce((x, HW + 0.15, D - 0.9), (0, 1, -0.55), 4.0, 0.4, 300, (1.0, 0.86, 0.66))
# un faretto sopra ogni isola (le campioni)
for n, pp in posti.items():
    if pp['tipo'] == 'isola':
        s.luce((pp['x'], yv(pp['z']) - 1.2, pp['z']), (0, -1, 0), 2.2, 2.2, 700, (1.0, 0.94, 0.84))
# le testate: luce sulla parete ovest (ingresso) e sui tramezzi
for x, d in [(0.6, 1), (SALE[0][1] - 0.6, -1), (SALE[1][0] + 0.6, 1), (SALE[1][1] - 0.6, -1), (SALE[2][0] + 0.6, 1)]:
    for z in [5.5, D - 5.5]:
        s.luce((x, HW + 1.0, z), (d * 0.5, -1, 0), 3.0, 0.5, 220, (1.0, 0.92, 0.8))

DATI = dict(
    dim=[SALE[-1][1], D], sale=[[a, b, 0.0, D] for a, b in SALE], livelli=[0.0] * len(SALE), soffitti=[TOP] * len(SALE),
    hw=HW, top=TOP, freccia=FRECCIA, nv=NV, varco=[VZ0, VZ1, VARCO[2]], porta=PORTA, pozzo=POZZO, posti=posti)

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/lavoro/cotte_lotus'
    campioni = int(sys.argv[2]) if len(sys.argv) > 2 else 64
    solo = sys.argv[3].split(',') if len(sys.argv) > 3 else None
    os.makedirs(out, exist_ok=True)
    json.dump(DATI, open(os.path.join(out, 'dati.json'), 'w'), indent=1)
    dims = {'pavimento': (2048, 1280), 'pareti': (2048, 2048), 'soffitto': (1536, 1024), 'pedane': (1024, 512)}
    if campioni < 64: dims = {k: (v[0] // 4, v[1] // 4) for k, v in dims.items()}
    costruisci_e_cuoci(s, out, dims, campioni=campioni, cielo=(0.62, 0.70, 0.82), forza_cielo=1.2,
                       sole=((0.55, 0.42, 0.3), 3.0, 1.5), solo=solo)
    print('FINE', flush=True)
