import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { TextureLoader } from 'three';

export class AssetLoader {
  private _gltfLoader: GLTFLoader;
  private _textureLoader: TextureLoader;
  private _loaded: Map<string, any> = new Map();
  private _promises: Promise<any>[] = [];

  constructor() {
    this._gltfLoader = new GLTFLoader();
    this._textureLoader = new TextureLoader();
  }

  loadGLTF(url: string): Promise<THREE.Group> {
    const promise = new Promise<THREE.Group>((resolve, reject) => {
      this._gltfLoader.load(url, gltf => resolve(gltf.scene), undefined, reject);
    });
    this._promises.push(promise);
    return promise;
  }

  loadTexture(url: string, options?: { colorSpace?: THREE.ColorSpace; wrap?: THREE.Wrapping }): Promise<THREE.Texture> {
    const promise = new Promise<THREE.Texture>((resolve, reject) => {
      this._textureLoader.load(url, tex => {
        if (options?.colorSpace) tex.colorSpace = options.colorSpace;
        if (options?.wrap) { tex.wrapS = tex.wrapT = options.wrap; }
        resolve(tex);
      }, undefined, reject);
    });
    this._promises.push(promise);
    return promise;
  }

  loadAll(): Promise<void> {
    return Promise.all(this._promises).then(() => {});
  }

  get(key: string): any { return this._loaded.get(key); }
  set(key: string, value: any): void { this._loaded.set(key, value); }

  dispose(): void {
    this._loaded.forEach(v => {
      if (v?.dispose) v.dispose();
      if (v?.geometry?.dispose) v.geometry.dispose();
      if (v?.material?.dispose) v.material.dispose();
    });
    this._loaded.clear();
    this._promises = [];
  }
}