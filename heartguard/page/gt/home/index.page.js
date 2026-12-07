// Demo / preview page: lets users and judges open the app from the app list
// (the real product runs as a Workout Extension during a running workout).
import { createWidget, widget, prop, align, text_style } from "@zos/ui";
import { px, log } from "@zos/utils";
import { HeartRate } from "@zos/sensor";

const logger = log.getLogger("hr-trust-guard-page");
const state = { hr: 0, timer: null, hrObj: null };

function text(style) {
  return createWidget(widget.TEXT, style);
}

Page({
  onInit() {
    createWidget(widget.FILL_RECT, { x: 0, y: 0, w: px(480), h: px(480), color: 0x000000 });

    text({
      x: 0, y: px(28), w: px(480), h: px(40), color: 0xffffff, text_size: px(26),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE,
      text: "HR TRUST GUARD",
    });

    const hrText = text({
      x: 0, y: px(84), w: px(480), h: px(130), color: 0xffffff, text_size: px(104),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE,
      text: "--",
    });

    text({
      x: 0, y: px(226), w: px(480), h: px(30), color: 0x888888, text_size: px(22),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE,
      text: "Live heart rate (demo page)",
    });

    text({
      x: px(30), y: px(300), w: px(420), h: px(100), color: 0xbbbbbb, text_size: px(24),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE,
      text: "Full experience runs inside\nWorkout → Running → Extensions",
    });

    text({
      x: px(30), y: px(410), w: px(420), h: px(40), color: 0x777777, text_size: px(20),
      align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.NONE,
      text: "Detects cadence lock during workouts",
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
    }

    state.timer = setInterval(() => {
      hrText.setProperty(prop.MORE, {
        text: state.hr > 0 ? String(Math.round(state.hr)) : "--",
      });
    }, 1000);
  },

  build() {},

  onDestroy() {
    if (state.timer) clearInterval(state.timer);
    try {
      if (state.hrObj) state.hrObj.offCurrentChange();
    } catch (e) {
      // ignore
    }
  },
});
