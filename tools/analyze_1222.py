import sys
from pathlib import Path

ROOT = Path(r"C:\Users\27670\Desktop\运动")
sys.path.insert(0, str(ROOT / "analysis"))
import runlib  # noqa: E402

manual = [126, 126, 132, 132, 138, 132, 138, 144]
overall = 0
rows = []
for name, km_count in (("zepp-1797909204.gpx", 2), ("zepp-1797910080.gpx", 6)):
    act = runlib.load(ROOT / "data/raw" / name)
    times, d, sp, hr, cad, ele = runlib._series(act)
    prev_t = 0
    for km in range(1, km_count + 1):
        idx = next((i for i in range(len(d)) if d[i] >= km * 1000), None)
        if idx is None:
            continue
        split = times[idx] - prev_t
        overall += 1
        m = manual[overall - 1] if overall <= len(manual) else None
        rows.append((overall, hr[idx], cad[idx], m, (hr[idx] - m) if m is not None else None, split))
        prev_t = times[idx]

print("km  watch cad  delta manual diff split_pace")
for n, h, c, m, diff, split in rows:
    ds = f"{diff:+.0f}" if diff is not None else "-"
    print(f"{n}   {h:4.0f} {c:4.0f} {abs(h - c):5.0f} {m if m is not None else '-':>5} {ds:>5} {int(split)//60}:{int(split)%60:02d}")
