// Sky dome drawn behind everything: gradient, soft sun, puffy clouds (baked once to a panorama), and a rainbow that grows with the colour.
import * as THREE from 'three';
import { U, SKY, SUN_DIR, mood } from './shader.js';
import { fsGeometry } from './fs.js';
const W = 2048, H = 512, GLX = x => x.toFixed(4);
// Each cloud is a smooth union of balls with a flat base, shaded by its own normals. rgb = light, belly, edge glow; a = cover. Top half: big near clouds, bottom half: small far ones.
function bakeClouds(R) {
  const rt = new THREE.WebGLRenderTarget(W, H, { depthBuffer: false }); rt.texture.wrapS = THREE.RepeatWrapping; let s = 11; const rnd = () => (s = s * 16807 % 2147483647) / 2147483647;
  const scene = new THREE.Scene(), cam = new THREE.OrthographicCamera(0, W, H, 0, -1, 1), geo = new THREE.PlaneGeometry(1, 1);
  const mat = new THREE.ShaderMaterial({ transparent: true, depthTest: false, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor,
    vertexShader: 'attribute vec4 aS; varying vec2 vP; varying vec4 vS; void main(){ vP = position.xy * 2.; vS = aS; gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.); }',
    fragmentShader: /* glsl */`varying vec2 vP; varying vec4 vS; float h1(float n){ return fract(sin(n * 91.7 + vS.x * 311.3) * 43758.5); }
      float hgt(vec2 p){ float e = 0.; for (int i = 0; i < 13; i++) { float f = float(i), x = (f + .5) / 13. * 2. - 1.; float big = 1. - x * x; vec2 c = vec2(x * .74 * vS.y, -.42 + big * (.10 + .50 * h1(f + 3.)) * step(.35, h1(f + 9.))); float r = (.20 + .24 * h1(f)) * (.45 + .75 * big); vec2 d = (p * vec2(vS.y, 1.) - c); float q = max(1. - dot(d, d) / (r * r), 0.); float v = sqrt(q) * r; e += pow(v, 5.); } return pow(e, .2); }
      void main(){ vec2 p = vP; float h = hgt(p), e = .02; float base = smoothstep(-.60, -.46, p.y); float cov = smoothstep(.015, .11, h) * base; if (cov < .004) discard;
        vec3 n = normalize(vec3(h - hgt(p + vec2(e / vS.y, 0.)), h - hgt(p + vec2(0., e)), e * .9)); float l = dot(n, normalize(vec3(-.45, .75, .5))) * .5 + .5; float belly = smoothstep(.25, -.55, p.y + n.y * .2);
        gl_FragColor = vec4(smoothstep(.1, .95, l), belly, 1. - smoothstep(.05, .30, h), cov); }` });
  const list = []; for (let i = 0; i < 15; i++) { const w = 150 + rnd() * 190; list.push([(i + rnd() * .8) / 15 * W, 256 + 60 + rnd() * 130, w, w * (.42 + rnd() * .12)]); } for (let i = 0; i < 26; i++) { const w = 70 + rnd() * 120; list.push([(i + rnd() * .8) / 26 * W, 38 + rnd() * rnd() * 150, w, w * (.36 + rnd() * .1)]); }
  const all = []; for (const c of list) { const sd = rnd(); all.push([...c, sd]); if (c[0] < 260) all.push([c[0] + W, c[1], c[2], c[3], sd]); if (c[0] > W - 260) all.push([c[0] - W, c[1], c[2], c[3], sd]); }
  const o = new THREE.InstancedMesh(geo, mat, all.length), a = new Float32Array(all.length * 4), m = new THREE.Matrix4(); all.forEach((c, i) => { m.makeScale(c[2], c[3], 1).setPosition(c[0], c[1], 0); o.setMatrixAt(i, m); a[i * 4] = c[4]; a[i * 4 + 1] = Math.min(1.5, c[2] / c[3] * .5); }); geo.setAttribute('aS', new THREE.InstancedBufferAttribute(a, 4)); o.frustumCulled = false; scene.add(o);
  const cc = R.getClearColor(new THREE.Color()), ca = R.getClearAlpha(); R.setClearColor(0xffffff, 0); R.setRenderTarget(rt); R.clear(); R.render(scene, cam); R.setRenderTarget(null); R.setClearColor(cc, ca); geo.dispose(); mat.dispose(); return rt.texture;
}
export function createSky(G) {
  const M = mood;
  const u = { uShown: U.uShown, uTime: U.uTime, uCl: { value: bakeClouds(G.renderer) }, uRot: { value: new THREE.Matrix3() }, uTan: { value: new THREE.Vector2() }, uBow: { value: 0 } }, m4 = new THREE.Matrix4();
  const m = new THREE.ShaderMaterial({ depthWrite: false, fog: false, toneMapped: false, uniforms: u, vertexShader: 'uniform mat3 uRot; uniform vec2 uTan; varying vec3 vD; void main(){ vD = uRot * vec3(position.xy * uTan, -1.); gl_Position = vec4(position.xy, .99999, 1.); }',
    fragmentShader: /* glsl */`varying vec3 vD; uniform sampler2D uCl; uniform float uTime, uBow; ${SKY}
      const vec3 SUN = vec3(${SUN_DIR.toArray().map(GLX).join()});
      vec3 cloud(vec3 c, vec2 uv, float dim){ vec4 t = texture2D(uCl, uv); float s = smoothstep(0., .9, uShown); vec3 lit = mix(vec3(.98,.98,1.02), ${M.cloud}, s), sh = mix(vec3(.74,.76,.86), vec3(${M.shade}), s); vec3 k = mix(sh, lit, t.r); k = mix(k, mix(vec3(.80,.81,.90), vec3(${M.belly}), s), t.g * .42); k += .10 * t.b; return mix(c, mix(k, c, dim), t.a * .97); }
      void main(){ vec3 d = normalize(vD); vec3 c = skyCol(d); float s = max(dot(d, SUN), 0.);
        c += vec3(${M.flare}) * (.32 * pow(s, 10.) + .55 * pow(s, 90.)) + vec3(2.2,2.0,1.5) * smoothstep(.9972, .9984, s);
        vec3 b = normalize(vec3(.22, -.16, -1.)); float r = acos(clamp(dot(d, b), -1., 1.)), x = (r - .60) / .085; // arch ahead of the player
        if (uBow > .001 && x > -.3 && x < 1.3) { vec3 hue = clamp(abs(fract(vec3(0., .667, .333) + (1. - x) * .80) * 6. - 3.) - 1., 0., 1.); hue = mix(vec3(1.), hue, .75); float a = smoothstep(-.12, .15, x) * smoothstep(1.12, .85, x) * smoothstep(-.02, .12, d.y); c = mix(c, hue * hue * .85 + .22, a * uBow); }
        float el = asin(clamp(d.y, -1., 1.)), az = atan(d.x, -d.z) / 6.28318; 
        if (el > .0) { c = cloud(c, vec2(az + uTime * .00035, clamp((el - .02) / .75, 0., 1.) * .48 + .002), .35); c = cloud(c, vec2(az + .37 + uTime * .0009, .505 + clamp((el - .10) / 1.05, 0., 1.) * .49), 0.); }
        gl_FragColor = vec4(c, 1.); }` });
  const o = new THREE.Mesh(fsGeometry, m); o.frustumCulled = false; o.renderOrder = 1000; o.name = 'sky'; G.scene.add(o);
  return { mesh: o, u, update() { const c = G.camera, e = c.projectionMatrix.elements; u.uTan.value.set(1 / e[0], 1 / e[5]); u.uRot.value.setFromMatrix4(c.matrixWorld); const s = U.uShown.value; u.uBow.value = Math.min(1, Math.max(0, (s - .12) / .75)) * (.62 + .22 * Math.sin(U.uTime.value * .08 + 1)); } };
}
