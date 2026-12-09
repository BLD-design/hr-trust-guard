import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(r"C:\Users\27670\Desktop\运动\analysis")))
import runlib  # noqa: E402

CFG = dict(HR_MIN=140, CAD_MIN=150, HR_S=150, HR_L=155, PROX_S=15, PROX_L=10,
           PACE_SLOW=330, HOLD_S=10, HOLD_L=15, LOCK_MIN=120, RECOVER=30, COOLDOWN=120,
           SLOPE_WINDOW=300, SLOPE_MIN=1.0)

CASES = [
    dict(
        name="2026-12-06",
        gpx=r"C:\Users\27670\Desktop\运动\data\raw\zepp-1796549296.gpx",
        start=None,  # unknown clock: use offset seconds
        labels=[(2400, 135)],
    ),
    dict(
        name="2026-12-07",
        gpx=r"C:\Users\27670\Desktop\运动\data\raw\zepp-1796617866.gpx",
        start="12:31:06",
        labels=[("12:37", 138), ("12:40", 144), ("12:46", 144), ("12:51", 144), ("12:56", 132),
                ("12:59", 126), ("13:02", 126), ("13:09", 126), ("13:15", 120)],
    ),
    dict(
        name="2026-12-08",
        gpx=r"C:\Users\27670\Desktop\运动\data\raw\zepp-1796696090.gpx",
        start="10:14:50",
        labels=[("10:21", 126), ("10:27", 132), ("10:34", 132), ("10:40", 138),
                ("10:46", 138), ("10:53", 144), ("10:59", 132)],
    ),
    dict(
        name="2026-12-09",
        gpx=r"C:\Users\27670\Desktop\运动\data\raw\zepp-1796796146.gpx",
        start="14:02:27",
        labels=[("14:11", 126), ("14:15", 120), ("14:21", 126), ("14:27", 138), ("14:32", 138), ("14:38", 132)],
    ),
]

TOTAL = dict(tp=0, fp=0, fn=0, tn=0)


def simulate(act):
    times, d, sp, hr, cad, ele = runlib._series(act)
    cur = None
    speeds = []
    for s in sp:
        v = s if (s and s > 0.3) else None
        cur = v if (v is not None and cur is None) else (
            cur * 0.95 + v * 0.05 if (v is not None and cur is not None) else cur)
        speeds.append(cur)

    def slope(now, samples):
        pts = [(t, h) for t, h in samples if now - t <= CFG["SLOPE_WINDOW"]]
        if len(pts) < 20:
            return 0.0
        n = len(pts)
        mx = sum(p[0] for p in pts) / n
        my = sum(p[1] for p in pts) / n
        cov = sum((p[0] - mx) * (p[1] - my) for p in pts)
        var = sum((p[0] - mx) ** 2 for p in pts)
        return cov / var * 60 if var > 0 else 0.0

    phase = "NORMAL"
    samples = []
    out = []  # (t, hr, cad, pace, phase)
    suspect = lock_cand = lock_enter = rec = cool = None
    for i, t in enumerate(times):
        h, c, v = hr[i], cad[i], speeds[i]
        if not (h and c and v):
            out.append((t, h, c, None, phase))
            continue
        samples.append((t, h))
        samples = [s for s in samples if t - s[0] <= 420]
        delta = abs(h - c)
        pace = 1000.0 / v
        sl = slope(t, samples)
        running = c >= CFG["CAD_MIN"] and h >= CFG["HR_MIN"]
        if phase == "LOCK":
            ok = delta >= 18 and sl <= 0 and h <= 155
            rec = rec or t if ok else None
            if lock_enter and t - lock_enter >= CFG["LOCK_MIN"] and rec and t - rec >= CFG["RECOVER"]:
                phase = "NORMAL"; rec = None; lock_enter = None; cool = t + CFG["COOLDOWN"]
        elif not running:
            phase = "STANDBY"; suspect = lock_cand = None
        else:
            sus = delta <= CFG["PROX_S"] and h >= CFG["HR_S"] and pace >= CFG["PACE_SLOW"]
            suspect = suspect or t if sus else None
            cooling = cool is not None and t < cool
            ready = (suspect and t - suspect >= CFG["HOLD_S"]
                     and delta <= (CFG["PROX_L"] - 2 if cooling else CFG["PROX_L"])
                     and h >= (CFG["HR_L"] + 3 if cooling else CFG["HR_L"])
                     and sl >= CFG["SLOPE_MIN"])
            if ready:
                lock_cand = lock_cand or t
                if t - lock_cand >= CFG["HOLD_L"]:
                    phase = "LOCK"; lock_enter = t; lock_cand = None; suspect = None
            else:
                lock_cand = None
            if phase != "LOCK":
                if suspect and t - suspect >= CFG["HOLD_S"]:
                    phase = "SUSPECT"
                elif phase == "SUSPECT" and not suspect:
                    phase = "NORMAL"
                elif phase != "SUSPECT":
                    phase = "NORMAL"
        out.append((t, h, c, pace, phase))
    return out


for case in CASES:
    act = runlib.load(Path(case["gpx"]))
    rows = simulate(act)
    start = act.points[0].t.astimezone(runlib.LOCAL_TZ)
    if case["start"]:
        hh, mm, ss = map(int, case["start"].split(":"))
        start = start.replace(hour=hh, minute=mm, second=ss, microsecond=0)
    print(f"\n== {case['name']} start {start.strftime('%H:%M:%S')}")
    for lab, manual in case["labels"]:
        if isinstance(lab, str):
            hh, mm = map(int, lab.split(":"))
            target = start.replace(hour=hh, minute=mm, second=0, microsecond=0)
            ts = (target - start).total_seconds()
        else:
            ts = lab
        r = min(rows, key=lambda x: abs(x[0] - ts))
        t, h, c, pace, phase = r
        if h is None:
            print(f"  {lab}: no data")
            continue
        diff = h - manual
        truth = abs(diff) > 20
        flagged = phase in ("SUSPECT", "LOCK")
        key = ("tp" if truth and flagged else "fp" if flagged else "fn" if truth else "tn")
        TOTAL[key] += 1
        pace_txt = f"{int(pace)//60}:{int(pace)%60:02d}" if pace else "--"
        print(f"  {str(lab):6s} watch {h:3.0f} cad {c:3.0f} pace {pace_txt} manual {manual:3d} diff {diff:+3.0f} "
              f"phase {phase:8s} -> {key.upper()}")

print("\nTOTAL", TOTAL, "| misses:", TOTAL["fn"], "false flags:", TOTAL["fp"], "hits:", TOTAL["tp"])
