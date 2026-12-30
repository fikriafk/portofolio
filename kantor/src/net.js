// Playing together: every browser talks straight to the others (WebRTC, by way of Trystero); there is no server of ours.
// Each player looks after their own body. Everybody who is not played is looked after by one of them, the one who came in first and is
// still looking at the screen. What travels is not a picture but how somebody stands: where, on what, holding what, with which bruises.
import { joinRoom } from '@trystero-p2p/nostr';
import { MAIN, LOOK } from './people.js';
import { NAME } from './use.js';
import { clamp, damp, wrap } from './world.js';

// the public servers over which two browsers find each other. Named here, or the library picks others whenever the room version changes
const RELAYS = ['nostrelay.circum.space', 'nostr.hifish.org', 'relay.fundstr.me', 'relay.nostr.net', 'relay.primal.net'].map((h) => `wss://${h}`);
const IDS = [...MAIN, 'a1', 'a2', 'a3', 'a4', 'b1', 'b2', 'b3', 'b4'], ARM = ['', 'type', 'phone', 'hold', 'clasp', 'push'], KIND = ['chair', 'sofa', 'desk', 'floor'], HURT = ['l', 'r', 'cl', 'cr', 'bump', 'mess', 'nose', 'tape'], SIZE = 25, INK = ['#1f4fb4', '#c22338', '#23242a', '#1e8a55', 'hapus'];
const sin = Math.sin, cos = Math.cos, i8 = (v) => clamp(Math.round(v), -127, 127), u8 = (v) => clamp(Math.round(v), 0, 255), r3 = (v) => Math.round(v * 1000) / 1000, num = (v) => typeof v === 'number' && isFinite(v);
export const code = () => { const a = 'abcdefghjkmnpqrstuvwxyz23456789', b = crypto.getRandomValues(new Uint8Array(10)); return [...b].map((v, i) => (i === 5 ? '-' : '') + a[v % a.length]).join(''); };

export class Net {
  constructor(A, room, { relays, changed } = {}) {
    this.A = A; this.L = A.life; this.id = room; this.changed = changed ?? (() => {}); this.peers = new Map(); this.links = new Set(); this.block = new Set(); this.me = null; this.t0 = Infinity; this.was = null; this.lead = true; this.clock = 0; this.tMe = this.tNpc = this.tObj = this.tHi = 0; this.sent = new Map(); this.state = 'cari'; this.sid = Math.random().toString(36).slice(2, 6); this.n = 0; this.known = new Map(); this.ink = []; this.lines = [];
    const W = A.W, O = A.office; this.kinds = [...new Set([...Object.keys(NAME), 'phone', 'umbrellaopen', ...W.obj.map((q) => q.m).sort()])]; this.things = [...W.chairs, W.by.trolley[0]]; this.regs = this.switches();
    this.room = joinRoom({ appId: 'ngantor-bareng-3', identity: 'none', maxUsers: MAIN.length, relayConfig: { urls: relays ?? RELAYS, warnOnRelayFailure: false } }, room); this.fast = this.room.makeAction('s'); this.slow = this.room.makeAction('e');
    this.fast.onMessage((d, c) => this.got(d, c, 0)); this.slow.onMessage((d, c) => this.got(d, c, 1));
    this.room.onPeerJoin(({ peerId }) => { this.links.add(peerId); this.state = 'ok'; this.hello(); this.changed(); }, { replay: true }); this.room.onPeerLeave(({ peerId }) => { this.links.delete(peerId); this.drop(peerId); });
    this.room.onError((e) => { this.err = e.code; if (e.code === 'relay-failed') this.state = 'gagal'; if (e.code === 'room-full' && !this.links.size) this.state = 'penuh'; if (e.code === 'peer-connect-failed') this.state = this.links.size ? 'ok' : 'buntu'; this.changed(); }); this.room.getSelf().then((s) => { this.me = s.peerId; });
    this.beat = setInterval(() => this.hello(), 2000); this.vis = () => this.hello(); document.addEventListener('visibilitychange', this.vis); this.last = performance.now();
    this.base(); O.board.net = (c, a, b) => { const s = [INK.indexOf(c), a.x, a.y, b.x, b.y].map((v, i) => (i ? Math.round(v * 2000) : v)); this.ink.push(s); this.lines.push(s); if (this.lines.length > 5000) this.lines.shift(); }; O.board.netWipe = () => { this.lines = []; this.ink = []; this.ev({ k: 'wipe' }); };
  }
  async leave() { clearInterval(this.beat); document.removeEventListener('visibilitychange', this.vis); this.A.office.board.net = this.A.office.board.netWipe = null; for (const id of [...this.peers.keys()]) this.peers.delete(id); this.lead = true; this.gone = true; this.roles(); this.A.net = null; try { await this.room.leave(); } catch {} }

  // ---- who is here
  get mine() { const L = this.L; return L.stage || !this.A.been ? null : L.me.id; }
  hello() {
    if (this.gone) return; const now = performance.now(); if (now - this.last > 9000) this.t0 = Date.now(); this.last = now; const c = this.mine; if (c !== this.was) { this.was = c; this.t0 = c ? Date.now() : Infinity; } this.tHi = 0;
    this.ev({ k: 'hi', c: c ? IDS.indexOf(c) : -1, t: c ? this.t0 : 0, h: document.hidden ? 1 : 0, n: [...this.links] });
  }
  drop(id) {
    const p = this.peers.get(id); if (!p) return; if (this.links.has(id)) return; this.peers.delete(id); const L = this.L; if (p.c) { if (!L.stage) this.A.say(`${LOOK[p.c].n} pulang.`); const q = L.all[p.c]; for (const o of this.A.W.items) if (o.away === id) { o.away = null; o.held = false; o.g.visible = true; Object.assign(o, { x: q.x, y: q.y, z: .05, vx: 0, vy: 0, vz: 0, rest: false, s: 1 }); } } this.roles(); this.changed();
  }
  // which player has this character. Two at once: the one who was first keeps it
  holder(c) { let b = null; for (const p of this.peers.values()) if (p.c === c && (!b || p.t < b.t || p.t === b.t && p.id < b.id)) b = p; return b; }
  taken(c) { return !!this.holder(c); }
  get count() { return this.peers.size + 1; }
  roles() {
    const L = this.L, mine = this.mine, now = performance.now(); let best = mine && !document.hidden ? { t: this.t0, id: this.me ?? '' } : null; for (const p of this.peers.values()) if (p.c && !p.h && now - p.at < 3000 && (!best || p.t < best.t || p.t === best.t && p.id < best.id)) best = p;
    const lead = !best || !best.at; this.boss = best?.at ? best.id : null; if (lead !== this.lead) { this.lead = lead; this.sent.clear(); }
    for (const id in L.all) {
      const p = L.all[id], h = p === L.me && mine ? null : this.holder(id), who = h?.id ?? null, peer = p === L.me ? false : !!who || !lead; p.away = !!h?.h;
      if (who !== (p.who ?? null)) { p.who = who; p.tag.classList.toggle('human', !!who); if (!L.stage) { if (who) { p.clear(); p.snap = true; } else { p.boss = null; p.follow = false; p.net = null; } } }
      if (peer !== !!p.peer) { p.peer = peer; p.run = null; p.busy = null; p.chasing = false; p.greet = 0; p.wx = p.wy = 0; if (!peer && !L.stage) { p.arm2 = ''; p.gazeAt = null; p.lookT = 0; if (p.seat?.c && p.seat.c === p.home.c && p.seat.s !== p.home) p.seat.s = p.home; if (p.item) p.run = (function* () { yield* p.sips(1); yield* p.drop(); if (p.follow && p.boss) yield* p.after(); })(); else if (p.follow && p.boss) p.run = p.after(); else if (p.seat) p.run = p.work(); } }
    }
    if (mine) { const h = this.holder(mine); if (h && (h.t < this.t0 || h.t === this.t0 && h.id < (this.me ?? ''))) this.A.moveOver?.(LOOK[mine].n); }
  }
  free() { return MAIN.find((c) => !this.taken(c) && c !== this.L.me.id) ?? null; }

  // ---- sending. Two who cannot reach each other hear each other through a third
  ev(o, target) { if (!this.gone && this.links.size) this.slow.send(o, target ? { target } : { target: this.reach() }).catch(() => {}); }
  reach() { return this.block.size ? [...this.links].filter((i) => !this.block.has(i)) : null; }
  got(d, { peerId, metadata }, slow) {
    if (this.gone || this.block.has(peerId)) return; const from = typeof metadata?.o === 'string' ? metadata.o : peerId; if (from === this.me) return;
    if (from === peerId) { const p = this.peers.get(from); if (p?.n) for (const a of this.links) { if (a === from || p.n.includes(a)) continue; const q = this.peers.get(a); if (!q?.n || q.n.includes(from)) continue; let via = this.me; for (const [i, x] of this.peers) if (i < via && x.n?.includes(a) && x.n.includes(from)) via = i; if (via === this.me) (slow ? this.slow : this.fast).send(d, { target: a, metadata: { o: from } }).catch(() => {}); } } else if (this.links.has(from) && !this.block.has(from)) return;
    try { slow ? this.event(d, from) : this.states(d, from); } catch (e) { console.warn('net', e); }
  }

  // ---- how somebody stands, in 25 bytes
  pack(p, b, o) {
    const A = this.A, me = p === this.L.me, v = new DataView(b.buffer, b.byteOffset + o, SIZE), P = A.P, f = p.f, s = me ? A.seat : p.seat, c = s?.c, item = me ? A.item && (A.item.open ? 'umbrellaopen' : A.item.m) : p.item?.m, h = p.hurt; let ly = 0, lp = 0, look = 0;
    if (me) { const d = A.dir(); ly = Math.atan2(-d.x, -d.z); lp = Math.asin(clamp(d.y, -1, 1)); look = 1; } else if (f.look2) { const q = p.head(), X = f.look2[0] - q[0], Y = f.look2[1] - q[1], Z = f.look2[2] - q[2]; ly = Math.atan2(-X, Y); lp = Math.atan2(Z, Math.hypot(X, Y)); look = 1; }
    v.setUint8(0, IDS.indexOf(p.id)); v.setUint8(1, (s ? 1 : 0) | (p.reach ? 2 : 0) | (p.arm2 === 'talk' ? 4 : 0) | (me && A.office.spray ? 8 : 0) | (look ? 16 : 0) | (p.care ? 32 : 0)); v.setUint8(2, Math.max(0, ARM.indexOf(me ? (A.cart ? 'push' : item ? 'hold' : A.mode === 'laptop' && c ? 'type' : '') : p.arm))); v.setUint8(3, item ? this.kinds.indexOf(item) + 1 : 0);
    const x = s ? c?.x ?? s.x : me ? P.x : f.x, y = s ? c?.y ?? s.y : me ? P.y : f.y, a = s ? c?.a ?? s.a : me ? P.yaw : f.a; v.setInt16(4, x * 500); v.setInt16(6, y * 500); v.setInt16(8, wrap(a) * 10000); v.setInt8(10, i8((s ? 0 : me ? A.rise ? 0 : P.vx : p.vx) * 18)); v.setInt8(11, i8((s ? 0 : me ? A.rise ? 0 : P.vy : p.vy) * 18)); v.setInt8(12, i8(ly * 40)); v.setInt8(13, i8(lp * 80));
    if (s) { const k = me ? (s.floor || s.z === 0 ? 'floor' : c ? 'chair' : s.soft ? (s.t === 'sofa' ? 'sofa' : 'chair') : 'desk') : s.kind; v.setUint8(14, Math.max(0, KIND.indexOf(k))); v.setUint8(15, c ? this.A.W.chairs.indexOf(c) : 255); v.setUint8(16, u8((s.z ?? 0) * 100)); }
    v.setUint8(17, u8((p.waveT ?? 0) * 100)); v.setUint8(18, u8((me ? A.sip * 1.5 : p.sipT) * 100)); v.setUint8(19, u8(p.dizzy * 25)); for (let i = 0; i < 4; i++) v.setUint8(20 + i, Math.round(h[HURT[i * 2]] * 15) << 4 | Math.round(h[HURT[i * 2 + 1]] * 15)); v.setUint8(24, p.follow && p.boss ? IDS.indexOf(p.boss.id) + 1 : 0);
  }
  states(d, from) {
    if (!(d instanceof Uint8Array) || d.length % SIZE) return; const peer = this.peers.get(from); if (!peer) return; peer.at = performance.now(); const L = this.L;
    for (let o = 0; o < d.length; o += SIZE) {
      const v = new DataView(d.buffer, d.byteOffset + o, SIZE), id = IDS[v.getUint8(0)], p = L.all[id]; if (!p || (peer.c === id ? this.holder(id) !== peer : from !== this.boss || this.taken(id)) || p === L.me && this.mine) continue; const fl = v.getUint8(1), h = {}; for (let i = 0; i < 4; i++) { const b = v.getUint8(20 + i); h[HURT[i * 2]] = (b >> 4) / 15; h[HURT[i * 2 + 1]] = (b & 15) / 15; }
      p.net = { at: performance.now(), x: v.getInt16(4) / 500, y: v.getInt16(6) / 500, a: v.getInt16(8) / 10000, vx: v.getInt8(10) / 18, vy: v.getInt8(11) / 18, ly: v.getInt8(12) / 40, lp: v.getInt8(13) / 80, seat: fl & 1 ? { k: KIND[v.getUint8(14)] ?? 'chair', c: L.W.chairs[v.getUint8(15)] ?? null, z: v.getUint8(16) / 100 } : null, reach: fl & 2 ? 1 : 0, talk: fl & 4, spray: fl & 8, look: fl & 16, care: fl & 32 ? 1 : 0, arm: ARM[v.getUint8(2)] ?? '', item: this.kinds[v.getUint8(3) - 1] ?? null, wave: v.getUint8(17) / 100, sip: v.getUint8(18) / 100, dizzy: v.getUint8(19) / 25, hurt: h, boss: L.all[IDS[v.getUint8(24) - 1]] ?? null };
    }
  }
  // move a body looked after elsewhere to where it should be by now
  drive(p, dt) {
    const s = p.net, f = p.f, L = this.L; if (!s) { p.vx = p.vy = 0; p.step(dt, false); return; } const age = Math.min(.25, (performance.now() - s.at) / 1000), far = Math.hypot(s.x - f.x, s.y - f.y), snap = p.snap || far > 3; p.snap = false; const e = 1 - Math.exp(-9 * dt);
    if (s.seat) {
      const { c, k, z } = s.seat, key = k + '|' + (c ? L.W.chairs.indexOf(c) : z.toFixed(2)); if (!p.seat || p.seat.key !== key || !c && Math.hypot(p.seat.x - s.x, p.seat.y - s.y) > .5) { if (p.seat) p.leave(true); p.out = null; if (snap) { f.x = s.x; f.y = s.y; f.a = s.a; } const so = !c && L.sofa.find((q) => Math.hypot(q.x - s.x, q.y - s.y) < .3 && Math.abs(q.z - z) < .1), o = c ? c === p.home.c && !p.who ? p.home : { c } : so || { x: s.x, y: s.y, z, a: s.a, kind: k }; if (c?.who && c.who !== p) c.who.leave(true); p.settle(o, snap); p.seat.key = key; if (c) { p.seat.x = s.x; p.seat.y = s.y; p.seat.a = s.a; } }
      else if (c) { const q = p.seat, g = snap ? 1 : e; q.x += (s.x - q.x) * g; q.y += (s.y - q.y) * g; q.a = wrap(q.a + wrap(s.a - q.a) * g); }
    } else {
      if (p.seat) { p.leave(); p.out = snap ? null : { k: 0, fx: f.x, fy: f.y, x: s.x, y: s.y }; if (L.close(p, 7)) L.A.S.play('stand', .35); } if (p.out) { p.out.x = s.x; p.out.y = s.y; if (p.out.k >= 1) p.out = null; }
      if (!p.out) { if (snap) { f.x = s.x; f.y = s.y; f.a = s.a; p.vx = s.vx; p.vy = s.vy; } else { p.vx += (s.vx - p.vx) * (1 - Math.exp(-16 * dt)); p.vy += (s.vy - p.vy) * (1 - Math.exp(-16 * dt)); f.x += p.vx * dt; f.y += p.vy * dt; f.x += (s.x + s.vx * age - f.x) * e; f.y += (s.y + s.vy * age - f.y) * e; const st = Math.hypot(s.x - f.x, s.y - f.y); if (st > .12 && Math.hypot(s.vx, s.vy) < .1) { p.vx = (s.x - f.x) * 5; p.vy = (s.y - f.y) * 5; } } } f.a = wrap(f.a + wrap(s.a - f.a) * (1 - Math.exp(-12 * dt)));
    }
    p.arm = p.act ? '' : s.arm; p.arm2 = s.talk ? 'talk' : ''; p.reach = s.reach; p.care = s.care; p.follow = !!s.boss; p.boss = s.boss; if (s.wave > p.waveT + .3) { p.waveT = s.wave; s.wave = 0; } if (s.sip > p.sipT + .3) { p.sipT = s.sip; s.sip = 0; } if (Math.abs(s.dizzy - age - p.dizzy) > .4) p.dizzy = s.dizzy; const j = 1 - Math.exp(-10 * dt); for (const k of HURT) p.hurt[k] += (s.hurt[k] - p.hurt[k]) * j;
    if (s.look) { const h = p.head(), c = cos(s.lp) * 4; p.gazeAt = [h[0] - sin(s.ly) * c, h[1] + cos(s.ly) * c, h[2] + sin(s.lp) * 4]; } else p.gazeAt = null; p.lookT = 0;
    if ((p.item?.m ?? null) !== s.item) { if (p.item) L.trash(p.item); p.item = s.item ? L.make(s.item, p) : null; if (p.item) p.item.prop = true; } p.spray = s.spray; p.step(dt, false);
  }

  // ---- things: chairs and the trolley, what lies about, doors and lamps
  switches() {
    const { A } = this, { W } = A, O = A.office, S = A.S, near = (q) => clamp(1 - Math.hypot(q.x - A.P.x, q.y - A.P.y) / 9, 0, 1), o = []; for (const q of [...W.doors, ...(W.by.fryer ?? [])]) o.push([() => q.to, (v) => { q.to = clamp(v, 0, 1); if (v && near(q) > 0) S.play('open', near(q)); }]); for (let i = 0; i < 3; i++) o.push([() => A.lamp[i], (v) => { A.lamp[i] = v ? 1 : 0; S.play('sw', .5); }]); o.push([() => A.time, (v) => { A.time = clamp(v | 0, 0, 2); A.hud(); }]);
    for (const b of W.blinds) o.push([() => r3(b.to), (v) => (b.to = clamp(v, .25, b.H))]); const ps = W.by.pscreen[0]; o.push([() => r3(ps.to), (v) => (ps.to = clamp(v, ps.h, ps.H))], [() => +O.pj.visible, (v) => { O.pj.visible = !!v; O.reel.k = 9; }], [() => +O.tv.visible, (v) => { O.tv.visible = !!v; O.reel.k = 9; }], [() => O.reel.n, (v) => { O.reel.n = v & 3; O.reel.k = 9; }]); for (const m of O.mons) o.push([() => +m.on(), (v) => m.set(!!v)]); return o;
  }
  base() { this.rv = this.regs.map((r) => r[0]()); for (const c of this.things) { c.sx = c.x; c.sy = c.y; c.sa = c.a; c.to_ = null; } for (const q of this.A.W.items) { if (q.prop) continue; q.id ??= this.sid + this.n++; q.s = q.held ? 0 : q.rest ? 2 : 1; } }
  flat(q) { return [q.id, this.kinds.indexOf(q.m), r3(q.x), r3(q.y), r3(q.z), r3(q.vx), r3(q.vy), r3(q.vz), r3(q.a), q.rest ? 1 : 0, q.tex ?? 0]; }
  objects() {
    const { A } = this, { W } = A, rg = []; this.regs.forEach((r, i) => { const v = r[0](); if (v !== this.rv[i]) { this.rv[i] = v; rg.push([i, v]); } }); if (rg.length) this.ev({ k: 'rg', a: rg });
    const ch = []; this.things.forEach((c, i) => { if (c.ridden && i < W.chairs.length) { c.sx = c.x; c.sy = c.y; c.sa = c.a; c.to_ = null; return; } if (c.to_) return; if (Math.hypot(c.x - c.sx, c.y - c.sy) > .012 || Math.abs(wrap(c.a - c.sa)) > .03) { c.sx = c.x; c.sy = c.y; c.sa = c.a; ch.push([i, r3(c.x), r3(c.y), r3(c.a)]); } }); if (ch.length) this.ev({ k: 'ch', a: ch });
    const it = [], ids = new Map(); for (const q of W.items) { if (q.prop) { if (q.held) continue; q.prop = false; q.id = null; q.s = 0; } q.id ??= this.sid + this.n++; ids.set(q.id, q); if (q.away) continue; if (q.held) { if (q.s) { q.s = 0; this.ev({ k: 'go', i: q.id }); } continue; } const st = q.rest ? 2 : 1; if (!q.s || q.own && q.s === 1 && st === 2) { q.own = true; q.s = st; it.push(this.flat(q)); } } for (const [i, q] of this.known) if (!ids.has(i) && q.s) this.ev({ k: 'go', i }); this.known = ids; if (it.length) this.ev({ k: 'it', a: it });
    if (this.ink.length) this.ev({ k: 'ln', a: this.ink.splice(0, 200) });
  }
  item(a, from) {
    if (!Array.isArray(a) || !a.slice(2, 9).every(num) || typeof a[0] !== 'string') return; const { A } = this, { W } = A, m = this.kinds[a[1]]; if (!m) return; let q = W.items.find((o) => o.id === a[0]); if (q && q === A.item) return; if (!q) { q = A.spawn(m, a[2], a[3], a[4], a[8], a[10] ? A.office.board.sheet(a[10] === 2) : null); q.id = a[0]; q.tex = a[10]; } q.away = null; q.held = false; q.own = false; q.g.visible = true; q.g.scale.setScalar(1); q.binned = false; const rest = !!a[9]; Object.assign(q, { x: a[2], y: a[3], z: a[4], vx: a[5], vy: a[6], vz: a[7], a: a[8], rest, s: rest ? 2 : 1, spin: q.spin ?? 0 }); if (rest) { q.g.position.set(q.x, q.z, -q.y); q.g.rotation.set(0, q.a, 0); } this.known.set(q.id, q);
  }
  took(i, from) { const { A } = this, q = A.W.items.find((o) => o.id === i); if (!q || q === A.item) return; this.known.delete(i); q.s = 0; if (i[0] === '_') { q.held = true; q.away = from; q.g.visible = false; } else this.L.trash(q); }
  world() { const W = this.A.W; return { rg: this.regs.map((r) => r[0]()), ch: this.things.map((c) => [r3(c.x), r3(c.y), r3(c.a)]), it: W.items.filter((q) => !q.held && !q.prop && q.id).map((q) => this.flat(q)), ln: this.lines, hd: W.items.filter((q) => q.id?.[0] === '_' && (q.away || q === this.A.item)).map((q) => [q.id, q.away || this.me]) }; }
  setWorld(o) {
    const { A } = this, { W } = A; o.rg?.forEach((v, i) => { if (num(v) && this.regs[i] && this.regs[i][0]() !== v) this.regs[i][1](v); }); o.ch?.forEach((v, i) => { const c = this.things[i]; if (c && v.every(num) && c !== A.seat?.c) { c.x = v[0]; c.y = v[1]; c.a = v[2]; c.vx = c.vy = c.w = 0; if (c.g && i >= W.chairs.length) { c.g.position.set(c.x, 0, -c.y); c.g.rotation.y = c.a; } } });
    if (Array.isArray(o.it)) { const ids = new Set(o.it.map((a) => a[0])); for (const q of [...W.items]) if (q.id && !ids.has(q.id) && !q.held && !q.prop) this.took(q.id, 'x'); if (Array.isArray(o.hd)) for (const [i, who] of o.hd) { const q = W.items.find((w) => w.id === i); if (q && q.away) q.away = who; } o.it.forEach((a) => this.item(a)); } if (Array.isArray(o.ln)) { A.office.board.fresh(); this.lines = []; o.ln.forEach((s) => this.stroke(s)); } this.base(); for (const id in this.L.all) this.L.all[id].snap = true;
  }
  stroke(s) { if (!Array.isArray(s) || !s.every(num) || !INK[s[0]]) return; const B = this.A.office.board, c = B.col, n = B.net; B.net = null; B.col = INK[s[0]]; B.line({ x: s[1] / 2000, y: s[2] / 2000 }, { x: s[3] / 2000, y: s[4] / 2000 }); B.col = c; B.net = n; this.lines.push(s); }

  // ---- things that happen once
  event(e, from) {
    if (!e || typeof e !== 'object') return; const { A, L } = this, J = L.jail; if (e.to && e.to !== this.me) return; const P = (i) => L.all[IDS[i]];
    if (e.k === 'hi') {
      let p = this.peers.get(from); const isNew = !p; if (!p) this.peers.set(from, (p = { id: from, c: null })); p.at = performance.now(); const c = MAIN[e.c] ?? null, old = p.c; p.c = c; p.t = num(e.t) ? e.t : 0; p.h = !!e.h; p.n = Array.isArray(e.n) ? e.n.filter((i) => typeof i === 'string').slice(0, 20) : []; if (isNew) this.hello(); this.roles(); if (c !== old && this.holder(c) === p) { if (!L.stage && A.been) { A.say(`${LOOK[c].n} masuk kantor.`); A.S.play('good', .5); A.done('online'); } } if (c !== old || isNew) this.changed(); return;
    }
    if (!this.peers.has(from)) return; this.peers.get(from).at = performance.now();
    if (e.k === 'ask') { if (this.lead && this.mine) this.ev({ k: 'world', to: from, ...this.world() }); return; } if (L.stage) return;
    if (e.k === 'world') { this.setWorld(e); return; }
    if (e.k === 'say') { const p = P(e.p); if (p?.peer && typeof e.s === 'string') { p.say_ = e.s.slice(0, 90); p.sayT = clamp(+e.t || 2, .5, 6); p.f.talk = .5 + p.say_.length * .045; } }
    else if (e.k === 'act') { const p = P(e.p), t = P(e.o); if (p?.peer && t && ['tonjok', 'jambak', 'jitak', 'botol'].includes(e.w)) { p.act = { k: e.w, t: 0, to: t }; p.waveT = 0; A.S.play('whoosh', .8 * J.near(p)); } }
    else if (e.k === 'fx') { const p = P(e.p); if (p && J.known(e.w)) J.fx(p, e.w); }
    else if (e.k === 'ow') { const p = P(e.p); if (p?.peer && J.known(e.w)) p.ouch = { t: 0, T: e.w === 'jambak' ? 1.7 : 1.5, k: e.w, fx: clamp(+e.x || 0, -1, 1), fz: clamp(+e.z || 0, -1, 1), r: e.r > 0 ? 1 : -1 }; if (p?.peer && e.d) J.pow(p, 'PUSING!', 0, .25); }
    else if (e.k === 'hurt') { const p = P(e.p), by = P(e.o); if (p && by && J.known(e.w) && J.mine(p)) J.take(p, e.w, by); }
    else if (e.k === 'do') { const p = P(e.p), by = P(e.o); if (p && by && J.mine(p)) L.asked(p, e.w, by, this.kinds[e.m]); }
    else if (e.k === 'rg') e.a?.forEach?.(([i, v]) => { const r = this.regs[i]; if (r && num(v)) { r[1](v); this.rv[i] = r[0](); } });
    else if (e.k === 'ch') e.a?.forEach?.((v) => { const c = this.things[v[0]]; if (c && v.every(num) && !c.ridden) { c.to_ = v.slice(1); c.vx = c.vy = c.w = 0; } });
    else if (e.k === 'it') e.a?.forEach?.((a) => this.item(a, from)); else if (e.k === 'go') { if (typeof e.i === 'string') this.took(e.i, from); } else if (e.k === 'ln') e.a?.forEach?.((s) => this.stroke(s)); else if (e.k === 'wipe') { const B = A.office.board, n = B.netWipe; B.netWipe = null; B.wipe(); B.netWipe = n; this.lines = []; }
  }
  // called from the game
  say(p, s, t) { this.ev({ k: 'say', p: IDS.indexOf(p.id), s, t: r3(t) }); }
  act(p, o, w) { this.ev({ k: 'act', p: IDS.indexOf(p.id), o: IDS.indexOf(o.id), w }); }
  fx(p, w) { this.ev({ k: 'fx', p: IDS.indexOf(p.id), w }); }
  hurt(p, w, by) { this.ev({ k: 'hurt', p: IDS.indexOf(p.id), o: IDS.indexOf(by.id), w }); }
  ow(p, w, o, d) { this.ev({ k: 'ow', p: IDS.indexOf(p.id), w, x: r3(o.fx), z: r3(o.fz), r: o.r, d: d ? 1 : 0 }); }
  ask(p, w, m) { this.ev({ k: 'do', p: IDS.indexOf(p.id), o: IDS.indexOf(this.L.me.id), w, m: m ? this.kinds.indexOf(m) : -1 }); }
  toss(q) { q.id ??= this.sid + this.n++; q.own = true; q.s = 1; this.ev({ k: 'it', a: [this.flat(q)] }); }
  enter() { this.hello(); this.base(); this.roles(); for (const id in this.L.all) { const p = this.L.all[id]; p.snap = true; } if (!this.lead) this.ev({ k: 'ask' }); }

  step(dt) {
    if (this.gone) return; const now = performance.now(), L = this.L; this.last = now; for (const [id, p] of this.peers) if (now - p.at > (this.links.has(id) ? 30000 : 7000)) { this.links.delete(id); this.drop(id); } if (this.mine !== this.was) this.hello(); this.roles();
    for (const c of this.things) if (c.to_) { if (c.ridden && c !== this.things.at(-1)) { c.to_ = null; continue; } const [x, y, a] = c.to_; c.x = damp(c.x, x, 14, dt); c.y = damp(c.y, y, 14, dt); c.a += wrap(a - c.a) * (1 - Math.exp(-14 * dt)); if (Math.hypot(c.x - x, c.y - y) < .004 && Math.abs(wrap(c.a - a)) < .02) c.to_ = null; c.sx = c.x; c.sy = c.y; c.sa = c.a; if (c === this.things.at(-1)) { c.g.position.set(c.x, 0, -c.y); c.g.rotation.y = c.a; } }
    if (!this.links.size || !this.mine) return; const who = []; if ((this.tMe += dt) > .08) { this.tMe = 0; who.push(L.me); } if (this.lead && (this.tNpc += dt) > .12) { this.tNpc = 0; for (const p of L.npc) if (!p.who) who.push(p); } if (who.length) { const b = new Uint8Array(who.length * SIZE); let n = 0; for (const p of who) { this.pack(p, b, n * SIZE); const k = String.fromCharCode(...b.subarray(n * SIZE, (n + 1) * SIZE)), o = this.sent.get(p.id); if (o && o.k === k && now - o.t < (p === L.me ? 900 : 2200)) continue; this.sent.set(p.id, { k, t: now }); n++; } if (n) this.fast.send(b.slice(0, n * SIZE), { target: this.reach() }).catch(() => {}); }
    if ((this.tObj += dt) > .1) { this.tObj = 0; this.objects(); }
  }
}
