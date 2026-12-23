// Glooms and Glows: pool, spawning, hit shapes, per-frame update. Thinking is in ai.js and friend.js, acting in pose.js and clips.js, looks in look.js.
import * as THREE from 'three';
import { loadRig, Body, B } from './rig.js';
import { Animator } from './pose.js';
import { Nav } from './nav.js';
import { Director, Enemy, TUNE, tune, updateFriend } from './ai.js';
import { celebrate, leave } from './friend.js';
const POOL = 16, FRIENDS = 8, LOD_NEAR = 11;
// hit shapes in creature space: [bone, offset, radius, part]. Body first; small hands, feet and ears last.
const HIT = [[B.hips, [0, .13, .01], .335, 'torso'], [B.belly, [0, .02, 0], .345, 'torso'], [B.head, [0, .15, -.02], .325, 'head'], [B.head, [0, .02, -.04], .315, 'torso'], [B.handL, [-.05, 0, 0], .105, 'limb'], [B.handR, [.05, 0, 0], .105, 'limb'], [B.footL, [0, 0, -.05], .13, 'limb'], [B.footR, [0, 0, -.05], .13, 'limb'], [B.earL1, [-.05, 0, 0], .11, 'limb'], [B.earR1, [.05, 0, 0], .11, 'limb'], [B.earL2, [-.03, -.05, 0], .11, 'limb'], [B.earR2, [.03, -.05, 0], .11, 'limb'], [B.top2, [0, .03, 0], .08, 'limb'], [B.tail1, [0, 0, .04], .11, 'limb']].map(([b, o, r, p]) => ({ b, o: new THREE.Vector3(...o), r, p }));

export async function createEnemies(G) {
  tune(G); G.events.on('settings', () => tune(G));
  const rig = await loadRig(G), nav = new Nav(G), dir = new Director(G, nav), pool = [], list = [], V = () => new THREE.Vector3(), lo = V(), ld = V(), c = V(), hn = V(), cam = V();
  for (let i = 0; i < POOL; i++) { // park everyone in front of the start camera so warmup compiles their shader; hidden again on first use
    const body = new Body(rig, G.scene), anim = new Animator(body), e = new Enemy(dir, body, anim); e.id = i; pool.push(e); body.setKind(i % 3); e.kind = i % 3; e.pos.set(-6 + (i % 8) * 1.4, 0, 30 - (i / 8 | 0) * 2); anim.reset(e.pos, 0, e.kind); anim.update(e.inp, 1 / 60); body.show(i & 1); }
  let warm = true; const wake = () => { if (!warm) return; warm = false; for (const e of pool) if (e.free) e.body.show(-1); };
  dir.list = list; const rm = e => { const i = list.indexOf(e); if (i >= 0) list.splice(i, 1); e.free = true; e.alive = false; e.friend = null; e.leaveCover(); dir.shoot.delete(e); e.body.show(-1); e.goal = null; e.cancelPath(); e.req.dead = !!e.req.live; };
  const friends = () => list.filter(e => e.friend);
  G.events.on('mission:win', () => { for (const e of list) celebrate(e, 6); api.party = 6; }); G.events.on('player:damage', () => { let b = null, bd = 1e9; for (const e of list) if (e.alive && e.alerted && !e.down && e.charge <= 0 && !e.anim.playing()) { const d = e.pos.distanceTo(G.player.pos); if (d < bd) { bd = d; b = e; } } if (b && bd < 25) { dir.bark(b, 'taunt', 1.5); b.anim.play('giggle'); } });
  const api = {
    list, dir, nav, rig, pool, TUNE, party: 0, perf: { ai: 0, anim: 0 },
    spawn(o) {
      wake(); let e = pool.find(q => q.free && !q.req.live) || pool.find(q => q.free); if (!e) { e = friends().sort((x, y) => x.friend.life - y.friend.life)[0] || list[0]; rm(e); }
      const p = G.player.pos; dir.player.x = p.x; dir.player.z = p.z; e.init(o); list.push(e); e.anim.update(e.inp, 1 / 60); e.body.show(1); return e;
    },
    clear() { wake(); for (let i = list.length - 1; i >= 0; i--) rm(list[i]); dir.reset(); },
    // nearest living creature along a ray (d normalised). Generous by a few centimetres, more so on easy and far away.
    raycast(o, d, max = 200) {
      let best = max, hit = null, part = null; const pad = G.settings.difficulty === 'easy' ? .05 : .02;
      for (const e of list) {
        if (!e.alive) continue; const M = e.body.matrix.elements, cx = M[12] - o.x, cy = M[13] + .6 - o.y, cz = M[14] - o.z, t = cx * d.x + cy * d.y + cz * d.z; if (t < -1.2 || t - 1.2 > best || cx * cx + cy * cy + cz * cz - t * t > 1.3) continue;
        // test in creature space: squash and spin come for free, and t stays in world units because d is not renormalised
        lo.copy(o).applyMatrix4(e.body.inverse); ld.copy(d).transformDirection(e.body.inverse); const k = scaleOf(e.body.inverse, d), grow = pad + Math.min(.03, t * .001);
        for (const h of HIT) {
          const P = e.body.P[h.b]; c.copy(h.o).applyQuaternion(e.body.Q[h.b]).add(P); const x = lo.x - c.x, y = lo.y - c.y, z = lo.z - c.z, b = x * ld.x + y * ld.y + z * ld.z, r = h.r + grow, q = x * x + y * y + z * z - r * r, D = b * b - q; if (D < 0) continue; const s = (-b - Math.sqrt(D)) / k; if (s < 0 || s >= best) continue;
          best = s; hit = e; part = h.p; hn.set(x + ld.x * s * k, y + ld.y * s * k, z + ld.z * s * k).normalize().transformDirection(e.body.matrix);
        }
      }
      return hit ? { enemy: hit, part, dist: best, point: o.clone().addScaledVector(d, best), normal: hn.clone() } : null;
    },
    update(dt) {
      wake(); if (!(dt > 0)) return; const T = performance.now(), p = G.player; dir.update(dt); if (dir.known || list.length) nav.see(p.pos.x, dir.player.eye, p.pos.z, 500); nav.update(420); let n = 0; if (api.party > 0) { api.party -= dt; for (const e of list) if (e.friend && !e.friend.party && api.party > 1) celebrate(e, api.party); }
      for (const e of list) if (e.alive) e.update(dt); else n++; if (n > FRIENDS) { let old = null; for (const e of list) if (e.friend && e.friend.st !== 'pop' && e.friend.life > 0 && (!old || e.friend.life < old.friend.life)) old = e; let going = 0; for (const e of list) if (e.friend && e.friend.life <= 0) going++; if (old && n - going > FRIENDS) leave(old); }
      for (let i = list.length - 1; i >= 0; i--) if (list[i].friend) updateFriend(list[i], dt, rm); const T1 = performance.now(); G.camera.getWorldPosition(cam);
      for (const e of list) { const d = cam.distanceTo(e.pos) * (G.camera.fov / 78); e.anim.far = Math.min(1, Math.max(0, (d - 11) / 16)); e.anim.update(e.inp, dt); // far away: eyes a little bigger and brighter
        e.body.show(d < (G.mobile ? 6 : LOD_NEAR) + (e.body.lod === 0 ? 1.5 : 0) ? 0 : 1); }
      api.perf.ai += (T1 - T - api.perf.ai) * .05; api.perf.anim += (performance.now() - T1 - api.perf.anim) * .05;
    },
  };
  function scaleOf(m, d) { const e = m.elements; return Math.hypot(e[0] * d.x + e[4] * d.y + e[8] * d.z, e[1] * d.x + e[5] * d.y + e[9] * d.z, e[2] * d.x + e[6] * d.y + e[10] * d.z); }
  return api;
}
