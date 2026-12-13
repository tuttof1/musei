# Attrezzi comuni per l'arredo (copia adattata di officina/script/arredo_williams.py, per Brawn GP e Mai vincitrici).
# Costruito in Blender, cotto con la luce della sala ed esportato a parte.
# Nomi dei materiali: A_ = cotto (mappa di luce), T_ = cotto con un disegno fatto dal sito (scritte), L_ = libero (luce dai riflessi),
# V_ = vetro, S_ = schermo luminoso. Coordinate come nel sito (three.js: y in alto, si entra da z = 18 guardando verso -z).
import bpy, bmesh, math, os
from mathutils import Vector, Matrix

PH = os.environ.get('PH', '/home/claude/lavoro/ph/mod')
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

# ------------------------------------------------------------------ materiali
PAL = dict(blu=(0.03, 0.055, 0.15), bluchiaro=(0.08, 0.27, 0.65), cuscino=(0.035, 0.06, 0.16), coperta=(0.05, 0.08, 0.26), c_blu=(0.02, 0.05, 0.25),
           c_rosso=(0.7, 0.03, 0.04), c_bianco=(0.9, 0.9, 0.9), cordone=(0.03, 0.06, 0.2), bianco=(0.86, 0.86, 0.85))
def materiali(pal=None):
    p = dict(PAL); p.update(pal or {})
    return dict(
        bianco=mat('A_bianco', p['bianco'], 0.42), blu=mat('A_blu', p['blu'], 0.45), bluchiaro=mat('A_blu_chiaro', p['bluchiaro'], 0.4),
        legno=mat('A_legno', (0.42, 0.27, 0.15), 0.55), acciaio=mat('A_acciaio', (0.55, 0.56, 0.58), 0.35, 0.5), nero=mat('A_nero', (0.025, 0.025, 0.028), 0.55),
        gomma=mat('A_gomma', (0.018, 0.018, 0.02), 0.85), box=mat('A_pav_box', (0.16, 0.17, 0.18), 0.32), giallo=mat('A_giallo', (0.85, 0.62, 0.04), 0.5),
        coperta=mat('A_coperta', p['coperta'], 0.9), alu=mat('A_motore', (0.52, 0.53, 0.55), 0.32, 0.5), motnero=mat('A_motore_nero', (0.04, 0.04, 0.045), 0.45),
        rosso=mat('A_rosso', (0.55, 0.04, 0.05), 0.45), carbonio=mat('A_carbonio', (0.02, 0.02, 0.022), 0.3),
        cuscino=mat('A_cuscino', p['cuscino'], 0.85),
        cromo=mat('L_cromo', (0.8, 0.8, 0.82), 0.12, 0.5), cordone=mat('L_cordone', p['cordone'], 0.9), argento=mat('L_argento', (0.86, 0.86, 0.88), 0.1, 0.5),
        vetro=mat('V_vetro', (0.9, 0.95, 0.97), 0.02, alpha=0.14), schermo=mat('S_schermo', (0.0, 0.0, 0.0), 0.3, emis=(0.75, 0.8, 0.9), forza=6.0),
        trombette=mat('L_lucido', (0.85, 0.86, 0.88), 0.08, 0.5), scarico=mat('L_scarico', (0.25, 0.2, 0.18), 0.35, 0.5),
        c_bianco=mat('L_casco_bianco', p['c_bianco'], 0.15), c_blu=mat('L_casco_blu', p['c_blu'], 0.15), c_rosso=mat('L_casco_rosso', p['c_rosso'], 0.15),
        visiera=mat('L_visiera', (0.01, 0.01, 0.012), 0.03), l_nero=mat('L_nero', (0.02, 0.02, 0.022), 0.5), l_legno=mat('L_legno', (0.25, 0.14, 0.07), 0.35),
        pulsanti=mat('L_pulsanti', (0.9, 0.55, 0.05), 0.4), alcantara=mat('L_alcantara', (0.03, 0.03, 0.035), 0.95),
    )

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

def stendardo(M, nome, x, z, ytop, ry=0.0, alto=3.2, largo=1.5):
    # asta orizzontale appesa al soffitto con due cavi, telo doppio (T_<nome>) sotto
    ya = ytop - 0.45
    pezzo('stendardo_asta', M['acciaio'], lambda bm: (cil(bm, (0, 0, ya), 0.02, 0.02, largo + 0.2, 12, asse='x'), tubo(bm, (-largo / 2, 0, ya), (-largo / 2, 0, ytop), 0.004, 6), tubo(bm, (largo / 2, 0, ya), (largo / 2, 0, ytop), 0.004, 6)), (x, 0, z), ry)
    pezzo_piano(nome, mat(nome, (1, 1, 1), 0.7), largo, alto, (x, ya - 0.02 - alto / 2, z), ry, doppio=True, spessore=0.01)


# ------------------------------------------------------------------ pezzi nuovi (Brawn GP e Mai vincitrici)
def paletti_linea(M, pts, chiusa=False):
    # paletti cromati sui punti (x, z) del sito, con i cordoni a festone tra un paletto e l'altro
    def k(bm):
        for x, z in pts:
            p = B(x, 0, z)
            tornio(bm, [(0.0, 0.0), (0.17, 0.0), (0.17, 0.025), (0.05, 0.05), (0.028, 0.08), (0.028, 0.9), (0.045, 0.93), (0.045, 0.98), (0.0, 1.0)], seg=20, c=(p.x, p.y, 0))
    pezzo('paletti', M['cromo'], k, (0, 0, 0))
    cop = list(zip(pts, pts[1:])) + ([(pts[-1], pts[0])] if chiusa else [])
    def kc(bm):
        for (x0, z0), (x1, z1) in cop:
            n = 10; prev = None
            for i in range(n + 1):
                t = i / n; x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t; y = 0.9 - 0.16 * math.sin(math.pi * t)
                q = B(x, y, z)
                if prev is not None: tubo(bm, prev, q, 0.022, 8)
                prev = q
    pezzo('cordoni', M['cordone'], kc, (0, 0, 0))
    ost = [(x, z, 0.22) for x, z in pts]
    for (xa, za), (xb, zb) in cop:   # anche lungo i cordoni, così non si passa tra un paletto e l'altro
        L = math.hypot(xb - xa, zb - za); n = max(1, int(L / 0.45))
        ost += [(xa + (xb - xa) * i / n, za + (zb - za) * i / n, 0.12) for i in range(1, n)]
    return ost

def arco(xc, zc, R, a0, a1, n):
    # punti su un arco (angoli in gradi, misurati nel piano x-z del sito: 0 = +x, 90 = +z)
    return [(xc + R * math.cos(math.radians(a0 + (a1 - a0) * i / (n - 1))), zc + R * math.sin(math.radians(a0 + (a1 - a0) * i / (n - 1)))) for i in range(n)]

def schermo_parete(M, nome_s, x, z, ry, w=4.4, h=2.5, yc=2.6):
    # schermo appeso alla parete: cornice nera sottile e la faccia luminosa (S_)
    pezzo('schermo_cornice', M['nero'], lambda bm: box(bm, (0, 0.05, yc), (w + 0.16, 0.1, h + 0.16), 0.01), (x, 0, z), ry)
    p = Matrix.Rotation(ry, 4, 'Z') @ Vector((0, -0.004, yc))
    pezzo_piano(nome_s, M['schermo'], w, h, (x + p.x, p.z, z - p.y), ry)

def schermo_piedi(M, nome_s, x, z, ry, w=3.2, h=1.8, yc=1.9):
    pezzo('schermo_telaio', M['nero'], lambda bm: (box(bm, (0, 0.06, yc), (w + 0.16, 0.1, h + 0.16), 0.012), [box(bm, (sx, 0.1, (yc - h / 2) / 2), (0.08, 0.08, yc - h / 2)) for sx in (-w * 0.35, w * 0.35)], [box(bm, (sx, 0.1, 0.02), (0.45, 0.6, 0.04)) for sx in (-w * 0.35, w * 0.35)]), (x, 0, z), ry)
    p = Matrix.Rotation(ry, 4, 'Z') @ Vector((0, -0.002, yc))
    pezzo_piano(nome_s, M['schermo'], w, h, (x + p.x, p.z, z - p.y), ry)

def totem(M, nome, x, z, ry, w=1.3, h=1.9, col='nero'):
    # pannello in piedi a due facce (disegno fatto dal sito: T_<nome>)
    pezzo('totem', M[col], lambda bm: (box(bm, (0, 0, 0.03), (w * 0.7, 0.5, 0.06), 0.008), box(bm, (0, 0, 0.12 + h / 2), (w + 0.06, 0.07, h + 0.06), 0.01)), (x, 0, z), ry)
    pezzo_piano(nome, mat(nome, (1, 1, 1), 0.6), w, h, (x, 0.12 + h / 2, z), ry, doppio=True, spessore=0.075)

def lavagna(M, nome, x, z, ry):
    pezzo('lavagna_asta', M['acciaio'], lambda bm: (tubo(bm, (0, 0, 0.02), (0, 0, 1.3), 0.02), cil(bm, (0, 0, 0.02), 0.22, 0.22, 0.04, 24)), (x, 0, z))
    pezzo('lavagna_cornice', M['nero'], lambda bm: box(bm, (0, 0.02, 1.75), (0.66, 0.04, 0.92), 0.008), (x, 0, z), ry)
    p = Matrix.Rotation(ry, 4, 'Z') @ Vector((0, -0.002, 1.75))
    pezzo_piano(nome, mat(nome, (1, 1, 1), 0.6), 0.6, 0.86, (x + p.x, p.z, z - p.y), ry)

def pavimento_zona(M, chiave, x0, x1, z0, z1, bordo=None):
    pezzo('zona_pav', M[chiave], lambda bm: box(bm, (0, 0, 0.004), (x1 - x0, abs(z1 - z0), 0.008)), ((x0 + x1) / 2, 0, (z0 + z1) / 2))
    if bordo:
        def kb(bm):
            w = 0.08; L, D = x1 - x0, abs(z1 - z0)
            for sy in (-1, 1): box(bm, (0, sy * (D / 2 - w / 2), 0.009), (L, w, 0.004))
            for sx in (-1, 1): box(bm, (sx * (L / 2 - w / 2), 0, 0.009), (w, D, 0.004))
        pezzo('zona_bordo', M[bordo], kb, ((x0 + x1) / 2, 0, (z0 + z1) / 2))

def banco_lavoro(M, x, z, ry, L=2.2):
    pezzo('banco_piano', M['legno'], lambda bm: box(bm, (0, 0, 0.9), (L, 0.75, 0.06), 0.006), (x, 0, z), ry)
    pezzo('banco_gambe', M['acciaio'], lambda bm: [box(bm, (sx, sy, 0.44), (0.06, 0.06, 0.88)) for sx in (-L / 2 + 0.08, L / 2 - 0.08) for sy in (-0.3, 0.3)] + [box(bm, (0, 0, 0.18), (L - 0.1, 0.65, 0.03))], (x, 0, z), ry)

def pila_gomme_banda(M, x, z, n, colore_banda, nome_banda):
    # gomme slick con la banda colorata sul fianco (mescole Pirelli dal 2011)
    pila_gomme(M, x, z, n, coperta=False)
    mb = mat('A_banda_' + nome_banda, colore_banda, 0.5)
    def k(bm):
        for i in range(n):
            for s in (-1, 1):
                prima = set(bm.verts)
                tornio(bm, [(0.255, 0.0), (0.275, 0.0)], 48)
                vs = [v for v in bm.verts if v not in prima]
                bmesh.ops.transform(bm, matrix=Matrix.Translation((0, 0, 0.18 + i * 0.37 + s * 0.181)), verts=vs)
    pezzo('pila_bande', mb, k, (x, 0, z))

def muretto_box(M, x, z, ry, L=3.6, tv=3):
    # il muretto dei box anni '90: banco lungo con i monitor a tubo e i sostegni
    pezzo('muretto_banco', M['blu'], lambda bm: (box(bm, (0, 0, 0.5), (L, 0.8, 1.0), 0.012), box(bm, (0, 0.1, 1.02), (L + 0.1, 0.95, 0.04), 0.006)), (x, 0, z), ry)
    pezzo('muretto_tetto', M['nero'], lambda bm: ([box(bm, (sx, 0.35, 1.6), (0.06, 0.06, 1.2)) for sx in (-L / 2 + 0.1, L / 2 - 0.1)], box(bm, (0, 0.1, 2.2), (L + 0.2, 1.0, 0.05), 0.006)), (x, 0, z), ry)
    for i in range(tv):
        u = -L / 2 + L * (i + 0.5) / tv
        p = Matrix.Rotation(ry, 4, 'Z') @ Vector((u, 0.05, 0))
        importa('Television_01', (x + p.x, 1.04, z - p.y), ry=ry + math.pi, s=0.9)

def scrivania_tecnici(M, x, z, ry):
    importa('metal_office_desk', (x, 0, z), ry=ry)
    for u, rr in ((-0.55, 0.25), (0.5, -0.2)):
        p = Matrix.Rotation(ry, 4, 'Z') @ Vector((u, 0.05, 0))
        importa('classic_laptop', (x + p.x, 0.785, z - p.y), ry=ry + math.pi + rr, s=0.85)
    for u in (-0.55, 0.5):
        p = Matrix.Rotation(ry, 4, 'Z') @ Vector((u, -0.85, 0))
        importa('metal_stool_02', (x + p.x, 0, z - p.y), ry=ry + u)

def motore_ibrido(M, x, z, ry):
    # power unit stilizzata dal 2014: V6 turbo da 1,6 litri, turbina, batteria e centralina (MGU)
    pezzo('cavalletto', M['nero'], lambda bm: [box(bm, (sx, sy, 0.33), (0.05, 0.05, 0.66)) for sx in (-0.6, 0.6) for sy in (-0.32, 0.32)] + [box(bm, (0, sy, 0.66), (1.3, 0.05, 0.05)) for sy in (-0.32, 0.32)] + [box(bm, (0, 0, 0.12), (1.3, 0.7, 0.04))], (x, 0, z), ry)
    def blocco(bm):
        box(bm, (-0.05, 0, 0.84), (0.55, 0.3, 0.3), 0.02)
        for s in (-1, 1): box(bm, (0, 0, 0), (0.52, 0.16, 0.22), 0.02, M=Matrix.Translation((-0.05, s * 0.15, 1.05)) @ Matrix.Rotation(-s * math.radians(45), 4, 'X'))
        box(bm, (0.42, 0, 0.83), (0.36, 0.24, 0.24), 0.02)
    pezzo('pu_blocco', M['alu'], blocco, (x, 0, z), ry)
    def turbo(bm):
        cil(bm, (-0.42, 0, 1.0), 0.11, 0.11, 0.12, 32, asse='x'); cil(bm, (-0.42, 0, 1.0), 0.05, 0.06, 0.3, 24, asse='x')
        tubo(bm, (-0.42, 0, 1.12), (-0.2, 0, 1.25), 0.04, 12)
    pezzo('pu_turbo', M['trombette'], turbo, (x, 0, z), ry)
    pezzo('pu_batteria', M['bluchiaro'], lambda bm: box(bm, (0.05, 0, 0.72), (0.5, 0.26, 0.1), 0.01), (x, 0, z), ry)
    pezzo('pu_mgu', M['motnero'], lambda bm: (cil(bm, (0.2, 0.2, 0.86), 0.07, 0.07, 0.18, 24, asse='x'), box(bm, (-0.3, -0.24, 0.8), (0.22, 0.12, 0.16), 0.01)), (x, 0, z), ry)

def simulatore(M, nome_s, x, z, ry):
    # simulatore di guida: base, sedile da corsa, volante e tre schermi
    pezzo('sim_base', M['nero'], lambda bm: (box(bm, (0, 0.2, 0.08), (0.9, 1.7, 0.16), 0.01), box(bm, (0, 0.55, 0.38), (0.6, 0.6, 0.45), 0.03)), (x, 0, z), ry)
    pezzo('sim_sedile', M['cuscino'], lambda bm: (box(bm, (0, 0.55, 0.65), (0.5, 0.55, 0.1), 0.03), box(bm, (0, 0.85, 0.95), (0.5, 0.1, 0.6), 0.03)), (x, 0, z), ry)
    pezzo('sim_piantone', M['acciaio'], lambda bm: (tubo(bm, (0, -0.35, 0.16), (0, -0.35, 0.8), 0.03), tubo(bm, (0, -0.35, 0.8), (0, -0.1, 0.85), 0.025)), (x, 0, z), ry)
    pezzo('sim_volante', M['l_nero'], lambda bm: box(bm, (0, -0.08, 0.88), (0.28, 0.04, 0.15), 0.01), (x, 0, z), ry)
    for i, a in enumerate((-0.6, 0.0, 0.6)):
        R = Matrix.Rotation(ry, 4, 'Z')
        c = Vector((math.sin(a) * 1.1, -0.6 + (1 - math.cos(a)) * 1.1, 1.15))
        p = R @ c
        pezzo('sim_cornice', M['nero'], lambda bm: (box(bm, (0, 0.03, 0), (0.98, 0.05, 0.58), 0.006), box(bm, (0, 0.08, -0.62), (0.05, 0.05, 0.7))), (x + p.x, 0, z - p.y), ry - a)
        pezzo_piano(f'{nome_s}_{i}', mat(f'S_{nome_s}_{i}', (0, 0, 0), 0.3, emis=(0.75, 0.8, 0.9), forza=6.0), 0.92, 0.52, (x + p.x, 1.15, z - p.y), ry - a)

def bancone(M, x, z, ry, L=3.0, colore='bianco'):
    pezzo('bancone', M[colore], lambda bm: (box(bm, (0, 0, 0.55), (L, 0.6, 1.1), 0.02), box(bm, (0, -0.05, 1.12), (L + 0.1, 0.75, 0.04), 0.008)), (x, 0, z), ry)
    pezzo('bancone_fascia', M['bluchiaro'], lambda bm: box(bm, (0, -0.305, 0.85), (L - 0.1, 0.01, 0.12)), (x, 0, z), ry)

def diffusore(M, x, z, ry):
    # il «doppio diffusore» (stilizzato): il fondo che sale verso il retro, con i canali e il secondo piano sopra
    def k(bm):
        box(bm, (0, 0, 1.0), (1.2, 0.6, 0.02))
        for i in range(5): box(bm, (-0.5 + i * 0.25, 0.1, 1.08), (0.015, 0.4, 0.14), M=Matrix.Rotation(math.radians(-12), 4, 'X'))
        box(bm, (0, 0.18, 1.2), (1.0, 0.36, 0.02), M=Matrix.Translation((0, 0, 0)) @ Matrix.Rotation(math.radians(-14), 4, 'X'))
        box(bm, (0, 0.2, 1.06), (0.36, 0.3, 0.1))
    pezzo('diffusore', M['carbonio'], k, (x, 0, z), ry)
