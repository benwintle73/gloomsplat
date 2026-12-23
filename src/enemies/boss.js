// STAND-IN for the giant Gloom (creatures area replaces this). Interface: see docs/LEVEL2.md
import * as THREE from 'three';
export async function createBoss(G) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(2, 24, 16), new THREE.MeshStandardMaterial({ color: '#8d92a8' })); m.visible = false; G.scene.add(m); let hp = 1, on = false, t = 0;
  const c = new THREE.Vector3(), B = { pos: new THREE.Vector3(), get hp() { return hp; }, phase: 0, alive: false,
    spawn({ pos, phase = 0 }) { B.pos.set(...pos); B.phase = phase; hp = 1 - phase / 3; on = B.alive = m.visible = true; t = 0; G.events.emit('boss:wake', { pos: B.pos }); }, clear() { on = B.alive = m.visible = false; },
    damage(n) { if (!B.alive) return false; hp = Math.max(0, hp - n / 3000); const p = Math.min(2, (1 - hp) * 3 | 0); if (p > B.phase) { B.phase = p; G.events.emit('boss:phase', { phase: p }); G.events.emit('boss:call', { n: p }); } if (hp <= 0) { B.alive = false; G.events.emit('boss:rescued', { pos: B.pos }); return true; } return false; },
    raycast(o, d, max) { if (!B.alive) return null; c.copy(B.pos); c.y += 2; const b = (o.x - c.x) * d.x + (o.y - c.y) * d.y + (o.z - c.z) * d.z, q = o.distanceToSquared(c) - 4, D = b * b - q; if (D < 0) return null; const s = -b - Math.sqrt(D); if (s < 0 || s > max) return null; const point = o.clone().addScaledVector(d, s); return { enemy: B, part: 'torso', point, normal: point.clone().sub(c).normalize(), dist: s }; },
    update(dt) { if (!on) return; m.position.set(B.pos.x, 2, B.pos.z); if (!B.alive) return; const a = t; t += dt; if ((t / 5 | 0) > (a / 5 | 0)) G.combat.ring({ pos: B.pos, damage: 18 }); } };
  return B;
}
