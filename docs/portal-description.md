# 门户文案 — HR Trust Guard（2026 Zepp OS Hackathon）

## App name
HR Trust Guard

## One line
A trust signal for optical heart rate: when the number may be wrong, it tells you to switch to effort.

## Full description (English — paste into the portal)

Optical heart-rate sensors can lock onto cadence in the cold: the watch shows a heart rate that is really your step rate. Easy runs look hard, heart-rate-led plans stop matching reality, and you start chasing a number.

HR Trust Guard does not try to correct your heart rate. It gives you a trust signal. A rule-based state machine watches heart rate, cadence and pace. When the measured heart rate keeps mirroring cadence for 10 seconds it shows CHECK PULSE; after 15 more seconds it latches HR MAY BE WRONG, hides the number, vibrates once, and tells you to switch to effort. The alert stays for at least two minutes and does not flicker, and release requires 30 seconds of stable recovery evidence. Without a valid pace the app can show CHECK PULSE but never LOCK.

Two forms, one codebase:
- Standalone Mini Program: **this is what the Zepp App Store installs**. It supports round and square screens and includes a replay of a real winter run (clearly labelled DEMO) so the states can be inspected indoors.
- Workout Extension: runs inside the native workout screen, screen can be off. It exists only in the separate dual-form build (Workout Extension + Mini Program page), available from the open-source repository as a Cheetah Pro 480 round-screen preview; it is not part of the store package.

In the Mini Program, `LIVE MODE` is the default home selection (`WATCH DEMO` is one crown notch away). Until GPS gets a fix the source line reads `LIVE · STEP CADENCE · GPS SEARCHING`; cadence is estimated from a sliding 5-second step window (first value after about a second) and falls back to `Cadence --` when you stop.

v1.0.5 (in preparation) adds a visible RECOVERING phase during the two-minute cooldown after release: Reliability shows `--`, the timer is labelled as the last lock, the lock timer uses real elapsed time, and every LOCK entry vibrates again (including a later LOCK in the same session). After the cooldown ends, the normal display resumes and Reliability is computed again, still labelled as the last lock. v1.0.4 (code 37) is live on the Zepp App Store (approved 2026-12-23).

Calibrated on four labelled winter runs (2026-12-06/07/08/09; 23 manual pulse points, ~3–7 min apart), followed by per-kilometre manual checks in five later runs (12-17 to 12-22; Harbin, winter 2026, about −10 to −15 °C). All manual pulses were taken by the author; single subject; not independently validated. We deliberately flag only the cadence-proximity pattern; borderline discrepancies are left unflagged to avoid false alarms. Not a medical device.

At low intensity (heart rate below 140) it shows EASY EFFORT instead of an alert, so easy runs are never treated as a sensor problem. English and Simplified Chinese UI (standalone app and dual-form page; extension widget localisation added in v1.0.5, falls back to English if locale resources are unavailable). No account, no network, no SDK, no data collection. Open source: github.com/BLD-design/hr-trust-guard

## Full description (Chinese — paste into the portal)

光电心率在低温、高步频跑步时可能把步频误当成心率——手表显示的"心率"其实是步频。轻松跑看起来像高强度，以心率为核心的训练失去意义，跑者开始被错误数字牵着走。

HR Trust Guard 不做心率校正，它给跑者的是一条**信任信号**。规则状态机同时观察心率、步频与配速：当测量心率持续贴近步频 10 秒，显示 CHECK PULSE；再持续 15 秒，锁定为 HR MAY BE WRONG，隐藏心率数字，震动一次，并提示切换到体感。警告至少保持两分钟、不闪烁；解除需要 30 秒稳定的恢复证据。缺少有效配速时最多提示 CHECK PULSE，不会进入 LOCK。

两种形态，同一套代码：
- 独立 Mini Program：**商店安装的就是这一形态**，支持圆屏与方屏，内含一次真实冬跑的回放（明确标注 DEMO），评委在室内也能看到完整状态变化。
- 运动扩展（Workout Extension）：运行在原生运动界面内，熄屏也能工作。它只存在于单独的 dual 构建（Workout Extension + Mini Program 页面）中，目前作为 Cheetah Pro 480 圆屏预览从开源仓库提供，不在商店安装包内。

mini 首页默认选中 `LIVE MODE`（`WATCH DEMO` 只需转一格）；GPS 未定位时来源行显示 `实时 · 计步步频 · GPS 定位中`；步频由最近 5 秒的计步窗口估算（约 1 秒后出首个值），停下后回落为 `步频 --`。

v1.0.5（准备中）在解除后的两分钟冷却期显示「恢复观察中 / RECOVERING」：Reliability 显示 `--`，计时标注为「上次锁定」，锁定计时使用真实时长；每次进入 LOCK 都会震动（含同一次会话中的后续 LOCK）。冷却结束后恢复正常显示并重新计算 Reliability，计时仍标「上次锁定」。当前商店版本为 v1.0.4（code 37，2026-12-23 通过审核并上架）。

基于 4 次带标签冬跑校准（2026-12-06/07/08/09；23 个手动脉搏点，间隔约 3–7 分钟），之后 12-17~12-22 的 5 次跑步按每公里 1 次手动核对（哈尔滨，2026 年冬，约 −10 至 −15 °C）。全部为作者本人手动测量、单受试者、非独立验证。我们刻意只对"心率贴近步频"的模式报警，边界情况不报警，以减少误报。非医疗设备。

低强度时（心率低于 140）显示“轻松跑 / EASY EFFORT”，不会把轻松跑误判为传感器异常。UI 支持 English / 简体中文（独立应用与双形态页面；扩展 widget 自 v1.0.5 起加入本地化，运行环境未提供本地化资源时回退英文）。不联网、不上传健康数据、不需要账号、不集成 SDK。开源地址：github.com/BLD-design/hr-trust-guard
