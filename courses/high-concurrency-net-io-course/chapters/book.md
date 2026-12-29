# 高并发网络编程与服务端 IO 深入：TCP / TLS / HTTP/2・3 / epoll / Netty / io_uring

> **官方权威文档直链**（适配基线：`Linux 6.x · epoll / io_uring · HTTP/2 (RFC 9113) · HTTP/3 (RFC 9114) · TLS 1.3 (RFC 8446)` · 核验 `2026-12`）：[Linux man pages (epoll)](https://man7.org/linux/man-pages/man7/epoll.7.html) · [liburing / io_uring 文档](https://kernel.dk/io_uring.pdf) · [Netty 官方文档](https://netty.io/wiki/) · [RFC 9114 (HTTP/3)](https://datatracker.ietf.org/doc/html/rfc9114) · [Cloudflare Learning TLS 1.3](https://www.cloudflare.com/learning/ssl/what-happens-in-a-tls-handshake/)
> *安全提示：内核参数 `sysctl` 调优切勿盲目照搬网上陈旧博客（例如已废弃且破坏 NAT 的 `net.ipv4.tcp_tw_recycle`！）；所有调优必须在压测环境对照指标验证。*

> **前置知识与本课定位**：请先掌握 [《计算机网络、OS 与系统设计》](../network-os-sysdesign-course/计算机网络_OS_消息队列与系统设计深入教程.html) 及 [《Linux 基础》](../linux-ubuntu-course/Linux_Ubuntu_零基础到求职完整教程.html)。本课回答**高级后端与面试最核心的底层问题**：一台 4 核 8G Linux 服务器凭什么能同时扛住 10 万条长连接？为什么压测时突然报错 `Cannot assign requested address` 或延迟飙升？

## 阶段一：TCP 内核状态机与连接调优（第 1–6 课）

### 第 1 课 `【核心必学】` 从 C10K 到 C10M：限制并发的到底是什么？
很多人以为高并发服务器最先扛不住的是 CPU，其实真到了 1 万 / 100 万连接现场，先炸的往往是这 4 样：
1. **文件描述符上限（`ulimit -n`）**：Linux 里一切 Socket 都是文件描述符（fd），系统默认软限制常只有 `1024`——第 1025 个用户连上来直接报 `Too many open files`！
2. **内核 Socket 收发缓冲区内存**：假设每条连接默认收发缓冲合计 `8–16 KB`，`100 万` 条空连接光内核缓冲就吃掉 **`8–16 GB` 内存**！
3. **线程栈内存与上下文切换风暴**：“一个连接开一个线程”模式下，1 条线程栈默认 `1 MB`，`1 万` 个线程就要 `10 GB` 内存，CPU 光在切换线程寄存器就忙到没空跑业务！
4. **出口临时端口耗尽**：作为客户端/反向代理连同一个上游 `IP:Port` 时，Linux 默认 `ip_local_port_range` 只有约 2.8 万个可用端口——短连接不复用瞬间报 `Cannot assign requested address`！

### 第 2 课 `【核心必学】` Socket、Accept 队列与全连接溢出丢包（`backlog`）
TCP 三次握手完成后，连接并不是瞬间就交给业务代码的，它要经过内核里的 **两个队列**：
- **半连接队列（SYN Queue）**：存放收到 `SYN` 还没收到最后 `ACK` 的连接。遇到恶意 SYN Flood 攻击打满队列时，开启 **`net.ipv4.tcp_syncookies = 1`** 可无状态校验放行正常握手。
- **全连接队列（Accept Queue）**：存放已完成三次握手、正排队等进程 `accept()` 取走的连接！**实际容量 = `min(代码 listen(backlog), net.core.somaxconn)`**（千万别只在 Nginx 里写 `backlog=65535` 却忘了调 `somaxconn`！）。
- **排障铁证**：当线上出现“莫名其妙 1 秒 / 3 秒偶发超时，但业务日志压根没收到请求”时，立刻跑 `ss -lnt` 看 `Recv-Q` 是否逼近 `Send-Q`，并查 `nstat -az TcpExtListenOverflows` 是否持续上涨！

### 第 3 课 `【核心必学】` `TIME_WAIT` 与 `CLOSE_WAIT`：排障一眼定生死
线上执行 `ss -s` 看到连接数飙升，**看清状态名 3 秒就能锁定锅在谁身上**：
- **大量 `TIME_WAIT`**：只有 **主动调用 `close()` 关闭连接的一方** 才会进入 `TIME_WAIT` 并等待 **`2MSL`（Linux 默认 60 秒）**——目的是确保最后一个 ACK 对方收到，并让网络里迷路的旧包自然消亡防止串到新连接！**典型根因**：你的后端高频短连调下游 HTTP/Redis 且**没开 Keep-Alive 连接池**！**正道解法是开启连接池复用**，绝不要抄十年前老博客乱开 `net.ipv4.tcp_tw_recycle`（该参数会破坏 NAT 出口多用户握手，已在 Linux 4.12 彻底删除！）。
- **大量 `CLOSE_WAIT`**：说明 **对方已经先发 FIN 断开了，但你自己的代码忘了调用 `close()` 释放 fd！** 100% 是代码泄漏 Bug（如 HTTP 响应体没读完/关闭、没写 `finally/defer`），改内核参数毫无用处！

### 第 4 课 `【核心必学】` Nagle 算法、`TCP_NODELAY` 与粘包/半包真相
TCP 本质是**没有消息边界的连续字节流**，就像一根水管里流过的水，根本不存在“包 A”和“包 B”的物理分隔。所谓“粘包 / 半包”，其实是应用层自己没约定怎么切帧！
- **主流 3 种切帧协议**：① **定长消息**（浪费带宽）；② **分隔符切帧**（如 HTTP Header 的 `\r\n\r\n`、Redis RESP 协议）；③ **长度前缀（Length-Prefixed，强烈推荐！）**——固定 4 字节大端整数写明 Body 长度 + 真实载荷，gRPC/Protobuf/Kafka/绝大多数自研 RPC 全这么干！
- **40ms 延迟幽灵**：Linux 默认开着 Nagle 算法（攒小包一起发），碰到对端 TCP 延迟确认（Delayed ACK 40ms），交互式请求会白白卡满 **40ms**！IM/RPC/游戏服务端几乎一律设置 **`setsockopt(TCP_NODELAY = 1)`** 关闭 Nagle。

### 第 5 课 `【核心必学】` 拥塞控制、BBR 与长肥管道（BDP）
传统丢包驱动拥塞算法（如 CUBIC）只要看到偶尔 1% 弱网丢包就以为“堵车了”，立刻把发送窗口砍半——在跨洋链路或移动 5G 弱网下吞吐暴跌。
- **`BBR`（Bottleneck Bandwidth and RTT）**：Linux 4.9+ 内置，主动估算真实瓶颈带宽与最小 RTT 来精准控制发包节奏，高丢包长距离链路吞吐与低延迟提升极明显！
- **带宽时延积 `BDP = Bandwidth × RTT`**：想要跑满跨洋大带宽（如 `1 Gbps` × `100 ms` = **`12.5 MB`** 在途数据！），你必须确保 `rmem_max / wmem_max / tcp_rmem / tcp_wmem` 足够容纳这 12.5 MB，否则窗口再怎么调也跑不满管道！

### 第 6 课 `【核心必学】` 长连接心跳、Idle 检测与连接池健康检查
别以为 TCP 连接只要不主动 `close()` 就会永远活着！运营商 NAT 网关、办公室路由器和云负载均衡（SLB/ALB）通常会在连接 **静默 60–300 秒** 后悄悄把映射表删掉（**不发任何 RST/FIN！**），导致客户端以为还在连、发包却石沉大海直到超时。
- **长连接保活三件套**：① **应用层轻量心跳 Ping/Pong**（间隔通常 15–30s，别太指望默认 2 小时才触发的 TCP KeepAlive！）；② **读写 Idle 超时剔除**（连续 3 次没回 Pong 主动摘除清理防僵尸连接）；③ **客户端指数退避重连 + 随机 Jitter**（防机房闪断后 10 万客户端同一秒疯狂撞死网关！）。

## 阶段二：TLS 1.3、mTLS、HTTP/2 与 HTTP/3（第 7–11 课）

### 第 7 课 `【核心必学】` TLS 1.3 握手优化：从 2-RTT 降到 1-RTT 与 0-RTT 风险
TLS 1.3（RFC 8446）大幅瘦身了密码套件（砍掉老旧不安全的 RC4、SHA-1、静态 RSA 密钥交换），**强制启用基于 ECDHE 的前向保密（PFS）**——即使未来服务器私钥不幸泄露，黑客也解不开今天抓到的历史流量！
- **握手速度飞跃**：常规新连接只需 **1 个 RTT** 即可完成密钥协商并传输加密数据（TLS 1.2 需 2 个 RTT）。
- **⚠️ 致命安全警示**：TLS 1.3 支持会话恢复时的 **`0-RTT Early Data`**，但它**无法天然防重放攻击**！因此只允许用于绝对幂等且无副作用的只读请求，**严禁用于下单、扣款、发消息、修改密码等任何写接口！**

### 第 8 课 `【核心必学】` mTLS（双向认证）与证书轮换自动化
普通 HTTPS 只验证“服务器是真的”，而 **mTLS（Mutual TLS）** 在零信任微服务内网里要求**客户端和服务端双方互相验证数字证书**，哪怕内网某台无关机器误扫接口或被侵入，没有合法客户端证书连 TLS 握手都过不去（常见于 Istio/Envoy 服务网格、银行回调网关）。
- **运维头号杀手**：**SSL/TLS 证书过期** 每年都在拖垮无数大厂！生产环境务必通过 `cert-manager` / ACME 自动签发续期，并在 Prometheus/监控系统里盯死 **`证书剩余有效期 < 30 天` 强制告警**。

### 第 9 课 `【核心必学】` HTTP/1.1 → HTTP/2 多路复用与队头阻塞真相
HTTP/1.1 想并发拉取 20 张图片，浏览器不得不对同一域名硬开 6 条 TCP 连接还容易撞上应用层队头阻塞。
- **HTTP/2 三大法宝**：① **二进制分帧（Binary Frame）** 与多路复用（Multiplexing）——在**同一条 TCP 连接**里交错并发传输几十个 Stream 流；② **HPACK 头部压缩**（大幅削减重复 Cookie/User-Agent 体积）；③ 合理的流控制与优先级。
- **残酷天花板**：一旦弱网丢了 **1 个 TCP 包**，Linux 内核 TCP 栈必须停住后面所有字节等待重传——**整条 TCP 连接上的所有 HTTP/2 流一起卡住**（传输层队头阻塞）！

### 第 10 课 `【核心必学】` HTTP/3 与 QUIC（基于 UDP）：为何能终结 TCP 队头阻塞？
HTTP/3（RFC 9114）干脆抛弃了历史包袱沉重的 TCP，改在 **UDP** 之上构建 **`QUIC`** 协议：
1. **彻底独立的多路流**：Stream A 丢了一个包只需重传 Stream A，同连接上的 Stream B/C 毫无影响！
2. **原生内置 TLS 1.3**：握手与传输加密融为一体，建连更快。
3. **连接迁移（Connection ID）**：手机用户在电梯口从 Wi-Fi 切到 5G 时 IP 地址变了，但 **`Connection ID` 没变**——视频通话/下载无缝不断连！**注意**：部分老旧企业防火墙可能限速或屏蔽 UDP 443，生产环境仍需保留 HTTP/2 自动回退。

### 第 11 课 `【核心必学】` 背压（Backpressure）、优雅限流与优雅停机（Graceful Shutdown）
如果上游 10,000 QPS 持续猛推，而下游 DB 只能消费 3,000 QPS，**千万别用无界内存队列硬接！** 几分钟后内存一定涨爆触发 OOM Killer 整个进程当场暴毙。正确做法是设 **有界队列 + 明确背压/拒绝（返回 HTTP `429` 或 gRPC `RESOURCE_EXHAUSTED`）**。
- **零 502 优雅停机 4 步曲（收到 `SIGTERM` 后）**：① 立刻把 `/healthz` 切失败或通知负载均衡摘除流量；② 等几秒让在途 LB 路由刷新完成；③ 停止接收新连接，**宽限 15–30 秒把正在处理的请求跑完**；④ 刷盘日志、关闭连接池安全退出！

<details>
<summary>自测：线上某微服务出现 3 万个 CLOSE_WAIT 连接，第一反应应该改 Linux 内核参数还是查业务代码？</summary>
查业务代码！CLOSE_WAIT 说明对端已发送 FIN 断开连接，但本端进程没有调用 socket.close() 释放连接（常见于 HTTP 响应体未读取/关闭、连接池归还漏写 finally/defer）。改内核参数治标不治本。
</details>

## 阶段三：IO 多路复用、Reactor 与 `io_uring`（第 12–17 课）

### 第 12 课 `【核心必学】` 互动对比器：BIO / NIO / `epoll` / Reactor / `io_uring` 与内存估算
不同连接规模和延迟目标下，各种 IO 模型该怎么选？点下方工具一键对比内核开销与内存账本：

<!-- WIDGET:io_model_lab -->

### 第 13 课 `【核心必学】` Linux 5 种 IO 模型（阻塞 / 非阻塞 / 多路复用 / 信号驱动 / 异步）
读透任何 IO 模型只需盯住 **一次 `recv()` 的两个阶段**：① **等数据到达内核 Socket 缓冲区**；② **把数据从内核态拷贝到用户态内存**。
- 传统 **BIO**：两阶段全程傻等（线程挂起）；
- **NIO 非阻塞**：阶段一不断轮询耗爆 CPU；
- **IO 多路复用（`select / poll / epoll`）**：用一个线程同时盯住 10 万个 fd 哪个就绪（**依然是同步 IO**，因为阶段二 `read()` 拷贝还是自己调！）；
- **真正异步 IO（Linux 5.1+ `io_uring`）**：你提交读请求后立刻去干别的，内核把两阶段全干完放进完成队列通知你！

### 第 14 课 `【核心必学】` `select` / `poll` 为什么输给 `epoll`？
- **`select`**：默认硬上限 **`1024` 个 fd**，每次调用都把整张 fd 位图从用户态全量拷贝进内核、再 **`O(n)`** 逐个扫一遍看谁就绪！10 万连接下哪怕只有 3 个连接有数据也得全扫！
- **`poll`**：改成链表取消了 1024 硬上限，但依然免不了全量拷贝和 **`O(n)` 线性扫描**。
- **`epoll` 三板斧（`epoll_create / epoll_ctl / epoll_wait`）**：内核里用 **红黑树** 管理全部监控 fd（增删改 `O(log N)`），再用 **就绪双向链表** 挂接活跃事件（网卡中断回调直接挂入！）——**`epoll_wait` 只返回真正活跃的连接，效率 `O(活跃数)`！**

### 第 15 课 `【核心必学】` `epoll` 边缘触发（`ET`）vs 水平触发（`LT`）
这是无数 C++/Go/Java 底层开发者栽过跟头的经典开关：
- **`LT`（Level-Triggered 水平触发，默认且更稳妥）**：只要接收缓冲区里还剩 1 字节没读完，下次 `epoll_wait` 会**不断重复提醒你**，绝不容易丢消息。
- **`ET`（Edge-Triggered 边缘触发，极致高性能）**：只在状态“从空变有”那一刻通知你 **唯一一次！** 因此使用 `ET` **必须配合非阻塞 Socket，且在 `while` 循环里一次性读干净直到返回 `EAGAIN / EWOULDBLOCK`**——少读半包，剩下的数据就会永远躺在缓冲里饿死！

### 第 16 课 `【核心必学】` Reactor 线程模型与绝不阻塞 EventLoop 的铁律！
现代高性能网络框架（Netty / Redis / Nginx / Node.js）几乎全部基于 **主从 Reactor 模型**：
- **Boss Reactor 线程组**：只干一件事——不断 `accept()` 接收新连接并派发给 Worker；
- **Worker EventLoop 线程组**（数量常设 `CPU 核数 × 1 ~ 2`）：专管监听读写就绪、编解码与轻量协议路由。
- **生死红线**：**绝对禁止在 EventLoop 线程里跑同步 SQL 查询、调用阻塞 HTTP 客户端、写 `Thread.sleep()`、或执行高耗时加密压缩！** 因为 1 个 EventLoop 身上挂着几千条连接，一堵就是几千人集体假死超时！重任务一律扔进独立 **业务线程池** 或改用真异步驱动！

### 第 17 课 `【核心必学】` Linux `io_uring` 简介：共享环形队列与极低系统调用开销
哪怕是 `epoll`，每次读/写依然要频繁触发 `syscall` 系统调用，而随着 Meltdown/Spectre 安全补丁上线，一次系统调用上下文切换代价变高了很多。
- **`io_uring`（Linux 5.1+）革新**：在用户态与内核态之间直接共享 **SQ（提交队列）+ CQ（完成队列）两块无锁环形内存缓冲区**！应用批量塞进 100 个读写任务，只需一次 `io_uring_enter`（开启 `SQPOLL` 甚至零 syscall！）内核就并发异步完成磁盘+网络 IO 并写回 CQ。
- **云上现实提醒**：部分受限容器平台/安全基线默认通过 `seccomp` 禁用 `io_uring` 系统调用，选型前务必确认目标内核版本与安全策略！

## 阶段四：三大现代后端网络框架对照与零拷贝（第 18–22 课）

### 第 18 课 `【核心必学】` Java `Netty` 核心抽象（`EventLoop / Channel / ByteBuf / Pipeline`）
Netty 把复杂的 `NIO/epoll` 封装成了极其优雅的四大组件：`Channel`（连接抽象）、`EventLoop`（单线程循环调度器）、`ChannelPipeline`（像洋葱一样的责任链：粘包拆包 → TLS 解密 → 编解码 → 业务 Handler）、**`ByteBuf`**（读写双指针缓冲，免去老 JDK `ByteBuffer.flip()` 折磨！）。
- **第一内存杀手**：Netty 默认使用 **堆外直接内存（DirectBuffer）** 并靠 **引用计数 `refCnt` 手动释放**（继承 `SimpleChannelInboundHandler` 会自动 release，但用原始 `ChannelInboundHandlerAdapter` 漏调 `ReferenceCountUtil.release(msg)` 就会导致 **堆外内存泄漏把容器 OOM Kill，而 JVM 堆监控看起来还空得很！**）。

### 第 19 课 `【核心必学】` Go `netpoller` + Goroutine：用同步写法享异步性能
为什么 Go 写高并发服务端既快又不容易写乱？因为 Go 运行时把 **`epoll / kqueue / IOCP` 巧妙藏进了 `netpoller`** 配合 **`GMP` 协程调度器**：
- 当某个 Goroutine 调用看似同步阻塞的 `conn.Read()` 而内核还没数据时，Go 底层并不傻等阻塞操作系统线程，而是**悄悄把 fd 注册进 `netpoller` 并挂起该协程**，立刻让出 CPU 线程去跑别的协程；等网卡数据到达时 `netpoller` 再精准唤醒它！
- **结果**：代码写起来像古老 BIO 一样清晰直白（告别回调地狱！），并发吞吐却媲美复杂 Reactor 框架！

### 第 20 课 `【核心必学】` Rust `Tokio` 异步运行时与 `async/await` 零成本状态机
Rust 把每个 `async fn` 在编译期直接翻译成一个紧凑的 **状态机结构体（`Future`）**，无需像 JVM 那样为每个异步任务开堆上厚重栈帧。
- **核心注意点**：① Rust `Future` 是 **惰性的**（不 `.await` 或 `spawn` 就什么都不执行！）；② 和 Netty 一样严守铁律——**绝不在 async 任务里阻塞调用 `std::fs::read`、阻塞 `std::sync::Mutex` 或 `thread::sleep`**，阻塞工作必须放进 `tokio::task::spawn_blocking` 专用线程池！

### 第 21 课 `【核心必学】` 零拷贝（Zero-Copy）：Kafka / Nginx 为什么发文件那么快？
想把硬盘上的 1 GB 大文件发到网卡，传统 `read() + write()` 极其浪费 CPU：
- **传统拷贝路径**：硬盘 → DMA 拷至内核 PageCache → **CPU 拷至用户态 buffer** → **CPU 再拷回内核 Socket 缓冲** → DMA 拷至网卡（**4 次上下文切换 + 4 次数据拷贝**！）。
- **零拷贝加速（`sendfile` / `mmap` / `splice`）**：数据根本**不用绕去用户态转一圈！** 内核直接把 PageCache 描述符交给网卡 DMA 引擎发走（配合硬件 SG-DMA 甚至只剩 **2 次切换 + 2 次 DMA 拷贝，零 CPU 字节搬运！**）——这就是 Nginx 传静态大文件、Kafka 百万级吞吐消息的物理底牌！

### 第 22 课 `【核心必学】` WebSocket / SSE / gRPC 流式长连接的内存与广播优化
做百万在线弹幕、IM 聊天或实时行情推送时，别把每条连接当“普通短请求”对待：
1. **单连接内存瘦身**：千万别为每条连接塞进几十 KB 的无用上下文 Map 或大读缓冲——每多 10 KB，100 万连接就白烧 **10 GB 内存**！
2. **广播写合并（Batching）**：高频行情 1 秒推 100 次不如聚合按 100ms 批量 flush 一次，系统调用开销骤降 10 倍！
3. **踢掉慢消费者（Slow Consumer）**：如果 1 个弱网 2G 用户读不动导致服务端发送队列积压几十 MB，不设上限就会被少数慢连接拖垮整台广播节点——**一旦发缓冲超阈值立刻主动断开让他重连！**

## 阶段五：Linux 网络参数与压测验证（第 23–24 课）

### 第 23 课 `【核心必学】` 高并发服务端 `sysctl` 安全调优清单（只改懂的参数！）
内核调优原则：**没量出瓶颈绝不盲改！** 下面是最常核查的 5 项安全基线：
1. **`ulimit -n` / `fs.file-max`**：进程与全局文件描述符上限（高并发常配 `65535` ~ `1048576`）；
2. **`net.core.somaxconn`**：Accept 全连接队列硬上限（默认可能偏小，高并发常调 `4096–32768`，并同步检查应用 `listen backlog`）；
3. **`net.ipv4.ip_local_port_range`**：出站临时端口范围（如 `1024 65535`），配合 Keep-Alive 连接池彻底告别端口耗尽；
4. **`net.core.rmem_max / wmem_max`**：Socket 收发缓冲最大值（长肥管道按 `BDP` 测算！）；
5. **`net.ipv4.tcp_congestion_control = bbr`**：外网跨地域/弱网环境优先实测启用 BBR。

### 第 24 课 `【核心必学】` 用 `wrk` / `k6` / `ss` 做闭环压测（看 `P99` 别只看平均！）
**平均值是线上最会骗人的指标！** 假设 99 个请求只要 `5ms`、1 个倒霉请求卡了 `10 秒`，平均值看起来才 `105ms`——但真实世界里每天有 1% 用户觉得你的产品烂透了！
- **专业压测 4 要素**：① 必须盯住 **`P50 / P95 / P99 / P99.9` 长尾延迟 + 错误率 + 实际 QPS**；② 同步监控 **CPU、内存、GC 暂停、磁盘 IO、`ss -s`、`TcpExtListenOverflows`** 找出真正短板；③ 每次只改 **1 个变量** 做前后对比（控制变量法！）；④ 区分 **稳态压测** 与 **阶梯加压找拐点**，绝不让压测工具自己先跑满 CPU 制造假瓶颈！

<details>
<summary>自测：为什么 Netty 的 EventLoop 线程里绝对不能直接执行同步 JDBC 数据库查询？</summary>
一个 EventLoop 线程通常复用管理成百上千条网络连接。如果在其中同步阻塞等待 50ms 数据库 IO，这成百上千条连接在此期间的全部读写与心跳都会被冻结，瞬间引发全局超时雪崩。
</details>

## 附录 A：TCP 常用排障命令速查
- `ss -s`：一键看当前 TCP 各状态总计（`ESTABLISHED` / `TIME_WAIT` / `CLOSE_WAIT`）。
- `ss -lnt`：看监听端口 `Recv-Q`（当前排队连接数）是否逼近 `Send-Q`（队列上限）！
- `tcpdump -i any port 8080 -nn -w cap.pcap`：抓包回放进 Wireshark 看重传与 RST。

## 附录 B：配套阅读
- 向上衔接 [《服务端性能调优与排障》](../backend-perf-troubleshooting-course/服务端性能调优_可观测性与线上排障实战_Profiling_GC_eBPF教程.html) 与 [《分布式系统深入》](../distributed-systems-consensus-course/分布式系统深入_CAP_Raft_分布式锁_事务_幂等与容错教程.html)。

### 附录 C：Linux 内核连接排障与 Python `asyncio` 并发限流实操

```bash
# 排查端口连接态、全连接队列溢出与 TIME_WAIT 压力
ss -s
ss -lnt '( sport = :8080 )'
nstat -az TcpExtListenOverflows TcpExtListenDrops
```

```python
# 演示：用 Semaphore 控制并发 + 绝不在事件循环里调阻塞 time.sleep()
import asyncio
import time

async def fake_io(idx: int, sem: asyncio.Semaphore) -> str:
    async with sem:
        await asyncio.sleep(0.05)  # 非阻塞 IO 等待
        return f"req-{idx}:ok"

async def main() -> None:
    t0 = time.perf_counter()
    sem = asyncio.Semaphore(20)  # 限制对下游的最大并发连接数
    results = await asyncio.gather(*(fake_io(i, sem) for i in range(100)))
    elapsed = (time.perf_counter() - t0) * 1000
    print(f"完成 {len(results)} 个请求，耗时 {elapsed:.1f} ms（理论 ~250ms）")

if __name__ == "__main__":
    asyncio.run(main())
```

## 附录 D：五级阶梯通关实验（可跑 · 可验）

正文 24 课是地图；这 4 个小实验是「我真的动过手」的证据。全部只用 Python 标准库。

### 阶梯 1（零基础 → 入门）：算清 C10K 的缓冲内存账

```python
for conns, buf_kb in [(10_000, 8), (1_000_000, 8)]:
    print(conns, "连接 ×", buf_kb, "KB =", round(conns * buf_kb / 1024, 1), "MB")
```

预期：`10000 × 8KB = 78.1 MB`；`1,000,000 × 8KB = 7812.5 MB`（这就是为什么 C10M 不能一连接一线程）。
**验收**：不看答案说清「C10K 的瓶颈不是 CPU，而是什么」。

### 阶梯 2（入门 → 进阶）：20 行 `selectors` 单线程 echo server

```python
import selectors, socket
sel = selectors.DefaultSelector()
ls = socket.socket(); ls.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
ls.bind(("127.0.0.1", 9000)); ls.listen(); ls.setblocking(False)
sel.register(ls, selectors.EVENT_READ)
while True:
    for key, _ in sel.select():
        if key.fileobj is ls:
            c, _ = ls.accept(); c.setblocking(False); sel.register(c, selectors.EVENT_READ)
        else:
            data = key.fileobj.recv(1024)
            if not data: sel.unregister(key.fileobj); key.fileobj.close()
            else: key.fileobj.sendall(data)
```

**验收**：开两个终端 `python echo_selectors.py` 与 `nc 127.0.0.1 9000` 发一句话能回显；说清「单线程为什么能同时服务多个连接」「阻塞在 recv 会怎样」。

### 阶梯 3（进阶 → 深入）：`asyncio.Semaphore` 限流 + 别阻塞事件循环

```python
import asyncio, time

async def worker(sem, i):
    async with sem:              # 同时最多 5 个在跑
        await asyncio.sleep(0.01) # 模拟 IO；绝不能在事件循环里 time.sleep 或同步查库！
        return i

async def main():
    sem = asyncio.Semaphore(5)
    t = time.perf_counter()
    await asyncio.gather(*(worker(sem, i) for i in range(20)))
    print(round(time.perf_counter() - t, 3), "s")

asyncio.run(main())
```

预期：20 个任务 / 并发 5 → 约 `0.04 s`（分 4 批 ×10ms）。把 `Semaphore(5)` 改 20 → 约 0.01s。**验收**：解释 Semaphore 与 TCP 全连接队列的区别；说出把 `time.sleep` 塞进协程为什么会卡死所有人。

### 阶梯 4（深入 → 精通）：交一份能复跑的压测小报告

用 `wrk` / `k6` 压你的接口，必须记录：并发数、持续时间、**P99**（不是只报平均）、错误率、实际 QPS；再加一组压测前后对照：改了什么（如连接池、keep-alive、索引）→ P99 从多少到多少；以及失败时 `ss -s` / `ss -lnt` 看到的现象。
**验收**：一份不超过 1 页的 Markdown（命令 + 原始输出 + 自己结论 + 尚未验证项）。没有实测数字，不要写「高并发」；做不到就写「当前最高：进阶」。

---

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 线上看到几万个 **`TIME_WAIT`** 多半是短连没开 Keep-Alive 连接池；看到几万个 **`CLOSE_WAIT`** 100% 是**你自己代码漏调 `close()`** 泄了连接！别瞎抄陈旧 `tcp_tw_recycle` 博客！
2. Reactor / Netty EventLoop / Tokio 异步任务里**绝不阻塞执行同步 SQL、大锁或 `sleep`**——一堵就是成千上万条连接集体超时！
3. 发版滚更务必先摘流量/置 `/healthz` 失败 → 等待存量请求处理完（`SIGTERM` 优雅停机）→ 再退进程，彻底告别发布期毛刺 502。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：Netty 里误把耗时的 DB 查塞进 EventLoop IO 线程导致整个服务吞吐骤跌、盲调内核参数却没查 `TIME_WAIT`/全连接队列溢出、长连接没设闲置超时漏句柄。救火顺序：① 先跑 `ss -s` 与 `netstat -s` 看 `listen overflows / TIME_WAIT`；② 用火焰图确认 EventLoop 是否被阻塞；③ 耗时逻辑投递到业务线程池。

### 三、随身工具箱与老手组合口诀
- ss -s / ss -lnt / nstat（毫秒级看 TCP 状态、全连接队列溢出与丢包）
- wrk / k6（盯死 P95/P99 长尾延迟而非平均值）
- tcpdump + Wireshark（抓包还原重传、RST 与 TLS/HTTP/2 交互）

> **组合用法口诀**：先抓指标再调参（连接数/队列/延迟/丢包）→ 复用连接池与零拷贝 `sendfile` → 压测从低到高找真正的木桶短板（CPU/内存/网卡/下游 DB）。
