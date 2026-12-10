import sys
from pathlib import Path

sys.path.insert(0, str(Path(r"C:\Users\27670\Desktop\运动\analysis")))
import runlib  # noqa: E402

GPX = Path(r"C:\Users\27670\Desktop\运动\data\raw\zepp-1796894773.gpx")
LABELS = [("17:32", 126), ("17:38", 120), ("17:44", 126), ("17:51", 138),
          ("18:00", 144), ("18:03", 132), ("18:08", 132)]
CFG = dict(HR_MIN=140, CAD_MIN=150, HR_S=150, HR_L=155, PROX_S=15, PROX_L=10,
           PACE_SLOW=330, HOLD_S=10, HOLD_L=15, LOCK_MIN=120, RECOVER=30, COOLDOWN=120,
           SLOPE_WINDOW=300, SLOPE_MIN=1.0)

act = runlib.load(GPX)
times, d, sp, hr, cad, ele = runlib._series(act)
start = act.points[0].t.astimezone(runlib.LOCAL_TZ)
print("start", start.strftime("%H:%M:%S"), "dur", int(times[-1]), "s")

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
events = []
suspect = lock_cand = lock_enter = rec = cool = None
state_log = []
for i, t in enumerate(times):
    h, c, v = hr[i], cad[i], speeds[i]
    if not (h and c and v):
        state_log.append((t, phase))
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
            phase = "NORMAL"; events.append((t, "exit LOCK")); rec = None; lock_enter = None; cool = t + CFG["COOLDOWN"]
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
                phase = "LOCK"; lock_enter = t; events.append((t, "ENTER LOCK")); lock_cand = None; suspect = None
        else:
            lock_cand = None
        if phase != "LOCK":
            if suspect and t - suspect >= CFG["HOLD_S"]:
                phase = "SUSPECT"
            elif phase == "SUSPECT" and not suspect:
                phase = "NORMAL"
            elif phase != "SUSPECT":
                phase = "NORMAL"
    state_log.append((t, phase))

print("events:", [(round(t), n) for t, n in events])
print(f"{'time':6s} {'watch':>5s} {'cad':>4s} {'pace':>6s} {'delta':>5s} {'manual':>6s} {'diff':>5s} {'phase':>8s}")
for hhmm, manual in LABELS:
    h, m = map(int, hhmm.split(":"))
    target = start.replace(hour=h, minute=m, second=0, microsecond=0)
    ts = (target - start).total_seconds()
    idx = min(range(len(times)), key=lambda k: abs(times[k] - ts))
    h, c, v = hr[idx], cad[idx], speeds[idx]
    pace = 1000.0 / v if v else 0
    phase = min(state_log, key=lambda x: abs(x[0] - ts))[1]
    print(f"{hhmm:6s} {h:5.0f} {c:4.0f} {int(pace)//60}:{int(pace)%60:02d} {abs(h-c):5.0f} {manual:6d} {h-manual:+5.0f} {phase:>8s}")

# speed spike check around 18:00-18:05
print("\n-- GPS speed around 17:55-18:10 (km/h) --")
for i in range(len(times)):
    hh = (start.timestamp() + times[i])
    from datetime import datetime
    dt = datetime.fromtimestamp(hh, tz=start.tzinfo)
    if dt.strftime("%H:%M") in ("17:55","18:00","18:02","18:03","18:04","18:05","18:08"):
        if i % 30 == 0:
            v = speeds[i]
            print(dt.strftime("%H:%M:%S"), f"{v*3.6:.1f} km/h", f"pace {int(1000/v)//60}:{int(1000/v)%60:02d}" if v else "-")
