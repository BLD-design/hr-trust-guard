# 演示视频制作包（中文版）— HR Trust Guard

目标：2026 Zepp OS 全球线上黑客松提交用。
最终上传限制：**≤ 20 MB**，40–45 秒成片建议导出 **1080p、约 3.5 Mbps**（或 720p、约 3 Mbps）。

## 成片规格

| 项目 | 要求 |
|---|---|
| 时长 | 40–45 秒 |
| 分辨率 | 1920×1080（16:9），30fps |
| 声音 | 英文旁白 + 很轻的背景音乐；不需要现场收音 |
| 字幕 | 英文硬字幕（`英文字幕.srt` 已配好） |
| 风格 | 纪录片感、冷静、不煽情 |

## 分镜表（6 个镜头）

| # | 时间 | 镜头 | 拍什么 | 英文旁白（录音用） | 中文意思 |
|---|---|---|---|---|---|
| 1 | 0–5s | 田径场低角度 | 脚落在跑道上、雪地/呼气白雾。手机贴近地面或放低，主摄、1080p30、开运动防抖 | Winter. Minus fifteen. Your watch says your heart rate is one sixty-five. | 冬天，零下十五度。手表说你的心率是 165。 |
| 2 | 5–12s | 胸口高度、跑动 | 找朋友拍你跑步，手表清晰可见；再切：手指摸颈动脉（手动测脉搏）与表盘同框 | But my pulse was one thirty-five. The optical sensor had locked onto my cadence — a false reading, dressed up as data. | 但我的脉搏是 135。光电传感器锁到了我的步频上——一个伪装成数据的错误读数。 |
| 3 | 12–18s | 表盘微距 | 从应用列表打开 **HR Trust Guard**（进入演示模式），画面显示 `CHECK PULSE`，表盘占满画面 | Cadence lock. It happens in the cold, at high step rates. Most watches never tell you. | 踏频锁。它发生在低温、高步频时。大多数手表不会告诉你。 |
| 4 | 18–28s | 表盘微距 + 震动 | 演示推进到 `HR MAY BE WRONG`（心率变 `--`）并震动，保持这个镜头拍完震动过程 | HR Trust Guard does. It waits ten seconds, then fifteen more — and shows one clear signal: switch to effort. | HR Trust Guard 会告诉你。它先等 10 秒，再等 15 秒，然后给出一个明确信号：切换到体感。 |
| 5 | 28–36s | 数据/回放 | 用回放动画或录屏：心率上升而步频平稳。拍不了就插现成的 `演示回放.gif` | It doesn't fix your heart rate. It fixes your decision. | 它不修正你的心率，它修正你的决定。 |
| 6 | 36–42s | 结尾卡 | 黑底文字：**HR Trust Guard / Run by feel.** + `github.com/BLD-design/hr-trust-guard` | HR Trust Guard. Run by feel. | HR Trust Guard，按体感跑。 |

> 旁白只能用英文版录音；中文列只是帮你理解含义，不要录中文。

## 拍摄要点（华为 nova 14 Ultra）

- 用**主摄**，**1080p / 30fps**，打开「运动防抖」，**不要数码变焦**
- 表盘特写：屏幕亮度调到最高、擦干净、镜头与表盘成 30–45° 避免反光；手机靠墙/靠栏杆/放桌上拍更稳
- 手动脉搏镜头：静止拍，手在颈部、手表同框，最容易出片
- 跑动镜头：找朋友帮拍，每条 10–15 秒，多拍 2–3 条
- 每个动作前后多录 2 秒，方便剪辑
- **不用录现场声**，旁白后期配

## 英文旁白录制

完整稿：`英文旁白稿.txt`（约 100 词、40 秒）

- 语速：纪录片节奏，平静、低沉；句间停 0.3–0.5 秒；最后一句放慢
- 找专业配音：ElevenLabs / Azure TTS（稳定性 50%、语速 0.9×、中性美音或英音），或 Fiverr 真人（$10–50）
- 录音时离麦克风 15–20cm，房间安静、无回声

## 剪辑

1. **先按旁白剪画面**（不是反过来）
2. 第 3–5 个镜头可插入演示 GIF / 表盘录屏（真实数据，明确标注 DEMO）
3. 导入 `英文字幕.srt` 做硬字幕
4. 背景音乐：极简、音量压到旁白之下约 −20 dB
5. 导出：1080p、H.264、约 3.5 Mbps → 42 秒约 18–20 MB

## 没时间实拍的兜底方案

用以下素材 30 分钟就能剪出一版真实、诚实的视频：

- 开场卡 `title-card.png`
- 真实回放 `演示回放.gif`（2026-12-07 冬跑数据）
- 结尾卡 `end-card.png`
- 同一份英文旁白 + `英文字幕.srt`

成片标注 DEMO，不冒充实时数据。
