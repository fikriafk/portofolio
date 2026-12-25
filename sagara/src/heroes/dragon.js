// SAGARA: rig, skin shading and procedural performance (idle, gait, take-off, flapping, glide, dive, flare).
import * as THREE from 'three/webgpu';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { attribute, positionWorld as P, normalWorld, normalView, vec2, vec3, vec4, float, mix, smoothstep, max, min, abs, sin, cos, dot, normalize, pow, cameraPosition, texture, fract, atan, length, varying, clamp, faceDirection, Fn, uniform } from 'three/tsl';
import { U, T, texture3Dlod, keyShadow, sky } from '../env.js';
import { L, lay, nrh, bumpRest } from '../mat.js';
import { Leg, Gait, damp, clamp as cl, smooth } from './legs.js';

const triRest = (l, p, s) => { const n = abs(p.xy).div(length(p.xy).add(1e-4)), w = smoothstep(.55, .83, n.x), qa = vec2(p.y, p.z.negate()).mul(s), qb = vec2(p.x, p.z.negate()).mul(s), a = nrh(l, qa), b = nrh(l, qb); return { c: mix(lay(l, qb), lay(l, qa), w).x, g: mix(vec3(b.x, 0, b.y.negate()), vec3(0, a.x, a.y.negate()), w), h: mix(b.z, a.z, w) }; };
// Film-style skin: hand-placed colour baked per vertex, soft broad scales on the back only, warm light bleeding through the edges.
// Tint columns say what the red, green and blue of the skin turn into. They belong to the drawn object, so every dragon shares one material.
const TU = [0, 1, 2].map((i) => uniform(new THREE.Vector3()).onObjectUpdate(({ object }) => object.userData.tint?.[i])), SELF = [[1, 0, 0], [0, 1, 0], [0, 0, 1]], recolour = (c) => TU[0].mul(c.r).add(TU[1].mul(c.g)).add(TU[2].mul(c.b));
const once = (f) => { let v; return () => (v ??= f()); };
const bodyMaterial = once(() => {
  const m = new THREE.MeshPhysicalNodeMaterial(), rp = attribute('_rp', 'vec4'), k = attribute('_mat', 'vec4'), col = attribute('_col', 'vec3'), id = k.x, ao = k.y, fade = k.z, dors = k.w, limb = rp.w, s = rp.z, isHorn = id.greaterThan(.5).and(id.lessThan(1.5)), isTooth = id.greaterThan(1.5).and(id.lessThan(2.5)), isLea = id.greaterThan(2.5).and(id.lessThan(3.5)), isRib = id.greaterThan(3.5), plain = isHorn.or(isTooth).or(isLea).or(isRib);
  const t = triRest(L.scale, rp.xyz, .40), up = smoothstep(.45, .75, dors).mul(limb.oneMinus()).mul(fade), scute = fract(s.mul(3.1)), vent = smoothstep(.30, .16, dors).mul(limb.oneMinus()).mul(fade), groove = smoothstep(.10, 0, scute).add(smoothstep(.93, 1, scute)).mul(vent), nz = texture3Dlod(rp.xyz.mul(.9)).b;
  const skin = col.mul(mix(1, mix(.72, 1.16, t.h), up.mul(.8))).mul(groove.mul(.28).oneMinus()), horn = mix(vec3(.16, .045, .028), vec3(.74, .44, .27), smoothstep(.1, .95, limb)), lea = mix(vec3(.11, .040, .016), vec3(.19, .075, .030), nz), wet = smoothstep(5, 1.0, P.y).mul(.15).add(U.storm.mul(.6));
  const base = isHorn.select(horn, isTooth.select(vec3(.80, .74, .60), isLea.select(lea, isRib.select(vec3(.008, .045, .055), skin)))); const base_ = recolour(base); m.colorNode = base_.mul(mix(1, .85, wet)); m.aoNode = mix(.25, 1, ao);
  m.roughnessNode = isTooth.select(float(.25), isLea.select(float(.62), mix(.50, .40, up).sub(wet.mul(.15)))); m.clearcoatNode = plain.select(float(.1), float(.22)); m.clearcoatRoughnessNode = float(.38); m.metalnessNode = float(0);
  m.normalNode = bumpRest(normalView, rp.xyz, plain.select(vec3(0), mix(t.g.mul(up).mul(.55), vec3(0, 0, smoothstep(.12, 0, scute).sub(smoothstep(.90, 1, scute)).mul(-.45)), vent)), fade);
  const V = normalize(cameraPosition.sub(P)), N = normalWorld, wrap = smoothstep(-.55, .30, dot(N, U.sunDir)).sub(smoothstep(0, .5, dot(N, U.sunDir))), rim = pow(max(dot(N, V), 0).oneMinus(), 3); m.emissiveNode = base_.mul(vec3(1.35, .95, .8)).mul(max(wrap, 0)).mul(U.sunCol).mul(.12).mul(ao).add(sky(vec3(0, 1, 0)).mul(rim).mul(N.y.mul(.5).add(.5)).mul(ao).mul(vec3(.10, .17, .19))); return m;
});
const membraneMaterial = once(() => {
  const m = new THREE.MeshPhysicalNodeMaterial({ side: THREE.DoubleSide }), q = attribute('_uv', 'vec4'), v = q.y, sail = smoothstep(19, 19.5, q.x), n0 = texture3Dlod(vec3(q.x.mul(.9), v.mul(1.3), .13)).b, ray = abs(fract(q.x).sub(.5)).mul(2), edge = smoothstep(.90, 1.0, v);
  const vein = smoothstep(.035, 0, abs(texture3Dlod(vec3(q.x.mul(.7), v.mul(.5), .4)).b.sub(.5))).mul(.35).mul(sail.oneMinus()), wing = mix(vec3(.010, .105, .120), vec3(.52, .125, .034), smoothstep(.22, .85, v.add(n0.sub(.5).mul(.35)))), fin = mix(vec3(.20, .038, .016), vec3(.66, .20, .055), smoothstep(.0, .95, v)), col = recolour(mix(wing, fin, sail)).mul(vein.oneMinus()).mul(mix(1, .80, pow(ray, 6))).mul(mix(1, .62, edge.mul(sail.oneMinus())));
  m.colorNode = col; m.roughnessNode = float(.55); m.clearcoatNode = float(.08); m.clearcoatRoughnessNode = float(.4);
  const S = U.sunDir, N = normalWorld, V = normalize(cameraPosition.sub(P)), back = max(dot(N, S).negate(), 0), fwd = pow(max(dot(V.negate(), S), 0), 4); m.emissiveNode = col.mul(vec3(1.25, .95, .75)).mul(back.mul(.24).add(fwd.mul(back.add(.12)).mul(.7))).mul(U.sunCol).mul(.62).add(sky(vec3(0, 1, 0)).mul(col).mul(.30)); return m;
});
const eyeMaterial = once(() => { const m = new THREE.MeshPhysicalNodeMaterial(), d = attribute('_uv', 'vec3'), r = length(d.xy), a = atan(d.y, d.x), pup = smoothstep(.215, .245, length(vec2(d.x.mul(1.15), d.y.mul(.62)))), iris = smoothstep(.80, .76, r), f = texture3Dlod(vec3(sin(a.mul(3)), sin(a.mul(5).add(1)), .2)).r, c = mix(vec3(1.0, .60, .07), vec3(.62, .15, .008), smoothstep(.18, .66, r.add(f.sub(.5).mul(.22)))).mul(mix(1, .35, smoothstep(.66, .78, r))).mul(mix(1.15, .62, smoothstep(-.4, .6, d.y))), hl = smoothstep(.135, .105, length(d.xy.sub(vec2(.20, .30)))).add(smoothstep(.062, .045, length(d.xy.sub(vec2(-.20, -.22)))).mul(.4)); const e = mix(vec3(.05, .035, .025), c.mul(pup).add(vec3(.004)), iris); m.colorNode = e; m.emissiveNode = e.mul(.45).add(vec3(.75).mul(hl)).mul(sky(vec3(0, 1, 0))); m.roughnessNode = float(.15); m.clearcoatNode = float(1); m.clearcoatRoughnessNode = float(.05); return m; });

const X = new THREE.Vector3(1, 0, 0), E = new THREE.Euler(), Qt = new THREE.Quaternion();
export const LF = [[.40, 1.72, 1.25], [.66, 1.16, .72], [.64, .50, 1.06], [.66, .13, 1.12]], LH = [[.38, 1.66, -1.25], [.70, 1.10, -.62], [.66, .52, -1.42], [.68, .13, -1.22]];
export class Dragon {
  static async load(scene, url, ground) { const g = (await new GLTFLoader().loadAsync(url)).scene; return new Dragon(scene, g, ground); }
  constructor(scene, g, ground, wild) {
    this.S = wild?.S || 1;
    this.g = new THREE.Group(); this.g.add(g); scene.add(this.g); this.bones = {}; g.traverse((o) => { if (o.isBone) { this.bones[o.name] = o; o.userData.p = o.position.clone(); } if (o.isSkinnedMesh) { o.frustumCulled = false; o.castShadow = o.receiveShadow = true; } });
    g.traverse((o) => { if (!o.isMesh || !o.geometry.attributes._rp && !o.geometry.attributes._uv) return; o.material = /Eyes/.test(o.name) ? eyeMaterial() : /Membrane/.test(o.name) ? membraneMaterial() : bodyMaterial(); (this.skins ??= []).push(o); }); this.dress(wild?.tint, this.S);
    const mir = (J) => J.map(([x, y, z]) => [-x, y, z]), nm = (p, s) => ['Upper', 'Lower', 'Meta', 'Foot'].map((k) => p + k + s);
    this.legs = [new Leg(this, nm('hind', 'L'), LH, [.25, 0, 1]), new Leg(this, nm('fore', 'L'), LF, [.35, 0, -1]), new Leg(this, nm('hind', 'R'), mir(LH), [-.25, 0, 1]), new Leg(this, nm('fore', 'R'), mir(LF), [-.35, 0, -1])];
    this.gait = new Gait(this.legs, (s) => s > 4.6 ? [0, .5, .5, 0] : [0, .25, .5, .75], ground, { stride: (s) => 1.9 + s * .42, duty: (s) => s > 4.6 ? .5 : .66, lift: (s) => .22 + Math.min(s, 7) * .035, max: 1.25, idle: .42, idleT: .5, toe: 1 }); this.ground = ground;
    // performance state
    Object.assign(this, { pos: new THREE.Vector3(), yaw: 0, pitch: 0, roll: 0, vel: new THREE.Vector3(), yawRate: 0, fly: 0, open: 0, amp: 0, phase: 0, tuck: 0, flare: 0, crouch: 0, look: new THREE.Vector2(), lookT: new THREE.Vector2(), t: 0, rate: 1, tail: Array.from({ length: 9 }, () => [0, 0]), jaw: 0, beat: 0, legW: 1, bodyY: 0, gp: 0, gr: 0, blink: 0, idle: 0, load: 0, fire: 0 });
    if (!wild) this.addGrip(); this.wing = { L: [0, 0, 0], R: [0, 0, 0] };
  }
  // another dragon's colours and build on the same body
  dress(tint, S = 1) { this.S = S; this.g.scale.setScalar(S); const t = (tint || SELF).map((c) => new THREE.Vector3(...c)); for (const o of this.skins) o.userData.tint = t; }
  // pommel: a bent-wood grip the courier holds, bound to the harness
  addGrip() { const c = new THREE.CatmullRomCurve3([[-.21, .62, 1.50], [-.20, .86, 1.52], [-.12, .97, 1.53], [.12, .97, 1.53], [.20, .84, 1.52], [.21, .60, 1.50]].map((p) => new THREE.Vector3(...p))), m = new THREE.Mesh(new THREE.TubeGeometry(c, 32, .026, 10), new THREE.MeshStandardNodeMaterial({ color: 0x2c160b, roughness: .55 })); m.castShadow = m.receiveShadow = true; this.bones.chest.add(m); }
  grips() { return [.09, -.09].map((x) => this.bones.chest.localToWorld(new THREE.Vector3(x, 1.02, 1.50))); }
  r(n, x, y = 0, z = 0) { const b = this.bones[n]; b && b.quaternion.setFromEuler(E.set(x, y, z, 'YXZ')); }
  place(x, z, yaw) { this.pos.set(x, this.ground(x, z) + 1.86 * this.S, z); this.yaw = yaw; this.bodyY = this.pos.y; this.sync(); this.gait.reset(this.g); }
  sync() { E.set(this.pitch + this.gp, this.yaw, this.roll + this.gr, 'YXZ'); this.g.quaternion.setFromEuler(E); const o = X.clone().set(0, -1.86 * this.S, 0).applyQuaternion(this.g.quaternion); this.g.position.copy(this.pos).add(o); this.g.updateMatrixWorld(true); }
  update(dt) {      // pos = body centre in world space, supplied by the controller
    this.t += dt; const t = this.t, f = this.fly, sp = this.vel.length(), gnd = f < .5, B = this.bones; this.beat = 0;
    // stance: body rides on its feet
    if (gnd && this.legW > .5) { const S = this.S, [hl, fl, hr, fr] = this.legs.map((l) => l.pos.y - l.end.y * S - l.lift), av = (hl + fl + hr + fr) / 4, k = Math.min(1, 7 * dt), bob = Math.sin(this.gait.phase * 4 * Math.PI) * .035 * Math.min(sp / 2, 1.4); this.bodyY += (av + 1.86 * S - this.bodyY) * k; this.pos.y = this.bodyY + bob - this.crouch * .62 * S - .03 * Math.sin(t * 1.35) * (1 - Math.min(sp, 1)); this.gp += (cl(Math.atan2((hl + hr - fl - fr) / 2, 2.4 * S), -.45, .45) + this.crouch * .05 - this.gp) * k; this.gr += (cl(Math.atan2((hl + fl - hr - fr) / 2, 1.34 * S), -.3, .3) - this.gr) * k; } else { this.gp = damp(this.gp, 0, 4, dt); this.gr = damp(this.gr, 0, 4, dt); }
    this.sync(); if (gnd && this.legW > .5) this.gait.update(dt, this.g, this.vel, this.yawRate);
    // --- wings
    const ph0 = this.phase; this.phase += dt * this.rate * 6.2832; if (Math.floor((this.phase - .5) / 6.2832) > Math.floor((ph0 - .5) / 6.2832) && this.amp > .25 && this.open > .6) this.beat = this.amp;
    const p = this.phase, A = this.amp, up = Math.max(0, -Math.sin(p)) * Math.min(A, 1), fold = 1 - this.open, tk = this.tuck, turn = cl(this.roll, -1, 1);
    for (const [s, m] of [['L', 1], ['R', -1]]) {
      const as = m * turn * .16 * f, sail = Math.sin(t * 1.7 + m) * .018 + Math.sin(t * 4.3 + m * 2) * .008, o = this.open, wf = Math.cos(p) * A, wf2 = Math.cos(p - .75) * A, wf3 = Math.cos(p - 1.35) * A, vel = Math.sin(p) * A, sw = up * .34 + tk * .62, fl = this.flare;
      const br = (1 - f) * (.5 + .5 * Math.sin(t * 1.35)) * .02;
      this.r('wingArm' + s, -fl * .42 - vel * .16 * o + fold * .10, m * (fold * .98 + sw * .62 + fl * -.12), m * (o * (.10 + wf * .60 + sail + as + fl * .22 - tk * .10) + fold * (.30 + br) + this.load * .1));
      this.r('wingFore' + s, -vel * .10, m * (-fold * 1.92 - sw * .98), m * (o * (-.05 + wf2 * .30) - fold * .20));
      this.r('wingHand' + s, -vel * .10 + fl * -.10, m * (fold * .92 + sw * .55), m * (o * (-.07 + wf3 * .27 + sail) - fold * .16));
      const c = [1.36, .84, .40, .02], sp_ = [-.10, -.05, 0, .06]; for (let k = 0; k < 4; k++) { const lag = Math.cos(p - 1.75 - k * .13) * A; this.r(`f${k + 1}a${s}`, 0, m * (fold * c[k] + sw * (.62 - k * .15) + fl * sp_[k]), m * (o * lag * .10 + fold * (.05 * k - .05))); const flex = o * (vel * .17 + .05 + this.load * .10 + fl * .10 + Math.sin(t * 5.1 + k * 1.3 + m) * .012 * Math.min(sp / 20, 1)); this.r(`f${k + 1}b${s}`, 0, m * fold * .05, m * flex); this.r(`f${k + 1}c${s}`, 0, m * fold * .06, m * flex * 1.25); }
    }
    // --- spine, neck, head
    this.look.x = damp(this.look.x, this.lookT.x, 3.2, dt); this.look.y = damp(this.look.y, this.lookT.y, 3.2, dt); const lx = this.look.x, ly = this.look.y, wv = Math.sin(p - .5) * A * f, idl = (1 - f) * (1 - Math.min(sp / 2, 1)), sway = Math.sin(this.gait.phase * 6.2832) * Math.min(sp / 3, 1) * (1 - f), brth = Math.sin(t * 1.35) * .018;
    B.root.position.copy(B.root.userData.p); B.root.position.y += -wv * .13;
    this.r('root', wv * .035, sway * .05, sway * .03); this.r('hips', -wv * .05 + this.crouch * .10, -sway * .09, 0); this.r('chest', -wv * .03 - brth * .5 - this.crouch * .06 * (1 - f), sway * .05, 0);
    const st = f * (1 - this.flare * .8), nk = [.10, .24, .22, .10, -.05]; for (let i = 0; i < 5; i++) this.r('neck' + (i + 1), st * nk[i] + wv * .045 * (i - 1.5) + ly * .16 + brth * (i - 2) * .5 + this.crouch * .10 * (i < 2 ? 1 : -1) + Math.sin(t * .7 + i * .5) * .014 * idl + tk * .05, lx * .19 + Math.sin(t * .43 + i * .55) * .02 * idl - sway * .02 * i, -this.roll * .05 * f);
    this.r('head', -this.fire * .16 - st * .42 + ly * .30 - wv * .07 - tk * .12, lx * .24, -this.roll * .22 * f + Math.sin(t * .31) * .05 * idl); this.jaw = damp(this.jaw, idl * Math.max(0, Math.sin(t * .37) - .93) * 3 + this.load * .25 + this.fire * 1.5, this.fire > .1 ? 22 : 5, dt); this.fire = damp(this.fire, 0, 5, dt); this.r('jaw', this.jaw * .5 + .01, 0, 0);
    // --- tail counterbalances: every joint chases the one before it
    const c0 = this.tail[0]; c0[0] = damp(c0[0], cl(this.yawRate, -1.6, 1.6) + lx * .25 * (1 - f), 6, dt); c0[1] = damp(c0[1], cl(this.pitch * -.55 + this.flare * .9, -.8, .8) * f + wv * .5, 5, dt); for (let i = 1; i < 9; i++) for (const k of [0, 1]) this.tail[i][k] = damp(this.tail[i][k], this.tail[i - 1][k], 9, dt);
    for (let i = 1; i <= 8; i++) { const u = i / 8, w = Math.sin(t * (.9 + f * 1.1) - i * .62); this.r('tail' + i, this.tail[i][1] * -.13 + f * (i < 3 ? .05 : -.045) + Math.sin(t * .8 - i * .5) * .018 + (1 - f) * (i > 4 ? -.05 : .012) , -this.tail[i][0] * .15 + w * (.028 + .065 * u) * (1 - .45 * f) + sway * .06 * Math.sin(i), this.roll * -.05 * f * u); }
    // --- legs: FK tuck in the air, IK on the ground
    const kick = this.flare; for (const s of ['L', 'R']) { const m = s === 'L' ? 1 : -1, dn = kick; this.r('hindUpper' + s, 1.02 * (1 - dn) + .10 * dn, m * .1, m * .06); this.r('hindLower' + s, .62 * (1 - dn) - .2 * dn, 0, 0); this.r('hindMeta' + s, .15 - .5 * dn); this.r('hindFoot' + s, .85 * (1 - dn) + .1); this.r('foreUpper' + s, .55 * (1 - dn) - .25 * dn, 0, m * .10); this.r('foreLower' + s, -1.25 * (1 - dn) + .1, 0, 0); this.r('foreMeta' + s, .9 * (1 - dn) + .1); this.r('foreFoot' + s, .7 * (1 - dn) + .1); }
    this.g.updateMatrixWorld(true); if (this.legW > .001) for (const l of this.legs) l.solve(l.pos, this.g, this.legW, l.swing ? .35 * Math.sin(l.t * Math.PI) : 0); this.g.updateMatrixWorld(true);
  }
  tip(s, o) { return this.bones['f1c' + s].localToWorld(o.set(s === 'L' ? 1.3 : -1.3, 0, -.4)); }
  mouth(o) { return this.bones.head.localToWorld(o.set(0, -.10, 1.45)); }
  saddle(o) { return this.bones.chest.localToWorld(o.set(0, .885, 1.06)); }
}
