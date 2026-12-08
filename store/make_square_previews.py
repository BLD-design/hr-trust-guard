from pathlib import Path

from PIL import Image

base = Path(r"C:\Users\27670\.dsh\attachments\v1\objects")
store = Path(r"C:\Users\27670\Desktop\运动\zeppos\store")
out = store / "screenshots-square"
out.mkdir(parents=True, exist_ok=True)

items = [
    ("29c8bf837aa395a349970cc880c5e3ca344d6f927ba86147cdaf955b456238f6", "01-home-demo-selected.png"),
    ("4ef28d7a1645b8f516fd1dbb20588ab70bb00c05067fd320c1b66519570adbc8", "02-demo-data-looks-ok.png"),
    ("18345f47d92a8aceab63dd33803d60bdecde14b73fc1c7873249626f3c6a2062", "03-demo-check-pulse.png"),
    ("b34a1373789f81749ef9f32b22b50a403f9b79f80e896707cba3c0f273357a22", "04-lock-hr-may-be-wrong.png"),
]


def content_box(im: Image.Image):
    """Bounding box of the dark app area inside the simulator window."""
    g = im.convert("L")
    w, h = g.size
    px = g.load()
    cols = [x for x in range(w) if sum(px[x, y] for y in range(20, h - 5)) / (h - 25) < 30]
    rows = [y for y in range(h) if sum(px[x, y] for x in range(10, w - 10)) / (w - 20) < 30]
    return min(cols), min(rows), max(cols) + 1, max(rows) + 1


for sha, name in items:
    im = Image.open(base / sha[:2] / sha).convert("RGBA")
    box = content_box(im)
    ui = im.crop(box)
    # square-screen preview: height fills 360, equal left/right margins
    scale = 360.0 / ui.height
    w = int(round(ui.width * scale))
    ui = ui.resize((w, 360), Image.LANCZOS)
    canvas = Image.new("RGBA", (360, 360), (0, 0, 0, 0))
    canvas.paste(ui, ((360 - w) // 2, 0))
    canvas.save(out / name)
    print(name, "crop", box, "-> ui", (w, 360))
