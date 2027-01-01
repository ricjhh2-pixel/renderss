"""Bikin suara narasi pakai Gemini TTS dari script_vo.txt -> audio/vo_raw.wav (24 kHz mono PCM).
usage: python3 audio/gen_voice.py <project_dir>
env: GEMINI_API_KEY (wajib), GEMINI_TTS_MODEL (default gemini-2.5-flash-preview-tts), GEMINI_TTS_VOICE (default Charon)
"""
import base64, json, os, sys, time, urllib.error, urllib.request, wave

P = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
KEY = os.environ.get('GEMINI_API_KEY', '').strip()
if not KEY:
    sys.exit('ERROR: GEMINI_API_KEY kosong (secret belum diset?)')
MODEL = os.environ.get('GEMINI_TTS_MODEL', 'gemini-2.5-flash-preview-tts').strip()
VOICE = os.environ.get('GEMINI_TTS_VOICE', 'Charon').strip()
A = os.path.join(P, 'audio')
os.makedirs(A, exist_ok=True)

script = open(os.path.join(P, 'script_vo.txt'), encoding='utf-8').read().strip()
prompt = (
    "Baca teks berikut dalam bahasa Indonesia. Gaya: narator pria santai, hangat, jelas, tempo sedang, "
    "sedikit penasaran di bagian pembuka dan bersemangat di bagian akhir. "
    "Ucapkan istilah bahasa Inggris seperti BICYCLE-POWERED PUMP, CHECK VALVE, SUCTION LIFT, dan GRAVITY FEED "
    "dengan pelafalan bahasa Inggris yang jelas. Baca persis seperti teks, jangan menambah atau mengurangi kata.\n\n"
    + script
)

url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={KEY}"
payload = {
    "contents": [{"parts": [{"text": prompt}]}],
    "generationConfig": {
        "responseModalities": ["AUDIO"],
        "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}},
    },
}

data = None
for attempt in range(1, 4):
    try:
        req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req, timeout=300) as resp:
            data = json.loads(resp.read().decode('utf-8'))
        break
    except Exception as e:
        body = ''
        try:
            body = e.read().decode('utf-8', 'replace')[:400]
        except Exception:
            pass
        print(f'percobaan {attempt} gagal: {e} {body}', flush=True)
        if attempt == 3:
            raise
        time.sleep(4 * attempt)

cand = (data.get('candidates') or [{}])[0]
parts = ((cand.get('content') or {}).get('parts') or [])
blob, mime = None, ''
for part in parts:
    inline = part.get('inlineData') or part.get('inline_data')
    if inline and inline.get('data'):
        blob = inline['data']
        mime = inline.get('mimeType') or inline.get('mime_type') or ''
        break
if not blob:
    sys.exit('ERROR: respons Gemini TTS tidak berisi audio: ' + json.dumps(data)[:500])

pcm = base64.b64decode(blob)
out = os.path.join(A, 'vo_raw.wav')
with wave.open(out, 'wb') as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(24000)
    wf.writeframes(pcm)
print(f'OK {out}: {len(pcm) / 48000:.2f} dtk ({len(pcm)} byte PCM, {mime})')
