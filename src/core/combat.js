import * as THREE from 'three';
// Every paintball goes through fire(): instant hit, the visible ball is fx. Creatures' goo balls are real, dodgeable projectiles (see goo).
const DROP = 5, SPEED = 15, BALL = .2;
export class Combat {
  constructor(G) { this.G = G; this.stats = { shots: 0, hits: 0, heads: 0, kills: 0, damage: 0 }; this.goo = Array.from({ length: 24 }, () => ({ on: false, pos: new THREE.Vector3(), vel: new THREE.Vector3(), r: BALL, t: 0, dmg: 0, from: new THREE.Vector3() })); this.rings = Array.from({ length: 4 }, () => ({ on: false, pos: new THREE.Vector3(), r: 0, max: 0, speed: 0, dmg: 0, hit: false })); this.d = new THREE.Vector3(); G.events.on('mission:respawn', () => { this.goo.forEach(g => { g.on = false; }); this.rings.forEach(g => { g.on = false; }); }); }
  // {origin,dir,source:'player'|enemy, damage, headMult=2, limbMult=.8, range=120, falloff:[near,far,minFactor], muzzle?:Vector3 (tracer start), tracer?:bool, force?}
  fire(s) {
    if (s.source !== 'player') return this.lob(s);
    const { physics, enemies, player, events } = this.G, range = s.range || 120;
    const w = physics.raycast(s.origin, s.dir, range); let dist = w ? w.dist : range, res = { type: w ? 'world' : 'none', dist };
    if (s.source === 'player') {
      let e = enemies.raycast?.(s.origin, s.dir, dist); const big = this.G.boss?.raycast(s.origin, s.dir, e ? e.dist : dist); if (big) e = big;
      if (e) {
        const [a, b, m] = s.falloff || [25, 60, 0.6], f = THREE.MathUtils.clamp((e.dist - a) / (b - a), 0, 1), mult = e.part === 'head' ? (s.headMult ?? 2) : e.part === 'limb' ? (s.limbMult ?? .8) : 1;
        const dmg = s.damage * (1 + (m - 1) * f) * mult; const killed = e.enemy.damage(dmg, { part: e.part, point: e.point, dir: s.dir, force: s.force || 1, source: 'player' });
        this.stats.damage += dmg; res = { type: 'enemy', dist: e.dist, point: e.point, normal: e.normal, part: e.part, enemy: e.enemy, killed, damage: dmg };
        events.emit('enemy:hit', { ...res, dir: s.dir }); if (killed) { this.stats.kills++; if (e.part === 'head') this.stats.heads++; }
      }
    }
    if (res.type === 'world') { res.point = w.point; res.normal = w.normal; res.surface = w.surface; events.emit('impact', { point: w.point, normal: w.normal, surface: w.surface, dir: s.dir, source: s.source, power: s.force || 1 }); }
    const end = res.point || s.origin.clone().addScaledVector(s.dir, range);
    if (s.tracer !== false) events.emit('tracer', { from: (s.muzzle || s.origin).clone(), to: end.clone(), source: s.source });
    return res;
  }
  lob(s) {
    const g = this.goo.find(q => !q.on); if (!g) return null; const sp = s.speed || SPEED, t = s.origin.distanceTo(this.G.player.eyePos) / sp;
    g.on = true; g.r = s.r || BALL; g.t = 0; g.near = 0; g.dmg = s.damage; g.pos.copy(s.origin); g.from.copy(s.origin); g.vel.copy(s.dir).multiplyScalar(sp); g.vel.y += DROP * Math.min(t, 2.5) / 2; this.G.events.emit('goo:launch', { enemy: s.source, pos: g.pos.clone() }); return g;
  }
  // a goo shockwave along the floor: jump over it. {pos, speed, max, damage}
  ring({ pos, speed = 9, max = 24, damage = 20 }) { const g = this.rings.find(q => !q.on); if (!g) return null; g.on = true; g.hit = false; g.pos.copy(pos); g.r = .5; g.max = max; g.speed = speed; g.dmg = damage; this.G.events.emit('ring:start', { pos: g.pos, speed, max }); return g; }
  update(dt) {
    const { physics, player: P, events } = this.G;
    for (const g of this.rings) {
      if (!g.on) continue; const a = g.r; g.r += g.speed * dt; if (g.r > g.max) { g.on = false; continue; } if (g.hit || !P.alive) continue; const d = Math.hypot(P.pos.x - g.pos.x, P.pos.z - g.pos.z);
      if (d > a - .35 && d < g.r + .35 && P.pos.y < .32) { g.hit = true; P.damage(g.dmg * (this.G.settings.difficulty === 'easy' ? .5 : 1), g.pos.clone()); }
    }
    for (const g of this.goo) {
      if (!g.on) continue; g.t += dt; const L = g.vel.length() * dt; if (L < 1e-5) continue; const d = this.d.copy(g.vel).normalize(), w = physics.raycast(g.pos, d, L + g.r * .5);
      // closest approach to the player's body during this step
      if (P.alive) {
        const dx = P.pos.x - g.pos.x, dz = P.pos.z - g.pos.z, k = Math.min(w ? w.dist : L, Math.max(0, dx * d.x + dz * d.z)), m = Math.hypot(g.pos.x + d.x * k - P.pos.x, g.pos.z + d.z * k - P.pos.z), y = g.pos.y + d.y * k;
        if (m < P.radius + g.r * .7 && y > P.pos.y && y < P.pos.y + P.height) { g.on = false; P.damage(g.dmg * (this.G.settings.difficulty === 'easy' ? .5 : 1), g.from.clone()); continue; }
        if (m < 1.6 && !g.near && k > 0) { g.near = 1; events.emit('bullet:whiz', { point: g.pos.clone(), dist: m }); }
      }
      if (w || g.pos.y < 0 || g.t > 5) { g.on = false; g.near = 0; if (w) events.emit('goo:splat', { point: w.point.clone(), normal: w.normal.clone() }); continue; }
      g.pos.addScaledVector(g.vel, dt); g.vel.y -= DROP * dt;
    }
  }
}
