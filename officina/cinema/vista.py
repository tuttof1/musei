# Foto di controllo dal file .blend (Cycles): python3 vista.py -- file.blend stato x y z yaw pitch fov uscita.png [campioni] [L A] [pano]
import bpy, sys, math, os
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0]); sc = bpy.context.scene
st = a[1]; x, y, z, yaw, pitch, fov = map(float, a[2:8]); out = a[8]
S = int(a[9]) if len(a) > 9 else 32; L, A = (int(a[10]), int(a[11])) if len(a) > 11 else (960, 540)
pano = len(a) > 12 and a[12] == 'pano'
for o in sc.objects:
    if o.type == 'LIGHT': o.hide_render = not (o.get('scena') == st or (st.startswith('sala') and False))
acc = st != 'sala_proiezione'
for m in bpy.data.materials:
    b = m.get('originale', m.name)
    if not m.node_tree or 'Principled BSDF' not in m.node_tree.nodes: continue
    p = m.node_tree.nodes['Principled BSDF']
    for n in [n for n in m.node_tree.nodes if n.name.startswith('BAKE')]: m.node_tree.nodes.remove(n)
    if b == 'globo': p.inputs['Emission Strength'].default_value = 12.0 if acc else 0.0
    if b == 'luceSoff': p.inputs['Emission Strength'].default_value = 8.0 if acc else 0.0
    if b == 'schermo': p.inputs['Emission Strength'].default_value = 0.0 if acc else 3.0; p.inputs['Emission Color'].default_value = (0.92, 0.95, 1, 1)
if 'tenda_chiusa' in sc.objects: sc.objects['tenda_chiusa'].hide_render = not acc; sc.objects['tenda_aperta'].hide_render = acc
for o in sc.objects:
    if o.name.startswith('poltrona') and '.' not in o.name: o.hide_render = True
import json
if os.environ.get('DETTAGLI') == '1':
    D = json.load(open(os.path.join(os.path.dirname(a[0]), 'pianta_cinema.json')))
    from PIL import Image, ImageDraw, ImageFont
    def immagine_piano(nome, img_path, w, h, x, y, z, ry, emis=0.0):
        me = bpy.data.meshes.new(nome); hw, hh = w / 2, h / 2
        me.from_pydata([(-hw, 0, -hh), (hw, 0, -hh), (hw, 0, hh), (-hw, 0, hh)], [], [(0, 1, 2, 3)]); me.uv_layers.new(name='UVMap')
        for i, uv in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): me.uv_layers[0].data[i].uv = uv
        o = bpy.data.objects.new(nome, me); sc.collection.objects.link(o)
        # piano verticale rivolto verso +z del sito (= -y di Blender), poi girato di ry
        o.rotation_euler = (0, 0, ry); o.location = (x, -z, y)
        m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
        im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(img_path); nt.links.new(im.outputs['Color'], b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = 0.5
        if emis: nt.links.new(im.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emis
        me.materials.append(m)
        # il piano di Blender guarda verso -y: va bene per ry = 0 (verso +z del sito)
    locs = sorted(__import__('glob').glob('/home/claude/cin/locandine/*.webp'))
    for i, p in enumerate(D['poster']):
        f = f'/tmp/loc_{i % len(locs)}.png'; Image.open(locs[i % len(locs)]).convert('RGB').save(f)
        immagine_piano(f'loc{i}', f, p['w'], p['h'], p['x'], p['y'], p['z'], p['ry'], 0.15)
    fnt = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
    for i, s_ in enumerate(D['insegne'] + [dict(u, testo='USCITA') for u in D['uscite']]):
        W, H = int(s_['w'] * 256), int(s_['h'] * 256); im = Image.new('RGB', (W, H), '#0c6b2e' if s_['testo'] == 'USCITA' else '#2a1208'); d = ImageDraw.Draw(im)
        F = ImageFont.truetype(fnt, int(H * 0.7)); tw = d.textlength(s_['testo'], font=F); d.text(((W - tw) / 2, H * 0.12), s_['testo'], font=F, fill='#eafff0' if s_['testo'] == 'USCITA' else '#e8c068')
        f = f'/tmp/ins_{i}.png'; im.save(f); immagine_piano(f'ins{i}', f, s_['w'], s_['h'], s_['x'], s_['y'], s_['z'], s_['ry'], 1.5)
    bpy.ops.import_scene.gltf(filepath='/home/claude/cin/ph/pianta/potted_plant_02.gltf')
    imp = [o for o in bpy.context.selected_objects]
    foglie = [o for o in imp if o.type == 'MESH' and ('leaves' in o.name or o.name.startswith('low') or any('leaves' in (sl.material.name if sl.material else '') for sl in o.material_slots))]
    for o in imp:
        if o not in foglie and o.type == 'MESH': o.hide_render = True
    for f in foglie:
        bpy.context.view_layer.update(); zs = [ (f.matrix_world @ v.co).z for v in f.data.vertices ]; z0, z1 = min(zs), max(zs)
        sca = 1.45 / (z1 - z0)
        for p in D['piante']:
            c = f.copy(); c.parent = None; sc.collection.objects.link(c); c.matrix_world = f.matrix_world.copy()
            c.scale = c.scale * sca; c.location = (p['x'], -p['z'], p['y'] - z0 * sca); c.rotation_euler[2] += p['x'] * 3.1
        f.hide_render = True
for m in bpy.data.materials:
    if m.node_tree:
        for n in m.node_tree.nodes:
            if n.type == 'TEX_IMAGE' and n.image and 'moquette' in n.image.name:
                for l in n.inputs['Vector'].links:
                    if l.from_node.type == 'MAPPING': l.from_node.inputs['Scale'].default_value = (1 / 0.62, 1 / 0.62, 1)
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
co.location = (x, -z, y)
co.rotation_euler = (math.radians(90) + pitch, 0, math.radians(180) + yaw)   # yaw 0 = guarda verso +z del sito
if pano:
    cam.type = 'PANO'; cam.panorama_type = 'EQUIRECTANGULAR'
else: cam.angle = math.radians(fov)
sc.render.engine = 'CYCLES'; sc.cycles.samples = S; sc.cycles.use_denoising = True; sc.render.resolution_x = L; sc.render.resolution_y = A
sc.render.resolution_percentage = 100; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = float(os.environ.get('ESP', '0'))
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
