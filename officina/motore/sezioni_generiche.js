//@@COSTRUISCI_SALONE
async function costruisciSalone(k, prog) {
  if (SALONE_PRONTO[k] || SALONE_PRONTO[k + 'in']) return; SALONE_PRONTO[k + 'in'] = true;
  const geo = DATI.geo[k];                       // nella cupola le zone 2 e 3 non hanno una geometria propria
  if (geo) {
    const f = n => './' + geo + '_' + n, nomi = DATI.lm;
    const [g, ...lm] = await Promise.all([caricaGLB(f('sala.glb'), prog), ...nomi.map(n => caricaTex(f('lm_' + n + '.webp')))]);
    const LM = {};
    nomi.forEach((n, i) => { const t = lm[i]; t.channel = 1; t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; LM[n] = t; });
    if (!T.resina) T.resina = trameResina();
    const C = DATI.colori, GUADAGNO_MURI = (C.guadagno || 1) * GUADAGNO_BASE;
    const base = (lm, colore, kk = 1) => new THREE.MeshBasicMaterial({ color: colore, lightMap: lm, lightMapIntensity: LUCE * kk });
    const mMuro = base(LM.pareti, C.pareti, GUADAGNO_MURI), mFascia = base(LM.pareti, C.fascia || C.pareti, GUADAGNO_MURI * 0.8), mMuretto = base(LM.pareti, C.muro || C.pareti, GUADAGNO_MURI);
    const mCol = base(LM.pareti, C.colonne || C.pareti, GUADAGNO_MURI), mLeggio = base(LM.pareti, C.leggio || C.pareti, GUADAGNO_MURI);
    const mSoff = LM.soffitto ? base(LM.soffitto, C.soffitto || 0xffffff, GUADAGNO_MURI) : null;
    const mPav = M({ color: C.pavimento, map: T.resina, lightMap: LM.pavimento, lightMapIntensity: LUCE, roughness: C.lucido, metalness: 0, envMapIntensity: C.riflessi }, k);
    const mPed = M({ color: C.pedana, lightMap: LM.pedane, lightMapIntensity: LUCE, roughness: 0.28, metalness: 0, envMapIntensity: 0.4 }, k);
    const mLuce = (c, f) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(f), toneMapped: true });
    const lista = []; g.scene.traverse(o => { if (o.isMesh) lista.push(o); });
    for (const o of lista) {
      const n = o.name;
      if (n.startsWith('pavimento')) { o.material = mPav; o.userData.pavimento = true; }
      else if (n.startsWith('pareti')) o.material = mMuro;
      else if (n.startsWith('fascia')) o.material = mFascia;
      else if (n.startsWith('muro')) o.material = mMuretto;
      else if (n.startsWith('colonne')) o.material = mCol;
      else if (n.startsWith('soffitto') && mSoff) o.material = mSoff;
      else if (n.startsWith('leggio')) o.material = mLeggio;
      else if (n.startsWith('pedana')) o.material = mPed;
      else if (n.startsWith('led_')) { o.material = mLuce(DATI.led[n.slice(4, 6)], 1.6); o.userData.noRay = true; }
      else if (n.startsWith('striscia_')) { o.material = mLuce(DATI.strisce[n.split('_')[1].split('.')[0]], 1.4); o.userData.noRay = true; }
    }
    await materialiVeri(k, { pav: mPav, muro: mMuro, fascia: mFascia, col: mCol, leggio: mLeggio });
    sala.add(g.scene);
    await arredoSala(k);
  }
  for (const [nome, p] of Object.entries(DATI.posti)) {
    if (p.salone !== k) continue;
    const perno = new THREE.Group(); perno.position.set(p.x, p.h, p.z);
    perno.rotation.y = p.rot; sala.add(perno);
    const area = p.forma === 'rett'
      ? new THREE.Mesh(new THREE.BoxGeometry(p.d * 0.95, 2.2, p.w * 0.95), new THREE.MeshBasicMaterial({ visible: false }))
      : new THREE.Mesh(new THREE.CylinderGeometry(p.r * 0.95, p.r * 0.95, 2.2, 24), new THREE.MeshBasicMaterial({ visible: false }));
    area.position.y = 1.0; area.userData.fermata = nome; perno.add(area); CLIC.push(area);
    PERNI[nome] = { perno, giro: new THREE.Group(), ang: 0, vel: 0 };
    perno.add(PERNI[nome].giro);
  }
  allestimento(k);
  scritte(k);
  leggii(k);
  for (const s of SCHEDE) if (s.tipo === 'pannello' && DATI.posti[s.posto].salone === k) pannelloPosto(s.posto);
  creaAnelli(k);
  SALONE_PRONTO[k] = true;
  sporco = true;
}
//@@LEGGII
// leggii: uno per posto, girati verso il corridoio (il leggio vero è nella geometria cotta: qui solo la scritta)
function leggii(k) {
  for (const [nome, p] of Object.entries(DATI.posti)) {
    if (p.salone !== k) continue;
    const v = POSTO[nome]; if (!v) continue;
    const [x, z, r] = p.leggio;
    const m = MT(440, 620, (g, W, H) => {
      g.fillStyle = '#ffffff'; g.fillRect(0, 0, W, H);
      g.fillStyle = PAPAYA; g.fillRect(36, 44, 9, 58);
      g.fillStyle = INCH; g.font = '700 58px "Barlow Condensed"';
      let y = a_capo(g, v.tipo === 'auto' ? v.modello : v.titolo, 58, 96, 350, 60);
      g.font = '600 44px "Barlow Condensed"'; g.fillStyle = GRIGIO; g.fillText(v.tipo === 'auto' ? String(v.anno) : v.etichetta, 58, y + 6);
      g.font = '500 30px "Barlow"'; g.fillStyle = '#2b2a26';
      const righe = v.tipo === 'auto' ? v.piloti.slice(0, 4).map(t => t.replace(/ \(.*\)/, '')) : (v.leggio || []);
      righe.forEach((t, i) => g.fillText(t, 40, y + 90 + i * 42));
      if (v.campione) { g.fillStyle = PAPAYA; g.font = '700 30px "Barlow Condensed"'; g.fillText(v.campione, 40, H - 92); }
      g.fillStyle = PAPAYA; g.font = '600 26px "Barlow Condensed"'; g.letterSpacing = '4px'; g.fillText(v.tipo === 'auto' ? 'TOCCA LA VETTURA' : 'TOCCA IL PANNELLO', 40, H - 40);
    }, 0.96);
    const kk = 0.061;
    piano(0.44, 0.62, m, x + Math.sin(r) * kk, 0.86, z + Math.cos(r) * kk, r).userData.noRay = true;
  }
}
//@@LIMITED
// distanza massima prima di toccare una parete o un'altra pedana
function limiteD(az, ped) {
  const p0 = DATI.posti[ped], sx = Math.sin(az), sz = Math.cos(az), k = p0.salone;
  for (let t = 0.5; t < 14; t += 0.1) {
    const px = p0.x + sx * t, pz = p0.z + sz * t;
    if (!dentroArea(px, pz, salaGeo(p0), 0.35)) return t - 0.15;
    for (const nome in DATI.posti) if (nome !== ped && bordoPedana(nome, px, pz) < 0.25) return t - 0.15;
    for (const [x, z] of OST_VANO) if (Math.hypot(px - x, pz - z) < 0.6) return t - 0.15;   // il vetro dell'ascensore
  }
  return 14;
}
//@@AVVIA
async function avvia() {
  try {
    avanz(4, 'Caratteri…');
    await Promise.race([Promise.all(['700 40px "Barlow Condensed"', '600 40px "Barlow Condensed"', '400 20px "Barlow"', '500 20px "Barlow"', 'italic 20px "Source Serif 4"', '20px "Source Serif 4"'].map(f => document.fonts.load(f))), new Promise(r => setTimeout(r, 4000))]);
    avanz(8, 'Ascensore…'); await pausa();
    T.spazz = trameSpazzolato(); T.granito = trameGranito();
    avanz(12, DATI.testo_esterno); await pausa();
    costruisciEsterno();
    avanz(16, DATI.testo_sala1);
    await costruisciSalone('s1', k => avanz(16 + k * 30));
    avanz(48, 'Ascensore di vetro e scritte…'); await pausa();
    portaleSala(); costruisciCabina(); ascensoreDiVetro(); varchi();
    scene.add(new THREE.HemisphereLight(0xfff6ea, 0x8a8478, 0.6));
    dimensiona();
    avanz(70, 'Luci e riflessi…'); await pausa();
    impostaPorte(0);
    riflessiEsterno();
    aggiornaRiflessi('s1');
    envCab = cattura(BP.cabina.pos, 128);
    for (const m of matCabina) { m.envMap = envCab; m.needsUpdate = true; }
    avanz(90, 'Ultimi ritocchi…'); await pausa();
    inCabina();
    camera.position.copy(pos); camera.rotation.set(pitch, yaw, 0, 'YXZ');
    renderer.compile(scene, camera);
    renderer.render(scene, camera);
    avanz(100, 'Pronto');
    stato = 'pannello'; sporco = true;
    $('carica').classList.add('via');
    window.museoPronto = true;
    // poi le vetture della sala 1 (dalla più vicina), poi le altre sale e le loro vetture
    chiediSalone('s1').then(() => { coda.s1Fatto = true; return costruisciSalone('s2'); }).then(() => { aggiornaRiflessi('s2'); return costruisciSalone('s3'); })
      .then(() => { aggiornaRiflessi('s3'); window.saleTuttePronte = true; if (DATI.tipo === 'cupola') return chiediSalone('s2').then(() => chiediSalone('s3')); });
  } catch (e) {
    console.error(e);
    $('errore').style.display = 'flex'; $('errore').textContent = 'Errore nel caricamento del museo: ' + e.message;
  }
}
//@@PERCORSO_DENTRO
// percorso dentro una sala: una curva che gira attorno alle pedane
function percorsoDentro(a, b, k) {
  const punti = [a.clone()];
  let m = a.clone().add(b).multiplyScalar(0.5);
  for (let it = 0; it < 4; it++) {
    for (const [x, z, r] of ostacoli()) {
      for (const kk of [0.25, 0.5, 0.75]) {
        const p = kk === 0.5 ? m : (kk < 0.5 ? a.clone().lerp(m, kk * 2) : m.clone().lerp(b, (kk - 0.5) * 2));
        const dx = p.x - x, dz = p.z - z, d = Math.hypot(dx, dz);
        if (d < r && Math.hypot(a.x - x, a.z - z) > r * 0.9 && Math.hypot(b.x - x, b.z - z) > r * 0.9) {
          const ux = d > 1e-3 ? dx / d : 1, uz = d > 1e-3 ? dz / d : 0;
          m.x += ux * (r - d) * 1.6; m.z += uz * (r - d) * 1.6;
        }
      }
    }
  }
  dentroSalaPunto(m, k);
  punti.push(m, b.clone());
  return new THREE.CatmullRomCurve3(punti, false, 'centripetal');
}
// il visitatore (cerchio di 30 cm) tocca un leggio, il vetro dell'ascensore o una pedana?
function inOstacolo(q, extra = 0) {
  for (const [x, z, r] of OST) if (Math.hypot(q.x - x, q.z - z) < r - 0.005 + extra) return true;
  for (const [x, z, r] of OST_VANO) if (Math.hypot(q.x - x, q.z - z) < r - 0.005 + extra) return true;
  for (const nome in DATI.posti) if (bordoPedana(nome, q.x, q.z) < MARGINE_PED - 0.005 + extra) return true;
  return false;
}
