# App Store submission checklist — HR Trust Guard (Workout Extension)

Console: https://console.zepp.com → My Apps → HR Trust Guard (appId 1139729)

## 1. Build the release package

```powershell
cd C:\Users\27670\Desktop\运动\zeppos\heartguard
zeus build
```

Output: `heartguard-mini/dist/1139729-HR_Trust_Guard-0.9.15-*.zab` — upload this file in the console.
(The mini app build is the hackathon submission; the dual-form build in `heartguard/` is the post-competition release.)
The `appId` inside the package must be **1139729** (already set in `app.json`).

## 2. Fields

| Field | Value |
|---|---|
| App ID | 1139729 |
| App name | HR Trust Guard |
| Category | Workout Extension (automatic) |
| Country / region | China (add more regions as needed) |
| Version | 0.9.15 (read from package) |
| Supported devices | auto-detected from package |
| Languages | English (en-US), Chinese (zh-CN) |
| Icon | `store/icon-240.png` (240×240 PNG, transparent) |
| Screenshots | `store/screenshots/01..05*.png` (360×360 PNG, transparent) |
| Privacy statement | paste text from `store/privacy-policy.md` |
| Calling permissions | Heart rate (`data:user.hd.heart_rate`), Workout data (`data:user.hd.workout`) |
| SDK included | No |
| Description | `store/store-listing.md` (EN + zh-CN) |

## 3. Asset requirements check

- [x] Icon 240×240 PNG, transparent background, content centered, top area free for the "Workout Extension" badge
- [x] 4 screenshots at 360×360 PNG, transparent background, UI centered, no fill color
- [x] 3+ screenshots (we have 4: normal / check pulse / lock / lock timer)
- [x] Privacy policy covers data access, use, sharing, retention
- [x] No SDK included
- [x] Final package built from the version that passed the last field test (v0.9.13 dual-form)
- [x] Verified on round (Cheetah Pro) and square (Bip 6, Cheetah Square) screens
- [x] English + Chinese UI verified
- [ ] Review copy: "Demo replay clearly labelled" — mention that screenshots show the DEMO replay mode

## 4. Review notes (optional, put in the review comment)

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

## 6. Review time

1–5 working days.
