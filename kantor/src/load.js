// Reads what tools/export.py wrote: one packed file with every shape, and the pictures.
import * as T from 'three';

export const LAYERS = 'flat floor walnut teak oak leather fabric mesh quartz plaster ceiling carpet rug linen'.split(' ');
const base = import.meta.env.BASE_URL;
const bitmap = async (u, o) => createImageBitmap(await (await ok(fetch(base + u))).blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none', ...o });
const ok = async (p) => { const r = await p; if (!r.ok) throw new Error('Gagal memuat ' + r.url.split('/').pop()); return r; };

export async function office() {
  const r = await ok(fetch(base + 'data/office.bin')); let b = new Uint8Array(await r.arrayBuffer());
  if (b[0] === 31 && b[1] === 139) b = new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());      // some servers unpack it on the way
  const n = new DataView(b.buffer).getUint32(0, true), J = JSON.parse(new TextDecoder().decode(b.subarray(4, 4 + n))), at = 4 + n, view = (A, [o, c]) => new A(b.buffer, at + o, c);
  const geo = (e) => {
    const g = new T.BufferGeometry(); g.setIndex(new T.BufferAttribute(view(e.w === 4 ? Uint32Array : Uint16Array, e.i), 1)); const a = (k, A, r, s, z) => g.setAttribute(k, new T.BufferAttribute(view(A, r), s, z));
    a('position', Uint16Array, e.p, 4, true); a('normal', Int8Array, e.nn, 4, true); a('uv', Int16Array, e.u, 2, true); a('tint', Uint8Array, e.c, 4, true); a('misc', Uint8Array, e.x, 4, false);
    if (e.e?.length === 1) a('uv1', Uint16Array, e.e[0], 2, true); if (e.e?.length === 2) { a('day', Uint8Array, e.e[0], 4, true); a('lamp', Uint8Array, e.e[1], 4, true); }
    // positions are 0..1 in the box; three needs real bounds in the same terms
    const p = g.attributes.position, lo = new T.Vector3(1, 1, 1), hi = new T.Vector3(), v = new T.Vector3(); for (let i = 0; i < p.count; i++) { v.set(p.getX(i), p.getY(i), p.getZ(i)); lo.min(v); hi.max(v); }
    g.boundingBox = new T.Box3(lo, hi); g.boundingSphere = g.boundingBox.getBoundingSphere(new T.Sphere()); g.o = e.o; g.s = e.s; return g;
  };
  for (const s of J.static) s.g = geo(s); for (const k in J.dyn) for (const m in J.dyn[k]) J.dyn[k][m] = geo(J.dyn[k][m]);
  const vol = J.probe.d.map((r) => { const [x, y, z] = J.probe.size, t = new T.Data3DTexture(view(Uint8Array, r), x, y, z * 6); t.minFilter = t.magFilter = T.LinearFilter; t.unpackAlignment = 1; t.needsUpdate = true; return t; });
  return { J, vol };
}

export async function maps(name, aniso) { const t = new T.Texture(await bitmap(`data/${name}.webp`)); t.flipY = false; t.channel = 0; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.anisotropy = aniso; t.colorSpace = T.NoColorSpace; t.needsUpdate = true; return t; }
export async function picture(name) { const t = new T.Texture(await bitmap(`data/${name}.webp`)); t.flipY = false; t.wrapS = T.RepeatWrapping; t.colorSpace = T.SRGBColorSpace; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.needsUpdate = true; return t; }

// every surface pattern in two texture arrays, so the whole office draws with one material
export async function surfaces(renderer, size, aniso, tick) {
  const gl = renderer.getContext(), out = [];
  const all = await Promise.all(LAYERS.flatMap((k) => ['c', 'n'].map(async (s) => { const b = await bitmap(`tex/${size < 1024 ? 's/' : ''}${k}_${s}.webp`); tick?.(); return b; })));
  for (const s of [0, 1]) {
    const x = gl.createTexture(); renderer.state.activeTexture(gl.TEXTURE0); renderer.state.bindTexture(gl.TEXTURE_2D_ARRAY, x); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
    gl.texStorage3D(gl.TEXTURE_2D_ARRAY, Math.log2(size) + 1, s ? gl.RGBA8 : gl.SRGB8_ALPHA8, size, size, LAYERS.length); LAYERS.forEach((_, i) => { const b = all[i * 2 + s]; gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, i, size, size, 1, gl.RGBA, gl.UNSIGNED_BYTE, b); b.close(); });
    gl.generateMipmap(gl.TEXTURE_2D_ARRAY); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MAG_FILTER, gl.LINEAR); const e = gl.getExtension('EXT_texture_filter_anisotropic'); if (e) gl.texParameterf(gl.TEXTURE_2D_ARRAY, e.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(aniso, gl.getParameter(e.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
    const t = new T.ExternalTexture(x); t.isDataArrayTexture = true; out.push(t); renderer.state.unbindTexture();
  }
  return out;
}
