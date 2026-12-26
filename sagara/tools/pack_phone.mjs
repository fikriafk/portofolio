// One HTML file with everything the phone preset needs, for browsers that cannot open a page made of many files (every iPhone browser but
// Safari, and apps that show pages inside themselves).   npm run build && node tools/pack_phone.mjs  ->  dist-phone/index.html
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..'), B = path.join(root, 'public/baked'), rd = (f) => fs.readFileSync(path.join(B, f)), files = {}, parts = []; let size = 0;
const put = (u8) => { const at = size; parts.push(Buffer.from(u8.buffer, u8.byteOffset, u8.byteLength)); size += u8.byteLength; return at; }, N = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 }, S = { 5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4 }, pad = (n) => (n + 3) & ~3;
const zig = (idx) => { const o = []; let last = 0; for (const v of idx) { const d = v - last; last = v; let z = d < 0 ? -d * 2 - 1 : d * 2; if (z < 128) o.push(z); else if (z < 16384) o.push(z & 127 | 128, z >> 7); else o.push(z & 127 | 128, z >> 7 & 127 | 128, z >> 14); } return Uint8Array.from(o); };
function glb(f, fine) {
  const b = rd(f), jl = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + jl).toString()), bin = b.subarray(28 + jl), sem = {}; for (const m of j.meshes) for (const p of m.primitives) { for (const k in p.attributes) sem[p.attributes[k]] = k; if (p.indices != null) sem[p.indices] = 'INDEX'; }
  let total = 0; const acc = j.accessors.map((a, i) => {
    const n = N[a.type], s = S[a.componentType], w = n * s, v = j.bufferViews[a.bufferView], st = v.byteStride || w, o = (v.byteOffset || 0) + (a.byteOffset || 0), raw = new Uint8Array(a.count * w), k = sem[i] || ''; for (let e = 0; e < a.count; e++) raw.set(bin.subarray(o + e * st, o + e * st + w), e * w); total += pad(raw.length);
    if (a.sparse) throw new Error('sparse ' + f); if (k === 'INDEX' && a.componentType === 5123) { const z = zig(new Uint16Array(raw.buffer)); if (z.length < raw.length) return [put(z), 3, raw.length, 1, a.count]; }
    if (a.componentType !== 5126 || !k) return [put(raw), 0, raw.length];
    const x = new Float32Array(raw.buffer), lo = Array(n).fill(1e9), hi = Array(n).fill(-1e9); x.forEach((q, e) => { const c = e % n; lo[c] = Math.min(lo[c], q); hi[c] = Math.max(hi[c], q); });
    const big = k === 'POSITION' || k.startsWith('_UV') || fine && /NORMAL|_RP|_MAT/.test(k), M = big ? 65535 : 255, sc = lo.map((l, c) => (hi[c] - l) / M), q = big ? new Uint16Array(x.length) : new Uint8Array(x.length); x.forEach((y, e) => { const c = e % n; q[e] = sc[c] ? Math.round((y - lo[c]) / sc[c]) : 0; });
    return [put(new Uint8Array(q.buffer)), big ? 2 : 1, raw.length, n, a.count, lo, sc, k.startsWith('WEIGHTS') ? 1 : 0];
  }); delete j.bufferViews; delete j.buffers; files[f] = { gltf: j, bin: total, acc };
}
for (const f of ['rocks_s.glb', 'sky.glb', 'giants.glb']) glb(f); for (const f of ['sagara_s.glb', 'raka_s.glb', 'wild.glb']) glb(f, true);
for (const f of ['height.png', 'masks.png', 'cloud.png', 'mat_color.webp', 'mat_nrh.webp', 'foliage.webp']) { const alt = path.join(root, 'tools/phone', f), b = fs.existsSync(alt) ? fs.readFileSync(alt) : rd(f); files[f] = { at: put(new Uint8Array(b)), len: b.length }; }
for (const f of ['sky.json', 'giants.json', 'rocktops.json']) files[f] = { json: JSON.parse(rd(f)) };
const D = path.join(root, 'dist'), esc = (s) => s.replace(/<\/(script)/gi, '<\\/$1').replace(/<!--/g, '<\\!--'); let h = fs.readFileSync(path.join(D, 'index.html'), 'utf8');
const js = h.match(/<script type="module"[^>]*src="\.\/([^"]+)"[^>]*><\/script>/), css = h.match(/<link rel="stylesheet"[^>]*href="\.\/([^"]+)"[^>]*>/), all = Buffer.concat(parts), step = 3 * (1 << 20); let packs = `<script type="application/json" id="pack">${esc(JSON.stringify({ size, files }))}</script>\n`; for (let i = 0; i < all.length; i += step) packs += `<script type="text/plain" data-pack>${all.subarray(i, i + step).toString('base64')}</script>\n`;
h = h.replace('<title>Sagara</title>', '<title>Sagara HP</title>').replace(/, plus Low, High and Ultra graphics\./, '. This is the phone edition, one file with touch controls: a stick for the left thumb and buttons for the right.').replace(js[0], () => '').replace(css[0], () => `<style>${fs.readFileSync(path.join(D, css[1]), 'utf8')}</style>`).replace('</body>', () => `${packs}<script type="module">${esc(fs.readFileSync(path.join(D, js[1]), 'utf8'))}</script></body>`);
fs.mkdirSync(path.join(root, 'dist-phone'), { recursive: true }); fs.writeFileSync(path.join(root, 'dist-phone/index.html'), h); console.log('packed', (size / 1e6).toFixed(2), 'MB ->', (Buffer.byteLength(h) / 1048576).toFixed(2), 'MiB');
