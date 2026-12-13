# Arredo della galleria Brawn GP (brawn-v2): bianco, nero e giallo fluo, la stagione 2009.
# Sala 18 x 18 m, soffitto 6,5 m; la BGP 001 al centro (9, 9) su una pedana tonda di raggio 3,2; l'ascensore a est (x = 18, z = 9).
# Pareti con i cartelli già fatti dal sito: nord (identità), ovest (profilo tecnico), sud (storia e gara per gara), est (titolo di Button).
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'maivincitrici'))
from arredo_lib import *

FLUO = (0.62, 0.86, 0.004)
def costruisci_arredo(P, k=0):
    M = materiali(dict(blu=(0.02, 0.02, 0.022), bluchiaro=FLUO, cuscino=(0.02, 0.02, 0.022), coperta=(0.02, 0.02, 0.022),
                       c_blu=(0.015, 0.015, 0.017), c_rosso=FLUO, c_bianco=(0.9, 0.9, 0.9), cordone=(0.015, 0.015, 0.017), bianco=(0.86, 0.86, 0.85)))
    OST = []
    # paletti con i cordoni attorno alla pedana girevole (aperti verso il leggio, a est-sud-est)
    pts = arco(9.0, 9.0, 4.15, 50, 360, 13)
    OST += paletti_linea(M, pts)
    # quattro stendardi appesi negli angoli, girati verso la vettura
    for i, (x, z) in enumerate([(4.2, 4.2), (13.8, 4.2), (4.2, 13.8), (13.8, 13.8)]):
        stendardo(M, f'T_stendardo_{i}', x, z, 6.45, ry=verso(9 - x, 9 - z), alto=2.5, largo=1.45)
    # vetrine lungo la parete ovest (sotto il profilo tecnico) e a nord (sotto la scritta), lontane dal giro della vettura
    vetrina(M, 0.95, 6.0, verso(1, 0), trofeo); vetrina(M, 0.95, 12.0, verso(1, 0), casco)
    vetrina(M, 9.0, 0.95, verso(0, 1), diffusore)
    totem(M, 'T_cartellino_0', 10.55, 0.95, verso(0, 1), w=0.9, h=1.2, col='nero')
    OST += [(0.95, 6.0, 0.95), (0.95, 12.0, 0.95), (9.0, 0.95, 0.95), (10.55, 0.95, 0.5)]
    # angolo nord-ovest: lo schermo con le foto, in diagonale verso il centro
    schermo_piedi(M, 'S_schermo', 2.15, 2.15, verso(1, 1), w=3.0, h=1.7, yc=1.7)
    OST += [(2.15, 2.15, 1.0), (1.2, 3.1, 0.5), (3.1, 1.2, 0.5)]
    # angolo sud-est: l'angolo dei box (resina scura con il bordo giallo fluo), cassettiera, carrello, gomme, lavagna
    pavimento_zona(M, 'box', 12.6, 17.7, 15.2, 17.7, bordo='bluchiaro')
    def cass(bm):
        box(bm, (0, 0, 0.55), (1.2, 0.6, 1.0), 0.012)
        for j in range(6): box(bm, (0, -0.302, 0.18 + j * 0.15), (1.1, 0.01, 0.006))
    pezzo('cassettiera', M['bianco'], cass, (16.6, 0, 17.25), 0.0)
    pezzo('cassettiera_maniglie', M['acciaio'], lambda bm: [box(bm, (0, -0.31, 0.24 + j * 0.15), (0.6, 0.02, 0.015)) for j in range(6)], (16.6, 0, 17.25), 0.0)
    importa('metal_tool_chest', (16.6, 1.05, 17.25))
    importa('industrial_storage_cart', (14.6, 0, 17.0))
    importa('metal_toolbox', (14.2, 0.88, 17.0), ry=0.3)
    importa('combination_wrench', (15.0, 0.885, 16.85), ry=1.2, prefisso='L_ph_')
    pila_gomme(M, 13.2, 16.9, 4); pila_gomme(M, 17.2, 15.9, 3)
    lavagna(M, 'T_lavagna_0', 12.9, 15.5, verso(-1, -1))
    OST += [(16.6, 17.2, 0.75), (14.6, 17.0, 0.95), (13.2, 16.9, 0.45), (17.2, 15.9, 0.45), (12.9, 15.5, 0.4)]
    # angolo nord-est (accanto all'ascensore): il motore Mercedes V8 sul cavalletto e l'ala posteriore
    motore(M, 15.9, 1.5, verso(0, 1)); OST += [(15.5, 1.5, 0.75), (16.4, 1.5, 0.75)]
    alettone(M, 12.6, 1.2, verso(0, 1)); OST += [(12.2, 1.2, 0.7), (13.0, 1.2, 0.7)]
    # angolo sud-ovest: panca verso la vettura e una pianta
    panca(M, 4.6, 14.6, verso(1, -1)); OST += [(4.6, 14.6, 0.55), (4.0, 14.0, 0.5), (5.2, 15.2, 0.5)]
    panca(M, 9.0, 15.4, verso(0, -1)); OST += [(9.0, 15.4, 0.55), (8.2, 15.4, 0.5), (9.8, 15.4, 0.5)]
    for (x, z) in [(1.3, 16.7), (16.9, 6.0), (16.9, 12.0)]:
        importa('potted_plant_02', (x, 0, z), ry=x * 0.7, s=2.2, prefisso='L_ph_'); OST.append((x, z, 0.6))
    for o in PEZZI:
        nm = o.active_material.name if o.active_material else ''
        o['gruppo'] = 'arredo' if nm.startswith(('A_', 'T_')) else 'libero'
        o['contesto'] = False
    return PEZZI, OST
