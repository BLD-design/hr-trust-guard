from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

root = Path(r"C:\Users\27670\Desktop\运动\zeppos")
out = root / "store" / "portal"
out.mkdir(parents=True, exist_ok=True)

# --- CLI output screenshot (text lines + QR) ---
qr = Image.open(root / "docs" / "preview_portal_balance3_qr.png").convert("RGB")
qr_w = 360
qr = qr.resize((qr_w, int(qr.height * qr_w / qr.width)), Image.LANCZOS)

W = 760
lines = [
    ('PS C:\\...\\heartguard-mini> zeus preview -t "Amazfit Balance 3"', (200, 200, 200)),
    ("", (0, 0, 0)),
    ("[HR Trust Guard - 1.0.0]", (120, 220, 255)),
    ("Supported device: Amazfit Balance 3", (120, 220, 255)),
    ("[OK] This QR code will expire on 2026-12-15 17:01:09.", (140, 220, 120)),
    ("", (0, 0, 0)),
]
font = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", 20)
line_h = 30
H = 40 + line_h * len(lines) + qr.height + 40
im = Image.new("RGB", (W, H), (12, 12, 12))
d = ImageDraw.Draw(im)
y = 24
for text, color in lines:
    if text:
        d.text((24, y), text, font=font, fill=color)
    y += line_h
im.paste(qr, ((W - qr.width) // 2, y))
path = out / "Balance3-二维码CLI截图.png"
im.save(path)
print("saved", path, im.size)

# --- portal screenshots (480 watch captures) ---
base = Path(r"C:\Users\27670\.dsh\attachments\v1\objects")
shots = [
    ("bf385a981f68be2e8bf637039189a7074ddedcebb739474dc978b52fef720994", "截图1-首页.png"),
    ("6e79b847e82d11c3abc0fcd7929da0efaaf75e632736065d5147acd8c1b745c2", "截图2-锁定.png"),
]
for sha, name in shots:
    im = Image.open(base / sha[:2] / sha).convert("RGB")
    im.save(out / name)
    print("saved", name, im.size)

# --- portal intro text (EN + zh-CN) ---
en = """Optical heart-rate sensors can lock onto your cadence during cold or high-cadence runs: the watch shows a heart rate that is actually your step rate. This "cadence lock" silently ruins training data - easy runs look like hard efforts, heart-rate-based plans stop making sense, and runners end up chasing numbers instead of listening to their body.

HR Trust Guard does not try to correct your heart rate. It gives the runner a clear, stable trust signal: when heart rate keeps mirroring cadence while pace says otherwise, the app hides the heart-rate number and tells you to switch to effort. The alert is confirmed over 10-15 seconds and latched for at least 2 minutes, so it does not flicker. When opened outside a workout it replays a real winter run (clearly labelled DEMO) so the states can be inspected.

Not a medical device."""
cn = """光电心率在低温或高步频跑步时可能锁到步频上：手表显示的数字看着是心率，实际接近步频。这种"踏频锁"会悄悄污染训练数据——轻松跑变成高强度，以心率为基础的训练计划失真，跑者开始追数字而不是听身体。

HR Trust Guard 不试图修正心率，而是给跑者一个清晰、稳定的信任信号：当心率持续贴近步频、而配速不支持这个心率时，应用隐藏心率数字，提示切换到体感。警报经过 10–15 秒确认、至少锁定 2 分钟，不会来回闪烁。非运动状态下打开会回放一次真实冬跑（明确标注 DEMO），方便查看各个状态。

非医疗设备。"""
(out / "应用简介-EN.txt").write_text(en, encoding="utf-8")
(out / "应用简介-中文.txt").write_text(cn, encoding="utf-8")
print("saved intro texts")
