import bpy, bmesh, json, math, sys, os
import numpy as np
from mathutils import Vector, Euler

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else '/tmp/sala'; SAMPLES = int(argv[1]) if len(argv) > 1 else 64
SOLO_GEO = len(argv) > 2 and argv[2] == '1'; ANTEPRIMA = len(argv) > 2 and argv[2] == 'a'; SOLO_PANO = len(argv) > 2 and argv[2] == 'p'
QUI = os.environ.get('QUI_SALA', os.path.dirname(os.path.abspath(__file__)))
PH = os.environ.get('PH', os.path.join(QUI, '..', 'ph', 'tex')); PH_MOD = os.environ.get('PH_MOD', os.path.join(QUI, '..', 'ph', 'mod'))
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

