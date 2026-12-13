# Arredo dei musei a sale (Brabham v2, Tyrrell v2): usa le primitive dell'arredo Williams (officina/script/arredo_williams.py, non modificato)
# e i modelli Poly Haven (CC0) scaricati in /home/claude/lavoro_due/ph/mod. Coordinate del sito (three.js: x, y su, z).
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix
sys.path.insert(0, '/home/claude/lavoro/script')
import arredo_williams as AW
AW.PH = '/home/claude/lavoro_due/ph/mod'

LIV = {'L': 'L0'}                 # sala a cui assegnare i pezzi creati da adesso
OST = {}                          # ostacoli per sala: [x, z, r]
STEND = {'n': 0}

def sala(L): LIV['L'] = L
def ost(x, z, r): OST.setdefault(LIV['L'], []).append([round(x, 2), round(z, 2), round(r, 2)])
def _marca(prima):
    for o in AW.PEZZI[prima:]: o['livello'] = LIV['L']
def fai(f, *a, **k):
    n = len(AW.PEZZI); r = f(*a, **k); _marca(n); return r
def ruota(dx, dz, ry):   # vettore locale del pezzo (x a destra, z verso chi guarda = -y Blender) nel sito
    c, s = math.cos(ry), math.sin(ry)
    return dx * c + dz * s, -dx * s + dz * c

def materiali(col_team, col_team2, chiaro=(0.86, 0.86, 0.85)):
    m = AW.mat
    return dict(
        bianco=m('A_bianco', chiaro, 0.42), blu=m('A_blu', col_team, 0.45), bluchiaro=m('A_blu_chiaro', col_team2, 0.4),
        legno=m('A_legno', (0.42, 0.27, 0.15), 0.55), acciaio=m('A_acciaio', (0.55, 0.56, 0.58), 0.35, 0.5), nero=m('A_nero', (0.025, 0.025, 0.028), 0.55),
        gomma=m('A_gomma', (0.018, 0.018, 0.02), 0.85), box=m('A_pav_box', (0.16, 0.17, 0.18), 0.32), giallo=m('A_giallo', (0.85, 0.62, 0.04), 0.5),
        coperta=m('A_coperta', col_team, 0.9), alu=m('A_motore', (0.52, 0.53, 0.55), 0.32, 0.5), motnero=m('A_motore_nero', (0.04, 0.04, 0.045), 0.45),
        rosso=m('A_rosso', (0.55, 0.04, 0.05), 0.45), carbonio=m('A_carbonio', (0.02, 0.02, 0.022), 0.3), cuscino=m('A_cuscino', col_team, 0.85),
        legnoscuro=m('A_legno_scuro', (0.2, 0.12, 0.06), 0.6), legnochiaro=m('A_legno_chiaro', (0.55, 0.38, 0.22), 0.6), verdemacchina=m('A_verde_macchina', (0.18, 0.28, 0.21), 0.45, 0.25),
        cromo=m('L_cromo', (0.8, 0.8, 0.82), 0.12, 0.5), cordone=m('L_cordone', col_team, 0.9), argento=m('L_argento', (0.86, 0.86, 0.88), 0.1, 0.5),
        vetro=m('V_vetro', (0.9, 0.95, 0.97), 0.02, alpha=0.14), schermo=m('S_schermo', (0.0, 0.0, 0.0), 0.3, emis=(0.75, 0.8, 0.9), forza=6.0),
        trombette=m('L_lucido', (0.85, 0.86, 0.88), 0.08, 0.5), scarico=m('L_scarico', (0.25, 0.2, 0.18), 0.35, 0.5),
        c_bianco=m('L_casco_bianco', (0.9, 0.9, 0.9), 0.15), c_blu=m('L_casco_blu', col_team, 0.15), c_rosso=m('L_casco_rosso', (0.7, 0.03, 0.04), 0.15),
        visiera=m('L_visiera', (0.01, 0.01, 0.012), 0.03), l_nero=m('L_nero', (0.02, 0.02, 0.022), 0.5), l_legno=m('L_legno', (0.25, 0.14, 0.07), 0.35),
        pulsanti=m('L_pulsanti', (0.9, 0.55, 0.05), 0.4), alcantara=m('L_alcantara', (0.03, 0.03, 0.035), 0.95),
    )

# ------------------------------------------------------------------ pezzi composti
def paletti_davanti(M, cx, cz, w, d, verso, n=5):
    """fila di paletti con cordoni davanti a una pedana a parete (lunga w lungo x), a 0,75 m dal bordo."""
    zf = cz + verso[1] * (d / 2 + 0.35)
    pts = [(cx - w / 2 - 0.2 + (w + 0.4) * i / (n - 1), zf) for i in range(n)]
    def k(bm):
        for x, z in pts:
            p = AW.B(x, 0, z)
            AW.tornio(bm, [(0.0, 0.0), (0.17, 0.0), (0.17, 0.025), (0.05, 0.05), (0.028, 0.08), (0.028, 0.9), (0.045, 0.93), (0.045, 0.98), (0.0, 1.0)], seg=24, c=(p.x, p.y, 0))
    fai(AW.pezzo, 'paletti', M['cromo'], k, (0, 0, 0))
    def kc(bm):
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
            prev = None
            for i in range(11):
                t = i / 10; x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t; y = 0.9 - 0.16 * math.sin(math.pi * t)
                q = AW.B(x, y, z)
                if prev is not None: AW.tubo(bm, prev, q, 0.022, 8)
                prev = q
    fai(AW.pezzo, 'cordoni', M['cordone'], kc, (0, 0, 0))
    for x, z in pts: ost(x, z, 0.25)

def paletti_isola(M, p, R=None):
    R = R or p['r'] + 0.45
    ang = (40, 85, 130, 175, 220, 265, 310)       # anello aperto davanti al leggio
    n = len(AW.PEZZI); AW.paletti(M, p['x'], p['z'], p['verso'], R, ang); _marca(n)
    a0 = math.atan2(p['verso'][1], p['verso'][0])
    for a in ang: t = a0 + math.radians(a); ost(p['x'] + R * math.cos(t), p['z'] + R * math.sin(t), 0.25)

def vetrina(M, x, z, ry, contenuto):
    fai(AW.vetrina, M, x, z, ry, contenuto); ost(x, z, 0.95)
def ruota_espo(M, x, z, ry): fai(AW.ruota_espo, M, x, z, ry); ost(x, z, 0.75)
def panca(M, x, z, ry):
    fai(AW.panca, M, x, z, ry)
    for t in (-0.8, 0, 0.8):
        dx, dz = ruota(t, 0, ry); ost(x + dx, z + dz, 0.5)
def podio(M, x, z, ry):
    fai(AW.podio, M, x, z, ry)
    for t in (-1.55, 0, 1.55):
        dx, dz = ruota(t, 0, ry); ost(x + dx, z + dz, 0.85)
        dx, dz = ruota(t, -0.95, ry); ost(x + dx, z + dz, 0.6)
def schermo(M, x, z, ry):
    fai(AW.schermo, M, x, z, ry)
    for t in (-1.6, 0, 1.6):
        dx, dz = ruota(t, 0, ry); ost(x + dx, z + dz, 0.5)
def stendardo(M, x, z, yAlto):
    i = STEND['n']; STEND['n'] += 1
    fai(AW.stendardo, M, i, x, z, yAlto)
def pila_gomme(M, x, z, n=4, coperta=True): fai(AW.pila_gomme, M, x, z, n, coperta); ost(x, z, 0.45)
def motore(M, x, z, ry):
    fai(AW.motore, M, x, z, ry)
    for t in (-0.45, 0.45):
        dx, dz = ruota(t, 0, ry); ost(x + dx, z + dz, 0.75)
def alettone(M, x, z, ry):
    fai(AW.alettone, M, x, z, ry)
    for t in (-0.4, 0.4):
        dx, dz = ruota(t, 0, ry); ost(x + dx, z + dz, 0.7)
def importa(nome, pos, ry=0.0, s=1.0, prefisso='A_ph_', r=None):
    n = len(AW.PEZZI); AW.importa(nome, pos, ry, s, prefisso); _marca(n)
    if r: ost(pos[0], pos[2], r)
def pianta(x, z, nome='potted_plant_02', s=2.3): importa(nome, (x, 0, z), ry=x * 0.7, s=s, prefisso='L_ph_', r=0.6)

def angolo_box(M, x0, x1, z0, z1, coperte=True, lato=1):
    """pavimento in resina scura con bordo giallo, cassettiera, carrello degli attrezzi, gomme (con termocoperte se l'epoca le aveva), lavagna."""
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; W, D = abs(x1 - x0), abs(z1 - z0)
    fai(AW.pezzo, 'box_pav', M['box'], lambda bm: AW.box(bm, (0, 0, 0.004), (W, D, 0.008)), (cx, 0, cz))
    def bordo(bm):
        w = 0.1
        for sy in (-1, 1): AW.box(bm, (0, sy * (D / 2 - w / 2), 0.009), (W, w, 0.004))
        for sx in (-1, 1): AW.box(bm, (sx * (W / 2 - w / 2), 0, 0.009), (w, D, 0.004))
    fai(AW.pezzo, 'box_bordo', M['giallo'], bordo, (cx, 0, cz))
    zp = z1 - lato * 0.5          # lungo la parete (lato = +1: la parete è a z1 più grande)
    xa = min(x0, x1)
    def cass(bm):
        AW.box(bm, (0, 0, 0.55), (1.2, 0.6, 1.0), 0.012)
        for i in range(6): AW.box(bm, (0, -0.302, 0.18 + i * 0.15), (1.1, 0.01, 0.006))
    ry = math.pi if lato > 0 else 0.0
    fai(AW.pezzo, 'cassettiera', M['blu'], cass, (xa + 1.2, 0, zp), ry)
    fai(AW.pezzo, 'cassettiera_maniglie', M['acciaio'], lambda bm: [AW.box(bm, (0, -0.31, 0.24 + i * 0.15), (0.6, 0.02, 0.015)) for i in range(6)], (xa + 1.2, 0, zp), ry)
    importa('metal_tool_chest', (xa + 1.2, 1.05, zp), ry=ry); ost(xa + 1.2, zp, 0.75)
    importa('industrial_storage_cart', (xa + 3.4, 0, zp - lato * 0.1), ry=ry, r=0.95)
    importa('metal_toolbox', (xa + 3.0, 0.88, zp - lato * 0.1), ry=ry + 0.3)
    importa('combination_wrench', (xa + 3.9, 0.885, zp), ry=1.2, prefisso='L_ph_'); importa('pliers', (xa + 3.6, 0.885, zp - lato * 0.2), ry=-0.6, prefisso='L_ph_')
    pila_gomme(M, xa + 5.6, zp - lato * 0.1, 4, coperte); pila_gomme(M, xa + 6.45, zp - lato * 0.45, 3, coperte); pila_gomme(M, xa + 7.3, zp - lato * 0.05, 4, False)
    lx, lz = xa + 4.6, zp - lato * 2.4
    fai(AW.pezzo, 'lavagna_asta', M['acciaio'], lambda bm: (AW.tubo(bm, (0, 0, 0.02), (0, 0, 1.3), 0.02), AW.cil(bm, (0, 0, 0.02), 0.22, 0.22, 0.04, 24)), (lx, 0, lz))
    fai(AW.pezzo, 'lavagna_cornice', M['nero'], lambda bm: AW.box(bm, (0, 0.02, 1.75), (0.66, 0.04, 0.92), 0.008), (lx, 0, lz), ry + 0.35)
    p = Matrix.Rotation(ry + 0.35, 4, 'Z') @ Vector((0, -0.002, 1.75))
    fai(AW.pezzo_piano, 'lavagna', AW.mat('T_lavagna', (1, 1, 1), 0.6), 0.6, 0.86, (lx + p.x, p.z, lz - p.y), ry + 0.35)
    ost(lx, lz, 0.45)

def banco(M, x, z, ry, lung=2.4, morsa=True):
    """banco da lavoro di legno con la morsa (Poly Haven) e il pannello forato degli attrezzi dietro."""
    def k(bm):
        AW.box(bm, (0, 0, 0.88), (lung, 0.8, 0.07), 0.006)
        for sx in (-1, 1):
            for sy in (-1, 1): AW.box(bm, (sx * (lung / 2 - 0.1), sy * 0.32, 0.43), (0.08, 0.08, 0.86))
        AW.box(bm, (0, 0, 0.22), (lung - 0.2, 0.7, 0.03))
    fai(AW.pezzo, 'banco', M['legno'], k, (x, 0, z), ry)
    fai(AW.pezzo, 'banco_pannello', M['legnochiaro'], lambda bm: AW.box(bm, (0, 0.42, 1.6), (lung, 0.03, 1.1)), (x, 0, z), ry)
    dx, dz = ruota(lung / 2 - 0.35, 0.15, ry)
    if morsa: importa('bench_vice_01', (x + dx, 0.915, z + dz), ry=ry)
    dx, dz = ruota(-0.4, 0.0, ry); importa('adjustable_wrench', (x + dx, 0.92, z + dz), ry=ry + 0.5, prefisso='L_ph_')
    for t in (-lung / 3, 0, lung / 3):
        dx, dz = ruota(t, 0, ry); ost(x + dx, z + dz, 0.55)

def tavolo_disegno(M, x, z, ry):
    """il tavolo da disegno inclinato (foglio con linee di costruzione e targhetta T_foglio), sgabello e lampada da tavolo (Poly Haven)."""
    def tel(bm):
        for sx in (-0.75, 0.75):
            AW.box(bm, (sx, -0.3, 0.47), (0.06, 0.06, 0.95)); AW.box(bm, (sx, 0.3, 0.6), (0.06, 0.06, 1.2))
    fai(AW.pezzo, 'disegno_gambe', M['nero'], tel, (x, 0, z), ry)
    R = Matrix.Translation((0, 0, 1.08)) @ Matrix.Rotation(math.radians(24), 4, 'X')
    fai(AW.pezzo, 'disegno_piano', M['legnochiaro'], lambda bm: AW.box(bm, (0, 0, 0), (1.7, 1.1, 0.04), M=R), (x, 0, z), ry)
    # il foglio: un piano che segue l'inclinazione
    def fg(bm):
        f = AW.piano(bm, 1.4, 0.9, (0, 0, 0))
        bmesh.ops.transform(bm, matrix=Matrix.Translation((0, 0, 1.08)) @ Matrix.Rotation(math.radians(24), 4, 'X') @ Matrix.Translation((0, 0, 0.025)) @ Matrix.Rotation(math.radians(-90), 4, 'X'), verts=bm.verts)
    fai(AW.pezzo, 'disegno_foglio', AW.mat('T_foglio', (1, 1, 1), 0.8), fg, (x, 0, z), ry, uv_fatte=True)
    dx, dz = ruota(0.0, 0.85, ry); importa('metal_stool_02', (x + dx, 0, z + dz), ry=ry)
    dx, dz = ruota(0.7, -0.35, ry); importa('desk_lamp_arm_01', (x + dx, 1.3, z + dz), ry=ry + 2.6, prefisso='L_ph_')
    ost(x, z, 1.0)

def scaffale(M, x, z, ry, lung=2.0, alto=2.2, colore='legno'):
    def k(bm):
        for sx in (-1, 1): AW.box(bm, (sx * lung / 2, 0, alto / 2), (0.05, 0.5, alto))
        for i in range(4): AW.box(bm, (0, 0, 0.15 + i * (alto - 0.2) / 3.4), (lung, 0.5, 0.03))
    fai(AW.pezzo, 'scaffale', M[colore], k, (x, 0, z), ry)
    def scatole(bm):
        for i in range(4):
            y = 0.15 + i * (alto - 0.2) / 3.4
            for j in range(5):
                if (i * 5 + j) % 4 == 3: continue
                w = 0.2 + ((i * 7 + j * 3) % 5) * 0.05; h = 0.15 + ((i * 3 + j * 5) % 4) * 0.07
                AW.box(bm, (-lung / 2 + 0.25 + j * lung / 5.2, 0, y + h / 2 + 0.015), (w, 0.32, h))
    fai(AW.pezzo, 'scaffale_scatole', AW.mat('A_scatole', (0.55, 0.45, 0.3), 0.8), scatole, (x, 0, z), ry)
    for t in (-lung / 3, lung / 3):
        dx, dz = ruota(t, 0, ry); ost(x + dx, z + dz, 0.45)
