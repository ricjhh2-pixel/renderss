import * as THREE from 'three';
import { InstancedMesh, BufferGeometry, BufferAttribute, Mesh, Object3D } from 'three';
import { SimplexNoise } from 'simplex-noise';

export interface InstancedScatterConfig {
  count: number;
  area: number;
  scaleRange: [number, number];
  heightOffset: number;
  material: THREE.Material;
  alignToNormal?: boolean;
  frustumCulled?: boolean;
}

export class InstancedScatter {
  private _scene: THREE.Scene;
  private _config: InstancedScatterConfig;
  private _mesh?: InstancedMesh;
  private _dummy: THREE.Object3D;
  private _noise: SimplexNoise;
  private _positions: Float32Array;
  private _scales: Float32Array;
  private _rotations: Float32Array;

  constructor(scene: THREE.Scene, config: InstancedScatterConfig) {
    this._scene = scene;
    this._config = {
      frustumCulled: true,
      alignToNormal: false,
      ...config
    };
    this._dummy = new THREE.Object3D();
    this._noise = new SimplexNoise(Math.random);
  }

  build(name: string): InstancedMesh {
    const { count, area, scaleRange, heightOffset, material, frustumCulled } = this._config;

    // Use a simple geometry - will be replaced by user geometry if needed
    const geometry = new THREE.ConeGeometry(0.15, 0.4, 6, 1);
    geometry.translate(0, 0.2, 0);

    this._mesh = new InstancedMesh(geometry, material, count);
    this._mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    this._mesh.frustumCulled = frustumCulled;
    this._mesh.name = name;

    this._positions = new Float32Array(count * 3);
    this._scales = new Float32Array(count);
    this._rotations = new Float32Array(count * 4);

    for (let i = 0; i < count; i++) {
      const x = (this._noise.noise2D(i * 0.31, 0) * 0.5 + 0.5) * area - area / 2;
      const z = (this._noise.noise2D(0, i * 0.37) * 0.5 + 0.5) * area - area / 2;

      // Avoid placing too close to center (where main action is)
      if (x * x + z * z < 9) continue;

      const y = heightOffset + this._noise.noise2D(x * 0.1, z * 0.1) * 0.15;
      const scale = scaleRange[0] + (scaleRange[1] - scaleRange[0]) * this._noise.noise2D(i * 0.13, i * 0.29) * 0.5 + 0.5;
      const rotY = this._noise.noise2D(i * 0.07, i * 0.11) * Math.PI * 2;

      this._positions[i * 3] = x;
      this._positions[i * 3 + 1] = y;
      this._positions[i * 3 + 2] = z;
      this._scales[i] = scale;
      this._rotations[i * 4] = 0;
      this._rotations[i * 4 + 1] = Math.sin(rotY * 0.5);
      this._rotations[i * 4 + 2] = 0;
      this._rotations[i * 4 + 3] = Math.cos(rotY * 0.5);

      this._dummy.position.set(x, y, z);
      this._dummy.scale.setScalar(scale);
      this._dummy.rotation.y = rotY;
      this._dummy.updateMatrix();
      this._mesh.setMatrixAt(i, this._dummy.matrix);
    }

    this._mesh.instanceMatrix.needsUpdate = true;
    this._scene.add(this._mesh);
    return this._mesh;
  }

  update(elapsed: number, delta: number): void {
    if (!this._mesh) return;
    // Wind sway for vegetation
    const windStrength = Math.sin(elapsed * 0.7) * 0.02 + Math.sin(elapsed * 1.3) * 0.01;
    // Could update rotation per instance here for wind effect
  }

  getMesh(): InstancedMesh | undefined { return this._mesh; }

  dispose(): void {
    if (this._mesh) {
      this._scene.remove(this._mesh);
      this._mesh.geometry.dispose();
      this._mesh = undefined;
    }
  }
}