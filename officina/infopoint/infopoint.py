# Info point (Tutto F1) — costruisce l'interno in Blender, cuoce la luce (giorno e sera), esporta la sala e fa i panorami.
# Dalla tavola d'interni approvata (22/12/2026): padiglione 10 x 7 m, nero e legno; travi di legno lamellare incrociate da travi d'acciaio nero,
# parete di fondo in listelli di legno, bancone curvo bianco con fascia rossa, 4 totem, schermo delle notizie, conto alla rovescia, mappa della piazza.
# Coordinate del sito (three.js): x a destra, y in alto, z verso l'ingresso (la fontana).
# Uso: python3 infopoint.py -- cartella_uscita [campioni] [1 = solo geometria | a = anteprime | p = solo panorami]
# Variabili: PH (trame), PH_MOD (modelli Poly Haven), GPU=1 per cuocere con la scheda video, RIMB (rimbalzi).
import bpy, bmesh, json, math, sys, os
import numpy as np
from mathutils import Vector, Euler

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else '/home/claude/ip/cotta'; SAMPLES = int(argv[1]) if len(argv) > 1 else 64
SOLO_GEO = len(argv) > 2 and argv[2] == '1'; ANTEPRIMA = len(argv) > 2 and argv[2] == 'a'; SOLO_PANO = len(argv) > 2 and argv[2] == 'p'
QUI = os.path.dirname(os.path.abspath(__file__))
PH = os.environ.get('PH', os.path.join(QUI, 'ph')); PH_MOD = os.environ.get('PH_MOD', os.path.join(QUI, '..', 'ph', 'mod'))
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
def B(x, y, z): return Vector((x, -z, y))
LX, LZ, HG = 5.0, 3.5, 3.8            # mezza larghezza, mezza profondità, altezza del soffitto

# ------------------------------------------------------------------ materiali
MAT = {}
def tex_node(m, path, rep, srgb=True):
    nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True)
    if not srgb: t.image.colorspace_settings.name = 'Non-Color'
    uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (rep, rep, 1)
    nt.links.new(uv.outputs['UV'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], t.inputs['Vector']); return t
def mat(nome, col, rough=0.6, metal=0.0, tex=None, rep=0.5, emis=None, forza=0.0, tinta=None):
    if nome in MAT: return MAT[nome]
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if tex:
        t = tex_node(m, f'{PH}/{tex}/diff.jpg', rep)
        if tinta:
            mix = nt.nodes.new('ShaderNodeMixRGB'); mix.blend_type = 'MULTIPLY'; mix.inputs['Fac'].default_value = 1.0
            mix.inputs['Color2'].default_value = (*tinta, 1); nt.links.new(t.outputs['Color'], mix.inputs['Color1']); nt.links.new(mix.outputs['Color'], b.inputs['Base Color'])
        else: nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
        r = tex_node(m, f'{PH}/{tex}/rough.jpg', rep, False); nt.links.new(r.outputs['Color'], b.inputs['Roughness'])
    if emis:
        b.inputs['Emission Color'].default_value = (*emis, 1); b.inputs['Emission Strength'].default_value = forza
    MAT[nome] = m; return m
M = {
 'resina': mat('resina', (0.80, 0.76, 0.70), 0.32),
 'legno': mat('legno', (0.62, 0.45, 0.28), 0.55, tex='oak_veneer_01', rep=0.6),
 'trave': mat('trave', (0.62, 0.45, 0.28), 0.55, tex='oak_veneer_01', rep=0.9, tinta=(1.08, 1.02, 0.95)),
 'nero': mat('nero', (0.022, 0.022, 0.024), 0.42, metal=0.5),
 'nero_opaco': mat('nero_opaco', (0.03, 0.03, 0.032), 0.7),
 'bianco': mat('bianco', (0.86, 0.85, 0.83), 0.35),
 'soffitto': mat('soffitto', (0.88, 0.86, 0.82), 0.85),
 'rosso': mat('rosso', (0.62, 0.03, 0.03), 0.45),
 'rosso_luce': mat('rosso_luce', (0.8, 0.05, 0.05), 0.4, emis=(1.0, 0.06, 0.05), forza=6.0),
 'pannello': mat('pannello', (1.0, 0.95, 0.86), 0.5, emis=(1.0, 0.86, 0.66), forza=2.2),
 'schermo': mat('schermo', (0.02, 0.04, 0.09), 0.3, emis=(0.18, 0.3, 0.62), forza=2.0),
 'acciaio': mat('acciaio', (0.55, 0.56, 0.58), 0.3, metal=0.5),
 'carta': mat('carta', (0.9, 0.88, 0.84), 0.85), 'carta_rossa': mat('carta_rossa', (0.7, 0.1, 0.1), 0.8), 'carta_blu': mat('carta_blu', (0.12, 0.25, 0.55), 0.8),
 'vetro': mat('vetro', (0.9, 0.95, 0.95), 0.05),
 'pietra': mat('pietra', (0.62, 0.6, 0.56), 0.85), 'facciata': mat('facciata', (0.82, 0.78, 0.7), 0.9), 'prato': mat('prato', (0.18, 0.3, 0.1), 0.95),
}
M['vetro'].node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 1.0
M['vetro'].node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value = 1.05

# ------------------------------------------------------------------ oggetti
class Ogg:
    def __init__(s, nome, gruppo): s.nome, s.gruppo, s.bm, s.mats = nome, gruppo, bmesh.new(), []
    def mi(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def faccia(s, pts, m, norm=None):
        vs = [s.bm.verts.new(B(*p)) for p in pts]; f = s.bm.faces.new(vs); f.material_index = s.mi(m)
        if norm is not None:
            f.normal_update()
            if f.normal.dot(B(*norm)) < 0: f.normal_flip()
        return f
    def scatola(s, cx, cy, cz, w, h, d, m, rot=0.0, facce=('+x', '-x', '+y', '-y', '+z', '-z'), rx=0.0):
        c, sn = math.cos(rot), math.sin(rot); cr, sr = math.cos(rx), math.sin(rx)
        def p(dx, dy, dz):
            dy, dz = dy * cr - dz * sr, dy * sr + dz * cr
            return (cx + dx * c + dz * sn, cy + dy, cz - dx * sn + dz * c)
        def n(nx, ny, nz):
            ny, nz = ny * cr - nz * sr, ny * sr + nz * cr
            return (nx * c + nz * sn, ny, -nx * sn + nz * c)
        hw, hh, hd = w / 2, h / 2, d / 2
        F = {'+x': [(hw, -hh, -hd), (hw, -hh, hd), (hw, hh, hd), (hw, hh, -hd)], '-x': [(-hw, -hh, hd), (-hw, -hh, -hd), (-hw, hh, -hd), (-hw, hh, hd)],
             '+y': [(-hw, hh, -hd), (hw, hh, -hd), (hw, hh, hd), (-hw, hh, hd)], '-y': [(-hw, -hh, hd), (hw, -hh, hd), (hw, -hh, -hd), (-hw, -hh, -hd)],
             '+z': [(-hw, -hh, hd), (hw, -hh, hd), (hw, hh, hd), (-hw, hh, hd)], '-z': [(hw, -hh, -hd), (-hw, -hh, -hd), (-hw, hh, -hd), (hw, hh, -hd)]}
        N = {'+x': (1, 0, 0), '-x': (-1, 0, 0), '+y': (0, 1, 0), '-y': (0, -1, 0), '+z': (0, 0, 1), '-z': (0, 0, -1)}
        for k in facce: s.faccia([p(*v) for v in F[k]], m, n(*N[k]))
    def cilindro(s, cx, cy, cz, r, l, m, seg=16, tappi=True):
        ang = [2 * math.pi * i / seg for i in range(seg)]
        for i in range(seg):
            a0, a1 = ang[i], ang[(i + 1) % seg]; am = (a0 + a1) / 2
            s.faccia([(cx + r * math.cos(a0), cy - l / 2, cz + r * math.sin(a0)), (cx + r * math.cos(a1), cy - l / 2, cz + r * math.sin(a1)),
                      (cx + r * math.cos(a1), cy + l / 2, cz + r * math.sin(a1)), (cx + r * math.cos(a0), cy + l / 2, cz + r * math.sin(a0))], m, (math.cos(am), 0, math.sin(am)))
        if tappi:
            for t, ny in ((-l / 2, -1), (l / 2, 1)): s.faccia([(cx + r * math.cos(a), cy + t, cz + r * math.sin(a)) for a in ang], m, (0, ny, 0))
    def chiudi(s):
        me = bpy.data.meshes.new(s.nome); s.bm.normal_update(); s.bm.to_mesh(me); s.bm.free()
        for m in s.mats: me.materials.append(m)
        o = bpy.data.objects.new(s.nome, me); sc.collection.objects.link(o); o['gruppo'] = s.gruppo; return o

pav, par, tet, arr, vet, est, sch = (Ogg('pavimento', 'pavimento'), Ogg('pareti', 'pareti'), Ogg('tetto', 'tetto'), Ogg('arredo', 'arredo'),
                                    Ogg('vetri', 'vetri'), Ogg('esterno', 'esterno'), Ogg('schermi', 'schermi'))
POSTI = {'schermi': [], 'modelli': [], 'totem': [], 'luci': []}
# pavimento in resina chiara
pav.faccia([(-LX, 0, LZ), (LX, 0, LZ), (LX, 0, -LZ), (-LX, 0, -LZ)], M['resina'], (0, 1, 0))
# parete di fondo: fondo nero e listelli verticali di legno
par.faccia([(-LX, 0, -LZ), (LX, 0, -LZ), (LX, HG, -LZ), (-LX, HG, -LZ)], M['nero_opaco'], (0, 0, 1))
k = 0; x = -LX + 0.08
while x < LX - 0.05:
    arr.scatola(x, HG / 2, -LZ + 0.035, 0.095, HG, 0.07, M['legno'], facce=('+x', '-x', '+z')); x += 0.165; k += 1
# vetrate: davanti (porta scorrevole al centro), fianchi; montanti neri ogni 1,6 m circa; zoccolo e architrave neri
def vetrata(pts_x, z=None, x=None, nz=0, nx=0):
    pass
YV0, YV1 = 0.12, HG - 0.35
for sx in (-1, 1):                                         # fianchi in vetro (vetro unico, montanti neri)
    xx = sx * LX
    vet.faccia([(xx, YV0, -LZ), (xx, YV0, LZ), (xx, YV1, LZ), (xx, YV1, -LZ)], M['vetro'], (-sx, 0, 0))
    for zz in np.linspace(-LZ, LZ, 5): arr.scatola(xx - sx * 0.04, HG / 2, zz, 0.12, HG, 0.12, M['nero'])
    arr.scatola(xx - sx * 0.04, YV0 / 2, 0, 0.12, YV0, 2 * LZ, M['nero']); arr.scatola(xx - sx * 0.04, (YV1 + HG) / 2, 0, 0.12, HG - YV1, 2 * LZ, M['nero'])
zf = LZ
vet.faccia([(-LX, YV0, zf), (LX, YV0, zf), (LX, YV1, zf), (-LX, YV1, zf)], M['vetro'], (0, 0, -1))
for xx in (-LX, -3.3, -1.65, -0.8, 0.0, 0.8, 1.65, 3.3, LX): arr.scatola(xx, HG / 2, zf - 0.04, 0.1 if abs(xx) < 1 else 0.12, HG, 0.12, M['nero'])
arr.scatola(0, YV0 / 2, zf - 0.04, 2 * LX, YV0, 0.12, M['nero']); arr.scatola(0, (YV1 + HG) / 2, zf - 0.04, 2 * LX, HG - YV1, 0.12, M['nero'])
for sx in (-1, 1): arr.scatola(sx * 0.14, 1.1, zf - 0.12, 0.03, 0.9, 0.03, M['acciaio'])       # maniglie
# soffitto: intonaco chiaro, 6 travi di legno lamellare (da davanti a dietro) incrociate da 2 travi d'acciaio nero, pannelli luminosi tra le travi
tet.faccia([(-LX, HG, -LZ), (LX, HG, -LZ), (LX, HG, LZ), (-LX, HG, LZ)], M['soffitto'], (0, -1, 0))
XT = [-LX + 0.75 + i * (2 * LX - 1.5) / 5 for i in range(6)]
for xx in XT: tet.scatola(xx, HG - 0.17, 0, 0.22, 0.34, 2 * LZ, M['trave'], facce=('+x', '-x', '-y', '+z', '-z'))
for zz in (-1.25, 1.35): tet.scatola(0, HG - 0.2, zz, 2 * LX, 0.26, 0.16, M['nero'], facce=('-y', '+z', '-z', '+x', '-x'))
for i in range(5):
    x0, x1 = XT[i] + 0.11, XT[i + 1] - 0.11
    for (z0, z1) in ((-LZ + 0.35, -1.33), (-1.17, 1.27), (1.43, LZ - 0.35)):
        tet.faccia([((x0 + x1) / 2 - 0.55, HG - 0.012, z0 + 0.15), ((x0 + x1) / 2 + 0.55, HG - 0.012, z0 + 0.15), ((x0 + x1) / 2 + 0.55, HG - 0.012, z1 - 0.15), ((x0 + x1) / 2 - 0.55, HG - 0.012, z1 - 0.15)], M['pannello'], (0, -1, 0))
        POSTI['luci'].append({'x': (x0 + x1) / 2, 'z': (z0 + z1) / 2, 'w': 1.1, 'd': z1 - z0 - 0.3})
# BANCONE curvo bianco (concavo verso il fondo), fascia rossa luminosa, piano bianco, due monitor
CB, RB, A0 = (0.0, -1.0), 2.0, math.radians(52)
NS = 22; ang = [-A0 + 2 * A0 * i / NS for i in range(NS + 1)]
def pc(a, r, y): return (CB[0] + r * math.sin(a), y, CB[1] + r * math.cos(a))
for i in range(NS):
    a0, a1 = ang[i], ang[i + 1]; am = (a0 + a1) / 2
    for (r, nrm) in ((RB, 1), (RB - 0.55, -1)):
        arr.faccia([pc(a0, r, 0.06), pc(a1, r, 0.06), pc(a1, r, 1.02), pc(a0, r, 1.02)], M['bianco'], (nrm * math.sin(am), 0, nrm * math.cos(am)))
    arr.faccia([pc(a0, RB + 0.04, 1.02), pc(a1, RB + 0.04, 1.02), pc(a1, RB - 0.6, 1.02), pc(a0, RB - 0.6, 1.02)], M['bianco'], (0, 1, 0))
    arr.faccia([pc(a0, RB + 0.04, 1.06), pc(a1, RB + 0.04, 1.06), pc(a1, RB - 0.6, 1.06), pc(a0, RB - 0.6, 1.06)], M['bianco'], (0, 1, 0))
    arr.faccia([pc(a0, RB + 0.04, 1.02), pc(a1, RB + 0.04, 1.02), pc(a1, RB + 0.04, 1.06), pc(a0, RB + 0.04, 1.06)], M['bianco'], (math.sin(am), 0, math.cos(am)))
    arr.faccia([pc(a0, RB + 0.012, 0.74), pc(a1, RB + 0.012, 0.74), pc(a1, RB + 0.012, 0.81), pc(a0, RB + 0.012, 0.81)], M['rosso_luce'], (math.sin(am), 0, math.cos(am)))
    arr.faccia([pc(a0, RB, 0.0), pc(a1, RB, 0.0), pc(a1, RB - 0.04, 0.06), pc(a0, RB - 0.04, 0.06)], M['nero_opaco'], (math.sin(am), 0.3, math.cos(am)))
for s_ in (-1, 1):
    a = A0 * s_
    arr.faccia([pc(a, RB, 0.0), pc(a, RB - 0.55, 0.0), pc(a, RB - 0.55, 1.02), pc(a, RB, 1.02)], M['bianco'], (s_ * math.cos(a), 0, -s_ * math.sin(a)))
for s_ in (-0.32, 0.32):                                   # monitor del personale: guardano verso il fondo (si vedono di spalle dall'ingresso)
    x, y, z = pc(s_, RB - 0.38, 1.06); r_ = s_ + math.pi
    arr.scatola(x, y + 0.17, z, 0.4, 0.25, 0.03, M['nero'], rot=r_); arr.scatola(x, y + 0.02, z, 0.16, 0.04, 0.12, M['nero'], rot=r_)
    arr.scatola(x, y + 0.06, z, 0.03, 0.09, 0.03, M['nero'], rot=r_)
    sch.scatola(x + 0.017 * math.sin(r_), y + 0.17, z + 0.017 * math.cos(r_), 0.37, 0.22, 0.002, M['schermo'], rot=r_, facce=('+z',))
# parete di fondo: schermo delle notizie e conto alla rovescia (cornici nere, lo schermo lo disegna il sito)
def schermo(id_, x, y, z, w, h, rot=0.0, cornice=0.06, prof=0.08):
    c, s_ = math.cos(rot), math.sin(rot)
    arr.scatola(x - s_ * prof / 2, y, z - c * prof / 2 + 0.0, w + 2 * cornice, h + 2 * cornice, prof, M['nero'], rot=rot)
    sch.scatola(x + s_ * 0.002, y, z + c * 0.002, w, h, 0.002, M['schermo'], rot=rot, facce=('+z',))
    POSTI['schermi'].append({'id': id_, 'x': round(x + s_ * 0.006, 4), 'y': y, 'z': round(z + c * 0.006, 4), 'w': w, 'h': h, 'rot': rot})
schermo('notizie', -0.9, 2.42, -LZ + 0.16, 3.6, 2.0)
schermo('conto', 3.05, 2.42, -LZ + 0.16, 1.7, 1.05)
# 4 totem touch davanti al fondo
NOMI_T = ['risultati', 'calendario', 'meteo', 'biglietti']
for i, nid in enumerate(NOMI_T):
    x, z = -2.85 + i * 1.9, -2.55
    arr.scatola(x, 0.02, z, 0.62, 0.04, 0.42, M['nero'])
    arr.scatola(x, 0.62, z, 0.5, 1.16, 0.26, M['nero'])
    rx = -0.42
    arr.scatola(x, 1.42, z + 0.06, 0.6, 0.86, 0.08, M['nero'], rx=rx)
    cy, cz = 1.42 + 0.044 * math.sin(rx) * -1, z + 0.06 + 0.044 * math.cos(rx)
    sch.scatola(x, cy, cz, 0.52, 0.76, 0.002, M['schermo'], rx=rx, facce=('+z',))
    POSTI['schermi'].append({'id': 'totem_' + nid, 'x': x, 'y': round(cy + 0.003 * -math.sin(rx), 4), 'z': round(cz + 0.003 * math.cos(rx), 4), 'w': 0.52, 'h': 0.76, 'rot': 0.0, 'rx': rx})
    POSTI['totem'].append({'id': nid, 'x': x, 'z': z})
# parete sinistra: muro nero (dentro il vetro) con la mappa luminosa della piazza e l'elenco dei musei; panca rossa sotto
xm = -LX + 0.22
arr.scatola(xm, HG / 2 - 0.15, -0.6, 0.18, HG - 0.3, 5.0, M['nero_opaco'])
schermo('mappa', xm + 0.1, 1.95, -1.15, 2.9, 1.75, rot=math.pi / 2, cornice=0.05, prof=0.04)
schermo('elenco', xm + 0.1, 1.95, 1.05, 1.1, 1.75, rot=math.pi / 2, cornice=0.05, prof=0.04)
arr.scatola(xm + 0.45, 0.22, -1.15, 0.5, 0.06, 2.4, M['nero'])
arr.scatola(xm + 0.45, 0.36, -1.15, 0.5, 0.22, 2.4, M['rosso'])
for zz in (-2.2, -0.1): arr.scatola(xm + 0.45, 0.11, zz, 0.42, 0.22, 0.06, M['nero'])
# parete destra: espositore dei depliant
xe, ze = LX - 0.35, -1.0
arr.scatola(xe, 0.8, ze, 0.3, 1.6, 0.9, M['nero'], facce=('-x', '+x', '+y', '+z', '-z'))
for r_ in range(4):
    for c_ in range(3):
        y = 0.45 + r_ * 0.34; z = ze - 0.28 + c_ * 0.28
        arr.scatola(xe - 0.16, y + 0.12, z, 0.02, 0.26, 0.21, [M['carta'], M['carta_rossa'], M['carta_blu']][(r_ + c_) % 3], rx=0.0)
        arr.scatola(xe - 0.19, y, z, 0.06, 0.02, 0.24, M['nero'])
# tavolini alti con sgabelli rossi, vicino alle vetrate davanti
for (tx, tz) in ((-3.3, 2.1), (3.3, 2.1)):
    arr.cilindro(tx, 1.06, tz, 0.36, 0.04, M['bianco'], seg=20); arr.cilindro(tx, 0.53, tz, 0.035, 1.02, M['nero'], seg=8); arr.cilindro(tx, 0.012, tz, 0.24, 0.024, M['nero'], seg=16)
    for a in (0.5, 2.6):
        sx_, sz_ = tx + 0.62 * math.cos(a), tz + 0.62 * math.sin(a)
        arr.cilindro(sx_, 0.76, sz_, 0.19, 0.06, M['rosso'], seg=16); arr.cilindro(sx_, 0.38, sz_, 0.025, 0.74, M['nero'], seg=8)
        arr.cilindro(sx_, 0.012, sz_, 0.17, 0.024, M['nero'], seg=14); arr.cilindro(sx_, 0.32, sz_, 0.15, 0.015, M['nero'], seg=14, tappi=False)
# piante (Poly Haven, CC0)
POSTI['modelli'] += [{'nome': 'potted_plant_02', 'x': -4.45, 'y': 0.0, 'z': -2.95, 'rot': 0.4, 's': 1.2}, {'nome': 'potted_plant_02', 'x': 4.45, 'y': 0.0, 'z': -2.95, 'rot': -0.7, 's': 1.15},
                     {'nome': 'potted_plant_02', 'x': -4.5, 'y': 0.0, 'z': 3.0, 'rot': 1.2, 's': 1.0}, {'nome': 'potted_plant_02', 'x': 4.5, 'y': 0.0, 'z': 3.0, 'rot': 2.0, 's': 1.05}]
# esterno: la piazza in pietra, il prato e le facciate lontane (per la luce e per quello che si vede dai vetri)
est.faccia([(-40, -0.02, -40), (40, -0.02, -40), (40, -0.02, 40), (-40, -0.02, 40)], M['pietra'], (0, 1, 0))
for (a, b_, c_, d_) in (((-40, 0, -40), (40, 0, -40), (40, 12, -40), (-40, 12, -40)),):
    est.faccia([a, b_, c_, d_], M['facciata'], (0, 0, 1))
est.faccia([(-LX - 0.2, HG, -LZ - 0.2), (LX + 0.2, HG, -LZ - 0.2), (LX + 0.2, HG, LZ + 0.2), (-LX - 0.2, HG, LZ + 0.2)], M['nero_opaco'], (0, 1, 0))
est.faccia([(-LX - 0.2, 0, -LZ - 0.05), (LX + 0.2, 0, -LZ - 0.05), (LX + 0.2, HG, -LZ - 0.05), (-LX - 0.2, HG, -LZ - 0.05)], M['nero_opaco'], (0, 0, -1))
# tetto a sbalzo visto da dentro (la pensilina oltre le vetrate)
est.faccia([(-LX - 0.7, HG + 0.02, LZ), (LX + 0.7, HG + 0.02, LZ), (LX + 0.7, HG + 0.02, LZ + 0.75), (-LX - 0.7, HG + 0.02, LZ + 0.75)], M['legno'], (0, -1, 0))

objs = {o.nome: o.chiudi() for o in (pav, par, tet, arr, vet, est, sch)}
def importa(nome, x, y, z, rot, s):
    prima = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f'{PH_MOD}/{nome}/{nome}.gltf')
    nuovi = [o for o in bpy.data.objects if o not in prima]
    radice = bpy.data.objects.new('mod_' + nome, None); sc.collection.objects.link(radice)
    for o in nuovi:
        if o.parent is None: o.parent = radice
        o['gruppo'] = 'modello'
    radice.location = B(x, y, z); radice.rotation_euler = Euler((0, 0, rot)); radice.scale = (s, s, s); radice['gruppo'] = 'modello'
    return radice
for m_ in POSTI['modelli']: importa(m_['nome'], m_['x'], m_['y'], m_['z'], m_['rot'], m_['s'])

for o in objs.values():
    me = o.data; uv0 = me.uv_layers.new(name='UVMap'); me.uv_layers.new(name='lm')
    for poly in me.polygons:
        n = poly.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            uv0.data[li].uv = (v.x, v.y) if ax == 2 else ((v.y, v.z) if ax == 0 else (v.x, v.z))
json.dump(POSTI, open(os.path.join(OUT, 'posti.json'), 'w'), indent=1)
GRUPPI = {'pavimento': (1024, 720), 'pareti': (1024, 512), 'tetto': (1024, 1024), 'arredo': (2048, 2048)}
for g in GRUPPI:
    o = objs[g]; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    o.data.uv_layers.active = o.data.uv_layers['lm']
    if g in ('pavimento', 'pareti'):
        me = o.data; uv = me.uv_layers['lm']
        for poly in me.polygons:
            for li in poly.loop_indices:
                v = me.vertices[me.loops[li].vertex_index].co   # Blender: x, y = -z sito, z = y sito
                u = 0.004 + 0.992 * (v.x + LX) / (2 * LX)
                w = (v.y + LZ) / (2 * LZ) if g == 'pavimento' else v.z / HG
                uv.data[li].uv = (u, 0.004 + 0.992 * w)
    else:
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.003, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
        bpy.ops.uv.pack_islands(margin=0.003, rotate=True)
        bpy.ops.object.mode_set(mode='OBJECT')
    o.data.uv_layers['UVMap'].active_render = True
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'infopoint.blend'))
print('GEOMETRIA PRONTA', {k: len(v.data.polygons) for k, v in objs.items()}, flush=True)
if SOLO_GEO: sys.exit(0)

# ------------------------------------------------------------------ luci: giorno e sera
def mondo(col, forza):
    w = bpy.data.worlds.new('mondo'); w.use_nodes = True; bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (*col, 1); bg.inputs['Strength'].default_value = forza; sc.world = w
def luci(sera):
    for o in [o for o in bpy.data.objects if o.get('luce')]: bpy.data.objects.remove(o)
    def add(tipo, nome, pos, energia, col, **kw):
        l = bpy.data.lights.new(nome, tipo); l.energy = energia; l.color = col
        for k_, v in kw.items(): setattr(l, k_, v)
        o = bpy.data.objects.new(nome, l); sc.collection.objects.link(o); o.location = B(*pos); o['luce'] = True; return o
    M['pannello'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 3.2 if sera else 1.6
    if not sera:
        mondo((0.62, 0.72, 0.88), 1.6)
        s = add('SUN', 'sole', (0, 20, 30), 4.0, (1.0, 0.95, 0.86), angle=math.radians(1.5))
        s.rotation_euler = Euler((math.radians(50), 0, math.radians(-150)))
        for (cx, cz, w, h, rot) in ((0, LZ + 0.5, 2 * LX, YV1 - YV0, 0), (-LX - 0.5, 0, 2 * LZ, YV1 - YV0, -90), (LX + 0.5, 0, 2 * LZ, YV1 - YV0, 90)):
            a = add('AREA', 'cielo', (cx, (YV0 + YV1) / 2, cz), 240 * w * h / 20, (0.85, 0.9, 1.0), shape='RECTANGLE', size=w, size_y=h)
            a.rotation_euler = Euler((math.radians(-90), 0, math.radians(rot)))
    else:
        mondo((0.02, 0.03, 0.06), 0.25)
        add('POINT', 'lampione1', (-7, 4.2, 8), 600, (1.0, 0.8, 0.55), shadow_soft_size=0.3)
        add('POINT', 'lampione2', (7, 4.2, 8), 600, (1.0, 0.8, 0.55), shadow_soft_size=0.3)

GPU = os.environ.get('GPU') == '1'
sc.render.engine = 'CYCLES'; sc.cycles.samples = SAMPLES
if GPU:
    sc.cycles.device = 'GPU'; p_ = bpy.context.preferences.addons['cycles'].preferences
    for t_ in ('OPTIX', 'CUDA'):
        try:
            p_.compute_device_type = t_; p_.get_devices()
            if [d for d in p_.devices if d.type == t_]: break
        except Exception as e: print('niente', t_, e)
    for d in p_.devices: d.use = (d.type == p_.compute_device_type)
    print('GPU USATA:', p_.compute_device_type, [d.name for d in p_.devices if d.use], flush=True)
else:
    sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
R = int(os.environ.get('RIMB', '4'))
sc.cycles.max_bounces = R; sc.cycles.diffuse_bounces = max(2, R - 1); sc.cycles.glossy_bounces = max(1, R // 2); sc.cycles.transmission_bounces = 3; sc.cycles.transparent_max_bounces = 4
sc.render.bake.margin = 6; sc.render.bake.margin_type = 'EXTEND'
if ANTEPRIMA:
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.lens = 16; sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.view_settings.view_transform = 'AgX'
    for momento in ('giorno', 'sera'):
        luci(momento == 'sera')
        for nome, pos, rotd in (('ingresso', (0, 1.65, 3.1), (86, 0, 0)), ('fondo', (-2.0, 1.65, 1.2), (86, 0, -20)), ('sinistra', (2.0, 1.65, 0.3), (86, 0, 80)), ('vetrate', (0.0, 1.65, -2.0), (86, 0, 180))):
            cam.location = B(*pos); cam.rotation_euler = Euler((math.radians(rotd[0]), 0, math.radians(rotd[2])))
            sc.render.filepath = os.path.join(OUT, f'ant_{momento}_{nome}.png'); bpy.ops.render.render(write_still=True)
            print('ANTEPRIMA', momento, nome, flush=True)
    sys.exit(0)
IMG = {}
for g, (W, H) in GRUPPI.items():
    img = bpy.data.images.new('lm_' + g, W, H, float_buffer=True, alpha=False); IMG[g] = img
    for sl in objs[g].material_slots:
        orig = sl.material.name; m = sl.material.copy(); sl.material = m; m['originale'] = orig
        n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = img
        uvn = m.node_tree.nodes.new('ShaderNodeUVMap'); uvn.uv_map = 'lm'; m.node_tree.links.new(uvn.outputs['UV'], n.inputs['Vector'])
        m.node_tree.nodes.active = n
import time
for momento in (() if SOLO_PANO else ('giorno', 'sera')):
    luci(momento == 'sera')
    for g, (W, H) in GRUPPI.items():
        bpy.ops.object.select_all(action='DESELECT'); o = objs[g]; o.select_set(True); o.data.uv_layers.active = o.data.uv_layers['lm']
        bpy.context.view_layer.objects.active = o; t0 = time.time()
        print('CUOCIO', momento, g, W, H, flush=True)
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=6, use_clear=True)
        a = np.empty(W * H * 4, dtype=np.float32); IMG[g].pixels.foreach_get(a)
        np.save(os.path.join(OUT, f'{momento}_lm_{g}.npy'), a.reshape(H, W, 4)[:, :, :3])
        print('FATTO', momento, g, '%.1f s' % (time.time() - t0), float(np.percentile(a.reshape(-1, 4)[:, 0], 99)), flush=True)
for o in objs.values():
    for sl in o.material_slots:
        m = sl.material
        if m.get('originale') and m.get('originale') != m.name:
            base = bpy.data.materials.get(m['originale'])
            if base: sl.material = base
def esporta(nomi, file):
    bpy.ops.object.select_all(action='DESELECT')
    for n in nomi:
        o = bpy.data.objects[n]; o.select_set(True)
        if o.type == 'MESH' and 'UVMap' in o.data.uv_layers: o.data.uv_layers.active = o.data.uv_layers['UVMap']
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, file), export_format='GLB', use_selection=True, export_materials='EXPORT',
                              export_texcoords=True, export_normals=True, export_yup=True, export_apply=True, export_image_format='WEBP')
if not SOLO_PANO: esporta(['pavimento', 'pareti', 'tetto', 'arredo', 'vetri', 'esterno'], 'sala_grezza.glb')
print('ESPORTATO', flush=True)
# ------------------------------------------------------------------ vista HD: panorami a 360°, giorno e sera
PANO = [('ingresso', 0.0, 1.65, 2.7), ('centro', 2.2, 1.65, -0.2)]
cam = bpy.data.objects.new('cam_pano', bpy.data.cameras.new('cam_pano')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'PANO'
try: cam.data.panorama_type = 'EQUIRECTANGULAR'
except Exception: cam.data.cycles.panorama_type = 'EQUIRECTANGULAR'
sc.render.resolution_x, sc.render.resolution_y = int(os.environ.get('PANO_W', '3072')), int(os.environ.get('PANO_W', '3072')) // 2
sc.cycles.samples = int(os.environ.get('PANO_SPP', '64')); sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.view_settings.view_transform = 'AgX'; sc.render.image_settings.file_format = 'PNG'
for momento in ('giorno', 'sera'):
    luci(momento == 'sera')
    sc.view_settings.exposure = float(os.environ.get('PANO_EXP_' + momento.upper(), '1.2' if momento == 'giorno' else '0.8'))
    for nome, x, y, z in PANO:
        cam.location = B(x, y, z); cam.rotation_euler = Euler((math.radians(90), 0, 0))
        sc.render.filepath = os.path.join(OUT, f'pano_{momento}_{nome}.png'); bpy.ops.render.render(write_still=True)
        print('PANORAMA', momento, nome, flush=True)
print('TUTTO FINITO', flush=True)
