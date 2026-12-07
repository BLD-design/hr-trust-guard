"""Generate Zepp App Store assets for HR Trust Guard.

- store/icon-240.png : 240x240 PNG, transparent outside, icon content fills the square,
                       top area kept free (store overlays a "Workout Extension" badge there)
- store/screenshots/*.png : 360x360 PNG, transparent background, app UI centered (round screen)
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"C:\Users\27670\Desktop\运动\zeppos")
STORE = ROOT / "store"
SHOTS = STORE / "screenshots"
SHOTS.mkdir(parents=True, exist_ok=True)

FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"


def make_icon() -> None:
    size = 240
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, size - 1, size - 1], radius=52, fill=(15, 27, 36, 255))
    pts = [(30, 136), (66, 136), (82, 136), (96, 110), (112, 164), (130, 102), (148, 136), (208, 136)]
    d.line(pts, fill=(255, 163, 26, 255), width=8, joint="curve")
    d.text((120, 96), "HR", font=ImageFont.truetype(FONT_BOLD, 88), fill=(255, 255, 255, 255), anchor="mm")
    d.text((120, 196), "TRUST GUARD", font=ImageFont.truetype(FONT_REG, 21), fill=(154, 165, 173, 255), anchor="mm")
    im.save(STORE / "icon-240.png")
    print("icon-240.png", im.size)


def make_screenshots() -> None:
    # raw simulator captures (simulator window, 642x537)
    src = STORE / "raw-sim"
    mapping = {
        "ok.png": "01-data-looks-ok.png",
        "check.png": "02-check-pulse.png",
        "lock.png": "03-hr-may-be-wrong.png",
        "lock2.png": "04-lock-lock-timer.png",
    }
    crop = (81, 58, 560, 537)  # circular watch screen in the simulator window
    for name, out_name in mapping.items():
        p = src / name
        if not p.exists():
            print("missing", p)
            continue
        ui = Image.open(p).convert("RGBA").crop(crop).resize((360, 360), Image.LANCZOS)
        mask = Image.new("L", (360, 360), 0)
        ImageDraw.Draw(mask).ellipse([0, 0, 359, 359], fill=255)
        canvas = Image.new("RGBA", (360, 360), (0, 0, 0, 0))
        canvas.paste(ui, (0, 0), mask)
        canvas.save(SHOTS / out_name)
        print("screenshot", out_name, canvas.size, "alpha", canvas.getchannel("A").getbbox())


if __name__ == "__main__":
    make_icon()
    make_screenshots()
