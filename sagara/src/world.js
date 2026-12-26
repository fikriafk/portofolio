import * as THREE from 'three/webgpu';
import { positionWorld, Fn } from 'three/tsl';
import { CSMShadowNode } from 'three/addons/csm/CSMShadowNode.js';
import { U, TOD, applyTOD, loadData, finishData, makeSky, setSkyTex, makeLandShadow, keyShadow, sky, T } from './env.js';
import { Ocean } from './world/ocean.js';
import { makeRocks } from './world/rocks.js';
import { makeSkyland } from './world/skyland.js';
import { makeRealms } from './world/realms.js';
import { Flora } from './world/flora.js';
import { makeVillage } from './world/village.js';
import { makeFalls } from './world/falls.js';
import { setLite } from './mat.js';
import { makeBakes, makeDome, bakeTrees } from './mini.js';
import { Terrain, terrainMaterial } from './world/terrain.js';
import { positionLocal, normalize, vec3 } from 'three/tsl';

export async function buildWorld(renderer, scene, q, step) {
  setLite(!!q.lite, q.mini); await loadData('./baked/', step);
  const W = { q, tick: [], tod: { ...TOD.day }, name: 'day' };
  W.rocks = await makeRocks(scene, q); W.sky = await makeSkyland(scene, q, W.rocks); W.realms = await makeRealms(scene, q, W.rocks, W.sky); W.rocks.finish(); W.tick.push(W.sky.tick); step?.(); finishData();
  const skyR = W.skyR = makeSky(renderer); setSkyTex(skyR.rt.texture); const land = makeLandShadow(renderer);
  if (q.mini) {
    T.matC.anisotropy = T.matN.anisotropy = 2; W.csm = {}; W.terrain = new Terrain(scene, q); W.ocean = new Ocean(renderer, scene, q); W.tick.push(() => W.ocean.update());
    W.village = makeVillage(scene, q); W.falls = makeFalls(scene, q); W.flora = new Flora(scene, q, W); step?.(); makeDome(scene); bakeTrees(W.flora.trees);
    const bake = makeBakes(renderer, (p) => terrainMaterial(q, p, true), q); W.relight = () => { applyTOD(W.tod); skyR.render(); land.render(); bake(W.tod); }; W.relight(); return W;
  }
  const sun = W.sun = new THREE.DirectionalLight(0xffffff, 1); sun.colorNode = Fn(() => U.sunCol.mul(keyShadow(positionWorld)))(); sun.castShadow = true; sun.shadow.mapSize.set(q.shadow, q.shadow); sun.shadow.camera.near = 1; sun.shadow.camera.far = 1400; sun.shadow.bias = -.0006; sun.shadow.normalBias = .09; sun.shadow.radius = 1.6;
  const csm = new CSMShadowNode(sun, { cascades: q.casc, maxFar: q.far, mode: 'practical', lightMargin: 420 }); csm.fade = true; sun.shadow.shadowNode = csm; scene.add(sun, sun.target); W.csm = csm;
  // ambient: image-based from the analytic sky
  const envS = new THREE.Scene(), dome = new THREE.Mesh(new THREE.SphereGeometry(10, 32, 24), new THREE.MeshBasicNodeMaterial({ side: THREE.BackSide })); dome.material.colorNode = sky(normalize(positionLocal)); envS.add(dome); const pm = new THREE.PMREMGenerator(renderer); let env;
  W.relight = () => { applyTOD(W.tod); skyR.render(); land.render(); const n = pm.fromScene(envS, 0, .1, 100); scene.environment = n.texture; env?.dispose(); env = n; const s = U.sunDir.value; sun.position.copy(s).multiplyScalar(500); sun.target.position.set(0, 0, 0); };
  scene.environmentIntensity = .82;
  W.terrain = new Terrain(scene, q);
  W.ocean = new Ocean(renderer, scene, q); W.tick.push(() => W.ocean.update());
  W.village = makeVillage(scene, q); W.falls = makeFalls(scene, q); W.flora = new Flora(scene, q, W); step?.();
  W.tick.push(() => { for (const l of W.village.lights) l.intensity = U.lamp.value * (U.night.value > .5 ? 5 : 26); });
  W.relight(); return W;
}
