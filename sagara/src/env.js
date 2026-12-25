// Shared uniforms, physically based atmosphere (sky LUT) and the world data textures everything else samples.
import * as THREE from 'three/webgpu';
import { Fn, uniform, vec2, vec3, vec4, float, texture, uv, Loop, exp, max, min, mix, smoothstep, normalize, dot, sqrt, abs, sign, atan, fract, floor, sin, cos, pow, clamp, int } from 'three/tsl';

export const WORLD = 2048, N = 1024;
export const U = {
  time: uniform(0), sunDir: uniform(new THREE.Vector3(0, 1, 0)), sunCol: uniform(new THREE.Color(1, 1, 1)), skyScale: uniform(1),
  haze: uniform(1), storm: uniform(0), night: uniform(0), wind: uniform(new THREE.Vector2(1, .35)), windAmp: uniform(1),
  camPos: uniform(new THREE.Vector3()), cover: uniform(.5), mist: uniform(1), hero: uniform(new THREE.Vector3()), lamp: uniform(0), grassR: uniform(40), frame: uniform(0), waveAmp: uniform(1), glow: uniform(1), blast: uniform(new THREE.Vector4(0, -999, 0, 0)), blastCol: uniform(new THREE.Color(1, .4, .1)),
};
const RAY = vec3(5.8e-6, 13.5e-6, 33.1e-6), OZ = vec3(.65e-6, 1.88e-6, .085e-6), R0 = 6360e3, R1 = 6420e3;
const PI = Math.PI;
export const phaseHG = (c, g) => { const g2 = g * g; return float((1 - g2) / (4 * PI)).div(pow(float(1 + g2).sub(c.mul(2 * g)), 1.5)); };

// optical depth along a ray to space
const depthTo = Fn(([h, mu]) => {
  const r = h.add(R0), b = r.mul(mu), t = b.negate().add(sqrt(max(b.mul(b).sub(r.mul(r)).add(R1 * R1), 0))), dt = t.div(8), o = vec3(0).toVar();
  Loop(8, ({ i }) => { const s = float(i).add(.5).mul(dt), y = sqrt(r.mul(r).add(s.mul(s)).add(b.mul(s).mul(2))).sub(R0); o.addAssign(vec3(exp(y.div(-8000)), exp(y.div(-1200)), max(float(1).sub(abs(y.sub(25000)).div(15000)), 0)).mul(dt)); });
  return o;
});
const trans = (o) => exp(RAY.mul(o.x).add(vec3(4.4e-6).mul(U.haze).mul(o.y)).add(OZ.mul(o.z)).negate());
const skyFn = Fn(() => {
  const q = uv(), az = q.x.mul(2 * PI).sub(PI), v = q.y.mul(2).sub(1), sy = sign(v).mul(v.mul(v)), y = max(sy, .0015), c = sqrt(max(float(1).sub(y.mul(y)), 0)), d = vec3(cos(az).mul(c), y, sin(az).mul(c));
  const mu = d.y, b = mu.mul(R0 + 60), tMax = b.negate().add(sqrt(b.mul(b).add(R1 * R1 - (R0 + 60) ** 2))), L = vec3(0).toVar(), od = vec3(0).toVar(), S = U.sunDir, cs = dot(d, S), prev = float(0).toVar();
  const pr = cs.mul(cs).add(1).mul(3 / (16 * PI)), pm = phaseHG(cs, .78).mul(.75).add(phaseHG(cs, .2).mul(.25));
  Loop(28, ({ i }) => {
    const f = float(i).add(1).div(28), t = f.mul(f).mul(tMax), dt = t.sub(prev).toVar(), s = prev.add(dt.mul(.5)).toVar(), r = float(R0 + 60), h = sqrt(r.mul(r).add(s.mul(s)).add(r.mul(s).mul(mu).mul(2))).sub(R0); prev.assign(t);
    const den = vec3(exp(h.div(-8000)), exp(h.div(-1200)), max(float(1).sub(abs(h.sub(25000)).div(15000)), 0)); od.addAssign(den.mul(dt));
    const m2 = S.y.add(s.mul(dot(d, S)).div(R0)), T = trans(od.add(depthTo(h, max(m2, -.02)))), sh = smoothstep(-.06, .02, m2);
    const ms = exp(depthTo(h, float(.35)).x.mul(-1e-5)).mul(.07).mul(smoothstep(-.12, .22, m2));    // cheap multiple scattering
    L.addAssign(RAY.mul(den.x).mul(T.mul(pr).mul(sh).add(trans(od).mul(ms))).add(vec3(4e-6).mul(U.haze).mul(den.y).mul(T.mul(pm).mul(sh).add(trans(od).mul(ms)))).mul(dt));
  });
  L.mulAssign(vec3(.92,1.0,1.10)); const lum = dot(L, vec3(.25, .6, .15)), grey = mix(vec3(.72, .84, 1).mul(lum), vec3(lum).mul(vec3(.86, .93, 1)), .5).mul(mix(1, .62, smoothstep(0, .8, y)));
  const col = mix(L, grey.mul(.55), U.storm.mul(.92)).mul(U.skyScale), below = smoothstep(0, -.35, sy);
  return vec4(mix(col, col.mul(vec3(.20, .24, .26)), below), 1);
});
export function makeSky(renderer) {
  const rt = new THREE.RenderTarget(256, 128, { type: THREE.HalfFloatType, depthBuffer: false }); rt.texture.wrapS = THREE.RepeatWrapping; rt.texture.minFilter = rt.texture.magFilter = THREE.LinearFilter;
  const m = new THREE.NodeMaterial(); m.fragmentNode = skyFn(); const quad = new THREE.QuadMesh(m);
  return { rt, render() { const o = renderer.getRenderTarget(); renderer.setRenderTarget(rt); quad.render(renderer); renderer.setRenderTarget(o); } };
}
let skyTex; export const setSkyTex = (t) => { skyTex = t; };
export const sky = (d) => { const a = atan(d.z, d.x).add(PI).div(2 * PI), v = sign(d.y).mul(sqrt(abs(d.y))).mul(.5).add(.5); return texture(skyTex, vec2(a, clamp(v, .006, .994)), 0).rgb; };

// ---- data textures
export const hash2 = Fn(([p]) => fract(sin(dot(p, vec2(127.1, 311.7))).mul(43758.5453)));
const px = async (url) => { const b = await createImageBitmap(await (await fetch(url)).blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }); const c = new OffscreenCanvas(b.width, b.height), g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(b, 0, 0); return { d: g.getImageData(0, 0, b.width, b.height).data, w: b.width, h: b.height }; };
export const T = {};
const half = THREE.DataUtils.toHalfFloat;
export async function loadData(base, onStep) {
  const [H, M, C, R, W, F] = await Promise.all(['height.png', 'masks.png', 'mat_color.webp', 'mat_nrh.webp', 'cloud.png', 'foliage.webp'].map(async (f) => { const r = await px(base + f); onStep?.(f); return r; }));
  const h = new Float32Array(N * N), flow = new Uint8Array(N * N), shore = new Float32Array(N * N), ao = new Uint8Array(N * N);
  for (let i = 0; i < N * N; i++) { h[i] = (H.d[i * 4] * 256 + H.d[i * 4 + 1]) / 65535 * 576 - 64; flow[i] = H.d[i * 4 + 2]; shore[i] = M.d[i * 4] - 128; ao[i] = M.d[i * 4 + 1]; }
  Object.assign(T, { h, flow, shore, ao, top: h.slice() });
  const arr = (s, srgb) => { const S = s.w, L = s.h / S, t = new THREE.DataArrayTexture(new Uint8Array(s.d.buffer), S, S, L); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; };
  T.matC = arr(C, true); T.matN = arr(R, false);
  const v = new Uint8Array(64 ** 3 * 4); for (let z = 0; z < 64; z++) for (let y = 0; y < 64; y++) for (let x = 0; x < 64; x++) { const s = (((z >> 3) * 64 + y) * 512 + (z & 7) * 64 + x) * 4, o = (z * 4096 + y * 64 + x) * 4; v[o] = C3(W, s); v[o + 1] = C3(W, s + 1); v[o + 2] = C3(W, s + 2); v[o + 3] = 255; }
  const n3 = T.noise = new THREE.Data3DTexture(v, 64, 64, 64); n3.wrapS = n3.wrapT = n3.wrapR = THREE.RepeatWrapping; n3.magFilter = n3.minFilter = THREE.LinearFilter; n3.needsUpdate = true;
  const fo = T.leaf = new THREE.DataTexture(new Uint8Array(F.d.buffer), F.w, F.h); fo.colorSpace = THREE.SRGBColorSpace; fo.magFilter = THREE.LinearFilter; fo.minFilter = THREE.LinearMipmapLinearFilter; fo.generateMipmaps = true; fo.anisotropy = 4; fo.needsUpdate = true;
}
const C3 = (W, i) => W.d[i];
// texH: height, top (with rocks), shore distance, slope   texN: normal.xz, flow, ao
export function finishData() {
  const a = new Uint16Array(N * N * 4), b = new Uint8Array(N * N * 4), { h, top, shore, flow, ao } = T;
  for (let z = 0; z < N; z++) for (let x = 0; x < N; x++) {
    const i = z * N + x, l = h[z * N + Math.max(x - 1, 0)], r = h[z * N + Math.min(x + 1, N - 1)], u = h[Math.max(z - 1, 0) * N + x], d = h[Math.min(z + 1, N - 1) * N + x], gx = (r - l) / 4, gz = (d - u) / 4, L = Math.hypot(gx, 1, gz), o = i * 4;
    a[o] = half(h[i]); a[o + 1] = half(top[i]); a[o + 2] = half(shore[i]); a[o + 3] = half(Math.hypot(gx, gz)); b[o] = -gx / L * 127 + 128; b[o + 1] = -gz / L * 127 + 128; b[o + 2] = flow[i]; b[o + 3] = ao[i];
  }
  const mk = (d, type, mip) => { const t = new THREE.DataTexture(d, N, N, THREE.RGBAFormat, type); t.magFilter = THREE.LinearFilter; t.minFilter = mip ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.generateMipmaps = mip; t.needsUpdate = true; return t; };
  T.texH = mk(a, THREE.HalfFloatType, false); T.texN = mk(b, THREE.UnsignedByteType, true);
}
export const wuv = (p) => p.div(WORLD).add(.5);

// ---- sun-shadow height field: below this height a point is shadowed by the land toward the key light
const shFn = Fn(() => {
  const p = uv().sub(.5).mul(WORLD), L = normalize(U.sunDir.xz), tn = U.sunDir.y.div(max(U.sunDir.xz.length(), .001)), s = float(7).toVar(), m = float(-200).toVar();
  Loop(64, () => { const q = p.add(L.mul(s)); m.assign(max(m, texture(T.texH, wuv(q), 0).y.sub(s.mul(tn)))); s.mulAssign(1.055); s.addAssign(3.5); });
  return vec4(m, 0, 0, 1);
});
export function makeLandShadow(renderer) {
  const rt = new THREE.RenderTarget(512, 512, { type: THREE.HalfFloatType, depthBuffer: false }); rt.texture.minFilter = rt.texture.magFilter = THREE.LinearFilter;
  const m = new THREE.NodeMaterial(); m.fragmentNode = shFn(); const quad = new THREE.QuadMesh(m); T.landSh = rt.texture;
  return { render() { const o = renderer.getRenderTarget(); renderer.setRenderTarget(rt); quad.render(renderer); renderer.setRenderTarget(o); } };
}
export const landShadow = (p) => { const inside = smoothstep(1024, 980, max(abs(p.x), abs(p.z))); return mix(1, smoothstep(-2.5, 3.5, p.y.sub(texture(T.landSh, wuv(p.xz), 0).x)), inside); };
export const CLOUD0 = 340, CLOUD1 = 660;
export const weather = (p) => { const w = p.add(U.wind.mul(U.time).mul(5)); return texture3Dlod(vec3(w.x.div(5200), .37, w.y.div(5200))).b.mul(.93).add(texture3Dlod(vec3(w.x.div(1900), .71, w.y.div(1900))).b.mul(.07)); };
import { texture3D } from 'three/tsl';
export const texture3Dlod = (p) => texture3D(T.noise, p, 0);
export const cloudShadow = (p) => { const k = float(CLOUD0 + 60).sub(p.y).div(max(U.sunDir.y, .12)), c = weather(p.xz.add(U.sunDir.xz.mul(k))), th = float(1).sub(U.cover); return float(1).sub(smoothstep(th, th.add(.13), c).mul(.8)); };
export const keyShadow = (p) => landShadow(p).mul(cloudShadow(p));

// ---- times of day. The key is one directional light: sun, or moon at night.
export const TOD = {
  day: { az: 64, el: 35, I: 20, haze: .75, cover: .50, storm: 0, night: 0, wind: 1, mist: .22, exp: .40, wave: .85 },
  golden: { az: 205, el: 9.5, I: 20, haze: 1.2, cover: .50, storm: 0, night: 0, wind: 1, mist: .5, exp: .58, wave: 1 },
  dawn: { az: 78, el: 5, I: 20, haze: 2.2, cover: .42, storm: 0, night: 0, wind: .6, mist: 1.3, exp: .80, wave: .7 },
  night: { az: 238, el: 34, I: .20, haze: .7, cover: .40, storm: 0, night: 1, wind: .7, mist: .9, exp: 17, wave: .8 },
  storm: { az: 215, el: 24, I: 7, haze: 3.5, cover: .70, storm: 1, night: 0, wind: 2.6, mist: 1.8, exp: 1.25, wave: 2.1 },
};
const optical = (mu, haze) => { const r = R0 + 60, b = r * mu, t = -b + Math.sqrt(Math.max(b * b - r * r + R1 * R1, 0)), o = [0, 0, 0]; for (let i = 0; i < 24; i++) { const s = (i + .5) / 24 * t, y = Math.sqrt(r * r + s * s + 2 * b * s) - R0; o[0] += Math.exp(-y / 8000) * t / 24; o[1] += Math.exp(-y / 1200) * t / 24; o[2] += Math.max(1 - Math.abs(y - 25000) / 15000, 0) * t / 24; } return [[5.8, .65], [13.5, 1.88], [33.1, .085]].map(([a, z]) => Math.exp(-(a * o[0] + 4.4 * haze * o[1] + z * o[2]) * 1e-6)); };
export function applyTOD(s) {
  const a = s.az * Math.PI / 180, e = s.el * Math.PI / 180; U.sunDir.value.set(Math.cos(a) * Math.cos(e), Math.sin(e), Math.sin(a) * Math.cos(e));
  const t = optical(Math.sin(e), s.haze), k = s.I * (1 - .82 * s.storm); U.sunCol.value.setRGB(t[0] * k, t[1] * k, t[2] * k);
  if (s.night > 0) { const n = s.night; U.sunCol.value.r *= 1 - .25 * n; U.sunCol.value.b *= 1 + .12 * n; }
  if (s.el > 25 && s.night < .5 && s.storm < .5) { U.sunCol.value.g *= .95; U.sunCol.value.b *= .84; }
  U.skyScale.value = s.I * (1 - .5 * s.night); U.haze.value = s.haze; U.cover.value = s.cover; U.storm.value = s.storm; U.night.value = s.night; U.windAmp.value = s.wind; U.mist.value = s.mist; U.waveAmp.value = s.wave; U.glow.value = 1 / s.exp; U.lamp.value = Math.min(1, s.night + s.storm * .6 + .35);
}
