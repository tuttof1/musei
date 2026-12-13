# Museo Tyrrell v1: deposito di legname inglese («eleganza rusticana», tavola_tyrrell.png), due sale collegate da un grande portone aperto.
# Sala 1 (x 0..48): 1969-1977, tre isole per le campioni (Matra MS80 1969, 003 1971, 006 1973).
# Sala 2 (x 48,6..88,6): 1976-1998, al centro la P34 a sei ruote in evidenza su un'isola grande e più alta.
# Pareti di assi di legno con i montanti, tetto a capanna alto con le capriate e il lucernario al colmo, finestre alte a riquadri,
# pavimento di tavole larghe, lampade industriali calde.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from due_sale import *

D, H, HC, SP = 28.0, 7.0, 11.5, 0.6
A0, A1 = 0.0, 48.0
B0, B1 = A1 + SP, A1 + SP + 40.0
C = dict(
    fasce=[(0, 99, 'legno')],
    legnoZ=(0.46, 0.31, 0.19), legnoX=(0.46, 0.31, 0.196), montanteZ=(0.30, 0.19, 0.11), montanteX=(0.30, 0.19, 0.116),
    pavimento=(0.50, 0.35, 0.22), soffitto=(0.42, 0.29, 0.18), pedana=(0.07, 0.07, 0.075), isola=(0.08, 0.08, 0.085))
LUCI = dict(lucernario=4.5, col_lucernario=(0.9, 0.94, 1.0), finestra=3.4, col_finestra=(0.92, 0.95, 1.0),
            lampada=360, lampada_dim=0.6, col_lampada=(1.0, 0.78, 0.55), y_lampada=6.0)

def lampade(x0, L):
    n = int(L // 7.5)
    return [(x0 + 3.75 + 7.5 * i, z) for i in range(n) for z in (8.0, 20.0)]
def lucernari(x0, L):
    return [(x0 + 1.5, x0 + L - 1.5, 0.80, 0.97)]
def finestre(x0, L):
    return [(x0 + a - 1.2, x0 + a + 1.2, 4.4, 6.3) for a in [3.0 + 6.0 * i for i in range(int((L - 1) // 6) + 1)] if a < L - 2]

def ped(nome, x, lato):
    return dict(nome=nome, tipo='parete', x=x, z=(1.8 if lato == 'n' else D - 1.8), verso=((0, 1) if lato == 'n' else (0, -1)))
def iso(nome, x, verso=(0, 1), **kw):
    return dict(nome=nome, tipo='isola', x=x, z=14.0, verso=verso, **kw)

sale = [
    dict(x0=A0, x1=A1, lampade=lampade(A0, 48), lucernari=lucernari(A0, 48),
         finestre_n=finestre(A0, 48), finestre_s=finestre(A0, 48), finestre_o=[(3.0, 9.0, 2.0, 5.6), (19.0, 25.0, 2.0, 5.6)],
         posti=[ped('T001', 9.0, 'n'), ped('T002', 24.0, 'n'), ped('T007', 39.0, 'n'),
                iso('MS80', 13.0, (-0.7071, -0.7071)), iso('T003', 25.5, (-0.7071, 0.7071)), iso('T006', 38.0, (-0.7071, -0.7071))]),
    dict(x0=B0, x1=B1, lampade=lampade(B0, 40), lucernari=lucernari(B0, 40),
         finestre_n=finestre(B0, 40), finestre_s=finestre(B0, 40), finestre_e=[(3.0, 9.0, 1.2, 6.2), (11.0, 17.0, 1.2, 6.2), (19.0, 25.0, 1.2, 6.2)],
         posti=[ped('T008', B0 + 8.0, 'n'), ped('T015', B0 + 20.0, 'n'), ped('T019', B0 + 32.0, 'n'),
                ped('T021', B0 + 32.0, 's'), ped('T022', B0 + 20.0, 's'),
                iso('P34', B0 + 20.0, (-0.7071, 0.7071), r=4.4, h=0.55)]),
]
cfg = dict(nome='tyrrell', D=D, H=H, HC=HC, SP=SP, sale=sale, varco=(10.0, 18.0, 5.8), colori=C, luci=LUCI,
           ped_w=6.4, ped_d=2.9, ped_h=0.45, isola_r=3.6, isola_h=0.32)
s, DATI = costruisci(cfg)

# montanti di legno sulle pareti lunghe (ogni 6 m, fra le finestre) e sulle corte
MONT = []
for k, (x0, x1) in enumerate([(A0, A1), (B0, B1)]):
    L = 'L%d' % k
    x = x0 + 6.0
    while x < x1 - 1.0:
        for z, sgn in ((0.0, 1), (D, -1)):
            zf = z + sgn * 0.28
            za, zb = (z, zf) if sgn > 0 else (zf, z)
            s.scatola(L + '/pareti/montanteZ', x - 0.2, x + 0.2, 0, H, za, zb, C['montanteZ'], facce=['+z' if sgn > 0 else '-z'])
            s.scatola(L + '/pareti/montanteX', x - 0.2, x + 0.2, 0, H, za, zb, C['montanteX'], facce=['+x', '-x'])
            MONT.append([x, z + sgn * 0.14, 0.4, 0.28, L])
        x += 6.0
DATI['montanti'] = MONT

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/lavoro_due/tyrrell'
    campioni = int(sys.argv[2]) if len(sys.argv) > 2 else 64
    dims = {'pavimento': (2048, 1024), 'pareti': (2048, 2048), 'soffitto': (2048, 1024), 'pedane': (1024, 512)}
    if campioni < 64: dims = {k: (v[0] // 4, v[1] // 4) for k, v in dims.items()}
    cuoci_museo(s, DATI, out, campioni, cielo=(0.7, 0.78, 0.9), forza_cielo=0.6, sole=None, dims=dims)
