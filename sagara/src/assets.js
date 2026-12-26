// Where the baked files come from: beside the page, or packed into it. Some phone browsers can only open a page that is one single file,
// so tools/pack_phone.mjs folds everything the phone needs into the HTML with numbers stored in 8 or 16 bits; here they are put back.
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const el = document.querySelector('#pack'); export const packed = !!el;
const b64 = (s) => { if (Uint8Array.fromBase64) return Uint8Array.fromBase64(s); const t = atob(s), a = new Uint8Array(t.length); for (let i = 0; i < t.length; i++) a[i] = t.charCodeAt(i); return a; };
let dir = null, bin = null;
if (el) {
  dir = JSON.parse(el.textContent); bin = new Uint8Array(dir.size); let o = 0;
  for (const s of document.querySelectorAll('script[data-pack]')) { const a = b64(s.textContent.trim()); bin.set(a, o); o += a.length; s.remove(); } el.remove();
}
const name = (u) => u.split('/').pop(), pad = (n) => (n + 3) & ~3;
function glbOf(f) {
  const j = f.gltf, out = new Uint8Array(f.bin); let at = 0; j.bufferViews = []; j.buffers = [{ byteLength: f.bin }];
  f.acc.forEach(([o, kind, bytes, n, count, lo, sc, w], i) => {
    j.accessors[i].bufferView = i; delete j.accessors[i].byteOffset; j.bufferViews.push({ buffer: 0, byteOffset: at, byteLength: bytes });
    if (kind === 0) out.set(bin.subarray(o, o + bytes), at);
    else if (kind === 3) { const d = new Uint16Array(out.buffer, at, count); let p = o, last = 0; for (let k = 0; k < count; k++) { let b = bin[p++], v = b & 127; if (b & 128) { b = bin[p++]; v |= (b & 127) << 7; if (b & 128) v |= bin[p++] << 14; } last += (v >> 1) ^ -(v & 1); d[k] = last; } }
    else {
      const d = new Float32Array(out.buffer, at, count * n), hi = kind === 2; for (let k = 0; k < count * n; k++) { const c = k % n, q = hi ? bin[o + k * 2] | bin[o + k * 2 + 1] << 8 : bin[o + k]; d[k] = lo[c] + q * sc[c]; }
      if (w) for (let k = 0; k < count; k++) { let s = 0; for (let c = 0; c < n; c++) s += d[k * n + c]; if (s > 0) for (let c = 0; c < n; c++) d[k * n + c] /= s; }
    }
    at += pad(bytes);
  });
  const t = new TextEncoder().encode(JSON.stringify(j)), jl = pad(t.length), g = new Uint8Array(28 + jl + f.bin), h = new DataView(g.buffer); g.fill(32, 20, 20 + jl);
  [0x46546C67, 2, g.length, jl, 0x4E4F534A].forEach((v, i) => h.setUint32(i * 4, v, true)); g.set(t, 20); h.setUint32(20 + jl, f.bin, true); h.setUint32(24 + jl, 0x004E4942, true); g.set(out, 28 + jl); return g.buffer;
}
export const glb = (u) => { if (!packed) return new GLTFLoader().loadAsync(u); const f = dir.files[name(u)]; delete dir.files[name(u)]; return new GLTFLoader().parseAsync(glbOf(f), ''); };
export const json = async (u) => packed ? dir.files[name(u)].json : (await fetch(u)).json();
const raw = async (u) => { if (!packed) return new Uint8Array(await (await fetch(u)).arrayBuffer()); const f = dir.files[name(u)]; return bin.slice(f.at, f.at + f.len); };
export const unpacked = () => { dir = bin = null; };

// Heights and masks are numbers, not pictures. Some browsers add noise to what a canvas gives back, which would turn the ground to spikes,
// so PNG files are read directly and the canvas is only for the photographic ones.
async function png(b) {
  const v = new DataView(b.buffer, b.byteOffset); let p = 8, w = 0, h = 0, n = 0; const z = [];
  while (p < b.length) { const l = v.getUint32(p), t = String.fromCharCode(...b.subarray(p + 4, p + 8)); if (t === 'IHDR') { w = v.getUint32(p + 8); h = v.getUint32(p + 12); n = { 2: 3, 6: 4 }[b[p + 17]]; if (b[p + 16] !== 8 || !n || b[p + 20]) return null; } if (t === 'IDAT') z.push(b.subarray(p + 8, p + 8 + l)); p += 12 + l; }
  const s = new Uint8Array(await new Response(new Blob(z).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer()), W = w * n, d = new Uint8ClampedArray(w * h * 4), row = new Uint8Array(W), up = new Uint8Array(W);
  for (let y = 0, i = 0; y < h; y++) {
    const f = s[i++]; for (let x = 0; x < W; x++) { const a = x < n ? 0 : row[x - n], u = up[x], c = x < n ? 0 : up[x - n]; let r = 0; if (f === 1) r = a; else if (f === 2) r = u; else if (f === 3) r = (a + u) >> 1; else if (f === 4) { const q = a + u - c, A = Math.abs(q - a), B = Math.abs(q - u), C = Math.abs(q - c); r = A <= B && A <= C ? a : B <= C ? u : c; } row[x] = s[i++] + r; }
    for (let x = 0, o = y * w * 4, k = 0; x < w; x++, o += 4) { d[o] = row[k++]; d[o + 1] = row[k++]; d[o + 2] = row[k++]; d[o + 3] = n === 4 ? row[k++] : 255; } up.set(row);
  }
  return { d, w, h };
}
export async function pixels(u) {
  const b = await raw(u); if (/\.png$/.test(u)) try { const r = await png(b); if (r) return r; } catch (e) { console.warn(e.message); }
  const i = await createImageBitmap(new Blob([b], { type: /png$/.test(u) ? 'image/png' : 'image/webp' }), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }), c = globalThis.OffscreenCanvas ? new OffscreenCanvas(i.width, i.height) : Object.assign(document.createElement('canvas'), { width: i.width, height: i.height }), g = c.getContext('2d', { willReadFrequently: true });
  g.drawImage(i, 0, 0); return { d: g.getImageData(0, 0, i.width, i.height).data, w: i.width, h: i.height };
}
