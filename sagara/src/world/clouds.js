// Volumetrics marched in one half-resolution pass: cumulus layer you can fly through, volcano plume, sea mist with light shafts.
import { Fn, vec2, vec3, vec4, float, max, min, mix, smoothstep, exp, Loop, If, Break, dot, abs, sqrt, pow, fract, sin, screenCoordinate, floor, normalize, length, clamp } from 'three/tsl';
import { U, T, CLOUD0, CLOUD1, weather, texture3Dlod, phaseHG, sky, landShadow, cloudShadow, hash2 } from '../env.js';

const VENT = vec3(230, 350, -470);
const plume = (p) => { const h = p.y.sub(VENT.y).div(420), w = vec2(U.wind.x, U.wind.y).mul(h.mul(h).mul(330).add(h.mul(90))), d = p.xz.sub(VENT.xz.add(w)), r = h.mul(150).add(26), q = p.mul(.0085).sub(vec3(U.time.mul(.012), U.time.mul(.045), 0)); return smoothstep(1, .15, length(d).div(r)).mul(smoothstep(-.02, .06, h)).mul(smoothstep(1.35, .5, h)).mul(smoothstep(.30, .72, texture3Dlod(q).r.add(texture3Dlod(q.mul(2.7)).g.mul(.25)))).mul(1.1); };
const cumulus = (p, fine) => {
  const h = p.y.sub(CLOUD0).div(CLOUD1 - CLOUD0), th = float(1).sub(U.cover), c0 = smoothstep(th, th.add(.24), weather(p.xz)), c = c0.mul(smoothstep(.16, .52, c0)), prof = smoothstep(0, .10, h).mul(smoothstep(c.mul(.8).add(.22), c.mul(.35).add(.05), h));
  const w = vec3(U.wind.x, 0, U.wind.y).mul(U.time.mul(5)), q = p.add(w), qr = vec3(q.x.mul(.8).sub(q.z.mul(.6)), q.y, q.x.mul(.6).add(q.z.mul(.8))), b = mix(texture3Dlod(q.mul(1 / 1270)).r, texture3Dlod(qr.mul(1 / 390)).r, .5).sub(.5).mul(1.45).add(.5), base = clamp(b.sub(float(1).sub(prof.mul(c.mul(.72).add(.26)))).div(max(prof, .05)), 0, 1).mul(prof);
  if (!fine) return base; const det = texture3Dlod(q.mul(1 / 96).add(vec3(0, U.time.mul(-.006), 0))).g; return clamp(base.sub(det.mul(.36).mul(base.oneMinus())), 0, 1);
};
const dens = (p, fine) => cumulus(p, fine).mul(.040);
export const ign = (p) => fract(float(52.9829189).mul(fract(dot(p, vec2(.06711056, .00583715)))));
export function volumetrics(dir, dist, q) {
  const body = Fn(() => {
    const o = U.camPos, jit = fract(ign(screenCoordinate.xy.floor()).add(U.frame.mul(.61803399))), S = U.sunDir, cs = dot(dir, S), Tm = float(1).toVar(), Lm = vec3(0).toVar();
    const amb = sky(vec3(.12, .98, .1)).mul(2.6).add(sky(normalize(vec3(dir.x, .12, dir.z))).mul(.9)).toVar(), sun = U.sunCol.mul(1.0);
    // --- sea mist: height fog lit through the land-shadow field, which gives shafts behind peaks and stacks
    const mEnd = min(dist, 2600), ph = phaseHG(cs, .72).mul(.8).add(phaseHG(cs, 0).mul(.35)), prev = float(0).toVar(), nM = q.mistSteps;
    Loop(nM, ({ i }) => {
      const f = float(i).add(jit).div(nM), t = f.mul(f).mul(mEnd), dt = float(2).mul(f).div(nM).mul(mEnd), p = o.add(dir.mul(t)), hh = max(p.y, 0), bank = texture3Dlod(vec3(p.x, p.y.mul(2.2), p.z).mul(.0032).add(vec3(U.time.mul(.004), 0, U.time.mul(.002)))).b;
      const d = exp(hh.div(-24)).mul(smoothstep(.36, .74, bank)).mul(5.2e-4).add(exp(hh.div(-190)).mul(1.05e-4)).mul(U.mist), a = exp(d.mul(dt).negate()), sh = landShadow(p).mul(mix(.25, 1, cloudShadow(p)));
      Lm.addAssign(Tm.mul(a.oneMinus()).mul(sun.mul(ph).mul(sh).mul(1.15).add(amb.mul(.20)))); Tm.mulAssign(a);
    });
    // --- cloud slab
    const inv = float(1).div(dir.y.abs().lessThan(1e-4).select(float(1e-4), dir.y)), a = float(CLOUD0).sub(o.y).mul(inv), b = float(CLOUD1 + 130).sub(o.y).mul(inv), t0 = max(min(a, b), 0).toVar(), t1 = min(min(max(a, b), dist), 9000).toVar();
    If(t1.greaterThan(t0), () => {
      const n = q.cloudSteps, len = t1.sub(t0), k = clamp(len.div(2600), 0, 1), pc = phaseHG(cs, .82).mul(.55).add(phaseHG(cs, -.22).mul(.35)).add(phaseHG(cs, .35).mul(.5)), Tc = float(1).toVar(), Lc = vec3(0).toVar(), dw = float(0).toVar(), ww = float(0).toVar();
      Loop(n, ({ i }) => {
        const f = float(i).add(jit).div(n), g = mix(f, f.mul(f), k), t = t0.add(g.mul(len)), dt = mix(float(1), f.mul(2), k).mul(len).div(n), p = o.add(dir.mul(t)), pl = plume(p), d = dens(p, true).add(pl.mul(.020)).toVar();
        If(d.greaterThan(1e-5), () => {
          const od = float(0).toVar(); for (const [s, l] of [[14, 22], [46, 44], [110, 90], [230, 150]].slice(0, q.cloudLight)) od.addAssign(dens(p.add(S.mul(s)), false).add(plume(p.add(S.mul(s))).mul(.016)).mul(l));
          const beer = exp(od.negate()).mul(pc).add(exp(od.mul(-.22)).mul(.055)), powder = float(1).sub(exp(d.mul(-90))).mul(.55).add(.45), hh = clamp(p.y.sub(CLOUD0).div(CLOUD1 - CLOUD0), 0, 1), dark = mix(1, .30, smoothstep(0, .02, pl.mul(.02))).mul(mix(1, .5, U.storm));
          const st = exp(d.mul(dt).negate()), li = sun.mul(landShadow(p)).mul(beer).mul(powder).mul(3.1).add(amb.mul(mix(.10, .30, hh))).mul(dark), fade = exp(t.div(-5200)), wgt = Tc.mul(st.oneMinus());
          Lc.addAssign(li.mul(wgt)); dw.addAssign(t.mul(wgt)); ww.addAssign(wgt); Tc.mulAssign(st);
        }); If(Tc.lessThan(.01), () => { Break(); });
      });
      const md = dw.div(max(ww, 1e-4)), hz = float(1).sub(exp(md.mul(U.haze.mul(.55).add(.7)).mul(-7.5e-5))), hd = sky(normalize(vec3(dir.x, max(dir.y, .02), dir.z)));
      Lm.addAssign(Tm.mul(mix(Lc, hd.mul(Tc.oneMinus()), hz))); Tm.mulAssign(Tc);
    });
    return vec4(Lm, Tm);
  }); return body();
}
export const stars = (d) => { const c = d.mul(130), i = floor(c), f = fract(c).sub(.5), h = fract(sin(dot(i, vec3(127.1, 311.7, 74.7))).mul(43758.5453)), s = smoothstep(.30, .0, length(f)).mul(smoothstep(.9935, 1, h)).mul(smoothstep(.02, .3, d.y)), cs = dot(d, U.sunDir), disc = smoothstep(.99985, .99993, cs).mul(max(U.sunCol, vec3(.02))).mul(mix(28, 3.2, U.night)).mul(U.storm.oneMinus()), halo = pow(max(cs, 0), 900).mul(.10).mul(U.night); return vec3(s).mul(.10).mul(U.night).add(disc).add(U.sunCol.mul(halo)); };
