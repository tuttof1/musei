//@@COLORI
const ACCENTO = 0x2f7fe0;    // azzurro Williams: anelli sulle pedane, fili dei varchi
const PAPAYA = '#1f6fd1';    // (nome storico della variabile) colore delle scritte d'accento: azzurro Williams
const BLU = '#0b1f4a';       // blu notte della fascia e del pannello «Williams F1 Collection»

//@@ALLESTIMENTO
// ------------------------------------------------------------------ capannone inglese: capriate bianche, lampade a campana, lucernario sul colmo
function cieloTex() {
  const W = 1024, H = 512, c = cnv(W, H), g = c.getContext('2d');
  const gr = g.createLinearGradient(0, 0, 0, H / 2);
  gr.addColorStop(0, '#6f9fd8'); gr.addColorStop(0.6, '#a9c8ea'); gr.addColorStop(1, '#e8eef3');
  g.fillStyle = gr; g.fillRect(0, 0, W, H / 2); g.fillStyle = '#b9bab4'; g.fillRect(0, H / 2, W, H / 2);
  for (let i = 0; i < 120; i++) {
    const x = Math.random() * W, y = H * (0.05 + Math.pow(Math.random(), 0.8) * 0.4), r = 8 + Math.random() * 24;
    const gg = g.createRadialGradient(x, y, 0, x, y, r); gg.addColorStop(0, 'rgba(255,255,255,0.5)'); gg.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = gg; g.beginPath(); g.ellipse(x, y, r * 2.4, r * 0.6, 0, 0, Math.PI * 2); g.fill();
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
function costruisciEsterno() {
  const cupola = new THREE.Mesh(new THREE.SphereGeometry(600, 32, 16), new THREE.MeshBasicMaterial({ map: cieloTex(), side: THREE.BackSide, depthWrite: false, fog: false }));
  cupola.position.set(0, 0, -50); cupola.renderOrder = -2; cupola.userData.noRay = true; esterno.add(cupola);
}
function riflessiEsterno() { }
const FATTO_ALLESTIMENTO = {};
function allestimento(k) {
  if (FATTO_ALLESTIMENTO[k]) return; FATTO_ALLESTIMENTO[k] = true;
  const s = DATI.sale[k], XH = DATI.XH, HE = DATI.HE, HR = DATI.HR, LUC = DATI.LUC;
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), v = new THREE.Vector3(), uno = new THREE.Vector3(1, 1, 1);
  // capriate: corrente inferiore, due falde, montanti e diagonali (scatole sottili bianche, un po' ombreggiate in basso)
  const pezzi = [];
  const asta = (x0, y0, x1, y1, z, sp) => pezzi.push([x0, y0, x1, y1, z, sp]);
  for (const z of DATI.capriate) {
    if (!(z < s.z0 && z > s.z1)) continue;
    asta(-XH, HE - 0.15, XH, HE - 0.15, z, 0.24);
    for (const lato of [-1, 1]) {
      asta(lato * XH, HE - 0.05, lato * LUC, HR - 0.1, z, 0.24);
      for (let i = 1; i <= 6; i++) {
        const x = lato * (XH - (XH - LUC) * i / 6), y = HE + (HR - HE) * i / 6 - 0.1;
        asta(x, HE - 0.15, x, y, z, 0.12);
        const xp = lato * (XH - (XH - LUC) * (i - 1) / 6), yp = HE + (HR - HE) * (i - 1) / 6 - 0.1;
        if (i % 2) asta(xp, yp, x, HE - 0.15, z, 0.1); else asta(xp, HE - 0.15, x, y, z, 0.1);
      }
    }
  }
  // arcarecci lungo la sala (sotto le falde) e la trave di colmo del lucernario
  for (const lato of [-1, 1]) for (let i = 1; i <= 5; i++) {
    const x = lato * (XH - (XH - LUC) * i / 6), y = HE + (HR - HE) * i / 6 - 0.05;
    pezzi.push(['lungo', x, y, s.z1, s.z0, 0.14]);
  }
  const mTrave = new THREE.MeshBasicMaterial({ color: 0xe4e5e6 }), mTraveB = new THREE.MeshBasicMaterial({ color: 0xcdced0 });
  const box = new THREE.BoxGeometry(1, 1, 1);
  const imA = new THREE.InstancedMesh(box, mTrave, pezzi.length), imB = new THREE.InstancedMesh(box, mTraveB, pezzi.length);
  let na = 0, nb = 0;
  for (const p of pezzi) {
    if (p[0] === 'lungo') {
      const [, x, y, z0, z1, sp] = p;
      m4.compose(v.set(x, y, (z0 + z1) / 2), q.identity(), new THREE.Vector3(sp, sp, z1 - z0)); imB.setMatrixAt(nb++, m4); continue;
    }
    const [x0, y0, x1, y1, z, sp] = p, L = Math.hypot(x1 - x0, y1 - y0);
    e.set(0, 0, Math.atan2(y1 - y0, x1 - x0)); q.setFromEuler(e);
    m4.compose(v.set((x0 + x1) / 2, (y0 + y1) / 2, z), q, new THREE.Vector3(L, sp, sp));
    if (sp > 0.2) imA.setMatrixAt(na++, m4); else imB.setMatrixAt(nb++, m4);
  }
  imA.count = na; imB.count = nb; imA.userData.noRay = imB.userData.noRay = true; sala.add(imA, imB);
  // lucernario sul colmo: vetro chiaro (si vede il cielo luminoso) con i telai
  const luce = new THREE.Mesh(new THREE.PlaneGeometry(2 * LUC, s.z0 - s.z1), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.9, 0.95, 1.0).multiplyScalar(1.25), side: THREE.DoubleSide }));
  luce.rotation.x = Math.PI / 2; luce.position.set(0, HR + 0.02, (s.z0 + s.z1) / 2); luce.userData.noRay = true; sala.add(luce);
  const nT = Math.round((s.z0 - s.z1) / 1.5), telai = new THREE.InstancedMesh(box, new THREE.MeshBasicMaterial({ color: 0x9da2a8 }), nT + 4);
  for (let i = 0; i <= nT; i++) { m4.compose(v.set(0, HR - 0.03, s.z1 + (s.z0 - s.z1) * i / nT), q.identity(), new THREE.Vector3(2 * LUC, 0.06, 0.06)); telai.setMatrixAt(i, m4); }
  for (const x of [-LUC, 0, LUC]) { m4.compose(v.set(x, HR - 0.03, (s.z0 + s.z1) / 2), q.identity(), new THREE.Vector3(0.08, 0.08, s.z0 - s.z1)); telai.setMatrixAt(++nT_i.n + nT, m4); }
  nT_i.n = 0; telai.userData.noRay = true; sala.add(telai);
  // lampade a campana (come nella tavola): campana scura, disco luminoso caldo, filo
  const lam = DATI.lampade.filter(([x, z]) => z < s.z0 && z > s.z1), n = lam.length;
  const camp = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.11, 0.42, 0.42, 20, 1, true), new THREE.MeshBasicMaterial({ color: 0x24272b, side: THREE.DoubleSide }), n);
  const disco = new THREE.InstancedMesh(new THREE.CircleGeometry(0.38, 20), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.0, 0.93, 0.8).multiplyScalar(1.6) }), n);
  const filo = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.012, 0.012, 1, 4), new THREE.MeshBasicMaterial({ color: 0x2a2a2a }), n);
  const giu = new THREE.Quaternion().setFromEuler(new THREE.Euler(Math.PI / 2, 0, 0));
  lam.forEach(([x, z], i) => {
    m4.compose(v.set(x, 5.85, z), q.identity(), uno); camp.setMatrixAt(i, m4);
    m4.compose(v.set(x, 5.645, z), giu, uno); disco.setMatrixAt(i, m4);
    const yt = HE - 0.2; m4.compose(v.set(x, (6.06 + yt) / 2, z), q.identity(), new THREE.Vector3(1, yt - 6.06, 1)); filo.setMatrixAt(i, m4);
  });
  for (const o of [camp, disco, filo]) { o.userData.noRay = true; sala.add(o); }
}
const nT_i = { n: 0 };

// ------------------------------------------------------------------ ascensore: struttura di vetro al centro del muro d'ingresso, con la cabina dentro (come nella tavola)
const OST_VANO = [];
function ascensoreDiVetro() {
  const A = DATI.ascensore, Z = 18, Wd = A.w, D = A.d, Ht = DATI.HE - 0.2, g = new THREE.Group(); sala.add(g);
  const mTel = M({ color: 0x9a9ea3, map: T.spazz.map, roughness: 0.3, metalness: 0.5 }, 's1');
  const mVetro = new THREE.MeshPhysicalMaterial({ color: 0xdfeceb, roughness: 0.05, metalness: 0, transparent: true, opacity: 0.14, envMapIntensity: 1.2, depthWrite: false, side: THREE.DoubleSide });
  matSala.s1.push(mVetro);
  const x0 = DX - Wd / 2, x1 = DX + Wd / 2, zf = Z - D, PW = 0.75, PH = 2.5;
  const lastra = (w, h, x, y, z, ry) => { const o = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mVetro); o.position.set(x, y, z); o.rotation.y = ry; o.renderOrder = 3; o.userData.noRay = true; g.add(o); };
  lastra(D, Ht, x0, Ht / 2, (Z + zf) / 2, Math.PI / 2); lastra(D, Ht, x1, Ht / 2, (Z + zf) / 2, Math.PI / 2);
  lastra(DX - PW - x0, Ht, (x0 + DX - PW) / 2, Ht / 2, zf, 0); lastra(x1 - DX - PW, Ht, (x1 + DX + PW) / 2, Ht / 2, zf, 0);
  lastra(2 * PW, Ht - PH, DX, (Ht + PH) / 2, zf, 0);
  const tet = new THREE.Mesh(new THREE.PlaneGeometry(Wd, D), mVetro); tet.rotation.x = Math.PI / 2; tet.position.set(DX, Ht, (Z + zf) / 2); tet.userData.noRay = true; g.add(tet);
  // telaio d'acciaio: spigoli, porta, traversi
  const asta = (w, h, d, x, y, z) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mTel); o.position.set(x, y, z); o.userData.noRay = true; g.add(o); };
  for (const x of [x0, x1]) { asta(0.08, Ht, 0.08, x, Ht / 2, zf); asta(0.08, Ht, 0.08, x, Ht / 2, Z - 0.04); }
  for (const x of [DX - PW, DX + PW]) asta(0.07, Ht, 0.07, x, Ht / 2, zf);
  for (const y of [0.04, PH, Ht - 0.04]) { asta(Wd, 0.07, 0.07, DX, y, zf); asta(0.07, 0.07, D, x0, y, (Z + zf) / 2); asta(0.07, 0.07, D, x1, y, (Z + zf) / 2); }
  const pav = new THREE.Mesh(new THREE.PlaneGeometry(Wd - 0.04, D - 0.04), M({ color: 0x9a9da2, map: T.spazz.map, roughness: 0.35, metalness: 0.5 }, 's1'));
  pav.rotation.x = -Math.PI / 2; pav.position.set(DX, 0.008, (Z + zf) / 2); pav.userData.noRay = true; g.add(pav);
  // ostacoli per chi cammina: il vetro, tranne la porta
  for (let z = zf; z <= Z; z += 0.3) { OST_VANO.push([x0, z, 0.06 + RAGGIO]); OST_VANO.push([x1, z, 0.06 + RAGGIO]); }
  for (let x = x0; x <= x1; x += 0.3) OST_VANO.push([x, zf, 0.06 + RAGGIO]);   // anche la porta: nella cabina si entra solo con il bottone dell'ascensore
}

// i varchi tra le sale: filo azzurro attorno al varco e la scritta della sala oltre (spalle e intradosso sono nella geometria cotta)
function varchi() {
  const mR = new THREE.MeshBasicMaterial({ color: new THREE.Color(PAPAYA) });
  const W = DATI.varco[0], Hv = DATI.varco[1];
  SALE.slice(0, -1).forEach((k, i) => {
    const zA = DATI.sale[k].z1, zB = DATI.sale[SALE[i + 1]].z0;
    for (const [z, s, txt] of [[zA + 0.015, 1, NOME_SALA[SALE[i + 1]].toUpperCase()], [zB - 0.015, -1, NOME_SALA[k].toUpperCase()]]) {
      const ry = s > 0 ? 0 : Math.PI;
      for (const [w, h, x, y] of [[W + 0.24, 0.12, 0, Hv + 0.06], [0.12, Hv, -W / 2 - 0.06, Hv / 2], [0.12, Hv, W / 2 + 0.06, Hv / 2]]) {
        const o = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mR); o.position.set(x, y, z); o.rotation.y = ry; o.userData.noRay = true; sala.add(o);
      }
      const mat = MT(1600, 220, (g, W2, H2) => { g.fillStyle = INCH; g.textAlign = 'center'; g.font = '600 112px "Barlow Condensed"'; g.letterSpacing = '14px'; g.fillText(txt, W2 / 2, 160); }, 0.9);
      const m = new THREE.Mesh(new THREE.PlaneGeometry(6.4, 0.88), mat); m.position.set(0, 3.95, z + s * 0.005); m.rotation.y = ry; m.userData.noRay = true;
      // la scritta sta sulla parte bianca sopra la fascia blu, a sinistra del varco
      m.position.x = 0; m.position.y = Math.min(DATI.HE - 0.5, Hv + 0.62); sala.add(m);
    }
  });
}

// ------------------------------------------------------------------ il pannello blu «WILLIAMS · F1 COLLECTION» (grafica semplice fatta da noi, non il marchio ufficiale)
function disegnaLogo(g, W, H, sotto) {
  g.fillStyle = BLU; g.fillRect(0, 0, W, H);
  g.fillStyle = '#ffffff'; g.textAlign = 'center'; g.textBaseline = 'alphabetic';
  g.font = '700 ' + Math.round(H * 0.27) + 'px "Barlow Condensed"'; g.letterSpacing = Math.round(H * 0.035) + 'px';
  g.fillText('WILLIAMS', W / 2, H * 0.5);
  g.font = '600 ' + Math.round(H * 0.11) + 'px "Barlow Condensed"'; g.letterSpacing = Math.round(H * 0.03) + 'px';
  g.fillText('F1 COLLECTION', W / 2, H * 0.68);
  g.letterSpacing = '0px';
  if (sotto) { g.fillStyle = '#9fc2f0'; g.font = '500 ' + Math.round(H * 0.055) + 'px "Barlow"'; g.fillText(sotto, W / 2, H * 0.84); }
  g.textAlign = 'left';
}

function scritte(k) {
  for (const [nome, c] of Object.entries(PANNELLI_CONTENUTO)) if (DATI.pannelli[nome] && DATI.pannelli[nome].salone === k) pannelloDecennio(nome, c);
  const pp = n => DATI.pannelli[n];
  if (k === 's1') {
    // muro dell'ascensore (l'ascensore è al centro): a sinistra il pannello blu, a destra le foto del 1992
    const p = pp('S1logo'), L = lungh(p);
    suPannello(p, 10.0, 4.6, L / 2, 4.1, MT(1800, 828, (g, W, H) => disegnaLogo(g, W, H, 'Museo · Formula 1')), 0.014);
    const q = pp('S1foto'), Lq = lungh(q), c = PANNELLI_CONTENUTO.S1logo_foto;
    suPannello(q, Lq - 0.4, 0.9, Lq / 2, 6.35, MT(2048, Math.round(2048 * 0.9 / (Lq - 0.4)), (g, W, H) => {
      g.fillStyle = PAPAYA; g.font = '700 ' + Math.round(H * 0.9) + 'px "Barlow Condensed"'; g.fillText(c.dec, 0, H * 0.86);
      const x = g.measureText(c.dec).width + H * 0.3; g.font = '500 ' + Math.round(H * 0.27) + 'px "Barlow"'; g.fillStyle = INCH; a_capo(g, c.riga, x, H * 0.44, W - x - 10, H * 0.32);
    }, 0.97));
    fotoSuParete(q, c.foto, 0.2, Lq - 0.2, 4.3, 2.9);
    invito(pp('S1avanti'), 'PROSEGUE NELLA', 'Sala 2', '1994 – 2005', 'Oltre il varco: le campioni del mondo FW16 e FW19 sulle isole, la FW18 di Damon Hill e le Williams-BMW.', true);
  } else if (k === 's2') {
    invito(pp('S2indietro'), 'DI QUA LA', 'Sala 1', '1979 – 1993', 'Dalla FW07 della prima vittoria alla FW14B, e l\'ascensore per uscire dal museo.', false);
    invito(pp('S2avanti'), 'PROSEGUE NELLA', 'Sala 3', '2006 – 2026', 'Oltre il varco: dalla FW28 di Rosberg e Webber alla FW48 di Albon e Sainz.', true);
  } else {
    invito(pp('S3indietro'), 'DI QUA LA', 'Sala 2', '1994 – 2005', 'Le ultime campioni del mondo, poi la Sala 1 e l\'ascensore.', false);
    // parete d'onore in fondo: il pannello blu grande (come nella tavola), i numeri e due foto
    const p = pp('S3onore'), L = lungh(p);
    suPannello(p, 13.0, 5.6, L / 2, 3.95, MT(2048, 882, (g, W, H) => disegnaLogo(g, W, H, '')), 0.014);
    suPannello(p, 11.0, 4.2, 5.8, 3.6, MT(1800, Math.round(1800 * 4.2 / 11), (g, W, H) => {
      g.fillStyle = '#ffffff'; g.fillRect(0, 0, W, H);
      g.fillStyle = PAPAYA; g.fillRect(0, 0, 14, H);
      g.fillStyle = INCH; g.font = '700 ' + Math.round(H * 0.2) + 'px "Barlow Condensed"'; g.fillText(TOTALI.vittorie + ' vittorie', 50, H * 0.25);
      g.font = '600 ' + Math.round(H * 0.11) + 'px "Barlow Condensed"';
      g.fillText(TOTALI.cos + ' titoli costruttori', 52, H * 0.45); g.fillText(TOTALI.pil + ' titoli piloti', 52, H * 0.6);
      g.font = '500 ' + Math.round(H * 0.058) + 'px "Barlow"'; g.fillStyle = GRIGIO;
      a_capo(g, 'Costruttori: 1980, 1981, 1986, 1987, 1992, 1993, 1994, 1996, 1997.', 52, H * 0.74, W - 80, H * 0.075);
      g.font = 'italic ' + Math.round(H * 0.045) + 'px "Source Serif 4"';
      g.fillText('Numeri calcolati sugli arrivi di Jolpica-F1 fino al GP di Abu Dhabi 2026, controllati con Wikipedia.', 52, H * 0.94);
    }), 0.014);
    fotoSuParete(p, PANNELLI_CONTENUTO.S3onore_foto.foto, L - 11.5, L - 0.4, 3.7, 3.0);
  }
}
//@@MUSEO
const TOTALI = { vittorie: 114, cos: 9, pil: 7 };
// modelli 3D: [uid Sketchfab, autore, nota, licenza, nome su Sketchfab] (da elenco_scaricati_v1.csv e origine_tyler_dave_v1.md)
const MOD = {
  fw07: ['db7dece06d8b410d8ac923cff93eca28', 'Dave Love («Tyler_Dave»)', '', 'CC BY 4.0', '1979 Williams FW07'],
  fw08c: ['85f35e105d8341b5a04d92e6fe29f030', 'Dave Love («Tyler_Dave»)', '', 'CC BY 4.0', '1983 Williams FW08C'],
  fw14: ['3f5bce9286154ac38f2010ea931a9fb2', 'Dave Love («Tyler_Dave»)', 'copia di «Williams FW14» di jordansingh2008, CC BY 4.0', 'CC BY 4.0', '1992 Williams FW14'],
  fw16: ['40a93cc3b4d64c489a19ab1eff27bd4a', 'Dave Love («Tyler_Dave»)', '', 'CC BY 4.0', '1994 Williams FW16'],
  fw19: ['19831266941a4a7697fe29a3f9154e47', 'Dave Love («Tyler_Dave»)', '', 'CC BY 4.0', '1997 Williams FW19'],
  fw24: ['126f423e5bda4361b274bc9e974e5770', 'Dave Love («Tyler_Dave»)', '', 'CC BY 4.0', '2002 Williams FW24'],
  fw27: ['4dae6d39b2854884b14b1cfcb2708fbf', 'Dave Love («Tyler_Dave»)', '', 'CC BY 4.0', '2005 Williams FW27'],
  fw28: ['9a92ae63616b41019b0059a428d8f6f5', 'Dave Love («Tyler_Dave»)', 'stessa base della serie «cim_2008» di MattDoesBlender, CC BY-NC-SA 4.0', 'CC BY 4.0', '2006 Williams FW28'],
  fw30: ['cc94e533747e4edbb4a5b698a9fc25e2', 'Dave Love («Tyler_Dave»)', 'stessa base della serie «cim_2008» di MattDoesBlender, CC BY-NC-SA 4.0', 'CC BY 4.0', '2008 Williams FW30'],
  fw32: ['be9765b6d321483a872ef1c69c2af34f', 'Dave Love («Tyler_Dave»)', '', 'CC BY 4.0', '2010 Williams FW32'],
  fw34: ['217528e834cd4c3997ae6f88fcfa9ba8', 'Dave Love («Tyler_Dave»)', '', 'CC BY 4.0', '2012 Williams FW34'],
  fw35: ['ff47341a98b648f9ac3915b00eb7a3a4', 'Dave Love («Tyler_Dave»)', 'presa dal pacchetto «[FREE!] 2013 F1 Pack»', 'CC BY 4.0', '[FREE!] 2013 F1 Pack'],
  fw48: ['4efa51e6d64a4192a83418f1b715c671', 'Dave Love («Tyler_Dave»)', 'stessa base di «f1 2026» di MattDoesBlender, CC BY-NC-SA 4.0', 'CC BY 4.0', '2026 Williams FW48']
};
const COLLEZIONE = [
  // ---------------- SALA 1 · 1979-1993
  { posto: 'S1L1', glb: 'fw07', scheda: {
    modello: 'Williams FW07', anno: 1979, kicker: '1979 · la prima vittoria', motore: 'Ford-Cosworth DFV, V8, 3 litri',
    piloti: ['Alan Jones', 'Clay Regazzoni'], breve: '5 vittorie · 3 pole · 2ª costruttori',
    risultati: ['Al GP di Gran Bretagna, a Silverstone, Clay Regazzoni vince la prima gara della Williams.', 'Alan Jones vince poi in Germania, in Austria, in Olanda e in Canada.', 'Stagione 1979: 5 vittorie, 3 pole, 10 podi, 75 punti, 2ª tra i costruttori.'],
    nota: 'È una vettura «a effetto suolo»: la disegnano Patrick Head, Frank Dernie e Neil Oatley. Con le versioni FW07B e FW07C corre 43 Gran Premi (Wikipedia).' } },
  { posto: 'S1L2', pannello: 'fw07b', scheda: {
    titolo: 'Williams FW07B e FW07C · 1980-1981', etichetta: 'Campione 1980 e 1981', kicker: 'Posto per la FW07B', leggio: ['Alan Jones', 'campione 1980', 'costruttori 1980-81'],
    html: '<dl><dt>Piloti</dt><dd>Alan Jones, Carlos Reutemann</dd><dt>Motore</dt><dd>Ford-Cosworth DFV, V8, 3 litri</dd><dt>1980</dt><dd>6 vittorie (5 di Jones, Reutemann a Monaco), 120 punti: Williams campione costruttori e Alan Jones campione del mondo</dd><dt>1981</dt><dd>Con la FW07C 4 vittorie (Jones a Long Beach e a Las Vegas, Reutemann in Brasile e in Belgio): di nuovo campione costruttori</dd></dl><p class="nota">I primi due titoli della Williams. Il modello 3D di questa vettura non c\'è ancora: il posto è pronto.</p><p class="fonte">Vittorie, punti e titoli calcolati sugli arrivi di Jolpica-F1; vettura: Wikipedia inglese «Williams FW07».</p>',
    disegna(g) {
      g.fillStyle = INCH; g.font = '700 140px "Barlow Condensed"'; g.fillText('FW07B', 66, 370);
      g.font = '600 74px "Barlow Condensed"'; g.fillText('Il primo titolo', 70, 480);
      g.font = '500 50px "Barlow"'; g.fillText('Alan Jones campione 1980', 76, 600); g.fillText('Costruttori 1980 e 1981', 76, 670);
      g.font = 'italic 46px "Source Serif 4"'; g.fillStyle = '#3a3833'; a_capo(g, '6 vittorie nel 1980, 5 di Jones.', 76, 810, 840, 60);
    } } },
  { posto: 'S1L3', glb: 'fw08c', scheda: {
    modello: 'Williams FW08C', anno: 1983, kicker: '1983 · l\'ultima con il Cosworth', motore: 'Ford-Cosworth DFV, V8, 3 litri',
    piloti: ['Keke Rosberg', 'Jacques Laffite', 'Jonathan Palmer (1 GP)'], breve: '1 vittoria · 1 pole · 4ª costruttori',
    risultati: ['Keke Rosberg, campione del mondo in carica, vince il GP di Monaco.', 'Stagione 1983: 1 vittoria, 1 pole, 3 podi, 38 punti, 4ª tra i costruttori.', 'Con la FW08 del 1982 Rosberg era diventato campione del mondo; in tutto la FW08 corre 27 Gran Premi e ne vince 2 (Wikipedia).'],
    nota: 'La disegnano Patrick Head e Frank Dernie: in galleria del vento la FW08 ha 8 parti di deportanza per 1 di resistenza, e con il Cosworth aspirato tiene testa alle turbo (Wikipedia).' } },
  { posto: 'S1R1', pannello: 'fw11', scheda: {
    titolo: 'Williams FW11 e FW11B · 1986-1987', etichetta: 'Campione 1986 e 1987', kicker: 'Posto per la FW11', leggio: ['Turbo Honda', 'Piquet campione', '1987'],
    html: '<dl><dt>Piloti</dt><dd>Nelson Piquet, Nigel Mansell (e Riccardo Patrese all\'ultima gara del 1987)</dd><dt>Motore</dt><dd>Honda V6 turbo, 1,5 litri</dd><dt>1986</dt><dd>9 vittorie (5 di Mansell, 4 di Piquet), 141 punti: Williams campione costruttori</dd><dt>1987</dt><dd>9 vittorie, 12 pole: campione costruttori e Nelson Piquet campione del mondo</dd></dl><p class="nota">Nel 1986 il titolo piloti va ad Alain Prost con la McLaren, all\'ultima gara. Il modello 3D di questa vettura non c\'è ancora: il posto è pronto.</p><p class="fonte">Vittorie, pole e titoli calcolati sugli arrivi di Jolpica-F1; vettura: Wikipedia inglese «Williams FW11».</p>',
    disegna(g) {
      g.fillStyle = INCH; g.font = '700 150px "Barlow Condensed"'; g.fillText('FW11', 66, 370);
      g.font = '600 74px "Barlow Condensed"'; g.fillText('Il turbo Honda', 70, 480);
      g.font = '500 50px "Barlow"'; g.fillText('Costruttori 1986 e 1987', 76, 600); g.fillText('Piquet campione 1987', 76, 670);
      g.font = 'italic 46px "Source Serif 4"'; g.fillStyle = '#3a3833'; a_capo(g, '18 vittorie in due stagioni.', 76, 810, 840, 60);
    } } },
  { posto: 'S1R2', glb: 'fw14', scheda: {
    modello: 'Williams FW14', anno: 1991, kicker: '1991 · arriva Adrian Newey', motore: 'Renault RS3, V10, 3,5 litri',
    piloti: ['Nigel Mansell', 'Riccardo Patrese'], breve: '7 vittorie · 6 pole · 2ª costruttori',
    risultati: ['Mansell vince in Francia, Gran Bretagna, Germania, Italia e Spagna; Patrese in Messico e in Portogallo.', 'Stagione 1991: 7 vittorie, 6 pole, 17 podi, 125 punti, 2ª tra i costruttori.', 'FW14 e FW14B insieme: 32 Gran Premi, 17 vittorie, 21 pole (Wikipedia).'],
    nota: 'La disegnano Patrick Head e Adrian Newey. L\'anno dopo, nella versione FW14B, vince il mondiale (Wikipedia).' } },
  { posto: 'S1I1', pannello: 'fw14b', scheda: {
    titolo: 'Williams FW14B · 1992', etichetta: 'Campione 1992', kicker: 'Posto per la FW14B', leggio: ['Mansell campione', '10 vittorie', '15 pole'],
    html: '<dl><dt>Piloti</dt><dd>Nigel Mansell, Riccardo Patrese</dd><dt>Motore</dt><dd>Renault RS3C e RS4, V10, 3,5 litri</dd><dt>Stagione</dt><dd>10 vittorie (9 di Mansell, Patrese in Giappone), 15 pole, 21 podi, 164 punti</dd><dt>Titoli</dt><dd>Campione costruttori; Nigel Mansell campione del mondo</dd></dl><p class="nota">Ha le sospensioni attive, il cambio semiautomatico e il controllo della trazione (Wikipedia). Il modello 3D che abbiamo è arrivato tutto bianco, senza la livrea: il posto è pronto per una FW14B colorata.</p><p class="fonte">Vittorie, pole e punti calcolati sugli arrivi di Jolpica-F1; vettura e titoli: Wikipedia inglese «Williams FW14».</p>',
    disegna(g) {
      g.fillStyle = INCH; g.font = '700 140px "Barlow Condensed"'; g.fillText('FW14B', 66, 370);
      g.font = '600 74px "Barlow Condensed"'; g.fillText('Campione 1992', 70, 480);
      g.font = '500 50px "Barlow"'; g.fillText('Nigel Mansell campione', 76, 600); g.fillText('10 vittorie e 15 pole', 76, 670);
      g.font = 'italic 46px "Source Serif 4"'; g.fillStyle = '#3a3833'; a_capo(g, 'Sospensioni attive e cambio semiautomatico.', 76, 810, 840, 60);
    } } },
  { posto: 'S1R3', pannello: 'fw15c', scheda: {
    titolo: 'Williams FW15C · 1993', etichetta: 'Campione 1993', kicker: 'Posto per la FW15C', leggio: ['Prost campione', '10 vittorie', '15 pole'],
    html: '<dl><dt>Piloti</dt><dd>Alain Prost, Damon Hill</dd><dt>Motore</dt><dd>Renault RS5, V10, 3,5 litri</dd><dt>Stagione</dt><dd>10 vittorie (7 di Prost, 3 di Hill), 15 pole, 22 podi, 168 punti</dd><dt>Titoli</dt><dd>Campione costruttori; Alain Prost campione del mondo per la quarta volta</dd></dl><p class="nota">Damon Hill vince le sue prime tre gare: Ungheria, Belgio e Italia. Il modello 3D di questa vettura non c\'è ancora: il posto è pronto.</p><p class="fonte">Vittorie, pole e titoli calcolati sugli arrivi di Jolpica-F1; vettura: Wikipedia inglese «Williams FW15C».</p>',
    disegna(g) {
      g.fillStyle = INCH; g.font = '700 140px "Barlow Condensed"'; g.fillText('FW15C', 66, 370);
      g.font = '600 74px "Barlow Condensed"'; g.fillText('Campione 1993', 70, 480);
      g.font = '500 50px "Barlow"'; g.fillText('Alain Prost campione', 76, 600); g.fillText('10 vittorie e 15 pole', 76, 670);
      g.font = 'italic 46px "Source Serif 4"'; g.fillStyle = '#3a3833'; a_capo(g, 'Le prime tre vittorie di Damon Hill.', 76, 810, 840, 60);
    } } },
  // ---------------- SALA 2 · 1994-2005
  { posto: 'S2I1', glb: 'fw16', scheda: {
    modello: 'Williams FW16', anno: 1994, kicker: '1994 · campione costruttori', motore: 'Renault RS6, V10, 3,5 litri', campione: 'CAMPIONE 1994',
    piloti: ['Damon Hill', 'Ayrton Senna (3 GP)', 'David Coulthard (8 GP)', 'Nigel Mansell (4 GP)'], breve: 'Campione costruttori · 7 vittorie · 6 pole',
    risultati: ['Damon Hill vince 6 gare: Spagna, Gran Bretagna, Belgio, Italia, Portogallo e Giappone; Nigel Mansell vince l\'ultima, in Australia.', 'Stagione 1994: 7 vittorie, 6 pole, 13 podi, 118 punti, campione costruttori.', 'Il titolo piloti va a Michael Schumacher con la Benetton.'],
    nota: 'Ayrton Senna corre le prime tre gare: il 1° maggio 1994, a Imola, perde la vita in un incidente. Al suo posto arrivano David Coulthard e, in quattro gare, Nigel Mansell.' } },
  { posto: 'S2L1', pannello: 'fw18', scheda: {
    titolo: 'Williams FW18 · 1996', etichetta: 'Campione 1996', kicker: 'Posto per la FW18', leggio: ['Hill campione', '12 vittorie', 'su 16 gare'],
    html: '<dl><dt>Piloti</dt><dd>Damon Hill, Jacques Villeneuve</dd><dt>Motore</dt><dd>Renault RS8 e RS8B, V10, 3 litri</dd><dt>Stagione</dt><dd>12 vittorie su 16 gare (8 di Hill, 4 di Villeneuve), 12 pole, 21 podi, 175 punti</dd><dt>Titoli</dt><dd>Campione costruttori; Damon Hill campione del mondo</dd></dl><p class="nota">Il padre di Damon, Graham Hill, era stato campione del mondo nel 1962 e nel 1968. Il modello 3D di questa vettura non c\'è ancora: il posto è pronto.</p><p class="fonte">Vittorie, pole e titoli calcolati sugli arrivi di Jolpica-F1; vettura: Wikipedia inglese «Williams FW18».</p>',
    disegna(g) {
      g.fillStyle = INCH; g.font = '700 150px "Barlow Condensed"'; g.fillText('FW18', 66, 370);
      g.font = '600 74px "Barlow Condensed"'; g.fillText('Campione 1996', 70, 480);
      g.font = '500 50px "Barlow"'; g.fillText('Damon Hill campione', 76, 600); g.fillText('12 vittorie su 16 gare', 76, 670);
      g.font = 'italic 46px "Source Serif 4"'; g.fillStyle = '#3a3833'; a_capo(g, 'Come il padre Graham, campione nel 1962 e nel 1968.', 76, 810, 840, 60);
    } } },
  { posto: 'S2I2', glb: 'fw19', scheda: {
    modello: 'Williams FW19', anno: 1997, kicker: '1997 · Villeneuve campione', motore: 'Renault RS9, V10, 3 litri', campione: 'CAMPIONE 1997',
    piloti: ['Jacques Villeneuve', 'Heinz-Harald Frentzen'], breve: 'Campione piloti e costruttori · 8 vittorie · 11 pole',
    risultati: ['Jacques Villeneuve vince 7 gare (Brasile, Argentina, Spagna, Gran Bretagna, Ungheria, Austria, Lussemburgo); Frentzen vince a Imola.', 'Stagione 1997: 8 vittorie, 11 pole, 15 podi, 123 punti.', 'Villeneuve campione del mondo, Williams campione costruttori.'],
    nota: 'Sta su un\'isola: è l\'ultima Williams campione del mondo. In tutto la squadra ha 9 titoli costruttori e 7 titoli piloti.' } },
  { posto: 'S2L2', glb: 'fw24', scheda: {
    modello: 'Williams FW24', anno: 2002, kicker: '2002 · con la BMW', motore: 'BMW P82, V10, 3 litri',
    piloti: ['Ralf Schumacher', 'Juan Pablo Montoya'], breve: '1 vittoria · 7 pole · 2ª costruttori',
    risultati: ['Ralf Schumacher vince il GP di Malesia.', 'Montoya fa 7 pole, cinque di fila a metà stagione (Wikipedia).', 'Stagione 2002: 1 vittoria, 7 pole, 13 podi, 92 punti, 2ª tra i costruttori.'],
    nota: 'A Monza, in qualifica, Montoya fa il giro più veloce mai visto fino ad allora in Formula 1, battendo il record di Keke Rosberg del 1985 (Wikipedia).' } },
  { posto: 'S2R2', glb: 'fw27', scheda: {
    modello: 'Williams FW27', anno: 2005, kicker: '2005', motore: 'BMW P84/5, V10, 3 litri',
    piloti: ['Mark Webber', 'Nick Heidfeld (14 GP)', 'Antônio Pizzonia (5 GP)'], breve: '1 pole · 4 podi · 5ª costruttori',
    risultati: ['Nick Heidfeld fa la pole al Nürburgring (GP d\'Europa) e arriva 2°; a Monaco Heidfeld e Webber sono 2° e 3°.', 'Stagione 2005: nessuna vittoria, 1 pole, 4 podi, 66 punti, 5ª tra i costruttori.'] } },
  // ---------------- SALA 3 · 2006-2026
  { posto: 'S3L1', glb: 'fw28', scheda: {
    modello: 'Williams FW28', anno: 2006, kicker: '2006 · debutta Nico Rosberg', motore: 'Cosworth CA2006, V8, 2,4 litri',
    piloti: ['Mark Webber', 'Nico Rosberg'], breve: '11 punti · 8ª costruttori',
    risultati: ['Stagione 2006: nessun podio, 11 punti, 8ª tra i costruttori.'],
    nota: 'Nico Rosberg, campione della GP2, debutta in Formula 1: suo padre Keke era stato campione del mondo nel 1982 con una Williams (Wikipedia).' } },
  { posto: 'S3L2', glb: 'fw30', scheda: {
    modello: 'Williams FW30', anno: 2008, kicker: '2008 · due podi', motore: 'Toyota RVX-08, V8, 2,4 litri',
    piloti: ['Nico Rosberg', 'Kazuki Nakajima'], breve: '2 podi · 26 punti · 8ª costruttori',
    risultati: ['Nico Rosberg arriva 3° in Australia e 2° a Singapore.', 'Stagione 2008: 2 podi, 26 punti, 8ª tra i costruttori.'] } },
  { posto: 'S3L3', glb: 'fw32', scheda: {
    modello: 'Williams FW32', anno: 2010, kicker: '2010 · la pole di Hülkenberg', motore: 'Cosworth CA2010, V8, 2,4 litri',
    piloti: ['Rubens Barrichello', 'Nico Hülkenberg'], breve: '1 pole · 69 punti · 6ª costruttori',
    risultati: ['Nico Hülkenberg, al primo anno in Formula 1, fa la pole al GP del Brasile.', 'Stagione 2010: 1 pole, 69 punti, 6ª tra i costruttori.'] } },
  { posto: 'S3R1', glb: 'fw34', scheda: {
    modello: 'Williams FW34', anno: 2012, kicker: '2012 · Maldonado vince a Barcellona', motore: 'Renault RS27, V8, 2,4 litri',
    piloti: ['Pastor Maldonado', 'Bruno Senna'], breve: '1 vittoria · 1 pole · 8ª costruttori',
    risultati: ['Pastor Maldonado parte dalla pole e vince il GP di Spagna.', 'Stagione 2012: 1 vittoria, 1 pole, 1 podio, 76 punti, 8ª tra i costruttori.'],
    nota: 'È, fino ad oggi, l\'ultima vittoria della Williams: la numero 114.' } },
  { posto: 'S3R2', glb: 'fw35', scheda: {
    modello: 'Williams FW35', anno: 2013, kicker: '2013 · debutta Bottas', motore: 'Renault RS27-2013, V8, 2,4 litri',
    piloti: ['Pastor Maldonado', 'Valtteri Bottas'], breve: '5 punti · 9ª costruttori',
    risultati: ['Stagione 2013: 5 punti, 9ª tra i costruttori.', 'Valtteri Bottas debutta in Formula 1.'],
    nota: 'L\'anno dopo, con il motore Mercedes, la Williams torna terza nel mondiale costruttori con Felipe Massa e Bottas.' } },
  { posto: 'S3R3', glb: 'fw48', scheda: {
    modello: 'Williams FW48', anno: 2026, kicker: '2026 · la Williams di oggi', motore: 'Mercedes-AMG M17, V6 turbo ibrido, 1,6 litri',
    piloti: ['Alexander Albon', 'Carlos Sainz'], breve: '16 punti · 9ª costruttori',
    risultati: ['Stagione 2026: 16 punti, 9ª tra i costruttori.'],
    nota: 'La prima Williams delle regole 2026: vetture più piccole e motori con più energia elettrica.' } }
];
// pareti delle foto in bianco e nero (sopra la fascia blu): anno grande, una riga di numeri veri e le foto d'epoca
const F = (file, ar, dida) => ({ file, ar, dida });
const PANNELLI_CONTENUTO = {
  S1L1: { dec: '1979', riga: 'La prima vittoria: Clay Regazzoni a Silverstone', foto: [F('foto_b6_jones_p8.webp', 1.65, 'Alan Jones, FW07 · Monaco 1979')] },
  S1L2: { dec: '1980', riga: 'Alan Jones campione del mondo; costruttori 1980 e 1981', foto: [F('foto_b6_jones_p6.webp', 1.51, 'La FW07B di Jones del 1980'), F('foto_s2_reutemann_p4.webp', 1.5, 'Una FW07 · Silverstone Classic 2022')] },
  S1L3: { dec: '1982', riga: 'Keke Rosberg campione del mondo con la FW08', foto: [F('foto_b6_rosbergk_p6.webp', 1.5, 'Rosberg, FW08 · Brands Hatch 1982'), F('foto_ax_1982.webp', 1.5, 'Rosberg · GP di Gran Bretagna 1982')] },
  S1R1: { dec: '1986', riga: 'Con il turbo Honda: costruttori 1986 e 1987, Piquet campione', foto: [F('foto_rc_s18a_piquet_fw11b_nec.webp', 1.39, 'La FW11B di Piquet · NEC 1994'), F('foto_rc_s18b_fw11_goodwood2025.webp', 1.78, 'La FW11 · Goodwood 2025')] },
  S1R2: { dec: '1990', riga: 'Mansell e Patrese: 17 vittorie con FW14 e FW14B', foto: [F('foto_b6_mansell_p5.webp', 1.64, 'Mansell, Williams · Nürburgring 1985'), F('foto_s2_patrese_p6.webp', 1.5, 'La FW13B di Patrese del 1990')] },
  S1R3: { dec: '1993', riga: 'Alain Prost campione: 10 vittorie e 15 pole', foto: [F('foto_ax_1993.webp', 1.5, 'Prost, FW15C · Silverstone 1993'), F('foto_b7_hilld_p4.webp', 1.5, 'Hill, FW15C · Silverstone 1993')] },
  S1L1x: null,
  S1logo_foto: { dec: '1992', riga: 'Mansell campione del mondo con la FW14B', foto: [F('foto_ap_90a.webp', 1.5, 'La FW14B numero 5'), F('foto_ax_1992.webp', 1.5, 'Mansell · Hockenheim 1992'), F('foto_b6_mansell_p6.webp', 1.55, 'Silverstone 1992')] },
  S2L1: { dec: '1996', riga: 'Damon Hill campione: 12 vittorie su 16 gare', foto: [F('foto_ax_1996.webp', 1.5, 'Hill · Imola 1996'), F('foto_b7_hilld_p6.webp', 1.71, 'Hill sulla FW18 · Goodwood 2014')] },
  S2L2: { dec: '2000', riga: 'Dal 2000 al 2005 con la BMW: 10 vittorie', foto: [F('foto_b7_button_p4.webp', 1.36, 'La FW22 del 2000')] },
  S2L3: { grande: '9', righe: ['titoli costruttori: 1980, 1981, 1986, 1987, 1992, 1993, 1994, 1996, 1997.'] },
  S2R1: { dec: '1994', riga: 'Campione costruttori; Hill vince 6 gare', foto: [F('foto_s3_coulthard_p3.webp', 1.54, 'Coulthard, FW16 · Silverstone 1994')] },
  S2R2: { grande: '7', righe: ['titoli piloti: Jones 1980, Rosberg 1982, Piquet 1987, Mansell 1992, Prost 1993, Hill 1996, Villeneuve 1997.'] },
  S2R3: { dec: '1997', riga: 'Jacques Villeneuve campione del mondo', foto: [F('foto_ax_1997.webp', 1.45, 'Villeneuve, FW19 · Silverstone 1997'), F('foto_s2_frentzen_p3.webp', 1.45, 'Le FW19 di Frentzen e Villeneuve · 1997')] },
  S3L1: { dec: '2006', riga: 'Debutta Nico Rosberg, figlio del campione 1982', foto: [F('foto_b7_rosbergn_p4.webp', 1.5, 'Rosberg, Williams · Montréal 2006')] },
  S3L2: { grande: '2008', righe: ['Nico Rosberg sul podio in Australia (3°) e a Singapore (2°).'] },
  S3L3: { grande: '2010', righe: ['Nico Hülkenberg in pole al GP del Brasile, al primo anno in Formula 1.'] },
  S3R1: { grande: '114', righe: ['vittorie della Williams: l\'ultima è il GP di Spagna 2012, con Pastor Maldonado.'] },
  S3R2: { dec: '2014', riga: 'Massa e Bottas: Williams 3ª tra i costruttori', foto: [F('foto_s3_massa_p5.webp', 1.5, 'Massa e Bottas · Silverstone 2014')] },
  S3R3: { grande: '2026', righe: ['Alexander Albon e Carlos Sainz con il motore Mercedes.'] },
  S3onore_foto: { foto: [F('foto_b7_villeneuvej_p6.webp', 1.52, 'La FW19 del titolo 1997')] }
};
delete PANNELLI_CONTENUTO.S1L1x;
// le schede (tappe della visita guidata): ingresso, poi i posti in ordine di tempo
const ORDINE = ['S1L1', 'S1L2', 'S1L3', 'S1R1', 'S1R2', 'S1I1', 'S1R3', 'S2I1', 'S2L1', 'S2I2', 'S2L2', 'S2R2', 'S3L1', 'S3L2', 'S3L3', 'S3R1', 'S3R2', 'S3R3'];
const POSTO = {};
const SCHEDE = [{ id: 'ingresso', tipo: 'sala', nome: 'Il museo', cam: [DX + 4.5, 2.4, ZUSCITA - 1.0], guarda: [2, 1.3, -20],
  kicker: 'Piano −2', titolo: 'Museo Williams',
  html: '<ul><li>Tre sale in fila in un capannone inglese, con le capriate bianche e la fascia blu: la Sala 1 va dal 1979 al 1993, la Sala 2 dal 1994 al 2005, la Sala 3 dal 2006 al 2026.</li><li>Tredici monoposto Williams, dalla FW07 della prima vittoria alla FW48, e cinque posti pronti con i pannelli; sulle isole al centro le campioni del mondo.</li><li>Usa le frecce qui sotto per passare da una tappa all\'altra, oppure tocca direttamente una vettura o un pannello.</li><li>Davanti a una vettura, trascina il dito per farla girare sulla pedana e usa due dita per avvicinarti.</li><li>Con «Esci dalla visita» torni a camminare liberamente.</li></ul>' }];
//@@CREDITI
const FOTO_CREDITI = /*@FOTO_CREDITI@*/;
$('btnCrediti').onclick = () => finestra('<h2>Crediti</h2><p><b>Modelli 3D delle vetture</b> (su Sketchfab, licenza <a href="https://creativecommons.org/licenses/by/4.0/deed.it" target="_blank" rel="noopener">CC BY 4.0</a> salvo dove scritto): ' + Object.values(MOD).map(([id, aut, nota, lic, nome]) => '<a href="https://sketchfab.com/3d-models/' + id + '" target="_blank" rel="noopener">' + nome + '</a> · ' + aut + (lic !== 'CC BY 4.0' ? ', ' + lic : '') + (nota ? ' (' + nota + ')' : '')).join('<br>') + '</p><p>Per il sito i modelli sono stati compressi e, dove serviva, riportati alla misura vera: FW16 e FW35 erano in una scala sbagliata e sono state portate alla lunghezza delle Williams della stessa epoca.</p><p><b>Foto d\'epoca</b> (da Wikimedia Commons, convertite in bianco e nero per le pareti):<br>' + FOTO_CREDITI.map(([a, b]) => a + ' · ' + b).join('<br>') + '</p><p><b>Dati</b>: arrivi di Jolpica-F1 (CC BY-NC-SA 4.0) controllati con Wikipedia; schede delle vetture: Wikipedia inglese.</p><p><b>Sale, luci e visita</b>: Tutto F1. Le sale sono ispirate a una fabbrica inglese con le capriate bianche; la scritta «Williams F1 Collection» è una grafica semplice disegnata da noi, non il marchio ufficiale.</p>');
const PODCAST = '/williams/podcast/williams.m4a';
