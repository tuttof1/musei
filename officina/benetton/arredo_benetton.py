# Arredo della sala del Museo Benetton (v8): verde Benetton con i quattro colori dei negozi, anni '90.
# La sala è piccola (15 × 30 m, alta 5,5 m): arredo leggero, il corridoio centrale resta libero.
# Usa i pezzi comuni di officina/ferrari/arredo_base.py e arredo_ferrari.py. Coordinate come nel sito (three.js: y in alto).
import math
from mathutils import Vector, Matrix
import arredo_base as A
import arredo_ferrari as AF
from arredo_base import pezzo, pezzo_piano, box, cil, tubo, mat, verso, importa

VERDE = (0.0, 0.26, 0.11); BLU = (0.02, 0.17, 0.5); GIALLO = (0.95, 0.66, 0.02); ROSSO = (0.62, 0.0, 0.04)
OST = AF.OST
def ost(x, z, r): AF.ost(x, z, r)

def stendardo(M, i, x, z, ry, H=5.5, w=1.2, h=2.6):
    yA = H - 0.3
    def asta(bm):
        cil(bm, (0, 0, yA), 0.018, 0.018, w + 0.15, 12, asse='x')
        for s in (-1, 1): tubo(bm, (s * (w / 2 + 0.03), 0, yA), (s * (w / 2 + 0.03), 0, H), 0.004, 6)
    pezzo('stendardo_asta', M['acciaio'], asta, (x, 0, z), ry)
    pezzo_piano(f'stendardo_{i}', mat(f'T_stendardo_{i}', (1, 1, 1), 0.7), w, h, (x, yA - h / 2 - 0.02, z), ry, doppio=True, spessore=0.01)

def schermo_muro(M, x, z, ry, y=2.45, w=1.9, h=1.08):
    p = Matrix.Rotation(ry, 4, 'Z')
    pezzo('schermo_telaio', M['nero'], lambda bm: box(bm, (0, 0.04, y), (w + 0.08, 0.06, h + 0.08), 0.01), (x, 0, z), ry)
    q = p @ Vector((0, 0.005, y))
    pezzo_piano('schermo', M['schermo'], w, h, (x + q.x, q.z, z - q.y), ry)

def costruisci_arredo(sala, CONF):
    A.PAL.update(primario=VERDE, secondario=BLU, cordone=(0.0, 0.3, 0.12), cuscino=BLU, paletti=(0.8, 0.8, 0.82), paletti_rough=0.12,
                 casco=(0.05, 0.25, 0.65), casco2=GIALLO, casco3=(0.0, 0.45, 0.2), giallo=GIALLO, legno=(0.5, 0.33, 0.17))
    M = A.materiali()
    for k, p in CONF['posti'].items():
        A.paletti(M, p['x'], p['z'], (-math.copysign(1, p['x']), 0.0), R=2.75, angoli=(-62, -31, 0, 31, 62))
    # ingresso: vetrina con caschi e panca per guardare la sala, piante negli angoli
    AF.vetrina_o(M, 4.4, 17.15, math.pi, A.casco)
    AF.panca_o(M, -4.4, 17.2, math.pi)
    AF.pianta(-6.9, 17.3, s=1.9); AF.pianta(6.95, 17.45, s=1.7)
    # fondo: angolo box anni '90 sotto il logo, con il motore V10 e le gomme
    x0, x1, z0, z1 = -2.55, 2.55, -10.45, -11.95
    pezzo('box_pav', M['box'], lambda bm: box(bm, (0, 0, 0.004), (x1 - x0, z0 - z1, 0.008)), (0, 0, (z0 + z1) / 2))
    def bordo(bm):
        w = 0.08; D = z0 - z1
        for sy in (-1, 1): box(bm, (0, sy * (D / 2 - w / 2), 0.009), (x1 - x0, w, 0.004))
        for sx in (-1, 1): box(bm, (sx * ((x1 - x0) / 2 - w / 2), 0, 0.009), (w, D, 0.004))
    pezzo('box_bordo', M['giallo'], bordo, (0, 0, (z0 + z1) / 2))
    AF.motore_v(M, 0.0, -11.2, 0.0, n=10, angolo=67)
    A.pila_gomme(M, -1.95, -11.35, 3); ost(-1.95, -11.35, 0.45)
    A.pila_gomme(M, 1.95, -11.35, 3, coperta=False); ost(1.95, -11.35, 0.45)
    AF.pianta(6.95, -11.4, s=1.7)
    # schermo a muro sopra il leggio, nello spazio tra due pannelli colorati
    schermo_muro(M, -7.55, 2.5, math.pi / 2)
    schermo_muro(M, 7.55, -4.5, -math.pi / 2)
    # stendardi appesi tra le pedane, rivolti al corridoio (in alto: non si sbatte)
    for i, (x, z, ry) in enumerate([(-4.6, 9.5, math.pi / 2), (4.6, 9.5, -math.pi / 2), (-4.6, -4.5, math.pi / 2), (4.6, -4.5, -math.pi / 2)]): stendardo(M, i, x, z, ry)
    for o in A.PEZZI:
        nm = o.active_material.name if o.active_material else ''
        o['gruppo'] = 'arredo' if nm.startswith(('A_', 'T_')) else 'libero'
        o['contesto'] = False
    return A.PEZZI, OST
