// HR Trust Guard — mini app (Zepp OS 3.6+) v0.9.6
// Mini app version for the hackathon: DEMO replay of a real winter run + live
// HR / step-based cadence / GPS pace. Physical buttons and the digital crown are
// used for navigation: rotate crown (or UP/DOWN keys) to change selection,
// press crown (or SELECT) to start, BACK returns to the home screen.
import { createWidget, deleteWidget, widget, prop, align, text_style, setStatusBarVisible } from "@zos/ui";
import { px, log } from "@zos/utils";
import { getDeviceInfo, SCREEN_SHAPE_SQUARE } from "@zos/device";
import { getText } from "@zos/i18n";
import { HeartRate, Step, Geolocation, Vibrator, VIBRATOR_SCENE_STRONG_REMINDER } from "@zos/sensor";
import {
  onDigitalCrown,
  offDigitalCrown,
  onKey,
  offKey,
  KEY_HOME,
  KEY_SELECT,
  KEY_BACK,
  KEY_UP,
  KEY_DOWN,
  KEY_EVENT_CLICK,
} from "@zos/interaction";
import { DEMO } from "./demo_data";

const logger = log.getLogger("hr-trust-guard-mini");

// Square screens are taller than wide: centre the round-screen layout vertically.
let V_OFFSET = 0;
try {
  const info = getDeviceInfo();
  if (info && info.screenShape === SCREEN_SHAPE_SQUARE && info.width > 0) {
    const scale = info.width / 480;
    const designHeight = info.height / scale;
    V_OFFSET = Math.max(0, (designHeight - 480) / 2);
  }
} catch (e) {
  V_OFFSET = 0;
}
logger.log("screen", JSON.stringify(getDeviceInfo && getDeviceInfo()), "vOffset", V_OFFSET);

function py(v) {
  return px(v + V_OFFSET);
}

function t(key) {
  try {
    const args = [key].concat(Array.prototype.slice.call(arguments, 1));
    const out = getText.apply(null, args);
    if (out) return out;
  } catch (e) {
    /* ignore */
  }
  return key;
}

const CFG = {
  HR_MIN: 140,
  CAD_MIN: 150,
  HR_S: 150,
  HR_L: 155,
  PROX_S: 15,
  PROX_L: 10,
  PACE_SLOW: 330,
  HOLD_S: 10, // evidence -> CHECK PULSE
  HOLD_L: 15, // CHECK PULSE -> HR MAY BE WRONG
  LOCK_MIN: 120, // minimum time the warning stays on
  RECOVER: 30, // stable recovery needed to clear the warning
  COOLDOWN: 120, // after clearing, require stronger evidence
  SLOPE_WINDOW: 300,
  SLOPE_MIN: 1.0,
  SAMPLE_KEEP_S: 420,
  DEMO_START_S: 240,
  DEMO_SEED_S: 300,
  DEMO_STEP: 3,
  STEP_WINDOW_S: 15,
  GPS_SMOOTH: 0.2,
};

const state = {
  mode: "HOME", // HOME | DEMO | LIVE
  hr: 0,
  cad: 0,
  speed: 0,
  samples: [],
  now: 0,
  phase: t("st_standby"),
  suspectSince: 0,
  lockCand: 0,
  lockEnter: 0,
  lockSec: 0,
  recoverSince: 0,
  cooldownUntil: 0,
  lastVibe: 0,
  vibrating: false,
  vibed: false,
  ticks: 0,
  timer: null,
  hrObj: null,
  stepObj: null,
  geoObj: null,
  vb: null,
  demoIdx: 0,
  lastStep: 0,
  lastStepT: 0,
  stepHist: [],
  cadHist: [],
  lastLat: null,
  lastLon: null,
  lastGpsT: 0,
  gpsSpeed: 0,
  gpsFix: false,
  sel: 1, // default to LIVE MODE; WATCH DEMO is one crown/up-down notch away
  crownAcc: 0,
  dbg: "",
};

const ui = {};
const groups = { home: [], main: [] };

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
function destroyGroup(name) {
  const list = groups[name];
  for (const w of list) {
    try {
      deleteWidget(w);
    } catch (e) {
      /* ignore */
    }
  }
  groups[name] = [];
}

function mmss(sec) {
  const total = Math.max(0, Math.round(sec));
  const m = Math.floor(total / 60);
  const s = total % 60;
  return m + ":" + (s < 10 ? "0" : "") + s;
}

function vibrate(now) {
  // One long vibration per mode session; no repeats while the alert persists.
  if (state.vibed) return;
  state.vibed = true;
  state.lastVibe = now;
  try {
    if (!state.vb) state.vb = new Vibrator();
    if (state.vibrating) state.vb.stop();
    state.vibrating = true;
    state.vb.setMode(VIBRATOR_SCENE_STRONG_REMINDER);
    state.vb.start();
    setTimeout(() => {
      try {
        if (state.vb) state.vb.stop();
      } catch (e) {
        /* ignore */
      }
      state.vibrating = false;
    }, 1400);
  } catch (e) {
    state.vibrating = false;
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
  state.now = now;
  const h = state.hr;
  const c = state.cad;
  const delta = c > 0 ? Math.abs(h - c) : 999;
  const sl = slope(now);
  const pace = state.speed > 0.3 ? 1000.0 / state.speed : null;
  const running = c >= CFG.CAD_MIN;
  const paceOk = pace == null || pace >= CFG.PACE_SLOW;
  const paceReady = pace != null && pace >= CFG.PACE_SLOW;

  if (state.phase === "LOCK") {
    // Real elapsed time, not tick count: setInterval is throttled while the screen is off.
    state.lockSec = Math.max(0, Math.floor((now - state.lockEnter) / 1000));
    const recovered = delta >= 18 && sl <= 0 && h <= 155;
    if (recovered) state.recoverSince = state.recoverSince || now;
    else state.recoverSince = 0;
    if (now - state.lockEnter >= CFG.LOCK_MIN * 1000 && state.recoverSince && now - state.recoverSince >= CFG.RECOVER * 1000) {
      state.lockSec = Math.max(0, Math.floor((now - state.lockEnter) / 1000));
      state.phase = "NORMAL";
      state.recoverSince = 0;
      state.lockEnter = 0;
      state.cooldownUntil = now + CFG.COOLDOWN * 1000;
      state.vibed = false; // a later LOCK in the same LIVE session must vibrate again
      logger.log("exit LOCK", state.lockSec);
    }
    return;
  }

  if (!running) {
    state.phase = t("st_standby");
    state.suspectSince = 0;
    state.lockCand = 0;
    return;
  }

  // Cadence says the runner is moving; a low heart rate just means easy effort.
  if (h < CFG.HR_MIN) {
    state.phase = "EASY";
    state.suspectSince = 0;
    state.lockCand = 0;
    return;
  }

  const suspect = delta <= CFG.PROX_S && h >= CFG.HR_S && paceOk;
  if (suspect) state.suspectSince = state.suspectSince || now;
  else state.suspectSince = 0;

  const cooling = state.cooldownUntil > now;
  const lockReady =
    state.suspectSince &&
    now - state.suspectSince >= CFG.HOLD_S * 1000 &&
    delta <= (cooling ? CFG.PROX_L - 2 : CFG.PROX_L) &&
    h >= (cooling ? CFG.HR_L + 3 : CFG.HR_L) &&
    sl >= CFG.SLOPE_MIN &&
    paceReady; // without a valid GPS pace we may show CHECK PULSE, never LOCK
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
      state.phase = "SUSPECT";
    } else if (state.phase === "SUSPECT" && !state.suspectSince) {
      state.phase = "NORMAL";
    } else if (state.phase !== "SUSPECT") {
      state.phase = "NORMAL";
    }
  }
}

function render() {
  const cooling = state.phase !== "LOCK" && state.cooldownUntil > state.now;
  if (state.phase === "LOCK") {
    setText(ui.hr, "--");
    setColor(ui.hr, 0xffb020);
    setText(ui.status, t("st_lock"));
    setColor(ui.status, 0xffb020);
    setText(ui.hint, t("hint_effort"));
  } else if (state.phase === "SUSPECT") {
    setText(ui.hr, state.hr > 0 ? String(Math.round(state.hr)) : "--");
    setColor(ui.hr, 0xffffff);
    setText(ui.status, t("st_suspect"));
    setColor(ui.status, 0xffd24a);
    setText(ui.hint, t("hint_verify"));
  } else if (state.phase === "EASY") {
    setText(ui.hr, state.hr > 0 ? String(Math.round(state.hr)) : "--");
    setColor(ui.hr, 0xffffff);
    setText(ui.status, t("st_easy"));
    setColor(ui.status, 0x66ccff);
    setText(ui.hint, t("hint_easy"));
  } else if (state.phase === "NORMAL") {
    if (cooling) {
      // Just released from LOCK: show a recovery-watch state instead of "all OK".
      setText(ui.hr, state.hr > 0 ? String(Math.round(state.hr)) : "--");
      setColor(ui.hr, 0xffffff);
      setText(ui.status, t("st_recover"));
      setColor(ui.status, 0xffd24a);
      setText(ui.hint, t("hint_recover"));
    } else {
      setText(ui.hr, state.hr > 0 ? String(Math.round(state.hr)) : "--");
      setColor(ui.hr, 0xffffff);
      setText(ui.status, t("st_normal"));
      setColor(ui.status, 0x7ed321);
      setText(ui.hint, t("hint_keep"));
    }
  } else {
    setText(ui.hr, state.hr > 0 ? String(Math.round(state.hr)) : "--");
    setColor(ui.hr, 0xffffff);
    setText(ui.status, t("st_standby"));
    setColor(ui.status, 0x888888);
    setText(ui.hint, t("hint_wait"));
  }
  setText(ui.cad, state.cad > 0 ? t("cad_fmt", Math.round(state.cad)) : t("cad_none"));
  // While cooling down, do not show a fresh 84/100% score: suppress it to "--".
  const rel = cooling ? null : reliability();
  const paceTxt = state.speed > 0.3 ? mmss(1000.0 / state.speed) : "--";
  if (state.mode === "DEMO") {
    setText(ui.src, t("src_demo"));
  } else {
    // In LIVE mode, say so explicitly while no GPS position has arrived yet.
    const searching = !state.gpsFix;
    setText(ui.src, state.speed > 0.3 ? t("src_live_gps") : (searching ? t("src_live_search") : t("src_live")));
  }
  if (state.phase === "SUSPECT") {
    setText(ui.line, t("line_suspect_fmt", paceTxt));
  } else {
    setText(ui.line, t("line_pace_fmt", paceTxt));
  }
  if (state.phase === "LOCK" || state.lockSec <= 0) {
    setText(ui.rel, rel == null ? t("rel_none") : t("rel_fmt", rel, mmss(state.lockSec)));
  } else {
    setText(ui.rel, rel == null ? t("rel_last_none", mmss(state.lockSec)) : t("rel_last_fmt", rel, mmss(state.lockSec)));
  }
}

// ---------------- widgets ----------------

function createButtons() {
  // selection is shown directly on the two big buttons (contrast / colour),
  // not with an extra line of text.
  const selDemo = state.sel === 0;
  try {
    if (ui.btnDemo) deleteWidget(ui.btnDemo);
  } catch (e) {
    /* ignore */
  }
  try {
    if (ui.btnLive) deleteWidget(ui.btnLive);
  } catch (e) {
    /* ignore */
  }
  ui.btnDemo = createWidget(widget.BUTTON, {
    x: px(80), y: py(246), w: px(320), h: px(54), radius: px(16),
    text: t("btn_demo"), text_size: px(25),
    color: selDemo ? 0x101820 : 0x8a98a3,
    normal_color: selDemo ? 0x66ccff : 0x1c2831,
    press_color: selDemo ? 0x3aa6d8 : 0x2a3b47,
    click_func: () => enterDemo(),
  });
  ui.btnLive = createWidget(widget.BUTTON, {
    x: px(80), y: py(308), w: px(320), h: px(44), radius: px(14),
    text: t("btn_live"), text_size: px(21),
    color: selDemo ? 0x8a98a3 : 0x101820,
    normal_color: selDemo ? 0x1c2831 : 0x66ccff,
    press_color: selDemo ? 0x2a3b47 : 0x3aa6d8,
    click_func: () => enterLive(),
  });
  // keep the recreated buttons in the home group so they are destroyed on mode switch
  groups.home.push(ui.btnDemo, ui.btnLive);
}

function createHomeGroup() {
  groups.home.push(
    createWidget(widget.TEXT, {
      x: px(30), y: py(92), w: px(420), h: px(72), color: 0xffffff, text_size: px(23),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE,
      text: t("home_tagline"),
    }),
    (ui.home2 = createWidget(widget.TEXT, {
      x: px(30), y: py(174), w: px(420), h: px(46), color: 0xaaaaaa, text_size: px(18),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE,
      text: t("home_sub"),
    })),

  );
  createButtons();
}

function updateSelection() {
  if (state.mode !== "HOME") return;
  createButtons();
}

function createMainGroup() {
  groups.main.push(
    (ui.hr = createWidget(widget.TEXT, {
      x: 0, y: py(54), w: px(480), h: px(118), color: 0xffffff, text_size: px(96),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE, text: "--",
    })),
    (ui.cad = createWidget(widget.TEXT, {
      x: 0, y: py(176), w: px(480), h: px(28), color: 0xbbbbbb, text_size: px(24),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE, text: t("cad_none"),
    })),
    (ui.src = createWidget(widget.TEXT, {
      x: 0, y: py(206), w: px(480), h: px(22), color: 0x66ccff, text_size: px(15),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE, text: "",
    })),
    (ui.line = createWidget(widget.TEXT, {
      x: 0, y: py(230), w: px(480), h: px(36), color: 0xcccccc, text_size: px(26),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE, text: t("line_pace_fmt", "--"),
    })),
    (ui.status = createWidget(widget.TEXT, {
      x: 0, y: py(274), w: px(480), h: px(44), color: 0x888888, text_size: px(32),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE, text: t("st_standby"),
    })),
    (ui.hint = createWidget(widget.TEXT, {
      x: 0, y: py(322), w: px(480), h: px(26), color: 0x999999, text_size: px(18),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE, text: "",
    })),
    (ui.rel = createWidget(widget.TEXT, {
      x: 0, y: py(356), w: px(480), h: px(22), color: 0x777777, text_size: px(16),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE, text: t("rel_none"),
    })),
  );
}

// ---------------- modes ----------------

function resetDetection() {
  state.phase = t("st_standby");
  state.samples = [];
  state.suspectSince = 0;
  state.lockCand = 0;
  state.lockEnter = 0;
  state.lockSec = 0;
  state.recoverSince = 0;
  state.cooldownUntil = 0;
  state.now = 0;
  // Clear runtime values too; otherwise stale HR/cadence/pace/cooldown leak into the next LIVE session.
  state.hr = 0;
  state.cad = 0;
  state.speed = 0;
  state.gpsSpeed = 0;
  state.gpsHist = [];
  state.stepHist = [];
  state.cadHist = [];
  state.lastStep = 0;
  state.lastLat = null;
  state.lastLon = null;
  state.lastGpsT = 0;
  state.gpsFix = false;
  state.lastStepT = 0;
  state.ticks = 0;
}

function demoStartIndex() {
  for (let i = 0; i < DEMO.length; i += 1) {
    if (DEMO[i][0] >= CFG.DEMO_START_S) return i;
  }
  return 0;
}

// Clean slate for DEMO, used on entry and when the replay loops back to its start.
// Without this the loop would inherit old samples / cooldownUntil / lockEnter from the
// previous pass, so the tMs timeline jumping back to 240 s would leave e.g. cooling
// stuck "true" (and a LOCK that never expires) in the next pass.
function resetDemoSession() {
  state.phase = "NORMAL";
  state.samples = [];
  state.suspectSince = 0;
  state.lockCand = 0;
  state.lockEnter = 0;
  state.lockSec = 0;
  state.recoverSince = 0;
  state.cooldownUntil = 0;
  state.now = 0;
  state.lastVibe = 0;
  state.vibed = false;
  state.demoIdx = demoStartIndex();
  const from = Math.max(0, state.demoIdx - Math.floor(CFG.DEMO_SEED_S / 5));
  for (let i = from; i < state.demoIdx; i += 1) {
    state.samples.push({ t: DEMO[i][0] * 1000, hr: DEMO[i][1] });
  }
}

function enterHome() {
  try {
    if (state.vb) state.vb.stop();
  } catch (e) {
    /* ignore */
  }
  state.vibrating = false;
  // Going back to the in-app home must release HR + GPS; cleanupSensors() was only
  // called from onDestroy() before, so both sensors kept running in HOME.
  cleanupSensors();
  state.hrObj = null;
  state.stepObj = null;
  state.geoObj = null;
  destroyGroup("main");
  state.mode = "HOME";
  resetDetection();
  state.vibed = false;
  state.sel = 1; // always land on LIVE MODE; demo needs a deliberate selection
  state.crownAcc = 0;
  createHomeGroup();
}

function enterDemo() {
  destroyGroup("home");
  state.mode = "DEMO";
  resetDetection();
  resetDemoSession();
  createMainGroup();
  demoStep();
}

function enterLive() {
  destroyGroup("home");
  state.mode = "LIVE";
  resetDetection();
  state.vibed = false;
  createMainGroup();
  try {
    if (!state.hrObj) {
      const hrObj = new HeartRate();
      state.hrObj = hrObj;
      hrObj.onCurrentChange(() => {
        const cur = hrObj.getCurrent();
        if (cur && cur > 0) state.hr = cur;
      });
    }
    if (!state.stepObj) {
      state.stepObj = new Step();
    }
    state.stepHist = [];
    if (!state.geoObj) {
      state.geoObj = new Geolocation();
      state.geoObj.onChange(onGeoChange);
      state.geoObj.start();
    }
    render();
  } catch (e) {
    logger.log("sensor error", e);
    setText(ui.status, t("sensor_err"));
    setColor(ui.status, 0xff5555);
  }
}

// ---------------- demo / live ticks ----------------

function demoStep() {
  const rec = DEMO[state.demoIdx % DEMO.length];
  state.demoIdx += CFG.DEMO_STEP;
  const wrapped = state.demoIdx >= DEMO.length;
  if (wrapped) state.demoIdx = demoStartIndex();
  const tMs = rec[0] * 1000;
  state.hr = rec[1];
  state.cad = rec[2];
  state.speed = rec[3];
  state.samples.push({ t: tMs, hr: state.hr });
  state.samples = state.samples.filter((s) => tMs - s.t <= CFG.SAMPLE_KEEP_S * 1000);
  detect(tMs);
  render();
  if (wrapped) resetDemoSession();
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
    if (state.geoObj.getStatus() !== "A") {
      state.gpsFix = false;
      return;
    }
    const lat = state.geoObj.getLatitude();
    const lon = state.geoObj.getLongitude();
    const now = Date.now();
    if (isNaN(lat) || isNaN(lon)) return;
    state.gpsFix = true;
    if (state.lastLat != null && now - state.lastGpsT >= 1500) {
      const dist = haversine(state.lastLat, state.lastLon, lat, lon);
      const dt = (now - state.lastGpsT) / 1000;
      const v = dist / dt;
      if (v > 0.5 && v < 6.0) {
        state.gpsHist.push(v);
        if (state.gpsHist.length > 7) state.gpsHist.shift();
        const sorted = state.gpsHist.slice().sort((a, b) => a - b);
        state.gpsSpeed = sorted[Math.floor(sorted.length / 2)];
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
        // v1.0.5 cadence: average steps over the last <=5 s of REAL time, not over a
        // fixed 5-tick buffer (ticks are not exactly 1 s, and waiting for 5 ticks made
        // the first cadence appear ~6 s late). The first usable 1 s window already
        // produces a value; a 5-sample median of sliding-window rates smooths it.
        if (state.stepHist.length && cur < state.stepHist[state.stepHist.length - 1].s) {
          state.stepHist = []; // step counter reset / wrap
        }
        state.stepHist.push({ t: now, s: cur });
        while (state.stepHist.length > 2 && now - state.stepHist[0].t > 5000) state.stepHist.shift();
        if (state.stepHist.length >= 2) {
          const first = state.stepHist[0];
          const dt = (now - first.t) / 1000;
          if (dt >= 0.5) {
            const rate = Math.min(260, Math.max(0, ((cur - first.s) * 60) / dt));
            state.cadHist.push(rate);
            if (state.cadHist.length > 5) state.cadHist.shift();
            const sorted = state.cadHist.slice().sort((a, b) => a - b);
            state.cad = Math.round(sorted[Math.floor(sorted.length / 2)]);
          }
        }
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

// ---------------- physical input ----------------

function showDebug(key, ev, deg) {
  state.dbg = "k:" + key + " e:" + ev + " d:" + deg;
}

function onCrown(key, degree) {
  try {
    showDebug("C" + key, "-", degree);
    if (state.mode !== "HOME" || key !== KEY_HOME) return;
    state.crownAcc += degree;
    if (Math.abs(state.crownAcc) >= 8) {
      state.sel = state.sel === 0 ? 1 : 0;
      state.crownAcc = 0;
      updateSelection();
    }
  } catch (e) {
    /* ignore */
  }
}

function onPhysicalKey(key, keyEvent) {
  try {
    showDebug("K" + key, keyEvent, "");
    if (keyEvent !== KEY_EVENT_CLICK) return false;
    if (key === KEY_BACK) {
      if (state.mode !== "HOME") {
        enterHome();
        return true;
      }
      return false;
    }
    if (key === KEY_UP || key === KEY_DOWN) {
      if (state.mode === "HOME") {
        state.sel = state.sel === 0 ? 1 : 0;
        updateSelection();
        return true;
      }
      return false;
    }
    if (key === KEY_HOME || key === KEY_SELECT) {
      if (state.mode === "HOME") {
        if (state.sel === 0) enterDemo();
        else enterLive();
        return true;
      }
    }
    return false;
  } catch (e) {
    return false;
  }
}

function cleanupSensors() {
  try {
    if (state.hrObj) state.hrObj.offCurrentChange();
  } catch (e) {
    /* ignore */
  }
  try {
    if (state.stepObj && state.stepObj.offChange) state.stepObj.offChange();
  } catch (e) {
    /* ignore */
  }
  try {
    if (state.geoObj) {
      state.geoObj.offChange(onGeoChange);
    }
  } catch (e) {
    /* ignore */
  }
  try {
    // Separate try: even if offChange is unavailable, the GPS must still be stopped.
    if (state.geoObj) state.geoObj.stop();
  } catch (e) {
    /* ignore */
  }
}

Page({
  onInit() {
    logger.log("mini app onInit");
  },
  build() {
    try {
      setStatusBarVisible(false);
    } catch (e) {
      /* ignore */
    }
    createWidget(widget.FILL_RECT, { x: 0, y: 0, w: px(480), h: py(960), color: 0x000000 });
    createWidget(widget.TEXT, {
      x: 0, y: py(18), w: px(480), h: px(32), color: 0xffffff, text_size: px(22),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE,
      text: "HR TRUST GUARD",
    });

    createHomeGroup();
    try {
      onDigitalCrown({ callback: onCrown });
      onKey({ callback: onPhysicalKey });
    } catch (e) {
      logger.log("interaction error", e);
    }
    state.timer = setInterval(tick, 1000);
    logger.log("mini app build done");
  },
  onDestroy() {
    if (state.timer) clearInterval(state.timer);
    try {
      if (state.vb) state.vb.stop();
    } catch (e) {
      /* ignore */
    }
    try {
      offDigitalCrown();
      offKey();
    } catch (e) {
      /* ignore */
    }
    cleanupSensors();
    destroyGroup("home");
    destroyGroup("main");
  },
});
