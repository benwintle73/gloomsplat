// STAND-IN blocks (level area replaces this). Interface: see docs/LEVEL2.md
import * as THREE from 'three';
const COL = { gumdrop: '#ff77b7', macaron: '#3fd9a4', wafer: '#f0c07a', lolly: '#fff5e2', chocbar: '#8a5030', cupcake: '#ff9a2e', donut: '#8a5cf6', machine: '#ff5a4e', castle: '#c98a4e', tower: '#c98a4e', wall: '#e0b070', deck: '#f0c07a' };
export async function createLevel(G, progress = () => { }) {
  const group = new THREE.Group(), M = {}, mat = c => M[c] ||= new THREE.MeshStandardMaterial({ color: c }); const ground = new THREE.Mesh(new THREE.PlaneGeometry(64, 112).rotateX(-Math.PI / 2).translate(0, 0, 0), mat('#ffd9e8')); ground.receiveShadow = true; group.add(ground);
  for (const b of G.layout.boxes) { if (b.kind === 'river') continue; const m = new THREE.Mesh(new THREE.BoxGeometry(b.hx * 2, b.hy * 2, b.hz * 2), mat(COL[b.kind] || '#fff5e2')); m.position.set(b.x, b.y, b.z); m.rotation.y = b.yaw; m.castShadow = m.receiveShadow = true; group.add(m); }
  const tg = G.layout.targets.map(t => { const m = new THREE.Mesh(new THREE.CylinderGeometry(t.r, t.r, .2, 32).rotateX(Math.PI / 2), mat('#ffd23c')); m.userData.moves = true; group.add(m); return m; }), gate = new THREE.Mesh(new THREE.BoxGeometry(7.4, 4.4, .8), mat('#5a3020')); gate.position.set(0, 2.2, -20.6); group.add(gate);
  G.scene.add(group); progress(1); return { group, ground, update() { const X = G.mission; if (!X?.targets) return; X.targets.forEach((t, i) => tg[i].position.copy(t.pos)); gate.visible = !X.open; } };
}
