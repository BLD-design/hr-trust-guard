// v0.8.5 — calibrated detection + lock latch + DEMO replay + strong LOCK reminder
// DEMO mode: when the app is opened outside a workout (no cadence data for a few seconds),
// it replays a real winter run (2026-12-07) so users/judges can see how the states evolve.
// The demonstration data is clearly labelled "DEMO · REAL RUN REPLAY" on screen.
import { createWidget, widget, prop, align, text_style } from "@zos/ui";
import { px, log } from "@zos/utils";
import { HeartRate, Vibrator, VIBRATOR_SCENE_STRONG_REMINDER } from "@zos/sensor";
import { getSportData } from "@zos/app-access";
import { getText } from "@zos/i18n";
import { DEMO } from "./demo_data";

const logger = log.getLogger("hr-trust-guard");

// English fallbacks: the extension shares the app's page/i18n .po resources, but if the
// data-widget runtime has no locale bundle (or a key is missing) we must still show
// English rather than raw keys.
const EN = {
  st_standby: "STANDBY",
  st_normal: "DATA LOOKS OK",
  st_suspect: "CHECK PULSE",
  st_lock: "HR MAY BE WRONG",
  st_easy: "EASY EFFORT",
  st_recover: "RECOVERING",
  hint_wait: "Waiting for heart rate and cadence",
  hint_keep: "Keep running by feel",
  hint_verify: "HR near cadence — verify 15s",
  hint_effort: "Switch to effort — run by feel",
  hint_easy: "HR below 140 · no alert needed",
  hint_recover: "Recovery watch — keep it easy",
  cad_fmt: "Cadence %s",
  cad_none: "Cadence --",
  src_demo: "DEMO · REAL RUN REPLAY",
  line_pace_fmt: "pace %s",
  line_suspect_fmt: "HR tracks cadence · pace %s",
  rel_fmt: "Reliability %s%% · Lock %s",
  rel_none: "Reliability -- · Lock 0:00",
  rel_last_fmt: "Reliability %s%% · Last lock %s",
  rel_last_none: "Reliability -- · Last lock %s",
};

function t(key) {
  const args = [key].concat(Array.prototype.slice.call(arguments, 1));
  try {
    const out = getText.apply(null, args);
    if (out && out !== key) return out;
  } catch (e) {
    /* fall through to English */
  }
  let i = 1;
  return (EN[key] || key).replace(/%s|%%/g, (m) => (m === "%%" ? "%" : String(args[i++])));
}

const CFG = {
  HR_MIN: 140,
  CAD_MIN: 150,
  HR_S: 150,
  HR_L: 155,
  PROX_S: 15,
  PROX_L: 10,
  PACE_SLOW: 330,
  HOLD_S: 10,
  HOLD_L: 15, // CHECK PULSE -> HR MAY BE WRONG
  LOCK_MIN: 120, // minimum time the warning stays on
  RECOVER: 30, // stable recovery needed to clear the warning
  COOLDOWN: 120, // after clearing, require stronger evidence
  SLOPE_WINDOW: 300,
  SLOPE_MIN: 1.0,
  SPEED_POLL_MS: 5000,
  SAMPLE_KEEP_S: 420,
  DEMO_STANDBY_TICKS: 10, // ~10 s without workout data before demo starts
  DEMO_START_S: 240, // replay starts at minute 4 of the real run
  DEMO_SEED_S: 300, // seed this much history so the HR slope is valid immediately
  DEMO_STEP: 3, // replay 3 samples (15 s) per tick
};

const state = {
  hr: 0,
  realHr: 0,
  cad: 0,
  realCad: 0,
  speed: 0,
  now: 0,
  speedHist: [],
  distHist: [],
  lastDistKm: null,
  lastDistT: 0,
  samples: [],
  phase: "STANDBY",
  suspectSince: 0,
  lockCand: 0,
  lockEnter: 0,
  lockSec: 0,
  recoverSince: 0,
  cooldownUntil: 0,
  lastVibe: 0,
  vibrating: false,
  timer: null,
  hrObj: null,
  vb: null,
  ticks: 0,
  demoOn: false,
  demoIdx: 0,
};

const ui = {};

function setText(w, text) {
  if (w) w.setProperty(prop.MORE, { text });
}
function setColor(w, color) {
  if (w) w.setProperty(prop.MORE, { color });
}

function pollDistance() {
  try {
    getSportData({ type: "distance" }, (res) => {
      try {
        if (!res || res.code !== 0) return;
        const arr = JSON.parse(res.data);
        const km = parseFloat(arr && arr[0] && arr[0].distance);
        const now = Date.now();
        if (isNaN(km) || km < 0) return;
        state.distHist.push({ t: now, km });
        if (state.distHist.length > 10) state.distHist.shift();
        if (state.distHist.length >= 3) {
          const first = state.distHist[0];
          const dt = (now - first.t) / 1000;
          if (dt >= 8) {
            const v = ((km - first.km) * 1000) / dt;
            if (v > 0.5 && v < 6.0) {
              state.speedHist.push(v);
              if (state.speedHist.length > 5) state.speedHist.shift();
              const sorted = state.speedHist.slice().sort((a, b) => a - b);
              state.speed = sorted[Math.floor(sorted.length / 2)];
            }
          }
        }
        state.lastDistKm = km;
        state.lastDistT = now;
      } catch (e) {
        // ignore
      }
    });
  } catch (e) {
    // ignore
  }
}

function pollCadence() {
  try {
    getSportData({ type: "cadence" }, (res) => {
      try {
        if (!res || res.code !== 0) return;
        const arr = JSON.parse(res.data);
        const v = parseFloat(arr && arr[0] && arr[0].cadence);
        if (!isNaN(v) && v > 0) state.realCad = v;
      } catch (e) {
        // ignore
      }
    });
  } catch (e) {
    // ignore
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

function mmss(sec) {
  const total = Math.max(0, Math.round(sec));
  const m = Math.floor(total / 60);
  const s = total % 60;
  return m + ":" + (s < 10 ? "0" : "") + s;
}

function vibrate(now) {
  if (now - state.lastVibe < 45000) return;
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

function reliability() {
  if (state.phase === "LOCK") return 0;
  const cad = state.cad;
  const hr = state.hr;
  if (cad < CFG.CAD_MIN || hr < CFG.HR_MIN) return null;
  const delta = Math.abs(hr - cad);
  const penalty = Math.min(60, Math.max(0, (18 - delta) * 4));
  return Math.max(0, Math.min(100, Math.round(100 - penalty)));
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
    setText(ui.hr, state.hr > 0 ? String(Math.round(state.hr)) : "--");
    setColor(ui.hr, 0xffffff);
    if (cooling) {
      // Just released from LOCK: never show "all OK" or a fresh 100% during cooldown.
      setText(ui.status, t("st_recover"));
      setColor(ui.status, 0xffd24a);
      setText(ui.hint, t("hint_recover"));
    } else {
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
  const rel = cooling ? null : reliability();
  const paceTxt = state.speed > 0.3 ? mmss(1000.0 / state.speed) : "--";
  if (state.demoOn) {
    setText(ui.delta, t("src_demo"));
    setColor(ui.delta, 0x66ccff);
  } else {
    if (state.phase === "SUSPECT") {
      setText(ui.delta, t("line_suspect_fmt", paceTxt));
    } else {
      setText(ui.delta, t("line_pace_fmt", paceTxt));
    }
    setColor(ui.delta, 0xaaaaaa);
  }
  let relText;
  if (state.phase === "LOCK" || state.lockSec <= 0) {
    relText = rel == null ? t("rel_none") : t("rel_fmt", rel, mmss(state.lockSec));
  } else {
    relText = rel == null ? t("rel_last_none", mmss(state.lockSec)) : t("rel_last_fmt", rel, mmss(state.lockSec));
  }
  setText(ui.reliability, relText);
}

// Shared detection state machine; `now` is ms (real time or demo time).
function detect(now) {
  state.now = now;
  const h = state.hr;
  const c = state.cad;
  const delta = c > 0 ? Math.abs(h - c) : 999;
  const sl = slope(now);
  const pace = state.speed > 0.3 ? 1000.0 / state.speed : null;
  const running = c >= CFG.CAD_MIN;
  // Missing pace may still reach CHECK PULSE (suspect), but never LOCK.
  const paceOk = pace == null || pace >= CFG.PACE_SLOW;
  const paceReady = pace != null && pace >= CFG.PACE_SLOW;

  if (state.phase === "LOCK") {
    // Real elapsed time: setInterval can be throttled while the screen is off.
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

  if (h < CFG.HR_MIN) {
    state.phase = "EASY";
    state.suspectSince = 0;
    state.lockCand = 0;
    return;
  }

  const suspect = delta <= CFG.PROX_S && h >= CFG.HR_S && paceOk;
  if (suspect) state.suspectSince = state.suspectSince || now;
  else state.suspectSince = 0;

  const inCooldown = state.cooldownUntil > now;
  const lockReady =
    state.suspectSince &&
    now - state.suspectSince >= CFG.HOLD_S * 1000 &&
    delta <= (inCooldown ? CFG.PROX_L - 2 : CFG.PROX_L) &&
    h >= (inCooldown ? CFG.HR_L + 3 : CFG.HR_L) &&
    sl >= CFG.SLOPE_MIN &&
    paceReady; // valid pace is required to LOCK (not just to start SUSPECT)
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

function demoStartIndex() {
  for (let i = 0; i < DEMO.length; i += 1) {
    if (DEMO[i][0] >= CFG.DEMO_START_S) return i;
  }
  return 0;
}

function demoSeed(startIdx) {
  state.samples = [];
  const from = Math.max(0, startIdx - Math.floor(CFG.DEMO_SEED_S / 5));
  for (let i = from; i < startIdx; i += 1) {
    state.samples.push({ t: DEMO[i][0] * 1000, hr: DEMO[i][1] });
  }
}

// Clean slate for the replay loop (see the same helper in the Mini Program page).
function resetDemoSession() {
  state.phase = "NORMAL";
  state.suspectSince = 0;
  state.lockCand = 0;
  state.lockEnter = 0;
  state.lockSec = 0;
  state.recoverSince = 0;
  state.cooldownUntil = 0;
  state.now = 0;
  state.lastVibe = 0;
  state.demoIdx = demoStartIndex();
  demoSeed(state.demoIdx);
}

// Leaving the DEMO replay for a real workout (cadence data finally arrived).
function resetLiveSession() {
  state.phase = "STANDBY";
  state.samples = [];
  state.suspectSince = 0;
  state.lockCand = 0;
  state.lockEnter = 0;
  state.lockSec = 0;
  state.recoverSince = 0;
  state.cooldownUntil = 0;
  state.now = 0;
  state.lastVibe = 0;
  state.demoOn = false;
  state.demoIdx = 0;
  state.cad = state.realCad;
  // demoStep() overwrites state.hr with replay values; restore the latest real reading
  // (or "--" until the sensor reports again) so the first live tick is not demo HR.
  state.hr = state.realHr > 0 ? state.realHr : 0;
  // pollDistance() keeps polling during DEMO; if the workout was already active those
  // real speed samples are usable immediately. Otherwise start from "--".
  if (state.speedHist.length) {
    const sorted = state.speedHist.slice().sort((a, b) => a - b);
    state.speed = sorted[Math.floor(sorted.length / 2)];
  } else {
    state.speed = 0;
  }
}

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

function tick() {
  try {
    state.ticks += 1;
    pollCadence();
    if (state.ticks % 5 === 0) pollDistance();

    if (state.demoOn) {
      if (state.realCad > 0) {
        // Fix: opening the extension just before starting an outdoor run meant no
        // cadence yet -> DEMO started at tick 10; once real cadence arrives we must
        // leave the replay instead of staying in DEMO for the whole workout.
        resetLiveSession();
        logger.log("DEMO exit -> live", state.realCad);
      } else {
        demoStep();
        return;
      }
    }

    // Enter demo when opened outside a workout: heart rate present, no cadence data.
    if (state.realCad === 0 && state.ticks >= CFG.DEMO_STANDBY_TICKS) {
      state.demoOn = true;
      state.speedHist = [];
  state.distHist = [];
      resetDemoSession();
      logger.log("DEMO start");
      demoStep();
      return;
    }

    const now = Date.now();
    if (state.realCad > 0) state.cad = state.realCad;
    if (state.hr > 0) state.samples.push({ t: now, hr: state.hr });
    state.samples = state.samples.filter((s) => now - s.t <= CFG.SAMPLE_KEEP_S * 1000);

    detect(now);
    render();

    if (state.ticks % 10 === 0) {
      logger.log(
        "s", state.ticks, "hr", state.hr, "cad", state.cad, "spd", state.speed.toFixed(2),
        "phase", state.phase
      );
    }
  } catch (e) {
    logger.log("tick error", e);
  }
}

DataWidget({
  init() {
    logger.log("v1.0.5 widget init start");
    createWidget(widget.FILL_RECT, { x: 0, y: 0, w: px(480), h: px(480), color: 0x000000 });

    createWidget(widget.TEXT, {
      x: 0, y: px(26), w: px(480), h: px(38), color: 0xffffff, text_size: px(26),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE,
      text: "HR TRUST GUARD",
    });

    ui.hr = createWidget(widget.TEXT, {
      x: 0, y: px(80), w: px(480), h: px(132), color: 0xffffff, text_size: px(110),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE, text: "--",
    });

    ui.cad = createWidget(widget.TEXT, {
      x: 0, y: px(220), w: px(480), h: px(36), color: 0xbbbbbb, text_size: px(28),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE, text: t("cad_none"),
    });

    ui.delta = createWidget(widget.TEXT, {
      x: 0, y: px(254), w: px(480), h: px(34), color: 0xaaaaaa, text_size: px(22),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE, text: t("line_pace_fmt", "--"),
    });

    ui.status = createWidget(widget.TEXT, {
      x: 0, y: px(296), w: px(480), h: px(54), color: 0x888888, text_size: px(36),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE, text: t("st_standby"),
    });

    ui.hint = createWidget(widget.TEXT, {
      x: 0, y: px(354), w: px(480), h: px(32), color: 0x999999, text_size: px(21),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE,
      text: t("hint_wait"),
    });

    ui.reliability = createWidget(widget.TEXT, {
      x: 0, y: px(404), w: px(480), h: px(28), color: 0x777777, text_size: px(19),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE,
      text: t("rel_none"),
    });

    try {
      const hr = new HeartRate();
      state.hrObj = hr;
      hr.onCurrentChange(() => {
        const cur = hr.getCurrent();
        if (cur && cur > 0) {
          state.hr = cur;
          state.realHr = cur;
        }
      });
    } catch (e) {
      logger.log("HeartRate error", e);
      setText(ui.status, "HR permission ERR");
      setColor(ui.status, 0xff5555);
    }

    state.timer = setInterval(tick, 1000);
    logger.log("v1.0.5 widget init done");
  },
  build() {
    this.init();
  },
  onInit() {},
  onDestroy() {
    if (state.timer) clearInterval(state.timer);
    try {
      if (state.vb) state.vb.stop();
    } catch (e) {
      /* ignore */
    }
    try {
      if (state.hrObj) state.hrObj.offCurrentChange();
    } catch (e) {
      // ignore
    }
  },
});
