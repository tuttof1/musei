//@@SCATOLA
// riflessi "proiettati" sulla scatola della sala (capannone: un rettangolo per sala)
function scatolaSala(k) {
  const s = DATI.sale[k];
  return { pos: new THREE.Vector3(0, 2.4, (s.z0 + s.z1) / 2), min: new THREE.Vector3(-DATI.XH, 0, s.z1), max: new THREE.Vector3(DATI.XH, DATI.HE, s.z0) };
}
//@@SALONEDI
// in quale sala è un punto (il confine è a metà del muro tra due sale)
function salonedi(p) { for (const k of SALE) if (p.z > DATI.sale[k].z1 - DATI.T / 2) return k; return SALE[SALE.length - 1]; }
const salaGeo = p => p.salone || salonedi(p);
//@@VICINANZA
// distanza (in metri, lungo il capannone) tra il visitatore e la sala k: 0 se ci si è dentro
function distanzaSala(p, k) { const s = DATI.sale[k]; if (p.z <= s.z0 && p.z >= s.z1) return 0; return p.z > s.z0 ? p.z - s.z0 : s.z1 - p.z; }
function controllaVicinanza(now) {
  if (now - ultimoControllo < 500) return; ultimoControllo = now;
  if (!coda.s1Fatto) return;
  const p = posaAttuale().p;
  const tappa = guida !== null ? SCHEDE[guida] : null;
  for (const k of SALE) {
    const d = distanzaSala(p, k), serve = tappa && tappa.salone === k;
    if (d < 14 && !coda[k] && SALONE_PRONTO[k]) chiediSalone(k);
    if (d > 20 && coda[k] && !serve) scaricaSalone(k);
  }
  const ora = salonedi(p);
  if (ora !== salaAttuale && envSala[ora]) { salaAttuale = ora; scene.environment = envSala[ora]; sporco = true; }
}
//@@MOVIMENTO
// i muri tra le sale (con il varco al centro): [faccia verso la sala prima, faccia verso la sala dopo]
const MURI = SALE.slice(0, -1).map((k, i) => [DATI.sale[k].z1, DATI.sale[SALE[i + 1]].z0]);
const ZMAX = DATI.sale[SALE[0]].z0, ZMIN = DATI.sale[SALE[SALE.length - 1]].z1;
function nelVarco(x, z, m) { for (const w of MURI) if (z < w[0] + m && z > w[1] - m) return w; return null; }
// dentro il museo (k = null) o dentro la sala k
function dentroArea(x, z, k, m) {
  if (Math.abs(x) > DATI.XH - m) return false;
  const s = k ? DATI.sale[k] : null, z0 = s ? s.z0 : ZMAX, z1 = s ? s.z1 : ZMIN;
  if (z > z0 - m || z < z1 + m) return false;
  if (!k) { const w = nelVarco(x, z, m); if (w && Math.abs(x) > VW - m) return false; }
  return true;
}
function dentroSala(q, m = RAGGIO + 0.2) { return dentroArea(q.x, q.z, null, m); }
function sistema(q) {
  const m = RAGGIO + 0.2;
  for (let it = 0; it < 4; it++) {
    for (const [x, z, r] of OST) { const dx = q.x - x, dz = q.z - z, d = Math.hypot(dx, dz); if (d < r) { if (d < 1e-4) q.x = x + r; else { q.x = x + dx / d * r; q.z = z + dz / d * r; } } }
    for (const [x, z, r] of OST_VANO) { const dx = q.x - x, dz = q.z - z, d = Math.hypot(dx, dz); if (d < r) { if (d < 1e-4) q.x = x + r; else { q.x = x + dx / d * r; q.z = z + dz / d * r; } } }
    for (const nome in DATI.posti) fuoriPedana(nome, q, MARGINE_PED);
    q.x = clamp(q.x, -DATI.XH + m, DATI.XH - m); q.z = clamp(q.z, ZMIN + m, ZMAX - m);
    const w = nelVarco(q.x, q.z, m);
    if (w) {
      if (Math.abs(q.x) <= VW - m + 0.001) q.x = clamp(q.x, -VW + m, VW - m);         // nel varco: si passa solo al centro
      else q.z = q.z > (w[0] + w[1]) / 2 ? w[0] + m : w[1] - m;                    // contro il muro: si resta nella propria sala
    }
  }
  return !inOstacolo(q);
}
//@@PERCORSO
function ostacoli() { return Object.values(DATI.posti).map(p => [p.x, p.z, (p.forma === 'cerchio' ? p.r : p.w / 2) + 0.7]).concat((DATI.ostacoli || []).map(([x, z, r]) => [x, z, r + 0.5])); }
function dentroSalaPunto(m, k) { const s = DATI.sale[k]; m.x = clamp(m.x, -DATI.XH + 0.8, DATI.XH - 0.8); m.z = clamp(m.z, s.z1 + 0.8, s.z0 - 0.8); }
function percorso(a, b) {
  const ka = SALE.indexOf(salonedi(a)), kb = SALE.indexOf(salonedi(b));
  if (ka !== kb) {   // da una sala all'altra: si passa dal centro dei varchi
    const y = (a.y + b.y) / 2, pts = [a.clone()], dir = Math.sign(kb - ka);
    let prec = a;
    for (let k = ka; k !== kb; k += dir) {
      const w = MURI[Math.min(k, k + dir)];
      const p1 = new THREE.Vector3(0, y, dir > 0 ? w[0] + 3.5 : w[1] - 3.5), p2 = new THREE.Vector3(0, y, dir > 0 ? w[1] - 3.5 : w[0] + 3.5);
      pts.push(...percorso(prec, p1).points.slice(1, -1), p1, p2); prec = p2;
    }
    pts.push(...percorso(prec, b).points.slice(1));
    return new THREE.CatmullRomCurve3(pts, false, 'centripetal');
  }
  return percorsoDentro(a, b, SALE[ka]);
}
