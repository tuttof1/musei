// ------------------------------------------------------------------ visita guidata: il volo gira intorno all'arredo (panche, vetrine, podio, box...)
// Il percorso di prima viene campionato ogni 60 cm; i punti che toccano l'arredo vengono spinti fuori e il tratto viene lisciato.
function evitaArredo(curva) {
  const O = DATI.ostacoli || []; if (!O.length) return curva;
  const n = Math.max(6, Math.ceil(curva.getLength() / 0.6)), P = curva.getSpacedPoints(n);
  const tocca = q => O.some(([x, z, r]) => Math.hypot(q.x - x, q.z - z) < r + 0.5);
  let serve = false;
  for (let i = 1; i < P.length - 1; i++) if (tocca(P[i])) { serve = true; break; }
  if (!serve) return curva;
  const mosso = new Set();
  for (let it = 0; it < 40; it++) {
    for (let i = 1; i < P.length - 1; i++) {
      const q = P[i];
      for (const [x, z, r] of O) {
        const R = r + 0.6, dx = q.x - x, dz = q.z - z, d = Math.hypot(dx, dz);
        if (d < R) { mosso.add(i); if (d > 1e-4) { q.x = x + dx / d * R; q.z = z + dz / d * R; } else q.x += R; }
      }
    }
    if (it < 30) for (let i = 1; i < P.length - 1; i++) if (mosso.has(i)) { const a = P[i - 1], b = P[i + 1]; P[i].x = P[i].x * 0.7 + (a.x + b.x) * 0.15; P[i].z = P[i].z * 0.7 + (a.z + b.z) * 0.15; }
  }
  for (const i of mosso) restaDentro(P[i]);
  const scelti = P.filter((_, i) => i === 0 || i === P.length - 1 || i % 2 === 0);
  return new THREE.CatmullRomCurve3(scelti, false, 'centripetal');
}
function percorso(a, b) { return evitaArredo(percorsoBase(a, b)); }
