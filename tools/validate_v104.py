"""v1.0.4 现行规则的标签复核（可复现）。

做法
----
1. 从三份 v1.0.4 源码（扩展 widget / mini page / dual page）的 `const CFG = {...}`
   中解析阈值，断言 14 个检测常量在三处完全一致 —— 校验脚本不再自带一份会过期的 CFG。
2. 把 4 次带手动脉搏标签的冬跑（12-06/07/08/09，共 23 个标签）整理成每秒序列：
   - 心率、步频、距离直接来自数据；
   - 配速按扩展版 v1.0.4 的 pollDistance 规则（每 5 s 采样、>=3 点、>=8 s 窗口、
     v∈(0.5,6.0) 才入池、取最近 5 个的中位数）离线重建，作为主口径；
   - 另跑一份 label_stats_all.py 的 EMA 配速口径做对照。
3. 用 tools/replay_v104.cjs 在 Node vm 中加载**真正的** v1.0.4 扩展代码
   `heartguard/data-widget/common/index.js`（只替换 @zos 模块为桩），逐秒调用
   源码里的 `detect()`，得到每个时刻的 phase。Python 里没有第二份状态机。
4. 在每个标签时刻（取最近的一秒）判断：
     带标签伪影 = |表显 HR - 手动脉搏| > 20 bpm   （沿用 label_stats_all.py 的口径）
     报警       = phase ∈ {SUSPECT, LOCK}
     TP = 伪影且报警；FN = 伪影未报警；FP = 正常却报警；TN = 正常未报警。

局限（写在输出里）
------------------
* 23 个标签来自 4 次跑步，标签是用户按 km 手动摸脉搏，不是独立测量；12-06 的
  绝对开始时间未知，仅按 GPX 相对秒 2400 s 对齐。
* 回放是理想 1 Hz（每秒调用一次 detect）。真机上 setInterval 会因熄屏被节流
  （见 12-22 日志 s350→s370 与 Lock 1:18→1:52），真机实际表现可能差于回放。
* 步频用 GPX 系统步频；mini 版用"计步器估算步频 + GPS 中位数配速"，未在此回放。
* 只复核扩展版（Cheetah Pro 的真机主路径）；mini 的无 GPS 分支见
  `paceOk = pace == null || ...`，标签数据无法覆盖。
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
ROOT = REPO.parent
sys.path.insert(0, str(ROOT / "analysis"))
import runlib  # noqa: E402

DETECTION_KEYS = [
    "HR_MIN", "CAD_MIN", "HR_S", "HR_L", "PROX_S", "PROX_L", "PACE_SLOW",
    "HOLD_S", "HOLD_L", "LOCK_MIN", "RECOVER", "COOLDOWN", "SLOPE_WINDOW", "SLOPE_MIN",
]
SOURCES = {
    "extension": REPO / "heartguard" / "data-widget" / "common" / "index.js",
    "mini": REPO / "heartguard-mini" / "page" / "gt" / "home" / "index.page.js",
    "dual-page": REPO / "heartguard" / "page" / "gt" / "home" / "index.page.js",
}

CASES = [
    dict(name="2026-12-06", gpx=ROOT / "data/raw/zepp-1796549296.gpx", start=None,
         labels=[(2400, 135)]),
    dict(name="2026-12-07", gpx=ROOT / "data/raw/zepp-1796617866.gpx", start="12:31:06",
         labels=[("12:37", 138), ("12:40", 144), ("12:46", 144), ("12:51", 144),
                 ("12:56", 132), ("12:59", 126), ("13:02", 126), ("13:09", 126),
                 ("13:15", 120)]),
    dict(name="2026-12-08", gpx=ROOT / "data/raw/zepp-1796696090.gpx", start="10:14:50",
         labels=[("10:21", 126), ("10:27", 132), ("10:34", 132), ("10:40", 138),
                 ("10:46", 138), ("10:53", 144), ("10:59", 132)]),
    dict(name="2026-12-09", gpx=ROOT / "data/raw/zepp-1796796146.gpx", start="14:02:27",
         labels=[("14:11", 126), ("14:15", 120), ("14:21", 126), ("14:27", 138),
                 ("14:32", 138), ("14:38", 132)]),
]


def parse_cfg(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    m = re.search(r"const CFG = \{(.*?)\n\};", text, re.S)
    if not m:
        raise SystemExit(f"CFG not found in {path}")
    return {k: float(v) for k, v in re.findall(r"([A-Z_]+):\s*([0-9.]+)", m.group(1))}


def check_cfgs() -> dict:
    cfgs = {}
    for name, path in SOURCES.items():
        cfg = parse_cfg(path)
        missing = [k for k in DETECTION_KEYS if k not in cfg]
        if missing:
            raise SystemExit(f"{name}: missing CFG keys {missing}")
        cfgs[name] = cfg
    ref = {k: cfgs["extension"][k] for k in DETECTION_KEYS}
    for name, cfg in cfgs.items():
        got = {k: cfg[k] for k in DETECTION_KEYS}
        if got != ref:
            raise SystemExit(f"CFG mismatch: {name} {got} != extension {ref}")
    print("CFG (parsed from source; extension == mini == dual-page):")
    print("  " + "  ".join(f"{k}={int(v) if v == int(v) else v}" for k, v in ref.items()))
    return ref


def extension_speeds(times, dist_m) -> list:
    """Offline model of the extension's pollDistance() at an ideal 1 Hz tick."""
    dist_hist, speed_hist = [], []
    cur = 0.0
    out = []
    for i, t in enumerate(times):
        if i > 0 and int(round(t)) == t and int(round(t)) % 5 == 0:
            km = dist_m[i] / 1000.0
            dist_hist.append((t, km))
            if len(dist_hist) > 10:
                dist_hist.pop(0)
            if len(dist_hist) >= 3:
                first_t, first_km = dist_hist[0]
                dt = t - first_t
                if dt >= 8:
                    v = (km - first_km) * 1000.0 / dt
                    if 0.5 < v < 6.0:
                        speed_hist.append(v)
                        if len(speed_hist) > 5:
                            speed_hist.pop(0)
                        cur = sorted(speed_hist)[len(speed_hist) // 2]
        out.append(cur)
    return out


def ema_speeds(sp) -> list:
    """The speed smoothing used by tools/label_stats_all.py."""
    cur = None
    out = []
    for s in sp:
        v = s if (s and s > 0.3) else None
        cur = v if (v is not None and cur is None) else (
            cur * 0.95 + v * 0.05 if (v is not None and cur is not None) else cur)
        out.append(cur)
    return out


def find_node() -> str:
    node = os.environ.get("NODE") or shutil.which("node")
    if node:
        return node
    fallback = Path(os.environ.get("USERPROFILE", "")) / ".dsh/dsh-runtimes/dsh-primary-runtime/dependencies/node/bin/node.exe"
    if fallback.exists():
        return str(fallback)
    raise SystemExit("node not found; set NODE=<path to node.exe>")


def replay(js_path: Path, series: list) -> list:
    node = find_node()
    harness = HERE / "replay_v104.cjs"
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(series, f)
        tmp = f.name
    try:
        proc = subprocess.run([node, str(harness), str(js_path), tmp],
                              capture_output=True, text=True, encoding="utf-8", timeout=120)
        if proc.returncode != 0:
            raise SystemExit(f"replay failed: {proc.stderr[:2000]}")
        return json.loads(proc.stdout)
    finally:
        os.unlink(tmp)


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    check_cfgs()
    js = SOURCES["extension"]
    print(f"\nReplaying actual source: {js.relative_to(REPO)}")

    totals = {"app-speed": dict(tp=0, fp=0, fn=0, tn=0), "ema-speed": dict(tp=0, fp=0, fn=0, tn=0)}
    n_labels = 0
    for case in CASES:
        act = runlib.load(case["gpx"])
        times, dist, sp, hr, cad, _ele = runlib._series(act)
        start = act.points[0].t.astimezone(runlib.LOCAL_TZ)
        clock = bool(case["start"])
        if clock:
            hh, mm, ss = map(int, case["start"].split(":"))
            start = start.replace(hour=hh, minute=mm, second=ss, microsecond=0)

        variants = {
            "app-speed": extension_speeds(times, dist),
            "ema-speed": ema_speeds(sp),
        }
        phases_by = {k: replay(js, [[times[i], hr[i], cad[i], variants[k][i]] for i in range(len(times))])
                     for k in variants}
        print(f"\n== {case['name']}  ({len(times)} s, {len(case['labels'])} labels)"
              + (f"  start {start.strftime('%H:%M:%S')}" if clock else "  start offset (unknown clock)"))
        # Point-level stats hide alarms that fall between labels, so also list every
        # contiguous flagged segment (SUSPECT or LOCK) produced by the app-speed replay.
        eps = []
        cur = None
        for i, ph in enumerate(phases_by["app-speed"]):
            if ph in ("SUSPECT", "LOCK"):
                if cur is None:
                    cur = [i, i, ph]
                cur[1] = i
                if ph == "LOCK":
                    cur[2] = "LOCK"
            elif cur is not None:
                eps.append(cur)
                cur = None
        if cur is not None:
            eps.append(cur)
        ep_txt = "; ".join(
            f"{times[a]//60:.0f}:{times[a]%60:02.0f}-{times[b]//60:.0f}:{times[b]%60:02.0f} {kind}({times[b]-times[a]+1:.0f}s)"
            for a, b, kind in eps
        ) or "none"
        print(f"  flagged episodes ({len(eps)}): {ep_txt}")
        for lab, manual in case["labels"]:
            if clock:
                hh, mm = map(int, lab.split(":"))
                target = start.replace(hour=hh, minute=mm, second=0, microsecond=0)
                ts = (target - start).total_seconds()
                lab_txt = f"{hh:02d}:{mm:02d}"
            else:
                ts = float(lab)
                lab_txt = f"+{int(ts)//60}:{int(ts)%60:02d}"
            i = min(range(len(times)), key=lambda k: abs(times[k] - ts))
            diff = hr[i] - manual
            truth = abs(diff) > 20
            n_labels += 1
            parts = []
            for k in ("app-speed", "ema-speed"):
                st = phases_by[k][i]
                flagged = st in ("SUSPECT", "LOCK")
                res = ("tp" if truth and flagged else "fp" if flagged
                       else "fn" if truth else "tn")
                totals[k][res] += 1
                parts.append(f"{st:8s} {res.upper()}")
            print(f"  {lab_txt:6s} watch {hr[i]:3.0f} cad {cad[i]:3.0f} manual {manual:3d} diff {diff:+3.0f} "
                  f"speed {variants['app-speed'][i]:.2f} | app-speed: {parts[0]} | ema-speed: {parts[1]}")

    print(f"\nLabels: {n_labels}  (artifact labels: |watch-manual|>20 = {totals['app-speed']['tp'] + totals['app-speed']['fn']}; "
          f"non-artifact = {totals['app-speed']['fp'] + totals['app-speed']['tn']})")
    for k in ("app-speed", "ema-speed"):
        t = totals[k]
        print(f"  {k:10s} TP={t['tp']}  FN={t['fn']}  FP={t['fp']}  TN={t['tn']}  "
              f"| recall {t['tp']}/{t['tp']+t['fn']}  false-alarm {t['fp']}/{t['fp']+t['tn']}")
    print("\nNote: 1 Hz ideal replay; real device ticks are throttled while the screen is off.")
    print("Label criterion: artifact iff |watch HR - manual pulse| > 20 bpm (same as label_stats_all.py).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
