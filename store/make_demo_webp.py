"""Generate an animated WebP demo (<= 20 MB) for the store listing.

It replays a slice of the real 2026-12-07 winter run using the same state machine
as the app (10 s confirm -> CHECK PULSE, +15 s -> HR MAY BE WRONG, LOCK hides HR).
Output: store/demo-webp/HR-Trust-Guard-demo.webp
"""

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"C:\Users\27670\Desktop\运动\zeppos")
STORE = ROOT / "store"
OUT = STORE / "demo-webp"
OUT.mkdir(parents=True, exist_ok=True)

FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"

W = H = 480
CFG = dict(HR_MIN=140, CAD_MIN=150, HR_S=150, HR_L=155, PROX_S=15, PROX_L=10,
           PACE_SLOW=330, HOLD_S=10, HOLD_L=15, LOCK_MIN=120, RECOVER=30, COOLDOWN=120,
           SLOPE_WINDOW=300, SLOPE_MIN=1.0, DEMO_START_S=240, DEMO_SEED_S=300, DEMO_STEP=3)

# demo data
text = (ROOT / "heartguard-mini" / "page" / "gt" / "home" / "demo_data.js").read_text(encoding="utf-8")
i = text.index("export const DEMO")
DEMO, _end = json.JSONDecoder().raw_decode(text[text.index("[", i):])


def simulate(start_s: int, ticks: int):
    """Run the app's demo state machine; return per-tick (t, hr, cad, speed, phase)."""
    samples = []
    start_idx = next(k for k, r in enumerate(DEMO) if r[0] >= start_s)
    for k in range(max(0, start_idx - 60), start_idx):
        samples.append((DEMO[k][0], DEMO[k][1]))
    phase = "NORMAL"
    suspect_since = None
    lock_cand = None
    lock_enter = None
    recover_since = None
    cooldown_until = None
    idx = start_idx
    out = []

    def slope(now):
        pts = [(t, h) for t, h in samples if now - t <= CFG["SLOPE_WINDOW"]]
        if len(pts) < 20:
            return 0.0
        n = len(pts)
        mx = sum(p[0] for p in pts) / n
        my = sum(p[1] for p in pts) / n
        cov = sum((p[0] - mx) * (p[1] - my) for p in pts)
        var = sum((p[0] - mx) ** 2 for p in pts)
        return cov / var * 60 if var > 0 else 0.0

    for _ in range(ticks):
        rec = DEMO[idx % len(DEMO)]
        idx += CFG["DEMO_STEP"]
        t, h, c, v = rec
        samples.append((t, h))
        samples = [(tt, hh) for tt, hh in samples if t - tt <= 420]
        delta = abs(h - c)
        pace = 1000.0 / v if v > 0.3 else None
        sl = slope(t)
        running = c >= CFG["CAD_MIN"] and h >= CFG["HR_MIN"]
        if phase == "LOCK":
            ok = delta >= 18 and sl <= 0 and h <= 155
            recover_since = recover_since or t if ok else None
            if lock_enter is not None and t - lock_enter >= CFG["LOCK_MIN"] and recover_since and t - recover_since >= CFG["RECOVER"]:
                phase = "NORMAL"
                recover_since = None
                lock_enter = None
                cooldown_until = t + CFG["COOLDOWN"]
        else:
            if not running:
                phase = "NORMAL"
                suspect_since = None
                lock_cand = None
            else:
                suspect = delta <= CFG["PROX_S"] and h >= CFG["HR_S"] and (pace is None or pace >= CFG["PACE_SLOW"])
                suspect_since = suspect_since or t if suspect else None
                cooling = cooldown_until is not None and t < cooldown_until
                ready = (suspect_since and t - suspect_since >= CFG["HOLD_S"]
                         and delta <= (CFG["PROX_L"] - 2 if cooling else CFG["PROX_L"])
                         and h >= (CFG["HR_L"] + 3 if cooling else CFG["HR_L"])
                         and sl >= CFG["SLOPE_MIN"])
                if ready:
                    lock_cand = lock_cand or t
                    if t - lock_cand >= CFG["HOLD_L"]:
                        phase = "LOCK"
                        lock_enter = t
                        lock_cand = None
                        suspect_since = None
                else:
                    lock_cand = None
                if phase != "LOCK":
                    if suspect_since and t - suspect_since >= CFG["HOLD_S"]:
                        phase = "SUSPECT"
                    elif phase == "SUSPECT" and not suspect_since:
                        phase = "NORMAL"
                    elif phase != "SUSPECT":
                        phase = "NORMAL"
        out.append((t, h, c, v, phase))
    return out


def centered(d, y, text, size, color, bold=True, h=48):
    f = ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)
    d.text((W // 2, y), text, font=f, fill=color, anchor="mm")


def draw_status_frame(rec):
    t, h, c, v, phase = rec
    im = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(im)
    centered(d, 36, "HR TRUST GUARD", 22, (255, 255, 255))

    if phase == "LOCK":
        hr_txt = "--"
        hr_col = (255, 176, 32)
        status, st_col = "HR MAY BE WRONG", (255, 176, 32)
        hint = "Switch to effort — run by feel"
    elif phase == "SUSPECT":
        hr_txt = str(int(round(h)))
        hr_col = (255, 255, 255)
        status, st_col = "CHECK PULSE", (255, 210, 74)
        hint = "HR near cadence — verify 15s"
    else:
        hr_txt = str(int(round(h)))
        hr_col = (255, 255, 255)
        status, st_col = "DATA LOOKS OK", (126, 211, 33)
        hint = "Keep running by feel"

    centered(d, 116, hr_txt, 96, hr_col, h=120)
    centered(d, 194, "Cadence " + str(int(round(c))), 24, (187, 187, 187))
    centered(d, 222, "DEMO · REAL RUN REPLAY", 15, (102, 204, 255))
    pace = int(round(1000.0 / v)) if v > 0.3 else 0
    pace_txt = f"{pace // 60}:{pace % 60:02d}" if pace else "--"
    if phase == "SUSPECT":
        centered(d, 250, "HR near cadence · pace " + pace_txt, 20, (170, 170, 170))
    else:
        centered(d, 250, "pace " + pace_txt, 26, (204, 204, 204))
    centered(d, 296, status, 32, st_col, h=50)
    centered(d, 336, hint, 18, (153, 153, 153))
    rel = 0 if phase == "LOCK" else (84 if phase == "NORMAL" else 72)
    centered(d, 372, f"Rel {rel}% · Lock 0:00", 16, (119, 119, 119))
    return im


def card(lines):
    im = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(im)
    y = 150
    for txt, size, color in lines:
        centered(d, y, txt, size, color)
        y += int(size * 1.8)
    return im


def main() -> int:
    frames = []
    durations = []

    # intro cards
    for _ in range(30):
        frames.append(card([
            ("HR TRUST GUARD", 26, (255, 255, 255)),
            ("A trust signal for", 24, (255, 255, 255)),
            ("optical heart rate", 24, (255, 255, 255)),
            ("real winter run replay", 18, (102, 204, 255)),
        ]))
        durations.append(80)

    # replay: start at minute 4, cover the LOCK onset, ~30 ticks (1 tick = 1 frame group)
    ticks = simulate(240, 26)
    for rec in ticks:
        frame = draw_status_frame(rec)
        n = 6  # 6 frames * 80 ms = ~0.5 s per replay tick
        for _ in range(n):
            frames.append(frame)
            durations.append(80)

    # outro
    for _ in range(30):
        frames.append(card([
            ("HR TRUST GUARD", 26, (255, 255, 255)),
            ("Don't fix the heart rate.", 22, (255, 255, 255)),
            ("Fix the runner's decision.", 22, (255, 255, 255)),
            ("Run by feel.", 20, (126, 211, 33)),
        ]))
        durations.append(80)

    gif = OUT / "HR-Trust-Guard-demo.gif"
    pal = [f.convert("P", palette=Image.ADAPTIVE, colors=64) for f in frames]
    pal[0].save(gif, save_all=True, append_images=pal[1:], duration=durations, loop=0, optimize=True)
    print("saved", gif, f"{gif.stat().st_size/1024/1024:.2f} MB", "frames", len(frames))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
