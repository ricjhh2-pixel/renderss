import base64
import json
import os
import subprocess
import sys
import time
import wave
from pathlib import Path
from playwright.sync_api import sync_playwright

SHARD = int(os.environ.get("SHARD", "0"))
TOTAL_SHARDS = int(os.environ.get("TOTAL_SHARDS", "4"))
W = 720
H = 1280
FPS = 30

ROOT = Path(".").resolve()
WORK = ROOT / "dig-sumur-kafe"
OUT_MP4 = ROOT / f"shard_{SHARD}.mp4"

# 1. Reconstruct full sumur-kafe-2-lantai.html from p1..p4.txt
html = "".join((WORK / f"p{i}.txt").read_text(encoding="utf-8") for i in range(1, 5))
html = html.replace('<canvas id="out" width="1080" height="1920"></canvas>',
                    f'<canvas id="out" width="{W}" height="{H}"></canvas>')
html = html.replace("const W = 1080, H = 1920, FPS = 60",
                    f"const W = {W}, H = {H}, FPS = {FPS}")

# 2. Extract slim builder-only people.js from repo root 3d-people.json
people_path = ROOT / "3d-people.json"
if not people_path.exists():
    raise FileNotFoundError("Missing 3d-people.json at repo root")
pdata = json.loads(people_path.read_text(encoding="utf-8"))
(WORK / "people_builder.js").write_text(
    "window.PEOPLE = " + json.dumps({"builder": pdata["builder"]}) + ";\n",
    encoding="utf-8",
)
html = html.replace('<script type="module">', '<script src="people_builder.js"></script>\n<script type="module">', 1)

render_html = WORK / "render_720p_gtao.html"
render_html.write_text(html, encoding="utf-8")

# 3. Measure exact audio duration from narasi_sumur_kafe_2_lantai_puck.wav
wav_path = ROOT / "narasi_sumur_kafe_2_lantai_puck.wav"
if not wav_path.exists():
    raise FileNotFoundError("Missing narasi_sumur_kafe_2_lantai_puck.wav at repo root")
with wave.open(str(wav_path), "rb") as wf:
    audio_dur = wf.getnframes() / float(wf.getframerate())
total_dur = max(63.3, audio_dur + 0.4)
total_frames = int(round(total_dur * FPS))

chunk = (total_frames + TOTAL_SHARDS - 1) // TOTAL_SHARDS
f_start = SHARD * chunk
f_end = min(total_frames, (SHARD + 1) * chunk)
print(f"[shard {SHARD}/{TOTAL_SHARDS}] audio={audio_dur:.2f}s total={total_dur:.2f}s frames={f_start}..{f_end - 1} ({f_end - f_start} frames)", flush=True)

wav_b64 = base64.b64encode(wav_path.read_bytes()).decode("ascii")

# 4. Serve directory over local HTTP via Python thread (avoid file:// CORS/module quirks)
import functools, http.server, threading
handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(WORK))
class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WORK), **kwargs)
    def log_message(self, format, *args):
        pass
server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), QuietHandler)
port = server.server_address[1]
threading.Thread(target=server.serve_forever, daemon=True).start()

# 5. Launch headless Chromium + SwiftShader and pipe raw JPEG frames to FFmpeg
ffmpeg_cmd = [
    "ffmpeg", "-y",
    "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(FPS), "-i", "-",
    "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
    str(OUT_MP4),
]
ff = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE)

with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=True,
        args=[
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--disable-gpu-sandbox",
            "--enable-unsafe-swiftshader",
            "--use-gl=angle",
            "--use-angle=swiftshader-webgl",
            "--ignore-certificate-errors",
        ],
    )
    page = browser.new_page(viewport={"width": 900, "height": 1400})
    page.on("pageerror", lambda err: print("PAGEERROR:", err, flush=True))
    t0 = time.time()
    page.goto(f"http://127.0.0.1:{port}/render_720p_gtao.html", wait_until="domcontentloaded", timeout=120000)
    page.wait_for_function("() => !!window.ENGINE", timeout=180000)
    print(f"[shard {SHARD}] ENGINE ready in {time.time() - t0:.1f}s", flush=True)

    # Inject real Puck WAV so silence boundaries sync subtitles perfectly
    page.evaluate("""async (b64) => {
        const bin = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
        await window.ENGINE.setVoice(bin.buffer);
    }""", wav_b64)
    page.wait_for_timeout(500)

    rt0 = time.time()
    for idx in range(f_start, f_end):
        ts = idx / float(FPS)
        data_url = page.evaluate("""(t) => {
            window.ENGINE.frame(t);
            return document.getElementById('out').toDataURL('image/jpeg', 0.92);
        }""", ts)
        ff.stdin.write(base64.b64decode(data_url.split(",", 1)[1]))
        done = idx - f_start + 1
        if done % 25 == 0 or idx == f_end - 1:
            elapsed = time.time() - rt0
            avg = elapsed / done
            eta = avg * (f_end - f_start - done)
            print(f"[shard {SHARD}] {done}/{f_end - f_start} ({done/(f_end - f_start)*100:.1f}%) avg={avg:.2f}s/f eta={eta/60:.1f}m", flush=True)

    browser.close()

ff.stdin.close()
ff.wait()
server.shutdown()
if ff.returncode != 0:
    sys.exit(ff.returncode)
print(f"[shard {SHARD}] DONE -> {OUT_MP4} ({OUT_MP4.stat().st_size} bytes)", flush=True)
