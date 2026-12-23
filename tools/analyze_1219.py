import sys
from pathlib import Path

ROOT = Path(r"C:\Users\27670\Desktop\运动")
sys.path.insert(0, str(ROOT / "analysis"))
import runlib  # noqa: E402

act = runlib.load(ROOT / "data/raw/zepp-1797669380.gpx")
times, d, sp, hr, cad, ele = runlib._series(act)
manual = [132, 126, 132, 138, 132, 132, 138]
print("km  watch cad  delta manual diff split_pace")
prev_t = 0
for km in range(1, 8):
    idx = next((i for i in range(len(d)) if d[i] >= km * 1000), None)
    if idx is None:
        continue
    split = times[idx] - prev_t
    m = manual[km - 1] if km <= len(manual) else None
    diff = f"{hr[idx] - m:+.0f}" if m is not None else "-"
    print(f"{km}   {hr[idx]:4.0f} {cad[idx]:4.0f} {abs(hr[idx] - cad[idx]):5.0f} {m if m is not None else '-':>5} {diff:>5} {int(split)//60}:{int(split)%60:02d}")
    prev_t = times[idx]
