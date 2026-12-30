// The people: one mesh each, one small skeleton, one shader that paints skin, eyes, brows, hair and cloth from the rest pose.
// Inside a figure: x to its left, y up, z where it looks. In the plan a figure at yaw 0 looks north, like the player.
import * as T from 'three';
import { U, COMMON, ENV, CUBE, SUNLIT } from './shade.js';

export const PART = { skin: 0, top: 1, bottom: 2, shoe: 3, hair: 4, eye: 5, wrap: 6, dark: 7, inner: 8, metal: 9, pale: 10, sole: 11, frame: 12, strand: 13, lash: 14, face: 15, gum: 16, tooth: 17 };
const VERT = /* glsl */`
in vec4 bi, bw, misc, paint; uniform highp sampler2D tB; uniform float uRow, uS; uniform vec3 uO; uniform mat4 mSun; uniform vec4 uHurtA, uHurtB; out vec3 vP, vO, vW, vN, vG; out vec4 vS; out vec3 vR, vU; flat out vec4 vM; out float vA; flat out float vZ;
void main() {
  vec3 p = position * uS + uO; if (misc.x > 14.5 && misc.x < 15.5 && paint.z < .5) { vec2 d = (paint.xy - vec2(.572, .138)) * vec2(1., 1.25); p += normal.xyz * uHurtB.x * .030 * exp(-dot(d, d) / .0017); d = paint.xy - vec2(.676, .435); p += normal.xyz * uHurtA.z * .0065 * exp(-dot(d, d) / .0080); d = paint.xy - vec2(.324, .435); p += normal.xyz * uHurtA.w * .0065 * exp(-dot(d, d) / .0080); }
  if (uHurtB.y > .004) { if (misc.x > 12.5 && misc.x < 13.5) { float v = misc.w / 255., h = fract(sin(paint.w * 917.3) * 4373.1), g = fract(h * 37.7), t = v * v * uHurtB.y; p += (normal.xyz * (.25 + h) * .055 + vec3((g - .5) * .11, (.75 - h) * .10 * smoothstep(1.42, 1.56, p.y), (fract(g * 71.) - .5) * .07)) * t; } else if (misc.x > 3.5 && misc.x < 4.5) p += normal.xyz * uHurtB.y * .007 * sin(p.x * 160. + p.y * 90.) * sin(p.z * 140. + p.y * 60.); }
  int row = int(uRow); vec4 a = vec4(0), b = vec4(0), c = vec4(0);
  for (int i = 0; i < 4; i++) { float w = bw[i]; if (w <= 0.) continue; int k = int(bi[i] + .5) * 3; a += texelFetch(tB, ivec2(k, row), 0) * w; b += texelFetch(tB, ivec2(k + 1, row), 0) * w; c += texelFetch(tB, ivec2(k + 2, row), 0) * w; }
  vec4 q = vec4(p, 1.); vW = vec3(dot(a, q), dot(b, q), dot(c, q)); vN = vec3(dot(a.xyz, normal.xyz), dot(b.xyz, normal.xyz), dot(c.xyz, normal.xyz)); vP = p; vO = normal.xyz;
  vec3 t = normalize(vec3(p.x * 9. * smoothstep(1.52, 1.62, p.y), -1. + .75 * smoothstep(1.56, 1.63, p.y), -.35 * smoothstep(1.50, 1.60, p.y))); vG = vec3(dot(a.xyz, t), dot(b.xyz, t), dot(c.xyz, t)); if (misc.x > 12.5) { t = paint.xyz * 2. - 1.; vG = vec3(dot(a.xyz, t), dot(b.xyz, t), dot(c.xyz, t)); vP = p; } vU = paint.xyz; vR = vec3(misc.zw / 255., paint.w);
  vM = misc; vA = misc.y / 255.; vec3 o = vec3(a.w, 1., c.w); o = vec3(dot(a, vec4(0, 1, 0, 1)), 1., dot(c, vec4(0, 1, 0, 1))); vZ = 2.; for (int i = 0; i < NZ; i++) if (o.x > uZa[i].x && o.x < uZb[i].x && o.z > uZa[i].z && o.z < uZb[i].z) vZ = float(i);
  vec4 w = vec4(vW, 1.); vS = mSun * w; gl_Position = projectionMatrix * viewMatrix * w;
}`;
const FRAG = /* glsl */`
in vec3 vP, vO, vW, vN, vG; in vec4 vS; in vec3 vR; flat in vec4 vM; in float vA; flat in float vZ; layout(location = 0) out vec4 oC; uniform sampler2DArray tN; uniform sampler2DShadow tSun; uniform sampler3D tPD, tPL;
uniform vec3 uCol[18], uIris; uniform vec4 uLook; uniform float uQ[33]; uniform int uTop, uWrap; uniform float uBare, uMatte, uArm; uniform vec4 uHurtA, uHurtB; uniform sampler2D tFace; in vec3 vU;
${CUBE}
${ENV}
${SUNLIT}
float h1(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h1(i), h1(i + vec2(1, 0)), f.x), mix(h1(i + vec2(0, 1)), h1(i + vec2(1, 1)), f.x), f.y); }
float band(float c, float w) { float f = fwidth(c) + 1e-5; return clamp((w - abs(c)) / f + .5, 0., 1.) * min(1., w * 2. / f + .15); }      // a line w wide either side of c = 0
float rep(float c, float per) { return (fract(c / per + .5) - .5) * per; }
float gs(float x, float s) { return exp(-x * x / (s * s)); }
void main() {
  if (uArm > .5) { float q = abs(vP.x) - uQ[0]; if (vP.x > 0. || q < .012 || q * .4969 + (1.300 - vP.y) * .8678 < .05 || vP.y < .70 || q < (1.20 - vP.y) * .24) discard; }      // from your own eyes only the right arm shows
  if (vM.x > 11.5 && vM.x < 14.5 && uBare > .5) discard; int m = int(vM.x + .5), z = int(vZ + .5); vec3 V = normalize(cameraPosition - vW), G = normalize(vN), n = G, P = vP; float ax = abs(P.x), rough = .62, F0 = .04, sheen = 0., wrap = 0., ao = vA, bump = 0., alpha = 1.; vec3 alb = pow(uCol[m], vec3(2.2));
  float s = (ax - uQ[0]) * .4969 + (1.300 - P.y) * .8678, au = (ax - uQ[0]) * .8678 - (1.300 - P.y) * .4969; bool sleeve = ax > uQ[0] + .012 && s > .0 && P.y > .70 && ax - uQ[0] > (1.20 - P.y) * .24; float ring = atan(P.z + .012, au), round_ = atan(P.x, P.z + .01);
  vec3 glow = vec3(0);
  bool face = m == 15; if (m == 0 || face) {      // skin; the face has its own painted sheet
    wrap = 1.; rough = .50; F0 = .030; if (face) { alb = mix(texture(tFace, vU.xy, -.6).rgb, alb, step(.5, vU.z)); vec2 l = (vU.xy - vec2(.5, .572)) / vec2(.105, .072); rough = mix(rough, .33, (1. - smoothstep(.75, 1., length(l))) * step(vU.z, .5)); }
    { float a = n2(P.xy * 900.), b = n2(P.xy * 160.), c = n2(P.xy * 34. + P.z * 40.), fd = clamp(1.4 - fwidth(P.y) * 900., 0., 1.); alb *= 1. + .05 * (b - .5) * fd + .05 * (c - .5); n = normalize(n + (vec3(a, b, n2(P.yx * 900. + 7.)) - .5) * .09 * fd); }
    if (face && vU.z < .5) {      // the marks of a scuffle, painted on: black eyes, red cheeks, a red nose, a lump, plasters
      for (int i = 0; i < 2; i++) { float k = i == 0 ? uHurtA.x : uHurtA.y, c = i == 0 ? uHurtA.z : uHurtA.w, sx = i == 0 ? 1. : -1.; vec2 u = vec2((vU.x - .5) * sx + .5, vU.y); if (k > .01) { vec2 d = (u - vec2(.648, .288)) / vec2(.100, .080); float r = length(d) + .16 * (n2(u * 26.) - .5), a = (1. - smoothstep(.60, 1.14, r)) * min(1., k * 1.6); alb = mix(alb, alb * mix(vec3(.33, .19, .48), vec3(.84, .80, .40), smoothstep(.62, 1.10, r)), a * .92); }
        if (c > .01) { vec2 d = (u - vec2(.676, .435)) / vec2(.088, .080); float r = length(d) + .22 * (n2(u * 22. + 3.) - .5); alb = mix(alb, alb * mix(vec3(.78, .30, .38), vec3(1.05, .62, .58), smoothstep(.25, .9, r)), (1. - smoothstep(.45, 1.15, r)) * min(1., c * 1.4)); } }
      { vec2 d = (vU.xy - vec2(.4803, .405)) / vec2(.062, .060); alb = mix(alb, alb * vec3(1.10, .48, .44), (1. - smoothstep(.4, 1.1, length(d))) * min(1., uHurtB.z) * .85); }
      { vec2 d = (vU.xy - vec2(.572, .138)) * vec2(1., 1.25) / .052; float b = (1. - smoothstep(.35, 1.1, length(d))) * min(1., uHurtB.x * 1.6); alb = mix(alb, alb * vec3(1.12, .46, .46), b * .85); rough = mix(rough, .30, b); }
      if (uHurtB.w > .02) for (int i = 0; i < 4; i++) { float on = i < 2 ? step(.10, uHurtB.x) : i == 2 ? step(.10, uHurtA.x + uHurtA.z) : step(.10, uHurtA.y + uHurtA.w); vec2 c = i < 2 ? vec2(.572, .138) : i == 2 ? vec2(.690, .395) : vec2(.310, .395); float a = i == 0 ? .75 : i == 1 ? -.75 : i == 2 ? -.30 : .30, cs = cos(a), sn = sin(a); vec2 d = vU.xy - c; d.y *= i < 2 ? 1.2 : 1.; d = vec2(d.x * cs + d.y * sn, d.y * cs - d.x * sn) / uHurtB.w; vec2 h = vec2(.056, .0155), e = abs(d) - h + .010; float s_ = length(max(e, 0.)) + min(max(e.x, e.y), 0.) - .010, f = fwidth(s_) + 1e-5, in_ = clamp(-s_ / f + .5, 0., 1.) * on; if (in_ > 0.) { vec3 t = vec3(.80, .56, .36); vec2 g = (fract(d / vec2(.0095, .0085)) - .5) * vec2(.0095, .0085); t = mix(t, vec3(.52, .33, .20), (1. - smoothstep(.0010, .0022, length(g))) * step(.018, abs(d.x)) * .8); t = mix(t, vec3(.90, .84, .74), step(abs(d.x), .0165)); t *= .62 + .38 * smoothstep(.0, .0028, -s_); alb = mix(alb, t, in_); rough = mix(rough, .75, in_); n = normalize(mix(n, G, in_)); } }
    }
    if (P.y < 1.0 && s > .60) alb = mix(alb, alb * vec3(1.12, .86, .82), .35);
  } else if (m == 5) {      // eyes
    vec3 d = normalize(vU * 2. - 1.), g = normalize(vec3(uLook.x, uLook.y, 1.)); float a = acos(clamp(dot(d, g), -1., 1.)), f = fwidth(a); alb = mix(vec3(.86, .80, .75), vec3(.66, .46, .41), smoothstep(.55, 1.0, abs(d.x)) * .6);
    float an = atan(d.y - g.y, d.x - g.x), ir = 1. - smoothstep(.425 - f, .447 + f, a); vec3 ic = pow(uIris, vec3(2.2)) * (.70 + .6 * smoothstep(.17, .38, a) * (.7 + .5 * n2(vec2(an * 7., a * 7.)))); ic *= 1. - .80 * smoothstep(.33, .44, a); ic = mix(ic, vec3(.003), 1. - smoothstep(.150 - f, .170 + f, a)); alb = mix(alb, ic, ir);
    rough = .06; F0 = .030; vec2 c = d.xy - g.xy * .9 - vec2(.10, .085), c2 = d.xy - g.xy * .9 + vec2(.13, .12); glow = vec3(1.) * ((1. - smoothstep(.050, .064 + f, length(c * vec2(1., 1.25)))) * .95 + (1. - smoothstep(.02, .11, length(c2))) * .04);
  } else if (m == 16) { rough = .4; ao *= .35;
  } else if (m == 17) { rough = .25; ao *= .75;
  } else if (m == 14) { float c = abs(fract(vR.x * 38. + sin(vR.x * 40.) * .3) - .5), k = .27 * (1. - vR.y * .85), f = fwidth(vR.x * 38.); alpha = clamp((k - c) / max(f, .02) + .5, 0., 1.) * min(1., .5 / max(f, .001)); if (alpha < .04) discard; rough = .7;
  } else if (m == 13) {      // ribbons of hair: many fine lines, thinner and further apart towards the tip
    float u = vR.x * 2. - 1., v = vR.y, id = vR.z * 97.; float a1 = n2(vec2(vR.x * 6. + id * 7.3, v * 2.2 + id)), a2 = n2(vec2(vR.x * 15. + id * 3.1, v * 3. + id * 2.)), st = a1 * .55 + a2 * .45; float need = .16 + .70 * smoothstep(.35, 1., v) + .55 * smoothstep(.45, 1., abs(u)); alpha = clamp((st + .12 - need * .72) / max(fwidth(st) * 1.3, .10) + .5, 0., 1.) * smoothstep(.0, .03, v); if (alpha < .06) discard;
    alb *= .45 + 1.05 * st + .35 * (h1(vec2(floor(id * 9.), 3.)) - .5); bump = (st - .5) * 1.2; ao *= .80 + .3 * a1; rough = .5; F0 = 0.;
  } else if (m == 4) {      // hair
    float y = P.y, u = round_ * 24. + P.x * 60.; float fd = clamp(1.2 - fwidth(u) * 9., 0., 1.), st = mix(.5, n2(vec2(u * 6.3, y * 7.)) * .6 + n2(vec2(u * 13., y * 9.)) * .4, fd), cl = n2(vec2(u * 1.3, y * 3.)); alb *= .40 + .60 * st + .25 * cl; bump = (st - .5) * 1.6; ao *= .70 + .35 * cl; rough = .5; F0 = .0;
  } else if (m == 1 || m == 6 || m == 8 || m == 2) {      // cloth
    rough = .86; sheen = .10; float w = 0.; if (dot(alb, vec3(.33)) < .012) F0 = .012;
    if (m == 1 && uTop == 1) { float c = sleeve ? -s * .98 + .30 : P.y, a = band(rep(c, .080), .0036), b = band(rep(c + .040, .080), .0036); alb = mix(alb, vec3(.018, .030, .105), a * .92); alb = mix(alb, vec3(.21, .060, .030), b * .90); if (s > .438 && sleeve) alb = pow(uCol[1], vec3(2.2)) * (.90 + .1 * sin(ring * 60.)); }
    if (m == 1 && uTop == 2) { float c = sleeve ? ring * .046 : round_ * .125; alb = mix(alb, vec3(.105, .17, .37), band(rep(c, .0062), .00105) * .85); }
    if (m == 1 && uTop == 3) { vec2 q = vec2(abs(ax - .083) - .036, abs(P.y - 1.150) - .044); float bx = max(q.x, q.y), l = 0., on = step(0., P.z) * step(ax, uQ[0] - .01); l = max(l, on * (band(bx + .004, .0008) + band(bx + .0075, .0008)) * step(bx, 0.)); l = max(l, on * band(P.y - 1.171, .0008) * step(q.x, 0.)); l = max(l, on * band(P.y - 1.1745, .0008) * step(q.x, 0.)); float w = .034 + .10 * max(P.y - 1.22, 0.) + .05 * max(1.05 - P.y, 0.); l = max(l, step(0., P.z) * step(P.y, 1.30) * (band(ax - w - .012, .0008) + band(ax - w - .016, .0008))); if (sleeve) l = max(l, band(s - .405, .0008) + band(s - .409, .0008)); else l = max(l, 0.); l = max(l, band(s - .012, .0008) * step(1.20, P.y) * step(uQ[0] - .05, ax)); alb = mix(alb, vec3(.020), min(l, 1.) * .78 * (.65 + .35 * step(.3, fract((P.x + P.y) * 190.)))); }
    if (m == 1 && uTop == 4) { float a = n2(vec2(P.x * 260. + P.z * 190., P.y * 900.)), b = n2(vec2(P.x * 900., P.y * 260. + P.z * 500.)); alb *= .86 + .34 * mix(.5, a * .6 + b * .4, clamp(1.3 - fwidth(P.y) * 420., 0., 1.)) - .06 * n2(P.xy * 22.); rough = .95; sheen = .16; }
    if (m == 1 && uTop == 5) { float c = sleeve ? ring * .046 : round_ * .125, a = band(rep(c, .0046), .0005), b = band(rep(sleeve ? s : P.y, .0046), .0005); alb *= .90 + .55 * max(a, b) + .16 * n2(P.xy * vec2(420., 60.)); rough = .92; }      // a fine check woven into dark cloth
    if (m == 1 && uTop == 6) { vec3 gn = normalize(cross(dFdx(P), dFdy(P))); float c = sleeve ? ring * .046 : P.x, k = sleeve ? 1. : sqrt(max(1. - gn.x * gn.x, .02)), w = n2(vec2(P.x * 700. + P.z * 500., P.y * 700.)); alb *= .90 + .20 * mix(.5, w, clamp(1.4 - fwidth(P.y) * 500., 0., 1.)); alb = mix(alb, vec3(.74, .76, .80), band(rep(c, .0106), .0007 * k) * .9 * smoothstep(.15, .45, k)); rough = .88; }      // white pinstripes
    if (m == 6 && uWrap == 1) { float a = (sleeve ? P.z * 1.0 + .05 : round_ * .20 + P.x * .35) + .02, b = P.y * .95 + ax * .55; float i = mod(floor(a / .105), 4.), j = mod(floor(b / .115), 4.); vec3 or = vec3(.72, .075, .020), ru = vec3(.24, .020, .014), cr = vec3(.72, .60, .42), gr = vec3(.20, .21, .22), pk = vec3(.76, .27, .20); vec3 X = i < 1. ? or : i < 2. ? cr : i < 3. ? gr : pk, Y = j < 1. ? or : j < 2. ? ru : j < 3. ? cr : or * .9; float tw = fract((P.x * .7 + P.y + P.z * .7) * 260.), k = mix(step(.5, tw), .5, clamp(fwidth(P.y) * 260., 0., 1.)); alb = mix(X, Y, .35 + .30 * k) * (.92 + .16 * n2(P.xy * 300.)); rough = .95; sheen = .22; }
    if (m == 2) { alb *= .92 + .16 * n2(vec2(P.x * 420., P.y * 90.)); float sd = abs(P.z + .005) - .0; alb *= 1. - .22 * band(P.z + .004, .0012) * step(uQ[1] * .72, ax) * step(P.y, .93); }
    vec3 q = abs(vO); vec2 uv = q.z > max(q.x, q.y) ? P.xy : q.x > q.y ? P.zy : P.xz; if (m == 6 && uWrap == 0) sheen = .14; vec2 b2 = texture(tN, vec3(uv * 9., m == 6 ? 13. : 6.)).xy * 2. - 1.; vec3 T1 = normalize(cross(vec3(0, 1, .01), G)), T2 = cross(G, T1); n = normalize(G + (T1 * b2.x + T2 * b2.y) * (m == 6 && uWrap == 1 ? .55 : .30));
  } else if (m == 3) { rough = .55; } else if (m == 7 || m == 12) { rough = m == 7 ? .8 : .36; F0 = .035; if (m == 12 && uTop == 5) { alb *= .7 + smoothstep(.40, .72, n2(P.xy * 80. + P.z * 50.)) * mix(3.4, .35, smoothstep(1.470, 1.496, P.y)); rough = .30; F0 = .028; } } else if (m == 9) { rough = .25; } else rough = .45;
  // the light of the spot it stands in
  vec3 g = cell(vW), D = cube(tPD, g, n) * uMax.x, A = cube(tPL, g, n) * uMax.y; if (z == 4) A.g *= 2.6; vec3 E = D * uDay + uLO * A.r + uLC * A.g + uLM * A.b; vec3 E2 = cube(tPD, g, normalize(n + V * .8)) * uMax.x * uDay + uLO * cube(tPL, g, normalize(n + V * .8)).r * uMax.y; E = mix(E, max(E, E2), .30 + .10 * wrap) * 1.22; { vec3 F = normalize(vec3(V.x, .0, V.z) * (wrap > 0. ? .92 : .62) + vec3(0, wrap > 0. ? .85 : 1., 0)); float k = clamp((dot(n, F) + .42) / 1.42, 0., 1.); E *= wrap > 0. ? mix(vec3(.55, .51, .50), vec3(1.20), k * k * (1.6 - .6 * k)) : vec3(mix(.42, 1.14, k)); }
  float nv = max(dot(n, V), .001), lum = dot(E, vec3(.3, .6, .1)); vec3 aoC = wrap > 0. ? pow(vec3(ao), vec3(.82, 1.0, 1.04)) : vec3(ao); vec3 col = alb * E * aoC;
  vec3 R = reflect(-V, n), env = envAt(parallax(vW, R, uZa[z], uZb[z], uZc[z]), rough, float(z)) * uEnvK; vec3 f0 = m == 9 ? pow(uCol[9], vec3(2.2)) : vec3(F0); if (m == 9) col *= .1; float nw = max(nv, .20), fr = pow(1. - nw, 5.) * (m == 4 || m == 13 ? .10 : m == 9 || m == 5 ? 1. : m == 12 ? .25 : .55); float hy = face ? smoothstep(.015, .11, dot(alb, vec3(.33))) : 1.;      // brows and lashes are hair: they do not shine like skin
  col += env * hy * (f0 + (max(vec3(1. - rough), f0) - f0) * fr) * ao; col += alb * E * sheen * pow(1. - nw, 3.) * 4.;
  if (wrap > 0.) { col += alb * vec3(1., .42, .30) * E * .06 * pow(1. - nw, 2.); vec3 H = normalize(V + normalize(vec3(V.x, 1.5, V.z))); float T_ = face ? .85 : .3; col += E * pow(max(dot(n, H), 0.), 38.) * .085 * T_ * ao * hy; }
  if (m == 4 || m == 13) { vec3 t = normalize(vG - n * dot(vG, n)); t = normalize(t + n * bump * .32); for (int i = 0; i < 2; i++) { vec3 L = i == 0 ? normalize(vec3(.30, .85, .45)) : normalize(V + vec3(0, 1.2, 0)), H = normalize(L + V); float th = dot(t, H), sn = sqrt(max(1. - th * th, 0.)); col += (vec3(.021, .022, .024) * lum * pow(sn, 60.) + pow(uCol[4], vec3(2.2)) * E * pow(sn, 14.) * .7) * ao * smoothstep(-.3, .5, dot(n, L)) * (.4 + bump + .5) * (i == 0 ? 2.6 : 1.5) * (m == 4 ? .22 : .62) * uMatte; } }
  if (uSunOn > .5 && vW.z > -4.2) { float ndl = dot(n, uSunD), w = wrap * .22, k = clamp((ndl + w) / (1. + w), 0., 1.); if (k > 0.) { float sh = sunlit(); vec3 tint = wrap > 0. ? mix(vec3(1., .42, .30), vec3(1), smoothstep(0., .35, ndl)) : vec3(1); vec3 H = normalize(V + uSunD); col += uSun * sh * k * (alb * tint * mix(1., ao, .6) + F0 * pow(max(dot(n, H), 0.), 2. / (rough * rough * rough * rough + .002)) * .6 / (rough * rough + .02) * .25); } }
  col += glow * (lum * 1.3 + .02); oC = vec4(max(col, 0.), alpha);
}`;

const C3 = (s) => new T.Color().setStyle(s, T.LinearSRGBColorSpace), V3 = (x, y, z) => new T.Vector3(x, y, z);
// how each one looks. Colours by part: skin, top, bottom, shoes, hair, eye, scarf, dark things, inner shirt, metal, pale things
export const LOOK = {
  shafa: { n: 'Shafa', h: 1.0, c: ['#a0745b', '#f3f0ea', '#262b36', '#e9e6df', '#17110f', '#fff', '#fff', '#0d0c0d', '#fff', '#c9c4ba', '#f4f1ea'] },
  aca: { n: 'Aca', veil: 1, h: .985, c: ['#bd937a', '#ece3d3', '#2b2c33', '#d9d2c6', '#1b1412', '#fff', '#1b2a49', '#101014', '#fff', '#c9c4ba', '#e8e2d6'], top: 1 },
  vanessa: { n: 'Vanessa', h: 1.0, c: ['#b48a6f', '#f3efe8', '#7d8a9c', '#efece6', '#100d0d', '#fff', '#c0432a', '#141214', '#fff', '#d8c08a', '#f0ece4'], wrap: 1 },
  anjani: { n: 'Anjani', h: 1.0, c: ['#b4896f', '#eef0f3', '#2a2a30', '#e6e1d8', '#1b1412', '#fff', '#fff', '#141214', '#fff', '#c9c4ba', '#f3f1ec'], top: 2 },
  fikri: { n: 'Fikri', h: 1.05, c: ['#a97e66', '#41677d', '#e6e1d6', '#e9e6e0', '#120f0e', '#fff', '#fff', '#121214', '#fff', '#c9c4ba', '#6c8796'] },
  tiara: { n: 'Tiara', veil: 1, h: .985, c: ['#af846c', '#eceae6', '#51545c', '#e4e0d9', '#1a1413', '#fff', '#c3b9c0', '#17151a', '#3b3d43', '#c9c4ba', '#f1eee9'], top: 3 },
  deni: { n: 'Deni', h: 1.06, c: ['#a9826b', '#a3a5a8', '#c5b79d', '#e6e3dc', '#120f0e', '#fff', '#fff', '#121214', '#fff', '#c9c4ba', '#d9d9d6'], top: 4, matte: .45 },
  dimas: { n: 'Dimas', h: 1.05, c: ['#b2886f', '#111216', '#33363d', '#dcd9d2', '#110e0d', '#fff', '#fff', '#0f0f11', '#fff', '#c9c4ba', '#6c8796'], matte: .45 },
  adiba: { n: 'Adiba', h: 1.01, c: ['#ba8f77', '#2c2220', '#2d2e34', '#ebe7df', '#16110f', '#fff', '#fff', '#120e0d', '#f1efea', '#c9c4ba', '#4a3f3c'], frame: '#341a0e', top: 5, matte: .8 },
  ayu: { n: 'Ayu', veil: 1, h: .98, c: ['#c39a80', '#1b2038', '#5b6674', '#e4e0d9', '#1b1412', '#fff', '#1a191c', '#141316', '#fff', '#c98f70', '#c9c9cf'] },
  ziya: { n: 'Ziya', h: 1.06, c: ['#9f765b', '#8a94a7', '#e2dacb', '#e9e6df', '#211b18', '#fff', '#fff', '#101012', '#fff', '#c9c4ba', '#eceff2'], top: 6 },
  a1: { n: 'Rekan', h: 1.05, c: ['#ad8265', '#5a6b52', '#2b2f3a', '#3a3a3e', '#141010', '#fff', '#fff', '#141214', '#fff', '#c9c4ba', '#d8d4cc'] },
  a2: { n: 'Rekan', veil: 1, h: .98, c: ['#c29b7f', '#8d8478', '#33323a', '#dcd6cc', '#1b1412', '#fff', '#2a2529', '#141214', '#fff', '#c9c4ba', '#e8e2d6'] },
  a3: { n: 'Rekan', h: 1.0, c: ['#cca68e', '#e8d9c4', '#3f4a5e', '#e6e1d8', '#2a1c16', '#fff', '#fff', '#141214', '#fff', '#c9c4ba', '#f3f1ec'] },
  a4: { n: 'Rekan', h: .99, c: ['#b99176', '#a65a4d', '#2f3138', '#e9e6df', '#171110', '#fff', '#fff', '#141214', '#fff', '#c9c4ba', '#f3f1ec'] },
  // four more in other clothes, for the desks further off
  b1: { n: 'Rekan', veil: 1, as: 'a2', h: .97, c: ['#c79f84', '#8b8f96', '#a98f8c', '#dcd6cc', '#1b1412', '#fff', '#c98f8e', '#141214', '#fff', '#c9c4ba', '#e8e2d6'] },
  b2: { n: 'Rekan', as: 'a1', h: 1.07, c: ['#b58a6c', '#23262c', '#3b3f46', '#e6e1d8', '#120f0e', '#fff', '#fff', '#141214', '#fff', '#c9c4ba', '#d8d4cc'] },
  b3: { n: 'Rekan', as: 'a3', h: .98, c: ['#c59e85', '#6f8294', '#2c2d33', '#efece6', '#141010', '#fff', '#fff', '#141214', '#fff', '#c9c4ba', '#f3f1ec'] },
  b4: { n: 'Rekan', veil: 1, as: 'a2', h: 1.0, c: ['#b99176', '#5d5a43', '#2b2b30', '#e9e6df', '#1b1412', '#fff', '#6a5c49', '#141214', '#fff', '#c9c4ba', '#e8e2d6'] },
};
export const MAIN = ['shafa', 'aca', 'vanessa', 'anjani', 'fikri', 'tiara', 'deni', 'dimas', 'adiba', 'ayu', 'ziya'];
const Qn = 'sx hx wx bust fw jw chin cheek ew eu el tilt nw nt lip mw neck arm sleeve hem hemr leg cut ey bs smile ny my ear ox oy oc hl'.split(' ');
const NECK = .030, NB = 21, MAXP = 24, bones = new Float32Array(NB * 3 * 4 * MAXP), tB = new T.DataTexture(bones, NB * 3, MAXP, T.RGBAFormat, T.FloatType); tB.minFilter = tB.magFilter = T.NearestFilter; tB.generateMipmaps = false; let rowN = 0;
export const flush = () => { tB.needsUpdate = true; };

let DATA = null;
export async function loadPeople(url) {
  const r = await fetch(url); if (!r.ok) throw new Error('Gagal memuat orangnya'); let b = new Uint8Array(await r.arrayBuffer()); if (b[0] === 31 && b[1] === 139) b = new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
  const n = new DataView(b.buffer).getUint32(0, true), J = JSON.parse(new TextDecoder().decode(b.subarray(4, 4 + n))), at = 4 + n, view = (A, [o, c]) => new A(b.buffer, at + o, c);
  for (const k in J) for (const e of J[k].lod) { const g = (e.g = new T.BufferGeometry()); g.setIndex(new T.BufferAttribute(view(Uint16Array, e.i), 1)); const a = (n, A, r, z) => g.setAttribute(n, new T.BufferAttribute(view(A, r), 4, z)); a('position', Uint16Array, e.p, true); a('paint', Uint16Array, e.k, true); a('normal', Int8Array, e.nn, true); a('bi', Uint8Array, e.b, false); a('bw', Uint8Array, e.w, true); a('misc', Uint8Array, e.m, false); g.boundingSphere = new T.Sphere(V3(), 9); }
  await Promise.all(Object.keys(J).map(async (k) => { const m = await (await fetch(url.replace(/\w+\.bin$/, `orang/${k}.webp`))).blob(), im = await createImageBitmap(m, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }), t = (J[k].tex = new T.Texture(im)); t.flipY = false; t.colorSpace = T.SRGBColorSpace; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.anisotropy = 4; t.needsUpdate = true; }));
  return (DATA = { ...DATA, ...J });
}

const qa = new T.Quaternion(), qb = new T.Quaternion(), va = V3(), vb = V3(), vc = V3(), ma = new T.Matrix4(), mb = new T.Matrix4();
const basis = (q, a0, b0, a, b) => { const f = (m, x, y) => { vc.crossVectors(x, y); m.makeBasis(x, y, vc); return m; }; f(ma, a0, b0).transpose(); f(mb, a, b).multiply(ma); return q.setFromRotationMatrix(mb); };      // the turn that takes two crossed directions to two others
const X = V3(1, 0, 0), Y = V3(0, 1, 0), Z = V3(0, 0, 1);
export const clampN = (v, a, b) => Math.min(b, Math.max(a, v));

// a pose is a flat list of numbers, so any two poses blend
const KEYS = 'px py pz pitch roll yaw bend twist lean chest neck hx hy hz tilt '.trim().split(' ').concat(...['l', 'r'].map((s) => [s + 'x', s + 'y', s + 'z', s + 'fx', s + 'fy', s + 'fz', s + 'nx', s + 'ny', s + 'nz', s + 'e', s + 'eb', s + 'c', s + 'ax', s + 'ay', s + 'az', s + 'ap', s + 'aw', s + 'k'])); export const PI = Object.fromEntries(KEYS.map((k, i) => [k, i])); export const PN = KEYS.length;
export const REST = {
  px: 0, py: .895, pz: 0, pitch: 0, roll: 0, yaw: 0, bend: 0, twist: 0, lean: 0, chest: 0, neck: .04, hx: 0, hy: 0, hz: 0, tilt: 0,
  // hands: where the wrist is, where the fingers point, where the palm looks, how far the elbow swings out and back, how curled the fingers are
  lx: .222, ly: .832, lz: .030, lfx: .05, lfy: -1, lfz: .14, lnx: -1, lny: -.05, lnz: -.12, le: .30, leb: 1, lc: .38, rx: -.222, ry: .832, rz: .030, rfx: -.05, rfy: -1, rfz: .14, rnx: 1, rny: -.05, rnz: -.12, re: .30, reb: 1, rc: .38,
  // feet: where the ankle is, how far the heel lifts, which way the toes turn, how far the knee swings out
  lax: .094, lay: .085, laz: -.012, lap: 0, law: .12, lk: .06, rax: -.094, ray: .085, raz: .022, rap: 0, raw: -.12, rk: .06,
};
export const pose = (o = {}, base = REST) => { const a = new Float32Array(PN); for (const k in base) a[PI[k]] = base[k]; for (const k in o) a[PI[k]] = o[k]; return a; };

export class Figure {
  constructor(scene, id, tint) {
    const L = (this.look = { ...LOOK[id], ...tint }), J = DATA[L.as ?? id]; this.id = id; this.name = L.n; this.h = L.h; this.row = rowN++; this.J = J; this.rest = J.bones.map((b) => V3(...b[2])); this.par = J.bones.map((b) => b[1]); this.off = this.rest.map((r, i) => (this.par[i] < 0 ? r.clone() : r.clone().sub(this.rest[this.par[i]]))); { const n = this.off[this.par.length > 4 ? 3 : 0], h = this.off[4]; n.y += .012; h.y += NECK; } this.wq = this.rest.map(() => new T.Quaternion()); this.wp = this.rest.map(() => V3()); this.ix = Object.fromEntries(J.bones.map((b, i) => [b[0], i]));
    const q = Qn.map((k) => J.q[k] ?? 0), col = [...L.c, '#e4e0d8', L.frame ?? L.c[7], L.c[4], '#0a0808', L.c[0], '#5a2420', '#e6ddd0'].map(C3); this.la = J.la; this.look4 = new T.Vector4(); this.talkU = { value: 0 }; this.bare = { value: 0 }; this.armOnly = { value: 0 }; this.hurtA = { value: new T.Vector4(0, 0, 0, 0) }; this.hurtB = { value: new T.Vector4(0, 0, 0, 0) };
    this.mesh = J.lod.map((e) => { const m = new T.ShaderMaterial({ glslVersion: T.GLSL3, side: T.DoubleSide, alphaToCoverage: true, uniforms: { ...U, tB: { value: tB }, uRow: { value: this.row }, uS: { value: e.s }, uO: { value: V3(...e.o) }, uCol: { value: col }, uIris: { value: C3('#3f2a1e') }, uLook: { value: this.look4 }, tFace: { value: J.tex }, uQ: { value: q }, uTop: { value: L.top ?? 0 }, uWrap: { value: L.wrap ?? 0 }, uBare: this.bare, uArm: this.armOnly, uHurtA: this.hurtA, uHurtB: this.hurtB, uMatte: { value: L.matte ?? 1 } }, vertexShader: COMMON + VERT, fragmentShader: COMMON + FRAG }); const x = new T.Mesh(e.g, m); x.frustumCulled = false; x.matrixAutoUpdate = false; scene.add(x); return x; });
    this.mesh[0].layers.set(3); this.mesh[1].layers.set(1); this.x = 0; this.y = 0; this.z = 0; this.a = 0; this.p = pose(); this.t = Math.random() * 9; this.blink = 2; this.lid = 0; this.gaze = [0, 0]; this.look2 = null; this.hl = [0, 0]; this.show = true; this.talk = 0; this.headM = new T.Matrix4(); this.handM = [new T.Matrix4(), new T.Matrix4()]; this.root = new T.Matrix4();
  }
  remove(scene) { this.mesh.forEach((m) => scene.remove(m)); }
  // ease towards a pose
  to(p, dt, k = 8) { const a = this.p, e = 1 - Math.exp(-k * dt); for (let i = 0; i < PN; i++) a[i] += (p[i] - a[i]) * e; }
  limb(up, lo, end, S, tx, ty, tz, pole, a0, flip) {      // two bones reach for a point; the joint between them leans towards the pole
    const { rest } = this, r1 = va.subVectors(rest[lo], rest[up]), l1 = r1.length(), r1n = r1.clone().normalize(), l2 = rest[end].distanceTo(rest[lo]), D = V3(tx, ty, tz).sub(S); let d = D.length(); const m = (l1 + l2) * .9985; if (d > m) { D.multiplyScalar(m / d); d = m; } d = Math.max(d, Math.abs(l1 - l2) + .02); const dn = D.clone().normalize(), a = (l1 * l1 - l2 * l2 + d * d) / (2 * d), hgt = Math.sqrt(Math.max(l1 * l1 - a * a, 1e-8)), pp = pole.clone().addScaledVector(dn, -pole.dot(dn)); if (pp.lengthSq() < 1e-8) pp.copy(a0); pp.normalize();
    const E = S.clone().addScaledVector(dn, a).addScaledVector(pp, hgt), d1 = E.clone().sub(S).normalize(), d2 = D.clone().add(S).sub(E).normalize(), hinge = V3().crossVectors(dn, pp).normalize().multiplyScalar(flip); basis(this.wq[up], r1n, a0, d1, hinge); const r2n = rest[end].clone().sub(rest[lo]).normalize(), a2 = a0.clone().addScaledVector(r2n, -a0.dot(r2n)).normalize(); basis(this.wq[lo], r2n, a2, d2, hinge); this.wp[lo].copy(E); this.wp[end].copy(E).addScaledVector(d2, l2); return d2;
  }
  // from the numbers to bone matrices
  solve() {
    const p = this.p, I = PI, { ix, wq, wp, rest, off } = this, g = (k) => p[I[k]], eu = (x, y, z) => qa.setFromEuler(new T.Euler(x, y, z, 'YXZ')).clone();
    wp[0].set(g('px'), g('py'), g('pz')); wq[0].copy(eu(g('pitch'), g('yaw'), g('roll'))); const kid = (i, q) => { const o = this.par[i]; wp[i].copy(off[i]).applyQuaternion(wq[o]).add(wp[o]); wq[i].copy(wq[o]).multiply(q); };
    kid(1, eu(g('bend') * .55, g('twist') * .5, g('lean') * .5)); kid(2, eu(g('bend') * .45 + g('chest'), g('twist') * .5, g('lean') * .5)); kid(3, eu(g('neck') + g('hx') * .35, g('hy') * .38, g('hz') * .3)); kid(4, eu(g('hx') * .65 - g('neck') * .6, g('hy') * .62, g('hz') * .7 + g('tilt'))); kid(5, eu(this.lid * this.la, 0, 0)); kid(20, eu(this.talkU.value * .052, 0, 0));
    for (const [s, k, sg] of [['L', 'l', 1], ['R', 'r', -1]]) {
      const u = ix['upper' + s], f = u + 1, h = u + 2, n = u + 3; wp[u].copy(off[u]).applyQuaternion(wq[2]).add(wp[2]); const r = rest[f].clone().sub(rest[u]).normalize(), a0 = V3().crossVectors(r, Z).normalize(), pole = V3(sg * g(k + 'e'), -.55, -.55 * g(k + 'eb')).normalize(), d2 = this.limb(u, f, h, wp[u], g(k + 'x'), g(k + 'y'), g(k + 'z'), pole, a0, -1);
      const F = V3(g(k + 'fx'), g(k + 'fy'), g(k + 'fz')).normalize(), N = V3(g(k + 'nx'), g(k + 'ny'), g(k + 'nz')); N.addScaledVector(F, -N.dot(F)).normalize(); const p0 = V3(-sg * .8678, -.4969, 0); p0.addScaledVector(r, -p0.dot(r)).normalize(); basis(wq[h], r, p0, F, N);
      // half of the wrist's turn is taken by the forearm
      const c = p0.clone().applyQuaternion(wq[f]), e = p0.clone().applyQuaternion(wq[h]); e.addScaledVector(d2, -e.dot(d2)).normalize(); c.addScaledVector(d2, -c.dot(d2)).normalize(); const an = Math.atan2(vb.crossVectors(c, e).dot(d2), clampN(c.dot(e), -1, 1)); wq[f].premultiply(qb.setFromAxisAngle(d2, clampN(an, -2.4, 2.4) * .55)); wq[u].premultiply(qb.setFromAxisAngle(va.subVectors(wp[f], wp[u]).normalize(), clampN(an, -2.4, 2.4) * .12));
      wp[n].copy(off[n]).applyQuaternion(wq[h]).add(wp[h]); wq[n].copy(wq[h]).multiply(qb.setFromAxisAngle(Z, -sg * g(k + 'c') * 1.25));
      const t = ix['thigh' + s], sh = t + 1, ft = t + 2; wp[t].copy(off[t]).applyQuaternion(wq[0]).add(wp[0]); const r3 = rest[sh].clone().sub(rest[t]).normalize(), b0 = V3().crossVectors(r3, V3(0, 0, -1)).normalize(); const yaw = g('yaw'), kp = V3(sg * g(k + 'k'), .12, 1).normalize(); if (yaw) kp.applyAxisAngle(Y, yaw); this.limb(t, sh, ft, wp[t], g(k + 'ax'), g(k + 'ay'), g(k + 'az'), kp, b0, -1);
      wq[ft].copy(eu(g(k + 'ap'), g(k + 'aw'), 0));
    }
  }
  place() {
    this.root.makeRotationY(this.a + Math.PI).scale(va.setScalar(this.h)).setPosition(this.x, this.z, -this.y); const { root, wq, wp, rest } = this, one = V3(1, 1, 1); let o = this.row * NB * 12;
    for (let i = 0; i < NB; i++) { ma.compose(wp[i], wq[i], one); mb.multiplyMatrices(root, ma); if (i === 4) this.headM.copy(mb); if (i === 8) this.handM[0].copy(mb); if (i === 12) this.handM[1].copy(mb); ma.makeTranslation(-rest[i].x, -rest[i].y, -rest[i].z); mb.multiply(ma); const e = mb.elements; for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) bones[o++] = e[c * 4 + r]; }
  }
  // the head and the eyes follow what this one is looking at: a point in the plan, or nothing
  step(dt) {
    this.t += dt; this.blink -= dt; if (this.blink < 0) this.blink = 1.8 + Math.random() * 3.6; const b = this.blink < .16 ? 1 - Math.abs(this.blink - .08) / .08 : 0; this.lid = Math.max(b, this.sleepy ?? 0);
    let tx = 0, ty = 0; if (this.look2) { const [X_, Y_, Z_] = this.look2, dx = X_ - this.x, dy = Y_ - this.y, yaw = Math.atan2(-dx, dy) - this.a - this.p[PI.yaw] - this.p[PI.twist], l = Math.hypot(dx, dy); tx = Math.atan2(Math.sin(yaw), Math.cos(yaw)); ty = -Math.atan2(Z_ - (this.z + (this.p[PI.py] + .58) * this.h), Math.max(l, .25)); if (Math.abs(tx) > 2.0) tx = ty = 0; }
    const ex = clampN(tx, -1.15, 1.15), ey = clampN(ty, -.55, .75), k = 1 - Math.exp(-6 * dt); this.hl[0] += (ex * .82 - this.hl[0]) * k; this.hl[1] += (ey * .75 - this.hl[1]) * k; const g = this.gaze, kk = 1 - Math.exp(-20 * dt); g[0] += (clampN(tx - this.hl[0], -.5, .5) - g[0]) * kk; g[1] += (clampN(ty - this.hl[1], -.35, .35) - g[1]) * kk; const w = Math.sin(this.t * 1.9) * .02; this.look4.set(g[0] + w * .5, -g[1], 0, 0); this.talkU.value += ((this.talk > 0 ? .25 + .75 * Math.abs(Math.sin(this.t * 11) * Math.sin(this.t * 4.3 + 1)) : 0) - this.talkU.value) * (1 - Math.exp(-22 * dt)); this.talk = Math.max(0, this.talk - dt);
    const p = this.p, s = [p[PI.hy], p[PI.hx], p[PI.chest], p[PI.py]], br = Math.sin(this.t * 1.55); p[PI.hy] += this.hl[0]; p[PI.hx] += this.hl[1] + (this.talk > 0 ? Math.sin(this.t * 5.1) * .035 : 0); p[PI.chest] += br * .010; this.solve(); [p[PI.hy], p[PI.hx], p[PI.chest], p[PI.py]] = s; this.place();
  }
  // draw it full when near, simpler when far. mode: 0 hidden, 1 far, 2 near
  view(near, seen) { this.mesh[0].visible = this.show && seen && near; this.mesh[1].visible = this.show !== false || this.ghost; if (seen && !near && this.show) this.mesh[1].layers.enable(3); else this.mesh[1].layers.disable(3); }
}
