// Replay harness for the *actual* v1.0.4 extension detection code.
//
// It loads heartguard/data-widget/common/index.js in a Node vm with tiny stubs for
// the Zepp OS modules, then feeds a pre-computed per-second series through the
// real detect() function. No detection logic is duplicated in JavaScript here.
//
// Usage: node replay_v104.cjs <path/to/data-widget/common/index.js> <series.json>
// Input : [[t_seconds, hr, cadence, speed_mps], ...]
// Output: JSON array of phase strings, one per input row.
"use strict";

const fs = require("fs");
const vm = require("vm");

const srcPath = process.argv[2];
const inputPath = process.argv[3];
if (!srcPath || !inputPath) {
  console.error("usage: node replay_v104.cjs <index.js> <series.json>");
  process.exit(2);
}

let src = fs.readFileSync(srcPath, "utf8");
// The Zepp OS modules are replaced by sandbox stubs, so drop the ES imports.
src = src.replace(/^import\s[^\n]*;\s*$/gm, "");
const marker = "DataWidget({";
const cut = src.indexOf(marker);
if (cut < 0) throw new Error("DataWidget entry not found");
src = src.slice(0, cut) + "\n;globalThis.__replay = { state, detect, slope, reliability };\n";

const noop = () => {};
const sandbox = {
  console,
  Math,
  JSON,
  Date,
  setTimeout: () => 0,
  clearTimeout: noop,
  createWidget: () => ({ setProperty: noop }),
  widget: new Proxy({}, { get: () => "widget" }),
  prop: { MORE: "more" },
  align: {},
  text_style: {},
  px: (v) => v,
  log: { getLogger: () => ({ log: noop }) },
  HeartRate: class {
    onCurrentChange() {}
    getCurrent() { return 0; }
    offCurrentChange() {}
  },
  Vibrator: class {
    setMode() {}
    start() {}
    stop() {}
  },
  VIBRATOR_SCENE_STRONG_REMINDER: 0,
  getSportData: () => {},
  DEMO: [],
};
vm.createContext(sandbox);
vm.runInContext(src, sandbox, { filename: srcPath });

const R = sandbox.__replay;
const rows = JSON.parse(fs.readFileSync(inputPath, "utf8"));
const out = [];
for (const row of rows) {
  const t = row[0];
  const hr = row[1];
  const cad = row[2];
  const speed = row[3];
  if (!(hr > 0) || !(cad > 0) || !(speed > 0)) {
    out.push(R.state.phase);
    continue;
  }
  R.state.hr = hr;
  R.state.cad = cad;
  R.state.speed = speed;
  R.state.samples.push({ t: t * 1000, hr });
  R.state.samples = R.state.samples.filter((s) => t * 1000 - s.t <= 420 * 1000);
  R.detect(t * 1000);
  out.push(R.state.phase);
}
process.stdout.write(JSON.stringify(out));
