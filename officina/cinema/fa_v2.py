# cinema-v2: stessa sala della v1, ma sullo schermo c'è la programmazione vera (elenco pubblico dei video dei canali).
# Si parte dalla pagina della v1 già montata (index.html) e si cambiano solo i pezzi che servono; i file cifrati si copiano.
# Uso: python3 fa_v2.py ../../cinema-v1 ../../cinema-v2 PIAZZA_URL
import sys, os, shutil, json
SRC, OUT, PIAZZA = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(SRC):
    if f in ('index.html', 'film.mp4x'): continue          # il film segnaposto non serve più
    shutil.copy(os.path.join(SRC, f), os.path.join(OUT, f))
s = open(os.path.join(SRC, 'index.html'), encoding='utf8').read()
def R(a, b):
    global s
    assert a in s, a[:90]
    s = s.replace(a, b, 1)
R('"piazza":"https://tuttof1.github.io/piazza/piazza-v8/"', '"piazza":' + json.dumps(PIAZZA))
R('"versione":"cinema-v1"', '"versione":"cinema-v2"')
# tasti: «Guarda» al posto di «Proietta»
R('<span id="playT">Proietta</span>', '<span id="playT">Guarda</span>')
R('<div id="piccola"></div>', '<div id="piccola"></div>\n<div id="progSala" hidden><span class="o">Ora in sala</span><b id="progTit"></b><span id="progCan"></span></div>')
R('#comandiSala .pillola{position:static}', '#comandiSala .pillola{position:static}\n'
  '#progSala{position:fixed;left:calc(12px + var(--sa-l, 0px));right:calc(150px + var(--sa-r));bottom:calc(30px + var(--sa-b));z-index:7;background:rgba(20,6,8,.78);color:#fff;border-radius:12px;padding:8px 12px 9px;font-family:"Barlow";line-height:1.2;pointer-events:none}\n'
  '#progSala[hidden]{display:none}#progSala .o{display:block;font-family:"Barlow Condensed";font-weight:700;font-size:12px;letter-spacing:.08em;color:#f1d27a;text-transform:uppercase}\n'
  '#progSala b{display:block;font-size:15px;font-weight:700;margin:2px 0}#progSala #progCan{display:block;font-size:12px;color:#d8c39a}')
# il film segnaposto non si carica più
R('urlFilm = await caricaVideo(DATI.video.film); vidFilm.src = urlFilm; vidFilm.loop = true;', 'PROG.preparaSchermo();   // v2: sullo schermo la programmazione vera')
# tocco sullo schermo e tasto «Guarda»: il video su YouTube in una scheda nuova
R("() => { if (vidFilm.muted) { vidFilm.muted = false; piccola('Audio acceso'); } }", "() => PROG.apri()")
R("$('btnPlay').onclick = () => { clearTimeout(sequenza); proietta(false); };", "$('btnPlay').onclick = () => { PROG.apri(); };")
# «proietta»: si spengono le luci e si apre il sipario sulla locandina in programma (niente film segnaposto)
R("  inProiezione = true; $('playT').textContent = 'Pausa';", "  inProiezione = true;")
R("    SCHERMO.material = matSchermoVideo;\n    try { await vidFilm.play(); } catch (e) { vidFilm.muted = true; vidFilm.play().catch(() => { }); sugg('Tocca lo schermo per sentire l\\'audio'); }",
  "    sugg('Tocca lo schermo o «Guarda» per vedere il video su YouTube', 5200);")
R("function fermaFilm() { inProiezione = false; vidFilm.pause(); $('playT').textContent = 'Proietta'; }", "function fermaFilm() { inProiezione = false; vidFilm.pause(); }")
R("  if (stato !== 'video') { aggiorna(dt, t); disegna(); piazzaEtichetta(); }",
  "  if (stato !== 'video') { aggiorna(dt, t); disegna(); piazzaEtichetta(); }\n  { const vis = (stato === 'seduto' || stato === 'sala') && !!PROG.voce; const ps = $('progSala'); if (ps.hidden === vis) ps.hidden = !vis; }")
# il codice della programmazione (uguale alla piazza: la voce corrente dipende dall'orologio, ogni 8 secondi)
PROGJS = r"""
// ------------------------------------------------------------------ v2 · PROGRAMMAZIONE (elenco pubblico dei video dei canali)
const PROG = { voci: [], voce: null, i: -1, tex: {}, can: null, ctx: null, t: null, mat: null };
{
  const URL_ = 'https://tuttof1.github.io/news-pubblico/cinema_programmazione.json', PASSO = 8000;
  const oggi = () => { const d = new Date(); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); };
  const filtra = j => { const o = oggi(); return (j && Array.isArray(j.voci) ? j.voci : []).filter(v => v && v.video_id && v.link && v.miniatura && (!v.inizio || v.inizio <= o) && (!v.fine || o <= v.fine)).sort((a, b) => (a.ordine || 0) - (b.ordine || 0)); };
  PROG.carica = (async () => {
    let j = null;
    try { const r = await fetch(URL_, { cache: 'no-store' }); if (r.ok) { j = await r.json(); try { localStorage.setItem('tf1_cinema_prog', JSON.stringify(j)); } catch (e) { } } } catch (e) { }
    if (!j) { try { j = JSON.parse(localStorage.getItem('tf1_cinema_prog') || 'null'); } catch (e) { } }
    PROG.voci = filtra(j);
  })();
  PROG.corrente = () => { const n = PROG.voci.length; return n ? PROG.voci[Math.floor(Date.now() / PASSO) % n] : null; };
  const img = v => PROG.tex[v.video_id] || (PROG.tex[v.video_id] = new Promise(res => { const im = new Image(); im.crossOrigin = 'anonymous'; im.onload = () => res(im); im.onerror = () => res(null); im.src = v.miniatura; }));
  const aCapo = (g, t, w) => { const p = String(t).split(' '), r = []; let l = ''; for (const q of p) { const k = l ? l + ' ' + q : q; if (g.measureText(k).width > w && l) { r.push(l); l = q; } else l = k; } if (l) r.push(l); return r; };
  PROG.disegna = async v => {
    if (!PROG.ctx) return; const g = PROG.ctx, W = 1280, H = 720;
    g.fillStyle = '#0d0507'; g.fillRect(0, 0, W, H);
    const im = v ? await img(v) : null; if (v !== PROG.voce) return;
    if (im) g.drawImage(im, 0, im.height * 0.125, im.width, im.height * 0.75, 0, 0, W, H);   // il riquadro 16:9 della miniatura «hq»
    else { g.fillStyle = '#f1d27a'; g.textAlign = 'center'; g.font = '800 120px "Barlow Condensed"'; g.fillText('CINEMA', W / 2, H * 0.45); g.font = '600 52px "Barlow"'; g.fillText('TUTTO F1', W / 2, H * 0.58); }
    if (v) {
      const gr = g.createLinearGradient(0, H * 0.62, 0, H); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(0,0,0,0.85)'); g.fillStyle = gr; g.fillRect(0, H * 0.62, W, H * 0.38);
      g.textAlign = 'left'; g.fillStyle = '#fff'; g.font = '700 50px "Barlow Condensed"'; const r = aCapo(g, v.titolo, W - 96).slice(0, 2);
      r.forEach((t, k) => g.fillText(t, 48, H - 108 + k * 52 - (r.length - 1) * 26));
      g.fillStyle = '#f1d27a'; g.font = '600 30px "Barlow"'; g.fillText(v.canale, 48, H - 34);
    }
    if (PROG.t) PROG.t.needsUpdate = true;
  };
  PROG.preparaSchermo = () => {
    PROG.can = document.createElement('canvas'); PROG.can.width = 1280; PROG.can.height = 720; PROG.ctx = PROG.can.getContext('2d');
    PROG.t = new THREE.CanvasTexture(PROG.can); PROG.t.colorSpace = THREE.SRGBColorSpace; PROG.t.flipY = false;
    PROG.mat = new THREE.MeshBasicMaterial({ map: PROG.t, toneMapped: false });
    if (SCHERMO) SCHERMO.material = PROG.mat;
    PROG.voce = null; PROG.i = -1; gira();
  };
  const gira = () => {
    const v = PROG.corrente(), i = v ? PROG.voci.indexOf(v) : -2; if (i === PROG.i) return; PROG.i = i; PROG.voce = v;
    $('progTit').textContent = v ? v.titolo : ''; $('progCan').textContent = v ? v.canale : '';
    PROG.disegna(v); const n = PROG.voci[(i + 1) % PROG.voci.length]; if (n) img(n);
  };
  PROG.carica.then(() => { gira(); setInterval(() => { if (!PROG.fermo) gira(); }, 500); });
  PROG.apri = () => { const v = PROG.voce || PROG.corrente(); if (v) window.open(v.link, '_blank', 'noopener'); else piccola('Oggi non ci sono video in programma'); };
  PROG.vai = k => { const n = PROG.voci.length; if (!n) return null; PROG.fermo = true; const v = PROG.voci[((k % n) + n) % n]; PROG.voce = v; PROG.i = -3; $('progTit').textContent = v.titolo; $('progCan').textContent = v.canale; PROG.disegna(v); return v.titolo; };
  window.CINEMA_PROG = PROG;
}
"""
R("// ------------------------------------------------------------------ pannelli d'aiuto", PROGJS + "\n// ------------------------------------------------------------------ pannelli d'aiuto")
# crediti: la provenienza dei video
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf8').write(s)
print('cinema-v2 pronto in', OUT)
