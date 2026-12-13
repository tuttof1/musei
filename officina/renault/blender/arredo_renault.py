# Arredo del Museo Renault v2 (stesso metodo della Sala 1 del Williams v4): pezzi costruiti in Blender e modelli Poly Haven (CC0),
# cotti con la luce della sala. Colori Renault: giallo, nero grafite, bianco. Coordinate three.js (x, y su, z).
# I pezzi base vengono da officina/script/arredo_williams.py (letto, non modificato).
import sys, math
sys.dont_write_bytecode = True     # non scrivere nulla dentro officina/script (file comuni)
from mathutils import Vector, Matrix
sys.path.insert(0, '/home/claude/musei/officina/script')
import arredo_williams as AW
AW.PH = '/home/claude/musei/officina/ph/mod'
mat, pezzo, pezzo_piano, box, cil, tubo, importa = AW.mat, AW.pezzo, AW.pezzo_piano, AW.box, AW.cil, AW.tubo, AW.importa
B = AW.B

def verso(dx, dz): return math.atan2(dx, dz)

def materiali():
    return dict(
        bianco=mat('A_bianco', (0.86, 0.86, 0.85), 0.42), blu=mat('A_grafite', (0.035, 0.036, 0.04), 0.45), bluchiaro=mat('A_giallo_r', (0.88, 0.62, 0.03), 0.4),
        legno=mat('A_legno', (0.42, 0.27, 0.15), 0.55), acciaio=mat('A_acciaio', (0.55, 0.56, 0.58), 0.35, 0.5), nero=mat('A_nero', (0.025, 0.025, 0.028), 0.55),
        gomma=mat('A_gomma', (0.018, 0.018, 0.02), 0.85), box=mat('A_pav_box', (0.16, 0.17, 0.18), 0.32), giallo=mat('A_giallo', (0.88, 0.62, 0.03), 0.5),
        coperta=mat('A_coperta_gialla', (0.8, 0.55, 0.03), 0.9), alu=mat('A_motore', (0.52, 0.53, 0.55), 0.32, 0.5), motnero=mat('A_motore_nero', (0.04, 0.04, 0.045), 0.45),
        rosso=mat('A_rosso', (0.55, 0.04, 0.05), 0.45), carbonio=mat('A_carbonio', (0.02, 0.02, 0.022), 0.3),
        cuscino=mat('A_cuscino_giallo', (0.75, 0.52, 0.03), 0.85),
        cromo=mat('L_cromo', (0.8, 0.8, 0.82), 0.12, 0.5), cordone=mat('L_cordone_giallo', (0.8, 0.55, 0.02), 0.9), argento=mat('L_argento', (0.86, 0.86, 0.88), 0.1, 0.5),
        vetro=mat('V_vetro', (0.9, 0.95, 0.97), 0.02, alpha=0.14), schermo=mat('S_schermo', (0.0, 0.0, 0.0), 0.3, emis=(0.75, 0.8, 0.9), forza=6.0),
        trombette=mat('L_lucido', (0.85, 0.86, 0.88), 0.08, 0.5), scarico=mat('L_scarico', (0.25, 0.2, 0.18), 0.35, 0.5),
        c_bianco=mat('L_casco_base', (0.04, 0.12, 0.45), 0.15), c_blu=mat('L_casco_fascia', (0.9, 0.68, 0.05), 0.15), c_rosso=mat('L_casco_righe', (0.7, 0.03, 0.04), 0.15),
        visiera=mat('L_visiera', (0.01, 0.01, 0.012), 0.03), l_nero=mat('L_nero', (0.02, 0.02, 0.022), 0.5), l_legno=mat('L_legno', (0.25, 0.14, 0.07), 0.35),
        pulsanti=mat('L_pulsanti', (0.9, 0.55, 0.05), 0.4), alcantara=mat('L_alcantara', (0.03, 0.03, 0.035), 0.95),
    )

def alzato(y, fn, *a, **k):
    """costruisce con una funzione di arredo_williams (che lavora a y = 0) e poi alza i pezzi nuovi alla quota y"""
    n0 = len(AW.PEZZI); fn(*a, **k)
    for o in AW.PEZZI[n0:]: o.location.z += y
    return AW.PEZZI[n0:]

def stendardo(M, i, x, z, y_alto, y_basso):
    """stendardo appeso a due tiranti dal soffitto (y_alto); il telo è alto 3,7 m e ha l'orlo inferiore a y_basso"""
    yc = y_basso + 1.85; ya = yc + 1.88
    pezzo('stendardo_asta', M['acciaio'], lambda bm: (cil(bm, (0, 0, ya), 0.02, 0.02, 1.8, 12, asse='x'), tubo(bm, (-0.85, 0, ya), (-0.85, 0, y_alto), 0.004, 6), tubo(bm, (0.85, 0, ya), (0.85, 0, y_alto), 0.004, 6)), (x, 0, z))
    pezzo_piano(f'stendardo_{i}', mat(f'T_stendardo_{i}', (1, 1, 1), 0.7), 1.6, 3.7, (x, yc, z), 0.0, doppio=True, spessore=0.01)

def angolo_box(M, x0, x1, z0, z1, y=0.0, fronte=-1):
    """angolo box davanti alla vetrina: resina scura con bordo giallo, cassettiera, carrello, gomme con termocoperte, lavagna"""
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    pezzo('box_pav', M['box'], lambda bm: box(bm, (0, 0, 0.004), (x1 - x0, z1 - z0, 0.008)), (cx, y, cz))
    def bordo(bm):
        w = 0.1
        box(bm, (0, (z1 - z0) / 2 - w / 2, 0.009), (x1 - x0, w, 0.004)); box(bm, (0, -(z1 - z0) / 2 + w / 2, 0.009), (x1 - x0, w, 0.004))
        box(bm, ((x1 - x0) / 2 - w / 2, 0, 0.009), (w, z1 - z0, 0.004)); box(bm, (-(x1 - x0) / 2 + w / 2, 0, 0.009), (w, z1 - z0, 0.004))
    pezzo('box_bordo', M['giallo'], bordo, (cx, y, cz))
    zc = z1 - 0.75 if fronte < 0 else z0 + 0.75     # lungo il fondo: le cose guardano verso la sala (fronte = -1: verso -z; +1: verso +z)
    def cass(bm):
        box(bm, (0, 0, 0.55), (1.2, 0.6, 1.0), 0.012)
        for i in range(6): box(bm, (0, -0.302, 0.18 + i * 0.15), (1.1, 0.01, 0.006))
    R = math.pi if fronte < 0 else 0.0
    pezzo('cassettiera', M['giallo'], cass, (x0 + 1.4, y, zc), R)
    pezzo('cassettiera_maniglie', M['acciaio'], lambda bm: [box(bm, (0, -0.31, 0.24 + i * 0.15), (0.6, 0.02, 0.015)) for i in range(6)] + [box(bm, (sx, 0, 0.03), (0.08, 0.08, 0.06)) for sx in (-0.5, 0.5)], (x0 + 1.4, y, zc), R)
    importa('metal_tool_chest', (x0 + 1.4, y + 1.05, zc), ry=R)
    importa('industrial_storage_cart', (x0 + 3.9, y, zc + 0.1 * fronte), ry=R)
    importa('metal_toolbox', (x0 + 3.4, y + 0.88, zc + 0.1 * fronte), ry=R + 0.3)
    importa('combination_wrench', (x0 + 4.4, y + 0.885, zc - 0.2), ry=1.2, prefisso='L_ph_')
    importa('pliers', (x0 + 4.1, y + 0.885, zc + 0.05), ry=-0.6, prefisso='L_ph_')
    n0 = len(AW.PEZZI)
    AW.pila_gomme(M, x0 + 6.4, zc, 4); AW.pila_gomme(M, x0 + 7.25, zc - 0.3 * fronte, 3); AW.pila_gomme(M, x0 + 8.1, zc + 0.05 * fronte, 4, coperta=False)
    for o in AW.PEZZI[n0:]: o.location.z += y
    lx, lz = x0 + 5.3, (z0 + 0.9 if fronte < 0 else z1 - 0.9)
    pezzo('lavagna_asta', M['acciaio'], lambda bm: (tubo(bm, (0, 0, 0.02), (0, 0, 1.3), 0.02), cil(bm, (0, 0, 0.02), 0.22, 0.22, 0.04, 24)), (lx, y, lz))
    rl = (math.pi if fronte < 0 else 0.0) + 0.25
    pezzo('lavagna_cornice', M['nero'], lambda bm: box(bm, (0, 0.02, 1.75), (0.66, 0.04, 0.92), 0.008), (lx, y, lz), rl)
    p = Matrix.Rotation(rl, 4, 'Z') @ Vector((0, -0.002, 1.75))
    pezzo_piano('lavagna', mat('T_lavagna', (1, 1, 1), 0.6), 0.6, 0.86, (lx + p.x, y + p.z, lz - p.y), rl)
    return [(x0 + 1.4, zc, 0.8), (x0 + 3.9, zc + 0.1 * fronte, 0.95), (x0 + 6.4, zc, 0.45), (x0 + 7.25, zc - 0.3 * fronte, 0.45), (x0 + 8.1, zc + 0.05 * fronte, 0.45), (lx, lz, 0.45)]

def costruisci(DATI):
    """ritorna {livello: [oggetti]}, {livello: [ostacoli (x, z, r)]}"""
    M = materiali()
    Y1 = DATI['livelli'][1]
    OST = {'L0': [], 'L1': []}
    PZ = {}
    def chiudi(L, n0): PZ.setdefault(L, []).extend(AW.PEZZI[n0:])

    # ------------------------------------------------ PIANO TERRA
    n0 = len(AW.PEZZI)
    for nome, p in DATI['posti'].items():      # paletti con cordoni davanti alle pedane a parete
        if p['tipo'] != 'parete': continue
        y = p['y']; L = 'L%d' % p['livello']
        m0 = len(AW.PEZZI)
        AW.paletti(M, p['x'], p['z'], tuple(p['verso']))
        for o in AW.PEZZI[m0:]: o.location.z += y
        a0 = math.atan2(p['verso'][1], p['verso'][0])
        for a in (-75, -37.5, 0, 37.5, 75):
            t = a0 + math.radians(a); OST[L].append((p['x'] + 3.85 * math.cos(t), p['z'] + 3.85 * math.sin(t), 0.25))
        if L == 'L1': PZ.setdefault('L1', []).extend(AW.PEZZI[m0:]); del AW.PEZZI[m0:]
    AW.vetrina(M, 1.0, 25.3, verso(1, 0), AW.trofeo); OST['L0'].append((1.0, 25.3, 0.95))
    AW.vetrina(M, 1.0, 36.0, verso(1, 0), AW.casco); OST['L0'].append((1.0, 36.0, 0.95))
    AW.ruota_espo(M, 1.0, 14.6, verso(1, 0)); OST['L0'].append((1.0, 14.6, 0.8))
    # podio dei campioni 2005-2006 davanti alla vetrina, con il fondale e il trofeo grande
    ry = verso(0, -1); px, pz = 45.0, 33.4
    AW.podio(M, px, pz, ry)
    OST['L0'].extend([(px - 1.55, pz, 0.85), (px, pz, 0.85), (px + 1.55, pz, 0.85), (px - 2.0, pz + 0.95, 0.6), (px, pz + 0.95, 0.6), (px + 2.0, pz + 0.95, 0.6)])
    # schermo grande sulla parete est (sotto la fine della scala) e una panca davanti
    ry = verso(-1, 0); AW.schermo(M, 54.9, 32.2, ry)
    OST['L0'].extend([(54.9, 30.6, 0.5), (54.9, 33.8, 0.5), (54.9, 32.2, 0.5)])
    AW.panca(M, 50.6, 32.2, ry); OST['L0'].extend([(50.6, 31.4, 0.55), (50.6, 32.2, 0.55), (50.6, 33.0, 0.55)])
    # panche tra le isole
    for (x, z, dz) in [(28.0, 31.4, -1), (28.0, 18.6, 1)]:
        AW.panca(M, x, z, verso(0, dz)); OST['L0'].extend([(x - 0.8, z, 0.5), (x, z, 0.5), (x + 0.8, z, 0.5)])
    # stendardi appesi nella doppia altezza, con i numeri veri della Renault (verificati su Jolpica-F1)
    for i, x in enumerate([13.0, 23.5, 32.5, 43.0, 49.5]):
        stendardo(M, i, x, 16.6, 14.75, 5.9)
    # angolo box davanti alla vetrina
    OST['L0'].extend(angolo_box(M, 5.0, 15.5, 34.2, 37.6))
    # piante
    for (x, z) in [(20.5, 37.0), (35.5, 37.0), (54.8, 11.0)]:
        importa('potted_plant_02', (x, 0, z), ry=x * 0.7, s=2.3, prefisso='L_ph_'); OST['L0'].append((x, z, 0.6))
    chiudi('L0', n0)

    # ------------------------------------------------ SOPPALCO
    n0 = len(AW.PEZZI)
    alzato(Y1, AW.motore, M, 15.5, 8.3, 0.0); OST['L1'].extend([(15.1, 8.3, 0.75), (16.0, 8.3, 0.75)])
    alzato(Y1, AW.alettone, M, 41.5, 8.3, 0.0); OST['L1'].extend([(41.1, 8.3, 0.7), (41.9, 8.3, 0.7)])
    alzato(Y1, AW.vetrina, M, 54.9, 5.5, verso(-1, 0), AW.volante); OST['L1'].append((54.9, 5.5, 0.95))
    for (x, z) in [(1.3, 1.3), (54.6, 1.2)]:
        for o in importa('potted_plant_02', (x, Y1, z), ry=x * 0.7, s=2.3, prefisso='L_ph_'): pass
        OST['L1'].append((x, z, 0.6))
    PZ.setdefault('L1', []).extend(AW.PEZZI[n0:])
    for o in PZ.get('L1', []): o['gruppo'] = 'arredo'
    for L in PZ: PZ[L] = list(dict.fromkeys(PZ[L]))
    return PZ, OST
