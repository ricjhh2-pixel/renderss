import * as THREE from 'three';

export class CharacterRig {
  private _scene: THREE.Scene;
  private _root: THREE.Group;
  private _parts: Map<string, THREE.Mesh> = new Map();

  // Body parts for animation
  private _head?: THREE.Mesh;
  private _torso?: THREE.Mesh;
  private _pelvis?: THREE.Mesh;
  private _legL?: THREE.Mesh;
  private _legR?: THREE.Mesh;
  private _armL?: THREE.Mesh;
  private _armR?: THREE.Mesh;
  private _cap?: THREE.Mesh;

  constructor(scene: THREE.Scene) {
    this._scene = scene;
    this._root = new THREE.Group();
    this._scene.add(this._root);
  }

  build(): void {
    const skinMat = new THREE.MeshStandardMaterial({ color: 0xffcc9c, roughness: 0.55, flatShading: true });
    const shirtMat = new THREE.MeshStandardMaterial({ color: 0x26a69a, roughness: 0.8, flatShading: true });
    const pantsMat = new THREE.MeshStandardMaterial({ color: 0x546e7a, roughness: 0.85, flatShading: true });
    const capMat = new THREE.MeshStandardMaterial({ color: 0xe53935, roughness: 0.8, flatShading: true });
    const eyeMat = new THREE.MeshStandardMaterial({ color: 0x1a1a1a, flatShading: true });

    // Pelvis
    this._pelvis = new THREE.Mesh(new THREE.BoxGeometry(0.30, 0.16, 0.19), pantsMat);
    this._pelvis.position.set(0, 0.74, 0);
    this._pelvis.castShadow = true;
    this._root.add(this._pelvis);

    // Torso
    this._torso = new THREE.Mesh(new THREE.BoxGeometry(0.33, 0.40, 0.21), shirtMat);
    this._torso.position.set(0, 1.1, 0);
    this._torso.castShadow = true;
    this._root.add(this._torso);

    // Head
    this._head = new THREE.Mesh(new THREE.SphereGeometry(0.115, 14, 14), skinMat);
    this._head.position.set(0, 1.38, 0);
    this._head.scale.set(1, 1.05, 1);
    this._head.castShadow = true;
    this._root.add(this._head);

    // Cap
    this._cap = new THREE.Mesh(new THREE.CylinderGeometry(0.115, 0.115, 0.05, 12), capMat);
    this._cap.position.set(0, 1.43, 0);
    this._root.add(this._cap);
    const brim = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.015, 0.1), capMat);
    brim.position.set(0, 1.42, 0.1);
    this._root.add(brim);

    // Eyes
    const eyeL = new THREE.Mesh(new THREE.SphereGeometry(0.016, 6, 6), eyeMat);
    eyeL.position.set(-0.045, 1.38, 0.1);
    this._root.add(eyeL);
    const eyeR = new THREE.Mesh(new THREE.SphereGeometry(0.016, 6, 6), eyeMat);
    eyeR.position.set(0.045, 1.38, 0.1);
    this._root.add(eyeR);

    // Legs
    this._legL = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.5, 0.09), pantsMat);
    this._legL.geometry.translate(0, -0.25, 0);
    this._legL.position.set(-0.09, 0.65, 0);
    this._legL.castShadow = true;
    this._root.add(this._legL);

    this._legR = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.5, 0.09), pantsMat);
    this._legR.geometry.translate(0, -0.25, 0);
    this._legR.position.set(0.09, 0.65, 0);
    this._legR.castShadow = true;
    this._root.add(this._legR);

    // Arms
    this._armL = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.42, 0.07), shirtMat);
    this._armL.geometry.translate(0, -0.21, 0);
    this._armL.position.set(-0.2, 1.1, 0.12);
    this._armL.castShadow = true;
    this._root.add(this._armL);

    this._armR = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.42, 0.07), shirtMat);
    this._armR.geometry.translate(0, -0.21, 0);
    this._armR.position.set(0.2, 1.1, 0.12);
    this._armR.castShadow = true;
    this._root.add(this._armR);

    // Initial pose - holding handlebars
    this._armL.rotation.x = -0.9;
    this._armR.rotation.x = -0.9;
    this._armL.rotation.z = 0.15;
    this._armR.rotation.z = -0.15;
  }

  getRoot(): THREE.Group { return this._root; }

  setPosition(x: number, y: number, z: number): void {
    this._root.position.set(x, y, z);
  }

  setRotation(y: number): void {
    this._root.rotation.y = y;
  }

  update(elapsed: number, delta: number, pedalPhase: number): void {
    // Walk/run cycle synced to pedal
    const phase = pedalPhase;

    // Legs - alternate like pedaling
    if (this._legL) this._legL.rotation.x = 0.55 * Math.sin(phase * 0.55);
    if (this._legR) this._legR.rotation.x = 0.55 * Math.sin(phase * 0.55 + Math.PI);

    // Arms - subtle follow-through
    if (this._armL) {
      this._armL.rotation.x = -0.9 + 0.1 * Math.sin(phase * 0.55);
      this._armL.rotation.z = 0.15 + 0.05 * Math.sin(phase * 0.55 + Math.PI);
    }
    if (this._armR) {
      this._armR.rotation.x = -0.9 - 0.1 * Math.sin(phase * 0.55);
      this._armR.rotation.z = -0.15 - 0.05 * Math.sin(phase * 0.55 + Math.PI);
    }

    // Torso slight lean
    if (this._torso) this._torso.rotation.z = 0.02 * Math.sin(phase * 0.55);

    // Head subtle bob
    if (this._head) this._head.position.y = 1.38 + 0.01 * Math.sin(phase * 1.1);

    // Cap follows head
    if (this._cap) this._cap.position.y = 1.43 + 0.01 * Math.sin(phase * 1.1);
  }

  dispose(): void {
    this._scene.remove(this._root);
    this._root.traverse(o => {
      if (o instanceof THREE.Mesh) {
        o.geometry.dispose();
        if (Array.isArray(o.material)) o.material.forEach(m => m.dispose());
        else o.material.dispose();
      }
    });
  }
}