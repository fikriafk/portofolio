import { defineConfig } from 'vite';
import { fileURLToPath } from 'node:url';
const r = (p) => fileURLToPath(new URL('./node_modules/three/' + p, import.meta.url));
export default defineConfig({
  base: './', server: { hmr: false },
  resolve: { alias: [{ find: /^three$/, replacement: r('build/three.webgpu.js') }, { find: /^three\/webgpu$/, replacement: r('build/three.webgpu.js') }, { find: /^three\/tsl$/, replacement: r('build/three.tsl.js') }, { find: /^three\/addons\//, replacement: r('examples/jsm/') }] },
  optimizeDeps: { noDiscovery: true, include: [] },
  build: { target: ['es2022', 'safari16.4'], chunkSizeWarningLimit: 4000, assetsInlineLimit: 0 },
});
