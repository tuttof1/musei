// Semplifica solo le maglie delle piante (materiali L_ph_potted: libere, senza mappa di luce) di un glb dell'arredo
import { NodeIO } from '/home/claude/.npm-global/lib/node_modules/@gltf-transform/cli/node_modules/@gltf-transform/core/dist/index.js';
import { ALL_EXTENSIONS } from '/home/claude/.npm-global/lib/node_modules/@gltf-transform/cli/node_modules/@gltf-transform/extensions/dist/index.js';
import { simplifyPrimitive, weld } from '/home/claude/.npm-global/lib/node_modules/@gltf-transform/cli/node_modules/@gltf-transform/functions/dist/index.js';
import { MeshoptSimplifier } from '/home/claude/.npm-global/lib/node_modules/@gltf-transform/cli/node_modules/meshoptimizer/index.js';
await MeshoptSimplifier.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
const doc = await io.read(process.argv[2]);
const ratio = +(process.argv[4] || 0.2);
let prima = 0, dopo = 0;
for (const mesh of doc.getRoot().listMeshes()) for (const p of mesh.listPrimitives()) {
  const n = (p.getMaterial() && p.getMaterial().getName()) || '';
  if (!n.startsWith('L_ph_potted')) continue;
  prima += p.getIndices().getCount() / 3;
  simplifyPrimitive(p, { simplifier: MeshoptSimplifier, ratio, error: 0.02, lockBorder: false });
  dopo += p.getIndices().getCount() / 3;
}
await io.write(process.argv[3], doc);
console.log('piante: triangoli', prima, '->', dopo);
