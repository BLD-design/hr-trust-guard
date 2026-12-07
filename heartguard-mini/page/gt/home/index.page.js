// HR Trust Guard — mini app (Zepp OS 3.6+)
// A trust signal for optical heart rate: when HR may be locked onto cadence,
// tell the runner to switch from heart-rate-led to effort-led running.
//
// Modes:
//   HOME  — product intro + buttons
//   DEMO  — replay of a real winter run (2026-12-07), clearly labelled
//   LIVE  — live heart rate + cadence estimated from step deltas
import { createWidget, widget, prop, align, text_style } from "@zos/ui";
import { px, log } from "@zos/utils";
import { HeartRate, Step, Geolocation, Vibrator, VIBRATOR_SCENE_STRONG_REMINDER } from "@zos/sensor";
import { DEMO } from "./demo_data";

const logger = log.getLogger("hr-trust-guard-mini");

const CFG = {
  HR_MIN: 140,
  CAD_MIN: 150,
  HR_S: 150,
  HR_L: 155,
  PROX_S: 15,
  PROX_L: 10,
  PACE_SLOW: 330,
  HOLD_S: 10,
  HOLD_L: 20,
  LOCK_MIN: 180,
  RECOVER: 90,
  SLOPE_WINDOW: 300,
  SLOPE_MIN: 1.0,
  SAMPLE_KEEP_S: 420,
  DEMO_START_S: 240,
  DEMO_SEED_S: 300,
  DEMO_STEP: 3,
  STEP_WINDOW_S: 15, // cadence estimated from steps over the last 15 s
  GPS_SMOOTH: 0.2,
};

const state = {
  mode: "HOME",
  hr: 0,
  cad: 0,
  speed: 0,
  samples: [],
  phase: "STANDBY",
  suspectSince: 0,
  lockCand: 0,
  lockEnter: 0,
  lockSec: 0,
  recoverSince: 0,
  lastVibe: 0,
  ticks: 0,
  timer: null,
  hrObj: null,
  stepObj: null,
  vb: null,
  demoOn: false,
  demoIdx: 0,
  lastStep: 0,
  stepBuf: [],
  geoObj: null,
  lastLat: null,
  lastLon: null,
  lastGpsT: 0,
  gpsSpeed: 0,
  cadHist: [],
};

const ui = {};

function setText(w, t) {
  try {
    if (w) w.setProperty(prop.MORE, { text: t });
  } catch (e) {
    /* ignore */
  }
}
function setColor(w, c) {
  try {
    if (w) w.setProperty(prop.MORE, { color: c });
  } catch (e) {
    /* ignore */
  }
}
function setVisible(w, on) {
  try {
    if (w) w.setProperty(prop.VISIBLE, on ? 1 : 0);
  } catch (e) {
    /* ignore */
  }
}

function mmss(sec) {
  const m = Math.floor(sec / 60);
  const s = sec % 60;
  return m + ":" + (s < 10 ? "0" : "") + s;
}

function vibrate(now) {
  if (now - state.lastVibe < 45000) return;
  state.lastVibe = now;
  try {
    if (!state.vb) state.vb = new Vibrator();
    state.vb.setMode(VIBRATOR_SCENE_STRONG_REMINDER);
    state.vb.start();
  } catch (e) {
    logger.log("vibrate err", e);
  }
}

function slope(now) {
  const pts = state.samples.filter((s) => now - s.t <= CFG.SLOPE_WINDOW * 1000 && s.t <= now && s.hr > 0);
  if (pts.length < 20) return 0;
  const n = pts.length;
  const mx = pts.reduce((a, p) => a + p.t, 0) / n;
  const my = pts.reduce((a, p) => a + p.hr, 0) / n;
  let cov = 0;
  let variance = 0;
  for (const p of pts) {
    cov += (p.t - mx) * (p.hr - my);
    variance += (p.t - mx) * (p.t - mx);
  }
  return variance > 0 ? (cov / variance) * 60000 : 0;
}

function reliability() {
  if (state.phase === "LOCK") return 0;
  if (state.cad < CFG.CAD_MIN || state.hr < CFG.HR_MIN) return null;
  const delta = Math.abs(state.hr - state.cad);
  const penalty = Math.min(60, Math.max(0, (18 - delta) * 4));
  return Math.max(0, Math.min(100, Math.round(100 - penalty)));
}

function detect(now) {
  const h = state.hr;
  const c = state.cad;
  const delta = c > 0 ? Math.abs(h - c) : 999;
  const sl = slope(now);
  const pace = state.speed > 0.3 ? 1000.0 / state.speed : null;
  const running = c >= CFG.CAD_MIN && h >= CFG.HR_MIN;
  const paceOk = pace == null || pace >= CFG.PACE_SLOW;

  if (state.phase === "LOCK") {
    state.lockSec += 1;
    const recovered = delta >= 18 && sl <= 0 && h <= 155;
    if (recovered) state.recoverSince = state.recoverSince || now;
    else state.recoverSince = 0;
    if (now - state.lockEnter >= CFG.LOCK_MIN * 1000 && state.recoverSince && now - state.recoverSince >= CFG.RECOVER * 1000) {
      state.phase = "NORMAL";
      state.recoverSince = 0;
      state.lockEnter = 0;
      logger.log("exit LOCK");
    }
    return;
  }

  if (!running) {
    state.phase = "STANDBY";
    state.suspectSince = 0;
    state.lockCand = 0;
    return;
  }

  const suspect = delta <= CFG.PROX_S && h >= CFG.HR_S && paceOk;
  if (suspect) state.suspectSince = state.suspectSince || now;
  else state.suspectSince = 0;

  const lockReady =
    state.suspectSince &&
    now - state.suspectSince >= CFG.HOLD_S * 1000 &&
    delta <= CFG.PROX_L &&
    h >= CFG.HR_L &&
    sl >= CFG.SLOPE_MIN;
  if (lockReady) {
    state.lockCand = state.lockCand || now;
    if (now - state.lockCand >= CFG.HOLD_L * 1000) {
      state.phase = "LOCK";
      state.lockEnter = now;
      state.lockSec = 0;
      state.recoverSince = 0;
      state.suspectSince = 0;
      state.lockCand = 0;
      logger.log("ENTER LOCK", h, c, delta, sl.toFixed(1));
      vibrate(now);
    }
  } else {
    state.lockCand = 0;
  }

  if (state.phase !== "LOCK") {
    if (state.suspectSince && now - state.suspectSince >= CFG.HOLD_S * 1000) {
      if (state.phase !== "SUSPECT") logger.log("SUSPECT", h, c, delta, sl.toFixed(1));
      state.phase = "SUSPECT";
    } else if (state.phase === "SUSPECT" && !state.suspectSince) {
      state.phase = "NORMAL";
    } else if (state.phase !== "SUSPECT") {
      state.phase = "NORMAL";
    }
  }
}

function render() {
  if (state.phase === "LOCK") {
    setText(ui.hr, "--");
    setColor(ui.hr, 0xffb020);
    setText(ui.status, "HR MAY BE WRONG");
    setColor(ui.status, 0xffb020);
    setText(ui.hint, "Switch to effort — run by feel");
  } else if (state.phase === "SUSPECT") {
    setText(ui.hr, state.hr > 0 ? String(Math.round(state.hr)) : "--");
    setColor(ui.hr, 0xffffff);
    setText(ui.status, "CHECK PULSE");
    setColor(ui.status, 0xffd24a);
    setText(ui.hint, "HR near cadence — verify 15s");
  } else if (state.phase === "NORMAL") {
    setText(ui.hr, state.hr > 0 ? String(Math.round(state.hr)) : "--");
    setColor(ui.hr, 0xffffff);
    setText(ui.status, "DATA LOOKS OK");
    setColor(ui.status, 0x7ed321);
    setText(ui.hint, "Keep running by feel");
  } else {
    setText(ui.hr, state.hr > 0 ? String(Math.round(state.hr)) : "--");
    setColor(ui.hr, 0xffffff);
    setText(ui.status, "STANDBY");
    setColor(ui.status, 0x888888);
    setText(ui.hint, "Waiting for heart rate and cadence");
  }
  setText(ui.cad, state.cad > 0 ? "Cadence " + Math.round(state.cad) : "Cadence --");
  const rel = reliability();
  if (state.mode === "DEMO") {
    setText(ui.line, "DEMO · REAL RUN REPLAY");
    setColor(ui.line, 0x66ccff);
  } else {
    const paceTxt = state.speed > 0.3 ? mmss(1000.0 / state.speed) : "--";
    setText(
      ui.line,
      "LIVE · STEP CADENCE · GPS PACE   Δ " +
        (state.hr > 0 && state.cad > 0 ? Math.round(state.hr - state.cad) : "--") +
        "  pace " + paceTxt
    );
    setColor(ui.line, 0x777777);
  }
  setText(
    ui.rel,
    (rel == null ? "Reliability --" : "Reliability " + rel + "%") + "   Lock " + mmss(state.lockSec)
  );
}

function resetDetection() {
  state.phase = "STANDBY";
  state.samples = [];
  state.suspectSince = 0;
  state.lockCand = 0;
  state.lockEnter = 0;
  state.lockSec = 0;
  state.recoverSince = 0;
  state.lastVibe = 0;
}

function demoStartIndex() {
  for (let i = 0; i < DEMO.length; i += 1) {
    if (DEMO[i][0] >= CFG.DEMO_START_S) return i;
  }
  return 0;
}

function demoStep() {
  const rec = DEMO[state.demoIdx % DEMO.length];
  state.demoIdx += CFG.DEMO_STEP;
  if (state.demoIdx >= DEMO.length) state.demoIdx = demoStartIndex();
  const tMs = rec[0] * 1000;
  state.hr = rec[1];
  state.cad = rec[2];
  state.speed = rec[3];
  state.samples.push({ t: tMs, hr: state.hr });
  state.samples = state.samples.filter((s) => tMs - s.t <= CFG.SAMPLE_KEEP_S * 1000);
  detect(tMs);
  render();
}

function haversine(lat1, lon1, lat2, lon2) {
  const R = 6371000;
  const toRad = (d) => (d * Math.PI) / 180;
  const dLat = toRad(lat2 - lat1);
  const dLon = toRad(lon2 - lon1);
  const a =
    Math.sin(dLat / 2) * Math.sin(dLat / 2) +
    Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLon / 2) * Math.sin(dLon / 2);
  return 2 * R * Math.asin(Math.sqrt(a));
}

function onGeoChange() {
  try {
    if (!state.geoObj) return;
    if (state.geoObj.getStatus() !== "A") return;
    const lat = state.geoObj.getLatitude();
    const lon = state.geoObj.getLongitude();
    const now = Date.now();
    if (isNaN(lat) || isNaN(lon)) return;
    if (state.lastLat != null && now - state.lastGpsT >= 800) {
      const dist = haversine(state.lastLat, state.lastLon, lat, lon);
      const dt = (now - state.lastGpsT) / 1000;
      const v = dist / dt;
      if (v > 0.4 && v < 8) {
        state.gpsSpeed = state.gpsSpeed > 0 ? state.gpsSpeed * (1 - CFG.GPS_SMOOTH) + v * CFG.GPS_SMOOTH : v;
      }
    }
    state.lastLat = lat;
    state.lastLon = lon;
    state.lastGpsT = now;
  } catch (e) {
    /* ignore */
  }
}

function liveTick(now) {
  try {
    if (state.stepObj) {
      const cur = state.stepObj.getCurrent();
      if (cur >= 0) {
        if (state.lastStep > 0 && cur >= state.lastStep) {
          state.stepBuf.push(cur - state.lastStep);
          while (state.stepBuf.length > CFG.STEP_WINDOW_S) state.stepBuf.shift();
          if (state.stepBuf.length >= 5) {
            const steps = state.stepBuf.reduce((a, b) => a + b, 0);
            const cad = steps * (60 / state.stepBuf.length);
            state.cadHist.push(cad);
            if (state.cadHist.length > 5) state.cadHist.shift();
            const sorted = state.cadHist.slice().sort((a, b) => a - b);
            const median = sorted[Math.floor(sorted.length / 2)];
            state.cad = state.cad > 0 ? state.cad * 0.7 + median * 0.3 : median;
          }
        }
        state.lastStep = cur;
      }
    }
    state.speed = state.gpsSpeed;
    if (state.hr > 0) state.samples.push({ t: now, hr: state.hr });
    state.samples = state.samples.filter((s) => now - s.t <= CFG.SAMPLE_KEEP_S * 1000);
    detect(now);
    render();
  } catch (e) {
    logger.log("live tick err", e);
  }
}

function tick() {
  state.ticks += 1;
  if (state.mode === "DEMO") demoStep();
  else if (state.mode === "LIVE") liveTick(Date.now());
}

function setVisibleSet(showMain, showButtons, showHome, showBack) {
  setVisible(ui.hr, showMain);
  setVisible(ui.cad, showMain);
  setVisible(ui.line, showMain);
  setVisible(ui.status, showMain);
  setVisible(ui.hint, showMain);
  setVisible(ui.rel, showMain);
  setVisible(ui.btnDemo, showButtons);
  setVisible(ui.btnLive, showButtons);
  setVisible(ui.btnBack, showBack);
  setVisible(ui.home1, showHome);
  setVisible(ui.home2, showHome);
  setVisible(ui.home3, showHome);
  setVisible(ui.foot, showHome);
}

function enterHome() {
  state.mode = "HOME";
  resetDetection();
  setVisibleSet(0, 1, 1, 0);
}

function enterDemo() {
  state.mode = "DEMO";
  resetDetection();
  state.demoIdx = demoStartIndex();
  state.samples = [];
  const from = Math.max(0, state.demoIdx - Math.floor(CFG.DEMO_SEED_S / 5));
  for (let i = from; i < state.demoIdx; i += 1) {
    state.samples.push({ t: DEMO[i][0] * 1000, hr: DEMO[i][1] });
  }
  setVisibleSet(1, 0, 0, 1);
  demoStep();
}

function enterLive() {
  state.mode = "LIVE";
  resetDetection();
  state.stepBuf = [];
  state.lastStep = 0;
  setVisibleSet(1, 0, 0, 1);
  try {
    if (!state.hrObj) {
      state.hrObj = new HeartRate();
      state.hrObj.onCurrentChange(() => {
        const cur = state.hrObj.getCurrent();
        if (cur && cur > 0) state.hr = cur;
      });
    }
    if (!state.stepObj) {
      state.stepObj = new Step();
      state.lastStep = state.stepObj.getCurrent();
    }
    if (!state.geoObj) {
      state.geoObj = new Geolocation();
      state.geoObj.onChange(onGeoChange);
      state.geoObj.start();
    }
    render();
  } catch (e) {
    logger.log("sensor error", e);
    setText(ui.status, "SENSOR ERR");
    setColor(ui.status, 0xff5555);
  }
}

function cleanupSensors() {
  try {
    if (state.hrObj) state.hrObj.offCurrentChange();
  } catch (e) {
    /* ignore */
  }
  try {
    if (state.stepObj) state.stepObj.offChange && state.stepObj.offChange();
  } catch (e) {
    /* ignore */
  }
  try {
    if (state.geoObj) {
      state.geoObj.offChange(onGeoChange);
      state.geoObj.stop();
    }
  } catch (e) {
    /* ignore */
  }
}

Page({
  onInit() {
    logger.log("mini app onInit");
  },
  build() {
    createWidget(widget.FILL_RECT, { x: 0, y: 0, w: px(480), h: px(480), color: 0x000000 });

    createWidget(widget.TEXT, {
      x: 0, y: px(26), w: px(480), h: px(38), color: 0xffffff, text_size: px(26),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE,
      text: "HR TRUST GUARD",
    });

    // main status widgets (hidden on home)
    ui.hr = createWidget(widget.TEXT, {
      x: 0, y: px(80), w: px(480), h: px(132), color: 0xffffff, text_size: px(110),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE, text: "--",
    });
    ui.cad = createWidget(widget.TEXT, {
      x: 0, y: px(220), w: px(480), h: px(36), color: 0xbbbbbb, text_size: px(28),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE, text: "Cadence --",
    });
    ui.line = createWidget(widget.TEXT, {
      x: 0, y: px(258), w: px(480), h: px(30), color: 0x777777, text_size: px(20),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE, text: "Δ --   pace --",
    });
    ui.status = createWidget(widget.TEXT, {
      x: 0, y: px(296), w: px(480), h: px(54), color: 0x888888, text_size: px(36),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE, text: "STANDBY",
    });
    ui.hint = createWidget(widget.TEXT, {
      x: 0, y: px(354), w: px(480), h: px(32), color: 0x999999, text_size: px(21),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE, text: "",
    });
    ui.rel = createWidget(widget.TEXT, {
      x: 0, y: px(404), w: px(480), h: px(28), color: 0x777777, text_size: px(19),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE, text: "Reliability --   Lock 0:00",
    });

    // home widgets
    ui.home1 = createWidget(widget.TEXT, {
      x: px(30), y: px(104), w: px(420), h: px(88), color: 0xffffff, text_size: px(26),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE,
      text: "A trust signal for\noptical heart rate",
    });
    ui.home2 = createWidget(widget.TEXT, {
      x: px(30), y: px(196), w: px(420), h: px(54), color: 0xaaaaaa, text_size: px(21),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE,
      text: "In the cold, HR can lock onto cadence.\nKnow when not to trust the number.",
    });
    ui.home3 = createWidget(widget.TEXT, {
      x: px(30), y: px(368), w: px(420), h: px(48), color: 0x888888, text_size: px(19),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE,
      text: "Live mode: HR + step-based cadence\nDemo: a real winter run replay",
    });
    ui.foot = createWidget(widget.TEXT, {
      x: 0, y: px(430), w: px(480), h: px(24), color: 0x666666, text_size: px(16),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE,
      text: "Not a medical device · on-device only",
    });

    // buttons
    ui.btnDemo = createWidget(widget.BUTTON, {
      x: px(90), y: px(248), w: px(300), h: px(56), radius: px(14),
      text: "WATCH DEMO", text_size: px(24), color: 0x101820, normal_color: 0x66ccff,
      press_color: 0x3aa6d8, click_func: () => enterDemo(),
    });
    ui.btnLive = createWidget(widget.BUTTON, {
      x: px(90), y: px(314), w: px(300), h: px(44), radius: px(12),
      text: "LIVE MODE", text_size: px(20), color: 0x101820, normal_color: 0x2a3b47,
      press_color: 0x1d2b34, click_func: () => enterLive(),
    });
    ui.btnBack = createWidget(widget.BUTTON, {
      x: px(170), y: px(436), w: px(140), h: px(34), radius: px(10),
      text: "BACK", text_size: px(17), color: 0x101820, normal_color: 0x3a3a3a,
      press_color: 0x2a2a2a, click_func: () => enterHome(),
    });

    enterHome();
    state.timer = setInterval(tick, 1000);
    logger.log("mini app build done");
  },
  onDestroy() {
    if (state.timer) clearInterval(state.timer);
    cleanupSensors();
  },
});
