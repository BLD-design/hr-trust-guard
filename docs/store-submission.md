# App Store submission — HR Trust Guard 1.0.0 (historical)

> **历史文档（v1.0.0，2026-12-08 提交；现已被 v1.0.4 取代）**：本文记录 v1.0.0（code 33）的提交。v1.0.0 已通过审核并上架（按 12-18 记录为 2026-12-12 上架）；当前商店版本为 **v1.0.4（code 37，2026-12-23 通过审核并上架）**；**v1.0.5（code 38）正在准备、尚未提交**。以下字段与状态仅作历史记录。

Submitted: 2026-12-08 (Asia/Shanghai) via https://console.zepp.com
Status: **superseded** — v1.0.0 已通过审核并上架；商店现为 v1.0.4（2026-12-23 通过审核）。

## Package

- `1139729-HR_Trust_Guard-1.0.0-*.zab` (built from `heartguard-mini/`, appId 1139729)
- Version 1.0.0 (code 33)
- Store build = standalone Mini Program; no `data-widget` / Workout Extension. The dual-form build (`heartguard/`) is a separate preview / post-competition form.

## Fields used

| Field | Value |
|---|---|
| App ID | 1139729 |
| Name | HR Trust Guard |
| Category | 普通 / Pro Sports & Outdoor (sports & fitness) |
| Price | Free |
| Regions | Global |
| Languages | English (default) |
| Icon | `store/icon-240.png` — circular, 240×240, transparent outside |
| Screenshots (round) | `store/screenshots/01..05` — 360×360, transparent, English UI |
| Screenshots (square) | `store/screenshots-square/01..04` — 360×360, transparent, English UI |
| Permissions | Heart rate, location, other (step count, device info) |
| Third-party SDK | No |
| Full music tracks | No |
| Privacy statement | `store/privacy-policy.txt` (English part) |
| Review note | see below |

## Review note

> 说明（2026-12-23）：以下为 v1.0.0 提交时的 review note 原文。其中 "also runs as a Workout Extension" 不适用于商店包：v1.0.0 商店包只有独立 Mini Program（无 `data-widget`），Workout Extension 属于 `heartguard/` 的 dual-form 构建。

```
HR Trust Guard is a running app that gives a trust signal when optical heart rate may be locked onto cadence.
It reads heart rate, step count and (optionally) GPS on-device only: no account, no network access,
no third-party SDK, no data collection. The standalone app opens to a home screen; after about
10 seconds without workout data it starts a DEMO replay of a real winter run (this is the mode shown
in the screenshots, clearly labelled DEMO · REAL RUN REPLAY). On supported devices the same logic also
runs as a Workout Extension during a workout. Layout has been verified on both round and square screens.
To test: open the app from the app list, use the crown or tap to switch between WATCH DEMO and LIVE MODE.
```

## After approval (historical plan)

- Add the store link to README, the hackathon submission and the demo video description.
- Post-competition release: dual-form build (`heartguard/`) with the Workout Extension inside the native Workout app.
  (2026-12-23: the dual-form build remains a preview / open-source form for the Cheetah Pro 480 round screen; it is not in the store package.)
- Further fixes: version 1.0.x via "Version Upgrade" (same appId). (v1.0.4 was released this way; v1.0.5 in preparation.)
