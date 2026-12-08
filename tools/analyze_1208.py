import sys
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(r"C:\Users\27670\Desktop\运动\analysis")))
import runlib  # noqa: E402

GPX = Path(r"C:\Users\27670\Desktop\运动\data\raw\zepp-1796696090.gpx")

# 手表时间（本地）-> 手动脉搏
LABELS = [
    ("10:21", 126),
    ("10:27", 132),
    ("10:34", 132),
    ("10:40", 138),
    ("10:46", 138),
    ("10:53", 144),
    ("10:59", 132),
]

CFG = dict(HR_MIN=140, CAD_MIN=150, HR_S=150, HR_L=155, PROX_S=15, PROX_L=10,
           PACE_SLOW=330, HOLD_S=10, HOLD_L=15, LOCK_MIN=120, RECOVER=30, COOLDOWN=120,
           SLOPE_WINDOW=300, SLOPE_MIN=1.0)

act = runlib.load(GPX)
times, d, sp, hr, cad, ele = runlib._series(act)
start = act.points[0].t.astimezone(runlib.LOCAL_TZ)
print("run start:", start.strftime("%H:%M:%S"), "duration", int(times[-1]), "s")

cur = None
speeds = []
for s in sp:
    v = s if (s and s > 0.3) else None
    cur = v if (v is not None and cur is None) else (
        cur * 0.95 + v * 0.05 if (v is not None and cur is not None) else cur)
    speeds.append(cur)


def slope(now, samples):
    pts = [(t, h) for t, h in samples if now - t <= CFG["SLOPE_WINDOW"] and t <= now]
    if len(pts) < 20:
        return 0.0
    n = len(pts)
    mx = sum(p[0] for p in pts) / n
    my = sum(p[1] for p in pts) / n
    cov = sum((p[0] - mx) * (p[1] - my) for p in pts)
    var = sum((p[0] - mx) ** 2 for p in pts)
    return cov / var * 60 if var > 0 else 0.0


phase = "NORMAL"
suspect_since = None
lock_cand = None
lock_enter = None
recover_since = None
cooldown_until = None
samples = []
events = []

for i, t in enumerate(times):
    h, c, v = hr[i], cad[i], speeds[i]
    if not (h and c and v):
        continue
    samples.append((t, h))
    samples = [s for s in samples if t - s[0] <= 420]
    delta = abs(h - c)
    pace = 1000.0 / v
    sl = slope(t, samples)
    running = c >= CFG["CAD_MIN"] and h >= CFG["HR_MIN"]

    if phase == "LOCK":
        ok = delta >= 18 and sl <= 0 and h <= 155
        recover_since = recover_since or t if ok else None
        if lock_enter is not None and t - lock_enter >= CFG["LOCK_MIN"] and recover_since and t - recover_since >= CFG["RECOVER"]:
            phase = "NORMAL"
            events.append((t, "exit LOCK"))
            recover_since = None
            lock_enter = None
            cooldown_until = t + CFG["COOLDOWN"]
        continue

    if not running:
        phase = "STANDBY"
        suspect_since = None
        lock_cand = None
        continue

    suspect = delta <= CFG["PROX_S"] and h >= CFG["HR_S"] and pace >= CFG["PACE_SLOW"]
    suspect_since = suspect_since or t if suspect else None
    cooling = cooldown_until is not None and t < cooldown_until
    lock_ready = (suspect_since and t - suspect_since >= CFG["HOLD_S"]
                  and delta <= (CFG["PROX_L"] - 2 if cooling else CFG["PROX_L"])
                  and h >= (CFG["HR_L"] + 3 if cooling else CFG["HR_L"])
                  and sl >= CFG["SLOPE_MIN"])
    if lock_ready:
        lock_cand = lock_cand or t
        if t - lock_cand >= CFG["HOLD_L"]:
            phase = "LOCK"
            lock_enter = t
            events.append((t, "ENTER LOCK"))
            lock_cand = None
            suspect_since = None
    else:
        lock_cand = None

    if phase != "LOCK":
        if suspect_since and t - suspect_since >= CFG["HOLD_S"]:
            if phase != "SUSPECT":
                events.append((t, "SUSPECT"))
            phase = "SUSPECT"
        elif phase == "SUSPECT" and not suspect_since:
            phase = "NORMAL"
        elif phase != "SUSPECT":
            phase = "NORMAL"

print("\nstate events:")
for t, name in events:
    clock = (start + timedelta(seconds=t)).strftime("%H:%M:%S")
    print(f"  {clock} (t+{int(t)}s)  {name}")

print(f"\n{'time':6s} {'t':>5s} {'watchHR':>7s} {'cad':>4s} {'pace':>6s} {'rho%':>5s} {'slope':>5s} {'state':8s} {'manual':>6s} {'diff':>5s}")
tp = fp = tn = fn = 0
for hhmm, manual in LABELS:
    h, m = map(int, hhmm.split(":"))
    target = start.replace(hour=h, minute=m, second=0, microsecond=0)
    ts = (target - start).total_seconds()
    idx = min(range(len(times)), key=lambda k: abs(times[k] - ts))
    h, c, v = hr[idx], cad[idx], speeds[idx]
    if not (h and c and v):
        print(hhmm, "no data")
        continue
    pace = 1000.0 / v
    delta = abs(h - c)
    # reconstruct state at ts with a second pass
    diff = h - manual
    truth = abs(diff) > 20
    # find phase near ts by re-running up to ts
    ph = "?"
    for t, name in events:
        if t <= ts:
            ph = "LOCK" if name.startswith("ENTER") else ("NORMAL" if name.startswith("exit") else "SUSPECT")
    flagged = ph in ("LOCK", "SUSPECT")
    tp += truth and flagged
    fp += (not truth) and flagged
    tn += (not truth) and (not flagged)
    fn += truth and (not flagged)
    print(f"{hhmm:6s} {int(ts):5d} {h:7.0f} {c:4.0f} {int(round(pace))//60}:{int(round(pace))%60:02d}  "
          f"{delta/c*100:5.1f} {slope(ts, [(t2, h2) for t2, h2 in zip(times, hr) if h2]):5.1f} "
          f"{ph:8s} {manual:6d} {diff:+5.0f}")

print(f"\nlabels: TP {tp} FP {fp} TN {tn} FN {fn}")
