import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
// Loads the blasters and gloves (vertex colours with baked shade, no textures) and builds their glossy toy materials, the liquid in the jar, the face counter and the lens.
async function model(G) { // stored gzipped; some hosts already unpack it on the way, so look at the first bytes
  const r = await fetch(G.assetBase + 'models/weapons_glb.bin'); if (!r.ok) throw new Error('weapons_glb.bin ' + r.status); let b = await r.arrayBuffer(); const h = new Uint8Array(b, 0, 2);
  if (h[0] === 0x1f && h[1] === 0x8b) b = await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  return new GLTFLoader().parseAsync(b, '');
}
export const keep = m => { m.userData.keepColour = true; m.userData.noWet = true; return m; };

export async function loadAssets(G) {
  const [glb, info] = await Promise.all([model(G), fetch(G.assetBase + 'models/weapons.json').then(r => r.json())]), P = o => keep(new THREE.MeshPhysicalMaterial(o));
  const mats = {
    toy: P({ name: 'toy', vertexColors: true, roughness: .34, metalness: 0, clearcoat: 1, clearcoatRoughness: .08 }), glove: P({ name: 'glove', vertexColors: true, roughness: .62, metalness: 0, sheen: .5, sheenRoughness: .5, sheenColor: new THREE.Color(.5, .36, .28) }),
    paint: P({ name: 'paint', roughness: .22, envMapIntensity: .55, metalness: 0, clearcoat: 1, clearcoatRoughness: .04 }), cell: P({ name: 'cell', roughness: .12, metalness: 0, clearcoat: 1, clearcoatRoughness: .03, emissive: new THREE.Color(.16, .16, .18) }),
    glass: keep(new THREE.ShaderMaterial({ name: 'glass', transparent: true, depthWrite: false, fog: false, // clear shell: bright rim, two soft window streaks
      vertexShader: 'varying vec3 vN, vP; void main(){ vN = normalMatrix * normal; vec4 p = modelViewMatrix * vec4(position, 1.); vP = p.xyz; gl_Position = projectionMatrix * p; }',
      fragmentShader: `varying vec3 vN, vP; void main(){ vec3 n = normalize(vN), v = normalize(-vP), r = reflect(-v, n); float f = pow(1. - abs(dot(n, v)), 2.6), up = smoothstep(-.35, .15, r.y) * (1. - smoothstep(.80, .95, r.y));
        float s = up * (smoothstep(.05, .0, abs(r.x + .62) - .13) * .62 + smoothstep(.04, .0, abs(r.x + .30) - .035) * .4) * step(0., r.z + .35), a = clamp(.03 + f * .50 + s, 0., .85); gl_FragColor = vec4(vec3(.97, .99, 1.), a);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` })),
  };
  const nodes = {}; glb.scene.traverse(o => { if (o.name) nodes[o.name] = o; }); return { nodes, info, mats };
}

// Paint inside the jar. A lathe whose upper rings are pressed down on to the liquid surface, so the level, the tilt and the slosh are all real.
export class Liquid {
  constructor(jar, mat) {
    const N = this.N = 44, prof = jar.glass.filter(p => p[0] > .019), M = this.M = 24, t0 = prof[0][0], t1 = prof[prof.length - 1][0]; this.t0 = t0; this.t1 = t1; this.base = []; const len = [0]; for (let i = 1; i < prof.length; i++) len[i] = len[i - 1] + Math.hypot(prof[i][0] - prof[i - 1][0], prof[i][1] - prof[i - 1][1]);
    const at = s => { const L = s * len[len.length - 1]; let i = 1; while (i < len.length - 1 && len[i] < L) i++; const u = (L - len[i - 1]) / (len[i] - len[i - 1] || 1); return [0, 1].map(k => prof[i - 1][k] + (prof[i][k] - prof[i - 1][k]) * u); };
    const d = this.d = new THREE.Vector3(...jar.d), u = this.u = new THREE.Vector3(0, 0, 1).cross(d).normalize(), w = this.w = d.clone().cross(u); for (let k = 0; k <= M; k++) { const [t, r] = k < M ? at(k / (M - 1)) : [t1, .0004], a = at(Math.max(0, k / (M - 1) - .03)), b = at(Math.min(1, k / (M - 1) + .03)), l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; this.base.push([t, Math.max(.0004, r - .0024), (b[0] - a[0]) / l, -(b[1] - a[1]) / l]); }
    const n = (M + 1) * N, g = this.g = new THREE.BufferGeometry(), ix = []; this.p = new THREE.BufferAttribute(new Float32Array(n * 3), 3).setUsage(THREE.DynamicDrawUsage); this.n = new THREE.BufferAttribute(new Float32Array(n * 3), 3).setUsage(THREE.DynamicDrawUsage); g.setAttribute('position', this.p); g.setAttribute('normal', this.n);
    for (let k = 0; k < M; k++) for (let i = 0; i < N; i++) { const a = k * N + i, b = k * N + (i + 1) % N; ix.push(a, b, a + N, b, b + N, a + N); } g.setIndex(ix); this.mesh = new THREE.Mesh(g, mat); this.mesh.frustumCulled = false; this.cs = Array.from({ length: N }, (_, i) => [Math.cos(i / N * 6.28319), Math.sin(i / N * 6.28319)]); this.tm = 0;
  }
  // up: world up in jar space (already nudged by the slosh spring), fill 0..1, chop: small waves
  update(dt, up, fill, chop) {
    this.tm += dt; const { u, w, d, N, M } = this, P = this.p.array, Q = this.n.array; let a = up.dot(u), b = up.dot(w), c = up.dot(d); const s = c < 0 ? -1 : 1; if (Math.abs(c) < .34) c = .34 * s; const h = this.t0 + (this.t1 - this.t0) * (.02 + .93 * fill), l = 1 / Math.hypot(a, b, c), sx = a / c, sy = b / c; a *= l * s; b *= l * s; c *= l * s;
    for (let k = 0, o = 0; k <= M; k++) { const [t, r, nr, nt] = this.base[k]; for (let i = 0; i < N; i++, o += 3) { const [cx, cy] = this.cs[i], x = cx * r, y = cy * r, lim = Math.max(this.t0 + .0005, Math.min(this.t1, h - x * sx - y * sy + chop * .004 * Math.sin(x * 130 + this.tm * 17) * Math.cos(y * 110 - this.tm * 13))), top = t > lim, T = top ? lim : t, A = top ? a : cx * nr, B = top ? b : cy * nr, C = top ? c : nt; for (const [q, m] of AX) { P[o + m] = u[q] * x + w[q] * y + d[q] * T; Q[o + m] = u[q] * A + w[q] * B + d[q] * C; } } }
    this.p.needsUpdate = this.n.needsUpdate = true;
  }
}
const AX = [['x', 0], ['y', 1], ['z', 2]];

// The blaster's face: two eyes and a big friendly number. Redrawn only when something changes.
export class Face {
  constructor(tint) {
    const c = this.c = document.createElement('canvas'); c.width = c.height = 256; this.g = c.getContext('2d'); this.tint = tint; const t = this.t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; t.anisotropy = 8; this.mat = keep(new THREE.MeshBasicMaterial({ map: t, fog: false, side: THREE.DoubleSide })); this.key = ''; this.clock = 0; this.nextBlink = 3;
  }
  draw(dt, mag, size, mood) { // mood '' | 'reload' | 'fire'
    this.clock += dt; if (this.clock > this.nextBlink + .12) this.nextBlink = this.clock + 2 + Math.random() * 3; const low = mag <= size * .25, eye = mood === 'reload' ? 'happy' : this.clock > this.nextBlink ? 'blink' : mood === 'fire' ? 'squint' : low ? 'big' : 'open', key = mag + eye; if (key === this.key) return; this.key = key;
    const g = this.g, ink = '#22305c'; g.fillStyle = low ? '#ffe1d8' : '#fffaf0'; g.fillRect(0, 0, 256, 256); g.lineCap = g.lineJoin = 'round'; g.strokeStyle = g.fillStyle = ink;
    for (const s of [-1, 1]) {
      const x = 128 + s * 46, y = 72; g.lineWidth = 11; g.beginPath();
      if (eye === 'happy') { g.arc(x, y + 9, 17, Math.PI * 1.1, Math.PI * 1.9); g.stroke(); } else if (eye === 'blink') { g.moveTo(x - 15, y + 4); g.lineTo(x + 15, y + 4); g.stroke(); } else if (eye === 'squint') { g.moveTo(x + s * 13, y - 10); g.lineTo(x - s * 11, y + 2); g.lineTo(x + s * 13, y + 14); g.stroke(); }
      else { const r = eye === 'big' ? 22 : 18; g.ellipse(x, y, r * .86, r, 0, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(x + 5, y - 7, 6.5, 0, 7); g.fill(); g.fillStyle = ink; }
      g.globalAlpha = .55; g.fillStyle = '#ff8fa8'; g.beginPath(); g.ellipse(128 + s * 88, 108, 14, 10, 0, 0, 7); g.fill(); g.globalAlpha = 1; g.fillStyle = ink;
    }
    g.font = '700 132px Fredoka,"Arial Rounded MT Bold","Trebuchet MS",sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = g.strokeStyle = low ? '#f0383e' : this.tint; g.letterSpacing = '7px'; g.fillText(mag, 131, 172); this.t.needsUpdate = true;
  }
}

// Round lens. The mark is drawn where the bore direction meets the eye ray, so it never drifts and sits dead centre when the blaster is square.
export function lensMaterial(kind) {
  return keep(new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor, uniforms: { uAxis: { value: new THREE.Matrix3() }, uGlow: { value: 1 } },
    vertexShader: 'varying vec3 vP; varying vec3 vL; void main(){ vL = position; vec4 p = modelViewMatrix * vec4(position,1.); vP = p.xyz; gl_Position = projectionMatrix * p; }',
    fragmentShader: `uniform mat3 uAxis; uniform float uGlow; varying vec3 vP, vL;
      float ln(float d, float w){ float a = fwidth(d) + 1e-6; return 1. - smoothstep(w - a * .5, w + a, d); }
      void main(){
        vec3 d = uAxis * normalize(vP); vec2 a = d.xy / max(-d.z, .05); float r = length(a), an = atan(a.y, a.x);
        ${kind === 'squeeze' ? `float gap = smoothstep(.10, .16, abs(sin(an * 2.))), dot_ = ln(r, .0030), rim = ln(r, .0046), ring = ln(abs(r - .033), .0016) * gap, back = ln(abs(r - .033), .0030) * gap;`
        : `float petal = .056 + .005 * cos(an * 6.); float dot_ = ln(r, .0036), rim = ln(r, .0054), ring = ln(abs(r - petal), .0017), back = ln(abs(r - petal), .0032);`}
        vec3 c = vec3(1., .03, .22); float w = max(rim, back), k = max(dot_, ring); vec4 o = vec4(vec3(1.), 1.) * w * .92; o = mix(o, vec4(c, 1.), k); o *= uGlow;
        float sheen = smoothstep(.012, .0, abs(vL.x * .7 + vL.y - .166)) * .10; o += vec4(vec3(.9, .97, 1.) * sheen, sheen) * (1. - o.a);
        gl_FragColor = o;
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
  }));
}
