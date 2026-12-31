# 时序数据库与高基数治理：Prometheus、TimescaleDB、TDengine 与 VictoriaMetrics 实战（15 课 + 2 附录）


> **官方文档基线**（核验 `2026-12`）：[Prometheus Docs](https://prometheus.io/docs/) · [TimescaleDB Docs](https://docs.timescale.com/) · [TDengine Docs](https://docs.tdengine.com/) · [VictoriaMetrics Docs](https://docs.victoriametrics.com/) · [InfluxDB Docs](https://docs.influxdata.com/)

> **安全与正确性红线**：高基数字段不得进入常规 label；监控端口/API 不裸露公网，启用认证、网络隔离与最小权限。缺失不补零、Counter 不直接求和、保留删除前先完成聚合；备份与 HA 必须分别演练。

这门课围绕“让时间和标签算对，让高基数不爆炸，让告警可行动，让历史可恢复”组织：从时序模型和采集入门，进入 PromQL、Timescale 连续聚合、VictoriaMetrics/TDengine/Influx 选型，再做降采样、容量、安全、迁移与毕业平台。版本差异较大，所有语法与参数以官方当前文档为准。

<!-- WIDGET:tsb_tsdb_cardinality_lab -->

---

## 阶段一：零基础——时序模型、生态与采集（第 1–3 课）

### 第 1 课 时序数据的四大特征：追加写、时间窗、聚合与过期等 2 个连续主题

#### 1. 时序数据的四大特征：追加写、时间窗、聚合与过期

时序数据按时间持续追加，典型查询是最近几分钟/几小时的范围聚合，数据按周期过期，写入几乎不改历史。它与订单/用户表不同：一行价值在于与相邻时间点的形状和标签组合，数据量会随时间线性增长。

**先把机制拆开**

- 写入通常是批量/周期追加，时间戳与设备/服务标识是主键的一部分；迟到、重复、时钟偏差必须进入语义设计。
- 查询多读近期窗口并按时间桶分组，少见按单个时间点随机点查；索引应服务时间+实体/标签过滤。
- 保留策略应按业务价值分层：原始高精度短期保留、分钟/小时聚合长期保留、归档到对象存储。
- 时序库不是日志/全文/交易库；高基数文本和单条更新能力有限，跨业务关联要回到 OLTP 或分析系统。

**落地顺序**

1. 定义一张设备遥测的样本表：时间、device_id、site、温度、状态与写入时间。
2. 列出 5 个真实查询：最近 5 分钟告警、按小时均值、按站点排名、迟到补录和 30 天过期。
3. 据此选时间分区、标签与保留策略，而不是直接套关系库默认索引。

> 红线与边界：不要把任意日志正文或用户可控 ID 当标签；时序库会按标签组合创建序列，无界标签会直接击穿内存和索引。

**验收证据：** 能用自己的话区分时序与交易负载，并写出写入/查询/保留三条主线。 提交样本、查询清单和初版保留/降采样策略。


> **主流开发工具 / IDE**：推荐使用 **DataGrip / DBeaver** 或 **VS Code（SQL/YAML 扩展）**，**勿用系统记事本编写 SQL 与配置**。

#### 2. Metric、Sample、Series 与 Label：先认清模型

监控与 TSDB 通常用 metric name、label set、timestamp、value 描述样本；同一 metric 与同一完整标签集合构成 series，时间上不断追加样本。Prometheus、VictoriaMetrics 等概念相近，但有各自存储/索引和限制。

**先把机制拆开**

- label 是维度过滤和分组依据，不应承载无界请求 ID、用户 ID、完整 URL、错误堆栈或高熵内容。
- metric name 命名/单位/类型要稳定：计数器用累计值，仪表用瞬时值，直方图用桶与 sum/count，类型混用会算错速率。
- series 的唯一性靠完整 label 集合；新增一个随机 label 就可能把事件放大为一条新序列，历史上长期占索引。
- 版本/环境/区域等可枚举维度可用于过滤，但要限制基数；租户是否作为 label 取决于规模与隔离策略。

**落地顺序**

1. 写 10 个样本，标出 metric、labels、timestamp、value 与类型。
2. 把 `request_id` 从标签改为日志字段/样例 ID，计算序列数变化。
3. 为 counter 与 gauge 各设计一个查询，说明直接相减和 rate 的区别。

> 红线与边界：不要把错误消息全文、SQL、URL 全路径做标签；同一逻辑指标会生成无数序列并造成查询爆炸。

**验收证据：** 能准确说出 sample/series/label 的区别，并列出至少四个禁止入标签的高基数字段。 验收包含样本模型、序列数对比和类型说明。

### 第 2 课 Prometheus、Timescale、TDengine、VictoriaMetrics 全景等 2 个连续主题

#### 1. Prometheus、Timescale、TDengine、VictoriaMetrics 全景

Prometheus 强在拉取抓取、服务发现、PromQL 与告警；TimescaleDB 把超表/连续聚合/压缩带入 PostgreSQL；TDengine 面向 IoT 设备超级表；VictoriaMetrics 强调 Prometheus 兼容的规模化和高压缩；InfluxDB 也有自身生态。选型先看查询语言、采集方式与运维栈。

**先把机制拆开**

- 已有 Kubernetes/Prometheus 生态时，Prometheus 适合指标采集告警，长期/高基数可用远程写和兼容后端；不要把 Prometheus 当无限长期存储。
- 业务应用需要 SQL、事务、业务表关联时，TimescaleDB 常更自然；但要治理 chunk、索引、压缩与数据库连接。
- 设备遥测要有设备模型、离线补录与高压缩，TDengine 值得评估；如果团队不熟悉集群/生态，迁移成本可能抵消收益。
- VictoriaMetrics 适合高规模 Prometheus 兼容指标，但要验证查询兼容、告警链路、备份和企业支持边界。

**落地顺序**

1. 用“监控告警、IoT 遥测、业务时序 SQL、超大规模指标”四个场景做选型矩阵。
2. 为每个候选写出采集、查询、保留、HA、成本与团队技能前提。
3. 做一个小型 POC，不只看导入 QPS，还测并发聚合与恢复。

> 红线与边界：不要按营销 benchmark 一眼定输赢；标签模型、查询分布、值分布、采集协议与运维能力会把结论完全改变。

**验收证据：** 能按场景解释四类时序系统的不同强项与边界，并记录未验证假设。 提交对比矩阵、POC 数据和选择理由。

#### 2. TimescaleDB 超表（Hypertable）、Chunk 与索引

TimescaleDB 基于 PostgreSQL 扩展，把普通表变成按时间分区的 hypertable，内部切成 chunk。它保留完整 PostgreSQL SQL、事务与生态，同时用时间分区、压缩、连续聚合处理时序规模；不是换数据库语言。

**先把机制拆开**

- 创建 hypertable 要选时间列，并按数据量与查询窗口设置 chunk 时间间隔；chunk 过小会增加规划开销，过大不利于裁剪/压缩。
- 业务实体/租户维度可与时间形成组合索引，但应基于查询；PostgreSQL B-tree、BRIN、partial 等索引各有成本。
- PostgreSQL 的连接、vacuum、WAL、备份与扩展仍是责任；hyper 表不会自动消除大事务或热索引问题。
- 压缩、连续聚合与保留策略是后台任务，版本/企业版功能差异及权限要核对当前官方文档。

**落地顺序**

1. 创建一个按小时 chunk 的 sensor_readings hypertable，插入多天样本。
2. 查看 `timescaledb_information.chunks` 与执行计划，确认时间过滤裁剪到少量 chunk。
3. 按 device_id+time 建组合索引，比较单设备时间范围查询与全设备聚合。

> 红线与边界：不要为了‘时序’把业务所有表都转 hypertable；只有持续按时间追加、生命周期明确的表适合，频繁跨时间更新的表要谨慎。

**验收证据：** 能解释 hypertable/chunk 与普通表关系，并证明一次查询裁剪到正确 chunk。 提交建表、chunk 列表、索引与查询计划。

### 第 3 课 时间类型、精度、时区与乱序样本等 2 个连续主题

#### 1. 时间类型、精度、时区与乱序样本

时间戳是时序数据的骨架。选在微秒/毫秒/纳秒精度时，要考虑采集端时钟、存储类型、查询分桶与精度损失；所有存储统一 UTC，展示层再转业务时区，避免夏令时/跨区把日聚合切错。

**先把机制拆开**

- 应用与数据库的时间类型要明确 precision 和 timezone；字符串时间会让 range/分桶/索引失效或产生隐式转换。
- 迟到写入要保留原事件时间与接收时间，查询可用水位/宽限期决定是否重算聚合；不能只按入库时间冒充事件时间。
- 重复样本用 entity+timestamp+metric/标签或幂等键处理；不同后端的去重语义不同，必须测重复写入。
- 采样时钟漂移、NTP 与服务时钟差会影响跨源关联；需要时钟偏移监控与事件时间诊断。

**落地顺序**

1. 用毫秒与微秒时间各写样本，比较查询时间桶和聚合结果。
2. 构造延迟 5 分钟的样本，验证窗口是否包含以及如何处理迟到。
3. 重复写入同一时间点，记录存储行数/序列值与后端去重差异。

> 红线与边界：不要把本地时区的无时区 timestamp 当全局时间；在跨区域系统中它会制造重复/缺失小时和错误告警窗口。

**验收证据：** 能统一 UTC 存储/本地展示，区分事件与接收时间，并说明乱序/重复处理。 提交时间边界、迟到样本、重复测试与查询结果。

#### 2. 采集与写入：拉取、推送、批量与背压

Prometheus 常主动 scrape exporter；IoT/应用也可通过 HTTP/gRPC/消息队列推送。写入路径要有批量、重试、限流、时钟校正与故障缓冲；采集端丢失和重复与数据库问题同样会造成错误结论。

**先把机制拆开**

- 拉取模式易做服务发现和健康检查，但目标不可达就缺样本；推送适合短任务/设备，需考虑认证、顺序与重试。
- 批量写入要控制包大小/频率、序列数量与失败重试；背压时保留本地有界缓冲或告警，不能无限积压内存。
- 采集端标签白名单、单位、采样周期与超时要在源头控制，否则坏标签进入存储后才清理代价更高。
- 写入和查询共用资源，突发补录/重放可能拖慢实时告警；应隔离任务、限速并监控延迟。

**落地顺序**

1. 用官方 exporter/本地脚本产生一个 metric，按固定间隔采集。
2. 模拟后端超时，验证有界缓冲、重试退避与丢弃告警。
3. 测一次 10 倍补录流量对实时写入/查询延迟的影响。

> 红线与边界：不要让采集器无限重试或把未发送样本永久放内存；进程崩溃会丢失或重启后重放旧数据，必须有持久/有界策略和幂等。

**验收证据：** 能画出采集→批量→TSDB 的路径，并证明背压与重试不会拖垮实时查询。 提交采集配置、延迟/丢失实验、缓冲上限和补录隔离。

---

## 阶段二：入门——高基数、Timescale 与 PromQL（第 4–6 课）

### 第 4 课 标签高基数爆炸：头号事故的数学与事故面等 2 个连续主题

#### 1. 标签高基数爆炸：头号事故的数学与事故面

> 配图占位 `P-243`：低基数设备标签稳定索引 vs 高基数随机 ID 标签引发内存爆炸对比图（目标文件 `assets/illustrations/timeseries-db-prometheus-timescale/01-tsdb-cardinality-explosion.webp`）

引擎按完整 label set 维护 series。若 `metric{device}` 只有 1,000 条，再加 `user_id` 有 20 个、`request_id` 每个请求不同，序列数会从千级膨胀到百万/十亿级；每个序列占内存、索引与查询扫描。

**先把机制拆开**

- 基数估算要乘标签组合，不是只数 label 个数；看似小的维度集合会形成笛卡尔积，迟到/历史序列还会持续留存。
- 高基数字段通常应写日志、trace、样例事件表或低采样聚合，不进入 Prometheus series；确有需要先归一/分桶/裁剪。
- PromQL 聚合/rate 本身不能修复底层序列爆炸；查询返回空或超时前，写入和内存已经被消耗。
- 租户 ID 若规模大也不适合普通 label；可用多租户后端/隔离实例、专用 TSDB 或明确层级设计。

**落地顺序**

1. 用 1000 设备×20 用户×1 万请求演示序列乘法，写出增长公式。
2. 从 exporter 标签清单找出 request_id、URL path、错误文本，改成日志/样例或模板化。
3. 在测试实例观察 number of series、内存与摄入失败，对比治理前后。

> 红线与边界：不要把超时单纯归因于机器不够；先检查 series 数和最新标签值。加机器只会延迟同一场基数爆炸。

**验收证据：** 能计算标签组合基数，识别并移除四类高熵标签，并用指标证明治理有效。 提交标签字典、序列数/内存曲线、修复差异与回归规则。

#### 2. Timescale 连续聚合、保留策略与压缩

Timescale 的 continuous aggregate 把 raw 时序按时间桶预先聚合，refresh policy 在后台增量刷新；retention policy 删除过期 chunk，compression policy 压缩旧 chunk。三者把实时查询、长期保留与磁盘成本拆开。

**先把机制拆开**

- 连续聚合要定义时间桶、分组标签与聚合函数；平均值不能从小时平均再次简单平均，应保存 sum/count 或按正确语义聚合。
- 实时查询会合并 materialized 与 recent raw 数据，迟到事件/刷新间隔影响结果时点；需要监控 last refresh 和结果对账。
- 压缩适合较旧 chunk，配置 segmentby/orderby 要服务查询与压缩；压缩后更新/删除可能更贵，先验证版本和工作流。
- 保留策略要带滞后窗口避免删除尚未聚合的 raw，以及备份/归档衔接，删除不是异步任务一开就立即完成。

**落地顺序**

1. 建 raw 表与小时均值/计数连续聚合，比较直接查询与聚合查询延迟。
2. 插入迟到样本并手动/等待刷新，记录实时与物化口径差异。
3. 配置 30 天保留与 7 天后压缩，观察 chunk 状态与磁盘变化。

> 红线与边界：不要只保留 avg 而丢弃 count/sum；下游无法按设备/时间再加权平均会得到错误总量，且降采样后原始数据删除就无法修复。

**验收证据：** 能设计正确的 rollup 字段、刷新与保留滞后，并证明查询/删除按预期执行。 提交策略 DDL、查询对比、刷新延迟与对账结果。

### 第 5 课 降采样与保留：原始、分钟、小时、归档分层等 2 个连续主题

#### 1. 降采样与保留：原始、分钟、小时、归档分层

> 配图占位 `P-244`：实时秒级热块→分钟级降采样聚合→过期自动淘汰滚动时间窗（目标文件 `assets/illustrations/timeseries-db-prometheus-timescale/02-tsdb-chunk-rollup-retention.webp`）

长期保留全部原始样本通常不经济。分层保留不是简单每层把上一级平均：应保留 count、sum、min、max、分位数/直方图等可合并状态，标注对齐和迟到规则，并为风控/审计保留不可降采样窗口。

**先把机制拆开**

- 分钟/小时 rollup 的桶对齐要统一 UTC，边界采用半开区间避免重复/遗漏；时间桶的标签与源序列必须可追溯。
- 不同查询 SLA 对应不同层：实时告警读原始/秒级，容量报表读分钟/小时，年度审计读日/月归档。
- 降采样任务要幂等，可重跑，失败可补齐；水位记录最新完整桶与迟到宽限期。
- 保留到期后原始数据不可恢复，若合规/回溯需要更长窗口，应归档不可变对象并保留恢复索引。

**落地顺序**

1. 设计 raw 7 天、1m 90 天、1h 2 年、日归档 5 年的层级。
2. 写明每层字段：count/sum/min/max/直方图与维度，验证分钟→小时可合并。
3. 让聚合任务延迟/失败，确认不误删未聚合 raw 并能重跑。

> 红线与边界：不要在降采样后才补做分位数；提前丢弃样本或用不可合并的近似值，会让历史报表永久失真。

**验收证据：** 能设计可合并的分层聚合、watermark 和生命周期，证明重跑幂等。 提交分层 Schema、示例合并公式、失败重试与容量表。

#### 2. PromQL 基本功：selector、rate、increase 与范围向量

PromQL 查询先选 metric/labels，再用范围向量 `[5m]` 和时间函数计算。Counter 应用 `rate()`/`increase()`，gauge 用 avg/max 等；函数前的范围窗口、计数器重置、采样间隔不匹配会造成虚假尖峰或漏报。

**先把机制拆开**

- selector 要写必要标签，避免无限制全选；正则匹配要锚定/限制，label_replace 等不要在源头造高基数。
- `rate(counter[5m])` 需要足够样本点，窗口太短会缺数据，太长会平滑掉短故障；窗口至少覆盖 2–4 个 scrape 间隔。
- Histogram 用 `histogram_quantile` 分位数，注意桶边界、聚合标签与_ bucket/_sum/_count 配套；不是每个数据源都有原生 histogram。
- 告警表达式要避免向量匹配维度错误（on/ignoring、group_left），查询结果为空也可能是标签/target 丢失而非指标为 0。

**落地顺序**

1. 写 `rate(http_requests_total[5m])`，制造 counter reset 观察函数是否合理。
2. 在 histogram 上按服务求 P95，比较 sum(rate(...)) by (le) 的必要性。
3. 把 scrape 间隔改为 30s，测 1m/5m 窗口的样本不足/平滑差异。

> 红线与边界：不要直接对 counter 做 `sum(counter)` 当 QPS；累计值不是速率且重启会重置，必须先 rate/increase 再按正确标签聚合。

**验收证据：** 能写出 Counter/Gauge/Histogram 三类查询，并解释窗口与标签聚合。 提交 PromQL、输入样本、结果/边界和告警表达式检查。

### 第 6 课 TimescaleDB 压缩、chunk 监测与任务运维等 2 个连续主题

#### 1. TimescaleDB 压缩、chunk 监测与任务运维

Timescale 的压缩把旧 chunk 按列/段组织，降低磁盘但会增加按行更新和某些查询的解压成本。chunk 大小、压缩策略、后台任务与 vacuum/WAL 共同决定长期运维是否稳定。

**先把机制拆开**

- 压缩前确认版本/许可是否支持、segmentby/orderby 与查询模式匹配；不要把所有列盲目设成高强度压缩。
- 监控压缩任务成功/失败、chunk 范围、压缩前后大小、查询延迟与后台 job；压缩不是即时完成，失败不会自动恢复。
- 过期 chunk 删除、连续聚合刷新、压缩和备份可能同时争抢 IO/CPU；给任务设窗口、并发和资源余量。
- 备份恢复后确认 chunk 元数据、索引、压缩状态与连续聚合都能继续工作，而不只是数据可 SELECT。

**落地顺序**

1. 建一个 7 天 chunk 表并开启旧 chunk 压缩，记录前后大小与查询延迟。
2. 暂停/恢复压缩任务，注入一次失败并查看 job 日志与告警。
3. 在压缩 chunk 上执行迟到/更新查询，记录性能与正确性边界。

> 红线与边界：不要把压缩当成免费节省；压缩后更新/重写和查询解压都要测试，版本/许可不清时先查官方文档。

**验收证据：** 能配置并监控压缩/chunk/job，恢复后验证数据与后台任务。 提交策略、job 记录、压缩前后资源与恢复测试。

#### 2. PromQL 进阶：聚合、向量匹配与 Histogram 分位

PromQL 的向量匹配比普通 SQL JOIN 更隐式：默认按完整 label 集合匹配，on/ignoring/group_left/group_right 会改变维度，写错会返回空或重复。Histogram 分位数还要正确聚合桶、保留 le 与 sum/count。

**先把机制拆开**

- 先 `sum by (service)`/`avg by` 减少维度再做二元运算，避免无意按 instance/pod 匹配；用 `on(job)` 显式声明关联键。
- `histogram_quantile(0.95, sum by (le, service)(rate(bucket[5m])))` 中 le 不能丢，桶边界要有足够上界覆盖真实延迟。
- 向量匹配缺失一侧时结果为空是常见数据质量问题，应检查 label 交集/时间戳对齐，不要盲目加 group_left 硬凑。
- 高基数 grouping/without 会放大聚合成本，查询前限制 selector/time range，并记录 PromQL 评估延迟。

**落地顺序**

1. 写一个按 service 求 P95 的 histogram 表达式并对照原始桶分布。
2. 构造两个维度不一致的向量，比较默认/on/ignoring 结果与错误。
3. 用 `--rules`/promtool 测试或本地样本验证聚合与告警语义。

> 红线与边界：不要给错误表达式加 group_left 就认为修好；如果右向量匹配不唯一会报 many-to-many，说明指标设计或聚合粒度有问题。

**验收证据：** 能解释二元匹配维度与 Histogram 分位，并用测试样本证明结果正确。 提交 PromQL、标签交集、分位输出与失败匹配案例。

---

## 阶段三：进阶——Prometheus、VictoriaMetrics、Influx/TDengine 与乱序（第 7–9 课）

### 第 7 课 Prometheus scrape、exporter、relabel 与标签治理等 2 个连续主题

#### 1. Prometheus scrape、exporter、relabel 与标签治理

Prometheus 从 targets 拉取 `/metrics`，service discovery 发现实例，relabel 在采集前重写标签；prometheus.yml/relabel 配置决定最终 series 与保留标签。标签治理必须在入口完成，而非后端出事后补救。

**先把机制拆开**

- exporter 暴露规范 metric/type/help 与稳定标签；应用自定义指标要测命名冲突、样本量和泄露的临时标签。
- relabel 可以 drop 低价值 target、改 job/instance、提取有限维度；regex 必须谨慎，避免把高基数路径/错误信息保留下来。
- 抓取超时与 scrape_interval 要匹配目标规模；目标慢会拖慢整个 scrape 周期并产生 stale 序列。
- 服务发现元数据标签不等于业务标签；instance 会随实例重建变化，聚合/告警不能依赖不稳定的实例值。

**落地顺序**

1. 搭一个 exporter，检查 `/metrics` 的 metric 与 label 集合。
2. 用 relabel 丢弃 debug 标签并保留 env/region/team，验证最终 series。
3. 模拟一个慢 target/不可达 target，观察 scrape_duration、up 与告警。

> 红线与边界：不要把 Prometheus relabel 写成宽泛 replace 把原始路径/用户输入带入 label；正则与保留标签必须有白名单和样本审计。

**验收证据：** 能配置服务发现/relabel 并在入口削减高基数标签，证明抓取失败可见。 提交 scrape 配置、最终标签样例、series 数与失败演练。

#### 2. Prometheus 告警、Alertmanager 与降噪

告警规则在 Prometheus 评估，Alertmanager 负责分组、静默、抑制、路由与通知。可靠告警要区分症状与原因，设置合理的 `for`、阈值与缺失数据策略，避免噪声把真正事故淹没。

**先把机制拆开**

- 每个告警要有 owner、影响、查询、阈值、for、severity 与 runbook；阈值来自 SLO/历史基线，不是随便拍。
- Alertmanager 用 group_by/inhibit_routes 把同源故障合并，维护窗口/静默要有到期与审批，不能永久静音。
- Prometheus 自身不可用/规则失败要单独监控；告警查询无数据时要显式处理，不能把 empty vector 当正常。
- 演练从阈值触发→路由→通知→确认→恢复，检查重复、抑制和漏报；通知渠道不可达也要可见。

**落地顺序**

1. 为服务错误率、延迟、target down 写三条带 severity/runbook 的规则。
2. 用 Alertmanager 分组/抑制模拟雪崩，确认只发送一条可行动通知。
3. 故意让规则查询为空/规则加载失败，验证存在独立 watchdog。

> 红线与边界：不要用大量静态阈值制造告警疲劳；没有处置 runbook 和 owner 的告警会被人静音，真正故障反而被错过。

**验收证据：** 能写出可行动告警并在演练中证明分组、抑制、恢复与漏报处理。 提交规则、路由/抑制配置、通知记录和 runbook 链接/步骤。

### 第 8 课 Recording Rules、规则评估与 Prometheus 自监控等 2 个连续主题

#### 1. Recording Rules、规则评估与 Prometheus 自监控

Recording rules 预计算昂贵/常用 PromQL 并保存为新的指标，告警规则则评估条件。规则能把查询压力从仪表盘转移到周期评估，但会增加序列与存储；规则本身失败、过慢或无数据同样需要监控。

**先把机制拆开**

- 只预计算被仪表盘/告警高频复用的表达式，限制输出 label 与频率；新指标也消耗 series/存储，需纳入预算。
- 规则文件要版本管理、单元测试/`promtool` 校验，部署 reload 后检查 last evaluation、duration、errors 与样本。
- Prometheus 自监控包括规则失败、配置 reload 失败、scrape 失败/慢、TSDB compaction、远程写 lag 与磁盘水位。
- 预计算值与即时查询要有对账，表达式窗口/标签变更后旧 recording series 需清理/告警。

**落地顺序**

1. 把一条高的 rate 聚合写成 recording rule，比较仪表盘查询耗时与新增 series。
2. 故意写错规则查询，确认 Prometheus 自监控能报警且不影响其他规则。
3. 重启/reload 后检查 rule 输出与原始查询数值一致。

> 红线与边界：不要用 recording rule 掩盖慢查询根因；无穷新增 recording 指标会制造另一场高基数和存储爆炸。

**验收证据：** 能安全创建/测试/监控规则，并量化它对查询与存储的影响。 提交规则 YAML、测试输出、series 增量、错误告警与对账。

#### 2. VictoriaMetrics 与 Prometheus 兼容：高基数治理思路

VictoriaMetrics 常用于更高规模或更低成本的 Prometheus 兼容指标存储，提供单机/集群版本与类 PromQL 查询。兼容不代表所有函数/标签/告警语义完全一致，高基数也不是无限制使用用户的理由。

**先把机制拆开**

- 先明确写入协议、remote write/抓取、查询 API 与告警接入；不要把 Prometheus 配置原样复制后假设所有扩展函数存在。
- 集群版本有 vminsert/vmselect/vmstorage 等组件，网络、副本、租户/账户、备份与容量模型要单独规划。
- 高基数标签仍会增加内存、磁盘与查询成本；label 过滤/脱敏/聚合与保留策略在入口和查询层都要做。
- 基准需覆盖首查/冷查、并发、告警评估、恢复与数据重写；迁移可双写与对账，不应直接停旧监控。

**落地顺序**

1. 用同一批 metrics 在 Prometheus/Victoria POC 中比较导入、查询与磁盘。
2. 检查关键 PromQL/告警函数兼容性和告警语义差异。
3. 设计 remote write 迁移：双写、抽样对比、告警影子运行与回退。

> 红线与边界：不要因为单价低就省掉 HA、备份和团队培训；监控系统自己不可观测时，业务故障会一起失明。

**验收证据：** 能说明兼容边界、集群组件与迁移流程，并用关键查询验证。 提交兼容性清单、POC 数据、迁移/回滚和成本表。

### 第 9 课 InfluxDB、TDengine 与业务场景差异等 2 个连续主题

#### 1. InfluxDB、TDengine 与业务场景差异

InfluxDB 在时间序列线协议、Flux/InfluxQL 等生态上有自身演进；TDengine 用超级表/子表和设备模型服务 IoT 高压缩。选择时看数据模型、查询语言、写入协议、长期支持版本与运维团队，不要只比较单次写入 QPS。

**先把机制拆开**

- InfluxDB 的版本间查询语言/功能差异明显，必须锁定目标版本与客户端库；bucket/measurement/tag/field 模型要避免高基数字段。
- TDengine 超级表把同类设备 schema 统一、子表按设备隔离，适合遥测；但跨业务 SQL、复杂关联和生态能力要按版本验证。
- IoT 的离线补录、乱序、设备生命周期、压缩与数据保留是主考；监控指标则更强调 PromQL/告警与服务发现。
- 迁移要核算应用改动、schema/查询重写、历史归档和培训；多套 TSDB 的运维成本常被低估。

**落地顺序**

1. 为 Influx/TDengine 各建一个小样本：设备/位置/温度/状态和时间。
2. 用相同 5 条查询比较 API/SQL 表达与结果口径。
3. 列出迁移所需的标签映射、精度与时区转换、历史回填和告警改造。

> 红线与边界：不要把 InfluxDB 2.x、3.x 或各发行版文档混用；TDengine SQL 与标准关系 SQL 也只是部分兼容，执行前要核对当前版本文档。

**验收证据：** 能对两种引擎的模型/查询/版本差异做明确记录，并评估迁移工作量。 提交样本表、查询对照、版本矩阵与未验证风险。

#### 2. 乱序、补录、重复与缺失：时序正确性治理

真实采集会迟到、重放、丢点或时钟偏差。时序系统要明确事件时间、接收时间、watermark、允许迟到窗口与去重键；否则实时聚合和离线重算结果不一致，告警也会抖动。

**先把机制拆开**

- 乱序数据可能落入已关闭时间桶，需要宽限期、回填重算或保留 raw；不同后端允许迟到的行为不同，需版本化配置。
- 重复样本用 entity+metric+timestamp+必要标签或事件 ID 去重；无法去重时，聚合口径要明确接受 at-least-once。
- 缺失值不等于 0：计数器缺样本时 rate 可能未知，仪表缺失可能是采集故障；告警与图表不得用插值掩盖真断点。
- 写一个跨实时/离线对账：同一时间窗按事件时间重算，与预聚合/告警结果比较差异并追踪原因。

**落地顺序**

1. 注入迟到 10 分钟、重复两次、随机缺失 10% 的样本。
2. 记录 raw/rollup/告警结果差异，设置允许迟到与补算。
3. 建立每日对账指标并演练一次补录后的修复。

> 红线与边界：不要为了让曲线连续把缺样本填 0 或线性插值；这会把监控盲区伪装成正常低负载，导致漏报。

**验收证据：** 能分辨事件时间与接收时间，处理乱序/重复/缺失，并证明实时与离线口径。 提交异常样本、恢复结果、对账 SQL 与告警行为。

---

## 阶段四：深入——降采样、保留、看板、容量与高可用（第 10–12 课）

### 第 10 课 降采样设计：可合并聚合与正确均值等 2 个连续主题

#### 1. 降采样设计：可合并聚合与正确均值

降采样不是把每个值简单相加/平均。分钟层保存 count、sum、min、max、histogram/quantile 状态，小时层才能正确合并；平均值 `avg` 不能从已有 avg 直接再平均，需要加权 sum/count。

**先把机制拆开**

- 定义桶对齐（UTC 起点/半开区间）、迟到宽限、watermark 与重算窗口；每个 rollup 任务要幂等可重跑。
- 标签维度决定 rollup 粒度：只保留业务要筛选的稳定维度，避免把 request_id 带入聚合表再次爆炸。
- 数据保留越久，可查询精度越低；图表标注 aggregation/rollup，以免把分钟均值当瞬时值。
- 分位数可合并性差，需直方图/tdigest 等状态或接受近似；报告要写清误差与采样方法。

**落地顺序**

1. 建 raw→1m→1h 三层，字段包含 count/sum/min/max。
2. 验证 `sum/sum count` 加权均值与直接 avg(avg) 的差异。
3. 让任务在中途重复运行，确认结果不翻倍且 watermark 正确。

> 红线与边界：不要把不可合并的 p95、去重集合或上一次状态直接当下一层输入；没有状态设计，长期降采样必然失真。

**验收证据：** 能设计正确的可合并 rollup，说明迟到/幂等并验证层级结果一致。 提交表结构、合并公式、重跑测试与误差说明。

#### 2. 保留策略、归档与成本控制

保留策略是成本与合规的边界：实时告警可能只需数天 raw，容量报表保留数月 rollup，审计要求长期不可变归档。删除前要确保 rollup 已覆盖且备份/归档可恢复。

**先把机制拆开**

- 先按数据类别定义保留，不能对所有 metric 一刀切；高频/低价值指标可采样，告警/财务相关指标保留更长。
- 保留任务要有滞后与审计，确认未聚合 chunk 不被提前删除；删除失败/重试要幂等并告警。
- 归档对象要分区、时间范围与索引，恢复时能按查询窗口取回；归档也可能是敏感数据，继续做权限/加密/生命周期。
- 容量表要含索引、压缩、历史复制、对象存储请求和重算/回填临时空间，不能只算原始样本字节。

**落地顺序**

1. 写 raw/rollup/归档三层保留策略与每层 owner。
2. 用测试时间旅行验证删除边界、延迟和保留窗口。
3. 模拟归档恢复 1 小时数据并核对查询结果，计算成本。

> 红线与边界：不要设置自动删除却不验证 rollup 完整性；也不要把归档文件放在无人知道密钥/格式的位置，恢复时等同于没有。

**验收证据：** 能给出保留策略、删除滞后、归档恢复和成本模型，并完成一次演练。 提交策略表、删除/恢复日志、对象清单和容量估算。

### 第 11 课 Grafana/看板：从查询到可行动图形等 2 个连续主题

#### 1. Grafana/看板：从查询到可行动图形

看板不是把所有指标堆成墙。每张图要回答一个问题：时间范围、聚合窗口、单位、标签过滤、阈值和注释都应与 runbook 对齐。Grafana（或其他前端）只是展示层，查询和后端资源仍要治理。

**先把机制拆开**

- 图表类型服务问题：时间趋势用折线、比例用堆叠/饼图谨慎、分位数用 P95/P99 并标注样本数，避免平均值掩盖尖峰。
- 查询要限制时间窗、最大数据点与标签过滤；高基数 legend/自动变量会让浏览器和数据库同时变慢。
- 告警阈值/部署事件/变更注释放在同一时间轴，帮助解释相关性；不要让人凭截图猜根因。
- 看板要有 owner、版本与数据来源链接，导出/分享不泄露 token 或跨租户数据。

**落地顺序**

1. 为一个服务做三张图：错误率、P95/P99、吞吐与实例数。
2. 把采样间隔与查询 step 对齐，避免图表点数过多或过度平滑。
3. 给看板加 owner/runbook/变更注释，并测 30 天/3 小时窗口的查询成本。

> 红线与边界：不要用一张全局总平均图判断局部故障；平均值会被健康实例稀释，必须按服务/实例/区域拆分并看样本量。

**验收证据：** 能设计可行动看板并说明图表口径、查询成本和 owner。 提交看板 JSON/截图说明（若离线）、查询、时间窗与资源测时。

#### 2. 容量与性能：序列、样本速率、查询扇出

TSDB 的容量由活跃序列、每序列样本速率、保留/复制、索引基数和查询模式共同决定。只算总样本字节会漏掉 series 内存、查询扇出与 compaction/降采样开销。

**先把机制拆开**

- 先算 samples/sec 与 active series：`series × (1/interval)`；再做保留/复制/压缩倍数与 20% 余量。
- 查询会拉取标签匹配的全部序列并分组/聚合，变量替换和 without 聚合可能放大扫描；限制时间、label 和并发。
- 写入峰值、压缩/降采样任务、备份和查询同时发生时的资源争抢要压测，不只看空库导入。
- 扩容指标：series 数、label 基数、内存、磁盘、查询队列、scrape 延迟、断点与恢复时长；到阈值前预警。

**落地顺序**

1. 用真实/模拟指标做容量表并和监控实测对比。
2. 压测 10/50 并发范围查询，记录扫描序列、P95/P99 和内存。
3. 模拟 2 倍写入峰值与降采样任务同时运行，决定限流/扩容/降采样策略。

> 红线与边界：不要以总数据量代替工作集估算；长期低频数据多但近期热点序列少，内存和查询性能取决于活跃序列与窗口分布。

**验收证据：** 能给出 series/样本/查询/并发四维容量模型，并有压力测试验证。 提交公式、参数、压测曲线、瓶颈与扩容阈值。

### 第 12 课 `【核心必学】` 高可用、复制、备份与恢复演练

不同 TSDB 的 HA 语义不同：Prometheus 多副本抓取+远程存储/Alertmanager 集群、VictoriaMetrics 集群复制、Timescale PostgreSQL 流复制/PITR、TDengine 副本。无论哪种，备份必须独立于副本并可恢复。

**先把机制拆开**

- 明确 RPO/RTO：监控缺失几分钟能否接受？告警历史/审计需要多久？选择同步/异步复制、备份频率与保留。
- 备份要覆盖配置、schema/规则、Alertmanager 状态/静默（合规需要时）与数据；恢复后验证查询、标签、告警与权限。
- Prometheus 本地 TSDB snapshot 不等同于跨节点高可用；远程写/长期存储与本地回放要设计重复/缺失。
- 演练包含单节点宕机、磁盘损坏、误删时间窗、网络分区和升级回滚，记录实际 RTO（故障后多久必须恢复） 与数据缺口。

**落地顺序**

1. 画 HA 拓扑和 RPO/RTO 表，列出每类组件的故障域。
2. 从备份恢复到隔离环境，验证最近 1 小时查询与告警规则。
3. 停一个节点/制造网络分区，确认服务读写与恢复动作。

> 红线与边界：不要因为复制成功就省略 PITR/备份；CSD 与逻辑误删会复制，且监控系统本身的恢复常被安排在真正事故之后才想起。

**验收证据：** 能用演练证明 HA 和备份恢复，明确 RPO/RTO、告警缺失与回滚。 提交拓扑、备份清单、恢复日志、故障时长和未验证风险。

---

## 阶段五：精通——多租户、数据质量、治理、迁移与平台收官（第 13–15 课）

### 第 13 课 多租户、认证与指标安全等 2 个连续主题

#### 1. 多租户、认证与指标安全

时序系统会暴露服务拓扑、租户、实例和性能数据。多租户要在查询/写入认证、数据隔离、标签、保留和成本上设计；Prometheus 基础版本自身认证有限，常见做法是放入受控网络并前置代理/多租户后端。

**先把机制拆开**

- 不要让公网无认证访问 Prometheus、Grafana、Alertmanager 或 TSDB HTTP 端口；TLS、反向代理认证、网络 ACL 和最小权限一起用。
- 租户隔离可用独立实例/数据库/bucket/账户或强制查询过滤；共享后端要验证 label 注入、查询参数和 API 不能越权。
- label 和日志会泄露 URL、用户/客户 ID、内部主机名；敏感字段脱敏、白名单、保留期与导出权限要明确。
- 管理员/静默/告警路由权限分离，API token 不写进 dashboard、仓库或日志；轮换与审计要可追踪。

**落地顺序**

1. 检查监听与认证，模拟匿名/错误 token 访问被拒绝。
2. 用 tenant A 账号查询边界外数据，确认代理/后端强制过滤。
3. 审计标签/看板/导出中的敏感信息并清理临时 token。

> 红线与边界：不要把‘内网监控’当成无敏感信息；横向移动后拓扑和指标就是攻击地图，开放 query API 还可能执行昂贵查询。

**验收证据：** 能证明认证、租户隔离、敏感标签治理、最小权限与审计。 提交端口/认证矩阵、跨租户拒绝日志、脱敏样例与 token 轮换计划。

#### 2. 缺失插值、聚合口径与数据质量对账

时序图上的连续性常常是插值假象。缺失可能来自采集失败、目标下线、网络分区或保留过期；仪表缺失不应补 0，计数缺失不能直接 rate。要有数据质量指标、对账与可解释的空洞。

**先把机制拆开**

- 区分 `no data`、真实 0、NaN 与 stale marker；查询/PromQL 对 empty vector 的告警语义要明确。
- 插值只用于展示且需标注；聚合前不能凭空造样本，实时与离线重算应采用同一事件时间和迟到规则。
- 按天/小时对账样本数、序列数、聚合 sum/count 与 Kafka/采集端计数，记录丢失率与迟到率。
- 告警表达式要有 for/keep_firing/缺数据策略，防止短暂空洞触发大量恢复/告警抖动。

**落地顺序**

1. 构造 30% 缺失窗口，比较 no data、0 与插值三种展示及告警。
2. 将采集端计数与入库样本做小时对账，定位丢点环节。
3. 写一个缺数据告警与恢复策略，验证不会抖动。

> 红线与边界：不要为了让 SLO 报表好看而补零或静默丢数据；数据质量本身就是可观测系统的一部分，缺失必须可解释。

**验收证据：** 能区分缺失/0/NaN，建立数据对账与告警抖动控制，并解释插值边界。 提交异常窗口、插值设置、采集/入库计数对账与告警时间线。

### 第 14 课 标签治理与高基数预算：从入口到查询等 2 个连续主题

#### 1. 标签治理与高基数预算：从入口到查询

高基数治理是持续流程：指标设计评审、exporter label 白名单、Prometheus/Victoria relabel 丢弃、写入拒绝、仪表盘查询限制与基数预算。单次清理后新增一个 tracing label 就能复发。

**先把机制拆开**

- 给每个 metric 建 label 预算：允许维度、最大基数、owner、保留周期；代码评审/CI 检查 exporter 标签和测试样本。
- 用 `count by (metric,label)`/系统指标识别增长最快的 series；聚合 `*_info` 类指标而不是每用户一条。
- 对不可预知值采用日志/样例/直方图或事件存储；查询层限制变量/正则/time range，防止扇出。
- 租户特殊需求通过隔离实例/专门 TSDB/采样，不在共享核心指标里塞无界标签；变更后跑回归与容量评估。

**落地顺序**

1. 选 3 个 metric 写标签预算并给 owner。
2. 从采集端注入一个随机 label，验证 relabel/校验能拒绝。
3. 压测治理前后 series/P95/内存，并建立每周基数报表。

> 红线与边界：不要在瓶颈出现后才靠删除历史数据补救；旧 series 已写进索引/存储，清理与重建窗口要提前设计。

**验收证据：** 能建立持续标签治理、预算与回归门禁，并用数据证明高基数下降。 提交标签清单/预算、拒绝样本、series/内存前后对比和负责人。

#### 2. 迁移、归档与跨环境容灾

从旧监控/时序库迁移要保留时间、标签、类型、精度和告警语义。常见路线是双写/抓取影子、历史回填、查询/告警并行验证，再切读；切换前不能停旧系统，否则掉点无法补。

**先把机制拆开**

- 先做字段/标签映射、单位/时区/类型转换和不可转换字段清单；历史回填要有断点、去重与校验。
- PromQL/SQL/API 查询差异要改写并对比，告警规则在影子环境触发同样样本，避免阈值/for 语义改变。
- 归档和跨区域复制要遵循合规/加密/密钥区域要求；恢复演练包括目标环境容量与权限。
- 切流计划含双写期、对账指标、切读门禁、回滚与旧系统保留期；迁移后监控自身也要有 watchdog。

**落地顺序**

1. 用 7 天历史样本做双写/回填到候选 TSDB，并逐小时对账 count/sum。
2. 把 3 条告警在旧/新同时评估，对比触发/恢复时间。
3. 演练切读与回滚，记录 RPO/RTO 和未迁移标签。

> 红线与边界：不要只对比几条曲线‘看起来一样’；采样点、标签集合、聚合函数与告警 for 都需要数值对账，时区和迟到尤其容易隐形偏差。

**验收证据：** 能给出迁移矩阵、对账/门禁、回滚和恢复演练，证明关键查询/告警一致。 提交映射表、回填断点、对账差异、影子告警与切流记录。

### 第 15 课 `【求职考证】` 毕业实战与面试：构建一套可观测时序平台

最后把采集、标签治理、存储/降采样、PromQL/告警、保留/备份、容量与迁移串起来。面试要能讲清一次真实或合成的事故：是采集缺失、标签爆炸、聚合口径、告警噪声还是磁盘/复制问题，以及你用什么证据定位。

**先把机制拆开**

- 项目资产包括指标字典、采集/relabel、schema/rollup、告警规则/runbook、保留策略、容量表与恢复演练。
- 评估包括正确性（对账/迟到/缺数据）、性能（查询 P95/P99）、成本（活跃序列/存储）与可靠性（RPO/RTO）。
- 面试回答用“模型—读写路径—失败模式—指标—取舍”，不要只说用过 Prometheus/Grafana。
- 诚实标注实验规模、合成数据、版本与未验证的生产条件，给出下一步压测/审计计划。

**落地顺序**

1. 用一组合成设备/服务指标搭完整平台，注入高基数、乱序和节点故障。
2. 写 5 分钟事故复盘：时间线、告警、定位、止血、修复和回归门禁。
3. 让同伴随机改标签/保留/窗口，说明结果与证据如何变化。

> 红线与边界：不要把可观测平台做成‘有图就行’；没有数据质量、RPO/RTO、成本和缺失策略，事故时图形会一起误导你。

**验收证据：** 能端到端交付指标、存储、告警、容量、安全与恢复的闭环，并清楚说明边界。 答辩材料包括架构图、查询/告警、故障演练、成本/容量和风险清单。

#### Lv1｜零基础最小版（Prometheus YAML）

**做什么**：写一组可直接加载的抓取与告警规则：API 5 分钟错误率超过预算、目标失联和 Prometheus 自身规则失败都会变成可电话升级的告警。具体版本与字段以 Prometheus 官方当前 LTS/文档为准。

```bash
mkdir -p observability-demo && cd observability-demo
promtool --version
cat > rules.yaml <<'YAML'
groups:
  - name: api-slo
    interval: 30s
    rules:
      # 记录规则先把原始计数聚合成 5 分钟错误率，避免查询时重复扫描高基数标签
      - record: api:request_error_ratio:5m
        expr: |
          sum(rate(http_requests_total{job="orders-api",status=~"5.."}[5m]))
          /
          clamp_min(sum(rate(http_requests_total{job="orders-api"}[5m])), 0.001)
      # 连续两分钟超过 2% 才告警，过滤偶发单点突增但保留持续故障信号
      - alert: OrdersApiErrorBudgetBurn
        expr: api:request_error_ratio:5m > 0.02
        for: 2m
        labels:
          severity: page
          team: commerce
        annotations:
          summary: "订单 API 5 分钟错误率超过 2%"
          runbook_url: "https://example.invalid/runbooks/orders-error-burn"
      # 无目标时 up 序列缺失，absent 能显式发现“静默消失”而不是误以为健康
      - alert: OrdersApiTargetDisappeared
        expr: absent(up{job="orders-api"} == 1)
        for: 1m
        labels:
          severity: page
        annotations:
          summary: "订单 API 抓取目标消失"
YAML
promtool check rules rules.yaml
```

预期输出：

```text
SUCCESS: 3 rules found
```

**故意改错看坑**：把分母写成固定的 `1`，低流量时一次 500 会被算成 100% 错误。原因是错误率是比例而不是错误次数；修法：用同一指标的总请求量作分母并加最小流量下限，或改用 SLO burn-rate 分窗计算。

#### Lv2｜进阶升级（正规大厂分层结构）

```text
metrics-platform/
├── scrape/
│   ├── prometheus.yml       # 服务发现、标签标准化
│   └── targets/             # 分环境采集目标
├── rules/
│   ├── recording/           # 预聚合，降低查询重复计算
│   └── alerting/            # SLO 燃烧率与路由
├── timescaledb/
│   ├── raw_metrics.sql      # 高基数原始点与压缩
│   ├── continuous-agg.sql   # 分钟级降采样
│   └── retention.sql        # 分层保留与归档
├── alertmanager/            # 分组、抑制、静默到期
└── dashboards/              # 黄金信号与数据新鲜度
```

| 分层 | 职责 | 失败边界 |
| --- | --- | --- |
| `scrape/` | 服务发现与标签标准化，控制高基数 | 标签缺失或基数失控须先修采集 |
| `rules/recording/` | 预聚合查询与 SLO 燃烧率告警 | 无持续窗口的规则不得直接 page |
| `timescaledb/` | 分区、压缩、连续聚合与分层保留 | 保留策略误删原始点须能从归档回滚 |

长期指标进入 TimescaleDB 时用连续聚合降低查询成本，并为新鲜度保留明确视图：

```sql
-- 原始表按时间分区，先约束维度再按服务、实例与时间建复合索引
CREATE TABLE metric_samples (
  observed_at TIMESTAMPTZ NOT NULL,
  service TEXT NOT NULL,
  instance TEXT NOT NULL,
  metric TEXT NOT NULL,
  value DOUBLE PRECISION NOT NULL
);
SELECT create_hypertable('metric_samples', by_range('observed_at'));
CREATE INDEX metric_lookup
  ON metric_samples (service, metric, observed_at DESC);

-- 连续聚合预先产出分钟均值与最大值，告警仍保留原始点可回溯
CREATE MATERIALIZED VIEW metric_1m
WITH (timescaledb.continuous) AS
SELECT time_bucket('1 minute', observed_at) AS bucket,
       service, metric, avg(value) AS avg_value, max(value) AS max_value
FROM metric_samples
GROUP BY bucket, service, metric;

SELECT service, metric, max(bucket), count(*)
FROM metric_1m
WHERE bucket > now() - INTERVAL '1 hour'
GROUP BY service, metric
ORDER BY service, metric;
```

预期输出显示每个 `service/metric` 的最新桶时间；若最新桶落后当前时间超过 2 个周期，应触发采集新鲜度告警。

#### Lv3｜准上线加固清单（Production Readiness Gate）

- [ ] **配置隔离**：远程写地址、数据库凭据和通知 Webhook 走环境变量/密钥管理，抓取与告警配置禁止提交 Token。
- [ ] **可观测**：监控覆盖延迟、流量、错误、饱和度和采集新鲜度；告警附 `runbook_url`、责任团队与 `trace_id` 查询入口，日志脱敏。
- [ ] **稳定性**：采集客户端有超时与限流；告警规则先记录再燃烧率分级；Alertmanager 配置分组、抑制与静默 TTL，避免风暴。
- [ ] **安全底线**：抓取端点与远程写启用认证/TLS；指标标签禁止放手机号、邮箱、订单原文等高基数敏感值。
- [ ] **容量与保留**：原始点、分钟聚合与长期归档分层保留；监控磁盘、WAL 与压缩任务，写入超预算时降采样而非静默丢点。
- [ ] **交付门禁**：CI 运行 `promtool check config/rules` 与 SQL 迁移校验；规则版本可回滚，静默和告警阈值变更有审计。

**可测验收**：① `promtool check rules` 返回成功，注入 3% 持续错误能在 2 分钟窗口触发告警；② 停止采集后 1 分钟内出现目标缺失与数据陈旧告警，恢复后自动解除。

简历量化表述：构建 Prometheus 记录/告警规则与 TimescaleDB 连续聚合，覆盖错误率、目标失联和采集新鲜度，将静默监控缺口压到 1 分钟内可见。

---

## 附录

### 附录 A Timescale/Influx/TDengine/VictoriaMetrics 对比

| 场景 | 优先候选 | 关键代价 |
| :--- | :--- | :--- |
| Kubernetes/云原生指标告警 | Prometheus + Alertmanager | 本地长期/高基数有限，需远程存储/HA |
| 业务 SQL + 时序关联 | TimescaleDB | PostgreSQL 容量、chunk/索引/连接与运维 |
| IoT 海量设备遥测 | TDengine | 设备模型、版本/生态与集群能力需验证 |
| 超大规模 Prometheus 兼容指标 | VictoriaMetrics | 集群组件、查询兼容、备份与团队能力 |
| 通用指标/日志/追踪统一平台 | 评估 InfluxDB/其他后端 | 版本差异、成本与锁定的查询生态 |

### 附录 B 14 道折叠自测

<details>
<summary>为什么 request_id 不能做 Prometheus label？</summary>
每个唯一值都会产生新 series，造成内存、索引与查询扇出爆炸；它应放日志/trace/样例事件或做聚合。
</details>

<details>
<summary>Counter、Gauge、Histogram 的 PromQL 用法有何不同？</summary>
Counter 用 rate/increase 且处理重置；Gauge 用 avg/min/max 等；Histogram 用桶/le 与 histogram_quantile，并配套 sum/count。
</details>

<details>
<summary>rate(counter[5m]) 的窗口怎么选？</summary>
至少覆盖多个 scrape 间隔，再按告警灵敏度与平滑需求选；窗口太短样本不足，太长会抹平短故。
</details>

<details>
<summary>TimescaleDB 的 chunk 太大/太小会怎样？</summary>
太大不利于裁剪、压缩和保留；太小增加规划/后台开销。要按数据量、查询范围和保留任务测。
</details>

<details>
<summary>连续聚合为什么不能只保存 avg？</summary>
跨时间/设备合并平均值需要 count/sum 加权，单独 avg 无法正确再聚合；应保存可合并状态。
</details>

<details>
<summary>Prometheus 拉了数据不代表告警可靠，还要看什么？</summary>
规则评估、Alertmanager 路由/抑制、目标 up、规则失败、无数据策略和通知可达性；要有 watchdog 与演练。
</details>

<details>
<summary>缺失样本能否填 0？</summary>
不能一概填 0。Gauge 缺失可能是采集故障/断网，Counter 缺样本 rate 未知；应显示 no data，并用对账和显式告警策略。
</details>

<details>
<summary>为何降采样分层要保存 min/max/count/sum？</summary>
不同分析需要极值、总量和加权均值；只保存一个平均/近似值会在后续层级永久丢失信息。
</details>

<details>
<summary>Prometheus 本地 TSDB 与远程存储如何保证不重复？</summary>
常靠抓取标识、时间窗去重与对账，远程写可能重试；要固定 scrape 标识/时间戳、监控延迟并验证重复。
</details>

<details>
<summary>VictoriaMetrics/Prometheus 的兼容意味着所有函数一样吗？</summary>
不意味着。PromQL/告警/扩展函数和支持范围有差异，迁移需逐条比对规则、查询与行为。
</details>

<details>
<summary>TDengine 超级表适合什么？</summary>
同类设备统一 schema、子表按设备隔离的 IoT 遥测；跨业务关联和生态能力要按目标版本评估。
</details>

<details>
<summary>高基数治理只能在后端删数据吗？</summary>
不是。入口 label 白名单/relabel、exporter 设计、写入拒绝、预算/CI、查询限制才是根治；删历史数据代价高。
</details>

<details>
<summary>备份成功怎么证明？</summary>
要隔离恢复并核对数据、schema/规则、标签、权限和查询/告警；副本不等于备份，RPO/RTO 要演练。
</details>

<details>
<summary>告警静默为什么也要审计？</summary>
永久/过宽静默会让真实事故被隐藏；需有到期、审批、owner 与变更记录，并监控静默覆盖的关键告警。
</details>

#### R3 定向补强 · timeseries-db-prometheus-timescale

##### 官方工具清单
- **Prometheus 官方文档与内置 Expression Browser**：核对抓取目标、标签基数、`rate` 窗口与缺席数据，先看原始序列。
- **Alertmanager 官方文档**：分组、抑制与静默只减少噪声，不替代阈值与恢复条件；通知路由用测试接收端。
- **TimescaleDB 官方工具与 PostgreSQL 执行计划**：检查 hypertable、压缩、连续聚合与保留策略，按版本确认可用能力。
- **OpenTelemetry Collector 官方指标文档**：采集属性不写用户名、设备序列号等高基数字段；同时看导出被拒与延迟。

##### 结构图解：时间序列的写、存、读
```text
┌────────────────────────────┐
│ 设备/服务 → 采集与时间戳   │
│             │              │
│             ▼              │
│ 有限标签 → 短期原始数据    │
│             │              │
│             ▼              │
│ 降采样/压缩 → 长期聚合     │
│             │              │
│             ▼              │
│ 查询与告警：窗口、缺席、恢复│
└────────────────────────────┘
```

##### 最小实践闭环：机房温度与延迟看板
采集两个传感器和一个接口延迟，故意制造离线、时钟偏差和重复上报。先定义事件时间与迟到窗口，再按一分钟聚合并保留原始七日、长期聚合。完成证据包括写入速率、样本计数、数据缺口与查询 SQL/表达式、降采样后口径差异、设备离线告警恢复和下钻能回到原始记录；计数用 `rate` 前先确认是计数器与重置规则，温度等仪表值不能用重置函数。

### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`TSDB`** | Time-Series Database | 时序数据库：专存监控和传感器这类带时间数据 |
| **`RTO`** | Recovery Time Objective | 灾备时要求多久内恢复服务 |
| **`RPO`** | Recovery Point Objective | 灾备时最多允许丢多久的数据 |
| **`P95`** | 95th Percentile Latency | 95% 的请求都比它快，比平均值更能暴露卡顿 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`P99`** | 99th Percentile Latency | 99% 的请求都比它快，专门抓最慢 1% 长尾延迟 |
| **`QPS`** | Queries Per Second | 每秒请求/查询数，衡量系统压力 |
| **`YAML`** | YAML Ain't Markup Language | 靠缩进表示层级的配置文件格式（Docker/K8s/CI 常用） |
| **`WAL`** | Write-Ahead Logging | 预写日志：改数据前先写顺序日志，防断电丢数据 |
| **`SLO`** | Service Level Objective | 团队内部的稳定性目标（比 SLA 留缓冲） |
| **`Kubernetes`** | Kubernetes (K8s) | 大规模容器集群调度、自愈与滚动升级平台 |
| **`HTTP`** | HyperText Transfer Protocol | 网页明文传输协议，浏览器和服务器沟通的基础规则 |
| **`gRPC`** | gRPC（高性能内部服务远程调用协议） Remote Procedure Call | 高性能服务间调用框架，微服务内部常用 |
| **`TLS`** | Transport Layer Security | 传输层安全加密协议，给网络连接上锁（SSL 的现代版） |
