# HR Trust Guard · 心率可信度守护

> **历史（v0.1 时期设计记录，已过时）**：以下为 2026-12-04 左右的早期方案（60 s 窗口、`|HR−步频| ≤ 3`、步频 ≥130、`Vibrator.setMode(27)`、v0.1 状态清单等）；现行实现与阈值见根目录 [README.md](../README.md)，勿按本文实现/验收。保留原文仅作历史记录。

2026 Zepp OS Global Online Hackathon 参赛项目（Pro Sports & Outdoor）。
**运动扩展（Workout Extension）**：跑步时实时检测光电心率「踏频锁」，失真时提醒跑者按体感跑。

## 技术方案（已确认可行）

- 形态：**Workout Extension 数据页**（Zepp OS 3.5 起；官方文档明确支持 Cheetah Pro / Cheetah / T-Rex 3 等）
- 实时数据：
  - 步频：`getSportData({ type: "cadence" })`（`@zos/app-access`，API_LEVEL 3.6）
  - 心率：`new HeartRate().onCurrentChange()` + `getCurrent()`（`@zos/sensor`）
  - 提醒：`Vibrator.setMode(27)` + `start()`
- 算法：滑动 60 秒窗口，`|HR − 步频| ≤ 3` 且步频 ≥130 的时间够长 → 判定踏频锁
- 纯本地，无网络、无 side service，无隐私数据上传

## 环境

- Node.js ≥ 14（本机用 DSH 自带 Node v24）
- Zeus CLI：已安装在 `zeppos/node_modules/.bin/zeus`（`@zeppos/zeus-cli` 1.10.3）
- 模拟器（可选）：Zepp OS Simulator（桌面端，需从文档页下载设备模拟器）
- 真机：Zepp App → 绑定设备页 → 开发者模式；`zeus preview` 生成二维码扫描安装

## 常用命令

在 `heartguard/` 目录下：

```powershell
# 设置环境（隔离 home/temp，避免写系统目录）
. ..\env.ps1

# 编译打包
zeus build          # 产物在 dist/*.zab

# 模拟器预览（需先打开 Zepp OS Simulator 的 Device Simulator）
zeus dev

# 真机预览（需 zeus login，扫码安装）
zeus preview

# 登录
zeus login
```

## 当前状态

- [x] 工程骨架（基于官方 `workout-extensions/3.5/running-data-assistant` 示例）
- [x] 编译通过（`dist/*.zab` 252 KB）
- [x] v0.1 实时监测逻辑 + 圆屏 UI
- [ ] 替换自己的 appId（在 console.zepp.com 创建应用后）
- [ ] 模拟器/真机验证传感器数据
- [ ] 跑后评分页（v0.2）
- [ ] 中英文案、图标、截图、演示视频、提交材料

## 参考

- [Workout Extension 文档](https://docs.zepp.com/docs/guides/workout-extension/intro/)
- [getSportData API](https://docs.zepp.com/docs/reference/device-app-api/newAPI/app-access/getSportData/)
- [SPORT_DATA 控件](https://docs.zepp.com/docs/reference/device-app-api/newAPI/ui/widget/SPORT_DATA/)
- [HeartRate 传感器](https://docs.zepp.com/docs/reference/device-app-api/newAPI/sensor/HeartRate/)
