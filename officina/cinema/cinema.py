# Cinema «Tutto F1» — foyer e sala costruiti in Blender, luce cotta (Cycles CPU).
# Coordinate del sito (three.js, y in alto): x da -9 a 9; z = 0 porta a vetri, z = 14 muro delle porte rosse, z = 26 muro dello schermo.
# Uso: python3 cinema.py -- uscita campioni [fasi]   fasi: costruisci,cuoci,esporta,panorami (default tutte tranne panorami)
import bpy, bmesh, json, math, sys, os
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else '/home/claude/cin/cottura'; SAMPLES = int(argv[1]) if len(argv) > 1 else 48
FASI = (argv[2] if len(argv) > 2 else 'cuoci,esporta').split(',')
SOLO = os.environ.get('SOLO', '')          # es. "f_pav" per provare una sola cottura
RIDUCI = float(os.environ.get('RIDUCI', '1'))
os.makedirs(OUT, exist_ok=True)
PH = '/home/claude/cin/ph/'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
def B(x, y, z): return Vector((x, -z, y))

# ------------------------------------------------------------------ misure
W2 = 9.0                     # mezza larghezza (18 m)
ZF0, ZF1, ZS1 = 0.0, 14.0, 26.0
HF, HS = 5.5, 9.5            # altezze foyer e sala
SP = 0.25                    # spessore del muro tra foyer e sala
# sala: file di poltrone
NFILE, PASSO, ALZATA = 7, 0.95, 0.30
Z0FILA = 22.6                # fila 1 (davanti)
FILE = [(Z0FILA - PASSO * i, ALZATA * i) for i in range(NFILE)]
ZRETRO = FILE[-1][0] - PASSO / 2       # inizio del corridoio di fondo
YRETRO = ALZATA * NFILE
POSTI_X = [s * (0.7 + 0.3 + 0.6 * k) for s in (-1, 1) for k in range(9)]
PALCO = (23.8, 0.9)          # z inizio palco, altezza
SCHERMO = dict(x0=-5.2, x1=5.2, y0=1.75, y1=7.6, z=25.84)

# ------------------------------------------------------------------ materiali (con le trame vere per i rimbalzi e i panorami)
MAT = {}
def mat(nome, col, rough=0.6, tex=None, scala=1.0, emis=None, forza=0.0, metal=0.0, tinta=None):
    if nome in MAT: return MAT[nome]
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (*col, 1); bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    if tex:
        uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'
        mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / scala, 1 / scala, 1)
        im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(PH + tex, check_existing=True)
        nt.links.new(uv.outputs['UV'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], im.inputs['Vector'])
        if tinta:
            mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 1.0
            nt.links.new(im.outputs['Color'], mix.inputs['A']); mix.inputs['B'].default_value = (*tinta, 1)
            nt.links.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
        else:
            nt.links.new(im.outputs['Color'], bsdf.inputs['Base Color'])
    if emis:
        bsdf.inputs['Emission Color'].default_value = (*emis, 1); bsdf.inputs['Emission Strength'].default_value = forza
    m['tex'] = tex or ''; m['scala'] = scala
    MAT[nome] = m; return m

CALDA = (1.0, 0.74, 0.46)
M = dict(
    moquette=mat('moquette', (0.32, 0.04, 0.04), 0.9, 'moquette_diff.png', 0.95),
    crema=mat('crema', (0.84, 0.74, 0.56), 0.75),
    noce=mat('noce', (0.16, 0.07, 0.035), 0.45, 'dark_paneled_wood_diff.jpg', 1.2),
    legno=mat('legno', (0.30, 0.12, 0.04), 0.35, 'rosewood_veneer1_diff.jpg', 1.5),
    marmo=mat('marmo', (0.80, 0.72, 0.56), 0.25, 'marble_01_diff.jpg', 1.5),
    oro=mat('oro', (0.83, 0.62, 0.25), 0.3, metal=0.5),
    velluto=mat('velluto', (0.42, 0.03, 0.05), 0.85, 'velour_velvet_diff.jpg', 0.8, tinta=(0.75, 0.35, 0.38)),
    bordeaux=mat('bordeaux', (0.26, 0.02, 0.04), 0.85, 'velour_velvet_diff.jpg', 0.8, tinta=(0.5, 0.2, 0.25)),
    laccarossa=mat('laccarossa', (0.55, 0.03, 0.03), 0.3),
    bianco=mat('bianco', (0.85, 0.85, 0.82), 0.5),
    nero=mat('nero', (0.02, 0.02, 0.02), 0.6),
    vetrocupo=mat('vetrocupo', (0.03, 0.035, 0.04), 0.1),
    popcorn=mat('popcorn', (0.95, 0.80, 0.42), 0.8),
    vaso=mat('vaso', (0.75, 0.70, 0.62), 0.4),
    schermo=mat('schermo', (0.88, 0.88, 0.88), 0.9),
    globo=mat('globo', (1, 0.9, 0.75), 0.5, emis=CALDA, forza=12.0),
    luceSoff=mat('luceSoff', (1, 0.9, 0.75), 0.5, emis=CALDA, forza=8.0),
    gradino=mat('gradino', (1, 0.7, 0.3), 0.5, emis=(1.0, 0.62, 0.25), forza=6.0),
    uscita=mat('uscita', (0.1, 0.8, 0.3), 0.5, emis=(0.1, 1.0, 0.35), forza=4.0),
)

# ------------------------------------------------------------------ costruzione
class Ogg:
    def __init__(s, nome, materiale, gruppo):
        s.nome, s.m, s.gruppo, s.bm = nome, materiale, gruppo, bmesh.new()
    def faccia(s, pts, norm=None):
        vs = [s.bm.verts.new(B(*p)) for p in pts]
        f = s.bm.faces.new(vs)
        if norm is not None:
            f.normal_update()
            if f.normal.dot(B(*norm)) < 0: f.normal_flip()
        return f
    def scatola(s, cx, cy, cz, w, h, d, rot=0.0, facce=('+x', '-x', '+y', '-y', '+z', '-z')):
        c, sn = math.cos(rot), math.sin(rot)
        def p(dx, dy, dz): return (cx + dx * c + dz * sn, cy + dy, cz - dx * sn + dz * c)
        hw, hh, hd = w / 2, h / 2, d / 2
        F = {'+x': [(hw, -hh, -hd), (hw, -hh, hd), (hw, hh, hd), (hw, hh, -hd)], '-x': [(-hw, -hh, hd), (-hw, -hh, -hd), (-hw, hh, -hd), (-hw, hh, hd)],
             '+y': [(-hw, hh, -hd), (hw, hh, -hd), (hw, hh, hd), (-hw, hh, hd)], '-y': [(-hw, -hh, hd), (hw, -hh, hd), (hw, -hh, -hd), (-hw, -hh, -hd)],
             '+z': [(-hw, -hh, hd), (hw, -hh, hd), (hw, hh, hd), (-hw, hh, hd)], '-z': [(hw, -hh, -hd), (-hw, -hh, -hd), (-hw, hh, -hd), (hw, hh, -hd)]}
        N = {'+x': (c, 0, -sn), '-x': (-c, 0, sn), '+y': (0, 1, 0), '-y': (0, -1, 0), '+z': (sn, 0, c), '-z': (-sn, 0, -c)}
        for k in facce: s.faccia([p(*v) for v in F[k]], N[k])
    def cilindro(s, cx, cz, r, y0, y1, n=32, sopra=True, sotto=False, r1=None):
        r1 = r if r1 is None else r1
        P0 = [(cx + r * math.cos(2 * math.pi * i / n), y0, cz - r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        P1 = [(cx + r1 * math.cos(2 * math.pi * i / n), y1, cz - r1 * math.sin(2 * math.pi * i / n)) for i in range(n)]
        if sopra: s.faccia(P1, (0, 1, 0))
        if sotto: s.faccia(P0[::-1], (0, -1, 0))
        for i in range(n):
            j = (i + 1) % n; a = 2 * math.pi * (i + 0.5) / n
            s.faccia([P0[i], P0[j], P1[j], P1[i]], (math.cos(a), 0, -math.sin(a)))
    def sfera(s, cx, cy, cz, r, n=16, m=10, meta=False):
        rings = []
        mm = m // 2 if meta else m
        for j in range(mm + 1):
            t = math.pi * j / m; rings.append([(cx + r * math.sin(t) * math.cos(2 * math.pi * i / n), cy - r * math.cos(t), cz + r * math.sin(t) * math.sin(2 * math.pi * i / n)) for i in range(n)])
        for j in range(mm):
            for i in range(n):
                k = (i + 1) % n; a, b, c, d = rings[j][i], rings[j][k], rings[j + 1][k], rings[j + 1][i]
                pts = [a, b, c, d]
                if j == 0: pts = [a, c, d]
                mid = [sum(p[q] for p in pts) / len(pts) for q in range(3)]
                try: s.faccia(pts, (mid[0] - cx, mid[1] - cy, mid[2] - cz))
                except ValueError: pass
    def fatto(s):
        bmesh.ops.remove_doubles(s.bm, verts=s.bm.verts, dist=0.0003)
        me = bpy.data.meshes.new(s.nome); s.bm.to_mesh(me); s.bm.free()
        o = bpy.data.objects.new(s.nome, me); sc.collection.objects.link(o)
        me.materials.append(s.m); o['gruppo'] = s.gruppo
        return o

OGG = {}
def G(gruppo, nome_mat):
    k = gruppo + '__' + nome_mat
    if k not in OGG: OGG[k] = Ogg(k, M[nome_mat], gruppo)
    return OGG[k]

def muro(g, m, asse, pos, u0, u1, y0, y1, norm, buchi=()):
    """Parete piana con buchi rettangolari. asse 'z': parete a z=pos, u lungo x. asse 'x': parete a x=pos, u lungo z."""
    us = sorted({u0, u1, *[b[0] for b in buchi], *[b[1] for b in buchi]})
    for a, b in zip(us, us[1:]):
        ys = [y0, y1]
        for (bu0, bu1, bv0, bv1) in buchi:
            if bu0 <= a and b <= bu1: ys += [bv0, bv1]
        ys = sorted(set(ys))
        for c, d in zip(ys, ys[1:]):
            dentro = any(bu0 <= a and b <= bu1 and bv0 <= c and d <= bv1 for (bu0, bu1, bv0, bv1) in buchi)
            if dentro: continue
            if asse == 'z': pts = [(a, c, pos), (b, c, pos), (b, d, pos), (a, d, pos)]
            else: pts = [(pos, c, a), (pos, c, b), (pos, d, b), (pos, d, a)]
            G(g, m).faccia(pts, norm)

def spalle(g, m, asse, pos, prof, u0, u1, v0, v1, verso):
    """Spessore del muro attorno a un buco (stipiti e architrave)."""
    q = pos + verso * prof
    if asse == 'z':
        G(g, m).faccia([(u0, v0, pos), (u0, v0, q), (u0, v1, q), (u0, v1, pos)], (1, 0, 0))
        G(g, m).faccia([(u1, v0, pos), (u1, v0, q), (u1, v1, q), (u1, v1, pos)], (-1, 0, 0))
        G(g, m).faccia([(u0, v1, pos), (u1, v1, pos), (u1, v1, q), (u0, v1, q)], (0, -1, 0))
    else:
        G(g, m).faccia([(pos, v0, u0), (q, v0, u0), (q, v1, u0), (pos, v1, u0)], (0, 0, 1))
        G(g, m).faccia([(pos, v0, u1), (q, v0, u1), (q, v1, u1), (pos, v1, u1)], (0, 0, -1))
        G(g, m).faccia([(pos, v1, u0), (pos, v1, u1), (q, v1, u1), (q, v1, u0)], (0, -1, 0))

def applique(g, x, y, z, nx, nz):
    """Applique dorata con globo: (nx, nz) = direzione verso la stanza."""
    rot = math.atan2(nx, nz)
    G(g, 'oro').scatola(x + nx * 0.02, y, z + nz * 0.02, 0.14, 0.3, 0.04, rot=rot)
    G(g, 'oro').scatola(x + nx * 0.13, y + 0.05, z + nz * 0.13, 0.04, 0.04, 0.22, rot=rot)
    G(g, 'oro').cilindro(x + nx * 0.24, z + nz * 0.24, 0.05, y + 0.02, y + 0.09, n=12)
    G(g, 'globo').sfera(x + nx * 0.24, y + 0.2, z + nz * 0.24, 0.11, n=14, m=10)
    return (x + nx * 0.3, y + 0.2, z + nz * 0.3)

LUCI = {'foyer': [], 'sala_accesa': [], 'sala_proiezione': []}
def luce(scena, tipo, pos, energia, col=CALDA, raggio=0.1, giu=False, dim=1.0, spot=None):
    d = bpy.data.lights.new('l', tipo); d.energy = energia; d.color = col
    if tipo in ('POINT', 'SPOT'): d.shadow_soft_size = raggio
    if tipo == 'AREA': d.size = dim
    if tipo == 'SPOT': d.spot_size = math.radians(spot or 90); d.spot_blend = 0.6
    o = bpy.data.objects.new('l', d); o.location = B(*pos); sc.collection.objects.link(o)
    if giu or tipo in ('AREA', 'SPOT'): o.rotation_euler = (0, 0, 0)
    o['scena'] = scena; LUCI[scena].append(o); return o

POS = {'poster': [], 'insegne': [], 'vetri': [], 'piante': [], 'uscite': []}

# ================================================================== FOYER
def foyer():
    g = 'f_pav'; G(g, 'moquette').faccia([(-W2, 0, ZF0), (W2, 0, ZF0), (W2, 0, ZF1), (-W2, 0, ZF1)], (0, 1, 0))
    # fascia di marmo lungo il perimetro e davanti all'ingresso
    for (x0, x1, z0, z1) in ((-W2, W2, 0, 1.2), (-W2, -W2 + 0.4, 1.2, ZF1), (W2 - 0.4, W2, 1.2, ZF1), (-W2 + 0.4, W2 - 0.4, ZF1 - 0.4, ZF1)):
        G(g, 'marmo').faccia([(x0, 0.004, z0), (x1, 0.004, z0), (x1, 0.004, z1), (x0, 0.004, z1)], (0, 1, 0))
    G(g, 'oro').faccia([(-W2 + 0.4, 0.005, 1.2), (W2 - 0.4, 0.005, 1.2), (W2 - 0.4, 0.005, 1.26), (-W2 + 0.4, 0.005, 1.26)], (0, 1, 0))
    s = 'f_strutt'
    # ingresso: vetrata centrale (4 m) a z=0
    PV = (-2.0, 2.0, 0, 2.9)
    PORTE = [(-4.6, -2.4, 0, 2.6), (2.4, 4.6, 0, 2.6)]          # porte rosse verso la sala, a z=14
    BOISERIE = 1.2
    for (asse, pos, u0, u1, norm, buchi) in (('z', ZF0, -W2, W2, (0, 0, 1), [PV]), ('z', ZF1, -W2, W2, (0, 0, -1), PORTE),
                                            ('x', -W2, ZF0, ZF1, (1, 0, 0), []), ('x', W2, ZF0, ZF1, (-1, 0, 0), [])):
        muro(s, 'noce', asse, pos, u0, u1, 0, BOISERIE, norm, [b for b in buchi])
        muro(s, 'crema', asse, pos, u0, u1, BOISERIE, HF, norm, [b for b in buchi])
    for b in PORTE: spalle(s, 'oro', 'z', ZF1, 0.25, b[0], b[1], b[2], b[3], 1)
    spalle(s, 'oro', 'z', ZF0, -0.25, PV[0], PV[1], PV[2], PV[3], -1)
    # cornice dorata della boiserie e cornicione in alto
    for (x0, z0, x1, z1, nx, nz) in ((-W2, ZF0, W2, ZF0, 0, 1), (-W2, ZF1, W2, ZF1, 0, -1), (-W2, ZF0, -W2, ZF1, 1, 0), (W2, ZF0, W2, ZF1, -1, 0)):
        cx, cz = (x0 + x1) / 2 + nx * 0.03, (z0 + z1) / 2 + nz * 0.03; L = math.hypot(x1 - x0, z1 - z0)
        rot = 0 if nz else math.pi / 2
        G(s, 'oro').scatola(cx, BOISERIE + 0.03, cz, L, 0.06, 0.06, rot=rot, facce=('+y', '-y', '+z', '-z'))
        G(s, 'crema').scatola(cx + nx * 0.07, HF - 0.18, cz + nz * 0.07, L, 0.36, 0.2, rot=rot, facce=('-y', '+z', '-z'))
        G(s, 'oro').scatola(cx + nx * 0.17, HF - 0.38, cz + nz * 0.17, L, 0.05, 0.04, rot=rot, facce=('+y', '-y', '+z', '-z'))
    # riquadri dorati sulle pareti crema
    def cornice(asse, pos, u0, u1, y0, y1, n):
        t = 0.05
        for (a, b, c, d) in ((u0, u1, y0, y0 + t), (u0, u1, y1 - t, y1), (u0, u0 + t, y0, y1), (u1 - t, u1, y0, y1)):
            cu, cv = (a + b) / 2, (c + d) / 2
            if asse == 'x': G(s, 'oro').scatola(pos + n * 0.02, cv, cu, 0.04, d - c, b - a)
            else: G(s, 'oro').scatola(cu, cv, pos + n * 0.02, b - a, d - c, 0.04)
    for sx in (-1, 1):
        for (u0, u1) in ((0.7, 3.1), (10.9, 13.3)): cornice('x', sx * W2, u0, u1, 1.6, 4.6, -sx)
    for (u0, u1) in ((-8.4, -5.1), (5.1, 8.4), (-1.9, 1.9)): cornice('z', ZF1, u0, u1, 3.5, 4.7, -1)
    for (u0, u1) in ((-1.9, 1.9),): cornice('z', ZF1, u0, u1, 1.6, 3.2, -1)
    for (u0, u1) in ((-8.4, -2.6), (2.6, 8.4)): cornice('z', ZF0, u0, u1, 3.3, 4.7, 1)
    # lesene sulle pareti lunghe
    for z in (3.5, 7.0, 10.5):
        for sx in (-1, 1):
            G(s, 'crema').scatola(sx * (W2 - 0.1), (BOISERIE + HF) / 2, z, 0.2, HF - BOISERIE, 0.5, facce=('+x', '-x', '+z', '-z'))
    # soffitto con cassettone centrale ribassato
    G(s, 'crema').faccia([(-W2, HF, ZF0), (W2, HF, ZF0), (W2, HF, ZF1), (-W2, HF, ZF1)], (0, -1, 0))
    G(s, 'crema').scatola(0, HF - 0.25, 7.0, 10.0, 0.06, 0.4, facce=('-y', '+z', '-z')); G(s, 'crema').scatola(0, HF - 0.25, 7.0, 0.4, 0.06, 10.0, facce=('-y', '+x', '-x'))
    for (x, z, w, d) in ((0, 2.0, 12.0, 0.3), (0, 12.0, 12.0, 0.3), (-6.0, 7.0, 0.3, 10.3), (6.0, 7.0, 0.3, 10.3)):
        G(s, 'crema').scatola(x, HF - 0.2, z, w, 0.4, d, facce=('-y', '+x', '-x', '+z', '-z'))
        G(s, 'oro').scatola(x, HF - 0.42, z, w + 0.02, 0.04, d + 0.02, facce=('-y', '+x', '-x', '+z', '-z'))
    for (x, z, w, d) in ((0, 2.25, 11.4, 0.3), (0, 11.75, 11.4, 0.3), (-5.75, 7.0, 0.3, 9.2), (5.75, 7.0, 0.3, 9.2)):
        o = luce('foyer', 'AREA', (x, HF - 0.43, z), 260, col=(1.0, 0.82, 0.6)); o.data.shape = 'RECTANGLE'; o.data.size = w; o.data.size_y = d
        o.rotation_euler = (math.radians(180), 0, 0)
    # colonne di marmo con base e capitello dorati
    for x in (-4.5, 4.5):
        for z in (4.5, 9.5):
            G(s, 'marmo').cilindro(x, z, 0.26, 0.3, HF - 0.6, n=32, sopra=False)
            G(s, 'oro').scatola(x, 0.15, z, 0.7, 0.3, 0.7); G(s, 'oro').cilindro(x, z, 0.33, 0.3, 0.42, n=32)
            G(s, 'oro').cilindro(x, z, 0.3, HF - 0.6, HF - 0.45, n=32, r1=0.4); G(s, 'crema').scatola(x, HF - 0.22, z, 0.9, 0.45, 0.9, facce=('+x', '-x', '-y', '+z', '-z'))
            for (nx, nz) in ((-1, 0), (1, 0)) if True else ():
                p = applique('f_arredo', x + nx * 0.26, 2.6, z, nx, nz); luce('foyer', 'POINT', p, 35, raggio=0.1)
    # applique sulle pareti
    for z in (1.8, 5.25, 8.75, 12.2):
        for sx in (-1, 1):
            if sx == -1 and 4.0 < z < 10.0: continue   # biglietteria
            if sx == 1 and 4.0 < z < 10.0: continue    # bancone popcorn
            p = applique('f_arredo', sx * W2, 2.7, z, -sx, 0); luce('foyer', 'POINT', p, 30, raggio=0.1)
    for x in (-6.5, -1.2, 1.2, 6.5):
        p = applique('f_arredo', x, 2.9, ZF1, 0, -1); luce('foyer', 'POINT', p, 30, raggio=0.1)
    # plafoniere/lampadari
    for z in (3.5, 7.0, 10.5):
        a = 'f_arredo'
        G(a, 'oro').cilindro(0, z, 0.06, HF - 0.75, HF - 0.06, n=8, sopra=False)
        G(a, 'oro').cilindro(0, z, 0.55, HF - 0.82, HF - 0.75, n=40, r1=0.5)
        G(a, 'globo').sfera(0, HF - 0.82, z, 0.5, n=28, m=14, meta=True)
        G(a, 'oro').cilindro(0, z, 0.2, HF - 0.06, HF - 0.01, n=24, sotto=True)
        luce('foyer', 'POINT', (0, HF - 1.05, z), 320, raggio=0.35)
    for x in (-6.0, 6.0):
        for z in (4.5, 9.5):
            G('f_arredo', 'oro').cilindro(x, z, 0.3, HF - 0.08, HF - 0.01, n=24, sotto=True); G('f_arredo', 'luceSoff').cilindro(x, z, 0.24, HF - 0.09, HF - 0.08, n=24, sotto=True, sopra=False)
            luce('foyer', 'SPOT', (x, HF - 0.12, z), 90, raggio=0.2, spot=100)
    arredo_foyer()

def arredo_foyer():
    a = 'f_arredo'
    # BIGLIETTERIA (parete sinistra, x = -9)
    xb = -W2 + 1.5
    G(a, 'noce').scatola(-W2 + 0.06, 2.0, 7.0, 0.12, 4.0, 5.6)                     # fondale in noce
    G(a, 'oro').scatola(-W2 + 0.13, 3.75, 7.0, 0.04, 0.08, 5.6)
    G(a, 'legno').scatola(xb, 0.55, 7.0, 0.8, 1.1, 3.2)                            # bancone
    G(a, 'oro').scatola(xb, 1.12, 7.0, 0.95, 0.05, 3.35)                           # piano in ottone
    G(a, 'oro').scatola(xb + 0.41, 0.08, 7.0, 0.02, 0.16, 3.2)                     # zoccolo
    for dz in (-1.2, 0, 1.2):
        G(a, 'oro').scatola(xb + 0.41, 0.6, 7.0 + dz, 0.02, 0.7, 0.05)             # lesene dorate
    for dz in (-1.6, 1.6):
        G(a, 'legno').scatola(xb, 1.95, 7.0 + dz, 0.9, 1.6, 0.12)                  # montanti del vetro
    G(a, 'legno').scatola(xb, 2.85, 7.0, 0.95, 0.25, 3.45)                         # architrave (insegna nel sito)
    G(a, 'oro').scatola(xb + 0.48, 2.85, 7.0, 0.02, 0.29, 3.5)
    POS['insegne'].append(dict(testo='BIGLIETTERIA', x=xb + 0.5, y=2.85, z=7.0, ry=math.pi / 2, w=2.6, h=0.2))
    POS['vetri'].append(dict(x=xb + 0.2, y=1.95, z=7.0, ry=math.pi / 2, w=3.1, h=1.55))
    for dz in (-0.7, 0.7):                                                          # lampade da tavolo
        G(a, 'oro').cilindro(xb - 0.1, 7.0 + dz, 0.09, 1.14, 1.17, n=16); G(a, 'oro').cilindro(xb - 0.1, 7.0 + dz, 0.015, 1.17, 1.45, n=6)
        G(a, 'globo').cilindro(xb - 0.1, 7.0 + dz, 0.16, 1.45, 1.6, n=20, r1=0.06)
        luce('foyer', 'POINT', (xb - 0.1, 1.5, 7.0 + dz), 12, raggio=0.08)
    G(a, 'legno').scatola(xb - 1.0, 0.05, 7.0, 1.2, 0.1, 3.2, facce=('+y', '+x', '-x', '+z', '-z'))   # pedana del cassiere
    # transenne con il cordone rosso davanti alla biglietteria
    for z in (4.6, 6.0, 8.0, 9.4):
        x = xb + 1.6
        G(a, 'oro').cilindro(x, z, 0.16, 0, 0.04, n=20); G(a, 'oro').cilindro(x, z, 0.025, 0.04, 0.95, n=10); G(a, 'oro').sfera(x, 1.0, z, 0.05, n=10, m=6)
    for (z0, z1) in ((4.6, 6.0), (8.0, 9.4)):
        n = 12
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n; zz0, zz1 = z0 + (z1 - z0) * t0, z0 + (z1 - z0) * t1
            y0, y1 = 0.9 - 0.18 * math.sin(math.pi * t0), 0.9 - 0.18 * math.sin(math.pi * t1)
            G(a, 'velluto').scatola(xb + 1.6, (y0 + y1) / 2, (zz0 + zz1) / 2, 0.035, abs(y1 - y0) + 0.035, abs(zz1 - zz0) + 0.01)
    # BANCONE POPCORN E BIBITE (parete destra, x = +9)
    xp = W2 - 1.4
    G(a, 'noce').scatola(W2 - 0.06, 2.0, 7.0, 0.12, 4.0, 5.6); G(a, 'oro').scatola(W2 - 0.13, 3.75, 7.0, 0.04, 0.08, 5.6)
    G(a, 'laccarossa').scatola(xp, 0.55, 7.0, 0.8, 1.1, 3.0)
    G(a, 'oro').scatola(xp, 1.12, 7.0, 0.95, 0.05, 3.15)
    G(a, 'oro').scatola(xp - 0.41, 0.08, 7.0, 0.02, 0.16, 3.0)
    for dz in (-1.0, 0.0, 1.0):
        G(a, 'oro').scatola(xp - 0.41, 0.62, 7.0 + dz, 0.02, 0.8, 0.5); G(a, 'laccarossa').scatola(xp - 0.42, 0.62, 7.0 + dz, 0.02, 0.7, 0.4)
    # macchina dei popcorn (vetro e scritta nel sito)
    mx, mz = xp, 6.2
    G(a, 'laccarossa').scatola(mx, 1.3, mz, 0.6, 0.3, 0.8)
    for (dx, dz) in ((-0.28, -0.38), (0.28, -0.38), (-0.28, 0.38), (0.28, 0.38)):
        G(a, 'laccarossa').scatola(mx + dx, 1.75, mz + dz, 0.05, 0.6, 0.05)
    G(a, 'laccarossa').scatola(mx, 2.1, mz, 0.66, 0.12, 0.86); G(a, 'oro').scatola(mx, 2.2, mz, 0.5, 0.08, 0.7)
    G(a, 'oro').cilindro(mx, mz, 0.16, 2.24, 2.36, n=16, r1=0.05)
    G(a, 'popcorn').scatola(mx, 1.52, mz, 0.5, 0.14, 0.7, facce=('+y',))
    for i in range(40):
        rng = np.random.default_rng(i); px, pz = mx + rng.uniform(-0.22, 0.22), mz + rng.uniform(-0.3, 0.3)
        G(a, 'popcorn').sfera(px, 1.6 + rng.uniform(0, 0.05), pz, 0.045, n=6, m=4)
    G(a, 'oro').cilindro(mx, mz, 0.08, 1.95, 2.02, n=12)
    luce('foyer', 'POINT', (mx, 1.9, mz), 25, col=(1, 0.8, 0.5), raggio=0.1)
    POS['vetri'].append(dict(tipo='popcorn', x=mx, y=1.75, z=mz, w=0.56, h=0.6, d=0.76))
    POS['insegne'].append(dict(testo='POPCORN', x=mx - 0.34, y=2.1, z=mz, ry=-math.pi / 2, w=0.8, h=0.1))
    # distributore di bibite
    G(a, 'nero').scatola(xp + 0.05, 1.45, 7.9, 0.5, 0.6, 0.7); G(a, 'oro').scatola(xp - 0.21, 1.45, 7.9, 0.02, 0.56, 0.66)
    for dz in (-0.2, 0.0, 0.2): G(a, 'oro').cilindro(xp - 0.2, 7.9 + dz, 0.025, 1.2, 1.32, n=8)
    # architrave del bancone
    for dz in (-1.5, 1.5): G(a, 'laccarossa').scatola(xp, 1.95, 7.0 + dz, 0.9, 1.6, 0.12)
    G(a, 'laccarossa').scatola(xp, 2.85, 7.0, 0.95, 0.25, 3.25); G(a, 'oro').scatola(xp - 0.48, 2.85, 7.0, 0.02, 0.29, 3.3)
    POS['insegne'].append(dict(testo='POPCORN · BIBITE', x=xp - 0.5, y=2.85, z=7.0, ry=-math.pi / 2, w=2.6, h=0.2))
    luce('foyer', 'POINT', (xp, 2.55, 7.0), 40, raggio=0.2)
    # tavolini alti
    for (x, z) in ((-2.4, 6.0), (2.4, 8.2)):
        G(a, 'oro').cilindro(x, z, 0.25, 0, 0.03, n=24); G(a, 'oro').cilindro(x, z, 0.04, 0.03, 1.05, n=12)
        G(a, 'legno').cilindro(x, z, 0.36, 1.05, 1.09, n=32, sotto=True); G(a, 'oro').cilindro(x, z, 0.365, 1.04, 1.06, n=32, sopra=False)
    # bacheche con le locandine (le locandine nel sito)
    for (x, z, ry, nx, nz) in ((-W2, 2.4, math.pi / 2, 1, 0), (-W2, 11.6, math.pi / 2, 1, 0), (W2, 2.4, -math.pi / 2, -1, 0), (W2, 11.6, -math.pi / 2, -1, 0),
                               (-7.6, ZF0, 0, 0, 1), (7.6, ZF0, 0, 0, 1), (-6.4, ZF0, 0, 0, 1), (6.4, ZF0, 0, 0, 1)):
        if z == ZF0 and abs(x) < 7: continue
        cx, cz = x + nx * 0.05, z + nz * 0.05
        rot = ry
        G(a, 'oro').scatola(cx, 2.15, cz, 1.2, 1.6, 0.1, rot=rot)
        G(a, 'nero').scatola(cx + nx * 0.051, 2.15, cz + nz * 0.051, 1.06, 1.46, 0.002, rot=rot)
        POS['poster'].append(dict(x=cx + nx * 0.056, y=2.15, z=cz + nz * 0.056, ry=ry, w=1.0, h=1.4, stanza='foyer'))
        G(a, 'oro').scatola(cx + nx * 0.18, 3.05, cz + nz * 0.18, 0.5, 0.05, 0.08, rot=rot)
        luce('foyer', 'SPOT', (cx + nx * 0.25, 3.0, cz + nz * 0.25), 15, raggio=0.05, spot=70).rotation_euler = (math.radians(35) * (1 if nz else 0), math.radians(35) * nx, 0)
    # piante nei vasi (vasi qui, foglie nel sito)
    for (x, z) in ((-W2 + 0.6, 0.8), (W2 - 0.6, 0.8), (-W2 + 0.6, 13.2), (W2 - 0.6, 13.2), (-0.9, 13.4), (0.9, 13.4)):
        G(a, 'vaso').cilindro(x, z, 0.26, 0, 0.62, n=24, r1=0.32); G(a, 'oro').cilindro(x, z, 0.33, 0.6, 0.66, n=24)
        POS['piante'].append(dict(x=x, y=0.64, z=z))
    # porte rosse imbottite (a z = 14, verso il foyer)
    for (u0, u1, v0, v1) in [(-4.6, -2.4, 0, 2.6), (2.4, 4.6, 0, 2.6)]:
        zz = ZF1 + 0.2
        for (a0, a1) in ((u0, (u0 + u1) / 2), ((u0 + u1) / 2, u1)):
            G(a, 'velluto').scatola((a0 + a1) / 2, 1.3, zz, a1 - a0 - 0.03, 2.58, 0.08)
            for (y, dzz) in ((0.4, 0), (1.3, 0), (2.2, 0)):
                pass
            cx = (a0 + a1) / 2
            for i in range(3):            # imbottitura: righe dorate a rombi
                for j in range(5):
                    G(a, 'oro').sfera(cx - 0.3 + 0.3 * i, 0.4 + 0.45 * j, zz - 0.045, 0.018, n=6, m=4)
            G(a, 'oro').cilindro(cx, zz - 0.04, 0.15, 1.55, 1.56, n=20) if False else None
            G(a, 'vetrocupo').scatola(cx, 2.05, zz - 0.041, 0.26, 0.26, 0.002)        # oblò
            G(a, 'oro').scatola(cx, 2.05, zz - 0.045, 0.32, 0.32, 0.004)
            G(a, 'oro').scatola(cx + (0.38 if a0 == u0 else -0.38), 1.1, zz - 0.07, 0.04, 0.5, 0.04)   # maniglioni
        G(a, 'oro').scatola((u0 + u1) / 2, 2.72, ZF1 - 0.03, u1 - u0 + 0.3, 0.12, 0.08)
        POS['insegne'].append(dict(testo='SALA', x=(u0 + u1) / 2, y=3.05, z=ZF1 - 0.02, ry=math.pi, w=1.1, h=0.32))
    # porta a vetri d'ingresso: telaio dorato (il vetro nel sito)
    for x in (-2.0, -1.0, 0.0, 1.0, 2.0):
        G(a, 'oro').scatola(x, 1.45, ZF0 + 0.05, 0.08, 2.9, 0.1)
    G(a, 'oro').scatola(0, 2.2, ZF0 + 0.05, 4.0, 0.08, 0.1); G(a, 'oro').scatola(0, 0.04, ZF0 + 0.05, 4.0, 0.08, 0.1)
    POS['vetri'].append(dict(tipo='ingresso', x=0, y=1.45, z=ZF0 + 0.02, ry=0, w=4.0, h=2.9))

# ================================================================== SALA
def sala():
    g = 'f_pav'
    p = 's_pav'
    z0 = ZF1 + SP
    # pavimento davanti al palco e gradoni (pedata + alzata), corridoio di fondo
    G(p, 'moquette').faccia([(-W2, 0, FILE[0][0] - PASSO / 2), (W2, 0, FILE[0][0] - PASSO / 2), (W2, 0, PALCO[0]), (-W2, 0, PALCO[0])], (0, 1, 0))
    for i in range(1, NFILE + 1):
        zc = FILE[i][0] if i < NFILE else None
        y = ALZATA * i
        za = FILE[i - 1][0] - PASSO / 2
        zb = (FILE[i][0] - PASSO / 2) if i < NFILE else z0
        G(p, 'moquette').faccia([(-W2, y, zb), (W2, y, zb), (W2, y, za), (-W2, y, za)], (0, 1, 0))
        G(p, 'noce').faccia([(-W2, y - ALZATA, za), (W2, y - ALZATA, za), (W2, y, za), (-W2, y, za)], (0, 0, 1))
        G(p, 'oro').faccia([(-W2, y - 0.004, za + 0.002), (W2, y - 0.004, za + 0.002), (W2, y + 0.002, za + 0.002), (-W2, y + 0.002, za + 0.002)], (0, 0, 1)) if False else None
        # luci dei gradini lungo i corridoi
        for x in (-0.6, 0.6, -6.3, 6.3):
            G('s_arredo', 'gradino').scatola(x, y - ALZATA + 0.08, za + 0.005, 0.12, 0.03, 0.01, facce=('+z',))
    # palco
    G(p, 'legno').faccia([(-W2, PALCO[1], PALCO[0]), (W2, PALCO[1], PALCO[0]), (W2, PALCO[1], ZS1), (-W2, PALCO[1], ZS1)], (0, 1, 0))
    G(p, 'noce').faccia([(-W2, 0, PALCO[0]), (W2, 0, PALCO[0]), (W2, PALCO[1], PALCO[0]), (-W2, PALCO[1], PALCO[0])], (0, 0, -1))
    G(p, 'oro').scatola(0, PALCO[1] - 0.03, PALCO[0] - 0.02, 2 * W2, 0.06, 0.04, facce=('+y', '-z'))
    # pareti
    s = 's_strutt'
    BO = 2.6
    YP = lambda z: 0 if z > FILE[0][0] - PASSO / 2 else (YRETRO if z < ZRETRO else ALZATA * (1 + int((FILE[0][0] - PASSO / 2 - z) / PASSO)))
    for sx in (-1, 1):
        x = sx * W2
        # boiserie che segue i gradoni: fasce verticali per ogni gradino
        zs = [z0] + [FILE[i][0] - PASSO / 2 for i in range(NFILE - 1, -1, -1)] + [PALCO[0], ZS1]
        for za, zb in zip(zs, zs[1:]):
            y0 = YP((za + zb) / 2) if zb <= PALCO[0] else 0
            yb = y0 + BO if zb <= PALCO[0] else BO
            # porta d'uscita sul corridoio di fondo
            G(s, 'noce').faccia([(x, y0 if zb <= PALCO[0] else 0, za), (x, y0 if zb <= PALCO[0] else 0, zb), (x, yb, zb), (x, yb, za)], (-sx, 0, 0))
            G(s, 'crema').faccia([(x, yb, za), (x, yb, zb), (x, HS, zb), (x, HS, za)], (-sx, 0, 0))
            G(s, 'oro').scatola(x - sx * 0.03, yb + 0.03, (za + zb) / 2, 0.06, 0.06, zb - za, facce=('+y', '-y', '+x', '-x'))
        # lesene, applique, poster tra le lesene
        for z in (15.2, 17.8, 20.4, 23.0, 25.4):
            G(s, 'crema').scatola(x - sx * 0.1, (BO + HS) / 2, z, 0.2, HS - BO, 0.5, facce=('+x', '-x', '+z', '-z'))
            G(s, 'oro').scatola(x - sx * 0.2, HS - 0.6, z, 0.04, 0.08, 0.55, facce=('+y', '-y', '+x', '-x', '+z', '-z'))
        for z in (16.5, 19.1, 21.7, 24.2):
            pp = applique('s_arredo', x, 5.2, z, -sx, 0); luce('sala_accesa', 'POINT', pp, 110, raggio=0.1)
        for z in (17.8, 20.4, 23.0):
            yb = YP(z) + BO
            G('s_arredo', 'oro').scatola(x - sx * 0.05, yb + 1.25, z + 1.3 - 1.3, 0.1, 1.55, 1.15)
            G('s_arredo', 'nero').scatola(x - sx * 0.101, yb + 1.25, z, 0.002, 1.45, 1.05)
        for (z, k) in ((16.5, 0), (19.1, 1), (21.7, 2)):
            yb = YP(z) + BO
            POS['poster'].append(dict(x=x - sx * 0.106, y=yb + 1.4, z=z, ry=-sx * math.pi / 2, w=0.95, h=1.35, stanza='sala'))
            G('s_arredo', 'oro').scatola(x - sx * 0.05, yb + 1.4, z, 0.08, 1.5, 1.1); G('s_arredo', 'nero').scatola(x - sx * 0.091, yb + 1.4, z, 0.002, 1.4, 1.0)
        # porta d'uscita sul corridoio di fondo (a filo muro, con l'insegna nel sito)
        G('s_arredo', 'velluto').scatola(x - sx * 0.04, YRETRO + 1.15, ZF1 + 1.3, 0.06, 2.3, 1.4)
        G('s_arredo', 'oro').scatola(x - sx * 0.03, YRETRO + 1.2, ZF1 + 1.3, 0.04, 2.45, 1.55)
        G('s_arredo', 'uscita').scatola(x - sx * 0.04, YRETRO + 2.65, ZF1 + 1.3, 0.04, 0.18, 0.5)
        POS['uscite'].append(dict(x=x - sx * 0.065, y=YRETRO + 2.65, z=ZF1 + 1.3, ry=-sx * math.pi / 2, w=0.5, h=0.18))
        luce('sala_proiezione', 'POINT', (x - sx * 0.3, YRETRO + 2.6, ZF1 + 1.3), 1.5, col=(0.2, 1, 0.4), raggio=0.1)
    # muro di fondo (dietro l'ultima fila, verso il foyer) con la cabina di proiezione
    CAB = (-1.0, 1.0, 6.6, 7.4)
    muro(s, 'noce', 'z', z0, -W2, W2, YRETRO, YRETRO + BO, (0, 0, 1))
    muro(s, 'crema', 'z', z0, -W2, W2, YRETRO + BO, HS, (0, 0, 1), [CAB])
    G(s, 'noce').faccia([(-W2, 0, z0), (W2, 0, z0), (W2, YRETRO, z0), (-W2, YRETRO, z0)], (0, 0, 1))
    spalle(s, 'oro', 'z', z0, -0.3, *CAB, -1)
    G(s, 'nero').faccia([(CAB[0], CAB[2], z0 - 0.3), (CAB[1], CAB[2], z0 - 0.3), (CAB[1], CAB[3], z0 - 0.3), (CAB[0], CAB[3], z0 - 0.3)], (0, 0, 1))
    POS['cabina'] = dict(x=0, y=7.0, z=z0 - 0.25)
    # muro dello schermo
    muro(s, 'bordeaux', 'z', ZS1, -W2, W2, PALCO[1], HS, (0, 0, -1))
    # soffitto a cassettoni
    G(s, 'crema').faccia([(-W2, HS, z0), (W2, HS, z0), (W2, HS, ZS1), (-W2, HS, ZS1)], (0, -1, 0))
    XS = [-W2 + 2.25 * i for i in range(1, 8)]; ZSS = [z0 + 2.0 * i for i in range(1, 6)]
    for x in XS:
        G(s, 'crema').scatola(x, HS - 0.25, (z0 + ZS1) / 2, 0.32, 0.5, ZS1 - z0, facce=('-y', '+x', '-x'))
        G(s, 'oro').scatola(x, HS - 0.52, (z0 + ZS1) / 2, 0.34, 0.04, ZS1 - z0, facce=('-y', '+x', '-x'))
    for z in ZSS:
        G(s, 'crema').scatola(0, HS - 0.25, z, 2 * W2, 0.5, 0.32, facce=('-y', '+z', '-z'))
        G(s, 'oro').scatola(0, HS - 0.52, z, 2 * W2, 0.04, 0.34, facce=('-y', '+z', '-z'))
    xs_c = [-W2] + XS + [W2]; zs_c = [z0] + ZSS + [ZS1]
    for xa, xb in zip(xs_c, xs_c[1:]):
        for za, zb in zip(zs_c, zs_c[1:]):
            cx, cz = (xa + xb) / 2, (za + zb) / 2
            G('s_arredo', 'oro').cilindro(cx, cz, 0.22, HS - 0.05, HS - 0.01, n=20, sotto=True, sopra=False)
            G('s_arredo', 'luceSoff').cilindro(cx, cz, 0.17, HS - 0.06, HS - 0.05, n=20, sotto=True, sopra=False)
            if (abs(cx) < 7.5):
                luce('sala_accesa', 'SPOT', (cx, HS - 0.1, cz), 200, raggio=0.15, spot=110)
    # proscenio: cornice dorata e velluto intorno allo schermo, mantovana, tende laterali fisse
    a = 's_arredo'
    sx0, sx1, sy0, sy1, sz = SCHERMO['x0'], SCHERMO['x1'], SCHERMO['y0'], SCHERMO['y1'], SCHERMO['z']
    G(a, 'nero').scatola(0, (sy0 + sy1) / 2, sz + 0.06, sx1 - sx0 + 0.3, sy1 - sy0 + 0.3, 0.04)
    G(a, 'schermo').faccia([(sx0, sy0, sz), (sx1, sy0, sz), (sx1, sy1, sz), (sx0, sy1, sz)], (0, 0, -1))
    for (x0, x1, y0, y1) in ((-7.2, -6.9, PALCO[1], 8.9), (6.9, 7.2, PALCO[1], 8.9), (-7.2, 7.2, 8.6, 8.9)):
        G(a, 'oro').scatola((x0 + x1) / 2, (y0 + y1) / 2, ZS1 - 0.35, x1 - x0, y1 - y0, 0.7)
    # mantovana a pieghe
    piega(a, 'bordeaux', -6.9, 6.9, 7.9, 8.6, ZS1 - 0.6, 0.08, 46)
    G(a, 'oro').scatola(0, 7.87, ZS1 - 0.62, 13.8, 0.08, 0.1)
    # tende laterali fisse (raccolte)
    for sxx in (-1, 1):
        piega(a, 'bordeaux', sxx * 5.7 if sxx < 0 else 5.7, sxx * 6.9 if sxx < 0 else 6.9, PALCO[1], 7.9, ZS1 - 0.55, 0.12, 9, rastrema=True)
    # palco: luci di ribalta (accesa)
    for x in np.linspace(-6, 6, 9):
        luce('sala_accesa', 'SPOT', (x, PALCO[1] + 0.1, PALCO[0] + 0.25), 18, raggio=0.05, spot=60).rotation_euler = (math.radians(-110), 0, 0)
    # proiezione: lo schermo diventa una sorgente di luce, più le luci dei gradini e le uscite
    o = luce('sala_proiezione', 'AREA', ((sx0 + sx1) / 2, (sy0 + sy1) / 2, sz - 0.05), 2600, col=(0.92, 0.95, 1.0), dim=1.0)
    o.data.shape = 'RECTANGLE'; o.data.size = sx1 - sx0; o.data.size_y = sy1 - sy0
    o.rotation_euler = (math.radians(90), 0, 0)   # punta verso -y di Blender = +z... verifica sotto
    POS['schermo'] = SCHERMO

def piega(g, m, x0, x1, y0, y1, z, amp, n, rastrema=False):
    """Tenda a pieghe (onda) da x0 a x1, tra y0 e y1, appesa a z."""
    N = n * 6
    for i in range(N):
        t0, t1 = i / N, (i + 1) / N
        X0, X1 = x0 + (x1 - x0) * t0, x0 + (x1 - x0) * t1
        for (ya, yb) in ((y0, (y0 + y1) / 2), ((y0 + y1) / 2, y1)):
            def zz(t, y):
                a = amp * (0.6 + 0.4 * (y - y0) / (y1 - y0)) if rastrema else amp
                return z - a * (0.5 + 0.5 * math.sin(2 * math.pi * n * t))
            G(g, m).faccia([(X0, ya, zz(t0, ya)), (X1, ya, zz(t1, ya)), (X1, yb, zz(t1, yb)), (X0, yb, zz(t0, yb))], (0, 0, -1))

# ================================================================== POLTRONA (una sola: nel sito diventa 126)
def poltrona(nome='poltrona'):
    """Poltrona rivolta verso +z, centrata in x=0, z=0, a terra y=0."""
    q = {k: Ogg(f'{nome}_{k}', M[k], 'poltrona') for k in ('velluto', 'legno', 'nero', 'oro')}
    q['velluto'].scatola(0, 0.47, 0.06, 0.5, 0.12, 0.48)           # seduta
    q['velluto'].scatola(0, 0.53, 0.06, 0.46, 0.04, 0.44, facce=('+y',))
    q['velluto'].scatola(0, 0.82, -0.2, 0.52, 0.66, 0.12, rot=0.0)  # schienale
    q['velluto'].scatola(0, 1.12, -0.21, 0.48, 0.06, 0.1)
    for sx in (-1, 1):
        q['legno'].scatola(sx * 0.29, 0.66, 0.02, 0.07, 0.04, 0.5)  # braccioli
        q['nero'].scatola(sx * 0.29, 0.33, -0.02, 0.05, 0.62, 0.5)  # fianchi
        q['oro'].scatola(sx * 0.29, 0.62, 0.27, 0.05, 0.05, 0.02)
    q['nero'].scatola(0, 0.18, -0.12, 0.3, 0.36, 0.12)              # piede
    return [o.fatto() for o in q.values()]

# ------------------------------------------------------------------ mondo: notte fuori
w = bpy.data.worlds.new('notte'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes.get('Background'); bg.inputs['Color'].default_value = (0.02, 0.025, 0.05, 1); bg.inputs['Strength'].default_value = 0.4

foyer(); sala()
objs = {k: g.fatto() for k, g in OGG.items()}
polt = poltrona()
# copie delle poltrone solo per le ombre nella cottura
copie = []
PPOS = [(x, y, z) for (z, y) in FILE for x in POSTI_X]
for (x, y, z) in PPOS:
    for o in polt:
        c = o.copy(); c.location = B(x, y, z); sc.collection.objects.link(c); c['gruppo'] = 'ombra'; copie.append(c)
for o in polt: o.hide_render = True
# tenda chiusa (ombra) per la sala accesa
tenda = Ogg('tenda_chiusa', M['bordeaux'], 'ombra')
OGG_T = tenda
N = 60
for i in range(N):
    t0, t1 = i / N, (i + 1) / N
    X0, X1 = -5.7 + 11.4 * t0, -5.7 + 11.4 * t1
    zz = lambda t: SCHERMO['z'] - 0.3 - 0.07 * (0.5 + 0.5 * math.sin(2 * math.pi * 26 * t))
    tenda.faccia([(X0, PALCO[1], zz(t0)), (X1, PALCO[1], zz(t1)), (X1, 7.9, zz(t1)), (X0, 7.9, zz(t0))], (0, 0, -1))
tenda_o = tenda.fatto()
# tende raccolte ai lati (proiezione)
aperta = Ogg('tenda_aperta', M['bordeaux'], 'ombra')
for sxx in (-1, 1):
    aperta.scatola(sxx * 5.95, (PALCO[1] + 7.9) / 2, SCHERMO['z'] - 0.33, 0.6, 7.9 - PALCO[1], 0.25)
aperta_o = aperta.fatto()

# la luce dello schermo deve guardare verso il pubblico (z decrescente del sito = +y di Blender)
for o in LUCI['sala_proiezione']:
    if o.data.type == 'AREA':
        # di base l'area punta verso -Z di Blender; ruota per puntare verso +Y di Blender
        o.rotation_euler = (math.radians(90), 0, 0)

# ------------------------------------------------------------------ dati per il sito
DATI = dict(file=[[z, y] for (z, y) in FILE], posti_x=POSTI_X, palco=PALCO, W2=W2, ZF1=ZF1, ZS1=ZS1, SP=SP, HF=HF, HS=HS,
            zretro=ZRETRO, yretro=YRETRO, **POS)
json.dump(DATI, open(os.path.join(OUT, 'pianta_cinema.json'), 'w'), indent=1)

# ------------------------------------------------------------------ UV: 0 = metri, 1 = mappa di luce (per gruppo)
RIS = {'f_pav': 2048, 'f_strutt': 2048, 'f_arredo': 2048, 's_pav': 2048, 's_strutt': 2048, 's_arredo': 2048}
gruppi = {}
for o in objs.values():
    if o['gruppo'] in RIS: gruppi.setdefault(o['gruppo'], []).append(o)
def uv_metri(o):
    me = o.data; uv0 = me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        n = poly.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            uv0.data[li].uv = (v.x, v.y) if ax == 2 else ((v.y, v.z) if ax == 0 else (v.x, v.z))
for o in list(objs.values()) + polt + [tenda_o, aperta_o]:
    uv_metri(o)
for o in objs.values():
    if o['gruppo'] in RIS: o.data.uv_layers.new(name='lm')
for g, lista in gruppi.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in lista: o.select_set(True)
    bpy.context.view_layer.objects.active = lista[0]
    for o in lista: o.data.uv_layers.active = o.data.uv_layers['lm']
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    if g in ('f_pav',):
        bpy.ops.object.mode_set(mode='OBJECT')
        for o in lista:
            me = o.data; uv = me.uv_layers['lm']
            for poly in me.polygons:
                for li in poly.loop_indices:
                    v = me.vertices[me.loops[li].vertex_index].co
                    uv.data[li].uv = (0.004 + 0.992 * (v.x + W2) / (2 * W2), 0.004 + 0.992 * (-v.y - ZF0) / (ZF1 - ZF0))
    else:
        bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=0.004, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
        bpy.ops.uv.pack_islands(margin=0.003, rotate=True)
        bpy.ops.object.mode_set(mode='OBJECT')
    for o in lista: o.data.uv_layers['UVMap'].active_render = True

# ------------------------------------------------------------------ cottura
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES
sc.cycles.max_bounces = 5; sc.cycles.diffuse_bounces = 4; sc.cycles.glossy_bounces = 1; sc.cycles.transmission_bounces = 0
sc.render.bake.margin = 6; sc.render.bake.margin_type = 'EXTEND'
sc.render.threads_mode = 'FIXED'; sc.render.threads = 2

def stato(nome):
    """Accende le luci giuste: foyer, sala_accesa, sala_proiezione."""
    for k, lista in LUCI.items():
        for o in lista: o.hide_render = not (k == nome or (nome == 'foyer' and k == 'foyer'))
    acc = nome != 'sala_proiezione'
    for m in bpy.data.materials:
        b = m.get('originale', m.name)
        if not m.node_tree: continue
        if b == 'globo': m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 12.0 if acc else 0.0
        if b == 'luceSoff': m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 8.0 if acc else 0.0
    tenda_o.hide_render = nome == 'sala_proiezione'; aperta_o.hide_render = nome != 'sala_proiezione'

def cuoci(g, lista, nome_file):
    W = H = int(RIS[g] / RIDUCI)
    img = bpy.data.images.new('lm_' + nome_file, W, H, float_buffer=True, alpha=False)
    for o in lista:
        for sl in o.material_slots:
            m = sl.material
            for n in [n for n in m.node_tree.nodes if n.name.startswith('BAKE')]: m.node_tree.nodes.remove(n)
            n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.name = 'BAKE_' + g; n.image = img
            uvn = m.node_tree.nodes.new('ShaderNodeUVMap'); uvn.name = 'BAKEUV'; uvn.uv_map = 'lm'; m.node_tree.links.new(uvn.outputs['UV'], n.inputs['Vector'])
            m.node_tree.nodes.active = n
        o.data.uv_layers.active = o.data.uv_layers['lm']
    bpy.ops.object.select_all(action='DESELECT')
    for o in lista: o.select_set(True)
    bpy.context.view_layer.objects.active = lista[0]
    print('CUOCIO', nome_file, W, flush=True)
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=6, use_clear=True)
    a = np.empty(W * H * 4, dtype=np.float32); img.pixels.foreach_get(a)
    np.save(os.path.join(OUT, f'lm_{nome_file}.npy'), a.reshape(H, W, 4)[:, :, :3])
    print('FATTO', nome_file, float(np.percentile(a.reshape(-1, 4)[:, 0], 99)), flush=True)

# materiali: ogni oggetto ha il suo materiale (copia) perché la stessa trama è in più gruppi
for o in objs.values():
    for sl in o.material_slots:
        orig = sl.material.name; m = sl.material.copy(); m['originale'] = orig; sl.material = m

if 'cuoci' in FASI:
    LAVORI = [('foyer', g, g) for g in ('f_pav', 'f_strutt', 'f_arredo')] + \
             [('sala_accesa', g, g + '_acc') for g in ('s_pav', 's_strutt', 's_arredo')] + \
             [('sala_proiezione', g, g + '_pro') for g in ('s_pav', 's_strutt', 's_arredo')]
    for (st, g, nf) in LAVORI:
        if SOLO and nf not in SOLO.split(','): continue
        if os.path.exists(os.path.join(OUT, f'lm_{nf}.npy')) and not SOLO: print('GIA', nf); continue
        stato(st); cuoci(g, gruppi[g], nf)

# ------------------------------------------------------------------ esporta: foyer.glb, sala.glb, poltrona.glb (materiali solo come nomi)
def esporta(sel, nome):
    tmp = {}
    for o in sel:
        for sl in o.material_slots:
            base = sl.material.get('originale', sl.material.name)
            if base not in tmp: tmp[base] = bpy.data.materials.new('X_' + base)
            sl.material = tmp[base]
        o.data.uv_layers.active = o.data.uv_layers['UVMap']
    bpy.ops.object.select_all(action='DESELECT')
    for o in sel: o.select_set(True)
    bpy.context.view_layer.objects.active = sel[0]
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, nome), export_format='GLB', use_selection=True, export_materials='EXPORT',
                              export_texcoords=True, export_normals=True, export_yup=True, export_apply=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'cinema.blend'))
if 'esporta' in FASI:
    esporta([o for o in objs.values() if o['gruppo'].startswith('f_')], 'foyer_grezzo.glb')
    esporta([o for o in objs.values() if o['gruppo'].startswith('s_')], 'sala_grezza.glb')
    for o in polt: o.hide_render = False
    esporta(polt, 'poltrona_grezza.glb')
    print('ESPORTATO', flush=True)
print('FINE', flush=True)
