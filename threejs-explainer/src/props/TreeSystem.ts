import * as THREE from 'three';
import { InstancedMesh } from 'three';
import { SimplexNoise } from 'simplex-noise';

export class TreeSystem {
  private _scene: THREE.Scene;
  private _trees: THREE.Group[] = [];
  private _noise: SimplexNoise;

  constructor(scene: THREE.Scene) {
    this._scene = scene;
    this._noise = new SimplexNoise(Math.random);
  }

  spawn(count: number, area: number, positions?: THREE.Vector2[]): void {
    for (let i = 0; i < count; i++) {
      let x, z;
      if (positions && positions[i]) {
        x = positions[i].x;
        z = positions[i].y;
      } else {
        x = (this._noise.noise2D(i * 0.31, 0) * 0.5 + 0.5) * area - area / 2;
        z = (this._noise.noise2D(0, i * 0.37) * 0.5 + 0.5) * area - area / 2;
      }

      if (x * x + z * z < 9) continue;

      const scale = 0.8 + this._noise.noise2D(i * 0.13, i * 0.29) * 0.4;
      const tree = this._createTree(scale);
      tree.position.set(x, 0, z);
      this._scene.add(tree);
      this._trees.push(tree);
    }
  }

  private _createTree(scale: number): THREE.Group {
    const tree = new THREE.Group();
    const trunkMat = new THREE.MeshStandardMaterial({ color: 0x5d4037, roughness: 0.95, flatShading: true });
    const leafMat = new THREE.MeshStandardMaterial({ color: 0x3e9142, roughness: 0.9, flatShading: true });

    const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.14 * scale, 0.2 * scale, 1.1 * scale, 8), trunkMat);
    trunk.position.y = 0.55 * scale;
    trunk.castShadow = true;
    tree.add(trunk);

    [[1.15, 1.35, 1.05], [0.9, 1.15, 1.85], [0.62, 0.95, 2.55]].forEach(([r, h, y]) => {
      const foliage = new THREE.Mesh(new THREE.ConeGeometry(0.001, r * scale, h * scale, 9), leafMat);
      foliage.position.y = y * scale;
      foliage.castShadow = true;
      tree.add(foliage);
    }

    return tree;
  }

  update(elapsed: number, delta: number): void {
    // Wind sway for tree tops
    this._trees.forEach((tree, i) => {
      const sway = Math.sin(elapsed * 0.5 + i * 1.7) * 0.02;
      tree.rotation.z = sway;
      tree.rotation.x = Math.sin(elapsed * 0.7 + i * 2.1) * 0.01;
    });
  }

  dispose(): void {
    this._trees.forEach(t => {
      this._scene.remove(t);
      t.traverse(o => {
        if (o instanceof THREE.Mesh) {
          o.geometry.dispose();
          if (Array.isArray(o.material)) o.material.forEach(m => m.dispose());
          else o.material.dispose();
        }
      });
    });
    this._trees = [];
  }
}