export const QUALITY = {
  low: { name: 'Low', pr: .67, terrain: .6, volScale: .34, cloudSteps: 24, cloudLight: 2, mistSteps: 8, ao: 0, taa: true, dof: false, bloom: true, sharp: false, casc: 2, shadow: 1024, far: 160, veg: .55, grass: .35, ocean: .6, waves: 24, refl: 0 },
  high: { name: 'High', pr: 1, terrain: 1, volScale: .5, cloudSteps: 44, cloudLight: 4, mistSteps: 14, ao: .5, taa: true, dof: false, bloom: true, sharp: true, casc: 3, shadow: 2048, far: 300, veg: 1, grass: 1, ocean: 1, waves: 40, refl: 12 },
  ultra: { name: 'Ultra', pr: 1, terrain: 1.35, volScale: .75, cloudSteps: 72, cloudLight: 4, mistSteps: 24, ao: 1, taa: true, dof: true, bloom: true, sharp: true, casc: 4, shadow: 2048, far: 420, veg: 1.4, grass: 1.6, ocean: 1.4, waves: 56, refl: 24 },
};
