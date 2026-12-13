// ------------------------------------------------------------------ MAI VINCITRICI v2: i disegni sull'arredo (stendardi, lavagne, pannelli) e gli schermi
// I dati delle squadre sono quelli della v1 (SQUADRE: Jolpica-F1, scaricati il 12/12/2026, e Wikipedia inglese).
// Per ogni sala, quattro stendardi con il miglior risultato delle squadre della sala (le migliori per primo).
const STENDARDI_MV = [
  ['fittipaldi', 'toleman', 'leyton', 'larrousse'],
  ['arrows', 'prost', 'footwork', 'minardi'],
  ['toyota', 'bar', 'jaguar', 'super_aguri'],
  ['force_india', 'sauber', 'super_aguri', 'lotus_racing'],
  ['sauber', 'force_india', 'marussia', 'caterham'],
  ['aston_martin', 'haas', 'audi', 'caterham']
];
// le lavagne dei box: un momento vero della sala (pilota, posizione, gara)
const LAVAGNE_MV = {
  0: ['SEN', 'P2', 'MONACO', '1984'],          // Ayrton Senna, Toleman, 2° a Monaco 1984
  1: ['PAT', 'P2', 'SVEZIA', '1978'],          // Riccardo Patrese, Arrows, 2° in Svezia 1978
  3: ['FIS', 'P2', 'BELGIO', '2009']           // Giancarlo Fisichella, Force India, 2° in Belgio 2009
};
const PANNELLI_MV = {
  T_pannello_kers: ['KERS', 'Recupero di energia in frenata', ['Dal 2011 (come nel 2009): quando l\'auto frena, un motore elettrico recupera energia e la mette in una batteria.', 'Il pilota la usa premendo un tasto: 60 kW in più per circa 6,7 secondi a giro.']],
  T_pannello_drs: ['DRS', 'L\'ala posteriore che si apre', ['Dal 2011: sui rettilinei indicati, il flap dell\'ala posteriore si apre e l\'auto va più veloce perché ha meno resistenza.', 'In gara si può aprire solo se si è a meno di un secondo dall\'auto davanti.']],
  T_pannello_ibrido: ['IBRIDO', 'La power unit dal 2014', ['Motore V6 turbo da 1,6 litri e due motori elettrici: MGU-K (in frenata) e MGU-H (sul turbo); l\'energia va nella batteria.', 'Dal 2026 non c\'è più l\'MGU-H e la parte elettrica arriva a 350 kW.']]
};
function chiRighe(q) { return q.chi.split(';').map(t => t.trim()).filter(Boolean).slice(0, 2).flatMap(t => t.includes(':') ? [t.split(':')[0].trim(), t.split(':').slice(1).join(':').trim()] : [t]); }
function disegnoArredo(nome) {
  let m;
  if ((m = nome.match(/^T_stendardo_(\d)_(\d)$/))) {
    const k = +m[1], q = SQUADRE[STENDARDI_MV[k][+m[2]]], c = COL[k];
    return disegnoTex(640, 1240, (g, W, H) => {
      g.fillStyle = '#fbfaf6'; g.fillRect(0, 0, W, H);
      g.fillStyle = c; g.fillRect(0, 0, W, 34); g.fillRect(0, H - 34, W, 34);
      g.textAlign = 'center'; g.fillStyle = INCH; let fs = 92; g.font = '700 ' + fs + 'px "Barlow Condensed"'; while (g.measureText(q.nome.toUpperCase()).width > W - 70 && fs > 50) { fs -= 4; g.font = '700 ' + fs + 'px "Barlow Condensed"'; }
      g.fillText(q.nome.toUpperCase(), W / 2, 150);
      g.fillStyle = GRIGIO; g.font = '500 38px "Barlow"'; g.fillText(q.anni.replace(/ \(.*\)/, ''), W / 2, 210);
      g.fillStyle = INCH; g.font = '600 40px "Barlow Condensed"'; g.letterSpacing = '6px'; g.fillText('MIGLIOR RISULTATO', W / 2, 330); g.letterSpacing = '0px';
      g.fillStyle = c; g.font = '700 ' + (q.grande.length > 2 ? 250 : 300) + 'px "Barlow Condensed"'; g.fillText(q.grande, W / 2, 610);
      g.fillStyle = INCH; g.font = '600 44px "Barlow Condensed"'; g.fillText(q.best.toUpperCase(), W / 2, 700);
      g.fillStyle = '#2b2a26'; g.font = '500 38px "Barlow"'; let y = 790; for (const r of chiRighe(q)) { y = a_capo_c(g, r, W / 2, y, W - 80, 46) + 50; }
      g.fillStyle = c; g.font = '600 30px "Barlow Condensed"'; g.letterSpacing = '6px'; g.fillText('LE MAI VINCITRICI', W / 2, H - 70);
    });
  }
  if ((m = nome.match(/^T_lavagna_(\d)$/))) {
    const r = LAVAGNE_MV[+m[1]] || ['', '', '', ''], c = COL[+m[1]];
    return disegnoTex(420, 600, (g, W, H) => {
      g.fillStyle = '#121212'; g.fillRect(0, 0, W, H);
      g.textAlign = 'center'; g.fillStyle = c; g.font = '700 120px "Barlow Condensed"'; g.fillText(r[0], W / 2, 140);
      g.fillStyle = '#ffffff'; g.font = '700 150px "Barlow Condensed"'; g.fillText(r[1], W / 2, 310);
      g.font = '600 60px "Barlow Condensed"'; g.fillText(r[2], W / 2, 420); g.fillStyle = c; g.fillText(r[3], W / 2, 500);
    });
  }
  if (PANNELLI_MV[nome]) {
    const [tit, sotto, righe] = PANNELLI_MV[nome], c = COL[nome === 'T_pannello_ibrido' ? 5 : 4];
    return disegnoTex(700, 950, (g, W, H) => {
      g.fillStyle = '#fbfaf6'; g.fillRect(0, 0, W, H); g.fillStyle = c; g.fillRect(0, 0, W, 22); g.fillRect(40, 70, 10, 130);
      g.fillStyle = INCH; g.font = '700 130px "Barlow Condensed"'; g.fillText(tit, 70, 180);
      g.fillStyle = c; g.font = '600 44px "Barlow Condensed"'; g.fillText(sotto.toUpperCase(), 44, 270);
      g.fillStyle = '#2b2a26'; g.font = '500 36px "Barlow"'; let y = 350; for (const r of righe) { y = a_capo(g, r, 44, y, W - 80, 46) + 26; }
      g.fillStyle = GRIGIO; g.font = '500 22px "Barlow"'; g.fillText('Fonte: regolamenti FIA, Wikipedia inglese', 44, H - 40);
    });
  }
  return disegnoTex(64, 64, (g, W, H) => { g.fillStyle = '#ffffff'; g.fillRect(0, 0, W, H); });
}
// ---- schermi: in ogni sala una scheda per squadra (anni, miglior risultato, chi), poi la sala; il simulatore con un circuito disegnato da noi
function schermoDi(nome, k) {
  if (nome.startsWith('S_sim')) return schermoSim(+nome.slice(-1));
  const qui = [...new Set(RIGHE.filter(r => r.posto[1] === String(k + 1)).map(r => r.squadra))];
  const slides = [{ kicker: SALE[k].nome, titolo: SALE[k].titolo, righe: [SALE[k].testo] }]
    .concat(qui.map(sq => { const q = SQUADRE[sq]; return { kicker: 'In Formula 1: ' + q.anni.replace(/ \(.*\)/, ''), titolo: q.nome.toUpperCase(), grande: q.grande, righe: ['Miglior risultato: ' + q.best.toLowerCase() + '.', q.chi + '.'], fonte: FONTE }; }));
  return schermoGrafico('S' + k, slides, COL[k]);
}
const SIM = [];
function schermoSim(i) {
  if (SIM[i]) return SIM[i];
  const t = disegnoTex(1024, 576, (g, W, H) => {
    g.fillStyle = '#0a0c10'; g.fillRect(0, 0, W, H);
    if (i === 1) {   // il centro: la strada vista dal pilota, con i cordoli
      const gr = g.createLinearGradient(0, 0, 0, H * 0.45); gr.addColorStop(0, '#6f93c4'); gr.addColorStop(1, '#c9dcef'); g.fillStyle = gr; g.fillRect(0, 0, W, H * 0.45);
      g.fillStyle = '#3d6b35'; g.fillRect(0, H * 0.45, W, H * 0.55);
      g.fillStyle = '#3a3a3c'; g.beginPath(); g.moveTo(W * 0.47, H * 0.45); g.lineTo(W * 0.53, H * 0.45); g.lineTo(W * 0.95, H); g.lineTo(W * 0.05, H); g.closePath(); g.fill();
      for (let j = 0; j < 9; j++) { const a = j / 9, b = (j + 0.5) / 9; g.fillStyle = j % 2 ? '#ffffff' : '#d01818';
        for (const s of [-1, 1]) { g.beginPath(); g.moveTo(W * (0.5 + s * (0.03 + 0.42 * a)), H * (0.45 + 0.55 * a)); g.lineTo(W * (0.5 + s * (0.03 + 0.42 * b)), H * (0.45 + 0.55 * b)); g.lineTo(W * (0.5 + s * (0.06 + 0.46 * b)), H * (0.45 + 0.55 * b)); g.lineTo(W * (0.5 + s * (0.06 + 0.46 * a)), H * (0.45 + 0.55 * a)); g.fill(); } }
      g.fillStyle = '#ffffff'; g.font = '700 46px "Barlow Condensed"'; g.textAlign = 'center'; g.fillText('SIMULATORE', W / 2, 60);
    } else {        // ai lati: un circuito inventato e i tempi del giro di prova
      g.strokeStyle = COL[5]; g.lineWidth = 10; g.lineJoin = 'round'; g.beginPath();
      [[0.15, 0.7], [0.2, 0.25], [0.45, 0.2], [0.55, 0.45], [0.8, 0.3], [0.88, 0.62], [0.6, 0.78], [0.35, 0.62], [0.15, 0.7]].forEach(([x, y], j) => j ? g.lineTo(W * x, H * y) : g.moveTo(W * x, H * y)); g.stroke();
      g.fillStyle = '#ffffff'; g.font = '600 34px "Barlow Condensed"'; g.fillText(i === 0 ? 'CIRCUITO DI PROVA' : 'GIRO DI PROVA', 40, 60);
      g.fillStyle = 'rgba(255,255,255,.6)'; g.font = '500 24px "Barlow"'; g.fillText('disegno Tutto F1', 40, H - 30);
    }
  });
  SIM[i] = t; return t;
}
