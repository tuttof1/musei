# Monta il Museo Ferrari v3: parte dalla pagina della v2 (motore e contenuti approvati) e ci innesta il "salto di qualità"
# del Williams v4 (qualita_squadre.js): materiali Poly Haven, arredo cotto, effetti HD, riflessi, vernice, vista HD, foto.
# Uso: python3 costruisci_ferrari.py cartella_cottura(webp+ostacoli) cartella_uscita
import json, re, sys, os, shutil, glob
QUI = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(QUI, '..', '..'))
COT, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
s = open(os.path.join(REPO, 'ferrari-v2', 'index.html'), encoding='utf8').read()
W = open(os.path.join(REPO, 'williams-v4', 'index.html'), encoding='utf8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) >= 1, 'manca: ' + a[:80]
    s = s.replace(a, b, n)

# ------------------------------------------------------------------ testa: librerie degli effetti, stili e tasti (come nel Williams v4)
rep('"three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}', '"three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/","three/examples/jsm/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/","postprocessing":"https://cdn.jsdelivr.net/npm/postprocessing@6.39.6/build/index.js","n8ao":"https://cdn.jsdelivr.net/npm/n8ao@2.1.1/dist/N8AO.js"}}')
css = re.search(r'#btnHD b\{[^\n]*?</style>', W).group(0)[:-len('</style>')]
rep('</style>\n<script type="importmap">', css + '</style>\n<script type="importmap">')
foto = re.search(r'<button class="tondo" id="btnFoto".*?</button><button class="tondo" id="btnHD".*?</button>', W).group(0)
rep('  <button class="tondo" id="btnPodcast"', '  ' + foto + '<button class="tondo" id="btnPodcast"')
vista = re.search(r'<button class="pillola" id="btnVista".*?Chiudi vista HD</button>', W).group(0)
rep('<button class="pillola" id="btnGuida"', vista + '<button class="pillola" id="btnGuida"')

# ------------------------------------------------------------------ dati
i = s.index('const DATI = '); j = s.index('\n', i)
D = json.loads(s[i + 13:j].rstrip(';'))
info = json.load(open(os.path.join(COT, 'webp', 'luce_info.json')))
D['luce'] = {'k': float(os.environ.get('LUCE_K', info.get('k', 6.0))), 'scala': info['scala']}
NUOVE = os.environ.get('SALE', 's1 s2 s3').split()          # per le prove: le sale non ancora cotte restano quelle della v2
ost = []
for k in NUOVE: ost += json.load(open(os.path.join(COT, f'{k}_ostacoli.json')))
D['ostacoli'] = ost
D['qualita'] = True; D['pbr'] = {k: True for k in NUOVE}; D['arredo'] = {k: True for k in NUOVE}
F = lambda f, d: [f, d]
D['qa'] = {
  'marca': 'FERRARI', 'scudo': True, 'file_foto': 'ferrari', 'guadagno_arredo': 1.3, 'riflessi': 0.9, 'forza_riflesso': 0.6,
  'pav_file': 'pbr_pav', 'pav_rip': 3, 'pav_colore': 0xc4c4c2, 'pav_normale': 0.45, 'pav_ruvido': 0.85,
  'colori': {'fondo': '#b5121b', 'accento': '#ffd200', 'testo': '#ffffff', 'tenue': '#ffe7a3'},
  # numeri verificati su Jolpica-F1 (vittorie, campioni piloti e costruttori stagione per stagione) e Wikipedia inglese «Scuderia Ferrari»
  'stendardi': {
    's1': [['9', 'TITOLI PILOTI', ['Ascari 1952 · 1953', 'Fangio 1956', 'Hawthorn 1958', 'Phil Hill 1961', 'Surtees 1964', 'Lauda 1975 · 1977', 'Scheckter 1979']],
           ['8', 'TITOLI COSTRUTTORI', ['1961 · 1964', '1975 · 1976', '1977 · 1979', '1982 · 1983']],
           ['104', 'VITTORIE', ['dal 1951 al 1994', '', 'la prima', 'Silverstone 1951', 'con González']],
           ['1950', 'IL PRIMO MONDIALE', ['Gran Premio', 'di Monaco', 'Ascari 2°', 'con la 125 F1']]],
    's2': [['6', 'TITOLI COSTRUTTORI DI FILA', ['1999 · 2000', '2001 · 2002', '2003 · 2004']],
           ['5', 'TITOLI PILOTI DI FILA', ['Michael Schumacher', '2000 · 2001', '2002 · 2003', '2004']],
           ['84', 'VITTORIE', ['dal 1997 al 2006', '69 Schumacher', '9 Barrichello', '4 Irvine', '2 Massa']],
           ['72', 'VITTORIE DI SCHUMACHER', ['con la Ferrari', 'dal 1996', 'al 2006']]],
    's3': [['16', 'TITOLI COSTRUTTORI', ['il più recente', 'nel 2008']],
           ['15', 'TITOLI PILOTI', ["l'ultimo:", 'Räikkönen 2007']],
           ['250', 'VITTORIE IN TUTTO', ['dal 1951', 'al 2026']],
           ['49', 'VITTORIE', ['dal 2008 al 2026']]]},
  'fondale': {'s2': {'titolo': 'IL PODIO DEI CAMPIONI DEL MONDO', 'righe': ['Michael Schumacher · 2000 · 2001 · 2002 · 2003 · 2004', 'Titoli costruttori dal 1999 al 2004']}},
  'lavagna': {'s1': ['P1', 'FER', 'BOX', 'L 12'], 's2': ['P1', 'MSC', '+8.1', 'L 40']},
  'schermo': {
    's1': {'titolo': 'FERRARI · 1950 – 1994', 'foto': [F('foto_a601.webp', 'Ascari, Ferrari 375 · Monza 1950'), F('foto_220a.webp', 'González, Ferrari 375 · Reims 1951'), F('foto_754e.webp', 'Surtees · Zandvoort 1964'), F('foto_f041.webp', 'Ickx, Ferrari 312 · Zandvoort 1968'), F('foto_cc81.webp', 'Regazzoni, 312 B3 · Brands Hatch 1974'), F('foto_1a10.webp', 'Lauda, 312T2 · Monaco 1977'), F('foto_cca6.webp', 'Villeneuve, 312T4 · Zolder 1979'), F('foto_319c.webp', 'Scheckter, 312T4 · Monaco 1979'), F('foto_94a3.webp', 'Pironi, 126C2 · Zandvoort 1982'), F('foto_92c4.webp', 'Arnoux e Tambay · Detroit 1983'), F('foto_48cf.webp', 'Nigel Mansell · Phoenix 1990')]},
    's2': {'titolo': 'FERRARI · 1997 – 2006', 'foto': [F('foto_6bef.webp', 'Jean Todt · Silverstone 1997'), F('foto_2055.webp', 'Barrichello · Indianapolis 2002')]},
    's3': {'titolo': 'FERRARI · 2007 – 2026', 'foto': [F('foto_1160.webp', 'Räikkönen, F2007 · Spa 2007'), F('foto_116c.webp', 'Massa, F2008 · Montréal 2008'), F('foto_8669.webp', 'Alonso, F2012 · Montréal 2012'), F('foto_06f7.webp', 'Massa con Rob Smedley · Monaco 2014'), F('foto_56a3.webp', 'Vettel, SF71H · test 2018'), F('foto_06b5.webp', 'Leclerc, F1-75 · Montmeló 2022'), F('foto_cbe0.webp', 'Hamilton, SF-25 · Suzuka 2025')]}},
}
pano = os.path.join(QUI, 'panorami_ferrari.json')
if os.path.exists(pano): D['panorami'] = [p for p in json.load(open(pano)) if os.path.exists(os.path.join(COT, 'pronti', p['file']))]
s = s[:i] + 'const DATI = ' + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ';' + s[j:]

# ------------------------------------------------------------------ motore: innesti
# la nuova cottura ha pareti più morbide rispetto al pavimento: un guadagno più alto sui muri (come nel Williams, «sale luminose»)
rep("const GUADAGNO_MURI = parseFloat(parametri.get('muri') || '0') || 1.08;", "const GUADAGNO_MURI = parseFloat(parametri.get('muri') || '0') || " + os.environ.get('MURI', '1.55') + ";")
rep("    else if (n.startsWith('pedana')) o.material = mPed;\n  }\n  sala.add(g.scene);",
    "    else if (n.startsWith('pedana')) o.material = mPed;\n  }\n  await materialiVeri(k, { pav: mPav, muro: mMuro, leggio: mLeggio });\n  sala.add(g.scene);\n  await arredoSala(k);")
rep("  ...Object.values(DATI.leggii).map(([x, z]) => [x, z, 0.32 + RAGGIO])\n];",
    "  ...Object.values(DATI.leggii).map(([x, z]) => [x, z, 0.32 + RAGGIO]),\n  ...(DATI.ostacoli || []).map(([x, z, r]) => [x, z, r + RAGGIO])   // l'arredo non si attraversa\n];")
rep("function ostacoli() { return Object.values(DATI.pedane).map(([x, z, r]) => [x, z, r + 0.9]); }",
    "function ostacoli() { return Object.values(DATI.pedane).map(([x, z, r]) => [x, z, r + 0.9]).concat((DATI.ostacoli || []).map(([x, z, r]) => [x, z, r + 0.5])); }")
rep("  piazzaEtichetta();\n  renderer.render(scene, camera);", "  piazzaEtichetta();\n  renderizza();")
rep("    root.traverse(o => { if (o.isMesh) { o.frustumCulled = true; if (o.material) o.material.envMapIntensity = 1.0; } });",
    "    root.traverse(o => { if (o.isMesh) { o.frustumCulled = true; if (o.material) o.material.envMapIntensity = 1.0; } });\n    vernice(root);")
rep("addEventListener('resize', () => { dimensiona(); misuraInfo();", "addEventListener('resize', () => { dimensiona(); misuraInfo(); ridimensionaQualita();")
rep('  premi, vaiGuida, entraOsserva:', '  premi, vaiGuida, camera, vista: () => stato, entraOsserva:')   # per le prove automatiche della visita guidata
q = open(os.path.join(QUI, 'qualita_squadre.js'), encoding='utf8').read()
q = q.replace('\navviaQualita();', '')
assert s.count('\navvia();\n') == 1
s = s.replace('\navvia();\n', '\n' + q + '\navviaQualita();\navvia();\n')
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf8').write(s)

# ------------------------------------------------------------------ file: vetture e foto dalla v2, sale e luce nuove
for f in glob.glob(os.path.join(REPO, 'ferrari-v2', '*')):
    b = os.path.basename(f)
    if b == 'index.html' or (re.match(r's\d_(sala\.glb|lm_)', b) and b[:2] in NUOVE): continue
    shutil.copy(f, OUT)
for f in glob.glob(os.path.join(COT, 'webp', '*')) + glob.glob(os.path.join(COT, 'pronti', '*')):
    if not f.endswith('.json') and (os.path.basename(f)[:2] in NUOVE or os.path.basename(f).startswith('pano_')): shutil.copy(f, OUT)
for f in glob.glob(os.path.join(REPO, 'officina', 'ph', 'pronte', 'pbr_*.webp')): shutil.copy(f, OUT)
print('scritto', OUT, len(s) // 1024, 'KB')
