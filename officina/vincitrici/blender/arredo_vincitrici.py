# Arredo del Museo delle vincitrici senza titolo v3 (stesso metodo della Sala 1 del Williams v4), un piano per epoca:
# PT anni '50-'70 (giallo), P1 1977-2005 (rosso), P2 2006-2011 (blu), P3 2012-2024 (verde).
# Pezzi base da officina/script/arredo_williams.py (letto, non modificato) e dai pezzi del Renault v2. Coordinate three.js.
import math
import arredo_renault as AR
from arredo_renault import AW, mat, importa, verso, stendardo, angolo_box

def materiali():
    M = AR.materiali()
    M.update(
        blu=mat('A_grafite_v', (0.05, 0.05, 0.055), 0.45), bluchiaro=mat('A_rosso_v', (0.62, 0.05, 0.06), 0.4), giallo=mat('A_bordo_v', (0.85, 0.62, 0.04), 0.5),
        coperta=mat('A_coperta_rossa', (0.55, 0.04, 0.05), 0.9), cuscino=mat('A_cuscino_grafite', (0.09, 0.09, 0.1), 0.85),
        cordone=mat('L_cordone_rosso', (0.55, 0.03, 0.04), 0.9),
        c_bianco=mat('L_casco_bianco', (0.9, 0.9, 0.9), 0.15), c_blu=mat('L_casco_blu', (0.02, 0.05, 0.25), 0.15), c_rosso=mat('L_casco_rosso', (0.7, 0.03, 0.04), 0.15))
    return M

def alza(n0, y):
    for o in AW.PEZZI[n0:]: o.location.z += y

def costruisci(DATI):
    M = materiali()
    YL = DATI['livelli']
    OST = {'L%d' % k: [] for k in range(len(YL))}
    PZ = {}
    def pz(L, n0): PZ.setdefault(L, []).extend(AW.PEZZI[n0:])
    def vetrina(L, y, x, z, ry, cont): n0 = len(AW.PEZZI); AW.vetrina(M, x, z, ry, cont); alza(n0, y); pz(L, n0); OST[L].append((x, z, 0.95))
    def panca(L, y, x, z, ry):
        n0 = len(AW.PEZZI); AW.panca(M, x, z, ry); alza(n0, y); pz(L, n0)
        c, s = math.cos(ry), math.sin(ry)
        OST[L].extend([(x - 0.8 * c, z + 0.8 * s, 0.55), (x, z, 0.55), (x + 0.8 * c, z - 0.8 * s, 0.55)])
    def schermo(L, y, x, z, ry):
        n0 = len(AW.PEZZI); AW.schermo(M, x, z, ry); alza(n0, y); pz(L, n0)
        c, s = math.cos(ry), math.sin(ry)
        OST[L].extend([(x + 1.6 * c, z - 1.6 * s, 0.5), (x - 1.6 * c, z + 1.6 * s, 0.5), (x, z, 0.5)])
    def pianta(L, y, x, z):
        n0 = len(AW.PEZZI); importa('potted_plant_02', (x, y, z), ry=x * 0.7 + y, s=2.3, prefisso='L_ph_'); pz(L, n0); OST[L].append((x, z, 0.6))
    def podio(L, y, x, z, ry):
        n0 = len(AW.PEZZI); AW.podio(M, x, z, ry); alza(n0, y); pz(L, n0)
        c, s = math.cos(ry), math.sin(ry)
        for dx, dy, r in [(-1.55, 0, 0.85), (0, 0, 0.85), (1.55, 0, 0.85), (-2.0, 0.95, 0.6), (0, 0.95, 0.6), (2.0, 0.95, 0.6)]:
            OST[L].append((x + dx * c - dy * s, z - (dx * s + dy * c), r))
    def box_(L, y, x0, x1, z0, z1, fronte):
        n0 = len(AW.PEZZI); OST[L].extend(angolo_box(M, x0, x1, z0, z1, y, fronte)); pz(L, n0)
    def motore(L, y, x, z, ry):
        n0 = len(AW.PEZZI); AW.motore(M, x, z, ry); alza(n0, y); pz(L, n0); OST[L].extend([(x - 0.4, z, 0.75), (x + 0.5, z, 0.75)])
    def alettone(L, y, x, z, ry):
        n0 = len(AW.PEZZI); AW.alettone(M, x, z, ry); alza(n0, y); pz(L, n0); OST[L].extend([(x - 0.4, z, 0.7), (x + 0.4, z, 0.7)])
    def ruota(L, y, x, z, ry):
        n0 = len(AW.PEZZI); AW.ruota_espo(M, x, z, ry); alza(n0, y); pz(L, n0); OST[L].append((x, z, 0.8))

    # paletti con cordoni davanti a tutte le pedane a parete
    for nome, p in DATI['posti'].items():
        if p['tipo'] != 'parete': continue
        L = 'L%d' % p['livello']; n0 = len(AW.PEZZI)
        AW.paletti(M, p['x'], p['z'], tuple(p['verso'])); alza(n0, p['y']); pz(L, n0)
        a0 = math.atan2(p['verso'][1], p['verso'][0])
        for a in (-75, -37.5, 0, 37.5, 75):
            t = a0 + math.radians(a); OST[L].append((p['x'] + 3.85 * math.cos(t), p['z'] + 3.85 * math.sin(t), 0.25))
    # stendardi: quattro per piano lungo la linea z = 22 (tra le isole), con i numeri veri delle squadre del piano
    for k, y in enumerate(YL):
        L = 'L%d' % k; n0 = len(AW.PEZZI)
        for j, x in enumerate([5.0, 13.0, 43.0, 51.0]): stendardo(M, 4 * k + j, x, 22.0, y + 6.98, y + 2.95)
        pz(L, n0)

    # ---------------- PIANO TERRA (anni '50-'70): il podio delle vincitrici, schermo, vetrine, box
    L, y = 'L0', YL[0]
    podio(L, y, 12.0, 10.6, verso(0, 1))
    schermo(L, y, 0.55, 22.0, verso(1, 0)); panca(L, y, 4.6, 22.0, verso(1, 0))
    vetrina(L, y, 0.9, 12.0, verso(1, 0), AW.trofeo); vetrina(L, y, 0.9, 32.0, verso(1, 0), AW.casco)
    box_(L, y, 38.5, 48.5, 6.6, 10.2, +1)
    ruota(L, y, 45.0, 37.0, verso(0, -1))
    for (x, z) in [(1.2, 1.2), (54.8, 1.2), (1.2, 42.8), (54.8, 42.8)]: pianta(L, y, x, z)
    # ---------------- PRIMO PIANO (1977-2005): motore, alettone, vetrine, box
    L, y = 'L1', YL[1]
    motore(L, y, 12.0, 11.0, 0.0); alettone(L, y, 44.0, 11.0, 0.0)
    vetrina(L, y, 0.9, 16.0, verso(1, 0), AW.volante); vetrina(L, y, 0.9, 28.0, verso(1, 0), AW.casco)
    schermo(L, y, 0.55, 36.5, verso(1, 0)); panca(L, y, 4.6, 36.5, verso(1, 0))
    box_(L, y, 38.5, 48.5, 30.6, 34.2, -1)
    ruota(L, y, 12.0, 32.5, verso(0, -1))
    for (x, z) in [(1.2, 1.2), (54.8, 1.2), (1.2, 42.8), (54.8, 42.8)]: pianta(L, y, x, z)
    # ---------------- SECONDO PIANO (2006-2011): schermo, vetrine, motore e ruota nel quadrante libero
    L, y = 'L2', YL[2]
    schermo(L, y, 0.55, 22.0, verso(1, 0)); panca(L, y, 4.6, 22.0, verso(1, 0))
    vetrina(L, y, 0.9, 12.0, verso(1, 0), AW.volante); vetrina(L, y, 0.9, 32.0, verso(1, 0), AW.trofeo)
    motore(L, y, 14.0, 33.0, 0.0); ruota(L, y, 9.0, 33.5, verso(0, -1))
    for (x, z) in [(1.2, 1.2), (54.8, 1.2), (1.2, 42.8), (54.8, 42.8)]: pianta(L, y, x, z)
    # ---------------- TERZO PIANO (2012-2024): podio, box lungo la parete sud, schermo, vetrine
    L, y = 'L3', YL[3]
    podio(L, y, 12.0, 33.4, verso(0, -1))
    box_(L, y, 18.0, 30.0, 39.6, 43.4, -1)
    schermo(L, y, 0.55, 22.0, verso(1, 0)); panca(L, y, 4.6, 22.0, verso(1, 0))
    vetrina(L, y, 0.9, 12.0, verso(1, 0), AW.casco); alettone(L, y, 6.0, 40.0, 0.0)
    for (x, z) in [(1.2, 1.2), (54.8, 1.2), (1.2, 42.8), (54.8, 42.8)]: pianta(L, y, x, z)
    for L in PZ: PZ[L] = list(dict.fromkeys(PZ[L]))
    return PZ, OST
