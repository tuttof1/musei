# Monta la v2 di un museo «a sale e piani» (Brawn GP, Mai vincitrici): parte dall'index.html della v1 e aggiunge
# la qualità del Museo Williams v4 (materiali veri, arredo cotto, effetti, riflessi, vista HD, foto, ostacoli).
# Uso: python3 monta.py v1/index.html uscita/index.html extra.json contenuti.js
import json, re, sys, os
QUI = os.path.dirname(os.path.abspath(__file__))
src, dst, extra_f, cont_f = sys.argv[1:5]
s = open(src, encoding='utf8').read()
extra = json.load(open(extra_f, encoding='utf8'))

def sost(vecchio, nuovo, n=1):
    global s
    c = s.count(vecchio)
    assert c == n, f'trovato {c} volte (attese {n}): {vecchio[:90]!r}'
    s = s.replace(vecchio, nuovo)

# ---- librerie degli effetti (come il Williams v4)
sost('"three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"',
     '"three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/","three/examples/jsm/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/","postprocessing":"https://cdn.jsdelivr.net/npm/postprocessing@6.39.6/build/index.js","n8ao":"https://cdn.jsdelivr.net/npm/n8ao@2.1.1/dist/N8AO.js"')
# ---- tasti: HD e foto in testata, «Vista HD» e «Chiudi vista HD»; stile come il Williams v4; etichette nascoste nella vista HD
sost('<button class="tondo" id="btnAscensore"',
     '<button class="tondo" id="btnHD" aria-label="Qualità alta" hidden><b>HD</b></button>\n  <button class="tondo" id="btnFoto" aria-label="Scatta una foto" hidden><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/></svg></button>\n  <button class="tondo" id="btnAscensore"')
sost('<div id="joy" hidden>',
     '<button class="pillola" id="btnVista" hidden><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>Vista HD</button>\n<button class="pillola" id="btnChiudiVista" hidden><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg>Chiudi vista HD</button>\n<div id="joy" hidden>')
sost('</style>', '#btnHD b{font-family:"Barlow Condensed";font-weight:700;font-size:15px;letter-spacing:.04em}#btnHD.attivo{background:var(--inchiostro,#1b1b1b);color:#fff}'
     '#btnVista{left:50%;transform:translateX(-50%);bottom:calc(34px + var(--sa-b));background:var(--inchiostro,#1b1b1b);color:#fff;border-color:var(--inchiostro,#1b1b1b)}'
     '#btnChiudiVista{left:calc(12px + var(--sa-l));top:calc(64px + var(--sa-t));background:var(--inchiostro,#1b1b1b);color:#fff;border-color:var(--inchiostro,#1b1b1b)}'
     '@media (max-width:640px){#btnVista{bottom:calc(158px + var(--sa-b))}}@media (max-width:440px){#btnFoto{display:none!important}}'
     'body.vistaHD #etichetta,body.vistaHD #pianoNome,body.vistaHD #info{display:none!important}</style>', 1)
# ---- dati nuovi (luce, arredo, ostacoli, panorami, foto dello schermo)
m = re.search(r'\nconst DATI = (\{.*?\});\n', s)
D = json.loads(m.group(1)); D.update(extra.get('DATI', {}))
s = s[:m.start()] + '\nconst DATI = ' + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ';\n' + s[m.end():]
# ---- le scritte disegnate su canvas restano in memoria normale (le canvas accelerate possono perdere il disegno quando la memoria scarseggia)
sost("import * as THREE from 'three';\n", "import * as THREE from 'three';\n{ const g = HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext = function (t, o) { if (t === '2d') o = Object.assign({ willReadFrequently: true }, o || {}); return g.call(this, t, o); }; }\n")
# ---- le parti nuove, prima della seconda parte del motore
qual = open(os.path.join(QUI, 'qualita_sale.js'), encoding='utf8').read()
cont = open(cont_f, encoding='utf8').read()
sost('// =================================================================== MOTORE (parte 2)', qual + '\n' + cont + '\n// =================================================================== MOTORE (parte 2)')
# ---- materiali veri prima del primo livello; arredo di ogni livello; effetti al caricamento
sost("    const k0 = MUSEO.primoLivello || 0;\n", "    const k0 = MUSEO.primoLivello || 0;\n    await preparaPBR();\n")
sost("  sala.add(g.scene);\n  for (const [nome, p] of Object.entries(DATI.posti)) {", "  sala.add(g.scene);\n  registraLuce(k, LM, Object.values(cache));\n  if (NL === 1) await alzaLivello(k);\n  for (const [nome, p] of Object.entries(DATI.posti)) {")
for n in ('pavimento', 'pareti', 'pedane', 'soffitto'): sost(f"caricaTex(f('lm_{n}.webp'))", f"caricaTex(f('lm_{n}' + LMSUF + '.webp'))")
sost("    await costruisciLivello(k0, k => avanz(16 + k * 30));\n", "    await costruisciLivello(k0, k => avanz(16 + k * 30));\n    if (NL > 1) { avanz(40, 'Arredo e luce in alta definizione…'); await alzaLivello(k0); if (k0 + 1 < NL) alzaLivello(k0 + 1, true); }\n")
sost("    if (d > MUSEO.vicini + 1 && coda['L' + j] && !serve) scaricaLivello(j);", "    if (d > MUSEO.vicini && coda['L' + j] && !serve) scaricaLivello(j);   // v2: in memoria solo le vetture della sala e delle vicine")
sost("  if (k !== livAttuale && envLiv[k]) { livAttuale = k;", "  gestisciMemoria(k, tappa);\n  if (k !== livAttuale && envLiv[k]) { livAttuale = k;")
sost("if (!PROVA) requestAnimationFrame(ciclo);\navvia();", "if (!PROVA) requestAnimationFrame(ciclo);\navvia().then(() => avviaQualita());")
# ---- disegno con gli effetti e il riflesso; dimensioni; vernice lucida; metallo mai oltre 0,5
sost("  piazzaEtichetta();\n  renderer.render(scene, camera);", "  piazzaEtichetta();\n  renderizza();")
sost("applicaOffset(); renderer.setPixelRatio(pr); renderer.setSize(w, h, false); sporco = true;", "applicaOffset(); renderer.setPixelRatio(pr); renderer.setSize(w, h, false); if (typeof ridimensionaQualita === 'function') ridimensionaQualita(); sporco = true;")
sost("    sistemaMateriali(root, s.metal ?? 0.5);\n", "    sistemaMateriali(root, Math.min(0.5, s.metal ?? 0.5)); vernice(root);\n")
sost("      if (/mirror|specch|chrome|cromo/.test(n)) continue;\n", "")
# ---- nella vista HD si gira lo sguardo col dito
sost("} else if (stato === 'libero' || stato === 'giro' || stato === 'pannello') {", "} else if (stato === 'libero' || stato === 'giro' || stato === 'pannello' || stato === 'pano') {")
sost("pitch = clamp(pitch + dy * k, stato === 'pannello' ? -1.0 : -0.75, stato === 'pannello' ? 1.0 : 0.75); sporco = true;",
     "pitch = clamp(pitch + dy * k, stato === 'pannello' || stato === 'pano' ? -1.0 : -0.75, stato === 'pannello' || stato === 'pano' ? 1.0 : 0.75); sporco = true;")
# ---- la visita guidata non attraversa l'arredo
sost("function ostacoli(quota) { return Object.values(DATI.posti).filter(p => Math.abs(p.y - quota) < 0.8).map(p => [p.x, p.z, (p.forma === 'cerchio' ? p.r : p.w / 2) + 0.7]); }",
     "function ostacoli(quota) { return Object.values(DATI.posti).filter(p => Math.abs(p.y - quota) < 0.8).map(p => [p.x, p.z, (p.forma === 'cerchio' ? p.r : p.w / 2) + 0.7]).concat(CERCHI.filter(c => quota > c[3] - 0.4 && quota < c[4] + 0.4).map(c => [c[0], c[1], c[2] + 0.45])); }")
if "      pts.push(b.clone());\n      return new THREE.CatmullRomCurve3(pts, false, 'centripetal');" in s:
    sost("      pts.push(b.clone());\n      return new THREE.CatmullRomCurve3(pts, false, 'centripetal');",
         "      pts.push(b.clone());\n      return new THREE.CatmullRomCurve3(aggira(pts, qa), false, 'centripetal');")
sost("  return new THREE.CatmullRomCurve3([a.clone(), m, b.clone()], false, 'centripetal');\n}",
     "  return new THREE.CatmullRomCurve3(aggira([a.clone(), m, b.clone()], qa), false, 'centripetal');\n}")
# ---- la telecamera di «osserva» si ferma prima dell'arredo (lavagne, schermi, vetrine...)
sost("    for (const n of peds) if (n !== ped && bordoPedana(n, px, pz) < 0.25) return t - 0.15;\n  }\n  return 14;",
     "    for (const n of peds) if (n !== ped && bordoPedana(n, px, pz) < 0.25) return t - 0.15;\n    for (const c of CERCHI) if (c[2] >= 0.35 && quota > c[3] - 0.4 && quota < c[4] + 0.4 && Math.hypot(px - c[0], pz - c[1]) < c[2] + 0.35) return t - 0.15;\n  }\n  return 14;")
# ---- per le prove: le tappe della visita, la telecamera, gli ostacoli
sost("  joy(x, y) { joy.x = x; joy.y = y; }\n};", "  joy(x, y) { joy.x = x; joy.y = y; },\n  schede: SCHEDE, CERCHI, alza: alzaLivello, scarica: scaricaLivello, abbassa: abbassaLivello, LUCE_LIV, ARR, get camera() { return [camera.position.x, camera.position.y, camera.position.z]; }\n};")
# ---- crediti e titolo
for v, n in extra.get('sostituzioni', []): sost(v, n)
s = s.replace('<title>', '<title>', 1)
os.makedirs(os.path.dirname(dst), exist_ok=True)
open(dst, 'w', encoding='utf8').write(s)
print('scritto', dst, len(s))
