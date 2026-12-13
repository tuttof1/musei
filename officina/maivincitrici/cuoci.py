# Cottura in alta definizione di una sala dei musei «a sale e piani» (Brawn GP, Mai vincitrici) con l'arredo.
# Parte dalla geometria della v1 (sala_Lk.glb decompresso), rifà le UV della luce, aggiunge arredo e luci, cuoce in Cycles
# (128 campioni, mappe 2048) e salva: Lk_lm_<gruppo>.npy, Lk_sala_grezza.glb, Lk_arredo_grezzo.glb, Lk_ostacoli.json.
# Uso: python3 cuoci.py -- brawn|mv k grezzo.glb dati.json cartella_uscita [campioni]
import bpy, bmesh, json, math, sys, os
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
MUSEO, K, GREZZO, DATIF, OUT = argv[0], int(argv[1]), argv[2], argv[3], argv[4]
SAMPLES = int(argv[5]) if len(argv) > 5 else 128
P = json.load(open(DATIF)); os.makedirs(OUT, exist_ok=True)
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI); sys.path.insert(0, os.path.join(QUI, '..', 'brawn'))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
def B(x, y, z): return Vector((x, -z, y))
def lin(h, f=1.0): return tuple(min(1.0, (int(h[i:i + 2], 16) / 255) ** 2.2 * f) for i in (0, 2, 4))
MAT = {}
def mat(nome, col, emis=None, forza=0.0, rough=0.6):
    if nome in MAT: return MAT[nome]
    m = bpy.data.materials.new(nome); m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    if emis: b.inputs['Emission Color'].default_value = (*emis, 1); b.inputs['Emission Strength'].default_value = forza
    MAT[nome] = m; return m

# ------------------------------------------------------------------ la sala della v1
bpy.ops.import_scene.gltf(filepath=GREZZO)
ALB = {'brawn': {'pavimento': (0.72, 0.72, 0.71), 'pareti': (0.82, 0.82, 0.81), 'pedane': (0.8, 0.8, 0.8), 'soffitto': (0.85, 0.85, 0.85)},
       'mv': {'pavimento': (0.36, 0.2, 0.1), 'pareti': (0.82, 0.82, 0.8), 'pedane': (0.045, 0.045, 0.048), 'soffitto': (0.85, 0.85, 0.85)}}[MUSEO]
objs = {}
for o in list(bpy.data.objects):
    if o.type != 'MESH': bpy.data.objects.remove(o); continue
    nome = o.name.split('.')[0]; base, col = (nome.split('__') + [None])[:2]; gruppo = base.split('_')[0]
    o.name = nome; o.data.name = nome
    if col and gruppo == 'pareti':
        c = lin(col); m = mat('par_' + col, c if MUSEO == 'mv' else (0.62, 0.86, 0.004))
    else: m = mat(gruppo, ALB.get(gruppo, (0.8, 0.8, 0.8)), rough=0.3 if gruppo == 'pavimento' else 0.6)
    o.data.materials.clear(); o.data.materials.append(m)
    for uv in list(o.data.uv_layers)[1:]: o.data.uv_layers.remove(uv)
    o.data.uv_layers[0].name = 'UVMap'
    o['gruppo'] = gruppo; o['contesto'] = False; o['uv_fatte'] = False
    objs[nome] = o

# ------------------------------------------------------------------ oggetti solo per la luce (non esportati)
def scatola(nome, m, cx, cy, cz, w, h, d):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * w, v.co.y * d, v.co.z * h)) + B(cx, cy, cz)
    me = bpy.data.meshes.new(nome); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(nome, me); sc.collection.objects.link(o); me.materials.append(m)
    o['gruppo'] = 'ombra'; o['contesto'] = True; return o
mOmbra = mat('ombra_bianco', (0.8, 0.8, 0.8))
for n, p in P['posti'].items():
    if p['livello'] != K: continue
    lx, lz, r = p['leggio']
    o = scatola('leggio_' + n, mOmbra, lx, 0.55, lz, 0.5, 1.1, 0.14); o.rotation_euler = (0, 0, r)
H = P['hp']
if MUSEO == 'brawn':
    W, D = P['dim']
    scatola('cabina', mOmbra, W + 1.6, 1.3, P['asc_z'], 2.6, 2.8, 2.6)
    # soffitto luminoso: un pannello che emette appena sotto il soffitto (nel sito ci sono i diffusori a griglia)
    em = mat('cielo_sala', (0, 0, 0), emis=(1.0, 0.98, 0.95), forza=7.0)
    bm = bmesh.new()
    for v in [(1.2, 1.2), (W - 1.2, 1.2), (W - 1.2, D - 1.2), (1.2, D - 1.2)]: bm.verts.new(B(v[0], H - 0.04, v[1]))
    f = bm.faces.new(bm.verts); f.normal_update()
    if f.normal.z > 0: f.normal_flip()
    me = bpy.data.meshes.new('pannello_luce'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('pannello_luce', me); sc.collection.objects.link(o); me.materials.append(em); o['gruppo'] = 'luce'; o['contesto'] = True
    w = bpy.data.worlds.new('cielo'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes.get('Background'); bg.inputs['Color'].default_value = (0.9, 0.9, 0.9, 1); bg.inputs['Strength'].default_value = 0.3
else:
    W, D = P['dim']; x0 = P['sale'][K][0]; x1 = x0 + W; V = P['varco']; T = P['spessore']
    # dietro i varchi: la sala vicina, chiara come questa (luce morbida), così la luce non scappa nel vuoto
    vic = mat('vicina', (0.8, 0.8, 0.8), emis=(1.0, 0.97, 0.9), forza=0.9)
    if K > 0: scatola('vicina_o', vic, x0 - T - 4.0, 3.75, (V['z0'] + V['z1']) / 2, 0.3, 7.5, 12.0)
    else: scatola('cabina', mOmbra, x0 - 1.9, 1.3, P['asc_z'], 2.6, 2.8, 2.6)
    if K < 5: scatola('vicina_e', vic, x1 + T + 4.0, 3.75, (V['z0'] + V['z1']) / 2, 0.3, 7.5, 12.0)
    # binari con i faretti: le file vicine alle pareti guardano verso le pedane, le file centrali in basso
    for z in (4.0, 10.0, 24.0, 30.0):
        tilt = {4.0: -28, 10.0: -8, 24.0: 8, 30.0: 28}[z]
        x = 4.0
        while x < W - 3:
            d = bpy.data.lights.new('f', 'SPOT'); d.energy = 950; d.spot_size = math.radians(62); d.spot_blend = 0.55; d.shadow_soft_size = 0.12; d.color = (1.0, 0.93, 0.84)
            o = bpy.data.objects.new('f', d); o.location = B(x0 + x, H - 0.25, z); o.rotation_euler = (math.radians(-tilt), 0, 0); sc.collection.objects.link(o)
            x += 6.3
    # il lucernario: cielo e sole entrano dalla striscia centrale
    sole = bpy.data.lights.new('sole', 'SUN'); sole.energy = 3.0; sole.angle = math.radians(5); sole.color = (1.0, 0.95, 0.88)
    o = bpy.data.objects.new('sole', sole); o.rotation_euler = (math.radians(24), math.radians(12), math.radians(30)); sc.collection.objects.link(o)
    w = bpy.data.worlds.new('cielo'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes.get('Background'); bg.inputs['Color'].default_value = (0.55, 0.70, 0.95, 1); bg.inputs['Strength'].default_value = 1.2
    # faretti morbidi sulla parete d'epoca (a ovest) e su quella in fondo (a est)
    for (xx, zz, ry) in [(x0 + 2.5, 6.5, 90), (x0 + 2.5, 27.5, 90), (x1 - 2.5, 6.5, -90), (x1 - 2.5, 27.5, -90)]:
        d = bpy.data.lights.new('a', 'AREA'); d.energy = 700; d.size = 3.0; d.color = (1.0, 0.95, 0.88)
        o = bpy.data.objects.new('a', d); o.location = B(xx, H - 0.6, zz); o.rotation_euler = (math.radians(45), 0, math.radians(ry)); sc.collection.objects.link(o)

# ------------------------------------------------------------------ arredo
if MUSEO == 'brawn': import arredo_brawn as AR
else: import arredo_mv as AR
pezzi, ost = AR.costruisci_arredo(P, K)
for i, o in enumerate(pezzi): objs[f'{o.name}#{i}'] = o
json.dump({'ostacoli': [[round(a, 3) for a in c] for c in ost],
           'disegni': sorted({sl.material.name for o in pezzi for sl in o.material_slots if sl.material and sl.material.name.startswith(('T_', 'S_'))})},
          open(os.path.join(OUT, f'L{K}_ostacoli.json'), 'w'))

# ------------------------------------------------------------------ UV: 0 = metri, lm = mappa di luce (per gruppo)
RIS = {'arredo': (2048, 2048), 'pavimento': (2048, 2048), 'pareti': (2048, 2048), 'pedane': (1024, 1024), 'soffitto': (1024, 1024)}
RID = int(os.environ.get('RID', '1'))   # solo per le prove veloci
RIS = {g: (a // RID, b // RID) for g, (a, b) in RIS.items()}
gruppi = {}
for o in objs.values():
    if o['contesto'] or o['gruppo'] not in RIS: continue
    gruppi.setdefault(o['gruppo'], []).append(o)
for o in objs.values():
    if o['contesto'] or o['gruppo'] not in RIS: continue
    me = o.data
    if o.get('uv_fatte'):
        if 'lm' not in me.uv_layers: me.uv_layers.new(name='lm')
        continue
    if 'UVMap' not in me.uv_layers:
        uv0 = me.uv_layers.new(name='UVMap')
        for poly in me.polygons:
            n = poly.normal; ax = max(range(3), key=lambda i: abs(n[i]))
            for li in poly.loop_indices:
                v = me.vertices[me.loops[li].vertex_index].co
                uv0.data[li].uv = (v.x, v.y) if ax == 2 else ((v.y, v.z) if ax == 0 else (v.x, v.z))
    if 'lm' not in me.uv_layers: me.uv_layers.new(name='lm')
for g, lista in gruppi.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in lista: o.select_set(True)
    bpy.context.view_layer.objects.active = lista[0]
    for o in lista: o.data.uv_layers.active = o.data.uv_layers['lm']
    if g == 'pavimento':
        for o in lista:
            me = o.data; uv = me.uv_layers['lm']
            xs = [(o.matrix_world @ v.co).x for v in me.vertices]; ys = [(o.matrix_world @ v.co).y for v in me.vertices]
            for poly in me.polygons:
                for li in poly.loop_indices:
                    v = o.matrix_world @ me.vertices[me.loops[li].vertex_index].co
                    uv.data[li].uv = (0.004 + 0.992 * (v.x - min(xs)) / (max(xs) - min(xs)), 0.004 + 0.992 * (v.y - min(ys)) / (max(ys) - min(ys)))
    else:
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004 if g == 'arredo' else 0.006, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
        bpy.ops.uv.pack_islands(margin=0.003 if g == 'arredo' else 0.004, rotate=True)
        bpy.ops.object.mode_set(mode='OBJECT')
    for o in lista: o.data.uv_layers['UVMap'].active_render = True

# ------------------------------------------------------------------ cottura
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 1; sc.cycles.transmission_bounces = 2; sc.cycles.transparent_max_bounces = 4
sc.render.bake.margin = 6; sc.render.bake.margin_type = 'EXTEND'
sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
for g in ['pavimento', 'pareti', 'pedane', 'soffitto', 'arredo']:
    lista = gruppi.get(g)
    if not lista: continue
    Wd, Hd = RIS[g]
    img = bpy.data.images.new('lm_' + g, Wd, Hd, float_buffer=True, alpha=False)
    for o in lista:
        for sl in o.material_slots:
            orig = sl.material.name; m = sl.material.copy(); sl.material = m; m['originale'] = orig
            n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = img
            uvn = m.node_tree.nodes.new('ShaderNodeUVMap'); uvn.uv_map = 'lm'; m.node_tree.links.new(uvn.outputs['UV'], n.inputs['Vector'])
            m.node_tree.nodes.active = n
        o.data.uv_layers.active = o.data.uv_layers['lm']
    bpy.ops.object.select_all(action='DESELECT')
    for o in lista: o.select_set(True)
    bpy.context.view_layer.objects.active = lista[0]
    import time; t0 = time.time(); print('CUOCIO', g, Wd, Hd, flush=True)
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=6, use_clear=True)
    a = np.empty(Wd * Hd * 4, dtype=np.float32); img.pixels.foreach_get(a)
    np.save(os.path.join(OUT, f'L{K}_lm_{g}.npy'), a.reshape(Hd, Wd, 4)[:, :, :3])
    print('FATTO', g, round(time.time() - t0, 1), 's', float(np.percentile(a.reshape(-1, 4)[:, 0], 99)), flush=True)
    for o in lista:   # i materiali tornano quelli veri (servono all'esportazione dell'arredo)
        for sl in o.material_slots:
            m = sl.material
            if m.get('originale'):
                base = bpy.data.materials.get(m['originale'])
                if base: sl.material = base

# ------------------------------------------------------------------ esporta la sala (senza arredo) e l'arredo a parte
bpy.ops.object.select_all(action='DESELECT')
for o in objs.values():
    if not o['contesto'] and o['gruppo'] in ('pavimento', 'pareti', 'pedane', 'soffitto'): o.select_set(True); o.data.uv_layers.active = o.data.uv_layers['UVMap']
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, f'L{K}_sala_grezza.glb'), export_format='GLB', use_selection=True, export_materials='NONE',
                          export_texcoords=True, export_normals=True, export_yup=True, export_apply=True)
print('ESPORTATO', flush=True)
bpy.ops.object.select_all(action='DESELECT')
for o in objs.values():
    if o['gruppo'] in ('arredo', 'libero'):
        if not o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
        o.select_set(True); o.data.uv_layers.active = o.data.uv_layers['UVMap'] if 'UVMap' in o.data.uv_layers else o.data.uv_layers[0]
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, f'L{K}_arredo_grezzo.glb'), export_format='GLB', use_selection=True, export_materials='EXPORT',
                          export_texcoords=True, export_normals=True, export_yup=True, export_apply=True, export_image_format='WEBP')
print('ESPORTATO ARREDO', flush=True)
