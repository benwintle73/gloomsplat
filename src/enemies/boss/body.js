// Model, bones and acting of the giant. It borrows the small ones' skeleton, springs and clips (rig.js, pose.js, clips.js) at 3.4 times
// the size and a slower clock, which is what makes it feel heavy, and adds a jelly belly, eyebrows and a loose crown.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { Body, B, NAMES } from '../rig.js';
import { Animator } from '../pose.js';
import { C, CLIPS, MOOD } from '../clips.js';
import { makeLook } from './look.js';
export const SCALE = 3.4, SLOW = .72; export { B, C };
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), { clamp } = THREE.MathUtils, t1 = V(), t2 = V(), t3 = V(), n0 = V(), q1 = new THREE.Quaternion(), eul = new THREE.Euler(), qe = (x, y, z) => q1.setFromEuler(eul.set(x, y, z)), AX = ['x', 'y', 'z'];

// ---- clips only this one has. All run 0..1; the brain decides how many seconds that is
const k = (t, ...o) => Object.assign({ t }, ...o), M = MOOD, up = (h = 1.02, w = .36) => ({ rx: w, ry: h, rz: -.04, lx: w, ly: h, lz: -.04 }), out = (h = .5, w = .56) => ({ rx: w, ry: h, rz: .02, lx: w, ly: h, lz: .02 }), low = { rx: .20, ry: .10, rz: -.34, lx: .20, ly: .10, lz: -.34 }, seat = { fr: .15, fl: .15, frz: -.22, flz: -.22, frx: .06, flx: .06, frp: .7, flp: .7 }, stand = { fr: 0, fl: 0, frz: 0, flz: 0, frx: 0, flx: 0, frp: 0, flp: 0 };
const RAW = {
  bScoop: [k(0, { goo: 0 }), k(.22, { bx: .42, sq: -.20, ...low, goo: .3, hx: -.2 }, M.sly), k(.42, { ...low, goo: .8 }), k(.62, { bx: -.22, sq: .16, ...up(1.06, .24), goo: 1.5, hx: .16 }, M.mad, { mo: .6 }), k(1, { bx: -.34, sq: .10, ...up(1.10, .22), goo: 1.8, hx: .24, mo: .9 })],
  bFling: [k(0, { bx: -.34, sq: .1, ...up(1.08, .24), goo: 0 }), k(.10, { bx: .46, sq: -.10, rx: .30, ry: .62, rz: -.52, lx: .30, ly: .62, lz: -.52, mo: 1.1, mc: .5, mw: .14, mt: 1, goo: 0 }), k(.5, { bx: .50, sq: -.16, ...low }), k(1, { goo: 0, bx: 0 })],
  bRear: [k(0, {}), k(.34, { sq: -.30, bx: .16, ...low, mo: 0 }, M.mad), k(.60, { sq: .26, bx: -.20, ...up(1.06, .46), mo: 1.1, mw: .13, mt: 1, fr: .03, fl: .03 }), k(.86, { sq: .20, bx: .05, ...out(.95, .56), fr: .10, fl: .10 }), k(1, { sq: .10, bx: .34, ...out(.72, .60), fr: .10, fl: .10 })],
  bSquat: [k(0, {}), k(.5, { sq: -.32, bx: .20, rx: .44, ry: .20, rz: .24, lx: .44, ly: .20, lz: .24 }, M.sly), k(1, { sq: -.36, bx: .26, rx: .46, ry: .16, rz: .30, lx: .46, ly: .16, lz: .30 }, M.sly)],
  bFly: [k(0, { sq: .26, ...up(1.0, .50), fr: .06, fl: .06 }, M.sly, { mo: .8, lu: .1 }), k(.6, { ...out(.86, .60), fr: .12, fl: .12 }), k(1, { ...out(.70, .62), fr: .12, fl: .12, sq: .1 })],
  bDizzy: [k(0, { ...seat, dizzy: 1, lu: .10, ld: .02, lt: -.2, mc: -.2, mo: .45, mw: .085, ...out(.16, .52), bz: .16, hz: -.26, bx: -.10, by: .1 }), k(.5, { bz: -.16, hz: .26, bx: -.02, by: -.1 }), k(1.0, { bz: .16, hz: -.26, bx: -.10, by: .1 })],
  bTrip: [k(0, {}), k(.05, { sq: -.26, ...out(.7, .62) }, M.scared), k(.16, { bx: -.34, sq: .14, ...up(.92, .56), fr: .12, frz: -.2, mo: 1.1 }, M.scared), k(.27, { bx: .34, fr: 0, fl: .13, flz: -.2, frz: 0, ry: .5, ly: 1.0 }), k(.38, { bx: -.44, ...stand, ...up(1.0, .58), fr: .1 }), k(.50, { ...seat, sq: -.30, bx: -.16, ...out(.40, .62), lu: .9, ld: .8, mo: .7 }), k(.60, { sq: .10, lu: 0, ld: 0 }, seat), k(.68, { hx: -.35, hy: .3 }, seat), k(.76, { hx: -.35, hy: -.3, ...out(.26, .5), mo: .5 }, seat), k(.88, { hx: 0, hy: 0, bx: .2, sq: -.2, ...low, ...stand }, M.mad), k(1, { sq: .05, bx: 0 })],
  bHmph: [k(0, {}), k(.18, { sq: -.16, rx: .10, ry: .40, rz: -.38, lx: .10, ly: .44, lz: -.38, hx: .1 }, M.grump), k(.34, { sq: .14, hx: -.18, hz: .1, lu: .7, mc: -1.1 }), k(.55, { sq: -.08, hz: -.08, lu: .7 }), k(.75, { sq: .04 }), k(1, { rx: .10, ry: .40, rz: -.38, lx: .10, ly: .44, lz: -.38 }, M.grump)],
  bDrum: [k(0, {}), k(.12, { rx: .30, ry: .52, rz: -.10, lx: .02, ly: .24, lz: -.40, bx: -.12, mc: .9 }, M.sly), k(.26, { lx: .30, ly: .52, lz: -.10, rx: .02, ry: .24, rz: -.40, sq: .05 }), k(.40, { rx: .30, ry: .52, rz: -.10, lx: .02, ly: .24, lz: -.40, sq: -.05 }), k(.54, { lx: .30, ly: .52, lz: -.10, rx: .02, ry: .24, rz: -.40, sq: .05 }), k(.68, { rx: .30, ry: .52, rz: -.10, lx: .02, ly: .24, lz: -.40, sq: -.05 }), k(.82, { lx: .30, ly: .52, lz: -.10, rx: .02, ry: .24, rz: -.40, sq: .05 }), k(1, {})],
};
for (const n in RAW) { const tr = {}; for (const key of RAW[n]) for (const c in key) if (c !== 't') (tr[c] ||= []).push(key.t, key[c]); CLIPS[n] = { name: n, dur: 1, tracks: Object.keys(tr).map(c => [C[c], tr[c]]) }; }

async function loadModel(G) {
  const src = {}, g = await new GLTFLoader().loadAsync(G.assetBase + 'models/enemy_boss.glb'); g.scene.traverse(o => { if (o.isSkinnedMesh) src[o.name] = o; }); const sk = src.boss_0.skeleton, map = sk.bones.map(b => NAMES.indexOf(b.name)), m = new THREE.Matrix4();
  const bind = NAMES.map(n => V().setFromMatrixPosition(m.copy(sk.boneInverses[sk.bones.findIndex(b => b.name === n)]).invert())), lod = [0, 1].map(l => {
    const A = src['boss_' + l].geometry.attributes, n = A.position.count, a = new Uint8Array(n * 4), b = new Uint8Array(n * 4), c = new Uint8Array(n * 4), o = new THREE.BufferGeometry();
    for (let i = 0; i < n; i++) { let s = 0; for (let q = 0; q < 4; q++) { a[i * 4 + q] = Math.max(0, map[A.skinIndex.getComponent(i, q)]); c[i * 4 + q] = Math.round(A.color.getComponent(i, q) * 255); if (q) s += b[i * 4 + q] = Math.round(A.skinWeight.getComponent(i, q) * 255); } b[i * 4] = 255 - s; }
    o.setAttribute('position', A.position); o.setAttribute('normal', A.normal); o.setAttribute('skinIndex', new THREE.BufferAttribute(a, 4)); o.setAttribute('skinWeight', new THREE.BufferAttribute(b, 4, true)); o.setAttribute('aMask', new THREE.BufferAttribute(c, 4, true)); o.setIndex(src['boss_' + l].geometry.index); o.boundingSphere = new THREE.Sphere(V(0, .65, 0), 1.5); return o;
  }); return { kinds: [{ name: 'boss', bind, ends: {}, ear: [], lod }] };
}
class GiantBody extends Body {
  constructor(rig, scene) { super(rig, scene); this.mat = makeLook(); this.U = this.mat.U; for (const m of this.mesh) { m.material = this.mat; m.name = 'giant'; m.boundingSphere = new THREE.Sphere(V(0, .65, 0), 1.5); } }
  commit() { this.extra?.(); super.commit(); }
}
class GiantAnim extends Animator {
  constructor(body) { super(body); this.crownTilt = this.crown = this.crownV = this.lastAir = 0; this.jig = V(); this.jigV = V(); this.lastP = V(); this.lastV = V(); this.two = false; body.extra = () => this.extra(); }
  reset(p, yaw) { super.reset(p, yaw, 0); this.scale.set(1, 1, 1); this.size = SCALE; this.crown = this.crownV = this.lastAir = 0; this.jig?.set(0, 0, 0); this.jigV?.set(0, 0, 0); this.lastP?.copy(p); this.lastV?.set(0, 0, 0); }
  extra() { // bones the small ones do not have, set just before the skin matrices are built
    const { P, Q, S, bind: b } = this.body, X = this.x, hd = B.head;
    for (const s of [-1, 1]) { const i = s < 0 ? B.tail0 : B.tail1, tilt = clamp(X[C.lt], -.6, .8); P[i].copy(b[i]).sub(b[hd]); P[i].y += .012 - clamp(X[C.lu], -.1, 1) * .035 - Math.max(0, tilt) * .030 + Math.max(0, -tilt) * .055; P[i].z += .042; P[i].applyQuaternion(Q[hd]).add(P[hd]); Q[i].copy(Q[hd]).multiply(qe(0, 0, s * (tilt * .80 - .06))); }
    const tp = this.sw[2]; P[B.top0].copy(b[B.top0]).sub(b[hd]); P[B.top0].y += this.crown - .012; P[B.top0].applyQuaternion(Q[hd]).add(P[hd]); Q[B.top0].copy(Q[hd]).multiply(qe(-.06 + tp[1] * .5 + this.crown * 1.7, this.crown * 5, -.15 + tp[0] * .5 + this.crownTilt));
    if (this.two) { P[B.goo].addVectors(P[B.handL], P[B.handR]).multiplyScalar(.5); P[B.goo].y += .02 + .11 * X[C.goo]; P[B.goo].z -= .02; } S[B.goo].multiplyScalar(1.15); S[B.goo].y /= Math.pow(this.squashY, 1.4); // stays a ball while the body stretches
  }
  // dt is real time. The springs of the body run on the slow clock, crown and belly on the real one
  tick(I, dt) {
    this.update(I, dt * SLOW); const J = this.jig, W = this.jigV, U = this.body.U; t1.subVectors(I.pos, this.lastP); t1.y += I.air - this.lastAir; this.lastAir = I.air; this.lastP.copy(I.pos); t1.divideScalar(dt); t2.subVectors(t1, this.lastV); this.lastV.copy(t1); if (t2.lengthSq() > 900) t2.set(0, 0, 0);
    const c = Math.cos(I.yaw), s = Math.sin(I.yaw), sq = this.v[C.sq]; W.x -= (t2.x * c - t2.z * s) * .045; W.z -= (t2.x * s + t2.z * c) * .045; W.y -= t2.y * .055 + sq * dt * 1.2; W.x -= this.turn * dt * .5; const n = Math.ceil(dt / .012), h = dt / n;
    for (let i = 0; i < n; i++) for (const a of AX) { W[a] += (-J[a] * 330 - W[a] * 5.2) * h; J[a] = clamp(J[a] + W[a] * h, -.12, .12); } U.uJig.value.copy(J); U.uRip.value.w *= Math.exp(-3.4 * dt);
    this.crownV -= 5.5 * dt; this.crown += this.crownV * dt; if (this.crown < 0) { this.crown = 0; this.crownV = this.crownV < -.5 ? -this.crownV * .35 : 0; } this.crownTilt *= Math.exp(-1.5 * dt);
  }
  // same rubbery arm, longer and set wider; clip targets are stretched to its bigger body
  arm(u, f, h, s, x, y, z) {
    const { P, Q, S, bind: b } = this.body, bl = B.belly; P[u].copy(b[u]).sub(b[bl]).applyQuaternion(Q[bl]).add(P[bl]); t1.set((.27 + x * 1.06) * s, .09 + y * 1.06, z * 1.5 - .02).sub(b[bl]).applyQuaternion(Q[bl]).add(P[bl]); P[h].copy(t1); const d = t1.sub(P[u]), L = Math.max(.05, d.length()), l0 = .157, st = Math.max(1, L / (l0 * 1.96)), l = l0 * st; d.divideScalar(L);
    const e = Math.sqrt(Math.max(0, l * l - L * L / 4)); t2.set(s * .75, -.55, .35).applyQuaternion(Q[bl]); t2.addScaledVector(d, -t2.dot(d)).normalize(); P[f].copy(P[u]).addScaledVector(d, L / 2).addScaledVector(t2, e);
    const rest = t3.set(s * .922, -.381, -.06).normalize(); n0.subVectors(P[f], P[u]).normalize(); Q[u].setFromUnitVectors(rest, n0); n0.subVectors(P[h], P[f]).normalize(); Q[f].setFromUnitVectors(rest, n0); Q[h].copy(Q[f]); const w = 1 / Math.pow(st, .25); S[u].set(st, w, w); S[f].set(st, w, w);
  }
}
export async function makeGiant(G) { const body = new GiantBody(await loadModel(G), G.scene), anim = new GiantAnim(body); return { body, anim }; }
