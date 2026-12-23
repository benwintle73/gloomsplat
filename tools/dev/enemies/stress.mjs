// Long unattended abuse: random splats, clear() and respawns while paths are being worked out, stage jumps, a wandering and hiding player.
//   MINS=20 node tools/dev/enemies/bench.mjs tools/dev/enemies/stress.mjs --w 320 --h 180
export default async ({ ev }) => {
  const mins = +(process.env.MINS || 20); let seed = +(process.env.SEED || 7), tot = {}; const t0 = Date.now();
  for (let m = 0; m < mins; m++) {
    const r = await ev(([seed, m]) => {
      const G = __G, E = G.enemies, N = E.nav, D = E.dir, p = G.player, T = G.THREE, rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, o = { rescued: 0, clears: 0, spawns: 0, shots: 0, hits: 0, throws: 0, bad: 0, owner: 0, inWall: 0, frozen: 0, stuck: 0, leaps: 0, maxAlive: 0, maxFriends: 0, blocked: 0, dupes: 0, byes: 0, unwarned: 0, maxQ: 0, err: '' }, cells = window.__cells || (window.__cells = [...N.walk.keys()].filter(c => N.walk[c])), spot = () => { const c = cells[rnd() * cells.length | 0]; return [N.cx(c % N.w), 0, N.cz(c / N.w | 0)]; };
      G.settings.difficulty = m % 3 ? 'normal' : 'easy'; G.events.emit('settings', { key: 'difficulty' }); if (m % 4 === 0) G.test.start(m / 4 % 5 | 0); let tele = 0, gig = window.__gig ||= new Map(); const st = new Map(), still = new Map(), off = [G.events.on('enemy:fire', e => { o.shots++; if (!D.onScreen(e.enemy) && G.time.t - (gig.get(e.enemy) ?? -99) > 6) o.unwarned++; }), G.events.on('enemy:bark', e => e.type === 'giggle' && gig.set(e.enemy, G.time.t)), G.events.on('player:damage', () => o.hits++), G.events.on('enemy:death', () => o.rescued++), G.events.on('glow:bye', () => o.byes++)];
      for (let f = 0; f < 3600; f++) {
        if (!p.alive || p.health < 20) { p.alive = true; p.health = 100; G.mission.respawnT = 0; } if (--tele < 0) { const s = spot(); p.pos.set(s[0], 0, s[2]); tele = 500 + rnd() * 1500; } p.yaw += (rnd() - .5) * .12;
        try {
          const L = E.list.filter(e => e.alive); if (L.length < 7 && rnd() < .03) { E.spawn({ pos: spot(), yaw: rnd() * 6.28, squad: 's', mode: ['guard', 'patrol', 'alert'][rnd() * 3 | 0], path: [spot(), spot(), spot()].map(q => [q[0], q[2]]) }); o.spawns++; }
          for (const e of L) if (rnd() < (e.req.live ? .008 : .0012)) { const part = ['head', 'torso', 'limb'][rnd() * 3 | 0]; e.damage(rnd() < .25 ? 200 : 30, { part, point: e.pos.clone().setY(.6), dir: new T.Vector3(rnd() - .5, 0, rnd() - .5).normalize(), force: 1 + rnd() }); }
          if (rnd() < .0004) { E.clear(); o.clears++; } if (rnd() < .0003) G.events.emit('mission:win', {}); G.test.step(1 / 60);
        } catch (x) { o.throws++; o.err ||= String(x.stack).slice(0, 500); }
        o.maxQ = Math.max(o.maxQ, N.queue.length); const al = E.list.filter(e => e.alive).length; o.maxAlive = Math.max(o.maxAlive, al); o.maxFriends = Math.max(o.maxFriends, E.list.length - al); if (new Set(E.list).size !== E.list.length) o.dupes++;
        for (const e of E.list) { let s = 0; for (const q of e.body.P) s += q.x + q.y + q.z; for (const v of e.body.matrix.elements) s += v; if (!Number.isFinite(s + e.yaw)) { o.bad++; o.err ||= 'nonfinite ' + e.st + ' ' + JSON.stringify([e.pos, e.vel, e.friend?.st, [...e.anim.x]]); } if (f % 30 === 0) { const c = N.cell(e.pos.x, e.pos.z); if (c < 0 || N.clear[c] < .02) o.inWall++; }
          const w = still.get(e) || { x: 0, z: 0, t: 0 }, want = e.goal && (e.st === 'move' || e.friend); if (want && Math.hypot(e.pos.x - w.x, e.pos.z - w.z) < .3) { w.t += 1 / 60; if (w.t > 4 && !w.f) { o.frozen++; w.f = 1; o.err ||= 'frozen ' + JSON.stringify([e.st, e.friend?.st, e.pos, e.goal, e.pathOk, e.req.live, e.down, e.stag, e.leapT, e.pathI, e.path]); } } else { w.x = e.pos.x; w.z = e.pos.z; w.t = 0; w.f = 0; } still.set(e, w); if (e.alive) st.set(e, [e.stats.stuck, e.stats.leaps]); }
        for (const c of D.covers) if (c.owner && (!c.owner.alive || c.owner.cover !== c)) o.owner++;
      } off.forEach(u => u?.()); for (const [a, b] of st.values()) { o.stuck += a; o.leaps += b; } o.seed = seed; o.ai = E.perf.ai; o.anim = E.perf.anim; return o;
    }, [seed, m]); seed = r.seed; for (const k in r) if (typeof r[k] === 'number' && k !== 'seed') tot[k] = /max|ai|anim/.test(k) ? Math.max(tot[k] || 0, r[k]) : (tot[k] || 0) + r[k]; if (r.err && !tot.err) { tot.err = r.err; console.log('minute', m, r.err); } if (Date.now() - t0 > 52000) { console.log('stopped after minute', m + 1, 'next seed', seed); break; }
  } console.log(JSON.stringify(tot), 'wall s', (Date.now() - t0) / 1000 | 0);
};
