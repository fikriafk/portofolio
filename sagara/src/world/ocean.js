// Ocean: two tiling wave cascades summed on the GPU, camera-centred mesh, depth-tinted water, land reflections, surf and foam.
import * as THREE from 'three/webgpu';
import { Fn, uniformArray, uv, vec2, vec3, vec4, float, int, Loop, sin, cos, texture, positionWorld, positionLocal, cameraPosition, normalize, dot, max, min, mix, pow, exp, smoothstep, reflect, sqrt, abs, varying, varyingProperty, length, clamp, fract, normalWorld, step } from 'three/tsl';
import { U, T, wuv, sky, keyShadow, landShadow, texture3Dlod, cloudShadow } from '../env.js';
import { nrh, toView } from '../mat.js';
import { oceanMini } from '../mini.js';

const LS = [118, 17.3], RESN0 = 256;
function spectrum(L, n, lo, hi, seed) {
  let s = seed; const r = () => (s = (s * 16807) % 2147483647) / 2147483647, W = [], th = Math.atan2(.35, 1);
  for (let i = 0; i < n; i++) { const wl = lo * Math.pow(hi / lo, (i + r()) / n), a = th + (r() + r() + r() - 1.5) * 1.35, k = 2 * Math.PI / wl; let nx = Math.round(Math.cos(a) * k * L / (2 * Math.PI)), nz = Math.round(Math.sin(a) * k * L / (2 * Math.PI)); if (!nx && !nz) nx = 1; const kx = nx * 2 * Math.PI / L, kz = nz * 2 * Math.PI / L, K = Math.hypot(kx, kz), l = 2 * Math.PI / K; W.push([kx, kz, .0125 * Math.pow(l, .92) * Math.exp(-Math.pow(l / 62, 2)) * (14 / Math.sqrt(n * 6)), r() * 6.283, Math.sqrt(9.81 * K)]); } return W;
}
export class Ocean {
  // the same waves on the CPU: water level at a spot, found by walking back along the sideways push of the crests
  level(x, z, dep = 40) { const t = U.time.value, s = Math.min(1, Math.max(0, dep / 9)), at = (s * s * (3 - 2 * s) * .88 + .12) * U.waveAmp.value; let u = x, v = z, y = 0; for (let n = 0; n < 3; n++) { let dx = 0, dz = 0; y = 0; for (const c of this.casc) for (const w of c.W) { const a = w[0] * u + w[1] * v - w[4] * t + w[3], K = Math.hypot(w[0], w[1]), S = Math.sin(a) * w[2] / K; dx -= w[0] * S; dz -= w[1] * S; y += Math.cos(a) * w[2]; } u = x - dx * at; v = z - dz * at; } return y * at; }
  constructor(renderer, scene, q) { const RESN = q.ores || RESN0;
    this.r = renderer; this.q = q; this.casc = LS.map((L, i) => {
      const W = spectrum(L, q.waves, i ? .5 : 7, i ? 6.5 : L * .75, 77 + i * 991), A = uniformArray(W.map((w) => new THREE.Vector4(w[0], w[1], w[2], w[3]))), O = uniformArray(W.map((w) => new THREE.Vector4(w[4], 0, 0, 0)));
      const mk = (f) => { const rt = new THREE.RenderTarget(RESN, RESN, { type: THREE.HalfFloatType, depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter }); rt.texture.wrapS = rt.texture.wrapT = THREE.RepeatWrapping; rt.texture.anisotropy = 8; const m = new THREE.NodeMaterial(); m.fragmentNode = Fn(() => { const p = uv().mul(L), o = vec4(0).toVar(); Loop(W.length, ({ i: k }) => { const w = A.element(k), t = dot(w.xy, p).sub(O.element(k).x.mul(U.time)).add(w.w), S = sin(t), C = cos(t), K = length(w.xy); f(o, w, S, C, K); }); return o; })(); return { rt, quad: new THREE.QuadMesh(m) }; };
      return { L, W, d: mk((o, w, S, C, K) => o.addAssign(vec4(w.x.div(K).mul(S).negate(), C, w.y.div(K).mul(S).negate(), 0).mul(w.z))), n: mk((o, w, S, C, K) => o.addAssign(vec4(w.x.mul(S).negate(), w.y.mul(S).negate(), K.mul(C), 0).mul(w.z))) };
    });
    // camera-centred grid: dense near the eye, reaching the horizon
    const R = Math.round(150 * q.ocean), A = Math.round(220 * q.ocean), p = [], ix = []; for (let i = 0; i <= R; i++) { const f = i / R, r = i ? .6 * Math.pow(24000 / .6, Math.pow(f, .82)) : 0; for (let j = 0; j < A; j++) p.push(Math.cos(j / A * 6.28318) * r, 0, Math.sin(j / A * 6.28318) * r); } for (let i = 0; i < R; i++) for (let j = 0; j < A; j++) { const a = i * A + j, b = i * A + (j + 1) % A, c = a + A, d = b + A; ix.push(a, b, c, b, d, c); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(new Float32Array(p.length).map((_, i) => i % 3 === 1 ? 1 : 0), 3)); g.setIndex(ix);
    const m = this.mat = new THREE.MeshBasicNodeMaterial(); const [a, b] = this.casc;
    const vP = varyingProperty('vec3', 'vOc'), vH = varyingProperty('float', 'vOh');
    m.positionNode = Fn(() => {
      const w = positionLocal.add(vec3(U.camPos.x, 0, U.camPos.z)), q0 = w.xz, dist = length(positionLocal.xz), sh = texture(T.texH, wuv(q0), 0), inside = smoothstep(1020, 900, max(abs(q0.x), abs(q0.y))), dep = mix(40, sh.x.negate(), inside), sd = mix(120, sh.z, inside);
      const att = smoothstep(0, 9, dep).mul(.88).add(.12).mul(U.waveAmp), d0 = texture(a.d.rt.texture, q0.div(a.L), 0).xyz.mul(att).mul(smoothstep(4200, 900, dist)), d1 = texture(b.d.rt.texture, q0.div(b.L), 0).xyz.mul(att).mul(smoothstep(170, 40, dist));
      // surf: sets rolling toward the shore, steepening then collapsing
      const ph = sd.mul(.21).add(U.time.mul(.62)).add(texture3Dlod(vec3(q0.x.mul(.011), .2, q0.y.mul(.011))).b.mul(9)), cr = pow(sin(ph).mul(.5).add(.5), 3.5), env = smoothstep(1, 11, sd).mul(smoothstep(46, 16, sd));
      const y = d0.y.add(d1.y).add(cr.mul(env).mul(.85).mul(U.waveAmp)); vP.assign(vec3(q0.x, y, q0.y)); vH.assign(y);
      return w.add(vec3(d0.x.add(d1.x), y.sub(float(0).add(dist.mul(dist).div(2 * 6360e3))), d0.z.add(d1.z)));
    })();
    if (q.mini) m.colorNode = oceanMini(vP, a.n.rt.texture, b.n.rt.texture); else {
    const P = vP, dist = positionWorld.distance(cameraPosition);
    const N = Fn(() => {
      const q0 = P.xz, sh = texture(T.texH, wuv(q0), 0), inside = smoothstep(1020, 900, max(abs(q0.x), abs(q0.y))), dep = mix(40, sh.x.negate(), inside), sd = mix(120, sh.z, inside), att = smoothstep(0, 9, dep).mul(.82).add(.18).mul(U.waveAmp);
      const s0 = texture(a.n.rt.texture, q0.div(a.L)), s1 = texture(b.n.rt.texture, q0.div(b.L)), s2 = texture(b.n.rt.texture, vec2(q0.y, q0.x.negate()).div(b.L * .193).add(U.time.mul(.013))), s3 = texture(b.n.rt.texture, q0.mul(mat2r).div(b.L * 4.1));
      const s = s0.xy.mul(att).add(s1.xy.mul(att).mul(.62)).add(s2.xy.mul(.20).mul(smoothstep(140, 15, dist))).add(s3.xy.mul(.22)), ph = sd.mul(.21).add(U.time.mul(.62)).add(texture3Dlod(vec3(q0.x.mul(.011), .2, q0.y.mul(.011))).b.mul(9)), env = smoothstep(1, 11, sd).mul(smoothstep(46, 16, sd)), sl = cos(ph).mul(env).mul(.20).mul(pow(sin(ph).mul(.5).add(.5), 2.5)).mul(U.waveAmp);
      const e = 3 / 2048, gx = texture(T.texH, wuv(q0).add(vec2(e, 0)), 0).z.sub(texture(T.texH, wuv(q0).sub(vec2(e, 0)), 0).z), gz = texture(T.texH, wuv(q0).add(vec2(0, e)), 0).z.sub(texture(T.texH, wuv(q0).sub(vec2(0, e)), 0).z), gd = vec2(gx, gz).div(12);
      return vec4(normalize(vec3(s.x.add(sl.mul(gd.x)).negate(), 1, s.y.add(sl.mul(gd.y)).negate())), s0.z.add(s1.z.mul(.75)).mul(att));
    })().toVar();
    const colFn = Fn(() => {
      const q0 = P.xz, V = normalize(cameraPosition.sub(positionWorld)), n = normalize(mix(N.xyz, vec3(0, 1, 0), smoothstep(300, 5200, dist).mul(.55))), S = U.sunDir, sh = keyShadow(positionWorld).toVar();
      const tx = texture(T.texH, wuv(q0), 0), inside = smoothstep(1020, 900, max(abs(q0.x), abs(q0.y))), dep = max(mix(46, tx.x.negate().add(P.y.mul(.6)), inside), 0), sd = mix(120, tx.z, inside);
      const nv = max(dot(n, V), .02), F = float(.02).add(pow(nv.oneMinus(), 5).mul(.98)).mul(smoothstep(-.05, .12, dot(n, V)).mul(.35).add(.65)), rough = mix(.055, .20, smoothstep(20, 1800, dist)).add(U.storm.mul(.05));
      // reflection: sky, with the island silhouettes found by marching the height texture
      const R0 = reflect(V.negate(), n), R = normalize(vec3(R0.x, max(abs(R0.y), .015), R0.z)), refl = sky(R).toVar();
      if (q.refl) { const hit = float(0).toVar(), t = float(10).toVar(); Loop(q.refl, () => { const p = positionWorld.add(R.mul(t)); hit.assign(max(hit, smoothstep(0, 9, texture(T.texH, wuv(p.xz), 0).y.sub(p.y)).mul(smoothstep(1020, 960, max(abs(p.x), abs(p.z)))))); t.mulAssign(q.refl > 14 ? 1.24 : 1.5); }); refl.assign(mix(refl, sky(normalize(vec3(R.x, .5, R.z))).mul(vec3(.17, .21, .13)).add(U.sunCol.mul(vec3(.012, .012, .007))), hit.mul(.88))); }
      // body colour: seabed through absorbing water, plus scattering
      const kd = vec3(.52, .088, .115).mul(U.storm.mul(1.3).add(1)), path = dep.mul(float(1).add(float(.6).div(max(V.y, .25)))), Tw = exp(kd.mul(path).negate()), day = sky(vec3(.05, .99, .1)).mul(2.6).add(U.sunCol.mul(sh).mul(max(S.y, .05)).mul(1.1)).toVar();
      const refr = q0.add(n.xz.mul(min(dep, 4)).mul(.9)), caus = pow(texture(b.n.rt.texture, refr.div(7.1)).z.mul(.5).add(.55).clamp(0, 1), 3).mul(2.4).mul(exp(dep.mul(-.35))), reefN = texture3Dlod(vec3(refr.x.mul(.0125), .5, refr.y.mul(.0125))).b.mul(.62).add(texture3Dlod(vec3(refr.x.mul(.061), .2, refr.y.mul(.061))).r.mul(.38)), reef = smoothstep(.50, .74, reefN), bed = mix(vec3(.40, .355, .245), vec3(.075, .10, .058), reef.mul(smoothstep(1.5, 5, dep))).mul(caus.mul(sh).add(.75));
      const scat = vec3(.0022, .030, .046).mul(U.storm.mul(-.35).add(1)), body = bed.mul(Tw).add(scat.mul(Tw.oneMinus())).mul(day).toVar();
      const crest = max(P.y, 0), sss = pow(max(dot(V.negate(), normalize(vec3(S.x, S.y.mul(.3), S.z))), 0), 4).mul(crest).mul(.35).add(max(dot(n.xz, S.xz.negate()), 0).mul(crest).mul(.22)); body.addAssign(vec3(.02, .17, .14).mul(sss).mul(U.sunCol).mul(sh).mul(.42));
      // sun glitter
      const Hh = normalize(V.add(S)), nh = max(dot(n, Hh), 0), a2 = pow(rough, 4).max(1e-5), D = a2.div(pow(nh.mul(nh).mul(a2.sub(1)).add(1), 2).mul(3.1416)), spec = min(D.mul(.25).div(max(nv, .12)), 260).mul(float(.02).add(pow(max(dot(V, Hh), 0).oneMinus(), 5))).mul(max(dot(n, S), 0)).mul(smoothstep(0, .06, S.y));
      const c = mix(body, refl, F).add(U.sunCol.mul(spec).mul(sh)).toVar();
      // foam: whitecaps where the surface folds, surf sets, swash lace at the waterline
      const cell = nrh(11, q0.mul(.31).add(n.xz.mul(.12))).z, cell2 = nrh(11, q0.mul(.083).add(U.time.mul(.004))).z, lace = smoothstep(.62, .50, mix(cell, cell2, .45)), blot = texture3Dlod(vec3(q0.x.mul(.021), U.time.mul(.01), q0.y.mul(.021))).g;
      const ph = sd.mul(.21).add(U.time.mul(.62)).add(texture3Dlod(vec3(q0.x.mul(.011), .2, q0.y.mul(.011))).b.mul(9)), cr = pow(sin(ph.add(.35)).mul(.5).add(.5), 5), surf = cr.mul(smoothstep(0, 5, sd)).mul(smoothstep(34, 9, sd)).mul(smoothstep(.25, .6, blot.add(.12))), trail = pow(sin(ph.add(1.5)).mul(.5).add(.5), 1.5).mul(smoothstep(20, 3, sd)).mul(.34);
      const edge = smoothstep(.55, .03, dep).mul(.9), caps = smoothstep(.52, 1.0, N.w.mul(1.35)).mul(smoothstep(1600, 200, dist)).mul(smoothstep(.45, .65, blot)), fall = smoothstep(26, 6, length(q0.sub(vec2(-76, -128)))), f = clamp(surf.mul(.95).add(trail.mul(lace)).add(edge.mul(lace.mul(.6).add(.4))).add(caps.mul(lace.mul(.6).add(.4))).add(fall.mul(lace.mul(.5).add(.5))), 0, 1), foam = f.mul(smoothstep(.0, .55, f.add(lace.mul(.5)).sub(.22)));
      const lit = U.sunCol.mul(sh).mul(max(S.y.add(.12), .1)).mul(.55).add(sky(vec3(.1, .97, .1)).mul(1.7)); c.assign(mix(c, lit.mul(.80), foam.mul(.92)));
      return c;
    });
    m.colorNode = colFn(); m.normalNode = toView(N.xyz); }
    const o = this.mesh = new THREE.Mesh(g, m); o.frustumCulled = false; scene.add(o);
  }
  update() { const o = this.r.getRenderTarget(); for (const c of this.casc) for (const k of [c.d, c.n]) { this.r.setRenderTarget(k.rt); k.quad.render(this.r); } this.r.setRenderTarget(o); }
}
import { mat2 } from 'three/tsl'; const mat2r = mat2(.8, .6, -.6, .8);
