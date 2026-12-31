# Deterministic HTML Animation Renderer (Playwright + FFmpeg)

Render animasi HTML/WebGL2 menjadi `out.mp4` lewat GitHub Actions.

## Kontrak `scene.html`
- `window.TOTAL` — durasi video dalam detik
- `window.ready` — diset `true` setelah siap
- `window.renderAt(t)` — gambar frame pada detik `t`
- *(opsional)* `window.frameKey(t)` — skip render ulang jika frame identik

## Cara pakai
1. Upload `scene.html` ke folder repo (mis. `preview-10s/scene.html`).
2. Buka tab **Actions** → **Render HTML Animation to MP4** → **Run workflow**.
3. Isi `scene`, `fps` (default `30`), `width` (`720`), `height` (`1280`), dan `audio` (opsional).
4. Setelah selesai, download artifact **`html-animation-mp4`** (`out.mp4`, `render_meta.json`, `blackdetect.log`).
