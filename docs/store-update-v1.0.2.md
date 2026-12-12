# v1.0.2 — store version upgrade notes

## English (paste into "release notes" / update description)

Version 1.0.2

- New EASY EFFORT state: when cadence shows you are running but heart rate is below 140, the app now shows "EASY EFFORT — HR below 140 · no alert needed" instead of STANDBY. Easy cold-weather runs are no longer treated as "not running".
- Running detection is now based on cadence, so the app no longer depends on heart rate to know whether you are moving.
- Removed the redundant "Rotate crown · press to start" footer and moved the home screen content down for a cleaner layout.

No data collection changes. Still fully on-device, no account, no network, no SDK.

## 中文（更新说明）

版本 1.0.2

- 新增「轻松跑 / EASY EFFORT」状态：步频显示正在跑步、但心率低于 140 时，不再显示 STANDBY，而是提示"心率偏低、无需报警"，避免冬季轻松跑被误判为未开始。
- 跑动判定改为基于步频，不再依赖心率判断是否在跑。
- 移除多余的 "Rotate crown · press to start" 底部提示，首页内容下移，界面更整洁。

不涉及数据采集变化：仍然完全本地运行、无账号、不联网、不集成 SDK。

## Submit checklist

1. 控制台 → 应用 → HR Trust Guard → 版本升级
2. 上传 `1139729-HR_Trust_Guard-1.0.2-20261212100126.zab`
3. 版本号 1.0.2（code 35）
4. 粘贴更新说明
5. 提交审核
