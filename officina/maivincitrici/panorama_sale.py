# Panorami a 360° (equirettangolari) di una sala dei musei «a sale e piani» (Brawn GP, Mai vincitrici): copia adattata di
# officina/script/panorama.py con le luci della cottura (cuoci.py). Scena esportata dal sito, luce vera (Cycles), pulizia OpenImageDenoise.
# Uso: MUSEO=brawn|mv SALA=k python3 panorama_sale.py -- scena.glb dati.json cartella_uscita larghezza campioni id:x:y:z [...]
import bpy, json, math, os, sys, struct
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
GLB, PIANTA, OUT, W, SPP = argv[0], argv[1], argv[2], int(argv[3]), int(argv[4])
PUNTI = [(a.split(':')[0], *map(float, a.split(':')[1:])) for a in argv[5:]]
P = json.load(open(PIANTA)); os.makedirs(OUT, exist_ok=True)
LUCE = float(os.environ.get('LUCE', '4.0183'))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
def B(x, y, z): return Vector((x, -z, y))

# json del glb (per i colori dei materiali "diffusi", che nel sito erano MeshBasic)
MJ = {}
for _g in GLB.split('+'):
    with open(_g, 'rb') as f:
        f.read(12); ln, _ = struct.unpack('<II', f.read(8)); J = json.loads(f.read(ln))
    MJ.update({m.get('name', ''): m for m in J.get('materials', [])})
for _g in GLB.split('+'): bpy.ops.import_scene.gltf(filepath=_g)

def nodo_immagine(nt):
    for n in nt.nodes:
        if n.type == 'TEX_IMAGE': return n
    return None
for m in list(bpy.data.materials):
    nome = m.name.split('.')[0] if m.name not in MJ else m.name
    parti = m.name.split('|')
    if len(parti) < 3 or not m.use_nodes: continue
    tipo = parti[1]; ogg = parti[2]; g = float(parti[3]) if len(parti) > 3 and parti[3] else LUCE
    if tipo == 'pbr':
        b = m.node_tree.nodes.get('Principled BSDF')
        if b: b.inputs['Metallic'].default_value = min(0.5, b.inputs['Metallic'].default_value)
        continue
    mj = MJ.get(m.name) or MJ.get(m.name.rsplit('.', 1)[0]) or {}
    pbr = mj.get('pbrMetallicRoughness', {})
    col = pbr.get('baseColorFactor', [1, 1, 1, 1])
    nt = m.node_tree; img = nodo_immagine(nt)
    # catena UV -> Mapping -> immagine resta quella dell'importatore
    out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
    for n in [n for n in nt.nodes if n.type not in ('TEX_IMAGE', 'MAPPING', 'UVMAP', 'TEX_COORD', 'OUTPUT_MATERIAL')]: nt.nodes.remove(n)
    rgb = nt.nodes.new('ShaderNodeRGB'); rgb.outputs[0].default_value = (col[0], col[1], col[2], 1)
    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    nt.links.new(rgb.outputs[0], mul.inputs['A'])
    if img: nt.links.new(img.outputs['Color'], mul.inputs['B'])
    else: mul.inputs['B'].default_value = (1, 1, 1, 1)
    alpha = (img.outputs['Alpha'] if img else None)
    if tipo == 'luce':
        em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(mul.outputs['Result'], em.inputs['Color'])
        em.inputs['Strength'].default_value = 1.0 if 'schermo' in ogg.lower() else 3.0
        sh = em
    else:
        # nel sito la luce cotta è moltiplicata per un guadagno (pareti più chiare): qui lo stesso guadagno sul colore
        gain = max(0.6, min(2.2, g / LUCE))
        mg = nt.nodes.new('ShaderNodeMath'); mg.operation = 'MULTIPLY'
        sc_ = nt.nodes.new('ShaderNodeMix'); sc_.data_type = 'RGBA'; sc_.blend_type = 'MULTIPLY'; sc_.inputs['Factor'].default_value = 1.0
        nt.links.new(mul.outputs['Result'], sc_.inputs['A']); sc_.inputs['B'].default_value = (gain, gain, gain, 1)
        b = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(sc_.outputs['Result'], b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = 0.75
        sh = b
    if mj.get('alphaMode') in ('BLEND', 'MASK') and alpha is not None:
        tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(alpha, mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(sh.outputs[0], mx.inputs[2]); sh = mx
    nt.links.new(sh.outputs[0], out.inputs['Surface'])

# vetture che il sito non riesce a esportare: si caricano da sole (glb decompresso) con la loro posizione nel sito (file <scena>.auto.json)
from mathutils import Matrix
for _g in GLB.split('+'):
    if not os.path.exists(_g + '.auto.json'): continue
    C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    for a in json.load(open(_g + '.auto.json')):
        prima = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(os.environ['AUTO_DIR'], os.path.basename(a['file'])))
        e = a['m']; M3 = Matrix([[e[0], e[4], e[8], e[12]], [e[1], e[5], e[9], e[13]], [e[2], e[6], e[10], e[14]], [0, 0, 0, 1]])
        T = C @ M3 @ C.inverted()
        for o in set(bpy.data.objects) - prima:
            if o.parent is None: o.matrix_world = T @ o.matrix_world
        print('VETTURA AGGIUNTA', a['ped'], flush=True)

# il «cielo» disegnato dal sito sopra i lucernari non serve: in Blender c'è il cielo vero
for o in list(bpy.data.objects):
    if o.type == 'MESH' and (o.matrix_world @ o.data.vertices[0].co).z > 15 and any(s.material and '|luce|' in s.material.name for s in o.material_slots): bpy.data.objects.remove(o)

# ------------------------------------------------------------------ luci come nella cottura della sala (cuoci.py)
MUSEO = os.environ.get('MUSEO', 'mv'); K = int(os.environ.get('SALA', '0'))
def scatola_luce(nome, cx, cy, cz, w, h, d, forza):
    import bmesh
    m = bpy.data.materials.new(nome); m.use_nodes = True; b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (0.8, 0.8, 0.8, 1); b.inputs['Emission Color'].default_value = (1.0, 0.97, 0.9, 1); b.inputs['Emission Strength'].default_value = forza
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * w, v.co.y * d, v.co.z * h)) + B(cx, cy, cz)
    me = bpy.data.meshes.new(nome); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(nome, me); sc.collection.objects.link(o); me.materials.append(m)
if MUSEO == 'brawn':
    w = bpy.data.worlds.new('cielo'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes.get('Background'); bg.inputs['Color'].default_value = (0.9, 0.9, 0.9, 1); bg.inputs['Strength'].default_value = 0.3
    WW, DD = P['dim']; H = P['hp']
    em = bpy.data.materials.new('cielo_sala'); em.use_nodes = True; b = em.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Emission Color'].default_value = (1.0, 0.98, 0.95, 1); b.inputs['Emission Strength'].default_value = 7.0
    import bmesh
    bm = bmesh.new()
    for v in [(1.2, 1.2), (WW - 1.2, 1.2), (WW - 1.2, DD - 1.2), (1.2, DD - 1.2)]: bm.verts.new(B(v[0], H - 0.06, v[1]))
    f = bm.faces.new(bm.verts); f.normal_update()
    if f.normal.z > 0: f.normal_flip()
    me = bpy.data.meshes.new('pannello_luce'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('pannello_luce', me); sc.collection.objects.link(o); me.materials.append(em)
else:
    WW, DD = P['dim']; H = P['hp']; x0 = P['sale'][K][0]; x1 = x0 + WW; V = P['varco']; T = P['spessore']
    if K > 0: scatola_luce('vicina_o', x0 - T - 4.0, 3.75, (V['z0'] + V['z1']) / 2, 0.3, 7.5, 12.0, 0.9)
    if K < 5: scatola_luce('vicina_e', x1 + T + 4.0, 3.75, (V['z0'] + V['z1']) / 2, 0.3, 7.5, 12.0, 0.9)
    for z in (4.0, 10.0, 24.0, 30.0):
        tilt = {4.0: -28, 10.0: -8, 24.0: 8, 30.0: 28}[z]; x = 4.0
        while x < WW - 3:
            d = bpy.data.lights.new('f', 'SPOT'); d.energy = 950; d.spot_size = math.radians(62); d.spot_blend = 0.55; d.shadow_soft_size = 0.12; d.color = (1.0, 0.93, 0.84)
            o = bpy.data.objects.new('f', d); o.location = B(x0 + x, H - 0.25, z); o.rotation_euler = (math.radians(-tilt), 0, 0); sc.collection.objects.link(o)
            x += 6.3
    sole = bpy.data.lights.new('sole', 'SUN'); sole.energy = 3.0; sole.angle = math.radians(5); sole.color = (1.0, 0.95, 0.88)
    o = bpy.data.objects.new('sole', sole); o.rotation_euler = (math.radians(24), math.radians(12), math.radians(30)); sc.collection.objects.link(o)
    w = bpy.data.worlds.new('cielo'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes.get('Background'); bg.inputs['Color'].default_value = (0.55, 0.70, 0.95, 1); bg.inputs['Strength'].default_value = 1.2
    for (xx, zz, ry) in [(x0 + 2.5, 6.5, 90), (x0 + 2.5, 27.5, 90), (x1 - 2.5, 6.5, -90), (x1 - 2.5, 27.5, -90)]:
        d = bpy.data.lights.new('a', 'AREA'); d.energy = 700; d.size = 3.0; d.color = (1.0, 0.95, 0.88)
        o = bpy.data.objects.new('a', d); o.location = B(xx, H - 0.6, zz); o.rotation_euler = (math.radians(45), 0, math.radians(ry)); sc.collection.objects.link(o)

# ------------------------------------------------------------------ resa
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SPP; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
try: sc.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
except Exception: pass
sc.cycles.max_bounces = 5; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 4; sc.cycles.transparent_max_bounces = 8
sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.sample_clamp_indirect = 4.0
sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
sc.render.resolution_x, sc.render.resolution_y = W, W // 2; sc.render.resolution_percentage = 100
try: sc.view_settings.view_transform = 'Khronos PBR Neutral'
except Exception: sc.view_settings.view_transform = 'Standard'
sc.view_settings.exposure = math.log2(float(os.environ.get('ESP', '0.55')))
sc.render.image_settings.file_format = 'PNG'
cam = bpy.data.cameras.new('cam'); cam.type = 'PANO'
try: cam.panorama_type = 'EQUIRECTANGULAR'
except Exception: cam.cycles.panorama_type = 'EQUIRECTANGULAR'
co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
for (nome, x, y, z) in PUNTI:
    co.location = B(x, y, z); co.rotation_euler = (math.pi / 2, 0, 0)    # centro dell'immagine verso -z del sito
    sc.render.filepath = os.path.join(OUT, nome + '.png')
    print('RENDO', nome, flush=True)
    bpy.ops.render.render(write_still=True)
    print('FATTO', nome, flush=True)
