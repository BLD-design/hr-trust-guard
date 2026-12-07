// v0.7.0 — fusion v4 implementation
// Evidence: rolling pace-HR model (residual) + relative cadence proximity (rho) + HR rigidity.
// Goal: a TRUST signal, not a corrected heart rate.
import { createWidget, widget, prop, align, text_style } from "@zos/ui";
import { px, log } from "@zos/utils";
import { HeartRate, Vibrator } from "@zos/sensor";
import { getSportData } from "@zos/app-access";

const logger = log.getLogger("hr-trust-guard");

const CFG = {
  HR_MIN: 140,
  CAD_MIN: 150,
  SUSPECT_RESIDUAL: 20, // bpm above pace-predicted HR
  SUSPECT_HOLD_S: 45,
  LOCK_RHO: 0.012, // |HR-cad|/cad <= 1.2%
  LOCK_RESIDUAL: 20,
  LOCK_RIGIDITY: 2.0, // bpm std over 60s
  LOCK_HOLD_S: 30,
  LOCK_MIN_DWELL_S: 60,
  RELEASE_RHO: 0.03,
  RELEASE_RESIDUAL: 10,
  RELEASE_HOLD_S: 45,
  DRIFT_RESIDUAL: 12,
  MODEL_WINDOW_S: 600,
  REGRESS_EVERY_S: 10,
  SPEED_POLL_MS: 5000,
  SAMPLE_KEEP_S: 900,
};

const state = {
  hr: 0,
  cad: 0,
  speed: 0,
  lastDistKm: null,
  lastDistT: 0,
  samples: [], // {t, hr, speed}
  model: { a: 0, b: 0, valid: false },
  residual: 0,
  rho: 1,
  rigidity: 99,
  phase: "TRUSTED", // TRUSTED | SUSPECT | DRIFT | LOCK
  lockSec: 0,
  lockEnterT: 0,
  suspectSince: 0,
  releaseSince: 0,
  lastRegressT: 0,
  longVibeDone: false,
  vb: null,
  timer: null,
  hrObj: null,
  ticks: 0,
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
        if (!isNaN(km) && km >= 0) {
          if (state.lastDistKm != null && now - state.lastDistT > 1000) {
            const dv = (km - state.lastDistKm) * 1000; // m
            const dt = (now - state.lastDistT) / 1000;
            const v = dv / dt;
            if (v > 0.5 && v < 8) state.speed = v; // sanity: 1.8–28.8 km/h
          }
          state.lastDistKm = km;
          state.lastDistT = now;
        }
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
        if (!isNaN(v) && v > 0) state.cad = v;
      } catch (e) {
        // ignore
      }
    });
  } catch (e) {
    // ignore
  }
}

function std(values) {
  const v = values.filter((x) => x != null);
  if (v.length < 5) return null;
  const m = v.reduce((a, b) => a + b, 0) / v.length;
  return Math.sqrt(v.reduce((a, b) => a + (b - m) * (b - m), 0) / v.length);
}

function updateModel(now) {
  const win = state.samples.filter((s) => now - s.t <= CFG.MODEL_WINDOW_S * 1000 && s.speed > 0.5);
  if (win.length < 120) {
    state.model.valid = false;
    return;
  }
  const xs = win.map((s) => s.speed);
  const ys = win.map((s) => s.hr);
  const mx = xs.reduce((a, b) => a + b, 0) / xs.length;
  const my = ys.reduce((a, b) => a + b, 0) / ys.length;
  let cov = 0;
  let varx = 0;
  for (let i = 0; i < xs.length; i++) {
    cov += (xs[i] - mx) * (ys[i] - my);
    varx += (xs[i] - mx) * (xs[i] - mx);
  }
  if (varx / xs.length < 0.02) {
    state.model.valid = false;
    return;
  }
  const a = cov / varx;
  const b = my - a * mx;
  state.model = { a, b, valid: true };
  logger.log("model", "a", a.toFixed(1), "b", b.toFixed(0), "n", xs.length);
}

function tick() {
  try {
    state.ticks += 1;
    const now = Date.now();
    pollCadence();
    if (state.ticks % 5 === 0) pollDistance();

    // sample
    if (state.hr > 0) {
      state.samples.push({ t: now, hr: state.hr, speed: state.speed });
    }
    state.samples = state.samples.filter((s) => now - s.t <= CFG.SAMPLE_KEEP_S * 1000);

    if (now - state.lastRegressT >= CFG.REGRESS_EVERY_S * 1000) {
      state.lastRegressT = now;
      updateModel(now);
    }

    const h = state.hr;
    const c = state.cad;
    state.rho = c > 0 ? Math.abs(h - c) / c : 1;

    // rigidity over last 60 samples
    const recentHr = state.samples.slice(-60).map((s) => s.hr);
    const rg = std(recentHr);
    state.rigidity = rg == null ? 99 : rg;

    // residual: HR above what pace predicts
    let residual = null;
    if (state.model.valid && h > 0) {
      const exp = state.model.a * state.speed + state.model.b;
      residual = h - exp;
    }
    state.residual = residual == null ? state.residual : 0.85 * state.residual + 0.15 * residual;

    const resOk = residual != null && state.residual >= CFG.LOCK_RESIDUAL;
    const cadOk = c >= CFG.CAD_MIN && h >= CFG.HR_MIN;

    // state machine (hysteresis)
    if (state.phase === "LOCK") {
      state.lockSec += 1;
      const release = state.rho > CFG.RELEASE_RHO && state.residual < CFG.RELEASE_RESIDUAL;
      if (release) state.releaseSince = state.releaseSince || now;
      else state.releaseSince = 0;
      if (
        now - state.lockEnterT >= CFG.LOCK_MIN_DWELL_S * 1000 &&
        state.releaseSince &&
        now - state.releaseSince >= CFG.RELEASE_HOLD_S * 1000
      ) {
        state.phase = "TRUSTED";
        state.releaseSince = 0;
        logger.log("exit LOCK", "rho", state.rho.toFixed(3), "res", state.residual.toFixed(1));
      } else if (!state.longVibeDone && state.lockSec >= 60) {
        state.longVibeDone = true;
        try {
          if (!state.vb) state.vb = new Vibrator();
          state.vb.setMode(27);
          state.vb.start();
        } catch (e) {
          // ignore
        }
      }
    } else {
      // SUSPECT: decoupling without lock-level proximity
      if (resOk && cadOk && state.rho > CFG.LOCK_RHO) {
        state.suspectSince = state.suspectSince || now;
      } else if (!resOk) {
        state.suspectSince = 0;
      }
      // LOCK: rho very close + residual high + rigid
      const lockReady = resOk && cadOk && state.rho <= CFG.LOCK_RHO && state.rigidity <= CFG.LOCK_RIGIDITY;
      if (lockReady) {
        if (!state.lockCandidateSince) state.lockCandidateSince = now;
        if (now - state.lockCandidateSince >= CFG.LOCK_HOLD_S * 1000) {
          state.phase = "LOCK";
          state.lockEnterT = now;
          state.lockSec = 0;
          state.longVibeDone = false;
          state.suspectSince = 0;
          logger.log("ENTER LOCK", "rho", state.rho.toFixed(3), "res", state.residual.toFixed(1), "rig", state.rigidity.toFixed(1));
          try {
            if (!state.vb) state.vb = new Vibrator();
            state.vb.setMode(27);
            state.vb.start();
          } catch (e) {
            // ignore
          }
        }
      } else {
        state.lockCandidateSince = 0;
      }
      if (state.phase !== "LOCK") {
        if (state.suspectSince && now - state.suspectSince >= CFG.SUSPECT_HOLD_S * 1000) {
          state.phase = "SUSPECT";
        } else if (residual != null && state.residual >= CFG.DRIFT_RESIDUAL && state.rho > 0.02) {
          state.phase = "DRIFT";
        } else {
          state.phase = "TRUSTED";
        }
      }
    }

    // render
    const standby = !(c >= CFG.CAD_MIN && h >= CFG.HR_MIN);
    if (standby && state.phase !== "LOCK") {
      setText(ui.hr, h > 0 ? String(Math.round(h)) : "--");
      setColor(ui.hr, 0xffffff);
      setText(ui.status, "STANDBY");
      setColor(ui.status, 0x888888);
      setText(ui.hint, "Start running to collect data");
      setText(ui.reliability, relLine());
    } else if (state.phase === "LOCK") {
      setText(ui.hr, "--");
      setColor(ui.hr, 0xffb020);
      setText(ui.status, "CADENCE LOCK");
      setColor(ui.status, 0xffb020);
      setText(ui.hint, "Switch to effort — run by feel");
      setText(ui.reliability, relLine());
    } else if (state.phase === "SUSPECT") {
      setText(ui.hr, h > 0 ? String(Math.round(h)) : "--");
      setColor(ui.hr, 0xffffff);
      setText(ui.status, "HR CHECK");
      setColor(ui.status, 0xffd24a);
      setText(ui.hint, "HR rising without pace change");
      setText(ui.reliability, relLine());
    } else if (state.phase === "DRIFT") {
      setText(ui.hr, h > 0 ? String(Math.round(h)) : "--");
      setColor(ui.hr, 0xffffff);
      setText(ui.status, "HR DRIFT");
      setColor(ui.status, 0xffd24a);
      setText(ui.hint, "Pace steady, HR rising — hydrate / slow");
      setText(ui.reliability, relLine());
    } else {
      setText(ui.hr, h > 0 ? String(Math.round(h)) : "--");
      setColor(ui.hr, 0xffffff);
      setText(ui.status, "DATA LOOKS OK");
      setColor(ui.status, 0x7ed321);
      setText(ui.hint, "Keep running by feel");
      setText(ui.reliability, relLine());
    }
    setText(ui.cad, "Cadence " + (c > 0 ? Math.round(c) : "--"));
    setText(
      ui.residual,
      residual == null ? "Δpace-HR --" : "Δpace-HR " + (residual >= 0 ? "+" : "") + residual.toFixed(0)
    );

    if (state.ticks % 10 === 0) {
      logger.log(
        "s", state.ticks, "hr", h, "cad", c, "spd", state.speed.toFixed(2),
        "res", residual == null ? "na" : residual.toFixed(0), "rho", state.rho.toFixed(3),
        "rig", state.rigidity.toFixed(1), "phase", state.phase
      );
    }
  } catch (e) {
    logger.log("tick error", e);
  }
}

function mmss(sec) {
  const m = Math.floor(sec / 60);
  const s = sec % 60;
  return m + ":" + (s < 10 ? "0" : "") + s;
}

function relPct() {
  if (state.phase === "LOCK") return 0;
  const c = state.cad;
  const h = state.hr;
  if (c < CFG.CAD_MIN || h < CFG.HR_MIN) return null;
  const proxPenalty = Math.min(40, (state.rho / 0.03) * 40);
  const resPenalty = Math.min(30, Math.max(0, state.residual));
  return Math.max(0, Math.min(100, Math.round(100 - proxPenalty - resPenalty)));
}

function relLine() {
  if (state.phase === "LOCK") return "Data unusable (0%)   Lock " + mmss(state.lockSec);
  const r = relPct();
  return "Reliability " + (r == null ? "--" : r + "%") + "   Lock " + mmss(state.lockSec);
}

DataWidget({
  init() {
    logger.log("v0.7.0 init start");
    createWidget(widget.FILL_RECT, { x: 0, y: 0, w: px(480), h: px(480), color: 0x000000 });

    createWidget(widget.TEXT, {
      x: 0, y: px(26), w: px(480), h: px(38), color: 0xffffff, text_size: px(26),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE,
      text: "HR TRUST GUARD",
    });

    ui.hr = createWidget(widget.TEXT, {
      x: 0, y: px(78), w: px(480), h: px(130), color: 0xffffff, text_size: px(108),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE, text: "--",
    });

    ui.cad = createWidget(widget.TEXT, {
      x: 0, y: px(214), w: px(480), h: px(36), color: 0xbbbbbb, text_size: px(28),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE, text: "Cadence --",
    });

    ui.residual = createWidget(widget.TEXT, {
      x: 0, y: px(252), w: px(480), h: px(30), color: 0x777777, text_size: px(20),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE, text: "Δpace-HR --",
    });

    ui.status = createWidget(widget.TEXT, {
      x: 0, y: px(292), w: px(480), h: px(54), color: 0x7ed321, text_size: px(36),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE, text: "DATA LOOKS OK",
    });

    ui.hint = createWidget(widget.TEXT, {
      x: 0, y: px(350), w: px(480), h: px(32), color: 0x999999, text_size: px(21),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE, text: "Keep running by feel",
    });

    ui.reliability = createWidget(widget.TEXT, {
      x: 0, y: px(402), w: px(480), h: px(28), color: 0x777777, text_size: px(19),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE,
      text: "Reliability --%   Lock 0:00",
    });

    try {
      const hr = new HeartRate();
      state.hrObj = hr;
      hr.onCurrentChange(() => {
        const cur = hr.getCurrent();
        if (cur && cur > 0) state.hr = cur;
      });
    } catch (e) {
      logger.log("HeartRate error", e);
      setText(ui.status, "HR permission ERR");
      setColor(ui.status, 0xff5555);
    }

    state.timer = setInterval(tick, 1000);
    logger.log("v0.7.0 init done");
  },
  build() {
    this.init();
  },
  onInit() {},
  onDestroy() {
    if (state.timer) clearInterval(state.timer);
    try {
      if (state.hrObj) state.hrObj.offCurrentChange();
    } catch (e) {
      // ignore
    }
  },
});
