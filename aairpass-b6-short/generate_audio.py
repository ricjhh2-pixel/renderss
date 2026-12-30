import asyncio
import base64
import json
import os
import subprocess
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).parent
OUT_DIR = ROOT / "build"
AUDIO_DIR = OUT_DIR / "lines"
OUT_DIR.mkdir(parents=True, exist_ok=True)
AUDIO_DIR.mkdir(parents=True, exist_ok=True)


def gemini_tts(text: str, voice_name: str, out_wav: Path, api_key: str) -> bool:
    import urllib.request

    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        "gemini-2.5-flash-preview-tts:generateContent?key=" + api_key
    )
    payload = {
        "contents": [{"parts": [{"text": text}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {
                    "prebuiltVoiceConfig": {"voiceName": voice_name}
                }
            },
        },
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        b64 = data["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]
        pcm = base64.b64decode(b64)
        with wave.open(str(out_wav), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(24000)
            wf.writeframes(pcm)
        return out_wav.exists() and out_wav.stat().st_size > 1000
    except Exception as e:
        print(f"[WARN] Gemini TTS ({voice_name}) failed: {e}")
        return False


async def edge_tts_synth(text: str, voice: str, rate: str, pitch: str, out_mp3: Path):
    import edge_tts

    comm = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
    await comm.save(str(out_mp3))


def to_wav_48k(src: Path, dst: Path):
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(src),
            "-ac", "1", "-ar", "48000", "-sample_fmt", "s16",
            str(dst),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def synth_sfx(kind: str, sr: int = 48000) -> np.ndarray:
    dur = 0.45
    t = np.linspace(0, dur, int(sr * dur), endpoint=False)
    if kind == "whoosh_hit":
        noise = np.random.normal(0, 0.25, len(t))
        env = np.exp(-((t - 0.12) / 0.08) ** 2)
        boom = 0.45 * np.sin(2 * np.pi * (95 - 50 * t) * t) * np.exp(-t * 7)
        return (noise * env + boom) * 0.45
    if kind in ("cash_register", "plane_chime"):
        f1, f2 = (1200, 1800) if kind == "cash_register" else (660, 880)
        return 0.22 * (np.sin(2 * np.pi * f1 * t) + np.sin(2 * np.pi * f2 * t)) * np.exp(-t * 5.5)
    if kind in ("dramatic_boom", "outro_sting"):
        return 0.55 * np.sin(2 * np.pi * (68 - 25 * t) * t) * np.exp(-t * 4.0)
    if kind == "record_scratch":
        f = 900 * np.exp(-t * 6) + 120
        return 0.25 * np.sin(2 * np.pi * f * t) * np.exp(-t * 8)
    if kind == "stamp":
        noise = np.random.normal(0, 0.3, len(t))
        return noise * np.exp(-t * 28) * 0.6
    return 0.2 * np.sin(2 * np.pi * (520 + 280 * t) * t) * np.exp(-t * 10)


def wav_rms_envelope(path: Path, fps: int = 30) -> list[float]:
    with wave.open(str(path), "rb") as wf:
        sr = wf.getframerate()
        raw = wf.readframes(wf.getnframes())
    samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    step = max(1, sr // fps)
    rms = []
    for i in range(0, len(samples), step):
        chunk = samples[i : i + step]
        if len(chunk):
            rms.append(float(np.sqrt(np.mean(chunk * chunk))))
    peak = max(rms) if rms else 1.0
    return [round(min(1.0, v / (peak + 1e-6)), 3) for v in rms]


def fmt_ass_time(sec: float) -> str:
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def write_ass(timeline: list[dict], out_path: Path):
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Narrator,DejaVu Sans,58,&H00FFFFFF,&H0000FFFF,&H00121218,&H80000000,-1,0,0,0,100,100,0,0,1,5,2,2,70,70,220,1
Style: Bima,DejaVu Sans,60,&H0064FFFA,&H0000FFFF,&H00102028,&H80000000,-1,0,0,0,100,100,0,0,1,5,2,2,70,70,220,1
Style: Hendra,DejaVu Sans,60,&H0080BFFF,&H0000FFFF,&H00181228,&H80000000,-1,0,0,0,100,100,0,0,1,5,2,2,70,70,220,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    style_map = {"narrator": "Narrator", "bima": "Bima", "hendra": "Hendra"}
    lines = []
    for item in timeline:
        words = item["text"].split()
        if not words:
            continue
        dur = item["end"] - item["start"]
        chunk_size = 5
        chunks = [words[i : i + chunk_size] for i in range(0, len(words), chunk_size)]
        per = dur / len(chunks)
        for idx, ch in enumerate(chunks):
            st = item["start"] + idx * per
            en = min(item["end"], st + per + 0.05)
            txt = " ".join(ch)
            style = style_map.get(item["speaker"], "Narrator")
            lines.append(
                f"Dialogue: 0,{fmt_ass_time(st)},{fmt_ass_time(en)},{style},,0,0,0,,{{\\fscx92\\fscy92\\t(0,90,\\fscx100\\fscy100)}}{txt}"
            )
    out_path.write_text(header + "\n".join(lines) + "\n", encoding="utf-8")


def main():
    script = json.loads((ROOT / "script.json").read_text(encoding="utf-8"))
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    fps = script.get("fps", 30)
    sr = 48000
    pause_sec = 0.22

    used_engine = "gemini" if api_key else "edge-tts"
    print(f"[AUDIO] Using TTS engine: {used_engine}")

    timeline = []
    master_parts = []
    cursor = 0.0

    for entry in script["lines"]:
        idx = entry["id"]
        sp = entry["speaker"]
        cfg = script["voices"][sp]
        raw_wav = AUDIO_DIR / f"line_{idx:02d}_raw.wav"
        wav48 = AUDIO_DIR / f"line_{idx:02d}.wav"

        ok = False
        if api_key:
            ok = gemini_tts(entry["text"], cfg["gemini_voice"], raw_wav, api_key)
        if not ok:
            tmp_mp3 = AUDIO_DIR / f"line_{idx:02d}.mp3"
            asyncio.run(edge_tts_synth(entry["text"], cfg["edge_voice"], cfg["edge_rate"], cfg["edge_pitch"], tmp_mp3))
            to_wav_48k(tmp_mp3, wav48)
        else:
            to_wav_48k(raw_wav, wav48)

        with wave.open(str(wav48), "rb") as wf:
            pcm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        dur = len(pcm) / sr
        env = wav_rms_envelope(wav48, fps=fps)

        sfx_wave = synth_sfx(entry.get("sfx", "pop"), sr=sr)
        sfx_buf = np.zeros_like(pcm)
        n = min(len(sfx_buf), len(sfx_wave))
        sfx_buf[:n] = sfx_wave[:n] * 0.45

        mixed = np.clip(pcm + sfx_buf, -0.98, 0.98)
        gap = np.zeros(int(sr * pause_sec), dtype=np.float32)
        master_parts.extend([mixed, gap])

        timeline.append(
            {
                **entry,
                "start": round(cursor, 3),
                "end": round(cursor + dur, 3),
                "duration": round(dur, 3),
                "rms_envelope": env,
            }
        )
        cursor += dur + pause_sec

    full_audio = np.concatenate(master_parts) if master_parts else np.zeros(sr, dtype=np.float32)
    raw_master = OUT_DIR / "master_raw.wav"
    with wave.open(str(raw_master), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes((np.clip(full_audio, -1.0, 1.0) * 32767.0).astype(np.int16).tobytes())

    final_master = OUT_DIR / "master_audio.wav"
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(raw_master),
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
            "-ar", "48000", "-ac", "2",
            str(final_master),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    total_dur = round(len(full_audio) / sr, 3)
    meta = {
        "title": script["title"],
        "fps": fps,
        "resolution": script["resolution"],
        "total_duration": total_dur,
        "total_frames": int(round(total_dur * fps)),
        "tts_engine": used_engine,
        "timeline": timeline,
    }
    (OUT_DIR / "timeline.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    write_ass(timeline, OUT_DIR / "subtitles.ass")
    print(f"[AUDIO] Done! Total duration: {total_dur:.2f}s ({meta['total_frames']} frames)")


if __name__ == "__main__":
    main()
