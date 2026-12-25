// The courier's story: ten chapters, then work without end. A chapter is a list of steps; a step knows its goal, where to go and when it is done.
import * as THREE from 'three/webgpu';
import { Fn, vec3, float, normalWorld, positionWorld, cameraPosition, normalize, dot, abs, sin, pow, uniform } from 'three/tsl';
import { glowMat } from '../world/skyland.js';
import { U } from '../env.js';
import { REALMS } from '../world/realms.js';
import { CLAN, ALPHA } from './clans.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), P = (l) => l.map((p) => V(...p)), a = V(), b = V(), c = V(), rnd = Math.random, GOLD = [1, .72, .28];
const C = {      // every ring stands in clear air with a clear line to the next
  haven: P([[24, 42, 294], [-87, 28, 360], [-244, 22, 463], [-380, 23, 446], [-447, 25, 308], [-475, 26, 191], [-495, 26, 26], [-535, 30, -147]]),
  isles: P([[391, 138, 256], [480, 151, 181], [495, 138, 12], [425, 143, -155], [313, 179, -184], [146, 139, -143], [63, 157, -55], [-69, 158, 2]]),
  maze: P([[280, 107, 1711], [194, 50, 1920], [92, 55, 2104], [24, 85, 2326], [-20, 100, 2426], [-27, 109, 2629], [18, 82, 2714], [207, 90, 2702], [389, 103, 2647]]),
  crown: P([[-1985, 217, -1274], [-2151, 179, -1340], [-2291, 174, -1282], [-2427, 160, -1291], [-2524, 170, -1396], [-2544, 176, -1518], [-2517, 183, -1647]]),
}, BONES = P([[-2371, 28, 1837], [-1989, 20, 1707], [-2503, 15, 1653], [-2321, 20, 1404], [-2043, 49, 1396]]), EMBERS = P([[1952, 231, -1247], [2219, 259, -1172], [2433, 273, -1225], [2321, 164, -1490], [1961, 120, -1514]]);
export const CAMP = { ember: [1926, 102, -2041], moss: [1116, 146, 2015], violet: [-2358, 253, -731], pearl: [-2861, 147, 1414] };
const near = (k, d = .8) => (G) => Math.hypot(G.at.x - REALMS[k].x, G.at.z - REALMS[k].z) < REALMS[k].r * d, mid = (k, y = 190) => V(REALMS[k].x, y, REALMS[k].z), stray = (G) => G.wilds.souls.find((s) => s.clan === 'ember' && !s.realm && !s.own) || G.wilds.souls.find((s) => !s.realm && !s.own && !s.old && s.st !== 'rest') || G.wilds.souls.find((s) => !s.own && !s.old && !s.alpha);
const travel = (k) => ({ goal: `Fly to ${REALMS[k].name.replace(/\w+/g, (w) => w[0] + w.slice(1).toLowerCase())}`, at: () => mid(k), test: near(k), camp: k }), duel = (k) => ({ hunt: (G) => G.wilds.souls.find((s) => s.alpha && s.realm === k && !s.own), name: ALPHA[k], done: (G) => !!G.wilds.tamed[k] });
export const STORY = [
  { t: 'SEA LEGS', say: 'Legs first, wings after. Run to the water, then wake the old serpent.', gift: ['armor', 'Thicker scales: 10% less damage'], limit: 0, steps: [
    { goal: 'Hold Shift, or tap W twice, and run to the light', at: () => V(240, 3.4, 236), foot: 1, r: 7 }, { goal: 'Climb on Sagara with E', at: (G) => G.d.pos, test: (G) => G.st === 'ride' || G.st === 'fly' || G.st === 'takeoff' }, { goal: 'Press F to take off', test: (G) => G.st === 'fly' }, { goal: 'Fly through the rings', rings: C.haven }] },
  { t: 'LIGHT THE LAMPS', say: 'The lanterns are choked with old crystal. Break three with fire.', gift: ['breath', 'Deeper breath: 2 more shots'], limit: 0, steps: [{ goal: 'Break crystal lanterns with fire', lamps: 3 }] },
  { t: 'THE RED STRAY', say: 'One of the ember clan hunts our fishermen. Bring it down, and do not leave it there. Ride it.', gift: ['power', 'Hotter fire: 10% more damage'], limit: 1, steps: [{ hunt: stray, name: 'the red stray', done: (G) => G.won > 0 }] },
  { t: 'STORM MAIL', say: 'Medicine for the high isles, and the wind is turning. Eight rings, no dawdling.', gift: ['lungs', 'Longer wind: 25% less spent'], limit: 0, steps: [{ goal: 'Race through the rings', rings: C.isles, time: 78 }] },
  { t: 'WINGS OVER THE HAVEN', say: 'Smoke on the horizon. They come for the village, one and then two.', gift: ['armor', 'Thicker scales: 10% less damage'], limit: 2, steps: [{ goal: 'Bring down the raiders', raid: [1, 2] }] },
  { t: 'THE STONE MAZE', say: 'The moss clan sleeps in the Splinter. Their elder respects only those who can fly it.', gift: ['power', 'Hotter fire: 10% more damage'], limit: 1, steps: [travel('moss'), { goal: 'Thread the standing stones', rings: C.maze, time: 100 }, duel('moss')] },
  { t: 'WHAT THE SEA KEPT', say: 'Five couriers never came home from the Boneyard. Bring back their lamps.', gift: ['breath', 'Deeper breath: 2 more shots'], limit: 1, steps: [travel('pearl'), { goal: 'Recover the lost lamps', take: BONES }, duel('pearl')] },
  { t: 'THE MOUNTAIN THAT BITES', say: 'Our hearths are cold. Take five live embers from the mountain, and mind what it throws.', gift: ['armor', 'Thicker scales: 10% less damage'], limit: 2, steps: [travel('ember'), { goal: 'Catch the live embers', take: EMBERS }, duel('ember')] },
  { t: 'THE QUEEN OF STORMS', say: 'Purple light on the water is where lightning will land. Be somewhere else.', gift: ['power', 'Hotter fire: 10% more damage'], limit: 2, steps: [travel('violet'), { goal: 'Ride through the horns of the crown', rings: C.crown }, duel('violet')] },
  { t: 'THE OLD ONE', say: 'It was here before the islands. Four crowns fly with you now. Ask it to kneel.', gift: ['lungs', 'Longer wind: 25% less spent'], limit: 2, steps: [{ hunt: (G) => G.wilds.souls.find((s) => s.old && !s.own), name: 'the Old One', done: (G) => G.me.old || G.herd().some((s) => s.old) }] },
];
const JOBS = [      // after the story: something to do every time you look up
  () => { const k = ['ember', 'moss', 'violet', 'pearl'][Math.floor(rnd() * 4)], n = 2 + Math.floor(rnd() * 2); return { t: 'BOUNTY', say: `Outlaws of the ${CLAN[k].name.toLowerCase()} clan. The village pays well.`, limit: 3, steps: [{ goal: `Bring down the ${CLAN[k].name.toLowerCase()} outlaws`, raid: n > 2 ? [1, 2] : [2], clan: k }] }; },
  () => { const r = rnd() < .5 ? C.isles : C.haven, l = rnd() < .5 ? r : [...r].reverse(); return { t: 'EXPRESS', say: 'A letter that cannot wait.', limit: 1, steps: [{ goal: 'Race through the rings', rings: l, time: r === C.isles ? 66 : 68 }] }; },
  () => { const m = rnd() < .5; return { t: m ? 'SALVAGE' : 'EMBER RUN', say: m ? 'Another wreck in the Boneyard.' : 'The hearths are low again.', limit: 2, steps: [travel(m ? 'pearl' : 'ember'), { goal: m ? 'Recover the lost lamps' : 'Catch the live embers', take: m ? BONES : EMBERS }] }; },
  () => { const m = rnd() < .5; return { t: 'THE LONG RUN', say: m ? 'The maze, against the clock.' : 'The crown, against the clock.', limit: 2, steps: [travel(m ? 'moss' : 'violet'), { goal: 'Race through the rings', rings: m ? C.maze : C.crown, time: m ? 82 : 52 }] }; },
];
export class Quests {
  constructor(G, scene, W) {
    Object.assign(this, { G, i: 0, k: 0, n: 0, t: 0, wait: 3, clock: 0, live: false, left: 0, renown: 0, wave: 0, way: null, job: null, camp: null, last: -1 });
    this.lit = uniform(1); const mat = (dim) => glowMat(W.q, () => { const f = abs(dot(normalize(normalWorld), normalize(cameraPosition.sub(positionWorld)))), s = sin(positionWorld.y.mul(.5).add(positionWorld.x.mul(.3)).sub(U.time.mul(4))).mul(.2).add(.8); return vec3(1, .66, .22).mul(pow(f, 1.6).mul(.7).add(.3)).mul(s).mul(float(dim)); }), geo = new THREE.TorusGeometry(12, .62, 8, 56);
    this.rings = [1.1, .42, .2].map((d) => { const o = new THREE.Mesh(geo, mat(d)); o.renderOrder = 9; o.visible = false; scene.add(o); return o; });
  }
  get ch() { return this.i < STORY.length ? STORY[this.i] : this.job ??= this.draw(); }
  get step() { return this.ch.steps[this.k]; }
  draw() { let j; do j = Math.floor(rnd() * JOBS.length); while (j === this.last); this.last = j; return JOBS[j](); }
  skip() { if (this.i < STORY.length) { this.G.note('Finish the story first'); return; } this.job = null; this.begin(0); this.brief(); }
  begin(k) { this.k = k; this.n = 0; this.clock = 0; this.wave = 0; this.gap = 2; this.took = null; this.lamp0 = this.G.blasts.got; this.t = 0; }
  brief() { const h = this.ch; this.G.title(h.t, this.i < STORY.length ? `Chapter ${this.i + 1} of ${STORY.length}` : 'Work for a courier'); this.G.snd?.swell(); this.sayT = 14; }
  // ---- what the rest of the game asks and tells
  goal() {
    const s = this.step, G = this.G; if (this.wait > 0 || !s) return null; if (s.hunt) { const q = this.mark; return !q ? `Find ${s.name}` : q.st === 'down' ? 'It is down! Reach the light and press E to ride it' : q.st === 'fall' ? 'It falls! Follow it down' : `Bring down ${s.name}`; } void G; return s.goal;
  }
  count() { const s = this.step; if (this.wait > 0 || !s) return ''; const m = s.rings?.length || s.lamps || s.take?.length || s.raid?.reduce((x, y) => x + y, 0); return m ? `${Math.min(this.n, m)} / ${m}` : ''; }
  time() { return this.step?.time && this.clock > 0 && this.wait <= 0 ? Math.max(0, this.step.time - this.clock) : null; }
  fell(s) { const q = this.step; if (q?.raid && this.wait <= 0 && s.job) { this.n++; s.job = 0; } }
  died() { if (this.step?.time) { this.n = 0; this.clock = 0; } }
  next() {
    const h = this.ch, G = this.G; if (this.k + 1 < h.steps.length) { this.begin(this.k + 1); G.snd?.chime(3 + this.k); return; }
    G.wilds.only = null; G.me.hp = G.me.max; G.rhp = 100; G.wind = 100; const story = this.i < STORY.length; if (story) { this.grant(h.gift); G.title(h.t === 'THE OLD ONE' ? 'THE SKY IS YOURS' : 'CHAPTER COMPLETE', h.gift[1]); this.i++; } else { this.renown++; this.job = null; G.power = Math.min(2, G.power + .02); G.title('WORK WELL DONE', `Renown ${this.renown}. Your fire burns a little hotter`); } G.snd?.victory(); G.breath = G.bmax; this.wait = 6; this.begin(0); G.save();
  }
  grant([k]) { const G = this.G; if (k === 'armor') G.armor *= .9; else if (k === 'breath') G.bmax += 2; else if (k === 'power') G.power += .1; else if (k === 'lungs') G.lungs *= 1.25; }
  restore(i, renown) { this.i = Math.max(0, Math.min(STORY.length, i | 0)); this.renown = Math.max(0, renown | 0); const p = this.G.power; for (let k = 0; k < this.i; k++) this.grant(STORY[k].gift); this.G.power = p; this.begin(0); }
  pick(p, r) { a.copy(this.p0 || p); b.copy(p).sub(a); const L = b.length(); return (q) => { const t = L > .01 && L < 60 ? Math.max(0, Math.min(1, c.copy(q).sub(a).dot(b) / (L * L))) : 1; return c.copy(a).addScaledVector(b, t).distanceTo(q) < r; }; }
  update(dt) {
    const G = this.G, W = G.wilds, on = G.r.ride > .5, p = G.at = on ? G.d.pos : G.r.pos; this.way = null; for (const o of this.rings) o.visible = false; const h = this.ch, s = this.step; this.sayT = (this.sayT || 0) - dt; W.limit = this.wait > 0 ? Math.min(1, h.limit) : h.limit; W.wild = this.i > 5; W.only = null; this.mark = null;
    if (this.wait > 0) { if (dt > 0 && G.st !== 'dead' && !G.card) this.wait -= dt; if (this.wait <= 0) this.brief(); this.p0 = null; return; }
    this.t += dt; const hit = this.pick(p, s.r || 14), Z = G.cam;
    if (s.rings) {
      const R = s.rings, q = R[this.n]; W.wild = false; if (s.time && this.clock > 0) { this.clock += dt; if (this.clock > s.time && this.n < R.length) { this.n = 0; this.clock = 0; G.title('TOO SLOW', 'The run starts again at the first ring'); G.snd?.hurt(); } }
      if (q) { this.way = q; for (let i = 0; i < 3; i++) { const o = this.rings[i], u = R[this.n + i]; if (!u) break; o.visible = true; o.position.copy(u); const f = R[this.n + i - 1] || p, e = R[this.n + i + 1] || u; c.copy(e).sub(f); if (c.lengthSq() < 1) c.set(0, 0, 1); o.lookAt(b.copy(u).add(c)); const k = 1 + (i ? 0 : .04 * Math.sin(this.t * 5)); o.scale.setScalar(k); } if (on && G.st === 'fly' && this.pick(p, 14.5)(q)) { this.n++; if (this.n === 1 && s.time) this.clock = .01; G.snd?.chime(this.n); G.wind = Math.min(100, G.wind + 16); G.fx2(q, GOLD); if (this.n >= R.length) this.next(); } }
    } else if (s.take) {
      this.took ??= s.take.map(() => 0); let best = null, m = 1e9; s.take.forEach((q, i) => { if (this.took[i]) return; const D = q.distanceTo(p); if (D < m) { m = D; best = q; } if (q.distanceTo(Z) < 1300) { const y = q.y + Math.sin(this.t * 1.7 + i) * .8, z = Math.max(1, q.distanceTo(Z) / 160); G.blasts.put(q.x, y, q.z, 15 * z, .55, .34, .10); G.blasts.put(q.x, y, q.z, (7 + Math.sin(this.t * 5 + i)) * z, 1, .82, .45, 2); G.blasts.put(q.x, y, q.z, 9 * z, .5, .36, .14, 1); } if (this.pick(p, 24)(q)) { this.took[i] = 1; this.n++; G.snd?.chime(this.n + 1); G.fx2(q, GOLD); } }); this.way = best; if (this.n >= s.take.length) this.next();
    } else if (s.lamps) { this.n = G.blasts.got - this.lamp0; let m = 1e9; for (const q of G.blasts.T) if (q.on) { const D = q.p.distanceTo(p); if (D < m) { m = D; this.way = q.p; } } if (this.n >= s.lamps || G.blasts.got >= G.blasts.total) this.next(); }
    else if (s.raid) {
      const mine = W.souls.filter((q) => q.job && !q.own), need = s.raid.slice(0, this.wave).reduce((x, y) => x + y, 0), up = mine.filter((q) => q.st === 'hunt' || q.st === 'alert'); W.quiet = true; for (const q of mine) if (q.st === 'patrol') q.job = 0;
      if (this.n >= s.raid.reduce((x, y) => x + y, 0)) { this.next(); return; } if (G.st === 'fly' && !up.length && (this.gap -= dt) < 0) { const n = this.n < need ? need - this.n : s.raid[this.wave]; for (const q of W.hunters) if (!q.job && !(q.sore > 0)) W.rout(q, 40); if (W.raid(G, s.clan, n)) { if (this.n >= need) this.wave++; this.gap = 4; } else { this.gap = 5; if (this.i >= STORY.length) this.skip(); } } let m = 1e9; for (const q of up) { const D = q.pos.distanceTo(p); if (D < m) { m = D; this.way = q.pos; } } if (!up.length && G.st === 'walk') this.way = G.L ? null : G.d.pos;
    } else if (s.hunt) {
      if (s.done(G)) { this.next(); return; } let q = this.mark = this.hold && !this.hold.own && s.name === this.who ? this.hold : s.hunt(G); this.hold = q; this.who = s.name; if (!q) { this.next(); return; } W.only = q; W.wild = false; this.way = q.pos; const D = q.pos.distanceTo(p); if (G.st === 'fly' && q.st === 'patrol' && D < (q.old ? 460 : 330) && W.peace <= 0) W.alarm(q, G, 0, true);
    } else { const q = s.at?.(G); if (q) { this.way = q; if (s.foot) { const g = 1 + .1 * Math.sin(this.t * 4); G.blasts.put(q.x, q.y + 40, q.z, 5, .55, .38, .13, 0, 0, 110, 0); G.blasts.put(q.x, q.y + .8, q.z, 7 * g, .6, .42, .16, 1); } } if (s.test ? s.test(G) : hit(q)) { if (s.camp) { this.camp = s.camp; } if (s.foot) { G.snd?.chime(2); G.fx2(q, GOLD); } this.next(); } }
    (this.p0 ??= V()).copy(p);
  }
}
