import * as THREE from 'three';
import { Hand, POSES } from './hand.js'; import { Face, Liquid, lensMaterial } from './assets.js'; import { DEFS, PUMP, RELOAD, CELLS, CELL_COLOURS } from './defs.js'; import { Spring, track, smooth, clamp, lerp, damp, quatXYZ, rnd } from './util.js';
// The first-person view model: owns blasters, gloves, liquid, faces and every bit of procedural motion. weapons.js decides what happens, this decides how it looks.
const V = () => new THREE.Vector3(), Q = () => new THREE.Quaternion();
const ELBOW_L = new THREE.Vector3(-.33, -.42, -.10), ELBOW_R = new THREE.Vector3(.30, -.46, .10), POUCH = { p: new THREE.Vector3(-.17, -.47, -.16), q: quatXYZ(Q(), -.9, .2, -.5) };
export class View {
  constructor(G, { nodes, info, mats }) {
    this.G = G; this.root = new THREE.Group(); this.root.name = 'viewmodel'; this.root.matrixAutoUpdate = true; G.viewScene.add(this.root); this.info = info; const g3 = a => new THREE.Vector3(...a);
    this.guns = DEFS.map(d => {
      const g = { def: d, group: new THREE.Group(), part: {}, a: {} }; for (const k in info.anchors[d.key]) g.a[k] = g3(info.anchors[d.key][k]);
      for (const n in nodes) if (n.startsWith(d.key + '_') && nodes[n].isMesh) { const m = nodes[n], p = n.slice(3); g.part[p] = m; m.material = { glass: mats.glass, plug: d.id === 'squeeze' ? mats.paint : mats.cell, cell: mats.cell }[p] || mats.toy; if (['glass', 'plug', 'cell', 'lens', 'screen'].includes(p)) m.geometry.deleteAttribute('color'); m.frustumCulled = false; m.matrixAutoUpdate = !['body', 'screen', 'lens'].includes(p); m.updateMatrix(); g.group.add(m); }
      g.face = new Face(d.id === 'squeeze' ? '#2f7df0' : '#8a4df0'); { const q = g.part.screen.geometry, P = q.attributes.position, uv = new Float32Array(P.count * 2); q.computeBoundingBox(); const { min, max } = q.boundingBox; for (let i = 0; i < P.count; i++) { uv[i * 2] = (P.getX(i) - min.x) / (max.x - min.x); uv[i * 2 + 1] = 1 - (P.getY(i) - min.y) / (max.y - min.y); } q.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); }
      g.part.screen.material = g.face.mat; g.lens = g.part.lens.material = lensMaterial(d.id); g.part.lens.renderOrder = 5; g.muzzle = new THREE.Object3D(); g.muzzle.position.copy(g.a.muzzle); g.group.add(g.muzzle); g.group.visible = false; this.root.add(g.group); return g;
    });
    const [sq, bb] = this.guns; // jar: cap, glass and liquid turn together about the neck
    this.jar = new THREE.Group(); this.J = g3(info.jar.p); this.liquid = new Liquid(info.jar, mats.paint); for (const o of [sq.part.can, sq.part.glass]) { o.position.copy(this.J).negate(); this.jar.add(o); } this.jar.add(this.liquid.mesh); sq.part.glass.renderOrder = 4; sq.group.add(this.jar); this.fill = 1; this.slosh = new Spring(2, 120, 3.4); this.chop = 0; this.up = V(); this.paint = mats.paint.color; this.jd = g3(info.jar.d);
    // bubble wheel: six cells, one more rides in the hand
    const W = bb.part.wheel, C = bb.a.wheel; this.wheel = new THREE.Group(); this.wheel.position.copy(C); W.position.copy(C).negate(); this.wheel.add(W); bb.group.add(this.wheel); this.cells = CELL_COLOURS.map((c, k) => { const m = new THREE.Mesh(bb.part.cell.geometry, mats.cell.clone()); m.material.userData = mats.cell.userData; m.material.color.set(c); m.material.emissive.set(c).multiplyScalar(.38); m.frustumCulled = false; const a = k * Math.PI / 3; m.position.set(Math.cos(a) * info.wheel.r, Math.sin(a) * info.wheel.r, .010); m.s = 1; this.wheel.add(m); return m; }); this.held = bb.part.cell; this.held.material = this.cells[0].material; this.turn = 0; mats.cell.color.set('#7fe6ff'); mats.cell.emissive.set('#2aa0c8').multiplyScalar(.5);
    this.L = new Hand(nodes.hand_rig, mats.glove, info.hand, false); this.R = new Hand(nodes.hand_rig, mats.glove, info.hand, true); this.root.add(this.L.root, this.R.root);
    // grasps -> named hand anchors
    const gr = n => { const s = info.grasps[n]; return { p: new THREE.Vector3(...s.p), q: new THREE.Quaternion(...s.q), f: s.f }; }; this.grip = [gr('sq_grip'), gr('bb_grip')]; this.fore = [gr('sq_fore'), gr('bb_fore')]; this.jarG = gr('sq_jar'); this.cellG = gr('bb_cell');
this.tq = Q();
    this.sq = new Spring(2, 620, 19); // squash: nozzle bulge, bulb
    // springs: sway (rot xyz, pos xyz), recoil (pos, rot), impulse bumps from reload events, landing
    this.sway = new Spring(6, 95, 13); this.rp = new Spring(3, 330, 24); this.rr = new Spring(3, 260, 20); this.bump = new Spring(6, 240, 17); this.move = new Spring(3, 80, 14);
    this.sprint = 0; this.wall = 0; this.crouch = 0; this.air = 0; this.bobA = 0; this.equip = 1; this.equipDir = 0; this.pump = 0; this.trig = 0; this.mood = 0; this.dead = 0; this.breath = Math.random() * 9; this.idx = 0; this.adsE = 0; this.wallT = 0; this.wallD = 9; this.out = {};
    this.g = new Float64Array(6); this.m = new Float64Array(6); this.s = new Float64Array(6); this.A = [V(), V(), V(), V()]; this.B = [Q(), Q(), Q(), Q()]; this.tmpF = null; this.m4 = new THREE.Matrix4(); this.m5 = new THREE.Matrix4(); this.one = new THREE.Vector3(1, 1, 1); this.qi = Q(); this.vi = V();
    this.back = 0; this.lp = V(); this.lq = Q(); this.jm = new Float64Array(6); this.select(0);
  }
  get gun() { return this.guns[this.idx]; }
  select(i) { this.idx = i; this.guns.forEach((g, k) => g.group.visible = k === i); this.pump = 0; }
  fire(k, ads) { // k: kick table from defs
    const s = lerp(1, k.ads, ads), S = Math.random() < .5 ? -1 : 1; this.rp.kick(rnd(k.pos[0]) * s, k.pos[1] * s * rnd(.8, 1.2), k.pos[2] * s * rnd(.9, 1.1)); this.rr.kick(k.rot[0] * s * rnd(.85, 1.15), rnd(k.rot[1]) * s, S * k.rot[2] * s * rnd(.5, 1)); this.sq.kick(...k.sq); this.slosh.kick(rnd(1.6), rnd(1.2, 2.4)); this.trig = 1; this.mood = .16;
  }
  hit(x, y, z, rx = 0, ry = 0, rz = 0) { this.bump.kick(x, y, z, rx, ry, rz); }
  // anchor -> position/quaternion/fingers in blaster space
  anchor(n, p, q) {
    const i = this.idx, g = this.gun;
    if (n === 'fore') { const a = this.fore[i]; p.copy(a.p); q.copy(a.q); if (i) p.z += this.pump * PUMP.travel; return a.f; }
    if (n === 'jar') { const o = this.jar, a = this.jarG; p.copy(a.p).sub(this.J).applyQuaternion(o.quaternion).add(o.position); q.copy(o.quaternion).multiply(a.q); return a.f; }
    p.copy(POUCH.p).sub(this.root.position).applyQuaternion(this.qi.copy(this.root.quaternion).invert()); q.copy(this.qi).multiply(POUCH.q); return POSES.relax;
  }
  handTrack(keys, t) {
    let i = 0; while (i < keys.length - 1 && keys[i + 1][0] <= t) i++; const a = keys[i], b = keys[i + 1] || a, [p0, p1] = this.A, [q0, q1] = this.B, f0 = this.anchor(a[1], p0, q0), f1 = this.anchor(b[1], p1, q1), L = this.L; let u = b === a ? 0 : clamp((t - a[0]) / (b[0] - a[0])); u = b[3] === 'i' ? u * u : b[3] === 'o' ? 1 - (1 - u) ** 2 : smooth(u);
    const arc = Math.sin(u * Math.PI), d = p0.distanceTo(p1); L.root.position.lerpVectors(p0, p1, u); L.root.position.x -= arc * d * .16; L.root.position.y -= arc * d * .10; L.root.quaternion.slerpQuaternions(q0, q1, u); L.fingers(f0, f1, smooth(clamp(u * 1.25 - .125)), arc * (b[2] || 0));
  }
  update(dt, S) { // S: {ads 0..1 eased, reload:{kind,t,...}|null, firing}
    const G = this.G, P = G.player, t = G.time.t, g = this.gun, d = g.def, root = this.root, ads = S.ads, hipK = 1 - ads; this.adsE = ads; this.breath += dt * (1 + this.sprint * .8);
    const on = P.grounded ? 1 : 0, sf = clamp(P.speed / 4.1, 0, 1.5) * on; this.sprint = damp(this.sprint, P.sprinting && !S.reload && !S.busy ? 1 : 0, P.sprinting ? 9 : 15, dt); this.crouch = damp(this.crouch, P.crouch, 12, dt); this.air = damp(this.air, on ? 0 : 1, 9, dt); this.bobA = damp(this.bobA, sf, 9, dt); this.dead = damp(this.dead, P.alive ? 0 : 1, 5, dt);
    if (--this.wallT <= 0) { this.wallT = 3; const h = G.physics.raycast(G.camera.position, P.forward, 1.1, this.out); this.wallD = h ? h.dist : 9; } this.wall = damp(this.wall, clamp((.82 - this.wallD) / .42) * (1 - ads * .75), 10, dt); // muzzle would be in the wall: tuck the gun
    // springs
    const lx = clamp(P.lookRate.x, -7, 7), ly = clamp(P.lookRate.y, -7, 7), sk = lerp(1, .16, ads), sw = this.sway.to; sw[0] = ly * .020 * sk; sw[1] = lx * .024 * sk; sw[2] = lx * .026 * sk; sw[3] = -lx * .0042 * sk; sw[4] = ly * .0040 * sk; sw[5] = 0; this.sway.update(dt);
    const cs = Math.cos(P.yaw), sn = Math.sin(P.yaw), vx = P.vel.x * cs - P.vel.z * sn, vz = P.vel.x * sn + P.vel.z * cs; this.move.to[0] = -vx * .0016 * (hipK * .85 + .15); this.move.to[1] = clamp(-P.vel.y * .0045, -.03, .03) * (hipK * .8 + .2); this.move.to[2] = -vz * .0013 * hipK; this.move.update(dt);
    this.rp.update(dt); this.rr.update(dt); this.bump.update(dt);
    // stride bob: figure of eight at walking pace, long rolling swing when sprinting
    const st = P.stride, a = this.bobA * lerp(1, .10, ads), sp = this.sprint, c1 = Math.sin(st), c2 = Math.abs(Math.cos(st)), bx = c1 * lerp(.0052, .020, sp) * a, by = (-c2 + .64) * lerp(.0068, .016, sp) * a, br = c1 * lerp(.010, .055, sp) * a, bp = (c2 - .64) * lerp(.008, .035, sp) * a;
    const b1 = Math.sin(this.breath * 1.35), b2 = Math.sin(this.breath * .83 + 1.3), bs = lerp(1, .10, ads) * (1 - clamp(this.bobA) * .6);
    const p = root.position, h = d.hip, se = g.a.sight, px = lerp(h.p[0], -se.x, ads), py = lerp(h.p[1], -se.y, ads), pz = lerp(h.p[2], -d.eye - se.z, ads), arc = Math.sin(ads * Math.PI); // ADS: sight point exactly on the view axis, `eye` metres ahead
    let ox = 0, oy = 0, oz = 0, rx = h.r[0] * hipK, ry = h.r[1] * hipK, rz = h.r[2] * hipK - arc * .045; oy -= arc * .006; const add = (w, x, y, z, a, b, c) => { ox += x * w; oy += y * w; oz += z * w; rx += a * w; ry += b * w; rz += c * w; };
    add(smooth(sp), -.050, -.028, .040, -.20, .74, .20); add(this.crouch * hipK, -.012, .010, .008, 0, 0, .075); add(smooth(this.wall), -.012, -.050, .115, .42, .18, -.12); add(this.air * hipK, 0, .008, .004, -.035, 0, .02);
    const e = 1 - this.equip; add(e * e * (3 - 2 * e), .02, -.30, .06, -.95, .28, .35); add(smooth(this.dead), -.05, -.34, .04, -.7, .3, .9);
    // reload tracks
    const R = S.reload; this.m.fill(0); let hand = null;
    if (R) {
      const rt = R.t;
      if (R.kind === 'cells') { const w = R.stop >= 0 ? 1 - smooth(R.stop / CELLS.outro) : smooth(rt / CELLS.intro); track(CELLS.gun, CELLS.intro, this.g, 6); track(CELLS.sway, R.stop >= 0 ? .5 : R.st, this.s, 6); add(w, ...this.g); add(w, ...this.s); }
      else { track(RELOAD.gun, rt, this.g, 6); add(1, ...this.g); track(RELOAD.jar, rt, this.m, 6); hand = RELOAD.hand; }
    }
    const sway = this.sway.x, mv = this.move.x, rp = this.rp.x, rr = this.rr.x, bu = this.bump.x;
    const lift = this.idx ? 0 : hipK * clamp(rr[0] * .20 + rp[2] * .37, 0, .04); // sustained fire tips the back end down: ride it up so the counter stays on screen
    p.set(px + ox + bx + sway[3] - lift * .5 + mv[0] + rp[0] + bu[0] + b2 * .0011 * bs, py + oy + by + sway[4] + mv[1] + rp[1] + bu[1] + b1 * .0021 * bs + P.land * .10 * (hipK * .8 + .2) + lift, pz + oz + sway[5] + mv[2] + rp[2] + bu[2]);
    quatXYZ(root.quaternion, rx + bp + sway[0] + rr[0] + bu[3] + b1 * .0035 * bs + P.land * -.14 * hipK, ry + br * .7 + sway[1] + rr[1] + bu[4] + b2 * .0030 * bs, rz + br + sway[2] + rr[2] + bu[5] - vx * .008 * hipK * on);
    if (ads > 0) { // keep the sight on the axis while the gun rotates: the eye pivots around the optic, not the grip
      this.vi.copy(se).applyQuaternion(root.quaternion).sub(se); p.addScaledVector(this.vi, -ads);
    }
    // moving parts
    this.trig = damp(this.trig, S.trigger ? 1 : 0, 30, dt); const pt = g.part; pt.trigger.position.z = this.trig * .0035;
    this.sq.update(dt); this.mood -= dt; const z = this.sq.x[0], y = this.sq.x[1], nz = g.a.nozzle.z, nx = 1 + z * 1.25, nl = 1 - z * .8; pt.nozzle.scale.set(nx, nx, nl); pt.nozzle.position.z = nz * (1 - nl);
    if (d.id === 'squeeze') {
      const m = this.jm; for (let i = 0; i < 6; i++) m[i] = R ? this.m[i] : damp(m[i], 0, 16, dt); const bz = g.a.bulb.z, by = g.a.bulb.y, bs = 1 - y * 1.7, bw = 1 + y * .7; pt.bulb.scale.set(bw, bw, bs); pt.bulb.position.set(0, by * (1 - bw), bz * (1 - bs)); let sh = 0;
      if (R) { const [s0, s1, n, amp] = RELOAD.shake, u = (R.t - s0) / (s1 - s0); if (u > 0 && u < 1) { const w = u * n * 6.283, k = Math.sin(u * Math.PI) ** .5; sh = Math.sin(w) * k * amp; m[5] += Math.cos(w) * k * .30; m[3] += Math.sin(w * .5) * k * .22; this.slosh.kick(Math.cos(w) * 60 * dt, Math.sin(w * 1.3) * 50 * dt); this.chop = 1; } }
      this.jar.position.set(m[0], m[1], m[2]).add(this.J).addScaledVector(this.jd, sh); quatXYZ(this.jar.quaternion, m[3], m[4], m[5]); if (R && R.t > .42) { const [t0, t1, an] = RELOAD.twist; this.jar.quaternion.multiply(this.tq.setFromAxisAngle(this.jd, an * smooth((R.t - .42) / .3) * (1 - smooth((R.t - t0) / (t1 - t0))))); } this.fill = R && R.t > .8 && R.t < 1.5 ? damp(this.fill, R.fillTo, 6, dt) : damp(this.fill, S.mag / d.magSize, 14, dt); this.chop = damp(this.chop, clamp(this.bobA * .35 + (this.mood > 0 ? .5 : 0)), 4, dt);
      this.slosh.kick((-vx * .5 - lx * 1.4) * dt * 8, (vz * .5) * dt * 6); this.slosh.update(dt); const sl = this.slosh.x; this.up.set(clamp(sl[0], -.6, .6) * .8, 1, clamp(sl[1], -.6, .6) * .8).applyQuaternion(this.qi.copy(G.camera.quaternion).multiply(root.quaternion).multiply(this.jar.quaternion).invert()); this.liquid.update(dt, this.up, this.fill, this.chop);
    } else {
      pt.pump.position.z = this.pump * PUMP.travel; this.turn = damp(this.turn, 2.356 - S.mag * Math.PI / 3, 15, dt); this.wheel.rotation.z = this.turn; this.cells.forEach((c, k) => { c.s = damp(c.s, k < S.mag ? 1 : 0, k < S.mag ? 60 : 26, dt); c.visible = c.s > .03; c.scale.setScalar(c.s * (1 + .03 * Math.sin(t * 3 + k * 1.7))); }); this.held.visible = false; if (R) this.cellHand(R, this.held);
    }
    if (hand) this.handTrack(hand, R.t); else if (!(R && R.kind === 'cells')) { const f = this.anchor('fore', this.L.root.position, this.L.root.quaternion); this.L.fingers(f, f, 0); if (this.back > 0) { this.back -= dt; const u = smooth(this.back / .22); this.L.root.position.lerp(this.lp, u); this.L.root.quaternion.slerp(this.lq, u); } } // soft return after a cancelled reload
    if (R) { this.back = .22; this.lp.copy(this.L.root.position); this.lq.copy(this.L.root.quaternion); }
    // firing hand stays home; elbows hang from fixed shoulders so the forearms swing naturally as the gun moves
    const gr = this.grip[this.idx]; this.R.root.position.copy(gr.p); this.R.root.quaternion.copy(gr.q); this.R.fingers(gr.f, gr.f, 0); this.R.apply(this.trig); this.L.apply(); this.qi.copy(root.quaternion).invert();
    this.vi.copy(ELBOW_L); this.vi.x += ox * .4; this.vi.y += oy * .3 - e * .1; this.L.elbow(this.vi.sub(p).applyQuaternion(this.qi)); this.vi.copy(ELBOW_R); this.vi.y -= e * .1; this.R.elbow(this.vi.sub(p).applyQuaternion(this.qi));
    const vf = lerp(54, d.viewFov, ads), vc = G.viewCamera; if (Math.abs(vc.fov - vf) > .001) { vc.fov = vf; vc.updateProjectionMatrix(); }
    root.updateMatrixWorld(true); g.lens.uniforms.uAxis.value.setFromMatrix4(this.m4.extractRotation(root.matrixWorld).transpose()); g.lens.uniforms.uGlow.value = smooth((ads - .35) / .5); g.face.draw(dt, S.mag, d.magSize, R ? 'reload' : this.mood > 0 ? 'fire' : '');
  }
  cellHand(R, sh) { // the hand brings a glowing cell from the bag and pops it into the empty cup at the upper left of the wheel
    const L = this.L, [p0, p1, p2] = this.A, [q0, q1, q2] = this.B, f = this.anchor('fore', p0, q0); this.anchor('pouch', p1, q1); const a = this.gun.a.load, sg = this.cellG, e = CELLS.each, P = CELLS.push, back = .05;
    const at = k => { sh.quaternion.identity(); sh.position.set(a.x - .012 * (1 - k), a.y + .010 * (1 - k), a.z + back * (1 - k)); p2.copy(sg.p).add(sh.position); q2.copy(sg.q); };
    if (R.stop >= 0) { const u = smooth(R.stop / CELLS.outro); p1.copy(R.lp || (R.lp = L.root.position.clone())); q1.copy(R.lq || (R.lq = L.root.quaternion.clone())); L.root.position.lerpVectors(p1, p0, u); L.root.quaternion.slerpQuaternions(q1, q0, u); L.fingers(sg.f, f, u, Math.sin(u * Math.PI) * .8); return; }
    if (R.t < CELLS.intro) { const u = smooth(R.t / CELLS.intro); L.root.position.lerpVectors(p0, p1, u); L.root.quaternion.slerpQuaternions(q0, q1, u); L.fingers(f, sg.f, u, Math.sin(u * Math.PI) * .7); return; }
    const s = R.st; if (s < P) { const u = s / P, w = smooth(clamp(u / .72)), k = clamp((u - .72) / .28); at(k * k); L.root.position.lerpVectors(p1, p2, w); L.root.quaternion.slerpQuaternions(q1, q2, w); L.fingers(sg.f, sg.f, 0); sh.visible = true; sh.material = this.cells[R.next % 6].material;
      this.qi.copy(sg.q).invert(); sh.quaternion.copy(L.root.quaternion).multiply(this.qi); sh.position.copy(sg.p).applyQuaternion(sh.quaternion).negate().add(L.root.position); }
    else { const u = smooth((s - P) / (e - P)); at(1); L.root.position.lerpVectors(p2, p1, u); L.root.quaternion.slerpQuaternions(q2, q1, u); L.fingers(sg.f, POSES.relax, Math.sin(u * Math.PI)); }
  }
  // gun-space anchor -> world point that lands on the same pixel through the world camera (the two cameras have different lenses)
  toWorld(obj, out) {
    const C = this.G.camera, vc = this.G.viewCamera; out.setFromMatrixPosition(obj.matrixWorld); const k = Math.tan(C.fov * Math.PI / 360) / Math.tan(vc.fov * Math.PI / 360); out.x *= k; out.y *= k; return out.applyMatrix4(C.matrixWorld);
  }
}
