// Six materials for the whole world: glossy vinyl, soft foam, glow, glass, play mat, canal paint (plus a plain one for the far toy town).
import * as THREE from 'three';
export async function createMaterials(G, tick = () => { }) {
  const L = new THREE.TextureLoader(), max = Math.min(G.mobile ? 4 : 8, G.renderer.capabilities.getMaxAnisotropy());
  const tex = async (n, srgb, wrap) => { const t = await L.loadAsync(G.assetBase + `textures/level_${n}.webp`); if (srgb) t.colorSpace = THREE.SRGBColorSpace; if (wrap) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = max; tick(); return t; };
  const [atlas, mat, matN, canal, light] = await Promise.all([tex('atlas', 1), tex('mat', 1, 1), tex('mat_n', 0, 1), tex('canal', 1, 1), tex('floor_light', 1)]); atlas.flipY = false; atlas.needsUpdate = true;
  const M = {
    gloss: new THREE.MeshPhysicalMaterial({ vertexColors: true, map: atlas, roughness: .42, clearcoat: .75, clearcoatRoughness: .13 }),
    matte: new THREE.MeshStandardMaterial({ vertexColors: true, map: atlas, roughness: .82 }),
    glow: new THREE.MeshStandardMaterial({ vertexColors: true, map: atlas, roughness: .4, emissive: '#ffffff', emissiveMap: atlas, emissiveIntensity: .85 }),
    glass: new THREE.MeshPhysicalMaterial({ color: '#bfeaff', roughness: .05, clearcoat: 1, clearcoatRoughness: .03, transparent: true, opacity: .22, depthWrite: false }),
    backdrop: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .7 }),
    ground: new THREE.MeshStandardMaterial({ vertexColors: true, map: mat, normalMap: matN, normalScale: new THREE.Vector2(.9, .9), roughness: .66 }),
    canal: new THREE.MeshPhysicalMaterial({ map: canal, roughness: .16, clearcoat: 1, clearcoatRoughness: .05 }),
  };
  for (const k in M) M[k].name = 'toy_' + k;
  M.glow.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance *= vColor.rgb;'); };
  // baked floor light: soft contact shade with colour bounced off the toys standing on it
  M.ground.onBeforeCompile = s => { s.uniforms.uFloor = { value: light }; s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D uFloor;').replace('#include <map_fragment>', '#include <map_fragment>\n{ vec2 q = vMapUv * vec2(4., -4.); vec3 l = texture2D(uFloor, vec2((q.x + 30.) / 60., 1. - (q.y + 50.) / 104.)).rgb; diffuseColor.rgb *= mix(vec3(1.), l * 1.04, .72); }'); };
  return M;
}
