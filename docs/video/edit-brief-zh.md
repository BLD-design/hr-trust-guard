# 剪映剪辑执行单 — HR Trust Guard AI 版（约 36 秒）

素材目录：`HR-Trust-Guard-视频素材\AI版-素材\`
提示词：`AI版-四镜头提示词.md`

## 总体

| 项目 | 值 |
|---|---|
| 画布 | 1920×1080，16:9 |
| 帧率 | 24 或 30 fps |
| 时长 | 36 秒 |
| 导出 | H.264，1080p，约 4 Mbps，**≤ 20 MB** |
| 音乐 | 极简氛围，音量 −20 dB；旁白/字幕为主 |
| 字幕 | 英文硬字幕（文案见下） |
| 禁止 | 水印、平台 logo、AI 生成的文字/数字/UI |

## 轨道结构（剪映）

```
V1  背景：AI 生成的 4 段空镜（每段 6–10 秒）
V2  数据/UI 叠加：chart、ui-check-pulse、ui-lock、algorithm-diagram
V3  文字叠加：bpm-169、CADENCE LOCK、chase/run 标签、品牌字、结尾卡
V4  字幕（英文，硬字幕）
A1  背景音乐（低音量）
A2  音效：叮（镜头三 UI 切换）、低频震动（LOCK 出现）
```

## 时间轴

| 时间 | V1 背景 | V2/V3 叠加 | 字幕 |
|---|---|---|---|
| 0–6 s | 镜头一：冰封跑道缓慢旋转 | `bpm-169.png` 中部淡入；角落 `logo-wordmark.png` | Winter. Your pace is easy (6:30), but your heart rate says 169. |
| 6–10 s | 镜头一延续（推近） | 无 | — |
| 10–18 s | 镜头二：两条发光线条汇合 | `chart-hr-cadence.png` 淡入；汇合瞬间 `label-cadence-lock.png` 弹出；音效：叮 | Your watch is lying. It's a PPG cadence lock. |
| 18–26 s | 镜头三：暗色科技网格 + 中央圆形光区 | `ui-check-pulse-1000.png` 淡入 → 22 s 切 `ui-lock-1000.png`；切换时音效：叮；出现 LOCK 时加低频震动音 | Meet HR Trust Guard: one clear, stable signal. |
| 26–30 s | 镜头四：单线分叉为两条 | `label-chase-number.png`（灰）与 `label-run-by-feel.png`（绿）分别贴到两条线末端 | It doesn't fix the heart rate. It fixes the decision. |
| 30–36 s | 淡出到黑 | `algorithm-diagram.png` 或 `code-snippet.png` 淡入 2 秒，再 `end-card.png` 收尾 | Open-source on GitHub. Run by feel. |

## 关键细节

1. **所有文字/数字/UI 用 PNG 叠加**，不要用剪映文字重打（字体不一致），也不让 AI 生成
2. UI 截图出现时要保留画面里的 `DEMO · REAL RUN REPLAY` 标注，不冒充实时
3. `chart-hr-cadence.png` 是 2026-12-08 真实数据；橙线心率上升、青线步频平稳
4. 转场只用淡入淡出/慢推，不要花哨转场
5. 字幕位置固定在底部安全区，避免被播放器进度条遮住

## 导出与检查

导出后逐项检查：
- [ ] 时长 34–38 秒
- [ ] 文件 ≤20 MB
- [ ] 1920×1080，无黑边
- [ ] 所有文字清晰、无变形（尤其 169、CADENCE LOCK、UI 里的数字）
- [ ] 无 AI 擅自生成的文字
- [ ] 结尾卡含 GitHub 地址

完成后把成片发我，我对比我们的动效版，选完成度更高的提交。
