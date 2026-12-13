# Arredo delle sei sale delle Mai vincitrici (maivincitrici-v2), una per epoca.
# Ogni sala: 46 x 34 m, soffitto 7,5 m, pedane lungo le pareti nord (z = 1,45) e sud (z = 32,55), isole al centro (z = 17),
# varchi a ovest e a est (z 13..21). Ogni sala ha i colori della sua epoca e un angolo d'epoca a sud-est.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arredo_lib import *

COLORI = ['cc5c14', 'b22124', '2654a8', '147a6b', '5c3394', 'cc990f']
def lin(h, f=1.0):
    return tuple(min(1.0, (int(h[i:i + 2], 16) / 255) ** 2.2 * f) for i in (0, 2, 4))

def varchi_liberi(P, k):
    # gli intervalli liberi lungo le pareti nord e sud (tra una pedana e l'altra)
    x0 = P['sale'][k][0]; x1 = x0 + P['dim'][0]
    righe = {'N': [], 'S': []}
    for n, p in P['posti'].items():
        if p['livello'] != k or p['forma'] != 'rett': continue
        righe['N' if p['verso'][1] > 0 else 'S'].append((p['x'] - p['w'] / 2, p['x'] + p['w'] / 2))
    out = {}
    for r, iv in righe.items():
        iv.sort(); g = []
        for (a0, a1), (b0, b1) in zip(iv, iv[1:]):
            if b0 - a1 > 3.0: g.append((a1, b0))
        out[r] = g
    return out

def costruisci_arredo(P, k):
    x0 = P['sale'][k][0]; W, D = P['dim']; x1 = x0 + W; c = COLORI[k]
    M = materiali(dict(blu=lin(c, 0.35), bluchiaro=lin(c), cuscino=(0.03, 0.03, 0.033), coperta=lin(c, 0.5),
                       c_bianco=(0.88, 0.88, 0.88), c_blu=lin(c), c_rosso=(0.02, 0.02, 0.022), cordone=lin(c, 0.6), bianco=(0.86, 0.86, 0.85)))
    M['moquette'] = mat('A_moquette', (0.07, 0.08, 0.1), 0.95)
    OST = []
    # ---- paletti con i cordoni davanti alle pedane di parete (dal lato opposto al leggio) e attorno alle isole
    for n, p in P['posti'].items():
        if p['livello'] != k: continue
        if p['forma'] == 'rett':
            if p['verso'][1] > 0: pts = [(p['x'] - 3.05, 3.3), (p['x'] - 0.65, 3.3), (p['x'] + 1.75, 3.3)]
            else: pts = [(p['x'] - 1.75, D - 3.3), (p['x'] + 0.65, D - 3.3), (p['x'] + 3.05, D - 3.3)]
            OST += paletti_linea(M, pts)
        else:
            lx, lz = p['leggio'][0] - p['x'], p['leggio'][1] - p['z']; a = math.degrees(math.atan2(lz, lx))
            OST += paletti_linea(M, arco(p['x'], p['z'], 4.1, a + 30, a + 330, 12))
    # ---- lungo le pareti, tra una pedana e l'altra: vetrine, motore, ala, ruota
    giro = {0: ['casco', 'motore', 'volante', 'alettone', 'ruota', 'casco'], 1: ['casco', 'alettone', 'volante', 'ruota', 'motore', 'casco'],
            2: ['casco', 'motore', 'volante', 'alettone', 'ruota', 'casco'], 3: ['casco', 'alettone', 'volante', 'ruota', 'casco', 'motore'],
            4: ['casco', 'ruota', 'volante', 'alettone', 'casco', 'ruota'], 5: ['casco', 'volante', 'alettone', 'ruota', 'casco', 'volante']}[k]
    posti_muro = []
    vl = varchi_liberi(P, k)
    for r in ('N', 'S'):
        for (a, b) in vl[r]:
            xs = [(a + b) / 2] if b - a < 9 else [a + (b - a) * 0.3, a + (b - a) * 0.7]
            for x in xs: posti_muro.append((r, x))
    for i, (r, x) in enumerate(posti_muro):
        cosa = giro[i % len(giro)]
        z = 1.0 if r == 'N' else D - 1.0; ry = verso(0, 1) if r == 'N' else verso(0, -1)
        if cosa == 'casco': vetrina(M, x, z, ry, casco); OST.append((x, z, 0.95))
        elif cosa == 'volante': vetrina(M, x, z, ry, volante); OST.append((x, z, 0.95))
        elif cosa == 'motore':
            if k == 5: motore_ibrido(M, x, z + (0.2 if r == 'N' else -0.2), ry)
            else: motore(M, x, z + (0.2 if r == 'N' else -0.2), ry)
            OST += [(x - 0.45, z, 0.75), (x + 0.45, z, 0.75)]
        elif cosa == 'alettone': alettone(M, x, z, ry); OST += [(x - 0.4, z, 0.7), (x + 0.4, z, 0.7)]
        elif cosa == 'ruota': ruota_espo(M, x, z, ry); OST.append((x, z, 0.8))
    # ---- quattro stendardi appesi, girati verso chi cammina lungo la sala
    for i, (x, z) in enumerate([(8.5, 9.0), (37.5, 9.0), (8.5, 25.0), (37.5, 25.0)]):
        stendardo(M, f'T_stendardo_{k}_{i}', x0 + x, z, 7.4, ry=verso(-1, 0), alto=2.9, largo=1.5)
    # ---- piante ai lati del varco d'ingresso (o dell'ascensore)
    for z in (12.4, 21.6):
        importa('potted_plant_02', (x0 + 1.3, 0, z), ry=z * 0.7 + k, s=2.2, prefisso='L_ph_'); OST.append((x0 + 1.3, z, 0.6))
    # ---- parete est, metà nord: lo schermo con le foto e una panca davanti
    zs = 7.2 if k == 5 else 8.0
    schermo_parete(M, f'S_schermo_{k}', x1 - 0.06, zs, verso(-1, 0), w=4.4, h=2.5, yc=2.6)
    panca(M, x1 - 5.2, zs, verso(1, 0)); OST += [(x1 - 5.2, zs, 0.55), (x1 - 5.2, zs - 0.8, 0.5), (x1 - 5.2, zs + 0.8, 0.5)]
    # ---- angolo d'epoca a sud-est
    za = 24.6 if k == 5 else 22.6; zb = 29.7
    zc = (za + zb) / 2
    if k == 0:   # 1975-1991: l'officina, gomme senza coperte, banco di legno, la lavagna dei box
        pavimento_zona(M, 'box', x1 - 6.6, x1 - 0.2, za, zb, bordo='giallo')
        banco_lavoro(M, x1 - 0.75, zc, verso(-1, 0), L=2.4)
        importa('metal_toolbox', (x1 - 0.75, 0.93, zc - 0.5), ry=1.4)
        importa('combination_wrench', (x1 - 0.7, 0.935, zc + 0.4), ry=0.4, prefisso='L_ph_')
        importa('pliers', (x1 - 0.9, 0.935, zc + 0.8), ry=-0.6, prefisso='L_ph_')
        importa('tool_cart', (x1 - 1.2, 0, za + 0.9), ry=math.pi / 2)
        pila_gomme(M, x1 - 4.6, za + 0.8, 4, coperta=False); pila_gomme(M, x1 - 5.5, za + 1.5, 3, coperta=False); pila_gomme(M, x1 - 4.8, zb - 0.8, 4, coperta=False)
        lavagna(M, f'T_lavagna_{k}', x1 - 5.9, zc + 0.6, verso(-1, -0.2))
        OST += [(x1 - 0.75, zc - 0.6, 0.65), (x1 - 0.75, zc + 0.6, 0.65), (x1 - 1.2, za + 0.9, 0.8), (x1 - 4.6, za + 0.8, 0.45), (x1 - 5.5, za + 1.5, 0.45), (x1 - 4.8, zb - 0.8, 0.45), (x1 - 5.9, zc + 0.6, 0.4)]
    elif k == 1:   # 1991-2002: il muretto dei box con i monitor a tubo, gomme con le coperte
        pavimento_zona(M, 'box', x1 - 6.6, x1 - 0.2, za, zb, bordo='bluchiaro')
        muretto_box(M, x1 - 1.4, zc, verso(-1, 0), L=3.6, tv=3)
        for zz in (zc - 1.2, zc + 1.2): importa('metal_stool_02', (x1 - 2.6, 0, zz), ry=zz)
        pila_gomme(M, x1 - 4.8, za + 0.8, 4); pila_gomme(M, x1 - 5.7, za + 1.6, 3); pila_gomme(M, x1 - 4.9, zb - 0.8, 4)
        lavagna(M, f'T_lavagna_{k}', x1 - 6.0, zc + 0.4, verso(-1, -0.2))
        OST += [(x1 - 1.4, zc - 1.2, 0.75), (x1 - 1.4, zc, 0.75), (x1 - 1.4, zc + 1.2, 0.75), (x1 - 2.6, zc - 1.2, 0.35), (x1 - 2.6, zc + 1.2, 0.35),
                (x1 - 4.8, za + 0.8, 0.45), (x1 - 5.7, za + 1.6, 0.45), (x1 - 4.9, zb - 0.8, 0.45), (x1 - 6.0, zc + 0.4, 0.4)]
    elif k == 2:   # 2002-2006: lo spazio ospiti dei grandi marchi, divani e bancone
        pavimento_zona(M, 'moquette', x1 - 6.6, x1 - 0.2, za, zb, bordo='bluchiaro')
        bancone(M, x1 - 0.7, zc, verso(-1, 0), L=3.4)
        importa('sofa_02', (x1 - 4.2, 0, za + 1.0), ry=verso(0, 1) + math.pi)
        importa('sofa_02', (x1 - 4.2, 0, zb - 1.0), ry=verso(0, -1) + math.pi)
        importa('modern_coffee_table_01', (x1 - 4.2, 0, zc), ry=math.pi / 2)
        importa('modern_arm_chair_01', (x1 - 5.9, 0, zc), ry=verso(1, 0) + math.pi)
        importa('potted_plant_02', (x1 - 0.8, 0, za + 0.4), s=2.0, prefisso='L_ph_')
        OST += [(x1 - 0.7, zc - 1.1, 0.6), (x1 - 0.7, zc, 0.6), (x1 - 0.7, zc + 1.1, 0.6), (x1 - 4.2, za + 1.0, 0.95), (x1 - 4.2, zb - 1.0, 0.95), (x1 - 4.2, zc, 0.65), (x1 - 5.9, zc, 0.55), (x1 - 0.8, za + 0.4, 0.55)]
    elif k == 3:   # 2008-2010: il tavolo dei tecnici con i portatili
        pavimento_zona(M, 'box', x1 - 6.6, x1 - 0.2, za, zb, bordo='bluchiaro')
        scrivania_tecnici(M, x1 - 1.6, zc - 1.6, verso(-1, 0)); scrivania_tecnici(M, x1 - 1.6, zc + 1.6, verso(-1, 0))
        pila_gomme(M, x1 - 5.0, za + 0.8, 4); pila_gomme(M, x1 - 5.0, zb - 0.8, 4)
        lavagna(M, f'T_lavagna_{k}', x1 - 5.8, zc, verso(-1, 0))
        OST += [(x1 - 1.6, zc - 2.1, 0.6), (x1 - 1.6, zc - 1.1, 0.6), (x1 - 1.6, zc + 1.1, 0.6), (x1 - 1.6, zc + 2.1, 0.6), (x1 - 2.5, zc - 1.6, 0.5), (x1 - 2.5, zc + 1.6, 0.5),
                (x1 - 5.0, za + 0.8, 0.45), (x1 - 5.0, zb - 0.8, 0.45), (x1 - 5.8, zc, 0.4)]
    elif k == 4:   # 2011-2012: le gomme Pirelli con le bande colorate, il KERS e il DRS
        pavimento_zona(M, 'box', x1 - 6.6, x1 - 0.2, za, zb, bordo='bluchiaro')
        for i, (nome, col) in enumerate([('rossa', (0.75, 0.02, 0.02)), ('gialla', (0.85, 0.62, 0.0)), ('bianca', (0.86, 0.86, 0.86)), ('azzurra', (0.15, 0.45, 0.85))]):
            pila_gomme_banda(M, x1 - 1.2, za + 0.9 + i * 1.3, 3, col, nome); OST.append((x1 - 1.2, za + 0.9 + i * 1.3, 0.45))
        totem(M, 'T_pannello_kers', x1 - 4.4, za + 1.2, verso(-1, -0.4), w=1.4, h=1.9, col='blu')
        totem(M, 'T_pannello_drs', x1 - 4.4, zb - 1.2, verso(-1, 0.4), w=1.4, h=1.9, col='blu')
        OST += [(x1 - 4.4, za + 1.2, 0.8), (x1 - 4.4, zb - 1.2, 0.8)]
    else:   # 2014-2026: la power unit ibrida, il simulatore e il pannello che li spiega
        pavimento_zona(M, 'box', x1 - 6.6, x1 - 0.2, za, zb, bordo='bluchiaro')
        motore_ibrido(M, x1 - 4.6, zc, verso(-1, 0))
        simulatore(M, f'S_sim_{k}', x1 - 1.6, zc, verso(-1, 0))
        totem(M, 'T_pannello_ibrido', x1 - 4.6, zb - 0.6, verso(-1, 0.3), w=1.4, h=1.9, col='blu')
        OST += [(x1 - 4.6, zc - 0.4, 0.8), (x1 - 4.6, zc + 0.4, 0.8), (x1 - 1.6, zc - 0.6, 0.8), (x1 - 1.6, zc + 0.6, 0.8), (x1 - 2.4, zc, 0.6), (x1 - 4.6, zb - 0.6, 0.8)]
    for o in PEZZI:
        nm = o.active_material.name if o.active_material else ''
        o['gruppo'] = 'arredo' if nm.startswith(('A_', 'T_')) else 'libero'
        o['contesto'] = False
    return PEZZI, OST
