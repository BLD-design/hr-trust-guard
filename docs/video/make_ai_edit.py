"""Composite the recovered AI backgrounds with our own overlays/captions.

Output: docs/video/HR-Trust-Guard-AI-cut.mp4 (1920x1080, 24 fps, <= 20 MB)
"""

import math
import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"C:\Users\27670\Desktop\运动\zeppos")
VIDEO = ROOT / "docs" / "video"
WORK = ROOT / "tools" / ".frames" / "ai-build"
SRC = Path(r"C:\Users\27670\Desktop\HR-Trust-Guard-视频素材\AI版-素材")
ASSETS = VIDEO / "ai-assets"
FFMPEG = ROOT / "tools" / ".deps" / "imageio_ffmpeg" / "binaries" / "ffmpeg-win-x86_64-v9.0.2.exe"

W, H, FPS = 1920, 1080, 24
DUR = 38.0
N = int(DUR * FPS)
BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
REG = r"C:\Windows\Fonts\segoeui.ttf"


def fnt(path, size):
    return ImageFont.truetype(path, size)


def cover(im: Image.Image) -> Image.Image:
    """resize/crop to 1920x1080 fill."""
    im = im.convert("RGB")
    scale = max(W / im.width, H / im.height)
    nw, nh = int(im.width * scale + 0.5), int(im.height * scale + 0.5)
    im = im.resize((nw, nh), Image.LANCZOS)
    x = (nw - W) // 2
    y = (nh - H) // 2
    return im.crop((x, y, x + W, y + H))


def ken_burns(base: Image.Image, t: float, zoom: float = 0.07, pan=(0.0, 0.0)) -> Image.Image:
    z = 1.0 + zoom * t
    cw, ch = int(W / z), int(H / z)
    cx = int((W - cw) / 2 + pan[0] * (W - cw) * t)
    cy = int((H - ch) / 2 + pan[1] * (H - ch) * t)
    return base.crop((cx, cy, cx + cw, cy + ch)).resize((W, H), Image.LANCZOS)


def fade(t, a, b, dur=0.5):
    if t < a:
        return 0.0
    if t < a + dur:
        return (t - a) / dur
    if t > b:
        return 0.0
    if t > b - dur:
        return max(0.0, (b - t) / dur)
    return 1.0


def paste(base: Image.Image, img: Image.Image, box, alpha: float):
    if alpha <= 0:
        return
    layer = img.copy()
    if alpha < 1:
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
    base.alpha_composite(layer, (int(box[0]), int(box[1])))


def draw_caption(im: Image.Image, text: str, alpha: float):
    if alpha <= 0:
        return
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = fnt(REG, 40)
    tw = d.textlength(text, font=f)
    pad = 34
    x0 = (W - tw) / 2 - pad
    y0 = H - 130
    d.rounded_rectangle([x0, y0, x0 + tw + pad * 2, y0 + 78], radius=18, fill=(0, 0, 0, 200))
    d.text((W // 2, H - 91), text, font=f, fill=(245, 247, 249, 255), anchor="mm")
    layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
    im.alpha_composite(layer)


# ---------- backgrounds ----------
bgs = {
    "track": cover(Image.open(SRC / "ai-bg-01-frozen-track.png")),
    "grid": cover(Image.open(SRC / "ai-bg-03-tech-grid.png")),
    "split": cover(Image.open(SRC / "ai-bg-04-split-path.png")),
    "end": Image.open(ASSETS / "end-card.png").convert("RGBA"),
}
v2_dir = WORK / "bg2"
if not (v2_dir / "f0001.png").exists():
    v2_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run([
        str(FFMPEG), "-y", "-i", str(SRC / "ai-bg-02-two-lines.mp4"),
        "-vf", "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=24",
        str(v2_dir / "f%04d.png"),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
v2_frames = sorted(v2_dir.glob("f*.png"))

# ---------- overlays ----------
def load(name, width):
    im = Image.open(ASSETS / name).convert("RGBA")
    h = int(im.height * width / im.width)
    return im.resize((width, h), Image.LANCZOS)


bpm = load("bpm-169.png", 760)
logo = load("logo-wordmark.png", 560)
chart = Image.open(ASSETS / "chart-hr-cadence-transparent.png").convert("RGBA")
cadlock = load("label-cadence-lock.png", 860)
chase = load("label-chase-number.png", 620)
run = load("label-run-by-feel.png", 560)
ui_check = load("ui-check-pulse-1000.png", 760)
ui_lock = load("ui-lock-1000.png", 760)

CAP = {
    0: "Winter. Your pace is easy (6:30), but your heart rate says 169.",
    1: "Your watch is lying. It's a PPG cadence lock.",
    2: "Meet HR Trust Guard: one clear, stable signal.",
    3: "It doesn't fix the heart rate. It fixes the decision.",
}

# ---------- render ----------
frames_dir = WORK / "frames"
frames_dir.mkdir(parents=True, exist_ok=True)

for k in range(N):
    t = k / FPS
    if t < 8.0:  # 1 frozen track
        seg, local = 0, t / 8.0
        bg = ken_burns(bgs["track"], local, zoom=0.08)
        im = bg.convert("RGBA")
        paste(im, bpm, ((W - bpm.width) / 2, 330), fade(t, 0.6, 7.4))
        paste(im, logo, ((W - logo.width) / 2, 120), 0.85 * fade(t, 0.4, 7.6))
        draw_caption(im, CAP[0], fade(t, 1.0, 7.6))
    elif t < 16.0:  # 2 two lines
        seg, local = 1, (t - 8.0) / 8.0
        idx = min(len(v2_frames) - 1, int(local * len(v2_frames)))
        im = Image.open(v2_frames[idx]).convert("RGBA")
        paste(im, chart, (0, 0), 0.85 * fade(t, 8.4, 15.6))
        paste(im, cadlock, ((W - cadlock.width) / 2, 300), fade(t, 10.5, 15.4, 0.4))
        draw_caption(im, CAP[1], fade(t, 8.6, 15.7))
    elif t < 26.0:  # 3 tech grid + app
        seg, local = 2, (t - 16.0) / 10.0
        bg = ken_burns(bgs["grid"], local, zoom=0.06)
        im = bg.convert("RGBA")
        a_check = fade(t, 16.6, 21.2, 0.5)
        a_lock = fade(t, 20.8, 25.6, 0.5)
        paste(im, ui_check, ((W - ui_check.width) / 2, 540 - ui_check.height / 2), a_check)
        paste(im, ui_lock, ((W - ui_lock.width) / 2, 540 - ui_lock.height / 2), a_lock)
        draw_caption(im, CAP[2], fade(t, 17.0, 25.7))
    elif t < 32.0:  # 4 split path
        seg, local = 3, (t - 26.0) / 6.0
        bg = ken_burns(bgs["split"], local, zoom=0.05, pan=(0.05, 0.0))
        im = bg.convert("RGBA")
        paste(im, chase, (380, 700), fade(t, 26.6, 31.6, 0.5))
        paste(im, run, (1250, 330), fade(t, 26.8, 31.6, 0.5))
        draw_caption(im, CAP[3], fade(t, 26.8, 31.7))
    else:  # 5 end card
        im = bgs["end"].copy()
        a = fade(t, 32.0, 38.5, 0.8)
        if a < 1:
            black = Image.new("RGBA", (W, H), (6, 10, 14, 255))
            black.alpha_composite(im)
            im = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), im, a)
    im.convert("RGB").save(frames_dir / f"f{k:04d}.png")

print("frames:", N)

# ---------- soft SFX (two dings) ----------
sr = 44100
audio = np.zeros(int(sr * DUR), dtype=np.float32)
for at, freq in ((10.5, 880.0), (20.9, 660.0)):
    i0 = int(at * sr)
    n = int(0.5 * sr)
    tt = np.arange(n) / sr
    env = np.exp(-tt * 8.0)
    tone = (0.20 * np.sin(2 * math.pi * freq * tt) + 0.08 * np.sin(2 * math.pi * freq * 2 * tt)) * env
    end = min(len(audio), i0 + n)
    audio[i0:end] += tone[: end - i0]
audio = np.clip(audio, -0.6, 0.6)
pcm = (audio * 32767).astype(np.int16)
with wave.open(str(WORK / "sfx.wav"), "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes(pcm.tobytes())

# ---------- encode ----------
out = VIDEO / "HR-Trust-Guard-AI-cut.mp4"
subprocess.run([
    str(FFMPEG), "-y", "-framerate", str(FPS), "-i", str(frames_dir / "f%04d.png"),
    "-i", str(WORK / "sfx.wav"),
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "medium",
    "-c:a", "aac", "-b:a", "96k", "-shortest", "-movflags", "+faststart", str(out),
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("saved", out, f"{out.stat().st_size/1024/1024:.2f} MB", f"{DUR:.0f}s")
