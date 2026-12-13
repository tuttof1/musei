# Museo delle vincitrici senza titolo v3 (v2 + arredo cotto, luce in alta definizione; prima v1 (tavola_vincitrici_senza_titolo.png): 4 piani attorno a un atrio a tutta altezza
# con lucernario e ascensore cilindrico di vetro al centro. Un colore per piano: PT giallo ('50-'70), P1 rosso (1977-2005),
# P2 blu (2006-2011), P3 verde (2012-2024). Pianta 56 x 44 m, atrio 14 x 14 m, piano ogni 7,4 m, soffitto a 7,0 m.
import sys, json, math
sys.path.insert(0, '/home/claude/lavoro/v2/blender')
from lib import *

W, D = 56.0, 44.0
AX0, AX1, AZ0, AZ1 = 21.0, 35.0, 15.0, 29.0      # atrio
PASSO, HP = 7.4, 7.0                              # altezza di piano e altezza libera
N = 4
YL = [PASSO * k for k in range(N)]
TETTO = YL[-1] + HP
CX, CZ = 28.0, 22.0                               # ascensore di vetro
CAB_R = 1.75
PONTE = dict(x0=26.8, x1=29.2, z0=CZ + CAB_R - 0.05, z1=AZ1)   # passerella dal lato sud dell'atrio alla cabina
COLORI = [(0.93, 0.74, 0.16), (0.74, 0.14, 0.16), (0.14, 0.36, 0.68), (0.20, 0.52, 0.31)]
BIANCO = (0.88, 0.88, 0.87)
PAV = (0.62, 0.62, 0.60)        # v3: cemento lucido chiaro (albedo per i rimbalzi; prima parquet)
NERO = (0.06, 0.06, 0.06)
FIN = dict(z0=6.0, z1=38.0)     # finestre sulla parete est (fascia alta)
PARETE_COL = dict(x0=23.7, x1=32.3)   # parete colorata dell'epoca, sulla parete nord

s = Sala('vincitrici')

def pav_meno_atrio(g, y, su=True, buco=True, ponte=False):
    if not buco:
        s.pavimento(g, 0, W, 0, D, y, PAV if su else BIANCO, su=su); return
    c = PAV if su else BIANCO
    s.pavimento(g, 0, W, 0, AZ0, y, c, su=su)
    s.pavimento(g, 0, W, AZ1, D, y, c, su=su)
    s.pavimento(g, 0, AX0, AZ0, AZ1, y, c, su=su)
    s.pavimento(g, AX1, W, AZ0, AZ1, y, c, su=su)
    if ponte: s.pavimento(g, PONTE['x0'], PONTE['x1'], PONTE['z0'], PONTE['z1'], y, c, su=su)

for k in range(N):
    L = 'L%d' % k; y = YL[k]; yc = y + HP
    pav_meno_atrio(L + '/pavimento', y, buco=(k > 0), ponte=(k > 0))
    pav_meno_atrio(L + '/soffitto', yc, su=False, buco=True, ponte=(k < N - 1))
    if k == N - 1:   # ultimo piano: sopra l'atrio il lucernario (vetro dal vivo): nella cottura è aperto
        pass
    # bordo della soletta verso l'atrio (fascia bianca) per i piani 1..3
    if k > 0:
        y0 = y - (PASSO - HP)
        s.parete(L + '/pareti', AX0, AZ0, AX1, AZ0, y0, y, BIANCO)   # lato nord dell'atrio, guarda +z (verso l'atrio)... vista da dentro l'atrio
        s.parete(L + '/pareti', AX1, AZ1, AX0, AZ1, y0, y, BIANCO)
        s.parete(L + '/pareti', AX1, AZ0, AX1, AZ1, y0, y, BIANCO)
        s.parete(L + '/pareti', AX0, AZ1, AX0, AZ0, y0, y, BIANCO)
    # pareti perimetrali
    col = COLORI[k]
    s.parete(L + '/pareti', 0, 0, PARETE_COL['x0'], 0, y, yc, BIANCO)                      # nord, guarda +z
    s.parete(L + '/pareti/epoca', PARETE_COL['x0'], 0, PARETE_COL['x1'], 0, y, yc, col)     # parete colorata
    s.parete(L + '/pareti', PARETE_COL['x1'], 0, W, 0, y, yc, BIANCO)
    s.parete(L + '/pareti', W, D, 0, D, y, yc, BIANCO)                                     # sud, guarda -z
    s.parete(L + '/pareti', 0, D, 0, 0, y, yc, BIANCO)                                     # ovest, guarda +x
    # est con la fascia di finestre (vetro e montanti dal vivo)
    yf0, yf1 = y + 0.9, y + 6.3
    s.parete(L + '/pareti', W, 0, W, FIN['z0'], y, yc, BIANCO)
    s.parete(L + '/pareti', W, FIN['z1'], W, D, y, yc, BIANCO)
    s.parete(L + '/pareti', W, FIN['z0'], W, FIN['z1'], y, yf0, BIANCO)
    s.parete(L + '/pareti', W, FIN['z0'], W, FIN['z1'], yf1, yc, BIANCO)
    # colonne tonde agli angoli dell'atrio
    for (x, z) in [(AX0, AZ0), (AX1, AZ0), (AX0, AZ1), (AX1, AZ1)]:
        s.cilindro(L + '/pareti/colonne', x, z, 0.45, y, yc, n=20, colore=(0.82, 0.82, 0.81), tappo=False)

# piano terra: il totem bianco «Private F1 Heritage Museum» (come nella tavola) e il bancone
TOT = dict(x0=36.2, x1=36.8, z0=17.0, z1=25.0, y1=5.8)
s.scatola('L0/pareti', TOT['x0'], TOT['x1'], 0, TOT['y1'], TOT['z0'], TOT['z1'], BIANCO, facce=['+x', '-x', '+z', '-z', 'su'])

# ---------------- pedane e isole
posti = {}
def pedana_rett(nome, k, cx, cz, rot, verso):
    w, d, h = 6.4, 2.9, 0.3; y = YL[k]; L = 'L%d' % k
    if abs(math.sin(rot)) > 0.5: x0, x1, z0, z1 = cx - w / 2, cx + w / 2, cz - d / 2, cz + d / 2
    else: x0, x1, z0, z1 = cx - d / 2, cx + d / 2, cz - w / 2, cz + w / 2
    s.scatola(L + '/pedane', x0, x1, y, y + h, z0, z1, NERO, facce=['su', '+x', '-x', '+z', '-z'])
    tg = (verso[1], -verso[0])
    lx = cx + verso[0] * (d / 2 + 0.85) + tg[0] * (w / 2 - 0.7); lz = cz + verso[1] * (d / 2 + 0.85) + tg[1] * (w / 2 - 0.7)
    posti[nome] = dict(livello=k, x=cx, z=cz, y=y, h=h, w=w, d=d, tipo='parete', forma='rett', rot=rot, verso=list(verso), leggio=[lx, lz, math.atan2(verso[0], verso[1])])

def isola(nome, k, cx, cz, verso):
    r, h = 3.6, 0.32; y = YL[k]; L = 'L%d' % k
    s.cilindro(L + '/pedane', cx, cz, r, y, y + h, n=64, colore=NERO)
    lx, lz = cx + verso[0] * (r + 0.85), cz + verso[1] * (r + 0.85)
    posti[nome] = dict(livello=k, x=cx, z=cz, y=y, h=h, r=r, tipo='isola', forma='cerchio', rot=0, verso=list(verso), leggio=[lx, lz, math.atan2(verso[0], verso[1])])

PI2 = math.pi / 2
NORD = [8.5, 20.5, 35.5, 47.5]
def nord(k, i, nome): pedana_rett(nome, k, NORD[i], 1.45, PI2, (0, 1))
def sud(k, i, nome): pedana_rett(nome, k, NORD[i], D - 1.45, PI2, (0, -1))
def est(k, i, nome): pedana_rett(nome, k, W - 1.45, [16.0, 28.0][i], 0.0, (-1, 0))
def ovest(k, i, nome): pedana_rett(nome, k, 1.45, [16.0, 28.0][i], 0.0, (1, 0))
ISOLE = {'NO': (12.0, 12.0, (1, 0)), 'SO': (12.0, 32.0, (1, 0)), 'NE': (44.0, 12.0, (-1, 0)), 'SE': (44.0, 32.0, (-1, 0))}
def isl(k, dove, nome): x, z, v = ISOLE[dove]; isola(nome, k, x, z, v)

# PT · anni '50-'70
nord(0, 0, 'P0N1'); nord(0, 1, 'P0N2'); nord(0, 2, 'P0N3'); nord(0, 3, 'P0N4')
est(0, 0, 'P0E1'); est(0, 1, 'P0E2')
sud(0, 3, 'P0S4'); sud(0, 2, 'P0S3'); sud(0, 1, 'P0S2')
isl(0, 'SO', 'P0I1')
# P1 · 1977-2005
nord(1, 0, 'P1N1'); nord(1, 1, 'P1N2'); nord(1, 2, 'P1N3'); nord(1, 3, 'P1N4')
sud(1, 3, 'P1S4'); sud(1, 2, 'P1S3')
# P2 · 2006-2011
nord(2, 0, 'P2N1'); nord(2, 1, 'P2N2'); nord(2, 2, 'P2N3'); nord(2, 3, 'P2N4')
sud(2, 3, 'P2S4'); sud(2, 2, 'P2S3'); sud(2, 1, 'P2S2')
isl(2, 'NO', 'P2I1'); isl(2, 'NE', 'P2I2'); isl(2, 'SE', 'P2I3')
# P3 · 2012-2024
nord(3, 0, 'P3N1'); nord(3, 1, 'P3N2'); nord(3, 2, 'P3N3'); nord(3, 3, 'P3N4')
sud(3, 3, 'P3S4')
isl(3, 'NO', 'P3I1'); isl(3, 'NE', 'P3I2'); isl(3, 'SE', 'P3I3')

# ---------------- solidi (ombre)
s.solido(W + 10, W + 60, -0.3, -0.02, -40, D + 40, (0.30, 0.42, 0.22))   # prato a est
for i in range(9):   # alberi davanti alle finestre (masse verdi)
    z = 2 + i * 5.2
    s.solido(W + 9, W + 15, 4, 16 + (i % 3) * 3, z - 2.4, z + 2.4, (0.18, 0.32, 0.14))
for k in range(N):   # montanti delle finestre
    for z in [FIN['z0'] + i * 4.0 for i in range(9)]:
        s.solido(W - 0.12, W + 0.02, YL[k] + 0.9, YL[k] + 6.3, z - 0.06, z + 0.06, (0.3, 0.3, 0.3))
# ascensore: anelli e montanti d'acciaio del cilindro (dal vivo; qui solo per le ombre)
for a in range(8):
    t = a * math.pi / 4
    x, z = CX + (CAB_R + 0.1) * math.cos(t), CZ + (CAB_R + 0.1) * math.sin(t)
    s.solido(x - 0.05, x + 0.05, 0, TETTO, z - 0.05, z + 0.05, (0.4, 0.4, 0.4))

# ---------------- luci
for k in range(N):
    y = YL[k] + HP - 0.05
    for x in [5 + 7.6 * i for i in range(7)]:
        for z in [4.5, 10.5, 33.5, 39.5]:
            s.luce((x, y, z), (0, -1, 0), 1.8, 1.8, 420)
    for x in [5.5, 11.5, 44.5, 50.5]:
        for z in [17.0, 22.0, 27.0]:
            s.luce((x, y, z), (0, -1, 0), 1.8, 1.8, 420)
    # luce radente sulla parete nord (foto, parete colorata) e sud
    for x in NORD + [28.0]:
        s.luce((x, y - 0.1, 2.4), (0, -1, 0.35), 4.0, 0.4, 220)
        s.luce((x, y - 0.1, D - 2.4), (0, -1, -0.35), 4.0, 0.4, 220)

DATI = dict(dim=[W, D], atrio=[AX0, AX1, AZ0, AZ1], passo=PASSO, hp=HP, livelli=YL, tetto=TETTO, cabina=dict(x=CX, z=CZ, r=CAB_R),
            ponte=PONTE, finestre=FIN, parete_col=PARETE_COL, colori=[hexcol(c) for c in COLORI], totem=TOT, posti=posti)

if __name__ == '__main__':
    import arredo_vincitrici as AV
    out = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/lavoro/v2/vincitrici'
    os.makedirs(out, exist_ok=True)
    campioni = int(sys.argv[2]) if len(sys.argv) > 2 else 128
    dims = {'pavimento': (2048, 2048), 'pareti': (2048, 1024), 'soffitto': (1024, 1024), 'pedane': (1024, 512)}
    dim_arr = {'L%d' % k: (2048, 1024) for k in range(N)}
    if campioni < 64:
        dims = {k: (v[0] // 4, v[1] // 4) for k, v in dims.items()}; dim_arr = {k: (v[0] // 4, v[1] // 4) for k, v in dim_arr.items()}
    solo = sys.argv[3].split(',') if len(sys.argv) > 3 else None
    OST = {}
    def arredo():
        pz, ost = AV.costruisci(DATI); OST.update(ost)
        DATI['ostacoli'] = {k: [[round(a, 3) for a in o] for o in v] for k, v in OST.items()}
        json.dump(DATI, open(os.path.join(out, 'dati.json'), 'w'), indent=1)
        return pz
    costruisci_e_cuoci(s, out, dims, solo=solo, campioni=campioni, cielo=(0.62, 0.72, 0.86), forza_cielo=1.6, sole=((0.45, 0.75, 0.48), 3.0, 1.5),
                       arredo=arredo, dim_arredo=dim_arr)
    print('FINE', flush=True)
