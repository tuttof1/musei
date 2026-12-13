# Panorama a 360° della sala dei caschi: la luce cotta del sito diventa emissione (colore × mappa di luce), Cycles aggiunge
# riflessi veri e bordi puliti (OpenImageDenoise). Uso: python3 panorama_caschi.py -- scena.glb uscita.png larghezza campioni x y z
import bpy, sys, math, os
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
GLB, OUT, W, SPP = a[0], a[1], int(a[2]), int(a[3]); X, Y, Z = map(float, a[4:7])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=GLB)

def destinazioni(nt, nodo):
    """nomi degli ingressi del Principled raggiunti (anche passando da altri nodi) dall'uscita di un nodo"""
    vis, coda, ris = set(), [nodo], set()
    while coda:
        n = coda.pop()
        for out in n.outputs:
            for l in out.links:
                t = l.to_node
                if t.type == 'BSDF_PRINCIPLED': ris.add(l.to_socket.name)
                elif t.name not in vis: vis.add(t.name); coda.append(t)
    return ris

for m in list(bpy.data.materials):
    parti = m.name.split('|')
    if len(parti) < 3 or not m.use_nodes: continue
    tipo, val = parti[1], parti[2]
    nt = m.node_tree; b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if b is None: continue
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    albedo = emis = alpha = None
    for n in nt.nodes:
        if n.type != 'TEX_IMAGE': continue
        d = destinazioni(nt, n)
        if 'Base Color' in d: albedo = n
        if 'Emission Color' in d: emis = n
        if 'Alpha' in d: alpha = n
    col = tuple(b.inputs['Base Color'].default_value)
    def colore():
        rgb = nt.nodes.new('ShaderNodeRGB'); rgb.outputs[0].default_value = col
        if albedo is None: return rgb.outputs[0]
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
        nt.links.new(rgb.outputs[0], mx.inputs['A']); nt.links.new(albedo.outputs['Color'], mx.inputs['B']); return mx.outputs['Result']
    if tipo == 'lm':
        c = colore()
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
        nt.links.new(c, mx.inputs['A'])
        if emis: nt.links.new(emis.outputs['Color'], mx.inputs['B'])
        em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = float(val); nt.links.new(mx.outputs['Result'], em.inputs['Color'])
        # un velo di riflesso vero (pavimento lucido): Principled nero con la sua ruvidità, sommato all'emissione
        for k in ('Base Color',):
            for l in list(b.inputs[k].links): nt.links.remove(l)
        b.inputs['Base Color'].default_value = (0, 0, 0, 1)
        for l in list(b.inputs['Emission Color'].links): nt.links.remove(l)
        b.inputs['Emission Strength'].default_value = 0.0
        add = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(em.outputs[0], add.inputs[0]); nt.links.new(b.outputs[0], add.inputs[1])
        nt.links.new(add.outputs[0], out.inputs['Surface'])
    elif tipo == 'luce':
        c = colore()
        em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.0; nt.links.new(c, em.inputs['Color'])
        sh = em
        if alpha is not None or m.blend_method != 'OPAQUE':
            tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mix = nt.nodes.new('ShaderNodeMixShader')
            if alpha is not None: nt.links.new(alpha.outputs['Alpha'], mix.inputs[0])
            else: mix.inputs[0].default_value = b.inputs['Alpha'].default_value
            nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2]); sh = mix
        nt.links.new(sh.outputs[0], out.inputs['Surface'])

w = bpy.data.worlds.new('buio'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.5, 0.55, 0.6, 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.3
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SPP; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 1; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 12
sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
sc.render.resolution_x, sc.render.resolution_y = W, W // 2
try: sc.view_settings.view_transform = 'Khronos PBR Neutral'
except Exception: sc.view_settings.view_transform = 'Standard'
sc.view_settings.exposure = math.log2(float(os.environ.get('ESP', '1.0')))
cam = bpy.data.cameras.new('cam'); cam.type = 'PANO'
try: cam.panorama_type = 'EQUIRECTANGULAR'
except Exception: cam.cycles.panorama_type = 'EQUIRECTANGULAR'
co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
co.location = Vector((X, -Z, Y)); co.rotation_euler = (math.pi / 2, 0, 0)
sc.render.filepath = OUT; sc.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(write_still=True)
print('FATTO', OUT, flush=True)
