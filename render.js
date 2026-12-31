#!/usr/bin/env node
"use strict";
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");
const scenePath = process.argv[2];
const fps = Number(process.argv[3] || 30);
const width = Number(process.argv[4] || 720);
const height = Number(process.argv[5] || 1280);
const outDir = process.argv[6] || "frames";
if (!scenePath) { console.error("Usage: node render.js <scene.html> [fps] [width] [height] [outDir]"); process.exit(1); }
const resolvedScene = path.resolve(scenePath);
if (!fs.existsSync(resolvedScene)) { console.error(`Scene file not found: ${resolvedScene}`); process.exit(1); }
fs.mkdirSync(outDir, { recursive: true });
(async () => {
  const browser = await chromium.launch({
    headless: true,
    args: ["--no-sandbox","--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"],
  });
  const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
  page.on("console", (msg) => { const text = msg.text(); if (!/GPU stall due to ReadPixels/.test(text)) console.log("[page]", text); });
  page.on("pageerror", (err) => console.error("[pageerror]", err.message));
  const url = `file://${resolvedScene}?w=${width}&h=${height}&aa=0`;
  await page.goto(url, { waitUntil: "load" });
  await page.waitForFunction("window.ready === true", { timeout: 60000 });
  const totalSec = Number(await page.evaluate("window.TOTAL"));
  if (!Number.isFinite(totalSec) || totalSec <= 0) throw new Error(`Invalid window.TOTAL: ${totalSec}`);
  const totalFrames = Math.round(totalSec * fps);
  fs.writeFileSync("render_meta.json", JSON.stringify({ totalSec, fps, width, height, totalFrames }, null, 2));
  console.log(`TOTAL=${totalSec}s -> ${totalFrames} frames`);
  let prevKey = null, prevFile = null, rendered = 0, reused = 0;
  for (let i = 0; i < totalFrames; i++) {
    const file = path.join(outDir, `${String(i).padStart(5, "0")}.png`);
    const t = i / fps;
    if (fs.existsSync(file) && fs.statSync(file).size > 0) { prevFile = file; continue; }
    const key = await page.evaluate((sec) => (window.frameKey ? window.frameKey(sec) : null), t);
    if (key !== null && key === prevKey && prevFile && fs.existsSync(prevFile)) { fs.copyFileSync(prevFile, file); reused++; }
    else { await page.evaluate((sec) => window.renderAt(sec), t); await page.screenshot({ path: file + ".part", type: "png" }); fs.renameSync(file + ".part", file); rendered++; }
    prevKey = key; prevFile = file;
    if ((i + 1) % 50 === 0 || i + 1 === totalFrames) console.log(`Progress: ${i + 1}/${totalFrames} (rendered=${rendered}, reused=${reused})`);
  }
  await browser.close();
  console.log(`Done: ${totalFrames} frames (rendered=${rendered}, reused=${reused})`);
})().catch((err) => { console.error(err); process.exit(1); });
