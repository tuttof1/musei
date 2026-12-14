// Foto di prova della pagina (telefono e PC) con Playwright
import { chromium } from 'playwright';
const [, , url, pref = '/tmp/pr'] = process.argv;
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required', '--ignore-gpu-blocklist'] });
for (const [nome, vp] of [['tel', { width: 412, height: 915, deviceScaleFactor: 2 }], ['pc', { width: 1440, height: 810, deviceScaleFactor: 1 }]]) {
  if (process.env.SOLO && process.env.SOLO !== nome) continue;
  const p = await b.newPage({ viewport: { width: vp.width, height: vp.height }, deviceScaleFactor: vp.deviceScaleFactor, isMobile: nome === 'tel', hasTouch: nome === 'tel' });
  const err = []; p.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') err.push(m.text().slice(0, 200)); }); p.on('pageerror', e => err.push('PAGEERR ' + e.message));
  await p.goto(url + (process.env.HASH || '')); await p.waitForFunction(() => window.museoPronto || document.getElementById('errore').style.display === 'flex', null, { timeout: 180000 });
  await p.waitForTimeout(2500);
  await p.screenshot({ path: `${pref}_${nome}_foyer1.png`, timeout: 120000 });
  await p.evaluate(() => { const c = CINEMA.cam; c.x = 3.0; c.z = 1.0; c.yaw = -0.45; });
  await p.waitForTimeout(800); await p.screenshot({ path: `${pref}_${nome}_foyer2.png`, timeout: 120000 });
  await p.evaluate(() => { const c = CINEMA.cam; c.x = -2.5; c.z = 11.0; c.yaw = -2.2; });
  await p.waitForTimeout(800); await p.screenshot({ path: `${pref}_${nome}_foyer3.png`, timeout: 120000 });
  if (process.env.SOLOFOYER) { console.log(nome, 'errori:', JSON.stringify(err.slice(0, 12))); await p.close(); continue; }
  await p.evaluate(async () => { await CINEMA.salaPronta; });
  await p.evaluate(() => CINEMA.siediti(true)); await p.waitForTimeout(2500); await p.screenshot({ path: `${pref}_${nome}_sala_acc.png`, timeout: 120000 });
  await p.waitForTimeout(6000); await p.evaluate(() => { CINEMA.ANIM.mix = 0.999; CINEMA.ANIM.sip = 0.999; }); await p.waitForTimeout(2500); await p.screenshot({ path: `${pref}_${nome}_sala_pro.png`, timeout: 120000 });
  await p.evaluate(() => { CINEMA.alzati(); const c = CINEMA.cam; c.x = 7.5; c.z = 22.8; c.yaw = -2.3; c.pitch = 0.15; });
  await p.waitForTimeout(1200); await p.screenshot({ path: `${pref}_${nome}_sala_lato.png`, timeout: 120000 });
  console.log(nome, 'errori:', JSON.stringify(err.slice(0, 12)));
  await p.close();
}
await b.close();
