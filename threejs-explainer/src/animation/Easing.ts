// Easing functions
export const Easing = {
  linear: (t: number) => t,
  easeInQuad: (t: number) => t * t,
  easeOutQuad: (t: number) => t * (2 - t),
  easeInOutQuad: (t: number) => t < 0.5 ? 2 * t * t : -1 + (4 - 2 * t) * t,
  easeInCubic: (t: number) => t * t * t,
  easeOutCubic: (t: number) => --t * t * t + 1,
  easeInOutCubic: (t: number) => t < 0.5 ? 4 * t * t * t : (t - 1) * (2 * t - 2) * (2 * t - 2) + 1,
  easeInQuart: (t: number) => t * t * t * t,
  easeOutQuart: (t: number) => 1 - --t * t * t * t,
  easeInOutQuart: (t: number) => t < 0.5 ? 8 * t * t * t * t : 1 - 8 * --t * t * t * t,
  easeInQuint: (t: number) => t * t * t * t * t,
  easeOutQuint: (t: number) => 1 + --t * t * t * t * t,
  easeInOutQuint: (t: number) => t < 0.5 ? 16 * t * t * t * t * t : 1 + 16 * --t * t * t * t * t,
  easeInSine: (t: number) => 1 - Math.cos(t * Math.PI / 2),
  easeOutSine: (t: number) => Math.sin(t * Math.PI / 2),
  easeInOutSine: (t: number) => -(Math.cos(Math.PI * t) - 1) / 2,
  easeInExpo: (t: number) => t === 0 ? 0 : Math.pow(2, 10 * (t - 1)),
  easeOutExpo: (t: number) => t === 1 ? 1 : 1 - Math.pow(2, -10 * t),
  easeInOutExpo: (t: number) => t === 0 ? 0 : t === 1 ? 1 : t < 0.5 ? Math.pow(2, 20 * t - 10) / 2 : (2 - Math.pow(2, -20 * t + 10)) / 2,
  easeInCirc: (t: number) => 1 - Math.sqrt(1 - t * t),
  easeOutCirc: (t: number) => Math.sqrt(1 - --t * t),
  easeInOutCirc: (t: number) => t < 0.5 ? (1 - Math.sqrt(1 - 4 * t * t)) / 2 : (Math.sqrt(1 - (-2 * t + 2) * (-2 * t + 2)) + 1) / 2,
  easeInBack: (t: number) => 2.70158 * t * t * t - 1.70158 * t * t,
  easeOutBack: (t: number) => 1 + 2.70158 * --t * t * t + 1.70158 * t * t,
  easeInOutBack: (t: number) => t < 0.5
    ? (2 * t) * (2 * t) * (3.70158 * 2 * t - 1.70158) / 2
    : (2 * t - 2) * (2 * t - 2) * (3.70158 * (2 * t - 2) + 1.70158) / 2 + 1,
  easeInElastic: (t: number) => {
    if (t === 0) return 0;
    if (t === 1) return 1;
    return -Math.pow(2, 10 * (t - 1)) * Math.sin((t - 1.1) * 5 * Math.PI);
  },
  easeOutElastic: (t: number) => {
    if (t === 0) return 0;
    if (t === 1) return 1;
    return Math.pow(2, -10 * t) * Math.sin((t - 0.1) * 5 * Math.PI) + 1;
  },
  easeInOutElastic: (t: number) => {
    if (t === 0) return 0;
    if (t === 1) return 1;
    return t < 0.5
      ? -0.5 * Math.pow(2, 20 * t - 10) * Math.sin((20 * t - 11.125) * 5 * Math.PI / 3)
      : 0.5 * Math.pow(2, -20 * t + 10) * Math.sin((20 * t - 11.125) * 5 * Math.PI / 3) + 1;
  },
  easeInBounce: (t: number) => 1 - Easing.easeOutBounce(1 - t),
  easeOutBounce: (t: number) => {
    if (t < 1 / 2.75) return 7.5625 * t * t;
    if (t < 2 / 2.75) return 7.5625 * (t -= 1.5 / 2.75) * t + 0.75;
    if (t < 2.5 / 2.75) return 7.5625 * (t -= 2.25 / 2.75) * t + 0.9375;
    return 7.5625 * (t -= 2.625 / 2.75) * t + 0.984375;
  },
  easeInOutBounce: (t: number) => t < 0.5
    ? 0.5 * Easing.easeInBounce(t * 2)
    : 0.5 * Easing.easeOutBounce(t * 2 - 1) + 0.5
};

// Spring physics for natural motion
export function spring(
  current: number,
  target: number,
  velocity: { value: number },
  stiffness: number = 100,
  damping: number = 10,
  dt: number
): number {
  const force = -stiffness * (current - target);
  const damper = -damping * velocity.value;
  const acceleration = force + damper;
  velocity.value += acceleration * dt;
  return current + velocity.value * dt;
}

export function springVec3(
  current: THREE.Vector3,
  target: THREE.Vector3,
  velocity: THREE.Vector3,
  stiffness: number = 100,
  damping: number = 10,
  dt: number
): THREE.Vector3 {
  const force = new THREE.Vector3().subVectors(target, current).multiplyScalar(stiffness);
  const damper = velocity.clone().multiplyScalar(-damping);
  const acceleration = force.add(damper);
  velocity.addScaledVector(acceleration, dt);
  return current.addScaledVector(velocity, dt);
}