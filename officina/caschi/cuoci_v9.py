import bpy, os, sys, math, time, numpy as np
from mathutils import Euler
MOM = os.environ.get('MOM', 'sera'); SAMP = int(os.environ.get('SAMP', '64')); SOLO = os.environ.get('SOLO', '')
RIS = {'pavimento': 2048, 'pareti': 2048, 'soffitto': 1024, 'basi': 512}
if os.environ.get('RIDOTTO'): RIS = {k: v // 4 for k, v in RIS.items()}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='sala_raw.glb')
sc = bpy.context.scene
COL = {'bianco': 0xf1efea, 'nicchia': 0xf7f4ee, 'scuro': 0x2a2a2c, 'cupola': 0xf4f2ed, 'giallo': 0xf2c500, 'verde': 0x0b8a3e, 'blu': 0x163f92, 'base': 0x232325, 'base_piano': 0x2d2d2f, 'pavimento': 0xece8e1}
def lin(c): return ((c / 255) ** 2.2)
def diffuso(m, hexc):
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfDiffuse')
    b.inputs['Color'].default_value = (lin(hexc >> 16 & 255), lin(hexc >> 8 & 255), lin(hexc & 255), 1); nt.links.new(b.outputs[0], o.inputs[0])
def emissivo(m, col, s):
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = (*col, 1); e.inputs['Strength'].default_value = s; nt.links.new(e.outputs[0], o.inputs[0])
LED = float(os.environ.get('LED', '6'))
for m in bpy.data.materials:
    if m.name.startswith('led_nicchia'): emissivo(m, (1.0, 0.94, 0.84), LED)
    elif m.name.startswith('led'): emissivo(m, (1.0, 0.9, 0.76), LED)
    else:
        k = m.name.split('.')[0]
        if k in COL: diffuso(m, COL[k])
bpy.data.objects['vetro_visiera'].hide_render = True
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']
if MOM == 'giorno':
    bg.inputs['Color'].default_value = (0.62, 0.74, 0.95, 1); bg.inputs['Strength'].default_value = float(os.environ.get('CIELO', '1.2'))
    sun = bpy.data.objects.new('sole', bpy.data.lights.new('sole', 'SUN')); sc.collection.objects.link(sun)
    sun.data.energy = float(os.environ.get('SOLE', '3.0')); sun.data.angle = math.radians(2); sun.data.color = (1.0, 0.95, 0.86)
    sun.rotation_euler = Euler((math.radians(58), 0, math.radians(float(os.environ.get('AZ', '12')))))
else:
    bg.inputs['Color'].default_value = (0.02, 0.03, 0.06, 1); bg.inputs['Strength'].default_value = 0.4
sc.render.engine = 'CYCLES'; sc.cycles.samples = SAMP; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 3
sc.render.bake.margin = 6; sc.render.bake.margin_type = 'EXTEND'
for g, W in RIS.items():
    if SOLO and g not in SOLO.split(','): continue
    o = bpy.data.objects[g]; img = bpy.data.images.new('lm_' + g, W, W, float_buffer=True, alpha=False)
    for sl in o.material_slots:
        nt = sl.material.node_tree; n = nt.nodes.new('ShaderNodeTexImage'); n.image = img
        u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'UVMap.001'; nt.links.new(u.outputs['UV'], n.inputs['Vector']); nt.nodes.active = n
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    o.data.uv_layers.active = o.data.uv_layers['UVMap.001']
    t0 = time.time(); bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=6, use_clear=True)
    a = np.empty(W * W * 4, dtype=np.float32); img.pixels.foreach_get(a)
    np.save(f'cotto/{MOM}_{g}.npy', a.reshape(W, W, 4)[:, :, :3])
    for sl in o.material_slots:
        nt = sl.material.node_tree
        for n in [n for n in nt.nodes if n.type in ('TEX_IMAGE', 'UVMAP')]: nt.nodes.remove(n)
    print('FATTO', MOM, g, W, '%.0f s' % (time.time() - t0), flush=True)
