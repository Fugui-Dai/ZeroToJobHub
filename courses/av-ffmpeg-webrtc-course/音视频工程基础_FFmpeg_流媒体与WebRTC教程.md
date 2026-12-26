# 音视频工程基础：FFmpeg、流媒体与 WebRTC（24 课 + 2 附录）

> **官方下载与权威文档直链**（适配基线：`FFmpeg 7.x · WebRTC · HLS/SRT` · 核验 `2026-12`）：[FFmpeg 官网与文档](https://ffmpeg.org/documentation.html) · [WebRTC 官方文档](https://webrtc.org/) · [MDN WebRTC API](https://developer.mozilla.org/en-US/docs/Web/API/WebRTC_API) · [MDN Media Source Extensions](https://developer.mozilla.org/en-US/docs/Web/API/Media_Source_Extensions_API)
> *合规提示：仅用于自研合法音视频处理、直播与通信工程；严禁盗录受版权保护内容、绕过 DRM 加密或未经同意偷录他人音视频！注意商业发布需核对 `GPL/LGPL` 与编解码专利许可。*

> **前置知识与本课定位**：建议先懂 [《命令行与环境基础》](../cli-terminal-shell-foundation/命令行终端与开发环境通用基础_Win_macOS_Linux教程.html) 与基础网络常识。本课正好把你已有的 [《摄影剪辑》](../photo-video-editing-course/摄影拍照_手动调参与视频剪辑教程.html)、[《直播与 OBS》](../livestreaming-zero-to-pro/直播零基础到商业操盘与OBS教程.html)、[《JNI/NDK》](../jni-ndk-course/JNI与Android_NDK跨语言原生开发教程.html) 和 [《车载投屏》](../car-projection-dev-course/车载互联投屏开发_AndroidAuto_CarPlay_CarLife_HiCar教程.html) 串成一条高薪稀缺护城河！

## 阶段一：彻底搞懂数字视频与音频（第 1–5 课）
### 第 1 课 `【核心必学】` 容器（`.mp4/.mkv`）≠ 编码（`H.264/HEVC`）
**生活类比**：`.mp4` / `.mkv` / `.flv` 是**快递纸箱**，里面装的 `H.264 / H.265 / AV1` 视频流和 `AAC / Opus` 音频流才是**真正被压缩的货物**！所以同样是 `.mp4`，如果里面装了老设备不认识的编码格式，就会出现“有声音没画面”。
### 第 2 课 `【核心必学】` 未压缩视频有多恐怖？为什么必须编码！
算笔账：`1920×1080`、30fps、每像素 3 字节（RGB）的 1 分钟原始画面 ≈ **`11 GB`！** 所以视频工程全围绕 **空间冗余 + 时间冗余** 压缩展开。
### 第 3 课 `【核心必学】` `YUV420` 采样与人眼欺骗术
人眼对**亮度 `Y`** 极敏感，对**色度 `U/V`** 不敏感，所以 `YUV420p` 用一半色度数据就能几乎无感省下 50% 体积；网页/手机播放兼容性最稳的参数就是 `-pix_fmt yuv420p`。
### 第 4 课 `【核心必学】` `I / P / B` 帧、`GOP` 与首屏秒开
- **`I` 帧（关键帧）**：完整一张图（独立解码，拖动进度条必须落它这！）；
- **`P` 帧**：只存和前面帧的差异；
- **`B` 帧**：双向参考前后帧（压缩最高，但增加编解码延迟——**实时通话与车载投屏通常禁用 B 帧！**）。
### 第 5 课 `【核心必学】` 数字音频基石：采样率、位深、声道与 `PCM`
`48000 Hz`（视频/通话主流）、`44100 Hz`（音乐 CD），`16-bit` 量化；编码压缩用 `AAC`（点播/直播）或 **`Opus`**（低延迟实时通话王者！）。

## 阶段二：FFmpeg 命令行与排错神器（第 6–10 课）
### 第 6 课 `【核心必学】` 三端安装 FFmpeg & 常用命令生成器
Windows `winget install Gyan.FFmpeg` / macOS `brew install ffmpeg` / Ubuntu `sudo apt install ffmpeg`。直接用下方工具生成安全常用命令：
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `ffmpeg_cmd_builder`。
### 第 7 课 `【核心必学】` `ffprobe` 排错：先体检再转码
面对“播不了/音画不同步/手机上传失败”，第一条命令永远用 `ffprobe` 看清 `codec_name`、`pix_fmt`、`r_frame_rate`、`sample_rate` 与 `duration`。
### 第 8 课 `【核心必学】` 码率控制：`CBR` vs `VBR` vs `CRF`
- **点播存档**：首选 **`CRF`（恒定视觉质量）**；
- **直播推流**：常用 **`CBR` / 受限 VBR** 稳住网络带宽不卡顿！
### 第 9 课 `【进阶精通】` 音画同步（`PTS / DTS`）核心原理
`DTS` 是解码顺序，`PTS` 是真正上屏播放时间戳；播放器靠把视频 `PTS` 对齐音频时钟（Audio Master）保证嘴型与声音不脱节！
### 第 10 课 `【核心必学】` 硬件加速直觉（`NVENC` / `VideoToolbox` / `MediaCodec`）
软件编码（`libx264`）画质最稳但吃 CPU；高并发实时或手机端优先走硬件编解码芯片省电降延迟。

<details>
<summary>自测：为什么两个都是 .mp4 后缀的视频，在老浏览器里一个能播一个黑屏只有声音？</summary>
后缀只是容器封装格式。黑屏的那个很可能里面装的是浏览器/硬件不支持的视频编码（如部分 HEVC/AV1 或非 yuv420p 色彩采样），用 ffprobe 一查便知。
</details>

## 阶段三：直播与点播流媒体协议（第 11–15 课）
### 第 11 课 `【核心必学】` 推流 vs 拉流全链路全景
`主播采集 → 编码 → 推流(RTMP/SRT) → 媒体服务器转码切片 → CDN 分发 → 观众拉流(FLV/HLS/WebRTC) → 解码渲染`。
### 第 12 课 `【核心必学】` `RTMP`、`HTTP-FLV` 与 `HLS` 延迟大比拼
- `HLS (.m3u8)`：穿透最强、CDN 便宜，但传统延迟 `5–30 秒`（LL-HLS 可压至 2–3 秒）；
- `HTTP-FLV`：常见国内秀场/带货直播，延迟 `1–3 秒`；
- **`WebRTC` / `SRT`**：亚秒级（`200–600ms`），连麦与弱网传输主力！
### 第 13 课 `【核心必学】` 自适应码率（ABR）：网差自动切流畅
服务端同时切出 `1080p / 720p / 480p` 多档切片，播放器按实时网速无缝切换，不转圈卡死。
### 第 14 课 `【进阶精通】` 用 `nginx` / `SRS` / `MediaMTX` 搭本地实验流媒体服务
只在自己内网验证推拉流，感受真实首帧时间与延迟测量。
### 第 15 课 `【核心必学】` 弱网抗丢包常识（`FEC` / `ARQ` / `JitterBuffer`）
实时通话绝不能像下载文件那样“丢 1 个包就停下来死等重传”！用前向纠错、动态抖动缓冲平衡“流畅 vs 低延迟”。

## 阶段四：WebRTC 实时音视频通信（第 16–20 课）
### 第 16 课 `【核心必学】` WebRTC 三大基石：信令、NAT 穿透、媒体协商
注意：**WebRTC 没有规定信令协议！** 你可以用 WebSocket 自己交换 `SDP`（双方能解什么编码）和 `ICE Candidate`（各自网络地址）。
### 第 17 课 `【核心必学】` `STUN`、`TURN` 与 `ICE`（为什么公司内网视频连不上？）
`STUN` 帮你探测公网出口；遇到严格对称型 NAT 防火墙打不通直连时，**必须有 `TURN` 中继服务器兜底！**（正式产品不配 TURN 总会有 10%–20% 用户连不上！）。
### 第 18 课 `【进阶精通】` 1v1 点对点 vs `MCU` vs `SFU` 多人会议架构
3 人以上会议绝不能全员两两直连（带宽指数爆炸！）；现代主流会议系统（Zoom/腾讯会议等）几乎全部采用 **`SFU`（选择性转发服务器）**，省算力且支持大小流订阅！
### 第 19 课 `【核心必学】` 3A 音频处理：回声消除 `AEC`、降噪 `ANS`、增益 `AGC`
没有 `AEC` 回声消除，对方说话从你音箱出来又被麦克风录回去，瞬间变刺耳啸叫回音地狱！
### 第 20 课 `【进阶精通】` 加密与安全：`DTLS-SRTP`
WebRTC 强制全链路加密传输（信令走 `WSS`，媒体走 `SRTP`），浏览器还强制要求 **`https://`** 或 `localhost` 才能调用摄像头麦克风！

## 阶段五：工程化、许可证与通关实战（第 21–24 课）
### 第 21 课 `【核心必学】` FFmpeg 商用 `LGPL` vs `GPL` 许可红线
启用了 `--enable-gpl`（如 `libx264`）编译进闭源商业软件有传染合规风险；发商业 App 前务必请法务/架构师核对编译参数与专利授权！
### 第 22 课 `【进阶精通】` 移动端接入 FFmpeg / WebRTC 与 JNI 衔接
交叉编译 `arm64-v8a` `.so`、注意 `16 KB` 页对齐与硬解优先降发热。
### 第 23 课 `【求职考证】` 音视频工程师高频面试 5 问
I/P/B 帧作用、DTS/PTS 音画同步策略、HLS vs HTTP-FLV vs WebRTC 延迟对比、STUN/TURN/ICE 流程、SFU vs MCU 优缺点。
### 第 24 课 `【通关实战】` 本地转码切片 + 浏览器 HLS 播放体验闭环
用 `ffmpeg` 把一段自己拍的 30 秒短片压成 `H.264 + yuv420p + +faststart` → 切出 `.m3u8` 点播流 → 对比转码前后体积、画质与 `ffprobe` 参数变化！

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
