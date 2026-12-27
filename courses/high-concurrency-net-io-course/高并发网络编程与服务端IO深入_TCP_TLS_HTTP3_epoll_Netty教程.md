# 高并发网络编程与服务端 IO 深入：TCP / TLS / HTTP/2・3 / epoll / Netty / io_uring

> **官方权威文档直链**（适配基线：`Linux 6.x · epoll / io_uring · HTTP/2 (RFC 9113) · HTTP/3 (RFC 9114) · TLS 1.3 (RFC 8446)` · 核验 `2026-12`）：[Linux man pages (epoll)](https://man7.org/linux/man-pages/man7/epoll.7.html) · [liburing / io_uring 文档](https://kernel.dk/io_uring.pdf) · [Netty 官方文档](https://netty.io/wiki/) · [RFC 9114 (HTTP/3)](https://datatracker.ietf.org/doc/html/rfc9114) · [Cloudflare Learning TLS 1.3](https://www.cloudflare.com/learning/ssl/what-happens-in-a-tls-handshake/)
> *安全提示：内核参数 `sysctl` 调优切勿盲目照搬网上陈旧博客（例如已废弃且破坏 NAT 的 `net.ipv4.tcp_tw_recycle`！）；所有调优必须在压测环境对照指标验证。*

> **前置知识与本课定位**：请先掌握 [《计算机网络、OS 与系统设计》](../network-os-sysdesign-course/计算机网络_OS_消息队列与系统设计深入教程.html) 及 [《Linux 基础》](../linux-ubuntu-course/Linux_Ubuntu_零基础到求职完整教程.html)。本课回答**高级后端与面试最核心的底层问题**：一台 4 核 8G Linux 服务器凭什么能同时扛住 10 万条长连接？为什么压测时突然报错 `Cannot assign requested address` 或延迟飙升？

## 阶段一：TCP 内核状态机与连接调优（第 1–6 课）

### 第 1 课 `【核心必学】` 从 C10K 到 C10M：限制并发的到底是什么？
不是 CPU 先炸，通常是：① **文件描述符上限 `ulimit -n`**（默认可能只有 1024！）；② **内核 Socket 收发缓冲区内存**；③ **每连接开一线程导致的栈内存爆炸 + 上下文切换风暴**；④ **短连接耗尽临时端口**（`ephemeral port range`）。

### 第 2 课 `【核心必学】` Socket、Accept 队列与全连接溢出丢包（`backlog`）
- **半连接队列（SYN Queue）** 存三次握手进行中的连接（防 SYN Flood 靠 `tcp_syncookies`）。
- **全连接队列（Accept Queue）** 存已完成握手等程序 `accept()` 取走的连接（大小受 `min(listen backlog, net.core.somaxconn)` 限制！）。线上出现 **偶发 1s/3s 超时** 时立刻查 `ss -lnt` 与 `nstat -az TcpExtListenOverflows`！

### 第 3 课 `【核心必学】` `TIME_WAIT` 与 `CLOSE_WAIT`：排障一眼定生死
- **大量 `TIME_WAIT`**：**主动关闭方**会等 `2MSL`（Linux 默认 60s）防止迟到报文串包与确保最后 ACK 到达。常见于后端高频短连调下游/Redis 且**没开连接池复用**！**正道是开 Keep-Alive 连接池**，而不是乱开 `tcp_tw_recycle`（Linux 4.12 已彻底移除！）。
- **大量 `CLOSE_WAIT`**：对方已经关了连接，**你自己的代码忘了调 `close()`**（文件描述符泄漏 Bug，最终触发 `Too many open files`！）。

### 第 4 课 `【核心必学】` Nagle 算法、`TCP_NODELAY` 与粘包/半包真相
TCP 是**无边界字节流**，不是一条条独立消息！“粘包/半包”其实是应用层没定义好协议边界：用 **固定长度 / 分隔符（`\r\n`） / Length-Prefixed（4 字节长度头 + Body，Protobuf/gRPC/Redis 通用）** 切帧；低延迟 RPC/IM 务必打开 **`TCP_NODELAY`** 关掉 Nagle 避免 40ms 延迟叠加。

### 第 5 课 `【核心必学】` 拥塞控制、BBR 与长肥管道（BDP）
跨洋或高丢包弱网下传统 CUBIC 易降速，Linux 4.9+ 的 **`BBR`** 通过估算带宽与最小 RTT 显著提升吞吐与低延迟。调优吞吐先算 **带宽时延积 `BDP = Bandwidth × RTT`**，再配足够大的 Socket 缓冲区。

### 第 6 课 `【核心必学】` 长连接心跳、Idle 检测与连接池健康检查
NAT 网关与云负载均衡会悄无声息切断闲置连接（如 60–300s），所以必须配合**应用层心跳 Ping/Pong** + **读写超时（Idle Timeout）** + 断线指数退避重连（加随机抖动防止重连风暴！）。

## 阶段二：TLS 1.3、mTLS、HTTP/2 与 HTTP/3（第 7–11 课）

### 第 7 课 `【核心必学】` TLS 1.3 握手优化：从 2-RTT 降到 1-RTT 与 0-RTT 风险
TLS 1.3 砍掉老旧不安全密码套件（RC4/RSA 静态密钥交换），默认基于 **ECDHE 前向保密（PFS）** 1 个 RTT 完成握手。**⚠️ 警告**：`0-RTT Early Data` 存在**重放攻击风险**，只允许用在绝对幂等的 `GET` 请求，**绝不可用于下单/扣款 POST！**

### 第 8 课 `【核心必学】` mTLS（双向认证）与证书轮换自动化
内网零信任微服务双方互验客户端证书；切记证书过期是头号全站宕机杀手——必须自动化签发续期（`cert-manager` / ACME）并在**剩余 30 天内告警**。

### 第 9 课 `【核心必学】` HTTP/1.1 → HTTP/2 多路复用与队头阻塞真相
HTTP/2 在**单条 TCP 连接**上通过二进制帧（Frame）与流 ID（Stream）并行多路复用请求 + **HPACK 头部压缩**，彻底解决 HTTP/1.1 应用层队头阻塞。但弱网丢一个 TCP 包时，整条连接的所有 HTTP/2 流仍会在内核里卡住等待重传！

### 第 10 课 `【核心必学】` HTTP/3 与 QUIC（基于 UDP）：为何能终结 TCP 队头阻塞？
QUIC 在 UDP 之上内置 TLS 1.3 加密、独立流重传（丢一个流不影响其他流！）与**连接迁移（Connection ID）**——手机从 Wi-Fi 切到 5G 时连接不中断！

### 第 11 课 `【核心必学】` 背压（Backpressure）、优雅限流与优雅停机（Graceful Shutdown）
上游发得比下游处理快时，内存队列会无限膨胀直至 OOM。必须在协议层引入**有界队列 + 背压反馈**；发版重启收到 `SIGTERM` 时：**先摘除负载均衡/置 `/healthz` 失败 → 等待存量请求处理完（如 15–30s）→ 关闭连接池与刷盘 → 退出**，做到发布零 `502`！

<details>
<summary>自测：线上某微服务出现 3 万个 CLOSE_WAIT 连接，第一反应应该改 Linux 内核参数还是查业务代码？</summary>
查业务代码！CLOSE_WAIT 说明对端已发送 FIN 断开连接，但本端进程没有调用 socket.close() 释放连接（常见于 HTTP 响应体未读取/关闭、连接池归还漏写 finally/defer）。改内核参数治标不治本。
</details>

## 阶段三：IO 多路复用、Reactor 与 `io_uring`（第 12–17 课）

### 第 12 课 `【核心必学】` 互动对比器：BIO / NIO / `epoll` / Reactor / `io_uring` 与内存估算
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `io_model_lab`。

### 第 13 课 `【核心必学】` Linux 5 种 IO 模型（阻塞 / 非阻塞 / 多路复用 / 信号驱动 / 异步）
核心分清两阶段：① **等数据到达内核**；② **把数据从内核拷贝到用户态**。`select/poll/epoll` 仍是**同步非阻塞 IO 多路复用**，真正的内核异步完成队列是 Linux 5.1+ 的 **`io_uring`**！

### 第 14 课 `【核心必学】` `select` / `poll` 为什么输给 `epoll`？
- `select` 默认硬上限 `1024` 个 fd，每次全量把 fd 集合从用户态拷到内核并 `O(n)` 扫一遍。
- `epoll` 在内核维护**红黑树（管所有监控 fd）+ 就绪双向链表（只返回活跃 fd）**，触发效率是 **`O(活跃连接数)`**！

### 第 15 课 `【核心必学】` `epoll` 边缘触发（`ET`）vs 水平触发（`LT`）
- **`LT`（默认，更稳）**：缓冲区只要还有数据，下次 `epoll_wait` 继续提醒你。
- **`ET`（高性能但易写 Bug）**：只在状态变化时通知**一次**！必须配合非阻塞 Socket 并**循环 `read()` 直到返回 `EAGAIN`**，否则剩余数据永远饿死！

### 第 16 课 `【核心必学】` Reactor 线程模型与**绝不阻塞 EventLoop 的铁律！**
主从 Reactor：Boss 线程组专管 `accept()`，Worker EventLoop 线程组专管读写与编解码。**红线**：**绝不在 EventLoop 线程里跑同步 SQL、睡 `sleep`、或做重 CPU 加密**——一堵就是上万连接集体卡死！必须丢进独立业务线程池或用真异步驱动。

### 第 17 课 `【核心必学】` Linux `io_uring` 简介：共享环形队列与极低系统调用开销
用户态与内核态共享 **SQ（提交队列）+ CQ（完成队列）** 环形缓冲区，大幅削减 `syscall` 上下文切换与拷贝；同时注意安全边界（部分云环境/旧容器默认禁用未授权 `io_uring`  syscall）。

## 阶段四：三大现代后端网络框架对照与零拷贝（第 18–22 课）

### 第 18 课 `【核心必学】` Java `Netty` 核心抽象（`EventLoop / Channel / ByteBuf / Pipeline`）
重点掌握 **`ByteBuf` 堆外内存（DirectBuffer）与引用计数 `release()`**——忘记释放直接内存会触发进程物理内存涨满被 OOM Killer 干掉，而 JVM 堆监控看起来还一切正常！

### 第 19 课 `【核心必学】` Go `netpoller` + Goroutine：用同步写法享异步性能
Go 运行时把 `epoll`/`kqueue` 藏在 `netpoller` 里：当 Goroutine `read()` 没数据时自动挂起（让出 M/P 线程给其他协程），数据就绪再唤醒。写起来像 BIO 一样直白，跑起来像 Reactor 一样高并发！

### 第 20 课 `【核心必学】` Rust `Tokio` 异步运行时与 `async/await` 零成本状态机
Rust 异步是惰性的（Future 不被 poll 不执行），同样严守“不在 async 任务内阻塞调用同步文件/锁，重活放 `spawn_blocking`”。

### 第 21 课 `【核心必学】` 零拷贝（Zero-Copy）：Kafka / Nginx 为什么发文件那么快？
- 传统读盘再发网：**4 次上下文切换 + 4 次拷贝**（盘→内核→用户→Socket 缓冲→网卡）。
- **`sendfile` / `mmap`**：绕过用户态中转，直接在内核态 DMA 送到网卡（**2 次切换 + 近零 CPU 拷贝**），大文件下载与 Kafka 吞吐暴涨！

### 第 22 课 `【核心必学】` WebSocket / SSE / gRPC 流式长连接的内存与广播优化
做百万在线弹幕/通知中心时，别为每个连接存大对象与独立缓冲；开启写合并（Batching）与**慢消费者踢出机制**（避免 1 个 2G 弱网用户积压几百 MB 广播队列拖垮整台服务器！）。

## 阶段五：Linux 网络参数与压测验证（第 23–24 课）

### 第 23 课 `【核心必学】` 高并发服务端 `sysctl` 安全调优清单（只改懂的参数！）
常用检查项：`fs.file-max` / `ulimit -n`（fd 上限）、`net.core.somaxconn`（Accept 队列）、`net.ipv4.ip_local_port_range`（出口临时端口范围）、`net.core.rmem_max / wmem_max`（缓冲区上限）、`net.ipv4.tcp_congestion_control = bbr`。

### 第 24 课 `【核心必学】` 用 `wrk` / `k6` / `ss` 做闭环压测（看 `P99` 别只看平均！）
平均值会掩盖灾难——99 个请求 5ms、1 个请求 10 秒，平均才 105ms，但真实用户已经暴走！压测始终盯住 **`P50 / P95 / P99 / P99.9`、错误率、CPU、内存、GC 暂停与 TCP 队列溢出计数**。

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

### 四、「一招验真」带徒弟自检
- **通关动作**：写一段压测对比“在 Netty IO 线程 sleep 50ms”和“投递业务线程池执行”两种情况的 QPS 与 P99 延迟差距，亲眼确认 IO 线程不能阻塞。
