# Privacy Policy — HR Trust Guard

Last updated: 2026-12-23

## English

HR Trust Guard is a Zepp OS app for runners. It runs entirely on your watch. The App Store build is a standalone Mini Program; a separate dual-form build (Workout Extension + standalone page) is available from the open-source repository.

**What the app accesses**

- Heart rate from the watch's optical sensor, to display your current heart rate and estimate whether it may be unreliable.
- Workout data provided by the watch's workout system (cadence, distance, speed/pace), only when running as a Workout Extension in the dual-form build, to compare heart rate with pace and cadence.
- Step count from the watch, in the standalone Mini Program, to estimate cadence while running.
- GPS location, in the standalone Mini Program, to estimate pace while running (only while the app is open).
- Screen shape and size, to adapt the layout to round and square screens.

**What the app does with it**

All processing happens locally on the watch, in real time. The app does not create an account, does not store your data in the cloud, and does not transmit any data to us or to third parties. No third-party SDK, analytics, tracking or advertising components are included. The app does not request network access.

**Data retention**

No data is retained after a workout ends. The app does not write workout data to storage beyond what the watch's workout system already records.

**Permissions**

- `data:user.hd.heart_rate` — read the optical heart-rate sensor while the app is running.
- `data:user.hd.workout` — read live workout data (cadence, distance, pace/speed) only when running as a Workout Extension in the dual-form build (not requested by the store Mini Program).
- `data:user.hd.step` — read the step counter to estimate cadence in the standalone Mini Program mode.
- `device:os.geolocation` — read GPS position to estimate pace in the standalone Mini Program mode (only while the app is open).
- `data:os.device.info` — read screen shape and size to adapt the layout to round and square screens.

**Not a medical device**

HR Trust Guard is a training aid, not a medical device. It does not measure, correct or diagnose heart rate or any health condition. If you have a medical concern, consult a professional.

**Children**

The app is not directed at children and collects no personal data.

**Changes**

If this policy changes, the updated version will be published in this file and in the app's store listing.

**Contact**

Open an issue at https://github.com/BLD-design/hr-trust-guard/issues

## 中文

HR Trust Guard 是运行在 Zepp OS 手表上的跑步应用，所有计算都在手表本地完成。商店版为独立 Mini Program；开源仓库另提供双形态构建（Workout Extension + 独立页面），其中运动扩展会读取手表运动系统的数据。

**访问的数据**

- 心率：来自手表光学心率传感器，用于显示当前心率并判断其是否可能不可信。
- 运动数据：仅在双形态构建中以运动扩展形式运行时，读取手表运动系统提供的实时运动数据（步频、距离、速度/配速），用于比较心率与配速、步频的关系。
- 计步：在独立 Mini Program 中读取计步器，用于估算步频。
- GPS 位置：在独立 Mini Program 中读取 GPS 位置，用于估算配速（仅在应用打开时）。
- 屏幕信息：读取屏幕形状与尺寸，用于适配圆屏与方形屏。

**数据用途**

所有处理均在手表本地实时完成。本应用不注册账号、不上传云端、不向开发者或任何第三方传输数据；不包含任何第三方 SDK、统计、追踪或广告组件；不申请网络权限。

**数据保留**

运动结束后不保留任何数据；除手表运动系统本身记录的内容外，应用不额外写入存储。

**权限说明**

- `data:user.hd.heart_rate`：应用运行时读取光学心率。
- `data:user.hd.workout`：仅在双形态构建中以运动扩展形式运行时读取实时运动数据（步频、距离、配速/速度）；商店版 Mini Program 不申请该权限。
- `data:user.hd.step`：独立小程序模式下读取计步器，用于估算步频。
- `device:os.geolocation`：独立小程序模式下读取 GPS 位置，用于估算配速（仅在应用打开时）。
- `data:os.device.info`：读取屏幕形状与尺寸，用于适配圆屏与方形屏。

**非医疗设备**

HR Trust Guard 是训练辅助工具，不是医疗设备，不测量、不校正、不诊断心率或任何健康状况。如有健康问题请咨询专业人士。

**儿童**

本应用不面向儿童，且不收集任何个人数据。

**变更**

如隐私政策发生变化，将更新本文件及应用商店说明。

**联系方式**

请在 https://github.com/BLD-design/hr-trust-guard/issues 提交 issue。
