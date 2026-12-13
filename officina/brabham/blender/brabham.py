# Museo Brabham v1: officina inglese anni '60-'70 (tavola_brabham.png), due sale collegate da un varco.
# Sala 1 (x 0..37): 1962-1977, isole BT19 e BT20. Sala 2 (x 37,6..74,6): 1978-1992, isole BT49 e BT52.
# Pareti di mattoni dipinti di bianco con la fascia blu, lesene di mattoni rossi a vista (ritocco deciso: «mattoni rossi, luce calda»),
# tetto a due falde con lucernari, lampade industriali calde, grandi finestre sulle pareti corte.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from due_sale import *

D, H, HC, SP = 28.0, 7.5, 10.0, 0.6
A0, A1 = 0.0, 37.0
B0, B1 = A1 + SP, A1 + SP + 37.0
C = dict(
    fasce=[(0, 3.6, 'bianco'), (3.6, 4.25, 'blu'), (4.25, 99, 'bianco')],
    biancoZ=(0.80, 0.79, 0.76), biancoX=(0.80, 0.79, 0.766), bluZ=(0.10, 0.17, 0.36), bluX=(0.10, 0.17, 0.366),
    rossoZ=(0.46, 0.20, 0.13), rossoX=(0.46, 0.20, 0.136),
    pavimento=(0.50, 0.50, 0.49), soffitto=(0.78, 0.78, 0.77), pedana=(0.60, 0.60, 0.60), isola=(0.74, 0.74, 0.73))
LUCI = dict(lucernario=5.0, col_lucernario=(0.88, 0.93, 1.0), finestra=3.2, col_finestra=(0.9, 0.95, 1.0),
            lampada=330, lampada_dim=0.7, col_lampada=(1.0, 0.80, 0.58), y_lampada=6.3)

def lampade(x0):
    return [(x0 + dx, z) for dx in (4.5, 11.0, 18.5, 26.0, 32.5) for z in (7.0, 21.0)]
def lucernari(x0):
    return [(x0 + a, x0 + a + 4.0, 0.38, 0.78) for a in (3.0, 10.5, 18.0, 25.5, 32.0 - 2.0)]

def ped(nome, x, lato):
    return dict(nome=nome, tipo='parete', x=x, z=(1.8 if lato == 'n' else D - 1.8), verso=((0, 1) if lato == 'n' else (0, -1)))
def iso(nome, x, verso=(0, 1)):
    return dict(nome=nome, tipo='isola', x=x, z=14.0, verso=verso)

sale = [
    dict(x0=A0, x1=A1, lampade=lampade(A0), lucernari=lucernari(A0),
         finestre_o=[(2.6, 9.6, 1.1, 6.6), (18.4, 25.4, 1.1, 6.6)],
         posti=[ped('BT24', 10.5, 'n'), ped('BT33', 26.5, 'n'), ped('BT44', 26.5, 's'), ped('BT45', 10.5, 's'),
                iso('BT19', 13.0, (-0.7071, 0.7071)), iso('BT20', 27.0, (-0.7071, -0.7071))]),
    dict(x0=B0, x1=B1, lampade=lampade(B0), lucernari=lucernari(B0),
         finestre_e=[(2.4, 8.6, 1.0, 6.8), (10.9, 17.1, 1.0, 6.8), (19.4, 25.6, 1.0, 6.8)],
         posti=[ped('BT46B', B0 + 10.5, 'n'), ped('BT55', B0 + 26.5, 's'),
                iso('BT49', B0 + 13.0, (-0.7071, 0.7071)), iso('BT52', B0 + 27.0, (-0.7071, -0.7071))]),
]
cfg = dict(nome='brabham', D=D, H=H, HC=HC, SP=SP, sale=sale, varco=(10.0, 18.0, 5.6), colori=C, luci=LUCI,
           ped_w=6.4, ped_d=2.9, ped_h=0.28, isola_r=3.6, isola_h=0.3)
s, DATI = costruisci(cfg)

# lesene di mattoni rossi a vista (pareti lunghe), tra le pedane e agli angoli
LESENE = []
for k, (x0, x1) in enumerate([(A0, A1), (B0, B1)]):
    L = 'L%d' % k
    for dx in (2.0, 18.5, 35.0):
        x = x0 + dx
        for z, sgn in ((0.0, 1), (D, -1)):
            zf = z + sgn * 0.32
            za, zb = (z, zf) if sgn > 0 else (zf, z)
            s.scatola(L + '/pareti/rossoZ', x - 0.45, x + 0.45, 0, H, za, zb, C['rossoZ'], facce=['+z' if sgn > 0 else '-z'])
            s.scatola(L + '/pareti/rossoX', x - 0.45, x + 0.45, 0, H, za, zb, C['rossoX'], facce=['+x', '-x'])
            LESENE.append([x, z + sgn * 0.16, 0.9, 0.32, L])
DATI['lesene'] = LESENE

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/lavoro_due/brabham'
    campioni = int(sys.argv[2]) if len(sys.argv) > 2 else 64
    dims = {'pavimento': (2048, 1536), 'pareti': (2048, 2048), 'soffitto': (1024, 1024), 'pedane': (1024, 512)}
    if campioni < 64: dims = {k: (v[0] // 4, v[1] // 4) for k, v in dims.items()}
    cuoci_museo(s, DATI, out, campioni, cielo=(0.7, 0.78, 0.9), forza_cielo=0.6, sole=None, dims=dims)
