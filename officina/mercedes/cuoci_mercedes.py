# Ricuoce la luce della sala del museo Mercedes con l'arredo (v4), partendo dalla geometria già pubblicata (mercedes-v3):
# le seconde UV della sala restano quelle di prima, così il sito non cambia il modo di leggere le mappe.
# Uso: python3 cuoci_mercedes.py -- sala cartella_geo cartella_uscita campioni [scala_ris]
import bpy, bmesh, json, math, sys, os
import numpy as np
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
K, GEO, OUT, SPP = argv[0], argv[1], argv[2], int(argv[3]); FR = float(argv[4]) if len(argv) > 4 else 1.0
DATI = json.load(open(os.environ.get('DATI_MER', '/home/claude/lavoro/mer/dati_v3.json')))
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
def B(x, y, z): return Vector((x, -z, y))
MAT = {}
def mat(nome, col, rough=0.6, emis=None, forza=0.0):
    if nome in MAT: return MAT[nome]
    m = bpy.data.materials.new(nome); m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    if emis: b.inputs['Emission Color'].default_value = (*emis, 1); b.inputs['Emission Strength'].default_value = forza
    MAT[nome] = m; return m

# ------------------------------------------------------------------ geometria della sala
gruppi = {}
EMIS = float(os.environ.get('EMIS', '14.0'))
TEAL = (0.0, 0.85, 0.78)
bpy.ops.import_scene.gltf(filepath=f'{GEO}/mer.glb')
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    n = o.name; o.data.materials.clear()
    if n.startswith(('led_teal', 'anello_teal')): o.data.materials.append(mat('teal', (0, 0, 0), emis=TEAL, forza=EMIS)); continue
    if n.startswith('anello_bianco'): o.data.materials.append(mat('bianco_luce', (0, 0, 0), emis=(1.0, 0.98, 0.94), forza=EMIS)); continue
    if n.startswith('zoccolo'): o.data.materials.append(mat('zoccolo', (0, 0, 0), emis=(1.0, 0.98, 0.94), forza=EMIS * 0.5)); continue
    if n == 'cabina_ombra': o.data.materials.append(mat('cab', (0.5, 0.5, 0.5))); o.hide_render = False; continue
    if n == 'pavimento': o.data.materials.append(mat('pav', (0.16, 0.165, 0.175), 0.15)); g = 'pavimento'
    elif n == 'pareti' or n.startswith('totem'): o.data.materials.append(mat('muro', (0.62, 0.64, 0.66), 0.35)); g = 'pareti'
    elif n == 'soffitto': o.data.materials.append(mat('soff', (0.32, 0.33, 0.34))); g = 'pareti'
    elif n.startswith('pedana'): o.data.materials.append(mat('ped', (0.66, 0.67, 0.69), 0.25)); g = 'pedane'
    else: print('SCONOSCIUTO', n); continue
    uv = o.data.uv_layers
    if len(uv) > 1: uv[1].name = 'lm'
    gruppi.setdefault(g, []).append(o)

# ------------------------------------------------------------------ luce: faretti sulle pedane (più forte sulla W196), luce morbida dalla cupola, LED
w = bpy.data.worlds.new('cielo'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes.get('Background'); bg.inputs['Color'].default_value = (0.75, 0.82, 0.9, 1); bg.inputs['Strength'].default_value = float(os.environ.get('CIELO', '1.0'))
FAR = float(os.environ.get('FARETTI', '2600'))
for nome, (x, z, r, h) in DATI['pedane'].items():
    d = bpy.data.lights.new('f', 'SPOT'); d.energy = FAR * (1.7 if nome == 'C1' else 1.0); d.spot_size = 2 * math.atan((r + 0.8) / (7.2 - h)); d.spot_blend = 0.55
    d.shadow_soft_size = 0.35; d.color = (1.0, 0.97, 0.93)
    ob = bpy.data.objects.new('f', d); ob.location = B(x, 7.3, z); sc.collection.objects.link(ob)
AREA = float(os.environ.get('AREA', '260'))
EA, EC, EZC, EZMAX = DATI['ellisse']
for f in (0.35, 0.68):
    for i in range(14):
        a = 2 * math.pi * i / 14; x, z = EA * f * math.cos(a), EZC + EC * f * math.sin(a)
        if z > EZMAX - 2: continue
        d = bpy.data.lights.new('a', 'AREA'); d.energy = AREA; d.size = 1.6; d.color = (1.0, 0.97, 0.92)
        ob = bpy.data.objects.new('a', d); ob.location = B(x, 7.7, z); sc.collection.objects.link(ob)

# ------------------------------------------------------------------ arredo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arredo_mercedes as AM
pezzi, ost = AM.costruisci_arredo(DATI, K)
json.dump(ost, open(os.path.join(OUT, f'{K}_ostacoli.json'), 'w'))
for o in pezzi:
    if o['gruppo'] == 'arredo': gruppi.setdefault('arredo', []).append(o)
# UV dell'arredo: 0 = quelle del pezzo (o metri), 1 = mappa di luce
for o in pezzi:
    me = o.data
    if not o.get('uv_fatte'):
        uv0 = me.uv_layers.new(name='UVMap')
        for poly in me.polygons:
            n = poly.normal; ax = max(range(3), key=lambda q: abs(n[q]))
            for li in poly.loop_indices:
                v = me.vertices[me.loops[li].vertex_index].co
                uv0.data[li].uv = (v.x, v.y) if ax == 2 else ((v.y, v.z) if ax == 0 else (v.x, v.z))
    if 'lm' not in me.uv_layers: me.uv_layers.new(name='lm')
lista = gruppi.get('arredo', [])
bpy.ops.object.select_all(action='DESELECT')
for o in lista: o.select_set(True); o.data.uv_layers.active = o.data.uv_layers['lm']
bpy.context.view_layer.objects.active = lista[0]
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.006, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
bpy.ops.uv.pack_islands(margin=0.004, rotate=True)
bpy.ops.object.mode_set(mode='OBJECT')
for o in lista:
    if 'UVMap' in o.data.uv_layers: o.data.uv_layers['UVMap'].active_render = True

# ------------------------------------------------------------------ anteprima veloce (Workbench) per controllare dove sta l'arredo
if os.environ.get('ANTEPRIMA'):
    sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'MATERIAL'
    sc.display.shading.show_shadows = True; sc.display.shading.show_cavity = True
    sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
    cam = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
    for nome, (pos, guarda, lente) in json.loads(os.environ['ANTEPRIMA']).items():
        for o in bpy.data.objects:
            if o.name.startswith(('soffitto', 'luci')): o.hide_render = (nome == 'alto')
        co.location = B(*pos); d = B(*guarda) - B(*pos); co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cam.lens = lente
        sc.render.filepath = os.path.join(OUT, f'ante_{K}_{nome}.png'); bpy.ops.render.render(write_still=True); print('ANTEPRIMA', nome, flush=True)
    sys.exit(0)
# ------------------------------------------------------------------ cottura
RIS = {'pavimento': (1664, 2432), 'pareti': (2560, 2560), 'pedane': (1536, 1536), 'arredo': (2048, 2048)}
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SPP
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 1; sc.cycles.transmission_bounces = 0
sc.render.bake.margin = 6; sc.render.bake.margin_type = 'EXTEND'
sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
SOLO = os.environ.get('SOLO', '').split(',') if os.environ.get('SOLO') else list(RIS)
for g in SOLO:
    lista = gruppi[g]; W, H = (max(64, int(v * FR)) for v in RIS[g])
    img = bpy.data.images.new('lm_' + g, W, H, float_buffer=True, alpha=False)
    for o in lista:
        for sl in o.material_slots:
            orig = sl.material.name; m = sl.material.copy(); sl.material = m; m['originale'] = orig
            nd = m.node_tree.nodes.new('ShaderNodeTexImage'); nd.image = img
            uvn = m.node_tree.nodes.new('ShaderNodeUVMap'); uvn.uv_map = 'lm'; m.node_tree.links.new(uvn.outputs['UV'], nd.inputs['Vector'])
            m.node_tree.nodes.active = nd
        o.data.uv_layers.active = o.data.uv_layers['lm']
    bpy.ops.object.select_all(action='DESELECT')
    for o in lista: o.select_set(True)
    bpy.context.view_layer.objects.active = lista[0]
    print('CUOCIO', g, W, H, flush=True)
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=6, use_clear=True)
    a = np.empty(W * H * 4, dtype=np.float32); img.pixels.foreach_get(a)
    np.save(os.path.join(OUT, f'{K}_lm_{g}.npy'), a.reshape(H, W, 4)[:, :, :3])
    print('FATTO', g, float(np.percentile(a.reshape(-1, 4)[:, 0], 99)), flush=True)
    for o in lista:                                   # i materiali tornano quelli veri (per l'esportazione dell'arredo)
        for sl in o.material_slots:
            b = bpy.data.materials.get(sl.material.get('originale', ''))
            if b: sl.material = b

# ------------------------------------------------------------------ esporta l'arredo (cotto e libero) con i materiali
# le mappe di ruvidità dei modelli Poly Haven non si riescono a scrivere nel glb: si tiene un valore fisso
for m in bpy.data.materials:
    if not m.use_nodes: continue
    b = m.node_tree.nodes.get('Principled BSDF')
    if not b: continue
    for nome in ('Roughness', 'Metallic'):
        for l in list(b.inputs[nome].links): m.node_tree.links.remove(l)
    b.inputs['Roughness'].default_value = max(0.35, b.inputs['Roughness'].default_value); b.inputs['Metallic'].default_value = min(0.5, b.inputs['Metallic'].default_value)
bpy.ops.object.select_all(action='DESELECT')
for o in pezzi:
    o.select_set(True); o.data.uv_layers.active = o.data.uv_layers['UVMap'] if 'UVMap' in o.data.uv_layers else o.data.uv_layers[0]
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, f'{K}_arredo_grezzo.glb'), export_format='GLB', use_selection=True, export_materials='EXPORT',
                          export_texcoords=True, export_normals=True, export_yup=True, export_apply=True, export_image_format='WEBP')
print('ESPORTATO ARREDO', flush=True)
