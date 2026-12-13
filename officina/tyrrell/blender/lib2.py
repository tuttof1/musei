# Cottura «salto di qualità» per i musei a sale (Brabham v2, Tyrrell v2): come lib.py, più
# - arredo costruito in Blender (pezzi dell'officina Williams + modelli Poly Haven CC0), cotto con la luce della sala ed esportato a parte con i materiali;
# - 128 campioni, mappe da 2048 px, pulizia OpenImageDenoise (filtro RTLightmap);
# - elenco delle luci salvato per i panorami della «Vista HD».
import bpy, bmesh, math, json, os, time, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import lib


def uv_metri(o):
    """UV 0 in metri (proiezione sul piano principale della faccia) per i pezzi fatti a mano senza UV."""
    me = o.data
    uv0 = me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        n = poly.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            uv0.data[li].uv = (v.x, v.y) if ax == 2 else ((v.y, v.z) if ax == 0 else (v.x, v.z))


def uv_lm_gruppo(lista, margine):
    bpy.ops.object.select_all(action='DESELECT')
    for o in lista:
        if 'lm' not in o.data.uv_layers: o.data.uv_layers.new(name='lm')
        o.data.uv_layers.active = o.data.uv_layers['lm']; o.select_set(True)
    bpy.context.view_layer.objects.active = lista[0]
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=margine, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.pack_islands(rotate=True, margin=margine)
    bpy.ops.object.mode_set(mode='OBJECT')
    for o in lista: o.data.uv_layers['UVMap'].active_render = True


def cuoci_gruppo(lista, W, H, file_npy):
    img = bpy.data.images.new('lm_arredo', W, H, float_buffer=True)
    nodi = []
    for o in lista:
        for sl in o.material_slots:
            m = sl.material
            if m is None or not m.use_nodes: continue
            nt = m.node_tree
            for n in nt.nodes: n.select = False
            t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; t.select = True; nt.nodes.active = t
            nodi.append((nt, t))
        o.data.uv_layers.active = o.data.uv_layers['lm']
    bpy.ops.object.select_all(action='DESELECT')
    for o in lista: o.select_set(True)
    bpy.context.view_layer.objects.active = lista[0]
    t0 = time.time()
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=6, margin_type='EXTEND', uv_layer='lm', use_clear=True)
    print('  cotto arredo', len(lista), 'pezzi', W, H, '%.0f s' % (time.time() - t0), flush=True)
    px = np.array(img.pixels[:], dtype=np.float32).reshape(H, W, 4)[:, :, :3]
    np.save(file_npy, px)
    for nt, t in nodi:
        if t.name in nt.nodes: nt.nodes.remove(t)
    for o in lista: o.data.uv_layers.active = o.data.uv_layers['UVMap']
    return px


def costruisci_e_cuoci2(sala, out, dims, campioni, cielo, forza_cielo, sole, arredo_cb, solo=None, campioni_arredo=None):
    """come lib.costruisci_e_cuoci; arredo_cb() costruisce l'arredo (oggetti con o['livello'] = 'L0'...) e restituisce gli ostacoli per livello."""
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    prepara_scena(campioni, cielo, forza_cielo, sole)
    s = bpy.context.scene
    s.cycles.glossy_bounces = 1; s.render.threads_mode = 'FIXED'; s.render.threads = 2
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
    # ---------------- arredo (fa ombra sulla sala e si cuoce con la sua luce)
    pezzi, ostacoli = arredo_cb()
    for o in pezzi:
        if o.get('uv_fatte') and o.data.uv_layers: o.data.uv_layers[0].name = 'UVMap'; continue
        while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
        uv_metri(o)
    # ---------------- cottura della sala
    for (L, base), ob in sorted(oggetti.items()):
        if base not in COTTI: continue
        W, H = dims.get(L + '/' + base, dims[base])
        fuv = os.path.join(out, 'uv_%s_%s.npy' % (L, base))
        if os.path.exists(fuv):
            ob.data.uv_layers.new(name='lm'); uvs = np.load(fuv)
            if uvs.size == len(ob.data.loops) * 2: ob.data.uv_layers['lm'].data.foreach_set('uv', uvs.ravel())
            else: ob.data.uv_layers.remove(ob.data.uv_layers['lm']); lib.uv_lightmap(ob, margine=3.0 / max(W, H))
        else:
            lib.uv_lightmap(ob, margine=3.0 / max(W, H))
            uvs = np.zeros(len(ob.data.loops) * 2, np.float32); ob.data.uv_layers['lm'].data.foreach_get('uv', uvs); np.save(fuv, uvs)
        if solo and L not in solo: continue
        f = os.path.join(out, 'grezzo_%s_%s.npy' % (L, base))
        if os.path.exists(f.replace('grezzo_', 'pulito_')): print('già cotto', L, base, flush=True); continue
        px = lib.cuoci(ob, W, H, f)
        np.save(f.replace('grezzo_', 'pulito_'), lib.denoise(px))
    # ---------------- cottura e esportazione dell'arredo, per sala
    livelli = sorted(set(L for L, _ in oggetti))
    for L in livelli:
        mie = [o for o in pezzi if o.get('livello') == L]
        cotti = [o for o in mie if any(sl.material and sl.material.name.startswith(('A_', 'T_')) for sl in o.material_slots)]
        if cotti:
            W, H = dims['arredo']
            uv_lm_gruppo(cotti, 3.0 / max(W, H))
            f = os.path.join(out, 'grezzo_%s_arredo.npy' % L)
            if not os.path.exists(f.replace('grezzo_', 'pulito_')) and not (solo and L not in solo):
                bpy.context.scene.cycles.samples = campioni_arredo or campioni
                px = cuoci_gruppo(cotti, W, H, f)
                bpy.context.scene.cycles.samples = campioni
                np.save(f.replace('grezzo_', 'pulito_'), lib.denoise(px))
        for o in mie:
            if 'lm' not in o.data.uv_layers: o.data.uv_layers.new(name='lm')   # i pezzi liberi: seconda UV vuota (il sito non la usa)
        bpy.ops.object.select_all(action='DESELECT')
        for o in mie: o.select_set(True); o.data.uv_layers.active = o.data.uv_layers['UVMap']
        if mie:
            bpy.context.view_layer.objects.active = mie[0]
            bpy.ops.export_scene.gltf(filepath=os.path.join(out, '%s_arredo.glb' % L), export_format='GLB', use_selection=True, export_materials='EXPORT',
                                      export_texcoords=True, export_normals=True, export_yup=True, export_apply=True, export_image_format='WEBP')
    json.dump(ostacoli, open(os.path.join(out, 'ostacoli.json'), 'w'))
    # ---------------- la sala, senza arredo: un glb per livello (pareti colorate separate per materiale)
    for o in pezzi: o.hide_set(True)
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
        lib.esporta_livello(obs, os.path.join(out, 'sala_%s.glb' % L))
    # ---------------- luci per i panorami
    json.dump({'luci': sala.luci, 'emit': sala.emit, 'cielo': list(cielo), 'forza_cielo': forza_cielo}, open(os.path.join(out, 'luci.json'), 'w'))
