# v1.0.5 — store version upgrade notes

## English

Version 1.0.5 (code 38)

- **Recovery is now explicit.** After HR MAY BE WRONG is released, the 2-minute cooldown shows **RECOVERING** instead of “DATA LOOKS OK”; Reliability is shown as `--`, and the timer is labelled **Last lock**. The normal state and a freshly computed Reliability return only after the cooldown ends.
- **Lock time is real time.** The lock timer now uses elapsed seconds instead of counting interval ticks, so it stays correct when the watch throttles timers with the screen off.
- **No false LOCK without pace.** Missing GPS pace can still reach CHECK PULSE, but never LOCK. This now applies to the extension too (it was already the case for the Mini Program).
- **Every LOCK vibrates again.** A later LOCK in the same session (or in the DEMO loop) gets its own vibration; previously the Mini Program stayed silent after the first one.
- **Leaving LIVE stops sensors.** Pressing back to the in-app home in the Mini Program now releases heart rate + GPS and clears stale detection values; entering LIVE again starts clean.
- **Dual-form page synced.** The standalone page in the dual-form build now matches the Mini Program page: strong reminder vibration on LOCK (fixed a missing constant import), stops after 1.4 s, hidden status bar.
- **Extension UI in Chinese + English.** The Workout Extension widget now uses the same English / Simplified Chinese strings as the page, falling back to English if locale resources are unavailable.
- **DEMO replay loops cleanly.** Each replay pass starts from a clean state instead of inheriting cooldown / lock timers from the previous pass.
- **Auto DEMO yields to a real workout.** If the extension entered its replay before cadence data arrived (for example, starting an outdoor run before GPS/cadence are ready), it now switches to live the moment real cadence arrives, instead of staying in DEMO for the whole run. The replay itself is still entered after ~10 s without cadence (opened outside a workout), and now also exits to live on real cadence.
- **Mini Program LIVE mode polish.** `LIVE MODE` is now the default home selection (`WATCH DEMO` is one crown notch away; returning home resets to LIVE). With no GPS fix the source line reads `LIVE · STEP CADENCE · GPS SEARCHING`. Cadence is computed from a sliding ≤5 s real-time step window, so the first reading appears after ~1 s instead of waiting for a 5-tick buffer, and falls to `Cadence --` when you stop.
- **No detection thresholds were changed.** LOCK 120 s / recovery 30 s / cooldown 120 s, Δ≤15→10, HR≥150→155, slope≥1, pace≥330 all stay as in v1.0.4. The 23-label replay result is unchanged (point-level 7 TP / 3 FN / 2 FP / 11 TN).

## 中文

版本 1.0.5（code 38）

- **恢复期有了明确显示**：`HR MAY BE WRONG` 解除后的 2 分钟冷却期显示「**恢复观察中 / RECOVERING**」，不再直接显示「数据正常」；Reliability 显示 `--`，计时改为「**上次锁定**」。冷却结束后才恢复正常判断并重新计算 Reliability。
- **锁定计时改为真实时长**：不再数 tick，熄屏被节流时锁定时长也不会缩水。
- **没有配速不再误锁**：缺 GPS 配速时最多提示 `CHECK PULSE`，绝不进入 `LOCK`；扩展版也统一为此口径。
- **每次 LOCK 都会震动**：同一次会话里的第二次 LOCK（以及 DEMO 循环中的后续 LOCK）也会重新震动；此前 mini 第一次之后不再震。
- **回首页会停传感器**：mini 从 LIVE 按返回回到应用内首页时，释放心率与 GPS 订阅并清空旧检测值/冷却计时；再进 LIVE 从干净状态开始。
- **双形态独立页同步**：修复了 dual 页 LOCK 不震动的问题（缺少常量导入；改用与 mini 一致的强提醒、1.4 s 后停止、隐藏状态栏）。
- **扩展页支持中文**：Workout Extension 现在与页面共用英文/简体中文字符串；若运行环境没有本地化资源则回退英文。
- **DEMO 循环干净重启**：循环第二遍不再继承上一遍的 cooldown / lock 计时。
- **自动 DEMO 遇到真实步频会退出**：若扩展页在步频数据到来前就进了回放（如 GPS/步频还没就绪就开跑），现在一旦拿到真实步频就立刻切回实时，不再整场停在 DEMO；无运动数据时仍约 10 s 后进入回放。
- **mini LIVE 体验完善**：首页默认选中 `LIVE MODE`（`WATCH DEMO` 只需转一格；回首页也会回到 LIVE）；GPS 未定位时来源行显示 `实时 · 计步步频 · GPS 定位中`；步频改用最近 ≤5 s 的真实时间计步窗口计算，首次出数从约 6 s 提前到约 1 s，停下后回落到 `步频 --`。
- **未改任何检测阈值**：LOCK 120 s / 恢复 30 s / 冷却 120 s、Δ≤15→10、HR≥150→155、slope≥1、pace≥330 都保持 v1.0.4；23 标签回放结果不变（按点 7 TP / 3 FN / 2 FP / 11 TN）。

## Package

- `heartguard-mini/dist/1139729-HR_Trust_Guard-1.0.5-20261223195619.zab` (378,890 bytes, code 38)
- Build source: `heartguard-mini/` (standalone Mini Program, store package). Dual-form build (preview only, Cheetah Pro): `heartguard/dist/1139729-HR_Trust_Guard-1.0.5-20261223195628.zab` (507,578 bytes, code 38, extType workout).

## Store upgrade note — English (196 chars, ≤200)

```
v1.0.5: RECOVERING during the 2-min cooldown with Reliability "--" and Last lock; real-time lock timer; no LOCK without pace; every LOCK vibrates; leaving LIVE stops sensors; extension Chinese UI.
```

## 商店更新说明 — 中文（99 字）

```
v1.0.5：解除后 2 分钟冷却期显示「恢复观察中」，可信度 --，计时标「上次锁定」；锁定计时改为真实时长；缺配速最多核对脉搏、不再锁定；每次 LOCK 都会震动；回首页停传感器；扩展支持中文。
```

## Verification done in this workspace

- `python zeppos/tools/validate_v104.py`: thresholds parsed from all three sources are identical; 23 labels still **7 TP / 3 FN / 2 FP / 11 TN** (point-level, ideal 1 Hz, extension replay).
- `node zeppos/tools/test_v105.cjs`: **85 checks pass** against the real extension + Mini Program source in a Node vm with Zepp OS stubs — missing pace → CHECK PULSE only, real-time lock duration (2:00 frozen, release at +120 s), RECOVERING / Reliability `--` / Last lock, cooldown ends at +120 s, second LOCK vibrates, back-to-home removes HR listener and stops GPS and clears state, re-enter re-subscribes, zh labels, English fallback, DEMO wrap resets state.
- Both packages build with `zeus build`; compiled bundles were inspected (mini = 10 zpk, no data-widget; dual = page + data-widget; `VIBRATOR_SCENE_STRONG_REMINDER` only; `RECOVERING` / `v1.0.5` present; zh locale includes 恢复观察中 / 上次锁定).

## Device verification status (2026-12-23)

- **Confirmed on device by the owner (2026-12-23):** v1.0.5 DUAL preview installed on Cheetah Pro; the extension widget renders Chinese in the STANDBY screen (`步频 -- / 配速 -- / 待机 / 等待心率与步频 / 可信度 -- · 锁定 0:00`) — so `@zos/i18n` works inside `data-widget`. The Mini Program also shows the new home layout (no footer) and Chinese LIVE MODE labels. In the DEMO replay the owner captured **`HR MAY BE WRONG` with `Reliability 0% · Lock 2:45` and then `RECOVERING` / `Recovery watch — keep it easy` / `Reliability -- · Last lock 3:30`** — the new cooldown display and real-time timer work on device.
- **Still to smoke-test on device:** the return from RECOVERING to `DATA LOOKS OK` after the 120 s cooldown, missing-GPS (CHECK PULSE only), second-LOCK vibration, back-to-home sensor release, and — for the new auto-DEMO exit — starting an outdoor run before cadence is ready and seeing the extension leave `DEMO · REAL RUN REPLAY` once real cadence arrives. Suggested sequence below:
  1. extension + mini: trigger a LOCK, let it release, check `RECOVERING / 恢复观察中`, `Reliability --`, `Last lock / 上次锁定`; after 120 s check NORMAL and a normal score;
  2. extension on a Chinese system: check the extension text is Chinese (and English if locale resources are missing);
  3. mini without GPS fix / treadmill: CHECK PULSE allowed, no LOCK;
  4. mini: return to home from LIVE, then re-enter LIVE; second LOCK vibrates;
  5. keep an eye on battery/behavior after back-to-home (HR/GPS should be released).
- Only the Mini Program is in the store package. Store screenshots were refreshed on 2026-12-23 from the v1.0.5 mini build (Balance 3 round + Cheetah Square simulator): 6 round × 360×360 (`store/screenshots/`), 5 square × 360×360 (`store/screenshots-square/`), 3 portal × 480×480 (`store/portal/`). Raw captures and generator: `store/raw-v1.0.5/`, `store/make_v105_assets.py`.
