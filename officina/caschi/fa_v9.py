# caschi-v8 -> caschi-v9: luce cotta nuova in alta definizione, giorno e sera (tramonto vero di Roma), tasto luna/sole.
# Uso: python3 fa_v9.py cartella_mappe(lm_*_*.webpx + luce.json) [destinazione]
import os, sys, shutil, json, re
MUSEI = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC = os.path.join(MUSEI, 'caschi-v8'); LMD = sys.argv[1]; DST = sys.argv[2] if len(sys.argv) > 2 else os.path.join(MUSEI, 'caschi-v9')
if os.path.exists(DST): shutil.rmtree(DST)
shutil.copytree(SRC, DST, ignore=shutil.ignore_patterns('lm_*.webpx', 'index-originale.html'))
for f in os.listdir(LMD):
    if f.startswith('lm_') and f.endswith('.webpx'): shutil.copy(os.path.join(LMD, f), DST)
LUCE = json.load(open(os.path.join(LMD, 'luce.json')))
p = os.path.join(SRC, 'index.html'); s = open(p).read()
if 'location.replace' in s and len(s) < 2000: s = open(os.path.join(SRC, 'index-originale.html')).read()
def sost(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:80], s.count(a)); s = s.replace(a, b)
sost('"versione": "caschi-v8"', '"versione": "caschi-v9"')
sost('"luce": {"k": 11.5}', '"luce": ' + json.dumps(LUCE))
# tasto giorno/sera nella barra, prima della foto
sost('<button class="tondo" id="btnFoto"', '<button class="tondo" id="btnLuce" aria-label="Giorno o sera"></button><button class="tondo" id="btnFoto"')
# caricamento delle mappe del momento giusto
sost("""  const [g, lmPav, lmPar, lmSof, lmBas] = await Promise.all([
    caricaGLB('./sala.glbx', k => prog(k * 0.7), DATI.mb_sala),
    caricaImg('./lm_pavimento.webpx'), caricaImg('./lm_pareti.webpx'), caricaImg('./lm_soffitto.webpx'), caricaImg('./lm_basi.webpx')]);
  const LM = {}; for (const [k, b] of Object.entries({ pavimento: lmPav, pareti: lmPar, soffitto: lmSof, basi: lmBas })) { const t = trama(b); t.channel = 1; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; LM[k] = t; }
  const L = DATI.luce.k * (parseFloat(parametri.get('luce') || '1') || 1);""",
"""  const [g, LM] = await Promise.all([caricaGLB('./sala.glbx', k => prog(k * 0.7), DATI.mb_sala), caricaLuce(MOMENTO)]);
  const L = kLuce();""")
# ogni materiale con la luce cotta va registrato, così il tasto può cambiare le mappe
sost("if (!cache[k]) cache[k] = new THREE.MeshBasicMaterial({ color: COL[nome] ?? 0xffffff, lightMap: LM[lm], lightMapIntensity: L * (nome === 'scuro' ? 1.0 : 1.0) }); return cache[k];",
     "if (!cache[k]) { cache[k] = new THREE.MeshBasicMaterial({ color: COL[nome] ?? 0xffffff, lightMap: LM[lm], lightMapIntensity: L }); MAT_LUCE.push([cache[k], lm]); } return cache[k];")
sost("proietta(mPav); MAT_PAV.push(mPav);", "proietta(mPav); MAT_PAV.push(mPav); MAT_LUCE.push([mPav, 'pavimento']);")
sost("proietta(mBasTop); MAT_PAV.push(mBasTop);", "proietta(mBasTop); MAT_PAV.push(mBasTop); MAT_LUCE.push([mBasTop, 'basi']);")
sost("const mCupola = new THREE.MeshBasicMaterial({ color: 0xffffff, lightMap: LM.soffitto, lightMapIntensity: L });",
     "const mCupola = new THREE.MeshBasicMaterial({ color: 0xffffff, lightMap: LM.soffitto, lightMapIntensity: L }); MAT_LUCE.push([mCupola, 'soffitto']);")
# modulo giorno/sera, prima della sala
sost("async function costruisciSala(prog) {", r"""// ------------------------------------------------------------------ v9: giorno o sera, segue l'ora vera (alba e tramonto di Roma), il tasto cambia a mano
function soleRoma(d) {
  const r = Math.PI / 180, lat = 41.9, lon = 12.5, n = Math.floor((d - new Date(d.getFullYear(), 0, 0)) / 864e5);
  const g = 2 * Math.PI / 365 * (n - 1 + (d.getHours() - 12) / 24);
  const eot = 229.18 * (0.000075 + 0.001868 * Math.cos(g) - 0.032077 * Math.sin(g) - 0.014615 * Math.cos(2 * g) - 0.040849 * Math.sin(2 * g));
  const decl = 0.006918 - 0.399912 * Math.cos(g) + 0.070257 * Math.sin(g) - 0.006758 * Math.cos(2 * g) + 0.000907 * Math.sin(2 * g) - 0.002697 * Math.cos(3 * g) + 0.00148 * Math.sin(3 * g);
  const ha = Math.acos(Math.cos(90.833 * r) / (Math.cos(lat * r) * Math.cos(decl)) - Math.tan(lat * r) * Math.tan(decl)) / r;
  const mezzodi = 12 - lon / 15 - eot / 60 - d.getTimezoneOffset() / 60;
  return [mezzodi - ha / 15, mezzodi + ha / 15];
}
let MOMENTO = (() => { const p = parametri.get('ora'); if (p === 'giorno' || p === 'sera') return p; const d = new Date(), h = d.getHours() + d.getMinutes() / 60, [alba, tram] = soleRoma(d); return (h >= alba && h < tram) ? 'giorno' : 'sera'; })();
const LMC = { giorno: null, sera: null }, MAT_LUCE = [], LUCI_VIVE = {};
async function caricaLuce(m) {
  if (LMC[m]) return LMC[m];
  const out = {};
  await Promise.all(['pavimento', 'pareti', 'soffitto', 'basi'].map(async g => { const t = trama(await caricaImg('./lm_' + m + '_' + g + '.webpx')); t.channel = 1; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; out[g] = t; }));
  return LMC[m] = out;
}
function kLuce() { return DATI.luce[MOMENTO].k * (parseFloat(parametri.get('luce') || '1') || 1); }
function iconaLuce() {
  const sera = MOMENTO === 'sera', b = $('btnLuce'); if (!b) return;
  b.innerHTML = sera ? '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 14.5A8 8 0 0 1 9.5 4 8 8 0 1 0 20 14.5z"/></svg>'
    : '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4.2"/><path d="M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M4.9 19.1l1.8-1.8M17.3 6.7l1.8-1.8"/></svg>';
  b.title = sera ? 'Sera: tocca per il giorno' : 'Giorno: tocca per la sera';
}
function applicaLuce() {
  const L = LMC[MOMENTO], K = kLuce(), sera = MOMENTO === 'sera';
  for (const [m, g] of MAT_LUCE) { m.lightMap = L[g]; m.lightMapIntensity = K; m.needsUpdate = true; }
  if (LUCI_VIVE.emi) { LUCI_VIVE.emi.intensity = sera ? 0.75 : 0.9; LUCI_VIVE.emi.color.setHex(sera ? 0xffe9cf : 0xfff4e6); LUCI_VIVE.dir.intensity = sera ? 1.1 : 1.3; }
  if (typeof CIELO !== 'undefined' && CIELO && CIELO.isTexture) { CIELO_SERA = CIELO_SERA || new THREE.Color(0x0d1626); }
  for (const o of esterno.children) if (o.material && o.material.color && !o.userData.noRay) { o.userData.c0 = o.userData.c0 ?? o.material.color.getHex(); o.material.color.setHex(sera ? 0x3a4250 : o.userData.c0); }
  iconaLuce(); sporco = true;
}
let CIELO_SERA = null;
async function cambiaLuce() {
  const nuovo = MOMENTO === 'giorno' ? 'sera' : 'giorno';
  if (!LMC[nuovo]) { piccola(nuovo === 'sera' ? 'Arriva la sera…' : 'Arriva la luce del giorno…'); await caricaLuce(nuovo); }
  MOMENTO = nuovo; applicaLuce(); sfondoLuce(); catturaAmbiente();
  piccola(MOMENTO === 'sera' ? 'Sera: luci accese' : 'Luce del giorno'); setTimeout(() => piccola(null), 1800);
}
function sfondoLuce() { if (MOMENTO === 'sera') { CIELO_SERA = CIELO_SERA || new THREE.Color(0x0d1626); if (scene.background === CIELO) scene.background = CIELO_SERA; } else if (scene.background === CIELO_SERA) scene.background = CIELO; }

async function costruisciSala(prog) {""")
# luci vive registrate
sost("""  scene.add(new THREE.HemisphereLight(0xfff4e6, 0x9a9183, 0.9));
  const d = new THREE.DirectionalLight(0xfff1df, 1.3); d.position.set(0, 10, 3); scene.add(d);""",
"""  const h = new THREE.HemisphereLight(0xfff4e6, 0x9a9183, 0.9); scene.add(h);
  const d = new THREE.DirectionalLight(0xfff1df, 1.3); d.position.set(0, 10, 3); scene.add(d); LUCI_VIVE.emi = h; LUCI_VIVE.dir = d;""")
# lo sfondo del piano terra: di sera il cielo diventa notte
sost("scene.background = terra ? CIELO : new THREE.Color(0x1a1a1c);", "scene.background = terra ? (MOMENTO === 'sera' ? (CIELO_SERA = CIELO_SERA || new THREE.Color(0x0d1626)) : CIELO) : new THREE.Color(0x1a1a1c);")
# dopo l'esterno: applica il momento e collega il tasto
sost("vetriNicchie(); teche(); luciCaschi(); costruisciAscensore();", "vetriNicchie(); teche(); luciCaschi(); costruisciAscensore(); applicaLuce(); sfondoLuce(); $('btnLuce').onclick = () => cambiaLuce();")
# API di prova
sost("get alta() { return ALTA; },", "get alta() { return ALTA; }, get momento() { return MOMENTO; }, luce: async m => { if (m !== MOMENTO) await cambiaLuce(); },")
open(os.path.join(DST, 'index.html'), 'w').write(s)
print('fatto', DST, LUCE)
