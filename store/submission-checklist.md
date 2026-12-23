# App Store submission checklist — HR Trust Guard（历史：v1.0.0，2026-12-08 提交）

Console: https://console.zepp.com → My Apps → HR Trust Guard (appId 1139729)

> **历史文档（已归档）**：本清单记录 **v1.0.0（code 33）** 的提审过程（2026-12-08 提交，已上架，现已被 v1.0.4 取代）。当前商店版本为 **v1.0.4（code 37，2026-12-23 通过审核并上架）**；**v1.0.5（code 38）正在准备、尚未提交**。
> 下列字段、勾选项与命令保留为 v1.0.0 时期的历史记录；现行状态见 `store/store-listing.md`、`docs/press-kit.md` 与 `docs/hackathon-submission.md`。v1.0.0 的商店包是 `heartguard-mini/`（独立 Mini Program，不含 `data-widget`）；本清单已按当时实际包更正构建目录、分类与权限字段。

## 1. Build the release package

```powershell
cd C:\Users\27670\Desktop\运动\zeppos\heartguard-mini
zeus build
```

Output: `heartguard-mini/dist/1139729-HR_Trust_Guard-1.0.0-*.zab` — upload this file in the console.
(The store build is the standalone Mini Program in `heartguard-mini/`; the dual-form build in `heartguard/` — Workout Extension + page — is a preview / post-competition form and is not part of the store package.)
The `appId` inside the package must be **1139729** (already set in `app.json`).

## 2. Fields

| Field | Value |
|---|---|
| App ID | 1139729 |
| App name | HR Trust Guard |
| Category | Per Zepp console — standalone Mini Program, not a Workout Extension (historical v1.0.0 record) |
| Country / region | Global (per v1.0.0 submission record in `docs/store-submission.md`) |
| Version | 1.0.0 (read from package) |
| Supported devices | auto-detected from package |
| Languages | English (en-US), Chinese (zh-CN) |
| Icon | `store/icon-240.png` (240×240 PNG, transparent) |
| Screenshots | v1.0.0 历史记录：当时为 01..05（旧构建）。**2026-12-23 已更新为 v1.0.5**：`store/screenshots/01..06*.png` 圆屏 6 张、`store/screenshots-square/01..05*.png` 方屏 5 张、`store/portal/截图1..3` 480×480 |
| Privacy statement | paste text from `store/privacy-policy.md` |
| Calling permissions | Heart rate (`data:user.hd.heart_rate`), Step (`data:user.hd.step`), Location (`device:os.geolocation`), Device info (`data:os.device.info`) — 按 v1.0.0 mini manifest；`data:user.hd.workout` 只属于 `heartguard/` 的 dual-form 扩展 |
| SDK included | No |
| Description | `store/store-listing.md` (EN + zh-CN) |

## 3. Asset requirements check

- [x] Icon 240×240 PNG, transparent background, content centered
- [x] 4 screenshots at 360×360 PNG, transparent background, UI centered, no fill color
- [x] 3+ screenshots (we have 4: normal / check pulse / lock / lock timer)
- [x] Privacy policy covers data access, use, sharing, retention
- [x] No SDK included
- [x] Final package built from `heartguard-mini/` v1.0.0 (the dual-form build was the field-test vehicle)
- [x] Round screen verified on Cheetah Pro; square screens (Bip 6, Cheetah Square) per early v0.9 records, not re-verified for v1.0.4
- [x] English + Chinese UI in the Mini Program (en-US / zh-CN `.po` present since v1.0.0)
- [x] Review copy mentions that screenshots show the DEMO replay mode
- [x] Round/square store and portal screenshots refreshed from the v1.0.5 DEMO build (2026-12-23; raw in `store/raw-v1.0.5/`, built by `store/make_v105_assets.py`)

## 4. Review notes (optional, put in the review comment)

> 以下为早期 Workout Extension 形态的审核备注草稿；v1.0.0 实际提交使用的是 `docs/store-submission.md` 中的 Mini Program 版本。

```
HR Trust Guard is a Workout Extension for running. It reads heart rate and live workout data
(cadence, distance, pace) on-device only. No network, no account, no SDK, no data collection.

To see the UI without a workout: open the extension from the app list; after ~10 seconds it
replays a real winter run and is clearly labelled "DEMO · REAL RUN REPLAY".

The screenshots in the listing were captured from this demo replay mode.
```

## 5. After approval

- The store listing can be updated with "Version Upgrade" (new package, same appId)
- Keep the demo replay labelled as DEMO in all screenshots and videos
- Store link can be added to the hackathon submission and the GitHub README

Status: v1.0.4 was released through this Version Upgrade path and is live as of 2026-12-23; v1.0.5 (code 38) is in preparation. The dual-form build remains a preview / open-source form and is not in the store package.

## 6. Review time

1–5 working days.
