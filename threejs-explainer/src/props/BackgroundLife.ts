import * as THREE from 'three';
import { SimplexNoise } from 'simplex-noise';

export class BackgroundLife {
  private _scene: THREE.Scene;
  private _birds: { group: THREE.Group; wingL: THREE.Mesh; wingR: THREE.Mesh; radius: number; height: number; phase: number; speed: number }[] = [];
  private _clouds: THREE.Group[] = [];
  private _butterflies: { group: THREE.Group; target: THREE.Vector3; phase: number }[] = [];
  private _noise: SimplexNoise;

  constructor(scene: THREE.Scene) {
    this._scene = scene;
    this._noise = new SimplexNoise(Math.random);
  }

  spawnBirds(count: number): void {
    for (let i = 0; i < count; i++) {
      const group = new THREE.Group();
      const wingMat = new THREE.MeshStandardMaterial({ color: 0x37474f, flatShading: true });

      const wingGeo = new THREE.BoxGeometry(0.22, 0.02, 0.08);
      const wingL = new THREE.Mesh(wingGeo, wingMat);
      const wingR = new THREE.Mesh(wingGeo, wingMat);
      wingL.position.x = -0.11; wingR.position.x = 0.11;
      group.add(wingL, wingR);

      const radius = 5 + i * 1.3;
      const height = 5.5 + i * 0.7;
      const phase = i * 2.1;
      const speed = 0.24 + i * 0.02;

      group.position.set(Math.cos(phase) * radius, height, Math.sin(phase) * radius - 2);
      this._scene.add(group);

      this._birds.push({ group, wingL, wingR, radius, height, phase, speed });
    }
  }

  spawnClouds(count: number): void {
    for (let i = 0; i < count; i++) {
      const cloud = new THREE.Group();
      const cloudMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1, flatShading: true });

      [[0, 0, 0, 1], [0.8, 0.15, 0.2, 0.7], [-0.7, 0.1, -0.1, 0.65], [0.3, 0.35, -0.2, 0.55]].forEach(([cx, cy, cz, cs]) => {
        const puff = new THREE.Mesh(new THREE.SphereGeometry(0.55 * cs, 10, 10), cloudMat);
        puff.position.set(cx, cy, cz);
        puff.castShadow = false;
        puff.receiveShadow = false;
        cloud.add(puff);
      });

      cloud.position.set(
        this._noise.noise2D(i * 0.5, 0) * 40 - 20,
        7.5 + i * 1.2,
        this._noise.noise2D(0, i * 0.5) * 20 - 10
      );
      this._scene.add(cloud);
      this._clouds.push(cloud);
    }
  }

  spawnButterflies(count: number): void {
    for (let i = 0; i < count; i++) {
      const group = new THREE.Group();
      const body = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.01, 0.05, 6), new THREE.MeshStandardMaterial({ color: 0x37474f }));
      const wing = new THREE.Mesh(new THREE.PlaneGeometry(0.08, 0.05), new THREE.MeshStandardMaterial({ color: 0xffd54f, side: THREE.DoubleSide, transparent: true, opacity: 0.8 }));
      wing.rotation.x = -Math.PI / 4;
      group.add(body, wing);

      group.position.set(
        this._noise.noise2D(i * 0.7, 0) * 8 - 4,
        0.5 + i * 0.3,
        this._noise.noise2D(0, i * 0.7) * 8 - 4
      );
      this._scene.add(group);
      this._butterflies.push({ group, target: new THREE.Vector3(), phase: i * 1.5 });
    }
  }

  update(elapsed: number, delta: number): void {
    // Birds
    this._birds.forEach(b => {
      const a = elapsed * b.speed + b.phase;
      b.group.position.set(Math.cos(a) * b.radius, b.height + Math.sin(elapsed * 0.9 + b.phase) * 0.3, Math.sin(a) * b.radius - 2);
      b.group.rotation.y = -a + Math.PI / 2;
      const flap = Math.sin(elapsed * 9 + b.phase) * 0.55;
      b.wingL.rotation.z = flap;
      b.wingR.rotation.z = -flap;
    });

    // Clouds drift
    this._clouds.forEach((c, i) => {
      c.position.x += delta * (0.14 + i * 0.03);
      if (c.position.x > 22) c.position.x = -22;
    });

    // Butterflies
    this._butterflies.forEach((b, i) => {
      b.phase += delta * 1.5;
      const wander = Math.sin(b.phase) * 0.5;
      b.group.position.x += wander * delta;
      b.group.position.y = 0.5 + i * 0.3 + Math.sin(b.phase * 0.7) * 0.2;
      b.group.rotation.y = elapsed * 0.5 + i;
    });
  }

  dispose(): void {
    [...this._birds, ...this._clouds, ...this._butterflies].forEach(b => {
      this._scene.remove(b.group);
      b.group.traverse(o => {
        if (o instanceof THREE.Mesh) {
          o.geometry.dispose();
          if (Array.isArray(o.material)) o.material.forEach(m => m.dispose());
          else o.material.dispose();
        }
      });
    });
    this._birds = [];
    this._clouds = [];
    this._butterflies = [];
  }
}