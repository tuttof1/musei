# Musei a due sale sullo stesso piano (Brabham v1, Tyrrell v1): costruttore comune.
# Coordinate three.js (x verso est, z verso sud, y in alto). Le due sale sono i «livelli» L0 e L1 del motore, entrambi a y = 0:
# la sala 1 va da x = 0 a x = A, la sala 2 da x = A + SP a x = A + SP + B. Un varco largo nel muro tra le due.
# Ogni sala: tetto a due falde (colmo lungo x, a metà di z), lucernari sulle falde, finestre alte, lampade a sospensione.
import sys, json, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

PI2 = math.pi / 2
VANO = dict(x0=0.1, x1=3.1, z0=12.6, z1=15.4)   # vano di vetro dell'ascensore (sala 1, parete ovest)
PORTA_Z = 14.0

def costruisci(cfg):
    """cfg: dict con D (profondità z), H (gronda), HC (colmo), SP (spessore del muro tra le sale), sale: [dict(x0, x1, posti, finestre)],
    varco: (z0, z1, h), colori, luci."""
    D, H, HC, SP = cfg['D'], cfg['H'], cfg['HC'], cfg['SP']
    C = cfg['colori']
    s = Sala(cfg['nome'])
    posti = {}
    vz0, vz1, vh = cfg['varco']

    def pareteZ(L, ax, bx, z, y0, y1, fori=()):
        """parete lungo x a quota z; guarda +z se ax<bx… (convenzione lib: la faccia guarda a sinistra andando da a verso b).
        fori: lista di (u0, u1, v0, v1) in coordinate x, y: buchi (finestre). Fasce di colore: C['fasce'] = [(y0, y1, tinta)]"""
        for (f0, f1, tinta) in C['fasce']:
            a0, a1 = max(y0, f0), min(y1, f1)
            if a1 <= a0: continue
            col = C[tinta + ('Z' if True else '')]
            xs = sorted([ax, bx]); xa, xb = xs
            # spezzo in colonne attorno ai fori
            tagli = sorted(set([xa, xb] + [u for f in fori for u in (f[0], f[1])]))
            for i in range(len(tagli) - 1):
                u0, u1 = tagli[i], tagli[i + 1]
                if u1 - u0 < 1e-4: continue
                um = (u0 + u1) / 2
                # intervalli verticali pieni in questa colonna
                buchi = sorted([(f[2], f[3]) for f in fori if f[0] <= um <= f[1]])
                pieni, y = [], a0
                for (b0, b1) in buchi:
                    if b1 <= y or b0 >= a1: continue
                    if b0 > y: pieni.append((y, min(b0, a1)))
                    y = max(y, b1)
                if y < a1: pieni.append((y, a1))
                for (p0, p1) in pieni:
                    if ax < bx: s.parete('%s/pareti/%s' % (L, tinta + 'Z'), u0, z, u1, z, p0, p1, col)
                    else: s.parete('%s/pareti/%s' % (L, tinta + 'Z'), u1, z, u0, z, p0, p1, col)

    def pareteX(L, x, az, bz, y0, y1, fori=()):
        for (f0, f1, tinta) in C['fasce']:
            a0, a1 = max(y0, f0), min(y1, f1)
            if a1 <= a0: continue
            col = C[tinta + 'X']
            zs = sorted([az, bz]); za, zb = zs
            tagli = sorted(set([za, zb] + [u for f in fori for u in (f[0], f[1])]))
            for i in range(len(tagli) - 1):
                u0, u1 = tagli[i], tagli[i + 1]
                if u1 - u0 < 1e-4: continue
                um = (u0 + u1) / 2
                buchi = sorted([(f[2], f[3]) for f in fori if f[0] <= um <= f[1]])
                pieni, y = [], a0
                for (b0, b1) in buchi:
                    if b1 <= y or b0 >= a1: continue
                    if b0 > y: pieni.append((y, min(b0, a1)))
                    y = max(y, b1)
                if y < a1: pieni.append((y, a1))
                for (p0, p1) in pieni:
                    if az > bz: s.parete('%s/pareti/%s' % (L, tinta + 'X'), x, u1, x, u0, p0, p1, col)
                    else: s.parete('%s/pareti/%s' % (L, tinta + 'X'), x, u0, x, u1, p0, p1, col)

    def timpano(L, x, guarda_est):
        """triangolo sopra la gronda sulla parete corta (x costante): due quadrilateri."""
        col = C[C['fasce'][-1][2] + 'X']; t = C['fasce'][-1][2] + 'X'
        zc = D / 2
        if guarda_est:   # faccia verso +x: da z grande a z piccolo
            s.quad('%s/pareti/%s' % (L, t), [(x, H, D), (x, H, zc), (x, HC, zc + 0.001), (x, H + (HC - H) * 0.5, D - zc * 0.5)][::1], col)
            s.quad('%s/pareti/%s' % (L, t), [(x, H, zc), (x, H, 0), (x, H + (HC - H) * 0.5, zc * 0.5), (x, HC, zc - 0.001)], col)
        else:
            s.quad('%s/pareti/%s' % (L, t), [(x, H, 0), (x, H, zc), (x, HC, zc - 0.001), (x, H + (HC - H) * 0.5, zc * 0.5)], col)
            s.quad('%s/pareti/%s' % (L, t), [(x, H, zc), (x, H, D), (x, H + (HC - H) * 0.5, D - zc * 0.5), (x, HC, zc + 0.001)], col)

    def tetto(L, x0, x1, lucernari):
        """due falde viste da sotto, con i buchi dei lucernari (x0, x1, t0, t1: t = frazione lungo la falda dalla gronda)."""
        col = C['soffitto']
        for falda in (0, 1):
            # punto sulla falda: t da 0 (gronda) a 1 (colmo)
            def P(x, t):
                z = (D / 2) * t if falda == 0 else D - (D / 2) * t
                return (x, H + (HC - H) * t, z)
            tagli = sorted(set([x0, x1] + [u for l in lucernari for u in (l[0], l[1])]))
            for i in range(len(tagli) - 1):
                u0, u1 = tagli[i], tagli[i + 1]; um = (u0 + u1) / 2
                buchi = sorted([(l[2], l[3]) for l in lucernari if l[0] <= um <= l[1]])
                pieni, t = [], 0.0
                for (b0, b1) in buchi:
                    if b0 > t: pieni.append((t, b0))
                    t = max(t, b1)
                if t < 1: pieni.append((t, 1.0))
                for (t0, t1) in pieni:
                    q = [P(u0, t0), P(u1, t0), P(u1, t1), P(u0, t1)]
                    if falda == 1: q = q[::-1]   # la faccia guarda in basso, verso la sala
                    s.quad('%s/soffitto' % L, q, col)
            # luce dei lucernari: pannello emissivo appena sopra il buco
            for l in lucernari:
                q = [P(l[0], l[2]), P(l[1], l[2]), P(l[1], l[3]), P(l[0], l[3])]
                q = [(a, b + 0.25, c) for a, b, c in q]
                if falda == 1: q = q[::-1]
                s.emette(q, cfg['luci']['lucernario'], cfg['luci']['col_lucernario'])

    def pedana_rett(nome, L, cx, cz, verso):
        w, d, h = cfg['ped_w'], cfg['ped_d'], cfg['ped_h']
        x0, x1, z0, z1 = cx - w / 2, cx + w / 2, cz - d / 2, cz + d / 2
        s.scatola(L + '/pedane', x0, x1, 0, h, z0, z1, C['pedana'], facce=['su', '+x', '-x', '+z', '-z'])
        tg = (verso[1], -verso[0])
        lx = cx + verso[0] * (d / 2 + 0.85) + tg[0] * (w / 2 - 0.7)
        lz = cz + verso[1] * (d / 2 + 0.85) + tg[1] * (w / 2 - 0.7)
        posti[nome] = dict(livello=int(L[1]), x=cx, z=cz, y=0.0, h=h, w=w, d=d, r=round(math.hypot(w, d) / 2, 2), tipo='parete', forma='rett', rot=PI2,
                           verso=list(verso), leggio=[lx, lz, math.atan2(verso[0], verso[1])])

    def isola(nome, L, cx, cz, r, h, verso):
        s.cilindro(L + '/pedane', cx, cz, r, 0, h, n=72, colore=C['isola'])
        lx, lz = cx + verso[0] * (r + 1.15), cz + verso[1] * (r + 1.15)
        posti[nome] = dict(livello=int(L[1]), x=cx, z=cz, y=0.0, h=h, r=r, tipo='isola', forma='cerchio', rot=0, verso=list(verso),
                           leggio=[lx, lz, math.atan2(verso[0], verso[1])])

    sale = cfg['sale']
    for k, sa in enumerate(sale):
        L = 'L%d' % k
        x0, x1 = sa['x0'], sa['x1']
        s.pavimento(L + '/pavimento', x0, x1, 0, D, 0.0, C['pavimento'])
        # pareti lunghe (nord z=0 guarda +z, sud z=D guarda -z) con le finestre alte
        fn = sa.get('finestre_n', []); fs = sa.get('finestre_s', [])
        pareteZ(L, x0, x1, 0.0, 0, H, fn)        # nord: da x0 a x1 → guarda +z (come la Renault)
        pareteZ(L, x1, x0, D, 0, H, fs)          # sud: da x1 a x0 → guarda -z
        # pareti corte
        if k == 0:
            # ovest: la porta dell'ascensore è dentro il vano di vetro (davanti alla parete): parete piena con le finestre
            pareteX(L, x0, D, 0, 0, H, sa.get('finestre_o', []))      # guarda +x
            timpano(L, x0, True)
        else:
            pareteX(L, x0, D, 0, 0, H, [(vz0, vz1, 0, vh)])           # ovest della sala 2 (verso la sala 1), con il varco
            timpano(L, x0, True)
        if k == len(sale) - 1:
            pareteX(L, x1, 0, D, 0, H, sa.get('finestre_e', []))      # est, guarda -x
            timpano(L, x1, False)
        else:
            pareteX(L, x1, 0, D, 0, H, [(vz0, vz1, 0, vh)])           # est della sala 1, con il varco
            timpano(L, x1, False)
        tetto(L, x0, x1, sa.get('lucernari', []))
        # spalle e architrave del varco (spessore del muro)
        if k == 0:
            xa, xb = x1, sale[1]['x0']
            s.parete(L + '/pareti/' + C['fasce'][0][2] + 'Z', xa, vz0, xb, vz0, 0, vh, C[C['fasce'][0][2] + 'Z'])   # spalla nord, guarda +z
            s.parete(L + '/pareti/' + C['fasce'][0][2] + 'Z', xb, vz1, xa, vz1, 0, vh, C[C['fasce'][0][2] + 'Z'])   # spalla sud, guarda -z
            s.quad(L + '/soffitto', [(xa, vh, vz0), (xb, vh, vz0), (xb, vh, vz1), (xa, vh, vz1)], C['soffitto'])
            s.pavimento(L + '/pavimento', xa, xb, vz0, vz1, 0.0, C['pavimento'])
        # finestre: luce emessa da fuori (cielo) appena dietro il buco
        lf = cfg['luci']
        for (u0, u1, v0, v1) in fn: s.emette([(u0, v0, -0.3), (u1, v0, -0.3), (u1, v1, -0.3), (u0, v1, -0.3)], lf['finestra'], lf['col_finestra'])
        for (u0, u1, v0, v1) in fs: s.emette([(u1, v0, D + 0.3), (u0, v0, D + 0.3), (u0, v1, D + 0.3), (u1, v1, D + 0.3)], lf['finestra'], lf['col_finestra'])
        for (u0, u1, v0, v1) in sa.get('finestre_o', []): s.emette([(x0 - 0.3, v0, u1), (x0 - 0.3, v0, u0), (x0 - 0.3, v1, u0), (x0 - 0.3, v1, u1)], lf['finestra'], lf['col_finestra'])
        for (u0, u1, v0, v1) in sa.get('finestre_e', []): s.emette([(x1 + 0.3, v0, u0), (x1 + 0.3, v0, u1), (x1 + 0.3, v1, u1), (x1 + 0.3, v1, u0)], lf['finestra'], lf['col_finestra'])
        # lampade a sospensione: una luce d'area calda rivolta in basso per lampada
        for (lx, lz) in sa.get('lampade', []):
            s.luce((lx, lf['y_lampada'], lz), (0, -1, 0), lf['lampada_dim'], lf['lampada_dim'], lf['lampada'], lf['col_lampada'])
        # posti
        for p in sa['posti']:
            if p['tipo'] == 'parete': pedana_rett(p['nome'], L, p['x'], p['z'], p['verso'])
            else: isola(p['nome'], L, p['x'], p['z'], p.get('r', cfg['isola_r']), p.get('h', cfg['isola_h']), p['verso'])
    # solidi che fanno ombra (dal vivo): dietro le pareti lunghe e corte non serve niente (le pareti sono chiuse);
    # il vano di vetro dell'ascensore: telaio d'acciaio sottile
    v = VANO
    for (x, z) in [(v['x1'], v['z0']), (v['x1'], v['z1'])]:
        s.solido(x - 0.05, x + 0.05, 0, 3.3, z - 0.05, z + 0.05, (0.5, 0.5, 0.5))
    for so in cfg.get('solidi', []): s.solido(*so)
    DATI = dict(dim=[sale[-1]['x1'], D], livelli=[0.0] * len(sale), soffitti=[HC] * len(sale), hr=HC, gronda=H,
                sale=[[sa['x0'], sa['x1']] for sa in sale], box=[[sa['x0'], sa['x1'], 0, D] for sa in sale],
                varco=[sale[0]['x1'], sale[1]['x0'], vz0, vz1, vh], vano=VANO, porta=dict(x=VANO['x1'] - 0.1, z=PORTA_Z), posti=posti)
    for k, sa in enumerate(sale):
        DATI.setdefault('lampade', []).append(sa.get('lampade', []))
        DATI.setdefault('lucernari', []).append(sa.get('lucernari', []))
        DATI.setdefault('finestre', []).append(dict(n=sa.get('finestre_n', []), s=sa.get('finestre_s', []), o=sa.get('finestre_o', []), e=sa.get('finestre_e', [])))
    return s, DATI


def cuoci_museo(s, DATI, out, campioni, cielo, forza_cielo, sole, dims):
    os.makedirs(out, exist_ok=True)
    json.dump(DATI, open(os.path.join(out, 'dati.json'), 'w'), indent=1)
    costruisci_e_cuoci(s, out, dims, campioni=campioni, cielo=cielo, forza_cielo=forza_cielo, sole=sole)
    print('FINE', flush=True)
