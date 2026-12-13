# Costruisce una sala (o la cupola) in Blender, cuoce la luce (Cycles CPU, 64 campioni) senza vetture
# e salva: <sala>_sala.glb (geometria con due UV: 0 = metri, 1 = mappa di luce) + mappe di luce in .npy (float).
# Uso: python3 sala.py -- pianta.json s1 cartella_uscita [campioni]
import bpy, bmesh, json, math, sys, os
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
P = json.load(open(argv[0])); SALA = argv[1]; OUT = argv[2]; SAMPLES = int(argv[3]) if len(argv) > 3 else 64
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def B(x, y, z): return Vector((x, -z, y))          # three.js (x, y, z) -> Blender

# ------------------------------------------------------------------ materiali (albedo per i rimbalzi della luce)
MAT = {}
def mat(nome, col, emis=None, forza=0.0, rough=0.6):
    if nome in MAT: return MAT[nome]
    m = bpy.data.materials.new(nome); m.use_nodes = True
    bsdf = m.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (*col, 1)
    bsdf.inputs['Roughness'].default_value = rough
    if emis:
        bsdf.inputs['Emission Color'].default_value = (*emis, 1); bsdf.inputs['Emission Strength'].default_value = forza
    MAT[nome] = m; return m

# ------------------------------------------------------------------ costruzione con bmesh: ogni oggetto ha un nome che il sito riconosce
class Ogg:
    def __init__(s, nome, materiale, gruppo):
        s.nome, s.m, s.gruppo, s.bm = nome, materiale, gruppo, bmesh.new()
    def faccia(s, pts, norm=None):
        vs = [s.bm.verts.new(B(*p)) for p in pts]
        f = s.bm.faces.new(vs)
        if norm is not None:
            f.normal_update()
            if f.normal.dot(B(*norm)) < 0: f.normal_flip()
        return f
    def quad_y(s, x0, z0, x1, z1, y0, y1, norm):           # rettangolo verticale tra (x0,z0) e (x1,z1)
        return s.faccia([(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)], norm)
    def scatola(s, cx, cy, cz, w, h, d, rot=0.0, facce=('+x', '-x', '+y', '-y', '+z', '-z')):
        c, sn = math.cos(rot), math.sin(rot)
        def p(dx, dy, dz): return (cx + dx * c + dz * sn, cy + dy, cz - dx * sn + dz * c)
        hw, hh, hd = w / 2, h / 2, d / 2
        F = {'+x': [(hw, -hh, -hd), (hw, -hh, hd), (hw, hh, hd), (hw, hh, -hd)], '-x': [(-hw, -hh, hd), (-hw, -hh, -hd), (-hw, hh, -hd), (-hw, hh, hd)],
             '+y': [(-hw, hh, -hd), (hw, hh, -hd), (hw, hh, hd), (-hw, hh, hd)], '-y': [(-hw, -hh, hd), (hw, -hh, hd), (hw, -hh, -hd), (-hw, -hh, -hd)],
             '+z': [(-hw, -hh, hd), (hw, -hh, hd), (hw, hh, hd), (-hw, hh, hd)], '-z': [(hw, -hh, -hd), (-hw, -hh, -hd), (-hw, hh, -hd), (hw, hh, -hd)]}
        N = {'+x': (c, 0, -sn), '-x': (-c, 0, sn), '+y': (0, 1, 0), '-y': (0, -1, 0), '+z': (sn, 0, c), '-z': (-sn, 0, -c)}
        for k in facce: s.faccia([p(*v) for v in F[k]], N[k])
    def cilindro(s, cx, cz, r, y0, y1, n=64, sopra=True, lato=True):
        top = [(cx + r * math.cos(2 * math.pi * i / n), y1, cz - r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        if sopra: s.faccia(top, (0, 1, 0))
        if lato:
            for i in range(n):
                a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
                p0 = (cx + r * math.cos(a), cz - r * math.sin(a)); p1 = (cx + r * math.cos(b), cz - r * math.sin(b))
                s.quad_y(p0[0], p0[1], p1[0], p1[1], y0, y1, (math.cos((a + b) / 2), 0, -math.sin((a + b) / 2)))
    def fatto(s, contesto=False):
        bmesh.ops.remove_doubles(s.bm, verts=s.bm.verts, dist=0.0005)
        me = bpy.data.meshes.new(s.nome); s.bm.to_mesh(me); s.bm.free()
        o = bpy.data.objects.new(s.nome, me); sc.collection.objects.link(o)
        me.materials.append(s.m)
        o['gruppo'] = s.gruppo; o['contesto'] = contesto
        return o

OGGETTI = []
def nuovo(nome, m, gruppo): g = Ogg(nome, m, gruppo); OGGETTI.append(g); return g

# ------------------------------------------------------------------ WILLIAMS: capannone, una sala (più le vicine come contesto per la luce)
def sala_williams(k, contesto):
    s = P['sale'][k]; XH, HE, HR, LUC, T, FA = P['XH'], P['HE'], P['HR'], P['LUC'], P['T'], P['fascia']
    z0, z1 = s['z0'], s['z1']; VW, VH = P['varco']; sfx = '' if not contesto else '_ctx_' + k
    mPav = mat('pav', (0.42, 0.43, 0.45), rough=0.25); mMuro = mat('muro', (0.85, 0.85, 0.84)); mBlu = mat('blu', (0.035, 0.06, 0.16))
    mPed = mat('ped', (0.55, 0.56, 0.58), rough=0.35); mSoff = mat('soff', (0.82, 0.82, 0.82))
    pav = nuovo('pavimento' + sfx, mPav, 'pavimento'); pav.faccia([(-XH, 0, z0), (XH, 0, z0), (XH, 0, z1), (-XH, 0, z1)], (0, 1, 0))
    par = nuovo('pareti' + sfx, mMuro, 'pareti'); fas = nuovo('fascia' + sfx, mBlu, 'pareti'); col = nuovo('colonne' + sfx, mMuro, 'pareti')
    # muri lunghi: fascia blu fino a FA, poi bianco fino alla gronda
    for lato in (-1, 1):
        x = lato * XH
        fas.quad_y(x, z0, x, z1, 0, FA, (-lato, 0, 0)); par.quad_y(x, z0, x, z1, FA, HE, (-lato, 0, 0))
    # muri di testa: z0 (inizio) e z1 (fine), con il varco al centro (o la porta dell'ascensore nella sala 1)
    def testa(z, verso, buco):
        # verso: normale verso l'interno (+1 = verso +z)
        if buco is None: pezzi = [(-XH, XH, 0, None)]
        else:
            bx0, bx1, bh = buco
            pezzi = [(-XH, bx0, 0, None), (bx1, XH, 0, None), (bx0, bx1, bh, None)]
        for (xa, xb, ya, _) in pezzi:
            for (y0, y1, ogg) in ((ya, FA, fas), (max(ya, FA), HE, par)):
                if y1 > y0 + 1e-3: ogg.quad_y(xa, z, xb, z, max(y0, ya), y1, (0, 0, verso))
        # timpano sopra la gronda (fino alla falda), con il buco del lucernario al centro
        for lato in (-1, 1):
            par.faccia([(lato * XH, HE, z), (lato * LUC, HR, z), (lato * LUC, HE, z)][::1], (0, 0, verso))
            par.faccia([(lato * LUC, HE, z), (lato * LUC, HR, z), (0, HR, z), (0, HE, z)], (0, 0, verso))
        if buco is not None:   # spessore del muro nel varco (spalle e intradosso)
            bx0, bx1, bh = buco; zz = z - verso * T
            par.quad_y(bx0, z, bx0, zz, 0, bh, (1, 0, 0)); par.quad_y(bx1, z, bx1, zz, 0, bh, (-1, 0, 0))
            par.faccia([(bx0, bh, z), (bx1, bh, z), (bx1, bh, zz), (bx0, bh, zz)], (0, -1, 0))
    asc = P['ascensore']
    if k == 's1': testa(z0, -1, (asc['x'] - asc['porta'][0] / 2, asc['x'] + asc['porta'][0] / 2, asc['porta'][1]))
    else: testa(z0, -1, (-VW / 2, VW / 2, VH))
    testa(z1, 1, None if k == 's3' else (-VW / 2, VW / 2, VH))
    # lesene bianche a tutta altezza
    for (x, z) in P['colonne']:
        if z1 < z < z0: col.scatola(x - math.copysign(0.2, x) * 0 , HE / 2, z, 0.42, HE, 0.7, facce=('+x', '-x', '+z', '-z'))
    # soffitto: due falde dalla gronda al lucernario (aperto al cielo per la cottura)
    so = nuovo('soffitto' + sfx, mSoff, 'soffitto')
    for lato in (-1, 1):
        so.faccia([(lato * XH, HE, z0), (lato * LUC, HR, z0), (lato * LUC, HR, z1), (lato * XH, HE, z1)], (0, -1, 0))
    # pedane e leggii
    pe = nuovo('pedana' + sfx, mPed, 'pedane'); le = nuovo('leggio' + sfx, mMuro, 'pareti')
    for nome, p in P['posti'].items():
        if p['salone'] != k: continue
        pe.cilindro(p['x'], p['z'], p['r'], 0, p['h'], n=72)
        lx, lz, r = p['leggio']; le.scatola(lx, 0.6, lz, 0.5, 1.2, 0.12, rot=r, facce=('+x', '-x', '+y', '+z', '-z'))
    # solo per la luce (non esportati): capriate, campane delle lampade, la cabina dietro la porta dell'ascensore
    om = nuovo('ombra' + sfx, mMuro, 'ombra')
    for z in P['capriate']:
        if not (z1 < z < z0): continue
        om.scatola(0, HE - 0.15, z, 2 * XH, 0.22, 0.22)
        for lato in (-1, 1):
            # corrente superiore lungo la falda
            L = math.hypot(XH - LUC, HR - HE); a = math.atan2(HR - HE, XH - LUC)
            cx, cy = lato * (XH + LUC) / 2, (HE + HR) / 2 - 0.12
            n = 12
            for i in range(n):
                t0 = i / n; x = lato * (XH - (XH - LUC) * (t0 + 0.5 / n)); y = HE + (HR - HE) * (t0 + 0.5 / n) - 0.12
                om.scatola(x, y, z, (XH - LUC) / n + 0.05, 0.22, 0.22)
            for i in range(1, 6):   # montanti
                x = lato * (XH - (XH - LUC) * i / 6); y = HE + (HR - HE) * i / 6
                om.scatola(x, (HE + y) / 2, z, 0.12, y - HE, 0.12)
    for (x, z) in P['lampade']:
        if z1 < z < z0:
            om.cilindro(x, z, 0.35, 5.6, 6.05, n=16); om.cilindro(x, z, 0.02, 6.05, HE - 0.2, n=6, sopra=False)
    if k == 's1':
        om.scatola(asc['x'], 1.3, z0 + 1.6, 2.4, 2.8, 2.6)
    return so

def luci_williams(ks):
    for k in ks:
        s = P['sale'][k]
        for (x, z) in P['lampade']:
            if s['z1'] < z < s['z0']:
                d = bpy.data.lights.new('l', 'SPOT'); d.energy = 700; d.spot_size = math.radians(115); d.spot_blend = 0.7
                d.shadow_soft_size = 0.3; d.color = (1.0, 0.9, 0.78)
                o = bpy.data.objects.new('l', d); o.location = B(x, 5.55, z); o.rotation_euler = (0, 0, 0); sc.collection.objects.link(o)
                # una luce morbida verso l'alto (la campana illumina un poco il soffitto)
                d2 = bpy.data.lights.new('l2', 'POINT'); d2.energy = 60; d2.shadow_soft_size = 0.4; d2.color = (1.0, 0.92, 0.82)
                o2 = bpy.data.objects.new('l2', d2); o2.location = B(x, 6.2, z); sc.collection.objects.link(o2)
    sole = bpy.data.lights.new('sole', 'SUN'); sole.energy = 3.2; sole.angle = math.radians(6); sole.color = (1.0, 0.95, 0.88)
    o = bpy.data.objects.new('sole', sole); o.rotation_euler = (math.radians(38), math.radians(18), math.radians(25)); sc.collection.objects.link(o)

# ------------------------------------------------------------------ RED BULL: cupola ovale di vetro
def ellisse(phi, d=0.0):
    A, Bb, OZ = P['A'], P['B'], P['OZ']; c, s = math.cos(phi), math.sin(phi)
    x, z = A * c, OZ + Bb * s
    nx, nz = -c / A, -s / Bb; l = math.hypot(nx, nz)
    return x + nx / l * d, z + nz / l * d

def cupola():
    A, Bb, OZ, HW, HD = P['A'], P['B'], P['OZ'], P['HW'], P['HD']
    mPav = mat('pav', (0.78, 0.79, 0.80), rough=0.15); mZoc = mat('zoc', (0.30, 0.31, 0.33)); mPed = mat('ped', (0.86, 0.87, 0.88), rough=0.3)
    pav = nuovo('pavimento', mPav, 'pavimento')
    # pavimento: anelli di quadrilateri (per una mappa di luce uniforme)
    N, R = 160, 12
    for j in range(R):
        f0, f1 = j / R, (j + 1) / R
        for i in range(N):
            a0, a1 = 2 * math.pi * i / N, 2 * math.pi * (i + 1) / N
            P0 = lambda a, f: (A * f * math.cos(a), 0.0, OZ + Bb * f * math.sin(a))
            if j == 0: pav.faccia([P0(a0, f1), P0(a1, f1), (0, 0, OZ)], (0, 1, 0))
            else: pav.faccia([P0(a0, f0), P0(a0, f1), P0(a1, f1), P0(a1, f0)], (0, 1, 0))
    # zoccolo scuro alla base della vetrata (lato interno) e muretto dell'ascensore
    par = nuovo('pareti', mZoc, 'pareti')
    for i in range(N):
        a0, a1 = 2 * math.pi * i / N, 2 * math.pi * (i + 1) / N
        x0, z0 = A * math.cos(a0), OZ + Bb * math.sin(a0); x1, z1 = A * math.cos(a1), OZ + Bb * math.sin(a1)
        if abs(x0) < 3.2 and z0 > 0: continue
        par.quad_y(x0, z0, x1, z1, 0, 0.35, (-math.cos((a0 + a1) / 2), 0, -math.sin((a0 + a1) / 2)))
    asc = P['ascensore']; mBianco = mat('bianco', (0.85, 0.85, 0.85)); mu = nuovo('muro', mBianco, 'pareti')
    bx0, bx1, bh = asc['x'] - 0.6, asc['x'] + 0.6, 2.34
    for (xa, xb, ya) in ((-3.2, bx0, 0), (bx1, 3.2, 0), (bx0, bx1, bh)): mu.quad_y(xa, 18.0, xb, 18.0, ya, 4.2, (0, 0, -1))
    mu.faccia([(-3.2, 4.2, 18.0), (3.2, 4.2, 18.0), (3.2, 4.2, 18.6), (-3.2, 4.2, 18.6)], (0, 1, 0))
    # pedane: rettangoli smussati lungo la vetrata, isole tonde al centro
    pe = nuovo('pedana', mPed, 'pedane'); le = nuovo('leggio', mBianco, 'pareti')
    COL = {'s1': (0.1, 0.35, 1.0), 's2': (1.0, 0.08, 0.06), 's3': (1.0, 0.72, 0.05)}
    leds = {}
    for nome, p in P['posti'].items():
        if p['forma'] == 'cerchio':
            pe.cilindro(p['x'], p['z'], p['r'], 0, p['h'], n=96)
            g = leds[p['salone']] if p['salone'] in leds else leds.setdefault(p['salone'], nuovo('led_' + p['salone'], mat('led_' + p['salone'], (0, 0, 0), COL[p['salone']], 30.0), 'led'))
            g.cilindro(p['x'], p['z'], p['r'] + 0.02, 0.03, 0.09, n=96, sopra=False)
        else:
            # rettangolo con angoli arrotondati (raggio 0,5)
            w, d, rr, h = p['w'], p['d'], 0.5, p['h']; c, s = math.cos(p['rot']), math.sin(p['rot'])
            pts = []
            for (cx, cz, a0) in ((d / 2 - rr, w / 2 - rr, 0), (-d / 2 + rr, w / 2 - rr, 90), (-d / 2 + rr, -w / 2 + rr, 180), (d / 2 - rr, -w / 2 + rr, 270)):
                for k in range(7):
                    a = math.radians(a0 + 90 * k / 6); pts.append((cx + rr * math.cos(a), cz + rr * math.sin(a)))
            W = [(p['x'] + lx * c + lz * s, p['z'] - lx * s + lz * c) for (lx, lz) in pts]
            pe.faccia([(x, h, z) for (x, z) in W], (0, 1, 0))
            g = leds[p['salone']] if p['salone'] in leds else leds.setdefault(p['salone'], nuovo('led_' + p['salone'], mat('led_' + p['salone'], (0, 0, 0), COL[p['salone']], 30.0), 'led'))
            for i in range(len(W)):
                (xa, za), (xb, zb) = W[i], W[(i + 1) % len(W)]
                nx, nz = (zb - za), -(xb - xa); l = math.hypot(nx, nz) or 1
                pe.quad_y(xa, za, xb, zb, 0, h, (-nx / l, 0, -nz / l))
                g.quad_y(xa + (-nx / l) * 0.02, za + (-nz / l) * 0.02, xb + (-nx / l) * 0.02, zb + (-nz / l) * 0.02, 0.03, 0.09, (-nx / l, 0, -nz / l))
        lx, lz, r = p['leggio']; le.scatola(lx, 0.6, lz, 0.5, 1.2, 0.12, rot=r, facce=('+x', '-x', '+y', '+z', '-z'))
    # strisce di luce colorata sul pavimento
    for st in P['strisce']:
        col = {'blu': COL['s1'], 'rossa': COL['s2'], 'gialla': COL['s3']}[st['colore']]
        g = nuovo('striscia_' + st['colore'], mat('str_' + st['colore'], (0, 0, 0), col, 18.0), 'led')
        (xa, za), (xb, zb) = st['da'], st['a']; dx, dz = xb - xa, zb - za; l = math.hypot(dx, dz); nx, nz = -dz / l * 0.06, dx / l * 0.06
        g.faccia([(xa - nx, 0.004, za - nz), (xa + nx, 0.004, za + nz), (xb + nx, 0.004, zb + nz), (xb - nx, 0.004, zb - nz)], (0, 1, 0))
    # struttura della cupola (solo per le ombre): montanti verticali e costole fino in cima, anelli orizzontali
    om = nuovo('ombra', mat('acciaio', (0.5, 0.5, 0.52)), 'ombra')
    def punto_cupola(a, t):   # t: 0 = base, 1 = cima; sopra la vetrata un quarto di ellissoide
        if t <= 0: return (A * math.cos(a), 0, OZ + Bb * math.sin(a))
        u = t * math.pi / 2; f = math.cos(u)
        return (A * f * math.cos(a), HW + (HD - HW) * math.sin(u), OZ + Bb * f * math.sin(a))
    NC = P['costole']
    for i in range(NC):
        a = 2 * math.pi * i / NC
        x, _, z = punto_cupola(a, 0); om.scatola(x, HW / 2, z, 0.18, HW, 0.18, rot=-a)
        prev = punto_cupola(a, 0.0); prev = (prev[0], HW, prev[2])
        for j in range(1, 13):
            q = punto_cupola(a, j / 12); m = [(prev[k] + q[k]) / 2 for k in range(3)]
            L = math.dist(prev, q);
            om.scatola(m[0], m[1], m[2], 0.2, 0.2, 0.2) if L < 0.01 else None
            # segmento: piccole scatole lungo il tratto
            for t in np.linspace(0, 1, max(2, int(L / 0.45))):
                pt = [prev[k] + (q[k] - prev[k]) * t for k in range(3)]; om.scatola(pt[0], pt[1], pt[2], 0.16, 0.16, 0.16)
            prev = q
    for y in P['anelli']:
        t = 0 if y <= HW else math.asin(min(1, (y - HW) / (HD - HW))) / (math.pi / 2)
        for i in range(240):
            a = 2 * math.pi * i / 240; x, yy, z = punto_cupola(a, t); om.scatola(x, max(y, yy), z, 0.16, 0.16, 0.16)
    om.scatola(asc['x'], 1.3, 19.6, 2.4, 2.8, 2.6)
    # la parete continua di pannelli e schermi (solo per le ombre: il disegno è nel sito)
    for sc_ in P['schermi'].values():
        cx, cz = (sc_['x0'] + sc_['x1']) / 2, (sc_['z0'] + sc_['z1']) / 2; L = math.hypot(sc_['x1'] - sc_['x0'], sc_['z1'] - sc_['z0'])
        rot = math.atan2(sc_['n'][0], sc_['n'][1])
        om.scatola(cx - sc_['n'][0] * 0.16, (sc_['y0'] + sc_['y1']) / 2, cz - sc_['n'][1] * 0.16, L, sc_['y1'] - sc_['y0'] + 0.16, 0.3, rot=rot)
    # luce: cielo e sole
    sole = bpy.data.lights.new('sole', 'SUN'); sole.energy = 3.6; sole.angle = math.radians(3); sole.color = (1.0, 0.96, 0.9)
    o = bpy.data.objects.new('sole', sole); o.rotation_euler = (math.radians(42), math.radians(-14), math.radians(-35)); sc.collection.objects.link(o)

# ------------------------------------------------------------------ mondo (cielo)
w = bpy.data.worlds.new('cielo'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes.get('Background'); bg.inputs['Color'].default_value = (0.55, 0.70, 0.95, 1); bg.inputs['Strength'].default_value = 1.15

if P['tipo'] == 'capannone':
    altre = [k for k in P['sale'] if k != SALA]
    for k in P['sale']: sala_williams(k, k != SALA)
    luci_williams(list(P['sale']))
else:
    cupola()

objs = {g.nome: g.fatto(contesto=('_ctx_' in g.nome)) for g in OGGETTI}
ARREDO = os.environ.get('ARREDO') == '1'
if ARREDO:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    if P['tipo'] == 'capannone': import arredo_williams as AW
    else: import arredo_redbull as AW
    pezzi, ost = AW.costruisci_arredo(P, SALA)
    for i, o in enumerate(pezzi): objs[f'{o.name}#{i}'] = o
    json.dump(ost, open(os.path.join(OUT, f'{SALA}_ostacoli.json'), 'w'))

# ------------------------------------------------------------------ UV: 0 = metri (per la trama del pavimento), 1 = mappa di luce (per gruppo)
RIS = {'arredo': (2048, 2048), 'pavimento': (2048, 1316) if P['tipo'] == 'cupola' else ((2048, 2048) if os.environ.get('ALTA') == '1' else (1024, 1024)), 'pareti': (1024, 1024), 'pedane': (1024, 1024) if P['tipo'] == 'cupola' else (512, 512), 'soffitto': (512, 512)}
gruppi = {}
for o in objs.values():
    if o['contesto'] or o['gruppo'] in ('ombra', 'led', 'libero'): continue
    gruppi.setdefault(o['gruppo'], []).append(o)
for o in objs.values():
    me = o.data
    if o.get('uv_fatte'):
        if 'lm' not in me.uv_layers: me.uv_layers.new(name='lm')
        continue
    uv0 = me.uv_layers.new(name='UVMap'); uv1 = me.uv_layers.new(name='lm')
    for poly in me.polygons:
        n = poly.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            # metri, proiezione sul piano principale della faccia (pavimento: x, -z del sito; pareti: lungo il muro e in altezza)
            uv0.data[li].uv = (v.x, v.y) if ax == 2 else ((v.y, v.z) if ax == 0 else (v.x, v.z))
for g, lista in gruppi.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in lista: o.select_set(True)
    bpy.context.view_layer.objects.active = lista[0]
    for o in lista: o.data.uv_layers.active = o.data.uv_layers['lm']
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    if g == 'pavimento' and P['tipo'] == 'capannone':
        bpy.ops.object.mode_set(mode='OBJECT')
        me = lista[0].data; uv = me.uv_layers['lm']
        xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]
        for poly in me.polygons:
            for li in poly.loop_indices:
                v = me.vertices[me.loops[li].vertex_index].co
                uv.data[li].uv = (0.004 + 0.992 * (v.x - min(xs)) / (max(xs) - min(xs)), 0.004 + 0.992 * (v.y - min(ys)) / (max(ys) - min(ys)))
    elif g == 'pavimento':
        bpy.ops.object.mode_set(mode='OBJECT')
        me = lista[0].data; uv = me.uv_layers['lm']; A, Bb, OZ = P['A'], P['B'], P['OZ']
        for poly in me.polygons:
            for li in poly.loop_indices:
                v = me.vertices[me.loops[li].vertex_index].co     # Blender: x, y = -z
                uv.data[li].uv = (0.003 + 0.994 * (v.x + A) / (2 * A), 0.003 + 0.994 * ((-v.y) - (OZ - Bb)) / (2 * Bb))
    else:
        bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.006, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
        bpy.ops.uv.pack_islands(margin=0.004, rotate=True)
        bpy.ops.object.mode_set(mode='OBJECT')
    for o in lista: o.data.uv_layers['UVMap'].active_render = True

# ------------------------------------------------------------------ cottura
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 1; sc.cycles.transmission_bounces = 0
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

# ------------------------------------------------------------------ esporta la geometria (solo la sala, senza ombre e contesto)
bpy.ops.object.select_all(action='DESELECT')
for o in objs.values():
    if not o['contesto'] and o['gruppo'] not in ('ombra', 'arredo', 'libero'): o.select_set(True)
    for l in o.data.uv_layers: pass
for o in objs.values():
    if o.select_get(): o.data.uv_layers.active = o.data.uv_layers['UVMap']
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, f'{SALA}_sala_grezza.glb'), export_format='GLB', use_selection=True, export_materials='NONE',
                          export_texcoords=True, export_normals=True, export_yup=True, export_apply=True)
print('ESPORTATO', flush=True)
if ARREDO:
    # l'arredo a parte, con i materiali (i nomi dicono al sito come trattarli); i materiali copiati per la cottura tornano al nome vero
    for o in objs.values():
        if o['gruppo'] in ('arredo', 'libero'):
            for sl in o.material_slots:
                m = sl.material
                if m.get('originale') and m.get('originale') != m.name:
                    base = bpy.data.materials.get(m['originale'])
                    if base: sl.material = base
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs.values():
        if o['gruppo'] in ('arredo', 'libero'): o.select_set(True); o.data.uv_layers.active = o.data.uv_layers['UVMap'] if 'UVMap' in o.data.uv_layers else o.data.uv_layers[0]
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, f'{SALA}_arredo_grezzo.glb'), export_format='GLB', use_selection=True, export_materials='EXPORT',
                              export_texcoords=True, export_normals=True, export_yup=True, export_apply=True, export_image_format='WEBP')
    print('ESPORTATO ARREDO', flush=True)
