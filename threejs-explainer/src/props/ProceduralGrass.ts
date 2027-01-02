import * as THREE from 'three';
import { InstancedMesh, BufferGeometry, BufferAttribute } from 'three';
import { SimplexNoise } from 'simplex-noise';

export interface GrassConfig {
  count: number;
  area: number;
  bladeHeight: number;
  bladeWidth: number;
  colorVariation: number;
  windSpeed: number;
  windStrength: number;
}

export class ProceduralGrass {
  private _scene: THREE.Scene;
  private _config: GrassConfig;
  private _mesh?: InstancedMesh;
  private _material?: THREE.ShaderMaterial;
  private _noise: SimplexNoise;
  private _time = 0;

  private readonly _vertexShader = `
    attribute vec3 instancePosition;
    attribute float instanceScale;
    attribute float instancePhase;
    uniform float time;
    uniform float windSpeed;
    uniform float windStrength;
    uniform mat4 modelViewMatrix;
    uniform mat4 projectionMatrix;
    varying vec2 vUv;
    varying float vHeight;

    // Simplex noise approximation
    vec3 mod289(vec3 x) { return x - floor(x * (1.0 / 289.0)) * 289.0; }
    vec4 mod289(vec4 x) { return x - floor(x * (1.0 / 289.0)) * 289.0; }
    vec4 permute(vec4 x) { return mod289((x * 34.0 + 1.0) * x); }
    vec4 taylorInvSqrt(vec4 r) { return 1.79284291400159 - 0.85373472095314 * r; }
    float snoise(vec3 v) {
      const vec2 C = vec2(1.0/6.0, 1.0/3.0);
      const vec4 D = vec4(0.0, 0.5, 1.0, 2.0);
      vec3 i = floor(v + dot(v, C.yyy));
      vec3 x0 = v - i + dot(i, C.xxx);
      vec3 g = step(x0.yzx, x0.xyz);
      vec3 l = 1.0 - g;
      vec3 i1 = min(g.xyz, l.zxy);
      vec3 i2 = max(g.xyz, l.zxy);
      vec3 x1 = x0 - i1 + C.xxx;
      vec3 x2 = x0 - i2 + C.yyy;
      vec3 x3 = x0 - D.xyz;
      i = mod289(i);
      vec4 p = permute(permute(permute(i.z + vec4(0.0, i1.z, i2.z, 1.0))
        + i.y + vec4(0.0, i1.y, i2.y, 1.0))
        + i.x + vec4(0.0, i1.x, i2.x, 1.0));
      float n_ = 1.0/7.0;
      vec3 ns = n_ * D.wyz - D.xzx;
      vec4 j = p - 49.0 * floor(p * ns.z * ns.z);
      vec4 x_ = floor(j * ns.z);
      vec4 y_ = floor(j - 7.0 * x_);
      vec4 x = x_ * ns.x + ns.yyyy;
      vec4 y = y_ * ns.x + ns.yyyy;
      vec4 h = 1.0 - abs(x) - abs(y);
      vec4 b0 = vec4(x.xy, y.xy);
      vec4 b1 = vec4(x.zw, y.zw);
      vec4 s0 = floor(b0) * 2.0 + 1.0;
      vec4 s1 = floor(b1) * 2.0 + 1.0;
      vec4 sh = -step(h, vec4(0.0));
      vec4 a0 = b0.xzyw + s0.xzyw * sh.xxyy;
      vec4 a1 = b1.xzyw + s1.xzyw * sh.zzww;
      vec3 p0 = vec3(a0.xy, h.x);
      vec3 p1 = vec3(a0.zw, h.y);
      vec3 p2 = vec3(a1.xy, h.z);
      vec3 p3 = vec3(a1.zw, h.w);
      vec4 norm = taylorInvSqrt(vec4(dot(p0,p0), dot(p1,p1), dot(p2,p2), dot(p3,p3)));
      p0 *= norm.x; p1 *= norm.y; p2 *= norm.z; p3 *= norm.w;
      vec4 m = max(0.6 - vec4(dot(x0,x0), dot(x1,x1), dot(x2,x2), dot(x3,x3)), 0.0);
      m = m * m;
      return 42.0 * dot(m*m, vec4(dot(p0,x0), dot(p1,x1), dot(p2,x2), dot(p3,x3)));
    }

    void main() {
      vUv = uv;
      vHeight = position.y;

      vec3 pos = position * instanceScale;
      vec3 worldPos = instancePosition + pos;

      // Wind sway - only affect top portion of blade
      float windInfluence = smoothstep(0.3, 1.0, vHeight);
      float windPhase = instancePosition.x * 0.1 + instancePosition.z * 0.15 + time * windSpeed + instancePhase;
      float wind = snoise(vec3(windPhase, 0.0, 0.0)) * windStrength * windInfluence;
      float windSide = snoise(vec3(0.0, windPhase, 0.0)) * windStrength * 0.5 * windInfluence;

      worldPos.x += wind;
      worldPos.z += windSide;

      vec4 mvPosition = modelViewMatrix * vec4(worldPos, 1.0);
      gl_Position = projectionMatrix * mvPosition;
    }
  `;

  private readonly _fragmentShader = `
    varying vec2 vUv;
    varying float vHeight;
    uniform vec3 baseColor;
    uniform vec3 tipColor;
    uniform float colorVariation;

    void main() {
      float t = vHeight;
      vec3 color = mix(baseColor, tipColor, t);
      // Add subtle variation
      float var = sin(vUv.x * 50.0 + vUv.y * 30.0) * colorVariation;
      color += var;
      gl_FragColor = vec4(color, 1.0);
    }
  `;

  constructor(scene: THREE.Scene, config: Partial<GrassConfig> = {}) {
    this._scene = scene;
    this._config = {
      count: config.count ?? 12000,
      area: config.area ?? 40,
      bladeHeight: config.bladeHeight ?? 0.18,
      bladeWidth: config.bladeWidth ?? 0.02,
      colorVariation: config.colorVariation ?? 0.08,
      windSpeed: config.windSpeed ?? 0.8,
      windStrength: config.windStrength ?? 0.04
    };
    this._noise = new SimplexNoise(Math.random);
  }

  build(): InstancedMesh {
    const { count, area, bladeHeight, bladeWidth, colorVariation, windSpeed, windStrength } = this._config;

    // Single blade geometry (triangle strip)
    const bladeGeo = new THREE.BufferGeometry();
    const positions = new Float32Array([
      -bladeWidth, 0, 0,
      bladeWidth, 0, 0,
      -bladeWidth * 0.5, bladeHeight * 0.5, 0,
      0, bladeHeight, 0,
      bladeWidth * 0.5, bladeHeight * 0.5, 0,
    ]);
    const uvs = new Float32Array([
      0, 0, 1, 0, 0.5, 0.5, 0.5, 1, 1, 0.5
    ]);
    const indices = new Uint16Array([0, 1, 2, 1, 3, 2, 1, 4, 3]);
    bladeGeo.setIndex(new THREE.BufferAttribute(indices, 1));
    bladeGeo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
    bladeGeo.setAttribute('uv', new THREE.BufferAttribute(uvs, 2));

    this._material = new THREE.ShaderMaterial({
      vertexShader: this._vertexShader,
      fragmentShader: this._fragmentShader,
      uniforms: {
        time: { value: 0 },
        windSpeed: { value: windSpeed },
        windStrength: { value: windStrength },
        baseColor: { value: new THREE.Color(0x4caf50) },
        tipColor: { value: new THREE.Color(0x66bb6a) },
        colorVariation: { value: colorVariation }
      },
      transparent: false,
      side: THREE.DoubleSide
    });

    this._mesh = new InstancedMesh(bladeGeo, this._material, count);
    this._mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    this._mesh.frustumCulled = true;
    this._mesh.name = 'proceduralGrass';

    const dummy = new THREE.Object3D();
    for (let i = 0; i < count; i++) {
      const x = (this._noise.noise2D(i * 0.23, 0) * 0.5 + 0.5) * area - area / 2;
      const z = (this._noise.noise2D(0, i * 0.29) * 0.5 + 0.5) * area - area / 2;

      // Avoid center area
      if (x * x + z * z < 16) continue;

      const y = this._noise.noise2D(x * 0.15, z * 0.15) * 0.1;
      const scale = 0.7 + this._noise.noise2D(i * 0.17, i * 0.31) * 0.3 * 0.5 + 0.5;
      const phase = this._noise.noise2D(i * 0.09, i * 0.13) * Math.PI * 2;

      dummy.position.set(x, y, z);
      dummy.rotation.y = this._noise.noise2D(i * 0.11, i * 0.07) * Math.PI * 2;
      dummy.scale.setScalar(scale);
      dummy.updateMatrix();
      this._mesh.setMatrixAt(i, dummy.matrix);

      // Store phase in a custom attribute would be ideal, but we use material uniform for simplicity
    }

    this._mesh.instanceMatrix.needsUpdate = true;
    this._scene.add(this._mesh);
    return this._mesh;
  }

  update(elapsed: number, delta: number): void {
    if (this._material) {
      this._material.uniforms.time.value = elapsed;
      this._time = elapsed;
    }
  }

  dispose(): void {
    if (this._mesh) {
      this._scene.remove(this._mesh);
      this._mesh.geometry.dispose();
      this._mesh = undefined;
    }
    if (this._material) {
      this._material.dispose();
      this._material = undefined;
    }
  }
}