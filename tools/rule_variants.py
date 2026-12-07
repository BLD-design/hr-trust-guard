"""比较几个更严格候选规则的误报率。

C: |HR-cad| <= 6  且 HR >= 160，持续 >= 30s
D: |HR-cad| <= 12 且 HR >= 160 且 pace >= 5'40"/km，持续 >= 30s
E: |HR-cad| <= 8  且 HR >= 158 且 pace >= 5'30"/km，持续 >= 45s
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(r"C:\Users\27670\Desktop\运动\analysis")))
import runlib  # noqa: E402

RAW = Path(r"C:\Users\27670\Desktop\运动\data\raw")


def run_rule(pred, min_hold):
    count = 0
    hold = 0
    for ok in pred:
        if ok:
            hold += 1
            if hold >= min_hold:
                count += 1
        else:
            hold = 0
    return count


def check(gpx):
    act = runlib.load(gpx)
    times, d, sp, hr, cad, ele = runlib._series(act)
    if len(times) < 300:
        return None
    cur = None
    speeds = []
    for s in sp:
        v = s if (s and s > 0.3) else None
        cur = v if (v is not None and cur is None) else (cur * 0.95 + v * 0.05 if (v is not None and cur is not None) else cur)
        speeds.append(cur)
    rows = []
    for i, t in enumerate(times):
        h, c, v = hr[i], cad[i], speeds[i]
        if not (h and c and v):
            rows.append((None, None, None))
        else:
            rows.append((h, c, 1000.0 / v))
    m = runlib.compute_metrics(act, {"max_hr": 195, "rest_hr": 48, "sex": "male"})
    info = {
        "date": m["start"].astimezone(runlib.LOCAL_TZ).strftime("%Y-%m-%d"),
        "avg_hr": round(m["avg_hr"]) if m["avg_hr"] else None,
        "dur": round(times[-1] / 60),
        "lock_pct": round(m["cadence_lock_pct"], 1) if m.get("cadence_lock_pct") is not None else None,
    }
    good = [(h, c, p) for h, c, p in rows if h and c and p]
    C = run_rule([abs(h - c) <= 6 and h >= 160 for h, c, p in good], 30)
    D = run_rule([abs(h - c) <= 12 and h >= 160 and p >= 340 for h, c, p in good], 30)
    E = run_rule([abs(h - c) <= 8 and h >= 158 and p >= 330 for h, c, p in good], 45)
    info.update({"C": C, "D": D, "E": E})
    return info


def main() -> int:
    rows = [r for p in sorted(RAW.glob("zepp-*.gpx")) if (r := check(p))]
    print(f"runs: {len(rows)}")
    for k in ("C", "D", "E"):
        trig = [r for r in rows if r[k] > 0]
        clean = [r for r in rows if (r["avg_hr"] or 0) < 150]
        clean_trig = [r for r in clean if r[k] > 0]
        print(f"\n{k}: triggered {len(trig)}/{len(rows)} runs; easy(avgHR<150): {len(clean_trig)}/{len(clean)}")
        for r in sorted(trig, key=lambda x: -x[k])[:8]:
            print(f"   {r['date']} {r['dur']}m HR{r['avg_hr']} lock%{r['lock_pct']} -> {k}={r[k]} ticks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
