// Fullscreen pass helpers.
import * as THREE from 'three';
const tri = new THREE.BufferGeometry(); tri.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); tri.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 2, 0, 0, 2], 2));
const mesh = new THREE.Mesh(tri), scene = new THREE.Scene(), cam = new THREE.Camera(); mesh.frustumCulled = false; scene.add(mesh); scene.matrixWorldAutoUpdate = false;
export const fsGeometry = tri;
export const fsMat = (fragmentShader, uniforms, o = {}) => new THREE.ShaderMaterial({ vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader, uniforms, depthTest: false, depthWrite: false, fog: false, toneMapped: false, ...o });
export function drawFS(R, target, mat) { mesh.material = mat; R.setRenderTarget(target); R.render(scene, cam); }
