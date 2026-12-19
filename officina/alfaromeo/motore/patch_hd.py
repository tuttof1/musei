# Dal motore a sale (v1) al motore a sale con la qualità della Williams v4 (v2): arredo cotto, ostacoli dell'arredo, vernice,
# riflesso vero, effetti, vista HD, foto. Scrive motore_b_hd.js (motore_a_sale.js resta uguale; qualita_sale.js va tra museo e parte B).
import os
QUI = os.path.dirname(os.path.abspath(__file__))
s = open(os.path.join(QUI, 'motore_b_sale.js')).read()

def sost(vecchio, nuovo, conta=1):
    global s
    assert s.count(vecchio) == conta, (s.count(vecchio), vecchio[:80])
    s = s.replace(vecchio, nuovo)

# 1. l'arredo arriva con la sala (prima dei riflessi, così compare anche nelle mappe dei riflessi)
sost("    if (base === 'pavimento') o.userData.pavimento = true;\n  }\n  sala.add(g.scene);\n",
     "    if (base === 'pavimento') o.userData.pavimento = true;\n  }\n  sala.add(g.scene);\n  try { await arredoSala(k); } catch (e) { console.error('Arredo non caricato', e); }\n")
# 2. vernice lucida sulle vetture
sost("    sistemaMateriali(root, s.metal ?? 0.5);\n", "    sistemaMateriali(root, s.metal ?? 0.5);\n    vernice(root);\n")
# 3. disegno con gli effetti / il panorama
sost("  piazzaEtichetta();\n  renderer.render(scene, camera);\n", "  piazzaEtichetta();\n  renderizza();\n")
# 4. nella vista HD si trascina per guardarsi intorno
sost("  } else if (stato === 'libero' || stato === 'giro' || stato === 'pannello') {\n    const k = (camera.fov * Math.PI / 180) / innerHeight * 1.05;\n    yaw += dx * k; pitch = clamp(pitch + dy * k, stato === 'pannello' ? -1.0 : -0.75, stato === 'pannello' ? 1.0 : 0.75); sporco = true;",
     "  } else if (stato === 'libero' || stato === 'giro' || stato === 'pannello' || stato === 'pano') {\n    const k = (camera.fov * Math.PI / 180) / innerHeight * 1.05;\n    yaw += dx * k; pitch = clamp(pitch + dy * k, stato === 'pannello' || stato === 'pano' ? -1.1 : -0.75, stato === 'pannello' || stato === 'pano' ? 1.1 : 0.75); sporco = true;")
# 5. ostacoli dell'arredo per la visita guidata e per l'inquadratura delle vetture
sost("function ostacoli(quota) { return Object.values(DATI.posti).filter(p => Math.abs(p.y - quota) < 0.8).map(p => [p.x, p.z, (p.forma === 'cerchio' ? p.r : p.w / 2) + 0.7]); }",
     "function ostacoli(quota) { return Object.values(DATI.posti).filter(p => Math.abs(p.y - quota) < 0.8).map(p => [p.x, p.z, (p.forma === 'cerchio' ? p.r : Math.hypot(p.w, p.d) / 2) + 0.7]).concat(OST_ARREDO.map(([x, z, r]) => [x, z, r + 0.45])); }\n"
     "// il volo non passa dentro le pedane e l'arredo: i punti della curva vengono spinti fuori dai cerchi (non quelli vicini a partenza e arrivo)\n"
     "function aggira(curva, quota) {\n"
     "  const N = 56, pts = curva.getPoints(N), A = pts[0], Bf = pts[N], obs = ostacoli(quota);\n"
     "  const libero = (x, z) => obs.every(([ox, oz, r]) => Math.hypot(x - ox, z - oz) >= r - 0.02);\n"
     "  for (let it = 0; it < 6; it++) {\n"
     "    for (let i = 1; i < N; i++) {\n"
     "      const p = pts[i]; if (Math.hypot(p.x - A.x, p.z - A.z) < 1.2 || Math.hypot(p.x - Bf.x, p.z - Bf.z) < 1.2) continue;\n"
     "      for (const [ox, oz, r] of obs) { const dx = p.x - ox, dz = p.z - oz, d = Math.hypot(dx, dz); if (d < r) { const ux = d > 1e-3 ? dx / d : 1, uz = d > 1e-3 ? dz / d : 0; p.x = ox + ux * r; p.z = oz + uz * r; } }\n"
     "    }\n"
     "    if (it < 5) for (let i = 1; i < N; i++) { const p = pts[i], q = pts[i - 1], t = pts[i + 1], nx = (q.x + t.x) / 2, nz = (q.z + t.z) / 2; if (libero(nx, nz)) { p.x = p.x * 0.5 + nx * 0.5; p.z = p.z * 0.5 + nz * 0.5; } }\n"
     "  }\n"
     "  return new THREE.CatmullRomCurve3(pts, false, 'centripetal');\n"
     "}")
sost("    pts.push(b.clone()); return new THREE.CatmullRomCurve3(pts, false, 'centripetal');",
     "    pts.push(b.clone()); return aggira(new THREE.CatmullRomCurve3(pts, false, 'centripetal'), qa);")
sost("  return new THREE.CatmullRomCurve3([a.clone(), m, b.clone()], false, 'centripetal');\n}",
     "  return aggira(new THREE.CatmullRomCurve3([a.clone(), m, b.clone()], false, 'centripetal'), qa);\n}")
sost("    for (const n of peds) if (n !== ped && bordoPedana(n, px, pz) < 0.25) return t - 0.15;\n",
     "    for (const n of peds) if (n !== ped && bordoPedana(n, px, pz) < 0.25) return t - 0.15;\n    for (const [ox, oz, r, h] of OST_ARREDO) if (h >= 1.5 && Math.hypot(px - ox, pz - oz) < r + 0.3) return t - 0.15;\n")
# 6. ridimensionare effetti e riflesso; accendere tasti e effetti quando il museo è pronto
sost("  applicaOffset(); renderer.setPixelRatio(pr); renderer.setSize(w, h, false); sporco = true;\n}",
     "  applicaOffset(); renderer.setPixelRatio(pr); renderer.setSize(w, h, false); ridimensionaQualita(); sporco = true;\n}")
sost("    $('carica').classList.add('via');\n", "    $('carica').classList.add('via');\n    avviaQualita();\n")
# 7. per le prove
sost("  joy(x, y) { joy.x = x; joy.y = y; }\n};", "  joy(x, y) { joy.x = x; joy.y = y; },\n  apriPanorama: id => apriPanorama(DATI.panorami.find(p => p.id === id)), chiudiPanorama, get pano() { return PANO.attivo; }, get vistaVicina() { return PANO.vicino && PANO.vicino.id; }, OST_ARREDO, percorso, get alta() { return ALTA; }, get effetti() { return !!PP; }\n};")
open(os.path.join(QUI, 'motore_b_hd.js'), 'w').write(s)
print('motore_b_hd.js scritto')
# parte A: le ombre finte sotto le vetture si riconoscono (per l'esportazione della scena verso i panorami: lì le ombre sono vere)
a = open(os.path.join(QUI, 'motore_a_sale.js')).read()
v = "  m.rotation.x = -Math.PI / 2; m.position.y = 0.004; m.renderOrder = 1; m.userData.noRay = true;\n  return m;"
assert a.count(v) == 1
a = a.replace(v, "  m.rotation.x = -Math.PI / 2; m.position.y = 0.004; m.renderOrder = 1; m.userData.noRay = true; m.userData.ombra = true;\n  return m;")
open(os.path.join(QUI, 'motore_a_hd.js'), 'w').write(a)
print('motore_a_hd.js scritto')
