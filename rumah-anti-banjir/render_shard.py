import base64, http.server, math, os, socketserver, subprocess, sys, threading, time
from playwright.sync_api import sync_playwright

SHARD = int(os.environ.get("SHARD", "0"))
TOTAL_SHARDS = int(os.environ.get("TOTAL_SHARDS", "4"))
FPS = int(os.environ.get("FPS", "30"))
DIR = os.path.abspath("rumah-anti-banjir")
WAV = os.path.join(DIR, "narasi_charon.wav")
OUT_MP4 = os.path.abspath(f"shard-{SHARD}.mp4")

# Reconstruct index.html from p1..p4.txt chunks
with open(os.path.join(DIR, "index.html"), "w", encoding="utf-8") as fout:
    for i in range(1, 5):
        with open(os.path.join(DIR, f"p{i}.txt"), "r", encoding="utf-8") as fin:
            fout.write(fin.read())

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw): super().__init__(*a, directory=DIR, **kw)
    def log_message(self, *a): pass

httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
port = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()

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
            "--ignore-gpu-blocklist",
        ],
    )
    page = browser.new_page(viewport={"width": 720, "height": 1280}, device_scale_factor=1)
    page.on("pageerror", lambda err: print("PAGEERROR:", err, flush=True))
    page.goto(f"http://127.0.0.1:{port}/index.html", wait_until="domcontentloaded", timeout=60000)
    page.wait_for_function("() => !!window.ENGINE", timeout=120000)

    if os.path.exists(WAV):
        with open(WAV, "rb") as fw:
            b64 = base64.b64encode(fw.read()).decode("ascii")
        js = "async (b64) => { const bin = atob(b64); const buf = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) buf[i] = bin.charCodeAt(i); await window.ENGINE.setVoice(buf.buffer); }"
        page.evaluate(js, b64)

    info = page.evaluate("() => window.ENGINE.times()")
    total_dur = float(info["total"])
    total_frames = int(math.ceil(total_dur * FPS))
    per = math.ceil(total_frames / TOTAL_SHARDS)
    f_start = SHARD * per
    f_end = min(total_frames, f_start + per)
    print(f"Shard {SHARD}/{TOTAL_SHARDS}: frames {f_start}..{f_end-1} / {total_frames} ({total_dur:.2f}s @ {FPS}fps)", flush=True)

    ff = subprocess.Popen([
        "ffmpeg", "-y", "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", OUT_MP4
    ], stdin=subprocess.PIPE)

    t0 = time.time()
    for i in range(f_start, f_end):
        ts = i / FPS
        data_url = page.evaluate("(ts) => { window.ENGINE.frame(ts); return document.getElementById('out').toDataURL('image/jpeg', 0.92); }", ts)
        ff.stdin.write(base64.b64decode(data_url.split(",", 1)[1]))
        if (i - f_start) % 30 == 0 or i == f_end - 1:
            done = i - f_start + 1
            print(f"  shard {SHARD}: frame {done}/{f_end-f_start} ({done/(time.time()-t0):.2f} fps)", flush=True)

    ff.stdin.close()
    rc = ff.wait()
    browser.close()
    httpd.shutdown()
    if rc != 0:
        sys.exit(rc)
print(f"DONE {OUT_MP4} ({os.path.getsize(OUT_MP4)} B)", flush=True)
