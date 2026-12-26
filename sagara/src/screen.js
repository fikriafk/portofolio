// WebGL is the well-trodden road on phones, so they take it unless told otherwise.
// The size of the picture in its own terms. On a phone held upright the whole app is turned a quarter so the game is always wide.
const Q = new URLSearchParams(location.search), get = (k) => { try { return localStorage.getItem(k); } catch { return null; } };
const coarse = matchMedia('(pointer: coarse)').matches;
const small = (coarse || Q.has('touch')) && Math.min(screen.width, screen.height) < 900, road = Q.get('gl') ?? get('sagara.gl');
export const scr = { w: innerWidth, h: innerHeight, turn: false, touch: coarse || Q.has('touch'), phone: small, gl: road ? road === '1' : small, asked: !!road };
export function layout(playing) {
  const W = innerWidth, H = innerHeight, app = document.querySelector('#app'); scr.turn = scr.touch && playing && H > W; scr.w = scr.turn ? H : W; scr.h = scr.turn ? W : H;
  app.classList.toggle('turn', scr.turn); app.classList.toggle('touch', scr.touch); app.classList.toggle('playing', playing); app.style.width = scr.w + 'px'; app.style.height = scr.h + 'px'; app.style.transform = scr.turn ? `translateX(${W}px) rotate(90deg)` : '';
}
// a finger on the glass, in the picture's own axes
export const at = (e) => scr.turn ? [e.clientY, innerWidth - e.clientX] : [e.clientX, e.clientY];
// Every line that names a key says the button instead when there are no keys
const SAY = [['Hold Shift, or tap W twice, and run to the light', 'Push the stick all the way and run to the light'], ['Climb on Sagara with E', 'Go to Sagara and tap Mount'], ['Press F to take off', 'Tap Fly to take off'], ['press E to ride it', 'tap Ride'], ['Click to breathe fire', 'Hold Fire, and drag to aim'], ['X changes dragon', 'Swap changes dragon'], ['X to change dragon', 'Tap Swap to change dragon'], ['then X to ride it', 'then tap Swap to ride it'], ['E  jump on as', 'Tap Call to jump on as'], ['W twice  burst away', 'Tap Speed twice to burst away'], ['Shift  run', 'Push the stick all the way to run'], ['N asks for a different job', 'Tap here for a different job'], ['F  take off    E  dismount', ''], ['F  land', '']];
export const words = (s) => { if (!scr.touch || !s) return s; for (const [a, b] of SAY) if (s.includes(a)) return s.replace(a, b); return s.replace(/(^|    )(?:E|Space)  (\w)/g, (_, a, c) => (a ? '.  ' : '') + c.toUpperCase()); };
