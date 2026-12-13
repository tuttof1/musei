# Pianta dei due musei (Williams: capannone a 3 sale in fila; Red Bull: cupola ovale con 3 zone).
# Coordinate come three.js: x a destra, y in alto, z verso chi entra (si entra guardando verso -z).
# Il muro dell'ascensore è il piano z = 18 (come nella McLaren): la cabina sta dietro (z 18.4 - 20.7).
import json, math
def norm(x, z): l = math.hypot(x, z); return [x / l, z / l]

# ------------------------------------------------------------------ WILLIAMS
def williams():
    XH, L, T, HE, HR, LUC = 19.0, 44.0, 0.6, 7.2, 9.6, 2.2   # mezza larghezza, lunghezza sala, muro, gronda, colmo, mezzo lucernario
    zs = {'s1': 18.0}; zs['s2'] = zs['s1'] - L - T; zs['s3'] = zs['s2'] - L - T
    sale = {k: {'z0': v, 'z1': v - L, 'x0': -XH, 'x1': XH} for k, v in zs.items()}
    XP, RP, RI = 14.6, 3.2, 4.0
    posti = {}
    def parete(nome, k, lato, off):
        x, z = lato * XP, zs[k] - off
        ver = norm(-lato, 0.28)
        lx, lz = x - lato * (RP + 0.95), z + 2.3
        posti[nome] = dict(salone=k, x=x, z=z, r=RP, h=0.24, tipo='parete', forma='cerchio', rot=math.pi, verso=ver,
                           leggio=[lx, lz, math.atan2(-lato * 1.0, 0.55)])
    def isola(nome, k, off):
        z = zs[k] - off
        posti[nome] = dict(salone=k, x=0.0, z=z, r=RI, h=0.32, tipo='isola', forma='cerchio', rot=math.pi, verso=norm(0.45, 1),
                           leggio=[1.6, z + RI + 0.9, 0.0])
    # sala 1 · 1978-1993
    parete('S1L1', 's1', -1, 9); parete('S1L2', 's1', -1, 22); parete('S1L3', 's1', -1, 35)
    parete('S1R1', 's1', 1, 9); parete('S1R2', 's1', 1, 22); parete('S1R3', 's1', 1, 35)
    isola('S1I1', 's1', 22)
    # sala 2 · 1994-2005
    parete('S2L1', 's2', -1, 9); parete('S2L2', 's2', -1, 22); parete('S2R2', 's2', 1, 22)
    isola('S2I1', 's2', 13.5); isola('S2I2', 's2', 30.5)
    # sala 3 · 2006-2026
    for i, off in enumerate((9, 22, 35)):
        parete(f'S3L{i+1}', 's3', -1, off); parete(f'S3R{i+1}', 's3', 1, off)
    # pareti dei poster (sopra la fascia blu) e muri di testa: u da sinistra a destra per chi guarda
    pannelli = {}
    def lungo(nome, k, lato, zc, w=10.6):
        x = lato * (XH - 0.02)
        a, b = (zc + w / 2, zc - w / 2) if lato < 0 else (zc - w / 2, zc + w / 2)
        pannelli[nome] = dict(salone=k, x0=x, z0=a, x1=x, z1=b, y0=3.3, y1=7.0, n=[-lato, 0])
    for k in ('s1', 's2', 's3'):
        for lato, s in ((-1, 'L'), (1, 'R')):
            for i, off in enumerate((9, 22, 35)):
                lungo(f'{k.upper()}{s}{i+1}', k, lato, zs[k] - off)
    def testa(nome, k, fronte, xa, xb, y0=0.6, y1=6.6):
        # fronte=+1: muro all'inizio della sala (z0), si guarda verso +z; fronte=-1: muro in fondo (z1), si guarda verso -z
        z = (sale[k]['z0'] - 0.02) if fronte > 0 else (sale[k]['z1'] + 0.02)
        a, b = (xb, xa) if fronte > 0 else (xa, xb)
        pannelli[nome] = dict(salone=k, x0=a, z0=z, x1=b, z1=z, y0=y0, y1=y1, n=[0, -fronte])
    testa('S1logo', 's1', 1, -18.6, -2.6); testa('S1foto', 's1', 1, 2.6, 18.6)
    testa('S1avanti', 's1', -1, -18.6, -5.6); testa('S1avanti2', 's1', -1, 5.6, 18.6)
    testa('S2indietro', 's2', 1, -18.6, -5.6); testa('S2indietro2', 's2', 1, 5.6, 18.6)
    testa('S2avanti', 's2', -1, -18.6, -5.6); testa('S2avanti2', 's2', -1, 5.6, 18.6)
    testa('S3indietro', 's3', 1, -18.6, -5.6); testa('S3indietro2', 's3', 1, 5.6, 18.6)
    testa('S3onore', 's3', -1, -18.6, 18.6, 0.6, 6.9)
    # capriate (ogni 6,5 m) e lampade a campana (4 file)
    capriate = []
    for k in sale:
        z = sale[k]['z0'] - 3.0
        while z > sale[k]['z1'] + 1.0: capriate.append(round(z, 2)); z -= 6.5
    lampade = []
    for k in sale:
        z = sale[k]['z0'] - 5.0
        while z > sale[k]['z1'] + 2.0:
            for x in (-14.6, -6.0, 6.0, 14.6): lampade.append([x, round(z, 2)])
            z -= 6.5
    colonne = []
    for k in sale:
        for off in (2.6, 15.5, 28.5, 41.4):
            for lato in (-1, 1): colonne.append([lato * (XH - 0.2), zs[k] - off])
    return dict(tipo='capannone', XH=XH, L=L, T=T, HE=HE, HR=HR, LUC=LUC, sale=sale, posti=posti, pannelli=pannelli,
                varco=[10.0, 6.2], ascensore={'x': 0.0, 'porta': [1.2, 2.34], 'w': 3.4, 'd': 2.8}, capriate=capriate,
                lampade=lampade, colonne=colonne, fascia=3.0)

# ------------------------------------------------------------------ RED BULL (v2: cupola più raccolta, reticolo fitto, parete continua di pannelli e schermi)
def redbull():
    A, B, HW, HD = 40.0, 26.0, 6.4, 16.5     # semiassi, altezza della vetrata, altezza della cupola
    OZ = 18.0 - B                             # il punto sud dell'ellisse è il muro dell'ascensore (z = 18)
    def ell(phi, d=0.0):
        p = math.radians(phi); x, z = A * math.cos(p), OZ + B * math.sin(p)
        n = norm(-math.cos(p) / A, -math.sin(p) / B)
        return x + n[0] * d, z + n[1] * d, n
    # lunghezza d'arco (a d = 3,0 dentro) per distribuire pedane e pannelli
    import bisect
    PH = [90 + 0.25 * i for i in range(1441)]     # da 90 a 450 gradi
    S = [0.0]
    for a, b in zip(PH, PH[1:]):
        xa, za, _ = ell(a, 3.0); xb, zb, _ = ell(b, 3.0); S.append(S[-1] + math.hypot(xb - xa, zb - za))
    TOT = S[-1]
    def phi_di(s): k = min(len(S) - 2, bisect.bisect_left(S, s)); return PH[k] % 360
    posti = {}
    def perimetro(nome, zona, phi):
        x, z, n = ell(phi, 3.0)
        t = norm(-A * math.sin(math.radians(phi)), B * math.cos(math.radians(phi)))
        rot = math.atan2(t[0], t[1])
        lx, lz = x + n[0] * 2.55 - t[0] * 2.3, z + n[1] * 2.55 - t[1] * 2.3
        posti[nome] = dict(salone=zona, x=x, z=z, w=6.8, d=3.3, h=0.3, tipo='parete', forma='rett', rot=rot,
                           verso=norm(n[0] - t[0] * 0.25, n[1] - t[1] * 0.25), leggio=[lx, lz, math.atan2(n[0] - t[0] * 0.3, n[1] - t[1] * 0.3)], phi=phi)
    # sequenza lungo il bordo, dall'ascensore verso sinistra (ovest), il fondo (nord) e la destra (est)
    LIBERO = 12.0                      # metri liberi ai lati dell'ascensore
    seq = [('B1', 's1'), ('B2', 's1'), ('B3', 's1'), ('R1', 's2'), ('R2', 's2'), ('R3', 's2'), ('R4', 's2'), ('R5', 's2'), ('G1', 's3'), ('G2', 's3')]
    passo = (TOT - 2 * LIBERO) / len(seq)
    for i, (nome, zona) in enumerate(seq):
        perimetro(nome, zona, phi_di(LIBERO + passo * (i + 0.5)))
    RI = 4.2
    for nome, zona, x, z in (('I2010', 's1', -13.6, OZ + 8), ('I2011', 's1', 0, OZ + 8), ('I2012', 's1', 13.6, OZ + 8),
                             ('I2013', 's1', -13.6, OZ - 8), ('I2022', 's3', 0, OZ - 8), ('I2023', 's3', 13.6, OZ - 8)):
        posti[nome] = dict(salone=zona, x=x, z=z, r=RI, h=0.4, tipo='isola', forma='cerchio', rot=math.pi, verso=norm(0.3 * (1 if x >= 0 else -1) + 0.0001, 1),
                           leggio=[x + 1.7, z + RI + 0.9, 0.0])
    # parete continua di pannelli e schermi (alti 6 m) lungo la vetrata, tranne davanti all'ascensore
    schermi = {}
    D = 1.0; LARGO = 5.6
    SI = [0.0]
    for a, b in zip(PH, PH[1:]):
        xa, za, _ = ell(a, D); xb, zb, _ = ell(b, D); SI.append(SI[-1] + math.hypot(xb - xa, zb - za))
    TI = SI[-1]
    def phi_i(s): k = min(len(SI) - 2, bisect.bisect_left(SI, s)); return PH[k] % 360
    porta = 4.0
    n = int((TI - 2 * porta) // LARGO); resto = (TI - 2 * porta) - n * LARGO
    s0 = porta + resto / 2
    for i in range(n):
        pa, pb = phi_i(s0 + i * LARGO + 0.05), phi_i(s0 + (i + 1) * LARGO - 0.05)
        xa, za, _ = ell(pa, D); xb, zb, _ = ell(pb, D)
        pm = phi_i(s0 + (i + 0.5) * LARGO); xm, zm, nm = ell(pm, D)
        # u da sinistra a destra per chi guarda dal centro: la destra di chi guarda verso la vetrata è la direzione di phi decrescente
        zona = min(((xm - p['x']) ** 2 + (zm - p['z']) ** 2, p['salone']) for p in posti.values() if p['tipo'] == 'parete')[1]
        schermi[f'P{i:02d}'] = dict(salone=zona, x0=xb, z0=zb, x1=xa, z1=za, y0=0.5, y1=6.0, n=nm, phi=pm, i=i)
    strisce = [dict(colore='blu', da=[-6, OZ + 0.0], a=list(ell(170, 6.5)[:2])), dict(colore='rossa', da=[0, OZ - 1.0], a=list(ell(270, 6.5)[:2])),
               dict(colore='gialla', da=[6, OZ + 0.0], a=list(ell(10, 6.5)[:2]))]
    return dict(tipo='cupola', A=A, B=B, OZ=OZ, HW=HW, HD=HD, posti=posti, schermi=schermi, strisce=strisce,
                ascensore={'x': 0.0, 'porta': [1.2, 2.34], 'vano': 1.85}, confini=[(posti['B3']['phi'] + posti['R1']['phi']) / 2, ((posti['R5']['phi'] + posti['G1']['phi'] + 360) / 2) % 360], costole=72, anelli=[2.0, 4.2, 6.4, 8.6, 10.6, 12.4, 13.9, 15.1, 16.0])

json.dump(williams(), open('/home/claude/lavoro/pianta/pianta_williams_v1.json', 'w'), indent=1)
json.dump(redbull(), open('/home/claude/lavoro/pianta/pianta_redbull_v1.json', 'w'), indent=1)
print('ok')
