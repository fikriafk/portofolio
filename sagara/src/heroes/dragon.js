// SAGARA: rig, skin shading and procedural performance (idle, gait, take-off, flapping, glide, dive, flare).
import * as THREE from 'three/webgpu';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { attribute, positionWorld as P, normalWorld, normalView, vec2, vec3, vec4, float, mix, smoothstep, max, min, abs, sin, cos, dot, normalize, pow, cameraPosition, texture, fract, atan, length, varying, clamp, faceDirection, Fn } from 'three/tsl';
import { U, T, texture3Dlod, keyShadow, sky } from '../env.js';
import { L, lay, nrh, bumpRest } from '../mat.js';
import { Leg, Gait, damp, clamp as cl, smooth } from './legs.js';

const triRest = (l, p, s) => { const n = abs(p.xy).div(length(p.xy).add(1e-4)), w = smoothstep(.55, .83, n.x), qa = vec2(p.y, p.z.negate()).mul(s), qb = vec2(p.x, p.z.negate()).mul(s), a = nrh(l, qa), b = nrh(l, qb); return { c: mix(lay(l, qb), lay(l, qa), w).x, g: mix(vec3(b.x, 0, b.y.negate()), vec3(0, a.x, a.y.negate()), w), h: mix(b.z, a.z, w) }; };
function bodyMaterial() {
  const m = new THREE.MeshPhysicalNodeMaterial(), rp = attribute('_rp', 'vec4'), k = attribute('_mat', 'vec4'), id = k.x, ao = k.y, fade = k.z, dors = k.w, limb = rp.w, s = rp.z;
  const big = triRest(L.scale, rp.xyz, .62), fine = triRest(L.scale, rp.xyz, 1.7), sm = smoothstep(.35, .75, limb), h = mix(big.h, fine.h, sm), g = mix(big.g, fine.g, sm), c = mix(big.c, fine.c, sm), nz = texture3Dlod(rp.xyz.mul(.23)).b, nz2 = texture3Dlod(rp.xyz.mul(.9)).b;
  // deep teal over the back, burning down to copper along the tail, limbs and throat; pale ventral scutes
  const along = mix(smoothstep(8.6, 1.4, s), smoothstep(1.5, .2, rp.y).mul(.6), smoothstep(.4, .8, limb).mul(smoothstep(13, 11, s))), cop = clamp(along.add(nz.sub(.5).mul(.75)), 0, 1);
  const teal = mix(vec3(.0035, .024, .032), vec3(.012, .068, .074), nz2.mul(.75).add(c.mul(.25))), copper = mix(vec3(.070, .026, .011), vec3(.24, .105, .046), nz2.mul(.6).add(c.mul(.4))), belly = mix(vec3(.20, .165, .115), vec3(.26, .17, .10), cop);
  const scute = fract(s.mul(5.2)), sc = smoothstep(0, .10, scute).mul(smoothstep(1, .93, scute)), vent = smoothstep(.36, .12, dors.add(nz.sub(.5).mul(.10))).mul(limb.oneMinus());
  const stripe = smoothstep(.55, .75, sin(s.mul(4.4).add(nz.mul(5))).mul(.5).add(.5)).mul(smoothstep(.55, .85, dors)).mul(.55), skin = mix(mix(mix(teal, copper, cop), vec3(.003, .018, .026), stripe), belly.mul(sc.mul(.5).add(.5)), vent).mul(mix(.55, 1.2, h)).mul(mix(.75, 1, fade));
  const isHorn = id.greaterThan(.5).and(id.lessThan(1.5)), isTooth = id.greaterThan(1.5).and(id.lessThan(2.5)), isLea = id.greaterThan(2.5), tip = limb;
  const horn = mix(mix(vec3(.095, .055, .040), vec3(.50, .24, .15), smoothstep(.0, .75, tip)), vec3(.78, .60, .46), smoothstep(.6, 1, tip)).mul(mix(.7, 1.1, nz2)), lq = rp.xy.mul(1.6), lea = mix(vec3(.045, .020, .010), vec3(.10, .048, .024), texture3Dlod(rp.xyz.mul(2.1)).b).mul(.8);
  const wet = smoothstep(5, 1.0, P.y).mul(.25).add(U.storm.mul(.6));
  m.colorNode = isHorn.select(horn, isTooth.select(vec3(.62, .55, .42), isLea.select(lea, skin))).mul(mix(1, .8, wet)); m.aoNode = ao; 
  m.roughnessNode = isHorn.select(float(.42), isTooth.select(float(.25), isLea.select(mix(.52, .75, nz2), mix(mix(.62, .33, h), .62, vent).sub(wet.mul(.18)).add(nz2.sub(.5).mul(.16)))));
  m.clearcoatNode = isHorn.or(isTooth).or(isLea).select(float(.15), mix(.30, .08, vent).mul(h)); m.clearcoatRoughnessNode = float(.34); m.metalnessNode = isLea.or(isHorn).or(isTooth).select(float(0), cop.mul(.28).mul(vent.oneMinus()));
  const lg = nrh(L.skin, rp.zy.mul(2.2)); m.normalNode = bumpRest(normalView, rp.xyz, isLea.select(vec3(0, lg.y, lg.x).mul(.35), isHorn.or(isTooth).select(vec3(0), mix(g, vec3(0, 0, smoothstep(.12, 0, scute).sub(smoothstep(.88, 1, scute)).mul(-.8)), vent))), fade.mul(1.35));
  // soft forward scatter in thin, shadowed skin
  const V = normalize(cameraPosition.sub(P)), wrap = smoothstep(-.5, .35, dot(normalWorld, U.sunDir)).sub(smoothstep(0, .5, dot(normalWorld, U.sunDir))); m.emissiveNode = isHorn.or(isLea).select(vec3(0), skin.mul(vec3(1.5, .85, .6)).mul(max(wrap, 0)).mul(U.sunCol).mul(keyShadow(P)).mul(.10).mul(ao)); return m;
}
function membraneMaterial() {
  const m = new THREE.MeshPhysicalNodeMaterial({ side: THREE.DoubleSide }), q = attribute('_uv', 'vec4'), v = q.y, sail = smoothstep(19, 19.5, q.x), wp = vec2(q.x.mul(1.35), v.mul(2.0)), n0 = texture3Dlod(vec3(wp, .13)).b, w = vec3(wp.add(n0.mul(.35)), .4);
  const line = (n, t) => smoothstep(t, 0, abs(n.sub(.5))), v1 = line(texture3Dlod(vec3(q.x.mul(.75).add(n0.mul(.12)), v.mul(.42), .2)).b, .035), v2 = line(texture3Dlod(w.mul(vec3(1.1, .8, 1)).add(.31)).r, .040), v3 = line(texture3Dlod(w.mul(vec3(3.1, 2.4, 1)).add(.7)).r, .055), vein = clamp(v1.add(v2.mul(.75)).add(v3.mul(.38)), 0, 1).mul(sail.oneMinus()).add(smoothstep(.82, 1, abs(sin(q.x.mul(3.1416 * 4)))).mul(.35).mul(sail));
  const edge = smoothstep(.86, 1.0, v), root = smoothstep(.45, 0, v), base = mix(mix(vec3(.018, .10, .105), vec3(.25, .085, .032), smoothstep(.15, 1, v).mul(.85)), vec3(.30, .11, .04), sail.mul(.8)).mul(mix(.75, 1.15, n0)), col = mix(base, base.mul(vec3(.42, .22, .20)), vein.mul(.85)).mul(mix(1, .55, edge));
  m.colorNode = col; m.roughnessNode = mix(.50, .38, vein); m.clearcoatNode = float(.12); m.clearcoatRoughnessNode = float(.4);
  const S = U.sunDir, N = normalWorld, V = normalize(cameraPosition.sub(P)), back = max(dot(N, S).negate(), 0), fwd = pow(max(dot(V.negate(), S), 0), 4), thin = mix(1, .16, vein).mul(mix(.55, 1, smoothstep(0, .5, v))).mul(mix(1, .6, edge)), glow = mix(vec3(.95, .30, .10), vec3(.55, .42, .18), root.mul(.6));
  m.emissiveNode = glow.mul(thin).mul(back.mul(.30).add(fwd.mul(back.add(.12)).mul(.85))).mul(U.sunCol).mul(keyShadow(P)).mul(.36).add(sky(vec3(0, 1, 0)).mul(base).mul(.35));
  m.normalNode = bumpRest(normalView, vec3(q.x.mul(1.2), v.mul(3.6), 0), vec3(vein.dFdx().mul(0), texture3Dlod(vec3(q.x.mul(2.2), v.mul(.9), .6)).b.sub(.5).mul(.9), 0), float(.5)); return m;
}
function eyeMaterial() { const m = new THREE.MeshPhysicalNodeMaterial(), d = attribute('_uv', 'vec3'), r = length(d.xy), a = atan(d.y, d.x), slit = smoothstep(.10, .17, abs(d.x).add(abs(d.y).mul(.10))), iris = smoothstep(.80, .70, r), f = texture3Dlod(vec3(a.mul(.9), r.mul(.6), .2)).r, c = mix(vec3(.80, .30, .02), vec3(1.0, .62, .10), smoothstep(.2, .7, f)).mul(mix(1.2, .5, smoothstep(.3, .8, r))); m.colorNode = mix(vec3(.02, .015, .01), c.mul(slit), iris); m.emissiveNode = c.mul(slit).mul(iris).mul(sky(vec3(0, 1, 0))).mul(.55); m.roughnessNode = float(.12); m.clearcoatNode = float(1); m.clearcoatRoughnessNode = float(.04); return m; }

const X = new THREE.Vector3(1, 0, 0), E = new THREE.Euler(), Qt = new THREE.Quaternion();
export const LF = [[.40, 1.72, 1.25], [.66, 1.16, .72], [.64, .50, 1.06], [.66, .13, 1.12]], LH = [[.38, 1.66, -1.25], [.70, 1.10, -.62], [.66, .52, -1.42], [.68, .13, -1.22]];
export class Dragon {
  static async load(scene, url, ground) { const g = (await new GLTFLoader().loadAsync(url)).scene; return new Dragon(scene, g, ground); }
  constructor(scene, g, ground) {
    this.g = new THREE.Group(); this.g.add(g); scene.add(this.g); this.bones = {}; g.traverse((o) => { if (o.isBone) { this.bones[o.name] = o; o.userData.p = o.position.clone(); } if (o.isSkinnedMesh) { o.frustumCulled = false; o.castShadow = o.receiveShadow = true; } });
    g.traverse((o) => { if (!o.isMesh || !o.geometry.attributes._rp && !o.geometry.attributes._uv) return; o.material = /Eyes/.test(o.name) ? eyeMaterial() : /Membrane/.test(o.name) ? membraneMaterial() : bodyMaterial(); });
    const mir = (J) => J.map(([x, y, z]) => [-x, y, z]), nm = (p, s) => ['Upper', 'Lower', 'Meta', 'Foot'].map((k) => p + k + s);
    this.legs = [new Leg(this, nm('hind', 'L'), LH, [.25, 0, 1]), new Leg(this, nm('fore', 'L'), LF, [.35, 0, -1]), new Leg(this, nm('hind', 'R'), mir(LH), [-.25, 0, 1]), new Leg(this, nm('fore', 'R'), mir(LF), [-.35, 0, -1])];
    this.gait = new Gait(this.legs, (s) => s > 4.6 ? [0, .5, .5, 0] : [0, .25, .5, .75], ground, { stride: (s) => 1.9 + s * .42, duty: (s) => s > 4.6 ? .5 : .66, lift: (s) => .22 + Math.min(s, 7) * .035, max: 1.25, idle: .42, idleT: .5, toe: 1 }); this.ground = ground;
    // performance state
    Object.assign(this, { pos: new THREE.Vector3(), yaw: 0, pitch: 0, roll: 0, vel: new THREE.Vector3(), yawRate: 0, fly: 0, open: 0, amp: 0, phase: 0, tuck: 0, flare: 0, crouch: 0, look: new THREE.Vector2(), lookT: new THREE.Vector2(), t: 0, rate: 1, tail: Array.from({ length: 9 }, () => [0, 0]), jaw: 0, beat: 0, legW: 1, bodyY: 0, gp: 0, gr: 0, blink: 0, idle: 0, load: 0 });
    this.addGrip(); this.wing = { L: [0, 0, 0], R: [0, 0, 0] };
  }
  // pommel: a bent-wood grip the courier holds, bound to the harness
  addGrip() { const c = new THREE.CatmullRomCurve3([[-.21, .60, 1.50], [-.20, .84, 1.52], [-.12, .97, 1.53], [.12, .97, 1.53], [.20, .84, 1.52], [.21, .60, 1.50]].map((p) => new THREE.Vector3(...p))), m = new THREE.Mesh(new THREE.TubeGeometry(c, 32, .026, 10), new THREE.MeshStandardNodeMaterial({ color: 0x2c160b, roughness: .55 })); m.castShadow = m.receiveShadow = true; this.bones.chest.add(m); }
  grips() { return [.09, -.09].map((x) => this.bones.chest.localToWorld(new THREE.Vector3(x, 1.02, 1.50))); }
  r(n, x, y = 0, z = 0) { const b = this.bones[n]; b && b.quaternion.setFromEuler(E.set(x, y, z, 'YXZ')); }
  place(x, z, yaw) { this.pos.set(x, this.ground(x, z) + 1.86, z); this.yaw = yaw; this.bodyY = this.pos.y; this.sync(); this.gait.reset(this.g); }
  sync() { E.set(this.pitch + this.gp, this.yaw, this.roll + this.gr, 'YXZ'); this.g.quaternion.setFromEuler(E); const o = X.clone().set(0, -1.86, 0).applyQuaternion(this.g.quaternion); this.g.position.copy(this.pos).add(o); this.g.updateMatrixWorld(true); }
  update(dt) {      // pos = body centre in world space, supplied by the controller
    this.t += dt; const t = this.t, f = this.fly, sp = this.vel.length(), gnd = f < .5, B = this.bones; this.beat = 0;
    // stance: body rides on its feet
    if (gnd && this.legW > .5) { const [hl, fl, hr, fr] = this.legs.map((l) => l.pos.y - l.end.y - l.lift), av = (hl + fl + hr + fr) / 4, k = Math.min(1, 7 * dt), bob = Math.sin(this.gait.phase * 4 * Math.PI) * .035 * Math.min(sp / 2, 1.4); this.bodyY += (av + 1.86 - this.bodyY) * k; this.pos.y = this.bodyY + bob - this.crouch * .62 - .03 * Math.sin(t * 1.35) * (1 - Math.min(sp, 1)); this.gp += (cl(Math.atan2((hl + hr - fl - fr) / 2, 2.4), -.45, .45) + this.crouch * .05 - this.gp) * k; this.gr += (cl(Math.atan2((hl + fl - hr - fr) / 2, 1.34), -.3, .3) - this.gr) * k; } else { this.gp = damp(this.gp, 0, 4, dt); this.gr = damp(this.gr, 0, 4, dt); }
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
    this.r('head', -st * .42 + ly * .30 - wv * .07 - tk * .12, lx * .24, -this.roll * .22 * f + Math.sin(t * .31) * .05 * idl); this.jaw = damp(this.jaw, idl * Math.max(0, Math.sin(t * .37) - .93) * 3 + this.load * .25, 5, dt); this.r('jaw', this.jaw * .5 + .01, 0, 0);
    // --- tail counterbalances: every joint chases the one before it
    const c0 = this.tail[0]; c0[0] = damp(c0[0], cl(this.yawRate, -1.6, 1.6) + lx * .25 * (1 - f), 6, dt); c0[1] = damp(c0[1], cl(this.pitch * -.55 + this.flare * .9, -.8, .8) * f + wv * .5, 5, dt); for (let i = 1; i < 9; i++) for (const k of [0, 1]) this.tail[i][k] = damp(this.tail[i][k], this.tail[i - 1][k], 9, dt);
    for (let i = 1; i <= 8; i++) { const u = i / 8, w = Math.sin(t * (.9 + f * 1.1) - i * .62); this.r('tail' + i, this.tail[i][1] * -.13 + f * (i < 3 ? .05 : -.045) + Math.sin(t * .8 - i * .5) * .018 + (1 - f) * (i > 4 ? -.05 : .012) , -this.tail[i][0] * .15 + w * (.028 + .065 * u) * (1 - .45 * f) + sway * .06 * Math.sin(i), this.roll * -.05 * f * u); }
    // --- legs: FK tuck in the air, IK on the ground
    const kick = this.flare; for (const s of ['L', 'R']) { const m = s === 'L' ? 1 : -1, dn = kick; this.r('hindUpper' + s, 1.02 * (1 - dn) + .10 * dn, m * .1, m * .06); this.r('hindLower' + s, .62 * (1 - dn) - .2 * dn, 0, 0); this.r('hindMeta' + s, .15 - .5 * dn); this.r('hindFoot' + s, .85 * (1 - dn) + .1); this.r('foreUpper' + s, .55 * (1 - dn) - .25 * dn, 0, m * .10); this.r('foreLower' + s, -1.25 * (1 - dn) + .1, 0, 0); this.r('foreMeta' + s, .9 * (1 - dn) + .1); this.r('foreFoot' + s, .7 * (1 - dn) + .1); }
    this.g.updateMatrixWorld(true); if (this.legW > .001) for (const l of this.legs) l.solve(l.pos, this.g, this.legW, l.swing ? .35 * Math.sin(l.t * Math.PI) : 0); this.g.updateMatrixWorld(true);
  }
  tip(s, o) { return this.bones['f1c' + s].localToWorld(o.set(s === 'L' ? 1.3 : -1.3, 0, -.4)); }
  saddle(o) { return this.bones.chest.localToWorld(o.set(0, .845, 1.06)); }
}
