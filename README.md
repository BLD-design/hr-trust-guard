# HR Trust Guard

**A trust signal for your wrist.** When heart-rate data may be wrong, HR Trust Guard tells you to switch to effort — instead of chasing a number.

> Status: **v1.0.0 submitted to the Zepp App Store (under review)** for the [2026 Zepp OS Global Online Hackathon](https://developer.zepp.com/os/2026/global-online-hackathon) (Pro Sports & Outdoor).
> Detection calibrated on real winter runs with manual pulse labels (Amazfit Cheetah Pro, Zepp OS 3.5 / API 3.6).

## Why

Optical heart-rate sensors can lock onto your cadence during cold or high-cadence runs: the watch shows a heart rate that is actually your step rate ("cadence lock"). Easy runs then look like hard efforts, and heart-rate-led training stops matching reality.

The product does **not** try to estimate your true heart rate. It gives the runner a decisive, stable signal: *this number may be wrong — run by feel.*

## What it does

- Shows live heart rate, cadence and pace.
- Detects when heart rate keeps mirroring cadence while pace says otherwise.
- Confirms for 10 s before showing **CHECK PULSE**; after another 15 s it raises **HR MAY BE WRONG** with a strong vibration and hides the heart-rate number.
- Latches for at least 2 minutes; release needs 30 s of stable recovery evidence, followed by a 2-minute cooldown that requires stronger evidence to re-trigger.
- Shows a Reliability score and lock duration.
- Replays a real winter run (clearly labelled **DEMO · REAL RUN REPLAY**) when opened without workout data.
- Runs on round **and** square screens, in English and Chinese.

## Two build forms

| Build | Entry | Use |
|---|---|---|
| `heartguard/` | Workout Extension (inside the native Workout app) **and** a page | Real run-time product: keep running with the screen off |
| `heartguard-mini/` | Standalone Mini Program page | Hackathon submission form; app-list entry |

Both share the same UI/logic; the extension reads cadence/pace from the workout system, the Mini Program estimates cadence from steps and pace from GPS.

## Project structure

```
heartguard/                dual-form build: Workout Extension (data-widget) + page
heartguard-mini/           standalone Mini Program build (hackathon submission)
  page/gt/home/            app UI: home / DEMO replay / live mode
  page/i18n/               en-US.po, zh-CN.po
  page/gt/home/demo_data.js  real 2026-12-07 run replay data (5 s samples)
docs/
  product-spec.md          positioning, non-goals, success criteria
  fusion-framework.md      detection design + calibration results
  literature-review.md     background research and prior art
  dev-log.md               development notes and field-test findings
  development-history.md   early field-test screenshots (2026-12-06)
  portal-description.md    hackathon submission copy
  beta-testing.md          how to install dev previews and what feedback we need
  tomorrow-test-plan.md    field test protocol
store/
  privacy-policy.md        privacy policy (EN + zh-CN)
  store-listing.md         store listing copy (EN + zh-CN)
  submission-checklist.md  App Store submission fields and status
  icon-240.png             store icon (240×240, circular, transparent)
  screenshots/             round-screen previews (360×360, transparent)
  screenshots-square/      square-screen previews (360×360, transparent)
tools/
  calibrate_from_log.py    offline calibration with manual pulse labels
  analyze_1207.py          2026-12-07 label alignment
  analyze_1208.py          2026-12-08 label alignment
  validate_v08.py          state-machine validation on labelled runs
  qr_log_to_png.py         convert `zeus preview` terminal QR to PNG
```

## Build

Requirements: Node.js >= 14, [Zeus CLI](https://docs.zepp.com/docs/guides/tools/cli/).

```bash
npm i -g @zeppos/zeus-cli

# store / hackathon build (standalone Mini Program)
cd heartguard-mini
zeus build                 # dist/*.zab
zeus preview -t "Amazfit Balance 3"

# real run-time build (Workout Extension + page)
cd ../heartguard
zeus build
zeus preview -t "Amazfit Cheetah Pro"
```

The simulator (v2) can load either project with `zeus dev` while the Device Simulator window is open.

## Detection approach (short)

The states are driven by the relationship between heart rate and cadence, pace, and the heart-rate trend:

1. **Proximity**: `|HR − cadence| ≤ 15 bpm` and `HR ≥ 150` and pace ≥ 5'30"/km → suspect after 10 s.
2. **Confirmation**: `|HR − cadence| ≤ 10 bpm`, `HR ≥ 155`, 5-minute HR slope ≥ 1 bpm/min for 15 s → LOCK.
3. **Latch**: LOCK stays for at least 120 s. Release requires 30 s of recovery evidence (`|HR − cadence| ≥ 18`, slope ≤ 0, HR ≤ 155), then a 120 s cooldown with stronger entry thresholds.
4. LOCK hides the heart rate, raises one strong vibration (explicitly stopped after 1.4 s) and shows *switch to effort*.

Field-test labelling (manual pulse checks at 15 s × 4) on 2026-12-06 / 12-07 / 12-08 is summarised in [docs/fusion-framework.md](docs/fusion-framework.md).

## Demo replay

When the app is opened without workout data it replays a real winter run (2026-12-07, 7.14 km, about −10 °C). The screen is clearly labelled **DEMO · REAL RUN REPLAY**.

| DATA LOOKS OK | CHECK PULSE | HR MAY BE WRONG |
|---|---|---|
| ![normal](docs/screenshots/demo/1-normal-data-looks-ok.png) | ![suspect](docs/screenshots/demo/2-suspect-check-pulse.png) | ![lock](docs/screenshots/demo/3-lock-hr-may-be-wrong.png) |

Early field-test screenshots (2026-12-06) are kept in [docs/development-history.md](docs/development-history.md).

## Disclaimer

Not a medical device. Does not correct or replace heart-rate measurement. Always train according to how you feel, and consult a professional for medical concerns.

## License

MIT. See [LICENSE](LICENSE).
