# Panorami a 360° (equirettangolari) della scena esportata dal sito, con luce vera (Cycles) e pulizia OpenImageDenoise.
# Versione per il motore a piani (Renault, Vincitrici, ...): le luci sono quelle della cottura della sala (modulo del museo).
# Uso: python3 panorama_piani.py -- scena.glb museo cartella_uscita larghezza campioni id:x:y:z [id:x:y:z ...]
import bpy, json, math, os, sys, struct
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
GLB, PIANTA, OUT, W, SPP = argv[0], argv[1], argv[2], int(argv[3]), int(argv[4])
PUNTI = [(a.split(':')[0], *map(float, a.split(':')[1:])) for a in argv[5:]]
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, '/home/claude/lavoro/v2/blender')
import importlib; MOD = importlib.import_module(PIANTA)
CIELO = {'renault': ((0.62, 0.72, 0.86), 1.6, ((-0.35, 0.62, 0.70), 3.5, 1.5)), 'vincitrici': ((0.62, 0.72, 0.86), 1.6, ((0.45, 0.75, 0.48), 3.0, 1.5))}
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
    if tipo == 'diffuso' and ogg == 'esterno':
        tipo = 'luce'      # fuori (boulevard, parco): come nel sito, colori pieni senza ombre
    if tipo == 'luce':
        em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(mul.outputs['Result'], em.inputs['Color'])
        em.inputs['Strength'].default_value = 1.0 if 'schermo' in ogg.lower() else (0.85 / float(os.environ.get('ESP', '0.55')) if ogg == 'esterno' else 3.0)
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

# ------------------------------------------------------------------ luci come nella cottura della sala (le stesse aree luminose, il sole e il cielo)
import numpy as np
for k, (c, n, w_, h_, pot, col) in enumerate(MOD.s.luci):
    L = bpy.data.lights.new('area%d' % k, 'AREA'); L.shape = 'RECTANGLE'; L.size = w_; L.size_y = h_; L.energy = pot; L.color = col
    o = bpy.data.objects.new('area%d' % k, L); sc.collection.objects.link(o)
    o.location = B(*c); nb = B(*n).normalized(); o.rotation_euler = (-nb).to_track_quat('Z', 'Y').to_euler()
cielo, forza, sole = CIELO[PIANTA]
w = bpy.data.worlds.new('cielo'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes.get('Background'); bg.inputs['Color'].default_value = (*cielo, 1); bg.inputs['Strength'].default_value = forza
if sole:
    d, f, ang = sole
    S = bpy.data.lights.new('sole', 'SUN'); S.energy = f; S.angle = math.radians(ang); S.color = (1.0, 0.95, 0.88)
    o = bpy.data.objects.new('sole', S); sc.collection.objects.link(o)
    o.rotation_euler = B(*d).normalized().to_track_quat('Z', 'Y').to_euler()

# ------------------------------------------------------------------ resa
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SPP; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
try: sc.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
except Exception: pass
sc.cycles.max_bounces = 5; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 4; sc.cycles.transparent_max_bounces = 8
sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.sample_clamp_indirect = 4.0
sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
sc.render.use_simplify = True; sc.cycles.texture_limit_render = os.environ.get('TEXLIM', '1024')   # meno memoria (8 GB in tutto)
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
