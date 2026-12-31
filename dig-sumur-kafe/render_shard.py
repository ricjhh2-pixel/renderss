import os, json, time, base64, subprocess
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

SHARD = int(os.environ.get("SHARD", "0"))
TOTAL_SHARDS = int(os.environ.get("TOTAL_SHARDS", "4"))
FPS = int(os.environ.get("FPS", "24"))
DURATION = float(os.environ.get("DURATION", "63.3"))
WORK_DIR = os.path.abspath(os.path.dirname(__file__))

html_path = os.path.join(WORK_DIR, "index.html")
if not os.path.exists(html_path):
    alt = os.path.join(WORK_DIR, "sumur-kafe-2-lantai.html")
    if os.path.exists(alt):
        html_path = alt
    else:
        raise FileNotFoundError("Missing dig-sumur-kafe/index.html (or sumur-kafe-2-lantai.html)")

# Patch a 720x1280 @ 24fps fast CPU SwiftShader copy so subtitles stay proportional
with open(html_path, "r", encoding="utf-8") as f:
    raw_html = f.read()
render_html = (
    raw_html
    .replace('<canvas id="out" width="1080" height="1920">', '<canvas id="out" width="720" height="1280">')
    .replace('const W = 1080, H = 1920, FPS = 60', f'const W = 720, H = 1280, FPS = {FPS}')
    .replace('samples: 4, type: THREE.HalfFloatType', 'samples: 0, type: THREE.HalfFloatType')
    .replace('sun.shadow.mapSize.set(4096, 4096)', 'sun.shadow.mapSize.set(1024, 1024)')
    .replace('composer.addPass(ao);', 'ao.enabled = false; composer.addPass(ao);')
    .replace('let fs = 104;', 'let fs = 69;')
    .replace('if (tw > 940) { fs *= 940 / tw;', 'if (tw > 626) { fs *= 626 / tw;')
    .replace('sp *= 940 / tw; tw = 940;', 'sp *= 626 / tw; tw = 626;')
    .replace('sp = 28', 'sp = 19')
)

people_json = os.path.join(WORK_DIR, "3d-people.json")
people_js = os.path.join(WORK_DIR, "people.js")
if os.path.exists(people_json):
    with open(people_json, "r", encoding="utf-8") as f:
        pdata = json.load(f)
    slim = {"builder": pdata["builder"]} if "builder" in pdata else pdata
    with open(people_js, "w", encoding="utf-8") as f:
        f.write("window.PEOPLE = " + json.dumps(slim) + ";")
    render_html = render_html.replace(
        '<script type="module">',
        '<script src="people.js"></script>\n<script type="module">',
        1,
    )
    print(f"[shard {SHARD}] Injected builder from 3d-people.json")

patched_html = os.path.join(WORK_DIR, f"_render_{SHARD}.html")
with open(patched_html, "w", encoding="utf-8") as f:
    f.write(render_html)

total_frames = int(round(DURATION * FPS))
per_shard = (total_frames + TOTAL_SHARDS - 1) // TOTAL_SHARDS
start_f = SHARD * per_shard
end_f = min(total_frames, start_f + per_shard)
print(f"[shard {SHARD}] Frames {start_f}..{end_f-1} / {total_frames} @ {FPS}fps")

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
opts.add_argument("--window-size=800,1400")

driver = webdriver.Chrome(options=opts)
driver.set_script_timeout(120)
try:
    t0 = time.time()
    driver.get("file://" + patched_html)
    for _ in range(90):
        if driver.execute_script("return !!window.ENGINE;"):
            break
        time.sleep(1)
    else:
        raise RuntimeError("window.ENGINE failed to initialize")
    print(f"[shard {SHARD}] Engine ready in {time.time()-t0:.1f}s")

    driver.execute_script("window.ENGINE.frame(0.5);")
    ts = time.time()
    for i in range(start_f, end_f):
        t = i / FPS
        du = driver.execute_script(
            f"window.ENGINE.frame({t:.4f}); return document.getElementById('out').toDataURL('image/jpeg', 0.90);"
        )
        raw = base64.b64decode(du.split(",", 1)[1])
        with open(os.path.join(frames_dir, f"f_{i - start_f:05d}.jpg"), "wb") as f:
            f.write(raw)
        done = i - start_f + 1
        if done % 25 == 0 or i == end_f - 1:
            elapsed = time.time() - ts
            print(f"[shard {SHARD}] {done}/{end_f-start_f} | {done/max(0.01,elapsed):.2f} fps | {elapsed:.0f}s")
finally:
    driver.quit()

out_mp4 = os.path.join(WORK_DIR, f"shard_{SHARD}.mp4")
subprocess.run([
    "ffmpeg", "-y", "-framerate", str(FPS),
    "-i", os.path.join(frames_dir, "f_%05d.jpg"),
    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
    "-pix_fmt", "yuv420p", "-movflags", "+faststart", out_mp4,
], check=True)
print(f"[shard {SHARD}] Done: {out_mp4} ({os.path.getsize(out_mp4)/1024:.1f} KB)")
