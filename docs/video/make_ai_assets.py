"""Build reference/overlay assets for the AI video tool (shot 1-4)."""

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(r"C:\Users\27670\Desktop\运动\zeppos")
OUT = ROOT / "docs" / "video" / "ai-assets"
OUT.mkdir(parents=True, exist_ok=True)

BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
REG = r"C:\Windows\Fonts\segoeui.ttf"
MONO = r"C:\Windows\Fonts\consola.ttf"

ORANGE = (255, 163, 26, 255)
CYAN = (102, 204, 255, 255)
GREEN = (126, 211, 33, 255)
WHITE = (245, 247, 249, 255)
GREY = (150, 160, 170, 255)


def f(path, size):
    return ImageFont.truetype(path, size)


def transparent(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


# ---------- 1. big 169 bpm overlay ----------
im = transparent(900, 420)
d = ImageDraw.Draw(im)
d.text((450, 150), "169", font=f(BOLD, 260), fill=WHITE, anchor="mm")
d.text((450, 340), "bpm", font=f(REG, 64), fill=GREY, anchor="mm")
im.save(OUT / "bpm-169.png")

# ---------- 2. labels ----------
def label(text, color, size, name, pad=30):
    fnt = f(BOLD, size)
    tmp = ImageDraw.Draw(transparent(10, 10))
    w = int(tmp.textlength(text, font=fnt)) + pad * 2
    h = size + pad * 2
    im = transparent(w, h)
    ImageDraw.Draw(im).text((w // 2, h // 2), text, font=fnt, fill=color, anchor="mm")
    im.save(OUT / name)


label("CADENCE LOCK", ORANGE, 84, "label-cadence-lock.png")
label("RUN BY FEEL", GREEN, 72, "label-run-by-feel.png")
label("CHASE THE NUMBER", GREY, 72, "label-chase-number.png")
label("HR TRUST GUARD", WHITE, 90, "logo-wordmark.png")

# ---------- 3. real data chart (2026-12-08 run) ----------
sys.path.insert(0, str(ROOT.parent / "analysis"))
import runlib  # noqa: E402

act = runlib.load(ROOT.parent / "data" / "raw" / "zepp-1796696090.gpx")
times, dist, sp, hr, cad, ele = runlib._series(act)
xs, hrv, cav = [], [], []
last_cad = None
for i in range(0, len(times), 15):
    t = times[i]
    if not (300 <= t <= 2350) or not hr[i]:
        continue
    c = cad[i]
    if c is not None and 150 <= c <= 195:
        last_cad = c
    elif last_cad is None:
        continue
    xs.append(t)
    hrv.append(hr[i])
    cav.append(last_cad if c is None or not (150 <= c <= 195) else c)
# smooth both series a little for a clean motion-graphic look
def smooth(v, k=5):
    out = []
    for i in range(len(v)):
        seg = v[max(0, i - k):i + k + 1]
        out.append(sum(seg) / len(seg))
    return out
hrv = smooth(hrv)
cav = smooth(cav)
if not xs:
    raise SystemExit("no data")

W, H = 1920, 1080
pad_l, pad_r, pad_t, pad_b = 240, 200, 240, 220
plot_w, plot_h = W - pad_l - pad_r, H - pad_t - pad_b
hr_min, hr_max = 115, 185
cad_min, cad_max = 145, 195
t0, t1 = xs[0], xs[-1]


def sx(t):
    return pad_l + (t - t0) / max(1, (t1 - t0)) * plot_w


def sy_hr(v):
    return pad_t + (hr_max - v) / (hr_max - hr_min) * plot_h


def sy_cad(v):
    return pad_t + (cad_max - v) / (cad_max - cad_min) * plot_h


def base(with_bg: bool) -> Image.Image:
    im = Image.new("RGBA", (W, H), (8, 12, 17, 255) if with_bg else (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if with_bg:
        for gx in range(pad_l, W - pad_r + 1, 120):
            d.line([(gx, pad_t), (gx, H - pad_b)], fill=(22, 30, 38, 255), width=2)
        for gy in range(pad_t, H - pad_b + 1, 90):
            d.line([(pad_l, gy), (W - pad_r, gy)], fill=(22, 30, 38, 255), width=2)
    return im


def draw_lines(with_bg: bool, glow: bool) -> Image.Image:
    im = base(with_bg)
    layer = transparent(W, H)
    ld = ImageDraw.Draw(layer)
    hr_pts = [(sx(t), sy_hr(v)) for t, v in zip(xs, hrv)]
    cad_pts = [(sx(t), sy_cad(v)) for t, v in zip(xs, cav)]
    ld.line(hr_pts, fill=ORANGE, width=7, joint="curve")
    ld.line(cad_pts, fill=CYAN, width=7, joint="curve")
    if glow:
        g = layer.filter(ImageFilter.GaussianBlur(14))
        im.alpha_composite(g)
    im.alpha_composite(layer)
    return im


draw_lines(True, True).save(OUT / "chart-hr-cadence.png")
draw_lines(False, True).save(OUT / "chart-hr-cadence-transparent.png")

# ---------- 4. real UI frames as large transparent circles ----------
gif = Image.open(ROOT / "store" / "demo-webp" / "HR-Trust-Guard-demo.gif")
for idx, name in ((5, "ui-check-pulse-1000.png"), (7, "ui-lock-1000.png")):
    gif.seek(idx)
    im = gif.convert("RGBA").resize((1000, 1000))
    mask = Image.new("L", (1000, 1000), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, 999, 999], fill=255)
    im.putalpha(mask)
    im.save(OUT / name)

# ---------- 5. algorithm diagram ----------
im = transparent(W, H)
d = ImageDraw.Draw(im)
boxes = [
    ("HEART RATE", 150, 380, 420, 520, ORANGE),
    ("CADENCE", 150, 560, 420, 700, CYAN),
    ("PACE", 150, 740, 420, 880, GREY),
    ("STATE MACHINE\n+ HYSTERESIS", 760, 500, 1180, 760, (60, 80, 96, 255)),
    ("TRUST SIGNAL", 1480, 570, 1800, 690, GREEN),
]
for text, x0, y0, x1, y1, col in boxes:
    d.rounded_rectangle([x0, y0, x1, y1], radius=26, outline=col, width=5)
    lines = text.split("\n")
    cy = (y0 + y1) // 2 - (len(lines) - 1) * 22
    for i, ln in enumerate(lines):
        d.text(((x0 + x1) // 2, cy + i * 44), ln, font=f(BOLD, 34), fill=WHITE, anchor="mm")
for y in (450, 630, 810):
    d.line([(420, y), (760, 630)], fill=(70, 90, 108, 255), width=4)
d.line([(1180, 630), (1480, 630)], fill=(70, 90, 108, 255), width=4)
im.save(OUT / "algorithm-diagram.png")

# ---------- 6. real code snippet ----------
src = (ROOT / "heartguard-mini" / "page" / "gt" / "home" / "index.page.js").read_text(encoding="utf-8")
start = src.index("  HR_S: 150,")
snippet = src[start:start + 420].splitlines()[:16]
im = transparent(1500, 40 * len(snippet) + 60)
d = ImageDraw.Draw(im)
for i, ln in enumerate(snippet):
    d.text((30, 30 + i * 40), ln.rstrip(), font=f(MONO, 26), fill=(200, 210, 220, 255))
im.save(OUT / "code-snippet.png")

print("AI assets written:", len(list(OUT.glob("*.png"))), "files")
