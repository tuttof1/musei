# Museo Tyrrell v2: le stesse due sale della v1 (tyrrell.py, deposito di legname) col «salto di qualità» del Williams v4:
# arredo cotto con la luce della sala (paletti, vetrine, podio, schermo, stendardi blu, angolo box, motore e alettone, legname), 128 campioni, mappe 2048, OIDN.
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tyrrell as TY
from lib2 import costruisci_e_cuoci2
import arredo_comune as A
AW = A.AW
D = TY.D; B0 = TY.B0; PI = math.pi

def ceppo_con_ascia(M, x, z):
    """un ceppo di legno con l'ascia piantata e la sega appoggiata (modelli Poly Haven per ascia e sega)."""
    A.fai(AW.pezzo, 'ceppo', M['legnoscuro'], lambda bm: AW.cil(bm, (0, 0, 0.3), 0.32, 0.3, 0.6, 28), (x, 0, z))
    A.importa('wooden_axe', (x + 0.05, 0.6, z), ry=0.4)
    A.importa('handsaw_wood', (x + 0.55, 0.08, z + 0.2), ry=1.1)
    A.ost(x, z, 0.5)

def arredo():
    M = A.materiali((0.012, 0.035, 0.11), (0.03, 0.12, 0.38))
    P = TY.DATI['posti']
    # ---------------- SALA 1 · 1970-1977 (i titoli di Stewart)
    A.sala('L0')
    for n in ('T001', 'T002', 'T007'): p = P[n]; A.paletti_davanti(M, p['x'], p['z'], p['w'], p['d'], p['verso'])
    for n in ('MS80', 'T003', 'T006'): A.paletti_isola(M, P[n])
    A.podio(M, 36.0, 26.5, PI)
    A.vetrina(M, 17.6, 5.2, 0.0, AW.trofeo); A.vetrina(M, 31.5, 5.2, 0.0, AW.casco); A.vetrina(M, 6.6, 24.0, PI, AW.volante)
    A.ruota_espo(M, 44.6, 9.0, -PI / 2)
    for (x, z) in ((15.0, 7.0), (37.5, 7.0), (15.0, 21.0), (37.5, 21.0)): A.stendardo(M, x, z, 7.25)
    A.panca(M, 19.25, 14.0, PI / 2)
    A.pianta(1.3, 11.0); A.pianta(1.3, 17.0); A.pianta(47.0, 8.6); A.pianta(47.0, 19.4)
    # il legname di «Chopper» Tyrrell: casse, botti, la scala, il ceppo con l'ascia
    A.importa('wooden_crate_02', (42.4, 0, 25.4), ry=PI / 2, r=0.7); A.importa('wooden_crate_01', (42.4, 0.46, 25.4), ry=PI / 2 + 0.15)
    A.importa('wooden_barrels_01', (46.6, 0, 24.3), ry=0.5, r=0.75)
    ceppo_con_ascia(M, 40.0, 25.2)
    # ---------------- SALA 2 · 1976-1998
    A.sala('L1'); x0 = B0
    for n in ('T008', 'T015', 'T019', 'T021', 'T022'): p = P[n]; A.paletti_davanti(M, p['x'], p['z'], p['w'], p['d'], p['verso'])
    A.paletti_isola(M, P['P34'])
    A.angolo_box(M, 49.0, 58.4, 24.0, 27.7, coperte=True, lato=1)
    A.schermo(M, 62.6, D - 0.95, PI); A.panca(M, 62.6, 22.8, PI)
    A.panca(M, 76.2, 14.0, PI / 2)
    A.motore(M, 86.3, 10.0, -PI / 2); A.alettone(M, 86.3, 18.0, -PI / 2)
    A.vetrina(M, 86.3, 2.2, -PI / 2, AW.trofeo); A.vetrina(M, 86.3, 25.8, -PI / 2, AW.casco)
    A.banco(M, 51.0, 0.75, 0.0, 2.4)
    for (x, z) in ((56.1, 7.0), (78.6, 7.0), (56.1, 21.0), (78.6, 21.0)): A.stendardo(M, x, z, 7.25)
    A.pianta(49.6, 8.6); A.pianta(49.6, 19.4)
    A.importa('wooden_crate_02', (86.6, 0, 14.0), ry=0.0, r=0.7)
    for o in AW.PEZZI:
        nm = o.active_material.name if o.active_material else ''
        o['gruppo'] = 'arredo' if nm.startswith(('A_', 'T_')) else 'libero'
    return AW.PEZZI, A.OST

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/lavoro_due/tyrrell2'
    campioni = int(sys.argv[2]) if len(sys.argv) > 2 else 128
    dims = {'pavimento': (2048, 1024), 'pareti': (2048, 2048), 'soffitto': (1024, 1024), 'pedane': (1024, 1024), 'arredo': (1536, 1536)}
    if campioni < 64: dims = {k: (v[0] // 4, v[1] // 4) for k, v in dims.items()}
    import json; os.makedirs(out, exist_ok=True); json.dump(TY.DATI, open(os.path.join(out, 'dati.json'), 'w'), indent=1)
    costruisci_e_cuoci2(TY.s, out, dims, campioni, cielo=(0.7, 0.78, 0.9), forza_cielo=0.6, sole=None, arredo_cb=arredo, campioni_arredo=(64 if campioni >= 64 else None))
    print('FINE', flush=True)
