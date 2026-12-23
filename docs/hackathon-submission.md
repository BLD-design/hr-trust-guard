# 2026 Zepp OS Global Online Hackathon — submission checklist

Portal: https://zepps.dev/hackathon/portal (entry: HR Trust Guard, appId 1139729)
Category: **Pro Sports & Outdoor**
Deadline: **2027-01-15** (Pacific Time)
Results: **2027-01-31**

> 状态更新：2026-12-23。商店 **v1.0.4（code 37）已通过审核并上架**；**v1.0.5（code 38）正在工作区准备，尚未提交**。
> 原上传的 v1.0.4 预览二维码已于 **2026-12-22 22:08 过期**，需在 2027-01-05 前后重新生成并上传；不要把它当成当前有效。
> 2026-12-23 已为 v1.0.5 生成新的预览二维码（Dual/Cheetah Pro 与 mini/Balance 3，均 **2026-12-30 19:56 到期**）：Desktop `HR-Trust-Guard-二维码-v1.0.5\`，日志 `docs/preview_*_v1.0.5.log`。门户里的二维码字段仍是旧的过期版；最终提交请在 1 月 5 日前后换成最新版本的 Balance 3 二维码。

## Judging criteria

| Criterion | Weight |
|---|---|
| Product Design — completeness and innovation | 30 % |
| User Experience — interface, interaction, localization, ease of use | 30 % |
| Technology — quality, performance, implementation complexity | 30 % |
| Screen Adaptation — round/square screen apps get bonus points | 10 % |

## Portal fields

| Field | Asset | Status |
|---|---|---|
| 应用简介 (English) | `store/portal/应用简介-EN.txt` | copy into portal |
| 应用简介 (中文) | `store/portal/应用简介-中文.txt` | copy into portal |
| 详细描述 (EN + 中文) | `docs/portal-description.md` | copy into portal（2026-12-23 已按现行事实更正；门户是否已同步尚未核实） |
| 应用图标 | `store/icon-240.png` | upload |
| 截图 1 | `store/portal/截图1-首页.png` (480×480) | **已更新（2026-12-23）**：v1.0.5 mini 首页，默认选中 LIVE MODE（无 footer） |
| 截图 2 | `store/portal/截图2-锁定.png` (480×480) | **已更新（2026-12-23）**：v1.0.5 mini DEMO 的 `HR MAY BE WRONG`（Lock 0:15） |
| 截图 3（如门户支持更多） | `store/portal/截图3-恢复观察中.png` (480×480) | **已更新（2026-12-23）**：`RECOVERING · Reliability -- · Last lock 3:30` |
| 应用演示 (optional) | `docs/video/HR-Trust-Guard-final.mp4` (41 s, 6.6 MB; Desktop `HR Trust Guard — Official Demo.mp4`) | 2026-12-18 已上传 41 s 最终配音版（按 12-18 记录；原文件名 `HR Trust Guard — Official Demo.mp4`） |
| 二维码 | regenerate around 2027-01-05 (7-day expiry) | **待重新生成并上传**：上一版 v1.0.4 预览二维码已于 2026-12-22 22:08 过期；计划 2027-01-05 重新生成上传 |

## QR status

The Zepp preview QR expires in about 7 days. The previously uploaded v1.0.4 QR expired on
**2026-12-22 22:08** and is no longer valid. Plan: regenerate a fresh `Amazfit Balance 3` QR around
**2027-01-05**, capture the CLI output screenshot (expiry + app name/version + supported devices) and
upload it before the deadline. Until then the QR field is **pending re-upload**, not "uploaded and valid".

## Store and release status (as of 2026-12-23)

- Store v1.0.0 was submitted on 2026-12-08 and went live (recorded as 2026-12-12); it has been superseded.
- Store **v1.0.4 (code 37)** was submitted on 2026-12-18, approved on **2026-12-23**, and is live on the Zepp App Store.
- **v1.0.5 (code 38)** is in preparation in this workspace and has not been submitted.
- The portal says the entry switches to "已上架" automatically once the store listing is live; check the portal entry manually if the store link is not shown.
- "Only apps released during the hackathon can take part" — the v1.0.0 store submission on 2026-12-08 (and the live v1.0.4 update) satisfies the release requirement.

## Status checklist (as of 2026-12-23)

- [x] App submitted to the Zepp App Store — v1.0.0 on 2026-12-08; v1.0.4 (code 37) approved and live on 2026-12-23
- [x] Source code public: https://github.com/BLD-design/hr-trust-guard (v1.0.4 tag pushed 2026-12-23)
- [x] Demo asset (real run replay GIF, ≤20 MB)
- [x] Demo video uploaded 2026-12-18 (41 s final voiced cut, `docs/video/HR-Trust-Guard-final.mp4`, uploaded as `HR Trust Guard — Official Demo.mp4`) — per 12-18 record
- [x] Round + square screen previews refreshed for v1.0.5 (2026-12-23): 6 round 360×360, 5 square 360×360, 3 portal 480×480 — from Balance 3 watch + Cheetah Square simulator, English UI
- [x] English + Chinese descriptions (text in this repo updated 2026-12-23; portal sync not verified)
- [x] Press kit (`docs/press-kit.md`)
- [x] Store review approved (v1.0.0; v1.0.4 approved 2026-12-23)
- [ ] Final Balance 3 QR regenerated and uploaded around 2027-01-05 (previous v1.0.4 QR expired 2026-12-22 22:08)
- [x] Store/portal screenshots refreshed from the v1.0.5 DEMO build (2026-12-23; `store/raw-v1.0.5/` + `store/make_v105_assets.py`)
- [ ] v1.0.5 (code 38) submission — in preparation, not submitted
