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
  uniform float exposure;
  uniform float contrast;
  uniform float saturation;
  uniform float temperature;
  uniform float tint;
  uniform vec3 lift;
  uniform vec3 gamma;
  uniform vec3 gain;
  varying vec2 vUv;

  vec3 acesFilm(vec3 x) {
    float a = 2.51;
    float b = 0.03;
    float c = 2.43;
    float d = 0.59;
    float e = 0.14;
    return clamp((x * (a * x + b)) / (x * (c * x + d) + e), 0.0, 1.0);
  }

  vec3 liftGammaGain(vec3 color) {
    color = color * gain;
    color = max(vec3(0.0), color + lift);
    color = pow(max(vec3(0.0), color), vec3(1.0) / gamma);
    return color;
  }

  vec3 temperatureTint(vec3 color, float temp, float tint) {
    // Simple temperature/tint adjustment
    color.r *= 1.0 + temp * 0.1;
    color.b *= 1.0 - temp * 0.1;
    color.g *= 1.0 - tint * 0.05;
    return color;
  }

  void main() {
    vec3 color = texture2D(tColor, vUv).rgb;

    // Exposure
    color *= exp2(exposure);

    // Temperature & Tint
    color = temperatureTint(color, temperature, tint);

    // Lift, Gamma, Gain
    color = liftGammaGain(color);

    // Contrast
    color = mix(vec3(0.5), color, contrast);

    // Saturation
    float luminance = dot(color, vec3(0.2126, 0.7152, 0.0722));
    color = mix(vec3(luminance), color, saturation);

    // ACES Film
    color = acesFilm(color);

    gl_FragColor = vec4(color, 1.0);
  }
`;

export class ColorGradingPass extends Pass {
  public exposure = 0.15;
  public contrast = 1.08;
  public saturation = 1.1;
  public temperature = -0.1;
  public tint = 0.05;
  public lift = new THREE.Vector3(0.01, 0.005, 0.0);
  public gamma = new THREE.Vector3(1.0, 1.0, 1.0);
  public gain = new THREE.Vector3(1.02, 1.02, 0.98);

  private _material: THREE.ShaderMaterial;
  private _quad: FullScreenQuad;

  constructor() {
    super('ColorGradingPass');

    this._material = new THREE.ShaderMaterial({
      vertexShader,
      fragmentShader,
      uniforms: {
        tColor: { value: null },
        exposure: { value: this.exposure },
        contrast: { value: this.contrast },
        saturation: { value: this.saturation },
        temperature: { value: this.temperature },
        tint: { value: this.tint },
        lift: { value: this.lift },
        gamma: { value: this.gamma },
        gain: { value: this.gain }
      },
      depthWrite: false,
      depthTest: false
    });

    this._quad = new FullScreenQuad(this._material);
  }

  render(renderer: THREE.WebGLRenderer, inputBuffer: THREE.WebGLRenderTarget, outputBuffer: THREE.WebGLRenderTarget | null): void {
    this._material.uniforms.tColor.value = inputBuffer.texture;
    this._material.uniforms.exposure.value = this.exposure;
    this._material.uniforms.contrast.value = this.contrast;
    this._material.uniforms.saturation.value = this.saturation;
    this._material.uniforms.temperature.value = this.temperature;
    this._material.uniforms.tint.value = this.tint;
    this._material.uniforms.lift.value = this.lift;
    this._material.uniforms.gamma.value = this.gamma;
    this._material.uniforms.gain.value = this.gain;

    renderer.setRenderTarget(outputBuffer);
    this._quad.render(renderer);
  }

  dispose(): void {
    this._material.dispose();
    this._quad.dispose();
  }
}