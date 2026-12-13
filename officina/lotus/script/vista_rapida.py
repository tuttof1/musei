# vista di controllo (Cycles, pochi campioni): sala + arredo da una cartella di cottura. uso: python3 vista_rapida.py cartella L x y z tx ty tz out.png
import bpy, sys, math
from mathutils import Vector
a = sys.argv[1:]
cart, L = a[0], a[1]; x, y, z, tx, ty, tz = map(float, a[2:8]); out = a[8]
bpy.ops.wm.read_factory_settings(use_empty=True)
for f in ('sala_%s.glb' % L, 'arredo_%s.glb' % L):
    bpy.ops.import_scene.gltf(filepath=cart + '/' + f)
s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 12; s.cycles.device = 'CPU'
s.render.resolution_x, s.render.resolution_y = 960, 540
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 1.5
for o in s.objects:
    if o.type == 'MESH' and not o.data.materials:
        m = bpy.data.materials.new('g'); m.diffuse_color = (0.6, 0.6, 0.6, 1); o.data.materials.append(m)
L1 = bpy.data.lights.new('l', 'POINT'); L1.energy = 30000; o = bpy.data.objects.new('l', L1); s.collection.objects.link(o); o.location = (x, -z, y + 3)
cam = bpy.data.cameras.new('c'); cam.lens = 18; co = bpy.data.objects.new('c', cam); s.collection.objects.link(co); s.camera = co
co.location = (x, -z, y); d = Vector((tx, -tz, ty)) - co.location; co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
s.render.filepath = out; bpy.ops.render.render(write_still=True)
