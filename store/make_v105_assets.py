"""Build v1.0.5 store / portal screenshots from the owner's device captures.

Inputs (provided 2026-12-23, v1.0.5):
  store/raw-v1.0.5/round-*.png  : 480x480 watch screenshots (transparent circular canvas), Balance 3
  store/raw-v1.0.5/square-*.png : 642x551 Zepp OS Simulator window captures, Cheetah (Square) 390x450

Outputs:
  store/screenshots/*.png        : 360x360 transparent, round UI centred
  store/screenshots-mini/*.png   : same round set (the older duplicate listing dir)
  store/screenshots-square/*.png : 360x360 transparent, square UI (390x450) scaled to height 360, centred
  store/portal/截图1-首页.png, 截图2-锁定.png, 截图3-恢复观察中.png : 480x480 captures
"""
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
STORE = ROOT / "store"
RAW = STORE / "raw-v1.0.5"
STORE_SHOTS = STORE / "screenshots"
MINI_SHOTS = STORE / "screenshots-mini"
SQUARE_SHOTS = STORE / "screenshots-square"
PORTAL = STORE / "portal"

ROUND = [
    ("round-home-live.png", "01-home-live-selected.png"),
    ("round-demo-data-ok.png", "02-demo-data-looks-ok.png"),
    ("round-demo-easy.png", "03-demo-easy-effort.png"),
    ("round-demo-lock.png", "04-demo-lock-hr-may-be-wrong.png"),
    ("round-demo-recovering.png", "05-demo-recovering.png"),
    ("round-live-gps-searching.png", "06-live-gps-searching.png"),
]
SQUARE = [
    ("square-home-live.png", "01-home-live-selected.png"),
    ("square-demo-data-ok.png", "02-demo-data-looks-ok.png"),
    ("square-demo-check-pulse.png", "03-demo-check-pulse.png"),
    ("square-demo-lock.png", "04-lock-hr-may-be-wrong.png"),
    ("square-demo-recovering.png", "05-demo-recovering.png"),
]
# (raw, portal filename)
PORTAL_SHOTS = [
    ("round-home-live.png", "截图1-首页.png"),
    ("round-demo-lock.png", "截图2-锁定.png"),
    ("round-demo-recovering.png", "截图3-恢复观察中.png"),
]


def clean(directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    for p in directory.glob("*.png"):
        p.unlink()


def make_round() -> None:
    for src, dst in ROUND:
        im = Image.open(RAW / src).convert("RGBA")
        if im.size != (480, 480):
            raise SystemExit(f"{src}: expected 480x480, got {im.size}")
        im = im.resize((360, 360), Image.LANCZOS)
        # Watch captures already carry the circular alpha; only add a mask if absent.
        if im.getchannel("A").getextrema()[0] > 0:
            mask = Image.new("L", (360, 360), 0)
            ImageDraw.Draw(mask).ellipse((0, 0, 359, 359), fill=255)
            im.putalpha(mask)
        im.save(STORE_SHOTS / dst)
        im.save(MINI_SHOTS / dst)
        print("round  ", dst, im.size)


def make_square() -> None:
    # Simulator window: screen border is the 390x450 rect at x=126..515, y=78..527 (inclusive).
    # Crop inside the 1 px grey border and scale the 388x448 UI to height 360, centred.
    for src, dst in SQUARE:
        im = Image.open(RAW / src).convert("RGBA")
        if im.size != (642, 551):
            raise SystemExit(f"{src}: unexpected simulator size {im.size}")
        ui = im.crop((127, 79, 515, 527))
        w = round(ui.width * 360 / ui.height)
        ui = ui.resize((w, 360), Image.LANCZOS)
        canvas = Image.new("RGBA", (360, 360), (0, 0, 0, 0))
        canvas.paste(ui, ((360 - w) // 2, 0))
        canvas.save(SQUARE_SHOTS / dst)
        print("square ", dst, canvas.size, "ui width", w)


def make_portal() -> None:
    for src, dst in PORTAL_SHOTS:
        im = Image.open(RAW / src).convert("RGBA")
        im.save(PORTAL / dst)
        print("portal ", dst, im.size)


def main() -> None:
    clean(STORE_SHOTS)
    clean(MINI_SHOTS)
    clean(SQUARE_SHOTS)
    make_round()
    make_square()
    make_portal()


if __name__ == "__main__":
    main()
