# Museo Renault v2 (v1 + arredo cotto, luce in alta definizione): showroom parigino su due livelli (tavola_renault.png)
# Piano terra 56 x 38 m: soppalco (galleria) sul lato nord, z 0..12, a 7,8 m; doppia altezza (14,8 m) verso la vetrina sul boulevard (z = 38).
# Ascensore (cabina come la McLaren) nella parete ovest a z = 9, al piano terra e al soppalco; scala sospesa lungo la parete est.
import sys, json, math
sys.path.insert(0, '/home/claude/lavoro/v2/blender')
from lib import *

W, D = 56.0, 38.0
Y1 = 7.8          # piano del soppalco
YS = 7.5          # intradosso del soppalco
HR = 14.8         # tetto
ZG = 12.0         # bordo del soppalco
PZ = 9.0          # porta dell'ascensore (parete ovest)
PW, PH = 1.28, 2.42
VANO_R = 1.85
SCALA = dict(x0=53.0, x1=55.6, zb=27.0, zt=12.6)   # scala: in basso a z = 27, in alto a z = 12,6

BIANCO = (0.86, 0.86, 0.85)
GIALLO = (0.95, 0.76, 0.12)
PAV = (0.72, 0.72, 0.71)
NERO = (0.035, 0.035, 0.035)

s = Sala('renault')

# ---------------- pavimenti
s.pavimento('L0/pavimento', 0, W, 0, D, 0.0, PAV)
# soppalco: tolgo il buco del vano dell'ascensore (x 0..2.1, z 6.9..11.1)
s.pavimento('L1/pavimento', 2.1, W, 0, ZG, Y1, PAV)
s.pavimento('L1/pavimento', 0, 2.1, 0, 6.9, Y1, PAV)
s.pavimento('L1/pavimento', 0, 2.1, 11.1, ZG, Y1, PAV)

# ---------------- soffitti
s.pavimento('L0/soffitto', 2.1, W, 0, ZG, YS, BIANCO, su=False)
s.pavimento('L0/soffitto', 0, 2.1, 0, 6.9, YS, BIANCO, su=False)
s.pavimento('L0/soffitto', 0, 2.1, 11.1, ZG, YS, BIANCO, su=False)
s.pavimento('L0/soffitto', 0, W, ZG, D, HR, BIANCO, su=False)
s.pavimento('L1/soffitto', 0, W, 0, ZG, HR, BIANCO, su=False)
# bordo del soppalco (fascia bianca) verso la sala
s.parete('L0/pareti', 0, ZG, W, ZG, YS, Y1, BIANCO)

# ---------------- pareti
def parete_con_porta(L, x, za, zb, y0, y1, porta_z=None):
    """parete ovest (x = 0, guarda +x) da za a zb (za > zb, così la faccia guarda +x)."""
    if porta_z is None:
        s.parete(L, x, za, x, zb, y0, y1, BIANCO); return
    a, b = porta_z + PW / 2, porta_z - PW / 2
    s.parete(L, x, za, x, a, y0, y1, BIANCO)
    s.parete(L, x, b, x, zb, y0, y1, BIANCO)
    s.parete(L, x, a, x, b, y0 + PH, y1, BIANCO)

# ovest: piano terra (sotto il soppalco con la porta) e doppia altezza; soppalco con la porta
parete_con_porta('L0/pareti', 0, ZG, 0, 0, YS, PZ)
s.parete('L0/pareti', 0, D, 0, ZG, 0, HR, BIANCO)
parete_con_porta('L1/pareti', 0, ZG, 0, Y1, HR, PZ)
# nord (z = 0, guarda +z): piano terra e soppalco
s.parete('L0/pareti', 0, 0, W, 0, 0, YS, BIANCO)
s.parete('L1/pareti', 0, 0, W, 0, Y1, HR, BIANCO)
# est (x = W, guarda -x)
s.parete('L0/pareti', W, 0, W, ZG, 0, YS, BIANCO)
s.parete('L0/pareti', W, ZG, W, D, 0, HR, BIANCO)
s.parete('L1/pareti', W, 0, W, ZG, Y1, HR, BIANCO)
# vetrina (z = D): zoccolo basso e architrave; il vetro è dal vivo
s.parete('L0/pareti', W, D, 0, D, 0, 0.12, (0.25, 0.25, 0.25))
s.parete('L0/pareti', W, D, 0, D, HR - 0.5, HR, BIANCO)

# la colonna gialla «RENAULT F1 · Musée privé» (come nella tavola, accanto all'ingresso): un setto giallo libero
TOT = dict(x0=7.0, x1=9.6, z0=13.6, z1=14.3, y1=7.0)
s.scatola('L0/pareti/giallo', TOT['x0'], TOT['x1'], 0, TOT['y1'], TOT['z0'], TOT['z1'], GIALLO, facce=['+x', '-x', '+z', '-z', 'su'])

# ---------------- pedane (nere, basse)
posti = {}
def pedana_rett(nome, L, cx, cz, rot, verso, y):
    w, d, h = 6.4, 2.9, 0.3
    if abs(math.sin(rot)) > 0.5:   # lunga lungo x
        x0, x1, z0, z1 = cx - w / 2, cx + w / 2, cz - d / 2, cz + d / 2
    else:
        x0, x1, z0, z1 = cx - d / 2, cx + d / 2, cz - w / 2, cz + w / 2
    s.scatola(L + '/pedane', x0, x1, y, y + h, z0, z1, NERO, facce=['su', '+x', '-x', '+z', '-z'])
    tg = (verso[1], -verso[0])
    lx = cx + verso[0] * (d / 2 + 0.85) + tg[0] * (w / 2 - 0.7)
    lz = cz + verso[1] * (d / 2 + 0.85) + tg[1] * (w / 2 - 0.7)
    posti[nome] = dict(livello=int(L[1]), x=cx, z=cz, y=y, h=h, w=w, d=d, r=3.51, tipo='parete', forma='rett', rot=rot, verso=list(verso),
                       leggio=[lx, lz, math.atan2(verso[0], verso[1])])

def isola(nome, L, cx, cz, y, verso=(0, -1)):
    r, h = 3.6, 0.32
    s.cilindro(L + '/pedane', cx, cz, r, y, y + h, n=64, colore=NERO)
    lx, lz = cx + verso[0] * (r + 0.85), cz + verso[1] * (r + 0.85)
    posti[nome] = dict(livello=int(L[1]), x=cx, z=cz, y=y, h=h, r=r, tipo='isola', forma='cerchio', rot=0, verso=list(verso),
                       leggio=[lx, lz, math.atan2(verso[0], verso[1])])

PI2 = math.pi / 2
for i, cx in enumerate([6.2, 17.6, 29.0, 40.4, 51.8]):
    pedana_rett('T%d' % (i + 1), 'L0', cx, 1.45, PI2, (0, 1), 0.0)
for i, cz in enumerate([19.5, 31.0]):
    pedana_rett('T%d' % (i + 6), 'L0', 1.45, cz, 0.0, (1, 0), 0.0)
isola('TI1', 'L0', 21.0, 25.0, 0.0)
isola('TI2', 'L0', 35.0, 25.0, 0.0)
for i, cx in enumerate([9.0, 22.0, 35.0, 48.0]):
    pedana_rett('S%d' % (i + 1), 'L1', cx, 1.45, PI2, (0, 1), Y1)

# ---------------- solidi che fanno ombra ma sono dal vivo (scala, telaio della vetrina, dietro la porta, fuori)
sc = SCALA
n = 44
for k in range(n):   # gradini della scala sospesa
    z1 = sc['zb'] - (sc['zb'] - sc['zt']) * k / n; z0 = z1 - (sc['zb'] - sc['zt']) / n
    y = Y1 * (k + 1) / n
    s.solido(sc['x0'], sc['x1'], y - 0.06, y, z0, z1, (0.06, 0.06, 0.06))
for x in [k * 56 / 14 for k in range(1, 14)]:   # montanti della vetrina
    s.solido(x - 0.05, x + 0.05, 0, HR, D - 0.08, D + 0.08, (0.2, 0.2, 0.2))
s.solido(-3.0, -0.02, 0, HR, 0, ZG, (0.05, 0.05, 0.05))                      # dietro le porte dell'ascensore
s.solido(-40, 100, -0.3, -0.02, D, D + 60, (0.32, 0.32, 0.33))               # marciapiede e strada
s.solido(-40, 100, 0, 22, D + 34, D + 36, (0.78, 0.72, 0.6))                 # palazzi di fronte (pietra chiara)

# ---------------- luci
# sotto il soppalco: pannelli quadrati a soffitto
for x in [4 + 6.8 * k for k in range(8)]:
    for z in [3.5, 9.0]:
        s.luce((x, YS - 0.02, z), (0, -1, 0), 1.2, 1.2, 260)
# doppia altezza: binari di faretti sotto il tetto
for x in [5 + 7.7 * k for k in range(7)]:
    for z in [16.0, 22.5, 29.0, 35.0]:
        s.luce((x, HR - 0.05, z), (0, -1, 0), 2.4, 2.4, 900)
# soppalco: file di luci
for x in [5 + 7.7 * k for k in range(7)]:
    for z in [3.0, 8.5]:
        s.luce((x, HR - 0.05, z), (0, -1, 0), 2.0, 2.0, 650)
# luce radente sulle pareti delle foto (piano terra nord, soppalco nord, ovest)
for x in [6.2, 17.6, 29.0, 40.4, 51.8]:
    s.luce((x, YS - 0.1, 2.2), (0, -1, 0.35), 4.0, 0.4, 180)
for x in [9.0, 22.0, 35.0, 48.0]:
    s.luce((x, HR - 0.2, 2.5), (0, -1, 0.3), 4.0, 0.4, 260)

DATI = dict(
    dim=[W, D], livelli=[0.0, Y1], soffitti=[YS, HR], hr=HR, zg=ZG, porta=dict(x=0.0, z=PZ, lati=[1, 0], w=PW, h=PH), vano_r=VANO_R,
    scala=SCALA, totem=TOT, posti=posti)

if __name__ == '__main__':
    import arredo_renault as AR
    out = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/lavoro/v2/renault'
    os.makedirs(out, exist_ok=True)
    campioni = int(sys.argv[2]) if len(sys.argv) > 2 else 128
    OST = {}
    def arredo():
        pz, ost = AR.costruisci(DATI); OST.update(ost); return pz
    dims = {'pavimento': (2048, 1536), 'pareti': (2048, 2048), 'soffitto': (1024, 1024), 'pedane': (1024, 1024),
            'L1/pavimento': (2048, 512), 'L1/pareti': (2048, 1024), 'L1/soffitto': (1024, 512), 'L1/pedane': (1024, 512)}
    dim_arr = {'L0': (2048, 2048), 'L1': (2048, 1024)}
    if campioni < 64:
        dims = {k: (v[0] // 4, v[1] // 4) for k, v in dims.items()}; dim_arr = {k: (v[0] // 4, v[1] // 4) for k, v in dim_arr.items()}
    def salva_dati():
        DATI['ostacoli'] = {k: [[round(a, 3) for a in o] for o in v] for k, v in OST.items()}
        json.dump(DATI, open(os.path.join(out, 'dati.json'), 'w'), indent=1)
    costruisci_e_cuoci(s, out, dims, campioni=campioni, cielo=(0.62, 0.72, 0.86), forza_cielo=1.6,
                       sole=((-0.35, 0.62, 0.70), 3.5, 1.5), arredo=lambda: (arredo(), salva_dati())[0], dim_arredo=dim_arr)
    print('FINE', flush=True)
