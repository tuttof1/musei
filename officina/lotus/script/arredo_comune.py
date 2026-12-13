# Pezzi d'arredo comuni (copia adattata da officina/script/arredo_williams.py, che resta com'è). Arredo: costruito in Blender, cotto con la luce della sala ed esportato a parte.
# Nomi dei materiali: A_ = cotto (mappa di luce), T_ = cotto con un disegno fatto dal sito (scritte), L_ = libero (luce dai riflessi),
# V_ = vetro, S_ = schermo luminoso. Coordinate come nel sito (three.js: y in alto, si entra da z = 18 guardando verso -z).
import bpy, bmesh, math, os
from mathutils import Vector, Matrix

PH = '/home/claude/lavoro/ph/mod'
PEZZI = []          # oggetti dell'arredo (cotti o liberi)
MATS = {}

def B(x, y, z): return Vector((x, -z, y))
def verso(dx, dz): return math.atan2(dx, dz)     # rotazione che fa guardare il fronte (-y locale) verso (dx, dz) del sito

def mat(nome, col, rough=0.5, metal=0.0, emis=None, forza=0.0, alpha=1.0):
    if nome in MATS: return MATS[nome]
    m = bpy.data.materials.new(nome); m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emis: b.inputs['Emission Color'].default_value = (*emis, 1); b.inputs['Emission Strength'].default_value = forza
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
    MATS[nome] = m; return m

# ------------------------------------------------------------------ primitive (coordinate locali Blender: z in alto, -y = verso chi guarda nel sito (+z three))
def _m(t=(0, 0, 0), s=(1, 1, 1), r=None):
    M = Matrix.Translation(Vector(t)) @ Matrix.Diagonal((*s, 1))
    if r is not None: M = Matrix.Translation(Vector(t)) @ r @ Matrix.Diagonal((*s, 1))
    return M
def box(bm, c, s, bevel=0.0, M=None):
    g = bmesh.ops.create_cube(bm, size=1.0, matrix=(M @ _m(c, s)) if M is not None else _m(c, s))
    if bevel > 0:
        es = list({e for v in g['verts'] for e in v.link_edges})
        bmesh.ops.bevel(bm, geom=es + g['verts'], offset=bevel, segments=2, affect='EDGES', profile=0.5)
    return g
def cil(bm, c, r1, r2, h, seg=32, asse='z', caps=True):
    R = None
    if asse == 'x': R = Matrix.Rotation(math.pi / 2, 4, 'Y')
    if asse == 'y': R = Matrix.Rotation(math.pi / 2, 4, 'X')
    return bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=seg, radius1=r1, radius2=r2, depth=h, matrix=_m(c, r=R) if R else _m(c))
def sfera(bm, c, s, seg=32, anelli=16):
    return bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=anelli, radius=1.0, matrix=_m(c, s))
def tornio(bm, prof, seg=48, c=(0, 0, 0)):
    # profilo [(r, z)] ruotato attorno all'asse z
    vs = [bm.verts.new((c[0] + r, c[1], c[2] + z)) for r, z in prof]
    es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    bmesh.ops.spin(bm, geom=vs + es, cent=Vector(c), axis=(0, 0, 1), angle=2 * math.pi, steps=seg, use_merge=True)
def toro(bm, c, R, r, seg=32, seg2=12, asse='z'):
    vs = []
    rot = Matrix.Identity(4)
    if asse == 'y': rot = Matrix.Rotation(math.pi / 2, 4, 'X')
    if asse == 'x': rot = Matrix.Rotation(math.pi / 2, 4, 'Y')
    g = bmesh.ops.create_circle(bm, cap_ends=False, segments=seg2, radius=r, matrix=Matrix.Translation((R, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    sp = bmesh.ops.spin(bm, geom=g['verts'] + list({e for v in g['verts'] for e in v.link_edges}), cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=seg, use_merge=True)
    vv = [v for v in bm.verts if v.select is False]
    return g
def tubo(bm, a, b, r, seg=8):
    a, b = Vector(a), Vector(b); d = b - a; L = d.length
    if L < 1e-5: return
    q = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r, depth=L, matrix=Matrix.Translation((a + b) / 2) @ q)
def piano(bm, w, h, c=(0, 0, 0), retro=False):
    # quadrato in X-Z che guarda verso -y (cioè verso +z del sito); uv 0..1 (u lungo x, v in alto)
    x0, x1, z0, z1 = c[0] - w / 2, c[0] + w / 2, c[2] - h / 2, c[2] + h / 2
    y = c[1]
    pts = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
    if retro: pts = [(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)]
    f = bm.faces.new([bm.verts.new(p) for p in pts])
    uv = bm.loops.layers.uv.verify()
    for l, t in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]): l[uv].uv = t
    return f

def pezzo(nome, m, costruisci, pos, ry=0.0, s=1.0, uv_fatte=False):
    bm = bmesh.new()
    costruisci(bm)
    if not uv_fatte: bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nome); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(o)
    me.materials.append(m)
    o.location = B(*pos); o.rotation_euler = (0, 0, ry); o.scale = (s, s, s)
    o['uv_fatte'] = uv_fatte
    if uv_fatte and me.uv_layers: me.uv_layers[0].name = 'UVMap'
    PEZZI.append(o); return o
def pezzo_piano(nome, m, w, h, pos, ry=0.0, doppio=False, spessore=0.0):
    def k(bm):
        piano(bm, w, h, (0, -spessore / 2, 0))
        if doppio: piano(bm, w, h, (0, spessore / 2, 0), retro=True)
    return pezzo(nome, m, k, pos, ry, uv_fatte=True)

def importa(nome, pos, ry=0.0, s=1.0, prefisso='A_ph_'):
    prima = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f'{PH}/{nome}/{nome}.gltf')
    nuovi = [o for o in bpy.data.objects if o not in prima]
    for o in nuovi:
        if o.parent is None:
            o.location = B(*pos); o.rotation_euler = (o.rotation_euler[0], o.rotation_euler[1], o.rotation_euler[2] + ry)
            o.scale = tuple(v * s for v in o.scale)
    bpy.context.view_layer.update()
    mesh = [o for o in nuovi if o.type == 'MESH']
    for o in mesh:
        M = o.matrix_world.copy(); o.parent = None; o.matrix_world = M
    bpy.ops.object.select_all(action='DESELECT')
    for o in mesh: o.select_set(True)
    bpy.context.view_layer.objects.active = mesh[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in nuovi:
        if o.type != 'MESH': bpy.data.objects.remove(o)
    for o in mesh:
        for sl in o.material_slots:
            if sl.material and not sl.material.name.startswith(('A_', 'L_')):
                sl.material.name = prefisso + sl.material.name
        if o.data.uv_layers: o.data.uv_layers[0].name = 'UVMap'
        o['uv_fatte'] = True; o.name = 'ph_' + nome
        PEZZI.append(o)
    return mesh

# ------------------------------------------------------------------ pezzi
def paletti(M, xc, zc, verso, R=3.85, angoli=(-75, -37.5, 0, 37.5, 75)):
    a0 = math.atan2(verso[1], verso[0]); pts = []
    for a in angoli:
        t = a0 + math.radians(a); pts.append((xc + R * math.cos(t), zc + R * math.sin(t)))
    def k(bm):
        for x, z in pts:
            p = B(x, 0, z)
            tornio(bm, [(0.0, 0.0), (0.17, 0.0), (0.17, 0.025), (0.05, 0.05), (0.028, 0.08), (0.028, 0.9), (0.045, 0.93), (0.045, 0.98), (0.0, 1.0)], seg=24, c=(p.x, p.y, 0))
    pezzo('paletti', M['cromo'], k, (0, 0, 0))
    def kc(bm):   # cordoni a festone tra i paletti
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
            n = 10; prev = None
            for i in range(n + 1):
                t = i / n; x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t; y = 0.9 - 0.16 * math.sin(math.pi * t)
                q = B(x, y, z)
                if prev is not None: tubo(bm, prev, q, 0.022, 8)
                prev = q
    pezzo('cordoni', M['cordone'], kc, (0, 0, 0))

def vetrina(M, x, z, ry, contenuto):
    pezzo('vetrina_base', M['blu'], lambda bm: box(bm, (0, 0, 0.475), (1.5, 0.9, 0.95), 0.012), (x, 0, z), ry)
    pezzo('vetrina_piano', M['bianco'], lambda bm: box(bm, (0, 0, 0.955), (1.44, 0.84, 0.012)), (x, 0, z), ry)
    pezzo('vetrina_vetro', M['vetro'], lambda bm: box(bm, (0, 0, 1.3), (1.44, 0.84, 0.68)), (x, 0, z), ry)
    def tel(bm):
        for sx in (-0.72, 0.72):
            for sy in (-0.42, 0.42): box(bm, (sx, sy, 1.3), (0.012, 0.012, 0.68))
        for sy in (-0.42, 0.42): box(bm, (0, sy, 1.64), (1.45, 0.012, 0.012))
        for sx in (-0.72, 0.72): box(bm, (sx, 0, 1.64), (0.012, 0.85, 0.012))
    pezzo('vetrina_telaio', M['cromo'], tel, (x, 0, z), ry)
    contenuto(M, x, z, ry)

def trofeo(M, x, z, ry):
    pezzo('trofeo_base', M['l_legno'], lambda bm: box(bm, (0, 0, 1.0), (0.16, 0.16, 0.09), 0.006), (x, 0, z), ry)
    def k(bm):
        tornio(bm, [(0.0, 1.045), (0.07, 1.045), (0.06, 1.06), (0.022, 1.08), (0.016, 1.16), (0.03, 1.19), (0.09, 1.23), (0.115, 1.3), (0.118, 1.36), (0.105, 1.36), (0.1, 1.3), (0.0, 1.29)], seg=48)
        tornio(bm, [(0.0, 1.355), (0.105, 1.36), (0.05, 1.38), (0.02, 1.42), (0.03, 1.45), (0.0, 1.46)], seg=32)
    pezzo('trofeo', M['argento'], k, (x, 0, z), ry)
    def anse(bm):
        for s in (-1, 1):
            n = 12; prev = None
            for i in range(n + 1):
                t = math.pi * (0.1 + 0.8 * i / n); q = Vector((s * (0.115 + 0.05 * math.sin(t)), 0, 1.28 + 0.07 * math.cos(t)))
                if prev is not None: tubo(bm, prev, q, 0.008, 8)
                prev = q
    pezzo('trofeo_anse', M['argento'], anse, (x, 0, z), ry)

def casco(M, x, z, ry):
    pezzo('casco_supporto', M['l_nero'], lambda bm: cil(bm, (0, 0, 1.03), 0.05, 0.05, 0.14, 24), (x, 0, z), ry)
    def guscio(bm):
        sfera(bm, (0, 0, 1.2), (0.135, 0.15, 0.145), 48, 24)
        # tolgo l'apertura della visiera (davanti, -y) e il fondo
        tolte = [f for f in bm.faces if (f.calc_center_median().y < -0.07 and abs(f.calc_center_median().z - 1.2) < 0.05 and abs(f.calc_center_median().x) < 0.1) or f.calc_center_median().z < 1.1]
        bmesh.ops.delete(bm, geom=tolte, context='FACES')
    pezzo('casco_guscio', M['c_bianco'], guscio, (x, 0, z), ry)
    def fascia(bm):
        sfera(bm, (0, 0, 1.2), (0.137, 0.152, 0.147), 48, 24)
        tieni = lambda c: (c.z > 1.27 and abs(c.x) < 0.05) or (1.12 < c.z < 1.16 and c.y > -0.05)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not tieni(f.calc_center_median())], context='FACES')
    pezzo('casco_blu', M['c_blu'], fascia, (x, 0, z), ry)
    def rosso(bm):
        sfera(bm, (0, 0, 1.2), (0.138, 0.153, 0.148), 48, 24)
        tieni = lambda c: (c.z > 1.27 and 0.05 < abs(c.x) < 0.07)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not tieni(f.calc_center_median())], context='FACES')
    pezzo('casco_rosso', M['c_rosso'], rosso, (x, 0, z), ry)
    def vis(bm):
        sfera(bm, (0, 0, 1.2), (0.14, 0.155, 0.15), 48, 24)
        tieni = lambda c: c.y < -0.06 and abs(c.z - 1.2) < 0.055 and abs(c.x) < 0.115
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not tieni(f.calc_center_median())], context='FACES')
    pezzo('casco_visiera', M['visiera'], vis, (x, 0, z), ry)

def volante(M, x, z, ry):
    pezzo('volante_supporto', M['l_nero'], lambda bm: (box(bm, (0, 0.05, 1.0), (0.2, 0.14, 0.03)), tubo(bm, (0, 0.05, 1.0), (0, 0.0, 1.17), 0.012)), (x, 0, z), ry)
    R = Matrix.Rotation(math.radians(-70), 4, 'X')
    def corpo(bm):
        box(bm, (0, 0, 0), (0.27, 0.035, 0.15), 0.01, M=Matrix.Translation((0, 0, 1.25)) @ R)
    pezzo('volante', M['l_nero'], corpo, (x, 0, z), ry)
    def impugnature(bm):
        for s in (-1, 1): cil(bm, (s * 0.15, 0, 0), 0.026, 0.026, 0.15, 16)
        bmesh.ops.transform(bm, matrix=Matrix.Translation((0, 0, 1.25)) @ R, verts=bm.verts)
    pezzo('volante_impugnature', M['alcantara'], impugnature, (x, 0, z), ry)
    def bottoni(bm):
        for i, (bx, bz) in enumerate([(-0.07, 0.04), (0.07, 0.04), (-0.07, -0.03), (0.07, -0.03), (-0.035, -0.05), (0.035, -0.05)]):
            cil(bm, (bx, -0.022, bz), 0.011, 0.011, 0.012, 12, asse='y')
        bmesh.ops.transform(bm, matrix=Matrix.Translation((0, 0, 1.25)) @ R, verts=bm.verts)
    pezzo('volante_pulsanti', M['pulsanti'], bottoni, (x, 0, z), ry)

def ruota_bm(bm, c=(0, 0, 0), r=0.33, w=0.36, asse='y'):
    # gomma (profilo arrotondato) ruotata attorno all'asse locale z, poi girata
    prof = [(0.21, -w / 2), (0.25, -w / 2), (r - 0.03, -w / 2 + 0.005), (r, -w / 2 + 0.04), (r, w / 2 - 0.04), (r - 0.03, w / 2 - 0.005), (0.25, w / 2), (0.21, w / 2)]
    prima = set(bm.verts); tornio(bm, prof, 48)
    vs = [v for v in bm.verts if v not in prima]
    M = Matrix.Translation(c) @ (Matrix.Rotation(math.pi / 2, 4, 'X') if asse == 'y' else Matrix.Identity(4))
    bmesh.ops.transform(bm, matrix=M, verts=vs)
def cerchio_bm(bm, c=(0, 0, 0), w=0.36, asse='y'):
    prima = set(bm.verts)
    tornio(bm, [(0.0, -w / 2 + 0.03), (0.06, -w / 2 + 0.03), (0.07, 0.02), (0.205, 0.0), (0.212, -w / 2 + 0.02), (0.212, w / 2 - 0.02), (0.2, w / 2 - 0.02), (0.19, 0.03), (0.0, 0.05)], 36)
    vs = [v for v in bm.verts if v not in prima]
    M = Matrix.Translation(c) @ (Matrix.Rotation(math.pi / 2, 4, 'X') if asse == 'y' else Matrix.Identity(4))
    bmesh.ops.transform(bm, matrix=M, verts=vs)

def ruota_espo(M, x, z, ry):
    # ruota da esposizione su un supporto basso
    pezzo('ruota_base', M['blu'], lambda bm: box(bm, (0, 0, 0.06), (0.9, 0.6, 0.12), 0.01), (x, 0, z), ry)
    pezzo('ruota_perno', M['acciaio'], lambda bm: (tubo(bm, (0, 0.1, 0.12), (0, 0.1, 0.45), 0.03), tubo(bm, (0, 0.1, 0.45), (0, -0.05, 0.45), 0.03)), (x, 0, z), ry)
    pezzo('ruota_gomma', M['gomma'], lambda bm: ruota_bm(bm, (0, -0.05, 0.46)), (x, 0, z), ry)
    pezzo('ruota_cerchio', M['acciaio'], lambda bm: cerchio_bm(bm, (0, -0.05, 0.46)), (x, 0, z), ry)

def pila_gomme(M, x, z, n=4, coperta=True):
    def k(bm):
        for i in range(n): ruota_bm(bm, (0, 0, 0.18 + i * 0.37), asse='z')
    pezzo('pila_gomme', M['gomma'], k, (x, 0, z))
    if coperta:
        def kc(bm):
            prima = set(bm.verts)
            tornio(bm, [(0.0, 0.74 + 0.37 * (n - 2) - 0.0), (0.345, 0.74 + 0.37 * (n - 2)), (0.35, 0.37 * (n - 2) + 0.02), (0.35, 0.37 * n + 0.01), (0.0, 0.37 * n + 0.012)], 40)
        pezzo('coperta', M['coperta'], kc, (x, 0, z))

def motore(M, x, z, ry):
    # Cosworth DFV stilizzato (V8 a 90°) con il cambio, su un cavalletto
    pezzo('cavalletto', M['nero'], lambda bm: [box(bm, (sx, sy, 0.33), (0.05, 0.05, 0.66)) for sx in (-0.55, 0.55) for sy in (-0.28, 0.28)] + [box(bm, (0, sy, 0.66), (1.2, 0.05, 0.05)) for sy in (-0.28, 0.28)] + [box(bm, (sx, 0, 0.66), (0.05, 0.6, 0.05)) for sx in (-0.55, 0.55)] + [box(bm, (0, 0, 0.12), (1.2, 0.6, 0.04))], (x, 0, z), ry)
    def blocco(bm):
        box(bm, (-0.12, 0, 0.84), (0.62, 0.3, 0.3), 0.02)              # basamento
        box(bm, (-0.12, 0, 0.7), (0.66, 0.24, 0.06), 0.01)             # coppa
        box(bm, (0.42, 0, 0.83), (0.5, 0.26, 0.26), 0.02)              # cambio
        cil(bm, (0.2, 0, 0.83), 0.2, 0.2, 0.09, 40, asse='x')          # campana
    pezzo('motore_blocco', M['alu'], blocco, (x, 0, z), ry)
    def bancate(bm):
        for s in (-1, 1):
            box(bm, (0, 0, 0), (0.6, 0.17, 0.25), 0.02, M=Matrix.Translation((-0.12, s * 0.16, 1.07)) @ Matrix.Rotation(-s * math.radians(45), 4, 'X'))
    pezzo('motore_bancate', M['alu'], bancate, (x, 0, z), ry)
    def coperchi(bm):
        for s in (-1, 1):
            box(bm, (0, 0, 0), (0.62, 0.11, 0.07), 0.02, M=Matrix.Translation((-0.12, s * 0.245, 1.17)) @ Matrix.Rotation(-s * math.radians(45), 4, 'X'))
    pezzo('motore_coperchi', M['motnero'], coperchi, (x, 0, z), ry)
    def trombe(bm):
        for i in range(4):
            for s in (-1, 1): cil(bm, (-0.34 + i * 0.145, s * 0.055, 1.2), 0.022, 0.036, 0.16, 20)
    pezzo('motore_trombette', M['trombette'], trombe, (x, 0, z), ry)
    def scarichi(bm):
        for i in range(4):
            for s in (-1, 1):
                xx = -0.34 + i * 0.145
                p0, p1, p2, p3 = (xx, s * 0.27, 0.96), (xx, s * 0.36, 0.9), (xx + 0.05, s * 0.36, 0.72), (0.3, s * 0.2 , 0.66)
                tubo(bm, p0, p1, 0.022, 10); tubo(bm, p1, p2, 0.022, 10); tubo(bm, p2, p3, 0.022, 10)
    pezzo('motore_scarichi', M['scarico'], scarichi, (x, 0, z), ry)

def alettone(M, x, z, ry):
    pezzo('alettone_base', M['nero'], lambda bm: (box(bm, (0, 0, 0.04), (1.3, 0.6, 0.08), 0.01), box(bm, (0, 0, 0.55), (0.08, 0.08, 0.95))), (x, 0, z), ry)
    def ali(bm):
        box(bm, (0, 0, 1.05), (1.1, 0.42, 0.04), 0.012)
        box(bm, (0, 0, 0), (1.1, 0.26, 0.03), 0.01, M=Matrix.Translation((0, 0.22, 1.2)) @ Matrix.Rotation(math.radians(35), 4, 'X'))
    pezzo('alettone_profili', M['bianco'], ali, (x, 0, z), ry)
    pezzo('alettone_paratie', M['blu'], lambda bm: [box(bm, (s * 0.56, 0.05, 1.15), (0.02, 0.75, 0.6), 0.006) for s in (-1, 1)], (x, 0, z), ry)

def panca(M, x, z, ry):
    pezzo('panca_seduta', M['cuscino'], lambda bm: box(bm, (0, 0, 0.42), (2.2, 0.55, 0.1), 0.03), (x, 0, z), ry)
    pezzo('panca_gambe', M['acciaio'], lambda bm: [box(bm, (sx, 0, 0.18), (0.06, 0.5, 0.36)) for sx in (-0.9, 0.9)] + [box(bm, (0, 0, 0.36), (1.9, 0.05, 0.03))], (x, 0, z), ry)

def podio(M, x, z, ry):
    # tre gradini (2° a sinistra, 1° al centro, 3° a destra visti dal corridoio), fondale blu con la scritta (T_)
    gr = [(-1.55, 0.6, '2'), (0.0, 0.95, '1'), (1.55, 0.4, '3')]
    pezzo('podio', M['bianco'], lambda bm: [box(bm, (gx, 0, h / 2), (1.5, 1.3, h), 0.015) for gx, h, _ in gr], (x, 0, z), ry)
    pezzo('podio_bordi', M['blu'], lambda bm: [box(bm, (gx, 0, h + 0.004), (1.52, 1.32, 0.012)) for gx, h, _ in gr], (x, 0, z), ry)
    for gx, h, n in gr:
        c = Vector((gx, -0.652, h * 0.5)); ang = ry
        p = Matrix.Rotation(ry, 4, 'Z') @ c
        pezzo_piano('podio_n' + n, mat('T_podio_' + n, (1, 1, 1), 0.5), 0.9, min(0.5, h * 0.8), (x + p.x, p.z, z - p.y), ry)
    pezzo('fondale', M['blu'], lambda bm: box(bm, (0, 0.95, 1.7), (4.8, 0.12, 3.4), 0.01), (x, 0, z), ry)
    p = Matrix.Rotation(ry, 4, 'Z') @ Vector((0, 0.885, 2.1))
    pezzo_piano('fondale_scritta', mat('T_fondale', (1, 1, 1), 0.5), 4.6, 2.4, (x + p.x, p.z, z - p.y), ry)
    trofeo_grande(M, x, z, ry)

def trofeo_grande(M, x, z, ry):
    def k(bm):
        tornio(bm, [(0.0, 0.95), (0.13, 0.95), (0.12, 0.99), (0.05, 1.03), (0.035, 1.18), (0.06, 1.22), (0.17, 1.3), (0.21, 1.42), (0.215, 1.5), (0.19, 1.5), (0.18, 1.43), (0.0, 1.41)], seg=48)
    pezzo('trofeo_grande', M['argento'], k, (x, 0, z), ry)

def schermo(M, x, z, ry):
    pezzo('schermo_telaio', M['nero'], lambda bm: (box(bm, (0, 0.06, 2.25), (4.6, 0.12, 2.7), 0.015), [box(bm, (sx, 0.12, 0.6), (0.1, 0.1, 1.2)) for sx in (-1.6, 1.6)], [box(bm, (sx, 0.12, 0.02), (0.5, 0.7, 0.04)) for sx in (-1.6, 1.6)]), (x, 0, z), ry)
    p = Matrix.Rotation(ry, 4, 'Z') @ Vector((0, -0.002, 2.25))
    pezzo_piano('schermo', M['schermo'], 4.4, 2.5, (x + p.x, p.z, z - p.y), ry)

def stendardo(M, i, x, z, yAlto):
    pezzo('stendardo_asta', M['acciaio'], lambda bm: (cil(bm, (0, 0, 6.62), 0.02, 0.02, 1.8, 12, asse='x'), tubo(bm, (-0.85, 0, 6.62), (-0.85, 0, yAlto), 0.004, 6), tubo(bm, (0.85, 0, 6.62), (0.85, 0, yAlto), 0.004, 6)), (x, 0, z))
    pezzo_piano(f'stendardo_{i}', mat(f'T_stendardo_{i}', (1, 1, 1), 0.7), 1.6, 3.7, (x, 6.6 - 1.86, z), 0.0, doppio=True, spessore=0.01)


# ================================================================== pezzi nuovi (Lotus v2, Pionieri v2)
def paletti_fila(M, pts, nome='paletti'):
    """paletti con cordoni a festone lungo una linea spezzata [(x, z), ...]"""
    def k(bm):
        for x, z in pts:
            p = B(x, 0, z)
            tornio(bm, [(0.0, 0.0), (0.17, 0.0), (0.17, 0.025), (0.05, 0.05), (0.028, 0.08), (0.028, 0.9), (0.045, 0.93), (0.045, 0.98), (0.0, 1.0)], seg=24, c=(p.x, p.y, 0))
    pezzo(nome, M['cromo'], k, (0, 0, 0))
    def kc(bm):
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
            n = 10; prev = None
            for i in range(n + 1):
                t = i / n; x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t; y = 0.9 - 0.16 * math.sin(math.pi * t)
                q = B(x, y, z)
                if prev is not None: tubo(bm, prev, q, 0.022, 8)
                prev = q
    pezzo(nome + '_cordoni', M['cordone'], kc, (0, 0, 0))

def paletti_arco(M, xc, zc, verso, R, angoli):
    a0 = math.atan2(verso[1], verso[0])
    pts = [(xc + R * math.cos(a0 + math.radians(a)), zc + R * math.sin(a0 + math.radians(a))) for a in angoli]
    paletti_fila(M, pts)
    return pts

def casco_aperto(M, x, z, ry, guscio='c_guscio', fascia='c_fascia'):
    """casco aperto anni Cinquanta-Sessanta, con la visierina e gli occhialoni"""
    pezzo('casco_supporto', M['l_nero'], lambda bm: cil(bm, (0, 0, 1.03), 0.05, 0.05, 0.14, 24), (x, 0, z), ry)
    def g(bm):
        sfera(bm, (0, 0, 1.17), (0.13, 0.145, 0.14), 48, 24)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < 1.16 and f.calc_center_median().y < 0.02 or f.calc_center_median().z < 1.09], context='FACES')
    pezzo('casco_guscio', M[guscio], g, (x, 0, z), ry)
    def f(bm):
        sfera(bm, (0, 0, 1.17), (0.132, 0.147, 0.142), 48, 24)
        bmesh.ops.delete(bm, geom=[q for q in bm.faces if not (abs(q.calc_center_median().x) < 0.035 and q.calc_center_median().z > 1.2)], context='FACES')
    pezzo('casco_fascia', M[fascia], f, (x, 0, z), ry)
    pezzo('casco_visierina', M['l_nero'], lambda bm: box(bm, (0, -0.15, 1.24), (0.2, 0.08, 0.008), 0.003, M=Matrix.Rotation(math.radians(-12), 4, 'X') @ Matrix.Translation((0, 0, 0)) if False else None), (x, 0, z), ry)
    def occ(bm):
        for s in (-1, 1): cil(bm, (s * 0.048, -0.15, 1.2), 0.036, 0.036, 0.02, 24, asse='y')
        box(bm, (0, -0.152, 1.2), (0.03, 0.01, 0.012))
    pezzo('casco_occhiali', M['l_cromo2'], occ, (x, 0, z), ry)
    def lenti(bm):
        for s in (-1, 1): cil(bm, (s * 0.048, -0.162, 1.2), 0.028, 0.028, 0.006, 24, asse='y')
    pezzo('casco_lenti', M['visiera'], lenti, (x, 0, z), ry)
    def cinghia(bm):
        n = 24; prev = None
        for i in range(n + 1):
            a = math.radians(-160 + 320 * i / n)
            q = Vector((0.137 * math.sin(a) * 1.0, -0.15 * math.cos(a) * 1.0 + 0.0, 1.2))
            if prev is not None: tubo(bm, prev, q, 0.008, 6)
            prev = q
    pezzo('casco_cinghia', M['l_pelle'], cinghia, (x, 0, z), ry)

def volante_legno(M, x, z, ry):
    """volante d'epoca: corona di legno e tre razze d'alluminio"""
    pezzo('volante_supporto', M['l_nero'], lambda bm: (box(bm, (0, 0.05, 1.0), (0.2, 0.14, 0.03)), tubo(bm, (0, 0.05, 1.0), (0, 0.0, 1.17), 0.012)), (x, 0, z), ry)
    R = Matrix.Translation((0, 0, 1.3)) @ Matrix.Rotation(math.radians(-75), 4, 'X')
    def corona(bm):
        prima = set(bm.verts)
        g = bmesh.ops.create_circle(bm, cap_ends=False, segments=14, radius=0.018, matrix=Matrix.Translation((0.19, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
        bmesh.ops.spin(bm, geom=g['verts'] + list({e for v in g['verts'] for e in v.link_edges}), cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=64, use_merge=True)
        bmesh.ops.transform(bm, matrix=R, verts=[v for v in bm.verts if v not in prima])
    pezzo('volante_corona', M['l_legno'], corona, (x, 0, z), ry)
    def razze(bm):
        prima = set(bm.verts)
        cil(bm, (0, 0, 0), 0.04, 0.04, 0.05, 24)
        for a in (90, 210, 330):
            t = math.radians(a); box(bm, (0.1 * math.cos(t), 0.1 * math.sin(t), 0.0), (0.17, 0.022, 0.006), 0.002, M=Matrix.Rotation(t, 4, 'Z') @ Matrix.Translation((0, 0, 0)) if False else None)
        bmesh.ops.transform(bm, matrix=R, verts=[v for v in bm.verts if v not in prima])
    def razze2(bm):
        prima = set(bm.verts)
        cil(bm, (0, 0, 0), 0.04, 0.04, 0.05, 24)
        for a in (90, 210, 330):
            t = math.radians(a)
            tubo(bm, (0.035 * math.cos(t), 0.035 * math.sin(t), 0), (0.18 * math.cos(t), 0.18 * math.sin(t), 0), 0.011, 8)
        bmesh.ops.transform(bm, matrix=R, verts=[v for v in bm.verts if v not in prima])
    pezzo('volante_razze', M['l_cromo2'], razze2, (x, 0, z), ry)

def ruota_raggi(M, x, z, ry, base='blu'):
    """ruota a raggi d'epoca (gomma alta e stretta, raggi incrociati, galletto) su un supporto"""
    yc = 0.5
    pezzo('ruota_base', M[base], lambda bm: box(bm, (0, 0, 0.06), (0.9, 0.5, 0.12), 0.01), (x, 0, z), ry)
    pezzo('ruota_perno', M['acciaio'], lambda bm: (tubo(bm, (0, 0.12, 0.12), (0, 0.12, yc), 0.03), tubo(bm, (0, 0.12, yc), (0, 0.0, yc), 0.03)), (x, 0, z), ry)
    def gomma(bm):
        prof = [(0.3, -0.08), (0.33, -0.085), (0.37, -0.07), (0.385, -0.03), (0.385, 0.03), (0.37, 0.07), (0.33, 0.085), (0.3, 0.08)]
        prima = set(bm.verts); tornio(bm, prof, 64)
        bmesh.ops.transform(bm, matrix=Matrix.Translation((0, -0.05, yc)) @ Matrix.Rotation(math.pi / 2, 4, 'X'), verts=[v for v in bm.verts if v not in prima])
    pezzo('ruota_gomma', M['gomma'], gomma, (x, 0, z), ry)
    def cerchio(bm):
        prima = set(bm.verts)
        tornio(bm, [(0.3, -0.07), (0.305, -0.06), (0.29, -0.055), (0.29, 0.055), (0.305, 0.06), (0.3, 0.07), (0.285, 0.07), (0.28, -0.07)], 64)
        cil(bm, (0, 0, 0), 0.06, 0.06, 0.16, 24)
        bmesh.ops.transform(bm, matrix=Matrix.Translation((0, -0.05, yc)) @ Matrix.Rotation(math.pi / 2, 4, 'X'), verts=[v for v in bm.verts if v not in prima])
    pezzo('ruota_cerchio', M['l_cromo2'], cerchio, (x, 0, z), ry)
    def raggi(bm):
        n = 36
        for i in range(n):
            a = 2 * math.pi * i / n; s = 1 if i % 2 else -1
            h = (0.055 * math.cos(a + s * 0.5), 0.055 * math.sin(a + s * 0.5), s * 0.06)
            r = (0.285 * math.cos(a), 0.285 * math.sin(a), s * 0.02)
            tubo(bm, Vector(h), Vector(r), 0.0035, 5)
        bmesh.ops.transform(bm, matrix=Matrix.Translation((0, -0.05, yc)) @ Matrix.Rotation(math.pi / 2, 4, 'X'), verts=bm.verts)
    pezzo('ruota_raggi', M['l_cromo2'], raggi, (x, 0, z), ry)
    def galletto(bm):
        for a in (0, math.pi / 2):
            box(bm, (0, 0, 0), (0.2, 0.03, 0.03), 0.008, M=Matrix.Translation((0, -0.14, yc)) @ Matrix.Rotation(a, 4, 'Y'))
        cil(bm, (0, -0.12, yc), 0.04, 0.04, 0.05, 16, asse='y')
    pezzo('ruota_galletto', M['l_ottone'] if 'l_ottone' in M else M['l_cromo2'], galletto, (x, 0, z), ry)

def motore_linea(M, x, z, ry):
    """otto cilindri in linea anni Cinquanta (stilizzato): basamento, due coperchi delle camme, compressore davanti, collettori di scarico"""
    pezzo('cavalletto', M['legno'], lambda bm: [box(bm, (sx, sy, 0.33), (0.07, 0.07, 0.66)) for sx in (-0.6, 0.6) for sy in (-0.25, 0.25)] + [box(bm, (0, sy, 0.66), (1.3, 0.07, 0.06)) for sy in (-0.25, 0.25)] + [box(bm, (sx, 0, 0.66), (0.07, 0.56, 0.06)) for sx in (-0.6, 0.6)] + [box(bm, (0, 0, 0.1), (1.3, 0.56, 0.04))], (x, 0, z), ry)
    def blocco(bm):
        box(bm, (0, 0, 0.86), (1.1, 0.26, 0.34), 0.02)        # basamento e cilindri
        box(bm, (0, 0, 0.72), (1.0, 0.3, 0.08), 0.015)        # coppa
        box(bm, (0.68, 0, 0.84), (0.26, 0.2, 0.22), 0.02)     # cambio
    pezzo('motore_blocco', M['alu'], blocco, (x, 0, z), ry)
    def camme(bm):
        for s in (-1, 1): box(bm, (0, s * 0.065, 1.09), (1.06, 0.1, 0.1), 0.03)
    pezzo('motore_camme', M['motrosso'], camme, (x, 0, z), ry)
    def compressore(bm):
        cil(bm, (-0.62, 0, 0.95), 0.12, 0.12, 0.22, 32, asse='x')
        box(bm, (-0.36, 0.17, 0.98), (0.5, 0.1, 0.1), 0.02)
    pezzo('motore_compressore', M['alu'], compressore, (x, 0, z), ry)
    def scarichi(bm):
        for i in range(8):
            xx = -0.46 + i * 0.13
            tubo(bm, (xx, -0.13, 0.92), (xx, -0.24, 0.88), 0.02, 10); tubo(bm, (xx, -0.24, 0.88), (xx + 0.08, -0.25, 0.72), 0.02, 10)
        tubo(bm, (-0.42, -0.25, 0.72), (0.62, -0.25, 0.66), 0.035, 12)
    pezzo('motore_scarichi', M['scarico'], scarichi, (x, 0, z), ry)

def stendardo2(M, nome, x, z, ry, yAlto, w=1.6, h=3.7, ytop=6.6, asta='acciaio'):
    """stendardo appeso con due cavi: la faccia (T_) ha il disegno fatto dal sito, su entrambi i lati"""
    pezzo(nome + '_asta', M[asta], lambda bm: (cil(bm, (0, 0, ytop + 0.02), 0.02, 0.02, w + 0.2, 12, asse='x'), tubo(bm, (-w / 2 + 0.05, 0, ytop + 0.02), (-w / 2 + 0.05, 0, yAlto), 0.004, 6), tubo(bm, (w / 2 - 0.05, 0, ytop + 0.02), (w / 2 - 0.05, 0, yAlto), 0.004, 6)), (x, 0, z), ry)
    pezzo_piano(nome, mat('T_' + nome, (1, 1, 1), 0.7), w, h, (x, ytop - h / 2 - 0.02, z), ry, doppio=True, spessore=0.01)

def schermo_appeso(M, x, z, ry, yc, yAlto, w=4.4, h=2.5):
    pezzo('schermo_telaio', M['nero'], lambda bm: (box(bm, (0, 0.06, yc), (w + 0.2, 0.12, h + 0.2), 0.015), [tubo(bm, (sx, 0.06, yc + h / 2 + 0.1), (sx, 0.06, yAlto), 0.006, 6) for sx in (-w / 2 + 0.3, w / 2 - 0.3)]), (x, 0, z), ry)
    p = Matrix.Rotation(ry, 4, 'Z') @ Vector((0, -0.002, yc))
    pezzo_piano('schermo', M['schermo'], w, h, (x + p.x, p.z, z - p.y), ry)

def lavagna_box(M, nome, x, z, ry):
    pezzo('lavagna_asta', M['acciaio'], lambda bm: (tubo(bm, (0, 0, 0.02), (0, 0, 1.3), 0.02), cil(bm, (0, 0, 0.02), 0.22, 0.22, 0.04, 24)), (x, 0, z))
    pezzo('lavagna_cornice', M['nero'], lambda bm: box(bm, (0, 0.02, 1.75), (0.66, 0.04, 0.92), 0.008), (x, 0, z), ry)
    p = Matrix.Rotation(ry, 4, 'Z') @ Vector((0, -0.002, 1.75))
    pezzo_piano(nome, mat('T_' + nome, (1, 1, 1), 0.6), 0.6, 0.86, (x + p.x, p.z, z - p.y), ry)

def cassettiera(M, x, z, ry=0.0):
    def cass(bm):
        box(bm, (0, 0, 0.55), (1.2, 0.6, 1.0), 0.012)
        for i in range(6): box(bm, (0, -0.302, 0.18 + i * 0.15), (1.1, 0.01, 0.006))
    pezzo('cassettiera', M['blu'], cass, (x, 0, z), ry)
    pezzo('cassettiera_maniglie', M['acciaio'], lambda bm: [box(bm, (0, -0.31, 0.24 + i * 0.15), (0.6, 0.02, 0.015)) for i in range(6)] + [box(bm, (sx, 0, 0.03), (0.08, 0.08, 0.06)) for sx in (-0.5, 0.5)], (x, 0, z), ry)

def finisci(pezzi_sala):
    for o in pezzi_sala:
        nm = o.active_material.name if o.active_material else ''
        o['gruppo'] = 'arredo' if nm.startswith(('A_', 'T_')) else 'libero'
