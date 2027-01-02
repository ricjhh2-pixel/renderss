import { SimplexNoise } from 'simplex-noise';

export class NoiseUtils {
  private _noise: SimplexNoise;

  constructor(seed?: number) {
    this._noise = new SimplexNoise(seed ? (() => seed / 2147483647) : Math.random);
  }

  noise1D(x: number): number { return this._noise.noise1D(x); }
  noise2D(x: number, y: number): number { return this._noise.noise2D(x, y); }
  noise3D(x: number, y: number, z: number): number { return this._noise.noise3D(x, y, z); }
  noise4D(x: number, y: number, z: number, w: number): number { return this._noise.noise4D(x, y, z, w); }

  // Fractal Brownian Motion
  fbm2D(x: number, y: number, octaves: number = 4, lacunarity: number = 2.0, gain: number = 0.5): number {
    let value = 0;
    let amplitude = 1;
    let frequency = 1;
    let max = 0;

    for (let i = 0; i < octaves; i++) {
      value += amplitude * this._noise.noise2D(x * frequency, y * frequency);
      max += amplitude;
      amplitude *= gain;
      frequency *= lacunarity;
    }
    return value / max;
  }

  fbm3D(x: number, y: number, z: number, octaves: number = 4, lacunarity: number = 2.0, gain: number = 0.5): number {
    let value = 0;
    let amplitude = 1;
    let frequency = 1;
    let max = 0;

    for (let i = 0; i < octaves; i++) {
      value += amplitude * this._noise.noise3D(x * frequency, y * frequency, z * frequency);
      max += amplitude;
      amplitude *= gain;
      frequency *= lacunarity;
    }
    return value / max;
  }

  // Turbulence (absolute value of noise)
  turbulence2D(x: number, y: number, octaves: number = 4, lacunarity: number = 2.0, gain: number = 0.5): number {
    let value = 0;
    let amplitude = 1;
    let frequency = 1;
    let max = 0;

    for (let i = 0; i < octaves; i++) {
      value += amplitude * Math.abs(this._noise.noise2D(x * frequency, y * frequency));
      max += amplitude;
      amplitude *= gain;
      frequency *= lacunarity;
    }
    return value / max;
  }

  // Ridge noise
  ridge2D(x: number, y: number, octaves: number = 4, lacunarity: number = 2.0, gain: number = 0.5): number {
    let value = 0;
    let amplitude = 1;
    let frequency = 1;

    for (let i = 0; i < octaves; i++) {
      const n = Math.abs(this._noise.noise2D(x * frequency, y * frequency));
      value += amplitude * (1 - n);
      amplitude *= gain;
      frequency *= lacunarity;
    }
    return value;
  }

  // Cellular/Worley noise approximation
  cellular2D(x: number, y: number, scale: number = 1): { distance: number; id: number } {
    const cellX = Math.floor(x * scale);
    const cellY = Math.floor(y * scale);
    let minDist = Infinity;
    let minId = -1;

    for (let dx = -1; dx <= 1; dx++) {
      for (let dy = -1; dy <= 1; dy++) {
        const neighborX = cellX + dx;
        const neighborY = cellY + dy;
        const hash = this._hash(neighborX, neighborY);
        const pointX = neighborX + this._noise.noise2D(hash, 0) * 0.5 + 0.5;
        const pointY = neighborY + this._noise.noise2D(0, hash) * 0.5 + 0.5;
        const dist = Math.hypot(x * scale - pointX, y * scale - pointY);
        if (dist < minDist) {
          minDist = dist;
          minId = hash;
        }
      }
    }
    return { distance: minDist / scale, id: minId };
  }

  private _hash(x: number, y: number): number {
    let h = x * 374761393 + y * 668265263;
    h = (h ^ (h >> 13)) * 1274126177;
    return (h ^ (h >> 16)) >>> 0;
  }

  // Seeded random from noise
  seededRandom(x: number, y: number = 0): number {
    return (this._noise.noise2D(x * 100, y * 100) + 1) * 0.5;
  }
}

// Global noise instance
export const globalNoise = new NoiseUtils();