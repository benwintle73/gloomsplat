// node tools/dev/render/bench.mjs tools/dev/render/candy.mjs --level 2   creatures on pink ground, by chocolate, boss and target shadows
export default async ({ ev, shot }) => {
  const set = (x, z, yaw, st, foes) => ev(([x, z, yaw, st, foes]) => { const G = __G, T = G.test; T.start(st); G.player.god = true; G.enemies.clear(); if (G.mission.queue) G.mission.queue.length = 0; for (const k in G.colour.zones) G.colour.fill(k); T.pose(x, 0, z, yaw, -.05); for (const p of foes) G.enemies.spawn({ pos: [p[0], 0, p[1]], yaw: Math.PI, squad: 't', mode: 'guard' }); T.step(.3); G.colour.shown = 1; T.pose(x, 0, z, yaw, -.05); G.scene.traverse(o => { if (o.isMesh && o.parent === G.scene && o.geometry.type === 'SphereGeometry') o.castShadow = true; }); T.render(21); }, [x, z, yaw, st, foes]);
  await set(-3, 36, 0, 1, [[-4.2, 32.6], [-2, 31]]); await shot('r_c_pink'); await set(-10.5, 35.5, 0, 1, [[-11.4, 32], [-9.6, 31.8]]); await shot('r_c_choc');
  await set(0, -24, 0, 3, []); await shot('r_c_boss'); await set(-10, -8, .25, 2, []); await shot('r_c_target');
};
