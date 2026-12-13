# Arredo delle tre sale del Museo Ferrari (v3): rosso Ferrari e giallo Modena, adatto all'epoca di ogni sala.
# Usa i pezzi comuni di arredo_base.py (copiati dal Williams v4). Coordinate come nel sito (three.js: y in alto).
# Sala 1 (1952-1994): ottone e legno, motore 12 cilindri piatto, alettone alto anni '70, volante in legno.
# Sala 2 (1997-2006): podio dei campioni Schumacher, motore V10, cromo.
# Sala 3 (2008-2026): schermo al centro, box moderno, motore V6 ibrido, alettone moderno.
import math
from mathutils import Vector, Matrix
import arredo_base as A
from arredo_base import pezzo, pezzo_piano, box, cil, tubo, tornio, sfera, mat, verso, importa

OST = []
def ost(x, z, r): OST.append((round(x, 3), round(z, 3), round(r, 3)))
ROSSO = (0.52, 0.015, 0.025); GIALLO = (0.95, 0.72, 0.0)

def tavolozza(sala):
    A.PAL.update(primario=ROSSO, secondario=GIALLO, cordone=(0.42, 0.01, 0.02), cuscino=(0.32, 0.012, 0.02),
                 casco=(0.7, 0.03, 0.04), casco2=GIALLO, casco3=(0.9, 0.9, 0.9), giallo=GIALLO)
    if sala == 's1': A.PAL.update(paletti=(0.78, 0.58, 0.26), paletti_rough=0.22, legno=(0.36, 0.2, 0.1))   # ottone e noce
    else: A.PAL.update(paletti=(0.8, 0.8, 0.82), paletti_rough=0.12, legno=(0.3, 0.3, 0.31))

# ------------------------------------------------------------------ pezzi nuovi
def ruota_xz(x, z, ry, lx, lz):
    p = Matrix.Rotation(ry, 4, 'Z') @ Vector((lx, -lz, 0))
    return x + p.x, z - p.y

def vetrina_o(M, x, z, ry, contenuto):
    A.vetrina(M, x, z, ry, contenuto); ost(x, z, 0.95)

def volante_legno(M, x, z, ry):
    pezzo('volante_supporto', M['l_nero'], lambda bm: (box(bm, (0, 0.05, 1.0), (0.2, 0.14, 0.03)), tubo(bm, (0, 0.05, 1.0), (0, 0.0, 1.2), 0.012)), (x, 0, z), ry)
    R = Matrix.Translation((0, 0, 1.3)) @ Matrix.Rotation(math.radians(-70), 4, 'X')
    def corona(bm):
        prima = set(bm.verts)
        g = bmesh_toro(bm, 0.19, 0.016)
        bmesh_tr(bm, R, prima)
    pezzo('volante_corona', M['l_legno'], corona, (x, 0, z), ry)
    def razze(bm):
        prima = set(bm.verts)
        for a in (90, 210, 330):
            t = math.radians(a); tubo(bm, (0, 0, 0), (0.18 * math.cos(t), 0.0, 0.18 * math.sin(t)), 0.008, 8)
        cil(bm, (0, 0, 0), 0.035, 0.035, 0.03, 16, asse='y')
        bmesh_tr(bm, R, prima)
    pezzo('volante_razze', M['argento'], razze, (x, 0, z), ry)

import bmesh
def bmesh_tr(bm, M, prima): bmesh.ops.transform(bm, matrix=M, verts=[v for v in bm.verts if v not in prima])
def bmesh_toro(bm, R, r, seg=48, seg2=10):
    # toro nel piano x-z (asse y), centrato nell'origine
    for i in range(seg):
        a0, a1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
        tubo(bm, (R * math.cos(a0), 0, R * math.sin(a0)), (R * math.cos(a1), 0, R * math.sin(a1)), r, seg2)

def motore_piatto12(M, x, z, ry):
    # 12 cilindri piatto (boxer) stilizzato, come quello delle 312 T, con il cambio trasversale, su un cavalletto
    pezzo('cavalletto', M['nero'], lambda bm: [box(bm, (sx, sy, 0.3), (0.05, 0.05, 0.6)) for sx in (-0.6, 0.6) for sy in (-0.3, 0.3)] + [box(bm, (0, sy, 0.6), (1.3, 0.05, 0.05)) for sy in (-0.3, 0.3)], (x, 0, z), ry)
    def blocco(bm):
        box(bm, (-0.1, 0, 0.78), (0.7, 0.36, 0.3), 0.02)
        box(bm, (0.5, 0, 0.78), (0.42, 0.42, 0.3), 0.02)       # cambio trasversale
    pezzo('motore_blocco', M['alu'], blocco, (x, 0, z), ry)
    def teste(bm):
        for s in (-1, 1): box(bm, (-0.1, s * 0.33, 0.78), (0.68, 0.2, 0.26), 0.02)
    pezzo('motore_teste', M['rosso'], teste, (x, 0, z), ry)
    def trombe(bm):
        for i in range(6):
            for s in (-1, 1): cil(bm, (-0.38 + i * 0.11, s * 0.2, 1.0), 0.02, 0.03, 0.14, 16)
    pezzo('motore_trombette', M['trombette'], trombe, (x, 0, z), ry)
    def scarichi(bm):
        for i in range(6):
            for s in (-1, 1):
                xx = -0.38 + i * 0.11
                tubo(bm, (xx, s * 0.43, 0.72), (xx, s * 0.47, 0.64), 0.018, 8); tubo(bm, (xx, s * 0.47, 0.64), (0.4, s * 0.3, 0.62), 0.018, 8)
    pezzo('motore_scarichi', M['scarico'], scarichi, (x, 0, z), ry)
    ost(*ruota_xz(x, z, ry, -0.4, 0), 0.75); ost(*ruota_xz(x, z, ry, 0.4, 0), 0.75)

def motore_v(M, x, z, ry, n=10, angolo=72, ibrido=False):
    # V10 (anni 2000) o V6 turbo ibrido (dal 2014), stilizzati
    L = 0.08 * n / 2 + 0.25
    pezzo('cavalletto', M['nero'], lambda bm: [box(bm, (sx, sy, 0.3), (0.05, 0.05, 0.6)) for sx in (-0.6, 0.6) for sy in (-0.28, 0.28)] + [box(bm, (0, sy, 0.6), (1.3, 0.05, 0.05)) for sy in (-0.28, 0.28)], (x, 0, z), ry)
    def blocco(bm):
        box(bm, (-0.05, 0, 0.8), (L, 0.28, 0.28), 0.02); box(bm, (L / 2 + 0.2, 0, 0.78), (0.42, 0.22, 0.22), 0.02)
    pezzo('motore_blocco', M['alu'], blocco, (x, 0, z), ry)
    def bancate(bm):
        for s in (-1, 1): box(bm, (0, 0, 0), (L, 0.15, 0.24), 0.02, M=Matrix.Translation((-0.05, s * 0.14, 1.02)) @ Matrix.Rotation(-s * math.radians(angolo / 2), 4, 'X'))
    pezzo('motore_bancate', M['alu'], bancate, (x, 0, z), ry)
    def coperchi(bm):
        for s in (-1, 1): box(bm, (0, 0, 0), (L, 0.1, 0.06), 0.02, M=Matrix.Translation((-0.05, s * 0.21, 1.13)) @ Matrix.Rotation(-s * math.radians(angolo / 2), 4, 'X'))
    pezzo('motore_coperchi', M['rosso'], coperchi, (x, 0, z), ry)
    if ibrido:
        pezzo('motore_turbo', M['scarico'], lambda bm: (cil(bm, (-L / 2 - 0.12, 0, 0.95), 0.13, 0.13, 0.16, 28, asse='x'), cil(bm, (L / 2 + 0.05, 0, 1.05), 0.11, 0.11, 0.2, 24, asse='x')), (x, 0, z), ry)
        pezzo('motore_batteria', M['carbonio'], lambda bm: box(bm, (0.0, 0, 0.66), (L, 0.32, 0.1), 0.02), (x, 0, z), ry)
        pezzo('motore_cavi', M['giallo'], lambda bm: [tubo(bm, (-L / 2 + 0.1, s * 0.16, 0.7), (L / 2 - 0.1, s * 0.16, 0.7), 0.012, 8) for s in (-1, 1)], (x, 0, z), ry)
    else:
        def trombe(bm):
            for i in range(n // 2): cil(bm, (-L / 2 + 0.12 + i * (L - 0.24) / max(1, n // 2 - 1), 0, 1.18), 0.025, 0.035, 0.14, 16)
        pezzo('motore_trombette', M['trombette'], trombe, (x, 0, z), ry)
    ost(*ruota_xz(x, z, ry, -0.4, 0), 0.75); ost(*ruota_xz(x, z, ry, 0.4, 0), 0.75)

def alettone_alto(M, x, z, ry):
    # alettone posteriore alto anni '70 (montato su due piloni), su una base
    pezzo('alettone_base', M['nero'], lambda bm: box(bm, (0, 0, 0.04), (1.3, 0.6, 0.08), 0.01), (x, 0, z), ry)
    pezzo('alettone_piloni', M['acciaio'], lambda bm: [box(bm, (s * 0.25, 0, 0.62), (0.04, 0.12, 1.16)) for s in (-1, 1)], (x, 0, z), ry)
    pezzo('alettone_profilo', M['primario'], lambda bm: box(bm, (0, 0, 0), (1.15, 0.36, 0.05), 0.015, M=Matrix.Translation((0, 0.04, 1.22)) @ Matrix.Rotation(math.radians(-14), 4, 'X')), (x, 0, z), ry)
    pezzo('alettone_paratie', M['primario'], lambda bm: [box(bm, (s * 0.585, 0.04, 1.2), (0.02, 0.5, 0.3), 0.006) for s in (-1, 1)], (x, 0, z), ry)
    ost(*ruota_xz(x, z, ry, -0.35, 0), 0.6); ost(*ruota_xz(x, z, ry, 0.35, 0), 0.6)

def alettone_o(M, x, z, ry):
    A.alettone(M, x, z, ry); ost(*ruota_xz(x, z, ry, -0.4, 0), 0.7); ost(*ruota_xz(x, z, ry, 0.4, 0), 0.7)

def stendardo(M, i, x, z, H=7.0):
    yA = H - 0.38
    pezzo('stendardo_asta', M['acciaio'], lambda bm: (cil(bm, (0, 0, yA), 0.02, 0.02, 1.8, 12, asse='x'), tubo(bm, (-0.85, 0, yA), (-0.85, 0, H), 0.004, 6), tubo(bm, (0.85, 0, yA), (0.85, 0, H), 0.004, 6)), (x, 0, z))
    pezzo_piano(f'stendardo_{i}', mat(f'T_stendardo_{i}', (1, 1, 1), 0.7), 1.6, 3.7, (x, yA - 1.86, z), 0.0, doppio=True, spessore=0.01)

def panca_o(M, x, z, ry):
    A.panca(M, x, z, ry)
    for d in (-0.8, 0, 0.8): ost(*ruota_xz(x, z, ry, d, 0), 0.55)

def schermo_o(M, x, z, ry):
    A.schermo(M, x, z, ry)
    for d in (-1.6, 0, 1.6): ost(*ruota_xz(x, z, ry, d, 0), 0.5)

def pianta(x, z, s=2.3, tipo='potted_plant_02'):
    importa(tipo, (x, 0, z), ry=x * 0.7 + z * 0.3, s=s, prefisso='L_ph_'); ost(x, z, 0.6)

def paletti_posto(M, p, isola=False):
    if isola:
        lx, lz = p['leggio'][0] - p['x'], p['leggio'][1] - p['z']; a = math.degrees(math.atan2(lz, lx))
        A.paletti(M, p['x'], p['z'], (math.cos(math.radians(a)), math.sin(math.radians(a))), R=3.85, angoli=(50, 95, 140, 185, 230, 275, 310))
    else:
        A.paletti(M, p['x'], p['z'], (-math.copysign(1, p['x']), 0.0))

def angolo_box(M, x0, x1, z0, z1, lavagna=True, gomme_n=(4, 3, 4), giro=0.0):
    # pavimento in resina scura con il bordo giallo, cassettiera rossa, carrello, gomme, lavagna dei box
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; W, D = abs(x1 - x0), abs(z1 - z0)
    pezzo('box_pav', M['box'], lambda bm: box(bm, (0, 0, 0.004), (W, D, 0.008)), (cx, 0, cz))
    def bordo(bm):
        w = 0.1
        for sy in (-1, 1): box(bm, (0, sy * (D / 2 - w / 2), 0.009), (W, w, 0.004))
        for sx in (-1, 1): box(bm, (sx * (W / 2 - w / 2), 0, 0.009), (w, D, 0.004))
    pezzo('box_bordo', M['giallo'], bordo, (cx, 0, cz))
    # la cassettiera sta sul lato lontano (z1) guardando verso il centro del box
    sz = 1 if z1 > z0 else -1
    cxz = (x0 + 0.9 * (1 if x1 > x0 else -1), z1 - sz * 0.45)
    ryc = verso(0, -sz)
    def cass(bm):
        box(bm, (0, 0, 0.55), (1.2, 0.6, 1.0), 0.012)
        for i in range(6): box(bm, (0, -0.302, 0.18 + i * 0.15), (1.1, 0.01, 0.006))
    pezzo('cassettiera', M['primario'], cass, (cxz[0], 0, cxz[1]), ryc)
    pezzo('cassettiera_maniglie', M['acciaio'], lambda bm: [box(bm, (0, -0.31, 0.24 + i * 0.15), (0.6, 0.02, 0.015)) for i in range(6)], (cxz[0], 0, cxz[1]), ryc)
    importa('metal_tool_chest', (cxz[0], 1.05, cxz[1]), ry=ryc); ost(cxz[0], cxz[1], 0.75)
    sx = 1 if x1 > x0 else -1
    cart = (x0 + sx * 2.9, z1 - sz * 0.6)
    importa('industrial_storage_cart', (cart[0], 0, cart[1]), ry=ryc); ost(cart[0], cart[1], 0.95)
    importa('metal_toolbox', (cart[0] - sx * 0.4, 0.88, cart[1]), ry=0.3 + ryc)
    importa('combination_wrench', (cart[0] + sx * 0.4, 0.885, cart[1] + 0.1), ry=1.2, prefisso='L_ph_')
    importa('pliers', (cart[0] + sx * 0.1, 0.885, cart[1] - 0.1), ry=-0.6, prefisso='L_ph_')
    for i, n in enumerate(gomme_n):
        gx, gz = x0 + sx * (4.4 + i * 0.85), z1 - sz * (0.55 + 0.3 * (i % 2))
        if abs(gx - x0) > W - 0.4: continue
        A.pila_gomme(M, gx, gz, n, coperta=(i != 2)); ost(gx, gz, 0.45)
    if lavagna:
        lx, lz = x0 + sx * 3.2, z0 + sz * 0.9
        pezzo('lavagna_asta', M['acciaio'], lambda bm: (tubo(bm, (0, 0, 0.02), (0, 0, 1.3), 0.02), cil(bm, (0, 0, 0.02), 0.22, 0.22, 0.04, 24)), (lx, 0, lz))
        pezzo('lavagna_cornice', M['nero'], lambda bm: box(bm, (0, 0.02, 1.75), (0.66, 0.04, 0.92), 0.008), (lx, 0, lz), giro)
        p = Matrix.Rotation(giro, 4, 'Z') @ Vector((0, -0.002, 1.75))
        pezzo_piano('lavagna', mat('T_lavagna', (1, 1, 1), 0.6), 0.6, 0.86, (lx + p.x, p.z, lz - p.y), giro)
        ost(lx, lz, 0.45)

def podio_o(M, x, z, ry):
    A.podio(M, x, z, ry)
    for d in (-1.55, 0, 1.55): ost(*ruota_xz(x, z, ry, d, 0), 0.85)
    for d in (-2.0, 0, 2.0): ost(*ruota_xz(x, z, ry, d, 0.95), 0.6)

# ------------------------------------------------------------------ le sale
def costruisci_arredo(sala, CONF):
    tavolozza(sala)
    M = A.materiali()
    posti = {k: p for k, p in CONF['posti'].items() if p['salone'] == sala}
    for k, p in posti.items(): paletti_posto(M, p, isola=(p['tipo'] == 'isola'))
    if sala == 's1':
        vetrina_o(M, -15.8, 9.5, math.pi / 2, A.trofeo); vetrina_o(M, -15.8, -1.5, math.pi / 2, volante_legno)
        vetrina_o(M, 15.8, 9.5, -math.pi / 2, A.casco); A.ruota_espo(M, 15.8, -1.5, -math.pi / 2); ost(15.8, -1.5, 0.8)
        ry = verso(-6.0, -4.0); schermo_o(M, 8.4, 18.6, ry); panca_o(M, 5.9, 15.9, ry)
        angolo_box(M, -10.2, -3.6, 15.6, 21.2, giro=verso(4, -3))
        motore_piatto12(M, -6.4, 11.4, verso(1, 0)); alettone_alto(M, 6.4, 11.4, verso(-1, 0))
        for x in (-6.8, 6.8): panca_o(M, x, -4.5, math.pi / 2)
        for i, (x, z) in enumerate([(-6.6, 13.5), (6.6, 13.5), (-6.6, -5.0), (6.6, -5.0)]): stendardo(M, i, x, z)
        for x, z in [(-15.6, 21.1), (15.6, 21.1), (-15.6, -13.1), (15.6, -13.1)]: pianta(x, z)
    elif sala == 's2':
        vetrina_o(M, -15.8, -26.9, math.pi / 2, A.casco); vetrina_o(M, -15.8, -37.9, math.pi / 2, A.volante)
        vetrina_o(M, 15.8, -26.9, -math.pi / 2, A.trofeo); A.ruota_espo(M, 15.8, -37.9, -math.pi / 2); ost(15.8, -37.9, 0.8)
        podio_o(M, 0.0, -32.4, 0.0)
        motore_v(M, -6.4, -18.2, verso(1, 0), n=10, angolo=90); alettone_o(M, 6.4, -18.2, verso(-1, 0))
        ry = verso(0.5, 1.0); schermo_o(M, -8.2, -47.4, ry); panca_o(M, -6.6, -44.6, ry)
        angolo_box(M, 10.4, 3.9, -44.9, -49.6, giro=verso(-1, 2))
        for x in (-6.8, 6.8): panca_o(M, x, -32.4, math.pi / 2)
        for i, (x, z) in enumerate([(-6.6, -20.6), (6.6, -20.6), (-6.6, -44.2), (6.6, -44.2)]): stendardo(M, i, x, z)
        for x, z in [(-15.6, -15.3), (15.6, -15.3), (-15.6, -49.5), (15.6, -49.5)]: pianta(x, z)
    else:
        for z in (-63.3, -85.3):
            vetrina_o(M, -15.8, z, math.pi / 2, A.casco if z > -70 else A.trofeo); vetrina_o(M, 15.8, z, -math.pi / 2, A.volante if z > -70 else A.trofeo)
        A.ruota_espo(M, -15.8, -74.3, math.pi / 2); ost(-15.8, -74.3, 0.8); A.ruota_espo(M, 15.8, -74.3, -math.pi / 2); ost(15.8, -74.3, 0.8)
        schermo_o(M, 0.0, -77.2, 0.0); panca_o(M, 0.0, -73.6, 0.0)
        angolo_box(M, 9.0, 15.8, -95.1, -97.4, lavagna=False, gomme_n=(4, 3))
        motore_v(M, -11.2, -95.9, 0.0, n=6, angolo=90, ibrido=True); alettone_o(M, -14.6, -96.0, 0.0)
        for x in (-6.8, 6.8): panca_o(M, x, -75.3, math.pi / 2)
        for i, (x, z) in enumerate([(-6.6, -56.5), (6.6, -56.5), (-6.6, -91.5), (6.6, -91.5)]): stendardo(M, i, x, z)
        for x, z in [(-15.6, -51.7), (15.6, -51.7), (-8.7, -97.1), (8.4, -97.1)]: pianta(x, z, s=2.0)
    for o in A.PEZZI:
        nm = o.active_material.name if o.active_material else ''
        o['gruppo'] = 'arredo' if nm.startswith(('A_', 'T_')) else 'libero'
        o['contesto'] = False
    return A.PEZZI, OST
