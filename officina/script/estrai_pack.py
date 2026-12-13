# estrae una vettura dal pacchetto: tiene solo le facce con il centro nella fascia y [y0,y1] (coordinate del mondo)
import bpy, sys, bmesh, mathutils
argv = sys.argv[sys.argv.index('--')+1:]
src, y0, y1, out = argv[0], float(argv[1]), float(argv[2]), argv[3]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
for o in list(bpy.context.scene.objects):
    if o.type!='MESH': continue
    M=o.matrix_world
    bm=bmesh.new(); bm.from_mesh(o.data)
    via=[f for f in bm.faces if not (y0 <= (M@f.calc_center_median()).y <= y1)]
    bmesh.ops.delete(bm, geom=via, context='FACES')
    bm.to_mesh(o.data); bm.free()
    if len(o.data.polygons)==0: bpy.data.objects.remove(o)
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB')
