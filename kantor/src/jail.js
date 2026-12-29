// Horseplay, as in a cartoon: a fist, a tug at the hair, a bottle through the air. Nobody bleeds: people get a black eye, a lump and
// stars, they hit back, and everything heals. Headscarves are never touched; there it is a knock on the head instead.
import * as T from 'three';
import { LOOK, PI } from './people.js';
import { clamp, ease, wrap } from './world.js';

const pick = (a) => a[Math.floor(Math.random() * a.length)], rnd = (a, b) => a + Math.random() * (b - a), sin = Math.sin, cos = Math.cos;
export const SAY = {
  tonjok: ['Aduh! Sakit tau!', 'Woi! Apaan sih!', 'Eh, kok mukul?', 'Pipiku!', 'Mataku!'], jambak: ['Aduh, rambutku!', 'Lepasin, lepasin!', 'Eh, jangan ditarik!', 'Baru juga disisir!'], jitak: ['Aduh, kepalaku!', 'Eh! Benjol nih!', 'Kok dijitak?'], botol: ['Aduh! Siapa yang lempar?', 'Kena kepalaku!', 'Botol dari mana ini?'],
  balas: ['Sini kamu!', 'Gantian ya!', 'Awas kamu!', 'Jangan lari!'], puas: ['Satu sama!', 'Impas.', 'Rasain!', 'Nah, gantian.'], nyerah: ['Awas ya nanti.', 'Capek ah.', 'Untung kamu cepat.'], iseng: ['Hehe, iseng ah.', 'Eh, eh, lihat sini.', 'Bosan nih.'], kabur: ['Hahaha, kena!', 'Bukan aku!', 'Kaburr!'], pusing: ['Aduh, bintang-bintang.', 'Kok muter ya?', 'Siapa yang matiin lampu?'],
  maaf: ['Ya udah, dimaafin.', 'Oke, tapi traktir kopi ya.', 'Iya. Masih nyut-nyutan nih.', 'Sip, damai. Aku plester dulu.'],
};
const ACT = { tonjok: { T: .64, at: .24, far: 1.35 }, jambak: { T: 1.30, at: .30, far: 1.30 }, jitak: { T: .84, at: .30, far: 1.35 }, botol: { T: .62, at: .25, far: 99 } }, POW = { tonjok: ['BUGH!', 'BUK!', 'JEDUG!'], jambak: ['KRESEK!', 'TARIK!'], jitak: ['TUK! TUK!', 'PLETAK!'], botol: ['DUK!', 'PLETAK!', 'KLONTANG!'] };
export const veil = (p) => !!LOOK[p.id].veil;
// poses between which an arm moves; every number eases from one to the next
const kf = (t, F) => { let i = 0; while (i < F.length - 2 && t > F[i + 1][0]) i++; const [a, A] = F[i], [b, B] = F[i + 1], e = ease(clamp((t - a) / (b - a), 0, 1)), o = {}; for (const k in A) o[k] = A[k] + ((B[k] ?? A[k]) - A[k]) * e; return o; };

export class Jail {
  constructor(A) {
    this.A = A; this.L = A.life; A.jail = this.L.jail = this; this.t = 0; this.bored = 45; this.mess = []; this.pows = []; this.box = document.createElement('div'); this.box.id = 'pows'; document.querySelector('#hud').prepend(this.box); this.red = document.createElement('div'); this.red.id = 'ow'; document.querySelector('#hud').prepend(this.red);
    const s = new T.Shape(); for (let i = 0; i < 10; i++) { const r = i % 2 ? .016 : .036, a = i * Math.PI / 5 + Math.PI / 2; s[i ? 'lineTo' : 'moveTo'](cos(a) * r, sin(a) * r); } this.stars = new T.InstancedMesh(new T.ExtrudeGeometry(s, { depth: .008, bevelEnabled: false }), new T.MeshBasicMaterial({ color: new T.Color(.62, .40, .03) }), 60); this.stars.frustumCulled = false; this.stars.count = 0; this.stars.layers.enable(1); A.scene.add(this.stars);
  }
  // who decides what happens to this one: here, or on somebody else's screen
  mine(p) { return p === this.L.me || !p.peer; }
  known(k) { return !!ACT[k]; }
  sore(p) { const h = p.hurt; return h.l + h.r + h.cl + h.cr + h.bump + h.mess * .5 + h.nose * .3; }
  kinds(p) { return ['tonjok', veil(p) ? 'jitak' : 'jambak', 'botol']; }

  // ---- doing it
  strike(by, to, kind, m) {
    if (by.act || by.dizzy > 0) return false; if (kind === 'jambak' && veil(to)) kind = 'jitak'; if (by !== this.L.me && by.item) { const q = by.item; by.item = null; by.arm = ''; by.gazeAt = null; this.L.trash(q); } by.act = { k: kind, t: 0, to, m }; by.waveT = 0; if (by === this.L.me) { const A = this.A; if (A.cart) A.cart = null; const P = A.P, d = Math.hypot(to.x - P.x, to.y - P.y); by.act.lunge = kind !== 'botol' && !A.seat ? Math.max(0, d - (to.seat ? .86 : .70)) : 0; } else by.act.lunge = kind !== 'botol' && !by.seat && !by.peer ? Math.max(0, Math.hypot(to.x - by.x, to.y - by.y) - .58) : 0; this.A.S.play('whoosh', by === this.L.me ? .8 : .8 * this.near(by)); this.A.net?.act(by, to, kind); return true;
  }
  near(p) { return clamp(1 - this.L.dist(p) / 9, 0, 1); }
  land(by, a) {
    const { to, k } = a, me = by === this.L.me, d = Math.hypot(to.x - by.x, to.y - by.y); if (k === 'botol') return this.toss(by, to, a.m);
    if (d > ACT[k].far + (to.seat || by.seat ? .16 : 0) || !to.f.show) { if (me || this.L.dist(by) < 6) this.pow(by, 'WUSS!', 1); return; } this.touch(to, k, by);
  }
  // it lands: noise and letters for everybody who sees it, the rest is for the one who looks after this person
  touch(to, k, by) {
    this.fx(to, k); this.A.net?.fx(to, k); if (by === this.L.me) this.A.done(k === 'jitak' ? 'jambak' : k); to.by = by; if (this.mine(to)) this.take(to, k, by); else { to.care = 0; this.A.net?.hurt(to, k, by); }
  }
  fx(to, k) { const v = to === this.L.me ? 1 : Math.max(.12, this.near(to)); this.A.S.play({ tonjok: 'punch', jambak: 'tug', jitak: 'bonk', botol: 'bonk' }[k], v); this.pow(to, pick(POW[k])); }
  take(p, k, by) {
    const L = this.L, f = p.f, me = p === L.me, S = this.A.S; let dx = by ? p.x - by.x : rnd(-1, 1), dy = by ? p.y - by.y : rnd(-1, 1); const l = Math.hypot(dx, dy) || 1; dx /= l; dy /= l; const fz = -sin(f.a) * dx + cos(f.a) * dy, fx = -cos(f.a) * dx - sin(f.a) * dy, h = p.hurt;
    p.ouch = { t: 0, T: k === 'jambak' ? 1.7 : 1.5, k, fx, fz, r: Math.random() < .5 ? -1 : 1 }; const up = (n, v) => { h[n] = Math.min(1, h[n] + v); };
    if (k === 'tonjok') { const left = Math.random() < .68; if (Math.random() < .6) up(left ? 'l' : 'r', .75); else up(left ? 'cl' : 'cr', .8); up('nose', .45); } else if (k === 'jambak') { up('mess', .7); up('nose', .15); } else up('bump', k === 'jitak' ? .5 : .7);
    p.care = 0; p.hits = (p.hits ?? []).filter((t) => this.t - t < 14); p.hits.push(this.t); p.by = by; const out = p.hits.length >= 4 && !(p.dizzy > 0); this.A.net?.ow(p, k, p.ouch, out); if (out) { p.dizzy = 6; p.hits = []; this.pow(p, 'PUSING!', 0, .25); S.play('dizzy', me ? .8 : this.near(p)); }
    if (me) { const A = this.A, P = A.P; if (!A.seat) { const f_ = k === 'jambak' ? -.3 : 2.6; P.vx += dx * f_; P.vy += dy * f_; } else if (A.seat.c?.roll) { A.seat.c.vx += dx * 1.5; A.seat.c.vy += dy * 1.5; } A.jolt = { t: 0, x: fz, z: fx, k: k === 'jambak' ? .8 : 1.2 }; this.red.classList.remove('on'); void this.red.offsetWidth; this.red.classList.add('on'); if (A.item && k !== 'jambak' && Math.random() < .5) A.drop(); return; }
    if (p.seat?.c) { const c = p.seat.c; const f_ = k === 'jambak' ? -.07 : .16; c.x += dx * f_; c.y += dy * f_; c.a += fx * (k === 'jambak' ? .25 : .5); } else { const f_ = k === 'jambak' ? -.25 : 2.0; p.vx += dx * f_; p.vy += dy * f_; } if (p.item) this.fling(p); p.waveT = 0; if (p.busy) p.busy = null; p.arm2 = ''; if (p.reach) p.reach = 0; p.stun = k === 'jambak' ? 1.5 : .85; if (by) p.look(() => by.head(), 3); p.say(pick(out ? SAY.pusing : SAY[k]), 1.7); S.play('ow', this.near(p) * .8);
    if (out) { p.run = p.daze(); return; } p.mad = (p.mad ?? 0) + 1; if (by && by !== p && !(p.dizzy > 0) && !p.chasing && Math.random() < [0, .5, .85, 1][Math.min(3, p.mad)]) p.run = p.revenge(by);
  }
  // whatever was in the hand flies off
  fling(p) { const q = p.item, L = this.L; p.item = null; if (p.arm === 'phone' || p.arm === 'hold') p.arm = ''; p.gazeAt = null; if (q.m === 'phone' || p.peer) return L.trash(q); const o = q.g.position; Object.assign(q, { held: false, rest: false, x: o.x, y: -o.z, z: Math.max(.1, o.y), vx: rnd(-1, 1), vy: rnd(-1, 1), vz: 1.6, spin: 0 }); this.litter(q); }
  // bottles thrown about are cleared away after a while
  litter(q) { this.mess.push(q); while (this.mess.length > 9) { const o = this.mess.shift(); if (!o.held && this.A.W.items.includes(o)) this.L.trash(o); } }

  // ---- throwing at somebody
  toss(by, to, m) {
    const A = this.A, me = by === this.L.me; let q; const h = by.head(), a = me ? A.P.yaw : by.f.a, x = h[0] - sin(a) * .38 + cos(a) * .16, y = h[1] + cos(a) * .38 + sin(a) * .16, z = h[2] + .02; if (me && A.item && !m) { q = A.item; A.drop(); } else { q = A.spawn(m ?? 'bottle', x, y, z); this.litter(q); } const g = to.head(), vx = to.act ? 0 : to.vx || 0, vy = to.act ? 0 : to.vy || 0; let d = Math.hypot(g[0] - x, g[1] - y); const t = .10 + d / 8.6, e = Math.max(0, d - 2) * .035, X = g[0] + vx * t + rnd(-e, e) - x, Y = g[1] + vy * t + rnd(-e, e) - y, Z = g[2] - .02 + rnd(-e, e) * .6 - z;
    Object.assign(q, { x, y, z, vx: X / t, vy: Y / t, vz: Z / t + 4.9 * t, held: false, rest: false, spin: 0, a, by, hot: 1.4 }); A.S.play('throw', me ? 1 : this.near(by)); A.net?.toss(q); return q;
  }
  // a thrown thing meets a head. Only the screen it was thrown from decides
  hits(q) {
    const L = this.L; if (q.hot > 0 && q.by && this.mine(q.by)) for (const p of [...L.npc, L.me]) { if (p === q.by || !p.f.show) continue; const h = p.head(), dx = q.x - p.x, dy = q.y - p.y, d = Math.hypot(dx, dy); if (d > .27 || q.z > h[2] + .25 || q.z < h[2] - (p.seat ? .55 : .8)) continue; const n = (q.vx * dx + q.vy * dy) / (d || 1); if (n < 0) { q.vx -= 1.45 * n * dx / d; q.vy -= 1.45 * n * dy / d; } q.vz = Math.max(q.vz * .3, .8); const by = q.by, soft = ['ball', 'paper', 'popcorn', 'cookie', 'fries'].includes(q.m); q.hot = 0; if (soft) { this.A.S.play('paper', Math.max(.2, this.near(p))); if (p !== L.me && !p.peer) p.hit(by); } else this.touch(p, 'botol', by); return; }
  }
  // who one would hit with a bottle: the person closest to the middle of the view
  target() { const A = this.A, L = this.L, d = A.dir(), c = A.cam.position; let best = null, bs = .13; for (const p of L.npc) { if (!p.f.show || !p.on) continue; const h = p.head(), X = h[0] - c.x, Y = h[1] + c.z, Z = h[2] - .22 - c.y, l = Math.hypot(X, Y, Z), D = Math.hypot(p.x - A.P.x, p.y - A.P.y); if (D > 10 || D < .3) continue; const k = (X * d.x - Y * d.z + Z * d.y) / l, a = Math.acos(clamp(k, -1, 1)) - .20 / Math.max(l, .5); if (a < bs && !this.A.W.blocked({ x: c.x, y: -c.z, z: c.y }, { x: X / l, y: Y / l, z: Z / l }, l)) { bs = a; best = p; } } return best; }
  // the buttons: [key, words, what it does]
  acts() { const A = this.A, L = this.L, me = L.me; if (A.cart || A.rise || me.act || me.dizzy > 0) return []; const p = this.target(); if (!p) return []; const d = Math.hypot(p.x - A.P.x, p.y - A.P.y), o = []; if (d < (A.seat ? 1.4 : 2.0)) { o.push(['1', 'Tonjok', () => this.strike(me, p, 'tonjok')]); const j = veil(p) ? 'jitak' : 'jambak'; o.push(['2', j === 'jitak' ? 'Jitak' : 'Jambak', () => this.strike(me, p, j)]); } if (d > .9) o.push(['3', 'Lempar botol', () => this.strike(me, p, 'botol', A.item && A.item.m !== 'bottle' ? 'bottle' : undefined)]); return o; }
  sorry(p, by = this.L.me) { p.care = 1; p.mad = 0; p.greet = 1.6; p.look(this.L.eyes(by), 3); if (p.chasing) p.run = p.work(); p.chasing = false; p.say(pick(SAY.maaf), 0, by); }

  // ---- how it looks. q is the pose the body would have; returns how quickly it should follow
  pose(p, q) {
    let k = 0; const I = PI, mix = (o, w) => { for (const n in o) q[I[n]] += (o[n] - q[I[n]]) * w; }, b = q[I.py], S = b + .405, a = p.act, f = p.f;
    if (a) {
      const { T } = ACT[a.k], t = a.t, w = clamp(t / .07, 0, 1) * clamp((T - t) / .2, 0, 1), h = a.to.head(), y = clamp(h[2] / f.h - (f.z || 0), .75, 1.66), st = !p.seat; k = 34;
      if (a.k === 'tonjok') { mix(kf(t, [[0, { rx: -.21, ry: S - .14, rz: .16, twist: 0, bend: .03, rfx: .1, rfy: .3, rfz: 1, rnx: .6, rny: -.8, rnz: 0, rc: .9, re: .9, reb: 1 }], [.13, { rx: -.27, ry: S - .08, rz: -.03, twist: -.5, bend: .02, rfx: .1, rfy: .1, rnx: .3, rny: -1, rc: 1, re: 1, reb: 1.2 }], [.24, { rx: -.01, ry: y - .04, rz: .66, twist: .62, bend: .16, rfx: 0, rfy: 0, rnx: 0, rny: -1, rc: 1, re: .5, reb: .2 }], [.36, { rx: .02, ry: y - .06, rz: .64, twist: .66, bend: .18, rc: 1 }], [.64, { rx: -.18, ry: S - .2, rz: .2, twist: 0, bend: .03, rc: .7 }]]), w); mix({ lx: .12, ly: S - .06, lz: .23, lfx: -.35, lfy: .8, lfz: .45, lnx: -.6, lny: -.1, lnz: -.7, lc: 1, le: .7, leb: .6 }, w * .9); if (st) { const g = w * clamp((t - .1) / .12, 0, 1); q[I.pz] += .07 * g; mix({ laz: .24, raz: -.18, rap: .35, ray: .10, py: b - .035 }, g); } }
      if (a.k === 'jambak') { const y_ = y + .10, s = t > .32 && t < 1.05 ? 1 : 0; mix(kf(t, [[0, { rx: -.16, ry: S, rz: .30, twist: 0, bend: .05, rfx: 0, rfy: .2, rfz: 1, rnx: .2, rny: -1, rnz: 0, rc: .1 }], [.28, { rx: -.03, ry: y_ + .03, rz: .60, twist: .4, bend: .13, rfy: -.2, rnx: 0, rc: .1 }], [.36, { rx: -.03, ry: y_, rz: .56, twist: .3, bend: .10, rc: .9 }], [1.05, { rx: -.05, ry: y_ - .05, rz: .44, twist: .05, bend: .04, rc: .9 }], [1.30, { rx: -.16, ry: S - .1, rz: .3, twist: 0, bend: .03, rc: .2 }]]), w); q[I.rx] += s * sin(t * 24) * .05; q[I.ry] += s * sin(t * 17) * .03; q[I.twist] += s * sin(t * 24) * .10; if (st) mix({ laz: .18, raz: -.14 }, w); }
      if (a.k === 'jitak') { const y_ = y + .13, up = { rx: -.13, ry: y_ + .15, rz: .34, twist: 0, bend: .05, rfx: .1, rfy: .5, rfz: 1, rnx: .1, rny: -1, rnz: .3, rc: 1.25 }, dn = { rx: -.03, ry: y_ + .02, rz: .56, twist: .3, bend: .12, rfx: 0, rfy: -.1, rnz: 0, rc: 1.25 }; mix(kf(t, [[0, { ...up, ry: S }], [.18, up], [.30, dn], [.42, { ...up, rz: .46, twist: .2 }], [.54, dn], [.84, { ...up, ry: S - .1, rc: .5 }]]), w); if (st) mix({ laz: .18, raz: -.12 }, w); }
      if (a.k === 'botol') mix(kf(t, [[0, { rx: -.22, ry: S, rz: .1, twist: 0, chest: 0, bend: .02, rfx: 0, rfy: .6, rfz: .6, rnx: .5, rny: 0, rnz: .8, rc: .6, re: 1 }], [.14, { rx: -.30, ry: S + .24, rz: -.14, twist: -.55, chest: -.08, bend: -.02, rfx: -.1, rfy: 1, rfz: -.35, rc: .7 }], [.25, { rx: -.10, ry: S + .20, rz: .48, twist: .5, chest: 0, bend: .14, rfx: .1, rfy: .3, rfz: 1, rnx: 0, rny: -1, rnz: .3, rc: .05 }], [.40, { rx: .04, ry: S - .12, rz: .46, twist: .6, bend: .20, rfy: -.6, rc: .1 }], [.62, { rx: -.16, ry: S - .3, rz: .2, twist: 0, bend: .03, rfy: -.8, rc: .3 }]]), w);
    }
    const o = p.ouch; if (o) {
      const t = o.t, e = Math.exp(-t * 4.4) * cos(t * 8.5), T_ = o.T, w = clamp((t - .10) / .16, 0, 1) * clamp((T_ - t) / .35, 0, 1); k = Math.max(k, 24); const g = o.k === 'jambak', s = g ? clamp((1.0 - t) / .2, 0, 1) : 0;
      if (g) { q[I.hx] += s * (.20 + sin(t * 17) * .16); q[I.hz] += s * sin(t * 24) * .30; q[I.hy] += s * sin(t * 12) * .25; q[I.bend] += s * .20; q[I.lean] += s * sin(t * 24) * .08; } else { q[I.hx] += o.fz * .62 * e; q[I.hz] -= o.fx * .55 * e; q[I.hy] += o.fx * .55 * e + o.r * .42 * e * Math.abs(o.fz); q[I.bend] += o.fz * .30 * e; q[I.lean] -= o.fx * .22 * e; q[I.twist] += o.r * .30 * e; if (!p.seat) q[I.pz] += o.fz * .05 * e; }
      if (!a) { if (o.k === 'tonjok') mix({ lx: .080, ly: b + .505, lz: .150, lfx: -.10, lfy: 1, lfz: -.12, lnx: -.70, lny: 0, lnz: -.75, lc: .18, le: 1, leb: .3 }, w); else { mix({ lx: .115, ly: b + .66, lz: .05, lfx: -.62, lfy: .62, lfz: .10, lnx: -.50, lny: -.80, lnz: 0, lc: .28, le: 1.1, leb: .2 }, w); mix({ rx: -.115, ry: b + .66, rz: .05, rfx: .62, rfy: .62, rfz: .10, rnx: .50, rny: -.80, rnz: 0, rc: .28, re: 1.1, reb: .2 }, w); } }
    }
    if (p.dizzy > 0) { const w = clamp(p.dizzy, 0, 1); q[I.hz] += sin(this.t * 2.7) * .24 * w; q[I.hx] += (.12 + sin(this.t * 2.1) * .12) * w; q[I.lean] += sin(this.t * 2.7 + .6) * .08 * w; k = Math.max(k, 10); }
    return k;
  }

  // ---- letters in the air
  pow(p, s, small, up = 0) { const h = p === this.L.me && !this.A.third ? null : p.head(); if (h && (this.L.dist(p) > 12 || !p.on)) return; const e = document.createElement('b'); e.textContent = s; e.style.setProperty('--r', rnd(-13, 13).toFixed(1) + 'deg'); if (small) e.className = 'small'; this.box.append(e); const o = { e, t: 0, w: e.offsetWidth, h: h ? [h[0] + rnd(-.1, .1), h[1] + rnd(-.1, .1), h[2] + .04 + up] : null, dx: Math.random() < .5 ? -1 : 1, x: rnd(.36, .64), y: rnd(.30, .44) }; this.pows.push(o); if (this.pows.length > 7) this.pows.shift().e.remove(); this.put(o); }
  put(o) { let x = o.x * innerWidth, y = o.y * innerHeight, s = 1; if (o.h) { V.set(o.h[0], o.h[2] + o.t * .25, -o.h[1]); const d = V.distanceTo(this.A.cam.position); V.project(this.A.cam); if (V.z > 1) { o.e.style.opacity = 0; return; } s = clamp(1.7 / Math.sqrt(d + .4), .6, 1.5); const m = o.w * s * .62 + 8; x = clamp((V.x * .5 + .5) * innerWidth + o.dx * 74 * s, m, innerWidth - m); y = clamp((-V.y * .5 + .5) * innerHeight, 70, innerHeight - 40); } const k = Math.min(1, o.t / .10), z = o.t < .10 ? .4 + .85 * k : 1.25 - .25 * clamp((o.t - .10) / .12, 0, 1); o.e.style.opacity = clamp((.95 - o.t) / .25, 0, 1); o.e.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) translate(-50%,-50%) rotate(var(--r)) scale(${(z * s).toFixed(3)})`; }

  // ---- every picture
  step(dt) {
    const L = this.L, A = this.A, me = L.me; this.t += dt; const all = Object.values(L.all); let n = 0;
    for (const p of all) {
      const a = p.act; if (a) { const T_ = ACT[a.k], old = a.t; a.t += dt; if (p === me) { const P = A.P, w = wrap(Math.atan2(-(a.to.x - P.x), a.to.y - P.y) - P.yaw); P.yaw = wrap(P.yaw + w * (1 - Math.exp(-14 * dt))); if (a.lunge > 0 && a.t < T_.at + .04) { const v = Math.min(6, a.lunge / T_.at * 1.25), d = Math.hypot(a.to.x - P.x, a.to.y - P.y) || 1; P.vx = (a.to.x - P.x) / d * v; P.vy = (a.to.y - P.y) / d * v; if (d < .72) { a.lunge = 0; P.vx = P.vy = 0; } } else if (a.lunge > 0) { a.lunge = 0; P.vx = P.vy = 0; } } else if (a.lunge > 0) { const d = Math.hypot(a.to.x - p.x, a.to.y - p.y) || 1, v = a.t < T_.at + .1 && d > .58 ? Math.min(3.2, a.lunge / T_.at * 1.3) : 0; p.vx = (a.to.x - p.x) / d * v; p.vy = (a.to.y - p.y) / d * v; if (!v) a.lunge = 0; } if (!p.peer && old < T_.at && a.t >= T_.at) this.land(p, a); if (a.k === 'jitak' && old < .54 && a.t >= .54) A.S.play('bonk', .5 * (p === me ? 1 : this.near(p))); if (a.t >= T_.T) p.act = null; }
      const o = p.ouch; if (o && (o.t += dt) >= o.T) p.ouch = null; if (p.stun > 0) p.stun -= dt; if (p.dizzy > 0) p.dizzy = Math.max(0, p.dizzy - dt); if (p.mad > 0 && !p.chasing) p.mad = Math.max(0, p.mad - dt / 25); p.f.sleepy = p.dizzy > 0 ? .42 * clamp(p.dizzy, 0, 1) : 0;
      const h = p.hurt; if (!p.peer) { const r = dt / (p.care ? 14 : 48); for (const i of ['l', 'r', 'cl', 'cr', 'bump', 'nose']) h[i] = Math.max(0, h[i] - r); h.mess = Math.max(0, h.mess - dt / 26); h.tape += ((p.care && this.sore(p) > .12 ? 1 : 0) - h.tape) * (1 - Math.exp(-6 * dt)); if (p.care && this.sore(p) <= .02) p.care = 0; }
      p.f.hurtA.value.set(h.l, h.r, h.cl, h.cr); p.f.hurtB.value.set(h.bump, h.mess, h.nose, h.tape);
      if (p.dizzy > 0 && p.f.show && !(p === me && !A.third) && n < 60) { const c = p.head(); for (let i = 0; i < 5; i++) { const g = this.t * 3.4 + i * Math.PI * 2 / 5, w = clamp(p.dizzy * 2, 0, 1); V.set(c[0] + cos(g) * .17, c[2] + .17 + sin(g * 2) * .018, -c[1] + sin(g) * .17); Q.setFromAxisAngle(Y, g * 1.4 + i); M.compose(V, Q, W.setScalar(w)); this.stars.setMatrixAt(n++, M); } }
    }
    this.stars.count = n; if (n) this.stars.instanceMatrix.needsUpdate = true; for (const q of A.W.items) if (q.hot > 0) { q.hot -= dt; if (!q.held && !q.rest) this.hits(q); else q.hot = 0; }
    for (const o of this.pows) { o.t += dt; if (o.t > .95) o.e.remove(); else this.put(o); } this.pows = this.pows.filter((o) => o.t <= .95);
    // now and then somebody gets bored
    if (A.mode === 'play' && (A.net?.lead ?? true) && (this.bored -= dt) < 0) { this.bored = rnd(38, 75); const c = L.npc.filter((p) => p.main && !p.peer && p.seat?.s === p.home && p.seat.k >= 1 && !p.busy && !p.follow && !(p.dizzy > 0) && !(p.stun > 0) && !(p.greet > 0)); const p = c.length && pick(c), v = p && pick([...L.npc.filter((q) => q !== p && q.main && !q.away && Math.hypot(q.x - p.x, q.y - p.y) < 8), ...L.humans().filter((q) => Math.hypot(q.x - p.x, q.y - p.y) < 7)]); if (v) p.run = p.prank(v); }
  }
}
const V = new T.Vector3(), W = new T.Vector3(), Q = new T.Quaternion(), M = new T.Matrix4(), Y = new T.Vector3(0, 1, 0);

// what somebody at work does about it: written as steps, like the rest of their day
export const TRICKS = {
  // down on the floor, or slumped in the chair, until the stars are gone
  *daze() { const f = this.f; this.arm = ''; this.chasing = false; yield* this.wait(.35); if (!this.seat && !this.out) { const s = { x: f.x, y: f.y, z: 0, a: f.a, kind: 'floor' }; this.settle(s); } while (this.dizzy > .1) yield; if (this.seat && !this.seat.c && this.seat.kind === 'floor') yield* this.rise(); const by = this.by; if (by && Math.random() < .5) yield* this.revenge(by); if (this.follow) this.run = this.after(); },
  *revenge(by) {
    const L = this.L, J = L.jail; this.chasing = true; this.arm = ''; this.mad = 0; while (this.stun > 0) yield; this.say(pick(SAY.balas)); this.look(() => by.head(), 4); yield* this.wait(.45); let t = 9, n = Math.random() < .35 ? 2 : 1; const all = n, far = () => Math.hypot(by.x - this.x, by.y - this.y);
    if (this.seat) yield* this.rise();
    while (t > 0 && n > 0 && !(by.dizzy > 0)) {
      t -= this.dt; const d = far(), k = J.kinds(by); if (d < (this.seat ? 1.3 : by.seat ? 1.12 : .95)) { this.wx = this.wy = 0; const a = Math.atan2(-(by.x - this.x), by.y - this.y); if (!this.seat) yield* this.turn(a, .22); J.strike(this, by, Math.random() < .5 ? k[0] : k[1]); n--; yield* this.wait(.95); continue; }
      if (d > 2 && d < 7 && Math.random() < .22) { yield* this.turn(Math.atan2(-(by.x - this.x), by.y - this.y), .3); J.strike(this, by, 'botol'); n--; yield* this.wait(.9); continue; }
      const x = by.x, y = by.y; let w = .8; yield* this.go(x, y, { v: 2.9, chase: true, until: () => { w -= this.dt; t -= this.dt; return t < 0 || w < 0 || far() < (by.seat ? 1.05 : .82) || Math.hypot(by.x - x, by.y - y) > .6; } }); yield;
    }
    this.wx = this.wy = 0; this.say(pick(n < all ? SAY.puas : SAY.nyerah)); this.chasing = false; yield* this.wait(.9); if (this.follow) this.run = this.after();
  },
  *prank(v) {
    const L = this.L, J = L.jail; this.arm = ''; if (this.item) L.trash(this.item), this.item = null; this.gazeAt = null; this.look(() => v.head(), 3); if (Math.random() < .5) this.say(pick(SAY.iseng), 1.4); yield* this.wait(.9); const d = Math.hypot(v.x - this.x, v.y - this.y);
    if (d < 6 && Math.random() < .6) { J.strike(this, v, 'botol', Math.random() < .55 ? 'ball' : 'bottle'); yield* this.wait(.9); this.lookT = 0; this.arm = 'type'; yield* this.wait(3); return; }
    if (this.seat) yield* this.rise(); let t = 8; const near = () => Math.hypot(v.x - this.x, v.y - this.y) < (v.seat ? 1.05 : .85); while (t > 0 && !near()) { let w = 1.2; yield* this.go(v.x, v.y, { v: 1.3, chase: true, until: () => { w -= this.dt; t -= this.dt; return t < 0 || w < 0 || near(); } }); t -= this.dt; yield; } this.wx = this.wy = 0;
    if (near()) { yield* this.turn(Math.atan2(-(v.x - this.x), v.y - this.y), .3); const k = J.kinds(v); J.strike(this, v, pick([k[1], k[1], k[0]])); yield* this.wait(.95); this.say(pick(SAY.kabur)); }
  },
};
