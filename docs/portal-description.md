# 门户文案 — HR Trust Guard（2026 Zepp OS Hackathon）

## App name
HR Trust Guard

## One line
A trust signal for optical heart rate: when the number may be wrong, it tells you to switch to effort.

## Full description (English — paste into the portal)

Optical heart-rate sensors can lock onto cadence in the cold: the watch shows a heart rate that is really your step rate. Easy runs look hard, heart-rate-led plans stop matching reality, and you start chasing a number.

HR Trust Guard does not try to correct your heart rate. It gives you a trust signal. A rule-based state machine watches heart rate, cadence and pace. When the measured heart rate keeps mirroring cadence for 10 seconds it shows CHECK PULSE; after 15 more seconds it latches HR MAY BE WRONG, hides the number, vibrates once, and tells you to switch to effort. The alert stays for at least two minutes and does not flicker, and release requires 30 seconds of stable recovery evidence.

Two forms, one codebase:
- Workout Extension: runs inside the native workout screen, screen can be off — this is the real product form.
- Standalone Mini Program: the App Store build. It includes a replay of a real winter run (clearly labelled DEMO) so the states can be inspected indoors.

Calibrated on 3 labelled winter runs with manual pulse checks every 8–10 minutes (Harbin, December 2026, about −10 to −15 °C). We deliberately flag only the cadence-proximity pattern; borderline discrepancies are left unflagged to avoid false alarms. Not a medical device.

At low intensity (heart rate below 140) it shows EASY EFFORT instead of an alert, so easy runs are never treated as a sensor problem. Round and square screens verified; English and Chinese; no account, no network, no SDK, no data collection. Open source: github.com/BLD-design/hr-trust-guard

## Full description (Chinese — paste into the portal)

光电心率在低温、高步频跑步时可能把步频误当成心率——手表显示的"心率"其实是步频。轻松跑看起来像高强度，以心率为核心的训练失去意义，跑者开始被错误数字牵着走。

HR Trust Guard 不做心率校正，它给跑者的是一条**信任信号**。规则状态机同时观察心率、步频与配速：当测量心率持续贴近步频 10 秒，显示 CHECK PULSE；再持续 15 秒，锁定为 HR MAY BE WRONG，隐藏心率数字，震动一次，并提示切换到体感。警告至少保持两分钟、不闪烁；解除需要 30 秒稳定的恢复证据。

两种形态，同一套代码：
- 运动扩展：运行在原生运动界面内，熄屏也能工作——这是真实使用形态；
- 独立 Mini Program：商店上架版本，内含一次真实冬跑的回放（明确标注 DEMO），评委在室内也能看到完整状态变化。

基于 3 次带标签的冬跑校准，每 8–10 分钟手动摸脉搏核对（哈尔滨，2026 年 12 月，约 −10 至 −15 °C）。我们刻意只对"心率贴近步频"的模式报警，边界情况不报警，以减少误报。非医疗设备。

低强度时（心率低于 140）显示“轻松跑”，不会把轻松跑误判为传感器异常。已验证圆屏与方屏；支持中英文；不联网、不上传 健康数据、不需要账号、不集成 SDK。开源地址：github.com/BLD-design/hr-trust-guard
