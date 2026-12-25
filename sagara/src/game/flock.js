// Wild dragons. Same rig as Sagara, other colours and builds: a roaming flight, two that rest on the isles, and the Old One.
import * as THREE from 'three/webgpu';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { Dragon } from '../heroes/dragon.js';
import { damp, clamp, smooth } from '../heroes/legs.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a)), a = V(), b = V();
// tint columns say what the red, green and blue of Sagara's own skin turn into
const TINT = { ember: [[.85, .62, .22], [1.6, .20, .10], [1.5, .16, .10]], violet: [[.95, .42, .70], [.62, .22, 1.3], [.55, .14, 1.4]], moss: [[1.0, .80, .20], [.42, .95, .16], [.34, .80, .20]], pearl: [[.75, .52, .42], [1.9, 1.9, 1.75], [1.7, 1.8, 2.0]], old: [[.50, .62, .44], [.42, .62, .50], [.40, .55, .62]] };
const WILD = [      // path centre, radii, height swing, speed, phase, scale, tint, head, wing
  { c: [-60, 74, 250], r: [150, 95], h: 16, v: 21, u: .2, s: .92, t: 'ember' }, { c: [-90, 96, 210], r: [190, 130], h: 24, v: 24, u: 2.6, s: 1.12, t: 'violet' }, { c: [-150, 170, 60], r: [120, 105], h: 14, v: 20, u: 4.4, s: .85, t: 'moss' }, { c: [40, 120, 190], r: [210, 150], h: 30, v: 26, u: 5.4, s: 1.0, t: 'pearl' }, { c: [-300, 120, 90], r: [170, 150], h: 34, v: 25, u: 1.2, s: 1.2, t: 'ember' },
  { c: [-110, 196, 150], r: [330, 235], h: 26, v: 25, u: 5.86, s: 6.2, t: 'old', old: true },
];
export class Flock {
  static async load(scene, W, snd, url) { const g = (await new GLTFLoader().loadAsync(url)).scene; return new Flock(scene, W, snd, g); }
  constructor(scene, W, snd, g) {
    this.snd = snd; this.W = W; this.form = 0; const top = (x, z) => W.sky.topAt(x, z, 1e9);
    const mk = (o) => { const d = new Dragon(scene, clone(g), top, { tint: TINT[o.t], S: o.s }); d.o = o; d.fly = d.open = 1; d.legW = 0; d.phase = o.u * 3; d.eva = V(); d.ev = V(); d.roar = 5 + o.u * 7; return d; };
    this.list = WILD.map(mk); for (const d of this.list) { this.path(d.o, d.o.u, d.pos); d.first = true; }
    this.rest = [['isleA', 0, .10, .30, .6, 'moss'], ['isleB', 0, -.1, .30, 2.4, 'violet']].map(([n, k, fx, fz, y, t]) => { const I = W.sky.isles.filter((i) => i.n === n)[k], d = mk({ s: 1, t, u: k }); d.fly = d.open = 0; d.legW = 1; d.place(I.x + fx * I.R, I.z + fz * I.R, y); d.home = I; return d; });
  }
  path(o, u, p) { return p.set(o.c[0] + Math.cos(u) * o.r[0] * (1 + .18 * Math.sin(u * 2 + o.u)), o.c[1] + Math.sin(u * 2 + o.u) * o.h, o.c[2] + Math.sin(u) * o.r[1] * (1 + .15 * Math.cos(u * 3 + o.u))); }
  startle(p) { for (const d of this.list) if (!d.o.old && d.pos.distanceTo(p) < 45) { d.ev.copy(d.pos).sub(p).normalize().multiplyScalar(30); d.ev.y = Math.abs(d.ev.y) + 8; d.spin = 1; this.snd?.cry(d.pos.distanceTo(this.eye), .8); } }
  update(dt, G) {
    this.eye = G.cam; a.copy(G.look).sub(G.cam).normalize(); const t = G.time; this.form = damp(this.form, G.rallyT > 0 && G.st === 'fly' ? 1 : 0, .5, dt); G.rallyT = Math.max(0, (G.rallyT || 0) - dt);
    this.list.forEach((d, i) => {
      const o = d.o, ds = o.v / Math.hypot(o.r[0] * Math.sin(o.u), o.r[1] * Math.cos(o.u), 1); o.u += ds * dt; const p0 = b.copy(d.pos), w = this.path(o, o.u, V());
      d.ev.multiplyScalar(Math.exp(-1.1 * dt)); d.eva.addScaledVector(d.ev, dt).multiplyScalar(Math.exp(-.45 * dt)); w.add(d.eva);
      if (!o.old && this.form > .01) { const s = i % 2 ? 1 : -1, k = 1 + (i >> 1), c = Math.cos(G.d.yaw), n = Math.sin(G.d.yaw), X = s * k * 15, Z = -k * 7 + 8; w.lerp(a.set(G.d.pos.x + X * c + Z * n, G.d.pos.y + 2.5 * k + Math.sin(t * .9 + i) * 1.5, G.d.pos.z - X * n + Z * c), smooth(this.form)); a.copy(G.look).sub(G.cam).normalize(); }
      if (d.first) { d.pos.copy(w); d.first = false; d.vel.set(0, 0, 1); return; }
      const far = d.pos.distanceTo(w), mv = Math.min(far, Math.max(o.v * 1.6, far * 1.4) * dt); if (dt > 0) { d.pos.lerp(w, far > 1e-4 ? Math.min(1, mv / far) : 0); const v = V().copy(d.pos).sub(p0).divideScalar(dt); d.vel.lerp(v, 1 - Math.exp(-4 * dt)); }
      const y = Math.atan2(d.vel.x, d.vel.z), e = wrap(y - d.yaw), sp = d.vel.length(); d.yaw = d.old_ === undefined ? (d.old_ = 1, y) : d.yaw + e * (1 - Math.exp(-3 * dt)); d.yawRate = damp(d.yawRate, e * 3, 3, dt); d.pitch = damp(d.pitch, -Math.asin(clamp(d.vel.y / Math.max(sp, 1), -.8, .8)) * .9, 3, dt); d.spin = Math.max(0, (d.spin || 0) - dt * .85); d.roll = damp(d.roll, clamp(-d.yawRate * 2.2, -.9, .9), 2.5, dt);
      const beat = o.old ? .75 : clamp(.35 + d.vel.y * .16 + Math.sin(t * .45 + o.u * 0 + i * 2) * .8, .04, 1); d.amp = damp(d.amp, beat, 1.6, dt); d.rate = o.old ? .20 : .55 + .35 * d.amp; d.lookT.set(clamp(wrap(Math.atan2(G.d.pos.x - d.pos.x, G.d.pos.z - d.pos.z) - d.yaw) * .5, -.7, .7), 0);
      const D = d.pos.distanceTo(G.cam), see = D < 30 * o.s || b.copy(d.pos).sub(G.cam).normalize().dot(a) > .42; d.g.visible = see; if (see || dt === 0) { const r0 = d.roll; if (d.spin) d.roll += 6.283 * smooth(1 - d.spin); d.update(dt); d.roll = r0; }
      if ((d.roar -= dt) < 0) { d.roar = 16 + Math.random() * 26; if (o.old ? D < 420 : D < 140) { d.jaw = 1; o.old ? this.snd?.roar(D) : this.snd?.cry(D, .5 / o.s); } }
    });
    for (const d of this.rest) { const D = d.pos.distanceTo(G.cam); d.g.visible = D < 420 && (D < 25 || b.copy(d.pos).sub(G.cam).normalize().dot(a) > .42); if (!d.g.visible) continue; const X = G.d.pos, y = wrap(Math.atan2(X.x - d.pos.x, X.z - d.pos.z) - d.yaw); d.lookT.set(clamp(y / 1.2, -1, 1), clamp(-Math.atan2(X.y - d.pos.y - 1.2, D) / 1.1, -.6, .8)); d.crouch = damp(d.crouch, D > 60 ? 1.1 : .2, 1.2, dt); d.open = damp(d.open, D < 45 && Math.sin(t * .5) > .3 ? .5 : 0, 1.5, dt); d.vel.set(0, 0, 0); d.update(dt); }
  }
}
