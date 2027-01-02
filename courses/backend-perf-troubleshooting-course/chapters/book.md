# 服务端性能调优与线上排障

> *排障铁律：**先止血（回滚 / 限流 / 降级），尽量留现场，再查根因，用量化指标说话，禁止凭直觉盲目重启销毁唯一证据。** 内核与剖析工具参数随版本演化，生产使用请以官方最新文档为准。*

> **前置知识与本课定位**：请先掌握任意主力后端语言、SQL 与 [《Linux 基础》](../linux-ubuntu-course/Linux_Ubuntu_零基础到求职完整教程.html)。本课建立从指标告警、链路定位、火焰图/HeapDump 剖析、慢 SQL 与连接池优化到 15 分钟止血与无指责复盘的完整工程闭环。

> **主流开发工具与观测栈**：代码与脚本编写使用 **VS Code（Remote-SSH / Go / Python / SQL 扩展）** 或 **IntelliJ IDEA / GoLand**，不用系统记事本。线上排障配套 **Prometheus / Grafana / Loki / OpenTelemetry**、**arthas / async-profiler**、**go tool pprof**、**py-spy**、**tcpdump / Wireshark** 与 **k6 / wrk**。


## 第一部分：可观测性三支柱与 SLO

### 核心可观测性术语与指标口径速查

| 术语 | 大白话定义与类比 | 常见指标 / 工具 |
| :--- | :--- | :--- |
| **P99 延迟** | 100 次请求里最慢的 1 次耗时，类似统计地铁通勤时“最倒霉那 1 天”的时长 | `histogram_quantile(0.99, ...)` |
| **饱和度（Saturation）** | 资源排起长队的拥堵程度，类似高速公路收费站已排了 500 米车队 | CPU `r` 队列、连接池等待数 |
| **基数（Cardinality）** | 某监控标签取值的不同组合总数（`user_id` 基数百万级，`status` 仅几十） | Prometheus TSDB 内存水位 |
| **火焰图（FlameGraph）** | 用矩形宽度展示各函数被采样占比的热力栈图，一眼找出消耗最多的“平顶函数” | `async-profiler` / `pprof` / `py-spy` |
| **STW（Stop-The-World）** | GC 垃圾回收期间暂停所有业务线程的停顿时间，类似商场关灯盘点暂停结账 | GC 日志 Pause Time |
| **错误预算（Error Budget）** | 目标可用率之外允许消耗的失败额度（`99.9%` 每月约 `43.2 分钟`） | SLO 看板与发布冻结线 |

### 第 1 课 黄金四指标（Four Golden Signals）与 `RED / USE` 法

零基础导读：性能排障以服务目标和延迟分位为入口，用指标、日志、链路、剖析和系统工具区分等待、CPU、内存、磁盘、网络与锁问题。它像急诊室同时看分诊记录、影像和病历，不能只因体温高就开药；真正根因可能藏在等待检查、堵在资源或误读了统计。

接口变慢时先确认影响范围和时间线，关联请求追踪与数据库等待，再看火焰图或线程剖析；修复后用同一负载复测并记录收益。平均延迟正常不代表用户体验正常，CPU 不高也不代表没问题，可能是锁、连接池或下游在等；重启恢复常常只是暂时清掉证据。

#### 1. 服务端性能调优与线上排障（第 1 课）：操作顺序与验收点

##### 1.1 服务端性能调优与线上排障（第 1 课）：核心概念与背景

服务端性能排障通常从 **Four Golden Signals**（延迟、流量、错误、饱和度）、**RED**（Rate、Errors、Duration）与 **USE**（Utilization、Saturation、Errors）开始。

OpenTelemetry 在 2019 年合并 OpenTracing 与 OpenCensus，

##### 1.2 服务端性能调优与线上排障（第 1 课）：运行机制与判断

统一 Metrics、Logs、Traces 的采集与传播。

| 时间 | 方法 / 工具 | 用途 |
| :--- | :--- | :--- |
| 2011–2016 | FlameGraph / SRE 方法 | 从 CPU 栈与 SLO 找瓶颈 |
| 2019 | OpenTelemetry | 厂商中立的可观测性标准 |
| 2020s | eBPF / 持续 profiling | 低开销观测内核与生产热点 |

##### 1.3 服务端性能调优与线上排障（第 1 课）：对比与取舍

与“看 CPU 使用率就加机器”相比，延迟分位数、错误率与队列长度更能说明饱和度；与“日志里搜异常”相比，Trace 能串起一次请求跨服务的耗时。

#### 2. 一条可定位的慢请求

```text
trace_id=7f3a  total=1840ms
  gateway        12ms
  order-service  1730ms
    db.query     1610ms  (rows=1, scanned=2.4M)
    redis.get      3ms
```

先看 `db.query` 的执行计划与索引，再看连接池等待；不要因为日志里最后一条是 Redis 就认定 Redis 慢。

#### 3. 常见性能误判

- **高基数 Label 打爆时序库**：`user_id`、`request_id` 不能进 Prometheus Label；用指标聚合 + Trace/日志下钻。
- **只看平均值**：平均值会掩盖尾延迟；看 P95/P99、分服务与分接口，并结合流量变化判断。
- **把 JVM GC 当成唯一原因**：先确认是堆、元空间、直接内存还是线程阻塞；用 GC 日志、堆转储与线程栈交叉验证。

#### 4. 业务 RED 与基建 USE 观测口诀

Grafana 大盘堆满 80 条曲线只会干扰判断。先用两组口诀建立最小有效视图：

- **面向业务接口看 `RED`**：`Rate`（吞吐 QPS）、`Errors`（错误率，盯 `5xx` 与核心业务失败码）、`Duration`（延迟分布 **`P50 / P95 / P99`**，避免用均值掩盖长尾超时）。
- **面向基础设施看 `USE`**：`Utilization`（利用率，CPU/磁盘占用%）、`Saturation`（排队饱和度，如 Run Queue / 连接池排队）、`Errors`（硬件/网络丢包与重传错误）。
- **排查顺序**：先看 `RED` 判断用户受影响程度，再看 `USE` 定位首先触顶的资源。

#### 5. 线上性能调优与排障分层全景

```text
可观测发现 (Metrics 指标 / Logs 日志 / Traces 链路)
        │ (以 trace_id 跨服务串联)
        ▼
瓶颈定位 (CPU 火焰图 / HeapDump & GC / 慢 SQL EXPLAIN / 锁等待 / 网络抓包)
        │
        ▼
单变量优化 ──► 阶梯压测复测 (P95/P99 对照) ──► 灰度放量 (1% → 10% → 100%)
```

#### 6. 互动演练：线上五大急诊故障诊断树

| 急诊症状 | 第 1 步先看什么 | 关键破案命令 / 证据 |
| :--- | :--- | :--- |
| **CPU 飙 100%** | 哪条线程/函数空转或疯狂 GC | `top -Hp` / `jstack` / `arthas` / `pprof` / 火焰图 |
| **容器 OOM（Exit 137）** | 是否超 cgroup 限制还是真内存泄漏 | `dmesg -T` / GC 最低水位曲线 / `HeapDump` |
| **全线 504 超时** | 下游阻塞、连接池耗尽还是锁等待 | Trace 瀑布图 + DB `pg_stat_activity` + 线程栈 |
| **磁盘写失败** | 容量满、inode 耗尽还是句柄未释放 | `df -h` + `df -i` + `lsof +L1` |
| **数据库突然全慢** | 慢 SQL、`idle in transaction` 还是主从延迟 | `EXPLAIN ANALYZE` + 锁视图 + 慢日志 |

<!-- WIDGET:incident_triage_lab -->

### 第 2 课 OpenTelemetry 统一接入：Metrics + Logs + Traces 串联

监控、日志与链路割裂时，定位一次慢请求要跨 3 个平台大海捞针。

- **OpenTelemetry（OTel）** 以 W3C **`traceparent`** 请求头在 `Nginx → 服务 A → Kafka → 服务 B → DB` 全链路透传统一 `trace_id`：

```json
{
  "ts": "2026-12-29T16:10:02.114Z",
  "level": "ERROR",
  "service": "order-api",
  "trace_id": "4bf92f3577b34da6a3ce929d0e0e4736",
  "span_id": "00f067aa0ba902b7",
  "route": "/v1/orders/:id",
  "status": 504,
  "duration_ms": 3008,
  "msg": "payment upstream timeout"
}
```

**采样策略**：全量 100% 存储 Trace 成本过高，生产常采用 **头采样（5%–10%）+ 尾采样（Tail Sampling：所有 `5xx` 错误与慢于阈值的请求 100% 强制保留）**。

**W3C `traceparent` 请求头格式拆解与尾采样架构**：

```text
traceparent: 00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01
             │  │                                │                └─ flags (01=已采样)
             │  │                                └─ parent-id (16 hex，当前 Span)
             │  └─ trace-id (32 hex，全局唯一请求链 ID)
             └─ version (固定 00)

各服务 (OTel SDK) ──全量 span──► OTel Collector (Tail Sampling 内存缓冲)
                                   ├─ 含 error 或 latency > 1s ──► 100% 写入 Tempo/Jaeger
                                   └─ 正常快请求 ──► 按 5% 概率采样写入
```

### 第 3 课 Prometheus 指标避坑：禁止高基数 Label

#### 1. Prometheus 指标避坑：常见误判与修正办法

Prometheus 为每个唯一的 `(指标名 + Label 键值组合)` 在内存 TSDB 中维护一条独立时间序列。

**错误写法 vs 正确写法（PromQL 指标打标）**：

```python
# 服务端性能调优与线上排障
bad_counter.labels(path=request.path, user_id=str(user.id), status="200").inc()

# 服务端性能调优与线上排障
good_counter.labels(method=request.method, route="/v1/orders/:id", status="200").inc()
```

**常用 Prometheus PromQL 速查（直接贴 Grafana / Alertmanager）**：

```promql
# 服务端性能调优与线上排障
sum by (route) (rate(http_requests_total[5m]))

# 服务端性能调优与线上排障
100 * sum(rate(http_requests_total{status=~"5.."}[5m]))
    / clamp_min(sum(rate(http_requests_total[5m])), 0.001)

# 服务端性能调优与线上排障
histogram_quantile(0.99, sum by (le, route) (rate(http_request_duration_seconds_bucket[5m])))

# 服务端性能调优与线上排障
(sum(rate(http_requests_total{status=~"5.."}[5m]))
 / sum(rate(http_requests_total[5m]))) > (14.4 * 0.001)
```

#### 2. SLI / SLO 与错误预算（Error Budget）：消灭无效半夜告警

| 概念 | 定义与计算示例 | 决策动作 |
| :--- | :--- | :--- |
| **SLI（服务水平指标）** | `非 5xx 请求数 / 总有效请求数`（或 `P99 < 300ms` 占比） | 贴近真实用户体验 |
| **SLO（服务水平目标）** | `99.9%`（30 天允许出错/停机窗口 **`43.2 分钟`**） | 作为团队可靠性契约 |
| **Error Budget（错误预算）** | `1 - SLO = 0.1%` | 充足则正常迭代；耗尽则冻结非紧急变更转稳定性治理 |

**告警分级原则**：**症状告警**（5xx 速率突增、错误预算快速燃烧）→ 电话/PagerDuty 叫醒值班；**原因预警**（CPU 高、磁盘 75% 但用户未报错）→ 工作时间工单跟进，避免告警疲劳。

**Prometheus 多窗口错误预算燃烧率告警规则 YAML（SLO = 99.9%，基于 Google SRE 实践）**：

```yaml
groups:
  - name: api-slo-alerts
    rules:
      - alert: ApiErrorBudgetFastBurn
        expr: |
          (
            sum(rate(http_requests_total{status=~"5.."}[5m]))
            / clamp_min(sum(rate(http_requests_total[5m])), 0.001)
          ) > (14.4 * 0.001)
          and
          (
            sum(rate(http_requests_total{status=~"5.."}[1h]))
            / clamp_min(sum(rate(http_requests_total[1h])), 0.001)
          ) > (14.4 * 0.001)
        for: 2m
        labels:
          severity: critical
        annotations:
          summary: "核心 API 5xx 错误预算正以 14.4 倍速率燃烧（2 天内耗尽全月额度）"
          runbook_url: "https://wiki.internal/runbooks/api-5xx-triage"
```

*(同时叠加短窗 `[5m]` 与长窗

`[1h]` 可有效避免单次短暂抖动误报半夜电话，又能在持续故障时快速触发值班响应)*

---

## 第二部分：火焰图、CPU 剖析与内存泄漏定位

### 第 4 课 看懂火焰图（FlameGraph）：一眼揪出吃光 CPU 的真凶

#### 1. FlameGraph：对比项与选择依据

读图 3 条铁律：

1. **Y 轴**：调用栈深度，最底层是入口，越向上越接近叶子函数。
2. **X 轴**：**不代表时间顺序**！而是按字母合并相同栈帧后的总宽度，**宽度正比于该函数被采样命中的 CPU/分配占比**。
3. **定位口诀**：寻找顶部又宽又平的 **“平顶山（Plateau）”**，说明该函数自身消耗了大量时间（常见于循环编译正则、大 JSON 序列化、锁自旋或忙等）。优化前后对比可生成 **差分火焰图（Diff FlameGraph）**，红色表示新增开销、蓝色表示下降开销。

**ASCII 火焰图读图对照（找出真凶）**：

```text
  [  regex.compile  (38% — 顶部又宽又平的平顶山! 罪魁祸首)  ] [json.loads] [db.read]
  [          validate_order_payload (56%)                  ] [parseBody ] [query  ]
  [                      handle_create_order (95%)                                ]
  [                               http_server_loop (100%)                         ]
  ▲ Y 轴越往上越靠近叶子函数      X 轴按字母排序，宽度=采样命中占比（非时间轴！）
```

**常见平顶山信号速查表**：

| 顶部宽帧特征 | 典型根因 | 优化方向 |
| :--- | :--- | :--- |
| `re.compile` / `Pattern.compile` | 请求内循环重复编译正则 | 提升至模块级/静态常量预编译 |
| `json.Marshal` / `jackson` | 重复序列化大对象或无谓日志打印 | 投影必要字段、降日志级别或换流式编解码 |
| `pthread_mutex_lock` / `sync.Mutex` | 高并发热点锁争抢 | 缩小临界区、改分片锁/无锁原子统计 |
| `GC` / `malloc` / `runtime.gcBgMarkWorker` | 临时对象分配风暴 | 复用缓冲（`sync.Pool` / `ByteBuf`）、减少拼接 |

#### 2. Java 线上 CPU 飙高 5 步法、arthas 与 async-profiler

```bash
# 服务端性能调优与线上排障
top -c                                # 1. 定位高 CPU Java PID
top -Hp <PID>                         # 2. 找出最耗 CPU 的线程 ID (TID)
printf "%x\n" <TID>                   # 3. 转为十六进制 (例如 2f1a)
jstack <PID> | grep -A 30 "0x2f1a"    # 4. 对齐 nid 查看正在执行的代码行

# 服务端性能调优与线上排障
./asprof -d 30 -e cpu   -f /tmp/cpu.html   <PID>   # CPU 火焰图
./asprof -d 30 -e alloc -f /tmp/alloc.html <PID>   # 对象分配热点
./asprof -d 30 -e lock  -f /tmp/lock.html  <PID>   # 锁争用热点
```

使用 **`arthas`** 时可无重启观察方法耗时分布与入参（排查完成执行 `stop` 卸载增强）：

```text
thread -n 3                          # 查看当前最忙的 3 条线程栈
trace com.example.OrderService pay   # 追踪单次调用内部各子方法毫秒耗时
```

### 第 5 课 JVM 内存与 GC 调优真相（G1 / ZGC）

容器内 JVM 真实 RSS 占用：

`Total RSS = Heap +Metaspace + Thread Stacks + CodeCache + DirectMemory`

- **容器 OOM（Exit Code 137）主因**：在 2 GB 限制容器里硬配 `-Xmx2g`，加上堆外与元空间必然突破 cgroup 上限被内核强杀。推荐改用 **`-XX:MaxRAMPercentage=70.0`**（常在 60%–75% 间按堆外需求预留）。

**核验容器 OOM Killer 与 cgroup 真实内存上限**：

```bash
# 服务端性能调优与线上排障
dmesg -T | grep -E "Out of memory|Killed process" | tail -n 10

# 服务端性能调优与线上排障
cat /sys/fs/cgroup/memory.max /sys/fs/cgroup/memory.current
```
- **留现场必配**：`-XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=/data/dumps/`（留意大堆 Dump 时的短暂 STW 与磁盘剩余空间）。
- **收集器选型**：通用服务端首选 **G1 GC**；Java 21+ 大堆且对 P999 停顿极敏感服务评估 **Generational ZGC**（亚毫秒停顿，以最新 JDK 官方文档为准）。

**GC 日志关键排查参数与异常信号（JDK 17+/21 统一日志格式）**：

```bash
# 服务端性能调优与线上排障
-Xlog:gc*,safepoint:file=/var/log/app/gc.log:time,uptime,level,tags:filecount=5,filesize=20m
```

| GC 日志关键字 | 含义与风险 | 常见根因与动作 |
| :--- | :--- | :--- |
| `Pause Young (Normal)` | 正常年轻代回收 | 若频率极高（每秒数次），检查是否临时对象分配过多 |
| `Humongous Allocation` | G1 大对象（≥ 半个 Region 大小）直入老年代 | 增大 `-XX:G1HeapRegionSize` 或拆小大数组/导出缓冲 |
| `Pause Full (Allocation Failure)` | 全堆 STW 停顿（可能数秒） | 内存泄漏、堆偏小或晋升速率过高，结合 HeapDump 分析 |
| `Safepoint` 停顿异常长 | 线程等待进入安全点耗时久 | 存在超长 counted loop（无安全点轮询）或磁盘抖动写日志 |

**快速离线分析 HeapDump**：

`jcmd <PID> GC.class_histogram` 先看占用前 20 的类；深入引用链使用 **Eclipse MAT** 打开 `.hprof` 查看 `Dominator Tree` 与

`Leak Suspects`。

### 第 6 课 Go `pprof` 与 Goroutine 泄漏排查

**安全红线**：`net/http/pprof` 只能绑定在内网回环地址 `127.0.0.1:6060` 或经内网鉴权网关访问，严禁直接暴露公网。

```bash
# 服务端性能调优与线上排障
go tool pprof -http=:0 "http://127.0.0.1:6060/debug/pprof/profile?seconds=30"

# 服务端性能调优与线上排障
go tool pprof -base heap_t1.pb.gz heap_t2.pb.gz

# 服务端性能调优与线上排障
curl -s "http://127.0.0.1:6060/debug/pprof/goroutine?debug=1" | head -n 40
```

Go 高发三大泄漏： 向无缓冲 Channel 写入但无消费者，协程永久阻塞；出站 HTTP 忘设 `Timeout` 或未排空/关闭 `resp.Body`；`time.NewTicker` 用完漏调 `Stop()`。

**错误写法 vs 正确写法（Go 协程泄漏复现与修复）**：

```go
// ❌ 错误：无缓冲 channel 无人接收，超时返回后子 goroutine 永久挂起泄漏
func leakyQuery(ctx context.Context) error {
    ch := make(chan string)
    go func() {
        ch <- slowDBCall() // 调用方超时退出后永久阻塞在这里
    }()
    select {
    case <-ch:
        return nil
    case <-ctx.Done():
        return ctx.Err()
    }
}

// ✅ 正确：缓冲容量设为 1 + 传递 ctx 允许下游取消
func safeQuery(ctx context.Context) error {
    ch := make(chan string, 1) // 即使调用方先行退出，发送也不会阻塞
    go func() {
        ch <- slowDBCallCtx(ctx)
    }()
    select {
    case <-ch:
        return nil
    case <-ctx.Done():
        return ctx.Err()
    }
}
```

#### 1. Go pprof：核心要点与使用条件

#### 2. Python / Node.js 性能瓶颈真相（GIL / 事件循环阻塞）

- **Python**：传统主流 CPython 受 **GIL（全局解释器锁）** 约束（留意最新自由线程实验/演进特性，以官方最新文档为准）。IO 密集用 `asyncio`，CPU 密集切多进程（`gunicorn -w`）、C/Rust 扩展或异步任务队列。线上零重启无侵入采样使用 **`py-spy top --pid <PID>`** 或 **`py-spy record -o profile.svg --pid <PID>`**。
- **Node.js**：单线程事件循环怕同步重活，50 MB `JSON.parse`、灾难性回溯正则（**ReDoS**）、`pbkdf2Sync` 会冻结全部并发请求。重点监控 **`EventLoop Lag`**，重 CPU 计算迁移至 `Worker Threads` 或独立服务。

#### 3. 内存泄漏 vs 正常缓存增长：怎么区分？

观察每次 Major/Full GC 结束后的**最低谷水位（Baseline）**：

```text
健康服务（锯齿波）： /\/\/\/\/\/\/\/\   （每次 GC 后稳稳回落至同一水平基准线）
真内存泄漏（上楼梯）： _/\/‾/\/‾‾/\/‾‾‾   （每次 GC 后最低谷持续抬升直至 OOM）
```

定位步骤：在相隔 30 分钟且业务负载相近的两个时间点抓取 Heap Snapshot / HeapDump 做 Diff 对

比，沿着增长最快对象的 **GC Root 引用链** 检查静态 Map、未注销监听器、未设 `maxSize/TTL` 的本地缓存。

---

## 第三部分：数据库、连接池与网络排障

### 第 7 课 慢 SQL 黄金四步排查（`EXPLAIN ANALYZE`）

*(注意：`EXPLAIN ANALYZE` 会真实执行 SQL，线上对 `UPDATE / DELETE` 慎用，优先在只读从库或测试副本执行 `SELECT` 分析)*

1. **实际行数与预估行数偏差巨大**（如差 100 倍）：统计信息过期，执行 `ANALYZE table_name;`。
2. **出现 `Seq Scan`（PG）或 `type=ALL`（MySQL）**：发生全表扫描，核查索引缺失与联合索引最左前缀匹配。
3. **出现 `Using filesort` / `Using temporary` / `Disk Sort`**：排序或分组溢出到磁盘临时区，优化索引列顺序覆盖排序。
4. **两大索引失效高频原因**：
```sql
   -- ❌ 错误 1：对索引列套函数，导致无法使用 B-Tree 范围查找
   SELECT id FROM orders WHERE DATE(created_at) = '2026-12-28';
   -- ✅ 正确 1：改写为半开区间范围条件
   SELECT id FROM orders WHERE created_at >= '2026-12-28' AND created_at < '2026-12-29';

   -- ❌ 错误 2：varchar 列传数字引发隐式类型转换（MySQL 等场景下索引失效）
   SELECT id FROM users WHERE phone = 13800138000;
   -- ✅ 正确 2：保持类型一致
   SELECT id FROM users WHERE phone = '13800138000';
```

**读懂 PostgreSQL `EXPLAIN (ANALYZE, BUFFERS)` 真实输出片段**：

```text
Index Scan using idx_orders_user on orders  (cost=0.43..12.80 rows=3 width=48)
                                           (actual time=0.042..0.118 rows=5 loops=1)
  Index Cond: (user_id = 777)
  Filter: (status = 'PAID'::text)
  Rows Removed by Filter: 1820          <-- 警报：扫了 1825 行扔掉 1820 行！缺联合索引 (user_id, status)
  Buffers: shared hit=920 read=480      <-- read=480 表示发生了 480 个 8KB 页真实磁盘读！
Planning Time: 0.21 ms
Execution Time: 0.19 ms
```

*(核心指标：`Buffers: shared hit` 为内存命中，`read` 为磁盘读取；当 `Rows Removed by Filter` 远大于返回行数时，说明索引过滤性差或回表过多，需调整联合索引列顺序或考虑覆盖索引 `INCLUDE (...)`)*

### 第 8 课 数据库连接池大小的反直觉真相

#### 1. 反直觉真相：概念来路与适用边界

把连接池从 `20` 调到 `500` 往往导致吞吐暴跌，4 核磁盘队列同时挤进 500 个争抢锁与 CPU 上下文的连接，反而比少量活跃并发慢得多。

- **经验起点公式（PostgreSQL Wiki）**：`connections ≈ (CPU 核数 × 2) + 有效磁盘数`。单实例连接池常设 `10–32`，重点核算**多副本乘法**：`20 个 Pod × 50 连接 = 1,000 连接`，必要时部署 **PgBouncer（事务池模式）** 收口复用。
- **连接池必配 3 参数**：`connection_timeout`（快失败防雪崩）、`max_lifetime`（定期淘汰避开防火墙静默断连）、`idle_timeout`（释放空闲连接）。

**PgBouncer 三种池化模式对比表**：

| 池化模式 | 归还连接时机 | 并发复用率 | 注意事项 |
| :--- | :--- | :--- | :--- |
| **Session** | 客户端断开连接 | 低 | 兼容全部会话特性，但省不了多少连接 |
| **Transaction（推荐）** | **每笔事务提交/回滚后** | **极高** | 禁依赖跨事务会话级状态（如 `SET`、临时表）；预处理语句需注意版本支持（PgBouncer 1.21+ 支持，以官方最新文档为准） |
| **Statement** | 单条语句结束 | 最高 | 不支持多语句显式事务，普通业务慎用 |

#### 2. 锁争用、死锁与长事务排查

数据库 CPU 仅 5% 但接口全线 504，优先怀疑 **锁排队与 `idle in transaction`**（代码开启事务后去调慢速外部 HTTP 或报错

漏回滚，导致长期持有行锁并阻塞清理）。

```sql
-- PostgreSQL：揪出最久的 idle in transaction 或锁等待源头
SELECT pid, state, now() - xact_start AS xact_age, wait_event_type, wait_event, left(query, 120)
FROM pg_stat_activity
WHERE state <> 'idle'
ORDER BY xact_age DESC
LIMIT 20;

-- 会话/角色级保命参数：等锁超 2s、单查询超 10s 自动中断，防拖垮全站
ALTER ROLE app_user SET lock_timeout = '2s';
ALTER ROLE app_user SET statement_timeout = '10s';
```

*(MySQL 排查：

- `SELECT * FROM information_schema.innodb_trx ORDER BY trx_started;` 与 `SHOW ENGINE INNODB STATUS;`)*

**死锁预防**：多行更新按**统一主键升序**加锁，避免事务 1 锁 A→B 而事务 2 锁 B→A。

**读懂 MySQL InnoDB 死锁日志关键 4 行（`SHOW ENGINE INNODB STATUS`）**：

```text
*** (1) TRANSACTION:
TRANSACTION 4829104, ACTIVE 1 sec starting index read
UPDATE orders SET status='CLOSED' WHERE id = 200
*** (1) HOLDS THE LOCK(S):   RECORD LOCKS ... index PRIMARY of table `shop`.`orders` (id=100)
*** (1) WAITING FOR THIS LOCK: RECORD LOCKS ... index PRIMARY of table `shop`.`orders` (id=200)
*** (2) TRANSACTION:
UPDATE orders SET status='PAID' WHERE id = 100
*** (2) HOLDS THE LOCK(S):   ... (id=200)
*** (2) WAITING FOR THIS LOCK: ... (id=100)
*** WE ROLL BACK TRANSACTION (1)
```

*(排查抓手： 对齐两条事务的 `HOLDS` 与 `WAITING` 主键集合，立刻定位锁顺序反转；业务层对被回滚的死锁错误码 `1213 / 40P01` 实施有界指数退避重试，或改造为批量按 ID 升序加锁)*

### 第 9 课 Redis 抖动排查：大 Key / 热 Key / 阻塞命令

Redis 主线程单线程执行命令，单条 3 秒慢命令即可让全站并发同时卡死。

| 禁用高危命令 | 安全替代方案 | 用途 |
| :--- | :--- | :--- |
| `KEYS *` | 分批游标 `SCAN 0 MATCH ... COUNT 100` | 遍历键空间 |
| `HGETALL`（百万大 Hash） | `HSCAN` 或拆分小 Hash | 读取大对象 |
| 同步 `DEL`（大集合） | 后台异步 `UNLINK` | 删除大 Key |
| `FLUSHALL` | 生产环境禁用/重命名 | — |

定期体检：`redis-cli --bigkeys`、`redis-cli --hotkeys` 与 `SLOWLOG GET 20`。

遇到单 Key 被数十万 QPS 击中的**热 Key**，在应用层叠加 `1–3 秒` 本地短缓存（如 Caffeine / sync.Map）削平网络尖刺。

**Redis 慢查询与大 Key 精确定位命令**：

```bash
# 服务端性能调优与线上排障
redis-cli MEMORY USAGE user:cart:998123

# 服务端性能调优与线上排障
redis-cli SLOWLOG GET 20

# 服务端性能调优与线上排障
redis-cli --bigkeys -i 0.01
```

**典型缓存三灾难与标准防线对照表**：

| 故障模式 | 发生机制 | 生产标准解法 |
| :--- | :--- | :--- |
| **缓存穿透** | 大量查询不存在的 ID 绕过缓存直击 DB | 缓存空对象短 TTL（30–60s）或布隆过滤器拦截 |
| **缓存击穿** | 单条热点 Key 过期瞬间高并发回源 DB | SingleFlight 互斥锁重建 / 逻辑过期后台异步刷新 |
| **缓存雪崩** | 大批 Key 同秒过期或 Redis 实例宕机 | 基础 TTL 叠加随机抖动 + 多级本地缓存 + 熔断降级 |

**Node.js 事件循环卡顿检测示例（监控 `EventLoop Lag`）**：

```javascript
import { monitorEventLoopDelay } from 'node:perf_hooks';

const histogram = monitorEventLoopDelay({ resolution: 20 });
histogram.enable();

setInterval(() => {
  const p99Ms = histogram.percentile(99) / 1e6;
  if (p99Ms > 100) {
    console.warn(`event_loop_lag_p99_ms=${p99Ms.toFixed(1)} — 检查同步 JSON/正则/加密阻塞`);
  }
  histogram.reset();
}, 10000).unref();
```

**Python 异步场景快速检查热点（排查协程阻塞）**：

```bash
# 服务端性能调优与线上排障
py-spy record -o /tmp/py_cpu.svg --pid <PID> --duration 15
# 服务端性能调优与线上排障
py-spy top --pid <PID>
```

**常见 `curl` 耗时分段诊断命令（定位慢在 DNS / TLS / 首字节 TTFB 哪一段）**：

```bash
curl -o /dev/null -s -w \
  "dns=%{time_namelookup}s connect=%{time_connect}s tls=%{time_appconnect}s ttfb=%{time_starttransfer}s total=%{time_total}s status=%{http_code}\n" \
  https://api.example.com/healthz
```

### 第 10 课 磁盘 IO / inode 打满 / 句柄未释放与 Linux 四剑客

#### 1. 服务端性能调优与线上排障（第 10 课）：操作顺序与验收点

```bash
uptime && vmstat 1 5   # 关注 r (就绪队列)、sy (内核态)、wa (等磁盘 IO)
iostat -xz 1 3         # 关注 %util 与 await (单次 IO 等待 ms)
df -h && df -i         # 同时检查空间与 inode 耗尽 (海量小文件吃满 inode)
lsof +L1               # 检查已 rm 删除但仍被进程打开占用空间的句柄
```

若 `df -h` 提示 100% 但找不到大文件，多半是某 50 GB 日志被 `rm` 删除而进程仍未关闭句柄。

安全释放做法是截断文件（`: > /proc/<pid>/fd/<fd>` 前先核对目标）或平滑重载日志句柄，而非单纯执行 `rm`。

#### 2. 系统调用与内核观测：`strace`、`tcpdump` 与 `eBPF` 入门

- **`strace -p <PID> -T -tt -f`**（高 QPS 进程开销显著，仅在单台摘流故障机短期抓取后 `Ctrl+C`）：直接观察进程卡在 `read`、`futex` 锁还是反复 `stat`。
- **`tcpdump -i any port 443 -nn -w cap.pcap`**：离线导入 **Wireshark** 分析重传、RST 与 TLS 握手异常。
- **`eBPF`（`bpftrace` / Cilium / Pyroscope）**：无需改动业务代码、低开销在内核态动态采集慢磁盘 IO、TCP 丢包栈与连续剖析火焰图。

**Linux 资源与性能排查工具速选表**：

| 疑问 | 首选命令 / 工具 | 开销等级 |
| :--- | :--- | :--- |
| 谁把 CPU 吃满了？ | `top -Hp` / `perf record` / `async-profiler` / `pprof` / `py-spy` | 低（1%–5%） |
| 进程卡在什么系统调用？ | `strace -p <PID> -T -f`（短期抓完即停） | 高（慎用于高 QPS） |
| **内核级追踪慢 IO/重传** | `bpftrace` / `bcc` 工具集（如 `biosnoop` / `tcpretrans`） | 极低 |
| 网络是不是在丢包/RST？ | `ss -tin` / `nstat -az` / `tcpdump -w cap.pcap` | 低～中 |

**Linux 资源命令关键列解码表**：

| 命令 | 重点盯住的列 | 异常阈值信号 |
| :--- | :--- | :--- |
| `vmstat 1` | `r` / `us` / `sy` / `wa` / `cs` | `r > CPU 核数 × 2` 表示 CPU 排队；`wa > 20%` 表示 IO 拖慢 |
| `iostat -xz 1` | `%util` / `await` / `r_await` | `await` 飙升（SSD 通常 < 5ms）说明盘饱和或队列过深 |
| `pidstat -u -d 1` | `%CPU` / `kB_rd/s` / `kB_wr/s` | 直接钉死哪个 PID 在狂写磁盘或烧满单核 |

**3 条实用 `bpftrace` 低开销排障单行命令（需 root 与对应内核支持，生产灰度验证）**：

```bash
# 服务端性能调优与线上排障
sudo bpftrace -e 'tracepoint:raw_syscalls:sys_enter { @[comm] = count(); } interval:s:5 { print(@); clear(@); }'

# 服务端性能调优与线上排障
sudo bpftrace -e 'kprobe:tcp_retransmit_skb { @[comm] = count(); }'

# 服务端性能调优与线上排障
sudo bpftrace -e 'tracepoint:syscalls:sys_enter_openat { @t[tid] = nsecs; } tracepoint:syscalls:sys_exit_openat /@t[tid]/ { $d = (nsecs - @t[tid]) / 1000000; if ($d > 10) { printf("%s %dms\n", comm, $d); } delete(@t[tid]); }'
```

---

## 第四部分：优化方法论与容量规划

### 第 11 课 不要过早优化：阿姆达尔定律与定量压测

#### 1. 不要过早优化：概念来路与适用边界

若数据库查询占总耗时 `80%`，JSON 序列化占 `5%`，将序列化压缩到 `0 ms` 也只能让接口快 **`5%`**。优化闭环固定 4 步：

优化闭环固定 4 步：

1. 设定明确量化目标（如 P99 从 `800ms` 降至 `150ms`）。
2. 先 Profile 找到占比最大的瓶颈，不靠猜测改代码。
3. 每次仅改动 1 处（控制变量）。
4. 同等流量与数据分布下复测，贴出前后对照表（无实测数据的优化视为未验证）。

不要凭直觉优化，先量化“热点占多少”。

不要凭直觉优化，先量化“热点占多少”。阿姆达尔定律：

若程序中可并行/可加速部分占比为 p、该部分加速 s 倍，总加速比为 `1 / ((1-p) + p/s)`。

假设一个接口 80% 时间在等待数据库、把数据库从 100ms 优化到 50ms，整体最多提升约 1.67 倍；如果只优化占 5% 的字符串拼接，就算把它降到 0，总时间也只减少 5%。

先用 profiler、日志分段、火焰图、SQL 耗时和外部调用统计确认真实热点，再做定量压测。

压测要固定环境、数据量、并发、预热和版本，记录 p50/p95/p99、吞吐、错误率和资源曲线；对比优化前后用同一负载和同一指标，不要拿不同机器/不同数据量的数字吹成绩。

对小优化先做微基准但注意 JIT 预热和测量噪声，对系统优化用端到端基准验证。

优化前写下假设和预期收益，优化后证明是否达到；如果收益低于成本就回滚。

验收产出是一张热点排序表和优化前后对照；错误做法是“看到循环就改”“加了缓存一定更快”，结果引入复杂度却没有改善用户指标。

#### 2. 经典后端性能加速 6 板斧

1. **消灭 `N+1` 查询**：循环 100 次查子表改写为 `WHERE id IN (...)`、`JOIN` 或 DataLoader 批量加载。
2. **批量写 `Batch`**：1 万条写入按 `500 条/批` 事务提交，减少网络往返与日志刷盘次数。
3. **瘦身载荷**：避免 `SELECT *`，按需投影列；公网开启 Brotli/Gzip，内网高频用 Protobuf。
4. **多级缓存**：本地短缓存 + Redis 承接重复读，配套防击穿与失效策略。
5. **非核心异步化**：短信、通知、报表丢入消息队列，缩短主链路延迟。
6. **连接复用**：全面启用 HTTP Keep-Alive 与 DB 连接池，消灭重复握手开销。

#### 3. 全链路压测与容量拐点图

#### 4. Lv1｜零基础最小版（保留本节原实战）

以下原有代码、命令和验收标准继续作为 Lv1 主证据；保留原文不重复堆一套。

```text
QPS ▲          /───── (过拐点后平台甚至下降!)
    │         /
    │        /  ← 拐点 (Knee Point)
    │       /     安全容量水位 = 拐点 × 50% ~ 70%
    │      /      限流熔断阈值 ≈ 拐点附近
    └────────────────► 并发数 (VU)
```

压测防失真规则：使用接近线上分布的随机测试数据（禁止全打同一商品 ID 制造假缓存命中）；严格隔离真实支付、短信与第三方扣费接口。

**k6 自定义指标阶梯压测脚本与优化前后对照表模板**：

```javascript
import http from 'k6/http';
import { check } from 'k6';
import { Trend } from 'k6/metrics';

const orderLatency = new Trend('order_list_ms');

export const options = {
  // 先声明可量化的发布阈值，再让压测数据负责证明或否决
  stages: [
    { duration: '1m', target: 50 },
    { duration: '2m', target: 200 },
    { duration: '2m', target: 400 },
    { duration: '30s', target: 0 },
  ],
  thresholds: {
    http_req_failed: ['rate<0.005'],
    order_list_ms: ['p(95)<120', 'p(99)<250'],
  },
};

export default function () {
  const userId = Math.floor(Math.random() * 50000) + 1; // 随机分散模拟真实流量
  const res = http.get(`http://127.0.0.1:8080/v1/orders?user_id=${userId}&limit=20`);
  orderLatency.add(res.timings.duration);
  check(res, { 'status 200': (r) => r.status === 200 });
}
```

| 迭代版本 | 唯一改动变量 | QPS | P50；P95；P99；错误率；DB CPU |
| :--- | :--- | :--- | :--- |
| **Baseline** | 原始代码（OFFSET + 缺联合索引） | `420` | `180ms`；`940ms`；`2,150ms`；`2.4%`；`96%` |
| **Round 1** | 补 `(user_id, created_at DESC, id DESC)` 索引 | `1,650` | `28ms`；`86ms`；`190ms`；`0.02%`；`38%` |
| **Round 2** | 改键集游标分页 + 投影列去 `SELECT *` | `2,840` | `14ms`；`42ms`；`95ms`；`0.00%`；`24%` |

#### 5. 运行与验收补全

- **目标**：保留上面的 k6 阶梯压测脚本，把原始结果落到 `k6-summary.json`，再用容量门禁决定是否发布。
- **最低版本**：k6 0.49+ 或项目锁定版本；Python 3.11+。保存上段脚本为 `perf/orders.js`，执行 `k6 run --summary-export=artifacts/k6-summary.json perf/orders.js`。
- **预期输出**：终端显示 `order_list_ms p(95)<120`、`p(99)<250` 与 `http_req_failed rate<0.005` 均为 `✓`，并生成 JSON 摘要。
- **故意改错看坑**：把阈值故意写成 `order_list_ms: ['p(99)<50']` 会看到 `thresholds on metrics 'order_list_ms' have been crossed`；原因是压测结果真实超线，修法是先查慢 SQL、锁等待和连接池，再重跑，严禁为了让红灯消失而放宽阈值。

#### 6. Lv2｜进阶升级（正规一线团队分层结构）

```text
order-api/
├── cmd/api/                 # HTTP 入口、优雅停机和探针
├── internal/order/          # 领域服务与事务边界
├── internal/repository/     # SQL、索引与分页游标
├── migrations/              # 可回滚数据库变更
├── perf/
│   ├── orders.js            # 已保留的 k6 阶梯场景
│   └── baselines/           # 版本化容量基线
├── scripts/capacity_gate.py # 发布前比较 P95/P99/错误率
└── artifacts/               # 压测摘要与脱敏证据
```

| 分层 | 职责 | 失败边界 |
| :--- | :--- | :--- |
| `perf/orders.js` | 按阶梯并发压测订单列表并固化阈值 | 阈值越线先查根因，禁止放宽阈值消红 |
| `scripts/capacity_gate.py` | 对比同数据量基线的 P99 与错误率 | 任一项越界即阻断发布 |
| `internal/repository/` | 参数化 SQL、索引与分页，消除慢查询 | 没有执行计划与慢 SQL 证据不改索引 |

`scripts/capacity_gate.py` 只比较同一数据规模和硬件规格，并同时检查延迟与错误率；可先用示例摘要验证：

```python
import json
import sys
from pathlib import Path

def metric(summary: dict, name: str) -> dict:
    # k6 的 --summary-export 把统计值放在 metrics.<name>.values 下
    data = summary.get("metrics", {}).get(name)
    if not data:
        raise ValueError(f"missing metric: {name}")
    return data.get("values", data)

def gate(current_path: str, baseline_path: str) -> list[str]:
    current = json.loads(Path(current_path).read_text(encoding="utf-8"))
    baseline = json.loads(Path(baseline_path).read_text(encoding="utf-8"))
    errors = []
    # p99 退化超过 20% 即阻断，避免平均值掩盖长尾请求
    cur_p99 = metric(current, "order_list_ms")["p(99)"]
    base_p99 = metric(baseline, "order_list_ms")["p(99)"]
    if cur_p99 > base_p99 * 1.2:
        errors.append(f"p99 regressed: {base_p99:.0f}ms -> {cur_p99:.0f}ms")
    failed_rate = metric(current, "http_req_failed")["rate"]
    if failed_rate >= 0.005:
        errors.append(f"error rate too high: {failed_rate:.3%}")
    return errors

if len(sys.argv) == 3:
    problems = gate(sys.argv[1], sys.argv[2])
    print("\n".join(problems) if problems else "CAPACITY_GATE=PASS")
    raise SystemExit(bool(problems))
print("usage: python capacity_gate.py current.json baseline.json")
```

预期输出：

```text
CAPACITY_GATE=PASS
```

#### 7. Lv3｜准上线加固清单（Production Readiness Gate）

- [ ] **密钥与数据隔离**：压测使用假订单、合成手机号和独立测试租户，凭据从环境变量注入且不入库。
- [ ] **可观测**：每个请求带 `request_id`，记录 P50/P95/P99、连接池等待、慢 SQL 与下游超时，日志中脱敏用户字段。
- [ ] **稳定性**：API、数据库和下游都设超时；创建接口用幂等键；进程收到 `SIGTERM` 后停止接新请求并排空连接。
- [ ] **安全底线**：查询全部参数化，读写接口鉴权并限流；压测环境不得连接生产支付、短信或真实扣费渠道。
- [ ] **容量与回滚**：以拐点 50%–70% 设安全水位，发布绑定镜像摘要；指标越界自动回滚上一版本。
- [ ] **CI 门禁**：基准压测、阈值比较、SQL 审查和敏感字段扫描共同决定是否允许发布。

**可测验收**： 相同数据量下 P99 变化不超过基线 20%，错误率低于 `0.5%`；故意注入 500ms 下游延迟时，限流、超时和降级均在预期时间触发。

简历量化表述：基于 k6 阶梯压测与自动容量门禁，将订单列表 P99 从 2.15s 降至 95ms，并以错误率与长尾双阈值阻断回归发布。

### 第 12 课 防止“优化引入更隐蔽的 Bug”

- **引入缓存** → 必补脏读、穿透/击穿/雪崩与一致性方案。
- **引入异步队列** → 必补丢消息、重复消费幂等与乱序处理。
- **引入并发多线程** → 必补竞态条件、死锁与线程安全核验。
- 所有性能改动附带**正确性回归验证 + 灰度放量（`1% → 10% → 100%`）+ 一键回退开关（Feature Flag）**。资金与数据正确性永远优先于毫秒级加速。

---

性能优化最容易引入更隐蔽的正确性 Bug。

缓存可能返回过期数据或把用户 A 的结果给用户 B；批量合并可能改变顺序、丢异常；异步化可能丢失上下文、重复提交或在事务外写库；连接池/线程池调大可能打爆数据库；锁粒度变化可能造成死锁或竞态。

优化前必须有可重复的正确性回归（功能测试、并发测试、幂等/权限断言），每次只改一个变量，先在测试/预发验证，再小流量上线。

上线时准备回滚开关和指标：错误率、延迟分位、GC、线程池队列、数据库连接、缓存命中、重复写入和业务成功率；灰度观察至少一个完整业务周期。

优化提交要写清“改了什么假设、验证了哪些边界、如何回滚”，不要混在功能需求里悄悄上线。

对缓存下线、批处理失败、重试风暴、锁超时和时钟变化做故障注入。

验收产出是一份优化风险清单和前后对比：性能提升多少、正确性如何证明、最坏情况如何恢复；错误做法是只跑快乐路径基准就全量发布，或把“性能问题”当作可以跳过事务和权限检查的理由。



### 第 13 课 线上事故 1黄金止血 Runbook

#### 1. 服务端性能调优与线上排障（第 13 课）：核心要点与使用条件

1. **定影响面（1 min）**：确认影响范围（全站 / 单接口 / 单地域 / 是否受损核心支付下单）。
2. **回滚最近变更（3 min）**：多数重大事故源自刚刚发布的变更，优先回滚而非线上试错。
3. **止血保核心**：开启限流与降级开关（暂时关闭推荐、报表、评论），保住登录与核心交易。
4. **留现场再重启**：摘流节点先导出 `jstack` / `pprof` / 堆快照 / 慢日志与 `dmesg`，再行重启恢复。
5. **周期同步**：每 10–15 分钟简短同步当前影响、止血措施与预计恢复时间。

#### 2. 无指责复盘（Blameless Postmortem）模板

追责个人只会诱发隐瞒风险；复盘应聚焦“为何系统与流程允许失误直接演变为事故”。文档 6 栏结构：

1. **精确时间线**（发生 → 告警 → 介入 → 止血 → 彻底恢复）。
2. **客观影响面**（受损时长、失败比例、业务损失口径）。
3. **根因 5-Why 分析**（逐层剥离表象）。
4. **检测盲区**（为何用户先于监控发现？告警阈值如何修正？）。
5. **防再发 Action Items**（明确负责人、截止日期与可验证验收标准，纳入排期闭环）。
6. **有效应急亮点**（沉淀值得固化的自动化止血措施）。

**完整无指责复盘参考模板（直接复制到团队 Wiki 使用）**：

```markdown
# 服务端性能调优与线上排障
- **严重等级**：SEV-2（核心接口错误率超 5% 持续 18 分钟）
- **影响范围**：仅华东区 `/v1/orders` 查询；下单支付不受影响，无资损。
- **时间线（UTC）**：
  - `14:02` 发版上线“订单导出摘要字段”
  - `14:05` 告警：P99 > 3s，5xx 达 8.2%
  - `14:08` 值班介入，对比 Trace 定位慢 SQL 占耗时 96%
  - `14:11` 回滚版本，错误率 2 分钟内归零（止血耗时 9 min）
  - `14:20` 在测试库复现：新增关联查询漏索引触发全表扫描
- **5-Why 根因**：
  1. 为何 504？→ DB 连接池打满排队超时。
  2. 为何打满？→ 新 SQL 对 800 万行表执行全表扫描，单查询耗时 4.2s。
  3. 为何上线前未发现？→ 测试库仅 500 行样本数据，扫描耗时 < 1ms。
- **Action Items（防再发）**：
  - [ ] CI 接入 SQL 审核门禁，强制新查询附百万级测试集 `EXPLAIN` 计划（@db-owner，2027-01-05）
  - [ ] DB 角色配置 `statement_timeout = 5s`，防单条慢查询拖垮连接池（@sre-owner，2027-01-03）
```

#### 3. 个人排障命令手册

将常用命令浓缩为单页卡片随时检索：

- **主机资源**：`uptime`、`free -h`、`vmstat 1 5`、`iostat -xz 1 3`、`df -h`、`df -i`、`lsof +L1`、`dmesg -T`。
- **语言剖析**：`top -Hp`、`jstack` / `arthas` / `async-profiler`（Java）、`go tool pprof`（Go）、`py-spy`（Python）。
- **网络与存储**：`ss -s`、`ss -lnt`、`tcpdump`、`EXPLAIN ANALYZE`、`pg_stat_activity`、Redis `SLOWLOG GET` / `--bigkeys`。
- **应急顺序**：`定范围 → 留现场 → 速回滚/降级 → 钉根因 → 复盘补防线`。

---

> **配套实战工程**：[backend-auth-outbox-starter](../../projects/backend-auth-outbox-starter/README.md) 可直接运行。建议动手：采集锁等待、延迟和错误率，沿证据定位一次故障。
