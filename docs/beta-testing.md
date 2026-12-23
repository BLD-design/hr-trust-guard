# Beta testing (dev preview)

> Note: this page describes the **dual-form build** (`heartguard/`: Workout Extension + page) dev preview, not the App Store build. The store installs the standalone Mini Program (`heartguard-mini/`). Status (2026-12-23): v1.0.4 live; v1.0.5 in preparation.

HR Trust Guard is a Workout Extension. To try it on a real watch without a store release:

1. On the phone: Zepp App -> Profile -> Settings -> About -> tap the Zepp icon 7 times -> Developer Mode.
2. Build a preview QR for the tester's exact watch model:
   ```bash
   cd heartguard
   zeus preview -t "Amazfit Cheetah Pro"   # or "Amazfit Balance", "Amazfit Balance 2", ...
   ```
3. The tester scans the QR with Zepp App -> the extension installs.
4. On the watch: Workout -> Running -> Extensions -> add **HR Trust Guard**.

Notes:

- The preview QR is **device-model specific** and expires in about **7 days**; regenerate when needed.
- If the extension does not appear under Workout -> Extensions on a model that does not support third-party
  workout extensions, open the app from the watch app list instead (the package also contains a page entry).
- The build in this repository is signed for the developer account configured in `app.json` (`appId`).

## Feedback we are looking for

- watch model / Zepp OS version
- weather and temperature
- distance and pace
- did `CHECK PULSE` or `HR MAY BE WRONG` appear, and when?
- did the vibration fire?
- manual pulse (15 s x 4) vs watch reading at that moment
- any crash, blank screen, or missing workout data
- 2–3 watch screenshots (Zepp App developer mode has a screenshot button)

No personal data is collected by the app; it runs fully on-device.
