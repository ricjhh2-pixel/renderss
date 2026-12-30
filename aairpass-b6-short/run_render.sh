#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
BUILD_DIR="$ROOT_DIR/build"
OUT_DIR="$BUILD_DIR/output"
mkdir -p "$OUT_DIR" "$BUILD_DIR/frames"

LOG_FILE="$OUT_DIR/render.log"
exec > >(tee -a "$LOG_FILE") 2>&1

echo "=== [1/6] Installing system packages & Blender 4.2.5 LTS ==="
sudo apt-get update -y
sudo apt-get install -y ffmpeg fonts-dejavu-core libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libxkbcommon0 libsm6 xz-utils curl

if ! command -v blender >/dev/null 2>&1; then
  curl -fsSL https://download.blender.org/release/Blender4.2/blender-4.2.5-linux-x64.tar.xz -o /tmp/blender.tar.xz
  sudo mkdir -p /opt/blender
  sudo tar -xJf /tmp/blender.tar.xz -C /opt/blender --strip-components=1
  sudo ln -sf /opt/blender/blender /usr/local/bin/blender
fi
blender --version

echo "=== [2/6] Installing Python dependencies ==="
pip install --no-cache-dir numpy pillow edge-tts

echo "=== [3/6] Generating multi-voice Indonesian audio (Puck/Fenrir/Charon) & subtitles ==="
python3 "$ROOT_DIR/generate_audio.py"

echo "=== [4/6] Generating PBR textures (Albedo/Normal/Roughness/AO) & HDRI sky ==="
python3 "$ROOT_DIR/generate_textures.py"

echo "=== [5/6] Rendering 3D PBR animation frames via Blender ==="
export BLENDER_ENGINE="${BLENDER_ENGINE:-CYCLES}"
export BLENDER_SAMPLES="${BLENDER_SAMPLES:-12}"
export RENDER_FRAME_STEP="${RENDER_FRAME_STEP:-2}"
blender --background --python "$ROOT_DIR/build_scene.py"

echo "=== [6/6] Encoding final MP4 & contact sheet ==="
FPS_IN=$(python3 -c "print(30 / int('${RENDER_FRAME_STEP}'))")
ffmpeg -y -framerate "$FPS_IN" -pattern_type glob -i "$BUILD_DIR/frames/frame_*.png" \
  -i "$BUILD_DIR/master_audio.wav" \
  -vf "ass=$BUILD_DIR/subtitles.ass,format=yuv420p" \
  -c:v libx264 -preset medium -crf 18 \
  -c:a aac -b:a 192k -shortest \
  "$OUT_DIR/aairpass_b6_short.mp4"

ffmpeg -y -i "$OUT_DIR/aairpass_b6_short.mp4" \
  -vf "fps=0.2,scale=360:-1,tile=4x4" -frames:v 1 \
  "$OUT_DIR/contact_sheet.jpg"

cp -f "$BUILD_DIR/timeline.json" "$OUT_DIR/timeline.json"
cp -f "$BUILD_DIR/subtitles.ass" "$OUT_DIR/subtitles.ass"

echo "=== DONE! Output saved to $OUT_DIR ==="
ls -lh "$OUT_DIR"
