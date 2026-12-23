// The best bit. A splatted Gloom squashes, spins up in a burst of paint while colour washes over it, lands as a Glow, cheers,
// then keeps Pip company for a while: hops along, dances, waves, and finally bounces away.
import * as THREE from 'three';
import { C } from './clips.js';
import { damp, wrap } from './pose.js';
const { clamp } = THREE.MathUtils, R = Math.random, rr = (a, b) => a + (b - a) * R(), v = new THREE.Vector3(), q = new THREE.Vector3(), yawTo = (e, x, z) => Math.atan2(-(x - e.pos.x), -(z - e.pos.z));
const T = { squash: .13, land: .95, stay: 1.0 }; // seconds after the splat

export function startFriend(e, hit, dir) {
  const f = e.friend = { st: 'pop', t: 0, life: rr(15, 22), kx: dir.x * .9, kz: dir.z * .9, turns: (R() < .5 ? -1 : 1) * (Math.PI * 4), y0: e.inp.lift, party: 0, big: hit.force > 1.2 || hit.source === 'party' }, U = e.body.U;
  v.copy(hit.point || v.set(e.pos.x, .7, e.pos.z)).applyMatrix4(e.body.inverse); v.set(clamp(v.x, -.35, .35), clamp(v.y, .15, 1), clamp(v.z, -.35, .35)); U.uSweep.value.set(v.x, v.y, v.z, .02); e.anim.stop(); e.leapT = -1; e.inp.air = 0; e.vel.set(0, 0, 0); if (hit.source === 'party') f.life = rr(10, 14);
  const A = e.anim; A.v[C.sq] = -9; for (const n of ['lu', 'ld']) A.x[C[n]] = .95;
}
export function celebrate(e, sec = 6) { if (e.friend && e.friend.st !== 'bye') { e.friend.party = sec; e.friend.life = Math.max(e.friend.life, sec + 4); if (e.friend.st !== 'pop') { e.goal = null; e.cancelPath(); e.friend.st = 'act'; e.friend.t = 9; } } }
export const leave = e => { if (e.friend && e.friend.st !== 'pop') e.friend.life = 0; };

export function updateFriend(e, dt, done) {
  const f = e.friend, I = e.inp, A = e.anim, G = e.G, P = G.player, U = e.body.U, pd = Math.hypot(P.pos.x - e.pos.x, P.pos.z - e.pos.z), py = yawTo(e, P.pos.x, P.pos.z); f.t += dt; e.age += dt; e.paint(dt); I.wind = 0; I.lean = 0; I.crouch = 0; I.focus = true; I.lookPitch = Math.atan2(P.eyePos.y - .8, Math.max(1.5, pd));
  if (e.leapT >= 0) { e.leaping(dt); return; }
  if (f.st === 'pop') {
    const t = f.t, up = clamp((t - T.squash) / (T.land - T.squash), 0, 1); I.mood = t < .30 ? 'scared' : 'joy'; I.lookYaw = py; I.yaw = e.yaw += wrap(py - e.yaw) * (1 - Math.exp(-6 * dt)); I.lift = f.y0 * (1 - up);
    if (t < T.squash) { A.x[C.sq] = Math.min(A.x[C.sq], -.18 - .26 * t / T.squash); A.x[C.lu] = A.x[C.ld] = .9; e.body.U.uFlash.value = 1 - t / T.squash * .5; }
    else if (up < 1) { // up, spinning, stretched, colour racing from where the paint landed
      if (!f.up) { f.up = 1; A.v[C.sq] = 11; A.play('whee', { fade: .06, hold: true }); } I.air = 4 * 1.05 * up * (1 - up); const s = 1 - (1 - up) ** 2.2; A.spin = f.turns * s; if (f.big) A.flip = -Math.PI * 2 * s; const k = clamp((t - T.squash) / .62, 0, 1); U.uSweep.value.w = .05 + k * k * (1.55 - .5 * k) + k * .35; A.x[C.lu] = Math.min(A.x[C.lu], up < .22 ? .8 : .05); if (up > .35) { A.x[C.pup] = .52; A.x[C.mo] = Math.max(A.x[C.mo], .9); }
      e.moveBody(f.kx * 1.2 * (1 - up), f.kz * 1.2 * (1 - up), 20, dt);
    } else { if (!f.land) { f.land = 1; I.air = 0; I.lift = 0; A.spin = A.flip = 0; A.v[C.sq] = -8; U.uSweep.value.w = 9; e.flash = .8; A.play('shimmy', { fade: .05 }); G.events.emit('glow:land', { enemy: e, pos: e.pos, color: e.color }); } e.moveBody(0, 0, 9, dt); if (t > T.land + .54) next(e, f, 'cheer'); }
    return;
  }
  f.life -= dt; if (f.party > 0) f.party -= dt; let look = py, face = py, wx = 0, wz = 0; I.mood = 'happy';
  if (f.st === 'act') { if (!A.playing()) { if (f.life <= 0) { f.st = 'bye'; f.t = 0; f.hops = 0; } else if (f.party > 0) next(e, f, R() < .5 ? 'dance' : 'cheer'); else choose(e, f, pd); } else if (A.act.name === 'dance') { f.spinT = (f.spinT || 0) + dt; } }
  else if (f.st === 'hop') { // bounce along beside Pip
    const s = pd > 9 ? 4.2 : 2.7; if (e.goal && (e.pathOk || e.req.live) && f.t < 7) { if (e.pathOk) { const end = e.follow(dt, .5); if (end) { e.goal = null; e.cancelPath(); e.want.set(0, 0, 0); } else { e.stuckCheck(dt); if (e.leapT >= 0) return; } } wx = e.want.x * s; wz = e.want.z * s; if (!e.pathOk) wx = wz = 0; if (wx || wz) face = Math.atan2(-wx, -wz); } else { e.goal = null; e.cancelPath(); next(e, f, pd < 14 && R() < .6 ? 'wave' : 'dance'); }
    look = Math.sin(e.age * 1.7) > .2 ? py : face; f.hopT = ((f.hopT || 0) + dt / .42) % 1; const h = wx || wz ? 4 * f.hopT * (1 - f.hopT) : 0; if (h < f.lastH && h < .12 && !f.low) { f.low = 1; A.v[C.sq] -= 3.2; G.events.emit('glow:hop', { enemy: e, pos: e.pos }); } else if (h > .3) f.low = 0; f.lastH = h; I.air = h * .34;
  } else if (f.st === 'bye') { // three cheerful hops, one enormous one, gone
    const n = f.t / .5, k = n | 0, u = n - k; look = k < 1 ? py : face; if (k !== f.hops) { f.hops = k; A.v[C.sq] -= 4 + k; if (k === 3) A.play('cheer', { rate: .6, hold: true }); } if (k < 3) I.air = 4 * u * (1 - u) * (.3 + .2 * k); else { const w = clamp((f.t - 1.5) / .75, 0, 1); I.air = 3.0 * (1 - (1 - w) ** 2); A.spin += dt * 16 * w; A.size = 1 - clamp((w - .72) / .28, 0, 1) ** 2 * .96; I.mood = 'joy'; if (w >= 1) { G.events.emit('glow:bye', { enemy: e, pos: v.set(e.pos.x, I.air + .5, e.pos.z).clone(), color: e.color }); done(e); return; } }
  }
  // stay out of Pip's way and off each other's toes
  if (pd < 1.7 && pd > .01 && f.st !== 'bye') { const k = (1.7 - pd) * 3; wx += (e.pos.x - P.pos.x) / pd * k; wz += (e.pos.z - P.pos.z) / pd * k; } for (const o of e.D.list) if (o !== e && !o.free) { q.subVectors(e.pos, o.pos).setY(0); const d = q.length(); if (d < 1.1 && d > .01) { wx += q.x / d * (1.1 - d) * 3; wz += q.z / d * (1.1 - d) * 3; } }
  e.moveBody(wx, wz, 9, dt); const m = 8 * dt; e.yaw = wrap(e.yaw + clamp(wrap(face - e.yaw) * (1 - Math.exp(-11 * dt)), -m, m)); I.yaw = e.yaw; I.lookYaw = look; if (f.st !== 'hop' && f.st !== 'bye') I.air = damp(I.air, 0, 18, dt); if (f.st === 'hop' || f.st === 'bye') { v.copy(e.vel); }
}
function next(e, f, clip) { f.st = 'act'; f.t = 0; e.inp.air = 0; if (clip === 'cheer') e.G.events.emit('glow:cheer', { enemy: e, pos: e.pos }); e.anim.play(clip); f.last = clip; }
function choose(e, f, pd) { // wander near the player but never in the middle of the view
  if (pd < 14 && f.last !== 'wave' && R() < .55) return next(e, f, 'wave'); if (pd < 6 && R() < .5) return next(e, f, R() < .7 ? 'dance' : 'giggle');
  const P = e.G.player, a = Math.atan2(P.forward.x, P.forward.z); for (let i = 0; i < 10; i++) { const s = (R() < .5 ? -1 : 1) * rr(.45, 1.5), r = rr(2.8, 6), x = P.pos.x + Math.sin(a + s) * r, z = P.pos.z + Math.cos(a + s) * r; if (e.nav.ok(x, z) && Math.hypot(x - e.pos.x, z - e.pos.z) < 30) { f.st = 'hop'; f.t = 0; f.hopT = 0; e.anim.stop(); e.go(x, z, 3); return; } } next(e, f, 'dance');
}
