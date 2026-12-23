// Candy Kingdom materials: glaze, cream, sugar, biscuit, wafer, flowing chocolate, icing floor, glow, glass, plus three that keep their colour in the grey world.
import * as THREE from 'three';
export async function createMaterials(G, tick = () => { }) {
  const L = new THREE.TextureLoader(), max = Math.min(G.mobile ? 4 : 8, G.renderer.capabilities.getMaxAnisotropy());
  const tex = async (n, srgb = 0, wrap = 1) => { const t = await L.loadAsync(G.assetBase + `textures/candy_${n}.webp`); if (srgb) t.colorSpace = THREE.SRGBColorSpace; if (wrap) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = max; tick(); return t; };
  const [mat, matN, waf, wafN, choc, chocN, grain, light] = await Promise.all([tex('mat', 1), tex('mat_n'), tex('waffle', 1), tex('waffle_n'), tex('choc', 1), tex('choc_n'), tex('grain'), tex('floor_light', 1, 0)]);
  const S = o => new THREE.MeshStandardMaterial({ vertexColors: true, ...o }), P = o => new THREE.MeshPhysicalMaterial({ vertexColors: true, ...o }), n2 = k => new THREE.Vector2(k, k);
  const M = {
    gloss: P({ roughness: .38, clearcoat: .85, clearcoatRoughness: .1 }), matte: S({ roughness: .78 }), sugar: S({ roughness: .7 }), biscuit: S({ roughness: .82 }), backdrop: S({ roughness: .75 }),
    wafer: S({ map: waf, normalMap: wafN, normalScale: n2(.9), roughness: .72 }), flow: P({ map: choc, normalMap: chocN, normalScale: n2(.55), roughness: .32, clearcoat: .6, clearcoatRoughness: .08 }), ground: P({ map: mat, normalMap: matN, normalScale: n2(.55), roughness: .55, clearcoat: .35, clearcoatRoughness: .3 }),
    glow: P({ roughness: .3, clearcoat: 1, clearcoatRoughness: .05, emissive: '#ffffff', emissiveIntensity: .55 }), glass: new THREE.MeshPhysicalMaterial({ color: '#d8f3ff', roughness: .04, clearcoat: 1, clearcoatRoughness: .02, transparent: true, opacity: .5, depthWrite: false }),
    jelly: P({ roughness: .16, clearcoat: 1, clearcoatRoughness: .04, emissive: '#ffffff', emissiveIntensity: .34 }), keep: P({ roughness: .4, clearcoat: .8, clearcoatRoughness: .1, emissive: '#ffffff', emissiveIntensity: .12 }), gold: P({ roughness: .22, metalness: .25, clearcoat: 1, clearcoatRoughness: .05, emissive: '#ffffff', emissiveIntensity: .42 }),
  };
  for (const k in M) M[k].name = 'candy_' + k; for (const k of ['jelly', 'keep', 'gold']) M[k].userData.keepColour = true;
  // emissive follows the vertex colour. The function text is the program key, so all of these share one
  const tinted = s => { s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance *= vColor.rgb;'); }; M.glow.onBeforeCompile = M.jelly.onBeforeCompile = M.keep.onBeforeCompile = M.gold.onBeforeCompile = tinted; M.tinted = (k, name, keep) => { const m = new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: M[k].roughness, clearcoat: M[k].clearcoat, clearcoatRoughness: M[k].clearcoatRoughness, emissive: '#ffffff' }); m.name = name; m.onBeforeCompile = tinted; if (keep) m.userData.keepColour = true; return m; };
  // globes: clear in the middle, bright at the edge
  M.glass.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\ndiffuseColor.a = mix(.10, .78, pow(1. - abs(dot(normal, normalize(vViewPosition))), 2.2));'); };
  // sugar crystals and baked crumb: one grain texture seen from three sides, no UVs needed
  const grained = (body, bump) => s => {
    s.uniforms.uGrain = { value: grain }; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vLP, vLN;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvLP = position; vLN = normal;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nuniform sampler2D uGrain; varying vec3 vLP, vLN; vec3 cGrain(float k){ vec3 w = abs(vLN); w *= w; w *= w; w /= w.x + w.y + w.z; return texture2D(uGrain, vLP.zy * k).rgb * w.x + texture2D(uGrain, vLP.xz * k).rgb * w.y + texture2D(uGrain, vLP.xy * k).rgb * w.z; }`)
      .replace('#include <map_fragment>', body).replace('#include <normal_fragment_begin>', `#include <normal_fragment_begin>\n{ vec3 px = dFdx(-vViewPosition), py = dFdy(-vViewPosition), r1 = cross(py, normal), r2 = cross(normal, px); float det = dot(px, r1); vec3 g = sign(det) * (dFdx(cH) * r1 + dFdy(cH) * r2); normal = normalize(max(abs(det), 1e-7) * normal - g * ${bump} * smoothstep(26., 4., length(vViewPosition))); }`);
  };
  M.sugar.onBeforeCompile = grained(`vec3 cg = cGrain(.62); float cH = cg.r; diffuseColor.rgb = mix(diffuseColor.rgb * (.9 + .2 * cg.b), vec3(1.), min(.9, cg.r * 1.5 + .1) * mix(.35, .85, smoothstep(-.3, .8, vLN.y)));`, '.02'); M.sugar.customProgramCacheKey = () => 'candy-sugar';
  M.biscuit.onBeforeCompile = grained(`vec3 cg = cGrain(.8); float cH = cg.g; diffuseColor.rgb *= (.74 + .38 * cg.g) * (.86 + .28 * cg.b);`, '.02'); M.biscuit.customProgramCacheKey = () => 'candy-biscuit';
  M.ground.onBeforeCompile = s => { s.uniforms.uFloor = { value: light }; s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D uFloor;').replace('#include <map_fragment>', '#include <map_fragment>\n{ vec2 q = vMapUv * vec2(4., -4.); vec3 l = texture2D(uFloor, vec2((q.x + 30.) / 60., 1. - (q.y + 50.) / 104.)).rgb; diffuseColor.rgb *= mix(vec3(1.), l * 1.04, .72); }'); };
  return M;
}
