// Beyond the haven: four realms, each held by a clan, and the sea roads between them.
import * as THREE from 'three/webgpu';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { Fn, attribute, uv, vec3, vec4, float, normalize, cameraPosition, positionLocal, smoothstep, mix, max, length, pow, fract, sin } from 'three/tsl';
import { U, T, sky, texture3Dlod } from '../env.js';
import { rockMaterial } from './rocks.js';
import { Shell, topField, makeTop } from './shell.js';
import { glowMat, billboard, card, crystals, HUES } from './skyland.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const EDGE = 3700, FAR = 3584;
export const REALMS = {
  haven: { x: 0, z: 0, r: 1080, name: 'THE HAVEN', sub: 'Home waters', tint: '#5fd0c8' },
  ember: { x: 2150, z: -1350, r: 860, name: 'EMBERFANG', sub: 'The mountain that bites', tint: '#ff7a3c' },
  moss: { x: 520, z: 2300, r: 900, name: 'THE SPLINTER', sub: 'A maze of standing stone', tint: '#9bd05a' },
  violet: { x: -2350, z: -1450, r: 860, name: 'STORMCROWN', sub: 'Where the thunder sleeps', tint: '#a884ff' },
  pearl: { x: -2250, z: 1650, r: 820, name: 'THE BONEYARD', sub: 'Something vast died here', tint: '#e8e4d2' },
};
export const realmAt = (x, z) => { let b = null, m = 1; for (const k in REALMS) { const r = REALMS[k], d = Math.hypot(x - r.x, z - r.z) / r.r; if (d < m) { m = d; b = k; } } return b; };
// kind, geometry, x, z, yaw, scale
const L = [['ash', 'fang', 2150, -1350, .4, 1.12], ['storm', 'crown', -2350, -1450, .2, 1.12], ['bone', 'levi', -2250, 1650, 2.2, 1.18], ['bone', 'levi', -1420, 2330, .5, .46]];
{ let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647, S = ['spireA', 'spireB', 'spireC', 'spireA', 'spireC', 'spireB'], put = (kind, X, Z, r0, r1, n, gap, k0, k1, gates = 0) => { let t = 0, m = 0; const own = []; while (m < n && t++ < 4000) { const a = r() * 6.283, d = r0 + (r1 - r0) * Math.sqrt(r()), x = X + Math.cos(a) * d, z = Z + Math.sin(a) * d * .92, k = k0 + r() * (k1 - k0), g = m < gates; if (own.some((o) => Math.hypot(o[2] - x, o[3] - z) < gap * (g || o[1] === 'gate' ? 1.7 : 1)) || Math.max(Math.abs(x), Math.abs(z)) < 1110) continue; const e = [kind, g ? 'gate' : S[m % 6], x, z, r() * 6.283, g ? .9 + r() * .35 : k]; own.push(e); L.push(e); m++; } };
  put('lime', 520, 2300, 60, 760, 30, 150, .75, 1.35, 4); put('ash', 2150, -1350, 480, 830, 9, 210, .55, 1.05, 1); put('storm', -2350, -1450, 400, 800, 11, 190, .6, 1.2, 1); put('bone', -2250, 1650, 430, 780, 7, 220, .5, .85, 1); put('lime', 0, 0, 1330, 1720, 15, 430, .8, 1.3, 3); put('lime', 0, 0, 1900, 3200, 15, 520, .7, 1.25, 2); }
const FARD = { fang: [640, 1700], crown: [520, 1500], levi: [460, 1300], spireA: [150, 480], spireB: [170, 520], spireC: [110, 360], gate: [200, 620] }, WIDE = { fang: [372, 3, 1.5], crown: [262, 2.4, 1.5, 84], levi: [470, 3.2, 40], spireA: [100, 2, 60], spireB: [150, 2.2, 70], spireC: [72, 1.6, 30], gate: [212, 2.4, 60] };

export async function makeRealms(scene, q, R, K) {
  const [gl, J] = await Promise.all([new GLTFLoader().loadAsync('./baked/giants.glb'), fetch('./baked/giants.json').then((r) => r.json())]), geo = {}, mats = {}, M = { list: [], lava: [] }, v = V(), crys = [], halo = []; gl.scene.traverse((o) => { if (o.isMesh) geo[o.name] = o.geometry; });
  const shells = {}, tops = {}, S = 1024, D = new Uint8Array(S * S).fill(255); let sd = 9; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647, up = V(0, 1, 0);
  for (const [kind, n, x, z, a, s] of L) {
    const mat = mats[kind] ??= rockMaterial(q, 2, kind), l = new THREE.LOD(), y = n[0] === 's' ? -1.5 : 0; for (let k = 0; k < 3; k++) { const m = new THREE.Mesh(geo[`${n}_${k}`], mat); l.addLevel(m, k ? FARD[n][k - 1] * s * (q.mini ? 1 : 1.6) : 0, .05); } l.position.set(x, y, z); l.rotation.y = a; l.scale.setScalar(s); l.updateMatrixWorld(); scene.add(l);
    const [W, c, lo, lid] = WIDE[n], F = tops[n] ??= topField(geo[n + '_0'], W, c, lo, lid), I = { n, kind, x, y, z, s, a, R: W * s, top: makeTop(F, x, y, z, a, s), giant: true }; K.isles.push(I); M.list.push(I);
    R.list.push({ x, z, r: W * s * (n === 'levi' ? 1.05 : 1.1), shell: shells[n] ??= new Shell(geo[n + '_0']), y, a, s, isle: I, giant: true });
    if (kind === 'lime') for (const t of J.tops[n]) { v.set(t[0], t[1], t[2]).applyMatrix4(l.matrixWorld); R.tops.push([v.x, v.y, v.z, t[3] * Math.min(s, 1.15)]); }
    for (const c of J.crystals[n]) { const p = V(c[0], c[1], c[2]).applyMatrix4(l.matrixWorld), nn = V(c[3], c[4], c[5]).transformDirection(l.matrixWorld), Z = c[6] * s, h = [1, 3, 0][c[7]], k = 3 + Math.floor(rnd() * 3); for (let i = 0; i < k; i++) { const d = V(rnd() - .5, rnd() - .5, rnd() - .5).multiplyScalar(i ? 1.5 : .3).add(nn).normalize(), z_ = Z * (i ? .4 + rnd() * .4 : 1.2), th = .8 + rnd() * .5; crys.push({ p: p.clone().add(V(rnd() - .5, rnd() - .5, rnd() - .5).multiplyScalar(i ? Z : 0)), q: new THREE.Quaternion().setFromUnitVectors(up, d), s: V(z_ * th, z_, z_ * th), h }); } halo.push([p.x + nn.x * Z * 1.4, p.y + nn.y * Z * 1.4, p.z + nn.z * Z * 1.4, Z * 11, h]); }
    // waterline: distance to this stone, folded into one chart of the outer sea
    const H = J.shore[n], B = H.b ??= Uint8Array.from(atob(H.d), (c) => c.charCodeAt(0)), hh = B.length / H.w, cs = Math.cos(a), sn = Math.sin(a), E = Math.hypot(H.w, hh) * H.c * .5 * s + 40, mx = x + ((H.x + H.w * H.c / 2) * cs + (H.z + hh * H.c / 2) * sn) * s, mz = z + (-(H.x + H.w * H.c / 2) * sn + (H.z + hh * H.c / 2) * cs) * s, k = S / (2 * FAR);
    for (let j = Math.max(0, Math.floor((mz - E + FAR) * k)); j < Math.min(S, (mz + E + FAR) * k); j++) for (let i = Math.max(0, Math.floor((mx - E + FAR) * k)); i < Math.min(S, (mx + E + FAR) * k); i++) { const dx = (i + .5) / k - FAR - x, dz = (j + .5) / k - FAR - z, X = ((dx * cs - dz * sn) / s - H.x) / H.c, Z = ((dx * sn + dz * cs) / s - H.z) / H.c, ii = Math.floor(X), jj = Math.floor(Z); if (ii < 0 || jj < 0 || ii > H.w - 2 || jj > hh - 2) continue; const u = X - ii, t = Z - jj, o = jj * H.w + ii, d = ((B[o] * (1 - u) + B[o + 1] * u) * (1 - t) + (B[o + H.w] * (1 - u) + B[o + H.w + 1] * u) * t) * s, e = j * S + i; if (d < D[e]) D[e] = d; }
  }
  const t = T.far = new THREE.DataTexture(D, S, S, THREE.RedFormat); t.magFilter = t.minFilter = THREE.LinearFilter; t.needsUpdate = true;
  scene.add(crystals(crys));
  { const g = card(), n = halo.length, A_ = new Float32Array(n * 4), B_ = new Float32Array(n * 3); halo.forEach((h, i) => { A_.set(h.slice(0, 4), i * 4); B_.set(HUES[h[4]], i * 3); }); g.setAttribute('i_a', new THREE.InstancedBufferAttribute(A_, 4)); g.setAttribute('i_b', new THREE.InstancedBufferAttribute(B_, 3)); g.instanceCount = n; const A = attribute('i_a', 'vec4'), m = glowMat(q, () => attribute('i_b', 'vec3').mul(pow(max(length(uv().sub(.5)).mul(2).oneMinus(), 0), 2.4)).mul(.34)); m.positionNode = Fn(() => billboard(A.xyz, A.w))(); const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 8; scene.add(o); }
  // smoke that stands over Emberfang and leans with the wind: the landmark you steer by
  { const f = REALMS.ember, g = card(), n = 26, a = new Float32Array(n * 2); for (let i = 0; i < n; i++) a.set([i / n, rnd()], i * 2); g.setAttribute('i_a', new THREE.InstancedBufferAttribute(a, 2)); g.instanceCount = n; const A = attribute('i_a', 'vec2'), t = fract(A.x.add(U.time.mul(.011))), m = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false }); m.positionNode = Fn(() => billboard(vec3(float(f.x).add(U.wind.x.mul(t.mul(t).mul(620))).add(sin(A.y.mul(40)).mul(t.mul(70).add(12))), t.mul(860).add(425), float(f.z).add(U.wind.y.mul(t.mul(t).mul(620))).add(sin(A.y.mul(70)).mul(t.mul(70).add(12)))), t.pow(.7).mul(420).add(110)))();
    m.colorNode = Fn(() => { const p = uv().sub(.5), d = length(p).mul(2), k = texture3Dlod(vec3(uv().mul(.42).add(A.y), A.x.add(U.time.mul(.008)))).b, k2 = texture3Dlod(vec3(uv().mul(1.3).add(A.y), A.y)).g, lit = U.sunCol.mul(.055).mul(p.y.add(.5)).add(sky(vec3(.1, .97, .1)).mul(.5)); return vec4(mix(lit.mul(vec3(.62, .58, .60)), vec3(1.5, .34, .06).mul(U.glow), smoothstep(.13, 0, t).mul(p.y.negate().add(.6))), smoothstep(1, .25, d.add(k2.sub(.5).mul(.5))).mul(smoothstep(.30, .62, k.add(k2.mul(.25)))).mul(smoothstep(0, .04, t)).mul(smoothstep(1, .45, t)).mul(.72)); })(); const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 6; scene.add(o); }
  return M;
}
