from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"C:\Users\27670\Desktop\运动\zeppos")
STORE = ROOT / "store"
FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"


def draw_icon(size: int) -> Image.Image:
    """Circular icon: transparent outside the circle, same artwork as the app icon."""
    scale = size / 240.0
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # dark navy disc, 4 px transparent safe margin at this 240 design size
    m = int(round(4 * scale))
    d.ellipse([m, m, size - 1 - m, size - 1 - m], fill=(15, 27, 36, 255))
    # ECG waveform (orange)
    pts = [(30, 136), (66, 136), (82, 136), (96, 110), (112, 164), (130, 102), (148, 136), (208, 136)]
    pts = [(int(x * scale), int(y * scale)) for x, y in pts]
    d.line(pts, fill=(255, 163, 26, 255), width=max(2, int(8 * scale)), joint="curve")
    # "HR"
    f_hr = ImageFont.truetype(FONT_BOLD, max(10, int(88 * scale)))
    d.text((int(120 * scale), int(96 * scale)), "HR", font=f_hr, fill=(255, 255, 255, 255), anchor="mm")
    # "TRUST GUARD"
    f_sub = ImageFont.truetype(FONT_REG, max(6, int(21 * scale)))
    d.text((int(120 * scale), int(196 * scale)), "TRUST GUARD", font=f_sub, fill=(154, 165, 173, 255), anchor="mm")
    return im


# store icon 240
icon240 = draw_icon(240)
icon240.save(STORE / "icon-240.png")
print("store/icon-240.png", icon240.size)

# package icons (both projects), 248 px like before
for proj in ("heartguard", "heartguard-mini"):
    for target in ("gt.r", "gt.s"):
        out = ROOT / proj / "assets" / target / "icon.png"
        draw_icon(248).save(out)
        print(out.relative_to(ROOT))
