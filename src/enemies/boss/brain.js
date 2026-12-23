// The fight. One simple loop a child can learn: stare, lob goo, stare, belly slam (jump the wave!), sit dizzy (splat it now!), hop away.
// Every move shows itself for at least 0.9 s first. Colour is the health bar: see look.js.
import * as THREE from 'three';
import { makeGiant, B, C, SCALE, SLOW } from './body.js';
import { PATCHES, PAINT } from './look.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), { clamp } = THREE.MathUtils, R = Math.random, rr = (a, b) => a + (b - a) * R(), wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt));
const HARD = { hp: 8600, wind: 1, rest: [1.5, 1.15, .85], balls: [3, 5, 7], speed: 11, ring: 8.5, gap: 1.2, dizzy: [2.4, 2.2, 2], ball: 14, wave: 20, turn: 1.7 };
const EASY = { hp: 6600, wind: 1.35, rest: [2.3, 1.9, 1.5], balls: [2, 3, 4], speed: 8.5, ring: 6.5, gap: 1.6, dizzy: [3.2, 3, 2.8], ball: 14, wave: 20, turn: 1.2 }; // core halves the damage itself
const BONUS = 1.8, LEVEL = [-1, .40, .77, 1.7], RADIUS = 1.95, TRIP = 2.9, STUN = 'dizzy';
// ellipsoids in creature space: [bone, offset, radii, part]. Slightly bigger than the body, so a near miss is a hit
const HIT = [[B.hips, [0, .18, -.02], [.565, .43, .52], 'torso'], [B.belly, [0, -.04, -.16], [.46, .33, .42], 'torso'], [B.head, [0, .14, 0], [.45, .37, .42], 'head'], [B.head, [0, -.06, -.20], [.40, .17, .23], 'torso'], [B.handL, [-.06, 0, 0], [.17, .16, .17], 'limb'], [B.handR, [.06, 0, 0], [.17, .16, .17], 'limb'], [B.farmL, [0, 0, 0], [.13, .13, .13], 'limb'], [B.farmR, [0, 0, 0], [.13, .13, .13], 'limb'], [B.footL, [-.01, -.01, -.13], [.19, .13, .26], 'limb'], [B.footR, [.01, -.01, -.13], [.19, .13, .26], 'limb'], [B.earL2, [-.03, 0, 0], [.16, .16, .12], 'limb'], [B.earR2, [.03, 0, 0], [.16, .16, .12], 'limb'], [B.top0, [0, .08, 0], [.21, .15, .21], 'limb']].map(([b, o, r, p]) => ({ b, o: V(...o), r: V(...r), p }));

export async function createBoss(G) {
  const { body, anim } = await makeGiant(G), U = body.U, P = G.player, L = G.layout.boss, home = L.home, E = G.events, pos = V(), vel = V(), from = V(), to = V(), a = V(), d = V(), q = V(), qi = new THREE.Quaternion(), grow = new Float32Array(PATCHES), rise = new Float32Array(PATCHES);
  const I = { pos, vel: V(), yaw: 0, lookYaw: 0, lookPitch: 0, mood: 'grump', crouch: 0, lean: 0, lift: 0, wind: 0, air: 0, focus: true }, ev = { kind: '', dur: 0, pos }; let T = HARD, hp = 1, st = 'off', t = 0, dur = 0, step = 0, rings = 0, air = 0, level = -1, flash = 0, nPatch = 0, hopT = 1, hopH = 3, taunts = 0, called = 0, idleClip = '', since = 0;
  const tune = () => { T = G.settings.difficulty === 'easy' ? EASY : HARD; }; tune(); E.on('settings', tune);
  // places it may stand: inside the arena circle, a full belly away from everything solid and from the trampolines, so Pip can always walk round it
  const spots = [], room = RADIUS + P.radius * 2 + .12, bd = G.physics.bounds; for (let x = -L.r; x <= L.r; x++) for (let z = -L.r; z <= L.r; z++) { const X = home[0] + x, Z = home[1] + z; if (Math.hypot(x, z) > L.r - 1.5 || X < bd.x0 + room || X > bd.x1 - room || Z < bd.z0 + room || G.layout.boxes.some(b => b.y - b.hy < 5 && G.physics.overlap(b, X, Z, room)) || G.layout.pads.some(p => Math.hypot(p.x - X, p.z - Z) < p.r + RADIUS + .5)) continue; spots.push([X, Z]); }
  const lowPath = (x, z, h) => { for (let i = 1; i < 12; i++) { const u = i / 12, y = 4 * h * u * (1 - u), X = pos.x + (x - pos.x) * u, Z = pos.z + (z - pos.z) * u; for (const b of G.layout.boxes) if (b.y + b.hy > y + .15 && Math.hypot(b.x - X, b.z - Z) < b.r + RADIUS && G.physics.overlap(b, X, Z, RADIUS * .85)) return false; } return true; };
  const play = (n, sec, o = {}) => anim.play(n, { fade: .12, rate: anim_rate(n, sec), ...o }), anim_rate = (n, sec) => 1 / (sec * SLOW), tell = (kind, s) => { ev.kind = kind; ev.dur = s; ev.pos = pos; E.emit('boss:windup', ev); };
  const go = (s, sec = 0) => { st = s; t = 0; dur = sec; };
  const show = v => body.show(v ? (G.mobile ? 1 : 0) : -1), ripple = (x, y, z, w) => U.uRip.value.set(x, y, z, w);

  const api = {
    pos, id: 1, variant: 1, color: 0x19c3dc, phase: 0, alive: false, get hp() { return hp; }, get state() { return st; }, get aimY() { return pos.y + air + 1.9; }, spots, body, anim, tune: () => T, room,
    spawn({ pos: p, phase = 0 }) {
      tune(); pos.set(p[0], 0, p[2]); api.phase = clamp(phase | 0, 0, 2); hp = 1 - api.phase / 3; api.alive = true; air = 0; step = 0; taunts = 0; rings = 0; flash = 0; called = api.phase; level = LEVEL[api.phase]; nPatch = 0; anim.two = false; for (const b of U.uBlot.value) b.w = 0; grow.fill(0); rise.fill(0); U.uGlow.value = 0; U.uFlash.value = 0; ripple(0, 0, 0, 0);
      Object.assign(I, { yaw: Math.atan2(-(P.pos.x - pos.x), -(P.pos.z - pos.z)), mood: 'grump', air: 0, lift: 0 }); I.lookYaw = I.yaw; anim.reset(pos, I.yaw); go('wake', api.phase ? 1.4 : 2.4); play('startle', .9, { rate: 1 }); anim.tick(I, 1 / 60); show(true); skin.stale = true; paint(9); E.emit('boss:wake', { pos });
    },
    clear() { api.alive = false; st = 'off'; show(false); },
    // info.point lands a patch of paint. Returns true for the splat that rescues it
    damage(n, i = {}) {
      if (!api.alive || !(n > 0)) return false; const pt = i.point || a.set(pos.x, 1.6, pos.z), safe = st === 'trip', k = safe ? 0 : st === STUN ? BONUS : 1; if (i.part === 'head') n *= .65; // a big face is easy to hit: a small bonus is enough
      E.emit('boss:hit', { point: pt, k }); if (safe) return false; flash = 1; since = 0; const floor = 1 - (api.phase + 1) / 3; hp = Math.max(floor, hp - n * k / T.hp); if (hp < 1e-4) hp = 0;
      a.copy(pt).applyMatrix4(body.inverse); ripple(a.x, a.y, a.z, Math.min(.022, U.uRip.value.w + .005)); if (i.dir) { d.copy(i.dir).transformDirection(body.inverse); anim.jigV.addScaledVector(d, .22); } anim.v[C.sq] -= .10; anim.crownV += .12; anim.crownTilt = clamp(anim.crownTilt + rr(-.06, .06), -.3, .3);
      const want = Math.ceil((1 - hp - api.phase / 3) * 3 * PATCHES * .62); if (nPatch < want) patch(a);
      if (hp <= floor + 1e-6) { if (api.phase < 2) trip(); else return burst(); } return false;
    },
    raycast(o, dir, max = 200) {
      if (!api.alive) return null; const cx = pos.x - o.x, cy = pos.y + air + 2.2 - o.y, cz = pos.z - o.z, m = cx * dir.x + cy * dir.y + cz * dir.z; if (cx * cx + cy * cy + cz * cz - m * m > 14 || m < -4) return null;
      const lo = q.copy(o).applyMatrix4(body.inverse), ld = d.copy(dir).applyMatrix4(NM.copy(body.inverse).setPosition(0, 0, 0)), pad = (G.settings.difficulty === 'easy' ? .03 : .012); let best = max, hit = null; // t stays in metres because ld is not normalised
      for (const h of HIT) { qi.copy(body.Q[h.b]).invert(); const c = a.copy(lo).sub(body.P[h.b]).applyQuaternion(qi).sub(h.o), e = e1.copy(ld).applyQuaternion(qi); c.set(c.x / (h.r.x + pad), c.y / (h.r.y + pad), c.z / (h.r.z + pad)); e.set(e.x / (h.r.x + pad), e.y / (h.r.y + pad), e.z / (h.r.z + pad)); const A = e.dot(e), Bb = c.dot(e), D = Bb * Bb - A * (c.dot(c) - 1); if (D < 0) continue; const s = (-Bb - Math.sqrt(D)) / A; if (s < 0 || s >= best) continue; best = s; hit = h; nn.copy(c).addScaledVector(e, s); nn.set(nn.x / h.r.x, nn.y / h.r.y, nn.z / h.r.z).applyQuaternion(body.Q[h.b]).transformDirection(body.matrix); }
      if (!hit) return null; const k = skin.ray(lo, ld, nn2); if (k > 0 && k < max) { best = k; nn.copy(nn2).transformDirection(body.matrix); } // the shapes say yes or no, the real skin says exactly where
      return hit ? { enemy: api, part: hit.p, dist: best, point: o.clone().addScaledVector(dir, best), normal: nn.clone() } : null;
    },
    update(dt) {
      if (st === 'off') { if (body.lod >= 0) show(false); return; } if (!(dt > 0)) return; t += dt; since += dt; brain(dt); push(dt);
      for (let i = 0; i < PATCHES; i++) if (grow[i] > 0) { const b = U.uBlot.value[i]; rise[i] += ((grow[i] - b.w) * 260 - rise[i] * 17) * dt; b.w = Math.max(.001, b.w + rise[i] * dt); }
      const L1 = LEVEL[api.alive ? api.phase : 3]; if (level < L1) { level = Math.min(L1, Math.max(level, 0) + dt * (api.alive ? .34 : 1.15)); U.uGlow.value = 1; } else U.uGlow.value = Math.max(0, U.uGlow.value - dt * 1.5); U.uLevel.value = level; flash = Math.max(0, flash - dt * 8); U.uFlash.value = flash * .10;
      I.air = air + Math.max(0, anim.x[C.hop]) * (SCALE - 1); anim.tick(I, dt); skin.stale = true;
    },
  };
  const skin = new Skin(body), nn2 = V(), NM = new THREE.Matrix4(), e1 = V(), nn = V();
  // a full load is fewer shots than the fight needs, so running dry must be impossible: more paint at the start and with every dizzy spell
  function paint(mags) { for (const s of G.weapons?.slots || []) s.reserve = Math.min(s.def.reserveMax, s.reserve + s.def.magSize * mags); }
  function patch(p) { let i = nPatch++ % PATCHES, b = U.uBlot.value; for (let n = 0; n < PATCHES; n++) if (grow[n] > 0 && p.distanceTo(b[n]) < grow[n] * .75) { p.x += rr(-.16, .16); p.y += rr(-.10, .16); p.z += rr(-.05, .05); break; } b[i].set(p.x, p.y, p.z, .02); grow[i] = rr(.115, .165); rise[i] = 1; U.uBlotC.value[i].copy(PAINT[i % PAINT.length]); }
  function trip() { api.phase++; nPatch = 0; anim.two = false; air = 0; anim.crownV = 3.1; go('trip', TRIP); play('bTrip', TRIP, { fade: .05 }); E.emit('boss:phase', { phase: api.phase }); }
  function burst() { api.alive = false; hp = 0; anim.two = false; anim.crownV = 4.2; go('burst', .32); anim.stop(); anim.v[C.sq] = -6; from.copy(pos); hopH = Math.max(0, air); E.emit('boss:rescued', { pos }); return true; }
  function next() { // what comes after a stare. Volley and slam take turns, with a hop after each slam
    const k = step++ % 3; if (k === 0) { const w = 1.25 * T.wind; anim.two = true; play('bScoop', w, { hold: true }); go('volley', w); tell('volley', w); }
    else if (k === 1) { rings = api.phase ? 2 : 1; slam(1.25 * T.wind); } else if (pick()) { const w = .95 * T.wind; play('bSquat', w, { hold: true }); go('squat', w); tell('hop', w); } else step = 0;
  }
  function slam(w) { play('bRear', w, { hold: true, fade: .08 }); go('slam', w); tell('slam', w); }
  function pick() { // a free spot well away from Pip, a decent jump from here, with nothing tall in the way
    let bs = -1e9; const px = P.pos.x + P.vel.x * .8, pz = P.pos.z + P.vel.z * .8; for (const s of spots) { const D = Math.hypot(s[0] - pos.x, s[1] - pos.z), e = Math.hypot(s[0] - px, s[1] - pz); if (D < 5 || D > 15 || e < 6) continue; const v = R() * 5 - Math.abs(e - 10.5) * .6 - Math.abs(D - 9) * .25; if (v > bs && lowPath(s[0], s[1], height(D))) { bs = v; to.set(s[0], 0, s[1]); } } return bs > -1e8;
  }
  const height = D => 2.6 + D * .13;
  function land(big) { anim.v[C.sq] = -big; anim.jigV.y -= 1.6; ripple(0, .3, -.4, .02); anim.crownV = Math.max(anim.crownV, 1.3); const e = Math.hypot(P.pos.x - pos.x, P.pos.z - pos.z); if (!P.god && P.alive) P.addTrauma(clamp(.42 - e * .016, .05, .34)); }
  function volley() { // a fan of big slow balls. The middle one goes where Pip stands now, so a side step beats it and the gaps are wide
    const n = T.balls[api.phase], o = anim.hand; q.copy(o); const flat = Math.hypot(P.pos.x - q.x, P.pos.z - q.z), base = Math.atan2(P.pos.x - q.x, P.pos.z - q.z), gap = clamp(2.5 / Math.max(4, flat), .15, .42);
    for (let i = 0; i < n; i++) { const f = base + (i - (n - 1) / 2) * gap; d.set(Math.sin(f) * flat, P.pos.y + 1 - q.y, Math.cos(f) * flat).normalize(); G.combat.lob({ origin: q, dir: d, source: api, damage: T.ball, speed: T.speed * (i % 2 ? .9 : 1), r: .42 }); }
  }
  function brain(dt) {
    const px = P.pos.x - pos.x, pz = P.pos.z - pos.z, pd = Math.hypot(px, pz), face = Math.atan2(-px, -pz); let turn = T.turn, aim = face, look = face, mood = 'grump'; I.lift = damp(I.lift, st === STUN || (st === 'trip' && t > TRIP * .42 && t < TRIP * .80) ? -.15 * SCALE : 0, 9, dt);
    if (st === 'wake') { if (t > .9 && !anim.playing()) play('bHmph', dur - .9); if (t >= dur) go('idle', .5); }
    else if (st === 'idle') {
      mood = since < .5 ? 'mad' : 'grump'; if (!P.alive) { mood = 'sly'; if (!anim.playing()) play('bDrum', 1.6); t = 0; }
      else { if (t < .1 && dur > .8 && !anim.playing() && R() < .5) { idleClip = idleClip === 'bDrum' ? 'raspberry' : idleClip === 'raspberry' ? 'bHmph' : 'bDrum'; if (idleClip === 'raspberry') anim.play(idleClip, { rate: 1.3 }); else play(idleClip, dur); } if (t >= dur && Math.abs(wrap(face - I.yaw)) < .5) next(); }
    } else if (st === 'volley') { mood = 'mad'; if (t >= dur) { volley(); anim.two = false; anim.x[C.goo] = 0; play('bFling', .8, { fade: .03 }); go('after', .8); } }
    else if (st === 'slam') { // squat, spring up, and down on that belly
      mood = 'mad'; turn *= .5; const u = clamp((t - dur * .52) / (dur * .48), 0, 1); air = 4 * 1.25 * u * (1 - u);
      if (t >= dur) { air = 0; land(7); G.combat.ring({ pos, speed: T.ring, max: 27, damage: T.wave }); E.emit('boss:slam', { pos }); if (--rings > 0) slam(T.gap); else { play('bDizzy', 1.5, { loop: true, fade: .15 }); go(STUN, T.dizzy[api.phase]); paint(3); } }
    } else if (st === STUN) { aim = I.yaw; look = I.yaw; if (t >= dur) { anim.stop(); anim.v[C.sq] = 3; go('idle', .7); } }
    else if (st === 'squat') { aim = Math.atan2(-(to.x - pos.x), -(to.z - pos.z)); turn = 3.5; look = aim; mood = 'sly'; if (t >= dur) { const D = Math.hypot(to.x - P.pos.x, to.z - P.pos.z); if (D < 3.6 && !pick()) { step = 0; go('idle', .3); anim.stop(); return; } from.copy(pos); const l = from.distanceTo(to); hopH = height(l); hopT = .85 + l * .028; play('bFly', hopT, { fade: .05, hold: true }); anim.v[C.sq] = 6; go('fly', hopT); } }
    else if (st === 'fly') { const u = clamp(t / hopT, 0, 1); aim = Math.atan2(-(to.x - from.x), -(to.z - from.z)); look = face; mood = 'sly'; pos.lerpVectors(from, to, u); air = 4 * hopH * u * (1 - u); if (u >= 1) { air = 0; anim.stop(); land(6); E.emit('boss:land', { pos }); go('idle', T.rest[api.phase]); } }
    else if (st === 'after') { if (t >= dur) go('idle', T.rest[api.phase]); }
    else if (st === 'trip') { aim = I.yaw; mood = 'scared'; if (t >= dur) { if (called < api.phase) { called = api.phase; E.emit('boss:call', { n: api.phase }); } step = 1; anim.stop(); play('bHmph', .9); go('idle', 1.0); } }
    else if (st === 'burst') { // colour shoots up through it, it leaves the ground spinning, and a friend comes down
      mood = 'joy'; aim = face; turn = 6; air = Math.max(0, hopH * (1 - t / .3)); if (t >= dur) { hopH = 2.6; anim.v[C.sq] = 9; anim.play('whee', { fade: .06, hold: true }); go('soar', 1.35); } }
    else if (st === 'soar') { mood = 'joy'; aim = face; turn = 6; const u = clamp(t / dur, 0, 1); air = 4 * hopH * u * (1 - u); anim.spin = Math.PI * 4 * (1 - (1 - u) ** 2); if (u >= 1) { air = 0; anim.spin = 0; anim.stop(); land(6); go('party'); taunts = 0; E.emit('glow:land', { enemy: api, pos, color: api.color }); } }
    else if (st === 'party') { mood = 'joy'; if (!anim.playing()) { const n = PARTY[taunts++ % PARTY.length]; anim.play(n, { rate: 1.25 }); if (n === 'cheer') { anim.crownV = 2; E.emit('glow:cheer', { enemy: api, pos }); } } }
    const m = turn * dt; I.yaw = wrap(I.yaw + clamp(wrap(aim - I.yaw) * (1 - Math.exp(-7 * dt)), -m, m)); I.lookYaw = look; I.lookPitch = clamp(Math.atan2(P.eyePos.y - 2.95 - air, Math.max(2, pd)), -.6, .3); I.mood = mood;
  }
  // it is soft: Pip and the small ones are nudged out from under it, never trapped or hurt
  function push(dt) {
    const y = P.pos.y - air; let r = RADIUS; if (st === 'fly' && t > hopT * .5) shove(to, clamp((t / hopT - .5) * 2.4, 0, 1) * (RADIUS + .5), dt); // clear the landing place first
    if (P.pos.y + P.height > air + .1 && y < 4.1) { if (y > 2.4) r *= Math.sqrt(Math.max(.05, 1 - ((y - 2.4) / 1.75) ** 2)); shove(pos, r, dt); }
    for (const e of G.enemies.list) { const x = e.pos.x - pos.x, z = e.pos.z - pos.z, l = Math.hypot(x, z) || .01, g = RADIUS + .35 - l; if (g > 0 && air < 1.2) { const s = Math.min(g, 7 * dt) / l; e.pos.x += x * s; e.pos.z += z * s; } }
  }
  function shove(c, r, dt) { let x = P.pos.x - c.x, z = P.pos.z - c.z, l = Math.hypot(x, z); const g = r + P.radius - l; if (g <= 0) return; if (l < .02) { x = Math.sin(I.yaw); z = Math.cos(I.yaw); l = 1; } const s = Math.min(g / dt, 9) / l; vel.set(x * s, 0, z * s); const y = P.pos.y; G.physics.moveCylinder(P.pos, vel, dt, P.radius, P.height); if (!P.grounded) P.pos.y = y; const vn = (P.vel.x * x + P.vel.z * z) / l; if (vn < 0) { P.vel.x -= vn * x / l; P.vel.z -= vn * z / l; } }
  // parked in sight until the first tick, so warm-up compiles everything it needs
  pos.set(L.p[0], 0, L.p[2]); anim.reset(pos, Math.PI); anim.update(I, 1 / 60); body.show(0); return api;
}
// The low detail mesh posed on the CPU, at most once a frame and only when somebody shoots
class Skin {
  constructor(body) { this.b = body; const g = body.mesh[1].geometry, A = g.attributes; this.p = A.position.array; this.j = A.skinIndex.array; this.w = A.skinWeight.array; this.o = new Float32Array(this.p.length); this.stale = true; const I = g.index.array, L = []; for (let i = 0; i < I.length; i += 3) { const m = A.aMask.array[I[i] * 4 + 3]; if (m < 200 || m > 210) L.push(I[i], I[i + 1], I[i + 2]); } this.i = new Uint16Array(L); }
  pose() { const { p, j, w, o } = this, M = this.b.skel.boneMatrices; this.stale = false; for (let i = 0, n = p.length / 3; i < n; i++) { const a = p[i * 3], b = p[i * 3 + 1], c = p[i * 3 + 2]; let x = 0, y = 0, z = 0; for (let q = i * 4, e = q + 4; q < e; q++) { const v = w[q] / 255; if (!v) continue; const k = j[q] * 16; x += v * (M[k] * a + M[k + 4] * b + M[k + 8] * c + M[k + 12]); y += v * (M[k + 1] * a + M[k + 5] * b + M[k + 9] * c + M[k + 13]); z += v * (M[k + 2] * a + M[k + 6] * b + M[k + 10] * c + M[k + 14]); } o[i * 3] = x; o[i * 3 + 1] = y; o[i * 3 + 2] = z; } }
  ray(r, d, n) { // nearest front face along r + t d, or -1
    if (this.stale) this.pose(); const o = this.o, I = this.i; let best = 1e9; for (let i = 0; i < I.length; i += 3) {
      const a = I[i] * 3, b = I[i + 1] * 3, c = I[i + 2] * 3, ax = o[a], ay = o[a + 1], az = o[a + 2], ux = o[b] - ax, uy = o[b + 1] - ay, uz = o[b + 2] - az, vx = o[c] - ax, vy = o[c + 1] - ay, vz = o[c + 2] - az, nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, D = -(d.x * nx + d.y * ny + d.z * nz); if (D <= 1e-12) continue;
      const sx = r.x - ax, sy = r.y - ay, sz = r.z - az, t = (sx * nx + sy * ny + sz * nz) / D; if (t < 0 || t >= best) continue; const ex = sy * d.z - sz * d.y, ey = sz * d.x - sx * d.z, ez = sx * d.y - sy * d.x, u = (vx * ex + vy * ey + vz * ez) / D, v = -(ux * ex + uy * ey + uz * ez) / D; if (u < 0 || v < 0 || u + v > 1) continue; best = t; n.set(nx, ny, nz);
    } if (best > 1e8) return -1; n.normalize(); return best; }
}
const PARTY = ['cheer', 'dance', 'wave', 'cheer', 'dance'];
