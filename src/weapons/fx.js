import * as THREE from 'three';
import { rnd, upload } from './util.js'; import { keep } from './assets.js'; import { PAINT, CELL_COLOURS } from './defs.js'; import { createSplats } from './splats.js'; import { createGloop } from './gloop.js'; import { createCandyFx, SWEETS } from './candyfx.js';
// Every paint, bubble, goo and party effect. Fixed pools written into ring buffers, motion runs in vertex shaders, so nothing allocates while playing.
// Shots are instant in combat.js; here each ball really flies, and its splash is born `delay` seconds later, when the ball arrives.
const V = () => new THREE.Vector3(), OUTF = '\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n', HIDE = '{ gl_Position = vec4(2., 2., 2., 1.); return; }';
const BALL = 72, BUBBLE = 34; // visible speeds, m/s
const lin = c => { const q = new THREE.Color(c); return [q.r, q.g, q.b]; }, GOO = lin('#7d6a9c'), GOO2 = lin('#aa9cc4'), WHITE = [1, 1, 1], RAINBOW = PAINT.map(lin), SOAP = CELL_COLOURS.map(lin);

class Pool { // ring-buffered instanced quads. spec: list of vec4 attributes. layers: quads per instance (position.z tells them apart)
  constructor(n, spec, mat, parent, order = 0, layers = 1) {
    this.n = n; this.i = 0; this.lo = n; this.hi = -1; const g = this.g = new THREE.InstancedBufferGeometry(), p = [], ix = []; for (let l = 0; l < layers; l++) { p.push(-1, -1, l, 1, -1, l, 1, 1, l, -1, 1, l); ix.push(l * 4, l * 4 + 1, l * 4 + 2, l * 4, l * 4 + 2, l * 4 + 3); } g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(ix); g.instanceCount = n; this.a = {};
    for (const k of spec) { const a = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, a); this.a[k] = a; } for (let i = 0; i < n; i++) { this.a.aT.array[i * 4] = -99; this.a.aT.array[i * 4 + 1] = .01; }
    this.mesh = new THREE.Mesh(g, keep(mat)); this.mesh.frustumCulled = false; this.mesh.renderOrder = order; this.mesh.matrixAutoUpdate = false; parent.add(this.mesh);
  }
  next() { const i = this.i; this.i = (i + 1) % this.n; if (i < this.lo) this.lo = i; if (i > this.hi) this.hi = i; return i; }
  set(k, i, a, b, c, d) { const A = this.a[k].array, o = i * 4; A[o] = a; A[o + 1] = b; A[o + 2] = c; A[o + 3] = d; }
  flush() { if (this.hi < 0) return; for (const k in this.a) upload(this.a[k], this.lo * 4, (this.hi - this.lo + 1) * 4); this.lo = this.n; this.hi = -1; }
}
// soft toy light for things drawn as round impostors: sky from above, warm sun, one crisp highlight
const LIT = 'uniform vec3 uSun; uniform float uLum; vec3 lit(vec3 c, vec3 n){ vec3 s = normalize((viewMatrix * vec4(uSun, 0.)).xyz), u = normalize((viewMatrix * vec4(0., 1., 0., 0.)).xyz); float d = max(dot(n, s) * .7 + .3, 0.), k = pow(max(dot(n, normalize(s + vec3(0., 0., 1.))), 0.), 70.); vec3 a = mix(c * mix(vec3(1.), c, .6), c, .6 + .4 * dot(n, u)); return (a * (.62 + .62 * d) + k * .9) * uLum; }';

export function createFx(G, view) {
  const { events: E, scene, viewScene, camera, physics } = G, few = G.mobile ? .5 : 1, L2 = G.layout?.id === 2, U = { uT: { value: 1 }, uSun: { value: new THREE.Vector3(.45, .78, .42).normalize() }, uLum: { value: 1 } }, now = () => U.uT.value, T1 = V(), T2 = V(), N = V(), Rf = V(), tmp = V(), at = V(), P0 = V(), M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), Sc = V(), Y = new THREE.Vector3(0, 1, 0), ray = {}, tint = new THREE.Color();
  const mat = (v, f, o = {}) => new THREE.ShaderMaterial({ side: THREE.DoubleSide, depthWrite: false, transparent: true, fog: false, ...o, uniforms: { ...U }, vertexShader: 'uniform float uT;' + v, fragmentShader: 'uniform float uT;' + LIT + f });
  const splats = createSplats(G), gloop = createGloop(G);

  // ---- paintballs: a wet wobbling ball (layer 1) in front of a blobby ribbon of the same paint (layer 0)
  const balls = new Pool(56, ['aA', 'aB', 'aC', 'aT'], mat(`
    attribute vec4 aA, aB, aC, aT; varying vec2 vU; varying vec3 vC; varying float vL, vS; // aA from, aB to, aC rgb+radius, aT birth life seed tail
    vec3 at(float k){ vec3 p = mix(aA.xyz, aB.xyz, k); p.y += sin(k * 3.1416) * min(.35, distance(aA.xyz, aB.xyz) * .012); return p; }
    void main(){ float t = uT - aT.x, k = t / aT.y; vU = position.xy; vL = position.z; vC = aC.rgb; vS = aT.z; if (k < 0. || k > 1.25 || (k > 1. && position.z > .5)) ${HIDE}
      vec4 a = viewMatrix * vec4(at(min(k, 1.)), 1.), b = viewMatrix * vec4(at(max(k - aT.w / aT.y, 0.)), 1.); float r = max(aC.w * min(1., .45 + t * 9.), -a.z * .0026); if (a.z > -.12) ${HIDE} if (b.z > -.12) b = mix(a, b, clamp((a.z + .12) / (a.z - b.z), 0., 1.));
      vec2 d = a.xy / -a.z - b.xy / -b.z; d = length(d) > 1e-5 ? normalize(d) : vec2(0., 1.); vec2 s = vec2(-d.y, d.x); vec4 m; float w = sin(uT * 46. + aT.z * 6.) * .16;
      if (position.z > .5) { m = a; m.xy += s * position.x * r * (1. - w) + d * position.y * r * (1.12 + w); } else { m = mix(b, a, position.y * .5 + .5); m.xy += s * position.x * r * .8; m.z -= .01; if (length(a - b) < r * .5) ${HIDE} }
      gl_Position = projectionMatrix * m; }`,
    `varying vec2 vU; varying vec3 vC; varying float vL, vS; void main(){ float a; vec3 n;
      if (vL > .5) { float r = length(vU); a = smoothstep(1., 1. - fwidth(r) * 1.6, r); n = vec3(vU, sqrt(max(0., 1. - r * r))); }
      else { float y = vU.y * .5 + .5, w = y * (.75 + .25 * sin(y * 21. + vS * 9. - uT * 30.)), x = abs(vU.x) / max(w, .02); a = smoothstep(1., .75, x) * smoothstep(0., .12, y) * .95; n = normalize(vec3(vU.x / max(w, .1), 0., .8)); }
      if (a < .01) discard; gl_FragColor = vec4(lit(vC, n), a); ${OUTF} }`), scene, 7, 2);
  function ball(from, to, c, r, speed) { const L = from.distanceTo(to), i = balls.next(); balls.set('aA', i, from.x, from.y, from.z, 0); balls.set('aB', i, to.x, to.y, to.z, 0); balls.set('aC', i, c[0], c[1], c[2], r); balls.set('aT', i, now(), Math.max(.03, L / speed), Math.random() * 6, .026); }

  // ---- droplets: fat little drops that stretch as they fly and flatten where they land
  const dropMat = mat(`attribute vec4 aP, aV, aT, aC; varying vec2 vU; varying vec3 vC; // aP pos+floor, aV vel+gravity, aT birth life size drag, aC rgb
    vec3 at(float t){ float d = aT.w, k = (1. - exp(-d * t)) / d; vec3 p = aP.xyz + aV.xyz * k; p.y -= aV.w * .5 * t * t; return p; }
    void main(){ float t = uT - aT.x, k = t / aT.y; vU = position.xy; vC = aC.rgb; if (k < 0. || k > 1.) ${HIDE}
      vec3 p = at(t), q = at(max(0., t - .028)); float s = aT.z * min(1., t * 22. + .35) * smoothstep(1., .72, k); bool down = p.y < aP.w + .01 && aV.w > .5; if (down) { p.y = aP.w + .012; q = p; } vec4 a = viewMatrix * vec4(p, 1.), b = viewMatrix * vec4(q, 1.); if (a.z > -.08) ${HIDE} vec2 d = a.xy - b.xy; float l = length(d); d = l > 1e-5 ? d / l : vec2(0., 1.); s = max(s, 1e-5);
      if (down) a.xy += vec2(position.x * s * 1.7, position.y * s * .5); else a.xy += vec2(-d.y, d.x) * position.x * s / (1. + l / s * .22) + d * (position.y * (s + min(l, s * 2.6) * .5)); gl_Position = projectionMatrix * a; }`,
    `varying vec2 vU; varying vec3 vC; void main(){ vec2 p = vU; p.x *= 1.1 + .32 * max(-p.y, 0.); float r = length(p), a = smoothstep(1., 1. - fwidth(r) * 1.7, r); if (a < .01) discard; gl_FragColor = vec4(lit(vC, vec3(p, sqrt(max(0., 1. - r * r)))), a); ${OUTF} }`);
  const D4 = ['aP', 'aV', 'aT', 'aC'], drops = new Pool(Math.round(900 * few), D4, dropMat, scene, 6), vdrops = new Pool(48, D4, dropMat, viewScene, 7);
  function drop(p, v, life, size, c, delay = 0, grav = 9.5, floor = 0, drag = 1.2, pool = drops) { const i = pool.next(); pool.set('aP', i, p.x, p.y, p.z, floor); pool.set('aV', i, v.x, v.y, v.z, grav); pool.set('aT', i, now() + delay, life, size, drag); pool.set('aC', i, c[0], c[1], c[2], 0); }

  // ---- pops: cartoon splash crowns (0), soap rings (1), landing rings (2), twinkles (3). Hard edges, gone in a blink
  const popMat = mat(`attribute vec4 aP, aT, aC, aK; varying vec2 vU; varying vec4 vC, vK; varying float vA; // aP pos+size, aT birth life - -, aC rgb+alpha, aK kind seed lobes flat
    void main(){ float k = (uT - aT.x) / aT.y; vU = position.xy; vC = aC; vK = aK; vA = k; if (k < 0. || k > 1.) ${HIDE} float s = aP.w * (.45 + .55 * (1. - (1. - k) * (1. - k) * (1. - k))); vec4 m; if (aK.w > .5) m = viewMatrix * vec4(aP.xyz + vec3(position.x, 0., -position.y) * s, 1.); else { m = viewMatrix * vec4(aP.xyz, 1.); float a = aK.y * 6.28, c = cos(a), n = sin(a); m.xy += mat2(c, n, -n, c) * position.xy * s; } gl_Position = projectionMatrix * m; }`,
    `varying vec2 vU; varying vec4 vC, vK; varying float vA; void main(){ float r = length(vU), an = atan(vU.y, vU.x), e = fwidth(r) * 1.5 + .004, a, dome = .7; vec3 c = vC.rgb;
      if (vK.x < .5) { float w = .5 + .5 * cos(an * vK.z + sin(an * 2. + vK.y * 9.) * .9), R = .50 + .44 * w * w * (.7 + .3 * sin(an * 3. + vK.y * 20.)), h = mix(-.1, R * 1.02, smoothstep(.25, 1., vA)); a = smoothstep(R, R - e, r) * smoothstep(h, h + e, r); dome = smoothstep(R - .22, R, r) * 1.5; c = mix(c, vec3(1.), .55 * smoothstep(.45, .1, r) * (1. - vA)); }
      else if (vK.x < 1.5) { float g = .5 + .5 * sin(an * 9. + vK.y * 30.); a = smoothstep(.10 * (1. - vA) + e, .0, abs(r - .82)) * step(.25 + vA * .5, g + .3); }
      else if (vK.x < 2.5) { float w = .085 * (1. - vA); a = smoothstep(w + e, w, abs(r - .8)) * .9; }
      else { vec2 q = abs(vU); float s = pow(q.x, .55) + pow(q.y, .55); a = smoothstep(1., .9, s) * (1. - vA * vA); c = mix(c, vec3(1.), .5); }
      a *= vC.a; if (a < .01) discard; gl_FragColor = vec4(mix(c * uLum, lit(c, normalize(vec3(vU * dome, .8))), .5), a); ${OUTF} }`), POP = ['aP', 'aT', 'aC', 'aK'], pops = new Pool(L2 ? 170 : 72, POP, popMat, scene, 5), vpops = new Pool(12, POP, popMat, viewScene, 8);
  function pop(p, size, life, c, kind = 0, delay = 0, lobes = 7, flat = 0, a = 1, pool = pops) { const i = pool.next(); pool.set('aP', i, p.x, p.y, p.z, size); pool.set('aT', i, now() + delay, life, 0, 0); pool.set('aC', i, c[0], c[1], c[2], a); pool.set('aK', i, kind, Math.random(), lobes, flat); }

  // ---- bubbles: thin shimmering shells. Fired ones race to the target and pop there, stray ones float up and away
  const bubbles = new Pool(Math.round(130 * Math.max(.6, few)), D4, mat(`attribute vec4 aP, aV, aT, aC; varying vec2 vU; varying vec3 vC; varying float vK, vS; // aP pos+seed, aV vel+drag, aT birth life size rise
    void main(){ float t = uT - aT.x, k = t / aT.y; vU = position.xy; vC = aC.rgb; vS = aP.w; vK = clamp((t - aT.y) / .11, 0., 1.); if (k < 0. || t > aT.y + .11) ${HIDE} float te = min(t, aT.y), d = aV.w, e = d < .01 ? te : (1. - exp(-d * te)) / d; vec3 p = aP.xyz + aV.xyz * e; p.y += aT.w * te; p += vec3(sin(te * 2.1 + aP.w * 40.), sin(te * 2.9 + aP.w * 70.) * .6, cos(te * 1.7 + aP.w * 20.)) * .09 * min(1., te * 1.5) * step(.01, aT.w);
      vec4 m = viewMatrix * vec4(p, 1.); float s = aT.z * min(1., .3 + t * 6.) * (1. + vK * .55), w = sin(uT * 9. + aP.w * 50.) * .07; m.xy += position.xy * s * vec2(1. + w, 1. - w); if (m.z > -.1) ${HIDE} gl_Position = projectionMatrix * m; }`,
    `varying vec2 vU; varying vec3 vC; varying float vK, vS; void main(){ float r = length(vU), e = fwidth(r) * 1.5; if (r > 1.) discard; float z = sqrt(max(0., 1. - r * r)), f = pow(1. - z, 1.7);
      if (vK > 0.) { float an = atan(vU.y, vU.x); float a = smoothstep(.09, .02, abs(r - .86)) * step(vK * .8, .5 + .5 * sin(an * 11. + vS * 40.)); if (a < .02) discard; gl_FragColor = vec4(mix(vC, vec3(1.), .5) * uLum, a * (1. - vK * .5)); }
      else { vec3 film = .62 + .38 * cos(6.2832 * (vec3(0., .33, .67) + z * 1.6 + vU.y * .35 + vS + uT * .15)); vec3 c = mix(vC, film, .45) * 1.05; float a = (.16 + .74 * f) * smoothstep(1., 1. - e, r);
        vec2 h = (vU - vec2(-.40, .44)) * mat2(.8, -.6, .6, .8); float g = smoothstep(1., .75, length(h / vec2(.24, .12))) + .8 * smoothstep(1., .5, length((vU - vec2(.46, -.46)) / .11)); gl_FragColor = vec4(mix(c, vec3(1.25), min(g, 1.)) * uLum, clamp(a + g * .9, 0., 1.)); } ${OUTF} }`), scene, 8);
  function bubble(p, v, life, size, c, rise = 0, drag = 0, delay = 0) { const i = bubbles.next(); bubbles.set('aP', i, p.x, p.y, p.z, Math.random()); bubbles.set('aV', i, v.x, v.y, v.z, drag); bubbles.set('aT', i, now() + delay, life, size, rise); bubbles.set('aC', i, c[0], c[1], c[2], 1); }

  // ---- confetti: dots, strips and stars that tumble, flutter down and rest on the floor for a while
  const conf = new Pool(Math.round((L2 ? 1000 : 620) * few), D4, L2 ? mat(SWEETS[0], SWEETS[1] + OUTF + '}', { transparent: false, depthWrite: true }) : mat(`attribute vec4 aP, aV, aT, aC; varying vec2 vU; varying vec3 vC, vN; varying float vS; // aP pos+floor, aV vel+seed, aT birth life size fall, aC rgb+shape
    void main(){ float t = uT - aT.x, k = t / aT.y; vU = position.xy; vC = aC.rgb; vS = aC.w; if (k < 0. || k > 1.) ${HIDE} float s = aV.w, e = (1. - exp(-2.4 * t)) / 2.4; vec3 p = aP.xyz + aV.xyz * e; p.y -= aT.w * (t - (1. - exp(-1.6 * t)) / 1.6); float fl = step(aP.w, p.y); p.x += sin(t * 2.3 + s * 40.) * .16 * min(t, 1.); p.z += cos(t * 1.9 + s * 60.) * .16 * min(t, 1.); if (fl < .5) p.y = aP.w + .012 + s * .008;
      float a = (s * 50. + t * (5. + s * 6.)) * fl, b = s * 90. + t * (2. + s * 3.) * fl; vec3 x = vec3(cos(b), 0., sin(b)), z0 = vec3(-sin(b), 0., cos(b)), y = cos(a) * z0 + sin(a) * vec3(0., 1., 0.); vN = cross(x, y); float q = aT.z * smoothstep(1., .85, k); vec2 sh = aC.w < .4 ? vec2(.55, 1.15) : vec2(.95); vec4 m = viewMatrix * vec4(p + (x * position.x * sh.x + y * position.y * sh.y) * q, 1.); if (m.z > -.12) ${HIDE} gl_Position = projectionMatrix * m; }`,
    `varying vec2 vU; varying vec3 vC, vN; varying float vS; void main(){ float r = length(vU); if (vS > .4 && vS < .75) { if (r > .96) discard; } else if (vS >= .75) { float a = atan(vU.x, vU.y), w = abs(mod(a * .79577 + .5, 1.) - .5) * 2.; if (r > mix(.98, .48, w)) discard; } float n = abs(dot(normalize(vN), uSun)); gl_FragColor = vec4(vC * (.62 + .62 * n) * uLum + pow(n, 12.) * .25, 1.); ${OUTF} }`, { transparent: false, depthWrite: true }), scene, 2);
  function confetti(p, v, life, size, c, delay = 0, floor = 0, fall = 1.5, shape = Math.random()) { const i = conf.next(); conf.set('aP', i, p.x, p.y, p.z, floor); conf.set('aV', i, v.x, v.y, v.z, Math.random()); conf.set('aT', i, now() + delay, life, size, fall * rnd(.8, 1.3)); conf.set('aC', i, c[0], c[1], c[2], shape); }
  const anyc = () => RAINBOW[Math.random() * RAINBOW.length | 0], fl = p => physics.groundHeight(p.x, p.z, p.y + .1, .02);
  function burst(p, n, sp, delay = 0, c = null, life = 3.2) { const f = fl(p); for (let i = 0; i < n * few; i++) { const a = Math.random() * 6.283, r = Math.sqrt(Math.random()) * sp; confetti(p, tmp.set(Math.cos(a) * r, rnd(.5, 1.5) * sp, Math.sin(a) * r), life * rnd(.7, 1.2), rnd(.022, .042), c && Math.random() < .5 ? c : anyc(), delay, f); } }
  function shower(n) { // falls in front of and around the player
    const F = G.player.forward, C = camera.position; for (let i = 0; i < n * few; i++) { const d = rnd(1.5, 9), s = rnd(.75) * d; P0.set(C.x + F.x * d - F.z * s, 0, C.z + F.z * d + F.x * s); const f = physics.groundHeight(P0.x, P0.z, C.y + 1.5, .02); P0.y = C.y + rnd(1.2, 4.2); confetti(P0, tmp.set(rnd(.6), rnd(-.5, 1), rnd(.6)), rnd(3.5, 6), rnd(.026, .05), anyc(), rnd(0, .5), f); }
  }

  // ---- goo balls: drawn from the real projectiles in combat.js. Glossy lumps that jiggle, with a dribble behind
  const gg = new THREE.IcosahedronGeometry(1, 3); { const p = gg.attributes.position; for (let i = 0; i < p.count; i++) { T1.fromBufferAttribute(p, i); const k = 1 + .10 * Math.sin(T1.x * 4.1 + 1) * Math.sin(T1.y * 3.7) + .08 * Math.sin(T1.z * 5.3 + T1.x * 2); T1.normalize(); gg.attributes.normal.setXYZ(i, T1.x, T1.y, T1.z); p.setXYZ(i, T1.x * k, T1.y * k, T1.z * k); } }
  const gooMat = keep(new THREE.MeshPhysicalMaterial({ name: 'goo', color: new THREE.Color(...GOO), roughness: .16, clearcoat: 1, clearcoatRoughness: .05, emissive: new THREE.Color(...GOO).multiplyScalar(.22) })), gooN = G.combat.goo?.length || 24, gooM = new THREE.InstancedMesh(gg, gooMat, gooN); gooM.frustumCulled = false; gooM.castShadow = true; gooM.instanceMatrix.setUsage(THREE.DynamicDrawUsage); M4.makeScale(0, 0, 0); for (let i = 0; i < gooN; i++) gooM.setMatrixAt(i, M4); gooM.count = 1; scene.add(gooM); const gt = new Float32Array(gooN);
  function stepGoo(dt) {
    const L = G.combat.goo; if (!L) return; let n = 0; for (let i = 0; i < L.length; i++) { const g = L[i]; if (!g.on) continue; const k = 1 + .13 * Math.sin(now() * 9 + i * 2), r = g.r * Math.min(1, .5 + g.t * 5); T1.copy(g.vel); Q.setFromUnitVectors(Y, T1.divideScalar(T1.length() || 1)); gooM.setMatrixAt(n++, M4.compose(g.pos, Q, Sc.set(r / Math.sqrt(k), r * k * 1.12, r / Math.sqrt(k)))); if ((gt[i] -= dt) <= 0) { gt[i] = .045; drop(g.pos, tmp.copy(g.vel).multiplyScalar(.25).add(T2.set(rnd(.4), rnd(.4), rnd(.4))), .5, rnd(.02, .045) * Math.max(1, g.r * 3.2), Math.random() < .3 ? GOO2 : GOO, 0, 6); } }
    if (!n) gooM.setMatrixAt(n++, M4.makeScale(0, 0, 0)); gooM.count = n; gooM.instanceMatrix.needsUpdate = true;
  }

  // ---- what happens when paint arrives
  let cur = RAINBOW[0], soft = false; const cols = new Map(); PAINT.forEach((c, i) => cols.set(new THREE.Color(c).getHex(), RAINBOW[i])); const byHex = h => { if (h === undefined) return cur; let c = cols.get(h); if (!c) cols.set(h, c = lin(h)); return c; };
  const basis = n => { T1.set(Math.abs(n.y) > .9 ? 1 : 0, Math.abs(n.y) > .9 ? 0 : 1, 0); T2.crossVectors(n, T1).normalize(); T1.crossVectors(T2, n); }, cone = (n, spread, sp) => { const a = Math.random() * 6.283, r = Math.sqrt(Math.random()) * spread; return tmp.copy(n).addScaledVector(T1, Math.cos(a) * r).addScaledVector(T2, Math.sin(a) * r).normalize().multiplyScalar(sp); }, lag = p => Math.min(.5, p.distanceTo(camera.position) / (soft ? BUBBLE : BALL));
  function impact({ point: p, normal: n, dir, source }) {
    if (source !== 'player') return; const far = p.distanceToSquared(camera.position), dl = lag(p), c = cur; splats.add(p, n, soft ? rnd(.42, .62) : rnd(.50, .78), c, dl, 'paint'); if (far > 2500) return;
    basis(n); Rf.copy(dir).addScaledVector(n, -2 * dir.dot(n)).lerp(n, .55).normalize(); at.copy(p).addScaledVector(n, .04); const f = physics.groundHeight(p.x + n.x * .1, p.z + n.z * .1, p.y + .05, .02), k = (soft ? .45 : 1) * few * (far > 600 ? .5 : 1);
    for (let i = 0; i < 13 * k; i++) drop(at, cone(Rf, .95, rnd(1.4, 5.2)), rnd(.35, .75), rnd(.018, .052), c, dl, 11, f); pop(at, soft ? .20 : .30, .17, c, 0, dl, 6 + (Math.random() * 4 | 0)); if (soft && Math.random() < .35) bubble(at, cone(n, .8, rnd(.3, .9)), rnd(.9, 2.2), rnd(.03, .07), c, .35, 1.4, dl);
  }
  function bodyHit({ point: p, normal: n, dir, part, killed }) {
    if (!p || killed) return; const dl = lag(p), c = cur; N.copy(n || dir); if (!n) N.negate(); basis(N); at.copy(p).addScaledVector(N, .05); for (let i = 0; i < (part === 'head' ? 18 : 12) * few * (soft ? .5 : 1); i++) drop(at, cone(N, 1.1, rnd(1.2, 4.6)), rnd(.35, .7), rnd(.018, .055), c, dl, 10); pop(at, part === 'head' ? .42 : .30, .18, c, 0, dl, 8); if (part === 'head') pop(at, .3, .3, WHITE, 3, dl + .04);
  }
  function rescue({ enemy, pos }) { // the big one: a creature bursts into colour
    const dl = Math.min(.25, lag(pos)), c = cur, f = fl(pos), mid = P0.set(pos.x, pos.y + (enemy?.aimY ?? .55), pos.z); N.set(0, 1, 0); basis(N);
    pop(mid, 1.25, .30, c, 0, dl, 11); pop(mid, .85, .24, WHITE, 0, dl + .02, 8, 0, .8); pop(at.set(pos.x, f + .03, pos.z), 2.1, .5, c, 2, dl + .03, 0, 1); for (let i = 0; i < 5; i++) pop(at.set(mid.x + rnd(.8), mid.y + rnd(.7), mid.z + rnd(.8)), rnd(.10, .24), .4, anyc(), 3, dl + rnd(.05, .3));
    for (let i = 0; i < 96 * few; i++) drop(mid, cone(N, 2.6, rnd(2.2, 7.5)), rnd(.6, 1.2), i % 5 ? rnd(.03, .075) : rnd(.10, .17), i % 3 ? c : anyc(), dl + rnd(0, .03), 10, f, 1.1);
    splats.add(at.set(pos.x, f, pos.z), Y, rnd(1.7, 2.1), c, dl + .1, 'paint', true); for (let i = 0; i < 6; i++) { const a = i * 1.047 + rnd(.4), r = rnd(.9, 1.9); at.set(pos.x + Math.cos(a) * r, pos.y + .3, pos.z + Math.sin(a) * r); if (physics.clear(mid, at)) { at.y = fl(at); splats.add(at, Y, rnd(.4, .85), i % 2 ? c : anyc(), dl + .18 + r * .08, 'paint'); } }
    for (let i = 0; i < 4; i++) { const h = physics.raycast(mid, tmp.set([1, -1, 0, 0][i], 0, [0, 0, 1, -1][i]), 1.8, ray); if (h) splats.add(h.point, h.normal, rnd(.7, 1.1), c, dl + .12, 'paint'); } for (let i = 0; i < 5; i++) bubble(mid, cone(N, 1.2, rnd(.8, 2)), rnd(1.4, 3), rnd(.05, .12), SOAP[i], .4, 1.6, dl);
  }
  function shot(from, to) {
    if (!soft) return ball(from, to, cur, .052, BALL); const sp = BUBBLE * rnd(.85, 1.1), T = Math.max(.05, from.distanceTo(to) / sp); bubble(from, tmp.subVectors(to, from).divideScalar(T), T, rnd(.075, .125), SOAP[Math.random() * 6 | 0]); if (Math.random() < .4) ball(from, to, cur, .034, sp);
  }
  function muzzle(d, world) { // splash crown and droplets at the nozzle, in the view scene so they sit exactly on it
    const big = d.pellets > 1; at.setFromMatrixPosition(view.gun.muzzle.matrixWorld); at.z -= .01; pop(at, big ? .15 : rnd(.085, .105), big ? .15 : .085, cur, 0, 0, big ? 10 : 7, 0, 1, vpops); pop(at, big ? .085 : .05, big ? .12 : .07, WHITE, 0, 0, 6, 0, .85, vpops);
    for (let i = 0; i < (big ? 9 : 3); i++) drop(at, tmp.set(rnd(.55), rnd(0, .7), rnd(-1.6, -.5)).multiplyScalar(big ? 1.3 : 1), rnd(.22, .42), rnd(.0035, .008), big ? SOAP[i % 6] : cur, 0, 3.4, -99, 2, vdrops); G.lighting.flash?.({ pos: world, color: tint.setRGB(cur[0], cur[1], cur[2]), intensity: big ? 1.6 : .5, dur: .06, view: true });
    if (big) for (let i = 0; i < 11; i++) { basis(G.player.forward); bubble(world, cone(G.player.forward, .55, rnd(1.5, 6)), rnd(1.3, 3.4), rnd(.028, .085), SOAP[i % 6], rnd(.18, .42), 1.9); }
  }
  function lid(o, n) { at.setFromMatrixPosition(o.matrixWorld); for (let i = 0; i < n; i++) drop(at, tmp.set(rnd(.35), rnd(.25, .8), rnd(.3)), rnd(.3, .5), rnd(.004, .008), cur, 0, 4, -99, 1.4, vdrops); pop(at, .055, .13, WHITE, 1, 0, 8, 0, .8, vpops); } // little squirt when the jar leaves or lands

  E.on('impact', impact); E.on('enemy:hit', bodyHit); E.on('enemy:death', rescue); E.on('tracer', o => { if (o.source === 'player') shot(o.from, o.to); });
  const ballAt = p => { let b = 9, r = .2; for (const g of G.combat.goo) { const d = g.pos.distanceToSquared(p); if (d < b) { b = d; r = g.r; } } return r; }; // radius of the goo ball that is at p: the giant's are bigger
  E.on('goo:splat', ({ point: p, normal: n }) => { const R = ballAt(p), big = R > .3 ? Math.min(2.6, R / .2) : 1; if (big > 1) { splats.add(p, n, rnd(1, 1.2) * big, GOO, 0, 'goo'); basis(n); at.copy(p).addScaledVector(n, .1); const f = fl(at); for (let i = 0; i < 34 * few; i++) drop(at, cone(n, 1.3, rnd(1.6, 5.5)), rnd(.5, 1), rnd(.04, .11), i % 4 ? GOO : GOO2, 0, 10, f); pop(at, .5 * big, .26, GOO2, 0, 0, 10); return; }
    splats.add(p, n, rnd(.8, 1.15), GOO, 0, 'goo'); basis(n); at.copy(p).addScaledVector(n, .05); const f = fl(at); for (let i = 0; i < 16 * few; i++) drop(at, cone(n, 1.1, rnd(1, 3.8)), rnd(.4, .8), rnd(.018, .05), i % 4 ? GOO : GOO2, 0, 10, f); pop(at, .42, .2, GOO2, 0, 0, 7); });
  E.on('goo:launch', ({ pos }) => pop(pos, .32 * Math.max(1, ballAt(pos) / .3), .2, GOO2, 0, 0, 6)); E.on('enemy:windup', ({ pos, dur = .5 }) => { for (let i = 0; i < 8; i++) { const a = i * .785, d = i / 8 * dur * .7, L = .3; at.set(pos.x + Math.cos(a) * .32, pos.y + rnd(.2), pos.z + Math.sin(a) * .32); drop(at, tmp.subVectors(pos, at).divideScalar(L * .75), L, .035, i & 1 ? GOO : GOO2, d, 0, -99, 1); } });
  E.on('glow:land', ({ pos, color }) => { const c = byHex(color); at.set(pos.x, fl(pos) + .04, pos.z); pop(at, .8, .42, c, 2, 0, 0, 1); at.y += .5; burst(at, 16, 2, 0, c); }); E.on('glow:bye', ({ pos, color }) => { const c = byHex(color); at.set(pos.x, pos.y + .4, pos.z); pop(at, .8, .26, c, 0, 0, 9); pop(at, .5, .3, WHITE, 1, .03); burst(at, 34, 2.6, 0, c, 3.6); for (let i = 0; i < 4; i++) bubble(at, tmp.set(rnd(.8), rnd(.2, 1), rnd(.8)), rnd(1, 2.4), rnd(.04, .1), SOAP[i], .4, 1.5); });
  E.on('colour:flood', ({ pos }) => { if (pos) { P0.set(pos.x, (pos.y || 0) + .6, pos.z); burst(P0, 70, 5, 0, null, 4.5); } shower(150); });
  let party = 0, ptick = 0, ticked = true; E.on('mission:win', () => { party = 11; for (let k = -1; k < 2; k += 2) { const F = G.player.forward; P0.set(camera.position.x + F.x * 4 - F.z * k * 3, camera.position.y - 1, camera.position.z + F.z * 4 + F.x * k * 3); burst(P0, 70, 7, 0, null, 6); } }); E.on('mission:stage', () => { party = 0; });
  E.on('mission:complete', () => { party = Math.max(party, 8); let last = performance.now(); const go = t => { if (party <= 0) return; const dt = Math.min(.05, Math.max(0, t - last) / 1000); last = t; if (!ticked) tick(dt); ticked = false; requestAnimationFrame(go); }; requestAnimationFrame(go); }); // the game is paused behind the end card: keep the party falling
  E.on('mission:respawn', () => gloop.clear());
  const candy = L2 && createCandyFx(G, { Pool, mat, D4, drop, pop, bubble, confetti, burst, shower, splats, now, lag, cone, basis, anyc, fl, HIDE, OUTF, GOO, GOO2, WHITE, RAINBOW, SOAP, lin, vpops, cur: () => cur });
  const pools = [balls, drops, vdrops, pops, vpops, bubbles, conf]; if (candy) pools.push(...candy.pools);
  function tick(dt) {
    U.uT.value += dt; if (party > 0) { party -= dt; if ((ptick -= dt) <= 0) { ptick = .22; shower(26); if (Math.random() < .5) { P0.copy(camera.position).addScaledVector(G.player.forward, rnd(2.5, 6)); P0.x += rnd(2); P0.z += rnd(2); P0.y += rnd(-1, .8); for (let i = 0; i < 4; i++) bubble(P0, tmp.set(rnd(.6), rnd(.2, .8), rnd(.6)), rnd(2, 4.5), rnd(.06, .18), SOAP[Math.random() * 6 | 0], .3, 1.2); } } }
    if (candy) candy.tick(dt); splats.update(dt); for (const p of pools) p.flush();
  }
  return { paint(c, bubbly = false) { cur = byHex(c.getHex()); soft = bubbly; }, muzzle, pop: lid, shower, splats, U, update(dt) { ticked = true; stepGoo(dt); if (candy) candy.step(dt); gloop.update(dt); tick(dt); } };
}
