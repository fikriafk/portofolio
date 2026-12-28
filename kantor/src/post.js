// The picture is drawn in high range, windows bleed a little light, then it is developed like film.
import * as T from 'three';
const V = 'out vec2 u; void main() { u = uv; gl_Position = vec4(position.xy, 0., 1.); }', H = 'precision highp float; in vec2 u; layout(location = 0) out vec4 o;';
const mat = (f, un) => new T.ShaderMaterial({ glslVersion: T.GLSL3, depthTest: false, depthWrite: false, toneMapped: false, uniforms: un, vertexShader: V, fragmentShader: H + f });
export class Post {
  constructor(r, { samples = 4, levels = 5 } = {}) {
    this.r = r; this.n = levels; const o = { type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter }; this.rt = new T.WebGLRenderTarget(8, 8, { ...o, samples, generateMipmaps: false }); this.b = Array.from({ length: levels }, () => new T.WebGLRenderTarget(8, 8, { ...o, depthBuffer: false }));
    this.down = mat(`uniform sampler2D t; uniform vec2 p; uniform float first; vec3 g(vec2 d) { vec3 c = min(texture(t, u + d * p).rgb, 30.); return first > .5 ? c * smoothstep(.75, 2.2, max(c.r, max(c.g, c.b))) : c; }
      void main() { vec3 a = g(vec2(0)) * .125; a += (g(vec2(-1, -1)) + g(vec2(1, -1)) + g(vec2(-1, 1)) + g(vec2(1, 1))) * .125; a += (g(vec2(-2, 0)) + g(vec2(2, 0)) + g(vec2(0, -2)) + g(vec2(0, 2))) * .0625; a += (g(vec2(-2, -2)) + g(vec2(2, -2)) + g(vec2(-2, 2)) + g(vec2(2, 2))) * .03125; o = vec4(a, 1.); }`, { t: { value: null }, p: { value: new T.Vector2() }, first: { value: 0 } });
    this.up = mat(`uniform sampler2D t; uniform vec2 p; uniform float k; vec3 g(vec2 d) { return texture(t, u + d * p).rgb; } void main() { o = vec4((g(vec2(0)) * 4. + (g(vec2(1, 0)) + g(vec2(-1, 0)) + g(vec2(0, 1)) + g(vec2(0, -1))) * 2. + g(vec2(1, 1)) + g(vec2(-1, 1)) + g(vec2(1, -1)) + g(vec2(-1, -1))) / 16. * k, 1.); }`, { t: { value: null }, p: { value: new T.Vector2() }, k: { value: 1 } }); this.up.blending = T.AdditiveBlending; this.up.transparent = true;
    this.fin = mat(`uniform sampler2D t, b; uniform float ex, bl, vg, blur; uniform vec2 px; uniform float time;
      vec3 curve(vec3 x) { vec3 a = x * x, b = a * a; return 15.5 * b * a - 40.14 * b * x + 31.96 * b - 6.868 * a * x + .4298 * a + .1191 * x - .00232; }
      vec3 film(vec3 c) { const mat3 I = mat3(.856627153315983, .137318972929847, .11189821299995, .0951212405381588, .761241990602591, .0767994186031903, .0482516061458583, .101439036467562, .811302368396859), O = mat3(1.1271005818144368, -.1413297634984383, -.14132976349843826, -.11060664309660323, 1.157823702216272, -.11060664309660294, -.016493938717834573, -.016493938717834257, 1.2519364065950405);
        const mat3 A = mat3(.6274, .0691, .0164, .3293, .9195, .0880, .0433, .0113, .8956), B = mat3(1.6605, -.1246, -.0182, -.5876, 1.1329, -.1006, -.0728, -.0083, 1.1187); c = I * (A * c); c = clamp((log2(max(c, 1e-10)) + 12.47393) / 16.5, 0., 1.); c = curve(c);
        float l = dot(c, vec3(.2126, .7152, .0722)); c = pow(max(c, 0.), vec3(1.22)); l = dot(c, vec3(.2126, .7152, .0722)); c = l + (c - l) * 1.16; return clamp(B * pow(max(O * c, 0.), vec3(2.2)), 0., 1.); }
      void main() { vec3 c = texture(t, u).rgb; if (blur > 0.) { vec3 s = c; for (int i = 0; i < 12; i++) { float a = float(i) * 2.4; s += texture(t, u + vec2(cos(a), sin(a)) * sqrt(float(i) / 12.) * blur * px * 9.).rgb; } c = s / 13.; } c = mix(c, texture(b, u).rgb, bl); c *= ex; vec2 q = u - .5; c *= 1. - vg * dot(q, q); c = film(c); c = mix(c * 12.92, 1.055 * pow(c, vec3(1. / 2.4)) - .055, step(.0031308, c)); float n = fract(52.9829189 * fract(dot(gl_FragCoord.xy + time, vec2(.06711056, .00583715)))); o = vec4(c + (n - .5) / 170., 1.); }`, { t: { value: this.rt.texture }, b: { value: this.b[0].texture }, ex: { value: 1 }, bl: { value: .075 }, vg: { value: .55 }, blur: { value: 0 }, px: { value: new T.Vector2() }, time: { value: 0 } });
    this.q = new T.Mesh(new T.PlaneGeometry(2, 2)); this.q.frustumCulled = false; this.s = new T.Scene(); this.s.add(this.q); this.c = new T.Camera();
  }
  size(w, h) { this.rt.setSize(w, h); this.fin.uniforms.px.value.set(1 / w, 1 / h); let x = w, y = h; for (const b of this.b) { x = Math.max(2, x >> 1); y = Math.max(2, y >> 1); b.setSize(x, y); } }
  pass(m, to) { this.q.material = m; this.r.setRenderTarget(to); this.r.render(this.s, this.c); }
  draw(scene, cam) {
    const r = this.r, B = this.b; r.setRenderTarget(this.rt); r.clear(); r.render(scene, cam); r.autoClear = false; let s = this.rt;
    for (let i = 0; i < B.length; i++) { const d = this.down.uniforms; d.t.value = s.texture; d.p.value.set(1 / s.width, 1 / s.height); d.first.value = i ? 0 : 1; this.pass(this.down, B[i]); s = B[i]; }
    for (let i = B.length - 1; i > 0; i--) { const p = this.up.uniforms; p.t.value = B[i].texture; p.p.value.set(1 / B[i].width, 1 / B[i].height); p.k.value = .85; this.pass(this.up, B[i - 1]); }
    this.pass(this.fin, null); r.autoClear = true;
  }
}
