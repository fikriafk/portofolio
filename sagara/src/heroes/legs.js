// World-locked foot planting + two-bone IK shared by both heroes. A planted foot never moves until it is lifted.
import * as THREE from 'three/webgpu';
const v = () => new THREE.Vector3(), qI = new THREE.Quaternion(), a = v(), b = v(), c = v(), d = v(), e = v(), pq = new THREE.Quaternion(), q1 = new THREE.Quaternion(), m = new THREE.Matrix4();
export const damp = (x, y, k, dt) => x + (y - x) * (1 - Math.exp(-k * dt));
export const clamp = (x, l, h) => Math.max(l, Math.min(h, x)), smooth = (x) => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
export class Leg {
  // rest joints in model space: [hip, knee, ankle, (foot)]; pole: preferred knee direction (model space)
  constructor(rig, names, J, pole) { this.b = names.map((n) => rig.bones[n]); this.J = J.map((p) => new THREE.Vector3(...p)); this.pole = new THREE.Vector3(...pole).normalize(); const k = this.J; this.l1 = k[0].distanceTo(k[1]); this.l2 = k[1].distanceTo(k[2]); this.d1 = k[1].clone().sub(k[0]).normalize(); this.d2 = k[2].clone().sub(k[1]).normalize(); this.meta = k[3] ? k[2].clone().sub(k[3]) : v(); this.dm = this.meta.clone().negate().normalize(); this.end = k[3] || k[2]; this.pos = v(); this.from = v(); this.to = v(); this.t = 1; this.swing = false; this.pitch = 0; this.n = new THREE.Vector3(0, 1, 0); this.ready = false; this.lift = 0; }
  // target (world), group = model root, w = IK weight against the current FK pose
  solve(target, group, w = 1, roll = 0) {
    if (w <= .001) return; const S = group.scale.x, l1 = this.l1 * S, l2 = this.l2 * S, [B0, B1, B2, B3] = this.b, par = B0.parent; par.updateWorldMatrix(true, false); a.setFromMatrixPosition(m.multiplyMatrices(par.matrixWorld, new THREE.Matrix4().makeTranslation(B0.position.x, B0.position.y, B0.position.z)));
    const gq = group.getWorldQuaternion(new THREE.Quaternion()), foot = c.copy(target); if (this.b.length > 3) foot.add(d.copy(this.meta).multiplyScalar(S).applyAxisAngle(e.set(1, 0, 0), roll).applyQuaternion(gq));
    const dir = b.copy(foot).sub(a); let L = dir.length(); const mx = (l1 + l2) * .998; if (L > mx) L = mx; dir.normalize(); const pl = d.copy(this.pole).applyQuaternion(gq); pl.addScaledVector(dir, -pl.dot(dir)).normalize();
    const cs = clamp((l1 * l1 + L * L - l2 * l2) / (2 * l1 * L), -1, 1), sn = Math.sqrt(1 - cs * cs), k1 = e.copy(dir).multiplyScalar(cs).addScaledVector(pl, sn).normalize(), knee = a.clone().addScaledVector(k1, l1), k2 = a.clone().addScaledVector(dir, L).sub(knee).normalize();
    const setW = (bone, rest, world, extra) => { const loc = world.clone().applyQuaternion(gq.clone().invert()); q1.setFromUnitVectors(rest, loc); if (extra) q1.multiply(extra); bone.parent.getWorldQuaternion(pq); const t = pq.invert().multiply(gq).multiply(q1); bone.quaternion.slerp(t, w); bone.updateWorldMatrix(false, false); };
    setW(B0, this.d1, k1); setW(B1, this.d2, k2); const up = this.n.clone().applyQuaternion(gq.clone().invert()), tilt = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), up), rr = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), roll);
    if (this.hand) return; if (B3) { setW(B2, this.dm, this.dm.clone().applyQuaternion(rr).applyQuaternion(gq)); B3.parent.getWorldQuaternion(pq); B3.quaternion.slerp(pq.clone().invert().multiply(gq).multiply(tilt).multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), roll * .6 + this.pitch)), w); } else { B2.parent.getWorldQuaternion(pq); B2.quaternion.slerp(pq.clone().invert().multiply(gq).multiply(tilt).multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), this.pitch)), w); }
  }
}
// Gait: phase-driven swings; stance feet stay where they landed.
export class Gait {
  constructor(legs, ph, ground, o) { Object.assign(this, { legs, ph, ground, o }); this.phase = 0; this.steps = []; }
  reset(group) { for (const l of this.legs) { l.ank = null; l.pitch = 0; l.pos.copy(l.end).applyMatrix4(group.matrixWorld); l.pos.y = this.ground(l.pos.x, l.pos.z, l.n) + l.end.y * group.scale.x; l.swing = false; l.t = 1; l.ready = true; } }
  update(dt, group, vel, yawRate) {
    const o = this.o, sp = Math.hypot(vel.x, vel.z), mv = sp > .12 || Math.abs(yawRate) > .25, stride = o.stride(sp), rate = mv ? Math.max(sp / stride, Math.abs(yawRate) * .55, .4) : 0, duty = o.duty(sp); this.phase = (this.phase + rate * dt) % 1; this.steps.length = 0;
    this.legs.forEach((l, i) => {
      if (!l.ready) this.reset(group); const p = (this.phase + this.ph(sp)[i]) % 1, home = a.copy(l.end).applyMatrix4(group.matrixWorld), sw = 1 - duty, inSw = mv && p < sw;
      const err = Math.hypot(home.x - l.pos.x, home.z - l.pos.z);
      if (!l.swing && (inSw && !l.done || err > o.max || (!mv && err > o.idle && !this.legs.some((k) => k.swing)))) { l.swing = true; l.t = 0; l.from.copy(l.pos); l.dur = mv && rate ? sw / rate : o.idleT; l.auto = !inSw; l.done = true; } if (!inSw) l.done = false;
      if (l.swing) {
        l.t = Math.min(1, l.t + dt / Math.max(l.dur, .08)); const ahead = mv ? (1 - l.t) * l.dur + duty / Math.max(rate, .01) * (o.lead || .5) : 0; l.to.copy(home).addScaledVector(vel, Math.min(ahead, .6)); if (yawRate) { const cx = group.position.x, cz = group.position.z, an = yawRate * Math.min(ahead, .5), x = l.to.x - cx, z = l.to.z - cz; l.to.x = cx + x * Math.cos(an) + z * Math.sin(an); l.to.z = cz + z * Math.cos(an) - x * Math.sin(an); }
        const g = this.ground(l.to.x, l.to.z, l.n) + l.end.y * group.scale.x, s = smooth(l.t), h = Math.sin(Math.PI * Math.pow(l.t, .8)) * o.lift(sp); l.pos.set(l.from.x + (l.to.x - l.from.x) * s, l.from.y + (g - l.from.y) * s + h, l.from.z + (l.to.z - l.from.z) * s); if (o.biped) l.pitch = o.swing(l.t, sp); else l.pitch = (l.t < .5 ? .75 * Math.sin(l.t * 2 * Math.PI) : -.32 * Math.sin((l.t - .5) * 2 * Math.PI)) * Math.min(1, sp / 2) * o.toe; l.lift = h; if (l.t >= 1) { l.swing = false; if (!o.biped) l.pitch = 0; l.lift = 0; this.steps.push(l); }
      } else if (o.biped) l.pitch = mv ? o.stance((p - sw) / duty, sp) : damp(l.pitch, 0, 12, dt); else l.pitch = mv && p > .82 ? (p - .82) / .18 * .42 * o.toe * Math.min(1, sp / 2) : damp(l.pitch, 0, 14, dt);
      if (o.biped) {      // roll over heel and ball: the ankle moves, the contact point does not
        const th = l.pitch, C = Math.cos(th), S = Math.sin(th), z = th > 0 ? -.13 : .055, y = l.end.y, f = b.set(0, 0, 1).transformDirection(group.matrixWorld); (l.ank ??= v()).copy(l.pos).addScaledVector(f, y * S + z * C - z); l.ank.y += y * C - z * S - y;
      }
    });
  }
}
