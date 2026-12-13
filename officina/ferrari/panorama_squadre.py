# Copia per Ferrari v3 e Benetton v8 (luci della cottura nuova: pianta.json = conf_<museo>.json).
# Panorami a 360° (equirettangolari) della scena esportata dal sito, con luce vera (Cycles) e pulizia OpenImageDenoise.
# Uso: python3 panorama.py -- scena.glb pianta.json cartella_uscita larghezza campioni id:x:y:z [id:x:y:z ...]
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
with open(GLB, 'rb') as f:
    f.read(12); ln, _ = struct.unpack('<II', f.read(8)); J = json.loads(f.read(ln))
MJ = {m.get('name', ''): m for m in J.get('materials', [])}
bpy.ops.import_scene.gltf(filepath=GLB)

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

# ------------------------------------------------------------------ luci come nella cottura della sala (Ferrari/Benetton: luci ad area sulle piastre del soffitto + faretti)
CONF = P; SALA_K = os.environ.get('SALA', 's1')
import bmesh
def isole(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bm.faces.ensure_lookup_table()
    fatte, out = set(), []
    for f in bm.faces:
        if f.index in fatte: continue
        pila, isola = [f], []
        while pila:
            g = pila.pop()
            if g.index in fatte: continue
            fatte.add(g.index); isola.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in fatte: pila.append(h)
        vs = [v.co for g in isola for v in g.verts]
        out.append(((min(v.x for v in vs) + max(v.x for v in vs)) / 2, (min(v.y for v in vs) + max(v.y for v in vs)) / 2, sum(v.z for v in vs) / len(vs),
                    max(v.x for v in vs) - min(v.x for v in vs), max(v.y for v in vs) - min(v.y for v in vs)))
    bm.free(); return out
L = CONF['luci']
for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('luci')]:
    for (cx, cy, cz, w_, h_) in isole(o):
        d = bpy.data.lights.new('a', 'AREA'); d.shape = 'RECTANGLE'; d.size = max(0.2, w_); d.size_y = max(0.2, h_)
        d.energy = L['area_w_m2'] * max(0.04, w_ * h_); d.color = tuple(L.get('colore', (1.0, 0.96, 0.9)))
        oo = bpy.data.objects.new('a', d); oo.location = (cx, cy, cz - 0.03); sc.collection.objects.link(oo)
    # la piastra resta visibile (luminosa) ma non illumina: la luce la danno le luci ad area, come nella cottura
    o.visible_diffuse = False; o.visible_glossy = False; o.visible_shadow = False; o.visible_transmission = False
    for sl in o.material_slots:
        for n in sl.material.node_tree.nodes:
            if n.type == 'EMISSION': n.inputs['Strength'].default_value = float(os.environ.get('LUCI', '22'))
for kk, lista in CONF.get('faretti', {}).items():
    for (x, y, z, tx, ty, tz, e, ang) in lista:
        d = bpy.data.lights.new('f', 'SPOT'); d.energy = e; d.spot_size = math.radians(ang); d.spot_blend = 0.6; d.shadow_soft_size = 0.15; d.color = (1.0, 0.94, 0.85)
        oo = bpy.data.objects.new('f', d); oo.location = B(x, y, z); sc.collection.objects.link(oo)
        oo.rotation_euler = (B(tx, ty, tz) - B(x, y, z)).to_track_quat('-Z', 'Y').to_euler()
w = bpy.data.worlds.new('mondo'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes.get('Background'); bg.inputs['Color'].default_value = (1, 1, 1, 1); bg.inputs['Strength'].default_value = L.get('ambiente', 0.0)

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
