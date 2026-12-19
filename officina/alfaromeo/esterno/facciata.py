# Museo Alfa Romeo — esterno per la piazza (alfaromeo-esterno-v1).
# Metri. Origine a terra al centro della porta (x=0, y=0, z=0). La facciata guarda verso +Z.
# Dalla tavola 1 di Luca: 30 m di larghezza, corpo centrale alto 9,8 m, ali 7,75 m,
# crema e rosso, vetrine con le vetture, portale rosso al centro, scritta e logo 1950.
import numpy as np, trimesh, json, math, os
from PIL import Image
from trimesh.visual.material import PBRMaterial
from trimesh.visual import TextureVisuals
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from shapely.geometry import Polygon
from shapely.ops import unary_union

TEX = '/home/claude/lavoro/esterno/tex/'
OUT = '/home/claude/lavoro/esterno/out/'
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- materiali
def img(n): return Image.open(TEX + n)
MAT = {
    'facciata': dict(baseColorTexture=img('facciata.jpg'), emissiveTexture=img('facciata_luce.jpg'), emissiveFactor=[1, 1, 1], roughnessFactor=0.82, metallicFactor=0.0),
    'crema':    dict(baseColorTexture=img('crema_tile.jpg'), roughnessFactor=0.8, metallicFactor=0.0),
    'rosso':    dict(baseColorFactor=[0.26, 0.012, 0.016, 1], roughnessFactor=0.38, metallicFactor=0.0),
    'lettere':  dict(baseColorFactor=[0.20, 0.008, 0.012, 1], roughnessFactor=0.35, metallicFactor=0.1),
    'ottone':   dict(baseColorFactor=[0.72, 0.53, 0.25, 1], roughnessFactor=0.3, metallicFactor=0.5),
    'infissi':  dict(baseColorFactor=[0.035, 0.035, 0.037, 1], roughnessFactor=0.4, metallicFactor=0.3),
    'vetro':    dict(baseColorFactor=[0.55, 0.62, 0.64, 0.16], roughnessFactor=0.04, metallicFactor=0.0, alphaMode='BLEND'),
    'unlit_vetrine': dict(baseColorTexture=img('vetrine.jpg'), roughnessFactor=1.0, metallicFactor=0.0),
    'logo':     dict(baseColorTexture=img('logo_1950.png'), roughnessFactor=0.35, metallicFactor=0.0, alphaMode='MASK', alphaCutoff=0.5),
    'tetto':    dict(baseColorFactor=[0.42, 0.43, 0.44, 1], roughnessFactor=0.9, metallicFactor=0.0),
    'pavimento': dict(baseColorTexture=img('pavimento.jpg'), roughnessFactor=0.75, metallicFactor=0.0),
    'siepe':    dict(baseColorTexture=img('siepe.jpg'), roughnessFactor=0.95, metallicFactor=0.0),
    'luce':     dict(baseColorFactor=[1.0, 0.86, 0.6, 1], emissiveFactor=[1.0, 0.82, 0.52], roughnessFactor=0.5, metallicFactor=0.0),
    'insegna':  dict(baseColorTexture=img('crema_tile.jpg'), emissiveFactor=[0.55, 0.47, 0.34], roughnessFactor=0.7, metallicFactor=0.0),
    'pietra_scura': dict(baseColorTexture=img('crema_tile.jpg'), baseColorFactor=[0.78, 0.76, 0.72, 1], roughnessFactor=0.7, metallicFactor=0.0),
}
G = {k: dict(v=[], uv=[], f=[], n=[]) for k in MAT}

def add(mat, verts, uvs, faces, normals):
    g = G[mat]; o = len(g['v'])
    g['v'] += list(map(list, verts)); g['uv'] += list(map(list, uvs)); g['n'] += list(map(list, normals))
    g['f'] += [[a + o, b + o, c + o] for a, b, c in faces]

def quad(mat, p0, p1, p2, p3, uv=None, n=None):
    """quadrilatero p0-p1-p2-p3 in senso antiorario visto dal lato della normale"""
    P = np.array([p0, p1, p2, p3], float)
    if n is None:
        n = np.cross(P[1] - P[0], P[3] - P[0]); n = n / (np.linalg.norm(n) + 1e-12)
    if uv is None: uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    add(mat, P, uv, [(0, 1, 2), (0, 2, 3)], [n] * 4)

def uv_mondo(P, n, scala):
    n = np.abs(n)
    if n[1] > 0.7: return [(p[0] / scala, p[2] / scala) for p in P]
    if n[0] > 0.7: return [(p[2] / scala, p[1] / scala) for p in P]
    return [(p[0] / scala, p[1] / scala) for p in P]

def uv_facciata(P):
    return [((p[0] + 15) / 30.0, p[1] / 10.0) for p in P]

def box(mat, x0, x1, y0, y1, z0, z1, scala=2.0, facce='xXyYzZ', fronte=None):
    """parallelepipedo; facce: x- X+ y- Y+ z- Z+; fronte = materiale+uv «facciata» per la faccia +Z"""
    F = {
        'x': ([x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0], (-1, 0, 0)),
        'X': ([x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1], (1, 0, 0)),
        'y': ([x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1], (0, -1, 0)),
        'Y': ([x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0], (0, 1, 0)),
        'z': ([x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0], (0, 0, -1)),
        'Z': ([x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1], (0, 0, 1)),
    }
    for k in facce:
        *P, n = F[k]
        m = mat
        if k == 'Z' and fronte:
            quad(fronte, *P, uv=uv_facciata(P), n=n); continue
        if MAT[m].get('baseColorTexture') is not None:
            quad(m, *P, uv=uv_mondo(P, np.array(n), scala), n=n)
        else:
            quad(m, *P, n=n)

def cilindro(mat, cx, cz, y0, y1, r, seg=16, top=True):
    for i in range(seg):
        a0, a1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
        p = lambda a, y: [cx + r * math.sin(a), y, cz + r * math.cos(a)]
        n0 = [math.sin(a0), 0, math.cos(a0)]; n1 = [math.sin(a1), 0, math.cos(a1)]
        add(mat, [p(a0, y0), p(a1, y0), p(a1, y1), p(a0, y1)], [(i / seg, 0), ((i + 1) / seg, 0), ((i + 1) / seg, 1), (i / seg, 1)],
            [(0, 1, 2), (0, 2, 3)], [n0, n1, n1, n0])
        if top:
            add(mat, [[cx, y1, cz], p(a0, y1), p(a1, y1)], [(0.5, 0.5)] * 3, [(0, 1, 2)], [[0, 1, 0]] * 3)

def sfera(mat, cx, cy, cz, r, seg=14, anelli=9):
    o = len(G[mat]['v']); V, UV, N, Fc = [], [], [], []
    for j in range(anelli + 1):
        t = math.pi * j / anelli
        for i in range(seg + 1):
            p = 2 * math.pi * i / seg
            n = [math.sin(t) * math.sin(p), math.cos(t), math.sin(t) * math.cos(p)]
            V.append([cx + r * n[0], cy + r * n[1], cz + r * n[2]]); N.append(n); UV.append((i / seg * 2, j / anelli))
    for j in range(anelli):
        for i in range(seg):
            a = j * (seg + 1) + i; b = a + seg + 1
            Fc += [(a, b, a + 1), (a + 1, b, b + 1)]
    add(mat, V, UV, Fc, N)

def disco(mat, cx, cy, z, r, seg=48):
    V = [[cx, cy, z]] + [[cx + r * math.cos(2 * math.pi * i / seg), cy + r * math.sin(2 * math.pi * i / seg), z] for i in range(seg)]
    UV = [(0.5, 0.5)] + [(0.5 + 0.5 * math.cos(2 * math.pi * i / seg), 0.5 + 0.5 * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
    add(mat, V, UV, [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)], [[0, 0, 1]] * (seg + 1))

def anello(mat, cx, cy, z0, z1, r0, r1, seg=48):
    for i in range(seg):
        a0, a1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
        c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
        quad(mat, [cx + r0 * c0, cy + r0 * s0, z1], [cx + r1 * c0, cy + r1 * s0, z1], [cx + r1 * c1, cy + r1 * s1, z1], [cx + r0 * c1, cy + r0 * s1, z1], n=[0, 0, 1])
        quad(mat, [cx + r1 * c0, cy + r1 * s0, z0], [cx + r1 * c1, cy + r1 * s1, z0], [cx + r1 * c1, cy + r1 * s1, z1], [cx + r1 * c0, cy + r1 * s0, z1])

# ================================================================= QUOTE
L = 15.0          # mezza larghezza
D = 20.0          # profondità dell'edificio (verso -Z)
HA = 7.75         # altezza delle ali (con cornice)
HC = 9.8          # altezza del corpo centrale
XC = 5.0          # mezza larghezza del corpo centrale
ZC = 0.6          # sporgenza del corpo centrale
VX0, VX1 = 6.2, 13.8   # vetrine: da |x|=6,2 a 13,8
VY0, VY1 = 0.75, 5.5
VZ = -0.28        # piano del vetro (arretrato)
VP = 3.2          # profondità della vetrina
PX = 2.9          # portale rosso: mezza larghezza esterna
PXi = 2.15        # mezza larghezza interna (vano porta)
PY = 5.5          # altezza del portale
PYi = 4.6         # altezza del vano
PZ = 1.2          # sporgenza del portale
GR = 0.2          # quota del pianerottolo davanti alla porta

# ================================================================= ALI (sinistra e destra)
for s in (-1, 1):
    xa, xb = (s * XC, s * L) if s > 0 else (s * L, s * XC)
    lo, hi = min(xa, xb), max(xa, xb)
    v0, v1 = (VX0, VX1) if s > 0 else (-VX1, -VX0)
    # fronte (z=0) intorno alla vetrina, con l'uv della facciata
    for (a, b, c, d) in ((lo, v0, 0, HA - 0.45), (v1, hi, 0, HA - 0.45), (v0, v1, 0, VY0), (v0, v1, VY1, HA - 0.45)):
        if b - a < 1e-3: continue
        P = [[a, c, 0], [b, c, 0], [b, d, 0], [a, d, 0]]
        quad('facciata', *P, uv=uv_facciata(P), n=[0, 0, 1])
    # spalle della vetrina (sguinci) in pietra
    box('crema', v0 - 0.0, v1, VY0 - 0.001, VY0, VZ, 0, facce='Y')           # davanzale
    box('crema', v0, v1, VY1, VY1 + 0.001, VZ, 0, facce='y')                # cielino
    box('crema', v0 - 0.001, v0, VY0, VY1, VZ, 0, facce='X')
    box('crema', v1, v1 + 0.001, VY0, VY1, VZ, 0, facce='x')
    # pilastri angolari in rilievo
    for px in ((lo, lo + 1.1) if s < 0 else (hi - 1.1, hi)), ((hi - 0.9, hi) if s < 0 else (lo, lo + 0.9)):
        box('crema', px[0], px[1], 0, HA - 1.7, 0, 0.14, facce='xXYZ', fronte='facciata')
    # fascia rossa (sopra le vetrine) e cornice crema in alto
    box('rosso', lo, hi, HA - 1.7, HA - 1.2, 0, 0.12, facce='xXyYZ')
    box('crema', lo, hi, HA - 0.45, HA, 0, 0.32, facce='xXyYZ')
    box('crema', lo, hi, HA - 0.62, HA - 0.45, 0, 0.16, facce='yZ')
    # zoccolo sporgente
    box('pietra_scura', lo, hi, 0, 0.42, 0, 0.1, facce='xXYZ')
    # lati e retro dell'ala
    if s < 0: box('crema', -L, -L + 0.001, 0, HA - 0.45, -D, 0, facce='x')
    else: box('crema', L - 0.001, L, 0, HA - 0.45, -D, 0, facce='X')
    box('rosso', (-L - 0.12) if s < 0 else L, (-L) if s < 0 else (L + 0.12), HA - 1.7, HA - 1.2, -D, 0, facce='xXyY')
    box('crema', (-L - 0.32) if s < 0 else L, (-L) if s < 0 else (L + 0.32), HA - 0.45, HA, -D, 0.32, facce='xXyYzZ')
    box('tetto', lo, hi, HA - 0.05, HA - 0.04, -D, 0, facce='Y')
    # ---------------------------------------------- vetrina: vetro, telaio, interno illuminato
    quad('vetro', [v0, VY0, VZ], [v1, VY0, VZ], [v1, VY1, VZ], [v0, VY1, VZ], n=[0, 0, 1])
    t = 0.09
    box('infissi', v0, v1, VY0, VY0 + t, VZ - 0.04, VZ + 0.04)
    box('infissi', v0, v1, VY1 - t, VY1, VZ - 0.04, VZ + 0.04)
    for xm in np.linspace(v0, v1, 4):
        box('infissi', xm - t / 2, xm + t / 2, VY0, VY1, VZ - 0.04, VZ + 0.04)
    box('infissi', v0, v1, VY1 - 0.75 - t / 2, VY1 - 0.75 + t / 2, VZ - 0.04, VZ + 0.04)   # traverso del sopraluce
    zb = VZ - VP
    # atlante: fondo sx (0,0.5)-(0.5,1), fondo dx (0.5,0.5)-(1,1), pavimento (0,0.25)-(0.25,0.5), soffitto (0.25,0.25)-(0.5,0.5), fianchi (0,0)-(0.25,0.25)
    fu = (0.0, 0.5) if s < 0 else (0.5, 1.0)
    quad('unlit_vetrine', [v0, VY0, zb], [v1, VY0, zb], [v1, VY1, zb], [v0, VY1, zb], uv=[(fu[0], 0.5), (fu[1], 0.5), (fu[1], 1.0), (fu[0], 1.0)], n=[0, 0, 1])
    quad('unlit_vetrine', [v0, VY0, VZ], [v1, VY0, VZ], [v1, VY0, zb], [v0, VY0, zb], uv=[(0, 0.25), (0.25, 0.25), (0.25, 0.5), (0, 0.5)], n=[0, 1, 0])
    quad('unlit_vetrine', [v0, VY1, zb], [v1, VY1, zb], [v1, VY1, VZ], [v0, VY1, VZ], uv=[(0.25, 0.25), (0.5, 0.25), (0.5, 0.5), (0.25, 0.5)], n=[0, -1, 0])
    quad('unlit_vetrine', [v0, VY0, VZ], [v0, VY0, zb], [v0, VY1, zb], [v0, VY1, VZ], uv=[(0, 0), (0.25, 0), (0.25, 0.25), (0, 0.25)], n=[1, 0, 0])
    quad('unlit_vetrine', [v1, VY0, zb], [v1, VY0, VZ], [v1, VY1, VZ], [v1, VY1, zb], uv=[(0, 0), (0.25, 0), (0.25, 0.25), (0, 0.25)], n=[-1, 0, 0])
    # pedane basse per le due vetture (ottone + nero)
    for k in (0.27, 0.73):
        cx = v0 + (v1 - v0) * k; cz = VZ - VP * 0.52
        cilindro('infissi', cx, cz, VY0, VY0 + 0.08, 1.85, seg=32)
        cilindro('ottone', cx, cz, VY0 + 0.08, VY0 + 0.1, 1.9, seg=32, top=False)
    # siepe bassa davanti (regola della piazza: davanti solo siepi basse)
    box('siepe', lo + 0.4, hi - 0.4, 0, 0.55, 0.35, 1.15, scala=1.0, facce='xXYZ')
    # luci a terra (faretti) davanti ai pilastri e al centro dei muri
    for lx in ((-14.4, -9.9, -5.6) if s < 0 else (5.6, 9.9, 14.4)):
        box('infissi', lx - 0.12, lx + 0.12, 0, 0.12, 0.18, 0.34)
        box('luce', lx - 0.08, lx + 0.08, 0.121, 0.125, 0.22, 0.30, facce='Y')

# ================================================================= CORPO CENTRALE
# fronte del corpo centrale (z=ZC) intorno al portale
for (a, b, c, d) in ((-XC, -PX, 0, HC - 0.5), (PX, XC, 0, HC - 0.5), (-PX, PX, PY, HC - 0.5)):
    P = [[a, c, ZC], [b, c, ZC], [b, d, ZC], [a, d, ZC]]
    quad('facciata', *P, uv=uv_facciata(P), n=[0, 0, 1])
box('crema', -XC, -XC + 0.001, 0, HC - 0.5, 0, ZC, facce='x')
box('crema', XC - 0.001, XC, 0, HC - 0.5, 0, ZC, facce='X')
box('crema', -XC, -XC + 0.001, HA, HC - 0.5, -8, 0, facce='x')
box('crema', XC - 0.001, XC, HA, HC - 0.5, -8, 0, facce='X')
box('crema', -XC, XC, HC - 0.5, HC, -8, ZC + 0.3, facce='xXyYzZ')            # cornice in alto
box('crema', -XC, XC, HC - 0.68, HC - 0.5, 0, ZC + 0.15, facce='yZxX')
box('tetto', -XC, XC, HC - 0.05, HC - 0.04, -8, ZC, facce='Y')
box('crema', -XC, XC, HA - 0.05, HC - 0.5, -8.001, -8, facce='z')
box('pietra_scura', -XC, XC, 0, 0.42, ZC, ZC + 0.1, facce='xXY')
# lesene del corpo centrale
for xx in (-XC, XC - 0.7):
    box('crema', xx, xx + 0.7, 0, HC - 0.68, ZC, ZC + 0.12, facce='xXZ', fronte='facciata')

# ---------------------------------------------- portale rosso
box('rosso', -PX, -PXi, 0, PY, 0, PZ)                # stipite sinistro
box('rosso', PXi, PX, 0, PY, 0, PZ)                  # stipite destro
box('rosso', -PX, PX, PYi, PY, 0, PZ)                # architrave
box('ottone', -PX - 0.02, PX + 0.02, PY, PY + 0.05, 0, PZ + 0.02, facce='xXYZ')   # filo d'ottone
# faretti nel cielino del portale
for xx in (-1.3, 0, 1.3):
    for zz in (0.35, 0.85):
        disco('luce', xx, PYi - 0.002, zz, 0.07) if False else box('luce', xx - 0.07, xx + 0.07, PYi - 0.01, PYi - 0.005, zz - 0.07, zz + 0.07, facce='y')
# porta a vetri (z=0): 4 ante con telaio nero e maniglioni d'ottone, sopraluce
DY0 = GR
quad('vetro', [-PXi, DY0, 0], [PXi, DY0, 0], [PXi, PYi, 0], [-PXi, PYi, 0], n=[0, 0, 1])
box('infissi', -PXi, PXi, PYi - 0.08, PYi, -0.05, 0.05)
box('infissi', -PXi, PXi, 3.45, 3.53, -0.05, 0.05)
for xx in np.linspace(-PXi, PXi, 5):
    box('infissi', xx - 0.045, xx + 0.045, DY0, PYi, -0.05, 0.05)
box('infissi', -PXi, PXi, DY0, DY0 + 0.1, -0.05, 0.05)
for xx in (-0.12, 0.12):
    box('ottone', xx - 0.025, xx + 0.025, 1.0, 2.4, 0.06, 0.1)
# atrio dietro la porta (interno visibile dai vetri, «unlit»)
ZA = -5.0
quad('unlit_vetrine', [-PXi, DY0, ZA], [PXi, DY0, ZA], [PXi, PYi, ZA], [-PXi, PYi, ZA], uv=[(0.5, 0), (1, 0), (1, 0.5), (0.5, 0.5)], n=[0, 0, 1])
quad('unlit_vetrine', [-PXi, DY0, 0], [PXi, DY0, 0], [PXi, DY0, ZA], [-PXi, DY0, ZA], uv=[(0, 0.25), (0.25, 0.25), (0.25, 0.5), (0, 0.5)], n=[0, 1, 0])
quad('unlit_vetrine', [-PXi, PYi, ZA], [PXi, PYi, ZA], [PXi, PYi, 0], [-PXi, PYi, 0], uv=[(0.25, 0.25), (0.5, 0.25), (0.5, 0.5), (0.25, 0.5)], n=[0, -1, 0])
quad('unlit_vetrine', [-PXi, DY0, 0], [-PXi, DY0, ZA], [-PXi, PYi, ZA], [-PXi, PYi, 0], uv=[(0, 0), (0.25, 0), (0.25, 0.25), (0, 0.25)], n=[1, 0, 0])
quad('unlit_vetrine', [PXi, DY0, ZA], [PXi, DY0, 0], [PXi, PYi, 0], [PXi, PYi, ZA], uv=[(0, 0), (0.25, 0), (0.25, 0.25), (0, 0.25)], n=[-1, 0, 0])
# pianerottolo e gradini (pietra) davanti alla porta
box('pietra_scura', -PX - 0.6, PX + 0.6, 0, GR, 0, 2.2, scala=1.0, facce='xXYZ')
box('pietra_scura', -PX - 1.0, PX + 1.0, 0, GR / 2, 2.2, 2.6, scala=1.0, facce='xXYZ')
# fioriere con le sfere di bosso ai lati del portale
for xx in (-PX - 0.15 - 0.45, PX + 0.15 + 0.45):
    box('crema', xx - 0.42, xx + 0.42, GR, GR + 0.75, 1.0, 1.84, scala=1.0)
    sfera('siepe', xx, GR + 0.75 + 0.48, 1.42, 0.55)

# ---------------------------------------------- insegna: pannello, scritta in rilievo, logo 1950
SY0, SY1 = 7.05, 8.95
box('insegna', -4.6, 4.6, SY0, SY1, ZC, ZC + 0.16, scala=2.0)
box('ottone', -4.67, 4.67, SY1, SY1 + 0.06, ZC, ZC + 0.2, facce='xXYyZ')
box('ottone', -4.67, 4.67, SY0 - 0.06, SY0, ZC, ZC + 0.2, facce='xXYyZ')
box('ottone', -4.67, -4.6, SY0, SY1, ZC, ZC + 0.2, facce='xXZ')
box('ottone', 4.6, 4.67, SY0, SY1, ZC, ZC + 0.2, facce='xXZ')
ZS = ZC + 0.16
# logo 1950 (disco con cornice d'ottone) sopra la porta, subito sotto la scritta
LX, LY, LR = 0.0, (PY + SY0) / 2 + 0.02, 0.7
disco('logo', LX, LY, ZC + 0.085, LR)
anello('ottone', LX, LY, ZC, ZC + 0.1, LR, LR + 0.07)
# scritta «MUSEO ALFA ROMEO» in rilievo (Cinzel Bold, licenza OFL)
fp = FontProperties(fname='/home/claude/lavoro/font/Cinzel-Bold.ttf')
tp = TextPath((0, 0), 'MUSEO ALFA ROMEO', size=1.0, prop=fp)
polys = [Polygon(r).buffer(0) for r in tp.to_polygons(closed_only=True) if len(r) >= 3]
forma = None
for p in sorted(polys, key=lambda p: -p.area):
    if forma is None: forma = p; continue
    dentro = [q for q in ([forma] if forma.geom_type == 'Polygon' else list(forma.geoms)) if q.contains(p)]
    forma = forma.difference(p) if dentro else forma.union(p)
minx, miny, maxx, maxy = forma.bounds
larg_disp = 8.4; s_ = larg_disp / (maxx - minx)
from shapely import affinity
forma = affinity.translate(affinity.scale(forma, s_, s_, origin=(0, 0)), -larg_disp / 2 - minx * s_, (SY0 + SY1) / 2 - (miny + maxy) / 2 * s_)
geoms = [forma] if forma.geom_type == 'Polygon' else list(forma.geoms)
for g in geoms:
    m = trimesh.creation.extrude_polygon(g, 0.1)
    v = m.vertices.copy(); v[:, 2] += ZS
    for tri, n in zip(m.faces, m.face_normals):
        add('lettere' if n[2] > 0.5 else 'ottone', v[tri], [(0, 0)] * 3, [(0, 1, 2)], [n] * 3)
print('altezza lettere', (maxy - miny) * s_)

# ================================================================= RETRO, TETTO, PAVIMENTO, LAMPIONI
box('crema', -L, L, 0, HA - 0.45, -D - 0.001, -D, facce='z')
box('pavimento', -L - 0.5, L + 0.5, 0.0, 0.015, 0, 3.4, scala=1.6, facce='Y')
for s in (-1, 1):
    x = s * 16.3
    cilindro('infissi', x, 2.2, 0, 0.35, 0.22, seg=12)
    cilindro('infissi', x, 2.2, 0.35, 4.2, 0.07, seg=10)
    box('infissi', x - 0.75, x + 0.75, 4.05, 4.12, 2.17, 2.23)
    for dx in (-0.7, 0.7):
        cilindro('infissi', x + dx, 2.2, 3.95, 4.05, 0.06, seg=8)
        sfera('luce', x + dx, 4.32, 2.2, 0.2, seg=12, anelli=8)
        cilindro('infissi', x + dx, 2.2, 4.5, 4.56, 0.16, seg=10)

# ================================================================= ESPORTAZIONE
scena = trimesh.Scene()
for k, g in G.items():
    if not g['f']: continue
    m = MAT[k].copy()
    mat = PBRMaterial(name=k, **m)
    mesh = trimesh.Trimesh(vertices=np.array(g['v']), faces=np.array(g['f']), vertex_normals=np.array(g['n']),
                           visual=TextureVisuals(uv=np.array(g['uv']), material=mat), process=False)
    scena.add_geometry(mesh, node_name='alfa_' + k, geom_name='alfa_' + k)
scena.export(OUT + 'facciata_grezza.glb')
print('triangoli', sum(len(g['f']) for g in G.values()))
json.dump({'vetrine': {'sinistra': [-(VX0 + VX1) / 2, VY0 + 0.1, VZ - VP * 0.52], 'destra': [(VX0 + VX1) / 2, VY0 + 0.1, VZ - VP * 0.52]},
           'posti_auto_x': [[-VX1 + (VX1 - VX0) * 0.27, -VX1 + (VX1 - VX0) * 0.73], [VX0 + (VX1 - VX0) * 0.27, VX0 + (VX1 - VX0) * 0.73]],
           'y_pedana': VY0 + 0.1, 'z_pedana': VZ - VP * 0.52}, open(OUT + 'posti.json', 'w'), indent=1)
