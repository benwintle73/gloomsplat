// The toy factory. Geometry, vertex colours and baked soft light come from tools/blender/level_*.py; this file only gives it materials and keeps it moving.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { createMaterials } from './materials.js';
import { createCrane } from './crane.js';
import { createKicks } from './kicks.js';
import { createMotion } from './motion.js';
// the model ships gzipped; pass through if the server already decoded it
const inflate = b => { const h = new Uint8Array(b, 0, 2); return h[0] === 0x1f && h[1] === 0x8b ? new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : b; };
export async function createLevel(G, progress = () => { }) {
  const { layout } = G, group = new THREE.Group(); group.name = 'level'; let done = 0; const tick = () => progress(Math.min(.9, ++done / 9));
  const [M, gltf] = await Promise.all([createMaterials(G, tick), fetch(G.assetBase + `models/level${G.mobile ? '_lite' : ''}.glb.bin`).then(r => r.arrayBuffer()).then(inflate).then(b => { tick(); return new GLTFLoader().parseAsync(b, ''); })]); tick();
  const parts = {}; let ground; gltf.scene.traverse(o => { if (!o.isMesh) return; const [name, mat] = (o.userData.name || o.name).split('|'); (parts[name] ||= {})[mat] = o.geometry; });
  const shade = (o, mat) => { o.castShadow = mat !== 'glow' && mat !== 'glass' && mat !== 'backdrop' && mat !== 'ground'; o.receiveShadow = true; if (mat === 'glass') o.renderOrder = 2; return o; };
  // a moving part as a group of meshes in its own space
  const part = (name, cast = true) => { const g = new THREE.Group(); g.name = name; for (const k in parts[name]) { const o = shade(new THREE.Mesh(parts[name][k], M[k]), k); o.name = name + '_' + k; o.castShadow &&= cast; o.userData.moves = true; g.add(o); } return g; };
  for (const name in parts) { if (/^[mp]_/.test(name)) continue; for (const k in parts[name]) { const o = shade(new THREE.Mesh(parts[name][k], M[k]), k); o.name = name + '_' + k; o.matrixAutoUpdate = false; group.add(o); if (k === 'ground') { ground = o; o.name = 'ground'; } } }
  const wg = new THREE.PlaneGeometry(560, 63); wg.rotateX(-Math.PI / 2); { const p = wg.attributes.position, u = wg.attributes.uv; for (let i = 0; i < p.count; i++) u.setXY(i, p.getX(i) / 11, -p.getZ(i) / 11); } const water = new THREE.Mesh(wg, M.canal); water.name = 'water'; water.position.set(0, layout.waterY, -81.5); water.receiveShadow = true; group.add(water);
  const crane = createCrane(layout, { beam: part('m_trolley'), cart: part('m_cart'), cable: part('m_cable'), hub: part('m_hub'), finger: part('m_finger'), engine: part('m_engine'), fan: part('m_fan') }); group.add(crane.group);
  const kicks = createKicks(G, { cube: parts.p_cube.gloss, ring: parts.p_ring.gloss, ball: parts.p_ball.gloss }, M.gloss); group.add(...kicks.meshes);
  const motion = createMotion(G, { parts, part, M, group });
  G.scene.add(group); group.updateMatrixWorld(true); progress(1); let time = 0;
  return { group, ground, materials: M, setCrane: crane.set, update(dt) { time += dt; crane.update(dt); kicks.update(dt); motion.update(dt, time); M.canal.map.offset.set(Math.sin(time * .1) * .12, time * .012); } };
}
