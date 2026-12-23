// Loose toy stacks: little cubes, rings and balls that topple when paint lands nearby or somebody runs through. Visual only, one instanced mesh per shape.
import * as THREE from 'three';
const SPOTS = [[-9.0, 40.4, 0], [4.0, 40.8, 1], [-13.6, 42.6, 2], [12.8, 40.2, 0], [-12.9, 5.2, 1], [9.4, 5.6, 2], [12.9, -5.4, 0], [12.9, -13.6, 1], [14.6, -27.2, 2], [-11.8, -23.5, 0], [.9, -19.6, 1], [6.6, -46.2, 2], [11.7, -46.4, 0], [-27.6, 24.5, 1], [27.6, 29.5, 0], [-12.2, 34.6, 2], [9.8, 34.8, 1], [22.2, -5.2, 0]];
const COL = ['#ff5a4e', '#ffd23c', '#3fd9a4', '#2f8cff', '#8a5cf6', '#ff9a2e', '#ff77b7'];
export function createKicks(G, geo, material) {
  const items = [], count = { cube: 0, ring: 0, ball: 0 }, m4 = new THREE.Matrix4(), one = new THREE.Vector3(1, 1, 1), q = new THREE.Quaternion(), ax = new THREE.Vector3();
  const add = (kind, x, y, z, r, yaw, c) => items.push({ kind, i: count[kind]++, r, c, home: new THREE.Vector3(x, y, z), yaw, p: new THREE.Vector3(), v: new THREE.Vector3(), w: new THREE.Vector3(), q: new THREE.Quaternion(), on: false, rest: 0 });
  SPOTS.forEach(([x, z, k], s) => {
    const c = n => COL[(s * 2 + n) % 7];
    if (k === 0) { [[-.23, 0], [.23, 0], [0, 1], [.02, 2]].forEach(([dx, l], n) => add('cube', x + dx, .21 + l * .42, z + (l === 2 ? .02 : 0), .21, (n * 1.7 + s) % .5 - .25, c(n))); }
    if (k === 1) { for (let n = 0; n < 5; n++) add('ring', x + (n % 2 ? .015 : -.015), .085 + n * .165, z, .1, n, c(n)); add('ball', x, 1.0, z, .2, 0, c(5)); }
    if (k === 2) { for (const [dx, dz, n] of [[0, .24, 0], [-.22, -.13, 1], [.22, -.13, 2]]) add('ball', x + dx, .2, z + dz, .2, n * 2, c(n)); add('ball', x, .52, z, .2, 1, c(3)); }
  });
  const mesh = {}, col = new THREE.Color(); for (const k in count) { const o = mesh[k] = new THREE.InstancedMesh(geo[k], material, count[k]); o.name = 'kick_' + k; o.castShadow = o.receiveShadow = true; o.frustumCulled = false; o.userData.moves = true; }
  const set = b => { mesh[b.kind].setMatrixAt(b.i, m4.compose(b.p, b.q, one)); mesh[b.kind].instanceMatrix.needsUpdate = true; };
  const reset = () => { for (const b of items) { b.p.copy(b.home); b.q.setFromAxisAngle(ax.set(0, 1, 0), b.yaw); b.v.set(0, 0, 0); b.on = false; b.rest = 0; set(b); } };
  for (const b of items) mesh[b.kind].setColorAt(b.i, col.set(b.c)); reset();
  const push = (x, y, z, R, k) => { for (const b of items) { const dx = b.p.x - x, dy = b.p.y - y, dz = b.p.z - z, d = Math.hypot(dx, dy * .6, dz); if (d > R) continue; const f = k * (1 - d / R * .7), h = Math.hypot(dx, dz) || 1; b.v.x += dx / h * f; b.v.z += dz / h * f; b.v.y += f * .75; b.w.set(dz / h * f * 3, f * (b.i % 2 ? 1 : -1), -dx / h * f * 3); b.on = true; b.rest = 0; } };
  G.events.on('impact', e => push(e.point.x, e.point.y, e.point.z, .8 + (e.power || 1) * .25, 2.2)); G.events.on('mission:stage', e => { if (e.stage === 0) reset(); });
  return {
    meshes: Object.values(mesh),
    update(dt) {
      const P = G.player?.pos; if (P) for (const b of items) { const dx = b.p.x - P.x, dz = b.p.z - P.z, d = dx * dx + dz * dz; if (d < .3 && b.p.y - P.y < 1.7 && !(b.on && b.v.lengthSq() > 4)) push(P.x, b.p.y - .1, P.z, .8, 1.9); }
      for (const b of items) {
        if (!b.on) continue; b.v.y -= 11 * dt; b.p.addScaledVector(b.v, dt); const a = b.w.length() * dt; if (a > 1e-5) b.q.premultiply(q.setFromAxisAngle(ax.copy(b.w).normalize(), a));
        if (b.p.y < b.r) { b.p.y = b.r; if (b.v.y < -.6) b.v.y *= -.42; else b.v.y = 0; const f = Math.exp(-dt * (b.kind === 'ball' ? 1.1 : 5)); b.v.x *= f; b.v.z *= f; if (b.kind === 'ball') b.w.set(b.v.z / b.r, 0, -b.v.x / b.r); else b.w.multiplyScalar(f); }
        for (const o of G.physics.near(b.p.x, b.p.z)) { if (b.p.y > o.y + o.hy || b.p.y < o.y - o.hy) continue; const dx = b.p.x - o.x, dz = b.p.z - o.z, lx = dx * o.c - dz * o.s, lz = dx * o.s + dz * o.c, px = o.hx + b.r - Math.abs(lx), pz = o.hz + b.r - Math.abs(lz); if (px <= 0 || pz <= 0) continue; let nx = 0, nz = 0, pen; if (px < pz) { nx = Math.sign(lx) || 1; pen = px; } else { nz = Math.sign(lz) || 1; pen = pz; } const wx = nx * o.c + nz * o.s, wz = -nx * o.s + nz * o.c, vn = b.v.x * wx + b.v.z * wz; b.p.x += wx * pen; b.p.z += wz * pen; if (vn < 0) { b.v.x -= wx * vn * 1.5; b.v.z -= wz * vn * 1.5; } }
        if (b.v.lengthSq() < .01 && b.p.y <= b.r + .01) { if ((b.rest += dt) > .3) { b.on = false; if (b.kind !== 'ball') settle(b); } } else b.rest = 0; set(b);
      }
    },
  };
  // lay a cube or ring down on its nearest flat side
  function settle(b) { ax.set(0, 1, 0).applyQuaternion(q.copy(b.q).invert()); const n = new THREE.Vector3(); if (b.kind === 'ring') n.set(0, Math.sign(ax.y) || 1, 0); else { const x = Math.abs(ax.x), y = Math.abs(ax.y), z = Math.abs(ax.z); if (x > y && x > z) n.x = Math.sign(ax.x); else if (y > z) n.y = Math.sign(ax.y); else n.z = Math.sign(ax.z); } n.applyQuaternion(b.q); b.q.premultiply(q.setFromUnitVectors(n, ax.set(0, 1, 0))); b.p.y = b.kind === 'ring' ? .085 : b.r; }
}
