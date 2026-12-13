# Caschi v2 (versione leggera): dalla pagina della v1 aggiunge solo tasto HD (effetti e riflesso del pavimento), Vista HD e foto.
# uso: python3 patch_caschi.py cartella_v1 cartella_v2 [panorami.json]
import sys, os, json, shutil
v1, v2 = sys.argv[1], sys.argv[2]
pano = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else []
QUI = os.path.dirname(os.path.abspath(__file__))
s = open(os.path.join(v1, 'index.html')).read()
def sost(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
# importmap con gli effetti
sost('"three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}',
     '"three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/","three/examples/jsm/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/","postprocessing":"https://cdn.jsdelivr.net/npm/postprocessing@6.39.6/build/index.js","n8ao":"https://cdn.jsdelivr.net/npm/n8ao@2.1.1/dist/N8AO.js"}}')
# tasti e stile (come la Williams v4)
css = '.tondo.attivo{background:var(--rosso);border-color:var(--rosso);color:#fff}#btnHD b{font-family:"Barlow Condensed";font-weight:700;font-size:15px;letter-spacing:.04em}#btnVista{left:50%;transform:translateX(-50%);bottom:calc(34px + var(--sa-b));background:var(--inchiostro);color:#fff;border-color:var(--inchiostro)}#btnChiudiVista{left:calc(12px + var(--sa-l));top:calc(64px + var(--sa-t));background:var(--inchiostro);color:#fff;border-color:var(--inchiostro)}@media (max-width:640px){#btnVista{bottom:calc(158px + var(--sa-b))}}@media (max-width:440px){#btnFoto{display:none!important}}\n'
sost('</style>\n<script type="importmap">', css + '</style>\n<script type="importmap">')
foto = '<button class="tondo" id="btnFoto" aria-label="Scatta una foto" hidden><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/></svg></button><button class="tondo" id="btnHD" aria-label="Qualità alta" hidden><b>HD</b></button>'
sost('  <button class="tondo" id="btnCrediti"', '  ' + foto + '<button class="tondo" id="btnCrediti"')
vista = '<button class="pillola" id="btnVista" hidden><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>Vista HD</button><button class="pillola" id="btnChiudiVista" hidden><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg>Chiudi vista HD</button>'
sost('<button class="pillola" id="btnGuida"', vista + '<button class="pillola" id="btnGuida"')
# dati: qualità e panorami
sost('const DATI = {"versione": "caschi-v1",', 'const DATI = {"versione": "caschi-v2", "qualita": {"file_foto": "caschi", "forza_riflesso": 0.4}, "panorami": %s,' % json.dumps(pano, ensure_ascii=False))
# il modulo qualità prima dell'avvio
sost('\nasync function avvia() {', '\n' + open(os.path.join(QUI, 'qualita_caschi.js')).read() + '\nasync function avvia() {')
# disegno con effetti / panorama; ridimensionamento; trascinare nella vista HD
sost('  aggiornaVeri(); piazzaEtichetta();\n  renderer.render(scene, camera);', '  aggiornaVeri(); piazzaEtichetta();\n  renderizza();')
sost("function dimensiona() { renderer.setPixelRatio(pr); renderer.setSize(innerWidth, innerHeight, false); camera.aspect = innerWidth / innerHeight; camera.fov = innerWidth < innerHeight ? 72 : 62; camera.updateProjectionMatrix(); sporco = true; }",
     "function dimensiona() { renderer.setPixelRatio(pr); renderer.setSize(innerWidth, innerHeight, false); camera.aspect = innerWidth / innerHeight; camera.fov = innerWidth < innerHeight ? 72 : 62; camera.updateProjectionMatrix(); if (typeof ridimensionaQualita === 'function') try { ridimensionaQualita(); } catch (e) { } sporco = true; }")
sost("  else if (stato === 'libero' || stato === 'giro' || stato === 'fuori') { const k = (camera.fov * Math.PI / 180) / innerHeight * 1.05; yaw += dx * k; pitch = clamp(pitch + dy * k, -0.7, 0.9); sporco = true; }",
     "  else if (stato === 'libero' || stato === 'giro' || stato === 'fuori' || stato === 'pano') { const k = (camera.fov * Math.PI / 180) / innerHeight * 1.05; yaw += dx * k; pitch = clamp(pitch + dy * k, stato === 'pano' ? -1.1 : -0.7, stato === 'pano' ? 1.1 : 0.9); sporco = true; }")
sost("window.museoPronto = true;", "riflessoCaschi(); avviaQualita();\n    window.museoPronto = true;")
sost("  apriVisore: slug => apriVisore(CONT.caschi[slug]), porte: impostaPorte\n};",
     "  apriVisore: slug => apriVisore(CONT.caschi[slug]), porte: impostaPorte,\n  apriPanorama: id => apriPanorama(DATI.panorami.find(p => p.id === id)), chiudiPanorama, get pano() { return PANO.attivo; }, get vistaVicina() { return PANO.vicino && PANO.vicino.id; }, get alta() { return ALTA; }, get effetti() { return !!PP; }, scene, renderer, aggiornaVeri\n};")
os.makedirs(v2, exist_ok=True)
for f in os.listdir(v1):
    a, b = os.path.join(v1, f), os.path.join(v2, f)
    if f == 'index.html': continue
    if os.path.isdir(a): shutil.copytree(a, b, dirs_exist_ok=True)
    else: shutil.copy(a, b)
open(os.path.join(v2, 'index.html'), 'w').write(s)
print('caschi v2 scritto', len(s))
