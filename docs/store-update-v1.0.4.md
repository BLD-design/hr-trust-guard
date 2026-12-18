# v1.0.4 — store version upgrade notes

## English

Version 1.0.4

- New EASY EFFORT state: when cadence shows you are running but heart rate is below 140, the app shows "EASY EFFORT — HR below 140 · no alert needed" instead of STANDBY.
- Running detection now uses cadence only, so easy cold-weather runs are no longer treated as "not running".
- Pace display is smoother: it now uses a distance/speed window (extension) and a GPS median filter (Mini Program), so it no longer jumps to implausible values during short walk breaks at kilometre marks.
- Removed the redundant "Rotate crown · press to start" footer and moved the home screen content down for a cleaner layout.

No data collection changes: fully on-device, no account, no network, no SDK.

## 中文

版本 1.0.4

- 新增「轻松跑 / EASY EFFORT」状态：步频显示正在跑步、但心率低于 140 时，不再显示 STANDBY，而是提示"心率偏低、无需报警"。
- 跑动判定改为仅基于步频，冬季轻松跑不再被误判为"未开始"。
- 配速显示更平滑：扩展版按距离窗口计算速度，mini 版对 GPS 速度取中位数；在公里点停下摸脉搏/快走时不再出现 4 分多的异常配速。
- 移除底部多余的 "Rotate crown · press to start" 提示，首页内容下移，界面更整洁。

不涉及数据采集变化：完全本地运行、无账号、不联网、不集成 SDK。

## Package

`1139729-HR_Trust_Guard-1.0.4-20261218125640.zab` (364 KB, code 37)
