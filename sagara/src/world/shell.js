// Exact collision against a sculpted mesh: triangles hashed once per geometry, shared by every copy placed in the world.
import * as THREE from 'three/webgpu';
const key = (a, b, c) => ((a + 512) * 1024 + b + 512) * 1024 + c + 512, C = 8, V = () => new THREE.Vector3(), a = V(), b = V(), c = V(), n = V(), q = V(), T = new THREE.Triangle();
export class Shell {
  constructor(g) {
    const p = g.attributes.position, ix = g.index, m = ix.count / 3; this.v = new Float32Array(m * 9); this.map = new Map(); this.seen = new Int32Array(m); this.tick = 0;
    for (let i = 0; i < m; i++) {
      a.fromBufferAttribute(p, ix.getX(i * 3)); b.fromBufferAttribute(p, ix.getX(i * 3 + 1)); c.fromBufferAttribute(p, ix.getX(i * 3 + 2)); this.v.set([a.x, a.y, a.z, b.x, b.y, b.z, c.x, c.y, c.z], i * 9); T.set(a, b, c); T.getNormal(n);
      const f = Math.floor, x0 = f(Math.min(a.x, b.x, c.x) / C), x1 = f(Math.max(a.x, b.x, c.x) / C), y0 = f(Math.min(a.y, b.y, c.y) / C), y1 = f(Math.max(a.y, b.y, c.y) / C), z0 = f(Math.min(a.z, b.z, c.z) / C), z1 = f(Math.max(a.z, b.z, c.z) / C);
      for (let x = x0; x <= x1; x++) for (let y = y0; y <= y1; y++) for (let z = z0; z <= z1; z++) { if (Math.abs(n.dot(q.set((x + .5) * C, (y + .5) * C, (z + .5) * C).sub(a))) > C * .9) continue; const k = key(x, y, z), l = this.map.get(k); l ? l.push(i) : this.map.set(k, [i]); }
    }
  }
  // sphere at local p: returns penetration depth and writes the way out; a centre behind the surface is still pushed to the front
  push(p, r, out) {
    let best = 1e9, bs = 0; const t = ++this.tick, f = Math.floor, v = this.v; for (let x = f((p.x - r) / C); x <= f((p.x + r) / C); x++) for (let y = f((p.y - r) / C); y <= f((p.y + r) / C); y++) for (let z = f((p.z - r) / C); z <= f((p.z + r) / C); z++) { const l = this.map.get(key(x, y, z)); if (!l) continue; for (const i of l) { if (this.seen[i] === t) continue; this.seen[i] = t; const o = i * 9; T.a.set(v[o], v[o + 1], v[o + 2]); T.b.set(v[o + 3], v[o + 4], v[o + 5]); T.c.set(v[o + 6], v[o + 7], v[o + 8]); T.closestPointToPoint(p, q); const d = q.distanceTo(p); if (d > r || d > best + 1e-3) continue; T.getNormal(n); const s = n.dot(b.copy(p).sub(q)); if (d < best - 1e-3 || Math.abs(s) > Math.abs(bs)) { best = Math.min(best, d); bs = s; if (s < 0 || d < 1e-3) out.copy(n); else out.copy(b).divideScalar(d); } } }
    if (best > r) return 0; const h = bs < 0 ? r + best : r - best; out.multiplyScalar(h); return h;
  }
}
// highest walkable surface as a small height field in local space; lid: ignore everything above it, and blank what stands on it
export function topField(g, W, cell, lo, lid = 1e9) {
  const p = g.attributes.position, ix = g.index, w = Math.ceil(W * 2 / cell), h = new Float32Array(w * w).fill(-1e9), bar = lid < 1e9 ? new Uint8Array(w * w) : null, A = V(), B = V(), D = V(), f = (k) => Math.floor((k + W) / cell);
  for (let i = 0; i < ix.count; i += 3) { A.fromBufferAttribute(p, ix.getX(i)); B.fromBufferAttribute(p, ix.getX(i + 1)); D.fromBufferAttribute(p, ix.getX(i + 2)); const lid_ = Math.min(A.y, B.y, D.y) > lid; if (lid_ && Math.min(A.y, B.y, D.y) > lid + 70) continue; const d = (B.z - D.z) * (A.x - D.x) + (D.x - B.x) * (A.z - D.z); if (Math.abs(d) < 1e-6) continue;
    for (let j = Math.max(0, f(Math.min(A.z, B.z, D.z))); j <= Math.min(w - 1, f(Math.max(A.z, B.z, D.z)) + 1); j++) for (let k = Math.max(0, f(Math.min(A.x, B.x, D.x))); k <= Math.min(w - 1, f(Math.max(A.x, B.x, D.x)) + 1); k++) { const X = k * cell - W, Z = j * cell - W, a1 = ((B.z - D.z) * (X - D.x) + (D.x - B.x) * (Z - D.z)) / d, b1 = ((D.z - A.z) * (X - D.x) + (A.x - D.x) * (Z - D.z)) / d; if (a1 < -.001 || b1 < -.001 || a1 + b1 > 1.001) continue; const Y = a1 * A.y + b1 * B.y + (1 - a1 - b1) * D.y, o = j * w + k; if (lid_) bar[o] = 1; else if (Y > h[o]) h[o] = Y; } }
  for (let i = 0; i < h.length; i++) if (h[i] < lo || bar?.[i]) h[i] = -1e9; return { h, w, W, cell };
}
export function makeTop(F, x, y, z, a, s) { const { h: H, w, W, cell } = F, cs = Math.cos(a), sn = Math.sin(a), R = W * s; return (px, pz) => { const dx = px - x, dz = pz - z; if (dx * dx + dz * dz > R * R * 2) return -1e9; const X = ((dx * cs - dz * sn) / s + W) / cell, Z = ((dx * sn + dz * cs) / s + W) / cell, i = Math.floor(X), j = Math.floor(Z); if (i < 0 || j < 0 || i > w - 2 || j > w - 2) return -1e9; const o = j * w + i, A = H[o], B = H[o + 1], D = H[o + w], E = H[o + w + 1]; if (Math.min(A, B, D, E) < -1e8) return -1e9; const u = X - i, t = Z - j; return y + s * ((A * (1 - u) + B * u) * (1 - t) + (D * (1 - u) + E * u) * t); }; }
