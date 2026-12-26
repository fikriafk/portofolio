// Tide-fire: homing bolts, bursts, shock rings and crystal shards. One additive instanced batch, rebuilt on the CPU each frame.
import { scr } from '../screen.js';
import * as THREE from 'three/webgpu';
import { Fn, attribute, uv, vec3, vec4, float, normalize, cameraPosition, positionLocal, length, pow, max, abs, smoothstep, mix, select } from 'three/tsl';
import { U } from '../env.js';
import { CLAN } from './clans.js';
import { card, glowMat, HUES, crystalGeo, crystalMaterial, GROTTO } from '../world/skyland.js';

const N = 1000, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), a = V(), b = V(), c = V(), GOLD = [1, .62, .20], HOT = [1, .90, .66], CORAL = [1, .30, .10], TEAL = [.12, .85, .95];
export class Blasts {
  constructor(scene, W, snd) {
    Object.assign(this, { W, snd, bolts: [], fx: [], arcs: [], cool: 0, got: 0, n: 0, lock: null, eye: V() });
    const g = card(), dyn = (n) => new THREE.InstancedBufferAttribute(new Float32Array(N * n), n).setUsage(THREE.DynamicDrawUsage); g.setAttribute('i_a', this.A = dyn(4)); g.setAttribute('i_b', this.B = dyn(4)); g.setAttribute('i_c', this.C = dyn(3));   // centre+size, axis*stretch+kind, colour
    const A = attribute('i_a', 'vec4'), B = attribute('i_b', 'vec4'), m = glowMat(W.q, () => { const p = uv().sub(.5).mul(2), d = length(p), k = B.w, soft = pow(max(d.oneMinus(), 0), 2.2).mul(1.5), ring = smoothstep(.70, .93, d).mul(smoothstep(1, .95, d)), star = pow(max(d.oneMinus(), 0), 3).add(max(smoothstep(.12, 0, abs(p.x)).mul(smoothstep(1, .1, abs(p.y))), smoothstep(.12, 0, abs(p.y)).mul(smoothstep(1, .1, abs(p.x))))); return attribute('i_c', 'vec3').mul(k.lessThan(.5).select(soft, k.lessThan(1.5).select(ring, star))); });
    m.positionNode = Fn(() => { const f = normalize(cameraPosition.sub(A.xyz)), L = length(B.xyz), al = L.greaterThan(.001), r0 = normalize(vec3(0, 1, 0).cross(f)), r = al.select(B.xyz.div(max(L, .001)), r0), u = normalize(f.cross(r)); return A.xyz.add(r.mul(positionLocal.x.mul(A.w.add(L)))).add(u.mul(positionLocal.y.mul(A.w))); })();
    const o = this.o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 10; scene.add(o); this.g = g;
    // quarry: crystal lanterns hung around the archipelago
    const T = [[205, 26, 300], [150, 30, 250], [112, 34, 352], [40, 44, 262], [-30, 36, 236], [-66, 52, 300], [-122, 72, 205], [-190, 30, 175], [-238, 60, 262], [-210, 26, 60], [-150, 88, 96], [GROTTO.x + 40, 44, GROTTO.z + 14], [GROTTO.x - 22, 50, GROTTO.z - 14], [GROTTO.x - 60, 24, GROTTO.z - 34], [-120, 116, 330], [10, 150, 60], [90, 196, 20], [-300, 176, 180], [-420, 150, 40], [-118, 40, -118]];
    const geo = crystalGeo(), im = this.im = new THREE.InstancedMesh(geo, crystalMaterial(), T.length * 4), col = new Float32Array(T.length * 16); this.T = T.map(([x, y, z], i) => { const h = i % 4; for (let k = 0; k < 4; k++) col.set([...HUES[h], i * 2 + k], (i * 4 + k) * 4); return { p: V(x, y, z), h, on: true, r: 0 }; }); geo.setAttribute('i_col', new THREE.InstancedBufferAttribute(col, 4)); im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); im.frustumCulled = false; scene.add(im); this.total = T.length; this.M = new THREE.Matrix4(); this.Q = new THREE.Quaternion(); this.Q2 = new THREE.Quaternion(); this.first = true;
  }
  // Light that would fill the view is dimmed by how much of the view it takes, so a hit never blinds you
  put(x, y, z, s, r, g_, b_, k = 0, ax = 0, ay = 0, az = 0) { if (this.n >= N) return; const e = this.eye, L = ax * ax + ay * ay + az * az; let X = e.x - x, Y = e.y - y, Z = e.z - z; if (L > 1) { const t = Math.max(-.5, Math.min(.5, (X * ax + Y * ay + Z * az) / L)); X -= ax * t; Y -= ay * t; Z -= az * t; } const f = s / ((k === 1 ? 1.1 : .24) * Math.sqrt(X * X + Y * Y + Z * Z) + .01); if (f > 1) { const q = 1 / (f * f); r *= q; g_ *= q; b_ *= q; } const i = this.n++; this.A.array.set([x, y, z, s], i * 4); this.B.array.set([ax, ay, az, k], i * 4); this.C.array.set([r, g_, b_], i * 3); }
  spark(p, v, life, s, col, k = 0, grav = 0, st = 0, drag = 1.2, grow = 0) { if (this.fx.length < 760) this.fx.push({ p: p.clone(), v: v.clone(), t: 0, d: life, s, col, k, grav, st, drag, grow }); }
  aim(from, dir, G) {      // the hunter or lantern nearest the line of sight
    let best = null, bs = scr.touch ? .34 : .20; const go = (t, p, r, w) => { const D = a.copy(p).sub(from).length(); if (D > r || D < 6) return; const e = Math.acos(Math.min(1, a.dot(dir) / D)) * w + D * .00012; if (e < bs) { bs = e; best = t; } };
    for (const t of this.T) if (t.on) go(t, t.p, 420, scr.touch ? 2 : 1.15); if (G) for (const s of G.wilds.souls) if (!s.own && s.hp > 0 && s.st !== 'down' && s.st !== 'fall') go(s, s.pos, s.old ? 620 : 380, s.st === 'hunt' ? .7 : .9); return best;
  }
  flush() { this.g.instanceCount = Math.max(this.n, 1); }      // called again after anything else has drawn into the frame
  shoot(o) { this.bolts.push({ t: 0, life: 3.2, size: 1, grav: 0, home: 0, ...o }); if (this.bolts.length > 60) this.bolts.shift(); }
  fire(from, dir, v, lock, C, pow_ = 1) { this.cool = C.cd; this.shoot({ p: from.clone(), v: dir.clone().multiplyScalar(140 + v), lock, own: 'p', dmg: C.dmg * pow_, col: C.bolt, home: (lock?.pos ? 2.6 : 5.5) + C.home, size: C.size || C.cd < .2 ? C.size || .75 : pow_ > 1.3 ? 1.35 : 1.1 }); this.snd?.shoot(); for (let i = 0; i < 9; i++) this.spark(from, b.set(Math.random() - .5, Math.random() - .5, Math.random() - .5).multiplyScalar(14).addScaledVector(dir, v + 22), .25 + Math.random() * .2, .7, i % 3 ? C.bolt : HOT, 0, 0, .05, 3); this.spark(from, b.copy(dir).multiplyScalar(v), .12, 5, HOT, 0, 0, 0, 0, 4); }
  // lightning: a jagged line that lives for a third of a second
  arc(x, z, y0, y1) { const p = []; let u = 0, w = 0; for (let i = 0; i <= 14; i++) { const f = i / 14; p.push(V(x + u * (1 - f), y0 + (y1 - y0) * f, z + w * (1 - f))); u += (Math.random() - .5) * 46; w += (Math.random() - .5) * 46; } this.arcs.push({ p, t: 0 }); }
  boom(p, k = 1, col = CORAL, wet = 0) {
    U.blast.value.set(p.x, p.y, p.z, 5 * k); U.blastCol.value.setRGB(...col); const z = V(); this.spark(p, z, .16, 20 * k, HOT, 0, 0, 0, 0, 22); this.spark(p, z, .55, 12 * k, col, 0, 0, 0, 0, 30 * k); this.spark(p, z, .5, 4, GOLD, 1, 0, 0, 0, 62 * k); this.spark(p, z, .75, 3, TEAL, 1, 0, 0, 0, 40 * k);
    for (let i = 0; i < 30; i++) { b.set(Math.random() - .5, Math.random() - .35, Math.random() - .5).normalize().multiplyScalar((12 + Math.random() * 34) * k); this.spark(p, b, .5 + Math.random() * .8, .35 + Math.random() * .5, i % 4 ? GOLD : TEAL, 0, 22, .055, 1.6); }
  }
  shatter(t, G) {
    t.on = false; t.r = 40; this.got++; const col = HUES[t.h]; this.boom(t.p, 1.05, col); for (let i = 0; i < 46; i++) { b.set(Math.random() - .5, Math.random() - .3, Math.random() - .5).normalize().multiplyScalar(6 + Math.random() * 26); this.spark(t.p, b, 1.2 + Math.random() * 2.0, .7 + Math.random() * 1.3, col, 2, 7, 0, 1.4); }
    this.snd?.chime(this.got); G.lantern(this.got, this.total);
  }
  update(dt, G) {
    this.cool -= dt; this.n = 0; this.eye.copy(G.cam); const S = G.W.sky, hit = V(); U.blast.value.w *= Math.exp(-6 * dt);
    for (let i = this.bolts.length - 1; i >= 0; i--) {
      const o = this.bolts[i], foe = o.own === 'e' || o.own === 'h'; o.t += dt; let dead = o.t > o.life; const sp = o.v.length(), L = o.lock, live = L && (L.on || L.hp > 0 && L.st !== 'down');
      if (o.grav) o.v.y -= o.grav * dt; if (live) { a.copy(L.p || L.pos); if (L.vel) a.addScaledVector(L.vel, a.distanceTo(o.p) / sp); a.sub(o.p).normalize().multiplyScalar(sp); if (a.dot(o.v) > 0) o.v.lerp(a, 1 - Math.exp(-o.home * dt)).normalize().multiplyScalar(sp); } else if (o.own === 'e' && o.t < 1.1) { a.copy(G.wilds.prey.pos).sub(o.p).normalize().multiplyScalar(sp); if (a.dot(o.v) > 0) o.v.lerp(a, 1 - Math.exp(-o.home * dt)).normalize().multiplyScalar(sp); }
      for (let s = 0; s < 3 && !dead; s++) {
        o.p.addScaledVector(o.v, dt / 3); const g = G.h0(o.p.x, o.p.z), far = o.p.distanceToSquared(G.cam) > 1e6; if (o.p.y < Math.max(g, 0)) { dead = true; o.p.y = Math.max(g, 0) + .3; if (g < 0) G.fx.ring(o.p, 0, foe ? 12 : 26, 9, 1.5, 1, .8); else G.fx.ring(o.p, g, 12, 7, 1.4, 0, .5); }
        else if (!far && (!s || !foe) && G.W.rocks.push(o.p, foe ? 1.6 : 2.2, hit)) { dead = true; G.fx.ring(o.p, o.p.y, 12, 7, 1.6, 0, .5); } else if (!s) { const t = S.topAt(o.p.x, o.p.z, o.p.y + 6); if (t > o.p.y) { dead = true; G.fx.ring(o.p, o.p.y, 12, 7, 1.6, 0, .5); } }
        if (!foe) { const e = G.wilds.struck(o.p, 1.7 + o.size, o.own); if (e) { dead = 3; G.wilds.hurt(e, o.dmg, G, o.own); this.boom(o.p, .42 + o.size * .12, o.col); this.snd?.boom(o.p.distanceTo(G.cam) * 1.3); } if (o.own === 'p') for (const t of this.T) if (t.on && t.p.distanceTo(o.p) < 5.5) { dead = 2; this.shatter(t, G); } }
        else if (G.struck(o)) { dead = 3; this.boom(o.p, .26, o.col); this.snd?.boom(12); }
      }
      if (dt > 0) for (let k = 0; k < (foe ? 2 : 3); k++) this.spark(b.copy(o.p).addScaledVector(o.v, -dt * k / 3), c.set(Math.random() - .5, Math.random() - .5, Math.random() - .5).multiplyScalar(5), .4 + Math.random() * .4, (2.0 + Math.random() * 1.4) * o.size, k ? o.col : GOLD, 0, 0, 0, 2, -2);
      a.copy(o.v).normalize(); const D = o.p.distanceTo(G.cam), z = Math.max(1, D / 70) * o.size, nr = Math.min(1, .35 + D / 70), C = o.col; this.put(o.p.x, o.p.y, o.p.z, 2.6 * z, ...HOT, 0, a.x * 5, a.y * 5, a.z * 5); this.put(o.p.x, o.p.y, o.p.z, (foe ? 9 : 10) * z * nr, C[0] * .5, C[1] * .5, C[2] * .5); this.put(o.p.x - a.x * 6, o.p.y - a.y * 6, o.p.z - a.z * 6, 3.6 * z, C[0] * .4 + .04, C[1] * .4 + .04, C[2] * .4 + .04, 0, a.x * 20, a.y * 20, a.z * 20);
      if (dead) { if (dead === true) { this.boom(o.p, foe ? .6 : .8, o.col); this.snd?.boom(o.p.distanceTo(G.cam)); if (foe && o.own === 'h') G.splash?.(o); } this.bolts.splice(i, 1); }
    }
    for (let i = this.arcs.length - 1; i >= 0; i--) { const o = this.arcs[i]; o.t += dt; if (o.t > .42) { this.arcs.splice(i, 1); continue; } const k = (1 - o.t / .42) * (.55 + .45 * Math.sin(o.t * 90)); for (let j = 1; j < o.p.length; j++) { const p = o.p[j - 1], q = o.p[j], L = p.distanceTo(q); a.copy(p).add(q).multiplyScalar(.5); b.copy(q).sub(p).multiplyScalar(1.15); this.put(a.x, a.y, a.z, 7, .85 * k, .8 * k, 1 * k, 0, b.x, b.y, b.z); this.put(a.x, a.y, a.z, 34, .28 * k, .20 * k, .5 * k, 0, b.x, b.y, b.z); } }
    // a pillar of light over every fallen dragon that can be claimed
    for (const s of G.wilds.souls) if (s.st === 'down' && s.pos.distanceTo(G.cam) < 1500) { const h = CLAN[s.clan].bolt, k = (.42 + .12 * Math.sin(G.time * 3)) * Math.min(1, (160 - s.t) / 12), w = Math.max(5, s.pos.distanceTo(G.cam) / 40); this.put(s.pos.x, s.pos.y + 62, s.pos.z, w, h[0] * k, h[1] * k, h[2] * k, 0, 0, 170, 0); this.put(s.pos.x, s.pos.y + 1, s.pos.z, 13 + 3 * Math.sin(G.time * 3), h[0] * k, h[1] * k, h[2] * k, 1); }
    for (let i = this.fx.length - 1; i >= 0; i--) { const p = this.fx[i]; p.t += dt; if (p.t >= p.d) { this.fx[i] = this.fx[this.fx.length - 1]; this.fx.pop(); continue; } p.v.multiplyScalar(Math.exp(-p.drag * dt)); p.v.y -= p.grav * dt; p.p.addScaledVector(p.v, dt); const f = p.t / p.d, k = (1 - f) ** 1.5 * (p.k === 2 ? .55 + .45 * Math.sin(p.t * 30 + i) : 1); this.put(p.p.x, p.p.y, p.p.z, Math.max(.05, p.s + p.grow * f), p.col[0] * k, p.col[1] * k, p.col[2] * k, p.k, p.v.x * p.st, p.v.y * p.st, p.v.z * p.st); }
    // lanterns bob, turn, and slowly grow back
    const t = G.time; this.T.forEach((q, i) => { if (!q.on && (q.r -= dt) < 0 && this.got < this.total) q.r = 0; const s = q.on ? 1 : 0, y = Math.sin(t * .8 + i) * .5; this.Q.setFromAxisAngle(b.set(0, 1, 0), t * .5 + i); for (let k = 0; k < 4; k++) { const an = k * 2.094; this.Q2.setFromAxisAngle(c.set(Math.cos(an), 0, Math.sin(an)), k === 3 ? Math.PI : k ? .62 : .10).premultiply(this.Q); const z = s * (k === 0 ? 1.5 : k === 3 ? .8 : .95); this.im.setMatrixAt(i * 4 + k, this.M.compose(a.set(q.p.x, q.p.y + y - .8, q.p.z), this.Q2, c.set(z, z, z))); } if (q.on && q.p.distanceTo(G.cam) < 700) { const h = HUES[q.h], k = .30 + .08 * Math.sin(t * 2 + i); this.put(q.p.x, q.p.y + y + .8, q.p.z, 13, h[0] * k, h[1] * k, h[2] * k); } }); this.im.instanceMatrix.needsUpdate = true;
    if (this.lock) { const q = this.lock, p = q.p || q.pos, z = Math.max(1, p.distanceTo(G.cam) / 90), k = (6.5 * (q.S ? 1 + q.S * .45 : 1) + Math.sin(t * 6) * .5) * z; q.pos ? this.put(p.x, p.y, p.z, k, 1, .26, .16, 1) : this.put(p.x, p.y + .8, p.z, k, .9, .62, .3, 1); if (q.m === 'aim') this.put(p.x, p.y, p.z, k * 1.3, 1, .85, .3, 1); }
    this.flush(); this.A.needsUpdate = this.B.needsUpdate = this.C.needsUpdate = true;
  }
}
