"""验证 v0.8 规则（含 LOCK 锁存 + 恢复证据）在 12-07 / 12-06 标签上的表现。

规则:
  SUSPECT: |HR-cad|<=15 且 HR>=155 且 pace>=5'45，持续 15s
  LOCK:    从 SUSPECT 起, |HR-cad|<=10 且 HR>=158 且 HR 5min 斜率>=1.0 bpm/min，持续 30s
  LOCK 锁存: 最短 180s；解除需连续 90s 满足: |HR-cad|>=18 且 斜率<=0 且 HR<=155
  解除后冷却 180s（冷却期内 LOCK 需重新满足 30s + 更强条件：沿用）
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(r"C:\Users\27670\Desktop\运动\analysis")))
import runlib  # noqa: E402

CFG = dict(HR_S=150, HR_L=155, PROX_S=15, PROX_L=10, PACE_SLOW=330,
           HOLD_S=10, HOLD_L=20, LOCK_MIN=180, RECOVER=90, COOLDOWN=180)

# 12-07 标签（相对秒 → 手动值），run start 12:31:06
L1207 = [(354, 138), (534, 144), (894, 144), (1194, 144), (1494, 132),
         (1674, 126), (1854, 126), (2274, 126), (2634, 120)]
L1206 = [(2400, 135)]


def load_series(gpx):
    act = runlib.load(gpx)
    times, d, sp, hr, cad, ele = runlib._series(act)
    cur = None
    speeds = []
    for s in sp:
        v = s if (s and s > 0.3) else None
        cur = v if (v is not None and cur is None) else (cur * 0.95 + v * 0.05 if (v is not None and cur is not None) else cur)
        speeds.append(cur)
    return times, hr, cad, speeds


def slope_hr(times, hr, t, window=300):
    pts = [(tt, h) for tt, h in zip(times, hr) if h and t - window <= tt <= t]
    if len(pts) < 30:
        return 0.0
    n = len(pts)
    mx = sum(p[0] for p in pts) / n
    my = sum(p[1] for p in pts) / n
    cov = sum((p[0] - mx) * (p[1] - my) for p in pts)
    var = sum((p[0] - mx) ** 2 for p in pts)
    if var <= 0:
        return 0.0
    return cov / var * 60.0  # bpm/min


def simulate(gpx):
    times, hr, cad, speeds = load_series(gpx)
    phase = "NORMAL"
    suspect_since = None
    lock_enter = None
    lock_cand = None
    recover_since = None
    cooldown_until = None
    states = {}
    for i, t in enumerate(times):
        h, c, v = hr[i], cad[i], speeds[i]
        if not (h and c and v and c > 0):
            states[round(t)] = phase
            continue
        delta = abs(h - c)
        pace = 1000.0 / v
        sl = slope_hr(times, hr, t)
        rising = sl >= 1.0

        if phase == "LOCK":
            ok = delta >= 18 and sl <= 0 and h <= 155
            recover_since = recover_since or t if ok else None
            if lock_enter is not None and t - lock_enter >= CFG["LOCK_MIN"] and recover_since and t - recover_since >= CFG["RECOVER"]:
                phase = "NORMAL"
                lock_enter = None
                recover_since = None
                cooldown_until = t + CFG["COOLDOWN"]
            states[round(t)] = phase
            continue

        sus = delta <= CFG["PROX_S"] and h >= CFG["HR_S"] and pace >= CFG["PACE_SLOW"]
        if sus:
            suspect_since = suspect_since or t
        else:
            suspect_since = None
            if phase == "SUSPECT" and (suspect_since is None):
                phase = "NORMAL"

        in_cooldown = cooldown_until is not None and t < cooldown_until
        lock_ready = (
            suspect_since is not None and t - suspect_since >= CFG["HOLD_S"]
            and delta <= CFG["PROX_L"] and h >= CFG["HR_L"] and rising
        )
        if lock_ready:
            lock_cand = lock_cand or t
            if t - lock_cand >= CFG["HOLD_L"]:
                phase = "LOCK"
                lock_enter = t
                lock_cand = None
                suspect_since = None
        else:
            lock_cand = None
            if suspect_since is not None and t - suspect_since >= CFG["HOLD_S"]:
                phase = "SUSPECT"
            elif phase == "SUSPECT" and suspect_since is None:
                phase = "NORMAL"
        states[round(t)] = phase
    return times, hr, cad, speeds, states


def report(name, gpx, labels):
    times, hr, cad, speeds, states = simulate(gpx)
    print(f"\n=== {name} ===")
    tp = fp = tn = fn = 0
    for ts, manual in labels:
        i = min(range(len(times)), key=lambda k: abs(times[k] - ts))
        st = states.get(round(times[i]), "?")
        diff = hr[i] - manual
        truth = abs(diff) > 20
        flagged = st in ("SUSPECT", "LOCK")
        tp += truth and flagged
        fp += (not truth) and flagged
        tn += (not truth) and (not flagged)
        fn += truth and (not flagged)
        print(f"  {int(times[i]//60)}:{int(times[i]%60):02d} watch {hr[i]:.0f} cad {cad[i]:.0f} delta {abs(hr[i]-cad[i]):.0f} "
              f"manual {manual:.0f} diff {diff:+.0f} -> {st:8s} truth={'ARTIFACT' if truth else 'ok'}")
    print(f"  label stats: detected artifact {tp}, missed {fn}, false flags {fp}, correct clears {tn}")


def main() -> int:
    report("2026-12-07", r"C:\Users\27670\Desktop\运动\data\raw\zepp-1796617866.gpx", L1207)
    report("2026-12-06", r"C:\Users\27670\Desktop\运动\data\raw\zepp-1796549296.gpx", L1206)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
