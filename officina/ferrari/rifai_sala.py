# Rifà la luce di una sala già pubblicata (Ferrari v2 / Benetton v7) con il "salto di qualità" del Williams v4:
# parte dalla geometria del sito (sala.glb decompresso), aggiunge l'arredo, cuoce in alta definizione (Cycles CPU) e salva
# <sala>_sala_grezza.glb (UV0 come prima + UV1 nuova per la luce), <sala>_arredo_grezzo.glb, mappe di luce .npy e ostacoli.
# Uso: python3 rifai_sala.py -- conf.json s1 sala_decompressa.glb cartella_uscita [campioni]
# I file comuni in officina/script non vengono toccati: questa è la copia per Ferrari e Benetton.
import bpy, bmesh, json, math, sys, os, importlib
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
CONF = json.load(open(argv[0])); SALA = argv[1]; GLB = argv[2]; OUT = argv[3]; SAMPLES = int(argv[4]) if len(argv) > 4 else 128
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
def B(x, y, z): return Vector((x, -z, y))

def mat(nome, col, rough=0.6, emis=None, forza=0.0):
    m = bpy.data.materials.get(nome)
    if m: return m
    m = bpy.data.materials.new(nome); m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    if emis: b.inputs['Emission Color'].default_value = (*emis, 1); b.inputs['Emission Strength'].default_value = forza
    return m

# ------------------------------------------------------------------ la sala del sito
bpy.ops.import_scene.gltf(filepath=GLB)
for o in list(bpy.data.objects):
    if o.type != 'MESH': continue
    M = o.matrix_world.copy(); o.parent = None; o.matrix_world = M
bpy.ops.object.select_all(action='DESELECT')
mesh = [o for o in bpy.data.objects if o.type == 'MESH']
for o in mesh: o.select_set(True)
bpy.context.view_layer.objects.active = mesh[0]
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
for o in [o for o in bpy.data.objects if o.type != 'MESH']: bpy.data.objects.remove(o)
C = CONF['colori']
objs = {}
for o in mesh:
    n = o.name.split('.')[0]; o.name = n
    o.data.materials.clear()
    if n == 'luci':
        o.data.materials.append(mat('luce', (1, 1, 1), emis=(1, 0.97, 0.92), forza=CONF.get('luci_emissione', 2.0)))
        o['gruppo'] = 'led'; o.hide_render = not CONF.get('luci_visibili', False)
    elif n == 'pavimento': o.data.materials.append(mat('pav', C['pavimento'], C.get('pav_rough', 0.3))); o['gruppo'] = 'pavimento'
    elif n.startswith('pedana'): o.data.materials.append(mat('ped', C['pedana'], 0.35)); o['gruppo'] = 'pedane'
    elif n.startswith('pannello'): o.data.materials.append(mat('pannello', C['pannello'], 0.5)); o['gruppo'] = 'pareti'
    elif n.startswith('quadrato_'):
        col = C['quadrati'][CONF['colore_posto'][n[9:]]]; o.data.materials.append(mat('q_' + n[9:], col, 0.5)); o['gruppo'] = 'pareti'
    elif n == 'soffitto': o.data.materials.append(mat('soff', C['soffitto'])); o['gruppo'] = 'pareti'
    else: o.data.materials.append(mat('muro', C['pareti'])); o['gruppo'] = 'pareti'      # pareti, leggii
    o['contesto'] = False
    # UV: si tiene la prima (quella del sito) e si rifà la seconda per la luce
    uv = o.data.uv_layers
    while len(uv) > 1: uv.remove(uv[1])
    if len(uv) == 0: uv.new(name='UVMap')
    uv[0].name = 'UVMap'
    objs[n] = o

# ------------------------------------------------------------------ luci: un pannello luminoso (luce ad area) per ogni piastra del soffitto + faretti
def isole_luci(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    fatte, out = set(), []
    for f in bm.faces:
        if f.index in fatte: continue
        pila, isola = [f], []
        while pila:
            g = pila.pop()
            if g.index in fatte: continue
            fatte.add(g.index); isola.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in fatte: pila.append(h)
        vs = [v.co for g in isola for v in g.verts]
        x0, x1 = min(v.x for v in vs), max(v.x for v in vs); y0, y1 = min(v.y for v in vs), max(v.y for v in vs); z = sum(v.z for v in vs) / len(vs)
        out.append(((x0 + x1) / 2, (y0 + y1) / 2, z, x1 - x0, y1 - y0))
    bm.free(); return out
L = CONF['luci']
if 'luci' in objs:
    for (cx, cy, cz, w, h) in isole_luci(objs['luci']):
        d = bpy.data.lights.new('a', 'AREA'); d.shape = 'RECTANGLE'; d.size = max(0.2, w); d.size_y = max(0.2, h)
        d.energy = L['area_w_m2'] * max(0.04, w * h); d.color = tuple(L.get('colore', (1.0, 0.96, 0.9)))
        oo = bpy.data.objects.new('a', d); oo.location = (cx, cy, cz - 0.03); sc.collection.objects.link(oo)   # guarda in basso (-z Blender)
for (x, y, z, tx, ty, tz, e, ang) in CONF.get('faretti', {}).get(SALA, []):
    d = bpy.data.lights.new('f', 'SPOT'); d.energy = e; d.spot_size = math.radians(ang); d.spot_blend = 0.6; d.shadow_soft_size = 0.15; d.color = (1.0, 0.94, 0.85)
    oo = bpy.data.objects.new('f', d); oo.location = B(x, y, z); sc.collection.objects.link(oo)
    dvec = B(tx, ty, tz) - B(x, y, z); oo.rotation_euler = dvec.to_track_quat('-Z', 'Y').to_euler()
w = bpy.data.worlds.new('mondo'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes.get('Background'); bg.inputs['Color'].default_value = (1, 1, 1, 1); bg.inputs['Strength'].default_value = L.get('ambiente', 0.0)

# ------------------------------------------------------------------ arredo (modulo della squadra), cotto con la luce della sala
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', CONF['museo']))
AR = importlib.import_module(CONF['arredo'])
pezzi, ost = AR.costruisci_arredo(SALA, CONF)
json.dump(ost, open(os.path.join(OUT, f'{SALA}_ostacoli.json'), 'w'))
for i, o in enumerate(pezzi): objs[f'{o.name}#{i}'] = o

# ------------------------------------------------------------------ UV della luce
A = os.environ.get('RIS', '')
RIS = {'arredo': (2048, 2048), 'pareti': (2048, 2048), 'pedane': (1024, 1024)}
gruppi = {}
for o in objs.values():
    if o.get('gruppo') in ('led', 'libero', 'ombra'): continue
    gruppi.setdefault(o['gruppo'], []).append(o)
for o in objs.values():
    me = o.data
    if o.get('gruppo') == 'led': continue
    if 'UVMap' not in me.uv_layers:
        uv0 = me.uv_layers.new(name='UVMap')
        for poly in me.polygons:
            n = poly.normal; ax = max(range(3), key=lambda i: abs(n[i]))
            for li in poly.loop_indices:
                v = me.vertices[me.loops[li].vertex_index].co
                uv0.data[li].uv = (v.x, v.y) if ax == 2 else ((v.y, v.z) if ax == 0 else (v.x, v.z))
    if 'lm' not in me.uv_layers: me.uv_layers.new(name='lm')
pav = objs['pavimento']; vx = [v.co.x for v in pav.data.vertices]; vy = [v.co.y for v in pav.data.vertices]
lx, ly = max(vx) - min(vx), max(vy) - min(vy)
RIS['pavimento'] = (2048, int(round(2048 * ly / lx / 16)) * 16) if ly < lx else (int(round(2048 * lx / ly / 16)) * 16, 2048)
for g, lista in gruppi.items():
    if g == 'pavimento':
        me = lista[0].data; uv = me.uv_layers['lm']
        for poly in me.polygons:
            for li in poly.loop_indices:
                v = me.vertices[me.loops[li].vertex_index].co
                uv.data[li].uv = (0.004 + 0.992 * (v.x - min(vx)) / lx, 0.004 + 0.992 * (v.y - min(vy)) / ly)
        continue
    bpy.ops.object.select_all(action='DESELECT')
    for o in lista: o.select_set(True); o.data.uv_layers.active = o.data.uv_layers['lm']
    bpy.context.view_layer.objects.active = lista[0]
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.pack_islands(margin=0.003, rotate=True)
    bpy.ops.object.mode_set(mode='OBJECT')
for o in objs.values():
    if 'UVMap' in o.data.uv_layers: o.data.uv_layers['UVMap'].active_render = True

# ------------------------------------------------------------------ cottura
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 1; sc.cycles.transmission_bounces = 2
sc.render.bake.margin = 6; sc.render.bake.margin_type = 'EXTEND'
sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
for g, lista in gruppi.items():
    W, H = RIS[g]
    img = bpy.data.images.new('lm_' + g, W, H, float_buffer=True, alpha=False)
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
    print('CUOCIO', g, W, H, flush=True)
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=6, use_clear=True)
    a = np.empty(W * H * 4, dtype=np.float32); img.pixels.foreach_get(a)
    np.save(os.path.join(OUT, f'{SALA}_lm_{g}.npy'), a.reshape(H, W, 4)[:, :, :3])
    print('FATTO', g, float(np.percentile(a.reshape(-1, 4)[:, 0], 99)), flush=True)
    # i materiali tornano quelli veri (servono all'esportazione dell'arredo)
    for o in lista:
        for sl in o.material_slots:
            base = bpy.data.materials.get(sl.material.get('originale', ''))
            if base: sl.material = base

# ------------------------------------------------------------------ esporta: la sala (nomi come prima) e l'arredo a parte
bpy.ops.object.select_all(action='DESELECT')
for o in objs.values():
    if o.get('gruppo') not in ('arredo', 'libero', 'ombra'): o.select_set(True)
for o in objs.values():
    if o.select_get() and 'UVMap' in o.data.uv_layers: o.data.uv_layers.active = o.data.uv_layers['UVMap']
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, f'{SALA}_sala_grezza.glb'), export_format='GLB', use_selection=True, export_materials='NONE',
                          export_texcoords=True, export_normals=True, export_yup=True, export_apply=True)
print('ESPORTATO', flush=True)
bpy.ops.object.select_all(action='DESELECT')
for o in objs.values():
    if o.get('gruppo') in ('arredo', 'libero'): o.select_set(True); o.data.uv_layers.active = o.data.uv_layers['UVMap']
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, f'{SALA}_arredo_grezzo.glb'), export_format='GLB', use_selection=True, export_materials='EXPORT',
                          export_texcoords=True, export_normals=True, export_yup=True, export_apply=True, export_image_format='WEBP')
print('ESPORTATO ARREDO', flush=True)
