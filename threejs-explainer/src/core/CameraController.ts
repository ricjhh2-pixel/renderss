import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';

export class CameraController {
  public readonly controls: OrbitControls;
  private _camera: THREE.PerspectiveCamera;
  private _autoRotateSpeed = 0;
  private _shakeIntensity = 0;
  private _shakeDecay = 0;
  private _shakeTime = 0;

  constructor(camera: THREE.PerspectiveCamera, domElement: HTMLElement) {
    this._camera = camera;
    this.controls = new OrbitControls(camera, domElement);
    this.controls.target.set(0.4, 1.0, 0);
    this.controls.enableDamping = true;
    this.controls.dampingFactor = 0.06;
    this.controls.minDistance = 3.5;
    this.controls.maxDistance = 22;
    this.controls.maxPolarAngle = Math.PI * 0.49;
    this.controls.enablePan = false;
    this.controls.update();
  }

  enableAutoRotate(speed: number): void {
    this._autoRotateSpeed = speed;
    this.controls.autoRotate = true;
    this.controls.autoRotateSpeed = speed;
  }

  setTarget(target: THREE.Vector3): void {
    this.controls.target.lerp(target, 0.1);
  }

  shake(intensity: number, duration: number): void {
    this._shakeIntensity = intensity;
    this._shakeDecay = intensity / duration;
    this._shakeTime = duration;
  }

  update(delta: number): void {
    if (this._shakeTime > 0) {
      this._shakeTime -= delta;
      this._shakeIntensity = Math.max(0, this._shakeIntensity - this._shakeDecay * delta);
      const shakeX = (Math.random() - 0.5) * this._shakeIntensity;
      const shakeY = (Math.random() - 0.5) * this._shakeIntensity;
      this._camera.position.x += shakeX;
      this._camera.position.y += shakeY;
    }

    this.controls.update();
  }

  dispose(): void {
    this.controls.dispose();
  }
}