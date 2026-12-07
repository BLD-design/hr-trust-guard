# HR Trust Guard

**A trust signal for your wrist.** When heart-rate data may be wrong, HR Trust Guard tells you to switch to effort — instead of chasing a number.

> Status: work in progress for the [2026 Zepp OS Global Online Hackathon](https://developer.zepp.com/os/2026/global-online-hackathon) (Pro Sports & Outdoor). Alpha quality; v0.8.0 calibrated on real winter runs (Amazfit Cheetah Pro, Zepp OS 3.5 / API 3.6).

## Why

Optical heart-rate sensors can lock onto your cadence during cold or high-cadence runs: the watch shows a heart rate that is actually your step rate ("cadence lock"). Easy runs then look like hard efforts, and heart-rate-led training stops matching reality.

Official docs: [Workout Extension](https://docs.zepp.com/docs/guides/workout-extension/intro/)

## What it does

HR Trust Guard is a Workout Extension for Zepp OS. It runs on the workout screen and:

- shows live heart rate, cadence, and the difference between heart rate and the pace-predicted value;
- detects when heart rate keeps mirroring cadence (and disagrees with pace), then raises an on-wrist signal with vibration: **"HR MAY BE WRONG — switch to effort"**;
- hides the heart-rate number while the signal is active, so you are not anchored to a suspicious value;
- gives a **Reliability** score and lock duration for the session;
- when opened outside a workout, replays a real winter run (clearly labelled **DEMO · REAL RUN REPLAY**) so the states can be inspected without running.

It does **not** try to estimate your true heart rate. It is not a medical device.

## Project structure

```
heartguard/            Workout Extension build (real product; Zepp OS 3.5+)
heartguard-mini/       Mini app build for the hackathon (page app, heart rate + step + GPS)
  app.json
  app.js
  data-widget/         real-time workout extension UI + logic
  page/                standalone demo / preview page
  assets/
docs/
  product-spec.md      product positioning, non-goals, success criteria
  fusion-framework.md  detection design: artifact probability + drift estimate
  literature-review.md background research and prior art
  dev-log.md           development notes and field-test findings
  development-history.md  early field-test screenshots (2026-12-06)
  portal-description.md  hackathon submission copy
  tomorrow-test-plan.md  field test protocol
  beta-testing.md      how to install dev previews and what feedback we need
tools/
  calibrate_from_log.py    offline calibration with manual pulse labels
  qr_log_to_png.py         convert `zeus preview` terminal QR to PNG
  test_lock_algo.py        unit test for the detection rules
```

## Build

Requirements: Node.js >= 14, [Zeus CLI](https://docs.zepp.com/docs/guides/tools/cli/).

```bash
npm i -g @zeppos/zeus-cli
cd heartguard
zeus build                # produce dist/*.zab
zeus preview -t "Amazfit Cheetah Pro"   # QR for real device (Zepp App -> Developer Mode)
```

The simulator (v2) can also load the project with `zeus dev` while the Device Simulator window is open.

## Detection approach (short)

1. Rolling pace–HR model over the last ~10 minutes → expected HR for the current pace.
2. Residual = measured HR − expected HR.
3. Relative proximity `rho = |HR − cadence| / cadence`.
4. HR rigidity (bpm std over the last minute).
5. A hysteresis state machine: `TRUSTED` → `HR CHECK` (suspect) → `DRIFT` / `CADENCE LOCK`.

Thresholds are deliberately conservative and are being calibrated with real labelled runs (manual pulse checks). Details in [docs/fusion-framework.md](docs/fusion-framework.md).

## Development history

Early field-test screenshots (2026-12-06, about −15 °C, strong wind) are collected in
[docs/development-history.md](docs/development-history.md): valid readings before the lock,
the cadence-lock states, and the old UI inconsistency that motivated the v0.7 redesign.


## Demo replay

When the extension is opened outside a workout it replays a real winter run (2026-12-07, 7.14 km, about -10 C)
so the states can be inspected without running. The screen is clearly labelled **DEMO · REAL RUN REPLAY**.

| DATA LOOKS OK | CHECK PULSE | HR MAY BE WRONG (LOCK) |
|---|---|---|
| ![normal](docs/screenshots/demo/1-normal-data-looks-ok.png) | ![suspect](docs/screenshots/demo/2-suspect-check-pulse.png) | ![lock](docs/screenshots/demo/3-lock-hr-may-be-wrong.png) |

## Disclaimer


Not a medical device. Does not correct or replace heart-rate measurement. Always train according to how you feel, and consult a professional for medical concerns.

## License

MIT. See [LICENSE](LICENSE).
