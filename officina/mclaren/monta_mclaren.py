# Monta il museo McLaren v3: parte dalla pagina della v2 (stesso motore, stesse schede) e aggiunge il «salto di qualità»
# del Williams v4 (qualita_mclaren.js): materiali veri, arredo cotto, ostacoli, tasto HD, riflesso del pavimento, vernice, Vista HD, foto.
# Uso: python3 monta_mclaren.py cartella_v2 cartella_cottura_webp cartella_uscita
import json, re, sys, os, math
V2, COT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
QUI = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(V2, 'index.html'), encoding='utf8').read()
def sost(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:120]); t = t.replace(a, b)

# ------------------------------------------------------------------ testa: import, stile e bottoni (come nel Williams v4)
IM = '{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.min.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}'
sost(IM, '{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.min.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/","three/examples/jsm/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/","postprocessing":"https://cdn.jsdelivr.net/npm/postprocessing@6.39.6/build/index.js","n8ao":"https://cdn.jsdelivr.net/npm/n8ao@2.1.1/dist/N8AO.js"}}')
CSS = ('#btnHD b{font-family:"Barlow Condensed";font-weight:700;font-size:15px;letter-spacing:.04em}'
       '#btnVista{left:50%;transform:translateX(-50%);bottom:calc(34px + var(--sa-b));background:var(--inchiostro);color:#fff;border-color:var(--inchiostro)}'
       '#btnChiudiVista{left:calc(12px + var(--sa-l));top:calc(64px + var(--sa-t));background:var(--inchiostro);color:#fff;border-color:var(--inchiostro)}'
       '@media (max-width:640px){#btnVista{bottom:calc(158px + var(--sa-b))}}@media (max-width:440px){#btnFoto{display:none!important}}')
i = t.index('</style>'); t = t[:i] + CSS + t[i:]
BTN = ('<button class="tondo" id="btnFoto" aria-label="Scatta una foto" hidden><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/></svg></button>'
       '<button class="tondo" id="btnHD" aria-label="Qualità alta" hidden><b>HD</b></button>')
sost('<button class="tondo" id="btnPodcast"', BTN + '<button class="tondo" id="btnPodcast"')
VB = ('<button class="pillola" id="btnVista" hidden><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>Vista HD</button>'
      '<button class="pillola" id="btnChiudiVista" hidden><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg>Chiudi vista HD</button>')
sost('<button class="pillola" id="btnGuida"', VB + '<button class="pillola" id="btnGuida"')

# ------------------------------------------------------------------ DATI: luce nuova, qualità, arredo, ostacoli, schermi, panorami
i = t.index('const DATI = ') + 13; j = t.index(';\n', i)
D = json.loads(t[i:j])
luce = json.load(open(os.path.join(COT, 'luce_info.json')))
ESP = float(os.environ.get('ESP', '0.3'))
D['luce'] = {'k': round(math.pi / luce['scala'] * ESP, 4), 'scala': luce['scala']}
D['qualita'] = True; D['pbr'] = {k: True for k in ('s1', 's2', 's3')}; D['arredo'] = {k: True for k in ('s1', 's2', 's3')}; D['geo'] = {k: k for k in ('s1', 's2', 's3')}
ost = []
for k in ('s1', 's2', 's3'): ost += json.load(open(os.path.join(COT, f'{k}_ostacoli.json')))
D['ostacoli'] = ost
D['colori'] = {'guadagno_arredo': float(os.environ.get('GARR', '1.15')), 'forza_riflesso': float(os.environ.get('FRIF', '0.5')), 'riflessi': 0.8}
D['schermo'] = {'s1': ['foto_071e.webp', 'foto_d112.webp', 'foto_5efa.webp', 'foto_5827.webp', 'foto_4fb1.webp', 'foto_119f.webp', 'foto_dc30.webp', 'foto_f086.webp'],
                's2': ['foto_17a8.webp', 'foto_fa7b.webp', 'foto_74fc.webp', 'foto_ea9e.webp', 'foto_d428.webp', 'foto_c404.webp', 'foto_738d.webp', 'foto_156b.webp'],
                's3': ['foto_5330.webp', 'foto_e200.webp', 'foto_0cb4.webp', 'foto_448b.webp', 'foto_472b.webp', 'foto_6774.webp']}
pan = os.path.join(COT, 'panorami.json')
D['panorami'] = json.load(open(pan)) if os.path.exists(pan) else []
t = t[:i] + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + t[j:]

# ------------------------------------------------------------------ sala: materiali veri e arredo dopo la costruzione
sost("  sala.add(g.scene);\n  for (const [nome, p] of Object.entries(DATI.posti)) {",
     "  sala.add(g.scene);\n  await materialiVeri(k, { pav: mPav, muro: mMuro, col: mCol, leggio: mLeggio });\n  await arredoSala(k);\n  for (const [nome, p] of Object.entries(DATI.posti)) {")
# vetture: vernice lucida (solo con la qualità alta)
sost("    root.traverse(o => { if (o.isMesh) { o.frustumCulled = true; if (o.material) o.material.envMapIntensity = 1.0; } });\n    root.scale.setScalar(s.scala || 1);",
     "    root.traverse(o => { if (o.isMesh) { o.frustumCulled = true; if (o.material) o.material.envMapIntensity = 1.0; } });\n    vernice(root);\n    root.scale.setScalar(s.scala || 1);")
# effetti e riflesso al posto del semplice render; ridimensionamento
sost("  piazzaEtichetta();\n  renderer.render(scene, camera);", "  piazzaEtichetta();\n  renderizza();")
sost("  renderer.setPixelRatio(pr); renderer.setSize(w, h, false);\n  sporco = true;\n}", "  renderer.setPixelRatio(pr); renderer.setSize(w, h, false); if (typeof ridimensionaQualita === 'function' && typeof PP !== 'undefined') ridimensionaQualita();\n  sporco = true;\n}")
# ostacoli dell'arredo: per il joystick (OST) e per la visita guidata (ostacoli)
sost("const OST = [...Object.values(DATI.posti).map(p => [p.leggio[0], p.leggio[1], 0.32 + RAGGIO])];",
     "const OST = [...Object.values(DATI.posti).map(p => [p.leggio[0], p.leggio[1], 0.32 + RAGGIO]), ...(DATI.ostacoli || []).map(([x, z, r]) => [x, z, r + RAGGIO])];")
sost("function ostacoli() { return Object.values(DATI.posti).map(p => [p.x, p.z, (p.forma === 'cerchio' ? p.r : p.w / 2) + 0.7]); }",
     "function ostacoli() { return [...Object.values(DATI.posti).map(p => [p.x, p.z, (p.forma === 'cerchio' ? p.r : p.w / 2) + 0.7]), ...(DATI.ostacoli || []).map(([x, z, r]) => [x, z, r + 0.6])]; }")
# etichette nascoste con la vista HD
sost("function mostraEtichetta(s) {\n  vicina = s;", "function mostraEtichetta(s) {\n  if (window.__pano) s = null;\n  vicina = s;")
# visita guidata: il volo evita l'arredo
sost("function percorso(a, b) {", "function percorsoBase(a, b) {")
PA = open(os.path.join(os.path.dirname(QUI), 'mclaren', 'percorso_arredo.js'), encoding='utf8').read() + "function restaDentro(q) { dentroSalaPunto(q, salonedi(q)); }\n"
sost("\nfunction posaAttuale() {", "\n" + PA + "function posaAttuale() {")
# qualità: dopo il ciclo, prima dell'avvio
Q = open(os.path.join(QUI, 'qualita_mclaren.js'), encoding='utf8').read()
sost("\nasync function avvia() {", "\n" + Q + "\nasync function avvia() {")
# comandi per le prove
sost("window.museo = {", "window.museo = {\n  vistaHD: id => { const p = (DATI.panorami || []).find(q => q.id === id); if (p) { pos.set(p.x, OCCHI, p.z); stato = 'libero'; return apriPanorama(p); } }, chiudiVistaHD: () => chiudiPanorama(), get arredo() { return DATI.ostacoli.length; }, get nSchede() { return SCHEDE.length; },")
sost('<title>Museo McLaren · Tutto F1</title>', '<title>Museo McLaren · Tutto F1</title>')
# crediti: materiali e modelli Poly Haven (CC0) dell'arredo
sost("finestra('<h2>Crediti</h2>", "finestra('<h2>Crediti</h2><p><b>Materiali e arredo</b>: texture e modelli di <a href=\"https://polyhaven.com\" target=\"_blank\" rel=\"noopener\">Poly Haven</a> (intonaco e resina, attrezzi da officina, piante), licenza CC0. Luce e panorami calcolati con Blender.</p>")
os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf8').write(t)
print('scritto', OUT, len(t), 'k =', D['luce']['k'], 'ostacoli', len(ost), 'panorami', len(D['panorami']))
