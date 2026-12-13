// metallo non oltre 0,5 (grigi e argento come la MP4-20) + conta facce
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';
await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const [src, dst] = process.argv.slice(2);
const doc = await io.read(src);
let n = 0;
for (const m of doc.getRoot().listMaterials()) { if (m.getMetallicFactor() > 0.5) { m.setMetallicFactor(0.5); n++; } }
await io.write(dst, doc);
console.log('metallo ridotto su', n, 'materiali');
