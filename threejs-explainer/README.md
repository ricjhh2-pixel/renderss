# Three.js Explainer Video Pipeline

Pipeline render video 3D explainer vertikal (9:16) menggunakan **three.js + headless Chrome** di GitHub Actions.

## Fitur Visual (Target Parity dengan Blender EEVEE)

| Kategori | Efek | Implementasi |
|---|---|---|
| **Material & Cahaya** | PBR, SSS, Specular, Fresnel/Rim, Normal/Bump | Custom shader (`PBRMaterial`, `SSSMaterial`) |
| **Kamera** | Rack Focus, Camera Shake, Parallax, DoF/Bokeh, Motion Blur | `ShotManager`, `CameraController`, `BokehDepthOfFieldPass`, `MotionBlurPass` |
| **Post-Processing** | Color Grading (ACES), Bloom, SMAA | `ColorGradingPass`, `BloomPass`, `SMAAPass` |
| **Lingkungan** | Instanced Scattering (rumput/batu), 3-Layer Depth, Background Life (burung/awan/kupu), Procedural Props, Dynamic Shadows (Gobo), Wind Sway | `InstancedScatter`, `ProceduralGrass`, `TreeSystem`, `BackgroundLife`, Gobo texture pada DirectionalLight |
| **Vegetasi** | Wind Sway (vertex shader), Micro-variation, Leaf Clusters, Overhead Framing | `ProceduralGrass` (simplex noise wind), `TreeSystem` |
| **Karakter** | Rig sederhana, Walk/Pedal Cycle, Anticipation & Follow-Through, Squash & Stretch | `CharacterRig` + `Easing` utilities |

## Struktur Project

```
threejs-explainer/
├── src/
│   ├── core/           # Engine, SceneManager, CameraController, Time, AssetLoader
│   ├── effects/        # PostProcessor, DOFPass, MotionBlurPass, ColorGradingPass
│   ├── props/          # InstancedScatter, ProceduralGrass, TreeSystem, BackgroundLife
│   ├── characters/     # CharacterRig
│   ├── camera/         # ShotManager
│   ├── animation/      # Timeline, WordSync, Easing
│   ├── shaders/        # PBRMaterial, SSSMaterial, FoliageWindMaterial, ParticleMaterial
│   ├── utils/          # MathUtils, GeometryUtils, NoiseUtils
│   └── main.ts         # Entry point (browser)
├── scripts/
│   └── render-headless.ts  # Headless render via Puppeteer
├── public/             # Static assets
├── dist/               # Build output (Vite)
├── frames/             # Rendered frames (headless)
├── output/             # Final MP4
├── .github/workflows/  # CI/CD
├── package.json
├── tsconfig.json
├── vite.config.ts
└── index.html
```

## Quick Start (Local Dev)

```bash
cd threejs-explainer
npm install
npm run dev          # http://localhost:3000
npm run build        # Output ke dist/
```

## Render di GitHub Actions

```bash
# Trigger manual via GitHub UI atau:
gh workflow run render.yml -f project=threejs-explainer -f mode=preview -f shards=8
```

### Mode
- **preview**: 360×640, 8 samples, DoF off, ±15 menit (8 shard paralel)
- **hd**: 720×1280, 20 samples, DoF on, ±25 menit (8 shard paralel)

### Shard Paralel
- Default 8 shard (bisa diubah input `shards` max 12)
- Tiap shard render subset frame → digabung di job `finish` → ffmpeg → MP4

## Output
- Frames: `frames/frame_XXXXXX.png`
- Video: `output/video_{mode}_{ver}.mp4`
- Branch `renders`: `runs/run{N}_{mode}/`

## Teknologi Kunci

| Lib | Fungsi |
|---|---|
| `three@0.160` | Core 3D |
| `postprocessing@6.35` | EffectComposer, SMAA, Bloom |
| `three-mesh-bvh` | Raycast/frustum culling instanced |
| `three-custom-shader-material` | Custom material tanpa onBeforeCompile hack |
| `maath` | Easing, spring, interpolation |
| `simplex-noise` | Procedural noise (wind, scatter, terrain) |
| `gsap` | Timeline animation (opsional) |
| `puppeteer` | Headless Chrome render |

## Custom Shader (Contoh)

```typescript
// Foliage wind vertex shader (di ProceduralGrass)
float windPhase = instancePosition.x * 0.1 + instancePosition.z * 0.15 + time * windSpeed + instancePhase;
float wind = snoise(vec3(windPhase, 0.0, 0.0)) * windStrength * windInfluence;
worldPos.x += wind;
worldPos.z += windSide;
```

## Catatan Penting

1. **Render di GitHub Actions (CPU)** → Chrome pakai SwiftShader (software GL), bukan GPU. Kecepatan ≈ Blender llvmpipe.
2. **SSS/Normal Map/DoF** butuh custom shader + depth texture → sudah disiapkan di `PostProcessor`.
3. **InstancedMesh** untuk ribuan rumput/batu → frustum culling otomatis via `three-mesh-bvh`.
4. **Word-sync** dari `vo_words.json` → `WordSync` + `Timeline` → trigger kamera/effect per kata.
5. **Loop mulus** → frame terakhir = frame pertama (kamera, posisi karakter, tandon air).

## Roadmap
- [ ] SSSMaterial lengkap (subsurface scattering via depth-based approximation)
- [ ] PBRMaterial dengan normal/roughness/metalness map
- [ ] Particle system GPU (compute shader via WebGL2)
- [ ] Audio mix di headless (ffmpeg concat)
- [ ] Contact sheet generator