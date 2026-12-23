// Loose gumballs and marshmallows: they roll when paint lands near, when Pip runs through them, and drop into the river with a plop. Visual only.
import * as THREE from 'three';
const SPOTS = [[-6.4, 47.6], [5.8, 50.6], [-19, 45.4], [15.6, 44.4], [-1.2, 34.4], [-13.4, 33], [9.8, 34], [-24.6, 28.4], [24.4, 24], [18.4, 24], [-2.4, 21.4], [-8.8, 9.6], [6.4, 8.2], [15.6, 11.2], [-13.6, 13.4], [1.8, 13.4], [-4.8, -2.6], [5, -3.2], [-9.4, -15.8], [9, -16.4], [-16.6, -11.8], [16.8, -2.2], [-9.4, -24.4], [9, -24.8], [-19.6, -38], [19.4, -37.6], [-4.4, -47], [4.6, -46.6]], COL = ['#ff4f7d', '#ffd23c', '#37d6a0', '#9a6bf5', '#ff962b', '#45cdf0', '#ffffff'];
export function createMarbles(G, gum, marsh, M) {
  const EACH = G.mobile ? 3 : 5, N = SPOTS.length * EACH, n = [0, 0], items = [], q = new THREE.Quaternion(), ax = new THREE.Vector3(), one = new THREE.Vector3(1, 1, 1), m4 = new THREE.Matrix4(), col = new THREE.Color(), R = G.layout.river;
  const mesh = [new THREE.InstancedMesh(gum, M.gloss, N), new THREE.InstancedMesh(marsh, M.matte, SPOTS.length)];
  SPOTS.forEach(([x, z], s) => { for (let i = 0; i <= EACH; i++) { const k = i === EACH ? 1 : 0, a = i * 6.283 / EACH + s, d = k ? .02 : .36 + (i % 2) * .14; items.push({ k, i: n[k]++, r: k ? .24 : .17, home: [x + Math.cos(a) * d, z + Math.sin(a) * d], p: new THREE.Vector3(), v: new THREE.Vector3(), q: new THREE.Quaternion(), on: false, rest: 0 }); col.set(k ? ['#ffb3d0', '#ffffff', '#bff2dc'][s % 3] : COL[(s * 2 + i) % 7]); mesh[k].setColorAt(items.at(-1).i, col); } });
  const set = b => { m4.compose(b.p, b.q, one); if (b.k) m4.multiply(LIFT); mesh[b.k].setMatrixAt(b.i, m4); mesh[b.k].instanceMatrix.needsUpdate = true; }, LIFT = new THREE.Matrix4().makeTranslation(0, -.17, 0);
  const reset = () => { for (const b of items) { b.p.set(b.home[0], b.k ? .17 : b.r, b.home[1]); b.v.set(0, 0, 0); b.q.identity(); b.on = false; b.rest = 0; set(b); } }; reset();
  for (const m of mesh) { m.castShadow = m.receiveShadow = true; m.frustumCulled = false; m.userData.moves = true; m.name = 'marbles'; }
  const push = (x, y, z, rad, k) => { for (const b of items) { const dx = b.p.x - x, dz = b.p.z - z, d = Math.hypot(dx, (b.p.y - y) * .6, dz); if (d > rad || b.p.y < -.1) continue; const f = k * (1 - d / rad * .7), h = Math.hypot(dx, dz) || 1; b.v.x += dx / h * f; b.v.z += dz / h * f; b.v.y += f * .7; b.on = true; b.rest = 0; } };
  G.events.on('impact', e => push(e.point.x, e.point.y, e.point.z, .9 + (e.power || 1) * .25, 2.6)); G.events.on('ring:start', e => push(e.pos.x ?? e.pos[0], 0, e.pos.z ?? e.pos[2], 12, 4)); G.events.on('level:reset', reset);
  return { meshes: mesh, push, update(dt) {
    const P = G.player?.pos; if (P && P.y < 1) for (const b of items) { const dx = b.p.x - P.x, dz = b.p.z - P.z; if (dx * dx + dz * dz < .3 && !(b.on && b.v.lengthSq() > 5)) push(P.x, .1, P.z, .8, 2.3); }
    for (const b of items) {
      if (!b.on) continue; b.v.y -= 12 * dt; b.p.addScaledVector(b.v, dt); const lo = b.k ? .17 : b.r, inR = b.p.z > R.z0 && b.p.z < R.z1 && !R.bridges.some(q => b.p.x > q[0] && b.p.x < q[1]);
      if (b.p.y < lo && !(inR && b.p.y < lo + .3)) { b.p.y = lo; b.v.y = b.v.y < -.7 ? b.v.y * -.45 : 0; const f = Math.exp(-dt * (b.k ? 3 : .9)); b.v.x *= f; b.v.z *= f; }
      if (b.p.y < -.62) { b.p.y = -.62; b.v.set(.5, 0, 0); if (b.p.x > 34) { b.on = false; b.p.y = -3; } } // floats off down the chocolate
      const sp = Math.hypot(b.v.x, b.v.z); if (sp > .01 && b.p.y > -.5) b.q.premultiply(q.setFromAxisAngle(ax.set(b.v.z / sp, 0, -b.v.x / sp), sp / b.r * dt));
      if (b.p.y > -.3) for (const o of G.physics.near(b.p.x, b.p.z)) { if (o.see || b.p.y > o.y + o.hy || b.p.y < o.y - o.hy) continue; const dx = b.p.x - o.x, dz = b.p.z - o.z, lx = dx * o.c - dz * o.s, lz = dx * o.s + dz * o.c, px = o.hx + b.r - Math.abs(lx), pz = o.hz + b.r - Math.abs(lz); if (px <= 0 || pz <= 0) continue; let nx = 0, nz = 0, pen; if (px < pz) { nx = Math.sign(lx) || 1; pen = px; } else { nz = Math.sign(lz) || 1; pen = pz; } const wx = nx * o.c + nz * o.s, wz = -nx * o.s + nz * o.c, vn = b.v.x * wx + b.v.z * wz; b.p.x += wx * pen; b.p.z += wz * pen; if (vn < 0) { b.v.x -= wx * vn * 1.6; b.v.z -= wz * vn * 1.6; } }
      if (b.v.lengthSq() < .01 && b.p.y <= lo + .01) { if ((b.rest += dt) > .3) { b.on = false; if (b.k) b.q.identity(); } } else b.rest = 0; set(b);
    }
  } };
}
