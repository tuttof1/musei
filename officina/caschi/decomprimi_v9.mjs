import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptDecoder } from 'meshoptimizer';
import { dequantize } from '@gltf-transform/functions';
await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
const doc = await io.read(process.argv[2]);
await doc.transform(dequantize());
for (const n of ['EXT_meshopt_compression','KHR_mesh_quantization']) { const e = doc.getRoot().listExtensionsUsed().find(x => x.extensionName === n); if (e) e.dispose(); }
await io.write(process.argv[3], doc);
