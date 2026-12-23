# Press kit — HR Trust Guard

## One-liner

**Don't fix the heart rate. Fix the runner's decision.**

## Short paragraph (EN, ~60 words)

HR Trust Guard is a Zepp OS app for runners. When optical heart rate locks onto cadence — a common
failure in cold weather — the watch keeps showing a plausible number that is not your heart rate.
Instead of trying to correct it, HR Trust Guard gives a clear, stable trust signal: it hides the
number, vibrates once, and tells you to switch to effort.

## Longer description (EN, ~120 words)

Optical heart-rate sensors can lock onto cadence during cold or high-cadence runs: the watch shows a
heart rate that is actually your step rate. Easy runs then look like hard efforts, and heart-rate-led
training stops matching reality.

HR Trust Guard does not try to correct the heart rate. It detects when the measured heart rate keeps
mirroring cadence while pace says otherwise, confirms the pattern for 10–15 seconds, then latches a
clear signal: the heart-rate number disappears, one strong vibration fires, and the screen says
*HR MAY BE WRONG — switch to effort*. The alert stays for at least two minutes and does not flicker.

The App Store build is a standalone Mini Program with a demo replay of a real winter run. A separate
dual-form build — Workout Extension inside the native Workout app (screen can be off) plus a Mini
Program page — is available from the open-source repository as a Cheetah Pro preview; it is not part
of the store package.

Not a medical device.

## Key facts

| | |
|---|---|
| Platform | Zepp OS — App Store build: standalone Mini Program; separate dual-form build: Workout Extension + Mini Program page (Cheetah Pro preview) |
| Devices verified | Amazfit Cheetah Pro (round; field-tested); Balance 3 (test preview QR / walkthrough). Cheetah Square and Bip 6 appear only in early v0.9 records and were not re-verified for v1.0.4. |
| Languages | English + Simplified Chinese (standalone app and dual-form page; extension widget localisation added in v1.0.5, English fallback if locale resources are unavailable; v1.0.5 in preparation) |
| Data | On-device only: no account, no network, no SDK, no collection |
| Field calibration | 4 labelled winter runs (2026-12-06/07/08/09; 23 manual pulse points, ~3–7 min apart) + per-km manual checks in five later runs (12-17 to 12-22); author-measured, single subject, not independently validated |
| Validation | v1.0.4 replay on the 23 labels: 7 TP / 3 FN / 2 FP / 11 TN (point-level, extension only; not independent validation) |
| Status | v1.0.4 live on the Zepp App Store (approved 2026-12-23); v1.0.5 in preparation |

## Links

- Source code: https://github.com/BLD-design/hr-trust-guard
- Demo asset (real run replay GIF): `store/demo-webp/HR-Trust-Guard-demo.gif`
- Screenshots: `store/screenshots/` (round, 6), `store/screenshots-square/` (square, 5) — refreshed 2026-12-23 from v1.0.5 DEMO (English UI; raw captures in `store/raw-v1.0.5/`)
- Store listing copy: `store/store-listing.md`

## Contact

Open an issue at https://github.com/BLD-design/hr-trust-guard/issues

## Suggested social copy

EN:
> Your watch says 165 bpm in the cold. Your pulse says 135. The sensor locked onto your cadence.
> HR Trust Guard doesn't fix the number — it tells you when not to trust it.
> On-device Zepp OS app, no data collection. #ZeppOS #running

zh-CN:
> 低温下手表显示 165，手动一摸只有 135——光电心率锁到了步频上。
> HR Trust Guard 不修正心率，而是告诉你什么时候不该相信它。
> Zepp OS 本地运行，不收集数据。#ZeppOS #跑步
