// Sculpted karst: placement, material, footprints in the world height map, and an analytic push-out for collisions.
import * as THREE from 'three/webgpu';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { attribute, positionWorld as P, normalWorld, vec3, float, mix, smoothstep, max, texture, cameraPosition, clamp, sin, normalize, dot, normalWorldGeometry, varying } from 'three/tsl';
import { T, N, U, texture3Dlod as noise } from '../env.js';
import { L, cliff, top, hblend, bend, toView } from '../mat.js';
import { height } from './terrain.js';

export const PLACE = [
  ['arch', -210, 235, .75, 1.0], ['cave', -330, 90, -.35, 1.0], ['stackA', -40, 175, .4, .92], ['stackB', -88, 262, 2.1, .95], ['stackC', -118, 130, 1.2, .72], ['stackB', -160, 338, 4, .72], ['stackA', -300, 330, 2.7, 1.15], ['stackC', -395, 240, .3, 1.1],
  ['stackB', -455, 60, 5, 1.2], ['stackA', -505, -150, 1.1, 1.1], ['stackC', -430, -290, 3.3, 1.2], ['stackB', -250, -560, 2, 1.0], ['stackA', 60, 560, 4.4, 1.1], ['stackC', 130, 640, 2.2, .9], ['stackB', 5, 650, .7, .85], ['stackA', 700, 420, 2, 1.1], ['stackB', 760, 340, 3, 1.2], ['arch', -720, 60, 2.2, 1.25], ['stackB', -300, 760, 1, 1.1], ['stackA', -820, -300, 0, 1.3],
];
export function rockMaterial(q) {
  const texture3Dlod = q.mini ? (p) => varying(noise(p)) : noise;
  const m = new THREE.MeshStandardNodeMaterial(), ao = attribute('_ao', 'vec2').x, n = normalize(normalWorldGeometry).toVar(), y = P.y, k = smoothstep(.35, .62, texture3Dlod(P.mul(.017)).b), far = smoothstep(80, 500, P.distance(cameraPosition)), kk = max(k, far);
  const r = cliff(L.lime, P, n, .10, kk), g = top(L.moss, P, .30, kk), streak = smoothstep(.45, .75, texture3Dlod(vec3(P.x.mul(.06), y.mul(.007), P.z.mul(.06))).b), up = smoothstep(.25, .72, n.y.add(k.sub(.5).mul(.55)).add(ao.oneMinus().mul(.25))).mul(smoothstep(4.5, 9, y));
  const base = { col: r.col.mul(mix(vec3(1), vec3(.40, .38, .34), streak.mul(.75))).mul(mix(.75, 1.15, texture3Dlod(P.mul(.006)).b)), g: r.g, h: r.h };
  const green = clamp(up.add(smoothstep(.5, .8, texture3Dlod(P.mul(.028)).b).mul(smoothstep(6, 14, y)).mul(.55)), 0, 1), s = hblend(base, g, green, .3), tide = smoothstep(3.4, 1.2, y.add(k.mul(1.2))), alg = smoothstep(2.2, .3, y);
  m.colorNode = mix(mix(s.col, s.col.mul(vec3(.34, .32, .28)), tide), vec3(.030, .042, .018), alg.mul(.6)); m.roughnessNode = mix(mix(.93, .74, s.h), .24, max(tide, U.storm.mul(.5))); m.aoNode = ao.mul(mix(.6, 1, s.h));
  m.normalNode = toView(bend(n, s.g, mix(1.0, .5, far))); return m;
}
export async function makeRocks(scene, q) {
  const g = (await new GLTFLoader().loadAsync(`./baked/rocks${q.mini ? '_s' : ''}.glb`)).scene, tops = await (await fetch('./baked/rocktops.json')).json(), geo = {}, mat = rockMaterial(q); g.traverse((o) => { if (o.isMesh) geo[o.name] = o.geometry; });
  const R = { list: [], tops: [], mat, geo }, v = new THREE.Vector3(), low = new Uint8Array(N * N);
  for (const [n, x, z, a, s] of PLACE) {
    const l = new THREE.LOD(); for (const [k, d] of [[0, 0], [1, q.rock * s]]) { const m = new THREE.Mesh(geo[`${n}_${k}`], mat); m.castShadow = !q.lite; m.receiveShadow = true; l.addLevel(m, d, .06); } l.position.set(x, 0, z); l.rotation.y = a; l.scale.setScalar(s); l.updateMatrixWorld(); scene.add(l);
    const p = geo[n + '_0'].attributes.position, hash = new Map(); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(l.matrixWorld); const i1 = Math.floor((v.x + 1024) / 2), j1 = Math.floor((v.z + 1024) / 2); if (i1 < 1 || j1 < 1 || i1 > N - 2 || j1 > N - 2) continue; for (const [a1, b1] of [[0, 0], [1, 0], [0, 1]]) { const o = (j1 + b1) * N + i1 + a1; if (v.y > T.top[o]) T.top[o] = v.y; if (v.y > -1.5 && v.y < 2.5) low[o] = 1; } const c = Math.floor(v.x / 3) + ',' + Math.floor(v.y / 3) + ',' + Math.floor(v.z / 3); if (!hash.has(c)) hash.set(c, []); hash.get(c).push(v.x, v.y, v.z); }
    R.list.push({ x, z, r: 95 * s, hash }); for (const t of tops[n]) { v.set(...t).applyMatrix4(l.matrixWorld); R.tops.push([v.x, v.y, v.z]); }
  }
  if (q.mini) {      // loose boulders along the tide line and under the cliffs
    let s = 11; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647, M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), sc = new THREE.Vector3();
    for (let b = 0; b < 3; b++) { const m = new THREE.InstancedMesh(geo[`boulder${b}_1`], mat, 34), bb = geo[`boulder${b}_1`].boundingSphere || (geo[`boulder${b}_1`].computeBoundingSphere(), geo[`boulder${b}_1`].boundingSphere); let n = 0, t = 0; while (n < 34 && t++ < 60000) { const near = n < 20, x = near ? 60 + rnd() * 330 : (rnd() - .5) * 1700, z = near ? 170 + rnd() * 300 : (rnd() - .5) * 1700, y = height(x, z); if (y < -.7 || y > 1.8 || Math.hypot(x - 262, z - 322) < 26 || Math.abs(z - 321) < 14 && x < 262) continue; const k = (.5 + rnd() * rnd() * 2.0) / bb.radius; M.compose(v.set(x, y - k * bb.radius * .15, z), Q.setFromEuler(E.set(rnd() * .6, rnd() * 6.3, rnd() * .6)), sc.set(k, k * (.65 + rnd() * .4), k)); m.setMatrixAt(n++, M); } m.count = n; m.frustumCulled = false; scene.add(m); }
  }
  // distance-to-shore including the rocks (two-pass chamfer)
  const D = new Float32Array(N * N); for (let i = 0; i < N * N; i++) D[i] = low[i] ? 0 : 1e3; for (let j = 1; j < N; j++) for (let i = 1; i < N - 1; i++) { const o = j * N + i; D[o] = Math.min(D[o], D[o - 1] + 2, D[o - N] + 2, D[o - N - 1] + 2.83, D[o - N + 1] + 2.83); } for (let j = N - 2; j >= 0; j--) for (let i = N - 2; i > 0; i--) { const o = j * N + i; D[o] = Math.min(D[o], D[o + 1] + 2, D[o + N] + 2, D[o + N + 1] + 2.83, D[o + N - 1] + 2.83); if (T.shore[o] > 0) T.shore[o] = Math.min(T.shore[o], D[o] + 1.2); }
  // nearest-surface push-out against sculpted vertices
  R.push = (p, rad, out) => { let hit = 0; out.set(0, 0, 0); for (const k of R.list) { if (Math.hypot(p.x - k.x, p.z - k.z) > k.r + rad) continue; const c = Math.ceil(rad / 3), a = Math.floor(p.x / 3), b = Math.floor(p.y / 3), d = Math.floor(p.z / 3); for (let i = -c; i <= c; i++) for (let j = -c; j <= c; j++) for (let l = -c; l <= c; l++) { const h = k.hash.get((a + i) + ',' + (b + j) + ',' + (d + l)); if (!h) continue; for (let e = 0; e < h.length; e += 3) { const x = p.x - h[e], y = p.y - h[e + 1], z = p.z - h[e + 2], q2 = x * x + y * y + z * z; if (q2 < rad * rad) { const r = Math.sqrt(q2) || 1e-3, w = (rad - r) / r; out.x += x * w; out.y += y * w; out.z += z * w; hit = Math.max(hit, rad - r); } } } } if (hit) out.normalize().multiplyScalar(hit); return hit; };
  return R;
}
