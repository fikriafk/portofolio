// Frame graph: scene (MRT) -> AO -> half-res volumetrics -> composite -> TRAA -> depth of field -> bloom -> AgX + grade
import * as THREE from 'three/webgpu';
import { pass, mrt, output, velocity, normalView, packNormalToRGB, unpackRGBToNormal, sample, screenUV, vec2, vec3, vec4, float, mix, max, min, smoothstep, exp, Fn, dot, normalize, uniform, renderOutput, rtt, convertToTexture, pow, abs, fract, sin, clamp, perspectiveDepthToViewZ, luminance, screenCoordinate, floor, Loop, If } from 'three/tsl';
import { traa } from 'three/addons/tsl/display/TRAANode.js';
import { ao } from 'three/addons/tsl/display/GTAONode.js';
import { bloom } from 'three/addons/tsl/display/BloomNode.js';
import { dof } from 'three/addons/tsl/display/DepthOfFieldNode.js';
import { U, sky } from './env.js';
import { volumetrics, stars } from './world/clouds.js';

export function makePost(renderer, scene, camera, q) {
  const rp = new THREE.RenderPipeline(renderer); rp.outputColorTransform = false;
  const full = q.taa || q.ao, sp = pass(scene, camera, { samples: q.msaa || 0 }); if (full) { const M = mrt({ output, normal: vec4(packNormalToRGB(normalView), 1), velocity }); M.setBlendMode('normal', new THREE.BlendMode(THREE.MaterialBlending)); sp.setMRT(M);
  sp.getTexture('normal').type = THREE.UnsignedByteType; const v = sp.getTexture('velocity'); v.type = THREE.HalfFloatType; v.format = THREE.RGFormat; }
  const col = sp.getTextureNode('output'), dep = sp.getTextureNode('depth'), vel = full && sp.getTextureNode('velocity');
  const E = { invP: uniform(new THREE.Matrix4()), camW: uniform(new THREE.Matrix4()), exposure: uniform(1), focus: uniform(8), range: uniform(400), bokeh: uniform(0), speed: uniform(0), flash: uniform(0) };
  const worldAt = (uv, d) => { const ndc = vec3(uv.x.mul(2).sub(1), uv.y.oneMinus().mul(2).sub(1), renderer.coordinateSystem === THREE.WebGPUCoordinateSystem ? d : d.mul(2).sub(1)), p = E.invP.mul(vec4(ndc, 1)); return E.camW.mul(vec4(p.xyz.div(p.w), 1)).xyz; };
  const rays = (uv) => { const d = dep.sample(uv).r, w = worldAt(uv, min(d, .99999)), bg = d.greaterThan(.99999), dir = normalize(w.sub(U.camPos)); return { d, bg, dir, dist: bg.select(float(40000), w.distance(U.camPos)), w }; };
  // half-resolution clouds, plume, sea mist and shafts
  const volNode = rtt(Fn(() => { const r = rays(screenUV); return volumetrics(r.dir, r.dist, q); })(), null, null, { type: THREE.HalfFloatType }); volNode.setResolutionScale?.(q.volScale);
  let aoN = null; if (q.ao) { const nrm = sample((uv) => unpackRGBToNormal(sp.getTextureNode('normal').sample(uv).rgb)); aoN = ao(dep, nrm, camera); aoN.resolutionScale = q.ao; aoN.radius.value = 1.6; aoN.scale.value = 1.25; aoN.samples.value = 12; aoN.useTemporalFiltering = true; }
  const comp = Fn(() => {
    const r = rays(screenUV), c = col.sample(screenUV).rgb.toVar();
    if (aoN) { const a = aoN.getTextureNode().sample(screenUV).r, near = smoothstep(260, 90, r.dist), lit = smoothstep(.4, 3, luminance(c).mul(E.exposure)); c.mulAssign(mix(1, a, near.mul(mix(.95, .45, lit)))); }
    // chromatic aerial perspective, in-scatter colour comes from the sky itself
    const hd = normalize(vec3(r.dir.x, max(r.dir.y, .012), r.dir.z)), hf = exp(max(U.camPos.y.add(r.w.y).mul(.5), 0).div(-1400)), od = r.dist.mul(hf), Tr = exp(vec3(5.8e-6, 13.5e-6, 33.1e-6).mul(2.0).add(vec3(2.4e-5).mul(U.haze)).add(vec3(1.6e-4).mul(U.storm)).mul(od).negate());
    const land = c.mul(Tr).add(sky(hd).mul(Tr.oneMinus()).mul(.92)), sk = sky(r.dir).add(stars(r.dir)); c.assign(mix(land, sk, r.bg.select(float(1), 0)));
    const vv = volNode.sample(screenUV); return vec4(min(c.mul(vv.a).add(vv.rgb), vec3(float(60).div(E.exposure))), 1);
  })();
  let node = convertToTexture(comp, null, null, { type: THREE.HalfFloatType }); let T_ = null;
  if (q.taa) node = T_ = traa(node, dep, vel, camera);
  if (q.dof) { const vz = perspectiveDepthToViewZ(dep.sample(screenUV).r, uniform(camera.near), uniform(camera.far)); node = dof(node, vz, E.focus, E.range, E.bokeh); }
  const tex = convertToTexture(node, null, null, { type: THREE.HalfFloatType });
  const bl = q.bloom ? bloom(tex.mul(E.exposure), .16, .72, 1.35) : null;
  const fin = Fn(() => {
    const uv = screenUV, cc = uv.sub(.5), r2 = dot(cc, cc); let c = tex.sample(uv).rgb.mul(E.exposure); if (bl) c = c.add(bl.rgb);
    if (q.sharp) { const e = vec2(1).div(vec2(tex.size())), s = tex.sample(uv.add(vec2(e.x, 0))).rgb.add(tex.sample(uv.sub(vec2(e.x, 0))).rgb).add(tex.sample(uv.add(vec2(0, e.y))).rgb).add(tex.sample(uv.sub(vec2(0, e.y))).rgb).mul(.25).mul(E.exposure); c = max(c.add(clamp(c.sub(s), -.25, .25).mul(.35)), 0); }
    c = c.mul(float(1).sub(r2.mul(.62))).add(E.flash);
    let o = renderOutput(vec4(c, 1), THREE.AgXToneMapping, THREE.SRGBColorSpace).rgb;
    const l = luminance(o), nk = U.night.mul(smoothstep(.12, .02, o.r.sub(o.b))); o = mix(vec3(l), o, mix(1.16, .62, nk)); o = mix(o, vec3(l).mul(vec3(.80, .98, 1.28)), nk.mul(.42)); o = mix(o, o.mul(o).mul(float(3).sub(o.mul(2))), .55);                    // punchy look over AgX base
    const g = fract(sin(dot(screenCoordinate.xy.add(U.frame.mul(5.3)), vec2(12.9898, 78.233))).mul(43758.5)).sub(.5); return vec4(o.add(g.mul(.014)), 1);
  })();
  rp.outputNode = fin;
  return { rp, E, sp, taa: T_, render() { camera.updateMatrixWorld(); E.invP.value.copy(camera.projectionMatrixInverse); E.camW.value.copy(camera.matrixWorld); U.camPos.value.setFromMatrixPosition(camera.matrixWorld); rp.render(); } };
}
