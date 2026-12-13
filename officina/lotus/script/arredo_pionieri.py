# Arredo del museo dei Pionieri v2 (1950-1960), cotto con la luce delle sale: club inglese anni Cinquanta.
# Paletti d'ottone con cordoni di velluto davanti alle nicchie, vetrine di noce con il telaio d'ottone (casco di pelle con gli occhialoni,
# volante di legno, coppa), motore a otto cilindri in linea, ruota a raggi, un angolo dei box d'epoca, salotti di pelle, stendardi di velluto.
# Coordinate come nel sito (three.js): sale lungo x (0-40, 40-80, 80-120), z da 0 (parete nord) a 24 (parete sud).
import math, bpy
import arredo_comune as A
from arredo_comune import mat, pezzo, box, cil, tubo, tornio, importa, verso

D = 24.0
TEX = '/home/claude/lavoro/ph/tex'

def mat_trama(nome, cartella, rough=0.55, tinta=(1, 1, 1)):
    """materiale cotto con la trama di Poly Haven (colore e rilievo): finisce nel glb dell'arredo"""
    if nome in A.MATS: return A.MATS[nome]
    m = bpy.data.materials.new(nome); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes.get('Principled BSDF')
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{TEX}/{cartella}/diff.jpg')
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    A.MATS[nome] = m; return m

def materiali():
    return dict(
        blu=mat('A_noce', (0.16, 0.085, 0.04), 0.4), bianco=mat('A_panno_verde', (0.04, 0.12, 0.06), 0.9), legno=mat('A_legno', (0.36, 0.22, 0.11), 0.55),
        acciaio=mat('A_acciaio', (0.5, 0.5, 0.5), 0.35, 0.5), nero=mat('A_nero', (0.025, 0.025, 0.028), 0.55), gomma=mat('A_gomma', (0.02, 0.02, 0.022), 0.85),
        alu=mat('A_motore', (0.5, 0.5, 0.52), 0.32, 0.5), motrosso=mat('A_camme_rosse', (0.45, 0.03, 0.025), 0.4), scarico=mat('L_scarico', (0.3, 0.24, 0.2), 0.35, 0.5),
        pelle=mat_trama('A_pelle', 'brown_leather', 0.5, (0.75, 0.55, 0.42)), cuscino=mat('A_velluto', (0.3, 0.03, 0.03), 0.9),
        cromo=mat('L_ottone', (0.78, 0.6, 0.28), 0.2, 0.5), cordone=mat('L_velluto', (0.35, 0.025, 0.035), 0.9), l_ottone=mat('L_ottone', (0.78, 0.6, 0.28), 0.2, 0.5),
        argento=mat('L_argento', (0.86, 0.86, 0.88), 0.1, 0.5), l_cromo2=mat('L_cromo', (0.8, 0.8, 0.82), 0.12, 0.5),
        vetro=mat('V_vetro', (0.9, 0.95, 0.97), 0.02, alpha=0.14), visiera=mat('L_lente', (0.05, 0.07, 0.07), 0.03),
        l_nero=mat('L_nero', (0.02, 0.02, 0.022), 0.5), l_legno=mat('L_legno', (0.3, 0.16, 0.07), 0.35), l_pelle=mat('L_pelle_scura', (0.09, 0.045, 0.02), 0.6),
        c_guscio=mat('L_casco_pelle', (0.32, 0.17, 0.08), 0.45), c_fascia=mat('L_casco_cuoio', (0.12, 0.06, 0.025), 0.5),
    )

OST = {}
def ost(L, x, z, r, h=1.0): OST.setdefault(L, []).append([round(x, 3), round(z, 3), round(r, 3), h])
def ost_linea(L, pts, r=0.14, passo=0.45, h=1.0):
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, z1 - z0) / passo))
        for i in range(n + 1): ost(L, x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n, r, h)

# ---------------------------------------------------------------- mobili da club (costruiti qui; pelle con la trama di Poly Haven)
def divano(M, L, x, z, ry):
    def k(bm):
        box(bm, (0, 0, 0.21), (2.2, 0.95, 0.42), 0.03)                   # seduta
        box(bm, (0, 0.38, 0.62), (2.2, 0.22, 0.5), 0.05)                 # schienale
        for s in (-1, 1):
            box(bm, (s * 1.05, 0, 0.3), (0.3, 0.95, 0.45), 0.03)
            cil(bm, (s * 1.05, 0, 0.6), 0.17, 0.17, 0.95, 24, asse='y')  # braccioli a rullo
        for i in range(3): box(bm, (-0.7 + i * 0.7, -0.05, 0.48), (0.66, 0.7, 0.14), 0.04)
    pezzo('divano', M['pelle'], k, (x, 0, z), ry)
    pezzo('divano_piedi', M['blu'], lambda bm: [cil(bm, (sx, sy, 0.03), 0.04, 0.03, 0.06, 12) for sx in (-1.0, 1.0) for sy in (-0.38, 0.38)], (x, 0, z), ry)
    c, s_ = math.cos(ry), math.sin(ry)
    for d in (-0.8, 0.0, 0.8): ost(L, x + d * c, z - d * s_, 0.6, 0.9)

def poltrona(M, L, x, z, ry):
    def k(bm):
        box(bm, (0, 0, 0.21), (0.95, 0.9, 0.42), 0.03); box(bm, (0, 0.35, 0.62), (0.95, 0.2, 0.5), 0.05)
        for s in (-1, 1): box(bm, (s * 0.42, 0, 0.31), (0.2, 0.9, 0.62), 0.04)
        box(bm, (0, -0.05, 0.47), (0.6, 0.72, 0.12), 0.04)
    pezzo('poltrona', M['pelle'], k, (x, 0, z), ry)
    ost(L, x, z, 0.6, 0.9)

def tavolino(M, L, x, z, vaso=True):
    def k(bm):
        cil(bm, (0, 0, 0.555), 0.42, 0.42, 0.05, 40)
        cil(bm, (0, 0, 0.27), 0.05, 0.08, 0.53, 16)
        for a in range(3):
            t = a * 2 * math.pi / 3; tubo(bm, (0, 0, 0.06), (0.32 * math.cos(t), 0.32 * math.sin(t), 0.01), 0.03, 8)
    pezzo('tavolino', M['blu'], k, (x, 0, z))
    if vaso: importa('brass_vase_01', (x + 0.12, 0.58, z), ry=x, s=1.0, prefisso='L_ph_')
    ost(L, x, z, 0.5, 0.8)

def salotto(M, L, x, z, verso_ry):
    """divano e poltrona attorno a un tavolino, rivolti verso la rotonda"""
    c, s_ = math.cos(verso_ry), math.sin(verso_ry)
    # fronte del divano (-y locale) = (sin ry, cos ry) nel sito
    fx, fz = math.sin(verso_ry), math.cos(verso_ry)
    divano(M, L, x, z, verso_ry)
    tavolino(M, L, x + fx * 1.25, z + fz * 1.25)
    poltrona(M, L, x + fx * 1.4 + c * 1.6, z + fz * 1.4 - s_ * 1.6, verso_ry - math.pi / 2)

def stendardo_velluto(M, nome, x, z):
    A.stendardo2(M, nome, x, z, 0.0, 7.45, w=1.5, h=2.8, ytop=6.9, asta='l_ottone')

def box_epoca(M, L, x, z):
    """angolo dei box anni Cinquanta: cassa di legno, tanica, oliatore, gomme usate, lavagna"""
    importa('wooden_crate_01', (x - 1.3, 0, z + 0.2), ry=0.15)
    importa('metal_jerrycan', (x - 0.4, 0, z + 0.45), ry=-0.4)
    importa('small_oil_can_01', (x - 1.3, 0.6, z + 0.1), ry=0.8, prefisso='L_ph_')
    importa('old_tyre', (x + 0.6, 0, z + 0.3), ry=0.3)
    importa('old_tyre', (x + 0.6, 0.2, z + 0.3), ry=1.3)
    importa('standing_chalkboard_01', (x + 1.6, 0, z - 0.1), ry=math.pi + 0.2)
    for dx, r in ((-1.3, 0.5), (-0.4, 0.35), (0.6, 0.5), (1.6, 0.5)): ost(L, x + dx, z + 0.2, r, 1.2)

def costruisci(posti):
    pezzi = {}
    def raccogli(L):
        nuovi = [o for o in A.PEZZI if not o.get('_sala')]
        for o in nuovi: o['_sala'] = L
        pezzi.setdefault(L, []).extend(nuovi)
    M = materiali()
    for k in range(3):
        L, x0 = 'L%d' % k, 40.0 * k
        # paletti davanti alle nicchie (non davanti alla nicchia grafica)
        for nome, p in posti.items():
            if p['livello'] != k or p['forma'] != 'rett': continue
            zf = 2.3 if p['verso'][1] > 0 else D - 2.3
            pts = [(p['x'] - 3.4 + 6.8 * i / 3, zf) for i in range(4)]
            A.paletti_fila(M, pts); ost_linea(L, pts)
        # vetrine e pezzi tra le nicchie
        xc = x0 + 20.0
        if k == 0:
            A.vetrina(M, xc, 1.35, 0.0, lambda M, x, z, ry: A.casco_aperto(M, x, z, ry))
            A.vetrina(M, xc, D - 1.35, math.pi, A.volante_legno)
            ost(L, xc, 1.35, 0.95, 1.7); ost(L, xc, D - 1.35, 0.95, 1.7)
        if k == 1:
            A.motore_linea(M, xc, 1.5, 0.0); ost(L, xc - 0.45, 1.5, 0.75, 1.2); ost(L, xc + 0.45, 1.5, 0.75, 1.2)
            A.ruota_raggi(M, xc, D - 1.45, math.pi); ost(L, xc, D - 1.45, 0.7, 1.0)
        if k == 2:
            A.vetrina(M, xc, 1.35, 0.0, A.trofeo); ost(L, xc, 1.35, 0.95, 1.7)
            box_epoca(M, L, xc, D - 1.3)
        # salotti negli angoli, rivolti verso la rotonda
        for (sx, sz) in [(x0 + 3.4, 3.6), (x0 + 36.6, D - 3.6)]:
            ry = verso(xc - sx, 12.0 - sz)
            salotto(M, L, sx, sz, ry)
        # piante
        for (px, pz) in [(x0 + 1.1, D - 1.1), (x0 + 38.9, 1.1)]:
            importa('potted_plant_02', (px, 0, pz), ry=px + pz, s=2.0, prefisso='L_ph_'); ost(L, px, pz, 0.55, 1.5)
        # stendardi di velluto appesi al soffitto
        stendardo_velluto(M, 'stendardo_L%da' % k, x0 + 13.5, 5.2)
        stendardo_velluto(M, 'stendardo_L%db' % k, x0 + 26.5, D - 5.2)
        raccogli(L)
    for L, lista in pezzi.items(): A.finisci(lista)
    return pezzi, OST
