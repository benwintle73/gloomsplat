// Frame: creature shadow map -> world (HDR, MSAA) -> AO -> first-person kit -> bloom -> tone. See docs/RENDER.md.
import * as THREE from 'three';
import { U, makeNoise, setMood, mood } from './shader.js';
import { createSun } from './sun.js';
import { createSky } from './sky.js';
import { createPost } from './post.js';
import { Governor, TIERS } from './quality.js';
export async function createLighting(G) {
  const { renderer: R, scene, viewScene } = G; R.toneMapping = THREE.NoToneMapping; R.shadowMap.enabled = false; R.info.autoReset = false; R.setPixelRatio(1); R.setClearColor(0xdfeefa, 1); R.autoClear = false;
  setMood(G.layout.id); U.uNoise.value = makeNoise(); scene.fog = new THREE.FogExp2(0xd8ecff, .0042); scene.background = viewScene.background = null; scene.environment = viewScene.environment = null;
  const sun = createSun(G), sky = createSky(G), post = createPost(G); sun.colour(0); sun.bake();
  let Wd = innerWidth, Hd = innerHeight, tier = 'high', scale = 1, calls = 0, tris = 0; const fogGrey = new THREE.Color(0xe2e4ec), fogBlue = new THREE.Color(mood.fog);
  const sized = () => { const q = TIERS[tier]; post.resize(Wd, Hd, scale * q.scale * Math.min(1, Math.sqrt(q.maxPx / (Wd * Hd))), q.samples, q.ao); };
  function apply(t, s) { tier = t; scale = s; const q = TIERS[t]; U.uTier.value.set(q.taps, q.lip, 0, 0); sun.setLive(q.dyn); sized(); }
  const gov = new Governor(R.getContext(), apply, G.mobile), inv = new THREE.Matrix4(); G.events.on('settings', e => { if (e.key === 'quality') gov.set(G.settings.quality); });
  function render(dt) {
    U.uTime.value = (U.uTime.value + dt) % 3600; R.info.reset(); gov.begin(); const C = G.camera, V = G.viewCamera;
    scene.updateMatrixWorld(); sun.colour(dt); sun.flashes(dt); sky.update(); scene.fog.color.lerpColors(fogGrey, fogBlue, U.uShown.value); sun.shadows();
    U.uVM.value = 0; U.uToWorld.value.copy(C.matrixWorld); scene.matrixWorldAutoUpdate = false; post.main.resolveDepthBuffer = post.ao; R.setRenderTarget(post.main); R.clear(); R.render(scene, C); scene.matrixWorldAutoUpdate = true;
    post.main.resolveDepthBuffer = false; post.occlude();
    // the first-person kit lives in its own space: place it in the world so sun, rooms and flashes agree
    U.uVM.value = 1; V.updateMatrixWorld(); U.uToWorld.value.multiplyMatrices(C.matrixWorld, inv.copy(V.matrixWorldInverse)).multiply(V.matrixWorld); R.setRenderTarget(post.main); R.clearDepth(); R.render(viewScene, V); U.uVM.value = 0;
    post.finish(dt || .016); gov.end(); gov.frame(G.time.raw); calls = R.info.render.calls; tris = R.info.render.triangles;
  }
  // Compiles every program the game can reach while the loading bar moves, then draws one small hidden frame with everything visible.
  async function warmup(progress = () => { }) {
    const T0 = performance.now(), tick = () => new Promise(r => setTimeout(r, 0)); let spawned = false; try { if (!G.enemies.list.length) { G.enemies.spawn({ pos: [0, 0, 49], yaw: 0, squad: 'warm', mode: 'guard' }); spawned = true; } } catch (e) { console.log('warmup: creature spawn skipped', e.message); }
    const undo = [], force = () => { for (const s of [scene, viewScene]) s.traverse(o => { const v = o.visible, f = o.frustumCulled; undo.push(() => { o.visible = v; o.frustumCulled = f; }); o.visible = true; o.frustumCulled = false; }); };
    const seen = new Set(), jobs = []; for (const [s, c] of [[scene, G.camera], [viewScene, G.viewCamera]]) s.traverse(o => { if (!o.material) return; const k = [].concat(o.material).map(m => m.uuid).join() + !!o.isInstancedMesh + !!o.isSkinnedMesh + !!o.instanceColor + Object.keys(o.geometry.attributes).join(); if (!seen.has(k)) { seen.add(k); jobs.push([o, c, s]); } });
    force(); R.setRenderTarget(post.main); let n = 0; const wait = [];
    try { for (const [o, c, s] of jobs) { const kids = o.children; o.children = []; try { wait.push(R.compileAsync(o, c, s)); } finally { o.children = kids; } if (++n % 4 === 0) { progress(.4 * n / jobs.length); await tick(); } } await Promise.race([Promise.all(wait), new Promise(r => setTimeout(r, 20000))]); } catch (e) { console.log('warmup compile', e.message); }
    // drivers finish linking on first use: do that here, a few at a time
    const ps = R.info.programs.slice(); for (let i = 0; i < ps.length; i++) { ps[i].getUniforms(); if (i % 2) { progress(.4 + .5 * i / ps.length); await tick(); } }
    const w = Wd, h = Hd, t = tier, s = scale; Wd = 64; Hd = 36; apply('high', 1); sun.bake(); sun.flash({ pos: G.camera.position, intensity: .01, dur: .02 }); render(.016); for (const u of undo) u(); Wd = w; Hd = h; apply(t, s); if (spawned) G.enemies.clear(); progress(1);
    api.warm = { total: Math.round(performance.now() - T0), materials: jobs.length, programs: R.info.programs.length };
  }
  gov.set(G.settings.quality);
  const api = { render, warmup, resize(w, h) { Wd = w; Hd = h; R.setSize(w, h, false); sized(); }, flash: sun.flash, setQuality: q => gov.set(q), stats: () => `${post.size[0]}x${post.size[1]} ${Math.round(scale * 100)}% ${gov.auto ? 'auto:' : ''}${tier}  ${calls} draws  ${(tris / 1e6).toFixed(2)}M tris${gov.gpu ? '  gpu ' + gov.gpu.toFixed(1) + ' ms' : ''}`, U, sun, sky, post, gov, rebake: sun.bake };
  return api;
}
