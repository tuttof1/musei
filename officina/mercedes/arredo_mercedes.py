# Arredo della sala del museo Mercedes (v4): moderno, acciaio, nero lucido e verde acqua; la W196 al posto d'onore (isola C1).
# Stessi nomi dei materiali del Williams v4: A_ = cotto, T_ = cotto con disegno del sito, L_ = libero, V_ = vetro, S_ = schermo.
# Coordinate come nel sito (three.js). La sala è un'ellisse: semiassi EA (x) ed EC (z), centro z = EZC, tagliata a z = EZMAX (ascensore).
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'mclaren'))
import arredo_base as AB
from arredo_base import mat, box, cil, tubo, tornio, pezzo, pezzo_piano, importa, B, verso, PEZZI
import arredo_mclaren as AM          # pezzi comuni (paletti, motori, panche, podio, schermo, monitor...) con i loro ostacoli
from arredo_mclaren import ost, OST

TEAL = (0.0, 0.36, 0.33); NERO = (0.018, 0.018, 0.02); ARGENTO = (0.55, 0.56, 0.58); BIANCO = (0.86, 0.86, 0.85)
def materiali():
    return dict(
        bianco=mat('A_bianco', BIANCO, 0.4), blu=mat('A_prim', NERO, 0.22), bluchiaro=mat('A_acc', TEAL, 0.35), sec=mat('A_sec', ARGENTO, 0.3, 0.45),
        legno=mat('A_legno', (0.42, 0.27, 0.15), 0.55), acciaio=mat('A_acciaio', (0.55, 0.56, 0.58), 0.3, 0.5), nero=mat('A_nero', NERO, 0.45),
        gomma=mat('A_gomma', (0.018, 0.018, 0.02), 0.85), box=mat('A_pav_box', (0.1, 0.105, 0.11), 0.25), giallo=mat('A_giallo', (0.85, 0.62, 0.04), 0.5),
        coperta=mat('A_coperta', NERO, 0.9), alu=mat('A_motore', (0.52, 0.53, 0.55), 0.32, 0.5), motnero=mat('A_motore_nero', (0.04, 0.04, 0.045), 0.45),
        rosso=mat('A_rosso', (0.62, 0.0, 0.012), 0.45), carbonio=mat('A_carbonio', (0.02, 0.02, 0.022), 0.3), oro=mat('A_oro', (0.75, 0.52, 0.18), 0.3, 0.5),
        cuscino=mat('A_cuscino', (0.03, 0.03, 0.033), 0.6),
        cromo=mat('L_cromo', (0.8, 0.8, 0.82), 0.12, 0.5), cordone=mat('L_cordone', TEAL, 0.85), argento=mat('L_argento', (0.86, 0.86, 0.88), 0.1, 0.5),
        vetro=mat('V_vetro', (0.9, 0.95, 0.97), 0.02, alpha=0.14), schermo=mat('S_schermo', (0.0, 0.0, 0.0), 0.3, emis=(0.75, 0.8, 0.9), forza=6.0),
        trombette=mat('L_lucido', (0.85, 0.86, 0.88), 0.08, 0.5), scarico=mat('L_scarico', (0.25, 0.2, 0.18), 0.35, 0.5),
        c_bianco=mat('L_casco_bianco', (0.9, 0.9, 0.9), 0.15), c_blu=mat('L_casco_1', ARGENTO, 0.15), c_rosso=mat('L_casco_2', TEAL, 0.15),
        visiera=mat('L_visiera', (0.01, 0.01, 0.012), 0.03), l_nero=mat('L_nero', (0.02, 0.02, 0.022), 0.5), l_legno=mat('L_legno', (0.25, 0.14, 0.07), 0.35),
        pulsanti=mat('L_pulsanti', (0.0, 0.6, 0.55), 0.4), alcantara=mat('L_alcantara', (0.03, 0.03, 0.035), 0.95), pelle=mat('L_pelle', (0.05, 0.03, 0.02), 0.6),
    )

def corona(M, x, z, R=3.1, y0=5.5, y1=6.4):
    """anello d'onore appeso sopra la W196: fascia nera con la scritta disegnata dal sito (T_corona), bordi in acciaio, quattro cavi"""
    def fascia(bm):
        n = 96; uv = bm.loops.layers.uv.verify()
        for i in range(n):
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            vs = [bm.verts.new(B(x + R * math.cos(a), y, z - R * math.sin(a))) for a, y in ((a0, y0), (a1, y0), (a1, y1), (a0, y1))]
            f = bm.faces.new(vs)
            for l, t in zip(f.loops, ((i / n * 2, 1), ((i + 1) / n * 2, 1), ((i + 1) / n * 2, 0), (i / n * 2, 0))): l[uv].uv = (t[0] % 2.0001 if False else t[0], t[1])
            vs2 = [bm.verts.new(B(x + (R - 0.02) * math.cos(a), y, z - (R - 0.02) * math.sin(a))) for a, y in ((a1, y0), (a0, y0), (a0, y1), (a1, y1))]
            f2 = bm.faces.new(vs2)
            for l, t in zip(f2.loops, (((i + 1) / n * 2, 1), (i / n * 2, 1), (i / n * 2, 0), ((i + 1) / n * 2, 0))): l[uv].uv = t
    o = pezzo('corona', mat('T_corona', (1, 1, 1), 0.4), fascia, (0, 0, 0), uv_fatte=True)
    def bordi(bm):
        for y in (y0, y1):
            prima = set(bm.verts)
            g = bmesh.ops.create_circle(bm, cap_ends=False, segments=10, radius=0.035, matrix=Matrix.Translation((R, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
            bmesh.ops.spin(bm, geom=g['verts'] + list({e for v in g['verts'] for e in v.link_edges}), cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=96, use_merge=True)
            bmesh.ops.transform(bm, matrix=Matrix.Translation(B(x, y, z)), verts=[v for v in bm.verts if v not in prima])
        for a in (0.4, 0.4 + math.pi / 2, 0.4 + math.pi, 0.4 + 3 * math.pi / 2):
            tubo(bm, B(x + R * math.cos(a), y1, z - R * math.sin(a)), B(x + R * math.cos(a), 7.98, z - R * math.sin(a)), 0.006, 6)
    pezzo('corona_bordi', M['acciaio'], bordi, (0, 0, 0))

def costruisci_arredo(D, k='sala'):
    M = materiali()
    EA, EC, EZC, EZMAX = D['ellisse']
    P = D['posti']
    def muro(x, z, m):          # porta il punto verso la parete, a m metri da essa (lungo il raggio dal centro)
        dx, dz = x, z - EZC; v = (dx / (EA - m)) ** 2 + (dz / (EC - m)) ** 2; s = 1 / math.sqrt(v)
        return dx * s, EZC + dz * s
    def dentro(x, z): return (0 - x, EZC - z)
    def gap(a, b, m=1.7):
        x, z = (P[a]['x'] + P[b]['x']) / 2, (P[a]['z'] + P[b]['z']) / 2; return muro(x, z, m)
    ry_c = lambda x, z: verso(*dentro(x, z))
    # posto d'onore: paletti a mezzo giro davanti alla W196, corona appesa, (la luce più forte è nella cottura)
    c1 = P['C1']; Rp = c1['r'] + 1.25
    AB.paletti(M, c1['x'], c1['z'], (0.0, 1.0), R=Rp, angoli=(-80, -53, -27, 0, 27, 53, 80))
    for a in (-80, -53, -27, 0, 27, 53, 80):
        t = math.atan2(1.0, 0.0) + math.radians(a); ost(c1['x'] + Rp * math.cos(t), c1['z'] + Rp * math.sin(t), 0.25)
    corona(M, c1['x'], c1['z'])
    # paletti davanti alle pedane delle vetture lungo la parete
    for n in ('W1', 'W2', 'W3', 'E1'):
        p = P[n]; d = dentro(p['x'], p['z']); l = math.hypot(*d); d = (d[0] / l, d[1] / l)
        AM.paletti_linea(M, p['x'], p['z'], d, 5.4, p['r'] + 0.9)
    # nelle pause tra le pedane della parete
    x, z = gap('E1', 'E2'); AM.vetrina_p(M, x, z, ry_c(x, z), AB.casco)
    x, z = gap('E2', 'E3', 2.6); AM.schermo(M, x, z, ry_c(x, z), 3.6)
    x, z = gap('E3', 'E4', 2.2); AM.motore_v(M, x, z, ry_c(x, z) + math.pi / 2, 3, 45, 'carbonio', True)
    x, z = gap('E4', 'E5'); AM.vetrina_p(M, x, z, ry_c(x, z), AB.trofeo)
    x, z = gap('W1', 'W2'); AM.vetrina_p(M, x, z, ry_c(x, z), AM.volante_tondo)
    x, z = gap('W2', 'W3', 2.0); AM.alettone_mod(M, x, z, ry_c(x, z))
    x, z = gap('W3', 'W4', 2.4); AM.monitor_box(M, 'mer', x, z, ry_c(x, z))
    x, z = gap('W4', 'W5', 1.6); AB.ruota_espo(M, x, z, ry_c(x, z)); ost(x, z, 0.8)
    # pile di gomme accanto al banco dei box
    xa, za = gap('W3', 'W4', 1.2); d = dentro(xa, za); l = math.hypot(*d); tx, tz = -d[1] / l, d[0] / l
    for s, n in ((-2.1, 4), (2.1, 3)): AM.pila(M, xa + tx * s, za + tz * s, n, True)
    # podio dei campioni in fondo alla sala, verso chi arriva
    AM.podio(M, 'mer', 0.0, -35.6, verso(0.0, 1.0))
    # panche e stendardi tra le isole e le pedane della parete
    for x in (-8.6, 8.6):
        AM.panca(M, x, -10.0, verso(1.0, 0.0))
    for i, (x, z) in enumerate(((-6.8, -3.0), (6.8, -3.0), (-6.8, -17.0), (6.8, -17.0))):
        AM.stendardo(M, f'stendardo_mer_{i}', x, z, 7.2, verso(0.0, 1.0))
    # piante ai lati dell'ascensore e in fondo
    for x, z in ((-4.6, 17.2), (4.6, 17.2), (-5.2, -37.4), (5.2, -37.4)): AM.pianta(x, z)
    for o in PEZZI:
        nm = o.active_material.name if o.active_material else ''
        o['gruppo'] = 'arredo' if nm.startswith(('A_', 'T_')) else 'libero'
        o['contesto'] = False
    return PEZZI, OST
