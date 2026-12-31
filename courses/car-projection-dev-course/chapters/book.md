# 车载互联投屏开发：Android Auto / CarPlay / CarLife+ / HiCar（36 课 + 3 附录）


> **安全与合规铁律**：不得逆向破解车机私有协议、伪造或绕过 MFi/平台授权，不得绕过行驶中视频播放或交互限制，不得入侵实车 CAN 总线。授权品类、MFi 要求、SDK、API 等级与审核政策以各平台官方最新文档为准。所有实车调试都应由专职副驾操作，驾驶员不得看日志、点录屏或改代码。先修 Android 基础可读 [《Android Framework》](../android-framework-course/android_framework_course.html)，iOS 基础读 [《Apple 开发》](../apple-dev-course/apple_dev_course.html)，无线链路读 [《蓝牙与 Wi-Fi》](../bluetooth-wifi-wireless-course/蓝牙BLE与WiFi无线互联开发实战_含Android专题教程.html)，原生座舱对照 [《AAOS》](../android-automotive-aaos-course/Android_Automotive_OS_AAOS车载座舱系统开发实战教程.html)，商店提交再接 [《App 与 PC 上架》](../app-pc-store-publishing-course/App与PC软件上架发布全流程实战_GooglePlay_AppStore_华米OV_Win_macOS教程.html)。

## 阶段一：零基础破冰——车载投屏真相、防分心法规与底层链路（第 1–6 课）

### 第 1 课 `【零基础必修】` 车载投屏真相：为什么不能直接把手机屏幕镜像给车机

- 手机录屏镜像看起来实现简单：采集屏幕、编码、推流、车机解码，再把触摸坐标反向传回手机。 但放到真实驾驶场景，这条链路同时违反安全、生态和交互约束。 车机 Host 不允许普通应用接管整块前舱屏幕，投影平台只把经过审核的模板、列表、地图区域、媒体控件和有限通知组合成“车载界面”。 开发者提交的是意图与内容，不是任意像素。

| 维度 | 手机整屏镜像 | 官方车载投影 |
| :--- | :--- | :--- |
| 交互 | 任意按钮、弹窗、键盘和短视频 | 受 `Flow Limits` 约束的模板、分页、固定快捷操作 |
| 驾驶状态 | 应用难以可靠获知车辆是否行驶 | Host 可要求 `ParkedOnly` 或禁用高风险动作 |
| 显示 | 分辨率、比例、圆角完全由手机决定 | Host 决定安全区、明暗模式、字体与控件尺寸 |
| 数据 | 录屏可能包含通知、密码、验证码 | 只声明必要的导航、媒体、消息与位置数据 |
| 认证 | 私有协议风险高，容易破坏车机签名链 | 使用平台授权、公开 API、MFi/合作准入与审核 |

- “只做内部样品，不用过审”也不是理由。 行驶中展示视频、长文本、自由输入或复杂动画，会把驾驶员的视觉、认知和操作负荷叠加到危险水平。 无论海外还是国内，产品都应先证明信息能在极短瞥视内理解，再讨论连接和编码。
- 正确的车载应用先问：当前是否在行驶、用户此刻最需要哪一条信息、哪些操作必须驻车完成、语音或方向盘按键如何替代触控。

- 底层连接必须服从生态协议。 Android Auto 的有线/无线方案、CarPlay 的 MFi 与授权类别、HiCar/CarLife/ICCOA 的合作接口并不相同；它们可能组合使用 Bluetooth、Wi-Fi P2P、USB、RTSP/RTP 或平台私有通道，但外层交互始终由 Host 模板控制。
- 我们不能把手机屏幕投屏代码直接复用在所有车机上，也不应探测车机内部总线或抓取未授权协议。

学习本课后的判断标准是：如果一个需求要求“行车时全屏播放视频”“任意绘制按钮绕开模板”“读取车机 CAN 信号解锁限制”，答案应是拒绝，并改为驻车模式、合规导航卡片、音频播放或与 OEM 合法集成。后续所有章节都在这条红线内展开。
### 第 2 课 `【零基础必修】` 手机投屏互联、原生车机 OS 与 MirrorLink 的区别
**一句话：“车载应用”至少有三类技术路线。**

- 手机投屏互联（Projection）让手机负责主要计算，车机提供屏幕、扬声器、麦克风、按键与车辆状态，通过模板 Host 展示；原生车机 OS 则把应用直接运行在座舱系统上，例如 Android Automotive OS；早期 `MirrorLink` 尝试用标准化手机—车机互联，但生态、设备和平台支持已经变化，现代项目不能把它当作默认可用方案。

| 路线 | 计算与账号 | 典型代表 | 开发重点 |
| :--- | :--- | :--- | :--- |
| 手机投屏互联 | 手机运行 App，车机 Host 渲染模板 | Android Auto、CarPlay、HiCar、CarLife+ | 模板、驾驶状态、连接恢复、车机能力协商 |
| 原生车机 OS | 应用运行在车机，车辆服务由系统管理 | Android Automotive OS、鸿蒙座舱等 | 系统权限、车辆属性、生命周期、座舱 HMI |
| 专用/历史互联 | 依赖特定协议与设备认证 | `MirrorLink`、部分厂商私有互联 | 兼容存量设备；先确认官方支持，禁止逆向 |

- 手机投屏的优势是用户把常用账号和服务带上车，地图、音乐、消息与充电数据无需重新安装到车机；劣势是手机性能、发热、电量、无线干扰和连接状态都会影响体验。 原生车机应用稳定地使用车辆资源，却需要车企分发、系统适配和更长开发周期。 两者不是替代关系，很多产品采用“手机投屏覆盖存量车、原生座舱覆盖新车型”的双栈策略。

判断项目路线时，先列清目标车型、主机平台、目标市场、账号体系、是否接入车辆信号、是否需要在线更新与服务端能力。如果只在某些车型交付，OEM/Tier1 的授权和认证排期与代码工作量同样重要；如果面向公开商店，则要确认应用品类、模板能力、审核要求和手机端系统版本。

- `MirrorLink` 的教训是：标准存在并不等于生态可用。 设备支持、认证、兼容性、安全更新和维护周期都会影响真实交付。 今天的新项目应以目标平台最新官方文档确认是否仍可接入，不应从论坛下载私有协议实现、模拟证书或破解 Host。
- 对照学习时，把路线选择、责任边界、更新机制和驾驶安全写进架构决策记录，比比较某个 Demo 是否能点亮屏幕更重要。
### 第 3 课 `【零基础必修】` 五大生态全景：Android Auto、CarPlay、HiCar、CarLife+、Carlink 与 Flyme Link
**一句话：五大生态全景：Android Auto、CarPlay、HiCar。**

- 车载生态不是一张“SDK 列表”，而是手机厂商、车厂、授权组织与系统 Host 的合作网络。
- `Android Auto` 使用 Android 手机与 Google 认证/模板库，`Apple CarPlay` 依赖 Apple 的类别授权、CarPlay Framework 与相关 MFi 体系，`HiCar` 围绕华为设备与车企合作，`CarLife+` 由百度生态提供，`ICCOA` `Carlink` 与 `Flyme Link` 则体现国内手机厂商与多家车厂的跨品牌互认趋势。

| 生态 | 典型手机/车机 | 公共开发入口 | 准入特点 |
| :--- | :--- | :--- | :--- |
| Android Auto | Android 手机 + 认证主机 | Android for Cars App Library、DHU | 模板品类、商店政策、兼容 API 等级 |
| Apple CarPlay | iPhone + 认证主机 | CarPlay Framework、Xcode 模拟器 | 类别 `Entitlement`、Apple 审核与 MFi 规则 |
| HiCar | 华为设备 + 合作车型 | HiCarKit/HiCar SDK 与合作文档 | 商务合作、车型适配、能力以官方为准 |
| CarLife+ | 多品牌手机 + 合作主机 | 百度官方合作 SDK | 合作准入、双端集成、车型兼容 |
| ICCOA Carlink / Flyme Link | 国内手机与联盟车厂 | 联盟/厂商合作文档 | 生态授权、白名单、车型能力协商 |

- 选择生态先看市场与用户设备，而不是只看技术喜好。 出海产品若主要服务 Android 与 iPhone 用户，应优先验证 Android Auto 和 CarPlay 的品类规则；国内车型项目则要与 OEM/Tier1 确认预装、白名单、签名和认证计划。
- 一个产品可以支持多生态，但必须有统一业务核心与独立薄壳，不能假设各平台的按钮、列表、刷新、音频与地图接口相同。

- 对 HiCar、CarLife+、Carlink、Flyme Link 等合作生态，公开资料常常分开发者文档、车企文档与商务合同三部分。 没有正式授权时，可以学习概念、做界面原型与业务抽象，但不能从未知 APK 提取协议、伪造设备身份、修改签名或接入实车 CAN 来“先跑通”。
- 真正的接入从联系官方、确认支持车型、获取 SDK/证书和能力清单开始。

本课的输出物是一张生态决策表：目标市场、目标手机占比、车厂/车型、应用品类、可公开申请还是需商务合作、预计认证周期、降级方案与数据边界。对每个平台都写出来源链接和查询日期。平台变化很快，课程中的对象名是学习坐标，最终能否发布由目标时点官方规则决定。
### 第 4 课 `【零基础必修】` 驾驶防分心 UX：NHTSA、ISO、Driver Distraction 与 ParkedOnly
**一句话：驾驶防分心 UX。**

- 驾驶分心分为视觉、认知和手动操作三类：长时间看屏、思考复杂内容、触控深层菜单都会增加风险。 `NHTSA` 提供美国道路安全与驾驶分心指导，`ISO` 相关人机工程标准提供国际参考，但具体车型和平台还有自己的 `Driver Distraction` 规范。
- 开发者的目标不是“通过最低检查”，而是让常见任务在停车时易用、在行驶中极简且可预测。

| 设计因素 | 高风险做法 | 推荐做法 |
| :--- | :--- | :--- |
| 瞥视时间 | 长段落、动画、连续滚动 | 一次只给一句主信息与一个下一步 |
| 操作步数 | 多层菜单、隐藏返回 | 将关键动作放在前两步，保持层级稳定 |
| 输入 | 行驶中弹出软键盘或自由文本 | 预置选项、语音、快捷回复；长输入驻车完成 |
| 视觉 | 自定义低对比小字、闪烁 | Host 标准模板、明显焦点、日夜模式随车机 |
| 视频/游戏 | 声称“乘客在看”但屏幕面向驾驶员 | 仅在官方定义的驻车或合规场景提供 |

- `ParkedOnly` 是平台提供的一类驻车交互能力，不是开发者用来“先展示视频再劝用户停车”的营销弹窗。 是否允许某项驻车功能、如何判断驻车、车机是否支持该模板，都要以官方 API 和 Host 行为为准；不能通过伪造车速、注入按键、root 或私有协议让 Host 误判。
- 若车辆在交互途中起步，应用应保存必要状态并切换到安全界面。

设计评审可以用“三问法”：一眼能否读到当前最重要的信息；不用阅读说明能否找到唯一的下一动作；驾驶中无法完成的输入是否自然延后到停车。大于约两秒的持续注视应被视为需要重新设计，而不是加粗字体了事。这个经验阈值不能替代正式标准或车厂 HMI 评审，但能帮助团队尽早发现明显问题。

后台通知同样属于驾驶体验。过频提醒、促销红点、无关弹窗和语音抢占会放大认知负荷。区分安全/交易必需提醒与营销消息，按车机模板合并，尊重用户静音与驾驶状态。任何指标都不能以增加驾驶中互动时长为成功。

- 评审时还要把异常状态纳入防分心设计。 网络断开、路线失败、充电站信息过期、语音识别不清楚时，界面应给出一句可理解的状态和一个安全动作，例如“稍后自动重试”“请停车后设置目的地”，不能在车机上弹长技术日志或连续错误对话框。
- 白天强光、夜间黑暗、戴手套、车辆颠簸都会降低可读性，因此高对比语义色、清晰主操作、稳定焦点和短句比视觉品牌更重要。 真正有效的 HMI 测试不是让用户完成所有功能，而是验证他们在不需要教育的情况下不会进入危险操作。
### 第 5 课 `【零基础必修】` 连接与流媒体全景：USB AOA、Bluetooth RFCOMM、Wi-Fi P2P 与配对
**一句话：车载互联通常先发现设备，再建立可信传输，最后协商模板、音视频和控制通道。**

- 有线 Android Auto 常通过 USB/AOA 或厂商模式进入；无线生态常用 `Bluetooth` 建发现与配对关系，再用 5GHz `Wi-Fi P2P` 等高速通道承载画面与控制。

- Apple 有线体系涉及 MFi 与 `iAP2`，无线 `Wireless CarPlay` 结合蓝牙发现与 Wi-Fi/AirPlay 传输。 具体组合随平台、车型与协议版本变化。

```text
发现与身份确认
  -> Bluetooth 广播/配对或 USB 枚举
  -> 能力、证书与会话协商
  -> Wi-Fi P2P / USB / 认证传输通道
  -> 控制、视频、音频、语音多路复用
  -> 保活、重连、降级与安全退出
```

- `Bluetooth` 适合低带宽的发现、配对与控制信令；经典 `RFCOMM` 可模拟串口，但不能假设它能承载低延迟视频。 Wi-Fi 提供更高吞吐，`Wi-Fi P2P` 可让手机与车机直接组网，5GHz 通常减少拥挤并提升带宽，但穿墙、信道、车机并发和手机省电策略仍会造成抖动。
- `pairing` 必须验证身份并保护密钥；重连要使用已授权关系，不应盲目自动接受新设备。

- 音视频通道把问题进一步拆开：`RTSP` 常描述会话与媒体控制，`RTP` 承载定时媒体包；视频可使用 H.264 或 `HEVC`，音频可用 `PCM`、AAC 或 `Opus`。 平台可能封装或替代这些标准，所以学习目标是理解“控制面与数据面分离、复用与时间戳、关键帧、抖动缓冲和音画同步”，而不是假定所有生态都暴露同一端口与报文格式。

| 故障现象 | 先查连接层 | 再查媒体层 | 最后查 Host/策略 |
| :--- | :--- | :--- | :--- |
| 能找到设备但连不上 | 蓝牙配对、USB 模式、Wi-Fi 信道 | 证书/能力协商 | 批量白名单与车型支持 |
| 连上后黑屏 | 通道是否建立 | 是否收到关键帧、解码器格式 | 模板与行驶状态是否允许 |
| 有画面无声音 | 音频通路路由 | 采样率、焦点、静音 | 车机音量域与通话抢占 |
| 反复断线 | 信号、USB 供电、Wi-Fi 省电 | 码率与缓冲溢出 | 热控降级或 Host 会话超时 |

调试必须使用官方工具、授权设备和脱敏日志。不得用蓝牙抓包/伪造证书去克隆他人的配对关系，也不得对实车 CAN 注入报文模拟行驶或驻车。下一阶段从 Android Auto 的公开模板开发开始，把链路知识映射到可测试的屏幕和生命周期。
### 第 6 课 `【零基础必修】` 互动实验室：生态选型与 Flow Limits 合规检查

架构决策最好在写第一行平台代码前完成。本课工具把两个常见误判变成可交互检查：一是只看“能不能投”，忽略市场、品类、授权与行车状态；二是只检查界面能显示，忽略步骤、列表规模、刷新、自由输入与视频限制。

<!-- WIDGET:car_projection_matrix -->

- 第一个标签是五大车载互联生态选型对比器。 选择目标市场与应用品类后，工具会按内置学习规则列出 Android Auto、CarPlay、HiCar、CarLife+ 与 ICCOA Carlink 的可用性、授权门槛和是否适合行车态。 它帮助你形成问题清单，不代替车企合同、Apple/Google 授权或官方品类文档。

- 第二个标签是行车模板与 `Flow Limits` 合规检查器。 输入界面步骤数、单列表项数、刷新间隔，再勾选自由输入、视频和车辆行驶状态，工具会提示可能触发 Android Auto `step limit`、`Refresh Limit`、NHTSA 防分心风险的地方，并给出分页、语音、驻车或减少层级的修复建议。
- 检查阈值是教学默认值，具体模板上限会随 API 与 Host 变化。

> 红线：工具不能成为绕过检测的手段。真实项目不得隐藏步骤、缩短用户阅读时间或改系统状态骗过 Host；检查器发现高风险时，应改信息架构和交互，而不是改输入值。

- 阶段一结束时，你应能解释：为什么官方投影不是整屏镜像；Projection、AAOS 与 MirrorLink 的边界；五大生态的授权差异；NHTSA/ISO 与 Host 模板如何约束驾驶界面；蓝牙、Wi-Fi、USB、RTSP/RTP 各自解决什么问题。
- 接下来进入 Android Auto，把原则变成可构建、可测试的屏幕。

- 每次使用工具后都保存一份决策记录：目标市场、用户手机设备、应用品类、授权来源、行驶中允许的动作、仅驻车动作、数据字段与降级方案。 若结果提示“视频行车态不可用”或“步骤过多”，记录修复后的用户路径而不是只改数字。
- 该记录在后续 Android Auto、CarPlay 与国产 SDK 接入时作为需求验收基线，任何平台声称“可以多显示一些”也必须回到 NHTSA/ISO 参考、平台规范和真实车机 Host；工具负责提醒，责任仍由工程与安全评审承担。
## 阶段二：入门——Google Android Auto 开发全通关（第 7–13 课）

### 第 7 课 `【核心必学】` Android Auto 支持品类、CarAppApiLevel 与 automotive_app_desc.xml

Android Auto 只允许符合官方类别的应用进入车机体验。常见方向包括导航、媒体、通信/消息、充电停车等模板类应用；每种方向的能力、商店分类、内容政策和可用模板不同。不能把普通短视频、游戏或任意社交信息流直接包装为“导航”，也不能通过隐藏入口绕开品类审核。

- `CarAppApiLevel` 表示应用使用的 Car App Library API 等级，`MinCarApiLevel` 则表达应用要求的最低 Host/Car App API 能力。 二者与 Android `minSdk`、Target SDK不是同一个概念。
- 提高 API 等级可能获得新模板，却会排除旧车机；降低等级则要自己做能力探测和降级。 兼容矩阵必须依据官方发布说明与目标车型实测，不应凭版本号猜测。

| 兼容项 | 决定什么 | 常见错误 |
| :--- | :--- | :--- |
| `CarAppApiLevel` | 代码使用的模板/能力等级 | 依赖新 API 却未检查 Host 支持 |
| `MinCarApiLevel` | 可安装/可运行的最低车机能力 | 盲目设高导致老车主机不可用 |
| Android `minSdk` | 手机系统版本范围 | 与车机 API 等级混为一谈 |
| 屏幕/硬件能力 | 分辨率、旋钮、触控、日夜模式 | 只在手机预览中测试 |
| 应用品类 | 商店和平台允许的体验 | 同包多品类声明不一致 |

发布清单通常需要在 `automotive_app_desc.xml` 中声明用途，并配合 Manifest、Intent Filter、CarAppService 与商店文案。下面只是模板类应用的结构示意，元素取值与当前位置应使用 Android Studio 模板及当前官方文档核对。

```xml
<?xml version="1.0" encoding="utf-8"?>
<automotiveApp>
    <uses name="template" />
</automotiveApp>
```

- 兼容策略建议维护三级矩阵：最低支持 `MinCarApiLevel`、当前测试等级、最高验证等级。 对不可用模板，先看官方是否已有替代模板；不要把高级界面“降级成 WebView”或整屏图片。 每新增一个平台 API，都补一条降级路径：旧 Host 使用简化列表，新 Host 才显示扩展地图或复杂控件。
- 最后在 Manifest 和 Play Console 中保证类别、权限、隐私与描述一致。
### 第 8 课 `【核心必学】` 核心骨架：CarAppService、HostValidator、Session、Screen 与 ScreenManager
#### 核心内容

**一句话：Android Auto 模板应用从 CarAppService 启动。**

- 系统或 Host 请求创建服务时会校验宿主身份，然后由 Service 创建 `Session`；Session 通过 `ScreenManager` 管理屏幕栈，每个 `Screen` 可读取 `CarContext` 并构建模板。

- 理解这条对象链，才能正确处理后台恢复、生命周期、导航深度和屏幕重建。

| 对象 | 职责 | 不该做什么 |
| :--- | :--- | :--- |
| `CarAppService` | 声明入口、校验 Host、创建 Session | 在 Service 里长期持有 Activity/View |
| `HostValidator` | 判断请求连接的 Host 是否可信 | 生产版本随意允许未知 Host |
| `Session` | 会话生命周期、共享上下文、屏幕栈 | 与具体某块屏幕耦合过重 |
| `CarContext` | 在车载屏幕中取得资源与服务 | 当成普通 Activity Context 滥用 |
| `Screen` | 构建并更新一个模板 | 自行绘制任意像素或弹系统键盘 |
#### 核查与边界

| `ScreenManager` | push/pop 屏幕，维护导航路径 | 用无限 push 形成超过限制的任务流 |

下面的 Kotlin 只表达调用关系，导入包、构造函数与 HostValidator 认证方式必须以目标 Car App Library 版本为准。

```kotlin
class DemoCarAppService : CarAppService() {
    override fun createHostValidator(): HostValidator =
        HostValidator.createDefaultHostValidator()

    override fun onCreateSession(): Session = DemoSession()
}

class DemoSession : Session() {
    override fun onCreateScreen(intent: Intent): Screen =
        HomeScreen(carContext)
}

class HomeScreen(carContext: CarContext) : Screen(carContext) {
    override fun onGetTemplate(): Template {
        val action = Action.Builder()
            .setTitle("打开路线")
            .setOnClickListener {
                screenManager.push(RouteScreen(carContext))
            }
            .build()
        return MessageTemplate.Builder("请选择下一步")
            .setHeaderAction(Action.BACK)
            .addAction(action)
            .build()
    }
}
```

- 调试时可暂时放宽 Host 以连接 DHU，但不能把测试后门带入生产；默认校验应只接受平台 Store 签名 Host。 `ScreenManager.push/pop` 要对应真实用户任务层级：从首页到详情再到确认，完成或返回后及时 pop，不保留重复屏幕。
- 重建 Screen 时从 Repository 重新取状态，不能依赖被系统回收的 ViewModel 内存。

生命周期还涉及 Activity 进入后台、手机锁屏、USB 拔出、通话抢占与车辆熄火。Service 收到会话结束应释放监听器、定位和音频资源；恢复时先显示可操作的安全页面，再异步加载数据。若失败无法恢复，使用标准模板提示用户重新连接，而不是弹出手机端 Activity 或发送大量通知。
### 第 9 课 `【核心必学】` 模板体系：List、Grid、Pane、Message 与导航/地点模板
**一句话：模板体系：List、Grid、Pane、Message 与导航/地点模板。**

- 模板是驾驶安全的 UI 合约。 Host 决定字体、触摸热区、输入和布局，应用只选择允许的模板与内容。
- 常用模板包括 `ListTemplate`、`GridTemplate`、`PaneTemplate`、`MessageTemplate`、`PlaceListMapTemplate` 与 `RoutePreviewNavigationTemplate`。

部分名称属于旧版或特定 API 等级，新项目必须先核对官方当前模板表、替代项与 `CarAppApiLevel`，不能直接复制旧教程。

| 模板 | 适用任务 | 设计要点 |
| :--- | :--- | :--- |
| `ListTemplate` | 有序选项、搜索结果、设置项 | 少量清晰行，每项最多一个主要动作 |
| `GridTemplate` | 图片/快捷入口 | 控制数量，文字简洁，避免营销 Banner |
| `PaneTemplate` | 一块主内容 + 次要信息 | 不堆叠多个可滚动区域 |
| `MessageTemplate` | 错误、确认、提示 | 一条核心信息，最多少量明确动作 |
| `PlaceListMapTemplate` | 附近地点与地图联动 | 地点按驾驶相关性排序，不显示无关广告 |
| `RoutePreviewNavigationTemplate` | 导航前路线/目的地确认 | 只在合规导航类别中使用，确认后进入导航会话 |

```kotlin
fun buildPlaces(carContext: CarContext, places: List<Place>): Template {
    val rows = places.take(6).map { place ->
        Row.Builder()
            .setTitle(place.name)
            .addText(place.shortDistance)
            .setOnClickListener { openPlace(carContext, place) }
            .build()
    }
    return PlaceListMapTemplate.Builder()
        .setTitle("附近充电站")
        .setHeaderAction(Action.BACK)
        .setItemList(ItemList.Builder().addAll(rows).build())
        .build()
}
```

模板不是越高级越好。导航前应让用户确认目的地的关键信息；充电场景先显示距离、兼容接口和可用状态；音乐只保留播放与队列必要信息；长说明放到停车后的手机页面或不可驾驶时操作的地方。截图评审时从“驾驶员安全带/手套/强光/颠簸”视角检查，而不是在大屏上展示最复杂页面。

- 模板数据更新也有代价。 每次 `invalidate()` 都会重建模板，频繁刷新会触发 Host 限制并造成焦点跳动。 状态变化仅在内容确实变化时触发，列表使用稳定 ID 或等价比较避免整表刷新。
- 若旧 `PlaceListMapTemplate` 在目标等级不可用，先查官方替代方案，再通过 `MinCarApiLevel` 与能力分支选择降级列表，不能自绘模仿绕过。
### 第 10 课 `【核心必学】` CarColor、CarIcon、CarHardwareManager 与 Flow Limits
**一句话：车载 UI 的颜色和图标必须服从系统主题。**

- `CarColor` 通常用资源或自定义颜色表示语义色，`CarIcon` 用受支持的资源图标表示动作；Host 可能调整颜色、尺寸和对比度，因此不要把品牌主视觉、细线图标或低对比灰色硬塞进模板。

- `CarHardwareManager` 用来了解平台允许公开的车辆/硬件能力，帮助决定是否支持旋钮、触控或其他交互，而不是读取任意 CAN 信号。

| 能力 | 正确用途 | 禁止/风险 |
| :--- | :--- | :--- |
| `CarColor` | 语义强调、背景/前景适配 | 写死浅色卡导致夜间眩光 |
| `CarIcon` | 系统可识别的操作图标 | 细线、复杂插画、无文字歧义图标 |
| `CarHardwareManager` | 查询官方暴露的硬件/输入能力 | 假设所有车机都有相同旋钮或屏幕 |
| `Flow Limits` | 限制任务深度、操作与刷新频率 | 拆成多个任务或伪装按钮绕开 |

- Android Auto 的 `step limit` 用来防止用户陷入过深层级，教学默认按最多 5 步建模；`Refresh Limit` 限制模板频繁刷新，教学用 5 秒作为保守检查阈值。 实际上限会随 Car App Library、模板与 Host 变化，必须以目标版本官方文档为准。
- 业务不限步骤时，应重构成“选择地点 → 确认 → 开始”三段，将高级筛选留在停车/语音入口，而不是拆成多个独立流程。

```kotlin
val accent = CarColor.createCustom(
    carContext.getColor(R.color.car_accent),
    carContext.getColor(R.color.car_accent_dark)
)
val icon = CarIcon.createWithResource(carContext, R.drawable.ic_car_route)

val maxRowsPerPage = 6
val data = repository.snapshot().take(maxRowsPerPage)
if (dataChanged(data)) invalidate()
```

资源要提供日夜两套语义色、合适的对比度、可缩放矢量图和内容描述。测试时在 DHU 切换 `night mode`，检查焦点、禁用态、图标和错误信息仍可辨识。不要把 `CarColor` 当品牌换肤工具，也不要通过透明控件隐藏不符合模板规则的操作。

`Flow Limits` 是安全契约：触发后 Host 可能阻断模板、限制后续操作或结束会话。记录触发原因（步骤、刷新时间、输入或视频），修复信息架构；不要改基准时钟、批量延迟刷新、把多页折成超长列表或在日志里回避统计。最终把每个页面用步骤计数、刷新频率与控件类型记入设计评审表。
### 第 11 课 `【核心必学】` 媒体与消息生态：MediaBrowserService、MessagingService 与 CarNotification
**一句话：媒体和消息有各自平台接入模型。**

- 传统 Android Auto 媒体通常依赖 `MediaBrowserService`、MediaSession 与通知/元数据，让车机发现播放队列并控制播放；模板类媒体体验使用 Car App Library 的媒体模板与 Host 标准控件。

- `MessagingService` 与消息模板/通知相关，具体可用能力受 API 等级和平台政策影响。 `CarNotification` 则代表车机上下文中的通知扩展与限制，不应简单等同于手机通知中心。

| 场景 | 手机侧核心 | 车机侧呈现 | 审核重点 |
| :--- | :--- | :--- | :--- |
| 音乐/播客 | MediaBrowserService、媒体会话、队列 | 标准播放控制、列表、正在播放 | 版权、焦点、驾驶中操作 |
| 导航播报 | 导航会话、语音音频通道 | 转向提示卡与 TTS | 不遮挡安全提示，准确同步 |
| 消息 | MessagingService/通知模型、会话数据 | 预置回复、语音或停车后处理 | 不展示长篇聊天，不自动发送 |
| 提醒 | CarNotification/通知渠道 | 简短卡片、可延迟操作 | 频率、营销限制、隐私 |

一条消息可以包含发送者、会话摘要和可选回复，但不应该把完整聊天记录、图片流或未读广告推到驾驶屏。驾驶中只提供高置信度的快捷回复或语音，并让用户二次确认发送；复杂回复提示停车后继续。通知去重按会话和事件，不要把同一条消息从手机通知、聊天 App、推送 SDK 重复投三次。

```xml
<!-- 仅表示媒体服务声明的结构位置，权限与类别必须以官方模板为准 -->
<service android:name=".media.DemoMediaBrowserService"
    android:exported="true">
    <intent-filter>
        <action android:name="android.media.browse.MediaBrowserService" />
    </intent-filter>
</service>
```

- 实现时把“业务状态、播放控制、车机展示”分层：Repository 保存队列与收藏，Controller 负责任务与错误，Car Screen/Service 只把状态翻译为当前模板。 媒体控制要遵守 `AudioFocus` 并处理电话、导航播报与用户暂停；消息发送要有幂等 ID，重连后不重复。
- 若平台已经弃用某类消息模板，应迁移到官方推荐的通知/语音或停车路径，不能用普通 Activity 覆盖。
### 第 12 课 `【核心必学】` 不用买车：DHU 桌面车机模拟器与 D-Pad、Rotary、日夜模式

- `DHU`（Desktop Head Unit）是 Android Auto 的官方桌面车机仿真器，用于在开发机观察模板渲染、模拟触控和按键输入，并配合手机/模拟器与 Car App Service 联调。 它不能替代真实车机、无线干扰、车辆状态、OEM 差异和认证，但能在迭代早期排除模板崩溃、导航栈错误与焦点问题。

```powershell
# 按 Android Studio/SDK 实际安装路径与当前官方测试指南核对
adb forward tcp:5277 tcp:5277
& "$env:ANDROID_HOME\extras\google\auto\desktop-head-unit.exe"
adb logcat | Select-String "CarApp|DHU|AndroidAuto"
```


DHU 测试至少覆盖键盘 `D-Pad`、触控、旋转控制器 `Rotary`（若目标车机支持）、返回/主页、日夜 `night mode`、来电打断、导航播报、手机锁屏与拔线。每一步记录起点屏幕、操作数、是否出现不可用控件、焦点是否丢失、返回后是否回到正确页面。不能只点最顺利路径。

- 模板的焦点顺序通常由 Host 决定，但应用应避免动态重排导致焦点跳走。 列表加载新数据时保留当前选中项；收到刷新后不要把用户正在读的第一个页面换掉。 `D-Pad` 环境不可依赖精确坐标，触控环境也不能只保留极小按钮。 测试日志使用构建号、Host 版本、手机系统、连接方式和屏幕配置，并对账号、位置和消息内容脱敏。

DHU 需要开发者模式和 Android Auto 测试配置；不要从第三方下载改包版“解锁模拟器”，不要伪造生产 Host 签名。若 DHU 成功但实车失败，下一步应记录车机固件、OEM 型号、USB/无线模式、模板 API 等级和 Host 日志，走官方/OEM 支持，而不是修改车辆系统。

- 为了让模拟器结果可复现，建立固定测试脚本：每一步从哪个模板开始、使用触控还是 `D-Pad`/`Rotary`、数据是离线缓存还是实时、是否发生来电或导航播报、预期焦点与返回位置。 每轮测试保存构建哈希、DHU 版本、手机系统、屏幕比例与通过结果。
- 只截“最终页面”不足以证明过程安全；应记录步骤计数、刷新触发、模板错误和恢复路径。

发现模板不兼容时，对同一 `CarAppApiLevel` 提供官方允许的简单降级，不通过减少内容字号、隐藏入口或自绘像素规避。

### 第 13 课 `【核心必学】` Google Play 车载审核、certification 与常见拒审点
**一句话：Google Play 车载审核、certification 与常见拒审点。**

- Android Auto 应用仍通过 Google Play 分发，但车机体验有额外品类、模板、驾驶安全与隐私要求。 `certification` 在车载语境里既可能指 Google/OEM 对主机与应用兼容性的批准，也可能是内部认证测试流程；不要把任何自建检查表称为 Google 官方证书。
- 发布前应对照 App quality、car app category、政策中心与当前 Console 要求。

| 审核关注 | 开发者证据 | 常见拒审 |
| :--- | :--- | :--- |
| 品类真实 | 功能视频、截图、商店描述 | 导航壳子藏视频或游戏 |
| 驾驶安全 | 模板选择、步骤/刷新限制、驻车分支 | 行车中自由输入、弹窗、广告 |
| 认证与签名 | Play App Signing、包名、Host 兼容 | 测试包、未知 Host 后门 |
| 数据隐私 | 位置/麦克风/通知用途，隐私政策 | 后台定位或麦克风无业务解释 |
| 稳定性 | DHU + 实车矩阵、崩溃/ANR 记录 | 只支持单一屏幕或一断线就死循环 |

```yaml
# 团队审核清单示例，不是 Play Console 导入格式
release:
  package_name: "com.example.driveassistant"
  car_api_level: "核对目标CarAppApiLevel与MinCarApiLevel"
  categories: ["navigation"]
driving_safety:
  step_limit_reviewed: true
  refresh_limit_reviewed: true
  parked_only_actions: ["长文本编辑", "路线高级筛选"]
  video_while_driving: false
test_matrix:
  dhu: "通过"
  physical_head_unit: "待实测"
  phone_call_interrupt: "待实测"
```

- 提审备注要说明如何进入车载入口、支持哪些模板、哪些功能仅停车、如何处理位置与账号，以及测试车辆/Host 不可用时能提供的视频。 审核员无法从手机桌面找到 Car App、测试账号过期、品类描述与实际功能不一致，都是可预防问题。
- 若被拒，先读 Policy Center 原文、保留构建号与设备证据，再事实化申诉，不换包名重复提交。
## 阶段三：进阶——Apple CarPlay 与国产三大生态实战（第 14–21 课）

### 第 14 课 `【核心必学】` CarPlay 授权门槛：com.apple.developer.carplay、MFi、iAP2 与 External Accessory
**一句话：CarPlay 不是申请一个普通 iOS 权限就能显示界面。**

- 应用必须属于 Apple 允许的 CarPlay 类别，取得对应开发与分发资格，并在签名 entitlements、Provisioning Profile、Bundle ID 和 App Store 记录中保持一致。

- `com.apple.developer.carplay` 是相关 entitlement 的类别前缀，不是一个适用于所有 App 的万能布尔值；导航、音频、通信、充电等类别的键名、可用模板与审批条件必须以 Apple 最新文档为准。

| 概念 | 解决什么 | 常见误区 |
| :--- | :--- | :--- |
| CarPlay App Entitlement | 允许指定类别 App 使用 CarPlay Framework | 普通 App 自行勾选即可上架 |
| `MFi` | 硬件配件与 Apple 生态的认证/许可体系 | 手机 App 开发者可伪造认证或购买破解芯片 |
| `iAP2` | Apple 配件协议体系的一部分，支持认证配件通信 | 把它当成可从公开资料随意克隆的私有协议 |
| `External Accessory` | iOS 与经批准外部配件通信的框架/协议入口 | 未获 MFi 就用未知 USB 协议接入实车 |
| CarPlay Host | 车机侧运行的环境与显示/音频能力 | 手机 App 能自行控制整块车机屏 |

- 申请前准备清晰的产品类别、用户场景、车机端合作方、功能视频、模板列表、隐私说明和数据流。 Entitlement 获批后，Xcode 的 capability 仍要绑定到目标配置；如果 Bundle ID、Team、Profile 或签名证书不一致，构建可能通过而安装/审核失败。
- 团队应把开发、测试与生产授权的配置分开，不将证书和私钥提交仓库。

```xml
<!-- 仅说明 entitlement 位于签名配置中的形态；类别键与值以 Apple 当前批准为准 -->
<key>com.apple.developer.carplay-maps</key>
<true/>
```

- 不获批时，正确做法是调整品类或先做 iPhone 端、CarPlay 模拟器原型与文档验证，而不是越狱、重签名、注入 dylib、改车机固件或抓取 Apple 私有服务。 实车接入还需车机/MFi 合作，App 代码不能替代硬件认证。
- 学习时把“手机 App 权限”和“车机/配件认证”分成两条责任链，沟通和排期会清晰得多。
### 第 15 课 `【核心必学】` CarPlay 生命周期：SceneDelegate、CPTemplateApplicationScene 与 CPInterfaceController
#### 核心内容

**一句话：CarPlay 界面由独立 scene 生命周期驱动。**

- `CPTemplateApplicationScene` 代表 CarPlay 显示场景，`CPTemplateApplicationSceneDelegate` 接收连接/断开回调，并给出 `CPInterfaceController`。

- Controller 负责模板栈、根模板、push/pop、present/dismiss 与导航会话。

它与 iPhone 主屏幕的 UIWindow、UIScene 分开，不应假设 CarPlay 页面与手机页面同时可见或有相同尺寸。

| 对象 | 作用 | 工程要求 |
| :--- | :--- | :--- |
| `CPTemplateApplicationScene` | CarPlay 场景容器 | 在 Info.plist/Scene 配置中声明正确角色 |
| SceneDelegate | 连接、断开、后台通知 | 断开时清理会话、监听器和定位 |
| `CPInterfaceController` | 管理 CarPlay 模板导航栈 | 仅通过公开方法切换模板，不直接绘制 |
| App 业务层 | 提供状态与动作 | 不依赖某个控制器长期存活 |
#### 核查与边界

| 手机端 scene | 编辑设置、长文本、登录 | 向车机仅同步当前所需状态 |

```swift
final class CarPlaySceneDelegate: UIResponder, CPTemplateApplicationSceneDelegate {
    private var interfaceController: CPInterfaceController?

    func templateApplicationScene(
        _ templateApplicationScene: CPTemplateApplicationScene,
        didConnect interfaceController: CPInterfaceController
    ) {
        self.interfaceController = interfaceController
        let root = CPListTemplate(title: "附近充电站", sections: [])
        interfaceController.setRootTemplate(root, animated: false, completion: nil)
    }

    func templateApplicationScene(
        _ templateApplicationScene: CPTemplateApplicationScene,
        didDisconnect interfaceController: CPInterfaceController
    ) {
        self.interfaceController = nil
        sessionStore.endCarSession()
    }
}
```

示例只展示连接骨架，Scene 配置键、类名与 delegate 签名要以当前 CarPlay 文档为准。实际应用要在连接后读取共享状态，但不要从手机端直接跨线程操作 UIKit 对象；用明确队列/main actor 更新状态。断开后停止高频刷新、取消定位订阅与音频请求，再在重连时从持久化恢复。

- 测试要覆盖手机锁屏、切换账号、导航中接电话、无线连接丢失、模板 push 后 App 进入后台以及两个 scene 同时存活。 不要让车机模板依赖手机页面中的临时弹窗；CarPlay 用户看不到手机 UI，若重要状态只在手机提示，应转为合规模板或音频反馈。 也不能通过隐藏/伪造 scene 生命周期来维持无限后台任务。
### 第 16 课 `【核心必学】` CarPlay 模板全家桶：列表、网格、地图、搜索、信息与语音
**一句话：CarPlay Framework 用模板换取驾驶一致性与 Host 控制。**

- 列表、地图、搜索、信息和语音各有明确任务：`CPListTemplate` 展示少量可选行，`CPGridTemplate` 展示快捷入口，`CPMapTemplate` 展示地图与地点，`CPPointOfInterestTemplate` 展示兴趣点，`CPTabBarTemplate` 组织顶层类别，`CPAlertTemplate` 处理阻断提醒，`CPActionSheetTemplate` 提供少量动作，`CPSearchTemplate` 承载受控搜索，`CPInformationTemplate` 展示简要信息，`CPNowPlayingTemplate` 管理正在播放，`CPVoiceControlTemplate` 显示语音交互状态。

| 模板 | 驾驶场景 | 关键约束 |
| :--- | :--- | :--- |
| `CPListTemplate` | 充电站、路线、收藏 | 行数简洁，详情不写长段落 |
| `CPGridTemplate` | 固定快捷操作 | 图标清晰、数量受控 |
| `CPPointOfInterestTemplate` | 地图上的 POI | 与地图能力、品类授权一致 |
| `CPSearchTemplate` | 搜索目的地/内容 | 键盘与结果流由系统模板约束 |
| `CPInformationTemplate` | 订单/车辆简要信息 | 不用来放广告或长篇协议 |
| `CPActionSheetTemplate` | 确认取消/结束 | 少量动作，关键动作可撤销 |
| `CPVoiceControlTemplate` | 语音识别状态 | 明确监听、识别与取消状态 |

```swift
let charger = CPListItem(text: "山脚充电站", detailText: "空闲 3 · 1.2 km")
charger.handler = { item, completion in
    completion()
    router.openCharger(id: "station-123")
}
let list = CPListTemplate(
    title: "沿途充电",
    sections: [CPListSection(items: [charger])]
)
interfaceController?.pushTemplate(list, animated: true, completion: nil)
```

- 代码中的数量与文案是演示，车型能力、POI 数量和是否可在行驶中搜索要查官方文档。 模板语义决定了页面层级：不要用 `CPInformationTemplate` 伪装自由 WebView，也不要在 `CPGridTemplate` 里放营销视频或复杂动画。
- 搜索中用户输入长句时应由系统模板处理，App 不自行创建键盘；结果仅显示相关项与距离等短信息。

数据模型应保持平台中立：一个 `ChargerSummary` 只含名称、距离、可用数量、兼容接口与状态，再由各生态薄壳翻译为模板。网络慢时先展示缓存并明确更新时间，结果变化不自动抢焦点。Apple 审核会看模板类别与真实业务是否一致，过度设计无法弥补信息架构问题。
### 第 17 课 `【核心必学】` CarPlay 导航：CPNavigationSession、CPTrip 与 CPManeuver
**一句话：导航是驾驶场景中信息密度最高的品类之一。**

- `CPTrip` 表示起点、终点与路线选择，`CPManeuver` 表示下一步动作，`CPNavigationSession` 由界面控制器开启并对一次导航任务进行更新。

- 对象名称与生命周期要以当前 CarPlay 导航文档为准，下面代码只说明“创建行程 → 开启会话 → 更新机动指令”的结构，不保证跨 SDK 版本直接编译。

```swift
let trip = CPTrip(
    origin: originMapItem,
    destination: destinationMapItem,
    routeChoices: routeChoices
)
let navigationSession = interfaceController.startNavigationSession(for: trip)
let maneuver = CPManeuver()
maneuver.instructionVariants = ["前方路口右转", "Right turn ahead"]
maneuver.symbolImage = UIImage(systemName: "arrow.turn.up.right")
navigationSession.add([maneuver])
```

- 真实项目要先确认地图数据、路线计算、定位和导航语音的授权及类别规则。 `CPManeuver` 的指令应短、可播报、与地图和当前定位一致；每条指令有稳定 ID，重复重算不导致播报跳变。 到达、偏航、重新规划、取消、电话抢占与连接断开都要有状态和幂等处理。 回放测试要把高速出口、连续匝道、隧道定位丢失与多语言播报纳入。

安全方面，不允许在车机模板中展示大段路书、复杂路口图片或诱导点击的推荐；也不能通过本地缓存伪造实时路况。导航语音与音乐、电话的音频焦点冲突按平台规则处理。错误状态应说清“路线计算失败，是否重试”，不要弹无限重算或让屏幕反复刷新。

测试用 Xcode CarPlay 模拟器和官方支持的真机台架，记录模板 API 等级/Host 能力。模拟器能验证模板与状态，不验证真实无线干扰、车辆定位与 OEM 声音路由；后者必须由副驾在封闭场地或合规道路上完成并脱敏记录。
### 第 18 课 `【核心必学】` Wireless CarPlay、AirPlay 与 CarPlay Ultra 演进概览
**一句话：Wireless CarPlay、AirPlay 与 CarPlay。**

- `Wireless CarPlay` 通常先用蓝牙完成发现、配对与身份协商，再建立 Wi-Fi 等高速链路承载 CarPlay 会话；有线方案则涉及 USB 与 Apple 认证体系。
- `AirPlay` 是 Apple 的媒体投送技术，和 CarPlay 生态有关联但不应理解为“任何 App 都能用 AirPlay API 把任意 UI 投到车机”。

车机端由授权 Host 管理，App 开发者只通过 CarPlay Framework 提供允许的模板与媒体。

| 概念 | 作用 | 不能做什么 |
| :--- | :--- | :--- |
| `Wireless CarPlay` | 无线发现、协商、建立车机会话 | 用私有报文伪造设备或绕过配对 |
| `AirPlay` | Apple 媒体/镜像生态协议 | 假设公开 API 可控制车机整屏 |
| `CarPlay Ultra` | 面向更深车辆/仪表集成的下一代 CarPlay 方向 | 把它当 iOS 普通能力或所有车型已支持 |
| Bluetooth/Wi-Fi | 发现与高速传输基础 | 将蓝牙低带宽当高清视频主通道 |
| CarPlay Framework | 应用安全呈现模板 | 绕过 Host 自绘任意界面 |

- 无线体验的重点是稳定的配对、信道选择和故障恢复。 连接建立前显示可理解的等待状态；蓝牙成功而高带宽通道失败时提示重试/改有线，不无限循环弹窗。 切换多媒体音量、接电话或手机离开车机范围，都可能导致会话重建。 App 应把业务进度保存在服务端/本地，重连后从最近安全点恢复，而不是依赖内存 Controller。

- `CarPlay Ultra` 的公告、可用车型、开发者资格与车厂集成方式会变化，必须以 Apple 官方最新信息为准。 普通应用开发者不能通过在 entitlements 中“勾一个 Ultra 按钮”获得仪表访问，更不能读取制动、转向等安全关键信号。
- 课程只做架构认知：未来更深车辆能力应由授权 OEM/Host 封装为受控接口，App 仍遵守模板与驾驶状态。

团队应在需求评审就问：目标车型是否支持无线、车机是否有足够 Wi-Fi 通道、配对由系统还是车机发起、失败后回退到有线是否可行、用户如何清理旧配对。不要承诺浏览器能完成的“镜像投屏”；真正交付边界由平台和 OEM 确定。
### 第 19 课 `【核心必学】` 百度 CarLife+：生态定位、官方合作准入与双端 SDK 集成
**一句话：百度 CarLife+：生态定位、官方合作准入与双端 SDK 集成。**

- CarLife+ 是百度面向国内车机与手机生态的互联方案，通常需要手机端应用/服务、车机端 Host 与百度官方合作或 SDK 对接。 它与 Android Auto/CarPlay 的公开模板 API 不完全等价，开发者资格、签名、白名单、车型适配、SDK 下载与上架渠道应以百度开发者中心、车企合同和当前文档为准。
- 没有授权时只能做协议概念与架构学习，不能从安装包逆向、抓包克隆或伪造车机身份。

| 环节 | 常见工作 | 验收证据 |
| :--- | :--- | :--- |
| 商务与生态准入 | 主体、应用品类、目标车厂/车型 | 官方协议、SDK 版本、联系人 |
| 手机端集成 | SDK 初始化、生命周期、账号与权限 | 手机型号/系统兼容表 |
| 车机端集成 | Host SDK、签名、显示与音频通路 | OEM 提供的车机版本与证书 |
| 业务适配 | 导航/音乐/充电等卡片或页面 | 模板清单、驾驶态交互说明 |
| 认证与验收 | 台架、实车、性能与安全测试 | 报告、问题闭环、版本清单 |

```yaml
# 合作集成记录模板，字段以实际 SDK 文档为准
project: "charging-navigation"
market: "china"
phone_sdk:
  version: "填写官方交付版本"
  permissions: ["location", "microphone-optional"]
head_unit_sdk:
  oem: "填写合作车厂"
  certificate_reference: "仅写受控密钥引用，不写私钥"
session:
  driving_video: false
  long_text_input: "parked_only_or_voice"
acceptance:
  bench: "pending"
  vehicle: "pending"
```

双端 SDK 最常见的坑是版本矩阵而不是 API 难。手机升级、车机固件和 SDK 之间可能有三方兼容范围，必须建版本组合表；升级一方前先在台架复测。初始化失败要可观测但不能记录账号令牌、精确轨迹或原始音频。无网络时区分“缓存地图/音乐可用”和“必须在线”的功能，避免车机不断重试耗电。

如果合作未获批准，不要用 ADB 安装未知 Host、修改车厂签名或伪造 VIN。可以先用平台中立的 `CarNavigationAdapter` 与本地数据模型实现产品核心，再等授权薄壳接入；这样不会因为某个生态排期阻塞整体开发。
### 第 20 课 `【核心必学】` 华为 HiCar：HiCarKit、Distributed 与 DeviceManager 协同
**一句话：华为 HiCar。**

- HiCar 依托华为手机、HarmonyOS 生态与合作车机，官方开发通常会涉及 `HiCarKit`、`HiCar SDK`、合作证书、设备/车型白名单与卡片适配。
- 概念上，HarmonyOS 的 `Distributed` 能力让受授权设备共享服务、数据或任务，`DeviceManager` 用于发现、选择与连接可信设备；但具体到车机，哪些 API 对外公开、哪些仅 OEM 可用，必须查当前官方文档，不能把手机端分布式 API 直接等同于 HiCar 车机接口。

| 层 | 典型职责 | 边界 |
| :--- | :--- | :--- |
| 设备发现/信任 | 识别华为手机与车机关系 | 只连接用户授权设备，不伪造身份 |
| `Distributed` 能力 | 在受控设备间流转任务/数据 | 不绕过权限或读取未授权车辆信号 |
| `DeviceManager` | 设备状态、选择与连接管理 | 处理断开/切换，不盲目重连第三方设备 |
| `HiCarKit`/HiCar SDK | 面向合作方的车机/应用接入 | 版本、能力、证书按官方交付 |
| HarmonyOS 协同 | 手机服务与车机卡片联动 | 不假设 Android 源码跨平台即可运行 |

```kotlin
interface CarSessionBridge {
    fun connect(deviceId: String)
    fun disconnect(reason: String)
    fun publishSnapshot(snapshot: CarUiSnapshot)
}

// 仅表达业务层依赖抽象，具体 HiCarKit/SDK 实现由官方 SDK 薄壳提供
class HiCarAdapter(private val bridge: CarSessionBridge) {
    fun onDeviceAvailable(deviceId: String) = bridge.connect(deviceId)
    fun onDestroy() = bridge.disconnect("service_destroyed")
}
```

- 示例不是 HiCar API 调用。 实际实现要关注音频路由、卡片状态更新频率、账号登录、位置授权与分布式数据是否落盘。 连接手机与车机后，业务层应收到标准化 `connected/ready/degraded/disconnected` 状态，而不是直接把 SDK 回调散落到 UI。
- 用户在车机中选择设备、关闭蓝牙/Wi-Fi或删除配对时，App 必须停止后续尝试并清理敏感缓存。

测试按“首次配对 / 已配对重连 / 多设备选择 / 网络切换 / 休眠唤醒 / 权限拒绝”建立矩阵。日志只记录设备类型、连接结果与错误码，不打印完整设备标识、手机号或车牌。如果 SDK 文档要求实名/企业认证和指定车机签名，应走正式合作流程；不要通过破解手机系统、改包名或未知插桩接入。
### 第 21 课 `【核心必学】` 跨品牌互联：ICCOA Carlink 与 Flyme Link 的接入趋势
**一句话：跨品牌互联：ICCOA Carlink 与 Flyme Link 的接入趋势。**

- `ICCOA`（智慧车联开放联盟）推动手机与车厂之间的互联标准，`Carlink` 是其中的重要互联方案；`Flyme Link` 则属于魅族Flyme/星纪魅族生态与车企协作的互联能力。 它们体现“手机品牌与多车厂互认”的趋势，但公开接口、认证、可用车型和商业合作模式差异很大。
- 开发者要先判断是手机应用开发、车机应用开发，还是 OEM 预装集成，不能只看品牌宣传稿。

| 生态 | 主要参与方 | 应用接入常见形态 | 风险点 |
| :--- | :--- | :--- | :--- |
| `ICCOA` | 手机厂商、车厂、联盟成员 | 联盟规范/合作 SDK、预装或白名单 | 标准文档与商业授权不完全公开 |
| `Carlink` | 联盟生态内手机与车机 | 互联会话、服务卡片/应用适配 | 不同代际能力与车型差异 |
| `Flyme Link` | Flyme 设备与合作车厂 | 深度系统协同、账号与任务流转 | 依赖具体 OEM/版本，不应逆向模拟 |

```json
{
  "integration": "iccoa-carlink",
  "app_id": "PARTNER_ASSIGNED_ID",
  "capabilities": ["navigation_card", "media_control", "charging_query"],
  "driving_state": {
    "video": false,
    "text_input": "parked_or_voice"
  },
  "evidence": {
    "sdk_version": "OFFICIAL_DELIVERED_VERSION",
    "vehicle_matrix": ["OEM_A", "OEM_B"]
  }
}
```

- JSON 是项目能力清单示意，不是 Carlink 标准报文。 实现时要向联盟或 OEM 索要 SDK 版本、支持的手机系统、车机基线、签名/证书、应用声明、测试工具和问题反馈渠道。 多品牌适配的核心是能力协商：同一业务只声明实际支持的功能，车机不支持时显示基础列表或音频，不能把未知字段强塞给 Host。

- 安全上，国产互联生态经常涉及设备身份、账号、位置、媒体与车辆展示能力。 只申请业务必要权限，不采集与卡片无关的通讯录、图库、短信或车辆诊断数据；埋点字段最小化并尊重关闭个性化。 商业上，签约与测试周期要放在项目计划早期，不要等 App 功能完成才开始找生态入口。
- 最终交付包含版本矩阵、授权文档、测试记录和撤包/回滚流程，而不只是一个 APK。
## 阶段四：深入——传输编码、低延迟、音频焦点、定位与热控（第 22–30 课）

### 第 22 课 `【进阶精通】` 有线与无线连接状态机、TLS certificate 与 reconnect
**一句话：车载连接不是一次 connect()。**

- `。 典型无线链路要经历设备发现、`pairing`、能力协商、高速通道建立、`TLS` 握手与 `certificate` 校验、媒体/控制通道就绪，再进入保活与断线恢复。 任一步失败都要能解释原因并回到安全状态。

- 状态机把蓝牙、Wi-Fi P2P、USB/有线和有条件降级分开，避免散落的布尔变量造成重复连接、资源泄漏或死锁。

```kotlin
sealed interface LinkState {
    data object Idle : LinkState
    data object Discovering : LinkState
    data class Pairing(val deviceId: String) : LinkState
    data class Negotiating(val attempt: Int) : LinkState
    data object Authenticating : LinkState
    data object Ready : LinkState
    data class Backoff(val attempt: Int, val retryAfterMs: Long) : LinkState
    data class Failed(val reason: String) : LinkState
}
```

| 状态 | 允许动作 | 退出条件/超时 | 关键日志 |
| :--- | :--- | :--- | :--- |
| 发现 | 扫描已知范围、用户选择设备 | 找到授权设备或超时 | 发现方式，不记录陌生人标识 |
| 配对 | 系统配对流程、确认码 | 成功/用户取消 | 结果码，不记录密钥 |
| 协商 | 蓝牙/Wi-Fi 能力交换 | 通道就绪或能力不匹配 | 支持的版本与频段 |
| 认证 | TLS、平台证书/授权 | 有效身份才进入就绪 | 证书主题/吊销状态摘要 |
| 就绪 | 控制/媒体/音频通道 | 心跳失败或用户断开 | 会话 ID、RTT、丢包 |
| 退避 | 指数退避 + 抖动 | 可重试错误才重连 | 次数、原因、下次时间 |

`TLS` 不是“加密了就等于可信”。客户端要验证证书链、主机名、有效期与平台信任策略，证书固定应有轮换方案；不能在调试版关闭校验并把后门带入生产。配对密钥和会话令牌存系统安全存储，普通日志只写脱敏标识。对于 USB，也要验证设备角色/授权状态，不能靠未知序列号自动连接。

- `reconnect` 要区分用户主动断开、车辆熄火、蓝牙暂时离开、Wi-Fi 信道切换、认证失败与协议不兼容。 用户断开和证书失败不应无限重连；瞬时失败使用有限退避，达到上限提示用户。 重连后先恢复控制与音频最小能力，再异步恢复地图/列表，避免启动风暴。 保留一个带单调时间戳的会话代际，旧回调晚到不能覆盖新会话状态。

测试通过故障注入：在发现、协商、认证、媒体就绪和通话中各断一次，确认状态机无重复任务、无泄漏监听、无死锁。实车测试由副驾记录手机/车机时间，禁止驾驶员操作。不得抓取或伪造私钥证书、克隆其他设备配对资料；合法测试只用测试主机与授权设备。
### 第 23 课 `【进阶精通】` 视频低延迟：RTSP、RTP、H.264/HEVC、IDR keyframe 与 bitrate

投影视频的痛点是端到端 `latency`，不是单纯“编码快”。摄像头/渲染捕获、颜色转换、编码、封装、网络、抖动缓冲、解码、合成和显示共同累积延迟。`RTSP` 常用于会话描述与控制，`RTP` 承载带时间戳的媒体包；车机生态可能使用封装或其他传输，但学习时要理解媒体链路的分层和背压。

```text
帧捕获 -> 颜色/尺寸转换 -> H.264 或 H.265/HEVC 编码
      -> RTP/平台通道 -> 抖动缓冲 -> 解码 -> Host/显示器
      关键指标：capture_ts -> encode_done -> receive -> render
```


- `keyframe` / `IDR` 是可独立解码的完整画面，丢帧或新订阅者加入时通常需要等待 IDR 才能恢复。 过多 IDR 会抬高峰值带宽，过少则丢包后长时间花屏。 `bitrate` 要随信道质量、动作复杂度、`thermal` 与 `battery` 状态调整，而不是永远追求最高码率。
- 分辨率、帧率、量化参数、关键帧间隔与传输重传之间是系统工程取舍。

| 延迟来源 | 观察方式 | 优化原则 |
| :--- | :--- | :--- |
| 捕获/编码队列 | 单调时间戳、队列深度 | 丢弃过期中间帧，不积压 |
| 网络抖动 | RTP 序号、到达间隔 | 小缓冲 + 丢包检测，避免大缓冲 |
| 关键帧等待 | PLI/IDR 请求时间 | 限制请求频率并区分可恢复丢包 |
| 解码/显示 | 解码完成到呈现时间 | 避免重复缩放、拷贝与合成层 |
| 热控降频 | 温度、帧耗时、码率 | 优先降分辨率/帧率并给用户可理解状态 |

目标 `< 100ms` 是某些交互场景的工程目标，并非每个平台/无线环境都能保证的 SLO。验收应分 P50/P95/P99，注明连接方式、屏幕、手机、编码器、分辨率与测试内容；只看平均值会掩盖卡顿尾延迟。用带原始时间戳的测试画面或专用测试流测量，不使用用户真实屏幕作为日志数据。

```text
on_packet_loss:
  if recoverable and retransmit_budget_available: request_limited_retransmit
  else if decoder_cannot_recover: request_idr_with_cooldown
  if queue_delay > stale_frame_threshold: drop_expired_frames
```


安全上，不得通过关闭签名/证书、修改车辆 Host 或使用未授权抓屏获取视频。应用能做的优化是减少不必要重绘、选择合适的编码档位、处理网络反馈、在不可恢复时显示稳定状态而非无限花屏。性能实验必须使用公开测试素材与授权设备，记录环境并避免把真实通知、车牌或聊天画面写入抓包。

### 第 24 课 `【进阶精通】` 音频焦点、Ducking、PCM/AAC/Opus、mic 与 AEC
**一句话：音频焦点、Ducking、PCM/AAC/Opus、mic 与 AEC。**

- 车内音频是共享资源：导航播报、电话、倒车提示、系统提示音、媒体与语音助手会竞争扬声器和麦克风。 Android 侧通过 `AudioFocus` 请求与回调管理优先关系，`Ducking` 指短暂压低音乐而不是永久停止；iOS/CarPlay 也按 Audio Session 与类别协调。
- 应用不能“抢到焦点后不释放”，更不能误以为车机音量按钮只控制自己的播放器。

| 事件 | 媒体音乐 | 导航播报 | 电话 | 语音输入 |
| :--- | :--- | :--- | :--- | :--- |
| 导航短播报 | 降低音量，播报后恢复 | 清晰优先 | 不抢占通话 | 暂停或降级 |
| 来电/去电 | 暂停并保存位置 | 按系统规则避让 | 最高音频通路 | 停止拾音 |
| 用户暂停 | 释放或放弃焦点 | 不自动恢复播放 | 保持通话 | 不录音 |
| 长语音会话 | 持续压低/暂停 | 可排队摘要 | 冲突时退出 | 明确录音指示 |

`PCM` 是未压缩采样，便于处理与低延迟，但带宽高；AAC 在 Apple/通用媒体链常用；`Opus` 在实时语音和低码率场景有优势。采样率、声道数、帧长与抖动缓冲必须与链路匹配。`mic` 采集应只在用户明确触发语音时打开，显示录音状态并在任务结束后释放。

- 回声来自车机扬声器声音被麦克风再次采集。 `AEC`（`echo cancellation`）需要参考信号与麦克风信号时间对齐，并处理非线性扬声器、音量变化和延迟漂移。 只做简单阈值静音会把用户语音一起切掉；AEC 参数应在不同音量、车速噪声、空调风量与设备位置下测试。 回声消除不是隐私许可，AEC 也不保证消除所有背景人声。

```kotlin
val focusRequest = AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN_TRANSIENT_MAY_DUCK)
    .setAudioAttributes(
        AudioAttributes.Builder()
            .setUsage(AudioAttributes.USAGE_ASSISTANCE_NAVIGATION_GUIDANCE)
            .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH)
            .build()
    )
    .setOnAudioFocusChangeListener { change ->
        when (change) {
            AudioManager.AUDIOFOCUS_LOSS_TRANSIENT_CAN_DUCK -> player.duck()
            AudioManager.AUDIOFOCUS_LOSS -> player.stopAndPersistPosition()
            AudioManager.AUDIOFOCUS_GAIN -> player.restoreAfterFocus()
        }
    }
    .build()
```

代码是 Android 结构示意，属性、API 与 CarPlay 路由要按平台当前文档实现。验收矩阵覆盖短导航、连续播报、来电、拒绝麦克风权限、拔线、耳机/车机输出与语音取消。日志不能保存原始音频、唤醒词片段或联系人姓名；隐私说明要准确描述麦克风用途、处理位置与保留时间。
### 第 25 课 `【进阶精通】` 交互与屏幕碎片化：touchscreen、Rotary、D-Pad、DPI 与 night mode

- 车机屏幕可能横向宽屏、竖向、方形、圆形边角或仪表旁小屏，输入方式包括 `touchscreen`、`Rotary` 旋钮、`D-Pad` 方向键、方向盘按键与语音。 同一功能要在这些输入上可发现，不能用自定义坐标点击或只给触控手势。 官方模板已经处理大量适配，但应用内容长度、图片比例、空状态和动态字体仍会导致截断或焦点丢失。

| 维度 | 风险 | 设计/实现策略 |
| :--- | :--- | :--- |
| 圆形/异形屏 | 角落内容被遮住 | 遵守 Host 模板与 `safe area`，关键信息不贴边 |
| `DPI`/字体缩放 | 用 px 字高导致极小或溢出 | 使用平台单位与语义层级，实机验证可读性 |
| `night mode` | 硬编码纯白屏幕造成眩光 | 用语义色与日夜资源，保留足够对比 |
| `Rotary` | 只能触摸选择，旋钮找不到焦点 | 保持清晰顺序、可见焦点、无隐藏手势 |
| `D-Pad` | 动态重排后焦点跳走 | 稳定列表顺序，刷新后保留当前项 |
| 横竖屏切换 | 状态与滚动位置丢失 | ViewModel/Repository 保留，模板重建可恢复 |

```kotlin
enum class InputCapability { TOUCH, ROTARY, DPAD, VOICE }

data class ScreenPolicy(
    val maxPrimaryRows: Int,
    val supportsFreeTextWhileDriving: Boolean = false,
    val refreshMinIntervalMs: Long = 5_000
)

fun rowLimit(host: HostProfile): Int =
    if (host.largeScreen) minOf(6, host.recommendedRows) else 4
```


示例只是能力抽象，不是 Car App Library 的 Host API。屏宽大不代表可以塞更多信息；行驶中一屏仍应只保留当前任务。对 800×480、宽屏、圆角和小 DPI 设备分别截图评审，检查标题、副标题、距离单位、长路名与翻译。长文本先截成短摘要并提供停车后的详情，不能用极小字号硬塞。

`night mode` 要与系统状态联动，不要仅根据本机时间猜测。切换时避免高亮闪屏、图片白底突然刺眼或颜色缓存不更新。图片本身也要准备暗色适配，地图和广告尤其容易违背主题。焦点测试要从首页到深层再返回，确认每一步焦点可见且不会跳回第一项。

验证清单包括最大字体、最大语言长度、最长充电站名、缩放模式、旋钮顺逆时针、D-Pad 上下左右、来电中断后的焦点与日夜自动切换。不能只截图一张“漂亮首页”。任何弹出键盘、视频或复杂交互若违反平台行驶限制，应通过 `ParkedOnly`/语音或延后到手机端。

### 第 26 课 `【进阶精通】` 车载定位融合：GPS、NMEA 与隧道 dead reckoning
**一句话：车机与手机都可能提供定位，但精度、更新频率、来源与可用字段不同。**

- `GPS`/GNSS 在开阔地提供位置，车机可能通过 `NMEA` 输出语句供 Host/导航组件读取；进入隧道、地库或城市峡谷时卫星信号丢失，需要用轮速、惯导、地图匹配等进行 `dead reckoning`（航位推算）。

- App 不能直接入侵 CAN 读取轮速，只能使用平台/OEM 合法提供的车辆与定位能力。

```text
$GPRMC,例如时间,状态,纬度,半球,经度,半球,速度,航向,日期,磁偏角,模式*校验
```

- 上面只是 NMEA 语句格式示意，坐标值、校验和与可用字段必须以当前 GPS/NMEA 标准和 OEM 接口为准。 解析器要验证校验和、时间戳、定位质量、卫星数与异常跳变。
- `dead reckoning` 根据速度、航向和时间外推位置，误差会随时间增长，因此需要地图匹配、陀螺仪、多源观测和置信度；不要把它宣传成“永不漂移”。

| 定位源 | 强项 | 局限 | 使用原则 |
| :--- | :--- | :--- | :--- |
| GPS/GNSS | 开阔地绝对位置 | 隧道/雨棚/高楼遮挡 | 检查精度与时间戳 |
| `NMEA` | 车机标准文本输出 | 字段与频率由设备提供 | 解析校验，不伪造语句 |
| 轮速/里程 | 短时相对位移 | 轮胎误差、打滑、不可私接 | 仅用合法车辆接口 |
| IMU/航向 | 短时姿态变化 | 漂移与安装偏差 | 与地图/GPS 融合 |
| 手机定位 | 覆盖广、可独立运行 | 隧道与热点耗电 | 尊重权限与节能 |

融合层输出不应只有经纬度，还应包含时间、速度、航向、精度/置信度、来源和是否失效。UI 用“定位信号弱”而不是给出虚假精确路线；导航语音可暂缓需要即时转弯的指令。位置日志分析前脱敏，保留轨迹会暴露住址/行程，应设置短保留期与导出审批。

测试在开阔地、隧道入口/出口、螺旋匝道、地库、跨海大桥与急弯进行，由副驾记录，严禁驾驶员盯屏。对跳变使用地理围栏/时间一致性检验，但不能用私有 CAN 注入制造 GPS 欺骗。定位是安全相关输入，任何“解锁行驶限制”的修改都越界。
### 第 27 课 `【进阶精通】` 手机发烫与掉电治理：thermal、battery 与温控降帧

手机同时承担蜂窝/Wi-Fi、GPS、屏幕、视频编码、音频与账号同步，连续投屏很容易触发 `thermal` 限制和 `battery` 快速下降。问题不是跑分，而是长时间真实车程里保持稳定、可预测，避免车机黑屏、音频中断或用户手机烫手。设计应测量温度趋势、耗电率、帧耗时、编码器队列和无线重传。

| 热点来源 | 症状 | 优化方向 |
| :--- | :--- | :--- |
| 高帧率高码率编码 | SoC 发热、帧耗时上升 | 动态降帧/码率，避免无意义重绘 |
| 屏幕常亮与高亮 | 手机端额外耗电/发热 | 投影时屏幕可关/暗，但保持必要控制 |
| Wi-Fi 扫描/重连风暴 | 射频与 CPU 持续唤醒 | 退避、去重、使用已配对缓存 |
| GPS 高频定位 | 电池下降、温升 | 按导航需要降频、停车暂停 |
| 日志/抓包 | CPU、IO 与存储暴涨 | 采样、限大小、生产默认关闭 debug |

```kotlin
enum class ThermalMode { NORMAL, WARM, SEVERE }

data class EncodingBudget(
    val maxFps: Int,
    val maxBitrateKbps: Int,
    val gpsIntervalMs: Long
)

fun budget(mode: ThermalMode) = when (mode) {
    ThermalMode.NORMAL -> EncodingBudget(30, 6_000, 1_000)
    ThermalMode.WARM -> EncodingBudget(20, 3_500, 2_000)
    ThermalMode.SEVERE -> EncodingBudget(10, 1_500, 5_000)
}
```


参数仅为策略示意，不是所有设备保证值。降低负载优先级应是减少不必要动画与分辨率/帧率、合并网络请求、关闭 debug 采集，并告知用户“已降低画质以保持稳定”；不得关闭热保护或让系统持续高功耗。恢复策略要带迟滞，避免温度在阈值附近振荡导致画面忽明忽暗。

- `battery` 管理还要考虑充电口/无线充电、车内高温和电池老化。 不要在测试中通过 root 修改温控阈值或伪造温度；使用平台合法电量/热状态和实验室环境记录。 验收做 1–2 小时连续车程（停车/合规道路）、导航+音乐+语音组合，记录外壳温度（遵守安全）、电量、丢帧、重连与音频中断。
- 生产埋点只收匿名性能计数，并经用户同意，不上传轨迹明细。

### 第 28 课 `【进阶精通】` 架构大师课：一套核心业务 + 四层薄壳适配器
**一句话：架构大师课：一套核心业务 + 四层薄壳适配器。**

- 同时支持 Android Auto、CarPlay、HiCar、CarLife+ 时，最大的浪费是复制四套业务逻辑。 推荐把产品能力拆成平台中立的 Core（会话、导航、音乐、充电站、账号、权限、缓存）与薄适配器（把状态转为模板/卡片，把动作转回命令）。
- 薄壳只做能力映射、生命周期和平台 UI 适配，不访问任意平台私有对象。

```kotlin
interface CarNavigationAdapter {
    fun attach(host: CarHost)
    fun render(state: NavigationUiState)
    fun onCommand(command: CarCommand)
    fun detach(reason: String)
}

sealed interface CarCommand {
    data class SelectDestination(val id: String) : CarCommand
    data object StartNavigation : CarCommand
    data object PauseAudio : CarCommand
}
```

- Core 输出粗粒度、可序列化的 `UiState`：状态版本、会话、允许动作、页面摘要、位置质量、音频焦点与驾驶状态。 适配器只能调用 Core 暴露的命令，不能绕过驾驶策略直接打开页面。
- 一个 Action 在执行前由 Core 做能力与状态校验，例如“行驶中请求自由输入”返回 `RequiresParked`，车机薄壳据此选择语音或提示。

| 层 | 平台无关 | 平台相关 | 测试方式 |
| :--- | :--- | :--- | :--- |
| Domain | 导航/音乐/充电模型 | 无 | 单元测试与状态机 |
| Use Case | 规划、排序、驾驶策略 | 无 | 固定状态回放 |
| Adapter | 无 | Android Car App/CarPlay/HiCar 等 | DHU、模拟器、合作台架 |
| Platform SDK | 无 | 授权 SDK/签名/证书 | 官方工具与实车矩阵 |

- Swift 侧可以声明协议 `CarTemplateAdapter`，Android 侧实现对应 Kotlin 接口；跨语言不必强行共享 UI，可用 JSON/Protobuf 状态快照或统一业务规格测试。 关键是语义一致：同一条充电站排序规则、同一驾驶状态策略、同一会话过期时间。
- UI 可以不同，但“为什么这个按钮在行车中不可用”必须共享同一 Policy。

- 禁止为了四端快速复制“把 WebView 嵌进模板”或写不同版本业务规则。 公共 Core 还要有版本与兼容测试，避免适配器各自绕开。
- 错误码也统一：`AUTH_REQUIRED`、`OFFLINE_CACHE_ONLY`、`PARKED_REQUIRED`、`HOST_UNSUPPORTED`、`THERMAL_DEGRADED`，由各薄壳翻译为短文本。 这样新增 Flyme Link/ICCOA 时只写一处能力表与新适配器。
### 第 29 课 `【进阶精通】` 性能剖析与 crash 排障：Perfetto、logcat、Instruments
**一句话：Perfetto、logcat、Instruments。**

- 车载性能问题跨手机、传输、车机与音频域，必须用时间线而不是猜。
- Android 侧用 `Perfetto` 采集 CPU、线程、Binder、GPU/渲染与自定义 trace points，`logcat` 看生命周期与错误；Apple 侧用 `Instruments` 的 Time Profiler、Allocations、Energy/Network 等模板定位主线程卡顿、泄漏与能耗。
- 车机 Host 日志由 OEM 工具提供，协议未授权时不可自行逆向。

```powershell
adb shell perfetto --txt -c /data/misc/perfetto-configs/car.pbtx `
  -o /data/misc/perfetto-traces/session.pftrace
adb pull /data/misc/perfetto-traces/session.pftrace
adb logcat -v threadtime | Select-String "CarApp|Session|AudioFocus|LinkState"
xcrun xctrace record --template "Time Profiler" --attach "YourApp"
```

- 命令文件名、权限与 trace 模板要按设备系统版本调整。 一个有效问题单至少包含：复现步骤、构建号、手机/系统、车机/Host 固件、连接方式、屏幕模式、时间同步方式、trace/日志、错误码与是否可稳定复现。
- `crash` 时要保存堆栈与符号表映射（mapping/dSYM），必要时在“设置”或车载界面显示安全错误，不弹包含敏感路径的调试文本。

| 症状 | 观察点 | 常见根因 | 修复方向 |
| :--- | :--- | :--- | :--- |
| 点击后卡 2 秒 | 主线程 CPU/锁 | 网络/JSON 在主线程 | 移到 IO，显示短加载态 |
| 频繁重建 | ScreenTemplate/刷新计数 | 无去重 invalidate | 状态相等判断与节流 |
| 内存持续涨 | 分配、监听器、bitmap | Scene/Session 未释放 | 生命周期清理、图片降采样 |
| 音频断续 | AudioTrack、焦点、GC | 缓冲太小/主线程阻塞 | 稳定缓冲与独立线程 |
| 温升降帧异常 | thermal、编码队列 | 日志或动画常驻 | 限制 debug、减少重绘 |

- `Perfetto`/`Instruments` 采集可能包含设备与用户标识，应只在测试构建和授权设备使用，导出前脱敏并限时保存。 不要为了复现而把车辆开到高速、用驾驶员操作或注入 CAN。 把性能门禁放进 CI/台架：启动到模板就绪、push 延迟、定位更新、音频切换、崩溃/ANR、热稳定性与 P95 延迟。
### 第 30 课 `【进阶精通】` 汽车数据安全与 privacy：定位、音频、车牌与通讯录

车载场景会放大隐私风险：位置能暴露住址、工作和行程；`mic` 音频可能录到乘客对话；车牌、VIN、通讯录、消息与充电支付都有敏感信息。最小权限不是“弹窗写得很长”，而是只收集完成任务必需字段、在需要时读取、给出可见状态、能撤回和删除。不同市场还要遵守本地隐私法、平台政策和 OEM 数据协议。

| 数据 | 业务目的 | 最小化 | 风险控制 |
| :--- | :--- | :--- | :--- |
| 精确位置 | 导航/附近充电 | 只在导航/查询时使用 | 不长期保存轨迹，导出脱敏 |
| 麦克风 | 语音指令/通话 | 明确触发、显示录音状态 | 不上传原始音频，AEC 引用不落盘 |
| 车牌/车辆标识 | 找车、充电兼容 | 功能必要才采集 | 加密/令牌化，限制客服访问 |
| 通讯录/消息 | 车载通讯 | 用户授权后按需匹配 | 不上传全量通讯录，不展示无关聊天 |
| 账号凭证 | 登录与同步 | 系统安全存储/令牌 | 不写日志、不嵌入车机明文 |

```json
{
  "data_inventory": [
    {
      "name": "precise_location",
      "purpose": "navigation_and_charger_search",
      "collection": "while_feature_active",
      "retention": "session_only",
      "sharing": "map_provider_under_contract"
    },
    {
      "name": "microphone",
      "purpose": "explicit_voice_command",
      "collection": "user_initiated",
      "retention": "no_raw_audio_storage"
    }
  ]
}
```


架构上把隐私策略与业务状态绑定：进入导航才启动定位，退出/驻车后停止；打开语音才激活麦克风，禁用权限时仍可使用非语音功能。埋点使用字段白名单，禁止把完整消息、通讯录、原始坐标和车牌作为分析属性。第三方地图、语音、崩溃 SDK 要纳入数据清单，区域传输与保留策略以合同/法律要求为准。

- 安全评审要问：谁能从服务端查询某辆车轨迹；撤销权限后多久停采；删除账号后备份何时清理；客服能否看到原始音频；日志是否会因异常把 token 打出来。 发生数据泄露时停用相关流、保留证据、评估影响并按法律/合同通知。 严禁通过读取未授权车机总线、导出其他乘客数据、监听未触发麦克风或伪造授权来“实现功能”。

## 阶段五：精通——认证测试、路测安全与毕业架构实战（第 31–36 课）

### 第 31 课 `【进阶精通】` 官方台架测试与实车路测安全规范

- 车载质量不能只在办公室桌面模拟器上验收。 官方台架或授权测试主机用于可重复验证模板、连接、音频与故障注入；实车路测用于确认射频、热、振动、车辆状态与 OEM Host 差异。 两者由不同风险和证据组成，不能互相替代。 任何 `certification` 或 OEM 准入都必须按平台/车厂的正式测试规范执行。

| 环境 | 适合验证 | 不适合替代 | 必需记录 |
| :--- | :--- | :--- | :--- |
| 单元与状态机测试 | 业务规则、离线、权限分支 | 真模板渲染与车机射频 | 源码提交、失败用例 |
| DHU/Xcode 模拟器 | 模板、步骤、生命周期、日夜 | 实车发热、音频回声、OEM 差异 | Host/模板 API 版本 |
| 官方台架 | 连接、音视频、故障注入 | 真实道路与温度环境 | 台架编号、固件、线缆 |
| 封闭场地 | 低速/驻车交互、定位融合 | 公共道路复杂交通 | 副驾、速度、时间、天气 |
| 公共道路观察 | 实际干扰、长时稳定性 | 驾驶员操作调试设备 | 只允许专职副驾操作 |

```yaml
test_campaign:
  build: "REPLACE_WITH_BUILD"
  phone_os: "REPLACE_WITH_VERSION"
  head_unit: "OEM / firmware / region"
  connection_modes: ["usb", "wireless"]
  safety:
    driver_operates_debug_tools: false
    passenger_recording_consent: true
    no_can_injection: true
  scenarios:
    - "navigation_start_to_arrival"
    - "media_call_interruption"
    - "tunnel_gps_loss"
    - "wireless_interference_and_reconnect"
    - "one_hour_thermal_run"
```


- 路测前检查手机电量、固定支架、线缆、散热、车机固件、配对环境与紧急停止流程。 测试中由副驾操作/记录，驾驶员只看正常道路并保持注意力；不能在行驶中读 logcat、切换工程菜单、录屏后检查画面或输入命令。 需要复现复杂故障时，先停车到安全地点或使用封闭场地。
- 乘客录音/录像要告知并遵守隐私要求，车牌、住址、联系人等必须脱敏。

- 问题证据包含时间线、构建号、设备、连接、网络、温度、复现步骤、日志与视频引用；严重度要区分“安全阻断”“核心路径失败”“体验退化”。 温度数据可通过合规车内传感器/测试设备记录，遵守实验安全，不使用侵入式 CAN 工具。 禁止为了“测得通过”篡改温控、车速、GNSS 或 Host 状态；不能把软件版本伪装成未获批设备。

结束测试后执行数据导出审批、脱敏、保留期限与密钥清理。测试报告由测试负责人、开发、安全和产品共同签字，明确哪些平台/车型通过，哪些只是模拟器结论。车厂可能在更新固件后改变 Host 行为，因此认证不是一次性文件，还需要版本基线与回归计划。

### 第 32 课 `【进阶精通】` 高频故障排查矩阵：黑屏、静音、Flow Limits 与高温

排障要先定位故障域，再打开抓包。车载链路同时包含手机 App、蓝牙、Wi-Fi/USB、认证、媒体通道、车机 Host、音频路由器与车辆状态。没有时间线地“重启手机”“反复插拔”只能掩盖问题。下面矩阵给出首要观测点与安全修复方向，平台工具和错误码以官方最新文档为准。

| 现象 | 先确认 | 常见根因 | 修复方向 |
| :--- | :--- | :--- | :--- |
| 无线连上没画面 | 会话是否 ready、关键帧是否到达 | 高带宽通道未建立、缺 `IDR` | 限制重连、请求关键帧、提示改有线 |
| 黑屏但有音频 | 模板/显示资源与 Host 日志 | 模板不兼容、屏幕栈为空 | 降级到当前 API 允许的模板 |
| 导航播报静音 | 音频焦点、路由、音量域 | Session 被电话/静音、采样不匹配 | 正确请求/释放焦点与路由 |
| `Flow Limits` 断流 | 步骤、刷新、输入、模板频率 | 深层 push、频繁 invalidate | 重构信息架构与节流 |
| 高温卡顿 | 温控、帧耗时、码率队列 | 高帧率/定位/重传叠加 | 降帧降码率，关闭调试采集 |
| 频繁重连 | 原因码、信号、证书、退避 | 用户断开被误当失败、无退避 | 分类重试，限制次数并提示 |
| 麦克风回音 | 扬声器音量、参考时钟 | AEC 延迟不对齐、外放反馈 | 校正参考信号，测试不同音量 |
| 定位漂移 | NMEA 校验、精度、隧道 | 卫星失锁、航位推算累积 | 降级提示与地图/IMU 融合 |

```powershell
adb shell dumpsys audio | Select-String "focus|duck|route"
adb shell dumpsys connectivity | Select-String "Wifi|Bluetooth"
adb logcat -v threadtime | Select-String "CarApp|Session|MediaCodec|AudioFocus"
```


命令只是取证入口，不同 Android 版本字段可能变化。日志应包含单调时间、会话 ID、模板名、错误码与队列深度，不包含原始音频、完整位置和账号 token。`crash` 排障保存堆栈、mapping/dSYM、设备/固件与温度状态；不要在现场重复大量操作制造崩溃。

“无线连上没画面”先区分控制通道与媒体通道；“导航静音”先看是否有焦点被通话占用；“黑屏缺 `IDR` 帧”要看解码器输入统计与关键帧请求；“高温卡顿”看热状态和编码队列，而不是只测 WiFi RSSI。修复后再跑同一场景与相邻场景，确认没有通过降低安全限制解决问题。

所有故障闭环都要写：复现条件、影响范围、根因、修复提交、回归证据和残余风险。若问题只在特定 OEM 车机，通过正式渠道向 OEM/Tier1 提供版本矩阵和脱敏 trace，不私自刷车机系统或抓取未授权 Host 内部通信。

### 第 33 课 `【进阶精通】` 量产合作与多车机兼容矩阵
**一句话：量产合作与多车机兼容矩阵。**

- 从 Demo 到量产，代码只是一部分。 OEM 或 Tier1 会关心需求基线、软件版本、硬件平台、屏幕与输入能力、音频通路、连接方式、授权证书、安全评审、测试里程碑和维护期。
- Android Auto、CarPlay、HiCar、CarLife+、ICCOA 等合作方不同，必须把外部依赖、签名、提测入口和验收责任人写进项目计划。

| 交付物 | 内容 | 对齐对象 | 验收方式 |
| :--- | :--- | :--- | :--- |
| 需求追踪表 | 每条功能对应模板/API/车型能力 | 产品、OEM、开发 | 双向可追踪 |
| 兼容矩阵 | 手机、车机固件、连接、屏幕、地区 | QA、Tier1 | 每个组合有测试结论 |
| 授权清单 | 平台 Entitlement、SDK、证书引用 | 法务、平台、安全 | 不把私钥放文档 |
| 接口规格 | 状态、命令、错误码、时序 | 手机/车机团队 | 契约测试与版本号 |
| 测试与缺陷 | 台架、场地、路测证据 | QA、OEM | 阻断问题闭环 |
| 发布与回滚 | 版本节奏、灰度、撤包、支持窗口 | 运维、客服 | 演练过回滚 |

```yaml
product:
  name: "Car Companion"
  version: "1.0.0"
matrix:
  - phone: "Android / supported min API"
    head_unit: "OEM-A / firmware-baseline"
    link: ["usb", "wireless"]
    templates: ["list", "place", "navigation"]
    status: "pending"
  - phone: "iPhone / supported iOS"
    head_unit: "OEM-B / firmware-baseline"
    link: ["wireless-carplay"]
    templates: ["cp-list", "cp-poi"]
    status: "pending"
change_control:
  sdk_upgrade_requires_regression: true
  head_unit_firmware_upgrade_owner: "Tier1"
```

- 分辨率不是唯一兼容项。 同一车机可能在白天/夜间、触控/旋钮、USB/无线、手机高温、不同系统语言下表现不同；同一个生态也可能因 OEM 定制而缺少某些模板。 兼容矩阵要包含手机型号/系统、车机硬件、固件、区域、连接、屏幕、输入、音频配置和实验结果，不能用“Android Auto 通用”覆盖所有车型。

需求变化要有影响分析：新增自由搜索可能改变驾驶风险、语音权限和模板；新增支付可能涉及账号、PCI/商店规则与隐私；更换 SDK 可能影响签名、权限和低版本兼容。对外接口使用语义版本与能力协商，Host 不支持时降级到基础能力。量产版本冻结后仍要有安全补丁和兼容回归窗口。

排期应从认证倒推：SDK/证书获取、台架接入、车机版本、实车排期、问题修复、平台复核都可能排队。提前把依赖负责人和升级机制写清，不承诺“开发完就一定能过”。对平台最新文档、OEM 合同与测试结果应保存来源和日期，课程中的对象名只作设计参考。
### 第 34 课 `【进阶精通】` 投影与原生 AAOS 双栈：基于 Car App Library 复用
#### 核心内容

**一句话：投影与原生 AAOS 双栈：基于 Car App Library 复用。**

- Android Auto 是手机→车机投影，Android Automotive OS 是应用直接运行在车机。 两者都能使用 Car App Library 的模板思想构建车载界面，但运行环境、车辆属性、账号、安装分发、生命周期和可用 API 不同。
- `AAOS` 应用通常是车机原生 APK，可能访问系统车辆属性服务；Android Auto 应用由手机运行，只能通过 Host 获得受限能力。 代码可复用业务与部分模板，不可把两个包当作完全相同。

| 维度 | Android Auto 投影 | AAOS 原生车机 |
| :--- | :--- | :--- |
| 运行位置 | 用户手机 | 车机硬件/系统 |
| 分发 | Google Play 手机应用/车载品类 | 车机商店、OEM 预装或企业分发 |
| 车辆数据 | Host 授权能力，有限模板场景 | 平台 Vehicle Properties/Car API |
| 账号/网络 | 手机账号与连接 | 车机账号、共享连接或独立联网 |
| 生命周期 | Service/Session + Host 连接 | 车机应用进程/系统生命周期 |
| 更新 | 手机 App 更新随生态审核 | OEM/系统版本节奏可能更慢 |
| 风险 | 连接、热量、投影限制 | 车辆服务权限、系统资源与安全分区 |

```kotlin
// 两个平台共享的业务契约：只依赖纯 Kotlin 与可替换平台端口
interface DriveSession {
    fun currentState(): DriveUiState
    fun selectDestination(id: String)
    fun togglePlayback()
}

interface PlatformClock {
    fun monotonicMillis(): Long
}

class NavigationCore(
    private val sessions: DriveSession,
    private val clock: PlatformClock
) {
    fun onTick(): DriveUiState = sessions.currentState()
}
```

- 共享层放导航计算、充电排序、音乐队列、权限策略、错误映射、缓存与数据模型；平台层实现 CarAppService/Screen 或 AAOS Activity/Service/Vehicle 接口。 模板库可跨 Android 平台复用一部分对象，但必须分别编译、签名和测试。
- 若 AAOS 需要车辆属性，不能从 Android Auto 侧直接复用 `CarHardwareManager` 假设，也不能让手机端薄壳调用车机私有权限。

- 工程上建议多模块：`core-model`、`core-domain`、`core-policy`、`adapter-carapp`、`app-phone`、`app-automotive`。 CI 对共享模块跑纯 JVM 测试，对两个平台分别打包与静态检查；依赖注入按 flavor 提供端口。
- 禁止为了“复用”把手机隐私权限、位置采集或 ADB 调试逻辑带进车机版本。

#### 核查与边界

验收时分别跑 DHU/真实 Android Auto Host 与 AAOS 模拟器/官方车载测试平台；驾驶状态、模板限制、权限、热控与更新策略各自验证。双栈的价值是业务规则一致、发布风险可控，而不是一份 APK 无差别投到所有车机。
### 第 35 课 `【进阶精通】` 毕业通关：音乐 + 充电站导航跨平台薄壳方案

- 本项目目标：设计一个“音乐 + 充电站导航”车载服务，至少支持 Android Auto 与 CarPlay，预留 HiCar 适配器。 必须在行驶中安全可用，停车时可做较长筛选；不得在行车中开放视频、自由长文本或无限层级。 交付不是一段 Demo 代码，而是架构图、状态契约、权限矩阵、模板清单、测试矩阵与认证里程碑。

| 能力 | 行驶中 | 仅停车/手机 | 平台策略 |
| :--- | :--- | :--- | :--- |
| 播放/暂停/切歌 | 允许 | 队列编辑可延后 | 共享媒体命令与 AudioFocus |
| 附近充电站 | 列表少量结果 | 多条件筛选、评论 | 位置最小权限、缓存时间 |
| 开始导航 | 允许，少量确认 | 复杂路线偏好 | 导航模板/授权 |
| 账号与支付 | 不弹出复杂登录 | 手机完成 | 车机显示脱敏状态 |
| 语音搜索 | 官方支持的语音入口 | 长句编辑 | 不保存原始音频 |
| 视频/教程 | 禁止 | 手机或合规驻车 | 不改 Host 限制 |

```yaml
system:
  core: ["catalog", "playback", "charging", "navigation", "policy"]
  adapters: ["android-auto", "carplay", "hicar-future"]
  policies:
    max_flow_steps: 5
    min_refresh_interval_seconds: 5
    video_while_driving: false
    free_text_while_driving: false
  observability:
    metrics: ["crash_free", "p95_template_latency", "audio_interruptions"]
    forbidden_fields: ["raw_audio", "contact_list", "precise_track_history"]
```

业务流建议：手机完成登录与偏好；车机首页显示“继续播放”和“附近充电站”；点充电站进入少量结果，按距离、接口与可用状态排序；整车续航不足以到达时用短提示给出沿途备选，不播放长广告；确认后调用各平台导航能力。充电价格与实时空闲由服务端加密返回并带更新时间，离线时明确使用缓存，禁止伪造“空闲”。

- 非功能验收：冷启动到首个模板 P95、模板操作步数、刷新间隔、弱网恢复、一小时热稳定、来电/导航播报 Ducking、异常断线重连、定位失锁提示、无敏感日志、崩溃率目标、可回滚开关。
- 攻击面包括越权读取位置、注入 deep link、篡改充电站 URL、对话文本/语音数据泄露与第三方 SDK 权限；使用输入校验、allowlist、短时令牌、最小权限和脱敏埋点。

- 推进里程碑：M1 纯业务/状态机；M2 DHU 与 Xcode 模拟器；M3 授权与台架；M4 副驾实车安全测试；M5 多车型矩阵与认证；M6 灰度与回滚。 每阶段有退出条件和责任人。
- 若 CarPlay entitlements 或 HiCar 合作未获批，保留 Android Auto 可交付版本与平台中立 Core，不能伪造授权上线。

最终报告给评审者看五份证据：版本/源码与构建号；模板步骤与 Flow/Refresh 检查；连接、音频、定位、热控 trace；安全/隐私数据流；测试矩阵与残余风险。完成这些，才算具备从 Demo 到量产车载项目的架构能力。
### 第 36 课 `【求职考证】` 车载互联投屏工程师面试 10 连问

车载岗位会同时考察系统思维、平台 API、媒体链路、安全与跨团队协作。回答不要只背对象名，要讲“运行在哪一端、谁控制交互、失败如何恢复、怎样证明”。以下给出答题骨架与追问陷阱。

1. **Android Auto 为什么不能做任意 UI？** 因为投影 Host 用模板保证驾驶注意力与跨车机一致性；应用不能绕过 `Driver Distraction`、`Flow Limits` 和 `ParkedOnly`。追问会问 `step limit`、`Refresh Limit` 与视频限制，应说明按官方当前 API。
2. **`CarAppService`、`Session`、`Screen`、`ScreenManager` 如何分工？** Service 是入口与 Host 校验，Session 管会话，Screen 提供模板，ScreenManager 管栈；重连/销毁要释放监听，push 深度受限制。
3. **`CarAppApiLevel` 与 Android minSdk 有什么区别？** 前者是 Car App Library/Host 能力，后者是手机系统版本；还要维护 `MinCarApiLevel` 与模板降级，不能靠猜测兼容。
4. **CarPlay entitlement、MFi 和 iAP2 是一回事吗？** 不是。CarPlay 应用类别授权、硬件 MFi 认证、Apple 配件协议职责不同；不能 reverse、克隆证书或用 External Accessory 绕过授权。
5. **无线 CarPlay/Android Auto 为何先蓝牙后 Wi-Fi？** 蓝牙做发现、配对和控制协商，Wi-Fi/P2P 提供高速媒体；要处理信道、认证、TLS、退避与有线回退。追问会考 certificate、reconnect 和幂等。
6. **RTSP/RTP 与 H.264/HEVC 如何降低 latency？** 区分控制面与媒体面，用单调时间戳看捕获/编码/网络/解码；用合理 IDR、码率、抖动缓冲和丢帧策略，目标 `<100ms` 需按 P95/P99 与环境验证。
7. **AudioFocus 与 AEC 如何协作？** 导航/来电通过焦点抢占或 Ducking，AEC 用参考信号消除车机外放回声；两者都要覆盖电话、麦克风和断开，不能靠静音掩盖。
8. **如何做跨平台架构复用？** Core 管领域、状态、策略、权限与错误，平台薄壳翻译模板；AAOS 与投影在运行环境/车辆权限/分发上不同，不共享一份危险权限或私有接入。
9. **黑屏、无关键帧、导航静音、Flow Limit 怎么排？** 先分控制/媒体/音频/Host 域，按时间线取证：通道 ready、IDR、音频焦点、步骤/刷新、热状态；修复后同场景回归并脱敏 trace。
10. **如何安全做实车测试与隐私？** 台架先测，副驾操作，驾驶员不调试；定位/麦克风按需、最少保留、日志脱敏；不抓未授权协议、不注入 CAN、不绕过防分心限制。

面试中的加分项是能解释取舍：为何用小列表而不是复杂界面，为何降帧而不是关热控，为何取消重连而不是无限重试，为何拒绝一个看似能提升转化的需求。准备一个你亲手排查的案例，写清证据链和未验证风险，比声称“所有平台都能做”更可信。

#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：做一套车载投屏模板准入门禁：主机验证驾驶态只开放短模板、驻车专属功能被拦截、三次重连会话一致，再给 Android Auto 官方清单与 XML 配置骨架。

**Lv1｜零基础最小版（JDK 17 主机验证；本机可实跑，不连接手机/车机）**

1. **建目录与最低版本**：安装 JDK 17，确认 `javac -version`；真机投屏另装官方 Android Studio 与授权 Android Auto DHU。执行：
   - Windows PowerShell：`New-Item -ItemType Directory -Force car-projection; Set-Location car-projection`
   - macOS/Linux：`mkdir -p car-projection && cd car-projection`
2. **写入完整代码**：保存为 `ProjectionGate.java`，以下 37 行模拟模板动作受限与三次断连恢复：

```java
import java.util.List;

public class ProjectionGate {
    enum Mode { DRIVING, PARKED }
    record Action(String id, boolean parkedOnly, int taps) {}

    static boolean allowed(Mode mode, Action action) {
        // 驾驶态最多两步完成，并拒绝视频、文本输入等 ParkedOnly 页面。
        if (action.taps() < 1 || action.taps() > 2) return false;
        return !(mode == Mode.DRIVING && action.parkedOnly());
    }

    static String reconnectState(String routeId, int attempt) {
        // 重连只恢复同一持久化路线，不新建第二条导航任务。
        return attempt >= 0 ? routeId : "new-route";
    }

    public static void main(String[] args) {
        List<Action> actions = List.of(
            new Action("nav-start", false, 1),
            new Action("nav-confirm", false, 2),
            new Action("settings", false, 2),
            new Action("video", true, 1),
            new Action("keyboard", true, 2)
        );
        long drivingAllowed = actions.stream().filter(a -> allowed(Mode.DRIVING, a)).count();
        long drivingRejected = actions.size() - drivingAllowed;
        long parkedRejected = actions.stream().filter(a -> !allowed(Mode.PARKED, a)).count();
        int reconnectStable = 0;
        for (int attempt = 0; attempt < 3; attempt++) {
            if ("route-7".equals(reconnectState("route-7", attempt))) reconnectStable++;
        }
        System.out.printf(
                "drivingAllowed=%d drivingRejected=%d parkedRejected=%d reconnectStable=%d%n",
                drivingAllowed, drivingRejected, parkedRejected, reconnectStable);
    }
}
```

3. **运行命令与预期输出**：执行 `javac -encoding UTF-8 ProjectionGate.java && java ProjectionGate`，预期输出：
`drivingAllowed=3 drivingRejected=2 parkedRejected=0 reconnectStable=3`
4. **真实报错与修法**：Android 构建若报 `ClassNotFoundException: androidx.car.app.CarAppService`，原因是清单声明了车机服务却漏掉官方 Car App 依赖；修法是一行在模块 Gradle 加入官方 AndroidX Car App 依赖并用匹配的 `compileSdk` 重新构建。

**Lv2｜进阶升级（Android Auto 官方清单/模板声明 + 标准目录）**

目录树（≤72 列）：
```text
car-projection/
├── app/src/main/AndroidManifest.xml
├── app/src/main/res/xml/
│   ├── automotive_app_desc.xml
│   └── network_security_config.xml
├── app/src/main/java/com/example/projection/
│   └── {ProjectionGate,NavCarService}.java
├── app/src/main/assets/templates/{list,pane,map}.json
├── telemetry/{trace,dhu}/
└── docs/{carplay-carlife-hicar-boundary,release}.md
```

在 Android 工程增加 23 行官方清单与安全配置；需 AndroidX Car App 与授权 DHU，本机未编译：
```xml
<!-- app/src/main/AndroidManifest.xml 中的 application 片段（根节点已声明 android 命名空间） -->
<application android:networkSecurityConfig="@xml/network_security_config">
  <!-- 让 Google 宿主识别本应用使用的模板能力，缺失时不会注册为 Car App。 -->
  <meta-data
      android:name="com.google.android.gms.car.application"
      android:resource="@xml/automotive_app_desc" />
  <!-- 服务必须声明官方 Car App 分类，且只通过 Host 模板交互。 -->
  <service
      android:name=".NavCarService"
      android:exported="true">
    <intent-filter>
      <action android:name="androidx.car.app.CarAppService" />
      <category android:name="androidx.car.app.category.NAVIGATION" />
    </intent-filter>
  </service>
</application>

<!-- app/src/main/res/xml/automotive_app_desc.xml -->
<automotiveApp xmlns:android="http://schemas.android.com/apk/res/android">
  <uses name="template" />
</automotiveApp>

<!-- app/src/main/res/xml/network_security_config.xml -->
<network-security-config xmlns:android="http://schemas.android.com/apk/res/android">
  <!-- 拒绝明文 HTTP；还必须由 application@networkSecurityConfig 引用才会生效。 -->
  <base-config cleartextTrafficPermitted="false" />
</network-security-config>
```
在授权 Android Auto DHU/车机执行 `./gradlew :app:assembleDebug` 后预期 `BUILD SUCCESSFUL`，驱动受限模板可在驾驶态显示；CarPlay/CarLife+/HiCar 需对应官方授权 SDK 与认证测试，不能以 WebView 投屏替代。上述设备项未实机编译。

**Lv3｜准上线加固**
- **配置与密钥**：Android Auto `HostValidator` 只允许官方/授权宿主证书，不写通配全放行；CarPlay/HiCar 证书、merchant 标识和签名密钥放 CI Secret，仓库零密钥。
- **日志、追踪与健康**：记录 `sessionId/reconnectCount/templateName/renderMs`，账号、路线起终点与车牌脱敏；健康页监控模板渲染、语音通道和断连重连状态。
- **稳定性**：重连按会话 id 幂等恢复同一路线，最多 3 次退避；命令请求设超时，退出驾驶会话清空栈，避免后台保留车机 Surface。
- **权限与驾驶安全**：只申请导航所需最小权限；驾驶态禁视频/键盘输入，所有关键动作两步内可达且支持旋钮/触屏；接口只走 HTTPS/TLS，禁止绕过宿主限制。
- **CI 与回滚**：CI 跑主机模板门禁、清单合并、隐私与签名校验；仅从授权 SDK/渠道发布，保留上一版 APK，模板限制或重连回归立即回滚。
- **可测验收**：驾驶态只出现短模板且 ParkedOnly 页面 2/2 被拒；旋钮/触屏可达全部功能，断连 3 次重连状态一致，关键任务均在 2 步内完成。
- **简历句**：完成 Android Auto 模板应用，Flow Limits 用例全通过，3 次断连恢复，关键任务 2 步内完成。

## 附录

### 附录 A 五大生态协议、授权、模板与限制速查

| 生态 | 连接与传输要点 | 开发入口/授权 | 模板与驾驶限制 | 常见故障 |
| :--- | :--- | :--- | :--- | :--- |
| Android Auto | USB/AOA 或无线协商；控制/媒体多通道 | Car App Library、Play 品类审核 | 模板、Flow Limits、ParkedOnly | API 等级、模板崩溃、刷新过频 |
| Apple CarPlay | 有线 MFi/iAP2 或无线 CarPlay；AirPlay/Wi-Fi 链路 | CarPlay Framework、类别 entitlement | 模板、导航会话、停车限制 | 授权/签名、Scene 生命周期、音频路由 |
| HiCar | 华为设备与合作车机 | HiCarKit/HiCar SDK/官方合作 | 卡片/分布式协同按合同 | 设备/车型白名单、证书、版本 |
| CarLife+ | 百度合作手机/车机 SDK | 官方合作准入与双端集成 | 取决于交付 SDK/车型 | SDK 版本、签名、音频通路 |
| ICCOA Carlink / Flyme Link | 联盟/OEM 生态互联 | 联盟/车厂合作与能力协商 | 按生态定义，不自行绕过 | 车型基线与能力字段不一致 |

常见故障码/审核项应按平台官方文档解释。通用排错顺序是：当前状态与版本是否一致 → 配对/授权/证书 → 通道 ready → 模板/关键帧/音频焦点 → 热控/日志证据。不要从非官方论坛下载“解锁工具”，不要把私有协议逆向成果带入商业项目。

### 附录 B 高频自测 12 问

<details>
<summary>1. 为什么车载投影不能像手机投屏一样显示任意画面？</summary>
因为车机 Host 通过标准模板限制视觉、操作步数、输入和视频，降低驾驶分心并保持跨车型一致性。应用只能通过授权 API 提供内容，不能自绘绕开 `Flow Limits`、`Refresh Limit` 或 `ParkedOnly`；具体限制以当前官方文档为准。
</details>

<details>
<summary>2. Android Auto 的 CarAppService、Session、Screen 和 ScreenManager 分别做什么？</summary>
CarAppService 是入口并校验 Host；Session 管一次车机会话；Screen 返回当前 Template；ScreenManager 维护 push/pop 屏幕栈。对象销毁或会话断开应释放监听、定位和音频，不能把 Activity/View 塞进 Service。
</details>

<details>
<summary>3. CarAppApiLevel 与 Android minSdk 是一回事吗？</summary>
不是。minSdk 约束手机 Android 版本；CarAppApiLevel/MinCarApiLevel 约束 Car App Library 与 Host 能力。新增模板必须查官方兼容表并提供旧 Host 降级，不能只改一个整数。
</details>

<details>
<summary>4. CarPlay 的 com.apple.developer.carplay 是否可以让任意 App 访问车机？</summary>
不是。它是相关类别 entitlement 的前缀，应用必须符合 Apple 允许的类别并获批准，配置、签名与 Profile 一致；MFi/iAP2 还涉及硬件认证。没有授权不能越狱、重签名或逆向接入。
</details>

<details>
<summary>5. 无线 CarPlay 或无线 Android Auto 为什么还会使用蓝牙？</summary>
蓝牙常用于发现、配对和控制协商，高速画面通常由 Wi-Fi 等链路承载。`pairing`、证书校验、信道选择与会话恢复决定体验，蓝牙连上并不代表媒体通道 ready。
</details>

<details>
<summary>6. RTSP、RTP、IDR 与 HEVC 在低延迟系统里各是什么角色？</summary>
RTSP 示例中用于会话/媒体控制，RTP 承载带时间戳媒体包；`IDR` 是可独立解码的关键帧，`HEVC` 是视频编码标准。低延迟还要看队列、抖动、码率与解码呈现，不能只优化编码器。
</details>

<details>
<summary>7. 导航播报时音乐应该如何处理？</summary>
遵循平台音频焦点规则：短暂占用或 Ducking，播报结束恢复音乐但尊重用户暂停。来电/安全提示优先，麦克风在需要时开启并处理 AEC；不能永久抢占或泄露原始音频。
</details>

<details>
<summary>8. 为什么车机屏幕越大不代表可以显示更多？</summary>
驾驶注意力不随像素增大；层次、步数、字体、焦点和夜间眩光比塞内容更重要。必须遵守 safe area、DPI、Rotary/D-Pad、`night mode` 与 Host 模板，不能靠缩小字号硬塞。
</details>

<details>
<summary>9. 隧道里 GPS 消失后 dead reckoning 可靠吗？</summary>
航位推算通过速度/航向等估算，短时可补缺但误差会累积；需要合法车辆能力、地图匹配、置信度和出隧道校准。不得私接 CAN 或伪造 NMEA，定位质量差时应提示并避免危险即时指令。
</details>

<details>
<summary>10. 高温导致卡顿时可以关闭热保护吗？</summary>
不可以。应使用平台热状态降低分辨率/帧率/定位频率和 debug 采集，给用户稳定降级并保留安全保护。恢复要设迟滞，实车记录温度、电量、丢帧与重连，不能 root 改温控。
</details>

<details>
<summary>11. 一套核心 + 多平台薄壳的关键边界是什么？</summary>
Core 只依赖平台中立的领域模型、状态、策略和命令；Android Auto/CarPlay/HiCar/CarLife+ 薄壳只翻译模板、生命周期与能力。驾驶限制、隐私、错误码统一由 Core 管，平台薄壳不能各自绕开。
</details>

<details>
<summary>12. 实车路测时谁可以操作调试设备？</summary>
驾驶员不得看日志、点录屏或改代码；必须由专职副驾在安全合规条件下操作，优先台架和封闭场地。涉及隐私的数据要告知/同意并脱敏，禁止注入 CAN、逆向私有协议或绕过车辆安全限制。
</details>

### 附录 C 三套可复用工程模板

下列代码用于课堂架构起点，导入包、具体方法签名、Manifest/Scene 配置和 API 等级可能随版本变化。请在 Android Studio/官方当前文档中核对并编译测试，不要把示例视为平台认证代码。

```kotlin
// Android Auto：CarAppService + Session + Screen + PlaceListMapTemplate 结构示意
class NavCarAppService : CarAppService() {
    override fun createHostValidator(): HostValidator =
        HostValidator.createDefaultHostValidator()

    override fun onCreateSession(): Session = NavSession()
}

class NavSession : Session() {
    override fun onCreateScreen(intent: Intent): Screen = ChargerScreen(carContext)
}

class ChargerScreen(private val context: CarContext) : Screen(context) {
    override fun onGetTemplate(): Template {
        val rows = chargerRepository.nearby().take(6).map { station ->
            Row.Builder()
                .setTitle(station.name)
                .addText("${station.distanceKm} km · 空闲 ${station.freeCount}")
                .setOnClickListener {
                    router.showStation(station.id)
                }
                .build()
        }
        return PlaceListMapTemplate.Builder()
            .setTitle("沿途充电")
            .setHeaderAction(Action.BACK)
            .setItemList(ItemList.Builder().addAll(rows).build())
            .build()
    }
}
```


```swift
// CarPlay：SceneDelegate + CPListTemplate 结构示意
import CarPlay

final class ChargingCarPlaySceneDelegate: UIResponder,
    CPTemplateApplicationSceneDelegate {
    private var controller: CPInterfaceController?

    func templateApplicationScene(
        _ templateApplicationScene: CPTemplateApplicationScene,
        didConnect interfaceController: CPInterfaceController
    ) {
        controller = interfaceController
        let section = CPListSection(items: [])
        let list = CPListTemplate(title: "沿途充电", sections: [section])
        interfaceController.setRootTemplate(list, animated: false, completion: nil)
    }

    func templateApplicationScene(
        _ templateApplicationScene: CPTemplateApplicationScene,
        didDisconnect interfaceController: CPInterfaceController
    ) {
        controller = nil
        sessionStore.endCarSession()
    }
}
```


```kotlin
// 多平台共享业务契约：平台薄壳将命令映射到各自模板/SDK
interface CarNavigationAdapter {
    fun attach(host: CarHost)
    fun render(state: NavigationUiState)
    fun onCommand(command: CarCommand)
    fun detach(reason: String)
}

sealed interface CarCommand {
    data class OpenCharger(val id: String) : CarCommand
    data class SelectRoute(val routeId: String) : CarCommand
    data object PausePlayback : CarCommand
}
```


```xml
<?xml version="1.0" encoding="utf-8"?>
<automotiveApp>
    <uses name="template" />
</automotiveApp>
```


- 模板使用顺序：先建纯 Kotlin 的导航/充电/播放领域模型和策略，再实现 Android Auto 与 CarPlay 薄壳；连接官方 SDK 前先完成 DHU/Xcode 模拟器；进入台架前验证音频焦点、热控、定位失锁与隐私；最后按任务单的官方授权和认证流程提交。
- 若只能拿到模拟器结果，应在验收单明确标注实车与特定车型尚未验证。

#### R3 定向补强 · car-projection-dev-course

##### 官方工具清单与控制边界
- **Android Auto 官方开发/Desktop Head Unit 文档**：确认当前支持的应用类别、车载模板与测试方式；投影端界面由宿主渲染，不是投一整块自由网页。
- **Apple CarPlay 官方开发与 MFi/entitlement 文档**：确认资格、导航/音频/通信类别和审核要求；不能从非官方 SDK 获取私有协议。
- **车辆/车机厂商官方 SDK 与 HIL 台架文档**：触控、旋钮、语音、屏幕限制以实际认证要求为准。
- **Android Studio/Xcode 调试与官方模拟环境**：只看自有模拟器日志和测试数据，不连接公共道路车辆测试。
- **可访问性/本地化检查工具**：文字长度、焦点与朗读必须适合驾驶语境，不能只按桌面截图。

##### 最小实践闭环：停车队列导航卡片
- 只为授权类别做一个“下一转弯、剩余距离、语音状态”的只读导航卡片，不在任何真实车型上注入控制。 先列可用状态与失败（无定位、过期、驾驶员分心限制、连接中断），用静态模型或官方模拟端验证。 完成证据包括资格/类别核对、视图状态表、旋钮/触控/语音路径、最小文案与语言、地图/账号权限拒绝、断连恢复和日志不含精确行程。
- 未持有证书或官方资格时，只能提交可运行的本地概念与认证差距清单，不能声称可量产、可上架或已通过任何车厂审核。

## 实战要点与随身工具箱

### 一、实战经验四条保命提效绝招

- 第一，先量化驾驶任务，再选生态：把每个用户动作写成“行驶中允许 / 仅停车 / 手机处理”，不要让模板能力反过来决定安全边界。 第二，所有平台先复用状态机和 Policy，再做 UI 薄壳；步骤、刷新、麦克风、定位与音频焦点用同一契约测试。
- 第三，每次故障都保存“时间线 + 构建号 + Host 固件 + 连接方式 + 温度/焦点/关键帧”的证据组合，避免无谓重启。 第四，台架能复现的问题不要直接上路，实车测试只做副驾可控、可停止、可脱敏的验证。

### 二、新人最常交学费的常见失误复盘与排查顺序

- 常见翻车包括：把导航页做成超长列表导致 `step limit` 与分心；为省事在行车时弹视频或软键盘；忽略 `Refresh Limit` 让页面每秒 `invalidate`；CarPlay 没有获批 entitlement 却反复改签名；Android Auto 把所有 Host 都设为可信；无线蓝牙已连但 Wi-Fi/证书失败时无限重连；AudioFocus 抢走后不释放，导航和电话全部静音；AEC 参数只在安静办公室测；隧道定位失效仍给即时转向；高温后只降低亮度不降编码；日志记录完整定位/音频/联系人；把“模拟器能显示”当成量产通过。

排查顺序是：先判断是否影响安全或隐私，必要时停止发布/停止实车测试；锁定构建与状态时间线；按连接、媒体、音频、模板、定位、热控分域排障；用最小改动修复并回归相邻场景；更新测试矩阵与评审规则。不要用关闭证书校验、禁用热保护、伪造车速/驻车或破解 Host 的方式“让问题消失”。

### 三、随身工具箱与老手组合口诀

- Android：Android Studio、Car App Library、Desktop Head Unit（DHU）、官方模板测试工具、`adb`、`Perfetto`、`logcat`。
- Apple：Xcode、CarPlay Simulator、Instruments、授权 Provisioning/Entitlement 管理。
- 国内合作：官方 HiCarKit/SDK、CarLife+ SDK、ICCOA/Carlink 与 OEM 交付工具、测试车机与证书管理平台。
- 通用：音频焦点/路由测试、网络故障注入、NMEA/GPS 模拟或合规测试数据、热与电量记录、脱敏日志流水线、SBOM/符号表归档。
- 口诀：先定驾驶状态，再选标准模板；蓝牙只做发现，媒体验字节与帧；焦点要能归还，定位要有置信；热控主动降级，实车副驾取证。

### 四、一招验真：带徒弟做跨平台演练

- 给徒弟一个“音乐 + 充电站导航”需求，要求在两个小时内涵盖：Android Auto 与 CarPlay 的入口及权限差异；一套领域模型与两条薄壳；列出一个行驶中禁用的功能及合规替代；画一遍蓝牙/配对到 Wi-Fi/TLS 重连状态；给出一个 Flow 检查结果与修复；说明高温、定位失锁和电话打断如何降级；列出实车测试安全负责人和脱敏要求。

评审者随机删除 WiFi、拒绝麦克风、触发 5 步限制并关闭 GPS，观察方案是否仍保持安全、可恢复、无敏感数据泄露。能做到这些，才算真正掌握车载互联投屏，而不是只会点亮一块屏。



### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`SDK`** | Software Development Kit | 软件开发工具包：打包好可直接调用的代码库与文档 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`CAN`** | Controller Area Network | 汽车和工业里抗干扰强、多设备共享的总线 |
| **`AAOS`** | Android Automotive OS | 直接跑在车机硬件上的车载 Android 系统 |
| **`RTSP`** | Real Time Streaming Protocol | 安防摄像头常用实时拉流协议 |
| **`TLS`** | Transport Layer Security | 传输层安全加密协议，给网络连接上锁（SSL 的现代版） |
| **`HEVC`** | High Efficiency Video Coding | 高效视频编码（H.265） |
| **`P95`** | 95th Percentile Latency | 95% 的请求都比它快，比平均值更能暴露卡顿 |
| **`DPI`** | Dots Per Inch | 鼠标灵敏度，或印刷/图像每英寸点数 |
| **`APK`** | Android Package | Android 应用安装包（`.apk`） |
| **`PCM`** | Pulse Code Modulation | 未压缩原始数字音频（最保真但体积大） |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`HMI`** | Human-Machine Interface | 工业设备上的触摸屏人机界面 |
| **`H.264`** | AVC / H.264 | 兼容性最好的通用视频编码 |


### 精通级毕业验收项目与交付标准（车载互联投屏开发：Android Auto / CarPlay / CarLife+ / HiCar（36 课 + 3 附录））

- **综合实战任务**：产出一条底层到上层的调试取证记录（编译产物、日志/抓包、权限策略与兼容性核验）。核心检验术语：`SDK`、`API`、`CAN`、`AAOS`。
- **安全与边界红线**：涉及刷机与车载系统务必在测试台架操作，严禁影响实车行车安全。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 换版本或异常断连时能凭日志证据迅速定位属于哪一层责任 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 跳层盲改源码碰运气，破坏 CTS/VTS 或安全启动边界 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
