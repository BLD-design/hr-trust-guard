# Release notes — HR Trust Guard v1.0.0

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
- **Round and square screens** verified (Cheetah Pro, Cheetah Square, Bip 6).
- **English and Chinese UI** (follows the system language).
- **Crown / physical-button navigation** with selection shown directly on the buttons.
- **No account, no network, no SDK, no data collection** — everything runs on the watch.

## Calibration

Detection thresholds were tuned on three labelled field runs (2026-12-06/07/08) with manual pulse
checks every 8–10 minutes. See `docs/fusion-framework.md` for the evidence and the false-positive
trade-offs.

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
