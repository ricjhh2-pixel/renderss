import os, time, base64, subprocess
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

SHARD = int(os.environ.get("SHARD", "0"))
TOTAL_SHARDS = int(os.environ.get("TOTAL_SHARDS", "4"))
FPS = int(os.environ.get("FPS", "24"))
DURATION = float(os.environ.get("DURATION", "60.0"))
WORK_DIR = os.path.abspath(os.path.dirname(__file__))

total_frames = int(round(DURATION * FPS))
per_shard = (total_frames + TOTAL_SHARDS - 1) // TOTAL_SHARDS
start_f = SHARD * per_shard
end_f = min(total_frames, start_f + per_shard)
print(f"[shard {SHARD}] Rendering frames {start_f}..{end_f-1} / {total_frames} @ {FPS}fps")

frames_dir = os.path.join(WORK_DIR, f"frames_{SHARD}")
os.makedirs(frames_dir, exist_ok=True)

opts = Options()
opts.add_argument("--headless=new")
opts.add_argument("--no-sandbox")
opts.add_argument("--disable-dev-shm-usage")
opts.add_argument("--use-gl=angle")
opts.add_argument("--use-angle=swiftshader")
opts.add_argument("--enable-unsafe-swiftshader")
opts.add_argument("--ignore-gpu-blocklist")
opts.add_argument("--allow-file-access-from-files")
opts.add_argument("--ignore-certificate-errors")
opts.add_argument("--window-size=760,1340")

driver = webdriver.Chrome(options=opts)
driver.set_script_timeout(120)
try:
    t0 = time.time()
    driver.get("file://" + os.path.join(WORK_DIR, "scene.html"))
    for _ in range(60):
        if driver.execute_script("return !!window.READY;"):
            break
        time.sleep(0.5)
    else:
        raise RuntimeError("scene.html failed to initialize")
    print(f"[shard {SHARD}] Scene ready in {time.time()-t0:.1f}s")

    driver.execute_script("window.renderFrame(0.0);")
    ts = time.time()
    for i in range(start_f, end_f):
        t = i / FPS
        du = driver.execute_script(
            f"window.renderFrame({t:.4f}); return document.getElementById('out').toDataURL('image/jpeg', 0.90);"
        )
        raw = base64.b64decode(du.split(",", 1)[1])
        with open(os.path.join(frames_dir, f"f_{i - start_f:05d}.jpg"), "wb") as f:
            f.write(raw)
        done = i - start_f + 1
        if done % 30 == 0 or i == end_f - 1:
            elapsed = time.time() - ts
            print(f"[shard {SHARD}] {done}/{end_f-start_f} ({done/(end_f-start_f)*100:.1f}%) | {done/max(0.01,elapsed):.2f} fps | {elapsed:.0f}s")
finally:
    driver.quit()

out_mp4 = os.path.join(WORK_DIR, f"shard_{SHARD}.mp4")
subprocess.run([
    "ffmpeg", "-y", "-framerate", str(FPS),
    "-i", os.path.join(frames_dir, "f_%05d.jpg"),
    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
    "-pix_fmt", "yuv420p", "-movflags", "+faststart", out_mp4,
], check=True)
print(f"[shard {SHARD}] Encoded {out_mp4} ({os.path.getsize(out_mp4)/1024:.1f} KB)")
