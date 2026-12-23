// "Candy Kingdom": four stages and a very big Gloom. Same bones as Mission: only what happens in each stage is different.
import { Mission } from './mission.js';
const T = Math.PI / 180, MACH = ['west', 'east', 'mid'], HITS = 5, HITS_EASY = 3;
const CP = [[[-3, 0, 51], 0], [[-3, 0, 35], 0], [[-9, 0, 3], 0], [[0, 0, -23.5], 0]];
export class CandyMission extends Mission {
  constructor(G, layout) {
    super(G, layout); this.clears = [null, 'bank', 'forest', 'court']; this.mach = [false, false, false]; this.sweets = layout.sweets.map((p, n) => ({ n, p, got: false })); this.air = 0;
    this.targets = layout.targets.map((t, n) => ({ ...t, n, pos: new G.THREE.Vector3(...t.p), hits: 0, need: HITS, done: false, flash: 0 }));
    G.events.on('impact', e => { if (e.source === 'player' && this.stage === 2) this.hitTarget(e.point); });
    G.events.on('boss:call', e => { if (this.stage === 3) this.spawn(e.n > 1 ? 'call2' : 'call1'); }); G.events.on('boss:phase', e => { this.phase = e.phase; const t = ['', 'It is working! See the colour? Keep going!', 'Nearly there! One last push!'][e.phase]; if (t) this.say('DOT', t, 3.5); });
    G.events.on('boss:rescued', () => { if (this.stage === 3) this.finish(); });
  }
  start(i = 0) { this.mach.fill(i > 1); this.phase = 0; for (const t of this.targets) { t.done = i > 2; t.hits = 0; } if (!i) for (const s of this.sweets) s.got = false; this.gate(i > 2); super.start(i); this.G.events.emit('level:reset', {}); }
  gate(open) { const P = this.G.physics, d = this.L.doors[0], has = P.boxes.includes(d); if (open && has) P.remove(d); else if (!open && !has) P.add(d); this.open = open; }
  left3() { return this.mach.filter(m => !m).length; }
  enter(i) {
    this.stage = i; this.timers = []; this.queue = []; this.st = 0; this.flags = {}; this.hold = 0; this.useT = 0; const G = this.G; G.enemies.clear(); G.boss?.clear(); G.events.emit('mission:stage', { stage: i });
    if (i === 0 || this.respawning) { G.player.spawn(CP[i][0], CP[i][1] * T); G.player.crouchToggle = false; if (this.respawning) G.weapons.refill?.(); } this.respawning = false;
    const say = (t, s, d) => this.later(t, () => this.say('DOT', s, d));
    if (i === 0) { this.obj('Cross the chocolate river', [-3, 0, 36], 5); this.spawn('bank'); say(1.2, 'Welcome to Candy Kingdom, Pip! It used to be the sweetest place in the world.'); say(6.5, 'Cross the wafer bridge. And no licking the river!'); }
    if (i === 1) { this.aim(); this.mach.forEach((m, k) => { if (!m) this.later(k * .4, () => this.spawn(MACH[k])); }); say(1.5, 'Three gumball machines make all the colour here. Switch them back on, in any order you like!'); say(8, 'See the wobbly jelly? Jump on it. Trust me!'); }
    if (i === 2) { const n = G.settings.difficulty === 'easy' ? HITS_EASY : HITS; for (const t of this.targets) t.need = n; this.aimT(); this.spawn('court'); say(1, 'The castle gate is locked. Splat all three targets on the wall to open it!'); say(26, 'Bounce up to the wafer decks for a better view!'); this.later(20, () => this.spawn('court2')); }
    if (i === 3) { this.obj('Splat the giant Gloom', null); G.boss?.spawn({ pos: this.L.boss.p, phase: this.phase || 0 }); say(1, this.phase ? 'You have got this, Pip. It is part-way colourful already!' : 'Oh my. That is the biggest Gloom I have ever seen!'); say(6, 'When it stomps, jump over the wave!'); }
  }
  aim() { const n = this.left3(), P = this.G.player.pos; let b = null, bd = 1e9; this.mach.forEach((m, k) => { if (m) return; const q = this.L.machines[k].p, d = Math.hypot(q[0] - P.x, q[2] - P.z); if (d < bd) { bd = d; b = k; } }); if (b === this.goal && this.said === n && this.target) return; this.goal = b; this.said = n; if (b !== null) this.obj(`Switch on the gumball machines: ${3 - n} of 3`, this.L.machines[b].p, 2.6); }
  aimT() { const t = this.targets.find(t => !t.done), n = this.targets.filter(t => t.done).length; if (t) this.obj(`Splat the castle targets: ${n} of 3`, t.p, 0); }
  hitTarget(p) {
    for (const t of this.targets) { if (t.done || Math.hypot(p.x - t.pos.x, p.y - t.pos.y) > t.r + .18 || Math.abs(p.z - t.pos.z) > 1.2) continue; t.hits++; t.flash = 1; t.done = t.hits >= t.need; this.G.combat.stats.hits++; this.G.events.emit('target:hit', { n: t.n, pos: t.pos.clone(), done: t.done, k: t.hits / t.need }); if (!t.done) return;
      this.aimT(); if (this.targets.every(q => q.done)) { this.gate(true); this.G.events.emit('gate:open', { pos: [0, 2, -20.6] }); this.obj('Go into the castle', [0, 0, -24], 4); this.say('DOT', 'Brilliant shooting! The gate is opening!'); } return; }
  }
  update(dt) {
    const G = this.G, P = G.player; for (const t of this.targets) { const s = Math.sin(this.time * t.w + t.n * 2.1) * t.amp * (t.done ? 0 : 1); t.pos.set(t.p[0] + (t.axis === 'x' ? s : 0), t.p[1] + (t.axis === 'y' ? s : 0), t.p[2]); t.flash = Math.max(0, t.flash - dt * 3); }
    if (!this.done && P.alive) { // trampolines and golden sweets
      if (P.grounded && P.pos.y < .3) for (const q of this.L.pads) if (Math.hypot(P.pos.x - q.x, P.pos.z - q.z) < q.r) { P.vel.y = q.vy; P.grounded = false; P.crouchToggle = false; G.events.emit('pad:bounce', { pos: [q.x, 0, q.z], pad: q }); break; }
      for (const s of this.sweets) if (!s.got && Math.hypot(P.pos.x - s.p[0], P.pos.z - s.p[2]) < 1.3 && Math.abs(P.pos.y + .9 - s.p[1]) < 1.5) { s.got = true; G.events.emit('sweet:get', { n: this.sweets.filter(q => q.got).length, of: this.sweets.length, pos: s.p }); }
    }
    super.update(dt);
  }
  tick(dt) { // called by Mission.update once timers and spawns are dealt with
    const G = this.G, z = G.player.pos.z, s = this.stage;
    if (s === 0 && z < 36.8) this.carry(1);
    else if (s === 1) {
      this.aim(); const k = this.mach.findIndex((m, i) => !m && this.near(this.L.machines[i].p, this.L.machines[i].r));
      if (k >= 0) { const n = this.st < 200 ? this.count(MACH[k]) : 0; this.prompt = n > 1 ? 'Splat the Glooms first' : 'Hold E to switch it on'; if (n <= 1 && G.input.use) this.useT += dt; else this.useT = 0; if (this.useT > 1.2) { this.useT = 0; this.mach[k] = true; const p = this.L.machines[k].p; G.colour.bloom(p[0], p[2], 15, 11); G.weapons.refill?.(); G.events.emit('machine:on', { n: k, pos: p }); const n = this.left3(); if (n) this.say('DOT', n === 2 ? 'Yum! One down, two to go!' : 'Just one more machine!', 3); else this.carry(2); } } else this.useT = 0; }
    else if (s === 2 && this.open && z < -22.4) { this.phase = 0; this.carry(3); }
    else if (s === 3) this.hold = G.boss ? 1 - G.boss.hp : 0;
  }
  finish() { super.finish(); this.phase = 0; }
}
