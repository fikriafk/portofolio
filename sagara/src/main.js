import * as THREE from 'three/webgpu';
import { U, TOD } from './env.js';
import { QUALITY } from './quality.js';
import { buildWorld } from './world.js';
import { makePost } from './post.js';
import { Play } from './game/play.js';
import { Sound } from './game/audio.js';
import { height } from './world/terrain.js';
import { T, N } from './env.js';
import { CLAN } from './game/clans.js';
import { Hud } from './game/hud.js';
import { capture } from './capture.js';
import { makeMini, finishAll } from './mini.js';

const Q = new URLSearchParams(location.search), $ = (s) => document.querySelector(s), headless = Q.has('test');
const qn = Q.get('q') || (() => { try { return localStorage.getItem('sagara.q2'); } catch { return null; } })() || 'fast', q = { ...(QUALITY[qn] || QUALITY.fast) };
const canvas = $('#c'), renderer = new THREE.WebGPURenderer({ canvas, antialias: false, powerPreference: 'high-performance', trackTimestamp: false });
await renderer.init(); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.toneMapping = THREE.NoToneMapping; if (q.mini) { renderer.shadowMap.enabled = false; renderer.outputColorSpace = THREE.LinearSRGBColorSpace; }
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(55, 1, .15, 30000);
let n = 0; const W = await buildWorld(renderer, scene, q, () => { $('#load u').style.width = (++n / 6 * 60) + '%'; });
const snd = new Sound(), G = await Play.load(scene, W, snd, { sagara: Q.get('sagara') || (q.mini ? './baked/sagara_s.glb' : null), raka: Q.get('raka') || (q.mini ? './baked/raka_s.glb' : null) });
if (q.mini) finishAll(scene); const post = q.mini ? makeMini(renderer, scene, camera, G) : makePost(renderer, scene, camera, q);
let dyn = 1; const LOW = q.mini ? .6 : .5; const size = (w = innerWidth, h = innerHeight, pr = Math.min(devicePixelRatio, Math.sqrt(q.mp * 1e6 / (w * h))) * dyn) => { if (q.mini) { post.setSize(Math.round(w * pr), Math.round(h * pr)); pr = Math.max(pr, Math.min(devicePixelRatio, Math.sqrt(2.1e6 / (w * h)))); } if (renderer.getPixelRatio() !== pr) renderer.setPixelRatio(pr); { const z = renderer.getSize(new THREE.Vector2()); if (z.x !== w || z.y !== h) renderer.setSize(w, h, false); } camera.aspect = w / h; camera.updateProjectionMatrix(); W.csm.camera && W.csm.updateFrustums(); }; size(); addEventListener('resize', () => { size(); dirty = 2; });
let frame = 0, lf = 0, dirty = 2; const draw = () => { U.frame.value = frame++ % 64; post.E.exposure.value = W.tod.exp; post.render(); };
const view = () => { camera.position.copy(G.cam); camera.up.set(0, 1, 0); camera.lookAt(G.look); camera.rotateZ(-(G.roll || 0)); if (Math.abs(camera.fov - G.fov) > .02) { camera.fov = G.fov; camera.updateProjectionMatrix(); if (Math.abs(lf - G.fov) > 1.5 && W.csm.camera) { lf = G.fov; W.csm.updateFrustums(); } } post.E.focus.value = G.cam.distanceTo(G.r.pos); post.E.bokeh.value = G.st === 'walk' ? .22 : .08; };
// time of day eases between presets
let tr = null; const NAMES = { day: 'Bright day', golden: 'Golden hour', dawn: 'Dawn', night: 'Moonlit night', storm: 'Storm' };
const setTOD = (k, ease = 5) => { if (!TOD[k] || k === W.name) return; if (!ease || q.mini) { W.tod = { ...TOD[k] }; W.name = k; W.relight(); return; } tr = { a: { ...W.tod }, b: TOD[k], t: 0, T: ease, n: 0 }; W.name = k; marks(); };
const tickTOD = (dt) => { if (!tr) return; tr.t += dt; tr.n += dt; if (tr.n < .12 && tr.t < tr.T) return; tr.n = 0; let f = Math.min(tr.t / tr.T, 1); const s = f * f * (3 - 2 * f); for (const k in tr.b) W.tod[k] = typeof tr.b[k] === 'number' ? tr.a[k] + (tr.b[k] - tr.a[k]) * s : f < .5 ? tr.a[k] : tr.b[k]; W.relight(); if (f >= 1) tr = null; };
const sim = (dt) => { U.time.value += dt; G.update(dt); tickTOD(dt); const c = G.cam, x = Math.min(N - 1, Math.max(0, Math.floor((c.x + 1024) / 2))), z = Math.min(N - 1, Math.max(0, Math.floor((c.z + 1024) / 2))); snd.update({ speed: G.st === 'fall' ? Math.min(60, G.r.vel.length() * 1.3) : G.r.ride < .5 ? 3 : G.v, y: Math.max(c.y, 0), shore: Math.abs(T.shore[z * N + x]), fall: Math.hypot(c.x + 70, c.y - 20, c.z + 128), fly: G.st === 'fly', war: G.wilds.war && G.st !== 'dead', storm: U.storm.value }); };
const S = window.__sagara = { W, U, G, scene, camera, renderer, post, THREE, q, snd, sim, view, height };
S.setTOD = (k) => setTOD(k, 0);
S.run = (sec, dt = 1 / 60) => { for (let i = 0; i < Math.round(sec / dt); i++) sim(dt); };
S.shot = async (w, h, pos, look, frames = 6, fov = 55) => { size(w, h, 1); if (pos) { camera.fov = fov; camera.up.set(0, 1, 0); camera.position.set(...pos); camera.lookAt(...look); } else view(); camera.updateProjectionMatrix(); W.csm.camera && W.csm.updateFrustums(); while (W.terrain.update(camera.position, 40)); while (W.flora.update(camera.position, 40)); for (const f of W.tick) f(0, camera, true); for (let i = 0; i < frames - 1; i++) await capture(renderer, draw, w, h); return capture(renderer, draw, w, h); };
// --- input
const K = G.k, cmd = $('#cmd'), inp = cmd.querySelector('input'), hint = $('#hint'), menu = $('#menu'); let playing = false, muted = false, tapW = 0;
addEventListener('mousedown', (e) => { if (playing && e.button === 2) { G.dodge(); return; } if (playing && !e.button && (document.pointerLockElement || e.target === canvas && performance.now() - t0 > 400)) K.Fire = true; }); addEventListener('mouseup', () => { K.Fire = false; }); let t0 = 0;
const release = () => { G.dash = false; for (const k in K) K[k] = false; };
addEventListener('keydown', (e) => { if (!playing || e.target === inp) return; if (['Space', 'Tab', 'Enter'].includes(e.code)) e.preventDefault(); if (e.repeat) return; K[e.code] = true; if (e.code === 'KeyW') { const n = performance.now(); if (n - tapW < 300) { G.dash = true; G.boost(); } tapW = n; } if (e.code === 'KeyN') G.quests.skip(); if (e.code === 'KeyQ') K.Fire = true; if (e.code === 'KeyE') G.interact(); if (e.code === 'KeyF') G.toggleFlight(); if (e.code === 'KeyX') G.swap(); if (e.code === 'KeyC') G.dodge(); if (e.code === 'Tab') HUD.toggle(!HUD.big); if (e.code === 'KeyM') { muted = !muted; if (snd.out) snd.out.gain.value = muted ? 0 : .8; } if (e.code === 'Enter') { release(); cmd.hidden = false; inp.value = ''; inp.focus(); } const i = ['Digit1', 'Digit2', 'Digit3', 'Digit4', 'Digit5'].indexOf(e.code); if (i >= 0) setTOD(['day', 'dawn', 'golden', 'night', 'storm'][i]); });
addEventListener('keyup', (e) => { K[e.code] = false; if (e.code === 'KeyW') G.dash = false; if (e.code === 'KeyQ') K.Fire = false; }); addEventListener('blur', release);
const endCmd = () => { cmd.hidden = true; inp.blur(); }; cmd.addEventListener('submit', (e) => { e.preventDefault(); G.command(inp.value); endCmd(); }); inp.addEventListener('keydown', (e) => { if (e.key === 'Escape') endCmd(); });
let drag = false; addEventListener('mousemove', (e) => { if (playing && (document.pointerLockElement || drag)) G.mouse(e.movementX, e.movementY); }); addEventListener('contextmenu', (e) => e.preventDefault()); canvas.addEventListener('mousedown', () => { drag = true; if (playing && !document.pointerLockElement) lock(); }); addEventListener('mouseup', () => { drag = false; });
const lock = () => { try { canvas.requestPointerLock()?.catch?.(() => { }); } catch { } };
const play = () => { playing = true; t0 = performance.now(); menu.hidden = true; snd.start(); lock(); }, pause = () => { playing = false; menu.hidden = false; $('#go').textContent = 'Resume'; release(); snd.c?.suspend(); };
$('#go').onclick = play; document.addEventListener('pointerlockchange', () => { if (!document.pointerLockElement && playing && cmd.hidden) pause(); });
const btn = (p, t, on, f) => { const b = document.createElement('button'); b.textContent = t; b.setAttribute('aria-pressed', on); b.onclick = f; p.append(b); return b; };
const TB = Object.fromEntries(['day', 'dawn', 'golden', 'night', 'storm'].map((k) => [k, btn($('#tod'), NAMES[k], k === W.name, () => { setTOD(k, 0); marks(); dirty = 2; })])); function marks() { for (const k in TB) TB[k].setAttribute('aria-pressed', k === W.name); }
for (const k of ['fast', 'low', 'high', 'ultra']) btn($('#qual'), QUALITY[k].name, k === qn, () => { try { localStorage.setItem('sagara.q2', k); if (!Q.has('q')) return location.reload(); } catch { } const u = new URL(location); u.searchParams.set('q', k); location.href = u; });
{ const p = document.createElement('p'); p.className = 'note'; p.textContent = 'Fast is made for laptops. High and Ultra need a gaming graphics card.'; $('#qual').after(p); }
const hints = () => {
  if (G.st === 'dead') return ''; const q = G.claimable(); if (q) return q.old ? 'E  ride the Old One' : `E  ride this ${CLAN[q.clan].name.toLowerCase()} dragon`; if (G.msg) return G.msg; const nm = G.me.nm;
  if (G.st === 'fall') return G.L?.m === 'come' || G.L?.call ? `${nm} is coming    Space  slow the fall` : G.me.hp > 0 || G.next() ? `E  call ${G.me.hp > 0 ? nm : G.next().nm}    Space  slow the fall` : 'Space  slow the fall'; if (G.st === 'swim') return G.L?.m === 'come' ? `${nm} is coming` : G.me.hp > 0 || G.next() ? `E  call ${G.me.hp > 0 ? nm : G.next().nm}` : `${nm} needs ${Math.ceil(Math.max(1, G.me.out))} s to recover`;
  if (G.st === 'walk') return G.L ? (G.L.m === 'orbit' && G.L.tight ? `E  jump on as ${nm} passes` : '') : G.near() ? `E  mount ${nm}` : G.ran || (G.ran = G.runT > .8) || Math.hypot(G.r.vel.x, G.r.vel.z) < 1 ? '' : 'Shift  run'; if (G.st === 'fly' && G.me.hp < G.me.max * .4 && G.wind > 24 && G.wilds.hunters.length) return 'W twice  burst away'; if (G.st === 'ride' && G.t > .6 && G.dspd < 1) return 'F  take off    E  dismount'; if (G.st === 'fly' && !G.wilds.war && G.d.pos.y - Math.max(G.h(G.d.pos.x, G.d.pos.z), 0) < 40 && G.h(G.d.pos.x, G.d.pos.z) > .7) return 'F  land'; return '';
};
const HUD = new Hud(G); S.hud = HUD; S.hints = () => hints();
const tc = $('#title'); let tk = null; let ht = ''; const hud = () => { const cd = playing ? G.card : null; if (cd !== tk) { tk = cd; if (cd) { tc.children[0].textContent = cd.a; tc.children[1].textContent = cd.b; } tc.classList.toggle('on', !!cd); } const t = playing ? hints() : ''; if (t !== ht) { ht = t; if (t) hint.textContent = t; hint.classList.toggle('on', !!t); } };
sim(1 / 60); view(); marks(); $('#load').classList.add('off'); menu.hidden = headless; S.ready = true;
// Nothing is drawn while the menu is up except a still after a change, so an idle page costs nothing.
// name the graphics device in use: a software renderer explains any frame rate
const gpu = (() => { const b = renderer.backend, i = b.device?.adapterInfo; if (i) return { n: [i.vendor, i.architecture].filter(Boolean).join(' '), soft: !!i.isFallbackAdapter || /swiftshader|software|basic render/i.test(`${i.vendor} ${i.architecture} ${i.description}`) }; const x = b.gl?.getExtension('WEBGL_debug_renderer_info'), n = x ? b.gl.getParameter(x.UNMASKED_RENDERER_WEBGL) : 'WebGL'; return { n: n.replace(/^ANGLE \((.*)\)$/, '$1').slice(0, 48), soft: /swiftshader|software|basic render/i.test(n) }; })(); S.gpu = gpu;
if (gpu.soft) { const p = document.createElement('p'); p.className = 'warn'; p.textContent = 'Chrome is drawing this without your graphics chip, so it will be slow. Open chrome://settings/system, turn on "Use graphics acceleration when available", then relaunch Chrome.'; $('#go').after(p); }
let last = performance.now(), acc = 0, cnt = 0, slow = 0, good = 0, due = 0; S.stat = { drawn: 0 };
// the crown of storms brings its own weather and gives yours back when you leave
let fair = null; const front = () => { if (G.stormy && !fair) { fair = W.name; if (W.name !== 'storm') { setTOD('storm'); marks(); snd.thunder(60); G.flash = Math.max(G.flash, .3); } } else if (!G.stormy && fair) { const k = fair; fair = null; if (W.name === 'storm' && k !== 'storm') { setTOD(k); marks(); } } }; S.front = front;
const frameOnce = (dt) => { front(); hud(); view(); HUD.update(dt, camera, playing || S.showHud); W.terrain.update(camera.position, 1); W.flora.update(camera.position, 1); for (const f of W.tick) f(dt, camera); draw(); S.stat.drawn++; };
let need = 12, since = 99; const adapt = (ms) => { since++; if (ms > (q.mini ? 18.3 : 20.5)) { good = 0; if (since < 8) { need = Math.min(120, need * 2); since = 99; } if (dyn <= LOW && ms > 25 && q.mini && !W.flora.eco) { W.flora.eco = true; W.flora.grass.off(); } if (++slow >= 2 && dyn > LOW) { dyn = Math.max(LOW, dyn * (ms > 34 ? .75 : ms > 21 ? .87 : .93)); slow = 0; size(); } } else { slow = 0; if (ms < 17.6 && dyn < 1) { if (++good >= need) { since = 0; dyn = Math.min(1, dyn * 1.08); good = 0; size(); } } else good = 0; } };
const loop = (now) => {
  if (!playing) { last = now; acc = cnt = 0; if (dirty > 0) { dirty--; U.time.value += .016; frameOnce(0); } return; }
  if (now < due - 1.5) return; due = Math.max(due + 1000 / 60, now - 8);       // cap near 60 on fast displays: less heat, same feel
  const dt = Math.min((now - last) / 1000, .1); last = now; acc += dt; cnt++; sim(dt); frameOnce(dt);
  if (acc > .5) { $('#fps').textContent = `${Math.round(cnt / acc)} FPS  ${q.name} ${Math.round(dyn * 100)}%  ${gpu.soft ? 'no GPU' : gpu.n}`; adapt(acc / cnt * 1000); acc = cnt = 0; }
}; S.loop = loop; S.adapt = adapt; S.dyn = () => dyn;
if (!headless) renderer.setAnimationLoop(loop);
