// The heart of the game: the factory starts grey and colour comes back where you splat.
// A top-down mask (0 grey .. 1 full colour, half-metre cells) is painted here and read by every world material (see src/render).
import * as THREE from 'three';
export const MASK = { x0: -32, z0: -56, w: 128, h: 224, cell: .5 };
// zones by stage: the last creature in a zone sends a wave of colour through all of it
export const ZONES = { gate: [-32, 32, 37.5, 56], stacks: [-32, 32, 4, 37.5], plaza: [-32, 32, -28, 4], dock: [-32, 32, -56, -28] };
const { x0, z0, w: W, h: H, cell: C } = MASK;
export class Colour {
  constructor(G) {
    this.G = G; this.zones = G.layout.zones || ZONES; this.v = new Float32Array(W * H); this.px = new Uint8Array(W * H); this.waves = []; this.total = 0; this.dirty = true; this.shown = 0;
    const t = this.tex = new THREE.DataTexture(this.px, W, H, THREE.RedFormat, THREE.UnsignedByteType); t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.unpackAlignment = 1; t.needsUpdate = true;
    G.events.on('enemy:death', e => this.bloom(e.pos.x, e.pos.z, 6.5, 9)); G.events.on('impact', e => { if (e.source === 'player') this.bloom(e.point.x, e.point.z, .5 + (e.power || 1) * .35, 14); });
  }
  reset() { this.v.fill(0); this.px.fill(0); this.waves.length = 0; this.total = this.shown = 0; this.dirty = true; }
  bloom(x, z, r, speed = 9, zone = null) { if (this.waves.length < 40) this.waves.push({ x, z, r, s: speed, c: .2, zone }); }
  // colour a whole zone, spreading from a point
  flood(name, p) { const b = this.zones[name]; if (!b) return; this.bloom(p?.x ?? 0, p?.z ?? (b[2] + b[3]) / 2, 75, 24, b); this.G.events.emit('colour:flood', { zone: name, pos: p }); }
  fill(name) { const b = this.zones[name]; for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const x = x0 + (i + .5) * C, z = z0 + (j + .5) * C; if (x > b[0] && x < b[1] && z >= b[2] && z < b[3]) this.v[j * W + i] = 1; } this.dirty = true; }
  at(x, z) { const i = (x - x0) / C | 0, j = (z - z0) / C | 0; return i < 0 || j < 0 || i >= W || j >= H ? 0 : this.v[j * W + i]; }
  update(dt) {
    for (let n = this.waves.length - 1; n >= 0; n--) {
      const q = this.waves[n], prev = q.c; q.c = Math.min(q.r, q.c + q.s * dt); const R = q.c, b = q.zone, soft = b ? 3 : Math.min(1.6, q.r * .5), lo = Math.max(0, prev - soft - 1);
      const i0 = Math.max(0, (q.x - R - x0) / C | 0), i1 = Math.min(W - 1, (q.x + R - x0) / C + 1 | 0), j0 = Math.max(0, (Math.max(q.z - R, b ? b[2] : -99) - z0) / C | 0), j1 = Math.min(H - 1, (Math.min(q.z + R, b ? b[3] - .01 : 99) - z0) / C | 0);
      for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const dx = x0 + (i + .5) * C - q.x, dz = z0 + (j + .5) * C - q.z, d = Math.sqrt(dx * dx + dz * dz); if (d > R || (b && d < lo)) continue; const k = Math.min(1, (R - d) / soft), a = j * W + i; if (k > this.v[a]) this.v[a] = k; }
      this.dirty = true; if (q.c >= q.r) { if (b) for (let j = j0; j <= j1; j++) for (let i = 0; i < W; i++) this.v[j * W + i] = 1; this.waves.splice(n, 1); }
    }
    if (this.dirty) { this.dirty = false; let s = 0; for (let i = 0; i < W * H; i++) { this.px[i] = this.v[i] * 255; s += this.v[i]; } this.total = s / (W * H); this.tex.needsUpdate = true; }
    this.shown += (this.total - this.shown) * Math.min(1, dt * 3);
  }
}
