import * as THREE from 'three';

export const MathUtils = {
  clamp: THREE.MathUtils.clamp,
  lerp: THREE.MathUtils.lerp,
  mapLinear: THREE.MathUtils.mapLinear,
  smoothstep: (edge0: number, edge1: number, x: number) => {
    const t = THREE.MathUtils.clamp((x - edge0) / (edge1 - edge0), 0, 1);
    return t * t * (3 - 2 * t);
  },
  smootherstep: (edge0: number, edge1: number, x: number) => {
    const t = THREE.MathUtils.clamp((x - edge0) / (edge1 - edge0), 0, 1);
    return t * t * t * (t * (t * 6 - 15) + 10);
  },
  randFloat: (min: number, max: number) => min + Math.random() * (max - min),
  randInt: (min: number, max: number) => Math.floor(Math.random() * (max - min + 1)) + min,
  randSign: () => Math.random() < 0.5 ? -1 : 1,
  degToRad: THREE.MathUtils.degToRad,
  radToDeg: THREE.MathUtils.radToDeg,
  snapToGrid: (value: number, grid: number) => Math.round(value / grid) * grid
};