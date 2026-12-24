objs = {o.nome: o.chiudi() for o in OGGETTI}
def importa(nome, x, y, z, rot, s):
    prima = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f'{PH_MOD}/{nome}/{nome}.gltf')
    nuovi = [o for o in bpy.data.objects if o not in prima]
    radice = bpy.data.objects.new('mod_' + nome, None); sc.collection.objects.link(radice)
    for o in nuovi:
        if o.parent is None: o.parent = radice
        o['gruppo'] = 'modello'
    radice.location = B(x, y, z); radice.rotation_euler = Euler((0, 0, rot)); radice.scale = (s, s, s); radice['gruppo'] = 'modello'
    return radice
for m_ in POSTI['modelli']:
    if not m_.get('pagina'): importa(m_['nome'], m_['x'], m_['y'], m_['z'], m_['rot'], m_['s'])

for o in objs.values():
    me = o.data; uv0 = me.uv_layers.new(name='UVMap'); me.uv_layers.new(name='lm')
    for poly in me.polygons:
        n = poly.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            uv0.data[li].uv = (v.x, v.y) if ax == 2 else ((v.y, v.z) if ax == 0 else (v.x, v.z))
json.dump(POSTI, open(os.path.join(OUT, 'posti.json'), 'w'), indent=1)
for g in GRUPPI:
    o = objs[g]; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    o.data.uv_layers.active = o.data.uv_layers['lm']
    if g == 'pavimento':
        me = o.data; uv = me.uv_layers['lm']
        for poly in me.polygons:
            for li in poly.loop_indices:
                v = me.vertices[me.loops[li].vertex_index].co   # Blender: x, y = -z sito, z = y sito
                u = 0.004 + 0.992 * (v.x + LX) / (2 * LX)
                w = (v.y + LZ) / (2 * LZ)
                uv.data[li].uv = (u, 0.004 + 0.992 * w)
    else:
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.003, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
        bpy.ops.uv.pack_islands(margin=0.003, rotate=True)
        bpy.ops.object.mode_set(mode='OBJECT')
    o.data.uv_layers['UVMap'].active_render = True
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'sala.blend'))
print('GEOMETRIA PRONTA', {k: len(v.data.polygons) for k, v in objs.items()}, flush=True)
if SOLO_GEO: sys.exit(0)

GPU = os.environ.get('GPU') == '1'
sc.render.engine = 'CYCLES'; sc.cycles.samples = SAMPLES
if GPU:
    sc.cycles.device = 'GPU'; p_ = bpy.context.preferences.addons['cycles'].preferences
    for t_ in ('OPTIX', 'CUDA'):
        try:
            p_.compute_device_type = t_; p_.get_devices()
            if [d for d in p_.devices if d.type == t_]: break
        except Exception as e: print('niente', t_, e)
    for d in p_.devices: d.use = (d.type == p_.compute_device_type)
    print('GPU USATA:', p_.compute_device_type, [d.name for d in p_.devices if d.use], flush=True)
else:
    sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
R = int(os.environ.get('RIMB', '4'))
sc.cycles.max_bounces = R; sc.cycles.diffuse_bounces = max(2, R - 1); sc.cycles.glossy_bounces = max(1, R // 2); sc.cycles.transmission_bounces = 3; sc.cycles.transparent_max_bounces = 4
sc.render.bake.margin = 6; sc.render.bake.margin_type = 'EXTEND'
if ANTEPRIMA:
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.lens = 16; sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.view_settings.view_transform = 'AgX'
    for momento in ANT_MOMENTI:
        luci(momento == 'sera')
        for nome, pos, rotd in CAMERE:
            cam.location = B(*pos); cam.rotation_euler = Euler((math.radians(rotd[0]), 0, math.radians(rotd[2])))
            sc.render.filepath = os.path.join(OUT, f'ant_{momento}_{nome}.png'); bpy.ops.render.render(write_still=True)
            print('ANTEPRIMA', momento, nome, flush=True)
    sys.exit(0)
IMG = {}
for g, (W, H) in GRUPPI.items():
    img = bpy.data.images.new('lm_' + g, W, H, float_buffer=True, alpha=False); IMG[g] = img
    for sl in objs[g].material_slots:
        orig = sl.material.name; m = sl.material.copy(); sl.material = m; m['originale'] = orig
        n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = img
        uvn = m.node_tree.nodes.new('ShaderNodeUVMap'); uvn.uv_map = 'lm'; m.node_tree.links.new(uvn.outputs['UV'], n.inputs['Vector'])
        m.node_tree.nodes.active = n
import time
for momento in (() if SOLO_PANO else ('giorno', 'sera')):
    luci(momento == 'sera')
    for g, (W, H) in GRUPPI.items():
        bpy.ops.object.select_all(action='DESELECT'); o = objs[g]; o.select_set(True); o.data.uv_layers.active = o.data.uv_layers['lm']
        bpy.context.view_layer.objects.active = o; t0 = time.time()
        print('CUOCIO', momento, g, W, H, flush=True)
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=6, use_clear=True)
        a = np.empty(W * H * 4, dtype=np.float32); IMG[g].pixels.foreach_get(a)
        np.save(os.path.join(OUT, f'{momento}_lm_{g}.npy'), a.reshape(H, W, 4)[:, :, :3])
        print('FATTO', momento, g, '%.1f s' % (time.time() - t0), float(np.percentile(a.reshape(-1, 4)[:, 0], 99)), flush=True)
for o in objs.values():
    for sl in o.material_slots:
        m = sl.material
        if m.get('originale') and m.get('originale') != m.name:
            base = bpy.data.materials.get(m['originale'])
            if base: sl.material = base
def esporta(nomi, file):
    bpy.ops.object.select_all(action='DESELECT')
    for n in nomi:
        o = bpy.data.objects[n]; o.select_set(True)
        if o.type == 'MESH' and 'UVMap' in o.data.uv_layers: o.data.uv_layers.active = o.data.uv_layers['UVMap']
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, file), export_format='GLB', use_selection=True, export_materials='EXPORT',
                              export_texcoords=True, export_normals=True, export_yup=True, export_apply=True, export_image_format='WEBP')
if not SOLO_PANO: esporta([n for n in ('pavimento', 'pareti', 'tetto', 'arredo', 'vetri', 'esterno') if n in objs], 'sala_grezza.glb')
print('ESPORTATO', flush=True)
print('TUTTO FINITO', flush=True)
