// Sun shadows (one cached map of the whole world + a small live map around the player), map occlusion, the colour mask with its freshness, flash lights.
import * as THREE from 'three';
import { U, NF, SUN_DIR, mood } from './shader.js';
const STATIC = 10, LIVE = 11; // layers
export function createSun(G) {
  const L = mood.live, R = G.renderer, lvl = G.level.group, V = THREE.Vector3, bias = new THREE.Matrix4().set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1);
  const target = (w, h) => { const d = new THREE.DepthTexture(w, h, THREE.UnsignedShortType); d.compareFunction = THREE.LessEqualCompare; d.minFilter = d.magFilter = THREE.LinearFilter; return new THREE.WebGLRenderTarget(w, h, { depthTexture: d, format: THREE.RedFormat, generateMipmaps: false }); };
  const stat = target(G.mobile ? 1536 : 2048, G.mobile ? 3072 : 4096), live = target(1024, 1024); U.uSunS.value = stat.depthTexture; U.uSunD.value = live.depthTexture;
  const depth = new THREE.MeshDepthMaterial({ colorWrite: false, polygonOffset: true, polygonOffsetFactor: 1.6, polygonOffsetUnits: 2, side: THREE.DoubleSide });
  const camS = new THREE.OrthographicCamera(), camD = new THREE.OrthographicCamera(-L, L, L, -L, 1, 90); camS.layers.set(STATIC); camD.layers.set(LIVE);
  // both cameras share an orientation: light-space up = north
  for (const c of [camS, camD]) { c.up.set(0, 0, -1); c.position.copy(SUN_DIR); c.lookAt(0, 0, 0); c.updateMatrixWorld(); }
  { let lo = new V(1e9, 1e9, 1e9), hi = new V(-1e9, -1e9, -1e9); const p = new V(), q = camS.quaternion.clone().invert(); for (const x of [-32, 32]) for (const y of [-2.5, 17]) for (const z of [-76, 57]) { p.set(x, y, z).applyQuaternion(q); lo.min(p); hi.max(p); }
    camS.left = lo.x; camS.right = hi.x; camS.bottom = lo.y; camS.top = hi.y; camS.position.set(0, 0, 0); camS.near = -hi.z - 5; camS.far = -lo.z + 5; camS.updateProjectionMatrix(); camS.updateMatrixWorld(); }
  const mat = (c, u) => u.value.multiplyMatrices(bias, c.projectionMatrix).multiply(c.matrixWorldInverse);
  const pass = (rt, cam) => { const s = G.scene, m = s.overrideMaterial, bg = s.background, auto = s.matrixWorldAutoUpdate; s.overrideMaterial = depth; s.background = null; s.matrixWorldAutoUpdate = false; R.setRenderTarget(rt); R.clear(); R.render(s, cam); s.overrideMaterial = m; s.background = bg; s.matrixWorldAutoUpdate = auto; };
  // parts of the level that the claw moves belong to the live map
  const moving = new Set(); if (G.level.setCrane) { const a = new Map(); G.level.setCrane(0); lvl.updateMatrixWorld(true); lvl.traverse(o => a.set(o, o.matrixWorld.clone())); G.level.setCrane(1); lvl.updateMatrixWorld(true); lvl.traverse(o => { if (o.isMesh && a.has(o) && !a.get(o).equals(o.matrixWorld)) moving.add(o); }); G.level.setCrane(0); lvl.updateMatrixWorld(true); }
  function bake() { lvl.updateMatrixWorld(true); lvl.traverse(o => { if (!o.isMesh) return; const live = moving.has(o) || o.userData.moves; o.layers.disable(STATIC); o.layers.disable(LIVE); if (o.castShadow) o.layers.enable(live ? LIVE : STATIC); }); pass(stat, camS); mat(camS, U.uSunSM); U.uSunPx.value.x = 1 / stat.width; U.uSunPx.value.y = 1 / stat.height; }
  let tick = 0; const c = new V(), q = camD.quaternion.clone(), qi = q.clone().invert();
  function flag() { for (const o of G.scene.children) if (o !== lvl) o.traverse(m => { if (m.isMesh && m.castShadow) m.layers.enable(LIVE); }); }
  function shadows() {
    if (tick++ % 20 === 0) flag(); const f = G.player.forward, p = G.camera.position, k = Math.hypot(f.x, f.z) || 1; c.set(p.x + f.x / k * mood.ahead, 1, p.z + f.z / k * mood.ahead).applyQuaternion(qi);
    const t = 2 * L / live.width; c.x = Math.round(c.x / t) * t; c.y = Math.round(c.y / t) * t; c.z += 45; camD.position.copy(c.applyQuaternion(q)); camD.updateMatrixWorld(); pass(live, camD); mat(camD, U.uSunDM); U.uSunPx.value.z = U.uSunPx.value.w = 1 / live.width;
  }
  // ---- occlusion: footprint heights of layout boxes, blurred twice (contact, lane)
  { const W = 256, H = 448, h = new Float32Array(W * H); for (const b of G.layout.boxes) { if (b.y - b.hy > .4 || b.see) continue; const cs = Math.cos(b.yaw), sn = Math.sin(b.yaw), r = Math.hypot(b.hx, b.hz), top = Math.min(12, b.y + b.hy);
      for (let j = Math.max(0, (b.z - r + 56) * 4 | 0); j < Math.min(H, (b.z + r + 56) * 4 + 1); j++) for (let i = Math.max(0, (b.x - r + 32) * 4 | 0); i < Math.min(W, (b.x + r + 32) * 4 + 1); i++) { const x = (i + .5) / 4 - 32 - b.x, z = (j + .5) / 4 - 56 - b.z; if (Math.abs(x * cs - z * sn) < b.hx + .1 && Math.abs(x * sn + z * cs) < b.hz + .1) h[j * W + i] = Math.max(h[j * W + i], top); } }
    const blur = (s, r) => { for (let n = 0; n < 2; n++) for (const [A, B, da, db] of [[H, W, W, 1], [W, H, 1, W]]) { const o = new Float32Array(W * H); for (let a = 0; a < A; a++) { let t = 0; for (let b = -r; b <= r; b++) t += s[a * da + Math.min(B - 1, Math.max(0, b)) * db]; for (let b = 0; b < B; b++) { o[a * da + b * db] = t / (2 * r + 1); t += s[a * da + Math.min(B - 1, b + r + 1) * db] - s[a * da + Math.max(0, b - r) * db]; } } s = o; } return s; };
    const a = blur(h, 1), b = blur(h, 6), d = new Uint8Array(W * H * 2); for (let i = 0; i < W * H; i++) { d[i * 2] = Math.min(255, a[i] / 12 * 255); d[i * 2 + 1] = Math.min(255, b[i] / 12 * 255); }
    const t = new THREE.DataTexture(d, W, H, THREE.RGFormat); t.minFilter = t.magFilter = THREE.LinearFilter; t.unpackAlignment = 1; t.needsUpdate = true; U.uOcc.value = t; }
  // ---- interiors: assembly hall, tunnel, booth. Sizes follow the layout.
  { const B = G.layout.boxes, hull = (kinds, soft) => { const l = B.filter(b => kinds.includes(b.kind)); if (!l.length) return [new THREE.Vector4(0, 0, -9, -9), new THREE.Vector4(-99, 1)]; const x0 = Math.min(...l.map(b => b.x - b.hx)), x1 = Math.max(...l.map(b => b.x + b.hx)), z0 = Math.min(...l.map(b => b.z - b.hz)), z1 = Math.max(...l.map(b => b.z + b.hz)); return [new THREE.Vector4((x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) / 2, (z1 - z0) / 2), new THREE.Vector4(Math.max(...l.map(b => b.y + b.hy)) - .05, soft, 0, 0)]; };
    [...hull(['warehouse'], 1.6), ...hull(['openWall', 'openRoof'], .7), ...hull(['hutWall', 'hutRoof'], .5)].forEach((v, i) => U.uRoom.value[i].copy(v)); }
  // ---- mask: r = colour, g = how freshly painted (drives the wet look, dries in about a second)
  const M = G.colour.tex.image, n = M.width * M.height, px = new Uint8Array(n * 2), prev = new Float32Array(n), fr = new Float32Array(n), mask = new THREE.DataTexture(px, M.width, M.height, THREE.RGFormat); mask.minFilter = mask.magFilter = THREE.LinearFilter; mask.unpackAlignment = 1; mask.needsUpdate = true; U.uMask.value = mask;
  let ver = -1, wet = false, acc = 0;
  function colour(dt) {
    U.uShown.value = G.colour.shown; acc += dt; const moved = ver !== G.colour.tex.version; if (!moved && !(wet && acc > .03)) return; ver = G.colour.tex.version; const v = G.colour.v, k = Math.exp(-acc * 1.9); acc = 0; wet = false;
    for (let i = 0; i < n; i++) { const a = v[i], d = a - prev[i]; let f = fr[i] * k; if (d > .001) f = Math.min(1, f + d * 1.6); else if (d < 0) f = 0; if (f < .012) f = 0; else wet = true; prev[i] = a; fr[i] = f; px[i * 2] = a * 255; px[i * 2 + 1] = f * 255; } mask.needsUpdate = true;
  }
  // ---- flashes: {pos, color, intensity, dur}
  const fl = Array.from({ length: NF }, () => ({ t: 1, d: 1, k: 0, p: new V(), c: new THREE.Color() }));
  function flash({ pos, color = '#fff', intensity = 1, dur = .1 }) { let b = fl[0]; for (const f of fl) if (f.d - f.t < b.d - b.t) b = f; b.t = 0; b.d = dur; b.k = intensity; b.p.set(pos.x ?? pos[0], pos.y ?? pos[1], pos.z ?? pos[2]); b.c.set(color); }
  function flashes(dt) { let i = 0; for (const f of fl) { if (f.t >= f.d) continue; const k = f.k * (1 - f.t / f.d) ** 2; U.uFP.value[i].set(f.p.x, f.p.y, f.p.z, 3 + Math.min(6, f.k * .4)); U.uFC.value[i].set(f.c.r * k, f.c.g * k, f.c.b * k, 1); i++; f.t += dt; } U.uFN.value = i; }
  return { bake, shadows, colour, flash, flashes, live, setLive(s) { if (live.width !== s) live.setSize(s, s); } };
}
