// The phone edition, for browsers that cannot open a page made of many files (iPhone browsers other than Safari, apps with a page inside).
//   npm run build && node tools/pack_phone.mjs
// dist-phone/index.html is everything in one file; dist-phone/parts/*.js is the same cut in classic scripts for a small page to load in order.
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
const D = path.join(root, 'dist'), O = path.join(root, 'dist-phone'), src = fs.readFileSync(path.join(D, 'index.html'), 'utf8'), one = (re) => fs.readFileSync(path.join(D, src.match(re)[1]), 'utf8');
const css = one(/<link rel="stylesheet"[^>]*href="\.\/([^"]+)"/), js = one(/<script type="module"[^>]*src="\.\/([^"]+)"/), all = Buffer.concat(parts), n = 4, step = Math.ceil(all.length / n / 3) * 3;
const canvas = '<canvas id="c"></canvas>', body = src.slice(src.indexOf('<div id="hud">'), src.indexOf('</div><script', src.indexOf('<section id="menu"')) > 0 ? src.indexOf('</div><script') : src.indexOf('</section></div>') + 10);
if (!/<\/section>$/.test(body.trim())) throw new Error('markup: ' + body.slice(-80));
// 0: the look, the markup and the list of files; every part carries a slice of the numbers; last comes the game itself, which is a module and so gets a function around it for its awaits
const out = [...Array(n)].map((_, i) => `(self.PACK ??= { b: [] }).b[${i}] = "${all.subarray(i * step, (i + 1) * step).toString('base64')}";`);
out[0] = `document.head.append(Object.assign(document.createElement('style'), { textContent: ${JSON.stringify(css)} }));\n{ const a = document.querySelector('#app'); a.insertAdjacentHTML('afterbegin', ${JSON.stringify(canvas)}); a.insertAdjacentHTML('beforeend', ${JSON.stringify(body)}); }\n` + out[0] + `\nself.PACK.dir = ${JSON.stringify({ size, files })};`;
out.push(`(async () => { 'use strict';\n${js}\n})();`);
fs.rmSync(path.join(O, 'parts'), { recursive: true, force: true }); fs.mkdirSync(path.join(O, 'parts'), { recursive: true }); out.forEach((s, i) => fs.writeFileSync(path.join(O, 'parts', `sagara-${i + 1}.js`), s));
const esc = (s) => s.replace(/<\/(script)/gi, '<\\/$1').replace(/<!--/g, '<\\!--'), page = fs.readFileSync(path.join(root, 'tools/phone/page.html'), 'utf8');
fs.writeFileSync(path.join(O, 'index.html'), page.replace(/<script id="parts">[\s\S]*<\/script>/, () => out.map((s) => `<script>${esc(s)}</script>`).join('\n')));
console.log('packed', (size / 1e6).toFixed(2), 'MB ->', (fs.statSync(path.join(O, 'index.html')).size / 1048576).toFixed(2), 'MiB, parts', out.map((s) => (s.length / 1e6).toFixed(2)).join(' '));
