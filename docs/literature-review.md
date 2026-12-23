# 文献调研：光电心率「踏频锁」、CLS 与信任设计

> 目的：为 HR Trust Guard（Zepp OS Workout Extension）建立科学依据、界定产品主张的边界、评估专利风险、指导 UI 文案。
> 方法：检索并核对了用户提供的 16 条文献/专利；标注「已验证」= 找到原文/摘要；「未验证」= 未能定位原文。警惕把「生理性 CLS」误当成「传感器错误」。

> **历史说明（2026-12-06）**：本文是立项初期的文献综述与设计建议；文中涉及具体算法实现的部分（尤其"对产品/算法的 3 条直接改进"）反映当时的早期方案，已按 2026-12-08 的更正注标注；现行算法、状态与阈值以 README.md 的 Detection approach 与代码 CFG 为准。

## 一句话结论

**「心率 ≈ 步频」既可能是传感器踏频锁（错误），也可能是生理性的心脏-运动同步（CLS，真实心率）。** 我们的产品必须把输出设计成「疑似 + 建议核对」，而不是断言心率错误。这正是 HCI 文献（CHI 2025 ambiguity、JMIR trust、arXiv data-expectation gap）强调的方向。

## 关键证据（按主题）

### A. 生理性 CLS：心率真的会与步频同步（不是传感器错）

| 文献 | 要点 | 对本产品的含义 |
|---|---|---|
| Kirby et al. 1989, J Appl Physiol 66(1):323–329, PMID 2917937 | 用心电 + 加速度计证明：在部分步行/跑步速度下，心率会与步频 entrain（cardiac-locomotor coupling），是正常生理现象 | 「HR≈步频」不能直接判定为传感器故障 |
| Nomura et al. 2003, Eur J Appl Physiol 89(3-4):221 | 比较跑步与骑行中的 cardiolocomotor synchronization | CLS 在跑步中更常见，跑步场景必须考虑 |
| Cerqueira et al. 2017, Eur J Appl Physiol 117(2):315–322 | 跑步中 CLS 的交叉评估（crossover assessment） | 同一跑者不同速度下 CLS 程度不同 |
| de Carvalho et al. 2021, Front Physiol 11:583030, PMID 33613299（已验证全文） | 16 名长距离跑者、10 个速度：自发 CLS 在 **2.7–2.8 Hz（≈162–168 步/分）** 最强，且在较快速度（13–15 km/h）更常见；CLS 时 HR 与步频差约 1% | 我们用户的步频恰好在 167–170，与 CLS 频率高度重叠 → 必须把 CLS 当作常见混淆因素 |

### B. 光电心率（PPG）在运动/低温下的失效机制

| 文献 | 要点 | 含义 |
|---|---|---|
| Wei et al. 2025/2026, Biomed Phys Eng Express 12:015016（已验证摘要） | 用 PPG + 加速度做信号质量评估（SQA），4 个域 14 个特征，随机森林 95.6% 准确率；轻/中/高强度活动下仍稳定 | 用**加速度/步频作为参考信号**判断 PPG 质量是主流、可落地的方法，支持我们的技术路线 |
| Ricci et al. 2026, Sensors 26(20):6636 | 聚类式 PPG 预处理：运动伪影滤波 + 环境光校正 | 说明运动伪影是公认难题；我们的产品不做滤波，做「质量提示」 |
| Coyle 1998, Int J Sports Med 19(S2):S121–S124 | 长时间运动的心血管漂移（cardiovascular drift）：心率上移、每搏量下降，脱水加剧 | **漂移 ≠ 锁频**；算法只能用「HR 与步频的贴近程度」判定，不能用「心率是否上升」 |
| Coyle & González-Alonso 2001, Exerc Sport Sci Rev 29(2):88–92, PMID 11337829 | 心血管漂移的新观点：皮肤血流、脱水、每搏量 | 同上：避免把正常漂移误判为锁频 |
| Castellani & Tipton 2016, Compr Physiol 6(1) | 冷应激对耐受与运动表现的影响：外周血管收缩、皮肤血流下降 | 低温下 PPG 灌注变差是锁频的诱因之一；也解释为什么冬天更容易出现 |
| Mao, Gao, Niu 2026, 环境与职业医学 43(6):786–793（DOI 10.11836/JEOM25472） | 寒冷环境对耐力运动表现与生理反应的范围综述 | 为「冬季高发」提供环境依据；可用于产品故事 |

### C. 专利与现有技术（prior art）

| 专利 | 内容 | 风险与差异化 |
|---|---|---|
| US20260165658A1（2026-06-18，已验证摘要） | 「Optical Signal-Quality Control With Accelerometer-Induced Signals」：可穿戴设备用 IMU + 光学传感器，用运动数据控制/评估光学信号质量 | 大厂已布局「用加速度辅助光学 HR 质量」。我们**不能**把「用步频辅助判断 HR 质量」本身当作新颖点；应聚焦「踏频锁这一具体失效模式的实时识别 + 面向用户的信任提示」 |
| US2022/0304652A1（未验证） | 用户给出的编号未能定位原文；检索到的相近文献是「Techniques for measuring heart rate during exercise」（US2023/0114833A1），用 PPG + 加速度选择候选心率 | 同样说明该方向拥挤；提交材料里避免宽泛的「用加速度提高心率准确度」表述 |

### D. HCI / 信任与不确定性设计（决定产品怎么"说话"）

| 文献 | 要点 | 设计含义 |
|---|---|---|
| "How to Design with Ambiguity" (CHI 2025, DOI 10.1145/3706598.3713267)（已验证摘要） | 自我追踪设备的设计中，模糊性可以是资源而非缺陷；16 位参与者、工作坊研究 | 我们的提示用「可能失真 / 建议核对」，而不是「你的表错了」；把不确定性变成可操作信息 |
| Karow 2026, JMIR 28(1):e116289（已验证摘要） | 可穿戴「准确性认知差距」：活动中绝对心率误差平均比静息高约 30% | 产品故事直接引用；也说明用户需要「何时不可信」的提示 |
| Dritsa & Houben 2025, arXiv:2501.11556（已验证） | 提出「数据-期望差距」词汇表，描述智能手表数据不准在生活中的体验维度 | 文案避免技术术语，用跑者语言（"按体感跑"） |
| Meng et al. 2026, arXiv:2608.08856（已验证） | 「Wearing Trust」：用户靠品牌、价格、界面活动、身体感受判断可穿戴可信度，但这些线索无法揭示传感器有效性 → **observability gap** | 我们的「Reliability 分数 + 锁频提示」正好补这个可观测性缺口，是产品价值点 |

## 对产品/算法的 3 条直接改进

1. **文案降级（重要）**：把 "CADENCE LOCK"（断言）改为 "POSSIBLE CADENCE LOCK" + "verify with pulse"。同时在 UI 增加一行「手动核对：摸颈动脉 15 秒」提示（锁频时显示）。（2026-12-08 注：现版文案为 CHECK PULSE / HR MAY BE WRONG，SUSPECT 提示 `verify 15s`；已放弃 CADENCE LOCK 的断言。）
2. **区分漂移与锁频**：算法只用 `|HR − cadence| ≤ 3` 的持续性，不把 HR 上升本身当信号；reliability 只统计贴近占比。（2026-12-08 注：此条描述的是 v0.5 旧方案，已被 v0.8+ 的绝对差/心率/配速/斜率/锁存状态机取代；现行见 README。当前 reliability = 100 − 4×(18−|HR−cadence|)，仅在 LOCK 强制 0%。）
3. **CLS 混淆的处理**：既然 CLS 时 HR≈步频且可能持续，**建议增加第二证据**：
   - 若同时满足「HR 与步频贴近」+「HR 随步频变化而变化」+「配速/体感与 HR 明显不匹配」→ 提高报警等级；
   - 否则只提示「可能」；并提供「手动核对」入口，让跑者用脉搏确认真伪。
   （明天真机数据可验证：锁频时的 HR/配速/步频时间序列。）

## 产品定位与新颖性（重要修正）

本产品**不试图校正/推算真实心率**（这是传感器与信号处理专家尚未解决的问题，不在范围内）。我们的主张是：

> 在「心率数据可能不可信」的时刻，给跑者一个**可操作的信任切换信号**，让其从「以心率为主导」切换为「以体感/RPE 为主导」。

因此新颖性不落在"更准的心率"或"用加速度判断信号质量"（已有专利与大量文献），而落在：

1. **把具体失效模式（踏频锁）转化为面向跑者的行为信号**；
2. **不追求判定真值**，而是给出概率性提示 + 手动核对入口 + 体感切换建议；
3. **跑后 Reliability 作为"信任校准"工具**，补足可观测性缺口。（未实现；当前为实时 Reliability，v1.0.5 在冷却期显示恢复观察）

提交材料应明确写："We do not claim to recover the true heart rate. We surface a trust signal at the moment of decision." 并主动引用 CLS 文献解释为何输出必须是概率性提示。

## 专利与提交材料措辞建议

- 避免主张：「用加速度计判断光学心率质量」「提高心率准确度」——US20260165658A1 及 PPG-SQA 文献已覆盖。
- 主张聚焦：「识别踏频锁这一具体失效模式，并在手表端给出**切换为体感的可操作信号**（含手动核对与 Reliability 反馈）」——属于交互与行为层，而非通用信号质量门控。
- 提交材料中引用 CLS 文献，说明「我们区分传感器锁频与生理性 CLS，因此输出概率性提示」——提升技术可信度（技术分 30%）。

## 参考文献链接

- Coyle 1998: https://doi.org/10.1055/s-2007-971975
- Coyle & González-Alonso 2001: https://pubmed.ncbi.nlm.nih.gov/11337829/
- Castellani & Tipton 2016: Comprehensive Physiology 6(1)
- Kirby et al. 1989: https://pubmed.ncbi.nlm.nih.gov/2917937/
- Nomura et al. 2003: Eur J Appl Physiol 89(3-4):221
- Cerqueira et al. 2017: Eur J Appl Physiol 117(2):315–322
- de Carvalho et al. 2021: https://pmc.ncbi.nlm.nih.gov/articles/PMC7890119/
- Wei et al. 2025/2026: https://doi.org/10.1088/2057-1976/ae250f
- Ricci et al. 2026: Sensors 26(20):6636
- Mao et al. 2026: https://doi.org/10.11836/JEOM25472
- US20260165658A1: https://worldwide.espacenet.com/patent/search/family/097963109/publication/US20260165658A1
- US2022/0304652A1: 未定位（近似：US2023/0114833A1）
- CHI 2025: https://doi.org/10.1145/3706598.3713267
- Karow 2026: https://www.jmir.org/2026/1/e116289
- Data-Expectation Gap: https://arxiv.org/abs/2501.11556
- Wearing Trust: https://arxiv.org/abs/2608.08856
