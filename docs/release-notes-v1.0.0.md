# Release notes — HR Trust Guard v1.0.0

> **历史发布说明（v1.0.0，2026-12-08 提交，已上架；现已被 v1.0.4 取代）**：当前商店版本为 v1.0.4（code 37，2026-12-23 通过审核并上架）；v1.0.5（code 38）正在准备、尚未提交。v1.0.0 的商店包仅为独立 Mini Program（不含 Workout Extension；扩展属于 `heartguard/` 的 dual-form 构建）。以下为 v1.0.0 发布时的记录；校准口径已于 2026-12-23 更正，其余历史表述保留。

First public release. Submitted to the Zepp App Store on 2026-12-08.

## Highlights

- **Trust signal for optical heart rate**: detects when heart rate keeps mirroring cadence
  while pace says otherwise, and tells the runner to switch from heart-rate-led to effort-led running.
- **Two build forms from one codebase**
  - Workout Extension inside the native Workout app (real run-time product; screen can be off)
  - Standalone Mini Program (app-list entry; hackathon submission form)
- **Stable alert, not a flickering number**
  - 10 s of evidence → `CHECK PULSE`
  - 15 s more → `HR MAY BE WRONG` with one strong vibration and the HR number hidden
  - latched for at least 120 s; release needs 30 s of stable recovery evidence
  - 120 s cooldown with stronger re-entry thresholds
- **Demo replay**: a real 2026-12-07 winter run (7.14 km, −10 °C) replays when the app is opened
  without workout data; clearly labelled `DEMO · REAL RUN REPLAY`.
- **Round and square screens** supported; round verified on Cheetah Pro; Cheetah Square and Bip 6 appear only in early v0.9 records.
- **English and Chinese UI** (follows the system language).
- **Crown / physical-button navigation** with selection shown directly on the buttons.
- **No account, no network, no SDK, no data collection** — everything runs on the watch.

## Calibration

Calibrated on four labelled winter runs (2026-12-06/07/08/09; 23 manual pulse points, ~3–7 min apart),
followed by per-kilometre manual checks in five later runs (12-17 to 12-22). All manual pulses were
taken by the author; single subject; not independently validated. See `docs/fusion-framework.md` for
the historical evidence and the false-positive trade-offs.

## Known limitations

- The heart rate is **not** corrected; the app gives a trust signal only.
- In the standalone Mini Program mode, cadence is estimated from the step counter and pace from GPS,
  so the detection quality is lower than in the Workout Extension mode.
- The Workout Extension requires a device that supports third-party workout extensions.
- Not a medical device.

## Assets

- Store listing copy: `store/store-listing.md`
- Privacy policy: `store/privacy-policy.md`
- Screenshots (round / square): `store/screenshots/`, `store/screenshots-square/`
- Store demo (GIF, real run replay): `store/demo-webp/HR-Trust-Guard-demo.gif`
- Demo video production pack: `docs/video/`
