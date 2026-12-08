# Demo video production pack — HR Trust Guard

Target: 2026 Zepp OS Global Online Hackathon submission.
Final upload limit: **≤ 20 MB**, so export **1080p @ ~3.5 Mbps** (or 720p @ ~3 Mbps) for a 40–45 s cut.

## Format

| Item | Value |
|---|---|
| Length | 40–45 s |
| Resolution | 1920×1080 (16:9), 30 fps |
| Audio | English voice-over + subtle music bed; no live sound needed |
| Subtitles | Burned-in English captions (SRT provided: `docs/video/subtitles.srt`) |
| Tone | documentary, calm, no hype |

## Shot list (6 beats)

| # | Time | Shot | What to film | VO |
|---|---|---|---|---|
| 1 | 0–5 s | Track, low angle | Feet landing on the track, snow / cold breath. Phone near the ground, main lens, 1080p30, stabilisation on. | Winter. Minus fifteen. Your watch says your heart rate is one sixty-five. |
| 2 | 5–12 s | Chest level, running | Friend films you running; watch clearly visible. Then cut: close-up of fingers on the neck (manual pulse) and the watch screen. | But my pulse was one thirty-five. The optical sensor had locked onto my cadence — a false reading, dressed up as data. |
| 3 | 12–18 s | Watch screen macro | Open **HR Trust Guard** from the app list (demo mode). Screen shows `CHECK PULSE`. Fill the frame with the watch. | Cadence lock. It happens in the cold, at high step rates. Most watches never tell you. |
| 4 | 18–28 s | Watch screen macro + vibration | The demo advances to `HR MAY BE WRONG` (HR becomes `--`) and vibrates. Hold the shot through the vibration. | HR Trust Guard does. It waits ten seconds, then fifteen more — and shows one clear signal: switch to effort. |
| 5 | 28–36 s | Data / replay | Screen recording or inserted clip of the replay: heart rate rising while cadence stays flat. Use the ready GIF (`store/demo-webp/HR-Trust-Guard-demo.gif`) if filming is hard. | It doesn't fix your heart rate. It fixes your decision. |
| 6 | 36–42 s | End card | Black card, text: **HR Trust Guard / Run by feel.** + `github.com/BLD-design/hr-trust-guard` | HR Trust Guard. Run by feel. |

## Filming tips (Huawei nova 14 Ultra)

- Main camera, **1080p / 30 fps**, "运动防抖" on, no digital zoom.
- Watch close-ups: screen brightness max, wipe the glass, shoot at a 30–45° angle to avoid reflections, brace the phone or rest it on something.
- Manual pulse shot: static, near camera, fingers on the neck with the watch in frame.
- Running shots: ask a friend; 2–3 takes of 10–15 s each.
- Record a few extra seconds before/after each action for editing handles.
- No need to record live sound: the voice-over is added in editing.

## Voice-over (record separately or TTS)

Full script: `docs/video/voiceover.txt` (~100 words, ~40 s at documentary pace).

Pacing: calm, lower register; 0.3–0.5 s pause between sentences; slow down on the last line.
If using TTS: ElevenLabs / Azure, stability ~50 %, speed 0.9×, neutral American or British English.

## Editing

1. Cut picture to the VO, not the other way round.
2. Insert the demo GIF or watch-screen recording for beats 3–5 (real data, clearly labelled DEMO).
3. Add burned-in English captions from `docs/video/subtitles.srt`.
4. Background music: minimal, low volume (−20 dB under VO).
5. Export 1080p, H.264, ~3.5 Mbps → about 18–20 MB for 42 s.

## Fallback without filming

If weather or time does not allow filming, the same story works with:
- title card (`docs/video/title-card.png`)
- the demo GIF (real winter-run replay)
- end card (`docs/video/end-card.png`)
- the same VO and subtitles

That version is fully honest (labelled DEMO) and can be assembled in 30 minutes.
