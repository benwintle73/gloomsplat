// Loads the creatures once and hands out pooled bodies: one skinned mesh per detail level, one draw call per creature.
// Bones are plain numbers, not scene nodes. P/Q/S are position, rotation and scale of each bone in creature space
// (feet at the origin, facing -Z); the mesh matrix adds place, heading, spin and squash on top.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { makeLook, KINDS } from './look.js';
export const NAMES = ['hips', 'belly', 'head', 'eyeL', 'eyeR', 'lidUL', 'lidUR', 'lidDL', 'lidDR', 'uarmL', 'farmL', 'handL', 'uarmR', 'farmR', 'handR', 'legL', 'footL', 'legR', 'footR', 'earL0', 'earL1', 'earL2', 'earR0', 'earR1', 'earR2', 'top0', 'top1', 'top2', 'tail0', 'tail1', 'tail2', 'goo'];
export const B = Object.fromEntries(NAMES.map((n, i) => [n, i])), N = NAMES.length;
const CHAINS = ['earL', 'earR', 'top', 'tail'];

export async function loadRig(G) {
  const gltf = await new GLTFLoader().loadAsync(G.assetBase + 'models/enemy_gloom.glb'), src = {}; let ex = null;
  gltf.scene.traverse(o => { if (o.isSkinnedMesh) src[o.name] = o; if (o.userData?.joints_lop) ex = o.userData; });
  const sk = src.face_0.skeleton, remap = sk.bones.map(b => NAMES.indexOf(b.name)), m = new THREE.Matrix4(), base = NAMES.map(n => { const i = sk.bones.findIndex(b => b.name === n); return new THREE.Vector3().setFromMatrixPosition(m.copy(sk.boneInverses[i]).invert()); });
  const clean = s => { // joints in NAMES order, compact weights, colour = masks for the shader
    const g = s.geometry, j = g.attributes.skinIndex, w = g.attributes.skinWeight, c = g.attributes.color, n = j.count, a = new Uint8Array(n * 4), b = new Uint8Array(n * 4), k = new Uint8Array(n * 4), o = new THREE.BufferGeometry();
    for (let i = 0; i < n; i++) { let sum = 0; for (let q = 0; q < 4; q++) { a[i * 4 + q] = Math.max(0, remap[j.getComponent(i, q)]); k[i * 4 + q] = Math.round((q < c.itemSize ? c.getComponent(i, q) : 0) * 255); if (q) sum += b[i * 4 + q] = Math.round(w.getComponent(i, q) * 255); } b[i * 4] = 255 - sum; }
    o.setAttribute('position', g.attributes.position); o.setAttribute('normal', g.attributes.normal); o.setAttribute('skinIndex', new THREE.BufferAttribute(a, 4)); o.setAttribute('skinWeight', new THREE.BufferAttribute(b, 4, true)); o.setAttribute('aMask', new THREE.BufferAttribute(k, 4, true)); o.setIndex(g.index); return o;
  };
  const kinds = KINDS.map(name => {
    const bind = base.map(v => v.clone()), J = ex['joints_' + name], ends = {}; CHAINS.forEach((c, i) => { for (let q = 0; q < 4; q++) { const v = new THREE.Vector3().fromArray(J, (i * 4 + q) * 3); if (q < 3) bind[B[c + q]].copy(v); else ends[c] = v; } });
    const e = [bind[B.earR0], bind[B.earR1], bind[B.earR2], ends.earR], ear = new THREE.CatmullRomCurve3(e, false, 'catmullrom', .5).getPoints(6);
    return { name, bind, ends, ear, lod: [0, 1].map(l => { const g = mergeGeometries([clean(src[name + '_' + l]), clean(src['face_' + l])]); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, .65, 0), 1.2); return g; }) };
  });
  return { kinds };
}
class PoseSkeleton extends THREE.Skeleton { update() { if (this.dirty && this.boneTexture) { this.boneTexture.needsUpdate = true; this.dirty = false; } } }
export class Body {
  constructor(rig, scene) {
    this.rig = rig; this.P = Array.from({ length: N }, () => new THREE.Vector3()); this.Q = Array.from({ length: N }, () => new THREE.Quaternion()); this.S = Array.from({ length: N }, () => new THREE.Vector3(1, 1, 1)); this.matrix = new THREE.Matrix4(); this.inverse = new THREE.Matrix4(); this.lod = -1;
    const bones = NAMES.map(n => { const b = new THREE.Bone(); b.name = n; return b; }); this.skel = new PoseSkeleton(bones, bones.map(() => new THREE.Matrix4())); this.skel.computeBoneTexture(); this.skel.dirty = true; this.mat = makeLook(); this.U = this.mat.U;
    this.mesh = [0, 1].map(l => { const o = new THREE.SkinnedMesh(rig.kinds[0].lod[l], this.mat); o.bindMode = 'detached'; o.bind(this.skel, new THREE.Matrix4()); o.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, .65, 0), 1.2); o.matrixAutoUpdate = false; o.castShadow = o.receiveShadow = true; o.visible = false; o.name = 'gloom'; scene.add(o); return o; }); this.setKind(0);
  }
  setKind(k) { this.kind = this.rig.kinds[k]; this.bind = this.kind.bind; this.kind.ear.forEach((v, i) => this.U.uEar.value[i].copy(v)); this.mesh.forEach((m, l) => { m.geometry = this.kind.lod[l]; }); }
  show(l) { if (l === this.lod) return; this.lod = l; this.mesh[0].visible = l === 0; this.mesh[1].visible = l === 1; }
  // skin matrices from P/Q/S, then the shared mesh matrix
  commit() {
    const a = this.skel.boneMatrices, bind = this.bind;
    for (let i = 0; i < N; i++) {
      const q = this.Q[i], p = this.P[i], s = this.S[i], b = bind[i], o = i * 16, x = q.x, y = q.y, z = q.z, w = q.w, x2 = x + x, y2 = y + y, z2 = z + z, xx = x * x2, xy = x * y2, xz = x * z2, yy = y * y2, yz = y * z2, zz = z * z2, wx = w * x2, wy = w * y2, wz = w * z2;
      const a0 = (1 - yy - zz) * s.x, a1 = (xy + wz) * s.x, a2 = (xz - wy) * s.x, a4 = (xy - wz) * s.y, a5 = (1 - xx - zz) * s.y, a6 = (yz + wx) * s.y, a8 = (xz + wy) * s.z, a9 = (yz - wx) * s.z, a10 = (1 - xx - yy) * s.z;
      a[o] = a0; a[o + 1] = a1; a[o + 2] = a2; a[o + 3] = 0; a[o + 4] = a4; a[o + 5] = a5; a[o + 6] = a6; a[o + 7] = 0; a[o + 8] = a8; a[o + 9] = a9; a[o + 10] = a10; a[o + 11] = 0;
      a[o + 12] = p.x - (a0 * b.x + a4 * b.y + a8 * b.z); a[o + 13] = p.y - (a1 * b.x + a5 * b.y + a9 * b.z); a[o + 14] = p.z - (a2 * b.x + a6 * b.y + a10 * b.z); a[o + 15] = 1;
    }
    this.skel.dirty = true; this.inverse.copy(this.matrix).invert(); for (const m of this.mesh) { m.matrix.copy(this.matrix); m.matrixWorld.copy(this.matrix); }
  }
}
