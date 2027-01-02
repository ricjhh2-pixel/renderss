import * as THREE from 'three';

export class AnimationMixer {
  private _mixers: THREE.AnimationMixer[] = [];
  private _clocks: Map<THREE.AnimationMixer, THREE.Clock> = new Map();

  add(object: THREE.Object3D): THREE.AnimationMixer {
    const mixer = new THREE.AnimationMixer(object);
    this._mixers.push(mixer);
    this._clocks.set(mixer, new THREE.Clock());
    return mixer;
  }

  remove(mixer: THREE.AnimationMixer): void {
    const idx = this._mixers.indexOf(mixer);
    if (idx >= 0) {
      this._mixers.splice(idx, 1);
      this._clocks.delete(mixer);
    }
  }

  update(delta: number): void {
    this._mixers.forEach(mixer => {
      const clock = this._clocks.get(mixer)!;
      mixer.update(clock.getDelta());
    });
  }

  dispose(): void {
    this._mixers.forEach(m => m.uncacheRoot());
    this._mixers = [];
    this._clocks.clear();
  }
}