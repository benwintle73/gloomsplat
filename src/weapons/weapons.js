import * as THREE from 'three';
import { DEFS, PUMP, RELOAD, CELLS, PAINT, PER_COLOUR } from './defs.js'; import { loadAssets } from './assets.js'; import { View } from './view.js'; import { createFx } from './fx.js'; import { clamp, damp, lerp, smooth, rnd } from './util.js';
// Weapon logic: input -> fire / reload / switch / aim. Timing runs on accumulators so rates hold at any frame rate. Looks live in view.js, effects in fx.js.
const HOLSTER = .20, DRAW = .34;
export async function createWeapons(G) {
  const view = new View(G, await loadAssets(G)), fx = createFx(G, view), { player: P, input: I, events: E, combat: C } = G;
  const slots = DEFS.map(d => ({ def: d, mag: d.magSize, reserve: d.reserveMax, needPump: false }));
  const paints = PAINT.map(c => new THREE.Color(c)); let shots = 0; const paint = () => paints[Math.floor(shots / PER_COLOUR) % paints.length]; view.paint.copy(paint());
  const st = { slot: 0, cd: 0, bloom: 0, shotN: 0, sinceShot: 9, adsT: 0, ads: false, reload: null, pumpT: -1, swap: null, equipT: DRAW, buffer: 0, dry: 0, autoR: 0, shiftWas: false, sprintOut: 0, climb: 0 };
  const cur = () => slots[st.slot], S = { ads: 0, reload: null, busy: false, trigger: false, mag: 0, reserve: 0, pumpT: -1 };
  const dir = new THREE.Vector3(), rt = new THREE.Vector3(), up = new THREE.Vector3(), mz = new THREE.Vector3();
  const emit = (n, o = {}) => E.emit(n, { id: cur().def.id, ...o }), rel = step => emit('weapon:reload', { step });

  function spread() {
    const d = cur().def.spread, a = P.ads, base = lerp(d.hip, d.ads, a) + st.bloom, mv = lerp(d.move * clamp(P.speed / 4.1, 0, 1.6), d.move * .12 * clamp(P.speed / 4.1), a), air = P.grounded ? 0 : lerp(d.air, d.air * .5, a); return (base + mv + air) * (1 - P.crouch * .22);
  }
  function cancelReload() { if (!st.reload) return; st.reload = null; }
  function startReload() {
    const s = cur(), d = s.def; if (st.reload || st.swap || s.mag >= d.magSize || s.reserve <= 0 || !P.alive || st.pumpT >= 0) return; st.buffer = 0; st.shiftWas = true;
    st.reload = d.id === 'squeeze' ? { kind: 'jar', t: 0, ev: 0, done: false, fillTo: Math.min(1, (s.mag + s.reserve) / d.magSize) } : { kind: 'cells', t: 0, st: 0, stop: -1, pushed: false, next: s.mag, pump: s.needPump || s.mag === 0 };
    rel('start');
  }
  function stepReload(dt) {
    const R = st.reload, s = cur(), d = s.def; R.t += dt;
    if (R.kind === 'cells') {
      if (R.stop >= 0) { R.stop += dt; if (R.stop >= CELLS.outro) { st.reload = null; if (R.pump && s.mag) startPump(); rel('end'); } return; }
      if (R.t < CELLS.intro) { if (R.quit) R.stop = CELLS.outro * .4; return; } R.st += dt;
      if (!R.pushed && R.st >= CELLS.push) { R.pushed = true; s.mag++; s.reserve--; rel('shell'); view.hit(0, -.05, -.22, .5, -.2, .25); view.sq.kick(3, 0); }
      if (R.quit && (R.pushed || R.st < CELLS.push * .6)) R.stop = 0; else if (R.st >= CELLS.each) { R.st -= CELLS.each; R.pushed = false; R.next = s.mag; if (s.mag >= d.magSize || s.reserve <= 0) R.stop = 0; }
      return;
    }
    const ev = RELOAD.ev; while (R.ev < ev.length && R.t >= ev[R.ev][0]) {
      const e = ev[R.ev++][1]; rel(e);
      if (e === 'magout') { view.hit(.03, -.34, 0, -.9, .2, -.8); view.sq.kick(4, 4); fx.pop(view.jar, 7); }
      if (e === 'magin') { const n = Math.min(d.magSize - s.mag, s.reserve); s.mag += n; s.reserve -= n; R.done = true; view.hit(.04, -.55, .04, -1.3, .2, -.9); view.sq.kick(7, 9); view.slosh.kick(3, 4); P.punch(-.12, 0, -.06); fx.pop(view.jar, 5); }
      if (e === 'bolt') { view.hit(.02, -.30, 0, -.7, 0, -.4); view.sq.kick(5, 8); P.punch(-.06, 0, -.03); }
    }
    if (R.t >= RELOAD.dur) { st.reload = null; rel('end'); }
  }
  function startPump() { st.pumpT = 0; st.ejected = false; st.pumped = false; }
  function stepPump(dt) {
    st.pumpT += dt; const t = st.pumpT, p = PUMP, s = cur(); view.pump = t < p.start ? 0 : t < p.back ? smooth((t - p.start) / (p.back - p.start)) : t < p.fwd ? 1 : 1 - smooth((t - p.fwd) / (p.end - p.fwd));
    if (!st.ejected && t >= p.back - .02) { st.ejected = true; rel('pump'); view.hit(0, -.03, .55, -.9, 0, .6); } if (!st.pumped && t >= p.end - .03) { st.pumped = true; view.hit(0, .05, -.50, .7, 0, -.4); }
    if (t >= p.end) { st.pumpT = -1; view.pump = 0; s.needPump = false; }
  }
  function shoot() {
    const s = cur(), d = s.def, a = P.ads; s.mag--; C.stats.shots++; fx.paint(paint()); st.sinceShot = 0; const cone = spread(), cam = G.camera; let hit = false; view.toWorld(view.gun.muzzle, mz);
    rt.setFromMatrixColumn(cam.matrixWorld, 0); up.setFromMatrixColumn(cam.matrixWorld, 1); const spin = Math.random() * 6.283;
    for (let i = 0; i < d.pellets; i++) {
      let r, an; if (d.pellets === 1) { r = Math.sqrt(Math.random()) * cone; an = Math.random() * 6.283; } else { r = i ? cone * ((i & 1) ? .92 : .52) * rnd(.86, 1.1) : cone * .1; an = spin + i * 2.399; } // even, slightly shuffled rosette so every burst is dependable
      dir.copy(P.forward).addScaledVector(rt, Math.cos(an) * r).addScaledVector(up, Math.sin(an) * r).normalize();
      if (d.pellets > 1) fx.paint(paints[(shots + i) % paints.length], true); const q = C.fire({ origin: cam.position.clone(), dir: dir.clone(), source: 'player', damage: d.damage, headMult: d.headMult, limbMult: d.limbMult, falloff: d.falloff, range: d.range, force: d.force, muzzle: mz, tracer: true }); if (q.type === 'enemy') hit = true;
    }
    if (hit) C.stats.hits++;
    const c = d.climb[Math.min(st.shotN, d.climb.length - 1) - (st.shotN >= d.climb.length ? (st.shotN - d.climb.length) % 6 : 0)], m = lerp(1, .82, a) * (1 - P.crouch * .15); P.addRecoil(c[0] * m * rnd(.94, 1.06), -c[1] * m + rnd(.0006)); const k = d.kick; P.punch(k.punch[0] * lerp(1, .6, a), rnd(k.punch[1]) * lerp(1, .6, a), rnd(k.punch[2]) * lerp(1, .6, a));
    st.shotN++; const sp = d.spread; st.bloom = Math.min(lerp(sp.maxHip - sp.hip, sp.maxAds - sp.ads, a), st.bloom + lerp(sp.bloomHip, sp.bloomAds, a));
    view.fire(k, a); fx.muzzle(d, mz); if (d.pellets > 1) { s.needPump = true; startPump(); }
    emit('weapon:fire', { pos: mz.clone(), mag: s.mag, color: paint().getHex() }); shots++; st.autoR = .22;
  }
  function swapTo(n) { if (st.swap || n === st.slot || !P.alive) return; cancelReload(); st.pumpT = -1; view.pump = 0; st.swap = { to: n, t: 0 }; st.buffer = 0; }

  function update(dt) {
    const s0 = cur(); let s = s0, d = s.def; const alive = P.alive && !P.frozen; if (!dt) { S.ads = P.ads; return; }
    st.sinceShot += dt; st.cd -= dt; st.dry -= dt; st.buffer -= dt; if (I.firePressed && alive) st.buffer = .16;
    if (!P.alive && (st.reload || st.pumpT >= 0 || st.swap)) { cancelReload(); st.pumpT = -1; view.pump = 0; st.swap = null; st.equipT = DRAW; }
    // ---- switching
    const sl = alive ? I.slot : null; if (sl !== null) swapTo(sl === 'next' ? (st.slot + 1) % slots.length : sl);
    if (st.swap) { st.swap.t += dt; view.equip = 1 - clamp(st.swap.t / HOLSTER); if (st.swap.t >= HOLSTER) { st.slot = st.swap.to; st.swap = null; st.equipT = 0; st.shotN = 0; st.bloom = 0; st.cd = 0; st.sinceShot = 9; s = cur(); d = s.def; view.select(st.slot); view.hit(0, .2, 0, .8, -.3, 0); emit('weapon:switch'); } }
    else if (st.equipT < DRAW) { st.equipT += dt; view.equip = clamp(st.equipT / DRAW); } else view.equip = 1;
    const drawn = !st.swap && st.equipT > DRAW * .72;
    // ---- reload, with cancels: a fresh sprint press or a shot before the jar leaves the blaster; anything once the new one is seated
    if (alive && I.reload && drawn) startReload();
    const shift = I.has('ShiftLeft'), R = st.reload; if (R && alive) {
      if (R.kind === 'cells') { if (s.mag > 0 && !R.quit && (st.buffer > 0 || (shift && !st.shiftWas) || (R.st > .1 && I.ads && !R.adsWas))) R.quit = true; }
      else if (st.buffer > 0 && s.mag > 0 && ((!R.done && R.t < RELOAD.ev[0][0]) || R.t > RELOAD.fireFrom)) cancelReload(); else if (shift && !st.shiftWas && (!R.done || R.t > RELOAD.fireFrom)) cancelReload();
      R.adsWas = I.ads;
    } st.shiftWas = shift;
    if (st.reload) stepReload(dt); if (st.pumpT >= 0) stepPump(dt); if (R && R.quit) st.buffer = Math.max(st.buffer, I.fire || st.buffer > 0 ? .1 : 0);
    // ---- aim
    const rl = st.reload, relAds = !rl || (rl.kind === 'cells' ? rl.stop > CELLS.outro * .4 : rl.t > RELOAD.adsFrom), want = alive && I.ads && drawn && relAds; st.adsT = clamp(st.adsT + (want ? dt / d.adsTime : -dt / (d.adsTime * .85))); P.ads = smooth(st.adsT); P.adsFov = d.adsFov;
    if (want !== st.ads) { st.ads = want; emit('weapon:ads', { on: want }); }
    // ---- fire. sprint-out is short; holding the trigger always drops sprint
    const trig = alive && (I.fire || st.buffer > 0), ready = drawn && !st.reload && st.pumpT < 0 && !s.needPump; if (P.sprinting) st.sprintOut = .11; else st.sprintOut -= dt; P.noSprint = (alive && (I.fire || I.ads)) || !!st.reload || st.sinceShot < .18;
    let fired = false;
    if (trig && ready && st.sprintOut <= 0) {
      if (s.mag > 0) { if (st.cd < -dt) st.cd = 0; let n = 0; while (st.cd <= 0 && s.mag > 0 && n++ < 3) { shoot(); st.cd += d.period; fired = true; if (!d.auto) break; } st.buffer = 0; }
      else if (st.dry <= 0 && (I.firePressed || st.buffer > 0)) { st.dry = .25; st.buffer = 0; emit('weapon:dry'); view.trig = 1; view.hit(0, 0, 0, -.35, 0, .15); if (s.reserve > 0) startReload(); }
    }
    if (!fired && s.mag === 0 && s.reserve > 0 && drawn && alive && !st.reload && st.pumpT < 0 && st.sinceShot < 3 && (st.autoR -= dt) <= 0) startReload();
    // pump that was interrupted by a weapon swap finishes on draw
    if (s.needPump && drawn && st.pumpT < 0 && !st.reload && alive && s.mag > 0) startPump();
    if (st.sinceShot > .12) { st.climb += dt; if (st.sinceShot > .30) st.shotN = 0; else if (st.climb > .03) { st.climb = 0; st.shotN = Math.max(0, st.shotN - 1); } } st.bloom = st.bloom > 1e-5 ? st.bloom * Math.exp(-d.spread.recover * dt * (st.sinceShot > .1 ? 1.6 : .7)) : 0;
    S.ads = P.ads; S.reload = st.reload; S.busy = !!st.swap; S.trigger = trig && ready; S.mag = s.mag; S.reserve = s.reserve; S.pumpT = st.pumpT; view.paint.lerp(paint(), 1 - Math.exp(-9 * dt)); view.update(dt, S); fx.update(dt);
  }
  const info = { name: '', mag: 0, reserve: 0, magSize: 0, spread: 0, reloading: false, id: '' };
  function refill() { for (const s of slots) { s.mag = s.def.magSize; s.reserve = s.def.reserveMax; s.needPump = false; } cancelReload(); st.pumpT = -1; st.swap = null; st.equipT = 0; st.bloom = st.shotN = 0; view.pump = 0; for (const q of ['sway', 'rp', 'rr', 'bump', 'move']) view[q].zero(); }
  view.equip = 1; view.update(1 / 60, { ...S, mag: 30, reserve: 180 });
  return { update, refill, state: st, slots, view, fx, get paint() { return paint(); }, rig: view.root, hud() { const s = cur(); info.name = s.def.name; info.mag = s.mag; info.reserve = s.reserve; info.magSize = s.def.magSize; info.spread = spread(); info.reloading = !!st.reload; info.id = s.def.id; return info; } };
}
