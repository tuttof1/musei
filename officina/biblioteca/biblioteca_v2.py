# Biblioteca della F1 (Tutto F1) — costruisce l'interno in Blender, cuoce la luce (giorno e sera) ed esporta la sala.
# Dalla tavola d'interni (Luca, 24/12/2026): sala 38 x 17 m, alta 10 m, a doppia altezza con il ballatoio a 4,8 m;
# librerie di noce dal pavimento al soffitto, scale scorrevoli, ringhiera d'ottone, lucernario centrale, finestre ad arco in alto,
# tavoli di lettura con le lampade verdi, vetrina centrale con i tre volumi, mappamondo, angolo delle poltrone, vetrina con l'Alfa Romeo 158.
# Coordinate del sito (three.js): x a destra, y in alto, z verso l'ingresso.
# Uso: python3 biblioteca.py -- cartella_uscita [campioni] [1 = solo geometria | a = anteprime]
import os, sys
_QUI = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(_QUI, '..', 'comune_testa.py')).read())
LX, LZ, HG = 19.0, 8.5, 10.0
YB, DB = 4.8, 1.9                      # quota e profondità del ballatoio
RT = 0.42                              # passo delle mensole (una fila di libri)

M = {
 'parquet': mat('parquet', (0.62, 0.45, 0.28), 0.4, tex='herringbone_parquet', rep=0.45, tinta=(0.78, 0.6, 0.44)),
 'noce': mat('noce', (0.5, 0.36, 0.24), 0.45, tex='walnut_veneer', rep=0.8, tinta=(0.42, 0.3, 0.22)),
 'libri': mat('libri', (1, 1, 1), 0.7, tex='libri', rep=1 / (4 * RT)),
 'pietra': mat('pietra', (0.82, 0.79, 0.71), 0.6),
 'intonaco': mat('intonaco', (0.86, 0.82, 0.72), 0.85),
 'soffitto': mat('soffitto', (0.88, 0.85, 0.77), 0.85),
 'ottone': mat('ottone', (0.75, 0.55, 0.22), 0.3, metal=0.5),
 'pelle': mat('pelle', (0.42, 0.22, 0.12), 0.5, tex='brown_leather', rep=1.2),
 'pelle_verde': mat('pelle_verde', (0.05, 0.22, 0.12), 0.5),
 'verde': mat('verde', (0.04, 0.32, 0.16), 0.35),
 'tappeto': mat('tappeto', (0.26, 0.035, 0.035), 0.95),
 'tappeto_or': mat('tappeto_or', (0.55, 0.38, 0.16), 0.95),
 'nero': mat('nero', (0.022, 0.022, 0.024), 0.42, metal=0.5),
 'lampadina': mat('lampadina', (1.0, 0.9, 0.7), 0.5, emis=(1.0, 0.82, 0.55), forza=6.0),
 'lucernario': mat('lucernario', (1.0, 1.0, 1.0), 0.5, emis=(0.85, 0.92, 1.0), forza=3.0),
 'cielo': mat('cielo', (1.0, 1.0, 1.0), 0.5, emis=(0.8, 0.88, 1.0), forza=2.5),
 'schermo': mat('schermo', (0.02, 0.04, 0.09), 0.3, emis=(0.18, 0.3, 0.62), forza=2.0),
 'bianco': mat('bianco', (0.82, 0.82, 0.8), 0.4),
 'vetro': mat('vetro', (0.9, 0.95, 0.95), 0.05),
}
M['vetro'].node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 1.0
M['vetro'].node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value = 1.05

pav, par, tet, arr, vet, sch = (Ogg('pavimento', 'pavimento'), Ogg('pareti', 'pareti'), Ogg('tetto', 'tetto'), Ogg('arredo', 'arredo'), Ogg('vetri', 'vetri'), Ogg('schermi', 'schermi'))
OGGETTI = (pav, par, tet, arr, vet, sch)
POSTI = {'schermi': [], 'modelli': [], 'luci': [], 'lampade': [], 'applique': []}

# ------------------------------------------------------------------ pavimento e soffitto
pav.faccia([(-LX, 0, LZ), (LX, 0, LZ), (LX, 0, -LZ), (-LX, 0, -LZ)], M['parquet'], (0, 1, 0))
PE = 1.8                                                            # mezza larghezza della porta d'ingresso
pav.faccia([(-PE, 0, LZ), (PE, 0, LZ), (PE, 0, LZ + 3.5), (-PE, 0, LZ + 3.5)], M['pietra'], (0, 1, 0))
LUC = (-12.0, 12.0, -4.2, 4.2); HL = HG + 1.0
for (a, b, c, d) in (((-LX, -LZ), (LUC[0], -LZ), (LUC[0], LZ), (-LX, LZ)), ((LUC[1], -LZ), (LX, -LZ), (LX, LZ), (LUC[1], LZ)),
                     ((LUC[0], -LZ), (LUC[1], -LZ), (LUC[1], LUC[2]), (LUC[0], LUC[2])), ((LUC[0], LUC[3]), (LUC[1], LUC[3]), (LUC[1], LZ), (LUC[0], LZ))):
    tet.faccia([(a[0], HG, a[1]), (b[0], HG, b[1]), (c[0], HG, c[1]), (d[0], HG, d[1])], M['soffitto'], (0, -1, 0))
for (pts, n) in (([(LUC[0], HG, LUC[2]), (LUC[1], HG, LUC[2]), (LUC[1], HL, LUC[2]), (LUC[0], HL, LUC[2])], (0, 0, 1)),
                 ([(LUC[0], HG, LUC[3]), (LUC[1], HG, LUC[3]), (LUC[1], HL, LUC[3]), (LUC[0], HL, LUC[3])], (0, 0, -1)),
                 ([(LUC[0], HG, LUC[2]), (LUC[0], HG, LUC[3]), (LUC[0], HL, LUC[3]), (LUC[0], HL, LUC[2])], (1, 0, 0)),
                 ([(LUC[1], HG, LUC[2]), (LUC[1], HG, LUC[3]), (LUC[1], HL, LUC[3]), (LUC[1], HL, LUC[2])], (-1, 0, 0))):
    tet.faccia(pts, M['soffitto'], n)
tet.faccia([(LUC[0], HL, LUC[2]), (LUC[1], HL, LUC[2]), (LUC[1], HL, LUC[3]), (LUC[0], HL, LUC[3])], M['lucernario'], (0, -1, 0))
for xx in np.arange(LUC[0] + 2.0, LUC[1] - 0.1, 2.0): tet.scatola(xx, HL - 0.08, 0, 0.1, 0.16, LUC[3] - LUC[2], M['nero'], facce=('-y', '+x', '-x'))
tet.scatola(0, HL - 0.08, 0, LUC[1] - LUC[0], 0.16, 0.1, M['nero'], facce=('-y', '+z', '-z'))
# cornici di noce attorno al lucernario e travi del soffitto
for (x0, x1, z0, z1) in ((LUC[0] - 0.4, LUC[1] + 0.4, LUC[2] - 0.4, LUC[2]), (LUC[0] - 0.4, LUC[1] + 0.4, LUC[3], LUC[3] + 0.4), (LUC[0] - 0.4, LUC[0], LUC[2], LUC[3]), (LUC[1], LUC[1] + 0.4, LUC[2], LUC[3])):
    tet.scatola((x0 + x1) / 2, HG - 0.2, (z0 + z1) / 2, x1 - x0, 0.4, z1 - z0, M['noce'], facce=('-y', '+x', '-x', '+z', '-z'))
for xx in (-15.5, 15.5): tet.scatola(xx, HG - 0.15, 0, 0.35, 0.3, 2 * LZ, M['noce'], facce=('-y', '+x', '-x'))
POSTI['luci'].append({'x': 0, 'z': 0, 'w': LUC[1] - LUC[0], 'd': LUC[3] - LUC[2], 'y': HL})

# ------------------------------------------------------------------ pareti: intonaco dietro le librerie, finestre ad arco in alto
# parete = (asse: 'z' per le pareti lunghe, 'x' per le corte), coordinata, normale verso dentro
PARETI = [('z', -LZ, 1), ('z', LZ, -1), ('x', -LX, 1), ('x', LX, -1)]
def punto(ax, c, s, y): return (s, y, c) if ax == 'z' else (c, y, s)
def lungo(ax): return LX if ax == 'z' else LZ
FIN = [-14.0, -8.0, 8.0, 14.0]                                      # centri delle finestre ad arco (pareti lunghe, piano alto)
FW, FY0, FY1 = 1.7, 5.3, 8.9                                         # larghezza, base, chiave dell'arco
for (ax, c, nn) in PARETI:
    L = lungo(ax); n = (0, 0, nn) if ax == 'z' else (nn, 0, 0)
    par.faccia([punto(ax, c, -L, 0), punto(ax, c, L, 0), punto(ax, c, L, HG), punto(ax, c, -L, HG)], M['intonaco'], n)

def segmenti(ax, c):
    # tratti di parete libera per le librerie: (s0, s1, piano) dove piano 0 = terra, 1 = ballatoio
    L = lungo(ax); out = []
    if ax == 'z':
        porta = PE + 0.5 if c > 0 else 1.9
        out += [(-L + 0.0, -porta, 0), (porta, L - 0.0, 0)]
        tagli = sorted([(f - FW / 2 - 0.35, f + FW / 2 + 0.35) for f in FIN])
        s = -L
        for (a, b) in tagli: out.append((s, a, 1)); s = b
        out.append((s, L, 1))
    else:
        out += [(-L, L, 0), (-L, L, 1)]
    return out
def libreria(ax, c, nn, s0, s1, y0, y1):
    """Una libreria di noce contro la parete: fondo con i dorsi dei libri, montanti ogni ~2 m, mensole ogni RT."""
    if s1 - s0 < 0.6: return
    d = 0.42; ins = nn * 0.04
    n = (0, 0, nn) if ax == 'z' else (nn, 0, 0)
    yb0, yb1 = y0 + RT, y1                                          # libri sopra lo zoccolo
    p = [punto(ax, c + ins, s0, yb0), punto(ax, c + ins, s1, yb0), punto(ax, c + ins, s1, yb1), punto(ax, c + ins, s0, yb1)]
    arr.faccia(p, M['libri'], n)
    cm = c + nn * d / 2
    def box(s, y, w, h, dd, m, facce=('+x', '-x', '+y', '-y', '+z', '-z')):
        if ax == 'z': arr.scatola(s, y, c + nn * dd / 2, w, h, dd, m, facce=facce)
        else: arr.scatola(c + nn * dd / 2, y, s, dd, h, w, m, facce=facce)
    box((s0 + s1) / 2, y0 + RT / 2, s1 - s0, RT, d + 0.04, M['noce'])                   # zoccolo chiuso
    k = 1
    while y0 + RT * (k + 1) <= yb1 + 1e-6:
        box((s0 + s1) / 2, y0 + RT * (k + 1) - 0.015, s1 - s0, 0.03, d, M['noce'], facce=('+y', '-y', '+z', '-z', '+x', '-x')); k += 1
    nm = max(1, round((s1 - s0) / 2.0))
    for i in range(nm + 1):
        s = s0 + (s1 - s0) * i / nm
        box(min(max(s, s0 + 0.04), s1 - 0.04), (yb0 + yb1) / 2, 0.08, yb1 - yb0, d + 0.02, M['noce'])
    box((s0 + s1) / 2, y1 + 0.12, s1 - s0 + 0.1, 0.24, d + 0.1, M['noce'])            # cornice
for (ax, c, nn) in PARETI:
    for (s0, s1, piano) in segmenti(ax, c):
        if piano == 0: libreria(ax, c, nn, s0, s1, 0.0, 4.2)
        else: libreria(ax, c, nn, s0, s1, YB, YB + RT * 10)
# finestre ad arco (parete di fondo e d'ingresso, piano alto): vetro, telaio di noce, cielo dietro
def arco(cx, w, y0, y1, nseg=10):
    r = w / 2; ys = y1 - r; pts = [(cx - r, y0), (cx + r, y0), (cx + r, ys)]
    for i in range(1, nseg): a = math.pi * i / nseg; pts.append((cx + r * math.cos(a), ys + r * math.sin(a)))
    pts.append((cx - r, ys)); return pts
FINESTRE = []
for c, nn in ((-LZ, 1), (LZ, -1)):
    for f in FIN:
        P2 = arco(f, FW, FY0, FY1)
        vet.faccia([(x, y, c + nn * 0.06) for (x, y) in P2], M['vetro'], (0, 0, nn))
        # cielo dietro il vetro (luce del giorno vista dalle finestre)
        par.faccia([(x, y, c - nn * 0.3) for (x, y) in arco(f, FW + 0.6, FY0 - 0.3, FY1 + 0.3)], M['cielo'], (0, 0, nn))
        for i in range(len(P2)):
            (x0, y0_), (x1, y1_) = P2[i], P2[(i + 1) % len(P2)]
            L_ = math.hypot(x1 - x0, y1_ - y0_); mx, my = (x0 + x1) / 2, (y0_ + y1_) / 2; ang = math.atan2(y1_ - y0_, x1 - x0)
            arr.scatola(mx, my, c + nn * 0.06, L_ + 0.1, 0.1, 0.12, M['noce'], rot=0.0, rx=0.0) if abs(ang) < 1e-3 or abs(abs(ang) - math.pi) < 1e-3 else None
        arr.scatola(f, FY0 - 0.05, c + nn * 0.08, FW + 0.2, 0.1, 0.2, M['noce'])
        for xx in (f - FW / 2 - 0.05, f + FW / 2 + 0.05): arr.scatola(xx, (FY0 + FY1 - FW / 2) / 2, c + nn * 0.07, 0.1, FY1 - FW / 2 - FY0, 0.14, M['noce'])
        arr.scatola(f, (FY0 + FY1) / 2, c + nn * 0.07, 0.05, FY1 - FY0, 0.06, M['noce'])
        arr.scatola(f, FY0 + 1.6, c + nn * 0.07, FW, 0.05, 0.06, M['noce'])
        FINESTRE.append((f, (FY0 + FY1) / 2, c))
        # le pareti hanno un buco dove c'è la finestra: lo copre l'intonaco? no, l'intonaco resta (vetro e cielo davanti)
# porta d'ingresso: telaio di noce e vetri; porta di fondo (chiusa) a due ante
for xx in (-PE - 0.1, PE + 0.1): arr.scatola(xx, 1.9, LZ - 0.1, 0.2, 3.8, 0.3, M['noce'])
arr.scatola(0, 3.9, LZ - 0.1, 2 * PE + 0.4, 0.3, 0.3, M['noce'])
vet.faccia([(-PE, 0, LZ + 0.05), (PE, 0, LZ + 0.05), (PE, 3.75, LZ + 0.05), (-PE, 3.75, LZ + 0.05)], M['vetro'], (0, 0, -1))
par.faccia([(-PE, 0, LZ + 0.02), (PE, 0, LZ + 0.02), (PE, 3.75, LZ + 0.02), (-PE, 3.75, LZ + 0.02)], M['cielo'], (0, 0, -1))
arr.scatola(0, 1.65, -LZ + 0.08, 2.8, 3.3, 0.1, M['noce']); arr.scatola(0, 3.42, -LZ + 0.12, 3.2, 0.24, 0.2, M['noce'])
for xx in (-0.7, 0.7):
    for yy in (0.9, 2.3): arr.scatola(xx, yy, -LZ + 0.14, 1.0, 1.0, 0.04, M['noce'])
for xx in (-0.12, 0.12): arr.scatola(xx, 1.6, -LZ + 0.18, 0.04, 0.3, 0.04, M['ottone'])

# ------------------------------------------------------------------ ballatoio: soletta, colonne di pietra chiara, ringhiera d'ottone
XI, ZI = LX - DB, LZ - DB
for (x0, x1, z0, z1) in ((-LX, LX, -LZ, -ZI), (-LX, LX, ZI, LZ), (-LX, -XI, -ZI, ZI), (XI, LX, -ZI, ZI)):
    arr.scatola((x0 + x1) / 2, YB - 0.18, (z0 + z1) / 2, x1 - x0, 0.36, z1 - z0, M['pietra'], facce=('-y', '+x', '-x', '+z', '-z'))
    arr.faccia([(x0, YB, z0), (x1, YB, z0), (x1, YB, z1), (x0, YB, z1)], M['parquet'], (0, 1, 0))
COL = [(x, s * ZI) for x in np.arange(-16, 16.1, 4.0) for s in (-1, 1) if abs(x) > 2.1 or True] + [(s * XI, z) for z in (-2.4, 2.4) for s in (-1, 1)]
COL = [(x, z) for (x, z) in COL if not (z > 0 and abs(x) < PE + 0.2)]
for (x, z) in COL:
    arr.scatola(x, (YB - 0.36) / 2, z, 0.44, YB - 0.36, 0.44, M['pietra'])
    arr.scatola(x, YB - 0.46, z, 0.58, 0.16, 0.58, M['pietra']); arr.scatola(x, 0.1, z, 0.58, 0.2, 0.58, M['pietra'])
    POSTI['applique'].append({'x': x, 'y': 3.2, 'z': z})
# ringhiera sul bordo interno
def ringhiera(p0, p1):
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); ux, uz = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L; rot = math.atan2(ux, uz) - math.pi / 2
    mx, mz = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
    arr.scatola(mx, YB + 1.02, mz, L, 0.06, 0.07, M['ottone'], rot=rot)
    arr.scatola(mx, YB + 0.12, mz, L, 0.04, 0.05, M['ottone'], rot=rot)
    n = int(L / 0.22)
    for i in range(n + 1):
        t = i / n; arr.scatola(p0[0] + (p1[0] - p0[0]) * t, YB + 0.57, p0[1] + (p1[1] - p0[1]) * t, 0.022, 0.9, 0.022, M['ottone'], facce=('+x', '-x', '+z', '-z'))
for (a, b) in (((-XI, -ZI), (XI, -ZI)), ((XI, -ZI), (XI, ZI)), ((XI, ZI), (-XI, ZI)), ((-XI, ZI), (-XI, -ZI))): ringhiera(a, b)
# applique d'ottone sulle colonne (verso la sala) e sul piano alto
for a_ in POSTI['applique']:
    x, z = a_['x'], a_['z']; sz = -1 if z > 0 else 1
    if abs(x) > XI - 0.1: zz, xx_ = z, x + (-0.3 if x > 0 else 0.3)
    else: zz, xx_ = z + sz * 0.3, x
    arr.scatola(xx_, 3.2, zz, 0.08, 0.2, 0.08, M['ottone']); arr.cilindro(xx_, 3.42, zz, 0.09, 0.22, M['lampadina'], seg=12)
    a_['x'], a_['z'], a_['y'] = xx_, zz, 3.42
for (ax, c, nn) in PARETI:
    L = lungo(ax)
    for s in ([-17.0, -11.0, -5.0, 5.0, 11.0, 17.0] if ax == 'z' else [-5.5, 0.0, 5.5]):
        if ax == 'z' and any(abs(s - f) < 1.4 for f in FIN): continue
        p = punto(ax, c + nn * 0.5, s, 8.3); arr.cilindro(p[0], p[1], p[2], 0.08, 0.2, M['lampadina'], seg=12)
        POSTI['applique'].append({'x': p[0], 'y': p[1], 'z': p[2]})

# ------------------------------------------------------------------ scale scorrevoli (pareti corte)
for sx in (-1, 1):
    for z in (-3.5, 3.5):
        x = sx * (LX - 0.62)
        for dz in (-0.25, 0.25): arr.scatola(x, 2.1, z + dz, 0.05, 4.4, 0.06, M['noce'], rx=0.0)
        for k in range(12): arr.scatola(x, 0.3 + k * 0.34, z, 0.04, 0.03, 0.5, M['noce'])
        arr.scatola(sx * (LX - 0.46), 4.25, z, 0.03, 0.03, 4.0, M['ottone'])

# ------------------------------------------------------------------ tappeto lungo il percorso centrale e tappeto dell'angolo delle poltrone
arr.faccia([(-1.2, 0.006, LZ - 0.2), (1.2, 0.006, LZ - 0.2), (1.2, 0.006, 1.0), (-1.2, 0.006, 1.0)], M['tappeto'], (0, 1, 0))
for (x0, x1, z0, z1) in ((-1.2, 1.2, LZ - 0.2, LZ - 0.32), (-1.2, 1.2, 1.12, 1.0), (-1.2, -1.08, LZ - 0.2, 1.0), (1.08, 1.2, LZ - 0.2, 1.0)):
    arr.faccia([(x0, 0.008, z0), (x1, 0.008, z0), (x1, 0.008, z1), (x0, 0.008, z1)], M['tappeto_or'], (0, 1, 0))
RX0, RX1, RZ0, RZ1 = 9.6, 14.2, 2.3, 5.9
arr.faccia([(RX0, 0.006, RZ1), (RX1, 0.006, RZ1), (RX1, 0.006, RZ0), (RX0, 0.006, RZ0)], M['tappeto'], (0, 1, 0))
for (x0, x1, z0, z1) in ((RX0, RX1, RZ1 - 0.14, RZ1), (RX0, RX1, RZ0, RZ0 + 0.14), (RX0, RX0 + 0.14, RZ0, RZ1), (RX1 - 0.14, RX1, RZ0, RZ1)):
    arr.faccia([(x0, 0.008, z1), (x1, 0.008, z1), (x1, 0.008, z0), (x0, 0.008, z0)], M['tappeto_or'], (0, 1, 0))

# ------------------------------------------------------------------ tavoli di lettura con le lampade verdi e le sedie
TAVOLI = [(-12.0, -4.4), (-5.5, -4.4), (5.5, -4.4), (-12.0, 3.2), (-5.5, 3.2)]
def sedia(x, z, rot):
    c, s = math.cos(rot), math.sin(rot)
    def P(dx, dz): return (x + dx * c + dz * s, z - dx * s + dz * c)
    for (dx, dz) in ((-0.2, -0.2), (0.2, -0.2), (-0.2, 0.2), (0.2, 0.2)):
        p = P(dx, dz); arr.scatola(p[0], 0.23, p[1], 0.05, 0.46, 0.05, M['noce'], rot=rot)
    p = P(0, 0); arr.scatola(p[0], 0.48, p[1], 0.5, 0.06, 0.5, M['pelle_verde'], rot=rot)
    p = P(0, -0.23); arr.scatola(p[0], 0.82, p[1], 0.5, 0.62, 0.05, M['noce'], rot=rot)
    p = P(0, -0.2); arr.scatola(p[0], 0.84, p[1], 0.4, 0.42, 0.03, M['pelle_verde'], rot=rot)
for (tx, tz) in TAVOLI:
    arr.scatola(tx, 0.74, tz, 2.6, 0.05, 1.1, M['noce']); arr.scatola(tx, 0.66, tz, 2.4, 0.12, 0.95, M['noce'], facce=('+x', '-x', '+z', '-z', '-y'))
    for (dx, dz) in ((-1.15, -0.42), (1.15, -0.42), (-1.15, 0.42), (1.15, 0.42)): arr.scatola(tx + dx, 0.33, tz + dz, 0.08, 0.66, 0.08, M['noce'])
    for dx in (-0.7, 0.7):                                          # lampade da banchiere
        x = tx + dx; arr.scatola(x, 0.78, tz, 0.2, 0.03, 0.14, M['ottone']); arr.cilindro(x, 0.95, tz, 0.012, 0.32, M['ottone'], seg=8)
        arr.scatola(x, 1.12, tz, 0.42, 0.09, 0.17, M['verde']); arr.scatola(x, 1.07, tz, 0.36, 0.01, 0.12, M['lampadina'], facce=('-y',))
        POSTI['lampade'].append({'x': x, 'y': 1.05, 'z': tz})
    for dx in (-0.85, 0.0, 0.85):
        sedia(tx + dx, tz - 0.85, 0.0); sedia(tx + dx, tz + 0.85, math.pi)
# ------------------------------------------------------------------ la vetrina dei tre volumi (al centro)
VX, VZ = 0.0, -0.6
arr.scatola(VX, 0.45, VZ, 2.4, 0.9, 1.1, M['noce']); arr.scatola(VX, 0.06, VZ, 2.5, 0.12, 1.2, M['noce'])
arr.scatola(VX, 0.915, VZ, 2.3, 0.03, 1.0, M['tappeto'], facce=('+y',))
for (dx, dz, w, d) in ((0, -0.5, 2.3, 0.01), (0, 0.5, 2.3, 0.01), (-1.15, 0, 0.01, 1.0), (1.15, 0, 0.01, 1.0)):
    vet.scatola(VX + dx, 0.93 + 0.32, VZ + dz, w, 0.64, d, M['vetro'], facce=(('+z', '-z') if d < 0.1 else ('+x', '-x')))
vet.faccia([(VX - 1.15, 1.57, VZ + 0.5), (VX + 1.15, 1.57, VZ + 0.5), (VX + 1.15, 1.57, VZ - 0.5), (VX - 1.15, 1.57, VZ - 0.5)], M['vetro'], (0, 1, 0))
for sx_ in (-1, 1):
    for sz_ in (-1, 1): arr.scatola(VX + sx_ * 1.15, 1.25, VZ + sz_ * 0.5, 0.03, 0.64, 0.03, M['ottone'])
for i, dx in enumerate((-0.72, 0.0, 0.72)):                         # i tre libri su un leggio, inclinati verso chi guarda
    x = VX + dx; rx = -0.95
    arr.scatola(x, 1.06, VZ + 0.02, 0.5, 0.42, 0.06, M['tappeto'], rx=rx)
    arr.scatola(x, 0.97, VZ - 0.12, 0.4, 0.1, 0.05, M['ottone'])
    cy, cz = 1.06 + 0.032 * -math.sin(rx), VZ + 0.02 + 0.032 * math.cos(rx)
    sch.scatola(x, cy, cz, 0.42, 0.36, 0.002, M['schermo'], rx=rx, facce=('+z',))
    POSTI['schermi'].append({'id': 'libro%d' % (i + 1), 'x': x, 'y': round(cy + 0.003 * -math.sin(rx), 4), 'z': round(cz + 0.003 * math.cos(rx), 4), 'w': 0.42, 'h': 0.36, 'rot': 0.0, 'rx': rx})
# targa della vetrina
arr.scatola(VX, 0.62, VZ + 0.565, 0.9, 0.3, 0.02, M['ottone'])
sch.scatola(VX, 0.62, VZ + 0.577, 0.84, 0.25, 0.002, M['schermo'], facce=('+z',))
POSTI['schermi'].append({'id': 'targa_volumi', 'x': VX, 'y': 0.62, 'z': VZ + 0.58, 'w': 0.84, 'h': 0.25, 'rot': 0.0})
# ------------------------------------------------------------------ angolo delle poltrone, vetrina dell'Alfa Romeo 158, mappamondo
def poltrona(x, z, rot):
    c, s = math.cos(rot), math.sin(rot)
    def P(dx, dz): return (x + dx * c + dz * s, z - dx * s + dz * c)
    p = P(0, 0); arr.scatola(p[0], 0.22, p[1], 1.0, 0.36, 0.9, M['pelle'], rot=rot)
    p = P(0, 0.05); arr.scatola(p[0], 0.46, p[1], 0.66, 0.12, 0.72, M['pelle'], rot=rot)
    p = P(0, -0.36); arr.scatola(p[0], 0.62, p[1], 1.0, 0.8, 0.2, M['pelle'], rot=rot)
    for dx in (-0.4, 0.4): p = P(dx, 0.02); arr.scatola(p[0], 0.55, p[1], 0.22, 0.38, 0.86, M['pelle'], rot=rot)
    for (dx, dz) in ((-0.42, -0.38), (0.42, -0.38), (-0.42, 0.38), (0.42, 0.38)): p = P(dx, dz); arr.scatola(p[0], 0.03, p[1], 0.07, 0.06, 0.07, M['noce'], rot=rot)
poltrona(10.6, 4.1, math.pi / 2); poltrona(13.2, 4.1, -math.pi / 2)
arr.scatola(11.9, 0.44, 4.1, 1.1, 0.06, 0.7, M['noce']); arr.scatola(11.9, 0.22, 4.1, 0.95, 0.38, 0.55, M['noce'], facce=('+x', '-x', '+z', '-z'))
for k, (dx, c_) in enumerate(((-0.25, 'tappeto'), (0.15, 'verde'))): arr.scatola(11.9 + dx, 0.5, 4.1, 0.28, 0.05, 0.36, M[c_], rot=0.3 * k)
CX, CZ = 15.6, 2.0
arr.scatola(CX, 0.45, CZ, 1.0, 0.9, 1.8, M['noce']); arr.scatola(CX, 0.915, CZ, 0.92, 0.03, 1.72, M['tappeto'], facce=('+y',))
for (dx, dz, w, d) in ((0, -0.86, 0.92, 0.01), (0, 0.86, 0.92, 0.01), (-0.46, 0, 0.01, 1.72), (0.46, 0, 0.01, 1.72)):
    vet.scatola(CX + dx, 0.93 + 0.36, CZ + dz, w, 0.72, d, M['vetro'], facce=(('+z', '-z') if d < 0.1 else ('+x', '-x')))
vet.faccia([(CX - 0.46, 1.65, CZ + 0.86), (CX + 0.46, 1.65, CZ + 0.86), (CX + 0.46, 1.65, CZ - 0.86), (CX - 0.46, 1.65, CZ - 0.86)], M['vetro'], (0, 1, 0))
for sx_ in (-1, 1):
    for sz_ in (-1, 1): arr.scatola(CX + sx_ * 0.46, 1.29, CZ + sz_ * 0.86, 0.03, 0.72, 0.03, M['ottone'])
arr.scatola(CX - 0.51, 0.62, CZ, 0.02, 0.3, 0.9, M['ottone'])
sch.scatola(CX - 0.522, 0.62, CZ, 0.84, 0.25, 0.002, M['schermo'], rot=-math.pi / 2, facce=('+z',))
POSTI['schermi'].append({'id': 'targa_alfa', 'x': CX - 0.525, 'y': 0.62, 'z': CZ, 'w': 0.84, 'h': 0.25, 'rot': -math.pi / 2})
POSTI['modelli'] += [{'nome': 'a158', 'x': CX, 'y': 0.93, 'z': CZ, 'rot': 0.0, 's': 0.37, 'pagina': True},
                     {'nome': 'globo', 'x': 10.6, 'y': 0.0, 'z': -1.6, 'rot': 0.5, 's': 1.0, 'pagina': True}]
arr.cilindro(10.6, 0.01, -1.6, 0.55, 0.02, M['nero'], seg=24)                    # ombra a terra del mappamondo (base scura)
# piante (Poly Haven, CC0)
POSTI['modelli'] += [{'nome': 'potted_plant_02', 'x': x, 'y': 0.0, 'z': z, 'rot': r, 's': 1.5} for (x, z, r) in ((-PE - 0.9, LZ - 0.7, 0.3), (PE + 0.9, LZ - 0.7, 1.1), (-2.3, -LZ + 0.7, 2.0), (2.3, -LZ + 0.7, 0.7), (16.9, 5.9, 1.6), (-16.9, -0.2, 0.2))]

# ------------------------------------------------------------------ v2: i leggii delle sezioni dell'archivio, lungo un tappeto trasversale
SEZ_SX = ['anno', 'gare', 'albo', 'testa', 'piloti', 'scuderie', 'piste']
SEZ_DX = ['rec_piloti', 'bagnato', 'rec_scuderie', 'rec_gare', 'nazioni', 'personaggi']
LEGGII = [(sid, -2.6 - 2.4 * i, -0.95) for i, sid in enumerate(SEZ_SX)] + [(sid, x, -0.95) for sid, x in zip(SEZ_DX, (2.6, 4.9, 7.2, 12.8, 15.0, 17.2))]
POSTI['leggii'] = []
for (sid, x, z) in LEGGII:
    arr.scatola(x, 0.03, z, 0.5, 0.06, 0.4, M['noce'])                    # piede
    arr.scatola(x, 0.55, z, 0.09, 1.0, 0.09, M['noce'])                    # colonnina
    rx = -0.95; yy = 1.16                                                  # piano inclinato come i leggii dei tre volumi
    arr.scatola(x, yy, z + 0.02, 0.7, 0.54, 0.05, M['noce'], rx=rx)
    cy, cz = yy + 0.032 * -math.sin(rx), z + 0.02 + 0.032 * math.cos(rx)
    sch.scatola(x, cy, cz, 0.62, 0.46, 0.002, M['schermo'], rx=rx, facce=('+z',))
    POSTI['leggii'].append({'id': 'sez_' + sid, 'x': x, 'z': z})
    POSTI['schermi'].append({'id': 'sez_' + sid, 'x': x, 'y': round(cy + 0.003 * -math.sin(rx), 4), 'z': round(cz + 0.003 * math.cos(rx), 4), 'w': 0.62, 'h': 0.46, 'rot': 0.0, 'rx': rx})
# il tappeto trasversale che unisce i leggii (si innesta su quello dell'ingresso)
TZ0, TZ1 = 0.1, 1.0
arr.faccia([(-17.9, 0.006, TZ1), (17.9, 0.006, TZ1), (17.9, 0.006, TZ0), (-17.9, 0.006, TZ0)], M['tappeto'], (0, 1, 0))
for (x0, x1, z0, z1) in ((-17.9, -1.2, TZ1 - 0.1, TZ1), (1.2, 17.9, TZ1 - 0.1, TZ1), (-17.9, 17.9, TZ0, TZ0 + 0.1), (-17.9, -17.8, TZ0, TZ1), (17.8, 17.9, TZ0, TZ1)):
    arr.faccia([(x0, 0.008, z1), (x1, 0.008, z1), (x1, 0.008, z0), (x0, 0.008, z0)], M['tappeto_or'], (0, 1, 0))

CAMERE = [('ingresso', (0, 1.65, 7.6), (88, 0, 0)), ('balcone', (-14, 6.4, 6.0), (70, 0, -40)), ('poltrone', (7.0, 1.65, 3.0), (86, 0, -70)),
          ('vetrina', (0, 1.65, 2.2), (78, 0, 0)), ('sinistra', (-3, 1.65, 0.0), (86, 0, 90)), ('alto', (0, 8.0, 7.6), (62, 0, 0))]
ANT_MOMENTI = tuple(os.environ.get('ANT', 'giorno,sera').split(','))
GRUPPI = {'pavimento': (2048, 1024), 'pareti': (2048, 2048), 'tetto': (2048, 1024), 'arredo': (4096, 4096)}

def mondo(col, forza):
    w = bpy.data.worlds.new('mondo'); w.use_nodes = True; bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (*col, 1); bg.inputs['Strength'].default_value = forza; sc.world = w
def luci(sera):
    if 'vetri' in bpy.data.objects: bpy.data.objects['vetri'].hide_render = True
    for o in [o for o in bpy.data.objects if o.get('luce')]: bpy.data.objects.remove(o)
    def add(tipo, nome, pos, energia, col, **kw):
        l = bpy.data.lights.new(nome, tipo); l.energy = energia; l.color = col
        for k_, v in kw.items(): setattr(l, k_, v)
        o = bpy.data.objects.new(nome, l); sc.collection.objects.link(o); o.location = B(*pos); o['luce'] = True; return o
    for nm, (gi, se) in (('lucernario', (3.0, 0.4)), ('cielo', (2.5, 0.15)), ('lampadina', (2.0, 9.0))):
        M[nm].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = se if sera else gi
    M['lucernario'].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = ((0.25, 0.32, 0.6, 1) if sera else (0.85, 0.92, 1.0, 1))
    M['cielo'].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = ((0.15, 0.2, 0.45, 1) if sera else (0.8, 0.88, 1.0, 1))
    mondo((0.03, 0.03, 0.04), 0.05)
    a = add('AREA', 'lucernario', (0, HL - 0.05, 0), 26000 if not sera else 900, (0.9, 0.94, 1.0) if not sera else (0.4, 0.5, 0.9), shape='RECTANGLE', size=LUC[1] - LUC[0], size_y=LUC[3] - LUC[2])
    for (f, y, c) in FINESTRE:
        nn = 1 if c < 0 else -1
        o = add('AREA', 'finestra', (f, y, c + nn * 0.1), 1200 if not sera else 60, (0.88, 0.92, 1.0), shape='RECTANGLE', size=FW, size_y=FY1 - FY0)
        d = Vector((0, -nn, 0)) if False else (B(f, y, c + nn * 3) - B(f, y, c)).normalized(); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    o = add('AREA', 'porta', (0, 1.9, LZ + 0.3), 1500 if not sera else 80, (0.9, 0.93, 1.0), shape='RECTANGLE', size=2 * PE, size_y=3.7)
    o.rotation_euler = (B(0, 1.9, 0) - B(0, 1.9, LZ)).normalized().to_track_quat('-Z', 'Y').to_euler()
    for a_ in POSTI['applique']: add('POINT', 'applique', (a_['x'], a_['y'], a_['z']), 45 if not sera else 150, (1.0, 0.78, 0.5), shadow_soft_size=0.1)
    for l_ in POSTI['lampade']: add('POINT', 'lampada', (l_['x'], l_['y'] - 0.04, l_['z']), 8 if not sera else 40, (1.0, 0.8, 0.55), shadow_soft_size=0.05)
    if sera:
        for xx in (-12, -4, 4, 12): add('AREA', 'riemp', (xx, HG - 0.3, 0), 900, (1.0, 0.82, 0.6), shape='RECTANGLE', size=4.0, size_y=10.0)

exec(open(os.path.join(_QUI, '..', 'comune_pipe.py')).read())
