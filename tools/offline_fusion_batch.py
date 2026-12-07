"""批量离线检验融合判定（v4）在历史跑步上的误报情况。

对 data/raw 里每次跑步跑一遍：基线 5–10 min → 配速-HR 解耦 + 相对贴近度 + 刚性 → SUSPECT/LOCK。
输出：触发 LOCK 的跑步列表（含已知 cadence_lock_pct 作对照）。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "analysis"))
import runlib  # noqa: E402

RAW = Path(r"C:\Users\27670\Desktop\运动\data\raw")


def ema(values, alpha=0.1):
    out, cur = [], None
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


def analyze(path):
    act = runlib.load(path)
    times, d, sp, hr, cad, ele = runlib._series(act)
    dur = times[-1]
    if dur < 600:
        return None
    speed = [s if (s and s > 0.3) else None for s in sp]
    speed_ema = ema(speed, alpha=0.05)
    pace = [1000.0 / s if s and s > 0.3 else None for s in speed_ema]
    base = [(h, p) for t, h, p in zip(times, hr, pace) if 300 <= t <= 600 and h and p]
    if len(base) < 60:
        return None
    base_hr = sum(h for h, _ in base) / len(base)
    base_speed = 1000.0 / (sum(p for _, p in base) / len(base))
    decoup = [h - base_hr * (1000.0 / p) / base_speed if (h and p) else None for h, p in zip(hr, pace)]
    decoup_ema = ema(decoup, alpha=0.08)
    rigid = rolling_std(hr, 30)

    state = "TRUSTED"
    first_suspect = None
    first_lock = None
    suspect_since = None
    lock_since = None
    ok_since = None
    for i, t in enumerate(times):
        h, c, p = hr[i], cad[i], pace[i]
        dh, rg = decoup_ema[i], rigid[i]
        if not (h and c and p and dh is not None and rg is not None):
            continue
        rho = abs(h - c) / c if c > 0 else 1.0
        if state != "LOCK":
            if dh >= 20 and h >= 145:
                suspect_since = suspect_since or t
            else:
                suspect_since = None
            if suspect_since is not None and state == "TRUSTED":
                state = "SUSPECT"
                first_suspect = first_suspect or t
            if suspect_since and t - suspect_since >= 60 and rho <= 0.01 and rg <= 1.5:
                state = "LOCK"
                first_lock = t
                log = None
                break
        else:
            break

    # 已知的踏频锁比例（用 runlib 指标）
    cfg = {"max_hr": 195, "rest_hr": 48, "sex": "male"}
    m = runlib.compute_metrics(act, cfg)
    return {
        "date": m["start"].astimezone(runlib.LOCAL_TZ).strftime("%Y-%m-%d %H:%M"),
        "dur_min": round(dur / 60),
        "avg_hr": round(m["avg_hr"]) if m["avg_hr"] else None,
        "avg_cad": round(m["avg_cad"]) if m["avg_cad"] else None,
        "lock_pct": round(m["cadence_lock_pct"], 1) if m.get("cadence_lock_pct") is not None else None,
        "first_suspect": round(first_suspect / 60, 1) if first_suspect else None,
        "first_lock": round(first_lock / 60, 1) if first_lock else None,
    }


def main() -> int:
    rows = []
    files = sorted(RAW.glob("zepp-*.gpx"))
    for i, p in enumerate(files):
        try:
            r = analyze(p)
        except Exception:  # noqa: BLE001
            continue
        if r:
            rows.append(r)
    lock = [r for r in rows if r["first_lock"] is not None]
    sus = [r for r in rows if r["first_suspect"] is not None]
    print(f"runs analyzed: {len(rows)}, SUSPECT in {len(sus)}, LOCK in {len(lock)}")
    print("\nLOCK runs:")
    for r in lock:
        print(
            f"  {r['date']}  dur {r['dur_min']}m  HR {r['avg_hr']}  cad {r['avg_cad']}  "
            f"lock% {r['lock_pct']}  suspect@{r['first_suspect']}m  lock@{r['first_lock']}m"
        )
    print("\nhigh known lock% but no LOCK triggered:")
    for r in sorted(rows, key=lambda x: -(x["lock_pct"] or 0))[:15]:
        if r["first_lock"] is None and (r["lock_pct"] or 0) >= 10:
            print(f"  {r['date']}  dur {r['dur_min']}m  HR {r['avg_hr']}  cad {r['avg_cad']}  lock% {r['lock_pct']}  suspect@{r['first_suspect']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
