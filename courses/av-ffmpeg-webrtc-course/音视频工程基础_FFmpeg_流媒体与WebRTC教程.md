# 音视频工程基础：FFmpeg、流媒体与 WebRTC（24 课 + 2 附录）

> **官方下载与权威文档直链**（适配基线：`FFmpeg 7.x · WebRTC · HLS/SRT` · 核验 `2026-12`）：[FFmpeg 官网与文档](https://ffmpeg.org/documentation.html) · [WebRTC 官方文档](https://webrtc.org/) · [MDN WebRTC API](https://developer.mozilla.org/en-US/docs/Web/API/WebRTC_API) · [MDN Media Source Extensions](https://developer.mozilla.org/en-US/docs/Web/API/Media_Source_Extensions_API)
> *合规提示：仅用于自研合法音视频处理、直播与通信工程；严禁盗录受版权保护内容、绕过 DRM 加密或未经同意偷录他人音视频！注意商业发布需核对 `GPL/LGPL` 与编解码专利许可。*

> **前置知识与本课定位**：建议先懂 [《命令行与环境基础》](../cli-terminal-shell-foundation/命令行终端与开发环境通用基础_Win_macOS_Linux教程.html) 与基础网络常识。本课正好把你已有的 [《摄影剪辑》](../photo-video-editing-course/摄影拍照_手动调参与视频剪辑教程.html)、[《直播与 OBS》](../livestreaming-zero-to-pro/直播零基础到商业操盘与OBS教程.html)、[《JNI/NDK》](../jni-ndk-course/JNI与Android_NDK跨语言原生开发教程.html) 和 [《车载投屏》](../car-projection-dev-course/车载互联投屏开发_AndroidAuto_CarPlay_CarLife_HiCar教程.html) 串成一条高薪稀缺护城河！

## 阶段一：彻底搞懂数字视频与音频（第 1–5 课）
### 第 1 课 `【核心必学】` 容器（`.mp4/.mkv`）≠ 编码（`H.264/HEVC`）
> **大白话类比**：`.mp4` / `.mkv` / `.flv` / `.mov` 只是**快递纸箱（容器格式）**，箱子里面装的视频流（`H.264 / H.265(HEVC) / AV1`）、音频流（`AAC / Opus`）和外挂字幕流才是**真正的货物（编码格式）**！
- **常见困惑一秒解开**：为什么两个后缀都是 `.mp4` 的视频，一个在老浏览器里正常播，另一个黑屏只有声音？因为第二个纸箱里装的是老播放器解不了的 `H.265` 或 `10-bit` 编码流——所以直接把 `.mkv` 重命名改后缀成 `.mp4` 往往无效，需要用 `ffmpeg -i in.mkv -c copy out.mp4` 无损“换箱子”！

### 第 2 课 `【核心必学】` 未压缩视频有多恐怖？为什么必须编码！
- **震撼算账**：一段 `1920×1080`、30fps、每像素占 3 字节（RGB）的原始未压缩画面，1 秒就需要 `1920 × 1080 × 3 × 30 ≈ 186 MB`，**1 分钟高达 `11 GB`**！不压缩根本没法上网看视频！
- **视频压缩两大法宝**：1) **空间冗余（帧内压缩）**：同一帧天空一片蓝，不用逐像素记一百万次蓝色；2) **时间冗余（帧间压缩）**：演讲视频背景墙 10 秒不动，只需记第 1 帧完整图 + 后面嘴唇微动的运动残差，体积瞬间压缩 **100–500 倍**！

### 第 3 课 `【核心必学】` `YUV420` 采样与人眼欺骗术
- **生理学黑科技**：人眼视网膜对**明暗亮度（`Y`）**的分辨力极强，但对**色度彩度（`U / V`）**其实相当迟钝！
- **`YUV420p` 为什么统治互联网**：每 4 个相邻像素各自保留独立亮度 `Y`，却**共用 1 组色度 `U/V`**——肉眼几乎看不出差别，体积立刻白省 **50%**！
- **兼容性救命参数**：发网页、微信、苹果手机的 H.264 视频，FFmpeg 必加 **`-pix_fmt yuv420p`**（否则专业相机导出的 `yuv444p` 或 `10-bit` 在 Safari/老安卓上直接黑屏！）。

### 第 4 课 `【核心必学】` `I / P / B` 帧、`GOP` 与首屏秒开
| 帧类型 | 大白话含义 | 压缩率 | 延迟与拖进度条影响 |
| --- | --- | :---: | --- |
| **`I 帧`（关键帧）** | 独立完整的一张图 | 最低（最大） | 拖动进度条/直播秒开必须从最近的 I 帧起解 |
| **`P 帧`（前向预测）** | 只存相对前面帧的差异 | 中 | 顺序解码即可，**低延迟直播/通话主力** |
| **`B 帧`（双向预测）** | 同时参考前后帧（需等后帧到了才能解！） | 最高（最省体积） | **增加编解码缓冲延迟！实时通话/投屏必须禁用 B 帧！** |
- **`GOP`（关键帧间隔）**：两个 I 帧间的距离。点播可设 2–5 秒省码率，直播推荐 **2 秒**（确保观众点进直播间最快 2 秒内出首帧画面！）。

### 第 5 课 `【核心必学】` 数字音频基石：采样率、位深、声道与 `PCM`
- **声音如何变数字**：麦克风把连续空气声波每秒切 `48,000` 次（**采样率 `48kHz`**，视频与通话标准；CD 音乐为 `44.1kHz`），每次振幅用 `16-bit` 整数记录（**位深**），左右双耳为 2 声道——这串未压缩原始数据叫 **`PCM`**（`.wav` 文件里装的就是它）。
- **主流音频压缩**：点播/MP4 兼容首选 **`AAC`**（128–192 kbps）；实时通话/WebRTC 王者是 **`Opus`**（低至 32 kbps 语音依旧清晰且超低延迟！）。

## 阶段二：FFmpeg 命令行与排错神器（第 6–10 课）
### 第 6 课 `【核心必学】` 三端安装 FFmpeg & 常用命令生成器
- Windows：`winget install Gyan.FFmpeg`；macOS：`brew install ffmpeg`；Ubuntu：`sudo apt install ffmpeg`。安装后终端输入 `ffmpeg -version` 确认生效。直接用下方离线生成器一键拼出常用转码/裁切/抽音轨命令：
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `ffmpeg_cmd_builder`。

### 第 7 课 `【核心必学】` `ffprobe` 排错：先体检再转码
- **音视频排障第一定律**：遇到“上传失败 / 只有声音没画面 / 音画不同步 / 网页加载半天”，别盲目重转码！先跑体检命令：
```bash
ffprobe -v error -show_format -show_streams input.mp4
```
- 重点盯 5 个字段：`codec_name`（是不是浏览器不认的编码）、`pix_fmt`（是不是 `yuv420p`）、`r_frame_rate`（是不是奇怪的变帧率 VFR）、`sample_rate`（是不是 `48000`）与 `bit_rate`！

### 第 8 课 `【核心必学】` 码率控制：`CBR` vs `VBR` vs `CRF`
- **`CRF`（恒定视觉质量，点播存档首选！）**：告诉编码器“你帮我保住画质水准（`libx264` 常用 `18–23`，越小越清晰），静态PPT省码率、爆炸打斗自动多给码率”，体积画质比最香！
- **`CBR`（恒定码率）与受限 `VBR`（直播推流首选！）**：网络带宽是固定的水管，直播若遇到复杂画面码率瞬间飙 3 倍会立刻卡成 PPT，必须锁死 `-b:v` + `-maxrate` + `-bufsize` 平滑推流！

### 第 9 课 `【进阶精通】` 音画同步（`PTS / DTS`）核心原理
- **为什么需要两个时间戳**：因为 `B 帧` 要参考后面的 `P 帧`，所以视频包**解码顺序（`DTS`，Decoding Timestamp）**和真正**上屏显示顺序（`PTS`，Presentation Timestamp）**并不一致！
- **播放器同步铁律（Audio Master）**：人耳对声音卡顿/变速极其敏感，而人眼对画面多停或跳过 1 帧几乎无感！所以播放器几乎一律以**音频时钟为基准**：视频 PTS 慢了就丢帧追赶，快了就多等几毫秒！

### 第 10 课 `【核心必学】` 硬件加速直觉（`NVENC` / `VideoToolbox` / `MediaCodec`）
- **软编（CPU `libx264/libx265`）**：同等码率下压缩效率与画质最好，但 4K 实时编码会把 CPU 烤到 100%；
- **硬编/硬解（专用硅片）**：NVIDIA 显卡用 `NVENC/NVDEC`、苹果用 `VideoToolbox`、Android 用 `MediaCodec`——**功耗极低、延迟毫秒级、不烫手**，是手机直播、车载投屏与云端大规模并发转码的刚需！

<details>
<summary>自测：为什么两个都是 .mp4 后缀的视频，在老浏览器里一个能播一个黑屏只有声音？</summary>
后缀只是容器封装格式。黑屏的那个很可能里面装的是浏览器/硬件不支持的视频编码（如部分 HEVC/AV1 或非 yuv420p 色彩采样），用 ffprobe 一查便知。
</details>

## 阶段三：直播与点播流媒体协议（第 11–15 课）
### 第 11 课 `【核心必学】` 推流 vs 拉流全链路全景
把一场百万观众同时在线的直播拆成 5 段接力赛：
`1. 主播端采集与编码（OBS/手机） → 2. 上行推流（RTMP/SRT/WHIP） → 3. 源站媒体服务器（转码多清晰度、录制、鉴黄审核） → 4. 全球 CDN 边缘节点分发 → 5. 观众端拉流（HTTP-FLV / HLS / WebRTC）解码渲染`。

### 第 12 课 `【核心必学】` `RTMP`、`HTTP-FLV` 与 `HLS` 延迟大比拼
| 协议 | 典型端到端延迟 | 核心优缺点与适用场景 |
| --- | :---: | --- |
| **`HLS (.m3u8)`** | `5–30 秒`（LL-HLS `2–3s`） | 基于普通 HTTP 静态切片，防火墙穿透无敌、CDN 最省钱；适合点播与万人不互动大直播 |
| **`HTTP-FLV`** | `1–3 秒` | 长连接持续下推 FLV 流，国内电商/秀场直播主力（网页靠 `mpegts.js / flv.js` 经 MSE 播） |
| **`WebRTC` / `SRT`** | `0.2–0.6 秒` | 基于 UDP 极低延迟抗丢包，专攻连麦 PK、在线会议、云游戏与跨国专业回传 |

### 第 13 课 `【核心必学】` 自适应码率（ABR）：网差自动切流畅
- **为什么看视频进电梯时画面变糊但不断播？**：服务端把同一段视频提前转出 `1080p / 720p / 480p` 三套对齐关键帧（GOP 对齐）的切片写入主清单 `master.m3u8`；播放器每隔几秒测一次实际下载吞吐，网速掉下来就**无缝切到低清晰度切片**，宁可暂时糊一点也绝不转圈黑屏！

### 第 14 课 `【进阶精通】` 用 `nginx` / `SRS` / `MediaMTX` 搭本地实验流媒体服务
- 零成本在内网亲手跑通完整推拉流闭环：用 Docker 一条命令拉起开源 **`SRS`** 或轻量单文件 **`MediaMTX`** → OBS 推流到 `rtmp://127.0.0.1/live/test` → 用 `ffplay` / VLC 拉流，并在镜头前摆一块电子秒表，手机拍下“原秒表 vs 播放画面秒表”之差，一眼量出真实端到端延迟！

### 第 15 课 `【核心必学】` 弱网抗丢包常识（`FEC` / `ARQ` / `JitterBuffer`）
- **为什么实时视频会议不能靠 TCP 死等重传？**：TCP 丢一个包就阻塞整条队列，等重传回来 500ms 早就卡顿变机器人声了！
- **实时弱网三剑客**：
  1. **`NACK / ARQ`**：快速选择性只重传丢失的那 1 个关键包（超时直接弃）；
  2. **`FEC`（前向纠错）**：发 4 个数据包顺带发 1 个冗余校验包，丢 1 个当场算回来不用重传；
  3. **`JitterBuffer`（抖动缓冲）**：把忽快忽慢到达的乱序 UDP 包重新排整齐再平稳播放！

## 阶段四：WebRTC 实时音视频通信（第 16–20 课）
### 第 16 课 `【核心必学】` WebRTC 三大基石：信令、NAT 穿透、媒体协商
- **新手最常问：“WebRTC 信令服务器用什么协议？”**——WebRTC 标准**刻意没规定信令协议**！你可以用 WebSocket、HTTP 轮询甚至二维码把双方的 **`SDP`（Offer/Answer：声明“我支持 H.264/Opus”）** 和 **`ICE Candidate`（网络候选 IP:端口）** 互相转交，只要握手换完，音视频流就直连飙起来！

### 第 17 课 `【核心必学】` `STUN`、`TURN` 与 `ICE`（为什么公司内网视频连不上？）
> **大白话类比**：两台手机各自藏在家用路由器与公司防火墙（NAT）后面，不知道彼此公网门牌号：
- **`STUN`（照镜子服务器）**：极便宜，帮你问出“我在公网上的临时门牌号 IP:端口”；对普通家庭宽带 P2P 打洞成功率约 80%。
- **`TURN`（中继转发服务器）**：遇到严格对称型 NAT 或公司防火墙打洞失败时，**由 TURN 服务器当中间邮局代转音视频流**！**生产血泪经验：不配 `coturn` TURN 兜底，上线后必有 10%–20% 企业/校园网用户永远黑屏转圈！**

### 第 18 课 `【进阶精通】` 1v1 点对点 vs `MCU` vs `SFU` 多人会议架构
| 多人会议架构 | 工作原理 | 优缺点与行业现状 |
| --- | --- | --- |
| **Mesh（全员两两直连）** | 10 个人每人上传 9 路、下载 9 路 | 超过 4 人立刻把上行带宽和手机 CPU 烧爆 |
| **`MCU`（合流服务器）** | 服务器解码所有人画面拼成 1 张大图再重编码下发 | 极吃服务器昂贵 GPU/CPU 算力、布局不灵活 |
| **`SFU`（选择性转发，现代王者！）** | 每人只上传 1 路（或大/小双流 Simulcast），服务器不解码只原样转发 | 服务器极省算力、延迟低、支持发言人切高清/缩略图看小流！ |

### 第 19 课 `【核心必学】` 3A 音频处理：回声消除 `AEC`、降噪 `ANS`、增益 `AGC`
实时通话听感好不好，一半取决于浏览器/SDK 内置的 **3A 音频引擎**：
- **`AEC`（回声消除）**：从麦克风录到的声音里实时扣掉你扬声器正在播放的对方原声，彻底消灭刺耳啸叫与回音；
- **`ANS`（噪声抑制）**：滤除空调轰鸣、键盘敲击与马路底噪；
- **`AGC`（自动增益控制）**：自动把轻声细语拉亮、把贴麦大喊压稳不爆音！

### 第 20 课 `【进阶精通】` 加密与安全：`DTLS-SRTP`
- WebRTC 天生强制端到端传输加密：**绝不支持明文裸传！** 媒体流走 **`SRTP`** 加密、密钥由 **`DTLS`** 握手协商，信令通道生产必走 **`wss://`**；同时现代浏览器强制要求页面部署在 **`https://`**（本机调试允许 `localhost`）才授予 `getUserMedia()` 摄像头与麦克风权限！

## 阶段五：工程化、许可证与通关实战（第 21–24 课）
### 第 21 课 `【核心必学】` FFmpeg 商用 `LGPL` vs `GPL` 许可红线
- **闭源商业软件必踩的法务雷区**：FFmpeg 核心默认是 **`LGPL`**（动态链接遵守条款可用于闭源商业软件），但只要你编译时打开了 `--enable-gpl`（如静态编入了 `libx264` / `libx265`），整套产物就受 **`GPL` 强传染协议**约束，闭源分发存在明确侵权风险！
- **合规正路**：商业 App 优先调用系统自带硬件编解码（MediaCodec / VideoToolbox），或使用合法 LGPL 动态链接配置（如 OpenH264）并在上线前经法务核验编解码专利许可！

### 第 22 课 `【进阶精通】` 移动端接入 FFmpeg / WebRTC 与 JNI 衔接
- Android 端引入原生 C/C++ FFmpeg 时，优先用 NDK 交叉编译裁剪版 **`arm64-v8a`**（只保留实际用到的解封装与编解码器，把 `.so` 体积从 30MB 压到 4MB！），编译链接注意兼容 **`16 KB` 内存页对齐**，并且解码渲染优先走 `MediaCodec + Surface` 零拷贝直出屏幕，避免 CPU 软解把手机烤到降频！

### 第 23 课 `【求职考证】` 音视频工程师高频面试 5 问
1. **I/P/B 帧作用及为何直播/连麦禁用 B 帧**：B 帧双向依赖后帧引入重排缓冲延迟；
2. **音画同步为何通常以音频时钟为主（Audio Master）**：人耳对音频中断/变速远比人眼对单帧视频跳变敏感；
3. **HLS / HTTP-FLV / WebRTC 延迟与适用边界对比**；
4. **WebRTC ICE 流程与为何企业网必须配 TURN 服务器**；
5. **SFU vs MCU 架构优缺点及 Simulcast 大小流作用**。

### 第 24 课 `【通关实战】` 本地转码切片 + 浏览器 HLS 播放体验闭环
拿一段手机拍的 30 秒原片在本地终端完成全流程实操验真：
```bash
# 1. 转成全平台 100% 兼容且支持网页边下边播的 MP4
ffmpeg -i raw.mov -c:v libx264 -pix_fmt yuv420p -crf 23 -c:a aac -b:a 128k -movflags +faststart web_ok.mp4
# 2. 切成 4 秒一片的 HLS 点播流
ffmpeg -i web_ok.mp4 -c copy -hls_time 4 -hls_list_size 0 out.m3u8
```
用 `ffprobe` 对比转码前后体积、编码格式与像素格式，完成音视频工程师第一张成绩单！

<details>
<summary>自测：为什么公司做的网页 WebRTC 视频会议，在手机热点下正常，一换到某些企业 Wi-Fi 就永远转圈黑屏？</summary>
企业防火墙常为严格对称型 NAT，STUN 无法直接打洞穿透，必须配置可用的 TURN 中继服务器兜底转发媒体流。
</details>

## 附录
### 附录 A 音视频核心协议与延迟速查表
| 协议 | 典型延迟 | 场景 |
| --- | --- | --- |
| `HLS` | 5–30s（LL-HLS 2–3s） | 点播、万人大直播、CDN 友好 |
| `HTTP-FLV` | 1–3s | 国内低延迟秀场/电商直播 |
| `RTMP` | 1–3s | 主播端上行推流 |
| `SRT` | 0.5–2s | 弱网跨国专业制作回传 |
| `WebRTC` | 0.2–0.6s | 实时会议、连麦、远程桌面、车载协同 |

### 附录 B 5 大音视频高频坑点排错
1. 转码后苹果/安卓/网页播不了 → 忘了加 `-pix_fmt yuv420p`。
2. 网页 MP4 拖动进度条要等全部下载完 → 忘了加 `-movflags +faststart`。
3. 直播/通话延迟高且卡顿 → 检查是不是误开了大量 `B` 帧或过长 `GOP`。
4. 线上 WebRTC 只见自己看不见别人 → 排查 `HTTPS`、`STUN/TURN` 与 `SDP/ICE` 交换日志。
5. 闭源商业软件直接静态链接了 GPL 版 FFmpeg → 立刻排查编译开关合规风险！

### 附录 C：可运行阶梯实验与验收指南（含失败路径）

#### C1 诚实证据边界声明

- 本附录的**码率/文件大小、GOP 帧数、ICE 候选决策、PTS/DTS 漂移** 是 Python 标准库数字演算，**本机 Python 3 可实跑**（假设参数已写明，不是实测）。
- 本机探测：**`ffmpeg` / `ffprobe` 有（`ffmpeg version 8.1-full_build-www.gyan.dev`，只跑了 `ffmpeg -version`）**；但**没有对真实视频素材跑这些命令**、没有 WebRTC 信令服务/摄像头/浏览器；不伪造实测延迟/码率/FPS。FFmpeg 参数以 `ffmpeg -h` / 官方文档为准。本课 `prereq_level=进阶`。**零原始 LaTeX**。

#### C2 阶梯实验（4 个递进：码率/GOP → ICE → PTS/DTS → FFmpeg 命令）

**实验 1：视频码率/文件大小与 GOP 关键帧估算器**

```python
# av_budget_lab.py（节选） — 只用标准库
print('== 码率->文件大小 (MB = Mbps×秒/8) ==')
for name,mbps in [('1080p@8Mbps',8),('4K@25Mbps',25),('4K@50Mbps',50)]:
    per_h=mbps*3600/8
    print('%s: %.1f MB/小时, %.1f GB /2小时'%(name,per_h,per_h*2/1024))
print('GOP: 30fps 2s -> 60帧/keyframe; 10s -> 300帧; 首帧/seek要回退上个关键帧最多10s -> 拖动卡')
for g in (2,5,10): print('gop=%ds @30fps = %d 帧; seek 最坏 %d ms'%(g,g*30,g*1000))
```
**预期输出**：1080p@8Mbps `3600.0 MB/小时, 7.0 GB/2小时`；4K@25 `11250MB/h,22.0GB/2h`；4K@50 `22500MB/h,43.9GB/2h`；GOP 2s→60帧/2.0s、5s→150/5s、10s→300帧/10s。
**失败路径**：GOP 10s 太大→首帧/拖动要一直解到上一个关键帧（最多 10s 卡）；太小→码率涨。**经验 GOP=1–2s**；`-g 60 -keyint_min 60 -sc_threshold 0` 固定关键帧；`ffprobe -skip_frame nokey` 看真实 pts。

**实验 2：WebRTC 连接建立 / ICE / STUN / TURN 状态排查（候选类型决策表）**

```python
print('类型优先级: host 126 > prflx 110 > srflx 100 > relay 0（RFC8445 推荐）')
for nat in ('无NAT同局域网','普通NAT','对称NAT/严格防火墙','全部超时'):
    print('NAT=%s -> %s'%(nat, {'无NAT同局域网':'host 直连','普通NAT':'srflx(STUN) 公网映射','对称NAT/严格防火墙':'relay(TURN) 兜底','全部超时':'ICE failed 重连/查 STUN/TURN 端口'}[nat]))
print('candidate 文本例: candidate:1 1 udp 2122260223 192.168.1.5 50000 typ host')
```
**预期输出**：优先级 host126>prflx110>srflx100>relay0；NAT 决定 host→srflx→relay→ICE failed 的路径；candidate 行含 `typ host`。
**失败路径**：只配 STUN 无 TURN → 对称 NAT 连接失败；ICE candidate 全是空→没交换 SDP / 防火墙；`iceConnectionState failed` → 查 STUN/TURN 的 3478/5349 端口、凭证；`disconnected`→网络抖动。**排查**：`chrome://webrtc-internals` 看 candidate pair 的 `succeeded/nominated`、RTT/loss；`addr` 看 SDP trickle。

**实验 3：音画同步 PTS/DTS 漂移模拟**

```python
fps=30; dur=3600
print('video: %d 帧 × 33.333ms = %.1fs'%(fps*dur,dur))
for err in (0.0001,0.001,0.01):
    print('音频时钟偏 %+.2f%% -> 1小时后漂 %.2f 秒'%(err*100,dur*err))
print('video PTS 秒=frame/30; B帧DTS=decode order（显示顺序写PTS）; A/V差>100ms轻微,>300ms明显口型不对')
```
**预期输出**：`108000帧×33.333ms=3600.0s`；偏0.01%→0.36s、0.10%→3.60s、1.00%→36.00s；`PTS 秒=frame/30`。
**失败路径**：用解码顺序当显示→B帧画面抖；音频时钟偏 0.1% 一小时漂3.6秒→口型不对；先解音频后解视频没按 `start_time` 对齐→起点 offset。**修**：按 PTS 对齐、`aresample`/`-async 1`/`-vsync cfr`；`ffprobe -show_entries stream=start_time,duration,time_base`；A/V差>100ms 微、300ms 明显。

**实验 4：FFmpeg 常用 5 条命令（本机版本已查；未对真实素材执行）**

```bash
# 0) 先看版本/能力（本机：ffmpeg version 8.1-full_build-www.gyan.dev）
ffmpeg -version

# 1) 转码：H.264 CRF 质量模式 + AAC 音频（CRF 越小越清晰/越大文件）
ffmpeg -i input.mp4 -c:v libx264 -preset medium -crf 23 -c:a aac -b:a 128k out.mp4

# 2) 无损剪切（-c copy 不重编码，GOP 边界会对齐到关键帧）
ffmpeg -ss 00:00:30 -i input.mp4 -to 00:00:10 -c copy cut.mp4

# 3) 流式播放优化：moov 移到文件头（faststart），网页秒开
ffmpeg -i in.mp4 -c copy -movflags +faststart web.mp4

# 4) 查关键帧/关键帧间隔：只列关键帧（nokey skip）
ffprobe -v error -select_streams v:0 -skip_frame nokey -show_entries frame=pts_time -of csv=p=0 in.mp4

# 5) 排错：全解码一遍，只报错误（有错 stderr 会显示）
ffmpeg -v error -i in.mp4 -f null -
```
**失败路径**：`-ss` 放在 `-i` 前和后的差别（前快但不准；精确放后）；`-c copy`剪切起于非关键帧→画面前黑/花；`-movflags +faststart` 忘→网页等整个下载；`-f null -`没输出=能解码；有 err 按日志定位。**以 ffmpeg 官方文档/ffmpeg -h 为准。**

#### C3 常见翻车排查表

| 症状 | 根因 | 排查方法 | 正确修复 |
|---|---|---|---|
| 视频 4K 一小时 10 多 GB | 码率太高/不看预算 | mbps×3600/8 | 按预算码率、H.264/HEVC CRF |
| 拖动进度条卡 10s | GOP 太大 | ffprobe nokey 看间隔 | GOP 1–2s、`-g 60` |
| 对称 NAT 通话连不上 | 只配 STUN 没 TURN | chrome webrtc-internals candidate | 上 TURN relay 3478/5349 |
| 口型越播越不齐 | 音频时钟漂 | ffprobe start_time | aresample/-async、PTS对齐 |
| web 播放要等下完 | moov 在尾 | 看文件结构 | `-movflags +faststart` |
| ffmpeg 报错不知哪 | 全屏滚 | `-v error ... -f null -` | 看第一行 err，按官方 |

#### C4 验收自测题（4 题，先答再看）

<details>
<summary>1. 1080p@8Mbps 1小时多大？GOP 10s@30fps 多少帧？有什么坑？</summary>
8×3600/8=3600MB=3.6GB（2h 7.0GB）。GOP10s=300帧，seek最坏回退10s→拖动卡。修 GOP1–2s（60帧/30fps）or 固定 `-g 60`。
</details>

<details>
<summary>2. host/srflx/relay 是什么？对称 NAT 该用什么？</summary>
host=本机接口候选（局域网直连）；srflx=经 STUN 得到的公网映射；relay=经 TURN 中继的转发候选（最后兜底）。优先级 host126>prflx110>srflx100>relay0。对称 NAT 必须 TURN relay；都超时→ICE failed 查端口/凭据。
</details>

<details>
<summary>3. PTS 和 DTS 差在哪？音频时钟偏 0.1% 一小时会怎样？</summary>
DTS 是解码顺序，PTS 是显示时间（B帧要重排）。音频时钟偏0.1%→3600×0.001=3.6s 漂移→口型不对。修 PTS 对齐、resample/-async、ffprobe start_time。
</details>

<details>
<summary>4. 5 条 FFmpeg 命令分别干嘛？本机有 ffmpeg 吗？</summary>
版本 → 转码 `-c:v libx264 -crf 23 -c:a aac` → 无损剪 `-c copy`（看关键帧）→ `-movflags +faststart` → `ffprobe -skip_frame nokey`关键帧 → `-v error -f null -` 全解码排错。本机 ffmpeg8.1 有但只挂了 -version，未对真实素材执行。
</details>


## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 排查“音画不同步/没声音/播不了”第 1 秒先跑 **`ffprobe -v error -show_streams input.mp4`**，一眼看清编码（H.264/HEVC/AV1）、像素格式（网页兼容必选 **`yuv420p`**！）、采样率与时长！
2. 用 FFmpeg 无损剪片段/换容器直接加 **`-c copy`**（秒完成、零画质损失！）；只有在要精准切帧、烧字幕、改分辨率时才重编码。
3. WebRTC 跨公网连不通 90% 是 **NAT 穿透失败**：STUN 只能搞定部分，**生产商用必自建 `coturn` TURN 中继服务器并开短期凭证！**

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：FFmpeg 忘加 `-movflags +faststart` 网页播放卡半天、转码强行重编码本来兼容的流白白等 1 小时、WebRTC 公网连不上只因少了 TURN 中继。救火顺序：① 调试先 `ffprobe` 看清容器/编码/像素格式（能 `-c copy` 绝不重编）；② WebRTC 查 `chrome://webrtc-internals` 看 ICE Candidate 是否全 failed；③ 穿透失败补配 TURN 服务器。

### 三、随身工具箱与老手组合口诀
- ffprobe + MediaInfo（视频体检必开第一工具）
- chrome://webrtc-internals（实时看 ICE 状态、丢包、码率与 jitter buffer）
- VLC / mpv（检验奇怪编码与精准逐帧播放）

> **组合用法口诀**：音视频排障永远先 `ffprobe` 后 `ffmpeg` → H.264 兼容性导出 `-pix_fmt yuv420p -movflags +faststart` → WebRTC 联调必开 `webrtc-internals` 曲线图。

### 四、「一招验真」带徒弟自检
- **通关动作**：用 `ffmpeg` 不重编码无损截取一段视频的 10 秒并加上 `faststart`，再用 `ffprobe` 检验音视频编码、帧率、像素格式未发生变化。
