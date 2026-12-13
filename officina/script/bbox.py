import bpy, sys, mathutils
argv = sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=argv[0])
for o in bpy.context.scene.objects:
    if o.type!='MESH': continue
    ws=[o.matrix_world@mathutils.Vector(c) for c in o.bound_box]
    mn=[min(w[i] for w in ws) for i in range(3)]; mx=[max(w[i] for w in ws) for i in range(3)]
    print(o.name, len(o.data.polygons), [m.name for m in o.data.materials], [round(v,1) for v in mn],[round(v,1) for v in mx])
