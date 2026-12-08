# App Store submission — HR Trust Guard 1.0.0

Submitted: 2026-12-08 (Asia/Shanghai) via https://console.zepp.com
Status: **under review** (typical 1–5 working days)

## Package

- `1139729-HR_Trust_Guard-1.0.0-*.zab` (built from `heartguard-mini/`, appId 1139729)
- Version 1.0.0 (code 33)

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

```
HR Trust Guard is a running app that gives a trust signal when optical heart rate may be locked onto cadence.
It reads heart rate, step count and (optionally) GPS on-device only: no account, no network access,
no third-party SDK, no data collection. The standalone app opens to a home screen; after about
10 seconds without workout data it starts a DEMO replay of a real winter run (this is the mode shown
in the screenshots, clearly labelled DEMO · REAL RUN REPLAY). On supported devices the same logic also
runs as a Workout Extension during a workout. Layout has been verified on both round and square screens.
To test: open the app from the app list, use the crown or tap to switch between WATCH DEMO and LIVE MODE.
```

## After approval

- Add the store link to README, the hackathon submission and the demo video description.
- Post-competition release: dual-form build (`heartguard/`) with the Workout Extension inside the native Workout app.
- Further fixes: version 1.0.x via "Version Upgrade" (same appId).
