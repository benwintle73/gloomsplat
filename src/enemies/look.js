// How a creature looks. One material per creature, one shared shader, no textures: every pattern, the eyes, the mouth and the
// paint blotches are drawn from the rest-pose position, so they stay razor sharp at any distance and cost no download.
import * as THREE from 'three';
export const BLOTS = 7, KINDS = ['lop', 'horn', 'sprout'];
const c = h => new THREE.Color(h);
// grey and grumpy                 body       belly      accent     pattern
const GLOOM = [[c('#8d92ae'), c('#bfc3d6'), c('#666b8c'), c('#767b9b')], [c('#8488a5'), c('#b8bbd0'), c('#c9c4d6'), c('#696e8d')], [c('#9797ae'), c('#c2c2d4'), c('#6c6f90'), c('#7c7d99')]];
// bright and happy: two or three colourways per kind
const GLOW = [
  [[c('#ff5f86'), c('#ffe3d0'), c('#ffc928'), c('#ff93ac')], [c('#ff8a22'), c('#fff0cf'), c('#2fb6ff'), c('#ffb14d')], [c('#25b8ff'), c('#e8fbff'), c('#ff7ab4'), c('#79dcff')]],
  [[c('#24c98f'), c('#f6ffcf'), c('#ff9a2e'), c('#0fa77e')], [c('#8a5cf6'), c('#ffe0f4'), c('#ffd23c'), c('#6c3fe0')], [c('#ff5a4e'), c('#fff0d8'), c('#38dcc0'), c('#e23a4e')]],
  [[c('#ffce2b'), c('#fff8dc'), c('#ff5a9c'), c('#ff9f2a')], [c('#ff77c0'), c('#fff0fa'), c('#7be04a'), c('#e353a8')], [c('#7bd938'), c('#faffd8'), c('#8a5cf6'), c('#4bb52c')]],
];
export const PAINT = ['#ffd23c', '#2fd6a0', '#ff8fd0', '#38a4ff', '#ff9a2e', '#9a6bff'].map(c); // never red: this is paint, and must look like it
export const GOO = c('#a78bfa');
const PV = `attribute vec4 aMask; varying vec4 vMask; varying vec3 vB;
`, PF = `varying vec4 vMask; varying vec3 vB;
uniform vec3 uGrey[4], uHappy[4], uBlotC[${BLOTS}], uGoo; uniform vec4 uBlot[${BLOTS}], uSweep, uMouth, uEyes; uniform float uKind, uT, uFlash; uniform vec3 uEar[7];
vec3 gEmit; float gRough, gBump;
float aaStep(float e, float x) { float w = fwidth(x) * .75 + 1e-5; return smoothstep(e - w, e + w, x); }
float wob(vec3 p) { return sin(p.x * 23. + p.y * 11.) * sin(p.y * 19. - p.z * 17.) * .5 + sin(p.z * 31. + p.x * 13. + p.y * 7.) * .28; }
float dot3(vec3 p, vec3 q, float r) { return 1. - aaStep(r, distance(p, q)); }
float along(vec3 q) { float b = 9., u = 0.; for (int i = 0; i < 6; i++) { vec3 a = uEar[i], d = uEar[i + 1] - a; float h = dot(q - a, d) / dot(d, d), c = clamp(h, 0., 1.), e = distance(q, a + d * c); if (e < b) { b = e; u = (float(i) + (i == 0 ? min(h, 1.) : c)) / 6.; } } return u; }
vec3 skin(vec3 C[4], vec3 p, vec4 m) {
  vec3 col = C[0], q = vec3(abs(p.x), p.yz); bool face = p.z < 0.; float u = m.g, body = 1. - step(.015, max(m.g, m.b));
  if (uKind < .5) { // soft round spots over the back and brow
    float s = max(max(dot3(q, vec3(.0, .93, .22), .085), dot3(q, vec3(.20, .80, .235), .062)), max(dot3(q, vec3(.13, .60, .315), .075), dot3(q, vec3(.30, .50, .17), .058)));
    s = max(s, max(dot3(q, vec3(.10, 1.0, -.06), .042), dot3(q, vec3(.27, .93, -.03), .035))); col = mix(col, C[3], s * body);
    if (u > 0. && q.x > .11) { u = along(q); col = mix(col, C[2], aaStep(.62, u)); col = mix(col, C[3], aaStep(.52, u) * (1. - aaStep(.57, u))); } else if (u > 0. && p.z < .2) col = mix(col, C[2], aaStep(1.085, p.y)); col = mix(col, C[2], 1. - aaStep(.133, distance(p, vec3(0., .345, .432))));
  } else if (uKind < 1.5) { // banded back, striped horns, soft plates
    float b = sin((p.y + p.z * .25) * 34.); float side = smoothstep(-.03, .07, p.z + .05); col = mix(col, C[3], aaStep(.25, b) * aaStep(.0, p.z - .02 - .1 * cos(p.y * 34.)) * body * side);
    float plate = aaStep(1.075, length((p - vec3(0., .62, .0)) / vec3(9., .47, .325))) * step(abs(p.x), .05) * step(.52, p.y) * step(.05, p.z) * body; col = mix(col, C[2], plate);
    if (p.y > .9 && u > 0.) { u = q.x > .09 ? along(q) : (p.y - 1.0) * 3.; float h = aaStep(.10, u); col = mix(col, C[2], h); col = mix(col, C[1], h * aaStep(.2, sin(u * 21.))); } else if (u > 0.) { col = mix(col, C[3], aaStep(.3, sin(u * 26.)) * step(u, .9)); col = mix(col, C[2], aaStep(.9, u)); }
  } else { // dipped cap, freckles, leaf fins with a bright middle, glowing bobble
    float cap = p.y - .945 + .028 * cos(atan(p.x, p.z) * 7.); col = mix(col, C[3], aaStep(0., cap) * body);
    col = mix(col, C[3], max(dot3(q, vec3(.255, .69, .17), .032), max(dot3(q, vec3(.17, .73, .245), .03), dot3(q, vec3(.27, .57, .19), .026))) * body);
    if (p.y > .7 && abs(p.x) > .2 && u > 0.) { float leaf = abs((p.y - .80) - (abs(p.x) - .27) * .66) / (.075 * sin(clamp(u * 1.02, 0., 1.) * 3.0) + .001); col = mix(col, C[2], (1. - aaStep(.62, leaf)) * aaStep(.22, u) * (1. - aaStep(.90, u))); }
    else if (u > 0.) col = mix(mix(col, C[3], aaStep(.25, u)), C[2], aaStep(.92, u));
  }
  if (face) col = mix(col, C[1], (1. - aaStep(1., length((p.xy - vec2(0., .325)) / vec2(.215, .172)))) * body);
  if (m.b > .01) col = mix(col, C[3], max(aaStep(.592 + .008 * sin(atan(p.y - .45, p.z) * 5.), q.x), (1. - aaStep(.118 + .01 * sin(atan(p.z + .02, q.x - .155) * 5.), p.y)) * step(q.x, .4))); return col;
}
void creature(inout vec3 col, float ao) {
  gEmit = vec3(0.); gRough = .42; gBump = 0.; vec3 p = vB; float id = vMask.a;
  float sd = distance(p, uSweep.xyz) + wob(p) * .035, k = 1. - aaStep(uSweep.w, sd), band = k * smoothstep(uSweep.w - .30, uSweep.w - .02, sd) * step(uSweep.w, 2.);
  if (id > .7) { col = uGoo * (.86 + .2 * wob(p * 1.6)); gRough = .12; gEmit = uGoo * .28; return; }
  if (id > .1 && id < .5) { // eye: everything measured as an angle from the way it looks
    vec3 d = normalize(p - vec3(id > .3 ? .133 : -.133, .775, -.185)); float a = acos(clamp(-d.z, -1., 1.)), P = uEyes.x; vec2 e = d.xy;
    vec3 white = mix(vec3(1., .93, .62), vec3(1.), k), iris = mix(vec3(.16, .13, .33), mix(uHappy[2], uHappy[0], .25) * .8, k), ink = vec3(.018, .022, .075);
    float ir = P * mix(1.16, 1.42, k), inIris = 1. - aaStep(ir, a); col = white; vec3 ic = iris * (1. + 1.1 * smoothstep(.0, -.6, e.y) * k); col = mix(col, ic, inIris); col = mix(col, ink, 1. - aaStep(P, a)); col = mix(col, ink, aaStep(ir * .93, a) * inIris * .8);
    if (uEyes.y > .01) { float an = atan(e.y, e.x), sp = sin(a * 17. - an + uT * 9. * (id > .3 ? 1. : -1.)); vec3 s = mix(white, vec3(.30, .20, .62), aaStep(0., sp) * (1. - aaStep(.98, a))); col = mix(col, s, uEyes.y); }
    float gl = max(1. - aaStep(.155, distance(e, vec2(.17, .22))), 1. - aaStep(.075, distance(e, vec2(-.16, -.15)))); if (uEyes.z > .01) gl = max(gl, uEyes.z * (1. - aaStep(.07, distance(e, vec2(-.02, .30))))); gl *= 1. - uEyes.y; col = mix(col, vec3(1.), gl);
    float lit = (1. - inIris) * (1. - k); gEmit = white * uEyes.w * lit + vec3(.55) * gl + iris * inIris * k * .12; gRough = .07; col *= mix(.72, 1., smoothstep(1.7, 1.0, a)); return;
  }
  vec3 g0 = skin(uGrey, p, vMask), g1 = skin(uHappy, p, vMask); if (id > .5) { g0 = mix(uGrey[0], uGrey[3], .55); g1 = mix(uHappy[0], uHappy[3], .5); }
  col = mix(g0, g1, k); vec3 warm = mix(vec3(.62, .60, .86), mix(uHappy[0], vec3(1.), .25), k); float o = smoothstep(.25, .98, ao); col *= mix(warm * .62, vec3(1.), o);
  if (id < .1 && p.z < -.05 && max(vMask.g, vMask.b) < .02) {
    vec2 ck = vec2(abs(p.x) - .238, p.y - .585); float cm = 1. - smoothstep(.030, .062, length(ck * vec2(1., 1.18))); vec3 cc = mix(vec3(.93, .55, .86), vec3(1., .30, .40), k); col = mix(col, cc, cm * .8); gEmit += cc * cm * mix(.42, .10, k);
    // mouth: uMouth = curve, open, half width, teeth
    float w = uMouth.z, x = p.x / w, x2 = x * x, y = p.y - .558, mid = uMouth.x * .062 * (x2 - .35), op = uMouth.y * (1. - x2) * .115, up = mid + op * .22, lo = mid - op * .9, th = .0085 * smoothstep(1.12, .75, abs(x)) + .0015;
    if (abs(x) < 1.12 && abs(y) < .16) { float ins = min(up + th - y, y - lo + th); float m = aaStep(0., ins) * (1. - aaStep(1.06, abs(x))); vec3 mc = mix(vec3(.09, .035, .12), vec3(.26, .03, .12), k);
      float inner = min(up - y, y - lo); if (op > .004) { mc = mix(mc, vec3(1., .36, .42), aaStep(0., -.45 * op - (y - mid) - .10 * x2) * aaStep(.003, inner)); float t = uMouth.w * aaStep(.001, inner), top = aaStep(0., y - (up - .021 - op * .05)); mc = mix(mc, vec3(1., .98, .92), t * top * (1. - aaStep(.80, abs(x)))); }
      col = mix(col, mc, m); gRough = mix(gRough, .25, m); gEmit *= 1. - m; }
    if (k < .5) { float tx = abs(abs(p.x) - .052), ty = y - lo - .002; float t = (1. - aaStep(.0165 * (1. - ty / .044), tx)) * step(0., ty) * step(ty, .044); col = mix(col, vec3(.94, .93, .87), t); }
  }
  for (int i = 0; i < ${BLOTS}; i++) { // wet paint
    float r = uBlot[i].w; if (r <= 0.) continue; vec3 q = p - uBlot[i].xyz; if (q.y < 0.) q.y *= .62 + .16 * sin(p.x * 70. + float(i)); float ds = length(q) / r + wob(p * 1.5 + float(i) * 1.7) * .22, m = (1. - aaStep(1., ds)) * (1. - k); if (m <= 0.) continue;
    col = mix(col, uBlotC[i] * (.92 + .2 * smoothstep(1., .5, ds)), m); gRough = mix(gRough, .10, m); gEmit = mix(gEmit, uBlotC[i] * .10, m); gBump += m * smoothstep(1., .72, ds);
  }
  vec3 rb = clamp(abs(fract((uSweep.w - sd) * 3.3 + vec3(0., .667, .333)) * 6. - 3.) - 1., 0., 1.); rb = mix(vec3(1., .97, .85), rb, .62 * smoothstep(.02, .06, uSweep.w - sd)); col = mix(col, rb, min(1., band * 1.6)); gEmit += rb * band * .55 + uFlash * vec3(.9, .85, .8) * (.25 + .75 * k); gRough = mix(gRough, .33, k);
}
`;
const dfd = `
{ vec3 dx = dFdx(-vViewPosition), dy = dFdy(-vViewPosition); float hx = dFdx(gBump) * .006, hy = dFdy(gBump) * .006; vec3 r1 = cross(dy, normal), r2 = cross(normal, dx); float dt = dot(dx, r1); normal = normalize(abs(dt) * normal - sign(dt) * (hx * r1 + hy * r2)); }`;
export function makeLook() {
  const V4 = (x = 0, y = 0, z = 0, w = 0) => new THREE.Vector4(x, y, z, w), blank = () => Array.from({ length: 4 }, () => c(0));
  const U = { uGrey: { value: blank() }, uHappy: { value: blank() }, uKind: { value: 0 }, uT: { value: 0 }, uFlash: { value: 0 }, uEar: { value: Array.from({ length: 7 }, () => new THREE.Vector3()) }, uGoo: { value: GOO.clone() }, uSweep: { value: V4() }, uMouth: { value: V4(0, 0, .1, 0) }, uEyes: { value: V4(.4, 0, 0, .5) }, uBlot: { value: Array.from({ length: BLOTS }, () => V4()) }, uBlotC: { value: Array.from({ length: BLOTS }, () => c(0)) } };
  const m = new THREE.MeshStandardMaterial({ name: 'gloom', color: 0xffffff, roughness: 1, metalness: 0 }); m.userData.keepColour = true; m.userData.noWet = true; m.U = U;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U); const v = s.vertexShader, f = s.fragmentShader;
    s.vertexShader = PV + v.replace('#include <begin_vertex>', '#include <begin_vertex>\nvMask = aMask; vB = position;');
    s.fragmentShader = PF + f.replace('#include <color_fragment>', '#include <color_fragment>\ncreature(diffuseColor.rgb, vMask.r);').replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = gRough;').replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>' + dfd)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += gEmit; { float rim = pow(1. - clamp(dot(normal, normalize(vViewPosition)), 0., 1.), 3.2); totalEmissiveRadiance += rim * (diffuseColor.rgb * .55 + .08) * smoothstep(.3, .9, vMask.r); }');
  };
  m.customProgramCacheKey = () => 'gloom3'; return m;
}
export const colourways = k => GLOW[k].length;
export function dress(U, kind, way) { U.uKind.value = kind; for (let i = 0; i < 4; i++) { U.uGrey.value[i].copy(GLOOM[kind][i]); U.uHappy.value[i].copy(GLOW[kind][way][i]); } U.uSweep.value.set(0, .6, 0, -1); U.uFlash.value = 0; for (const b of U.uBlot.value) b.w = 0; return GLOW[kind][way][0].getHex(); }
