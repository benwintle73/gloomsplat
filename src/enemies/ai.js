// The gang's brain. One Director shares what they know and hands out turns (who may throw, who sneaks round, who creeps closer);
// each Gloom runs a small state machine on top of steering. Seconds and metres throughout.
import * as THREE from 'three';
import { collide } from './nav.js';
import { damp, wrap } from './pose.js';
import { BLOTS, PAINT, dress, colourways } from './look.js';
import { C } from './clips.js';
import { startFriend, updateFriend } from './friend.js';
const { clamp, lerp } = THREE.MathUtils, R = Math.random, rr = (a, b) => a + (b - a) * R(), V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), dist = (ax, az, bx, bz) => Math.hypot(ax - bx, az - bz), any = a => a[R() * a.length | 0];
const t1 = V(), t2 = V(), aimP = V();
// Fair play first: every throw has a visible wind up, the ball is slow enough to side-step, and only a few throw at once.
const LEVELS = {
  normal: { hp: 125, dmg: 12, speed: 15, windup: .62, throwers: 2, many: 3, hit: .72, first: .25, lead: .5, rest: [.5, 1.3], run: 3.9, creep: 2.4, react: [.55, .85], grace: 1.6, brave: .5 },
  easy: { hp: 95, dmg: 12, speed: 11, windup: .95, throwers: 1, many: 2, hit: .45, first: 0, lead: 0, rest: [1.2, 2.6], run: 3.2, creep: 2.0, react: [.8, 1.2], grace: 2.6, brave: 9 }, // core halves the damage itself
};
export const TUNE = { walk: 1.15, far: 40, balls: 3, ...LEVELS.normal };
export const tune = G => Object.assign(TUNE, LEVELS[G.settings.difficulty] || LEVELS.normal);
const EYE = .80, LOW = .50; // sight heights of a standing and a tucked-in creature

export class Director {
  constructor(G, nav) {
    this.G = G; this.nav = nav; this.list = []; this.covers = G.layout.covers.filter(c => nav.ok(c.x, c.z) || nav.clear[nav.cell(c.x, c.z)] > .3).map((c, i) => { // peek spot: step out past the edge (tall) or stand up (low)
      const rx = -c.nz, rz = c.nx, s = c.peek === 'right' ? 1 : c.peek === 'left' ? -1 : 0; const top = c.low ? topOf(G, c) : 0; return { i, x: c.x, z: c.z, nx: c.nx, nz: c.nz, low: c.low, top, lift: c.low ? Math.max(0, top - .56) : 0, side: s, px: s ? c.x + rx * s * .74 - c.nx * .12 : c.x + c.nx * .15, pz: s ? c.z + rz * s * .74 - c.nz * .12 : c.z + c.nz * .15, owner: null, hot: 0, score: 0 };
    }).filter(c => nav.near(c.x, c.z) >= 0 && c.x > -29.6 && c.x < 29.6 && (!c.side || nav.ok(c.px, c.pz)));
    this.top = []; this.reset(); this.player = { x: 0, z: 0, eye: 1.6, speed: 0, seen: false, reload: false };
    G.events.on('weapon:fire', () => this.noise(48)); G.events.on('player:step', e => { if (!e.crouch) this.noise(e.sprint ? 10 : 5); });
    G.events.on('impact', e => { if (e.source === 'player') for (const q of this.list) if (q.alive) { const d = Math.hypot(e.point.x - q.pos.x, e.point.z - q.pos.z); if (d < 1.7 && e.point.y < 2.6) q.suppress = Math.min(3, q.suppress + (1.7 - d) * .42); } });
  }
  nextKind() { this.bag ||= []; if (!this.bag.length) this.bag = [0, 1, 2].sort(() => R() - .5); return this.bag.pop(); } // every group is a mix
  reset() { this.known = false; this.kx = this.kz = 0; this.seenT = 99; this.contactT = 0; this.shoot = new Set(); this.flankT = 2.5; this.pushT = 3; this.tick = 0; this.barkT = 0; this.coverJob = 0; this.hiddenT = 0; for (const c of this.covers) { c.owner = null; c.hot = 0; } }
  spotted(x, z) { if (!this.known) { this.contactT = 0; this.flankT = Math.min(this.flankT, 3.5); } this.known = true; this.kx = x; this.kz = z; this.seenT = 0; }
  noise(r) { const p = this.G.player.pos; for (const e of this.list) if (e.alive) { const d = dist(e.pos.x, e.pos.z, p.x, p.z); if (d < r) { if (!e.alerted) { if (r > 20 || d < 3.5) e.alertAt(p.x + rr(-1, 1) * d * .12, p.z + rr(-1, 1) * d * .12, r > 20 ? rr(.25, .9) : rr(.3, .7)); else if (!e.hear) { e.hear = 1.4; e.hearYaw = Math.atan2(-(p.x - e.pos.x), -(p.z - e.pos.z)); } } else if (r > 20) { this.kx = lerp(this.kx, p.x, .5); this.kz = lerp(this.kz, p.z, .5); this.seenT = Math.min(this.seenT, 1.5); this.known = true; } } } }
  bark(e, type, gap = 2.2) { if (this.barkT > 0 && type !== 'mandown' && type !== 'giggle') return; this.barkT = gap; this.G.events.emit('enemy:bark', { enemy: e, type }); }
  // is it inside what the player can see right now?
  onScreen(e) { const p = this.G.player, dx = e.pos.x - p.pos.x, dz = e.pos.z - p.pos.z, d = Math.hypot(dx, dz) || 1; return (dx * p.forward.x + dz * p.forward.z) / d / (Math.hypot(p.forward.x, p.forward.z) || 1) > .66; }
  // may this one throw now?
  token(e) { if (this.shoot.has(e)) return true; const max = this.alertN >= 5 ? TUNE.many : TUNE.throwers; if (this.shoot.size >= max || !this.G.player.alive || e.tokT > 0) return false; if (!this.onScreen(e)) for (const q of this.shoot) if (!this.onScreen(q)) return false; // never two from behind
    this.shoot.add(e); return true; }
  release(e, cd = rr(...TUNE.rest)) { if (this.shoot.delete(e)) e.tokT = cd; }
  update(dt) {
    const p = this.G.player, P = this.player; P.x = p.pos.x; P.z = p.pos.z; P.eye = p.pos.y + (p.eye || 1.6); P.speed = p.speed || 0; this.seenT += dt; this.barkT -= dt; this.contactT += this.known ? dt : 0; this.flankT -= dt; this.pushT -= dt; this.tick -= dt; if (this.tick > 0) return; this.tick = .4;
    const L = this.list; let n = 0, fl = 0, pu = 0, sx = 0, sz = 0; for (const e of L) if (e.alive && e.alerted) { n++; sx += e.pos.x; sz += e.pos.z; if (e.role === 'flank') fl++; if (e.role === 'push') pu++; } this.alertN = n; for (const e of this.shoot) if (!e.alive) this.shoot.delete(e); if (!n) return; sx /= n; sz /= n;
    this.hiddenT = this.seenT > 1 ? this.hiddenT + .4 : 0; try { P.reload = !!this.G.weapons.hud().reloading; } catch { P.reload = false; } if (!p.alive || !this.known) return;
    // SNEAK: one (two when there are five) tiptoes round to the side while the rest keep Pip busy
    if (n >= 2 && fl < (n >= 5 ? 2 : 1) && this.flankT <= 0 && this.seenT < 8) {
      let best = null, bs = -1e9; for (const e of L) if (e.alive && e.alerted && !e.role && !e.down && e.reactT <= 0 && !this.shoot.has(e) && e.st !== 'peek') { const d = dist(e.pos.x, e.pos.z, this.kx, this.kz), s = -Math.abs(d - 15) - e.dmgT * .5 + R() * 4 + (e.hp > TUNE.hp * .5 ? 4 : 0); if (s > bs) { bs = s; best = e; } }
      if (best && best.startFlank(sx, sz)) { this.flankT = rr(6, 9.5); this.bark(best, 'flank', 1.6); } else this.flankT = 1.2;
    }
    // CREEP CLOSER: Pip is reloading or hiding -> the nearest cheeky one bounds forward
    const weak = P.reload || this.hiddenT > 4.5; if (weak && this.pushT <= 0 && pu < 1 + (n >= 4)) { let best = null, bs = 1e9; for (const e of L) if (e.alive && e.alerted && !e.role && !e.down && e.reactT <= 0 && e.hp > TUNE.hp * .4 && e.suppress < 1.2) { const d = dist(e.pos.x, e.pos.z, this.kx, this.kz); if (d > 6 && d < bs) { bs = d; best = e; } } if (best && best.startPush()) this.pushT = rr(3, 5.5); else this.pushT = 1; }
  }
  // Score covers for e. mode: 'hold' | 'flank' | 'push' | 'retreat'. Cheap filter first, then sight tests on the best few.
  pick(e, mode, o = {}) {
    const nav = this.nav, P = this.player, kx = this.kx, kz = this.kz, T = this.top; T.length = 0; const ed = dist(e.pos.x, e.pos.z, kx, kz);
    for (const c of this.covers) {
      if (c.owner && c.owner !== e) continue; const d = dist(c.x, c.z, e.pos.x, e.pos.z); if (d > (mode === 'flank' ? 38 : 24)) continue; const pd = dist(c.x, c.z, kx, kz); if (pd < (mode === 'push' ? 4.5 : 6) || pd > 34) continue;
      const tx = (kx - c.x) / pd, tz = (kz - c.z) / pd, face = c.nx * tx + c.nz * tz; if (face < (c.side ? .28 : .45)) continue; let s = face * 3 - d * .22 - Math.abs(pd - (mode === 'push' ? clamp(ed * .6, 6, 11) : mode === 'retreat' ? 19 : 13.5)) * .24 - c.hot * 2.5 + R() * 1.3 + (c === e.cover ? (o.leave ? -9 : 1.5) : 0);
      if (mode === 'push') { if (pd > ed - 2) continue; } else if (mode === 'retreat') { if (pd < ed - 1) continue; s -= d * .25; }
      if (mode === 'flank') { const ax = o.sx - kx, az = o.sz - kz, al = Math.hypot(ax, az) || 1, cs = (-tx * ax - tz * az) / al; if (cs > .42) continue; s += (.42 - cs) * 5 + d * .16; }
      for (const q of this.list) if (q !== e && q.alive) { const qd = Math.min(dist(q.pos.x, q.pos.z, c.x, c.z), q.cover && q.cover !== c ? dist(q.cover.x, q.cover.z, c.x, c.z) : 99); if (qd < 3.2) s -= (3.2 - qd) * 2.2; }
      c.score = s; T.push(c);
    }
    T.sort((a, b) => b.score - a.score); let best = null, bs = -1e9; const ey = P.eye, n = Math.min(T.length, 12);
    for (let i = 0; i < n; i++) { const c = T[i]; if (nav.los(kx, ey, kz, c.x, c.low ? .62 : 1.0, c.z) || (!c.low && nav.los(kx, ey, kz, c.x, .5, c.z))) continue; let s = c.score; if (nav.los(c.px, EYE + c.lift, c.pz, kx, 1.2, kz)) s += 4; else s -= mode === 'flank' ? 1 : 3; if (s > bs) { bs = s; best = c; } }
    return best;
  }
}
// top of the low box a cover spot belongs to
function topOf(G, c) { const x = c.x + c.nx * .75, z = c.z + c.nz * .75; let t = 1.05; for (const b of G.physics.near(x, z)) if (b.y - b.hy < .3 && b.y + b.hy < 1.6 && G.physics.overlap(b, x, z, .1)) t = b.y + b.hy; return t; }

export class Enemy {
  constructor(D, body, anim) {
    this.D = D; this.G = D.G; this.nav = D.nav; this.body = body; this.anim = anim; this.pos = V(); this.vel = V(); this.want = V(); this.inp = { pos: this.pos, vel: this.vel, yaw: 0, lookYaw: 0, lookPitch: 0, mood: 'grump', crouch: 0, lean: 0, lift: 0, wind: 0, air: 0, focus: false };
    this.path = []; this.goal = null; this.gen = 0; this.danger = 0; this.req = { out: [], cb: (p, len) => this.onPath(p, len), danger: 0 }; this.free = true; this.alive = false; this.stats = {}; this.eye = anim.eye; this.hand = anim.hand; this.bn = 0; this.friend = null; this.leapA = V(); this.leapB = V(); anim.onStep = v => this.G.events.emit('enemy:step', { pos: this.pos, enemy: this, speed: v });
  }
  get aimY() { return this.pos.y + this.inp.lift + this.inp.air + .62 * this.anim.squashY; } // middle of the body, for aim help
  init(o) {
    this.kind = o.kind ?? this.D.nextKind(); this.way = o.way ?? (R() * colourways(this.kind) | 0); this.body.setKind(this.kind); this.color = dress(this.body.U, this.kind, this.way); this.bn = 0;
    Object.assign(this, { free: false, alive: true, friend: null, hp: TUNE.hp, squad: o.squad, mode: o.mode || 'guard', route: o.path || null, ri: 0, st: o.mode || 'guard', role: null, alerted: false, sees: false, seeAcc: 0, seeT: R() * .15, reactT: 0, aimT: 0, first: true, balls: TUNE.balls, scoopT: -1, cover: null, hideT: 0, peekT: 0, thinkT: R() * .4, suppress: 0, dmgT: 0, down: 0, stag: 0, tokT: rr(0, .6), pathOk: false, wait: rr(.5, 2.5), stuck: 0, stuckN: 0, prog: 0, px: 0, pz: 0, noPeek: 0, coverT: 0, bursts: 0, exposed: 0, hear: 0, hearYaw: 0, speedT: 0, yawT: 0, age: 0, strafe: R() < .5 ? 1 : -1, strafeT: 0, lookOff: 0, scan: R() * 9, charge: 0, searchT: 0, moveT: 0, goal: null, fidT: rr(1, 5), tauntT: 0, warned: -9, windOn: false, leapT: -1, flash: 0, hitAcc: 0, hitAt: 0, roleT: 0, sawAt: -1, chkT: 0, shotOk: false });
    let x = o.pos.x ?? o.pos[0], z = o.pos.z ?? o.pos[2]; const n = this.nav.near(x, z); if (n >= 0 && !this.nav.ok(x, z)) { x = this.nav.cx(n % this.nav.w); z = this.nav.cz((n / this.nav.w) | 0); } this.pos.set(x, 0, z); this.vel.set(0, 0, 0); this.yaw = this.yawT = o.yaw || 0; this.home = { x, z, yaw: this.yaw }; this.cancelPath();
    Object.assign(this.inp, { yaw: this.yaw, lookYaw: this.yaw, lookPitch: 0, mood: 'grump', crouch: 0, lean: 0, lift: 0, wind: 0, air: 0, focus: false }); this.anim.reset(this.pos, this.yaw, this.kind); this.stats = { cover: 0, move: 0, open: 0, shots: 0, hits: 0, stuck: 0, leaps: 0, flank: 0, flankOk: 0, t: 0 };
    if (o.mode === 'alert') this.alertAt(this.D.player.x, this.D.player.z, rr(.1, .7), true);
  }
  alert(pos) { if (this.alive) this.alertAt(pos.x, pos.z, rr(.3, .7)); }
  alertAt(x, z, delay = .4, quiet = false) {
    if (this.alerted || !this.alive) return; this.alerted = true; this.st = 'react'; this.reactT = Math.max(delay, .62); this.goal = null; this.D.known || this.D.spotted(x, z); if (!quiet) this.D.bark(this, 'spot', 1.2); this.startleT = quiet ? delay : 0.001; this.cancelPath();
    for (const e of this.D.list) if (e !== this && e.alive && !e.alerted && dist(e.pos.x, e.pos.z, this.pos.x, this.pos.z) < 26) e.alertAt(x, z, Math.min(1.1, delay + rr(.15, .5)), true);
  }

  // ------------------------------------------------ paint
  blot(point, size, dir) { // stick a wet patch to the skin where the ball landed (rest-pose space, so it moves with the body)
    const U = this.body.U, i = this.bn++ % BLOTS, p = t1.copy(point); if (dir) p.addScaledVector(dir, .05); p.applyMatrix4(this.body.inverse); if (this.part === 'limb' || p.length() > 1.6) p.set(rr(-.2, .2), rr(.35, .7), -.28); else { p.x = clamp(p.x, -.34, .34); p.y = clamp(p.y, .18, 1.0); } const b = U.uBlot.value[i]; b.set(p.x, p.y, p.z, .02); (this.grow ||= new Float32Array(BLOTS))[i] = size; U.uBlotC.value[i].copy(PAINT[this.paintI = ((this.paintI ?? (R() * 6 | 0)) + 1 + (R() * 4 | 0)) % PAINT.length]);
  }
  damage(amount, i = {}) {
    if (!this.alive) return false; this.hp -= amount; const dir = i.dir || t2.set(-Math.sin(this.yaw), 0, -Math.cos(this.yaw)).negate(), k = clamp(amount / 38, .45, 1.6) * (i.force > 1 ? Math.min(1.4, i.force) : 1); this.dmgT = 3; this.part = i.part || 'torso'; if (i.point) this.hitP = (this.hitP || V()).copy(i.point); this.hitAcc = this.hitAcc * Math.exp(-(this.age - this.hitAt) * 4) + amount; this.hitAt = this.age; this.flash = 1;
    if (this.hp <= 0) { this.transform(i, dir); return true; }
    this.blot(i.point || t2.set(this.pos.x, .6, this.pos.z), clamp(.10 + amount * .0018, .11, .21), dir); this.suppress = Math.min(3, this.suppress + .8);
    if (this.charge > TUNE.brave && this.hitAcc < 45 && this.part !== 'head') { this.suppress = Math.min(this.suppress, 1.5); this.D.bark(this, 'hurt', 1.2); return false; } // nearly wound up: one light body splat does not spoil the throw
    this.dropGoo(); this.D.release(this, rr(.6, 1.2)); this.aimT = 0; this.scoopT = -1;
    const heavy = this.hitAcc > 60, head = this.part === 'head'; if (!this.down) { if (heavy && head) { this.down = 1.35; this.stag = 1.35; this.anim.play('dizzy'); this.stats.dizzy = (this.stats.dizzy || 0) + 1; } else { this.anim.play(head ? 'flinchH' : 'flinchT', { fade: .03 }); this.stag = Math.max(this.stag, heavy ? .6 : .34); } } this.vel.x += dir.x * (heavy ? 2.4 : 1.1) * k; this.vel.z += dir.z * (heavy ? 2.4 : 1.1) * k;
    if (!this.alerted) this.alertAt(this.pos.x - dir.x * 18, this.pos.z - dir.z * 18, .3); if (!this.D.known) this.D.spotted(this.pos.x - dir.x * 14, this.pos.z - dir.z * 14); this.D.bark(this, 'hurt', 1.2);
    if (this.st === 'peek' || this.st === 'out') this.duck(rr(1.1, 2)); else if (this.st === 'open') this.thinkT = 0; else if (this.st === 'move' && this.role === 'push' && this.hp < TUNE.hp * .5) { this.role = null; this.retreat(); } return false;
  }
  transform(i, dir) { // grey Gloom -> bright Glow. It stops counting as an enemy this very moment.
    this.alive = false; this.D.release(this); this.leaveCover(); this.role = null; this.goal = null; this.cancelPath(); this.req.dead = !!this.req.live; this.inp.wind = 0; this.windOn = false; startFriend(this, i, dir);
    this.G.events.emit('enemy:death', { enemy: this, pos: this.pos, color: this.color }); for (const e of this.D.list) if (e.alive && dist(e.pos.x, e.pos.z, this.pos.x, this.pos.z) < 14) { this.D.bark(e, 'mandown', 2); e.suppress = Math.min(3, e.suppress + .5); if (!e.down && e.charge <= 0) e.anim.play('gasp'); break; }
  }

  // ------------------------------------------------ orders
  // Paths arrive frames later. Every order bumps `gen`; an answer to an older order is dropped, or asked again if there is a newer goal.
  go(x, z, speed, danger = 0) { if (this.free) return; this.goal = this.goal || V(); this.goal.set(x, 0, z); this.speedT = speed; this.danger = danger; this.cancelPath(); if (this.req.live) this.req.dead = false; else this.ask(); }
  cancelPath() { this.gen++; this.pathOk = false; this.path.length = 0; this.pathI = 0; }
  ask() { const r = this.req, g = this.goal; r.gen = this.gen; r.dead = false; r.x0 = this.pos.x; r.z0 = this.pos.z; r.x1 = g.x; r.z1 = g.z; r.danger = this.danger; this.nav.request(r); }
  onPath(p, len) {
    if (this.free || !this.goal) return; if (this.req.gen !== this.gen) { this.ask(); return; }
    if (!p) { this.goal = null; if (this.friend) return; if (this.st === 'move') { this.leaveCover(); this.role = null; this.open(); } else if (this.route) { this.ri = (this.ri + 1) % this.route.length; this.wait = 1; } return; }
    for (let i = 0; i < p.length; i++) this.path.push(p[i]); this.pathOk = true; this.pathLen = len; this.prog = 0; this.px = this.pos.x; this.pz = this.pos.z; if (this.st === 'move') this.moveT = 0;
  }
  claim(c) { this.leaveCover(); if (!this.alive) return; this.cover = c; c.owner = this; } leaveCover() { if (this.cover) { if (this.cover.owner === this) this.cover.owner = null; this.cover.hot = 1; this.cover = null; } }
  toCover(c, speed, danger) { this.claim(c); this.st = 'move'; this.go(c.x, c.z, speed, danger); this.D.release(this); this.dropGoo(); }
  seekCover(mode = 'hold', o) { const c = this.D.pick(this, mode, o); if (!c) return false; if (c === this.cover && this.st === 'cover') return true; this.toCover(c, TUNE.run, mode === 'retreat' ? 3 : 1.2); if (mode === 'hold') this.D.bark(this, 'cover', 3); return true; }
  startFlank(sx, sz) { const c = this.D.pick(this, 'flank', { sx, sz }); if (!c) return false; this.role = 'flank'; this.roleT = 0; this.stats.flank++; this.flankFrom = { x: sx, z: sz }; this.toCover(c, TUNE.run, 5.5); return true; }
  startPush() { const c = this.D.pick(this, 'push'); if (!c) return false; this.role = 'push'; this.roleT = 0; this.toCover(c, TUNE.creep + .6, .6); return true; }
  retreat() { if (!this.seekCover('retreat')) this.seekCover('hold', { leave: true }) || this.open(); }
  open() { this.st = 'open'; this.thinkT = rr(.8, 1.6); this.strafeT = 0; this.goal = null; this.cancelPath(); }
  duck(t) { this.st = 'cover'; this.hideT = t; this.dropGoo(); this.aimT = 0; this.D.release(this); }
  dropGoo() { this.charge = 0; this.windOn = false; }

  // ------------------------------------------------ senses
  sense(dt) {
    const D = this.D, p = this.G.player, P = D.player; this.seeT -= dt; if (this.seeT > 0) return; const step = .13; this.seeT = step + R() * .03; this.sees = false; if (!p.alive) return; const e = this.eye, dx = P.x - e.x, dz = P.z - e.z, d = Math.hypot(dx, dz), a = Math.abs(wrap(Math.atan2(-dx, -dz) - this.inp.lookYaw)), far = this.alerted ? 70 : 30, cone = this.alerted ? 1.75 : d < 4 ? 1.5 : .95;
    if (d < far && a < cone && (this.nav.los(e.x, e.y, e.z, P.x, P.eye - .08, P.z) || this.nav.los(e.x, e.y, e.z, P.x, P.eye - .62, P.z))) { if (this.alerted) { this.sees = true; if (this.sawAt < 0) this.sawAt = this.age; D.spotted(P.x, P.z); } else { this.seeAcc += step / lerp(.45, 1.9, clamp((d - 5) / 25, 0, 1)) * (p.crouch > .5 ? .55 : 1) * (a > .6 ? .5 : 1); if (this.seeAcc > .35) { this.hear = Math.max(this.hear, .5); this.hearYaw = Math.atan2(-dx, -dz); } if (this.seeAcc >= 1) { D.spotted(P.x, P.z); this.alertAt(P.x, P.z, rr(...TUNE.react)); } } } else this.seeAcc = Math.max(0, this.seeAcc - step * .4);
  }
  clearShot() { const P = this.D.player, m = this.hand; return this.nav.los(m.x, Math.max(m.y, .7), m.z, P.x, P.eye - .35, P.z); }

  // ------------------------------------------------ think
  update(dt) {
    this.age += dt; this.stats.t += dt; const D = this.D, I = this.inp, P = D.player; if (this.leapT >= 0) { this.leaping(dt); return; }
    this.tokT -= dt; this.tauntT -= dt; this.dmgT = Math.max(0, this.dmgT - dt); this.suppress = Math.max(0, this.suppress - dt * .55); this.coverT += dt; this.moveT += dt; if (this.role) this.roleT += dt; if (this.cover) this.cover.hot = Math.max(0, this.cover.hot - dt * .1);
    if (this.startleT > 0 && (this.startleT -= dt) <= 0 && !this.down) { this.anim.play('startle', { fade: .04 }); this.reactT = Math.max(this.reactT, .62); }
    this.sense(dt); let crouch = 0, lean = 0, lift = 0, sp = 0, mood = 'grump', focus = false; this.want.set(0, 0, 0); let look = this.yaw, faceT = this.yawT, turn = 7;
    const kd = dist(this.pos.x, this.pos.z, D.kx, D.kz), ky = Math.atan2(-(D.kx - this.pos.x), -(D.kz - this.pos.z)), fresh = D.seenT < 3; if (this.scoopT >= 0 && (this.scoopT -= dt) < 0) { this.scoopT = -1; this.balls = TUNE.balls; }
    switch (this.st) {
      case 'guard': case 'patrol': {
        this.scan += dt; const turnTo = this.hear > 0 ? this.hearYaw : null; this.hear = Math.max(0, this.hear - dt); look = turnTo ?? this.yaw + Math.sin(this.scan * .42) * .8 + Math.sin(this.scan * 1.1) * .2; const standing = !(this.st === 'patrol' && this.wait <= 0);
        if (this.st === 'patrol' && this.route && turnTo === null) { if (this.wait > 0) this.wait -= dt; else { if (!this.goal || (!this.pathOk && !this.req.live)) { const q = this.route[this.ri]; this.go(q[0], q[1], TUNE.walk); } if (this.follow(dt, .3)) { this.ri = (this.ri + 1) % this.route.length; this.wait = rr(1.6, 3.6); this.goal = null; this.cancelPath(); } sp = TUNE.walk; if (this.pathOk && this.stuckCheck(dt)) break; if (this.want.lengthSq() > .01) faceT = Math.atan2(-this.want.x, -this.want.z); turn = 3.6; look = faceT + Math.sin(this.scan * .9) * .5; } }
        else if (turnTo !== null) { faceT = turnTo; turn = 4; mood = 'scared'; focus = true; } else { this.wait -= dt; if (this.wait < 0) { this.wait = rr(3, 6.5); this.lookOff = rr(-.9, .9); } faceT = this.home.yaw + this.lookOff; turn = 2; }
        if (standing && turnTo === null && (this.fidT -= dt) < 0 && !this.anim.playing()) { this.fidT = rr(2.5, 6) + this.anim.play(any(FIDGETS)); } break;
      }
      case 'react': this.reactT -= dt; faceT = ky; turn = 9; look = ky; focus = true; mood = this.reactT > .25 ? 'scared' : 'mad'; if (this.reactT <= 0) this.firstMove(kd); break;
      case 'move': {
        const c = this.cover; this.stats.move += dt; sp = this.role === 'push' ? TUNE.creep + .5 : TUNE.run; mood = this.role ? 'sly' : 'mad'; if (this.role === 'push') crouch = .3; if (this.role === 'flank' && !this.sees && kd < 11) { sp = TUNE.creep + .6; crouch = .35; }
        const done = this.pathOk && this.follow(dt, .22); if (this.want.lengthSq() > .01) faceT = Math.atan2(-this.want.x, -this.want.z); turn = 11; look = fresh ? ky : faceT; focus = fresh; if (!this.pathOk) { sp = 0; faceT = fresh ? ky : faceT; if (this.moveT > 1.5 && !this.req.live) { this.role = null; this.open(); } }
        if (this.role === 'flank') { // got round to the side with a clear view: throw from here instead of finishing the walk
          const ax = this.flankFrom.x - P.x, az = this.flankFrom.z - P.z, bx = this.pos.x - P.x, bz = this.pos.z - P.z, cs = (ax * bx + az * bz) / ((Math.hypot(ax, az) * Math.hypot(bx, bz)) || 1); if (this.sees && cs < .5 && kd < 17) { this.stats.flankOk++; this.role = 'ambush'; this.roleT = 0; this.open(); break; } if (this.sees && this.hp < TUNE.hp * .6 && this.dmgT > 2.5) { this.role = null; this.retreat(); break; } if (this.roleT > 16) this.role = null;
        }
        if (this.pathOk && this.stuckCheck(dt)) break; if (done) { if (c) { if (this.role === 'flank') this.stats.flankOk++; this.role = null; this.st = 'cover'; this.hideT = rr(.2, .6); this.coverT = 0; this.bursts = 0; this.noPeek = 0; this.exposed = 0; } else { this.role = null; this.st = 'search'; this.searchT = rr(1.6, 3); } }
        else if (c && this.sees && this.role !== 'push' && (kd < 4.5 || (this.role !== 'flank' && kd < 20 && this.tokT < 0 && this.moveT > .5 && D.shoot.size < (D.alertN >= 5 ? TUNE.many : TUNE.throwers) && R() < dt * .9))) { this.role = null; this.open(); } break;
      }
      case 'cover': { // tucked in behind it, giggling
        const c = this.cover; if (!c) { this.open(); break; } this.stats.cover += dt; c.hot = Math.max(0, c.hot - dt); this.settle(c.x, c.z, 1.9); sp = 1; crouch = c.low ? 1 : this.suppress > .8 ? .8 : .35; faceT = fresh ? ky : Math.atan2(-c.nx, -c.nz); look = ky; mood = this.suppress > 1 ? 'scared' : 'sly'; focus = true; this.hideT -= dt;
        if (this.balls <= 0 && this.scoopT < 0) this.scoop(); if (this.scoopT >= 0) this.hideT = Math.max(this.hideT, .2); else if (this.hideT > .9 && this.tauntT < 0 && !this.anim.playing() && this.suppress < 1) { this.anim.play('giggle'); this.tauntT = rr(4, 8); }
        if (this.sees && !this.coverHolds(c)) this.exposed += dt; else this.exposed = Math.max(0, this.exposed - dt * 2); if (this.exposed > .45) { this.exposed = 0; this.flanked(kd); break; } // spotted in its hiding place
        if (this.suppress > 2.2 && this.coverT > 3 && R() < dt * .5) { this.suppress = 1; if (this.seekCover('hold', { leave: true })) break; }
        if (this.hideT <= 0) this.decide(kd, c); break;
      }
      case 'out': case 'peek': {
        const c = this.cover; if (!c) { this.open(); break; } this.stats.cover += dt; this.peekT += dt; lean = this.st === 'out' || this.charge < .05 ? c.side * .9 : c.side * .35; lift = c.lift; mood = 'sly'; faceT = ky; turn = 11; look = ky; focus = true; sp = 1; this.settle(c.px, c.pz, 2.3); const ready = dist(this.pos.x, this.pos.z, c.px, c.pz) < .24;
        if (this.st === 'out') { if (ready && this.peekT > .34) { this.st = 'peek'; this.peekT = 0; } else if (this.peekT > 1.6) this.duck(.5); break; }
        if (this.suppress > 1.7) { this.duck(rr(1.2, 2.2)); break; } if (this.anim.playing('raspberry') || this.anim.playing('wiggle')) break; const r = this.throwLogic(dt, 1, kd);
        if (r === 'done') { this.bursts++; this.noPeek = 0; if (this.tauntT < 0 && R() < .45 && this.suppress < .5) { this.tauntT = rr(5, 10); D.bark(this, 'taunt', 1.5); this.anim.play(c.low ? 'raspberry' : any(['raspberry', 'wiggle'])); this.aimT = -1.2; } else if (R() < .35 && this.balls > 0 && this.suppress < .5 && this.peekT < 3.5) this.aimT = -rr(.4, .9); else this.wantDuck = .4; }
        if (this.wantDuck > 0 && (this.wantDuck -= dt) <= 0) { this.duck(rr(.8, 1.8)); break; } if (r === 'blind' && this.peekT > 1.4) { this.noPeek++; this.duck(rr(.3, .8)); } else if (this.peekT > 5.5) this.duck(rr(.5, 1.2)); break;
      }
      case 'open': { // no hiding place, or right in Pip's face: hop about, throw, taunt
        this.stats.open += dt; mood = 'mad'; faceT = ky; turn = 9; look = ky; focus = true; this.thinkT -= dt; this.strafeT -= dt; if (this.strafeT <= 0) { this.strafeT = rr(.7, 1.5); this.strafe = -this.strafe; } if (this.balls <= 0 && this.scoopT < 0) this.scoop();
        const s = this.strafe, fw = kd < 5 ? -.9 : kd > 13 ? .55 : 0, wx = -Math.cos(ky) * s * .8 - Math.sin(ky) * fw, wz = Math.sin(ky) * s * .8 - Math.cos(ky) * fw, act = this.charge > 0 || this.anim.playing(); if (act) sp = 0; else if (this.nav.ok(this.pos.x + wx * .8, this.pos.z + wz * .8)) { this.want.set(wx, 0, wz).normalize(); sp = 2.1; } else { this.strafe = -s; this.strafeT = rr(.6, 1.1); }
        const r = this.throwLogic(dt, .85, kd); if (r === 'done' && this.tauntT < 0 && R() < .5) { this.tauntT = rr(5, 9); D.bark(this, 'taunt', 1.5); this.tauntQ = .62; } if (this.tauntQ > 0 && (this.tauntQ -= dt) <= 0 && this.stag <= 0) this.anim.play(any(['wiggle', 'raspberry', 'dare']));
        if (this.role === 'ambush' && this.roleT > 6) this.role = null; if (this.thinkT <= 0 && this.charge <= 0 && !this.anim.playing()) { this.thinkT = rr(1, 1.8); if (!this.sees && D.seenT > 2.5) { this.role = null; if (!this.seekCover('hold')) this.search(); } else if (this.role !== 'ambush' || this.dmgT > 2) { this.role = null; this.seekCover(this.hp < TUNE.hp * .5 ? 'retreat' : 'hold', { leave: true }); } } break;
      }
      case 'search': { this.stats.open += dt; this.searchT -= dt; mood = 'grump'; this.scan += dt; look = this.yaw + Math.sin(this.scan * 1.4) * 1.0; sp = 2; if (this.sees) { this.open(); this.thinkT = .2; break; } if (this.goal && (this.pathOk || this.req.live)) { if (this.pathOk && this.follow(dt, .4)) { this.goal = null; this.cancelPath(); this.searchT = rr(1.2, 2.6); } if (this.pathOk) this.stuckCheck(dt); if (this.want.lengthSq() > .01) faceT = Math.atan2(-this.want.x, -this.want.z); } else if (this.searchT <= 0) this.search(); else faceT = this.yaw + Math.sin(this.scan * .8) * .4; break; }
    }
    if (this.stag > 0) { this.stag -= dt; this.want.multiplyScalar(0); lean = 0; this.dropGoo(); } if (this.down > 0) { this.down -= dt; mood = 'scared'; crouch = 0; if (this.st === 'peek' || this.st === 'out' || lift) lift = 0; if (this.down <= 0) { this.stag = 0; if (this.st !== 'move') this.hp < TUNE.hp * .5 ? this.retreat() : this.seekCover('hold') || this.open(); } }
    // ---- steering
    let wx = this.want.x * sp, wz = this.want.z * sp; for (const e of D.list) if (e !== this && !e.free) { const dx = this.pos.x - e.pos.x, dz = this.pos.z - e.pos.z, d = Math.hypot(dx, dz), near = e.alive ? 1.2 : .8; if (d < near && d > 1e-3) { const f = (near - d) * 2.6; wx += dx / d * f + (sp > .5 ? -dz / d * f * .6 : 0); wz += dz / d * f + (sp > .5 ? dx / d * f * .6 : 0); if (e.alive && d < .7) { const q = (.7 - d) * .5; this.pos.x += dx / d * q; this.pos.z += dz / d * q; } } } { const dx = this.pos.x - P.x, dz = this.pos.z - P.z, d = Math.hypot(dx, dz); if (d < 1 && d > 1e-3) { wx += dx / d * (1 - d) * 5; wz += dz / d * (1 - d) * 5; } }
    this.moveBody(wx, wz, this.stag > 0 ? 3.4 : 9, dt); this.yawT = faceT; const dy = wrap(faceT - this.yaw), mx = turn * dt; this.yaw = wrap(this.yaw + clamp(dy * (1 - Math.exp(-turn * 1.6 * dt)), -mx, mx));
    I.yaw = this.yaw; I.lookYaw = look; I.lookPitch = this.alerted ? Math.atan2((this.sees ? P.eye : 1.4) - this.eye.y, Math.max(1.5, kd)) : Math.sin(this.scan * .7) * .12; I.mood = this.charge > 0 ? 'mad' : mood; I.crouch = damp(I.crouch, crouch, 11, dt); I.lean = damp(I.lean, lean, 10, dt); I.lift = damp(I.lift, lift, lift ? 9 : 13, dt); if (I.lift < .01) I.lift = 0; I.wind = this.windOn ? this.charge : Math.max(0, I.wind - dt * 9); I.focus = focus; this.paint(dt);
  }
  moveBody(wx, wz, k, dt) {
    const dead = Math.hypot(wx, wz) < .12; this.vel.x = damp(this.vel.x, dead ? 0 : wx, k, dt); this.vel.z = damp(this.vel.z, dead ? 0 : wz, k, dt); if (dead && this.vel.lengthSq() < .004) this.vel.set(0, 0, 0); const ox = this.pos.x, oz = this.pos.z; this.pos.x += this.vel.x * dt; this.pos.z += this.vel.z * dt; if (collide(this.G.physics, this.pos, .33)) { this.vel.x = (this.pos.x - ox) / dt; this.vel.z = (this.pos.z - oz) / dt; this.vel.clampLength(0, 5); }
    // squeezed somewhere no path starts from: hop straight back to open floor
    const n = this.nav, c = n.cell(this.pos.x, this.pos.z); if (c < 0 || n.clear[c] < .08) { this.lost = (this.lost || 0) + dt; if (this.lost > .7) { this.lost = 0; const q = n.near(this.pos.x, this.pos.z); if (q >= 0) this.leap(n.cx(q % n.w), n.cz(q / n.w | 0)); } } else this.lost = 0;
  }
  paint(dt) { const U = this.body.U, b = U.uBlot.value; if (this.flash > 0) this.flash = Math.max(0, this.flash - dt * 7); U.uFlash.value = this.flash * .35; if (this.grow) for (let i = 0; i < BLOTS; i++) if (b[i].w > 0 && b[i].w < this.grow[i]) b[i].w += (this.grow[i] - b[i].w) * (1 - Math.exp(-16 * dt)); }
  // a comedy leap over whatever is in the way
  leap(x, z) { this.leapA.copy(this.pos); this.leapB.set(x, 0, z); this.leapT = 0; this.leapD = clamp(dist(x, z, this.pos.x, this.pos.z) * .16 + .4, .45, .8); this.stats.leaps++; this.dropGoo(); this.D.release(this); }
  leaping(dt) { const I = this.inp, t = this.leapT = Math.min(1, this.leapT + dt / this.leapD); this.pos.lerpVectors(this.leapA, this.leapB, t); I.air = Math.sin(t * Math.PI) * 1.15; this.vel.set(0, 0, 0); this.yaw += clamp(wrap(Math.atan2(-(this.leapB.x - this.leapA.x), -(this.leapB.z - this.leapA.z)) - this.yaw), -8 * dt, 8 * dt); I.yaw = this.yaw; I.lookYaw = this.yaw; I.mood = this.friend ? 'joy' : 'scared'; I.wind = I.lift = I.lean = I.crouch = 0; this.paint(dt); if (t >= 1) { I.air = 0; this.leapT = -1; this.anim.v[C.sq] -= 4; if (this.goal) { const g = this.goal; this.go(g.x, g.z, this.speedT, this.danger); } } }
  firstMove(kd) { if (kd < 7 && this.sees) { this.open(); return; } if (!this.seekCover('hold')) this.open(); }
  coverHolds(c) { const P = this.D.player; return !this.nav.los(P.x, P.eye, P.z, this.pos.x, c.low ? LOW + .06 : .8, this.pos.z); }
  flanked(kd) { this.D.bark(this, 'hurt', 2); this.anim.play('startle', { fade: .04 }); this.leaveCover(); if (kd < 9 || R() < .35) { this.open(); this.thinkT = rr(.9, 1.5); } else if (!this.seekCover('hold', { leave: true })) this.open(); }
  decide(kd, c) {
    const D = this.D; if (this.noPeek >= 2 || (this.coverT > 9 && this.bursts >= 3 && R() < .5) || (kd > 27 && D.known)) { this.noPeek = 0; this.coverT = 0; this.bursts = 0; if (D.seenT > 7 && R() < .5) { this.leaveCover(); this.search(); return; } if (this.seekCover(kd > 20 || D.seenT > 4 ? 'push' : 'hold', { leave: true })) return; if (D.seenT > 4) { this.leaveCover(); this.search(); return; } }
    if (!D.token(this)) { this.hideT = rr(.3, .8); return; } this.st = 'out'; this.peekT = 0; this.aimT = 0; this.wantDuck = 0; this.dropGoo(); this.anim.v[C.sq] -= c.low ? 3 : 1; this.first = this.first || D.seenT > 5;
  }
  search() { const D = this.D; this.st = 'search'; if (D.seenT > 9) D.bark(this, 'lost', 6); for (let k = 0; k < 8; k++) { const a = R() * 6.28, r = rr(1, 3 + Math.min(9, D.seenT * .6)), x = D.kx + Math.cos(a) * r, z = D.kz + Math.sin(a) * r; if (this.nav.ok(x, z)) { this.go(x, z, 2.2, .3); return; } } this.searchT = .5; }
  settle(x, z, sp) { const dx = x - this.pos.x, dz = z - this.pos.z, d = Math.hypot(dx, dz); if (d < .05) return; const v = Math.min(sp, d * 7); this.want.set(dx / d * v, 0, dz / d * v); } // want is in m/s here (callers set sp = 1)
  follow(dt, eps) { // steer along the string-pulled path. true when arrived
    const p = this.path; let i = this.pathI || 0; const n = p.length; if (!this.pathOk) return false; if (i >= n) return true; const last = i + 2 >= n, x = p[i], z = p[i + 1], dx = x - this.pos.x, dz = z - this.pos.z, d = Math.hypot(dx, dz) || 1e-6; if (d < (last ? eps : .45) || (!last && d < 1.6 && this.nav.line(this.pos.x, this.pos.z, p[i + 2], p[i + 3]))) { this.pathI = i + 2; if (last) return true; return this.follow(dt, eps); } this.want.set(dx / d, 0, dz / d); if (last && d < 1) this.want.multiplyScalar(clamp(d * 1.3, .35, 1)); return false;
  }
  stuckCheck(dt) { // no progress: ask for a new path, then simply leap to the next corner
    this.prog += dt; if (this.prog < .8) return false; const m = dist(this.pos.x, this.pos.z, this.px, this.pz); this.prog = 0; this.px = this.pos.x; this.pz = this.pos.z; if (m > .22 || this.stag > 0) { this.stuck = 0; return false; } this.stats.stuck++; if (++this.stuck < 2 && this.goal) { const g = this.goal; this.go(g.x, g.z, this.speedT, this.danger); return true; }
    this.stuck = 0; const i = this.pathI, p = this.path; if (i < p.length && dist(p[i], p[i + 1], this.pos.x, this.pos.z) < 5) { this.leap(p[i], p[i + 1]); return true; } if (this.friend) { this.goal = null; this.cancelPath(); return true; } this.leaveCover(); this.role = null; this.open(); return true;
  }
  scoop() { this.scoopT = 1.35; this.D.bark(this, 'reload', 1.5); this.dropGoo(); this.D.release(this); if (!this.down) this.anim.play('scoop'); }

  // wind up (always visible) -> toss. scale lowers accuracy. returns 'done' | 'blind' | 'busy'
  throwLogic(dt, scale, kd) {
    const D = this.D; if (this.scoopT >= 0 || this.stag > .02 || !this.G.player.alive) { this.dropGoo(); return 'busy'; } if (this.balls <= 0) { this.scoop(); return 'busy'; }
    this.aimT += dt; const facing = Math.abs(wrap(Math.atan2(-(D.player.x - this.pos.x), -(D.player.z - this.pos.z)) - this.yaw)) < .3; if (!this.sees && this.charge > .5) { /* committed: finish the throw at the last known place */ } else if (!this.sees || this.aimT < 0 || !facing || (this.anim.playing() && !this.anim.playing('toss'))) { this.charge = Math.max(0, this.charge - dt * 3); if (!this.charge) this.windOn = false; return this.sees ? 'busy' : 'blind'; }
    if ((this.chkT -= dt) <= 0) { this.chkT = .12; this.shotOk = this.clearShot(); } if (!this.shotOk && this.charge < .5) { this.dropGoo(); return 'blind'; } if (!D.token(this)) { this.dropGoo(); return 'busy'; }
    const seen = D.onScreen(this); if (this.charge === 0) { if (!seen) { this.warned = this.age; D.bark(this, 'giggle', 1); } this.windT = TUNE.windup * (this.first ? 1.25 : 1) * (seen ? 1 : 1.7); this.windOn = true; this.G.events.emit('enemy:windup', { enemy: this, pos: this.hand, dur: this.windT }); }
    this.charge += dt / this.windT; if (this.charge < 1) return 'busy'; if (!seen && this.age - this.warned < .9) { this.charge = .999; if (this.warned < this.age - 3) { this.warned = this.age; D.bark(this, 'giggle', 1); } return 'busy'; } if (!seen && this.age - this.warned > 4) { this.warned = this.age; D.bark(this, 'giggle', 1); this.charge = .999; return 'busy'; }
    this.toss(scale, kd); this.dropGoo(); this.inp.wind = 0; this.anim.play('toss', { fade: .02 }); this.first = false; this.aimT = -rr(.7, 1.2); D.release(this); return 'done';
  }
  toss(scale, kd) { // one honest goo ball. Misses are aimed clearly to the side so they fly past, not through
    const P = this.D.player, pl = this.G.player, m = this.hand, T = TUNE, x = this.sees ? P.x : this.D.kx, z = this.sees ? P.z : this.D.kz, grace = this.age - this.sawAt < T.grace, p = (grace || this.first ? T.first : T.hit) * scale * (1 - clamp((kd - 9) / T.far, 0, .6)), fly = dist(x, z, m.x, m.z) / T.speed * T.lead, lx = z - m.z, lz = -(x - m.x), l = Math.hypot(lx, lz) || 1, hit = R() < p, o = hit ? rr(-.12, .12) : (R() < .5 ? -1 : 1) * rr(.6, grace ? 1.6 : 1.2);
    aimP.set(x + pl.vel.x * fly + lx / l * o, P.eye - rr(.25, .6), z + pl.vel.z * fly + lz / l * o); const org = m.clone(), dir = V().subVectors(aimP, org).normalize(); this.balls--; this.stats.shots++; this.G.events.emit('enemy:fire', { enemy: this, pos: org, dir }); this.G.combat.fire({ origin: org, dir, source: this, damage: T.dmg, speed: T.speed });
  }
}
const FIDGETS = ['yawn', 'scratch', 'juggle', 'tap', 'juggle', 'giggle'];
export { updateFriend };
