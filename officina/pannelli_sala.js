function aCapo(x, t, w) { const p = String(t).split(' '), r = []; let l = ''; for (const q of p) { const k = l ? l + ' ' + q : q; if (x.measureText(k).width > w && l) { r.push(l); l = q; } else l = k; } if (l) r.push(l); return r; }
function disegnaPannello(d) { return (x, W, H) => {
  const S = DATI.stile;
  x.fillStyle = d.fondo || S.fondo; x.fillRect(0, 0, W, H);
  const larga = W / H > 3.2, piccola = Math.max(W, H) < 700 || d.grande;
  if (larga) {                                      // fasce dei titoli
    x.fillStyle = S.accento; x.fillRect(0, H * 0.9, W, H * 0.1);
    x.fillStyle = S.titolo; x.textBaseline = 'middle'; x.textAlign = 'left';
    x.font = `700 ${H * 0.5}px ${S.font_titolo || '"Barlow Condensed"'}`; x.fillText(S.maiuscole === false ? d.t : d.t.toUpperCase(), H * 0.4, H * 0.42);
    if (d.s) { x.fillStyle = S.testo2; x.font = `500 ${H * 0.2}px "Barlow"`; x.textAlign = 'right'; x.fillText(d.s, W - H * 0.4, H * 0.45); }
    return;
  }
  const M_ = W * 0.06; let y = H * 0.06;
  x.fillStyle = S.accento; x.fillRect(0, 0, W, H * 0.018);
  x.textAlign = 'left'; x.textBaseline = 'top'; x.fillStyle = S.titolo;
  let fs = H * (piccola ? 0.13 : 0.085); x.font = `700 ${fs}px ${S.font_titolo || '"Barlow Condensed"'}`;
  for (const r of aCapo(x, S.maiuscole === false ? d.t : d.t.toUpperCase(), W - 2 * M_)) { x.fillText(r, M_, y); y += fs * 1.05; }
  if (d.s) { y += fs * 0.15; fs = H * (piccola ? 0.085 : 0.048); x.font = `600 ${fs}px "Barlow Condensed"`; x.fillStyle = S.accento; for (const r of aCapo(x, d.s.toUpperCase(), W - 2 * M_)) { x.fillText(r, M_, y); y += fs * 1.1; } }
  y += H * 0.03;
  if (d.barre) {
    const mx = Math.max(...d.barre.map(b => b[1])) || 1, n = d.barre.length, hh = (H * 0.9 - y) / n, lw = W * 0.28;
    d.barre.forEach((b, i) => {
      const yy = y + i * hh; x.fillStyle = S.testo; x.font = `600 ${hh * 0.56}px "Barlow Condensed"`; x.textBaseline = 'middle'; x.fillText(b[0], M_, yy + hh / 2);
      const bw = (W - 2 * M_ - lw - W * 0.1) * b[1] / mx; x.fillStyle = b[2] || S.accento; x.fillRect(M_ + lw, yy + hh * 0.2, Math.max(bw, 2), hh * 0.6);
      x.fillStyle = S.testo; x.font = `700 ${hh * 0.56}px "Barlow Condensed"`; x.fillText(String(b[1]), M_ + lw + bw + W * 0.015, yy + hh / 2);
    });
    return;
  }
  if (d.colori) {
    const n = d.colori.length, hh = Math.min((H * 0.9 - y) / n, H * (piccola ? 0.16 : 0.12));
    d.colori.forEach((c, i) => { const yy = y + i * hh; x.fillStyle = c[0]; x.beginPath(); x.arc(M_ + hh * 0.35, yy + hh / 2, hh * 0.34, 0, 7); x.fill(); x.fillStyle = '#111'; x.beginPath(); x.arc(M_ + hh * 0.35, yy + hh / 2, hh * 0.2, 0, 7); x.fill();
      x.fillStyle = S.testo; x.font = `600 ${hh * 0.5}px "Barlow Condensed"`; x.textBaseline = 'middle'; x.fillText(c[1], M_ + hh * 0.95, yy + hh / 2); });
    y += n * hh + H * 0.02;
  }
  if (d.righe) {
    fs = H * (piccola ? 0.07 : 0.044); x.font = `500 ${fs}px "Barlow"`; x.textBaseline = 'top';
    for (const riga of d.righe) {
      const [a, b] = Array.isArray(riga) ? riga : [null, riga];
      if (a) { x.fillStyle = S.accento; x.font = `700 ${fs * 1.05}px "Barlow Condensed"`; x.fillText(a, M_, y); y += fs * 1.15; x.font = `500 ${fs}px "Barlow"`; }
      x.fillStyle = S.testo; for (const r of aCapo(x, b, W - 2 * M_)) { if (y > H - fs * 1.6) break; x.fillText(r, M_, y); y += fs * 1.25; }
      y += fs * 0.45; if (y > H - fs * 1.6) break;
    }
  }
  if (d.link || d.html) { x.fillStyle = S.testo2; x.font = `600 ${H * (piccola ? 0.055 : 0.03)}px "Barlow Condensed"`; x.textBaseline = 'bottom'; x.textAlign = 'right'; x.fillText(d.link ? 'TOCCA PER APRIRE' : 'TOCCA PER LEGGERE', W - M_, H * 0.975); }
}; }
const DIS = new Proxy({}, { get: (_, id) => CONT && CONT.pannelli[id] ? disegnaPannello(CONT.pannelli[id]) : undefined });
