import base64, json, os, sys, urllib.request, wave

KEY = os.environ.get("GEMINI_API_KEY", "").strip()
if not KEY:
    print("ERROR: GEMINI_API_KEY secret missing", file=sys.stderr)
    sys.exit(1)

SCRIPT = (
    "Kalau kamu capek tiap tahun rumahnya kebanjiran, tinggal tumpuk karung pasir di depan pintu. "
    "Tapi airnya tetep masuk lewat belakang dan rembes pelan-pelan dari sela lantai. "
    "Jadi kamu ninggiin tembok pager dan ngecor lantai naik satu meter. "
    "Eh, pas hujan deras dateng semalaman, banjirnya naik satu setengah meter. Rumahmu tetep berubah jadi akuarium. "
    "Ternyata, kalau kamu nggak bisa ngelawan air, kamu tinggal ikut ngapung aja di atasnya. "
    "Jadi kamu gali tanah di bawah rumah, terus taruh pelampung beton berisi busa raksasa kayak lambung kapal. "
    "Pas banjir dateng, beneran! Rumahmu naik perlahan ngapung di atas air. "
    "Tapi baru lima menit, rumahmu malah hanyut kebawa arus dan parkir manis di depan rumah tetangga. "
    "Jadi kamu tanem empat tiang baja gede di setiap sudut tanahmu, terus sambungin ke kerangka rumah pakai cincin geser. "
    "Sekarang rumahmu cuma bisa naik dan turun lurus, nggak bisa kabur ke mana-mana. "
    "Eh, masalah baru muncul. Pas rumah naik dua meter, pipa air, saluran buangan, sama kabel listriknya ketarik kenceng sampai putus. "
    "Jadi semua sambungan di bawah rumah kamu ganti pakai selang dan kabel fleksibel yang bisa melar kayak per. "
    "Tapi pas listrik komplek dipadamkan biar nggak korslet, rumahmu ikut gelap gulita dan nggak bisa nyeduh kopi. "
    "Jadi kamu pasang panel surya dan baterai cadangan di atap, supaya lampu sama kulkas tetap nyala sendiri. "
    "Lalu pas banjir surut, rumahmu malah mendarat miring gara-gara lumpur di bawahnya nggak rata. "
    "Jadi kamu bikin landasan beton rata dengan bantalan karet di dasarnya, supaya setiap kali air surut rumahmu duduk presisi di tempat semula. "
    "Terakhir, kamu pasang tangga lipat berengsel yang ikut menyesuaikan tinggi air. "
    "Pas musim hujan dateng lagi, jalanan komplek tenggelam sampai sepinggang dan tetangga panik naik ke atap. "
    "Sementara rumahmu? Tetep kering, terang, dan ngapung tenang di atas banjir. "
    "Selamat, kamu udah bikin rumah amfibi anti banjir. Habis ini, mau kita bongkar apa?"
)

url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent?key={KEY}"
payload = {
    "contents": [{"parts": [{"text": f"Baca dalam bahasa Indonesia dengan nada narator pria hangat, kalem, santai, artikulasi jelas, sedikit ekspresif di bagian punchline: {SCRIPT}"}]}],
    "generationConfig": {
        "responseModalities": ["AUDIO"],
        "speechConfig": {
            "voiceConfig": {
                "prebuiltVoiceConfig": {"voiceName": "Charon"}
            }
        }
    }
}
req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"})
with urllib.request.urlopen(req, timeout=180) as resp:
    data = json.loads(resp.read().decode("utf-8"))

part = data["candidates"][0]["content"]["parts"][0]["inlineData"]
pcm = base64.b64decode(part["data"])
out_wav = os.path.abspath("rumah-anti-banjir/narasi_charon.wav")
os.makedirs(os.path.dirname(out_wav), exist_ok=True)
with wave.open(out_wav, "wb") as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(24000)
    wf.writeframes(pcm)
print(f"GENERATED {out_wav}: {len(pcm)/48000:.2f}s ({len(pcm)} B PCM)")
