import * as THREE from 'three';
import { CameraController } from '../core/CameraController';
import { Timeline } from '../animation/Timeline';

export interface Shot {
  startTime: number;
  endTime: number;
  cameraStart: THREE.Vector3;
  cameraEnd: THREE.Vector3;
  targetStart: THREE.Vector3;
  targetEnd: THREE.Vector3;
  fovStart: number;
  fovEnd: number;
  apertureStart: number;
  apertureEnd: number;
  shakeIntensity?: number;
  shakeTime?: number;
}

export class ShotManager {
  private _camera: THREE.PerspectiveCamera;
  private _cameraController: CameraController;
  private _timeline: Timeline;
  private _shots: Shot[] = [];
  private _currentShotIndex = -1;

  constructor(camera: THREE.PerspectiveCamera, cameraController: CameraController, timeline: Timeline) {
    this._camera = camera;
    this._cameraController = cameraController;
    this._timeline = timeline;
  }

  buildShots(): void {
    const DUR = 106; // ~106 seconds total

    this._shots = [
      // Hook: garage -> bike pulled out -> imagine watering
      { startTime: 0, endTime: 6.17, cameraStart: new THREE.Vector3(-3.4, 3.2, 8.6), cameraEnd: new THREE.Vector3(-2.6, 2.6, 6.4), targetStart: new THREE.Vector3(-5.6, 8.6, 1.1), targetEnd: new THREE.Vector3(-5.6, 8.4, 1.0), fovStart: 30, fovEnd: 30, apertureStart: 5.6, apertureEnd: 5.6 },

      // F1: lift bike -> setup pump
      { startTime: 6.17, endTime: 15.32, cameraStart: new THREE.Vector3(2.8, 2.2, 4.8), cameraEnd: new THREE.Vector3(3.6, 1.45, 3.6), targetStart: new THREE.Vector3(0.4, 0, 0.7), targetEnd: new THREE.Vector3(0.4, 0.2, 0.75), fovStart: 34, fovEnd: 34, apertureStart: 4.0, apertureEnd: 4.0, shakeIntensity: 0.02, shakeTime: 0.4 },

      // P1: dry garden -> well -> tired
      { startTime: 15.32, endTime: 24.84, cameraStart: new THREE.Vector3(6.2, 1.5, -1.7), cameraEnd: new THREE.Vector3(5.8, 1.35, -2.3), targetStart: new THREE.Vector3(4.6, 0.6, 0.35), targetEnd: new THREE.Vector3(4.6, 0.8, 0.35), fovStart: 36, fovEnd: 36, apertureStart: 3.5, apertureEnd: 3.5 },
      { startTime: 24.84, endTime: 27.38, cameraStart: new THREE.Vector3(1.3, 1.6, 4.6), cameraEnd: new THREE.Vector3(2.7, 1.5, 5.5), targetStart: new THREE.Vector3(3.1, 5.2, 0.3), targetEnd: new THREE.Vector3(3.1, 5.2, 0.3), fovStart: 32, fovEnd: 32, apertureStart: 5.6, apertureEnd: 5.6 },
      { startTime: 27.38, endTime: 35.63, cameraStart: new THREE.Vector3(1.2, 2.1, 2.6), cameraEnd: new THREE.Vector3(1.9, 1.75, 1.9), targetStart: new THREE.Vector3(3.1, 5.2, 0.8), targetEnd: new THREE.Vector3(3.1, 5.2, 0.75), fovStart: 36, fovEnd: 36, apertureStart: 3.5, apertureEnd: 3.5 },

      // F1 continued: connect hose -> tank
      { startTime: 35.63, endTime: 44.41, cameraStart: new THREE.Vector3(3.0, 1.7, 4.3), cameraEnd: new THREE.Vector3(3.6, 1.25, 3.5), targetStart: new THREE.Vector3(0.4, 0, 0.55), targetEnd: new THREE.Vector3(0.4, 0, 0.6), fovStart: 34, fovEnd: 34, apertureStart: 4.0, apertureEnd: 4.0 },
      { startTime: 44.41, endTime: 46.45, cameraStart: new THREE.Vector3(4.0, 1.05, 3.9), cameraEnd: new THREE.Vector3(3.3, 0.95, 3.2), targetStart: new THREE.Vector3(-0.4, 0, 0.45), targetEnd: new THREE.Vector3(-0.5, 0, 0.5), fovStart: 40, fovEnd: 40, apertureStart: 3.0, apertureEnd: 3.0 },
      { startTime: 46.45, endTime: 53.56, cameraStart: new THREE.Vector3(-3.0, 2.9, -2.2), cameraEnd: new THREE.Vector3(-4.0, 2.4, -3.6), targetStart: new THREE.Vector3(0.4, 0, 0.9), targetEnd: new THREE.Vector3(-0.2, 0, 1.0), fovStart: 30, fovEnd: 30, apertureStart: 5.6, apertureEnd: 5.6 },

      // P2: pedal, water rises then falls
      { startTime: 53.56, endTime: 64.63, cameraStart: new THREE.Vector3(2.5, 1.5, 4.5), cameraEnd: new THREE.Vector3(3.1, 1.05, 3.9), targetStart: new THREE.Vector3(-0.7, 0, 0.7), targetEnd: new THREE.Vector3(-0.75, 0, 0.65), fovStart: 38, fovEnd: 38, apertureStart: 3.2, apertureEnd: 3.2 },
      { startTime: 64.63, endTime: 66.73, cameraStart: new THREE.Vector3(-1.6, 1.0, 3.4), cameraEnd: new THREE.Vector3(-1.5, 0.9, 4.1), targetStart: new THREE.Vector3(-0.7, 0, 0.5), targetEnd: new THREE.Vector3(-0.7, 0, 0.5), fovStart: 34, fovEnd: 34, apertureStart: 3.5, apertureEnd: 3.5 },

      // F2: zoom valve
      { startTime: 66.73, endTime: 71.96, cameraStart: new THREE.Vector3(3.1, 1.45, -3.9), cameraEnd: new THREE.Vector3(3.1, 1.4, -3.6), targetStart: new THREE.Vector3(3.1, 5.2, 1.35), targetEnd: new THREE.Vector3(3.1, 5.2, 1.3), fovStart: 36, fovEnd: 36, apertureStart: 3.2, apertureEnd: 3.2 },
      { startTime: 71.96, endTime: 80.79, cameraStart: new THREE.Vector3(3.1, 1.75, -3.3), cameraEnd: new THREE.Vector3(3.1, 1.6, -2.9), targetStart: new THREE.Vector3(3.1, 5.2, 1.35), targetEnd: new THREE.Vector3(3.1, 5.2, 1.35), fovStart: 34, fovEnd: 34, apertureStart: 3.5, apertureEnd: 3.5 },

      // P3: leak (zoom clamp)
      { startTime: 80.79, endTime: 82.89, cameraStart: new THREE.Vector3(1.1, 0.95, 3.0), cameraEnd: new THREE.Vector3(1.15, 0.85, 3.5), targetStart: new THREE.Vector3(1.1, 4.7, 0.75), targetEnd: new THREE.Vector3(1.1, 4.7, 0.75), fovStart: 36, fovEnd: 36, apertureStart: 3.2, apertureEnd: 3.2 },

      // F3: clamp + seal + pump lowered
      { startTime: 82.89, endTime: 91.57, cameraStart: new THREE.Vector3(2.0, 1.25, 4.0), cameraEnd: new THREE.Vector3(2.4, 1.1, 3.5), targetStart: new THREE.Vector3(-0.85, 0, 0.5), targetEnd: new THREE.Vector3(-0.9, 0, 0.48), fovStart: 36, fovEnd: 36, apertureStart: 3.0, apertureEnd: 3.0 },
      { startTime: 91.57, endTime: 100.42, cameraStart: new THREE.Vector3(2.9, 1.1, 4.2), cameraEnd: new THREE.Vector3(3.3, 1.1, 3.6), targetStart: new THREE.Vector3(-0.8, 0, 0.5), targetEnd: new THREE.Vector3(-0.85, 0, 0.5), fovStart: 34, fovEnd: 34, apertureStart: 3.5, apertureEnd: 3.5 },
      { startTime: 100.42, endTime: 105.9, cameraStart: new THREE.Vector3(3.8, 1.45, 4.6), cameraEnd: new THREE.Vector3(4.4, 1.8, 3.8), targetStart: new THREE.Vector3(-0.4, 0, 0.8), targetEnd: new THREE.Vector3(-0.4, 0.3, 0.8), fovStart: 32, fovEnd: 32, apertureStart: 5.6, apertureEnd: 5.6 },

      // Payoff: tank full, sit relaxed
      { startTime: 105.9, endTime: 110.0, cameraStart: new THREE.Vector3(-3.0, 3.6, 3.6), cameraEnd: new THREE.Vector3(-3.4, 3.0, 3.0), targetStart: new THREE.Vector3(-2.6, 4.6, 0.4), targetEnd: new THREE.Vector3(-2.6, 4.6, 0.4), fovStart: 34, fovEnd: 34, apertureStart: 4.0, apertureEnd: 4.0 },
      { startTime: 110.0, endTime: 115.0, cameraStart: new THREE.Vector3(-4.9, 1.3, 4.5), cameraEnd: new THREE.Vector3(-4.3, 1.15, 3.8), targetStart: new THREE.Vector3(-4.9, 1.5, 0.55), targetEnd: new THREE.Vector3(-4.9, 1.5, 0.6), fovStart: 38, fovEnd: 38, apertureStart: 3.0, apertureEnd: 3.0 },

      // CTA
      { startTime: 115.0, endTime: 120.0, cameraStart: new THREE.Vector3(2.7, 1.05, 3.5), cameraEnd: new THREE.Vector3(2.4, 0.95, 3.1), targetStart: new THREE.Vector3(-0.28, 0.065, 0.4), targetEnd: new THREE.Vector3(-0.3, 0, 0.4), fovStart: 38, fovEnd: 38, apertureStart: 3.0, apertureEnd: 3.0 },
      { startTime: 120.0, endTime: 125.0, cameraStart: new THREE.Vector3(2.3, 1.1, 3.7), cameraEnd: new THREE.Vector3(2.0, 1.0, 3.4), targetStart: new THREE.Vector3(-0.55, 0, 0.4), targetEnd: new THREE.Vector3(-0.55, 0, 0.4), fovStart: 36, fovEnd: 36, apertureStart: 3.2, apertureEnd: 3.2 },

      // Outro: wide return
      { startTime: 125.0, endTime: DUR, cameraStart: new THREE.Vector3(5.8, 3.4, -11.8), cameraEnd: new THREE.Vector3(7.6, 2.6, -14.5), targetStart: new THREE.Vector3(0.6, 3.4, 0.6), targetEnd: new THREE.Vector3(0.4, 2.6, 0.4), fovStart: 26, fovEnd: 26, apertureStart: 5.6, apertureEnd: 5.6 }
    ];
  }

  update(elapsed: number): void {
    const shot = this._findShot(elapsed);
    if (!shot) return;

    const t = (elapsed - shot.startTime) / (shot.endTime - shot.startTime);
    const eased = this._easeInOutCubic(t);

    this._camera.position.lerpVectors(shot.cameraStart, shot.cameraEnd, eased);
    this._cameraController.setTarget(new THREE.Vector3().lerpVectors(shot.targetStart, shot.targetEnd, eased));
    this._camera.fov = THREE.MathUtils.lerp(shot.fovStart, shot.fovEnd, eased);
    this._camera.updateProjectionMatrix();

    // Aperture for DOF
    if (shot.apertureStart !== shot.apertureEnd) {
      const aperture = THREE.MathUtils.lerp(shot.apertureStart, shot.apertureEnd, eased);
      // Would be applied to DOF pass
    }

    // Camera shake
    if (shot.shakeIntensity && shot.shakeTime) {
      this._cameraController.shake(shot.shakeIntensity, shot.shakeTime);
    }
  }

  private _findShot(elapsed: number): Shot | null {
    for (let i = 0; i < this._shots.length; i++) {
      if (elapsed >= this._shots[i].startTime && elapsed < this._shots[i].endTime) {
        return this._shots[i];
      }
    }
    return this._shots[this._shots.length - 1] || null;
  }

  private _easeInOutCubic(t: number): number {
    return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  }

  getShots(): Shot[] { return this._shots; }
}