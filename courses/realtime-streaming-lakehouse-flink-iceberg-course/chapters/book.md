# 实时数仓、数据湖仓一体与数据治理实战：Flink、dbt、Iceberg / Paimon 与数据质量（32 课 + 3 附录）

> **数据安全、合规与成本边界**：在不可变对象存储（S3 / OSS / COS）与开放表格式上构建湖仓时，必须把三道红线前置到架构设计期：① **隐私合规删除权**：满足 GDPR 与中国《个人信息保护法》（PIPL）的“被遗忘权”时，不能只删当前快照视图，必须同步执行 Iceberg 物理删除重写（Copy-on-Write / Compaction）与快照过期（`expire_snapshots`）、孤儿文件清理，确保历史时间旅行快照中不再残留已请求删除的 PII；② **细粒度访问控制**：通过统一 Catalog、RBAC 与行列级脱敏策略保护身份证、手机号、银行卡等敏感列，严禁将生产对象存储桶设为匿名可读或将长期静态 AK/SK 硬编码在 Flink/dbt 配置文件中；③ **云存储与计算 FinOps 护栏**：严控无限制的全表历史扫描、高频无边界 Checkpoint 导致的小文件风暴以及失控的并发 Compaction 集群，所有批流作业必须绑定预算告警、分区裁剪强制检查与冷热分层生命周期策略。

---

## 阶段一：从离线数仓到流批一体湖仓架构（第 1–6 课）

### 第 1 课 `【核心必学】` 实验室总览与学习地图：用交互估算器看懂实时数仓全链路

做实时数仓和湖仓一体，常见选型失误是脱离业务需求堆叠组件：要么为 T+1 日报搭建全套实时栈，要么在大促高吞吐场景随意配置 TaskSlot 与 Checkpoint，导致小文件激增、RocksDB 磁盘写满与延迟飙升。

真正的工程能力，是在写第一行 SQL 之前就能算清楚三笔账：**吞吐与状态资源账**、**开放表格式选型账**，以及**线上故障止血账**。本课程为你准备了一个纯本地运行的交互式实验室，后续在 Flink 调优、表格式选型与小文件治理章节中，你可以随时回到这里验证自己的参数假设。

<!-- WIDGET:lakehouse_flink_lab -->

在开始后续课程前，先在上面的三标签实验室里完成三个热身动作：

1. **标签 ①（并行度 / 状态 / 小文件估算）**：把峰值吞吐从 `50000` EPS 切换到「大促洪峰预设（20万EPS）」，观察平均单文件大小如何跌破 Parquet 推荐区间（128–512 MB），并留意 RocksDB 估算状态总量突破 200 GB 时的恢复 SLA 警示。这个数字会贯穿第二、三阶段的每一道性能题。
2. **标签 ②（开放表格式选型矩阵）**：分别点击「高频 CDC 主键 Upsert」与「多引擎 BI 读取」，对比为什么同一个公司里常见 **Paimon 负责高频实时入湖层 + Iceberg 负责跨引擎共享与冷归档层** 的组合，而不是强迫一个格式通吃所有极端场景。
3. **标签 ③（实时与湖仓故障排障）**：把 6 个高频故障过一遍，建立“现象 → 根因 → 5 分钟止血 → 长期治本”的条件反射。

#### 本课程 32 课进阶路线图

| 阶段 | 课次 | 核心攻克目标 | 产出物 / 能力里程碑 |
| :--- | :--- | :--- | :--- |
| 阶段一：架构演进与选型 | 第 1–6 课 | 算清延迟 vs 成本账，看懂湖仓四层组件与四大表格式 | 能够写出契合业务规模的湖仓技术选型 ADR |
| 阶段二：Flink 实时内核 | 第 7–13 课 | 掌握水位线、窗口、RocksDB 状态、Checkpoint 与 2PC | 独立编写无状态爆炸的 Flink SQL 与 CDC 链路 |
| 阶段三：Iceberg / Paimon | 第 14–20 课 | 掌握元数据树、CoW/MoR、时间旅行、LSM-Tree 与小文件治理 | 搭建多引擎零拷贝共享的开放表格式存储层 |
| 阶段四：dbt 与数据治理 | 第 21–26 课 | 落地工程化转换、数据契约、质量断路器、合规删除与 FinOps | 用测试断言和契约消灭“静默脏数据” |
| 阶段五：排障、对账与面试 | 第 27–32 课 | 反压倾斜刑侦、零停机升级、实时离线对账与毕业实战 | 完成电商实时 GMV 闭环并通过架构师面试 |

**注意事项**：学习本课程时不要只背概念名词。每一课给出的 Flink SQL、Iceberg DDL、dbt YAML 和数据契约片段，都是按真实生产约束裁剪过的最小可运行骨架——特别注意其中的**超时、TTL、分布模式、分区裁剪与过期清理**参数，线上事故 80% 出在这些“默认不填就能跑起来，跑一周就爆炸”的细节里。

---

### 第 2 课 `【核心必学】` 架构演进四部曲：离线数仓 → Lambda → Kappa → 流批一体湖仓（Lakehouse）

理解现代湖仓一体最好的方式，是看它究竟消灭了上一代架构的哪一种痛苦。过去十五年，企业数据架构大致经历了四次代际跃迁，每一次都是因为旧方案在**开发效率、口径一致性和运维成本**之间崩掉了。

#### 1. 第一代：传统离线数仓（T+1 Batch DW）

数据通过夜间 ETL 批量抽取业务库，清洗后写入关系型数仓或 Hive/HDFS。它的优点是逻辑简单、结果稳定、重跑容易；致命短板是延迟通常以天或小时计，无法支撑实时风控、库存扣减预警、直播间GMV看板和秒级推荐特征。

#### 2. 第二代：Lambda 架构（双链路并跑）

为了兼顾“高吞吐离线准确”和“低延迟实时响应”，Lambda 把数据同时喂给两条独立链路：

- **Batch Layer（批处理层）**：用 Spark/Hive 每天算一次全量精确视图，修正误差。
- **Speed Layer（速度层）**：用 Storm/Flink 处理增量流，产出近似实时视图。
- **Serving Layer（服务层）**：把批视图和流视图拼接后对外提供查询。

Lambda 在 2014–2018 年救了无数互联网公司，但它埋下了一个让所有数据工程师崩溃的雷：**同一条业务指标（比如“有效支付 GMV”）必须用批代码和流代码各写一遍！** 只要退款口径、时区处理或去重规则稍微改一点，两条链路就会长期对不上账，线上永远在开“为什么大屏数字和财务报表差了 3%”的对账分歧。

#### 3. 第三代：Kappa 架构（全流化单一链路）

Jay Kreps 提出 Kappa 架构，核心思想很直接：**砍掉独立的批处理层，一切皆流！** 历史数据就是保留期足够长的 Kafka Topic（重算时把 Consumer Offset 拨回起点重放一遍即可）。

Kappa 解决了双套代码的口径分裂，但它在真实企业里立刻撞上三堵墙：
1. **用 Kafka 长期存历史数据成本高且不擅长即席查询**：把几百 TB 原始日志全放热盘上供重放，成本远高于对象存储 Parquet；
2. **重放吞吐瓶颈**：重算过去 2 年历史数据，按流方式逐条回放可能要跑好几天，且无法利用批处理的高效列式扫描和向量化 Join；
3. **复杂宽表关联与回溯困难**：跨多张慢变维表做历史切片关联时，纯流式框架状态管理成本极高。

#### 4. 第四代：流批一体湖仓（Streaming Lakehouse）

现代湖仓一体并不是简单把 Hive 搬上 S3，而是引入了**开放表格式（Iceberg / Paimon / Delta / Hudi）**作为统一的事务存储层，让**流计算（Flink）和批计算（Spark / Trino / dbt / DuckDB）共享同一份 ACID 数据表**。

| 维度 | 离线数仓 | Lambda 架构 | Kappa 架构 | 流批一体湖仓（Lakehouse） |
| :--- | :--- | :--- | :--- | :--- |
| 数据延迟 | 小时 / 天级（T+1） | 秒级 + T+1 校正 | 毫秒 / 秒级 | 秒级至分钟级实时 + 按需批重算 |
| 代码维护成本 | 1 套批代码 | **2 套代码（批 + 流）** | 1 套流代码 | 1 套核心逻辑（Flink 流批一体 / SQL 复用） |
| 口径一致性 | 高 | **极易分裂对不上账** | 高（但重算慢） | 高（共享同一份表元数据与快照） |
| 历史存储成本 | 中低 | 高（多份存储冗余） | 高（依赖长保留 MQ） | **极低（对象存储 + Parquet 高压缩）** |
| 典型适用规模 | 中小业务日报 | 历史包袱重的老系统 | 纯事件流指标监控 | 需同时满足实时看板、OLAP 与 AI 特征 |

**架构师判断准则**：真正的流批一体不是“强行把所有离线报表改成 Flink 常驻任务”，而是**存储只有一份开放表，口径只有一份定义，延迟按业务 SLA 分级消费**——实时告警流读 Changelog，分析师即席查列存快照，机器学习训练直接读历史时间旅行版本。

---

### 第 3 课 `【核心必学】` 实时延迟 vs 成本真相：为什么很多业务 T+1 批处理完胜亚秒级 Flink？

在数据平台评审会上，常见的未经评估需求是：“这个看板能不能做成实时的？最好秒级刷新！”如果你顺着说“没问题，上 Flink”，半年后往往会收获一份令人窒息的云账单和一个每周报警三次的 7×24 值班地狱。

**数据延迟每缩短一个数量级，工程复杂度与基础设施成本几乎不是线性增长，而是指数级跳升。** 下面这张量化阶梯表是每个数据负责人做需求准入时的“照妖镜”：

| 延迟目标（SLA） | 典型架构方案 | 相对成本倍数 | 必须付出的工程代价 | 真正值得做的业务场景 |
| :--- | :--- | :--- | :--- | :--- |
| T+1（每天 1 次） | 对象存储 + Spark/DuckDB + dbt | **1×（基准）** | 几乎无状态管理、可整分区重跑 | 财务对账、经营日报、周月报、模型训练 |
| 近实时 15–60 分钟 | 增量 Micro-Batch（Spark/Flink Batch/dbt Incremental） | 2× – 4× | 需要幂等合并、监控调度积压 | 运营监控、投放归因、商家结算预览 |
| 分钟级 1–5 分钟 | Flink 流写 Paimon/Iceberg + StarRocks | 5× – 12× | Checkpoint、水位线、小文件治理 | 大促 GMV 大屏、异常订单监控、供应链补货 |
| 亚秒级 < 1 秒 | Flink 纯流状态 + Redis/OLAP 低延迟写 | **15× – 50×** | 24h 高水位常驻算力、反压/OOM 值班、复杂端到端去重 | 实时反欺诈风控、支付盗刷拦截、动态定价、实时推荐 |

#### 算一笔真实账单：同一个 5000 万行/天的订单聚合指标

假设某电商团队有日均 5000 万条订单事件（平均单条 512 字节，压缩后约 6 GB/天），需求是统计“各品类成交额与支付用户数（UV）”：

- **方案 A（T+1 批处理）**：每天凌晨拉起一台 4 核 16 GB 的 Spark/DuckDB 作业，跑 4 分钟完成全天精确去重与重算，算完立即释放。按云上按量计算，每月算力成本可能不到 **几十元人民币**，逻辑出错改完 SQL 3 分钟重跑全月。
- **方案 B（亚秒级 Flink 常驻流计算）**：为了扛住晚高峰 5 倍流量尖峰，需要 24 小时常驻高规格 TaskManager（含 RocksDB NVMe 盘、热备 HA JobManager、ZooKeeper/K8s 管控），同时要为精确 UV 维护千万级去重状态与周期性 Checkpoint 写入对象存储，再加上 7×24 监控告警值守。月度硬成本轻松来到 **数千至上万元**，还不算隐性的人力排障成本。

#### 判断“要不要上实时”的灵魂三问

在接到任何实时需求前，把下面三个问题发给业务方书面确认：

1. **决策动作问**：如果数据从“明天早上 9 点看到”变成“现在立刻看到”，你会在 **接下来的 5 分钟内自动或人工做出什么不同的业务动作**？如果答案是“我只是想盯着心里踏实”，那么 15 分钟微批甚至 T+1 完全够用。
2. **误差容忍问**：实时口径是否允许因网络乱序、延迟退款导致与 T+1 财务真值存在 ±0.5% 的暂时差异？如果一分钱都不能差（比如资金结算与账务清分），主真值必须走可审计的批处理/对账链路。
3. **重算恢复问**：假如上游业务代码昨天改错了折扣字段，你们能否接受停服回溯？**永远不要在没有批回溯通道的情况下上线一条纯实时指标**——否则一次上游 Bug 就能让实时数仓永久失真。

选型原则：**能用 T+1 解决的不上微批，能用 5 分钟微批解决的不上亚秒级流，必须上流计算的一定要配齐回溯重算与对账兜底。**

---

### 第 4 课 `【核心必学】` 现代湖仓技术栈全景拆解：对象存储 + 开放表格式 + 计算引擎 + 统一 Catalog

“湖仓一体”不是某一款单一软件，好像装了 Iceberg 就自动有了数仓能力。其实，现代湖仓是一种**存算彻底解耦、职责高度分层**的开放体系，由四个正交的核心层拼装而成：

```text
┌──────────────────────────────────────────────────────────────────────┐
│  消费与治理层：BI / 指标语义层 / 实时大屏 / AI 特征 / dbt / 质量血缘  │
├──────────────────────────────────────────────────────────────────────┤
│  计算引擎层（无状态、可按需弹性扩缩容）                                │
│    流计算：Apache Flink        批计算 / 转换：Spark / dbt / DuckDB    │
│    交互 OLAP：Trino / StarRocks / ClickHouse / Doris                 │
├──────────────────────────────────────────────────────────────────────┤
│  统一元数据目录层（Catalog + 权限治理）                                │
│    Apache Polaris / Unity Catalog / AWS Glue / Hive Metastore / REST │
├──────────────────────────────────────────────────────────────────────┤
│  开放表格式层（ACID 事务、快照、模式演进、索引、删除向量）             │
│    Apache Iceberg  /  Apache Paimon  /  Delta Lake  /  Apache Hudi   │
├──────────────────────────────────────────────────────────────────────┤
│  文件与对象存储层（高持久、低成本、不可变列式文件）                    │
│    Parquet / ORC / Avro  存放在  S3 / OSS / COS / GCS / MinIO        │
└──────────────────────────────────────────────────────────────────────┘
```

#### 四层各司其职，为什么缺一不可？

1. **对象存储层（S3 / OSS / COS / MinIO）**：提供 11 个 9 级持久性与极低廉的按量存储单价（标准层约每 GB 每月 0.1–0.2 元级别，冷归档层更低）。但它**本质是不可变的 KV 文件系统**——不支持原地修改文件里的某一行、不支持跨多文件原子事务、`LIST` 目录极慢。
2. **开放表格式层（Open Table Format）**：在不可变 Parquet 文件之上加了一层**事务元数据日志/树**，让对象存储终于拥有数据库级别的 ACID 提交、Snapshot 隔离、Time Travel 时间旅行、行级更新/删除、隐藏分区和并发写冲突检测（Optimistic Concurrency Control）。
3. **统一 Catalog 层（极易被忽视的“大脑”）**：如果没有统一 Catalog，Flink 刚写完一个新快照，Trino 还在读旧路径，甚至两个并发写入者互相覆盖元数据导致表损坏！现代最佳实践正快速从老旧的 Hive Metastore（HMS）转向 **Iceberg REST Catalog**（如 Apache Polaris、Lakekeeper、Unity Catalog 等），它通过标准 HTTP 接口把表指针原子 CAS（Compare-And-Swap）更新、跨引擎 RBAC 鉴权、临时凭证下发（Credential Vending）全部收敛到一处。
4. **计算引擎层**：因为底层数据是开放的 Parquet + 开放表元数据，没有任何单一厂商能绑架你——**用最擅长的引擎干最擅长的活**：Flink 擅长低延迟有状态流写，Spark 擅长 TB 级离线重算与 Compaction，dbt 擅长 SQL 建模与测试编排，Trino / StarRocks 擅长高并发 BI 点查，DuckDB 擅长分析师笔记本本地即席探查。

#### 一条最核心的湖仓设计红线：表文件与元数据分离思考

新手常把对象存储的目录结构当成表定义本身，在下游 SQL 里直接写 `SELECT * FROM 's3://bucket/orders/dt=2026-12-28/*.parquet'`。一旦这么干，你就彻底失去了事务隔离和模式演进能力——并发写入时的半成品临时文件会被直接读进报表，增删列直接报错。**永远通过 Catalog 挂载的表名访问湖仓表，绝不绕过表格式裸扫底层 Parquet 路径。**

---

### 第 5 课 `【核心必学】` 流处理与批处理底层差异：无界流、CDC 变更捕获与乱序迟到事件

批处理和流处理看似写的都是 `SELECT SUM(amount) FROM orders GROUP BY city`，但底层心智模型完全不同。把批处理的直觉直接搬到流上，几乎一定会写出漏数、重复或永远不出结果的 Bug。

#### 1. 有界数据集 vs 无界事件流

- **有界流（Bounded / Batch）**：数据有明确的起点和终点（例如昨天 00:00:00 到 23:59:59 的全部订单）。引擎可以等数据齐了再排序、做 Hash Join、一次性吐出最终结果。
- **无界流（Unbounded / Streaming）**：数据没有终点，只要业务在运转就永无止境地产生。你**永远无法“等所有数据到齐后再算”**，必须在“数据不完整”的前提下，决定什么时候先吐出结果、怎么保存中间状态、迟到的数据来了怎么修正。

#### 2. 两种截然不同的流数据源：Append-Only 事件流 vs CDC 变更流

真实数仓里的流数据分为两类，处理语义天差地别：

| 对比项 | Append-Only 行为事件流 | CDC 数据库变更流（Binlog / WAL） |
| :--- | :--- | :--- |
| 典型例子 | 点击、曝光、加购、API 日志、IoT 传感器 | MySQL `orders` 表、`users` 表、`inventory` 表 |
| 操作类型 | 几乎只有 `+I`（Insert 追加） | 完整四元组：`+I`（插入）、`-U`（更新前镜像）、`+U`（更新后镜像）、`-D`（删除） |
| 去重/聚合难度 | 只需按唯一事件 ID 幂等去重 | 必须理解 Retract（撤回旧值）与 Upsert（覆盖同主键）语义 |
| 典型接入方式 | SDK → Kafka / Pulsar → Flink | Debezium → Kafka 或 **Flink CDC 直采 Binlog** |

举个致命例子：如果用户在 10:01 下了一笔 100 元订单（`+I`），10:05 改了收货地址但金额不变，10:10 取消了订单（`-D`）。如果消费端只把 CDC 消息当普通日志做 `SUM(amount)`，没有正确消费 `-U` / `-D` 撤回语义，这笔取消的订单会被算成 200 元甚至永久留在 GMV 里！在 Flink SQL 中，这种带变更类型的流称为 **Dynamic Table / Changelog Stream**。

#### 3. 乱序与迟到是网络世界的常态，不是异常

在分布式系统里，“消息到达 Kafka/Flink 的顺序”绝不等于“业务真实发生的顺序”：
- **移动端弱网离线缓存**：用户在地铁里 10:02 浏览下单，出地铁恢复信号时 10:18 才上报到服务端；
- **微服务多实例时钟漂移**：两台业务机 NTP 时钟相差 2 秒，同时写入同一批订单；
- **重试与跨地域同步**：跨机房专线抖动导致某分区延迟 30 秒追赶。

因此，实时数仓中必须严格区分三个时间概念：
1. **Event Time（事件时间）**：业务真正发生的时刻（埋点时间戳 / 订单 `paid_at`），是计算业务指标**唯一可信的时间基准**；
2. **Ingestion Time（摄入时间）**：事件进入 Flink Source 算子的时刻；
3. **Processing Time（处理时间）**：算子所在机器执行 `System.currentTimeMillis()` 的时刻。处理时间延迟最低且不需要水位线，但只要任务重启回放历史积压数据，所有结果的时间归属就会彻底错乱（昨天的订单全算成今天此刻的 GMV）。

---

### 第 6 课 `【核心必学】` 四大开放表格式横评：Apache Iceberg、Delta Lake、Hudi 与 Paimon 怎么选

开放表格式（Open Table Format）是湖仓一体最激烈的竞技场。很多团队选型时容易被社区口号带偏，其实这四个主流项目都有极鲜明的**设计基因与甜点区**——选错并不会立刻挂掉，但会在半年后在写放大、读延迟、小文件或跨引擎锁定上付出十倍返工代价。

#### 四大开放表格式工程级对比矩阵

| 对比维度 | Apache Iceberg | Delta Lake | Apache Hudi | Apache Paimon |
| :--- | :--- | :--- | :--- | :--- |
| 起源与基因 | Netflix（大规模分析湖表） | Databricks（Spark 生态） | Uber（高频 CDC 入湖） | Apache Flink 社区（流式湖仓） |
| 核心元数据/存储结构 | 不可变三层元数据树（Snapshot → Manifest List → Manifest） | JSON 事务日志 `_delta_log` + Parquet Checkpoint | Timeline 时间轴 + 索引（Bloom/RLI）+ 基础列文件 + Avro 日志 | **LSM-Tree 分层文件结构** + 快照元数据 |
| 主键高频 Upsert | 较弱（依赖 MoR Equality Delete，读时归并开销高） | 中等（开启 Deletion Vectors 明显改善） | 强（原生记录级索引定位快） | **极强（原生 LSM-Tree，为流式高频更新而生）** |
| 隐藏分区与分区演进 | **业界最强（零重写演进分区规则）** | 支持 Liquid Clustering 替代传统分区 | 支持分区与聚类，但演进灵活度略逊 | 支持分桶（Fixed / Dynamic Bucket）+ 分区 |
| 跨引擎生态开放度 | **极广（Trino/Spark/Flink/DuckDB/StarRocks/Snowflake/BigQuery）** | Spark 最强；其他引擎靠 UniForm 互通 | Spark/Flink/Trino/Presto 均支持，中小引擎略弱 | Flink/StarRocks/Doris/Spark/Trino 快速成熟中 |
| Changelog 流式消费 | 支持增量读取，但不如 LSM 原生高效 | 支持 CDF（Change Data Feed） | 支持增量拉取（Incremental Query） | **极强（原生 `input` / `lookup` / `full-compaction`）** |

#### 实战选型决策树

把你公司最痛的 1 个核心约束放进下面 4 条规则，30 秒就能收敛选型：

1. **场景 A：你们有多云、多计算引擎共享需求（比如 Flink 写、Trino/DuckDB 做 BI、Spark 做机器学习），且表以追加日志和低频修正为主** → 毫不犹豫选 **Apache Iceberg**。它的规范最中立，几乎所有主流云数仓和开源引擎都把它作为一等公民支持。
2. **场景 B：你们以 MySQL/PostgreSQL 高频 CDC 实时入湖为主，业务需要每秒数万次主键 Upsert，并希望下游 StarRocks/Flink 直接消费实时 Changelog** → 强烈推荐 **Apache Paimon**。它天生是给 Flink 做的 LSM-Tree 湖仓存储，彻底规避了 Iceberg 在高频 Upsert 下积累大量 Equality Delete 拖垮读性能的顽疾。
3. **场景 C：你们团队 90% 的数据和算力都在 Databricks / Spark 上，且短期不打算自建 Trino/Flink** → 选 **Delta Lake** 最省心；如果担心未来跨引擎锁定，记得开启 Delta UniForm 自动同步生成 Iceberg 元数据。
4. **场景 D：你们已经在生产大规模运行 Hudi 且团队有成熟的 Compaction/Cleaner 运维经验** → 保持现状继续演进，不必为了追新盲目迁移；但新起绿地项目时，通常建议重点评估 **Paimon（实时主干）+ Iceberg（共享与冷归档）** 的双星架构。

> **架构师实操提示**：Paimon 与 Iceberg 并非你死我活。越来越多头部实践采用 **“近线用 Paimon 扛住高频 CDC 与实时数仓，异步镜像/归档成 Iceberg 给全公司 BI 与 AI 平台直读”** 的分层组合——你也可以回到第 1 课交互实验室标签 ② 对比不同工作负载下的维护重心。

---

## 阶段二：Apache Flink 核心原理、状态计算与精准一次（第 7–13 课）

### 第 7 课 `【核心必学】` Flink 运行时架构：JobManager、TaskManager、Slots、算子链与信用流控

在写 Flink 代码之前，必须把数据在集群里究竟怎么跑、内存怎么切、反压怎么传导彻底画在脑子里。Flink 是典型的**主从式流计算执行引擎**，运行时只有两类核心角色：

- **JobManager（大脑）**：包含三个协作组件——`Dispatcher`（接收作业提交并拉起作业管理）、`JobMaster`（负责单个作业的拓扑调度、Checkpoint 协调与故障恢复）和 `ResourceManager`（向 YARN / Kubernetes 申请和回收 TaskManager 容器）。生产务必配置 HA（基于 Kubernetes ConfigMap 或 ZooKeeper），否则 JobManager 宕机期间无法自动拉起作业。
- **TaskManager（肌肉 / Worker）**：真正执行算子代码的 JVM 进程，内部把内存划分为多个 **Task Slot**。

#### 1. Task Slot 与算子共享（Slot Sharing Group）

常见概念混淆：**Parallelism（并行度）** 和 **Task Slot**：
- 一个 Slot **严格切分内存（Managed Memory），但不做 CPU 硬核隔离**（除非配合 K8s CPU Request/Limit）；
- 默认情况下，同一个作业里不同算子（比如 Source → Map → KeyBy → Agg → Sink）的相同子任务索引可以**共享同一个 Slot**！这样做有两个巨大好处：① 作业所需最少 Slot 数等于**所有算子中最大的并行度**，而不是把所有并行度相加；② Source 和重算子共处一槽，资源利用率拉满。
- 但如果你有个高内存或阻塞外部 I/O 的 Python UDF / 同步 HTTP 算子，应当把它放入独立的 `slotSharingGroup("heavy")`，防止拖死同槽里的 Checkpoint 响应线程。

#### 2. Operator Chaining（算子链）：少一次序列化就是 5 倍吞吐

相邻两个算子如果满足 **并行度相同** 且数据传输模式是 `FORWARD`（没有 `keyBy` / `rebalance` Shuffle），Flink 会把它们直接**融合进同一个线程里连续执行**，中间完全没有网络传输、跨线程队列和对象序列化/反序列化开销！这是 Flink 吞吐高于早期微批框架的重要原因。但在性能排查（FlameGraph）时，算子链会让整条链合为一个 Task，你可以通过在局部调用 `disableChaining()` 临时拆开观察瓶颈。

#### 3. Credit-based Flow Control（基于信用的反压流控）

老版本 Flink 一旦下游写数据库变慢，TCP 缓冲会被塞满，连带把同一个 TaskManager 上**其他所有正常 Task 共享的 Netty 连接和 Checkpoint Barrier 一起堵死**。现代 Flink 采用应用层 **Credit-based 流控**：

- 上游每个 `ResultSubpartition` 发送数据前，必须先拿到下游 `InputChannel` 发放的 **Credit（信用额度，对应下游空闲 Exclusive/Floating MemorySegment 数量）**；
- 一旦下游处理变慢、空闲内存耗尽，Credit 归零，上游**精确停止向该 Channel 发送数据**，而同进程里其他健康作业的 TCP 通道与控制信号依然畅通无阻；
- 这就是为什么反压会像多米诺骨牌一样从慢算子一路向 Source 逐层亮红——但**反压只是下游变慢的结果，真正有病的算子永远位于“最下游那个自己没被反压（绿色/蓝色），却把上游顶红”的位置**。

```yaml
# 生产 Flink 内存配置防踩坑骨架（flink-conf.yaml）
taskmanager.numberOfTaskSlots: 4
# 总进程内存（K8s Pod limit 必须 ≥ 此值，建议留 10% 余量给原生开销）
taskmanager.memory.process.size: 8192m
# RocksDB 状态后端场景下建议调大托管内存比例（默认 0.4）
taskmanager.memory.managed.fraction: 0.45
# 网络缓冲内存（高并行度大 Shuffle 时适当放大，防止 Insufficient number of network buffers）
taskmanager.memory.network.min: 256m
taskmanager.memory.network.max: 1024m
```

---

### 第 8 课 `【核心必学】` 时间语义与水位线（Watermark）：BoundedOutOfOrderness 与空闲源停滞 Bug

水位线（Watermark）是整个流计算世界里最优雅、也最容易写出“半夜窗口死活不触发”Bug 的机制。一句话定义水位线：**水位线是一条跟着数据流一起流动的特殊时间戳记录 `Watermark(t)`，它向所有下游算子宣告——“根据我的估算，事件时间 ≤ t 的所有数据应该都已经到齐了，可以把结束时间 ≤ t 的窗口关门结算了。”**

#### 1. 为什么不能用“看到的最大事件时间”直接关窗？

因为网络乱序！如果某条 10:05:00 的消息先到了，你立刻关掉了 `[10:00, 10:05)` 的窗口，那么 3 秒后才抵达的 10:04:58 订单就会被当成迟到数据。因此生产最常用的生成策略是 **有界乱序容忍（BoundedOutOfOrderness）**：

```text
当前生成的水位线 WM = 已观察到的最大事件时间 maxEventTime − 容忍乱序时长 outOfOrderness − 1 ms
```

例如设置容忍乱序 10 秒：当窗口收到时间戳为 `10:05:10` 的订单时，发出的水位线是 `10:05:00`，此时 `[10:00:00, 10:05:00)` 窗口正式触发计算。**权衡本质**：容忍时长越长，吞掉的乱序数据越完整，但结果输出的实时延迟就越高。

#### 2. 多输入取最小值的“木桶效应”与空闲源（Idle Source）经典 Bug

这是无数团队在线上踩得头破血流的头号水位线事故！假设你的 Kafka Topic 有 8 个分区，业务低峰期或某个分片路由故障导致 **分区 7 连续 2 小时没有收到任何消息**：

- 分区 0–6 的水位线已经推进到了 `12:00:00`；
- 分区 7 没有新数据，它的水位线永远卡在 `10:00:00`；
- 下游窗口算子对齐多路输入水位线时，遵循严格木桶原则：`currentWatermark = min(WM_0, WM_1, ..., WM_7) = 10:00:00`。
- **灾难结果**：明明上游有源源不断的流量进来，但整个作业的所有时间窗口从 10 点开始全部冻住，一条结果都不再吐出，而且进程不报错、CPU 很健康、日志风平浪静。

#### 3. 生产级防御模板：空闲超时 + 脏未来时间戳拦截

```java
// DataStream API：有界乱序 + 空闲分区自动剔除
WatermarkStrategy<OrderEvent> strategy = WatermarkStrategy
    .<OrderEvent>forBoundedOutOfOrderness(Duration.ofSeconds(10))
    .withIdleness(Duration.ofMinutes(2))
    .withTimestampAssigner((event, recordTimestamp) -> event.getPaidAtMillis());
```

在 Flink SQL 中，除了在 DDL 里声明水位线，还**必须**在会话/作业配置里打开空闲源超时，同时防范“一条 2099 年异常时间戳大幅推进全局水位线，把后续全部正常数据判成迟到丢弃”：

```sql
-- 1) 必配：单一空闲分区超过 2 分钟不再拖住全局水位线
SET 'table.exec.source.idle-timeout' = '120 s';

-- 2) DDL 声明事件时间与水位线（防脏未来时间戳）
CREATE TABLE ods_orders (
  order_id   BIGINT,
  user_id    BIGINT,
  amount     DECIMAL(18, 2),
  paid_at    TIMESTAMP(3),
  -- 容忍 10 秒乱序；生产建议上游或视图层过滤 paid_at > NOW() + 10min 的脏数据
  WATERMARK FOR paid_at AS paid_at - INTERVAL '10' SECOND
) WITH (
  'connector' = 'kafka',
  'topic' = 'orders_paid_v1',
  'properties.bootstrap.servers' = 'kafka:9092',
  'format' = 'json'
);
```

**排查口诀**：窗口不出数时，第一时间打开 Flink WebUI 的 **Watermarks** 标签页；如果看到数值是 `No Watermark` 或 `-9223372036854775808`（Long.MIN_VALUE），90% 是时间戳字段解析失败或某个分区 Idle 停滞；如果看到水位线直接跳到了几年后，90% 是混进了脏未来时间或把秒级时间戳当成了毫秒级。

---

### 第 9 课 `【核心必学】` 窗口计算全家族：滚动、滑动、会话窗口、允许迟到与侧输出流（Side Output）

有了水位线告诉我们“什么时候关门”，下一步就是决定**怎么把无界流切成有限的一块块去统计**。Flink 提供了三大核心时间窗口与两层迟到兜底机制：

| 窗口类型 | 边界特征 | 典型业务场景 | SQL 函数（推荐 TVF 写法） | 状态开销注意点 |
| :--- | :--- | :--- | :--- | :--- |
| 滚动窗口（Tumble） | 固定长度、**互不重叠** | 每 1 分钟 GMV、每 5 分钟错误数 | `TABLE(TUMBLE(...))` | 最低，每条数据只归属 1 个窗口 |
| 滑动窗口（Hop） | 固定长度、**按步长重叠** | 每 10 秒更新过去 5 分钟滚动成交额 | `TABLE(HOP(...))` | 高！重叠系数 = 窗口长度 ÷ 步长，5m/10s 就是 30× 放大 |
| 会话窗口（Session） | 按不活跃间隔（Gap）动态切分 | 用户连续浏览会话分析、设备故障段 | `TABLE(SESSION(...))` | 中高，需支持动态合并窗口状态 |
| 累计窗口（Cumulate） | 固定步长累计直到重置周期 | 大促 0 点起每 1 分钟输出当日累计 GMV | `TABLE(CUMULATE(...))` | 比滑动窗口省资源，专治零点累计大屏 |

> **工程建议**：写 Flink SQL 时尽量使用 **Windowing TVF**（Table-Valued Function）替代老旧的 `GROUP BY TUMBLE(...)` 语法，前者支持切片优化（Slicing Optimization），能把滑动窗口和累计窗口的内存/状态开销直接砍掉一个数量级。

```sql
-- Flink SQL Windowing TVF：每 1 分钟累计当日 0 点以来的实时支付 GMV（大促大屏神器）
SELECT
  window_start,
  window_end,
  COUNT(DISTINCT order_id) AS paid_orders,
  SUM(amount) AS gmv_amount
FROM TABLE(
  CUMULATE(
    TABLE ods_orders_clean,
    DESCRIPTOR(paid_at),
    INTERVAL '1' MINUTE,
    INTERVAL '1' DAY
  )
)
GROUP BY window_start, window_end;
```

#### 迟到数据的“三道防线”

即使设置了 10 秒乱序容忍（Watermark 偏移），线上依然会有极少数弱网用户晚 3 分钟甚至 2 小时才上报订单。Flink 设计了清晰的三层防线，避免一刀切丢弃数据：

1. **第一道防线（Watermark BoundedOutOfOrderness）**：容忍常见微乱序（如 5–15 秒），保证主结果既准又快；
2. **第二道防线（`allowedLateness` 允许迟到）**：窗口在 `WM ≥ window_end` 时**先触发一次输出，但不立刻销毁窗口状态**，而是保留一段时间（比如 5 分钟）。期间再有迟到数据抵达，就增量更新状态并**再次触发修正结果**（注意下游 Sink 必须支持 Upsert 覆盖旧窗口结果，否则同一窗口会被累加两次）；
3. **第三道防线（`sideOutputLateData` 侧输出流）**：超过 `allowedLateness` 仍姗姗来迟的极端迟到数据（比如 2 小时后出隧道上报的订单），会被分流进独立的 **Side Output** 旁路流，直接落入湖仓补偿表或告警日志，供 T+1 批任务合并修正，绝不悄无声息丢失一笔真实交易。

```java
// DataStream 三道防线标准骨架
OutputTag<OrderEvent> lateTag = new OutputTag<>("ultra-late-orders") {};

SingleOutputStreamOperator<WindowStat> result = keyedStream
    .window(TumblingEventTimeWindows.of(Time.minutes(1)))
    .allowedLateness(Time.minutes(5))
    .sideOutputLateData(lateTag)
    .aggregate(new OrderGmvAgg());

// 极度迟到的数据单独落湖补偿，不污染实时流状态，也不静默丢数
DataStream<OrderEvent> lateStream = result.getSideOutput(lateTag);
```

---

### 第 10 课 `【核心必学】` 有状态计算与状态后端：HashMapStateBackend vs RocksDB 与 State TTL 防爆指南

实时数仓里超过一半的线上 OOM 和磁盘打满事故，根源只有四个字：**状态失控**。做 `COUNT(DISTINCT user_id)`、`SUM`、`JOIN`、去重、模式匹配时，Flink 必须记住“之前来过什么”——这些记忆就是 **State（状态）**，而决定状态存在内存还是本地磁盘的组件就是 **State Backend（状态后端）**。

#### 1. 两大状态后端核心对决

| 对比维度 | HashMapStateBackend | EmbeddedRocksDBStateBackend |
| :--- | :--- | :--- |
| 状态存储介质 | TaskManager JVM 堆内存 | TaskManager **本地磁盘 + 堆外 Block Cache** |
| 读写性能 | 极快（纯 Java 对象引用读写，无序列化） | 较慢（每次读写需序列化/反序列化，可能触发磁盘 I/O） |
| 支持状态容量 | 受 JVM 堆上限限制（通常建议 ≤ 数 GB） | **可达数百 GB 甚至 TB 级（受磁盘大小限制）** |
| 增量 Checkpoint | 不支持（每次全量快照） | **原生支持增量 Checkpoint**（仅上传变更 SST 文件） |
| 典型风险 | 堆爆炸 `OutOfMemoryError`、Full GC 停顿 | 写放大、Compaction CPU 尖峰、托管内存挤爆容器 Exit 137 |
| 适用场景 | 轻量级分钟窗口聚合、小状态路由作业 | 大窗口去重、长周期 CDC 双流 Join、生产主力推荐 |

#### 2. 永远不要在生产上跑“无 TTL 的无界状态”

考虑一个经典灾难 SQL：

```sql
-- 危险反例：未设置 TTL 的双流 Regular Join！
-- 订单流和物流流的状态会从上线第一天一直保存到宇宙尽头
SELECT o.order_id, l.carrier_status
FROM ods_orders o
JOIN ods_logistics l ON o.order_id = l.order_id;
```

上线第一天很流畅，第三周状态涨到 120 GB，Checkpoint 时间从 8 秒爬升到 4 分钟，第五周某个 TaskManager 磁盘直接 100% 打爆挂机，而且重拉作业还要恢复 120 GB 垃圾状态。

**生产铁律**：
1. 双流 Join 只要存在业务时间上限（例如下单后 7 天内产生退款/物流），**优先使用带明确上下界的 Interval Join**——Flink 会自动清理窗口之外的过期状态；
2. 必须使用常规 Join、去重（Deduplication）或 `COUNT(DISTINCT)` 时，**强制配置 State TTL**（SQL 用 `table.exec.state.ttl`，DataStream 用 `StateTtlConfig`）。

```sql
-- Flink SQL 正例 A：Interval Join（物理级自动清理过期状态）
SELECT o.order_id, p.pay_channel, p.paid_at
FROM ods_orders o
INNER JOIN ods_payments p
  ON o.order_id = p.order_id
 AND p.paid_at BETWEEN o.created_at - INTERVAL '5' MINUTE
                   AND o.created_at + INTERVAL '24' HOUR;

-- Flink SQL 正例 B：必须用常规 Join / 全局去重时显式配置 TTL
SET 'table.exec.state.ttl' = '72 h';
```

```java
// DataStream 正例：RocksDB 下务必打开后台 Compaction 自动清理，防止“只标记过期不删磁盘”
StateTtlConfig ttlConfig = StateTtlConfig.newBuilder(Time.hours(72))
    .setUpdateType(StateTtlConfig.UpdateType.OnCreateAndWrite)
    .setStateVisibility(StateTtlConfig.StateVisibility.NeverReturnExpired)
    .cleanupInRocksdbCompactFilter(1000)
    .build();
```

**关键配置细节**：默认如果不加 `cleanupInRocksdbCompactFilter`，一个老用户的状态在写入后再也不被访问（读不到），那些过期字节可能会长期躺在 RocksDB 旧 SST 文件里占用磁盘！同时开启 `state.backend.incremental: true` 后，务必使用本地高速 NVMe SSD 挂载 RocksDB 数据目录，别把 RocksDB 放到共享网络盘（NFS）上自寻短见。

---

### 第 11 课 `【进阶精通】` Checkpoint 与 Savepoint：Chandy-Lamport 屏障与反压下的非对齐检查点

> 🖼️ **配图占位（P-470）**：`assets/illustrations/realtime-streaming-lakehouse-flink-iceberg-course/01-flink-watermark-window-checkpoint.webp`（16:9）—— 乱序事件流经水位线推进滑动窗口与异步快照状态机实现精准一次语义图。

Flink 能在节点随时宕机的云原生环境里保证状态不丢不重，靠的核心机制是 **Chandy-Lamport 分布式快照算法**。理解它的执行过程，你就懂了为什么 Checkpoint 超时几乎总是和反压绑在一起。

#### 1. 屏障对齐（Barrier Alignment）与异步快照

1. **注入 Barrier**：JobManager 的 Checkpoint Coordinator 周期性向所有 Source 算子发出 `Checkpoint Barrier(n)`；
2. **随流推进**：Barrier 像一道“虚拟隔板”混在普通数据流里往下游走，严格把属于快照 `n` 之前的数据与 `n+1` 的数据隔开；
3. **对齐等待（Aligned Checkpoint）**：下游算子如果有多条输入通道，先收到 `Barrier(n)` 的通道必须暂停消费后续数据（缓存在输入缓冲里），等待**所有输入通道都收到 `Barrier(n)`**；
4. **异步落盘**：对齐完成后，算子先拍一张轻量的内存/RocksDB 本地快照句柄（Sync 阶段通常毫秒级），立刻放开数据继续流动，同时由后台线程把新增 SST 文件异步上传到 S3/OSS（Async 阶段）；
5. **全局确认**：所有 Sink 算子报告快照上传完成后，JobManager 把元数据提交为一次成功的 Checkpoint。

#### 2. 反压噩梦：为什么对齐 Checkpoint 会卡死？

当作业下游发生反压时，输入通道里的排队数据像高速路大堵车一样堵得水泄不通。排在队尾的 `Barrier(n)` 根本挤不到算子面前！此时算子在等慢通道的 Barrier，慢通道却被积压数据堵死，于是 `Alignment Duration` 一路飙升直至超过 `checkpointing.timeout` 导致快照连续失败——越失败越重试，雪球越滚越大。

**破局利器：非对齐检查点（Unaligned Checkpoints）**：开启后，只要某条输入通道里发现了 `Barrier(n)`，Barrier 可以直接**插队跨越积压在缓冲区里的在途数据（In-flight Data）**立刻触发快照，同时把这些尚未处理的在途数据一并拍进 Checkpoint 文件里！代价是 Checkpoint 体积会变大、恢复时略慢，但**它彻底解除了反压对容错快照的绑架**。生产推荐折中参数 `aligned-checkpoint-timeout: 15s`——平时无反压走轻量的对齐快照，一旦超过 15 秒还没对齐就自动平滑降级为非对齐快照。

```yaml
# 生产推荐 Checkpoint 黄金组合（flink-conf.yaml）
execution.checkpointing.interval: 60s
execution.checkpointing.mode: EXACTLY_ONCE
execution.checkpointing.timeout: 10min
execution.checkpointing.min-pause: 30s
execution.checkpointing.max-concurrent-checkpoints: 1
execution.checkpointing.unaligned.enabled: true
execution.checkpointing.aligned-checkpoint-timeout: 15s
execution.checkpointing.externalized-checkpoint-retention: RETAIN_ON_CANCELLATION
state.backend.type: rocksdb
state.backend.incremental: true
```

#### 3. Checkpoint vs Savepoint：别把两者用混了

| 对比项 | Checkpoint（检查点） | Savepoint（保存点） |
| :--- | :--- | :--- |
| 触发者与目的 | Flink 系统自动周期触发，用于**故障自动恢复** | 运维/工程师手动触发，用于**版本升级、迁移、扩缩容、回溯** |
| 数据格式与便携性 | 依赖具体 State Backend（通常是 RocksDB 专有 SST，轻量增量） | 标准化统一格式（跨版本/跨后端兼容性更强，体积通常更大） |
| 生命周期 | 作业正常取消时默认清理（建议设 `RETAIN_ON_CANCELLATION`） | 永久保留，必须由人或平台显式删除 |

---

### 第 12 课 `【进阶精通】` 端到端 Exactly-Once 真相：两阶段提交（2PC）、Kafka 事务与下游幂等 Upsert

面试和方案评审里被滥用最狠的词莫过于 **“Exactly-Once（精准一次）”**。很多初学者以为在 `flink-conf.yaml` 里写了 `execution.checkpointing.mode: EXACTLY_ONCE`，下游数据库和报表就绝对不会重复收数据了——**大错特错！**

Checkpoint 只保证了 **Flink 算子内部状态** 在故障恢复时等价于每条数据只算了一次；想要做到 **Source → Flink → Sink 端到端精准一次**，三个环节缺一不可：

1. **Source 端可重放**：比如 Kafka（按 Offset 回退）或 Flink CDC（按 Binlog 位点回退）；
2. **Flink 内部状态**：开启 `EXACTLY_ONCE` Checkpoint；
3. **Sink 端必须具备事务提交或幂等写能力**。

#### 落地端到端 Exactly-Once 的两条工程路线

| 路线 | 实现原理 | 典型 Sink | 致命注意点与隐藏坑 |
| :--- | :--- | :--- | :--- |
| **路线 A：两阶段提交（2PC）** | Checkpoint 开始时 `preCommit` 开启外部事务写出临时数据；Checkpoint 全局完成后在 `notifyCheckpointComplete` 中真正 `commit` 提交事务 | Kafka 事务 Sink、**Iceberg / Paimon Sink**、HDFS/S3 文件 Sink | 下游 Kafka 消费者必须设 `isolation.level=read_committed` 才能屏蔽未提交/中止的脏事务消息；**事务超时时间必须大于 Flink Checkpoint 最大超时**。 |
| **路线 B：幂等 Upsert** | 允许故障重启时重复写入同一批数据（At-Least-Once），但下游存储凭**唯一业务主键**执行覆盖写（`ON DUPLICATE KEY UPDATE` / `MERGE`） | MySQL、PostgreSQL、Redis、StarRocks/Doris 主键模型、ClickHouse Replacing | 必须设计好确定性主键（如 `order_id` 或 `window_start + metric_key`）；警惕无界重放时乱序旧事件覆盖新状态（务必带版本号或事件时间戳比对） |

#### 深入 2PC 的经典生产事故：为什么下游消费不到，或者突然报事务超时？

在 `Flink → Kafka` 的 2PC 链路中，三个常见问题：
- **事故 1（下游没配读已提交）**：上游开了 `DeliveryGuarantee.EXACTLY_ONCE`，但下游消费者默认是 `read_uncommitted`，于是它照样把回滚掉的脏消息全吃进去了。
- **事故 2（事务超时小于停机恢复时长）**：Kafka Broker 默认 `transaction.max.timeout.ms = 15 分钟`，而 Flink `transaction.timeout.ms` 设得过短（如 1 分钟）或故障停机了 20 分钟才从 Checkpoint 恢复，结果预提交的旧事务已被 Broker 强行回收，恢复直接报 `InvalidTxnStateException / ProducerFencedException` 挂死。
- **事故 3（端到端延迟拉长）**：因为外部事务要等到整个 Checkpoint 周期结束才 `commit` 可见，如果你把 Checkpoint 设成 5 分钟，下游业务就会每隔 5 分钟才“蹦”出一批数据！**在写入 Iceberg/Paimon 时，这就是“提交间隔 = 数据新鲜度延迟”的直接权衡。**

---

### 第 13 课 `【核心必学】` Flink SQL、Temporal Join 与 Flink CDC：绕过 Kafka 直采 MySQL Binlog 入湖

过去要把 MySQL 里的业务表实时同步进数仓做宽表关联，链路冗长且易碎：`MySQL → Debezium → Kafka Connect → Kafka → Flink → Lakehouse`。每一个中间组件都意味着一套集群、一套监控、一份存储翻倍和一份故障概率。

**Flink CDC（基于 CDC 3.0 管线与连接器体系）** 的突破在于：让 Flink 作业**直接伪装成 MySQL 从库拉取 Binlog（或 PostgreSQL 逻辑复制槽），并且先通过无锁并行切片（Incremental Snapshot）快速读取全量历史表，再无缝切换到增量流**，直写 Paimon / Iceberg 湖仓。

#### 1. 什么场景适合“直连入湖”，什么场景仍需保留 Kafka？

- **适合 Flink CDC 直连入湖（绕过 Kafka）**：单业务库同步到湖仓 ODS/DWD、团队规模小不想多养一套 Kafka 集群、数据只喂给湖仓（后续下游从 Paimon Changelog 扇出消费）。
- **必须保留 Kafka 作为缓冲解耦层**：同一份业务变更要同时被 10+ 个风控、搜索、推荐、短信微服务实时消费（避免把 MySQL Binlog 读线程打爆——**严禁启动 10 个 Flink CDC 作业各自去直连同一台主 MySQL！**）。

#### 2. 实时宽表灵魂技巧：Temporal Join（时态表关联）

订单流进来时，要关联“**下单那一刻**的商品价格/类目/汇率”（而不是“今天最新改过后的价格”），就必须用 **Temporal Join（`FOR SYSTEM_TIME AS OF`）**；而如果只是查当前最新维表状态（比如按商品 ID 补商品名），通常用 **Lookup Join**（搭配 LRU 缓存降低对外部数据库的冲击）。

```sql
-- Flink SQL 实战：Flink CDC 采集 MySQL 订单与商品维表，完成时态关联后实时写入 Paimon/Iceberg
CREATE TABLE mysql_orders (
  order_id    BIGINT PRIMARY KEY NOT ENFORCED,
  sku_id      BIGINT,
  user_id     BIGINT,
  paid_amount DECIMAL(18, 2),
  order_time  TIMESTAMP(3),
  WATERMARK FOR order_time AS order_time - INTERVAL '5' SECOND
) WITH (
  'connector' = 'mysql-cdc',
  'hostname' = 'mysql-replica.internal',
  'port' = '3306',
  'username' = 'flink_cdc_ro',
  'password' = '{{ secret:mysql_cdc_pwd }}',
  'database-name' = 'ecommerce',
  'table-name' = 'orders',
  'server-id' = '5400-5404',           -- 多并发全量切片必须分配唯一 server-id 区间
  'scan.incremental.snapshot.enabled' = 'true'
);

-- Lookup Join vs Temporal Join 选型对比：
-- 下面演示基于历史版本表（Paimon/带水位线 CDC 维表）的 Temporal Join：
SELECT
  o.order_id,
  o.user_id,
  p.category_name,
  o.paid_amount,
  o.order_time
FROM mysql_orders AS o
LEFT JOIN dim_sku_versioned FOR SYSTEM_TIME AS OF o.order_time AS p
  ON o.sku_id = p.sku_id;
```

**DBA 与数据工程师联合检查清单**：
1. 务必连接 MySQL **只读备库（Replica）**，并开启 `ROW` 格式完整镜像 `binlog_row_image = FULL`；
2. 严禁多个 CDC 作业共用同一个 `server-id` 区间，否则会相互踢下线引发断流风暴；
3. 注意上游 MySQL Binlog 保留期（如 `binlog_expire_logs_seconds`），如果 Flink 作业停机超过 Binlog 保留时长，位点会过期失效，必须重新执行全量快照追数。

---

## 阶段三：开放表格式 Apache Iceberg 与 Paimon 深度实战（第 14–20 课）

### 第 14 课 `【核心必学】` Apache Iceberg 三层元数据树：Catalog → Metadata → Manifest List → Manifest → Data Files

> 🖼️ **配图占位（P-471）**：`assets/illustrations/realtime-streaming-lakehouse-flink-iceberg-course/02-lakehouse-iceberg-metadata-layers.webp`（16:9）—— 开放表格式三层元数据树支撑时间旅行、模式演进与小文件合并图。

传统 Hive 表的主要限制是把“分区目录里有哪些文件”寄托在对象存储慢吞吞的 `LIST` 调用和脆弱的 HMS（Hive Metastore）分区表上。只要一张表攒到 10 万个分区、100 万个文件，查询规划（Query Planning）光列文件就要花好几分钟，并发写还会互相踩踏。

**Apache Iceberg** 通过**不可变三层元数据树**彻底重写了游戏规则：

```text
  Catalog（原子指针 CAS：始终指向当前最新 metadata.json）
     │
     ▼
  Table Metadata File（metadata.json：Schema、Partition Spec、所有 Snapshot 列表）
     │
     ├── Snapshot S1（历史快照：支持时间旅行）
     └── Snapshot S2（当前最新快照）
            │
            ▼
       Manifest List（snap-S2.avro：列出本次快照包含哪些 Manifest 及分区值 min/max 边界）
            │
            ├── Manifest M1（dt=2026-12-27 分区统计范围）──► 裁剪跳过！
            └── Manifest M2（dt=2026-12-28 分区统计范围）──► 命中读取！
                   │
                   ▼
              Manifest File（m2.avro：精确列出每个 Data / Delete 文件的路径、行数、每列 min/max、null 计数）
                   │
                   ├── Data File 001.parquet（amount ∈ [10, 500]）──► 过滤 `amount > 1000` 直接跳过！
                   └── Data File 002.parquet（amount ∈ [200, 9900]）──► 真正读取！
```

#### 这棵元数据树带来的四大核弹级能力

1. **零 `LIST` 规划与文件级精准裁剪**：查询 `WHERE dt = '2026-12-28' AND amount > 1000` 时，引擎根本不去对象存储列目录！只顺着 Manifest List 裁剪分区、顺着 Manifest File 的**列级 Min/Max 统计信息**跳过 95% 不相关的数据文件，规划耗时从分钟级跌至百毫秒级。
2. **乐观并发控制（OCC）原子提交**：无论是 Flink 还是 Spark 写表，都先在对象存储写出全新的不可变 Parquet 文件、新 Manifest、新 Manifest List 和新 `metadata.json`，最后只向 Catalog 发起一次轻量的 **Compare-And-Swap（CAS）指针切换**！如果切换前发现别人先提交了新版本，只要改动不冲突（比如写的是不同分区），重试合并元数据即可，读取方全程**绝不会读到写了一半的脏文件**。
3. **跨引擎统一视图**：因为元数据全以开放格式（JSON + Avro）自描述地保存在对象存储里，Trino、Spark、Flink、DuckDB、StarRocks 读取的都是同一份原子快照。
4. **注意隐藏成本**：每次提交（比如 Flink 每 30 秒一次 Checkpoint）都会生成新的 Snapshot、Manifest List 和 Manifest。如果不做过期清理和 Manifest 合并（`rewrite_manifests`），元数据树自身也会慢慢变胖。

```sql
-- 实战：用 Iceberg 内置元数据表直接透视一张表的健康度（Spark / Trino 通用语法）
SELECT snapshot_id, committed_at, operation,
       summary['added-data-files'] AS added_files,
       summary['added-records']    AS added_rows
FROM lake.dwd.orders.snapshots
ORDER BY committed_at DESC
LIMIT 10;
```

---

### 第 15 课 `【核心必学】` 隐藏分区、分区演进与模式演进：不重写 1 字节历史数据完成 Schema 变更

在老 Hive 数仓时代，有两个让工程师连夜崩溃的噩梦：**改分区粒度**（比如从按天分区改按小时分区）和 **改列名/删列再加同名列**。Hive 里改一次分区等于新建一张表、停服双写、全量重写几百 TB 历史数据；而删列后重新加一个同名列，旧历史数据会静默“复活”出串列脏数据！

Apache Iceberg 把这两件事做到了极致优雅：

#### 1. 隐藏分区（Hidden Partitioning）：彻底告别用户写错分区条件

Hive 常见问题：表按字符串分区 `dt = '2026-12-28'`，分析师查询写了 `WHERE created_at >= '2026-12-28 00:00:00'`（忘了同时加 `AND dt >= '2026-12-28'`），结果触发了**百 TB 全表扫描**，产生高额扫描费用。

Iceberg 引入**分区变换函数（Partition Transform）**：建表时声明按 `days(created_at)`、`hours(created_at)`、`bucket(16, user_id)` 或 `truncate(4, region)` 隐藏分区。用户在 SQL 里**只需正常过滤原始列 `WHERE created_at >= TIMESTAMP '2026-12-28 00:00:00'`**，Iceberg 规划器会自动把条件翻译成对应的分区裁剪，**零冗余字段、零全表误扫**。

#### 2. 分区演进（Partition Evolution）：历史按月、今天起按天

业务起量了，2025 年数据量小按月分区很合适，2026 年暴增十倍需要改按天分区。在 Iceberg 里，直接执行一条 DDL：

```sql
-- 零重写！历史文件继续保留原 month(created_at) 布局，新写入自动按 days(created_at) 切分
ALTER TABLE lake.dwd.orders
REPLACE PARTITION FIELD months(created_at) WITH days(created_at);
```

Iceberg 会在 `metadata.json` 中记录多代 `Partition Spec ID`（Spec 0 按月，Spec 1 按天）。查询跨年数据时，规划器自动为老文件应用 Spec 0 规则、为新文件应用 Spec 1 规则，**不重写历史 1 字节数据**。

#### 3. 安全的模式演进（Schema Evolution）：靠唯一 Column ID，不靠列名或列位置

Iceberg 给表里的**每一个字段分配一个永不复用的全局唯一整数 `field-id`**：
- `RENAME COLUMN`（改列名）：只改 ID 对应的名称映射，历史 Parquet 零改动；
- `DROP COLUMN` + 新建同名列：旧列 ID 永远退役，新列拿到全新 ID，**历史脏数据绝对不会“借尸还魂”**；
- 安全类型加宽：`int → bigint`、`float → double`、`decimal(10,2) → decimal(18,2)` 均零重写即时生效；
- 唯一禁止的危险操作：把 `string` 强改成 `int` 等有损窄化操作会被直接拒绝。

```sql
-- 典型 Iceberg 生产建表 DDL（隐藏分区 + V2 表 + 分布防小文件 + ZSTD 压缩）
CREATE TABLE lake.dwd.orders (
  order_id    BIGINT,
  user_id     BIGINT,
  region      STRING,
  amount      DECIMAL(18, 2),
  order_ts    TIMESTAMP
) USING iceberg
PARTITIONED BY (days(order_ts), bucket(16, user_id))
TBLPROPERTIES (
  'format-version' = '2',
  'write.format.default' = 'parquet',
  'write.parquet.compression-codec' = 'zstd',
  'write.distribution-mode' = 'hash',
  'write.delete.mode' = 'merge-on-read',
  'write.update.mode' = 'merge-on-read'
);
```

---

### 第 16 课 `【进阶精通】` Copy-on-Write vs Merge-on-Read：Position Delete 与 Equality Delete 的读写权衡

在不可变对象存储上执行 `UPDATE` 或 `DELETE` 一行记录时，文件不能原地覆盖，Iceberg Format V2 提供了两种截然不同的物理策略：**写时复制（Copy-on-Write, CoW）** 和 **读时合并（Merge-on-Read, MoR）**。选错了模式，要么写入端被 IO 放大打爆，要么查询端被海量删除文件拖死。

| 维度 | Copy-on-Write（CoW） | Merge-on-Read（MoR） |
| :--- | :--- | :--- |
| 物理动作 | 只要改某文件里的 **1 行**，就重写整个 256 MB Parquet 文件并生成新版本 | 不重写原数据文件！只追加一个体积很小的 **Delete File（删除标记文件）** |
| 写入速度 / 写放大 | 慢、写放大极高（不适合高频流式 Upsert） | **极快、写放大极低**（Flink CDC 秒级入湖标配） |
| 查询读取性能 | **极快**（直接顺序扫基础 Parquet，无合并开销） | 较慢（引擎读取时必须现场用 Delete 文件过滤掉被删/被更新的旧行） |
| 运维依赖 | 低（主要是常规快照过期） | **高（必须有定期异步 Compaction 把 Delete 合并回基础文件）** |
| 典型适用场景 | 批处理每日一次 GDPR 删除、宽表低频修正、读多写极少 | Flink 流式 CDC 实时 Upsert、分钟级更新维表 |

#### MoR 里的两种 Delete File：Position Delete vs Equality Delete

这是进阶面试和线上调优的必考点！MoR 写删除标记时有两种格式：

1. **Position Delete（位置删除）**：精确记录 `(file_path, pos)`——“某个 Parquet 文件里的第 10428 行已失效”。读取时引擎做一次极轻量的位图/行号跳读即可，**性能损耗很小**；但写入端必须**提前知道旧行在哪个文件第几行**（Spark `MERGE INTO` / `DELETE` 能做到，纯无状态流写做不到）。
2. **Equality Delete（等值删除）**：只记录“业务主键 `order_id = 987654` 被删除/覆盖了”。写入端（如 Flink 流式 Upsert Sink）**不需要回查历史文件**，写速度飞快！**但代价是读放大灾难**：所有后续读取该分区的查询，都必须把当前及之后产生的所有 Equality Delete 文件加载到内存哈希表里，逐行比对过滤！

**实战规则**：
- 如果你用 Flink 持续往 Iceberg MoR 表高频 Upsert，**绝对不能放任不管**！只要 Equality Delete 积累到数千个，Trino/Spark 查询该表可能会从 2 秒恶化到 5 分钟甚至 OOM。
- 必须配套 **异步 Compaction 作业** 把 Equality Delete 定期吸收进基础 Parquet；或者对于**超高速主键更新（每秒上万次）的实时 ODS/DWD 层，直接切换使用第 18 课的 Apache Paimon**。

---

### 第 17 课 `【核心必学】` 时间旅行（Time Travel）、快照回滚与 WAP（Write-Audit-Publish）零脏数据发布

把表做成不可变快照树之后，数据工程迎来了一个过去想都不敢想的超能力：**像 Git 管理代码一样管理你的数据表！**

#### 1. Time Travel（时间旅行）与一秒事故回滚

假设今天凌晨 3 点一个错误的批任务把 `dwd.orders` 当月金额全部算成了 `0`，早间发现异常。传统数仓只能哭着重跑全链 4 小时；在 Iceberg 里，你只需要查一下凌晨 2 点的 `snapshot_id`，**1 秒钟完成原子指针回滚**：

```sql
-- 1) 时间旅行：直接对比昨天 23:55 的历史快照与当前快照，精确查出哪些订单被改坏
SELECT * FROM lake.dwd.orders
FOR SYSTEM_TIME AS OF TIMESTAMP '2026-12-27 23:55:00'
LIMIT 20;

-- 按快照 ID 查询
SELECT COUNT(*), SUM(amount) FROM lake.dwd.orders VERSION AS OF 748392019283746;

-- 2) 灾难止血：1 秒原子回滚表指针到事故前快照（零数据拷贝！）
CALL lake.system.rollback_to_snapshot('dwd.orders', 748392019283746);
```

注意：**回滚不是删除物理文件，而只是把 Catalog 指针拨回旧快照。** 只要在 `expire_snapshots` 保留窗口内（生产建议热表至少保留 3–7 天快照，但要权衡存储成本与 GDPR 物理删除合规），任何逻辑误操作都能秒级自愈。

#### 2. WAP（Write-Audit-Publish）：零脏数据发布的工业级模式

比“出事后 1 秒回滚”更高明的是**“脏数据根本不让用户看见”**！这就是 Netflix 发明的 **WAP 模式**（现已原生融入 Iceberg 分支/标签功能 `Branch & Tag`）：

1. **Write（写入隔离分支）**：ETL / dbt 作业先把今天算好的数据写进表的临时分支（例如 `audit_20261228`），此时**线上主分支 `main` 的用户完全看不到这批新数据**；
2. **Audit（质量审计校验）**：在该隔离分支上执行自动化断言——总行数环比波动是否 ≤ 20%？主键是否 100% 唯一？支付金额是否有负数或异常空值率？
3. **Publish（原子发布 / 失败丢弃）**：
   - 所有断言通过 → 调用 `fast_forward` 将 `main` 分支原子快进到 `audit_20261228`，零拷贝秒级发布。
   - 任何断言失败 → 直接报警并丢弃该分支，**线上看板稳如泰山，一粒脏数据都漏不出去**！

```sql
-- Iceberg 分支级 WAP 标准操作示例
ALTER TABLE lake.dws.daily_gmv CREATE BRANCH audit_20261228;
INSERT INTO lake.dws.daily_gmv.branch_audit_20261228 SELECT ...;

-- 审计校验通过后，原子发布到 main 分支（失败则不执行此句并告警）
CALL lake.system.fast_forward('dws.daily_gmv', 'main', 'audit_20261228');
ALTER TABLE lake.dws.daily_gmv DROP BRANCH audit_20261228;
```

---

### 第 18 课 `【进阶精通】` Apache Paimon LSM-Tree 流式湖仓：主键表、部分更新与 Changelog 产出机制

如果说 Iceberg 是“为大规模分析读取和跨引擎共享而生的王者”，那么 **Apache Paimon**（源自 Flink Table Store）就是为了解决 Iceberg 最疼的那根刺——**高频流式 CDC 更新与实时数仓全链路 Changelog**——而诞生的 LSM-Tree 流式湖仓！

#### 1. 为什么 LSM-Tree 适合高频 Upsert？

Paimon 在每个分区下的每个 **Bucket（分桶）** 内，维护了一棵存储在对象存储上的 **LSM-Tree（Log-Structured Merge Tree）**：
- 新到达的 Upsert/Delete 数据先按主键在内存排序，在 Checkpoint 时刷写成有序的 **Level 0（L0）** 数据文件（写入极快，零随机查历史文件）；
- 后台异步 **Compaction** 像拉链归并一样将有序文件逐层合并到 L1 → L2 → … → 高层大文件，并在归并过程中自然完成同主键去重、删除消除与最新值覆盖；
- 读取时只需按主键做有序多路归并，**完全不需要维护庞大的 Equality Delete 哈希表！**

#### 2. 两大业务杀手级能力：Partial Update 与 Changelog Producer

**① Partial Update（部分更新拼宽表）**：在电商宽表场景，一笔订单的金额来自订单流、物流状态来自物流流、退款金额来自售后流。传统做法必须用 Flink 维护巨大的三流 Join RocksDB 状态；在 Paimon 里，只需要建一张主键表开启 `'merge-engine' = 'partial-update'`，三条独立流各自只写自己负责的那几列，**零 RocksDB 跨流 Join 状态爆炸，直接由 Paimon 在湖仓存储层无痛拼出大宽表！**

**② Changelog Producer（把更新自动变回下游可消费的完整变更流）**：开启后，下游 Flink 或 StarRocks 不仅能查最新快照，还能像读 Kafka 一样实时订阅该表的完整 `+I / -U / +U / -D` 变更流：

| `changelog-producer` 模式 | 原理 | 延迟与成本 | 推荐场景 |
| :--- | :--- | :--- | :--- |
| `none`（默认） | 不额外产出完整 `-U/+U` 前镜像 | 写开销最低 | 只供批查/点查的终端表 |
| `input` | 直接透传上游 CDC 已有完整 Changelog | 零额外查询开销 | 上游本身就是 Flink CDC（如 MySQL Binlog） |
| `lookup` | 在 Checkpoint 时异步查一次本地索引补全旧值 | **延迟秒级至分钟级（性能极佳）** | 经部分更新或去重后仍需往下游推实时流的 DWD 表 |
| `full-compaction` | 等全量 Compaction 完成才产出变化 | 写入省资源，但延迟较高（几分钟到小时） | 分钟/小时级下游同步或低频汇总表 |

```sql
-- Flink SQL：创建 Paimon 实时宽表（部分更新 + lookup 产出完整 Changelog）
CREATE TABLE paimon_catalog.dwd.order_wide (
  order_id       BIGINT PRIMARY KEY NOT ENFORCED,
  user_id        BIGINT,
  paid_amount    DECIMAL(18, 2),
  refund_amount  DECIMAL(18, 2),
  ship_status    STRING,
  dt             STRING
) PARTITIONED BY (dt) WITH (
  'bucket' = '8',
  'merge-engine' = 'partial-update',
  'changelog-producer' = 'lookup',
  'partial-update.ignore-delete' = 'true',
  'snapshot.time-retained' = '24 h'
);
```

---

### 第 19 课 `【核心必学】` 小文件治理与表维护四件套：Compaction、快照过期、孤儿文件清理与 Z-Order 聚类

**小文件爆炸（Small File Problem）是湖仓一体上线半年后查询性能雪崩 10× 的头号元凶！** 回到第 1 课交互实验室就能算出真相：假设 16 个 Flink 并发任务每 30 秒提交一次 Checkpoint，每天就会写出 `16 × 2880 = 46,080` 个几百 KB 到几 MB 的微小 Parquet 文件！主要后果：
- 对象存储按请求次数计费的 `GET / HEAD` API 账单暴涨；
- 元数据 Manifest 列表迅速肿胀，单次查询规划耗时从 0.2 秒飙到 30 秒；
- Parquet 的列式字典编码和压缩率在小文件里彻底失效，存储体积虚胖 2–3 倍。

#### 预防小文件（写入端源头治理）

1. **分布模式调优**：Iceberg Flink Sink 默认可能是 `none`（随机散写导致每个 Task 都往所有分区开小文件）。高基数分区务必设置 `'write.distribution-mode' = 'hash'`（按分区键先 Shuffle 再写），直接把文件数砍掉一个数量级。
2. **合理拉长 Checkpoint**：面向分析的 ODS/DWD 湖表，没必要开 10 秒 Checkpoint，设成 **60–300 秒** 既保住新鲜度又大幅减少文件碎片。

#### 湖仓表维护“四件套”（必须进 Airflow / 调度定时跑！）

光防不够，只要有流写和更新，就必须定期运行四件套维护任务（类似 PostgreSQL 的 `VACUUM / ANALYZE`）：

```sql
-- 1) Rewrite Data Files（合并小文件 + 顺便按高频过滤列做 Sort / Z-Order 聚类，目标 256MB）
CALL lake.system.rewrite_data_files(
  table => 'dwd.orders',
  strategy => 'sort',
  sort_order => 'zorder(region, user_id)',
  where => 'order_ts >= current_date() - interval 2 days',
  options => map('target-file-size-bytes', '268435456', 'rewrite-all', 'false')
);

-- 2) Rewrite Manifests（合并膨胀的元数据清单文件，加速 Query Planning）
CALL lake.system.rewrite_manifests('dwd.orders');

-- 3) Expire Snapshots（清理过期的历史快照指针；注意必须保留足够窗口给正在运行的长查询和回滚！）
CALL lake.system.expire_snapshots(
  table => 'dwd.orders',
  older_than => TIMESTAMP '2026-12-21 00:00:00',
  retain_last => 10
);

-- 4) Remove Orphan Files（清理作业崩溃遗留的“无人引用”孤儿物理文件，严禁设得太短以免误删在途写入！）
CALL lake.system.remove_orphan_files(
  table => 'dwd.orders',
  older_than => TIMESTAMP '2026-12-25 00:00:00'
);
```

> **高危红线警示**：`remove_orphan_files` 默认的保留安全窗口是 **3 天**，绝对不要手抖改成 “10 分钟前”！否则可能会把另一个正在写入但尚未提交 Catalog 指针的并发 Flink/Spark 作业的半成品文件当成孤儿直接删除，造成元数据悬空表损坏！

---

### 第 20 课 `【核心必学】` 多引擎无缝互通实战：Flink 写入 → Trino / Spark / DuckDB / StarRocks / ClickHouse 直读

开放表格式真正的威力，在于免去“为了跑不同查询，把同一份数据复制 5 份同步到 5 个存储里”的噩梦。在统一 REST Catalog + Apache Iceberg 之上，一套数据文件可以同时被不同特长的引擎按需零拷贝直读：

| 引擎 | 最擅长干什么 | 读取/写入 Iceberg 典型定位 | 注意事项 |
| :--- | :--- | :--- | :--- |
| **Apache Flink** | 低延迟有状态流处理、CDC 实时入湖 | 主力流式写入端（定期 Checkpoint 提交快照） | 控制 `write.distribution-mode` 防小文件 |
| **Apache Spark** | TB/PB 级离线 ETL、重算、表维护 | 批处理主引擎 + 定时执行 `rewrite_data_files` / 过期清理 | 善用 AQE 自适应 Shuffle 与分片并发 |
| **Trino** | 跨源联邦查询、高并发即席 BI 分析 | 分析师 / Superset / Tableau 统一 SQL 查询网关 | 关注 Equality Delete 数量与 Coordinator 内存 |
| **StarRocks / Doris** | 亚秒级多维聚合大屏、高并发客户看板 | 通过 External Catalog 直查湖仓或物化视图热加速 | 热数据可开启本地 Data Cache 消除 S3 延迟 |
| **ClickHouse** | 超高压缩比时序与宽表明细极速点查 | 通过 Iceberg 表引擎/外部表按需查询冷热湖表 | 适合只读大扫与冷热分层联动 |
| **DuckDB** | 单机/轻量 Lambda / Notebook 极速探查 | 工程师本地调试、中小数据集直接免集群跑 dbt/SQL | 通过 `iceberg` 扩展 + `httpfs` 几秒跑完百万行验证 |

#### 跨引擎互通极简实战示例

```sql
-- 1) 在 DuckDB 中本地零集群直读 S3 上的 Iceberg 表做即席探索
INSTALL iceberg; LOAD iceberg;
INSTALL httpfs;  LOAD httpfs;
SELECT date_trunc('hour', order_ts) AS hr, SUM(amount) AS gmv
FROM iceberg_scan('s3://my-lake/dwd/orders', allow_moved_paths = true)
WHERE order_ts >= TIMESTAMP '2026-12-28 00:00:00'
GROUP BY 1 ORDER BY 1;

-- 2) 在 StarRocks 中挂载统一 REST Catalog，亚秒级加速查询同一张 Iceberg 表
CREATE EXTERNAL CATALOG iceberg_prod
PROPERTIES (
  "type" = "iceberg",
  "iceberg.catalog.type" = "rest",
  "iceberg.catalog.uri" = "https://polaris.internal/api/catalog",
  "iceberg.catalog.warehouse" = "prod_wh"
);
SELECT region, COUNT(*) FROM iceberg_prod.dwd.orders GROUP BY region;
```

**跨引擎互通 3 项注意**：① 确保所有引擎读写的是同一份 **Iceberg Format Version（推荐 V2）** 与相同的 **时间戳时区语义（统一存 UTC `timestamptz`）**；② 压缩算法首选通用度最高的 **`zstd`**；③ 不要在多个引擎上同时对同一个热点分区并发做破坏性写操作（如 Compaction 与批 `INSERT OVERWRITE` 撞车），统一把维护调度集中在 Spark/管控侧。

---

## 阶段四：dbt 工程化建模、数据契约、质量观测与 FinOps（第 21–26 课）

### 第 21 课 `【核心必学】` dbt 转换工程化实战：Staging → Intermediate → Marts、Jinja 宏与增量策略

数据已经通过 Flink / CDC 稳定落进了 Iceberg 或 Paimon 湖仓，下一步就是把杂乱的原始表（ODS）加工成业务可直接消费的事实表、维度表和宽表（DWD / DWS / ADS）。过去很多团队维护几百个散落在 Airflow 或定时脚本里的 `INSERT INTO` SQL，结果复制粘贴满天飞、依赖关系全靠脑记、改一个字段全链雪崩。

**dbt（Data Build Tool）** 把软件工程的最佳实践——**模块化 `ref()` 依赖 DAG、Git 版本控制、PR Code Review、自动化测试与文档血缘**——彻底带进了 SQL 数据建模。

#### 1. 经典三层工程目录规范

```text
models/
├── staging/         # stg_：与源表 1:1 映射，仅做重命名、类型强转、时区统一、去测试脏数据（建议 View）
│   └── stg_orders.sql
├── intermediate/    # int_：复杂中间业务关联、状态机归并、幂等去重逻辑（建议 Ephemeral / View）
│   └── int_orders_with_refunds.sql
└── marts/           # fct_ / dim_：面向业务域与 BI 的稳定星型模型事实表与维表（建议 Incremental / Table）
    └── fct_orders.sql
```

#### 2. Jinja 宏与增量策略（`merge` vs `insert_overwrite`）

当事实表攒到百亿行后，每天全量重算成本过高，必须切为 **Incremental（增量物化）**。不同底层引擎与表格式下，需合理选择增量策略：

| `incremental_strategy` | 物理行为 | 幂等性 | 适用场景 |
| :--- | :--- | :--- | :--- |
| `append` | 只往表里追加新行 | **不幂等**（重跑会重复） | 仅适合绝对不重跑的不可变原始日志 |
| `merge` | 按 `unique_key` 执行 Iceberg/Delta `MERGE INTO` | 幂等（支持迟到更新行） | 订单状态会变更、需要修补历史单行的事实表 |
| `insert_overwrite` | 按时间分区整块原子覆盖重写 | **强幂等、成本极低** | 日/小时分区清晰、只回溯最近 1–3 天分区的宽表 |

```sql
-- models/marts/fct_orders.sql：Iceberg + Spark/Trino 生产级增量合并模板
{{ config(
    materialized = 'incremental',
    unique_key = 'order_id',
    incremental_strategy = 'merge',
    table_type = 'iceberg',
    partition_by = ['order_date'],
    on_schema_change = 'append_new_columns'
) }}

WITH staged AS (
    SELECT * FROM {{ ref('int_orders_with_refunds') }}
    {% if is_incremental() %}
      -- 故意多回看 3 天，兜住迟到订单与售后退款状态修正！
      WHERE updated_at >= (SELECT MAX(updated_at) - INTERVAL 3 DAY FROM {{ this }})
    {% endif %}
)
SELECT
    order_id,
    user_id,
    order_date,
    {{ cents_to_yuan('gross_cents') }} AS gross_amount,
    {{ cents_to_yuan('refund_cents') }} AS refund_amount,
    updated_at
FROM staged
```

> **核心秘籍**：增量逻辑里**不要写 `WHERE updated_at > (SELECT MAX(updated_at) FROM {{ this }})`** 这种严丝合缝的边界——只要有一条业务记录晚到 2 秒，它就永久漏掉了！永远加一段**重叠回看窗口（Lookback Window，如 1–3 天）**配合幂等 `merge` 或 `insert_overwrite`，既不漏数又支持任意重跑。

---

### 第 22 课 `【核心必学】` dbt 测试断言、模型契约（Contract）、新鲜度与 Exposure 依赖血缘图

如果一个数仓模型没有自动测试、没有新鲜度告警、也没有下游消费清单，那你每次改 SQL 都是在“蒙眼走钢丝”。dbt 在 YAML 里内置了四类轻量校验机制：

1. **Generic & Singular Tests（数据断言）**：检查主键 `unique` / `not_null`、枚举值 `accepted_values`、外键引用 `relationships`；也可以在 `tests/` 目录下写任意自定义业务不变量 SQL（只要返回 > 0 行即判失败！比如“净支付金额不得为负”）。
2. **Model Contract（模型契约强约束）**：在 `marts` 共享表开启 `contract: { enforced: true }`，只要 SQL 查询输出少了一列、多了一列或数据类型从 `bigint` 飘成了 `string`，**dbt 会在构建前直接拒绝执行，绝不把破坏性变更发布到生产！**
3. **Source Freshness（源表新鲜度监控）**：用 `dbt source freshness` 检查上游 Flink/CDC 入湖表是不是偷偷断流了——比如 `orders` 表超过 30 分钟没新数据就发 Warning，超过 2 小时就发 Error 报警，先于业务方发现断流。
4. **Exposures（下游消费暴露与血缘闭环）**：显式声明哪张看板、哪个机器学习特征或哪个财务接口依赖了 `fct_orders`。以后你想下线或重构一张表时，跑一眼血缘图就立刻知道会炸掉哪几个业务团队的看板。

```yaml
# models/marts/schema.yml：四道安全网合一的生产模板
version: 2

sources:
  - name: lake_ods
    schema: ods
    freshness:
      warn_after: { count: 30, period: minute }
      error_after: { count: 2, period: hour }
    loaded_at_field: _ingest_ts
    tables:
      - name: orders_raw

models:
  - name: fct_orders
    description: "已清洗并与售后归并的核心订单事实表（粒度：每笔订单一行）"
    config:
      contract:
        enforced: true
    columns:
      - name: order_id
        data_type: bigint
        constraints:
          - type: not_null
        data_tests:
          - unique
          - not_null
      - name: order_status
        data_type: string
        data_tests:
          - accepted_values:
              values: ['paid', 'shipped', 'completed', 'refunded', 'cancelled']
      - name: user_id
        data_type: bigint
        data_tests:
          - relationships:
              to: ref('dim_users')
              field: user_id

exposures:
  - name: executive_gmv_dashboard
    type: dashboard
    maturity: high
    depends_on:
      - ref('fct_orders')
    owner:
      name: BI Analytics Team
      email: bi-oncall@company.example
```

**工程纪律**：把 `dbt build --select state:modified+` 接进 GitHub Actions / GitLab CI——每次提 PR 时，先用独立沙箱 Schema 跑通被改动的模型及所有下游依赖测试，**测试全绿才允许合并主干！**

---

### 第 23 课 `【核心必学】` 数据契约（Data Contract）：阻止后端静默改列名 / 删列的协作防火墙

每一个干过数据工程的人，都经历过那种令人血压飙升的周一早上：全公司经营看板全部飘红，查了两个小时发现——**业务后端发版时，顺手把订单表里的 `pay_amt` 改名成了 `paid_amount_cents`，而且没通知数据团队！**

问题的本质不是某个人粗心，而是**把业务数据库的内部实现细节当成了没有版本契约的“隐式接口”**。后端写 REST API 都知道用 OpenAPI/Protobuf 严格定义字段、不随便破坏兼容性；数据生产者向数仓输出 CDC / 事件流时，也必须遵守 **数据契约（Data Contract）**！

#### 一份可执行的 Data Contract YAML 规范长什么样？

契约不是写在 Confluence 里没人看的 Word 文档，而是**跟着上游服务代码一起进 Git 仓库、能在 CI 里自动化校验的机器可读规范**（参考 Open Data Contract Standard / ODCS 思想）：

```yaml
# contracts/orders_paid_v1.datacontract.yaml
dataContractSpecification: 1.1.0
id: ecommerce.orders.paid.v1
info:
  title: 订单支付核心事件流
  version: 1.2.0
  owner: order-core-team
  slack: "#order-data-alerts"

models:
  orders_paid:
    type: event
    fields:
      order_id:
        type: bigint
        required: true
        unique: true
      paid_amount_cents:
        type: bigint
        required: true
        minimum: 0
        description: "实际支付金额（单位：分），严禁改用元或浮点数！"
      currency:
        type: string
        required: true
        enum: ["CNY", "USD", "EUR"]
      paid_at:
        type: timestamp
        required: true
        description: "UTC 事件时间"

servicelevels:
  availability: 99.9%
  freshness:
    threshold: 60s
    timestampField: paid_at
  breakingChangePolicy: "废弃字段须双写兼容至少 30 天，严禁直接删列或改单位"
```

#### 如何让契约真正“长出牙齿”而不是沦为废纸？

1. **Schema Registry + 兼容性校验**：通过 Kafka / REST Schema Registry 开启 `BACKWARD_TRANSITIVE` 兼容模式，任何删必填列、改类型的生产写入直接在生产者端被拒；
2. **CI 自动 Schema Diff 拦截**：在业务服务数据库 Migration PR 里挂一个轻量的检查脚本——如果某个被标记为 `contracted` 的表出现了 `DROP COLUMN` / `RENAME COLUMN` / `ALTER TYPE`，自动标记必须由 Data Owner 审批；
3. **语义变更也归契约管**：最阴险的不是报错，而是**不报错但意思变了**（比如金额单位从“元”改成“分”，列名类型完全没变！）。务必在契约里写清单位与值域范围（`minimum` / `maximum` / `enum`），并配合下一课的数据质量分布告警捕获。

---

### 第 24 课 `【核心必学】` 数据质量与可观测性：Great Expectations / Soda / Elementary 与断路器阻断

> 🖼️ **配图占位（P-472）**：`assets/illustrations/realtime-streaming-lakehouse-flink-iceberg-course/03-dbt-lineage-data-quality-sla.webp`（16:9）—— 批流数仓依赖血缘网、自动化数据质量断言盾牌与新鲜度告警闭环图。

静态测试（`not_null`、`unique`）能抓已知规则错误，但抓不住**未知异常**——比如今天上游支付渠道 SDK 发版漏报了苹果内购，导致总体订单量暴跌 35%，每一行数据都“非空且合法”，却是一场重大数据事故！

**数据可观测性（Data Observability）** 把后端 APM 的思路搬进了数仓，核心盯住 **五大黄金支柱**：

| 支柱 | 核心观测问题 | 典型异常信号示例 |
| :--- | :--- | :--- |
| **Freshness（新鲜度）** | 数据按时到了吗？ | `dwd.orders` 平时每 5 分钟更新一次，今天已停滞 40 分钟 |
| **Volume（数据量）** | 行数符合周期基线吗？ | 周一早 9 点通常 120 万行/小时，今天只有 32 万行 |
| **Schema（模式变更）** | 列结构偷偷变了吗？ | 突然多出未知字段、或某核心列类型从 bigint 变 string |
| **Distribution（分布漂移）** | 空值率/均值/枚举占比歪了吗？ | `coupon_id` 空值率从 60% 飙到 100%；订单客单价均值翻了 100 倍 |
| **Lineage（血缘影响面）** | 出事会波及谁？ | 上游一张 ODS 异常，立刻标出下游 6 张核心看板与 2 个风控模型 |

#### 主流开源工具怎么选？

- **Elementary（dbt 原生最强搭档）**：直接以 dbt package 形式装进你的 dbt 项目，零额外侵入地收集每次运行与测试结果，自带基于历史基线的 **Volume / Freshness / Schema 异常检测**与可视化告警报告。
- **Soda（YAML 宣言式极简质检）**：用简洁的 SodaCL YAML 写检查项，适合同时横跨 Spark、Trino、Iceberg、PostgreSQL 等多引擎统一巡检。
- **Great Expectations（Python 可编程重装武器）**：生态最全、自定义规则能力最强，适合 Python 数据工程团队或机器学习特征入模前的复杂分布校验。

#### 必须把质检接入“断路器（Circuit Breaker）”模式

只发报警不阻断发布，等于“看到着火了还在往火里泼油”。结合第 17 课的 WAP，把 **Soda / Elementary / dbt test** 放到发布闸门前：

```yaml
# SodaCL 数据质量断路器检查示例（checks/fct_orders.yml）
checks for fct_orders:
  - row_count > 0
  - missing_count(order_id) = 0
  - duplicate_count(order_id) = 0
  - freshness(updated_at) < 2h
  - invalid_count(gross_amount) = 0:
      valid min: 0
      valid max: 10000000
  - anomaly score for row_count < default
```

一旦任何阻断级（Severity: `error`）检查失败：**立即熔断下游发布（不快进 Iceberg `main` 分支、不刷新 BI 缓存、不触发模型重训）**，同时携带血缘影响清单推送告警到值班群。

---

### 第 25 课 `【核心必学】` 数据目录、血缘治理与合规删除：OpenLineage / DataHub 与 Iceberg GDPR/PIPL 被遗忘权

当湖仓表从 50 张长到 5000 张后，企业马上会陷入“数据沼泽”——新人找不到权威 GMV 表是哪张、字段口径全靠找老员工私聊、更致命的是**一旦法务转来一条用户的 GDPR /《个人信息保护法》（PIPL）“被遗忘权”删除工单，没人知道这个人的手机号被同步到了哪 17 张派生表里！**

#### 1. 自动元数据目录与列级血缘（OpenLineage + DataHub / OpenMetadata）

人工维护 Excel 数据字典 100% 会腐烂。现代治理靠**运行期自动上报**：
- **OpenLineage**（事实标准协议）：直接在 Flink、Spark、Airflow、dbt、Trino 插件里开启 OpenLineage 采集，每次任务运行自动上报“我读了哪几张表的哪些列 → 写了哪张表 → 耗时和行数多少”；
- **DataHub / OpenMetadata**：接收血缘与元数据，统一展示搜索门户、表负责人（Owner）、质量红绿灯和 **PII 敏感标签（如 `pii.phone`、`pii.id_card`、`pii.email`）**——而且标签可以沿血缘自动向下游派生表传播。

#### 2. 不可变湖仓里的合规“被遗忘权”删除全流程（GDPR / PIPL）

在传统 MySQL 里 `DELETE FROM users WHERE user_id = 123` 就完事了；但在 **Iceberg 不可变对象存储** 上，单纯执行一句 `DELETE` 是**不合规的**——因为 MoR 只写了 Delete 文件、老的 Parquet 文件和历史时间旅行快照里**依然明文躺着这个用户的手机号！**

真正经得起隐私合规审计的删除闭环必须包含以下四步：

```sql
-- 步骤 1：通过 DataHub/OpenLineage 按 PII 标签定位全部含该 user_id 的湖仓表
-- 步骤 2：对目标表执行物理删除（高敏感 PII 表推荐直接启用 CoW 或删除后强制 Rewrite）
DELETE FROM lake.dwd.user_profile WHERE user_id = 90817263;
DELETE FROM lake.ods.user_events  WHERE user_id = 90817263;

-- 步骤 3：强制重写含删除标记的历史 Parquet 数据文件，将明文物理抹除
CALL lake.system.rewrite_data_files(
  table => 'dwd.user_profile',
  options => map('rewrite-all', 'true', 'delete-file-threshold', '1')
);

-- 步骤 4：将包含旧快照的指针立即过期，并清理孤儿物理文件（合规窗口内彻底销毁！）
CALL lake.system.expire_snapshots(
  table => 'dwd.user_profile',
  older_than => TIMESTAMP '2026-12-28 23:59:59',
  retain_last => 1
);
CALL lake.system.remove_orphan_files(
  table => 'dwd.user_profile',
  older_than => TIMESTAMP '2026-12-28 23:59:59'
);
```

> **架构级终极减负技巧（Crypto-Shredding 加密碎纸）**：对于必须长期保留历史快照用于审计或 ML 复现的超大湖表，给每个用户分配独立 KMS 加密密钥加密 PII 字段。收到删除请求时，只需**销毁该用户的 KMS 主密钥**，所有历史快照和冷备份里的 PII 随即变为不可解密的密文——既不破坏历史分析快照，又实现秒级物理合规删除。

---

### 第 26 课 `【进阶精通】` 湖仓权限管控与计算 FinOps：行列级脱敏、分区裁剪、冷热分层与 Spot 实例省钱

湖仓一体最容易失控的两个地方，一个是**数据越权裸奔**，另一个是**云账单悄无声息翻倍**。把安全治理和 FinOps 成本护栏当作代码一样固化进平台，是资深工程师和普通开发者的分水岭。

#### 1. 统一权限管控与行列级脱敏（告别“给桶读权限就算授权”）

- **禁止直接给分析师发 S3/OSS Bucket 长期 AK/SK！** 一旦发了桶权限，表级、列级和行级权限全部失效。
- **正确姿势**：通过 **REST Catalog（Apache Polaris / Unity Catalog）的 Credential Vending（短期临时凭证下发）** 或查询引擎前置代理（Trino + Ranger / Lake Formation）统一执行 RBAC/ABAC：
  - **列级掩码（Column Masking）**：普通运营查 `user_phone` 自动返回 `138****5678`，仅受控客服角色且留审计日志时可查看明文；
  - **行级过滤（Row-Level Filtering）**：华东区经理查询同一张 `fct_orders` 表，引擎自动注入 `WHERE region = 'east'`，无需为每个大区复制维护物理子表。

#### 2. 湖仓 FinOps 省钱五斧（实测通常立降 40%–70% 账单）

| 成本黑洞 | 症状表现 | 精准治本动作 | 预期收益 |
| :--- | :--- | :--- | :--- |
| **无边界全表扫描** | 某BI图表忘了带时间条件，每天扫 50 TB | 开启隐藏分区 + 引擎层强制拒绝无分区谓词查询 / 单查询扫描字节配额上限 | 计算账单立降 30%–60% |
| **小文件 API 账单风暴** | S3 `GET/LIST` 费用甚至超过存储本体费用 | 定时 `rewrite_data_files` 合至 256–512 MB + 开启 `zstd` 压缩 | 存储降 40%，API 费降 80%+ |
| **全量永久放标准存储** | 3 年前的冷历史表依然躺在最贵 S3 Standard | 配置对象存储生命周期策略：30 天转低频（IA），180 天转归档（Glacier / OSS Archive），同步用 `expire_snapshots` 清除废快照 | 存储成本立降 50%–75% |
| **离线作业用按量机型** | 凌晨跑 Spark Compaction 与 dbt 全量用 On-Demand | 无状态批作业 / Compaction 集群全面切换 **Spot / 抢占式实例**（配合容错重试） | 批算力费用立降 60%–80% |
| **无效常驻大 Flink 作业** | 业务凌晨低谷仍跑着峰值 32 槽规格 | 启用 **Flink Kubernetes Operator Adaptive Autoscaler** 按实际吞吐与反压自动弹性扩缩容 | 流算力费用降 30%–50% |

**FinOps 黄金指标**：每月不要只看总账单，要给每个业务域打上存储/计算 Tag，跟踪两个单位经济指标——**每 TB 活跃热数据月度存储+维护成本**，以及**每百万次查询扫描成本**。任何突然翘头的曲线，第一时间就能抓出那条没写分区条件的“刺客 SQL”。

---

## 阶段五：性能调优、零停机升级、对账毕业项目与架构师面试（第 27–32 课）

### 第 27 课 `【进阶精通】` Flink 反压与数据倾斜刑侦：FlameGraph、Hot-Key 加盐、两阶段聚合与 RocksDB I/O 排障

半夜告警“实时 GMV 延迟飙升到 25 分钟”，打开 Flink WebUI 一片刺眼的红——先别慌着盲目成倍调高并行度！**如果是数据倾斜（Hot Key），你把并行度从 16 加到 128，还是只有那 1 个倒霉的 Task 在以一己之力扛住 80% 的流量，其余 127 个 Task 处于空闲等待。**

#### 1. 反压刑侦四步定位法

1. **找源头节点**：沿着 DAG 从右（Sink）往左（Source）看，**最下游那个自身处于 `Busy` 高位（≥ 90%）、且它把上游顶进 `BackPressured`（红色）但自身并未被反压的算子**，就是真正的病灶。
2. **查数据分布（判倾斜）**：点开该算子的 **Subtasks** 列表，对比 `Records Received` 与 `Bytes Received`——如果 Subtask #3 收到了 5000 万条，其他 Subtask 只有 30 万条，100% 是数据倾斜（常见凶手：`user_id = 0` 未登录占位符、`null` 键、大促头部直播间/爆款 SKU）。
3. **抓火焰图（FlameGraph）**：直接在 Flink WebUI 打开该慢算子的 FlameGraph（先看 `On-CPU`，再看 `Off-CPU`）：
   - `On-CPU` 扎堆在正则/JSON 反序列化 → 换高效二进制格式或简化解析；
   - `On-CPU` 扎堆在 RocksDB 序列化/压缩 → 调大 `write-buffer`、开启 Block Cache 或换轻量状态结构；
   - `Off-CPU` 扎堆在 Socket / HTTP / JDBC 等待 → 外部维表同步 RPC 卡死，立刻改 Async I/O 或加本地 LRU 缓存。
4. **看 RocksDB 指标**：打开 RocksDB Native Metrics 确认 `estimate-live-data-size`、`num-immutable-mem-table` 与宿主机 `iowait`，排查是否发生 Write Stall（写停顿）。

#### 2. 彻底消灭 Hot-Key 倾斜的“加盐两阶段聚合”

对于 `SUM / COUNT / MAX` 等满足结合律的聚合算子，最经典的破局招数是 **Local-Global 两阶段聚合（给 Key 加随机盐打散）**：
- **第一阶段（Local）**：把热点键 `shop_888` 拼上随机前缀 `0..9`（变成 `0_shop_888`、`1_shop_888`…），将单点 10 万 EPS 打散至 10 个并发 Slot 上各自预聚合；
- **第二阶段（Global）**：去掉随机前缀，把 10 份**已经大幅压缩后的小结果**按原 `shop_888` 汇总出最终精确值。

在 Flink SQL 中，不用手写加盐代码——只需打开 **MiniBatch + Two-Phase Agg**，优化器会自动帮你插好局部预聚合：

```sql
-- Flink SQL 一键治理热点 Key 倾斜与频繁 RocksDB 读写
SET 'table.exec.mini-batch.enabled' = 'true';
SET 'table.exec.mini-batch.allow-latency' = '2 s';
SET 'table.exec.mini-batch.size' = '5000';
-- 开启局部-全局两阶段聚合（配合 COUNT(DISTINCT) 可再开 split-distinct 优化！）
SET 'table.optimizer.agg-phase-strategy' = 'TWO_PHASE';
SET 'table.optimizer.distinct-agg.split.enabled' = 'true';
SET 'table.optimizer.distinct-agg.split.bucket-num' = '64';
```

> **神技补充**：遇到 `COUNT(DISTINCT user_id)` 遇到大促热点单键倾斜时，`split-distinct` 会自动把单键再按 `hash(user_id) % 64` 拆成 64 个桶分别去重后再求和，是大促实时大屏常用参数。

---

### 第 28 课 `【进阶精通】` 模式漂移与流作业零停机升级：Savepoint 状态兼容性、UID 固化与灰度切换

上线一个 Flink 实时作业只要一天，但**让它在未来两年里经历 50 次需求改动和字段新增、却始终不丢不重不清空历史状态**，考验的是完全不同维度的工程基本功。

#### 1. 为什么你改了一行代码，重启就报错丢掉了全部历史状态？

高频严重错误：**没有显式指定算子 `UID`！** Flink 默认根据拓扑结构自动生成每个算子的哈希 ID。只要你在 `Map` 和 `Filter` 之间多插了一个无伤大雅的字段清洗算子，拓扑哈希会发生变化，从旧 Savepoint 恢复时会直接抛出 `Failed to map state for operator`——如果不小心加了 `--allowNonRestoredState`，历史窗口与去重状态会被静默清空。

```java
// 生产铁律：每一个有状态算子（尤其是 Source / Window / Process / Sink）必须固化全局唯一 UID！
env.fromSource(kafkaSource, wmStrategy, "orders-source")
   .uid("src-orders-v1")          // 永远不要改动已上线的 UID！
   .name("Orders Kafka Source")
   .keyBy(OrderEvent::getOrderId)
   .process(new DedupOrderFn())
   .uid("proc-dedup-orders-v1")
   .sinkTo(icebergSink)
   .uid("sink-iceberg-orders-v1");
```

#### 2. 状态演进兼容矩阵（改什么安全？改什么会炸？）

| 变更操作 | 能否直接从 Savepoint 恢复？ | 正确做法 |
| :--- | :--- | :--- |
| 新增一个无状态 `Filter / Map` | ✅ 安全（只要保留原有有状态算子 UID） | 直接带 Savepoint 重启 |
| 改变算子并行度（扩缩容） | ✅ 安全（Flink 自动重分配 Key Group） | 停机带 Savepoint 调并行度，或开 Adaptive Scheduler |
| 使用 Avro/Protobuf/POJO **在末尾新增可选字段** | ✅ 兼容 | 保持字段名/序号不变，设置默认值 |
| **修改既有字段类型 / 删除 POJO 字段 / 更换 Kryo 类** | ❌ 极易反序列化崩溃 | 双跑新老版本，或用 **State Processor API** 离线转换重写 Savepoint |

#### 3. 零停机（Near-Zero Downtime）灰度升级 SOP

严禁“直接停掉生产作业 → 祈祷新代码跑起来没 Bug”：
1. **对老作业拍 Savepoint（不中断老作业）**：`flink savepoint <jobId> s3://bucket/savepoints/orders-pre-v2`；
2. **用独立消费组/旁路 Sink 影子灰度（Shadow Run）**：从同一个 Savepoint 拉起 `v2` 新作业，输出先写到测试表/影子分支 `branch_v2_canary`；
3. **指标与数值核对（15–60 分钟）**：对比 `v1` 与 `v2` 的吞吐、Watermark、Checkpoint 时长和核心 GMV 差值（允许范围内为 0）；
4. **原子切流与下线老作业**：确认无误后将下游切至 `v2`，对 `v1` 执行 `stop --savepointPath` 优雅归档保留 7 天兜底。

**遇到上游 Schema Drift（字段漂移）怎么办？** 在 Flink CDC 3.0 Pipeline 中开启 `schema.change.behavior = EVOLVE`（只允许安全加列与类型加宽自动透传至 Paimon/Iceberg），同时把破坏性删列/改名拦截为告警挂起，绝不让一次上游加字段就把整条实时链路打挂。

---

### 第 29 课 `【核心必学】` 实时数仓分层建模实战：基于 Paimon / Iceberg + StarRocks 的 ODS → DWD → DWS → ADS

经典的 `ODS → DWD → DWS → ADS` 四层架构没有过时，只是在流批一体湖仓时代，**每一层的物理存储载体、刷新频率与职责边界变得更加锋利清晰**：

```text
  [MySQL Binlog / App 埋点]
         │ (Flink CDC / Kafka)
         ▼
  ┌──────────────────────────────────────────────────────────┐
  │ ODS（贴源原始层）：Paimon 主键表 / Iceberg Append 表      │
  │ 职责：忠实落盘、零业务加工、保留完整变更历史与审计字段      │
  └─────────────────────────┬────────────────────────────────┘
                            │ (Flink SQL 清洗/部分更新宽表 或 dbt 增量)
                            ▼
  ┌──────────────────────────────────────────────────────────┐
  │ DWD（明细事实层）：Paimon/Iceberg 统一宽表 + 一致性维度   │
  │ 职责：统一时区/单位/枚举、去重、关联维度快照、脱敏 PII 列  │
  └─────────────────────────┬────────────────────────────────┘
                            │ (Flink 窗口轻度汇总 / dbt insert_overwrite)
                            ▼
  ┌──────────────────────────────────────────────────────────┐
  │ DWS（公共汇总层）：Iceberg 主题汇总表 + StarRocks 物化视图 │
  │ 职责：按“用户/商品/类目/门店 × 日/小时/分钟”沉淀可复用指标 │
  └─────────────────────────┬────────────────────────────────┘
                            │ (StarRocks 亚秒查询 / 指标语义层 API)
                            ▼
  ┌──────────────────────────────────────────────────────────┐
  │ ADS（应用服务层）：实时 GMV 大屏 / 商家报表 / 风险监控告警 │
  └──────────────────────────────────────────────────────────┘
```

#### 实时分层设计的三条“防走样”军规

1. **ODS 层绝对不允许夹带业务口径过滤！** 哪怕某类测试订单在报表里要剔除，也必须在 DWD 层剔除——这样未来业务改口径时，你可以随时从干净的 ODS 重算历史，而不必求着业务 DBA 导库。
2. **DWD 层是整个公司口径一致性的心脏**：全公司只能有**一张**权威的 `dwd.order_wide`（订单明细宽表），统一做好“元/分转换、UTC 时区转换、退款状态合并、PII 加密/脱敏”。严禁十个业务线各自直接从 ODS 写 SQL 算 GMV。
3. **别在 ADS 层堆死计算逻辑**：ADS 尽量只是轻薄的查询视图或 StarRocks 异步物化视图（Materialized View），核心指标定义统一收敛在 **DWS + dbt 语义层（Semantic Layer）**，彻底消灭“同一个月活在市场部 PPT 和财务报表里差了 12%”的组织内耗。

---

### 第 30 课 `【核心必学】` 实时与离线对账体系：如何用 SLA 误差容忍度验证流计算金额等于离线真值

没有任何一个严肃的财务、电商或广告平台会“盲信”一条实时 Flink 流算出来的数字。**没有对账的实时数仓，就像没有校表器的仪表盘——你永远不知道它是不是已经悄悄偏了 2%。**

#### 实时数字和离线真值产生差异的 5 大合法 vs 非法原因

- **合法暂时性差异（在 SLA 容忍内）**：① 跨零点延迟抵达的订单（Watermark 丢进侧输出流补偿表）；② 次日发生的售后退款修正；③ `COUNT(DISTINCT)` 在实时端使用 HyperLogLog 近似估算（标准误差约 ±1%）。
- **非法 Bug 差异（必须立刻 P0 报警！）**：① 实时端漏了 `-U / -D` 撤回消息导致金额只加不减；② 重启回放造成重复累加（非幂等 Sink）；③ 时区混用（UTC 0 点 vs 北京时间 8 点导致整日错位）；④ 上游新增枚举状态（如 `partial_refund`）未纳入实时过滤白名单。

#### 落地“三级自动化对账闭环”（每天凌晨自动跑！）

| 对账层级 | 比对对象 | 允许误差阈值（SLA） | 触发动作 |
| :--- | :--- | :--- | :--- |
| **L1 数量级对账（每 15 分钟）** | MySQL 业务库 Binlog/行数 vs ODS 入湖行数 | 延迟 ≤ 5 min，差异 ≤ 0.1% | 企微/钉钉 Warning，排查 CDC/Kafka 积压 |
| **L2 核心金额对账（T+1 06:00）** | 实时 DWS 当日累计 GMV vs 离线 dbt 精确重算 GMV | **笔数差 ≤ 0.05%，金额差 ≤ 0.01%** | 超标立即拉起 P1 告警，自动产出 Diff 明细表 |
| **L3 逐单明细核销（异常自动触发）** | `FULL OUTER JOIN` 定位缺失/金额不符的 `order_id` | **差异 = 0（必须解释每一笔）** | 按原因归类：迟到补偿 / 脏数据 / 逻辑缺陷并回补修正 |

```sql
-- T+1 自动对账与差异逐单定位核心 SQL（在 Trino / Spark / StarRocks 中每日定时运行）
WITH rt AS (
  SELECT order_id, SUM(paid_amount) AS rt_amt
  FROM lake.dwd.rt_order_wide
  WHERE dt = '2026-12-27'
  GROUP BY order_id
),
off AS (
  SELECT order_id, SUM(paid_amount) AS off_amt
  FROM lake.dwd.batch_order_wide
  WHERE dt = '2026-12-27'
  GROUP BY order_id
)
SELECT
  COALESCE(rt.order_id, off.order_id) AS order_id,
  COALESCE(rt.rt_amt, 0)              AS rt_amt,
  COALESCE(off.off_amt, 0)            AS off_amt,
  COALESCE(rt.rt_amt, 0) - COALESCE(off.off_amt, 0) AS diff_amt,
  CASE
    WHEN rt.order_id IS NULL  THEN 'ONLY_IN_BATCH_MISSING_RT'
    WHEN off.order_id IS NULL THEN 'ONLY_IN_RT_DUPLICATE_OR_TZ'
    ELSE 'AMOUNT_MISMATCH'
  END AS diff_reason
FROM rt
FULL OUTER JOIN off ON rt.order_id = off.order_id
WHERE COALESCE(rt.rt_amt, 0) <> COALESCE(off.off_amt, 0)
LIMIT 100;
```

记住这个铁律：**给业务看板上的每个实时指标标注清晰的“SLA 标签”**（例如“实时预估值，次日 07:00 经财务离线对账后锁定真值”），既保护了工程师，也建立了组织对数据的长期信任。

---

### 第 31 课 `【进阶精通】` 毕业实战：电商实时 GMV 大屏 + 离线湖仓一体端到端落地

现在把前面 30 课的所有积木彻底拼成一座能扛生产流量的完整系统！假设我们要为一家日均 1000 万订单、峰值 5 万 EPS 的电商平台打造一套**“实时大屏 + 离线湖仓 + 质量治理”**端到端闭环。

#### 1. 架构蓝图与技术栈选型 ADR

- **接入层**：MySQL 只读备库 `orders` / `refunds` / `sku` → **Flink CDC 3.0**（分配独立 `server-id`，开启增量快照，无锁初始化）；行为埋点 → Kafka（按 `user_id` 分区）。
- **流计算与实时层**：**Flink 1.19+（K8s Operator 部署）**，开启 RocksDB 增量 Checkpoint（60s）、Unaligned Fallback（15s）、State TTL（72h）、MiniBatch 两阶段聚合。
- **双星开放湖仓存储层**：
  - `ODS / 实时 DWD`：**Apache Paimon** 主键表（`partial-update` 拼订单+物流+退款宽表，`changelog-producer='lookup'`）；
  - `归档 DWD / 主题 DWS / Marts`：**Apache Iceberg V2**（REST Catalog 统一管理，`zstd` 压缩，隐藏分区 `days(order_ts)`，供 Trino / DuckDB / Spark / BI 无缝互通）。
- **建模与治理层**：**dbt**（Staging → Intermediate → Marts + Model Contract + Exposure 血缘）+ **Elementary / Soda** 质检断路器 + **WAP 分支发布** + **OpenLineage → DataHub** PII 标签与合规删除。
- **服务层**：**StarRocks** 挂载 Paimon/Iceberg External Catalog + 异步物化视图支撑 1–3 秒刷新实时 GMV 大屏。

#### 2. 端到端核心 SQL 落地骨架（四步走通）

```sql
-- 步骤 ①：Flink 创建 Paimon 实时订单宽表（ODS/DWD，支持退款部分更新）
CREATE TABLE paimon_prod.dwd.ecom_order_wide (
  order_id        BIGINT PRIMARY KEY NOT ENFORCED,
  user_id         BIGINT,
  region          STRING,
  gross_amount    DECIMAL(18, 2),
  refund_amount   DECIMAL(18, 2),
  order_status    STRING,
  order_ts        TIMESTAMP(3),
  dt              STRING
) PARTITIONED BY (dt) WITH (
  'bucket' = '16',
  'merge-engine' = 'partial-update',
  'changelog-producer' = 'lookup',
  'snapshot.time-retained' = '48 h'
);

-- 步骤 ②：Flink SQL 实时当日累计 GMV（CUMULATE 窗口，防空闲源卡死）
SET 'table.exec.source.idle-timeout' = '120 s';
SET 'table.exec.mini-batch.enabled' = 'true';
SET 'table.exec.mini-batch.allow-latency' = '2 s';
SET 'table.optimizer.agg-phase-strategy' = 'TWO_PHASE';

INSERT INTO sr_ads.realtime_gmv_minute
SELECT
  window_end AS stat_time,
  region,
  COUNT(DISTINCT order_id) AS order_cnt,
  SUM(gross_amount - COALESCE(refund_amount, 0)) AS net_gmv
FROM TABLE(
  CUMULATE(TABLE paimon_prod.dwd.ecom_order_wide, DESCRIPTOR(order_ts), INTERVAL '1' MINUTE, INTERVAL '1' DAY)
)
GROUP BY window_end, region;
```

- **步骤 ③（离线精算与 WAP 发布）**：每天凌晨 03:00，Spark + dbt 从 Paimon/Iceberg 归档层拉取近 3 天数据（覆盖延迟退款），写入 Iceberg 分支 `audit_YYYYMMDD`，跑通 `dbt test` + Soda 体积/金额异常断言后，`fast_forward` 原子切到 `main`。
- **步骤 ④（对账与维护收官）**：06:00 运行第 30 课对账 SQL 核验 `|实时 net_gmv − 离线 net_gmv| ÷ 离线 net_gmv ≤ 0.01%`；每周/每日低谷用 Spot 集群执行 Iceberg `rewrite_data_files`、`rewrite_manifests`、`expire_snapshots` 与 `remove_orphan_files`。

#### 3. 毕业验收打卡表（自己对照打勾）

1. 停掉某一个 Kafka/CDC 分区流量 5 分钟，其他分区窗口依然正常推进出数（验证 `idle-timeout`）；
2. 模拟杀掉一个 Flink TaskManager Pod，60 秒内自动从 Checkpoint 恢复且下游 GMV 不重不漏；
3. 向 `order_id=999` 注入一条负数脏金额测试数据，WAP + Soda 断路器成功拦截，`main` 分支用户完全无感知；
4. 用 DuckDB 本地零集群直读同一张 Iceberg `marts.fct_orders` 验证口径与 StarRocks 大屏一致；
5. 提交一次模拟 GDPR/PIPL 删除请求，验证 CoW 重写 + 快照过期后历史时间旅行快照中不再出现目标 PII。

---

### 第 32 课 `【求职考证】` 资深数据工程师 / 湖仓架构师面试高频 10 问

下面 10 道题浓缩了一线团队 Staff Data Engineer / Lakehouse Architect 真实终面高频题。建议先遮住折叠答案自己口头讲 2 分钟，再展开核对得分点。

#### Q1：Lambda 和 Kappa 架构各自的主要限制是什么？流批一体湖仓究竟解决了哪一个核心问题？
<details>
<summary>点击展开参考答案</summary>

- **Lambda 局限**：同一套业务指标必须用批（Spark/Hive）和流（Flink/Storm）各写一套代码，口径极易分裂导致长期对不上账，运维与存储双份冗余。
- **Kappa 局限**：纯靠长保留 Kafka 重放历史数据存储成本高、大跨度历史回溯极慢，且难以高效支撑复杂多表关联和 BI 即席列式分析。
- **流批一体湖仓解法**：通过开放表格式（Iceberg / Paimon / Delta）在低成本对象存储上提供 ACID 快照与事务，**让批和流共享同一份存储表与元数据定义**；实时链路消费增量/Changelog，离线重算与 BI 扫描列式快照，既消灭双套存储与口径分裂，又按业务 SLA 分级控成本。

</details>

#### Q2：生产上 Flink 的 Watermark 为什么会出现“上游有数据但窗口死活不触发”？怎么根治？
<details>
<summary>点击展开参考答案</summary>

- **最常见根因（Idle Partition 木桶效应）**：上游 Kafka 有多个分区，其中某个分区流量归零（空闲）导致水位线停留在远古时间；下游算子多路对齐水位线取 `min(wm_0, ..., wm_k)`，被这一个死分区拖死，所有时间窗口永远不关门。次常见原因包括时间戳字段解析异常（单位秒/毫秒混用或 `null`）。
- **根治方案**：DataStream 显式加 `.withIdleness(Duration.ofMinutes(2))`，Flink SQL 设置 `SET 'table.exec.source.idle-timeout' = '120 s'`；同时在 Source 清洗层拦截异常未来时间戳（防止某条 2099 年脏数据大幅推高全局水位线），并监控 WebUI Watermarks 面板。

</details>

#### Q3：Flink 内部开了 `EXACTLY_ONCE` Checkpoint，就能保证端到端不重复吗？
<details>
<summary>点击展开参考答案</summary>

**绝对不能！** Checkpoint 的 `EXACTLY_ONCE` 只保证 **Flink 算子内部状态**在故障恢复时等价于每条数据只处理一次。端到端精准一次必须三端闭合：
1. **Source 可重放**（Kafka Offset / CDC Binlog 位点）；
2. **Flink 内部开启 `EXACTLY_ONCE` Checkpoint**；
3. **Sink 具备事务或幂等能力**：要么走 **2PC 两阶段提交**（如 Kafka 事务 Sink 且下游必须设 `read_committed`，或 Iceberg/Paimon 快照提交），要么走 **幂等 Upsert**（主键覆盖写并防乱序旧版本覆盖新版本）。

</details>

#### Q4：什么是 Unaligned Checkpoints（非对齐检查点）？它解决了什么问题、付出了什么代价？
<details>
<summary>点击展开参考答案</summary>

- **解决的问题**：当拓扑发生严重反压时，传统对齐检查点的 `Barrier` 被堵在输入缓冲区队尾无法到达算子，引发 `Alignment Duration` 超时导致快照连续失败雪崩。非对齐检查点允许 `Barrier` **越过排队中的在途数据（In-flight Data）**抢先触发快照，并将这些未处理的在途数据一并保存。
- **付出的代价**：Checkpoint 体积显著增大（多了在途网络缓冲数据）、故障恢复变慢、I/O 写入变重。
- **生产最佳实践**：设置 `aligned-checkpoint-timeout`（如 `15s`），无反压时走轻量的对齐快照，一旦对齐超时再自动降级为非对齐快照。

</details>

#### Q5：Apache Iceberg 里的 Position Delete 和 Equality Delete 有什么区别？为什么高频 CDC 写 Iceberg MoR 会查询变慢？
<details>
<summary>点击展开参考答案</summary>

- **Position Delete** 记录精确物理坐标 `(file_path, row_pos)`，读取时只需按行号跳读，读开销极低；但写入端必须先知道旧行在哪（适合 Spark 批 `MERGE INTO`）。
- **Equality Delete** 只记录逻辑主键值（如 `order_id = 123`），写入端（如 Flink 流）无需查历史文件，写速度极快；**但读端必须把所有尚未合并的 Equality Delete 文件读入内存构建哈希过滤表**，文件积攒到数千个后会导致 Trino/Spark 读性能暴跌甚至 OOM。
- **解法**：高频 Upsert 写 Iceberg MoR 必须配套高频异步 Compaction；或者直接用采用 **LSM-Tree** 结构的 **Apache Paimon** 承接高频实时 CDC 主键更新。

</details>

#### Q6：Iceberg 怎么做到不重写 1 字节历史数据就完成 Schema 演进和分区演进？
<details>
<summary>点击展开参考答案</summary>

- **Schema 演进**：给表里每一个列分配全局唯一、永不复用的整数 **`field-id`**（不依赖列名或列位置）。改列名只改映射，删列再加同名列会拿到新 ID 防止历史数据“借尸还魂”，类型安全加宽（如 `int → bigint`）直接按元数据规则读取兼容。
- **分区演进（Hidden Partitioning + Spec Evolution）**：`metadata.json` 保存多代 `Partition Spec ID`。修改分区规则后，历史老文件继续按旧 Spec 读取，新写入按新 Spec 布局；查询规划器根据每个 Manifest 所属的 Spec ID 自动做精准分区裁剪，**零重写历史数据**。

</details>

#### Q7：Flink 发生严重反压且某个 Subtask 数据量是其他节点 50 倍（数据倾斜），你会按什么步骤排查与根治？
<details>
<summary>点击展开参考答案</summary>

1. **找源头**：从 Sink 往 Source 逆向找第一个“自己很忙/没被反压、但把上游顶红”的算子；
2. **验倾斜**：看 Subtasks 的 `Records/Bytes Received` 是否呈极端长尾分布，结合 FlameGraph 区分 CPU 热点 / RocksDB I/O 停顿 / 外部 RPC 阻塞；
3. **治本手段**：
   - 如果是异常空值/默认键（如 `null` / `0`）倾斜，先过滤或打散；
   - 普通聚合（`SUM/COUNT`）启用 **加盐两阶段聚合（Local-Global MiniBatch Agg）**；
   - `COUNT(DISTINCT)` 启用 **`split-distinct` 分桶去重**；
   - 外部维表倾斜改 Async I/O + 本地缓存；RocksDB 写停顿优化托管内存、开启增量 Checkpoint 与 NVMe 盘。

</details>

#### Q8：如何在不可变的对象存储湖仓（Iceberg）里真正满足 GDPR / PIPL 的“被遗忘权”删除？
<details>
<summary>点击展开参考答案</summary>

单纯在 Iceberg 表上执行 `DELETE FROM` **不合规**——MoR 模式只是写了 Delete 标记文件，历史 Parquet 文件和 Time Travel 快照里依然保留明文 PII。合规闭环必须做到：
1. 依托 **DataHub / OpenLineage 列级血缘 + PII 标签** 定位该用户散落在所有表中的副本；
2. 执行删除后强制触发 **物理重写（`rewrite_data_files` / CoW）** 将被删行从底层 Parquet 中物理抹除；
3. 在合规时限内执行 **`expire_snapshots`** 清理含旧明文的快照指针，并执行 **`remove_orphan_files`** 彻底销毁底层物理对象；
4. 对于需长期保留审计快照的超大规模表，可采用 **Crypto-Shredding（按用户独立 KMS 密钥加密，删请求时销毁密钥）**。

</details>

#### Q9：在 dbt 增量模型中，`merge` 和 `insert_overwrite` 怎么选？为什么不要用 `MAX(updated_at)` 严格大于做边界？
<details>
<summary>点击展开参考答案</summary>

- **`insert_overwrite`**：按时间分区整块原子覆盖重写，性能极高、强幂等、成本低，适合分区边界清晰且回溯固定最近 1–3 天分区的宽表。
- **`merge`**：按 `unique_key` 精确合并单行，适合跨很久的历史订单还会发生退款/状态修改的事实表（但要关注冰berg MoR 删除文件合并成本）。
- **边界陷阱**：严格 `WHERE updated_at > MAX(updated_at)` 一旦遇上事务晚提交、NTP 漂移或上游补数，迟到记录会永久漏掉。生产必须加 **Lookback 回看重叠窗口（如 `MAX(updated_at) - INTERVAL 3 DAY`）** 搭配幂等覆盖。

</details>

#### Q10：若要从 0 到 1 搭建一套日均 10 TB 增量的实时数仓 + 湖仓一体，你怎么证明这套系统是可信且省钱的？
<details>
<summary>点击展开参考答案</summary>

- **可信度三件套**：① **防静默脏数据**：前后端 Data Contract + dbt Model Contract + WAP 分支发布 + Soda/Elementary 断路器阻断；② **防逻辑失真**：建立 T+1 自动化实时 vs 离线三级对账（笔数差 ≤ 0.05%、金额差 ≤ 0.01%，差异逐单可解释）；③ **防失控升级**：算子固化 UID、Savepoint 影子灰度切流、全链路 OpenLineage 血缘追踪。
- **FinOps 省钱四斧**：① 严格做延迟 SLA 分级（不把所有需求强上亚秒级 Flink）；② 小文件治理（`write.distribution-mode='hash'` + 定时 Compaction 至 256–512 MB + `zstd`）；③ 对象存储冷热分层与快照过期；④ 离线批/Compaction 全面用 Spot 抢占式实例，流计算开 K8s Adaptive Autoscaler，并按业务域跟踪每 TB 月成本和每百万次扫描成本。

</details>

---

## 附录

### 附录 A：Flink SQL / Iceberg / Paimon 核心生产参数速查表

| 组件 | 参数名 | 推荐生产起点 | 核心作用与注意事项 |
| :--- | :--- | :--- | :--- |
| Flink 时间 | `table.exec.source.idle-timeout` | `120 s` | 必配！防空闲分区拖死全局 Watermark |
| Flink 聚合 | `table.exec.mini-batch.enabled` | `true`（`2 s` / `5000`） | 攒批降 RocksDB 读写放大并配 `TWO_PHASE` 抗倾斜 |
| Flink 状态 | `table.exec.state.ttl` | 业务最大回查期（如 `72 h`） | 绝不跑无 TTL 的常规 Join / 去重状态 |
| Flink 快照 | `execution.checkpointing.unaligned.enabled` | `true`（`aligned-timeout: 15s`） | 反压时自动插队拍快照，防超时雪崩 |
| Flink 内存 | `state.backend.incremental` | `true` | RocksDB 必开增量上传 + 本地 NVMe 盘 |
| Iceberg 写入 | `write.distribution-mode` | `'hash'` | 按分区键 Shuffle 再写，大幅遏制小文件风暴 |
| Iceberg 压缩 | `write.parquet.compression-codec` | `'zstd'` | 跨引擎通用度高、压缩比远优于 Snappy |
| Iceberg 模式 | `write.delete.mode` / `update.mode` | 批表 `copy-on-write`，流表 `merge-on-read` | 流写 MoR 必须配套定期异步 Compaction |
| Paimon 流表 | `changelog-producer` | `'lookup'` 或 `'input'` | 为下游实时流和 StarRocks 提供完整变更语义 |
| Paimon 清理 | `snapshot.time-retained` | `'24 h'` – `'48 h'` | 防止历史快照无限累积撑爆对象存储 |

### 附录 B：dbt 模型契约、数据质量检查与 Lakehouse 维护 SQL 模板集

#### 1. 通用金额与防空校验 Singular Test（`tests/assert_orders_net_gmv_non_negative.sql`）

```sql
-- dbt 自定义业务不变量测试：返回任意行即判测试失败并阻断发布
SELECT order_id, gross_amount, refund_amount
FROM {{ ref('fct_orders') }}
WHERE refund_amount > gross_amount
   OR gross_amount < 0;
```

#### 2. 每周/每日湖仓表体检诊断 SQL（Iceberg 元数据自检）

```sql
-- 一键巡检某张表的总文件数、小文件（< 64MB）占比、Delete 文件数
SELECT
  content, -- 0: DATA, 1: POSITION_DELETES, 2: EQUALITY_DELETES
  COUNT(*) AS file_cnt,
  ROUND(AVG(file_size_in_bytes) / 1024.0 / 1024.0, 2) AS avg_mb,
  SUM(CASE WHEN file_size_in_bytes < 67108864 THEN 1 ELSE 0 END) AS small_file_cnt
FROM lake.dwd.orders.files
GROUP BY content
ORDER BY content;
```

### 附录 C：流批一体湖仓上线验收与合规审计清单

- **架构与成本准入**：是否完成延迟 SLA 分级论证（确实不能用 T+1 或 15 分钟微批）？是否设置了对象存储生命周期（热 → IA → 归档）及查询扫描字节上限？
- **Flink 稳定性**：所有有状态算子是否已固化唯一 `uid()`？是否配置 `idle-timeout`、脏未来时间过滤、`State TTL`、`Unaligned Checkpoint Fallback` 与 `RETAIN_ON_CANCELLATION`？
- **湖仓健康度**：是否启用了统一 REST Catalog 而非直连裸 Parquet 路径？是否调度了 `rewrite_data_files`、`rewrite_manifests`、`expire_snapshots`、`remove_orphan_files`（安全窗口 ≥ 3 天）？
- **质量与契约**：上游核心表是否签署 Data Contract YAML？dbt mart 是否开启 `contract: { enforced: true }` 并接通 WAP 分支断路器？是否建立 T+1 实时与离线自动对账任务？
- **安全与隐私合规**：是否彻底禁用 Bucket 匿名读与长期静态 AK/SK？PII 列是否打标并启用列级掩码？是否演练过一次含物理重写的 GDPR / PIPL 彻底删除流程？

---

## 工程要点与常用工具

1. **宁可先跑稳 1 个 Paimon 主键表 + 1 个 Iceberg 归档表，也别一口气上全套组件**：中小团队 20 人以下如果同时自建 ZooKeeper、Kafka、Flink、Spark、Iceberg、Hudi、Paimon、Trino 和 Airflow，90% 的精力都会烧在“升级兼容与故障排查”上。先跑通最小闭环，出现明确瓶颈后再引入下一层。
2. **任何 SQL 变更先用 DuckDB 本地抽样跑通逻辑**：开发 dbt 模型或核对 Iceberg 快照差异时，用 DuckDB 挂着本地/测试桶 3 秒就能跑完几百万行逻辑验证，比提交一次 Yarn/K8s Spark 任务等 3 分钟启动快 60 倍。
3. **随身保留三张核心监控图**：① Flink 实时拓扑的 **Watermark 与 Checkpoint Alignment 趋势图**；② 每张核心湖表的 **小文件数与 Equality Delete 数量周报**；③ **T+1 实时 vs 离线金额差值走势图**。只要这三条线平平稳稳，你就能安心睡整觉。

### 常见故障复盘：4 个典型生产事故

- **复盘 1（一条 2099 年埋点炸毁全天实时指标）**：某 App 测试包把系统时间调到了 2099 年误发进生产 Kafka。Flink `maxEventTime` 跳至 2099 年，全局 Watermark 跟着直接飙到 2099 年——紧接着全天所有真实用户的正常订单**全部因为 `eventTime < WM` 被判定成迟到丢弃**！**教训**：入口层必须校验合法时间区间（例如丢弃或旁路分流 `eventTime > now + 10 min` 的异常记录）。
- **复盘 2（误把 `remove_orphan_files` 设成 10 分钟前）**：值班同事嫌 S3 账单高，手动执行孤儿文件清理并把 `older_than` 改成 `NOW() - 10 min`。恰巧此时一个 25 分钟的 Spark 批写入正在写出 Parquet 还没来得及提交 Catalog 指针，结果刚写完的一半文件被当成“孤儿”物理删除，整张表直接损坏！**教训**：清理孤儿文件的安全窗口**永远至少保留 3 天**，且严禁在有超长在途写入窗口时手滑调短。
- **复盘 3（高频 Upsert 写 Iceberg 放任 3 个月不管）**：团队用 Flink CDC 实时写 Iceberg MoR 表，忘了配定时 Compaction。三个月后单分区攒了 4 万个 Equality Delete 文件，分析师查一句 `SELECT COUNT(*)` 直接把 Trino 集群 128 GB 内存打爆 OOM。**教训**：写 MoR 不配 Compaction 等于埋定时炸弹；高频 CDC 更新层优先评估 Paimon 或第一时间上线异步合并流水线。
- **复盘 4（没有 Data Contract 的周五发版）**：后端周五晚上把订单状态码 `PAID` 改成了整数 `2`，没通知数仓。实时大屏没报错，但周末两天 GMV 直线归零，值班排查一整天才发现是 `WHERE status = 'PAID'` 静默过滤掉了全部订单！**教训**：字段变更必须走 Data Contract + Schema Diff CI，同时为大屏核心指标挂上 **Volume 骤降 50% 自动电话告警**——**不报错的“静默脏数据”，永远比报错崩掉可怕十倍。**


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`CDC`** | Change Data Capture | 变更数据捕获：盯数据库日志实时同步改动到下游 |
| **`GMV`** | Gross Merchandise Volume | 成交总额流水，不等于真正到手的净利润 |
| **`SLA`** | Service Level Agreement | 对外承诺的服务可用率合同（如 `99.9%`） |
| **`S3`** | Simple Storage Service | 对象存储协议标准，用来存图片、视频和备份 |
| **`GDPR`** | General Data Protection Regulation | 欧盟通用数据保护条例，出海欧洲必守隐私法 |
| **`FinOps`** | Cloud Financial Operations | 云成本精细治理：看清钱花在哪、关掉闲置资源 |
| **`TTL`** | Time To Live | 生存时间：网络包最多跳多少次，或缓存多久自动过期 |
| **`REST`** | Representational State Transfer | 最常见的 HTTP 接口设计风格（GET/POST/PUT/DELETE） |
| **`PIPL`** | Personal Information Protection Law | 《个人信息保护法》：处理个人隐私的中国法律红线 |
| **`YAML`** | YAML Ain't Markup Language | 靠缩进表示层级的配置文件格式（Docker/K8s/CI 常用） |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`OOM`** | Out Of Memory | 内存溢出：程序吃光内存被系统强杀 |
| **`K8s`** | Kubernetes | 容器编排系统：自动管大规模容器扩缩容与自愈 |
| **`NVMe`** | Non-Volatile Memory Express | 固态硬盘高速通信协议，比老式 SATA 快数倍 |
