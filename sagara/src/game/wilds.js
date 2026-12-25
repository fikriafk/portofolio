// Wild clans. Every dragon in the world is a soul with a home, a temper and health; the nearest few borrow a body to be seen in.
import * as THREE from 'three/webgpu';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { Dragon } from '../heroes/dragon.js';
import { damp, clamp, smooth } from '../heroes/legs.js';
import { height as land } from '../world/terrain.js';
import { REALMS } from '../world/realms.js';
import { CLAN, NAMES, ALPHA } from './clans.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a)), a = V(), b = V(), c = V(), e_ = V(), hit = V(), UP = V(0, 1, 0), rnd = Math.random, BODIES = 9;
const AIR = { patrol: 1, alert: 1, hunt: 1, ally: 1, fall: 1 };
export class Wilds {
  static async load(scene, W, snd, url) { const g = (await new GLTFLoader().loadAsync(url)).scene; return new Wilds(scene, W, snd, g); }
  constructor(scene, W, snd, g) {
    Object.assign(this, { W, snd, souls: [], tamed: {}, peace: 20, raidT: 26, raids: 0, n: 0, limit: 1, quiet: false, only: null, wild: false, eye: V() }); const top = (x, z, n) => { const y = this.gy ?? 1e9, t = W.sky.topAt(x, z, y), h = land(x, z); n && n.set(0, 1, 0); return Math.max(t, h, -1.4); };
    this.bodies = Array.from({ length: BODIES + 1 }, (_, i) => { const d = new Dragon(scene, clone(g), top, { tint: CLAN[i === BODIES ? 'old' : 'ember'].tint, S: i === BODIES ? 6.2 : 1 }); d.fly = d.open = 1; d.legW = 0; d.phase = i * 1.7; d.g.visible = false; d.soul = null; return d; });
    let u = 0; const add = (clan, x, y, z, r, o = {}) => { const C = CLAN[clan], hp = o.alpha ? { ember: 360, moss: 380, violet: 290, pearl: 300 }[clan] : o.old ? 1200 : Math.round(C.hp * .85), s = { clan, nm: null, S: o.alpha ? 1.25 : .9 + rnd() * .16, hp, max: hp, alpha: !!o.alpha, own: false, old: !!o.old, realm: o.realm, home: V(x, y, z), r, h: o.h ?? 16, u: u += 2.4, pos: V(x, y, z), vel: V(0, 0, 12), yaw: 0, g: 0, v: 20, yr: 0, spin: 0, st: 'patrol', t: 0, m: 'chase', mt: 0, cd: 2 + rnd() * 3, shots: 0, raid: 0, bd: V(), b: null, i: this.souls.length, look: 0 }; if (o.old) s.S = 6.2; this.path(s, s.u, s.pos); this.souls.push(s); return s; };
    for (const k of ['ember', 'moss', 'violet', 'pearl']) { const R = REALMS[k], H = { ember: 230, moss: 190, violet: 250, pearl: 150 }[k]; for (let i = 0; i < 5; i++) { const t = i * 1.257 + .5, d = R.r * (.45 + .12 * (i % 3)); add(k, R.x + Math.cos(t) * d, H + (i % 3) * 38 - 20, R.z + Math.sin(t) * d, 130 + i * 18, { realm: k }); } add(k, R.x, H + 210, R.z, 330, { alpha: true, realm: k, h: 24 }); }
    // strays that already hunt the haven's sky
    add('ember', -60, 110, 250, 190); add('violet', -90, 150, 210, 230); add('moss', -150, 210, 60, 180); add('pearl', 60, 150, 170, 240);
    this.old = add('old', REALMS.violet.x, 500, REALMS.violet.z, 520, { old: true, h: 40 });
    for (const [n, clan] of [['isleA', 'moss'], ['isleB', 'violet']]) { const I = W.sky.isles.find((i) => i.n === n), s = add(clan, I.x + .15 * I.R, 0, I.z + .3 * I.R, 120); s.home.y = I.y + 60; s.pos.set(I.x + (n === 'isleA' ? .1 : -.1) * I.R, 0, I.z + .3 * I.R); s.pos.y = W.sky.topAt(s.pos.x, s.pos.z, 1e9) + 1.86; s.yaw = n === 'isleA' ? .6 : 2.4; s.st = 'rest'; }
  }
  // ---- queries the rest of the game asks
  get list() { return this.souls; }
  get rest() { return this.souls.filter((s) => s.b && (s.st === 'rest' || s.st === 'down' && !s.wet || s.st === 'hurt' && !s.wet)); }
  get hunters() { return this.souls.filter((s) => !s.own && (s.st === 'hunt' || s.st === 'alert')); }
  downed(p, r) { let o = null, m = r; for (const s of this.souls) if (s.st === 'down') { const d = Math.hypot(s.pos.x - p.x, (s.pos.y - p.y) * .7, s.pos.z - p.z) - s.S * 1.5; if (d < m) { m = d; o = s; } } return o; }
  ground(p) { const t = this.W.sky.topAt(p.x, p.z, p.y + 3), h = land(p.x, p.z); return Math.max(t, h); }
  path(s, u, o) { const k = s.r; return o.set(s.home.x + Math.cos(u) * k * (1 + .18 * Math.sin(u * 2 + s.i)), s.home.y + Math.sin(u * 2 + s.i) * s.h, s.home.z + Math.sin(u) * k * .78 * (1 + .15 * Math.cos(u * 3 + s.i))); }
  segment(s, p) { const f = clamp(a.copy(p).sub(s.pos).dot(b.set(Math.sin(s.yaw) * Math.cos(s.g), Math.sin(s.g), Math.cos(s.yaw) * Math.cos(s.g))), -4.4 * s.S, 3.6 * s.S); return a.addScaledVector(b, -f).length() - 1.25 * s.S; }      // distance to the body, not to its centre
  struck(p, r, own) { for (const s of this.souls) if (!s.own && s.st !== 'fall' && (AIR[s.st] || s.st === 'rest') && s.pos.distanceToSquared(p) < (8 * s.S + r) ** 2 && this.segment(s, p) < r) return s; return null; }
  // ---- harm and capture
  // Only so many may hunt you at once. One you hit always answers, and the farthest of the others lets go.
  alarm(s, G, wide = 0, force = false) { if (s.own || s.old && s.st === 'hunt' || !(s.st === 'patrol' || s.st === 'rest')) return; const H = this.hunters; if (!this.limit && !force) return; if (H.length >= Math.max(this.limit, 1)) { if (!force) return; const o = H.filter((q) => !(q.raid > 0) && q !== this.only).sort((p, q) => q.pos.distanceTo(this.prey.pos) - p.pos.distanceTo(this.prey.pos))[0]; if (o) this.rout(o, 12); } if (s.st === 'rest') { s.pos.y += 1; s.g = .5; s.v = 16; } s.st = 'alert'; s.t = 0; s.cry = 1; if (wide) for (const o of this.souls) if (o !== s && !o.own && o.st === 'patrol' && !o.old && (o.clan === s.clan || s.old) && o.pos.distanceTo(s.pos) < wide) this.alarm(o, G); }
  hurt(s, dmg, G, by) { if (s.st === 'fall' || s.st === 'down') return; s.hp -= dmg; s.jolt = 1; if (by === 'p') { this.foe = s; this.foeT = 6; s.sore = 6; s.bore = 0; } if (s.hp <= 0) { this.fell(s, G, by); return; } this.alarm(s, G, 420, true); if (rnd() < .25 && s.st === 'hunt' && !s.old) this.swerve(s); }
  fell(s, G, by) { s.hp = 0; s.t = 0; s.shots = 0; s.wet = false; if (s.own) { s.st = 'fall'; s.out = 60; G.note(`${s.nm} is down`); } else { s.st = 'fall'; if (by === 'p') { G.kills = (G.kills || 0) + 1; G.spoils(); this.peace = Math.max(this.peace, 5); G.note(s.old ? '' : 'It falls! Follow the light down and press E to ride it'); } G.quests?.fell(s); if (s.old) { G.title('THE OLD ONE FALLS', 'The whole sky heard it'); this.snd?.swell(1); } else if (s.alpha) { G.title(ALPHA[s.clan].toUpperCase() + ' FALLS', 'Claim it, and its realm is yours'); this.snd?.swell(1); } } s.vel.y = Math.max(s.vel.y, 2); this.snd?.roar(s.pos.distanceTo(this.eye) * .6); }
  claim(s, G) {
    s.own = true; s.hp = Math.round(CLAN[s.clan].hp * (s.alpha ? 1.45 : 1) * .6); s.max = s.old ? 1400 : Math.round(CLAN[s.clan].hp * (s.alpha ? 1.45 : 1)); if (s.old) s.hp = 800; const used = this.souls.filter((o) => o.own && o.nm).map((o) => o.nm).concat(G.me.nm); s.nm = s.old ? 'The Old One' : s.alpha ? ALPHA[s.clan] : NAMES[s.clan].find((n) => !used.includes(n)) || NAMES[s.clan][0] + ' ' + (used.length); s.st = 'ally'; s.t = 0; s.raid = 0; s.b && (s.b.legW = 0); s.vel.set(0, 9, 0);
    if (s.alpha && !this.tamed[s.realm]) { this.tamed[s.realm] = 1; for (const o of this.souls) if (o.realm === s.realm && !o.own && (o.st === 'hunt' || o.st === 'alert')) o.st = 'patrol'; }
  }
  swerve(s, far = 0) { s.m = 'break'; s.mt = 0; s.ag = 0; s.span = far ? 3 + rnd() : 1.7; const k = rnd() < .5 ? 1 : -1; s.bd.set(Math.cos(s.yaw) * k, .35 - rnd() * .5, -Math.sin(s.yaw) * k).addScaledVector(b.set(Math.sin(s.yaw), 0, Math.cos(s.yaw)), .35).normalize(); if (far) s.bd.addScaledVector(a.copy(s.pos).sub(this.prey.pos).normalize(), 1.6).normalize(); }
  // a raid: riderless hunters come over the horizon for the haven
  raid(G, clan, num) {
    const free = clan ? [clan] : Object.keys(ALPHA).filter((k) => num || !this.tamed[k]); if (!free.length) return false; const k = free[Math.floor(rnd() * free.length)], pool = this.souls.filter((s) => s.realm === k && !s.own && !s.alpha && s.st === 'patrol' && s.pos.distanceTo(G.d.pos) > 700); const n = Math.min(pool.length, num || Math.min(2, Math.max(1, this.limit))); if (!n) return false; this.raids++; const R = REALMS[k], y0 = Math.atan2(R.x - G.d.pos.x, R.z - G.d.pos.z);
    for (let i = 0; i < n; i++) { const s = pool[i], y = y0 + (i - (n - 1) / 2) * .16; s.pos.set(G.d.pos.x + Math.sin(y) * 560, Math.max(G.d.pos.y, 60) + 70 + i * 18, G.d.pos.z + Math.cos(y) * 560); s.yaw = y + Math.PI; s.vel.set(-Math.sin(y) * 32, 0, -Math.cos(y) * 32); s.v = 34; s.g = 0; s.raid = num ? 1e9 : 80; s.job = num ? 1 : 0; s.st = 'hunt'; s.m = 'chase'; s.cd = 1 + i; s.t = 0; }
    G.title(CLAN[k].name.toUpperCase() + ' RAID', `${n > 1 ? n + ' dragons come' : 'One dragon comes'} for you from ${REALMS[k].name.toLowerCase().replace(/(^| )\w/g, (m) => m.toUpperCase())}`); this.snd?.roar(40); return true;
  }
  // ---- flight
  steer(s, dir, speed, dt, tr) {
    const L = Math.hypot(dir.x, dir.z), yt = Math.atan2(dir.x, dir.z); let gt = clamp(Math.atan2(dir.y, Math.max(L, 1e-3)), -.9, .8); const f = Math.max(s.v * 1.3, 24), ax = s.pos.x + Math.sin(s.yaw) * f, az = s.pos.z + Math.cos(s.yaw) * f, ay = s.pos.y + Math.sin(s.g) * f, h = Math.max(this.W.sky.topAt(ax, az, s.pos.y + 6), land(ax, az), 0), low = h + 9 + 5 * s.S; if (ay < low) gt = Math.max(gt, clamp((low - ay) * .06, .1, .8));
    if (((this.n + s.i) & 3) === 0) { s.av = 0; if (this.W.rocks.push(c.set(ax, ay, az), 9 + 3 * s.S, hit)) { const k = hit.x * Math.cos(s.yaw) - hit.z * Math.sin(s.yaw); s.av = (Math.abs(k) > .3 ? Math.sign(k) : (s.i & 1 ? 1 : -1)) * 1.3; } if (this.W.rocks.push(s.pos, 4 * Math.min(s.S, 2), hit)) s.pos.addScaledVector(hit, .6); }
    const e = clamp(wrap(yt - s.yaw) + (s.av || 0), -1.6, 1.6); s.yr = damp(s.yr, clamp(e * 2.4, -tr, tr), 4, dt); s.yaw = wrap(s.yaw + s.yr * dt); s.g = damp(s.g, gt, 2.1, dt); s.v = damp(s.v, speed, .9, dt); s.vel.set(Math.sin(s.yaw) * Math.cos(s.g), Math.sin(s.g), Math.cos(s.yaw) * Math.cos(s.g)).multiplyScalar(s.v); s.pos.addScaledVector(s.vel, dt); const g = Math.max(this.ground(s.pos), 0) + 2.6 * s.S; if (s.pos.y < g) { s.pos.y = damp(s.pos.y, g, 9, dt); s.g = Math.max(s.g, .1); }
  }
  // formation flight for dragons that chose you
  glide(s, to, tv, dt, max = 58) { e_.copy(to).sub(s.pos).multiplyScalar(1.15).add(tv); const l = e_.length(); if (l > max) e_.multiplyScalar(max / l); s.vel.lerp(e_, 1 - Math.exp(-2.6 * dt)); s.pos.addScaledVector(s.vel, dt); const sp = s.vel.length(), y = Math.atan2(s.vel.x, s.vel.z), e = Math.hypot(s.vel.x, s.vel.z) > 3 ? wrap(y - s.yaw) : 0; s.yr = damp(s.yr, clamp(e * 3, -1.8, 1.8), 4, dt); s.yaw = wrap(s.yaw + s.yr * dt); s.g = damp(s.g, Math.asin(clamp(s.vel.y / Math.max(sp, 6), -.9, .9)), 3, dt); s.v = sp; const g = Math.max(this.ground(s.pos), 0) + 3; if (s.pos.y < g) { s.pos.y = damp(s.pos.y, g, 9, dt); s.vel.y = Math.max(s.vel.y, 0); } if (((this.n + s.i) & 1) === 0 && this.W.rocks.push(s.pos, 4, hit)) { s.pos.addScaledVector(hit, .7); s.vel.addScaledVector(hit, 1.2); } }
  mouth(s, o) { return s.b && s.b.g.visible ? s.b.mouth(o) : o.copy(s.pos).addScaledVector(b.set(Math.sin(s.yaw), 0, Math.cos(s.yaw)), 5 * s.S); }
  volley(s, G, prey, own) {      // where it will be, not where it is; a little error keeps the sky survivable
    const C = CLAN[s.clan], from = this.mouth(s, V()), sp = own ? 120 : s.old ? 74 : s.clan === 'violet' ? 92 : 80, T = from.distanceTo(prey.pos) / sp, miss = own ? 2 : 2 + T * 3.2; a.copy(prey.pos).addScaledVector(prey.vel, T * (own ? 1 : .55 + rnd() * .55)).add(b.set(rnd() - .5, rnd() - .5, rnd() - .5).multiplyScalar(miss * 2)).sub(from).normalize(); if (s.old) a.add(b.set(rnd() - .5, rnd() - .5, rnd() - .5).multiplyScalar(.16)).normalize();
    G.blasts.shoot({ p: from, v: a.clone().multiplyScalar(sp), own: own ? 'a' : 'e', dmg: own ? 7 : s.old ? 15 : s.alpha ? 13 : s.clan === 'ember' ? 11 : s.clan === 'violet' ? 6 : 8, col: C.bolt, size: s.old ? 2.2 : s.alpha ? 1.4 : 1, lock: own ? prey : null, home: own ? 2 : .5 }); s.fire = 1; this.snd?.spit(from.distanceTo(this.eye));
  }
  hunt(s, G, dt, prey, own) {
    const C = CLAN[s.clan], D = s.pos.distanceTo(prey.pos), tr = s.old ? .42 : (s.alpha ? 1.35 : 1.25) * C.turn, fast = (s.old ? 30 : clamp(25 + (D - 50) * .16, 23, s.raid > 0 || s.alpha ? 44 : 38)) * C.v; s.cd -= dt; s.mt += dt; if (s.shots > 0) { s.gap -= dt; if (s.gap < 0) { s.shots--; s.gap = s.clan === 'violet' ? .11 : .19; this.volley(s, G, prey, own); s.ag = 0; if (!s.shots) { s.cd = (own ? 2.4 + rnd() * 1.6 : s.alpha ? 2 + rnd() * 1.4 : 2.9 + rnd() * 2.6) * (this.mercy ? 1.7 : 1); if (D < 85 && !s.old) this.swerve(s); } } }
    if (s.m === 'break') { if (s.mt > s.span) { s.m = 'chase'; s.mt = 0; } this.steer(s, s.bd, (s.span > 2 ? 40 : 33) * C.v, dt, tr * 1.3); return; }
    // a turning fight goes nowhere: pull away, come round, make another pass
    s.ag = (s.ag || 0) + dt; if (s.ag > 3.4 && D < 80 && !s.old && !s.shots && s.m !== 'aim') this.swerve(s, 1);
    a.copy(prey.pos).addScaledVector(prey.vel, clamp(D / 66, 0, 2)).sub(s.pos); a.y += 3; const l = a.length() || 1, ang = Math.acos(clamp((a.x * Math.sin(s.yaw) * Math.cos(s.g) + a.y * Math.sin(s.g) + a.z * Math.cos(s.yaw) * Math.cos(s.g)) / l, -1, 1)); if (D < 20 + 9 * (s.S - 1) && !s.old) this.swerve(s);
    if (s.m === 'aim') { s.fire = Math.max(s.fire || 0, .55); if (s.mt > (s.old ? 1.1 : .62)) { s.m = 'chase'; s.mt = 0; s.shots = own ? 1 : s.old ? 7 : s.clan === 'violet' ? 4 : s.alpha ? 3 : 1 + (rnd() < .5); s.gap = 0; } }
    else if (s.cd < 0 && !s.shots && D < (s.old ? 330 : 230) && ang < (s.old ? .7 : D < 70 ? .75 : .5) && (own || this.tokens-- > 0)) { s.m = 'aim'; s.mt = 0; if (D < 200) this.snd?.cry(D, .9 / s.S); }
    this.steer(s, a.clone(), fast, dt, tr);
  }
  rout(s, cool = 14) { s.st = 'patrol'; s.raid = 0; s.job = 0; s.m = 'chase'; s.shots = 0; s.cool = cool; s.lost = 0; }
  step(s, G, dt) {
    const P = this.prey.pos, D = s.pos.distanceTo(P); s.t += dt; s.jolt = Math.max(0, (s.jolt || 0) - dt * 2.5); s.fire = Math.max(0, (s.fire || 0) - dt * 2);
    if (s.own) return this.ally(s, G, dt); if (s.raid > 0) s.raid -= dt; const near = D < 1300;
    if (s.st === 'patrol') {
      s.hp = Math.min(s.max, s.hp + dt * 4); s.u += dt * 21 / s.r; const w = this.path(s, s.u + .28, c); if (!near) { this.path(s, s.u, s.pos); return; } const far = s.pos.distanceTo(w); this.steer(s, a.copy(w).sub(s.pos).clone(), far > 260 ? 32 : 21, dt, s.old ? .4 : .9);
      const calm = this.peace > 0 || s.realm && this.tamed[s.realm] || G.calm || this.quiet || this.only && this.only !== s || (s.cool = (s.cool || 0) - dt) > 0 || !this.limit, sight = s.old ? 430 : s.alpha ? 340 : s.realm ? 330 : 170; if (!calm && D < sight && (s === this.only || !s.alpha && !s.old)) this.alarm(s, G, this.limit > 1 ? 260 : 0);
    } else if (s.st === 'alert') { this.steer(s, a.copy(P).sub(s.pos).clone(), 24, dt, s.old ? .45 : 1.5); if (s.t > .9) { s.st = 'hunt'; s.t = 0; s.m = 'chase'; s.cd = .1 + rnd() * .8; } }
    else if (s.st === 'hunt') { s.sore = (s.sore || 0) - dt; const flee = !s.raid && !s.alpha && !s.old && s.sore <= 0 && D > 75 && a.copy(this.prey.pos).sub(s.pos).dot(this.prey.vel) > D * 12; s.bore = flee ? (s.bore || 0) + dt * (D > 130 ? 1.6 : 1) : Math.max(0, (s.bore || 0) - dt * .5); if (s.bore > 8) { this.rout(s, 25); s.bore = 0; G.note('You shook it off'); return; } if (!this.preyOn || D > (s.raid > 0 ? 1300 : 820) || (s.lost = D > 330 && !(s.raid > 0) && !s.alpha && !s.old ? (s.lost || 0) + dt : 0) > 3.5 || !s.raid && s.realm && s.pos.distanceTo(s.home) > s.r + 1000) { this.rout(s); return; } if (s.raid < 0) s.raid = 0; const al = s.i % 3 === 0 ? this.souls.find((o) => o.own && o.st === 'ally' && o.b && o.hp > 0 && o.pos.distanceTo(s.pos) < 260) : null; this.hunt(s, G, dt, al || this.prey); }
    else if (s.st === 'fall') this.drop(s, G, dt);
    else if (s.st === 'down') { this.lie(s, dt); if (s.t > 160) { s.st = 'patrol'; s.hp = s.max * .6; s.g = .5; s.v = 14; s.pos.y += 2; s.b && (s.b.legW = 0); } }
    else if (s.st === 'rest' && D < 34 && G.st === 'fly' && !G.calm && !this.quiet && !this.only && this.limit && this.peace <= 0) this.alarm(s, G);
  }
  drop(s, G, dt) {      // shot out of the sky
    s.vel.y -= 15 * dt; s.vel.multiplyScalar(Math.exp(-.35 * dt)); s.pos.addScaledVector(s.vel, dt); s.spin += dt * (s.old ? 1.2 : 4.6); s.yaw += dt * .8; const g = this.ground(s.pos), y = Math.max(g, 0) + (g < .2 ? .4 : 1.4) * Math.min(s.S, 2); if (s.b && dt > 0) for (let i = 0; i < 2; i++) G.fx.add(s.pos.x + (rnd() - .5) * 3 * s.S, s.pos.y + (rnd() - .5) * 2, s.pos.z + (rnd() - .5) * 3 * s.S, (rnd() - .5) * 3, 1.5, (rnd() - .5) * 3, 1.4 * s.S, 3, 1.4, .8, 0, -.4); if (this.W.rocks.push(s.pos, 3, hit)) { s.pos.add(hit); s.vel.addScaledVector(hit, 2); }
    if (s.pos.y > y) return; s.pos.y = y; s.wet = g < .2; s.st = s.own ? 'hurt' : 'down'; s.t = 0; s.spin = 0; s.g = 0; G.fx.ring(s.pos, Math.max(g, 0), 60, 13 * Math.min(s.S, 2.4), s.wet ? 2.2 : 3, s.wet ? 1 : 0, .9); this.snd?.boom(s.pos.distanceTo(this.eye)); s.vel.set(0, 0, 0); s.slide = null;
    if (!s.wet) { let best = null, m = 1e9; for (let r = 0; r < 90 && !best; r += 7) for (let k = 0; k < (r ? 10 : 1); k++) { const x = s.pos.x + Math.sin(k * .628 + r) * r, z = s.pos.z + Math.cos(k * .628 + r) * r, h = this.ground(c.set(x, s.pos.y + 2, z)); if (h < -.6 && h > -1e3) { best = [x, .4, z, 1]; break; } const t = [[3, 0], [-3, 0], [0, 3], [0, -3]].map(([i, j]) => this.ground(c.set(x + i, s.pos.y + 2, z + j))); const d = Math.max(...t) - Math.min(...t, h); if (h > .6 && d < 2.6 && d < m) { m = d; best = [x, h + 1.4, z, 0]; } } if (best) { s.slide = { a: s.pos.clone(), b: V(...best), wet: best[3], t: 0 }; } }
    if (s.b) { s.b.pitch = 0; if (!s.wet) { s.b.pos.copy(s.pos); s.b.sync(); } }
  }
  lie(s, dt) { if (s.slide) { const k = s.slide; k.t += dt * 1.1; const f = smooth(k.t); s.pos.lerpVectors(k.a, k.b, f); s.pos.y += Math.sin(f * Math.PI) * 1.5; if (k.t >= 1) { s.wet = !!k.wet; s.slide = null; if (s.b && !s.wet) s.b.set = 0; } } else if (s.wet) s.pos.y = .35 + Math.sin(s.t * 1.1 + s.i) * .22; s.vel.set(0, 0, 0); }
  ally(s, G, dt) {
    if (s.st === 'fall') return this.drop(s, G, dt); if (s.st === 'hurt') { this.lie(s, dt); s.out -= dt; if (s.out < 0) { s.st = 'ally'; s.hp = s.max * .5; s.vel.set(0, 10, 0); s.b && (s.b.legW = 0); G.note(`${s.nm} is back in the air`); } return; }
    if (this.calmT > 5) s.hp = Math.min(s.max, s.hp + dt * 3); const k = this.crew.indexOf(s), foe = this.foeNear && k < 3 ? this.foeNear : null, P = this.prey.pos; if (s.pos.distanceTo(P) > 700) { s.pos.copy(P).add(a.set(-Math.sin(G.d.yaw) * 90, 40, -Math.cos(G.d.yaw) * 90)); s.vel.copy(G.d.vel); }
    if (foe && s.pos.distanceTo(P) < 330) { this.hunt(s, G, dt, foe, true); return; } s.shots = 0; s.m = 'chase';
    if (G.st === 'fly' || G.st === 'takeoff' || G.st === 'land') { const q = k % 2 ? 1 : -1, r = 1 + (k >> 1), cy = Math.cos(G.d.yaw), sy = Math.sin(G.d.yaw), X = q * r * (s.old ? 60 : 17), Z = -r * 8 + 5; this.glide(s, c.set(G.d.pos.x + X * cy + Z * sy, G.d.pos.y + 2.5 * r + Math.sin(this.n * .012 + k) * 1.5, G.d.pos.z - X * sy + Z * cy).clone(), G.d.vel, dt); }
    else { const u = this.n * .0052 + k * 1.9, R = s.old ? 150 : 40 + k * 9; this.glide(s, c.set(P.x + Math.cos(u) * R, Math.max(P.y, 0) + 24 + k * 5, P.z + Math.sin(u) * R).clone(), a.set(-Math.sin(u) * 13, 0, Math.cos(u) * 13).clone(), dt, 34); }
  }
  update(dt, G) {
    this.n++; this.eye.copy(G.cam); const on = G.r.ride > .5; this.prey = { pos: on ? G.d.pos : G.r.pos, vel: on ? G.d.vel : G.r.vel }; this.preyOn = G.st !== 'dead' && G.st !== 'walk' && G.st !== 'mount' && G.st !== 'dismount'; if (dt > 0) { this.peace -= dt; this.foeT = (this.foeT || 0) - dt; if (this.foeT < 0) this.foe = null; }
    const H = this.hunters; this.mercy = G.r.ride > .5 ? G.me.hp < G.me.max * .35 : G.rhp < 40; this.tokens = Math.max(0, (this.mercy || this.limit < 3 ? 1 : 2) - H.filter((s) => s.m === 'aim' || s.shots).length); this.war = H.some((s) => s.pos.distanceTo(this.prey.pos) < 420); this.calmT = this.war ? 0 : (this.calmT || 0) + dt; this.crew = this.souls.filter((s) => s.own); this.foeNear = H.filter((s) => s.pos.distanceTo(this.prey.pos) < 260).sort((p, q) => p.hp - q.hp)[0] || null;
    if (G.st === 'fly' && this.wild && !this.quiet && this.peace <= 0 && !this.war && !G.calm && Math.hypot(G.d.pos.x, G.d.pos.z) < 1500 && (this.raidT -= dt) < 0) this.raidT = this.raid(G) ? 170 + rnd() * 90 : 30;
    if (dt > 0) for (const s of this.souls) this.step(s, G, dt); this.embody(G, dt);
  }
  embody(G, dt) {
    if (this.n % 20 === 1 || !dt) {      // hand the bodies to whoever is closest to being seen
      const w = this.souls.filter((s) => s !== this.old && s.pos.distanceTo(G.cam) < 900).map((s) => [s.pos.distanceTo(G.cam) - (s.own ? 400 : 0) - (s.st === 'hunt' || s.st === 'fall' || s.st === 'down' ? 250 : 0), s]).sort((p, q) => p[0] - q[0]).slice(0, BODIES).map((x) => x[1]); for (const s of this.souls) if (s.b && s !== this.old && !w.includes(s)) this.free(s); for (const s of w) if (!s.b) { const d = this.bodies.find((d, i) => i < BODIES && !d.soul); if (d) this.wear(s, d); } if (!this.old.b) this.wear(this.old, this.bodies[BODIES]);
    }
    a.copy(G.look).sub(G.cam).normalize(); const fwd = a.clone(); for (const d of this.bodies) { const s = d.soul; if (!s) { d.g.visible = false; continue; } const D = s.pos.distanceTo(G.cam), see = D < (s.old ? 3200 : 900) && (D < 26 * s.S || b.copy(s.pos).sub(G.cam).normalize().dot(fwd) > .42); this.pose(s, d, G, dt, see); d.g.visible = see; if ((s.voice = (s.voice ?? rnd() * 20) - dt) < 0 || s.cry) { if (s.cry || D < (s.old ? 520 : 170)) s.old ? this.snd?.roar(D) : this.snd?.cry(D, .55 / s.S); s.cry = 0; s.voice = 14 + rnd() * 26; } }
  }
  wear(s, d) { d.soul = s; s.b = d; d.dress(CLAN[s.clan].tint, s.S); d.yaw = s.yaw; d.pos.copy(s.pos); d.set = 0; d.pitch = -s.g; d.roll = 0; const g = s.st === 'rest' || (s.st === 'down' || s.st === 'hurt') && !s.wet; d.fly = d.open = g ? 0 : 1; d.legW = g ? 1 : 0; }
  free(s) { s.b.soul = null; s.b.g.visible = false; s.b = null; }
  pose(s, d, G, dt, see) {
    const lay = s.st === 'rest' || (s.st === 'down' || s.st === 'hurt') && !s.wet && !s.slide; d.yaw = s.yaw; d.vel.copy(s.vel); d.yawRate = s.yr; d.fire = Math.max(d.fire, s.fire || 0);
    if (lay) { this.gy = s.pos.y + 4; if (!d.set) { d.set = 1; d.fly = 0; d.legW = 1; d.pitch = d.roll = d.gp = d.gr = 0; d.place(s.pos.x, s.pos.z, s.yaw); } d.pos.x = s.pos.x; d.pos.z = s.pos.z; const hurt = s.st !== 'rest', D = s.pos.distanceTo(this.prey.pos); d.crouch = damp(d.crouch, hurt ? 1.75 : D > 60 ? 1.1 : .2, 2, dt); d.open = damp(d.open, hurt ? .30 : 0, 1.5, dt); d.amp = 0; d.vel.set(0, 0, 0); if (hurt) d.lookT.set(.35 * Math.sin(s.i), .95); else this.watch(d, s, D); if (see) d.update(dt); s.pos.y = d.pos.y; this.gy = null; return; }
    d.set = 0; d.legW = 0; d.crouch = 0; d.fly = damp(d.fly, 1, 5, dt); d.pos.copy(s.pos); const fall = s.st === 'fall', float = s.st === 'down' || s.st === 'hurt'; d.open = damp(d.open, fall ? .45 : float ? .72 : 1, 4, dt); d.pitch = damp(d.pitch, fall ? .7 : float ? 0 : -s.g * .92, 4, dt); const roll = float ? .12 * Math.sin(s.t * .9) : clamp(-s.yr * .95, -1.1, 1.1); d.r0 = damp(d.r0 || 0, roll, 3, dt); d.roll = d.r0 + (fall ? s.spin : 0) + Math.sin(this.n * 1.1) * (s.jolt || 0) * .35; const climb = clamp(.35 + s.g * 1.4 + (s.st === 'hunt' ? .35 : 0) + Math.sin(this.n * .008 + s.i * 2) * .6, .05, 1.1); d.amp = damp(d.amp, fall || float ? 0 : s.old ? .75 : climb, 2.2, dt); d.rate = s.old ? .20 : .55 + .42 * d.amp; d.tuck = damp(d.tuck, s.g < -.4 && !fall ? .8 : 0, 3, dt); d.lookT.set(float ? .5 : clamp(wrap(Math.atan2(this.prey.pos.x - s.pos.x, this.prey.pos.z - s.pos.z) - s.yaw) * .5, -.7, .7), float ? .8 : 0); if (see) d.update(dt); else d.sync();
  }
  watch(d, s, D) { const X = this.prey.pos, y = wrap(Math.atan2(X.x - s.pos.x, X.z - s.pos.z) - s.yaw); d.lookT.set(clamp(y / 1.2, -1, 1), clamp(-Math.atan2(X.y - s.pos.y - 1.2, D) / 1.1, -.6, .8)); }
}
