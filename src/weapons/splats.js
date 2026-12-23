import * as THREE from 'three';
import { clamp, rnd, smooth, upload } from './util.js'; import { keep } from './assets.js';
// Paint that stays. One merged mesh of quads, one lit glossy material, one procedural atlas (height -> normals, soft shade, contact shadow), so any number of
// splats is a single draw call. Quads are trimmed to the face of the box they hit so nothing hangs over an edge. The oldest ones shrink away as new ones land.
const TILES = 4, KINDS = { paint: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9], big: [8, 9, 3], goo: [10, 11], drip: [12, 13, 14, 15] };

function atlas(S) {
  const W = S * TILES, col = new Uint8Array(W * W * 4), nr = new Uint8Array(W * W * 4), h = new Float32Array(S * S); let seed = 11; const R = (a = 0, b = 1) => a + (seed = seed * 16807 % 2147483647) / 2147483647 * (b - a);
  const smin = (a, b, k) => { const q = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - q * q * k * .25; };
  for (let t = 0; t < TILES * TILES; t++) {
    const C = [], K = [], dots = []; // melted circles, capsules, loose dots
    if (t < 12) {
      const goo = t > 9, n = goo ? 6 : 6 + t % 5; C.push([0, 0, goo ? .36 : R(.25, .33)]); for (let i = 0; i < 3; i++) C.push([R(-.14, .14), R(-.14, .14), R(.16, .24)]); let a = R(0, 6.28);
      for (let i = 0; i < n; i++) { a += 6.283 / n * R(.72, 1.28); const l = R(.42, goo ? .58 : .76), e = R(.045, goo ? .13 : .10), c = Math.cos(a), s = Math.sin(a); K.push([0, 0, c * l, s * l, R(.10, .15), e * .55]); C.push([c * l, s * l, e]); if (!goo && R() < .75) { const m = Math.min(.90, l + R(.13, .24)), b = a + R(-.1, .1); dots.push([Math.cos(b) * m, Math.sin(b) * m, R(.018, .05)]); } }
      if (goo) for (let i = 0; i < 4; i++) dots.push([R(-.8, .8), R(-.8, .8), R(.02, .05)]);
    } else { const w = R(.18, .28); K.push([0, .86, R(-.08, .08), -.55, w, w * .72]); C.push([0, -.60, w * R(1.25, 1.6)], [0, .8, w * 1.5]); } // drips hang down the tile
    const E = t < 12 ? .10 : .2, ox = (t & 3) * S, oy = (t >> 2) * S;
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
      const u = (x + .5) / S * 2 - 1, v = 1 - (y + .5) / S * 2; let d = 9; for (const c of C) d = smin(d, Math.hypot(u - c[0], v - c[1]) - c[2], .13); for (const k of K) { const bx = k[2] - k[0], by = k[3] - k[1], q = clamp(((u - k[0]) * bx + (v - k[1]) * by) / (bx * bx + by * by)); d = smin(d, Math.hypot(u - k[0] - bx * q, v - k[1] - by * q) - (k[4] + (k[5] - k[4]) * q), .11); } for (const c of dots) d = Math.min(d, Math.hypot(u - c[0], v - c[1]) - c[2]);
      const q = clamp(-d / E), g = 1 - q; h[y * S + x] = Math.sqrt(1 - g * g) * E + clamp(-d - E) * .10; // rolled rim, gently domed middle
      const a = clamp(.5 - d * S * .5), bg = t < 12 ? 1 - a : 0, sh = bg && Math.exp(-Math.max(0, d) * 30) * .22, w = (1 - bg) * (.80 + .20 * smooth(q * 1.2)) * 255, o = ((oy + y) * W + ox + x) * 4; col[o] = w + 18 * bg; col[o + 1] = w + 16 * bg; col[o + 2] = w + 40 * bg; col[o + 3] = Math.max(a, sh * smooth((1 - Math.max(Math.abs(u), Math.abs(v))) * 9)) * 255;
    }
    const g = (a, b) => h[clamp(b, 0, S - 1) * S + clamp(a, 0, S - 1)]; for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const X = (g(x + 1, y) - g(x - 1, y)) * S * .30, Y = (g(x, y + 1) - g(x, y - 1)) * S * .30, l = 1 / Math.hypot(X, Y, 1), o = ((oy + y) * W + ox + x) * 4; nr[o] = (-X * l * .5 + .5) * 255; nr[o + 1] = (Y * l * .5 + .5) * 255; nr[o + 2] = (l * .5 + .5) * 255; nr[o + 3] = 255; }
  }
  return [col, nr].map((d, k) => { const t = new THREE.DataTexture(d, W, W); if (!k) t.colorSpace = THREE.SRGBColorSpace; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t; });
}

export function createSplats(G) {
  const N = G.mobile ? 150 : 320, [map, normalMap] = atlas(G.mobile ? 128 : 256), g = new THREE.BufferGeometry(), buf = s => new THREE.BufferAttribute(new Float32Array(N * 4 * s), s).setUsage(THREE.DynamicDrawUsage), P = buf(3), Nn = buf(3), Uv = buf(2), C = buf(3), ix = []; for (let i = 0; i < N; i++) ix.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3);
  g.setAttribute('position', P); g.setAttribute('normal', Nn); g.setAttribute('uv', Uv); g.setAttribute('color', C); g.setIndex(ix); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e4);
  const m = keep(new THREE.MeshStandardMaterial({ name: 'splats', map, normalMap, vertexColors: true, roughness: .17, metalness: 0, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -8 }));
  const mesh = new THREE.Mesh(g, m); mesh.name = 'splats'; mesh.frustumCulled = false; mesh.renderOrder = 1; mesh.receiveShadow = true; G.scene.add(mesh); const V = () => new THREE.Vector3(), rec = Array.from({ length: N }, () => ({ on: false, live: false, p: V(), x: V(), y: V(), s: 0, sy: 0, t: 0, x0: -1, x1: 1, y0: -1, y1: 1, die: -1, drip: false, len: 1 })); let head = 0, lo = N, hi = -1; const X = V(), Y = V(), n2 = V(), o = V(), hit = {}, UP = new THREE.Vector3(0, 1, 0);
  function write(i) { // quad corners for the current growth
    const q = rec[i], b = i * 4; let k, d = 1; if (q.drip) { const u = clamp(q.t / q.len); d = .12 + .88 * (1 - (1 - u) ** 2.5); k = clamp(q.t * 8); } else { const u = q.t / .2; k = u >= 1 ? 1 : u < .6 ? .25 + 1.35 * u : 1.06 - (u - .6) * .15; } if (q.t < 0) k = 0; if (q.die >= 0) k *= 1 - smooth(q.die / .5);
    for (let c = 0; c < 4; c++) { const u = c === 0 || c === 3 ? q.x0 : q.x1, v = c < 2 ? q.y0 : q.y1, su = u * q.s * k, sv = q.drip ? (v - 1) * .5 * d * k * q.sy : v * q.s * k; P.setXYZ(b + c, q.p.x + q.x.x * su + q.y.x * sv, q.p.y + q.x.y * su + q.y.y * sv, q.p.z + q.x.z * su + q.y.z * sv); } if (i < lo) lo = i; if (i > hi) hi = i;
  }
  function put(p, n, x, y, s, c, delay, tile, turn, drip, len, sy, clip) { // drip quads hang from p and are sy long
    const i = head, q = rec[i]; head = (head + 1) % N; const old = rec[(head + 9) % N]; if (old.on && old.die < 0) { old.die = 0; old.live = true; } q.on = q.live = true; q.die = -1; q.t = -delay; q.drip = drip; q.len = len; q.sy = sy; q.s = s; q.x.copy(x); q.y.copy(y); q.p.copy(p).addScaledVector(n, .010 + (i % 16) * .0006); q.x0 = q.y0 = -1; q.x1 = q.y1 = 1; if (clip) { q.x0 = clip[0]; q.x1 = clip[1]; q.y0 = clip[2]; q.y1 = clip[3]; }
    const v = .92 + Math.random() * .16, b = i * 4, tx = tile & 3, ty = tile >> 2, f = turn & 4 ? -1 : 1; for (let k = 0; k < 4; k++) { let u = (k === 0 || k === 3 ? q.x0 : q.x1) * f, w = k < 2 ? q.y0 : q.y1; for (let r = turn & 3; r > 0; r--) { const a = u; u = -w; w = a; } Uv.setXY(b + k, (tx + .5 + u * .496) / TILES, (ty + .5 - w * .496) / TILES); Nn.setXYZ(b + k, n.x, n.y, n.z); C.setXYZ(b + k, c[0] * v, c[1] * v, c[2] * v); } write(i);
  }
  const clip = [0, 0, 0, 0], pick = a => a[Math.random() * a.length | 0];
  function add(p, n, size, c, delay, kind, big) { // size: diameter of the paint, metres
    const wall = Math.abs(n.y) < .5, s = size * .68; let cl = null; n2.copy(n).negate(); const h = G.physics.raycast(o.copy(p).addScaledVector(n, .04), n2, .1, hit), B = h && h.box && h.box.hx !== undefined ? h.box : null;
    if (wall) { X.crossVectors(UP, n).normalize(); Y.copy(UP); } else if (B) { X.set(B.c, 0, -B.s); Y.crossVectors(n, X); } else { const a = Math.random() * 6.283; X.set(Math.cos(a), 0, Math.sin(a)); Y.crossVectors(n, X); }
    if (B) { const e = .075, half = v => Math.abs(v.x * B.c - v.z * B.s) * B.hx + Math.abs(v.y) * B.hy + Math.abs(v.x * B.s + v.z * B.c) * B.hz; o.set(p.x - B.x, p.y - B.y, p.z - B.z); const hx = half(X) - e, hy = half(Y) - e, ox = o.dot(X), oy = o.dot(Y); clip[0] = clamp((-hx - ox) / s, -1, 0); clip[1] = clamp((hx - ox) / s, 0, 1); clip[2] = clamp((-hy - oy) / s, -1, 0); clip[3] = clamp((hy - oy) / s, 0, 1); if (clip[1] - clip[0] < .3 || clip[3] - clip[2] < .3) return; cl = clip; }
    if (wall && size > .42 && Math.random() < (kind === 'goo' ? .95 : .7)) for (let j = size > .7 ? 2 : 1; j--;) { const below = B ? p.y - (B.y - B.hy) : p.y, L = Math.min(below * .9, size * rnd(.5, 1.25)), w = size * rnd(.055, .10), dx = rnd(size * .24); if (L > .15 && (!cl || (dx > cl[0] * s + w && dx < cl[1] * s - w))) put(o.copy(p).addScaledVector(X, dx).addScaledVector(Y, -size * .10), n, X, Y, w, c, delay + rnd(.08, .3), pick(KINDS.drip), 0, true, rnd(1.2, 2.6), L); }
    put(p, n, X, Y, s, c, delay, pick(kind === 'goo' ? KINDS.goo : big ? KINDS.big : KINDS.paint), Math.random() * 8 | 0, false, 0, 0, cl);
  }
  const sets = [[P, 3], [Nn, 3], [Uv, 2], [C, 3]];
  function update(dt) {
    for (let i = 0; i < N; i++) { const q = rec[i]; if (!q.live) continue; q.t += dt; if (q.die >= 0) { q.die += dt; if (q.die > .5) q.on = q.live = false; } else if (q.t > (q.drip ? q.len : .22)) q.live = false; write(i); }
    if (hi >= 0) { for (const [a, s] of sets) upload(a, lo * 4 * s, (hi - lo + 1) * 4 * s); lo = N; hi = -1; }
  }
  return { add, update, mesh, capacity: N };
}
