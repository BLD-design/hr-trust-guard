# App Store listing copy — HR Trust Guard

## English

**Name (≤ 30 chars)**

```
HR Trust Guard
```

**Short description / 一句话简介**

```
A trust signal for optical heart rate: know when not to trust the number and run by feel.
```

**Full description**

```
Optical heart rate can lock onto your cadence — especially in the cold. The watch shows a number that looks like heart rate but is really your step rate. Easy runs then look like hard efforts, and heart-rate-led training stops matching reality.

HR Trust Guard is a Zepp OS app for runners. It does not try to correct your heart rate. Instead, it gives you a clear trust signal:

• Live heart rate, cadence and pace
• Detects when heart rate keeps mirroring cadence while pace says otherwise
• Raises a strong vibration and shows "HR MAY BE WRONG" — switch to effort
• Hides the heart-rate number while HR MAY BE WRONG is active, so you stop chasing it
• Locks the alert for at least 2 minutes, so the signal does not flicker
• Shows a live Reliability estimate and lock timer while you run

The store build is the standalone Mini Program. A separate dual-form build (Workout Extension + Mini Program, Cheetah Pro preview) is available from the open-source repository. In the standalone app, a demo replay of a real winter run (clearly labelled DEMO) shows how the states work.

Not a medical device. Does not correct or replace heart-rate measurement.

Source code: https://github.com/BLD-design/hr-trust-guard
```

**Permissions**

```
Heart rate (data:user.hd.heart_rate) — read the optical sensor while running
Step count (data:user.hd.step) — estimate cadence while running
Location (device:os.geolocation) — GPS position to estimate pace while running
Device information (data:os.device.info) — screen size and shape, to adapt the layout
```

**SDK included**

```
None
```

**Category**

```
Per Zepp console (standalone Mini Program, not a Workout Extension)
```

## 中文

**名称**

```
HR Trust Guard
```

**简短介绍**

```
给光电心率一个"信任信号"：知道什么时候不该相信这个数字，按体感跑。
```

**详细描述**

```
低温下光电心率可能会把步频"锁"成心率：手表显示的数字看起来是心率，实际上接近你的步频。轻松跑变成"高强度"，以心率为主导的训练就失真了。

HR Trust Guard 是一款面向跑者的 Zepp OS 应用。它不试图修正你的心率，而是给你一个清晰的信任信号：

• 实时显示心率、步频与配速
• 当心率持续贴近步频、而配速不支持这个心率时发出提醒
• 强震动 + 屏幕显示 "HR MAY BE WRONG"，提示切换到体感
• 在 HR MAY BE WRONG 期间隐藏心率数字，避免你继续盯着它
• 警告至少锁定 2 分钟，不会来回闪烁
• 运行中实时显示 Reliability 可信度估计与锁定计时

商店版为独立 Mini Program。另有双形态构建（Workout Extension + Mini Program，Cheetah Pro 预览版）可在开源仓库获取。独立应用内回放一次真实冬跑（明确标注 DEMO），方便体验各个状态。

非医疗设备，不校正、不替代心率测量。

开源代码：https://github.com/BLD-design/hr-trust-guard
```

**权限说明**

```
心率（data:user.hd.heart_rate）：运动时读取光学心率传感器
计步（data:user.hd.step）：运动时读取步数，用于估算步频
位置（device:os.geolocation）：读取 GPS 位置，用于估算配速
设备信息（data:os.device.info）：读取屏幕尺寸与形状，用于适配界面
```

**是否包含 SDK**

```
否
```
