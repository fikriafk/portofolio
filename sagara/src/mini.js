// "Fast" path for laptops with integrated graphics. One forward pass straight to the canvas: no lights, no shadow cascades, no
// post chain. Terrain light, seabed colour and the cloudy sky are baked on the GPU once per time of day and then only looked up.
import * as THREE from 'three/webgpu';
import { Fn, uniform, uv, vec2, vec3, vec4, float, texture, varying, positionWorld as P, positionLocal, normalWorld, cameraPosition, cameraWorldMatrix, normalize, dot, max, min, mix, exp, pow, sqrt, abs, sin, cos, atan, smoothstep, clamp, reflect, length, output, renderOutput, luminance, faceDirection, int, If, Loop, screenUV } from 'three/tsl';
import { U, T, N, WORLD, wuv, sky, landShadow, cloudShadow, texture3Dlod } from './env.js';
import { L, nrh } from './mat.js';
import { volumetrics, stars } from './world/clouds.js';

const PI = Math.PI, EXP = uniform(1), RANGE = 6;
// built on first use: the sky texture does not exist yet when this module loads
const once = (f) => { let v; return () => (v ??= f()); };
const zenF = once(() => varying(sky(vec3(.1, .97, .1))));
const hzn = (y) => sky(normalize(vec3(U.sunDir.x, y, U.sunDir.z))).add(sky(normalize(vec3(U.sunDir.x.negate(), y, U.sunDir.z.negate())))).mul(smoothstep(.45, .12, U.sunDir.y).mul(.5).add(.5)), hzF = once(() => varying(hzn(.4)));
export const amb = (n, z = zenF(), h = hzF()) => h.mul(abs(n.y).oneMinus().mul(.38).add(.10)).add(z.mul(vec3(1.10, 1.0, .86)).mul(n.y.mul(.42).add(.98))).add(U.sunCol.mul(max(U.sunDir.y, .05)).mul(vec3(.030, .027, .018)).mul(n.y.mul(-.5).add(.5)));
const look = (c) => { let o = renderOutput(vec4(c.mul(EXP), 1), THREE.AgXToneMapping, THREE.SRGBColorSpace).rgb; const l = luminance(o), nk = U.night.mul(smoothstep(.12, .02, o.r.sub(o.b))); o = mix(vec3(l), o, mix(1.16, .62, nk)); o = mix(o, vec3(l).mul(vec3(.80, .98, 1.28)), nk.mul(.42)); return mix(o, o.mul(o).mul(float(3).sub(o.mul(2))), .55); };
const enc = (c) => sqrt(clamp(c.mul(EXP).div(RANGE), 0, 1)), dec = (c) => c.mul(c).mul(RANGE).div(EXP);
// aerial perspective, evaluated per vertex
const seg = P.sub(U.camPos), segL = length(seg), fTr = varying(exp(vec3(5.8e-6, 13.5e-6, 33.1e-6).mul(2).add(vec3(2.4e-5).mul(U.haze)).add(vec3(1.6e-4).mul(U.storm)).add(vec3(5.5e-5).mul(U.mist)).mul(segL).negate())), fInF = once(() => varying(sky(normalize(vec3(seg.x, max(seg.y, segL.mul(.012)), seg.z))).mul(.92).add(U.sunCol.mul(vec3(1, .86, .62)).mul(pow(max(dot(seg.div(max(segL, .01)), U.sunDir), 0), 6)).mul(U.mist.mul(.05).add(.02)))));
const finishF = once(() => vec4(look(output.rgb.mul(fTr).add(fInF().mul(fTr.oneMinus()))), output.a));

// --- hero silhouette seen from the sun, projected on whatever lies behind
const SIL = 26, sil = { c: uniform(new THREE.Vector3()), x: uniform(new THREE.Vector3(1, 0, 0)), y: uniform(new THREE.Vector3(0, 1, 0)) };
const silRT = new THREE.RenderTarget(512, 512, { depthBuffer: true }); silRT.texture.minFilter = silRT.texture.magFilter = THREE.LinearFilter;
const heroShadow = (p) => { const r = p.sub(sil.c), q = vec2(dot(r, sil.x), dot(r, sil.y).negate()).div(SIL).add(.5), e = 1.3 / 512, a = texture(silRT.texture, q.add(vec2(e, e * .5)), 0).r.add(texture(silRT.texture, q.sub(vec2(e, e * .5)), 0).r).mul(.5), inb = smoothstep(.5, .46, max(abs(q.x.sub(.5)), abs(q.y.sub(.5)))), d = dot(r, U.sunDir).negate(); return float(1).sub(a.mul(inb).mul(smoothstep(-1.2, .2, d)).mul(mix(.80, .30, smoothstep(12, 110, d)))); };

// Turns a lit material into an unlit one that carries the same surface, one sun term and a sky ambient.
export function cheap(m) {
  const o = new THREE.MeshBasicNodeMaterial({ side: m.side }); const dbl = m.side === THREE.DoubleSide, n = (m.normalNode ? normalize(cameraWorldMatrix.mul(vec4(m.normalNode, 0)).xyz) : normalize(normalWorld)).toVar(), V = normalize(cameraPosition.sub(P)), r = m.roughnessNode || float(.8), ao = m.aoNode || float(1), sh = varying(landShadow(P)).mul(m.userData.hero ? heroShadow(P) : 1), nl = max(dot(n, U.sunDir), 0), H = normalize(V.add(U.sunDir)), gl = r.oneMinus();
  const sp = pow(max(dot(n, H), 0), mix(8, 90, gl)).mul(gl.mul(gl)).mul(nl), rim = pow(max(dot(n, V), 0).oneMinus(), 4).mul(gl).mul(.35);
  let c = (m.colorNode || vec3(m.color.r, m.color.g, m.color.b)).mul(U.sunCol.mul(nl).mul(sh).mul(1 / PI).add(amb(n).mul(ao))).add(U.sunCol.mul(sp).mul(sh).mul(.16)).add(zenF().mul(rim).mul(ao)); c = c.add((m.colorNode || vec3(.3)).mul(U.blastCol).mul(varying(U.blast.w.div(P.distance(U.blast.xyz).div(9).pow(2.7).add(1)))).mul(U.glow)); if (m.emissiveNode) c = c.add(m.emissiveNode); o.colorNode = c; return o;
}
export function finishAll(scene) { const finish = finishF(); scene.traverse((o) => { const m = o.material; if (!m || m.userData.mini) return; if (m.isMeshStandardNodeMaterial) { o.material = m.userData.cheap ??= Object.assign(cheap(m), { outputNode: finish }); o.material.userData.mini = 1; } else { m.outputNode = finish; m.userData.mini = 1; }  o.castShadow = o.receiveShadow = false; }); }

// --- baked world maps
const target = (w, h, mip, o = {}) => { const r = new THREE.RenderTarget(w, h, { depthBuffer: false, generateMipmaps: mip, minFilter: mip ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter, magFilter: THREE.LinearFilter, ...o }); r.texture.anisotropy = mip ? 4 : 1; return r; };
const litRT = target(2048, 2048, true), seaRT = target(1024, 1024, false), panRT = target(3072, 640, false, { wrapS: THREE.RepeatWrapping });
let treeTex;
export function bakeTrees(trees) {
  const S = 1024, d = new Uint8Array(S * S), k = S / WORLD; for (const l of trees.values()) for (const t of l) { const R = (t.k ? 2.6 : 5.0) * t.s * k, v = t.k ? 130 : 235, X = (t.x + 1024) * k, Z = (t.z + 1024) * k; for (let j = Math.max(0, Math.floor(Z - R - 1)); j <= Math.min(S - 1, Z + R + 1); j++) for (let i = Math.max(0, Math.floor(X - R - 1)); i <= Math.min(S - 1, X + R + 1); i++) { const a = Math.min(1, Math.max(0, R + .6 - Math.hypot(i + .5 - X, j + .5 - Z))) * v, q = j * S + i; if (a > d[q]) d[q] = a; } }
  treeTex = new THREE.DataTexture(d, S, S, THREE.RedFormat); treeTex.magFilter = treeTex.minFilter = THREE.LinearFilter; treeTex.unpackAlignment = 1; treeTex.needsUpdate = true;
}
const kd = vec3(.52, .088, .115).mul(U.storm.mul(1.3).add(1));
export function makeBakes(renderer, terrain, q = {}) { if (q.pan) panRT.setSize(...q.pan); const slices = q.slices || 1;       // terrain(P) -> { col, n, ao, steep }
  const quad = (f) => { const m = new THREE.NodeMaterial(); m.fragmentNode = f; return new THREE.QuadMesh(m); };
  const wp = uv().sub(.5).mul(WORLD), S = U.sunDir, sky0 = sky(vec3(.1, .97, .1));
  const lit = quad(Fn(() => {
    const p = vec3(wp.x, texture(T.texH, wuv(wp), 0).x, wp.y).toVar(), t = terrain(p), n = t.n, tr = (o) => texture(treeTex, wuv(o), 0).r, tree = tr(p.xz.add(S.xz.div(max(S.y, .25)).mul(9))), sh = landShadow(p).mul(tree.mul(.72).oneMinus()).mul(cloudShadow(p).mul(.6).add(.4)), ao = mix(.42, 1.1, t.ao).mul(tr(p.xz).mul(.42).oneMinus());
    return vec4(enc(t.col.mul(U.sunCol.mul(max(dot(n, S), 0)).mul(sh).mul(1 / PI).add(amb(n, sky0, hzn(.4)).mul(ao)))), t.steep);
  })());
  const sea = quad(Fn(() => {
    const dep = max(texture(T.texH, wuv(wp), 0).x.negate(), 0), sh = landShadow(vec3(wp.x, 0, wp.y)).mul(cloudShadow(vec3(wp.x, 0, wp.y)).mul(.6).add(.4)), Tw = exp(kd.mul(dep.mul(1.75)).negate()), day = sky(vec3(.05, .99, .1)).mul(2.6).add(U.sunCol.mul(sh).mul(max(S.y, .05)).mul(1.1));
    const reefN = texture3Dlod(vec3(wp.x.mul(.0125), .5, wp.y.mul(.0125))).b.mul(.62).add(texture3Dlod(vec3(wp.x.mul(.061), .2, wp.y.mul(.061))).r.mul(.38)), bed = mix(vec3(.40, .355, .245), vec3(.075, .10, .058), smoothstep(.50, .74, reefN).mul(smoothstep(1.5, 5, dep))).mul(sh.mul(.35).add(.75)), scat = vec3(.0022, .030, .046).mul(U.storm.mul(-.35).add(1));
    return vec4(enc(bed.mul(Tw).add(scat.mul(Tw.oneMinus())).mul(day)), sh);
  })());
  const pan = quad(Fn(() => { const a = uv().x.mul(2 * PI).sub(PI), sy = uv().y, y = sy.mul(sy).mul(1.03).sub(.03), c = sqrt(max(float(1).sub(y.mul(y)), 0)), d = vec3(cos(a).mul(c), y, sin(a).mul(c)), v = volumetrics(d, float(40000), { cloudSteps: q.steps || 64, cloudLight: q.steps ? 2 : 3, mistSteps: 4 }); return vec4(look(min(sky(d).add(stars(d)).mul(v.a).add(v.rgb), vec3(float(60).div(EXP)))), 1); })());
  const cp = new THREE.Vector3();
  return (tod) => { EXP.value = tod.exp; cp.copy(U.camPos.value); U.camPos.value.set(0, 40, 0); const o = renderer.getRenderTarget(); const ac = renderer.autoClear; for (const [r, q] of [[litRT, lit], [seaRT, sea], [panRT, pan]]) { renderer.setRenderTarget(r); if (slices > 1) { renderer.autoClear = false; r.scissorTest = true; const w = Math.ceil(r.width / slices); for (let i = 0; i < slices; i++) { r.scissor.set(i * w, 0, Math.min(w, r.width - i * w), r.height); q.render(renderer); } r.scissorTest = false; renderer.autoClear = ac; } else q.render(renderer); } renderer.setRenderTarget(o); U.camPos.value.copy(cp); };
}
export function makeDome(scene) {
  const m = new THREE.MeshBasicNodeMaterial({ side: THREE.BackSide, depthWrite: false }), d = normalize(positionLocal), q = vec2(atan(d.z, d.x).add(PI).div(2 * PI), sqrt(clamp(d.y.add(.03).div(1.03), 0, 1)).oneMinus());
  m.positionNode = positionLocal; m.colorNode = vec3(0); m.outputNode = vec4(texture(panRT.texture, vec2(q.x, q.y.oneMinus()), 0).rgb, 1); m.userData.mini = 1; const o = new THREE.Mesh(new THREE.SphereGeometry(26000, 32, 20), m); o.frustumCulled = false; o.renderOrder = 5; scene.add(o); return o;
}
export function terrainMini() {
  const m = new THREE.MeshBasicNodeMaterial(), nn = varying(texture(T.texN, wuv(P.xz), 0).xy.mul(255 / 127).sub(128 / 127)), dist = P.distance(cameraPosition);
  m.colorNode = Fn(() => {
    const t = texture(litRT.texture, wuv(P.xz)), w = smoothstep(.35, .65, abs(nn.x).div(abs(nn.x).add(abs(nn.y)).add(1e-4))), st = t.a, gr = smoothstep(.0, .06, t.g.sub(t.r)), a0 = nrh(L.sand, P.xz.mul(.27)), a1 = nrh(gr.greaterThan(.5).select(int(L.moss), int(L.sand)), P.xz.mul(1.35)), nk = smoothstep(30, 5, dist), a = vec3(a0.xy.mul(.6).add(a1.xy.mul(nk.mul(1.1))), mix(a0.z.mul(.5).add(.28), a1.z.mul(1.15).sub(.04), nk.mul(.8))), b = nrh(L.basalt, P.zy.mul(vec2(.115, -.115))), c = nrh(L.basalt, P.xy.mul(vec2(.115, -.115)));
    const s = mix(c, b, w), h = mix(a.z.mul(.85).add(.58), s.z.mul(1.15).add(.38), st), g = mix(dot(a.xy, U.sunDir.xz).mul(.30), s.y.mul(.42), st), f = mix(1, .55, smoothstep(40, 700, dist));
    return dec(t.rgb).mul(mix(float(1), max(h.sub(g), .25), f)).mul(heroShadow(P));
  })(); return m;
}
// flora is shaded per vertex: the pixel stage only outputs a colour
export const leafLight = (c, n, wp, ao, k = 1) => { const z = sky(vec3(.1, .97, .1)), sh = landShadow(wp), V = normalize(wp.sub(U.camPos)), back = pow(max(dot(V, U.sunDir), 0), 3).mul(.85).add(.16); return c.mul(U.sunCol.mul(max(dot(n, U.sunDir).mul(.84).add(.16), 0)).mul(sh).mul(1 / PI).mul(ao.mul(.6).add(.4)).add(amb(n, z, hzn(.4)).mul(ao.mul(ao)).mul(.62))).add(c.mul(vec3(1.2, 1.2, .5)).mul(U.sunCol).mul(back).mul(ao).mul(sh).mul(.15 * k)); };

export function oceanMini(P0, a, b) {      // P0: undisplaced position with height, a/b: wave cascades
  const dist = P.distance(cameraPosition), ph = varying(texture3Dlod(vec3(P0.x.mul(.011), .2, P0.z.mul(.011))).b.mul(9)), blot = varying(texture3Dlod(vec3(P0.x.mul(.021), U.time.mul(.01), P0.z.mul(.021))).g), z = zenF();
  return Fn(() => {
    const q = P0.xz, tx = texture(T.texH, wuv(q), 0), ins = smoothstep(1020, 900, max(abs(q.x), abs(q.y))), fs = texture(T.far, q.div(7168).add(.5), 0).x.mul(63.75), dep = max(mix(min(fs.mul(.85), 46), tx.x.negate().add(P0.y.mul(.6)), ins), 0), sd = mix(fs.add(smoothstep(50, 62, fs).mul(60)), tx.z, ins), att = smoothstep(0, 9, dep).mul(.82).add(.18).mul(U.waveAmp);
    const s0 = texture(a, q.div(118)), s1 = texture(b, q.div(17.3)), s2 = texture(b, vec2(q.y, q.x.negate()).div(71)), s = s0.xy.mul(att).add(s1.xy.mul(att).mul(.62)).add(s2.xy.mul(.24)), n = normalize(mix(vec3(s.x.negate(), 1, s.y.negate()), vec3(0, 1, 0), smoothstep(300, 5200, dist).mul(.55))).toVar();
    const V = normalize(cameraPosition.sub(P)), S = U.sunDir, sb = texture(seaRT.texture, wuv(q.add(n.xz.mul(min(dep, 4)).mul(1.4)))), sh = sb.a.mul(heroShadow(P)).toVar(), nv = max(dot(n, V), .02), F = pow(nv.oneMinus(), 5).mul(.98).add(.02).mul(smoothstep(-.05, .12, dot(n, V)).mul(.35).add(.65));
    const R0 = reflect(V.negate(), n), refl = sky(normalize(vec3(R0.x, max(abs(R0.y), .015), R0.z))), caus = pow(clamp(s1.z.mul(.5).add(.55), 0, 1), 3).mul(1.5).mul(exp(dep.mul(-.35))), body = dec(sb.rgb).mul(caus.add(.92)).mul(sh.div(max(sb.a, .01)).mul(.6).add(.4)).toVar(), crest = max(P0.y, 0);
    body.addAssign(vec3(.012, .15, .15).mul(exp(fs.mul(-.075)).mul(ins.oneMinus())).mul(U.sunCol.mul(S.y.mul(.10).add(.02)).add(z.mul(.55)))); body.addAssign(vec3(.02, .17, .14).mul(max(dot(n.xz, S.xz.negate()), 0).mul(crest).mul(.22)).mul(U.sunCol).mul(sh).mul(.42));
    const rough = mix(.075, .20, smoothstep(20, 1800, dist)), H = normalize(V.add(S)), nh = max(dot(n, H), 0), a2 = pow(rough, 4), D = a2.div(pow(nh.mul(nh).mul(a2.sub(1)).add(1), 2).mul(PI)), spec = min(D.mul(.25).div(max(nv, .12)), 200).mul(float(.02).add(pow(max(dot(V, H), 0).oneMinus(), 5))).mul(max(dot(n, S), 0)).mul(smoothstep(0, .06, S.y)), gq = q.sub(vec2(-345, 72)).div(vec2(100, 82)), gi = smoothstep(1.05, .72, length(gq)), gl = mix(vec3(.02, .30, .36), vec3(.22, .08, .42), smoothstep(.35, .65, blot)).mul(U.glow), c = mix(mix(body, refl, F).add(U.sunCol.mul(spec).mul(sh)), gl.mul(F.mul(2.4).add(.34)).add(gl.mul(gl).mul(pow(max(dot(n, normalize(vec3(.25, .9, .2))), 0), 60)).mul(1.2)), gi.mul(.94)).toVar();
    const lace = smoothstep(.64, .48, nrh(L.skin, q.mul(.23).add(n.xz.mul(.15))).z), t = sd.mul(.21).add(U.time.mul(.62)).add(ph), surf = pow(sin(t.add(.35)).mul(.5).add(.5), 5).mul(smoothstep(0, 5, sd)).mul(smoothstep(34, 9, sd)).mul(smoothstep(.25, .6, blot.add(.12))), trail = pow(sin(t.add(1.5)).mul(.5).add(.5), 1.5).mul(smoothstep(20, 3, sd)).mul(.34), edge = smoothstep(.55, .03, dep).mul(.9), caps = smoothstep(.52, 1, s0.z.add(s1.z.mul(.75)).mul(att).mul(1.35)).mul(smoothstep(1600, 200, dist)).mul(smoothstep(.45, .65, blot)), fall = smoothstep(26, 6, length(q.sub(vec2(-76, -128)))), lz = lace.mul(.6).add(.4), f = clamp(surf.mul(.95).add(trail.mul(lace)).add(edge.add(caps).add(fall).mul(lz)), 0, 1), foam = f.mul(smoothstep(0, .55, f.add(lace.mul(.5)).sub(.22)));
    return mix(c, U.sunCol.mul(sh).mul(max(S.y.add(.12), .1)).mul(.55).add(z.mul(1.7)).mul(.80), foam.mul(.92));
  })();
}
// Final image: the 3D frame is drawn at the floating resolution, then sharpened to the canvas with glow, speed blur and grade.
function makeFinal(renderer) {
  const rt = new THREE.RenderTarget(8, 8, { samples: 4, depthBuffer: true }), b1 = new THREE.RenderTarget(8, 8, { depthBuffer: false }), b2 = b1.clone(), px = uniform(new THREE.Vector2()), bp = uniform(new THREE.Vector2()), speed = uniform(0), quad = (f) => { const m = new THREE.NodeMaterial(); m.fragmentNode = f; return new THREE.QuadMesh(m); };
  for (const t of [rt, b1, b2]) t.texture.minFilter = t.texture.magFilter = THREE.LinearFilter;
  const S = (t, u) => texture(t.texture, u, 0).rgb, bright = quad(Fn(() => { const u = screenUV, e = px.mul(1.5), c = S(rt, u.add(vec2(e.x, e.y))).add(S(rt, u.add(vec2(e.x.negate(), e.y)))).add(S(rt, u.add(vec2(e.x, e.y.negate())))).add(S(rt, u.sub(e))).mul(.25), l = max(c.r, max(c.g, c.b)); return vec4(c.mul(smoothstep(.70, 1, l)), 1); })());
  const blur = (t, d) => quad(Fn(() => { const u = screenUV, o = S(t, u).mul(.20).toVar(); for (const [k, w] of [[1.5, .18], [3.6, .13], [6.2, .09]]) { const e = d.mul(bp).mul(k); o.addAssign(S(t, u.add(e)).add(S(t, u.sub(e))).mul(w)); } return vec4(o, 1); })()), bh = blur(b1, vec2(1.6, 0)), bv = blur(b2, vec2(0, 1.6));
  const fin = quad(Fn(() => {
    const u = screenUV, d = u.sub(.5), r2 = dot(d, d), c = S(rt, u).toVar(), e = px;
    const s = S(rt, u.add(vec2(e.x, 0))).add(S(rt, u.sub(vec2(e.x, 0)))).add(S(rt, u.add(vec2(0, e.y)))).add(S(rt, u.sub(vec2(0, e.y)))).mul(.25); c.addAssign(clamp(c.sub(s), -.12, .12).mul(.55));
    If(speed.greaterThan(.02), () => { const k = speed.mul(smoothstep(.035, .30, r2)).mul(.13), a = c.toVar(); for (let i = 1; i < 6; i++) a.addAssign(S(rt, u.sub(d.mul(k.mul(i / 5))))); c.assign(a.div(6)); });
    c.assign(max(c, 0)); const g = S(b1, u); c.assign(c.oneMinus().mul(min(g.mul(vec3(1.05, .95, .80)).mul(.55), .9).oneMinus()).oneMinus());
    const l = luminance(c), day = U.night.oneMinus(); c.assign(c.mul(mix(vec3(1), mix(vec3(.90, .99, 1.08), vec3(1.05, 1.0, .93), smoothstep(.12, .62, l)), day.mul(.85)))); c.assign(mix(vec3(luminance(c)), c, 1.08));
    return vec4(c.mul(float(1.03).sub(r2.mul(.42))), 1);
  })());
  return { rt, speed, setSize(w, h) { if (rt.width === w && rt.height === h) return; rt.setSize(w, h); const a = Math.max(1, w >> 2), b = Math.max(1, h >> 2); b1.setSize(a, b); b2.setSize(a, b); px.value.set(1 / w, 1 / h); bp.value.set(1 / a, 1 / b); }, run(out) { for (const [t, q] of [[b1, bright], [b2, bh], [b1, bv]]) { renderer.setRenderTarget(t); q.render(renderer); } renderer.setRenderTarget(out); fin.render(renderer); } };
}
// frame: one silhouette pass, one forward pass, one small image pass
export function makeMini(renderer, scene, camera, G) {
  const heroes = [G.d.g, G.r.g, ...scene.children.filter((o) => o.userData.scarf)], cam = new THREE.OrthographicCamera(-SIL / 2, SIL / 2, SIL / 2, -SIL / 2, 1, 160), white = new THREE.MeshBasicNodeMaterial({ side: THREE.DoubleSide }); white.colorNode = vec3(1); cam.layers.set(1); for (const h of heroes) h.traverse((o) => o.layers.enable(1));
  const F = makeFinal(renderer), E = Object.fromEntries(['exposure', 'focus', 'bokeh', 'range', 'speed', 'flash'].map((k) => [k, { value: 0 }])), c = new THREE.Vector3(), x = new THREE.Vector3(), y = new THREE.Vector3(), z = new THREE.Vector3();
  return { E, F, setSize: F.setSize, render() {
    const sp = G.st === 'fly' || G.st === 'land' ? Math.min(1, Math.max(0, (G.v - 17) / 38)) : 0; F.speed.value += (sp - F.speed.value) * .08;
    camera.updateMatrixWorld(); U.camPos.value.setFromMatrixPosition(camera.matrixWorld);
    const d = G.d.pos, r = G.r.pos; c.copy(r); if (d.distanceTo(r) < 15) c.lerp(d, .6); c.y += 1; cam.position.copy(c).addScaledVector(U.sunDir.value, 70); cam.up.set(0, 1, 0); cam.lookAt(c); cam.updateMatrixWorld(); cam.matrixWorld.extractBasis(x, y, z); sil.c.value.copy(c); sil.x.value.copy(x); sil.y.value.copy(y);
    const o = renderer.getRenderTarget(); scene.overrideMaterial = white; renderer.setRenderTarget(silRT); renderer.render(scene, cam); scene.overrideMaterial = null; renderer.setRenderTarget(F.rt); renderer.render(scene, camera); F.run(o);
  } };
}
// Build every shader while the loading screen is up, so nothing stutters the first time a dragon, ring or waterfall comes into view.
export async function warm(renderer, scene, camera, post) {
  const keep = []; scene.traverse((o) => { keep.push([o, o.visible, o.frustumCulled]); o.visible = true; o.frustumCulled = false; }); const t = renderer.getRenderTarget(); post.setSize(64, 32); renderer.setRenderTarget(post.F.rt);
  try { await renderer.compileAsync(scene, camera); } catch (e) { console.warn(e.message); } renderer.setRenderTarget(t); for (const [o, v, f] of keep) { o.visible = v; o.frustumCulled = f; }
}
