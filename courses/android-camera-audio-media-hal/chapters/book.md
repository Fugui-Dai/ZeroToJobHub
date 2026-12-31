# Android Camera、Audio 与 Codec2 多媒体 HAL 实战（17 课 + 3 附录）


> 官方文档基线（核验 `2026-12-28`）：[AOSP Camera HAL3](https://source.android.com/docs/core/camera/camera3) · [Android Audio](https://source.android.com/docs/core/audio) · [Codec2](https://source.android.com/docs/media/codec2) · [SurfaceFlinger 与 HWC](https://source.android.com/docs/graphics)

> 安全与学习边界：摄像头、麦克风、录屏、位置与用户媒体内容只允许在自有或明确授权设备、测试素材与授权台架处理。不得绕过隐私指示、录音提示、权限或安全视频路径；调试日志必须脱敏，不得保存真实乘员影像、语音或密钥。涉及车辆倒车/环视时，任何测试都不得影响真实车辆驾驶。

多媒体问题之所以难，是数据要在摄像头传感器、ISP、HAL、Binder、共享缓冲区、音频混音器、编解码器、SurfaceFlinger、HWComposer 和屏幕之间多次换手。任何一个环节的格式、Stride、对齐、时间戳、Fence、路由或缓冲区所有权不对，都可能表现成绿屏、紫屏、无声、掉帧或口型不同步。

本课从一张全栈地图开始，逐步进入 Camera HAL3、AudioFlinger/AudioPolicy、Codec2 与零拷贝显示，最后用 dumpsys、Perfetto 和分层实验定位问题。

<!-- WIDGET:acm_media_lab -->

---

## 阶段一：零基础——建立摄像头、音频、编解码与显示的全栈地图（第 1–4 课）

### 第 1 课 `【零基础必修】` Android 多媒体全栈如何分工

把一次拍照或播放想成一条流水线：输入设备产生原始数据，HAL 把硬件能力变成标准接口，框架服务调度缓冲区与路由，应用只提交意图并接收结果。

先把核心机制拆开。

- Camera 走 CameraX/Camera2、CameraService、Camera HAL3、ISP/V4L2 与传感器，重点是请求、3A、流和帧元数据。
- Audio 走 AudioTrack/AAudio、AudioFlinger、AudioPolicyManager、Audio HAL/TinyALSA/DSP 与功放，重点是路由、混音、时钟与低延迟。
- Media 走 MediaCodec/Codec2、硬件编解码器、Gralloc/AHardwareBuffer、SurfaceFlinger 与 HWComposer，重点是格式、同步和零拷贝。
- 同一故障可能跨越四层，排障要先找出“原始数据在哪一层被改变或被丢弃”，而不是先改 UI。

落地时按下面的最小闭环执行。

1. 在纸上画出 Camera、Audio、Media、Display 四条链路，每条标出服务进程、HAL 和缓冲区类型。
2. 在模拟器记录 `dumpsys media.camera`、`dumpsys media.audio_flinger` 与 `dumpsys SurfaceFlinger` 的基本字段。
3. 从一段录制失败日志出发，把错误分别映射到采集、编码、合成或存储层。

> 工程红线与边界：不要用关闭权限、绕过隐私提示或模拟假影音数据来让界面看起来正常；生产必须尊重权限、隐私与安全视频边界。

这一阶段不要求先成为内核或认证专家，但必须养成“对象—动作—证据”的习惯。每遇到一个名词，都要问它在哪个进程或分区运行、输入和输出是什么、谁负责拒绝非法请求、失败时在哪条日志里留下可区分证据。把正常流程、边界输入和故意失败并排做一次，比反复背命令更能建立稳定理解；凡是只在 root、宽松模式或开发构建里成立的现象，都要单独标注限制，不能提前写成量产结论。

> 配图占位 `P-329`：传感器光线经 ISP、V4L2 与 Camera HAL3 多路流输出预览、拍照和录像（目标文件 `assets/illustrations/android-camera-audio-media-hal/01-camera-hal3-pipeline.webp`）

验收证据：提交四链路图、三份只读快照和一次跨层故障定位。 证据中还要写明目标分支、设备或模拟器、输入样本、关键参数、预期结果、实际结果、错误日志和回退方法。只看到命令没有报错不算完成，必须能解释结果为何出现、换一组边界输入会怎样、异常时如何停止扩散并恢复到已知良好状态。

> **主流开发工具 / IDE**：推荐使用 **Android Studio + CLion / VS Code**（C/C++/Java/Kotlin/AIDL/SEPolicy 联合编辑），**勿用系统记事本编写代码**。

### 第 2 课 CameraX、Camera2 与 CameraService 的边界等 2 个连续主题

#### 1. CameraX、Camera2 与 CameraService 的边界

CameraX 提供生命周期友好的高层用例，Camera2 暴露请求/会话/设备能力，CameraService 管理多应用访问与权限，Camera HAL3 才直接控制硬件。

先把核心机制拆开。

- CameraX 的预览、拍照、分析用例最终映射到 Camera2 请求与 Surface，不能把高层封装当独立于 HAL 的实现。
- CameraService 负责打开设备、仲裁多客户端、处理闪光灯/手电与权限隔离，应用不能直接访问 HAL 服务。
- 不同 Android 版本、厂商扩展和硬件等级决定能力，CameraCharacteristics 应是能力判断来源，不能写死分辨率或帧率。
- 应用关闭或切后台时，CameraService 可能因资源回收中止会话；生命周期与重开逻辑必须正确。

落地时按下面的最小闭环执行。

1. 用 CameraX 和 Camera2 各完成一次只读能力查询，比较暴露的硬件等级、流配置和元数据。
2. 在模拟器同时打开两个客户端，观察 CameraService 的抢占、拒绝或关闭日志。
3. 把用例层、Camera2 请求、Service 与 HAL 输出列成对应表。

> 工程红线与边界：不要绕过 CameraService 直连 camera provider 或伪造预览帧；摄像头访问必须经过权限、隐私指示和设备策略。

验收证据：提交能力字段、双客户端日志和四层映射表。 证据中还要写明目标分支、设备或模拟器、输入样本、关键参数、预期结果、实际结果、错误日志和回退方法。只看到命令没有报错不算完成，必须能解释结果为何出现、换一组边界输入会怎样、异常时如何停止扩散并恢复到已知良好状态。

#### 2. Camera HAL3 的 CaptureRequest、Result 与 Stream

Camera HAL3 把控制与数据分开：请求描述曝光、对焦、缩放和输出流，结果返回元数据与帧状态，像素数据写到不同输出流。一个请求可以同时服务预览、拍照和分析。

先把核心机制拆开。

- 输出流由宽高、格式、用途和缓冲区集合配置，HAL 要判断组合是否受硬件支持并返回可用最大流数。
- 请求可携带模板与帧号，结果包含 3A、时间戳、LENS/SCALER 等元数据；应用与 HAL 的时间基准必须一致。
- 多路流共享传感器帧时，重新处理、缩放和格式转换可能由 ISP 或 GPU 完成，不同组合会影响功耗与延迟。
- 结果中的状态、错误、Fence 和丢帧信息是定位问题的主要证据，不能只检查输出 Surface 是否有图像。

落地时按下面的最小闭环执行。

1. 为一个三流配置（预览、拍照、分析）列出格式、尺寸、使用方和最大吞吐预估。
2. 构造不支持的流组合，确认 configure_streams 明确报错而非静默换流。
3. 检查一次 CaptureResult 的帧号、时间戳、3A 状态与错误字段，和输出帧一一对应。

> 工程红线与边界：不要在未检查能力时启用高分辨率、高帧率或多流组合；超配会让 HAL 拒绝或造成过热、掉帧和安全功能失效。

验收证据：提交流配置表、拒绝日志和三流一次请求/结果对应记录。 证据中还要写明目标分支、设备或模拟器、输入样本、关键参数、预期结果、实际结果、错误日志和回退方法。只看到命令没有报错不算完成，必须能解释结果为何出现、换一组边界输入会怎样、异常时如何停止扩散并恢复到已知良好状态。

### 第 3 课 AudioTrack、AudioFlinger、AudioPolicy 与 Audio HAL等 2 个连续主题

#### 1. AudioTrack、AudioFlinger、AudioPolicy 与 Audio HAL

应用把 PCM 写入 AudioTrack，AudioFlinger 负责混音、重采样和共享线程，AudioPolicyManager 根据策略与设备状态决定路由，Audio HAL 把 PCM 送到内核或 DSP。

先把核心机制拆开。

- AudioTrack 有流类型、使用场景、采样率、通道掩码、格式与会话 ID，这些信息影响路由、音量和低延迟路径。
- AudioFlinger 以线程和 HAL 模块组织输出流，混音前会做重采样、音量与效果处理；硬件可能支持 direct/offload 路径。
- AudioPolicy 处理输入输出设备、路由、音区、焦点与电话等策略，同一 PCM 可能走不同 sink 或 DSP 通路。
- 播放线程欠载会产生 underrun，路由错误会无声，权限/焦点问题会暂停；日志必须先拆开这些现象。

落地时按下面的最小闭环执行。

1. 在模拟器播放一个已知正弦波，记录 AudioTrack 格式、AudioFlinger 线程与 policy 路由。
2. 切换扬声器与耳机输出，观察设备、路由和音频线程是否重建。
3. 制造缓冲不足，保存 underrun 日志并比较缓冲大小调整的效果。

> 工程红线与边界：不要用增大系统音量或绕过权限来判断路由问题；尊重音量上限、隐私、通话和车辆安全提示优先级。

验收证据：提交播放格式、线程/路由快照、切换日志与 underrun 对照。 证据中还要写明目标分支、设备或模拟器、输入样本、关键参数、预期结果、实际结果、错误日志和回退方法。只看到命令没有报错不算完成，必须能解释结果为何出现、换一组边界输入会怎样、异常时如何停止扩散并恢复到已知良好状态。

#### 2. MediaCodec、Codec2、Surface 与 HWC 的零拷贝路径

硬解的目标是让解码器把视频帧直接写入图形缓冲区，再由 SurfaceFlinger 合成送到显示硬件，中间尽量不复制到 CPU。Codec2 是较新的组件模型，但实际路径由设备与 Codec 实现决定。

先把核心机制拆开。

- MediaCodec 提供 configure/queueInput/queueOutput/release 生命周期，Surface 输出让解码帧进入图形缓冲体系。
- Codec2 组件分为输入/输出缓冲、参数、工作队列和同步点，厂商实现可与专用硬件或软件编解码器交互。
- Gralloc 分配图形缓冲区，AHardwareBuffer 描述跨进程共享的内存与格式，Fence 说明生产者何时写完、消费者何时可读。
- SurfaceFlinger 合成各层，HWComposer 把合成计划交给显示控制器；GPU 合成与设备合成的选择会影响功耗和延迟。

落地时按下面的最小闭环执行。

1. 用 MediaCodec 解码一段测试视频到 Surface，记录输入输出格式、时间戳与丢帧。
2. 对照 dumpsys SurfaceFlinger 与 codec 日志，确认帧从解码器到图层再到 HWC 的路径。
3. 把一次 CPU 拷贝改为 Surface 输出做对照，记录 CPU、内存带宽和帧率变化。

> 工程红线与边界：不得绕过安全解码、DRM/HDCP 或把受保护视频导出到普通缓冲区；测试素材和显示链路必须有合法授权。

> 配图占位 `P-331`：解码器写入共享缓冲区，经 SurfaceFlinger 图层合成和 HWComposer 直送屏幕的零拷贝链路（目标文件 `assets/illustrations/android-camera-audio-media-hal/03-gralloc-hwc-zero-copy.webp`）

验收证据：提交解码生命周期、Surface 路径快照、帧时间戳和一次零拷贝对照。 证据中还要写明目标分支、设备或模拟器、输入样本、关键参数、预期结果、实际结果、错误日志和回退方法。只看到命令没有报错不算完成，必须能解释结果为何出现、换一组边界输入会怎样、异常时如何停止扩散并恢复到已知良好状态。

### 第 4 课 `【零基础必修】` 像素格式、Stride、色域与音频格式基础

多媒体故障常藏在“宽度乘高度乘字节数”之外：每行可能有对齐填充，YUV 有平面和交织布局，RGB 有字节序，视频还要标明传输范围和色域。

先把核心机制拆开。

- 宽度是有效像素，Stride 是一行实际占用的字节或像素数，宽度不等于 Stride 会造成花屏和越界。
- YUV420 常见 NV12/NV21（共享 UV 交错）与 I420（三平面），U/V 顺序、平面高度与对齐必须严格匹配。
- RGB888/RGBA8888 的通道顺序与 alpha 预乘规则不同；BT.601/BT.709 与 limited/full range 不匹配会偏色或绿边。
- Audio 要记录采样率、位深、通道布局、交错方式和时间戳，重采样与时钟漂移会引起爆音和音画不同步。

落地时按下面的最小闭环执行。

1. 用互动实验室计算 1920×1080 NV12 在 64/128 对齐下的 Y 与 UV Stride、帧大小和缓冲数。
2. 对比同一帧按 NV12 与 I420 解释时的结果，指出 U/V 交换和平面布局错误。
3. 列出 BT.601/709 与 full/limited 的转换矩阵输入输出，构造一种偏色样本。

> 工程红线与边界：不要用临时填充、裁切或强制 GPU 转色来掩盖上游格式错误；格式契约违反会在不同分辨率和芯片上再次爆发。

| 格式 | 典型布局 | 常见坑 | 检查点 |
| --- | --- | --- | --- |
| NV12 | Y 平面 + UV 交错 | UV 宽高减半、奇偶高度 | stride、height alignment |
| NV21 | Y 平面 + VU 交错 | U/V 顺序写反 | format 枚举与厂商扩展 |
| I420 | Y/U/V 三平面 | 第二三平面偏移错 | plane count、offset |
| RGBA8888 | 4 字节像素 | 通道顺序/alpha | pixel format、premultiplied |
| PCM | 采样值按通道交错 | 通道掩码/位深错 | sample rate、channel mask |

验收证据：提交缓冲计算表、两种布局反例和色域/范围检查单。 证据中还要写明目标分支、设备或模拟器、输入样本、关键参数、预期结果、实际结果、错误日志和回退方法。只看到命令没有报错不算完成，必须能解释结果为何出现、换一组边界输入会怎样、异常时如何停止扩散并恢复到已知良好状态。

## 阶段二：入门——掌握摄像头会话、音频线程与编解码生命周期（第 5–8 课）

### 第 5 课 `【核心必学】` Camera open、configure_streams 与会话闭环

Camera HAL3 的生命周期从设备打开和静态能力开始，再配置输入输出流、创建请求队列并处理结果。任何一个阶段失败都要返回可诊断状态。

先把核心机制拆开。

- 打开设备时读取能力、供应商标签和默认请求模板；不同摄像头 ID 与物理镜头映射必须清楚。
- configure_streams 要原子地检查组合是否支持，失败不能留下半配置状态。
- 请求队列、结果队列和通知回调构成异步闭环，flush/close 必须处理在途请求和缓冲区。
- 应用切后台、设备被抢占或硬件断开时，服务要回收 session 并通过错误回调说明原因。

落地时按下面的最小闭环执行。

1. 列出一个预览+分析+拍照流程的 open/config/request/result/close 时序。
2. 构造不支持的流组合与中途 close，检查是否有在途请求泄漏或缓冲区未归还。
3. 保存 HAL 日志中 device status、stream config、notify 与 result frame number。

> 工程红线与边界：不要在异常时无限等待结果或复用已释放缓冲区；资源所有权必须在 flush/close 路径闭合。

进入接口和配置后，重点从“知道概念”转为“让契约闭合”。先冻结接口、实例、版本和权限方向，再写实现；每新增一个入口都同时准备合法调用、越权调用、参数越界和依赖未就绪四种验证。工具给出的 PASS 只能证明被执行的检查，不能替代对生成物、运行身份和真实服务状态的观察。任何排障都应从最小可复现输入开始，一次只改一个变量，并保留修改前后的差异。

```cpp
// 仅作 HAL3 调用形状示意，类型与签名以目标 AOSP 头文件为准
camera3_device_ops_t ops = {};
ops.configure_streams = demo_configure_streams;
ops.process_capture_request = demo_process_request;
// initialize/configure/process/flush 的错误必须可区分，不能返回模糊的 OK
```


验收证据：提交生命周期图、配置失败与中途关闭测试、资源归还计数。 证据中还要写明目标分支、设备或模拟器、输入样本、关键参数、预期结果、实际结果、错误日志和回退方法。只看到命令没有报错不算完成，必须能解释结果为何出现、换一组边界输入会怎样、异常时如何停止扩散并恢复到已知良好状态。

### 第 6 课 三路流资源仲裁：预览、拍照、录像与分析等 2 个连续主题

#### 1. 三路流资源仲裁：预览、拍照、录像与分析

手机或车机同时要预览、拍照、录像和算法分析，传感器与 ISP 资源有限。HAL 要明确最大流数、组合约束、帧率分配和动态切换规则。

先把核心机制拆开。

- 每个流都有格式、尺寸、最大帧率、usage 与消费者；高分辨率流会占用带宽、内存和 ISP 时隙。
- 动态添加或移除流时可能需要重配 session，应用应处理短暂停顿与正在进行的拍照。
- 多帧降噪、HDR、变焦与录像防抖会进一步增加处理预算，不能按单个预览流估算。
- 车辆环视或多摄像头场景还要考虑时序同步、温度降频和显示截止时间。

落地时按下面的最小闭环执行。

1. 列出各流尺寸、格式、帧率、缓冲数和用途，估算总像素吞吐与内存。
2. 按能力选择最大安全组合，并准备分辨率降级的明确策略。
3. 在高负载时动态移除可选分析流，验证预览/录像连续性不受影响。

> 工程红线与边界：不得为了开启高规格而超出 HAL 声明能力或忽略过热保护；倒车与安全影像不能被娱乐录像抢占。

验收证据：提交流资源表、能力拒绝证据与动态切换日志。 证据中还要写明目标分支、设备或模拟器、输入样本、关键参数、预期结果、实际结果、错误日志和回退方法。只看到命令没有报错不算完成，必须能解释结果为何出现、换一组边界输入会怎样、异常时如何停止扩散并恢复到已知良好状态。

#### 2. 3A、元数据、时间戳与 Fence

自动曝光、自动白平衡、自动对焦依靠传感器统计和控制算法闭环。HAL 返回的元数据和时间戳把像素帧与控制状态绑定，Fence 则协调跨进程缓冲区的读写。

先把核心机制拆开。

- 每个 CaptureResult 要能对应请求帧号，时间戳来源需与音频/显示或车辆信号统一基准。
- AE/AWB/AF 状态与锁定方式不同，应用不能只检查最终亮度；调试要记录控制模式、目标值和收敛状态。
- 缓冲区生产者写入完成时发出 Fence，消费者等待后再读；提前读取会出现随机花屏或旧帧。
- 丢帧、超时、Fence 未闭合和元数据跳变往往同时出现，定位时按帧号串联日志。

落地时按下面的最小闭环执行。

1. 为连续 30 帧记录请求号、结果号、曝光/增益、时间戳与 Fence 状态。
2. 故意延迟一个输出缓冲的 Fence，观察消费者是否等待而不是读取未完成帧。
3. 比较预览与拍照的 3A/时间戳差异，解释 HDR/多帧合成是否改变了对应关系。

> 工程红线与边界：不要让消费者忽略 Fence 或用固定 sleep 猜写入完成；并发与调度抖动下会出现难复现的花屏。

验收证据：提交逐帧关联表、延迟 Fence 实验和丢帧/超时的根因判断。 证据中还要写明目标分支、设备或模拟器、输入样本、关键参数、预期结果、实际结果、错误日志和回退方法。只看到命令没有报错不算完成，必须能解释结果为何出现、换一组边界输入会怎样、异常时如何停止扩散并恢复到已知良好状态。

### 第 7 课 AudioFlinger 线程、混音与重采样等 2 个连续主题

#### 1. AudioFlinger 线程、混音与重采样

AudioFlinger 把多个应用的音频流混到输出线程，并按硬件能力做格式、采样率和音量处理。正常播放要同时满足路由正确、缓冲不欠载、时钟稳定和权限/焦点允许。

先把核心机制拆开。

- mixer thread 的周期、缓冲区大小、HAL 输出格式和采样率决定延迟与功耗，低延迟不是只把 buffer 调小。
- 重采样会引入延迟和相位/质量取舍；多个流采用不同采样率时要观察 CPU 与误差。
- 音量、效果链、direct/offload 路径与硬件音量控制会改变 PCM 所处阶段。
- underrun 常见于线程调度、缓冲不足、I/O 抖动或 DSP 负载，需结合 trace 和音频 HAL 日志。

落地时按下面的最小闭环执行。

1. 在模拟器播放不同采样率的测试音，记录 mixer 线程格式、周期与重采样情况。
2. 对比 `dumpsys media.audio_flinger` 中活跃 track、输出线程与 HAL 状态。
3. 调小缓冲并制造 CPU 负载，观察 underrun、延迟与电池/CPU 的变化。

> 工程红线与边界：不要用无上限增大缓冲来掩盖调度问题，也不要在通话或安全提示期间强行抢路由；需要按场景策略处理。

验收证据：提交线程/格式快照、三组缓冲实验和延迟/欠载权衡。 证据中还要写明目标分支、设备或模拟器、输入样本、关键参数、预期结果、实际结果、错误日志和回退方法。只看到命令没有报错不算完成，必须能解释结果为何出现、换一组边界输入会怎样、异常时如何停止扩散并恢复到已知良好状态。

#### 2. AAudio 低延迟与音频时间戳

AAudio 为高性能应用提供直接路径，但低延迟依赖设备支持、性能模式、缓冲区与线程优先级，不能绕过 AudioPolicy 与 HAL 的约束。

先把核心机制拆开。

- 先查询设备支持的 performance mode、采样率、格式和 buffer capacity，再决定是否使用 MMAP/低延迟路径。
- 回调线程必须短小、无阻塞 I/O、无锁等待；日志和动态内存分配可能在关键路径造成 xrun。
- 音频时间戳与 `AudioTimestamp`/系统单调时钟对齐，才能和视频、车辆信号做同步。
- 失败回退到普通 AudioTrack 时应保留可检测状态，不能静默改变延迟承诺。

落地时按下面的最小闭环执行。

1. 用 AAudio 或 AudioTrack 的合法测试路径查询支持能力并记录实际帧率与延迟。
2. 在回调中仅写入缓冲并统计欠载，将日志移到非实时线程。
3. 构造高 CPU 负载，比较低延迟与普通路径的 xrun、延迟和稳定性。

> 工程红线与边界：不要在实时回调里打大量日志、访问网络或持锁；这会把低延迟变成随机卡顿。

验收证据：提交能力查询、回调耗时、xrun 与时钟对齐证据。 证据中还要写明目标分支、设备或模拟器、输入样本、关键参数、预期结果、实际结果、错误日志和回退方法。只看到命令没有报错不算完成，必须能解释结果为何出现、换一组边界输入会怎样、异常时如何停止扩散并恢复到已知良好状态。

### 第 8 课 `【核心必学】` MediaCodec/Codec2 配置、缓冲与释放

编码和解码器要按 MIME、尺寸、bitrate、profile、color format 和同步模式配置。输入与输出缓冲有超时、EOS、格式变化和错误状态，生命周期必须完整。

先把核心机制拆开。

- 配置前查询 CodecInfo 的支持 profile/level、宽高对齐、帧率与颜色格式，不能只按 MIME 判断。
- 异步模式下回调线程要处理输出格式变化、EOS、错误和 buffer 释放，避免主线程阻塞。
- 输入时间戳要单调且与帧内容匹配，B 帧/重排会改变输出顺序；音画同步不能用解码顺序代替展示时间。
- 停止与释放要清空在途缓冲、释放 Surface 和 codec 资源，处理 drm/secure 限制。

落地时按下面的最小闭环执行。

1. 解码一段已知帧数的视频，记录输入队列、输出帧号、时间戳和 EOS 收敛。
2. 故意输入错误格式/尺寸，确认配置失败可诊断且没有泄漏 codec 实例。
3. 循环创建释放 100 次，观察进程线程、native 内存与 Surface 引用是否稳定。

> 工程红线与边界：不要为“能播”而忽略 secure codec、DRM 或输出 Surface 所有权；不得把受保护帧复制到普通应用缓冲。

验收证据：提交支持查询、帧时间戳表、错误输入与循环释放资源记录。 证据中还要写明目标分支、设备或模拟器、输入样本、关键参数、预期结果、实际结果、错误日志和回退方法。只看到命令没有报错不算完成，必须能解释结果为何出现、换一组边界输入会怎样、异常时如何停止扩散并恢复到已知良好状态。

## 阶段三：进阶——深入 ISP/V4L2、音频 HAL 与图形缓冲区（第 9–11 课）

### 第 9 课 Sensor、MIPI、ISP 与 V4L2 数据链路等 2 个连续主题

#### 1. Sensor、MIPI、ISP 与 V4L2 数据链路

相机不是 HAL 直接“生成图像”。传感器经 MIPI 输出原始帧，ISP 做去噪、去马赛克、曝光、色彩和缩放，V4L2/厂商驱动提供缓冲与事件，HAL 再把多路结果交给框架。

先把核心机制拆开。

- 传感器模式、曝光/增益、帧长与读出时间决定最大帧率，分辨率切换可能改变视场和校准参数。
- MIPI 带宽、lane 配置、时钟与丢包会造成整帧错误或超时，不能只从上层缩略图判断。
- ISP 支持的处理模块与格式随芯片和固件变化，HAL 必须按实际能力配置。
- V4L2 的 buffer 队列、Fence/事件和格式协商要与 HAL3 的流与元数据对应。

落地时按下面的最小闭环执行。

1. 画出 Sensor→MIPI→ISP→V4L2→HAL3→Stream 的数据与元数据双路径。
2. 记录一种分辨率的模式、曝光范围、最大帧率与缓冲格式。
3. 在授权开发板切换分辨率/帧率，观察带宽、温度、延迟和丢帧变化。

> 工程红线与边界：不要在真实车辆或来源不明摄像头上尝试未知寄存器/固件；涉及驾驶员监控或隐私摄像头的调试必须遵守授权与隐私法规。

这一层的难点是跨越多个安全与升级边界。看到异常时，先把内核日志、框架日志、服务日志与调用参数放到同一条时间线上，再判断是对象标签、访问方向、版本匹配、线程阻塞还是生命周期错误。修复策略或 ABI 时，必须同时检查正常功能、拒绝路径、构建期 neverallow、兼容矩阵和发布构建差异；任何为了让日志消失而扩大权限、跳过检查或长期保持宽松模式的做法，都不属于工程修复。

验收证据：提交数据/元数据链路图、模式参数和授权台架切换结果。 证据中还要写明目标分支、设备或模拟器、输入样本、关键参数、预期结果、实际结果、错误日志和回退方法。只看到命令没有报错不算完成，必须能解释结果为何出现、换一组边界输入会怎样、异常时如何停止扩散并恢复到已知良好状态。

#### 2. Stride、对齐与 YUV 内存布局

一帧图像在内存中不是简单的 width×height。每行有 stride、Y/U/V 或 UV 平面有高度/偏移，硬件还常要求宽高向上对齐，计算错一个字节就会导致整行错位。

先把核心机制拆开。

- Row stride 可能大于有效宽度，UV 平面常按 2 行/2 列采样，奇偶高度和对齐规则由格式与硬件决定。
- NV12/NV21 的 UV 交错顺序、I420 的平面偏移、RGB 的通道顺序都要以图形缓冲区和 Codec 定义为准。
- 线性布局与私有压缩/瓦片布局不可混用；CPU 直读 GPU 私有布局会产生错误图像。
- 缓冲区尺寸要包含所有平面、对齐和可选 metadata，不能只按有效像素分配。

落地时按下面的最小闭环执行。

1. 用互动实验室输入宽高、格式和对齐，手算每平面 offset/size 与实际分配对比。
2. 用内存填充已知 Y/U/V 值，检查不同消费者解释后的颜色和 U/V 位置。
3. 故意把 stride 设回 width，复现花屏并记录越界/校验错误。

> 工程红线与边界：不要用 CPU 强制拉直私有布局来掩盖分配错误；跨硬件必须使用公开图形缓冲区契约和 Fence 同步。

验收证据：提交布局推导、填充样本和 stride 错误对照。 证据中还要写明目标分支、设备或模拟器、输入样本、关键参数、预期结果、实际结果、错误日志和回退方法。只看到命令没有报错不算完成，必须能解释结果为何出现、换一组边界输入会怎样、异常时如何停止扩散并恢复到已知良好状态。

### 第 10 课 BT.601/709、Full/Limited 与紫绿屏等 2 个连续主题

#### 1. BT.601/709、Full/Limited 与紫绿屏

YUV 到 RGB 需要正确的色域、传递函数和亮度范围。BT.601 与 BT.709 系数不同，full range 与 limited range 的 0–255/16–235 映射也不同，错配会表现为偏色、灰雾或绿紫边。

先把核心机制拆开。

- 视频通常带色彩空间/范围元数据，Surface、Codec、GPU shader 与显示 HAL 要一致解释。
- 只改 shader 的某个系数可能在一种内容正常、另一种偏色；应先确认输入 metadata 与输出显示模式。
- Chroma siting、YUV 采样与缩放顺序也会影响边缘颜色，不能把紫边全部归咎于色域。
- RGB 与 YUV 的 alpha/预乘也要在共享缓冲区契约中明确。

落地时按下面的最小闭环执行。

1. 用同一测试色条分别按 BT.601/709 和 full/limited 解码，记录颜色差异。
2. 检查 MediaFormat、Surface 与显示日志中的 color space/range 元数据。
3. 只改一个元数据或转换步骤，验证偏色是否按预期消除且无误伤。

> 工程红线与边界：不要通过整体调色或强制 shader 常量掩盖元数据不一致；错误会在 HDR、不同内容和不同屏幕扩散。

验收证据：提交四种组合对照、元数据证据与最小修复。 证据中还要写明目标分支、设备或模拟器、输入样本、关键参数、预期结果、实际结果、错误日志和回退方法。只看到命令没有报错不算完成，必须能解释结果为何出现、换一组边界输入会怎样、异常时如何停止扩散并恢复到已知良好状态。

#### 2. Gralloc、AHardwareBuffer 与跨进程共享

图形缓冲区要在相机、编解码器、GPU、SurfaceFlinger 和显示控制器之间传递。Gralloc 分配与描述内存，AHardwareBuffer 提供稳定的跨进程句柄，usage、格式和同步决定谁能访问。

先把核心机制拆开。

- Usage flags 决定 CPU/GPU/相机/视频/显示可如何使用缓冲区，错误 usage 会导致拒绝映射或性能退化。
- 尺寸、格式、层级、采样与 Fence 组成缓冲区契约；消费者不能假设布局是线性。
- 共享句柄要有明确所有权和关闭责任，Binder 死亡或 Surface 销毁时不能悬挂引用。
- 测试应覆盖分配失败、尺寸过大、格式不支持、多消费者并发和设备丢失。

落地时按下面的最小闭环执行。

1. 列出一次预览到显示链路中各组件对缓冲区的格式、usage 和同步需求。
2. 在模拟器检查分配尺寸/usage 拒绝与 Fence 等待日志。
3. 让两个消费者共享一帧，验证未完成写入前不会读到半帧。

> 工程红线与边界：不得用 CPU 可读私有格式绕过 usage 或安全约束，也不要把未同步的缓冲区跨进程传递。

验收证据：提交缓冲区契约表、拒绝样本和共享 Fence 实验。 证据中还要写明目标分支、设备或模拟器、输入样本、关键参数、预期结果、实际结果、错误日志和回退方法。只看到命令没有报错不算完成，必须能解释结果为何出现、换一组边界输入会怎样、异常时如何停止扩散并恢复到已知良好状态。

### 第 11 课 SurfaceFlinger、HWC 与帧节奏等 2 个连续主题

#### 1. SurfaceFlinger、HWC 与帧节奏

SurfaceFlinger 收集各应用图层，决定 GPU 或显示控制器合成，并把显示帧交给 HWComposer。掉帧可能来自应用错过 vsync、合成过载、带宽不足、显示 HAL 超时或温控降频。

先把核心机制拆开。

- VSync 是显示节奏基准，应用提交、SF 合成和 HWC present 各有截止时间，任何一段超时都会掉帧。
- Overlay/device composition 能省 GPU 功耗与带宽，但受图层格式、缩放和硬件能力约束。
- 显存/内存带宽、分辨率、HDR 与多屏输出会放大合成压力，不能只看 CPU。
- Perfetto 能把应用帧、SF、HWC、GPU 与显示事件放到同一时间线，定位真实瓶颈。

落地时按下面的最小闭环执行。

1. 抓取一段滚动/视频播放 trace，标出 app frame、SF composite 与 display present 时间。
2. 改变一个图层格式或数量，观察 HWC composition 类型和掉帧变化。
3. 用 dumpsys SurfaceFlinger 记录显示模式、刷新率、图层和 HWC 状态。

> 工程红线与边界：不要通过关闭显示保护、降低必要刷新率或隐藏掉帧日志来伪造流畅度；关键安全画面必须满足截止时间。

验收证据：提交 trace 时间线、HWC 快照和一次最小合成优化对照。 证据中还要写明目标分支、设备或模拟器、输入样本、关键参数、预期结果、实际结果、错误日志和回退方法。只看到命令没有报错不算完成，必须能解释结果为何出现、换一组边界输入会怎样、异常时如何停止扩散并恢复到已知良好状态。

#### 2. TinyALSA、PCM、MMAP 与车载多音区路由

Audio HAL 在 Linux/车机上常通过 TinyALSA 或厂商封装配置 PCM 设备、混音控件和 DSP 路由。多音区则在同一声卡上选择不同 PCM、通道、DSP 虚拟设备和功放区域。

先把核心机制拆开。

- PCM 的 period、buffer size、采样率与格式影响延迟/xrun；hw_params 不支持时必须明确拒绝或走转换路径。
- Mixer controls 控制通路、增益、静音和 DSP 输入源，名称与拓扑依 BSP 而定，不能跨芯片照抄。
- 多音区需要 zone/device/通道映射与 AudioPolicy 一致，DSP 内的混音和限幅也要纳入时序。
- 音频路由切换要处理 pop/click、静音淡入淡出和通话/报警优先级。

落地时按下面的最小闭环执行。

1. 记录一个 PCM 的 card/device、period、buffer、rate、format 与 mixer 路径。
2. 在授权台架切换两个输出区，保存 AudioPolicy、HAL 与 DSP 路由日志。
3. 构造 PCM 参数不支持，确认上层得到明确错误或受控降级。

> 工程红线与边界：不要把警示音、通话和娱乐音简单全混到同一路；车辆安全提示必须具有独立且可验证的优先级和可闻性。

> 配图占位 `P-330`：多应用音轨经 AudioPolicy 路由、AudioFlinger 混音、Audio HAL 到扬声器的完整路径（目标文件 `assets/illustrations/android-camera-audio-media-hal/02-audioflinger-tinyalsa-path.webp`）

验收证据：提交 PCM 参数、路由拓扑与切换/拒绝日志，区分模拟器与授权硬件验证。 证据中还要写明目标分支、设备或模拟器、输入样本、关键参数、预期结果、实际结果、错误日志和回退方法。只看到命令没有报错不算完成，必须能解释结果为何出现、换一组边界输入会怎样、异常时如何停止扩散并恢复到已知良好状态。

## 阶段四：深入——用 dumpsys、日志与性能工具拆解故障（第 12–14 课）

### 第 12 课 dumpsys media.camera 与 camera provider 定位等 2 个连续主题

#### 1. dumpsys media.camera 与 camera provider 定位

Camera 故障先确认设备是否打开、流是否配置、请求是否进入结果队列，以及 provider 是否报告错误。dumpsys 与 logcat 要配合帧号和 session 看。

先把核心机制拆开。

- `dumpsys media.camera` 的字段随版本变化，关注客户端的 device/session/stream、状态和冲突信息。
- Camera provider 日志应包含设备状态、错误码、stream config 与 notify；不同厂商日志格式不同。
- 摄像头被占用、权限拒绝、HAL configure 失败和帧超时是不同层，不能统一显示“相机不可用”。
- 复现要固定相机 ID、分辨率、格式、帧率、前后台状态与其他消费者。

落地时按下面的最小闭环执行。

1. 在模拟器打开相机前后各保存一份 dumpsys，比较新增客户端与流配置。
2. 制造一次流配置失败，保存应用错误、CameraService 日志与 provider 日志。
3. 从帧号和时间戳确认请求是否进入管道以及第一帧在哪层消失。

> 工程红线与边界：不得在未授权设备上开启摄像头或采集真实环境；日志导出前脱敏，不保存乘员影像与位置信息。

端到端交付要求把静态文件与运行时事实对齐。接口文件、生成目标、init、VINTF、SELinux 上下文、服务身份、策略和测试必须能逐一对应；只缺一项时，也要让系统明确失败而不是悄悄降级。排障要有时间顺序：服务何时注册、进程何时完成域转换、硬件何时就绪、客户端何时调用、错误在哪层被转换。修复后不仅验证成功请求，还要确认越权与故障输入仍被正确拒绝，并说明回滚会恢复哪些构建产物和策略。

验收证据：提交前后快照、配置失败三层日志和帧号时间线。 证据中还要写明目标分支、设备或模拟器、输入样本、关键参数、预期结果、实际结果、错误日志和回退方法。只看到命令没有报错不算完成，必须能解释结果为何出现、换一组边界输入会怎样、异常时如何停止扩散并恢复到已知良好状态。

#### 2. dumpsys media.audio_flinger 与 audio_policy

无声问题先分辨“播放线程没数据、路由错了、HAL PCM 没打开、DSP 静音还是功放没电”。两个 dumpsys 分别给出线程/track 与设备/路由/策略证据。

先把核心机制拆开。

- AudioFlinger 关注输出线程、采样率/格式、活跃 track、underrun、HAL handle 与 effect。
- AudioPolicy 关注输出设备、输入设备、routing strategy、音量组、焦点与通话状态。
- `dumpsys audio` 可补充焦点、媒体会话和音量信息，但与 flinger 的时间点要一致。
- 日志里出现 PCM 打开成功不代表功放使能，出现 track active 也不代表路由可闻。

落地时按下面的最小闭环执行。

1. 播放测试音前后保存 flinger/policy/audio 三份快照，定位活跃 track 与输出设备。
2. 切换路由并观察线程重建、设备状态和 HAL 日志。
3. 注入静音/无设备条件，验证上层状态和错误可见，而不是只检查 UI 图标。

> 工程红线与边界：不要通过提高最大音量或绕过 AudioPolicy 强行路由；安全提示、隐私和通话状态必须被尊重。

验收证据：提交三份快照、路由变化和无声分层判断。 证据中还要写明目标分支、设备或模拟器、输入样本、关键参数、预期结果、实际结果、错误日志和回退方法。只看到命令没有报错不算完成，必须能解释结果为何出现、换一组边界输入会怎样、异常时如何停止扩散并恢复到已知良好状态。

### 第 13 课 SurfaceFlinger、Codec 与图形缓冲日志等 2 个连续主题

#### 1. SurfaceFlinger、Codec 与图形缓冲日志

绿屏、黑屏、花屏和掉帧可能来自解码格式、缓冲区布局、Fence、合成或显示 HAL。日志要按帧号和 BufferQueue 状态串联，而不是只看一张截图。

先把核心机制拆开。

- Codec 日志关注 MIME、profile、尺寸、color format、queue/dequeue、EOS、error 与 output format change。
- SurfaceFlinger 关注图层 buffer 数量、acquire/release Fence、合成类型、丢帧与显示模式。
- 花屏若是某些帧、某些设备或某些分辨率出现，要优先查 stride/布局/Fence；全屏纯色则查格式或内容路径。
- 帧率下降要区分解码慢、GPU 合成慢、显示提交慢或应用没有提交新帧。

落地时按下面的最小闭环执行。

1. 用 Perfetto 记录播放/滚动，导出关键帧的 codec queue、BufferQueue 与 SF present 时间。
2. 触发一次格式不支持，保存 codec 错误与 Surface 释放行为。
3. 对比硬解 Surface 与软件渲染一帧的 CPU 时间和内存带宽，证明瓶颈。

> 工程红线与边界：不得绕开 secure decoder 或受保护显示路径导出画面；排障截图与 trace 要遵守版权和隐私授权。

验收证据：提交逐帧时间线、格式错误与两种渲染路径的量化对照。 证据中还要写明目标分支、设备或模拟器、输入样本、关键参数、预期结果、实际结果、错误日志和回退方法。只看到命令没有报错不算完成，必须能解释结果为何出现、换一组边界输入会怎样、异常时如何停止扩散并恢复到已知良好状态。

#### 2. 无声、破音与 underrun 的分层排障

音频故障按数据流顺序排查：应用是否写 PCM、track 是否活跃、混音线程是否运行、HAL 是否打开 PCM、路由/音量/焦点是否允许、DSP/功放是否工作。

先把核心机制拆开。

- 应用层先核对格式、时间戳、buffer 大小与写入线程；不要用非实时回调打日志。
- 系统层检查 focus、phone state、routing strategy、设备连接和 volume group。
- HAL 层检查 PCM period/buffer、hw_params、xrun、mixer controls 与 DSP 状态。
- 破音还可能是采样率/位深、增益级联、限幅或硬件削波，需分段用已知幅度正弦波测量。

落地时按下面的最小闭环执行。

1. 对同一测试音分别制造应用不写、focus 拒绝、错误路由与 HAL 参数失败。
2. 保存每种情况下的 flinger/policy 日志和预期音量/PCM 状态。
3. 只修一个层并用同一音频文件复测，确认无声变为可闻且无新 xrun。

> 工程红线与边界：不要用满增益测试长时间驱动未知功放；控制电平并保护听力，汽车台架还需防误触发车辆警报。

验收证据：提交四类故障对照、测试电平边界和单层修复结果。 证据中还要写明目标分支、设备或模拟器、输入样本、关键参数、预期结果、实际结果、错误日志和回退方法。只看到命令没有报错不算完成，必须能解释结果为何出现、换一组边界输入会怎样、异常时如何停止扩散并恢复到已知良好状态。

### 第 14 课 绿屏、紫屏、花屏与绿边的定位顺序等 2 个连续主题

#### 1. 绿屏、紫屏、花屏与绿边的定位顺序

颜色异常先分清全屏纯绿/紫、局部花屏、边缘绿线和偶发闪烁。它们的根因分别偏向格式/平面、stride/对齐、色域范围和 Fence/时序，定位方法不同。

先把核心机制拆开。

- 全屏纯绿常见 YUV 格式不被消费者支持或 Y/UV 值缺失；纯紫常见 RGB 通道/平面错位。
- 逐行错位和斜纹多为 stride/宽度不匹配或高度对齐错；偶发闪屏多为 Fence、过期缓冲或错误重配置。
- 绿边与色块可能是 BT.601/709、full/limited、chroma siting 或缩放顺序错误。
- 先固定分辨率/帧率/格式做最小复现，再用已知渐变色块区分布局与色彩转换。

落地时按下面的最小闭环执行。

1. 准备纯色、行渐变、棋盘格和自然测试图，轮流经过同一链路。
2. 用互动实验室估算 stride 与平面偏移，并和实际 buffer 描述对照。
3. 逐项修复 format、stride、color metadata 或 Fence，每次只改一项并记录画面。

> 工程红线与边界：不要用 shader 调色、裁边或降低分辨率掩盖布局错误；这些补丁会破坏正确内容和其他分辨率。

验收证据：提交图案测试、缓冲区字段和单变量修复对照。 证据中还要写明目标分支、设备或模拟器、输入样本、关键参数、预期结果、实际结果、错误日志和回退方法。只看到命令没有报错不算完成，必须能解释结果为何出现、换一组边界输入会怎样、异常时如何停止扩散并恢复到已知良好状态。

#### 2. 掉帧、卡顿与音画不同步的性能分析

性能问题要把采集、编码、解码、合成、显示和音频时钟放到同一时间线。平均帧率正常也可能存在尖刺、抖动和音画漂移，用户感知通常来自 P99 与截止时间。

先把核心机制拆开。

- 先定义帧预算与截止时间，再记录每个阶段排队、处理、等待 Fence 和呈现耗时。
- CPU/GPU 频率、温度、内存带宽、I/O 与锁竞争会影响稳态，短时压测容易漏掉降频后的故障。
- 音画同步要区分视频展示时间戳与音频硬件时钟，允许的偏差由产品场景决定。
- 优化前后用相同场景、至少多次运行和 P50/P95/P99，不能只报最好平均帧率。

落地时按下面的最小闭环执行。

1. 用 Perfetto 抓取 30 秒场景，标出一个长帧的所有阶段。
2. 在热控前、中、后各记录帧时间与频率，验证是否由降频造成。
3. 调整一个缓冲/合成策略并复测分布，说明延迟与功耗取舍。

> 工程红线与边界：不得关闭热保护、拉满所有频率或无限增大缓冲来伪造流畅；安全与热稳定优先。

验收证据：提交分阶段帧表、P50/P95/P99、热状态和一项目标明确的优化。 证据中还要写明目标分支、设备或模拟器、输入样本、关键参数、预期结果、实际结果、错误日志和回退方法。只看到命令没有报错不算完成，必须能解释结果为何出现、换一组边界输入会怎样、异常时如何停止扩散并恢复到已知良好状态。

## 阶段五：精通——面向车辆与多屏多音区的多媒体架构验收（第 15–17 课）

### 第 15 课 多摄像头与车辆环视集成等 2 个连续主题

#### 1. 多摄像头与车辆环视集成

车辆环视/RVC 要把多个摄像头同步、畸变校正、拼接与显示截止时间一起设计。任何单摄像头延迟、时间戳漂移或资源抢占都可能让驾驶员看到错误或过时画面。

先把核心机制拆开。

- 多路传感器需要统一时间基准和触发/同步策略，拼接口的畸变与标定参数随安装位置变化。
- 倒车/环视优先级高于娱乐视频，必须预留带宽、内存、GPU/DSP 与显示通路。
- 低温、高温、启动中和休眠唤醒后的首帧要求不同，不能只用稳态帧率验收。
- 画面超时、某路缺失或摄像头被遮挡要有明确降级标识，不能拼出误导性的完整画面。

落地时按下面的最小闭环执行。

1. 画出四摄像头到拼接、GPU/DSP、Surface 与显示的资源和时序图。
2. 在授权台架模拟一路延迟/断开，确认系统显示明确降级且不影响其他路。
3. 记录冷启到首帧、各路时间戳差、温度与带宽，和产品截止时间对比。

> 工程红线与边界：不得在真实车辆行驶中做摄像头或显示注入；所有车辆集成测试限于模拟器、授权台架和车厂安全流程。

架构级判断要把当前问题外推到升级、多产品、故障恢复和攻击面。先写清能力边界、失败语义、版本组合、线程与资源所有权，再决定接口和服务拆分；任何只服务演示的调试入口、宽泛权限或硬编码设备假设都应在上线前删除。认证与事故处理以可复现证据为准：构建指纹、原始日志、定向复现、单变量差异和回归结果缺一不可；无法在真实硬件验证的部分必须诚实标明，不能用推断替代量产证据。

验收证据：提交资源时序图、缺失一路的降级证据和首帧/同步数据。 证据中还要写明目标分支、设备或模拟器、输入样本、关键参数、预期结果、实际结果、错误日志和回退方法。只看到命令没有报错不算完成，必须能解释结果为何出现、换一组边界输入会怎样、异常时如何停止扩散并恢复到已知良好状态。

#### 2. 多音区与 DSP/功放路由设计

多音区不是把一个 PCM 分成多个音量条。音频策略、Audio HAL、DSP 混合矩阵、通道映射和功放区都要共同表达每个座位区能听到什么、何时被 duck/mute。

先把核心机制拆开。

- 主驾导航、副驾娱乐、后排媒体、电话与安全提示需要独立 zone 和优先级，安全提示不能依赖娱乐音量。
- DSP 可做混音、均衡、限幅、回声消除与通道路由，但参数和延迟要可观测，不能成为黑盒。
- 焦点变化要生成可追踪的 duck/mute/pause 决策，软件音量和硬件音量不能重复衰减。
- 测试包含zone切换、设备断开、提示并发、极端温度与静音恢复，避免爆音和不可闻。

落地时按下面的最小闭环执行。

1. 列出一个四座多音区的输入源、zone、PCM/通道、DSP 输出与功放映射。
2. 同时播放娱乐与安全提示，验证提示可闻、娱乐按策略压低且不阻塞其他区。
3. 制造 zone 内功放断开，确认系统检测并只降级该区。

> 工程红线与边界：不要把安全提示与娱乐混成不可独立控制的同一路，也不得绕过限幅测试高增益损坏功放或听力。

验收证据：提交路由表、并发音频场景和断连/温度降级结果。 证据中还要写明目标分支、设备或模拟器、输入样本、关键参数、预期结果、实际结果、错误日志和回退方法。只看到命令没有报错不算完成，必须能解释结果为何出现、换一组边界输入会怎样、异常时如何停止扩散并恢复到已知良好状态。

### 第 16 课 硬件编解码、HDR 与安全视频边界等 2 个连续主题

#### 1. 硬件编解码、HDR 与安全视频边界

高级视频要同时满足格式/profile/level、色域/HDR、码率、内存带宽、secure path 与显示能力。只确认“能硬解”远不足以量产。

先把核心机制拆开。

- Codec2/硬件编码器支持能力要与内容 profile、level、分辨率、帧率和颜色格式逐项匹配。
- HDR 需要内容元数据、解码、GPU/显示 tone mapping 与屏幕能力一致，不能只在 UI 上调亮度。
- 受保护内容必须走授权 secure decoder、受保护缓冲区与显示链路；普通调试导出可能违反版权与安全要求。
- 并发多路解码、多屏输出与相机预览会共享带宽，需最坏组合而非单任务测试。

落地时按下面的最小闭环执行。

1. 为目标内容列出 codec profile/level、色域、码率、buffer usage 与显示 capabilities。
2. 构造不支持 HDR/profile 的内容，确认系统拒绝或受控转码而不是输出错色。
3. 在授权内容上验证 secure path 不可被普通 Surface 截取，并检查错误日志不泄露内容密钥。

> 工程红线与边界：严禁绕过 DRM/HDCP、导出受保护帧或在日志中保存密钥；仅使用合法授权测试内容。

验收证据：提交能力矩阵、拒绝/降级证据和 secure path 合规检查。 证据中还要写明目标分支、设备或模拟器、输入样本、关键参数、预期结果、实际结果、错误日志和回退方法。只看到命令没有报错不算完成，必须能解释结果为何出现、换一组边界输入会怎样、异常时如何停止扩散并恢复到已知良好状态。

#### 2. CTS/VTS 媒体测试与兼容性门禁

Camera/Audio/Media 的 CTS/VTS 模块覆盖格式、能力、HAL 接口、权限和性能边界。认证失败要先定位是能力声明、HAL 实现、SELinux、图形缓冲还是测试环境问题。

先把核心机制拆开。

- 测试必须在固定构建、设备、温度和存储状态下运行，并保存模块名、失败用例与原始日志。
- 能力声明若超出实现，会先通过静态查询却在测试组合中失败；应回到 HAL3/Audio/Codec2 能力接口。
- 并发相机、音频路由、视频解码和多屏输出适合作为压力回归，不只看单模块 PASS。
- 合法测试媒体、权限和隐私指示必须打开；关闭安全路径获得 PASS 不算通过。

落地时按下面的最小闭环执行。

1. 选择一个媒体 VTS/CTS 失败，映射到能力声明、HAL 配置、权限或格式实现。
2. 用最小复现工程重复失败，再修复单个契约并重跑定向模块。
3. 在 user 构建复验关键子集，确保不是 userdebug 才通过。

> 工程红线与边界：不得修改测试 APK、跳过失败模块或伪造能力来获得认证结果；结果必须来自真实套件与可回滚构建。

验收证据：提交失败模块证据、最小复现、修复差异和 user 构建定向结果。 证据中还要写明目标分支、设备或模拟器、输入样本、关键参数、预期结果、实际结果、错误日志和回退方法。只看到命令没有报错不算完成，必须能解释结果为何出现、换一组边界输入会怎样、异常时如何停止扩散并恢复到已知良好状态。

### 第 17 课 综合案例：倒车影像冷启绿屏且无声等 2 个连续主题

#### 1. 综合案例：倒车影像冷启绿屏且无声

设想车辆从休眠被倒车信号唤醒：需要 2 秒内显示后摄并输出提示音。当前表现为首帧绿屏、提示音缺失、3 秒后恢复。请从摄像头、显示、音频、调度和权限五条线定位。

先把核心机制拆开。

- 绿屏可能是相机缓冲尚未写入就被显示消费，或格式/stride 与早期显示路径不一致；先查 Fence 和时间戳。
- 提示音缺失可能是早期 zone/功放未就绪、焦点被娱乐占用、AudioPolicy 路由或 DSP 初始化超时。
- 冷启早期资源竞争会放大超时，安全显示不应等待无关娱乐服务，但也不能绕过权限和校验。
- 修复后必须验证 2 秒截止时间、无过时帧、提示可闻、休眠唤醒多次稳定和断开摄像头的降级标识。

落地时按下面的最小闭环执行。

1. 在同一时间轴标出倒车信号、相机上电、首帧 Fence、Surface 切换、Audio HAL ready 与提示播放。
2. 先修最早的 Fence/格式错误，再单独修路由，避免同时改相机和音频后无法归因。
3. 重复休眠唤醒与低温场景，记录 P99 首帧和提示延迟。

> 工程红线与边界：不得为了 2 秒指标显示未完成帧、假倒车画面或关闭提示；涉及车辆时必须按车厂安全流程验证。

验收证据：提交统一时间轴、两处根因、单变量修复与多次冷启分布。 证据中还要写明目标分支、设备或模拟器、输入样本、关键参数、预期结果、实际结果、错误日志和回退方法。只看到命令没有报错不算完成，必须能解释结果为何出现、换一组边界输入会怎样、异常时如何停止扩散并恢复到已知良好状态。

#### 2. 多媒体 HAL 工程师面试

面试要能把格式、缓冲、Fence、时间戳、路由和性能串起来，而不是只背 API 名称。回答要能现场解释一个花屏或无声案例。

先把核心机制拆开。

- Camera 题覆盖 Camera2/CameraService/HAL3、Request/Result、多流、3A 与时间戳。
- Audio 题覆盖 AudioTrack/AAudio、AudioFlinger、AudioPolicy、HAL/TinyALSA、延迟和路由。
- Media/显示题覆盖 Codec2、MediaCodec、Gralloc/AHardwareBuffer、Fence、SurfaceFlinger 与 HWC。
- 性能题要用 trace 指标与 P99/截止时间说话，并说明安全、热控和功耗取舍。

落地时按下面的最小闭环执行。

1. 画 Camera HAL3 与 Audio 两条完整链路，各标出三个常见失败点。
2. 口述 NV12 1080p 在 128 对齐下的缓冲计算与绿屏排查顺序。
3. 用两分钟说明一个无声音频案例，从 track、路由、HAL 到功放逐层排除。

> 工程红线与边界：不要虚构硬件验证或量产指标；未经验证的推断要明确标为假设并给出实验。

验收证据：提交两条链路图、两个故障案例和一份未验证风险表。 证据中还要写明目标分支、设备或模拟器、输入样本、关键参数、预期结果、实际结果、错误日志和回退方法。只看到命令没有报错不算完成，必须能解释结果为何出现、换一组边界输入会怎样、异常时如何停止扩散并恢复到已知良好状态。

##### 毕业最小交付（1 个能拿出手的作品）

**做什么**：先在主机模拟 Camera、Audio 与编码帧的有界缓冲和音画时间戳，再给出 Android NDK 中 `AHardwareBuffer` 队列归属与释放骨架；真机 Camera2/Codec2 链路只做明确标注的板端验收。

**Lv1｜零基础最小版（JDK 17 主机验证；本机可实跑，非 Android 真机 HAL）**

1. **建目录与最低版本**：安装 JDK 17，确认 `javac -version` 与 `java -version`。执行：
   - Windows PowerShell：`New-Item -ItemType Directory -Force media-gate; Set-Location media-gate`
   - macOS/Linux：`mkdir -p media-gate && cd media-gate`
2. **写入完整代码**：保存为 `AvFrameGate.java`，用 10 轮、每轮 300 帧验证时间戳单调、队列上限、音画偏差与关闭归零：

```java
import java.util.ArrayDeque;
public class AvFrameGate {
    record Frame(int index, long videoPtsMs, long audioPtsMs) {}
    static class Gate {
        private static int alive;
        private final ArrayDeque<Frame> queue = new ArrayDeque<>();
        private final int capacity;
        private int accepted;
        private int dropped;
        private long maxDriftMs;
        private boolean closed;
        Gate(int capacity) {
            this.capacity = capacity;
            alive++;
        }
        void offer(Frame frame, long nowMs) {
            if (closed) throw new IllegalStateException("E_QUEUE_CLOSED");
            long drift = Math.abs(frame.videoPtsMs() - frame.audioPtsMs());
            maxDriftMs = Math.max(maxDriftMs, drift);
            // 队列满或帧已滞后 100ms 才丢最旧帧，正常 30fps 流不应丢帧。
            if (queue.size() == capacity || nowMs - frame.videoPtsMs() > 100) {
                queue.pollFirst();
                dropped++;
            }
            queue.addLast(frame);
            accepted++;
        }
        void drain() {
            while (!queue.isEmpty()) queue.pollFirst();
        }
        void close() {
            if (closed) return;
            queue.clear();
            closed = true;
            alive--;
        }

        static int aliveCount() { return alive; }
    }

    public static void main(String[] args) {
        int total = 0;
        int dropped = 0;
        long maxDrift = 0;
        for (int run = 0; run < 10; run++) {
            Gate gate = new Gate(300);
            for (int i = 0; i < 300; i++) {
                long pts = i * 1000L / 30;
                long audio = pts + (i % 2 == 0 ? 0 : 20);
                gate.offer(new Frame(i, pts, audio), pts + 16);
            }
            total += gate.accepted;
            dropped += gate.dropped;
            maxDrift = Math.max(maxDrift, gate.maxDriftMs);
            gate.drain();
            gate.close();
        }
        // 关闭后必须读到真实的实例计数，不能用硬编码 0 伪造资源释放通过。
        int alive = Gate.aliveCount();
        if (alive != 0) throw new IllegalStateException("E_LEAK:" + alive);
        System.out.printf("runs=10 frames=%d dropped=%d maxDrift=%dms alive=%d%n",
                total, dropped, maxDrift, alive);
    }
}
```

3. **运行命令与预期输出**：执行 `javac -encoding UTF-8 AvFrameGate.java && java AvFrameGate`，预期输出：
`runs=10 frames=3000 dropped=0 maxDrift=20ms alive=0`
4. **真实报错与修法**：若关闭页面后异步回调继续入队，会看到 `IllegalStateException: E_QUEUE_CLOSED`；修法是一行在 Activity/Service 停止时先取消相机和编码回调，再关闭队列并释放缓冲，绝不让回调晚于释放。

**Lv2｜进阶升级（Android NDK 有界帧队列 + 缓冲归属 + 分层目录）**

目录树（≤72 列）：
```text
camera-output/
├── app/src/main/{kotlin,res}/
├── hal/src/{camera,audio,codec}/
├── native/include/FrameQueue.h
├── native/src/{camera_bridge,audio_bridge,codec_bridge}.cpp
├── tracing/{perfetto,metrics}/
├── evidence/{av-sync.json,dumpsys.txt}
└── docs/{thread-ownership.md,trace-spec.md}
```

在 `native/include/FrameQueue.h` 增加 37 行 C++17，以容量上限和显式 release 管理 `AHardwareBuffer`：
```cpp
#include <android/hardware_buffer.h>
#include <cstdint>
#include <deque>
#include <mutex>

class FrameQueue {
 public:
  explicit FrameQueue(size_t capacity) : capacity_(capacity) {}
  ~FrameQueue() { close(); }

  bool push(AHardwareBuffer* buffer, int64_t ptsMs) {
    std::lock_guard<std::mutex> lock(mutex_);
    if (closed_) return false;
    // 超容量先释放最旧帧，避免 Camera/Codec 背压拖爆内存。
    if (frames_.size() >= capacity_) releaseFront();
    frames_.push_back({buffer, ptsMs});
    return true;
  }

  void close() {
    std::lock_guard<std::mutex> lock(mutex_);
    closed_ = true;
    while (!frames_.empty()) releaseFront();
  }

 private:
  struct Frame { AHardwareBuffer* buffer; int64_t ptsMs; };
  void releaseFront() {
    // 只有队列拥有者能 release，Result/Fence 回调不能重复归还。
    if (frames_.front().buffer != nullptr) AHardwareBuffer_release(frames_.front().buffer);
    frames_.pop_front();
  }
  std::mutex mutex_;
  std::deque<Frame> frames_;
  size_t capacity_;
  bool closed_ = false;
};
```
在授权设备用 Android NDK 编译并运行后，预期 trace 为 `frames=3000 dropped=0 av_drift_ms=20 surfaces_released=10`；本机无 NDK/设备，Lv2 未实机编译，真实 `Camera2→Codec2→Surface` 必须在自有设备采 10 秒证据。

**Lv3｜准上线加固**
- **配置与密钥**：相机、麦克风权限按需申请并解释用途；云端令牌只在环境/密钥库，不写进 APK；测试素材只用自有或已授权内容。
- **日志、追踪与健康**：Perfetto/dumpsys 记录 `trace_id/request_id/frame_pts/drift_ms`，人脸、设备序列号与文件路径脱敏；健康页显示相机/编码器/音频线程状态和最近帧时间戳。
- **稳定性**：队列上限与超时丢旧帧、`Result/Fence` 后才归还缓冲；`close()` 幂等并清空队列，收到停止信号先停源再停编码器，10 轮启停零泄漏。
- **权限与硬件边界**：只采集自有或授权设备与画面，不在后台偷录；HAL/NDK 仅在自有开发板测试，不改系统签名或绕过相机权限，音频与视频数据不落明文公共目录。
- **CI 与回滚**：CI 运行主机帧队列用例、静态检查与 NDK 编译；保留上一版 APK 与设备镜像摘要，性能或泄漏回归立即回滚并复测。
- **可测验收**：授权设备 1080p30 连续 300/300 帧无丢帧、音画偏差小于 40ms；退出后相机/编码器线程与 Surface 全部释放，10 轮启停归零。
- **简历句**：打通 Camera2/MediaCodec 链路，300 帧零丢帧，音画偏差 ≤40ms，10 轮启停零资源泄漏。

## 附录

### 附录 A Camera/Audio/Media 关键日志标签与排障表

下表把常见现象映射到第一手证据。标签名会随 Android 版本和厂商实现变化，应以目标 build 的 logcat tag、dumpsys 字段和源码为准。

| 现象 | 先看链路 | 关键证据 | 优先排除 |
| --- | --- | --- | --- |
| 相机无法打开 | 权限/Service/HAL | CameraService、provider、device status | 权限、占用、SELinux、VINTF |
| 预览绿/紫屏 | 格式/stride/Fence | Codec/GraphicBuffer、帧号 | 布局、色域、Fence、私有格式 |
| 拍照超时 | 3A/流配置/存储 | CaptureResult、request frame、错误 | 高规格、Fence、HAL 状态 |
| 视频花屏 | Codec/Gralloc/SF | output format、buffer usage、HWC | 对齐、色彩、secure path |
| 播放无声 | Track/Policy/PCM/AMP | flinger、audio policy、HAL PCM | 焦点、路由、PCM、DSP、功放 |
| 爆音/underrun | 线程/缓冲/DSP | 周期、xrun、CPU trace | 实时线程、采样率、增益链 |
| 掉帧 | 应用/SF/HWC/热控 | Perfetto、present、刷新率 | 截止时间、合成、带宽、降频 |
| 音画不同步 | 时间戳/时钟/重采样 | PTS、AudioTimestamp、trace | 重排、重采样、时钟漂移 |
| 单路摄像头缺失 | 多路同步/降级 | 各路时间戳、拼接状态 | 传感器、同步、ISP 资源 |

日志采集要先限定时长和大小，保护隐私与闪存寿命。涉及摄像头、麦克风、车辆位置的内容必须脱敏并仅使用授权测试素材。

dumpsys 是快照，Perfetto 是时间线；两者要带同一构建、场景和时间基准，才能把状态与瞬态故障对应。

### 附录 B 高频自测 15 问

<details>
<summary>1. CameraX 和 Camera HAL3 是同一层吗？</summary>
不是。CameraX 是应用高层用例库，向下经 Camera2/CameraService，Camera HAL3 才直接对接硬件与 ISP。
</details>

<details>
<summary>2. Camera HAL3 的 Request 和 Result 分别表示什么？</summary>
Request 描述控制参数和输出流，Result 返回相应帧的元数据、状态和错误，两者用帧号/时间戳关联。
</details>

<details>
<summary>3. AudioFlinger 与 AudioPolicyManager 的职责有什么不同？</summary>
AudioFlinger 管理混音/线程/效果与 HAL 交互，AudioPolicy 决定设备、路由、焦点、音量和音区策略。
</details>

<details>
<summary>4. AAudio 为什么不能保证所有设备都低延迟？</summary>
低延迟依赖设备 HAL、PCM 周期、调度与性能模式，应用只能查询能力并按支持情况选择路径。
</details>

<details>
<summary>5. MediaCodec 与 Codec2 是什么关系？</summary>
MediaCodec 是应用和框架使用的编解码 API，Codec2 是组件/缓冲/参数模型，厂商可选择软硬件 Codec 实现。
</details>

<details>
<summary>6. YUV420 的 Stride 为什么可能大于宽度？</summary>
硬件常按对齐粒度分配每行和平面以提升效率，有效像素宽度不等于内存中的每行跨度。
</details>

<details>
<summary>7. NV12 与 NV21 的主要区别是什么？</summary>
两者都是 Y 平面加交错色度平面，但 NV12 通常 UV 交错，NV21 通常 VU 交错；错配会产生颜色异常。
</details>

<details>
<summary>8. BT.601 与 BT.709 不匹配会怎样？</summary>
YUV 到 RGB 的系数和范围不同，会偏色、绿边或灰雾；应先检查输入元数据和显示转换链。
</details>

<details>
<summary>9. Fence 在多媒体链路中的作用是什么？</summary>
Fence 表示缓冲区生产/消费的同步完成点，消费者等待写入完成再读，避免半帧、旧帧和随机花屏。
</details>

<details>
<summary>10. AHardwareBuffer 为什么比普通 ByteBuffer 适合跨组件共享？</summary>
它承载图形格式、usage、尺寸和跨进程句柄，可被 GPU、相机、编解码器与显示链共享；仍需严格同步和所有权管理。
</details>

<details>
<summary>11. SurfaceFlinger 掉帧一定是应用慢吗？</summary>
不一定。可能卡在应用提交、GPU 合成、HWC/显示提交、内存带宽或热控，需用时间线确定截止时间被哪段错过。
</details>

<details>
<summary>12. 无声问题为什么不能直接调大音量？</summary>
无声可能来自 track 不写、焦点拒绝、路由错、PCM 未打开、DSP 静音或功放未使能，调大音量既不定位也可能造成安全/听力风险。
</details>

<details>
<summary>13. 绿屏与偶发闪屏的排查重点有什么不同？</summary>
稳定绿屏优先查格式/平面/色彩空间，偶发闪屏优先查 Fence、缓冲复用、重配置与多消费者竞争。
</details>

<details>
<summary>14. 多音区系统为什么必须保留安全提示独立优先级？</summary>
娱乐音量、焦点或功放故障不能压住警示音，安全提示需要可验证的独立路由、优先级和可闻性。
</details>

<details>
<summary>15. 多媒体性能交付最重要的指标是什么？</summary>
不是单次平均帧率，而是场景截止时间、P95/P99 延迟、丢帧/xrun、热状态、功耗和故障降级是否同时满足。
</details>

#### R3 定向补强 · android-camera-audio-media-hal

##### 反适用边界：什么时候不要用
相机不是打开权限就拿到原始缓冲；仍需按 Camera2/CameraX 能力查询、正确会话与模板配置，不能照抄某芯片的私有 HAL 参数到另一设备，跨设备适配改用公开能力查询。音频低延迟也不能靠无限缩小缓冲：过小会欠载破音，过大增加通话延迟，必须测设备最短周期与时钟漂移。不要用全局暂停、独占麦克风或绕过隐私指示器“优化体验”；后台录音、相机指示和权限由平台强制。媒体编解码器输出缓冲必须按时间戳、裁剪、旋转与色彩空间解释，仅凭宽高相等不能复制数据；遇到异常帧应丢弃并同步，不能把上一帧伪装新数据。

##### 结构图解：带时间戳的媒体管线
```text
┌────────────────────────┐
│ 相机/麦克风 → 驱动缓冲 │
│          │             │
│          ▼             │
│ HAL 会话 → 时间戳/格式 │
│          │             │
│          ▼             │
│ 编解码/音视频同步       │
│          │             │
│          ▼             │
│ 输出队列→释放缓冲/回调  │
└────────────────────────┘
```
缓冲所有权必须在生产者、HAL、编解码器和显示之间唯一；客户端取消后要归还或回收，防池耗尽。工厂测试与公开 API 权限不同，不应把工厂接口当普通能力。排障先确认数据有无、格式、时间戳与时钟源，再定位锁与背压；性能记录同时含丢帧、延迟和功耗。

### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`HAL`** | Hardware Abstraction Layer | 硬件抽象层：屏蔽芯片差异给上层统一接口 |
| **`PCM`** | Pulse Code Modulation | 未压缩原始数字音频（最保真但体积大） |
| **`HDR`** | High Dynamic Range | 高动态范围：亮处不过曝、暗处有细节的画面标准 |
| **`P99`** | 99th Percentile Latency | 99% 的请求都比它快，专门抓最慢 1% 长尾延迟 |
| **`SELinux`** | Security-Enhanced Linux | Linux/Android 强制访问控制安全护栏 |
| **`P95`** | 95th Percentile Latency | 95% 的请求都比它快，比平均值更能暴露卡顿 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
| **`APK`** | Android Package | Android 应用安装包（`.apk`） |
| **`AOSP`** | Android Open Source Project | 谷歌开源的 Android 底层源码 |
| **`AIDL`** | Android Interface Definition Language | Android 跨进程调用服务的接口定义语言 |
| **`GPU`** | Graphics Processing Unit | 图形处理器（显卡），专管画面渲染、视频编解码和 AI 并行计算 |
| **`CPU`** | Central Processing Unit | 中央处理器（电脑大脑），负责跑程序、做计算和调度任务 |
