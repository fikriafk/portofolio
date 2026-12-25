// Material library sampling: triplanar layers, anti-tiling, and gradient-based normal detail.
import { Fn, texture, vec2, vec3, vec4, float, mix, max, min, abs, dot, normalize, sqrt, smoothstep, sign, positionView, cameraViewMatrix, positionWorld, normalWorld, faceDirection, pow, fwidth, clamp } from 'three/tsl';
import { T, texture3Dlod } from './env.js';
export const L = { sand: 0, floor: 1, basalt: 2, lime: 3, moss: 4, scoria: 5, wood: 6, bark: 7, scale: 8, shingle: 9, cloth: 10, skin: 11 };
export const lay = (l, q) => texture(T.matC, q).depth(l).rgb;
export const nrh = (l, q) => { const n = texture(T.matN, q).depth(l).xyz, xy = n.xy.mul(2).sub(1).toVar(), z = sqrt(max(float(1).sub(dot(xy, xy)), .08)); return vec3(xy.negate().div(z), n.z); };   // dh/du, dh/dv, h
// two rotated scales blended by slow noise: no visible repeat
let lite = false, one = false; export const setLite = (v, m) => { lite = v; one = !!m; };
export const rich = (l, q, k, full) => { if (one || lite && !full) return lay(l, q); const r = vec2(q.x.mul(.31).sub(q.y.mul(.24)), q.x.mul(.24).add(q.y.mul(.31))); return mix(lay(l, q), lay(l, r), k); };
export const richN = (l, q, k, full) => { if (one || lite && !full) return nrh(l, q); const r = vec2(q.x.mul(.31).sub(q.y.mul(.24)), q.x.mul(.24).add(q.y.mul(.31))), a = nrh(l, q), b = nrh(l, r); return vec3(mix(a.xy, vec2(b.x.mul(.79).add(b.y.mul(.61)), b.y.mul(.79).sub(b.x.mul(.61))), k), mix(a.z, b.z, k)); };
// side-projected (cliff) sample -> { col, g (world gradient), h }
export const cliff = (l, p, n, s, k) => {
  const w = smoothstep(.35, .65, abs(n.x).div(abs(n.x).add(abs(n.z)).add(1e-4))), qx = p.zy.mul(vec2(1, -1)).mul(s), qz = p.xy.mul(vec2(1, -1)).mul(s);
  const a = richN(l, qx, k, true), b = richN(l, qz, k, true);
  return { col: mix(rich(l, qz, k, true), rich(l, qx, k, true), w), g: mix(vec3(b.x, b.y.negate(), 0), vec3(0, a.y.negate(), a.x), w), h: mix(b.z, a.z, w) };
};
export const top = (l, p, s, k) => { const a = richN(l, p.xz.mul(s), k); return { col: rich(l, p.xz.mul(s), k), g: vec3(a.x, 0, a.y), h: a.z }; };
export const mixS = (a, b, t) => ({ col: mix(a.col, b.col, t), g: mix(a.g, b.g, t), h: mix(a.h, b.h, t) });
export const hblend = (a, b, t, k = .25) => { const x = clamp(t.mul(1 + 2 * k).sub(k).add(b.h.sub(a.h).mul(k * 2)), 0, 1); return mixS(a, b, smoothstep(.2, .8, x)); };
export const bend = (n, g, k) => normalize(n.sub(g.sub(n.mul(dot(n, g))).mul(k)));
export const toView = (n) => cameraViewMatrix.transformDirection(n);
// rest-space gradient -> view normal, through screen-space Jacobians (works on skinned meshes)
export const bumpRest = Fn(([n, rp, g, k]) => {
  const px = positionView.dFdx(), py = positionView.dFdy(), dx = dot(g, rp.dFdx()).mul(k), dy = dot(g, rp.dFdy()).mul(k), r1 = py.cross(n), r2 = n.cross(px), det = dot(px, r1).mul(faceDirection);
  return normalize(abs(det).mul(n).sub(sign(det).mul(r1.mul(dx).add(r2.mul(dy)))));
});
