import * as THREE from 'three';
import { Pass, FullScreenQuad } from 'postprocessing';

const vertexShader = `
  varying vec2 vUv;
  void main() {
    vUv = uv;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
  }
`;

const fragmentShader = `
  uniform sampler2D tColor;
  uniform sampler2D tVelocity;
  uniform float velocityScale;
  uniform float maxBlur;
  uniform int samples;
  varying vec2 vUv;

  void main() {
    vec2 velocity = texture2D(tVelocity, vUv).rg * velocityScale;
    float blurLength = length(velocity);
    blurLength = min(blurLength, maxBlur);

    vec3 color = vec3(0.0);
    float totalWeight = 0.0;

    for (int i = 0; i < 16; i++) {
      if (i >= samples) break;
      float t = float(i) / float(samples - 1);
      vec2 offset = velocity * t;
      vec2 sampleUv = vUv + offset;
      if (sampleUv.x >= 0.0 && sampleUv.x <= 1.0 && sampleUv.y >= 0.0 && sampleUv.y <= 1.0) {
        float w = 1.0 - t;
        color += texture2D(tColor, sampleUv).rgb * w;
        totalWeight += w;
      }
    }

    color += texture2D(tColor, vUv).rgb * (1.0 - smoothstep(0.0, maxBlur, blurLength));
    totalWeight += (1.0 - smoothstep(0.0, maxBlur, blurLength));

    gl_FragColor = vec4(color / totalWeight, 1.0);
  }
`;

export class MotionBlurPass extends Pass {
  public velocityScale = 1.0;
  public maxBlur = 0.5;
  public samples = 16;

  private _material: THREE.ShaderMaterial;
  private _quad: FullScreenQuad;
  private _velocityTarget: THREE.WebGLRenderTarget;
  private _prevViewProj: THREE.Matrix4;

  constructor(options: Partial<{ velocityScale: number; maxBlur: number; samples: number }> = {}) {
    super('MotionBlurPass');
    Object.assign(this, options);

    this._velocityTarget = new THREE.WebGLRenderTarget(1, 1, {
      minFilter: THREE.LinearFilter,
      magFilter: THREE.LinearFilter,
      format: THREE.RGFormat,
      type: THREE.HalfFloatType
    });

    this._prevViewProj = new THREE.Matrix4();

    this._material = new THREE.ShaderMaterial({
      vertexShader,
      fragmentShader,
      uniforms: {
        tColor: { value: null },
        tVelocity: { value: this._velocityTarget.texture },
        velocityScale: { value: this.velocityScale },
        maxBlur: { value: this.maxBlur },
        samples: { value: this.samples }
      },
      depthWrite: false,
      depthTest: false
    });

    this._quad = new FullScreenQuad(this._material);
  }

  update(delta: number): void {
    // Velocity buffer generation would happen in the main render loop
    // This is a simplified version - full implementation needs velocity shader
  }

  render(renderer: THREE.WebGLRenderer, inputBuffer: THREE.WebGLRenderTarget, outputBuffer: THREE.WebGLRenderTarget | null): void {
    this._material.uniforms.tColor.value = inputBuffer.texture;
    this._material.uniforms.velocityScale.value = this.velocityScale;
    this._material.uniforms.maxBlur.value = this.maxBlur;

    renderer.setRenderTarget(outputBuffer);
    this._quad.render(renderer);
  }

  setSize(width: number, height: number): void {
    this._velocityTarget.setSize(width, height);
  }

  dispose(): void {
    this._material.dispose();
    this._quad.dispose();
    this._velocityTarget.dispose();
  }
}