# Arredo delle 3 sale del museo McLaren (v3): costruito in Blender, cotto con la luce della sala ed esportato a parte.
# Stessi nomi dei materiali del Williams v4: A_ = cotto, T_ = cotto con disegno fatto dal sito, L_ = libero, V_ = vetro, S_ = schermo.
# Coordinate come nel sito (three.js). Le sale sono settori di un anello: punto(r, t) = (OX + r cos t, OZ - r sin t).
import bpy, bmesh, math, os, sys, json
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arredo_base as AB
from arredo_base import mat, box, cil, sfera, tornio, tubo, piano, pezzo, pezzo_piano, importa, B, verso, PEZZI

OX, OZ = -105.25, 18.0
def P(r, t): return (OX + r * math.cos(t), OZ - r * math.sin(t))
def TAN(t): return (-math.sin(t), -math.cos(t))        # avanti lungo la sala
def RAD(t): return (math.cos(t), -math.sin(t))         # verso la vetrata (fuori)
def ry_dir(d): return verso(d[0], d[1])                 # il fronte guarda verso d
def neg(d): return (-d[0], -d[1])
OST = []
def ost(x, z, r): OST.append((round(x, 3), round(z, 3), round(r, 3)))

# ------------------------------------------------------------------ colori per sala (lineari)
PAPAYA = (1.0, 0.216, 0.0); ROSSO = (0.62, 0.0, 0.012); BIANCO = (0.86, 0.86, 0.85); NERO = (0.022, 0.022, 0.025)
ARGENTO = (0.55, 0.56, 0.58); AZZURRO = (0.06, 0.5, 0.92); ANTRACITE = (0.05, 0.052, 0.058)
PAL = {
    's1': dict(prim=PAPAYA, sec=BIANCO, acc=ROSSO, cord=PAPAYA, cop=PAPAYA, cus=(0.6, 0.12, 0.0), c1=PAPAYA, c2=ROSSO, ped=BIANCO),
    's2': dict(prim=NERO, sec=ARGENTO, acc=PAPAYA, cord=NERO, cop=(0.03, 0.03, 0.035), cus=(0.04, 0.04, 0.045), c1=ARGENTO, c2=PAPAYA, ped=ARGENTO),
    's3': dict(prim=PAPAYA, sec=ANTRACITE, acc=AZZURRO, cord=PAPAYA, cop=PAPAYA, cus=ANTRACITE, c1=PAPAYA, c2=AZZURRO, ped=ANTRACITE),
}
def materiali(k):
    p = PAL[k]
    return dict(
        bianco=mat('A_bianco', BIANCO, 0.42), blu=mat('A_prim', p['prim'], 0.42, 0.3 if p['prim'] == ARGENTO else 0.0), bluchiaro=mat('A_acc', p['acc'], 0.4),
        sec=mat('A_sec', p['sec'], 0.4, 0.4 if p['sec'] == ARGENTO else 0.0),
        legno=mat('A_legno', (0.42, 0.27, 0.15), 0.55), acciaio=mat('A_acciaio', (0.55, 0.56, 0.58), 0.35, 0.5), nero=mat('A_nero', NERO, 0.55),
        gomma=mat('A_gomma', (0.018, 0.018, 0.02), 0.85), box=mat('A_pav_box', (0.16, 0.17, 0.18), 0.32), giallo=mat('A_giallo', (0.85, 0.62, 0.04), 0.5),
        coperta=mat('A_coperta', p['cop'], 0.9), alu=mat('A_motore', (0.52, 0.53, 0.55), 0.32, 0.5), motnero=mat('A_motore_nero', (0.04, 0.04, 0.045), 0.45),
        rosso=mat('A_rosso', ROSSO, 0.45), carbonio=mat('A_carbonio', (0.02, 0.02, 0.022), 0.3), oro=mat('A_oro', (0.75, 0.52, 0.18), 0.3, 0.5),
        cuscino=mat('A_cuscino', p['cus'], 0.85),
        cromo=mat('L_cromo', (0.8, 0.8, 0.82), 0.12, 0.5), cordone=mat('L_cordone', p['cord'], 0.9), argento=mat('L_argento', (0.86, 0.86, 0.88), 0.1, 0.5),
        vetro=mat('V_vetro', (0.9, 0.95, 0.97), 0.02, alpha=0.14), schermo=mat('S_schermo', (0.0, 0.0, 0.0), 0.3, emis=(0.75, 0.8, 0.9), forza=6.0),
        trombette=mat('L_lucido', (0.85, 0.86, 0.88), 0.08, 0.5), scarico=mat('L_scarico', (0.25, 0.2, 0.18), 0.35, 0.5),
        c_bianco=mat('L_casco_bianco', (0.9, 0.9, 0.9), 0.15), c_blu=mat('L_casco_1', p['c1'], 0.15), c_rosso=mat('L_casco_2', p['c2'], 0.15),
        visiera=mat('L_visiera', (0.01, 0.01, 0.012), 0.03), l_nero=mat('L_nero', (0.02, 0.02, 0.022), 0.5), l_legno=mat('L_legno', (0.25, 0.14, 0.07), 0.35),
        pulsanti=mat('L_pulsanti', (0.9, 0.55, 0.05), 0.4), alcantara=mat('L_alcantara', (0.03, 0.03, 0.035), 0.95), pelle=mat('L_pelle', (0.05, 0.03, 0.02), 0.6),
    )

# ------------------------------------------------------------------ pezzi nuovi
def paletti_linea(M, cx, cz, verso_dir, lung, off):
    """paletti con cordoni davanti a una pedana rettangolare: linea parallela al lato lungo, a 'off' metri dal centro"""
    nx, nz = verso_dir; tx, tz = -nz, nx
    x0, z0 = cx + nx * off, cz + nz * off
    n = 5; pts = [(x0 + tx * lung * (i / (n - 1) - 0.5), z0 + tz * lung * (i / (n - 1) - 0.5)) for i in range(n)]
    def k(bm):
        for x, z in pts:
            p = B(x, 0, z)
            tornio(bm, [(0.0, 0.0), (0.17, 0.0), (0.17, 0.025), (0.05, 0.05), (0.028, 0.08), (0.028, 0.9), (0.045, 0.93), (0.045, 0.98), (0.0, 1.0)], seg=24, c=(p.x, p.y, 0))
    pezzo('paletti', M['cromo'], k, (0, 0, 0))
    def kc(bm):
        for (xa, za), (xb, zb) in zip(pts, pts[1:]):
            prev = None
            for i in range(11):
                t = i / 10; q = B(xa + (xb - xa) * t, 0.9 - 0.16 * math.sin(math.pi * t), za + (zb - za) * t)
                if prev is not None: tubo(bm, prev, q, 0.022, 8)
                prev = q
    pezzo('cordoni', M['cordone'], kc, (0, 0, 0))
    for x, z in pts: ost(x, z, 0.25)
    for (xa, za), (xb, zb) in zip(pts, pts[1:]): ost((xa + xb) / 2, (za + zb) / 2, 0.25)

def vetrina_p(M, x, z, ry, contenuto):
    AB.vetrina(M, x, z, ry, contenuto); ost(x, z, 0.95)

def volante_tondo(M, x, z, ry):
    # volante d'epoca: corona rivestita, tre razze in alluminio
    pezzo('volante_supporto', M['l_nero'], lambda bm: (box(bm, (0, 0.05, 1.0), (0.2, 0.14, 0.03)), tubo(bm, (0, 0.05, 1.0), (0, 0.0, 1.17), 0.012)), (x, 0, z), ry)
    R = Matrix.Translation((0, 0, 1.25)) @ Matrix.Rotation(math.radians(-70), 4, 'X')
    def corona(bm):
        g = bmesh.ops.create_circle(bm, cap_ends=False, segments=12, radius=0.022, matrix=Matrix.Translation((0.15, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
        bmesh.ops.spin(bm, geom=g['verts'] + list({e for v in g['verts'] for e in v.link_edges}), cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=48, use_merge=True)
        bmesh.ops.transform(bm, matrix=R @ Matrix.Rotation(math.pi / 2, 4, 'X'), verts=bm.verts)
    pezzo('volante_corona', M['pelle'], corona, (x, 0, z), ry)
    def razze(bm):
        for a in (90, 210, 330):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            tubo(bm, (0, 0, 0), (0.14 * c, 0, 0.14 * s), 0.012, 8)
        cil(bm, (0, 0, 0), 0.035, 0.035, 0.03, 20, asse='y')
        bmesh.ops.transform(bm, matrix=R @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Rotation(-math.pi / 2, 4, 'X'), verts=bm.verts)
    pezzo('volante_razze', M['cromo'], razze, (x, 0, z), ry)

def motore_v(M, x, z, ry, n=4, ang=45, colore_coperchi='motnero', ibrido=False):
    """V8 (n=4), V10 (n=5) o V6 ibrido (n=3) stilizzati, con il cambio, su un cavalletto"""
    pezzo('cavalletto', M['nero'], lambda bm: [box(bm, (sx, sy, 0.33), (0.05, 0.05, 0.66)) for sx in (-0.55, 0.55) for sy in (-0.28, 0.28)] + [box(bm, (0, sy, 0.66), (1.2, 0.05, 0.05)) for sy in (-0.28, 0.28)] + [box(bm, (sx, 0, 0.66), (0.05, 0.6, 0.05)) for sx in (-0.55, 0.55)] + [box(bm, (0, 0, 0.12), (1.2, 0.6, 0.04))], (x, 0, z), ry)
    L = 0.15 * n + 0.04
    def blocco(bm):
        box(bm, (-0.12, 0, 0.84), (L + 0.02, 0.3, 0.3), 0.02); box(bm, (-0.12, 0, 0.7), (L + 0.06, 0.24, 0.06), 0.01)
        box(bm, (L / 2 + 0.12, 0, 0.83), (0.5, 0.26, 0.26), 0.02); cil(bm, (L / 2 - 0.1, 0, 0.83), 0.2, 0.2, 0.09, 40, asse='x')
    pezzo('motore_blocco', M['alu'], blocco, (x, 0, z), ry)
    a = math.radians(ang)
    pezzo('motore_bancate', M['alu'], lambda bm: [box(bm, (0, 0, 0), (L, 0.17, 0.25), 0.02, M=Matrix.Translation((-0.12, s * 0.16, 1.07)) @ Matrix.Rotation(-s * a, 4, 'X')) for s in (-1, 1)], (x, 0, z), ry)
    pezzo('motore_coperchi', M[colore_coperchi], lambda bm: [box(bm, (0, 0, 0), (L + 0.02, 0.11, 0.07), 0.02, M=Matrix.Translation((-0.12, s * 0.245, 1.17)) @ Matrix.Rotation(-s * a, 4, 'X')) for s in (-1, 1)], (x, 0, z), ry)
    x0 = -0.12 - L / 2 + 0.09
    if not ibrido:
        pezzo('motore_trombette', M['trombette'], lambda bm: [cil(bm, (x0 + i * 0.145, s * 0.055, 1.2), 0.022, 0.036, 0.16, 20) for i in range(n) for s in (-1, 1)], (x, 0, z), ry)
    else:
        # V6 turbo: plenum unico, turbina e generatore davanti, batteria e scudi termici dorati
        pezzo('motore_plenum', M['carbonio'], lambda bm: box(bm, (-0.12, 0, 1.24), (L + 0.1, 0.2, 0.14), 0.04), (x, 0, z), ry)
        pezzo('motore_turbo', M['alu'], lambda bm: (cil(bm, (-0.12 - L / 2 - 0.16, 0, 0.98), 0.14, 0.14, 0.16, 32, asse='x'), cil(bm, (-0.12 - L / 2 - 0.3, 0, 0.98), 0.09, 0.09, 0.14, 24, asse='x')), (x, 0, z), ry)
        pezzo('motore_scudi', M['oro'], lambda bm: (box(bm, (-0.12, 0, 0.6), (L + 0.2, 0.36, 0.08), 0.01), box(bm, (-0.12 - L / 2 - 0.05, 0, 0.98), (0.06, 0.34, 0.34), 0.01)), (x, 0, z), ry)
        pezzo('motore_batteria', M['carbonio'], lambda bm: box(bm, (L / 2 + 0.12, 0, 1.08), (0.46, 0.3, 0.22), 0.02), (x, 0, z), ry)
    def scarichi(bm):
        for i in range(n):
            for s in (-1, 1):
                xx = x0 + i * 0.145
                p0, p1, p2, p3 = (xx, s * 0.27, 0.96), (xx, s * 0.36, 0.9), (xx + 0.05, s * 0.36, 0.72), (L / 2 + 0.18, s * 0.2, 0.66)
                tubo(bm, p0, p1, 0.022, 10); tubo(bm, p1, p2, 0.022, 10); tubo(bm, p2, p3, 0.022, 10)
    pezzo('motore_scarichi', M['scarico'], scarichi, (x, 0, z), ry)
    c, s = math.cos(ry), math.sin(ry)
    ost(x, z, 0.85); ost(x + 0.5 * c, z - 0.5 * s, 0.6); ost(x - 0.5 * c, z + 0.5 * s, 0.6)

def alettone_70(M, x, z, ry):
    # alettone alto degli anni Settanta: profilo unico largo, montanti, paratie squadrate
    pezzo('alettone_base', M['nero'], lambda bm: (box(bm, (0, 0, 0.04), (1.3, 0.7, 0.08), 0.01), [box(bm, (sx, 0, 0.6), (0.05, 0.06, 1.1)) for sx in (-0.3, 0.3)]), (x, 0, z), ry)
    pezzo('alettone_profili', M['blu'], lambda bm: box(bm, (0, 0, 0), (1.45, 0.5, 0.05), 0.015, M=Matrix.Translation((0, 0, 1.2)) @ Matrix.Rotation(math.radians(12), 4, 'X')), (x, 0, z), ry)
    pezzo('alettone_paratie', M['bianco'], lambda bm: [box(bm, (s * 0.74, 0.0, 1.22), (0.02, 0.6, 0.32), 0.005) for s in (-1, 1)], (x, 0, z), ry)
    c, s = math.cos(ry), math.sin(ry); ost(x + 0.45 * c, z - 0.45 * s, 0.6); ost(x - 0.45 * c, z + 0.45 * s, 0.6)

def alettone_mod(M, x, z, ry):
    AB.alettone(M, x, z, ry)
    c, s = math.cos(ry), math.sin(ry); ost(x + 0.4 * c, z - 0.4 * s, 0.7); ost(x - 0.4 * c, z + 0.4 * s, 0.7)

def panca(M, x, z, ry):
    AB.panca(M, x, z, ry); c, s = math.cos(ry), math.sin(ry)
    for d in (-0.8, 0, 0.8): ost(x + d * c, z - d * s, 0.55)

def schermo(M, x, z, ry, larg=4.6):
    s = larg / 4.6
    pezzo('schermo_telaio', M['nero'], lambda bm: (box(bm, (0, 0.06, 2.25), (4.6 * s, 0.12, 2.7 * s), 0.015), [box(bm, (sx * s, 0.12, 0.6), (0.1, 0.1, 1.2)) for sx in (-1.6, 1.6)], [box(bm, (sx * s, 0.12, 0.02), (0.5, 0.7, 0.04)) for sx in (-1.6, 1.6)]), (x, 0, z), ry)
    p = Matrix.Rotation(ry, 4, 'Z') @ Vector((0, -0.002, 2.25))
    pezzo_piano('schermo', M['schermo'], 4.4 * s, 2.5 * s, (x + p.x, p.z, z - p.y), ry)
    c, sn = math.cos(ry), math.sin(ry)
    for d in (-1.6 * s, 0, 1.6 * s): ost(x + d * c, z - d * sn, 0.5)

def stendardo(M, nome, x, z, ytop, ry):
    pezzo('stendardo_asta', M['acciaio'], lambda bm: (cil(bm, (0, 0, ytop), 0.02, 0.02, 1.8, 12, asse='x'), tubo(bm, (-0.85, 0, ytop), (-0.85, 0, 7.98), 0.004, 6), tubo(bm, (0.85, 0, ytop), (0.85, 0, 7.98), 0.004, 6)), (x, 0, z), ry)
    pezzo_piano('stendardo', mat('T_' + nome, (1, 1, 1), 0.7), 1.6, 3.7, (x, ytop - 1.88, z), ry, doppio=True, spessore=0.01)

def podio(M, k, x, z, ry):
    gr = [(-1.55, 0.6, '2'), (0.0, 0.95, '1'), (1.55, 0.4, '3')]
    pezzo('podio', M['bianco'], lambda bm: [box(bm, (gx, 0, h / 2), (1.5, 1.3, h), 0.015) for gx, h, _ in gr], (x, 0, z), ry)
    pezzo('podio_bordi', M['blu'], lambda bm: [box(bm, (gx, 0, h + 0.004), (1.52, 1.32, 0.012)) for gx, h, _ in gr], (x, 0, z), ry)
    for gx, h, n in gr:
        p = Matrix.Rotation(ry, 4, 'Z') @ Vector((gx, -0.652, h * 0.5))
        pezzo_piano('podio_n' + n, mat('T_podio_' + n + '_' + k, (1, 1, 1), 0.5), 0.9, min(0.5, h * 0.8), (x + p.x, p.z, z - p.y), ry)
    pezzo('fondale', M['blu'], lambda bm: box(bm, (0, 0.95, 1.7), (4.8, 0.12, 3.4), 0.01), (x, 0, z), ry)
    p = Matrix.Rotation(ry, 4, 'Z') @ Vector((0, 0.885, 2.1))
    pezzo_piano('fondale_scritta', mat('T_fondale_' + k, (1, 1, 1), 0.5), 4.6, 2.4, (x + p.x, p.z, z - p.y), ry)
    AB.trofeo_grande(M, x, z, ry)
    c, s = math.cos(ry), math.sin(ry)
    for gx in (-1.55, 0, 1.55):
        for gy in (0, 0.9):
            v = Matrix.Rotation(ry, 4, 'Z') @ Vector((gx, gy, 0)); ost(x + v.x, z - v.y, 0.85)

def pianta(x, z, s=2.3, tipo='potted_plant_02'):
    importa(tipo, (x, 0, z), ry=x * 0.7, s=s, prefisso='L_ph_'); ost(x, z, 0.6)

def pila(M, x, z, n=4, coperta=True):
    AB.pila_gomme(M, x, z, n, coperta); ost(x, z, 0.45)

def monitor_box(M, k, x, z, ry):
    # muretto dei box: banco con tre monitor (grafici veri delle vittorie, disegnati dal sito)
    pezzo('muretto_banco', M['sec'], lambda bm: (box(bm, (0, 0, 0.5), (2.4, 0.8, 1.0), 0.02), box(bm, (0, 0, 1.02), (2.5, 0.9, 0.04), 0.01)), (x, 0, z), ry)
    pezzo('muretto_aste', M['nero'], lambda bm: [box(bm, (sx, 0.25, 1.4), (0.05, 0.05, 0.75)) for sx in (-0.8, 0, 0.8)], (x, 0, z), ry)
    for i, sx in enumerate((-0.8, 0, 0.8)):
        pezzo('monitor', M['nero'], lambda bm, sx=sx: box(bm, (sx, 0.2, 1.6), (0.76, 0.05, 0.46), 0.008), (x, 0, z), ry)
        p = Matrix.Rotation(ry, 4, 'Z') @ Vector((sx, 0.172, 1.6))
        pezzo_piano('monitor_vista', mat(f'T_monitor_{k}_{i}', (1, 1, 1), 0.3), 0.72, 0.42, (x + p.x, p.z, z - p.y), ry)
    c, s = math.cos(ry), math.sin(ry)
    for d in (-0.8, 0, 0.8): ost(x + d * c, z - d * s, 0.6)

def angolo_box(M, k, r0, r1, t0, t1, motore=None, alettone=None):
    """pavimento di resina scura col bordo giallo nel settore (r0..r1, t0..t1) e gli attrezzi; il lato lungo è contro la vetrata"""
    nr, nt = 10, 24
    def pav(bm, y, w=None):
        for i in range(nt):
            for j in range(nr):
                ta, tb = t0 + (t1 - t0) * i / nt, t0 + (t1 - t0) * (i + 1) / nt
                ra, rb = r0 + (r1 - r0) * j / nr, r0 + (r1 - r0) * (j + 1) / nr
                vs = [bm.verts.new(B(*(lambda q: (q[0], y, q[1]))(P(r, t)))) for (r, t) in ((ra, ta), (rb, ta), (rb, tb), (ra, tb))]
                f = bm.faces.new(vs)
    pezzo('box_pav', M['box'], lambda bm: pav(bm, 0.006), (0, 0, 0))
    def bordo(bm):
        w = 0.1
        for (ra, rb, ta, tb) in ((r0, r0 + w, t0, t1), (r0, r1, t0, t0 + w / r0), (r0, r1, t1 - w / r0, t1)):
            for i in range(24):
                a, b = ta + (tb - ta) * i / 24, ta + (tb - ta) * (i + 1) / 24
                vs = [bm.verts.new(B(*(lambda q: (q[0], 0.011, q[1]))(P(r, t)))) for (r, t) in ((ra, a), (rb, a), (rb, b), (ra, b))]
                bm.faces.new(vs)
    pezzo('box_bordo', M['giallo'], bordo, (0, 0, 0))
    tm = (t0 + t1) / 2; inw = neg(RAD(tm)); ry_in = ry_dir(inw)      # le cose guardano verso l'interno della sala
    rr = r1 - 0.9
    # cassettiera + cassetta, carrello con gli attrezzi, pile di gomme, lavagna
    x, z = P(rr, t0 + (t1 - t0) * 0.14)
    def cass(bm):
        box(bm, (0, 0, 0.55), (1.2, 0.6, 1.0), 0.012)
        for i in range(6): box(bm, (0, -0.302, 0.18 + i * 0.15), (1.1, 0.01, 0.006))
    pezzo('cassettiera', M['blu'], cass, (x, 0, z), ry_in)
    pezzo('cassettiera_maniglie', M['acciaio'], lambda bm: [box(bm, (0, -0.31, 0.24 + i * 0.15), (0.6, 0.02, 0.015)) for i in range(6)], (x, 0, z), ry_in)
    importa('metal_tool_chest', (x, 1.05, z), ry=ry_in); ost(x, z, 0.8)
    x, z = P(rr - 0.2, t0 + (t1 - t0) * 0.3)
    importa('industrial_storage_cart', (x, 0, z), ry=ry_in); importa('metal_toolbox', (x, 0.88, z), ry=ry_in + 0.3)
    importa('combination_wrench', (x + 0.3, 0.885, z + 0.1), ry=1.2, prefisso='L_ph_'); importa('pliers', (x - 0.2, 0.885, z - 0.15), ry=-0.6, prefisso='L_ph_')
    ost(x, z, 1.0)
    for i, (dr, ft, n, cop) in enumerate(((0.0, 0.45, 4, True), (-0.35, 0.5, 3, True), (0.05, 0.55, 4, False))):
        x, z = P(rr + dr, t0 + (t1 - t0) * ft); pila(M, x, z, n, cop)
    x, z = P(r0 + 1.2, t0 + (t1 - t0) * 0.36)
    pezzo('lavagna_asta', M['acciaio'], lambda bm: (tubo(bm, (0, 0, 0.02), (0, 0, 1.3), 0.02), cil(bm, (0, 0, 0.02), 0.22, 0.22, 0.04, 24)), (x, 0, z))
    rl = ry_dir(neg(TAN(tm))) + 0.35
    pezzo('lavagna_cornice', M['nero'], lambda bm: box(bm, (0, 0.02, 1.75), (0.66, 0.04, 0.92), 0.008), (x, 0, z), rl)
    p = Matrix.Rotation(rl, 4, 'Z') @ Vector((0, -0.002, 1.75))
    pezzo_piano('lavagna', mat('T_lavagna_' + k, (1, 1, 1), 0.6), 0.6, 0.86, (x + p.x, p.z, z - p.y), rl); ost(x, z, 0.45)
    # seconda cassettiera, cric e altre gomme contro la vetrata
    x, z = P(rr, t0 + (t1 - t0) * 0.21)
    pezzo('cassettiera2', M['blu'], cass, (x, 0, z), ry_in)
    pezzo('cassettiera2_maniglie', M['acciaio'], lambda bm: [box(bm, (0, -0.31, 0.24 + i * 0.15), (0.6, 0.02, 0.015)) for i in range(6)], (x, 0, z), ry_in); ost(x, z, 0.8)
    x, z = P(r0 + 2.6, t0 + (t1 - t0) * 0.2)
    def cric(bm):
        box(bm, (0, 0, 0.08), (0.5, 0.22, 0.1), 0.01); tubo(bm, (0, 0.0, 0.1), (0, 1.3, 0.75), 0.022, 10)
        box(bm, (0, 1.32, 0.76), (0.5, 0.05, 0.05), 0.008)
        for sx in (-0.2, 0.2): cil(bm, (sx, -0.08, 0.06), 0.06, 0.06, 0.04, 16, asse='x')
    pezzo('cric', M['blu'], cric, (x, 0, z), ry_dir(TAN(tm))); ost(x, z, 0.6)
    for ft, n in ((0.62, 4), (0.66, 3)):
        x, z = P(rr, t0 + (t1 - t0) * ft); pila(M, x, z, n, True)
    if motore:
        x, z = P((r0 + r1) / 2, t0 + (t1 - t0) * 0.72); motore(M, x, z, ry_dir(TAN(tm)))
    if alettone:
        x, z = P(rr - 0.3, t0 + (t1 - t0) * 0.88); alettone(M, x, z, ry_in)
    return tm

# ------------------------------------------------------------------ le tre sale
def costruisci_arredo(D, k):
    M = materiali(k)
    for n, p in D['posti'].items():
        if p['salone'] != k or p['tipo'] == 'isola': continue
        paletti_linea(M, p['x'], p['z'], p['verso'], p['w'] + 0.6, p['d'] / 2 + 1.0)
    VR, IR = 117.8, 92.1      # vetrine contro la vetrata / contro la parete delle foto
    def vetr(r, t, cont):
        x, z = P(r, t); d = neg(RAD(t)) if r > 105 else RAD(t); vetrina_p(M, x, z, ry_dir(d), cont)
    def stend(i, r, t):
        x, z = P(r, t); stendardo(M, f'stendardo_{k}_{i}', x, z, 7.55, ry_dir(neg(TAN(t))))
    if k == 's1':
        x, z = P(114.6, 0.055); podio(M, k, x, z, ry_dir(neg(RAD(0.055))))
        vetr(VR, 0.125, AB.casco); vetr(VR, 0.276, AB.trofeo); vetr(IR, 0.207, volante_tondo)
        x, z = P(VR, 0.41); AB.ruota_espo(M, x, z, ry_dir(neg(RAD(0.41)))); ost(x, z, 0.8)
        x, z = P(93.6, 0.366); schermo(M, x, z, ry_dir(RAD(0.366)), 3.4)
        x, z = P(98.4, 0.366); panca(M, x, z, ry_dir(RAD(0.366)))
        for t in (0.166, 0.29, 0.414): x, z = P(105.2, t); panca(M, x, z, ry_dir(TAN(t)))
        for t in (0.45, 0.53): x, z = P(97.2, t); panca(M, x, z, ry_dir(RAD(t)))
        for i, (r, t) in enumerate(((99.4, 0.17), (99.4, 0.31), (111.2, 0.17), (111.2, 0.31))): stend(i, r, t)
        angolo_box(M, k, 111.2, 119.4, 0.468, 0.585, motore=lambda M, x, z, ry: motore_v(M, x, z, ry, 4, 45), alettone=alettone_70)
        for r, t in ((91.8, 0.016), (119.2, 0.014), (98.2, 0.596), (109.8, 0.596)): x, z = P(r, t); pianta(x, z)
    elif k == 's2':
        angolo_box(M, k, 111.4, 119.4, 0.622, 0.684, motore=lambda M, x, z, ry: motore_v(M, x, z, ry, 5, 36), alettone=None)
        vetr(IR, 0.64, AB.casco); vetr(IR, 0.775, AB.volante); vetr(IR, 0.917, AB.trofeo)
        x, z = P(117.4, 0.784); alettone_mod(M, x, z, ry_dir(neg(RAD(0.784))))
        x, z = P(VR, 0.927); AB.ruota_espo(M, x, z, ry_dir(neg(RAD(0.927)))); ost(x, z, 0.8)
        x, z = P(105.2, 0.862); schermo(M, x, z, ry_dir(neg(TAN(0.862))), 3.6)
        x, z = P(105.2, 0.836); panca(M, x, z, ry_dir(TAN(0.836)))
        x, z = P(116.6, 1.066); podio(M, k, x, z, ry_dir(neg(RAD(1.066))))
        x, z = P(108.4, 1.066); panca(M, x, z, ry_dir(RAD(1.066)))
        for i, (r, t) in enumerate(((99.4, 0.785), (99.4, 0.925), (111.2, 0.785), (111.2, 0.925))): stend(i, r, t)
        for r, t in ((91.8, 0.622), (99.8, 0.622), (91.8, 1.09), (110.4, 1.093)): x, z = P(r, t); pianta(x, z)
    else:
        angolo_box(M, k, 111.2, 119.4, 1.478, 1.572, motore=lambda M, x, z, ry: motore_v(M, x, z, ry, 3, 45, 'carbonio', True), alettone=alettone_mod)
        x, z = P(106.0, 1.548); monitor_box(M, k, x, z, ry_dir(neg(TAN(1.548))))
        x, z = P(116.6, 1.152); podio(M, k, x, z, ry_dir(neg(RAD(1.152))))
        vetr(IR, 1.268, AB.casco); vetr(IR, 1.411, AB.trofeo); vetr(VR, 1.34, AB.volante)
        x, z = P(94.4, 1.14); AB.ruota_espo(M, x, z, ry_dir(RAD(1.14))); ost(x, z, 0.8)
        x, z = P(105.2, 1.356); schermo(M, x, z, ry_dir(neg(TAN(1.356))), 3.6)
        x, z = P(105.2, 1.33); panca(M, x, z, ry_dir(TAN(1.33)))
        x, z = P(108.4, 1.152); panca(M, x, z, ry_dir(RAD(1.152)))
        for i, (r, t) in enumerate(((99.4, 1.283), (99.4, 1.425), (111.2, 1.283), (111.2, 1.425))): stend(i, r, t)
        for r, t in ((91.8, 1.116), (99.8, 1.116), (91.8, 1.585), (99.0, 1.585)): x, z = P(r, t); pianta(x, z)
    for o in PEZZI:
        nm = o.active_material.name if o.active_material else ''
        o['gruppo'] = 'arredo' if nm.startswith(('A_', 'T_')) else 'libero'
        o['contesto'] = False
    return PEZZI, OST
