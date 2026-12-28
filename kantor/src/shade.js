// The one material of the office. Light comes baked: per texel for the big surfaces, per vertex for the small things, and from a
// grid of probes for whatever moves. On top: sharp sun through the south windows, reflections, and a mirrored floor.
import * as T from 'three';

export const U = {
  tC: { value: null }, tN: { value: null }, tDay: { value: null }, tLamp: { value: null }, tPD: { value: null }, tPL: { value: null }, tEnv: { value: null }, tMir: { value: null }, tSun: { value: null }, mMir: { value: new T.Matrix4() }, mSun: { value: new T.Matrix4() },
  uDay: { value: new T.Vector3(1, 1, 1) }, uLO: { value: new T.Vector3() }, uLC: { value: new T.Vector3() }, uLM: { value: new T.Vector3() }, uSun: { value: new T.Vector3() }, uSunD: { value: new T.Vector3(.36, .80, .55).normalize() }, uCloth: { value: new T.Vector3(1, 1, 1) }, uFridge: { value: 0 }, uMicro: { value: 0 },
  uZa: { value: [] }, uZb: { value: [] }, uZc: { value: [] }, uZl: { value: [] }, uMirK: { value: 0 }, uEnvK: { value: 1 }, uMax: { value: new T.Vector2(5, 5) }, uTime: { value: 0 }, uSunOn: { value: 1 },
};
export const COMMON = /* glsl */`
precision highp float; precision highp int; precision highp sampler2DArray; precision highp sampler3D; precision highp sampler2DShadow;
#define NZ 7
uniform vec3 uDay, uLO, uLC, uLM, uSun, uSunD, uCloth; uniform float uFridge, uMicro, uMirK, uEnvK, uTime, uSunOn; uniform vec2 uMax; uniform vec3 uZa[NZ], uZb[NZ], uZc[NZ]; uniform vec4 uZl[NZ];
`;
const VERT = /* glsl */`
in vec4 tint, misc; out vec3 vW, vN; out vec2 vU; out vec4 vT; flat out vec4 vM; out vec4 vR, vS; uniform mat4 mMir, mSun;
#ifdef LM
in vec2 uv1; out vec2 vL;
#endif
#ifdef VC
in vec4 day, lamp; out vec3 vD, vA;
#endif
void main() {
  mat4 m = modelMatrix;
  #ifdef USE_INSTANCING
  m = m * instanceMatrix;
  #endif
  vec4 w = m * vec4(position.xyz, 1.); vW = w.xyz; vN = normalize(mat3(m) * normal.xyz); vU = uv * 16.; vT = tint; vM = misc;
  #ifdef PROBE
  // which room it stands in, asked once for the whole thing
  vec3 o = (m * vec4(.5, .3, .5, 1.)).xyz; float z = 2.; for (int i = 0; i < NZ; i++) if (o.x > uZa[i].x && o.x < uZb[i].x && o.z > uZa[i].z && o.z < uZb[i].z) z = float(i); vM.w = z;
  #endif
  #ifdef LM
  vL = uv1;
  #endif
  #ifdef VC
  vD = day.rgb * day.rgb * uMax.x; vA = lamp.rgb * lamp.rgb * uMax.y;
  #endif
  vR = mMir * w; vS = mSun * w; gl_Position = projectionMatrix * viewMatrix * w;
}`;
export const ENV = /* glsl */`
uniform sampler2D tEnv;
// each room keeps its surroundings as six flat maps, from sharp to blurred, side by side
vec2 octa(vec3 d) { d /= abs(d.x) + abs(d.y) + abs(d.z); vec2 p = d.xz; if (d.y < 0.) p = (1. - abs(p.yx)) * vec2(p.x >= 0. ? 1. : -1., p.y >= 0. ? 1. : -1.); return p * .5 + .5; }
vec3 envAt(vec3 d, float rough, float zone) { vec2 o = octa(d) * (126. / 128.) + 1. / 128.; float l = clamp(rough, 0., 1.) * 5., a = floor(l), b = min(a + 1., 5.); vec2 s = vec2(1. / 6., 1. / 7.); return mix(texture(tEnv, (vec2(a, zone) + o) * s).rgb, texture(tEnv, (vec2(b, zone) + o) * s).rgb, l - a); }
vec3 parallax(vec3 p, vec3 d, vec3 lo, vec3 hi, vec3 c) { vec3 q = max((hi - p) / d, (lo - p) / d); float t = min(min(q.x, q.y), q.z); return p + d * max(t, 0.) - c; }
`;
// what the probes know about the light at a spot, by the way a surface faces
export const CUBE = /* glsl */`vec3 cube(sampler3D t, vec3 g, vec3 n) { vec3 k = n * n; float s = 1. / 24.; vec3 X = texture(t, vec3(g.xy, (g.z + (n.x > 0. ? 4. : 0.)) * s)).rgb, Y = texture(t, vec3(g.xy, (g.z + (n.z < 0. ? 12. : 8.)) * s)).rgb, Z = texture(t, vec3(g.xy, (g.z + (n.y > 0. ? 20. : 16.)) * s)).rgb; return X * X * k.x + Y * Y * k.z + Z * Z * k.y; }
vec3 cell(vec3 p) { float h = p.y, z = h < .85 ? (h - .25) / .6 : h < 1.45 ? 1. + (h - .85) / .6 : 2. + (h - 1.45) / .7; return vec3(p.x / 19., -p.z / 38., clamp(clamp(z, 0., 3.) + .5, .5, 3.5)); }`;
export const SUNLIT = /* glsl */`float sunlit() { vec3 s = vS.xyz; if (uSunOn < .5 || s.x < 0. || s.x > 1. || s.y < 0. || s.y > 1.) return 0.; float a = 0.; const vec2 q = vec2(1. / 2048., 1. / 1024.); s.z -= .0016;
  a += texture(tSun, s); a += texture(tSun, s + vec3(q.x, q.y * .4, 0)); a += texture(tSun, s + vec3(-q.x * .4, q.y, 0)); a += texture(tSun, s + vec3(-q.x, -q.y * .4, 0)); a += texture(tSun, s + vec3(q.x * .4, -q.y, 0)); return a * .2; }`;
const FRAG = /* glsl */`
in vec3 vW, vN; in vec2 vU; in vec4 vT; flat in vec4 vM; in vec4 vR, vS; layout(location = 0) out vec4 oC;
uniform sampler2DArray tC, tN; uniform sampler2D tMir; uniform sampler2DShadow tSun;
#ifdef LM
uniform sampler2D tDay, tLamp; in vec2 vL;
#endif
#ifdef VC
in vec3 vD, vA;
#endif
#ifdef PROBE
uniform sampler3D tPD, tPL;
${CUBE}
#endif
${ENV}
${SUNLIT}
void main() {
  float layer = vM.x, glow = vM.z; int z = int(vM.w + .5); vec3 V = normalize(cameraPosition - vW), G = normalize(vN), n = G; vec4 a = texture(tC, vec3(vU, layer)), t = texture(tN, vec3(vU, layer));
  vec3 alb = a.rgb * pow(vT.rgb, vec3(2.2)); float rough = clamp(t.z * vT.a * 1.6, .045, 1.), metal = vM.y / 255.;
  #ifdef GLASS
  float alpha = metal; metal = 0.;
  #else
  if (layer > .5) { vec3 p1 = dFdx(vW), p2 = dFdy(vW); vec2 u1 = dFdx(vU), u2 = dFdy(vU); vec3 q2 = cross(p2, G), q1 = cross(G, p1), B1 = q2 * u1.x + q1 * u2.x, B2 = q2 * u1.y + q1 * u2.y; float i = inversesqrt(max(max(dot(B1, B1), dot(B2, B2)), 1e-20)); vec2 b = (t.xy * 2. - 1.) * NK; n = normalize(G + (B1 * b.x + B2 * b.y) * i); }
  #endif
  // the light that reaches this point
  vec3 D, A;
  #ifdef LM
  float dn = (fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) - .5) / 255.; D = max(texture(tDay, vL).rgb + dn, 0.); A = max(texture(tLamp, vL).rgb - dn, 0.); D = D * D * uMax.x; A = A * A * uMax.y;
  #endif
  #ifdef VC
  D = vD; A = vA;
  #endif
  #ifdef PROBE
  { vec3 g = cell(vW); D = cube(tPD, g, n) * uMax.x; A = cube(tPL, g, n) * uMax.y; }
  #endif
  if (z == 4) A.g *= 2.6;      // the booths' own lamp is a strong one
  vec3 E = D * uDay + uLO * A.r + uLC * A.g + uLM * A.b; E *= 1. + .55 * (dot(n, V) - dot(G, V)) + .35 * (n.y - G.y);
  float room = dot(uDay, vec3(.333)) * uZl[z].x + dot(uLO, vec3(.333)) * uZl[z].y + dot(uLC, vec3(.333)) * uZl[z].z + .002, lum = dot(E, vec3(.3, .6, .1));
  float nv = max(dot(n, V), .001); vec3 F0 = mix(vec3(.04), alb, metal), R = reflect(-V, n);
  // reflection: from the room's own surroundings, or the mirrored view when it is the floor
  vec3 env = envAt(parallax(vW, R, uZa[z], uZb[z], uZc[z]), rough, float(z)) * uEnvK; float occ = clamp(pow(lum / room, .75), .04, 1.15);
  #ifdef LM
  if (layer == 1. && G.y > .9 && uMirK > 0.) { vec2 m = vR.xy / vR.w + n.xz * .035; float l = MIPS + clamp(vR.w * .06, 0., 1.); vec3 s = textureLod(tMir, m, l).rgb * .4; s += textureLod(tMir, m + vec2(0., .012), l).rgb * .22 + textureLod(tMir, m - vec2(0., .012), l).rgb * .22 + textureLod(tMir, m - vec2(0., .028), l + .7).rgb * .16; env = mix(env, s, uMirK); occ = mix(occ, 1., .8 * uMirK); }
  #endif
  vec4 c0 = vec4(-1, -.0275, -.572, .022), c1 = vec4(1, .0425, 1.04, -.04), r = rough * c0 + c1; float a4 = min(r.x * r.x, exp2(-9.28 * nv)) * r.x + r.y; vec2 AB = vec2(-1.04, 1.04) * a4 + r.zw; vec3 spec = env * (F0 * AB.x + AB.y) * occ;
  vec3 col = alb * (1. - metal) * E + spec;
  if (uSunOn > .5) { float ndl = dot(n, uSunD); if (ndl > 0. && vW.z > -4.2) { float s = sunlit(); if (s > 0.) { vec3 H = normalize(V + uSunD); float nh = max(dot(n, H), 0.), q = rough * rough, d = nh * nh * (q * q - 1.) + 1.; float ds = q * q / (3.14 * d * d) * .25 / max(mix(ndl, 1., .5) * mix(nv, 1., .5), .1); col += uSun * s * ndl * (alb * (1. - metal) + F0 * min(ds, 6.)); } } }
  #ifdef GLASS
  float f = .04 + .96 * pow(1. - nv, 5.); vec3 w = envAt(parallax(vW, reflect(-V, G), uZa[z], uZb[z], uZc[z]), .06, float(z)) * uEnvK * clamp(occ * 1.4, .1, 1.); oC = vec4(w * f * 1.1 + alb * E * alpha, clamp(alpha + f, 0., 1.)); 
  #else
  // things that shine by themselves
  if (glow > .5) { int g = int(glow + .5);
    if (g == 1) col = alb * uLO * 4.2 + col * .25; else if (g == 2) col = alb * uLC * 4.2 + col * .25; else if (g == 3) col = alb * uLM * (1.6 + 1.2 * nv) + col * .7;
    else if (g == 4) { float bar = vW.x < 5. ? 1. : .90 + .10 * smoothstep(.35, .62, abs(fract((vW.x > 18.5 ? -vW.z : vW.x) * .555) - .5)); col = alb * uCloth * bar * (vW.x < 5. ? .55 + .45 * pow(abs(G.z), 1.5) : 1.) + col * .5; } else if (g == 5) col = alb * 1.5; else if (g == 6) col = alb * uFridge * 3. + col; else if (g == 7) col = alb * uMicro * 3. + col; }
  oC = vec4(max(col, 0.), 1.);
  #endif
}`;
export function material(kind, { glass = false, inst = false, normal = 1, mips = 2.2 } = {}) {
  return new T.ShaderMaterial({ glslVersion: T.GLSL3, uniforms: U, vertexShader: COMMON + VERT, fragmentShader: COMMON + FRAG, defines: { [kind]: 1, NK: normal.toFixed(2), MIPS: mips.toFixed(1), ...(glass ? { GLASS: 1 } : {}) }, ...(glass ? { transparent: true, depthWrite: false, premultipliedAlpha: true, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor } : {}) });
}
// the plain picture: screens, paper, the board. k: brightness of its own light; 0 = lit by the room like paper
const PV = `out vec2 vU; out vec3 vW, vN; void main() { vec4 w = modelMatrix * vec4(position, 1.); vU = uv; vW = w.xyz; vN = normalize(mat3(modelMatrix) * normal); gl_Position = projectionMatrix * viewMatrix * w; }`;
const PF = `in vec2 vU; in vec3 vW, vN; uniform sampler2D map; uniform float glow, on; uniform sampler3D tPD, tPL; ${ENV} layout(location = 0) out vec4 oC;
vec3 pr(sampler3D t, vec3 n) { float h = vW.y, gz = clamp(h < .85 ? (h - .25) / .6 : h < 1.45 ? 1. + (h - .85) / .6 : 2. + (h - 1.45) / .7, 0., 3.) + .5; vec2 g = vec2(vW.x / 19., -vW.z / 38.); vec3 k = n * n, X = texture(t, vec3(g, (gz + (n.x > 0. ? 4. : 0.)) / 24.)).rgb, Y = texture(t, vec3(g, (gz + (n.z < 0. ? 12. : 8.)) / 24.)).rgb, Z = texture(t, vec3(g, (gz + (n.y > 0. ? 20. : 16.)) / 24.)).rgb; return X * X * k.x + Y * Y * k.z + Z * Z * k.y; }
void main() { vec3 n = normalize(vN); if (!gl_FrontFacing) n = -n; vec4 c = texture(map, vU); vec3 A = pr(tPL, n) * uMax.y, E = pr(tPD, n) * uMax.x * uDay + uLO * A.r + uLC * A.g + uLM * A.b; oC = vec4(c.rgb * mix(E, vec3(glow), on), 1.); }`;
export function picture(map, glow = 1, on = 1) { return new T.ShaderMaterial({ glslVersion: T.GLSL3, uniforms: { ...U, map: { value: map }, glow: { value: glow }, on: { value: on } }, vertexShader: COMMON + PV, fragmentShader: COMMON + PF }); }

// ---- the rooms' surroundings, blurred step by step
export class Rooms {
  constructor(r, zones, size = 128) {
    this.r = r; this.z = zones; for (const z of zones) { const [x0, x1, y0, y1, z0, z1] = z.b, [cx, cy, cz] = z.c; U.uZa.value.push(new T.Vector3(x0, z0, -y1)); U.uZb.value.push(new T.Vector3(x1, z1, -y0)); U.uZc.value.push(new T.Vector3(cx, cz, -cy)); U.uZl.value.push(new T.Vector4(...z.l)); }
    const o = { type: T.HalfFloatType, format: T.RGBAFormat, generateMipmaps: false, depthBuffer: false, minFilter: T.LinearFilter, magFilter: T.LinearFilter }; this.out = new T.WebGLRenderTarget(128 * 6, 128 * 7, o); this.tmp = this.out.clone(); U.tEnv.value = this.tmp.texture;
    this.cube = new T.WebGLCubeRenderTarget(size, { type: T.HalfFloatType, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter }); this.cam = new T.CubeCamera(.05, 400, this.cube); this.cam.children.forEach((c) => c.layers.set(0)); this.jobs = []; this.side = 0;
    this.m = new T.ShaderMaterial({ glslVersion: T.GLSL3, depthTest: false, depthWrite: false, uniforms: { tCube: { value: this.cube.texture }, rough: { value: 0 }, size: { value: size } }, vertexShader: 'out vec2 u; void main() { u = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: `precision highp float; in vec2 u; out vec4 o; uniform samplerCube tCube; uniform float rough, size;
      vec3 dir(vec2 p) { p = (p * 128. - 1.) / 126. * 2. - 1.; vec3 d = vec3(p.x, 1. - abs(p.x) - abs(p.y), p.y); if (d.y < 0.) d.xz = (1. - abs(d.zx)) * vec2(d.x >= 0. ? 1. : -1., d.z >= 0. ? 1. : -1.); return normalize(d); }
      void main() { vec3 N = dir(u), c = vec3(0), up = abs(N.y) < .99 ? vec3(0, 1, 0) : vec3(1, 0, 0), X = normalize(cross(up, N)), Y = cross(N, X); if (rough < .01) { o = vec4(min(textureLod(tCube, N, 0.).rgb, 24.), 1); return; }
        float w = 0., a = rough * rough; for (int i = 0; i < 48; i++) { float e = (float(i) + .5) / 48., p = float(i) * 2.399963; float ct = sqrt((1. - e) / (1. + (a * a - 1.) * e)), st = sqrt(1. - ct * ct); vec3 H = X * cos(p) * st + Y * sin(p) * st + N * ct, L = reflect(-N, H); float nl = dot(N, L); if (nl <= 0.) continue; float d = ct * ct * (a * a - 1.) + 1., pdf = a * a / (3.1416 * d * d) * .25, lod = .5 * log2(4. * 3.1416 / (48. * pdf) / (4. * 3.1416 / (6. * size * size))) + .6; c += min(textureLod(tCube, L, max(lod, 0.)).rgb, 24.) * nl; w += nl; } o = vec4(c / max(w, .001), 1); }` });
    this.q = new T.Mesh(new T.PlaneGeometry(2, 2), this.m); this.q.frustumCulled = false; this.s = new T.Scene(); this.s.add(this.q); this.c = new T.Camera();
  }
  ask() { this.again = true; }      // the light changed: go round once more
  // one side of one room at a time, so a phone never stalls. all: finish that room now
  step(scene, near, all) {
    if (!this.jobs.length) { if (!this.again) return false; this.again = false; this.jobs = this.z.map((_, i) => i); } const r = this.r, c = this.cam, tex = this.cube.texture, old = r.getRenderTarget(), ac = r.autoClear; if (!this.side) { if (near != null && this.jobs.includes(near)) this.jobs.sort((a, b) => (b === near) - (a === near)); if (c.coordinateSystem !== r.coordinateSystem) { c.coordinateSystem = r.coordinateSystem; c.updateCoordinateSystem(); } c.position.copy(U.uZc.value[this.jobs[0]]); c.updateMatrixWorld(); } const i = this.jobs[0], k = U.uMirK.value; U.uMirK.value = 0; U.tEnv.value = this.tmp.texture;
    do { tex.generateMipmaps = this.side === 5; r.setRenderTarget(this.cube, this.side); r.clear(); r.render(scene, c.children[this.side]); this.side++; } while (all && this.side < 6); U.uMirK.value = k;
    if (this.side === 6) { this.side = 0; this.jobs.shift(); r.autoClear = false; for (let l = 0; l < 6; l++) { this.m.uniforms.rough.value = l / 5; this.out.viewport.set(l * 128, i * 128, 128, 128); this.out.scissor.set(l * 128, i * 128, 128, 128); this.out.scissorTest = true; r.setRenderTarget(this.out); r.render(this.s, this.c); } }
    r.setRenderTarget(old); r.autoClear = ac; U.tEnv.value = this.out.texture; return true;
  }
}
// ---- the floor as a mirror
export class Mirror {
  constructor(r, w, h) { this.r = r; this.rt = new T.WebGLRenderTarget(w, h, { type: T.HalfFloatType, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter }); U.tMir.value = this.rt.texture; this.cam = new T.PerspectiveCamera(); this.cam.layers.set(1); }
  size(w, h) { this.rt.setSize(w, h); }
  draw(scene, cam) {
    const c = this.cam, p = new T.Vector3().setFromMatrixPosition(cam.matrixWorld), d = new T.Vector3(0, 0, -1).applyQuaternion(cam.quaternion), u = new T.Vector3(0, 1, 0).applyQuaternion(cam.quaternion); c.position.set(p.x, -p.y, p.z); c.up.set(u.x, -u.y, u.z); c.lookAt(p.x + d.x, -p.y - d.y, p.z + d.z); c.near = cam.near; c.far = cam.far; c.projectionMatrix.copy(cam.projectionMatrix); c.projectionMatrixInverse.copy(cam.projectionMatrixInverse); c.updateMatrixWorld();
    U.mMir.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse); const k = U.uMirK.value; U.uMirK.value = 0; const old = this.r.getRenderTarget(), e = U.tMir.value; U.tMir.value = null; this.r.setRenderTarget(this.rt); this.r.clear(); this.r.render(scene, c); this.r.setRenderTarget(old); U.tMir.value = e; U.uMirK.value = k;
  }
}
// ---- the sun through the south windows. Only that strip is drawn, and only when something in it moved
export class Sun {
  constructor(r) {
    this.r = r; const d = new T.DepthTexture(2048, 1024, T.UnsignedIntType); d.compareFunction = T.LessEqualCompare; d.minFilter = d.magFilter = T.LinearFilter; this.rt = new T.WebGLRenderTarget(2048, 1024, { depthTexture: d, minFilter: T.NearestFilter, magFilter: T.NearestFilter }); U.tSun.value = d;
    this.cam = new T.OrthographicCamera(-10.4, 10.4, 2.4, -2.4, .1, 30); this.cam.layers.set(2); const t = new T.Vector3(9.5, 1.1, -1.35); this.cam.position.copy(t).addScaledVector(U.uSunD.value, 12); this.cam.lookAt(t); this.cam.updateMatrixWorld(); U.mSun.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(this.cam.projectionMatrix).multiply(this.cam.matrixWorldInverse);
    this.m = new T.ShaderMaterial({ glslVersion: T.GLSL3, side: T.DoubleSide, vertexShader: 'void main() { mat4 m = modelMatrix;\n#ifdef USE_INSTANCING\nm = m * instanceMatrix;\n#endif\ngl_Position = projectionMatrix * viewMatrix * m * vec4(position.xyz, 1.); }', fragmentShader: 'precision highp float; out vec4 o; void main() { o = vec4(1); }' }); this.dirty = true;
  }
  draw(scene) { if (!this.dirty) return; this.dirty = false; const old = this.r.getRenderTarget(), t = U.tSun.value; U.tSun.value = null; scene.overrideMaterial = this.m; this.r.setRenderTarget(this.rt); this.r.clear(); this.r.render(scene, this.cam); scene.overrideMaterial = null; this.r.setRenderTarget(old); U.tSun.value = t; }
}
