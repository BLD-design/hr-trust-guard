"""快速检验候选规则在历史跑步上的误报率（无标签，仅作参考）。

规则 A：|HR - cadence| <= 18 且 HR >= 150，持续 >= 30 s
规则 B：规则 A 且 配速 >= 5'45"/km
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(r"C:\Users\27670\Desktop\运动\analysis")))
import runlib  # noqa: E402

RAW = Path(r"C:\Users\27670\Desktop\运动\data\raw")


def check(gpx):
    act = runlib.load(gpx)
    times, d, sp, hr, cad, ele = runlib._series(act)
    if len(times) < 300:
        return None
    # 平滑速度
    speeds = []
    cur = None
    for s in sp:
        v = s if (s and s > 0.3) else None
        cur = v if (v is not None and cur is None) else (cur * 0.95 + v * 0.05 if (v is not None and cur is not None) else cur)
        speeds.append(cur)
    A = B = 0
    n = 0
    run_a = run_b = False
    for i, t in enumerate(times):
        h, c, v = hr[i], cad[i], speeds[i]
        if not (h and c and v):
            continue
        n += 1
        delta = abs(h - c)
        pace = 1000.0 / v
        a = delta <= 18 and h >= 150
        b = a and pace >= 345  # 5'45"/km
        A += a
        B += b
        run_a |= a
        run_b |= b
    m = runlib.compute_metrics(act, {"max_hr": 195, "rest_hr": 48, "sex": "male"})
    return {
        "date": m["start"].astimezone(runlib.LOCAL_TZ).strftime("%Y-%m-%d"),
        "dur": round(times[-1] / 60),
        "avg_hr": round(m["avg_hr"]) if m["avg_hr"] else None,
        "cad": round(m["avg_cad"]) if m["avg_cad"] else None,
        "lock_pct": round(m["cadence_lock_pct"], 1) if m.get("cadence_lock_pct") is not None else None,
        "A_pct": round(A / max(1, n) * 100, 1),
        "B_pct": round(B / max(1, n) * 100, 1),
        "any_A": run_a,
        "any_B": run_b,
    }


def main() -> int:
    rows = [r for p in sorted(RAW.glob("zepp-*.gpx")) if (r := check(p))]
    print(f"runs: {len(rows)}")
    for name in ("A", "B"):
        runs = [r for r in rows if r[f"any_{name}"]]
        clean = [r for r in rows if (r["avg_hr"] or 0) < 145]
        clean_runs = [r for r in clean if r[f"any_{name}"]]
        print(f"\nrule {name}: triggered in {len(runs)}/{len(rows)} runs")
        print(f"  of runs with avgHR<145 (likely easy/clean): {len(clean_runs)}/{len(clean)} triggered")
        top = sorted(runs, key=lambda x: -x[f"{name}_pct"])[:10]
        for r in top:
            print(f"    {r['date']} dur {r['dur']}m HR {r['avg_hr']} cad {r['cad']} lock% {r['lock_pct']} -> {name} {r[f'{name}_pct']}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
