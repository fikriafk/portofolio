// Thumbs instead of keys: a stick that appears under the left thumb, buttons that change with what you are doing, and the rest of the
// glass turns the view. Everything ends in the same controls the keyboard uses.
import { scr, at } from './screen.js';

const clamp = (v, a, b) => Math.min(b, Math.max(a, v)), wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a)), R = 54;
export class Touch {
  constructor(G, { live, map, open, pause }) {
    Object.assign(this, { G, live, open, box: null, f: new Map(), x: 0, y: 0, m: 0, look: 9, tap: 0, was: {} }); const K = this.K = G.k, box = document.createElement('div'); box.id = 'pad'; this.box = box;
    box.innerHTML = '<div id="stick"><i></i></div>' + ['big', 'speed', 'roll', 'land', 'swap', 'act', 'pause'].map((k) => `<button data-k="${k}" class="pb p-${k}" tabindex="-1"></button>`).join(''); document.querySelector('#hud').after(box);
    this.stick = box.querySelector('#stick'); this.knob = this.stick.firstChild; this.b = Object.fromEntries([...box.querySelectorAll('button')].map((b) => [b.dataset.k, b])); this.b.pause.setAttribute('aria-label', 'Pause'); document.querySelector('#map').dataset.k = document.querySelector('#log').dataset.k = 'map';
    const go = this.go = {
      big: [() => { const w = this.was.big; if (w === 'Fire') K.Fire = true; else if (w === 'Fly') G.toggleFlight(); else K.Space = true; }, () => { K.Fire = K.Space = false; }],
      speed: [() => { if (this.was.speed === 'Fire') { K.Fire = true; return; } const n = performance.now(); K.KeyW = true; if (n - this.tap < 340) G.boost(); this.tap = n; }, () => { K.KeyW = K.Fire = false; }],
      roll: [() => G.dodge()], land: [() => G.toggleFlight()], swap: [() => G.swap()], act: [() => G.interact()], map: [() => { map(); this.label(); }], pause: [pause], job: [() => G.quests.skip()],
    };
    const on = (t, f) => addEventListener(t, f, { passive: false }), mine = (e) => e.pointerType !== 'mouse' || scr.fake;
    on('touchstart', (e) => { if (live() && e.cancelable) e.preventDefault(); }); on('touchmove', (e) => { if (live() && e.cancelable) e.preventDefault(); }); on('gesturestart', (e) => e.preventDefault());
    on('pointerdown', (e) => {
      if (!live() || !mine(e)) return; const [x, y] = at(e), k = e.target.closest?.('[data-k]')?.dataset.k, o = { x, y, k }; this.f.set(e.pointerId, o); if (open() && !k && !e.target.closest?.('#log')) { map(); this.label(); this.f.delete(e.pointerId); return; } if (k) { this.b[k]?.classList.add('down'); go[k][0](); return; }
      if (x < scr.w * .44 && ![...this.f.values()].some((p) => p.stick)) { o.stick = true; o.cx = clamp(x, R + 14, scr.w * .4); o.cy = clamp(y, R + 14, scr.h - R - 14); this.stick.style.transform = `translate(${o.cx}px,${o.cy}px)`; this.stick.classList.add('on'); this.push(o, x, y); }
    });
    on('pointermove', (e) => { const o = this.f.get(e.pointerId); if (!o) return; const [x, y] = at(e); if (o.stick) this.push(o, x, y); else if (!o.k || o.k === 'big' || o.k === 'speed') { const s = G.st === 'fly' ? 2.1 : 2.7; G.mouse((x - o.x) * s, (y - o.y) * s); this.look = 0; } o.x = x; o.y = y; });
    const up = (e) => { const o = this.f.get(e.pointerId); if (!o) return; this.f.delete(e.pointerId); if (o.k) { go[o.k][1]?.(); this.b[o.k]?.classList.remove('down'); } if (o.stick) this.rest(); }; on('pointerup', up); on('pointercancel', up);
  }
  push(o, x, y) { let X = x - o.cx, Y = y - o.cy; const l = Math.hypot(X, Y), k = Math.min(l, R) / Math.max(l, 1); X *= k; Y *= k; this.knob.style.transform = `translate(${X}px,${Y}px)`; const m = clamp((Math.min(l, R) / R - .12) / .82, 0, 1), n = Math.max(Math.hypot(X, Y), .01); this.x = X / n * m; this.y = -Y / n * m; this.m = m; }
  rest() { this.x = this.y = this.m = 0; this.knob.style.transform = ''; this.stick.classList.remove('on'); this.stick.style.transform = ''; }
  release() { for (const o of this.f.values()) if (o.k) { this.go[o.k][1]?.(); this.b[o.k]?.classList.remove('down'); } this.f.clear(); this.rest(); this.G.stick = null; }
  // what each button says right now; an empty word hides it
  label() { this.box.classList.toggle('off', this.open());
    const G = this.G, s = G.st, air = s === 'fly' || s === 'takeoff' || s === 'land', herd = G.herd().length > 0, L = G.L, own = G.claimable(), call = L && L.m !== 'come' && L.m !== 'set' && !L.call;
    this.show('big', air ? 'Fire' : s === 'walk' ? 'Jump' : s === 'ride' ? 'Fly' : s === 'fall' ? 'Slow' : ''); this.show('speed', air ? 'Speed' : s === 'ride' ? 'Fire' : ''); this.show('roll', s === 'fly' ? 'Roll' : ''); this.show('land', s === 'fly' && !G.me.old ? 'Land' : ''); this.show('swap', herd && (s === 'fly' || s === 'walk') ? 'Swap' : '');
    this.show('act', own ? 'Ride' : s === 'walk' ? (L ? (L.m === 'orbit' ? 'Call' : '') : G.near() ? 'Mount' : '') : s === 'ride' ? 'Get off' : (s === 'fall' || s === 'swim') && call ? 'Call' : ''); this.show('pause', 'II'); this.b.act.classList.toggle('hot', !!own);
  }
  show(k, w) { if (this.was[k] === w) return; const e = this.b[k]; if (this.was[k] && this.K) for (const o of this.f.values()) if (o.k === k) this.go[k][1]?.(); this.was[k] = w; if (w) e.textContent = w; e.classList.toggle('on', !!w); }
  update(dt) {
    const G = this.G, s = G.st, K = this.K, air = s === 'fly' || s === 'takeoff'; this.label(); this.look += dt; if (!dt) return;
    if (!air) {
      this.lead = false;      G.stick = this.m > 0 ? this : null; const fast = this.m > .8; G.dash = fast && (s === 'walk' || s === 'ride'); K.ShiftLeft = fast && s === 'swim'; if (s === 'land') G.stick = null;
      if (this.m && this.look > .35 && s !== 'mount' && s !== 'dismount' && s !== 'dead') G.camYaw -= this.x * (this.y < -.5 ? .35 : 1.15) * dt; return;      // the view follows where you walk
    }
    // in the air the stick points the nose; let go and the dragon levels out by itself
    K.ShiftLeft = G.dash = false; G.stick = this.m > 0 ? this : null; const e = wrap(G.camYaw - G.d.yaw), x = this.x * Math.abs(this.x) * .45 + this.x * .55; if (this.m) { this.lead = true; if (Math.abs(e) < .8 || e * x > 0) G.camYaw -= x * 1.45 * dt; } else if (this.lead) { if (this.look < .1 || Math.abs(e) < .04) this.lead = false; else G.camYaw -= e * (1 - Math.exp(-1.6 * dt)); }      // a released stick stops the turn; a dragged view keeps it
    const y = this.y, aim = K.Fire && G.blasts.lock; if (this.m > .1 && (Math.abs(y) > .16 || this.look > 1)) { const w = Math.abs(y) < .16 ? 0 : y > 0 ? y * .68 : y * .95; G.camPitch += (w - G.camPitch) * (1 - Math.exp(-2.6 * dt)); G.idleM = 0; } else if (this.look > 1.1 && !aim) G.camPitch += (0 - G.camPitch) * (1 - Math.exp(-1.3 * dt));
    if (aim) {      // a steadying hand while the trigger is held
      const p = aim.pos || aim.p, X = p.x - G.cam.x, Y = p.y - G.cam.y, Z = p.z - G.cam.z, k = 1 - Math.exp(-3.2 * (1 - .6 * this.m) * dt); G.camYaw += clamp(wrap(Math.atan2(X, Z) - G.camYaw), -.5, .5) * k; if (Math.abs(y) < .3) { G.camPitch += clamp(Math.atan2(Y, Math.hypot(X, Z)) + .05 - G.camPitch, -.5, .5) * k; G.idleM = 0; }
    }
  }
}
