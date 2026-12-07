"""用 2026-12-07 真实跑步数据生成 DEMO 回放数据。

每 5 秒一个样本，截取第 4–40 分钟（覆盖多个锁频事件），供演示回放使用。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(r"C:\Users\27670\Desktop\运动\analysis")))
import runlib  # noqa: E402

GPX = Path(r"C:\Users\27670\Desktop\运动\data\raw\zepp-1796617866.gpx")
OUT = Path(r"C:\Users\27670\Desktop\运动\zeppos\heartguard\data-widget\common\demo_data.js")

START_S = 0
END_S = 2400


def main() -> int:
    act = runlib.load(GPX)
    times, d, sp, hr, cad, ele = runlib._series(act)
    cur = None
    speeds = []
    for s in sp:
        v = s if (s and s > 0.3) else None
        cur = v if (v is not None and cur is None) else (
            cur * 0.95 + v * 0.05 if (v is not None and cur is not None) else cur)
        speeds.append(cur)

    rows = []
    last = -999
    for i, t in enumerate(times):
        if t - last < 5:
            continue
        h, c, v = hr[i], cad[i], speeds[i]
        if not (h and c and v):
            last = t
            continue
        if START_S <= t <= END_S:
            rows.append([int(t), int(round(h, 0)), int(round(c, 0)), round(v, 2)])
        last = t

    pts = ",\n  ".join("[" + ",".join(str(x) for x in r) + "]" for r in rows)
    text = (
        "// Auto-generated from a real winter run (2026-12-07, 7.14 km, about -10 C).\n"
        "// Format: [t_seconds, heart_rate, cadence, speed_mps], sampled every 5 s,\n"
        "// clipped to minutes 0-40 of the run; the demo player starts at minute 4. Used only by the DEMO replay mode.\n"
        "export const DEMO = [\n  " + pts + "\n];\n"
    )
    OUT.write_text(text, encoding="utf-8")
    print("samples:", len(rows), "range:", rows[0][0], "-", rows[-1][0], "s ->", OUT, len(text), "bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
