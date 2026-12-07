from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

base = Path(r"C:\Users\27670\.dsh\attachments\v1\objects")
store = Path(r"C:\Users\27670\Desktop\运动\zeppos\store")
out = store / "screenshots-mini"
out.mkdir(parents=True, exist_ok=True)

items = [
    ("1796650952200.png", "bf385a981f68be2e8bf637039189a7074ddedcebb739474dc978b52fef720994", "01-home-demo-selected.png"),
    ("1796650948538.png", "24e036471dc1bd3717fa5fcba0b81847c38182164f2094d71f6c427fa1cc13d5", "02-home-live-selected.png"),
    ("1796650592182.png", "d780ec73b30f35b178a1ea5f0a5df3a58522ec782409087deaaa94b042460d0b", "03-demo-data-ok.png"),
    ("1796650597358.png", "6e79b847e82d11c3abc0fcd7929da0efaaf75e632736065d5147acd8c1b745c2", "04-lock-hr-may-be-wrong.png"),
    ("1796650606279.png", "2cb78e27637ff9e9edcabf33ae35a08dd0f3e2badf8c5dd4363ecf9bc6db0cf5", "05-live-mode.png"),
]

for _name, sha, fname in items:
    src = base / sha[:2] / sha
    im = Image.open(src).convert("RGBA")
    side = min(im.size)
    left = (im.width - side) // 2
    top = (im.height - side) // 2
    im = im.crop((left, top, left + side, top + side)).resize((360, 360), Image.LANCZOS)
    mask = Image.new("L", (360, 360), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, 359, 359], fill=255)
    canvas = Image.new("RGBA", (360, 360), (0, 0, 0, 0))
    canvas.paste(im, (0, 0), mask)
    canvas.save(out / fname)
    print("saved", fname)

# contact sheet: extension (left) vs mini app (right)
font = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 20)
sheet = Image.new("RGB", (4 * 260 + 20, 330), (18, 18, 18))
d = ImageDraw.Draw(sheet)
pairs = [
    (store / "screenshots" / "01-data-looks-ok.png", store / "screenshots-mini" / "03-demo-data-ok.png"),
    (store / "screenshots" / "03-hr-may-be-wrong.png", store / "screenshots-mini" / "04-lock-hr-may-be-wrong.png"),
]
d.text((10, 4), "EXTENSION (old)", font=font, fill=(255, 200, 80))
d.text((2 * 260 + 10, 4), "MINI APP (new)", font=font, fill=(120, 220, 255))
for i, (a, b) in enumerate(pairs):
    for j, p in enumerate((a, b)):
        im = Image.open(p).convert("RGBA").resize((240, 240), Image.LANCZOS)
        bg = Image.new("RGB", (240, 240), (55, 55, 55))
        bg.paste(im, (0, 0), im)
        sheet.paste(bg, (10 + i * 260, 40))
        sheet.paste(bg, (10 + (i + 2) * 260, 40))
    d.text((10 + 260 * 2, 300), " ", font=font)
sheet.save(store / "compare-old-vs-new.png")
print("saved compare sheet")
