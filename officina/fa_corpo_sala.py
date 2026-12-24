# Ricava la pagina generica delle sale (corpo_sala.html) da quella dell'info point.
import sys
s = open('infopoint/corpo_infopoint.html').read()
def R(a, b):
    global s
    assert a in s, a[:90]
    s = s.replace(a, b, 1)
R('/* ---------- info point ---------- */', '/* ---------- sala ---------- */')
R('<span class="titolo">Info point</span>', '<span class="titolo" id="titoloSala">Sala</span>')
R("Entra nell'info point</button>", "<span id=\"tEntra\">Entra</span></button>")
R('<div class="m">INFO POINT</div>', '<div class="m" id="cTitolo">SALA</div>')
R('<div class="s">Risultati, calendario, meteo e biglietti della Formula 1</div>', '<div class="s" id="cSotto"></div>')
R("<p>L'info point usa la stessa password", "<p>La sala usa la stessa password")
R("Questo telefono non riesce a mostrare l\\'info point in 3D", "Questo telefono non riesce a mostrare la sala in 3D")
a = s.index("    if (nome === 'rosso_luce' || nome === 'pannello' || nome === 'schermo') {"); b = s.index("    } else if (nome === 'nero' || nome === 'acciaio') {")
s = s[:a] + """    if (DATI.emissivi[nome]) {
      const [g_, s_] = DATI.emissivi[nome];
      m = new THREE.MeshBasicMaterial({ color: new THREE.Color(...g_) }); EMISSIVI.push([m, new THREE.Color(...g_), new THREE.Color(...s_)]);
""" + s[b:]
R("    } else if (nome === 'nero' || nome === 'acciaio') {\n      m = new THREE.MeshStandardMaterial({ color: C[nome], metalness: 0.5, roughness: nome === 'nero' ? 0.42 : 0.3, envMapIntensity: 0.9 });",
  "    } else if (DATI.metalli[nome]) {\n      const d_ = DATI.metalli[nome]; m = new THREE.MeshStandardMaterial({ color: C[nome], metalness: d_[0], roughness: d_[1], envMapIntensity: 0.9 });")
R("const nomiTrame = ['legno'];", "const nomiTrame = [...new Set(Object.values(DATI.trame).map(d => d.trama))];")
a = s.index("const NOMI_TOTEM ="); b = s.index("function creaSchermi() {")
s = s[:a] + open('pannelli_sala.js').read() + s[b:]
R("    const f = tot ? DIS.totem(tot) : DIS[id]; if (!f) continue;", "    const f = DIS[id]; if (!f) continue;")
R("    o.userData.schermo = tot ? 'totem_' + tot : id; CLIC.push(o); sala.add(o);", "    o.userData.schermo = id; CLIC.push(o); sala.add(o);")
R("    const id = s_.id, tot = id.startsWith('totem_') ? id.slice(6) : null;", "    const id = s_.id;")
R("  const k = SCH.conto; if (k) { k.f(k.tela.getContext('2d'), k.tela.width, k.tela.height); k.t.needsUpdate = true; sporco = true; }", "")
a = s.index("async function apri(id) {"); b = s.index("// ------------------------------------------------------------------ stato e movimento")
s = s[:a] + """async function apri(id) {
  const d = CONT.pannelli[id]; if (!d) return;
  finestra('<h2>' + E(d.t) + '</h2>' + (d.s ? '<div class="ip-sez">' + E(d.s) + '</div>' : '') + (d.html || ''));
}
""" + s[b:]
R("function nomeSchermo(id) { return id.startsWith('totem_') ? NOMI_TOTEM[id.slice(6)] : { notizie: 'Le notizie dell\\'info point', conto: 'Prossimo Gran Premio', mappa: 'Mappa della piazza', elenco: 'I musei della piazza' }[id] || ''; }",
  "function nomeSchermo(id) { const d = CONT.pannelli[id]; return d ? (d.n || d.t) : ''; }")
R("const pos = new THREE.Vector3(0, OCCHI, 5.15);", "const pos = new THREE.Vector3(0, OCCHI, DATI.ingresso.fuori);")
R("function davanti() { pos.set(0, OCCHI, 5.2);", "function davanti() { pos.set(0, OCCHI, DATI.ingresso.fuori);")
R("    pos.z = lerp(a.z0, 2.75, k);", "    pos.z = lerp(a.z0, DATI.ingresso.dentro, k);")
R("  dentro() { $('btnEntra').hidden = true; pos.set(0, OCCHI, 2.75);", "  dentro() { $('btnEntra').hidden = true; pos.set(0, OCCHI, DATI.ingresso.dentro);")
R("window.infopointPronto = true;", "window.salaPronto = true;")
R("window.infopoint = {", "window.sala = {")
R("a.download = 'tutto-f1-info-point.jpg'", "a.download = 'tutto-f1-' + DATI.versione + '.jpg'")
R("avanz(8, 'I dati dell\\'info point…');", "avanz(8, 'I dati della sala…');")
R("avanz(10, 'Il padiglione…');", "avanz(10, 'La sala…');")
R("'Errore nel caricamento dell\\'info point: '", "'Errore nel caricamento della sala: '")
R("// Info point (Tutto F1), v1.", "// Sala interna (Tutto F1): base comune agli interni della piazza.")
R("const DATI = /*@DATI@*/;", "const DATI = /*@DATI@*/;\n{ const t = DATI.testi; document.getElementById('titoloSala').textContent = t.titolo; document.getElementById('tEntra').textContent = t.entra; document.getElementById('cTitolo').textContent = t.carica; document.getElementById('cSotto').textContent = t.sotto; }")
R("const PRIMO = new Date(DATI.primo_gp.quando).getTime();", "")
R("  const cube = new THREE.CubeCamera(0.1, 60,", "  const cube = new THREE.CubeCamera(0.1, 80,")
R("cube.position.set(0, 2.0, 0);", "cube.position.set(0, DATI.cubo_y || 2.0, 0);")
R("'Giorno: luce dalle vetrate'", "'Luce del giorno'")
open('corpo_sala.html', 'w').write(s)
print('ok', len(s))
