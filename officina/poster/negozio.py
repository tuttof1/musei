# Negozio dei poster (Tutto F1) — costruisce la bottega in Blender, cuoce la luce (giorno e sera) ed esporta.
# Coordinate del sito (three.js): x a destra, y in alto, z verso l'ingresso. Bottega 14 x 11 m, tetto a falde (3,2 m alla gronda, 5,6 m al colmo).
# Uso: python3.11 negozio.py -- cartella_uscita [campioni] [solo_geometria]
import bpy, bmesh, json, math, sys, os
import numpy as np
from mathutils import Vector, Euler

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else '/home/claude/lp/cotta'; SAMPLES = int(argv[1]) if len(argv) > 1 else 64
SOLO_GEO = len(argv) > 2 and argv[2] == '1'
ANTEPRIMA = len(argv) > 2 and argv[2] == 'a'
SOLO_PANO = len(argv) > 2 and argv[2] == 'p'
PH = '/home/claude/lp/ph'
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
def B(x, y, z): return Vector((x, -z, y))

LX, LZ, HG, HC = 7.0, 5.5, 3.2, 5.6          # mezza larghezza, mezza profondità, gronda, colmo
def tetto_y(x): return HG + (HC - HG) * (1 - abs(x) / LX)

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
 'parquet': mat('parquet', (0.42, 0.27, 0.15), 0.55, tex='old_wood_floor', rep=0.5),
 'intonaco': mat('intonaco', (0.93, 0.88, 0.76), 0.9, tex='beige_wall_001', rep=0.4, tinta=(1.0, 0.95, 0.84)),
 'zoccolo': mat('zoccolo', (0.05, 0.12, 0.085), 0.5),
 'tavole_tetto': mat('tavole_tetto', (0.5, 0.36, 0.22), 0.7, tex='roof_planks', rep=0.5),
 'travi': mat('travi', (0.28, 0.17, 0.09), 0.6, tex='dark_wooden_planks', rep=0.6),
 'legno': mat('legno', (0.36, 0.22, 0.12), 0.45, tex='wood_table_worn', rep=0.8),
 'legno_chiaro': mat('legno_chiaro', (0.62, 0.42, 0.25), 0.5, tex='wood_table_worn', rep=0.8, tinta=(1.25, 1.15, 1.0)),
 'cornice': mat('cornice', (0.22, 0.13, 0.07), 0.4),
 'filetto': mat('filetto', (0.83, 0.69, 0.22), 0.35, metal=0.5),
 'ottone': mat('ottone', (0.83, 0.69, 0.22), 0.3, metal=0.5),
 'cartone': mat('cartone', (0.66, 0.52, 0.36), 0.8),
 'carta': mat('carta', (0.92, 0.9, 0.84), 0.85),
 'carta_rossa': mat('carta_rossa', (0.78, 0.16, 0.16), 0.8),
 'carta_blu': mat('carta_blu', (0.15, 0.32, 0.62), 0.8),
 'carta_gialla': mat('carta_gialla', (0.83, 0.68, 0.22), 0.8),
 'verde': mat('verde', (0.11, 0.24, 0.18), 0.45),
 'fondo_poster': mat('fondo_poster', (0.8, 0.78, 0.72), 0.8),
 'nero': mat('nero', (0.03, 0.03, 0.03), 0.6),
 'vetro': mat('vetro', (0.9, 0.95, 0.95), 0.05),
 'strada': mat('strada', (0.45, 0.44, 0.42), 0.9),
 'facciata': mat('facciata', (0.82, 0.78, 0.7), 0.9),
}
M['vetro'].node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 1.0
M['vetro'].node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value = 1.05

# ------------------------------------------------------------------ oggetti
class Ogg:
    def __init__(s, nome, gruppo):
        s.nome, s.gruppo, s.bm, s.mats = nome, gruppo, bmesh.new(), []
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
            dy, dz = dy * cr - dz * sr, dy * sr + dz * cr          # inclinazione attorno all'asse x locale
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
    def cilindro(s, cx, cy, cz, r, l, m, asse='y', seg=14, rot=0.0):
        # cilindro chiuso; asse 'y' verticale, 'x' o 'z' orizzontale (rot: giro attorno a y)
        c, sn = math.cos(rot), math.sin(rot)
        def p(a, b, t):
            if asse == 'y': dx, dy, dz = a, t, b
            elif asse == 'x': dx, dy, dz = t, a, b
            else: dx, dy, dz = a, b, t
            return (cx + dx * c + dz * sn, cy + dy, cz - dx * sn + dz * c)
        ang = [2 * math.pi * i / seg for i in range(seg)]
        for i in range(seg):
            a0, a1 = ang[i], ang[(i + 1) % seg]
            q = [p(r * math.cos(a0), r * math.sin(a0), -l / 2), p(r * math.cos(a1), r * math.sin(a1), -l / 2), p(r * math.cos(a1), r * math.sin(a1), l / 2), p(r * math.cos(a0), r * math.sin(a0), l / 2)]
            am = (a0 + a1) / 2; nrm = p(math.cos(am), math.sin(am), 0); ctr = p(0, 0, 0)
            s.faccia(q, m, (nrm[0] - ctr[0], nrm[1] - ctr[1], nrm[2] - ctr[2]))
        for t in (-l / 2, l / 2):
            pts = [p(r * math.cos(a), r * math.sin(a), t) for a in ang]
            e = p(0, 0, t * 2); ctr = p(0, 0, 0); s.faccia(pts, m, (e[0] - ctr[0], e[1] - ctr[1], e[2] - ctr[2]))
    def chiudi(s):
        me = bpy.data.meshes.new(s.nome); s.bm.normal_update(); s.bm.to_mesh(me); s.bm.free()
        for m in s.mats: me.materials.append(m)
        o = bpy.data.objects.new(s.nome, me); sc.collection.objects.link(o); o['gruppo'] = s.gruppo; return o

pav, par, tet, arr, vet, est = Ogg('pavimento', 'pavimento'), Ogg('pareti', 'pareti'), Ogg('tetto', 'tetto'), Ogg('arredo', 'arredo'), Ogg('vetri', 'vetri'), Ogg('esterno', 'esterno')
# pavimento
pav.faccia([(-LX, 0, LZ), (LX, 0, LZ), (LX, 0, -LZ), (-LX, 0, -LZ)], M['parquet'], (0, 1, 0))
# pareti laterali (x = ±7), di fondo (z = -5,5) e frontimpi
for sx in (-1, 1):
    x = sx * LX
    par.faccia([(x, 0, -LZ), (x, 0, LZ), (x, HG, LZ), (x, HG, -LZ)], M['intonaco'], (-sx, 0, 0))
def muro_z(z, nz, aperture=()):
    # muro a z costante, con le aperture [x0, x1, y0, y1]; diviso a strisce verticali
    xs = sorted({-LX, LX, *[a[0] for a in aperture], *[a[1] for a in aperture]})
    for x0, x1 in zip(xs[:-1], xs[1:]):
        xm = (x0 + x1) / 2; buchi = [a for a in aperture if a[0] <= xm <= a[1]]
        ys = [0.0] + [v for a in buchi for v in (a[2], a[3])] + [HG]
        for i in range(0, len(ys), 2):
            if ys[i + 1] > ys[i] + 1e-4: par.faccia([(x0, ys[i], z), (x1, ys[i], z), (x1, ys[i + 1], z), (x0, ys[i + 1], z)], M['intonaco'], (0, 0, nz))
    # timpano
    par.faccia([(-LX, HG, z), (LX, HG, z), (0, HC, z)], M['intonaco'], (0, 0, nz))
PORTA = [-0.9, 0.9, 0.0, 2.55]; VETRINE = [[-5.6, -1.6, 0.55, 2.75], [1.6, 5.6, 0.55, 2.75]]
muro_z(-LZ, 1)
muro_z(LZ, -1, [PORTA] + VETRINE)
# spessore dei vani (mazzette) e infissi verdi
SP = 0.3
for (x0, x1, y0, y1) in [PORTA] + VETRINE:
    for x, nx in ((x0, 1), (x1, -1)): par.faccia([(x, y0, LZ), (x, y0, LZ + SP), (x, y1, LZ + SP), (x, y1, LZ)], M['intonaco'], (nx, 0, 0))
    par.faccia([(x0, y1, LZ), (x1, y1, LZ), (x1, y1, LZ + SP), (x0, y1, LZ + SP)], M['intonaco'], (0, -1, 0))
    if y0 > 0: par.faccia([(x0, y0, LZ), (x0, y0, LZ + SP), (x1, y0, LZ + SP), (x1, y0, LZ)], M['legno'], (0, 1, 0))
    # telaio verde e montanti
    zt = LZ + 0.12
    for x in (x0 + 0.04, x1 - 0.04): arr.scatola(x, (y0 + y1) / 2, zt, 0.08, y1 - y0, 0.08, M['verde'])
    arr.scatola((x0 + x1) / 2, y1 - 0.04, zt, x1 - x0, 0.08, 0.08, M['verde']); arr.scatola((x0 + x1) / 2, y0 + 0.04, zt, x1 - x0, 0.08, 0.08, M['verde'])
    if x1 - x0 > 2:
        for k in (1, 2): arr.scatola(x0 + (x1 - x0) * k / 3, (y0 + y1) / 2, zt, 0.06, y1 - y0, 0.07, M['verde'])
        arr.scatola((x0 + x1) / 2, y1 - 0.55, zt, x1 - x0, 0.05, 0.07, M['verde'])
    else:
        arr.scatola((x0 + x1) / 2, 0.95, zt, x1 - x0, 0.08, 0.07, M['verde']); arr.scatola(0.0, (y0 + y1) / 2, zt, 0.06, y1 - y0, 0.07, M['verde'])
        arr.scatola(-0.12, 1.15, zt - 0.06, 0.03, 0.3, 0.03, M['ottone']); arr.scatola(0.12, 1.15, zt - 0.06, 0.03, 0.3, 0.03, M['ottone'])
    vet.faccia([(x0, y0, zt), (x1, y0, zt), (x1, y1, zt), (x0, y1, zt)], M['vetro'], (0, 0, -1))
# zoccolo di legno verde (pannelli) e battiscopa su tutte le pareti, tranne i vani
def zoccolo(x0, z0, x1, z1, nx, nz, h=0.95):
    L = math.hypot(x1 - x0, z1 - z0); cx, cz = (x0 + x1) / 2 + nx * 0.015, (z0 + z1) / 2 + nz * 0.015
    rot = math.atan2(-(z1 - z0), x1 - x0)
    arr.scatola(cx, h / 2, cz, L, h, 0.03, M['zoccolo'], rot=rot)
    arr.scatola(cx + nx * 0.02, h + 0.02, cz + nz * 0.02, L, 0.04, 0.05, M['legno'], rot=rot)   # cimasa
for sx in (-1, 1): zoccolo(sx * LX, -LZ, sx * LX, LZ, -sx, 0)
zoccolo(-LX, -LZ, LX, -LZ, 0, 1)
zoccolo(-LX, LZ, VETRINE[0][0], LZ, 0, -1, 0.5); zoccolo(VETRINE[0][1], LZ, PORTA[0], LZ, 0, -1, 0.5)
zoccolo(PORTA[1], LZ, VETRINE[1][0], LZ, 0, -1, 0.5); zoccolo(VETRINE[1][1], LZ, LX, LZ, 0, -1, 0.5)
# tetto a falde e travi a vista
for sx in (-1, 1):
    tet.faccia([(sx * LX, HG, -LZ), (sx * LX, HG, LZ), (0, HC, LZ), (0, HC, -LZ)], M['tavole_tetto'], (-sx * (HC - HG), -2 * LX / 2, 0))
for z in (-4.4, -1.5, 1.5, 4.4):
    tet.scatola(0, HG + 0.1, z, 2 * LX, 0.2, 0.22, M['travi'])                       # catena
    tet.scatola(0, (HG + HC) / 2, z, 0.18, HC - HG - 0.1, 0.18, M['travi'])         # monaco
    for sx in (-1, 1):                                                                  # puntoni
        x0, y0 = sx * LX, HG - 0.0; x1, y1 = 0.0, HC - 0.02
        nxp, nyp = -(y1 - y0), (x1 - x0); ln = math.hypot(nxp, nyp); nxp, nyp = nxp / ln * 0.22, nyp / ln * 0.22
        if nyp > 0: nxp, nyp = -nxp, -nyp
        A = [(x0, y0, z - 0.09), (x1, y1, z - 0.09), (x1 + nxp, y1 + nyp, z - 0.09), (x0 + nxp, y0 + nyp, z - 0.09)]
        Bq = [(p[0], p[1], z + 0.09) for p in A]
        tet.faccia(A, M['travi'], (0, 0, -1)); tet.faccia(Bq, M['travi'], (0, 0, 1))
        tet.faccia([A[0], A[1], Bq[1], Bq[0]], M['travi'], (-sx * 0.3, 1, 0)); tet.faccia([A[3], A[2], Bq[2], Bq[3]], M['travi'], (sx * 0.3, -1, 0))
tet.scatola(0, HC - 0.14, 0, 0.2, 0.24, 2 * LZ, M['travi'])                         # trave di colmo
for sx in (-1, 1):                                                                     # arcarecci
    for k in (0.33, 0.66):
        x = sx * LX * k; y = tetto_y(x) - 0.12
        tet.scatola(x, y, 0, 0.16, 0.18, 2 * LZ, M['travi'])

# ------------------------------------------------------------------ arredo
POSTI = {'cornici': [], 'espositori': [], 'lampade': [], 'modelli': []}
FONDI = []
def cornice(x, y, z, rot, w=1.42, h=0.77, nome=None):
    # cornice di legno scuro con filetto dorato; il poster (1,30 x 0,65) lo mette il sito davanti al fondo
    c, s_ = math.cos(rot), math.sin(rot)
    def loc(dx, dy, dz): return (x + dx * c + dz * s_, y + dy, z - dx * s_ + dz * c)
    b = 0.06
    for (dx, dy, ww, hh) in ((0, h / 2 - b / 2, w, b), (0, -h / 2 + b / 2, w, b), (-w / 2 + b / 2, 0, b, h - 2 * b), (w / 2 - b / 2, 0, b, h - 2 * b)):
        p = loc(dx, dy, 0.025); arr.scatola(p[0], p[1], p[2], ww, hh, 0.05, M['cornice'], rot=rot)
    for (dx, dy, ww, hh) in ((0, h / 2 - b - 0.006, w - 2 * b, 0.012), (0, -h / 2 + b + 0.006, w - 2 * b, 0.012), (-w / 2 + b + 0.006, 0, 0.012, h - 2 * b), (w / 2 - b - 0.006, 0, 0.012, h - 2 * b)):
        p = loc(dx, dy, 0.03); arr.scatola(p[0], p[1], p[2], ww, hh, 0.012, M['filetto'], rot=rot)
    cid = nome or 'C%02d' % (len(POSTI['cornici']) + 1)
    pw, ph_ = w - 2 * b - 0.04, h - 2 * b - 0.04
    p = loc(0, 0, 0.008); arr.scatola(p[0], p[1], p[2], w - 2 * b, h - 2 * b, 0.016, M['cornice'], rot=rot, facce=('+z',))   # passe-partout scuro
    q = [loc(-pw / 2, -ph_ / 2, 0.018), loc(pw / 2, -ph_ / 2, 0.018), loc(pw / 2, ph_ / 2, 0.018), loc(-pw / 2, ph_ / 2, 0.018)]
    FONDI.append(('poster_' + cid, q, (s_, 0, c)))
    pp = loc(0, 0, 0.018)
    POSTI['cornici'].append({'id': cid, 'x': round(pp[0], 4), 'y': round(pp[1], 4), 'z': round(pp[2], 4), 'rot': rot, 'w': round(pw, 3), 'h': round(ph_, 3)})
# pareti laterali: 2 file da 5 (sinistra guarda verso +x, destra verso -x)
for sx, rot in ((-1, math.pi / 2), (1, -math.pi / 2)):
    for y in (1.42, 2.36):
        for z in (-3.7, -1.85, 0.0, 1.85, 3.7):
            cornice(sx * (LX - 0.0), y, z, rot)
# parete di fondo sopra il banco: 5 cornici (3 in alto, 2 in basso)
for (x, y) in ((-1.55, 2.42), (0.0, 2.42), (1.55, 2.42), (-0.78, 1.62), (0.78, 1.62)):
    cornice(x, y, -LZ, 0.0)
# scaffali alti di fondo (1,50 x 0,40 x 3,00) a sinistra e a destra, con rotoli e cartelline
def scaffale(cx, cz, rot=0.0):
    c, s_ = math.cos(rot), math.sin(rot)
    def L(dx, dy, dz): return (cx + dx * c + dz * s_, dy, cz - dx * s_ + dz * c)
    W_, D_, H_ = 1.5, 0.4, 3.0
    for dx in (-W_ / 2 + 0.02, W_ / 2 - 0.02): p = L(dx, H_ / 2, 0); arr.scatola(*p, 0.04, H_, D_, M['legno'], rot=rot)
    p = L(0, H_ / 2, -D_ / 2 + 0.01); arr.scatola(*p, W_, H_, 0.02, M['legno'], rot=rot)
    for i, y in enumerate((0.08, 0.62, 1.16, 1.7, 2.24, 2.78)):
        p = L(0, y, 0); arr.scatola(*p, W_ - 0.08, 0.03, D_ - 0.02, M['legno'], rot=rot)
        if i == 5: continue
        # contenuto: rotoli orizzontali (tubi) o pile di cartelline, alternati
        if i % 2 == 0:
            for k in range(9):
                r = 0.045 + 0.012 * ((k * 7 + i) % 3); dx = -0.62 + k * 0.155
                col = [M['cartone'], M['carta'], M['cartone'], M['carta_rossa'], M['cartone'], M['carta_blu'], M['carta'], M['cartone'], M['carta_gialla']][(k + i) % 9]
                p = L(dx, y + 0.015 + r, 0.0); arr.cilindro(*p, r, D_ - 0.06, col, asse='z', rot=rot)
        else:
            for k in range(3):
                dx = -0.45 + k * 0.45; hh = 0.12 + 0.05 * ((k + i) % 3)
                p = L(dx, y + 0.015 + hh / 2, 0.0); arr.scatola(*p, 0.38, hh, D_ - 0.08, [M['carta'], M['cartone'], M['carta_blu']][(k + i) % 3], rot=rot)
for cx in (-6.15, -4.6, 4.6, 6.15): scaffale(cx, -LZ + 0.21)
# ballatoio con i rotoli lungo la parete di fondo (a 3,2 m) e binario d'ottone della scala
arr.scatola(0, 3.2, -LZ + 0.32, 2 * LX - 0.02, 0.05, 0.64, M['legno'])
for k in range(40):
    x = -6.7 + k * 0.345; r = 0.05 + 0.015 * (k % 3); col = [M['cartone'], M['carta'], M['cartone'], M['carta_rossa'], M['cartone'], M['carta_gialla']][k % 6]
    arr.cilindro(x, 3.225 + 0.4, -LZ + 0.3, r, 0.8, col, asse='y', seg=10)
for k in range(13): arr.scatola(-6.6 + k * 1.1, 3.5, -LZ + 0.62, 0.03, 0.55, 0.03, M['legno'])            # ringhiera
arr.scatola(0, 3.76, -LZ + 0.62, 2 * LX - 0.2, 0.04, 0.04, M['legno'])
arr.cilindro(0, 3.02, -LZ + 0.7, 0.018, 2 * LX - 0.4, M['ottone'], asse='x', seg=10)
for x in (-6.2, -3.1, 0, 3.1, 6.2): arr.scatola(x, 3.02, -LZ + 0.6, 0.03, 0.04, 0.22, M['ottone'])
# scala a pioli su binario (0,60 x 3,00), appoggiata al binario davanti allo scaffale di destra
def scala(cx, cz0):
    ang = math.radians(14); H_ = 3.06; L_ = H_ / math.cos(ang); zb = cz0 + L_ * math.sin(ang)
    for dx in (-0.27, 0.27):
        p0 = (cx + dx, 0.0, zb); p1 = (cx + dx, H_, cz0)
        arr.scatola(cx + dx, H_ / 2, (zb + cz0) / 2, 0.05, L_, 0.07, M['legno_chiaro'], rx=-ang)
    for i in range(1, 11):
        t = i / 11.5; y = H_ * t; z = zb + (cz0 - zb) * t
        arr.cilindro(cx, y, z, 0.017, 0.54, M['legno_chiaro'], asse='x', seg=8)
    arr.cilindro(cx, H_ - 0.02, cz0 - 0.02, 0.03, 0.66, M['ottone'], asse='x', seg=10)   # ganci sul binario
    for dx in (-0.27, 0.27): arr.cilindro(cx + dx, 0.035, zb + 0.02, 0.035, 0.04, M['nero'], asse='x', seg=10)   # rotelle
scala(3.3, -LZ + 0.74)
# banco vendita (3,00 x 0,90 x 1,10) con pannelli e piano
BX, BZ = -0.4, -3.55
arr.scatola(BX, 0.53, BZ, 3.0, 1.06, 0.9, M['legno'])
arr.scatola(BX, 1.08, BZ + 0.02, 3.1, 0.05, 0.98, M['legno_chiaro'])
for k in range(5): arr.scatola(BX - 1.2 + k * 0.6, 0.53, BZ + 0.455, 0.5, 0.78, 0.02, M['legno_chiaro'])     # pannelli in rilievo
arr.scatola(BX, 0.05, BZ + 0.47, 3.0, 0.1, 0.04, M['cornice'])
for k in range(3): arr.cilindro(BX + 0.6 + k * 0.08, 1.15, BZ - 0.05, 0.035, 0.55, [M['carta'], M['cartone'], M['carta_rossa']][k], asse='x', seg=10)   # rotoli sul banco
arr.scatola(BX + 1.05, 1.125, BZ + 0.1, 0.42, 0.04, 0.3, M['carta'])
POSTI['modelli'].append({'nome': 'CashRegister_01', 'x': BX - 0.75, 'y': 1.105, 'z': BZ - 0.05, 'rot': 0.0, 's': 1.0})
# espositori a sfogliare (1,20 x 0,80 x 1,00): vasca inclinata piena di poster in cartellina
def espositore(cx, cz, rot, nome):
    c, s_ = math.cos(rot), math.sin(rot)
    def L(dx, dy, dz): return (cx + dx * c + dz * s_, dy, cz - dx * s_ + dz * c)
    for dx in (-0.58, 0.58):                                       # fianchi sagomati
        p = L(dx, 0.5, 0); arr.scatola(*p, 0.04, 1.0, 0.8, M['legno'], rot=rot)
    p = L(0, 0.2, 0); arr.scatola(*p, 1.12, 0.4, 0.76, M['legno'], rot=rot)                 # cassone
    p = L(0, 0.72, -0.38); arr.scatola(*p, 1.12, 0.6, 0.04, M['legno'], rot=rot)             # schienale
    p = L(0, 0.55, 0.38); arr.scatola(*p, 1.12, 0.26, 0.04, M['legno'], rot=rot)             # sponda davanti
    ri, cri = -0.45, math.cos(-0.45); sri = math.sin(-0.45)
    for k in range(14):                                            # cartelline inclinate (sagome per le ombre)
        dz = 0.28 - k * 0.042; p = L(0, 0.66, dz)
        arr.scatola(*p, 1.06, 0.62, 0.012, [M['carta'], M['cartone']][k % 2], rot=rot, rx=ri)
        if k == 0:
            def T(dx, dy):                                         # punto sulla faccia davanti della cartellina
                yy, zz = dy * cri - 0.0065 * sri, dy * sri + 0.0065 * cri
                return L(dx, 0.66 + yy, dz + zz)
            q = [T(-0.5, -0.29), T(0.5, -0.29), T(0.5, 0.29), T(-0.5, 0.29)]
            FONDI.append(('poster_%s_0' % nome, q, (s_ * cri, -sri, c * cri)))
    f = L(0, 0.66, 0.28 + 0.009)
    POSTI['espositori'].append({'id': nome, 'x': round(cx, 3), 'z': round(cz, 3), 'rot': rot, 'fronte': [round(f[0], 4), round(f[1], 4), round(f[2], 4)], 'incl': -0.45, 'passo': 0.042, 'w': 1.0, 'h': 0.56})
espositore(-2.1, 0.5, 0.42, 'E1'); espositore(2.1, 0.5, -0.42, 'E2')
espositore(-4.7, 3.55, math.pi, 'E3'); espositore(4.7, 3.55, math.pi, 'E4')
# porta-poster con i tubi (0,80 x 0,40 x 1,00)
def portatubi(cx, cz, rot=0.0):
    c, s_ = math.cos(rot), math.sin(rot)
    def L(dx, dy, dz): return (cx + dx * c + dz * s_, dy, cz - dx * s_ + dz * c)
    p = L(0, 0.35, 0); arr.scatola(*p, 0.8, 0.7, 0.4, M['legno'], rot=rot, facce=('+x', '-x', '+z', '-z', '-y'))
    p = L(0, 0.69, 0); arr.scatola(*p, 0.76, 0.02, 0.36, M['legno_chiaro'], rot=rot)
    for k in range(8):
        dx = -0.3 + (k % 4) * 0.2; dz = -0.09 + (k // 4) * 0.18; hh = 0.75 + 0.18 * ((k * 5) % 3)
        p = L(dx, hh / 2, dz); arr.cilindro(*p, 0.045, hh, [M['cartone'], M['carta'], M['carta_rossa'], M['cartone'], M['carta_blu'], M['carta'], M['carta_gialla'], M['cartone']][k], asse='y', seg=10, rot=rot)
portatubi(1.85, -3.7); portatubi(6.45, -2.8, math.pi / 2); portatubi(-6.45, -2.8, -math.pi / 2)
# lampade a sospensione d'ottone: cupola, portalampada e filo fino alla trave
LAMPADE = [(0.0, -3.0), (0.0, 0.4), (0.0, 3.4), (-3.6, 0.4), (3.6, 0.4)]
for (x, z) in LAMPADE:
    y0 = 2.95
    seg = 24
    # cupola: tronco di cono aperto sotto (r 0,26 -> 0,07)
    for i in range(seg):
        a0, a1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
        r0, r1, h0, h1 = 0.27, 0.08, y0, y0 + 0.2
        q = [(x + r0 * math.cos(a0), h0, z + r0 * math.sin(a0)), (x + r0 * math.cos(a1), h0, z + r0 * math.sin(a1)), (x + r1 * math.cos(a1), h1, z + r1 * math.sin(a1)), (x + r1 * math.cos(a0), h1, z + r1 * math.sin(a0))]
        am = (a0 + a1) / 2
        arr.faccia(q, M['ottone'], (math.cos(am), 0.9, math.sin(am)))
        arr.faccia(q[::-1], M['carta'], (-math.cos(am), -0.9, -math.sin(am)))          # interno chiaro
    arr.cilindro(x, y0 + 0.25, z, 0.04, 0.12, M['ottone'], seg=10)
    ytop = tetto_y(x) - 0.25 if abs(x) > 0.1 else HC - 0.26
    arr.cilindro(x, (y0 + 0.31 + ytop) / 2, z, 0.006, ytop - y0 - 0.31, M['nero'], seg=6)
    POSTI['lampade'].append({'x': x, 'y': y0 + 0.08, 'z': z})
POSTI['modelli'].append({'nome': 'potted_plant_02', 'x': -6.3, 'y': 0.0, 'z': 4.75, 'rot': 0.6, 's': 1.25})
POSTI['modelli'].append({'nome': 'potted_plant_02', 'x': 6.3, 'y': 0.0, 'z': 4.75, 'rot': -0.4, 's': 1.1})
# esterno: marciapiede e facciate di fronte (solo per la luce e per quello che si vede dalle vetrine)
est.faccia([(-30, -0.02, LZ + 0.3), (30, -0.02, LZ + 0.3), (30, -0.02, 40), (-30, -0.02, 40)], M['strada'], (0, 1, 0))
est.faccia([(-30, 0, 24), (30, 0, 24), (30, 9, 24), (-30, 9, 24)], M['facciata'], (0, 0, -1))
# muri esterni (per chiudere la luce) e tetto esterno
for sx in (-1, 1): est.faccia([(sx * (LX + 0.3), 0, -LZ - 0.3), (sx * (LX + 0.3), 0, LZ + 0.3), (sx * (LX + 0.3), HG + 0.3, LZ + 0.3), (sx * (LX + 0.3), HG + 0.3, -LZ - 0.3)], M['facciata'], (sx, 0, 0))
est.faccia([(-LX - 0.3, 0, -LZ - 0.3), (LX + 0.3, 0, -LZ - 0.3), (LX + 0.3, HG + 0.3, -LZ - 0.3), (-LX - 0.3, HG + 0.3, -LZ - 0.3)], M['facciata'], (0, 0, -1))
for sx in (-1, 1): est.faccia([(sx * (LX + 0.4), HG + 0.25, -LZ - 0.4), (sx * (LX + 0.4), HG + 0.25, LZ + 0.4), (0, HC + 0.3, LZ + 0.4), (0, HC + 0.3, -LZ - 0.4)], M['travi'], (sx, 1, 0))
est.faccia([(-LX - 0.3, HG + 0.3, -LZ - 0.3), (LX + 0.3, HG + 0.3, -LZ - 0.3), (0, HC + 0.3, -LZ - 0.3)], M['facciata'], (0, 0, -1))
est.faccia([(-LX - 0.3, 0, LZ + SP), (PORTA[0], 0, LZ + SP), (PORTA[0], HG + 0.3, LZ + SP), (-LX - 0.3, HG + 0.3, LZ + SP)], M['facciata'], (0, 0, 1))

objs = {o.nome: o.chiudi() for o in (pav, par, tet, arr, vet, est)}
FONDO_OBJ = []
for nome_, q, nrm in FONDI:
    me = bpy.data.meshes.new(nome_); bm = bmesh.new(); vs = [bm.verts.new(B(*p)) for p in q]; f = bm.faces.new(vs); f.normal_update()
    if f.normal.dot(B(*nrm)) < 0: f.normal_flip()
    bm.to_mesh(me); bm.free(); me.materials.append(M['carta'])
    uv0 = me.uv_layers.new(name='UVMap'); me.uv_layers.new(name='lm')
    lp = me.polygons[0]; ordine = list(lp.loop_indices); vi = [me.loops[li].vertex_index for li in ordine]
    UVQ = [(0, 0), (1, 0), (1, 1), (0, 1)]
    for li in ordine: uv0.data[li].uv = UVQ[me.loops[li].vertex_index]
    o = bpy.data.objects.new(nome_, me); sc.collection.objects.link(o); o['gruppo'] = 'fondi'; FONDO_OBJ.append(o)
# la facciata davanti ha le aperture: la tolgo (sostituita dai pezzi tra le aperture)
me = objs['esterno'].data
bm = bmesh.new(); bm.from_mesh(me)
for f in list(bm.faces):
    c = f.calc_center_median()
    if abs(c.y - (-(LZ + SP))) < 1e-3: bm.faces.remove(f)
bm.to_mesh(me); bm.free()
est2 = Ogg('esterno_fronte', 'esterno')
xs = [-LX - 0.3, VETRINE[0][0], VETRINE[0][1], PORTA[0], PORTA[1], VETRINE[1][0], VETRINE[1][1], LX + 0.3]
ape = [None, VETRINE[0], None, PORTA, None, VETRINE[1], None]
for i in range(7):
    x0, x1, a = xs[i], xs[i + 1], ape[i]
    if a is None: est2.faccia([(x0, 0, LZ + SP), (x1, 0, LZ + SP), (x1, HG + 0.3, LZ + SP), (x0, HG + 0.3, LZ + SP)], M['facciata'], (0, 0, 1))
    else:
        est2.faccia([(x0, a[3], LZ + SP), (x1, a[3], LZ + SP), (x1, HG + 0.3, LZ + SP), (x0, HG + 0.3, LZ + SP)], M['facciata'], (0, 0, 1))
        if a[2] > 0: est2.faccia([(x0, 0, LZ + SP), (x1, 0, LZ + SP), (x1, a[2], LZ + SP), (x0, a[2], LZ + SP)], M['facciata'], (0, 0, 1))
est2.faccia([(-LX - 0.3, HG + 0.3, LZ + SP), (LX + 0.3, HG + 0.3, LZ + SP), (0, HC + 0.3, LZ + SP)], M['facciata'], (0, 0, 1))
objs['esterno_fronte'] = est2.chiudi()

# modelli di Poly Haven (cassa, piante): dentro la scena per ombre e panorami, esportati a parte per il sito
def importa(nome, x, y, z, rot, s):
    prima = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f'{PH}/{nome}/{nome}.gltf')
    nuovi = [o for o in bpy.data.objects if o not in prima]
    radice = bpy.data.objects.new('mod_' + nome, None); sc.collection.objects.link(radice)
    for o in nuovi:
        if o.parent is None: o.parent = radice
        o['gruppo'] = 'modello'
    radice.location = B(x, y, z); radice.rotation_euler = Euler((0, 0, rot)); radice.scale = (s, s, s); radice['gruppo'] = 'modello'
    return radice
for m_ in POSTI['modelli']: importa(m_['nome'], m_['x'], m_['y'], m_['z'], m_['rot'], m_['s'])

# UV: 0 = metri (per le trame), 1 = mappa di luce
for o in objs.values():
    me = o.data; uv0 = me.uv_layers.new(name='UVMap'); uv1 = me.uv_layers.new(name='lm')
    for poly in me.polygons:
        n = poly.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            uv0.data[li].uv = (v.x, v.y) if ax == 2 else ((v.y, v.z) if ax == 0 else (v.x, v.z))
json.dump(POSTI, open(os.path.join(OUT, 'posti.json'), 'w'), indent=1)
GRUPPI = {'pavimento': (1024, 800), 'pareti': (1024, 1024), 'tetto': (768, 768), 'arredo': (1536, 1536), 'fondi': (256, 256)}
for g in GRUPPI:
    if g == 'fondi': continue
    o = objs[g]; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    o.data.uv_layers.active = o.data.uv_layers['lm']
    if g == 'pavimento':
        me = o.data; uv = me.uv_layers['lm']
        for poly in me.polygons:
            for li in poly.loop_indices:
                v = me.vertices[me.loops[li].vertex_index].co
                uv.data[li].uv = (0.004 + 0.992 * (v.x + LX) / (2 * LX), 0.004 + 0.992 * (v.y + LZ) / (2 * LZ))
    else:
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004 if g == 'arredo' else 0.006, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
        bpy.ops.uv.pack_islands(margin=0.003 if g == 'arredo' else 0.005, rotate=True)
        bpy.ops.object.mode_set(mode='OBJECT')
    o.data.uv_layers['UVMap'].active_render = True
bpy.ops.object.select_all(action='DESELECT')
for o in FONDO_OBJ: o.select_set(True); o.data.uv_layers.active = o.data.uv_layers['lm']
bpy.context.view_layer.objects.active = FONDO_OBJ[0]
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.02, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
bpy.ops.uv.pack_islands(margin=0.02, rotate=False)
bpy.ops.object.mode_set(mode='OBJECT')
for o in FONDO_OBJ: o.data.uv_layers['UVMap'].active_render = True
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'negozio.blend'))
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
        for k, v in kw.items(): setattr(l, k, v)
        o = bpy.data.objects.new(nome, l); sc.collection.objects.link(o); o.location = B(*pos); o['luce'] = True; return o
    if not sera:
        mondo((0.62, 0.72, 0.88), 2.2)
        s = add('SUN', 'sole', (0, 20, 30), 4.5, (1.0, 0.95, 0.86), angle=math.radians(1.5))
        s.rotation_euler = Euler((math.radians(52), 0, math.radians(-160)))      # dal davanti, alto, un po' di lato
        for (x0, x1, y0, y1) in [PORTA] + VETRINE:                                  # cielo che entra dalle vetrine
            a = add('AREA', 'cielo', ((x0 + x1) / 2, (y0 + y1) / 2, LZ + 0.6), 700 * (x1 - x0) * (y1 - y0) / 8.8, (0.85, 0.9, 1.0), shape='RECTANGLE', size=x1 - x0, size_y=y1 - y0)
            a.rotation_euler = Euler((math.radians(-90), 0, 0))
        for o in bpy.data.objects:
            for sl in getattr(o, 'material_slots', []):
                if sl.material and sl.material.name == 'carta': pass
    else:
        mondo((0.02, 0.03, 0.06), 0.35)
        for i, L in enumerate(POSTI['lampade']):
            add('POINT', 'lampada%d' % i, (L['x'], L['y'], L['z']), 95, (1.0, 0.7, 0.42), shadow_soft_size=0.06)
        # luce calda riflessa dalle lampade sulle pareti dei poster (faretti nascosti sulle catene)
        for z in (-3.0, 0.0, 3.0):
            for sx in (-1, 1):
                a = add('AREA', 'radente', (sx * 5.6, HG - 0.05, z), 55, (1.0, 0.72, 0.46), shape='RECTANGLE', size=0.4, size_y=2.4)
                a.rotation_euler = Euler((0, math.radians(sx * 50), 0))
        a = add('AREA', 'fondo', (0, HG - 0.05, -3.2), 70, (1.0, 0.72, 0.46), shape='RECTANGLE', size=4.0, size_y=0.4)
        a.rotation_euler = Euler((math.radians(55), 0, 0))
        add('POINT', 'lampione', (-3.5, 4.5, 11), 900, (0.75, 0.8, 1.0), shadow_soft_size=0.3)

sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 1; sc.cycles.transmission_bounces = 2; sc.cycles.transparent_max_bounces = 4
sc.render.bake.margin = 6; sc.render.bake.margin_type = 'EXTEND'
sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
if ANTEPRIMA:
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.lens = 16; sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.view_settings.view_transform = 'AgX'
    for momento in ('giorno', 'sera'):
        luci(momento == 'sera')
        for nome, pos, rotd in (('ingresso', (0, 1.65, 4.6), (84, 0, 0)), ('banco', (1.5, 1.6, 0.8), (86, 0, 12)), ('parete', (2.0, 1.65, 1.5), (86, 0, -72))):
            cam.location = B(*pos); cam.rotation_euler = Euler((math.radians(rotd[0]), 0, math.radians(rotd[2])))
            sc.render.filepath = os.path.join(OUT, f'ant_{momento}_{nome}.png'); bpy.ops.render.render(write_still=True)
            print('ANTEPRIMA', momento, nome, flush=True)
    sys.exit(0)
# preparo i nodi immagine per la cottura (una per gruppo, riusata per giorno e sera)
IMG = {}
for g, (W, H) in GRUPPI.items():
    img = bpy.data.images.new('lm_' + g, W, H, float_buffer=True, alpha=False); IMG[g] = img
    for o in (FONDO_OBJ if g == 'fondi' else [objs[g]]):
     for sl in o.material_slots:
        orig = sl.material.name; m = sl.material.copy(); sl.material = m; m['originale'] = orig
        n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = img
        uvn = m.node_tree.nodes.new('ShaderNodeUVMap'); uvn.uv_map = 'lm'; m.node_tree.links.new(uvn.outputs['UV'], n.inputs['Vector'])
        m.node_tree.nodes.active = n
for momento in (() if SOLO_PANO else ('giorno', 'sera')):
    luci(momento == 'sera')
    for g, (W, H) in GRUPPI.items():
        lista = FONDO_OBJ if g == 'fondi' else [objs[g]]
        bpy.ops.object.select_all(action='DESELECT')
        for o in lista: o.select_set(True); o.data.uv_layers.active = o.data.uv_layers['lm']
        bpy.context.view_layer.objects.active = lista[0]
        print('CUOCIO', momento, g, W, H, flush=True)
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=6, use_clear=True)
        a = np.empty(W * H * 4, dtype=np.float32); IMG[g].pixels.foreach_get(a)
        np.save(os.path.join(OUT, f'{momento}_lm_{g}.npy'), a.reshape(H, W, 4)[:, :, :3])
        print('FATTO', momento, g, float(np.percentile(a.reshape(-1, 4)[:, 0], 99)), flush=True)
    # luminosità di ogni cornice (per il poster, che il sito disegna sopra): irradianza davanti al poster
    vals = []
    for c in POSTI['cornici']: vals.append(None)
    json.dump({'fatto': True}, open(os.path.join(OUT, f'{momento}_ok.json'), 'w'))
if not SOLO_PANO: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'negozio_cotto.blend'))

# ------------------------------------------------------------------ esporta: sala (gruppi cotti, con UV della luce), vetri, esterno, modelli
for o in list(objs.values()) + FONDO_OBJ:
    for sl in o.material_slots:
        m = sl.material
        if m.get('originale') and m.get('originale') != m.name:
            base = bpy.data.materials.get(m['originale'])
            if base: sl.material = base
def esporta(nomi, file, materiali='EXPORT'):
    bpy.ops.object.select_all(action='DESELECT')
    for n in nomi:
        o = bpy.data.objects[n]; o.select_set(True)
        if o.type == 'MESH' and 'UVMap' in o.data.uv_layers: o.data.uv_layers.active = o.data.uv_layers['UVMap']
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, file), export_format='GLB', use_selection=True, export_materials=materiali,
                              export_texcoords=True, export_normals=True, export_yup=True, export_apply=True, export_image_format='WEBP')
if not SOLO_PANO: esporta(['pavimento', 'pareti', 'tetto', 'arredo', 'vetri', 'esterno', 'esterno_fronte'] + [o.name for o in FONDO_OBJ], 'sala_grezza.glb', 'EXPORT')
# i modelli di Poly Haven si convertono a parte (gltf-transform), con la loro posizione in posti.json
print('ESPORTATO', flush=True)

# ------------------------------------------------------------------ vista HD: panorami a 360° (Cycles, con trame vere), giorno e sera
PANO = [('ingresso', 0.0, 1.65, 3.9), ('centro', 0.0, 1.65, -0.9)]
cam = bpy.data.objects.new('cam_pano', bpy.data.cameras.new('cam_pano')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'PANO'
try: cam.data.panorama_type = 'EQUIRECTANGULAR'
except Exception: cam.data.cycles.panorama_type = 'EQUIRECTANGULAR'
sc.render.resolution_x, sc.render.resolution_y = int(os.environ.get('PANO_W', '3072')), int(os.environ.get('PANO_W', '3072')) // 2
sc.cycles.samples = int(os.environ.get('PANO_SPP', '48')); sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'None'
sc.render.image_settings.file_format = 'PNG'
# i poster veri nelle cornici e sugli espositori (come sul sito); dove manca il disegno, «in preparazione»
ASS = json.load(open(os.path.join(OUT, 'assegnazione.json'))); POS = os.environ.get('POSTER', '/home/claude/lp/poster_pronti')
from PIL import Image as PImg, ImageDraw as PDraw, ImageFont as PFont
for o in FONDO_OBJ:
    a = ASS.get(o.name[7:], {}); f = os.path.join(POS, (a.get('poster') or 'x') + '_p.webp')
    if not a.get('poster') or not os.path.exists(f):
        im = PImg.new('RGB', (1024, 512), (239, 230, 210)); d = PDraw.Draw(im); d.rectangle([40, 40, 984, 472], outline=(139, 124, 92), width=6)
        fnt = PFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/roboto/Roboto[wdth,wght].ttf', 64); fnt.set_variation_by_axes([700, 75])
        d.text((512, 232), 'IN PREPARAZIONE', font=fnt, fill=(91, 80, 64), anchor='mm'); f = '/tmp/prep_%s.png' % o.name; im.save(f)
    m = bpy.data.materials.new('pano_' + o.name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f); uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'
    nt.links.new(uv.outputs['UV'], t.inputs['Vector']); nt.links.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.55
    o.material_slots[0].material = m
for momento in ('giorno', 'sera'):
    luci(momento == 'sera')
    sc.view_settings.exposure = float(os.environ.get('PANO_EXP_' + momento.upper(), '1.9' if momento == 'giorno' else '1.0'))
    for nome, x, y, z in PANO:
        cam.location = B(x, y, z); cam.rotation_euler = Euler((math.radians(90), 0, 0))   # guarda verso il fondo (-z del sito)
        sc.render.filepath = os.path.join(OUT, f'pano_{momento}_{nome}.png'); bpy.ops.render.render(write_still=True)
        print('PANORAMA', momento, nome, flush=True)
print('TUTTO FINITO', flush=True)
