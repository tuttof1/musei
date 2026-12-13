# Museo dei Pionieri v1 (1950-1960): sala d'onore in stile club inglese, in tre sale collegate da varchi (tavola_pionieri.png)
# Ogni sala: boiserie di noce, parquet a spina di pesce, soffitto bianco a cassettoni, rotonda centrale, quattro nicchie ad arco
# (due per parete lunga) con il fondo nel colore della scuderia, finestre ad arco sulle testate.
# Spazi (regole comuni v2): >= 5 m tra le pedane, corridoio libero >= 7 m, soffitto 7,5 m.
import sys, json, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

D = 24.0
SALE = [(0.0, 40.0), (40.0, 80.0), (80.0, 120.0)]
HS = 7.5                       # soffitto
VARCO = (8.5, 15.5, 4.8)       # tra le sale: z0, z1, altezza
NIC = dict(w=7.2, prof=1.6, h=4.2, freccia=1.4)   # nicchia: larghezza, profondità, altezza dei lati, freccia dell'arco
XN = [9.0, 31.0]               # centri delle nicchie lungo ogni parete lunga (coordinate locali)
POZZO = dict(x0=0.25, x1=3.3, z0=10.5, z1=13.5)
PORTA = dict(x=3.3, z=12.0, w=1.28, h=2.42)
NOCE = (0.105, 0.052, 0.024)
NOCE_CH = (0.16, 0.085, 0.04)
BIANCO = (0.80, 0.78, 0.74)
PARQ = (0.30, 0.16, 0.075)
OTTONE = (0.55, 0.40, 0.15)
ROSSO = (0.33, 0.025, 0.02)
VERDE = (0.025, 0.11, 0.05)
ARGENTO = (0.42, 0.43, 0.44)
BLU = (0.03, 0.06, 0.22)
CREMA = (0.72, 0.68, 0.58)
# fondo delle nicchie, sala per sala: [N1, N2, S1, S2] (N = parete nord z = 0; S = parete sud z = D)
FONDI = [[ROSSO, ROSSO, BLU, VERDE],          # Alfa Romeo 158/159 sulla rotonda; Ferrari 375, Ferrari 500, Maserati A6GCM; Silverstone 1950
         [BLU, ROSSO, VERDE, ARGENTO],         # Mercedes W196 sulla rotonda; Maserati 250F, Lancia-Ferrari D50, Vanwall; Fangio
         ['righe', VERDE, ROSSO, 'righe']]     # Cooper T51 sulla rotonda; Cooper T43, BRM P25, Ferrari 246, Cooper T53

s = Sala('pionieri')
posti = {}

def arco_y(u, w, h, f):      # altezza dell'arco della nicchia a distanza u dal centro
    r = (w * w / 4 + f * f) / (2 * f); yc = h + f - r
    return yc + math.sqrt(max(0.0, r * r - u * u))

def parete_lunga(L, x0, x1, z, verso, nicchie, fondi):
    """parete lunga in z (nord verso=+1 guarda +z; sud verso=-1 guarda -z) con le nicchie ad arco."""
    w, pf, h, f = NIC['w'], NIC['prof'], NIC['h'], NIC['freccia']
    # tratti pieni tra le nicchie
    tagli = sorted([(x0 + c - w / 2, x0 + c + w / 2) for c in nicchie])
    a = x0
    for (b0, b1) in tagli + [(x1, x1)]:
        if b0 > a + 1e-6:
            if verso > 0: s.parete(L + '/pareti', a, z, b0, z, 0, HS, NOCE)
            else: s.parete(L + '/pareti', b0, z, a, z, 0, HS, NOCE)
        a = b1
    for j, c in enumerate(nicchie):
        cx = x0 + c; nb = 12
        zf = z - verso * pf              # fondo della nicchia
        fondo = fondi[j]
        for i in range(nb):
            u0, u1 = -w / 2 + w * i / nb, -w / 2 + w * (i + 1) / nb
            ya, yb = arco_y(u0, w, h, f), arco_y(u1, w, h, f)
            xa, xb = cx + u0, cx + u1
            # sopra l'arco: boiserie (sul filo della parete)
            if verso > 0: s.quad(L + '/pareti', [(xa, ya, z), (xb, yb, z), (xb, HS, z), (xa, HS, z)], NOCE)
            else: s.quad(L + '/pareti', [(xb, yb, z), (xa, ya, z), (xa, HS, z), (xb, HS, z)], NOCE)
            # fondo della nicchia (colore della scuderia; per la Cooper righe verdi e bianche)
            col = fondo
            if fondo == 'righe': col = VERDE if i % 2 == 0 else CREMA
            gcol = L + '/pareti/' + '%02x%02x%02x' % tuple(int(v * 255) for v in col)
            if verso > 0: s.quad(gcol, [(xa, 0, zf), (xb, 0, zf), (xb, yb, zf), (xa, ya, zf)], col)
            else: s.quad(gcol, [(xb, 0, zf), (xa, 0, zf), (xa, ya, zf), (xb, yb, zf)], col)
            # intradosso dell'arco (guarda in basso)
            p = [(xa, ya, z), (xb, yb, z), (xb, yb, zf), (xa, ya, zf)]
            s.quad(L + '/pareti/ch', p[::-1] if verso > 0 else p, NOCE_CH)
            # pavimento della nicchia (parquet)
        s.pavimento(L + '/pavimento', cx - w / 2, cx + w / 2, min(z, zf), max(z, zf), 0.0, PARQ)
        # fianchi della nicchia
        for sx, xs in [(1, cx - w / 2), (-1, cx + w / 2)]:
            ys = h
            pts = [(xs, 0, z), (xs, 0, zf), (xs, ys, zf), (xs, ys, z)]
            # la faccia guarda verso il centro della nicchia (+x per il fianco sinistro)
            nrm_ok = (sx > 0) == (verso > 0)
            s.quad(L + '/pareti/ch', pts if nrm_ok else pts[::-1], NOCE_CH)

def testata(L, x, verso, colore, varco=False, finestre=(), porta=False):
    """testata a x (verso +1 guarda +x). finestre: lista di zc (finestre ad arco 2,4 x 4,6 m, davanzale a 1 m)."""
    fw, y0, yr, ff = 2.4, 1.0, 4.4, 1.2
    zz = sorted(set([0.0, D] + ([VARCO[0], VARCO[1]] if varco else []) + [zc + d for zc in finestre for d in (-fw / 2, fw / 2)] +
                    ([PORTA['z'] - PORTA['w'] / 2, PORTA['z'] + PORTA['w'] / 2] if porta else [])))
    # suddivido le finestre in strisce per fare l'arco
    pezzi = []
    for i in range(len(zz) - 1):
        za, zb = zz[i], zz[i + 1]
        fin = [zc for zc in finestre if za >= zc - fw / 2 - 1e-6 and zb <= zc + fw / 2 + 1e-6]
        if fin:
            zc = fin[0]
            for k in range(10):
                pezzi.append((za + (zb - za) * k / 10, za + (zb - za) * (k + 1) / 10, 'fin', zc))
        else: pezzi.append((za, zb, None, None))
    def q(z0, z1, ya0, ya1, yb0, yb1, col):   # quadrilatero verticale da (z0: ya0..yb0) a (z1: ya1..yb1)
        pts = [(x, ya0, z0), (x, ya1, z1), (x, yb1, z1), (x, yb0, z0)]
        s.quad(L + '/pareti', pts[::-1] if verso > 0 else pts, col)
    for (za, zb, tipo, zc) in pezzi:
        mid = (za + zb) / 2
        if tipo == 'fin':
            ta = arco_y(za - zc, fw, yr, ff); tb = arco_y(zb - zc, fw, yr, ff)
            q(za, zb, 0, 0, y0, y0, colore)
            q(za, zb, ta, tb, HS, HS, colore)
            # spalletta (spessore del muro) sotto e sopra la finestra
            continue
        if varco and VARCO[0] - 1e-6 <= mid <= VARCO[1] + 1e-6:
            q(za, zb, VARCO[2], VARCO[2], HS, HS, colore); continue
        if porta and abs(mid - PORTA['z']) < PORTA['w'] / 2:
            q(za, zb, PORTA['h'], PORTA['h'], HS, HS, colore); continue
        q(za, zb, 0, 0, HS, HS, colore)

for k, (x0, x1) in enumerate(SALE):
    L = 'L%d' % k
    # pavimento (buco del pozzo nella sala 0)
    if k == 0:
        p = POZZO
        s.pavimento(L + '/pavimento', x0, x1, 0, p['z0'], 0.0, PARQ); s.pavimento(L + '/pavimento', x0, x1, p['z1'], D, 0.0, PARQ)
        s.pavimento(L + '/pavimento', p['x1'], x1, p['z0'], p['z1'], 0.0, PARQ); s.pavimento(L + '/pavimento', x0, p['x0'], p['z0'], p['z1'], 0.0, PARQ)
    else:
        s.pavimento(L + '/pavimento', x0, x1, 0, D, 0.0, PARQ)
    # soffitto bianco a cassettoni: lastra e travi (sotto e ai lati)
    s.pavimento(L + '/soffitto', x0, x1, 0, D, HS, BIANCO, su=False)
    tr, ht = 0.32, 0.42
    for xb in [x0 + 4.0 * i for i in range(1, int((x1 - x0) / 4.0))]:
        s.scatola(L + '/soffitto', xb - tr / 2, xb + tr / 2, HS - ht, HS, 0, D, BIANCO, facce=['giu', '+x', '-x'])
    for zb in [4.0 * i for i in range(1, int(D / 4.0))]:
        s.scatola(L + '/soffitto', x0, x1, HS - ht, HS, zb - tr / 2, zb + tr / 2, BIANCO, facce=['giu', '+z', '-z'])
    # cornicione sotto il soffitto lungo le pareti
    s.scatola(L + '/soffitto', x0, x1, HS - 0.5, HS, 0, 0.35, BIANCO, facce=['giu', '+z'])
    s.scatola(L + '/soffitto', x0, x1, HS - 0.5, HS, D - 0.35, D, BIANCO, facce=['giu', '-z'])
    # pareti lunghe con le nicchie
    parete_lunga(L, x0, x1, 0.0, 1, XN, FONDI[k][0:2])
    parete_lunga(L, x0, x1, D, -1, XN, FONDI[k][2:4])
    # zoccolo e fascia d'ottone (lungo le pareti lunghe, fuori dalle nicchie)

# testate
testata('L0', 0.0, 1, NOCE, finestre=(4.6, 19.4))
testata('L0', SALE[0][1], -1, NOCE, varco=True)
testata('L1', SALE[1][0], 1, NOCE, varco=True)
testata('L1', SALE[1][1], -1, NOCE, varco=True)
testata('L2', SALE[2][0], 1, NOCE, varco=True)
testata('L2', SALE[2][1], -1, NOCE, finestre=(4.6, 19.4))
# spessore dei varchi
for (xm, kA, kB) in [(SALE[0][1], 0, 1), (SALE[1][1], 1, 2)]:
    for (k, xa, xb) in [(kA, xm - 0.3, xm), (kB, xm, xm + 0.3)]:
        L = 'L%d' % k
        s.scatola(L + '/pareti/ch', xa, xb, 0, VARCO[2], VARCO[0] - 0.01, VARCO[0], NOCE_CH, facce=['+z'])
        s.scatola(L + '/pareti/ch', xa, xb, 0, VARCO[2], VARCO[1], VARCO[1] + 0.01, NOCE_CH, facce=['-z'])
        s.scatola(L + '/pareti/ch', xa, xb, VARCO[2], VARCO[2] + 0.01, VARCO[0], VARCO[1], NOCE_CH, facce=['giu'])

# ---------------- pedane: rotonda al centro (due gradini) e un basamento in ogni nicchia
def rotonda(nome, k, cx, cz, verso):
    L = 'L%d' % k
    s.cilindro(L + '/pedane', cx, cz, 3.9, 0.0, 0.18, n=72, colore=NOCE_CH)
    s.cilindro(L + '/pedane', cx, cz, 3.5, 0.18, 0.36, n=72, colore=NOCE)
    lx, lz = cx + verso[0] * (3.9 + 0.95), cz + verso[1] * (3.9 + 0.95)
    posti[nome] = dict(livello=k, x=cx, z=cz, y=0.0, h=0.36, r=3.5, tipo='isola', forma='cerchio', rot=0, verso=list(verso),
                       leggio=[lx, lz, math.atan2(verso[0], verso[1])], rr=3.9)

def basamento(nome, k, cx, zw, verso):
    """basamento nella nicchia: zw = filo della parete, verso = (0, ±1) verso la sala."""
    L = 'L%d' % k
    w, d, h = 6.4, 2.7, 0.32
    cz = zw - verso[1] * (NIC['prof'] - 0.15 - d / 2)
    s.scatola(L + '/pedane', cx - w / 2, cx + w / 2, 0, h, cz - d / 2, cz + d / 2, NOCE_CH, facce=['su', '+x', '-x', '+z', '-z'])
    lx = cx + 3.9; lz = zw + verso[1] * 1.1
    posti[nome] = dict(livello=k, x=cx, z=cz, y=0.0, h=h, w=w, d=d, r=3.51, tipo='parete', forma='rett', rot=math.pi / 2, verso=list(verso),
                       leggio=[lx, lz, math.atan2(verso[0], verso[1])])

AUTO_NICCHIE = [[True, True, True, False], [True, True, True, False], [True, True, True, True]]
for k, (x0, x1) in enumerate(SALE):
    rotonda('P%d_R' % k, k, x0 + 20.0, D / 2, (-1, 0))
    nomi = ['N1', 'N2', 'S1', 'S2']
    for j, (c, zw, verso) in enumerate([(XN[0], 0.0, (0, 1)), (XN[1], 0.0, (0, 1)), (XN[0], D, (0, -1)), (XN[1], D, (0, -1))]):
        if AUTO_NICCHIE[k][j]: basamento('P%d_%s' % (k, nomi[j]), k, x0 + c, zw, verso)

# ---------------- solidi (ombre): pozzo dell'ascensore, fuori dalle finestre
p = POZZO
for (x, z) in [(p['x0'], p['z0']), (p['x1'], p['z0']), (p['x0'], p['z1']), (p['x1'], p['z1'])]:
    s.solido(x - 0.06, x + 0.06, 0, HS, z - 0.06, z + 0.06, (0.4, 0.3, 0.12))
s.solido(-30, -0.02, -1, 0.0, -20, D + 20, (0.25, 0.3, 0.18))
s.solido(SALE[2][1] + 0.02, SALE[2][1] + 30, -1, 0.0, -20, D + 20, (0.25, 0.3, 0.18))

# ---------------- luci (calde, da club): lampadari, applique, luce nelle nicchie
CALDA = (1.0, 0.82, 0.58)
for k, (x0, x1) in enumerate(SALE):
    for xl in [x0 + 7.0, x0 + 20.0, x0 + 33.0]:
        s.luce((xl, HS - 1.5, D / 2), (0, -1, 0), 1.4, 1.4, 650 if abs(xl - x0 - 20) < 1 else 420, CALDA)
    for xl in [x0 + 20.0]:
        for zl in [5.5, D - 5.5]:
            s.luce((xl, HS - 0.6, zl), (0, -1, 0), 1.2, 1.2, 260, CALDA)
    # applique tra le nicchie (sulle pareti lunghe), a 3,2 m
    for xa in [x0 + 2.5, x0 + 20.0, x0 + 37.5]:
        s.luce((xa, 3.3, 0.3), (0, 0.2, 1), 0.5, 0.5, 70, CALDA)
        s.luce((xa, 3.3, D - 0.3), (0, 0.2, -1), 0.5, 0.5, 70, CALDA)
    # luce nelle nicchie (dall'alto, verso il fondo e il basamento)
    for c in XN:
        s.luce((x0 + c, NIC['h'] + 0.4, -NIC['prof'] * 0.45), (0, -1, 0.25), 4.5, 0.5, 260, (1.0, 0.9, 0.75))
        s.luce((x0 + c, NIC['h'] + 0.4, D + NIC['prof'] * 0.45), (0, -1, -0.25), 4.5, 0.5, 260, (1.0, 0.9, 0.75))

DATI = dict(dim=[SALE[-1][1], D], sale=[[a, b, 0.0, D] for a, b in SALE], livelli=[0.0] * len(SALE), soffitti=[HS] * len(SALE),
            hs=HS, varco=list(VARCO), porta=PORTA, pozzo=POZZO, nicchia=NIC, xn=XN, posti=posti)

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/lavoro/cotte_pionieri'
    campioni = int(sys.argv[2]) if len(sys.argv) > 2 else 64
    os.makedirs(out, exist_ok=True)
    json.dump(DATI, open(os.path.join(out, 'dati.json'), 'w'), indent=1)
    dims = {'pavimento': (2048, 1280), 'pareti': (2048, 2048), 'soffitto': (2048, 1280), 'pedane': (1024, 512)}
    if campioni < 64: dims = {k: (v[0] // 4, v[1] // 4) for k, v in dims.items()}
    costruisci_e_cuoci(s, out, dims, campioni=campioni, cielo=(0.62, 0.72, 0.86), forza_cielo=1.4, sole=((0.5, 0.55, 0.4), 2.5, 1.5))
    print('FINE', flush=True)
