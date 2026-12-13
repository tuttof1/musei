# Arredo del museo Lotus v2 (tre sale dell'hangar), cotto con la luce delle sale.
# Sala 1 (verde e giallo, Chapman 1958-1971), Sala 2 (nero e oro, John Player Special), Sala 3 (1988-1994 e 2010-2015).
# Coordinate come nel sito (three.js: x lungo l'hangar, y in alto, z da parete nord 0 a parete sud 33).
import math
import arredo_comune as A
from arredo_comune import mat, pezzo, box, importa, verso

def materiali(tag, base, piano_col, post, cord):
    return dict(
        blu=mat('A_base_' + tag, base, 0.42), bianco=mat('A_piano_' + tag, piano_col, 0.45),
        legno=mat('A_legno', (0.42, 0.27, 0.15), 0.55), acciaio=mat('A_acciaio', (0.55, 0.56, 0.58), 0.35, 0.5), nero=mat('A_nero', (0.025, 0.025, 0.028), 0.55),
        gomma=mat('A_gomma', (0.018, 0.018, 0.02), 0.85), box=mat('A_pav_box', (0.16, 0.17, 0.18), 0.32), giallo=mat('A_giallo', (0.85, 0.62, 0.04), 0.5),
        coperta=mat('A_coperta', (0.06, 0.06, 0.065), 0.9), alu=mat('A_motore', (0.52, 0.53, 0.55), 0.32, 0.5), motnero=mat('A_motore_nero', (0.04, 0.04, 0.045), 0.45),
        cuscino=mat('A_cuscino_' + tag, base, 0.85), scarico=mat('L_scarico', (0.25, 0.2, 0.18), 0.35, 0.5), trombette=mat('L_lucido', (0.85, 0.86, 0.88), 0.08, 0.5),
        cromo=mat('L_paletti_' + tag, post, 0.18, 0.5), cordone=mat('L_cordone_' + tag, cord, 0.9),
        argento=mat('L_argento', (0.86, 0.86, 0.88), 0.1, 0.5), l_cromo2=mat('L_cromo', (0.8, 0.8, 0.82), 0.12, 0.5),
        vetro=mat('V_vetro', (0.9, 0.95, 0.97), 0.02, alpha=0.14), schermo=mat('S_schermo', (0.0, 0.0, 0.0), 0.3, emis=(0.75, 0.8, 0.9), forza=6.0),
        visiera=mat('L_visiera', (0.01, 0.01, 0.012), 0.03), l_nero=mat('L_nero', (0.02, 0.02, 0.022), 0.5), l_legno=mat('L_legno', (0.25, 0.14, 0.07), 0.35),
        l_pelle=mat('L_pelle', (0.12, 0.06, 0.03), 0.6), pulsanti=mat('L_pulsanti', (0.9, 0.55, 0.05), 0.4), alcantara=mat('L_alcantara', (0.03, 0.03, 0.035), 0.95),
        c_guscio=mat('L_casco_blu', (0.025, 0.05, 0.2), 0.15), c_fascia=mat('L_casco_bianco', (0.9, 0.9, 0.88), 0.15),
        c_bianco=mat('L_casco_nero', (0.02, 0.02, 0.022), 0.12), c_blu=mat('L_casco_oro', (0.62, 0.45, 0.14), 0.18, 0.5), c_rosso=mat('L_casco_oro', (0.62, 0.45, 0.14), 0.18, 0.5),
    )

VERDE = (0.018, 0.105, 0.058); CREMA = (0.80, 0.74, 0.55); NERO = (0.022, 0.022, 0.024); ORO = (0.55, 0.40, 0.12)
OST = {}

def ost(L, x, z, r, h=1.0): OST.setdefault(L, []).append([round(x, 3), round(z, 3), round(r, 3), h])
def ost_linea(L, pts, r=0.14, passo=0.45, h=1.0):
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, z1 - z0) / passo))
        for i in range(n + 1): ost(L, x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n, r, h)

def anello(M, L, p):
    pts = A.paletti_arco(M, p['x'], p['z'], p['verso'], 4.45, (-75, -37.5, 0, 37.5, 75))
    ost_linea(L, pts)

def costruisci(posti):
    pezzi = {}
    def raccogli(L):
        nuovi = [o for o in A.PEZZI if not o.get('_sala')]
        for o in nuovi: o['_sala'] = L
        pezzi.setdefault(L, []).extend(nuovi)
    FX = verso(-1, 0)      # fronte verso -x (verso chi arriva dall'ingresso)
    # ---------------------------------------------------------------- SALA 1: verde e giallo
    M = materiali('verde', VERDE, CREMA, (0.8, 0.8, 0.82), (0.02, 0.12, 0.06))
    for n, p in posti.items():
        if n.startswith('A_') and ('_N' in n or '_S' in n): anello(M, 'L0', p)
    A.vetrina(M, 17.0, 1.0, 0.0, lambda M, x, z, ry: A.casco_aperto(M, x, z, ry)); ost('L0', 17.0, 1.0, 0.95, 1.7)
    A.vetrina(M, 35.0, 1.0, 0.0, A.volante_legno); ost('L0', 35.0, 1.0, 0.95, 1.7)
    A.vetrina(M, 17.0, 32.0, math.pi, A.trofeo); ost('L0', 17.0, 32.0, 0.95, 1.7)
    A.ruota_espo(M, 35.0, 32.0, math.pi); ost('L0', 35.0, 32.0, 0.8, 1.0)
    A.stendardo2(M, 'stendardo_L0a', 19.75, 10.7, math.pi / 2, 12.6)
    A.stendardo2(M, 'stendardo_L0b', 32.25, 22.3, math.pi / 2, 12.6)
    for x, z in [(1.3, 1.3), (1.3, 31.7), (50.6, 1.3), (50.6, 31.7)]:
        importa('potted_plant_02', (x, 0, z), ry=x * 0.7 + z, s=2.3, prefisso='L_ph_'); ost('L0', x, z, 0.6, 1.6)
    raccogli('L0')
    # ---------------------------------------------------------------- SALA 2: nero e oro
    M = materiali('nero', NERO, ORO, (0.78, 0.6, 0.28), (0.02, 0.02, 0.022))
    for n, p in posti.items():
        if n.startswith('B_') and ('_N' in n or '_S' in n): anello(M, 'L1', p)
    A.motore(M, 69.0, 1.3, 0.0); ost('L1', 68.6, 1.3, 0.75, 1.3); ost('L1', 69.5, 1.3, 0.75, 1.3)
    A.vetrina(M, 87.0, 1.0, 0.0, A.casco); ost('L1', 87.0, 1.0, 0.95, 1.7)
    A.alettone(M, 69.0, 31.7, math.pi); ost('L1', 68.6, 31.7, 0.7, 1.5); ost('L1', 69.4, 31.7, 0.7, 1.5)
    A.vetrina(M, 87.0, 32.0, math.pi, A.trofeo); ost('L1', 87.0, 32.0, 0.95, 1.7)
    A.stendardo2(M, 'stendardo_L1a', 78.0, 10.7, math.pi / 2, 12.6)
    A.stendardo2(M, 'stendardo_L1b', 78.0, 22.3, math.pi / 2, 12.6)
    raccogli('L1')
    # ---------------------------------------------------------------- SALA 3: gli ultimi anni e il podio dei campioni
    for n, p in posti.items():
        if n.startswith('C_'): anello(M, 'L2', p)
    A.schermo_appeso(M, 124.0, 16.5, FX, 4.6, 13.0); ost('L2', 124.0, 16.5, 0.3, 6.0)
    A.panca(M, 118.5, 16.5, 0.0 + math.pi / 2); ost('L2', 118.5, 15.7, 0.5, 0.5); ost('L2', 118.5, 16.5, 0.5, 0.5); ost('L2', 118.5, 17.3, 0.5, 0.5)
    # angolo dei box (isola su un pavimento in resina con il bordo giallo)
    x0, x1, z0, z1 = 129.5, 136.8, 13.2, 19.8
    pezzo('box_pav', M['box'], lambda bm: box(bm, (0, 0, 0.004), (x1 - x0, z1 - z0, 0.008)), ((x0 + x1) / 2, 0, (z0 + z1) / 2))
    def bordo(bm):
        w = 0.1; W, D = x1 - x0, z1 - z0
        for sy in (-1, 1): box(bm, (0, sy * (D / 2 - w / 2), 0.009), (W, w, 0.004))
        for sx in (-1, 1): box(bm, (sx * (W / 2 - w / 2), 0, 0.009), (w, D, 0.004))
    pezzo('box_bordo', M['giallo'], bordo, ((x0 + x1) / 2, 0, (z0 + z1) / 2))
    A.cassettiera(M, 136.0, 15.0, FX); importa('metal_tool_chest', (136.0, 1.05, 15.0), ry=FX)
    importa('industrial_storage_cart', (135.9, 0, 18.2), ry=FX)
    importa('metal_toolbox', (135.9, 0.88, 18.6), ry=FX + 0.3)
    importa('combination_wrench', (135.7, 0.885, 17.8), ry=1.2, prefisso='L_ph_')
    importa('pliers', (136.1, 0.885, 17.9), ry=-0.6, prefisso='L_ph_')
    A.pila_gomme(M, 131.0, 18.8, 4); A.pila_gomme(M, 131.8, 19.1, 3); A.pila_gomme(M, 130.6, 14.1, 4, coperta=False); A.pila_gomme(M, 131.4, 13.9, 2, coperta=False)
    A.lavagna_box(M, 'lavagna', 130.4, 16.5, FX)
    for x, z, r in [(136.0, 15.0, 0.75), (135.9, 18.2, 0.95), (131.0, 18.8, 0.45), (131.8, 19.1, 0.45), (130.6, 14.1, 0.45), (131.4, 13.9, 0.45), (130.4, 16.5, 0.45)]: ost('L2', x, z, r, 1.4)
    A.podio(M, 146.0, 16.5, FX)
    for dz in (-1.55, 0.0, 1.55): ost('L2', 146.0, 16.5 + dz, 0.85, 3.4); ost('L2', 147.0, 16.5 + dz, 0.6, 3.4)
    A.stendardo2(M, 'stendardo_L2a', 128.3, 10.4, math.pi / 2, 12.6)
    A.stendardo2(M, 'stendardo_L2b', 128.3, 22.6, math.pi / 2, 12.6)
    for x, z in [(150.6, 11.8), (150.6, 21.2)]:
        importa('potted_plant_02', (x, 0, z), ry=z, s=2.3, prefisso='L_ph_'); ost('L2', x, z, 0.6, 1.6)
    raccogli('L2')
    for L, lista in pezzi.items(): A.finisci(lista)
    return pezzi, OST
