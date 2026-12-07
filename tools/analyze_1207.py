import sys
from pathlib import Path

sys.path.insert(0, str(Path(r"C:\Users\27670\Desktop\运动\zeppos\tools")))
import calibrate_from_log as cal  # noqa: E402
import runlib  # noqa: E402

GPX = Path(r"C:\Users\27670\Desktop\运动\data\raw\zepp-1796617866.gpx")

# 手表时间 → 手动脉搏（按用户给的时间顺序）
LABELS = [
    ("12:37", 138),
    ("12:40", 144),
    ("12:46", 144),
    ("12:51", 144),
    ("12:56", 132),
    ("12:59", 126),
    ("13:02", 126),
    ("13:09", 126),
    ("13:15", 120),
]

act = runlib.load(GPX)
times, d, sp, hr, cad, ele = runlib._series(act)
start = act.points[0].t.astimezone(runlib.LOCAL_TZ)
print("run start:", start.strftime("%H:%M:%S"), "points", len(times))

# 复用 v0.7.1 模拟
rows = cal.simulate(GPX)
print("rows", len(rows))

# 把 HH:MM 转成相对秒
from datetime import datetime, timedelta

def to_t(hhmm):
    h, m = [int(x) for x in hhmm.split(":")]
    base = start.replace(hour=0, minute=0, second=0, microsecond=0)
    target = base + timedelta(hours=h, minutes=m)
    return (target - start).total_seconds()

print(f"\n{'time':6s} {'t':>6s} {'watchHR':>8s} {'cad':>5s} {'pace':>7s} {'rho%':>6s} {'res':>5s} {'rig':>4s} {'phase':8s} {'manual':>6s} {'diff':>6s}")
ok = bad = 0
for hhmm, manual in LABELS:
    ts = to_t(hhmm)
    r = min(rows, key=lambda x: abs(x["t"] - ts))
    # pace from raw series at index
    idx = min(range(len(times)), key=lambda i: abs(times[i] - ts))
    p = 1000.0 / sp[idx] if sp[idx] and sp[idx] > 0.3 else None
    diff = r["hr"] - manual
    truth = "ARTIFACT" if abs(diff) > 20 else "ok"
    if truth == "ARTIFACT":
        bad += 1
    else:
        ok += 1
    print(f"{hhmm:6s} {int(r['t']):6d} {r['hr']:8.0f} {r['cad']:5.0f} "
          f"{(int(round(p))//60 if p else 0)}'{(int(round(p))%60 if p else 0):02d}\" "
          f"{r['rho']*100:5.1f}% {(r['res'] if r['res'] is not None else float('nan')):5.1f} {r['rig']:4.1f} "
          f"{r['phase']:8s} {manual:6d} {diff:+6.0f}  {truth}")

print(f"\nlabels: artifact {bad}, ok {ok}")
