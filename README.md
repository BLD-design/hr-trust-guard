# HR Trust Guard

**A trust signal for your wrist.** When heart-rate data may be wrong, HR Trust Guard tells you to switch to effort — instead of chasing a number.

> Status (2026-12-23): **v1.0.4 (code 37) is live on the Zepp App Store**, approved 2026-12-23. **v1.0.5 (code 38) is in preparation** in this workspace and has not been submitted yet.
> Built for the [2026 Zepp OS Global Online Hackathon](https://developer.zepp.com/os/2026/global-online-hackathon) (Pro Sports & Outdoor). Detection calibrated on real winter runs with manual pulse labels (Amazfit Cheetah Pro, Zepp OS 3.5 / API 3.6); single subject, author-measured, not independently validated.

## Why

Optical heart-rate sensors can lock onto your cadence during cold or high-cadence runs: the watch shows a heart rate that is actually your step rate ("cadence lock"). Easy runs then look like hard efforts, and heart-rate-led training stops matching reality.

The product does **not** try to estimate your true heart rate. It gives the runner a decisive, stable signal: *this number may be wrong — run by feel.*

## What it does

- Shows live heart rate, cadence and pace.
- Detects when heart rate keeps mirroring cadence while pace says otherwise.
- Confirms for 10 s before showing **CHECK PULSE**; after another 15 s it raises **HR MAY BE WRONG** with a strong vibration and hides the heart-rate number.
- Latches for at least 2 minutes; release needs 30 s of stable recovery evidence, followed by a 2-minute cooldown that requires stronger evidence to re-trigger.
- Shows a **live** Reliability estimate and lock timer while running (there is no post-run summary or history). In v1.0.5, the cooldown after release shows **RECOVERING / 恢复观察中**, Reliability shows `--`, the timer is labelled as the last lock, and the lock timer uses real elapsed time.
- **Mini Program LIVE mode (v1.0.5):** **LIVE MODE is the default home selection** (WATCH DEMO is one crown notch away; returning home resets to LIVE). While GPS has no fix yet the source line shows `LIVE · STEP CADENCE · GPS SEARCHING / 实时 · 计步步频 · GPS 定位中`. Cadence comes from a sliding ≤5 s real-time step window, so it appears after ~1 s instead of waiting for a 5-tick buffer; it still falls to `Cadence --` when you stop.
- Replays a real winter run (clearly labelled **DEMO · REAL RUN REPLAY**) when opened without workout data.
- English + Simplified Chinese UI (standalone Mini Program and dual-form page; extension widget localisation added in v1.0.5, falls back to English if locale resources are unavailable).
- Round and square screen layouts on multiple devices are supported by the standalone Mini Program (store build); the dual-form extension preview is Cheetah Pro 480 px round only.

## Two build forms

| Build | Entry | Status / use |
|---|---|---|
| `heartguard-mini/` | Standalone Mini Program page | **The App Store build** (v1.0.4 live, code 37; v1.0.5 in preparation). Manifest requests `data:user.hd.heart_rate`, `data:user.hd.step`, `device:os.geolocation`, `data:os.device.info`; no `data-widget`. |
| `heartguard/` | Workout Extension (inside the native Workout app) **and** a page | Dual-form build: preview / post-competition form, **not in the store package**. Adds `data:user.hd.workout`; currently a Cheetah Pro 480 px round-screen preview. |

Only `heartguard-mini/` is installed from the store: its manifest has no `data-widget` entry (and the unpacked v1.0.4 `.zab` contains none), so the store build has no Workout Extension. Both builds share the same detection logic and thresholds; the extension reads cadence/pace from the workout system, the Mini Program estimates cadence from steps and pace from GPS.

## Project structure

```
heartguard/                dual-form build: Workout Extension (data-widget) + page (preview; not the store package)
heartguard-mini/           standalone Mini Program build = the App Store build
  page/gt/home/            app UI: home / DEMO replay / live mode
  page/i18n/               en-US.po, zh-CN.po
  page/gt/home/demo_data.js  real 2026-12-07 run replay data (5 s samples)
docs/
  product-spec.md          historical v1.0 original product spec (five states + live Reliability)
  fusion-framework.md      historical design discussion (2026-12-06; not the current algorithm)
  literature-review.md     background research and prior art (historical; implementation notes corrected)
  dev-log.md               dated development log and field-test findings (historical)
  development-history.md   early field-test screenshots (2026-12-06)
  portal-description.md    hackathon portal copy (EN + zh-CN)
  press-kit.md             press kit and key facts
  hackathon-submission.md  hackathon portal checklist and status
  store-submission.md      historical v1.0.0 App Store submission record
  beta-testing.md          how to install dual-form dev previews and what feedback we need
  tomorrow-test-plan.md    historical v0.7.0 field-test protocol
store/
  privacy-policy.md        privacy policy (EN + zh-CN; both build forms)
  store-listing.md         store listing copy (EN + zh-CN)
  submission-checklist.md  historical v1.0.0 submission checklist
  icon-240.png             store icon (240×240, circular, transparent)
  screenshots/             round-screen previews (360×360; v1.0.5 mini on Balance 3; raw in raw-v1.0.5/)
  screenshots-square/      square-screen previews (360×360; v1.0.5 mini on Cheetah Square simulator)
tools/
  calibrate_from_log.py    early offline calibration with manual pulse labels
  analyze_1207.py ... analyze_1222.py  per-run manual pulse label alignment
  label_stats_all.py       label-level stats over the 23 manual pulse points (4 runs)
  validate_v08.py          legacy v0.8 rule validation (historical; not the current state machine)
  validate_v104.py         v1.0.4 check: parses CFG from all 3 sources, replays the 23 labels
  replay_v104.cjs          Node vm replay of the real v1.0.4 extension detect() (not a re-implementation)
  test_v105.cjs            v1.0.5 behaviour checks on the real extension/mini source (stubbed Zepp OS)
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

# dual-form build (Workout Extension + page; preview / open-source only)
cd ../heartguard
zeus build
zeus preview -t "Amazfit Cheetah Pro"
```

The simulator (v2) can load either project with `zeus dev` while the Device Simulator window is open.

## Detection approach (short)

Current for v1.0.5 (thresholds unchanged from v1.0.4). The states are driven by the relationship between heart rate and cadence, pace, and the heart-rate trend:

- **STANDBY** — no running cadence yet.
- **EASY EFFORT** — running (cadence ≥ 150) but HR < 140; no alert needed.
- **NORMAL** — DATA LOOKS OK; nothing suspicious.
- **SUSPECT** — CHECK PULSE (verify for 15 s).
- **LOCK** — HR MAY BE WRONG; the heart-rate number is hidden.
- **RECOVERING** (v1.0.5, display only) — shown during the 120 s cooldown after a LOCK is released.

1. **Proximity**: `|HR − cadence| ≤ 15 bpm`, `HR ≥ 150` and `pace ≥ 330 s/km` (5'30"/km) → **CHECK PULSE** after 10 s. Missing pace can still reach CHECK PULSE.
2. **Confirmation**: `|HR − cadence| ≤ 10 bpm`, `HR ≥ 155`, 5-minute HR slope ≥ 1 bpm/min for 15 s, and (from v1.0.5) a valid `pace ≥ 330 s/km` → **LOCK**. Missing pace never reaches LOCK.
3. **Latch**: LOCK stays for at least 120 s. Release requires 30 s of recovery evidence (`|HR − cadence| ≥ 18`, slope ≤ 0, HR ≤ 155), then a 120 s cooldown with stronger entry thresholds (`|Δ| ≤ 8`, HR ≥ 158). From v1.0.5 the lock timer uses real elapsed time (not tick count) and freezes when LOCK ends; the cooldown is shown as **RECOVERING / 恢复观察中** with Reliability `--` and the timer labelled **Last lock / 上次锁定**. After the cooldown ends, the normal state logic resumes (NORMAL, or EASY EFFORT / STANDBY if no longer running), Reliability is computed again, and the timer stays labelled **Last lock / 上次锁定**.
4. LOCK hides the heart rate, raises a strong vibration (explicitly stopped after 1.4 s) on every LOCK entry (both builds, v1.0.5) and shows *switch to effort*. From v1.0.5, returning to the in-app home in the Mini Program stops HR/GPS and clears the detection state; the dual-form standalone page is kept in sync.

Reliability is a live indicator only: `100 − 4 × (18 − |HR − cadence|)`, clamped to 0–100 and forced to 0% in LOCK; it shows `--` when cadence < 150 or HR < 140, and during the v1.0.5 cooldown. There is no post-run summary, stored history or export.

## Field calibration and validation

- **Calibration labels**: four labelled winter runs (2026-12-06/07/08/09; 23 manual pulse points, ~3–7 min apart), followed by per-kilometre manual checks in five later runs (2026-12-17 to 12-22). All manual pulses were taken by the author; single subject; not independently validated.
- **v1.0.4 replay check** (`tools/validate_v104.py` + `tools/replay_v104.cjs`): the real v1.0.4 extension `detect()` is replayed at 1 Hz over the 23 labels (10 artifact labels under the `|watch − manual| > 20 bpm` convention + 13 normal). Point-level result: **7 TP / 3 FN / 2 FP / 11 TN** (recall 7/10, false-alarm 2/13). This is point-level, single-subject, author-labelled, ideal-1 Hz replay of the extension only; tick throttling, the Mini Program path and event-level false alarms are not covered. It is **not independent validation**.
- **v1.0.5 behaviour checks** (`tools/test_v105.cjs`, Node only): drives the real extension and Mini Program code in a vm with stubbed Zepp OS modules. Covers missing-pace → CHECK PULSE never LOCK, real-time lock duration, RECOVERING cooldown display / Reliability `--` / Last lock, second LOCK vibration, back-to-home sensor cleanup + state reset + re-subscribe, and extension Chinese labels with an English fallback.
- Historical design notes live in [docs/fusion-framework.md](docs/fusion-framework.md) and [docs/literature-review.md](docs/literature-review.md); some of their algorithm descriptions are from earlier drafts. The current thresholds are the `CFG` in the code and the summary above.

## Demo replay

When the standalone app is opened without workout data it replays a real winter run (2026-12-07, 7.14 km, about −10 °C). The screen is clearly labelled **DEMO · REAL RUN REPLAY**.

In the dual-form extension the replay is entered automatically after ~10 s without cadence data (opened outside a workout). If real cadence then arrives — e.g. an outdoor run was started just before GPS/cadence were ready — it leaves the replay and switches to live on the next tick; it does not stay in DEMO for the rest of the workout.

| DATA LOOKS OK | CHECK PULSE | HR MAY BE WRONG |
|---|---|---|
| ![normal](docs/screenshots/demo/1-normal-data-looks-ok.png) | ![suspect](docs/screenshots/demo/2-suspect-check-pulse.png) | ![lock](docs/screenshots/demo/3-lock-hr-may-be-wrong.png) |

Early field-test screenshots (2026-12-06) are kept in [docs/development-history.md](docs/development-history.md).

## Disclaimer

Not a medical device. Does not correct or replace heart-rate measurement. Always train according to how you feel, and consult a professional for medical concerns.

## License

MIT. See [LICENSE](LICENSE).
