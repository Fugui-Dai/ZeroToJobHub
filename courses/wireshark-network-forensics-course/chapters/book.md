# 网络抓包与流量取证实战：Wireshark / TCP-IP / HTTP / TLS / PCAP


> **合法与授权边界声明**：网络抓包（Packet Capture）**仅限在本人拥有的电脑/测试手机、自有开发服务器、本地隔离实验网或持有明确书面授权的企业排障/蓝队应急网络中开展**。严禁未经授权监听他人局域网、公共 Wi-Fi 或非授权网络流量。

> **主流开发与分析工具**：Wireshark / `tshark` / `tcpdump` + VS Code（分析导出的 JSON/CSV 与编写只读解析脚本）。下载官方安装包后先校验官方公布的 `SHA256`（参数与版本特性以官方最新文档为准）。

## 阶段一：零基础看懂网络封包与 Wireshark 界面（第 1–6 课）

### 第 1 课 为什么开发、运维和安全面试都要考 Wireshark 与 PCAP？ `【零基础必修】`

文字日志可能因程序漏打、时钟漂移甚至被恶意清空而失真，而**网络数据包（PCAP）是链路层的原始字节底片**——谁在几点几分向哪台主机发了什么字节、对方回了什么状态码、谁先发 `FIN`/`RST`、往返延迟多少毫秒，都有据可查。

三类核心应用场景：
1. **蓝队 SOC 与应急取证**：拿到异常 `.pcap`/`.pcapng`，快速定位失陷内网主机 IP/MAC、可疑 DNS/SNI 域名、周期性心跳外连与明文落地文件。
2. **后端/客户端疑难排障**：线上接口偶发 `502`/`504`、TLS 握手中断、`RST` 强断或慢响应，双端抓包直接界定责任在客户端、网关还是后端服务。
3. **移动 App 隐私合规审计**：验证自有 App 在用户点击“同意隐私协议”之前，是否做到零第三方 SDK 联网。

#### 证据完整性与取证前置习惯

分析任何应急流量文件前，先对原始文件计算 `SHA256` 并设为只读，所有过滤与导出均在副本上完成：

```bash
# Linux / macOS 计算指纹并检查 PCAP 基本元数据
sha256sum case01.pcapng
capinfos case01.pcapng
```

```powershell
# Windows PowerShell 计算指纹（不改动原始文件）
Get-FileHash .\case01.pcapng -Algorithm SHA256
```

`capinfos` 关注四项：**`File type`（pcap 还是 pcapng）、`Number of packets`、`Capture duration`、`Data rate` 与 `First/Last packet time`**。

### 第 2 课 快递套娃原理：5 分钟彻底看懂 TCP/IP 分层封包 `【零基础必修】`

网络通信采用逐层封装（Encapsulation），发送端从上往下加包头，接收端从下往上逐层拆解：

```text
+------------------------------------------------------------------------+
| Ethernet II 头 (14B) | IPv4 头 (20B) | TCP 头 (20B) | HTTP/TLS 载荷 ... |
| 源/目的 MAC 地址      | 源/目的 IP    | 源/目的端口   | 应用层消息/密文     |
| EtherType: 0x0800    | Proto: 6(TCP) | Seq/Ack/Flags|                   |
+------------------------------------------------------------------------+
   L2 数据链路层           L3 网络层       L4 传输层        L7 应用层
   (同局域网下一跳)        (跨网段路由)     (定位具体进程)   (业务语义)
```

- **典型基础头开销**：以太网标准 MTU 为 `1500` 字节；扣除 `20B` IPv4 头与 `20B` TCP 头后，常规 TCP MSS（最大报文段长度）约为 `1460` 字节（带时间戳等 TCP 选项时略小，常见 `1448`）。
- **Wireshark 中间详情树对应关系**：`Frame`（抓包文件元数据）→ `Ethernet II`（L2）→ `Internet Protocol Version 4/6`（L3）→ `Transmission Control Protocol` / `User Datagram Protocol`（L4）→ `HTTP` / `DNS` / `TLS`（L7）。
- **常见避坑**：阅读优先级永远是“中间详情树字段 > 上方 Info 摘要 > 下方 Hex 原始字节”。只有排查异常畸形包或自定义私有二进制协议时，才需要逐字节查看 Hex 栏。

### 第 3 课 Wireshark 安装、抓包网卡选择与三大窗格精通 `【零基础必修】`

Wireshark 三个核心窗格协同工作：
- **Packet List（上部列表栏）**：按时间排序的封包索引（编号、时间、源/目的 IP、协议、长度、摘要）。
- **Packet Details（中部详情树）**：当前选中封包的协议分层结构。
- **Packet Bytes（下部原始字节）**：点击中部任意字段，下部自动高亮对应十六进制与 ASCII 区间。

#### 开局必做 4 项效率设置

1. **统一时间基准**：`View → Time Display Format → UTC Date and Time of Day`，便于与防火墙、Nginx、Windows Security 日志精确对齐。
2. **自定义高频列**：在详情树右键 `tcp.srcport`、`tcp.dstport`、`http.host`、`tls.handshake.extensions_server_name` → `Apply as Column`。
3. **关闭不必要名称解析干扰**：排查内网真实 IP 时确认 `Edit → Preferences → Name Resolution` 保持不主动发起公网 DNS 反查（防止分析机向外泄露查询线索）。
4. **选对捕获网卡**：首页看哪张接口名称右侧存在实时流量波形（如 `Wi-Fi`、`以太网`、本机调试用 `Adapter for loopback traffic capture`）。

#### `pcap` 与 `pcapng` 格式差异表

| 维度 | 经典 `.pcap` | 现代 `.pcapng`（Wireshark 默认） |
| :--- | :--- | :--- |
| 多网卡混抓 | 不支持 | 支持（每包记录所属接口） |
| 时间戳精度 | 常规微秒（可选纳秒变种） | 可按接口定义精度（支持纳秒） |
| 注释与元数据 | 无原生支持 | 支持写入抓包主机 OS、过滤器与人工注释 |
| 老旧工具兼容性 | 几乎所有安全工具兼容 | 现代工具均支持，极老脚本可能需 `editcap -F pcap` 转换 |

### 第 4 课 捕获过滤器（BPF）vs 显示过滤器（Display Filter）别再搞混 `【核心必学】`

- **捕获过滤器（Capture Filter，语法为 BPF，同 `tcpdump`）**：在抓包落盘前过滤，**未匹配的包直接丢弃且不可恢复**，用于防止高吞吐服务器写爆磁盘。
- **显示过滤器（Display Filter，顶栏输入框）**：仅影响界面显示，原始文件保持完整，语法表达力远强于 BPF。输入框变**绿色**表示语法合法，**红色**表示有错。

#### BPF 与 Wireshark 显示过滤器对照速查表

| 过滤意图 | 捕获过滤器（BPF / `tcpdump`） | 显示过滤器（Wireshark / `tshark`） |
| :--- | :--- | :--- |
| 指定某台主机（源或目的） | `host 10.0.0.5` | `ip.addr == 10.0.0.5` |
| 排除某台主机 | `not host 10.0.0.5` | `!(ip.addr == 10.0.0.5)` |
| 指定网段 | `net 10.0.1.0/24` | `ip.addr == 10.0.1.0/24` |
| 指定 TCP 端口 | `tcp port 443` | `tcp.port == 443` |
| 多端口组合 | `port 80 or port 443` | `tcp.port in {80 443}` |
| 排除 SSH 自身会话 | `not port 22` | `!(tcp.port == 22)` |
| 按子串模糊匹配 | 不擅长 | `http.request.uri contains "login"` |
| 按正则匹配 | 不支持 | `dns.qry.name matches "\\.xyz$"` |

#### 误判/踩坑 vs 正确方法

| 典型错误 | 错误原因 | 正确写法 |
| :--- | :--- | :--- |
| `ip.addr != 192.168.1.1` | 每个包有源、目的两个 IP，只要其中一侧不等于该值整条条件即为真 | `!(ip.addr == 192.168.1.1)` |
| 在 Wireshark 顶栏敲 `host 10.0.0.5` | 混淆 BPF 与 Display Filter 语法 | `ip.addr == 10.0.0.5` |
| 用 `http.host == "a.com"` 找 HTTPS 流量 | TLS 加密后没有明文 HTTP 头 | `tls.handshake.extensions_server_name == "a.com"` |
| 忽略大小写差异直接用 `contains` | `contains` 区分大小写 | 转为小写或使用 `matches "(?i)token"` |

### 第 5 课 统计神技：`Statistics` 菜单 1 分钟摸清上万个数据包全局 `【核心必学】`

面对数万甚至数百万个包的取证文件，从第 1 行向下滚屏效率极低。标准顺序是先看 `Statistics` 鸟瞰统计：

| 菜单入口 | 输出核心信息 | 取证/排障用途 |
| :--- | :--- | :--- |
| `Protocol Hierarchy` | 各层协议包数与字节占比 | 发现异常占比协议（明文 FTP/Telnet/SMB、异常大流量 ICMP/DNS） |
| `Conversations` | 成对通信 IP/端口及双向字节数 | 按 `Bytes` 倒序定位大体积上传/下载会话 |
| `Endpoints` | 全部参与主机及发/收包分布 | 快速揪出扫描源或孤立异常外连终端 |
| `I/O Graphs` | 随时间变化的包速率/字节曲线 | 识别流量尖峰、DDoS 爆发点或规律心跳脉冲 |
| `Expert Information` | Errors / Warnings / Notes 分类汇总 | 一键定位重传、零窗口、校验和错误与畸形包 |
| `Flow Graph` | 时序箭头交互图 | 直观查看握手、请求、超时与 `RST` 发生的先后 |

快速聚焦操作：在 `Conversations` 窗口右键可疑会话 → `Apply as Filter → Selected → A ↔ B`，立刻过滤出两台主机之间的完整通信。

### 第 6 课 追踪流（Follow TCP / HTTP / TLS Stream）与文件还原导出 `【核心必学】`

传输层会把长消息切分成多个 TCP 分段并可能乱序到达。`Follow → TCP Stream`（或 `HTTP Stream`）按序列号将双向数据重组为顺序可读内容（默认红色为客户端发出，蓝色为服务端返回）。

#### 常见明文传输文件还原路径

| 传输协议 | 导出入口 | 安全处置步骤 |
| :--- | :--- | :--- |
| HTTP | `File → Export Objects → HTTP` | 导出到隔离目录 → `file` 验魔数 → `sha256sum` 留证 |
| SMB/SMB2 | `File → Export Objects → SMB` | 内网横向传播取证常用；严禁在宿主机双击执行 |
| TFTP / IMF | `File → Export Objects → TFTP / IMF` | 邮件附件与简单明文传输文件提取 |

**边界提示**：正常公网 HTTPS/TLS 流量在未持有对应会话密钥（如自有测试环境 `SSLKEYLOGFILE`）时，`Follow → TCP Stream` 中仅显示密文字节，属 TLS 机密性保护生效的正常现象。若发现任意未知二进制文件，切忌上传至含机密泄露风险的公开站点，优先仅检索其 `SHA256`。

## 阶段二：TCP/IP 与核心协议深度解剖（第 7–12 课）

### 第 7 课 亲眼看懂 TCP 三次握手、四次挥手与 `RST` 强行断连 `【核心必学】`

```text
客户端                                        服务端
  │ ─── [SYN] Seq=0 ──────────────────────────► │  同步初始序列号
  │ ◄── [SYN,ACK] Seq=0 Ack=1 ───────────────── │  确认并回传服务端序列号
  │ ─── [ACK] Seq=1 Ack=1 ────────────────────► │  连接建立 (ESTABLISHED)
  │           ... 双向应用数据传输 ...            │
  │ ─── [FIN,ACK] ────────────────────────────► │  客户端关闭写方向
  │ ◄── [ACK] ───────────────────────────────── │  进入半关闭
  │ ◄── [FIN,ACK] ───────────────────────────── │  服务端关闭写方向
  │ ─── [ACK] ────────────────────────────────► │  进入 TIME_WAIT 后彻底关闭
```

#### TCP 标志位与常用十六进制精确过滤表

| 标志位 | 位值（Hex） | Wireshark 显示过滤器 | 典型含义与排查信号 |
| :--- | :--- | :--- | :--- |
| `SYN` | `0x02` | `tcp.flags == 0x02` | 纯发起建连请求；单源高频指向大量端口常为扫描探测 |
| `SYN,ACK` | `0x12` | `tcp.flags == 0x12` | 目标端口开放并同意建连 |
| `ACK` | `0x10` | `tcp.flags == 0x10` | 纯确认包 |
| `PSH,ACK` | `0x18` | `tcp.flags == 0x18` | 携带应用层数据并提示立即交付上层 |
| `FIN,ACK` | `0x11` | `tcp.flags == 0x11` | 正常优雅关闭连接 |
| `RST` | `0x04` | `tcp.flags.reset == 1` | 强行中断（端口未监听、进程崩溃、超时掐线或中间设备拦截） |

Wireshark 默认启用 Relative Sequence Numbers（从 `0`/`1` 开始方便人读）；若需比对不同抓取点或防混淆，可在 `Edit → Preferences → Protocols → TCP` 临时取消勾选以查看真实 32 位 ISN。

### 第 8 课 定位线上网络卡顿：TCP 重传、乱序、零窗口与 RTT 分析 `【核心必学】`

一条过滤语 `tcp.analysis.flags` 可筛出全部异常传输事件。常见原因区分表：

| Expert 标记 | 显示过滤器 | 核心含义 | 责任定位方向 |
| :--- | :--- | :--- | :--- |
| `TCP Retransmission` | `tcp.analysis.retransmission` | 发出后超时未收到 ACK 而重发 | 丢包、路由抖动、防火墙丢包或对端挂死 |
| `TCP Fast Retransmission` | `tcp.analysis.fast_retransmission` | 收到 3 次 Dup ACK 后提前补发 | 轻微丢包或链路乱序 |
| `TCP Dup ACK` | `tcp.analysis.duplicate_ack` | 接收方反复通告期望的缺失序号 | 确认“前序某包中途丢失” |
| `TCP Out-Of-Order` | `tcp.analysis.out_of_order` | 后发包先到达 | 负载均衡多路径、网卡队列乱序 |
| `TCP ZeroWindow` | `tcp.analysis.zero_window` | 接收缓冲区已满（`win=0`） | **接收端应用处理过慢**（CPU/GC/锁阻塞），非网线问题 |
| `TCP Window Full` | `tcp.analysis.window_full` | 发送方已打满对端当前通告窗口 | 对端消费能力不足或带宽延迟积受限 |

延迟分析指标区分：
- **`tcp.analysis.initial_rtt`**：三次握手估算的纯网络往返时延（接近物理/链路真实 RTT）。
- **`tcp.analysis.ack_rtt`**：数据包发出到收到 ACK 的时间（包含网络 RTT 及可能的延迟确认 Delayed ACK）。
- **`frame.time_delta_displayed`**：配合单一 HTTP 流使用，直接量出“请求发出 → 首个响应包到达”的服务端处理耗时（TTFB）。

### 第 9 课 DNS 协议解剖与异常域名/隧道流量识别 `【核心必学】`

DNS 常规走 `UDP/53`（大响应超过 512B 或开启 EDNS0/区域传送时走 `TCP/53`）。主要头部字段：`Transaction ID`（匹配请求与响应）、`Flags`（`QR=0` 查询/`1` 响应、`RCODE` 结果码）、`Questions`、`Answer RRs`。

#### DNS RCODE 与记录类型速查

| RCODE / 记录类型 | 数值/名称 | 含义 | 安全审计关注点 |
| :--- | :--- | :--- | :--- |
| `NOERROR` | `0` | 解析成功 | 关注返回的 IP 是否为异常网段或 Fast-Flux 频繁变更 |
| `SERVFAIL` | `2` | 服务端失败 | 排查 DNS 上游超时或 DNSSEC 校验异常 |
| `NXDOMAIN` | `3` | 域名不存在 | 短时间大量 `NXDOMAIN` 需排查 DGA 域名生成算法或配置错误 |
| `REFUSED` | `5` | 拒绝查询 | 越权递归查询尝试 |
| `A` / `AAAA` | IPv4 / IPv6 | 标准地址映射 | 与后续 TCP/TLS 目标 IP 关联对照 |
| `TXT` / `NULL` / `CNAME` | 文本/任意/别名 | 常用于验证与 CDN | 持续高频且带超长随机编码子域时需排查 DNS 隧道 |

四条常用异常检测过滤器：

```text
# 1. 超长查询域名（常见于 DNS 隧道编码外传或复杂 CDN 域名，需人工复核）
dns.qry.name.len > 45

# 2. 筛选全部 NXDOMAIN 响应
dns.flags.rcode == 3

# 3. 筛选 TXT / NULL 类型查询（16 = TXT, 10 = NULL）
dns.qry.type == 16 || dns.qry.type == 10

# 4. 排查绕过企业指定内网 DNS（假设为 10.0.0.53）直连外部 53 端口
(udp.port == 53 || tcp.port == 53) && !(ip.dst == 10.0.0.53 || ip.src == 10.0.0.53)
```

**可见性限制说明**：若终端启用了 **DoH（DNS over HTTPS, TCP/443）** 或 **DoT（TCP/853）**，常规 UDP/53 抓包将看不到明文查询内容，需配合终端日志（如 Sysmon Event 22）或受控企业 DNS 策略联合监控。

### 第 10 课 HTTP/1.1 与 HTTP/2 深度拆包：请求头、Cookie、状态码与上传还原 `【核心必学】`

| 维度 | HTTP/1.1 | HTTP/2 | HTTP/3（QUIC） |
| :--- | :--- | :--- | :--- |
| 传输层 | TCP | TCP（多路复用二进制帧） | UDP/443（内置 TLS 1.3） |
| 头部可读性 | 明文 ASCII 文本 | HPACK 压缩（明文抓包可解） | 加密 |
| 常见排障过滤器 | `http.request`、`http.response.code` | `http2.header.name`、`http2.streamid` | `quic`（受限，主要看连接迁移与握手） |

常用明文 HTTP 审计过滤器与安全检查项：

```text
http.request.method == "POST"                  # 重点排查表单、文件上传与登录提交
http.response.code >= 400                      # 定位 401/403/404/500/502/504 异常
http.authorization                             # 排查是否存在明文 Basic/Bearer 凭证
http contains "Set-Cookie" && !(http.cookie contains "Secure")  # 检查敏感 Cookie 标记
```

**安全基线**：凡是在抓包中可见明文传输密码、Session Token、JWT 或手机号的接口，应推动迁移至全站 HTTPS（TLS 1.2/1.3），并设置 `Strict-Transport-Security` 以及 Cookie 的 `Secure`、`HttpOnly`、`SameSite` 属性。

### 第 11 课 加密时代怎么看 HTTPS？TLS 1.2 / 1.3 握手、SNI 与证书链分析 `【核心必学】`

```text
TLS 1.2 握手关键可见信息                     TLS 1.3 握手关键可见信息
────────────────────────────                ────────────────────────────
ClientHello [明文]                           ClientHello [明文]
  └─ SNI / ALPN / 加密套件 / JA3-JA4 特征      └─ SNI / ALPN / KeyShare / JA3-JA4 特征
ServerHello [明文]                           ServerHello [明文]
Certificate [明文可见证书链与签发者!]          {EncryptedExtensions} [开始加密!]
ServerKeyExchange / ClientKeyExchange        {Certificate} [默认已加密不可直接见]
ChangeCipherSpec → Application Data [密文]   {Finished} → Application Data [密文]
```

**核心结论**：即便不解密应用正文，`ClientHello` 中的 **SNI 域名、ALPN 协议（`h2`/`http/1.1`）、TLS 版本与 JA3/JA4 客户端指纹**依然可供蓝队做异常识别（启用 ECH 加密 ClientHello 后 SNI 会被进一步保护）。

#### 常见 TLS Alert 告警代码速查（过滤 `tls.alert_message`）

| Alert Description | 代码 | 常见根因 | 修复方向 |
| :--- | :--- | :--- | :--- |
| `close_notify` | `0` | 正常关闭 TLS 会话 | 非故障 |
| `bad_record_mac` | `20` | 记录校验失败/中间设备破坏包 | 检查 MTU、NAT/代理篡改 |
| `handshake_failure` | `40` | 双方无交集密码套件或参数 | 核对服务端与客户端支持的 Cipher/曲线 |
| `bad_certificate` | `42` | 证书格式损坏或签名无效 | 重新签发并核验证书文件 |
| `certificate_expired` | `45` | 证书已过有效期或客户端时钟错误 | 续期证书 / 校准 NTP |
| `unknown_ca` | `48` | 缺中间证书链或自签名未被信任 | Nginx 配置完整 `fullchain.pem` |
| `protocol_version` | `70` | TLS 版本不兼容（如 1.2 vs 1.3） | 按兼容性需求放开 TLS 1.2 或升级客户端 |
| `unrecognized_name` | `112` | SNI 域名与服务器虚拟主机不匹配 | 检查 `Host`/SNI 配置 |

#### 自有调试环境 TLS 解密（仅限本人测试机）

1. 在本地临时设置环境变量 `SSLKEYLOGFILE` 指向仅当前用户可读路径（如 `C:\temp\sslkeys.log`）。
2. 重启测试浏览器或支持该变量的测试客户端访问自有服务。
3. 在 Wireshark 中打开 `Edit → Preferences → Protocols → TLS → (Pre)-Master-Secret log filename` 指向该文件。
4. 排障完成后**立即删除日志文件并清除环境变量**。严禁在生产服务器或他人终端启用密钥日志。

### 第 12 课 交互实验室：Wireshark 过滤器生成器与蓝队常用模板 `【零基础必修】`

在下方离线交互工具中组合协议、IP、端口与关键词，生成标准 Wireshark 显示过滤器与对应的 `tshark` 命令行，并对照底部 5 个蓝队高频预设模板核验语法。

<!-- WIDGET:pcap_filter_lab -->

语法区分口诀：`tcpdump`/BPF 抓包用自然单词空格分隔（`host` / `and` / `port`）；Wireshark/`tshark` 显示过滤用点号字段与双等号（`ip.addr ==` / `&&` / `tcp.port ==`）。

## 阶段三：命令行批处理抓包与企业排障实战（第 13–18 课）

### 第 13 课 无界面 Linux 服务器抓包标配：`tcpdump` 实战五连招 `【核心必学】`

```bash
# 1. 精准限额抓包：禁反查(-nn)、完整包长(-s 0)、限 5000 包(-c)、排自身 SSH(not port 22)
sudo tcpdump -i any -nn -s 0 -c 5000 'host 10.0.1.25 and port 443 and not port 22' -w /tmp/case_443.pcap

# 2. 按体积环形滚动抓包：每文件 50MB(-C)，最多 4 个文件(-W)，磁盘上限约 200MB
sudo tcpdump -i eth0 -nn -s 0 -C 50 -W 4 'not port 22' -w /tmp/ring.pcap

# 3. 按时间切片抓包：每 300 秒切一个文件(-G)，最多 6 个文件
sudo tcpdump -i eth0 -nn -G 300 -W 6 -w /tmp/slice_%Y%m%d_%H%M%S.pcap 'port 53 or port 443'

# 4. 只抓纯 TCP SYN 包（用于观察新建连接频率或端口探测）
sudo tcpdump -i eth0 -nn 'tcp[tcpflags] & (tcp-syn|tcp-ack) == tcp-syn' -c 200

# 5. 离线读取摘要并显示绝对时间戳(-tttt)
tcpdump -nn -tttt -r /tmp/case_443.pcap | head -n 30
```

| 关键参数 | 含义 | 不加可能引发的后果 |
| :--- | :--- | :--- |
| `-nn` | 不解析主机名，不解析端口服务名 | 繁忙环境触发海量 DNS 查询并严重拖慢抓取 |
| `-s 0` | 捕获完整包载荷（Snaplen 不截断） | 老版本默认截断导致后续无法重组流与还原文件 |
| `-c` / `-C` + `-W` | 限制包数或滚动文件上限 | 磁盘快速写满导致业务服务宕机 |
| `not port 22` | 排除当前管理 SSH 会话 | 终端输出触发发包、发包再次被抓取形成死循环 |

### 第 14 课 Wireshark 命令行版 `tshark`：秒级批量提取 PCAP 里的全部情报 `【核心必学】`

`tshark` 与 Wireshark 共享同一套协议解析器，适合对批量 `.pcap` 文件执行无界面提取与脚本汇总：

```bash
# 1. 输出协议层次分布与 IP 会话汇总（排障与取证第一眼必跑）
tshark -r sample.pcap -q -z io,phs
tshark -r sample.pcap -q -z conv,ip | head -n 25

# 2. 提取全部 DNS 查询域名、类型与响应 IP，输出带表头 CSV
tshark -r sample.pcap -Y "dns" -T fields \
  -E header=y -E separator=, -E quote=d \
  -e frame.time_utc -e ip.src -e dns.qry.name -e dns.qry.type -e dns.flags.rcode -e dns.a

# 3. 提取全部 TLS ClientHello SNI 与目标 IP/端口
tshark -r sample.pcap -Y "tls.handshake.extensions_server_name" -T fields \
  -e ip.src -e ip.dst -e tcp.dstport -e tls.handshake.extensions_server_name | sort -u

# 4. 提取全部 HTTP 请求摘要
tshark -r sample.pcap -Y "http.request" -T fields \
  -e frame.time_utc -e ip.src -e http.request.method -e http.host -e http.request.uri -e http.user_agent

# 5. 一键输出 Expert Info 错误/警告统计
tshark -r sample.pcap -q -z expert,warn
```

批量处理多个文件时建议循环调用并附带来源文件名，便于后续在 VS Code 或 Python pandas 中关联分析。

### 第 15 课 内网基础协议排查：ARP、DHCP、ICMP 与 SMB 文件共享 `【核心必学】`
**一句话：内网基础协议排查：ARP、DHCP、ICMP 与 SMB 文件共享。**

| 协议 | 关键端口/EtherType | 取证核心字段与过滤语 | 异常识别线索 |
| :--- | :--- | :--- | :--- |
| ARP | `0x0806` | `arp.duplicate-address-detected`、`arp.opcode == 2` | 同一网关 IP 对应两个不同 MAC，提示冲突或 ARP 欺骗 |
| DHCP（路由器自动发 IP 的机制） | `UDP 67/68` | `dhcp.option.hostname`、`dhcp.hw.mac_addr` | 将可疑内网 IP 反向绑定到具体主机名与网卡 MAC |
| ICMP | IP Proto `1` | `icmp.type`、`icmp.code`、`data.len` | 正常 Ping 载荷小（32–64B）；持续超大或高频变异载荷需排查隧道 |
| SMB2/3 | `TCP 445` | `smb2.cmd`、`smb2.tree`、`smb2.filename` | 访问 `IPC$`/`ADMIN$`/`C$`、短期遍历共享或批量写入新扩展名文件 |
| Kerberos/NBNS | `TCP/UDP 88`, `UDP 137` | `kerberos.CNameString`、`nbns.name` | 补充定位发起连接时的域账号或主机名 |

- 常见 ICMP Type/Code 速查：`8/0`（Echo Request），`0/0`（Echo Reply），`3/3`（Port Unreachable），`3/4`（Fragmentation Needed / PMTUD 关键包，误封会导致“小包通大包卡死”！），`11/0`（TTL Exceeded）。
### 第 16 课 移动 App 隐私合规流量审计实战（只审你自己的 App） `【核心必学】`

监管与商店审核的核心底线之一：**用户点击隐私政策“同意”前，不得提前收集个人设备信息或向第三方 SDK 发起非必要联网请求**。

| 审计阶段 | 测试操作（隔离测试 Wi-Fi / 自有测试机） | 抓取重点 | 通过标准 |
| :--- | :--- | :--- | :--- |
| 阶段 1：冷启动未同意 | 全新安装启动，停留在隐私弹窗，静置 60 秒 | `dns`、`tls.handshake.extensions_server_name` | 零第三方统计/广告/推送 SDK 域名请求 |
| 阶段 2：点击拒绝/仅浏览 | 选择拒绝或基础功能模式，浏览首页 60 秒 | `dns`、`http`、`tls` | 仅发生必要合规资源请求，无设备标识符外传 |
| 阶段 3：同意后常规操作 | 登录、浏览、提交测试表单 | `http`、TLS 版本与证书校验 | 无明文 HTTP 传令牌/手机号；均走 HTTPS TLS 1.2/1.3 |

**降噪技巧**：测试前先关闭手机系统自动更新、云同步、应用商店与后台通知，或记录一段“无测试 App 启动时”的 30 秒基线流量，对照排除操作系统自身的 NTP/连通性探测域名。

### 第 17 课 识别异常外连与心跳信标（Beaconing）的流量统计学直觉 `【进阶精通】`

| 统计维度 | 正常人类交互流量 | 自动化心跳信标（Beacon）倾向 | 常见正常误报（须先排除） |
| :--- | :--- | :--- | :--- |
| 到达间隔（IAT） | 突发阵发性，标准差大 | 间隔高度集中（如 `60s ± 10%` 抖动） | NTP、杀软更新检查、监控探针、IM 心跳 |
| 单次载荷大小 | 随网页/图片剧烈波动 | 请求/响应字节高度相似（如恒定几百字节） | 健康检查 `GET /health`、Keep-Alive |
| 目标信誉 | 知名域名、稳定 ASN、正常证书 | 裸 IP、新注册生僻域名、自签名证书 | 企业内部私有 IP API、自建 Git/CI |
| 上下行字节比 | 通常下载 >> 上传 | 深夜持续大量上传（出站 >> 入站） | 合法网盘备份、视频推流、日志上传 |

用 `tshark` 快速查看某可疑对话的时间戳间隔（便于进一步在 Python/Excel 计算均值与标准差）：

```bash
tshark -r sample.pcap -Y "ip.addr == 10.0.1.25 && ip.dst == 203.0.113.10 && tcp.flags.syn == 1" \
  -T fields -e frame.time_epoch
```

判断时结合**主机端进程归属（Sysmon Event 3）**核实发起者，不单凭流量节拍贸然封禁业务关键服务。

### 第 18 课 现代网络检测规则：Suricata / Zeek（Bro）与企业级流量防线 `【进阶精通】`

- **Zeek（结构化连接与协议摘要）**：按统一会话标识符 **`uid`** 将多个日志文件串成完整证据链：

```text
conn.log (总账：IP/端口/字节/时长/conn_state)
  ├── 同 uid ──► dns.log   (域名与解析结果)
  ├── 同 uid ──► ssl.log   (SNI、TLS 版本、证书与指纹)
  ├── 同 uid ──► http.log  (Method/Host/URI/UA/状态码)
  └── 同 uid ──► files.log (提取文件 MIME、字节数与 SHA256)
```

- **Suricata（实时告警/阻断特征引擎）**：示例一条仅用于教学理解的防御性规则骨架（匹配明文 HTTP 访问可疑测试路径）：

```text
# 语法：action proto src_ip src_port -> dst_ip dst_port (规则选项)
alert http $HOME_NET any -> $EXTERNAL_NET any (msg:"LAB HTTP suspicious test user-agent"; flow:established,to_server; http.user_agent; content:"LabAuditClient/1.0"; nocase; sid:9000001; rev:1;)
```

> 部署提示：规则上线前先在镜像流量回放环境以 `alert` 模式观察误报率，切勿直接全量设为 `drop`。

## 阶段四：蓝队 PCAP 应急取证全流程演练与面试通关（第 19–24 课）

### 第 19 课 蓝队 PCAP 取证标准 6 步 SOP（从拿到文件到输出 IOC） `【核心必学】`

| 步骤 | 目标 | 关键工具 / 命令 | 产出物 | 常见避坑 |
| :--- | :--- | :--- | :--- | :--- |
| 1. 留指纹与总览 | 验文件完整性与时间范围 | `sha256sum`、`capinfos`、`io,phs`、`conv,ip` | 文件哈希、总包数、异常协议 | 未先留存只读原件哈希 |
| 2. 锁定涉事主机 | 把 IP 映射回 MAC 与主机名 | `dhcp`、`nbns`、`kerberos`、`arp` | 终端资产身份表 | 多台主机共用 NAT（内网多设备共用公网 IP 转换） 出口时未区分源端口 |
| 3. 梳理外部域名 | 收集全量外连目标 | `tshark` 联合提取 DNS + TLS SNI + HTTP Host | 去重域名与 IP 清单 | 只看 DNS 忽略了直连 IP 或缓存命中 |
| 4. 还原流与载荷 | 看明文会话并提取文件 | `Follow Stream`、`Export Objects` | 可疑 URL/命令/落地文件 `SHA256` | 直接在宿主机打开导出的可疑文件 |
| 5. 串联 UTC 时间线 | 明确因果先后顺序 | 统一 `frame.time_utc` 排序 | 按秒对齐的攻击/异常时间线 | 混用本地时区与服务器 UTC |
| 6. 产出防御清单 | 支撑封禁、查杀与规则落地 | 汇总表 + Suricata/Zeek/防火墙策略 | IOC 清单与 1 页报告 | 把正常云服务 CDN 共享 IP 一刀切封死 |

### 第 20 课 常见抓包排障实战案例 1：为什么接口突然报 502 / 超时？ `【核心必学】`

在网关（Nginx）前后端同时抓取测试流量，对照时间线排查：

```text
网关发出 SYN 给后端
 ├── 后端秒回 RST ──────────────────► 后端进程未启动、端口错误或 backlog 溢出
 ├── 握手成功、发出 HTTP 请求
 │     ├── 后端长期无响应，网关主动 FIN ► 后端慢 SQL/死锁/下游超时（504）
 │     └── 复用的长连接：后端恰好发 FIN，网关同时发新请求撞上 RST
 │                                  ► Keep-Alive 空闲超时竞态（502）
 │                                    修复：将网关 keepalive_timeout 设为略小于后端
 └── 连 SYN 都无回应（持续重传）─────► 防火墙 DROP、安全组拦截或路由黑洞
```

补充检查项：观察响应包中的 `Connection: close`、TCP Window 是否骤降至 0（应用阻塞）、以及是否存在异常大报文被 PMTUD 拦截。

### 第 21 课 常见抓包排障实战案例 2：TLS 证书链不全与协议版本不兼容 `【核心必学】`

遇到“浏览器正常、但移动 App / curl / 老客户端连不上自有 HTTPS 服务”时，直接过滤 `tls.alert_message` 并查看 `ServerHello` 与 `Certificate`：

| 现象 | 抓包直接证据 | 根因 | 修复措施 |
| :--- | :--- | :--- | :--- |
| 浏览器正常，移动端报 SSL 错误 | `Certificate` 仅 1 张叶证书，客户端回 `Unknown CA` | 服务端漏配中间证书链（`fullchain.pem`） | 补全中间证书链（浏览器常有 AIA 缓存故掩盖问题） |
| 老客户端建连秒断 | `ClientHello` 为 TLS 1.0/1.1，服务端回 `protocol_version` | 服务端禁用了老版本 | 优先升级客户端至 TLS 1.2/1.3（不建议回退老版本） |
| 提示域名不匹配 | 证书 SAN 列表不含当前 SNI | 反代默认证书配置错误 | 核对 Nginx `server_name` 与证书 SAN |

### 第 22 课 面试高频 PCAP 机试题拆解与答题套路 `【求职考证】`

| 面试高频问题 | 核心验证思路 | 参考 `tshark` 只读验证命令 |
| :--- | :--- | :--- |
| 找疑似端口扫描源 IP | 统计纯 `SYN` 包发出最多的源 IP 与不同目标端口数 | `tshark -r x.pcap -Y "tcp.flags == 0x02" -T fields -e ip.src -e ip.dst -e tcp.dstport \| sort -u` |
| 提取主机访问的全部外部域名 | 联合提取 DNS + TLS SNI + HTTP Host | 见第 14 课第 2/3/4 条命令合并去重 |
| 排查明文凭证传输 | 筛 HTTP POST / Authorization / FTP USER+PASS / Telnet | `tshark -r x.pcap -Y "http.authorization \|\| ftp.request.command == \"PASS\""` |
| 计算某 HTTP 下载文件的哈希 | 导出对象至隔离目录后做静态指纹核验 | Wireshark `Export Objects → HTTP` → `sha256sum` |

回答结构：先给**结论（IP/时间/哈希）** → 再给**命令与过滤器证据** → 最后说明**不确定边界（例如 TLS 未解密部分）与防御建议**。

### 第 23 课 企业网络纵深防御设计：出站白名单、DNS 审计与零信任隔离 `【进阶精通】`

```text
[核心业务区 / DB] ──默认禁止直连公网──► [受控出口代理 (域名白名单 + TLS 审计策略)]
        │
        ├── 强制走内网指定 DNS（封锁直连外部 53 端口，全量落日志）
        ├── 东西向微隔离（按最小必要原则仅放通业务端口）
        └── 出口旁路镜像 (SPAN / TAP) ──► Zeek (结构化日志) + Suricata (告警) + 按需环形 PCAP
```

控制措施清单：
- **出站控制（Egress Filtering）**：阻断数据库、内部中间件服务器直接访问公网任意端口。
- **DNS 安全**：集中解析 + 记录全量查询日志 + 对高风险新注册域名告警。
- **加密与轮转**：内网核心服务间启用 TLS 1.2/1.3 或 mTLS；证书自动化续期并监控临期告警。

### 第 24 课 毕业演练：抓一份你自己的本地访问流量并产出标准 `tshark` 审计脚本 `【求职考证】`

全部操作仅在本人电脑访问合法公开网站（如 `example.com`）或本地服务完成：
1. 启动 Wireshark 捕获 30 秒访问流量并保存为 `my_lab.pcapng`，计算并记录其 `SHA256`。
2. 在 `Statistics → Conversations` 中记录字节数前 3 大的会话，并截图标注一次完整 TCP 三次握手与一次 `ClientHello` SNI。
3. 使用 `tshark` 一键导出全部 DNS 域名与 TLS SNI 去重清单（保存为 CSV 或文本）。
4. 在 VS Code 编写 1 份 1 页纸 Markdown 报告，涵盖：时间范围（UTC）、协议层次分布、目标域名归属说明、结论（无异常/待关注项）。

#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：只在自有回环接口抓取一条 HTTP 请求，并用 `tshark` 产出 PCAP 哈希、会话与可复跑时间线。

**Lv1｜零基础最小版（10 分钟跑通）**

最低版本：`Wireshark/tshark 4.2+`、`Python 3.12+`（建议 WSL2 Ubuntu 24.04；仅抓本机回环流量）。

建目录（exact 命令）：

```bash
mkdir -p network-dfir/pcaps network-dfir/evidence && cd network-dfir
```

完整代码 `capture_own_loopback.sh`：启动本机 HTTP 服务，限时抓 `lo` 的 18080 端口并提取请求。

```bash
#!/usr/bin/env bash
set -euo pipefail

pcap="pcaps/own-lab.pcapng"
if ! command -v tshark >/dev/null 2>&1; then
  echo "tshark_not_found"
  exit 1
fi

# 固定回环地址、端口和 5 秒上限，避免接触共享网络
python3 -m http.server 18080 --bind 127.0.0.1 >/dev/null 2>&1 &
server_pid=$!
cleanup() {
  kill "$server_pid" 2>/dev/null || true
}
trap cleanup EXIT

# 仅监听回环和指定端口，抓包按时长自动结束
tshark -i lo -f "tcp port 18080" -a duration:5 -w "$pcap" \
  >/dev/null 2>&1 &
capture_pid=$!
sleep 1
python3 - <<'PY'
from urllib.request import urlopen
with urlopen("http://127.0.0.1:18080/", timeout=2) as response:
    assert response.status == 200
PY
wait "$capture_pid"

request_line="$(
  tshark -r "$pcap" -Y "http.request" -T fields \
    -e ip.src -e ip.dst -e http.request.method -e http.request.uri \
  | head -n 1
)"
sha256sum "$pcap" > evidence/own-lab.pcapng.sha256
digest="$(cut -d ' ' -f 1 evidence/own-lab.pcapng.sha256)"
packets="$(tshark -r "$pcap" | wc -l)"
printf 'http_request=%s\npcap=%s packets=%s sha256=%s\n' \
  "$request_line" "$pcap" "$packets" "$digest"
```

运行命令与预期输出（哈希会随每次抓包变化）：

```bash
chmod +x capture_own_loopback.sh && bash capture_own_loopback.sh
```

```text
http_request=127.0.0.1	127.0.0.1	GET	/
pcap=pcaps/own-lab.pcapng packets=12 sha256=4f4d8a5c6e2b9a1f0d3c7e8a1b2c3d4e5f60718293a4b5c6d7e8f9012345678
```

真实报错：抓包权限不足时出现 `tshark: The capture session could not be initiated on interface 'lo' (You don't have permission to capture on that device)`。修法：执行 `sudo usermod -aG wireshark "$USER"` 后注销并重新登录，再重跑脚本。

**Lv2｜进阶升级（正规大厂目录结构）**

```text
network-dfir/
├── cases/2026-lab-01/pcaps/       # 只读封存的原始 PCAP
├── cases/2026-lab-01/evidence/    # 哈希、保管链与工具版本
├── scripts/capture_own_loopback.sh # 回环抓包脚本
├── scripts/triage_pcap.sh         # 只读解析、时间线与 IOC
├── reports/                       # 会话、重传与结论
└── docs/authorization.md          # 授权范围与数据最小化说明
```

关键增量 `triage_pcap.sh`：不修改原件，输出哈希校验、TCP 会话、时间线和 DNS/SNI/HTTP 指标。

```bash
#!/usr/bin/env bash
set -euo pipefail

case_dir="${1:?用法: ./triage_pcap.sh CASE_DIR PCAP}"
pcap="${2:?缺少 PCAP}"
out="$case_dir/reports"
evidence="$case_dir/evidence"
mkdir -p "$out" "$evidence"

# 先封存原件哈希，后续所有报告都能回到同一字节版本
(cd "$(dirname "$pcap")" && sha256sum "$(basename "$pcap")") \
  > "$evidence/pcap.sha256"
tshark -v | head -n 1 > "$evidence/tshark-version.txt"
# 会话统计用于快速定位异常流量，不替代原始包证据
tshark -r "$pcap" -q -z conv,tcp > "$out/tcp-conversations.txt"
tshark -r "$pcap" -Y "dns.qry.name || tls.handshake.extensions_server_name" \
  -T fields -e frame.time_epoch -e ip.src \
  -e dns.qry.name -e tls.handshake.extensions_server_name \
  > "$out/name-timeline.tsv"
tshark -r "$pcap" -Y "http.request" -T fields \
  -e frame.time_epoch -e ip.src -e ip.dst \
  -e http.request.method -e http.host -e http.request.uri \
  > "$out/http-requests.tsv"

packets="$(tshark -r "$pcap" | wc -l)"
# 重传统计只作事实标签，需结合时间线和握手状态判断故障
retrans="$(tshark -r "$pcap" -Y tcp.analysis.retransmission | wc -l)"
dns="$(tshark -r "$pcap" -Y dns.qry.name | wc -l)"
printf 'packets=%s retrans=%s dns=%s chain=hashed reports=3\n' \
  "$packets" "$retrans" "$dns"
```

运行与预期输出：

```bash
mkdir -p cases/2026-lab-01/pcaps
cp pcaps/own-lab.pcapng cases/2026-lab-01/pcaps/
chmod +x scripts/triage_pcap.sh
bash scripts/triage_pcap.sh cases/2026-lab-01 cases/2026-lab-01/pcaps/own-lab.pcapng
```

```text
packets=12 retrans=0 dns=0 chain=hashed reports=3
```

**Lv3｜准上线加固（Production Readiness Gate）**

- **授权与隔离**：只抓自有设备、回环段或书面授权网段；抓包接口、BPF 与时长写进审批单，不采集办公共享流量，不抓明文口令。
- **证据追踪**：原件只读，记录 SHA-256、文件大小、采集时间、接口、工具版本与保管人；日志与报告中 IP/MAC/域名按案件范围最小化展示。
- **稳定性与超时**：抓包固定 `duration` 和 snaplen，磁盘空间不足自动停止；解析设置超时，失败不覆盖原 PCAP，重复分析输出可复现。
- **分析安全**：把单个 IP/域名视为线索而非结论，需与握手、时间、DNS/SNI、证书链互证；禁止用取证工具向目标发包或篡改证据。
- **CI 与回滚**：固定 tshark 版本、BPF 与展示过滤器测试；报告保留哈希与命令，升级解析规则失败可回退旧脚本与旧报告。
- **验收**：①哈希复核 100% 一致，PCAP 中每个 HTTP/DNS/SNI 结论都能由 `tshark` 命令重跑；②重传、会话与时间线 3 份输出均有原始包号/时间证据。
- **简历**：示例写法（按案件台账替换数值）：分析 14 份自有 PCAP、23 万包，定位 9 个网络故障，交付可复跑脚本与哈希封存报告，证据完整率 100%。

## 附录与自测

### 附录 A：官方权威文档与合法学习入口

- Wireshark 官方用户手册与显示过滤器参考：`https://www.wireshark.org/docs/`
- Wireshark 官方教学示例 PCAP 样本库：`https://wiki.wireshark.org/SampleCaptures`
- Zeek 开源网络安全监控平台官方文档：`https://docs.zeek.org/`
- Suricata 开源入侵检测引擎官方文档：`https://docs.suricata.io/`
- IANA 端口与协议编号权威清单：`https://www.iana.org/assignments/service-names-port-numbers/`

### 附录 B：高频自测问答

1. **为什么排除 IP `10.0.0.1` 不能写成 `ip.addr != 10.0.0.1`？**  
   `ip.addr` 同时匹配源和目的两个字段。若包从 `10.0.0.1` 发往 `8.8.8.8`，目的 IP `8.8.8.8 != 10.0.0.1` 依然成立，因此该包仍被保留。正确写法为 `!(ip.addr == 10.0.0.1)`。
2. **捕获过滤器与显示过滤器哪个会影响原始文件内容？**  
   捕获过滤器（BPF）在落盘前丢包，未捕获数据无法找回；显示过滤器只过滤展示视图，不改动原始文件。
3. **`TCP ZeroWindow` 发生时应先查网络带宽还是接收端应用？**  
   先查接收端应用进程（CPU、GC、磁盘 I/O 或锁阻塞）。零窗口表示接收端内核缓冲区未被应用层及时读空。
4. **HTTPS 全程加密后，蓝队在 PCAP 里还能提取什么线索？**  
   在未启用 ECH 时仍可见 `ClientHello` 的 SNI 域名、ALPN、TLS 版本、加密套件/JA3-JA4 指纹；TLS 1.2 下服务端证书链亦为明文。
5. **在生产 Linux 跑 `tcpdump` 为什么建议加 `-nn` 和 `not port 22`？**  
   `-nn` 防止缓慢 DNS 反查并避免泄露探测流量；`not port 22` 防止把当前 SSH 管理会话持续回环抓取引发风暴。
6. **Nginx 报 502 且抓包显示后端同时发了 `FIN` 并很快回 `RST`，常见原因是什么？**  
   长连接 Keep-Alive 空闲超时竞态：网关复用连接时后端刚好超时关闭。将网关 `keepalive_timeout` 调至略小于后端即可缓解。
7. **为什么移动端 HTTPS 报 `Unknown CA` 而桌面浏览器有时正常？**  
   服务端可能漏配中间证书链（只发了叶证书），桌面浏览器可能缓存过中间证书或通过 AIA 自动补拉，而移动客户端更严格。
8. **分析 DNS 隧道时应重点盯哪几个特征？**  
   超长随机编码子域名、异常高的单域名唯一子域数量、高频 `TXT`/`NULL`/`CNAME` 请求以及明显偏大的 DNS 响应包。
9. **Zeek 各个日志文件之间靠什么字段关联？**  
   统一会话唯一标识符 `uid`，可将 `conn.log` 与 `dns.log`、`ssl.log`、`http.log`、`files.log` 精确关联。
10. **发现可疑明文 HTTP 下载文件后，正确的取证处置顺序是什么？**  
    先计算原始 PCAP 哈希 → 通过 `Export Objects` 导出到断网隔离目录 → `file` 查真实魔数并计算 `SHA256` → 仅做静态分析与情报查询，绝不在宿主机执行。

#### R3 定向补强 · wireshark-network-forensics-course

##### 反适用边界：什么时候不要用
- 只在自己网络、受控靶场或明确获准的事件中抓包；公司访客 Wi-Fi、校园网、邻居网络和第三方服务都不因“能连上”就可捕获。 不要为了取证在共享交换口无限镜像全部流量，改用最小过滤、授权与保留期。 TLS 加密包没有明文并不代表毫无价值：DNS、IP、SNI、流量形状还能暴露关系；反过来，能看见包也不证明应用执行了动作。
- 抓包不能替代主机时间线与身份日志，SYN 重传可能是传输问题而非攻击。 在线抓包易丢，不能把缺包解释为用户设备没发。

##### 学习方法与官方工具清单
先提出可证伪问题，再决定在哪里抓。假学习是套一个 `http.request` 过滤看到请求就结束；应让客户端、中间点和服务端时钟尽量对齐，解释一次缺失是因为缓冲丢包、未嗅探路径还是确实没发。
- **Wireshark 官方显示过滤与 TLS 文档**：保存原始 pcap，再复制过滤视图；密钥日志只限测试样本，不收集他人会话。
- **tshark/tcpdump 官方资料**：命令行捕获设置 snaplen、环形文件与时间戳，限制接口和端口。
- **Zeek 官方日志**：从自有流量提取连接、DNS、HTTP 元数据，理解字段与解密无关。
- **NTP/主机日志与证据哈希**：时间偏差会改变因果顺序；交付前记录权限、采集人与 SHA-256。

##### 最小实践闭环：一次测试下载中断
- 在本地实验网络让服务端间歇延迟，客户端连接自有测试站点。 中途在某网卡抓包，限制容量，同时记录客户端与服务端日志。 从 DNS、握手、请求、响应、重传和 TCP 关闭逐步验证中断层；故意在抓包点丢失一段，与完整记录对照，不把缺失当异常。
- 完成证据包括 pcap 哈希、时间偏差、过滤命令、成功/失败请求、重传与 RTT、排除 TLS 或 DNS 假设、只含测试载荷的脱敏副本及结论置信度。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点

1. **先鸟瞰，再下钻**：先跑 `capinfos`、`Protocol Hierarchy`、`Conversations` 与 `tshark` 扫全量 DNS/SNI，再用精准过滤器定位少数可疑流。
2. **生产 `tcpdump` 固定携带安全选项**：`-nn -s 0` 配合 `-c` 或 `-C/-W` 磁盘上限与 `not port 22` 排除规则，抓完即停。
3. **排障优先看 `tcp.analysis.flags` 与 `tls.alert_message`**：TCP 性能瓶颈与 TLS 握手失败原因大多直接明文标注在协议告警字段中。

### 二、新人常见失误与排障顺序

| 现象 | 常见真因 | 排查顺序 |
| :--- | :--- | :--- |
| 抓包瞬间吃满服务器磁盘 | 未加过滤条件与 `-C/-W`/`-c` 上限 | 立刻 `Ctrl+C` 或 `pkill -INT tcpdump` → 移走/清理临时大 pcap → 核查业务服务恢复 |
| 过滤后界面一片空白 | 混用 BPF 与 Display Filter 或大小写错误 | 检查输入框底色是否绿色 → 右键详情字段 `Apply as Filter` |
| 看不到本机 `127.0.0.1` 流量 | 选错物理网卡 | 切换到 Loopback 回环接口重新捕获 |
| 导出文件打开提示损坏 | 抓包丢包或 `tcpdump` 截断了包长 | 核查 `capinfos` 与 `Expert Info` 是否有缺失分段，重抓时加 `-s 0` |

### 三、随身工具箱

`Wireshark` · `tshark` · `capinfos` / `editcap` · `tcpdump` · `Zeek` · `Suricata` · `VS Code`

> **标准工作流口诀**：留哈希验 `capinfos` → 统计会话定范围 → DNS/SNI 扫外连 → `Follow Stream` / `Export Objects` 验真相 → 输出 UTC 时间线与防御规则。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`TCP`** | Transmission Control Protocol | 可靠传输协议：先握手、丢包重传，适合网页和文件 |
| **`TLS`** | Transport Layer Security | 传输层安全加密协议，给网络连接上锁（SSL 的现代版） |
| **`DNS`** | Domain Name System | 域名系统（互联网电话本）：把网址翻译成 IP 地址 |
| **`HTTP`** | HyperText Transfer Protocol | 网页明文传输协议，浏览器和服务器沟通的基础规则 |
| **`HTTPS`** | HTTP Secure | 加了 TLS 锁的加密网页协议，防窃听防篡改 |
| **`UDP`** | User Datagram Protocol | 快速无连接协议：低延迟不保必达，适合音视频和游戏 |
| **`SHA256`** | Secure Hash Algorithm 256-bit | 安全哈希指纹算法，核对下载文件完整性 |
| **`ICMP`** | Internet Control Message Protocol | 网络诊断控制协议，`ping` 命令靠它探活 |
| **`SSH`** | Secure Shell | 加密远程登录协议，运维安全连进 Linux 服务器敲命令 |
| **`SDK`** | Software Development Kit | 软件开发工具包：打包好可直接调用的代码库与文档 |
| **`RTT`** | Round-Trip Time | 往返耗时：请求从发出到收到回复的毫秒数 |
| **`ARP`** | Address Resolution Protocol | 局域网里查询某个 IP 对应网卡硬件地址的协议 |
| **`NAT`** | Network Address Translation | 网络地址转换：让多台设备共用一个公网 IP 上网 |
| **`MTU`** | Maximum Transmission Unit | 单个网络包最大字节数，设错会导致打不开网页或断流 |


### 精通级毕业验收项目与交付标准（网络抓包与流量取证实战：Wireshark / TCP-IP / HTTP / TLS / PCAP）

- **综合实战任务**：仅在授权样本/自有程序上完成「静态结构梳理 → 动态/流量取证 → 防护加固建议」闭环。核心检验术语：`TCP`、`TLS`、`DNS`、`HTTP`。
- **安全与边界红线**：严格遵守授权范围与离线隔离分析，禁作外挂或破解商业软件。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 结论必须有地址、字节、报文或日志证据支撑，区分事实与推断 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 凭工具猜结果就下结论，跳过哈希保全与环境隔离 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
