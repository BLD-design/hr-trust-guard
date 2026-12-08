from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

root = Path(r"C:\Users\27670\Desktop\运动\zeppos")
out = root / "docs" / "video"
out.mkdir(parents=True, exist_ok=True)

BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
REG = r"C:\Windows\Fonts\segoeui.ttf"
W, H = 1920, 1080


def centered(d, y, text, size, color, bold=True):
    f = ImageFont.truetype(BOLD if bold else REG, size)
    d.text((W // 2, y), text, font=f, fill=color, anchor="mm")


# title card
im = Image.new("RGB", (W, H), (6, 10, 14))
d = ImageDraw.Draw(im)
centered(d, 420, "HR TRUST GUARD", 86, (255, 255, 255))
centered(d, 530, "A trust signal for optical heart rate", 40, (200, 205, 210), bold=False)
d.rectangle([W // 2 - 70, 610, W // 2 + 70, 616], fill=(255, 163, 26))
centered(d, 680, "2026 Zepp OS Global Online Hackathon", 26, (140, 150, 160), bold=False)
im.save(out / "title-card.png")
print("title-card.png")

# end card
im = Image.new("RGB", (W, H), (6, 10, 14))
d = ImageDraw.Draw(im)
centered(d, 430, "HR TRUST GUARD", 70, (255, 255, 255))
centered(d, 545, "Run by feel.", 54, (126, 211, 33))
centered(d, 660, "github.com/BLD-design/hr-trust-guard", 28, (140, 150, 160), bold=False)
centered(d, 730, "Not a medical device.", 22, (110, 118, 126), bold=False)
im.save(out / "end-card.png")
print("end-card.png")

# data segment label card (optional lower third background)
im = Image.new("RGB", (W, 260), (6, 10, 14))
d = ImageDraw.Draw(im)
centered(d, 130, "DEMO · REAL RUN REPLAY", 54, (102, 204, 255))
im.save(out / "demo-label.png")
print("demo-label.png")
