// Rifinisce il glb della facciata: materiali «unlit» per l'interno delle vetrine,
// vetture nelle vetrine (se ci sono), texture webp, compressione meshopt.
// Uso: node finisci.mjs in.glb out.glb [auto.json]
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS, KHRMaterialsUnlit, EXTMeshoptCompression } from '@gltf-transform/extensions';
import { dedup, prune, weld, textureCompress, meshopt, resample, join, flatten, simplify, unpartition } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder, MeshoptSimplifier } from 'meshoptimizer';
import sharp from 'sharp';
import fs from 'fs';

const [, , IN, OUT, AUTO] = process.argv;
await MeshoptEncoder.ready; await MeshoptDecoder.ready; await MeshoptSimplifier.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const doc = await io.read(IN);
const root = doc.getRoot();
const unlit = doc.createExtension(KHRMaterialsUnlit);
for (const m of root.listMaterials()) {
  if (m.getName().startsWith('unlit_')) m.setExtension('KHR_materials_unlit', unlit.createUnlit());
  if (m.getName() === 'vetro') { m.setDoubleSided(false); }
  if (m.getName() === 'luce') m.setEmissiveFactor([1.0, 0.82, 0.52]);
  if (m.getName() === 'facciata') m.setEmissiveFactor([0.9, 0.9, 0.9]);
}
// vetture nelle vetrine
if (AUTO && fs.existsSync(AUTO)) {
  const elenco = JSON.parse(fs.readFileSync(AUTO, 'utf8'));
  const scena = root.getDefaultScene() || root.listScenes()[0];
  for (const a of elenco) {
    const d2 = await io.read(a.file);
    const { mergeDocuments } = await import('@gltf-transform/functions');
    const mappa = mergeDocuments(doc, d2);
    const sc2 = mappa.get(d2.getRoot().listScenes()[0]);
    const nodo = doc.createNode('auto_' + a.nome).setTranslation(a.pos).setRotation(a.rot).setScale([a.scala, a.scala, a.scala]);
    for (const n of sc2.listChildren()) nodo.addChild(n);
    scena.addChild(nodo);
    sc2.dispose();
  }
}
await doc.transform(
  unpartition(), dedup(), flatten(), join(), weld(), prune(),
  textureCompress({ encoder: sharp, targetFormat: 'webp', quality: 86, resize: [2048, 2048] }),
);
// le texture non della facciata scendono a 1024 (telefono)
for (const t of root.listTextures()) {
  const n = t.getName() || t.getURI() || '';
}
await doc.transform(meshopt({ encoder: MeshoptEncoder, level: 'medium' }));
await io.write(OUT, doc);
console.log('scritto', OUT, (fs.statSync(OUT).size / 1048576).toFixed(2), 'MB');
