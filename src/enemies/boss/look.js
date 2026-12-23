// How the giant looks. Same recipe as ../look.js (no textures, everything drawn from the rest pose), plus what makes it the health
// bar: wet patches where paint lands, and a level of bright happy colour that rises through the whole body, a third per phase.
import * as THREE from 'three';
export const PATCHES = 18, GOO = new THREE.Color('#a78bfa');
const c = h => new THREE.Color(h), V4 = (x = 0, y = 0, z = 0, w = 0) => new THREE.Vector4(x, y, z, w);
//                 body          belly         ears, spots   mitts, brows
const GREY = [c('#8488a6'), c('#bdc1d6'), c('#6b7092'), c('#5d6284')], HAPPY = [c('#19c3dc'), c('#fff1c4'), c('#ff6fae'), c('#1391d0')];
export const PAINT = ['#ffd23c', '#ff8fd0', '#2fd6a0', '#ff9a2e', '#38a4ff', '#9a6bff'].map(c);
const PV = `attribute vec4 aMask; varying vec4 vMask; varying vec3 vB; uniform vec3 uJig; uniform vec4 uRip; uniform float uTv;
`, PF = `varying vec4 vMask; varying vec3 vB;
uniform vec3 uGrey[4], uHappy[4], uBlotC[${PATCHES}], uGoo; uniform vec4 uBlot[${PATCHES}], uMouth, uEyes; uniform float uT, uFlash, uLevel, uGlow;
vec3 gEmit; float gRough, gBump;
float aaStep(float e, float x) { float w = fwidth(x) * .75 + 1e-5; return smoothstep(e - w, e + w, x); }
float wob(vec3 p) { return sin(p.x * 23. + p.y * 11.) * sin(p.y * 19. - p.z * 17.) * .5 + sin(p.z * 31. + p.x * 13. + p.y * 7.) * .28; }
float dot3(vec3 p, vec3 q, float r) { return 1. - aaStep(r, distance(p, q)); }
vec3 skin(vec3 C[4], vec3 p, vec4 m) {
  vec3 col = C[0], q = vec3(abs(p.x), p.yz); float body = 1. - step(.015, max(m.g, m.b));
  float s = max(max(dot3(q, vec3(.0, 1.02, .33), .115), dot3(q, vec3(.30, .84, .30), .085)), max(dot3(q, vec3(.20, .60, .45), .105), dot3(q, vec3(.47, .50, .24), .085)));
  s = max(s, max(dot3(q, vec3(.40, .72, .12), .05), dot3(q, vec3(.22, 1.13, .11), .055))); col = mix(col, C[3], s * body * .8);
  col = mix(col, C[1], 1. - aaStep(.122, distance(p, vec3(0., .30, .485))));
  if (p.z < 0.) { // belly, a stitch of a navel
    vec2 b = (p.xy - vec2(0., .385)) / vec2(.335, .222); col = mix(col, C[1], (1. - aaStep(1., length(b))) * body);
    vec2 n = p.xy - vec2(0., .40); float a = atan(n.y, n.x), r = length(n); col = mix(col, C[0] * .75, (1. - aaStep(.0042, abs(r - .0045 * (a + 3.1416) - .004))) * step(r, .034) * body);
  }
  if (m.g > .015 && p.z < .0) col = mix(col, C[2], (1. - aaStep(1., length((q.xy - vec2(.545, 1.085)) / vec2(.082, .090)))));   // inner ear
  if (m.b > .01) col = mix(col, C[3], max(aaStep(.765 + .010 * sin(atan(p.y - .48, p.z + .05) * 5.), q.x), (1. - aaStep(.150 + .014 * sin(atan(p.z + .10, q.x - .26) * 5.), p.y)) * step(q.x, .6)));
  return col;
}
void giant(inout vec3 col, float ao) {
  gEmit = vec3(0.); gRough = .42; gBump = 0.; vec3 p = vB; float id = vMask.a;
  float an = atan(p.x, p.z), hy = p.y + .030 * sin(an * 7.) + .016 * sin(an * 13. + 1.) + .008 * wob(p), k = 1. - aaStep(uLevel, hy), edge = k * smoothstep(uLevel - .11, uLevel - .004, hy);
  if (id > .9) { // crown: gold with a sweet on every point. It never lost its colour, it was stolen last
    int i = int(vMask.b * 10. + .5); i -= (i / 3) * 3; vec3 sw = i == 0 ? vec3(.95, .10, .28) : i == 1 ? vec3(.10, .62, .95) : vec3(.20, .80, .35);
    float w = aaStep(.5, vMask.g); col = mix(vec3(1., .60, .07), sw, w) * mix(.62, 1., smoothstep(.2, .9, ao)); gRough = mix(.24, .10, w); gEmit = col * .16; return; }
  if (id > .75) { col = uGoo * (.86 + .2 * wob(p * 1.6)); gRough = .12; gEmit = uGoo * .28; return; }
  float up = smoothstep(.80, 1.0, uLevel); // the face changes in one go, at the very end
  if (id > .1 && id < .5) { // eyes, measured as an angle from the way they look
    vec3 d = normalize(p - vec3(id > .3 ? .158 : -.158, .865, -.262)); float a = acos(clamp(-d.z, -1., 1.)), P = uEyes.x; vec2 e = d.xy; k = up;
    vec3 white = mix(vec3(1., .93, .62), vec3(1.), k), iris = mix(vec3(.16, .13, .33), vec3(.80, .22, .45), k), ink = vec3(.018, .022, .075); float ir = P * mix(1.16, 1.42, k), inIris = 1. - aaStep(ir, a);
    col = mix(white, iris * (1. + 1.1 * (1. - smoothstep(-.6, .0, e.y)) * k), inIris); col = mix(col, ink, 1. - aaStep(P, a)); col = mix(col, ink, aaStep(ir * .93, a) * inIris * .8);
    if (uEyes.y > .01) { float aa = atan(e.y, e.x), sp = sin(a * 17. - aa + uT * 7. * (id > .3 ? 1. : -1.)); col = mix(col, mix(white, vec3(.30, .20, .62), aaStep(0., sp) * (1. - aaStep(.98, a))), uEyes.y); }
    float gl = max(1. - aaStep(.155, distance(e, vec2(.17, .22))), 1. - aaStep(.075, distance(e, vec2(-.16, -.15)))); gl = max(gl, uEyes.z * (1. - aaStep(.07, distance(e, vec2(-.02, .30))))) * (1. - uEyes.y); col = mix(col, vec3(1.), gl);
    gEmit = white * uEyes.w * (1. - inIris) * (1. - k) * .8 + vec3(.5) * gl; gRough = .07; col *= mix(.72, 1., 1. - smoothstep(1.0, 1.7, a)); return;
  }
  vec3 g0 = skin(uGrey, p, vMask), g1 = skin(uHappy, p, vMask);
  if (id > .65) { g0 = uGrey[3] * .62; g1 = uHappy[3] * .62; k = up; edge = 0.; gRough = .6; } else if (id > .5) { g0 = mix(uGrey[0], uGrey[3], .45); g1 = mix(uHappy[0], uHappy[3], .45); k = up; edge = 0.; }
  col = mix(g0, g1, k); vec3 warm = mix(vec3(.62, .60, .86), mix(uHappy[0], vec3(1.), .25), k); col *= mix(warm * .60, vec3(1.), smoothstep(.25, .98, ao));
  if (id < .1 && p.z < -.1 && max(vMask.g, vMask.b) < .02) {
    vec2 ck = vec2(abs(p.x) - .292, p.y - .672); float cm = 1. - smoothstep(.040, .078, length(ck * vec2(1., 1.18))); vec3 cc = mix(vec3(.93, .55, .86), vec3(1., .36, .55), k); col = mix(col, cc, cm * .8); gEmit += cc * cm * mix(.38, .10, k);
    // mouth: uMouth = curve, open, half width, teeth
    float w = uMouth.z * 1.42, x = p.x / w, x2 = x * x, y = p.y - .632, mid = uMouth.x * .078 * (x2 - .35), op = uMouth.y * (1. - x2) * .135, tp = mid + op * .22, lo = mid - op * .9, th = .0115 * (1. - smoothstep(.75, 1.12, abs(x))) + .002;
    if (abs(x) < 1.12 && abs(y) < .2) { float ins = min(tp + th - y, y - lo + th), m = aaStep(0., ins) * (1. - aaStep(1.06, abs(x))), inner = min(tp - y, y - lo); vec3 mc = mix(vec3(.09, .035, .12), vec3(.26, .03, .12), k);
      if (op > .004) { mc = mix(mc, vec3(1., .36, .42), aaStep(0., -.45 * op - (y - mid) - .12 * x2) * aaStep(.004, inner)); float t = uMouth.w * aaStep(.001, inner), top = aaStep(0., y - (tp - .026 - op * .05)); mc = mix(mc, vec3(1., .98, .92), t * top * (1. - aaStep(.80, abs(x)))); }
      col = mix(col, mc, m); gRough = mix(gRough, .25, m); gEmit *= 1. - m; }
    if (up < 1.) for (int i = 0; i < 2; i++) { // one big snaggle tooth, one small one
      float big = i == 0 ? 1. : .62, tx = abs(p.x - (i == 0 ? .078 : -.070)), ty = y - lo - .002, hh = .074 * big; col = mix(col, vec3(.96, .94, .86), (1. - up) * (1. - aaStep(.026 * big * sqrt(max(0., 1. - ty / hh)), tx)) * step(0., ty) * step(ty, hh)); }
  }
  if (id < .1) for (int i = 0; i < ${PATCHES}; i++) { // wet paint
    float r = uBlot[i].w; if (r <= 0.) continue; vec3 q = p - uBlot[i].xyz; if (q.y < 0.) q.y *= .60 + .16 * sin(p.x * 44. + float(i)); float ds = length(q) / r + wob(p * .9 + float(i) * 1.7) * .20, m = (1. - aaStep(1., ds)) * (1. - k); if (m <= 0.) continue;
    col = mix(col, uBlotC[i] * (.92 + .2 * (1. - smoothstep(.5, 1., ds))), m); gRough = mix(gRough, .10, m); gEmit = mix(gEmit, uBlotC[i] * .12, m); gBump += m * (1. - smoothstep(.74, 1., ds));
  }
  if (id < .1) gBump += k * (1. - smoothstep(uLevel - .03, uLevel, hy)); // the bright coat is thick, too
  vec3 rb = clamp(abs(fract((uLevel - hy) * 6. + vec3(0., .667, .333)) * 6. - 3.) - 1., 0., 1.); rb = mix(vec3(1., .97, .85), rb, .62); col = mix(col, rb, edge * uGlow); gEmit += rb * edge * uGlow * .6 + uFlash * vec3(.9, .85, .8); gRough = mix(gRough, .30, k * step(id, .1));
}
`;
const DFD = `
{ vec3 dx = dFdx(-vViewPosition), dy = dFdy(-vViewPosition); float hx = dFdx(gBump) * .018, hy = dFdy(gBump) * .018; vec3 r1 = cross(dy, normal), r2 = cross(normal, dx); float dt = dot(dx, r1); normal = normalize(abs(dt) * normal - sign(dt) * (hx * r1 + hy * r2)); }`;
export function makeLook() {
  const T = { value: 0 }, U = { uGrey: { value: GREY }, uHappy: { value: HAPPY }, uGoo: { value: GOO }, uT: T, uTv: T, uFlash: { value: 0 }, uLevel: { value: -1 }, uGlow: { value: 0 }, uJig: { value: new THREE.Vector3() }, uRip: { value: V4() }, uMouth: { value: V4(0, 0, .1, 0) }, uEyes: { value: V4(.4, 0, 0, .5) }, uBlot: { value: Array.from({ length: PATCHES }, () => V4()) }, uBlotC: { value: Array.from({ length: PATCHES }, (_, i) => PAINT[i % PAINT.length].clone()) } };
  const m = new THREE.MeshStandardMaterial({ name: 'giant', color: 0xffffff, roughness: 1, metalness: 0 }); m.userData.keepColour = true; m.userData.noWet = true; m.U = U;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U); const v = s.vertexShader, f = s.fragmentShader;
    // the belly is jelly: it swings after the body, and a splat or a stomp sends a ripple over it
    s.vertexShader = PV + v.replace('#include <begin_vertex>', `#include <begin_vertex>
vMask = aMask; vB = position; { vec3 b = (position - vec3(0., .40, -.20)) / vec3(.46, .30, .40); float on = step(aMask.a, .05); transformed += uJig * exp(-dot(b, b) * .9) * on; float d = distance(position, uRip.xyz); transformed += normalize(position - vec3(0., .5, 0.)) * uRip.w * sin(d * 24. - uTv * 26.) * exp(-d * 4.) * on; }`);
    s.fragmentShader = PF + f.replace('#include <color_fragment>', '#include <color_fragment>\ngiant(diffuseColor.rgb, vMask.r);').replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = gRough;').replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>' + DFD)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += gEmit; { float rim = pow(1. - clamp(dot(normal, normalize(vViewPosition)), 0., 1.), 3.2); totalEmissiveRadiance += rim * (diffuseColor.rgb * .55 + .08) * smoothstep(.3, .9, vMask.r); }');
  };
  m.customProgramCacheKey = () => 'giant1'; return m;
}
