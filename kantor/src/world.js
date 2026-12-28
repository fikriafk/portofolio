// Everything that stands in the office: the baked parts, the parts that move, what blocks the way, and chairs on wheels.
// Positions here are plan positions: x east, y north, z up. The picture uses (x, z, -y).
import * as T from 'three';
import { material, U } from './shade.js';

export const clamp = (v, a, b) => Math.min(b, Math.max(a, v)), ease = (t) => t * t * (3 - 2 * t), wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a)), damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt));
const HALF = { chair: .27 };
export class World {
  constructor(scene, { J, vol }, o) {
    this.scene = scene; this.J = J; U.tPD.value = vol[0]; U.tPL.value = vol[1]; const k = { normal: 1, mips: o.mips }; this.mat = { lm: material('LM', k), vc: material('VC', k), glass: material('VC', { glass: true }), dyn: material('PROBE', k), dynG: material('PROBE', { glass: true }) };
    for (const s of J.static) { const m = new T.Mesh(s.g, this.mat[s.k]); m.position.fromArray(s.o); m.scale.setScalar(s.s); m.updateMatrixWorld(); m.matrixAutoUpdate = false; if (s.k === 'lm' || s.up) m.layers.enable(1); if (s.k !== 'glass' && s.o[2] > -7.2 && s.o[2] + s.s > -4 && !s.up) m.layers.enable(2); if (s.k === 'glass') m.renderOrder = 5; scene.add(m); s.m = m; }
    this.col = J.col.map(([x, y, hx, hy, a, z0, z1, sit]) => ({ x, y, hx, hy, c: Math.cos(a), s: Math.sin(a), z0, z1, sit })); this.obj = J.obj.map((q) => ({ ...q })); this.chairs = []; this.items = []; this.doors = []; this.blinds = []; this.by = {};
    for (const q of this.obj) {
      if (q.t === 'chair') { this.chairs.push(Object.assign(q, { vx: 0, vy: 0, w: 0, home: [q.x, q.y, q.a] })); continue; }
      q.g = this.make(q.m); q.g.position.set(q.x, q.z, -q.y); q.g.rotation.y = q.a; scene.add(q.g); (this.by[q.t] ??= []).push(q);
      if (q.open != null) { q.k = 0; q.to = 0; this.doors.push(q); if (q.big) { q.col = { x: 0, y: 0, hx: q.w / 2, hy: .03, c: 1, s: 0, z0: 0, z1: 2.1 }; this.col.push(q.col); this.hang(q); } else if (q.y < 3 && q.t === 'door') q.sun = true; } else if (q.slide != null) { q.k = q.to = 0; }
      if (q.t === 'blind') { q.k = q.h; q.to = q.h; q.g.scale.y = q.h; this.blinds.push(q); } if (q.t === 'pscreen') { q.k = q.to = q.h; q.g.scale.y = q.h; } if (q.item) { this.items.push(q); q.r = .035; q.rest = true; }
    }
    // chairs are drawn in groups by model, near ones in full, far ones simpler
    this.set = {}; const n = {}; for (const c of this.chairs) n[c.m] = (n[c.m] ?? 0) + 1;
    for (const m in n) this.set[m] = [m, m + '_lo'].map((k, i) => { const g = J.dyn[k].m, x = new T.InstancedMesh(g, this.mat.dyn, n[m]); x.count = 0; x.frustumCulled = false; x.layers.enable(1); x.L = new T.Matrix4().makeScale(g.s, g.s, g.s).setPosition(...g.o); this.scene.add(x); if (i) { const y = new T.InstancedMesh(g, this.mat.dyn, n[m]); y.layers.set(2); y.frustumCulled = false; y.L = x.L; y.count = 0; this.scene.add(y); x.sun = y; } return x; });
    // the soft dark patch under a chair, which the baked floor knows nothing about
    const b = this.blob = new T.InstancedMesh(new T.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new T.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, vertexShader: 'varying vec2 u; void main() { u = uv - .5; gl_Position = projectionMatrix * viewMatrix * instanceMatrix * vec4(position, 1.); }', fragmentShader: 'varying vec2 u; void main() { float d = length(u) * 2.; float a = .50 * pow(max(1. - d, 0.), 1.4) + .22 * smoothstep(.55, .1, d); gl_FragColor = vec4(0., 0., 0., a); }' }), this.chairs.length + 40); b.frustumCulled = false; b.renderOrder = 1; scene.add(b);
    this.f = new T.Frustum(); this.M = new T.Matrix4(); this.R = new T.Matrix4(); this.sp = new T.Sphere(new T.Vector3(), .75);
  }
  make(name) { const e = this.J.dyn[name], g = new T.Group(); for (const k in e) { const m = new T.Mesh(e[k], k === 'g' ? this.mat.dynG : this.mat.dyn); m.position.fromArray(e[k].o); m.scale.setScalar(e[k].s); if (k === 'g') m.renderOrder = 6; else { m.layers.enable(1); m.layers.enable(2); } g.add(m); } return g; }
  hang(q) { const a = q.a + q.open * ease(q.k), c = q.col; c.c = Math.cos(a); c.s = Math.sin(a); c.x = q.x + c.c * q.w / 2; c.y = q.y + c.s * q.w / 2; }
  // push a circle out of whatever it overlaps, between heights lo and hi. returns the push
  push(x, y, r, lo, hi, skip) {
    let hit = null; for (let n = 0; n < 3; n++) { let moved = false; for (const b of this.col) { if (b.z0 > hi || b.z1 < lo || b === skip) continue; const dx = x - b.x, dy = y - b.y, u = dx * b.c + dy * b.s, v = -dx * b.s + dy * b.c, ax = Math.abs(u) - b.hx, ay = Math.abs(v) - b.hy; if (ax >= r || ay >= r) continue; let pu = 0, pv = 0;
      if (ax > 0 && ay > 0) { const d = Math.hypot(ax, ay); if (d >= r) continue; pu = Math.sign(u) * ax / d * (r - d); pv = Math.sign(v) * ay / d * (r - d); } else if (ax > ay) pu = Math.sign(u) * (r - ax); else pv = Math.sign(v) * (r - ay); x += pu * b.c - pv * b.s; y += pu * b.s + pv * b.c; moved = true; const l = Math.hypot(pu, pv) || 1; hit = { x, y, nx: (pu * b.c - pv * b.s) / l, ny: (pu * b.s + pv * b.c) / l }; } if (!moved) break; } return hit ?? { x, y, nx: 0, ny: 0 };
  }
  // where a line of sight meets a surface one may sit on or put things on
  top(o, d, max = 2.2) { let best = null; const test = (z, inside, sit, b) => { if (d.z >= -.02) return; const t = (z - o.z) / d.z; if (t < 0 || t > (best?.t ?? max)) return; const x = o.x + d.x * t, y = o.y + d.y * t; if (inside(x, y)) best = { t, x, y, z, sit, b }; }; test(0, () => true, 0); for (const b of this.col) if (b.z1 < o.z) test(b.z1, (x, y) => { const X = x - b.x, Y = y - b.y; return Math.abs(X * b.c + Y * b.s) < b.hx && Math.abs(-X * b.s + Y * b.c) < b.hy; }, b.sit, b); return best; }
  blocked(o, d, t) { for (const b of this.col) { if (b.z1 < 1.1 && b.z1 < o.z - .2) continue; const X = o.x - b.x, Y = o.y - b.y, u = X * b.c + Y * b.s, v = -X * b.s + Y * b.c, du = d.x * b.c + d.y * b.s, dv = -d.x * b.s + d.y * b.c; let a = 0, c = t; for (const [p, q, h] of [[u, du, b.hx], [v, dv, b.hy], [o.z - (b.z0 + b.z1) / 2, d.z, (b.z1 - b.z0) / 2]]) { if (Math.abs(q) < 1e-5) { if (Math.abs(p) > h) { a = 9; break; } continue; } const m = (-h - p) / q, n = (h - p) / q; a = Math.max(a, Math.min(m, n)); c = Math.min(c, Math.max(m, n)); } if (a < c && a < t - .3) return true; } return false; }
  chairStep(c, dt, sound) {
    const f = c.roll ? (c.ridden ? .75 : 1.5) : 9, v = Math.hypot(c.vx, c.vy); if (v < .004 && Math.abs(c.w) < .01) { c.vx = c.vy = c.w = 0; return false; } c.x += c.vx * dt; c.y += c.vy * dt; if (!c.ridden) c.a += c.w * dt; const k = Math.exp(-f * dt); c.vx *= k; c.vy *= k; c.w *= Math.exp(-1.6 * dt); if (c.roll && !c.ridden && v < .12) { c.vx *= .9; c.vy *= .9; }
    const p = this.push(c.x, c.y, HALF.chair, .02, .44); if (p.nx || p.ny) { const n = c.vx * p.nx + c.vy * p.ny; if (n < 0) { c.vx -= 1.45 * n * p.nx; c.vy -= 1.45 * n * p.ny; if (n < -.5) sound?.('bump', Math.min(1, -n / 3), c); c.w += n * .5 * (Math.random() - .5); } c.x = p.x; c.y = p.y; }
    for (const o of this.chairs) { if (o === c) continue; const dx = o.x - c.x, dy = o.y - c.y, d = Math.hypot(dx, dy), R = .52; if (d < R && d > 1e-4) { const nx = dx / d, ny = dy / d, m = (R - d) / 2; c.x -= nx * m; c.y -= ny * m; o.x += nx * m; o.y += ny * m; const n = (c.vx - o.vx) * nx + (c.vy - o.vy) * ny; if (n > 0) { c.vx -= n * .6 * nx; c.vy -= n * .6 * ny; o.vx += n * .75 * nx; o.vy += n * .75 * ny; o.w += (Math.random() - .5) * n * 3; if (n > .5) sound?.('bump', Math.min(1, n / 3), c); } const q = this.push(o.x, o.y, HALF.chair, .02, .44); o.x = q.x; o.y = q.y; } }
    if (c.y < 3) this.moved = true; return true;
  }
  itemStep(q, dt, on) {
    if (q.rest || q.held) return; q.vz -= 9.8 * dt; q.x += q.vx * dt; q.y += q.vy * dt; q.z += (q.vz + 4.9 * dt) * dt; const r = q.r; let hit = 0;
    for (const b of this.col) { const X = q.x - b.x, Y = q.y - b.y, u = X * b.c + Y * b.s, v = -X * b.s + Y * b.c, w = q.z + r - (b.z0 + b.z1) / 2, au = b.hx + r - Math.abs(u), av = b.hy + r - Math.abs(v), aw = (b.z1 - b.z0) / 2 + r - Math.abs(w); if (au <= 0 || av <= 0 || aw <= 0) continue; hit = 1; if (aw <= au && aw <= av || (w > 0 && aw < .12)) { q.z += Math.sign(w) * aw; if (q.vz * w < 0) { if (Math.abs(q.vz) > .6) on('land', q, -q.vz); q.vz *= -.32; } q.vx *= .82; q.vy *= .82; } else { let nx, ny; if (au < av) { const s = Math.sign(u); nx = b.c * s; ny = b.s * s; q.x += nx * au; q.y += ny * au; } else { const s = Math.sign(v); nx = -b.s * s; ny = b.c * s; q.x += nx * av; q.y += ny * av; } const n = q.vx * nx + q.vy * ny; if (n < 0) { q.vx -= 1.5 * n * nx; q.vy -= 1.5 * n * ny; on('land', q, -n); } } }
    const [bx, by, br, bh] = this.J.bin, d = Math.hypot(q.x - bx, q.y - by); if (d < br && q.vz < 0 && q.z > bh && q.z < bh + .25) { const k = Math.exp(-14 * dt); q.vx *= k; q.vy *= k; } if (d < br - r * .6 && q.z < bh && q.z > .02 && q.m !== 'apar') { q.vx = (bx - q.x) * 4; q.vy = (by - q.y) * 4; if (!q.binned) { q.binned = true; on('bin', q, 1); } } else if (d < br + r && q.z < bh - .02 && !q.binned) { const n = d || 1, nx = (q.x - bx) / n, ny = (q.y - by) / n; q.x = bx + nx * (br + r); q.y = by + ny * (br + r); const v = q.vx * nx + q.vy * ny; if (v < 0) { q.vx -= 1.5 * v * nx; q.vy -= 1.5 * v * ny; } }
    if (q.z < 0) { q.z = 0; if (q.vz < 0) { if (q.vz < -.6) on('land', q, -q.vz); q.vz *= -.34; } hit = 1; const k = Math.exp(-(q.m === 'ball' || q.m === 'apple' ? 1.8 : 5) * dt); q.vx *= k; q.vy *= k; }
    const v = Math.hypot(q.vx, q.vy, q.vz); q.spin = (q.spin ?? 0) + v * dt * 5; if (hit && v < .22) { q.rest = true; q.vx = q.vy = q.vz = 0; q.spin = 0; } if (q.z < -2 || Math.abs(q.x) > 60) { q.rest = true; q.z = 0; q.x = 13; q.y = 6; }
    q.g.position.set(q.x, q.z, -q.y); q.g.rotation.set(q.rest ? 0 : q.spin * .7, q.a, q.rest ? 0 : q.spin); if (q.y < 3) this.moved = true;
  }
  step(dt, sound, on) {
    for (const c of this.chairs) if (!c.ridden) this.chairStep(c, dt, sound); for (const q of this.items) { if (q.rest || q.held) continue; const k = Math.ceil(dt / .012); for (let i = 0; i < k; i++) this.itemStep(q, dt / k, on); }
    for (const q of this.doors) if (q.k !== q.to) { q.k = q.to > q.k ? Math.min(q.to, q.k + dt * (q.big ? 1.3 : 1.9)) : Math.max(q.to, q.k - dt * (q.big ? 1.3 : 1.9)); q.g.rotation.y = q.a + q.open * ease(q.k); if (q.big) this.hang(q); if (q.sun) this.moved = true; if (q.k === 0) sound?.(q.big ? 'shut' : 'click', .7, q); }
    for (const q of [...(this.by.fryer ?? [])]) if (q.k !== q.to) { q.k = q.to > q.k ? Math.min(q.to, q.k + dt * 2.4) : Math.max(q.to, q.k - dt * 2.4); q.g.position.z = -(q.y - q.slide * ease(q.k)); }
    for (const q of [...this.blinds, ...this.by.pscreen]) if (q.k !== q.to) { q.k = q.to > q.k ? Math.min(q.to, q.k + dt * 1.1) : Math.max(q.to, q.k - dt * 1.1); q.g.scale.y = q.k; if (q.t === 'blind') this.moved = true; }
  }
  // instance lists for this view
  draw(cam, near = 5.5, sunToo, all) {
    this.f.setFromProjectionMatrix(this.M.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); const e = cam.position; for (const m in this.set) for (const x of this.set[m]) { x.count = 0; if (sunToo && x.sun) x.sun.count = 0; } let n = 0; const s = new T.Vector3(1, 1, 1), P = new T.Vector3(), Q = new T.Quaternion(), Y = new T.Vector3(0, 1, 0);
    for (const c of this.chairs) { P.set(c.x, c.z || 0, -c.y); Q.setFromAxisAngle(Y, c.a); this.M.compose(P, Q, s); const S = this.set[c.m]; if (sunToo && c.y < 3.6) { const y = S[1].sun; y.setMatrixAt(y.count++, this.R.multiplyMatrices(this.M, y.L)); y.instanceMatrix.needsUpdate = true; } this.sp.center.set(c.x, .5, -c.y); if (!all && !this.f.intersectsSphere(this.sp)) continue; const d = this.sp.center.distanceTo(e), x = S[d < near ? 0 : 1]; x.setMatrixAt(x.count++, this.R.multiplyMatrices(this.M, x.L)); x.instanceMatrix.needsUpdate = true; this.blob.setMatrixAt(n++, this.R.makeScale(.86, 1, .86).setPosition(c.x, .004, -c.y)); }
    for (const q of this.items) { if (q.held || !q.rest || q.z > .02) continue; this.blob.setMatrixAt(n++, this.R.makeScale(.16, 1, .16).setPosition(q.x, .004, -q.y)); } const t = this.by.trolley[0]; this.blob.setMatrixAt(n++, this.R.makeRotationY(t.a).scale(new T.Vector3(.75, 1, 1.0)).setPosition(t.x, .004, -t.y)); this.blob.count = n; this.blob.instanceMatrix.needsUpdate = true;
  }
}
