# Costruisce index.html di un museo: motore McLaren generalizzato + pianta + contenuti del museo.
# Uso: python3 costruisci_museo.py williams|redbull cartella_uscita
import json, re, sys, os, math, glob
M = sys.argv[1]; OUT = sys.argv[2]
L = '/home/claude/lavoro/'
orig = open('/home/claude/musei/mclaren-v1/index.html', encoding='utf8').read().split('\n')
head = '\n'.join(orig[:161])
gen = open(L + 'motore/parte_generica.js', encoding='utf8').read()
def sezioni(f):
    t = open(f, encoding='utf8').read(); out = {}
    for blocco in t.split('//@@')[1:]:
        nome, corpo = blocco.split('\n', 1); out[nome.strip()] = corpo
    return out
G = sezioni(L + 'motore/sezioni_generiche.js')
P = sezioni(L + ('motore/pianta_capannone.js' if M == 'williams' else 'motore/pianta_cupola.js'))
U = sezioni(L + f'motore/museo_{M}.js')
pianta = json.load(open(L + f'pianta/pianta_{M}_v1.json'))
luce = json.load(open(os.environ.get('COTTURA', L + f'cottura/{M}') + '/webp/luce_info.json'))
cr = json.load(open(L + 'dati/crediti_foto_v1.json'))
fp = json.load(open(L + 'dati/foto_pronte_v1.json'))
# --------------------------------------------------------------- DATI
D = dict(pianta)
D['tipo'] = pianta['tipo']
D['sale_elenco'] = ['s1', 's2', 's3']
D['luce'] = {'k': round(math.pi / luce['scala'] * float(os.environ.get('ESP', '0.55' if M == 'williams' else '0.34')), 4), 'scala': luce['scala']}
auto = {os.path.basename(f)[5:-4]: round(os.path.getsize(f) / 1048576, 2) for f in glob.glob(L + 'auto_compresse/auto_*.glb')}
if M == 'williams':
    D['nome_sala'] = {'s1': 'Sala 1 · 1979 – 1993', 's2': 'Sala 2 · 1994 – 2005', 's3': 'Sala 3 · 2006 – 2026'}
    D['ascensore'] = dict(pianta['ascensore'], dz=-2.75); D['zuscita'] = 18 - pianta['ascensore']['d'] - 1.0
    D['geo'] = {'s1': 's1', 's2': 's2', 's3': 's3'}; D['lm'] = ['pavimento', 'pareti', 'pedane', 'soffitto']
    D['colori'] = {'pavimento': 0xc9cbce, 'lucido': 0.16, 'riflessi': 0.85, 'pareti': 0xf6f6f4, 'fascia': 0x18306a, 'colonne': 0xf8f8f6, 'leggio': 0xd9dadc, 'soffitto': 0xffffff, 'pedana': 0xb8babd, 'guadagno': 1.9}
    D['led'] = {}; D['strisce'] = {}
    D['testo_esterno'] = 'Il capannone…'; D['testo_sala1'] = 'La sala 1…'
    ids = ['fw07', 'fw08c', 'fw14', 'fw16', 'fw19', 'fw24', 'fw27', 'fw28', 'fw30', 'fw32', 'fw34', 'fw35', 'fw48']
    D['lung'] = {'fw16': 4.57, 'fw35': 5.05}
    D['pannelli'] = pianta['pannelli']
    foto = [n for n in fp if not n.startswith('ax_20')]
else:
    D['nome_sala'] = {'s1': 'Zona blu · 2005 – 2013', 's2': 'Zona rossa · 2014 – 2021', 's3': 'Zona gialla · 2022 – 2026'}
    D['ascensore'] = dict(pianta['ascensore'], dz=-2.75, vano=3.0); D['zuscita'] = 18 - 3.0 - 1.0
    D['geo'] = {'s1': 's1', 's2': None, 's3': None}; D['lm'] = ['pavimento', 'pareti', 'pedane']
    D['colori'] = {'pavimento': 0xeeeff1, 'lucido': 0.1, 'riflessi': 0.9, 'pareti': 0x4a4d52, 'muro': 0xf2f2f0, 'leggio': 0xf2f2f0, 'pedana': 0xf4f4f3, 'guadagno': 1.0}
    D['led'] = {'s1': 0x2a6dff, 's2': 0xff1530, 's3': 0xffbe1a}; D['strisce'] = {'blu': 0x2a6dff, 'rossa': 0xff1530, 'gialla': 0xffbe1a}
    D['testo_esterno'] = 'La cupola di vetro…'; D['testo_sala1'] = 'La cupola…'
    OZ = pianta['OZ']; D['centri'] = {'s1': [-20, OZ + 4], 's2': [0, OZ - 12], 's3': [20, OZ + 4]}; D['margine'] = 1.6; D['varco'] = [0, 0]
    ids = ['rb1', 'rb2', 'rb3', 'rb6', 'rb7', 'rb8b', 'rb9', 'rb10', 'rb12', 'rb14', 'rb15', 'rb16b', 'rb19', 'rb20', 'rb22']
    D['lung'] = {'rb7': 5.05, 'rb9': 5.05, 'rb10': 5.07, 'rb15': 5.4, 'rb19': 5.5}
    D['pannelli'] = {}
    foto = [n for n in fp if n.startswith('ax_20')]
D['mb'] = {i: auto[i] for i in ids}; D['giro'] = {}; D['scala'] = {}
QUALITA = os.environ.get('QUALITA') == '1'
if QUALITA:
    cot = os.environ.get('COTTURA', L + f'cottura/{M}')
    SQ = [k for k in ('s1', 's2', 's3') if os.path.exists(f'{cot}/{k}_ostacoli.json')]
    D['qualita'] = True; D['pbr'] = {k: True for k in SQ}; D['arredo'] = {k: True for k in SQ}
    D['ostacoli'] = sum((json.load(open(f'{cot}/{k}_ostacoli.json')) for k in SQ), [])
    D['colori']['guadagno_arredo'] = float(os.environ.get('GARR', '1.3')); D['colori']['forza_riflesso'] = float(os.environ.get('FRIF', '0.55'))
    D['stendardi'] = {'fondo': '#0a1030', 'accento': '#d8102f', 'chiaro': '#ffc906', 'firma': 'RED BULL RACING'} if M == 'redbull' else {}
    D['gira_arredo'] = {'s3': [{'prefisso': 'sim_', 'x': -7.0, 'z': -77.0, 'ang': 3.14159265}]} if M == 'williams' else {}
    D['titoli_schermo'] = {'s1': 'WILLIAMS · 1979 – 1993', 's2': 'WILLIAMS · 1994 – 2005', 's3': 'WILLIAMS · 2006 – 2026'} if M == 'williams' else {'s1': 'RED BULL RACING'}
    FW = sorted(os.path.basename(f) for f in glob.glob(L + 'foto_pronte/williams/*.webp'))
    D['schermo'] = {'s1': [f for f in FW if re.search(r'_(b6_|ax_198|ax_199[0-3]|rc_s18a|ap_|s2_patrese|s2_reutemann)', f)],
                    's2': [f for f in FW if re.search(r'_(ax_199[4-9]|b7_hilld|b7_villeneuvej|b7_button|s2_frentzen|s3_coulthard)', f)],
                    's3': [f for f in FW if re.search(r'_(b7_rosbergn|s3_massa|rc_s18b)', f)]}
    pan = os.environ.get('PANORAMI', L + 'panorami/williams_v4/panorami.json')
    D['panorami'] = json.load(open(pan)) if os.path.exists(pan) else []
dati = 'const DATI = ' + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ';'
# --------------------------------------------------------------- crediti delle foto
fc = []
for n in foto:
    c = cr[n + '.jpg']; lic = c['licenza'].replace('Public domain', 'pubblico dominio')
    aut = re.sub(r'\s+', ' ', c['autore']).split(' I\'d appreciate')[0].strip()
    fc.append([c['descr'][:110].split('\n')[0].strip().rstrip('.'), (aut + ', ' if aut else '') + 'Wikimedia Commons, ' + lic])
# --------------------------------------------------------------- montaggio
gen = gen.replace('/*@DATI@*/', dati)
gen = gen.replace('/*@SCATOLA@*/', P['SCATOLA'])
gen = gen.replace('/*@COLORI@*/', U['COLORI'])
gen = gen.replace('/*@COSTRUISCI_SALONE@*/', G['COSTRUISCI_SALONE'] + '\n' + U['ALLESTIMENTO'])
gen = gen.replace('/*@LEGGII@*/', G['LEGGII'])
gen = gen.replace('/*@MUSEO@*/', U['MUSEO'] + '\nconst COLLEZIONE_ID = COLLEZIONE.map(c => c.glb).filter(Boolean);')
gen = gen.replace('/*@SALONEDI@*/', P['SALONEDI'])
gen = gen.replace('/*@VICINANZA@*/', P['VICINANZA'])
gen = gen.replace('/*@MOVIMENTO@*/', P['MOVIMENTO'])
gen = gen.replace('/*@PERCORSO@*/', P['PERCORSO'] + '\n' + G['PERCORSO_DENTRO'])
gen = gen.replace('/*@LIMITED@*/', G['LIMITED'])
pod = open(L + 'motore/podcast_ascensore.js', encoding='utf8').read()
gen = gen.replace('/*@CREDITI@*/', U['CREDITI'].replace('/*@FOTO_CREDITI@*/', json.dumps(fc, ensure_ascii=False)) + '\n' + pod)
gen = gen.replace('/*@QUALITA@*/', open(L + 'motore/qualita.js', encoding='utf8').read())
gen = gen.replace('/*@AVVIA@*/', G['AVVIA'])
assert '/*@' not in gen, re.findall(r'/\*@\w+@\*/', gen)
NOME = {'williams': 'Museo Williams', 'redbull': 'Museo Red Bull'}[M]
COL = {'williams': '#1f6fd1', 'redbull': '#d8102f'}[M]
h = head.replace('<title>Museo McLaren · Tutto F1</title>', f'<title>{NOME} · Tutto F1</title>').replace('--papaya:#ff8000', '--papaya:' + COL).replace('<span class="titolo">Museo McLaren</span>', f'<span class="titolo">{NOME}</span>')
assert 'Museo McLaren' not in h
CARICA_MCL = '<div class="m">MUSEO McLAREN</div><div class="righe"><i style="background:#ff8000"></i><i style="background:#ffffff;box-shadow:inset 0 0 0 1px #d9d4c8"></i><i style="background:#1b1b1b"></i></div>'
CARICA = {'williams': '<div class="m">MUSEO WILLIAMS</div><div class="righe"><i style="background:#0b1f4a"></i><i style="background:#1f6fd1"></i><i style="background:#ffffff;box-shadow:inset 0 0 0 1px #d9d4c8"></i></div>',
          'redbull': '<div class="m">MUSEO RED BULL</div><div class="righe"><i style="background:#121a3a"></i><i style="background:#d8102f"></i><i style="background:#ffc72c"></i></div>'}
assert CARICA_MCL in head
body = '\n'.join(orig[161:])   # dall'apertura dello script in poi: lo sostituiamo
i = body.index('<script type="module">')
pre = body[:i]
pre = pre.replace('<span class="titolo">Museo McLaren</span>', f'<span class="titolo">{NOME}</span>')
if M == 'williams':
    pre = pre.replace('<div class="m">MUSEO McLAREN</div><div class="righe"><i style="background:#ff8000"></i><i style="background:#ffffff;box-shadow:inset 0 0 0 1px #d9d4c8"></i><i style="background:#1b1b1b"></i></div>',
                      '<div class="m">MUSEO WILLIAMS</div><div class="righe"><i style="background:#0b1f4a"></i><i style="background:#1f6fd1"></i><i style="background:#ffffff;box-shadow:inset 0 0 0 1px #d9d4c8"></i></div>')
else:
    pre = pre.replace('<div class="m">MUSEO McLAREN</div><div class="righe"><i style="background:#ff8000"></i><i style="background:#ffffff;box-shadow:inset 0 0 0 1px #d9d4c8"></i><i style="background:#1b1b1b"></i></div>',
                      '<div class="m">MUSEO RED BULL</div><div class="righe"><i style="background:#121a3a"></i><i style="background:#d8102f"></i><i style="background:#ffc72c"></i></div>')
h = h.replace(CARICA_MCL, CARICA[M])
assert 'McLAREN' not in h + pre and 'Museo McLaren' not in h + pre and 'mclaren' not in (h + pre).lower()
if QUALITA:
    IM = '{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.min.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}'
    assert IM in h
    h = h.replace(IM, '{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.min.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/","three/examples/jsm/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/","postprocessing":"https://cdn.jsdelivr.net/npm/postprocessing@6.39.6/build/index.js","n8ao":"https://cdn.jsdelivr.net/npm/n8ao@2.1.1/dist/N8AO.js"}}')
    CSS = ('#btnHD b{font-family:"Barlow Condensed";font-weight:700;font-size:15px;letter-spacing:.04em}'
           '#btnVista{left:50%;transform:translateX(-50%);bottom:calc(34px + var(--sa-b));background:var(--inchiostro);color:#fff;border-color:var(--inchiostro)}'
           '#btnChiudiVista{left:calc(12px + var(--sa-l));top:calc(64px + var(--sa-t));background:var(--inchiostro);color:#fff;border-color:var(--inchiostro)}'
           'body.pano #etichetta{display:none!important}@media (max-width:640px){#btnVista{bottom:calc(158px + var(--sa-b))}}@media (max-width:440px){#btnFoto{display:none!important}}')
    h = h.replace('</style>', CSS + '</style>', 1)
    BTN = ('<button class="tondo" id="btnFoto" aria-label="Scatta una foto" hidden><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/></svg></button>'
           '<button class="tondo" id="btnHD" aria-label="Qualità alta" hidden><b>HD</b></button>')
    A = '<button class="tondo" id="btnPodcast"'
    assert (h + pre).count(A) == 1
    if A in h: h = h.replace(A, BTN + A)
    else: pre = pre.replace(A, BTN + A)
    G2 = '<button class="pillola" id="btnGuida"'
    assert (h + pre).count(G2) == 1
    VB = ('<button class="pillola" id="btnVista" hidden><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>Vista HD</button>'
                      '<button class="pillola" id="btnChiudiVista" hidden><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg>Chiudi vista HD</button>' + G2)
    if G2 in h: h = h.replace(G2, VB)
    else: pre = pre.replace(G2, VB)
html = h + '\n' + pre + gen + '\n'
os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf8').write(html)
print('scritto', OUT, len(html), 'k =', D['luce']['k'])
