"""Ubah transkrip Whisper (audio/raw_words.json) + script_marked.txt menjadi audio/vo_words.json
(kata persis seperti naskah, waktu asli dari audio) dan potong + normalisasi audio/vo_raw.wav -> audio/vo.wav.
Kalau raw_words.json tidak ada / rusak, timing diestimasi proporsional dari durasi audio.
usage: python3 audio/make_words.py <project_dir>
"""
import difflib, json, os, re, subprocess, sys, wave

P = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
A = os.path.join(P, 'audio')
RAW = os.path.join(A, 'vo_raw.wav')
OUT = os.path.join(A, 'vo.wav')
WJ = os.path.join(A, 'raw_words.json')
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())

S = []
for line in open(os.path.join(P, 'script_marked.txt'), encoding='utf-8'):
    m = re.match(r'\[(\w+)\]\s*(.*)', line.strip())
    if m and m.group(2).strip():
        for w in m.group(2).split():
            S.append((w, m.group(1)))
n = len(S)
if not n:
    sys.exit('script_marked.txt kosong / tidak ada marker')

with wave.open(RAW, 'rb') as wf:
    AUD = wf.getnframes() / float(wf.getframerate())
print(f'audio mentah: {AUD:.2f} dtk, naskah: {n} kata')

W = []
if os.path.exists(WJ):
    try:
        W = [x for x in json.load(open(WJ, encoding='utf-8')) if norm(x.get('w', '')) and x.get('e', 0) > x.get('s', 0)]
    except Exception as e:
        print('raw_words.json rusak:', e)
        W = []
if W:
    print('transkrip whisper:', len(W), 'kata')

st = [None] * n
en = [None] * n
if W:
    a = [norm(x['w']) for x in W]
    b = [norm(w) for w, _ in S]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal':
            for k in range(i2 - i1):
                if j1 + k < n:
                    st[j1 + k] = float(W[i1 + k]['s'])
                    en[j1 + k] = float(W[i1 + k]['e'])
        elif op == 'replace' and (j2 - j1) > 0 and (i2 - i1) > 0:
            ws, we = float(W[i1]['s']), float(W[i2 - 1]['e'])
            seg = S[j1:j2]
            tot = sum(max(1, len(norm(w))) for w, _ in seg) or 1
            cur = ws
            for k, (w, _) in enumerate(seg):
                ln = max(1, len(norm(w)))
                if k == len(seg) - 1:
                    st[j1 + k], en[j1 + k] = cur, we
                else:
                    d = (we - ws) * ln / tot
                    st[j1 + k], en[j1 + k] = cur, cur + d
                    cur += d

# kalau tidak ada transkrip sama sekali: estimasi proporsional mengisi durasi audio
if not W:
    weights = [max(1, len(norm(w))) + 1.2 for w, _ in S]
    total = sum(weights)
    cur = 0.25
    avail = max(1.0, AUD - 0.85)
    for k, (w, _) in enumerate(S):
        d = avail * weights[k] / total
        st[k], en[k] = cur, min(AUD, cur + d)
        cur = en[k]

# isi kata yang belum punya waktu dengan interpolasi proporsional
i = 0
while i < n:
    if st[i] is not None:
        i += 1
        continue
    j = i
    while j < n and st[j] is None:
        j += 1
    seg = S[i:j]
    tot = sum(max(1, len(norm(w))) for w, _ in seg) or 1
    est = [max(0.22, 0.085 * len(norm(w)) + 0.10) for w, _ in seg]
    prev_e = en[i - 1] if i > 0 else None
    next_s = st[j] if j < n else None
    if prev_e is not None and next_s is not None and next_s > prev_e + 0.05:
        span = next_s - prev_e
        cur = prev_e
        for k, (w, _) in enumerate(seg):
            d = span * max(1, len(norm(w))) / tot
            st[i + k], en[i + k] = cur, cur + d
            cur += d
    elif prev_e is not None and next_s is None:
        cur = prev_e
        for k, (w, _) in enumerate(seg):
            st[i + k], en[i + k] = cur, min(AUD, cur + est[k])
            cur = en[i + k]
    elif next_s is not None:
        total_est = sum(est)
        cur = max(0.05, next_s - total_est)
        for k, (w, _) in enumerate(seg):
            e = next_s if i + k == j - 1 else min(next_s, cur + est[k])
            st[i + k], en[i + k] = cur, max(cur + 0.05, e)
            cur = en[i + k]
    else:
        cur = 0.15
        for k, (w, _) in enumerate(seg):
            st[i + k], en[i + k] = cur, cur + est[k]
            cur = en[i + k]
    i = j

# rapikan: urut, tidak tumpang tindih, dalam batas audio
prev = 0.0
for k in range(n):
    s = max(st[k], prev + 0.02)
    s = min(s, max(0.0, AUD - 0.15))
    e = max(en[k], s + 0.06)
    e = min(e, AUD)
    if e <= s:
        e = min(AUD, s + 0.06)
    st[k], en[k] = s, e
    prev = e

t0 = max(0.0, min(0.30, st[0] - 0.08))
t1 = min(AUD, en[-1] + 0.55)
dur = t1 - t0
if dur <= 1.0:
    sys.exit(f'audio terlalu pendek / tidak valid ({AUD:.2f} dtk)')
fo = max(0.0, dur - 0.35)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', RAW, '-af',
                f'atrim={t0:.3f}:{t1:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={fo:.3f}:d=0.35,loudnorm=I=-16:TP=-1.5:LRA=11',
                '-ar', '44100', '-ac', '1', OUT], check=True)
words = [{'w': w, 's': round(st[i] - t0, 3), 'e': round(en[i] - t0, 3), 'shot': tag} for i, (w, tag) in enumerate(S)]
json.dump(words, open(os.path.join(A, 'vo_words.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(f'OK {os.path.join(A, "vo_words.json")} + vo.wav: {dur:.2f} dtk, {n} kata')
seen = []
for w in words:
    if not seen or seen[-1][0] != w['shot']:
        seen.append([w['shot'], w['s'], w['e'], []])
    seen[-1][2] = w['e']
    seen[-1][3].append(w['w'])
for tag, s, e, ws in seen:
    print(f'{tag:7s} {s:7.2f} - {e:7.2f}  {" ".join(ws)[:90]}')
