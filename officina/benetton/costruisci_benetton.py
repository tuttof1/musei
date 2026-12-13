# Monta il Museo Benetton v8: parte dalla pagina della v7 (motore e contenuti approvati) e ci innesta il "salto di qualità"
# del Williams v4 (qualita_squadre.js): materiali Poly Haven, arredo cotto, effetti HD, riflessi, vernice, vista HD, foto.
# Uso: python3 costruisci_ferrari.py cartella_cottura(webp+ostacoli) cartella_uscita
import json, re, sys, os, shutil, glob
QUI = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(QUI, '..', '..'))
COT, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
s = open(os.path.join(REPO, 'benetton-v7', 'index.html'), encoding='utf8').read()
W = open(os.path.join(REPO, 'williams-v4', 'index.html'), encoding='utf8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) >= 1, 'manca: ' + a[:80]
    s = s.replace(a, b, n)

# ------------------------------------------------------------------ testa: librerie degli effetti, stili e tasti (come nel Williams v4)
rep('"three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}', '"three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/","three/examples/jsm/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/","postprocessing":"https://cdn.jsdelivr.net/npm/postprocessing@6.39.6/build/index.js","n8ao":"https://cdn.jsdelivr.net/npm/n8ao@2.1.1/dist/N8AO.js"}}')
css = re.search(r'#btnHD b\{[^\n]*?</style>', W).group(0)[:-len('</style>')]
rep('</style>\n<script type="importmap">', css + '@media (max-width:400px){#testata .titolo{display:none}}</style>\n<script type="importmap">')
foto = re.search(r'<button class="tondo" id="btnFoto".*?</button><button class="tondo" id="btnHD".*?</button>', W).group(0)
rep('  <button class="tondo" id="btnPodcast"', '  ' + foto + '<button class="tondo" id="btnPodcast"')
vista = re.search(r'<button class="pillola" id="btnVista".*?Chiudi vista HD</button>', W).group(0)
rep('<button class="pillola" id="btnGuida"', vista + '<button class="pillola" id="btnGuida"')

# ------------------------------------------------------------------ dati
i = s.index('const DATI = '); j = s.index('\n', i)
D = json.loads(s[i + 13:j].rstrip(';'))
info = json.load(open(os.path.join(COT, 'webp', 'luce_info.json')))
D['luce'] = {'k': float(os.environ.get('LUCE_K', info.get('k', 6.0))), 'scala': info['scala']}
D['ostacoli'] = json.load(open(os.path.join(COT, 's1_ostacoli.json')))
D['qualita'] = True; D['pbr'] = {'sala': True}; D['arredo'] = {'sala': True}
D['qa'] = {
  'marca': 'BENETTON', 'scudo': False, 'file_foto': 'benetton', 'guadagno_arredo': 1.3, 'riflessi': 0.6, 'forza_riflesso': 0.42,
  'pav_file': 'pbr_parquet', 'pav_rip': 1.7, 'pav_colore': 0xffffff, 'pav_normale': 0.6, 'pav_ruvido': 0.9,
  'colori': {'fondo': '#00843d', 'accento': '#ffc20e', 'testo': '#ffffff', 'tenue': '#c9f2d6'},
  # numeri verificati su Jolpica-F1 (vittorie, campioni piloti e costruttori stagione per stagione) e Wikipedia inglese «Benetton Formula»
  'stendardi': {'sala': [
     ['2', 'TITOLI PILOTI', ['Schumacher', '1994 · 1995']],
     ['1', 'TITOLO COSTRUTTORI', ['1995', '11 vittorie', "nell'anno"]],
     ['27', 'VITTORIE', ['dal 1986 al 1997', '19 Schumacher', '3 Piquet', '2 Berger', '2 Herbert', '1 Nannini']],
     ['1986', 'LA PRIMA VITTORIA', ['Messico 1986', 'Gerhard Berger']]]},
  'strisce': ['#00a651', '#0a62b8', '#ffc20e', '#e2001a'],
  'schermo': {'sala': {'titolo': 'BENETTON · 1986 – 2001', 'foto': [], 'cartelli': [
     ['1986', 'La prima vittoria', 'Gran Premio del Messico · Gerhard Berger'],
     ['1994', 'Michael Schumacher campione del mondo', '8 vittorie nella stagione'],
     ['1995', 'Schumacher di nuovo campione', 'e la Benetton campione costruttori · 11 vittorie'],
     ['1997', "L'ultima vittoria", 'Gran Premio di Germania · Gerhard Berger'],
     ['27', 'vittorie in sedici stagioni', 'dal 1986 al 2001']]}},
}
pano = os.path.join(QUI, 'panorami_benetton.json')
if os.path.exists(pano): D['panorami'] = json.load(open(pano))
s = s[:i] + 'const DATI = ' + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ';' + s[j:]

# ------------------------------------------------------------------ motore: innesti
# la nuova cottura ha pareti più morbide rispetto al pavimento: guadagno più alto sui muri (sala molto luminosa, come la v7)
rep("const GUADAGNO_MURI = parseFloat(parametri.get('muri') || '0') || 1.12;", "const GUADAGNO_MURI = parseFloat(parametri.get('muri') || '0') || " + os.environ.get('MURI', '1.9') + ";")
rep("    else if (n.startsWith('pedana')) o.material = mPed;\n  }\n  sala.add(g.scene);",
    "    else if (n.startsWith('pedana')) o.material = mPed;\n  }\n  await materialiVeri('sala', { pav: mPav, muro: mMuro, leggio: mLeggio });\n  sala.add(g.scene);\n  await arredoSala('sala');")
rep("  ...Object.values(DATI.leggii).map(([x, z]) => [x, z, 0.32 + RAGGIO])\n];",
    "  ...Object.values(DATI.leggii).map(([x, z]) => [x, z, 0.32 + RAGGIO]),\n  ...(DATI.ostacoli || []).map(([x, z, r]) => [x, z, r + RAGGIO])   // l'arredo non si attraversa\n];")
rep("function ostacoli() { return Object.values(DATI.pedane).map(([x, z, r]) => [x, z, r + 0.9]); }",
    "function ostacoli() { return Object.values(DATI.pedane).map(([x, z, r]) => [x, z, r + 0.9]).concat((DATI.ostacoli || []).map(([x, z, r]) => [x, z, r + 0.5])); }")
rep("  piazzaEtichetta();\n  renderer.render(scene, camera);", "  piazzaEtichetta();\n  renderizza();")
rep("      root.traverse(o => { if (o.isMesh) { o.frustumCulled = true; if (o.material) o.material.envMapIntensity = 1.0; } });",
    "      root.traverse(o => { if (o.isMesh) { o.frustumCulled = true; if (o.material) o.material.envMapIntensity = 1.0; } });\n      vernice(root);")
rep("addEventListener('resize', () => { dimensiona(); misuraInfo();", "addEventListener('resize', () => { dimensiona(); misuraInfo(); ridimensionaQualita();")
rep('  premi, vaiGuida, entraOsserva:', '  premi, vaiGuida, camera, vista: () => stato, entraOsserva:')   # per le prove automatiche della visita guidata
rep('  get arrivate() { return vettureArrivate; }, INFO, POSTO,', '  get arrivate() { return vettureArrivate; }, INFO, POSTO, DATI,')
q = open(os.path.join(QUI, '..', 'ferrari', 'qualita_squadre.js'), encoding='utf8').read()
q = q.replace('\navviaQualita();', '')
assert s.count('\navvia();\n') == 1
s = s.replace('\navvia();\n', '\n' + q + '\navviaQualita();\navvia();\n')
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf8').write(s)

# ------------------------------------------------------------------ file: vetture dalla v7, sala e luce nuove (nomi della v7: sala.glb, lm_*.webp)
for f in glob.glob(os.path.join(REPO, 'benetton-v7', '*')):
    b_ = os.path.basename(f)
    if b_ in ('index.html', 'sala.glb') or b_.startswith('lm_'): continue
    shutil.copy(f, OUT)
for f in glob.glob(os.path.join(COT, 'pronti', '*')):
    b_ = os.path.basename(f)
    shutil.copy(f, os.path.join(OUT, {'s1_sala.glb': 'sala.glb', 's1_arredo.glb': 'sala_arredo.glb'}.get(b_, b_)))
for f in glob.glob(os.path.join(COT, 'webp', 's1_lm_*.webp')):
    g = os.path.basename(f)[6:-5]
    shutil.copy(f, os.path.join(OUT, ('sala_lm_arredo' if g == 'arredo' else 'lm_' + g) + '.webp'))
for f in glob.glob(os.path.join(REPO, 'officina', 'ph', 'pronte', 'pbr_muro.webp')): shutil.copy(f, OUT)
for f in glob.glob(os.path.join(QUI, 'pbr_parquet_*.webp')): shutil.copy(f, OUT)
print('scritto', OUT, len(s) // 1024, 'KB')
