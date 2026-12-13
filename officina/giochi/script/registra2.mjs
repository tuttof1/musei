// registra 8 secondi di ogni gioco del sito per gli schermi dei cabinati (barra di navigazione nascosta, inquadrato il gioco)
import { chromium } from 'playwright';
import fs from 'fs';
const G = { semaforo: 'semaforo.html', pannello_luci: 'giochi/pannello_luci.html', casco_nascosto: 'giochi/casco_nascosto.html', che_pista: 'giochi/che_pista.html',
  pilota_misterioso: 'giochi/pilota_misterioso.html', di_piu_di_meno: 'giochi/di_piu_di_meno.html', strada_campione: 'giochi/strada_campione.html', quiz: 'index.html' };
const solo = process.argv[2];
const b = await chromium.launch();
const ctx = await b.newContext({ viewport: { width: 560, height: 420 }, deviceScaleFactor: 1 });
const p = await ctx.newPage();
await p.goto('https://tuttof1.github.io/archivio/404'); await p.evaluate(h => localStorage.setItem('staticrypt_passphrase', h), process.env.CHIAVE_MUSEI);
const nascondi = () => p.addStyleTag({ content: '*{scroll-behavior:auto!important} ' }).then(() => p.evaluate(() => {
  for (const e of document.querySelectorAll('body *')) { const s = getComputedStyle(e); if ((s.position === 'fixed' || s.position === 'sticky') && e.getBoundingClientRect().top > innerHeight * 0.5) e.style.display = 'none'; }
}));
const vaiA = sel => p.evaluate(sel => { const e = typeof sel === 'string' ? document.querySelector(sel) : null; const t = e || [...document.querySelectorAll('h2,h3,div')].find(x => /SFIDA DEL \d/.test(x.innerText || '') && x.children.length < 6); if (t) window.scrollTo(0, t.getBoundingClientRect().top + scrollY - 8); }, sel);
for (const [id, u] of Object.entries(G)) {
  if (solo && id !== solo) continue;
  await p.goto('https://tuttof1.github.io/archivio/gioca/' + u, { waitUntil: 'networkidle' });
  await p.waitForFunction(() => document.body && document.body.innerText.includes('GIOCA'), null, { timeout: 120000 }); await p.waitForTimeout(1200);
  await nascondi();
  if (id === 'semaforo') await vaiA('#gioco'); else if (id === 'quiz') await vaiA('h1'); else await vaiA(null);
  fs.rmSync('fot/' + id, { recursive: true, force: true }); fs.mkdirSync('fot/' + id, { recursive: true });
  const azioni = {
    semaforo: async t => { if (t === 6) { const r = await p.evaluate(() => { const e = document.getElementById('gioco'); const q = e.getBoundingClientRect(); return [q.left + q.width / 2, q.top + q.height / 2]; }); await p.mouse.click(r[0], r[1]); } },
    pilota_misterioso: async t => { if (t === 10) { const i = p.locator('input[type=text],input:not([type])').first(); await i.click().catch(() => {}); await i.type('Lauda', { delay: 60 }).catch(() => {}); } if (t === 30) await p.keyboard.press('Enter').catch(() => {}); if (t === 34) { const o = p.getByText('Niki Lauda').first(); await o.click({ timeout: 800 }).catch(() => {}); } },
    di_piu_di_meno: async t => { if (t === 30) await p.getByText('DI PIÙ', { exact: true }).first().click({ timeout: 800 }).catch(() => {}); },
    quiz: async t => { if (t > 20) await p.evaluate(() => window.scrollBy(0, 4)); },
    strada_campione: async t => { if (t > 30 && t < 70) await p.evaluate(() => window.scrollBy(0, 2)); },
  };
  for (let t = 0; t < 96; t++) {
    if (azioni[id]) await azioni[id](t);
    await p.screenshot({ path: `fot/${id}/${String(t).padStart(3, '0')}.jpg`, type: 'jpeg', quality: 88 });
    await p.waitForTimeout(40);
  }
  console.log('registrato', id);
}
await b.close();
