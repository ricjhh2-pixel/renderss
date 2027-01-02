import * as THREE from 'three';
import { EffectComposer } from 'postprocessing';
import { RenderPass } from 'postprocessing';
import { EffectPass } from 'postprocessing';
import { SMAAPass } from 'postprocessing';

import { SceneManager } from './SceneManager';
import { CameraController } from './CameraController';
import { AnimationMixer } from './AnimationMixer';
import { Time } from './Time';
import { PostProcessor } from '../effects/PostProcessor';
import { ShotManager } from '../camera/ShotManager';
import { Timeline } from '../animation/Timeline';
import { WordSync } from '../animation/WordSync';
import { AssetLoader } from './AssetLoader';

export interface EngineConfig {
  canvas?: HTMLCanvasElement;
  width: number;
  height: number;
  pixelRatio: number;
  enablePostProcessing: boolean;
  enableShadows: boolean;
  shadowMapSize: number;
  toneMapping: THREE.ToneMapping;
  toneMappingExposure: number;
}

export class Engine {
  public readonly renderer: THREE.WebGLRenderer;
  public readonly scene: THREE.Scene;
  public readonly camera: THREE.PerspectiveCamera;
  public readonly composer?: EffectComposer;
  public readonly sceneManager: SceneManager;
  public readonly cameraController: CameraController;
  public readonly animationMixer: AnimationMixer;
  public readonly time: Time;
  public readonly postProcessor?: PostProcessor;
  public readonly shotManager: ShotManager;
  public readonly timeline: Timeline;
  public readonly wordSync: WordSync;
  public readonly assetLoader: AssetLoader;

  private _config: EngineConfig;
  private _running = false;
  private _frameId = 0;
  private _lastTime = 0;

  constructor(config: Partial<EngineConfig> = {}) {
    this._config = {
      width: config.width ?? 720,
      height: config.height ?? 1280,
      pixelRatio: config.pixelRatio ?? Math.min(window.devicePixelRatio, 2),
      enablePostProcessing: config.enablePostProcessing ?? true,
      enableShadows: config.enableShadows ?? true,
      shadowMapSize: config.shadowMapSize ?? 2048,
      toneMapping: config.toneMapping ?? THREE.ACESFilmicToneMapping,
      toneMappingExposure: config.toneMappingExposure ?? 1.1,
      canvas: config.canvas
    };

    // Renderer
    this.renderer = new THREE.WebGLRenderer({
      canvas: this._config.canvas,
      antialias: true,
      powerPreference: 'high-performance',
      preserveDrawingBuffer: true,
      alpha: false
    });
    this.renderer.setPixelRatio(this._config.pixelRatio);
    this.renderer.setSize(this._config.width, this._config.height);
    this.renderer.shadowMap.enabled = this._config.enableShadows;
    this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    this.renderer.toneMapping = this._config.toneMapping;
    this.renderer.toneMappingExposure = this._config.toneMappingExposure;
    this.renderer.physicallyCorrectLights = true;
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;

    // Scene
    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color(0x8fc8f0);

    // Camera
    this.camera = new THREE.PerspectiveCamera(45, this._config.width / this._config.height, 0.1, 200);
    this.camera.position.set(7, 3.5, 8.5);

    // Core systems
    this.time = new Time();
    this.sceneManager = new SceneManager(this.scene, this.renderer);
    this.cameraController = new CameraController(this.camera, this.renderer.domElement);
    this.animationMixer = new AnimationMixer();
    this.assetLoader = new AssetLoader();
    this.timeline = new Timeline();
    this.wordSync = new WordSync(this.timeline);
    this.shotManager = new ShotManager(this.camera, this.cameraController, this.timeline);

    // Post-processing
    if (this._config.enablePostProcessing) {
      this.composer = new EffectComposer(this.renderer, {
        frameBufferType: THREE.HalfFloatType,
        multisampling: 4
      });
      this.composer.addPass(new RenderPass(this.scene, this.camera));

      this.postProcessor = new PostProcessor(this.composer, this.camera, this.scene, {
        width: this._config.width,
        height: this._config.height,
        enableDOF: true,
        enableMotionBlur: true,
        enableColorGrading: true,
        enableBloom: true,
        enableSSAO: false
      });
    }
  }

  async initialize(): Promise<void> {
    await this.assetLoader.loadAll();
    this.sceneManager.buildWorld();
    this.shotManager.buildShots();
    this.cameraController.enableAutoRotate(0.3);
  }

  start(): void {
    if (this._running) return;
    this._running = true;
    this._lastTime = performance.now();
    this._tick();
  }

  stop(): void {
    this._running = false;
    if (this._frameId) cancelAnimationFrame(this._frameId);
  }

  private _tick = (): void => {
    if (!this._running) return;

    const now = performance.now();
    const delta = Math.min((now - this._lastTime) / 1000, 1/30);
    this._lastTime = now;

    this.time.update(delta);
    this.timeline.update(this.time.elapsed);

    // Update systems
    this.animationMixer.update(delta);
    this.cameraController.update(delta);
    this.shotManager.update(this.time.elapsed);
    this.sceneManager.update(this.time.elapsed, delta);
    this.wordSync.update(this.time.elapsed);

    // Render
    if (this.composer && this.postProcessor) {
      this.postProcessor.update(this.time.elapsed, delta);
      this.composer.render(delta);
    } else {
      this.renderer.render(this.scene, this.camera);
    }

    this._frameId = requestAnimationFrame(this._tick);
  };

  resize(width: number, height: number): void {
    this._config.width = width;
    this._config.height = height;
    this.camera.aspect = width / height;
    this.camera.updateProjectionMatrix();
    this.renderer.setSize(width, height);
    if (this.composer) this.composer.setSize(width, height);
    if (this.postProcessor) this.postProcessor.resize(width, height);
  }

  // Screenshot for headless rendering
  async captureFrame(): Promise<Blob> {
    return new Promise((resolve) => {
      this.renderer.domElement.toBlob((blob) => resolve(blob!), 'image/png');
    });
  }

  dispose(): void {
    this.stop();
    this.renderer.dispose();
    this.sceneManager.dispose();
    this.animationMixer.dispose();
    this.assetLoader.dispose();
    if (this.composer) this.composer.dispose();
  }
}