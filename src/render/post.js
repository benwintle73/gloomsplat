// World and first-person kit share one MSAA target (packed-float HDR). Then: optional AO multiply, a small bloom, a hue-keeping tone curve, light grade.
import * as THREE from 'three';
import { fsMat, drawFS } from './fs.js';
const T = () => ({ value: null }), V2 = () => ({ value: new THREE.Vector2() });
// packed float where the device can multisample it (half the memory of RGBA16F), then half float, then plain bytes
function hdr(R) {
  const gl = R.getContext(), ok = (f, ext) => gl.getExtension(ext) && gl.getInternalformatParameter(gl.RENDERBUFFER, f, gl.SAMPLES)?.length > 0;
  if (ok(gl.R11F_G11F_B10F, 'EXT_color_buffer_float')) return { type: THREE.UnsignedInt101111Type, format: THREE.RGBFormat, internalFormat: 'R11F_G11F_B10F' };
  return gl.getExtension('EXT_color_buffer_float') || gl.getExtension('EXT_color_buffer_half_float') ? { type: THREE.HalfFloatType } : { type: THREE.UnsignedByteType };
}
const DEP = 'uniform highp sampler2D tDepth; uniform vec2 uNF; uniform vec2 uP; varying vec2 vUv; float lin(float z){ return uNF.x * uNF.y / (uNF.y - z * (uNF.y - uNF.x)); }';
export function createPost(G) {
  const R = G.renderer, HDR = hdr(R), rt = (o = {}) => new THREE.WebGLRenderTarget(4, 4, { ...HDR, depthBuffer: false, ...o }), depthTexture = new THREE.DepthTexture(4, 4, THREE.UnsignedIntType);
  const main = rt({ depthBuffer: true, samples: 4, depthTexture }), NB = 4, dn = Array.from({ length: NB }, () => rt()), up = Array.from({ length: NB - 1 }, () => rt()), ao = [0, 1].map(() => rt({ type: THREE.UnsignedByteType, format: THREE.RGBAFormat, internalFormat: null }));
  const cam = { tDepth: { value: depthTexture }, uNF: { value: new THREE.Vector2(.05, 400) }, uP: V2() };
  const mAO = fsMat(/* glsl */`${DEP} uniform vec2 uPx; uniform float uN; vec3 pos(vec2 uv){ return vec3((uv * 2. - 1.) * uP, -1.) * lin(textureLod(tDepth, uv, 0.).r); }
    void main(){ vec3 p = pos(vUv); float z = -p.z; if (z > 45.) { gl_FragColor = vec4(1.); return; } vec3 a = pos(vUv + vec2(uPx.x, 0.)) - p, b = p - pos(vUv - vec2(uPx.x, 0.)), c = pos(vUv + vec2(0., uPx.y)) - p, d = p - pos(vUv - vec2(0., uPx.y)); vec3 n = normalize(cross(abs(a.z) < abs(b.z) ? a : b, abs(c.z) < abs(d.z) ? c : d));
      float ph = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056,.00583715)))) * 6.2832, R = .55, o = 0.; vec2 sr = min(R / (z * uP) * .5, vec2(.14));
      for (float i = 0.; i < uN; i++) { float r = (i + .5) / uN, t = i * 2.399963 + ph; vec3 v = pos(vUv + vec2(cos(t), sin(t)) * r * sr) - p; float vv = dot(v, v), f = max(R * R - vv, 0.) / (R * R); o += f * f * max((dot(v, n) - .006 * z - .012) / (sqrt(vv) + .05), 0.); }
      gl_FragColor = vec4(mix(clamp(1. - o * 2.6 / uN, 0., 1.), 1., smoothstep(25., 45., z)), 0., z / 80., 1.); }`, { ...cam, uPx: V2(), uN: { value: 8 } });
  const mBl = fsMat('uniform sampler2D tD; uniform vec2 uS; varying vec2 vUv; void main(){ vec3 c = texture2D(tD, vUv).rgb; float s = c.r, w = 1.; for (int i = -2; i <= 2; i++) { if (i == 0) continue; vec3 q = texture2D(tD, vUv + uS * float(i)).rgb; float g = max(0., 1. - abs(q.b - c.b) * 60.); s += q.r * g; w += g; } gl_FragColor = vec4(s / w, 0., c.b, 1.); }', { tD: T(), uS: V2() });
  const mMul = fsMat('uniform sampler2D tD; varying vec2 vUv; void main(){ float a = texture2D(tD, vUv).r; gl_FragColor = vec4(mix(vec3(.50,.44,.60), vec3(1.), a), 1.); }', { tD: T() }, { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.ZeroFactor, blendDst: THREE.SrcColorFactor });
  const mPre = fsMat('uniform sampler2D tD; uniform vec2 uPx; varying vec2 vUv; void main(){ vec3 s = vec3(0.); float w = 0.; for (int i = 0; i < 4; i++) { vec3 c = min(texture2D(tD, vUv + uPx * (vec2(float(i & 1), float(i >> 1)) * 2. - 1.)).rgb, vec3(12.)); float m = max(c.r, max(c.g, c.b)), k = 1. / (1. + m * .5); s += c * (smoothstep(1.02, 1.9, m) + .035) * k; w += k; } gl_FragColor = vec4(s / w, 1.); }', { tD: { value: main.texture }, uPx: V2() });
  const mDn = fsMat('uniform sampler2D tD; uniform vec2 uPx; varying vec2 vUv; void main(){ vec3 a = texture2D(tD, vUv).rgb * .5; for (int i = 0; i < 4; i++) a += texture2D(tD, vUv + uPx * (vec2(float(i & 1), float(i >> 1)) * 2. - 1.)).rgb * .125; gl_FragColor = vec4(a, 1.); }', { tD: T(), uPx: V2() });
  const mUp = fsMat('uniform sampler2D tD, tE; uniform vec2 uPx; varying vec2 vUv; void main(){ vec3 a = texture2D(tD, vUv).rgb * .2; for (int i = 0; i < 4; i++) { vec2 o = vec2(float(i & 1), float(i >> 1)) * 2. - 1.; a += texture2D(tD, vUv + uPx * o).rgb * .1 + texture2D(tD, vUv + uPx * 1.3 * vec2(o.x + o.y, o.y - o.x) * .5).rgb * .1; } gl_FragColor = vec4(texture2D(tE, vUv).rgb * .55 + a * .6, 1.); }', { tD: T(), tE: T(), uPx: V2() });
  const fin = fsMat(/* glsl */`uniform sampler2D tW, tB; uniform vec2 uPx; uniform float uSharp, uLow; varying vec2 vUv;
    // Khronos PBR Neutral: colours keep hue and saturation, only true highlights roll to white
    vec3 tone(vec3 c){ float p = max(c.r, max(c.g, c.b)); const float s = .72; if (p < s) return c; float d = 1. - s, n = 1. - d * d / (p + d - s); c *= n / p; return mix(c, vec3(n), 1. - 1. / (.12 * (p - n) + 1.)); }
    void main(){ vec3 c = texture2D(tW, vUv).rgb; if (uSharp > .01) { vec3 b = .25 * (texture2D(tW, vUv + vec2(uPx.x, 0.)).rgb + texture2D(tW, vUv - vec2(uPx.x, 0.)).rgb + texture2D(tW, vUv + vec2(0., uPx.y)).rgb + texture2D(tW, vUv - vec2(0., uPx.y)).rgb); c = max(c + clamp(c - b, -.08, .08) * uSharp, 0.); }
      c += texture2D(tB, vUv).rgb * .55; c = tone(c * .93);
      float l = dot(c, vec3(.2126,.7152,.0722)); c = max(mix(vec3(l), c, 1.04), 0.); // saturation
      c = mix(c * 12.92, 1.055 * pow(max(c, 1e-5), vec3(1. / 2.4)) - .055, step(.0031308, c)); c = mix(c, c * c * (3. - 2. * c), .16);
      vec2 q = vUv - .5; c = mix(c, vec3(dot(c, vec3(.3,.6,.1))) * vec3(.93,.90,1.04) + .04, uLow * smoothstep(.10, .55, dot(q, q) * 1.5)); // low energy: the edges lose their colour
      gl_FragColor = vec4(c, 1.); }`, { tW: { value: main.texture }, tB: { value: up[0].texture }, uPx: V2(), uSharp: { value: 0 }, uLow: { value: 0 } });
  let W = 4, H = 4, low = 0, nAO = 0; const px = (m, r) => m.uniforms.uPx.value.set(1 / r.width, 1 / r.height);
  return {
    main, fin, get size() { return [W, H]; },
    resize(w, h, k, samples, ao_) {
      W = Math.max(16, Math.round(w * k)); H = Math.max(16, Math.round(h * k)); nAO = ao_; if (main.samples !== samples) { main.samples = samples; main.dispose(); } main.setSize(W, H); ao.forEach(t => t.setSize(W >> 1, H >> 1));
      let a = W >> 2, b = H >> 2; for (let i = 0; i < NB; i++) { dn[i].setSize(Math.max(2, a), Math.max(2, b)); if (i < NB - 1) up[i].setSize(Math.max(2, a), Math.max(2, b)); a >>= 1; b >>= 1; } fin.uniforms.uSharp.value = k < .98 ? .6 : .15; fin.uniforms.uPx.value.set(1 / W, 1 / H);
    },
    get ao() { return nAO > 0; },
    // darkens creases in the world before the first-person kit is drawn on top
    occlude() {
      if (!nAO) return; const C = G.camera, e = C.projectionMatrix.elements; cam.uP.value.set(1 / e[0], 1 / e[5]); cam.uNF.value.set(C.near, C.far); mAO.uniforms.uN.value = nAO; px(mAO, main); drawFS(R, ao[0], mAO);
      mBl.uniforms.tD.value = ao[0].texture; mBl.uniforms.uS.value.set(1.3 / ao[0].width, 0); drawFS(R, ao[1], mBl); mBl.uniforms.tD.value = ao[1].texture; mBl.uniforms.uS.value.set(0, 1.3 / ao[0].height); drawFS(R, ao[0], mBl); mMul.uniforms.tD.value = ao[0].texture; drawFS(R, main, mMul);
    },
    finish(dt) {
      px(mPre, main); drawFS(R, dn[0], mPre); for (let i = 1; i < NB; i++) { mDn.uniforms.tD.value = dn[i - 1].texture; px(mDn, dn[i - 1]); drawFS(R, dn[i], mDn); }
      for (let i = NB - 2; i >= 0; i--) { mUp.uniforms.tD.value = i === NB - 2 ? dn[NB - 1].texture : up[i + 1].texture; mUp.uniforms.tE.value = dn[i].texture; px(mUp, dn[i + 1]); drawFS(R, up[i], mUp); }
      const P = G.player; low += ((P.alive ? Math.max(0, 1 - P.health / 50) : 1) - low) * Math.min(1, dt * 5); fin.uniforms.uLow.value = low * .85; drawFS(R, null, fin);
    },
  };
}
