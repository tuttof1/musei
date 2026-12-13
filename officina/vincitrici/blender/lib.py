# Costruttore comune delle sale (Renault, Vincitrici): geometria in coordinate three.js (x, y su, z),
# cottura della luce in Blender Cycles (DIFFUSE diretta + indiretta, senza colore = irradianza),
# denoise OIDN (filtro RTLightmap), esportazione glb per livello con due UV (0 = trama in metri, 1 = mappa di luce).
import bpy, bmesh, math, json, os, time, sys
import numpy as np

def T2B(x, y, z):            # three -> blender
    return (x, -z, y)

class Sala:
    def __init__(self, nome):
        self.nome = nome
        self.quads = {}        # gruppo -> lista di (punti[4] three, uv0[4])
        self.colori = {}       # gruppo -> colore (per la cottura: albedo che fa rimbalzare la luce)
        self.emit = []         # (punti, forza, colore) superfici che emettono (non cotte)
        self.luci = []         # luci area: (centro three, normale three, w, h, potenza W, colore)
        self.solidi = []       # oggetti che fanno ombra ma non si cuociono (vetrata telaio, ecc.)

    # ------------------------------------------------------------ primitive
    def quad(self, gruppo, p, colore=(0.8, 0.8, 0.8), uvm=True):
        """p = 4 punti three in senso antiorario visti dal lato della faccia."""
        if uvm:
            # uv0 in metri: proiezione sull'asse dominante della normale
            a, b, c = np.array(p[0]), np.array(p[1]), np.array(p[2])
            n = np.cross(b - a, c - a); k = int(np.argmax(np.abs(n)))
            ax = [i for i in range(3) if i != k]
            uv = [(q[ax[0]], q[ax[1]]) for q in p]
        else:
            uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        self.quads.setdefault(gruppo, []).append((p, uv))
        self.colori.setdefault(gruppo, colore)

    def pavimento(self, gruppo, x0, x1, z0, z1, y, colore=(0.75, 0.75, 0.74), su=True):
        if su: self.quad(gruppo, [(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], colore)
        else: self.quad(gruppo, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], colore)

    def parete(self, gruppo, ax, az, bx, bz, y0, y1, colore=(0.85, 0.85, 0.84)):
        """parete verticale da (ax,az) a (bx,bz); la faccia guarda a sinistra camminando da a verso b."""
        self.quad(gruppo, [(ax, y0, az), (bx, y0, bz), (bx, y1, bz), (ax, y1, az)], colore)

    def scatola(self, gruppo, x0, x1, y0, y1, z0, z1, colore=(0.8, 0.8, 0.8), facce='tutte'):
        P = lambda x, y, z: (x, y, z)
        F = {
            'su':  [P(x0, y1, z1), P(x1, y1, z1), P(x1, y1, z0), P(x0, y1, z0)],
            'giu': [P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)],
            '+x':  [P(x1, y0, z1), P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1)],
            '-x':  [P(x0, y0, z0), P(x0, y0, z1), P(x0, y1, z1), P(x0, y1, z0)],
            '+z':  [P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)],
            '-z':  [P(x1, y0, z0), P(x0, y0, z0), P(x0, y1, z0), P(x1, y1, z0)],
        }
        lista = F.keys() if facce == 'tutte' else facce
        for f in lista: self.quad(gruppo, F[f], colore)

    def cilindro(self, gruppo, cx, cz, r, y0, y1, n=40, colore=(0.8, 0.8, 0.8), tappo=True, fuori=True):
        for i in range(n):
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            p0 = (cx + r * math.cos(a0), cz + r * math.sin(a0)); p1 = (cx + r * math.cos(a1), cz + r * math.sin(a1))
            if fuori: self.quad(gruppo, [(p1[0], y0, p1[1]), (p0[0], y0, p0[1]), (p0[0], y1, p0[1]), (p1[0], y1, p1[1])], colore, uvm=False)
            else: self.quad(gruppo, [(p0[0], y0, p0[1]), (p1[0], y0, p1[1]), (p1[0], y1, p1[1]), (p0[0], y1, p0[1])], colore, uvm=False)
            if tappo:
                c = (cx, y1, cz)
                self.quad(gruppo, [c, (p1[0], y1, p1[1]), (p0[0], y1, p0[1]), c], colore, uvm=False)

    def luce(self, c, n, w, h, potenza, colore=(1.0, 0.97, 0.92)):
        self.luci.append((c, n, w, h, potenza, colore))

    def emette(self, p, forza, colore=(1, 0.98, 0.95)):
        self.emit.append((p, forza, colore))

    def solido(self, x0, x1, y0, y1, z0, z1, colore=(0.3, 0.3, 0.3)):
        self.solidi.append((x0, x1, y0, y1, z0, z1, colore))


# ---------------------------------------------------------------- scena Blender
def mesh_da_quads(nome, quads, colore, materiale=None):
    me = bpy.data.meshes.new(nome); bm = bmesh.new()
    uv0 = bm.loops.layers.uv.new('uv0')
    for p, uv in quads:
        vs = [bm.verts.new(T2B(*q)) for q in p]
        try: f = bm.faces.new(vs)
        except ValueError: continue
        for l, t in zip(f.loops, uv): l[uv0].uv = t
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(ob)
    if materiale is None:
        materiale = bpy.data.materials.new(nome + '_m'); materiale.use_nodes = True
        b = materiale.node_tree.nodes.get('Principled BSDF')
        b.inputs['Base Color'].default_value = (*colore, 1); b.inputs['Roughness'].default_value = 0.8
    me.materials.append(materiale)
    return ob

def materiale_emissivo(nome, forza, colore):
    m = bpy.data.materials.new(nome); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*colore, 1); e.inputs['Strength'].default_value = forza
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0])
    return m

def prepara_scena(campioni=64, cielo=(0.55, 0.65, 0.8), forza_cielo=1.0, sole=None):
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = campioni
    s.cycles.max_bounces = 6; s.cycles.diffuse_bounces = 4; s.cycles.glossy_bounces = 0; s.cycles.transmission_bounces = 2
    s.cycles.use_denoising = False
    w = bpy.data.worlds.new('mondo'); s.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (*cielo, 1); bg.inputs[1].default_value = forza_cielo
    if sole:
        d, forza, ang = sole   # d = direzione three verso il sole
        L = bpy.data.lights.new('sole', 'SUN'); L.energy = forza; L.angle = math.radians(ang); L.color = (1.0, 0.95, 0.88)
        o = bpy.data.objects.new('sole', L); s.collection.objects.link(o)
        db = np.array(T2B(*d)); db = db / np.linalg.norm(db)
        # la luce SUN guarda lungo -Z locale: ruotiamo -Z verso -db
        from mathutils import Vector
        o.rotation_euler = Vector(tuple(db)).to_track_quat('Z', 'Y').to_euler()

def aggiungi_luci(sala):
    from mathutils import Vector
    for i, (c, n, w, h, pot, col) in enumerate(sala.luci):
        L = bpy.data.lights.new('area%d' % i, 'AREA'); L.shape = 'RECTANGLE'; L.size = w; L.size_y = h; L.energy = pot; L.color = col
        o = bpy.data.objects.new('area%d' % i, L); bpy.context.scene.collection.objects.link(o)
        o.location = T2B(*c)
        nb = Vector(T2B(*n)).normalized()
        o.rotation_euler = (-nb).to_track_quat('Z', 'Y').to_euler()   # l'area emette lungo -Z locale
    for i, (p, forza, col) in enumerate(sala.emit):
        ob = mesh_da_quads('emit%d' % i, [(p, [(0, 0)] * 4)], (1, 1, 1), materiale_emissivo('emit%d_m' % i, forza, col))
    for i, (x0, x1, y0, y1, z0, z1, col) in enumerate(sala.solidi):
        t = Sala('t'); t.scatola('s', x0, x1, y0, y1, z0, z1, col)
        mesh_da_quads('solido%d' % i, t.quads['s'], col)


def uv_lightmap(ob, margine=0.004):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    ob.data.uv_layers.new(name='lm'); ob.data.uv_layers.active = ob.data.uv_layers['lm']
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=margine, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.pack_islands(rotate=True, margin=margine)
    bpy.ops.object.mode_set(mode='OBJECT')
    ob.select_set(False)


def cuoci(ob, W, H, file_exr):
    img = bpy.data.images.new(ob.name + '_lm', W, H, float_buffer=True)
    for m in ob.data.materials:
        nt = m.node_tree
        for n in nt.nodes: n.select = False
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; t.select = True; nt.nodes.active = t
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    t0 = time.time()
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=6, margin_type='EXTEND', uv_layer='lm', use_clear=True)
    print('  cotto', ob.name, W, H, '%.0f s' % (time.time() - t0), flush=True)
    px = np.array(img.pixels[:], dtype=np.float32).reshape(H, W, 4)[:, :, :3]
    np.save(file_exr, px)
    ob.select_set(False)
    # tolgo il nodo immagine (non deve finire nel glb)
    for m in ob.data.materials:
        for n in list(m.node_tree.nodes):
            if n.type == 'TEX_IMAGE': m.node_tree.nodes.remove(n)
    return px


def denoise(px):
    import oidn
    H, W, _ = px.shape
    d = oidn.NewDevice(); oidn.CommitDevice(d)
    out = np.zeros((H, W, 3), np.float32)
    f = oidn.NewFilter(d, 'RTLightmap')
    src = np.ascontiguousarray(px, dtype=np.float32)
    oidn.SetSharedFilterImage(f, 'color', src, oidn.FORMAT_FLOAT3, W, H)
    oidn.SetSharedFilterImage(f, 'output', out, oidn.FORMAT_FLOAT3, W, H)
    oidn.CommitFilter(f); oidn.ExecuteFilter(f)
    oidn.ReleaseFilter(f); oidn.ReleaseDevice(d)
    return out


def esporta_livello(oggetti, file_glb):
    bpy.ops.object.select_all(action='DESELECT')
    for o in oggetti: o.select_set(True)
    bpy.context.view_layer.objects.active = oggetti[0]
    bpy.ops.export_scene.gltf(filepath=file_glb, use_selection=True, export_format='GLB', export_texcoords=True, export_normals=True,
                              export_materials='NONE', export_apply=False, export_yup=True, export_attributes=False)


# ---------------------------------------------------------------- costruzione completa
def hexcol(c): return '%02x%02x%02x' % tuple(int(round(v * 255)) for v in c)

def costruisci_e_cuoci(sala, out, dims, campioni=64, cielo=(0.55, 0.65, 0.8), forza_cielo=1.0, sole=None, solo=None, arredo=None, dim_arredo=None):
    """gruppi: 'L<n>/<base>' (cotti: pavimento, pareti, soffitto, pedane) oppure 'L<n>/<base>' non cotti (luci, led, vetro...).
    dims: {base: (W, H)} dimensione dell'atlante per base (uguale per ogni livello, salvo dims['L1/pareti'])."""
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    prepara_scena(campioni, cielo, forza_cielo, sole)
    COTTI = ('pavimento', 'pareti', 'soffitto', 'pedane')
    per_ob = {}
    for g, qs in sala.quads.items():
        L, base = g.split('/')[:2]
        per_ob.setdefault((L, base), []).append((g, qs, sala.colori[g]))
    oggetti = {}
    for (L, base), parti in per_ob.items():
        me = bpy.data.meshes.new(base + '_' + L); bm = bmesh.new(); uv0 = bm.loops.layers.uv.new('uv0')
        mats = []
        for g, qs, col in parti:
            nome_m = base + '_' + L + ('__' + hexcol(col) if base in ('pareti', 'colonne') and col != parti[0][2] else '')
            m = bpy.data.materials.get(nome_m)
            if m is None:
                m = bpy.data.materials.new(nome_m); m.use_nodes = True
                b = m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = 0.85
            if m.name not in [x.name for x in mats]: mats.append(m)
            mi = [x.name for x in mats].index(m.name)
            for p, uv in qs:
                vs = [bm.verts.new(T2B(*q)) for q in p]
                try: f = bm.faces.new(vs)
                except ValueError: continue
                f.material_index = mi
                for l, t in zip(f.loops, uv): l[uv0].uv = t
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0003)
        bm.to_mesh(me); bm.free()
        for m in mats: me.materials.append(m)
        ob = bpy.data.objects.new(base + '_' + L, me); bpy.context.scene.collection.objects.link(ob)
        oggetti[(L, base)] = ob
    aggiungi_luci(sala)
    ARR = arredo() if arredo else {}          # {L: [oggetti bpy]} (v2: arredo cotto con la luce della sala)
    grezzi = {}
    for (L, base), ob in sorted(oggetti.items()):
        if base not in COTTI: continue
        W, H = dims.get(L + '/' + base, dims[base])
        fuv = os.path.join(out, 'uv_%s_%s.npy' % (L, base))
        if os.path.exists(fuv):   # stesse UV della prima volta (si può riprendere una cottura interrotta)
            ob.data.uv_layers.new(name='lm'); uvs = np.load(fuv)
            if len(uvs) == len(ob.data.loops): ob.data.uv_layers['lm'].data.foreach_set('uv', uvs.ravel())
            else: print('UV diverse, rifaccio', L, base); ob.data.uv_layers.remove(ob.data.uv_layers['lm']); uv_lightmap(ob, margine=3.0 / max(W, H))
        else:
            uv_lightmap(ob, margine=3.0 / max(W, H))
            uvs = np.zeros(len(ob.data.loops) * 2, np.float32); ob.data.uv_layers['lm'].data.foreach_get('uv', uvs); np.save(fuv, uvs)
        if solo and L not in solo: continue
        f = os.path.join(out, 'grezzo_%s_%s.npy' % (L, base))
        if os.path.exists(f.replace('grezzo_', 'pulito_')): print('già cotto', L, base, flush=True); continue
        px = cuoci(ob, W, H, f)
        grezzi[(L, base)] = denoise(px)
        np.save(f.replace('grezzo_', 'pulito_'), grezzi[(L, base)])
    for L, obs in sorted(ARR.items()):
        cuoci_arredo(L, obs, out, (dim_arredo or {}).get(L, (2048, 2048)), solo)
    # separo le pareti colorate (un materiale = un pezzo, stesso atlante) ed esporto un glb per livello
    livelli = sorted(set(L for L, _ in oggetti))
    for L in livelli:
        obs = []
        for (LL, base), ob in oggetti.items():
            if LL != L: continue
            if len(ob.data.materials) > 1:
                bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
                bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='MATERIAL'); bpy.ops.object.mode_set(mode='OBJECT')
                for o in bpy.context.selected_objects:
                    o.name = o.data.materials[0].name; o.data.name = o.name; obs.append(o)
            else: obs.append(ob)
        esporta_livello(obs, os.path.join(out, 'sala_%s.glb' % L))
    return grezzi


def salva_mappe(out, scala, gamma=2.2):
    """legge i pulito_*.npy, applica la scala comune e salva webp sRGB (come la McLaren: la trama è sRGB)."""
    from PIL import Image
    for f in sorted(os.listdir(out)):
        if not f.startswith('pulito_'): continue
        px = np.load(os.path.join(out, f)) * scala
        px = np.clip(px, 0, 1)
        srgb = np.where(px <= 0.0031308, px * 12.92, 1.055 * np.power(px, 1 / 2.4) - 0.055)
        im = Image.fromarray((srgb * 255 + 0.5).astype(np.uint8)[::-1])   # Blender: riga 0 in basso
        nome = f.replace('pulito_', 'lm_').replace('.npy', '.webp')
        im.save(os.path.join(out, nome), quality=88, method=6)
        print(nome, im.size)


# ---------------------------------------------------------------- v2: arredo cotto (A_ e T_ si cuociono; L_ libero, V_ vetro, S_ schermo restano dal vivo)
def _cotto(o):
    return any(sl.material and sl.material.name.startswith(('A_', 'T_')) for sl in o.material_slots)

def cuoci_arredo(L, obs, out, dim, solo=None):
    W, H = dim
    cotti = [o for o in obs if o.type == 'MESH' and _cotto(o)]
    for o in obs:
        me = o.data
        if not o.get('uv_fatte') and 'UVMap' not in me.uv_layers:
            uv0 = me.uv_layers.new(name='UVMap')
            for poly in me.polygons:
                n = poly.normal; ax = max(range(3), key=lambda i: abs(n[i]))
                for li in poly.loop_indices:
                    v = me.vertices[me.loops[li].vertex_index].co
                    uv0.data[li].uv = (v.x, v.y) if ax == 2 else ((v.y, v.z) if ax == 0 else (v.x, v.z))
        if 'lm' not in me.uv_layers: me.uv_layers.new(name='lm')
    fuv = os.path.join(out, 'uv_%s_arredo.npy' % L)
    if os.path.exists(fuv) and sum(len(o.data.loops) for o in cotti) * 2 == len(np.load(fuv)):
        uvs = np.load(fuv); i = 0
        for o in cotti:
            n = len(o.data.loops) * 2; o.data.uv_layers['lm'].data.foreach_set('uv', uvs[i:i + n]); i += n
    else:
        bpy.ops.object.select_all(action='DESELECT')
        for o in cotti: o.select_set(True); o.data.uv_layers.active = o.data.uv_layers['lm']
        bpy.context.view_layer.objects.active = cotti[0]
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.006, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
        bpy.ops.uv.pack_islands(margin=0.004, rotate=True)
        bpy.ops.object.mode_set(mode='OBJECT')
        parti = []
        for o in cotti:
            u = np.zeros(len(o.data.loops) * 2, np.float32); o.data.uv_layers['lm'].data.foreach_get('uv', u); parti.append(u)
        np.save(fuv, np.concatenate(parti))
    f = os.path.join(out, 'grezzo_%s_arredo.npy' % L)
    if (solo and L not in solo) or os.path.exists(f.replace('grezzo_', 'pulito_')):
        print('arredo già cotto o saltato', L, flush=True)
    else:
        img = bpy.data.images.new('lm_arredo_' + L, W, H, float_buffer=True, alpha=False)
        for o in cotti:
            for sl in o.material_slots:
                orig = sl.material.name; m = sl.material.copy(); sl.material = m; m['originale'] = orig
                n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = img
                uvn = m.node_tree.nodes.new('ShaderNodeUVMap'); uvn.uv_map = 'lm'; m.node_tree.links.new(uvn.outputs['UV'], n.inputs['Vector'])
                m.node_tree.nodes.active = n
            o.data.uv_layers.active = o.data.uv_layers['lm']
        bpy.ops.object.select_all(action='DESELECT')
        for o in cotti: o.select_set(True)
        bpy.context.view_layer.objects.active = cotti[0]
        t0 = time.time()
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=6, margin_type='EXTEND', use_clear=True)
        print('  cotto arredo', L, W, H, '%.0f s' % (time.time() - t0), flush=True)
        a = np.array(img.pixels[:], dtype=np.float32).reshape(H, W, 4)[:, :, :3]
        np.save(f, a); np.save(f.replace('grezzo_', 'pulito_'), denoise(a))
        for o in cotti:
            for sl in o.material_slots:
                m = sl.material
                if m.get('originale'):
                    base = bpy.data.materials.get(m['originale'])
                    if base: sl.material = base
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.select_set(True); me = o.data
        me.uv_layers.active = me.uv_layers['UVMap'] if 'UVMap' in me.uv_layers else me.uv_layers[0]
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'arredo_%s.glb' % L), export_format='GLB', use_selection=True, export_materials='EXPORT',
                              export_texcoords=True, export_normals=True, export_yup=True, export_apply=True, export_image_format='WEBP')
    print('ESPORTATO ARREDO', L, flush=True)
