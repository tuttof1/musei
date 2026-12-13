# anteprima di un glb: vista di lato e dall'alto (Workbench, colori delle trame)
import bpy, sys, math, mathutils
argv = sys.argv[sys.argv.index('--')+1:]
src, out = argv[0], argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
objs=[o for o in bpy.context.scene.objects if o.type=='MESH']
mn=mathutils.Vector((1e9,)*3); mx=-mn
for o in objs:
    for c in o.bound_box:
        w=o.matrix_world@mathutils.Vector(c); mn=mathutils.Vector(map(min,mn,w)); mx=mathutils.Vector(map(max,mx,w))
dim=mx-mn; ctr=(mx+mn)/2
print('DIM', tuple(round(v,3) for v in dim), 'MESH', len(objs))
sc=bpy.context.scene
sc.render.engine='BLENDER_WORKBENCH'
sc.display.shading.light='STUDIO'; sc.display.shading.color_type='TEXTURE'
sc.render.resolution_x=900; sc.render.resolution_y=450
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
L=max(dim)
import os
for nome,(rot,pos) in {'lato':((math.pi/2,0,0),(0,-L*3,0)),'alto':((0,0,0),(0,0,L*3)),'lato2':((math.pi/2,0,math.pi/2),(L*3,0,0))}.items():
    cam.ortho_scale=L*1.1
    co.rotation_euler=rot; co.location=ctr+mathutils.Vector(pos)
    cam.clip_end=L*10
    sc.render.filepath=out+'_'+nome+'.png'
    bpy.ops.render.render(write_still=True)
