# 数据工程与数仓核心：Spark、Flink、ClickHouse 与 Airflow（11 课）

> **课程定位**：11 课打牢数据工程与数仓核心，覆盖 OLTP/OLAP、ODS–DWD–DWS–ADS、Parquet、Spark、Flink、ClickHouse、CDC、Airflow、数据质量与云数仓成本。

> **与实时湖仓专课分工**：Flink 运行时与水位线、Iceberg/Paimon、dbt、数据契约、血缘与实时对账已拆为 [《实时湖仓一体实战：Flink、Iceberg、Paimon 与 dbt（25 课）》](../realtime-lakehouse-flink-iceberg-course/realtime_lakehouse_flink_iceberg_course.html)。

> **先修建议**：先掌握 SQL、Linux 与 Python 基础；本课聚焦稳定、幂等、可追溯且成本可控的数据管道和数仓分层。

## 第一部分：OLAP、数仓分层与列式格式

### 第 1 课 OLTP（业务库）vs OLAP（分析库）

零基础导读：数据工程把业务系统变化经抽取、加载、分层建模和调度送到分析端，并以批次、流式、质量、血缘和成本保障可靠。它像一条邮政网络，前台产生信件、分拣中心改格式、仓库分层归档、质检发现错址、专线送到用户；任何一段晚点，报表都可能拿旧消息。

订单分析先约定事件契约和到达延迟，落地原始层再建清洗与汇总；调度依赖上游完成，校验行数、金额和重复，故障可重跑且不重复覆盖。任务定时跑完不等于数据正确，流水线多也不代表成熟；没有唯一批次、迟到处理和口径追溯，数仓会同时留下多个互相矛盾的真相。

#### 1. 分析库：概念来路与适用边界

##### 1.1 分析库：版本与演进

业务库如果同时扛下单和全表大统计，分分钟卡死线上；Bill Inmon 等提出的“数据仓库”与后续湖仓一体架构，让企业数据得以安全沉淀。

**关键节点**：

- **1990s**：Inmon 与 Kimball 确立经典数仓与维度建模
- **2006+**：Hadoop 开启分布式大数据存储计算浪潮
- **2010s**：Hive/Spark/Flink 支撑实时流批一体处理
- **2020s**：云数仓、dbt 与湖仓一体成为现代数据基座

##### 1.2 分析库：运行机制与判断

**1. OLTP（业务库）vs OLAP（分析库）**

**生活类比**：**OLTP（在线事务处理，如 MySQL/PostgreSQL）**像超市收银台，重点是毫秒级完成单笔扫码写入、高并发不排队；OLAP（在线分析处理，

##### 1.3 分析库：做法、误区与边界

如 ClickHouse/Snowflake/DuckDB）像年度总账档案室，重点是快速扫描数亿张历史小票做聚合统计。

**生活类比**：**OLTP（在线事务处理，如 MySQL/PostgreSQL）**像超市收银台，重点是毫秒级完成单笔扫码写入、高并发不排队；**OLAP（在线分析处理，如 ClickHouse/Snowflake/DuckDB）**像年度总账档案室，重点是快速扫描数亿张历史小票做聚合统计。

#### 2. 动手核验：OLTP

> **主流开发工具 / IDE**：推荐使用 **DataGrip / DBeaver** 或 **VS Code（SQL / YAML / Python 扩展）**，不要用系统记事本编写 SQL 与调度配置。

#### 3. 底层结构：OLTP

```text
业务库 (MySQL/PG) ── CDC (Debezium) ──► 消息队列 (Kafka) ──► 实时流 (Flink) ──► 实时 OLAP (ClickHouse)
        │                                       │
        └──────── 离线抽取 / 归档 ───────────────┴──► 对象存储湖仓 (Parquet / Iceberg)
                                                            │
                                                            ▼
                                               Airflow 调度 + dbt SQL 建模
                                               (ODS → DWD → DWS → ADS)
                                                            │
                                                            ▼
                                                   BI 看板 / 指标服务 / ML 特征

```

#### 4. 停手条件：OLTP

| 对比维度 | OLTP（业务库） | OLAP（分析库/数仓） |
| :--- | :--- | :--- |
| **存储布局** | 行存（按整条记录连续存储） | 列存（同一字段连续存储，压缩率高） |
| **典型操作** | 高频单行增删改查（点查/短事务） | 大范围扫描、多维聚合、趋势对比 |
| **并发与延迟** | 极高并发、毫秒级响应 | 中低并发、百毫秒至秒级响应 |
| **代表组件** | MySQL / PostgreSQL / Oracle | ClickHouse / Doris / Snowflake / DuckDB |
| **主要禁忌** | 禁止跑跨月大表 `GROUP BY` 报表 | 禁止高频单行 `UPDATE / DELETE` |

**错误做法 vs 正确做法**：直接在生产主 MySQL 上跑全量历史订单汇总会冲刷 Buffer Pool、锁表并拖垮用户下单；应将增量同步至只读分析库或对象存储数仓后计算。

应将增量同步至只读分析库或对象存储数仓后计算。

**2. ETL vs ELT 与现代数据栈全景**

- **传统 ETL（Extract → Transform → Load）**：抽取后先在独立计算集群清洗转换，再写入昂贵数仓。缺点是上游格式变更或脚本失败时，未留存原始数据需要重新拉取。
- **现代 ELT（Extract → Load → Transform）**：利用低成本对象存储（S3/OSS/MinIO）先把原始数据原样落盘到贴源层（ODS），再通过 SQL 与 **`dbt`** 在仓库内按需建模转换，支持随时追溯与全量重算。

### 第 2 课 数仓经典四层架构（`ODS → DWD → DWS → ADS`）

#### 1. ODS → DWD → DWS → ADS：操作顺序与验收点

**类比**：数仓分层对应餐厅后厨流程，避免客人点单后现洗泥巴土豆。

| 层级 | 全称 | 职责与建模规范 | 典型表名示例 |
| :--- | :--- | :--- | :--- |
| **`ODS`** | 贴源原始层 | 与上游源系统结构与值一致，仅按天分区归档，不改原值 | `ods_orders_raw` |
| **`DWD`** | 明细事实层 | 清洗脏值、统一时区/币种/枚举、去重、补齐维度键 | `dwd_orders_detail` |
| **`DWS`** | 轻度汇总层 | 按“日 × 门店/品类/用户”沉淀公共复用指标 | `dws_daily_category_sales` |
| **`ADS`** | 应用数据层 | 面向具体看板、日报、风控接口的终态结果表 | `ads_exec_kpi_daily` |

**错误做法 vs 正确做法**：报表直接关联 6 张 ODS 裸表做复杂清洗与汇总，导致每个报表团队各自重写口径且数值冲突；应在 DWD 统一清洗、在 DWS 沉淀公共汇总表，再供 ADS 复用。

应在 DWD 统一清洗、在 DWS 沉淀公共汇总表，再供 ADS 复用。

#### 2. 维度建模：事实表、维度表与星型模型

- **事实表（Fact Table）**：记录业务事件与可加度量值（金额、件数、时间），行数庞大、字段精简。按粒度分为事务事实表、周期快照事实表与累积快照事实表。
- **维度表（Dimension Table）**：描述“谁、在哪、什么时候、买了什么”（用户、商品、门店、日期维表），提供 `WHERE` 过滤与 `GROUP BY` 分组属性。
- **星型模型 vs 雪花模型**：星型模型将维度冗余为扁平宽维表，减少 JOIN 层级、提升查询速度；雪花模型将维度继续拆分为三级范式，节省空间但增加查询复杂度，分析场景通常优先星型模型。

**指标口径字典示例（防部门间对账扯皮）**：

| 指标 | 唯一公式 / 过滤条件 | 负责人 | 生效日期 |
| :--- | :--- | :--- | :--- |
| `GMV_paid` | `status IN ('PAID','SHIPPED','DONE')` 且 `user_type != 'TEST'` 的订单实付分总和 | 数据平台组 | `2026-01-01` |
| `Net_Revenue` | `GMV_paid - 已完成全额及部分退款金额` | 财务与数仓 | `2026-01-01` |

#### 3. 缓慢变化维（SCD Type 1 / Type 2 拉链表）

客户去年在上海、今年迁至深圳。

若直接覆盖历史记录（**SCD Type 1**），重算去年华东业绩时会失真。

使用 **SCD Type 2（拉链表）**保留变更区间：

| user_id | city | valid_from | valid_to；is_current |
| :--- | :--- | :--- | :--- |
| `u001` | 上海 | `2025-01-01` | `2026-02-28`；`false` |
| `u001` | 深圳 | `2026-03-01` | `9999-12-31`；`true` |

```sql
-- 还原订单发生当天的真实客户所属城市
SELECT
  o.order_id,
  o.order_date,
  u.city AS city_at_order_time,
  o.amount_cents
FROM dwd_orders o
LEFT JOIN dim_user_scd2 u
  ON o.user_id = u.user_id
 AND o.order_date BETWEEN u.valid_from AND u.valid_to;

```

**SCD Type 2 每日拉链更新流程（SQL 两步幂等思路）**：

```sql
-- 步骤 1：关闭已发生城市变更的旧记录（将 valid_to 更新为昨天，is_current=false）
UPDATE dim_user_scd2 t
SET valid_to = DATE '2026-12-25', is_current = false
FROM ods_user_snapshot_20261226 s
WHERE t.user_id = s.user_id
  AND t.is_current = true
  AND t.city <> s.city;

-- 步骤 2：为新用户与变更用户插入最新生效区间
INSERT INTO dim_user_scd2 (user_id, city, valid_from, valid_to, is_current)
SELECT s.user_id, s.city, DATE '2026-12-26', DATE '9999-12-31', true
FROM ods_user_snapshot_20261226 s
LEFT JOIN dim_user_scd2 t
  ON s.user_id = t.user_id AND t.is_current = true
WHERE t.user_id IS NULL OR t.city <> s.city;

```

实际生产中通常先将每日变更快照写入新分区再原子替换，避免任务中途失败导致拉链表半新半旧。

### 第 3 课 现代文件格式：`Parquet` 与列式压缩

#### 1. 现代文件格式：核心要点与使用条件

CSV 以纯文本逐行存储，查单列总额也需扫描全文。

CSV 以纯文本逐行存储，查单列总额也需扫描全文。**Parquet** 按列组织数据并在每个 Row Group 头部保存 Min-Max

统计、字典编码与 RLE 编码：
1. **高压缩比**：同列类型一致，10GB CSV 常见压缩至 1–2GB Parquet（常用 ZSTD 或 Snappy）；
2. **列裁剪（Projection Pushdown）**：`SELECT amount` 仅读取金额列磁盘块；
3. **谓词下推（Predicate Pushdown）**：`WHERE dt = '2026-12-26'` 直接跳过 Min-Max 不匹配的 Row Group。

**分区文件组织示例**：

```text
s3://data-lake/ods/orders/
├── dt=2026-12-25/part-000.parquet
├── dt=2026-12-26/part-000.parquet
└── dt=2026-12-26/part-001.parquet

```

#### 2. 数据湖表格式（`Iceberg` / `Delta` / `Hudi`）

裸 Parquet 目录缺少事务保障：

写入中途失败会残留半截脏文件，不支持并发读写隔离和行级 `UPDATE/DELETE`。 湖仓表格式（如 Apache Iceberg）在 Parquet 上层增加轻量元数据清单（Metadata → Manifest List → Manifest File）：

裸 Parquet 目录缺少事务保障：

写入中途失败会残留半截脏文件，不支持并发读写隔离和行级 `UPDATE/DELETE`。 湖仓表格式（如 Apache Iceberg）在 Parquet 上层增加轻量元数据清单（Metadata → Manifest List → Manifest File）：

| 能力 | 裸 Parquet | Iceberg / Delta / Hudi |
| :--- | :--- | :--- |
| **ACID（事务原子/一致/隔离/持久四大铁律） 事务** | 不支持，易读到脏中间态 | 支持快照隔离与原子提交 |
| **Time Travel** | 不支持 | 可按历史 Snapshot ID 回滚或对比 |
| **Schema 演化** | 改列易导致历史文件解析错乱 | 支持安全加列、重命名（基于字段 ID） |
| **隐式分区** | 需手工拼接分区字段条件 | 自动利用源字段裁剪，避免函数失效 |

**Apache Iceberg 常用维护 SQL 示例**（不同引擎语法略有差异，以官方最新文档为准）：

```sql
-- 建表（按天隐式分区，无需单独冗余 dt 列）
CREATE TABLE lake.dwd.orders (
  order_id STRING,
  user_id STRING,
  amount_cents BIGINT,
  created_at TIMESTAMP
) USING iceberg
PARTITIONED BY (days(created_at));

-- Time Travel：排查今天数据异常时，直接回查历史快照
SELECT COUNT(*), SUM(amount_cents)
FROM lake.dwd.orders
FOR SYSTEM_TIME AS OF '2026-12-25 02:00:00';

-- 定期清理过期快照与孤儿文件（防止存储费用持续膨胀）
CALL lake.system.expire_snapshots(
  table => 'lake.dwd.orders',
  older_than => TIMESTAMP '2026-12-19 00:00:00'
);
CALL lake.system.rewrite_data_files(table => 'lake.dwd.orders');

```

### 第 4 课 `Apache Spark` 分布式批处理与数据倾斜治理

- **核心角色**：`Driver` 负责拆解执行计划（DAG）并调度任务；`Executor` 分布在不同节点执行具体 Task。
- **懒加载与 Shuffle**：`filter`、`select` 属于窄依赖 Transformation（仅记录逻辑不立即计算）；`count`、`write` 等 Action 触发真正计算。一旦执行 `groupBy`、`join` 引发跨节点网络重分发（**Shuffle**），磁盘落盘与网络传输常占总耗时大头。

**数据倾斜两阶段加盐聚合示例（PySpark）**：

```python
from pyspark.sql import functions as F

# 99 个 Task 秒完、1 个 Task 卡死（常见于 NULL 键或头部大客户集中）
# 第 1 步：过滤或隔离 NULL，再拼接随机盐打散热点
salted = (
    df.filter(F.col("user_id").isNotNull())
      .withColumn("salt", (F.rand() * 16).cast("int"))
      .withColumn("salted_key", F.concat_ws("_", F.col("user_id"), F.col("salt")))
      .groupBy("salted_key")
      .agg(F.sum("amount_cents").alias("partial_sum"))
)
# 第 2 步：去掉盐后做最终汇总
result = (
    salted.withColumn("user_id", F.split(F.col("salted_key"), "_").getItem(0))
          .groupBy("user_id")
          .agg(F.sum("partial_sum").alias("total_amount_cents"))
)

```

若右表较小（如几十 MB 维表），优先使用 `F.broadcast(dim_df)` 进行 Broadcast Hash Join，彻底消除大表 Shuffle。

**Spark 调优快速排查表**：

| 现象 | 常见原因 | 关键配置 / 处理动作 |
| :--- | :--- | :--- |
| 单个 Task 耗时远超其他 Task | 数据倾斜（热点 Key / NULL） | 启用 `spark.sql.adaptive.enabled=true` 与 `skewJoin`；过滤 NULL 或加盐聚合 |
| Executor 频繁报 OOM（Exit 137） | 单分区过大或缓存滥用 | 增大并行度（`repartition`）、清理无用 `.cache()`、上调堆外内存 `memoryOverhead` |
| 输出目录出现数万个 KB 级小文件 | 分区数过多且未合并 | 写出前 `.coalesce(N)` 或启用 AQE 自动合并分区，目标单文件 128–256MB |
| Shuffle Read/Write 暴涨 | 无必要的大表 JOIN 或反复 `distinct` | 提前做列裁剪与 `filter` 下推，小表显式广播 |

## 第二部分：Spark、Flink、ClickHouse、CDC 与 Airflow

### 第 5 课 `Apache Flink` 实时流处理核心

**类比**：Spark 批处理像定时发车的货车；Flink 流处理像连续运转的传送带，事件到达即毫秒级计算。

| 核心概念 | 解决什么问题 | 工程要点 |
| :--- | :--- | :--- |
| **Event Time vs Processing Time** | 手机弱网延迟 5 分钟补传的订单应归入下单窗口，而非接收窗口 | 指标统计默认采用 Event Time |
| **Watermark（水位线）** | 判断某时间窗口是否“基本收齐可触发计算” | 在允许乱序容忍度与结果延迟间权衡 |
| **State（状态）** | 保存各用户实时累计值或去重集合 | 大状态启用 RocksDB 后端并设 TTL 防 OOM |
| **Checkpoint（检查点）** | 故障重启后恢复状态并实现端到端不重不漏 | 对接持久化对象存储并配合事务型 Sink |

**Flink SQL 事件时间与滚动窗口示例（统计每 1 分钟各地区实时 GMV）**：

```sql
CREATE TABLE kafka_orders (
  order_id     STRING,
  region       STRING,
  amount_cents BIGINT,
  event_time   TIMESTAMP(3),
  -- 允许数据最多乱序迟到 5 秒
  WATERMARK FOR event_time AS event_time - INTERVAL '5' SECOND
) WITH (
  'connector' = 'kafka',
  'topic' = 'ods.orders.v1',
  'properties.bootstrap.servers' = 'kafka:9092',
  'format' = 'json'
);

SELECT
  window_start,
  window_end,
  region,
  COUNT(DISTINCT order_id) AS order_cnt,
  SUM(amount_cents) AS gmv_cents
FROM TABLE(
  TUMBLE(TABLE kafka_orders, DESCRIPTOR(event_time), INTERVAL '1' MINUTE)
)
GROUP BY window_start, window_end, region;

```

**生产注意**：若某个 Kafka 分区长期无新数据流入（Idle Source），会拖住全局 Watermark 无法推进导致窗口永不触发，须开启空闲源超时检测（`table.exec.source.idle-timeout`）。

### 第 6 课 实时极速 OLAP：`ClickHouse`

ClickHouse 的高性能源于 `MergeTree` 引擎、主键稀疏索引、列式压缩及 SIMD 向量化执行。

适合亿级行为分析、监控日志与实时经营看板。

```sql
CREATE TABLE dws_orders_ch (
    dt          Date,
    region      LowCardinality(String),
    order_id    String,
    amount_cents Int64,
    status      LowCardinality(String)
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(dt)
ORDER BY (dt, region, order_id);  -- 高区分度放后、高频过滤低基数列放前

```

**错误做法 vs 正确做法**：
- **错误**：业务接口每来一单直接向 ClickHouse 单条 `INSERT` 或频繁 `ALTER TABLE ... UPDATE` → 引发后台 Part Explosion 合并风暴拖垮集群。
- **正确**：经 Kafka 或缓冲服务攒批写入（每批数千至数万行），或使用 `ReplacingMergeTree` 实现去重覆盖语义（注意查询时配合 `FINAL` 或聚合取最新）。

**ClickHouse 常用表引擎选型对照**：

| 引擎 | 行为特征 | 典型用途 |
| :--- | :--- | :--- |
| `MergeTree` | 仅追加合并、吞吐最高 | 日志、埋点、不可变事实明细 |
| `ReplacingMergeTree(ver)` | 后台合并时按 `ORDER BY` 键保留最大版本行 | 同步需幂等去重的订单宽表（查询用 `FINAL` 或 `argMax`） |
| `SummingMergeTree` | 合并时自动累加数值列 | 预聚合多维指标监控表 |
| `AggregatingMergeTree` | 存储中间聚合状态（如 HyperLogLog 去重 UV） | 高并发秒开看板配合物化视图 |

```sql
-- 创建物化视图自动预聚合每小时各区销售额（注意：基于写入触发，回溯历史需补算）
CREATE MATERIALIZED VIEW mv_hourly_region_gmv
ENGINE = SummingMergeTree()
ORDER BY (hour_ts, region) AS
SELECT
  toStartOfHour(created_at) AS hour_ts,
  region,
  sum(amount_cents) AS gmv_cents
FROM dws_orders_ch
GROUP BY hour_ts, region;

```

### 第 7 课 增量同步与 CDC（`Debezium`）

- 传统定时轮询 `SELECT * FROM orders WHERE updated_at > ?` 既给业务库增加查询压力，又无法捕获硬删除（`DELETE`）。
- **CDC（Change Data Capture）**通过 Debezium 或 Flink CDC 直接读取 MySQL `binlog` 或 PostgreSQL 逻辑复制槽：
- 对业务代码零侵入，几乎无额外查询负载；
- 毫秒级捕获每条 `INSERT / UPDATE / DELETE` 及变更前后镜像；
- **运维提醒**：监控数据库复制槽与 binlog 堆积延迟，避免消费者长期故障导致源库磁盘被未消费日志打满。

**Debezium MySQL CDC 连接器配置要点（示例 JSON，密码走密钥管理占位符）**：

```json
{
  "name": "mysql-orders-cdc",
  "config": {
    "connector.class": "io.debezium.connector.mysql.MySqlConnector",
    "database.hostname": "db-replica.internal",
    "database.port": "3306",
    "database.user": "cdc_readonly",
    "database.password": "${env:CDC_DB_PASSWORD}",
    "database.server.id": "184054",
    "topic.prefix": "cdc_prod",
    "table.include.list": "shop.orders,shop.order_items",
    "schema.history.internal.kafka.bootstrap.servers": "kafka:9092",
    "schema.history.internal.kafka.topic": "schemahistory.shop",
    "decimal.handling.mode": "string"
  }
}

```

**关键参数提示**：尽量挂载只读从库减轻主库压力；金额列设为 `string` 或定点数防止 JSON 浮点精度丢失；Kafka 主题按 `order_id` 作为分区键以保证同一订单的增删改顺序。

### 第 8 课 Apache Airflow DAG 任务编排与幂等性

#### 1. 数据工程（第 8 课）：概念来路与适用边界

DAG（有向无环图）明确声明任务依赖、重试策略、SLA 告警与历史补数（Backfill）。

**核心要求是幂等**：同一业务日期 `{{ ds }}` 重跑 1 次与重跑 10 次结果必须完全一致。

```python
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

with DAG(
    dag_id="daily_dw_orders",
    start_date=datetime(2026, 12, 1),
    schedule="0 2 * * *",
    catchup=False,
    default_args={"retries": 2, "retry_delay": timedelta(minutes=5)},
) as dag:
    ods_sync = BashOperator(
        task_id="sync_ods_orders",
        bash_command="python jobs/sync_ods.py --dt {{ ds }}",
    )
    dbt_run = BashOperator(
        task_id="dbt_build_dwd_dws",
        bash_command="dbt build --select +dws_daily_category --vars '{\"dt\":\"{{ ds }}\"}'",
    )
    ods_sync >> dbt_run

```

#### 2. dbt（SQL 工程化转换）

`dbt` 将散落在调度界面文本框里的 SQL 转化为受 Git 管理的软件工程项目：

支持 `{{ ref('模型名') }}` 自动解析依赖与血缘、内置质量测试、宏复用及文档站点生成。

```sql
-- models/dwd/dwd_orders.sql
{{ config(materialized='incremental', unique_key='order_id') }}

SELECT
    order_id,
    user_id,
    COALESCE(NULLIF(TRIM(category), ''), '未分类') AS category,
    amount_cents,
    order_date,
    status
FROM {{ source('ods', 'ods_orders_raw') }}
WHERE user_id <> 'TEST'
  AND status <> 'CANCELLED'
  AND amount_cents >= 0
{% if is_incremental() %}
  AND order_date >= DATE '{{ var("dt") }}'
{% endif %}

```

## 第三部分：数据质量、成本优化与学习地图

### 第 9 课 数据质量 6 维度与防“静默脏数据”

#### 1. 静默脏数据：常见误判与修正办法

任务报错易发现，**任务绿灯但写入错误结果（静默脏数据）**危害更大。每层产表后必须挂载自动化门禁断言：

| 维度 | 核心校验逻辑 | 阻断阈值示例 |
| :--- | :--- | :--- |
| **完整性** | 主键、金额、时间列 `NULL` 率 | 必须为 `0%` |
| **唯一性** | 明细表 `order_id` 重复行数 | `COUNT(*) - COUNT(DISTINCT order_id) = 0` |
| **准确性** | DWD 与 ODS 有效金额守恒差值 | 差值超过 `0` 分直接熔断 |
| **一致性** | 行数/金额较前日及上周同日波动 | 骤降 > 30% 或暴涨 > 200% 告警拦截 |
| **及时性** | 核心 ADS 表产出完成时间 | 08:30 前未就绪触发值班通知 |
| **有效性** | 枚举值、字段格式与取值范围 | 负金额、非法状态值占比 > 0 拦截 |

#### 2. 数据血缘与元数据治理

**一句话：数据血缘与元数据治理。**

- 当看板指标骤降时，依靠表级/字段级血缘（`dbt` / `OpenMetadata` / `DataHub`）可在数分钟内定位上游依赖表与近期变更提交。 **上游变更流程**：修改核心表字段类型或删除枚举前，先检索下游血缘消费清单，至少预留双写/过渡兼容期并书面通知下游负责人。

- 数据血缘回答“这张表/指标由哪些源、任务和字段加工而来，谁在消费”。 它不应只靠手画架构图，而要在任务运行时记录输入输出、SQL/代码版本、参数、分区、时间和运行 ID；列级血缘可帮助定位字段改名或上游漂移。 元数据还包括 owner、业务定义、刷新 SLA、敏感级别、质量规则和下游看板。
- 血缘图要在作业失败、重跑、临时表和多版本时仍能追到具体实例。

- 落地可从调度器/ETL 框架自动采集边，再补业务语义和人工批准；表命名不稳定、动态 SQL 和直接脚本会制造断点，需要解析日志或约定入口。 验收做一次字段类型变化：能否列受影响模型、通知 owner、暂停下游并追溯上次正确分区。
- 错误做法是把文档当唯一元数据、血缘只到表不到列、或追责时找不到运行版本；可靠治理要让“改这张源表会发生什么”可在几分钟内回答。 血缘查询应支持按运行 ID 下钻到实际读写的分区，而不是只给静态图谱。

#### 3. 数据安全与脱敏合规

**一句话：数据安全与脱敏合规。**

1. **入仓即脱敏**：手机号、身份证、银行卡在 `ODS → DWD` 阶段执行掩码或加盐不可逆哈希（保留关联计数能力）；
2. **最小权限与行列级控制**：普通分析师仅授脱敏后的 DWS/ADS 只读权限，按部门隔离行级可见范围，并开启查询审计日志；
3. **禁止明文导出与拉取**：严禁将生产未脱敏明细下载至个人电脑或同步进开发测试环境；数据库、对象存储与调度后台默认禁止裸露公网，连接凭据严禁硬编码入库。

- **数据安全先分级**：公开、内部、个人可识别、敏感个人、密钥/凭证等按组织和地区规则映射；每张表/字段有 owner、用途、访问角色、保留期和脱敏策略。 摄入时最小化字段，展示/分析用掩码、假名化、分桶或聚合，测试环境用合成数据；哈希不是万能匿名化，邮编、时间和行为组合仍可重识别。
- 密钥只在密钥管理/环境注入，日志不打印原始值。

- **权限要能证明有效**：行/列级访问、服务账户最小权限、临时审批和审计，分析师不能因为“方便”拿全库；生产数据导出要有水印或限额。 验收用普通角色、离职账户、异常查询和删除请求检查，保留访问记录；同时评估模型/第三方工具上传是否绕过管控。
- 错误做法是只加密硬盘但分析员明文可查、复制生产库到个人电脑、或用一列姓名删除冒充脱敏；安全策略必须跟真实数据流和生命周期一致。 脱敏规则变更后要抽样验证重识别风险，并让数据目录中的敏感级别同步更新。

### 第 10 课 云数仓成本优化 4 招

#### 1. 云数仓成本优化 4 招：常见误判与修正办法

1. **分区裁剪**：`WHERE` 必带分区列原始比较条件。**错误**：`WHERE DATE_FORMAT(dt, '%Y-%m') = '2026-12'`（对分区列套函数会触发全表扫描）；**正确**：`WHERE dt >= '2026-12-01' AND dt < '2027-01-01'`。
2. **列裁剪**：生产调度严禁 `SELECT *`，只读取实际消费列。
3. **碎小文件合并（Compaction）**：高频写入产生大量 KB 级小文件会拖慢元数据检索与任务启动，定期合并为 128MB–512MB 文件。
4. **冷热分层与弹性停机**：超过 1 年冷数据转存低频归档层，离线集群批处理结束后自动缩容休眠。

#### 2. 按数据规模的实用极简选型

盲目在 TB 以下规模搭建 HDFS + Hive + Spark + ZooKeeper 会消耗大量运维人力。

| 数据规模 | 推荐最小栈 | 说明 |
| :--- | :--- | :--- |
| `< 100 GB` | PostgreSQL 只读从库 + `dbt` / `DuckDB` | 低成本、零集群运维 |
| `100 GB – 10 TB` | `ClickHouse`（或云托管数仓）+ `Python/dbt` + 轻量调度 | 性价比高、聚合响应快 |
| `> 10 TB` / 高并发实时 | `Spark / Flink + Kafka + Iceberg` 湖仓体系 | 满足扩展性与批流统一 |

#### 3. DuckDB：单机嵌入式 OLAP 利器

无需启动服务端进程，`pip install duckdb` 后即可直接用标准 SQL 扫描本地 GB 级 Parquet/CSV 文件。

```python
import duckdb

res = duckdb.sql("""
  SELECT region, COUNT(DISTINCT order_id) AS orders, SUM(amount_cents)/100.0 AS gmv_yuan
  FROM 'ods_orders_*.parquet'
  WHERE status = 'PAID'
  GROUP BY region
  ORDER BY gmv_yuan DESC
""").df()
print(res)

```

#### 4. 批流架构演进：Lambda vs Kappa

**一句话：批流架构演进：Lambda vs Kappa。**

| 维度 | Lambda 架构 | Kappa 架构 |
| :--- | :--- | :--- |
| **链路结构** | 离线批处理（T+1 准）+ 实时流（秒级近似）双轨并行 | 单一流处理引擎处理全部数据，重算依赖重放或湖表快照 |
| **核心优势** | 离线链路稳健容错、易兜底 | 仅维护一套业务逻辑代码，口径一致 |
| **主要代价** | 同一逻辑写两遍，双端结果易不一致 | 对消息队列留存周期与流引擎回溯能力要求更高 |

- Lambda 架构同时维护批处理（准确、延迟高、重算方便）和速度层（低延迟近似），查询时合并结果，优点是兼顾历史与实时、可回放，但两套逻辑容易口径不一致、运维复杂。 Kappa 架构以可重放日志流为唯一事实源，用流处理重算历史和实时，减少双实现，代价是长期存储、重放成本、乱序/水位线处理和状态管理更难。
- 选择看时效要求、回放需求、团队能力和数据规模，不是 Kappa 新就全面替代 Lambda。

- 设计要明确事件时间与处理时间、水位线、迟到数据、幂等和 exactly-once 的实际边界；批处理用于补历史或校对时，要能解释为何与流结果不同。
- 验收对同一数据集走批/流路径，比较延迟、口径、重跑成本和故障恢复，记录迟到/重复样本；错误做法是宣称“端到端 exactly-once”却不交代 sink 事务，或实时层只给近似数却不标注；一致性口径应共享并自动校验。

### 第 11 课 数据工程师面试高频 5 问与实验室总览与学习地图

#### 1. 数据工程师面试高频 5 问：形成机制与判断依据

1. **为什么分 `ODS → DWD → DWS → ADS` 四层？** 隔离源系统变更风险、复用公共清洗与汇总逻辑、统一指标口径、降低单条 SQL 复杂度。
2. **怎么保证 ETL 重跑幂等？** 按业务日期分区覆盖写入（`DELETE + INSERT`、`INSERT OVERWRITE` 或 `MERGE`），严禁无条件盲目追加 `INSERT`。
3. **Spark 数据倾斜怎么定位与处理？** 观察 Spark UI Task 时长分布定位倾斜 Stage 与热点 Key → 过滤无效 NULL → 小表 Broadcast Join → 大表加随机盐做两阶段聚合。
4. **Flink Watermark 的作用是什么？** 追踪事件时间进展的逻辑时钟，平衡数据乱序容忍度与窗口触发延迟。
5. **ClickHouse 的优势与禁区？** 列存+稀疏索引+向量化擅长海量聚合；不适合高并发单行事务更新与高频单条写入。

#### 2. 用 DuckDB + Python 搭建迷你分层数仓

**一句话：用 DuckDB + Python 搭建迷你分层数仓。**

- **本地跑通四层闭环**：① 将源 CSV 按 `dt` 分区转存 `ods/dt=YYYY-MM-DD/orders.parquet`（ODS）；② 用 DuckDB SQL 过滤测试单、按 `order_id` 去重、金额转为整数分并补齐维度（DWD）；③ 按日 × 品类汇总订单量与 GMV，采用覆写逻辑（DWS/ADS）；④ Python 断言连跑两次行数与金额完全一致、`order_id` 零重复、核心列零 NULL，输出经营指标 JSON。

- 用 DuckDB 做迷你数仓可把流程拆成 raw→staging→marts：原始 CSV/Parquet 原样落 raw，staging 解析类型、去重、保留加载时间与来源，marts 建事实和维表及指标。
- Python 负责文件布局和调度，DuckDB SQL 做列式扫描、聚合和 join；源文件按日期分区，管道记录 run_id、行数、哈希和失败状态。 小数据可以单机跑，但目录、schema、幂等和测试要按生产思路写清。

- **示例验收**：同一批订单重复导入两次，staging 用业务键+版本去重，raw 仍保留两份；事实表重算相同指标，并抽查退款/取消边界。 运行 `PRAGMA` 或查询统计检查 null、重复、行数和金额守恒；Parquet schema 变更要迁移而非静默改类型。
- 错误做法是直接 `SELECT *` 覆盖原表、用浮点做精确金额、或只验证总数不验证维度；最终交付应包括 SQL/pipeline 文件、运行说明、数据字典和一次可复现重建。
#### 3. 第二篇：实时数仓、数据湖仓一体与治理（Flink/Iceberg/dbt）（第 23–54 课）

<hr class="ztjh-merge-sep" />

**衔接：实验室总览与学习地图：用交互估算器看懂实时数仓全链路**

做实时数仓和湖仓一体，常见选型失误是脱离业务需求堆叠组件：

要么为 T+1 日报搭建全套实时栈，要么在大促高吞吐场景随意配置 TaskSlot 与 Checkpoint，导致小文件激增、RocksDB 磁盘写满与延迟飙升。

真正的工程能力，是在写第一行 SQL 之前就能算清楚三笔账：

**吞吐与状态资源账**、**开放表格式选型账**，以及**线上故障止血账**。 本课程为你准备了一个纯本地运行的交互式实验室，后续在 Flink 调优、表格式选型与小文件治理章节中，你可以随时回到这里验证自己的参数假设。

真正的工程能力，是在写第一行 SQL 之前就能算清楚三笔账：

**吞吐与状态资源账**、**开放表格式选型账**，以及**线上故障止血账**。 本课程为你准备了一个纯本地运行的交互式实验室，后续在 Flink 调优、表格式选型与小文件治理章节中，你可以随时回到这里验证自己的参数假设。

在开始后续课程前，先在上面的三标签实验室里完成三个热身动作：

1. **标签 ①（并行度 / 状态 / 小文件估算）**：把峰值吞吐从 `50000` EPS 切换到「大促洪峰预设（20万EPS）」，观察平均单文件大小如何跌破 Parquet 推荐区间（128–512 MB），并留意 RocksDB 估算状态总量突破 200 GB 时的恢复 SLA（服务可用性承诺） 警示。这个数字会贯穿第二、三阶段的每一道性能题。
2. **标签 ②（开放表格式选型矩阵）**：分别点击「高频 CDC 主键 Upsert」与「多引擎 BI 读取」，对比为什么同一个公司里常见 **Paimon 负责高频实时入湖层 + Iceberg 负责跨引擎共享与冷归档层** 的组合，而不是强迫一个格式通吃所有极端场景。
3. **标签 ③（实时与湖仓故障排障）**：把 6 个高频故障过一遍，建立“现象 → 根因 → 5 分钟止血 → 长期治本”的条件反射。

#### 5. 数据工程、数仓与实时湖仓一体实战｜数据工程师面试高频 5 问与实验室总览与学习地图：注意事项

- 学习本课程时不要只背概念名词。 每一课给出的 Flink SQL、Iceberg DDL、dbt YAML 和数据契约片段，都是按真实生产约束裁剪过的最小可运行骨架，特别注意其中的**超时、TTL、分布模式、分区裁剪与过期清理**参数，线上事故 80% 出在这些“默认不填就能跑起来，跑一周就爆炸”的细节里。

---
