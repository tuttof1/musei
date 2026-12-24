# Mappamondo per la Biblioteca: sfera con la carta del mondo (Natural Earth, pubblico dominio), meridiano d'ottone, piede di legno.
import bpy, math, sys, os
QUI = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(QUI, '..', 'ph', 'tex')
OUT = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(nome, col, rough, metal=0.0, img=None):
    m = bpy.data.materials.new(nome); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if img:
        t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img); m.node_tree.links.new(t.outputs['Color'], b.inputs['Base Color'])
    return m
R = 0.62; H0 = 1.18
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=R, location=(0, 0, H0))
s = bpy.context.object; s.data.materials.append(mat('globo', (1, 1, 1), 0.35, img=os.path.join(TEX, 'globo', 'diff.jpg'))); bpy.ops.object.shade_smooth()
s.rotation_euler = (0, math.radians(23.4), 0)
bpy.ops.mesh.primitive_torus_add(major_radius=R + 0.05, minor_radius=0.014, major_segments=64, minor_segments=8, location=(0, 0, H0), rotation=(math.pi / 2, math.radians(23.4), 0))
ott = mat('ottone', (0.83, 0.62, 0.25), 0.28, 0.9); bpy.context.object.data.materials.append(ott)
legno = mat('noce', (0.23, 0.13, 0.07), 0.45)
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.05, depth=0.5, location=(0, 0, 0.32)); bpy.context.object.data.materials.append(legno)
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.09, depth=0.12, location=(0, 0, 0.6)); bpy.context.object.data.materials.append(legno)
for k in range(3):
    a = k * 2 * math.pi / 3
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0.22 * math.cos(a), 0.22 * math.sin(a), 0.1), rotation=(0, 0, a)); o = bpy.context.object
    o.scale = (0.46, 0.06, 0.06); o.data.materials.append(legno)
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.02, depth=0.62, location=(0, 0, 0.62 + 0.25)); bpy.context.object.data.materials.append(ott)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_image_format='WEBP', export_yup=True)
print('GLOBO PRONTO')
