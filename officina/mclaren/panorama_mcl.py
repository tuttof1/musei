# Panorami a 360° (equirettangolari) della scena esportata dal sito, con luce vera (Cycles) e pulizia OpenImageDenoise.
# Copia di officina/script/panorama.py con le luci dei musei McLaren e Mercedes (MUSEO=mclaren|mercedes).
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

# ------------------------------------------------------------------ McLaren: fuori dalla vetrata il sito usa materiali speciali (lago, cielo) che non arrivano
# in Blender: si tolgono e al loro posto si mettono un cielo vero (mondo) e uno specchio d'acqua che lo riflette
if os.environ.get('MUSEO', 'mclaren') == 'mclaren':
    A_ = P['arco']; OX_, OZ_, RO_ = A_['OX'], A_['OZ'], A_['RO']
    via = []
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
        cx = sum(c.x for c in cs) / 8; cz = -sum(c.y for c in cs) / 8
        dim = max(o.dimensions)
        if math.hypot(cx - OX_, cz - OZ_) > RO_ + 0.6 or dim > 400: via.append(o)
    for o in via: bpy.data.objects.remove(o, do_unlink=True)
    print('TOLTI FUORI', len(via), flush=True)
    bpy.ops.mesh.primitive_plane_add(size=1600, location=(OX_, -OZ_, -0.25))
    acqua = bpy.context.active_object; ma = bpy.data.materials.new('acqua'); ma.use_nodes = True
    bb = ma.node_tree.nodes.get('Principled BSDF'); bb.inputs['Base Color'].default_value = (0.03, 0.07, 0.08, 1); bb.inputs['Roughness'].default_value = 0.06
    acqua.data.materials.append(ma)

# ------------------------------------------------------------------ luci come nella cottura (McLaren: lampade a soffitto, cielo e sole dal lago; Mercedes: faretti sulle pedane)
MUSEO = os.environ.get('MUSEO', 'mclaren')
w = bpy.data.worlds.new('cielo'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes.get('Background')
if MUSEO == 'mclaren':
    sky = w.node_tree.nodes.new('ShaderNodeTexSky')
    try: sky.sky_type = 'NISHITA'; sky.sun_elevation = math.radians(38); sky.sun_rotation = math.radians(200); sky.sun_disc = False
    except Exception: pass
    w.node_tree.links.new(sky.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = float(os.environ.get('CIELO', '0.35'))
    sole = bpy.data.lights.new('sole', 'SUN'); sole.energy = float(os.environ.get('SOLE', '2.6')); sole.angle = math.radians(5); sole.color = (1.0, 0.95, 0.88)
    o = bpy.data.objects.new('sole', sole); o.rotation_euler = (math.radians(50), math.radians(-28), math.radians(-60)); sc.collection.objects.link(o)
    A = P['arco']; OX, OZ = A['OX'], A['OZ']
    for k, s_ in P['saloni'].items():
        for r in (95.0, 103.0, 111.0, 117.0):
            n = max(2, int((s_['t1'] - s_['t0']) * r / 7.5))
            for j_ in range(n):
                t = s_['t0'] + (s_['t1'] - s_['t0']) * (j_ + 0.5) / n
                d = bpy.data.lights.new('a', 'AREA'); d.energy = float(os.environ.get('AREA', '380')); d.size = 2.2; d.color = (1.0, 0.97, 0.92)
                ob = bpy.data.objects.new('a', d); ob.location = B(OX + r * math.cos(t), 7.75, OZ - r * math.sin(t)); ob.rotation_euler = (0, 0, 0); ob.visible_glossy = False; ob.visible_camera = False; sc.collection.objects.link(ob)
else:
    bg.inputs['Color'].default_value = (0.75, 0.82, 0.9, 1); bg.inputs['Strength'].default_value = float(os.environ.get('CIELO', '1.0'))
    for nome, (x, z, r, h) in P['pedane'].items():
        d = bpy.data.lights.new('f', 'SPOT'); d.energy = float(os.environ.get('FARETTI', '2600')) * (1.7 if nome == 'C1' else 1.0); d.spot_size = 2 * math.atan((r + 0.8) / (7.2 - h)); d.spot_blend = 0.55
        d.shadow_soft_size = 0.35; d.color = (1.0, 0.97, 0.93)
        ob = bpy.data.objects.new('f', d); ob.location = B(x, 7.3, z); sc.collection.objects.link(ob)
    EA, EC, EZC, EZMAX = P['ellisse']
    for f in (0.35, 0.68):
        for i_ in range(14):
            a = 2 * math.pi * i_ / 14; x, z = EA * f * math.cos(a), EZC + EC * f * math.sin(a)
            if z > EZMAX - 2: continue
            d = bpy.data.lights.new('a', 'AREA'); d.energy = float(os.environ.get('AREA', '260')); d.size = 1.6; d.color = (1.0, 0.97, 0.92)
            ob = bpy.data.objects.new('a', d); ob.location = B(x, 7.7, z); ob.visible_glossy = False; ob.visible_camera = False; sc.collection.objects.link(ob)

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
cam = bpy.data.cameras.new('cam'); cam.type = 'PANO'; cam.clip_start = 0.05; cam.clip_end = 3000
try: cam.panorama_type = 'EQUIRECTANGULAR'
except Exception: cam.cycles.panorama_type = 'EQUIRECTANGULAR'
co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
for (nome, x, y, z) in PUNTI:
    co.location = B(x, y, z); co.rotation_euler = (math.pi / 2, 0, 0)    # centro dell'immagine verso -z del sito
    sc.render.filepath = os.path.join(OUT, nome + '.png')
    print('RENDO', nome, flush=True)
    bpy.ops.render.render(write_still=True)
    print('FATTO', nome, flush=True)
