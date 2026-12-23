# 真机测试清单（v0.7.0 融合版 · 2026-12-07 起）

> **历史文档（v0.7.0 时期，2026-12-07）**：文中状态名（HR CHECK / HR DRIFT / CADENCE LOCK）、ρ/刚性规则与「每 10–15 分钟」脉搏间隔均为旧方案，不代表现行算法；现行阈值/状态机见 README.md 的 Detection approach 与代码 CFG（v1.0.5）。

## 安装
扫 `zeppos/docs/preview_v070_qr.png`（0.7.0，Cheetah Pro，12-13 过期），装前删旧版。

## 跑前
1. Zepp App → 开发者模式 → 小程序 → HR Trust Guard → **打开日志收集**
2. 手表：运动 → 跑步 → 运动扩展 → 选 HR Trust Guard

## 跑步中（关键：手动脉搏标签）
**每 10–15 分钟做一次 15 秒颈动脉计数 ×4**，记下：
- 时间点（第几分钟）
- 手动脉搏值
- 当时手表显示：HR、Cadence、状态文字（DATA LOOKS OK / HR CHECK / HR DRIFT / CADENCE LOCK）

尤其在这几种情况必测：
- 状态变成 **HR CHECK** 或 **HR DRIFT** 时
- 状态变成 **CADENCE LOCK** 时（此时 HR 数字应显示 `--`）
- 出现震动时

## 截图
1. 正常状态（DATA LOOKS OK + 心率 + 步频 + Δpace-HR）
2. HR CHECK / HR DRIFT 状态
3. CADENCE LOCK 状态（HR 显示 `--`、Reliability 0%）
4. 跑完：日志页截图（App 日志 + 设备日志）

## 回传
- 每次脉搏核对的时间/手动值/表显值/状态
- 截图 3–4 张
- 天气、温度、配速区间
- App 内的日志（含每 10 秒一行的 `s ...` 记录）

## 说明（v0.7.0 逻辑）
- 前 5–10 分钟在建立配速-HR 模型，通常会显示 DATA LOOKS OK，属正常
- 若 GPS/配速数据缺失，「Δpace-HR」显示 `--`，此时不会误报 LOCK（安全策略）
- LOCK = ρ≤1.2% + 残差≥20 + 刚性≤2 + 持续 30s；SUSPECT 只提示、不震动
