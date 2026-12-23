// The giant claw machine: beam (x), cart (z), curly cable, a four-finger claw that lowers the Rainbow Engine on to its cradle, lets go and lifts away.
import * as THREE from 'three';
const RAIL = 16.3, GRIP = 3.35, ss = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export function createCrane(layout, { beam, cart, cable, hub, finger, engine, fan }) {
  const g = new THREE.Group(), claw = new THREE.Group(), load = new THREE.Group(), { from: F, to: T } = layout.crane.load, arms = []; g.name = 'claw';
  for (const a of [35, 145, 215, 325]) { const y = new THREE.Group(), h = finger.clone(); y.rotation.y = a * Math.PI / 180; h.position.set(.62, -.1, 0); y.add(h); claw.add(y); arms.push(h); }
  claw.add(hub); load.add(engine, fan); fan.position.set(0, 1.45, 2.95); g.add(beam, cart, cable, claw, load);
  let t = 0, time = 0, sway = 0;
  const pose = () => {
    const k = ss(.03, .46, t), x = F[0] + (T[0] - F[0]) * k, z = F[2] + (T[2] - F[2]) * ss(.08, .42, t), y = F[1] + (T[1] - F[1]) * ss(.38, .9, t), open = ss(.92, .955, t), lift = ss(.955, 1, t) * 5.5, a = sway * (1 - ss(.72, .9, t)) * .07;
    const sx = x + Math.sin(time * 1.1) * a, sz = z + Math.sin(time * .8 + 1) * a * .6, top = y + GRIP + lift; beam.position.x = x; cart.position.set(x, RAIL, z); load.position.set(sx, y, sz); load.rotation.z = Math.sin(time * 1.1 + .5) * a * .25; claw.position.set(sx, top, sz);
    for (const h of arms) h.rotation.z = .1 + open * .62; cable.position.set((x + sx) / 2, top + .9, (z + sz) / 2); cable.scale.y = RAIL + .5 - top - .9;
  };
  pose(); return { group: g, fan, set(v) { t = Math.min(1, Math.max(0, v)); sway = t > .02 && t < .98 ? 1 : .4; pose(); }, update(dt) { time += dt; fan.rotation.z -= dt * (t >= .95 ? 7 : 1.2); if (t < .95) pose(); } };
}
