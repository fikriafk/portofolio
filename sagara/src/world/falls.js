// Waterfall: layered sheets that thin into strands and spray, plus drifting mist cards.
import * as THREE from 'three/webgpu';
import { Fn, uv, vec2, vec3, vec4, float, positionWorld as P, positionLocal, attribute, sin, smoothstep, mix, max, fract, pow, dot, normalize, cameraPosition, cameraViewMatrix, texture } from 'three/tsl';
import { mrt } from 'three/tsl'; // soft cards must not stamp their normals into the AO buffer
const soft = (q) => q.taa || q.ao ? mrt({ normal: vec4(0) }) : null;
import { U, T, texture3Dlod, landShadow, sky } from '../env.js';
import { height } from './terrain.js';
export function makeFalls(scene, q) {
  const p = [], u = [], ix = [], sheets = 3, nx = 14, ny = 60, cx = -61, cz = -128, topY = 99.6; for (let s = 0; s < sheets; s++) { const b = p.length / 3, w = 7.5 + s * 2.6; for (let j = 0; j <= ny; j++) { const f = j / ny, t = f * 4.4, y = topY - f * f * (topY + 1) - (f < .02 ? 0 : 0), x = cx - .5 - f * (7.5 + s * 1.6) - (1 - f) * 0; for (let i = 0; i <= nx; i++) { const a = i / nx * 2 - 1, W = w * (.55 + .75 * f); p.push(x - (1 - a * a) * (1.1 + f * 1.2) - Math.sin(i * 1.9 + s) * .5 * f, y, cz + a * W * .5 + Math.sin(f * 5 + s * 2) * .5); u.push(i / nx, f); } } for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = b + j * (nx + 1) + i; ix.push(a, a + 1, a + nx + 1, a + 1, a + nx + 2, a + nx + 1); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2)); g.setIndex(ix); g.computeVertexNormals();
  const lit = (sh) => U.sunCol.mul(sh).mul(.34).add(sky(vec3(.1, .97, .1)).mul(1.0));
  const m = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide }); m.colorNode = Fn(() => { const q = uv(), s = q.y.sqrt(), v = U.time.mul(.55), a = texture3Dlod(vec3(P.z.mul(.16), s.mul(5).sub(v.mul(1.5)), .3)).g, b = texture3Dlod(vec3(P.z.mul(.42), s.mul(9).sub(v.mul(2.3)), .7)).g, st = a.mul(.6).add(b.mul(.5)), ed = smoothstep(0, .22, q.x).mul(smoothstep(1, .78, q.x)), al = smoothstep(mix(.10, .42, q.y), mix(.5, .85, q.y), st).mul(ed).mul(smoothstep(0, .015, q.y)).mul(mix(.95, .72, q.y)); return vec4(lit(landShadow(P)).mul(mix(.62, 1.02, st)), al); })(); m.mrtNode = soft(q);
  const f = new THREE.Mesh(g, m); f.renderOrder = 3; scene.add(f);
  // mist
  const n = 46, mg = new THREE.InstancedBufferGeometry(); const pl = new THREE.PlaneGeometry(1, 1); mg.index = pl.index; mg.setAttribute('position', pl.attributes.position); mg.setAttribute('uv', pl.attributes.uv); const o = new Float32Array(n * 4); for (let i = 0; i < n; i++) o.set([cx - 12 - Math.random() * 20, Math.random(), cz + (Math.random() - .5) * 34, Math.random()], i * 4); mg.setAttribute('i_o', new THREE.InstancedBufferAttribute(o, 4)); mg.instanceCount = n;
  const mm = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false }); const io = attribute('i_o', 'vec4'), life = fract(U.time.mul(.055).add(io.w)); const right = vec3(cameraViewMatrix[0].x, cameraViewMatrix[1].x, cameraViewMatrix[2].x);
  mm.positionNode = Fn(() => { const sz = mix(10, 30, life), c = vec3(io.x.sub(life.mul(13)), life.mul(26).add(io.y.mul(5)), io.z), f = normalize(cameraPosition.sub(c)), r = normalize(vec3(0, 1, 0).cross(f)), up = f.cross(r); return c.add(r.mul(positionLocal.x.mul(sz))).add(up.mul(positionLocal.y.mul(sz))); })();
  mm.colorNode = Fn(() => { const d = uv().sub(.5).length(), t = texture3Dlod(P.mul(.045).add(vec3(0, U.time.mul(-.05), 0))).r; return vec4(lit(landShadow(P)).mul(.55), smoothstep(.5, .05, d).mul(smoothstep(.28, .75, t)).mul(smoothstep(0, .18, life)).mul(smoothstep(1, .45, life)).mul(.20)); })();
  mm.mrtNode = soft(q); const mi = new THREE.Mesh(mg, mm); mi.frustumCulled = false; mi.renderOrder = 4; scene.add(mi); return { f, mi };
}
