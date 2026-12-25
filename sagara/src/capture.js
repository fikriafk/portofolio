// Offscreen capture: renders through the normal pipeline into a texture and returns a PNG data URL.
import * as THREE from 'three/webgpu';
let rt;
export async function capture(renderer, draw, w, h, samples = 0) {
  if (!rt || rt.width !== w || rt.height !== h) { rt?.dispose(); rt = new THREE.RenderTarget(w, h, { type: THREE.UnsignedByteType, samples }); }
  renderer.setRenderTarget(rt); draw(); renderer.setRenderTarget(null);
  const px = await renderer.readRenderTargetPixelsAsync(rt, 0, 0, w, h);
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'), im = g.createImageData(w, h);
  const stride = px.length / h; for (let y = 0; y < h; y++) im.data.set(px.subarray(y * stride, y * stride + w * 4), y * w * 4);
  for (let i = 3; i < im.data.length; i += 4) im.data[i] = 255;
  g.putImageData(im, 0, 0); return c.toDataURL('image/png');
}
