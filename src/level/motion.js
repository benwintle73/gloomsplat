// Idle life: pinwheels, wind-up keys, music box, jack-in-the-box, assembly line, boat, balloons, ferris wheel. Everything is preallocated.
import * as THREE from 'three';
export function createMotion(G, { parts, part, M, group }) {
  const { layout } = G, D = new THREE.Object3D(), find = k => layout.boxes.filter(b => b.kind === k);
  const inst = (name, n, cast = true, mat = 'gloss') => { const o = new THREE.InstancedMesh(parts[name][mat], M[mat], n); o.name = name; o.castShadow = cast; o.receiveShadow = true; o.frustumCulled = false; o.userData.moves = true; o.instanceMatrix.setUsage(THREE.DynamicDrawUsage); group.add(o); return o; };
  const set = (o, i) => { D.updateMatrix(); o.setMatrixAt(i, D.matrix); }, place = (x, y, z, rx = 0, ry = 0, rz = 0, s = 1) => { D.position.set(x, y, z); D.rotation.set(rx, ry, rz, 'YXZ'); D.scale.setScalar(s); };
  // pinwheels: the big one on the dock mast, small ones on fence and gate
  const mast = find('mast')[0], pins = [[mast.x, 8.3, mast.z + .5, 0, 1.15, .9], [-29.6, 5.3, 45, Math.PI / 2, .42, 2], [29.6, 5.3, 43, -Math.PI / 2, .42, -2.3], [-19.5, 4.3, 37.8, 0, .42, 1.7], [13, 4.3, 37.8, 0, .42, -2.1], [-29.6, 5.3, -9, Math.PI / 2, .42, 2.2]], pin = inst('m_pinwheel', pins.length);
  // wind-up keys
  const back = (b, y, d, s) => { const a = b.yaw + Math.PI; return [b.x + Math.sin(a) * d, y, b.z + Math.cos(a) * d, a, s]; }, keys = [...find('forklift').map(b => back(b, 1.1, 1.2, 1)), back(find('generator')[0], .72, 1.75, 1), back(find('truck')[0], 1.75, 5.55, 1.7)], key = inst('m_key', keys.length);
  const gen = find('generator')[0], dancer = part('m_dancer'); dancer.position.set(gen.x, 1.3, gen.z); group.add(dancer);
  const win = find('winch')[0], jack = part('m_jack'); jack.position.set(win.x, 1.14, win.z); group.add(jack);
  // assembly line: a belt through the toy shelves and hooks on the overhead loop
  const rack = find('rack'), bx = rack[0].x - .05, z0 = -5.5, z1 = -22.5, PITCH = .36, n = Math.floor((z0 - z1) / PITCH), slat = inst('m_slat', n, false, 'matte'); for (let i = 0; i < n; i++) { place(bx, 2.55, z0 - i * PITCH); set(slat, i); }
  const LOOP = [], X0 = 18.2, X1 = 26.2, ZA = -22.6, ZB = -5.4; { const pt = []; for (let i = 0; i <= 40; i++) pt.push([X1, ZA + (ZB - ZA) * i / 40]); for (let i = 1; i < 24; i++) { const a = i / 24 * Math.PI; pt.push([22.2 + Math.cos(a) * 4, ZB + Math.sin(a) * 1.6]); } for (let i = 0; i <= 40; i++) pt.push([X0, ZB + (ZA - ZB) * i / 40]); for (let i = 1; i < 24; i++) { const a = Math.PI + i / 24 * Math.PI; pt.push([22.2 + Math.cos(a) * 4, ZA + Math.sin(a) * 1.6]); } pt.push(pt[0]); let l = 0; pt.forEach((p, i) => { if (i) l += Math.hypot(p[0] - pt[i - 1][0], p[1] - pt[i - 1][1]); LOOP.push(p[0], p[1], l); }); }
  const LEN = LOOP[LOOP.length - 1], at = [0, 0, 0], along = s => { s = ((s % LEN) + LEN) % LEN; let i = Math.min(LOOP.length / 3 - 2, s / LEN * (LOOP.length / 3) | 0); while (i > 0 && LOOP[i * 3 + 2] > s) i--; while (LOOP[i * 3 + 5] < s) i++; const a = i * 3, k = (s - LOOP[a + 2]) / (LOOP[a + 5] - LOOP[a + 2] || 1); at[0] = LOOP[a] + (LOOP[a + 3] - LOOP[a]) * k; at[1] = LOOP[a + 1] + (LOOP[a + 4] - LOOP[a + 1]) * k; at[2] = Math.atan2(LOOP[a + 3] - LOOP[a], LOOP[a + 4] - LOOP[a + 1]); };
  const HANG = 20, BELT = 12, hook = inst('m_hook', HANG, false), TOP = [.92, .98, .58, 1.04], toys = [0, 1, 2, 3].map(i => { const g = parts['m_toy' + i], a = [inst('m_toy' + i, (HANG + BELT) / 4)]; if (g.matte) a.push(inst('m_toy' + i, (HANG + BELT) / 4, false, 'matte')); return a; });
  // out on the canal and in the sky
  const boat = part('m_boat'); boat.position.set(7, layout.waterY, -60.4); boat.traverse(o => { o.userData.moves = false; }); group.add(boat);
  const rings = [[-24, -54.5, 1.3], [-17, -58, 1], [29, -55, 1.2], [38, -62, 1.5], [-31, -66, 1.6], [-14, -53.4, .8]], floaty = inst('p_floaty', rings.length, false);
  const wheel = part('m_ferris', false); wheel.position.set(72, 16.8, -132); const mill = part('m_blades', false); mill.position.set(-68.4, 13, -6); mill.rotation.order = 'YXZ'; mill.rotation.y = Math.PI / 2; group.add(wheel, mill);
  const air = [[-40, 26, -86, 1.7], [30, 34, -104, 2], [64, 24, -40, 1.6], [-66, 30, 34, 1.8], [10, 40, 118, 2], [-13, 20, -72, .8]].map(([x, y, z, s], i) => { const b = part('m_ball' + i % 3, false); b.scale.setScalar(s); b.userData.home = [x, y, z]; group.add(b); return b; });
  const jumpT = { v: 0 }; G.events.on('impact', e => { if (Math.hypot(e.point.x - win.x, e.point.z - win.z) < 2) jumpT.v = 1; });
  return {
    update(dt, t) {
      pins.forEach(([x, y, z, ry, s, w], i) => { place(x, y, z, 0, ry, t * w, s); set(pin, i); }); pin.instanceMatrix.needsUpdate = true;
      keys.forEach(([x, y, z, ry, s], i) => { place(x, y, z, 0, ry, t * 1.6 + i, s); set(key, i); }); key.instanceMatrix.needsUpdate = true;
      dancer.rotation.y = t * 1.3; dancer.position.y = 1.3 + Math.abs(Math.sin(t * 2.6)) * .05; jumpT.v = Math.max(0, jumpT.v - dt * .7); const j = jumpT.v, hop = Math.exp(-((t % 6.5) * 1.4)) * Math.sin((t % 6.5) * 11) * .3 + j * Math.sin(j * 26) * .35; jack.scale.set(1, .92 + hop, 1); jack.rotation.set(Math.sin(t * 1.7) * .07, .15, Math.sin(t * 1.3) * .1);
      slat.position.z = -((t * .5) % PITCH);
      for (let i = 0; i < HANG; i++) { along(t * .7 + i * LEN / HANG); const k = i % 4, sw = Math.sin(t * 2.1 + i * 1.3) * .09; place(at[0], 5.55, at[1], 0, at[2], sw); set(hook, i); D.translateY(-.42 - TOP[k]); for (const m of toys[k]) set(m, i >> 2); }
      for (let i = 0; i < BELT; i++) { const L = z0 - z1, s = (t * .5 + i * L / BELT) % L, k = i % 4, e = Math.min(1, Math.min(s, L - s) * 3); place(bx, 2.58, z0 - s, 0, -Math.PI / 2 + Math.sin(i * 9) * .6, 0, Math.max(.001, e)); for (const m of toys[k]) set(m, HANG / 4 + (i >> 2)); }
      hook.instanceMatrix.needsUpdate = true; for (const a of toys) for (const m of a) m.instanceMatrix.needsUpdate = true;
      boat.position.y = layout.waterY + Math.sin(t * .8) * .07; boat.rotation.set(Math.sin(t * .6) * .006, 0, Math.sin(t * .5 + 1) * .006);
      rings.forEach(([x, z, s], i) => { place(x + Math.sin(t * .2 + i) * .4, layout.waterY + .1 + Math.sin(t + i * 2) * .06, z, Math.sin(t * .9 + i) * .08, t * .1 + i, Math.cos(t * .8 + i) * .08, s); set(floaty, i); }); floaty.instanceMatrix.needsUpdate = true;
      wheel.rotation.z = t * .09; mill.rotation.z = t * .5; air.forEach((b, i) => { const h = b.userData.home; b.position.set(h[0] + Math.sin(t * .07 + i) * 5, h[1] + Math.sin(t * .23 + i * 2) * 1.6, h[2]); b.rotation.y = t * .05 + i; });
    },
  };
}
