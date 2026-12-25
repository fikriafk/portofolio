// One pooled billboard system for dust, sand and sea spray.
import * as THREE from 'three/webgpu';
import { Fn, attribute, uv, vec3, vec4, float, normalize, cameraPosition, positionLocal, positionWorld as P, smoothstep, mix } from 'three/tsl';
import { mrt } from 'three/tsl'; // soft cards must not stamp their normals into the AO buffer
const soft = (q) => q.taa || q.ao ? mrt({ normal: vec4(0) }) : null;
import { U, sky, texture3Dlod, landShadow } from '../env.js';
const MAX = 420;
export class Particles {
  constructor(scene, q) {
    const g = this.g = new THREE.InstancedBufferGeometry(), pl = new THREE.PlaneGeometry(1, 1); g.index = pl.index; g.setAttribute('position', pl.attributes.position); g.setAttribute('uv', pl.attributes.uv);
    this.A = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4).setUsage(THREE.DynamicDrawUsage); this.C = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4).setUsage(THREE.DynamicDrawUsage); g.setAttribute('i_a', this.A); g.setAttribute('i_c', this.C); g.instanceCount = MAX; this.l = []; for (let i = 0; i < MAX; i++) this.l.push({ t: 1, d: 1 }); this.k = 0;
    const m = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false }), a = attribute('i_a', 'vec4'), c = attribute('i_c', 'vec4');   // a: centre, size   c: alpha, wet, seed
    m.positionNode = Fn(() => { const f = normalize(cameraPosition.sub(a.xyz)), r = normalize(vec3(0, 1, 0).cross(f)), u = f.cross(r); return a.xyz.add(r.mul(positionLocal.x.mul(a.w))).add(u.mul(positionLocal.y.mul(a.w))); })();
    m.colorNode = Fn(() => { const d = uv().sub(.5).length(), n = texture3Dlod(vec3(uv().mul(.55), c.z)).r, n2 = texture3Dlod(vec3(uv().mul(1.9), c.z.mul(3))).g, s = mix(smoothstep(.22, .7, n), smoothstep(.40, .72, n2), c.y), lit = U.sunCol.mul(landShadow(P)).mul(.20).add(sky(vec3(.1, .97, .1)).mul(1.1)); return vec4(mix(vec3(.30, .25, .20), vec3(.80), c.y).mul(lit), smoothstep(.5, .1, d).mul(s).mul(c.x)); })();
    m.mrtNode = soft(q); const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 6; scene.add(o);
  }
  add(x, y, z, vx, vy, vz, s, grow, d, al, wet, grav = 0) { const p = this.l[this.k]; this.k = (this.k + 1) % MAX; Object.assign(p, { x, y, z, vx, vy, vz, s, grow, d, al, wet, grav, t: 0, e: Math.random() * 9 }); }
  ring(p, y, n, sp, s, wet, al = .5) { for (let i = 0; i < n; i++) { const a = Math.random() * 6.283, r = 1 + Math.random() * 3.5, v = sp * (.5 + Math.random() * .8); this.add(p.x + Math.cos(a) * r, y + .15 + Math.random() * .5, p.z + Math.sin(a) * r, Math.cos(a) * v, .5 + Math.random() * (wet ? 3 : 1.5), Math.sin(a) * v, s * (.6 + Math.random()), s * 1.1, 1.1 + Math.random() * 1.4, al * (.5 + Math.random() * .5), wet, wet ? 5 : -.15); } }
  update(dt) { const A = this.A.array, C = this.C.array; this.l.forEach((p, i) => { if (p.t >= p.d) { A[i * 4 + 3] = 0; C[i * 4] = 0; return; } p.t += dt; const f = Math.min(p.t / p.d, 1), dr = Math.exp(-1.9 * dt); p.vx *= dr; p.vz *= dr; p.vy = p.vy * dr - p.grav * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; A.set([p.x, p.y, p.z, p.s + p.grow * Math.sqrt(f) * p.d], i * 4); C.set([p.al * Math.min(f * 9, 1) * (1 - f) ** 1.4, p.wet, p.e, 0], i * 4); }); this.A.needsUpdate = this.C.needsUpdate = true; }
}
