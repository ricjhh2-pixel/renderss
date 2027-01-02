import * as THREE from 'three';
import { EffectComposer, EffectPass, RenderPass, SMAAPass, BloomPass, SSAOPass } from 'postprocessing';
import { BokehDepthOfFieldPass } from './DOFPass';
import { MotionBlurPass } from './MotionBlurPass';
import { ColorGradingPass } from './ColorGradingPass';

export interface PostProcessorConfig {
  width: number;
  height: number;
  enableDOF: boolean;
  enableMotionBlur: boolean;
  enableColorGrading: boolean;
  enableBloom: boolean;
  enableSSAO: boolean;
}

export class PostProcessor {
  public readonly composer: EffectComposer;
  private _camera: THREE.PerspectiveCamera;
  private _scene: THREE.Scene;
  private _config: PostProcessorConfig;

  private _dofPass?: BokehDepthOfFieldPass;
  private _motionBlurPass?: MotionBlurPass;
  private _colorGradingPass?: ColorGradingPass;
  private _bloomPass?: BloomPass;
  private _smaaPass?: SMAAPass;

  private _focusTarget?: THREE.Object3D;
  private _focusDistance = 5;
  private _aperture = 0.02;
  private _focalLength = 35;

  constructor(composer: EffectComposer, camera: THREE.PerspectiveCamera, scene: THREE.Scene, config: PostProcessorConfig) {
    this.composer = composer;
    this._camera = camera;
    this._scene = scene;
    this._config = config;
    this._buildPasses();
  }

  private _buildPasses(): void {
    if (this._config.enableDOF) {
      this._dofPass = new BokehDepthOfFieldPass(this._camera, {
        focusDistance: this._focusDistance,
        aperture: this._aperture,
        focalLength: this._focalLength,
        maxBlur: 1.0,
        samples: 16,
        rings: 3
      });
      this.composer.addPass(new EffectPass(this._camera, this._dofPass));
    }

    if (this._config.enableMotionBlur) {
      this._motionBlurPass = new MotionBlurPass({
        velocityScale: 1.0,
        maxBlur: 0.5,
        samples: 16,
        jitter: 0.0
      });
      this.composer.addPass(new EffectPass(this._camera, this._motionBlurPass));
    }

    if (this._config.enableBloom) {
      this._bloomPass = new BloomPass({
        intensity: 0.6,
        mipmapBlur: true,
        luminanceThreshold: 0.85,
        luminanceSmoothing: 0.025
      });
      this.composer.addPass(new EffectPass(this._camera, this._bloomPass));
    }

    if (this._config.enableColorGrading) {
      this._colorGradingPass = new ColorGradingPass();
      this.composer.addPass(new EffectPass(this._camera, this._colorGradingPass));
    }

    this._smaaPass = new SMAAPass(window.innerWidth, window.innerHeight);
    this.composer.addPass(new EffectPass(this._camera, this._smaaPass));
  }

  setFocusTarget(target: THREE.Object3D | null, distance?: number, aperture?: number): void {
    this._focusTarget = target || undefined;
    if (distance !== undefined) this._focusDistance = distance;
    if (aperture !== undefined) this._aperture = aperture;
    if (this._dofPass) {
      this._dofPass.focusDistance = this._focusDistance;
      this._dofPass.aperture = this._aperture;
    }
  }

  update(elapsed: number, delta: number): void {
    if (this._focusTarget && this._dofPass) {
      const targetPos = new THREE.Vector3();
      this._focusTarget.getWorldPosition(targetPos);
      const camPos = this._camera.position;
      const dist = camPos.distanceTo(targetPos);
      this._dofPass.focusDistance = dist;
    }

    if (this._motionBlurPass) {
      this._motionBlurPass.update(delta);
    }
  }

  resize(width: number, height: number): void {
    this.composer.setSize(width, height);
    if (this._smaaPass) {
      (this._smaaPass as any).renderTargetWidth = width;
      (this._smaaPass as any).renderTargetHeight = height;
    }
  }

  getDOFPass(): BokehDepthOfFieldPass | undefined { return this._dofPass; }
  getMotionBlurPass(): MotionBlurPass | undefined { return this._motionBlurPass; }
  getColorGradingPass(): ColorGradingPass | undefined { return this._colorGradingPass; }
}