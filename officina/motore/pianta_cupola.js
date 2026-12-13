//@@SCATOLA
// riflessi "proiettati" sulla scatola della cupola (una sola per tutte le zone, centrata sulla zona)
function scatolaSala(k) {
  const c = DATI.centri[k];
  return { pos: new THREE.Vector3(c[0], 2.4, c[1]), min: new THREE.Vector3(-DATI.A, 0, DATI.OZ - DATI.B), max: new THREE.Vector3(DATI.A, DATI.HD, DATI.OZ + DATI.B) };
}
//@@SALONEDI
// la cupola è una sala sola; le «sale» sono le tre zone di luce (blu 2005-2013 a sinistra, rossa 2014-2021 in fondo, gialla 2022-2026 a destra)
function angoloZona(p) { let a = Math.atan2((p.z - DATI.OZ) / DATI.B, p.x / DATI.A) * 180 / Math.PI; if (a < 0) a += 360; return a; }
function salonedi(p) { const a = angoloZona(p), [c1, c2] = DATI.confini; return (a >= 90 && a < c1) ? 's1' : (a >= c1 || a < c2) ? 's2' : 's3'; }
const salaGeo = () => 's1';
//@@VICINANZA
// nella cupola si vede tutto: le vetture arrivano zona per zona e non si tolgono mai dalla memoria
function distanzaSala() { return 0; }
function controllaVicinanza(now) {
  if (now - ultimoControllo < 500) return; ultimoControllo = now;
  if (!coda.s1Fatto) return;
  const ora = salonedi(posaAttuale().p);
  if (ora !== salaAttuale && envSala[ora]) { salaAttuale = ora; scene.environment = envSala[ora]; sporco = true; }
}
//@@MOVIMENTO
// si cammina dentro l'ellisse, lontano dalla vetrata (dove stanno gli schermi): margine DATI.margine
const EA = DATI.A - DATI.margine, EB = DATI.B - DATI.margine;
function dentroArea(x, z, k, m) { return (x / (EA - m)) ** 2 + ((z - DATI.OZ) / (EB - m)) ** 2 <= 1; }
function dentroSala(q, m = RAGGIO + 0.2) { return dentroArea(q.x, q.z, null, m); }
function sistema(q) {
  const m = RAGGIO + 0.2;
  for (let it = 0; it < 4; it++) {
    for (const [x, z, r] of OST) { const dx = q.x - x, dz = q.z - z, d = Math.hypot(dx, dz); if (d < r) { if (d < 1e-4) q.x = x + r; else { q.x = x + dx / d * r; q.z = z + dz / d * r; } } }
    for (const [x, z, r] of OST_VANO) { const dx = q.x - x, dz = q.z - z, d = Math.hypot(dx, dz); if (d < r) { if (d < 1e-4) q.x = x + r; else { q.x = x + dx / d * r; q.z = z + dz / d * r; } } }
    for (const nome in DATI.posti) fuoriPedana(nome, q, MARGINE_PED);
    const ex = q.x / (EA - m), ez = (q.z - DATI.OZ) / (EB - m), r = Math.hypot(ex, ez);
    if (r > 1) { q.x /= r; q.z = DATI.OZ + (q.z - DATI.OZ) / r; }
  }
  return !inOstacolo(q);
}
//@@PERCORSO
function ostacoli() { return Object.values(DATI.posti).map(p => [p.x, p.z, (p.forma === 'cerchio' ? p.r : p.w / 2) + 0.7]).concat((DATI.ostacoli || []).map(([x, z, r]) => [x, z, r + 0.5])); }
function dentroSalaPunto(m) { const ex = m.x / (EA - 0.8), ez = (m.z - DATI.OZ) / (EB - 0.8), r = Math.hypot(ex, ez); if (r > 1) { m.x /= r; m.z = DATI.OZ + (m.z - DATI.OZ) / r; } }
function percorso(a, b) { return percorsoDentro(a, b, 's1'); }
