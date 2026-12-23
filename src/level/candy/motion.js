// Everything that moves in Candy Kingdom. State is read from G.mission each frame, so checkpoints and restarts always look right. Nothing is allocated per frame.
import * as THREE from 'three';
const GUMS = ['#ff4f7d', '#ffd23c', '#37d6a0', '#9a6bf5', '#ff962b', '#45cdf0', '#ffffff'];
export function createMotion(G, { parts, part, M, group }) {
  const { layout } = G, D = new THREE.Object3D(), col = new THREE.Color(), find = k => layout.boxes.filter(b => b.kind === k), T = THREE.MathUtils;
  const inst = (name, n, mat = 'gloss', { cast = true, live = true, m = M[mat] } = {}) => { const o = new THREE.InstancedMesh(parts[name][mat], m, n); o.name = name; o.castShadow = cast; o.receiveShadow = true; o.frustumCulled = false; o.userData.moves = live; o.instanceMatrix.setUsage(THREE.DynamicDrawUsage); group.add(o); return o; };
  const set = (o, i) => { D.updateMatrix(); o.setMatrixAt(i, D.matrix); }, place = (x, y, z, rx = 0, ry = 0, rz = 0, s = 1) => { D.position.set(x, y, z); D.rotation.set(rx, ry, rz, 'YXZ'); D.scale.setScalar(s); }, done = o => { o.instanceMatrix.needsUpdate = true; };
  // ---- lollipop trees sway in the plane of the disc, so they stay true to the shadow map; their long shadows are baked once from the resting pose
  const trees = find('lolly'), wood = [0, 1, 2, 3].map(v => inst('m_lolly' + v, trees.filter((_, i) => i % 4 === v).length, 'gloss', { live: false }));
  const sway = t => { trees.forEach((b, i) => { const s = b.hy * 2 / 7, a = Math.sin(t * .8 + i * 1.9) * .016 + Math.sin(t * 1.7 + i) * .006; place(b.x, 0, b.z, 0, (i * 2.4) % 1.1 - .55, a, s); D.scale.set(Math.min(1.05, s), s, Math.min(1.05, s)); set(wood[i % 4], i >> 2); }); wood.forEach(done); }; sway(0);
  // ---- jelly trampolines
  const pads = layout.pads, jel = inst('m_jelly', pads.length, 'jelly', { cast: false }), arr = inst('m_arrow', pads.length * 2, 'jelly', { cast: false }), kick = pads.map(() => 9);
  G.events.on('pad:bounce', e => { const i = pads.indexOf(e.pad); if (i >= 0) kick[i] = 0; });
  // ---- gumball machines
  const mach = layout.machines, PER = G.mobile ? 20 : 34, POP = 14, balls = inst('m_gum', mach.length * PER, 'gloss', { cast: false }), pops = inst('m_gum', POP * mach.length, 'gloss'), dials = inst('m_dial', mach.length), stars = inst('m_star', mach.length), glass = new THREE.InstancedMesh(new THREE.SphereGeometry(1.06, ...(G.mobile ? [16, 10] : [24, 14])), M.glass, mach.length), rest = [], on = mach.map(() => 0), popT = mach.map(() => 9);
  const lamps = mach.map(() => { const m = M.tinted('glow', 'candy_lamp'); return inst('m_bulb', 20, 'glow', { cast: false, m }); });
  mach.forEach(({ p }, k) => { place(p[0], 2.92, p[2]); D.updateMatrix(); glass.setMatrixAt(k, D.matrix); for (let i = 0; i < 20; i++) { const a = i / 20 * Math.PI * 2, up = i % 2; place(p[0] + Math.cos(a) * (up ? .87 : .93), up ? 3.86 : 1.93, p[2] + Math.sin(a) * (up ? .87 : .93)); set(lamps[k], i); } lamps[k].computeBoundingSphere(); });
  glass.name = 'globe'; glass.renderOrder = 2; glass.frustumCulled = false; group.add(glass);
  // resting pile: pack balls from the bottom of the globe upward
  { const R = .86; for (let y = -R + .02; rest.length < PER && y < .5; y += .26) { const r = Math.sqrt(Math.max(0, R * R - y * y)), rings = Math.max(1, Math.round(r / .33)); for (let j = 0; j < rings && rest.length < PER; j++) { const q = r * (1 - j / rings), n = Math.max(1, Math.floor(q * 2 * Math.PI / .35)); for (let i = 0; i < n && rest.length < PER; i++) { const a = i / n * 6.283 + y * 5 + j; rest.push([Math.cos(a) * q * .94, y, Math.sin(a) * q * .94]); } } } while (rest.length < PER) rest.push([0, -.3, 0]); }
  for (let i = 0; i < mach.length * PER; i++) balls.setColorAt(i, col.set(GUMS[(i * 3 + (i / PER | 0)) % 7])); for (let i = 0; i < POP * mach.length; i++) pops.setColorAt(i, col.set(GUMS[i % 7]));
  G.events.on('machine:on', e => { popT[e.n] = 0; });
  // ---- castle targets and gate
  const nT = layout.targets.length, tg = [], fold = new Float32Array(nT);
  for (let i = 0; i < nT; i++) { const g = new THREE.Group(), arm = part('m_target'), fill = part('m_fill'), m = M.tinted('keep', 'candy_target', true); for (const q of [arm, fill]) q.traverse(o => { if (o.isMesh) o.material = m; }); fill.position.set(0, layout.targets[i].r, .235); arm.add(fill); g.add(arm); g.scale.setScalar(layout.targets[i].r / 1.05); group.add(g); tg.push({ g, arm, fill, m }); }
  const gate = part('m_gate'), door = layout.doors[0]; gate.position.set(door.x, 0, door.z); group.add(gate); let lift = 0, vel = 0;
  // ---- golden sweets with a glint
  const sw = layout.sweets, gold = inst('m_sweet', sw.length, 'gold'), got = sw.map(() => 0), gm = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { t: { value: 0 } }, vertexShader: 'attribute vec4 at; uniform float t; varying vec2 q; varying float k; void main(){ q = position.xy; k = at.w; vec4 p = viewMatrix * modelMatrix * vec4(at.xyz, 1.); float a = t * .5; p.xy += mat2(cos(a), sin(a), -sin(a), cos(a)) * position.xy * (.75 + .3 * sin(t * 3. + at.x)) * at.w; p.z += .25; gl_Position = projectionMatrix * p; }', fragmentShader: 'varying vec2 q; varying float k; void main(){ vec2 a = abs(q); float s = max(0., 1. - length(q)); float r = max(0., 1. - a.x * 9.) * s + max(0., 1. - a.y * 9.) * s; gl_FragColor = vec4(vec3(1., .82, .38) * (r * 1.2 + s * s * .55) * k, 1.); }' });
  const gg = new THREE.InstancedBufferGeometry(); gg.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); gg.setIndex([0, 1, 2, 0, 2, 3]); const ga = new THREE.InstancedBufferAttribute(new Float32Array(sw.length * 4), 4); gg.setAttribute('at', ga); gg.instanceCount = sw.length; const glint = new THREE.Mesh(gg, gm); glint.name = 'glint'; glint.frustumCulled = false; glint.renderOrder = 3; group.add(glint);
  // ---- chocolate: fountain drips, bubbles in the river
  const F = find('fountain')[0], NB = 26, blob = inst('m_blob', NB, 'gloss', { cast: false }), rv = layout.river;
  // ---- in the sky
  const NC = 7, puff = inst('m_cloud', NC, 'matte', { cast: false }), PC = ['#ffb0d0', '#ffffff', '#cdb8ff', '#ffd9ea', '#b9efff', '#ffffff', '#ffc4da']; PC.forEach((c, i) => puff.setColorAt(i, col.set(c)));
  const AIR = [[-34, 25, -62, 1], [30, 30, -70, 1.2], [50, 22, 14, 1], [-52, 27, 26, 1.1]], ship = inst('m_ship', AIR.length, 'gloss', { cast: false });
  const snap = { v: true }; G.events.on('level:reset', () => { snap.v = true; kick.fill(9); popT.fill(9); });
  const near = (a, b, dt, r) => snap.v ? b : T.damp(a, b, r, dt);
  return {
    update(dt, t) {
      const X = G.mission; sway(t);
      pads.forEach((p, i) => { const k = kick[i] += dt, w = Math.exp(-k * 3.2) * Math.cos(k * 17) * .55, idle = Math.sin(t * 2.6 + i) * .035, y = Math.max(.25, 1 + idle - w), s = p.r / 1.15 / Math.sqrt(y); place(p.x, .02, p.z, Math.sin(t * 3.1 + i) * .012, i, 0); D.scale.set(s, y, s); set(jel, i); for (let j = 0; j < 2; j++) { const u = (t * .55 + j * .5 + i * .17) % 1; place(p.x, .85 + u * 1.15, p.z, 0, t * 1.2 + i, 0, Math.sin(u * Math.PI) * .72 + .001); set(arr, i * 2 + j); } }); done(jel); done(arr);
      let popping = false; mach.forEach(({ p }, k) => {
        const a = on[k] = near(on[k], X?.mach?.[k] ? 1 : 0, dt, 2.5), q = popT[k] += dt; lamps[k].material.emissiveIntensity = .12 + a * (1.25 + Math.sin(t * 7 + k) * .35);
        for (let i = 0; i < PER; i++) { const r = rest[i], f = i * 2.399 + t * (1.5 + (i % 5) * .22), R = .28 + .5 * ((i * 7 % 11) / 11), u = (t * (.38 + (i % 7) * .035) + i * .37) % 1, y = -.62 + 1.28 * Math.sin(u * Math.PI), h = Math.sqrt(Math.max(.02, .74 - y * y)), e = a * a * (3 - 2 * a); place(p[0] + r[0] + (Math.cos(f) * Math.min(R, h) - r[0]) * e, 2.92 + r[1] + (y - r[1]) * e, p[2] + r[2] + (Math.sin(f) * Math.min(R, h) - r[2]) * e, f, i, 0); set(balls, k * PER + i); }
        if (q < 2.5) popping = true; for (let i = 0; i < POP; i++) { const A = i * 2.4 + k, v = 2.2 + (i % 4) * .8, tt = Math.min(q, 3), y = 4.3 + (5.5 + i % 3) * tt - 6 * tt * tt; let g = q < 3 ? 1 - T.smoothstep(q, 1.6, 2.4) : 0; const fl = Math.max(.17, y); place(p[0] + Math.cos(A) * v * tt, fl, p[2] + Math.sin(A) * v * tt, q * 6, i, 0, Math.max(g * 1.3, .0001)); set(pops, k * POP + i); }
        place(p[0], 1.0, p[2] + 1.06, 0, 0, -t * 2.2 * (a > .5 ? 1 : 0)); set(dials, k); place(p[0], 5.0 + a * Math.sin(t * 3 + k) * .08, p[2], 0, a * t * 1.8 + .3 * (1 - a), 0, 1 + Math.exp(-q * 3) * .5); set(stars, k);
      }); pops.visible = popping; done(balls); done(pops); done(dials); done(stars);
      for (let i = 0; i < nT; i++) { const s = X?.targets?.[i], q = tg[i]; if (!s) continue; const f = fold[i] = near(fold[i], s.done ? 1 : 0, dt, 5), h = T.clamp(s.hits / s.need, 0, 1), kf = Math.max(.001, s.done ? 1 : h * .86); q.g.position.set(s.pos.x, s.pos.y - s.r, s.pos.z + .02); q.arm.rotation.x = f * 1.72 + Math.sin(t * 24) * s.flash * .07 * (1 - f); q.arm.rotation.z = Math.sin(t * 19) * s.flash * .05; q.fill.scale.set(kf, kf, 1); q.fill.visible = h > 0; q.m.emissiveIntensity = .14 + s.flash * .95 + (X.stage === 2 && !s.done ? .1 + .1 * Math.sin(t * 4 + i) : 0); const b = 1 + s.flash * .12; q.g.scale.setScalar(s.r / 1.05 * b); }
      { const open = X?.open ? 1 : 0; if (snap.v) { lift = open; vel = 0; } else { vel += ((open - lift) * 14 - vel * 5) * dt; lift = Math.min(1.02, lift + vel * dt); if (lift < 0) { lift = 0; vel = 0; } } gate.position.y = lift * 4.42; gate.visible = lift < .985; }
      sw.forEach((p, i) => { const g = got[i] = near(got[i], X?.sweets?.[i]?.got ? 1 : 0, dt, 7), s = (1 - g) * (1 + Math.sin(g * Math.PI) * 1.6), y = p[1] + Math.sin(t * 2 + i) * .12 + g * 1.2; place(p[0], y, p[2], .3, t * 1.9 + i, .35, Math.max(s, .0001) * 1.15); set(gold, i); ga.setXYZW(i, p[0], y, p[2], g > .97 ? 0 : 1 - g * .4); }); done(gold); ga.needsUpdate = true; gm.uniforms.t.value = t;
      for (let i = 0; i < NB; i++) { if (i < 14) { const u = (t * (.55 + i % 3 * .1) + i * .29) % 1, a = i * 2.4, r = .25 + u * (1.1 + i % 3 * .3), y = 5.0 + 1.5 * u - 5.2 * u * u; place(F.x + Math.cos(a) * r, y, F.z + Math.sin(a) * r, 0, 0, 0, (.5 + i % 3 * .25) * Math.min(1, (1 - u) * 5)); D.scale.y *= 1.25; } else { const u = (t * .33 + i * .37) % 1, k = Math.floor(t * .33 + i * .37), x = -28 + ((i * 17.3 + k * 11.7) % 56), z = rv.z0 + .9 + ((i * 5.1 + k * 3.3) % 2.3); place(x + u, -.58, z, 0, 0, 0, u < .8 ? .35 + u * 1.5 : Math.max(.001, (1 - u) * 7 * 1.2)); D.scale.y *= .55; } set(blob, i); } done(blob);
      for (let i = 0; i < NC; i++) { const a = i * 2.3; place(((i * 37 + t * (.5 + i % 3 * .2) + 90) % 180) - 90, 24 + (i * 5 % 13), -88 + i * 29 + Math.sin(t * .1 + a) * 3, 0, a, Math.sin(t * .3 + a) * .03, 1 + (i % 3) * .3); set(puff, i); } done(puff);
      AIR.forEach(([x, y, z, s], i) => { place(x + Math.sin(t * .09 + i) * 7, y + Math.sin(t * .4 + i * 2) * 1.1, z + Math.cos(t * .07 + i) * 5, 0, t * .06 + i * 1.7, Math.sin(t * .6 + i) * .05, s); set(ship, i); }); done(ship);
      M.flow.map.offset.y = t * .16 % 1; M.flow.normalMap.offset.y = M.flow.map.offset.y; if (X?.targets) snap.v = false;
    },
  };
}
