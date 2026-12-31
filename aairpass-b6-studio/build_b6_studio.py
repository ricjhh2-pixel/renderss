"""AAirpass B6 Studio 62 story builder (official doorlessai/stickman-video-director API).

Uses built-in B6 Studio 62 worlds (street, sky, sea, garden), expressive actors
(edd=Bima, bruno=Pak Hendra, ivy=Stranger), linked hand/prop tracks, and dynamic
stage.travel camera moves. Native 9:16 portrait layout.
"""
import json
import math
import sys
from pathlib import Path

from stage import Stage, key, hold, move, travel
from sound import Mix


def load_timeline(timeline_path: Path):
    data = json.loads(timeline_path.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        segs = data.get("timeline") or data.get("segments") or []
        dur = data.get("total_duration")
        if dur is None:
            dur = segs[-1]["end"] if segs else 68.0
        return segs, float(dur)
    return data, float(data[-1]["end"]) if data else 68.0


def seg_bounds(segs, idx, fallback_start, fallback_end):
    if idx < len(segs):
        s = segs[idx]
        return float(s.get("start", fallback_start)), float(s.get("end", fallback_end))
    return fallback_start, fallback_end


def build_airplane(s, pos_track, t0, t1):
    s.ball(pos_track, [1.55, 0.22, 0.22], "f8f9fa", start=t0, end=t1)
    s.ball(move(pos_track, 0.80, 0, 0), [0.22, 0.15, 0.15], "eab308", start=t0, end=t1)
    s.box(move(pos_track, 0.05, 0, -0.02), [0.42, 1.85, 0.05], "d97706", start=t0, end=t1)
    s.box(move(pos_track, -0.68, 0, 0.22), [0.36, 0.05, 0.42], "eab308", start=t0, end=t1)
    s.box(move(pos_track, -0.76, 0, 0.04), [0.22, 0.72, 0.04], "eab308", start=t0, end=t1)


def main():
    project_dir, voice_wav, timeline_json = sys.argv[1:4]
    segs, total_dur = load_timeline(Path(timeline_json))
    dur = round(total_dur + 0.6, 2)
    dur = math.ceil(dur * 30) / 30

    s0, e0 = seg_bounds(segs, 0, 0.0, 6.5)
    s1, e1 = seg_bounds(segs, 1, 6.5, 16.5)
    s2, e2 = seg_bounds(segs, 2, 16.5, 21.0)
    s3, e3 = seg_bounds(segs, 3, 21.0, 26.0)
    s4, e4 = seg_bounds(segs, 4, 26.0, 34.5)
    s5, e5 = seg_bounds(segs, 5, 34.5, 41.5)
    s6, e6 = seg_bounds(segs, 6, 41.5, 45.0)
    s7, e7 = seg_bounds(segs, 7, 45.0, 54.5)
    s8, e8 = seg_bounds(segs, 8, 54.5, 60.0)
    s9, e9 = seg_bounds(segs, 9, 60.0, 64.5)
    s10, e10 = seg_bounds(segs, 10, 64.5, dur)

    s = Stage("street", dur, primary="9:16")
    print("Stage methods:", [m for m in dir(s) if not m.startswith("_")])

    # ── SCENE 1: Street / Airport Deal (0 -> e3) ────────────────────────────
    bima_x = s.track("bima_walk_x", key(0.0, [-1.9, 0.0, 0.0], 2.2, [-0.65, 0.0, 0.0], e3, [-0.65, 0.0, 0.0]))
    hendra_pos = s.track("hendra_pos", key(0.0, [0.75, 0.0, 0.0], e3, [0.75, 0.0, 0.0]))

    card_hand = s.track(
        "gold_card_handoff",
        key(
            0.0, [0.42, -0.18, 1.05],
            s1 + 2.0, [0.42, -0.18, 1.08],
            s2 - 0.5, [0.05, -0.22, 1.18],
            s2 + 0.8, [-0.28, -0.18, 1.24],
            e3, [-0.24, -0.20, 1.28],
        ),
    )

    s.actor("edd", bima_x, hold(0.0, "smile", s1 + 1.0, "gasp", s2, "grin", s3 + 1.2, "proud"), right=card_hand, look=0.8, start=0.0, end=e3)
    s.actor("bruno", hendra_pos, hold(0.0, "proud", s1 + 2.0, "sly", s2, "smile", s3, "laugh", s3 + 2.5, "proud"), left=card_hand, look=-0.8, start=0.0, end=e3)

    s.box(move(card_hand, 0, -0.04, 0.06), [0.34, 0.03, 0.22], "facc15", start=0.0, end=e3)
    s.box(move(card_hand, -0.06, -0.06, 0.09), [0.10, 0.02, 0.07], "92400e", start=0.0, end=e3)

    s.box(move(bima_x, -0.45, 0.08, 0.30), [0.38, 0.22, 0.58], "0ea5e9", start=0.0, end=e3)
    s.box(move(bima_x, -0.45, 0.08, 0.75), [0.04, 0.04, 0.34], "334155", start=0.0, end=e3)

    s.shot(0.0, "Airport curb wide establishing shot", **travel(
        (0.0, [-0.15, 0.0, 1.05], 4.8, 7.6, -0.18, 0.08),
        (3.2, [0.05, 0.0, 1.12], 3.8, 6.2, 0.06, 0.07),
        (e1, [0.0, 0.0, 1.16], 3.1, 5.2, 0.14, 0.09),
    ))
    s.shot(s2, "Bima & Pak Hendra deal close-up", **travel(
        (s2, [-0.18, 0.0, 1.24], 2.5, 4.4, -0.12, 0.08),
        (s3, [0.22, 0.0, 1.24], 2.6, 4.6, 0.18, 0.08),
        (e3, [0.0, 0.0, 1.22], 3.0, 5.1, 0.02, 0.06),
    ))

    # ── SCENE 2: Sky Cutaway — 10,000+ flights & 30M miles (s4 -> e4) ───────
    plane_pos = s.track(
        "plane_fly",
        key(
            s4, [-2.4, 0.5, 2.0],
            (s4 + e4) * 0.5, [0.1, -0.2, 2.5],
            e4, [2.6, 0.2, 2.2],
        ),
    )
    build_airplane(s, plane_pos, s4, e4)

    for cx, cy, cz, rx in [(-2.0, 1.4, 1.0, 0.9), (0.0, 2.2, 0.7, 1.2), (2.2, 1.2, 1.2, 0.85), (-0.8, -0.8, 0.4, 0.75)]:
        s.ball([cx, cy, cz], [rx, 0.5, 0.4], "f1f5f9", start=s4, end=e4)

    for i in range(6):
        tx = -2.2 + i * 0.65
        tz = 1.65 + (0.45 if i in (2, 3) else 0.18)
        s.ball([tx, 0.6, tz], [0.09, 0.09, 0.09], "facc15", start=s4 + i * 0.55, end=e4)

    s.shot(s4, "Sky cutaway — golden plane & flight arc", **travel(
        (s4, [-1.2, 0.2, 2.0], 5.6, 8.2, -0.25, 0.10),
        ((s4 + e4) * 0.5, [0.0, 0.0, 2.2], 4.8, 7.2, 0.12, 0.08),
        (e4, [1.4, 0.1, 2.1], 5.4, 8.0, 0.28, 0.12),
    ))

    # ── SCENE 3: Sea Deck — Luxury trips & inviting stranger (s5 -> e6) ────
    bima_deck = s.track("bima_deck", key(s5, [-0.55, -0.2, 0.0], e6, [-0.35, -0.2, 0.0]))
    stranger_deck = s.track("stranger_deck", key(s5, [1.8, -0.2, 0.0], s6, [0.65, -0.2, 0.0], e6, [0.58, -0.2, 0.0]))
    wave_hand = s.track(
        "wave_hand",
        key(
            s5, [-0.15, -0.32, 2.45],
            s5 + 1.5, [-0.1, -0.32, 2.85],
            s6, [0.08, -0.30, 2.65],
            e6, [0.14, -0.28, 2.88],
        ),
    )

    s.actor("edd", bima_deck, hold(s5, "sly", s5 + 2.5, "wink", s6, "grin"), right=wave_hand, look=0.9, start=s5, end=e6)
    s.actor("ivy", stranger_deck, hold(s5, "doubt", s6 + 0.5, "gasp", s6 + 1.5, "grin"), look=-0.9, start=s5, end=e6)
    s.box(move(wave_hand, 0.04, -0.04, 0.10), [0.32, 0.03, 0.20], "facc15", start=s5, end=e6)

    s.shot(s5, "Sea dock — Bima invites stranger to Paris", **travel(
        (s5, [0.0, -0.2, 2.25], 4.8, 7.6, -0.15, 0.10),
        (s6, [0.1, -0.2, 2.38], 3.2, 5.4, 0.14, 0.08),
        (e6, [0.15, -0.2, 2.35], 3.8, 6.2, 0.22, 0.11),
    ))

    # ── SCENE 4: Garden — Rising $21M Loss Pillars behind Pak Hendra (s7 -> e7)
    hendra_panic = s.track("hendra_panic", key(s7, [-0.55, 0.0, 0.0], e7, [-0.55, 0.0, 0.0]))
    s.actor("bruno", hendra_panic, hold(s7, "doubt", s7 + 2.0, "strain", s7 + 4.5, "gasp"), look=-0.4, start=s7, end=e7)

    bar_heights = [(0.35, 0.7), (0.85, 1.35), (1.35, 2.15), (1.85, 3.05)]
    for idx, (bx, bh) in enumerate(bar_heights):
        t_rise = s7 + idx * 1.1
        bh_track = s.track(f"loss_bar_{idx}", key(t_rise, [bx, 0.8, 0.1], t_rise + 0.8, [bx, 0.8, bh * 0.5], e7, [bx, 0.8, bh * 0.5]))
        sz_track = s.track(f"loss_sz_{idx}", key(t_rise, [0.34, 0.34, 0.2], t_rise + 0.8, [0.34, 0.34, bh], e7, [0.34, 0.34, bh]))
        s.box(bh_track, sz_track, "dc2626", start=t_rise, end=e7)

    s.shot(s7, "Garden cutaway — escalating red loss bars", **travel(
        (s7, [0.4, 0.2, 1.2], 5.2, 8.0, -0.22, 0.12),
        ((s7 + e7) * 0.5, [0.5, 0.3, 1.7], 4.8, 7.8, 0.16, 0.18),
        (e7, [0.6, 0.3, 2.1], 5.6, 8.6, 0.25, 0.22),
    ))

    # ── SCENE 5: Street / Boarding Gate Twist — Card Revoked (s8 -> dur) ──
    bima_end = s.track("bima_end", key(s8, [-0.65, 0.0, 0.0], dur, [-0.65, 0.0, 0.0]))
    hendra_end = s.track("hendra_end", key(s8, [0.65, 0.0, 0.0], dur, [0.65, 0.0, 0.0]))
    revoked_hand = s.track(
        "revoked_hand",
        key(
            s8, [0.15, -0.22, 1.22],
            s8 + 1.5, [0.32, -0.20, 1.32],
            s9, [0.38, -0.20, 1.28],
            dur, [0.32, -0.22, 1.20],
        ),
    )

    s.actor("edd", bima_end, hold(s8, "gasp", s9, "caught", s10, "flat"), look=0.8, start=s8, end=dur)
    s.actor("bruno", hendra_end, hold(s8, "flat", s8 + 2.5, "dry", s10, "proud"), left=revoked_hand, look=-0.8, start=s8, end=dur)

    s.box(move(revoked_hand, -0.05, -0.05, 0.04), [0.42, 0.05, 0.24], "ef4444", start=s8, end=dur)
    s.box([0.0, 0.65, 1.05], [2.4, 0.12, 0.18], "dc2626", start=s8, end=dur)

    s.shot(s8, "Boarding gate — card revoked twist & ending", **travel(
        (s8, [0.0, 0.0, 1.22], 3.2, 5.4, -0.14, 0.08),
        (s9, [-0.32, 0.0, 1.25], 2.5, 4.5, -0.20, 0.08),
        (s10, [0.0, 0.0, 1.15], 4.6, 7.2, 0.08, 0.12),
    ))

    s.mark(s0 + 0.5, s1 + 1.5, s2, s3, s4, s5, s6, s7, s8, s9, s10)
    for item in s.items:
        if "start" in item:
            item["from"] = item.pop("start")
        if "end" in item:
            item["until"] = item.pop("end")
    s.write(project_dir)
    def _normalize_span_keys(obj):
        if isinstance(obj, dict):
            if any(k in obj for k in ("actor", "box", "ball", "rod", "tri", "shape", "kind")):
                if "start" in obj:
                    obj["from"] = obj.pop("start")
                if "end" in obj:
                    obj["until"] = obj.pop("end")
            for v in obj.values():
                _normalize_span_keys(v)
        elif isinstance(obj, list):
            for v in obj:
                _normalize_span_keys(v)
    project_json_path = Path(project_dir) / "project.json"
    if project_json_path.exists():
        project_data = json.loads(project_json_path.read_text(encoding="utf-8"))
        _normalize_span_keys(project_data)
        project_json_path.write_text(json.dumps(project_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        
    mix = Mix(s.duration)
    mix.mark(s0 + 0.3, "hook pop")
    mix.note(s0 + 0.3, 69, 0.03, 0.22)
    mix.mark(s2, "deal ding")
    mix.note(s2, 76, 0.04, 0.30)
    mix.mark(s4, "plane swoosh")
    mix.note(s4, 72, 0.04, 0.35)
    mix.mark(s7, "loss alarm")
    mix.note(s7, 52, 0.05, 0.45)
    mix.mark(s8, "card revoked thud")
    mix.note(s8, 48, 0.06, 0.40)
    mix.write(project_dir, voice_wav)


if __name__ == "__main__":
    main()
