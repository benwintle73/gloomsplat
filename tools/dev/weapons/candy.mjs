// Level 2 effects, one picture each: node tools/shot.mjs tools/dev/weapons/candy.mjs --level 2   (ONLY=ring,boss to pick, TAG=x for the file names, TOUCH=1 for phones)
export default async ({ ev, shot }) => {
  const T = process.env.TAG || '', only = process.env.ONLY?.split(','), go = async (n, f) => { if (only && !only.includes(n)) return; await ev(f); await shot('wc_' + n + T); };
  const programs = await ev(() => { __G.test.start(0); __G.test.step(.2); __G.test.render(1); return __G.renderer.info.programs.length; });
  await ev(() => { const G = __G, L = G.layout; G.test.start(0); G.test.step(.5); G.player.god = true; const C = window.C = { G, L, V: (x, y, z) => new G.THREE.Vector3(x, y, z), hush() { G.enemies.clear(); G.mission.queue = []; }, at(x, z, yaw = 0, pitch = 0) { C.hush(); G.test.pose(x, 0, z, yaw, pitch); G.test.step(.3); C.hush(); } }; });
  await go('pad', () => { const p = C.L.pads[0]; C.at(p.x, p.z + 1.6); C.G.test.step(3); C.G.test.pose(p.x, 0, p.z, 0); C.G.test.step(.26); });
  await go('pad2', () => { const p = C.L.pads[0]; C.at(p.x, p.z + 3.4, 0, -.12); C.G.events.emit('pad:bounce', { pos: [p.x, 0, p.z], pad: p }); C.G.test.step(.2); });
  await go('machine', () => { const p = C.L.machines[0].p; C.at(p[0], p[2] + 5.5); C.G.events.emit('machine:on', { n: 0, pos: p }); C.G.test.step(.55); });
  await go('sweet', () => { C.at(0, 2.5); const p = C.G.player.pos; C.G.events.emit('sweet:get', { n: 1, of: 10, pos: [p.x + .3, 1.3, p.z - 1.2] }); C.G.test.step(.42); });
  await go('target', () => { const t = C.G.mission.targets[1]; C.at(t.pos.x - 1, t.pos.z + 7, 0, .22); C.G.events.emit('target:hit', { n: 0, pos: t.pos.clone(), done: false, k: .4 }); C.G.test.step(.28); });
  await go('target2', () => { const t = C.G.mission.targets[1]; C.at(t.pos.x - 1, t.pos.z + 7, 0, .22); C.G.events.emit('target:hit', { n: 0, pos: t.pos.clone(), done: true, k: 1 }); C.G.test.step(.36); });
  await go('gate', () => { C.at(0, -11); C.G.events.emit('gate:open', { pos: [0, 2, -20.6] }); C.G.test.step(.8); });
  await ev(() => { const G = C.G; G.test.start(3); G.test.step(1); C.hush(); G.player.god = true; const b = G.boss.pos; C.near = d => { C.hush(); G.test.pose(b.x, 0, b.z + d, 0, -.05); G.test.step(.05); }; });
  await go('ring', () => { C.near(11); C.G.combat.rings.forEach(r => { r.on = false; }); C.G.combat.ring({ pos: C.G.boss.pos, damage: 0 }); C.G.test.step(.72); });
  await go('ring2', () => { C.near(11); C.G.combat.rings.forEach(r => { r.on = false; }); C.G.combat.ring({ pos: C.G.boss.pos, damage: 0, speed: 9 }); C.G.test.step(1.02); });
  await go('ringpink', () => { C.G.colour.fill('arena'); C.near(9); C.G.combat.rings.forEach(r => { r.on = false; }); C.G.test.step(2.5); C.near(9); C.G.combat.rings.forEach(r => { r.on = false; }); C.G.combat.ring({ pos: C.G.boss.pos, damage: 0 }); C.G.test.step(.6); });
  await go('goo', () => { C.near(11); const b = C.G.boss.pos; for (let i = -1; i < 2; i++) C.G.combat.lob({ origin: C.V(b.x + i * 1.5, 3, b.z + 2), dir: C.V(i * .25, 0, 1).normalize(), damage: 1, speed: 11, r: .45 }); C.G.test.step(.45); });
  await go('goo2', () => { C.near(7); const b = C.G.boss.pos; C.G.combat.lob({ origin: C.V(b.x - 1.5, 2.5, b.z + 2.2), dir: C.V(0, -1, .5).normalize(), damage: 1, speed: 9, r: .45 }); C.G.test.step(.5); });
  await go('ring3', () => { C.near(8); C.G.combat.rings.forEach(r => { r.on = false; }); C.G.combat.ring({ pos: C.G.boss.pos, damage: 0 }); const p = C.G.player; C.G.test.step(.62); p.pitch = -.35; C.G.test.step(.02); });
  await go('slam', () => { C.near(9); C.G.events.emit('boss:slam', { pos: C.G.boss.pos }); C.G.test.step(.22); });
  await go('hit', () => { C.near(9); C.G.input.down('Mouse0'); C.G.test.step(1); for (let i = 0; i < 5; i++) { C.G.events.emit('boss:hit', { point: C.V(C.G.boss.pos.x + .4, 2, C.G.boss.pos.z + 1.9), k: .5 }); C.G.test.step(.07); } C.G.input.up('Mouse0'); });
  await go('phase', () => { C.near(9); C.G.events.emit('boss:phase', { phase: 1 }); C.G.test.step(.3); });
  await go('rescue', () => { C.near(10); C.G.events.emit('boss:rescued', { pos: C.G.boss.pos }); C.G.test.step(.28); });
  await go('rescue2', () => C.G.test.step(1.6)); await go('rescue3', () => { C.G.events.emit('mission:win', {}); C.G.test.step(1.6); });
  console.log('programs at start', programs, JSON.stringify(await ev(() => { const G = C.G, r = G.renderer.info; let t = performance.now(); for (let i = 0; i < 120; i++) G.test.step(1 / 60); return { calls: r.render.calls, tris: r.render.triangles, programsAtEnd: r.programs.length, stepMs: +((performance.now() - t) / 120).toFixed(2) }; })));
};
