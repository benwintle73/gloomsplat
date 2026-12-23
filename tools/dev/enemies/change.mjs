// The transformation, frame by frame.  KIND, WAY, STEP (s), COLS, ROWS
export default async ({ ev, save }) => { for (const kind of (process.env.KIND || '0,1,2').split(',').map(Number)) save('change_' + kind, await ev(([kind, step, C, Rw]) => {
  const G = __G, E = G.enemies, T = G.THREE; E.clear(); G.player.god = true; G.player.pos.set(-12, 0, 52); G.player.update(0); const e = E.spawn({ pos: [-12, 0, 46.5], yaw: Math.PI, kind, way: kind, mode: 'guard' }); G.test.step(.6);
  const hit = (x, y, n, part) => e.damage(n, { part, point: new T.Vector3(-12 + x, y, 46.8), dir: new T.Vector3(0, 0, -1), source: 'player' }); const p0 = e.pos.clone();
  return sheet(C, Rw, 250, 330, i => { if (i === 1) hit(.12, .45, 26, 'torso'); if (i === 3) hit(-.15, .62, 26, 'torso'); if (i === 5) hit(.1, .3, 26, 'torso'); if (i === 7) hit(-.05, .5, 60, 'torso'); G.test.step(i < 7 ? .07 : step, 1 / 60); e.body.show(0); return { cam: [p0.x + .9, 1.15, p0.z + 5.6], at: [p0.x, .98, p0.z], fov: 27 }; });
}, [kind, +(process.env.STEP || .075), +(process.env.COLS || 8), +(process.env.NR || 4)])); };
