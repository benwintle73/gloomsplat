// Stand-in level for render work: every collision box as a rounded toy, plus test spheres and a "creature".
import * as THREE from 'three'; import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
const PAL = ['#ff5a4e', '#ff9a2e', '#ffd23c', '#3fd9a4', '#2f8cff', '#8a5cf6', '#ff77b7', '#fff5e2'];
export async function createLevel(G) {
  const g = new THREE.Group(), M = PAL.map((c, i) => new THREE.MeshPhysicalMaterial({ color: c, roughness: .42, clearcoat: i % 2 ? .8 : 0, clearcoatRoughness: .12 })); let n = 0;
  for (const b of G.layout.boxes) { const o = new THREE.Mesh(new RoundedBoxGeometry(b.hx * 2, b.hy * 2, b.hz * 2, 4, Math.min(.18, b.hx * .8, b.hy * .8, b.hz * .8)), M[b.kind === 'warehouse' ? 7 : b.kind === 'wall' ? 3 : n++ * 5 % 8]); o.position.set(b.x, b.y, b.z); o.rotation.y = b.yaw; o.castShadow = !b.see; g.add(o); }
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(60, 104, 1, 1).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#f3cf98', roughness: .8 })); ground.position.z = 2; g.add(ground);
  const sea = new THREE.Mesh(new THREE.PlaneGeometry(500, 500).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#69c8f2', roughness: .2 })); sea.position.y = -2.2; g.add(sea);
  for (let i = 0; i < 24; i++) { const a = i / 24 * 6.28, o = new THREE.Mesh(new THREE.SphereGeometry(16, 32, 16), M[i % 7]); o.scale.y = .8 + i % 3 * .5; o.position.set(Math.cos(a) * 130, -3, Math.sin(a) * 130); g.add(o); }
  PAL.forEach((c, i) => { const o = new THREE.Mesh(new THREE.SphereGeometry(.5, 48, 32), new THREE.MeshPhysicalMaterial({ color: c, roughness: .12 + i * .1, clearcoat: i & 1, metalness: i === 6 ? 1 : 0 })); o.position.set(-6 + i * 1.15, .5, 46); o.castShadow = true; g.add(o); });
  const cr = new THREE.Group(); [['#ff77b7', 0, .55, .5], ['#fff5e2', .17, .8, .13], ['#fff5e2', -.17, .8, .13]].forEach(([c, x, y, r]) => { const m = new THREE.MeshPhysicalMaterial({ color: c, roughness: .5, clearcoat: .3 }); m.userData.keepColour = true; const o = new THREE.Mesh(new THREE.SphereGeometry(r, 48, 32), m); o.position.set(x, y, r < .2 ? .42 : 0); o.castShadow = true; cr.add(o); });
  for (const [x, z] of [[-1, 44], [-9, 28], [-5, -3], [21, -11], [-4, -33]]) { const c = cr.clone(); c.position.set(x, 0, z); G.scene.add(c); }
  G.scene.add(g); return { group: g, ground, update() { } };
}
