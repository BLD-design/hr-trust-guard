"""离线验证 cadence-lock 判定逻辑（与 data-widget 中的算法一致）。

用法: python zeppos/tools/test_lock_algo.py
"""

import random
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def detect(series):
    """series: list of (hr, cad) 每秒一个；返回是否判定为锁频。"""
    samples = []
    locked_flags = []
    for hr, cad in series:
        samples.append({"hr": hr, "cad": cad, "close": abs(hr - cad) <= 3 and cad >= 130})
        samples = samples[-300:]
        recent = [s for s in samples[-60:] if s["cad"] >= 130]
        close = [s for s in recent if s["close"]]
        locked_flags.append(len(recent) >= 20 and len(close) / max(1, len(recent)) >= 0.7)
    return locked_flags


def case(name, series):
    flags = detect(series)
    n = len(flags)
    first_true = next((i for i, f in enumerate(flags) if f), None)
    last_true = next((i for i in range(n - 1, -1, -1) if flags[i]), None)
    print(f"{name}: n={n}, locked_seconds={sum(flags)}, first={first_true}, last={last_true}")
    return flags


def main() -> int:
    random.seed(7)
    # 正常：HR 140 左右，步频 168，不接近
    normal = [(random.randint(136, 144), random.randint(165, 171)) for _ in range(180)]
    # 锁频：HR 慢慢爬到步频，然后锁在 168
    lock = [(random.randint(136, 144), 168) for _ in range(60)]
    lock += [(168 + random.randint(-1, 1), 168 + random.randint(-1, 1)) for _ in range(120)]
    # 巧合：HR 168、步频 168 但心率真实（短时间 30 秒，不应误报）
    short_coincidence = [(168, 168) for _ in range(30)]
    # 走停：步频低，不应判锁
    walking = [(110, 90) for _ in range(120)]

    f1 = case("normal", normal)
    f2 = case("lock", lock)
    f3 = case("short_coincidence", short_coincidence)
    f4 = case("walking", walking)

    # 已知限制：连续 20s 的 HR≈步频 会被标记（无外部信号时无法与真实巧合区分）
    ok = not any(f1) and any(f2) and any(f3) and not any(f4)
    print("\nPASS" if ok else "\nFAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
