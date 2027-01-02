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
  uniform sampler2D tDepth;
  uniform float focusDistance;
  uniform float aperture;
  uniform float focalLength;
  uniform float maxBlur;
  uniform int samples;
  uniform int rings;
  varying vec2 vUv;

  #include <common>
  #include <packing>

  float getDepth(vec2 uv) {
    return texture2D(tDepth, uv).r;
  }

  vec3 getColor(vec2 uv) {
    return texture2D(tColor, uv).rgb;
  }

  float coc(float depth) {
    float A = focalLength * focalLength / (aperture * (focusDistance - focalLength));
    float B = (focusDistance - focalLength) / (depth - focalLength);
    return A * abs(1.0 - B);
  }

  void main() {
    float depth = getDepth(vUv);
    float c = coc(depth);
    float blur = clamp(c * maxBlur, 0.0, 1.0);

    vec3 color = vec3(0.0);
    float totalWeight = 0.0;

    for (int r = 0; r < 3; r++) {
      float ringRadius = float(r) * (blur / 2.0);
      int ringSamples = samples / 3;
      for (int s = 0; s < 16; s++) {
        if (s >= ringSamples) break;
        float angle = float(s) * 6.28318 / float(ringSamples) + float(r) * 1.37;
        vec2 offset = vec2(cos(angle), sin(angle)) * ringRadius * 0.005;
        vec2 sampleUv = vUv + offset;
        if (sampleUv.x >= 0.0 && sampleUv.x <= 1.0 && sampleUv.y >= 0.0 && sampleUv.y <= 1.0) {
          float w = 1.0 - ringRadius;
          color += getColor(sampleUv) * w;
          totalWeight += w;
        }
      }
    }

    color += getColor(vUv) * (1.0 - blur);
    totalWeight += (1.0 - blur);

    gl_FragColor = vec4(color / totalWeight, 1.0);
  }
`;

export class BokehDepthOfFieldPass extends Pass {
  public focusDistance = 5;
  public aperture = 0.02;
  public focalLength = 35;
  public maxBlur = 1.0;
  public samples = 16;
  public rings = 3;

  private _material: THREE.ShaderMaterial;
  private _quad: FullScreenQuad;
  private _depthTexture: THREE.DepthTexture;

  constructor(camera: THREE.Camera, options: Partial<{
    focusDistance: number;
    aperture: number;
    focalLength: number;
    maxBlur: number;
    samples: number;
    rings: number;
  }> = {}) {
    super('BokehDepthOfFieldPass');

    Object.assign(this, options);

    this._depthTexture = new THREE.DepthTexture();
    this._depthTexture.type = THREE.UnsignedIntType;

    this._material = new THREE.ShaderMaterial({
      vertexShader,
      fragmentShader,
      uniforms: {
        tColor: { value: null },
        tDepth: { value: this._depthTexture },
        focusDistance: { value: this.focusDistance },
        aperture: { value: this.aperture },
        focalLength: { value: this.focalLength },
        maxBlur: { value: this.maxBlur },
        samples: { value: this.samples },
        rings: { value: this.rings }
      },
      depthWrite: false,
      depthTest: false
    });

    this._quad = new FullScreenQuad(this._material);
  }

  render(renderer: THREE.WebGLRenderer, inputBuffer: THREE.WebGLRenderTarget, outputBuffer: THREE.WebGLRenderTarget | null): void {
    this._material.uniforms.tColor.value = inputBuffer.texture;
    this._material.uniforms.tDepth.value = inputBuffer.depthTexture || this._depthTexture;
    this._material.uniforms.focusDistance.value = this.focusDistance;
    this._material.uniforms.aperture.value = this.aperture;
    this._material.uniforms.focalLength.value = this.focalLength;
    this._material.uniforms.maxBlur.value = this.maxBlur;

    renderer.setRenderTarget(outputBuffer);
    this._quad.render(renderer);
  }

  setSize(width: number, height: number): void {
    this._depthTexture.image.width = width;
    this._depthTexture.image.height = height;
    this._depthTexture.needsUpdate = true;
  }

  dispose(): void {
    this._material.dispose();
    this._quad.dispose();
    this._depthTexture.dispose();
  }
}