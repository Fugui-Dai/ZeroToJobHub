# 高并发网络编程与服务端 IO 深入：TCP / TLS / HTTP/2・3 / epoll / Netty / io_uring


> **前置知识与本课定位**：请先掌握 [《计算机网络、OS 与系统设计》](../network-os-sysdesign-course/计算机网络_OS_消息队列与系统设计深入教程.html) 及 [《Linux 基础》](../linux-ubuntu-course/Linux_Ubuntu_零基础到求职完整教程.html)。本课回答高并发服务端最核心的底层问题：一台 4 核 8G Linux 服务器如何稳定承载 10 万条长连接？压测时报错 `Cannot assign requested address`、`Too many open files` 或偶发 1–3 秒超时的物理根因是什么？参数与内核行为随发行版内核版本变化，生产变更前请以 Linux 内核与框架官方最新文档为准。

> **主流开发工具与排查环境**：代码与配置编写使用 **VS Code（Remote-SSH / C++ / Go / Rust / Docker / YAML 扩展）** 或 **JetBrains 系列（IntelliJ IDEA / GoLand / CLion）**，不用系统记事本。抓包与压测配合 **Wireshark / tcpdump**、**wrk / k6**、**ss / nstat / ethtool** 与 **perf / async-profiler / pprof**。

## 阶段一：TCP 内核状态机与连接调优（第 1–6 课）

### 零基础术语与硬件瓶颈速查表

| 术语 | 大白话定义与生活类比 | 核心观察命令 / 指标 |
| :--- | :--- | :--- |
| **fd（文件描述符）** | 进程访问 Socket、磁盘文件、管道的整数编号，相当于医院窗口发给每条连接的排队号牌 | `ulimit -n` / `ls /proc/<pid>/fd \| wc -l` |
| **内核态 / 用户态** | CPU 的两种权限等级：业务代码在用户态运行，读写网卡和分配 Socket 必须切换到内核态 | `vmstat 1` 的 `us` / `sy` 列 |
| **DMA（直接内存访问）** | 网卡/磁盘硬件直接将数据搬进内存，无需 CPU 逐字节搬运的专用搬运通道 | `iostat -xz` / 网卡丢包计数 |
| **RTT（往返时延）** | 数据包从客户端出发到收到对端确认返回所需总时间，类似寄信并收到回执的天数 | `ping` / `ss -ti` 的 `rtt:` 字段 |
| **BDP（带宽时延积）** | 管道在途能容纳的数据总量（带宽 × RTT），相当于高速公路整段路面上同时行驶的货车总载重 | 决定 TCP 读写缓冲上限 |
| **背压（Backpressure）** | 下游处理不过来时向上游明确发出减速或拒绝信号，防止上游把内存缓冲挤爆 | HTTP `429` / gRPC（高性能内部服务远程调用协议） `RESOURCE_EXHAUSTED` |

### 第 1 课 `【核心必学】` 从 C10K 到 C10M：限制并发的到底是什么？

一台服务器处理并发连接时，CPU 算力很少是最先耗尽的资源。以“驿站同时接待 100 万名信使”作类比，最先卡住的通常是以下 4 个硬性资源账本：

1. **文件描述符上限（`ulimit -n` 与 `fs.file-max`）**：Linux 抽象下每条 TCP Socket 占 1 个 fd。部分默认 Shell 软限制仅 `1024`，第 1025 条连接会直接触发 `EMFILE: Too many open files`。
2. **内核 Socket 收发缓冲区内存**：每条空闲连接若默认占用 `8–16 KB` 收发缓冲，`100 万` 条空连接仅内核缓冲就耗掉 **`8–16 GB`** 物理内存，业务对象尚未分配就接近 OOM。
3. **线程栈内存与上下文切换风暴**：“一连接一线程”模型下，单线程默认栈空间在 Linux 上常为 `1–8 MB`（JVM 默认约 `1 MB`），`1 万` 线程栈就要吃掉 **`10 GB`**，CPU 时间大量消耗在保存/恢复寄存器与刷新 L1/L2 缓存上。
4. **出站临时端口耗尽**：服务作为客户端/反向代理高频连接同一个上游 `IP:Port` 时，受五元组 `(src_ip, src_port, dst_ip, dst_port, proto)` 限制。默认 `net.ipv4.ip_local_port_range` 约 `32768–60999`（仅约 `2.8 万` 个端口），短连接叠加 `TIME_WAIT` 会瞬间报 `Cannot assign requested address`。

#### 高并发服务端网络 IO 分层全景

```text
客户端 TCP / TLS / QUIC 连接
        │
        ▼
网卡 NIC ──(DMA)──► 内核协议栈 (SYN/Accept 队列 · Socket 缓冲 · tcp_rmem/wmem)
                            │
                            ▼
                 多路复用 / 异步层 (epoll · kqueue · io_uring)
                            │
                            ▼
                 EventLoop 事件循环线程 (Netty · Go netpoller · Tokio · Nginx)
                            │ (严禁同步阻塞，仅编解码与路由)
                            ▼
                 有界队列 + 业务工作池 (SQL · RPC · 重计算 · 背压返回 429)
```

**错误写法 vs 正确写法（连接数与进程限制配置）**：

```bash
# ❌ 错误：仅在应用配置里写 maxConnections=100000，未提升系统与 systemd 级 fd 上限
# 启动后压测到 1024 连接立刻报 accept4: Too many open files

# ✅ 正确：在 systemd unit 中显式配置 LimitNOFILE，并验证实际运行进程的 /proc limits
# /etc/systemd/system/my-api.service.d/limits.conf
[Service]
LimitNOFILE=262144

# 检查真实生效值（而非只看当前 SSH 会话的 ulimit -n）
grep "Max open files" /proc/$(pgrep -f my-api)/limits
```

**C10K 与 C10M 架构分层对比表**：

| 维度 | 传统 BIO（一连接一线程） | C10K（epoll + 事件循环） | C10M（内核旁路/异步极致） |
| :--- | :--- | :--- | :--- |
| **并发量级** | 百～数千 | 万～数十万 | 百万～千万 |
| **线程模型** | 连接数 = 线程数 | 线程数 ≈ CPU 核数 × 1~2 | 绑核 Poll / 无锁环形队列 |
| **典型栈/架构** | 老式 Servlet / Apache Prefork | Nginx / Netty / Go / Tokio | DPDK / XDP / `io_uring` + 定制协议栈 |
| **主要瓶颈** | 线程栈与调度切换 | 系统调用、锁争用、GC、缓冲内存 | 网卡中断、CPU 缓存行伪共享、NUMA 跨节点 |

#### 深度补强：高并发读路径的多级缓存与 Caffeine

- 并发能力不只由线程模型决定，还由请求最终落到哪里决定。 每次请求都穿透到数据库，即使 Netty 或 epoll 能接住连接，数据库连接池和磁盘也会先成为瓶颈。 多级缓存通常把浏览器/CDN、进程内缓存、Redis 等分布式缓存和数据库分层：读请求先看最近一层，未命中再回源；写请求要明确失效顺序。
- 层级越多，命中路径越快，但一致性、内存上限和可观测性也越复杂。

- 进程内缓存适合放变化不频繁、单实例可容忍短暂不一致的小对象。 Caffeine 是 JVM 常用的高性能本地缓存，使用近似 W-TinyLFU 的准入与淘汰策略，适合在热点数据上减少 Redis 往返。
- 它支持按容量或权重限制、`expireAfterWrite`、`expireAfterAccess`、`refreshAfterWrite`、加载器和统计：

```java
Cache<String, UserView> cache = Caffeine.newBuilder()
        .maximumSize(10_000)
        .expireAfterWrite(Duration.ofMinutes(5))
        .recordStats()
        .build();
UserView user = cache.get(userId, id -> loadFromDb(id));
```

- Caffeine 的缓存是每个 JVM 自己的一份，不是集群共享缓存。 滚动发布时不同实例可能持有不同版本；本地缓存也不适合放权限、余额等要求强一致的唯一真相。 容量必须设上限，key 要带租户和版本，value 不应保存请求级可变对象或巨大对象。
- `refreshAfterWrite` 只是触发刷新，刷新失败和并发加载要有保护；`LoadingCache` 的加载函数不能做无界重试，否则缓存未命中会放大数据库压力。

- 缓存穿透、缓存击穿、缓存雪崩要分开处理。 缓存穿透是查不存在的数据，缓存和数据库都没有，常见防线是参数校验、短 TTL 的负缓存、Bloom Filter 和限流；负缓存要防止大量随机 ID 占满内存，布隆过滤器有误判且删除需要额外设计。
- 缓存击穿是某个热点 key 过期时大量请求同时回源，可用单飞/互斥重建、逻辑过期、提前刷新和 stale-while-revalidate，让一个请求重建、其他请求短暂读旧值。 缓存雪崩是大量 key 同时过期或缓存服务故障，应加 TTL 抖动、分批预热、多级缓存、熔断降级、容量告警和恢复限流。

多级缓存要把每一层的命中率、回源量、加载延迟、错误率和容量画在同一张图上。没有数据的缓存命中不代表业务正确，可能是负缓存策略过宽；命中率很高但 P99 差，可能是单次回源拖慢。缓存只是读路径优化，不是数据库的永久替代，核心数据仍需唯一约束、事务和可恢复备份。
### 第 2 课 `【核心必学】` Socket、Accept 队列与全连接溢出丢包（`backlog`）
#### 核心内容

**一句话：Socket、Accept 队列与全连接溢出丢包（backlog）。**

TCP 三次握手完成后，连接并非立刻交付给业务进程，而是在内核经历两个独立队列，类似餐厅“门口取号等座区”和“迎宾台已领号等带位区”：

```text
客户端                   服务端内核                                   业务进程
  │ ─── SYN ───────────► [半连接队列 SYN Queue]
  │ ◄── SYN+ACK ──────── (上限受 tcp_max_syn_backlog 等约束)
  │ ─── ACK ───────────► 握手完成 → 移入 [全连接队列 Accept Queue] ──accept()──► 建立 Socket
                                     容量 = min(listen backlog, net.core.somaxconn)
                                     队列满时：默认丢弃 ACK（或回 RST），客户端退避重传 1s/3s
```

- **半连接队列（SYN Queue）**：存放收到 `SYN` 但未完成第三次握手的连接。面对 SYN Flood 耗尽队列时，启用 `net.ipv4.tcp_syncookies = 1` 可通过无状态加密 Cookie 验证合法握手。
- **全连接队列（Accept Queue）**：存放已完成三次握手、等待进程调用 `accept()` 取走的连接。**实际容量 = `min(代码 listen(backlog), net.core.somaxconn)`**。仅在 Nginx 中写 `listen 80 backlog=65535;` 而不提高 `somaxconn`，实际容量仍会被内核截断。
#### 核查与边界

- **Go 与 Java 的默认行为提醒**：Go 标准库 `net.Listen` 会读取 `/proc/sys/net/core/somaxconn` 作为默认 backlog；Netty `ServerBootstrap.option(ChannelOption.SO_BACKLOG, 4096)` 也同样受限于 `somaxconn`。具体默认值以对应版本源码与官方文档为准。

**错误写法 vs 正确写法（Nginx 与内核 `somaxconn` 配平）**：

```nginx
# ❌ 错误：仅放大应用层 backlog，内核 somaxconn 仍为 128 或 4096
server {
    listen 443 ssl backlog=65535;
}

# ✅ 正确：先同步调整内核参数，再配置应用监听队列并核验 ss -lnt
# /etc/sysctl.d/99-net-tuning.conf
# net.core.somaxconn = 16384
# net.ipv4.tcp_max_syn_backlog = 16384
# net.ipv4.tcp_syncookies = 1
server {
    listen 443 ssl backlog=16384;
}
```

**线上排障顺序（偶发 1s/3s 超时且业务日志无记录）**：
1. `ss -lnt '( sport = :8080 )'`：对比 `Recv-Q`（当前排队数）与 `Send-Q`（队列上限），若 `Recv-Q` 持续接近或等于 `Send-Q` 说明 `accept()` 消费不过来或队列过小。
2. `nstat -az TcpExtListenOverflows TcpExtListenDrops TcpExtSyncookiesFailed`：计数持续增长即可确认存在队列溢出丢包。
3. 若进程 CPU 未满但 `accept()` 迟缓，检查是否阻塞在主线程、GC STW 或同步日志锁上。
### 第 3 课 `【核心必学】` `TIME_WAIT` 与 `CLOSE_WAIT`：排障一眼定生死
#### 核心内容

**一句话：TIME_WAIT 与 CLOSE_WAIT：排障一眼定生死。**

执行 `ss -s` 或 `ss -tan | awk 'NR>1{print $1}' | sort | uniq -c` 时，状态分布直接指出责任方：

```text
主动关闭方 (Active Close)                 被动关闭方 (Passive Close)
  ESTABLISHED                               ESTABLISHED
      │ close() ──发 FIN──►                     │ 收到 FIN，回 ACK
  FIN_WAIT_1                                CLOSE_WAIT   ◄── 等待业务代码调用 close()!
      │ ◄── ACK ───                             │            (忘了关就永久堆积泄漏 fd)
  FIN_WAIT_2                                    │ close() ──发 FIN──►
      │ ◄── FIN ───                         LAST_ACK
  TIME_WAIT (持续 2MSL，Linux 默认 60s)          │ ◄── ACK ───
      │ 超时结束                            CLOSED
  CLOSED
```

- **大量 `TIME_WAIT`**：只有主动调用 `close()` 的一方会进入该状态并驻留 `2MSL`（Linux 默认 60s），目的有两个：① 确保最后的 ACK 可靠送达（若丢失可重传）；② 让网络中延迟滞留的旧分组彻底消亡，避免串入新复用的同五元组连接。**高频根因**：业务后端用短连接请求下游 HTTP/Redis/MySQL，未开启 Keep-Alive 连接池。**正道解法**：开启长连接池复用。严禁照搬过时文档启用 `net.ipv4.tcp_tw_recycle`（该参数会破坏 NAT 出口多用户握手，已在 Linux 4.12 移除）。
- **大量 `CLOSE_WAIT`**：对端已发 `FIN`，本端进程尚未调用 `close()` 释放 fd。这是典型的应用代码资源泄漏（如 HTTP 响应体未读完/关闭、异常分支漏写 `finally` 或 `defer`），调整任何 `sysctl` 内核参数都无法根治。

**错误写法 vs 正确写法（Go HTTP 客户端释放连接，避免 `CLOSE_WAIT` 与端口耗尽）**：

```go
// ❌ 错误：未复用 Transport、未设超时、且非 200 分支或读半截未关闭/排空 Body
func badFetch(url string) error {
    resp, err := http.Get(url)
    if err != nil {
        return err
    }
    if resp.StatusCode != 200 {
        return fmt.Errorf("status %d", resp.StatusCode) // 泄漏 resp.Body → CLOSE_WAIT
    }
    buf := make([]byte, 128)
    _, _ = resp.Body.Read(buf) // 未读完剩余字节，底层 TCP 无法放回连接池
    return nil
}

// ✅ 正确：全局复用 Transport 连接池 + 显式超时 + defer 排空并关闭 Body
var sharedClient = &http.Client{
    Timeout: 5 * time.Second,
    Transport: &http.Transport{
        MaxIdleConns:        200,
        MaxIdleConnsPerHost: 100, // Go 默认仅 2，高并发下不调大就会退化为大量短连 TIME_WAIT
        IdleConnTimeout:     90 * time.Second,
    },
}

func goodFetch(ctx context.Context, url string) ([]byte, error) {
    req, err := http.NewRequestWithContext(ctx, http.MethodGet, url, nil)
    if err != nil {
        return nil, err
    }
    resp, err := sharedClient.Do(req)
    if err != nil {
        return nil, err
    }
    defer func() {
        _, _ = io.Copy(io.Discard, resp.Body) // 排空剩余体，确保连接可复用
        _ = resp.Body.Close()
    }()
    return io.ReadAll(io.LimitReader(resp.Body, 4<<20)) // 限制最大响应体防 OOM
}
```
### 第 4 课 `【核心必学】` Nagle 算法、`TCP_NODELAY` 与粘包/半包真相

TCP 是面向字节流、无消息边界的协议，好比连续水流，不存在物理意义上的“数据包 A”与“数据包 B”分隔符。所谓“粘包 / 半包”，本质是应用层未定义消息帧边界，而内核与网络设备可任意合并或拆分发送段。

**三种主流应用层切帧协议对比**：

| 切帧方式 | 协议设计 | 优点 | 缺点与适用场景 |
| :--- | :--- | :--- | :--- |
| **定长消息** | 每条固定 N 字节，不足补零 | 实现简单，解析无分支 | 浪费带宽，仅适合工业传感器定长报文 |
| **分隔符切帧** | 末尾加 `\r\n` 或 `\r\n\r\n` | 人类可读，便于 `curl` 调试 | 载荷需转义，适合文本协议（HTTP Header、Redis RESP） |
| **长度前缀（推荐）** | `[4B 大端长度][N 字节载荷]` | 二进制安全、零转义、易防超大包 | 需配合最大帧长校验防 OOM（gRPC / Kafka / RPC 通用） |

- **40ms 延迟幽灵**：当发送端开启 **Nagle 算法**（积攒小包等待前一个 ACK）且接收端开启 **Delayed ACK**（等待 40ms 尝试搭车确认）时，交互式“写小头 + 写小体 → 等响应”会出现周期性 **40ms** 尖刺。 RPC、IM 与数据库客户端通常显式设置 `TCP_NODELAY = 1` 关闭 Nagle。

**Python 长度前缀封包与防半包解包示例**：

```python
import socket
import struct

MAX_FRAME_SIZE = 4 * 1024 * 1024  # 4 MiB 上限，防恶意超长包打爆内存

def send_frame(sock: socket.socket, payload: bytes) -> None:
    if len(payload) > MAX_FRAME_SIZE:
        raise ValueError("frame too large")
    header = struct.pack(">I", len(payload))  # 4 字节大端无符号整数
    sock.sendall(header + payload)

def recv_exact(sock: socket.socket, n: int) -> bytes:
    """循环读取直到凑满 n 字节，正确处理半包与连接断开。"""
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise ConnectionError("peer closed before frame complete")
        buf.extend(chunk)
    return bytes(buf)

def recv_frame(sock: socket.socket) -> bytes:
    (length,) = struct.unpack(">I", recv_exact(sock, 4))
    if length > MAX_FRAME_SIZE:
        raise ValueError(f"invalid frame length: {length}")
    return recv_exact(sock, length)
```

### 第 5 课 `【核心必学】` 拥塞控制、BBR 与长肥管道（BDP）

传统丢包驱动拥塞算法（如 `CUBIC`）将“偶发丢包”等同于“网络拥塞”，一旦跨海链路或移动 5G 出现 1% 随机丢包便大幅削减拥塞窗口（cwnd），导致带宽利用率暴跌。

- **BBR（Bottleneck Bandwidth and RTT）**：Linux 4.9+ 内置，通过主动探测估计真实瓶颈带宽（BtlBw）与最小往返时延（RTprop），按发送节奏（Pacing）控制发包，在弱网和高 RTT 链路下显著提升吞吐并压低队列排队延迟。
- **带宽时延积 BDP 核算**：以 `1 Gbps` 带宽 × `100 ms` RTT 计算：
  `BDP = (10^9\ bit/s) ÷ (8) × 0.1\ s = 12.5\ MB`
  若单连接接收/发送缓冲区上限仅 2 MB，即使链路空闲且无丢包，单条 TCP 流实际吞吐也被死死封顶在约 `160 Mbps`。

**查看与启用 BBR（需确认内核模块与发行版支持）**：

```bash
# 查看当前拥塞算法与可用列表
sysctl net.ipv4.tcp_congestion_control net.ipv4.tcp_available_congestion_control

# 按需启用 fq 队列调度 + bbr，并根据 BDP 调整 tcp_rmem/wmem 上限
cat <<'EOF' | sudo tee /etc/sysctl.d/99-bbr.conf
net.core.default_qdisc = fq
net.ipv4.tcp_congestion_control = bbr
net.core.rmem_max = 16777216
net.core.wmem_max = 16777216
net.ipv4.tcp_rmem = 4096 87380 16777216
net.ipv4.tcp_wmem = 4096 65536 16777216
EOF
sudo sysctl --system

# 检查某条活跃连接的真实 cwnd、rtt 与重传计数
ss -tin '( dport = :443 )'
```

### 第 6 课 `【核心必学】` 长连接心跳、Idle 检测与连接池健康检查

运营商 NAT 网关、企业防火墙和云负载均衡（SLB/ALB）通常在连接静默 `60–300 秒` 后静默清除映射条目，既不发 `FIN` 也不发 `RST`。如果依赖 Linux 默认 `tcp_keepalive_time = 7200`（2 小时），连接早已“假死”却仍占用服务资源。

**长连接保活三件套**：
1. **应用层轻量心跳（Ping/Pong）**：间隔通常 `15–30 秒`，同时可穿透 NAT 并探测应用层事件循环是否卡死。
2. **读写 Idle 超时剔除**：如连续 3 个心跳周期未收到对端响应，主动关闭并从注册表摘除，防止僵尸连接泄漏内存。
3. **客户端指数退避重连 + 随机抖动（Full Jitter）**：防止机房网络闪断恢复瞬间，10 万客户端同一秒撞死网关（惊群效应）。

**错误写法 vs 正确写法（重连退避算法）**：

```python
import random

# ❌ 错误：固定 1 秒死循环重连，故障恢复瞬间全网客户端共振打垮服务端
def bad_backoff(_attempt: int) -> float:
    return 1.0

# ✅ 正确：指数退避 + 全抖动（AWS 推荐模型），把重试风暴平滑打散到时间窗口内
def full_jitter_backoff(attempt: int, base: float = 0.5, cap: float = 30.0) -> float:
    exp_delay = min(cap, base * (2 ** min(attempt, 10)))
    return random.uniform(0.0, exp_delay)
```

---

## 阶段二：TLS 1.3、mTLS、HTTP/2 与 HTTP/3（第 7–11 课）

### 第 7 课 `【核心必学】` TLS 1.3 握手优化：从 2-RTT 降到 1-RTT 与 0-RTT 风险

TLS 1.3（RFC 8446）移除了 RC4、SHA-1、静态 RSA 密钥交换及老旧 CBC 模式，强制采用基于 ECDHE 的**前向保密（PFS）**——即便未来服务端长期私钥泄露，攻击者也无法解密此前抓包留存的历史密文。

```text
TLS 1.2 (2-RTT)                          TLS 1.3 (1-RTT)
Client ── ClientHello ───────────► Server Client ── ClientHello + KeyShare ──► Server
Client ◄─ ServerHello/Cert/Done ── Server Client ◄─ ServerHello/Cert/Fin ─── Server
Client ── KeyExchange/CCS/Fin ───► Server Client ── Fin + HTTP 加密请求 ─────► Server
Client ◄─ CCS/Fin ──────────────── Server
Client ── HTTP 加密请求 ──────────► Server
```

#### 安全红线（0-RTT Early Data）

- TLS 1.3 会话恢复支持在首个航班携带 `0-RTT` 数据，但该早期数据**不具备天然防重放保护**。 若允许写接口（下单、扣款、发消息、修改密码）走 `0-RTT`，中间人重放抓到的 TLS 报文即可造成双倍扣款。
- Nginx 生产配置中如需启用 `ssl_early_data on;`，仅允许纯只读且绝对幂等的请求，并在上游校验 `Early-Data: 1` 请求头予以拒绝写操作（返 `425 Too Early`）。

```nginx
# Nginx TLS 1.3 安全基线示例（版本特性以 Nginx 与 OpenSSL 官方最新文档为准）
ssl_protocols TLSv1.2 TLSv1.3;
ssl_prefer_server_ciphers off;
ssl_session_cache shared:SSL:20m;
ssl_session_timeout 10m;
ssl_session_tickets off; # 多节点未同步轮换票据密钥时建议关闭以保 PFS
ssl_early_data off;      # 涉及写操作接口默认关闭 0-RTT
```
### 第 8 课 `【核心必学】` mTLS（双向认证）与证书轮换自动化

- 普通 HTTPS 仅验证服务端身份；零信任微服务内网的 **mTLS（Mutual TLS）** 要求客户端与服务端双方交换并校验数字证书，使未经授权的内网机器即便绕过网络策略也无法完成 TLS 握手。 常见落地方式包括 Envoy / Istio 服务网格 Sidecar 自动注入，或支付/银行回调网关的双向证书校验。

```nginx
# Nginx 开启 mTLS 双向认证示例
ssl_certificate        /etc/certs/server.crt;
ssl_certificate_key    /etc/certs/server.key;
ssl_client_certificate /etc/certs/internal-ca.crt; # 仅信任内部 CA 签发的客户端证书
ssl_verify_client      on;
ssl_verify_depth       2;
```

**证书轮换与告警基线**：
- 生产证书由 `cert-manager` / ACME / Vault PKI 自动签发与热加载，禁止手工拷文件后忘记续期。
- 监控系统对所有公网及 mTLS 证书采集 `probe_ssl_earliest_cert_expiry`，设置 `剩余天数 < 30 天` 预警、`< 7 天` 紧急告警。
- 轮换 CA 根证书时采用**双根并行过渡**（先将新 CA 加入信任列表 → 全量换发叶证书 → 确认旧证书流量归零后再下线旧 CA）。

### 第 9 课 `【核心必学】` HTTP/1.1 → HTTP/2 多路复用与队头阻塞真相

| 协议特性 | HTTP/1.1 | HTTP/2 | HTTP/3（QUIC） |
| :--- | :--- | :--- | :--- |
| **底层传输** | TCP | TCP | UDP（内置 QUIC + TLS 1.3） |
| **并发方式** | 多条 TCP 连接（浏览器常限 6 条） | 单条 TCP 连接二进制多路复用 Stream | 单条连接独立多路 Stream |
| **头部压缩** | 无（Cookie/Header 重复发送） | HPACK | QPACK（避免跨流压缩依赖） |
| **队头阻塞（HOL）** | 应用层 + 传输层均有 | 消除应用层，**仍存在 TCP 传输层阻塞** | **彻底消除跨流队头阻塞** |
| **连接迁移** | 换网（Wi-Fi→5G）必断 | 换网必断 | 基于 Connection ID 无缝迁移 |

**HTTP/2 弱网瓶颈**：当底层 TCP 丢掉任意 1 个报文段时，Linux TCP 协议栈必须扣住后续所有字节等待重传恢复，导致该连接上所有并行的 HTTP/2 Stream 一起停滞（传输层队头阻塞）。因此在高丢包移动弱网下，HTTP/2 的优势会被大幅抵消。

### 第 10 课 `【核心必学】` HTTP/3 与 QUIC（基于 UDP）：为何能终结 TCP 队头阻塞？

HTTP/3（RFC 9114）将加密、拥塞控制与可靠传输整体构建在 UDP 之上的 **QUIC** 协议中：
1. **流级独立重传**：Stream A 丢失 1 个数据包只重传 Stream A 对应帧，同一连接上的 Stream B/C 继续向上层交付数据。
2. **传输与加密融合**：握手内置 TLS 1.3，新连接 1-RTT 建连，缩短移动网络首字节耗时。
3. **连接迁移**：设备切换网络导致源 IP/端口变更时，只要 `Connection ID` 不变且地址验证通过，会话与下载无需重连。

- **生产部署避坑**：部分老旧企业防火墙或运营商对 UDP `443` 限速或拦截，网关必须通过响应头 `Alt-Svc: h3=":443"; ma=86400` 协商升级，并保留 TCP HTTP/2 自动回退。
- 同时留意 Linux UDP 缓冲与 GSO/GRO  offload 配置，否则高 PPS 下 UDP 协议栈 CPU 开销可能高于成熟 TCP。

### 第 11 课 `【核心必学】` 背压（Backpressure）、优雅限流与优雅停机（Graceful Shutdown）
#### 核心内容

**一句话：背压（Backpressure）、优雅限流与优雅停机（Graceful。**

- 当上游以 `10,000 QPS` 持续涌入而下游数据库只能稳定消化 `3,000 QPS` 时，**无界内存队列**只会把“快失败”拖成“延迟飙升 + OOM Kill 整进程崩溃”。 正确架构是：**有界队列 + 明确拒绝（HTTP `429` / gRPC `RESOURCE_EXHAUSTED`）+ 快速超时（Fail-Fast）**。

**零 502 优雅停机 4 步时序（收到 `SIGTERM` 后）**：

```text
K8s/LB 发送 SIGTERM
  ├─ ① 立即将 /readyz 探针置为 503，停止新流量路由
  ├─ ② 睡眠 3–5 秒（preStop），等待 LB/kube-proxy 规则同步完成
  ├─ ③ 调用 server.Shutdown(ctx)，拒绝新请求，等待在途请求完成（宽限 15–30s）
  └─ ④ 刷盘异步日志与监控缓冲 → 关闭 DB/Redis 连接池 → 进程 exit(0)
```

**Go 优雅停机可运行模板**：

```go
srv := &http.Server{Addr: ":8080", Handler: router}
go func() {
    if err := srv.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
        log.Fatalf("listen: %v", err)
    }
}()

quit := make(chan os.Signal, 1)
signal.Notify(quit, syscall.SIGINT, syscall.SIGTERM)
<-quit

ready.Store(false)                  // ① 立刻让 /readyz 返回 503
time.Sleep(5 * time.Second)         // ② 等待负载均衡摘流传播
ctx, cancel := context.WithTimeout(context.Background(), 20*time.Second)
defer cancel()
if err := srv.Shutdown(ctx); err != nil { // ③ 停止接新连，等待存量请求结束
    log.Printf("forced shutdown: %v", err)
}
// ④ 关闭数据库连接池、刷盘日志
```

---

#### 深度补强：双写一致性、延时双删与可接受的最终一致

- 数据库和缓存双写最难的不是“先写谁”，而是两个系统没有共同事务。 常见 Cache Aside 流程是更新数据库后删除缓存，让下一次读自然回填；如果写缓存而不是删除，并发写可能让旧值覆盖新值，而且更新多个缓存字段时会出现部分成功。
- 删除缓存同样有窗口：更新数据库后删除失败，旧缓存就会继续被读取；删除成功但读请求在数据库提交前回填旧值，也会产生短暂不一致。

- 一个常被提到的办法是延时双删：更新前删一次缓存，更新数据库，延迟一段时间再删一次，试图清掉并发读回填的旧值。 它只能降低特定窗口内的概率，不能证明强一致：延迟任务可能失败或重复、数据库主从延迟可能比延迟时间更长、第二次删除前又会有新的回填、实例时钟和调度也可能漂移。
- 延时双删需要持久化重试、幂等删除和监控，且应配合较短 TTL 与版本号；它不是“加了 sleep 就不会脏读”的银弹。

- 更可靠的工程做法是把数据库作为真相源，用 Binlog/CDC 或事务 Outbox 异步删除/更新缓存，删除失败可重试，事件带主键和版本；消费端用版本号拒绝旧消息覆盖新值。 需要“读自己写”的场景，可在同一请求内读主库或等待复制位点；跨服务强一致则要明确是否真的需要，必要时使用事务、锁定资源或让业务接受短暂最终一致。
- 无论选哪种，都别把数据库事务和 Redis 写入包在一个本地事务里，网络失败时无法回滚两边。

| 方案 | 一致性强度 | 主要代价 | 适用判断 |
|---|---|---|---|
| 更新 DB 后删缓存 | 最终一致，窗口可控 | 删除失败、并发回填 | 读多写少，配合 TTL 与重试 |
| 延时双删 | 仍是最终一致，只是缩小窗口 | 延迟任务、时钟与回填竞争 | 作为辅助，不是强一致保证 |
| CDC/Outbox 失效 | 可追踪、可重试 | 需要消息链路与幂等 | 数据量和系统复杂度较高 |
| 读写主库/锁 | 更强但影响吞吐 | 延迟、锁竞争、可用性下降 | 金额等必须读己写的窄路径 |

验证时模拟删除失败、数据库提交延迟、缓存回填并发和重复事件，观察最终值何时收敛、是否出现过期版本覆盖。为缓存条目设置合理 TTL、最大容量和 key 前缀，避免不同租户串数据；删除操作要幂等，日志要能追到版本与来源。最终一致不是“随便不一致”，而是明确允许的时间窗口和可检测的恢复机制。
## 阶段三：IO 多路复用、Reactor 与 `io_uring`（第 12–17 课）

### 第 12 课 `【核心必学】` 互动对比器：BIO / NIO / `epoll` / Reactor / `io_uring` 与内存估算
**一句话：不同连接规模和延迟目标对应不同的内核开销与内存模型。**

不同连接规模和延迟目标对应不同的内核开销与内存模型。使用下方工具直观测算缓冲内存与模型取舍：

<!-- WIDGET:io_model_lab -->

- BIO、NIO、epoll、Reactor 和 io_uring 是不同层的概念，不能混着背。
- BIO 是每连接阻塞读写，编程简单但线程/栈成本高；Java NIO 用 Channel、Selector 和 Buffer 做非阻塞多路复用；Linux epoll 是内核事件通知机制，适合大量空闲连接，关注就绪事件，Level/Edge 触发语义不同；Reactor 是基于事件循环的架构模式，把 I/O 就绪、解码、业务和写出分阶段，可由单线程或多线程 EventLoop 实现；io_uring 是较新的 Linux 异步 I/O 接口，提交/完成队列减少系统调用和拷贝，但并非所有平台/内核都可用，生态和调试成本要评估。

- 内存估算要算总账：每个线程有栈（默认可能 1MB 级别，按 JVM/OS 配置）、连接缓冲区、请求队列、TLS 状态和业务对象；1 万连接 × 每连接 10KB 缓冲就是 100MB，线程栈另算，不能只看“连接数”。
- 压测比较 BIO 线程模型和 NIO 事件循环时，测并发连接、吞吐、p95/p99、上下文切换、CPU、堆外内存和文件描述符上限，确认瓶颈是网络还是业务。
- 验收产出是一张对比表和内存预算：模型、线程/队列、每连接成本、适用连接数、失败时的背压；错误做法是把 epoll/io_uring 当作“一定快”，或无限接收请求却没有队列上限和隔离。
### 第 13 课 `【核心必学】` Linux 5 种 IO 模型（阻塞 / 非阻塞 / 多路复用 / 信号驱动 / 异步）

理解任何网络 IO 模型只需拆解一次 `recv()` 的两个阶段：**阶段一（等待数据抵达内核 Socket 缓冲区）** 与 **阶段二（将数据从内核态拷贝到用户态缓冲区）**。

| IO 模型 | 阶段一（等数据） | 阶段二（拷贝到用户态） | 是否同步 IO | 典型缺陷 / 优势 |
| :--- | :--- | :--- | :--- | :--- |
| **阻塞 IO（BIO）** | 线程挂起等待 | 线程阻塞拷贝 | 同步 | 编码简单，高并发下线程栈与切换爆炸 |
| **非阻塞 IO（NIO）** | 立即返回 `EAGAIN`，轮询消耗 CPU | 线程阻塞拷贝 | 同步 | 单独轮询空耗 CPU，常配合多路复用使用 |
| **IO 多路复用（`epoll`）** | 单线程等大量 fd 就绪事件 | 线程自行 `read()` 拷贝 | 同步 | 少量线程管十万连接，当前工业绝对主流 |
| **信号驱动 IO（SIGIO）** | 注册信号回调，触发后读取 | 线程阻塞拷贝 | 同步 | TCP 下信号语义复杂，生产少用 |
| **异步 IO（`io_uring`）** | 内核异步等待 | 内核直接拷贝至用户缓冲后通知 | **异步** | 批量共享环形队列，极低 syscall 开销 |

### 第 14 课 `【核心必学】` `select` / `poll` 为什么输给 `epoll`？

| 对比项 | `select` | `poll` | `epoll` |
| :--- | :--- | :--- | :--- |
| **最大 fd 数量** | 默认位图硬上限 `1024`（`FD_SETSIZE`） | 链表无硬上限 | 无硬上限（受 `ulimit -n` 与内存约束） |
| **用户/内核数据拷贝** | 每次调用全量拷贝 fd 集合 | 每次调用全量拷贝 `pollfd` 数组 | `epoll_ctl` 注册一次，常驻内核 |
| **查找就绪 fd 复杂度** | `O(n)` 线性扫描全部监控 fd | `O(n)` 线性扫描全部监控 fd | `O(活跃数)`，仅返回就绪双向链表 |
| **底层数据结构** | 位图数组 | 动态数组 | 红黑树（管理全量 fd）+ 双向链表（就绪队列） |

`epoll` 高效的根因不是“遍历更快”，而是借助**事件驱动回调机制**：调用 `epoll_ctl(EPOLL_CTL_ADD)` 时内核把回调挂到 Socket 等待队列；网卡收到数据包触发软中断后，直接将就绪 fd 挂进 `rdllist` 双向链表，`epoll_wait` 只需搬运活跃事件即可。

### 第 15 课 `【核心必学】` `epoll` 边缘触发（`ET`）vs 水平触发（`LT`）

- **`LT`（Level-Triggered 水平触发，默认）**：只要 Socket 接收缓冲区仍余至少 1 字节未读，后续 `epoll_wait` 会持续通知该 fd 可读。编码容错率高，不易漏数据。
- **`ET`（Edge-Triggered 边缘触发）**：仅在状态发生跳变（如缓冲区从空变为有数据）时通知**唯一一次**。使用 `ET` 必须搭配非阻塞 Socket，并在循环中读到返回 `EAGAIN / EWOULDBLOCK` 为止。

**错误写法 vs 正确写法（`epoll ET` 读数据）**：

```c
// ❌ 错误：ET 模式下只读 1024 字节，剩余 300 字节不会再次触发 epoll_wait，请求永久卡死
ssize_t n = recv(fd, buf, 1024, 0);

// ✅ 正确：ET + O_NONBLOCK + while 循环彻底排空直到 EAGAIN
while (1) {
    ssize_t n = recv(fd, buf, sizeof(buf), 0);
    if (n > 0) {
        process_bytes(buf, n);
    } else if (n == 0) {
        close_conn(fd); // 对端正常关闭 FIN
        break;
    } else if (errno == EAGAIN || errno == EWOULDBLOCK) {
        break; // 本轮内核缓冲已读空，安全退出等待下次边沿
    } else if (errno == EINTR) {
        continue; // 被信号中断，重试读
    } else {
        close_conn(fd); // 真实网络错误，关闭释放
        break;
    }
}
```

### 第 16 课 `【核心必学】` Reactor 线程模型与绝不阻塞 EventLoop 的铁律

Nginx、Redis、Netty 与 Node.js 的高性能骨架均源于 **主从 Reactor 模型**：

```text
Boss Reactor (1~2 线程)
  └─ accept() 监听端口 ──(轮询派发新连接)──► Worker EventLoop-1 (epoll_wait / 编解码)
                                         ├──► Worker EventLoop-2 (epoll_wait / 编解码)
                                         └──► Worker EventLoop-N (核数 × 1~2)
                                                     │
                                                     ▼ 异步投递耗时任务
                                              独立业务线程池 (DB / RPC / 加解密)
```

#### EventLoop 阻塞红线

- 1 个 EventLoop 线程往往同时托管数千条活跃连接。 如果在 EventLoop 上执行同步 SQL 查询、阻塞 HTTP 调用、`Thread.sleep()`、大 JSON 解析或重度加密压缩，整条线程上的数千名用户会同时卡死并触发连锁超时。
- 重 CPU 或阻塞 IO 任务一律丢进独立业务线程池或更换真异步驱动。

### 第 17 课 `【核心必学】` Linux `io_uring` 简介：共享环形队列与极低系统调用开销

即使用 `epoll`，每次 `read` / `write` 仍会触发用户态与内核态切换（syscall）。在开启 CPU 侧信道安全补丁（如 Spectre/Meltdown 缓解）后，高频 syscall 的 CPU 开销尤为明显。

- **`io_uring`（Linux 5.1+）机制**：内核与用户空间通过 `mmap` 共享两个无锁环形缓冲区——**提交队列 SQ（Submission Queue）** 与 **完成队列 CQ（Completion Queue）**。进程一次向 SQ 填充数十上百个读写/文件操作，仅调一次 `io_uring_enter`（配合内核线程 `IORING_SETUP_SQPOLL` 甚至可实现零 syscall 提交），完成后从 CQ 批量收割结果。
- **云上与安全限制**：部分公有云容器安全基线（Docker / K8s 默认 `seccomp` 配置）以及企业加固策略可能因历史内核漏洞而禁用 `io_uring` 系统调用，选型前须实测目标环境内核版本（建议较新的 LTS 内核并持续打安全补丁）及 `seccomp` 策略。

---

## 阶段四：三大现代后端网络框架对照与零拷贝（第 18–22 课）

### 第 18 课 `【核心必学】` Java `Netty` 核心抽象（`EventLoop / Channel / ByteBuf / Pipeline`）
#### 核心内容

**一句话：Java Netty 核心抽象（EventLoop / Channel。**

- Netty 将底层 `NIO / epoll` 抽象为四个协作组件：`Channel`（连接）、`EventLoop`（单线程循环调度器）、`ChannelPipeline`（入站/出站责任链：拆包器 → TLS → 编解码 → 业务 Handler）与 `ByteBuf`（分离读写指针 `readerIndex` / `writerIndex`，免去 JDK `ByteBuffer.flip()`）。

- **头号内存杀手（堆外 DirectBuffer 泄漏）**：Netty 默认使用池化堆外直接内存并基于引用计数 `refCnt` 手动释放。
- 使用原始 `ChannelInboundHandlerAdapter` 时若漏调 `ReferenceCountUtil.release(msg)`，JVM 堆监控看似健康但容器 RSS 会持续上涨直至 cgroup OOM（Exit 137）。

```java
// ❌ 错误：继承 ChannelInboundHandlerAdapter 后提前 return，未释放 ByteBuf 引用计数
public class LeakyHandler extends ChannelInboundHandlerAdapter {
    @Override
    public void channelRead(ChannelHandlerContext ctx, Object msg) {
        ByteBuf buf = (ByteBuf) msg;
        if (buf.readableBytes() < 4) {
            return; // 直接内存泄漏！
        }
        ctx.fireChannelRead(msg);
    }
}

// ✅ 正确：消费终止时继承 SimpleChannelInboundHandler 自动 release；
// 需向下游透传时使用 try/finally 或 ctx.fireChannelRead(msg) 移交所有权
public class SafeHandler extends SimpleChannelInboundHandler<ByteBuf> {
    private static final EventExecutorGroup BIZ_POOL = new DefaultEventExecutorGroup(16);

    @Override
    protected void channelRead0(ChannelHandlerContext ctx, ByteBuf msg) {
        byte[] copy = new byte[msg.readableBytes()];
        msg.readBytes(copy); // 在 EventLoop 快速拷走字节，绝不把堆外 ByteBuf 异步带进业务线程
        BIZ_POOL.execute(() -> handleBusiness(ctx, copy));
    }
}
```

#### 排障提示

排查疑似堆外泄漏时，在测试环境添加 JVM 参数 `-Dio.netty.leakDetection.level=paranoid` 捕获精确分配栈，定位后恢复默认 `simple` 避免影响线上吞吐。

#### 深度补强：`LengthFieldBasedFrameDecoder` 如何拆开粘包与半包

- TCP 是字节流，不保留应用消息边界。 发送端连续写两条消息，接收端可能一次读到一条半，也可能一次读到三条；如果协议用固定头部中的长度字段描述消息体，Netty 的 `LengthFieldBasedFrameDecoder` 就负责在字节流里找到完整帧、处理半包、丢弃或拒绝超长帧。
- 它不是业务反序列化器，解出来的 `ByteBuf` 还要校验魔数、版本、类型和 payload。

- 构造器最重要的五个参数是 `maxFrameLength`、`lengthFieldOffset`、`lengthFieldLength`、`lengthAdjustment`、`initialBytesToStrip`。
- 例如协议头为 2 字节类型、4 字节大端长度、payload 紧随其后，长度值表示 payload 长度：长度字段偏移为 2，长度为 4，调整值为 0，若要直接得到 payload 就 strip 6 字节。
- 若长度字段包含头部自身，调整值要根据 Netty 的公式设成负的头部长度；参数算错时表现为帧太长、帧太短或一直等不到数据，应该用单元测试覆盖边界字节。

```java
LengthFieldBasedFrameDecoder decoder =
        new LengthFieldBasedFrameDecoder(
                1024 * 1024, // maxFrameLength，必须先限制上限
                2,           // lengthFieldOffset
                4,           // lengthFieldLength
                0,           // lengthAdjustment
                6);          // initialBytesToStrip
pipeline.addLast("frame", decoder);
pipeline.addLast("handler", new BusinessHandler());
```

- 协议安全不能只靠 `maxFrameLength`。 攻击者可以发送一个看似合法但极大的长度，或用负长度、长度溢出、永不满足的半包拖住内存；应在解码前限制单连接缓冲、设置读空闲超时、对超长帧记录并关闭连接，异常路径释放 `ByteBuf`。
- `LengthFieldBasedFrameDecoder` 支持丢弃过长帧等模式，但默认行为和控制参数要按版本核对；业务 handler 不能假设 `ByteBuf` 已被复制成独立对象，异步处理前要 `retain` 或复制。

- 编码端通常配套 `LengthFieldPrepender`，但两端的字节序、长度含义、魔数和版本必须完全一致；HTTP/2、WebSocket 等已有标准帧协议时不要自定义长度头。
- 验证时用一次发送完整帧、逐字节发送、把两个帧粘在一个 buffer、长度超过上限、payload 为空和异常长度等场景测试，检查是否精确切分、无内存泄漏、异常连接能被隔离。
### 第 19 课 `【核心必学】` Go `netpoller` + Goroutine：用同步写法享异步性能

Go 运行时在标准库 `net` 包底层封装了跨平台的 **`netpoller`**（Linux 下为 `epoll`，macOS 为 `kqueue`，Windows 为 `IOCP`），并与 **`GMP` 调度器** 无缝联动：

- 业务 Goroutine 调用看似同步的 `conn.Read()` 时，若内核缓冲区尚无数据，运行时不会阻塞操作系统线程（M），而是将 fd 挂入 `netpoller`、停放（park）当前 Goroutine（G），立刻切去执行其他就绪协程。
- 后台 `netpoller` 收到网卡就绪通知后重新唤醒该 Goroutine，使其无缝恢复运行。
- **常见踩坑**：尽管网络 IO 不会阻塞 M 线程，但 **cgo 调用** 或高频阻塞文件 IO 会独占操作系统线程，可能导致 OS 线程数飙升。此外，启动海量 Goroutine 处理连接时若缺少池化与读写超时（`SetDeadline`），仍会引发协程泄漏和 OOM。

### 第 20 课 `【核心必学】` Rust `Tokio` 异步运行时与 `async/await` 零成本状态机

Rust 编译器将每个 `async fn` 静态展开为紧凑的状态机结构体（`Future`），在任务挂起时仅保存跨越 `.await` 的局部变量，无需像传统有栈协程那样为每个任务预分配独立栈内存。

- **惰性执行**：创建 `Future` 本身不执行任何逻辑，必须通过 `.await` 或 `tokio::spawn` 交给执行器驱动。
- **严禁阻塞 Worker 线程**：与 Netty 相同，不得在 `async` 上下文里调用 `std::thread::sleep`、`std::fs::read` 或长时间持有的 `std::sync::Mutex`；阻塞任务须交给 `tokio::task::spawn_blocking`。

```rust
use tokio::net::TcpListener;
use tokio::io::{AsyncReadExt, AsyncWriteExt};

// 生产中还需配置超时、背压信号量 (Semaphore) 与优雅停机信号
async fn run_echo() -> std::io::Result<()> {
    let listener = TcpListener::bind("127.0.0.1:9000").await?;
    loop {
        let (mut socket, _) = listener.accept().await?;
        tokio::spawn(async move {
            let mut buf = [0u8; 4096];
            while let Ok(n) = socket.read(&mut buf).await {
                if n == 0 || socket.write_all(&buf[..n]).await.is_err() {
                    break;
                }
            }
        });
    }
}
```

### 第 21 课 `【核心必学】` 零拷贝（Zero-Copy）：Kafka / Nginx 为什么发文件那么快？

将磁盘上的 1 GB 文件发送给客户端网卡时，传统 `read() + write()` 与零拷贝 `sendfile()` 的数据流向对比如下：

```text
【传统 read() + write()：4 次上下文切换 + 4 次拷贝（含 2 次 CPU 拷贝）】
磁盘 ──DMA──► 内核 PageCache ──CPU──► 用户态 buf ──CPU──► Socket 缓冲 ──DMA──► 网卡

【sendfile() + SG-DMA：2 次上下文切换 + 2 次 DMA 拷贝（0 次 CPU 字节拷贝）】
磁盘 ──DMA──► 内核 PageCache ──(仅传描述符与长度)──► 网卡 SG-DMA 引擎直接读发
```

- **常见技术选型**：Nginx 静态大文件传输启用 `sendfile on; tcp_nopush on;`；Kafka 底层 `FileRecords.writeTo` 依赖 Java `FileChannel.transferTo` 触发操作系统 `sendfile`；需要进程修改文件内容的小对象或共享索引场景则使用 `mmap`（注意缺页中断和文件映射过大引发的 RSS 上涨）。
- **边界限制**：若数据在出站前必须在应用层做 TLS 加密（除非启用内核态 kTLS）或 Gzip 动态压缩，字节流必须经过用户态 CPU 处理，传统 `sendfile` 将无法直接生效。

### 第 22 课 `【核心必学】` WebSocket / SSE / gRPC 流式长连接的内存与广播优化

构建百万在线弹幕、IM 聊天或实时行情网关时，普通短请求习惯会导致内存和 syscall 爆炸：
1. **单连接状态瘦身**：避免为每条连接挂接冗余 Map 或 64 KB 大读缓冲；每条连接多耗 10 KB，100 万连接就会额外吃掉 **10 GB 内存**。高并发网关常采用动态扩缩缓冲或全局共享读缓冲（读完按帧拷出）。
2. **广播写合并（Batching / Coalescing）**：高频行情 1 秒推送 100 次不如按 `50–100 ms` 窗口聚合为一批再一次性 `write()` flush，显著压低内核态切换与小包帧头损耗。
3. **剔除慢消费者（Slow Consumer）**：弱网客户端读取停滞时，服务端发送队列会持续积压。必须为每条连接设定待发缓冲水位上限（如 `Netty WRITE_BUFFER_WATER_MARK` 或有界 channel），一旦超限立即断开连接并让客户端重连同步最新快照，绝不允许少数慢连接拖垮整台节点。

---

## 阶段五：Linux 网络参数与压测验证（第 23–24 课）

### 第 23 课 `【核心必学】` 高并发服务端 `sysctl` 安全调优清单（只改懂的参数）

调优底线：**未观测到瓶颈不盲改**。以下为生产最常核查的 7 项安全基线，变更前先记录原值并灰度单机验证：

| 参数 | 常见默认风险 | 高并发参考值 | 解决什么问题 |
| :--- | :--- | :--- | :--- |
| `fs.file-max` / `LimitNOFILE` | 进程仅 `1024` | `262144` ~ `1048576` | 杜绝 `Too many open files` |
| `net.core.somaxconn` | 部分老内核仅 `128` | `4096` ~ `32768` | 防止 Accept 全连接队列溢出 |
| `net.ipv4.tcp_max_syn_backlog` | 易被突发握手打满 | `4096` ~ `16384` | 承接突发新建连与防 SYN 洪峰 |
| `net.ipv4.ip_local_port_range` | 仅约 2.8 万出站端口 | `1024 65535` | 扩大客户端/代理出站临时端口池 |
| `net.core.rmem_max / wmem_max` | 限死单连接吞吐上限 | 按 BDP 测算（如 `16777216`） | 跑满跨洋/高带宽长肥管道 |
| `net.ipv4.tcp_congestion_control` | 弱网下 CUBIC 降速 | `bbr`（配 `fq`） | 提升丢包/长距离链路吞吐 |
| `net.ipv4.tcp_fin_timeout` | 默认 `60s` | `15` ~ `30` | 加速回收 `FIN_WAIT_2` 孤儿连接 |

**严禁照抄的危险/废弃参数**：`net.ipv4.tcp_tw_recycle`（Linux 4.12 已删，会丢弃 NAT 后正常用户 SYN 包）；盲目设置超大 `tcp_rmem` 默认值（导致百万空闲连接吃爆物理内存）。

### 第 24 课 `【核心必学】` 用 `wrk` / `k6` / `ss` 做闭环压测（看 `P99` 别只看平均）

**平均值是最容易误导的指标**：若 99 个请求耗时 `5 ms`，1 个请求卡顿 `10,000 ms`，算术平均仅为 `105 ms`，但真实业务里每 100 名用户就有 1 名遭遇极端超时。

**k6 阶梯压测最小脚本（`load_test.js`）**：

```javascript
import http from 'k6/http';
import { check } from 'k6';

export const options = {
  stages: [
    { duration: '30s', target: 50 },   // 预热
    { duration: '60s', target: 200 },  // 稳态中压
    { duration: '60s', target: 500 },  // 逼近拐点
    { duration: '30s', target: 0 },    // 恢复观察连接释放
  ],
  thresholds: {
    http_req_failed: ['rate<0.01'],     // 错误率低于 1%
    http_req_duration: ['p(99)<200'],   // P99 低于 200ms
  },
};

export default function () {
  const res = http.get('http://127.0.0.1:8080/api/items/1');
  check(res, { 'status is 200': (r) => r.status === 200 });
}
```

**闭环压测 4 要素**：
1. 同步采集服务端 `P50 / P95 / P99 / P99.9`、错误率、实际 QPS 与 CPU/内存/GC/网卡指标。
2. 每次只修改 **1 个变量**（如连接池大小、Keep-Alive、`TCP_NODELAY` 或索引），留存前后对照。
3. 区分 **压测端瓶颈** 与 **服务端瓶颈**：若压测机 CPU 已跑满 100% 或自身 `TIME_WAIT` 耗尽，则数据失真。
4. 寻找容量拐点并在其下方留足 `30%–50%` 冗余，按此设置限流熔断阈值。

---

> **配套实战工程**：[backend-auth-outbox-starter](../../projects/backend-auth-outbox-starter/README.md) 可直接运行。建议动手：围绕 SQLite WAL、连接超时和重试设计压测。

#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：用 Go 写一个有界并发网关并压测 1000 次请求，验证慢请求、令牌桶和并发槽位触发 `429 + Retry-After`，同时收集 P99 与连接回收指标，防止 goroutine 无界增长。

**Lv1｜零基础最小版**

**要求**：Go 1.23+。先建目录：

```powershell
mkdir netio-backpressure-lab
cd netio-backpressure-lab
```

保存为 `main.go`。令牌桶控制平均速率，长度为 4 的信号量限制在途请求，两者任一满都快速拒绝：

```go
package main
import (
	"encoding/json"
	"log"
	"net/http"
	"sync/atomic"
	"time"
)
var inflight atomic.Int64
func writeJSON(w http.ResponseWriter, status int, body any) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(body)
}
func limited(next http.Handler, slots chan struct{}, tokens <-chan time.Time) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		select {
		case <-tokens:
		default:
			w.Header().Set("Retry-After", "1")
			writeJSON(w, http.StatusTooManyRequests, map[string]string{"error": "rate_limited"})
			return
		}
		select {
		case slots <- struct{}{}: // 并发槽位是第二个闸门，限速通过后仍不能超过同时在途数
			inflight.Add(1)
			defer func() { inflight.Add(-1); <-slots }() // 处理结束必须释放槽位，否则泄漏几次后服务会永久返回 busy
			next.ServeHTTP(w, r)
		default:
			w.Header().Set("Retry-After", "1")
			writeJSON(w, http.StatusTooManyRequests, map[string]string{"error": "busy"})
		}
	})
}
func main() {
	tokens := make(chan time.Time, 20) // 令牌桶初始容量为 20，允许短突发同时总量持续受限
	for i := 0; i < 20; i++ {
		tokens <- time.Now()
	}
	ticker := time.NewTicker(20 * time.Millisecond) // 定时器匀速补充令牌，用有界 channel 实现非阻塞限速
	defer ticker.Stop()
	stop := make(chan struct{})
	defer close(stop)
	go func() {
		for {
			select {
			case tick := <-ticker.C:
				select { case tokens <- tick: default: }
			case <-stop:
				return
			}
		}
	}()
	mux := http.NewServeMux()
	work := http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		time.Sleep(80 * time.Millisecond)
		writeJSON(w, http.StatusOK, map[string]string{"status": "done"})
	})
	mux.HandleFunc("/healthz", func(w http.ResponseWriter, r *http.Request) {
		writeJSON(w, http.StatusOK, map[string]int64{"inflight": inflight.Load()})
	})
	mux.Handle("/work", limited(work, make(chan struct{}, 4), tokens))
	log.Println("listening on 127.0.0.1:8080")
	log.Fatal(http.ListenAndServe("127.0.0.1:8080", mux))
}
```

**运行**：

```powershell
go run main.go
curl.exe -i http://127.0.0.1:8080/work
curl.exe -i http://127.0.0.1:8080/healthz
```

**预期输出**：单个 `/work` 在约 80ms 后返回 `HTTP/1.1 200 OK` 与 `{"status":"done"}`；`/healthz` 不经过限流中间件，返回 `{"inflight":0}` 且压测时仍可探测。短时间并发超过 4 个槽位或令牌耗尽时返回 `429` 与 `Retry-After: 1`。

**真实报错**：若 429 分支写完响应后忘记 `return`，服务日志会出现 `http: superfluous response.WriteHeader call`，客户端还可能收到两段拼接 JSON。原因是限流中间件继续执行了 `next`；**修法**：拒绝分支立即 `return`，并用 `httptest` 断言只调用一次 `WriteHeader`。

**Lv2｜进阶升级**

**目录**（网关、连接池、有界压测器、报告与运行手册分开）：

```text
netio-backpressure-lab/
├── cmd/gateway/main.go
├── cmd/loadtest/main.go
├── internal/limit/gate.go
├── internal/metrics/histogram.go
├── profiles/rps-50.json
└── docs/runbook.md
```

压测器不用“一请求一 goroutine”，而是固定 32 个 worker 从任务通道取活，统计 200/429 与耗时后排序求 P99。新建 `loadtest.go` 时在顶部声明 `package main`，导入 `io`、`net/http`、`sort`、`sync`、`time`，并在 `main()` 中调用 `runLoad`：

```go
var mu sync.Mutex

func runLoad(target string, total, workers int) (int, int, time.Duration) {
	jobs := make(chan int, workers)
	results := make(chan int, total)
	durations := make([]time.Duration, 0, total)
	var wg sync.WaitGroup
	client := &http.Client{Timeout: 2 * time.Second} // 压测客户端也设总超时，防止慢响应拖住 worker 到永久
	for i := 0; i < workers; i++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			for range jobs { // 固定数量 worker 从有界 job channel 消费，控制压测并发
				started := time.Now()
				resp, err := client.Get(target + "/work")
				status := 0
				if err == nil {
					status = resp.StatusCode
					_, _ = io.Copy(io.Discard, resp.Body) // 必须排空响应体，连接才能复用，且要显式关闭
					_ = resp.Body.Close()
				}
				mu.Lock()
				durations = append(durations, time.Since(started))
				mu.Unlock()
				results <- status
			}
		}()
	}
	for i := 0; i < total; i++ { jobs <- i }
	close(jobs)
	wg.Wait()
	close(results)
	ok, denied := 0, 0
	for status := range results {
		if status == http.StatusOK { ok++ } else if status == http.StatusTooManyRequests { denied++ }
	}
	sort.Slice(durations, func(i, j int) bool { return durations[i] < durations[j] })
	return ok, denied, durations[int(float64(len(durations))*0.99)-1] // 先排序再取索引，得到本次压测的真实 P99
}
```

真实项目需把 `durations` 汇聚用互斥锁或按 worker 分片，避免多个 goroutine 同时 append 同一 slice；连接池设置 `MaxIdleConns`、`IdleConnTimeout`，服务端设 ReadHeaderTimeout 与 WriteTimeout。

**Lv3｜准上线加固**

- `.env.example` 只声明监听地址、速率与超时，证书、上游凭据走密钥管理并加入 `.gitignore`；日志不打印完整请求头、Cookie 和连接地址中的用户信息。
- 每个请求带 `request_id`，JSON 日志记录状态、耗时、槽位使用率和拒绝原因；`/healthz` 查进程，readiness 查监听与限流器，指标暴露 P99、429、goroutine 与空闲连接数。
- 客户端连接池设上限和空闲回收，上游请求按 context 设总超时；重试只针对幂等请求并带抖动与 `Retry-After`，`SIGTERM` 停止收新连接并等待在途请求。
- 入参限制方法、路径和请求体大小，所有下游查询参数化并按调用方鉴权；只监听内网，代理头白名单化，限流键避免被伪造 IP 绕过，调试端口禁止公网暴露。
- CI 跑 1000 请求压测、`-race`、goroutine 泄漏和 429 比例门禁；固定 Go 模块版本与压测参数，镜像发布保留上一版，P99 回退超阈值自动回滚；配套工程见 [Go API 网关骨架](../../projects/mini-http-api-go-starter/README.md)。
- **验收 1**：1000 次压测中全部 goroutine 在结束后归零，429 响应都带 `Retry-After`，健康检查在压测中仍可在超时内返回。**验收 2**：并发度从 8 提到 200 时 P99 不因排队无界增长，槽位占用稳定不超过 4，客户端无连接泄漏。
- **简历**：用 Go 实现令牌桶与有界信号量背压网关，固定 worker 压测 1000 请求并建立 goroutine/P99/429 门禁，让高并发过载时快速返回且资源不泄漏。

## 附录 A：TCP 常用排障命令速查

| 排障场景 | 推荐命令 | 关键判定信号 |
| :--- | :--- | :--- |
| **全局连接状态汇总** | `ss -s` | 对比 `estab`、`timewait`、`orphaned` |
| **查全连接队列溢出** | `ss -lnt '( sport = :8080 )'` + `nstat -az TcpExtListenOverflows` | `Recv-Q ≈ Send-Q` 且溢出计数递增 |
| **定位 `CLOSE_WAIT` 泄漏进程** | `ss -tanp \| grep CLOSE-WAIT` | 直接输出未关连接的 PID 与进程名 |
| **看实时重传与 RTT** | `ss -tin` / `nstat -az TcpRetransSegs TcpOutSegs` | 重传率 > 1% 重点怀疑弱网或网卡丢包 |
| **抓包还原握手与 RST** | `tcpdump -i any port 8080 -nn -c 5000 -w cap.pcap` | 回放至 Wireshark 过滤 `tcp.flags.reset==1` |

### 附录：速查表与自查清单（合并）

#### 附录 B：配套阅读

- 向上衔接 [《服务端性能调优与排障》](../backend-perf-troubleshooting-course/服务端性能调优_可观测性与线上排障实战_Profiling_GC_eBPF教程.html) 与 [《分布式系统深入》](../distributed-systems-consensus-course/分布式系统深入_CAP_Raft_分布式锁_事务_幂等与容错教程.html)。

#### 附录 C：Linux 内核连接排障与 Python `asyncio` 并发限流实操

```bash
# 排查端口连接态、全连接队列溢出与 TIME_WAIT 压力
ss -s
ss -lnt '( sport = :8080 )'
nstat -az TcpExtListenOverflows TcpExtListenDrops
```

```python
# 用 Semaphore 控制下游最大并发，绝不在事件循环中调用阻塞 time.sleep()
import asyncio
import time

async def fake_io(idx: int, sem: asyncio.Semaphore) -> str:
    async with sem:
        await asyncio.sleep(0.05)  # 非阻塞 IO 等待
        return f"req-{idx}:ok"

async def main() -> None:
    t0 = time.perf_counter()
    sem = asyncio.Semaphore(20)
    results = await asyncio.gather(*(fake_io(i, sem) for i in range(100)))
    elapsed = (time.perf_counter() - t0) * 1000
    print(f"完成 {len(results)} 个请求，耗时 {elapsed:.1f} ms（理论 ~250ms）")

if __name__ == "__main__":
    asyncio.run(main())
```

#### 附录 D：五级阶梯通关实验（可跑 · 可验）

以下 4 个实验仅使用 Python 标准库，可按阶梯逐个运行验证：

#### R3 定向补强 · high-concurrency-net-io-course

##### 反适用边界：什么时候不要用
- 线程多不等于并发高，阻塞磁盘、锁等待或下游连接池满时继续加线程，改用可观测的瓶颈与有界队列。 非阻塞 I/O 也没有让 CPU 变快，每连接一次零拷贝不等于业务少复制。 把消息无限塞进内存等待发送会造成 OOM；应当设队列上限、背压、降级或拒绝。
- 小服务没有高吞吐压力时改用普通阻塞服务器更易查错，不为“支持百万连接”牺牲正确性。

##### 官方工具清单
- **Linux `ss`、`perf`、`strace` 官方资料**：看连接状态、系统调用和热点；`strace` 有开销，只短时筛选线程。
- **Wireshark/tcpdump 官方文档**：验证重传、窗口与 RST；只抓自有测试流并限包长。
- **k6/wrk2 等官方压测工具**：控制连接数与到达率、记录尾延迟和错误，不把尽力压测误当固定速率。
- **OpenTelemetry/JMIC 或语言运行时分析器**：把连接等待、事件循环、线程池和 GC 对齐。

##### 最小实践闭环：有界回显服务的背压
实现固定线程/事件循环的小服务，慢客户端先塞满发送缓冲，再观察服务端内存与输入暂停。把每个连接上限、总缓冲上限和超时写清，超限时关闭并记录原因；随后对一个永不完成的缓冲操作证明流量不会拖垮其他连接。完成证据包括连接数、排队时间、拒绝率、内存峰值和取消行为，以及高并发下仍能完成小请求的结果。

##### 闭卷自测
<details class="qa-box">
<summary>1. 为什么 `select` 与 epoll 的差别不只在数量？</summary>
<p>就绪通知与扫描开销不同，但 epoll 仍要求应用及时消费并管理注册。大连接数也不保证更快。</p>
</details>
<details class="qa-box">
<summary>2. 写缓冲大，为什么可能拖垮服务？</summary>
<p>它占用每连接内存，慢读者让数据累积。应设全局与单连接限额并背压。</p>
</details>
<details class="qa-box">
<summary>3. 客户端超时后请求会停吗？</summary>
<p>不保证。服务可能已收到或仍在执行，需要取消传播和业务幂等。</p>
</details>

### 阶梯 1（零基础 → 入门）：算清 C10K 的缓冲内存账

```python
for conns, buf_kb in [(10_000, 8), (1_000_000, 8)]:
    print(conns, "连接 ×", buf_kb, "KB =", round(conns * buf_kb / 1024, 1), "MB")
```

预期：`10000 × 8KB = 78.1 MB`；`1,000,000 × 8KB = 7812.5 MB`（说明为何 C10M 不能沿用一连接一线程与过大默认缓冲）。
**验收**：脱稿说明“C10K 最先遇到的 4 个资源瓶颈分别是什么”。

### 阶梯 2（入门 → 进阶）：20 行 `selectors` 单线程 echo server

```python
import selectors, socket
sel = selectors.DefaultSelector()
ls = socket.socket()
ls.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
ls.bind(("127.0.0.1", 9000))
ls.listen()
ls.setblocking(False)
sel.register(ls, selectors.EVENT_READ)
while True:
    for key, _ in sel.select():
        if key.fileobj is ls:
            c, _ = ls.accept()
            c.setblocking(False)
            sel.register(c, selectors.EVENT_READ)
        else:
            data = key.fileobj.recv(1024)
            if not data:
                sel.unregister(key.fileobj)
                key.fileobj.close()
            else:
                key.fileobj.sendall(data)
```

**验收**：分别启动服务端与 `nc 127.0.0.1 9000` 完成双向回显；讲清单线程为何能同时维护多条连接，以及若把阻塞操作塞进 `recv` 分支会产生什么后果。

### 阶梯 3（进阶 → 深入）：`asyncio.Semaphore` 限流与不阻塞事件循环

```python
import asyncio, time

async def worker(sem, i):
    async with sem:               # 同时最多 5 个在跑
        await asyncio.sleep(0.01) # 非阻塞等待；不可替换为 time.sleep 或同步查库
        return i

async def main():
    sem = asyncio.Semaphore(5)
    t = time.perf_counter()
    await asyncio.gather(*(worker(sem, i) for i in range(20)))
    print(round(time.perf_counter() - t, 3), "s")

asyncio.run(main())
```

预期：20 个任务 / 并发 5 → 约 `0.04 s`（分 4 批 × 10ms）；将 `Semaphore(5)` 改为 `20` → 约 `0.01 s`。
**验收**：区分 `Semaphore` 与 TCP 全连接队列各自拦截的层次；解释为何同步 `time.sleep` 会冻结整个事件循环。

### 阶梯 4（深入 → 精通）：交一份可复跑的压测对比报告

- 用 `wrk` 或 `k6` 压测自有接口，记录并发数、持续时长、**P99**、错误率与实际 QPS；附上改动前后对照组（如启用 Keep-Alive 连接池、调整 backlog、关闭 Nagle 等）以及异常时 `ss -s` / `ss -lnt` 输出。 **验收**：一页以内 Markdown（含命令、原始输出、结论与未验证项）。
- 无实测数据不要标记“高并发完成”。

---

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. 大量 **`TIME_WAIT`** 多由短连接未开启 Keep-Alive 连接池引发；大量 **`CLOSE_WAIT`** 属于代码漏调 `close()` 导致的 fd 泄漏，不可盲抄废弃的 `tcp_tw_recycle`。
2. Reactor / Netty EventLoop / Tokio `async` 线程中禁止执行同步 SQL、大锁、磁盘阻塞读写或 `sleep`，阻塞操作统一路由至独立业务池或 `spawn_blocking`。
3. 发布滚更严格遵循 `置 /readyz 失败 → 等 LB 摘流 → 宽限等存量请求完成 → 关池退出`，避免发布窗口出现毛刺 502。

### 二、新人高频故障与排查顺序
> ⚠️ 典型事故：Netty 在 EventLoop 中执行同步查库导致全节点超时；仅放大应用 `backlog` 忽略 `somaxconn` 导致全连接溢出；长连接未设闲置超时与慢消费者水位导致内存缓慢爬升 OOM。排查顺序：① `ss -s` 与 `nstat -az` 确认队列溢出/`TIME_WAIT`/`CLOSE_WAIT`；② 用火焰图确认 EventLoop 是否被阻塞；③ 核查堆外内存与发送缓冲水位。

### 三、随身工具箱与组合用法
- `ss -s` / `ss -lnt` / `nstat`（毫秒级核查 TCP 状态、全连接队列溢出与重传）
- `wrk` / `k6`（关注 P95/P99 长尾延迟与拐点而非平均值）
- `tcpdump` + **Wireshark**（抓包还原重传、RST 与 TLS/HTTP/2 交互）

> **组合口诀**：先采集指标确认瓶颈（连接状态/队列/重传/延迟）→ 再优化连接池、零拷贝与背压边界 → 单变量阶梯压测验证 P99。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`TCP`** | Transmission Control Protocol | 可靠传输协议：先握手、丢包重传，适合网页和文件 |
| **`TLS`** | Transport Layer Security | 传输层安全加密协议，给网络连接上锁（SSL 的现代版） |
| **`RTT`** | Round-Trip Time | 往返耗时：请求从发出到收到回复的毫秒数 |
| **`HTTP/2`** | HTTP version 2 | 支持多路复用的升级版网页协议，同连接可并行传多个资源 |
| **`HTTP`** | HyperText Transfer Protocol | 网页明文传输协议，浏览器和服务器沟通的基础规则 |
| **`UDP`** | User Datagram Protocol | 快速无连接协议：低延迟不保必达，适合音视频和游戏 |
| **`P99`** | 99th Percentile Latency | 99% 的请求都比它快，专门抓最慢 1% 长尾延迟 |
| **`OOM`** | Out Of Memory | 内存溢出：程序吃光内存被系统强杀 |
| **`mTLS`** | Mutual TLS | 双向 TLS：客户端和服务器互相验证证书 |
| **`gRPC`** | gRPC Remote Procedure Call | 高性能服务间调用框架，微服务内部常用 |
| **`QUIC`** | Quick UDP Internet Connections | 新一代快速加密传输协议，HTTP/3 的底座 |
| **`QPS`** | Queries Per Second | 每秒请求/查询数，衡量系统压力 |
| **`NAT`** | Network Address Translation | 网络地址转换：让多台设备共用一个公网 IP 上网 |
| **`HTTP/3`** | HTTP version 3 | 跑在 QUIC（UDP）上的新一代网页协议，弱网更稳 |


### 精通级毕业验收项目与交付标准（高并发网络编程与服务端 IO 深入：TCP / TLS / HTTP/2・3 / epoll / Netty / io_uring）

- **综合实战任务**：完成一次分布式故障演练设计（超时、丢包、节点宕机、队列积压）与恢复步骤。核心检验术语：`TCP`、`TLS`、`RTT`、`HTTP/2`。
- **安全与边界红线**：变更与演练先在隔离预发环境验证，保留逃生通道。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 明确量化 SLA/SLO/RPO/RTO 指标并给出可落地的熔断降级参数 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 只画高大上架构图，出事时说不清先看哪条监控、怎么止损回滚 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
