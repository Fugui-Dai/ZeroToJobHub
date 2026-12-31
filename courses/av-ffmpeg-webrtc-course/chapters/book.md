# 音视频工程基础：FFmpeg、流媒体与 WebRTC（40 课 + 4 附录）


>
> **权威资料入口**（适配基线：`FFmpeg 7.x · WebRTC · HLS/SRT`，核验日期 `2026-12`）：[FFmpeg 官方文档](https://ffmpeg.org/documentation.html)、[WebRTC 官方入口](https://webrtc.org/)、[MDN WebRTC API](https://developer.mozilla.org/en-US/docs/Web/API/WebRTC_API)、[MDN Media Source Extensions](https://developer.mozilla.org/en-US/docs/Web/API/Media_Source_Extensions_API)。具体版本行为和命令行选项以所装版本的 `ffmpeg -h full` 与官方文档为准。
>
> **合规底线**：本课只讨论自有内容、已获授权素材和合法网络中的工程实现。严禁绕过 DRM、破解加密流、盗录受版权保护内容或未经同意采集他人音视频。软件许可证、编解码器 `patent` 风险及平台规则必须由法务结合最新许可文本复核，本课不构成法律意见。

## 阶段一：零基础破冰——数字视频、音频与容器全景（第 1–6 课）

### 第 1 课 `【零基础必修】` 音视频工程全景图：从现场采集到观众屏幕到底跑着哪几层？

- 先把“音视频系统”拆成一条可观察的流水线，而不是背一堆产品名。
- 一次直播或通话可以画成六层：**采集层**把镜头、麦克风或屏幕内容变成原始采样；**编码层**压缩视频帧与音频样点；**封装层**把两条或多条压缩流装进 MP4、FLV、TS 等容器；**传输层**用 RTMP、SRT、RTP 或 HTTP 搬运字节；**媒体服务层**完成转码、切片、录制、鉴权与分发；**播放与体验层**负责解封装、解码、音画同步、渲染和 `QoE` 统计。

短视频、车载投屏、安防回传的模块名称不同，但“原始信号 → 压缩数据 → 协议包 → 解码还原”的核心链条相同。

| 场景 | 关键约束 | 常见组合 | 首要指标 |
| --- | --- | --- | --- |
| 点播短视频 | 兼容、体积、首屏 | H.264/AAC + MP4 + HLS | 体积与首帧 |
| 万人直播 | 分发成本、弱网 | H.264 + RTMP 入、HLS/HTTP-FLV 出 | 稳定与延迟预算 |
| 1v1 通话 | 双向实时、抗丢包 | Opus + 编码器 + WebRTC | `latency`、卡顿率 |
| 车载投屏 | 设备约束、同步 | 硬件编解码 + 受控链路 | `frame pacing` 与安全 |
| 安防回传 | 长稳、可追溯 | `RTSP`/`RTP`、`MPEG-TS` | 连续性、可检索 |

- 学工程时始终追三本“账”：**时间账**（采集时间戳到显示时间戳经过多少毫秒）、**带宽账**（稳定码率、峰值码率、重传冗余）、**兼容账**（目标设备支持哪些容器、编码器、像素格式和硬件档位）。 例如网页能播 H.264 不代表老设备能播 HEVC；服务器能解 10-bit 4:4:4 不代表浏览器能播。
- 后续每学一个模块，都要能回答：输入是什么、输出是什么、时间戳怎样传递、失败时由谁降级。

- 最小闭环通常不是“先搭大型平台”，而是用合法自拍素材完成一次 `ffprobe → ffmpeg → 本地 HLS → 播放器观察`。 把每一步产物保存下来，记录命令、耗时、文件大小与日志，才会形成可复现的排障依据。 遇到黑屏、绿屏、无声音或音画不同步，先定位发生在前处理、编码、封装、传输还是播放端，不要直接把视频转十遍。

```text
镜头/麦克风
  → 原始帧与 PCM
  → 视频编码 + 音频编码
  → 容器/协议封装
  → 源站、转码、CDN/TURN/SFU
  → 解封装 + 解码 + 同步渲染
  → QoE 埋点与日志闭环
```

> **工程口径**：延迟不是一个点的参数，而是采集缓冲、编码帧队列、网络排队、服务器转码、播放器缓冲之和。供应商宣称“200ms 延迟”时，必须问清测试分辨率、帧率、网络、播放器缓冲和统计百分位，否则数字不可比较。

> **主流开发工具 / IDE**：推荐使用 **CLion / VS Code / Android Studio**（视 C++/Web/移动端栈而定），**勿用系统记事本编写代码**。
### 第 2 课 `【零基础必修】` 彻底分清容器 vs 编码：MP4、fMP4、MKV、WebM、FLV、MPEG-TS 与 AVI

- **容器**解决“几条流、时间轴、索引和元数据怎样装在一起”，**编码**解决“某一条视频或音频怎样压缩”。 同一个 H.264 流既可能装进 MP4，也可能装进 `MPEG-TS`；同一个 `.mp4` 后缀里也可能装 H.264、HEVC、AV1 或不同像素格式。
- 改后缀不等于转封装，真正换容器通常用 `ffmpeg -i in -c copy out`，但必须确认目标容器支持源编码、时间戳和附加数据格式。

MP4 基于 ISO Base Media File Format，文件由 `ftyp`、`moov`、`mdat` 等 box 组成。`moov` 如果有完整索引却排在文件尾部，普通 HTTP 渐进播放器可能要先跳到末尾取它；`-movflags +faststart` 会把 `moov` 前置，提升边下载边播速度。

`fMP4` 把媒体切成带索引的 fragment，常用于 `HLS`/`DASH` 的低延迟切片与 CMAF 体系，不能简单把它当成“多了一个字母的普通 MP4”。

- `MKV` 用 EBML 结构，可容纳很多编码与字幕；`WebM` 是面向 Web 的受限组合，视频通常为 `VP9` 或 AV1，音频通常为 Opus/Vorbis。
- `FLV` 是早期 Flash 时代形成的简单流式容器，当前多用于 RTMP 生态和 HTTP-FLV；`MPEG-TS` 使用固定 188 字节包，抗截断、适合广播与 RTP 链路，但包开销比纯文件封装大。 `AVI` 是较老的 RIFF 结构，现代网络点播兼容性和高效时间戳能力较弱。

| 容器 | 结构/典型用途 | 优点 | 主要限制 |
| --- | --- | --- | --- |
| MP4 | box、`moov`/`mdat` | 点播兼容广、索引完善 | 编码/像素组合需匹配播放器 |
| `fMP4` | 分段 ISOBMFF | 可组合 HLS/DASH、快速起播 | 清单、初始化段需配套 |
| MKV | EBML 多轨 | 灵活、适合归档 | 浏览器原生支持有限 |
| WebM | MKV 的 Web 子集 | 开放、网页友好 | 编码组合受限 |
| FLV | Tag 串流 | 推流/低延迟直播成熟 | 不适合作为长期归档格式 |
| `MPEG-TS` | 188 字节固定包 | 抗丢包与广播链路成熟 | 开销高、随机访问不如 MP4 方便 |
| `AVI` | RIFF 块 | 老工具与本地素材常见 | 现代流式、时间戳能力有限 |

- 动手时先用 `ffprobe` 分三层记录：容器 `format_name`、流 `codec_name`、视频 `pix_fmt` 与音频 `sample_rate`/`channel_layout`。
- 再做换箱子实验：把一个合法测试素材无损转为 MP4，核对编码参数未变、播放时长未变、索引已前置；最后故意把一个播放器不支持的编码“改名成 .mp4”，观察后缀并不会改变解码能力。 这个小实验能消除“格式等于后缀”的误解。
### 第 3 课 `【零基础必修】` 像素格式与色域真相：RGB/YUV、NV12/NV21、Range、BT.601/709/2020 与 HDR
**一句话：像素格式与色域真相。**

- 屏幕最终合成常用 `RGB24` 或 `RGBA`，每像素分别记录红、绿、蓝，`RGBA` 还带透明度。 工程编码更常把亮度与色度分开记为 YUV：人眼对亮度细节更敏感，对色度细节相对没那么敏感，因此可以降低色度采样。
- 4:4:4 每个像素都有完整 Y/U/V，4:2:2 横向减半，4:2:0 的每 2×2 像素共享一组色度，能明显节省体积，但红色细线、彩文字和边缘可能出现染色或清晰度损失。

- `Planar` 是三个平面分开存放，`Packed` 是分量交错存放。 `NV12` 先放完整 Y 平面，再按 U/V 交错放一个色度平面；`NV21` 则把色度顺序换成 V/U。 它们都是常见半平面格式，Android 相机、硬件解码器和 GPU 纹理交换接口经常出现，却不能被 FFmpeg 或某平台任意当作同一种格式。

最常见的 8-bit 4:2:0 平面格式是 `YUV420P`；播放器兼容导出通常明确写 `-pix_fmt yuv420p`。

- `Bit Depth` 决定每个分量的量化级数：8 bit 每分量 256 级，10 bit 每分量 1024 级，对暗部色带、渐变天空和高动态范围更友好，但压缩数据与设备支持要求更高。
- `Color Range` 说明 Y 使用哪一段码值：`Limited Range` 将 8-bit 的 Y 限定在约 16–235，`Full Range` 使用约 0–255。 把 Limited/Full 标错会造成发灰或死黑，不能只靠转码“修正”，应先核对元数据和链路是否一致。

- 色度转 RGB 还需要颜色矩阵与传输函数。 `BT.601` 主要见于标清，`BT.709` 是常见高清 SDR 基线，`BT.2020` 覆盖更广色域；`HDR10` 使用静态元数据与 PQ 等传递特性，`Dolby Vision` 涉及专有动态元数据与显示端许可生态。
- 只把 10-bit 文件命名为 HDR 并不等于正确 HDR：矩阵、原色、传递函数、range、mastering 元数据和显示端 tone mapping 必须成组工作。

| 格式/概念 | 存储要点 | 常见来源 | 工程提醒 |
| --- | --- | --- | --- |
| `RGB24` | 每像素 3 字节 | 截图、图形合成 | 体积大，编码前通常转 YUV |
| `RGBA` | 带 alpha 通道 | UI、字幕、合成 | 视频容器往往不保存 alpha |
| `YUV420P` | 三平面、4:2:0 | 软件编码/网页兼容 | 先确认 range 与矩阵 |
| `NV12` | Y 平面 + UV 半平面 | 硬解、相机、移动端 | 与 NV21 顺序相反 |
| `NV21` | Y 平面 + VU 半平面 | 部分 Android 相机 | 跨厂商不可硬假定 |
| 10-bit | 更高量化精度 | HDR、高码率归档 | 解码链和播放端要全支持 |

- 排查色偏按顺序做：检查源文件 `pix_fmt`、`color_range`、`color_space`、`color_transfer`、`color_primaries`；确认滤镜没有悄悄改变格式；确认硬件解码输出到 CPU/GPU 后有没有正确传矩阵；最后在参考播放器和目标设备对照。
- 只有证据齐全时才显式覆盖色彩标签，而不能看到画面偏绿就随意改矩阵。
### 第 4 课 `【零基础必修】` 为什么必须压缩：I、P、B 帧、IDR、GOP 与首屏秒开

- 原始视频通常是“每秒几十张数百万像素的大图”。 H.264/H.265 先利用空间冗余压缩单帧，再利用时间冗余记录相邻帧的差异。
- **I 帧**不依赖其他帧，可独立解码，体积最大；**P-frame** 参考之前已解码的帧，只保存预测残差与运动信息；**B-frame** 可参考前后两侧的帧，压缩效率高，但需要等待未来参考帧并做显示顺序重排，因此增加编码和播放缓冲。

- **GOP** 是一组从关键帧开始、后续预测帧构成的图像序列。 `keyframe interval` 是相邻关键帧的间隔，常以帧数或秒表示。 关键帧越密，拖进度条、切码率、新观众入房越快，但体积和峰值码率越高；越稀越省，却会拖慢随机访问，并在丢包后造成更长的花屏传播。
- `IDR` 是 H.264/H.265 中明确清空参考历史的即时刷新帧，适合直播入口、关键片段与错误恢复；但编码器生成的每一个 I 帧未必都是 IDR，不能混淆。

- 计算例子：1080p、30fps、3 字节/像素的原始 RGB24 一秒钟约 `1920×1080×3×30 = 186,624,000` 字节，接近 178 MiB；两分钟就超过 21 GiB。 实际压缩后还受内容运动、画质、编码器、码率控制影响，不能只用固定压缩比承诺大小。
- GOP=60 帧在 30fps 下平均随机切入等待约 0.5 秒，再叠加网络、切片和缓冲才是 `TTFF`。

| 帧类型 | 参考关系 | 压缩效率 | 延迟影响 | 典型用途 |
| --- | --- | --- | --- | --- |
| I 帧 | 帧内独立 | 最低 | 可随机进入 | 首帧、快切、纠错 |
| P-frame | 参考过去 | 中高 | 较低 | 低延迟直播常见 |
| B-frame | 参考前后 | 高 | 需重排，通常更高 | 点播省体积 |
| `IDR` | 封闭刷新 | 比普通 I 更明确 | 清历史、稳恢复 | 直播关键帧对齐 |

- 点播可把 GOP 设到数秒，并与 ABR 切片的边界对齐；互动直播要结合端到端延迟预算，限制 B 帧、`lookahead` 和关键帧间隔；安防与归档则更看重连续性和恢复。 不要迷信“每秒一个关键帧就是最好”，关键帧会在短时间显著抬高 `bitrate`，弱网和转码并发都会承压。
- 正确做法是先给首屏、切层、丢包恢复定指标，再用合法测试内容测各 GOP 档位。
### 第 5 课 `【零基础必修】` 数字音频基石：Sample Rate、Bit Depth、PCM、Planar/Packed、FLTP/S16LE 与 Channel Layout
**一句话：数字音频基石：Sample Rate、Bit Depth、PCM。**

- 声音是连续压力波。 模数转换按固定频率测量振幅，这个频率叫 `Sample Rate`：电话常见 8kHz，CD 是 `44.1kHz`，视频、会议与专业系统常统一到 `48kHz`。 采样率不够会丢失高频并产生混叠，因此采样前要抗混叠滤波；采样率高到超过系统需要又只会增加数据量。
- `Bit Depth` 是每个采样的整数精度，常见 16-bit PCM、24-bit PCM 与浮点压缩器内部表示。

- **PCM** 是“时间点上的采样值序列”，没有压缩。 `Packed` 把左右声道交替排成 L,R,L,R；`Planar` 把左声道放一个平面、右声道放另一个平面。 FFmpeg 的 `S16LE` 表示有符号 16-bit、小端字节序的交错整数 PCM；`FLTP` 是 32-bit 浮点、分平面表示，常作为 AAC 等编码器内部输入。
- 格式转换不是简单改标签，采样率、布局、位深和数值归一化都必须匹配。

- `Channel Layout` 规定声道数量和语义，不只是“几路声音”。 单声道 `mono` 一个通道，`stereo` 是左右；5.1 通常包含前左、前右、中置、低频效果、后左、后右六个通道。 把 5.1 粗暴复制到 stereo 可能丢对白或低频异常，应使用明确的下混矩阵。 上混也不能凭空恢复已经不存在的声场。

| 音频格式 | 采样值 | 排列 | 常见位置 |
| --- | --- | --- | --- |
| `S16LE` | 16-bit 有符号整数 | Packed/交错 | WAV、播放设备 |
| `FLTP` | 32-bit 浮点 | Planar | AAC 等编码输入 |
| AAC-LC | 压缩帧 | 编码码流 | MP4/HLS 兼容音频 |
| Opus | 压缩帧 | 编码码流 | WebRTC/WebM |
| FLAC/ALAC | 无损压缩 | 编码帧 | 音乐归档/平台生态 |

- 未压缩码率公式是：`Sample Rate × 每采样总位数 × 声道数`。 44.1kHz、16-bit、双声道的 PCM 码率约 1.411Mbit/s；48kHz 下约为 1.536Mbit/s。
- FFmpeg 中 `-ar` 改采样率，`-ac` 改声道数，`-sample_fmt` 改内部采样格式，`-channel_layout` 明确语义。 重采样时应检查重采样器选项和滤波器边界，避免削波；混音时预留 headroom，最终再做限幅或响度归一。
### 第 6 课 `【零基础必修】` 互动实验室——FFmpeg 高频命令、码率体积估算与流媒体选型器
**一句话：这一课不罗列零散参数，重点训练“先估算，再生成，再验证”的工作方法。**

- 内置实验室完全离线，包含三个标签：命令生成器把 `ffprobe` 体检、无损换箱、关键帧快剪、H.264 CRF、音频抽离、`loudnorm`、HLS/`fMP4`、NVENC 与滤镜模板拼成可复制命令；体积估算器把分辨率、帧率、色度格式、目标码率与 GOP 转成原始码率、压缩体积和平均关键帧等待；协议选型器会根据点播、秀场、电商互动、1v1、多人会议和安防场景给出延迟与抗丢包建议。

- 任何生成命令都要先替换输入输出路径，再用 `ffprobe` 检查结果。 体积估算采用透明公式：RGB24 未压缩码率为宽×高×3×fps；YUV420P 的 8-bit 平均每像素约 1.5 字节；压缩文件大小约等于目标视频码率加音频码率乘时长除以 8，再考虑容器开销。
- 估算值不能替代实测，因为可变码率、场景复杂度、关键帧突发和音频码率都会让结果偏离。

<!-- WIDGET:ffmpeg_cmd_builder -->

```bash
# 先体检，不覆盖任何文件
ffprobe -v error -show_entries format=duration,size,bit_rate:stream=index,codec_name,codec_type,pix_fmt,width,height,r_frame_rate,sample_rate,channels,channel_layout -of json input.mp4

# 合法测试素材的兼容转码
ffmpeg -hide_banner -i input.mp4 -c:v libx264 -crf 23 -preset medium -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart output.mp4
```

```text
目标视频码率(Mbps) + 音频码率(Mbps)
预计体积(MB) ≈ 总码率 × 时长(秒) ÷ 8
平均随机进入等待(秒) ≈ GOP帧数 ÷ fps ÷ 2
```

- 实验验收不看“命令跑完”，而看五个证据：输出文件存在；`ffprobe` 中的时长、分辨率、像素格式与编码符合目标；画面没有错误色偏；声音与画面可辨同步；日志没有未解释的错误。 若目标是网页兼容，至少核对 H.264、`yuv420p` 和 AAC；若是无损换箱，核对流数量和编码名未变化。
- 把这些检查写进团队运行手册，比口口相传可靠。
## 阶段二：入门——编解码原理、FFmpeg CLI 与滤镜流水线（第 7–14 课）

### 第 7 课 `【核心必学】` 三端安装与体检三件套：ffmpeg、ffprobe、ffplay
#### 核心内容

**一句话：三端安装与体检三件套：ffmpeg、ffprobe、ffplay。**

- `ffmpeg` 负责转换与处理，`ffprobe` 负责读取结构、流参数与包/帧信息，`ffplay` 是基于 SDL 的轻量播放器。 安装前先确认三件事：来源可信、版本可查询、构建配置包含目标协议和编解码器。
- Windows 可用官方文档列出的发行构建或包管理器，macOS 可用 Homebrew，Debian/Ubuntu 可用发行版仓库；生产环境不要把不明来源的静态二进制直接塞进镜像，也不要假定各发行版默认构建的许可证和外部库完全一致。

- 安装后先看版本与构建配置，再看具体编码器。 `ffmpeg -hide_banner -version` 会显示版本与 libav* 组成；`-buildconf` 展示编译开关，可确认 `--enable-gpl`、`--enable-libx264`、`--enable-libx265`、`--enable-ffnvcodec` 等是否启用。

不同平台的选项名可能因版本变化，执行前用 `ffmpeg -h encoder=libx264`、`ffmpeg -h muxer=hls` 或 `-h full` 查本机能力，比复制网络旧命令可靠。

| 工具 | 核心职责 | 典型只读命令 | 不该误用 |
| --- | --- | --- | --- |
| `ffmpeg` | 解复用、滤镜、编解码、复用 | `-i` 与输出选项 | 不看日志就覆盖源文件 |
| `ffprobe` | 查看容器、流、包、帧、side data | `-show_format -show_streams` | 用文件名猜编码 |
| `ffplay` | 快速预览与逐帧观察 | `-vf showinfo` | 作为生产播放器唯一证据 |

- 第一次体检建议同时输出简表和 JSON：简表给人快速阅读，JSON 给自动化归档。
- 重点字段包括 `format_name`、`duration`、`bit_rate`、各流 `codec_name`、`profile`、`level`、`pix_fmt`、`width`、`height`、`r_frame_rate`、`avg_frame_rate`、`sample_aspect_ratio`、`sample_rate`、`channels`、`channel_layout`、`tags.rotate` 或 display matrix。
#### 核查与边界

- 旋转信息可能存在于流 side data，手机竖拍尤其要看。

```bash
ffmpeg -hide_banner -version
ffmpeg -hide_banner -buildconf
ffmpeg -hide_banner -encoders
ffprobe -v error -show_format -show_streams -of json input.mp4
ffprobe -v error -select_streams v:0 -show_entries packet=pts_time,dts_time,flags,size -of csv=p=0 input.mp4
ffplay -hide_banner -i input.mp4
```

- 遇到“安装成功却找不到 x264”“NVENC 不可用”“协议未找到”，先区分是命令不存在、构建没有启用、驱动/设备不在容器内，还是许可证策略不允许。 把 `ffmpeg -version`、`-buildconf` 和相关编码器帮助保存到故障报告里；不要建议用户随手下载未知 DLL 或用破解授权构建。
- 课程后续所有实验只处理自有或授权素材，并优先在项目目录内输出结果。
### 第 8 课 `【核心必学】` 视频码流解剖：NALU、SPS/PPS/VPS、Annex-B/AVCC/HVCC、Macroblock 与 CTU

- 编码器输出不是“一帧一个裸文件”，而是一串带语法头的压缩单元。 H.264/H.265 基本单元是 **`NALU`**：类型头说明它是参数集、切片还是其他控制信息，载荷保存对应数据。
- H.264 的 `SPS` 描述分辨率、色度、位深等序列级信息，`PPS` 描述熵编码、量化等图像参数；H.265 额外需要 `VPS` 描述多层/时间层等更大范围信息。 解码器必须先拿到匹配的参数集，之后才能正确解释切片。

- 同样是 NALU，打包方式有两种常见形态。 **`Annex-B`** 用起始码 `00 00 01` 或 `00 00 00 01` 分隔 NALU，常见于 `MPEG-TS`、原始 `.h264/.h265` 和某些实时链路。
- MP4 中的 H.264/HEVC 常用长度前缀，长度值告诉 reader 下一个 NALU 多长，参数集则往往放进样本描述：H.264 的 `AVCC`（技术上由 `avcC` box 承载）与 H.265 的 `HVCC`（`hvcC` box）。
- 因此把 Annex-B 直接拼进 MP4，或把 MP4 样本简单当 Annex-B 读取，都会失败。

- 编码结构粒度也不同：H.264 以 **`Macroblock`** 为传统处理块，典型 16×16 像素并可有分区；H.265 用更灵活的 **`CTU`** 四叉树结构，典型最大 64×64，再递归分成编码单元。 块还可以细分预测与变换，所以“CTU 大”不等于整帧按 64×64 独立压缩。
- AV1 则使用 superblock/partition 等不同术语，学习时不要把 H.264 名词原样套到所有编码器。

| 概念 | 归属 | 作用 | 常见位置 |
| --- | --- | --- | --- |
| SPS/PPS | H.264 | 序列/图像参数 | NALU或 extradata |
| VPS | H.265 | 视频参数集 | NALU或 hvcC |
| SPS/PPS | H.265 | 较 H.264 更复杂的参数集 | hvcC 中常见 |
| Annex-B | 字节流 | 起始码拆 NALU | TS、原始码流 |
| AVCC/HVCC | 封装描述 | 长度前缀 + 参数集描述 | MP4/fMP4 extradata |

- 排障可以用 `ffprobe -show_streams -show_data` 谨慎查看 `extradata`，或仅在有明确目的时用 `-bsf:v trace_headers` 跟踪语法头。 不要把二进制 dump 贴到不可信日志系统，也不要尝试提取 DRM 内容。
- 工具练习可只检查自家测试流的 NALU 类型分布、区分关键帧包和非关键帧包，并核对同一码流从 MP4 转 TS 后参数集位置改变但解码结果一致。
### 第 9 课 `【核心必学】` 现代编解码横向选型：H.264/HEVC/VP9/AV1/ProRes 与主流音频
#### 核心内容

**一句话：H.264/HEVC/VP9/AV1/ProRes 与主流音频。**

- 编码器选型不是只比压缩率，而是同时比较目标终端、硬件吞吐、授权许可、工具链成熟度、编辑性能与质量。 H.264/AVC 兼容面最广，软件 `libx264` 的参数和硬件实现成熟，适合网页基线、直播和通用分发。
- H.265/HEVC 同画质通常更省码率，4K/HDR 生态强，但设备支持、专利授权和软件 `libx265` 计算成本需逐项目核查。 VP9 在 Chromium/WebM 与部分会议生态有用，硬件覆盖和内容工具要单独确认。

- AV1 提供更好的压缩潜力与开放编码规范，`libaom` 是参考软件实现，`SVT-AV1` 在工程速度和扩展性上更常用；两者不是同一种编码器，速度、质量、特性开关不同。 ProRes 面向专业后期，高速、高质量、帧内处理友好，但码率远高于分发编码，适合中间片而不是直接给移动端。
- 选型必须基于同一组授权测试素材的客观指标、主观盲评和实际机上耗时。

| 编码 | 主要优势 | 成本/约束 | 适用场景 |
| --- | --- | --- | --- |
| H.264 / `libx264` | 兼容广、工具多 | 新编码下同画质码率不占优 | 通用点播与直播 |
| H.265 / `libx265` | 4K/HDR 效率好 | 兼容、`patent`、算力复杂 | 大屏与受控生态 |
| `VP9` | Web 与会议生态可用 | 硬件/软件实现差异 | WebM/会议兼容链 |
| AV1 / `libaom`、`SVT-AV1` | 高压缩潜力、开放规范 | 编码成本与设备覆盖差异 | 新终端、成本敏感分发 |
| `ProRes` | 后期友好、编辑快 | 文件大 | 拍摄/制作中间片 |

- 音频方面，`AAC-LC` 是 MP4/HLS 兼容基线，常见 96–192kbps 立体声；`HE-AAC` 通过频带复制与参数立体声在低码率下改善体验，但老设备和转码链需验证；`Opus` 在实时通话与 WebM 中延迟低、低码率强，是 WebRTC 主力；`MP3` 兼容历史设备但新工程不一定优先；`FLAC` 与 `ALAC` 是无损压缩，分别有不同平台与硬件生态。
- 文件后缀如 `.aac` 不能证明一定是 AAC-LC，质量档位也不能脱离码率、声道和内容判断。

```bash
# 同一授权测试素材做可复现对照，输出统一容器、分辨率与像素格式
ffmpeg -i source.mov -c:v libx264 -preset slow -crf 23 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart h264.mp4
ffmpeg -i source.mov -c:v libx265 -preset medium -crf 28 -pix_fmt yuv420p -tag:v hvc1 -c:a aac -b:a 128k -movflags +faststart hevc.mp4
ffmpeg -i source.mov -c:v libsvtav1 -crf 35 -preset 8 -pix_fmt yuv420p -c:a libopus -b:a 128k av1.webm
```

#### 核查与边界

工程验收需记录编码器版本，因为同名编码器跨版本也可能改变默认值与率失真表现。对含音乐、对白、掌声和噪声的音频分别测试，对运动、渐变、字幕和暗场分别测视频。涉及商业发布时，法务应核对软件许可证、编码器分发条款、专利池/平台条款与最新许可文本；技术测试通过不代表授权自动成立。
### 第 10 课 `【核心必学】` 码率控制与画质评估：CBR、VBR、ABR、CRF、QP、2-pass、PSNR/SSIM/VMAF

- 码率控制是在约束下分配有限比特。 **CBR** 力图维持恒定瞬时码率，适合严格管道但不代表画质恒定，且可能出现填充；**VBR** 允许码率随复杂度变化，平均或峰值受约束；**ABR** 在自适应直播中也表示多档码率阶梯，但在编码器语境中常指平均码率目标。
- `CRF` 以目标视觉质量驱动，复杂片段多给比特、简单片段少给，是 H.264/AV1 点播常用模式；不同编码器的 CRF 标尺不能直接相等。

- **QP** 是量化参数，越大通常压缩越强、细节损失越多。 码率控制会根据缓冲区、复杂度与质量目标调整 QP，而不是 CRF 就完全固定 QP。 `lookahead` 让编码器向前看若干帧，更聪明地安排码率与预测，但增加延迟和内存。
- **`2-pass`** 第一遍分析复杂度、第二遍按目标分配比特，适合已知码率上限的点播；直播无法等完整素材，只能单遍并设置 `-maxrate`、`-bufsize`。 峰值突发还要结合 VBV/缓冲区，不能只看平均 `bitrate`。

- 客观评估通常比较解码后画面与无损/高质参考：`PSNR` 对均方误差敏感，计算简单；`SSIM` 从亮度、对比度、结构入手，更贴近部分感知；`VMAF` 用感知模型给出分数，但依赖正确模型、缩放与测试设计。 指标只回答“与参考图多接近”，不能代替字幕清晰度、运动自然度、暗部色带和主观盲评。 用不同预处理或对齐错误会制造虚假高分。

| 模式 | 目标 | 优点 | 风险/适用 |
| --- | --- | --- | --- |
| CBR | 恒定瞬时/受限码率 | 管道可预测 | 画质波动、填充开销 |
| VBR | 允许波动 | 复杂片段更合理 | 需明确平均/峰值上限 |
| ABR 平均目标 | 命中平均码率 | 文件大小可控 | 单遍突发难预测 |
| CRF | 目标质量 | 点播体积效率好 | 文件大小不固定 |
| `2-pass` | 两遍预算分配 | 固定目标质量更稳 | 速度慢、离线点播 |

- 一种严谨评估流程是：使用同一参考、同一裁剪区间和同一帧率；生成多组编码；保持分辨率/像素格式一致后解码为原始 YUV；用可靠指标工具计算 `PSNR`、`SSIM` 和 `VMAF`，同时记录码率、编码时间、解码兼容性和主观抽查。 VMAF 常借助独立工具或带 libvmaf 的 FFmpeg 滤镜，先确认本机构建支持。
- 不要只挑一个总分宣判所有场景，极低码率、HDR、动画和屏幕内容的感知模型适用范围不同。
### 第 11 课 `【核心必学】` FFmpeg 流映射与无损操作：-c copy、-map、concat、segment、tee 与关键帧快剪
**一句话：-c copy、-map、concat、segment、tee 与关键帧快剪。**

- FFmpeg 默认会从输入挑选一条“最佳”视频和一条“最佳”音频，复杂文件可能因此误选字幕、封面或错误语言。 `-map` 显式指定流：`-map 0:v:0` 选第 0 个输入的第一条视频，`-map 0:a:1?` 可选地尝试第二条音频，`-map 0:s?` 取字幕，`-map -0:d` 排除数据流。
- `-c copy` 表示编码数据不重编，只改变封装或选择；它很快且不产生代际画质损失，但不能完成缩放、烧字幕等像素级修改。

- 关键帧快剪要理解码流依赖：使用流复制在输入侧 seek 时，通常从指定时间附近的关键帧开始，起点可能与请求时间有偏差；要精确到某一帧，必须重编码或使用智能渲染的帧级切点。
- `concat` 有三种常见含义：concat demuxer 适合多个已编码文件在参数一致时无损顺序拼接；concat filter 对解码后图像拼接，可处理不同参数但成本高；滤镜与封装选项要分开写清。

`segment` muxer 按时间或关键帧切文件，`tee` muxer 把同一编码结果同时写入多个输出，例如本地归档与流媒体目标。多输出还可直接重复 `-map` 和输出参数，但 `tee` 适合复制同一个封装流。ABR 切片必须让所有清晰度的关键帧边界对齐，否则播放器切层时可能卡顿或重复帧。

```bash
ffmpeg -i input.mkv -map 0:v:0 -map 0:a? -map 0:s? -c copy -movflags +faststart output.mp4
ffmpeg -ss 00:00:10 -i input.mp4 -t 00:00:30 -map 0:v:0 -map 0:a? -c copy rough-cut.mp4
ffmpeg -f concat -safe 0 -i list.txt -c copy joined.mp4
ffmpeg -i input.mp4 -map 0:v:0 -map 0:a:0 -c copy \
  -f segment -segment_time 6 -reset_timestamps 1 -segment_format mpegts 'seg_%03d.ts'
ffmpeg -i input.mp4 -map 0:v:0 -map 0:a:0 -c copy -f tee \
  '[f=flv:onfail=ignore]rtmp://127.0.0.1/live/test|[f=mpegts]archive.ts'
```

- 无损操作也有边界：时间戳 discontinuity、负数时间、编辑列表、字幕转换、HDR side data、旋转矩阵与轨道语言标签都必须检查。 操作后用 `ffprobe` 比较流数量、编码 profile、分辨率、帧率、时长与首尾时间戳；对敏感媒体，保留源文件并输出到新路径。
- 看到 `Non-monotonous DTS` 不要盲目加 `-fflags +genpts` 掩盖问题，应先判断上游是否有坏时间戳或拼接边界。
### 第 12 课 `【核心必学】` 复杂滤镜图实战：filter_complex、scale/crop/pad/overlay/drawtext/subtitles 与 amix/loudnorm
#### 核心内容

**一句话：复杂滤镜图实战：filter_complex、scale/crop/pad。**

- 简单滤镜管一条流，`-vf`/`-af` 适合链式处理；**`-filter_complex`** 用标签把多输入、多分支和多输出连接起来。 每个处理节点读取指定 pad、写出指定 pad，不能随意把音频接到视频标签。
- 画面通常先从 `yuv420p` 转成滤镜需要的格式，处理后再决定编码像素格式；缩放要明确宽高、保持宽高比、填充还是裁切，避免非整数尺寸造成编码器失败。

常用视频滤镜各司其职：`scale` 改分辨率，`crop` 裁区域，`pad` 在画布补边，`overlay` 合成前景和背景，`drawtext` 烧动态文字，`subtitles` 或 `ass` 烧字幕文件。`overlay` 默认持续到某输入结束，应设 `shortest=1` 或 `eof_action` 明确结束策略。

`drawtext` 必须提供可用字体文件和 `textfile`/转义，字体缺字会显示方框；生产字幕优先用字库授权清晰、时间轴可控的独立字幕轨或 ASS，只有必须烧录时才栅格化。

- 音频用 `aresample` 统一采样率，`amix` 混合多路，`loudnorm` 按目标响度处理。 `amix` 的 `normalize` 会影响各输入权重：关闭归一化时必须自己降低增益防削波，开启则可能让单路整体变小。
#### 核查与边界

- `loudnorm` 使用 EBU R128 体系，网络/广播目标常见 -16 至 -23 LUFS，具体按平台；单遍动态模式适合实时，双遍可先测 `input_i`、`input_tp`、`input_lra`，再按测量值做更稳定线性处理，但素材和版本要匹配。

```bash
# 1280x720 画布：缩放旧视频，右上角叠加透明 PNG，底部补留白
ffmpeg -i input.mp4 -i logo.png -filter_complex \
  "[0:v]scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2:color=black[base];[1:v]scale=120:-1[logo];[base][logo]overlay=W-w-20:20:shortest=1[v]" \
  -map "[v]" -map 0:a? -c:v libx264 -crf 23 -pix_fmt yuv420p -c:a aac -b:a 128k out.mp4

# 两路人声/背景统一采样率后混合，并控制峰值
ffmpeg -i voice.wav -i music.wav -filter_complex \
  "[0:a]aresample=48000[a0];[1:a]aresample=48000,volume=0.25[a1];[a0][a1]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[a]" \
  -map "[a]" mix.wav

# 先测量，再执行单遍 loudnorm；目标应按发布平台确认
ffmpeg -i voice.wav -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null -
ffmpeg -i voice.wav -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 output.wav
```

- 滤镜链可维护性比“写在一行”更重要。 复杂任务把图分段命名，先输出中间帧检查尺寸与 alpha，再测音频峰值，最后编码。 滤镜顺序会改变结果：先裁再缩与先缩再裁不同，先混音再降采样可能浪费算力，色彩空间转换放置不当会影响色域。
- 日志说某滤镜不存在，通常是本机构建未启用对应功能，不要假设所有发行构建都带 `subtitles` 或 `drawtext`。
### 第 13 课 `【核心必学】` 硬件加速全景：hwaccel、NVENC/NVDEC、QSV、VAAPI、VideoToolbox 与 MediaCodec
**一句话：硬件加速全景：hwaccel、NVENC/NVDEC、QSV、VAAPI。**

- 硬件加速分“硬解、滤镜/传输、硬编”三段，不是加一个 `-hwaccel` 就全链路自动加速。 CPU 侧 `libx264`/`libx265` 压缩效率通常更高、日志透明，但 4K 或多路并发成本高；GPU/SoC 上的固定功能单元能降低功耗与编码延迟，却可能在画质、参数范围、B 帧、驱动和容器兼容性上有限制。
- 正确设计是允许“硬解→必要时下载到系统内存→CPU 滤镜→硬编或软编”的混合管线，并统计每段耗时。

| 平台/接口 | 典型解码/编码 | 设备/格式 | 关键风险 |
| --- | --- | --- | --- |
| NVIDIA | `NVDEC` / `NVENC` | `cuda`/`nvenc`、驱动能力 | 会话数、像素格式、显存拷贝 |
| Intel | `QSV` | `qsv`/VA-API 后端 | 设备选择、驱动与容器暴露 |
| Linux | `VAAPI` | `/dev/dri/renderD*` | 上传/下载滤镜链与权限 |
| macOS | `VideoToolbox` | 系统框架/硬件 | 参数支持与系统版本 |
| Android | `MediaCodec` | SoC 编解码器 | 设备差异、Surface 与颜色 |

- `-hwaccel` 常控制解码器把帧放在硬件表面；不同框架有 `-hwaccel_device`、`-init_hw_device`、`format=nv12,hwupload` 等配套写法。 硬解输出往往是 `NV12`/P010 等硬件格式，不能直接交给所有 CPU 滤镜。
- NVENC 是编码器名称，例子中使用 `h264_nvenc`；需要 NVIDIA 驱动/API 支持和相应 FFmpeg 构建。 VAAPI/QSV 的完整命令因设备节点和版本变化较大，执行前应查本机帮助并做最小单帧验证。

```bash
# 仅做能力侦察，输出到 null，不写项目文件
ffmpeg -hide_banner -encoders | findstr /I "nvenc qsv vaapi videotoolbox"
ffmpeg -hide_banner -hwaccels
ffmpeg -hide_banner -h encoder=h264_nvenc

# NVIDIA 硬编兼容基线；可用时仍需检查驱动、像素格式和输出质量
ffmpeg -i input.mp4 -c:v h264_nvenc -preset p4 -tune hq -b:v 4M -maxrate 5M -bufsize 10M -pix_fmt yuv420p -c:a aac -b:a 128k output.mp4
```

- 硬件路径验收必须包含“软件回退是否可用、设备忙时怎样排队、设备丢失后怎样重建、CPU 占用与温度、功耗、输出码流互操作性”。 不要把“编码快”误写成“同样码率画质等同软件编码”，也不要把特定显卡上的成功当作全型号保证。
- 车载与移动端还要考虑帧 surface 生命周期、纹理共享和相机/显示时序，后面第 32 课会继续展开。
### 第 14 课 `【核心必学】` 画质、体积、速度与 latency 四角平衡：preset、zerolatency 与生产模板
#### 核心内容

**一句话：preset、zerolatency 与生产模板。**

- 编码参数是一个四角权衡：同码率想更高画质，通常要牺牲速度；想更低 `latency`，就要减少帧前瞻、B 帧与缓冲；想更小体积，就要增加计算或延长离线分析。
- `preset` 是编码器提供的一组速度/压缩效率预设，`tune` 针对电影、动画、屏幕或低延迟场景调整内部启发式；它们不是“画质档位”，`crf`/目标码率才决定主要质量与体积取舍。 `zerolatency` 是部分编码器的 tune，核心不是网络魔法，而是禁用或压缩导致等待的缓冲。

- 直播入库常使用短 GOP、有限 B 帧、`-tune zerolatency`、受控 `-maxrate`/`-bufsize`，并让切片边界与关键帧对齐。 点播可以慢预设、两遍目标码率或较高质量 CRF，再用首屏测试确定 `faststart`/碎片化策略。
- 会议与游戏更重视端到端响应，编码器每秒多次码率调整和帧级 pacing 比盲目压小文件重要；安防则需要恢复点和长稳。 没有一套参数适合全部场景。

| 目标 | 首选动作 | 代价 | 验证 |
| --- | --- | --- | --- |
| 更小点播文件 | 慢 preset、CRF/2-pass、优化 GOP | 编码慢、体积不定 | 同质量码率与文件大小 |
| 更低延迟 | 单遍、短 lookahead、限制 B 帧 | 压缩率下降 | 采集到显示端到端延迟 |
| 更稳弱网 | maxrate/bufsize、短关键帧 | 峰值大小与带宽波动 | 丢包/限速下卡顿 |
#### 核查与边界

| 更省 CPU | 硬件编码、合理分辨率 | 画质/特性受限 | 设备矩阵与功耗 |

下面模板只处理自有素材：输入固定为 30fps、已有正确色彩标签；若源是可变帧率或手机竖拍，要在转码前明确是否统一帧率、旋转和裁切。生产脚本还应加入输入存在性检查、输出不覆盖、运行日志、失败退出码与媒体校验，不能把长命令直接塞进不检查结果的任务调度。

```bash
# 点播 H.264/AAC 兼容模板
ffmpeg -hide_banner -y -i input.mp4 \
  -map 0:v:0 -map 0:a:0? \
  -c:v libx264 -preset slow -crf 20 -profile:v high -level:v 4.1 \
  -pix_fmt yuv420p -g 120 -keyint_min 120 -sc_threshold 0 \
  -c:a aac -b:a 160k -ar 48000 \
  -movflags +faststart output-vod.mp4

# 实时直播单遍模板：仅用于获授权的本地测试链路
ffmpeg -hide_banner -re -i input.mp4 -map 0:v:0 -map 0:a:0? \
  -c:v libx264 -preset veryfast -tune zerolatency -profile:v high \
  -b:v 2500k -maxrate 2500k -bufsize 5000k -g 60 -keyint_min 60 -sc_threshold 0 \
  -pix_fmt yuv420p -c:a aac -b:a 128k -ar 48000 \
  -f flv rtmp://127.0.0.1/live/test
```

最后建立自己的参数基线：列清目标设备、分辨率、帧率、内容类型、最大码率、GOP、预设、编码器版本和实测结果。每次改一个维度，重跑同一测试集。这样别人问“为什么用 CRF 22 而不是 20”“为什么关键帧两秒”时，能拿出质量、体积、时延和兼容性证据，而不是凭感觉。
## 阶段三：进阶——流媒体协议、直播点播架构与 DRM 防盗链（第 15–22 课）

### 第 15 课 `【核心必学】` 推流 vs 拉流全链路：采集、RTMP/RTMPS/Enhanced RTMP、FLV Tag 与播放器
**一句话：“推流”是生产者把编码流送往源站，“拉流”是播放端或下游节点从服务器取流。**

- 典型直播链路是：OBS/拍摄设备采集；编码器生成视频音频；RTMP 或更现代的入口协议送上行；源站鉴权、录制、转码并生成分发格式；CDN 边缘就近服务；观众通过 HLS、HTTP-FLV 或 WebRTC 拉流。

- 上行和下行不必用同一种协议，工程上要分别统计上行丢包/切片、源站处理耗时与下行首屏/卡顿。

- RTMP 基于 TCP，原版主要用于 FLV 风格音视频与命令交互；**`RTMPS`** 在 TLS 上承载 RTMP，保护链路但不等于内容端到端 DRM。 传统 RTMP 封装里，音频、视频、脚本等被组织成 **`FLV Tag`**，Tag 带类型、时间戳、数据长度与负载。
- **`Enhanced RTMP`** 扩展了传统 RTMP/FLV 对现代视频编码的能力，例如支持 HEVC/AV1 的工程生态，但需要推流端、服务器、分销与播放器全链支持，不能只在推流器勾一个选项就假定浏览器能播。

```text
采集/预处理 → 视频编码 + 音频编码 → RTMP(S)/SRT/WHIP 上行
→ 源站鉴权、录制、转码 → 切片/FLV/WebRTC 分发 → CDN → 播放器
```

- RTMP 的优点是生态成熟、命令简单、软件支持广；限制是 TCP 队头阻塞、连接成本与原版编码集合较旧。 若公开分发是 HTTP-FLV，浏览器不能像 RTSP 那样直接吃裸流，通常由 MSE + FLV 解复用器在 JS 中处理；移动端与 CDN 兼容需实测。
- RTMPS 只保护客户端到终结 TLS 的链路，CDN 回源与录制介质仍需单独设计访问控制与加密，且证书、时钟和 SNI 错配是常见故障。

| 现象 | 先查链路 | 证据 | 常见根因 |
| --- | --- | --- | --- |
| 推流端显示成功但无画面 | 上行到源站 | 服务日志、FLV Tag 统计 | 只推音频/编码不被支持 |
| 网页黑屏但有声音 | 浏览器到分发 | 响应头、浏览器媒体日志 | 浏览器不支持 HEVC/容器不符 |
| 越播越延迟 | 拉流端缓冲 | 端到端时间戳、缓冲曲线 | TCP 堆积、播放器追帧策略 |
| 首个观众快第二个慢 | CDN/GOP | 入房时间与关键帧距离 | GOP 过长、不同缓存键 |

做合法本地实验时，可推自有测试图案到本机 RTMP 服务，用 `ffprobe` 拉流检测，再用本地播放器对照。不要向未授权平台或陌生服务器推流；录制他人直播也须得到许可。排障先保存推流端连接日志、源站收到的编解码参数、播放端首帧时间和错误码，形成时序，而不是凭“看起来卡”改码率。
### 第 16 课 `【核心必学】` 点播与低延迟切片：HLS、EXT-X-MAP、LL-HLS、DASH 与 MPD
**一句话：HLS 把媒体切成可缓存的小段，用 .m3u8 播放列表描述顺序。**

- 传统 TS 方案每段含 PAT/PMT 等复用语信息，现代 `fMP4` 方案先用初始化段描述 codec/参数，再用媒体段承载编码帧；`EXT-X-MAP` 指明初始化段 URI，使 fMP4 切片能够自解释。

- HLS 通过普通 HTTP/CDN 分发，穿透和缓存成熟，传统延迟常在数秒到数十秒；`LL-HLS` 通过部分段、预加载提示、阻塞播放列表请求等减少等待，但需要服务端/播放器/网络一致支持，不能只看标签名字。

- `DASH` 使用 XML 形式的 **`MPD`** 清单描述 Period、AdaptationSet、Representation、SegmentTemplate/BaseURL 等。 它把视频、音频、字幕表示与时间分段解耦，支持多码率与开放标准播放器。
- HLS 与 DASH 都可采用 `fMP4`，共同点是“清单驱动的分片媒体”；差异主要在清单语法、生态、低延迟扩展与版权/播放器支持。 选择时看终端矩阵和 CDN 缓存策略，不要争论哪个协议在所有场景绝对“更强”。

| 维度 | HLS | DASH |
| --- | --- | --- |
| 清单 | `.m3u8` 文本 | `MPD` XML |
| 分片 | TS 或 `fMP4` | 多为 `fMP4` |
| 终端生态 | Apple/浏览器/电视成熟 | Web 标准广，浏览器实现依赖 MSE |
| 低延迟 | `LL-HLS` 扩展 | low-latency DASH 扩展 |
| 工程难点 | 主清单、字幕/音轨、缓存键 | Representation、时序、播放器兼容 |

- 清单中的 `BANDWIDTH`、`AVERAGE-BANDWIDTH`、分辨率、codecs 应准确，虚标会让 ABR 选层失真。 点播清单常见结束标记，直播清单随时间滚动并保留一定窗口；滚动窗口管理不当会让慢播放器请求已删除片段，出现连续 404。
- CDN 应避免错误缓存错误响应和动态鉴权响应，长视频需验证 Range 请求、分片一致性、跨域 CORS（跨域资源共享） 与跨域隔离要求。

```text
#EXTM3U
#EXT-X-VERSION:7
#EXT-X-TARGETDURATION:4
#EXT-X-MEDIA-SEQUENCE:0
#EXT-X-MAP:URI="init.mp4"
#EXTINF:4.000,
seg-000.m4s
#EXTINF:4.000,
seg-001.m4s
#EXT-X-ENDLIST
```

- FFmpeg 可以把合法输入切成 HLS，但 `-hls_time` 只是期望时长，真正的边界通常围绕关键帧，所以不保证每片精确等于参数。 应先统一 GOP 和帧率，再检查实际清单中的 `#EXTINF`、初始化段、每片时长与总时长。
- 低延迟链路还要算清单刷新、Part 时长、播放器起播缓冲与 CDN 回源，不应承诺“上 LL-HLS 就必然低于一秒”。
### 第 17 课 `【核心必学】` 低延迟贡献与安防流：SRT、RIST、RTSP、RTP、RTCP 与 SDP
**一句话：低延迟贡献与安防流：SRT、RIST、RTSP、RTP、RTCP 与 SDP。**

- `SRT` 是面向不可靠网络的低延迟传输协议，核心包括 ARQ 选择性重传、发送端缓冲、时间戳与带宽/延迟参数。 它常用于远距离现场回传、赛事与演播室，在丢包和抖动可控、足够冗余延迟下比较稳定。 `RIST` 是另一套面向专业媒体贡献的协议族，结合 RTP 生态提供重传/纠错与聚合等模式。
- 两者都不是“无视带宽”的压缩，参数如延迟窗口、MTU、加密与重传队列决定代价。

- `RTSP` 是控制协议，使用 `DESCRIBE`、`SETUP`、`PLAY`、`PAUSE`、`TEARDOWN` 等方法协商和操作媒体会话；常见监控摄像机通过 RTSP 控制，实际 RTP 数据可以走 UDP 或 TCP interleaved。
- `RTP` 承载带时间戳、序列号、payload type 的媒体包；`RTCP` 通过 SR/RR 等报告交换统计、同步信息与反馈；`SDP` 用文本描述媒体方向、地址、端口、payload 映射、时钟与属性。

WebRTC 也使用 SDP 和 RTP/RTCP 语义，但还叠加 ICE、DTLS-SRTP、SCTP 等机制。

| 协议 | 角色 | 可靠性/传输 | 典型位置 |
| --- | --- | --- | --- |
| SRT | 低延迟媒体传输 | UDP + ARQ 等 | 现场回传 |
| RIST | 专业媒体贡献 | RTP 生态 + 恢复机制 | 远程制作 |
| RTSP | 会话控制 | TCP/UDP | 摄像机/本地监控 |
| RTP | 媒体数据 | UDP，通常按序列/时间戳恢复 | 直播/通话 |
| RTCP | 控制统计与反馈 | 与 RTP 配套 | 同步、丢包、反馈 |
| SDP | 会话描述 | 文本协商 | RTSP/WebRTC |

- RTP 的序列号能发现丢包和乱序，时间戳基于媒体时钟而非墙上时间；多个流如何对齐还需 RTCP SR 提供 NTP 映射。 只根据包到达顺序播放会抖动，需要 `Jitter Buffer` 重排。 RTSP over TCP 可能降低丢包但引入队头阻塞，并非延迟一定更低。
- 抓包分析要在自有网络和授权终端上做，不使用工具窃取他人会议或安防数据。

```bash
# 仅连接本地或明确授权的 RTSP 测试源并写入自有文件
ffprobe -v error -rtsp_transport tcp -show_streams -of json "rtsp://127.0.0.1:8554/live"
ffmpeg -hide_banner -rtsp_transport tcp -i "rtsp://127.0.0.1:8554/live" -t 20 -c copy "authorized-sample.mkv"
```

- 调 SRT/RIST 时先测可用带宽、基础 RTT、丢包率、抖动和 MTU，再决定端到端冗余。 传大帧或加密会扩大包尺寸，隧道/VPN 封装还可能分片。 监控链路要配置认证、网络隔离与最小权限，默认关闭公网管理口；RTSP 的 URL 若含账号密码，不要写进日志、工单或 Git。
- 延迟目标应与安全、稳定和恢复窗口一起验收。
### 第 18 课 `【核心必学】` 自适应码率 ABR Ladder 设计与多码率切换平滑性
#### 核心内容

**一句话：ABR Ladder 是同一内容的多档分辨率、码率与编码参数集合。**

- 常见起点是 1080p 高码率、720p 中档、480p 与更低档，但具体分档由画面、设备和带宽分布决定。低档不应只是把 1080p 用同一 CRF 随便压，而是从高质量母版按目标分辨率单独编码；编码器在更小分辨率下需要重新优化量化与心理视觉参数。
- 档位太多增加转码和存储成本，档位间隔过小会让切换频繁而无明显收益。

- 平滑切换依赖三件事：各表示时间轴一致；切片边界上的关键帧/IDR 对齐；播放器 ABR 算法有合理吞吐历史和缓冲判断。
- 常见做法是固定帧率、GOP 秒数，使用 `-sc_threshold 0` 禁用场景切换自动增插入关键帧，再用 segment/HLS 参数保证切片边界；但 `-g` 与时间边界仍会受帧率和起点影响，要实测清单。 音轨可独立成一组或随视频分别表示，切换视频不应重启音频导致爆音。

| 目标档位 | 建议原则 | 误用后果 |
| --- | --- | --- |
| 低档 | 保字幕/人脸和运动可懂 | 分辨率/码率过低导致糊成块 |
| 中档 | 与低档有清晰增益 | 只改容器名或轻微码率导致无感 |
| 高档 | 留给稳定大屏与好网络 | 峰值过高拖累所有档位对齐 |
| GOP | 切层边界对齐 | P 帧参考跨层导致黑屏/卡顿 |

- ABR 算法通常根据估算吞吐、缓冲水位、丢弃风险与保守系数选层。 吞吐短时冲高就可能切到高档，随后缓冲下降再切回，形成振荡；应关注稳定时间、切换次数、启动层和切换后卡顿。 服务端可以给清单准确带宽和优先级，但播放器最终还会参考设备解码能力、屏幕尺寸、节电和省流设置。 ABR 的目标是体验最好，不是永远选择最高清晰度。

```bash
# 同一母版独立生成三档视频，生产时按目标帧率与 GOP 校验边界
ffmpeg -i master.mp4 -map 0:v:0 -vf scale=1920:1080:force_original_aspect_ratio=decrease -c:v libx264 -preset medium -b:v 5000k -maxrate 5350k -bufsize 7500k -g 120 -keyint_min 120 -sc_threshold 0 -pix_fmt yuv420p v1080.mp4
ffmpeg -i master.mp4 -map 0:v:0 -vf scale=1280:720:force_original_aspect_ratio=decrease -c:v libx264 -preset medium -b:v 2800k -maxrate 3000k -bufsize 4200k -g 120 -keyint_min 120 -sc_threshold 0 -pix_fmt yuv420p v720.mp4
ffmpeg -i master.mp4 -map 0:v:0 -vf scale=854:480:force_original_aspect_ratio=decrease -c:v libx264 -preset medium -b:v 1200k -maxrate 1320k -bufsize 1800k -g 120 -keyint_min 120 -sc_threshold 0 -pix_fmt yuv420p v480.mp4
```

#### 核查与边界

- 验收矩阵应包含 5Mbps、2Mbps、800kbps 与高丢包/高抖动条件，记录起播时间、实际表示、切换次数、rebuffer、码率浪费和最低可看画质。 音频常见按较低码率单档，若为多语言/多音轨则单独对齐时间。 不要把同一 GOP 参数复制到 25/30/60fps 却不改帧数，否则切片秒数不一致，切层仍会失败。
### 第 19 课 `【核心必学】` 本地一键实验平台：nginx、SRS、ZLMediaKit、MediaMTX 与 OBS 推拉闭环
**一句话：本地一键实验平台。**

- 学习协议最快的方法是在隔离的本机或实验网络搭上行走通：推流端、媒体服务器、分发与播放器四段。
- `nginx` 配合 RTMP 模块或 HLS 静态服务适合理解 HTTP 切片；`SRS` 面向直播集群有 RTMP、HTTP-FLV、HLS、WebRTC 等能力；`ZLMediaKit` 强调多协议接入与媒体转换；轻量 `MediaMTX` 适合 RTSP/RTMP/HLS/WebRTC 等快速实验。
- 每个项目支持的协议矩阵随版本与构建开关变化，落地前以对应版本的官方文档和配置示例为准。

实验环境不要把管理端口、默认密码和不必要协议暴露到公网。只从项目官方发布渠道获取软件，核对版本与校验信息；容器映射端口限定到本机，配置文件中的密钥使用环境变量或本地不入库文件。推流只使用自拍测试图案、合法音乐或明确授权素材。OBS 的推流地址与服务密钥只是入口配置，不应截图外泄。

| 组件 | 适合观察什么 | 优点 | 实验注意 |
| --- | --- | --- | --- |
| nginx | HLS 缓存、静态分发、Range | 部署熟悉 | 默认不含所有媒体协议 |
| SRS | RTMP/FLV/HLS/WebRTC 联动 | 直播功能集中 | 按版本核对模块与参数 |
| ZLMediaKit | 多协议接入/转协议 | 协议覆盖广 | 关注线程、端口与权限 |
| MediaMTX | 轻量多协议闭环 | 单二进制、易教学 | 不把轻量当大规模结论 |
| OBS | 采集、编码、推流 | 观察参数直观 | 关闭无关来源，保护隐私 |

- 最小实验依次做：本地启动服务；推入带秒表/色条的合法测试流；检查服务日志是否收到音视频；分别拉取 HLS 与另一种协议；比较端到端画面；切断网络看恢复；最后保存各组配置和日志。 秒表测试要避免拍摄屏幕造成的反馈环和自身延迟，最好让测试源与计时器同屏，或使用两台已校准设备。
- 手机拍摄画面测延迟是粗略法，采样率和刷新率会造成几帧误差。

```bash
# 命令名称取决于所装服务，以下只展示 FFmpeg 侧可复现的本地推拉动作
ffmpeg -hide_banner -re -f lavfi -i testsrc2=size=640x360:rate=30 -f lavfi -i sine=frequency=1000:sample_rate=48000 -t 60 -c:v libx264 -preset veryfast -tune zerolatency -g 60 -keyint_min 60 -sc_threshold 0 -pix_fmt yuv420p -c:a aac -b:a 96k -f flv rtmp://127.0.0.1/live/test
ffprobe -v error -show_streams -of json rtmp://127.0.0.1/live/test
```

实验报告不要只写“成功”。至少列出软件版本、协议/端口、关键配置、推流参数、拉流方式、首帧时间、端到端近似延迟、断网恢复时间、CPU/内存和失败日志。这样换到生产时才能判断瓶颈来自软件、编码、网络还是播放器。工具跑起来只是开始，可观察、可复现并懂得边界才是工程能力。
### 第 20 课 `【核心必学】` 弱网抗丢包三板斧：FEC、ARQ、NACK 与 Jitter Buffer

- 实时媒体用 UDP 是为了避免 TCP 丢一个包后整条字节流等待重传造成的队头阻塞，但 UDP 不自动补包。 **ARQ** 是发送端保留历史包，接收端发现缺口后请求重传；WebRTC 的 **`NACK`** 就是带序列号反馈的快速否定确认，适合低成本恢复少量包。
- `FEC` 是前向纠错，发送额外冗余包，使接收端在设定丢包模式内直接恢复，不用等 RTT；代价是持续带宽和编解码复杂度。 二者不互斥，策略应随丢包率、RTT、关键帧与延迟预算切换。

- **`Jitter Buffer`** 是接收端的等待队列，把乱序、早晚不一的包按媒体时间重排，再平滑交给解码器。 缓冲太小，抖动会变成卡顿/丢帧；太大，端到端延迟增加。 Jitter Buffer 不是越大越安全，它需要通过到达时间、序列号和播放时钟动态调整。
- 音频通常比视频更不能容忍直接丢帧，因此有丢包隐藏、变速补偿与冗余编码；视频则要区分 P 帧和 IDR，关键参考丢失可能使整段 GOP 花屏。

| 机制 | 主要恢复对象 | 延迟成本 | 带宽成本 | 失败边界 |
| --- | --- | --- | --- | --- |
| `FEC` | 可预测的随机丢包 | 组块/解码等待 | 额外冗余 | 突发丢包超纠错能力 |
| `ARQ` | 少量可重传包 | 至少一个 RTT | 少量重传 | 超时或关键帧已过显示期 |
| `NACK` | RTP 序列缺口 | 重传窗口 | 少量 | 重传太晚无意义 |
| Jitter Buffer | 乱序与抖动 | 排队等待 | 无 | 设置过小或过大 |

- 设计抗弱网要区分“恢复完整”和“按时显示”。 一个包 500ms 后补到，但画面早已应显示，补回也不能让用户回到过去；这时应丢弃、做错误隐藏或请求关键帧/降低码率。 音频与视频的包头、重传优先级也不同，不能只统计 UDP 丢包率。
- 网络拥塞时盲目追加 FEC 会增加带宽，进一步恶化拥塞，因此反馈与带宽控制必须联动，第 28 课会从 WebRTC 角度深入。

```text
接收序列：1 2 4 5 7 6 8
乱序到达：1 2 4 5 7 6 8
缺口判断：缺 3
选择：FEC 可恢复则立即恢复；否则发 NACK(3) 并设置重传截止时间
超时：若 3 尚未到且播放时限已到，隐藏/丢弃并请求关键帧或降档
```

实验应模拟随机丢包、突发丢包、乱序、延迟抖动和带宽限速，而不只是“拔网线”。记录恢复率、首帧、卡顿、码率、RTT 与延迟分布；对授权测试内容观察字幕、人脸和运动是否受损。生产设置要给重传与抖动缓冲预算上限，避免弱网恢复机制反而把延迟越积越高。
### 第 21 课 `【核心必学】` 内容安全与授权边界：EXT-X-KEY、AES-128、SAMPLE-AES、CENC 与主流 DRM

- 内容保护分三个不同层次：传输安全用 HTTPS/TLS 防止链路窃听；访问控制用 **`auth token`**、短期签名 **`signed URL`**、Cookie/会话与地域/设备策略限制谁能请求；版权保护用加密和密钥管理保护媒体本体。 三者不能互相替代。
- 只有 HTTPS 没有授权可能被直接转发；只有签名 URL 也不代表视频内容被加密；授出 token 的同一观众仍可能尝试外传，因此要结合短有效期、设备并发限制、水印与日志审计。

- HLS 的 **`EXT-X-KEY`** 可声明加密方法和密钥获取 URI，常见 **`AES-128`** 对媒体段整体加密；**`SAMPLE-AES`** 以样本/奈尔古长度为单位加密，适配某些编码内负载并在商业 DRM 中被扩展。
- DASH/ISO BMFF 常见 **`CENC`**（Common Encryption）保护方案，把受保护样本映射到 `pssh`、密钥 ID 与加密信息。

`Widevine`、`FairPlay`、`PlayReady` 是不同 DRM 系统与许可生态，浏览器/平台和打包工具支持不同，不能写成“换成某个名字就能全平台播放”。

| 层次 | 机制 | 解决的问题 | 不能解决的问题 |
| --- | --- | --- | --- |
| 传输 | HTTPS/RTMPS/DTLS-SRTP | 链路窃听/篡改 | 已授权端二次传播 |
| 访问 | token、signed URL、鉴权 | 未授权请求 | 已解码画面盗录 |
| 版权 | AES/CENC + DRM 许可 | 内容本体保护与策略 | 屏摄/模拟孔等所有泄漏 |
| 追溯 | `watermark`、会话标识 | 泄漏定位 | 不能代替预防与法务流程 |

- 本课只讲合规部署与验证：使用自有测试内容、由授权 DRM 服务签发许可，不在客户端日志打印密钥，不在清单暴露长期共享 secret，不尝试破解、绕过或剥离任何 DRM。 遇到受 DRM 保护的素材，不应以“转码/录屏”为名规避。
- 安全方案需法务、版权方、平台和 DRM 供应商共同确认；技术实现必须使用官方 SDK/打包链，保留许可审计日志并限制密钥权限。

- `signed URL` 应由服务端对资源、用户/会话、过期时间、用途和必要时 IP/设备摘要签名，验证端做恒定时间签名比较、时钟容忍与重放控制。 URL 会进入浏览器历史、代理日志和 Referer，不要包含长期密钥。 防盗链的 `Referer` 检查容易被伪造，只能作为辅助。
- 可见或隐式 `watermark` 可帮助泄露追踪，但要告知合法用户并满足隐私规则；未经授权给他人内容加水印后分发属于侵权，不是“安全研究”。

```text
# 合规验证清单（不在生产日志输出 secret 或完整许可证）
[ ] 请求是否经 HTTPS 且证书链正确
[ ] token 是否短期、绑定会话、可撤销并有签名校验
[ ] 清单与分片是否都鉴权，而不是只保护 m3u8
[ ] CENC/AES 打包是否由获授权的官方工具完成
[ ] 许可服务是否最小权限、密钥分级管理、审计留痕
[ ] 是否禁止下载/破解/绕过教学，并告知合法使用范围
```
### 第 22 课 `【核心必学】` FFmpeg LGPL vs GPL、--enable-nonfree 与编解码 patent 商用合规红线
**一句话：FFmpeg LGPL vs GPL、。**

- FFmpeg 项目本身提供不同许可证配置下的构建，但具体二进制是否 LGPL、GPL 或含 nonfree 组件，要看其实际编译开关、启用库与分发文本，不能只看“FFmpeg 是开源”就得出结论。
- 一般来说，启用 `--enable-gpl` 并静态/动态组合 GPL 组件会要求遵守 GPL 条款；某些外部库或驱动选项与再分发条件相关，`--enable-nonfree` 明确会让生成的组合不再可按 FFmpeg 的自由软件许可再分发。 这里只建立风险识别框架，法律结论必须由律师和最新许可文本确认。

- 软件许可证和编解码专利是两条不同轴。 H.264/H.265、AAC 等标准可能涉及 `patent` 池、地区、产品形态、数量与有效期，某个编码器是开源/免费下载，不表示其编码标准在目标市场不需要许可。
- `libx264`/`libx265` 的构建许可、FFmpeg 启用选项、硬件编码器固件/驱动条款、移动平台商店政策也可能分别约束分发。 只给“cargo-cult”命令而不记录构建与来源，会给商业产品埋下不可审计风险。

| 风险维度 | 要问的问题 | 证据 | 修正方向 |
| --- | --- | --- | --- |
| 软件许可 | 二进制/源码怎样链接分发？ | `-buildconf`、LICENSES、SBOM | 选择合规构建与发布方式 |
| 专利/标准 | 编码器、地区、用途是否需授权？ | 法务意见、许可方条款 | 商业许可或替代编码策略 |
| 平台/商店 | 是否允许该解码/动态库？ | 官方政策与设备支持 | 用系统能力或服务端转码 |
| 内容版权 | 素材、字体、音乐、字幕有权吗？ | 授权书/许可元数据 | 替换或取得书面许可 |
| 隐私 | 音视频采集、留存、跨境是否合规？ | 同意记录、数据地图 | 最小化、加密与撤回机制 |

```bash
# 合规审计时保存“是什么构建”，而不是只保存 ffmpeg -version 第一行
ffmpeg -hide_banner -version
ffmpeg -hide_banner -buildconf
ffmpeg -hide_banner -L
```

- 生产流水线应有构建来源、哈希、许可证清单、第三方组件清单、启用配置和升级记录。 禁止通过修改日志、移除版权声明、下载不明二进制或声称“开源等于零许可”来规避。 若需分发，先让法务审查 FFmpeg 构建、各库链接方式、标准许可与目标平台规则；若不确定，可将高风险转码放在受控服务端并核实云端条款，但这也不是自动免责。
- 最终以律师与最新官方许可文本为准。
## 阶段四：深入——FFmpeg libav* C API 与 WebRTC 实时通信深水区（第 23–32 课）

### 第 23 课 `【进阶精通】` libav* 六大核心库架构：libavformat、libavcodec、libavutil、libswscale、libswresample 与 libavfilter
#### 核心内容

**一句话：FFmpeg 命令行只是对 libav 的编排器。**

- **`libavformat`** 负责容器/协议的 I/O、解复用与复用；**`libavcodec`** 提供编码器、解码器、码流过滤与包/帧模型；**`libavutil`** 放公共类型、内存、时间基、像素/采样描述、帧缓冲、选项和日志；**`libswscale`** 做图像缩放与像素格式/色彩转换；**`libswresample`** 做音频重采样、声道布局与采样格式转换；**`libavfilter`** 建立滤镜图处理音视频帧。
- 理解依赖方向比背头文件重要：应用层建立上下文，编码库持有编解码状态，util 类型在各层传递。

- 一次转码可以这样串联：`avformat_open_input` 打开输入；读流信息；选择流；`avcodec_open2` 打开解码器；`av_read_frame` 得到压缩 `AVPacket`；send/receive 解码成 `AVFrame`；必要时用 `SwsContext`/`SwrContext` 转换；滤镜图处理；送入编码器生成包；写进输出 muxer。
- 音频与视频通常各自有独立时间基、队列和线程，最后通过同步调度输出，不能假设读包顺序就等于显示顺序。

| 库 | 主要对象/职责 | 常见错误 |
| --- | --- | --- |
| `libavformat` | 输入输出上下文、流、packet 读取/写入 | 忘清理重入的 packet；忽略错误返回值 |
| `libavcodec` | codec context、编码/解码 API、parser | 丢 context 状态；混用旧函数 |
| `libavutil` | 时间基、frames、refcount、字典、日志 | 手写像素/采样假设 |
| `libswscale` | `SwsContext` | 转换顺序和 range 不清 |
| `libswresample` | `SwrContext` | 忽略声道布局与延迟 |
| `libavfilter` | graph、输入/输出 pad | 未 negotiate 格式就硬接 |

- 现代 FFmpeg 编码/解码优先使用 send/receive API，便于处理一个 packet 产生多帧、一个 frame 产生多包和 EAGAIN 状态。 日志通过 `av_log_set_level` 和回调接入项目日志系统，不要静默吞掉错误。
#### 核查与边界

- 线程、硬件设备、codecpar 参数集、时间基都要显式处理：`AVCodecParameters` 描述流参数，`AVCodecContext` 保存 codec 实例，二者不能互相替代。 后面的模板会以最小闭环展示资源所有权。

```c
/* 概念骨架：库之间的关系，不是完整可编译程序 */
AVFormatContext *fmt = NULL;
AVCodecContext *dec = NULL;
AVPacket *pkt = av_packet_alloc();
AVFrame *frame = av_frame_alloc();

int ret = avformat_open_input(&fmt, path, NULL, NULL);
if (ret < 0) goto fail;
ret = avformat_find_stream_info(fmt, NULL);
if (ret < 0) goto fail;
/* 根据 fmt->streams[i]->codecpar 找解码器并创建 dec */
/* 读 packet -> send_packet -> receive_frame，再处理/同步/或重编码 */
fail:
av_frame_free(&frame);
av_packet_free(&pkt);
avcodec_free_context(&dec);
avformat_close_input(&fmt);
```

- 工程上要把“成功打开输入”“成功找到流”“成功打开编解码器”“成功写出 trailer”作为不同阶段记录，因为失败时资源释放责任不同。 用 AddressSanitizer/Valgrind 等工具检查泄漏与越界时，也必须遵守项目环境和工具许可。
- 最小闭环先用纯 C 读取、解码、打印参数、释放，不急于把滤镜、音频和线程一次塞满。
### 第 24 课 `【进阶精通】` C 解封装与软硬件解码骨架：AVFormatContext、AVCodecContext、AVPacket、AVFrame 与 SwsContext/SwrContext
#### 核心内容

**一句话：C 解封装与软硬件解码骨架。**

- 核心对象有明确生命周期。 **`AVFormatContext`** 保存输入/输出容器与流；`avformat_open_input` 成功后由 FFmpeg 创建或填充，最终用 `avformat_close_input`。
- **`AVCodecContext`** 用 `avcodec_alloc_context3` 创建，再由 `avcodec_parameters_to_context` 从流参数初始化，最后 `avcodec_open2`。

**`AVPacket`** 持有压缩数据及其 timestamp，读循环中每次读取后都应 `av_packet_unref`；**`AVFrame`** 持有解码后的原始媒体，通常由引用计数管理，处理完后 `av_frame_unref`。

- `av_read_frame` 成功返回后，packet 属于调用者；返回 `AVERROR_EOF` 表示输入结束，其他负值要记录并区分网络错误、截断和参数错误。
- 解码不是“送一个包必须出一帧”：`avcodec_send_packet` 可能返回 `AVERROR(EAGAIN)`，也可能一个包触发延迟帧；`avcodec_receive_frame` 可能返回 `EAGAIN` 或 EOF。

标准循环是先发送当前包，再持续接收所有可用帧；输入结束后给解码器发送 NULL packet 进入 drain，再接收尾部帧。

- SwsContext 处理视频转换，创建前要从源帧与目标尺寸/像素格式协商，转换时传源地址与行跨度，输出后明确目标色彩属性。 SwrContext 处理采样率、布局和格式，复杂配置要用 `swr_alloc_set_opts2` 或当前推荐 API，处理结束后还要 drain 重采样器缓冲的尾部音频。
#### 核查与边界

- 音频布局在新版 FFmpeg 迁移到 `AVChannelLayout`，不要继续硬编码已废弃字段。

```c
/* 解码核心循环：省略错误输出和具体业务处理 */
while (1) {
    int ret = av_read_frame(fmt, pkt);
    if (ret == AVERROR_EOF) break;
    if (ret < 0) goto fail;
    if (pkt->stream_index == video_index) {
        ret = avcodec_send_packet(dec, pkt);
        if (ret < 0 && ret != AVERROR(EAGAIN)) {
            av_packet_unref(pkt);
            goto fail;
        }
        while ((ret = avcodec_receive_frame(dec, frame)) >= 0) {
            /* frame 生命周期内转换为项目格式或送给渲染队列 */
            av_frame_unref(frame);
        }
        if (ret != AVERROR(EAGAIN) && ret != AVERROR_EOF) {
            av_packet_unref(pkt);
            goto fail;
        }
    }
    av_packet_unref(pkt);
}
/* 再调用 avcodec_send_packet(dec, NULL)，并循环 receive_frame 直到 EOF */
```

- `SwsContext` 的源参数要来自真实帧（包括宽度、像素格式、矩阵、range），不是想当然写 `yuv420p`。 目标是传给编码器或平台的 `NV12`、`RGBA` 时，要核算 stride/行对齐，硬件帧还要经过下载/映射。 若只改分辨率不改格式，也仍要明确是否需要色彩空间转换。
- `SwrContext` 同理，声道数不等于布局语义；未知布局要查清再转换。

- 错误处理应列出 context、API、返回值四字符错误与可读 `av_strerror`，并在 allocation 失败时安全释放。 不要把 `AVPacket` 的 data 当长期缓存：它可能指向 demuxer 内部缓冲，unref 后失效。 需要异步使用应引用或复制到项目自己的 ownership 结构。
- 解码帧也不能在 GPU 上传前释放。 最小编译实验只在具备 FFmpeg 开发包时由用户环境执行，本课不要求自动编译。
### 第 25 课 `【进阶精通】` 音画同步终极解密：AV_TIME_BASE、time_base、PTS/DTS、AV Sync 与 audio master

时间基是“整数刻度对应多少秒”。`libavutil` 定义 **`AV_TIME_BASE`**，通常为 1,000,000，表示 FFmpeg 某些全局时间值以微秒为刻度；每个 `AVStream.time_base` 与 codec packet/frame 的时间基可能不同，不能把不同上下文中的 PTS 直接相减。

换算公式是时间秒数等于 timestamp 乘以该时间基的分子再除以分母。分辨率和帧率无法替代时间基，编辑器产出的可变帧率流尤其如此。

- PTS 是显示时间，DTS 是解码时间。 含 B-frame 时，图像必须按参考关系解码，却按另一顺序显示，所以 DTS 可早于/不同于 PTS。
- packet 的 time_base 通常来自 stream，解码 frame 的 `best_effort_timestamp` 或 `pts` 需按 frame 的 time_base 解释。

编码器还会延迟若干帧，不能因为首帧 PTS 是 0 就认为采集与显示无延迟。零时间戳、负 PTS、不连续时间戳与 wrap 都要在 demux 后检查。

- `AV Sync` 是把音频和视频都映射到同一主时钟。 常见 `audio master` 以正在播放的音频时钟为基准：音频设备按采样率稳定推进；视频帧 PTS 早于主时钟过多就丢帧，稍晚就等多一会儿，落后超过阈值则追赶。
- 人耳对音频变速、爆音和断点非常敏感，人眼对单帧延迟相对容忍，所以以音频为主时钟较常见；无音频或视频主导场景可用外部/视频时钟。 目标是可感知的 `lip sync` 容差内稳定，不是每帧绝对同时。

```text
media_time(seconds) = timestamp × time_base.num ÷ time_base.den

video_delta = video_pts_seconds - master_clock_seconds
if video_delta > EARLY_THRESHOLD: 等待
if video_delta < LATE_THRESHOLD: 丢当前帧或跳帧追赶
else: 正常显示
```

| 问题 | 常见根因 | 检查 |
| --- | --- | --- |
| 一两秒后越差越多 | 时间基混用/音频时钟跟错 | 打印各流 PTS、实际采样推进 |
| 突发漂移 | 丢帧策略或设备时钟漂移 | 队列水位、设备 callback 时间 |
| 仅开头不同步 | 启动缓冲与首帧对齐错误 | 音频首采样与视频首显示时间 |
| B 帧花屏 | 把 PTS 当解码顺序 | packet DTS/解码队列 |

- WebRTC/播放器/FFmpeg 播放器对同步的做法不同，但核心都是统一时间轴和处理抖动。 实现时把主时钟封装成可查询对象，记录音频设备已播放到哪一采样、视频帧预期显示时刻与当前渲染进度。 不要简单按系统 `sleep(1/fps)` 推所有帧，因为逐帧误差会累积；要基于单调时钟与媒体时间计算目标时刻。
- 测试需覆盖暂停、seek、倍速、蓝牙音频延迟、设备切换和系统卡顿。
### 第 26 课 `【进阶精通】` WebRTC 核心 API 与信令流：getUserMedia、RTCPeerConnection、RTCDataChannel 与 Offer/Answer
#### 核心内容

**一句话：WebRTC 核心 API 与信令流。**

- 浏览器侧先用 **`getUserMedia`** 请求摄像头/麦克风约束，得到 `MediaStreamTrack`。 约束不是命令，设备可能拒绝、降级或不满足；应检查实际 `track.getSettings()`，处理权限拒绝、设备占用和用户停止共享。
- **`RTCPeerConnection`** 管理 ICE、DTLS、SRTP、编解码协商和收发轨道。

它不会自动找到双方：应用要通过自己的信令服务交换 SDP 与 ICE candidate，信令可用 WebSocket，但协议选择不是 WebRTC 标准强制。

- 呼叫方创建 Offer，设置本地描述，经信令送给被叫；被叫设置远端描述，创建 Answer 并送回；双方接收 answer 后完成协商。
- **`Trickle ICE`** 表示 candidate 发现一个就发一个，而不是等全部收集完；对端需在 remote description 就绪后正确加入 candidate，并处理早到 candidate 的排队。

Offer/Answer 会受协商状态、重复调用、 glare 和轨道方向影响，不能把信令当简单字符串互转而不管理会话 ID。

- **`RTCDataChannel`** 复用已建立的 SCTP over DTLS 传输，提供可靠/不可靠、有序/无序等属性，适合游戏指令、白板和控制消息，不经过媒体转码器。 数据通道是否可靠由 channel 配置决定，仍受拥塞和最大消息大小影响；大文件不应一次塞几十 MB，应分块、流控并加应用层校验。
#### 核查与边界

- `SCTP` 建立与复用由浏览器管理，但应用必须明确 ordered/maxRetransmits/maxPacketLifeTime 等语义。

```javascript
// 仅为 API 流程骨架；信令发送函数由合法应用自行实现
const pc = new RTCPeerConnection({ iceServers: [] });
const stream = await navigator.mediaDevices.getUserMedia({ audio: true, video: true });
for (const track of stream.getTracks()) pc.addTrack(track, stream);

pc.onicecandidate = (event) => {
  if (event.candidate) sendSignal("candidate", event.candidate.toJSON());
};
pc.ontrack = (event) => {
  attachRemoteStream(event.streams[0]);
};

const offer = await pc.createOffer();
await pc.setLocalDescription(offer);
sendSignal("offer", pc.localDescription);
// 收到 answer 后：await pc.setRemoteDescription(answer)
// 收到 candidate 后：await pc.addIceCandidate(candidate)
```

- 生产信令应是权威会话管理：鉴权、房间/角色校验、转交白名单字段、幂等重连、超时与清理；不能把任意 candidate/SDP 消息广播给所有人。 SDP 暴露媒体能力、网络候选与 ICE 凭证，需最小化日志与访问范围。
- HTTPS 是 getUserMedia 的安全上下文要求之一，本地开发可有受控例外，线上必须使用安全传输。 页面关闭时停止本地 track、关闭 peer 与 data channel，否则相机灯和数据连接会残留。
### 第 27 课 `【进阶精通】` NAT 穿透实战：ICE、STUN、TURN、coturn、Trickle ICE 与候选类型
#### 核心内容

**一句话：终端常在 NAT 后，内网地址不能直接被对端访问。**

- **ICE** 收集多种候选并成对检测连通性：**`host candidate`** 是本地接口地址，`srflx` 是经 **`STUN`** 观察到映射后的服务器反射地址，`relay` 是经 **`TURN`** 分配的中继地址。

- 候选没有“找到一个就成功”，连接检查会在组合对中选可用路径；ICE 状态从 checking 到 connected/completed，失败时才进入 failed。 候选类型优先级、网络切换和同网段路径都会影响最终选择。

- `Symmetric NAT` 可能对每个目标映射不同公网端口，使 STUN 预测的端口无法被外部直接访问；企业防火墙也可能只允许 443/TCP 或阻止 UDP。 此时 TURN 中继是可靠兜底。 TURN 需要认证、带宽与近端部署，媒体经 relay 会增加成本和时延，所以不能因为想省钱就把 TURN 全删掉。

`Trickle ICE` 让候选渐进交换，减少等待全部收集的时间；但如果应用在 ICE 尚未完成时误判失败或丢弃早到候选，表面上“有 Trickle”反而更难连通。

- `coturn` 是常见开源 TURN/STUN 服务。 生产配置应使用长期密钥生成的短期 HMAC 凭证、限制 realm/端口/允许转发范围、限制配额与日志敏感信息、强制 TLS 时正确配置证书和时钟。
- UDP/TCP/TLS 中继端口范围、防火墙、云安全组、Docker NAT 与公网 IP/内网 IP 映射必须一致。 不要让未授权公网用户匿名开放中继，否则会被当作流量代理。 本课不提供任何公网扫描或未经授权的渗透步骤。

| 候选 | 来源 | 直接性 | 适用/代价 |
| --- | --- | --- | --- |
| host | 本地接口 | 通常最高 | 局域网直连 |
| srflx | STUN 映射 | 中 | P2P 打洞候选 |
| relay | TURN 分配 | 通常最低 | 严格 NAT/防火墙兜底 |
#### 核查与边界

| mDNS host | 浏览器隐私地址 | 依网络 | 局域网发现 |

```javascript
const pc = new RTCPeerConnection({
  iceServers: [
    { urls: ["stun:stun.example.invalid:3478"] },
    {
      urls: ["turn:turn.example.invalid:3478?transport=udp"],
      username: "短期凭证由服务端下发",
      credential: "短期凭证不写死在前端源码",
    },
  ],
  iceTransportPolicy: "all",
});

pc.oniceconnectionstatechange = () => {
  console.log("ICE", pc.iceConnectionState);
};
pc.onconnectionstatechange = () => {
  console.log("PC", pc.connectionState);
};
```

- 排障用 `chrome://webrtc-internals` 或等价工具观察：双方收集到哪些候选、pair 是否 survived、ICE state、DTLS/transport state、selected candidate pair、发送/接收字节和 RTT。
- 公网始终黑屏先确认是信令未到、候选为空、权限/证书失败还是 ICE pair 没通；再检查服务器公网地址、端口范围、凭证时间和时钟。 不要只看 `new RTCPeerConnection` 对象是否创建成功，那只是准备阶段。
### 第 28 课 `【进阶精通】` 安全传输与弱网反馈：DTLS-SRTP/SRTCP、NACK、PLI/FIR、FEC、REMB、TWCC、GCC 与 BWE
#### 核心内容

**一句话：WebRTC 媒体实际走 RTP，但先用 DTLS 握手派生 SRTP 密钥。**

- **`DTLS`-`SRTP`** 保护 RTP 负载、头部认证与防重放；控制反馈走 **`SRTCP`**，同样受保护，不应把它与浏览器访问的 HTTPS 信令混为一谈。 SRTP 保护传输，不替代应用对摄像头/麦克风的授权、房间权限、录制同意和内容加密策略。

- STUN/TURN 凭证、DTLS 指纹、ICE 绑定与 SDP 都需正确验证，生产日志避免打印密钥材料。

- 视频恢复与控制有多种消息。 接收端发现丢包可发 **`NACK`** 请求重传；解码器无法从损坏/缺口继续恢复时，发送 **`PLI`**（图像丢失指示，简称 picture loss indication）；**`FIR`** 用于请求关键帧/序列重置等，具体上下文随协议和实现。 PLI/FIR 不能每秒高频发送，否则编码器不断做重型关键帧，带宽暴涨。
- `FEC` 提供冗余包，是在重传来不及时的另一选择。

- 带宽控制有历史机制和现代路径。 **`REMB`** 通过 RTCP 接收端估计可用带宽；**`TWCC`**（Transport Wide Congestion Control）对 RTP 包做传输级到达时间反馈，是 WebRTC 拥塞控制的重要输入。
- `GCC`（Google Congestion Control）结合延迟梯度、丢包和 acked bitrate 估算带宽；**`BWE`** 是 Bandwidth Estimation，估计结果驱动编码器目标码率与 Simulcast 层选择。
- 算法不是“看到丢包就降一半”这么简单：延迟上升可能早于丢包，降得太慢会塞爆队列，降得太快又伤画质。

| 机制 | 方向/范围 | 目标 | 代价或误用 |
| --- | --- | --- | --- |
| `NACK` | 接收端反馈接收端 | 补少量丢失包 | RTT 太长发来已晚 |
| `PLI`/`FIR` | 接收端到发送端 | 请求恢复点 | 频繁请求造成关键帧风暴 |
| `FEC` | 发送端额外发送 | 抗丢包 | 固定带宽开销 |
| `REMB` | RTCP 接收估计 | 给发送端带宽建议 | 旧/新实现兼容性 |
| `TWCC` | 传输层反馈 | 延迟/到达时间/丢失细节 | 依赖扩展协商与实现 |
#### 核查与边界

| `GCC` | 发送端控制 | 动态目标码率 | 调参需真实网络数据 |

```javascript
// 发送端通过 getStats 观察估算，不要从浏览器私有实现名硬编码唯一指标
const stats = await pc.getStats();
stats.forEach((report) => {
  if (report.type === "candidate-pair" && report.nominated) {
    console.log(report.availableOutgoingBitrate, report.currentRoundTripTime);
  }
  if (report.type === "outbound-rtp") {
    console.log(report.bytesSent, report.packetsSent, report.keyFramesEncoded);
  }
});
```

- 真实排障要看时间序列：丢包率、RTT、抖动、发送码率、编码目标码率、帧率/QP、NACK 发送/重传、PLI/FIR、Jitter Buffer 延迟与可用带宽。 单点截图无法说明拥塞。 网络模拟应在自有测试环境限制上下行、加入延迟和丢包，观察算法能否收敛，而不是在用户真实网络人为制造故障。
- 浏览器编码器的码率调整、Simulcast 开关与平台实现有关，应用层不能假设每个浏览器的内部策略完全一致。
### 第 29 课 `【进阶精通】` WebRTC 3A 音频引擎与抗抖动：AEC、ANS、AGC、NetEQ 与移动音频
**一句话：能力对象要动态查询：不是每台设备都支持全部约束，浏览器可能忽略或调整请求。**

- 语音链路的“3A”通常指 **`AEC`** 声学回声消除、**`ANS`** 自动噪声抑制和 **`AGC`** 自动增益控制，但浏览器/平台可能用不同实现名称。 AEC 要参考扬声器播放信号，从麦克风混合信号中消除回声，因此需要正确的播放/采集时钟、硬件回声参考与延迟估计；只开一个布尔开关不代表回声一定消失。
- 耳机、免提、蓝牙延迟、设备切换和双讲会让固定延迟假设失效。

- ANS 降低风扇、空调和背景噪声，但降噪过强会把辅音、气息和音乐削掉，导致语音识别或听感退化；会议产品应暴露低/中/高或关闭选项。 AGC 把过小和过大的语音拉到合理响度，快速增益会泵动噪声，多个近端共用同一增益可能把安静者压低。 实际系统还要做回声路径变化检测、舒适噪声、削波保护、静音检测与多路混音。
- 不同平台的“voice processing”管线可能相互重复，原生层和 WebRTC 层同时 AEC/ANS 未必叠加得更好。

- **`NetEQ`** 是 WebRTC 生态经典的音频抖动缓冲与解码后处理思想：动态调整缓冲、对迟到语音做包内插/伸展、丢包时用舒适噪声或语音重复隐藏，并以低延迟恢复清晰。 它不是简单把 packet 放进固定 100ms 队列。
- Opus 的丢包隐藏、自适应码率和 DTX/静音优化也与网络反馈联动；静音省码率必须确保 VAD 不把轻声说话误删。 移动音频有 AAudio/Oboe 等低延迟路径，时钟漂移和 callback 线程约束会在第 32 课继续讨论。

| 能力和失败 | 典型现象 | 排查重点 | 调优边界 |
| --- | --- | --- | --- |
| AEC | 回声、机器人、自激 | 播放参考、设备延迟、采样时钟 | 避免与系统 AEC 重复冲突 |
| ANS | 闷、吞字、噪声抽吸 | 噪声底、音乐/语音混合 | 多档并允许关闭 |
| AGC | 音量泵动、多人忽大忽小 | 双讲、限幅、输入电平 | 合理 target 与 attack/release |
| NetEQ | 机械声、断续、延迟增长 | 抖动、丢包、加速策略 | 缓冲与体验权衡 |

```javascript
const stream = await navigator.mediaDevices.getUserMedia({
  audio: {
    echoCancellation: true,
    noiseSuppression: true,
    autoGainControl: true,
    sampleRate: 48000,
  },
  video: false,
});

const [track] = stream.getAudioTracks();
console.log(track.getSettings());
console.log(track.getCapabilities());
```

- 能力对象要动态查询：不是每台设备都支持全部约束，浏览器可能忽略或调整请求。 测试必须在实际扬声器/麦克风、耳机、蓝牙耳机和会议设备上做双讲、远近讲、敲击和背景音乐测试，记录发送/接收电平、回声指标、丢包和抖动。 录音测试仅使用同意参与者的语音或程序生成信号，不在用户不知情时采集。
- 3A 的目标是可懂、自然、低疲劳，而不是把波形压成一条直线。
### 第 30 课 `【进阶精通】` 多人会议架构演进：Mesh、MCU、SFU、Simulcast、SVC 与 LiveKit/mediasoup
**一句话：多人会议架构演进。**

- 多人会议的核心问题是“谁负责复制与转发媒体”。 **Mesh** 让每台终端与其他终端逐一建立连接，3–4 人小会议可能简单，人数增加后每台上行要编多路、下行要解多路，带宽和 CPU 成本迅速上升。 **MCU** 在服务器解码、混合画面/音频再编码成一路，终端省算力，但服务器算力昂贵、参与者个性化布局和端到端加密困难。
- **SFU** 接收每路上行包，按订阅与网络状况选择性转发，不普遍解码重编码，成为现代大规模会议主流。

- SFU 需要处理发布/订阅关系、带宽估计、层选择、丢包恢复与权限。 `Simulcast` 是发送端同时编多个分辨率/码率层，SFU 为不同接收端转发不同层；`SVC` 把可伸缩信息组织在一个编码流中，接收端/选择器按空间、时间或质量层取舍，具体实现受编码器与生态支持。
- `VP8`、VP9 与 AV1 在 WebRTC 中都有不同浏览器、硬件和 SVC 成熟度；SVC 不是打开就自动全平台最优。 H.264 也在会议/硬件互通场景常见，选型看终端矩阵。

| 架构 | 服务器工作 | 终端成本 | 扩展性 | 代价 |
| --- | --- | --- | --- | --- |
| Mesh | 基本只信令/ICE 辅助 | 随人数快速增长 | 小房 | 上行与连接数压力 |
| MCU | 解码、混流、重编 | 低 | 受算力限制 | 昂贵、延迟、定制弱 |
| SFU | 按订阅转发压缩包 | 中 | 大房扩展好 | 层管理、带宽控制复杂 |

- **`LiveKit`** 与 **`mediasoup`** 是常见开源 SFU 生态，前者提供较完整的房间/SDK/部署抽象，后者是 Node.js 可嵌入的 WebRTC SFU 库，强调应用自行编排路由与媒体策略。
- 二者底层都建立在 WebRTC、ICE/DTLS、RTP/RTCP、Simulcast 等机制上，不是取代网络的“万能黑盒”。 产品需要自选录制、转码网关、鉴权、Webhook、区域部署、监控与降级；使用开源组件前也需核对许可证、版本与安全公告。

```javascript
// 浏览器端概念：发送多编码层由平台生成 SDP/transceiver 编码项
// 实际实现随浏览器与 SDK 而异；以下展示应用应选的业务语义
const videoTrack = localStream.getVideoTracks()[0];
const transceiver = pc.addTransceiver(videoTrack, {
  direction: "sendrecv",
  streams: [localStream],
});
// 生产代码通常由 SFU SDK 完成 encodings、scalabilityMode 与码率上限协商；
// 不在客户端写死某个厂商私有参数，并检查 negotiate 后实际发送层。
```

- 评估会议架构要测大房网络拓扑、每用户 uplink/downlink、服务器 CPU、转发带宽、同房人数、切层延迟、丢包、首帧和音画体验。 SFU 的新参与者常见首帧慢，往往是没有关键帧。 可合理使用 PLI/FIR，但不能每秒给所有发布者刷关键帧；可让新订阅等待下一个 GOP、缓存关键帧或按需请求。
- 权限与会话生命周期同样关键：静音不等于停止采集，踢人、屏幕共享停止、角色变更和录制同意都要在媒体控制面生效。
### 第 31 课 `【进阶精通】` 下一代 Web 实时媒体：WHIP/WHEP、WebCodecs 与 WebTransport
**一句话：WHIP/WHEP、WebCodecs 与 WebTransport。**

- **`WHIP`**（WebRTC-HTTP Ingestion Protocol）用 HTTP POST 交换 SDP Offer/Answer 与资源 URL，标准化浏览器推流到媒体服务器的入口；**`WHEP`** 用类似 HTTP 交换实现观看拉流。
- 它减少了自建复杂信令样板，但 ICE/DTLS/RTP 仍实际运行，服务器要管理资源、鉴权、超时、DELETE 与 CORS。 标准只定义入口协议，不替代房间业务、录制政策、播放许可和 CDN 架构。 使用 HTTP 控制面时仍须 HTTPS 与短期凭证，不能把资源 URL 当授权本身。

- **`WebCodecs`** 把视频/音频编解码器、解封装器和原始帧暴露给网页，适合本地编辑、低延迟处理、WebRTC 自定义管线或云端渲染。 它不自动提供容器分片、网络传输、同步、权限和 DRM；应用要自己处理 `EncodedVideoChunk`、时间戳、解码输出、关闭生命周期和硬件能力。
- 编解码器支持是运行时探测的，`VideoDecoder.isConfigSupported` 的结果应按浏览器/设备/配置验证，不能用“现代浏览器都支持”打包票。 受 DRM 保护内容不能借 WebCodecs 绕过保护。

- **`WebTransport`** 在 HTTP/3/QUIC 之上提供可靠流、单向/双向流与不可靠 datagram 等能力，适合自定义实时数据、游戏和低延迟媒体研究。 它提供传输基础设施，不自动等于“替代 WebRTC 的完整音视频协议”：没有内建媒体协商、拥塞恢复策略、SRTP、Jitter Buffer 和会议拓扑。
- 网络中间盒对 UDP/HTTP3 的限制、浏览器版本、证书和回退方案也必须验证。 WebRTC、WebCodecs、WebTransport 可以互补，而不是互斥宗教。

| 技术 | 提供的层 | 不自动提供 |
| --- | --- | --- |
| `WHIP`/`WHEP` | HTTP 入口资源与 SDP 交换 | 房间、录制、版权策略 |
| `WebCodecs` | 编解码与原始帧 | 网络、容器、同步全链 |
| `WebTransport` | QUIC 流/不可靠 datagram | 标准 WebRTC 媒体栈 |

```javascript
// WebCodecs 能力探测骨架：只创建探测对象，不等于业务已实现完整解码器
if (typeof VideoDecoder !== "undefined") {
  const support = await VideoDecoder.isConfigSupported({
    codec: "avc1.42001f",
    codedWidth: 1280,
    codedHeight: 720,
    hardwareAcceleration: "prefer-hardware",
  });
  console.log(support.supported);
}
```

- 学习路线建议先掌握 WebRTC API 与 SFU，再按问题引入新标准：需要简化推流入口时看 WHIP/WHEP，需要浏览器内编解码时看 WebCodecs，需要 QUIC datagram 时看 WebTransport。 每个方案都要做安全上下文、浏览器矩阵、资源清理、拥塞控制、错误回退与服务端可运维性评估。
- 不要把新名字当性能保证，也不要从未经许可的受保护流中尝试提取或转发媒体。
### 第 32 课 `【进阶精通】` 移动端音视频原生管线：MediaCodec、MediaMuxer/MediaExtractor、音频 API、OpenGL ES/EGL 与 Media3
#### 核心内容

**一句话：移动端音视频原生管线。**

- Android 视频硬件路径以 **`MediaCodec`** 为核心：它接受输入缓冲或 Surface，输出解码帧到 Surface/缓冲，编码时接收原始帧并产出压缩码流。
- 配置必须匹配 MIME、profile、宽高、帧率、bitrate mode、关键帧间隔与颜色格式，实际支持通过 `MediaCodecList`/`CodecCapabilities` 查询。

不同 SoC 对分辨率对齐、B 帧、码控、低延迟和颜色格式支持不同；不要把某一台旗舰机测试通过写成全设备保证。`MediaExtractor` 从容器读取轨道与压缩样本，**`MediaMuxer`** 把编码后的视频/音频样本按时间戳封装，常与 MediaCodec 组成录制管线。

- 音频有多个层次的 API：**`AudioRecord`** 从麦克风采集 PCM，**`AudioTrack`** 播放 PCM；`AAudio` 提供更低延迟的原生 C API，**`Oboe`** 为 Android 低延迟音频提供跨 API 封装并根据设备选择实现。 录放设备有采样率、格式、声道掩码、性能模式与 callback 线程约束。

蓝牙耳机、免提和普通扬声器延迟差异很大，音频时钟也会漂移；录制视频时若以系统时钟简单拼帧，长时间可能逐渐不同步，需要跟踪音频实际帧数并与视频 PTS 对齐。

图形侧用 **`OpenGL ES`** 做 YUV 纹理/Shader 缩放、合成滤镜与离屏渲染，**`EGL`** 管理显示/离屏 surface 与上下文，**`SurfaceTexture`** 连接的 BufferQueue 可把相机或 MediaCodec 输出当外部纹理，实现零拷或减少 CPU 拷贝的 GPU 管线。

Surface 有生命周期与背压：消费太慢会掉帧，context 只能在正确线程访问，帧纹理更新时间戳要对应源 PTS。直接把 camera texture 配置错色彩/矩阵会产生绿边、旋转或倒置，不能靠随意改 Shader 数字掩盖。

- 播放与媒体会话通常用 **`ExoPlayer`**（当前作为 **`Media3`** 的 `androidx.media3.exoplayer` 等模块）处理 HLS/DASH、缓冲、字幕、音轨和 DRM 授权扩展；FFmpeg 可用于某些软件解码扩展，但官方支持矩阵、许可证与包体需核对。
- `FFmpegKit` 社区项目历史上提供移动端 FFmpeg 封装，但维护状态、发布渠道、ABI、许可证和是否仍适合新项目必须查最新官方资料，不能把旧教程里的依赖版本原样抄进生产。 目标设备既有系统硬解，也有 FFmpeg 自定义管线，要按能力路由并保留回退。

| 阶段 | API/对象 | 数据 | 风险 |
| --- | --- | --- | --- |
| 解封装 | `MediaExtractor` | 压缩样本/轨道 | 容器兼容与 DRM 边界 |
| 编解码 | `MediaCodec` | ByteBuffer/Surface | 设备能力、背压、时延 |
| 封装 | `MediaMuxer` | 压缩样本 | 时间戳、轨道启动顺序 |
| 录音/播放 | `AudioRecord`/`AudioTrack` | PCM | 时钟漂移、权限、焦点 |
| 低延迟音频 | `AAudio`/`Oboe` | 原生 PCM | underrun、设备切换 |
| GPU | `OpenGL ES`/`EGL`/`SurfaceTexture` | 纹理/帧 | 上下文线程与色彩 |
| 播放 | `ExoPlayer`/`Media3` | 清单/分片/轨 | 缓冲、DRM、生命周期 |

```kotlin
// 能力查询概念：实际 MIME、尺寸、码率和 profile 需按设备响应决定
val codecList = MediaCodecList(MediaCodecList.REGULAR_CODECS)
val encoder = codecList.findEncoderForFormat(
    MediaFormat.createVideoFormat(MediaFormat.MIMETYPE_VIDEO_AVC, 1280, 720)
)

// MediaCodec 使用完成后必须按状态机 stop/release；
// MediaMuxer 先添加轨道，收到 codec config 后才能 start，写完 stop/release。
```

#### 核查与边界

- Android 原生的完整链路还要申请最小权限、尊重前后台与录音/相机指示、处理音频焦点和路由变化、在 `onPause`/surface 销毁时安全暂停、防止编码器输出 Surface 泄漏，并用系统性能工具观察帧调度。
- iOS 对应 VideoToolbox/AVFoundation、音频单元/AVAudioEngine、Metal/MetalKit 等，不应把 Android 名词硬套。 工程验收至少覆盖主流芯片、横竖屏旋转、热插拔耳机、后台切换、低电量和长时间录制；这些环节最易暴露厂商差异。
## 阶段五：精通——QoE 指标、抓包排障、车载联动与毕业架构实战（第 33–40 课）

### 第 33 课 `【进阶精通】` 端到端体验指标 QoE：TTFF、rebuffer、fps drop、frame pacing 与埋点报表
#### 核心内容

**一句话：系统“在线”不等于用户“看得到且看得顺”。**

- **`QoE`** 从参与者体验出发，通常由起播、连续播放、质量、交互与稳定性共同描述。

- 视频核心指标包括 **`TTFF`**（Time To First Frame，首帧耗时）、`rebuffer`（卡顿次数、累计/占比）、起播失败率、平均/分位比特率、实际分辨率、切换次数、端到端延迟、丢包、RTT、音画同步异常和错误码。 直播写“几秒起播”不够，要说明从哪里计时：点击到播放请求、首包、首个可解码帧还是首帧实际渲染。

- **`fps drop`** 是渲染或编码输出帧率低于目标的情况，需区分源帧率、解码帧率、合成/显示帧率和编码发送帧率。 **`frame pacing`** 关心帧是否按稳定节奏上屏：平均 60fps 也可能因一帧早、一帧晚形成明显抖动。
- 游戏、车载投屏和 VR 对 pacing 尤其敏感；普通播放中可变帧率内容要结合源时间戳，不应强行用固定 `sleep` 造成抖动。 音频 underrun、视频 Surface 背压、GPU 着色器长帧、CPU 解码排队都可能造成 pacing 问题。

| 指标 | 定义要点 | 常用切片 | 常见误判 |
| --- | --- | --- | --- |
| `TTFF` | 可感知首帧的耗时 | 区域/网络/档位/P50/P95 | 只统计服务器响应 |
| `rebuffer` | 等待数据的累计时间与事件 | 分钟桶、弱网、设备 | 用错误率替代卡顿 |
| `fps drop` | 实际帧低于目标的比例 | 编码/解码/渲染分层 | 只看平均帧率 |
| `frame pacing` | 相邻帧显示间隔稳定性 | 帧时间柱、长帧比例 | 把高平均 FPS 当流畅 |
| 可用性 | 会话成功建立并持续播放 | 会话开始/结束原因 | 仅看连接成功 |

- 埋点要有统一会话 ID、匿名用户/设备维度、时间戳来源、事件顺序、网络类型和 SDK/客户端版本，同时遵守隐私最小化，不collect 原始音视频或可识别身份到普通日志。
#### 核查与边界

- `rebuffer` 要记录开始、结束、累计时长与恢复原因；`TTFF` 要在用户点击或自动播放策略触发处打点；ABR 切层记录 from/to/原因；WebRTC 用 `getStats` 采样时间和增量，而不是只上报最后一次累计值。 服务端与客户端时钟偏差要有单调时钟基准或相关 ID。

```javascript
// QoE 采样骨架：用浏览器单调时间避免系统时钟跳变
const qoe = { sessionId: crypto.randomUUID(), startedAt: performance.now() };

function markFirstFrame() {
  sendQoe("first_frame", {
    ttffMs: Math.round(performance.now() - qoe.startedAt),
  });
}

function reportPlaybackDelta(previous, current) {
  const video = current.video ?? {};
  sendQoe("video_sample", {
    droppedFrames: (video.totalVideoFrames ?? 0) - (previous.totalVideoFrames ?? 0),
    decodedFrames: (video.totalVideoFrames - video.droppedVideoFrames) -
      ((previous.totalVideoFrames ?? 0) - (previous.droppedVideoFrames ?? 0)),
    bitrate: current.bitrate,
  });
}
```

- 报表要把平均值和分位数并列：均值会被大量好体验掩盖少数严重失败；P95/P99 能暴露长尾，却也可能受样本量小的噪声影响。 按设备、地区、ISP、清晰度、网络和版本分层，并标记样本数；发生内容切换或发布时做对比而不是把不同版本混在一起。
- 优化也要以目标函数取舍：为了降低 100ms TTFF 若造成 10% 用户更常卡顿，整体体验可能更差。
### 第 34 课 `【进阶精通】` 全链路排障武器库：ffprobe、webrtc-internals、Wireshark 与 Perfetto
#### Lv1｜零基础最小版（保留本节原实战）

以下原有代码、命令和验收标准继续作为 Lv1 主证据；再补一个可运行的最小验证脚本，不重复堆一套。

**一句话：报告应写清“现象、复现步骤、时间线、证据、假设、已排除项、下一步”。**

- 排障的第一原则是“先证据后参数”。
- **`ffprobe`** 在看文件/流的真实编码、像素格式、时间基、帧率、包时间戳和 side data；浏览器 `chrome://webrtc-internals` 或等价诊断页看 ICE candidate pair、连接状态、RTP/RTCP 统计、码率、丢包、Jitter Buffer 与编解码协商；**`Wireshark`** 抓自有/授权网络的包，观察握手、RTP 序列、重传、RTCP 反馈与端口连通；**`Perfetto`** 适合 Android 帧调度、CPU/GPU、Surface、音频与系统 trace，把“掉帧”落到具体线程和长任务。

- 抓包有边界：不抓取不属于你或未获书面授权的会议、直播和他人设备；抓包文件可能含地址、令牌、媒体内容，需限制访问并脱敏。 WebRTC 默认加密，Wireshark 只能看到 UDP/TCP/TLS/DTLS 外部的端口和统计，不能看到明文媒体；不要为了“方便排障”关闭 DTLS/SRTP 或要求用户泄密。
- 要分析媒体层，应使用应用自己的合法统计或测试环境中受控的明文测试流。 Chrome 的页面数据与扩展可能变化，核心是读字段而非背按钮位置。

| 工具 | 回答的问题 | 必须保存 | 边界 |
| --- | --- | --- | --- |
| `ffprobe` | 流/包/帧结构对不对 | JSON/CSV、时间戳样本 | 不抓包、不代表播放体验 |
| webrtc-internals | ICE/DTLS/RTP/QoS 怎样 | stats JSON、状态时间线 | 浏览器实现与版本 |
| `Wireshark` | 哪条五元组、包何时丢/重传 | 脱敏 pcap、过滤条件 | 加密、授权、隐私 |
| `Perfetto` | CPU/GPU/线程为何慢/掉帧 | trace、进程/线程、时间窗 | 系统权限与采样开销 |

- 建议按故障顺序排查：先 `ffprobe` 确认输入本身；再在本地独立播放器复现；然后看网络控制/数据面；最后进客户端渲染与系统 trace。
- 颜色/旋转异常需要看像素格式、色域标签、display matrix 与 GPU 矩阵；音画不同步看 PTS/DTS、音频设备时钟与缓冲；WebRTC 黑屏看候选、ICE/DTLS、轨道与编解码协商；掉帧看解码/渲染耗时与 surface 背压。 每一步只证明/排除一个假设。

```bash
# ffprobe 看包时间戳与关键帧标记，限制为前 50 个包，避免日志爆炸
ffprobe -v error -select_streams v:0 -read_intervals "%+#50" \
  -show_entries packet=pts_time,dts_time,flags,size -of csv=p=0 authorized.mp4

# 仅在授权的本地测试接口抓包并限定过滤器/大小；生产先脱敏与审批
# 示例过滤器由工程环境决定，不抓无关主机和服务
```

- 报告应写清“现象、复现步骤、时间线、证据、假设、已排除项、下一步”。 只贴 5 张截图不够，至少提供软件/编码器版本、会话或文件 ID、精确时间、输入输出参数、网络条件和日志。 对偶发问题保留环形缓冲与最小采样，不要默认开启高开销全量 trace。
- 工具权限也要最小化：诊断文件、抓包和 trace 可能包含敏感信息，按数据分级保存并在问题关闭后清理。

前面的 `ffprobe`、webrtc-internals、Wireshark、Perfetto 顺序保留为主干。最低基线：Python 3.11+（固定 JSON 合同可离线验证）；真实文件排障还需 FFmpeg/ffprobe 与经授权的测试环境（版本以官方构建为准）。先建目录：

```powershell
python -c "from pathlib import Path; Path('av-evidence-kit/tools/ffprobe').mkdir(parents=True, exist_ok=True)"
```

保存为 `probe_audit.py`，把 ffprobe 导出的包时间戳先做确定性审计；它不把 PTS 乱序误判成错误，因为 B 帧合法重排而 DTS 才必须单调：

```python
import json
import math
import sys
from pathlib import Path

def audit(packets: list[dict]) -> dict:
    if not packets:
        raise ValueError("empty packet list")
    prev_dts = None
    prev_pts = None
    keyframes: list[int] = []
    reordered = 0
    max_kbps = 0.0
    for index, packet in enumerate(packets):
        dts = float(packet["dts_time"])
        pts = float(packet["pts_time"])
        size = int(packet["size"])
        if not math.isfinite(dts) or not math.isfinite(pts):
            raise ValueError(f"packet {index}: non-finite timestamp")  # 为什么：NaN 会让时间轴比较全部失真
        if prev_dts is not None and dts < prev_dts:
            raise ValueError(f"DTS regression at packet {index}: {dts} < {prev_dts}")  # 为什么：复用顺序禁止倒退，否则解码器会卡死或吐错帧
        if prev_dts is not None and dts > prev_dts and index > 0:
            delta = dts - prev_dts
            max_kbps = max(max_kbps, size * 8.0 / delta / 1000.0)  # 为什么：峰值码率要看相邻包时间差，不只看文件平均码率
        if prev_pts is not None and pts < prev_pts:
            reordered += 1  # 为什么：B 帧会让 PTS 合法回退，但 DTS 必须保持单调
        prev_dts = dts
        prev_pts = pts
        if "K" in packet.get("flags", ""):
            keyframes.append(index)
    gaps = [b - a for a, b in zip(keyframes, keyframes[1:])]
    return {
        "packets": len(packets),
        "dts_ok": True,
        "keyframe_gaps": gaps,
        "max_kbps": round(max_kbps, 1),
        "pts_reordered": reordered,
    }

packets = [
    {"dts_time": "0.00", "pts_time": "0.00", "size": "1800", "flags": "K__"},
    {"dts_time": "0.04", "pts_time": "0.08", "size": "4200", "flags": "___"},
    {"dts_time": "0.08", "pts_time": "0.04", "size": "2600", "flags": "___"},
    {"dts_time": "0.12", "pts_time": "0.12", "size": "2100", "flags": "___"},
    {"dts_time": "0.16", "pts_time": "0.16", "size": "1500", "flags": "K__"},
    {"dts_time": "0.20", "pts_time": "0.20", "size": "1400", "flags": "___"},
]
if len(sys.argv) == 2:
    packets = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
report = audit(packets)
print(json.dumps(report, ensure_ascii=False, separators=(",", ":")))
```

运行命令与**预期输出**：

```powershell
python .\probe_audit.py
```

```text
{"packets":6,"dts_ok":true,"keyframe_gaps":[4],"max_kbps":840.0,"pts_reordered":1}
```

**故意改错看坑**：把第三个包的 `dts_time` 从 `"0.08"` 改成 `"0.02"`，会得到 `ValueError: DTS regression at packet 2: 0.02 < 0.04`。原因是容器 DTS 倒退；**修法**是回到封装/转码阶段修正时间戳或重新封装，先验证 DTS 单调与关键帧间隔，再生成本地回归包，不能只靠播放器“看起来能播”放行。

#### Lv2｜进阶升级：排障证据目录与 WebRTC 质量门禁

```text
av-evidence-kit/
├── tools/ffprobe/                   # 包/帧/流与时间戳导出
├── tools/rtc/                       # stats JSON 与 ICE/RTP 采样
├── tools/packet/                    # 授权抓包与脱敏脚本
├── tools/perfetto/                  # Android trace 拉取与符号化
├── reports/templates/               # 现象/时间线/已排除项模板
└── artifacts/                       # 受控证据、哈希与保留期限
```

| 证据 | 回答的问题 | 不能替代 |
|---|---|---|
| `ffprobe` JSON | 流/包时间戳与关键帧是否正常 | 播放体验与渲染掉帧 |
| RTC stats | 丢包、抖动、码率与协商状态 | 浏览器 UI 是否卡顿 |
| pcap/trace | 网络或系统线程时间线 | 授权与隐私审批 |

`rtc_gate.py` 把一份脱敏 stats 采样转成明确动作，避免排障时只盯单个平均值：

```python
def action(loss_pct: float, jitter_ms: float, fps: float) -> str:
    # 为什么：先看会话是否还能恢复，再决定降码率，避免网络差时盲目重连
    if loss_pct >= 8.0 or jitter_ms >= 80.0 or fps < 12.0:
        return "reconnect"
    if loss_pct >= 3.0 or jitter_ms >= 40.0 or fps < 24.0:
        return "degrade-bitrate"  # 为什么：中等丢包先降档保连续，不把所有用户直接踢出
    return "normal"

samples = [
    ("normal", 0.2, 12.0, 30.0),
    ("degrade", 4.5, 50.0, 22.0),
    ("reconnect", 11.0, 95.0, 8.0),
]
results = {name: action(loss, jitter, fps) for name, loss, jitter, fps in samples}
print(
    f"samples={len(samples)} normal={list(results.values()).count('normal')} "
    f"degrade={list(results.values()).count('degrade-bitrate')} "
    f"reconnect={list(results.values()).count('reconnect')}"
)
```

**预期输出**：`samples=3 normal=1 degrade=1 reconnect=1`；真实报告必须同时保留原始 stats 字段、测试时间窗、版本与抓包授权说明，不能只贴这三行结论。

#### Lv3｜准上线加固清单

- 证据先行：报告固定包含现象、复现步骤、时间线、原始证据、假设、已排除项、下一步；每步只验证一个变量，不用参数猜测覆盖日志。
- 隐私与授权：只抓自有或书面授权网络，诊断文件限制访问并按数据分级脱敏；保留期限、清理责任人和样本哈希写进流程。
- 加密边界：排障不关闭 DTLS/SRTP、不索取用户令牌或私密会议内容；媒体层分析使用应用合法统计或受控测试流。
- 最小采集：生产默认环形缓冲/限采样，不长期全量 trace 或抓包；问题关闭后清理文件，不把敏感 pcap 当作品集附件。
- 质量门禁：把丢包、抖动、帧率、首帧、DTS 单调与关键帧间隔写成可复跑阈值；异常有降码率、切备用源或重连分层动作。
- 发布与回滚：记录客户端、编解码器、浏览器/内核与配置版本；变更灰度和回滚开关先于扩量，未在目标设备验证的修复标为待测而非通过。

**验收标准**：① 合成的 B 帧乱序样例通过且 `pts_reordered=1`，DTS 倒退样例被脚本以非零信息拒绝；② 三组 RTC 采样分别输出 `normal/degrade-bitrate/reconnect`，报告能按原始 stats 与时间戳复现。

简历量化表述：搭建音视频排障证据工具包，用 Python 审计 6 个包的时间戳与关键帧并建立 3 档 RTC 质量门禁，将故障定位收敛为可复现的单一变量验证。

### 第 35 课 `【进阶精通】` 高频故障排查矩阵：绿屏、花屏、色偏、无声、音画不同步、首帧慢、公网黑屏与泄漏
#### 核心内容

**一句话：绿屏/花屏先分清是解码错误、像素格式错、GPU 纹理错还是丢包。**

- 常见证据是 `ffprobe` 中的 `pix_fmt`/profile/level、只有特定设备、日志中的解码错误或 Surface 格式。

- 颜色发灰/过黑多为 `Color Range`、矩阵或位深不匹配；全绿则更像 YUV 纹理只绑定了一个平面、stride/对齐错或 Shader 格式错。

先保存原始合法文件并在参考播放器复现，再换软件解码、关闭滤镜、下载硬件帧到 CPU，逐层缩小范围。不要靠把 `yuv420p` 改成 `yuv444p` 掩盖设备不兼容。

- 没声音要查轨道是否存在、是否被 `-an`/映射排除、音量/静音、采样格式、声道布局、音频焦点、路由与平台权限；不同播放器可能因 web 自动播放策略先静音，必须处理用户手势和播放状态。
- 音画不同步要查源 PTS/DTS、起始偏移、B 帧、转码时 `-copyts`/滤镜、音频采样时钟与播放器缓冲；转码重采样若丢尾帧或音轨延迟标记错误也会同步漂移。 修复应统一时间基、保留首个有效时间戳并明确音视频偏移，而不是对单轨固定加 500ms 做临时偏移。

- 首帧慢要拆成 DNS/TLS/连接、清单/分片、鉴权、CDN 回源、首个关键帧、解码初始化与首帧渲染；短 GOP、正确缓存、起播低档、并行下载音频/视频与预连接能改善，但过度预取浪费用户流量。
- WebRTC 公网黑屏按信令、`getUserMedia` 权限、SDP 轨道、候选、ICE pair、TURN relay、DTLS、编解码和远端 `ontrack` 逐项查；必须读状态机，不能只向双方 log“connection 对象创建”。

内存泄漏常见于每次 reconnect 都新建页面上下文/纹理/MediaCodec 未释放、`ontrack` 回调累积、Surface/Buffer 队列不回收、定时器未清理。

| 症状 | 第一证据 | 高概率原因 | 低风险修正 |
| --- | --- | --- | --- |
| 绿屏/花屏 | 参考播放器是否同样；硬件/软解对照 | 纹理格式、解码错误、丢包 | 明确平面/stride，软件回退 |
| 偏色/过黑 | `color_range/space/primaries` | 矩阵/范围标签错 | 统一标签并正确转换 |
| 无声 | `ffprobe` 音轨、浏览器静音/权限 | 流被丢、路由、自动播放 | 映射/手势/设备路由检查 |
| 不同步 | PTS/DTS 与音频时钟 | 时间基、偏移、缓冲 | 统一时钟与偏移策略 |
| 首帧慢 | 分阶段时间线 | 长 GOP、缓存、TLS、低带宽 | 预连接、低档起播、GOP |
| WebRTC 黑屏 | candidate pair/ICE/DTLS | NAT/防火墙、候选丢失 | 正确 Trickle + TURN |
| 泄漏/卡顿累积 | heap/对象/线程/句柄曲线 | 未释放资源、重复订阅 | 明确生命周期与幂等 |

```text
统一排障顺序：
1 确认输入和参考结果
2 确认流映射与输出参数
3 分离网络、协议、容器、编码、渲染
4 用最小可复现样例做单变量变化
5 修复后回归原场景与边界设备
```

每条修复都要有回归用例，但项目规则若禁止新增测试文件，就使用手动清单或临时验证脚本且不留在仓库。不要修改不相关课程或脚本绕过故障。对这个课程而言，错误处理原则同样适用于文档：无法运行真实 FFmpeg/设备的内容要诚实标注“需环境实测”，不能把未验证结果包装为已通过。
### 第 36 课 `【进阶精通】` 高并发直播/会议架构成本与容灾设计：源站、转码、CDN、TURN、限流与降级
**一句话：高并发不是单台服务器调大参数，而是分层扩展。**

- 直播典型架构包括入口接入层、源站/房间控制、按需转码与录制、存储、CDN/边缘分发、鉴权与计费、监控告警。 会议还包括 SFU 媒体节点、TURN 中继、信令/房间调度、全局路由、录制/转码网关。

- 应把“控制面”和“媒体面”分开：控制面处理登录、权限、房间状态与配置；媒体面处理 UDP/RTP、转码和转发。 网关/无状态入口便于水平扩展，媒体节点要按房间和参与者做亲和调度。

- 成本主要来自出口带宽、转码算力、存储/回看、CDN 回源和 TURN 中继。 ABR 档位不是越多越专业；按终端分布设置必要分辨率，热门直播靠 CDN 边缘命中，长尾与转码采用按需/分段处理。 录制需考虑冷热分层、保留期限与授权删除；日志不要永久保存敏感媒体。
- 会议 SFU 与 TURN 需多可用区、健康检查、容量预留和就近路由；但跨区复制媒体本身可能增加延迟，控制面与媒体面的容灾策略应分别设计。

| 风险 | 预防 | 运行检测 | 降级 |
| --- | --- | --- | --- |
| 入口带宽/连接洪水 | 限流、鉴权、配额、队列 | 连接/握手失败、CPU | 拒绝新会话，保已有 |
| 转码积压 | 档位预算、任务队列、分区 | job 延迟、丢任务 | 只保留核心档位 |
| CDN 回源风暴 | 合理 TTL、缓存键、预热 | 回源率、错误率 | 限制回源/切备用源 |
| TURN 区故障 | 多节点/多区、凭证轮换 | relay 比例、RTT | 切就近备用 |
| 存储故障 | 多副本/校验、生命周期 | 写入失败、校验 | 暂停录制并告警 |
| 发布错误 | 金丝雀、版本化、回滚 | QoE 分位变化 | 回退旧版本/参数 |

- 容量计算先用上限模型再用实测校准。 例如万人观看 2Mbps 独享需要约 20Gbps 出口，实际 CDN 会按缓存和边缘复用分摊，但回源与长尾仍要预算；会议 100 人 SFU 要计算每路上行被转发到多少订阅者、Simulcast 选层和 TURN 比例。
- 不要把“带宽”只算视频平均码率，还要预留音频、协议头、重传/FEC、突发、录制回源和冗余系数。 CPU 要按真实编码器、分辨率、帧率、内容和并发转码档位压测，不能线性猜。

```text
入口/信令集群（无状态，水平扩展）
  ├─ 房间与应用控制（数据库/一致状态）
  ├─ 转码/录制池（队列、幂等、GPU/CPU 分区）
  ├─ SFU 区域节点（房间亲和、健康探测）
  └─ TURN 多区中继（短期凭证、配额）
            ↓
      CDN / 边缘分发 / QoE 管道
```

- 限流和降级要预先定义：新连接限速、单用户并发上限、转码档位裁剪、低峰批处理、非核心功能关闭、录制投递重试和死信。 每个请求有超时、重试上限、幂等键与熔断，不能让故障在层间无限放大。 鉴权 token、签名 URL 与下载保护贯穿全链，但用户隐私与平台合规不能因“监控”无限扩张。
- 用 chaos/故障演练只在自有测试环境进行，观察 QoE 长尾而不是只看服务器在线率。
### 第 37 课 `【进阶精通】` 跨领域串联：音视频编码管线 × Bluetooth/Wi-Fi × 车载投屏低延迟链路
**一句话：音视频体验并不只由 FFmpeg 决定。**

- 无线链路提供的带宽、抖动、丢包和唤醒时延，会直接改变编码目标码率、缓冲、帧调度和恢复策略。 Wi-Fi 受信道竞争、漫游、信道切换和电源管理影响，蓝牙经典/低功耗链路在吞吐、时延、连接间隔和共存上约束更明显。

- 蓝牙音频有 A2DP/LC3 等传输与编解码路径，蓝牙网络则可能是低带宽 PAN；不能把 WebRTC 视频硬塞进不匹配的蓝牙数据链路并期待低延迟。

无线侧选型可延伸阅读 [《蓝牙 BLE 与 Wi-Fi 无线互联开发实战》](../bluetooth-wifi-wireless-course/蓝牙BLE与WiFi无线互联开发实战_含Android专题教程.html)。

Android 端要把相机/音频采集、MediaCodec/Media3、网络栈和系统路由联动起来，权限、生命周期和后台限制会影响管线：[《Android 应用开发入门到 Jetpack Compose 实战》](../android-app-zero-to-pro/Android应用开发入门到JetpackCompose实战教程.html) 提供应用层基础。

车载投屏（Android Auto/CarPlay/CarLife/HiCar 等不同生态）常采用投影/协商/硬件解码/显示子系统协同，安全域、启动时序、分辨率/触控和音频焦点都有额外约束；不能把手机直播的“能播即可”直接复制进车机。可参考 [《车载互联投屏开发》](../car-projection-dev-course/车载互联投屏开发_AndroidAuto_CarPlay_CarLife_HiCar教程.html)。

- 跨域调试应画两条时间轴：媒体时间轴记录采集、编码、发送、到达、解码、显示；无线时间轴记录连接间隔、重传、漫游、Wi-Fi 省电、蓝牙调度与系统调度。 只在一个时间轴上看“平均延迟”会错过突发抖动。
- 对于车载，必须保证媒体卡顿不会阻塞驾驶相关操作，音频焦点、倒车/提示音、系统通知和安全关键画面优先级不能因视频编码线程抢占；任何涉及车辆安全的功能需遵循整车厂功能安全、网络安全和认证要求，本课不替代专业评估。

| 边界 | 对媒体的影响 | 可观测证据 | 设计动作 |
| --- | --- | --- | --- |
| Wi-Fi 弱信号/漫游 | RTT、丢包、带宽突降 | 信号/漫游日志、QoE | 动态码率、短缓冲、重连 |
| 蓝牙音频延迟 | 音画、互动节奏 | 设备延迟/路由、播放日志 | 音频时钟与可见偏移 |
| 蓝牙控制/数据 | 吞吐与连接间隔 | GATT/连接参数 | 不承载不匹配的高码率视频 |
| 车载显示/安全域 | 帧率和同步约束 | 系统 trace、日志 | 优先级、降级、隔离 |
| 网络并发 | 调度与功耗 | 无线/CPU trace | 分时、缓存、上限 |

与信令/控制通道结合时，WebSocket 可承载房间、状态、offer/answer 等低延迟消息，但不自动保证媒体质量；[《WebSocket 实时双向通信》](../websocket-realtime-course/WebSocket实时双向通信_RFC6455到高并发集群精通教程.html) 的可靠性与重连思路可作为控制面补充。

媒体数据仍应按 UDP/RTP、SRT 或 HTTP 分片选择合适路径。无线条件变化时，应让编码器/ABR 降档、限制重传窗口、优先保音频和控制消息，而不是在一个缓冲区无限积压。

```text
采集 → 预处理/编码 → QoS 策略 → 无线/车载链路 → 解码/显示
         ↑                  ↓
     编码目标码率 ← 带宽/丢包/时延反馈 ← 无线/系统/QoE 监测
```

- 跨团队验收要统一时间源和统计口径：手机、车机、服务器可能时钟不同，不能用墙钟直接相减；用单调时钟、同源时间戳或校准。 测试必须包含信号弱、切换网络、音频路由改变、屏幕旋转/分屏、系统负载和来电打断。 交付证据应区分“媒体管线正确”“无线链路可接受”“车载集成认证通过”三类，避免技术模块通过就宣称整车合规。
### 第 38 课 `【进阶精通】` 本地一键转码 + HLS/fMP4 自适应切片 + 合规 signed URL 验证端到端实验
#### 核心内容

**一句话：这一课把所有基础串成一个可运行、可重复的本地实验。**

- 输入必须是自有或明确授权的视频；输出放在项目临时目录，不覆盖源文件。 目标不是“生产最复杂配置”，而是用最少参数观察：多档转码、统一时间基/关键帧、fMP4 初始化段、HLS 主清单与子清单、签名访问、播放器拉取和 QoE 记录。

- 服务端可用静态文件服务器加自写短期签名中间件，也可以用本地媒体服务；不要为了实验暴露公网或使用别人的媒体。

先确认源参数与目标 GOP。设源帧率 30fps，GOP 两秒则 60 帧；三档视频分别编码，音频统一抽取一份或每个变体同一 AAC 轨。`-sc_threshold 0` 禁止场景变化额外插关键帧，`-keyint_min` 与 `-g` 对齐，`fp`/`movflags`/HLS 分段参数按本机构建核对。

`fMP4` HLS 通常需要指定 `-hls_segment_type fmp4`、初始化段命名与 playlist 生成；FFmpeg 版本的选项与生成的行为要以 `-h muxer=hls` 验证，不盲目复制路径。生成后必须检查 `EXT-X-MAP` 是否指向真实 init 文件、每档关键帧边界是否一致。

- 签名 URL 实验只做合规访问控制：本地服务收到请求后校验资源路径、短期过期时间、会话/用途和 HMAC；验证要用恒定时间比较，拒绝过期/篡改/越权路径。 密钥只从本地环境文件或测试配置安全注入，不写进示例命令或 Git。
- 签名 URL 不能当 DRM，实验也不含绕过保护；它只是让学习者看见“内容清单和分片也不能裸奔”。

浏览器跨域、Range、缓存和清单刷新要按实际需求配置，不能无条件 `Access-Control-Allow-Origin: *` 运行在公网。

```bash
# 1) 对合法源生成三档独立视频（示例；目标码率按测试内容调整）
ffmpeg -i authorized.mp4 -map 0:v:0 -vf scale=1280:720 -c:v libx264 -preset medium -b:v 2500k -maxrate 2800k -bufsize 4000k -g 60 -keyint_min 60 -sc_threshold 0 -pix_fmt yuv420p -an v720.mp4
ffmpeg -i authorized.mp4 -map 0:v:0 -vf scale=640:360 -c:v libx264 -preset medium -b:v 900k -maxrate 1000k -bufsize 1500k -g 60 -keyint_min 60 -sc_threshold 0 -pix_fmt yuv420p -an v360.mp4

# 2) 生成统一音轨
ffmpeg -i authorized.mp4 -map 0:a:0? -c:a aac -b:a 128k -ar 48000 -vn audio.m4a

# 3) 按本机 ffmpeg -h muxer=hls 核对后生成 fMP4 HLS 分片
ffmpeg -i v720.mp4 -i audio.m4a -map 0:v:0 -map 1:a:0? -c copy -hls_segment_type fmp4 -hls_time 4 -hls_playlist_type vod -hls_segment_filename "720/seg_%03d.m4s" 720/index.m3u8
```

```text
验收顺序：
合法源与授权 -> 体检 -> 各档编码 -> 音频统一 -> fMP4/HLS 切片
-> 主清单/子清单/初始化段校验 -> 本地签名访问 -> 播放器起播与切层
-> QoE 记录 -> 过期/篡改 access 拒绝 -> 清理临时实验产物
```

- 实验报告包含命令版本、实际生成文件、`ffprobe` 结果、清单关键字段、不同网络条件下的实际表示与 TTFF/rebuffer、签名服务验证结果。 没有真实播放器或服务端环境时，只报告静态生成与文本校验，不声称已通过浏览器或真机；课程任务本身不要求打开浏览器或下载外部素材。
#### 核查与边界

- 所有临时脚本/输出若不属于交付，应清理出仓库，不能新增测试文件或触碰非白名单路径。
### 第 39 课 `【进阶精通】` 毕业架构实战：推流、转码、ABR、低延迟连麦、SFU/TURN 与 QoE 中台
#### 核心内容

**一句话：推流、转码、ABR、低延迟连麦、SFU/TURN 与 QoE 中台。**

- 请为一个虚拟合规直播产品设计音视频中台：创作者用浏览器或 OBS 推自有内容；观众可看低延迟直播与回看；连麦嘉宾通过 WebRTC 接入；系统支持多终端、弱网、监控和审计。 先写约束：目标延迟、并发、清晰度、地区、设备、带宽成本、是否录制、数据保留与许可证。
- 然后画三张图：控制面（登录、房间、权限、配置、计费、通知）、媒体面（入口、转码、SFU/混流、CDN、TURN、录制）、数据面（日志、指标、QoE、告警、审计）。 如果三张图混在一起，排障和扩缩容会互相牵连。

- 直播主路径可设计为：WHIP/RTMP/SRT 受控入口 → 鉴权与录制/转码 → H.264/HEVC 按终端生成 ABR Ladder → HLS/LL-HLS 或 WebRTC 分发；连麦入房走 SFU，经路由将节目混流/转推给直播分发；严格 NAT 走 TURN relay。
- 不是所有路径都必须同一协议：可以用网关把媒体标准化，但每增加一次转码会增加延迟、成本和画质代际风险。

源内容受 DRM/版权约束时只能使用获授权工具并记录密钥权限，不能自行绕过。控制 API 通过 HTTPS，实时信令可用 WebSocket，均需鉴权、幂等、重连和过期清理。

- 容量与容灾要写数字模型。 假设峰值观看 100 万、平均 2Mbps、CDN 边缘命中 98%，回源约 40Gbps，但长尾/新内容需要更高冗余；转码集群按每小时新增内容、档位和硬件吞吐算；SFU 按房间人数、上/下行复制比与最坏 Simulcast 层算；TURN 预留 relay 比例和跨区带宽。
- 所有数字标明是假设或估算，不假装真实业务数据。

SLO 包含入口成功率、TTFF P95、rebuffer 比例、WebRTC 建连成功率、ICE 失败率、转码排队时间和录制完整率。

```text
┌────────────── 控制面（HTTPS/WS）──────────────┐
│ 登录/授权/房间/节目单/配置/账单/审计/告警     │
└───────────────┬───────────────────────────────┘
                │ 鉴权与策略下发
┌───────────────▼──── 媒体面 ───────────────────┐
│ 入口：WHIP/RTMP/SRT → 源站/录制/转码/ABR       │
│ 连麦：WebRTC + SFU ↔ 混流/转推；TURN 兜底      │
│ 分发：CDN/HLS/LL-HLS/WebRTC                     │
└───────────────┬───────────────────────────────┘
                │ 统计/日志/追踪
┌───────────────▼──── 数据面 ───────────────────┐
│ QoE/指标/日志/审计：采样 → 聚合 → 告警 → 看板  │
└────────────────────────────────────────────────┘
```

- 验收单按角色写：产品确认延迟/清晰度/互动；客户端确认权限、首帧、切层、弱网、清理；服务端确认鉴权、源站、转码幂等、录制；网络确认 CDN/TURN；SRE 确认容量、告警、回滚、数据保留；法务确认素材、软件许可证、编码专利、隐私与 DRM。 每个验收项有可复现步骤和证据，不以“演示时没出问题”代替。
- 发生故障时按预案降级：关闭高档/非关键录制、限新连接、保已连接会话、切备用区、回滚配置、发出用户可理解提示。

```text
毕业交付物建议（不新建文档时放入设计评审模板）：
[ ] 场景与明确不做范围
[ ] 端到端时序图、控制/媒体/数据三张图
[ ] 协议与编码选型表及许可证/专利合规检查
[ ] ABR 档位、GOP、音频、录制与回看策略
[ ] SFU/TURN 区域、容量、故障转移和降级
[ ] QoE 指标定义、采样、分位、告警阈值
[ ] 安全：token、签名、最小权限、密钥、隐私删除
[ ] 测试：本地、弱网、设备矩阵、发布/回滚
```

#### 核查与边界

这份方案的优秀标准不是组件最多，而是每条链路都有输入/输出、时间预算、所有权、失败策略和验收证据。选择 SFU 还是 MCU、HLS 还是 DASH、是否启用某编码，都要回到场景与终端事实。无法实测的结论应明确标注“假设待验证”，这正符合资深工程师对复杂媒体系统的诚实态度。
### 第 40 课 `【求职考证】` 音视频（FFmpeg/WebRTC）工程师面试 10 连问：答题骨架与追问陷阱
#### 核心内容

**一句话：面试不要把术语串成口号，而要展示“定位问题的方法、边界、取舍和验证”。**

面试不要把术语串成口号，而要展示“定位问题的方法、边界、取舍和验证”。建议回答四步：先定义对象和链路，再给核心机制，然后说故障证据与参数，最后说明如何验证。下面的十问覆盖基础和深水区，面试官若继续追问，应承认版本/平台差异并说明查本机帮助、官方文档和实验数据，而不是编造一个永不变化的默认值。

| 序号 | 问题主题 | 回答骨架 | 高风险陷阱 |
| --- | --- | --- | --- |
| 1 | 容器与编码区别 | 箱子和货物；`-c copy` 与边界 | 后缀能决定一切 |
| 2 | YUV/色域 | 采样/位深/range/矩阵 | 只改像素格式不看标签 |
| 3 | GOP/首屏 | IDR、关键帧、GOP | 关键帧越密越好 |
| 4 | FFmpeg 命令 | `ffprobe` 先体检、`-map`、复制/滤镜 | 未说输入输出与验证 |
| 5 | 码率/质量 | CBR/VBR/CRF/2-pass + 指标 | 承诺固定压缩比 |
| 6 | HLS/DASH | 清单/分片/fMP4/缓存/低延迟 | 把协议名当延迟保证 |
| 7 | WebRTC 建连 | 信令、SDP、ICE/STUN/TURN、DTLS、RTP | 以为浏览器自动有信令 |
| 8 | `libav*` 时间 | 时间基、PTS/DTS、send/receive、释放 | 混用 PTS/time_base |
| 9 | 弱网/QoE | NACK/FEC、BWE、Jitter Buffer、TTFF/rebuffer | 只报平均 FPS |
| 10 | 合规与工程 | 许可/专利/隐私/DRM、回退、容量 | “开源所以随便商用” |

- 第一问可答：“容器组织流、时间轴和索引，编码决定单条流怎样压缩，后缀只是文件名的一部分。 排查先用 `ffprobe` 看 `format_name/codec_name/pix_fmt`，兼容转封装用 `-c copy`，改变分辨率或烧字幕必须重编码，并检查流映射、时长、时间戳和播放器支持。
- ”第二问要补：“`NV12`/`NV21` 色度顺序不同，Limited/Full Range 与 BT.601/709/2020 必须匹配，10-bit 不自动等于正确 HDR；看源元数据、硬件下载和 Shader/YUV 转换。
- ”第三问答出 GOP 与 CPU/带宽/首帧/切层权衡，给出按帧率或秒设 keyframe interval 的方法。

- FFmpeg 深问题可要求现场写：先 `ffprobe -v error -show_streams`，再 `ffmpeg -i in -map 0:v:0 -map 0:a? -c:v libx264 -crf 23 -preset medium -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart out.mp4`；强调不同构建的编码器名称、yuv420p 目标与成功输出校验。

滤镜题要能解释 filter graph 标签、`scale/crop/pad/overlay/amix` 顺序和最短输入策略。码率题要区分编码器 ABR 与流媒体 ABR Ladder，讨论 VBV、buffsize、峰值和指标必须对齐参考。

- WebRTC 题应画出信令交换 Offer/Answer 与 Trickle candidate，说明 `getUserMedia` 权限、RTCPeerConnection 状态、STUN 反射候选与 TURN relay，处理 TURN 失败/凭证/防火墙；媒体安全是 DTLS-SRTP/SRTCP，弱网用 NACK/PLI/FIR/FEC 与 TWCC/GCC 估算 BWE。

数据通道是 SCTP over DTLS，不是把任意大 blob 一次发。架构题无标准答案，应主动问清人数、延迟、设备、上行和成本，再比较 Mesh、MCU、SFU、Simulcast/SVC。QoE 题强调分位指标、分段埋点、单调时钟与长尾，最后讲合规和可运维性。

```text
面试前自检（能够用证据回答，而不是只背词）：
[ ] 能写一条并解释一条兼容性 ffmpeg 命令
[ ] 能从 ffprobe JSON 判断容器/编码/像素/声道
[ ] 能画出 B 帧的 DTS/PTS 解码显示差
[ ] 能画 WebRTC Offer/Answer + ICE + DTLS 时序
[ ] 能基于 QoE 指标提出降级与回归方案
[ ] 能说明 LGPL/GPL、patent 与内容授权边界
```

- 求职表达要实事求是：不会的版本细节可以说“我需要在目标版本用 `-h` 和最小样例确认”，这比硬编错误参数更专业。 可展示合法自建实验：一份 HLS/ABR 小工程、一个不破解任何 DRM 的 WebRTC 本地连接、一个 `libav*` 读解封装骨架和 QoE 说明；不要上传公司私有媒体、用户数据或伪造性能数据。
- 证书只是能力证据的一部分，最终仍需通过现场设计、代码阅读、排障和合规判断。
## 附录

### 附录 A 音视频核心容器/编码/协议/延迟/许可一页速查表与常见错误排错表

先看输入事实，再选路径。容器决定如何组织轨道与时间，编码决定压缩数据；传输协议决定如何分发，不能互相替代。下面的速查表用于设计评审和一线定位，所有版本相关参数最终用本机 `ffprobe`、`ffmpeg -h` 和目标设备验证。

| 对象 | 关键点 | 常见用途 | 常见误区 |
| --- | --- | --- | --- |
| MP4 / `fMP4` | box、索引、分数段 | 点播、`HLS`/`DASH` | 后缀相同就编码相同 |
| `MPEG-TS` | 固定包、广播兼容 | 回传、传统切片 | 只看扩展名判断编码 |
| FLV / `FLV Tag` | 推流与简单封装 | RTMP/HTTP-FLV | 以为浏览器直接支持所有标签 |
| WebM | Web 子集 | WebM/Opus/VP9/AV1 | 浏览器能力全凭文件后缀 |
| H.264 | 兼容广、软件/硬编多 | 基线分发、直播 | 新设备不等于新编码必须 |
| H.265/HEVC | 同画质省码率 | 4K/HDR/受控生态 | 忽略设备/许可/复杂度 |
| AV1 / `VP9` | 现代开放编码生态 | Web、会议、低码率 | `libaom`/`SVT-AV1` 参数等同 |
| AAC / Opus | 音频压缩 | 点播/实时音频 | 只看采样率不看编码/码率 |
| `RTMP` / `RTMPS` | TCP 推流/旧生态 | 上行、源站 | TLS 就等于 DRM |
| HLS / `DASH` | 清单 + 分片 | 点播、CDN 分发 | 上协议就保证低延迟 |
| `SRT` / `RIST` | UDP 贡献与恢复 | 现场回传 | 冗余无成本 |
| `RTSP` / RTP | 会话控制/媒体承载 | 监控、RTP | RTSP 就是视频编码 |
| WebRTC | P2P/SFU 实时通信 | 通话、会议 | 浏览器自动有信令 |
| `STUN`/`TURN` | NAT 后发现/中继 | ICE 兜底 | TURN 可省、STUN 万能 |
| HLS `EXT-X-KEY` | 内容密钥/方法 | 合规加密分发 | 签名 URL 等同 DRM |
| `CENC`/DRM | 通用加密+许可生态 | 正版内容 | 客户端打印/共享密钥 |
| LGPL/GPL/nonfree | FFmpeg 构建分发条件 | 商业发布审计 | 开源等于无专利 |

- 常见错误按“先保留原始证据”处理。
- `Unknown encoder 'libx264'` 说明该构建未启用或库缺失；`Cannot load libcuda...` 检查驱动和 FFmpeg 的 NVIDIA 支持；`Option not found` 查本机 `-h` 与版本；`Invalid data found when processing input` 先验证源与网络；`Non-monotonous DTS` 查拼接/时间戳；`Encoder not found` 查目标平台允许编码；浏览器黑屏要查 codec/pixfmt/MIME 和 MSE；WebRTC `ICE failed` 查 candidate、防火墙、TURN 和网络；`NotReadableError` 查摄像头是否被占用；`PermissionDeniedError` 查 HTTPS 和授权。

| 错误/现象 | 先确认 | 常见原因 | 安全动作 |
| --- | --- | --- | --- |
| `Unknown encoder` | `ffmpeg -encoders`、`-buildconf` | 构建未启用 | 换合法构建/编码器 |
| `Invalid data` | 文件哈希/`ffprobe`/源网络 | 截断、路径错、协议错 | 修复输入，不伪造文件 |
| 浏览器黑屏 | 控制台/MSE/编解码 | H.265、非 yuv420p、CSS/渲染 | 兼容转码或降级 |
| 音画差 | 源 PTS/DTS/时钟 | 时间基、起始偏移、缓冲 | 统一时间轴、测设备延迟 |
| 花屏/绿屏 | 是否特定设备/硬解 | 纹理布局、丢包、坏帧 | 软解回退、日志与复现 |
| 首帧慢 | 分阶段 timeline | GOP、TLS、缓存、鉴权 | 低档起播、缓存、短 GOP |
| WebRTC 黑屏 | candidate/ICE/DTLS | NAT、端口、凭证、轨道 | Check state、TURN、日志脱敏 |
| 推流断开 | RTT/丢包/服务日志 | TCP 阻塞、余量、超时 | 降码率、冗余、重连 |

### 附录 B 折叠自测问答（18 道）

<details>
<summary>1. 为什么把 `.mkv` 改名为 `.mp4` 通常不能解决问题？</summary>
改后缀只改名字，不改容器 box、样本描述或码流。播放器按内容解析，遇到不支持的容器/编码组合仍会失败；应先用 `ffprobe` 查编码，再决定兼容转码或真正转封装。
</details>

<details>
<summary>2. `NV12` 和 `NV21` 的核心差别是什么？</summary>
两者都是 Y 平面加一个半平面，但色度交错顺序不同：`NV12` 通常 UV，`NV21` 通常 VU。拿错顺序会偏色或绿屏，移动相机/硬解接口要按文档和实际格式核对。
</details>

<details>
<summary>3. Limited Range 与 Full Range 哪个“更好”？</summary>
不是质量高低，而是编码码值范围和约定。错误匹配会发灰、过黑或高光裁切；应保持源元数据与转换/渲染链一致，并在目标设备验证。
</details>

<details>
<summary>4. I、P、B 帧分别在压缩和延迟上有什么区别？</summary>
I 独立、体积大、可随机进入；P 参考过去、效率中高；B 参考前后、常更省体积但需等待和重排。低延迟场景通常会限制 B 帧和 lookahead，点播可按质量和体积取舍。
</details>

<details>
<summary>5. 为什么 IDR 比普通 I 帧更适合描述直播恢复点？</summary>
IDR 明确刷新参考历史，后续预测不会跨越它引用旧帧；普通 I 帧在不同编码语法下未必具有同样封闭语义。生成间隔和切片边界仍要按帧率与工具验证。
</details>

<details>
<summary>6. `S16LE` 与 `FLTP` 是“编码格式”还是“采样格式”？</summary>
它们是音频采样存储格式：一个是 16-bit 有符号小端整数，一个是 32-bit 浮点分平面。还未进入 AAC/Opus 之类的有损压缩；编码器的输入格式与最终码流格式不同。
</details>

<details>
<summary>7. 为什么一个 H.264 Annex-B 文件不能直接塞进 MP4？</summary>
Annex-B 用起始码分隔 NALU，MP4 通常要求带长度前缀的样本和 `avcC`/参数集描述。需要用合适工具把码流表达、参数集和时间戳转换，再验证编辑器/硬件兼容性。
</details>

<details>
<summary>8. CRF 是否保证文件大小？</summary>
不保证。CRF 以质量目标驱动，复杂运动片段会用更多比特；要固定体积或峰值需用目标码率、两遍/vbv 等机制并实测。CRF 数值也不能跨编码器直接比较。
</details>

<details>
<summary>9. `-c copy` 能完成哪些事，不能完成哪些事？</summary>
能在目标容器支持且参数合法时改变封装、流映射、裁剪/复制编码数据，速度很快；不能缩放、改像素格式、烧字幕或修复每个坏帧。仍需检查时间戳、edit list、side data 与目标兼容。
</details>

<details>
<summary>10. `-map` 为什么比默认选择更可靠？</summary>
默认只选“最佳”少量流，可能丢字幕、语言轨、数据轨。显式 `-map` 指定每条流及可选标记，避免静默丢弃；处理前先 `ffprobe` 清点。
</details>

<details>
<summary>11. `loudnorm` 单遍和两遍怎么理解？</summary>
单遍实时调整，适合低延迟但可能因未知整体响度而变化；两遍先测量输入响度/真峰值/范围，再按目标处理更稳定。具体模式支持、单位和测量需按 FFmpeg 版本验证。
</details>

<details>
<summary>12. 硬件编码一定更快，但为什么不能默认画质更好？</summary>
硬件固定功能可能受码控、B 帧、自适应算法和码率限制影响，同码率下画质/特性往往与软件不同；同时更快、更省 CPU。应以目标设备、码率、画质和互操作性矩阵决定软硬路径。
</details>

<details>
<summary>13. `EXT-X-MAP` 在 fMP4 HLS 中做什么？</summary>
它指向初始化段，描述媒体段的 codec、轨道与时间信息，使媒体段无需重复完整参数集。播放器先取 init，再取媒体段；路径、缓存和清单刷新必须正确。
</details>

<details>
<summary>14. SRT 的 ARQ 与 WebRTC 的 NACK 有什么共同点？</summary>
都在接收端发现缺口后请求/触发重传，以减少不可靠 UDP 的丢包影响；区别在协议层、时间窗口、反馈粒度与生态。重传太晚会超出显示截止时间，所以必须和延迟预算、抖动缓冲和拥塞控制联动。
</details>

<details>
<summary>15. TURN 是否可以删除以节省服务器成本？</summary>
不建议盲目删除。严格 NAT、企业/校园防火墙会阻断直连；TURN 是中继兜底，成本可通过短期凭证、配额、就近部署与用量控制。没有 TURN 常表现为部分用户永远 ICE failed。
</details>

<details>
<summary>16. 为什么 WebRTC 不能把一切都交给信令服务器？</summary>
信令只交换 SDP/candidate/业务消息；媒体路径由 ICE、DTLS-SRTP、RTP/RTCP 和 SFU/Mesh 决定。信令好只能说明控制面通，媒体能否通还取决于权限、NAT、端口、证书、编解码和带宽。
</details>

<details>
<summary>17. TTFF 低但 rebuffer 高，算体验好吗？</summary>
不算。TTFF 只衡量起播，频繁等待会让用户疲劳。要看首帧 P95、卡顿比例/时长、平均与低档画质、延迟和错误率，并按网络/设备/档位分层避免平均值掩盖长尾。
</details>

<details>
<summary>18. 开源编码器是否意味着商用完全无风险？</summary>
不等于。软件许可（LGPL/GPL 等）、编码标准/专利池、硬件驱动条款、平台政策和素材版权是不同问题；需保留构建与组件清单，由法务依据最新许可文本和业务地区判断，不能用技术测试替代法律确认。
</details>

### 附录 C 可运行 Python 阶梯实验：av_budget_lab.py（码率/存储/GOP/首屏估算）

- 下面的脚本只依赖 Python 标准库，保留为单文件 `av_budget_lab.py`。 它**不调用子进程、不自动安装软件、不生成或覆盖媒体**，只做透明计算并打印下一组 `ffmpeg`/`ffprobe` 命令供你在本机验证。
- Python 侧可在任意有 Python 3 的环境运行；真实 FFmpeg 命令必须在本机安装 FFmpeg、准备自有/授权输入文件后执行，课程构建环境不能替代真实媒体与目标设备测试。

- 使用示例：`python av_budget_lab.py --width 1920 --height 1080 --fps 30 --pix-fmt yuv420p --seconds 120 --video-mbps 4 --audio-kbps 128 --gop-seconds 2 --input authorized.mp4 --output out.mp4`。

其中原始体积按色度/位深公式估算，压缩体积按目标视频/音频码率加 3% 容器开销估算；GOP 平均值假设随机入房落在均匀区间，最大值仍是一个完整 GOP。它们用于预算与面试推导，不替代编码器日志、VBR 实测或 QoE 测试。

```python
#!/usr/bin/env python3
"""av_budget_lab.py: offline budget calculator; never runs ffmpeg."""

from __future__ import annotations

import argparse
import shlex
from dataclasses import dataclass


@dataclass(frozen=True)
class Estimate:
    raw_bpp: float
    raw_mbps: float
    compressed_mb: float
    gop_frames: int
    average_wait_seconds: float
    maximum_wait_seconds: float


def positive_float(name: str, value: float) -> float:
    if value <= 0:
        raise ValueError(f"{name} must be positive, got {value}")
    return value


def raw_bytes_per_pixel(pixel_format: str, bit_depth: int) -> float:
    if pixel_format == "RGB24":
        if bit_depth != 8:
            raise ValueError("RGB24 demo assumes 8 bits per channel")
        return 3.0
    if pixel_format == "YUV420P":
        # 4 Y samples + one U and one V sample for each 2x2 block.
        bits_per_pixel = bit_depth * 1.5
        return bits_per_pixel / 8.0
    raise ValueError("pixel format must be RGB24 or YUV420P")


def calculate(
    width: int,
    height: int,
    fps: float,
    pixel_format: str,
    bit_depth: int,
    seconds: float,
    video_mbps: float,
    audio_kbps: float,
    gop_seconds: float,
    container_overhead: float,
) -> Estimate:
    width = int(positive_float("width", width))
    height = int(positive_float("height", height))
    fps = positive_float("fps", fps)
    seconds = positive_float("seconds", seconds)
    video_mbps = positive_float("video_mbps", video_mbps)
    audio_kbps = float(audio_kbps)
    if audio_kbps < 0:
        raise ValueError("audio_kbps cannot be negative")
    gop_seconds = positive_float("gop_seconds", gop_seconds)
    container_overhead = positive_float("container_overhead", container_overhead)
    if container_overhead < 1.0:
        raise ValueError("container_overhead must be >= 1.0")

    raw_bpp = raw_bytes_per_pixel(pixel_format, bit_depth)
    raw_mbps = width * height * fps * raw_bpp * 8 / 1_000_000
    total_mbps = video_mbps + audio_kbps / 1000.0
    compressed_mb = total_mbps * seconds / 8.0 * container_overhead
    gop_frames = max(1, round(fps * gop_seconds))
    actual_gop_seconds = gop_frames / fps
    return Estimate(
        raw_bpp=raw_bpp,
        raw_mbps=raw_mbps,
        compressed_mb=compressed_mb,
        gop_frames=gop_frames,
        average_wait_seconds=actual_gop_seconds / 2.0,
        maximum_wait_seconds=actual_gop_seconds,
    )


def make_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Offline audio/video bitrate, storage and GOP budget lab"
    )
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--height", type=int, default=1080)
    parser.add_argument("--fps", type=float, default=30.0)
    parser.add_argument("--pix-fmt", choices=("RGB24", "YUV420P"), default="YUV420P")
    parser.add_argument("--bit-depth", type=int, choices=(8, 10, 12), default=8)
    parser.add_argument("--seconds", type=float, default=60.0)
    parser.add_argument("--video-mbps", type=float, default=4.0)
    parser.add_argument("--audio-kbps", type=float, default=128.0)
    parser.add_argument("--gop-seconds", type=float, default=2.0)
    parser.add_argument("--container-overhead", type=float, default=1.03)
    parser.add_argument("--input", default="authorized-input.mp4")
    parser.add_argument("--output", default="output.mp4")
    return parser


def main() -> int:
    args = make_parser().parse_args()
    try:
        result = calculate(
            args.width,
            args.height,
            args.fps,
            args.pix_fmt,
            args.bit_depth,
            args.seconds,
            args.video_mbps,
            args.audio_kbps,
            args.gop_seconds,
            args.container_overhead,
        )
    except ValueError as exc:
        print(f"参数错误: {exc}")
        return 2

    print("== 估算结果 ==")
    print(f"原始字节/像素: {result.raw_bpp:.3f}")
    print(f"原始未压缩码率: {result.raw_mbps:.3f} Mbps")
    print(f"压缩后估算体积: {result.compressed_mb:.2f} MB (十进制 MB)")
    print(f"GOP 帧数: {result.gop_frames} 帧")
    print(f"平均随机首帧等待: {result.average_wait_seconds:.3f} s")
    print(f"最大关键帧等待: {result.maximum_wait_seconds:.3f} s")
    print("\n== 本机真实视频验收清单（脚本不会执行）==")
    source = shlex.quote(args.input)
    target = shlex.quote(args.output)
    print(f"1. ffprobe -v error -show_format -show_streams -of json {source}")
    print(
        "2. ffmpeg -hide_banner -i "
        + source
        + f" -c:v libx264 -b:v {args.video_mbps}M -pix_fmt yuv420p "
        + f"-c:a aac -b:a {int(args.audio_kbps)}k -movflags +faststart "
        + target
    )
    print(
        "3. ffprobe -v error -show_entries "
        "format=duration,size,bit_rate:stream=codec_name,pix_fmt,width,height,r_frame_rate "
        + "-of json "
        + target
    )
    print("4. 在目标设备播放，记录 TTFF、rebuffer、音画同步与硬件/软件回退结果。")
    print("5. 如用于商业分发，复核软件许可证、编码 patent、素材授权与平台政策。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```


- 建议把三个阶梯都跑一遍：把时长改为 60/600/3600 秒观察存储线性增长；把色度改为 `RGB24` 与 `YUV420P` 对比未压缩码率；把 GOP 改为 1/2/4 秒观察平均首帧等待。 然后再用真实命令做一组实测，把实际文件大小与估算差异记下来，思考差异来自 VBR、音频、容器还是码率控制。
- 不要在仓库里留下临时脚本或测试文件；若任务要求静态交付，可把脚本放在用户指定的合法实验目录或文档片段中。

### 附录 D 可直接复用的 3 套工程模板

以下模板是“起点骨架”，不是无需审查即可大规模运行的生产成品。上线前必须按团队环境补齐鉴权、审计、磁盘配额、监控、许可证评审和真实设备测试；模板默认只处理自有或已授权媒体，不包含任何 DRM 绕过、盗录或破解逻辑。模板中的路径、域名、端口与密钥均为占位符或本机示例。

#### 模板 ① FFmpeg 生产级点播转码/HLS/ABR Ladder Shell 模板

- 该脚本要求输入为已授权、恒定 30fps、带合法音轨的母版；真实生产要先确认旋转、VFR、HDR/色域、可变帧率与许可。 脚本使用 Bash、`set -euo pipefail`、显式流映射和固定关键帧，输出三档 fMP4 HLS。 目录下只创建新输出，不删除源目录；失败时保留日志供排查。
- 目标码率与画面大小是示例，需用质量/体积/耗时测试调整。

```bash
#!/usr/bin/env bash
set -Eeuo pipefail

if [[ $# -ne 2 ]]; then
  echo "用法: $0 <authorized-input.mp4> <new-output-dir>" >&2
  exit 64
fi

SOURCE=$1
OUT_ROOT=$2
[[ -f "$SOURCE" ]] || { echo "输入不存在: $SOURCE" >&2; exit 66; }
command -v ffmpeg >/dev/null || { echo "未找到 ffmpeg" >&2; exit 69; }
command -v ffprobe >/dev/null || { echo "未找到 ffprobe" >&2; exit 69; }

# 这是输入契约，不是对所有源文件自动成立的假设。
FPS=30
GOP_SECONDS=2
GOP_FRAMES=$((FPS * GOP_SECONDS))
mkdir -p "$OUT_ROOT/audio"

# 先体检并留档；日志与媒体放在受控目录，避免把私人路径发到公共系统。
ffprobe -v error -show_format -show_streams -of json "$SOURCE" \
  > "$OUT_ROOT/source.probe.json"

# 统一音频。只有确认授权且源有音轨时才继续。
ffmpeg -nostdin -hide_banner -loglevel warning -y -i "$SOURCE" \
  -map 0:a:0 -vn -c:a aac -b:a 128k -ar 48000 -movflags +faststart \
  "$OUT_ROOT/audio/audio.m4a"

# name width height video_kbps maxrate_kbps bufsize_kbps average_kbps
PROFILES=(
  "720p 1280 720 2500 2800 4000 2200"
  "480p 854 480 1200 1320 1800 1000"
  "360p 640 360 650 720 900 500"
)

for row in "${PROFILES[@]}"; do
  read -r NAME WIDTH HEIGHT VIDEO_KBPS MAXRATE_KBPS BUFSIZE_KBPS AVERAGE_KBPS <<< "$row"
  DIR="$OUT_ROOT/$NAME"
  mkdir -p "$DIR"
  ffmpeg -nostdin -hide_banner -loglevel warning -y -i "$SOURCE" \
    -map 0:v:0 -an \
    -vf "scale=${WIDTH}:${HEIGHT}:force_original_aspect_ratio=decrease,pad=${WIDTH}:${HEIGHT}:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1" \
    -fps_mode cfr -r "$FPS" \
    -c:v libx264 -preset medium -profile:v high -level:v 4.1 \
    -b:v "${VIDEO_KBPS}k" -maxrate "${MAXRATE_KBPS}k" -bufsize "${BUFSIZE_KBPS}k" \
    -g "$GOP_FRAMES" -keyint_min "$GOP_FRAMES" -sc_threshold 0 \
    -pix_fmt yuv420p -color_range tv -colorspace bt709 \
    -color_primaries bt709 -color_trc bt709 \
    "$DIR/video.mp4"

  ffmpeg -nostdin -hide_banner -loglevel warning -y \
    -i "$DIR/video.mp4" -i "$OUT_ROOT/audio/audio.m4a" \
    -map 0:v:0 -map 1:a:0 \
    -c:v copy -c:a copy \
    -hls_segment_type fmp4 -hls_time 4 -hls_playlist_type vod \
    -hls_segment_filename "$DIR/seg_%03d.m4s" \
    "$DIR/index.m3u8"

  # 生成后立刻验证索引和初始化段，避免“命令成功但空清单”。
  test -s "$DIR/index.m3u8"
  grep -q "#EXT-X-MAP" "$DIR/index.m3u8"
  ffprobe -v error -show_streams -of json "$DIR/video.mp4" \
    > "$DIR/video.probe.json"
  echo "$NAME average=${AVERAGE_KBPS}k"
done

# 可在此用已验证的数据写 master.m3u8；不要使用未核实的 BANDWIDTH/CODECS。
echo "转码完成。请基于 JSON/清单实测值生成 master.m3u8，并在目标设备验证首帧、切层和音画同步。"
```


- 该模板没有把 `BANDWIDTH` 和 `CODECS` 写死在主清单里，因为真实值应来自本次编码结果、profile/level 与音频 MIME。 生产发布应在校验后写主清单，设置 CDN 缓存键、鉴权与日志，不要把音频与视频路径混成不同时间轴；也不要为了“看起来干净”用未经验证的 `rm -rf` 自动清空输出目录。
- 若未来使用商业编码器或硬件转码，先核对许可证与 device 可用性。

#### 模板 ② libav* C 解封装到解码最小闭环骨架（含错误和释放）

- 此骨架展示现代 send/receive API、错误返回、资源释放和视频帧时间戳打印。 它只解码第一条视频流，音频/渲染/滤镜留给后续模块；不包含硬件上下文协商，不能直接当成完整转码器。 编译需要与安装版本匹配的 FFmpeg 开发头文件和库，是否编译由用户环境决定。
- 代码在每次使用 packet/frame 后 unref，打开失败也能沿同一条 cleanup 路径释放。

```c
#include <libavcodec/avcodec.h>
#include <libavformat/avformat.h>
#include <libavutil/error.h>
#include <libavutil/frame.h>
#include <libavutil/pixdesc.h>
#include <stdio.h>

static int drain_decoder(AVCodecContext *dec, AVFrame *frame)
{
    int ret = 0;
    while ((ret = avcodec_receive_frame(dec, frame)) >= 0) {
        int64_t pts = frame->best_effort_timestamp;
        AVRational tb = dec->pkt_timebase;
        double seconds = (pts == AV_NOPTS_VALUE) ? -1.0 :
            (double)pts * av_q2d(tb);
        printf("frame=%lld pts=%.6f format=%s %dx%d\n",
               (long long)frame->pts, seconds,
               av_get_pix_fmt_name(frame->format),
               frame->width, frame->height);
        av_frame_unref(frame);
    }
    return (ret == AVERROR(EAGAIN) || ret == AVERROR_EOF) ? 0 : ret;
}

int main(int argc, char **argv)
{
    AVFormatContext *fmt = NULL;
    AVCodecContext *dec = NULL;
    AVPacket *pkt = NULL;
    AVFrame *frame = NULL;
    const AVCodec *codec = NULL;
    int video_index = -1;
    int ret = 0;
    char err[AV_ERROR_MAX_STRING_SIZE];

    if (argc != 2) {
        fprintf(stderr, "用法: %s <authorized-file>\n", argv[0]);
        return 64;
    }
    ret = avformat_open_input(&fmt, argv[1], NULL, NULL);
    if (ret < 0) goto fail;
    ret = avformat_find_stream_info(fmt, NULL);
    if (ret < 0) goto fail;
    ret = av_find_best_stream(fmt, AVMEDIA_TYPE_VIDEO, -1, -1, &codec, 0);
    if (ret < 0) goto fail;
    video_index = ret;
    if (!codec) goto fail;

    dec = avcodec_alloc_context3(codec);
    pkt = av_packet_alloc();
    frame = av_frame_alloc();
    if (!dec || !pkt || !frame) {
        ret = AVERROR(ENOMEM);
        goto fail;
    }
    ret = avcodec_parameters_to_context(dec, fmt->streams[video_index]->codecpar);
    if (ret < 0) goto fail;
    dec->pkt_timebase = fmt->streams[video_index]->time_base;
    ret = avcodec_open2(dec, codec, NULL);
    if (ret < 0) goto fail;

    while ((ret = av_read_frame(fmt, pkt)) >= 0) {
        if (pkt->stream_index == video_index) {
            ret = avcodec_send_packet(dec, pkt);
            if (ret < 0) {
                av_packet_unref(pkt);
                goto fail;
            }
            ret = drain_decoder(dec, frame);
            if (ret < 0) {
                av_packet_unref(pkt);
                goto fail;
            }
        }
        av_packet_unref(pkt);
    }
    if (ret != AVERROR_EOF) goto fail;

    ret = avcodec_send_packet(dec, NULL);
    if (ret < 0) goto fail;
    ret = drain_decoder(dec, frame);
    if (ret < 0) goto fail;
    ret = 0;
    goto done;

fail:
    av_strerror(ret, err, sizeof(err));
    fprintf(stderr, "媒体处理失败: %d (%s)\n", ret, err);
done:
    av_frame_free(&frame);
    av_packet_free(&pkt);
    avcodec_free_context(&dec);
    avformat_close_input(&fmt);
    return ret == 0 ? 0 : 1;
}
```


- 实际工程还要处理发送 `EAGAIN` 时先取空已有帧、流时间基为 0、pkt 属于非视频流、硬件帧下载、软件像素转换与线程同步。 `frame->pts` 可能为空，日志里同时打印 `AV_NOPTS_VALUE` 场景。 不要把 `err` 打印给不可信终端，也不要对受保护内容尝试绕过。
- 最小闭环通过后，再逐步加入 `SwsContext`、`SwrContext`、滤镜图和编码器，每一步都验证内存与时间戳。

#### 模板 ③ coturn 短期 HMAC 凭证与 RTCPeerConnection Trickle ICE 骨架

- coturn 不是“公共免费中继”，生产必须限制身份、配额、端口和日志。 下面配置启用长期共享密钥生成临时 REST（按资源路径操作的常见接口风格） 风格凭证，TLS 证书路径按你的域名与服务账号替换；`static-auth-secret` 必须从受控 secret 文件注入，绝不能写进仓库、命令行历史或聊天。

`lt-cred-mech` 与 `use-auth-secret` 的组合、配置项名称和可用性随 coturn 版本变化，上线前用官方文档和独立测试环境验证。公网 UFW/安全组要放行配置的 STUN/TURN UDP/TCP/TLS 与 relay 端口范围，并限制管理接口。

```ini
# turnserver.conf（模板；密钥和证书使用部署系统注入）
realm=turn.example.invalid
server-name=turn.example.invalid
listening-port=3478
tls-listening-port=5349
min-port=49160
max-port=49200

lt-cred-mech
use-auth-secret
# 只用运行时 secret 文件注入，不把真实值提交到仓库
static-auth-secret=REPLACE_FROM_SECRET_MANAGER

cert=/etc/coturn/tls/fullchain.pem
pkey=/etc/coturn/tls/privkey.pem
fingerprint
no-cli
no-multicast-peers
no-loopback-peers
user-quota=12
total-quota=1200
max-bps=3000000
```


- 凭证只能由服务端签发。 下面的 Node.js 路由骨架把用户名设为 `过期时间:用户ID`，密码用共享密钥对完整用户名做 HMAC-SHA1 后 Base64；这是 coturn REST 凭证构造约定，不是用来保存用户密码。 输出只给当前已登录会话，有效期建议控制在分钟级；生产还要鉴权、限流、审计、密钥轮换和错误脱敏。

```javascript
import crypto from "node:crypto";
import express from "express";

const app = express();
const TURN_SECRET = process.env.TURN_SHARED_SECRET;
if (!TURN_SECRET) throw new Error("TURN_SHARED_SECRET is required");

app.get("/turn-credentials", requireAuthenticatedSession, (req, res) => {
  const ttlSeconds = 300;
  const userId = String(req.session.userId);
  const username = `${Math.floor(Date.now() / 1000) + ttlSeconds}:${userId}`;
  const password = crypto
    .createHmac("sha1", TURN_SECRET)
    .update(username)
    .digest("base64");

  res.set("Cache-Control", "no-store");
  res.json({
    urls: [
      "stun:turn.example.invalid:3478",
      "turn:turn.example.invalid:3478?transport=udp",
      "turns:turn.example.invalid:5349?transport=tcp",
    ],
    username,
    credential: password,
    ttlSeconds,
  });
});

function requireAuthenticatedSession(_req, res, next) {
  // 实际应用必须验证登录会话、房间权限、来源和限流。
  next();
}
```


- 浏览器端先建立信令 WebSocket，再取短期 TURN 凭证与本地媒体。 远端描述到达前收到的 candidate 必须排队，设置 `setRemoteDescription` 后再依次加入；本端的 `onicecandidate` 每次立即发送，体现 Trickle ICE。
- 页面退出要关闭 peer、停止 track 和关闭信令，生产需加入信令鉴权、房间隔离、重连退避、会话 ID、超时与错误状态展示。

```javascript
const signaling = new WebSocket("wss://signal.example.invalid/room");
const pendingCandidates = [];
let remoteDescriptionReady = false;

const credentials = await fetch("/turn-credentials", {
  credentials: "same-origin",
}).then((response) => {
  if (!response.ok) throw new Error("无法获取 TURN 凭证");
  return response.json();
});

const pc = new RTCPeerConnection({ iceServers: [credentials] });
const localStream = await navigator.mediaDevices.getUserMedia({
  audio: true,
  video: true,
});
for (const track of localStream.getTracks()) pc.addTrack(track, localStream);

pc.onicecandidate = (event) => {
  if (event.candidate) {
    signaling.send(JSON.stringify({
      type: "candidate",
      candidate: event.candidate.toJSON(),
    }));
  }
};

pc.ontrack = (event) => {
  const remoteVideo = document.querySelector("#remote-video");
  if (remoteVideo) remoteVideo.srcObject = event.streams[0] ?? new MediaStream([event.track]);
};

signaling.addEventListener("message", async (event) => {
  const message = JSON.parse(event.data);
  if (message.type === "offer" || message.type === "answer") {
    await pc.setRemoteDescription(message.description);
    remoteDescriptionReady = true;
    while (pendingCandidates.length) {
      await pc.addIceCandidate(pendingCandidates.shift());
    }
  }
  if (message.type === "candidate") {
    if (remoteDescriptionReady) {
      await pc.addIceCandidate(message.candidate);
    } else {
      pendingCandidates.push(message.candidate);
    }
  }
});

// 发起方在信令 open 后创建并发送 offer；被叫方从信令收到 offer。
async function createAndSendOffer() {
  const offer = await pc.createOffer();
  await pc.setLocalDescription(offer);
  signaling.send(JSON.stringify({
    type: "offer",
    description: pc.localDescription,
  }));
}

window.addEventListener("pagehide", () => {
  for (const track of localStream.getTracks()) track.stop();
  pc.close();
  signaling.close();
});
```


- 这份骨架故意没有把 `static-auth-secret`、TLS 私钥、会话 Cookie 或房间 token 放进浏览器。 `turns` 需要正确域名证书和可信时钟；TURN 中继失败率应分别看候选未收集、pair 未通、DTLS 失败和拒绝错误。
- 正式部署还要设置 coturn 运行用户/文件权限、进程守护、日志脱敏、指标、容量与多区切换，并通过自有终端验证 UDP、TCP/TLS 和严格受限网络三类路径。

#### R3 定向补强 · av-ffmpeg-webrtc-course

##### 最小实践闭环：一段本地视频的安全直播
- 用自有短片或合成画面，先用 FFmpeg/ffprobe 官方命令检查输入流、时间基、像素格式与音频，转出一个分辨率受限且带关键帧间隔的文件；再通过 WebRTC 发到本机第二个窗口，不开公网媒体端口给陌生来源。 浏览器只获取必要设备与账号，信令服务传递 offer/answer/ICE 而不转发完整媒体。
- 记录音画不同步、首帧时间、丢包恢复、分辨率变化与取消，模拟 ICE 失败后停止轨道并释放摄像头。 完成证据包括输入许可、命令与输出参数、时间戳对齐、码率/CPU、回声消除和静音、弱网质量降级、TURN 凭据按需短时且不入源码、挂断后的资源释放。
- 没有公网 TURN 或真实目标设备时，只演示本机/局域网并标明未验证，不使用他人直播、电影或隐私摄像头画面，也不提供绕过 DRM 的录屏流程。

## 实战要点与随身工具箱

### 绝招一：先做“三秒体检”，建立可复现的媒体账本

- 拿到任何音视频问题，先别改参数。 第一步完整记录来源、版本和输入：`ffmpeg -version`、`ffmpeg -buildconf`；第二步用 `ffprobe -v error -show_format -show_streams -of json` 保存容器、流、像素、采样和时长；第三步用参考播放器验证输入是否本身异常。

把这三步写成工单固定字段，能减少一半“换电脑就复现不了”的争论。工具要来自可信渠道，日志中的 token、路径、用户和设备标识要按组织规则脱敏。

- 手里常备六个诊断维度：**流是否存在**（轨道与 `-map`）、**参数是否兼容**（codec/profile/pix_fmt）、**时间是否正确**（PTS/DTS/time_base）、**网络是否可达**（ICE/RTT/丢包）、**性能是否够**（decode/render/encode 耗时）、**许可是否合法**（素材/软件/专利/隐私）。
- 每次只改一个维度，记录修改前后差异。 不要同时关硬件、换编码器、改 GOP、加滤镜，最后虽然好了却不知道根因。

```bash
# 建议按顺序保存为受控工单字段，而不是直接在终端里猜
ffmpeg -hide_banner -version
ffprobe -v error -show_format -show_streams -of json input.mp4
ffprobe -v error -select_streams v:0 -show_entries packet=pts_time,dts_time,flags,size -of csv=p=0 input.mp4
```


- 针对 WebRTC，体检还要变成状态机证据：是否有权限、是否有 local/remote SDP、是否收到 candidate、ICE 是否 connected、DTLS 是否 connected、远端是否 `ontrack`、RTP 是否持续增长、BWE 是否足够。
- 用 `getStats` 或诊断页看连续时间序列，不能把“能创建 RTCPeerConnection”当“通话成功”。 所有中继凭证短期化，日志脱敏，测试只用授权终端。

### 绝招二：复制与重编码分家，命令必须自带验收

- “能 `-c copy` 就绝不重编”是为了保留画质并节省时间与 CPU。 换封装先 `ffprobe` 看流数、编码和时长，命令显式 `-map`，输出新文件，不用 `-y` 盲覆盖；需要改分辨率、裁剪、滤镜或帧级切点再重编码。
- 重编码前先想目标设备，网页基线优先确认 H.264/`yuv420p`/AAC 与 `faststart`，但不把所有产品都锁死在同一条命令。 编码器名、参数支持与许可证先查本机事实。

- 直播调参先设四个预算：最大 `latency`、最低稳定码率、切片/GOP 与 CPU/GPU 功耗。 关键帧间隔按帧率和业务设，不把“2 秒”复制到未知帧率；码率限制同时设 `-b:v/-maxrate/-bufsize`，并检查实际峰值。
- 调整 `preset`/`tune zerolatency` 后必须重测画质、码率突发、首帧和编码耗时，不能只看 CPU 下降。 所有测试使用合法测试图案、自拍或授权素材。

```bash
# 点播基线：慢一点换体积，输出后校验
ffmpeg -hide_banner -i input.mp4 -map 0:v:0 -map 0:a:0? \
  -c:v libx264 -preset slow -crf 22 -pix_fmt yuv420p \
  -c:a aac -b:a 128k -movflags +faststart output.mp4
ffprobe -v error -show_streams -show_format -of json output.mp4
```


- 工程上把“执行成功”“产物存在”“参数正确”“播放正确”“QoE 可接受”分开验收。 命令退出码 0 只证明进程结束，不证明设备一定能播；测试视频无花屏也不证明弱网不卡。 把每次实测参数、文件哈希、大小、时长、TTFF/rebuffer 和设备结果归档，才能形成团队基线。
- 商业发布前让法务审核 FFmpeg 构建、第三方库、编码标准/`patent`、平台政策和素材许可，结论以最新官方文本与律师意见为准。

### 典型故障复盘与排查顺序（6 类）

- 第一类故障是“网页上传黑屏但有声音”：源是 10-bit/HEVC/4:4:4 或容器参数不兼容。 排查顺序是先 `ffprobe`，在本地参考播放器复现，再生成 H.264/8-bit `yuv420p` 兼容衍生文件并检查旋转、色域和时长；不要把改后缀当修复。
- 第二类是“FFmpeg 转码跑了一小时文件更大”：没区分复制与重编、CRF/码率目标和源分辨率不合理。 先比较流参数与目标，再以短合法片段做参数阶梯，确认质量/体积/耗时后批量。

- 第三类是“直播越播越慢”：编码缓冲、TCP 队列或播放器缓冲累积。 查 GCC/BWE、发送码率与队列，调短 lookahead、关键帧与拥塞反馈，不要把缓冲无限增大；WebRTC 用 `NACK`/`FEC` 时也要设截止时间和上限。
- 第四类是“只有部分用户 WebRTC 黑屏”：典型是 NAT/防火墙/TURN 或 TLS 凭证，按 candidate pair、ICE、DTLS、RTP 逐级查，补上合规 `TURN` 多路径，而不是让所有用户降级到高延迟协议。

- 第五类是“音画不同步”：从源时间戳、时间基、B 帧、音频时钟和播放端缓冲查，用参考设备和可控环境复现；一次性固定偏移可能只在某一设备有效。 第六类是“绿屏/内存涨”：检查 GPU 纹理平面/stride/range、Surface 生命周期、MediaCodec 释放、回调与定时器，而不是不断重启。
- 每次排障都留下最小复现、变更前后证据和回归清单；若任务禁止测试文件和浏览器，就只做允许的静态检查并明确未验证边界。

```text
排障四步：
1 冻结现场：版本、输入、日志、时间线、会话 ID
2 分层排除：容器/编码/时间/网络/性能/权限
3 最小修复：只改一个变量，保留回滚路径
4 验收复盘：目标设备、弱网、边界与法务合规
```


### 一招验真：用一个合法小实验验证整条链路

- 给自己出一道能证明理解题：取一段自己拍摄、时长 30 秒的 1080p/30fps 视频，先保存 `ffprobe` JSON；生成一档 720p 与一档 360p H.264/AAC，固定 60 帧 GOP 并关闭场景切换增插关键帧；生成 HLS 分片和主清单；确认各档关键帧边界、`EXT-X-MAP`、音频与视频时间轴；用本地短期签名服务保护清单与分片；在自有终端用限速网络观察起播、切层、卡顿和延迟；最后故意提交过期签名验证拒绝。
- 全程不触碰公网、不处理未授权素材、不绕过任何 DRM、不新增仓库测试文件。

- 验真不是“页面能播”四个字。 准备一张证据卡：流参数、GOP/切片实测、不同网络下的实际档位与 TTFF/rebuffer、音画同步观察、签名过期/篡改拒绝、许可证与素材授权记录。
- 若没有 FFmpeg、播放器、签名服务或真实设备，就只完成 Python 预算与静态清单检查，并明确标注“本地 Python 验证通过；FFmpeg/真实媒体/浏览器/设备待实测”。 诚实说明边界，比假装全部打通更接近可交付工程。

```text
最终自检：
[ ] 我能解释每一层输入/输出和失败路径
[ ] 我的命令显式映射流、输出新文件并验证结果
[ ] 我记录了码率/GOP/时间戳/首帧/卡顿的真实证据
[ ] 我说明了软硬件差异、设备边界与未验证项
[ ] 我遵守 LGPL/GPL、patent、平台与内容版权红线
[ ] 我能在不打开未授权流、不绕过 DRM 的前提下完成实验
```



### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`WebRTC`** | Web Real-Time Communication | 浏览器间超低延迟直连音视频通话技术 |
| **`H.264`** | AVC / H.264 | 兼容性最好的通用视频编码 |
| **`CDN`** | Content Delivery Network | 内容分发网络：把静态资源缓存到离用户最近的节点加速 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`UDP`** | User Datagram Protocol | 快速无连接协议：低延迟不保必达，适合音视频和游戏 |
| **`HTTP`** | HyperText Transfer Protocol | 网页明文传输协议，浏览器和服务器沟通的基础规则 |
| **`TLS`** | Transport Layer Security | 传输层安全加密协议，给网络连接上锁（SSL 的现代版） |
| **`TCP`** | Transmission Control Protocol | 可靠传输协议：先握手、丢包重传，适合网页和文件 |
| **`AV1`** | AOMedia Video 1 | 新一代开源免专利费视频编码 |
| **`RTT`** | Round-Trip Time | 往返耗时：请求从发出到收到回复的毫秒数 |
| **`H.265`** | HEVC / H.265 | 比 H.264 省约一半体积的 4K 常用编码 |
| **`RTSP`** | Real Time Streaming Protocol | 安防摄像头常用实时拉流协议 |
| **`NAT`** | Network Address Translation | 网络地址转换：让多台设备共用一个公网 IP 上网 |
| **`HDR`** | High Dynamic Range | 高动态范围：亮处不过曝、暗处有细节的画面标准 |


### 精通级毕业验收项目与交付标准（音视频工程基础：FFmpeg、流媒体与 WebRTC（40 课 + 4 附录））

- **综合实战任务**：搭建一条端到端音视频处理/传输验证链路并记录码率、延迟、同步偏差与兼容设备表。核心检验术语：`WebRTC`、`H.264`、`CDN`、`API`。
- **安全与边界红线**：遵守音视频版权、肖像权与直播合规标识要求。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 在不同浏览器/移动端播放无严重音画不同步、破音或黑屏 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 只测单一格式和本机网卡，遇弱网丢包或编码不支持就全挂 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
