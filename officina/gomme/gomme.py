# Museo delle gomme (Tutto F1) — costruisce l'interno in Blender, cuoce la luce (giorno e sera) ed esporta la sala.
# Dalla tavola d'interni (Luca, 24/12/2026): sala 22 x 16 m, alta 7,5 m; pareti grigio grafite, pavimento in resina grigio chiaro,
# 6 piedistalli bianchi con le gomme delle varie epoche, vetrina centrale con lo spaccato, «parete delle mescole» a sinistra,
# pannelli e grafici sulle pareti (li disegna la pagina con i fatti verificati), binari con faretti, lucernario.
# Coordinate del sito (three.js): x a destra, y in alto, z verso l'ingresso.
# Uso: python3 gomme.py -- cartella_uscita [campioni] [1 = solo geometria | a = anteprime]
# Variabili: GPU=1 per cuocere con la scheda video, RIMB (rimbalzi).
import os, sys
_QUI = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(_QUI, '..', 'comune_testa.py')).read())
LX, LZ, HG = 11.0, 8.0, 7.5

M = {
 'resina': mat('resina', (0.56, 0.56, 0.56), 0.3, tex='smooth_concrete_floor_g', rep=0.18, tinta=(0.78, 0.78, 0.8)),
 'grafite': mat('grafite', (0.105, 0.105, 0.11), 0.75),
 'grafite_ch': mat('grafite_ch', (0.2, 0.2, 0.21), 0.7),
 'nero': mat('nero', (0.022, 0.022, 0.024), 0.42, metal=0.5),
 'nero_opaco': mat('nero_opaco', (0.03, 0.03, 0.032), 0.7),
 'bianco': mat('bianco', (0.82, 0.82, 0.8), 0.4),
 'gomma': mat('gomma', (0.028, 0.028, 0.03), 0.8),
 'cerchio': mat('cerchio', (0.6, 0.6, 0.62), 0.3, metal=0.5),
 'carcassa': mat('carcassa', (0.62, 0.5, 0.32), 0.7),
 'cintura': mat('cintura', (0.55, 0.55, 0.57), 0.4, metal=0.5),
 'm_rosso': mat('m_rosso', (0.75, 0.04, 0.03), 0.5), 'm_giallo': mat('m_giallo', (0.9, 0.7, 0.02), 0.5), 'm_bianco': mat('m_bianco', (0.85, 0.85, 0.85), 0.5),
 'm_verde': mat('m_verde', (0.05, 0.55, 0.12), 0.5), 'm_blu': mat('m_blu', (0.02, 0.2, 0.75), 0.5),
 'rosso': mat('rosso', (0.75, 0.04, 0.03), 0.5),
 'lucernario': mat('lucernario', (1.0, 1.0, 1.0), 0.5, emis=(0.85, 0.92, 1.0), forza=3.0),
 'faretto': mat('faretto', (1.0, 0.95, 0.85), 0.5, emis=(1.0, 0.92, 0.78), forza=8.0),
 'schermo': mat('schermo', (0.02, 0.04, 0.09), 0.3, emis=(0.18, 0.3, 0.62), forza=2.0),
 'vetro': mat('vetro', (0.9, 0.95, 0.95), 0.05),
}
M['vetro'].node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 1.0
M['vetro'].node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value = 1.05

pav, par, tet, arr, vet, sch = (Ogg('pavimento', 'pavimento'), Ogg('pareti', 'pareti'), Ogg('tetto', 'tetto'), Ogg('arredo', 'arredo'), Ogg('vetri', 'vetri'), Ogg('schermi', 'schermi'))
OGGETTI = (pav, par, tet, arr, vet, sch)
POSTI = {'schermi': [], 'modelli': [], 'gomme': [], 'luci': [], 'faretti': []}

# ------------------------------------------------------------------ la sala
pav.faccia([(-LX, 0, LZ), (LX, 0, LZ), (LX, 0, -LZ), (-LX, 0, -LZ)], M['resina'], (0, 1, 0))
PORTA = 1.3                                                         # mezza larghezza della porta d'ingresso
for (pts, n) in (([(-LX, 0, -LZ), (LX, 0, -LZ), (LX, HG, -LZ), (-LX, HG, -LZ)], (0, 0, 1)),
                 ([(-LX, 0, LZ), (-LX, 0, -LZ), (-LX, HG, -LZ), (-LX, HG, LZ)], (1, 0, 0)),
                 ([(LX, 0, -LZ), (LX, 0, LZ), (LX, HG, LZ), (LX, HG, -LZ)], (-1, 0, 0)),
                 ([(-LX, 0, LZ), (-PORTA, 0, LZ), (-PORTA, HG, LZ), (-LX, HG, LZ)], (0, 0, -1)),
                 ([(PORTA, 0, LZ), (LX, 0, LZ), (LX, HG, LZ), (PORTA, HG, LZ)], (0, 0, -1)),
                 ([(-PORTA, 2.6, LZ), (PORTA, 2.6, LZ), (PORTA, HG, LZ), (-PORTA, HG, LZ)], (0, 0, -1))):
    par.faccia(pts, M['grafite'], n)
# fascia chiara in alto e zoccolo nero su tutte le pareti
for (x0, z0, x1, z1, n) in ((-LX, -LZ, LX, -LZ, (0, 0, 1)), (-LX, LZ, -LX, -LZ, (1, 0, 0)), (LX, -LZ, LX, LZ, (-1, 0, 0))):
    nn = (n[0] * 0.01, 0, n[2] * 0.01)
    par.faccia([(x0 + nn[0], 0, z0 + nn[2]), (x1 + nn[0], 0, z1 + nn[2]), (x1 + nn[0], 0.14, z1 + nn[2]), (x0 + nn[0], 0.14, z0 + nn[2])], M['nero_opaco'], n)
    par.faccia([(x0 + nn[0], 5.9, z0 + nn[2]), (x1 + nn[0], 5.9, z1 + nn[2]), (x1 + nn[0], HG, z1 + nn[2]), (x0 + nn[0], HG, z0 + nn[2])], M['grafite_ch'], n)
# porta d'ingresso: telaio nero, vetro
arr.scatola(-PORTA - 0.06, 1.3, LZ - 0.06, 0.12, 2.6, 0.14, M['nero']); arr.scatola(PORTA + 0.06, 1.3, LZ - 0.06, 0.12, 2.6, 0.14, M['nero'])
arr.scatola(0, 2.66, LZ - 0.06, 2 * PORTA + 0.24, 0.12, 0.14, M['nero'])
vet.faccia([(-PORTA, 0, LZ + 0.02), (PORTA, 0, LZ + 0.02), (PORTA, 2.6, LZ + 0.02), (-PORTA, 2.6, LZ + 0.02)], M['vetro'], (0, 0, -1))
pav.faccia([(-PORTA, 0, LZ), (PORTA, 0, LZ), (PORTA, 0, LZ + 3), (-PORTA, 0, LZ + 3)], M['resina'], (0, 1, 0))
# soffitto nero con il lucernario lungo il centro
LUC = (-1.8, 1.8, -6.2, 5.0)
for (a, b, c, d) in (((-LX, -LZ), (LUC[0], -LZ), (LUC[0], LZ), (-LX, LZ)), ((LUC[1], -LZ), (LX, -LZ), (LX, LZ), (LUC[1], LZ)),
                     ((LUC[0], -LZ), (LUC[1], -LZ), (LUC[1], LUC[2]), (LUC[0], LUC[2])), ((LUC[0], LUC[3]), (LUC[1], LUC[3]), (LUC[1], LZ), (LUC[0], LZ))):
    tet.faccia([(a[0], HG, a[1]), (b[0], HG, b[1]), (c[0], HG, c[1]), (d[0], HG, d[1])], M['nero_opaco'], (0, -1, 0))
HL = HG + 0.6                                                       # il lucernario è un pozzo alto 0,6 m
for (pts, n) in (([(LUC[0], HG, LUC[2]), (LUC[1], HG, LUC[2]), (LUC[1], HL, LUC[2]), (LUC[0], HL, LUC[2])], (0, 0, 1)),
                 ([(LUC[0], HG, LUC[3]), (LUC[1], HG, LUC[3]), (LUC[1], HL, LUC[3]), (LUC[0], HL, LUC[3])], (0, 0, -1)),
                 ([(LUC[0], HG, LUC[2]), (LUC[0], HG, LUC[3]), (LUC[0], HL, LUC[3]), (LUC[0], HL, LUC[2])], (1, 0, 0)),
                 ([(LUC[1], HG, LUC[2]), (LUC[1], HG, LUC[3]), (LUC[1], HL, LUC[3]), (LUC[1], HL, LUC[2])], (-1, 0, 0))):
    tet.faccia(pts, M['bianco'], n)
tet.faccia([(LUC[0], HL, LUC[2]), (LUC[1], HL, LUC[2]), (LUC[1], HL, LUC[3]), (LUC[0], HL, LUC[3])], M['lucernario'], (0, -1, 0))
for zz in np.arange(LUC[2] + 1.2, LUC[3], 1.2): tet.scatola(0, HL - 0.05, zz, LUC[1] - LUC[0], 0.1, 0.08, M['nero'], facce=('-y', '+z', '-z'))
POSTI['luci'].append({'x': 0, 'z': (LUC[2] + LUC[3]) / 2, 'w': LUC[1] - LUC[0], 'd': LUC[3] - LUC[2], 'y': HL})
# binari dei faretti (neri, appesi) con i faretti
YB = HG - 0.9
BIN = [-7.4, -3.2, 3.2, 7.4]
for xb in BIN:
    for zz in (-LZ + 0.6, LZ - 0.6): arr.scatola(xb, (YB + HG) / 2, zz, 0.02, HG - YB, 0.02, M['nero'])
    arr.scatola(xb, YB, 0, 0.06, 0.05, 2 * LZ - 1.0, M['nero'], facce=('-y', '+x', '-x', '+z', '-z'))

# ------------------------------------------------------------------ le gomme: profilo ruotato attorno all'asse
def gomma(o, cx, cy, cz, R, W, Rr, rot=0.0, striscia=None, battistrada='slick', t0=0.0, t1=2 * math.pi, seg=48, cerchio=True, spaccato=False):
    ax = (math.cos(rot), 0.0, -math.sin(rot)); up = (0.0, 1.0, 0.0); side = (ax[1] * up[2] - ax[2] * up[1], ax[2] * up[0] - ax[0] * up[2], ax[0] * up[1] - ax[1] * up[0])
    def P(r, a, t):
        s_, c_ = math.sin(t), math.cos(t)
        return (cx + a * ax[0] + r * (s_ * up[0] + c_ * side[0]), cy + a * ax[1] + r * (s_ * up[1] + c_ * side[1]), cz + a * ax[2] + r * (s_ * up[2] + c_ * side[2]))
    h = R - Rr
    prof = [(Rr, -W * 0.43), (Rr + 0.45 * h, -W * 0.5), (R - 0.1 * h, -W * 0.49), (R, -W * 0.4), (R, W * 0.4), (R - 0.1 * h, W * 0.49), (Rr + 0.45 * h, W * 0.5), (Rr, W * 0.43)]
    N = max(6, int(seg * (t1 - t0) / (2 * math.pi)))
    ts = [t0 + (t1 - t0) * i / N for i in range(N + 1)]
    for i in range(N):
        for j in range(len(prof) - 1):
            (r0, a0), (r1, a1) = prof[j], prof[j + 1]
            q = [P(r0, a0, ts[i]), P(r1, a1, ts[i]), P(r1, a1, ts[i + 1]), P(r0, a0, ts[i + 1])]
            mid = P((r0 + r1) / 2, (a0 + a1) / 2, (ts[i] + ts[i + 1]) / 2); cen = P(0, (a0 + a1) / 2 * (0.0 if j in (3,) else 1.0), (ts[i] + ts[i + 1]) / 2)
            nrm = (mid[0] - cx, mid[1] - cy, mid[2] - cz) if j not in (0, 6) else (ax[0] * (1 if a0 > 0 else -1), 0, ax[2] * (1 if a0 > 0 else -1))
            if spaccato and j in (3,): nrm = (mid[0] - (cx + ax[0] * (a0 + a1) / 2), mid[1] - cy, mid[2] - (cz + ax[2] * (a0 + a1) / 2))
            o.faccia(q, M['gomma'], nrm)
        if striscia:                                                # anello colorato sul fianco (le mescole)
            for sg in (-1, 1):
                a_ = sg * W * 0.506; r0, r1 = Rr + 0.4 * h, Rr + 0.72 * h
                o.faccia([P(r0, a_, ts[i]), P(r1, a_, ts[i]), P(r1, a_, ts[i + 1]), P(r0, a_, ts[i + 1])], M[striscia], (ax[0] * sg, 0, ax[2] * sg))
        if cerchio:                                                 # cerchio e mozzo
            for sg in (-1, 1):
                a_ = sg * W * 0.38
                o.faccia([P(Rr * 0.32, a_, ts[i]), P(Rr, a_, ts[i]), P(Rr, a_, ts[i + 1]), P(Rr * 0.32, a_, ts[i + 1])], M['cerchio'], (ax[0] * sg, 0, ax[2] * sg))
                o.faccia([P(0.0, a_ * 1.06, ts[i]), P(Rr * 0.32, a_, ts[i]), P(Rr * 0.32, a_, ts[i + 1])], M['nero'], (ax[0] * sg, 0, ax[2] * sg))
            o.faccia([P(Rr, -W * 0.43, ts[i]), P(Rr, W * 0.43, ts[i]), P(Rr, W * 0.43, ts[i + 1]), P(Rr, -W * 0.43, ts[i + 1])], M['cerchio'], (cx - P(Rr, 0, ts[i])[0], cy - P(Rr, 0, ts[i])[1], cz - P(Rr, 0, ts[i])[2]))
    if battistrada in ('scolpita', 'scanalata'):
        NB = 64 if battistrada == 'scolpita' else 1
        if battistrada == 'scolpita':                               # tasselli in rilievo su due file sfalsate
            for k in range(NB):
                t = t0 + (t1 - t0) * (k + 0.5) / NB
                if not (t0 <= t <= t1): continue
                for (aa, sh) in ((-W * 0.2, 0), (W * 0.2, 0.5)):
                    tt = t + sh * (t1 - t0) / NB * 0.5
                    p = P(R + 0.008, aa, tt); rx_ = tt
                    loc = (p[0], p[1], p[2])
                    o.scatola(loc[0], loc[1], loc[2], W * 0.32, 0.018, 2 * math.pi * R / NB * 0.55, M['gomma'], rot=rot, rx=-(tt - math.pi / 2) if False else 0.0) if False else None
                    # tassello: quattro vertici sul battistrada spostati in fuori
                    da = W * 0.15; dt = 2 * math.pi / NB * 0.28
                    q = [P(R + 0.012, aa - da, tt - dt), P(R + 0.012, aa + da, tt - dt), P(R + 0.012, aa + da, tt + dt), P(R + 0.012, aa - da, tt + dt)]
                    o.faccia(q, M['gomma'], (p[0] - cx, p[1] - cy, p[2] - cz))
                    for (u0, u1) in ((0, 1), (1, 2), (2, 3), (3, 0)):
                        b0, b1 = q[u0], q[u1]
                        c0 = P(R - 0.002, aa + (-da if u0 in (0, 3) else da), tt + (-dt if u0 in (0, 1) else dt)); c1 = P(R - 0.002, aa + (-da if u1 in (0, 3) else da), tt + (-dt if u1 in (0, 1) else dt))
                        mx, my, mz = (b0[0] + b1[0]) / 2, (b0[1] + b1[1]) / 2, (b0[2] + b1[2]) / 2
                        o.faccia([c0, c1, b1, b0], M['gomma'], (mx - (q[0][0] + q[2][0]) / 2, my - (q[0][1] + q[2][1]) / 2, mz - (q[0][2] + q[2][2]) / 2))
        else:                                                       # 4 scanalature (anni 1999-2008): anelli scuri
            for aa in (-W * 0.27, -W * 0.09, W * 0.09, W * 0.27):
                for i in range(N):
                    q = [P(R + 0.002, aa - 0.006, ts[i]), P(R + 0.002, aa + 0.006, ts[i]), P(R + 0.002, aa + 0.006, ts[i + 1]), P(R + 0.002, aa - 0.006, ts[i + 1])]
                    o.faccia(q, M['nero_opaco'], (P(R, aa, ts[i])[0] - cx, P(R, aa, ts[i])[1] - cy, P(R, aa, ts[i])[2] - cz))
    if spaccato:                                                    # le due facce del taglio: gomma, carcassa, cintura d'acciaio
        for t in (t0, t1):
            sgn = 1 if t == t0 else -1
            tn = (-math.cos(t) * up[0] * 0 + 0, 0, 0)
            for j in range(len(prof) - 1):
                (r0, a0), (r1, a1) = prof[j], prof[j + 1]
                ins = 0.06 * R
                def dentro(r, a):
                    return (r - ins if j in (2, 3, 4) or r > Rr + 0.3 * h else r, a * 0.82)
                i0, i1 = dentro(r0, a0), dentro(r1, a1)
                nrm_t = (math.cos(t + sgn * math.pi / 2) * 0, 0, 0)
                cut_n = (-sgn * math.cos(t) * up[0] - 0, -sgn * math.cos(t) * up[1] + sgn * math.sin(t) * 0, 0)
                # normale del taglio: tangente al giro, verso l'esterno della mezza gomma
                tg = (math.cos(t) * up[0] - math.sin(t) * side[0], math.cos(t) * up[1] - math.sin(t) * side[1], math.cos(t) * up[2] - math.sin(t) * side[2])
                nn = (-tg[0] * sgn, -tg[1] * sgn, -tg[2] * sgn)
                o.faccia([P(r0, a0, t), P(r1, a1, t), P(*i1, t), P(*i0, t)], M['gomma'], nn)
                j0, j1 = (i0[0] - 0.012, i0[1]), (i1[0] - 0.012, i1[1])
                o.faccia([P(*i0, t), P(*i1, t), P(*j1, t), P(*j0, t)], M['carcassa'] if j not in (3,) else M['cintura'], nn)
    return

# 6 piedistalli bianchi: le gomme delle epoche (raggio, larghezza, raggio del cerchio in metri)
EPOCHE = [
 ('anni50', -4.8, -4.6, 0.355, 0.17, 0.205, 'scolpita'),
 ('anni60', -4.8, -0.8, 0.33, 0.24, 0.19, 'scolpita'),
 ('slick71', -4.8, 3.0, 0.33, 0.43, 0.165, 'slick'),
 ('radiale78', 4.8, -4.6, 0.33, 0.45, 0.165, 'slick'),
 ('scanalata98', 4.8, -0.8, 0.33, 0.36, 0.165, 'scanalata'),
 ('oggi', 4.8, 3.0, 0.36, 0.405, 0.23, 'slick'),
]
HP = 0.6
for (id_, x, z, R, W, Rr, bs) in EPOCHE:
    arr.cilindro(x, HP / 2, z, 0.46, HP, M['bianco'], seg=32)
    arr.cilindro(x, HP + 0.008, z, 0.4, 0.016, M['nero_opaco'], seg=32)
    gomma(arr, x, HP + R + 0.016, z, R, W, Rr, rot=0.0, battistrada=bs)
    sx = -1 if x > 0 else 1                                         # la targa guarda verso il centro della sala
    xt = x + sx * 0.75; arr.scatola(xt, 0.45, z, 0.06, 0.9, 0.06, M['nero'])
    arr.scatola(xt, 0.95, z, 0.04, 0.42, 0.62, M['nero'], rx=0.0)
    schermo_args = (xt + sx * 0.022, 0.95, z, 0.56, 0.36, (math.pi / 2) if sx > 0 else (-math.pi / 2))
    sch.scatola(schermo_args[0], 0.95, z, 0.56, 0.36, 0.002, M['schermo'], rot=schermo_args[5], facce=('+z',))
    POSTI['schermi'].append({'id': 'targa_' + id_, 'x': round(schermo_args[0] + sx * 0.004, 4), 'y': 0.95, 'z': z, 'w': 0.56, 'h': 0.36, 'rot': schermo_args[5]})
    POSTI['gomme'].append({'id': id_, 'x': x, 'z': z})
# la parete delle mescole (sinistra): 5 basamenti bianchi, gomme di oggi con il fianco colorato
MESC = [('m_rosso', 'morbida'), ('m_giallo', 'media'), ('m_bianco', 'dura'), ('m_verde', 'intermedia'), ('m_blu', 'bagnato')]
xm = -LX + 0.75
for i, (mm, nome) in enumerate(MESC):
    z = -3.6 + i * 1.8
    arr.scatola(xm, 0.25, z, 0.9, 0.5, 1.0, M['bianco'])
    gomma(arr, xm, 0.5 + 0.36 + 0.005, z, 0.36, 0.405, 0.23, rot=0.0, striscia=mm, battistrada='scanalata' if nome in ('intermedia', 'bagnato') else 'slick')
arr.scatola(-LX + 0.06, 3.1, 0, 0.1, 0.9, 9.6, M['nero'])          # fascia del titolo
sch.scatola(-LX + 0.115, 3.1, 0, 9.4, 0.78, 0.002, M['schermo'], rot=math.pi / 2, facce=('+z',))
POSTI['schermi'].append({'id': 'titolo_mescole', 'x': -LX + 0.12, 'y': 3.1, 'z': 0, 'w': 9.4, 'h': 0.78, 'rot': math.pi / 2})
for zz in (-4.75, 4.75): arr.scatola(-LX + 0.08, 1.9, zz, 0.12, 2.6, 1.3, M['nero'])
sch.scatola(-LX + 0.145, 1.9, -5.95 + 1.2, 1.18, 2.45, 0.002, M['schermo'], rot=math.pi / 2, facce=('+z',)) if False else None
for (zz, id_) in ((-4.75, 'legenda_mescole'), (4.75, 'colori_storia')):
    sch.scatola(-LX + 0.145, 1.9, zz, 1.18, 2.45, 0.002, M['schermo'], rot=math.pi / 2, facce=('+z',))
    POSTI['schermi'].append({'id': id_, 'x': -LX + 0.15, 'y': 1.9, 'z': zz, 'w': 1.18, 'h': 2.45, 'rot': math.pi / 2})
# la vetrina dello spaccato (centro)
VX, VZ = 0.0, -1.2
arr.scatola(VX, 0.25, VZ, 2.2, 0.5, 1.5, M['nero'])
arr.scatola(VX, 0.505, VZ, 2.1, 0.01, 1.4, M['bianco'], facce=('+y',))
for (dx, dz, w, d) in ((0, -0.75, 2.2, 0.01), (0, 0.75, 2.2, 0.01), (-1.1, 0, 0.01, 1.5), (1.1, 0, 0.01, 1.5)):
    vet.scatola(VX + dx, 0.5 + 0.8, VZ + dz, w, 1.6, d, M['vetro'], facce=(('+z', '-z') if d < 0.1 else ('+x', '-x')))
vet.faccia([(VX - 1.1, 2.1, VZ + 0.75), (VX + 1.1, 2.1, VZ + 0.75), (VX + 1.1, 2.1, VZ - 0.75), (VX - 1.1, 2.1, VZ - 0.75)], M['vetro'], (0, 1, 0))
for sx_ in (-1, 1):
    for sz_ in (-1, 1): arr.scatola(VX + sx_ * 1.1, 1.3, VZ + sz_ * 0.75, 0.03, 1.6, 0.03, M['acciaio'] if 'acciaio' in M else M['cerchio'])
gomma(arr, VX, 0.52, VZ, 0.62, 0.62, 0.36, rot=math.pi / 2, battistrada='scanalata', t0=0.0, t1=math.pi, seg=60, cerchio=False, spaccato=True)
# pannello «Dentro la gomma» accanto alla vetrina
arr.scatola(VX + 1.75, 0.75, VZ + 0.0, 0.08, 1.5, 0.08, M['nero']); arr.scatola(VX + 1.75, 1.45, VZ + 0.1, 0.95, 1.35, 0.05, M['nero'])
sch.scatola(VX + 1.75, 1.45, VZ + 0.13, 0.86, 1.26, 0.002, M['schermo'], facce=('+z',))
POSTI['schermi'].append({'id': 'dentro', 'x': VX + 1.75, 'y': 1.45, 'z': VZ + 0.135, 'w': 0.86, 'h': 1.26, 'rot': 0.0})
# parete di fondo: il titolo e 6 grandi pannelli con i fatti
arr.scatola(0, 5.0, -LZ + 0.05, 12.4, 1.0, 0.08, M['nero'])
sch.scatola(0, 5.0, -LZ + 0.092, 12.2, 0.88, 0.002, M['schermo'], facce=('+z',))
POSTI['schermi'].append({'id': 'titolo', 'x': 0, 'y': 5.0, 'z': -LZ + 0.096, 'w': 12.2, 'h': 0.88, 'rot': 0.0})
PF = ['p_marchi', 'p_guerre', 'p_slick', 'p_fornitori', 'p_senna', 'p_curiosita']
for i, id_ in enumerate(PF):
    x = -8.35 + i * 3.34
    arr.scatola(x, 2.6, -LZ + 0.05, 3.0, 2.1, 0.08, M['nero'])
    sch.scatola(x, 2.6, -LZ + 0.092, 2.86, 1.96, 0.002, M['schermo'], facce=('+z',))
    POSTI['schermi'].append({'id': id_, 'x': x, 'y': 2.6, 'z': -LZ + 0.096, 'w': 2.86, 'h': 1.96, 'rot': 0.0})
# parete destra: tre pannelli con gli episodi celebri
for i, id_ in enumerate(['p_indy', 'p_silverstone', 'p_record']):
    z = -4.6 + i * 3.8
    arr.scatola(LX - 0.05, 2.5, z, 0.08, 2.1, 3.0, M['nero'])
    sch.scatola(LX - 0.092, 2.5, z, 2.86, 1.96, 0.002, M['schermo'], rot=-math.pi / 2, facce=('+z',))
    POSTI['schermi'].append({'id': id_, 'x': LX - 0.096, 'y': 2.5, 'z': z, 'w': 2.86, 'h': 1.96, 'rot': -math.pi / 2})
# panca nera davanti alla vetrina, verso l'ingresso
arr.scatola(0, 0.42, 3.9, 2.6, 0.08, 0.6, M['nero_opaco']); arr.scatola(0, 0.2, 3.9, 2.3, 0.36, 0.42, M['nero'])
# percorso di visita: linea rossa tratteggiata a terra
def tratteggio(p0, p1):
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); n = int(L / 0.6)
    for k in range(n):
        a, b = k / n, (k + 0.58) / n
        xa, za = p0[0] + (p1[0] - p0[0]) * a, p0[1] + (p1[1] - p0[1]) * a; xb, zb = p0[0] + (p1[0] - p0[0]) * b, p0[1] + (p1[1] - p0[1]) * b
        nx, nz = -(zb - za), (xb - xa); ln = math.hypot(nx, nz) or 1; nx, nz = nx / ln * 0.04, nz / ln * 0.04
        arr.faccia([(xa - nx, 0.004, za - nz), (xb - nx, 0.004, zb - nz), (xb + nx, 0.004, zb + nz), (xa + nx, 0.004, za + nz)], M['rosso'], (0, 1, 0))
GIRO = [(0, 6.6), (0, 5.1), (-3.0, 5.1), (-3.0, -6.4), (3.0, -6.4), (3.0, 5.1), (1.4, 5.1)]
for i in range(len(GIRO) - 1): tratteggio(GIRO[i], GIRO[i + 1])
# piante negli angoli (Poly Haven, CC0)
POSTI['modelli'] += [{'nome': 'potted_plant_02', 'x': -LX + 0.7, 'y': 0.0, 'z': -LZ + 0.7, 'rot': 0.4, 's': 1.4}, {'nome': 'potted_plant_02', 'x': LX - 0.7, 'y': 0.0, 'z': -LZ + 0.7, 'rot': -0.7, 's': 1.35},
                     {'nome': 'potted_plant_02', 'x': -LX + 0.7, 'y': 0.0, 'z': LZ - 0.7, 'rot': 1.2, 's': 1.3}, {'nome': 'potted_plant_02', 'x': LX - 0.7, 'y': 0.0, 'z': LZ - 0.7, 'rot': 2.0, 's': 1.35}]
# faretti: dove puntano (i binari li reggono)
BERS = [(g[1], HP + g[3], g[2]) for g in EPOCHE] + [(VX, 1.1, VZ), (VX, 1.1, VZ)] + [(xm, 0.9, -3.6 + i * 1.8) for i in range(5)] + \
       [(-8.35 + i * 3.34, 2.6, -LZ) for i in range(6)] + [(LX, 2.5, -4.6 + i * 3.8) for i in range(3)] + [(VX + 1.75, 1.45, VZ + 0.1)]
for (tx, ty, tz) in BERS:
    xb = min(BIN, key=lambda b: abs(b - tx) + (0.0 if abs(b - tx) > 1.2 else 1.5))
    zb = clamp_z = max(-LZ + 1.2, min(LZ - 1.2, tz + (2.4 if tz < -LZ + 1 else 0.0)))
    if abs(tx) > LX - 0.5: xb = BIN[-1] if tx > 0 else BIN[0]; zb = tz
    POSTI['faretti'].append({'x': xb, 'y': YB - 0.12, 'z': zb, 'tx': tx, 'ty': ty, 'tz': tz})
    dx, dy, dz = tx - xb, ty - (YB - 0.12), tz - zb; L = math.sqrt(dx * dx + dy * dy + dz * dz)
    ux, uy, uz = dx / L, dy / L, dz / L
    cxs, cys, czs = xb + ux * 0.14, YB - 0.12 + uy * 0.14, zb + uz * 0.14
    arr.scatola(xb, YB - 0.05, zb, 0.05, 0.1, 0.05, M['nero'])
    yaw_ = math.atan2(ux, uz); pit = math.asin(-uy)
    arr.scatola(cxs, cys, czs, 0.11, 0.11, 0.24, M['nero'], rot=yaw_, rx=pit)
    arr.scatola(cxs + ux * 0.121, cys + uy * 0.121, czs + uz * 0.121, 0.085, 0.085, 0.002, M['faretto'], rot=yaw_, rx=pit, facce=('+z',))

CAMERE = [('ingresso', (0, 1.65, 7.2), (86, 0, 0)), ('mescole', (1.5, 1.65, 0.0), (84, 0, 90)), ('vetrina', (2.4, 1.65, 2.6), (80, 0, 35)),
          ('fondo', (0, 1.65, 1.0), (88, 0, 0)), ('destra', (-1.0, 1.65, 0.5), (86, 0, -90)), ('alto', (0, 6.2, 7.0), (55, 0, 0))]
ANT_MOMENTI = tuple(os.environ.get('ANT', 'giorno,sera').split(','))
GRUPPI = {'pavimento': (2048, 1490), 'pareti': (2048, 2048), 'tetto': (1024, 1024), 'arredo': (2048, 2048)}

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
    M['lucernario'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.6 if sera else 3.0
    M['lucernario'].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = ((0.25, 0.32, 0.6, 1) if sera else (0.85, 0.92, 1.0, 1))
    mondo((0.02, 0.025, 0.04), 0.05)
    if not sera:                                                    # il cielo dal lucernario
        a = add('AREA', 'lucernario', (0, HL - 0.02, (LUC[2] + LUC[3]) / 2), 9000, (0.88, 0.93, 1.0), shape='RECTANGLE', size=LUC[1] - LUC[0], size_y=LUC[3] - LUC[2])
        a.rotation_euler = Euler((0, 0, 0))
    else:
        a = add('AREA', 'lucernario', (0, HL - 0.02, (LUC[2] + LUC[3]) / 2), 500, (0.4, 0.5, 0.9), shape='RECTANGLE', size=LUC[1] - LUC[0], size_y=LUC[3] - LUC[2])
    # luce diffusa dai binari (riempimento per i pannelli) e i faretti veri
    for xb in BIN:
        for zz in (-5.0, 0.0, 5.0):
            add('AREA', 'riemp', (xb, YB - 0.1, zz), 260 if not sera else 340, (1.0, 0.94, 0.85), shape='RECTANGLE', size=0.4, size_y=3.0)
    for f in POSTI['faretti']:
        o = add('SPOT', 'faretto', (f['x'], f['y'], f['z']), 520 if not sera else 640, (1.0, 0.9, 0.75), spot_size=math.radians(34), spot_blend=0.5, shadow_soft_size=0.06)
        d = (B(f['tx'], f['ty'], f['tz']) - B(f['x'], f['y'], f['z'])).normalized(); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

exec(open(os.path.join(_QUI, '..', 'comune_pipe.py')).read())
