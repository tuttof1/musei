# Arredo della cupola Red Bull (v4): showroom moderno nei colori della squadra (blu notte, rosso, giallo).
# Usa i pezzi di arredo_williams.py; stesse regole sui nomi dei materiali (A_ cotto, T_ scritte, L_ liberi, V_ vetro, S_ schermi).
import math
from mathutils import Matrix, Vector
import arredo_williams as AW
from arredo_williams import (mat, pezzo, pezzo_piano, piano, box, cil, tubo, tornio, verso, PEZZI, importa,
                             vetrina, trofeo, casco_colori, volante_moderno, ruota_moderna, power_unit, ala_anteriore,
                             simulatore, pila_gomme, panca, chiudi)

def materiali_rb():
    M = AW.materiali()
    M['blu'] = mat('A_rb_blu', (0.015, 0.02, 0.07), 0.35)
    M['cuscino'] = mat('A_rb_cuscino', (0.02, 0.025, 0.08), 0.8)
    M['rosso'] = mat('A_rb_rosso', (0.6, 0.01, 0.05), 0.4)
    M['giallo'] = mat('A_rb_giallo', (0.9, 0.62, 0.0), 0.4)
    M['cordone'] = mat('L_rb_cordone', (0.55, 0.01, 0.04), 0.85)
    return M

def altezza_cupola(P, x, z):
    A, Bb, OZ, HW, HD = P['A'], P['B'], P['OZ'], P['HW'], P['HD']
    f = min(1.0, math.hypot(x / A, (z - OZ) / Bb))
    return HW + (HD - HW) * math.sqrt(max(0.0, 1 - f * f))

def paletti_rett(M, p):
    # cordoni davanti al lato lungo della pedana (quello che guarda il centro della cupola)
    x0, z0, w, d, rot = p['x'], p['z'], p['w'], p['d'], p.get('rot', 0.0)
    # direzione del lato lungo e verso il centro
    ux, uz = math.cos(rot), -math.sin(rot)
    nx, nz = -uz, ux
    if (0 - x0) * nx + (-8 - z0) * nz < 0: nx, nz = -nx, -nz
    off = d / 2 + 0.75
    ts = [-w / 2 - 0.3, -w / 6, w / 6, w / 2 + 0.3]
    if p.get('leggio'):   # lascio aperto il lato del leggio, così si legge da vicino
        lt = (p['leggio'][0] - x0) * ux + (p['leggio'][1] - z0) * uz
        ts = ts[1:] if lt < 0 else ts[:-1]
    pts = [(x0 + nx * off + ux * t, z0 + nz * off + uz * t) for t in ts]
    def k(bm):
        for x, z in pts:
            p_ = AW.B(x, 0, z)
            tornio(bm, [(0.0, 0.0), (0.17, 0.0), (0.17, 0.025), (0.05, 0.05), (0.028, 0.08), (0.028, 0.9), (0.045, 0.93), (0.045, 0.98), (0.0, 1.0)], seg=24, c=(p_.x, p_.y, 0))
    pezzo('paletti', M['cromo'], k, (0, 0, 0))
    def kc(bm):
        for (xa, za), (xb, zb) in zip(pts, pts[1:]):
            prev = None
            for i in range(11):
                t = i / 10; q = AW.B(xa + (xb - xa) * t, 0.9 - 0.16 * math.sin(math.pi * t), za + (zb - za) * t)
                if prev is not None: tubo(bm, prev, q, 0.022, 8)
                prev = q
    pezzo('cordoni', M['cordone'], kc, (0, 0, 0))
    return pts

def stendardo_rb(M, P, i, x, z):
    yA = altezza_cupola(P, x, z) - 0.2
    pezzo('stendardo_asta', M['acciaio'], lambda bm: (cil(bm, (0, 0, 6.62), 0.02, 0.02, 1.8, 12, asse='x'), tubo(bm, (-0.85, 0, 6.62), (-0.85, 0, yA), 0.004, 6), tubo(bm, (0.85, 0, 6.62), (0.85, 0, yA), 0.004, 6)), (x, 0, z))
    pezzo_piano(f'stendardo_rb_{i}', mat(f'T_stendardo_rb_{i}', (1, 1, 1), 0.7), 1.6, 3.7, (x, 6.6 - 1.86, z), 0.0, doppio=True, spessore=0.01)

def pit_stop(M, x, z, ry):
    # angolo del pit stop: sollevatore anteriore, pistole avvitatrici su un carrello, gomme con le termocoperte
    pezzo('pit_pedana', M['box'], lambda bm: box(bm, (0, 0, 0.004), (5.2, 3.6, 0.008)), (x, 0, z), ry)
    pezzo('pit_righe', M['giallo'], lambda bm: [box(bm, (0, sy, 0.009), (5.2, 0.1, 0.004)) for sy in (-1.75, 1.75)], (x, 0, z), ry)
    def jack(bm):
        tubo(bm, (-1.6, 0.6, 0.12), (-1.6, -0.9, 1.05), 0.035)
        box(bm, (-1.6, 0.75, 0.1), (0.6, 0.3, 0.12), 0.01)
        cil(bm, (-1.85, 0.75, 0.05), 0.05, 0.05, 0.04, 16, asse='x'); cil(bm, (-1.35, 0.75, 0.05), 0.05, 0.05, 0.04, 16, asse='x')
    pezzo('pit_sollevatore', M['rosso'], jack, (x, 0, z), ry)
    pezzo('pit_carrello', M['blu'], lambda bm: (box(bm, (0.9, 0.9, 0.45), (1.0, 0.55, 0.9), 0.015)), (x, 0, z), ry)
    def pistole(bm):
        for i in range(3):
            cil(bm, (0.6 + i * 0.3, 0.9, 0.98), 0.05, 0.05, 0.22, 16, asse='y')
            box(bm, (0.6 + i * 0.3, 0.98, 0.93), (0.05, 0.05, 0.12))
    pezzo('pit_pistole', M['nero'], pistole, (x, 0, z), ry)
    q = Matrix.Rotation(ry, 4, 'Z')
    for dx, dy, n in ((2.0, 0.9, 4), (2.0, -0.1, 4), (1.3, -1.1, 3)):
        v = q @ Vector((dx, dy, 0))
        pila_gomme(M, x + v.x, z - v.y, n, coperta=True, banda=mat('A_banda_rossa', (0.75, 0.04, 0.05), 0.5))

def costruisci_arredo(P, sala='s1'):
    M = materiali_rb(); O = []
    for nome, p in P['posti'].items():
        if p['tipo'] == 'parete':
            pts = paletti_rett(M, p)
    # fianco sinistro (verso B2/B3): due vetrine e l'angolo del pit stop
    casco_colori(M, -26.0, -4.0, verso(1, 0), mat('L_rb_casco_blu', (0.02, 0.03, 0.15), 0.12), mat('L_rb_casco_rosso', (0.7, 0.02, 0.06), 0.12), mat('L_rb_casco_giallo', (0.95, 0.7, 0.0), 0.12))
    vetrina(M, -26.0, -4.0, verso(1, 0), lambda *a: None)
    vetrina(M, -26.0, -11.5, verso(1, 0), trofeo)
    O += [(-26.0, -4.0, 0.95), (-26.0, -11.5, 0.95)]
    pit_stop(M, -29.0, -18.5, verso(1, 0.25))
    O += [(-29.0, -18.5, 2.0), (-27.0, -17.5, 0.8), (-27.0, -20.0, 0.8)]
    # fianco destro: power unit, ala anteriore, simulatore, volante in vetrina
    power_unit(M, 26.0, -4.0, verso(-1, 0)); O += [(26.0, -3.6, 0.7), (26.0, -4.4, 0.7)]
    ala_anteriore(M, 26.0, -11.5, verso(-1, 0), M['rosso']); O += [(26.0, -10.7, 0.6), (26.0, -11.5, 0.6), (26.0, -12.3, 0.6)]
    simulatore(M, 28.5, -20.0, verso(-1, -0.2)); O += [(28.0, -20.0, 0.9), (29.5, -20.0, 0.9)]
    vetrina(M, 21.5, -21.5, verso(-0.6, 1), volante_moderno); O += [(21.5, -21.5, 0.95)]
    ruota_moderna(M, -21.5, -8.0, verso(1, 0), mat('A_banda_gialla', (0.95, 0.75, 0.0), 0.5)); O += [(-21.5, -8.0, 0.8)]
    # piazzetta davanti all'ascensore: panche e piante
    for x in (-8.5, 8.5):
        panca(M, x, 10.0, 0.0); O += [(x - 0.8, 10.0, 0.5), (x, 10.0, 0.5), (x + 0.8, 10.0, 0.5)]
    for (x, z) in [(-5.8, 15.0), (5.8, 15.0), (-31.0, -8.0), (31.0, -8.0)]:
        importa('potted_plant_02', (x, 0, z), ry=x * 0.7 + z, s=2.3, prefisso='L_ph_'); O.append((x, z, 0.6))
    for i, (x, z) in enumerate([(-6.8, 0.0), (6.8, 0.0), (-6.8, -16.0), (6.8, -16.0)]): stendardo_rb(M, P, i, x, z)
    return chiudi(O)
