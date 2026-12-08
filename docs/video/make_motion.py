"""Render a minimal flat-motion explainer video (Route A) for HR Trust Guard.

Style: dark navy background, orange heart-rate accents, cyan cadence accents, white type.
40 s, 1920x1080, 24 fps, H.264. Real app screenshots are used for the UI part
(store/screenshots, which are DEMO-labelled captures of the real app).
"""

import math
import random
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"C:\Users\27670\Desktop\运动\zeppos")
VIDEO = ROOT / "docs" / "video"
OUT = VIDEO
FRAMES = ROOT / "tools" / ".frames"
FFMPEG = ROOT / "tools" / ".deps" / "imageio_ffmpeg" / "binaries" / "ffmpeg-win-x86_64-v9.0.2.exe"

W, H = 1920, 1080
FPS = 24
DUR = 40.0
N = int(FPS * DUR)

BG = (10, 15, 20)
PANEL = (16, 24, 32)
WHITE = (245, 247, 249)
GREY = (140, 150, 160)
ORANGE = (255, 163, 26)
CYAN = (102, 204, 255)
GREEN = (126, 211, 33)
RED = (255, 90, 90)

BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
REG = r"C:\Windows\Fonts\segoeui.ttf"
MONO = r"C:\Windows\Fonts\consola.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def text_c(d, y, s, size, color, bold=True, font_path=None):
    f = font(font_path or (BOLD if bold else REG), size)
    d.text((W // 2, y), s, font=f, fill=color, anchor="mm")


def text_l(d, x, y, s, size, color, bold=False):
    d.text((x, y), s, font=font(BOLD if bold else REG, size), fill=color, anchor="lm")


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def alpha_paste(base, img, xy, alpha=255):
    if alpha <= 0:
        return
    im = img.copy()
    if alpha < 255:
        a = im.getchannel("A").point(lambda v: int(v * alpha / 255))
        im.putalpha(a)
    base.alpha_composite(im, xy)


def make_caption(d, s):
    if not s:
        return
    f = font(REG, 40)
    tw = d.textlength(s, font=f)
    pad = 34
    x0 = (W - tw) / 2 - pad
    y0 = H - 128
    d.rounded_rectangle([x0, y0, x0 + tw + pad * 2, y0 + 76], radius=18, fill=(0, 0, 0))
    d.text((W // 2, H - 90), s, font=f, fill=WHITE, anchor="mm")


def draw_snow(d, t, seed=7):
    rnd = random.Random(seed)
    for i in range(70):
        x = rnd.uniform(0, W)
        y0 = rnd.uniform(0, H)
        speed = rnd.uniform(30, 90)
        size = rnd.choice([2, 3, 4, 5])
        y = (y0 + speed * t) % H
        d.ellipse([x - size, y - size, x + size, y + size], fill=(35, 44, 54))


def draw_track(d, t):
    # perspective lane lines
    horizon = 430
    for i, fy in enumerate(range(H + 60, horizon, -90)):
        w = 8 + (fy - horizon) * 0.02
        d.line([(0, fy), (W, fy)], fill=(22, 30, 38), width=int(w))
    d.line([(W // 2, horizon), (W // 2, H)], fill=(28, 38, 48), width=6)
    # running figure (stick, moving)
    cx = -120 + 420 * ease_out(t / 5.0)
    cy = 630
    swing = math.sin(t * 9.0)
    d.ellipse([cx - 26, cy - 210, cx + 26, cy - 158], fill=WHITE)  # head
    d.line([(cx, cy - 150), (cx, cy - 40)], fill=WHITE, width=12)  # body
    d.line([(cx, cy - 120), (cx - 50 * swing, cy - 70)], fill=WHITE, width=10)  # arm
    d.line([(cx, cy - 120), (cx + 50 * swing, cy - 70)], fill=WHITE, width=10)
    d.line([(cx, cy - 40), (cx - 45 * swing, cy + 60)], fill=WHITE, width=11)  # legs
    d.line([(cx, cy - 40), (cx + 45 * swing, cy + 60)], fill=WHITE, width=11)


def draw_ecg(d, x0, y0, w, h, t, amp=1.0, color=ORANGE, phase=0.0):
    pts = []
    for i in range(w):
        u = i / w
        tt = t * 2.2 + phase + u * 6.0
        v = math.sin(tt * 1.4) * 0.12
        q = (tt % 2.0)
        if abs(q - 1.0) < 0.09:
            v -= 1.0 * (1 - abs(q - 1.0) / 0.09) * amp
        if abs(q - 1.12) < 0.05:
            v += 0.7 * (1 - abs(q - 1.12) / 0.05) * amp
        pts.append((x0 + i, y0 + h / 2 - v * h * 0.45))
    d.line(pts, fill=color, width=6, joint="curve")


def panel(d, box, title, color):
    d.rounded_rectangle(box, radius=24, fill=PANEL, outline=(32, 44, 56), width=2)
    text_l(d, box[0] + 34, box[1] + 34, title, 30, color, bold=True)


def frame_at(t):
    im = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(im)

    # ---------- scene 1: winter track ----------
    if t < 5.0:
        draw_snow(d, t)
        draw_track(d, t)
        text_c(d, 150, "WINTER · −15 °C", 34, GREY, bold=True)
        # watch visual
        wx, wy, r = 1430, 640, 170
        d.ellipse([wx - r - 14, wy - r - 14, wx + r + 14, wy + r + 14], outline=(35, 47, 60), width=8)
        d.ellipse([wx - r, wy - r, wx + r, wy + r], fill=(14, 21, 28))
        d.text((wx, wy - 40), "165", font=font(BOLD, 92), fill=ORANGE, anchor="mm")
        d.text((wx, wy + 48), "bpm", font=font(REG, 30), fill=GREY, anchor="mm")
        make_caption(d, "Your watch says your heart rate is 165.")

    # ---------- scene 2: watch vs pulse ----------
    elif t < 12.0:
        u = ease((t - 5.0) / 1.0)
        left = (170, 250, 900, 620)
        right = (1020, 250, 1750, 620)
        panel(d, left, "WATCH", ORANGE)
        panel(d, right, "MY PULSE", CYAN)
        draw_ecg(d, left[0] + 40, left[1] + 120, 650, 220, t, amp=1.0, color=ORANGE)
        draw_ecg(d, right[0] + 40, right[1] + 120, 650, 220, t, amp=0.45, color=CYAN, phase=1.3)
        watch_hr = int(150 + 15 * u)
        pulse_hr = 135
        text_l(d, left[0] + 40, left[1] + 390, f"{watch_hr} bpm", 86, ORANGE, bold=True)
        text_l(d, right[0] + 40, right[1] + 390, f"{pulse_hr} bpm", 86, CYAN, bold=True)
        text_c(d, 780, "A number that looks right — but is not your heart rate.", 34, GREY, bold=False)
        make_caption(d, "But my pulse was 135.")

    # ---------- scene 3: cadence lock ----------
    elif t < 18.0:
        # cadence dots marching
        for row, yy in enumerate((470, 540, 610)):
            for i in range(14):
                x = ((i * 150 + t * 260) % (W + 200)) - 100
                d.ellipse([x - 20, yy - 20, x + 20, yy + 20], fill=CYAN)
        text_c(d, 330, "YOUR STEP RATE", 30, CYAN, bold=True)
        # heart rate wave snapping to dot rhythm
        draw_ecg(d, 300, 720, 1320, 200, t, amp=0.6, color=ORANGE)
        text_c(d, 240, "CADENCE LOCK", 74, ORANGE, bold=True)
        text_c(d, 668, "The heart-rate signal starts to copy your steps.", 30, GREY, bold=False)
        make_caption(d, "Most watches never tell you.")

    # ---------- scene 4: the app ----------
    elif t < 28.0:
        u = ease((t - 18.0) / 1.2)
        # soft disc behind the app frame, centred on (W/2, 570)
        for rr, col in ((390, (12, 18, 24)), (370, (14, 21, 28)), (350, (16, 24, 32))):
            d.ellipse([W // 2 - rr, 570 - rr, W // 2 + rr, 570 + rr], fill=col)
        gif = Image.open(ROOT / "store" / "demo-webp" / "HR-Trust-Guard-demo.gif")
        gif.seek(7 if t > 21.0 else 5)  # LOCK / CHECK PULSE frames of the final UI
        img = gif.convert("RGBA").resize((700, 700))
        mask = Image.new("L", (700, 700), 0)
        ImageDraw.Draw(mask).ellipse([0, 0, 699, 699], fill=255)
        img.putalpha(mask)
        alpha_paste(im, img, (W // 2 - 350, 220 + int(30 * (1 - u))), int(255 * u))
        if t > 24.0:
            for j in range(3):
                r = int(330 + 90 * ((t * 0.8 + j / 3) % 1))
                a = max(0, int(70 * (1 - (r - 330) / 90)))
                d.ellipse([W // 2 - r, 570 - r, W // 2 + r, 570 + r],
                          outline=(255, 163, 26, a), width=4)
        text_c(d, 170, "ONE CLEAR SIGNAL", 40, WHITE, bold=True)
        make_caption(d, "HR Trust Guard: one clear signal — switch to effort.")

    # ---------- scene 5: the decision ----------
    elif t < 34.0:
        u = ease((t - 28.0) / 1.0)
        cy = 650
        d.line([(W // 2 - 500, cy), (W // 2, cy)], fill=GREY, width=8)
        d.line([(W // 2, cy), (W // 2 + 500, cy - 210)], fill=GREEN, width=8)
        text_l(d, W // 2 - 500, cy + 56, "chase the number", 34, GREY)
        text_l(d, W // 2 + 330, cy - 250, "run by feel", 34, GREEN)
        text_c(d, 210, "IT DOES NOT FIX THE HEART RATE", 42, WHITE, bold=True)
        text_c(d, 280, "IT FIXES THE DECISION", 42, GREEN, bold=True)
        # heading already carries this line

    # ---------- scene 6: end card ----------
    else:
        u = ease((t - 34.0) / 0.8)
        text_c(d, 400 + int(20 * (1 - u)), "HR TRUST GUARD", 86, WHITE, bold=True)
        text_c(d, 540 + int(20 * (1 - u)), "Run by feel.", 60, GREEN, bold=True)
        d.rectangle([W // 2 - 80, 640, W // 2 + 80, 646], fill=ORANGE)
        text_c(d, 720, "github.com/BLD-design/hr-trust-guard", 30, GREY, bold=False)

    return im.convert("RGB")


def main() -> int:
    FRAMES.mkdir(parents=True, exist_ok=True)
    for k in range(N):
        frame_at(k / FPS).save(FRAMES / f"f{k:05d}.png")
    print("frames rendered:", N)

    out = OUT / "HR-Trust-Guard-motion.mp4"
    cmd = [
        str(FFMPEG), "-y", "-framerate", str(FPS), "-i", str(FRAMES / "f%05d.png"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "medium",
        "-movflags", "+faststart", str(out),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("saved", out, f"{out.stat().st_size/1024/1024:.2f} MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
