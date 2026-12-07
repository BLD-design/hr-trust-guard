"""把 zeus preview 的终端输出（含二维码）转成可扫描的 PNG。

用法: python zeppos/tools/qr_log_to_png.py <preview.log(UTF-16)> [输出.png]
"""

import sys
from pathlib import Path

from PIL import Image

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    log = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else log.with_suffix(".png")

    raw = log.read_bytes()
    for enc in ("utf-16", "utf-8", "gbk"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise SystemExit("cannot decode log")

    lines = text.splitlines()
    info = [ln for ln in lines if ("HR Trust Guard" in ln and "-" in ln) or "Supported device" in ln or "expire" in ln]
    print("info:")
    for ln in info:
        print(" ", ln)

    qr_lines = []
    inside = False
    for ln in lines:
        s = ln.rstrip()
        if s and all(ch in "▄▀█ " for ch in s) and len(s) > 20:
            qr_lines.append(s)
            inside = True
        elif inside:
            break
    if not qr_lines:
        print("no QR block found")
        return 2

    w = max(len(s) for s in qr_lines)
    h = len(qr_lines) * 2
    scale, quiet = 12, 4
    img = Image.new("RGB", ((w + quiet * 2) * scale, (h + quiet * 2) * scale), "white")
    px = img.load()
    for row, s in enumerate(qr_lines):
        s = s.ljust(w)
        for col, ch in enumerate(s):
            for dy, dark in ((0, ch in "▀█"), (1, ch in "▄█")):
                if not dark:
                    continue
                y = (row * 2 + dy + quiet) * scale
                x = (col + quiet) * scale
                for yy in range(y, y + scale):
                    for xx in range(x, x + scale):
                        px[xx, yy] = (0, 0, 0)
    img.save(out)
    print("saved:", out, img.size)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
