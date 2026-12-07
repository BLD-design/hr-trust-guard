"""离线验证融合判定（v4）：配速-HR 解耦 + 相对贴近度 + HR 刚性。

数据：2026-12-06 夜跑（-15°C），手动脉搏 ~135 在 ~40 分钟，手表 ~165。
用法: python zeppos/tools/offline_fusion_test.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "analysis"))
import runlib  # noqa: E402

GPX = Path(r"C:\Users\27670\Desktop\运动\data\raw\zepp-1796549296.gpx")
MANUAL_T = 2400  # 40 分钟
MANUAL_HR = 135


def ema(values, alpha=0.1, start=None):
    out = []
    cur = start
    for v in values:
        if v is None:
            out.append(cur)
            continue
        cur = v if cur is None else cur + alpha * (v - cur)
        out.append(cur)
    return out


def rolling_std(values, window=30):
    out = []
    for i in range(len(values)):
        seg = [v for v in values[max(0, i - window):i + 1] if v is not None]
        if len(seg) < 5:
            out.append(None)
            continue
        m = sum(seg) / len(seg)
        out.append((sum((x - m) ** 2 for x in seg) / len(seg)) ** 0.5)
    return out


def main() -> int:
    act = runlib.load(GPX)
    times, d, sp, hr, cad, ele = runlib._series(act)

    # 平滑速度 → 配速（秒/公里）
    speed = [s if (s and s > 0.3) else None for s in sp]
    speed_ema = ema(speed, alpha=0.05)
    pace = [1000.0 / s if s and s > 0.3 else None for s in speed_ema]

    # 基线：5–10 分钟稳定段
    base = [(h, p) for t, h, p in zip(times, hr, pace) if 300 <= t <= 600 and h and p]
    if not base:
        print("no baseline")
        return 1
    base_hr = sum(h for h, _ in base) / len(base)
    base_pace = sum(p for _, p in base) / len(base)
    base_speed = 1000.0 / base_pace
    print(f"baseline: HR {base_hr:.0f} @ pace {int(base_pace//60)}'{int(base_pace%60):02d}\"/km")

    decoup = []
    for h, p in zip(hr, pace):
        if h and p:
            exp = base_hr * (1000.0 / p) / base_speed
            decoup.append(h - exp)
        else:
            decoup.append(None)
    decoup_ema = ema(decoup, alpha=0.08)
    rigid = rolling_std(hr, 30)

    state = "TRUSTED"
    state_t = 0
    log = []
    suspect_since = None
    lock_since = None
    ok_since = None
    for i, t in enumerate(times):
        h, c, p = hr[i], cad[i], pace[i]
        dh, rg = decoup_ema[i], rigid[i]
        if not (h and c and p and dh is not None and rg is not None):
            continue
        rho = abs(h - c) / c if c > 0 else 1.0

        # 更新状态
        if state != "LOCK":
            if dh >= 15 and h >= 140:
                suspect_since = suspect_since or t
            else:
                suspect_since = None
            if suspect_since and t - suspect_since >= 30 and rho <= 0.02 and rg <= 2.0:
                lock_since = t
                state = "LOCK"
                log.append((t, "ENTER LOCK", h, c, rho, dh, rg))
            elif suspect_since and state != "SUSPECT":
                state = "SUSPECT"
                log.append((t, "ENTER SUSPECT", h, c, rho, dh, rg))
        else:
            if rho > 0.03 and dh < 8:
                ok_since = ok_since or t
            else:
                ok_since = None
            if lock_since and t - lock_since >= 60 and ok_since and t - ok_since >= 45:
                state = "TRUSTED"
                log.append((t, "EXIT LOCK", h, c, rho, dh, rg))

    print("\nstate transitions:")
    for t, what, h, c, rho, dh, rg in log:
        print(f"  {int(t//60)}:{int(t%60):02d}  {what:12s} HR {h} cad {c} rho {rho*100:.1f}% decoup {dh:.1f} rigid {rg:.1f}")

    # 40 分钟处
    idx = min(range(len(times)), key=lambda i: abs(times[i] - MANUAL_T))
    print(
        f"\nat {int(times[idx]//60)}:{int(times[idx]%60):02d}: HR {hr[idx]} cad {cad[idx]} "
        f"pace {int(pace[idx]//60)}'{int(pace[idx]%60):02d}\" rho {abs(hr[idx]-cad[idx])/cad[idx]*100:.1f}% "
        f"decoup {decoup_ema[idx]:.1f} rigid {rigid[idx]:.1f}  (manual {MANUAL_HR} → watch error {hr[idx]-MANUAL_HR:+.0f})"
    )

    # 用原阈值（±3bpm）首次触发时间
    first3 = next((t for t, h, c in zip(times, hr, cad) if h and c and abs(h - c) <= 3), None)
    first_rho2 = next((t for t, h, c in zip(times, hr, cad) if h and c and abs(h - c) / c <= 0.02), None)
    print(f"first |HR-cad|<=3 bpm at {int(first3//60)}:{int(first3%60):02d}" if first3 else "no <=3")
    print(f"first rho<=2% at {int(first_rho2//60)}:{int(first_rho2%60):02d}" if first_rho2 else "no rho<=2%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
