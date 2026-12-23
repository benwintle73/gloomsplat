// The three characters, grey and bright, front / three-quarter / side / back
export default async ({ ev, save }) => {
  for (const glow of [0, 1]) save('model_' + (glow ? 'glow' : 'gloom'), await ev(glow => {
    const G = __G, E = G.enemies; E.clear(); G.player.god = true; G.player.pos.set(-3, 0, 45); const L = [0, 1, 2].map(k => E.spawn({ pos: [-12 + k * 9, 0, 40.5 + (k===1?6:0)], yaw: Math.PI, kind: k, way: 0, mode: 'guard' }));
    for (const e of L) { e.update = () => { }; e.inp.mood = glow ? 'happy' : 'grump'; e.inp.lookYaw = Math.PI; e.inp.focus = true; if (glow) e.body.U.uSweep.value.w = 9; e.anim.blink = 99; } G.test.step(1.5); for (const e of L) { e.body.show(0); delete e.update; }
    return sheet(4, 3, 420, 420, i => { const k = i / 4 | 0, a = [0, .7, 1.57, 3.14][i % 4], p = L[k].pos; return { cam: [p.x + Math.sin(a) * 3.0, .95, p.z + Math.cos(a) * 3.0], at: [p.x, .66, p.z], fov: 30 }; });
  }, glow));
};
