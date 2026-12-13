# Dal motore «a livelli» (Renault, Vincitrici) al motore «a sale» sullo stesso piano, collegate da varchi (come la McLaren),
# con i file 3D cifrati con la chiave dell'archivio (AES-GCM; la chiave nasce dalla password già salvata dall'archivio).
# uso: python3 patch_sale.py  -> scrive motore_a_sale.js e motore_b_sale.js
import os
QUI = os.path.dirname(os.path.abspath(__file__))
def sost(t, a, b, n=1):
    c = t.count(a)
    assert c == n, ('trovato %d volte invece di %d:' % (c, n), a[:90])
    return t.replace(a, b)

A = open(os.path.join(QUI, 'motore_a.js')).read()
A = sost(A, "// Motore dei musei su più livelli (Tutto F1).", "// Motore dei musei a SALE sullo stesso piano, collegate da varchi (Tutto F1), con i file 3D cifrati.\n// Derivato dal motore su più livelli (Renault, Vincitrici).")
A = sost(A, "function caricaGLB(url, prog, mb) { return new Promise((ok, ko) => loader.load(url, ok, e => { if (!prog) return; if (e.total) prog(e.loaded / e.total); else if (mb) prog(Math.min(0.99, e.loaded / (mb * 1048576))); }, ko)); }",
"""// ------------------------------------------------------------------ file 3D cifrati (stessa chiave dell'archivio: la password non è scritta da nessuna parte)
let CHIAVE = null;
const SALE_ARCHIVIO = 'cbd1226a5660d77224790cfa7681e40a';
async function chiaveDa(h) { const d = await crypto.subtle.digest('SHA-256', new TextEncoder().encode('tuttof1-musei:' + h)); return crypto.subtle.importKey('raw', d, 'AES-GCM', false, ['decrypt']); }
async function decifra(buf) { return crypto.subtle.decrypt({ name: 'AES-GCM', iv: new Uint8Array(buf, 0, 12) }, CHIAVE, new Uint8Array(buf, 12)); }
async function scarica(url, prog, mb) {
  const r = await fetch(url); if (!r.ok) throw new Error(url + ': ' + r.status);
  const tot = +r.headers.get('content-length') || (mb ? mb * 1048576 : 0);
  if (!r.body || !r.body.getReader) return r.arrayBuffer();
  const rd = r.body.getReader(), parti = []; let n = 0;
  for (;;) { const { done, value } = await rd.read(); if (done) break; parti.push(value); n += value.length; if (prog && tot) prog(Math.min(0.99, n / tot)); }
  const b = new Uint8Array(n); let o = 0; for (const p of parti) { b.set(p, o); o += p.length; } return b.buffer;
}
function caricaGLB(url, prog, mb) { return (async () => { const buf = await decifra(await scarica(url.replace(/\\.glb$/, '.cif'), prog, mb)); return await new Promise((ok, ko) => loader.parse(buf, './', ok, ko)); })(); }
async function pbkdf2(pw, salt, it, hash) {
  const k = await crypto.subtle.importKey('raw', new TextEncoder().encode(pw), 'PBKDF2', false, ['deriveBits']);
  const b = await crypto.subtle.deriveBits({ name: 'PBKDF2', hash, iterations: it, salt: new TextEncoder().encode(salt) }, k, 256);
  return [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join('');
}
async function hashArchivio(pw) { let h = await pbkdf2(pw, SALE_ARCHIVIO, 1000, 'SHA-1'); h = await pbkdf2(h, SALE_ARCHIVIO, 14000, 'SHA-256'); return pbkdf2(h, SALE_ARCHIVIO, 585000, 'SHA-256'); }
async function provaChiave(h) { try { CHIAVE = await chiaveDa(h); const t = new TextDecoder().decode(await decifra(await scarica('./verifica.cif'))); return t === 'tuttof1-musei'; } catch (e) { CHIAVE = null; return false; } }
async function sblocca() {
  let h = null; try { h = localStorage.getItem('staticrypt_passphrase'); } catch (e) { }
  if (h && await provaChiave(h)) return;
  const v = document.createElement('div'); v.id = 'chiaveMuseo';
  v.style.cssText = 'position:fixed;inset:0;z-index:60;background:#f8f6ee;display:flex;align-items:center;justify-content:center;padding:24px;font-family:Barlow,system-ui,sans-serif';
  v.innerHTML = '<form style="max-width:340px;width:100%;text-align:center"><div style="font:700 26px Barlow Condensed,sans-serif;letter-spacing:.04em;margin-bottom:10px">ARCHIVIO TUTTO F1</div>' +
    '<p style="color:#5b5850;margin:0 0 16px">Il museo è privato. Scrivi la password dell\\'archivio (quella del codice QR del libro).</p>' +
    '<input type="password" autocomplete="current-password" style="width:100%;box-sizing:border-box;font-size:18px;padding:12px;border:1px solid #bbb;border-radius:10px">' +
    '<button style="margin-top:12px;width:100%;font:600 18px Barlow Condensed,sans-serif;letter-spacing:.06em;padding:12px;border:0;border-radius:10px;background:#1b1b1b;color:#fff">ENTRA</button>' +
    '<p class="m" style="color:#b3121a;min-height:1.2em;margin:10px 0 0"></p></form>';
  document.body.appendChild(v);
  await new Promise(fine => {
    const f = v.querySelector('form'), inp = v.querySelector('input'), m = v.querySelector('.m');
    f.onsubmit = async e => {
      e.preventDefault(); m.style.color = '#5b5850'; m.textContent = 'Controllo…';
      const hh = await hashArchivio(inp.value);
      if (await provaChiave(hh)) { try { localStorage.setItem('staticrypt_passphrase', hh); } catch (e2) { } v.remove(); fine(); }
      else { m.style.color = '#b3121a'; m.textContent = 'Password sbagliata, riprova.'; }
    };
    setTimeout(() => inp.focus(), 50);
  });
}""")
A = sost(A, "const livelloDiY = y => { let b = 0; for (let k = 0; k < NL; k++) if (y >= DATI.livelli[k] - 1.0) b = k; return b; };",
"""const livelloDiY = y => 0;      // un solo piano: tutte le sale sono a quota 0
// la sala in cui si trova un punto (le sale sono rettangoli lungo x: [x0, x1, z0, z1])
const salaDi = (x, z) => { let b = 0, bd = 1e9; DATI.sale.forEach((s, k) => { const dx = Math.max(s[0] - x, 0, x - s[1]), dz = Math.max(s[2] - z, 0, z - s[3]), d = Math.hypot(dx, dz); if (d < bd - 1e-6) { bd = d; b = k; } }); return b; };""")
open(os.path.join(QUI, 'motore_a_sale.js'), 'w').write(A)

B = open(os.path.join(QUI, 'motore_b.js')).read()
B = sost(B, """  const y0 = Y(k), y1 = DATI.soffitti ? DATI.soffitti[k] : Y(k) + 7;
  BP['L' + k] = { pos: new THREE.Vector3(DATI.dim[0] / 2, y0 + 2.4, DATI.dim[1] / 2), min: new THREE.Vector3(0, y0, 0), max: new THREE.Vector3(DATI.dim[0], y1, DATI.dim[1]) };""",
"""  const y0 = Y(k), y1 = DATI.soffitti ? DATI.soffitti[k] : Y(k) + 7, sl = DATI.sale[k];
  BP['L' + k] = { pos: new THREE.Vector3((sl[0] + sl[1]) / 2, y0 + 2.4, (sl[2] + sl[3]) / 2), min: new THREE.Vector3(sl[0], y0, sl[2]), max: new THREE.Vector3(sl[1], y1, sl[3]) };""")
B = sost(B, "  const p = posaAttuale().p, k = livelloDiY(p.y - 1.0);", "  const p = posaAttuale().p, k = salaDi(p.x, p.z);")
B = sost(B, "  const px = 1.028, pz = 0.86, n = NL, hp = 0.5 + n * 0.135;", "  const FERM = MUSEO.fermate || [...Array(NL).keys()];\n  const px = 1.028, pz = 0.86, n = FERM.length, hp = 0.5 + n * 0.135;")
B = sost(B, "  for (let k = NL - 1, i = 0; k >= 0; k--, i++) tasto(k, ytop - 0.33 - i * 0.135);", "  FERM.slice().reverse().forEach((k, i) => tasto(k, ytop - 0.33 - i * 0.135));")
B = sost(B, "    const yc = cabina.position.y; let lv = -1; for (let j = 0; j < NL; j++) if (yc >= Y(j) - 1.5) lv = j;",
         "    const yc = cabina.position.y; let lv = -1; for (const j of (MUSEO.fermate || [...Array(NL).keys()])) if (yc >= Y(j) - 1.5) lv = j;")
# l'ascensore da un'altra sala: si torna con la dissolvenza (non si vola attraverso i muri)
B = sost(B, "$('btnAscensore').onclick = () => { if (stato === 'libero') chiamaAscensore(); else",
         "$('btnAscensore').onclick = () => { if (stato === 'libero' && salaDi(pos.x, pos.z) === 0) chiamaAscensore(); else if (stato === 'libero') { $('velo').classList.add('vis'); setTimeout(() => { guida = null; inCabina(0); setTimeout(() => $('velo').classList.remove('vis'), 80); }, 480); } else")
# i voli tra una sala e l'altra passano dai varchi
B = sost(B, """  const m = a.clone().add(b).multiplyScalar(0.5);
  for (let it = 0; it < 4; it++) {""", """  const sa = salaDi(a.x, a.z), sb = salaDi(b.x, b.z);
  if (sa !== sb && MUSEO.varchi) {
    const pts = [a.clone()], passo = sb > sa ? 1 : -1, yy = Math.max(Math.min(a.y, b.y), OCCHI + 0.2);
    for (let k = sa; k !== sb; k += passo) { const v = MUSEO.varchi[passo > 0 ? k : k - 1]; pts.push(new THREE.Vector3(v[0] - passo * 4, yy, v[1]), new THREE.Vector3(v[0] + passo * 4, yy, v[1])); }
    pts.push(b.clone()); return new THREE.CatmullRomCurve3(pts, false, 'centripetal');
  }
  const m = a.clone().add(b).multiplyScalar(0.5);
  for (let it = 0; it < 4; it++) {""")
B = sost(B, "  volo = { curva, t: 0, dur: clamp(0.9 + L * 0.1, 1.0, 5.0), da, a, poi };", "  volo = { curva, t: 0, dur: clamp(0.9 + L * 0.1, 1.0, 7.0), da, a, poi };")

# un posto con il pannello diventa una vettura cambiando una riga (glb: null -> glb: 'nome'): la scheda del pannello resta valida
B = sost(B, "  if (r.glb) { s.tipo = 'auto';", "  if (r.glb && !s.modello) { const t = (s.titolo || '').split(' · '); s.modello = t[0]; s.anno = t[1] || ''; s.piloti = s.leggio || []; s.breve = s.etichetta; s.soloHtml = true; }\n  if (r.glb) { s.tipo = 'auto';")
B = sost(B, "  if (s.tipo === 'auto') {\n    h += '<p class=\"gira\">", "  const fonteMod = m => m ? ' Modello 3D: ' + m[1] + (m[0].startsWith('http') ? '' : ' (Sketchfab)') + ', ' + m[3] + (m[2] ? '; ' + m[2] : '') + '.' : '';\n  if (s.tipo === 'auto' && s.soloHtml) h += s.html + '<p class=\"fonte\">' + fonteMod(s.mod) + '</p>';\n  else if (s.tipo === 'auto') {\n    h += '<p class=\"gira\">")
B = sost(B, "Object.values(MOD).map(([id, aut, nota, lic, nome]) => '<a href=\"https://sketchfab.com/3d-models/' + id + '\"", "Object.entries(MOD).filter(([g]) => COLLEZIONE.some(c => c.glb === g)).map(([g, v]) => v).map(([id, aut, nota, lic, nome]) => '<a href=\"' + (id.startsWith('http') ? id : 'https://sketchfab.com/3d-models/' + id) + '\"")
# prima di tutto la chiave
B = sost(B, "    avanz(4, 'Caratteri…');", "    avanz(2, 'Chiave dell\\'archivio…'); await sblocca();\n    avanz(4, 'Caratteri…');")
open(os.path.join(QUI, 'motore_b_sale.js'), 'w').write(B)
print('ok')
