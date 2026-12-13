# (copia adattata ai musei a sale da officina/script/panorama.py: le luci sono quelle della cottura della sala)
# Panorami a 360° (equirettangolari) della scena esportata dal sito, con luce vera (Cycles) e pulizia OpenImageDenoise.
# Uso: python3 panorama_sale.py -- scena.glb modulo(lotus|pionieri) cartella_uscita larghezza campioni id:x:y:z [id:x:y:z ...]
import bpy, json, math, os, sys, struct
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
GLB, PIANTA, OUT, W, SPP = argv[0], argv[1], argv[2], int(argv[3]), int(argv[4])
PUNTI = [(a.split(':')[0], *map(float, a.split(':')[1:])) for a in argv[5:]]
os.makedirs(OUT, exist_ok=True)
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
        if b and 'pavimento' in ogg:
            # pavimento: riflessi più morbidi (nel sito il riflesso è sfocato in base alla ruvidità)
            nt = m.node_tree; inp = b.inputs['Roughness']
            mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; mx.inputs[1].default_value = 0.38
            if inp.is_linked:
                src = inp.links[0].from_socket; nt.links.remove(inp.links[0]); nt.links.new(src, mx.inputs[0])
            else: mx.inputs[0].default_value = inp.default_value
            nt.links.new(mx.outputs[0], inp)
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

# ------------------------------------------------------------------ luci: le stesse della cottura della sala (aree, emissivi, sole e cielo)
sys.path.insert(0, '/home/claude/lavoro/blender')
_a = sys.argv; sys.argv = ['x']
import importlib; MOD = importlib.import_module(PIANTA); sys.argv = _a
from lib import aggiungi_luci, T2B
aggiungi_luci(MOD.s)
CIELO = {'lotus': ((0.62, 0.70, 0.82), 1.2, ((0.55, 0.42, 0.3), 3.0, 1.5)), 'pionieri': ((0.62, 0.72, 0.86), 1.4, ((0.5, 0.55, 0.4), 2.5, 1.5))}[PIANTA]
w = bpy.data.worlds.new('cielo'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes.get('Background'); bg.inputs['Color'].default_value = (*CIELO[0], 1); bg.inputs['Strength'].default_value = CIELO[1]
d_, forza, ang = CIELO[2]
sole = bpy.data.lights.new('sole', 'SUN'); sole.energy = forza; sole.angle = math.radians(ang); sole.color = (1.0, 0.95, 0.88)
o = bpy.data.objects.new('sole', sole); sc.collection.objects.link(o)
db = Vector(T2B(*d_)).normalized(); o.rotation_euler = db.to_track_quat('Z', 'Y').to_euler()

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
    from PIL import Image
    Image.open(os.path.join(OUT, nome + '.png')).convert('RGB').save(os.path.join(OUT, 'pano_' + nome + '.webp'), quality=84, method=6)
