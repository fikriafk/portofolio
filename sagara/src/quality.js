// mp: pixel budget in megapixels. Resolution then floats below it to hold 60 frames per second.
export const QUALITY = {
  fast: { name: 'Fast', lite: true, mini: true, mp: .85, terrain: .32, tmin: 1, msaa: 4, t0: 0, t1: 62, bush: 22, grassR: 26, grass: 7, blades: 8, ocean: .5, waves: 10, ores: 128, refl: 0, rock: 110 },
  // phones: a third of the triangles, a smaller frame, sky baked in slices so no single job holds the chip for long
  phone: { name: 'Phone', lite: true, mini: true, phone: true, mp: .6, out: 1.1, low: .66, terrain: .2, tmin: 1, msaa: 4, t0: 0, t1: 46, bush: 14, grassR: 18, grass: 4.5, blades: 6, ocean: .38, waves: 8, ores: 128, refl: 0, rock: 60, fnear: 105, pan: [2048, 432], steps: 36, slices: 8 },
  low: { name: 'Light', lite: true, mp: 1.0, terrain: .6, tmin: 1, volScale: .30, cloudSteps: 18, cloudLight: 2, mistSteps: 6, ao: 0, taa: false, msaa: 4, dof: false, bloom: false, sharp: false, casc: 1, shadow: 1024, far: 70, t0: 34, t1: 185, bush: 38, grassR: 30, grass: 4.5, blades: 10, ocean: .6, waves: 16, ores: 128, refl: 0, rock: 130 },
  high: { name: 'High', mp: 2.1, terrain: .8, tmin: 0, volScale: .4, cloudSteps: 32, cloudLight: 3, mistSteps: 10, ao: 0, taa: false, msaa: 4, dof: false, bloom: true, sharp: false, casc: 2, shadow: 2048, far: 170, t0: 60, t1: 210, bush: 75, grassR: 44, grass: 7, blades: 13, ocean: 1, waves: 28, ores: 256, refl: 8, rock: 240 },
  ultra: { name: 'Ultra', mp: 3.7, terrain: 1.35, tmin: 0, volScale: .6, cloudSteps: 64, cloudLight: 4, mistSteps: 20, ao: 1, taa: true, dof: true, bloom: true, sharp: true, casc: 3, shadow: 2048, far: 340, t0: 95, t1: 330, bush: 120, grassR: 60, grass: 9, blades: 16, ocean: 1.4, waves: 48, ores: 256, refl: 20, rock: 420 },
};
