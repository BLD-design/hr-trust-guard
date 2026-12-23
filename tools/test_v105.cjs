// Behaviour checks for v1.0.5 fixes, driving the REAL extension / Mini Program code
// in a Node vm with Zepp OS stubs. Run: node tools/test_v105.cjs   (no device needed)
//
// Covered:
//  - missing GPS pace: CHECK PULSE allowed, LOCK never; LOCK becomes possible once pace is valid
//  - LOCK runs on real elapsed seconds; release freezes the duration
//  - cooldown: RECOVERING display, Reliability "--", "Last lock"; normal score only after cooldown
//  - every LOCK entry vibrates (including a second LOCK in the same session)
//  - Mini Program: back-to-home releases HR + GPS, clears stale state, re-enter re-subscribes
//  - extension i18n (zh) + English fallback; mini zh labels
"use strict";

const fs = require("fs");
const path = require("path");
const vm = require("vm");

const REPO = path.resolve(__dirname, "..");
const EXT = path.join(REPO, "heartguard/data-widget/common/index.js");
const MINI = path.join(REPO, "heartguard-mini/page/gt/home/index.page.js");
const EXT_I18N = path.join(REPO, "heartguard/page/i18n");
const MINI_I18N = path.join(REPO, "heartguard-mini/page/i18n");
const DEMO_SRC = fs.readFileSync(path.join(REPO, "heartguard/data-widget/common/demo_data.js"), "utf8");
const DEMO = JSON.parse(DEMO_SRC.match(/DEMO\s*=\s*(\[[\s\S]*?\]);/)[1]);

let failures = 0;
function ok(cond, msg) {
  if (cond) console.log("  PASS  " + msg);
  else {
    failures += 1;
    console.log("  FAIL  " + msg);
  }
}
function eq(actual, expected, msg) {
  ok(actual === expected, `${msg} (expected ${JSON.stringify(expected)}, got ${JSON.stringify(actual)})`);
}
function relUi(T) {
  return (T.ui.reliability || T.ui.rel)._text;
}
function section(s) {
  console.log("\n== " + s);
}

function parsePo(file) {
  const out = {};
  let key = null;
  for (const raw of fs.readFileSync(file, "utf8").split(/\r?\n/)) {
    let m = raw.match(/^msgid "(.*)"\s*$/);
    if (m) { key = m[1]; continue; }
    m = raw.match(/^msgstr "(.*)"\s*$/);
    if (m && key != null) { out[key] = m[1].replace(/\\n/g, "\n"); key = null; }
  }
  return out;
}
function fmt(str, args) {
  let i = 0;
  return str.replace(/%s|%%/g, (m) => (m === "%%" ? "%" : String(args[i++])));
}

function widgetStub() {
  return {
    _text: "",
    _color: 0,
    setProperty(p, o) {
      if (o && typeof o.text !== "undefined") this._text = o.text;
      if (o && typeof o.color !== "undefined") this._color = o.color;
    },
  };
}
function cw(type, opts) {
  const w = widgetStub();
  if (opts && typeof opts.text !== "undefined") w._text = opts.text;
  return w;
}
const common = {
  Math, JSON, Date, isNaN, parseFloat, parseInt, String, Number, Array, Object,
  console,
  px: (v) => v,
  prop: { MORE: "more" },
  align: { CENTER_H: 1, CENTER_V: 2 },
  text_style: { NONE: 0 },
  widget: new Proxy({}, { get: () => "widget" }),
  createWidget: cw,
  clearTimeout: () => {},
  clearInterval: () => {},
};

function loadExtension(locale, brokenI18n) {
  let src = stripImports(fs.readFileSync(EXT, "utf8"));
  const cut = src.indexOf("DataWidget({");
  if (cut < 0) throw new Error("DataWidget marker missing");
  src = src.slice(0, cut) + "\n;globalThis.__T = { state, CFG, detect, slope, reliability, render, ui, vibrate, demoStep, tick, resetDemoSession, resetLiveSession, demoStartIndex };\n";
  const po = parsePo(path.join(EXT_I18N, locale === "zh" ? "zh-CN.po" : "en-US.po"));
  const stats = { vibStarts: 0, vibModes: [], vibStops: 0, logs: [] };
  const sandbox = Object.assign({}, common, {
    setTimeout: () => 0,
    log: { getLogger: () => ({ log: (...a) => stats.logs.push(a.join(" ")) }) },
    HeartRate: class { onCurrentChange() {} getCurrent() { return 0; } offCurrentChange() {} },
    Vibrator: class {
      setMode(m) { stats.vibModes.push(m); }
      start() { stats.vibStarts += 1; }
      stop() { stats.vibStops += 1; }
    },
    VIBRATOR_SCENE_STRONG_REMINDER: 27,
    getSportData: () => {},
    DEMO,
    getText: brokenI18n
      ? () => { throw new Error("no locale bundle"); }
      : (key, ...args) => (Object.prototype.hasOwnProperty.call(po, key) ? fmt(po[key], args) : key),
  });
  vm.createContext(sandbox);
  vm.runInContext(src, sandbox, { filename: EXT });
  const T = sandbox.__T;
  // The extension creates its widgets inside init(); give render() stand-in widgets.
  for (const k of ["hr", "cad", "status", "hint", "reliability", "delta"]) T.ui[k] = widgetStub();
  return { T, stats };
}

function loadMini(locale) {
  let src = stripImports(fs.readFileSync(MINI, "utf8"));
  const cut = src.indexOf("Page({");
  if (cut < 0) throw new Error("Page marker missing");
  src = src.slice(0, cut) + "\n;globalThis.__T = { state, CFG, detect, render, enterHome, enterLive, enterDemo, cleanupSensors, liveTick, demoStep, tick, onGeoChange, ui, reliability, resetDemoSession };\n";
  const po = parsePo(path.join(MINI_I18N, locale === "zh" ? "zh-CN.po" : "en-US.po"));
  const stats = {
    hrConstructed: 0, hrListeners: 0, hrActive: 0, hrOff: 0,
    geoStarted: 0, geoStopped: 0, geoActive: 0,
    vibStarts: 0, vibModes: [], vibStops: 0, logs: [],
    steps: 0, gpsStatus: "A",
  };
  class HeartRate {
    constructor() { stats.hrConstructed += 1; }
    onCurrentChange(cb) { this._cb = cb; stats.hrListeners += 1; stats.hrActive += 1; }
    offCurrentChange() { if (this._cb) { this._cb = null; stats.hrActive -= 1; } stats.hrOff += 1; }
    getCurrent() { return 0; }
  }
  class Step {
    getCurrent() { return stats.steps; }
    offChange() {}
  }
  class Geolocation {
    onChange(cb) { this._cb = cb; }
    start() { stats.geoStarted += 1; stats.geoActive += 1; }
    stop() { stats.geoStopped += 1; stats.geoActive -= 1; }
    getStatus() { return stats.gpsStatus; }
    getLatitude() { return 0; }
    getLongitude() { return 0; }
  }
  class Vibrator {
    setMode(m) { stats.vibModes.push(m); }
    start() { stats.vibStarts += 1; }
    stop() { stats.vibStops += 1; }
  }
  const sandbox = Object.assign({}, common, {
    setInterval: () => 0, clearInterval: () => {}, setTimeout: () => 0,
    log: { getLogger: () => ({ log: (...a) => stats.logs.push(a.join(" ")) }) },
    getDeviceInfo: () => ({ screenShape: "round", width: 480, height: 480 }),
    SCREEN_SHAPE_SQUARE: "square",
    setStatusBarVisible: () => {},
    HeartRate, Step, Geolocation, Vibrator,
    VIBRATOR_SCENE_STRONG_REMINDER: 27,
    onDigitalCrown: () => {}, offDigitalCrown: () => {},
    onKey: () => {}, offKey: () => {},
    KEY_HOME: 1, KEY_SELECT: 2, KEY_BACK: 3, KEY_UP: 4, KEY_DOWN: 5, KEY_EVENT_CLICK: 1,
    DEMO,
    deleteWidget: () => {},
    getText: (key, ...args) => (Object.prototype.hasOwnProperty.call(po, key) ? fmt(po[key], args) : key),
  });
  vm.createContext(sandbox);
  vm.runInContext(src, sandbox, { filename: MINI });
  return { T: sandbox.__T, stats };
}

const BASE = 1000000;
function stripImports(src) {
  // Single-line and multi-line `import ... from "...";` statements (ES modules).
  return src.replace(/^import[\s\S]*?from\s+["'][^"']+["'];\s*$/gm, "");
}
// Feed one second of data into the extension's real detect()+render().
function driveExt(T, s, hr, cad, speed) {
  const now = BASE + s * 1000;
  const S = T.state;
  S.hr = hr; S.cad = cad; S.speed = speed;
  S.samples.push({ t: now, hr });
  S.samples = S.samples.filter((x) => now - x.t <= 420000);
  T.detect(now);
  T.render();
}
function driveMini(T, s, hr, cad, speed) {
  const now = BASE + s * 1000;
  const S = T.state;
  S.hr = hr; S.cad = cad; S.speed = speed;
  S.samples.push({ t: now, hr });
  S.samples = S.samples.filter((x) => now - x.t <= 420000);
  T.detect(now);
  T.render();
}

function runLockCycle(label, T, drive, getStats) {
  section(label + ": LOCK timing, cooldown display, second LOCK vibration");
  const S = T.state;
  let s = 0;
  // Build a cadence-lock pattern: rising HR toward a steady cadence of 168; pace valid.
  while (S.phase !== "LOCK" && s < 80) { drive(T, s, 154 + 0.5 * s, 168, 2.8); s += 1; }
  ok(S.phase === "LOCK", "synthetic rising HR near cadence reaches LOCK");
  const lockS = s - 1;
  eq(S.lockSec, 0, "lockSec starts at 0 on entry");
  const vibAfterFirst = getStats().vibStarts;
  ok(vibAfterFirst >= 1, "first LOCK vibrates");
  // Recovery: HR drops to 145 (delta 23, HR <= 155, slope <= 0) -> 30 s recovery; 120 s min latch.
  let exitS = null;
  for (let k = 1; k <= 200 && exitS === null; k += 1) {
    drive(T, lockS + k, 145, 168, 2.8);
    if (S.phase === "NORMAL") exitS = lockS + k;
  }
  ok(exitS !== null, "LOCK releases after recovery evidence");
  eq(exitS - lockS, 120, "release happens 120 real seconds after entry (not at a tick count)");
  eq(S.lockSec, 120, "locked duration is frozen in real seconds (2:00)");
  eq(T.ui.status._text, "RECOVERING", "cooldown status shows RECOVERING (not DATA LOOKS OK)");
  eq(T.ui.hint._text, "Recovery watch — keep it easy", "cooldown hint");
  eq(relUi(T), "Reliability -- · Last lock 2:00", "cooldown: Reliability suppressed to --, timer labelled Last lock");
  eq(S.phase, "NORMAL", "detection phase itself stays NORMAL");
  // Still cooling one second before expiry
  drive(T, exitS + 119, 145, 168, 2.8);
  eq(T.ui.status._text, "RECOVERING", "still RECOVERING at cooldown-1 s");
  // cooldownUntil = exit + 120 s; at exit+120 it is no longer > now.
  drive(T, exitS + 120, 145, 168, 2.8);
  eq(S.cooldownUntil > BASE + (exitS + 120) * 1000, false, "cooldown expired at exit+120 s");
  eq(T.ui.status._text, "DATA LOOKS OK", "after cooldown: DATA LOOKS OK");
  eq(relUi(T), "Reliability 100% · Last lock 2:00", "after cooldown: score recomputed, still labelled Last lock");
  // Second LOCK after cooldown: rising HR from 150 at 0.5 bpm/s -> reaches LOCK again.
  let s2 = exitS + 121;
  while (S.phase !== "LOCK" && s2 < exitS + 121 + 80) { drive(T, s2, 150 + 0.5 * (s2 - (exitS + 121)), 168, 2.8); s2 += 1; }
  ok(S.phase === "LOCK", "second LOCK in the same session is reachable");
  eq(getStats().vibStarts, vibAfterFirst + 1, "second LOCK vibrates again");
  return { lockS, exitS };
}

function runMissingPace(label, T, drive) {
  section(label + ": missing GPS pace -> CHECK PULSE at most, never LOCK");
  const S = T.state;
  let sawLock = false;
  let sawSuspect = false;
  for (let s = 0; s <= 50; s += 1) {
    drive(T, s, 154 + 0.4 * s, 168, 0); // speed 0 -> pace null
    if (S.phase === "SUSPECT") sawSuspect = true;
    if (S.phase === "LOCK") sawLock = true;
  }
  ok(sawSuspect, "reaches SUSPECT (CHECK PULSE) with no pace");
  ok(!sawLock, "never reaches LOCK while pace is missing");
  eq(T.ui.status._text, "CHECK PULSE", "status shows CHECK PULSE at the end of the no-pace stretch");
  // Once a real pace is available, the same suspicious pattern can advance to LOCK.
  let s = 51;
  while (S.phase !== "LOCK" && s <= 100) { drive(T, s, 171 + 0.05 * (s - 51), 168, 2.8); s += 1; }
  ok(S.phase === "LOCK", "LOCK becomes reachable after a valid pace arrives");
}

function main() {
  // ---------- extension: missing pace ----------
  {
    const { T } = loadExtension("en", false);
    T.state.phase = "STANDBY";
    runMissingPace("extension", T, driveExt);
  }
  // ---------- extension: lock cycle / cooldown / second vibration ----------
  {
    const { T, stats } = loadExtension("en", false);
    T.state.phase = "STANDBY";
    runLockCycle("extension", T, driveExt, () => stats);
  }
  // ---------- extension: zh localisation + English fallback ----------
  {
    const zh = loadExtension("zh", false);
    zh.T.state.phase = "STANDBY";
    // drive to LOCK, then release to cooling and check Chinese strings
    let s = 0;
    while (zh.T.state.phase !== "LOCK" && s < 80) { driveExt(zh.T, s, 154 + 0.5 * s, 168, 2.8); s += 1; }
    let exitS = null;
    for (let k = 1; k <= 200 && exitS === null; k += 1) {
      driveExt(zh.T, s - 1 + k, 145, 168, 2.8);
      if (zh.T.state.phase === "NORMAL") exitS = s - 1 + k;
    }
    section("extension: Chinese i18n via @zos/i18n (getText stub from zh-CN.po)");
    eq(zh.T.ui.status._text, "恢复观察中", "zh cooldown status 恢复观察中");
    eq(zh.T.ui.reliability._text, "可信度 -- · 上次锁定 2:00", "zh cooldown reliability line");
    console.log("  INFO  zh hint: " + zh.T.ui.hint._text);

    const fb = loadExtension("zh", true); // getText throws -> must fall back to English
    fb.T.state.phase = "STANDBY";
    let s2 = 0;
    while (fb.T.state.phase !== "LOCK" && s2 < 80) { driveExt(fb.T, s2, 154 + 0.5 * s2, 168, 2.8); s2 += 1; }
    for (let k = 1; k <= 200 && fb.T.state.phase === "LOCK"; k += 1) driveExt(fb.T, s2 - 1 + k, 145, 168, 2.8);
    section("extension: broken/missing locale bundle -> English fallback");
    ok(fb.T.ui.status._text !== "st_recover" && fb.T.ui.status._text.length > 0,
      "status is a real English string, not a raw key: " + JSON.stringify(fb.T.ui.status._text));
    eq(fb.T.ui.status._text, "RECOVERING", "fallback status RECOVERING");
    eq(fb.T.ui.reliability._text, "Reliability -- · Last lock 2:00", "fallback reliability line");
  }
  // ---------- mini: missing pace ----------
  {
    const { T } = loadMini("en");
    T.enterLive();
    runMissingPace("mini", T, driveMini);
  }
  // ---------- mini: lock cycle / cooldown / second vibration ----------
  {
    const { T, stats } = loadMini("en");
    T.enterLive();
    runLockCycle("mini", T, driveMini, () => stats);
  }
  // ---------- mini: back to home releases sensors, clears state, re-enters cleanly ----------
  {
    const { T, stats } = loadMini("en");
    T.enterLive();
    eq(stats.hrActive, 1, "enterLive: one HR listener active");
    eq(stats.geoActive, 1, "enterLive: geolocation started");
    eq(T.state.hrObj !== null && T.state.geoObj !== null && T.state.stepObj !== null, true, "sensor objects exist in LIVE");
    T.onGeoChange(); // harmless with zero coordinates
    // Dirty the state like a real run would.
    T.state.hr = 171; T.state.cad = 170; T.state.speed = 2.83; T.state.gpsSpeed = 2.83;
    T.state.cooldownUntil = Date.now() + 60000; T.state.lockSec = 78;
    T.state.lastLat = 45.7; T.state.lastLon = 126.6; T.state.lastGpsT = Date.now();
    T.enterHome();
    section("mini: enterHome releases HR/GPS and clears state");
    eq(stats.hrActive, 0, "HR listener removed on enterHome");
    eq(stats.geoActive, 0, "Geolocation stopped on enterHome");
    eq(T.state.hrObj, null, "hrObj nulled");
    eq(T.state.stepObj, null, "stepObj nulled");
    eq(T.state.geoObj, null, "geoObj nulled");
    eq(T.state.hr, 0, "hr cleared");
    eq(T.state.cad, 0, "cad cleared");
    eq(T.state.speed, 0, "speed cleared");
    eq(T.state.gpsSpeed, 0, "gpsSpeed cleared");
    eq(T.state.cooldownUntil, 0, "cooldownUntil cleared");
    eq(T.state.lockSec, 0, "lockSec cleared");
    eq(T.state.lastLat, null, "lastLat cleared");
    eq(T.state.mode, "HOME", "mode HOME");
    T.enterLive();
    section("mini: re-enter LIVE subscribes fresh sensors");
    eq(stats.hrConstructed, 2, "new HeartRate constructed on re-entry");
    eq(stats.hrActive, 1, "HR listener active again");
    eq(stats.geoStarted, 2, "Geolocation restarted");
    eq(stats.geoActive, 1, "Geolocation active again");
    eq(T.state.hr, 0, "fresh session starts with hr 0");
    eq(T.state.cad, 0, "fresh session starts with cad 0");
    eq(T.state.cooldownUntil, 0, "fresh session starts with cooldownUntil 0");
  }
  // ---------- mini zh labels ----------
  {
    const { T } = loadMini("zh");
    T.enterLive();
    let s = 0;
    while (T.state.phase !== "LOCK" && s < 80) { driveMini(T, s, 154 + 0.5 * s, 168, 2.8); s += 1; }
    let exitS = null;
    for (let k = 1; k <= 200 && exitS === null; k += 1) {
      driveMini(T, s - 1 + k, 145, 168, 2.8);
      if (T.state.phase === "NORMAL") exitS = s - 1 + k;
    }
    section("mini: Chinese UI labels");
    eq(T.ui.status._text, "恢复观察中", "zh RECOVERING");
    eq(relUi(T), "可信度 -- · 上次锁定 2:00", "zh cooldown reliability line");
    console.log("  INFO  zh hint: " + T.ui.hint._text);
  }
  // ---------- mini LIVE experience: default selection, GPS hint, faster cadence ----------
  {
    const { T, stats } = loadMini("en");
    section("mini LIVE experience: default selection, GPS searching, faster cadence");
    eq(T.state.sel, 1, "default home selection is LIVE MODE");
    T.enterLive();
    eq(T.state.gpsFix, false, "LIVE starts without a GPS fix");
    eq(T.ui.src._text, "LIVE · STEP CADENCE · GPS SEARCHING", "explicit GPS searching hint while no fix");
    eq(T.ui.line._text, "pace --", "pace still shown as -- before the first fix");
    T.onGeoChange(); // stub position (0,0) with status A -> first fix
    T.render();
    eq(T.state.gpsFix, true, "gpsFix true after a valid position");
    eq(T.ui.src._text, "LIVE · STEP CADENCE", "searching hint replaced once GPS is fixed");
    // Step counter: ~160 spm (advance 3,3,2... per second) should show quickly.
    const base = 2000000;
    T.state.lastStep = 0;
    T.state.lastStepT = base - 1000;
    T.state.hr = 66;
    const seq = [0, 3, 6, 8, 11, 14, 16, 19, 22, 24, 27, 29, 32, 35, 37, 40, 43, 45, 48, 51, 53, 56];
    let firstCadAt = -1;
    for (let s = 0; s < seq.length; s += 1) {
      stats.steps = seq[s];
      T.liveTick(base + s * 1000);
      if (firstCadAt < 0 && T.state.cad > 0) firstCadAt = s;
    }
    ok(firstCadAt >= 0 && firstCadAt <= 2, `cadence appears by tick ${firstCadAt} (was ~6 with the 5-tick buffer)`);
    ok(T.state.cad >= 140 && T.state.cad <= 190, `cadence near the expected ~160 spm (got ${T.state.cad})`);
    // Stop moving: no new steps -> rates 0 -> median 0 -> display "--".
    for (let s = 0; s < 8; s += 1) T.liveTick(base + (seq.length + s) * 1000);
    eq(T.state.cad, 0, "cadence decays to 0 after stopping");
    eq(T.ui.cad._text, "Cadence --", "stopped cadence displays as --");
    // Returning home defaults to LIVE again (even if DEMO had been selected).
    T.state.sel = 0;
    T.enterHome();
    eq(T.state.sel, 1, "enterHome resets home selection to LIVE MODE");
  }
  // ---------- DEMO loop wrap: state must reset, not carry cooldown/lock/old samples ----------
  {
    const { T } = loadExtension("en", false);
    T.state.demoOn = true;
    T.resetDemoSession();
    const startIdx = T.demoStartIndex();
    for (let i = 1; i <= 144; i += 1) T.demoStep(); // tick 144 wraps the 480-sample replay
    section("extension: DEMO loop wraps with clean state");
    eq(T.state.demoIdx, startIdx, "demo index back at start after wrap");
    eq(T.state.lockSec, 0, "lockSec cleared at wrap");
    eq(T.state.cooldownUntil, 0, "cooldownUntil cleared at wrap");
    eq(T.state.phase, "NORMAL", "phase reset at wrap (no stuck LOCK / RECOVERING)");
    eq(T.state.samples.length, 48, "samples reseeded for the next pass (t=0..235 s)");
    let sawLock = false, sawNormalAfterLock = false;
    for (let i = 145; i <= 330; i += 1) {
      T.demoStep();
      if (T.state.phase === "LOCK") sawLock = true;
      if (sawLock && T.state.phase === "NORMAL") sawNormalAfterLock = true;
    }
    ok(sawLock, "second DEMO pass reaches LOCK again");
    ok(sawNormalAfterLock, "second DEMO pass leaves LOCK normally (lock/cooldown timeline not stuck)");

    const m = loadMini("en");
    m.T.enterDemo(); // demoStep #1
    for (let i = 2; i <= 144; i += 1) m.T.demoStep();
    section("mini: DEMO loop wraps with clean state");
    eq(m.T.state.demoIdx, startIdx, "demo index back at start after wrap");
    eq(m.T.state.lockSec, 0, "lockSec cleared at wrap");
    eq(m.T.state.cooldownUntil, 0, "cooldownUntil cleared at wrap");
    eq(m.T.state.phase, "NORMAL", "phase reset at wrap");
    eq(m.T.state.samples.length, 48, "samples reseeded for the next pass (t=0..235 s)");
    let mSawLock = false, mSawNormal = false;
    for (let i = 145; i <= 330; i += 1) {
      m.T.demoStep();
      if (m.T.state.phase === "LOCK") mSawLock = true;
      if (mSawLock && m.T.state.phase === "NORMAL") mSawNormal = true;
    }
    ok(mSawLock, "mini second DEMO pass reaches LOCK again");
    ok(mSawNormal, "mini second DEMO pass leaves LOCK normally");
  }
  // ---------- extension: auto DEMO must yield to real cadence (outdoor run start bug) ----------
  {
    const { T } = loadExtension("en", false);
    section("extension: auto DEMO yields to live cadence");
    // (a) No workout data at tick 10 -> DEMO starts (existing preview behaviour).
    T.state.ticks = 9;
    T.state.demoOn = false;
    T.state.realCad = 0;
    T.tick();
    ok(T.state.demoOn === true, "no cadence at tick 10 still enters DEMO (preview behaviour kept)");
    ok(T.ui.delta._text.includes("DEMO"), "DEMO label shown while replaying");
    // (b) Real cadence arrives -> leave DEMO immediately, no DEMO label, live HR restored.
    T.state.realCad = 170;
    T.state.realHr = 150;
    T.state.speedHist = [];
    T.tick();
    eq(T.state.demoOn, false, "real cadence ends DEMO (demoOn=false)");
    eq(T.state.cad, 170, "live cadence adopted");
    eq(T.state.hr, 150, "latest real HR restored (not a demo HR value)");
    ok(!T.ui.delta._text.includes("DEMO"), "DEMO label removed; now shows live pace line");
    eq(T.ui.delta._text, "pace --", "live delta line with no distance yet");
    ok(T.state.samples.length === 1 && T.state.samples[0].t > 1000000000, "demo-time samples dropped; real-time stream started");
    eq(T.state.phase, "NORMAL", "detection continues as live (not replay time)");
    // (c) A second tick with realCad still >0 must not re-enter DEMO.
    T.tick();
    eq(T.state.demoOn, false, "does not re-enter DEMO while real cadence exists");
  }

  console.log("\n" + (failures ? `FAILED: ${failures} check(s)` : "ALL CHECKS PASSED"));
  process.exit(failures ? 1 : 0);
}

main();
