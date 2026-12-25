// Jungle: palms, broadleaf canopy trees, ferns, broad-leaf scrub and strand grass. Streamed per 64 m cell, three LODs, dithered hand-over.
import * as THREE from 'three/webgpu';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { Fn, attribute, instancedBufferAttribute, positionLocal, positionWorld as P, vec2, vec3, vec4, float, texture, uv, mix, smoothstep, sin, cos, fract, dot, max, min, normalize, cameraPosition, screenCoordinate, normalLocal, cameraViewMatrix, normalView, step, faceDirection, abs, length, normalWorld, pow, varying, clamp } from 'three/tsl';
import { T, U, N, hash2, texture3Dlod, keyShadow } from '../env.js';
import { L, lay, nrh, toView } from '../mat.js';
import { height, normalAt } from './terrain.js';
import { ign } from './clouds.js';

let seed = 5; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647, rr = (a, b) => a + (b - a) * rnd();
// buffers: position, normal, uv, a_k (sway weight, material: 0 leaf card, 1 bark, 2 frond, translucency, ao)
class B { constructor() { this.p = []; this.n = []; this.u = []; this.k = []; this.i = []; }
  v(p, n, u, k) { this.p.push(...p); this.n.push(...n); this.u.push(...u); this.k.push(...k); return this.p.length / 3 - 1; }
  tri(a, b, c) { this.i.push(a, b, c); }
  geo() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.u, 2)); g.setAttribute('a_k', new THREE.Float32BufferAttribute(this.k, 4)); g.setIndex(this.i); return g; } }
const V = (x, y, z) => new THREE.Vector3(x, y, z);
function tube(b, pts, r0, r1, seg, k0 = 0, k1 = 0) { const n = pts.length, X = V(), Z = V(), t = V(); let base = 0; for (let i = 0; i < n; i++) { t.subVectors(pts[Math.min(i + 1, n - 1)], pts[Math.max(i - 1, 0)]).normalize(); X.crossVectors(t, Math.abs(t.x) > .9 ? V(0, 0, 1) : V(1, 0, 0)).normalize(); Z.crossVectors(t, X); const f = i / (n - 1), r = r0 + (r1 - r0) * f; for (let j = 0; j <= seg; j++) { const a = j / seg * 6.2832, d = X.clone().multiplyScalar(Math.cos(a)).addScaledVector(Z, Math.sin(a)); const q = b.v([pts[i].x + d.x * r, pts[i].y + d.y * r, pts[i].z + d.z * r], d.toArray(), [j / seg * 2, pts[i].y * .35 + f], [k0 + (k1 - k0) * f, 1, .7 + .3 * f, rnd()]); if (!i && !j) base = q; if (i && j) { const w = seg + 1, c = base + i * w + j; b.tri(c - w - 1, c - w, c - 1); b.tri(c - w, c, c - 1); } } } }
function card(b, c, right, up, w, h, tile, nrm, sway, ao, bow = 0, seg = 1) { const tx = (tile & 1) * .5, ty = (tile >> 1) * .5; let q = 0; for (let j = 0; j <= seg; j++) { const f = j / seg, o = c.clone().addScaledVector(up, h * f).add(V(0, -bow * f * f, 0)); for (const s of [-.5, .5]) { const p = o.clone().addScaledVector(right, w * s), k = b.v(p.toArray(), nrm.toArray(), [tx + (s + .5) * .496 + .002, ty + (1 - f) * .496 + .002], [sway * (.4 + .6 * f), 0, ao, rnd()]); if (!j && s < 0) q = k; } if (j) { const k = q + j * 2; b.tri(k - 2, k - 1, k); b.tri(k - 1, k + 1, k); } } }
function broad(l) {      // umbrella-crowned canopy tree, ~17 m
  const b = new B(), H = 15, cr = [], tr = [V(0, -1, 0), V(.2, 2.5, .1), V(.5, 6, -.2), V(.3, 9.5, .3)]; tube(b, tr, .55, .3, l ? 5 : 9, 0, .15);
  for (let i = 0; i < 7; i++) { const a = i * 2.4 + rr(-.3, .3), R = rr(2.6, 5.4), y = H - R * .32 + rr(-1, 1.6), e = V(Math.cos(a) * R, y, Math.sin(a) * R); cr.push([e, rr(2.0, 2.9)]); if (l < 1 || i < 4) tube(b, [V(.3, 8.6, .2), V(e.x * .45, y - 2.6, e.z * .45), e], .2, .06, l ? 3 : 5, .15, .5); } cr.push([V(.3, H + 1.7, .2), 2.6]);
  const n = l ? 5 : 17; for (const [c, r] of cr) for (let i = 0; i < n; i++) { const u = rnd() * 6.283, v = rr(-.35, 1), s = Math.sqrt(1 - v * v), d = V(Math.cos(u) * s, v * .72, Math.sin(u) * s), p = c.clone().addScaledVector(d, r * rr(.62, 1)), out = d.clone().add(V(0, .5, 0)).normalize(), rt = V(-Math.sin(u + rr(-.8, .8)), rr(-.3, .3), Math.cos(u)).normalize(), up = V().crossVectors(rt, d).normalize().multiplyScalar(rnd() < .5 ? 1 : -1).lerp(out, .55).normalize(), sz = l ? rr(3.3, 4.3) : rr(1.7, 2.5); card(b, p.clone().addScaledVector(up, -sz * .45), rt, up, sz, sz, rnd() < .25 ? 2 : 0, p.clone().sub(V(0, H - 5, 0)).normalize().lerp(d, .4).normalize(), .8, .45 + .55 * Math.max(0, Math.min(1, (p.y - H + 3) / 5)), .1); }
  return b.geo();
}
function palm(l) {       // leaning coconut-like palm, geometry leaflets
  const b = new B(), H = 9.5, top = V(1.7, H, .5), pts = []; for (let i = 0; i <= (l ? 4 : 9); i++) { const f = i / (l ? 4 : 9); pts.push(V(1.7 * f * f, -.6 + (H + .6) * f, .5 * f * f)); } tube(b, pts, .24, .13, l ? 4 : 8, 0, .5);
  const nf = l ? 11 : 17; for (let i = 0; i < nf; i++) { const a = i * 2.399, el = 1.05 - (i / nf) * 1.75, Ln = rr(3.4, 4.3), d = V(Math.cos(a) * Math.cos(el), Math.sin(el), Math.sin(a) * Math.cos(el)), sd = V(-Math.sin(a), 0, Math.cos(a)), sg = l ? 7 : 20; let p = top.clone(), dr = d.clone(); const br = rr(.0, 1);
    for (let j = 0; j < sg; j++) { const f = j / sg, st = Ln / sg; const p2 = p.clone().addScaledVector(dr, st); dr.y -= (l ? .30 : .098) * (.5 + f); dr.normalize(); const len = (l ? 1.15 : .95) * Math.sin(Math.PI * Math.min(1, f * .86 + .14)) ** .7, wd = l ? .30 : .075, up = V().crossVectors(sd, dr).normalize(); if (up.y < 0) up.negate();
      for (const s of [-1, 1]) { const tip = p2.clone().addScaledVector(sd, s * len * .82).addScaledVector(dr, len * .48).add(V(0, -len * (.22 + .25 * f), 0)), mid = p2.clone().lerp(tip, .5).addScaledVector(up, len * .10), nn = up.clone().addScaledVector(sd, s * .35).normalize().toArray(), sw = .5 + f * .7, A = b.v(p.clone().addScaledVector(dr, st * .2).toArray(), nn, [0, f], [sw, 2, .75, br]), C = b.v(p2.toArray(), nn, [0, f], [sw, 2, .8, br]), M1 = b.v(mid.clone().addScaledVector(dr, -wd).toArray(), nn, [.5, f], [sw + .2, 2, .95, br]), M2 = b.v(mid.clone().addScaledVector(dr, wd).toArray(), nn, [.5, f], [sw + .2, 2, .95, br]), E = b.v(tip.toArray(), nn, [1, f], [sw + .5, 2, 1, br]); b.tri(A, C, M1); b.tri(C, M2, M1); b.tri(M1, M2, E); }
      p = p2; } }
  return b.geo();
}
function bush(tile, n, sz, h) { const b = new B(); for (let i = 0; i < n; i++) { const a = i / n * 6.283 + rr(-.2, .2), d = V(Math.cos(a), 0, Math.sin(a)), up = V(d.x * .75, 1, d.z * .75).normalize(); card(b, V(d.x * .05, -.08, d.z * .05), V(-d.z, 0, d.x), up, sz, h, tile, V(d.x * .45, 1, d.z * .45).normalize(), .6, .8, .32 * h, 3); } return b.geo(); }
function tuft() { const b = new B(); for (let i = 0; i < 9; i++) { const a = i * 2.4 + rr(-.3, .3), R = .62 * Math.sqrt(i / 9), h = rr(.30, .62); card(b, V(Math.cos(a * 1.7) * R, -.05, Math.sin(a * 1.7) * R), V(Math.cos(a), 0, Math.sin(a)), V(rr(-.25, .25), 1, rr(-.25, .25)).normalize(), rr(.55, .8), h, 3, V(Math.cos(a * 3.1) * .75, .75, Math.sin(a * 3.1) * .75).normalize(), .8, .95, .0, 1); } return b.geo(); }
function blob() { const g = new THREE.IcosahedronGeometry(1, 2), p = g.attributes.position, b = new B(), m = new Map(); for (let i = 0; i < p.count; i++) { const v = V().fromBufferAttribute(p, i), key = v.toArray().map((q) => q.toFixed(3)).join(); if (!m.has(key)) { const r = 1 + .20 * Math.sin(v.x * 5 + 1) * Math.sin(v.y * 6) + .16 * Math.sin(v.z * 7 + v.x * 3), y = v.y > 0 ? v.y * .62 : v.y * .8; m.set(key, b.v([v.x * r * 5.9, 7.4 + y * r * 6.4, v.z * r * 5.9], v.toArray(), [v.x, v.z], [.3, 3, .35 + .65 * Math.max(0, v.y * .5 + .5), .5])); } b.i.push(m.get(key)); } return b.geo(); }

export function floraMaterial(q, blobM = false) {
  const m = new THREE.MeshStandardNodeMaterial({ side: blobM ? THREE.FrontSide : THREE.DoubleSide, roughness: .7 }), k = attribute('a_k', 'vec4'), I = attribute('i_p', 'vec4'), F = attribute('i_f', 'vec4');  // i_f: near-in, near-out, far-in, far-out
  const d = varying(length(I.xyz.sub(U.camPos))), kv = varying(k), iv = varying(I.w);
  m.positionNode = Fn(() => { const p = positionLocal, g = sin(U.time.mul(1.1).add(I.x.mul(.045)).add(I.z.mul(.06))).mul(.55).add(sin(U.time.mul(2.7).add(I.x.mul(.21)).add(p.y.mul(.35))).mul(.25)).add(.45), fl = sin(U.time.mul(6.3).add(k.w.mul(40)).add(I.x)).mul(.12), w = vec3(U.wind.x, 0, U.wind.y).mul(g.mul(.30)).add(vec3(fl, fl.mul(.6), fl)).mul(k.x).mul(U.windAmp); const hd = p.xz.sub(U.hero.xz), hr = smoothstep(9, 1, length(hd)).mul(smoothstep(12, 2, abs(p.y.sub(U.hero.y)))).mul(k.x); return p.add(w).add(vec3(hd.x, 0, hd.y).mul(hr.mul(.05))); })();
  const isG = step(.5, uv().x).mul(step(.5, uv().y)); const isB = kv.y.greaterThan(.5).and(kv.y.lessThan(1.5)), isF = kv.y.greaterThan(1.5), tx = texture(T.leaf, uv());
  const fade = smoothstep(F.x, F.y, d).mul(smoothstep(F.w, F.z, d)), dith = fract(ign(screenCoordinate.xy.floor()).add(U.frame.mul(.618))), alpha = blobM ? float(1) : isB.or(isF).select(float(1), smoothstep(mix(.30, .20, isG), mix(.62, .52, isG), tx.a));
  m.maskNode = fade.greaterThan(dith.mul(.98).add(.01)).and(alpha.greaterThan(dith.mul(.5).add(.25))); m.maskShadowNode = blobM ? fade.greaterThan(.5) : fade.greaterThan(.5).and(alpha.greaterThan(.4));
  const patch = texture3Dlod(P.mul(.0095)).b, tint = mix(vec3(.62, .74, .50), vec3(1.10, 1.02, .66), clamp(iv.mul(.6).add(patch.sub(.5).mul(1.6)).add(.2), 0, 1)), dry = smoothstep(.8, 1, kv.w);
  let leaf, bark = lay(L.bark, uv().mul(vec2(1, 1))).mul(.9);
  if (blobM) { const t = lay(L.moss, P.xz.add(P.y).mul(.16)); leaf = t.mul(.62).add(lay(L.moss, P.xy.mul(.045)).mul(.35)); } else leaf = isF.select(mix(vec3(.085, .125, .028), vec3(.20, .17, .06), dry.mul(.8)).mul(mix(.8, 1.15, uv().x)), tx.rgb.mul(mix(vec3(.86), vec3(.40, .70, .30), isG)));
  const base = isB.and(blobM ? float(0).greaterThan(1) : float(1).greaterThan(0)).select(bark, leaf.mul(tint)); const g = dot(base, vec3(.3, .6, .1)); m.colorNode = mix(vec3(g), base, .82).mul(mix(.55, 1, kv.z)); m.aoNode = kv.z.mul(kv.z);
  m.roughnessNode = isB.select(float(.92), mix(.58, .95, isG));
  const nW = normalize(normalLocal);
  m.normalNode = Fn(() => { const n = toView(varying(nW)); if (blobM) { const e = nrh(L.moss, P.xz.add(P.y).mul(.16)); return normalize(n.add(toView(vec3(e.x, 0, e.y)).mul(-.55))); } return normalize(n); })();
  // light through the leaf when looking toward the sun
  const Vd = normalize(cameraPosition.sub(P)), back = pow(max(dot(Vd.negate(), U.sunDir), 0), 3).mul(.85).add(.18); m.emissiveNode = isB.select(vec3(0), leaf.mul(tint).mul(vec3(1.15, 1.25, .45)).mul(U.sunCol).mul(back).mul(keyShadow(P)).mul(kv.z).mul(blobM ? float(.06) : mix(.17, .055, isG)));
  return m;
}
const CELL = 64, NC = 32;
const rh = (i, j, k) => { const n = Math.sin(i * 127.1 + j * 311.7 + k * 74.7) * 43758.5453; return n - Math.floor(n); };
export class Flora {
  constructor(scene, q, W) {
    this.scene = scene; this.q = q; const v = q.veg; this.D = { t0: 74 * v, t1: 250 * v, bush: 95 * v, grass: 62 * Math.min(v, 1.2) };
    this.mat = floraMaterial(q); this.matB = floraMaterial(q, true);
    this.G = { b0: broad(0), b1: broad(1), p0: palm(0), p1: palm(1), fern: bush(1, 6, 1.5, 1.35), mon: bush(2, 5, 1.7, 1.45), tuft: tuft(), blob: blob() };
    this.trees = new Map(); this.build(W); this.live = new Map(); this.far();
  }
  mask(x, z) { const h = height(x, z); return h; }
  build(W) {
    const add = (t) => { const k = Math.floor((t.x + 1024) / CELL) + Math.floor((t.z + 1024) / CELL) * NC; if (!this.trees.has(k)) this.trees.set(k, []); this.trees.get(k).push(t); }, S = 7.4, n = Math.floor(2048 / S); let c = 0; const nn = V();
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const x = -1024 + (i + rh(i, j, 1)) * S, z = -1024 + (j + rh(i, j, 2)) * S, y = height(x, z); if (y < 3.6 || y > 292) continue; normalAt(x, z, 2, nn); if (nn.y < .50) continue; const ix = Math.floor((x + 1024) / 2), iz = Math.floor((z + 1024) / 2), fl = T.flow[iz * N + ix] / 255; const beach = y < 9, dc = Math.hypot(x - 262, z - 322), clear = Math.sin(x * .021 + 1.3) * Math.sin(z * .024) + .5 * Math.sin(x * .053) * Math.sin(z * .047 + 2); if (dc < 24 || (dc < 60 && rh(i, j, 7) < .5) || (Math.abs(z - 322) < 13 && x < 262)) continue; const dens = beach ? .34 : .80 - Math.max(0, (y - 170) / 135) + (clear < -.55 ? -.6 : 0); if (rh(i, j, 3) > dens) continue; if (Math.hypot(x - 20, z + 165) < 22 || fl > .93) continue;
      add({ x, y: y - .25, z, s: (.62 + rh(i, j, 4) * .62) * (y > 200 ? .7 : 1) * (nn.y < .66 ? .62 : 1), a: rh(i, j, 5) * 6.283, k: beach || rh(i, j, 6) < .13 ? 1 : 0, r: rh(i, j, 8) }); c++; }
    for (const [x, z, s, a] of [[246, 300, 1.05, 2.6], [251, 296, .8, 4.1], [243, 346, 1.0, 3.4], [249, 353, 1.2, 2.9], [285, 296, 1.1, 1], [292, 334, 1.2, 5], [281, 351, .9, 2]]) add({ x, y: height(x, z) - .2, z, s, a, k: 1, r: .4 });
    for (const [x, y, z] of W.rocks.tops) { const r = rh(x, z, 3); add({ x, y: y - .5, z, s: .26 + r * .30, a: r * 40, k: r > .86 ? 1 : 0, r }); }
    this.count = c;
  }
  mesh(geo, list, fade, mat, shadow) { const g = new THREE.BufferGeometry(); for (const k in geo.attributes) g.setAttribute(k, geo.attributes[k]); g.setIndex(geo.index); const n = list.length, m = new THREE.InstancedMesh(g, mat, n), ip = new Float32Array(n * 4), fd = new Float32Array(n * 4), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), up = V(0, 1, 0), s = V(), p = V(); list.forEach((t, i) => { Q.setFromAxisAngle(up, t.a); if (t.n) Q.premultiply(new THREE.Quaternion().setFromUnitVectors(up, t.n)); M.compose(p.set(t.x, t.y, t.z), Q, s.setScalar(t.s)); m.setMatrixAt(i, M); ip.set([t.x, t.y, t.z, t.r], i * 4); fd.set(fade, i * 4); }); g.setAttribute('i_p', new THREE.InstancedBufferAttribute(ip, 4)); g.setAttribute('i_f', new THREE.InstancedBufferAttribute(fd, 4)); m.castShadow = !!shadow; m.receiveShadow = true; m.computeBoundingSphere(); m.matrixAutoUpdate = false; this.scene.add(m); return m; }
  far() { const D = this.D; for (let J = 0; J < 8; J++) for (let I = 0; I < 8; I++) { const l = []; for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) { const a = this.trees.get(I * 4 + i + (J * 4 + j) * NC); if (a) for (const t of a) l.push({ ...t, s: t.s * (t.k ? .62 : 1) }); } if (l.length) this.mesh(this.G.blob, l, [D.t1 * .86, D.t1, 1e8, 2e8], this.matB, false); } }
  cell(k, lv) {
    const D = this.D, out = [], a = this.trees.get(k) || [], b = a.filter((t) => !t.k), p = a.filter((t) => t.k), O = D.t1; if (lv === 1) { if (b.length) out.push(this.mesh(this.G.b1, b, [D.t0 * .84, D.t0, O * .86, O], this.mat, true)); if (p.length) out.push(this.mesh(this.G.p1, p, [D.t0 * .84, D.t0, O * .86, O], this.mat, true)); return out; }
    if (b.length) out.push(this.mesh(this.G.b0, b, [-2, -1, D.t0 * .84, D.t0], this.mat, true)); if (p.length) out.push(this.mesh(this.G.p0, p, [-2, -1, D.t0 * .84, D.t0], this.mat, true));
    const i0 = k % NC, j0 = Math.floor(k / NC), X = -1024 + i0 * CELL, Z = -1024 + j0 * CELL, f = [], mo = [], g = [], nn = V(), n1 = 24, n2 = Math.round(80 * Math.sqrt(this.q.grass));
    for (let j = 0; j < n1; j++) for (let i = 0; i < n1; i++) { const x = X + (i + rh(i + k, j, 11)) * CELL / n1, z = Z + (j + rh(i, j + k, 12)) * CELL / n1, y = height(x, z); if (y < 5.5 || y > 235) continue; normalAt(x, z, .8, nn); if (nn.y < .60) continue; const c = Math.sin(x * .09) * Math.sin(z * .083 + 1), r = rh(i + k, j, 13); if (r > .50 + c * .34 || Math.hypot(x - 262, z - 322) < 24) continue; (rh(i, j, k) < .55 ? f : mo).push({ x, y, z, s: .6 + r * 1.5, a: r * 50, r: rh(i, j, 9), n: nn.clone().lerp(V(0, 1, 0), .4).normalize() }); }
    for (let j = 0; j < n2; j++) for (let i = 0; i < n2; i++) { const x = X + (i + rh(i + k, j, 21)) * CELL / n2, z = Z + (j + rh(i, j + k, 22)) * CELL / n2, y = height(x, z); if (y < 3.55 || y > 245) continue; const c = Math.sin(x * .13 + 2) * Math.sin(z * .11) + .4 * Math.sin(x * .41) * Math.sin(z * .37), r = rh(i + k, j, 23), e = Math.min((y - 3.55) / 1.1, 1); if (r > (.78 + c * .42) * e) continue; normalAt(x, z, .7, nn); if (nn.y < .66) continue; g.push({ x, y, z, s: .55 + rh(i, j, 24) * .75, a: r * 90, r: rh(i, j, 25), n: nn.clone() }); }
    if (f.length) out.push(this.mesh(this.G.fern, f, [-2, -1, D.bush * .8, D.bush], this.mat, true)); if (mo.length) out.push(this.mesh(this.G.mon, mo, [-2, -1, D.bush * .8, D.bush], this.mat, true)); if (g.length) out.push(this.mesh(this.G.tuft, g, [-2, -1, D.grass * .7, D.grass], this.mat, false)); return out;
  }
  update(cam, budget = 1) {
    const D = this.D; let left = budget, best = []; for (let j = 0; j < NC; j++) for (let i = 0; i < NC; i++) { const k = j * NC + i, dx = Math.max(Math.abs(-1024 + (i + .5) * CELL - cam.x) - 32, 0), dz = Math.max(Math.abs(-1024 + (j + .5) * CELL - cam.z) - 32, 0), d = Math.hypot(dx, dz); for (const lv of [0, 1]) { const id = k * 2 + lv, R = lv ? D.t1 : Math.max(D.t0, D.bush), h = this.live.has(id); if (!h && d < R + 14) best.push([d + lv * 5, k, lv, id]); else if (h && d > R + 50) { for (const m of this.live.get(id)) { this.scene.remove(m); m.geometry.deleteAttribute('i_p'); m.dispose(); } this.live.delete(id); } } }
    best.sort((a, b) => a[0] - b[0]); for (const [, k, lv, id] of best) { if (left-- <= 0) break; this.live.set(id, this.cell(k, lv)); } return best.length;
  }
}
