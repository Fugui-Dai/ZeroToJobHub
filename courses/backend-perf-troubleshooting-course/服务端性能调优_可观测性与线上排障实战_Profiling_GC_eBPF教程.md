# 服务端性能调优、可观测性与线上排障实战：Profiling / GC / 慢 SQL / eBPF / 故障复盘

> **官方权威文档直链**（适配基线：`OpenTelemetry · Prometheus / Grafana · Go pprof · JVM JFR / async-profiler · eBPF` · 核验 `2026-12`）：[OpenTelemetry 官方文档](https://opentelemetry.io/docs/) · [Prometheus 文档](https://prometheus.io/docs/introduction/overview/) · [Go pprof 指南](https://go.dev/blog/pprof) · [async-profiler 仓库](https://github.com/async-profiler/async-profiler) · [Google SRE Book](https://sre.google/sre-book/table-of-contents/)
> *排障铁律：**先止血（回滚/限流/扩容），再查根因，永远用数据说话，严禁凭直觉盲目重启销毁现场！***

> **前置知识与本课定位**：请先掌握任意主力后端语言、SQL 与 [《Linux 基础》](../linux-ubuntu-course/Linux_Ubuntu_零基础到求职完整教程.html)。初级工程师靠“改代码猜 Bug”，**资深后端工程师靠指标、火焰图、Dump 与抓包 10 分钟精准钉死任何线上鬼畜问题！**

## 阶段一：可观测性三支柱与 SLO（第 1–5 课）

### 第 1 课 `【核心必学】` 黄金四指标（Four Golden Signals）与 `RED / USE` 法
- **面向服务的 RED**：`Rate`（QPS）、`Errors`（错误率）、`Duration`（P50/P95/P99 延迟分布）。
- **面向资源的 USE**：`Utilization`（利用率）、`Saturation`（排队饱和度）、`Errors`。

### 第 2 课 `【核心必学】` 互动演练：线上五大急诊故障诊断树
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `incident_triage_lab`。

### 第 3 课 `【核心必学】` **OpenTelemetry** 统一接入：Metrics + Logs + Traces 串联
让每一个请求自动携带 `trace_id` 贯穿 Nginx → Go/Java/Python 服务 → MQ → DB；**日志里打上 `trace_id`**，报错时点一下就能跳进整条分布式调用瀑布图！

### 第 4 课 `【核心必学】` Prometheus 指标避坑：**绝对禁止高基数 Label！**
千万不要把 `user_id`、`order_id`、`完整带参数 URL` 放进 Prometheus Label 里！否则瞬间生成几百万条时间序列直接把监控服务器 OOM 打爆——高基数明细去 **日志（Loki/ClickHouse）/ Tracing** 查！

### 第 5 课 `【核心必学】` SLI / SLO 与错误预算（Error Budget）：消灭无效半夜告警
**告警黄金规则**：只对“**用户正在受影响的症状**”（如 5xx 错误率 > 1% 或 P99 > 800ms）发半夜电话告警，CPU 偶尔到 85% 但延迟正常只发工单不吵醒人！

## 阶段二：火焰图、CPU 剖析与内存泄漏定位（第 6–11 课）

### 第 6 课 `【核心必学】` 看懂火焰图（FlameGraph）：一眼揪出吃光 CPU 的真凶
- **Y 轴**：调用栈深度（从底到顶）；
- **X 轴**：**采样占比宽度**（不是时间顺序！）；
- **怎么看**：直接找最顶部又宽又平的“**平顶山（Plateau）**”——那就是最耗 CPU 的热点函数！

### 第 7 课 `【核心必学】` Java 线上 CPU 飙高 5 步法 & `async-profiler`
`top -Hp <pid>` 找到最耗 CPU 的线程 ID → 转 16 进制 → `jstack <pid>` 对应堆栈；**进阶神器**：用 **`async-profiler`**（避开 `jstack` Safepoint 偏差）一键生成 CPU / Alloc / Lock 火焰图！

### 第 8 课 `【核心必学】` JVM 内存与 GC 调优真相（G1 / ZGC）
先开 **`-XX:+HeapDumpOnOutOfMemoryError`** 保留遗嘱；看清 **Heap vs Metaspace vs 堆外 DirectMemory**（容器环境记得加 `-XX:MaxRAMPercentage=75.0`，别让 JVM 按宿主机大内存误算导致被容器 cgroup OOM Kill！）。低延迟大堆优先评估 JDK 21 Generational **ZGC**！

### 第 9 课 `【核心必学】` Go `pprof` 与 Goroutine 泄漏排查
挂载受内网保护的 `/debug/pprof/`，抓 30 秒 CPU Profile、对比两次 Heap Profile 的 `inuse_space`、检查 Goroutine 数量是否只涨不跌（常见原因：Channel 没人收导致协程永久阻塞泄漏！）。

### 第 10 课 `【核心必学】` Python / Node.js 性能瓶颈真相（GIL / 事件循环阻塞）
- **Python**：I/O 密集用 `asyncio` / 多 Worker，CPU 密集交 C 扩展 / 多进程 / 卸载到 Go/Rust；用 `py-spy` 零侵入抓火焰图。
- **Node.js**：盯死 EventLoop Lag——一个大 JSON `JSON.parse` 或同步正则 ReDoS 就能卡死整进程！

### 第 11 课 `【核心必学】` 内存泄漏 vs 正常缓存增长：怎么区分？
触发一次显式 GC 后观察**低谷水位（Baseline）**：健康服务像锯齿波稳定回到水平线；**内存泄漏**的低谷水位会呈阶梯式一路上扬直至 OOM！

<details>
<summary>自测：为什么在 Docker/K8s 容器限制 2GB 内存时，JVM 不应把 -Xmx 直接设成 2GB？</summary>
因为 JVM 除堆内存外还需要 Metaspace、线程栈、JIT 代码缓存、堆外 DirectByteBuffer 和操作系统开销。直接设 2GB 会导致总 RSS 超过容器 cgroup 上限，被 Linux OOM Killer 无预警强杀（Exit Code 137）。通常建议堆占容器上限 60%–75%。
</details>

## 阶段三：数据库、连接池与网络排障（第 12–17 课）

### 第 12 课 `【核心必学】` 慢 SQL 黄金四步排查（`EXPLAIN ANALYZE`）
先看实际行数 vs 预估行数、是否 `Seq Scan` / `type=ALL`、是否 `Using filesort` / `Using temporary`、是否有**隐式类型转换**（字符串列传数字！）或对索引列套函数导致索引失效。

### 第 13 课 `【核心必学】` 数据库连接池大小的反直觉真相！
**不是越大越好！** 1000 个连接只会让 DB CPU 疯狂切换上下文和锁竞争。经验公式参考 PostgreSQL Wiki：**`connections ≈ (CPU 核心数 × 2) + 有效磁盘数`**（常见 16–64 就远远快于 500！），并**必须配 `connection_timeout` 与 `max_lifetime`！**

### 第 14 课 `【核心必学】` 锁争用、死锁与长事务排查
线上一秒变慢常因为**一个未提交的空闲事务（`idle in transaction`）**挡住了后续 DDL 或 MVCC 清理！给 DB 配置 `lock_timeout` 与 `statement_timeout` 做最后保命防线。

### 第 15 课 `【核心必学】` Redis 抖动排查：大 Key / 热 Key / 阻塞命令
严禁生产执行 **`KEYS *`**、`FLUSHALL`、一次性 `HGETALL` 百万元素大 Hash！用 `SCAN`、`UNLINK`（异步删除）与 `redis-cli --bigkeys` / `SLOWLOG GET` 定期体检。

### 第 16 课 `【核心必学】` 磁盘 IO / inode 打满 / 僵尸进程与 Linux 四剑客
- **`vmstat` / `iostat -x`**：看 `wa`（IO 等待）与队列深度；
- **`df -h` 与 `df -i`**：硬盘还有空间但报 `No space left on device`？多半是 **inode 被几百万小文件耗光了**，或者大日志被 `rm` 但进程仍抓着句柄（`lsof +L1`）！

### 第 17 课 `【核心必学】` 系统调用与内核观测：`strace`、`tcpdump` 与 `eBPF` 入门
不知道黑盒进程卡哪了？`strace -p <pid> -T -tt` 看它慢在哪个系统调用；现代 Linux 内核神器 **`eBPF`**（`bpftrace` / Cilium / Pyroscope）几乎零开销在生产动态追踪 TCP 重传、慢文件 IO、连续剖析 CPU！

## 阶段四：优化方法论与容量规划（第 18–21 课）

### 第 18 课 `【核心必学】` **不要过早优化**：阿姆达尔定律与定量压测
优化一个只占总耗时 `5%` 的函数，就算把它优化到 0ms，接口也只快 `5%`！**永远先 Profile 找最大瓶颈 → 改一处 → 同条件复测对照 P99/吞吐**。

### 第 19 课 `【核心必学】` 经典后端性能加速 6 板斧
① **消灭 N+1 查询**（改 `IN`/JOIN/Batch）；② **批量写 Batch** 替代循环单条 `INSERT`；③ **减少大对象拷贝/序列化**（按需 `SELECT` 列，禁无脑 `SELECT *`）；④ **合理本地+Redis 多级缓存**；⑤ **非核心逻辑异步化**；⑥ **连接池与 Keep-Alive 复用**。

### 第 20 课 `【核心必学】` 全链路压测与容量拐点图
绘制 `并发数 → QPS / P99 / CPU` 曲线，找到**拐点**（QPS 不再涨但 P99 呈指数飙升的点），按目标峰值留 **30–50% 安全余量**做扩容与限流阈值设定。

### 第 21 课 `【核心必学】` 防止“优化引入更隐蔽的 Bug”
所有缓存、异步、并行批处理改动必须配套一致性回归测试与灰度放量（1% → 10% → 100%）。

## 阶段五：线上应急响应与无指责复盘（第 22–24 课）

### 第 22 课 `【核心必学】` 线上事故 15 分钟黄金止血 Runbook
1. **确认影响面**（全站还是单接口/单租户？）；2. **先回滚**最近发布/配置变更（80% 线上事故源于刚改了东西！）；3. **降级/限流/切流**保核心交易；4. **留现场**（Dump/日志/抓包）后再重启；5. **及时同步**状态。

### 第 23 课 `【核心必学】` **无指责复盘（Blameless Postmortem）** 模板
不追问“是谁手抖删了配置”，而追问“**为什么我们的流程/权限允许一个人手抖就删掉生产配置？**”写清时间线、根因、影响面、检测盲区与带责任人/截止日的防再发工程措施（Action Items）。

### 第 24 课 `【核心必学】` 毕业实战：建立你的个人排障命令手册
整合你主力技术栈的 10 条高频止血与剖析命令，做成随时可查的应急卡片。

<details>
<summary>自测：为什么在 Prometheus 里把 user_id 当作指标 Label 是灾难性的？</summary>
Prometheus 为每个唯一的 (指标名 + Label 组合) 创建一条独立内存时间序列（TSDB Series）。user_id 属于高基数无限集合，会迅速产生数千万序列引发基数爆炸，把 Prometheus 内存和磁盘彻底打爆。
</details>

## 附录 A：常见故障现象 3 秒速查表
| 现象 | 第一嫌疑 | 首查命令/指标 |
| :--- | :--- | :--- |
| **容器无故 Exit 137** | cgroup OOM Kill | `dmesg -T \| grep -i oom` / 容器内存上限 |
| **报 No space left 但 `df -h` 未满** | inode 耗尽或未释放句柄 | `df -i`、`lsof +L1` |
| **CPU 正常但接口全线 504** | 下游阻塞/锁/连接池耗尽 | 调用链 Trace + DB `pg_stat_activity` / 线程栈 |
| **平均延迟低但用户骂卡** | 长尾 GC/慢 SQL/队列排队 | 看 `P99` / `P99.9` 与 GC 暂停日志 |

## 附录 B：配套阅读
- 向上衔接 [《高并发网络 IO》](../high-concurrency-net-io-course/高并发网络编程与服务端IO深入_TCP_TLS_HTTP3_epoll_Netty教程.html) 与 [《Kubernetes / SRE》](../kubernetes-sre-course/Kubernetes_CICD与SRE可观测性实战教程.html)。

### 附录 C：零依赖 Profiling 采样与线上排障命令速查

```python
# 用 Python 内置 cProfile 定位最耗时热点函数（不靠猜）
import cProfile
import pstats

def slow_work():
    return sum(i * i for i in range(500_000))

prof = cProfile.Profile()
prof.enable()
slow_work()
prof.disable()
pstats.Stats(prof).sort_stats("cumtime").print_stats(10)
```

```bash
# 线上止血前优先「留现场」的三条低侵入命令（示例）
# Java: jcmd <PID> Thread.print > /tmp/threads.txt
# Go:   go tool pprof -http=:0 "http://127.0.0.1:6060/debug/pprof/profile?seconds=15"
# Linux 资源瓶颈三板斧：
uptime && free -h && df -h
iostat -xz 1 3
```

## 附录 D：五级阶梯通关实验（可跑 · 可验）

把你从「知道 cProfile 三个字」带到「手里有证据」。四个阶梯的代码都用标准库，直接复制运行。

### 阶梯 1（零基础 → 入门）：用 `cProfile` 找出最慢的函数

```python
# profile_demo.py — python -X utf8 profile_demo.py
import cProfile, pstats, io

def slow_sum(n):
    total = 0
    for i in range(n):
        total += i * i
    return total

pr = cProfile.Profile(); pr.enable()
slow_sum(300_000)
pr.disable()
s = io.StringIO()
pstats.Stats(pr, stream=s).sort_stats("cumulative").print_stats(5)
print("\n".join(s.getvalue().splitlines()[:10]))
```

预期：`ncalls` 一行显示 `slow_sum` 累计时间最高（本机约 0.1 秒，数字不必一样）。
**验收**：不看输出，说出 `tottime` 和 `cumtime` 的区别；把 `sort_stats` 改成 `"tottime"` 再跑。

### 阶梯 2（入门 → 进阶）：用 `tracemalloc` 看「内存涨了多少」

```python
import tracemalloc
tracemalloc.start()
a = [bytearray(1024) for _ in range(10_000)]   # 故意创建约 10MB 存活对象
cur, peak = tracemalloc.get_traced_memory()
print(round(cur/1024/1024,1), "MB current,", round(peak/1024/1024,1), "MB peak")
```

预期：`10.4 MB current, 10.4 MB peak`（内存分配/GC 有差异）。**验收**：删掉 `a` 后重新 `get_traced_memory` 或 `gc.collect()` 看数字回落，说出「内存泄漏 vs 正常缓存」怎么区分。

### 阶梯 3（进阶 → 深入）：SQLite 的慢 SQL → 索引对照实验

```python
import sqlite3, time
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE orders(id INTEGER PRIMARY KEY, user_id INTEGER, title TEXT)")
conn.executemany("INSERT INTO orders(user_id, title) VALUES (?, ?)",
                 [(i % 5000, f"order-{i}") for i in range(50000)])
q = "SELECT count(*) FROM orders WHERE user_id = 777"
print("before:", conn.execute("EXPLAIN QUERY PLAN " + q).fetchall())   # 看到 SCAN orders
t = time.perf_counter(); conn.execute(q).fetchone(); print(round(time.perf_counter()-t, 4), "s")
conn.execute("CREATE INDEX idx_orders_user ON orders(user_id)")
print("after: ", conn.execute("EXPLAIN QUERY PLAN " + q).fetchall())   # SEARCH ... USING ... INDEX
t = time.perf_counter(); conn.execute(q).fetchone(); print(round(time.perf_counter()-t, 4), "s")
```

预期：before 是 `SCAN orders`；CREATE INDEX 后变 `SEARCH ... USING ... INDEX idx_orders_user`，时间明显下降（具体数字看机器，别背）。**验收**：写下「为什么会全表扫」「索引为什么可能失效」各一条。

### 阶梯 4（深入 → 精通）：交一份 15 分钟止血 + 无指责复盘

- **止血 5 步**（照着填自己项目）：① 确认影响面（错误率/延迟/是否付款）；② 回滚或限流（先做能让用户恢复的）；③ 留现场（`jstack` / `pprof` / 慢日志快照）；④ 关掉最可疑的新变更；⑤ 通知 + 记录时间线。
- **复盘模板**：时间线 / 影响 / 根因 / 为什么没更早发现 / 改什么（有 owner、有日期）/ 哪些指标能证明修好了。
**验收**：提交 1 份带你**自己项目**数字的复盘（没有就写 `未验证`），能讲清「修复前 P99 → 修复后 P99」。做不到就说「当前最高：进阶」。

---

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 故障应急铁律：**先止血（回滚刚发的变更！80% 事故源自最近改动）→ 留现场（Dump/抓包/日志）→ 再重启查根因！** 盲目重启往往彻底毁灭唯一证据。
2. Prometheus **绝不放 `user_id` / `order_id` 等高基数 Label**；数据库连接池**不是越大越好**（常 `(CPU×2)+盘数` 即 16–64 就远远胜过 500！）。
3. 容器报 **`Exit 137`** 多半是 cgroup OOM Kill——JVM 别把 `-Xmx` 顶满容器内存，留 25%–40% 给堆外 DirectMemory、线程栈与 OS！

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：线上 CPU 飙到 100% 第一反应是重启机器，把现场堆转储/火焰图/线程栈全抹光导致下周继续炸。救火顺序：① 止血前（如可短暂摘流）先留证据：`jstack`/`pprof`、GC 日志、慢 SQL、`dmesg`；② 摘流或回滚恢复业务；③ 离线用火焰图找最宽平顶函数，做针对性基准对比修复。

### 三、随身工具箱与老手组合口诀
- async-profiler / Go pprof / py-spy（低开销生成火焰图，专找顶部宽平顶山）
- OpenTelemetry + Grafana + Loki（以 `trace_id` 一键串联日志与调用瀑布）
- dmesg / iostat -x / strace / bpftrace（系统级排障与 eBPF 零侵入观测）

> **组合用法口诀**：平时埋好 OpenTelemetry `TraceId` + 黄金四指标（延迟/流量/错误/饱和度）→ 排障遵循「留现场 → 止血 → 定位 → 复盘防再犯」→ 每次调优必贴前后压测数据。

### 四、「一招验真」带徒弟自检
- **通关动作**：对一段刻意造出来的 CPU 空转或慢查代码跑出火焰图（或 `pprof`/Profiling 快照），在 2 分钟内精准指出占时最高的函数行号并给出优化前后对比。
