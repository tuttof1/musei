// ------------------------------------------------------------------ BRAWN GP v2: i disegni sull'arredo (stendardi, lavagna, cartellino) e lo schermo
// Dati verificati su Jolpica-F1 (stagione 2009, classifiche e arrivi) e Wikipedia inglese «Brawn GP» / «2009 Formula One World Championship».
const GIALLO_B = '#d7f20a', NERO_B = '#151515';
const STENDARDI_B = [
  ['1', 'CAMPIONE DEL MONDO PILOTI 2009', ['Jenson Button', '95 punti', '6 vittorie', '4 pole position']],
  ['1', 'CAMPIONE DEL MONDO COSTRUTTORI 2009', ['Brawn GP', '172 punti', '8 vittorie', '15 podi']],
  ['6', 'VITTORIE DI JENSON BUTTON', ['Australia', 'Malesia', 'Bahrein', 'Spagna', 'Monaco', 'Turchia']],
  ['2', 'VITTORIE DI RUBENS BARRICHELLO', ['Europa (Valencia)', 'Italia (Monza)', '', '8 vittorie', 'in 17 gare']]
];
function disegnoArredo(nome) {
  if (nome.startsWith('T_stendardo_')) {
    const [num, tit, righe] = STENDARDI_B[+nome.slice(12)];
    return disegnoTex(640, 1100, (g, W, H) => {
      g.fillStyle = '#ffffff'; g.fillRect(0, 0, W, H);
      g.fillStyle = GIALLO_B; g.fillRect(0, 0, W, 30); g.fillStyle = NERO_B; g.fillRect(0, H - 30, W, 30);
      g.textAlign = 'center'; g.fillStyle = NERO_B; g.font = '700 300px "Barlow Condensed"'; g.fillText(num, W / 2, 380);
      g.fillStyle = '#5e7000'; g.font = '700 52px "Barlow Condensed"'; a_capo_c(g, tit, W / 2, 480, W - 90, 58);
      g.fillStyle = NERO_B; g.font = '500 44px "Barlow"'; righe.forEach((r, i) => g.fillText(r, W / 2, 690 + i * 58));
      g.font = 'italic 800 40px "Barlow Condensed"'; g.fillStyle = NERO_B; g.letterSpacing = '6px'; g.fillText('BRAWN GP', W / 2, H - 60);
    });
  }
  if (nome === 'T_lavagna_0') {   // la lavagna dei box della prima gara: Button primo in Australia, 58 giri
    return disegnoTex(420, 600, (g, W, H) => {
      g.fillStyle = '#121212'; g.fillRect(0, 0, W, H);
      g.textAlign = 'center'; g.fillStyle = GIALLO_B; g.font = '700 120px "Barlow Condensed"'; g.fillText('BUT', W / 2, 140);
      g.fillStyle = '#ffffff'; g.font = '700 150px "Barlow Condensed"'; g.fillText('P1', W / 2, 310);
      g.font = '600 56px "Barlow Condensed"'; g.fillText('AUS 2009', W / 2, 420); g.fillStyle = GIALLO_B; g.fillText('58 GIRI', W / 2, 500);
    });
  }
  if (nome === 'T_cartellino_0') {   // accanto alla vetrina del diffusore
    return disegnoTex(560, 750, (g, W, H) => {
      g.fillStyle = '#fbfbf9'; g.fillRect(0, 0, W, H); g.fillStyle = GIALLO_B; g.fillRect(0, 0, W, 18);
      g.fillStyle = NERO_B; g.font = '700 64px "Barlow Condensed"'; g.fillText('IL DOPPIO', 36, 110); g.fillText('DIFFUSORE', 36, 176);
      g.fillStyle = '#2a2a2a'; g.font = '500 31px "Barlow"';
      a_capo(g, 'Sotto il retro della BGP 001 l\'aria esce da un secondo canale sopra il primo: più carico aerodinamico. Quattro squadre lo contestano; il 15 aprile 2009 la Corte d\'appello della FIA lo dichiara regolare.', 36, 250, W - 70, 42);
    });
  }
  return disegnoTex(64, 64, (g, W, H) => { g.fillStyle = '#ffffff'; g.fillRect(0, 0, W, H); });
}
let schermoDi = (nome, k) => { return schermoFoto('B', 'BRAWN GP · 2009', DATI.schermo || []); };
const SLIDE_B = [
  { kicker: '6 marzo 2009', titolo: 'NASCE LA BRAWN GP', righe: ['Ross Brawn compra la squadra dalla Honda per una sterlina, insieme ai suoi dirigenti.', 'Il motore diventa Mercedes.'] },
  { kicker: 'Vittoria 1 · 29 marzo 2009', titolo: 'AUSTRALIA · MELBOURNE', grande: '1', righe: ['Jenson Button vince partendo dalla pole position.', 'Rubens Barrichello è secondo: doppietta alla prima gara.'] },
  { kicker: 'Vittoria 2 · 5 aprile 2009', titolo: 'MALESIA · KUALA LUMPUR', grande: '2', righe: ['Button vince partendo dalla pole position.', 'La gara è fermata per la pioggia: metà punti.'] },
  { kicker: 'Vittoria 3 · 26 aprile 2009', titolo: 'BAHREIN · SAKHIR', grande: '3', righe: ['Button vince partendo quarto.'] },
  { kicker: 'Vittoria 4 · 10 maggio 2009', titolo: 'SPAGNA · BARCELLONA', grande: '4', righe: ['Button vince partendo dalla pole; Barrichello è secondo.'] },
  { kicker: 'Vittoria 5 · 24 maggio 2009', titolo: 'MONACO · MONTE CARLO', grande: '5', righe: ['Button vince partendo dalla pole; Barrichello è secondo.'] },
  { kicker: 'Vittoria 6 · 7 giugno 2009', titolo: 'TURCHIA · ISTANBUL', grande: '6', righe: ['Button vince partendo secondo: sei vittorie nelle prime sette gare.'] },
  { kicker: 'Vittoria 7 · 23 agosto 2009', titolo: 'EUROPA · VALENCIA', grande: '7', righe: ['Rubens Barrichello vince partendo terzo.'] },
  { kicker: 'Vittoria 8 · 13 settembre 2009', titolo: 'ITALIA · MONZA', grande: '8', righe: ['Barrichello vince partendo quinto; Button è secondo.'] },
  { kicker: '18 ottobre 2009 · Brasile', titolo: 'CAMPIONI DEL MONDO', righe: ['Button parte 14° e arriva 5°: è campione del mondo piloti con 95 punti.', 'La Brawn GP è campione costruttori con 172 punti.'] }
];
schermoDi = (nome, k) => schermoGrafico('B', SLIDE_B, GIALLO_B);
