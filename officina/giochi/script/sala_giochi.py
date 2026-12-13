# Sala giochi «Tutto F1» (giochi-v1): costruisce la sala 22 x 16 m (h 7 m) con tutto l'arredo in Blender,
# cuoce la luce (Cycles CPU) per uno scenario (giorno | sera) e salva:
#   sala_grezza.glb  (geometria, UV0 = disegni / metri, UV1 «lm» = mappa di luce, materiali con i nomi che il sito riconosce)
#   lm_<gruppo>_<scenario>.npy  (luce float, senza il colore dei materiali)
# Uso: python3 sala_giochi.py -- giorno|sera cartella [campioni]   (ANTEPRIMA=1: solo una foto di controllo, niente cottura)
# Coordinate come nel sito (three.js): x da ovest (-11) a est (+11), z da nord (-8, parete di fondo) a sud (+8, vetrata d'ingresso), y in alto.
import bpy, bmesh, json, math, sys, os
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['sera', '/tmp/giochi']
SCEN = argv[0]; OUT = argv[1]; SAMPLES = int(argv[2]) if len(argv) > 2 else 96
ANTE = os.environ.get('ANTEPRIMA') == '1'
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
PH = os.environ.get('PH', '/home/claude/musei/officina/ph/mod')

def B(x, y, z): return Vector((x, -z, y))

XH, ZH, HE, HR = 11.0, 8.0, 4.5, 7.0          # mezza larghezza, mezza profondità, gronda, colmo
GIORNO = SCEN == 'giorno'

# ------------------------------------------------------------------ materiali (per la luce: colore = rimbalzo; i nomi li legge il sito)
MAT = {}
def mat(nome, col, rough=0.6, emis=None, forza=0.0, metal=0.0):
    if nome in MAT: return MAT[nome]
    m = bpy.data.materials.new(nome); m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = min(metal, 0.5)
    if emis is not None:
        b.inputs['Emission Color'].default_value = (*emis, 1); b.inputs['Emission Strength'].default_value = forza
    MAT[nome] = m; return m

# forza delle sorgenti: di sera neon e schermi sono le sole luci
NEON = 55.0 if not GIORNO else 22.0
SCR = 5.0
FUC, AZZ, GIA = (1.0, 0.0, 0.8), (0.0, 0.9, 1.0), (1.0, 0.85, 0.0)

# ------------------------------------------------------------------ costruttore con UV0 (disegni) opzionale per faccia
class Ogg:
    def __init__(s, nome, m, gruppo):
        s.nome, s.m, s.gruppo, s.bm = nome, m, gruppo, bmesh.new(); s.uvl = s.bm.loops.layers.uv.new('UVMap'); s.uvfatte = []
    def faccia(s, pts, norm=None, uv=None):
        vs = [s.bm.verts.new(B(*p)) for p in pts]
        f = s.bm.faces.new(vs)
        f.normal_update()
        if norm is not None and f.normal.dot(B(*norm)) < 0:
            f.normal_flip()
            if uv is not None: uv = [uv[0]] + uv[1:][::-1]
        if uv is not None:
            loops = list(f.loops)
            # dopo un capovolgimento l'ordine dei loop cambia: assegna per vertice
            mp = {id(v): u for v, u in zip(vs, uv)}
            for l in loops: l[s.uvl].uv = mp[id(l.vert)]
            s.uvfatte.append(f)
        return f
    def quad(s, a, b, c, d, norm=None, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
        return s.faccia([a, b, c, d], norm, list(uv) if uv is not None else None)
    def scatola(s, cx, cy, cz, w, h, d, rot=0.0, facce=('+x', '-x', '+y', '-y', '+z', '-z'), M=None):
        c, sn = math.cos(rot), math.sin(rot)
        def p(dx, dy, dz):
            q = (cx + dx * c + dz * sn, cy + dy, cz - dx * sn + dz * c)
            return M(q) if M else q
        hw, hh, hd = w / 2, h / 2, d / 2
        F = {'+x': [(hw, -hh, -hd), (hw, -hh, hd), (hw, hh, hd), (hw, hh, -hd)], '-x': [(-hw, -hh, hd), (-hw, -hh, -hd), (-hw, hh, -hd), (-hw, hh, hd)],
             '+y': [(-hw, hh, -hd), (hw, hh, -hd), (hw, hh, hd), (-hw, hh, hd)], '-y': [(-hw, -hh, hd), (hw, -hh, hd), (hw, -hh, -hd), (-hw, -hh, -hd)],
             '+z': [(-hw, -hh, hd), (hw, -hh, hd), (hw, hh, hd), (-hw, hh, hd)], '-z': [(hw, -hh, -hd), (-hw, -hh, -hd), (-hw, hh, -hd), (hw, hh, -hd)]}
        N = {'+x': (1, 0, 0), '-x': (-1, 0, 0), '+y': (0, 1, 0), '-y': (0, -1, 0), '+z': (0, 0, 1), '-z': (0, 0, -1)}
        for k in facce:
            pts = [p(*v) for v in F[k]]
            n = N[k]; nn = (n[0] * c + n[2] * sn, n[1], -n[0] * sn + n[2] * c)
            if M: o = M((0, 0, 0)); t = M(nn); nn = (t[0] - o[0], t[1] - o[1], t[2] - o[2])
            s.faccia(pts, nn)
    def cilindro(s, cx, cz, r, y0, y1, n=32, sopra=True, sotto=False, M=None):
        P = lambda q: M(q) if M else q
        ring = lambda y: [P((cx + r * math.cos(2 * math.pi * i / n), y, cz - r * math.sin(2 * math.pi * i / n))) for i in range(n)]
        t, b = ring(y1), ring(y0)
        up = (0, 1, 0)
        if M: o = M((0, 0, 0)); u = M((0, 1, 0)); up = (u[0] - o[0], u[1] - o[1], u[2] - o[2])
        if sopra: s.faccia(t, up)
        if sotto: s.faccia(b[::-1], (-up[0], -up[1], -up[2]))
        cc = P((cx, (y0 + y1) / 2, cz))
        for i in range(n):
            j = (i + 1) % n; mx = [(b[i][k] + b[j][k] + t[i][k] + t[j][k]) / 4 for k in range(3)]
            s.faccia([b[i], b[j], t[j], t[i]], (mx[0] - cc[0], 0 if not M else mx[1] - cc[1], mx[2] - cc[2]))
    def fatto(s):
        bmesh.ops.remove_doubles(s.bm, verts=s.bm.verts, dist=0.0003)
        me = bpy.data.meshes.new(s.nome); s.bm.to_mesh(me); s.bm.free()
        o = bpy.data.objects.new(s.nome, me); sc.collection.objects.link(o)
        me.materials.append(s.m); o['gruppo'] = s.gruppo; o['uv_disegno'] = 1 if s.uvfatte else 0
        return o

OGG = {}
def ogg(nome, m, gruppo):
    if nome not in OGG: OGG[nome] = Ogg(nome, m, gruppo)
    return OGG[nome]

def trasf(x0, z0, rot):
    """matrice locale -> sala: rot = angolo attorno a y (0 = la macchina guarda verso +z, cioè verso sud)."""
    c, s_ = math.cos(rot), math.sin(rot)
    return lambda q: (x0 + q[0] * c + q[2] * s_, q[1], z0 - q[0] * s_ + q[2] * c)

# ------------------------------------------------------------------ materiali della sala
mMoq = mat('moquette', (0.035, 0.035, 0.06), 0.95)
mPar = mat('pannello_scuro', (0.05, 0.052, 0.06), 0.35)
mZoc = mat('zoccolo', (0.02, 0.02, 0.022), 0.5)
mTetto = mat('tetto', (0.07, 0.07, 0.075), 0.7)
mCap = mat('capriata', (0.03, 0.03, 0.032), 0.45, metal=0.4)
mInf = mat('infisso', (0.04, 0.04, 0.045), 0.4, metal=0.4)
mEst = mat('esterno', (0.42, 0.41, 0.39), 0.8)

# ------------------------------------------------------------------ sala: pavimento, pareti con vetrata, tetto a due falde, capriate
pav = ogg('pavimento', mMoq, 'pavimento')
NX, NZ = 22, 16
for i in range(NX):
    for j in range(NZ):
        x0, x1 = -XH + i * 2 * XH / NX, -XH + (i + 1) * 2 * XH / NX; z0, z1 = -ZH + j * 2 * ZH / NZ, -ZH + (j + 1) * 2 * ZH / NZ
        pav.faccia([(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)], (0, 1, 0))

par = ogg('pareti', mPar, 'pareti'); zoc = ogg('zoccolo', mZoc, 'pareti'); inf = ogg('infissi', mInf, 'pareti')
def muro(xa, za, xb, zb, y0, y1, n):
    if y1 > y0 + 1e-4: par.faccia([(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)], n)
# nord (fondo), ovest, est: pieni fino alla gronda, con zoccolo scuro
for (xa, za, xb, zb, n) in ((-XH, -ZH, XH, -ZH, (0, 0, 1)), (-XH, ZH, -XH, -ZH, (1, 0, 0)), (XH, -ZH, XH, ZH, (-1, 0, 0))):
    zoc.faccia([(xa, 0, za), (xb, 0, zb), (xb, 0.12, zb), (xa, 0.12, za)], n); muro(xa, za, xb, zb, 0.12, HE, n)
# sud: vetrata d'ingresso. Porta doppia al centro (2,4 x 2,8), vetrate da x 1,6 a 10 (h 0,5 - 3,6)
VD, VH, V0, V1, VX0, VX1 = 1.3, 2.8, 0.5, 3.6, 1.7, 9.9
def sud(xa, xb, ya, yb): par.faccia([(xa, ya, ZH), (xb, ya, ZH), (xb, yb, ZH), (xa, yb, ZH)], (0, 0, -1))
for sgn in (-1, 1):
    a, b = sorted((sgn * VD, sgn * VX0)); sud(a, b, VH, HE)
    a, b = sorted((sgn * VX0, sgn * VX1)); sud(a, b, 0, V0); sud(a, b, V1, HE)
    a, b = sorted((sgn * VX1, sgn * XH)); sud(a, b, 0, HE)
    a, b = sorted((sgn * VD, sgn * VX0)); sud(a, b, 0, VH)
sud(-VD, VD, VH, HE)
# spessore dei vani (0,25 m) e montanti degli infissi
T = 0.25
for (xa, xb, ya, yb) in [(-VX1, -VX0, V0, V1), (VX0, VX1, V0, V1), (-VD, VD, 0, VH)]:
    par.faccia([(xa, ya, ZH), (xa, yb, ZH), (xa, yb, ZH + T), (xa, ya, ZH + T)], (1, 0, 0))
    par.faccia([(xb, ya, ZH + T), (xb, yb, ZH + T), (xb, yb, ZH), (xb, ya, ZH)], (-1, 0, 0))
    par.faccia([(xa, yb, ZH), (xb, yb, ZH), (xb, yb, ZH + T), (xa, yb, ZH + T)], (0, -1, 0))
    if ya > 0: par.faccia([(xa, ya, ZH + T), (xb, ya, ZH + T), (xb, ya, ZH), (xa, ya, ZH)], (0, 1, 0))
for sgn in (-1, 1):
    for k in range(5):
        x = sgn * (VX0 + (VX1 - VX0) * k / 4); inf.scatola(x, (V0 + V1) / 2, ZH + 0.12, 0.07, V1 - V0, 0.08)
    inf.scatola(sgn * (VX0 + VX1) / 2, V0 + 0.03, ZH + 0.12, VX1 - VX0, 0.06, 0.1); inf.scatola(sgn * (VX0 + VX1) / 2, V1 - 0.03, ZH + 0.12, VX1 - VX0, 0.06, 0.1)
    inf.scatola(sgn * VD, VH / 2, ZH + 0.12, 0.08, VH, 0.1); inf.scatola(sgn * 0.02, VH / 2, ZH + 0.12, 0.05, VH, 0.1)
inf.scatola(0, VH - 0.04, ZH + 0.12, 2 * VD, 0.08, 0.1)
# timpani (nord e sud) sopra la gronda
for (z, n) in ((-ZH, (0, 0, 1)), (ZH, (0, 0, -1))):
    par.faccia([(-XH, HE, z), (XH, HE, z), (0, HR, z)], n)
# tetto: falde interne
tet = ogg('tetto', mTetto, 'soffitto')
for lato in (-1, 1):
    for j in range(8):
        z0, z1 = -ZH + j * 2, -ZH + (j + 1) * 2
        tet.faccia([(lato * XH, HE, z0), (0, HR, z0), (0, HR, z1), (lato * XH, HE, z1)], (0, -1, 0))
# capriate nere a vista ogni 4 m
cap = ogg('capriate', mCap, 'soffitto')
for z in (-6.0, -2.0, 2.0, 6.0):
    cap.scatola(0, HE - 0.1, z, 2 * XH, 0.2, 0.16)
    for lato in (-1, 1):
        L = math.hypot(XH, HR - HE); a = math.atan2(HR - HE, XH)
        n = 14
        for i in range(n):
            t = (i + 0.5) / n; x = lato * XH * (1 - t); y = HE + (HR - HE) * t - 0.14
            cap.scatola(x, y, z, XH / n + 0.04, 0.18, 0.16)
        for i in range(1, 6):
            x = lato * XH * (1 - i / 6); y = HE + (HR - HE) * i / 6 - 0.2
            cap.scatola(x, (HE + y) / 2, z, 0.09, y - HE, 0.1)
            if i < 6:   # diagonali
                x2 = lato * XH * (1 - (i + 1) / 6); y2 = HE + (HR - HE) * (i + 1) / 6 - 0.2
                mx, my = (x + x2) / 2, (HE + y2) / 2; l = math.hypot(x2 - x, y2 - HE)
                ang = math.atan2(y2 - HE, x2 - x)
                d = ogg('capriate', mCap, 'soffitto')
                # diagonale: scatola ruotata nel piano xy
                c_, s_ = math.cos(ang), math.sin(ang)
                hw, hh = l / 2, 0.045
                pts = [(mx - hw * c_ + hh * s_, my - hw * s_ - hh * c_), (mx + hw * c_ + hh * s_, my + hw * s_ - hh * c_), (mx + hw * c_ - hh * s_, my + hw * s_ + hh * c_), (mx - hw * c_ - hh * s_, my - hw * s_ + hh * c_)]
                for dz, nz in ((0.05, 1), (-0.05, -1)):
                    d.faccia([(p[0], p[1], z + dz) for p in pts], (0, 0, nz))
                for k in range(4):
                    p0, p1 = pts[k], pts[(k + 1) % 4]
                    d.faccia([(p0[0], p0[1], z - 0.05), (p1[0], p1[1], z - 0.05), (p1[0], p1[1], z + 0.05), (p0[0], p0[1], z + 0.05)])
    cap.scatola(0, (HE + HR) / 2 - 0.1, z, 0.1, HR - HE - 0.2, 0.1)

# esterno (solo per la luce: il piazzale davanti alla vetrata, non esportato)
est = ogg('esterno', mEst, 'ombra')
est.faccia([(-40, -0.02, ZH + 0.25), (40, -0.02, ZH + 0.25), (40, -0.02, 40), (-40, -0.02, 40)], (0, 1, 0))
# guscio esterno del tetto e dei muri (per non far entrare il cielo dove non c'è vetro)
gus = ogg('guscio', mEst, 'ombra')
for lato in (-1, 1):
    gus.faccia([(lato * (XH + 0.3), HE + 0.05, -ZH - 0.3), (0, HR + 0.3, -ZH - 0.3), (0, HR + 0.3, ZH + 0.3), (lato * (XH + 0.3), HE + 0.05, ZH + 0.3)], (0, 1, 0))
for (xa, za, xb, zb, n) in ((-XH - 0.3, -ZH - 0.3, XH + 0.3, -ZH - 0.3, (0, 0, -1)), (-XH - 0.3, ZH + 0.3, -XH - 0.3, -ZH - 0.3, (-1, 0, 0)), (XH + 0.3, -ZH - 0.3, XH + 0.3, ZH + 0.3, (1, 0, 0))):
    gus.faccia([(xa, -0.1, za), (xb, -0.1, zb), (xb, HE + 0.1, zb), (xa, HE + 0.1, za)], n)
gus.faccia([(-XH - 0.3, HE, -ZH - 0.3), (XH + 0.3, HE, -ZH - 0.3), (0, HR + 0.3, -ZH - 0.3)], (0, 0, -1))
# pensilina sopra l'ingresso (fa ombra come nella tavola)
gus.scatola(0, 3.2, ZH + 1.0, 4.0, 0.12, 1.6)

# ------------------------------------------------------------------ neon
def neon(nome, col, pts, r=0.022):
    g = ogg('neon_' + nome, mat('neon_' + nome, (0, 0, 0), 0.4, col, NEON), 'luce')
    for (a, b) in zip(pts[:-1], pts[1:]):
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]; L = math.sqrt(dx * dx + dy * dy + dz * dz)
        cx, cy, cz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2
        if abs(dy) > 1e-6 and abs(dx) < 1e-6 and abs(dz) < 1e-6: g.scatola(cx, cy, cz, 2 * r, L, 2 * r)
        else: g.scatola(cx, cy, cz, L, 2 * r, 2 * r, rot=-math.atan2(dz, dx))
    return g
E = 0.06   # distanza dalla parete
# perimetro alto fucsia (sotto la gronda)
neon('fucsia', FUC, [(-XH + E, 4.32, -ZH + E), (XH - E, 4.32, -ZH + E), (XH - E, 4.32, ZH - E), (-XH + E, 4.32, ZH - E), (-XH + E, 4.32, -ZH + E)])
# fondo: barra azzurra lunga; lati: barre gialle
neon('azzurro', AZZ, [(-8.0, 3.35, -ZH + E), (8.0, 3.35, -ZH + E)])
neon('giallo', GIA, [(-XH + E, 3.35, -6.5), (-XH + E, 3.35, 5.5)])
neon('giallo', GIA, [(XH - E, 3.35, -6.5), (XH - E, 3.35, 5.5)])
# lungo le falde del tetto: azzurro a ovest, giallo a est (come nella sezione)
neon('azzurro', AZZ, [(-4.6, HE + (HR - HE) * (1 - 4.6 / XH) - 0.04, -7.6), (-4.6, HE + (HR - HE) * (1 - 4.6 / XH) - 0.04, 7.6)])
neon('giallo', GIA, [(4.6, HE + (HR - HE) * (1 - 4.6 / XH) - 0.04, -7.6), (4.6, HE + (HR - HE) * (1 - 4.6 / XH) - 0.04, 7.6)])
# sopra la vetrata, all'interno: azzurro
neon('azzurro', AZZ, [(-VX1, 3.85, ZH - E), (VX1, 3.85, ZH - E)])

# ------------------------------------------------------------------ arredo
mNero = mat('a_nero', (0.02, 0.02, 0.022), 0.45)
mNeroOp = mat('a_nero_opaco', (0.015, 0.015, 0.017), 0.8)
mGomma = mat('a_gomma', (0.012, 0.012, 0.014), 0.9)
mMet = mat('a_metallo', (0.32, 0.32, 0.34), 0.35, metal=0.5)
mRosso = mat('a_sedile_rosso', (0.6, 0.02, 0.02), 0.5)
mPedana = mat('a_pedana', (0.03, 0.03, 0.035), 0.3)
mBanco = mat('a_banco', (0.75, 0.75, 0.76), 0.25)
mPulR = mat('l_pulsante_rosso', (0.6, 0.02, 0.02), 0.3, (1.0, 0.05, 0.05), 1.5)
mPulG = mat('l_pulsante_giallo', (0.7, 0.55, 0.02), 0.3, (1.0, 0.8, 0.0), 1.5)
mPulB = mat('l_pulsante_blu', (0.02, 0.1, 0.6), 0.3, (0.1, 0.3, 1.0), 1.5)
mGett = mat('l_gettoniera', (0.6, 0.2, 0.0), 0.3, (1.0, 0.35, 0.0), 3.0)
mLed = mat('l_led_blu', (0, 0, 0), 0.3, (0.1, 0.35, 1.0), 45.0)

GIOCHI = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'macchine_v1.json')))
POSTI = []     # per il sito: posizione, verso e punto da toccare di ogni macchina

def cabinato(i, x0, z0, rot, col):
    M = trasf(x0, z0, rot); n = f'{i:02d}'
    # profilo del fianco (z in avanti, y in alto), mobile largo 0,75, profondo 0,70, alto 2,10 (come la tavola)
    prof = [(-0.35, 0.0), (0.33, 0.0), (0.33, 0.88), (0.42, 0.98), (0.40, 1.04), (0.17, 1.12), (0.09, 1.64), (0.27, 1.76), (0.27, 2.06), (-0.35, 2.10)]
    W = 0.375
    fi = ogg('cab_fianco_' + n, mat('cab_fianco_' + n, col, 0.4), 'arredo')
    for sgn in (-1, 1):
        pts = [M((sgn * W, y, z)) for (z, y) in prof]
        uv = [((z + 0.35) / 0.77 if sgn > 0 else 1 - (z + 0.35) / 0.77, y / 2.1) for (z, y) in prof]
        fi.faccia(pts, (sgn * math.cos(rot), 0, -sgn * math.sin(rot)), uv)
    # contorno (spessore): fronte basso, pannello comandi, schermo, insegna, tetto, retro
    fr = ogg('cab_mobile_' + n, mat('cab_mobile_' + n, (0.02, 0.02, 0.025), 0.45), 'arredo')
    for k in range(len(prof)):
        (za, ya), (zb, yb) = prof[k], prof[(k + 1) % len(prof)]
        if k == 0: continue     # pavimento
        if k == 5:   # schermo: incassato, a parte
            continue
        if k == 7:   # insegna (marquee): a parte, luminosa
            continue
        nz, ny = (yb - ya), -(zb - za)
        fr.faccia([M((-W, ya, za)), M((W, ya, za)), M((W, yb, zb)), M((-W, yb, zb))], (math.sin(rot) * nz, ny, math.cos(rot) * nz))
    # schermo inclinato (tra (0.17,1.12) e (0.09,1.64)), con cornice nera e vetro
    (za, ya), (zb, yb) = prof[5], prof[6]
    cor = fr
    m_ = 0.06
    def lungo(t, dx): return (dx, ya + (yb - ya) * t, za + (zb - za) * t)
    nz, ny = (yb - ya), -(zb - za); l = math.hypot(nz, ny); nz, ny = nz / l, ny / l
    cor.faccia([M((-W, ya, za)), M((-W + m_, ya, za)), M((-W + m_, yb, zb)), M((-W, yb, zb))], (math.sin(rot) * nz, ny, math.cos(rot) * nz))
    cor.faccia([M((W - m_, ya, za)), M((W, ya, za)), M((W, yb, zb)), M((W - m_, yb, zb))], (math.sin(rot) * nz, ny, math.cos(rot) * nz))
    off = -0.03
    s0, s1 = 0.05, 0.95
    scr = ogg('cab_schermo_' + n, mat('cab_schermo_' + n, (0, 0, 0), 0.2, (0.35, 0.45, 0.9), SCR), 'luce')
    p = lambda t, dx: (dx, ya + (yb - ya) * t - ny * 0 + off * ny, za + (zb - za) * t + off * nz)
    scr.quad(M(p(s0, -W + m_)), M(p(s0, W - m_)), M(p(s1, W - m_)), M(p(s1, -W + m_)), (math.sin(rot) * nz, ny, math.cos(rot) * nz))
    # bordo dell'incasso
    for (t0, t1) in ((0, s0), (s1, 1)):
        cor.faccia([M(lungo(t0, -W + m_)), M(lungo(t0, W - m_)), M(lungo(t1, W - m_)), M(lungo(t1, -W + m_))], (math.sin(rot) * nz, ny, math.cos(rot) * nz))
    # insegna luminosa in alto
    (za, ya), (zb, yb) = prof[7], prof[8]
    ins = ogg('cab_insegna_' + n, mat('cab_insegna_' + n, (0, 0, 0), 0.3, col, 3.0), 'luce')
    ins.quad(M((-W + 0.02, ya + 0.02, za + 0.005)), M((W - 0.02, ya + 0.02, za + 0.005)), M((W - 0.02, yb - 0.02, zb + 0.005)), M((-W + 0.02, yb - 0.02, zb + 0.005)), (math.sin(rot), 0, math.cos(rot)))
    # pannello comandi: leva e 3 pulsanti per giocatore (2 giocatori)
    (za, ya), (zb, yb) = prof[3], prof[4]
    for gx in (-0.18, 0.12):
        ogg('cab_leva', mNero, 'arredo').cilindro(gx, 0.36, 0.012, 1.0, 1.1, n=8, M=M)
        ogg('l_pomello', mPulR, 'libero').cilindro(gx, 0.36, 0.028, 1.1, 1.15, n=12, M=M)
        for k, mp in enumerate((mPulR, mPulG, mPulB)):
            ogg('l_pulsanti', mp, 'libero').cilindro(gx + 0.08 + k * 0.045, 0.37 - k * 0.0, 0.017, 1.0, 1.02, n=12, M=M)
    # sportello con le gettoniere (luce arancio) e piedino
    ogg('cab_sportello', mMet, 'arredo').scatola(0, 0.5, 0.335, 0.34, 0.42, 0.01, M=M, facce=('+z',))
    for gx in (-0.06, 0.06):
        ogg('l_gettoniere', mGett, 'libero').scatola(gx, 0.62, 0.342, 0.03, 0.06, 0.006, M=M, facce=('+z',))
    # altoparlanti sotto l'insegna (griglia nera)
    centro = M((0, 1.0, 0.45)); verso = (math.sin(rot), math.cos(rot))
    POSTI.append({'id': 'C' + n, 'tipo': 'cabinato', 'x': round(x0, 3), 'z': round(z0, 3), 'rot': round(rot, 4), 'tocco': [round(c, 3) for c in M((0, 1.4, 0.15))], 'verso': [round(v, 4) for v in verso]})

def flipper(i, x0, z0, rot):
    M = trasf(x0, z0, rot); n = f'{i:02d}'
    mob = ogg('fl_mobile_' + n, mat('fl_mobile_' + n, (0.5, 0.06, 0.05), 0.35), 'arredo')
    # corpo: lungo 1,3 (z da +0,65 davanti a -0,65 dietro), alto davanti 0,85 e dietro 0,98
    W, D = 0.35, 0.65
    yA, yB = 0.82, 0.96
    pts = {'fs': (-W, 0.62, D), 'fd': (W, 0.62, D), 'ft': (W, yA, D), 'fu': (-W, yA, D), 'bs': (-W, 0.62, -D), 'bd': (W, 0.62, -D), 'bt': (W, yB, -D), 'bu': (-W, yB, -D)}
    P = lambda k: M(pts[k])
    s_, c_ = math.sin(rot), math.cos(rot)
    mob.faccia([M((-W, 0.62, D)), M((-W, 0.62, -D)), M((-W, yB, -D)), M((-W, yA, D))], (-c_, 0, s_), [(0, 0), (1, 0), (1, 1), (0, 0.9)])
    mob.faccia([M((W, 0.62, -D)), M((W, 0.62, D)), M((W, yA, D)), M((W, yB, -D))], (c_, 0, -s_), [(0, 0), (1, 0), (1, 0.9), (0, 1)])
    mob.faccia([P('fs'), P('fd'), P('ft'), P('fu')], (s_, 0, c_)); mob.faccia([P('bd'), P('bs'), P('bu'), P('bt')], (-s_, 0, -c_))
    mob.faccia([P('fs'), P('bs'), P('bd'), P('fd')], (0, -1, 0))
    pf = ogg('fl_piano_' + n, mat('fl_piano_' + n, (0, 0, 0), 0.1, (0.9, 0.5, 0.2), 2.2), 'luce')
    pf.quad(M((-W + 0.04, yA + 0.003, D - 0.05)), M((W - 0.04, yA + 0.003, D - 0.05)), M((W - 0.04, yB + 0.003, -D + 0.04)), M((-W + 0.04, yB + 0.003, -D + 0.04)), (0, 1, 0))
    met = ogg('fl_bordi', mMet, 'arredo')
    met.scatola(0, yA + 0.01, D - 0.02, 2 * W + 0.02, 0.03, 0.05, M=M)
    for sx in (-1, 1): met.scatola(sx * (W + 0.005), (yA + yB) / 2 + 0.01, 0, 0.02, 0.03, 2 * D, M=M)
    # gambe
    for (lx, lz) in ((-W + 0.04, D - 0.05), (W - 0.04, D - 0.05), (-W + 0.04, -D + 0.05), (W - 0.04, -D + 0.05)):
        met.scatola(lx, 0.31, lz, 0.05, 0.62, 0.05, M=M)
    # testata: 0,7 x 0,75 x 0,24 sul retro
    mob.scatola(0, yB + 0.4, -D + 0.12, 2 * W, 0.8, 0.24, M=M, facce=('+x', '-x', '+y', '-z'))
    bg = ogg('fl_vetro_' + n, mat('fl_vetro_' + n, (0, 0, 0), 0.2, (1.0, 0.45, 0.3), 3.0), 'luce')
    bg.quad(M((-W + 0.04, yB + 0.08, -D + 0.241)), M((W - 0.04, yB + 0.08, -D + 0.241)), M((W - 0.04, yB + 0.76, -D + 0.241)), M((-W + 0.04, yB + 0.76, -D + 0.241)), (s_, 0, c_))
    mob.quad(M((-W, yB, -D + 0.24)), M((W, yB, -D + 0.24)), M((W, yB + 0.08, -D + 0.24)), M((-W, yB + 0.08, -D + 0.24)), (s_, 0, c_), uv=None)
    for sx in (-1, 1):
        ogg('l_pulsanti', mPulR, 'libero').scatola(sx * (W + 0.008), 0.76, D - 0.12, 0.012, 0.035, 0.035, M=M)
    POSTI.append({'id': 'F' + n, 'tipo': 'flipper', 'x': round(x0, 3), 'z': round(z0, 3), 'rot': round(rot, 4), 'tocco': [round(c, 3) for c in M((0, 1.2, 0))], 'verso': [round(math.sin(rot), 4), round(math.cos(rot), 4)]})

def toro(g, M, c, R, r, tilt, n=24, m=8):
    # anello nel piano locale x-y inclinato all'indietro di «tilt», centro c
    ct, st = math.cos(tilt), math.sin(tilt)
    def P(a, b):
        x = (R + r * math.cos(b)) * math.cos(a); y = (R + r * math.cos(b)) * math.sin(a); zz = r * math.sin(b)
        return M((c[0] + x, c[1] + y * ct + zz * st, c[2] - y * st + zz * ct))
    for i in range(n):
        for j in range(m):
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; b0, b1 = 2 * math.pi * j / m, 2 * math.pi * (j + 1) / m
            g.faccia([P(a0, b0), P(a1, b0), P(a1, b1), P(a0, b1)])

def sedile(M):
    r = ogg('sim_sedile', mRosso, 'arredo'); k = ogg('sim_sedile_nero', mNero, 'arredo')
    # seduta e schienale a guscio (fianchi alti), il pilota guarda verso -z
    r.scatola(0, 0.46, 0.28, 0.52, 0.12, 0.52, M=M)
    k.scatola(0, 0.53, 0.28, 0.36, 0.02, 0.44, M=M, facce=('+y',))
    for sx in (-1, 1):
        r.scatola(sx * 0.24, 0.6, 0.28, 0.08, 0.22, 0.5, M=M)
    # schienale a guscio: sezioni a U (fianchi che avvolgono) unite tra loro, inclinate all'indietro
    sez = []
    N = 14
    for j in range(N + 1):
        t = j / N; y = 0.58 + t * 0.86; z = 0.52 + t * 0.30
        w = 0.27 - 0.05 * max(0, t - 0.55) / 0.45 + 0.02 * math.sin(t * math.pi)
        ala = 0.13 * (1 - 0.6 * t)            # quanto i fianchi vengono avanti
        pts = [(-w, y, z - ala), (-w + 0.04, y, z - ala * 0.2), (-w * 0.55, y, z + 0.02), (0, y, z + 0.03), (w * 0.55, y, z + 0.02), (w - 0.04, y, z - ala * 0.2), (w, y, z - ala)]
        sez.append(pts)
    for j in range(N):
        A, Bq = sez[j], sez[j + 1]
        for k in range(len(A) - 1):
            # davanti (verso il pilota): imbottitura nera al centro, rosso sui fianchi
            davanti = r if k in (0, 5) else ogg('sim_sedile_nero', mNero, 'arredo')
            davanti.faccia([M(A[k]), M(A[k + 1]), M(Bq[k + 1]), M(Bq[k])])
            # dietro: guscio rosso spostato di 4 cm
            back = lambda p: (p[0] * 1.04, p[1], p[2] + 0.05)
            r.faccia([M(back(Bq[k])), M(back(Bq[k + 1])), M(back(A[k + 1])), M(back(A[k]))])
    for j in range(N):   # bordi laterali del guscio
        for k in (0, len(sez[0]) - 1):
            back = lambda p: (p[0] * 1.04, p[1], p[2] + 0.05)
            r.faccia([M(sez[j][k]), M(sez[j + 1][k]), M(back(sez[j + 1][k])), M(back(sez[j][k]))])
    top = sez[-1]; back = lambda p: (p[0] * 1.04, p[1], p[2] + 0.05)
    for k in range(len(top) - 1): r.faccia([M(top[k]), M(top[k + 1]), M(back(top[k + 1])), M(back(top[k]))])
    ogg('sim_telaio', mMet, 'arredo').scatola(0, 0.2, 0.28, 0.4, 0.06, 0.6, M=M)

def simulatore(i, x0, z0):
    rot = 0.0   # il pilota guarda verso nord (-z locale = -z sala)
    M = trasf(x0, z0, rot); n = f'{i:02d}'
    # pedana 2,3 x 2,0 alta 0,14 con striscia di luce blu
    pe = ogg('sim_pedana', mPedana, 'arredo')
    pe.scatola(0, 0.07, 0, 2.3, 0.14, 2.0, M=M, facce=('+y', '+x', '-x', '+z', '-z'))
    led = ogg('led_pedane', mLed, 'luce')
    for (w, d) in ((2.32, 2.02),):
        led.scatola(0, 0.045, d / 2, w, 0.03, 0.004, M=M, facce=('+z',)); led.scatola(0, 0.045, -d / 2, w, 0.03, 0.004, M=M, facce=('-z',))
        led.scatola(w / 2, 0.045, 0, 0.004, 0.03, d, M=M, facce=('+x',)); led.scatola(-w / 2, 0.045, 0, 0.004, 0.03, d, M=M, facce=('-x',))
    M2 = lambda q: M((q[0], q[1] + 0.14, q[2]))
    sedile(M2)
    # telaio: barre a terra fino al volante e ai pedali
    t = ogg('sim_telaio', mMet, 'arredo')
    t.scatola(0, 0.06, -0.2, 0.08, 0.06, 1.3, M=M2)
    # piantone e volante
    nero = ogg('sim_nero', mNero, 'arredo')
    nero.scatola(0, 0.42, -0.42, 0.06, 0.8, 0.06, M=M2)
    nero.scatola(0, 0.86, -0.36, 0.1, 0.1, 0.16, M=M2)
    vol = ogg('sim_volante', mGomma, 'arredo')
    toro(vol, M2, (0, 0.95, -0.28), 0.16, 0.02, math.radians(25))
    vol.scatola(0, 0.95, -0.28, 0.3, 0.04, 0.03, M=M2)
    # pedaliera
    for px in (-0.12, 0.0, 0.12):
        nero.scatola(px, 0.16, -0.88, 0.07, 0.2, 0.03, M=M2)
    # tre schermi su supporto (0,72 x 0,42), centrale di fronte, laterali girati di 35 gradi
    sup = ogg('sim_supporto', mNero, 'arredo')
    sup.scatola(0, 0.55, -1.12, 0.12, 1.1, 0.12, M=M2)
    sup.scatola(0, 1.12, -1.12, 2.0, 0.06, 0.06, M=M2)
    for sx in (-1, 0, 1):
        a = -sx * math.radians(38)
        cx = sx * (0.36 + 0.36 * math.cos(a)) ; cz = -1.06 + abs(sx) * 0.36 * math.sin(abs(a))
        Ms = lambda q, cx=cx, cz=cz, a=a: M2((cx + q[0] * math.cos(a) + q[2] * math.sin(a), q[1], cz - q[0] * math.sin(a) + q[2] * math.cos(a)))
        sup.scatola(0, 1.27, -0.03, 0.75, 0.46, 0.04, M=Ms)
        k = {-1: 's', 0: 'c', 1: 'd'}[sx]
        sc_ = ogg(f'sim_schermo_{n}_{k}', mat(f'sim_schermo_{n}_{k}', (0, 0, 0), 0.2, (0.4, 0.6, 1.0), SCR), 'luce')
        sc_.quad(Ms((-0.36, 1.06, -0.008)), Ms((0.36, 1.06, -0.008)), Ms((0.36, 1.48, -0.008)), Ms((-0.36, 1.48, -0.008)), None)
        # verso dello schermo: guarda il pilota (+z locale)
    POSTI.append({'id': 'S' + n, 'tipo': 'simulatore', 'x': round(x0, 3), 'z': round(z0, 3), 'rot': round(rot, 4), 'tocco': [round(c, 3) for c in M2((0, 1.0, 0.1))], 'verso': [0.0, -1.0], 'sedile': [round(c, 3) for c in M2((0, 1.18, 0.3))]})

# ------------------------------------------------------------------ posizioni (dalla pianta quotata)
COLORI = [(0.85, 0.55, 0.02), (0.05, 0.25, 0.75), (0.7, 0.05, 0.05), (0.05, 0.5, 0.2), (0.55, 0.1, 0.6), (0.85, 0.3, 0.02),
          (0.05, 0.45, 0.7), (0.75, 0.6, 0.02), (0.6, 0.02, 0.25), (0.1, 0.1, 0.55), (0.8, 0.1, 0.1), (0.05, 0.55, 0.55)]
xs = [-7.6, -6.7, -5.8, -4.9, -4.0, 4.0, 4.9, 5.8, 6.7, 7.6]
for k, x in enumerate(xs): cabinato(k + 1, x, -ZH + 0.4, 0.0, COLORI[k])
cabinato(11, XH - 0.4, -6.2, -math.pi / 2, COLORI[10])
cabinato(12, XH - 0.4, 0.6, -math.pi / 2, COLORI[11])
flipper(1, XH - 0.75, -4.3, -math.pi / 2)
flipper(2, XH - 0.75, -1.8, -math.pi / 2)
for k, (x, z) in enumerate(((-4.2, -2.4), (4.2, -2.4), (-4.2, 1.8), (4.2, 1.8))): simulatore(k + 1, x, z)

# banco gettoni e cambio (fondo, al centro)
bc = ogg('banco', mBanco, 'arredo'); bn = ogg('banco_nero', mNero, 'arredo')
bc.scatola(0, 0.53, -6.85, 3.6, 1.06, 0.7, facce=('+x', '-x', '+z', '-z'))
bn.scatola(0, 1.08, -6.85, 3.7, 0.04, 0.8)
bn.scatola(0, 0.05, -6.85, 3.62, 0.1, 0.72, facce=('+z', '+x', '-x'))
neon('azzurro', AZZ, [(-1.82, 1.03, -6.48), (1.82, 1.03, -6.48)], r=0.012)
bn.scatola(-0.9, 1.25, -7.0, 0.4, 0.3, 0.3)                          # registratore di cassa
ogg('banco_schermo', mat('banco_schermo', (0, 0, 0), 0.2, (0.3, 0.6, 1.0), 3.0), 'luce').quad((-1.06, 1.18, -6.849), (-0.74, 1.18, -6.849), (-0.74, 1.36, -6.849), (-1.06, 1.36, -6.849), (0, 0, 1))
# cambiamonete alle spalle del banco
for gx in (0.6, 1.3):
    bn.scatola(gx, 0.85, -7.78, 0.55, 1.7, 0.4)
    ogg('cambiamonete', mat('cambiamonete', (0, 0, 0), 0.3, (1.0, 0.6, 0.1), 3.0), 'luce').quad((gx - 0.2, 1.25, -7.579), (gx + 0.2, 1.25, -7.579), (gx + 0.2, 1.55, -7.579), (gx - 0.2, 1.55, -7.579), (0, 0, 1))
# insegna sopra il banco
ins = ogg('insegna_banco', mat('insegna_banco', (0, 0, 0), 0.3, (0.9, 0.9, 1.0), 2.0), 'luce')
bn.scatola(0, 2.95, -ZH + 0.06, 3.0, 1.2, 0.1)
ins.quad((-1.42, 2.41, -ZH + 0.115), (1.42, 2.41, -ZH + 0.115), (1.42, 3.49, -ZH + 0.115), (-1.42, 3.49, -ZH + 0.115), (0, 0, 1))
# tabellone RECORD DEL GIORNO (parete ovest) e pannello a scacchi, murale fluorescente
tab = ogg('tabellone', mat('tabellone', (0, 0, 0), 0.3, (0.9, 0.8, 0.3), 1.5), 'luce')
bn.scatola(-XH + 0.07, 2.6, -1.6, 0.12, 1.75, 3.2)
tab.quad((-XH + 0.135, 1.78, -0.05), (-XH + 0.135, 1.78, -3.15), (-XH + 0.135, 3.42, -3.15), (-XH + 0.135, 3.42, -0.05), (1, 0, 0))
mur = ogg('murale', mat('murale', (0, 0, 0), 0.6, (0.8, 0.1, 0.9), 0.9), 'luce')
mur.quad((-XH + 0.02, 0.9, -3.7), (-XH + 0.02, 0.9, -7.6), (-XH + 0.02, 3.1, -7.6), (-XH + 0.02, 3.1, -3.7), (1, 0, 0))
sca = ogg('scacchi', mat('scacchi', (0.4, 0.4, 0.4), 0.5), 'arredo')
sca.quad((-XH + 0.02, 1.2, 3.6), (-XH + 0.02, 1.2, 0.8), (-XH + 0.02, 3.0, 0.8), (-XH + 0.02, 3.0, 3.6), (1, 0, 0))
# lampade industriali sopra i simulatori (accese solo di giorno)
lam = ogg('lampade', mNero, 'arredo'); lamE = ogg('lampade_luce', mat('lampade_luce', (0, 0, 0), 0.3, (1.0, 0.92, 0.8), 90.0 if GIORNO else 0.0), 'luce')
LAMPADE = [(-4.2, -2.4), (4.2, -2.4), (-4.2, 1.8), (4.2, 1.8), (0, -5.2), (0, 3.6)]
for (x, z) in LAMPADE:
    # campana conica
    n = 24; y0, y1, r0, r1 = 4.05, 4.4, 0.42, 0.1
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        p = lambda a, r, y: (x + r * math.cos(a), y, z - r * math.sin(a))
        am = (a0 + a1) / 2
        lam.faccia([p(a0, r0, y0), p(a1, r0, y0), p(a1, r1, y1), p(a0, r1, y1)], (math.cos(am), 0.6, -math.sin(am)))
    lam.cilindro(x, z, 0.1, 4.4, 4.5, n=12)
    lam.cilindro(x, z, 0.008, 4.5, HE + (HR - HE) * (1 - abs(x) / XH) - 0.05, n=6, sopra=False)
    lamE.cilindro(x, z, 0.13, 4.18, 4.2, n=16, sopra=False, sotto=True)
POSTI_LAMPADE = LAMPADE

# piante (Poly Haven, CC0): agli angoli
PIANTE = [(-XH + 0.7, ZH - 0.8), (XH - 0.7, ZH - 0.8), (-XH + 0.7, -ZH + 0.8), (XH - 0.7, -ZH + 0.8)]
def importa(nome, pos, ry=0.0, s=1.0):
    prima = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f'{PH}/{nome}/{nome}.gltf')
    nuovi = [o for o in bpy.data.objects if o not in prima]
    for o in nuovi:
        if o.parent is None:
            o.location = B(*pos); o.rotation_euler = (o.rotation_euler[0], o.rotation_euler[1], o.rotation_euler[2] + ry); o.scale = tuple(v * s for v in o.scale)
    bpy.context.view_layer.update()
    mesh = [o for o in nuovi if o.type == 'MESH']
    for o in mesh:
        Mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = Mw
    bpy.ops.object.select_all(action='DESELECT')
    for o in mesh: o.select_set(True)
    bpy.context.view_layer.objects.active = mesh[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in nuovi:
        if o.type != 'MESH': bpy.data.objects.remove(o)
    for o in mesh:
        for sl in o.material_slots:
            if sl.material and not sl.material.name.startswith('ph_'): sl.material.name = 'ph_' + sl.material.name
        if o.data.uv_layers: o.data.uv_layers[0].name = 'UVMap'
        o['gruppo'] = 'libero'; o['uv_disegno'] = 1; o.name = 'ph_' + nome
    return mesh
IMPORTATI = []
for k, (x, z) in enumerate(PIANTE):
    try: IMPORTATI += importa('potted_plant_02', (x, 0, z), ry=k * 1.3, s=2.0)
    except Exception as e: print('PIANTA NON IMPORTATA', e)

# ------------------------------------------------------------------ chiusura degli oggetti
objs = [g.fatto() for g in OGG.values()] + IMPORTATI
# UV0 in metri dove non c'è un disegno
for o in objs:
    me = o.data
    if 'UVMap' not in me.uv_layers: me.uv_layers.new(name='UVMap')
    if o.get('uv_disegno'):
        if o['gruppo'] != 'libero': pass
        continue
    uv0 = me.uv_layers['UVMap']
    for poly in me.polygons:
        nrm = poly.normal; ax = max(range(3), key=lambda i: abs(nrm[i]))
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            uv0.data[li].uv = (v.x, v.y) if ax == 2 else ((v.y, v.z) if ax == 0 else (v.x, v.z))

# ------------------------------------------------------------------ luci
w = bpy.data.worlds.new('cielo'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes.get('Background')
if GIORNO:
    bg.inputs['Color'].default_value = (0.55, 0.70, 0.95, 1); bg.inputs['Strength'].default_value = 9.0
    sole = bpy.data.lights.new('sole', 'SUN'); sole.energy = 9.0; sole.angle = math.radians(2); sole.color = (1.0, 0.95, 0.86)
    o = bpy.data.objects.new('sole', sole); sc.collection.objects.link(o)
    d = Vector((-0.35, 0.8, -0.5)).normalized()     # in Blender: verso nord (+y Blender = -z sala) e in basso
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
else:
    bg.inputs['Color'].default_value = (0.02, 0.025, 0.06, 1); bg.inputs['Strength'].default_value = 0.6

# ------------------------------------------------------------------ dati per il sito
json.dump({'posti': POSTI, 'lampade': LAMPADE, 'piante': PIANTE, 'sala': {'XH': XH, 'ZH': ZH, 'HE': HE, 'HR': HR, 'porta': VD, 'vetrata': [VX0, VX1, V0, V1]}},
          open(os.path.join(OUT, 'posti.json'), 'w'), indent=1)

sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 1; sc.cycles.transmission_bounces = 0
sc.cycles.use_light_tree = True

if ANTE:
    cam = bpy.data.cameras.new('cam'); cam.lens = 18; co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
    vista = os.environ.get('VISTA', 'ingresso')
    V = {'ingresso': ((0, 1.65, 7.2), (0, 1.4, -8)), 'fondo': ((5, 1.7, -5.5), (-3, 1.2, 6)), 'sim': ((-1.0, 1.7, 0.2), (-4.5, 1.0, -3.0)), 'alto': ((0, 6.0, 7.6), (0, 0, -4))}[vista]
    co.location = B(*V[0]); dd = (B(*V[1]) - B(*V[0])); co.rotation_euler = dd.to_track_quat('-Z', 'Y').to_euler()
    sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sc.render.filepath = os.path.join(OUT, f'ante_{SCEN}_{vista}.png')
    sc.view_settings.view_transform = 'AgX'
    bpy.ops.render.render(write_still=True); print('ANTEPRIMA', sc.render.filepath); sys.exit(0)

# ------------------------------------------------------------------ VISTA HD: panorami a 360° in Cycles con i disegni della pagina
PANO = os.environ.get('PANO')
if PANO:
    TEX = json.load(open(os.path.join(PANO, 'disegni.json')))     # nome materiale -> file png (disegni salvati dalla pagina)
    def immagine(f):
        im = bpy.data.images.load(f); return im
    def applica(m, f, emissione, scala=(1, 1), spost=(0, 0)):
        nt = m.node_tree; b = nt.nodes.get('Principled BSDF')
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = immagine(f); t.interpolation = 'Cubic'
        uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'
        mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scala[0], scala[1], 1); mp.inputs['Location'].default_value = (spost[0], spost[1], 0)
        nt.links.new(uv.outputs['UV'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], t.inputs['Vector'])
        if emissione:
            b.inputs['Base Color'].default_value = (0, 0, 0, 1); nt.links.new(t.outputs['Color'], b.inputs['Emission Color'])
        else:
            nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    for m in bpy.data.materials:
        n = m.name
        if n in TEX: applica(m, TEX[n], n.startswith(('cab_insegna', 'cab_schermo', 'fl_piano', 'fl_vetro', 'insegna_banco', 'tabellone', 'murale', 'banco_schermo', 'cambiamonete')))
        elif n.startswith('sim_schermo_') and 'ATT' in TEX:
            k = n[-1]; applica(m, TEX['ATT'], True, (1 / 3, 1), ({'s': 0, 'c': 1 / 3, 'd': 2 / 3}[k], 0))
        if n == 'moquette' and 'moquette' in TEX:
            nt = m.node_tree; mp = [x for x in nt.nodes if x.type == 'MAPPING'][0]; mp.inputs['Scale'].default_value = (0.5, 0.5, 1)
            b = nt.nodes.get('Principled BSDF'); tx = [x for x in nt.nodes if x.type == 'TEX_IMAGE'][0]
            nt.links.new(tx.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 0.0 if GIORNO else 0.06   # i segni fluorescenti
    for m in bpy.data.materials:
        if m.name.startswith(('cab_schermo', 'sim_schermo', 'banco_schermo', 'cambiamonete')):
            m.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value = 1.6
        if m.name.startswith(('cab_insegna', 'fl_vetro', 'fl_piano', 'insegna_banco', 'tabellone')):
            m.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value = 1.4
        if m.name == 'murale': m.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value = 0.8
    cam = bpy.data.cameras.new('pano'); cam.type = 'PANO'
    try: cam.panorama_type = 'EQUIRECTANGULAR'
    except Exception: cam.cycles.panorama_type = 'EQUIRECTANGULAR'
    co = bpy.data.objects.new('pano', cam); sc.collection.objects.link(co); sc.camera = co
    sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    sc.render.resolution_x, sc.render.resolution_y = int(os.environ.get('PANO_W', 3072)), int(os.environ.get('PANO_W', 3072)) // 2
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast' if False else 'None'
    sc.view_settings.exposure = float(os.environ.get('PANO_ESP', '0.6' if not GIORNO else '0.0'))
    for p in json.load(open(os.path.join(PANO, 'panorami.json'))):
        co.location = B(p['x'], 1.6, p['z']); co.rotation_euler = (math.radians(90), 0, 0)   # il centro dell'immagine guarda a nord
        sc.render.filepath = os.path.join(PANO, f"pano_{p['id']}_{SCEN}.png")
        bpy.ops.render.render(write_still=True); print('PANORAMA', p['id'], SCEN, flush=True)
    sys.exit(0)

# ------------------------------------------------------------------ UV1 «lm» per gruppo e cottura
RIS = {'pavimento': (1024, 1024), 'pareti': (1024, 1024), 'soffitto': (512, 512), 'arredo': (2048, 2048)}
gruppi = {}
for o in objs:
    g = o['gruppo']
    if g in RIS: gruppi.setdefault(g, []).append(o)
for g, lista in gruppi.items():
    for o in lista:
        if 'lm' not in o.data.uv_layers: o.data.uv_layers.new(name='lm')
    bpy.ops.object.select_all(action='DESELECT')
    for o in lista: o.select_set(True)
    bpy.context.view_layer.objects.active = lista[0]
    for o in lista: o.data.uv_layers.active = o.data.uv_layers['lm']
    if g == 'pavimento':
        me = lista[0].data; uv = me.uv_layers['lm']
        for poly in me.polygons:
            for li in poly.loop_indices:
                v = me.vertices[me.loops[li].vertex_index].co
                uv.data[li].uv = (0.003 + 0.994 * (v.x + XH) / (2 * XH), 0.003 + 0.994 * (v.y + ZH) / (2 * ZH))
    else:
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
        bpy.ops.uv.pack_islands(margin=0.003, rotate=True)
        bpy.ops.object.mode_set(mode='OBJECT')
    for o in lista: o.data.uv_layers['UVMap'].active_render = True

sc.cycles.samples = SAMPLES
sc.render.bake.margin = 6; sc.render.bake.margin_type = 'EXTEND'
for g, lista in gruppi.items():
    W, H = RIS[g]
    img = bpy.data.images.new('lm_' + g, W, H, float_buffer=True, alpha=False)
    for o in lista:
        for sl in o.material_slots:
            m = sl.material; nn = m.node_tree.nodes.new('ShaderNodeTexImage'); nn.image = img
            uvn = m.node_tree.nodes.new('ShaderNodeUVMap'); uvn.uv_map = 'lm'; m.node_tree.links.new(uvn.outputs['UV'], nn.inputs['Vector'])
            m.node_tree.nodes.active = nn
        o.data.uv_layers.active = o.data.uv_layers['lm']
    bpy.ops.object.select_all(action='DESELECT')
    for o in lista: o.select_set(True)
    bpy.context.view_layer.objects.active = lista[0]
    print('CUOCIO', g, W, H, flush=True)
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=6, use_clear=True)
    a = np.empty(W * H * 4, dtype=np.float32); img.pixels.foreach_get(a)
    np.save(os.path.join(OUT, f'lm_{g}_{SCEN}.npy'), a.reshape(H, W, 4)[:, :, :3])
    print('FATTO', g, float(np.percentile(a.reshape(-1, 4)[:, 0], 99)), flush=True)
    for o in lista:
        for sl in o.material_slots:
            m = sl.material
            for nd in list(m.node_tree.nodes):
                if nd.type in ('TEX_IMAGE', 'UVMAP'): m.node_tree.nodes.remove(nd)

# ------------------------------------------------------------------ esporta (solo la prima volta: la geometria è uguale per giorno e sera)
if os.environ.get('ESPORTA', '1') == '1':
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        if o['gruppo'] != 'ombra': o.select_set(True); o.data.uv_layers.active = o.data.uv_layers['UVMap']
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'sala_grezza.glb'), export_format='GLB', use_selection=True, export_materials='EXPORT',
                              export_texcoords=True, export_normals=True, export_yup=True, export_apply=True, export_extras=True, export_image_format='WEBP')
    print('ESPORTATO', flush=True)
