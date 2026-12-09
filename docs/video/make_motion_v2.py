"""HR Trust Guard — motion explainer v2.

Keeps the clear 169-vs-135 comparison and the cadence-lock beat from v1,
and integrates the new AI concept art as backgrounds (slow Ken Burns).
Output: docs/video/HR-Trust-Guard-motion-v2.mp4
"""

import math
import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(r"C:\Users\27670\Desktop\运动\zeppos")
VIDEO = ROOT / "docs" / "video"
CON = VIDEO / "concepts"
WORK = ROOT / "tools" / ".frames" / "v2"
FFMPEG = ROOT / "tools" / ".deps" / "imageio_ffmpeg" / "binaries" / "ffmpeg-win-x86_64-v9.0.2.exe"

W, H, FPS, DUR = 1920, 1080, 24, 41.0
N = int(FPS * DUR)
BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
REG = r"C:\Windows\Fonts\segoeui.ttf"
ORANGE, CYAN, GREEN, WHITE, GREY = (255, 163, 26), (102, 204, 255), (126, 211, 33), (245, 247, 249), (150, 160, 170)


def fnt(p, s):
    return ImageFont.truetype(p, s)


def text_c(d, y, s, size, color, bold=True):
    d.text((W // 2, y), s, font=fnt(BOLD if bold else REG, size), fill=color, anchor="mm")


def text_l(d, x, y, s, size, color, bold=False):
    d.text((x, y), s, font=fnt(BOLD if bold else REG, size), fill=color, anchor="lm")


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def cover(path, w=W, h=H):
    im = Image.open(path).convert("RGB")
    scale = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * scale) + 1, int(im.height * scale) + 1), Image.LANCZOS)
    x = (im.width - w) // 2
    y = (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def kb(base, t, zoom=0.08, pan=(0.0, 0.0)):
    z = 1.0 + zoom * t
    cw, ch = int(W / z), int(H / z)
    cx = int((W - cw) / 2 + pan[0] * (W - cw) * t)
    cy = int((H - ch) / 2 + pan[1] * (H - ch) * t)
    return base.crop((cx, cy, cx + cw, cy + ch)).resize((W, H), Image.LANCZOS)


def caption(im, text, alpha):
    if alpha <= 0:
        return
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = fnt(REG, 40)
    tw = d.textlength(text, font=f)
    pad = 34
    x0 = (W - tw) / 2 - pad
    y0 = H - 130
    d.rounded_rectangle([x0, y0, x0 + tw + pad * 2, y0 + 78], radius=18, fill=(0, 0, 0, 205))
    d.text((W // 2, H - 91), text, font=f, fill=WHITE, anchor="mm")
    layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
    im.alpha_composite(layer)


def panel(d, box, title, color):
    d.rounded_rectangle(box, radius=24, fill=(16, 24, 32), outline=(32, 44, 56), width=2)
    text_l(d, box[0] + 34, box[1] + 34, title, 30, color, bold=True)


def ecg(d, x0, y0, w, h, t, amp=1.0, color=ORANGE, phase=0.0):
    pts = []
    for i in range(w):
        u = i / w
        tt = t * 2.2 + phase + u * 6.0
        v = math.sin(tt * 1.4) * 0.12
        q = tt % 2.0
        if abs(q - 1.0) < 0.09:
            v -= 1.0 * (1 - abs(q - 1.0) / 0.09) * amp
        if abs(q - 1.12) < 0.05:
            v += 0.7 * (1 - abs(q - 1.12) / 0.05) * amp
        pts.append((x0 + i, y0 + h / 2 - v * h * 0.45))
    d.line(pts, fill=color, width=6, joint="curve")


# ---------- assets ----------
bg_track = cover(CON / "bg-track.jpg")
bg_ribbons = cover(CON / "bg-ribbons.jpg")
bg_grid = cover(CON / "bg-grid.jpg")
bg_split = cover(CON / "bg-split.jpg")
end_card = Image.open(VIDEO / "ai-assets" / "end-card.png").convert("RGBA")


def load(name, width):
    im = Image.open(VIDEO / "ai-assets" / name).convert("RGBA")
    return im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)


bpm = load("bpm-169.png", 780)
logo = load("logo-wordmark.png", 560)
chase = load("label-chase-number.png", 620)
run = load("label-run-by-feel.png", 560)
ui_check = load("ui-check-pulse-1000.png", 700)
ui_lock = load("ui-lock-1000.png", 700)


def darken(img, factor):
    return ImageEnhance.Brightness(img).enhance(factor)


def paste(im, img, xy, alpha=1.0):
    if alpha <= 0:
        return
    layer = img.copy()
    if alpha < 1:
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
    im.alpha_composite(layer, (int(xy[0]), int(xy[1])))


def fade(t, a, b, d=0.5):
    if t < a:
        return 0.0
    if t < a + d:
        return (t - a) / d
    if t > b:
        return 0.0
    if t > b - d:
        return max(0.0, (b - t) / d)
    return 1.0


def frame_at(t):
    im = Image.new("RGBA", (W, H), (6, 10, 14, 255))

    # 0-6 s: frozen track + 169
    if t < 7.2:
        bg = kb(bg_track, t / 7.2, zoom=0.09)
        im = bg.convert("RGBA")
        paste(im, bpm, ((W - bpm.width) / 2, 330), fade(t, 1.2, 6.8))
        paste(im, logo, ((W - logo.width) / 2, 120), 0.85 * fade(t, 1.0, 6.9))
        caption(im, "Your watch says your heart rate is 169.", fade(t, 1.9, 6.9))

    # 6-14 s: watch 165 vs pulse 135 (clear comparison from v1)
    elif t < 15.2:
        base = darken(bg_ribbons, 0.30).filter(ImageFilter.GaussianBlur(2))
        im = base.convert("RGBA")
        u = ease((t - 7.2) / 1.0)
        d = ImageDraw.Draw(im)
        left = (170, 240, 900, 610)
        right = (1020, 240, 1750, 610)
        panel(d, left, "WATCH", ORANGE)
        panel(d, right, "MY PULSE", CYAN)
        ecg(d, left[0] + 40, left[1] + 120, 650, 210, t, 1.0, ORANGE)
        ecg(d, right[0] + 40, right[1] + 120, 650, 210, t, 0.45, CYAN, 1.3)
        text_l(d, left[0] + 40, left[1] + 385, f"{int(150 + 15 * u)} bpm", 84, ORANGE, bold=True)
        text_l(d, right[0] + 40, right[1] + 385, "135 bpm", 84, CYAN, bold=True)
        text_c(d, 760, "A number that looks right — but is not your heart rate.", 32, GREY, bold=False)
        caption(im, "But my pulse was 135.", fade(t, 7.6, 10.3))
        caption(im, "The sensor had locked onto my cadence.", fade(t, 10.5, 14.5))

    # 14-20 s: cadence lock beat (dots + ECG) over ribbon concept art
    elif t < 21.2:
        im = darken(bg_ribbons, 0.42).convert("RGBA")
        d = ImageDraw.Draw(im)
        for yy in (470, 540, 610):
            for i in range(14):
                x = ((i * 150 + t * 260) % (W + 200)) - 100
                d.ellipse([x - 20, yy - 20, x + 20, yy + 20], fill=CYAN)
        text_c(d, 250, "CADENCE LOCK", 74, ORANGE, bold=True)
        text_c(d, 330, "YOUR STEP RATE", 28, CYAN, bold=True)
        ecg(d, 300, 720, 1320, 200, t, 0.6, ORANGE)
        d.rounded_rectangle([W // 2 - 500, 640, W // 2 + 500, 700], radius=14, fill=(0, 0, 0, 150))
        text_c(d, 670, "The heart-rate signal starts to copy your steps.", 30, GREY, bold=False)
        caption(im, "Most watches never tell you.", fade(t, 15.6, 20.6))

    # 20-28 s: tech grid + app UI
    elif t < 29.2:
        bg = kb(bg_grid, (t - 21.2) / 8.0, zoom=0.06)
        im = bg.convert("RGBA")
        u = ease((t - 21.2) / 0.8)
        text_c(d=ImageDraw.Draw(im), y=150, s="ONE CLEAR SIGNAL", size=40, color=WHITE, bold=True)
        a_check = fade(t, 21.8, 25.6, 0.4)
        a_lock = fade(t, 25.4, 28.6, 0.4)
        paste(im, ui_check, ((W - ui_check.width) / 2, 570 - ui_check.height / 2), a_check)
        paste(im, ui_lock, ((W - ui_lock.width) / 2, 570 - ui_lock.height / 2), a_lock)
        caption(im, "HR Trust Guard: one clear signal — switch to effort.", fade(t, 21.8, 28.6))

    # 28-34 s: split path
    elif t < 35.2:
        bg = kb(bg_split, (t - 29.2) / 6.0, zoom=0.05, pan=(0.05, 0.0))
        im = bg.convert("RGBA")
        d = ImageDraw.Draw(im)
        text_c(d, 190, "IT DOES NOT FIX THE HEART RATE", 42, WHITE, bold=True)
        text_c(d, 258, "IT FIXES THE DECISION", 42, GREEN, bold=True)
        a_c = fade(t, 29.8, 34.6, 0.5)
        a_r = fade(t, 30.0, 34.6, 0.5)
        if a_c > 0:
            d.rounded_rectangle([300, 810, 300 + chase.width + 40, 810 + chase.height], radius=16, fill=(0, 0, 0, 150))
        if a_r > 0:
            d.rounded_rectangle([1230, 270, 1230 + run.width + 40, 270 + run.height + 10], radius=16, fill=(0, 0, 0, 150))
        paste(im, chase, (320, 822), a_c)
        paste(im, run, (1250, 285), a_r)
        caption(im, "It doesn't fix your heart rate. It fixes your decision.", fade(t, 29.8, 34.7))

    # 34-40 s: end card
    else:
        im = end_card.copy()
        a = fade(t, 35.2, 41.5, 0.8)
        if a < 1:
            im = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), im, a)

    return im.convert("RGB")


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    for k in range(N):
        frame_at(k / FPS).save(WORK / f"f{k:04d}.png")
    print("frames", N)

    sr = 44100
    audio = np.zeros(int(sr * DUR), dtype=np.float32)
    for at, freq in ((15.4, 880.0), (25.4, 660.0)):
        i0 = int(at * sr)
        n = int(0.45 * sr)
        tt = np.arange(n) / sr
        env = np.exp(-tt * 9.0)
        tone = (0.18 * np.sin(2 * math.pi * freq * tt) + 0.07 * np.sin(2 * math.pi * freq * 2 * tt)) * env
        end = min(len(audio), i0 + n)
        audio[i0:end] += tone[: end - i0]
    pcm = (np.clip(audio, -0.6, 0.6) * 32767).astype(np.int16)
    with wave.open(str(WORK / "sfx.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())

    out = VIDEO / "HR-Trust-Guard-motion-v2.mp4"
    subprocess.run([
        str(FFMPEG), "-y", "-framerate", str(FPS), "-i", str(WORK / "f%04d.png"),
        "-i", str(WORK / "sfx.wav"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "medium",
        "-c:a", "aac", "-b:a", "96k", "-shortest", "-movflags", "+faststart", str(out),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("saved", out, f"{out.stat().st_size/1024/1024:.2f} MB")


if __name__ == "__main__":
    raise SystemExit(main())
