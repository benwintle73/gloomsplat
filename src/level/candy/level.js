// Level 2, Candy Kingdom. Shapes, vertex colours and soft light come from tools/blender/candy_*.py; this file gives them materials and keeps them moving.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { createMaterials } from './materials.js';
import { createMotion } from './motion.js';
import { createMarbles } from './marbles.js';
// the model ships gzipped; pass through if the server already decoded it
const inflate = b => { const h = new Uint8Array(b, 0, 2); return h[0] === 0x1f && h[1] === 0x8b ? new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : b; }, NOCAST = new Set(['glow', 'glass', 'backdrop', 'ground', 'flow']);
export async function createLevel(G, progress = () => { }) {
  const group = new THREE.Group(); group.name = 'level'; let n = 0, ground; const tick = () => progress(Math.min(.9, ++n / 11));
  const [M, gltf] = await Promise.all([createMaterials(G, tick), fetch(G.assetBase + `models/candy${G.mobile ? '_lite' : ''}.glb.bin`).then(r => { if (!r.ok) throw new Error('candy model ' + r.status); return r.arrayBuffer(); }).then(inflate).then(b => { tick(); return new GLTFLoader().parseAsync(b, ''); })]); tick();
  const parts = {}; gltf.scene.traverse(o => { if (!o.isMesh) return; const [name, mat] = (o.userData.name || o.name).split('|'); (parts[name] ||= {})[mat] = o.geometry; });
  const mesh = (name, k) => { const o = new THREE.Mesh(parts[name][k], M[k]); o.name = name + '_' + k; o.castShadow = !NOCAST.has(k); o.receiveShadow = true; return o; };
  const part = name => { const g = new THREE.Group(); g.name = name; for (const k in parts[name]) { const o = mesh(name, k); o.userData.moves = true; g.add(o); } return g; };
  for (const name in parts) if (!name.startsWith('m_')) for (const k in parts[name]) { const o = mesh(name, k); o.matrixAutoUpdate = false; if (name[0] === name[0].toUpperCase()) o.castShadow = false; if (k === 'ground') { ground = o; o.name = 'ground'; } group.add(o); }
  const marbles = createMarbles(G, parts.m_gum.gloss, parts.m_marsh.matte, M), motion = createMotion(G, { parts, part, M, group }); group.add(...marbles.meshes);
  G.scene.add(group); let time = 0; motion.update(0, 0); group.updateMatrixWorld(true); progress(1);
  return { group, ground, materials: M, update(dt) { time += dt; marbles.update(dt); motion.update(dt, time); } };
}
