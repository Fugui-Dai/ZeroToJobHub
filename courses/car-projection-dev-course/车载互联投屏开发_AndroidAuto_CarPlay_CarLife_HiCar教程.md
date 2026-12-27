# 车载互联投屏开发：Android Auto / CarPlay / CarLife+ / HiCar（22 课 + 2 附录）

> **官方开发者平台与权威文档直链**（适配基线：`Car App Library / CarPlay / CarLife+ / HiCar` · 核验 `2026-12`）：[Android for Cars 文档](https://developer.android.com/training/cars) · [DHU 模拟器测试](https://developer.android.com/training/cars/testing) · [Apple CarPlay 开发者](https://developer.apple.com/carplay) · [CarPlay Framework](https://developer.apple.com/documentation/carplay) · [华为开发者文档中心](https://developer.huawei.com/consumer/en/doc/) · [百度开发者中心](https://developer.baidu.com/)  
> *合规与行车安全红线：车载开发受极其严格的**驾驶防分心法规、官方授权准入（Entitlement / 合作认证）与隐私规范**约束；**严禁逆向破解车机协议、绕过行驶中视频播放限制或非法入侵/修改车辆 CAN 总线与安全网关！** 具体 API、授权品类与认证流程以四大平台最新官方文档为准。*

> **配套前置课**：建议先打通 [Android 与 Framework](../android-framework-course/android_framework_course.html) 或 [Apple / iOS 开发](../apple-dev-course/apple_dev_course.html) 基础。

## 阶段一：全景认知与纠偏（告别“镜像投屏”幻想）（第 1–4 课）

### 第 1 课 `【零基础必修】` 车载投屏的真相：为什么不能把手机屏幕随便镜上去？

**核心本质**：四大主流车载互联都不是简单的“把手机画面录屏丢给车机”，而是**手机负责算力和联网 + 车机负责显示、触控/旋钮/方向盘按键、麦克风与音响输出，并且由平台严控 UI 模板防驾驶员分心！**

> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `car_projection_matrix`。

### 第 2 课 `【零基础必修】` 必分清：手机投屏互联 vs 原生车机操作系统

- **手机投屏（Projection）**：`Android Auto`、`Apple CarPlay`、`百度 CarLife+`、`华为 HiCar`——核心 App 跑在用户**手机**里，拔掉手机/断开蓝牙车机上就没有你的数据；
- **原生车机系统（Embedded OS）**：`Android Automotive OS (AAOS)`、原生鸿蒙车机座舱、车厂定制 Linux/QNX——App 直接装在**车机主板**里独立运行。

<details>
<summary>自测：做导航或音乐 App 的团队，同时要支持 Android Auto 和原生车机 AAOS，通常要完全重写两套 UI 吗？</summary>
不需要全部重写！使用 Google 推荐的 **Android for Cars App Library** 模板体系，可以在 Android Auto 和 AAOS 之间复用大量界面与业务逻辑代码。
</details>

### 第 3 课 `【核心必学】` 车载互联底层架构：手机端 + 车机端 + 传输通道

一次完整的投屏连接至少包含 5 条逻辑通道：
1. **视频显示流**（手机编码画面 → 车机解码渲染，低延迟要求极高！）；
2. **音频流**（导航播报、媒体音乐、通话语音独立通道 + 音量混音）；
3. **输入控制流**（车机触控坐标、物理旋钮旋转/按压、方向盘切歌/语音键 → 回传手机）；
4. **传感器/车辆状态流**（GPS、日夜灯光模式、车速/档位 `P/D` 状态 → 通知手机切深色模式或锁键盘！）；
5. **会话心跳与重连通道**（USB 拔插抖动 / 蓝牙 Wi-Fi 切换不断裂）。

### 第 4 课 `【零基础必修】` 驾驶防分心 UX 黄金法则（为什么只给你“死板模板”？）

开车时视线离开路面超过 **2 秒** 事故风险就会飙升！因此车载 UI 必须遵守：
- **大字号、高对比度、日夜自动切换**（过隧道自动切深色不刺眼）；
- **单屏信息极简**：列表项数量受限（通常 6 条左右或按限速动态收起）、菜单层级尽量 ≤ 3–4 层；
- **行车禁用自由打字键盘与视频娱乐**：优先用 **语音指令** 与大按钮预设；
- **兼顾触控与旋钮（Rotary）焦点**：很多豪华车靠扶手旋钮操作，按钮必须有清晰焦点高亮框。

## 阶段二：Google Android Auto 开发通关（第 5–8 课）

### 第 5 课 `【核心必学】` Android Auto 支持哪些品类与架构选择

官方 [Android for Cars](https://developer.android.com/training/cars) 主要围绕这几类受控服务：
- **媒体音频（Media）**：音乐、播客、有声书（依托 `MediaBrowserService` / `MediaSession` / Media3，甚至无需自己画 UI！）；
- **导航、停车、充电（POI / Navigation）**：基于 `CarAppService` + 模板库构建；
- **即时通讯（Messaging）**：注重语音播报与快捷语音回复；
- **IoT / 天气等官方新增合规品类**（以 Google 最新开放政策为准）。

### 第 6 课 `【核心必学】` `CarAppService` + `Session` + `Screen` + 模板体系

Android Auto **模板化开发**的核心骨架（Kotlin/Java 概念）：
```kotlin
// 概念骨架：具体依赖版本与 API 以 developer.android.com 最新文档为准
class MyCarAppService : CarAppService() {
    override fun createHostValidator(): HostValidator =
        HostValidator.ALLOW_ALL_HOSTS_DEBUG // 正式上线必须换成白名单校验！

    override fun onCreateSession(): Session = object : Session() {
        override fun onCreateScreen(intent: Intent): Screen = HomeScreen(carContext)
    }
}
```
常用官方模板：`ListTemplate`（列表）、`GridTemplate`（宫格）、`MessageTemplate`（提示确认）、`PaneTemplate`（详情卡片）、`NavigationTemplate`（导航叠加地图 Surface）。

> ⚠️ **安全红线**：`ALLOW_ALL_HOSTS_DEBUG` **只允许在调试构建使用**！上线正式包必须使用官方安全的 Host 白名单校验（`HostValidator`），否则可能被恶意宿主伪装连接！

### 第 7 课 `【核心必学】` 不用买车！用 DHU（Desktop Head Unit）桌面仿真器联调

按 [官方测试指南](https://developer.android.com/training/cars/testing) 在电脑上跑通闭环：
1. 在 Android Studio SDK Manager 下载安装 **`Android Auto Desktop Head Unit Emulator`**；
2. 手机开启开发者模式并安装你的调试 App，USB 连电脑；
3. 执行端口转发：`adb forward tcp:5277 tcp:5277`；
4. 启动 `desktop-head-unit`，就能在电脑上模拟 **触控屏、旋钮、白天/黑夜切换、行车限速状态**！

### 第 8 课 `【核心必学】` 车载清单 `automotive_app_desc.xml` 与上架审核避坑

- 在 `AndroidManifest.xml` 声明车载元数据、应用图标与最小支持级别；
- 常见拒审雷区：空列表无提示、点击按钮无即时反馈、行车状态违规开放复杂输入、音频抢占后不恢复、缺乏日夜模式对比度。

## 阶段三：Apple CarPlay 开发通关（第 9–12 课）

### 第 9 课 `【核心必学】` CarPlay 开发第一道门：申请官方 Entitlement 授权

不同于普通 iOS App，**CarPlay 强制要求向 Apple 官方提交授权申请（Entitlement）**（入口：[developer.apple.com/carplay](https://developer.apple.com/carplay)）。
- 申请时需说明 App 所属官方允许品类（如音频、导航、EV 充电、停车、通信、快餐等）；
- 审批通过后，必须在 Xcode 项目 Signing & Capabilities 及 Provisioning Profile 中正确勾选对应 CarPlay Entitlement——**没获批前只能在 Xcode Simulator 测试，真机上绝不会出现图标！**

### 第 10 课 `【核心必学】` CarPlay Framework 核心对象与模板编程

按 [CarPlay Framework 文档](https://developer.apple.com/documentation/carplay)（Swift）：
- **`CPTemplateApplicationSceneDelegate`**：管理 CarPlay 场景连接（`didConnect`）与断开（`didDisconnect`）；
- **`CPInterfaceController`**：负责 `setRootTemplate` / `pushTemplate` / `popTemplate` 管理页面栈（控制栈深防驾驶迷路！）；
- 常用模板：`CPListTemplate`、`CPGridTemplate`、`CPTabBarTemplate`、`CPNowPlayingTemplate`、`CPMapTemplate`、`CPAlertTemplate`。

<details>
<summary>自测：iOS 开发者还没拿到 Apple CarPlay 真机 Entitlement 授权，能先开始写代码和测试吗？</summary>
可以！在 macOS + Xcode 中，可先用内置的 **CarPlay Simulator**（`I/O → External Displays → CarPlay`）开发和测试界面与交互，但要发布到真实车辆和 App Store 必须获批对应 Entitlement。
</details>

### 第 11 课 `【核心必学】` Xcode CarPlay 模拟器调试与双屏生命周期坑

- **常见崩溃/体验坑**：手机锁屏、来电打断、用户直接把手机屏幕切到桌面、拔掉数据线重插——必须保证 **手机 App 退后台时 CarPlay 仍能稳定保持音频/导航状态**，且断开时及时释放视频/地图 Surface 防内存泄漏！

### 第 12 课 `【进阶精通】` 音频 Session 与 Siri 语音协同

在 iOS 里用 `AVAudioSession` 正确配置 `.playback` 类别与中断通知（`interruptionNotification`）：当导航播报或电话切入时，媒体自动压低音量（Ducking）或暂停，结束后平滑恢复。

## 阶段四：国内两大生态：百度 CarLife+ 与华为 HiCar（第 13–16 课）

### 第 13 课 `【核心必学】` 百度 CarLife+ 生态定位与官方合作接入流程

- **为什么国内项目常遇到 CarLife+**：它曾广泛覆盖大量国内合资与自主存量车机，同时支持 Android 与 iOS 手机互联（官方入口参考 [百度开发者中心](https://developer.baidu.com/) 及车机合作平台）。
- **接入现实认知**：CarLife+ 完整前装 SDK、车机端移植和认证测试属于**企业级 B2B 合作准入**（多面向车厂 OEM、Tier-1 供应商及合作内容方），与开源随意 `npm install` 不同。开发者重点需掌握：**音频焦点、横竖屏适配、H.264/硬编解码延迟意识、USB 协议兼容与异常重连**。

### 第 14 课 `【核心必学】` 华为 HiCar 生态全景：分布式无感互联

华为 HiCar（见 [华为开发者文档中心](https://developer.huawei.com/consumer/en/doc/)）不只是投屏，更强调 **分布式硬件池化**——上车靠近自动无感连接，手机直接借用车机的大屏、高保真音响、定向麦克风和车载外置 GPS 天线。

### 第 15 课 `【核心必学】` 华为 HiCar 接入思路、卡片与应用适配要点

- 按官方文档确认是 **应用生态接入**（音乐/有声/导航/快应用或 HarmonyOS 服务卡片适配）还是 **车机/硬件端合作接入**；
- 关注：HiCar 横竖宽屏自适应、浅深色主题跟随车机、驾驶模式安全提示、声音焦点与语音助手联动。

### 第 16 课 `【核心必学】` 同时适配四大平台：怎么设计“一套核心 + 四层薄壳”？

做产品时千万不要写 4 份完全独立的业务逻辑！推荐分层架构：
```text
[ 共享核心层 ]  登录鉴权 · 业务数据 · 播放器/导航引擎 · 状态机 · 埋点
       ↓
[ 统一车载抽象接口 ]  CarUiState / AudioFocusController / ConnectionMonitor
       ↓
[ 平台薄适配层 ]  Android Auto  |  CarPlay  |  CarLife+  |  HiCar
```

## 阶段五：车载通用工程攻坚、测试与安全合规（第 17–22 课）

### 第 17 课 `【核心必学】` 音频焦点（Audio Focus）四大状态机

车里同时有 **广播 / 音乐 / 导航提示 / 电话 / 语音助手** 抢喇叭！必须处理好：
- `GAIN`（永久获得 → 正常播）；
- `LOSS`（永久失去 → 停止并释放）；
- `LOSS_TRANSIENT`（临时打断如来电 → 暂停，完事恢复）；
- `LOSS_TRANSIENT_CAN_DUCK`（临时闪避如导航播报 → 音量降到 20% 继续播！）。

### 第 18 课 `【核心必学】` USB / 无线连接稳定性与断线重连防死锁

- **真实车机恶劣环境**：点火瞬间供电电压跌落导致 USB 重启、地下车库手机信号秒断、蓝牙和 Wi-Fi 频段干扰、车机熄火休眠再唤醒；
- **工程对策**：状态机带 **指数退避重连 + 超时兜底 + 幂等初始化**，避免连不上就卡死黑屏或疯狂弹窗。

### 第 19 课 `【核心必学】` 车机千奇百怪的分辨率、圆角与异形屏适配

从 `800×480` 老款横屏、超宽带鱼屏 `1920×720` 到特斯拉式竖屏，加上车机边框物理裁切区（Safe Area），一切自定义地图 Surface 都必须动态读取宿主上报的 **可见安全区域（Visible Area / Stable Area）**，绝不能把转弯箭头画在被物理边框挡住的角落！

### 第 20 课 `【进阶精通】` 实车路测与台架测试规范（安全第一！）

- **实验室台架优先**：绝大多数协议/断开/性能/音频压力测试在桌面台架完成；
- **严禁程序员自己一边开车一边看 Log / 抓包 / 点调试按钮！** 实车测试必须配 **专职驾驶员 + 副驾测试工程师**，严格遵守交通法规。

### 第 21 课 `【核心必学】` 隐私合规与汽车数据安全底线

- 车内定位轨迹、蓝牙通讯录、麦克风录音、车辆状态均属**高度敏感个人/汽车数据**；
- 遵循 **最小必要授权 + 明确告知同意 + 脱敏日志（严禁明文打印用户手机号/精确家庭住址/Token！）**，并遵守所在国家/地区数据安全与汽车数据管理法规。

### 第 22 课 `【求职考证】` 车载互联工程师技能树与求职路线

1. 先扎牢 **Android（Kotlin + Media3 + Binder/IPC）** 或 **iOS（Swift + AVAudioSession）** 本科/基础功底；
2. 跑通 **DHU（Android Auto）或 Xcode CarPlay Simulator**，做 1 个能展示的“音频/POI 列表 + 音频焦点切换 + 日夜模式”Demo 作品集；
3. 进阶了解 **音视频编解码（H.264/H.265/AAC）、Socket/TCP/USB AOAP、Wi-Fi Direct/蓝牙协议与车机 Linux/QNX/AAOS**，即可切入车厂座舱、Tier-1 供应商或头部音频/导航公司！

## 附录

### 附录 A 四大车载互联核心维度对照表

| 维度 | Android Auto | Apple CarPlay | 百度 CarLife+ | 华为 HiCar |
| :--- | :--- | :--- | :--- | :--- |
| 本质 | 手机投屏 | 手机投屏 | 手机投屏 | 分布式互联 |
| 主要开发生态 | Android / Car App Library | iOS / CarPlay Framework | 合作 SDK | HarmonyOS / HiCar |
| 桌面仿真测试 | DHU | Xcode CarPlay Simulator | 官方合作联调工具 | 官方开发/测试工具 |
| 上架/准入 | Google Play 车载审核 | Apple Entitlement 授权 | B2B 合作项目准入 | 华为开发者认证准入 |

### 附录 B 车载互联常见高频排错速查

| 故障现象 | 常见根因 | 优先排查 |
| :--- | :--- | :--- |
| 真机连车机看不到自己 App 图标 | 未获批正式授权 / 清单元数据缺失 | 核对 CarPlay Entitlement / Android Manifest 声明 |
| 导航播报时音乐不降音 | 音频焦点类型或 Ducking 未正确响应 | 检查 `AudioFocus` / `AVAudioSession` 回调 |
| 过隧道屏幕白花花刺眼 | 未跟随宿主深浅色状态切换 | 监听车机日夜主题配置并重绘 Surface |
| 拔插数据线后界面卡死或黑屏 | Session/Surface 未在断开时清理 | 完善连接断开状态机与重连幂等逻辑 |
| 边角文字被车机黑边裁切 | 未按可见安全区绘制 | 动态读取 `visibleArea` / `safeAreaInsets` |

### 附录 C：可运行阶梯实验与验收指南（含失败路径）

> **行车安全红线置顶：驾驶时严禁播放视频、复杂交互、小字号长文本操作；一切 UI 必须遵循车规分心限制（如 Android for Cars App Library 模板、驾驶态锁定）。驻车才可做复杂操作。** 安全优先于功能与 KPI。

#### C1 诚实证据边界声明

- 本附录的**焦点状态机** Python 标准库模拟**本机实跑**；平台对比表为科普整理。
- **本机没有车机头单元 / Android Auto / CarPlay / CarLife / HiCar 真机、没有 USB/无线投屏连接**：未做任何真车测试，**不伪造分辨率/帧率/延迟测试数字**；各平台的屏幕规格/审核政策**以官方最新文档为准**（本课 `进阶`）。**零原始 LaTeX**。
- 合规：**严禁绕过官方审核私自投屏、刷机解锁、破解车机**；只可按平台官方流程上架。

#### C2 阶梯实验（4 个递进：平台矩阵 → 焦点状态机 → 断连/音频 → 合规）

**实验 1：四大互联平台对比矩阵（Android Auto / CarPlay / CarLife / HiCar）**

| 维度 | Android Auto | CarPlay | CarLife | HiCar |
|---|---|---|---|---|
| 连接方式 | USB / 无线 Wi-Fi | USB / 无线 Wi-Fi（MFi） | USB / Wi-Fi（百度） | USB / 无线（华为） |
| 显示/帧率 | 车机屏，典型 800×480–1920×1080 级 / 30–60fps（随车机，以官方为准） | 同左类 | 同左类 | 同左类 |
| 音频通道 | 媒体/导航/电话/语音助理 独立 | 同左 | 同左 | 同左 |
| 审核门槛 | Google Play 审核 + 车厂认证 + App 类别限制（仅导航/媒体/通信等） | Apple 审核 + MFi / CarPlay entitlement | 百度合作 + 车厂适配 | 华为生态/开发者认证 |
| 开发入口 | Car App Library（模板，不能自绘整屏） | CarPlay 框架 | CarLife SDK | HiCar SDK |
> **注**：此表为学习速记（未经真机测量）；分辨率/帧率/审核细节以平台官方最新文档为准。

**实验 2：触控/旋钮/语音焦点切换状态机（驾驶态 vs 驻车态被拒失败路径）**

```python
# car_focus_lab.py — 只用标准库
ALLOWED_DRIVING={'VOICE','KNOB'}   # 驾驶态只允许语音和物理旋钮（简单操作）
class FocusMachine:
    def __init__(self): self.mode='DRIVING'; self.focus='VOICE'
    def set_mode(self,m): self.mode=m; print('模式 ->',m)
    def request(self,to):
        if self.mode=='DRIVING' and to not in ALLOWED_DRIVING:
            print(' DENIED: 驾驶态禁止焦点切到',to,'(分心限制，驻车后再来)'); return False
        self.focus=to; print(' OK: 焦点 ->',to,' (',self.mode,')'); return True
f=FocusMachine(); f.request('TOUCH'); f.request('KNOB'); f.request('VOICE')
f.set_mode('PARKED'); f.request('TOUCH')
```
**预期输出**：驾驶态 `DENIED: 驾驶态禁止焦点切到 TOUCH (分心限制，驻车后再来)`；`OK: 焦点 -> KNOB`；`OK: 焦点 -> VOICE`；`模式 -> PARKED` → `OK: 焦点 -> TOUCH`。
**失败路径**：驾驶态仍让用户点小按钮打字/播视频→分心（必须按 `DRIVING` 拒绝、回退语音）；同时多个 focus owner（语音播报中触屏）→ 先清语音/听语音优先；状态机只三态：`DRIVING→VOICE|KNOB`、`PARKED→TOUCH|KNOB|VOICE`；**驻车信号以车速/档位为准，别让 App 自说自话**。

**实验 3：USB/无线连接断连与音频焦点抢占排查表**

| 症状 | 根因 | 排查方法 | 正确修复 |
|---|---|---|---|
| 插上 USB 不识别/反复重连 | 数据线只充电、USB 权限没弹、协议版本 | logcat 看 `USB_DEVICE_ATTACHED`；换线 | 用数据线、开 USB 调试/主机模式、重插/重启车机 |
| 无线连一半断开 | Wi-Fi 5GHz 信道、蓝牙发现、省电 | 看手机 Wi-Fi/蓝牙日志;近场 | 双方 5GHz 同一信道、关省电、重配对 |
| 导航播报把音乐全压没/太小声 | 音频焦点 Ducking 策略 | 看 AudioManager/AudioSession 焦点回调 | 正常应 **Ducking**（压低背景）不是暂停；设 `AUDIOFOCUS_LOSS_TRANSIENT_CAN_DUCK` |
| 来电时导航还吵 | 没申请/没响应焦点 | 看 `onAudioFocusChange` | 电话=**Pause**（暂停导航/媒体），结束恢复 `AUDIOFOCUS_GAIN` |
| 导航无声音 | 音频通道没设/静音 | 查 stream 类型：语音/导航专用通道 | 用导航音频通道，别用媒体通道 |
| 断连后没降级 | 状态机没处理 | 看连接状态回调 | 自动切手机屏/提示重连，不能卡死 |

**实验 4：上架合规红线（逐条，以官方最新审核政策为准）**
1. **严禁绕过官方审核私自投屏/刷机解锁**（不合规车机签名/越狱插件一律不碰）。2. 只用官方 App 模板（Android for Cars App Library / CarPlay 框架等），别自绘全屏、别塞视频/游戏。3. 必须 **驾驶态锁定**：驾驶中禁触屏复杂互动（打字/长列表/视频），只语音/旋钮简单。4. 审核：隐私政策、权限最小化、不收集行驶轨迹未授权。5. 上架前先过官方审核 + 车厂认证；安全测试。6. 发现违规功能立即下线。

#### C3 常见翻车排查表

| 症状 | 根因 | 排查方法 | 正确修复 |
|---|---|---|---|
| 驾驶中让用户打字 | 没做驾驶态锁定 | 状态机看 DRIVING 的 deny | 只 VOICE/KNOB；复杂驻车才可 |
| 多个控件抢焦点 | 焦点状态机空 | 打日志 focus owner | 单 owner，语音优先，状态机流转 |
| 导航播报时音乐停/炸 | Ducking 没设 | 看 onAudioFocusChange | AUDIOFOCUS_LOSS_TRANSIENT_CAN_DUCK |
| 来电导航还在播 | 没 Pause | 看 audio focus | 电话 pause + 恢复 |
| USB断连 | 只充电线/权限没弹 | logcat USB_DEVICE_ATTACHED | 数据线+授权+重插 |
| 审核被拒 | 自绘/违规/绕审核 | 对照官方模板 | 官方模板+驾驶态+合规隐私 |

#### C4 验收自测题（4 题，先答再看）

<details>
<summary>1. 四平台比较该看哪四维？审核上最大红线？</summary>
连接方式（USB/无线）/显示分辨率帧率/音频通道/审核门槛（Android Auto=Google Play+车厂；CarPlay=Apple MFi entitlement；CarLife=百度合作；HiCar=华为生态）。红线：严禁绕官方审核私自投屏/刷机解锁。
</details>

<details>
<summary>2. 驾驶态焦点状态机哪些允许？驻车呢？</summary>
驾驶态只 `VOICE`/`KNOB`（简单），`TOUCH`→DENIED（分心）；驻车→TOUCH/KNOB/VOICE 都可；状态机：DRIVING→VOICE|KNOB，PARKED→ALL。驻车信号得看车速/档位不是app自说。
</details>

<details>
<summary>3. Ducking 和 Pause 什么时候用？</summary>
导航播报=短暂闪避：背景音乐杜压倒（AUDIOFOCUS_LOSS_TRANSIENT_CAN_DUCK）；来电=暂停（AUDIOFOCUS_LOSS_TRANSIENT，结束后恢复）。失焦后要恢复原音量；导航用导航专通道。
</details>

<details>
<summary>4. USB/无线断连排查三步？</summary>
看 logcat `USB_DEVICE_ATTACHED`/Wi-Fi蓝牙日志 → 查数据线/权限/USB模式 → 换线重插/重配对/5GHz同信道/关省电。修：状态机断连降级提示重连，别卡死。
</details>


## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 车载投屏开发第 1 铁律：**严格遵守行车安全模板限制（防分心：限列表项数、限键盘输入、禁视频播放！）**，否则 Android Auto / CarPlay / HiCar 认证直接打回！
2. 中控横竖屏/方屏/带鱼屏分辨率千奇百怪，加上**车机触控手套/白天强光/隧道黑夜自动切换**，UI 字体点击热区务必大于手机标准！
3. 音频焦点（Audio Focus）要与车机原生导航/倒车雷达/电话完美抢占与鸭子压低（Ducking），实测一定要上真实车机而非只靠手机模拟器。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：真机投屏在车机上黑屏无响应、违反驾驶分心规范（行车中弹大段文字/视频/软键盘）审核直接打回、音频焦点抢死车机导航声音。救火顺序：① 对照四大平台官方模板规范核查驾驶受限项；② 用 `AudioFocus` 区分 `TRANSIENT_MAY_DUCK` 降音而非硬停；③ 必用真实车机或官方 DHU/CarPlay Simulator 实测。

### 三、随身工具箱与老手组合口诀
- Desktop Head Unit (DHU)（Android Auto 官方桌面车机模拟器）
- Xcode CarPlay Simulator（苹果 CarPlay 官方测试仿真）
- adb logcat + 蓝牙 HCI Snoop（抓真车断连与音频路由问题）

> **组合用法口诀**：严守行车安全合规红线（零自定义危险交互）→ 优先使用官方标准模版库而非自绘 → 联调必测“来电/导航播报/切后台/插拔线”四大断连场景。

### 四、「一招验真」带徒弟自检
- **通关动作**：列出你的投屏方案在“车辆行驶中”必须禁止的 3 项操作，并跑通官方模拟器一次导航播报压低音乐音量的音频焦点切换。
