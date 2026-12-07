"""用真机数据 + 手动脉搏标签校准融合判定。

用法:
  python zeppos/tools/calibrate_from_log.py --gpx data/raw/xxx.gpx \
      --pulse "2400=135" ["1800=150,2700=132"]

--pulse 格式: "秒=手动脉搏" 或逗号分隔多个。
输出:
  * 每个脉搏点：表显 HR / 步频 / rho / 残差 / 当前状态 / 是否伪影（|表显-手动|>20）
  * 模拟状态机的时间线（状态切换）
  * 若带标签，给出简单统计：LOCK 时的真阳性/假阳性（以标签为参照）
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "analysis"))
import runlib  # noqa: E402

# 与 data-widget 中 v0.7.x 一致的参数（可在这里调）
CFG = {
    "HR_MIN": 140,
    "CAD_MIN": 150,
    "SUSPECT_RESIDUAL": 20,
    "SUSPECT_HOLD_S": 45,
    "LOCK_RHO": 0.012,
    "LOCK_RESIDUAL": 20,
    "LOCK_RIGIDITY": 2.0,
    "LOCK_HOLD_S": 30,
    "LOCK_MIN_DWELL_S": 60,
    "RELEASE_RHO": 0.03,
    "RELEASE_RESIDUAL": 10,
    "RELEASE_HOLD_S": 45,
    "DRIFT_RESIDUAL": 12,
    "MODEL_WINDOW_S": 600,
    "REGRESS_EVERY_S": 10,
}

PACE_LOCK = 20  # 表显与手动差 >20 bpm 视为伪影标签


def ema(values, alpha=0.1):
    out, cur = [], None
    for v in values:
        if v is None:
            out.append(cur)
            continue
        cur = v if cur is None else cur + alpha * (v - cur)
        out.append(cur)
    return out


def rolling_std(values, window=60):
    out = []
    for i in range(len(values)):
        seg = [v for v in values[max(0, i - window):i + 1] if v is not None]
        out.append(None if len(seg) < 5 else (sum((x - sum(seg) / len(seg)) ** 2 for x in seg) / len(seg)) ** 0.5)
    return out


def simulate(gpx: Path):
    act = runlib.load(gpx)
    times, d, sp, hr, cad, ele = runlib._series(act)
    speed = [s if (s and s > 0.3) else None for s in sp]
    speed_ema = ema(speed, alpha=0.05)
    pace = [1000.0 / s if s and s > 0.3 else None for s in speed_ema]

    rows = []
    model = None
    last_reg = -999
    residual = 0.0
    phase = "TRUSTED"
    lock_enter = None
    release_since = None
    suspect_since = None
    lock_cand = None

    for i, t in enumerate(times):
        h, c, p = hr[i], cad[i], pace[i]
        if h is None or c is None or c <= 0:
            continue
        # 滚动模型
        if t - last_reg >= CFG["REGRESS_EVERY_S"]:
            last_reg = t
            win = [(hj, pj) for tj, hj, pj in zip(times, hr, pace) if t - tj <= CFG["MODEL_WINDOW_S"] and hj and pj]
            if len(win) >= 120:
                xs = [1000.0 / pj for _, pj in win]
                ys = [hj for hj, _ in win]
                mx = sum(xs) / len(xs)
                my = sum(ys) / len(ys)
                cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
                var = sum((x - mx) ** 2 for x in xs)
                if var / len(xs) >= 0.02:
                    model = (cov / var, my - (cov / var) * mx)
        res = None
        if model and p:
            res = h - (model[0] * (1000.0 / p) + model[1])
        residual = residual if res is None else 0.85 * residual + 0.15 * res
        rho = abs(h - c) / c
        recent = [x for x in hr[max(0, i - 60):i + 1] if x is not None]
        rig = None
        if len(recent) >= 5:
            m = sum(recent) / len(recent)
            rig = (sum((x - m) ** 2 for x in recent) / len(recent)) ** 0.5

        res_ok = model is not None and residual >= CFG["LOCK_RESIDUAL"]
        cad_ok = c >= CFG["CAD_MIN"] and h >= CFG["HR_MIN"]

        if phase == "LOCK":
            rel = rho > CFG["RELEASE_RHO"] and residual < CFG["RELEASE_RESIDUAL"]
            release_since = release_since or t if rel else None
            if lock_enter is not None and t - lock_enter >= CFG["LOCK_MIN_DWELL_S"] and release_since and t - release_since >= CFG["RELEASE_HOLD_S"]:
                phase = "TRUSTED"
                release_since = None
        else:
            if res_ok and cad_ok and rho > CFG["LOCK_RHO"]:
                suspect_since = suspect_since or t
            elif not res_ok:
                suspect_since = None
            lock_ready = res_ok and cad_ok and rho <= CFG["LOCK_RHO"] and rig is not None and rig <= CFG["LOCK_RIGIDITY"]
            if lock_ready:
                lock_cand = lock_cand or t
                if t - lock_cand >= CFG["LOCK_HOLD_S"]:
                    phase = "LOCK"
                    lock_enter = t
                    suspect_since = None
                    lock_cand = None
            else:
                lock_cand = None
            if phase != "LOCK":
                if suspect_since and t - suspect_since >= CFG["SUSPECT_HOLD_S"]:
                    phase = "SUSPECT"
                elif res is not None and residual >= CFG["DRIFT_RESIDUAL"] and rho > 0.02:
                    phase = "DRIFT"
                else:
                    phase = "TRUSTED"
        rows.append({"t": t, "hr": h, "cad": c, "rho": rho, "res": res, "rig": rig, "phase": phase})
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gpx", required=True)
    ap.add_argument("--pulse", default="", help='例: "2400=135" 或 "1800=150,2700=132"')
    args = ap.parse_args()

    rows = simulate(Path(args.gpx))
    print(f"samples: {len(rows)}")

    # 状态时间线
    last = None
    for r in rows:
        if r["phase"] != last:
            print(f"  {int(r['t']//60)}:{int(r['t']%60):02d}  -> {r['phase']:8s}  HR {r['hr']} cad {r['cad']} rho {r['rho']*100:.1f}% res {r['res'] if r['res'] is None else round(r['res'],1)}")
            last = r["phase"]

    labels = []
    for part in [p.strip() for p in args.pulse.split(",") if p.strip()]:
        try:
            ts, val = part.split("=")
            labels.append((float(ts), float(val)))
        except ValueError:
            print("bad pulse label:", part)
    if not labels:
        return 0

    print("\nlabel check:")
    tp = fp = tn = fn = 0
    for ts, manual in labels:
        r = min(rows, key=lambda x: abs(x["t"] - ts))
        diff = r["hr"] - manual
        truth = abs(diff) > PACE_LOCK
        pred = r["phase"] == "LOCK"
        tp += truth and pred
        fp += (not truth) and pred
        tn += (not truth) and (not pred)
        fn += truth and (not pred)
        print(
            f"  {int(r['t']//60)}:{int(r['t']%60):02d}  manual {manual:.0f} watch {r['hr']:.0f} diff {diff:+.0f} "
            f"rho {r['rho']*100:.1f}% phase {r['phase']:8s} truth={'ARTIFACT' if truth else 'ok'}"
        )
    print(f"\nLOCK vs labels: TP {tp} FP {fp} TN {tn} FN {fn}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
