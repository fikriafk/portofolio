// Streamed terrain: 16x16 chunks of 128 m, five LODs, built on demand under a per-frame budget.
import * as THREE from 'three/webgpu';
import { positionWorld, texture, vec2, vec3, float, mix, smoothstep, max, min, abs, normalize, sqrt, dot, sin, cameraPosition, clamp, pow, Fn } from 'three/tsl';
import { T, N, WORLD, U, wuv, texture3Dlod } from '../env.js';
import { L, nrh, top, cliff, hblend, mixS, bend, toView } from '../mat.js';
import { terrainMini } from '../mini.js';

const nz = (x, z) => { const n = Math.sin(x * 127.1 + z * 311.7) * 43758.5453; return n - Math.floor(n); };
const vn = (x, z) => { const i = Math.floor(x), j = Math.floor(z); let u = x - i, v = z - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); return (nz(i, j) * (1 - u) + nz(i + 1, j) * u) * (1 - v) + (nz(i, j + 1) * (1 - u) + nz(i + 1, j + 1) * u) * v - .5; };
const cr = (a, b, c, d, t) => b + .5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a)));
export function height(x, z) {
  const fx = (x + 1024) / 2 - .5, fz = (z + 1024) / 2 - .5, i = Math.floor(fx), j = Math.floor(fz); if (i < 1 || j < 1 || i > N - 3 || j > N - 3) return -46;
  const u = fx - i, v = fz - j, h = T.h, r = (k) => { const o = (j + k) * N + i; return cr(h[o - 1], h[o], h[o + 1], h[o + 2], u); }, y = cr(r(-1), r(0), r(1), r(2), v);
  const s = Math.min(Math.abs(h[j * N + i + 1] - h[j * N + i]) + Math.abs(h[(j + 1) * N + i] - h[j * N + i]), 6);     // 2 m rise
  return y + (vn(x * .19, z * .19) * 1.7 + vn(x * .47, z * .47) * .8) * Math.max(s - .5, 0) * .42 + vn(x * .8, z * .8) * .07;
}
export function normalAt(x, z, e = .6, o = new THREE.Vector3()) { return o.set(height(x - e, z) - height(x + e, z), 2 * e, height(x, z - e) - height(x, z + e)).normalize(); }

export function terrainMaterial(q = {}, P = positionWorld, bake = false) {
  const m = new THREE.MeshStandardNodeMaterial({ metalness: 0 });
  const tn = texture(T.texN, wuv(P.xz)), th = texture(T.texH, wuv(P.xz), 0), nx = tn.x.mul(255 / 127).sub(128 / 127), nz_ = tn.y.mul(255 / 127).sub(128 / 127), n = normalize(vec3(nx, sqrt(max(float(1).sub(nx.mul(nx)).sub(nz_.mul(nz_)), .004)), nz_)).toVar();
  const flow = tn.z, ao = tn.w, k = smoothstep(.35, .62, texture3Dlod(P.mul(.013)).b), k2 = texture3Dlod(P.mul(.0043).add(.3)).b, dist = bake ? float(160) : P.distance(cameraPosition), far = smoothstep(60, 420, dist);
  const nearK = smoothstep(22, 3, dist), mic = nrh(L.sand, P.xz.mul(1.63)), mic2 = q.lite ? mic : nrh(L.floor, P.xz.mul(1.21));
  const steep = smoothstep(.80, .62, n.y.add(k.sub(.5).mul(.16))), y = P.y;
  const lime = smoothstep(120, 40, max(abs(P.x.add(600)).sub(180), P.z.negate().add(270)));            // southern karst isles are limestone
  const kk = max(k, far);
  const sand = top(L.sand, P, .23, k.mul(.7)), floor = top(L.floor, P, .27, kk), moss = top(L.moss, P, .36, kk), sco = q.lite ? { ...floor, col: floor.col.mul(vec3(.75, .55, .50)) } : top(L.scoria, P, .16, kk), rock = cliff(L.basalt, P, n, .115, kk), rockL = q.lite ? { ...rock, col: rock.col.mul(vec3(1.05, 1.12, 1.2)) } : cliff(L.lime, P, n, .085, kk);
  moss.g = moss.g.mul(.38); moss.col = moss.col.mul(vec3(1.35, 1.55, 1.2)); sand.g = sand.g.mul(.24); sand.col = mix(vec3(dot(sand.col, vec3(.33))).mul(vec3(9.6, 7.7, 5.0)), sand.col.mul(vec3(3.0, 2.35, 1.65)), smoothstep(2.6, 5.4, y.add(k.sub(.5).mul(2.4)))).min(mix(vec3(.46, .38, .26), vec3(.17, .135, .095), smoothstep(2.6, 5.4, y))); rock.col = rock.col.mul(vec3(3.0, 2.75, 2.35)).min(vec3(.42, .37, .29)); floor.g = floor.g.mul(.42); floor.col = min(floor.col, vec3(.074, .058, .040)).mul(mix(.75, 1.2, texture3Dlod(P.mul(.09)).b));
  floor.col = mix(floor.col, moss.col.mul(1.15), smoothstep(4.2, 6, y).mul(.5));
  let g = hblend(floor, moss, smoothstep(.40, .66, k2.add(k.sub(.5).mul(.4))));
  const ash = smoothstep(205, 300, y.add(k2.sub(.5).mul(130)).add(n.y.mul(20)));
  g = hblend(g, sco, ash);
  g = hblend(sand, g, smoothstep(3.6, 5.6, y.add(k.sub(.5).mul(2.6))));
  let cl = mixS(rock, rockL, lime);
  const mossy = clamp(smoothstep(.12, .5, n.y).mul(smoothstep(4, 16, y)).mul(smoothstep(300, 200, y)).mul(smoothstep(.36, .60, k2.mul(.6).add(k.mul(.4)))).add(flow.mul(.35).mul(steep)), 0, 1);
  cl = hblend(cl, { ...moss, g: vec3(0) }, mossy.mul(.82));
  g = { ...g, g: g.g.add(vec3(mix(mic.x, mic2.x, .5), 0, mix(mic.y, mic2.y, .5)).mul(nearK.mul(.55))), col: g.col.mul(mix(1, mix(mic.z, mic2.z, .5).mul(.9).add(.55), nearK)) };
  const s = hblend(g, cl, steep, .3), macro = mix(.74, 1.2, texture3Dlod(P.mul(.0017)).b).mul(mix(.86, 1.12, k));
  // tide-wet sand and running water in the gullies
  const swash = sin(U.time.mul(.55).add(P.x.mul(.045)).add(P.z.mul(.03))).mul(.30).add(.55), wet = max(smoothstep(swash.add(.55), swash.sub(.15), y), smoothstep(.55, .85, flow).mul(smoothstep(.25, .6, k)).mul(.8)).mul(smoothstep(-1.5, .1, y).max(.6)), wetAll = clamp(wet.add(U.storm.mul(.55)), 0, 1);
  const gl = dot(s.col, vec3(.3, .6, .1)), sc = mix(vec3(gl), s.col, .72), col = sc.mul(macro).mul(mix(1, .42, wetAll));
  if (bake) return { col, n, ao: ao.mul(ao).mul(.85), steep };
  m.colorNode = mix(col, col.mul(vec3(.93, .98, 1.06)), far.mul(.4));
  m.roughnessNode = mix(mix(.96, .80, s.h.mul(steep)), mix(.34, .16, s.h.oneMinus()), wetAll.mul(mix(1, .75, steep)));
  m.normalNode = toView(bend(n, s.g, mix(mix(.55, .95, steep), .28, wetAll.mul(steep.oneMinus())).mul(mix(1, .55, far))));
  m.aoNode = ao.mul(ao).mul(mix(.62, 1, s.h));
  return m;
}
const CH = 128, NC = WORLD / CH, RES = [128, 64, 32, 16, 8], RANGE = [150, 330, 640, 1100, 1e9];
export class Terrain {
  constructor(scene, q) { this.scene = scene; this.mat = q.mini ? terrainMini() : terrainMaterial(q); this.q = q; this.ch = []; this.queue = []; this.idx = RES.map((r) => this.index(r)); for (let j = 0; j < NC; j++) for (let i = 0; i < NC; i++) { const x = -1024 + (i + .5) * CH, z = -1024 + (j + .5) * CH, c = { x, z, lod: 9, want: 4, m: new THREE.Mesh(new THREE.BufferGeometry(), this.mat), cache: {} }; c.m.position.set(x, 0, z); c.m.receiveShadow = true; c.m.matrixAutoUpdate = false; c.m.updateMatrix(); this.build(c, 4); scene.add(c.m); this.ch.push(c); } }
  index(r) { const w = r + 1, o = [], A = (a, b, c, d) => o.push(a, c, b, b, c, d); for (let j = 0; j < r; j++) for (let i = 0; i < r; i++) A(j * w + i, j * w + i + 1, (j + 1) * w + i, (j + 1) * w + i + 1); const base = w * w, e = [(i) => i, (i) => (w - 1) * w + i, (i) => i * w, (i) => i * w + w - 1]; e.forEach((f, s) => { for (let i = 0; i < r; i++) { const a = f(i), b = f(i + 1), c = base + s * w + i, d = c + 1; s === 0 || s === 3 ? A(b, a, d, c) : A(a, b, c, d); } }); return new THREE.BufferAttribute(new Uint32Array(o), 1); }
  build(c, l) {
    if (!c.cache[l]) {
      const r = RES[l], w = r + 1, s = CH / r, p = new Float32Array((w * w + 4 * w) * 3), nn = new Float32Array(p.length); let k = 0, lo = 1e9, hi = -1e9;
      const put = (x, y, z) => { p[k] = x; p[k + 1] = y; p[k + 2] = z; nn[k + 1] = 1; k += 3; };
      for (let j = 0; j < w; j++) for (let i = 0; i < w; i++) { const x = i * s - CH / 2, z = j * s - CH / 2, y = height(c.x + x, c.z + z); lo = Math.min(lo, y); hi = Math.max(hi, y); put(x, y, z); }
      const sk = 1.5 + s * 1.2; for (const f of [(i) => i, (i) => (w - 1) * w + i, (i) => i * w, (i) => i * w + w - 1]) for (let i = 0; i < w; i++) { const o = f(i) * 3; put(p[o], p[o + 1] - sk, p[o + 2]); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nn, 3)); g.setIndex(this.idx[l]); g.boundingBox = new THREE.Box3(new THREE.Vector3(-64, lo - sk, -64), new THREE.Vector3(64, hi, 64)); g.boundingSphere = g.boundingBox.getBoundingSphere(new THREE.Sphere()); c.cache[l] = g; c.hi = hi;
    }
    c.m.geometry = c.cache[l]; c.lod = l; c.m.castShadow = l < (this.q.lite ? 0 : 3); c.m.visible = c.hi > -9;
    if (l > 0 && c.cache[0]) { c.cache[0].dispose(); delete c.cache[0]; }      // the heavy level is streamed in and out
  }
  update(cam, budget = 2) {
    const s = this.q.terrain; this.queue.length = 0;
    for (const c of this.ch) { const d = Math.hypot(Math.max(Math.abs(c.x - cam.x) - 64, 0), Math.max(Math.abs(c.z - cam.z) - 64, 0), Math.max(cam.y - (c.hi || 0), 0) * .6); let l = 0; while (d > RANGE[l] * s * (l === c.lod ? 1.08 : 1)) l++; l = Math.max(l, this.q.tmin || 0); if (l !== c.lod) { c.d = d; c.want = l; this.queue.push(c); } }
    this.queue.sort((a, b) => a.d - b.d); for (let i = 0; i < Math.min(budget, this.queue.length); i++) this.build(this.queue[i], this.queue[i].want); return this.queue.length;
  }
}
