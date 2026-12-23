// Contact sheets of acting: each row is one clip or behaviour, frames left to right.  ROWS=toss,wave,... KIND=0..2
export default async ({ ev, save }) => {
  const rows = (process.env.ROWS || 'walk,run,windup,toss,giggle,wiggle').split(','); save('acts_' + (process.env.NAME || 'a'), await ev(([rows, kind]) => {
    const G = __G, E = G.enemies, N = 8; G.player.god = true; let e, t0; return sheet(N, rows.length, 230, 260, i => {
      const r = rows[i / N | 0], n = i % N; if (n === 0) { E.clear(); G.player.pos.set(-12, 0, 52); e = E.spawn({ pos: [-12, 0, 46], yaw: Math.PI, kind: kind < 0 ? (i / N | 0) % 3 : kind, way: (i / N | 0) % 3, mode: 'guard' }); const I = e.inp; e.update = dt => { e.age += dt; I.lookYaw = Math.PI; I.focus = true; e.paint(dt); }; I.yaw = Math.PI; I.mood = /cheer|wave|dance|shimmy/.test(r) ? 'happy' : 'grump'; if (I.mood === 'happy') e.body.U.uSweep.value.w = 9; G.test.step(1); if (r === 'walk') I.vel.z = 1.15; if (r === 'run') I.vel.z = 3.9; if (r === 'crouch') I.crouch = 1; if (r === 'leanR') { I.lean = 1; I.mood = 'sly'; } if (r === 'cling') { I.lift = .49; I.mood = 'sly'; } if (r === 'windup') e.windOn = 1; else if (!/walk|run|crouch|lean|cling/.test(r)) e.anim.play(r); }
      const dur = r === 'windup' ? .7 : e.anim.act ? e.anim.act.c.dur : r === 'walk' ? .8 : .5; window.__d = n ? window.__d : dur; const st = window.__d / N; if (r === 'windup') { for (let k = 0; k < 5; k++) { e.inp.wind = Math.min(1, e.inp.wind + st / 5 / .62); G.test.step(st / 5, st / 5); } } else G.test.step(st, st / 4); e.body.show(0); const a = /walk|run|toss|windup/.test(r) ? .75 : .35; return { cam: [e.pos.x + Math.sin(a) * 4, 1.1, e.pos.z + Math.cos(a) * 4], at: [e.pos.x, .74, e.pos.z], fov: 27 };
    });
  }, [rows, +(process.env.KIND ?? -1)]));
};
