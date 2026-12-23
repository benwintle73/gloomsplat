// Lighting model for every MeshStandard / MeshPhysical material: one sun, sky + warm bounce, analytic reflections, occlusion from the map, and the colour return.
// The hook sits on the material prototype, so materials made later get it too. Programs never depend on quality.
import * as THREE from 'three';
export const NF = 3; // pooled flash lights
// Each level's light. Written into the shader source when a level boots, so a mood costs nothing at run time.
const MOODS = {
  1: { // toy factory: clear midday
    sun: [-.46, .77, .44], sunC: '3.05, 2.62, 2.02', horizon: '.74,.92,1.', band: '', zenith: '.105,.41,.93', glow: '1.,.93,.80',
    bounce: '1.06,.86,.66', skyI: '1.0,1.04,1.34', rim: 'skyCol(swN) * .6 + .25', rimK: '.62', outer: ['0., 11.5', '69.'],
    cloud: 'vec3(1.10,1.06,1.02)', shade: '.70,.79,.98', belly: '.98,.80,.86', flare: '1.,.86,.60', fog: 0xd8efff, live: 17, ahead: 10 },
  2: { // candy kingdom: late golden candyfloss, turquoise overhead, peach-pink low down
    sun: [-.56, .62, .50], sunC: '2.92, 2.34, 1.70', horizon: '1.,.57,.49', band: 'c = mix(c, vec3(1.,.55,.72), .55 * exp(-pow((h - .20) * 6.5, 2.)));', zenith: '.07,.58,.72', glow: '1.,.80,.50',
    bounce: '1.10,.77,.73', skyI: '1.06,.98,1.24', rim: 'vec3(1.02,.98,.90)', rimK: '.80', outer: ['0., 0.', '57.'],
    cloud: 'mix(vec3(1.12,.80,.90), vec3(1.12,1.0,.92), smoothstep(-.5, .6, sin(uv.x * 25.13 + uv.y * 9.)))', shade: '.80,.60,.88', belly: '1.02,.66,.62', flare: '1.,.74,.42', fog: 0xffdcd2, live: 22, ahead: 12 },
};
export const SUN_DIR = new THREE.Vector3(); // toward the sun: behind the player's left shoulder as he heads north
export let mood, SKY, PARS, COLOUR, LIGHTS, INDIRECT;
export function setMood(id) { mood = MOODS[id] || MOODS[1]; SUN_DIR.fromArray(mood.sun).normalize(); build(mood); }
const v4 = (...a) => new THREE.Vector4(...a), T = () => ({ value: null });
export const U = {
  uToWorld: { value: new THREE.Matrix4() }, uVM: { value: 0 }, uTime: { value: 0 }, uShown: { value: 0 },
  uMask: T(), uNoise: T(), uOcc: T(), uSunS: T(), uSunD: T(), uSunSM: { value: new THREE.Matrix4() }, uSunDM: { value: new THREE.Matrix4() }, uSunPx: { value: v4() },
  uTier: { value: v4(4, 1, 0, 0) }, // shadow taps, wet lip
  uRoom: { value: Array.from({ length: 6 }, () => v4()) }, // 3 interiors: (centre xz, half xz), (top y, softness, 0, 0)
  uFP: { value: Array.from({ length: NF }, () => v4()) }, uFC: { value: Array.from({ length: NF }, () => v4()) }, uFN: { value: 0 },
};
function build(m) {
// sky colour by direction: shared by the sky, the haze and the reflections
SKY = /* glsl */`
uniform float uShown;
vec3 skyCol(vec3 d){
  float h = max(d.y, 0.), a = 1. - exp(-h * 3.2);
  vec3 c = mix(vec3(${m.horizon}), vec3(${m.zenith}), a); ${m.band}c = mix(c, vec3(${m.glow}), .55 * exp(-h * 9.) * (.55 - .45 * d.z));
  vec3 g = mix(vec3(.80,.82,.90), vec3(.46,.50,.66), a);
  return mix(g, c, smoothstep(0., .9, uShown));
}`;
PARS = /* glsl */`
uniform mat4 uToWorld, uSunSM, uSunDM; uniform float uVM, uTime, uKeep; uniform sampler2D uMask, uNoise, uOcc; uniform highp sampler2DShadow uSunS, uSunD; uniform vec4 uSunPx, uTier, uRoom[6], uFP[${NF}], uFC[${NF}]; uniform int uFN;
${SKY}
const vec3 SUN = vec3(${SUN_DIR.toArray().map(x => x.toFixed(5)).join()});
float swTap(highp sampler2DShadow s, vec3 c, vec2 px, int n){
  if (n <= 1) return texture(s, c);
  if (n <= 4) return .25 * (texture(s, c + vec3(-.7,-.3,0.) * px.xyx) + texture(s, c + vec3(.3,-.7,0.) * px.xyx) + texture(s, c + vec3(.7,.3,0.) * px.xyx) + texture(s, c + vec3(-.3,.7,0.) * px.xyx));
  float r = 0.; for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) r += texture(s, c + vec3(vec2(float(i), float(j)) * px * 1.35, 0.)) * (i == 0 ? 2. : 1.) * (j == 0 ? 2. : 1.); return r / 16.;
}
float swSun(vec3 p, vec3 n){
  int t = int(uTier.x); vec3 c = (uSunSM * vec4(p + n * .055, 1.)).xyz; float s = 1.;
  if (all(lessThan(abs(c - .5), vec3(.5)))) s = swTap(uSunS, c, uSunPx.xy, t);
  if (s > .01) { c = (uSunDM * vec4(p + n * .03, 1.)).xyz; vec2 e = abs(c.xy - .5); if (max(e.x, e.y) < .495) s = min(s, mix(swTap(uSunD, c, uSunPx.zw, t), 1., smoothstep(.42, .49, max(e.x, e.y)))); }
  return s;
}
// how far inside a room (0 outside .. 1 inside)
float swRoom(vec3 p){ float r = 0.; for (int i = 0; i < 3; i++) { vec4 a = uRoom[i * 2], b = uRoom[i * 2 + 1]; vec2 q = a.zw - abs(p.xz - a.xy); r = max(r, smoothstep(-.1, b.y, min(q.x, q.y)) * step(p.y, b.x)); } return r; }
// blurred height field of the map: soft contact and lane occlusion for walls, ground and creatures alike
float swOcc(vec3 p, vec3 n){ vec2 h = texture(uOcc, (p.xz + n.xz * .5 + vec2(32., 56.)) / vec2(64., 112.)).rg * 12.; vec2 x = max(h - max(p.y + n.y * .1, 0.), 0.); x /= x + vec2(1.4, 5.); return (1. - .60 * x.r) * (1. - .38 * x.g); }
// analytic environment: sky, sunny haze, warm floor. Blurs with roughness.
vec3 swEnv(vec3 d, float rough, float room, float occ, vec3 warm){
  float e = .06 + rough * .7, up = smoothstep(-e, e, d.y); vec3 s = skyCol(normalize(vec3(d.x, max(d.y, 0.) * (1. - .5 * rough) + rough * .2, d.z)));
  s += vec3(1.,.95,.85) * smoothstep(.55, 1., d.y) * .35 * (1. - rough); // soft overhead card: gives vinyl its broad top highlight
  vec3 c = mix(warm * .42, s, up) * occ;
  vec3 r = mix(vec3(.38,.32,.30), vec3(.95,.86,.74), up) + vec3(1.2,1.1,.95) * smoothstep(.93 - rough * .3, 1., d.y) * (1. - rough);
  return mix(c, r, room * .85);
}
float swLum(vec3 c){ return dot(c, vec3(.2126,.7152,.0722)); }
`;
// after normal maps: diffuse, roughness and metalness are final here
COLOUR = /* glsl */`
#include <normal_fragment_maps>
vec3 swP = (uToWorld * vec4(-vViewPosition, 1.)).xyz; mat3 swR = mat3(uToWorld); vec3 swG = normalize(swR * nonPerturbedNormal);
float swC = 1., swWet = 0., swDist = length(vViewPosition);
if (uVM < .5 && uKeep < .5) {
  vec2 q = abs(swP.xz + vec2(${m.outer[0]})); float outer = smoothstep(0., 2., max(q.x - 33., q.y - ${m.outer[1]}));
  vec2 k = texture(uMask, (swP.xz + swG.xz * .3 + vec2(32., 56.)) / vec2(64., 112.)).rg; float m = k.r, fresh = k.g;
  vec4 nz = texture(uNoise, swP.xz * .19 + swP.y * vec2(.13, -.17)); float mid = 4. * m * (1. - m);
  float a = m * 1.7 - .35 + ((nz.r - .5) * 1.15 + (nz.g - .5) * .35) * (.35 + .65 * mid) - swP.y * .05 * mid; // blobby edge; colour climbs walls from the floor up
  float w = clamp(fwidth(a), .006, .25); swC = m > .996 ? 1. : m < .004 ? 0. : smoothstep(.5 - w, .5 + w, a);
  float band = swC * (1. - smoothstep(.66, .66 + max(.30, w), a)) * step(m, .996); swWet = max(band, fresh * swC);
  vec3 c = diffuseColor.rgb; float L = swLum(c), t = sqrt(L);
  vec3 grey = mix(.085, .70, t) * vec3(.945, .955, 1.12);
  if (swWet > .003) { // wet paint: the surface's own hue, richer, with a lively rim of palette colour while it moves
    vec3 rich = max(mix(vec3(L), c, 1.0 + .45 * swWet), 0.) * (1. + .22 * swWet); float hu = texture(uNoise, swP.xz * .035 + swP.y * .012).b * 2.6 + uTime * .05; vec3 pc = clamp(abs(fract(hu + vec3(0., .667, .333)) * 6. - 3.) - 1., 0., 1.); pc = mix(vec3(1.), pc, .82); pc *= pc;
    c = mix(rich, pc, band * mix(.22, .85, clamp(fresh * 2.5, 0., 1.)));
    if (uTier.y > .5 && band > .003 && swDist < 30.) { vec3 px = dFdx(-vViewPosition), py = dFdy(-vViewPosition), r1 = cross(py, normal), r2 = cross(normal, px); float det = dot(px, r1), hgt = smoothstep(.44, .60, a) ; vec3 gr = sign(det) * (dFdx(hgt) * r1 + dFdy(hgt) * r2); normal = normalize(max(abs(det), 1e-7) * normal - gr * .06 * smoothstep(.16, .03, w)); }
  }
  float far = smoothstep(.05, .95, uShown); swC = mix(swC, far, outer); swWet *= 1. - outer;
  diffuseColor.rgb = mix(grey, c, swC);
  metalnessFactor *= mix(.15, 1., swC); roughnessFactor = mix(max(roughnessFactor, .62), roughnessFactor, swC); roughnessFactor = mix(roughnessFactor, .10, swWet * .9);
}
`;
LIGHTS = /* glsl */`
#include <lights_fragment_begin>
vec3 swN = swR * normal, swVw = swR * geometryViewDir; float swIn = swRoom(swP), swSh = swSun(swP, swG), swA = uVM > .5 ? 1. : swOcc(swP, swN);
totalEmissiveRadiance *= mix(.12, 1., swC);
#ifdef USE_CLEARCOAT
material.clearcoat = mix(material.clearcoat * mix(.3, 1., swC), 1., swWet * .6);
#endif
{
  vec3 sunC = mix(vec3(2.50,2.42,2.42), vec3(${m.sunC}), swC); float nl = dot(swN, SUN);
  directLight.direction = normalize(SUN * swR); directLight.color = sunC * swSh * (1. - .16 * uVM); directLight.visible = true;
  RE_Direct(directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight);
  // wrap past the terminator, tinted by the surface itself: soft vinyl, not stone
  float wr = max((nl + .38) / 1.38, 0.) - max(nl, 0.); vec3 D = material.diffuseContribution; reflectedLight.directDiffuse += D * (.4 + D / (max(D.r, max(D.g, D.b)) + .05)) * sunC * wr * .30 * mix(mix(.35, 1., swSh), .9, uKeep * (1. - uVM)) * (1. - .5 * uVM) * swA * (1. - swIn);
  for (int i = 0; i < uFN; i++) { vec3 l = uFP[i].xyz - swP; float d2 = dot(l, l), r = uFP[i].w; if (d2 > r * r) continue; float w = 1. - d2 / (r * r); reflectedLight.directDiffuse += D * uFC[i].rgb * w * w * (.35 + .65 * max(dot(swN, l) / sqrt(d2 + .01), 0.)) / (d2 + .6) * RECIPROCAL_PI; }
}`;
INDIRECT = /* glsl */`
{
  vec3 warm = mix(vec3(1.0,.98,1.07), vec3(${m.bounce}), swC); float up = swN.y * .5 + .5;
  vec3 skyI = mix(vec3(1.18,1.18,1.40), vec3(${m.skyI}), swC); vec3 irr = mix(warm * .74, skyI * .92, up) * swA;
  vec3 fill = mix(mix(vec3(1.12,1.08,1.20), vec3(1.16,.98,.90), swC), mix(vec3(1.95,1.92,2.05), vec3(2.12,1.92,1.64), swC), smoothstep(-.2, 1.1, up)) * (.72 + .28 * swA) * mix(1.25, 1.6, swC);
  irradiance += mix(irr, fill, swIn * .9);
  vec3 rf = reflect(-swVw, swN); radiance += swEnv(rf, material.roughness, swIn, swA, warm); iblIrradiance += irradiance * .6;
  #ifdef USE_CLEARCOAT
  vec3 cn = swR * geometryClearcoatNormal; clearcoatRadiance += swEnv(reflect(-swVw, cn), material.clearcoatRoughness, swIn, swA, warm);
  #endif
  // rim: a thin sky-lit edge, stronger on creatures and the player's kit
  float fr = pow(1. - max(dot(swN, swVw), 0.), 3.5); reflectedLight.indirectDiffuse += (${m.rim}) * (diffuseColor.rgb * .6 + .16) * fr * smoothstep(-.3, .6, swN.y + .25) * mix(.16, uVM > .5 ? .16 : ${m.rimK}, uKeep);
}
#ifdef USE_LIGHTMAP
irradiance += texture2D(lightMap, vLightMapUv).rgb * lightMapIntensity;
#endif`;
}
const FOG = /* glsl */`
#ifdef USE_FOG
if (uVM < .5) { vec3 d = -swVw; float f = 1. - exp(-max(swDist - 12., 0.) * .0042); gl_FragColor.rgb = mix(gl_FragColor.rgb, skyCol(vec3(d.x, max(d.y, 0.) * .6 + .03, d.z)), min(f, .72)); }
#endif`;
function patch(sh, m) {
  for (const k in U) sh.uniforms[k] = U[k]; sh.uniforms.uKeep = { get value() { return m.userData.keepColour ? 1 : 0; }, set value(_) { } };
  const rep = (a, b) => { if (!sh.fragmentShader.includes(a)) console.warn('render hook: missing', a, m.name); sh.fragmentShader = sh.fragmentShader.replace(a, () => b); };
  rep('#include <lights_pars_begin>', '#include <lights_pars_begin>\n' + PARS); rep('#include <normal_fragment_maps>', COLOUR); rep('#include <lights_fragment_begin>', LIGHTS); rep('#include <lights_fragment_maps>', INDIRECT); rep('#include <fog_fragment>', FOG);
}
// A material may still set its own onBeforeCompile and customProgramCacheKey: ours always runs after them.
const P = THREE.MeshStandardMaterial.prototype, own = new WeakMap(), ownKey = new WeakMap();
Object.defineProperty(P, 'onBeforeCompile', { configurable: true, get() { const f = own.get(this); return function (sh, r) { f?.call(this, sh, r); if (this.isMaterial) patch(sh, this); }; }, set(f) { own.set(this, f); } });
Object.defineProperty(P, 'customProgramCacheKey', { configurable: true, get() { const k = ownKey.get(this), f = own.get(this); return () => 'splat|' + (k ? k.call(this) : f ? f.toString() : ''); }, set(f) { ownKey.set(this, f); } });
// tileable smooth noise, four independent channels
export function makeNoise(n = 128) {
  const d = new Uint8Array(n * n * 4); let s = 7; const rnd = () => (s = s * 16807 % 2147483647) / 2147483647;
  for (let c = 0; c < 4; c++) { const acc = new Float32Array(n * n); let amp = 1; for (const f of [5, 11, 23]) { const g = Float32Array.from({ length: f * f }, rnd); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const u = x / n * f, v = y / n * f, i = u | 0, j = v | 0, a = u - i, b = v - j, q = a * a * (3 - 2 * a), w = b * b * (3 - 2 * b), h = (X, Y) => g[Y % f * f + X % f]; acc[y * n + x] += amp * ((h(i, j) * (1 - q) + h(i + 1, j) * q) * (1 - w) + (h(i, j + 1) * (1 - q) + h(i + 1, j + 1) * q) * w); } amp *= .4; }
    let lo = 9, hi = -9; for (const v of acc) { lo = Math.min(lo, v); hi = Math.max(hi, v); } for (let i = 0; i < n * n; i++) d[i * 4 + c] = (acc[i] - lo) / (hi - lo) * 255; }
  const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
}
