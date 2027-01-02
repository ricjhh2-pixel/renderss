import { Engine, EngineConfig } from './core/Engine';
import { Time } from './core/Time';

// UI elements
const statusEl = document.getElementById('status') as HTMLDivElement;
const titleEl = document.getElementById('title') as HTMLDivElement;

async function main(): Promise<void> {
  const config: Partial<EngineConfig> = {
    width: window.innerWidth,
    height: window.innerHeight,
    pixelRatio: Math.min(window.devicePixelRatio, 2),
    enablePostProcessing: true,
    enableShadows: true,
    shadowMapSize: 2048,
    toneMapping: THREE.ACESFilmicToneMapping,
    toneMappingExposure: 1.1
  };

  const engine = new Engine(config);

  try {
    statusEl.textContent = '⏳ Memuat aset & membangun dunia…';
    await engine.initialize();
    engine.start();

    statusEl.textContent = '🚴 Mengayuh… air naik ke tandon  0%';

    // Auto-hide title after 10s
    setTimeout(() => titleEl.style.opacity = '0', 10000);

    // Update status text based on timeline
    const updateStatus = () => {
      const t = engine.time.elapsed;
      if (t < 26) {
        const pct = Math.round((t / 26) * 100);
        statusEl.textContent = `🚴 Mengayuh… air naik ke tandon  ${pct}%`;
      } else if (t < 38) {
        statusEl.textContent = '💧 GRAVITY FEED! Menyiram bedengan…';
      } else {
        statusEl.textContent = '🌱 Kebun siraman @KebunPakDani hidup kembali!';
        statusEl.classList.add('done');
      }
    };

    // Run status update loop
    const statusInterval = setInterval(updateStatus, 500);

    // Handle resize
    window.addEventListener('resize', () => {
      engine.resize(window.innerWidth, window.innerHeight);
    });

    // Prevent context menu on long press (mobile)
    document.addEventListener('contextmenu', e => e.preventDefault());

  } catch (error) {
    console.error('Engine initialization failed:', error);
    statusEl.textContent = '❌ Error: ' + (error as Error).message;
    statusEl.style.background = 'rgba(200, 50, 50, 0.8)';
  }
}

// Expose engine globally for debugging
declare global {
  interface Window { __engine?: Engine; }
}

main().then(() => {
  // Engine is running
});

// Export for module usage
export { Engine };