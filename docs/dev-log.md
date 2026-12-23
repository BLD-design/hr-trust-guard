# 开发记录 · HR Trust Guard

> **开发日志（按日期，历史）**：以下为当时的开发记录，不代表现行行为。`5 个伪影全中` 只指 12-07 的 5 个 +20 以上伪影点；同次 12:51（+17）边界点被 SUSPECT 计为 FP；旧规则另报 8:54/30:54 两个 LOCK 误报。现行算法与阈值见 README.md 的 Detection approach 与代码 CFG（v1.0.5）。

## 2026-12-04 真机测试结论（Cheetah Pro）

| 版本 | 内容 | 结果 |
|---|---|---|
| 0.1.0 | 完整版（HeartRate + getSportData cadence + Vibrator） | 扩展页空白、仍可滑动 → 模块加载/初始化崩溃 |
| 0.1.1 | 纯静态 UI（黑底白字） | ✅ 正常显示，日志无报错 → 渲染/页面配置没问题 |
| 0.2.0 | 静态 UI + `HeartRate` 传感器（try/catch） | ❌ 状态显示 "HeartRate ERR"，无心率数字；日志未见 v0.2.0 行（可能未刷新/未收集） |

**关键结论：Workout Extension 数据页环境里 `@zos/sensor` 的 HeartRate 传感器不可用（至少当前 API_LEVEL 3.7 / Cheetah Pro）。**

## 2026-12-05 根因已找到

v0.2.0 的 "HeartRate ERR" 不是环境不支持，而是 **app.json 少写了心率权限**：
`@zos/sensor` HeartRate 的 permission code 是 `data:user.hd.heart_rate`（v0.2.0 只写了 `data:user.hd.workout`，是给 getSportData 用的）。
→ v0.3.0 已补上两个权限，重新构建待真机验证。

## 2026-12-05 已打通（v0.3.0 真机验证）
- 心率数字 ✅、Cadence ✅、状态 "HR looks valid" ✅
- 日志：`v0.3.0 init start` → `HeartRate subscribed` → `init done`
- 结论：权限补齐后，Workout Extension 里 HeartRate + getSportData(cadence) 都可用

## v0.4.0（已构建，待真机）
- 可信度评分（5 分钟窗口）+ 锁频计时
- 三态：Measuring / HR looks valid / CADENCE LOCK（黄 + 震动）

## 待验证的替代方案（明天）

1. **`getSportData` 是否支持心率**：文档 SportType 列表没有 HR，但实测可试 `type: "heart_rate"` / `"hr"`，看是否返回。
   - cadence 已知有：`getSportData({type:"cadence"})`。
2. **数据页里用 `@zos/sensor` 的 Workout / 其他传感器**是否可用。
3. **普通小程序（非扩展）**：`HeartRate.onCurrentChange` 在普通 App 里可用（官方示例支持），但无法在运动界面实时显示 → 只能做"跑前/跑后"工具，产品价值下降。
4. **混合方案**：普通小程序读心率 + 用户手动开始；或扩展只显示系统 SPORT_DATA（HR/步频）并做静态指导，不实时计算。
5. 如果 HR 拿不到而 cadence 能拿到：可以用 **步频突变 + 配速/心率区间**的弱判断，但产品力弱。

## 下一步（12-05）

- [ ] 读 `getSportData` 实际可用 type（文档/模拟器实测）
- [ ] 查 Workout Extension 是否允许 `HeartRate`，看官方示例/FAQ
- [ ] 确定最终架构（扩展 vs 普通 App vs 混合）
- [ ] 更新 product-spec 与提交策略（QR 截止 2027-01-05，App Store 截止 2027-01-16）

## 提醒

- preview QR 有效期 7 天，最终 Balance 3 版要在 1 月初重新生成
- 门户已填：名称 HR Trust Guard、类别 Pro Sports & Outdoor、App ID 1139729（待确认保存）


## 2026-12-07 第二次真机测试（带 9 个脉搏标签）

- 9 个脉搏点对齐结果：5 个伪影（表显比手动高 27–41 bpm）、4 个正常
- v0.7.1 全部判为 TRUSTED → 0 检出（滚动模型被漂移污染 + 相对阈值过严）
- 校准出 v0.8.0 规则：绝对 Δ + 高心率 + 慢配速 + 上升趋势 + LOCK 锁存
- 离线回放：12-07 的 5 个伪影点全部检出，12-06 的 40 分钟点也命中


## 2026-12-07 v0.8.3：强震动提醒

- LOCK 进入时使用 VIBRATOR_SCENE_STRONG_REMINDER（1.2 秒内 4 次高强度震动），替代原来的单次模式 27
- 设计意图：LOCK 是一个明确信号，震到即意味着后续心率数据大概率不可信，应切换为体感
- 产品决定：不做 60 秒重复提醒（避免打扰），只在进入 LOCK 时给一次强提醒
