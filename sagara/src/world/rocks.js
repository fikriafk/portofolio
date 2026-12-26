// Sculpted karst: placement, material, footprints in the world height map, and an analytic push-out for collisions.
import * as THREE from 'three/webgpu';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { attribute, positionWorld as P, normalWorld, vec3, float, mix, smoothstep, max, texture, cameraPosition, clamp, sin, normalize, dot, normalWorldGeometry, varying } from 'three/tsl';
import { T, N, U, texture3Dlod as noise } from '../env.js';
import { L, cliff, top, hblend, bend, toView } from '../mat.js';
import { height } from './terrain.js';

export const PLACE = [
  ['arch', -210, 235, .75, 1.0], ['stackA', -40, 175, .4, .92], ['stackB', -88, 262, 2.1, .95], ['stackC', -118, 130, 1.2, .72], ['stackB', -160, 338, 4, .72], ['stackA', -300, 330, 2.7, 1.15], ['stackC', -395, 240, .3, 1.1],
  ['stackB', -530, 96, 5, 1.2], ['stackA', -505, -150, 1.1, 1.1], ['stackC', -430, -290, 3.3, 1.2], ['stackB', -250, -560, 2, 1.0], ['stackA', 60, 560, 4.4, 1.1], ['stackC', 130, 640, 2.2, .9], ['stackB', 5, 650, .7, .85], ['stackA', 700, 420, 2, 1.1], ['stackB', 760, 340, 3, 1.2], ['arch', -720, 60, 2.2, 1.25], ['stackB', -300, 760, 1, 1.1], ['stackA', -820, -300, 0, 1.3],
  // on land: a gate and towers that break up the meadow
  ['arch', 330, 408, 2.5, .62], ['stackB', 352, 262, 1.2, .95], ['stackA', 392, 300, 3.1, 1.0], ['stackC', 372, 372, .5, .85], ['stackB', 262, 212, 4.1, .8], ['stackA', 300, 176, 5.3, .9],
];
const lp = new THREE.Vector3(), lo = new THREE.Vector3(), key = (a, b, c) => ((a + 512) * 1024 + b + 512) * 1024 + c + 512;
const KIND = { lime: [[1, 1, 1], 1], ash: [[.24, .20, .20], .0], storm: [[.36, .42, .66], .22], bone: [[1.45, 1.34, 1.12], .10] };
export function rockMaterial(q, lit, kind = 'lime') {      // lit: carries baked crystal light (or lava) in _glow
  const [hue, leaf] = KIND[kind];
  const texture3Dlod = q.mini ? (p) => varying(noise(p)) : noise;
  const m = new THREE.MeshStandardNodeMaterial(), A2 = attribute('_ao', 'vec2'), ao = A2.x.mul(lit ? A2.y.mul(.86).oneMinus() : 1), n = normalize(normalWorldGeometry).toVar(), y = P.y, k = smoothstep(.35, .62, texture3Dlod(P.mul(.017)).b), far = smoothstep(80, 500, P.distance(cameraPosition)), kk = max(k, far);
  const big = kind !== 'lime' || lit === 2, px = (p) => q.mini && !big ? varying(noise(p)) : noise(p), strata = big ? px(vec3(P.x.mul(.006), y.mul(.055), P.z.mul(.006))).b : float(.5), crev = big ? px(vec3(P.x.mul(.052), y.mul(.006), P.z.mul(.052))).g : float(.5), r = cliff(L.lime, P, n, big ? .052 : .10, kk), g = top(L.moss, P, .30, kk), streak = smoothstep(.45, .75, texture3Dlod(vec3(P.x.mul(.06), y.mul(.007), P.z.mul(.06))).b), up = smoothstep(.25, .72, n.y.add(k.sub(.5).mul(.55)).add(ao.oneMinus().mul(.25))).mul(smoothstep(4.5, 9, y));
  const base = { col: r.col.mul(vec3(...hue)).mul(mix(vec3(1), vec3(.40, .38, .34), streak.mul(.75))).mul(big ? mix(.50, 1.22, smoothstep(.28, .72, strata)).mul(mix(.42, 1.12, smoothstep(.26, .58, crev))) : 1).mul(mix(.75, 1.15, texture3Dlod(P.mul(.006)).b)), g: r.g, h: r.h };
  const green = clamp(up.add(smoothstep(.5, .8, px(P.mul(.028)).b).mul(smoothstep(6, 14, y)).mul(.55)), 0, 1).mul(leaf), s = hblend(base, g, green, .3), tide = smoothstep(3.4, 1.2, y.add(k.mul(1.2))), alg = smoothstep(2.2, .3, y);
  m.colorNode = mix(mix(s.col, s.col.mul(vec3(.34, .32, .28)), tide), vec3(.030, .042, .018), alg.mul(.6)); m.roughnessNode = mix(mix(.93, .74, s.h), .24, max(tide, U.storm.mul(.5))); m.aoNode = ao.mul(mix(.6, 1, s.h));
  m.normalNode = toView(bend(n, s.g, mix(1.0, .5, far))); m.userData.hero = 1;
  if (kind === 'ash') { const g = attribute('_glow', 'vec3'), f = noise(P.mul(vec3(.045, .024, .045)).add(vec3(0, U.time.mul(.035), 0))).g, c = smoothstep(.40, .62, f.add(s.h.mul(.16))); m.emissiveNode = g.mul(mix(vec3(.45, .30, .30), vec3(4.2, 5.4, 4.0), c.mul(smoothstep(.2, .9, g.x)))).mul(U.glow); }
  else if (lit) { const g = attribute('_glow', 'vec3'), sp = noise(P.mul(1.3).add(normalize(cameraPosition.sub(P)).mul(.35))).r, gl = smoothstep(.80, .86, sp).mul(smoothstep(.02, .25, max(g.x, max(g.y, g.z)))).mul(smoothstep(170, 30, P.distance(cameraPosition))); m.emissiveNode = g.mul(s.h.mul(.5).add(.42)).mul(mix(vec3(.42), s.col.mul(1.6), .35)).mul(.95).add(g.add(.10).mul(gl).mul(2.2)).mul(U.glow); } return m;
}
export async function makeRocks(scene, q) {
  const g = (await new GLTFLoader().loadAsync(`./baked/rocks${q.mini ? '_s' : ''}.glb`)).scene, tops = await (await fetch('./baked/rocktops.json')).json(), geo = {}, mat = rockMaterial(q); g.traverse((o) => { if (o.isMesh) geo[o.name] = o.geometry; });
  const R = { list: [], tops: [], mat, geo }, v = new THREE.Vector3(), low = new Uint8Array(N * N);
  R.collide = (g, M, x, z, r, solid) => {      // solid: also part of the world height map (shadows, surf)
    const p = g.attributes.position, ix = g.index, hash = new Map(), put = (x, y, z) => { const c = key(Math.floor(x / 3), Math.floor(y / 3), Math.floor(z / 3)); let h = hash.get(c); if (!h) hash.set(c, h = []); h.push(x, y, z); }, W3 = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(M); if (solid) { const i1 = Math.floor((v.x + 1024) / 2), j1 = Math.floor((v.z + 1024) / 2); if (i1 > 0 && j1 > 0 && i1 < N - 1 && j1 < N - 1) for (const [a1, b1] of [[0, 0], [1, 0], [0, 1]]) { const o = (j1 + b1) * N + i1 + a1; if (v.y > T.top[o]) T.top[o] = v.y; if (v.y > -1.5 && v.y < 2.5) low[o] = 1; } } W3[i * 3] = v.x; W3[i * 3 + 1] = v.y; W3[i * 3 + 2] = v.z; put(v.x, v.y, v.z); }
    // large facets get extra points, or a dragon could slip between the corners
    for (let i = 0; i < ix.count; i += 3) { const a = ix.getX(i) * 3, b = ix.getX(i + 1) * 3, c = ix.getX(i + 2) * 3, L = Math.max(Math.hypot(W3[a] - W3[b], W3[a + 1] - W3[b + 1], W3[a + 2] - W3[b + 2]), Math.hypot(W3[b] - W3[c], W3[b + 1] - W3[c + 1], W3[b + 2] - W3[c + 2]), Math.hypot(W3[c] - W3[a], W3[c + 1] - W3[a + 1], W3[c + 2] - W3[a + 2])), n = Math.ceil(L / 2.4); for (let j = 0; j <= n; j++) for (let k = 0; j + k <= n; k++) { if (n < 2 || j === n || k === n || !(j + k)) continue; const s = j / n, t = k / n, u = 1 - s - t; put(W3[a] * u + W3[b] * s + W3[c] * t, W3[a + 1] * u + W3[b + 1] * s + W3[c + 1] * t, W3[a + 2] * u + W3[b + 2] * s + W3[c + 2] * t); } }
    const e = { x, z, r, hash }; R.list.push(e); return e;
  };
  for (const [n, x, z, a, s] of PLACE) {
    const l = new THREE.LOD(); for (const [k, d] of [[0, 0], [1, q.rock * s]]) { const m = new THREE.Mesh(geo[`${n}_${k}`], mat); m.castShadow = !q.lite; m.receiveShadow = true; l.addLevel(m, d, .06); } l.position.set(x, Math.max(height(x, z) - 3, 0), z); l.rotation.y = a; l.scale.setScalar(s); l.updateMatrixWorld(); scene.add(l);
    R.collide(geo[n + '_0'], l.matrixWorld, x, z, 95 * s, true); for (const t of tops[n]) { v.set(...t).applyMatrix4(l.matrixWorld); R.tops.push([v.x, v.y, v.z]); }
  }
  if (q.mini) {      // loose boulders along the tide line and under the cliffs
    let s = 11; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647, M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), sc = new THREE.Vector3();
    for (let b = 0; b < 3; b++) { const m = new THREE.InstancedMesh(geo[`boulder${b}_1`], mat, 34), bb = geo[`boulder${b}_1`].boundingSphere || (geo[`boulder${b}_1`].computeBoundingSphere(), geo[`boulder${b}_1`].boundingSphere); let n = 0, t = 0; while (n < 34 && t++ < 60000) { const near = n < 20, x = near ? 60 + rnd() * 330 : (rnd() - .5) * 1700, z = near ? 170 + rnd() * 300 : (rnd() - .5) * 1700, y = height(x, z); if (y < -.7 || y > 1.8 || Math.hypot(x - 262, z - 322) < 26 || Math.abs(z - 321) < 14 && x < 262) continue; const k = (.5 + rnd() * rnd() * 2.0) / bb.radius; M.compose(v.set(x, y - k * bb.radius * .15, z), Q.setFromEuler(E.set(rnd() * .6, rnd() * 6.3, rnd() * .6)), sc.set(k, k * (.65 + rnd() * .4), k)); m.setMatrixAt(n++, M); } m.count = q.phone ? 20 : n; if (q.phone) m.computeBoundingSphere(); else m.frustumCulled = false; scene.add(m); }
  }
  // distance-to-shore including the rocks (two-pass chamfer)
  R.finish = () => { const D = new Float32Array(N * N); for (let i = 0; i < N * N; i++) D[i] = low[i] ? 0 : 1e3; for (let j = 1; j < N; j++) for (let i = 1; i < N - 1; i++) { const o = j * N + i; D[o] = Math.min(D[o], D[o - 1] + 2, D[o - N] + 2, D[o - N - 1] + 2.83, D[o - N + 1] + 2.83); } for (let j = N - 2; j >= 0; j--) for (let i = N - 2; i > 0; i--) { const o = j * N + i; D[o] = Math.min(D[o], D[o + 1] + 2, D[o + N] + 2, D[o + N + 1] + 2.83, D[o + N - 1] + 2.83); if (T.shore[o] > 0) T.shore[o] = Math.min(T.shore[o], D[o] + 1.2); } };
  // nearest-surface push-out against sculpted vertices
  R.push = (p, rad, out) => { let hit = 0; out.set(0, 0, 0); for (const k of R.list) { if (Math.hypot(p.x - k.x, p.z - k.z) > k.r + rad) continue; if (k.isle) { const t = k.isle.top(p.x, p.z); if (t > -1e8 && p.y > t - 2 && (!k.giant || p.y < t + 14)) continue; } if (k.shell) { const c = Math.cos(k.a), s = Math.sin(k.a), dx = p.x - k.x, dz = p.z - k.z; lp.set((dx * c - dz * s) / k.s, (p.y - k.y) / k.s, (dx * s + dz * c) / k.s); const h = k.shell.push(lp, rad / k.s, lo) * k.s; if (h > 0) { out.x += (lo.x * c + lo.z * s) * k.s; out.y += lo.y * k.s; out.z += (lo.z * c - lo.x * s) * k.s; hit = Math.max(hit, h); } continue; } const c = Math.ceil(rad / 3), a = Math.floor(p.x / 3), b = Math.floor(p.y / 3), d = Math.floor(p.z / 3); for (let i = -c; i <= c; i++) for (let j = -c; j <= c; j++) for (let l = -c; l <= c; l++) { const h = k.hash.get(key(a + i, b + j, d + l)); if (!h) continue; for (let e = 0; e < h.length; e += 3) { const x = p.x - h[e], y = p.y - h[e + 1], z = p.z - h[e + 2], q2 = x * x + y * y + z * z; if (q2 < rad * rad) { const r = Math.sqrt(q2) || 1e-3, w = (rad - r) / r; out.x += x * w; out.y += y * w; out.z += z * w; hit = Math.max(hit, rad - r); } } } } if (hit) out.normalize().multiplyScalar(hit); return hit; };
  return R;
}
