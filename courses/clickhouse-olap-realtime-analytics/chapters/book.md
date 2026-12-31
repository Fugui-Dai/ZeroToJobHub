# ClickHouse 列式存储与实时 OLAP 实战：MergeTree、物化视图、副本分片与平台治理（30 课 + 2 附录）


> **官方文档基线**（核验 `2026-12`）：[ClickHouse Docs](https://clickhouse.com/docs) · [MergeTree](https://clickhouse.com/docs/engines/table-engines/mergetree-family/mergetree) · [Materialized View](https://clickhouse.com/docs/sql-reference/statements/create/view) · [System Tables](https://clickhouse.com/docs/operations/system-tables)

> **安全与容灾红线**：不要将 HTTP/Native/Keeper 端口裸露公网，不用默认无密码用户；批量写入必须可背压、可去重，Keeper/副本/备份分开演练。FINAL、TTL 与 mutation 都是异步语义，不能当作实时强一致事务承诺。

本课把 ClickHouse 从“会写 SELECT”推进到实时 OLAP 平台工程：列存、MergeTree、排序键/分区、写入 Parts、物化视图、Kafka/CDC、副本分片、安全、容量与恢复。所有参数和系统表名称以当前官方版本为准，示例阈值需结合真实负载重新测量。

<!-- WIDGET:ckh_clickhouse_engine_lab -->

---

## 阶段一：零基础——列式存储、版本与本地首个 MergeTree（第 1–6 课）

### 第 1 课 `【零基础必修】` 为什么 MySQL 扛不住亿级宽表统计：行存与列存

> 配图占位 `P-238`：OLTP 行式存储读取全行 vs OLAP 列式存储只扫目标列并高压缩对比图（目标文件 `assets/illustrations/clickhouse-olap-realtime-analytics/01-row-vs-column-storage.webp`）

OLTP 数据库擅长按主键读/写一条完整业务记录，行式存储把同一行的列放在一起；实时分析常常只读 80 列中的 5 列、扫描十亿行再做分组。列式存储把同一列连续存放，只读目标列并利用相似值获得高压缩，扫描的磁盘与内存显著减少。

**先把机制拆开**

- 行存适合事务点查和频繁更新，按行取整条记录；列存适合大批量追加、宽表扫描与聚合，不擅长高频单行改删。
- 向量化执行一次处理一批值，减少逐行函数调用分支，让 CPU 缓存和 SIMD 更有效；这不等于自动比任何数据库快。
- 高压缩依赖列内局部性与排序，随机 UUID、频繁无界字符串和过多分区会破坏压缩与索引。
- 分析查询常见的是“扫描多、返回少”，优化目标是少读列/块/分区，而不是增加更多单行索引。

**落地顺序**

1. 拿一张 80 列、10 亿行的点击表，分别估算读全行与只读 5 列的数据量。
2. 在 ClickHouse 建一张小宽表，用 `EXPLAIN indexes=1` 或系统查询日志观察列与 granule 裁剪。
3. 写清业务属于点查事务、实时分析还是二者都要，决定是否应保留 OLTP 主库并异步同步。

> 红线与边界：不要因为列存聚合快就把 ClickHouse 当订单主库；需要高频单行 UPDATE/DELETE、唯一约束与外键账本时，应使用 OLTP 数据库承载写入真相。

**验收证据：** 能用自己的话解释行/列布局与向量化，并说明 ClickHouse 的适用/不适用边界。 证据包含一次列裁剪估算和一份业务读写模式分类。


#### ClickHouse 列式 OLAP 架构全景

```text
数据批量写入 ──► MergeTree 存储引擎 (按列压缩 + 稀疏主键索引) ──► 后台 Part 合并 ──► 向量化 SIMD 并行扫描聚合
```



> **主流开发工具 / IDE**：推荐使用 **PyCharm** 或 **VS Code（Python / Jupyter 扩展）**，**勿用系统记事本编写代码**。

### 第 2 课 `【零基础必修】` ClickHouse 的由来、OLAP 边界与本地环境

ClickHouse 源于 Yandex 对海量网站分析与实时报表的需求，后来开源并发展出 MergeTree、分布式查询和丰富聚合生态。它擅长大规模 append-only 数据的低延迟统计，但并发事务、频繁小改、复杂多表事务并不在其强项。

**先把机制拆开**

- 本地学习优先用官方 Docker 镜像和 `clickhouse-client`，明确版本、数据目录、HTTP/Native 端口和用户权限。
- 默认用户与无密码端口不能直接暴露公网；即使练习也要只绑定回环地址，生产启用 TLS、RBAC（基于角色的权限控制） 与网络隔离。
- 用 `SELECT version()`、`system.databases` 与系统表了解实例，再通过 `CREATE TABLE`、`INSERT`、`SELECT` 建立最小闭环。
- 分析系统要围绕不可变事件与可重算聚合设计，业务修改应通过 CDC/批次或可追踪的更正事件进入，而不是幻想高频 UPDATE。

**落地顺序**

1. 启动只监听 `127.0.0.1` 的测试实例，版本与镜像摘要记录在实验笔记。
2. 创建一张 `analytics.events` 小表，批量插入 1000 行并执行按天分组。
3. 查询 `system.tables` 与 `system.parts`，解释当前表引擎、分区和 part 数量。

> 红线与边界：不要下载来源不明的 ClickHouse 二进制或默认开放 8123/9000 端口；生产命令示例必须先确认版本与官方配置。

**验收证据：** 能独立部署、查询版本和系统表，并明确“分析副本”与“交易主库”的职责。 提交脱敏版本输出、表结构和一次批量查询结果。

### 第 3 课 `【零基础必修】` MergeTree：不可变 Part、后台合并与稀疏主索引

> 配图占位 `P-239`：批量写入生成 Part→后台 Merge 合并与稀疏索引跳块扫描示意（目标文件 `assets/illustrations/clickhouse-olap-realtime-analytics/02-mergetree-parts-sparse-index.webp`）

MergeTree 的写入先形成一个或多个不可变 Part，后台再按排序键合并成更大 Part。查询时，稀疏主索引按固定 granule（常见 8192 行）记录最小/最大值与块偏移，用它跳过不可能包含目标值的数据块。

**先把机制拆开**

- Part 是不可变文件集合，包含列数据、标记、索引与校验等；删除或更新会生成新 Part 或 mutation，不是原地覆盖。
- Merge 合并相同分区内的小 Part，按 `ORDER BY` 排序并合并数据；合并频率、Part 数量和分区设计直接影响写入稳定性。
- 稀疏索引的粒度远大于 B+Tree 叶子，适合范围扫描和顺序聚合，不适合“任意主键精确查 1 行”的高并发点查。
- 查询要利用 `WHERE` 中的分区键与排序键前缀；对列套函数、类型不匹配或排序键选择差会扩大扫描。

**落地顺序**

1. 建表时明确 `ORDER BY (tenant_id, event_date, event_time)` 与 `PARTITION BY toYYYYMM(event_date)`。
2. 分批插入并按 `system.parts` 的 `active`、`rows`、`bytes_on_disk` 观察 Part 变化。
3. 用不同 `WHERE` 条件比较读取行数、读取字节与耗时，确认排序键前缀的效果。

> 红线与边界：不要把 `ORDER BY` 当成展示排序或随便加高基数字段；排序键决定压缩、主索引和 Merge，必须围绕最常见过滤与聚合路径设计。

**验收证据：** 能解释 Part→Merge→granule 的路径，并用系统表证明查询裁剪了多少。 证据包括建表语句、Part 列表、查询日志中的 read_rows/read_bytes。

### 第 4 课 `【零基础必修】` ClickHouse SQL 与数据类型：先减少错误和膨胀

ClickHouse 的类型选择直接影响磁盘、哈希、JOIN 和聚合速度。整数宽度按范围选，金额用 Decimal 或整数最小单位，低基数字符串用 `LowCardinality`，可空字段尽量避免滥用 `Nullable`。

**先把机制拆开**

- `Nullable(T)` 会引入额外空值标记与函数处理成本，不能表达“暂时没有”时再使用；能用明确枚举或空字符串约定则先评估语义。
- `LowCardinality(String)` 为字典编码，适合城市、状态、设备型号等高重复值；每个值都不同的 ID 用它反而增加开销。
- 日期/时间使用 `Date`、`DateTime` 或 `DateTime64` 并明确时区，避免把毫秒时间戳存为字符串后反复解析。
- Decimal 运算有精度上下文与性能成本，大量统计可先整数化；不要用 Float 做财务对账。

**落地顺序**

1. 为点击事件设计 `event_id String`、`tenant_id UInt32`、`status LowCardinality(String)`、`amount Decimal(18,2)`、`event_time DateTime64(3)`。
2. 插入正常、空值、超长字符串与错误类型样本，观察类型错误与存储。
3. 比较 `LowCardinality` 与普通 String 在小样本上的 `system.parts` 列大小。

> 红线与边界：类型一旦进入海量表，改列会触发重写或复杂迁移；先与上游 Schema 契约对齐，UTC 与本地日期口径尤其要写清。

**验收证据：** 能为每个字段写出类型、范围、时区和可空理由，并证明低基数字段确实重复。 验收包含字段类型表、坏样本拒绝或清洗结果和列大小对比。

### 第 5 课 `【零基础必修】` 批量 INSERT、块与 Part 物理结构

ClickHouse 的写入单位是块（block），每次 INSERT 会产生一个或多个 Part。单条高频插入会把磁盘和 Merge 调度打碎成海量小文件，最终触发 Too many parts；正确做法是上游先缓冲，再以千到数万行的批次写入。

**先把机制拆开**

- 批量大小要以行数、字节数、分区数量和写入速率共同确定，不是固定“越大越好”；过大批次会拉高内存和复制延迟。
- 客户端重试必须带业务幂等键或在查询侧去重，因为网络超时无法区分“服务端没写”和“已写但响应丢失”。
- INSERT SELECT 与流式写入都要监控提交吞吐、part 创建速率、merge 队列与失败重试，不只监控 HTTP 200。
- 高并发写入同一表时，先做服务端汇聚或使用受支持的异步插入/缓冲机制，并核对当前版本参数；不要每条事件开一个连接。

**落地顺序**

1. 用 1000、10000、50000 行三个批次导入同一数据集，记录 Part 数、磁盘与完成时间。
2. 模拟每 100 行提交一次，观察 `system.parts` 增长与 `system.merges`。
3. 给写入器加缓冲、最大等待时间、批次行数上限与指数退避，并保存失败批次。

> 红线与边界：不要盲目调高 `parts_to_delay_insert`/`parts_to_throw_insert` 来“消除报错”；这只是延后爆炸，应先修批次、分区与磁盘吞吐。

**验收证据：** 能用系统表解释 Part 为何增多，并选择有界批次与重试策略。 提交不同批次对比、parts_to_delay 阈值与一次故意重复写的处理结果。

### 第 6 课 `【零基础必修】` 分析 SQL 入门：过滤、分组、窗口与 LIMIT BY

ClickHouse 的 SELECT 看起来像标准 SQL，但分析语义更丰富：`GROUP BY` 大聚合、窗口函数做趋势和排行、`LIMIT BY` 取每组前 N 条、`WITH TOTALS` 给分组汇总。先学会从原始事件算出稳定口径，再谈性能。

**先把机制拆开**

- `WHERE` 在聚合前过滤，`HAVING` 在分组后筛选；能提前的时间/租户条件放 WHERE，避免扫描和聚合不必要行。
- 窗口函数 `row_number()`、`sum() OVER (...)` 可以为每个租户/日期排名和累计，但要明确 `PARTITION BY`、`ORDER BY` 与空值语义。
- `LIMIT BY` 可在每组取前几条，适合“每渠道最新 10 条”，但大规模窗口/排序仍需要投影或预聚合支撑。
- 分析结果要固定时区、金额单位和去重口径；样本排序看起来正确不等于窗口边界、重复事件与迟到数据处理正确。

**落地顺序**

1. 用事件表计算每个租户每天的 PV、UV 与首个/最后事件时间。
2. 用窗口函数写“每个渠道按金额前 3”，构造并列金额与并列时间测试稳定排序。
3. 对比 WHERE 提前过滤与 HAVING 后过滤的扫描量，并把结果与手工抽样核对。

> 红线与边界：窗口函数不是免费排序；无界窗口会把大量数据拉入内存，必须限制分区/时间窗口并查看 ProfileEvents，不要因为语法方便就在十亿行上跑全局排名。

**验收证据：** 能写出正确分组与分组内排序 SQL，并解释去重、时区和并列排序口径。 提交查询、样本输入、预期结果与 query_log 中的扫描/内存指标。

---

## 阶段二：入门——排序键、分区、稀疏索引与写入安全（第 7–12 课）

### 第 7 课 `【核心必学】` ORDER BY 排序键设计铁律与低基数字段

排序键同时决定主索引顺序、Part 内压缩和 Merge 行为。常见过滤是租户+日期+时间，低基数字段放前可形成稳定局部性，高基数时间/ID 放在后用于细化；并非所有低基数都应该放最前，选择性极低的状态可能不该占用第一列。

**先把机制拆开**

- 最左前缀原则让查询必须从排序键第一列开始裁剪；只按后面的时间列查，可能扫掉所有租户。
- 基数与选择性要一起看：城市可能低基数但业务强依赖，用户 ID 高基数却能从租户内定位，关键是查询模板。
- `ORDER BY` 与 `PRIMARY KEY` 可以不同，但主键必须是排序键前缀；随意声明一个不匹配主键只会制造误解。
- 排序键过宽增加索引与内存，过窄无法定位；用查询日志里的 read_rows/read_bytes 迭代，不是一次性设计。

**落地顺序**

1. 收集前 10 个真实查询模板，标出分区、等值、范围、排序与聚合列。
2. 为 tenant→date→event_time→user_id 设计排序键，并用缺少 tenant 的查询验证失效边界。
3. 比较两种排序键的列压缩、扫描行数与 Merge 时间，记录取舍。

> 红线与边界：不要将 `ORDER BY` 写成 `ORDER BY tuple()` 解决所有问题；没有排序键意味着稀疏索引能力几乎放弃，海量表会退化为整段扫描。

**验收证据：** 能基于查询模板给出排序键，并证明至少两类高频查询得到裁剪。 提交候选顺序矩阵、EXPLAIN/查询日志对比与未命中查询的替代方案。

### 第 8 课 `【核心必学】` PARTITION BY 粒度控制与分区爆炸

分区是 Part 合并和查询裁剪的粗粒度边界，不是越细越好。把每天甚至每小时再按租户或状态分区，会生成大量小目录与后台任务；月份分区常适合日志，小租户可采用十亿行级别评估，最终看数据量和生命周期。

**先把机制拆开**

- 分区键应使用低基数、稳定的时间表达式，例如 `toYYYYMM(event_date)`；不要对随机 ID 或高频变化字段分区。
- 分区裁剪能跳过整块数据，但也限制后台合并只发生在同分区；分区太多会使 merge 线程调度的文件远超收益。
- TTL 与冷热存储常依赖分区/Part 粒度，过粗会让过期删除等待很久，过细又放大元数据，要与保留策略一起测。
- 查询条件必须能推导分区表达式；`toDate(event_time) >= ...` 与字符串日期比较是否裁剪，要检查 EXPLAIN。

**落地顺序**

1. 分别用按月、按天、按租户三种分区设计估算一年活跃 Part 数与目录数。
2. 用相同查询比较分区裁剪前后 `read_rows`，证明分区不是单纯为了目录整齐。
3. 设计 90 天 TTL/归档时，确认整分区淘汰不会留下大量零碎小文件。

> 红线与边界：不要按 `user_id`、`request_id` 或小时级时间无限分区；高基数分区会制造元数据风暴和查询规划开销。

**验收证据：** 能用数据规模与生命周期解释分区粒度，并列出被裁剪/未裁剪的查询。 证据包括分区表达式、年度 Part 估算、EXPLAIN 与 TTL 清理样本。

### 第 9 课 `【核心必学】` 主键、稀疏索引与 granule：到底跳过了什么

ClickHouse 的主键索引是稀疏索引：每个 granule 只保留边界信息，查询先定位候选 granule，再在标记文件中找具体行。它适合跳过大块不匹配数据，却不能像关系库唯一索引那样保证点查唯一性。

**先把机制拆开**

- `index_granularity` 控制稀疏标记间隔，常见 8192 行；更小会增大索引和内存，更大可能多读数据。
- 主索引能否跳过块取决于 Sort key、统计信息、分区裁剪、跳数索引与谓词；`EXPLAIN indexes=1` 能看到每层过滤。
- 对已有表的排序键改动通常需要重写/新表迁移，不能靠增加一个二级索引瞬间解决所有查询。
- 返回很少却读很多时，先查排序键前缀与分区；点查型业务要重新考虑 ClickHouse 是否合适。

**落地顺序**

1. 建一张按 `(tenant_id, event_date, event_time)` 排序的表，执行只带 event_time 的查询。
2. 查看 `EXPLAIN indexes=1` 中 primary key/skip index 的 granule 数量与过滤比例。
3. 把 event_time 加入正确前缀后复测，并记录 read_rows 变化。

> 红线与边界：不要只看 `EXPLAIN` 的估算行数；最终以查询日志 profile events 的 read_rows、read_bytes 和实际结果为准。

**验收证据：** 能解释稀疏索引的粒度与局限，并用一次前后对比证明前缀命中。 提交执行计划、查询日志与实际耗时，保留一个无法裁剪的对照。

### 第 10 课 `【核心必学】` Too many parts：批量写入故障与背压设计

Too many parts 的根因是 Active Part 数量超过阈值且后台 Merge 追不上写入。常见来源是单行/小批插入、分区过细、Merge 线程不足、磁盘慢或 schema 变更堆积；调阈值只是争取处理时间，不是根治。

**先把机制拆开**

- 监控 `system.parts` 的活跃 Part、`system.merges` 队列、`system.metrics`、写入延迟与失败率，按表/分区定位。
- 写入端要有内存队列和最大批次等待，服务端要限流与拒绝，不能无限堆积后再把故障转移到磁盘。
- 分区键、批次大小、`parts_to_delay_insert`、`parts_to_throw_insert`、`max_parts_in_total` 等参数需按官方版本与表规模评估。
- 出现延迟插入时要区分主动背压与合并落后；如果是小批写入造成，修上游批处理比调大阈值有效。

**落地顺序**

1. 用单行循环写入制造一个小型 Part 风暴，观察延迟阈值和 Merge 列表。
2. 改成每 1 万行提交并降低分区粒度，记录 Active Part 峰值与恢复时间。
3. 在写入服务加队列容量、最大等待、拒绝码、死信与重试退避，写清故障处理顺序。

> 红线与边界：不要把 `parts_to_throw_insert` 调到极大来假装修好；超过正常状态后仍写入会把磁盘/内存与后续恢复拖进不可控区。

**验收证据：** 能定位 Part 风暴来源，并说明写入限流、批次和 Merge 恢复之间的关系。 证据包含 system.parts 时序、失败日志、调整前后批次与拒绝率。

### 第 11 课 `【核心必学】` 多磁盘、存储策略与冷热数据搬迁

高吞吐分析表的数据量通常超过单盘。ClickHouse 支持多磁盘与 storage policy，把热数据放 NVMe、冷数据移到大容量盘或对象存储。搬迁是后台异步任务，查询仍需理解卷顺序与容量余量。

**先把机制拆开**

- 先定义磁盘、卷、策略与表引擎参数 `storage_policy`，再根据数据年龄、表类型或 TTL 规则移动，而不是手工拷贝 Part。
- 卷容量与预留空间不足会阻塞写入与合并；监控每个磁盘 free space、parts 与移动失败，避免“冷热分层”变成磁盘满。
- 对象存储归档降低磁盘成本，但延迟、请求费用、网络和 local cache 会影响查询；需要按访问频率分层。
- 存储策略变更可能需要迁移表或调整 TTL move，先在副本/隔离环境验证路径与权限。

**落地顺序**

1. 画一张热盘/温盘/对象存储卷图，标出容量、吞吐、故障域与保留天数。
2. 建测试表配置 storage policy，插入数据后按 TTL move 验证 Part 位置变化。
3. 人为制造冷层低配额，确认告警与写入保护先于数据损坏出现。

> 红线与边界：不要直接移动磁盘目录里的 Part 文件；元数据、校验和与引用会不一致。所有分层操作都通过受支持的策略/TTL 和监控完成。

**验收证据：** 能说明卷、策略、TTL move 与查询延迟的取舍，并验证一次数据搬迁。 证据包含磁盘配置、Part 路径变化、容量安全余量和冷查延迟。

### 第 12 课 `【核心必学】` 压缩编码：LZ4、Zstd 与 delta/double-delta

列式存储让同类型相邻值高度相似，压缩效果取决于排序与编码。LZ4 速度快常用默认；Zstd 压缩比更高但耗 CPU；整数/时间序列可用 Delta、DoubleDelta，浮点指标常用 Gorilla 等受版本支持的 codec。

**先把机制拆开**

- 按列选择 codec，时间戳与单调 ID 适合 delta，次数/计数可由类型+排序获得主要收益，不是所有列都上最重压缩。
- 高压缩让磁盘和内存读取更省，但解压耗 CPU、写入时也耗 CPU；基准要同时看扫描吞吐、P99 延迟与成本。
- 列类型和排序改变会改变压缩率，先稳定数据模型再调 codec；String 长尾与 UUID 往往决定表体积。
- 压缩后的磁盘指标不直接等于扫描字节，查询缓存与解压后内存另算，需要系统表/查询日志验证。

**落地顺序**

1. 为 `event_time`、`user_id`、`status`、`amount` 四列提出初始 codec 方案与假设。
2. 在测试表比较 LZ4 与 Zstd 的磁盘、导入耗时与典型聚合耗时。
3. 选择一个高熵列做对照，证明不是压缩等级越高整体越快。

> 红线与边界：不要在唯一的高并发写入链路盲目全表 Zstd level 最高；CPU 会成为瓶颈，且 ClickHouse 的列文件不会因复制一份 JSON 而自动变好。

**验收证据：** 能按列解释编码选择并给出磁盘—CPU—延迟三角的测量。 提交列级 codec、数据分布、磁盘复用前后大小与查询耗时对比。

---

## 阶段三：进阶——MergeTree 家族、物化视图、Kafka、TTL 与字典（第 13–18 课）

### 第 13 课 `【核心必学】` ReplacingMergeTree：异步去重、版本与 FINAL 的代价

ReplacingMergeTree 按排序键在后台合并时保留最新版本，可通过版本列与删除标记表达更新/删除。它不保证同键旧版本在合并前立刻消失，所以 `FINAL` 或查询时 `argMax` 才决定你看到什么口径。

**先把机制拆开**

- 排序键就是去重键，版本列必须能稳定比较；时间戳相同时要有确定性排序或业务唯一事件序列。
- `FINAL` 会在查询时合并/过滤重复，结果直观但增加 CPU、内存和扫描；高频大表不应默认给所有报表加 FINAL。
- 更常见的工程做法是写查询聚合口径，例如按 key `argMax(value, version)`，或用物化视图/下游批次生成已合并快照。
- 删除标记只在对应引擎与合并策略中生效，不能当强一致实时删除；合规擦除仍需额外流程。

**落地顺序**

1. 建一张带 `version UInt64, is_deleted UInt8` 的 ReplacingMergeTree，插入同键 v1/v2。
2. 分别在 Merge 前、强制/等待合并后与 FINAL 查询，比较行数和结果。
3. 用 `argMax` 实现相同业务口径，记录扫描字节与 FINAL 的差异。

> 红线与边界：把 ReplacingMergeTree 当成带唯一约束的事务表会导致报表时序错乱；必须写明“最终一致”的可见延迟和幂等重放规则。

**验收证据：** 能区分存储去重与查询语义，并给出可监控的延迟/正确性口径。 提交版本样本、FINAL/argMax 对比和一次合并前后查询结果。

### 第 14 课 `【核心必学】` SummingMergeTree 与 AggregatingMergeTree：什么时候用状态

SummingMergeTree 适合可按排序键直接相加的数值；AggregatingMergeTree 保存 `-State` 聚合状态，再以 `-Merge` 合并，适合平均值、去重计数、分位数等不能简单求和的结果。

**先把机制拆开**

- SummingMergeTree 只保证后台合并时求和，未合并行仍可能多行；查询要 `sum` 或在批次后读取。非加性指标误用会得到错误结果。
- AggregatingMergeTree 需要与物化视图配合，原始表保存事件、目标表保存 `sumState/countState/uniqState`；粒度键必须包含报表所需维度。
- 聚合状态会占空间、版本演进和合并行为更复杂，不能在明细表存一堆 state 让临时查询重复 merge。
- 物化视图只处理插入后的新数据，回填历史要显式 `INSERT SELECT` 或重建，注意重复写和版本控制。

**落地顺序**

1. 分别建 Summing 与 Aggregating 聚合目标表，对比 `sum` 与 `sumState` 的查询。
2. 向源表插入两批相同维度事件，查询 Merge 前后结果是否一致。
3. 用 `countState`/`uniqState` 计算总数与去重数，说明不能直接用普通 sum 替代。

> 红线与边界：聚合列的 Nullable、状态类型和维度变更会污染历史；初始上线前固定版本，并通过窗口重算而不是随手改列。

**验收证据：** 能选择 Summing 或 Aggregating，解释 -State/-Merge，并验证合并不改变最终口径。 证据包括源表、物化视图、目标表、查询结果与重复批次测试。

### 第 15 课 `【核心必学】` 增量物化视图与实时预聚合

ClickHouse 物化视图在源表收到新块时触发查询，把结果写进目标表；它不是保存视图定义、每次 SELECT 重算的普通关系库视图。正确使用时能把十亿事件压成分钟级聚合，错误使用时会把错误口径永久写进表。

**先把机制拆开**

- 物化视图的 trigger 绑定插入块，查询应尽量轻量、按目标粒度聚合，并避免不确定函数与非幂等副作用。
- 源表目标表要明确排序键、聚合状态和 TTL；源表删除/迟到数据不会自动回滚目标结果，需要重算流程。
- 历史回填与实时增量要区分版本：先建空目标、回填到某时间点，再开启增量，记录 watermark，避免重复。
- 监控物化视图写入失败、目标 Part、延迟与行数，视图不是透明魔法，失败通常要修复源/目标并补偿。

**落地顺序**

1. 建立按小时/租户的 `AggregatingMergeTree` 目标，用物化视图接源表新插入。
2. 回填 24 小时历史并记录 Watermark，再插入新事件验证不重不漏。
3. 故意让目标写入失败或源迟到，记录重建目标与对账步骤。

> 红线与边界：不要直接修改已上线物化视图的 SELECT 后期待历史数据自动变对；历史仍由旧逻辑生成，需要新目标/版本或重算。

**验收证据：** 能描述插入触发、目标状态、回填 watermark 与对账，并证明实时结果与源查询一致。 验收包含 DDL、watermark、查询对账和小批量延迟指标。

### 第 16 课 `【核心必学】` Kafka 引擎与 CDC 入湖：至少一次、去重与 Schema

ClickHouse 的 Kafka table engine 或 Kafka Connect 管道可以持续消费消息，把 CDC/日志落到 MergeTree。端到端通常至少一次，ClickHouse 不是事务型消息队列；业务幂等键、事件版本和重放窗口决定最终正确性。

**先把机制拆开**

- Kafka 引擎本身是消费者入口，通常配合物化视图把消息写入明细表；配置 group、topic、format、error handling 与 consumer 状态。
- 每批消息变成一个或多个 Part，突发流量要背压、批量消费和监控消费延迟；consumer 重启会重放，目标侧用 Replacing/查询去重。
- CDC 的 update/delete 要转换成事件版本或墓碑，排序键包含业务主键；Schema 变更要严格发布并与目标类型契约同步。
- offset 提交与目标写入不在同一事务，崩溃可能导致重复或重新拉取；全量快照+增量 binlog/WAL 要有切换水位和对账。

**落地顺序**

1. 在本地用单分区 Kafka 生成带 `event_id/version` 的消息，消费到 ClickHouse。
2. 停止消费者、制造同一批重放，验证 Replacing/argMax 或查询去重口径。
3. 新增一个可选字段并发布兼容 Schema，确认旧数据/旧消息不会使报表中断。

> 红线与边界：不要因为 Kafka 有 offset 就声称 Exactly-Once；跨越 Kafka→ClickHouse 的 offset 与数据文件没有原子提交，必须接受重复并证明幂等。

**验收证据：** 能画出 Kafka/物化视图/明细表的路径，定义重放与 Schema 演进策略。 提交消费 lag、重复样本、offset 重置与数据对账。

### 第 17 课 `【核心必学】` TTL 冷热分层、删除与对象存储归档

> 配图占位 `P-240`：Kafka 实时写入→热盘 SSD 预聚合→冷盘对象存储 TTL 分层归档图（目标文件 `assets/illustrations/clickhouse-olap-realtime-analytics/03-clickhouse-mv-cold-hot.webp`）

ClickHouse TTL 可以在后台按时间删除、移动到另一卷或聚合到低频表。它适合日志与事件生命周期管理，但执行是异步的，查询仍需过滤时间窗口，合规删除要追踪任务完成而不是假定毫秒生效。

**先把机制拆开**

- TTL 表达式应使用稳定时间列和分区/排序兼容条件，并明确 `ttl_only_drop_parts` 等选项对整 Part 删除的影响。
- 冷热分层用 storage policy 与 TTL move，S3/对象存储提升容量弹性但增加网络和小请求成本；查询缓存与分区裁剪要配合。
- 高频 delete/update mutation 会生成大量后台工作，实时更正优先事件追加+查询语义，批量清理走分区 drop/TTL。
- 监控 TTL merges/mutations、删除延迟、归档对象与恢复路径；删除请求应有租户、范围与审计回执。

**落地顺序**

1. 为事件表设计 7 天热、30 天温、180 天对象存储归档、365 天删除的策略。
2. 用测试时间字段验证 TTL move/delete 的延迟与查询可见性。
3. 停止归档服务模拟失败，确认旧数据仍在正确卷、告警与重试不会重复删除。

> 红线与边界：不要把 TTL 当实时业务状态迁移器；下游报表可能在后台清理前仍读到旧 Part，口径和审计必须显式说明可见延迟。

**验收证据：** 能写出 TTL/卷/保留策略并用时间样本验证移动/删除，说明失败重试。 提交 system.tables 配置、Part 所在卷、删除延迟和对象归档校验。

### 第 18 课 `【核心必学】` Dictionary 与 JOIN：维度关联什么时候更划算

ClickHouse 大表之间的普通 JOIN 会构建内存哈希表，右表过大或倾斜会导致内存压力。Dictionary 把维度表加载成内存/外部存储可查结构，适合城市、渠道、商品等频繁关联的小到中等维度，但不是所有 JOIN 的替代品。

**先把机制拆开**

- 先确认关联方向与过滤比例：事实表大、维度表小且重复查时，Join 引擎或 Dictionary 可能更高效；两个大事实表关联应重新设计预聚合。
- Dictionary 需要明确 source、layout、lifetime、key 与更新方式，字典更新是缓存刷新语义，不能当强一致事务。
- JOIN 的右表过滤和排序键也影响内存，`join_algorithm` 与大小限制随版本变化，应以观测内存/查询日志为准。
- 维度缺失、重复键和 NULL 要定义默认值/拒绝策略，JOIN 放大与字典查不到都要可观测。

**落地顺序**

1. 比较 `JOIN` 与 Dictionary 查询同一张 100 万维表的扫描时间、峰值内存和返回结果。
2. 给 Dictionary 配 source refresh/lifetime，修改维度值后观察刷新窗口。
3. 注入重复维度键和缺失键，确认主查询不应出现重复或意外默认值。

> 红线与边界：不要为了解决一个 JOIN 把所有维度塞进 Dictionary；字典刷新、内存和版本兼容会变成新的状态管理成本。

**验收证据：** 能根据事实/维度规模、过滤和内存预算选择 Join 或 Dictionary，并验证一致性。 证据包含执行计划、内存指标、字典刷新与缺失键样本。

---

## 阶段四：深入——副本、分片、一致性、集群运维与性能剖析（第 19–24 课）

### 第 19 课 `【核心必学】` 副本：ReplicatedMergeTree、Keeper 与故障切换

ClickHouse 副本通过 ReplicatedMergeTree 复制数据，协调元数据、复制队列与 Part 状态通常依赖 ClickHouse Keeper（或有历史兼容的 ZooKeeper 部署）。副本提供读扩展与节点故障容忍，不是自动解决所有写入冲突。

**先把机制拆开**

- 每个副本有自己的 MergeTree 文件，复制队列拉取并校验 Part；`system.replicas` 的 queue、absolute_delay、readonly 是首要指标。
- 写入可发到任一副本或 Distributed 表，表引擎/insert_quorum 决定确认语义；复制延迟会造成同查询不同节点结果不同。
- Keeper 本身要奇数节点、独立故障域、备份与限流；Keeper 失联可能使副本只读，不能把监控只看 ClickHouse CPU。
- 滚动维护要确认队列追平、分区健康、DDL 一致后再动下一节点，升级前核对版本和复制协议兼容。

**落地顺序**

1. 用 3 节点 Keeper + 2 副本搭教学表，查看 `system.replicas` 和 `system.clusters`。
2. 停掉一个副本，验证读与写入确认规则，记录 queue/delay 恢复。
3. 模拟 Keeper 不可用，观察写入只读/错误与恢复后的队列处理。

> 红线与边界：副本不等于备份：错误 DROP、逻辑删除和坏数据会被复制到所有副本，必须有独立备份和时间点恢复。

**验收证据：** 能解释 Part 复制与 Keeper 协调，使用复制指标验证故障与恢复。 提交副本队列、延迟、读写行为和一次独立恢复/副本重建证据。

### 第 20 课 `【核心必学】` 分片与 Distributed 表：路由、扇出与聚合

Distributed 表是逻辑表，不存数据，负责把查询扇出到各 shard 并在 initiator 聚合。分片提升存储与查询并行度，但无分片键的过滤会扫更多节点，跨 shard JOIN/排序/分页也更重。

**先把机制拆开**

- 集群配置定义 shard、replica、weight 与宏；本地 MergeTree 表存真实数据，Distributed 表通过 `cluster` 函数路由。
- 写入到 Distributed 表时按分片键路由，写本地表时由应用路由；两种模式都要考虑重试与同键落同一 shard。
- 查询 fan-out、返回行数、shard 数与网络成本随集群扩大，低延迟点查可能不适合 Distributed；报表聚合通常适合。
- 副本与 shard 是两层容错/扩展：shard 分数据，replica 复制数据；不要让集群拓扑和表引擎定义不一致。

**落地顺序**

1. 画出 2 shard × 2 replica 的拓扑，写入带不同 tenant 的事件。
2. 对比带与不带分片键的查询，查看各节点 read_rows 与 initiator 汇聚时间。
3. 停止一个 replica，确认所属 shard 仍有可用副本，并观察 system.clusters 状态。

> 红线与边界：Distributed 表不是全局唯一索引或跨 shard 事务；需要全局排序/去重时设计路由键、物化视图或在查询层做明确合并。

**验收证据：** 能解释本地表/Distributed 表差异、分片扇出与副本故障，并用实测验证。 验收包含集群拓扑、查询路由日志、shard 节点统计和故障演练。

### 第 21 课 `【核心必学】` 写入一致性、insert_quorum 与重试去重

高可用写入不是“副本越多越好”。`insert_quorum` 等参数控制写入等待多少副本确认，能降低节点故障丢写风险，却增加延迟与可用性约束；异步复制允许更快确认，但故障窗口需要业务容忍。

**先把机制拆开**

- 在 ReplicatedMergeTree 上配置 quorum、quorum_timeout 与 insert_quorum_parallel 等前，先理解版本语义与失败写状态。
- 重试写可能生成重复数据，尤其当原写已在部分副本成功但客户端超时；用 Replacing/argMax 或业务唯一键在查询层处理。
- 写入路径要区分“服务端拒绝”“确认超时”“客户端连接中断”，错误分类决定是否可重试及如何清理。
- 多副本延迟和 Keeper 健康是 quorum 的根条件；不要用强 quorum 掩盖磁盘慢或网络拥塞。

**落地顺序**

1. 让 2 个副本写 quorum=2，停掉一个副本，观察写入错误与恢复。
2. 故意在网络超时后重试同一 batch，统计重复行与 Replacing 后查询结果。
3. 把 quorum 降为 1 对比延迟与故障窗口，写出业务可接受边界。

> 红线与边界：不能把客户端收到超时当作写入失败直接删除/补偿，因为服务端可能已经提交；重放必须幂等，且要查询副本状态。

**验收证据：** 能根据业务选择 quorum 与去重语义，证明至少一次写不会造成不可解释重复。 证据包括写错误分类、副本确认、重试结果和最终查询对账。

### 第 22 课 `【核心必学】` 集群部署、Keeper 运维与容量水位

ClickHouse 集群的稳定性来自 ClickHouse 节点、Keeper、网络、磁盘和写入端共同健康。容量规划要同时看原始数据、副本倍数、Merge 临时空间、TTL 冷层、查询缓存与恢复余量，而不是只看 data 目录当前大小。

**先把机制拆开**

- 每节点磁盘保持可操作余量，Merge 与 mutation 会临时放大空间；磁盘满会导致只读、复制失败和查询错误。
- Keeper 使用独立小集群与低延迟网络，监控事务、磁盘、snapshot、连接和 leadership；不要把 Keeper 和重分析节点混到同一故障域。
- 监控 ClickHouse 的 query latency、memory tracker、background pool、replica queue、merge backlog、系统日志表与备份成功率。
- 节点维护要先 drain 写入与查询、检查队列、确认副本/分片余量，再逐台执行并保留回滚版本。

**落地顺序**

1. 画容量表：活跃原始数据×副本数×1.5 Merge 余量+临时查询/备份空间。
2. 对 3 节点集群做一次滚动升级演练，逐台查看 system.replicas 与 system.clusters。
3. 设置 Keeper 与 ClickHouse 各自磁盘 80%/90% 告警，并记录恢复动作。

> 红线与边界：不要只看 ClickHouse 节点正常就把 Keeper 放到低配共享盘；元数据/quorum 抖动会让整个集群表现为随机只读和写入超时。

**验收证据：** 能列出一套可操作的容量与健康仪表盘，并说明滚动维护的准入条件。 提交容量预算、滚动升级记录、Keeper 指标与磁盘水位演练。

### 第 23 课 `【核心必学】` EXPLAIN、query_log 与 ProfileEvents 性能剖析

ClickHouse 性能要按“读了多少、算了多少、用了多少内存、卡在哪个阶段”分析。`EXPLAIN indexes=1` 看规划，`system.query_log`/`system.processors_profile_log`/ProfileEvents 看实际扫描、耗时、内存和等待。

**先把机制拆开**

- 先看 read_rows/read_bytes 与返回行数，判断是扫描放大、排序/聚合内存、JOIN 构建还是网络返回问题。
- 窗口函数与排序在大结果上可能触发外部排序/临时内存；按时间范围、分区裁剪和预聚合减少输入。
- `max_memory_usage`、`max_threads`、`max_execution_time` 等限制是保护与资源配额，调大前先找扫描/倾斜根因。
- 用相同查询模板、冷/热缓存、并发数与数据分布复测；单次毫秒数可能只是缓存命中。

**落地顺序**

1. 开启受控采样或读取 query_log，导出最慢 20 条及 read_rows/read_bytes/memory_usage。
2. 定位一条排序/聚合内存高的查询，先改过滤/排序键/物化视图，再考虑并发或内存阈值。
3. 比较优化前后的 processors profile，写明哪个阶段减少最多。

> 红线与边界：不要在生产长期无上限保留所有 query_log 或开启最贵 profile 事件；日志本身也占空间和 CPU，应设置采样、TTL 与脱敏。

**验收证据：** 能用系统表解释一条慢查为何慢，并给出减少扫描/内存的可验证改动。 证据包含查询 ID、ProfileEvents、优化前后资源与结果一致性。

### 第 24 课 `【核心必学】` Projections、数据跳过索引与查询反模式

Projection 让同一底层数据按另一种排序/聚合更易查询；minmax、set、bloom_filter 等跳过索引帮助判断 granule 是否可能命中。它们减少扫描但不是魔法二级索引，会增加存储、写入与维护成本。

**先把机制拆开**

- Projection 更适合固定的高频查询，先通过 `ALTER TABLE ... ADD PROJECTION` 与物化/查询验证，确认优化器会选中。
- 跳过索引对高选择、范围/等值谓词有效，低选择、函数包裹、类型不匹配或随机分布可能几乎没有过滤收益。
- `SELECT *`、把 ORDER BY 写在查询末尾、字符串日期比较、跨 shard 高基数排序、超大数组 `ARRAY JOIN` 都是常见扫描/内存放大源。
- 查询日志按模板聚合，不要逐条微调 SQL；优先改变存储布局和预聚合，让一类查询一起变快。

**落地顺序**

1. 为按渠道/日期查询增加一个 projection 或跳过索引，用 EXPLAIN 与新查询日志对比。
2. 构造一个对列使用函数的谓词，证明它无法使用原索引，再改写为可裁剪表达式。
3. 关闭一个无用 projection/索引并记录写入空间与查询影响。

> 红线与边界：不要给每个页面需求都加 projection；重复存储会让写入和 Merge 变重，物化视图的语义区别也要与团队说清。

**验收证据：** 能识别至少四种查询反模式，并以 reduce read_bytes 证明优化有效。 提交查询模板、索引/Projection 定义、EXPLAIN 与空间成本。

---

## 阶段五：精通——多租户、备份迁移、选型、安全与实时平台收官（第 25–30 课）

### 第 25 课 `【核心必学】` 多租户隔离：RBAC、配额、资源组与数据边界

多租户不是给每条 SQL 加一个 `WHERE tenant_id` 就结束。需要账号隔离、行级过滤/视图、查询配额、并发限制、存储与备份边界，以及资源组避免大租户把小租户拖垮。

**先把机制拆开**

- RBAC 给每租户或服务最小库/表权限，敏感管理员走受控账号；连接池和密钥不能用共享超级用户。
- 行策略/可查询视图把 tenant_id 固定，但要确认底层表权限不能绕过；应用层过滤只是第一层，不是唯一层。
- 配额要限制查询内存、并发、结果大小、扫描量和写入速率；租户真的很大时应独立表/集群或明确 SLA（服务可用性承诺）。
- 隔离还要覆盖备份、TTL、冷热分层与成本归属，租户删除需跨明细、物化视图、字典、对象归档和缓存执行。

**落地顺序**

1. 为两个租户建立不同角色与视图，验证 A 账号查询不到 B 的行。
2. 设置每用户并发/内存配额，模拟大租户重查询时小租户的延迟。
3. 写一份租户删除与计费归属清单，指出哪些下游系统需要同步。

> 红线与边界：不要用“所有租户共用一个应用账号，WHERE 由前端传入”作为隔离方案；任何 SQL 注入或代码 Bug 都会造成跨租户数据泄露。

**验收证据：** 能证明权限边界、资源上限和删除路径，并说明超大租户的独立化条件。 验收包含角色/视图、越权拒绝、配额压测和成本/数据边界。

### 第 26 课 `【核心必学】` Mutation、删除、备份恢复与迁移

ClickHouse 不是不删除，而是把 UPDATE/DELETE 实现为后台重写 Part 的 mutation，成本和延迟显著高于追加。日常更正用事件追加，批量生命周期用 TTL/分区 drop；备份恢复要覆盖表结构、用户权限、物化视图定义与字典。

**先把机制拆开**

- `ALTER TABLE ... UPDATE/DELETE` 会产生异步 mutation，监控 `system.mutations` 的 parts_to_do、is_done 与失败原因。
- 物理备份/快照、表导出和副本重建各有适用规模；恢复后要校验行数、校验和、分区、TTL/存储策略与查询结果。
- 迁移时先同步 Schema、做影子写入、回填历史、对账关键聚合，再切读；旧系统保留只读窗口以便回滚。
- 大表改排序键/引擎通常要建新表重写，不能在原表上反复 ALTER 期待无代价完成。

**落地顺序**

1. 创建一张小表，执行一个受控 mutation 并查看 system.mutations 的进度。
2. 删除对象后从备份恢复到隔离实例，核对行数、分区、用户与物化视图。
3. 写迁移计划：双写/CDC、历史回填、Watermark、对账与切读/回滚窗口。

> 红线与边界：备份没有恢复演练就不算备份；副本只是在线冗余，`DROP TABLE` 会快乐地复制到所有副本。

**验收证据：** 能区分追加更正、TTL、mutation 与物理删除，并完成一次恢复对账。 提交 mutation 记录、备份恢复差异、迁移水位与切读回滚门槛。

### 第 27 课 `【核心必学】` ClickHouse、Doris、StarRocks 与 DuckDB 理性选型

没有“分析数据库之王”。ClickHouse 在单表宽列扫描、日志/事件聚合和实时写入上很强；Doris/StarRocks 更强调 MPP、JOIN、物化视图与湖仓查询；DuckDB 是嵌入式单机分析引擎，适合本地文件和轻量 BI。

**先把机制拆开**

- 先看查询形态：单表事件聚合与高吞吐追加偏 ClickHouse；复杂多表 JOIN、统一 SQL 与多租户 MPP 对比 Doris/StarRocks。
- 再看运维能力：团队是否熟悉 Keeper/副本/节点调优，是否有对象存储、Kubernetes/托管服务与备份平台。
- DuckDB 适合个人/边缘/批处理与 Parquet 分析，不等于高并发在线服务；不要用它替代已有 ClickHouse 集群的持续摄取。
- 成本基准要包含导入、压缩、查询并发、扩展、备份、故障恢复与人力；POC 用真实 SQL 和数据分布而不是营销 QPS。

**落地顺序**

1. 选三条真实查询：明细检索、按天聚合、跨三表 JOIN，在两个候选引擎上跑同一数据集。
2. 比较首次导入、冷查询、热查询、并发 10/50、恢复和扩容时间。
3. 写出不选某个引擎的具体理由与未来重新评估的触发条件。

> 红线与边界：不要为了追新做双引擎永久并行；两套存储意味着两套一致性、权限、备份和成本，必须有清晰边界或迁移终点。

**验收证据：** 能按工作负载与运维现实给出选择矩阵和 POC 证据，而不是品牌偏好。 提交基准表、SQL、数据规模、硬件、成本与未验证风险。

### 第 28 课 `【核心必学】` 安全加固：认证、TLS、网络、密钥与审计

分析库往往集中了最完整的用户行为和业务事件，泄露影响比单表更大。ClickHouse 上线前必须启用身份认证、RBAC、TLS/受控网络、密钥与审计，并关闭默认用户/无密码入口。

**先把机制拆开**

- 不要把 HTTP、Native、Keeper 与内部复制端口暴露公网；服务监听地址、容器端口映射、防火墙和安全组多层确认。
- 密码/密钥走密管与短期凭证，配置文件权限最小化；日志、查询历史与备份不得包含明文 secret。
- 查询审计记录账号、时间、SQL 指纹、扫描/返回量与来源，不记录敏感明文；高权限变更双人复核。
- 供应链上锁定镜像/包摘要、Keeper TLS、证书轮换与漏洞升级流程，避免使用来源不明的插件和 UDF。

**落地顺序**

1. 检查监听端口与公网可达性，关闭默认无密码用户并建立租户/运维角色。
2. 配置 TLS 与证书到期告警，验证客户端证书/密码认证失败会被记录。
3. 开启最小审计，模拟越权查询并检查拒绝日志与敏感数据脱敏。

> 红线与边界：不要以“内网”为由省略 TLS 与认证；横向移动后攻击者可直接读取明细并篡改聚合口径。

**验收证据：** 能证明端口、账号、TLS、密钥、审计和升级五个层面都有控制。 提交端口矩阵、角色权限、证书/密钥流程、越权日志和补丁计划。

### 第 29 课 `【核心必学】` 实时看板全链路：埋点、CDC、预聚合与告警

真实项目从 SDK/服务埋点开始，经 Kafka/Collector 进入 ClickHouse 明细表，再由物化视图生成分钟级预聚合，BI/看板按时间窗口查询，告警系统读取同一口径。链路每一段都要定义时间、租户、幂等与迟到。

**先把机制拆开**

- 事件 Schema 先冻结 `event_id`、`event_time`、接收时间、租户、会话、维度与金额单位；时钟偏差和重复事件要可观测。
- 实时看板读预聚合，探索分析读明细；两套结果用同一 SQL 口径或对账任务校核，避免“运营数字与财务数字不一致”。
- 查询层严守时间窗与租户过滤，分页、导出和大屏刷新要限流，不能让一个全表导出拖垮实时看板。
- SLO 应包括端到端新鲜度、查询 P95/P99、数据完整率、重复率、物化视图延迟与写入拒绝率。

**落地顺序**

1. 画出 SDK→消息队列→ClickHouse 明细→物化视图→看板/告警的数据流和迟到事件路径。
2. 用 1 小时乱序/重复/缺字段事件注入，比较实时与离线重算结果。
3. 定义 3 个告警：新鲜度超阈值、视图写入失败、查询内存/扫描超预算，并写清处置顺序。

> 红线与边界：不要只看看板能打开就以为数据正确；口径漂移、重复、时区、迟到和 CDC 断点都会让漂亮图形显示错误决策。

**验收证据：** 能交付端到端口径、SLO 和故障演练，说明每个环节的幂等与回滚。 证据包括事件样本、分层的 SQL、延迟指标、对账结果和告警触发记录。

### 第 30 课 `【求职考证】` 毕业实战与面试：从慢查询到可恢复的 OLAP 平台

毕业项目不是背语法，而是证明你能对一套实时分析系统负责：为什么选 ClickHouse、排序键和分区如何来、写入如何控 Part、物化视图如何对账、副本/备份如何恢复、成本与延迟如何权衡。

**先把机制拆开**

- 准备“慢查询排查”叙述：现象、query_log/ProfileEvents 证据、扫描/内存/等待归因、改动与结果。
- 准备“写入事故”叙述：批次与分区、parts 风暴、背压、去重、恢复和防复发门禁。
- 准备“正确性”叙述：至少一次、FINAL/argMax、物化视图回填、迟到/重复和全量对账。
- 准备“上线安全与容灾”叙述：RBAC/TLS、Keeper、副本、独立备份、恢复演练和未验证风险。

**落地顺序**

1. 用一套真实或合成数据完成从建表、批量导入、预聚合到看板的闭环。
2. 录制 3 个故障实验：小批写入、Keeper/副本不可用、备份恢复或表结构迁移。
3. 准备 5 分钟答辩，主动说明成本、限制、监控和下一步，不把 POC 说成生产事实。

> 红线与边界：回答“ClickHouse 什么都能做”“副本就是备份”“FINAL 加上就万事大吉”这类绝对化结论会被边界追问击穿；展示证据与局限更有说服力。

**验收证据：** 能端到端讲清一个 OLAP 系统的选型、性能、正确性、安全与恢复，并用指标支撑。 答辩材料包含架构图、DDL、基准、故障日志、恢复对账和风险清单。

#### Lv1｜零基础最小版（ClickHouse SQL）

**做什么**：建一张按天分区的本地事件表，写入多渠道订单事件并查出每日 GMV、独立用户与累计 GMV；版本与 SQL 方言以 ClickHouse 官方当前 LTS/文档为准。

```bash
mkdir -p clickhouse-olap && cd clickhouse-olap
clickhouse-client --version
```

保存为 `events.sql`，通过 `clickhouse-client --multiquery < events.sql` 在隔离实验库执行：

```sql
-- MergeTree 按事件时间分区，便于按天裁剪并安全淘汰历史分区
DROP TABLE IF EXISTS events_local;
CREATE TABLE events_local (
  event_time DateTime('UTC'),
  event_date Date MATERIALIZED toDate(event_time),
  order_id String,
  user_id UInt64,
  channel LowCardinality(String),
  status LowCardinality(String),
  amount_cents UInt64
)
ENGINE = MergeTree
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, channel, order_id);

-- 样例覆盖成功、退款与待支付，避免把 GMV 口径写成“全部事件”
INSERT INTO events_local
  (event_time, order_id, user_id, channel, status, amount_cents)
VALUES
  ('2026-12-01 09:00:00', 'O-1', 101, 'app',  'PAID',    12000),
  ('2026-12-01 10:00:00', 'O-2', 102, 'web',  'PAID',     8000),
  ('2026-12-01 11:00:00', 'O-3', 101, 'app',  'REFUND',   3000),
  ('2026-12-02 09:00:00', 'O-4', 103, 'mini', 'PAID',     5000),
  ('2026-12-02 10:00:00', 'O-5', 102, 'app',  'PENDING',  7000);

WITH paid AS (
  SELECT event_date, order_id, user_id, channel, amount_cents
  FROM events_local
  WHERE status = 'PAID'
)
SELECT event_date,
       channel,
       sum(amount_cents) / 100.0 AS gmv_yuan,
       uniqExact(user_id) AS buyers,
       sum(sum(amount_cents)) OVER (
         PARTITION BY channel
         ORDER BY event_date
         ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) / 100.0 AS running_gmv_yuan
FROM paid
GROUP BY event_date, channel
ORDER BY channel, event_date;
```

预期输出（四行聚合结果）：

```text
2026-12-01  app   120.0  1  120.0
2026-12-02  app    70.0  1  190.0
2026-12-02  mini   50.0  1   50.0
2026-12-02  web    80.0  1   80.0
```

**故意改错看坑**：误把 `PENDING` 也纳入 `WHERE status = 'PAID'` 条件，GMV 会凭空多出 70 元。原因是事件时间不等于确认收入时间；修法：先定义原子指标口径，再在聚合前用状态过滤，并对账到订单明细。

#### Lv2｜进阶升级（正规大厂分层结构）

```text
olap-platform/
├── models/
│   ├── raw/                 # 不可变事实与 Source
│   ├── staging/             # 状态清洗与去重
│   └── marts/               # GMV、留存等稳定指标
├── materialized-views/      # 增量聚合与迟到事件补偿
├── partitions/
│   ├── ttl.yaml             # 分层保留与冷热迁移
│   └── policy.sql           # 分区淘汰边界
├── ingestion/               # Kafka/批导入与死信
├── dashboards/              # 指标口径与数据新鲜度
└── tests/                   # 小样本对账与重复事件回归
```

| 分层 | 职责 | 失败边界 |
| --- | --- | --- |
| `models/` | 用 staging 与 marts 固化指标口径和去重规则 | 口径未对账不得直接对外报数 |
| `materialized-views/` | 增量聚合热数据，迟到事件回明细表重算 | 聚合结果与明细对账不一致须回退重算 |
| `partitions/ttl.yaml` | 按时间分区淘汰与冷热分层 | 误删热分区或超保留期须从冷备恢复 |

增量物化视图只保存每批聚合结果，迟到事件仍由明细表重算修正：

```sql
-- 明细表是权威来源，ReplacingMergeTree 以 order_id 保留最新事件版本
CREATE TABLE paid_order_latest
(
  order_id String,
  version UInt64,
  paid_at DateTime('UTC'),
  channel LowCardinality(String),
  user_id UInt64,
  amount_cents UInt64
)
ENGINE = ReplacingMergeTree(version)
ORDER BY order_id;

-- 小时物化视图只加速大屏，必须同时暴露查询时间与版本延迟
CREATE MATERIALIZED VIEW paid_hourly_mv
ENGINE = SummingMergeTree
ORDER BY (hour, channel)
AS
SELECT toStartOfHour(paid_at) AS hour,
       channel,
       count() AS paid_orders,
       sum(amount_cents) AS gmv_cents
FROM paid_order_latest
GROUP BY hour, channel;

SELECT hour, channel, sum(paid_orders), sum(gmv_cents)
FROM paid_hourly_mv
GROUP BY hour, channel
ORDER BY hour, channel;
```

预期输出包含 `paid_orders` 与 `gmv_cents`，且同一 `order_id` 更新版本后，大屏重算应与明细查询一致。

#### Lv3｜准上线加固清单（Production Readiness Gate）

- [ ] **配置隔离**：连接地址、账号、TLS 证书与 Kafka 凭据走环境变量/密钥中心，DDL 不包含真实口令。
- [ ] **可观测**：记录导入延迟、迟到事件、坏行数、查询耗时与分区大小；`trace_id` 贯穿接入到看板刷新，用户标识脱敏。
- [ ] **稳定性**：批量导入有大小/并发上限和重试，消费重复事件靠版本与幂等键收敛；查询设超时与扫描行数门禁。
- [ ] **安全底线**：按库/表/列授予只读或写入角色，传输和磁盘加密；参数化查询并隔离租户，禁止把所有事件暴露给单一大屏账号。
- [ ] **容量与生命周期**：按天分区、按层 TTL；监控 merge、part 数与磁盘水位，扩容前先验证排序键和稀疏索引命中。
- [ ] **发布回滚**：指标模型先影子运行并与旧口径对账；新表/视图通过版本化 SQL 发布，异常切回旧模型且保留原始明细。

**可测验收**：① 样例事件重复导入 3 次后，按订单去重的 GMV 与明细对账差异为 0；② 注入迟到 2 小时事件后，小时视图与明细回算结果一致。

简历量化表述：建设 1 套 ClickHouse 分区事实表与物化视图，统一 GMV 状态口径并以版本去重收敛重复事件，实现迟到事件可回算和指标零差异对账。

---

## 附录

### 附录 A OLTP vs OLAP 与引擎选型矩阵

| 场景 | 优先引擎/方案 | 关键提醒 |
| :--- | :--- | :--- |
| 原始事件只追加 | MergeTree | 排序键/分区服务过滤，批量写入 |
| 同键保留最新版本 | ReplacingMergeTree(version) | 合并异步，FINAL/argMax 复杂度 |
| 同键数值可相加 | SummingMergeTree | 只保证合并时求和，查询用 sum |
| 平均值/去重/分位数 | AggregatingMergeTree + MV | 存 -State，查询 -Merge |
| 低延迟单行业务账本 | OLTP（MySQL/PG 等） | 不把 ClickHouse 当事务主库 |
| 本地 Parquet/单机批分析 | DuckDB | 不等于在线高并发服务 |
| 多表 MPP/湖仓 SQL | 评估 Doris/StarRocks 等 | 用真实 SQL 与成本 POC，不按品牌选 |

### 附录 B 15 道折叠自测

<details>
<summary>为什么 ClickHouse 不适合高频单行 UPDATE/DELETE？</summary>
列式存储按列文件和不可变 Part 组织，更新/删除通过后台 mutation 重写 Part，延迟和成本高；交易真相应留给 OLTP，CLickHouse 通过事件追加或 CDC 同步。
</details>

<details>
<summary>Part 和 partition 是一回事吗？</summary>
不是。partition 是逻辑裁剪边界，一个分区内有很多 Part；Part 是实际不可变文件集合，Merge 在同分区内合并。
</details>

<details>
<summary>ORDER BY 与 PRIMARY KEY 的关系是什么？</summary>
主键必须是排序键的前缀；ORDER BY 决定 Part 内排序、稀疏主索引和压缩，PRIMARY KEY 只是进一步限制稀疏索引范围。
</details>

<details>
<summary>为什么要批量写入，千到万行一批就万能吗？</summary>
批量能减少小 Part 和 Merge 压力，但最佳批次取决于字节、分区、复制、内存和吞吐；要监控系统表，不是固定数值。
</details>

<details>
<summary>ReplacingMergeTree 会保证唯一约束吗？</summary>
不会。它只在后台合并且需要正确排序键/版本/删除标记；查询未合并或 FINAL 时可能看到重复，必须定义查询口径。
</details>

<details>
<summary>SummingMergeTree 与 AggregatingMergeTree 怎么选？</summary>
可加指标用 Summing；平均值、去重计数、分位数等需保留状态用 AggregatingMergeTree 的 -State/-Merge。
</details>

<details>
<summary>物化视图为什么可能永久写错历史？</summary>
它只对插入块触发且没有自动回滚；逻辑改版或迟到事件不会自动修正旧目标数据，需要版本化目标与回填/对账。
</details>

<details>
<summary>副本为什么不能替代备份？</summary>
副本把错误删除/坏数据同步到所有副本，且不防勒索、跨地域误操作；备份要独立、异地、可恢复到时间点。
</details>

<details>
<summary>insert_quorum 越高越好吗？</summary>
不是。高 quorum 降低已确认写丢失窗口但增加延迟和可用性约束；要与 RPO（故障时最多容忍丢多久的数据）、副本数、网络和幂等写入匹配。
</details>

<details>
<summary>Distributed 表为什么查询会变慢？</summary>
它把查询扇出到多个 shard，再传输/聚合结果；没有分片键过滤时会读更多节点，跨 shard JOIN/排序成本更高。
</details>

<details>
<summary>LowCardinality 和 Nullable 的取舍是什么？</summary>
LowCardinality 适合重复字符串以字典编码；Nullable 有额外空值标记和计算成本，应确认真正需要且定义默认/缺失语义。
</details>

<details>
<summary>为什么 SQL 里的函数会让裁剪失效？</summary>
对排序/分区键套函数、类型不匹配或表达式过复杂，优化器无法从 Sort key/partition 推导范围；要改写谓词并使用真实 EXPLAIN。
</details>

<details>
<summary>TTL 删除能立即证明合规擦除吗？</summary>
不能。TTL 是后台异步任务，可能延迟且有归档/副本/下游；合规删除需审计、任务完成和额外数据清理流程。
</details>

<details>
<summary>query_log 已经能定位慢查询，为什么还看 ProfileEvents？</summary>
query_log 提供结果级指标，ProfileEvents/processors profile 能细分读列、排序、哈希、内存与等待；两者结合才能归因。
</details>

<details>
<summary>多租户只加 tenant_id 过滤够吗？</summary>
不够。需要 RBAC/视图/行策略、资源配额、备份与删除隔离；应用层过滤可绕过，且大租户会挤占小租户资源。
</details>

#### R3 定向补强 · clickhouse-olap-realtime-analytics

##### 官方工具清单
- **`clickhouse-client` 与官方 SQL Playground/示例数据**：核对排序键、分区、物化视图和聚合精度；生产凭据不写进查询历史。
- **官方 `EXPLAIN`、`system.query_log` 与 ProfileEvents**：看读取行、块、内存与合并，不只对比一次秒数；查询日志可能含原文，先脱敏。
- **ClickHouse 官方备份与 `clickhouse-local`**：本地文件离线验证和恢复；确认表引擎支持一致的备份方式。
- **Grafana 官方 ClickHouse 插件或原生可视化**：看时间范围、采样与缓存声明，不把不同过滤条件曲线直接相减。
- **官方监控与系统表**：观察分区、merge 队列、复制延迟与磁盘，版本和云服务限制以官方最新文档为准。

列式分析适合大量追加和少数维度聚合，不适合逐行更新与跨行强事务。先按常见过滤排序键裁剪块，再考虑物化视图预聚合；每加视图都核对源数据迟到、去重与回填成本。

## 实战要点与随身工具箱

### 一、四条保命提效绝招

第一，先问“查询要读哪些列、哪些分区、哪些 granule”，再选排序键与分区；不要先建表再靠调参救火。第二，写入必须批量、可背压、可幂等重放，`system.parts`/`system.merges` 是比“没有报错”更早的报警。第三，实时正确性靠版本、watermark、物化视图对账与迟到处理，不靠 FINAL 包治百病。第四，Keeper、副本、独立备份分层治理，恢复演练通过前不要说系统可容灾。

### 二、常见失误复盘与标准排查顺序

常见翻车：单条 INSERT 打爆 Part；按 user_id 分 1 万个区；用 ORDER BY 展示排序；把所有列都加 Zstd 导致 CPU 饱和；Kafka→ClickHouse 重放产生重复；物化视图改 SQL 后历史仍错；Keeper 掉线造成副本只读；误把副本当备份。救火先查 `system.query_log`/`system.parts`/`system.merges`/`system.replicas` 与磁盘/Keeper 指标，按“确认影响窗口→暂停写入/调整批次→保留坏 Part 与日志→修复结构与口径→全量对账→恢复流量”的顺序处理。

### 三、随身工具箱与组合口诀

工具箱用 `clickhouse-client`、`EXPLAIN indexes=1`、`system.query_log`、`system.parts`、`system.merges`、`system.replicas`、`system.clusters`、Keeper 指标、受控备份/恢复、对象存储 TTL 策略与版本化 Schema。

口诀：列少读、批大写、键先定、分区稳、去重有版本、物料有水位、发布先演练、副本不等于备份。带徒弟时让他分别制造一次小 Part、一次低效查询与一次恢复缺口，并用原始指标复盘到根因，才算从“会写 SQL”走到“能守平台”。

完成标准：按列扫描有证据，写入有界且可背压，聚合有水位和对账，副本有队列，备份能恢复，发布有回滚。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`TTL`** | Time To Live | 生存时间：网络包最多跳多少次，或缓存多久自动过期 |
| **`CDC`** | Change Data Capture | 变更数据捕获：盯数据库日志实时同步改动到下游 |
| **`TLS`** | Transport Layer Security | 传输层安全加密协议，给网络连接上锁（SSL 的现代版） |
| **`OLAP`** | Online Analytical Processing | 分析型查询：扫海量历史数据做汇总报表 |
| **`OLTP`** | Online Transaction Processing | 交易型数据库：扛下单/扣款等高频小事务 |
| **`RBAC`** | Role-Based Access Control | 基于角色的权限控制：权限挂角色，人进角色 |
| **`HTTP`** | HyperText Transfer Protocol | 网页明文传输协议，浏览器和服务器沟通的基础规则 |
| **`UUID`** | Universally Unique Identifier | 随机生成的全局唯一编号，多机生成也不易撞车 |
| **`SLO`** | Service Level Objective | 团队内部的稳定性目标（比 SLA 留缓冲） |
| **`SDK`** | Software Development Kit | 软件开发工具包：打包好可直接调用的代码库与文档 |
| **`P99`** | 99th Percentile Latency | 99% 的请求都比它快，专门抓最慢 1% 长尾延迟 |
| **`WAL`** | Write-Ahead Logging | 预写日志：改数据前先写顺序日志，防断电丢数据 |
| **`SSD`** | Solid State Drive | 固态硬盘：无机械转动部件，读写快静音，系统和软件首选装它上面 |
| **`SLA`** | Service Level Agreement | 对外承诺的服务可用率合同（如 `99.9%`） |


### 精通级毕业验收项目与交付标准（ClickHouse 列式存储与实时 OLAP 实战：MergeTree、物化视图、副本分片与平台治理（30 课 + 2 附录））

- **综合实战任务**：设计一套缓存/检索/消息队列实战方案（含键设计、过期淘汰、积压与一致性策略）。核心检验术语：`TTL`、`CDC`、`TLS`、`OLAP`。
- **安全与边界红线**：内网隔离部署，设内存上限与防雪崩随机过期。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 模拟缓存击穿/消息重复消费/节点切换后系统仍能自稳并输出指标 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 把缓存当唯一真相来源，或自动提交位移导致故障丢消息 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
