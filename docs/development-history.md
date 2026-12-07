# Development history · 2026-12-06 field test

Real watch screenshots from the 2026-12-06 winter run (about −15 °C, strong wind, ~7'00"/km).
This was the first field test of the cadence-lock detection (v0.5.0 UI).

> Note: this is a development record, not the final UI. The state machine and copy changed in v0.7.x
> (see `docs/fusion-framework.md`). Some screenshots show the old inconsistent behaviour that
> motivated the redesign (e.g. `Lock 0:33` while the status still says "HR looks valid").

## Before the lock: valid readings

| Screenshot | HR / Cadence | Δ | Reliability |
|---|---|---|---|
| ![](screenshots/dev-history/12-06-valid-142-170-100pct.png) | 142 / 170 | −28 | 100% |
| ![](screenshots/dev-history/12-06-valid-139-172-100pct.png) | 139 / 172 | −33 | 100% |
| ![](screenshots/dev-history/12-06-valid-143-164-100pct.png) | 143 / 164 | −21 | 100% |

## Cadence lock appears (watch ~165–169, manual pulse ~135)

| Screenshot | HR / Cadence | Δ | Lock |
|---|---|---|---|
| ![](screenshots/dev-history/12-06-lock-169-174-83pct.png) | 169 / 174 | −5 | 0:12 |
| ![](screenshots/dev-history/12-06-lock-169-172-55pct.png) | 169 / 172 | −3 | 1:14 |
| ![](screenshots/dev-history/12-06-lock-169-174-31pct-5m.png) | 169 / 174 | −5 | 5:04 |

## Old UI inconsistency (why v0.7 was redesigned)

| Screenshot | Problem |
|---|---|
| ![](screenshots/dev-history/12-06-inconsistent-166-170-says-valid.png) | `Δ = −4` yet status says "HR looks valid"; `Lock 0:57` is still counting |

## Heart rate vs pace chart from the watch

![](screenshots/dev-history/12-06-chart-hr-pace.jpg)

The heart rate rises from ~127 to ~169 while cadence stays at ~170 and pace does not increase —
consistent with a gradual cadence-lock artifact rather than physiological drift (confirmed by
manual pulse checks at ~40 min: watch ~165 vs pulse ~135).

## Data files (not in the repo)

Raw run data is personal and stays out of this repository. The analysis pipeline lives in
`tools/`; the field-test protocol is in `docs/tomorrow-test-plan.md`.
