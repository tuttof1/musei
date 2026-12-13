# Museo Brabham v2: le stesse due sale della v1 (brabham.py) con il «salto di qualità» del Williams v4:
# arredo cotto con la luce della sala, 128 campioni, mappe da 2048 px, OpenImageDenoise.
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brabham as BR                    # costruisce la sala (s) e i DATI come nella v1
from lib2 import costruisci_e_cuoci2
import arredo_comune as A
AW = A.AW
D = BR.D; B0 = BR.B0; PI = math.pi

def arredo():
    M = A.materiali((0.03, 0.06, 0.17), (0.1, 0.22, 0.55))
    P = BR.DATI['posti']
    # ---------------- SALA 1 · 1962-1977
    A.sala('L0')
    for n in ('BT24', 'BT33', 'BT44', 'BT45'): p = P[n]; A.paletti_davanti(M, p['x'], p['z'], p['w'], p['d'], p['verso'])
    for n in ('BT19', 'BT20'): A.paletti_isola(M, P[n])
    A.schermo(M, 18.5, 0.95, 0.0); A.panca(M, 18.5, 4.9, 0.0)
    A.podio(M, 18.5, 26.5, PI)
    A.vetrina(M, 33.5, 0.95, 0.0, AW.trofeo); A.vetrina(M, 33.5, D - 0.95, PI, AW.casco); A.vetrina(M, 4.6, D - 0.95, PI, AW.volante)
    A.ruota_espo(M, 4.6, 1.1, 0.0)
    for (x, z) in ((8.6, 7.0), (28.4, 7.0), (8.6, 21.0), (28.4, 21.0)): A.stendardo(M, x, z, 7.25)
    A.panca(M, 20.0, 9.2, 0.0); A.panca(M, 20.0, 18.8, PI)
    A.pianta(1.3, 11.0); A.pianta(1.3, 17.0); A.pianta(36.0, 8.6, 'potted_plant_04', 1.6); A.pianta(36.0, 19.4, 'potted_plant_04', 1.6)
    A.importa('tool_cart', (31.0, 0, 1.0), ry=0.0, r=0.6)
    A.pila_gomme(M, 31.4, D - 0.9, 4, False); A.pila_gomme(M, 31.4, D - 1.75, 3, False)
    # ---------------- SALA 2 · 1978-1992
    A.sala('L1'); x0 = B0
    for n in ('BT46B', 'BT55'): p = P[n]; A.paletti_davanti(M, p['x'], p['z'], p['w'], p['d'], p['verso'])
    for n in ('BT49', 'BT52'): A.paletti_isola(M, P[n])
    # lo studio di Gordon Murray: tavolo da disegno, scrivania, lavagna, scaffale dei progetti
    A.tavolo_disegno(M, x0 + 24.6, 2.3, 0.0)
    A.importa('metal_office_desk', (x0 + 29.4, 0, 1.0), ry=0.0, r=0.9)
    A.importa('standing_chalkboard_01', (x0 + 21.2, 0, 1.6), ry=0.25, r=0.6)
    A.scaffale(M, x0 + 15.6, 0.6, 0.0, 2.2)
    # l'angolo box: niente termocoperte (in quegli anni non si usavano ancora)
    A.angolo_box(M, x0 + 13.0, x0 + 22.2, 24.0, 27.7, coperte=False, lato=1)
    A.motore(M, x0 + 33.6, 26.6, PI); A.alettone(M, x0 + 5.0, 26.6, PI)
    A.vetrina(M, x0 + 33.5, 0.95, 0.0, AW.trofeo)
    A.banco(M, x0 + 4.0, 0.75, 0.0, 2.4)
    for (x, z) in ((46.2, 7.0), (66.0, 7.0), (46.2, 21.0), (66.0, 21.0)): A.stendardo(M, x, z, 7.25)
    A.panca(M, x0 + 20.0, 9.2, 0.0); A.panca(M, x0 + 20.0, 18.8, PI)
    A.pianta(x0 + 1.3, 8.6); A.pianta(x0 + 1.3, 19.4)
    for o in AW.PEZZI:
        nm = o.active_material.name if o.active_material else ''
        o['gruppo'] = 'arredo' if nm.startswith(('A_', 'T_')) else 'libero'
    return AW.PEZZI, A.OST

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/lavoro_due/brabham2'
    campioni = int(sys.argv[2]) if len(sys.argv) > 2 else 128
    dims = {'pavimento': (2048, 1536), 'pareti': (2048, 2048), 'soffitto': (1024, 1024), 'pedane': (1024, 1024), 'arredo': (1536, 1536)}
    if campioni < 64: dims = {k: (v[0] // 4, v[1] // 4) for k, v in dims.items()}
    BR.DATI['luce_alta'] = True
    import json; os.makedirs(out, exist_ok=True); json.dump(BR.DATI, open(os.path.join(out, 'dati.json'), 'w'), indent=1)
    costruisci_e_cuoci2(BR.s, out, dims, campioni, cielo=(0.7, 0.78, 0.9), forza_cielo=0.6, sole=None, arredo_cb=arredo, campioni_arredo=(64 if campioni >= 64 else None))
    print('FINE', flush=True)
