# Versione 2 della costruzione delle sale (Lotus v2, Pionieri v2): come lib.py, più l'ARREDO cotto con la luce della sala.
# L'arredo (oggetti di Blender e modelli Poly Haven CC0) fa ombra su pavimento e pareti durante la cottura, e viene cotto a sua volta
# in un atlante per sala (2048 px). Nomi dei materiali come nella Williams v4: A_ cotto, T_ cotto con un disegno fatto dal sito,
# L_ libero (luce dai riflessi), V_ vetro, S_ schermo. Esporta arredo_L<n>.glb con i materiali e i cerchi-ostacolo per chi cammina.
import bpy, bmesh, math, json, os, time, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from lib import mesh_da_quads, prepara_scena, aggiungi_luci, uv_lightmap, cuoci, denoise, esporta_livello, hexcol


def uv_metri(o):
    """UV 0 in metri (proiezione sull'asse principale della faccia) per gli oggetti fatti a mano."""
    me = o.data
    uv0 = me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        n = poly.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            uv0.data[li].uv = (v.x, v.y) if ax == 2 else ((v.y, v.z) if ax == 0 else (v.x, v.z))


def uv_atlante(oggetti, margine):
    """mappa di luce condivisa: tutti gli oggetti cotti di una sala in un solo atlante."""
    for o in oggetti:
        if 'lm' not in o.data.uv_layers: o.data.uv_layers.new(name='lm')
        o.data.uv_layers.active = o.data.uv_layers['lm']
    bpy.ops.object.select_all(action='DESELECT')
    for o in oggetti: o.select_set(True)
    bpy.context.view_layer.objects.active = oggetti[0]
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=margine, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.pack_islands(margin=margine, rotate=True)
    bpy.ops.object.mode_set(mode='OBJECT')
    for o in oggetti: o.select_set(False)


def cuoci_gruppo(oggetti, W, H):
    img = bpy.data.images.new('lm_arredo', W, H, float_buffer=True, alpha=False)
    copie = {}
    for o in oggetti:
        for sl in o.material_slots:
            m0 = sl.material
            if m0.name not in copie:
                m = m0.copy(); m['originale'] = m0.name; copie[m0.name] = m
                n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = img
                uvn = m.node_tree.nodes.new('ShaderNodeUVMap'); uvn.uv_map = 'lm'; m.node_tree.links.new(uvn.outputs['UV'], n.inputs['Vector'])
                for x in m.node_tree.nodes: x.select = False
                n.select = True; m.node_tree.nodes.active = n
            sl.material = copie[m0.name]
        o.data.uv_layers.active = o.data.uv_layers['lm']
    bpy.ops.object.select_all(action='DESELECT')
    for o in oggetti: o.select_set(True)
    bpy.context.view_layer.objects.active = oggetti[0]
    t0 = time.time()
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=6, margin_type='EXTEND', use_clear=True)
    print('  cotto arredo', len(oggetti), 'oggetti', W, H, '%.0f s' % (time.time() - t0), flush=True)
    a = np.empty(W * H * 4, dtype=np.float32); img.pixels.foreach_get(a)
    # i materiali tornano quelli veri (il glb dell'arredo li porta con sé)
    for o in oggetti:
        for sl in o.material_slots:
            orig = sl.material.get('originale')
            if orig and bpy.data.materials.get(orig): sl.material = bpy.data.materials[orig]
        o.select_set(False)
    return a.reshape(H, W, 4)[:, :, :3]


def esporta_arredo(oggetti, file_glb):
    bpy.ops.object.select_all(action='DESELECT')
    for o in oggetti:
        o.select_set(True)
        o.data.uv_layers.active = o.data.uv_layers['UVMap']
        o.data.uv_layers['UVMap'].active_render = True
    bpy.context.view_layer.objects.active = oggetti[0]
    bpy.ops.export_scene.gltf(filepath=file_glb, export_format='GLB', use_selection=True, export_materials='EXPORT',
                              export_texcoords=True, export_normals=True, export_yup=True, export_apply=True, export_image_format='WEBP')
    for o in oggetti: o.select_set(False)


def costruisci_e_cuoci2(sala, out, dims, campioni=128, cielo=(0.55, 0.65, 0.8), forza_cielo=1.0, sole=None, solo=None, arredo=None, dim_arredo=(2048, 2048)):
    """come costruisci_e_cuoci, più l'arredo: arredo() costruisce i pezzi nella scena e restituisce ({'L0': [oggetti]}, {'L0': [[x, z, r], ...]})."""
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    prepara_scena(campioni, cielo, forza_cielo, sole)
    s = bpy.context.scene
    s.render.threads_mode = 'FIXED'; s.render.threads = 2
    s.cycles.glossy_bounces = 1
    COTTI = ('pavimento', 'pareti', 'soffitto', 'pedane')
    per_ob = {}
    for g, qs in sala.quads.items():
        L, base = g.split('/')[:2]
        per_ob.setdefault((L, base), []).append((g, qs, sala.colori[g]))
    oggetti = {}
    for (L, base), parti in per_ob.items():
        me = bpy.data.meshes.new(base + '_' + L); bm = bmesh.new(); uv0 = bm.loops.layers.uv.new('uv0')
        mats = []
        for g, qs, col in parti:
            nome_m = base + '_' + L + ('__' + hexcol(col) if base in ('pareti', 'colonne') and col != parti[0][2] else '')
            m = bpy.data.materials.get(nome_m)
            if m is None:
                m = bpy.data.materials.new(nome_m); m.use_nodes = True
                b = m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = 0.85
            if m.name not in [x.name for x in mats]: mats.append(m)
            mi = [x.name for x in mats].index(m.name)
            for p, uv in qs:
                vs = [bm.verts.new(T2B(*q)) for q in p]
                try: f = bm.faces.new(vs)
                except ValueError: continue
                f.material_index = mi
                for l, t in zip(f.loops, uv): l[uv0].uv = t
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0003)
        bm.to_mesh(me); bm.free()
        for m in mats: me.materials.append(m)
        ob = bpy.data.objects.new(base + '_' + L, me); bpy.context.scene.collection.objects.link(ob)
        oggetti[(L, base)] = ob
    aggiungi_luci(sala)
    # ---- l'arredo (prima della cottura delle sale: le sue ombre finiscono su pavimento e pareti)
    pezzi, ost = ({}, {})
    if arredo:
        pezzi, ost = arredo()
        json.dump(ost, open(os.path.join(out, 'ostacoli.json'), 'w'))
        for L, lista in pezzi.items():
            for o in lista:
                if 'UVMap' not in o.data.uv_layers:
                    if o.data.uv_layers: o.data.uv_layers[0].name = 'UVMap'
                    else: uv_metri(o)
    # ---- cottura delle sale
    for (L, base), ob in sorted(oggetti.items()):
        if base not in COTTI: continue
        W, H = dims.get(L + '/' + base, dims[base])
        fuv = os.path.join(out, 'uv_%s_%s.npy' % (L, base))
        if os.path.exists(fuv):
            ob.data.uv_layers.new(name='lm'); uvs = np.load(fuv)
            if len(uvs) == len(ob.data.loops) * 2: ob.data.uv_layers['lm'].data.foreach_set('uv', uvs.ravel())
            else: print('UV diverse, rifaccio', L, base); ob.data.uv_layers.remove(ob.data.uv_layers['lm']); uv_lightmap(ob, margine=3.0 / max(W, H))
        else:
            uv_lightmap(ob, margine=3.0 / max(W, H))
            uvs = np.zeros(len(ob.data.loops) * 2, np.float32); ob.data.uv_layers['lm'].data.foreach_get('uv', uvs); np.save(fuv, uvs)
        if solo and L not in solo: continue
        f = os.path.join(out, 'grezzo_%s_%s.npy' % (L, base))
        if os.path.exists(f.replace('grezzo_', 'pulito_')): print('già cotto', L, base, flush=True); continue
        px = cuoci(ob, W, H, f)
        np.save(f.replace('grezzo_', 'pulito_'), denoise(px))
    # ---- cottura dell'arredo (un atlante per sala) ed esportazione
    for L, lista in sorted(pezzi.items()):
        cotti = [o for o in lista if o.active_material and o.active_material.name.startswith(('A_', 'T_'))]
        if not cotti: continue
        W, H = dim_arredo
        fuv = os.path.join(out, 'uv_%s_arredo.npz' % L)
        if os.path.exists(fuv):
            d = np.load(fuv)
            for i, o in enumerate(cotti):
                if 'lm' not in o.data.uv_layers: o.data.uv_layers.new(name='lm')
                o.data.uv_layers['lm'].data.foreach_set('uv', d['o%d' % i].ravel())
        else:
            uv_atlante(cotti, 3.0 / max(W, H))
            d = {}
            for i, o in enumerate(cotti):
                a = np.zeros(len(o.data.loops) * 2, np.float32); o.data.uv_layers['lm'].data.foreach_get('uv', a); d['o%d' % i] = a
            np.savez(fuv, **d)
        for o in lista:
            if 'lm' not in o.data.uv_layers: o.data.uv_layers.new(name='lm')
        f = os.path.join(out, 'pulito_%s_arredo.npy' % L)
        if not (solo and L not in solo) and not os.path.exists(f):
            px = cuoci_gruppo(cotti, W, H)
            np.save(f.replace('pulito_', 'grezzo_'), px)
            np.save(f, denoise(px))
        esporta_arredo(lista, os.path.join(out, 'arredo_%s.glb' % L))
    # ---- esportazione delle sale (un glb per livello, pareti colorate separate)
    livelli = sorted(set(L for L, _ in oggetti))
    for L in livelli:
        obs = []
        for (LL, base), ob in oggetti.items():
            if LL != L: continue
            if len(ob.data.materials) > 1:
                bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
                bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='MATERIAL'); bpy.ops.object.mode_set(mode='OBJECT')
                for o in bpy.context.selected_objects:
                    o.name = o.data.materials[0].name; o.data.name = o.name; obs.append(o)
            else: obs.append(ob)
        esporta_livello(obs, os.path.join(out, 'sala_%s.glb' % L))
