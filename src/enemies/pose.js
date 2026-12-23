// Animator: mood + walk + clip -> springs -> bones. Works in creature space (feet at the origin, facing -Z, right = +X).
import * as THREE from 'three';
import { B, N } from './rig.js';
import { CH, C, NC, SPRING, REST, MOOD, CLIPS, sample } from './clips.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Qn = () => new THREE.Quaternion(), { clamp, lerp } = THREE.MathUtils, TAU = Math.PI * 2, D = Math.PI / 180;
export const damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), wrap = a => { a = (a + Math.PI) % TAU; return a < 0 ? a + Math.PI : a - Math.PI; };
const eul = new THREE.Euler(0, 0, 0, 'YXZ'), qe = (q, x, y, z) => q.setFromEuler(eul.set(x, y, z)), q1 = Qn(), q2 = Qn(), t1 = V(), t2 = V(), t3 = V(), m1 = new THREE.Matrix4(), one = V(1, 1, 1);
const K = new Float32Array(NC), Z = new Float32Array(NC), BASE = new Float32Array(NC), MOODS = {}; CH.forEach((n, i) => { const s = SPRING[n] || [9, .85], w = s[0] * TAU; K[i] = w * w; Z[i] = 2 * s[1] * w; BASE[i] = REST[n] || 0; });
for (const m in MOOD) { MOODS[m] = Object.entries(MOOD[m]).map(([c, v]) => [C[c], v]); }
const FACE = ['lu', 'lt', 'ld', 'mc', 'mo', 'mw', 'mt', 'pup', 'star'].map(c => C[c]);

export class Animator {
  constructor(body) {
    this.body = body; this.x = new Float32Array(NC); this.v = new Float32Array(NC); this.t = new Float32Array(NC); this.face = new Float32Array(NC); this.eye = V(); this.hand = V(); this.top = V(); this.head = V(); this.vel = V(); this.acc = V(); this.sw = Array.from({ length: 4 }, () => new Float32Array(12)); this.act = null; this.clip = null; this.squashY = 1; this.scale = V(1, 1, 1); this.reset(V(), 0, 0);
  }
  reset(pos, yaw, kind) {
    this.x.set(BASE); this.v.fill(0); this.face.set(BASE); this.act = null; this.ph = Math.random() * 6; this.time = Math.random() * 9; this.blink = 1 + Math.random() * 3; this.yaw = yaw; this.spin = 0; this.flip = 0; this.hopV = 0; this.size = 1; this.run = 0; this.stepSide = 0; this.sacT = 0; this.sacX = this.sacY = 0; this.first = true; this.turn = 0; this.vel.set(0, 0, 0); this.acc.set(0, 0, 0); for (const s of this.sw) s.fill(0);
    this.scale.set(...[[1.07, 1.07, 1.07], [1.14, 1.0, 1.10], [1.0, 1.02, 1.0]][kind]); // same body, three builds
  }
  play(name, o = {}) { const c = CLIPS[name]; this.act = { c, t: 0, rate: o.rate || 1, hold: !!o.hold, fade: o.fade ?? .1, loop: !!o.loop, name }; return c.dur / this.act.rate; }
  stop() { this.act = null; } playing(n) { return this.act && (!n || this.act.name === n); }
  // I: {pos, vel, yaw, lookYaw, lookPitch, mood, crouch, lean, lift, wind, aim, air}
  update(I, dt) {
    if (!(dt > 0)) return; const T = this.t, X = this.x, W = this.v, time = this.time += dt; T.set(BASE); this.yaw = I.yaw;
    // ---- mood
    const mood = MOODS[I.mood] || MOODS.grump, F = this.face, fk = 1 - Math.exp(-12 * dt); for (const c of FACE) T[c] = BASE[c]; for (const [c, v] of mood) T[c] = v; for (const c of FACE) { F[c] += (T[c] - F[c]) * fk; T[c] = F[c]; }
    // ---- breathing and weight shift
    const br = Math.sin(time * 2.3), sh = Math.sin(time * .9 + 1); T[C.sq] += br * .022; T[C.ry] += br * .012; T[C.ly] += br * .012; T[C.bz] += sh * .035; T[C.hz] -= sh * .04;
    // ---- waddle and scamper
    const c = Math.cos(I.yaw), s = Math.sin(I.yaw), vf = -I.vel.x * s - I.vel.z * c, vs = I.vel.x * c - I.vel.z * s, sp = Math.hypot(vf, vs), go = clamp(sp / .5, 0, 1), dy = wrap(I.yaw - (this.lastYaw ?? I.yaw)) / dt; this.lastYaw = I.yaw; this.turn = damp(this.turn, dy, 10, dt); const turning = (1 - go) * clamp((Math.abs(this.turn) - .5) / 2, 0, 1), run = this.run = damp(this.run, clamp((sp - 1.6) / 1.6, 0, 1), 9, dt), stride = lerp(.40, .86, run), pw = Math.max(go, turning);
    const o = this.ph; this.ph += dt * Math.max(sp / stride, turning * 2.6) * Math.PI; const p = this.ph, sn = Math.sin(p), cs = Math.cos(p); if (pw > .3 && Math.floor(o / Math.PI) !== Math.floor(p / Math.PI) && !I.lift) this.onStep?.(sp);
    if (pw > .01) {
      const reach = Math.min(.30, stride * .36) * go, dirz = -vf / (sp || 1), dirx = vs / (sp || 1), li = lerp(.075, .15, run) * pw, up = Math.max(0, sn), dn = Math.max(0, -sn);
      T[C.fr] += up * li; T[C.fl] += dn * li; T[C.frz] -= cs * reach * dirz; T[C.flz] += cs * reach * dirz; T[C.frx] -= cs * reach * dirx; T[C.flx] += -cs * reach * dirx; T[C.frp] += -cs * .5 * up * go; T[C.flp] += cs * .5 * dn * go;
      const bob = Math.abs(sn); T[C.bz] += -sn * lerp(.17, .11, run) * pw; T[C.hz] += sn * .10 * pw; T[C.hop] += bob * lerp(.018, .11, run) * pw; T[C.sq] += (bob - .5) * lerp(.07, .20, run) * pw; T[C.by] += cs * .14 * pw; T[C.bx] += clamp(vf / 4, -1, 1) * .26 * go;
      const sw = cs * lerp(.12, .10, run) * go, r = run * go; T[C.rz] += sw + r * .10; T[C.lz] += -sw + r * .10; T[C.rx] += r * .10 + .03 * go; T[C.lx] += r * .10 + .03 * go; T[C.ry] += r * (.36 + sn * .13); T[C.ly] += r * (.36 - sn * .13); T[C.tail] += .4 * go; T[C.ear] += -.25 * r;
    }
    // ---- stances
    const cr = I.crouch || 0, L = I.lean || 0, lift = I.lift || 0; T[C.sq] -= cr * .27; T[C.bx] += cr * .10; if (cr > .5) { T[C.ry] += .08; T[C.ly] += .08; T[C.rz] -= .16; T[C.lz] -= .16; T[C.rx] -= .14; T[C.lx] -= .14; }
    if (L) { T[C.bz] -= L * .34; T[C.hz] -= L * .12; const h = L > 0 ? 0 : 3; T[C.rx + h] = .34; T[C.ry + h] = .62; T[C.rz + h] = -.24; T[L > 0 ? C.fl : C.fr] += .07 * Math.abs(L); }
    if (lift > .12) { const k = clamp((lift - .12) * 5, 0, 1), h = .53; for (const q of [C.rx, C.lx]) { T[q] = lerp(T[q], .30, k); T[q + 1] = lerp(T[q + 1], h, k); T[q + 2] = lerp(T[q + 2], -.42, k); } const kick = Math.sin(time * 11); T[C.frz] += k * (.10 + kick * .10); T[C.flz] += k * (.10 - kick * .10); T[C.fr] -= .06 * k; T[C.fl] -= .06 * k; T[C.bx] += .10 * k; }
    // ---- wind up: lean back, goo swelling over the head, wobbling harder as it is about to fly
    const w = I.wind || 0; if (w > 0) { const e = Math.min(1, w * 2.2), j = Math.sin(time * 42) * .025 * w; T[C.rx] = lerp(T[C.rx], .44 + j, e); T[C.ry] = lerp(T[C.ry], 1.04, e); T[C.rz] = lerp(T[C.rz], .10, e); if (lift < .12) { T[C.lx] = lerp(T[C.lx], .54, e); T[C.ly] = lerp(T[C.ly], .50, e); T[C.lz] = lerp(T[C.lz], -.36, e); T[C.fl] += .05 * e; } T[C.bx] -= (.30 + .08 * w) * e; T[C.by] -= .22 * e; T[C.hx] += .24 * e; T[C.sq] += .10 * e; T[C.goo] = .4 + 1.0 * w; T[C.mo] = Math.max(T[C.mo], .5 * e); T[C.mc] = lerp(T[C.mc], .9, e); T[C.mw] = .125; T[C.mt] = 1; T[C.ear] += .5 * e; }
    // ---- look
    let ly = clamp(wrap((I.lookYaw ?? I.yaw) - I.yaw), -1.25, 1.25), lp = clamp(I.lookPitch || 0, -.6, .7); if ((this.sacT -= dt) < 0) { this.sacT = .5 + Math.random() * 1.6; const a = I.focus ? .05 : .3; this.sacX = (Math.random() - .5) * a; this.sacY = (Math.random() - .5) * a * .5; }
    T[C.hy] += ly * .62; T[C.hx] += lp * .5; T[C.ex] = clamp(ly * .42 + this.sacX, -.46, .46); T[C.ey] = clamp(lp * .55 + this.sacY, -.34, .34);
    if ((this.blink -= dt) < 0) { if (this.blink < -.11) this.blink = Math.random() < .2 ? .12 : 1.2 + Math.random() * 3.4; T[C.lu] = Math.max(T[C.lu], .98); T[C.ld] = Math.max(T[C.ld], .32); }
    // ---- clip on top, only where it has something to say
    const A = this.act; if (A) { A.t += dt * A.rate; const d = A.c.dur; if (A.loop && A.t > d) A.t -= d; const e = A.hold || A.loop ? 1 : clamp((d - A.t) / .14, 0, 1), f = Math.min(1, A.t / A.fade) * e; for (const [ch, tr] of A.c.tracks) T[ch] = lerp(T[ch], sample(tr, A.t) + (ch === C.hy || ch === C.hx ? T[ch] * .5 : 0), f); if (A.t >= d && !A.hold && !A.loop) this.act = null; }
    // ---- springs
    const n = Math.ceil(dt / .0095), h = dt / n; if (this.first) { X.set(T); this.first = false; } for (let q = 0; q < n; q++) for (let i = 0; i < NC; i++) { W[i] += ((T[i] - X[i]) * K[i] - W[i] * Z[i]) * h; X[i] += W[i] * h; }
    X[C.hop] = Math.max(-.02, X[C.hop]); this.solve(I, dt);
  }
  solve(I, dt) {
    const X = this.x, { P, Q, S, bind: b, matrix: M, U } = this.body, sy = clamp(1 + X[C.sq], .5, 1.55), sx = 1 / Math.sqrt(sy), g = this.size; this.squashY = sy;
    // where it stands, which way it faces, spin and squash
    const lift = (I.lift || 0) + (I.air || 0) + X[C.hop]; q1.setFromAxisAngle(t1.set(0, 1, 0), I.yaw + this.spin); M.makeRotationFromQuaternion(q1); M.setPosition(I.pos.x, (I.pos.y || 0) + lift, I.pos.z);
    if (this.flip) { M.multiply(m1.makeTranslation(0, .5, 0)); M.multiply(m1.makeRotationX(this.flip)); M.multiply(m1.makeTranslation(0, -.5, 0)); } M.scale(t1.set(sx * this.scale.x * g, sy * this.scale.y * g, sx * this.scale.z * g));
    const child = (c, p) => { P[c].copy(b[c]).sub(b[p]).applyQuaternion(Q[p]).add(P[p]); };
    const bx = -X[C.bx], by = X[C.by], bz = X[C.bz]; P[B.hips].copy(b[B.hips]); qe(Q[B.hips], bx * .45, by * .5, bz * .55); child(B.belly, B.hips); Q[B.belly].copy(Q[B.hips]).multiply(qe(q2, bx * .3, by * .3, bz * .3)); child(B.head, B.belly); Q[B.head].copy(Q[B.belly]).multiply(qe(q2, bx * .25 + X[C.hx], by * .2 + X[C.hy], bz * .15 + X[C.hz]));
    // eyes keep most of their roundness while the body squashes
    const ek = Math.pow(sy, -.22) * (1 + .16 * (this.far || 0));
    for (const s of [-1, 1]) {
      const e = s < 0 ? B.eyeL : B.eyeR, u = s < 0 ? B.lidUL : B.lidUR, d = s < 0 ? B.lidDL : B.lidDR; child(e, B.head); P[u].copy(P[e]); P[d].copy(P[e]); Q[e].copy(Q[B.head]).multiply(qe(q2, X[C.ey], X[C.ex], 0)); const wk = s > 0 ? X[C.wink] : 0, lu = clamp(lerp(X[C.lu], .7, wk), -.15, 1.05), ld = clamp(lerp(X[C.ld], .62, wk), -.1, 1.05), til = X[C.lt] * s;
      Q[u].copy(Q[B.head]).multiply(qe(q2, 0, 0, til * .62)).multiply(q1.setFromAxisAngle(t1.set(1, 0, 0), (62 - 88 * lu + X[C.ey] * 14) * D)); Q[d].copy(Q[B.head]).multiply(qe(q2, 0, 0, til * .15)).multiply(q1.setFromAxisAngle(t1.set(1, 0, 0), (-60 + 84 * ld + X[C.ey] * 14) * D)); S[e].setScalar(ek); S[u].copy(S[e]).multiplyScalar(1.01); S[d].copy(S[u]);
    }
    this.arm(B.uarmR, B.farmR, B.handR, 1, X[C.rx], X[C.ry], X[C.rz]); this.arm(B.uarmL, B.farmL, B.handL, -1, X[C.lx], X[C.ly], X[C.lz]);
    this.leg(B.legR, B.footR, 1, X[C.frx], X[C.fr], X[C.frz], X[C.frp]); this.leg(B.legL, B.footL, -1, -X[C.flx], X[C.fl], X[C.flz], X[C.flp]);
    // goo ball sits on the right hand
    const gs = Math.max(.001, X[C.goo]), wb = Math.sin(this.time * 26) * .10; P[B.goo].copy(P[B.handR]).add(t1.set(0, .055 + .085 * gs, 0)); S[B.goo].set(gs * (1 + wb), gs * (1 - wb), gs * (1 + wb)); Q[B.goo].identity();
    // ---- ears, antenna and tail trail behind the head's own movement
    t2.set(0, 1, 0).applyQuaternion(Q[B.head]).multiplyScalar(.4).add(P[B.head]).applyMatrix4(M); if (this.fresh !== this.body.kind) { this.fresh = this.body.kind; this.top.copy(t2); } t3.subVectors(t2, this.top).divideScalar(dt); this.top.copy(t2); if (t3.lengthSq() > 400) t3.set(0, 0, 0); this.acc.subVectors(t3, this.vel).divideScalar(dt).clampLength(0, 60); this.vel.copy(t3); const c = Math.cos(I.yaw + this.spin), s = Math.sin(I.yaw + this.spin), ax = this.acc.x * c - this.acc.z * s, az = this.acc.x * s + this.acc.z * c, ay = this.acc.y;
    const kind = this.body.kind.name, flex = kind === 'horn' ? .10 : 1, ear = X[C.ear], tw = this.time; this.sway(0, ax * .016, az * .016 - this.vel.dot(t1.set(-s, 0, -c)) * -.03, dt, 5.2); this.sway(1, ay * .013, 0, dt, 4.2); this.sway(2, ax * .018, az * .018, dt, 5.6); this.sway(3, ax * .012 + Math.sin(tw * 9) * .5 * X[C.tail], ay * .010, dt, 4.4);
    const a = this.sw[0], f = this.sw[1], tp = this.sw[2], ta = this.sw[3]; for (const sd of [-1, 1]) { const r = sd < 0 ? B.earL0 : B.earR0, perk = (kind === 'lop' ? .40 : kind === 'horn' ? .10 : .42) * ear; for (let i = 0; i < 3; i++) { child(r + i, i ? r + i - 1 : B.head); Q[r + i].copy(Q[i ? r + i - 1 : B.head]).multiply(qe(q2, a[i * 2 + 1] * flex * .8, kind === 'sprout' ? f[i * 2] * .5 * sd : 0, Math.max(-.6, Math.min(.42, perk - f[i * 2] * flex)) * sd + a[i * 2] * flex * .5)); } }
    for (let i = 0; i < 3; i++) { child(B.top0 + i, i ? B.top0 + i - 1 : B.head); Q[B.top0 + i].copy(Q[i ? B.top0 + i - 1 : B.head]).multiply(qe(q2, tp[i * 2 + 1] * (kind === 'sprout' ? 1 : .5), 0, tp[i * 2] * (kind === 'sprout' ? 1 : .5))); child(B.tail0 + i, i ? B.tail0 + i - 1 : B.hips); Q[B.tail0 + i].copy(Q[i ? B.tail0 + i - 1 : B.hips]).multiply(qe(q2, ta[i * 2 + 1] * .8, ta[i * 2] * .8, 0)); }
    // ---- face uniforms and the points the brain needs
    U.uMouth.value.set(X[C.mc], Math.max(0, X[C.mo]), Math.max(.05, X[C.mw]), clamp(X[C.mt], 0, 1)); U.uEyes.value.set(Math.max(.12, X[C.pup]), clamp(X[C.dizzy], 0, 1), clamp(X[C.star], 0, 1), .5 + .5 * (this.far || 0)); U.uT.value = this.time;
    this.body.commit(); this.eye.set(0, .155, -.16).applyQuaternion(Q[B.head]).add(P[B.head]).applyMatrix4(M); this.hand.copy(P[B.goo]).applyMatrix4(M);
  }
  // damped pendulum pairs, each link chasing the one before
  sway(k, tx, tz, dt, hz) { const a = this.sw[k], w = hz * TAU, kk = w * w, z = 2 * .22 * w, n = Math.ceil(dt / .0095), h = dt / n; tx = clamp(tx, -.6, .6); tz = clamp(tz, -.6, .6); for (let q = 0; q < n; q++) for (let i = 0; i < 3; i++) { const gx = i ? a[i * 2 - 2] : tx, gz = i ? a[i * 2 - 1] : tz, m = 1 - i * .22; a[6 + i * 2] += ((gx - a[i * 2]) * kk * m - a[6 + i * 2] * z) * h; a[7 + i * 2] += ((gz - a[i * 2 + 1]) * kk * m - a[7 + i * 2] * z) * h; a[i * 2] = clamp(a[i * 2] + a[6 + i * 2] * h, -.9, .9); a[i * 2 + 1] = clamp(a[i * 2 + 1] + a[7 + i * 2] * h, -.9, .9); } }
  arm(u, f, h, s, x, y, z) { // rubbery two-part arm: bends when close, stretches when far
    const { P, Q, S, bind: b } = this.body; P[u].copy(b[u]).sub(b[B.belly]).applyQuaternion(Q[B.belly]).add(P[B.belly]); t1.set(x * s, y, z).sub(b[B.belly]).applyQuaternion(Q[B.belly]).add(P[B.belly]); P[h].copy(t1); const d = t1.sub(P[u]), L = Math.max(.05, d.length()), l0 = .143, st = Math.max(1, L / (l0 * 1.96)), l = l0 * st; d.divideScalar(L);
    const e = Math.sqrt(Math.max(0, l * l - L * L / 4)); t2.set(s * .75, -.55, .35).applyQuaternion(Q[B.belly]); t2.addScaledVector(d, -t2.dot(d)).normalize(); P[f].copy(P[u]).addScaledVector(d, L / 2).addScaledVector(t2, e);
    const rest = t3.set(s * .985, -.17, 0), n = V0.subVectors(P[f], P[u]).normalize(); Q[u].setFromUnitVectors(rest, n); n.subVectors(P[h], P[f]).normalize(); Q[f].setFromUnitVectors(rest, n); Q[h].copy(Q[f]); S[u].set(st, 1, 1); S[f].set(st, 1, 1);
  }
  leg(l, f, s, x, y, z, pitch) {
    const { P, Q, S, bind: b } = this.body; P[l].copy(b[l]).sub(b[B.hips]).applyQuaternion(Q[B.hips]).add(P[B.hips]); P[f].copy(b[f]); P[f].x += x; P[f].y += y; P[f].z += z; t1.subVectors(b[f], b[l]); const l0 = t1.length(); t1.divideScalar(l0); t2.subVectors(P[f], P[l]); const L = Math.max(.03, t2.length()); t2.divideScalar(L); Q[l].setFromUnitVectors(t1, t2); const st = L / l0; S[l].set(1 / Math.sqrt(Math.max(.6, st)), st, 1 / Math.sqrt(Math.max(.6, st))); qe(Q[f], pitch, -s * .16, 0);
  }
}
const V0 = V();
