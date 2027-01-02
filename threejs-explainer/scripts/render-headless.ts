#!/usr/bin/env node
/**
 * Headless render script for three.js explainer
 * Runs in GitHub Actions with headless Chrome
 * Outputs PNG frames to /tmp/frames/
 */

import puppeteer from 'puppeteer';
import { promises as fs } from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const PROJECT_ROOT = path.resolve(__dirname, '..');
const DIST_DIR = path.join(PROJECT_ROOT, 'dist');
const OUTPUT_DIR = path.join(PROJECT_ROOT, 'frames');
const FRAME_COUNT = 3177; // 106 seconds * 30fps
const WIDTH = 720;
const HEIGHT = 1280;
const FPS = 30;

interface RenderConfig {
  frameCount: number;
  width: number;
  height: number;
  fps: number;
  outputDir: string;
  shard?: number;
  totalShards?: number;
}

async function renderFrames(config: RenderConfig): Promise<void> {
  const { frameCount, width, height, fps, outputDir, shard = 0, totalShards = 1 } = config;

  await fs.mkdir(outputDir, { recursive: true });

  const browser = await puppeteer.launch({
    headless: 'new',
    args: [
      '--no-sandbox',
      '--disable-setuid-sandbox',
      '--disable-dev-shm-usage',
      '--disable-gpu',
      '--use-gl=swiftshader',
      '--enable-unsafe-swiftshader',
      '--single-process',
      '--no-zygote',
      `--window-size=${width},${height}`
    ]
  });

  const page = await browser.newPage();
  await page.setViewport({ width, height, deviceScaleFactor: 1, isMobile: false });
  await page.goto(`file://${DIST_DIR}/index.html`, { waitUntil: 'networkidle0' });

  // Wait for engine to initialize
  await page.waitForFunction(() => window.__engine !== undefined, { timeout: 60000 });

  // Stop auto-rotate for consistent frames
  await page.evaluate(() => {
    if (window.__engine?.cameraController) {
      window.__engine.cameraController.controls.autoRotate = false;
    }
  });

  const startFrame = Math.floor((frameCount * shard) / totalShards);
  const endFrame = Math.floor((frameCount * (shard + 1)) / totalShards);

  console.log(`Rendering frames ${startFrame} to ${endFrame - 1} (shard ${shard + 1}/${totalShards})`);

  const frameTime = 1000 / fps;

  for (let frame = startFrame; frame < endFrame; frame++) {
    const time = frame / fps;

    // Seek to specific time
    await page.evaluate((t) => {
      if (window.__engine) {
        window.__engine.time.elapsed = t;
        window.__engine.timeline.update(t);
        window.__engine.shotManager.update(t);
        window.__engine.sceneManager.update(t, 1 / 30);
        window.__engine.animationMixer.update(1 / 30);
        window.__engine.cameraController.update(1 / 30);
      }
    }, time);

    // Wait for render
    await new Promise(resolve => setTimeout(resolve, frameTime));

    // Capture frame
    const buffer = await page.screenshot({
      type: 'png',
      clip: { x: 0, y: 0, width, height }
    });

    const framePath = path.join(outputDir, `frame_${frame.toString().padStart(6, '0')}.png`);
    await fs.writeFile(framePath, buffer);

    if (frame % 100 === 0) {
      console.log(`  Frame ${frame}/${endFrame - 1} (${Math.round((frame - startFrame) / (endFrame - startFrame) * 100)}%)`);
    }
  }

  await browser.close();
  console.log(`Shard ${shard + 1} complete: ${endFrame - startFrame} frames`);
}

const args = process.argv.slice(2);
const shard = parseInt(args.find(a => a.startsWith('--shard='))?.split('=')[1] || '0', 10);
const totalShards = parseInt(args.find(a => a.startsWith('--shards='))?.split('=')[1] || '1', 10);

const config: RenderConfig = {
  frameCount: FRAME_COUNT,
  width: WIDTH,
  height: HEIGHT,
  fps: FPS,
  outputDir: OUTPUT_DIR,
  shard,
  totalShards
};

console.log(`Starting render: ${WIDTH}x${HEIGHT} @ ${FPS}fps, ${FRAME_COUNT} frames`);
console.log(`Shard: ${shard + 1}/${totalShards}`);

try {
  await renderFrames(config);
  console.log('Render complete!');
} catch (error) {
  console.error('Render failed:', error);
  process.exit(1);
}