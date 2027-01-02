// Core exports - three.js explainer pipeline
export * from './core/Engine';
export * from './core/SceneManager';
export * from './core/CameraController';
export * from './core/AnimationMixer';
export * from './core/AssetLoader';
export * from './core/Time';

// Effects
export * from './effects/PostProcessor';
export * from './effects/DOFPass';
export * from './effects/MotionBlurPass';
export * from './effects/ColorGradingPass';
export * from './effects/GoboLight';

// Shaders
export * from './shaders/PBRMaterial';
export * from './shaders/SSSMaterial';
export * from './shaders/FoliageWindMaterial';
export * from './shaders/ParticleMaterial';
export * from './shaders/GoboMaterial';

// Props & Environment
export * from './props/InstancedScatter';
export * from './props/ProceduralGrass';
export * from './props/ProceduralRocks';
export * from './props/TreeSystem';
export * from './props/BackgroundLife';

// Characters
export * from './characters/CharacterRig';
export * from './characters/WalkCycle';
export * from './characters/PedalAnimation';

// Camera & Cinematography
export * from './camera/ShotManager';
export * from './camera/CameraShake';
export * from './camera/RackFocus';

// Animation & Timing
export * from './animation/Timeline';
export * from './animation/WordSync';
export * from './animation/Easing';

// Utils
export * from './utils/MathUtils';
export * from './utils/GeometryUtils';
export * from './utils/NoiseUtils';