# 零信任内网组网与远程安全访问实战：WireGuard、Tailscale、IPv6、ACL 与合规基线（24 课 + 3 附录）


> **合规与安全红线**：本课程所有组网、隧道、ACL 与防火墙配置仅限自有或经明确书面授权的家庭/企业合法内网管理；严禁用于绕过企业安全审计策略、非法跨境接入或未授权渗透。客户端参数与协议版本细节以 WireGuard / Tailscale / Headscale 官方最新文档为准。

> **课程衔接**：底层抓包与取证衔接 [Wireshark 网络抓包与流量分析](../wireshark-network-forensics-course/网络抓包与流量取证实战_Wireshark_PCAP教程.html)；物联网与安防内网隔离衔接 [全屋智能 HA·Node-RED](../smarthome-ha-esphome-nodered-course/全屋智能与低代码IoT中枢_HomeAssistant_ESPHome_NodeRED与Matter实战教程.html) 与 [安防监控 RTSP/ONVIF](../iot-nvr-rtsp-onvif-frigate-course/物联网安防监控与视频接入实战_RTSP_ONVIF_GB28181与Frigate教程.html)。

## 地基准备：配置目录、工具链与核心术语表

### 典型零信任组网与防火墙配置目录

```text
zerotrust-net/
├── wireguard/
│   ├── wg0.hub.conf.example    # 中心节点配置模板（私钥仅放远端 /etc/wireguard/，禁止入库）
│   └── peer-laptop.conf.example# 客户端配置模板
├── tailscale/
│   └── policy.hujson           # 最小权限 ACL 标签策略文件（Git 审计变更）
├── firewall/
│   ├── nftables.conf           # IPv4/IPv6 双栈默认拒入 + 保留 ICMPv6 规则
│   └── sysctl-forward.conf     # 开启内核转发参数
└── runbooks/
    ├── lost-device.md          # 丢失手机/员工离职应急吊销清单
    └── vlan-matrix.md          # 主网/IoT/访客三网段隔离矩阵
```

### 主流开发工具与官方客户端

| 工具 | 适用场景 | 安全用法 |
| --- | --- | --- |
| **VS Code** | 编辑 `wg0.conf`、`policy.hujson`、`nftables.conf` 与 YAML | 勿用系统记事本编辑（防止 BOM/CRLF 导致 Linux 服务解析失败） |
| **WireGuard 官方客户端** | Win / macOS / Linux / iOS / Android 点对点加密隧道 | 仅从官方渠道下载，私钥本机生成，避免第三方网页生成器 |
| **Tailscale / Headscale** | 自动 NAT 穿透、身份认证与 ACL 网格组网 | 启用多因素认证（MFA）与密钥过期策略 |
| **`ss -tulpn` / `wg show` / `nft`** | 审计本机监听端口、隧道握手时间与防火墙策略 | 每次变更配置后必跑核验 |

### 核心术语对照表

| 术语 | 大白话定义 | 关键特征 |
| --- | --- | --- |
| **零信任（Zero Trust）** | 不因设备在局域网内就默认信任，每次访问都验身份与权限 | 最小权限 + 持续审计 + 加密传输 |
| **控制平面 vs 数据平面** | 控制平面分发公钥与策略；数据平面直传真实加密业务流量 | Headscale 只做控制面，数据端到端加密 |
| **CGNAT** | 运营商将多户家庭共享在同一公网 IPv4 后的大内网 | 地址段 `100.64.0.0/10`，传统端口映射失效 |
| **MTU（最大传输单元）** | 单次网络包可承载的最大字节数 | 隧道封装占用头开销，常需调至 `1380–1420` |
| **Subnet Router（子网路由）** | 替身后无法装客户端的老设备（IPC/PLC）代理内网路由 | 需配合 ACL 精准限制目标 IP 与端口 |
| **ULA（IPv6 唯一本地地址）** | 类似 IPv4 私网的 IPv6 地址（`fc00::/7`，常用 `fd00::/8`） | 稳定不随宽带重拨变化 |

---

## 阶段一：告别“公网映射端口”时代（第 1–5 课）

### 第 1 课 `【零基础必修】` 为什么“在路由器开个端口转发”是最危险的偷懒？

将内网 `22 / 3389 / 554 / 8123 / 1880 / 502` 直接映射到公网后，全球自动化扫描器可在数分钟内发现暴露端口并启动弱口令爆破与已知漏洞利用。零信任的核心原则是：**不暴露业务端口、先验证身份与设备状态、按最小权限放行并全程端到端加密**。

先打开下面这个 **100% 离线 WireGuard 配置模板、CIDR 计算与暴露面自检工具**：

<!-- WIDGET:zerotrust_subnet_acl_lab -->

**实操**：切到上方工具第 3 个 Tab「公网暴露面安全自检」，逐条核对 4 项红线。

#### 零信任组网架构与主流方案定位对照

```text
远程终端 (笔记本/手机) ──► 身份认证 (OIDC/Passkey + 设备健康) ──► ACL 最小权限策略
                                                                    │
                                                                    ▼
                                               WireGuard 加密隧道 (Curve25519 / ChaCha20) ──► 目标内网服务
```

| 方案 | 典型定位 | 特点 |
| --- | --- | --- |
| WireGuard（原生） | 自建高性能点对点/枢纽 VPN | 内核态、代码精简、配置直接 |
| Tailscale / Headscale | 自动 NAT 穿透与 ACL 网格组网 | 开箱即用、支持 SSO 与动态密钥轮换 |
| 传统 IPsec / OpenVPN | 存量政企边界 VPN | 兼容旧硬件、配置较繁琐 |

### 第 2 课 `【零基础必修】` 传统 VPN vs WireGuard vs Tailscale 怎么选？

| 方案 | 性能与复杂度 | NAT 穿透/部署难度 | 最适合场景 |
| --- | :---: | :---: | :--- |
| **传统 OpenVPN / IPsec** | 相对较重、证书与参数繁琐 | 需公网 IP 与复杂策略配置 | 存量老硬件路由器与政企边界兼容 |
| **原生 WireGuard** | 内核态极轻量、延迟低 | 至少一端需公网可达 UDP 端点 | 拥有云服务器或公网 IP 的极简自建组网 |
| **Tailscale / Headscale** | 基于 WireGuard 数据面 | 自动 NAT 打洞 + 中继 DERP + SSO/ACL | 个人/小团队远程管理 NAS、监控与网关 |

**实操**：对照自身网络条件（有无公网 IP、是否需要多人分级权限、是否要求私有化控制面）写出选型理由。

### 第 3 课 `【核心必学】` 一眼看懂公网 IP、私网 RFC1918 与 CGNAT

| 地址段 | 类型 | 可否公网直接路由 | 组网避坑提示 |
| --- | --- | :---: | --- |
| `10.0.0.0/8` | RFC1918 私网 | 否 | 隧道推荐选冷门子网如 `10.88.0.0/24` |
| `172.16.0.0/12` | RFC1918 私网 | 否 | 避开 Docker 默认常用 `172.17.0.0/16` |
| `192.168.0.0/16` | RFC1918 私网 | 否 | 极易与家庭/酒店/公司 `192.168.1.0/24` 撞段 |
| `100.64.0.0/10` | RFC6598 CGNAT | 否 | 运营商大内网（Tailscale 亦使用该段做虚拟网） |

- **常用 CIDR 容量速算**：

| 前缀 | 子网掩码 | 总 IP 数 | 可用主机数（减网络/广播） |
| --- | --- | --- | --- |
| `/24` | `255.255.255.0` | 256 | 254 |
| `/26` | `255.255.255.192` | 64 | 62 |
| `/28` | `255.255.255.240` | 16 | 14 |
| `/30` | `255.255.255.252` | 4 | 2（点对点链路） |
| `/32` | `255.255.255.255` | 1 | 1（单台设备路由） |

**实操**：使用顶部工具第 2 个 Tab 复核 `/24` 与 `/28` 的可用地址区间。

### 第 4 课 `【核心必学】` Split Tunnel（分流）vs Full Tunnel（全局）

`AllowedIPs` 同时决定两件事：**出站哪些目标 IP 送进隧道**，以及**入站允许哪些源 IP 从该 Peer 进来**（Cryptokey Routing）。

| 模式 | `AllowedIPs` 示例 | 流量路径 | 适用场景 |
| --- | --- | --- | --- |
| **Split Tunnel（按需分流）** | `10.88.0.0/24, 192.168.30.0/24` | 日常上网走本地宽带，仅内网段进隧道 | 办公、看监控、省服务器带宽 |
| **Full Tunnel（全局）** | `0.0.0.0/0, ::/0` | 全部公网与内网流量经信任出口转发 | 公共不可信 Wi-Fi 防窃听 |

**实操**：在工具第 1 个 Tab 切换两种 `AllowedIPs` 模式，观察客户端配置文件变化。

### 第 5 课 `【核心必学】` 密钥安全铁律：非对称公私钥永远分开

WireGuard 无传统账号密码，采用 **Curve25519** 公私钥对与可选 **PresharedKey（PSK）** 对称预共享密钥。

```bash
# 仅在各自目标设备上本地生成，先收紧默认权限掩码 umask 077
umask 077
wg genkey | tee private.key | wg pubkey > public.key
wg genpsk > preshared.key
ls -l private.key public.key preshared.key  # 确认私钥为 -rw------- (600)
```

- **典型错误 vs 正确做法**：

| 典型错误 | 正确做法 |
| --- | --- |
| 在服务端统一生成所有客户端私钥再微信群发 | 每台客户端本机生成私钥，只把 `public.key` 提交给管理员配置 `[Peer]` |
| 把真实 `wg0.conf` 提交进 Git 仓库 | 仓库仅存 `.example` 占位模板，真实私钥权限 `chmod 600` 存本机 `/etc/wireguard/` |

**实操**：核对一条 `[Peer]` 段落里绝对不应出现的字段名（答案：`PrivateKey`）。

---

## 阶段二：WireGuard 与 Tailscale 实战落地（第 6–11 课）

### 第 6 课 `【核心必学】` WireGuard 握手与“隐身术（Stealth）”

WireGuard 仅监听单一 **UDP** 端口（常见 `51820`）。协议采用 Noise_IK 握手且**静默丢包**：没有匹配合法公钥的未认证包不会收到任何拒绝响应，端口扫描器难以区分其与未开放端口。

- **保活机制**：处于家用 NAT 后面的客户端必须配置 `PersistentKeepalive = 25`，每 25 秒发一次轻量保活包，防止路由器回收 UDP NAT 映射表项导致服务端无法主动连回客户端。

**实操**：解释为什么拥有公网固定 IP 的 Hub 服务端通常无需填写 `PersistentKeepalive`，而手机客户端需要填写。

### 第 7 课 `【核心必学】` 用 Linux 搭建中心 Hub 节点（开启转发与防火墙）
#### 核心内容

**一句话：用 Linux 搭建中心 Hub 节点（开启转发与防火墙）。**

```ini
# /etc/wireguard/wg0.conf（Hub 节点示例，注意替换尖括号占位符）
[Interface]
Address = 10.88.0.1/24
ListenPort = 51820
PrivateKey = <HUB_PRIVATE_KEY_STAY_LOCAL>
MTU = 1420

[Peer]
# 笔记本客户端
PublicKey = <LAPTOP_PUBLIC_KEY>
PresharedKey = <OPTIONAL_PSK>
AllowedIPs = 10.88.0.2/32
```

```bash
# 开启 IPv4 内核转发（持久化写入 /etc/sysctl.d/99-wg.conf）
echo "net.ipv4.ip_forward = 1" | sudo tee /etc/sysctl.d/99-wg.conf
sudo sysctl --system

# 启动并设置开机自启，查看握手状态
sudo chmod 600 /etc/wireguard/wg0.conf
sudo systemctl enable --now wg-quick@wg0
sudo wg show
```

- **对应客户端配置文件示例（`peer-laptop.conf.example`）**：

```ini
[Interface]
PrivateKey = <LAPTOP_PRIVATE_KEY_STAY_LOCAL>
Address = 10.88.0.2/32
DNS = 10.88.0.1
MTU = 1420

[Peer]
PublicKey = <HUB_PUBLIC_KEY>
PresharedKey = <OPTIONAL_PSK>
Endpoint = vpn.example.com:51820
# Split Tunnel：仅内网流量进隧道（需全局保护时改 0.0.0.0/0, ::/0）
AllowedIPs = 10.88.0.0/24, 192.168.30.0/24
PersistentKeepalive = 25
```

- **NAT 伪装（Masquerade）vs 纯路由（Static Route）对比**：

| 方案 | 实现方式 | 优点 | 局限 |
| --- | --- | --- | --- |
| **NAT 伪装（`PostUp` 加 `MASQUERADE`）** | 隧道流量经 Hub/Subnet Router 转换源 IP | 后端老设备无需配回程静态路由，开箱即通 | 目标设备日志只能看到路由器 IP，不利精细审计 |
| **纯路由** | 在主路由器添加 `10.88.0.0/24 -> Hub LAN IP` 静态路由 | 保留真实客户端虚拟 IP，便于 ACL 与审计 | 需要管理内网主路由且防非对称路由 |

- **MTU 黑洞排障**：若 `ping` 小包正常但网页、SSH 大段输出或 SCP 传文件卡死，通常是外层封装导致包长超过路径 MTU 且 ICMP 分片提示被丢弃。以太网先试 `MTU = 1420`，PPPoE 宽带或蜂窝网络降至 `1380` 或 `1360` 验证。

- **关键 `wg0.conf` 字段速查**：

| 字段 | 所在段 | 含义与常见误区 |
| --- | :---: | --- |
| `PrivateKey` | `[Interface]` | 本机私钥，仅存本地，严禁发给对端或入库 |
| `Address` | `[Interface]` | 本机隧道虚拟 IP（Hub 用 `/24`，客户端常用 `/32`） |
| `ListenPort` | `[Interface]` | UDP 监听端口（客户端一般可省略，由系统随机分配） |
| `MTU` | `[Interface]` | 隧道最大传输单元，遇大包卡顿降至 `1420/1380/1360` |
| `PublicKey` | `[Peer]` | 对端公钥（不是本机公钥） |
| `AllowedIPs` | `[Peer]` | 既决定路由哪些目标 IP 进隧道，也校验对端源 IP 合法性 |
| `Endpoint` | `[Peer]` | 对端公网 `域名/IP:端口`（客户端填 Hub 地址） |
| `PersistentKeepalive` | `[Peer]` | NAT 后客户端建议设 `25` 秒保活映射洞口 |

#### 核查与边界

- **实操**：区分 `wg show` 输出中 `latest handshake` 为空与显示几秒前各自代表的含义。
### 第 8 课 `【核心必学】` 子网路由（Subnet Router）：不用给每台摄像头装客户端

老旧 IPC 摄像机、工业 PLC 与电表网关无法运行 WireGuard/Tailscale。在同网段的一台 Linux 主机（软路由/NAS/微型主机）上部署 **Subnet Router** 即可按需代理访问身后子网：

```text
手机 (Tailscale) ──[加密隧道]──► 家庭 Subnet Router (启用转发) ──[受 ACL 放行]──► VLAN 30 IPC/HA
```

- **部署注意**：在 Tailscale 中启用 `--advertise-routes=192.168.30.0/24` 后，还须在控制面后台批准路由并在 ACL 中限制只开放特定目标端口（如 `8123` / `8889`），避免将整个内网全端口对所有成员敞开。

```bash
# Linux Subnet Router 开启双栈转发与 Tailscale 路由通告示例
printf "net.ipv4.ip_forward = 1\nnet.ipv6.conf.all.forwarding = 1\n" | sudo tee /etc/sysctl.d/99-tailscale.conf
sudo sysctl -p /etc/sysctl.d/99-tailscale.conf
sudo tailscale up --advertise-routes=192.168.30.0/24 --snat-subnet-routes=true
```

> 性能提示：Linux 较新内核在充当高吞吐 Subnet Router 时，按官方指南可评估开启网卡 `rx-udp-gro-forwarding` 卸载以提升转发速度（具体命令以 Tailscale 官方 Linux 文档为准）。

**实操**：说明为什么通常不应把家庭路由器自身已有的默认管理后台端口 `80/443/22` 随子网路由一起放给普通家人账号。

### 第 9 课 `【核心必学】` Tailscale ACL 策略：最小权限 JSON 控制谁能连谁

将全员与物联网设备放入同一扁平虚拟网且无 ACL，相当于把访客电脑与生产数据库接在同一台无隔离交换机上。应使用标签（`tag:*`）与分组（`group:*`）编写最小权限策略：

```json
{
  "tagOwners": {
    "tag:ha": ["group:admins"],
    "tag:nvr": ["group:admins"],
    "tag:plc-gw": ["group:admins"]
  },
  "acls": [
    { "action": "accept", "src": ["group:admins"], "dst": ["tag:nvr:8889", "tag:ha:8123"] },
    { "action": "accept", "src": ["group:family"], "dst": ["tag:ha:8123"] },
    { "action": "accept", "src": ["group:ops"], "dst": ["tag:plc-gw:4840"] }
  ]
}
```

- 策略采用默认拒绝原则：未显式 `accept` 的流量全部丢弃。家人账号只能访问 `HA` 的 `8123`，运维组只能访问网关的 `4840`，均无法触及 `SSH 22`。

**实操**：在上方策略中补充一条只允许 `group:admins` 从隧道访问 `tag:nvr` 的 `22` 端口规则。

### 第 10 课 `【进阶精通】` 开源自托管 Headscale（掌控自己的控制平面）

当组织要求**信令控制平面完全私有化**时，可采用开源 **Headscale** 替代官方云端控制面：

```text
           [Headscale 控制平面]（仅交换公钥、节点列表、ACL；走 HTTPS 反代）
                  ▲          ▲
           注册与策略        注册与策略
                  │          │
[笔记本] ◄════════╧══════════╧════════► [办公室网关]
           端到端 WireGuard 加密数据平面（不经控制面解密）
```

- **运维底线**：控制面暴露须使用有效 HTTPS 证书反向代理；定期离线备份 Headscale 数据库与密钥；将版本更新纳入变更评审（具体 CLI 语法以 Headscale 官方发布说明为准）。

- **Headscale 自托管最小上线核查清单**：

| 检查项 | 核心要求 | 风险提示 |
| --- | --- | --- |
| `server_url` | 固定为带有效 TLS 证书的 `https://` 域名 | 明文 HTTP 会导致控制信令遭中间人篡改 |
| 数据库备份 | 定时离线备份 SQLite/PostgreSQL 数据与噪声密钥 | 控制面丢失后全量节点需重新注册配网 |
| 反向代理 | 支持 WebSocket 长连接转发与合理请求速率限制 | 未透传 Upgrade 头会导致节点持续重连掉线 |
| 访问权限 | 管理 CLI/API 端口仅绑定 `127.0.0.1` 或运维隧道 | 避免 API Key 接口直接暴露公网 |

**实操**：解释控制平面短暂宕机时，已经完成握手的端到端 WireGuard 流量是否立刻中断。

### 第 11 课 `【进阶精通】` 吊销丢失设备与密钥轮换

设备遗失或人员离职时按以下顺序处置：
1. 在控制面（Tailscale/Headscale）立即 `Expire / Remove` 该节点，或从 WireGuard Hub 删除对应 `[Peer]` 并热重载（`wg syncconf`）；
2. 在 SSH、NAS、HA 等应用层同步吊销有效会话与令牌，修改高权限账号密码；
3. 核查近 24 小时连接与登录审计日志确认无异常横向访问。
- **定期轮换**：关键服务器节点开启密钥有效期（避免永不过期），按制度轮换 PresharedKey 与管理凭据。

**实操**：检查 `wg syncconf wg0 <(wg-quick strip wg0)` 相比直接重启服务 `systemctl restart wg-quick@wg0` 的优势（不打断其他正常 Peer 的活跃会话）。

---

## 阶段三：IPv6 双栈与致命防火墙误区（第 12–16 课）

### 第 12 课 `【零基础必修】` IPv6 为什么来了？再也不缺公网地址，但也更危险
**一句话：IPv6 为什么来了？再也不缺公网地址，但也更危险。**

宽带运营商常下发 `/56` 或 `/60` 公网 IPv6 前缀，内网每台电脑、NAS 与物联网设备均可获得全球单播公网地址。这消除了传统 NAT 的“天然遮蔽”，若光猫或路由器关闭了 **IPv6 防火墙**，原本只在局域网监听的 `::` 服务会直接暴露给公网。

**实操**：核查家庭路由器管理页中「IPv6 防火墙 / SPI 状态检测」是否处于开启状态。

- IPv6 有 128 位地址空间，常见表示是 8 组十六进制，省略前导零和连续零段；`::1` 是回环，`fe80::/10` 是链路本地，`ff00::/8` 是组播，`2000::/3` 是目前常用的全球单播范围。
- 它取消了传统 IPv4 NAT 依赖，主机更容易拥有可路由地址，这不等于“更危险”，但意味着“内网天然隔离”的假设不再成立：每个暴露的地址和服务都必须有防火墙、访问控制和补丁策略。 SLAAC 路由器通告和 DHCPv6 会影响地址与默认路由，不能只在内网口开 RA 却在未知网络自动接受。

- 排查命令：`ip -6 addr`、`ip -6 route`、`ip -6 neigh`、`ping -6`/`ping6`、`ss -6 -lntup` 查看监听、`nft list ruleset` 或 `ip6tables -S` 看规则。
- 安全基线包括：默认拒绝入站、只放行必要端口、阻止外部 RA、对路由通告做 RA Guard、关闭不必要的 IPv6 隧道/转发、限制链路本地访问、记录地址分配与变更。 双栈环境中要用 IPv6 重新验证防火墙，因为很多规则只写了 IPv4。
- 验收产出是一张地址规划/规则表和一个从外到内的端口扫描/放行测试；错误做法是“以为没开 IPv6”就把主机暴露在可路由地址上，或简单照抄 IPv4 规则却漏掉 ICMPv6 必要的发现/差错消息。
### 第 13 课 `【核心必学】` 读懂 IPv6 常见地址前缀

| 前缀 | 类型 | 作用范围 | 识别提示 |
| --- | --- | --- | --- |
| `::1/128` | 本机回环 | 仅本机内部 | 等效 IPv4 的 `127.0.0.1` |
| `fe80::/10` | 链路本地地址 | 仅当前二层局域网 | 不可跨路由器路由 |
| `fc00::/7`（常用 `fd00::/8`） | 唯一本地地址 ULA | 内网私有互访 | 类似 `10.x.x.x`，地址固定不受重拨影响 |
| `2000::/3` | 全球单播公网地址 | 全球互联网可达 | 如 `240e:` / `2408:` / `2409:` 等运营商公网段 |

**实操**：判断一段形如 `fd12:3456:789a::1` 的地址属于公网地址还是内网 ULA 地址。

### 第 14 课 `【核心必学】` IPv6 防火墙黄金配置原则

1. **默认入站策略为 `DROP / REJECT`**，仅放行已建立连接的回包（`established, related`）；
2. **必须保留必要 ICMPv6**：IPv6 的邻居发现（NDP，替代 ARP）、路由器通告（RA）与路径 MTU 探测（PMTUD）全依赖 ICMPv6，全禁 ICMPv6 会直接断网；
3. 若确需自建远程入口，仅放行 WireGuard 单一 UDP 端口。

```text
# /etc/nftables.conf 核心规则片段（IPv4/IPv6 双栈主机兜底）
table inet filter {
  chain input {
    type filter hook input priority 0; policy drop;
    iif "lo" accept
    ct state invalid drop
    ct state established,related accept
    # 精细保留必要 ICMPv6（NDP 邻居发现 / RA / 路径 MTU 探测 / ping）
    ip6 nexthdr ipv6-icmp icmpv6 type {
      destination-unreachable, packet-too-big, time-exceeded,
      parameter-problem, echo-request, nd-router-advert,
      nd-neighbor-solicit, nd-neighbor-advert
    } accept
    ip protocol icmp icmp type { echo-request, destination-unreachable, time-exceeded } accept
    udp dport 51820 accept            # 仅自建 WireGuard Hub 需要
    iifname "wg0" tcp dport 22 accept # SSH 仅允许从隧道进入
  }
}
```

- **配置校验与原子加载**：`sudo nft -c -f /etc/nftables.conf`（仅校验语法，不立即生效），确认无误后再 `sudo nft -f /etc/nftables.conf`。

**实操**：指出在规则表中把 `ip6 nexthdr ipv6-icmp accept` 删除后会导致哪两项核心功能异常。

### 第 15 课 `【核心必学】` IPv4/IPv6 双栈 DDNS 与隐私临时地址

家用公网 IPv6 前缀常在重拨或租期刷新后变化，可通过 **DDNS** 自动更新域名 `AAAA` 记录供客户端寻址，避免将易变 IP 写死在配置文件里。同时需区分：
- **出站隐私扩展临时地址**：系统定期更换临时后缀防跨站追踪；
- **服务端稳定地址**：提供 WireGuard 等接入服务的主机应使用稳定接口标识（或通过 DDNS 脚本精准上报真实全球单播地址，勿误上报 `fe80::` 或 `fd00::`）。

**实操**：说明为什么 `AAAA` 记录指向 `fe80::` 地址时外网手机绝对无法连回。

### 第 16 课 `【进阶精通】` 用防火墙 `ufw / nftables` 实现主机级纵深兜底

即使边界路由器误配置，服务器本机仍应启用主机防火墙，将管理端口隐藏在隧道接口内：

```bash
# ufw 基础兜底流程（务必先在控制台确认放行当前管理通道再 enable！）
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow in on wg0 to any port 22 proto tcp
# 如为自建 WireGuard Hub：
sudo ufw allow 51820/udp
sudo ufw enable
sudo ufw status verbose
```

- **防锁死铁律**：远程修改防火墙前，先保留带外控制台（VNC/IPMI）或使用 `at` 定时任务在 5 分钟后自动回滚防火墙，验证新连接畅通后再取消回滚。

**实操**：列举使用 `ufw` 前将公网 `22` 端口直接 `deny` 却忘了放行 `wg0` 接口的后果与急救途径。

---

## 阶段四：零信任架构与企业合规基线（第 17–24 课）

### 第 17 课 `【核心必学】` 零信任四大支柱（NIST SP 800-207 简明版）

| 支柱 | 含义 | 落地动作 |
| --- | --- | --- |
| **永不默认信任** | 不以物理网口或办公室 Wi-Fi 位置授予权限 | 内网服务同样启用身份认证与 TLS |
| **身份驱动（Identity-Aware）** | 以人员身份与设备证书为准入主体 | OIDC/SSO + MFA + 设备健康状态 |
| **最小权限动态授权** | 只授予当前任务所需目标服务与端口 | ACL 按 `group/tag:port` 精确放行 |
| **持续验证与审计** | 记录每次连接与权限变更 | 集中日志、异常告警、定期权限复核 |

**实操**：对比「城堡护城河模式」与「零信任逐房间门禁模式」在单台办公电脑中毒后的横向扩散差异。

### 第 18 课 `【核心必学】` Cloudflare Tunnel / 反向代理零入站概念

对外提供合法 Web 应用时，可由内网主机主动向边缘网关建立加密出站隧道（如自建 WireGuard + Nginx 或受控 Zero Trust Tunnel），实现路由器**零入站开放端口**。

- **安全边界**：绝不可把无强认证的内部管理界面（如 Home Assistant、数据库 Web UI、Node-RED）直接经公网隧道裸露；必须前置 SSO + MFA 登录验证，或干脆保持仅在私有 Tailscale/WireGuard 网内访问。

**实操**：对比「仅 Tailscale 私有访问」与「公网反向代理 + SSO/MFA」各自的暴露面与适用对象。

### 第 19 课 `【核心必学】` 企业常见安全合规认知：ISO 27001 vs SOC 2 vs 等保 2.0

*（以下仅为通识框架科普，具体适用等级、测评要求与法律义务以持证机构与最新法规为准）*

| 框架 | 适用范围 | 核心关注点 |
| --- | --- | --- |
| **ISO/IEC 27001** | 国际通用信息安全管理体系（ISMS） | 风险评估、制度建设与 PDCA 持续改进 |
| **SOC 2（Type I / II）** | 北美 SaaS 常见第三方审计报告 | Type I 看某时点设计，Type II 看一段时间内的持续执行证据 |
| **等保 2.0** | 中国内地网络安全等级保护 | 按业务重要程度分级（1–5 级）落实安全技术与管理要求 |

**实操**：列举 3 类日常工程动作可以直接成为合规审计证据（如 ACL Git PR 审批记录、离职吊销工单、备份恢复演练日志）。

### 第 20 课 `【进阶精通】` 最小权限与堡垒机（SSH 审计与短期证书）

多人维护服务器群时应避免共享同一把永不过期的 `root` 私钥。规范实践：
- 在 `/etc/ssh/sshd_config` 禁用 root 直登与密码爆破：`PermitRootLogin no`、`PasswordAuthentication no`；
- 进阶采用 **SSH CA 短期用户证书**（如有效期 8 小时）配合普通账号 `sudo` 与操作审计留痕，员工离职后无需逐台清理 `authorized_keys`。

```text
[管理员/员工] ──► SSO + MFA 申请 ──► [SSH CA 签发短期证书 (TTL 8h)]
                                              │
                                              ▼
                                      目标服务器 (仅信任 CA 公钥)
                                              │ 校验有效期 + 原则用户名 + 审计会话
                                              ▼
                                      到期自动失效，零孤儿私钥残留
```

```bash
# 查看服务器当前生效的 sshd 配置项（排查冲突 Include 文件）
sudo sshd -t && sudo sshd -T | grep -E "permitrootlogin|passwordauthentication|pubkeyauthentication"
```

**实操**：核查修改 `sshd_config` 后先运行 `sudo sshd -t` 校验语法再重载服务的原因。

### 第 21 课 `【进阶精通】` 家庭/工作室三网段划分实战（主网 / IoT / 访客）

```text
[VLAN 10 信任主网]  手机 / 电脑 / NAS
        │  ▲
     允许主动发起   禁止反向主动发起
        ▼  ✕
[VLAN 30 IoT/监控]  摄像机 / 开关 / 传感器（监控默认阻断直出公网）

[VLAN 40 访客 Wi-Fi] 仅放行公网 DNS/HTTPS，禁止互访与访问 VLAN 10/30
```

- **三网段防火墙放行矩阵（规则自上而下匹配）**：

| 源网段 | 目标网段 | 协议/端口 | 动作 | 说明 |
| --- | --- | --- | :---: | --- |
| 任意 | 任意 | `established,related` | `ACCEPT` | 允许合法主动连接的回包返回 |
| `VLAN 10（主网）` | `VLAN 30（IoT）` | 全部或指定（如 `8123/554`） | `ACCEPT` | 手机/NAS 主动管理设备与拉流 |
| `VLAN 30（IoT）` | `VLAN 10（主网）` | 全部 | `DROP` | 防止被攻陷摄像头横向攻击电脑/NAS |
| `VLAN 30（监控）` | `WAN 公网` | 全部 | `DROP` | 本地 NVR 录像无需摄像头直连公网 |
| `VLAN 40（访客）` | `VLAN 10 / 30` | 全部 | `DROP` | 访客严格隔离，仅通外网 |

- **丢手机/成员离职应急检查表（建议打印或离线存档）**：
  1. 立刻在 Tailscale/Headscale 后台 `Expire/Remove` 节点，或从 Hub 移出 `[Peer]` 并执行 `wg syncconf`；
  2. 立即吊销对应的云端 SSO 会话、SSH 证书、HA 长期令牌与数据库账号；
  3. 导出过去 24–72 小时防火墙、SSH 与控制面审计日志排查异常来源 IP 与访问目标；
  4. 若设备含本地磁盘或导出过 `.conf` 备份，启动对应 MDM 远程擦除并评估是否轮换 `PresharedKey`。

**实操**：为「NAS 需要主动拉取 VLAN 30 摄像机 RTSP 流」与「摄像机被攻陷后尝试扫描 NAS 的 `445` 端口」标注放行或拒绝。

### 第 22 课 `【核心必学】` DNS 安全：内网解析与防 DNS 泄露

利用内网私有 DNS（如 CoreDNS、路由器本地解析或 Tailscale MagicDNS）将 `10.88.0.x` 映射为易读域名（如 `ha.home.internal`）。
- **防泄露习惯**：不得将真实内网拓扑域名与私网 IP 写入公网权威 DNS；在公共 Wi-Fi 使用全局隧道时同步将 DNS 服务器指向隧道内解析器，避免 DNS 查询明文泄漏给当地热点。

**实操**：说明为什么 `*.internal` 后缀比随意使用不存在的 `.com` 域名更安全合规。

### 第 23 课 `【进阶精通】` 自动化审计：用命令定期扫描自己有没有“漏口子”

```bash
# Linux 查看所有正在监听的 TCP/UDP 端口及对应进程
sudo ss -tulpn

# Windows PowerShell 查看监听端口与 PID
Get-NetTCPConnection -State Listen | Select-Object LocalAddress,LocalPort,OwningProcess | Sort-Object LocalPort
```

- **判读标准**：数据库（`3306/5432/6379`）、内部面板与调试接口应绑定 `127.0.0.1` 或隧道网卡 IP；发现绑定 `0.0.0.0` 或 `::` 时必须逐一核实防火墙是否已阻断公网入站，并定期检查路由器 UPnP 列表是否被恶意软件悄悄开洞。

**实操**：在自己电脑执行监听端口查看命令，区分 `127.0.0.1` 与 `0.0.0.0` / `::` 的可见范围差异。

### 第 24 课 `【精通实战】` 毕业实战：一套“零公网暴露端口”的远程管理蓝图

交付个人或小团队网络蓝图文档，包含以下 5 份最小核验件：
1. 三网段 VLAN 隔离拓扑与单向放行矩阵；
2. WireGuard / Tailscale 最小权限 ACL JSON 策略文件；
3. IPv4/IPv6 双栈防火墙规则（默认拒入、保留 ICMPv6、仅开放单一 VPN UDP 端口）；
4. 主机级 SSH 加固与 `ufw`/`nftables` 兜底检查清单；
5. 设备遗失与成员离职 3 步吊销应急卡。

**实操**：逐项核验文档是否满足「除加密隧道 UDP 端口（或零入站控制面）外，其余业务管理端口全部隐藏」。

---

> **配套实战工程**：[backend-auth-outbox-starter](../../projects/backend-auth-outbox-starter/README.md) 可直接运行。建议动手：为管理接口设计最小权限、隧道和可审计访问。


#### Lv1｜零基础最小版（Python 3.11+）

**做什么**：用配置审计器检查 WireGuard 隧道配置，确保管理服务不误把全网路由暴露给普通设备、私钥不是仓库占位符、IPv6 允许前缀处于预期范围。版本与配置字段以 WireGuard 官方当前文档为准。

```bash
mkdir -p zt-tunnel && cd zt-tunnel
python --version
cat > tunnel_audit.py <<'PY'
import ipaddress

def audit(peer: dict, allowed_v6: ipaddress.IPv6Network) -> list[str]:
    errors = []
    # 私钥只能来自受控文件；发现示例占位符或明显明文时必须拒绝上线
    if not peer.get("private_key_file", "").startswith("/etc/wireguard/"):
        errors.append("private_key_outside_controlled_path")
    # AllowedIPs 决定密钥持有者能访问的网段，不能用默认路由一把放行
    for cidr in peer.get("allowed_ips", []):
        network = ipaddress.ip_network(cidr)
        if network.is_global and str(network) != "0.0.0.0/0":
            continue
        if network.version == 6 and not network.subnet_of(allowed_v6):
            errors.append(f"ipv6_scope_violation:{network}")
        if str(network) == "0.0.0.0/0":
            errors.append("default_route_too_wide")
    # 管理口只应监听内网/VPN，不应绑定所有公网网卡
    if peer.get("listen", "").startswith("0.0.0.0:"):
        errors.append("management_listener_all_interfaces")
    return errors

corp_v6 = ipaddress.IPv6Network("fd12:3456:789a::/48")
peer = {
    "name": "field-laptop",
    "private_key_file": "/etc/wireguard/field.key",
    "allowed_ips": ["10.20.0.0/24", "fd12:3456:789a:10::/64"],
    "listen": "10.20.0.1:51820",
}
problems = audit(peer, corp_v6)
print("TUNNEL_AUDIT=PASS" if not problems else "\n".join(problems))
assert problems == []
PY
python tunnel_audit.py
```

预期输出：

```text
TUNNEL_AUDIT=PASS
```

**故意改错看坑**：把 `allowed_ips` 写成 `0.0.0.0/0`，会让该对端可借隧道访问所有可达网络。原因是密钥泄露时爆炸半径扩大到全网；修法：按职责拆分对端，只下发最小子网与必要服务，管理流量走独立对端/ACL。

#### Lv2｜进阶升级（正规大厂分层结构）

```text
zero-trust-access/
├── inventory/
│   ├── devices.yaml         # 设备身份、负责人、合规状态
│   └── services.yaml        # 服务端口、协议与最小权限
├── wireguard/
│   ├── server/              # 私有地址、路由与受控私钥
│   └── peers/               # 按角色生成最小 AllowedIPs
├── policy/
│   ├── acl.yaml             # 用户组 → 服务组白名单
│   └── ipv6-prefixes.yaml   # ULA 实际前缀与保留网段
├── scripts/firewall_plan.py # 计算放行规则并检测过宽 CIDR
├── audit/                   # 登录、配置变更与轮换证据
└── runbooks/                # 密钥吊销、失联与回滚
```

| 分层 | 职责 | 失败边界 |
| --- | --- | --- |
| `wireguard/peers/` | 按角色生成最小 AllowedIPs 与受控私钥 | 私钥入仓或 AllowedIPs 过宽即阻断 |
| `policy/acl.yaml` | 用户组到服务组白名单并约束 IPv6 前缀 | 出现 `0.0.0.0/0` 或未批准前缀即拒绝 |
| `scripts/firewall_plan.py` | 计算放行规则并检测过宽 CIDR | 未通过前缀校验不得下发防火墙 |

`scripts/firewall_plan.py` 在生成防火墙规则前拒绝过宽网段与非预期 IPv6 前缀，避免“临时放行”永久化：

```python
import ipaddress

def firewall_plan(requests: list[dict], approved_v6: str) -> list[str]:
    approved = ipaddress.IPv6Network(approved_v6)
    rules = []
    for request in requests:
        source = ipaddress.ip_network(request["source"])
        target = ipaddress.ip_network(request["target"])
        # 管理流量只允许来自明确的 VPN 管理网段，不放行公网源
        if request["service"] == "admin" and not source.subnet_of(
            ipaddress.ip_network("10.20.0.0/28")
        ):
            raise ValueError("admin source outside vpn admin pool")
        # IPv6 规则必须在批准的 ULA 前缀内，防止复制示例导致泄漏
        if target.version == 6 and not target.subnet_of(approved):
            raise ValueError("ipv6 target outside approved prefix")
        rules.append(f"{source}|{request['service']}|{target}|{request['proto']}")
    return rules

requests = [
    {"source": "10.20.0.0/28", "service": "admin", "target": "fd12:3456:789a:10::/64", "proto": "tcp/8443"},
    {"source": "10.20.0.0/24", "service": "https", "target": "fd12:3456:789a:20::/64", "proto": "tcp/443"},
]
rules = firewall_plan(requests, "fd12:3456:789a::/48")
assert len(rules) == 2
assert all("|" in row for row in rules)
print(f"FIREWALL_RULES={len(rules)} DEFAULT=DENY")
```

预期输出：

```text
FIREWALL_RULES=2 DEFAULT=DENY
```

#### Lv3｜准上线加固清单（Production Readiness Gate）

- [ ] **配置隔离**：私钥仅存受控主机/硬件密钥，文件和权限最小化；配置文件、Ansible Vault 或密钥中心按设备轮换，仓库不出现真实私钥。
- [ ] **可观测**：记录登录设备、隧道握手、路由生效、配置版本与吊销；`trace_id` 关联审计请求，日志不打印私钥、令牌和完整内网拓扑给无权人员。
- [ ] **稳定性**：隧道失联不自动扩大权限；服务有健康检查和重连上限；配置先 `wg-quick strip`/服务端预检，失败自动回滚旧配置。
- [ ] **安全底线**：默认拒绝入站，管理面只经 VPN/堡垒；IPv6 ULA 与 ACL 按最小前缀，禁止端口转发暴露数据库、Kubernetes API 或 3306。
- [ ] **身份与吊销**：设备离职、丢失或异常即吊销对端公钥；入站和出站策略按角色分离，定期审查长期未用账号与外联路由。
- [ ] **交付门禁**：CI 校验私钥泄漏、CIDR 过宽、默认路由、规则冲突；演练单设备吊销、服务器失联与配置回滚。

**可测验收**：① 注入 `0.0.0.0/0`、公网管理源与未批准 IPv6 前缀，审计器 3/3 拒绝；② 吊销单设备对端后，该设备无法访问管理口，其他合法设备不受影响。

简历量化表述：构建 WireGuard/ULA IPv6 零公网暴露配置审计与默认拒绝策略，阻断全网路由和越界管理源，实现单设备吊销不影响其他受信节点。

## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A：常见高危端口禁露公网速查表

| 端口 | 协议/服务 | 直接暴露公网的主要风险 |
| :---: | :--- | :--- |
| `22 / 3389` | SSH / RDP | 持续暴力破解接管主机 |
| `502 / 4840` | Modbus TCP / OPC UA | 无认证或弱认证产线指令遭篡改 |
| `554 / 8000` | RTSP / IPC 管理 | 监控画面泄露与固件漏洞利用 |
| `1883 / 18083` | MQTT / EMQX 后台 | 伪造消息控制终端设备 |
| `1880 / 8123` | Node-RED / Home Assistant | 任意工作流执行与全屋设备失控 |
| `3306 / 5432 / 6379` | MySQL / PostgreSQL / Redis | 弱口令拖库、勒索加密与挖矿植入 |

#### 附录 B：IPv4/IPv6 防火墙最小放行顺序

1. 放行 `lo` 本地回环接口。
2. 放行 `established, related` 已建立连接回包。
3. （IPv6）保留必要的 **ICMPv6**（NDP / RA / PMTUD）。
4. 仅在自建 Hub 时放行 WireGuard 单一 UDP 端口。
5. 仅在隧道网卡按 ACL 白名单放行管理服务。
6. 其余公网入站默认 `DROP / REJECT`。

### 附录 C：常见故障排查速查表

| 现象 | 常见根因 | 排查命令与修复 |
| --- | --- | --- |
| `wg show` 无 `latest handshake` | 对端公钥不匹配、UDP 端口未放行或 DDNS 未更新 | 核对双方公钥与 `Endpoint`，用 `tcpdump -ni any udp port 51820` 看包是否到达 |
| 能 `ping` 通小包但 SSH/网页卡死 | 隧道 MTU 偏大造成分片黑洞 | 依次测试将 `MTU` 设为 `1420`、`1380`、`1360` |
| 子网路由可通路由器但连不上内网设备 | 未开启 `ip_forward`、目标设备无回程路由或被主机防火墙拦 | 检查 `sysctl net.ipv4.ip_forward` 与 MASQUERADE/回程路由 |
| 开启 IPv6 防火墙后全家断网 | 误把 ICMPv6 全部 `DROP` | 恢复必要 ICMPv6 规则（NDP / PMTUD） |
| 隧道连上但打不开 `ha.home.internal` | 客户端未指向内网 DNS 或存在 DNS 缓存 | 检查 `DNS =` 配置与系统 DNS 缓存 |

- **常用在线验证与链路诊断命令组合**：

```bash
# 1. 核查公网出站与 DNS 解析是否符合分流/全局预期
curl -sS https://ipinfo.io/ip   # 分流时应为本地宽带 IP，全局时应为出口服务器 IP
dig +short ha.home.internal @10.88.0.1

# 2. 不分片大包探测路径 MTU（Linux ping：-M do 表示禁止分片）
# 实际 MTU = 探测成功的最大载荷 + 28（IPv4 20B + ICMP 8B）
ping -c 3 -M do -s 1392 10.88.0.1   # 对应 1420
ping -c 3 -M do -s 1352 10.88.0.1   # 对应 1380

# 3. 检查 Tailscale 直连还是走 DERP 中继（影响延迟与带宽）
tailscale status
tailscale ping --c 5 <peer-name>
```

- **WireGuard 与零信任架构自查评分表（上线前逐条打钩）**：

| 维度 | 核查内容 | 达标状态 |
| --- | --- | :---: |
| **公网暴露面** | 路由器已关闭 UPnP 与业务端口映射（`22/3389/554/8123/3306/6379`） | `[ ]` |
| **IPv6 防护** | 路由器与主机防火墙均已默认拒入并保留必要 ICMPv6 | `[ ]` |
| **密钥与账号** | 私钥本机生成、`chmod 600`、未进 Git；控制面启用 MFA | `[ ]` |
| **最小权限 ACL** | 按 `group/tag:port` 精确放行，禁扁平全通 | `[ ]` |
| **网段规划** | 隧道网段避开 `192.168.1.0/24` 与 Docker 默认 `172.17.0.0/16` | `[ ]` |
| **MTU 稳定性** | 实际业务大包（SSH 长输出 / 网页 / 视频流）无卡死 | `[ ]` |
| **应急吊销** | 已准备设备遗失 4 步处置清单并演练过热重载 `wg syncconf` | `[ ]` |
| **合规与审计** | 仅管理自有或书面授权网络；保留 ACL 变更与连接审计记录 | `[ ]` |

- **IPv4 与 IPv6 关键差异速查（排查双栈故障必备）**：

| 对比项 | IPv4 | IPv6 |
| --- | --- | --- |
| 地址长度 | 32 位（点分十进制） | 128 位（冒号十六进制） |
| 局域网邻居解析 | ARP | ICMPv6 NDP（不可全禁 ICMPv6） |
| 私网 / 局部地址 | `10.0.0.0/8` / `172.16.0.0/12` / `192.168.0.0/16` | `fd00::/8`（ULA）与 `fe80::/10`（链路本地） |
| 家宽常见形态 | CGNAT `100.64.0.0/10`（无公网） | 直接下发 `/56` 或 `/60` 公网前缀 |
| NAT 依赖 | 常见多层 NAT，远程需打洞或中继 | 默认端到端公网可达，必须依赖状态防火墙保护 |

#### R3 定向补强 · zero-trust-wireguard-ipv6-networking-course

##### 反适用边界：什么时候不要用
- 零信任不是一个 VPN 或防火墙产品；WireGuard 提供经过认证的加密隧道，不能证明设备补丁、用户角色或每次请求最小权限。 只有几台设备访问同一实验服务时，改用受管跳板或已有身份网关可能更易维护。
- 不要把内网可信、WireGuard 全隧道无风险或 IPv6 更难攻当前提；公网监听端口、AllAllowed 路由与共享私钥都会扩大暴露。 个人设备的 DNS 和流量元数据仍可能给服务商，敏感浏览不应靠“加密”口吻忽略端点。 IPv6 隐私扩展与防火墙规则需按实际威胁选择，不能为了连通永久全开放。

##### 学习方法：从一次最小可达验证开始
- 先画身份、设备、网络路径、目标资源与审计点，再决定隧道只通哪一个 CIDR。 假学习是看见握手成功便说资源安全；应分别验证无密钥、吊销设备、旧 IP、禁用账号与不匹配地址的行为。 每次规则改动只移除或收紧一个能力，保存对端路由和握手状态，确认失败可控。 IPv6 同时检查全局与链路本地地址，不把 `ping` 当应用授权。

##### 最小实践闭环：两台自有测试机的最小互联
- 只在实验环境建立一条限定的 /32 对端地址与目标端口，私钥独立生成且不入库，配置重新握手与低流量探测。 完成证据包括隧道内外地址、实际允许端口、无密钥和旧密钥拒绝、吊销后的握手、断开后业务停止、日志里不出现明文内容、IPv6 绕行路径被防火墙关闭以及恢复步骤。
- 若无法安全改变网络，只做配置审查与隔离实验计划，不向学校或公司网络擅加隧道。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点

1. 关闭路由器 UPnP 与一切业务公网端口映射，改用 WireGuard / Tailscale 加密隧道接入内网。
2. 开启 IPv6 宽带后第一时间核验防火墙处于默认拒入状态，并保留必要 ICMPv6，不要误以为“无公网 IPv4 即安全”。
3. 遇到“握手成功且能 `ping` 通、但网页与 SSH 大输出卡死”，优先将隧道 MTU 调至 `1380–1420` 验证。

### 二、常见问题与排查顺序

> 典型问题：远程改防火墙忘放行管理隧道导致锁死；IPv6 误全禁 ICMPv6 断网；忘记及时吊销遗失设备的 VPN 节点与私钥。排查顺序：① `ss -tulpn` 确认暴露面；② `wg show` 核验最新握手时间与 `transfer` 字节计数；③ 逐段核查 ACL、`ip_forward` 与 `MTU`；④ 紧急事件先吊销节点再轮换应用密码。

### 三、随身工具箱与组合用法

- **WireGuard / Tailscale / Headscale**：轻量零信任远程组网方案
- **`ss -tulpn` + `wg show`**：监听面审计与隧道握手诊断
- **`ufw` / `nftables`**：主机级双栈防火墙最终兜底

> **组合用法口诀**：关掉映射留隧道 → 网段避开 `192.168.1` → IPv6 留 ICMP 拒入站 → MTU 先试 `1380–1420` → 标签 ACL 管权限。


### 精通级毕业验收项目与交付标准（零信任内网组网与远程安全访问实战：WireGuard、Tailscale、IPv6、ACL 与合规基线（24 课 + 3 附录））

- **综合实战任务**：独立完成一台 Linux 测试机的安全加固、网络排障与服务反向代理/TLS 部署清单。要求用大白话准确解释本课核心概念并能独立演示。
- **安全与边界红线**：操作前备份配置（如 `sshd_config`），保留备用会话防失联。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 给出复现命令与日志证据，定位 DNS/端口/权限/证书任一常见故障 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 遇到报错就盲目 `chmod 777` 或关防火墙，留下致命安全洞 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
