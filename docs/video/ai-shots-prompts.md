# AI video prompts — 4 shots (for the second team)

**Golden rule:** the AI should generate **backgrounds and abstract motion only**. Never let it
generate text, numbers, charts, watch UI or code — those will be garbled. All text, numbers and the
real app UI must be overlaid in editing from our assets (`store/demo-webp/HR-Trust-Guard-demo.gif`,
`store/screenshots/`, `docs/video/title-card.png`, `docs/video/end-card.png`).

## Global style (prepend to every prompt)

```
minimal dark sci-fi sports motion graphic, deep navy black background (#0A0F14),
glowing orange (#FFA31A) and cyan (#66CCFF) accents, thin luminous lines, subtle particles,
cinematic, clean, high contrast, no text, no letters, no numbers, no logos, no user interface,
no watch face, no charts, 16:9, 1920x1080, smooth slow camera movement
```

**Negative prompt:** `text, letters, words, numbers, captions, logos, watermark, watch UI, app
interface, charts, graphs, faces, hands, cluttered, flicker, distorted lines, low resolution`

## Shot 1 — frozen track (0–8 s)

```
Slow orbital drone shot over a frozen oval running track at night, viewed from above,
the track glows faintly blue, thin rings of light trace the lanes, light snow particles drifting,
deep navy and black palette with orange rim light on the horizon, minimal, empty, cinematic,
no text, no numbers, 16:9, slow rotation, 8 seconds
```

Overlay in edit: big white **169 bpm** number (our typography), caption
`Winter. Your pace is easy (6:30), but your heart rate says 169.`

## Shot 2 — the two lines (8–16 s)

```
Abstract data visualization in a dark void: two thin luminous lines flowing through space,
one cyan and one orange, the orange line slowly merges into the cyan line's rhythm until they
move as a single glowing ribbon, then a soft orange pulse burst, particles, cinematic depth of field,
no text, no numbers, no charts, 16:9, 8 seconds
```

Overlay: label **CADENCE LOCK** (orange) appears at the merge; caption
`Your watch is lying. It's a PPG cadence lock.`

## Shot 3 — the app (16–26 s)

```
Minimal dark tech grid slowly drifting in perspective, soft deep-blue glow in the centre,
empty circular spotlight area in the middle of the frame, thin orange ring pulsing gently,
subtle particles, no text, no objects, no interface, cinematic, 16:9, 8 seconds
```

Overlay: our **real app UI frames** in the centre circle (CHECK PULSE → HR MAY BE WRONG), plus a
soft "ding" SFX. Caption: `Meet HR Trust Guard: one clear, stable signal.`

## Shot 4 — the decision (26–34 s)

```
A single thin luminous line splitting into two paths in dark space, one path fading grey,
the other glowing green and rising upward, particles along the lines, minimal, cinematic,
no text, no numbers, 16:9, 8 seconds
```

Overlay: **chase the number** (grey) / **run by feel** (green); then end card
(`docs/video/end-card.png`) + GitHub URL. Caption:
`It doesn't fix the heart rate. It fixes the decision.`

## Editing plan

| Time | Shot | Overlay |
|---|---|---|
| 0–8 s | frozen track | 169 bpm, caption |
| 8–16 s | two lines | CADENCE LOCK, caption |
| 16–26 s | tech grid | real UI frames + ding |
| 26–30 s | split path | labels |
| 30–36 s | end card | logo, tagline, GitHub |

Export 1920×1080, 24–30 fps, H.264, **≤ 20 MB** (about 4 Mbps for 36 s).

## Toolkit hints

- Use image-to-video for consistency: generate one still per shot, then animate with a slow
  camera move; this avoids flicker between frames.
- Keep the same palette in every prompt; consistency matters more than detail.
- No watermark: use a paid plan or the platform's clean export.
- If a generation includes any text/numbers, discard it and regenerate — do not try to fix in edit.
