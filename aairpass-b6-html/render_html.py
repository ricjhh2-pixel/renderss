import json, math, os, pathlib, shutil, subprocess, sys
from playwright.sync_api import sync_playwright
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent
HTML_PATH = ROOT / "scene.html"
TIMELINE_PATH = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("aairpass-b6-short/build/timeline.json")
VOICE_PATH = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else pathlib.Path("aairpass-b6-short/build/master_audio.wav")
OUT_DIR = pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 else pathlib.Path("b6_html_out")
W = int(os.environ.get("RENDER_W", "540"))
H = int(os.environ.get("RENDER_H", "960"))
FPS = int(os.environ.get("RENDER_FPS", "30"))
OUT_DIR.mkdir(parents=True, exist_ok=True)
FRAMES_DIR = OUT_DIR / "frames"
FRAMES_DIR.mkdir(exist_ok=True)

def load_data():
    raw = json.loads(TIMELINE_PATH.read_text(encoding="utf-8"))
    segs = raw.get("timeline") or raw.get("segments") or (raw if isinstance(raw, list) else [])
    dur = float(raw.get("total_duration", segs[-1]["end"] if segs else 72.0)) if isinstance(raw, dict) else float(segs[-1]["end"])
    captions = []
    prev_end = 0.0
    for seg in segs:
        text = str(seg.get("text", "")).strip()
        if not text:
            continue
        st = max(float(seg.get("start", prev_end)), prev_end + 0.04)
        en = max(float(seg.get("end", st + 1.5)), st + 0.6)
        toks = text.split()
        chunks, cur = [], []
        for w in toks:
            if cur and len(" ".join(cur + [w])) > 18:
                chunks.append(" ".join(cur))
                cur = [w]
            else:
                cur.append(w)
        if cur:
            chunks.append(" ".join(cur))
        total_w = sum(len(c.split()) for c in chunks) or 1
        t = st
        for i, c in enumerate(chunks):
            frac = len(c.split()) / total_w
            ce = en if i == len(chunks) - 1 else min(en, t + (en - st) * frac)
            captions.append({"text": c, "start": round(t, 3), "end": round(ce - 0.03, 3)})
            t = ce
        prev_end = en
    return {"duration": dur, "segments": segs, "captions": captions}

def main():
    data = load_data()
    dur = data["duration"]
    total_frames = int(math.ceil(dur * FPS))
    print(f"[HTML-B6] Rendering {W}x{H} @ {FPS}fps, {dur:.2f}s ({total_frames} frames)")

    # Save QA timestamps (trick #8: test key moments first)
    qa_times = [2.0, dur * 0.20, dur * 0.40, dur * 0.53, dur * 0.68, dur * 0.88]
    qa_paths = []

    url = f"file://{HTML_PATH}?w={W}&h={H}"
    last_key = None
    last_png = None
    rendered = 0
    deduped = 0

    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        page.goto(url, wait_until="load")
        page.evaluate("(d) => { window.SCENE_DATA = d; window.renderAt(0); }", data)

        # Capture QA contact sheet frames first
        for qi, qt in enumerate(qa_times):
            page.evaluate(f"window.renderAt({qt:.3f})")
            qp = OUT_DIR / f"qa_{qi}.png"
            page.screenshot(path=str(qp))
            qa_paths.append(qp)

        # Render full frame sequence with frameKey dedup (trick #5)
        for i in range(total_frames):
            out_png = FRAMES_DIR / f"f_{i:05d}.png"
            if out_png.exists() and out_png.stat().st_size > 1000:
                last_png = out_png
                continue
            t = i / FPS
            key = page.evaluate(f"window.renderAt({t:.4f})")
            if key == last_key and last_png and last_png.exists():
                shutil.copyfile(last_png, out_png)
                deduped += 1
            else:
                page.screenshot(path=str(out_png))
                last_key = key
                last_png = out_png
                rendered += 1
            if (i + 1) % 300 == 0 or i + 1 == total_frames:
                print(f"[HTML-B6] {i+1}/{total_frames} (rendered={rendered}, deduped={deduped})")
        browser.close()

    # Build 3x2 QA contact sheet
    if qa_paths:
        imgs = [Image.open(qp).resize((270, 480)) for qp in qa_paths]
        sheet = Image.new("RGB", (270 * 3, 480 * 2), (15, 23, 42))
        for idx, im in enumerate(imgs[:6]):
            sheet.paste(im, ((idx % 3) * 270, (idx // 3) * 480))
        sheet.save(OUT_DIR / "qa_contact_sheet.png")
        print("[HTML-B6] Saved qa_contact_sheet.png")

    # Synthesize subtle pink-noise rain ambience via FFmpeg (trick #15) + mix with voice
    amb_wav = OUT_DIR / "ambience.wav"
    subprocess.run([
        "ffmpeg", "-y", "-f", "lavfi", "-i", f"anoisesrc=color=pink:amplitude=0.03:duration={dur:.2f}",
        "-af", "lowpass=f=1800,highpass=f=220", "-ar", "48000", "-ac", "2", str(amb_wav)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    mixed_wav = OUT_DIR / "mixed_audio.wav"
    subprocess.run([
        "ffmpeg", "-y", "-i", str(VOICE_PATH), "-i", str(amb_wav),
        "-filter_complex", "[0:a]volume=1.0[v];[1:a]volume=0.22[a];[v][a]amix=inputs=2:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[out]",
        "-map", "[out]", "-ar", "48000", "-ac", "2", str(mixed_wav)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Encode final MP4
    out_mp4 = OUT_DIR / "aairpass_b6_html.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-framerate", str(FPS), "-i", str(FRAMES_DIR / "f_%05d.png"),
        "-i", str(mixed_wav), "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
        str(out_mp4)
    ], check=True)

    # Mandatory self-check (trick #14): ffprobe, blackdetect, freezedetect
    qa_report = []
    probe = subprocess.run([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-count_packets", "-show_entries", "stream=width,height,r_frame_rate,nb_read_packets,duration",
        "-of", "json", str(out_mp4)
    ], capture_output=True, text=True)
    qa_report.append("=== FFPROBE ===\n" + probe.stdout)

    chk = subprocess.run([
        "ffmpeg", "-i", str(out_mp4),
        "-vf", "blackdetect=d=0.5:pix_th=0.05,freezedetect=n=-60dB:d=3.0",
        "-af", "ebur128=peak=true", "-f", "null", "-"
    ], capture_output=True, text=True)
    lines = [l for l in chk.stderr.splitlines() if any(k in l for k in ("black_start", "freeze_start", "I:", "LRA:", "Peak:"))]
    qa_report.append("=== DETECT & LOUDNESS ===\n" + "\n".join(lines[-20:]))

    report_text = "\n\n".join(qa_report)
    (OUT_DIR / "qa_report.txt").write_text(report_text, encoding="utf-8")
    print(report_text)
    print(f"[HTML-B6] DONE -> {out_mp4} ({out_mp4.stat().st_size / (1024*1024):.2f} MB)")

if __name__ == "__main__":
    main()
