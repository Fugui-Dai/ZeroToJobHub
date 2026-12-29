# 服务端性能调优、可观测性与线上排障实战：Profiling / GC / 慢 SQL / eBPF / 故障复盘

> **官方权威文档直链**（适配基线：`OpenTelemetry · Prometheus / Grafana · Go pprof · JVM JFR / async-profiler · eBPF` · 核验 `2026-12`）：[OpenTelemetry 官方文档](https://opentelemetry.io/docs/) · [Prometheus 文档](https://prometheus.io/docs/introduction/overview/) · [Go pprof 指南](https://go.dev/blog/pprof) · [async-profiler 仓库](https://github.com/async-profiler/async-profiler) · [Google SRE Book](https://sre.google/sre-book/table-of-contents/)
> *排障铁律：**先止血（回滚/限流/扩容），再查根因，永远用数据说话，严禁凭直觉盲目重启销毁现场！***

> **前置知识与本课定位**：请先掌握任意主力后端语言、SQL 与 [《Linux 基础》](../linux-ubuntu-course/Linux_Ubuntu_零基础到求职完整教程.html)。初级工程师靠“改代码猜 Bug”，**资深后端工程师靠指标、火焰图、Dump 与抓包 10 分钟精准钉死任何线上鬼畜问题！**

## 阶段一：可观测性三支柱与 SLO（第 1–5 课）

### 第 1 课 `【核心必学】` 黄金四指标（Four Golden Signals）与 `RED / USE` 法
别一打开 Grafana 就铺 80 张乱七八糟的曲线——Google SRE 总结真正能第一时间反映健康度的就这 **两组极简口诀**：
- **面向业务接口看 `RED`**：`Rate`（每秒请求数 QPS）、`Errors`（错误率，盯死 `5xx` 与业务失败码）、`Duration`（**延迟分布 `P50 / P95 / P99`**——千万别只看平均值！99% 正常 10ms、1% 超时 10s 时，均值被严重掩盖！）；
- **面向底层硬件资源看 `USE`**：`Utilization`（利用率，如 CPU/磁盘占用%）、`Saturation`（排队饱和度，如 Run Queue / 连接等待队列！）、`Errors`（硬件/网络丢包与重传错误）。
- **黄金排查顺序**：先看 `RED` 确认**用户到底痛不痛**，再查 `USE` 找**哪块资源先顶到天花板了！**

### 第 2 课 `【核心必学】` 互动演练：线上五大急诊故障诊断树
真正急诊时大脑容易一片空白——先用下方互动诊断树把 **CPU 飙高、内存 OOM、接口超时 504、磁盘满、数据库锁死** 5 种最高频急诊的“第一眼看什么、第二步敲什么”练成肌肉记忆！

| 急诊症状 | 第 1 步先看什么 | 关键破案命令 |
| :--- | :--- | :--- |
| **CPU 飙 100%** | 哪条线程/函数在狂转或疯狂 GC | `top -Hp` / `jstack` / `pprof` / 火焰图 |
| **容器 OOM（Exit 137）** | 是否超 cgroup 上限或真泄漏 | `dmesg -T` / `HeapDump` 对比 |
| **全线 504 超时** | 下游阻塞、连接池打满还是锁等待 | Trace 瀑布图 + DB `pg_stat_activity` |
| **磁盘写失败** | 空间真满、inode 耗尽还是删了句柄未放 | `df -h` + `df -i` + `lsof +L1` |
| **数据库突然全慢** | 慢 SQL、`idle in transaction` 还是主从卡顿 | `EXPLAIN ANALYZE` + `lock` 视图 |

<!-- WIDGET:incident_triage_lab -->

### 第 3 课 `【核心必学】` OpenTelemetry 统一接入：Metrics + Logs + Traces 串联
可观测性三支柱最怕“各玩各的”：Prometheus 报红灯、日志系统几亿行大海捞针、调用链断掉找不到下游是谁！现代云原生统一标准就是 **`OpenTelemetry (OTel)`**：
- **串联灵魂 `trace_id`**：网关入口为每个请求生成唯一 `trace_id`，自动通过 `traceparent` HTTP/gRPC/MQ Header 一路透传：`Nginx → Java/Go/Python 服务 → Kafka → MySQL`；
- **必做工程动作**：把当前上下文的 **`trace_id` 和 `span_id` 自动打进每一行结构化 JSON 日志里！** 以后客服扔给你一个报错单号，点一下就能从日志瞬间跳进整条分布式调用瀑布图，一眼看穿是哪一个下游接口拖慢了 3.2 秒！
- **采样防爆**：全量 100% 采集 Trace 很烧钱，生产常用 **头采样（如 5%–10%）+ 错误/慢请求强制全采（尾采样 Tail Sampling）**！

### 第 4 课 `【核心必学】` Prometheus 指标避坑：绝对禁止高基数 Label！
Prometheus 给每一个唯一的 **`(指标名 + 所有 Label 键值组合)`** 都在内存 TSDB 里单独开辟一条时间序列！
- **惨痛爆炸算账**：`http_requests_total{method="GET", status="200"}` 只有几十条序列（极健康！）；但一旦有同事手贱加了个 **`user_id`**（100 万用户）或 **`order_id`**、**带 ID 的原始 URL（`/orders/998123`）**，序列数瞬间乘爆到 **几百万～几千万条**，直接把监控集群内存 OOM 打瘫！
- **正确分工铁律**：① **低基数聚合趋势**（状态码、路由模板 `/orders/:id`、机房、方法）→ 放 **Prometheus Metrics**；② **高基数明细排查**（具体哪个用户、哪笔订单）→ 放 **结构化日志（Loki / ClickHouse / ES）或 Tracing**！

### 第 5 课 `【核心必学】` SLI / SLO 与错误预算（Error Budget）：消灭无效半夜告警
每天半夜 3 点被“CPU 瞬间摸到 82%”的短信吵醒 5 次，两周后全团队直接产生 **“告警疲劳（把群屏蔽了！）”**，真正全站宕机时反而没人理！
- **三个核心词一句话分清**：
  - **`SLI`（实测指标）**：真正贴近用户体验的测量值（如“非 5xx 成功请求占比”或“P99 < 300ms 占比”）；
  - **`SLO`（内部目标）**：比如承诺 `99.9%`（一个月最多允许出错/停机 **`43.2 分钟`**！）；
  - **`Error Budget`（错误预算）**：`1 − 99.9% = 0.1%` 就是你本月的“犯错额度”——额度充裕放心快速发新功能；**额度快烧光立刻冻结非紧急需求，全员转做稳定性治理！**
- **告警分两级**：**症状告警**（5xx 暴涨 / 用户真的报错！）→ 电话叫醒值班；**原因预警**（CPU 高/磁盘 75% 但延迟仍正常）→ 仅发白天工单！

## 阶段二：火焰图、CPU 剖析与内存泄漏定位（第 6–11 课）

### 第 6 课 `【核心必学】` 看懂火焰图（FlameGraph）：一眼揪出吃光 CPU 的真凶
别再盯着密密麻麻几千行文字栈头晕眼花了——**火焰图** 能让你 **3 秒看穿性能真凶！** 记住这 3 条读图铁律（90% 初学者第一眼都会看错 X 轴！）：
1. **Y 轴**：调用栈深度（最底层是入口 `main`/线程，越往上越接近真正干活的子函数）；
2. **X 轴**：**不是时间先后顺序！** 而是按字母排好、**宽度正比于该方法被采样命中的 CPU 占比！**；
3. **抓凶口诀**：一眼扫过去找 **最顶部又宽又平的“平顶山（Plateau）”**——那就是自己直接烧掉巨量 CPU、没再往外调用的头号罪魁祸首（例如无脑重复正则编译、低效大 JSON 序列化、锁自旋！）！
- **进阶读图**：对比优化前后两张火焰图，还可以画 **差分火焰图（Diff FlameGraph）**——红色代表变慢暴涨的新热点，蓝色代表成功砍掉的老开销！

### 第 7 课 `【核心必学】` Java 线上 CPU 飙高 5 步法 & `async-profiler`
线上某台 Java 服务 CPU 瞬间打满 100%，按这 **5 步经典操作** 冷静抓现行：
1. `top -c` 确认是哪个 Java `PID`；
2. **`top -Hp <pid>`** 找出该进程里烧 CPU 最狠的线程 ID（`TID`）；
3. **`printf "%x\n" <TID>`** 转成十六进制（如 `0x2f1a`）；
4. **`jstack <pid> | grep -A 30 "0x2f1a"`** 直接定位正在死循环或疯狂 GC 的代码行！
5. **高阶降维神器：`async-profiler`**（利用操作系统 `perf_events` 采样，**彻底避开传统 `jstack` Safepoint 安全点采样偏差！**），低开销一键输出 **`CPU`、`Alloc`（内存分配热点！）、`Lock`（锁争用热点！）** 三种 SVG 火焰图！

### 第 8 课 `【核心必学】` JVM 内存与 GC 调优真相（G1 / ZGC）
JVM 内存调优不是乱背一堆网上过时参数——先搞清 **总 RSS = 堆（Heap）+ Metaspace + 线程栈 + JIT CodeCache + 堆外 DirectMemory**！
- **容器 OOM（Exit Code 137）头号真凶**：在 2GB 限制容器里傻配 `-Xmx2g` → 一算上堆外直接爆表被 cgroup 强杀！**正确姿势**：用 **`-XX:MaxRAMPercentage=70.0`（或 60%–75%）** 留足安全呼吸空间！
- **留遗嘱必开**：**`-XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=/data/dumps/`**（但大堆要小心 Dump 时短暂 STW 与磁盘容量！）；
- **GC 选择**：常规服务端用 **G1 GC**；超大堆（几十 GB）且极敏感 P999 延迟的 Java 21+ 生产服务，强烈评估 **Generational ZGC**（亚毫秒停顿！）。

### 第 9 课 `【核心必学】` Go `pprof` 与 Goroutine 泄漏排查
Go 自带世界级性能剖析套件 **`net/http/pprof`**（**安全铁律：务必只监听在内网诊断端口如 `127.0.0.1:6060` 或加鉴权，严禁直接裸露公网！**）：
```bash
# 抓 30 秒 CPU 火焰图并自动在本地浏览器打开交互剖析视图
go tool pprof -http=:0 "http://127.0.0.1:6060/debug/pprof/profile?seconds=30"
# 查当前活着多少 Goroutine（如果一路单调从 500 涨到 50 万 = 必然协程泄漏！）
curl -s "http://127.0.0.1:6060/debug/pprof/goroutine?debug=1" | head -n 40
```
- **最高发 Go 泄漏原因**：① 往无缓冲 Channel 发消息但没人收，协程永久卡死；② 调外部 HTTP 忘设 `Timeout` 或忘了 **`defer resp.Body.Close()`**；③ 起了 `time.NewTicker` 忘了 `Stop()`！

### 第 10 课 `【核心必学】` Python / Node.js 性能瓶颈真相（GIL / 事件循环阻塞）
脚本型动态语言在高并发下突然“一卡一顿”，90% 是踩中了它们独特的运行时机制：
- **Python**：受 **GIL（全局解释器锁）** 限制（留意现代自由线程演进版本，传统主流部署仍受此约束），**I/O 密集**用 `asyncio` / 多协程；**CPU 密集**切多进程（`gunicorn -w`）、C/Rust 扩展或异步任务队列；线上用 **`py-spy top --pid <pid>`** 零重启无侵入抓火焰图！
- **Node.js**：单线程事件循环最怕被 **“同步重活”堵死**！——一个 50MB 的 `JSON.parse`、一段灾难性回溯正则（**ReDoS**）、或同步加密 `pbkdf2Sync` 都能把几千个并发请求全冻在原地！盯死 **`EventLoop Lag`** 指标，重 CPU 活扔给 `Worker Threads` 或独立服务！

### 第 11 课 `【核心必学】` 内存泄漏 vs 正常缓存增长：怎么区分？
看到监控内存曲线一路往上爬，别急着惊呼“内存泄漏！”——**看它“每次大 GC 之后的最低谷水位（Baseline）”**：
- **健康服务（锯齿波）**：请求进来涨上去 → GC 回收后稳稳跌回一条水平基准线（正常冷启动缓存涨到上限后也会走平！）；
- **真内存泄漏（上楼梯！）**：每次 GC 后最低点都比上一次更高，呈阶梯式一路上扬直至撞上上限 OOM 重启！
- **实操定位**：**间隔 30 分钟抓两份 Heap Snapshot / Dump 做 Diff 对比**，增长最快的那个对象集合与它的 GC Root 引用链（静态 Map？监听器没注销？本地缓存没设最大容量 TTL？）就是真凶！

<details>
<summary>自测：为什么在 Docker/K8s 容器限制 2GB 内存时，JVM 不应把 -Xmx 直接设成 2GB？</summary>
因为 JVM 除堆内存外还需要 Metaspace、线程栈、JIT 代码缓存、堆外 DirectByteBuffer 和操作系统开销。直接设 2GB 会导致总 RSS 超过容器 cgroup 上限，被 Linux OOM Killer 无预警强杀（Exit Code 137）。通常建议堆占容器上限 60%–75%。
</details>

## 阶段三：数据库、连接池与网络排障（第 12–17 课）

### 第 12 课 `【核心必学】` 慢 SQL 黄金四步排查（`EXPLAIN ANALYZE`）
接口平时 50ms，一上百万数据变成 8 秒——直接把 SQL 粘进数据库跑 **`EXPLAIN ANALYZE`**（注意：生产库对写操作 `DELETE/UPDATE` 慎用 `ANALYZE` 真正执行！只查 `SELECT` 或只读从库！），死盯这 **4 个致命信号**：
1. **实际行数 vs 预估行数差 100 倍**：统计信息过旧，执行 `ANALYZE table` 刷新优化器大脑；
2. **出现 `Seq Scan`（PG）/ `type=ALL`（MySQL）**：走了恐怖全表扫描，检查是否缺索引或违背最左前缀！
3. **出现 `Using filesort` / `Using temporary` / `Disk Sort`**：排序或分组没借到索引，溢出到慢速硬盘；
4. **索引神秘失效两大元凶**：① **对索引列套了函数/计算**（如 `WHERE DATE(created_at) = '2026-12-28'` → 改写为范围 `>= '2026-12-28' AND < '2026-12-29'`！）；② **隐式类型转换**（`varchar` 手机号列不加引号传数字 `WHERE phone = 13800138000`！）。

### 第 13 课 `【核心必学】` 数据库连接池大小的反直觉真相！
几乎每个初学者都以为：“并发高了就把数据库连接池从 `20` 调到 **`500`** 肯定更快！”——**大错特错！** 这就像给 4 个收银台的超市强行挤进 500 个顾客抢付款通道，结果 CPU 疯狂在上下文切换和锁争抢中烧干，**总吞吐反而暴跌！**
- **经典反直觉参考公式（PostgreSQL Wiki）**：**`connections ≈ (CPU 核心数 × 2) + 有效磁盘数`**（绝大多数业务库，每台服务池子 `10–32`、数据库总活跃并发稳在 `16–64` 就远远快过 `500`！）；
- **保命 3 参数必配**：`connection_timeout`（别让请求无限傻等借连接！）、`max_lifetime`（定期轮换防防火墙静默断旧 TCP！）、`idle_timeout`（回收闲置连接）。
- **多副本乘法坑**：你有 20 个 Pod、每个配连接池 50 → 数据库瞬间背上 **`1,000` 条连接**！算总连接数永远做乘法，必要时上 `PgBouncer` 复用连接！

### 第 14 课 `【核心必学】` 锁争用、死锁与长事务排查
数据库 CPU 只有 5%、硬盘也很闲，但线上全线接口 504 超时卡死？90% 是 **锁堵车了**！
- **隐形核弹——`idle in transaction`（空闲未提交事务）**：某段业务代码开了 `BEGIN` 后去调了个超慢的外部微信接口（甚至报错忘 `ROLLBACK`！），一直死占着行锁或挡住 PG `VACUUM` 清理垃圾版本，后续 DDL 和更新全线排长队！
- **立刻保命防线**：在数据库会话/用户级强制配置 **`lock_timeout`**（等锁超过如 2 秒立刻报错释放，绝不拖死全站！）与 **`statement_timeout`**（慢查询超过如 10 秒自动掐断！）；
- **死锁预防**：多行更新严格约定按 **同一主键升序加锁**（A→B 而非一人 A→B 另一人 B→A）！
- **快速查凶 SQL**：PostgreSQL 查 `pg_stat_activity` 中 `state = 'idle in transaction'` 且持续最久的 PID；MySQL 查 `information_schema.innodb_trx` 与 `SHOW ENGINE INNODB STATUS`！

### 第 15 课 `【核心必学】` Redis 抖动排查：大 Key / 热 Key / 阻塞命令
Redis 主线程是单线程跑命令——**哪怕只敲了 1 条耗时 3 秒的慢命令，期间全站其他 10 万 QPS 全部瞬间卡死超时！**
- **生产禁令黑名单（严禁敲！）**：**`KEYS *`**、**`FLUSHALL`**、对百万元素大 Hash 一次性执行 **`HGETALL`**、大 Set 同步 **`DEL`**！
- **安全替代神器**：扫描用分批游标 **`SCAN`**、删除大 Key 用后台异步 **`UNLINK`**；定期用 **`redis-cli --bigkeys`**、`--hotkeys` 和 **`SLOWLOG GET 20`** 体检！
- **热 Key 破局**：某条秒杀商品 Key 被 10 万 QPS 狂轰单分片 → 在应用进程内加一层 **极短（1–3 秒）本地内存缓存（Caffeine / local map）**，一刀挡掉 99% 网络冲击！

### 第 16 课 `【核心必学】` 磁盘 IO / inode 打满 / 僵尸进程与 Linux 四剑客
服务突然报错写入失败、排查却一头雾水时，按这 **Linux 资源体检 4 板斧** 秒锁定：
- **`uptime` + `vmstat 1 5`**：看 Load Average、CPU `us`（用户态业务）/ `sy`（内核态锁与切换）/ **`wa`（等磁盘 IO！）** / `r`（就绪排队线程数）；
- **`iostat -xz 1 3`**：盯 `%util`（磁盘忙度）和 `await`（单次 IO 等待毫秒数）；
- **经典鬼故事——“硬盘明明还剩 60%，却报 `No space left on device`！”** ① 敲 **`df -i`** 看是不是 **inode 索引节点** 被几百万个零碎缓存小文件吃光了！② 敲 **`lsof +L1`** 看是不是某个 50GB 大日志文件被 `rm` 了，但运行中的进程还死抓着打开句柄没释放（需安全 truncate `> file` 或平滑重开日志句柄，**绝别只靠 `rm`！**）。

### 第 17 课 `【核心必学】` 系统调用与内核观测：`strace`、`tcpdump` 与 `eBPF` 入门
遇到黑盒第三方二进制进程卡死、没源码没日志怎么办？三把底层手术刀直透灵魂：
1. **`strace -p <pid> -T -tt -f`**（小心生产高 QPS 进程开销较大，用完立刻 `Ctrl+C`！）：亲眼看到它此刻卡死在哪个系统调用（如 `read` 等下游响应、疯狂 `stat` 找不存在文件、`futex` 等锁！）；
2. **`tcpdump -i any port 443 -w cap.pcap`**：抓包拉回本地 Wireshark 看 **TCP 三次握手失败、RST 异常断连、大量重传、TLS 证书错误**；
3. **现代终极神器 `eBPF`（`bpftrace` / Cilium / Pyroscope）**：不用改业务代码、不用重启内核、**极低生产开销** 动态挂接内核探针，实时追踪慢文件 IO、TCP 丢包栈与连续剖析火焰图！
- **安全提醒**：`strace` 进生产可能让高 QPS 进程骤降数倍，优先在单台摘流故障机或用低开销 `eBPF` 工具采集！

## 阶段四：优化方法论与容量规划（第 18–21 课）

### 第 18 课 `【核心必学】` 不要过早优化：阿姆达尔定律与定量压测
工程师最容易犯的自我感动就是：“我觉得这段 `for` 循环不够优雅，重构了一整天快了 10 倍！”——**结果一测整个接口压根没快 1 毫秒**，因为它只占总耗时的 `0.5%`！
- **阿姆达尔定律大白话**：假设数据库查询占了接口总耗时 `80%`、JSON 序列化占 `5%`——你把 JSON 序列化优化到宇宙极致 **`0ms`**，接口最多也只快 **`5%`**！
- **科学优化 4 步死循环**：**① 设定明确量化目标（如 P99 从 800ms 压到 150ms）→ ② 先 Profile 抓出最大那个瓶颈 → ③ 每次只改一处 → ④ 同条件压测复测记录前后对比表！**
- **实测诚实原则**：没有贴出“优化前 vs 优化后”真实数据对比的“我觉得快多了”，一律不算有效优化！

### 第 19 课 `【核心必学】` 经典后端性能加速 6 板斧
抓出瓶颈后，90% 后端慢接口靠下面这 **6 招标准组合拳** 就能起飞：
1. **消灭 `N+1` 查询**：循环 100 次查单条子表 → 改写为一次 **`WHERE id IN (...)` / `JOIN` / 批量加载**，101 次数据库往返秒变 1 次！
2. **批量写 `Batch`**：插入 1 万条记录别单条 `INSERT` 往返 1 万次（改 `500 条/批` 事务写入，快 20–50 倍！）；
3. **瘦身查询与传输**：严禁无脑 **`SELECT *`** 拉走几 KB 废话大字段；开启 Gzip/Brotli 压缩与内网 Protobuf/gRPC；
4. **多级合理缓存**：`本地缓存（热点小数据）+ Redis` 挡掉重复读（必配失效与防击穿！）；
5. **非核心重活异步化**：发短信/写操作日志/算积分丢进消息队列，让主交易响应先快一步返回；
6. **复用连接**：全面开启 HTTP Keep-Alive 与数据库连接池，消灭每次重复 TCP 三次握手与 TLS 协商！

### 第 20 课 `【核心必学】` 全链路压测与容量拐点图
绝不要凭“我猜 4 台机器应该够双 11 了吧”拍脑袋买服务器！上线大促前用 **`k6` / `Locust` / `JMeter`** 跑阶梯增压测试，画出 **`并发数 → QPS / P99 / CPU`** 曲线：
- **找到致命“拐点（Knee Point）”**：一开始并发翻倍 QPS 跟着翻倍且 P99 平稳；越过拐点后，**QPS 横着走不动甚至往下掉，而 P99 延迟像火箭一样指数飙升！**
- **生产安全水位**：按照预测业务峰值在拐点下方留出 **`30%–50%` 安全冗余**，并同步把 **熔断限流阈值** 设在拐点附近（宁可礼貌拒绝多出来的 10%，也绝不让 100% 用户全站雪崩！）。
- **防失真坑**：压测别拿同一条固定商品 ID 测（100% 命中缓存假快！），**必须构造接近线上的随机分布测试数据**，且压测流量绝不误打到真实生产支付/短信接口！

### 第 21 课 `【核心必学】` 防止“优化引入更隐蔽的 Bug”
多少惨痛线上事故偏偏就发生在“性能优化上线那天”！记住 **优化的 3 条代价账单**：
- **加了缓存** → 必须解决 **数据脏读、缓存穿透/击穿/雪崩与双删一致性**；
- **改了异步队列** → 必须解决 **消息丢失、重复消费幂等与乱序**；
- **加了并发多线程** → 必须解决 **竞态条件、死锁与线程安全**！
- **铁律**：所有性能改动必须附带 **正确性回归测试 + 小流量灰度放量（`1% → 10% → 100%`）+ 一键关闭开关（Feature Flag）**！
- **血泪案例**：有团队为了快 20ms 把 `Decimal` 金额改成 `float` 浮点或去掉了幂等锁——速度上去了，月底对账差了 30 万！**永远把数据正确性与资金安全排在速度前面！**

## 阶段五：线上应急响应与无指责复盘（第 22–24 课）

### 第 22 课 `【核心必学】` 线上事故 15 分钟黄金止血 Runbook
线上群里突然疯狂 @ 你“全站挂了！”——深呼吸 3 秒，严格按这 **5 步黄金急救序** 执行（**千万别第一时间手抖敲 `restart` 把现场抹光！**）：
1. **定影响面（1 分钟）**：全站都挂还是单接口/单地域/单个大客户？有没有影响核心收钱下单？
2. **先回滚最近变更（3 分钟）**：**80% 的线上重大事故源自“刚才发的那一版代码/配置/SQL”！** 能回滚立刻回滚，别跟线上的用户赌“我 2 分钟修好它”！
3. **止血保核心**：开启 **限流/降级开关**（关掉推荐/评论/非核心报表），保护登录与下单支付核心链路；
4. **留现场再重启**：摘流后抓好 `jstack`/`pprof`/堆快照/慢日志/抓包后再重启恢复；
5. **透明同步进展**：每隔 10–15 分钟简明向干系人同步“当前影响、已做止血动作、预计恢复时间”！

### 第 23 课 `【核心必学】` 无指责复盘（Blameless Postmortem） 模板
事故恢复后最蠢的做法是开批斗会：“都怪小明手抖改错配置，扣绩效！”——结果下次大家全学会 **“出事偷偷捂盖子不敢报”**！Google SRE 倡导 **无指责复盘**：**永远追问“为什么我们的系统和流程允许一个人手抖就删掉生产数据？”**
- **复盘文档必备 6 栏**：① **精确时间线**（几分发生、几分告警、几分介入、几分恢复）；② **客观影响面**（时长、受损订单/用户比例）；③ **根因 5-Why 深挖**；④ **检测盲区**（为什么是用户先发现而不是告警？）；⑤ **防再发行动项（`Action Items`，必填第一责任人 + 截止日期 + 验收指标！）**；⑥ **本次做得好的地方**（沉淀好应急动作！）。
- **落地铁律**：Action Items 必须拆进下周真实排期并跟踪闭环——写完扔进文档库再也不看的复盘，等于白复盘！

### 第 24 课 `【核心必学】` 毕业实战：建立你的个人排障命令手册
把本课学到的全部招式浓缩成 **一页随时 Ctrl+F 可搜的《个人急诊应急卡片》**（按你主力语言定制 Java/Go/Python/Node 专属版！）：
- **资源四剑客**：`uptime`、`free -h`、`df -h / df -i`、`iostat -xz 1 3`、`lsof +L1`；
- **进程与剖析**：`top -Hp`、`jstack` / `async-profiler`（Java）、`go tool pprof`（Go）、`py-spy`（Python）；
- **网络与数据库**：`ss -tanp`、`tcpdump`、`EXPLAIN ANALYZE`、连接池活跃数、Redis `SLOWLOG GET` 与 `--bigkeys`；
- **应急口诀卡片**：**`定范围 → 留现场 → 速回滚/降级 → 钉根因 → 写无指责复盘补防线`**！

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
