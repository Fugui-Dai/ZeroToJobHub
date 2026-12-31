# 物联网安防监控与视频接入实战：RTSP、ONVIF、GB28181、MediaMTX 与 Frigate 本地 AI（15 课 + 3 附录）


> *隐私与合规红线：**仅限接入自有或经明确书面授权的合法摄像机，严禁扫描、破解、窃窥他人监控或将弱口令摄像机暴露公网！** 公共/半公共区域须依法张贴醒目监控提示并妥善设定录像保留期。*

> **课程衔接**：端侧小板摄像头见 [ESP32-CAM 视觉图传与 AI 语音小智](../esp32-cam-ai-voice-xiaozhi-course/ESP32_CAM视觉图传与AI语音智能体_小智类实战精讲教程.html)；音视频底层编解码衔接 [音视频工程基础：FFmpeg 与 WebRTC](../av-ffmpeg-webrtc-course/音视频工程基础_FFmpeg_流媒体与WebRTC教程.html)；全屋联动衔接 [全屋智能 HA·ESPHome·Node-RED](../smarthome-ha-esphome-nodered-course/全屋智能与低代码IoT中枢_HomeAssistant_ESPHome_NodeRED与Matter实战教程.html)。

## 阶段一：从玩具小板到真实安防摄像机（第 1–3 课）

### 第 1 课 `【零基础必修】` ESP32-CAM 和商用 IPC 摄像机到底差在哪？

**大白话定义**：**IPC（IP Camera，网络摄像机）** 是自带图像传感器、独立硬件视频编码芯片（`H.264/H.265`）、夜视补光、防水外壳和标准网络协议栈的监控终端；**NVR（Network Video Recorder，网络硬盘录像机）** 负责集中拉取多路 IPC 视频流、落盘存储、检索回放以及运行本地 AI 分析。

**生活类比**：`ESP32-CAM` 像一台手工拼装的小型实验相机，适合学成像和图传原理；商用 PoE IPC 像工业级值班哨兵——一根网线同时解决供电和传输，白天晚上自动切红外/全彩，耐受户外雨淋高温，持续录像几年不重启。

| 对比项 | `ESP32-CAM`（学习/创客板） | 商用 `PoE IPC` 网络摄像机 |
| :--- | :--- | :--- |
| 视频编码 | 多为 `MJPEG` 软/硬压，带宽大、无音频或弱 | 硬件 **`H.264 / H.265`** 双码流，省带宽硬盘 |
| 供电与布线 | 外接 `5V` 直流，Wi-Fi 易受墙体干扰 | **IEEE 802.3af/at PoE** 单根网线供电 + 数据 |
| 夜间与防护 | 无密封外壳、无红外滤光片（IR-Cut） | 自动 IR-Cut 夜视、宽动态 `WDR`、`IP66/IP67` 防水 |
| 开放协议 | 需自写简易 HTTP/RTSP | 标准局域网 `RTSP` / `ONVIF`（或国标 `GB/T 28181`） |

#### 本地零上云安防监控参考架构

```text
[PoE IPC 摄像机 1..N] (VLAN 30: 禁止直连外网)
         | (RTSP 主/副双码流, 经受控路由/双网卡访问)
         v
[MediaMTX 流媒体网关] --(单路拉流, 零转码扇出)--> [浏览器 WebRTC 预览]
         |                                      --> [Home Assistant 面板]
         +--(主码流 -c copy 无损录像 / 副码流 AI)--> [Frigate 本地 AI NVR]
                                                           |
                                               (MQTT frigate/events)
                                                           v
                                            [Home Assistant 自动化告警/灯光联动]
```

> **主流开发工具 / IDE**：推荐使用 **VS Code（YAML / Docker / Remote-SSH 扩展）** 配合 **FFmpeg / `ffprobe`**、**VLC 播放器**、**MQTTX**、**Wireshark** 与 **Docker Compose** 部署配置；**勿用系统记事本编辑 YAML 与配置文件**（缩进错一个空格服务就启动失败）。

<!-- WIDGET:nvr_storage_stream_calc -->

**典型误区 vs 正确做法**：
- 错误做法：用家用消费级“纯云台封闭玩具机”（无局域网 RTSP/ONVIF）或 SMR 叠瓦机械盘搭建长期 7×24 小时监控系统。
- 正确做法：先在 `nvr_storage_stream_calc` 中核算总码率与监控盘容量（优选 **CMR 垂直磁记录监控专用盘**，如监控级紫盘/酷鹰等），采购前确认支持标准局域网协议。

**检查项**：在计算器里将摄像机改为 `8` 路、`2K/4MP H.265`、`30` 天录像，记录所需总上行带宽（`Mbps`）和建议硬盘容量（`TB`）。

### 第 2 课 主码流 vs 副码流：省下 80% CPU 的行业第一技巧。等 2 个连续主题

#### 1. 主码流 vs 副码流：省下 80% CPU 的行业第一技巧。

绝大多数商用 IPC 同时编码并独立输出两路视频流（部分机型还有第三码流），合理分工是自建 NVR 不卡顿、不发热的前提：

| 码流类型 | 典型分辨率/帧率 | 典型码率口径 | 正确用途 |
| :--- | :---: | :---: | :--- |
| **主码流（Main Stream）** | `1080P` / `2K(4MP)` / `4K` @ `15–25fps` | `2–8 Mbps`（视编码与场景） | **零转码原画落盘录像**、点击放大取证查看细节 |
| **副码流（Sub Stream）** | `640×360` / `704×576` @ `5–10fps` | `0.25–0.8 Mbps` | **Frigate/AI 目标检测**、多画面宫格实时预览 |

**像素运算量对比**（直观算清为什么不能把主码流塞给 AI）：
- 一路 `4K`（`3840 × 2160`）单帧约 **`829 万`像素**；
- 一路 `360P`（`640 × 360`）单帧约 **`23 万`像素**。
- 两者相差约 **`36 倍`**。把 4 路 `4K` 喂给 CPU 软解做检测，处理器瞬间满载降频，而 `640×360 @ 5fps` 对识别“人/车/宠物”已经完全够用，真正触发报警时再去主码流里保存高清录像。

**典型误区 vs 正确做法**：
- 错误做法：在 Frigate 中同时把 `record` 和 `detect` 角色都绑到 `4K` 主码流上。
- 正确做法：坚持行业标准配置——**`主码流 -> record（无损直录）` + `副码流 -> detect（低帧率 AI 检测）`**。

**检查项**：登录一台自有测试 IPC 后台，确认其主码流与副码流各自的分辨率、帧率与码率上限设置。

#### 2. H.264 vs H.265 与 I 帧（关键帧）间隔

视频压缩通过 **I 帧（完整关键帧）** 与 **P/B 帧（只记录相对前一帧的变化量）** 大幅减小体积。

| 维度 | `H.264 (AVC)` | `H.265 (HEVC)` |
| :--- | :--- | :--- |
| 同画质码率/存储 | 基准 | 通常可节省约 **`35%–50%`** 带宽与磁盘 |
| 浏览器原生播放兼容 | **极佳**（Chrome/Safari/WebRTC 通用） | 部分老浏览器/硬件平台兼容性受限 |
| 解码算力要求 | 低 | 更高（建议配合核显 `VAAPI/QSV` 硬解） |

**GOP / I 帧间隔（关键帧间隔）**：
- 若帧率 `20fps`、`I 帧间隔 = 40`，则每 **`2 秒`** 出现一次完整画面。
- 设得过长（如 `10 秒`），打开实时画面或拖动回放时间轴时必须苦等下一个 I 帧到来，表现为黑屏转圈或卡顿；设得过短（如 `0.2 秒`），文件体积急剧膨胀。监控推荐设为帧率的 **`1–2 倍`**（即 **`1–2 秒`一个 I 帧**）。

**码率控制模式**：监控固定机位常用 **`VBR`（可变码率，画面静止时自动降码率省盘）** 配合合理上限，若需严格控制存储周期可设为 **`CBR`（恒定码率）**。

**典型误区 vs 正确做法**：
- 错误做法：为了极限省硬盘，把所有相机设成 `H.265 + I帧间隔10秒`，导致门铃点开永远黑屏等 8 秒。
- 正确做法：录像流可用 `H.265` 配合 `1–2s` 关键帧间隔；若有浏览器免插件直连预览需求，副码流优先选 **`H.264`** 以获最佳兼容性。

**检查项**：将测试摄像机的关键帧间隔调整为与帧率一致的 `1–2 秒`，对比 VLC 拉流首帧出图时间。

### 第 3 课 PoE 供电与独立 IoT 监控网段（VLAN）等 2 个连续主题

#### 1. PoE 供电与独立 IoT 监控网段（VLAN）

商用安防系统的稳定性与安全性一半取决于布线和网络隔离。

- **标准 PoE（`IEEE 802.3af/at`）**：普通枪机/半球通常走 `802.3af`（单口上限 `15.4W`），带大功率云台/补光灯/加热器的球机选 `802.3at`（`30W`）。购买交换机时除了看单口功率，还要核对 **整机总供电预算（PoE Budget）**——例如 8 口满载 8 台 10W 相机至少需 `>=100W` 总预算。
- **警惕非标被动 PoE（Passive 24V/48V）**：强行直插不兼容设备会直接烧毁网口，务必选用标准握手协议交换机。

**VLAN 断外网隔离拓扑**：

```text
[互联网] <-> [主路由 / 防火墙]
                ├── VLAN 10 (办公/家用内网: 192.168.10.0/24) -- 手机/电脑/HA
                └── VLAN 30 (监控隔离网: 192.168.30.0/24) -- IPC1, IPC2, ...
                       [防火墙规则: DROP VLAN30 -> WAN (禁止摄像机直连外网!)]
                       [防火墙规则: DROP VLAN30 -> VLAN10 (禁止反向渗透内网!)]
                       [放行规则:   NVR/MediaMTX -> VLAN30:554/80/8000]
                       [放行规则:   VLAN30 -> 本地 NTP:123 (校时)]
远程访问手机 ---> 经 WireGuard / Tailscale 等加密 VPN 连入内网访问 NVR (绝不开公网 554!)
```

**典型误区 vs 正确做法**：
- 错误做法：把摄像机和 NAS、个人电脑平铺在同一个扁平局域网里且允许摄像机任意连接外部云端服务器。
- 正确做法：划出独立监控 VLAN 阻断相机外网出站，仅保留内网 NVR 拉流与本地 NTP 授时，杜绝固件漏洞引发的内网横向移动风险。

**检查项**：按上述防火墙策略画出自家/实验室测试环境的 3 条核心放行/阻断规则。

#### 2. 修改默认密码与禁止“公网裸露 554 端口”

公网端口扫描器全天候扫描暴露在互联网上的 `554`（RTSP）、`80/8000/37777`（相机管理与私有 SDK 端口），任何保留默认弱口令或存在未修补固件漏洞的摄像机都可能在几分钟内被入侵或变成僵尸网络肉鸡。

**新机上电第 1 分钟必做 5 项安全加固**：
1. 立即禁用出厂默认账号或更换 **16 位以上强随机密码**（建议新建独立最小权限的只读拉流账号给 NVR）。
2. 关闭摄像机后台的 **`UPnP`**（防止其私自要求路由器映射公网端口）及不使用的 `Telnet / SSH / FTP / P2P 云`。
3. 核对家用/企业路由器端口转发与 DMZ 设置，确保 **`554 / 80 / 443 / 8000 / 37777 / 8899`** 均未映射公网。
4. 如确有异地查看需求，统一通过 **加密 VPN（如 WireGuard）** 或经过鉴权与 HTTPS 加密的反向代理接入 NVR，绝不直暴露 IPC。
5. 及时从厂商官网核查并更新存在高危安全公告的官方正式固件。

**典型误区 vs 正确做法**：
- 错误做法：为了手机在外面直接连监控，在路由器里随手把 `554` 端口映射到公网并用 `admin/admin123`。
- 正确做法：只把 **内网 NVR** 经 VPN 安全回连外网，IPC 本身既无公网入口也无外网出站权限。

**检查项**：完成第 1 课工具里第 3 个 Tab「隐私与网络安全自检」全部 6 项核对。

## 阶段二：RTSP、ONVIF 与国标 GB28181（第 4–7 课）

### 第 4 课 `【零基础必修】` RTSP 协议大白话：像点播电视一样的拉流口令

**大白话定义**：`RTSP`（Real Time Streaming Protocol，默认 TCP 端口 `554`）本身不搬运视频像素数据，它只是一套 **遥控信令**（`DESCRIBE` 查格式、`SETUP` 建通道、`PLAY` 开始、`TEARDOWN` 停止）；真正运送压缩视频帧和音频帧的是底层 **`RTP / RTCP`**。

| 传输模式 | 底层机制 | 优缺点与适用场景 |
| :--- | :--- | :--- |
| **UDP 传输** | 视频帧直接走独立 UDP 端口 | 延迟低，但跨交换机/无线/Docker NAT 容易花屏丢包或被防火墙拦截 |
| **TCP 交织（Interleaved）** | 将 RTP 包复用在同一条 TCP `554` 连接内 | **内网/跨网段最稳定，抗丢包不花屏**（推荐默认开启 `-rtsp_transport tcp`） |

```bash
# 使用 ffprobe 快速检测一台内网已授权摄像机的视频/音频编码、分辨率与帧率
# 安全提醒：生产或共享终端中避免明文把密码留入 shell 历史记录，此处仅用占位符演示
ffprobe -rtsp_transport tcp -v error \
  -select_streams v:0 \
  -show_entries stream=codec_name,width,height,r_frame_rate,avg_frame_rate \
  -of default=noprint_wrappers=1 \
  "rtsp://<USER>:<PASS>@192.168.30.50:554/Streaming/Channels/101"
```

**典型报错含义速查**：
- `401 Unauthorized`：账号密码错，或相机认证方式（Digest/Basic）不匹配。
- `404 Not Found`：URI 路径错（各品牌格式不同，如海康常见 `Channels/101` 主码流、`102` 副码流；大华常见 `cam/realmonitor?channel=1&subtype=0/1`）。
- `Connection timed out`：网段/VLAN 防火墙阻断 `554` 端口或相机 IP 填错。

**典型误区 vs 正确做法**：
- 错误做法：拉流花屏、绿屏就不断重启相机，没尝试切换 `TCP` 传输模式。
- 正确做法：所有拉流客户端（FFmpeg / MediaMTX / Frigate）显式指定 `rtsp_transport: tcp` 并先用 `ffprobe` 查看编码参数。

**检查项**：切到顶部工具第 2 个 Tab，对比不同品牌与 MediaMTX 的脱敏 RTSP URI 路径格式。

### 第 5 课 ONVIF 协议：打破海康/大华/宇视品牌墙等 2 个连续主题

#### 1. ONVIF 协议：打破海康/大华/宇视品牌墙

每家监控厂商的私有客户端与 RTSP 路径格式各异，**ONVIF** 是跨品牌互通的开放标准（基于 `SOAP/HTTP` 接口与 `WS-Discovery` 局域网组播发现）。

| ONVIF Profile | 主要规范能力 | 购买/选型核查价值 |
| :--- | :--- | :--- |
| **Profile S** | 基础视频流发现、拉取 RTSP URI、基础音频与 PTZ 云台控制 | 接入自建 NVR/HA/MediaMTX 的 **最低门槛** |
| **Profile T** | `H.265`、成像配置、双向对讲、智能分析事件上报（如人形/越界） | 支持更现代编码与摄像机端边缘事件订阅 |
| **Profile G** | 边缘存储（SD 卡）录像回放与检索 | 需要回拉断网期间相机本地 SD 卡录像时关注 |

**典型误区 vs 正确做法**：
- 错误做法：买回一批低价消费级家用 Wi-Fi 摄像机才发现卖家阉割了 `RTSP` 与 `ONVIF`，被迫装厂家封闭 App 看广告。
- 正确做法：采购详情页必须明确标注 **“支持标准局域网 RTSP + ONVIF”**；部分相机出厂默认关闭 ONVIF 开关，需先登录 Web 后台手动开启并创建独立 ONVIF 账号。

**检查项**：检查你拟采购或现有测试 IPC 的参数表，记录其支持的 ONVIF Profile 与是否默认开启。

#### 2. 用 Python/工具读取 ONVIF 能力与事件订阅

当机房有十几台新相机时，手查各品牌 RTSP 路径效率低且易出错。借助开源工具（如 `ONVIF Device Manager` 或 Python `onvif-zeep` 库），可直接向相机查询真实流地址、云台能力及事件。

```python
# 示例：使用 python onvif-zeep 读取自有授权摄像机的真实主/副码流 URI
# 依赖: pip install onvif-zeep (账号密码通过环境变量传入，绝不硬编码)
import os
from onvif import ONVIFCamera

cam = ONVIFCamera(
    os.environ["CAM_HOST"],
    int(os.environ.get("CAM_ONVIF_PORT", "80")),
    os.environ["CAM_USER"],
    os.environ["CAM_PASS"],
)
media = cam.create_media_service()
for profile in media.GetProfiles():
    stream_uri = media.GetStreamUri({
        "StreamSetup": {"Stream": "RTP-Unicast", "Transport": {"Protocol": "RTSP"}},
        "ProfileToken": profile.token,
    })
    print(f"Profile={profile.Name} | Token={profile.token} | URI={stream_uri.Uri}")
```

**事件订阅价值**：很多商用 IPC 内置芯片算力支持越界/区域入侵/人脸遮挡检测。通过 ONVIF 事件订阅（PullPoint）接收硬件算好的告警事件，可进一步降低 NVR 主机负担。

**典型误区 vs 正确做法**：
- 错误做法：脚本扫描不到相机就直接报废退货，没发现电脑和相机不在同一二层广播域（`WS-Discovery` 组播通常不跨 VLAN/路由）。
- 正确做法：跨 VLAN 时直接用单播 IP 指定 `ONVIF` 端口访问，并确保相机管理页内的 **ONVIF 专用用户**（往往与 Web 登录用户独立）已启用。

**检查项**：列出 ONVIF 发现新摄像机失败时的 2 个首要前提核对项（二层网段/单播 IP、后台 ONVIF 开关与专用账号）。

### 第 6 课 国标 GB/T 28181 全景科普（智慧园区/政务必考）等 2 个连续主题

#### 1. 国标 GB/T 28181 全景科普（智慧园区/政务必考）

在跨多网段、4G 移动执法、连锁门店集中管理、物业园区及政务联网项目中，摄像机位于各类路由器与 NAT 之后，中心平台根本无法用 RTSP 主动穿透私网去“拉”流。**GB/T 28181** 彻底反转了连接方向：

| 对比项 | `RTSP` 主动拉流 | `GB/T 28181` 主动注册推流 |
| :--- | :--- | :--- |
| 连接方向 | 平台/NVR 主动连接摄像机 `554` 端口 | **摄像机通过 `SIP (5060)` 主动向中心平台注册并推流** |
| 媒体封装 | `RTP` 承载裸 ES 流（H.264/H.265） | **`RTP / PS`（Program Stream）封装音视频流** |
| 跨 NAT / 多级联网 | 弱，依赖 VPN 或端口映射 | **强**，原生定义国标级联（上级/下级平台对接） |
| 常见开源/商用平台 | MediaMTX / Frigate / ZoneMinder | ZLMediaKit / WVP-GB28181-pro（按需核查最新维护状态） |

```text
GB/T 28181 核心交互流程:
IPC (20位国标编码) --(1. SIP REGISTER 注册/心跳)--> GB28181 信令平台 (:5060)
中心用户点播       <--(2. SIP INVITE 携带接收 RTP 地址/端口)--
IPC                --(3. RTP/PS 音视频推流)--> 流媒体服务器 (SSRC 关联具体通道)
```

**典型误区 vs 正确做法**：
- 错误做法：在自己家里 4 台同局域网摄像机上硬上复杂度极高的 GB28181 集群。
- 正确做法：家庭/单门店局域网优先 **RTSP + ONVIF + MediaMTX/Frigate**；跨地域分支、4G 移动车载或政务/园区级联项目才引入 **GB/T 28181**。

**检查项**：用一句话清晰区分 RTSP（平台主动去拉）与 GB/T 28181（设备主动注册并推流）的适用边界。

#### 2. 音频编码兼容：PCM / G.711 vs AAC 与浏览器无声

监控实战中极高频出现“画面流畅但网页/WebRTC 预览死活没声音”。根本原因往往是相机音频编码与浏览器不支持格式错配：

| 音频编码 | 常见来源 | 浏览器 WebRTC / HLS 兼容情况 |
| :--- | :--- | :--- |
| **`PCMU / PCMA`（G.711）** | 绝大多数传统 IPC 默认输出 | WebRTC 可直接支持，**但标准 MP4 录像与部分 HLS 播放器易报错或无声** |
| **`AAC`** | 现代 IPC 可选 / FFmpeg 转码 | **MP4 录像与 HLS 浏览器通用兼容最佳** |
| **`Opus`** | WebRTC 标准首选 | **浏览器 WebRTC 实时预览与双向对讲兼容最佳** |

**最小 CPU 成本转码技巧**（只转音频，视频 **`-c:v copy`** 零重编码）：

```bash
# 视频流原样拷贝（几乎不占 CPU），仅将 G.711 音频轻转为 AAC 供兼容播放/存 MP4
ffmpeg -rtsp_transport tcp -i "rtsp://<USER>:<PASS>@192.168.30.50:554/Streaming/Channels/101" \
  -c:v copy -c:a aac -b:a 64k -f rtsp rtsp://127.0.0.1:8554/front_door_aac
```

**典型误区 vs 正确做法**：
- 错误做法：没加 `-c:v copy`，为了修一个没声音的小问题导致 FFmpeg 顺带把 `4K` 视频也软重编码一遍，CPU 直接拉满。
- 正确做法：先检查相机后台是否本身就能直接切到 `AAC` 输出；不能切换时再用 `-c:v copy -c:a aac`（或 `libopus`）只处理音频轨道。

**检查项**：用 `ffprobe -show_entries stream=codec_type,codec_name` 检查一台自有相机的音视频编码组合。

### 第 7 课 `【进阶精通】` 抓拍取证与水印时间校验（NTP 同步）

当摄像机被关进断外网的 `VLAN 30` 后，它无法访问公网 `pool.ntp.org` 校时。几个月后内部石英时钟漂移，可能导致 4 个门口相机时间各差数分钟——回放查证时人物出入顺序完全混乱，事件截图时间与系统日志对不上。

**解决方案：在局域网路由/NVR 宿主机部署本地 NTP 服务（如 `chrony`），防火墙放行 `VLAN 30 -> NTP:123/UDP`**：

```text
监控相机 (VLAN 30) --(UDP 123)--> 本地 NTP 服务器 (如 192.168.30.1, 统一 UTC 或明确时区)
                                  └── 同步自上游权威时间源 (保证 NVR、Frigate、HA、IPC 四端毫秒级对齐)
```

- **OSD 水印建议**：统一关闭夸张花哨文字，仅保留简洁清晰的 **通道名称 + 年-月-日 时:分:秒（24h 制）**，并避开画面主要通道与人脸位置。
- **时区一致性**：服务器底层/数据库/录像文件名建议一律使用 **`UTC` 时间戳**，界面展示层再转为本地时区（`UTC+8`）。

**典型误区 vs 正确做法**：
- 错误做法：把相机断外网后任由其内部时间停在 `1970-01-01` 或 `2000-01-01`，导致按日期检索录像完全失灵。
- 正确做法：上线前检查每台 IPC 的 `NTP` 地址均指向内网校时源且保存时差 `<1 秒`。

**检查项**：登录路由器或 Linux 主机确认是否已开启面向监控网段的本地 NTP 授时服务。

## 阶段三：MediaMTX 低延迟流媒体网关（第 8–10 课）

### 第 8 课 为什么要用 MediaMTX 给每台相机做“中转站”？等 2 个连续主题

#### 1. 为什么要用 MediaMTX 给每台相机做“中转站”？

低成本或老款 IPC 内部芯片算力有限，通常只能稳定承载 **`2–3` 个并发拉流连接**。如果手机、平板、Home Assistant、Frigate、录像脚本同时直连相机，轻则丢帧花屏，重则相机看门狗反复重启。

**MediaMTX**（原名 `rtsp-simple-server`，单二进制 Go 程序，内存占用低、支持 Docker 部署）充当零损耗流媒体扇出网关：

```text
                        ┌──> Frigate (本地 AI 检测与事件录像)
1 台 IPC ──(仅1路TCP)──> MediaMTX ──> Home Assistant (面板预览)
                        ├──> 浏览器 WebRTC (亚秒级实时看门口)
                        └──> 按需手机 VLC / 备用录像节点
```

**典型误区 vs 正确做法**：
- 错误做法：有 5 个前端/插件就填 5 次原始 IPC 的 RTSP 地址直连，还顺便把摄像机账号密码散落在 5 个配置文件里。
- 正确做法：**相机只对 MediaMTX 吐 1 路流**，所有下游客户端统一从 MediaMTX 拉取内网转发流，既保护相机寿命又集中收口密码与访问控制。

**检查项**：画出自己监控系统中“上游 IPC → MediaMTX → 下游客户端”的流扇出数量对比图。

#### 2. MediaMTX `mediamtx.yml` 最小可用实战配置

通过 Docker Compose + `mediamtx.yml` 即可快速拉起低延迟网关（建议敏感口令走环境变量引用，绝不硬编码入 Git 仓库）：

```yaml
# mediamtx.yml (核心节选 · 参数随版本微调，以官方最新文档为准)
logLevel: info
rtspAddress: :8554
webrtcAddress: :8889

# 可选认证配置（内网也建议配置最小权限账号，禁止无鉴权裸露）
authInternalUsers:
  - user: <VIEWER_USER>
    pass: <VIEWER_PASS>
    permissions:
      - action: read
        path: ~^.*$

paths:
  front_door_main:
    source: rtsp://<USER>:<PASS>@192.168.30.50:554/Streaming/Channels/101
    rtspTransport: tcp
    sourceOnDemand: no     # 持续录像路保持常拉

  front_door_sub:
    source: rtsp://<USER>:<PASS>@192.168.30.50:554/Streaming/Channels/102
    rtspTransport: tcp
    sourceOnDemand: yes    # 仅有人看时才拉流，无客户端自动断开省带宽
```

**关键参数说明**：
- `sourceOnDemand: yes`：适合仅偶尔人工点开的低频路数或云台特写流，平时零上游连接、零带宽消耗。
- `rtspTransport: tcp`：显式锁定 TCP 交织传输防止丢包花屏。

**典型误区 vs 正确做法**：
- 错误做法：把真实摄像机密码写死在公开 GitHub / 笔记仓库的 `mediamtx.yml` 里，且使用默认 `network_mode: bridge` 却未正确映射 WebRTC ICE 端口。
- 正确做法：使用 `.env` / 容器 Secrets 注入敏感凭据（提交仓库仅保留 `<USER>` / `<PASS>` 占位符），并为 MediaMTX 限制只监听内网或受控 VPN 网卡。

**检查项**：标出上方配置中哪些字段必须通过环境变量或受控密钥管理注入。

### 第 9 课 延迟大横评：HLS vs RTMP vs MJPEG vs WebRTC等 2 个连续主题

#### 1. 延迟大横评：HLS vs RTMP vs MJPEG vs WebRTC

实时看门口快递、门铃语音对讲和回放昨天录像对延迟的容忍度完全不同，选错协议会让交互体验大打折扣：

| 协议 | 典型端到端延迟 | 音视频/带宽特点 | 最适场景 |
| :--- | :---: | :--- | :--- |
| **`WebRTC`** | **`0.2–0.8 s`** | 极低延迟、支持双向音频、现代浏览器原生播放 | **门口实时预览、门铃对讲、云台实时操控** |
| **`RTSP`** | `0.5–2 s` | 监控领域标准拉流，浏览器不能原生直接播 | NVR、Frigate、VLC、后端流网关对接 |
| **`MJPEG`** | 低 | 帧间无压缩、**带宽极高**、通常无音频 | `ESP32-CAM` 等低算力演示场景 |
| **`HLS`（`.m3u8`）** | `4–15 s`（LL-HLS 可压低） | HTTP 分片穿透力强、CDN 与历史回放兼容性极佳 | **历史录像回放、弱网多端兼容播** |

**典型误区 vs 正确做法**：
- 错误做法：用普通 `HLS` 接智能门铃，快递员都走出楼道了画面才显示他刚按门铃。
- 正确做法：实时画面走 **MediaMTX WebRTC**，事件录像与回放切片走 **MP4 / HLS**。

**检查项**：为「门铃实时通话」「手机 4G 查看昨天凌晨录像」「Frigate 后台 AI 识别」各选一种最匹配协议。

#### 2. 浏览器播放 WebRTC 配置要点：ICE/STUN 与跨网穿透

WebRTC 建立视频通道依赖 **ICE 候选地址（IP + UDP/TCP 端口）** 协商。当 MediaMTX 跑在 Docker 默认 `bridge` 网络内时，它可能只向浏览器汇报容器内网地址 `172.17.0.x`——结果控制信令通了，画面永远黑屏转圈。

```yaml
# 解决 Docker NAT / VPN 访问黑屏的关键配置（以官方最新字段名为准）
webrtcAdditionalHosts:
  - 192.168.10.20      # 客户端在局域网内能直连的宿主机 IP
  - 10.8.0.1           # 若通过 WireGuard VPN 访问，补充 VPN 网关/宿主机 IP
webrtcLocalUDPAddress: :8189
webrtcLocalTCPAddress: :8189   # UDP 被防火墙拦截时自动回退 TCP 8189 兜底
```

**典型误区 vs 正确做法**：
- 错误做法：只转发了 HTTP 信令端口 `8889`，却忘记放行媒体端口 `8189`（UDP/TCP），导致 WebRTC 信令 `200 OK` 但画面卡死在 `ICE connecting`。
- 正确做法：防火墙与 Docker 端口映射成对放行 **`8889`（信令）+ `8189`（媒体 UDP/TCP）**，并显式声明客户端真实可达的 `webrtcAdditionalHosts`。

**检查项**：在排查 WebRTC 黑屏时，优先核对浏览器开发者工具 `chrome://webrtc-internals` 中的 ICE 候选 IP 是否为可达地址。

### 第 10 课 `【进阶精通】` 录像切片与 FFmpeg 零损耗转存 MP4

在不需要完整 Frigate 的轻量化项目中，一行 `FFmpeg` 无损切片脚本即可实现极低 CPU 占用的可靠录像机：

```bash
# 按每 10 分钟（600s）无损切片为独立 MP4（-c copy 不重编码，CPU 极低）
# 注意：使用 -movflags +frag_keyframe+empty_moov 降低意外断电导致整段文件损坏的风险
ffmpeg -hide_banner -loglevel warning -rtsp_transport tcp \
  -i "rtsp://127.0.0.1:8554/front_door_main" \
  -c copy -map 0:v:0 -map 0:a? \
  -f segment -segment_time 600 -segment_atclocktime 1 -reset_timestamps 1 \
  -segment_format_options movflags=+frag_keyframe+empty_moov \
  -strftime 1 "/data/nvr/front_door/%Y%m%d_%H%M%S.mp4"
```

配套的磁盘滚动清理命令（定时任务 `cron` 每小时执行，保留最近 `14` 天录像）：

```bash
find /data/nvr/front_door -type f -name "*.mp4" -mtime +14 -delete
```

**典型误区 vs 正确做法**：
- 错误做法：漏写 `-c copy` 导致后台默默用 CPU 软编码 `H.264`；或者录成一个持续增长的超大单文件，一旦断电整个月录像全部损坏无法打开。
- 正确做法：按 `5–15 分钟` 切片 + **`-c copy`** + 分片 MOOV 抗断电选项 + 自动过期清理策略。

**检查项**：检查上述命令中若某路相机没有音频流时 `-map 0:a?` 结尾问号的作用（可选映射，无音频时不报错退出）。

## 阶段四：Frigate 本地 AI 识别与 HA 联动（第 11–13 课）

### 第 11 课 为什么传统“移动侦测”全是误报？Frigate 本地 AI 来救场等 2 个连续主题

#### 1. 为什么传统“移动侦测”全是误报？Frigate 本地 AI 来救场

传统摄像机自带的像素变化侦测（Motion Detection）只看前后帧像素亮暗差——**树叶摇晃、飞蛾绕灯、阳光云影、汽车车灯扫过墙面** 都会触发海量误报，最终让人直接关掉通知导致真出事也漏看。

**Frigate** 是一款开源、**100% 本地运行（视频画面绝不出户上云）** 的 AI NVR，采用两级流水线极大压低误报与算力开销：

```text
[副码流 360P @ 5fps] -> 第1级: 极轻像素变化检测 (CPU <1%)
                                |-- 无变化 -> 直接跳过
                                +-- 检测到变化框 -> 第2级: 裁切变化区喂给本地目标检测模型
                                                      -> 只输出可信类别: person / car / dog / cat / package
                                                      -> 命中感兴趣 Zone -> 保留主码流高清事件录像 + 推 MQTT!
```

**典型误区 vs 正确做法**：
- 错误做法：为了所谓的“AI 告警”，把家里门口视频持续上传到不明免费云端分析平台，带来严重的隐私泄露风险。
- 正确做法：全部识别、抓拍与事件存储在本地内网 NVR/小主机完成，仅通过受控加密通道推送低分辨率脱敏告警缩略图。

**检查项**：列举自家/门店门口最易引发传统移动侦测误报的 3 个干扰源（如阴影变化、夜间飞虫、远端道路车流）。

#### 2. Frigate 硬件加速与检测器选型（Intel 核显 / Coral / OpenVINO）

Frigate 性能消耗分为两部分：**① 视频解码（Decode）** 与 **② 目标推理（Detect）**，二者分别走硬件加速就能以极低功耗稳定运行多路监控。

| 硬件方案 | 解码 + 检测组合 | 典型表现（依分辨率与帧率实测为准） | 选型建议 |
| :--- | :--- | :--- | :--- |
| 纯 CPU 软解软跑 | 无硬解 + CPU | 少量副码流勉强可用，易发热 | 仅适合临时 1–2 路验证测试 |
| **Intel 低功耗核显（如 N100 / 12代+）** | `VAAPI/QSV` 硬解 + **`OpenVINO`** 检测 | 整机低功耗即可流畅承载多路副码流检测 | **个人/家庭/小店高性价比首选** |
| **Google Coral Edge TPU** | 核显硬解 + TPU 推理 | 推理延迟低（常 `<15ms`），功耗极低 | 多路高并发老主机升级（注意 USB/M.2 接口兼容） |
| 独立显卡（NVIDIA GPU） | `NVDEC` + `TensorRT/ONNX` | 算力充沛 | 大路数、多模型或已有独显服务器 |

**Frigate 最小双码流配置框架示例（字段随主版本变更，以官方最新文档为准）**：

```yaml
mqtt:
  host: 192.168.10.10
  user: <MQTT_USER>
  password: <MQTT_PASS>

detectors:
  ov:
    type: openvino
    device: GPU

ffmpeg:
  hwaccel_args: preset-vaapi

cameras:
  front_door:
    ffmpeg:
      inputs:
        - path: rtsp://127.0.0.1:8554/front_door_sub
          roles: [detect]   # 副码流专供 AI 检测
        - path: rtsp://127.0.0.1:8554/front_door_main
          roles: [record]   # 主码流原画直录
    detect:
      width: 640
      height: 360
      fps: 5
```

**检查项**：确认配置文件中 `detect` 与 `record` 分别绑定的码流角色无混淆，且 `hwaccel_args` 已对应宿主机硬件平台。

### 第 12 课 划定兴趣区域（Zone）与屏蔽罩（Mask）等 2 个连续主题

#### 1. 划定兴趣区域（Zone）与屏蔽罩（Mask）

把相机对着家门口时，画面边缘常包含公共人行道、摇晃树枝与时间戳 OSD 水印。合理配合 `motion mask`、`object mask` 与 `zone` 可把有效告警精准度再提一个台阶。

| 工具 | 作用机制 | 正确使用场景 |
| :--- | :--- | :--- |
| **`motion mask`** | 屏蔽像素变化触发（不因该区域变化唤醒 AI），但若别处唤醒仍可识别经过物体 | **时间戳水印、持续摇晃的树梢/旗帜、反光路面** |
| **`object mask`** | 忽略底部中心落入此区域的目标对象 | 仅用来排除极少数被 **长期误判为人的静态杂物**（如花架/雕像） |
| **`zone`（兴趣区）** | 定义业务关注多边形（仅检查目标框底部中心点是否进入区域） | **划定“自家门垫/院内/车位”**，仅进入 Zone 才触发推送 |

**典型误区 vs 正确做法**：
- 错误做法：用 `motion mask` 把整个门口马路和通道全涂黑，导致真有人走过时既没唤醒也不触发检测。
- 正确做法：**用 `motion mask` 遮干扰源、用 `zone` 限定告警边界**；切勿乱涂核心通道。

**检查项**：区分 `motion mask` 与 `zone` 在“人路过马路但未踏入我家门廊”场景下的不同行为。

#### 2. Frigate → MQTT → Home Assistant 秒级联动

Frigate 完成识别后会实时向 MQTT 主题 **`frigate/events`** 发布 JSON 载荷（含 `before`/`after`、`label`、`entered_zones`、`top_score` 与事件 `id`）。Home Assistant 通过订阅该事件即可触发本地灯光、语音播报与带图通知。

```yaml
# Home Assistant 自动化示例：夜间门廊区域检测到人 -> 亮灯 + 防轰炸冷却通知
alias: 夜间门廊有人自动亮灯并告警
mode: single
trigger:
  - platform: mqtt
    topic: frigate/events
condition:
  - condition: time
    after: "23:00:00"
    before: "06:00:00"
  - condition: template
    value_template: >
      {{ trigger.payload_json['after']['label'] == 'person'
         and 'front_porch' in trigger.payload_json['after']['entered_zones']
         and trigger.payload_json['type'] == 'new' }}
action:
  - service: light.turn_on
    target:
      entity_id: light.front_porch_light
  - service: notify.mobile_app_phone
    data:
      title: "夜间门廊告警"
      message: "检测到人员进入门廊区域"
  - delay: "00:02:00"  # 冷却防轰炸窗口：2分钟内不重复狂弹
```

**典型误区 vs 正确做法**：
- 错误做法：不筛选 `type == 'new'` 且不设冷却延迟，导致快递员在门口系鞋带的 30 秒内连发 `10` 条 `update` 推送轰炸手机。
- 正确做法：严格过滤目标类别、区域、首次事件（或置信度门槛）并加上 `mode: single` + 冷却延时。

**检查项**：核对自动化条件中是否同时包含“时段限制 + 目标类型 + `entered_zones` + 冷却防刷屏”。

### 第 13 课 `【进阶精通】` 录像保留策略精细化（省下 80% 硬盘钱）

传统录像机将 30 天内 95% 毫无变化的空墙面全部按高码率存盘，既费硬盘又拉长磁头寿命消耗。Frigate 支持按 **“连续基础录像 + 事件高清留存”** 分层治理：

```yaml
record:
  enabled: true
  retain:
    days: 3           # 无事件空白画面仅留 3 天（或按需求设 7 天），满足近期回溯
    mode: motion      # 仅保留有像素变化的片段（all 则全时段连续保留）
  events:
    pre_capture: 5    # 事件触发前提前 5 秒留档，看清来龙去脉
    post_capture: 10  # 事件结束后延后 10 秒留档
    retain:
      default: 30     # 检测到人/车的事件录像高清保留 30 天
      mode: active_objects
```

**硬盘选型提醒（CMR vs SMR）**：7×24h 持续写入监控流必须选用 **CMR（常规磁记录）监控盘**；切忌购买廉价 **SMR（叠瓦盘）**——叠瓦盘连续覆写循环录像时会出现严重写入放大、掉速丢帧甚至整个阵列掉盘。

**典型误区 vs 正确做法**：
- 错误做法：全部录像无差别全留 `90` 天导致磁盘很快爆满覆盖关键期数据，或拿笔记本拆机 SMR 盘当 NVR 主盘。
- 正确做法：按“基础短期 + 关键事件长期”分层配置保留天数，并通过计算器核算磁盘余量（建议至少保留 `15%–20%` 空闲空间防止系统异常）。

**检查项**：回到第 1 课计算器，对比“100% 连续 30 天”与“30% 事件活跃度 30 天”的硬盘容量差距。

## 阶段五：合规隐私、运维监控与毕业交付（第 14–15 课）

### 第 14 课 监控合规与隐私保护边界（不可触碰）等 2 个连续主题

#### 1. 监控合规与隐私保护边界（不可触碰）

监控系统建设涉及法律与个人隐私保护红线，任何技术方案均须严守以下底线：
- **严禁安装区域**：绝对禁止在洗手间、更衣室、宿舍、他人卧室等私密空间安装任何拍摄或录音设备。
- **拍摄视野克制**：面向家门口、店铺或公共通道的摄像机应主动避开邻居正门、窗户与室内空间；如镜头边缘不可避免涉及他人门户，应在 **摄像机端硬件/固件层配置 `Privacy Mask`（永久黑色隐私遮挡块）**。
- **告知与最小留存**：公共或半公共经营场所依法在醒目位置张贴“区域内有视频监控”提示标识，控制录像查看权限并按规定期限自动覆盖销毁，**禁止向无关第三方传播清晰他人肖像与视频**。

**典型误区 vs 正确做法**：
- 错误做法：在门外装可 360 度偷拍楼道邻居客厅的球机，或把抓拍到的陌生路人人脸截图发进公开社交群吐槽。
- 正确做法：固定镜头朝向、开启物理/软件隐私遮挡区并关闭非必要的环境录音采集。

**检查项**：逐路检查每台摄像机实时画面，确认边界不包含邻居家室内或私密活动区。

#### 2. NVR 健康巡检：最怕出事那天发现早停录 2 周。

监控系统最严重的失效模式不是“报了错”，而是 **“静默停录”**——相机掉线、硬盘坏道、磁盘写满、Docker 崩溃无人知晓，直到真正需要调取回放那天对着空白时间轴束手无策。

**上线第一天必须开启的 4 项自我健康监控**：

| 监控指标 | 采集方式 | 告警触发阈值参考 |
| :--- | :--- | :--- |
| **相机断流检测** | Frigate MQTT `camera_fps` / API 状态 | 任意路连续 **`2 分钟` FPS = 0** 立即推送手机 |
| **磁盘健康（SMART）** | `smartctl` / Scrutiny 定期检测 | 出现重映射扇区（`Reallocated_Sector_Ct > 0`）或盘温超限预警 |
| **存储剩余空间** | `df -h` / Node Exporter / HA 系统监控 | 可用空间 `<15%` 告警，防止清理脚本失效写爆根分区 |
| **录像最新时间戳** | 定期检查录像目录最新 `.mp4` `mtime` | 超过 `15 分钟` 未产生新分片立即告警 |

**典型误区 vs 正确做法**：
- 错误做法：装完 NVR 觉得画面能看就再也没点开检查过录像回放与磁盘 SMART。
- 正确做法：每季度人工随机抽查 **1 次真实历史回放片段**（验证画面可读、音频正常、时间准确）+ 全天候自动化断流告警。

**检查项**：为自己的 NVR 写出断流告警的 3 个必要要素（监测对象、持续时长门限、触达通知渠道）。

### 第 15 课 `【精通实战】` 毕业实战：4 路本地 AI 安防与全屋联动部署蓝图

以下施工与验收蓝图整合了全部 5 个阶段的关键配置与安全红线，可直接作为家庭、门店或小型仓库落地文档：

```markdown
# 4 路本地 AI 安防与全屋联动部署蓝图

1. 硬件与供电底座：
   - 4 台标准 PoE (802.3af) IPC：支持局域网 RTSP + ONVIF + 主/副双码流 + 本地 NTP + 隐私遮挡
   - PoE 交换机（整机预算 >= 60W~100W）+ NVR 小主机（如 Intel N100 + CMR 监控专用盘）
   - UPS 不间断电源（可选）：防范停电/拉闸瞬间失录与损坏文件系统

2. 网络与安全隔离：
   - VLAN 30 监控网：禁直连外网、禁访问 VLAN 10 主内网、仅允许内网 NTP:123 与 NVR 拉流
   - 所有 IPC 改强密码、关 UPnP/Telnet/P2P 云、路由器确认无 554/80/8000 公网映射
   - 远程访问统一经 WireGuard / Tailscale 等加密 VPN 连入

3. 流媒体与本地 AI 管线：
   - MediaMTX：每台 IPC 单路 TCP 拉流扇出（低频路设 sourceOnDemand: yes），配置 webrtcAdditionalHosts
   - Frigate：副码流 360P@5fps -> VAAPI 硬解 + OpenVINO 检测；主码流 -> 无损 record
   - 按现场画 motion mask（遮树叶/水印）与 zone（门垫/通道）；保留基础 3-7 天 + 事件 30 天

4. 联动、合规与运维巡检：
   - MQTT frigate/events -> Home Assistant（过滤 type=new + zone + 2分钟冷却防轰炸）
   - 公共/半公共区张贴监控提示标识，配置邻居方向隐私遮挡，定期自动销毁过期数据
   - 开启 camera_fps=0 断流告警、磁盘 SMART 监控、剩余空间告警与季度回放抽检
```

**典型误区 vs 正确做法**：
- 错误做法：上线交付包里保留着真实内网密码、公网测试端口映射与未测试过的盲配 YAML。
- 正确做法：配置与文档全部使用 `<USER>` / `<PASS>` 占位符脱敏管理，每台相机验收完毕签署核查表。

**检查项**：对照附录 B 与附录 C，完成部署前最后一轮硬件选型、网络安全与隐私边界核验。

#### Lv1｜零基础最小版（10 分钟跑通）

做什么：用 Python 3.12+ 做 4 路 NVR 上线前预检，校验相机都在私有监控网、IP/ID 不重复，并按主码流码率与保留天数核算磁盘是否够用。

1. 建文件并确认版本：
```powershell
mkdir nvr-preflight-lab
cd nvr-preflight-lab
python --version
```

2. 保存 `nvr_preflight.py`：
```python
from ipaddress import ip_address


CAMERAS = [
    {"id": "gate", "ip": "192.168.30.11"},
    {"id": "yard", "ip": "192.168.30.12"},
    {"id": "door", "ip": "192.168.30.13"},
    {"id": "warehouse", "ip": "192.168.30.14"},
]


def validate_cameras(cameras: list[dict]) -> None:
    seen_ip = set()
    for cam in cameras:
        ip = ip_address(cam["ip"])
        # 摄像机只能落在私有监控网段，禁止公网地址直连
        if not ip.is_private:
            raise ValueError(f"public camera ip: {cam['ip']}")
        # 同一 IP 不能出现两次，否则 Frigate 通道会互相覆盖
        if cam["ip"] in seen_ip:
            raise ValueError(f"duplicate camera ip: {cam['ip']}")
        seen_ip.add(cam["ip"])


def storage_budget(bitrate_mbps: float, days: int, disk_tb: float,
                   overhead: float = 1.15) -> tuple[float, float]:
    # 每天容量 = 总码率 / 8 × 86400 秒，再换算成 GiB
    raw_gb = bitrate_mbps * 86400.0 * days / 8.0 / 1024.0
    required_gb = raw_gb * overhead
    return required_gb, disk_tb * 1024.0 - required_gb


validate_cameras(CAMERAS)
required, free = storage_budget(bitrate_mbps=8.0, days=7, disk_tb=2.0)
ok = len(CAMERAS) == 4 and free > 0
print(f"cameras={len(CAMERAS)} required={required:.2f}GB "
      f"free={free:.2f}GB {'PASS' if ok else 'FAIL'}")
```

3. 运行：
```powershell
python nvr_preflight.py
```

预期输出：`cameras=4 required=679.22GB free=1368.78GB PASS`。4 路主码流合计 8Mbps，保留 7 天含 15% 余量约需 679GB，2TB 监控盘仍余 1.3TB。

故意改错：把第三台相机 IP 改成 `192.168.30.11`，运行抛出 `ValueError: duplicate camera ip: 192.168.30.11`。原因是两路相机地址冲突，原因是预检没有提前发现重复项就会在拉流时互相覆盖；修法是给每台相机分配唯一静态地址并在 DHCP 中做绑定。

#### Lv2｜进阶升级（正规大厂分层结构）

```text
local-ai-nvr/
├── compose/       # MediaMTX、Frigate、Mosquitto 编排
├── cameras/       # 每机 RTSP/ONVIF 与主副码流模板
├── frigate/       # detect、record、motion mask 与 zone
├── mqtt/          # ACL、账号与事件桥接
├── storage/       # 监控盘挂载、保留策略与备份
├── network/       # 监控 VLAN、NTP、VPN 与防火墙
└── docs/          # 隐私标识、验收表与排障手册
```

职责边界：相机只接入监控 VLAN，MediaMTX 负责拉流扇出，Frigate 负责解码/检测/录像，Home Assistant 只消费 MQTT 事件；任何组件都不能把 `554` 或管理端口直接映射到公网。

关键增量：存储清理先按保留期过期，再按配额删除最老的普通录像；事件片段保留更久，且不会被普通录像清理误删。

```python
from dataclasses import dataclass


@dataclass
class Clip:
    name: str
    size_gb: float
    age_days: int
    is_event: bool


def retention_plan(clips: list[Clip], quota_gb: float,
                   base_days: int = 7, event_days: int = 30) -> tuple[list[str], list[str]]:
    kept: list[Clip] = []
    deleted: list[str] = []
    # 普通录像按7天过期，事件片段延长到30天
    for clip in clips:
        limit = event_days if clip.is_event else base_days
        if clip.age_days > limit:
            deleted.append(clip.name)
        else:
            kept.append(clip)
    # 超配额时先删除最老的普通录像，最后才动事件片段
    kept.sort(key=lambda item: (item.is_event, -item.age_days))
    while sum(item.size_gb for item in kept) > quota_gb:
        deleted.append(kept.pop(0).name)
    return sorted(item.name for item in kept), sorted(deleted)


clips = [
    Clip("old-normal", 4.0, 9, False),
    Clip("new-normal", 4.0, 2, False),
    Clip("event-clip", 2.0, 12, True),
]
keep, drop = retention_plan(clips, quota_gb=5.0)
print(f"keep={keep} drop={drop}")
```

预期输出：`keep=['event-clip'] drop=['new-normal', 'old-normal']`。配额 5GB 下事件片段 2GB 被保留，普通片段按最老优先清理；把事件标记关掉会提前删掉事件录像，修法是保留 `is_event` 优先级并在删除前写审计日志。

#### Lv3｜准上线加固（Production Readiness Gate）

- 网络隔离：相机放独立监控 VLAN，禁止访问主内网与互联网，只允许 NVR 拉流和受控 NTP；关闭 UPnP、P2P、Telnet 与默认口令，路由器确认无 `554/80/8000` 公网映射，远程访问只走 VPN。
- 身份与密钥：每台 IPC 与 MQTT 账号独立强密码，Frigate/MediaMTX/HA 密钥放环境模板或密钥管理，仓库只提交 `<USER>` 占位的 `.env.example`，日志禁止打印 RTSP URL 中的密码。
- 隐私与合规：公共/半公共区域张贴监控提示，镜头按邻居方向设置隐私遮挡，事件片段按最短必要期限保留并定期销毁；导出视频加水印与访问审计，不把视频流接入未授权第三方云。
- 存储与可靠性：监控盘用 CMR 盘并监控 SMART/温度/剩余空间，UPS 防突然断电，录像配额与事件保留策略定期演练；MediaMTX 断流、Frigate 检测进程退出和相机离线都要能告警并自动重连。
- 媒体与 AI 管线：RTSP 拉流用 TCP，主码流录像、副码流检测，硬解与推理进程设资源上限；时间统一 NTP，检测区/motion mask 写在配置里并版本化，事件通过 MQTT 过滤和冷却防通知风暴。
- 发布与运维：配置、模型和容器镜像版本可回滚，升级前导出快照并抽查 24 小时回放；提供 `/healthz` 或等价健康检查，保留故障排查手册与季度回放抽检记录。

可测验收：① 4 路 1080p 主码流连续录像 24 小时无丢段，磁盘写入与保留清理符合配额；② 断开 1 台相机后 30 秒内产生离线告警，恢复后自动重新拉流且不重复录像。
简历写法：部署 4 路本地 AI 安防与全屋联动，MediaMTX + Frigate 连续运行 24 小时无丢段，断流 30 秒内告警并实现 7 天普通录像与 30 天事件片段分层保留。

## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A：常见协议与端口速查

| 协议 | 默认端口 | 用途与暴露边界 |
| :--- | :---: | :--- |
| `RTSP` | `554` | 摄像机拉流信令（**严禁公网暴露**） |
| `ONVIF` | `80 / 8000 / 8899`（按机型） | 标准设备发现、事件订阅与云台控制 |
| `GB/T 28181 SIP` | `5060` | 国标视频注册信令 |
| `MediaMTX RTSP` | `8554` | 内部扇出转发流端口 |
| `MediaMTX WebRTC` | `8889`（信令）/ `8189`（ICE UDP/TCP） | 浏览器亚秒级低延迟实时预览 |

#### 附录 B：采购 IPC 摄像机 5 项核查清单
1. 是否明确支持 **局域网 RTSP + ONVIF**（非纯封闭云相机）？
2. 是否具备 **独立主/副双码流** 与可调 `I 帧` 间隔？
3. 是否支持 **标准 PoE（`802.3af`）**、本地 `NTP` 授时与硬件隐私遮挡？
4. 室外机型防护等级是否 **`>= IP66 / IP67`**？
5. 是否支持关闭厂家云并仅在断外网的局域网长期稳定工作？

#### 附录 C：排障三板斧
1. **拉流失败**：先 `ping` 连通性 → 用 `ffprobe -rtsp_transport tcp` 判断报错是 `401`（认证）、`404`（路径）还是超时（VLAN/防火墙）。
2. **CPU 飙高满载**：检查是否误把主码流塞给 AI `detect`，或 FFmpeg 漏加 `-c:v copy` 触发了视频软重编码。
3. **误报或黑屏**：误报先画 `motion mask` 遮晃动源再限定 `zone`；WebRTC 黑屏优先查 `webrtcAdditionalHosts` 与 `8189` 端口映射。

#### R3 定向补强 · iot-nvr-rtsp-onvif-frigate-course

##### 反适用边界：什么时候不要用
不要把摄像头默认映射到公网，RTSP/ONVIF 旧设备常无多因素认证且固件更新少；改用 VPN/受控反代与分段网络，默认密码必须改、厂商账号不共用。NVR 录制不是隐私授权：走廊拍到邻居/员工、声音采集、云端人脸识别需先评估必要性与告知；AI 检测框可能误报，不能用“识别到陌生人”自动开锁。全量 4K 长留存会挤爆存储并增加泄露面，改用运动片段、合理保留和人审。Frigate/ONVIF 事件与硬件解码版本依赖强，不能用未知 Docker 脚本开 host 网络和所有挂载。

##### 最小实践闭环：自有三台设备的本地录像
用自己网络、模拟摄像头或自有设备，做一路 720p、一路离线测试流，不拍邻居。把摄像头/VLAN、NVR 与客户端隔离，仅开必需端口；先确认来源、时间戳、默认凭据、TLS/认证与更新，再打开短时录像，测试磁盘满、断网、时钟、回放、导出与删除。完成证据包括资产/固件清单、网络规则、录像保留、移动事件、误报样例、通知脱敏、存储满策略和恢复；若不能设置独立网段，只做离线 RTSP 样例，不把真实家庭摄像头上传云服务或做公开演示。

## 工程要点与常用工具

### 一、3 条核心工程要点
1. **采购前先核实“支持局域网 RTSP/ONVIF”**，避免买回无法接入自建 NVR 的封闭云相机。
2. **主码流 `-c copy` 无损存盘 + 副码流硬解跑 AI**，大幅降低算力开销、发热与硬盘成本。
3. **上线必配“断流 2 分钟告警 + 硬盘 SMART 监控”**，杜绝发生事故后才发现静默停录。

### 二、常见故障复盘与排查顺序
> ⚠️ 常见故障：误用 SMR 叠瓦盘连录两周丢帧卡死；公网开放 `554` 端口且保留弱口令遭扫描入侵；4 路 `4K` 全喂 CPU 软解导致过热降频；Docker bridge 网络下 WebRTC 因候选内网 IP 黑屏。排查顺序：① 立即关闭公网映射并改强密码；② AI 检测切回副码流并开核显硬解；③ 换 CMR 监控盘并配置断流与 SMART 告警；④ 核查 `webrtcAdditionalHosts` 与 `8189` 端口。

### 三、常用工具与排查顺序
- **FFmpeg / `ffprobe`**：检验编码、帧率、音频兼容与 TCP/UDP 流健康度
- **MediaMTX**：单路拉流零开销扇出中转 + WebRTC 亚秒级预览
- **Frigate + Home Assistant**：本地隐私 AI 目标检测与联动告警
- **ONVIF Device Manager / Wireshark**：发现跨品牌设备与抓包分析 RTSP/RTP 异常

> **执行流程**：买前确认 RTSP/ONVIF → 相机进独立 VLAN → MediaMTX 单拉扇出 → 副码流跑 AI 主码流存盘 → 断流告警防静默失效。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`RTSP`** | Real Time Streaming Protocol | 安防摄像头常用实时拉流协议 |
| **`ONVIF`** | Open Network Video Interface Forum | 不同品牌摄像头与录像机互通标准 |
| **`WebRTC`** | Web Real-Time Communication | 浏览器间超低延迟直连音视频通话技术 |
| **`NVR`** | Network Video Recorder | 网络硬盘录像机，集中录存多路监控 |
| **`VLAN`** | Virtual Local Area Network | 虚拟局域网：用软件把交换机拆成多个隔离小网段 |
| **`TCP`** | Transmission Control Protocol | 可靠传输协议：先握手、丢包重传，适合网页和文件 |
| **`H.265`** | HEVC / H.265 | 比 H.264 省约一半体积的 4K 常用编码 |
| **`UDP`** | User Datagram Protocol | 快速无连接协议：低延迟不保必达，适合音视频和游戏 |
| **`PoE`** | Power over Ethernet | 网线供电：一根网线同时传网和供电 |
| **`H.264`** | AVC / H.264 | 兼容性最好的通用视频编码 |
| **`VPN`** | Virtual Private Network | 虚拟专用网络：在公网上拉一条加密隧道连回目标内网 |
| **`HTTP`** | HyperText Transfer Protocol | 网页明文传输协议，浏览器和服务器沟通的基础规则 |
| **`YAML`** | YAML Ain't Markup Language | 靠缩进表示层级的配置文件格式（Docker/K8s/CI 常用） |
| **`URI`** | Uniform Resource Identifier | 统一资源标识符（URL 是最常见的一种） |


### 精通级毕业验收项目与交付标准（物联网安防监控与视频接入实战：RTSP、ONVIF、GB28181、MediaMTX 与 Frigate 本地 AI（24 课 + 3 附录））

- **综合实战任务**：交付一份面向真实场景的配网、自动化联动、告警与维护交付清单（含故障应急退回）。核心检验术语：`RTSP`、`ONVIF`、`WebRTC`、`NVR`。
- **安全与边界红线**：涉及摄像头/门锁严格保护家庭隐私与局域网隔离。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 非技术人员按图册可独立完成重启恢复与常见故障初步排查 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 只依赖单一公网云端，断外网家里灯/门禁/监控全瘫痪 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
