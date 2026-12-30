# 数据工程与数据仓库：Spark / Flink / Airflow / ClickHouse（22 课 + 2 附录）

> **前置知识与本课定位**：请先掌握 [《数据分析 Excel/SQL/Pandas》](../data-analysis-excel-bi/数据分析与办公自动化_Excel_SQL_Pandas_BI教程.html) 与基础 [《MySQL》](../mysql-zero-to-job/MySQL零基础到精通完整教程.html)、[《Linux》](../linux-ubuntu-course/Linux_Ubuntu_零基础到求职完整教程.html)。数据分析师聚焦指标解释与决策建议，**数据工程师负责构建稳定、幂等、可追溯且成本可控的数据管道与仓库**。版本相关参数与特性以各组件官方最新文档为准。

## 阶段一：数仓认知与经典分层（第 1–5 课）

### 第 1 课 `【核心必学】` OLTP（业务库）vs OLAP（分析库）

**生活类比**：**OLTP（在线事务处理，如 MySQL/PostgreSQL）**像超市收银台，重点是毫秒级完成单笔扫码写入、高并发不排队；**OLAP（在线分析处理，如 ClickHouse/Snowflake/DuckDB）**像年度总账档案室，重点是快速扫描数亿张历史小票做聚合统计。

| 对比维度 | OLTP（业务库） | OLAP（分析库/数仓） |
| --- | --- | --- |
| **存储布局** | 行存（按整条记录连续存储） | 列存（同一字段连续存储，压缩率高） |
| **典型操作** | 高频单行增删改查（点查/短事务） | 大范围扫描、多维聚合、趋势对比 |
| **并发与延迟** | 极高并发、毫秒级响应 | 中低并发、百毫秒至秒级响应 |
| **代表组件** | MySQL / PostgreSQL / Oracle | ClickHouse / Doris / Snowflake / DuckDB |
| **主要禁忌** | 禁止跑跨月大表 `GROUP BY` 报表 | 禁止高频单行 `UPDATE / DELETE` |

**错误做法 vs 正确做法**：直接在生产主 MySQL 上跑全量历史订单汇总会冲刷 Buffer Pool、锁表并拖垮用户下单；应将增量同步至只读分析库或对象存储数仓后计算。

> **主流开发工具 / IDE**：推荐使用 **DataGrip / DBeaver** 或 **VS Code（SQL / YAML / Python 扩展）**，不要用系统记事本编写 SQL 与调度配置。

### 第 2 课 `【核心必学】` ETL vs ELT 与现代数据栈全景

- **传统 ETL（Extract → Transform → Load）**：抽取后先在独立计算集群清洗转换，再写入昂贵数仓。缺点是上游格式变更或脚本失败时，未留存原始数据需要重新拉取。
- **现代 ELT（Extract → Load → Transform）**：利用低成本对象存储（S3/OSS/MinIO）先把原始数据原样落盘到贴源层（ODS），再通过 SQL 与 **`dbt`** 在仓库内按需建模转换，支持随时追溯与全量重算。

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

### 第 3 课 `【核心必学】` 数仓经典四层架构（`ODS → DWD → DWS → ADS`）

**类比**：数仓分层对应餐厅后厨流程，避免客人点单后现洗泥巴土豆。

| 层级 | 全称 | 职责与建模规范 | 典型表名示例 |
| --- | --- | --- | --- |
| **`ODS`** | 贴源原始层 | 与上游源系统结构与值一致，仅按天分区归档，不改原值 | `ods_orders_raw` |
| **`DWD`** | 明细事实层 | 清洗脏值、统一时区/币种/枚举、去重、补齐维度键 | `dwd_orders_detail` |
| **`DWS`** | 轻度汇总层 | 按“日 × 门店/品类/用户”沉淀公共复用指标 | `dws_daily_category_sales` |
| **`ADS`** | 应用数据层 | 面向具体看板、日报、风控接口的终态结果表 | `ads_exec_kpi_daily` |

**错误做法 vs 正确做法**：报表直接关联 6 张 ODS 裸表做复杂清洗与汇总，导致每个报表团队各自重写口径且数值冲突；应在 DWD 统一清洗、在 DWS 沉淀公共汇总表，再供 ADS 复用。

### 第 4 课 `【核心必学】` 维度建模：事实表、维度表与星型模型

- **事实表（Fact Table）**：记录业务事件与可加度量值（金额、件数、时间），行数庞大、字段精简。按粒度分为事务事实表、周期快照事实表与累积快照事实表。
- **维度表（Dimension Table）**：描述“谁、在哪、什么时候、买了什么”（用户、商品、门店、日期维表），提供 `WHERE` 过滤与 `GROUP BY` 分组属性。
- **星型模型 vs 雪花模型**：星型模型将维度冗余为扁平宽维表，减少 JOIN 层级、提升查询速度；雪花模型将维度继续拆分为三级范式，节省空间但增加查询复杂度，分析场景通常优先星型模型。

**指标口径字典示例（防部门间对账扯皮）**：

| 指标 | 唯一公式 / 过滤条件 | 负责人 | 生效日期 |
| --- | --- | --- | --- |
| `GMV_paid` | `status IN ('PAID','SHIPPED','DONE')` 且 `user_type != 'TEST'` 的订单实付分总和 | 数据平台组 | `2026-01-01` |
| `Net_Revenue` | `GMV_paid - 已完成全额及部分退款金额` | 财务与数仓 | `2026-01-01` |

### 第 5 课 `【核心必学】` 缓慢变化维（SCD Type 1 / Type 2 拉链表）

客户去年在上海、今年迁至深圳。若直接覆盖历史记录（**SCD Type 1**），重算去年华东业绩时会失真。使用 **SCD Type 2（拉链表）**保留变更区间：

| user_id | city | valid_from | valid_to | is_current |
| --- | --- | --- | --- | --- |
| `u001` | 上海 | `2025-01-01` | `2026-02-28` | `false` |
| `u001` | 深圳 | `2026-03-01` | `9999-12-31` | `true` |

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

## 阶段二：列存存储与批流引擎（第 6–11 课）

### 第 6 课 `【核心必学】` 现代文件格式：`Parquet` 与列式压缩

CSV 以纯文本逐行存储，查单列总额也需扫描全文。**Parquet** 按列组织数据并在每个 Row Group 头部保存 Min-Max 统计、字典编码与 RLE 编码：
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

### 第 7 课 `【进阶精通】` 数据湖表格式（`Iceberg` / `Delta` / `Hudi`）

裸 Parquet 目录缺少事务保障：写入中途失败会残留半截脏文件，不支持并发读写隔离和行级 `UPDATE/DELETE`。湖仓表格式（如 Apache Iceberg）在 Parquet 上层增加轻量元数据清单（Metadata → Manifest List → Manifest File）：

| 能力 | 裸 Parquet | Iceberg / Delta / Hudi |
| --- | --- | --- |
| **ACID 事务** | 不支持，易读到脏中间态 | 支持快照隔离与原子提交 |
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

### 第 8 课 `【进阶精通】` `Apache Spark` 分布式批处理与数据倾斜治理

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
| --- | --- | --- |
| 单个 Task 耗时远超其他 Task | 数据倾斜（热点 Key / NULL） | 启用 `spark.sql.adaptive.enabled=true` 与 `skewJoin`；过滤 NULL 或加盐聚合 |
| Executor 频繁报 OOM（Exit 137） | 单分区过大或缓存滥用 | 增大并行度（`repartition`）、清理无用 `.cache()`、上调堆外内存 `memoryOverhead` |
| 输出目录出现数万个 KB 级小文件 | 分区数过多且未合并 | 写出前 `.coalesce(N)` 或启用 AQE 自动合并分区，目标单文件 128–256MB |
| Shuffle Read/Write 暴涨 | 无必要的大表 JOIN 或反复 `distinct` | 提前做列裁剪与 `filter` 下推，小表显式广播 |

### 第 9 课 `【进阶精通】` `Apache Flink` 实时流处理核心

**类比**：Spark 批处理像定时发车的货车；Flink 流处理像连续运转的传送带，事件到达即毫秒级计算。

| 核心概念 | 解决什么问题 | 工程要点 |
| --- | --- | --- |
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

### 第 10 课 `【核心必学】` 实时极速 OLAP：`ClickHouse`

ClickHouse 的高性能源于 `MergeTree` 引擎、主键稀疏索引、列式压缩及 SIMD 向量化执行。适合亿级行为分析、监控日志与实时经营看板。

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
- 错误：业务接口每来一单直接向 ClickHouse 单条 `INSERT` 或频繁 `ALTER TABLE ... UPDATE` → 引发后台 Part Explosion 合并风暴拖垮集群。
- 正确：经 Kafka 或缓冲服务攒批写入（每批数千至数万行），或使用 `ReplacingMergeTree` 实现去重覆盖语义（注意查询时配合 `FINAL` 或聚合取最新）。

**ClickHouse 常用表引擎选型对照**：

| 引擎 | 行为特征 | 典型用途 |
| --- | --- | --- |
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

### 第 11 课 `【核心必学】` 增量同步与 CDC（`Debezium`）

传统定时轮询 `SELECT * FROM orders WHERE updated_at > ?` 既给业务库增加查询压力，又无法捕获硬删除（`DELETE`）。**CDC（Change Data Capture）**通过 Debezium 或 Flink CDC 直接读取 MySQL `binlog` 或 PostgreSQL 逻辑复制槽：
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

## 阶段三：调度编排、转换与数据质量（第 12–17 课）

### 第 12 课 `【核心必学】` `Apache Airflow` DAG 任务编排与幂等性

DAG（有向无环图）明确声明任务依赖、重试策略、SLA 告警与历史补数（Backfill）。**核心要求是幂等**：同一业务日期 `{{ ds }}` 重跑 1 次与重跑 10 次结果必须完全一致。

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

### 第 13 课 `【核心必学】` `dbt`（SQL 工程化转换）

`dbt` 将散落在调度界面文本框里的 SQL 转化为受 Git 管理的软件工程项目：支持 `{{ ref('模型名') }}` 自动解析依赖与血缘、内置质量测试、宏复用及文档站点生成。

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

### 第 14 课 `【核心必学】` 数据质量 6 维度与防“静默脏数据”

任务报错易发现，**任务绿灯但写入错误结果（静默脏数据）**危害更大。每层产表后必须挂载自动化门禁断言：

| 维度 | 核心校验逻辑 | 阻断阈值示例 |
| --- | --- | --- |
| **完整性** | 主键、金额、时间列 `NULL` 率 | 必须为 `0%` |
| **唯一性** | 明细表 `order_id` 重复行数 | `COUNT(*) - COUNT(DISTINCT order_id) = 0` |
| **准确性** | DWD 与 ODS 有效金额守恒差值 | 差值超过 `0` 分直接熔断 |
| **一致性** | 行数/金额较前日及上周同日波动 | 骤降 > 30% 或暴涨 > 200% 告警拦截 |
| **及时性** | 核心 ADS 表产出完成时间 | 08:30 前未就绪触发值班通知 |
| **有效性** | 枚举值、字段格式与取值范围 | 负金额、非法状态值占比 > 0 拦截 |

### 第 15 课 `【核心必学】` 数据血缘与元数据治理

当看板指标骤降时，依靠表级/字段级血缘（`dbt` / `OpenMetadata` / `DataHub`）可在数分钟内定位上游依赖表与近期变更提交。**上游变更流程**：修改核心表字段类型或删除枚举前，先检索下游血缘消费清单，至少预留双写/过渡兼容期并书面通知下游负责人。

### 第 16 课 `【核心必学】` 数据安全与脱敏合规

1. **入仓即脱敏**：手机号、身份证、银行卡在 `ODS → DWD` 阶段执行掩码或加盐不可逆哈希（保留关联计数能力）；
2. **最小权限与行列级控制**：普通分析师仅授脱敏后的 DWS/ADS 只读权限，按部门隔离行级可见范围，并开启查询审计日志；
3. **禁止明文导出与拉取**：严禁将生产未脱敏明细下载至个人电脑或同步进开发测试环境；数据库、对象存储与调度后台默认禁止裸露公网，连接凭据严禁硬编码入库。

### 第 17 课 `【进阶精通】` 云数仓成本优化 4 招

1. **分区裁剪**：`WHERE` 必带分区列原始比较条件。**错误**：`WHERE DATE_FORMAT(dt, '%Y-%m') = '2026-12'`（对分区列套函数会触发全表扫描）；**正确**：`WHERE dt >= '2026-12-01' AND dt < '2027-01-01'`。
2. **列裁剪**：生产调度严禁 `SELECT *`，只读取实际消费列。
3. **碎小文件合并（Compaction）**：高频写入产生大量 KB 级小文件会拖慢元数据检索与任务启动，定期合并为 128MB–512MB 文件。
4. **冷热分层与弹性停机**：超过 1 年冷数据转存低频归档层，离线集群批处理结束后自动缩容休眠。

## 阶段四：选型、面试与通关实战（第 18–22 课）

### 第 18 课 `【核心必学】` 按数据规模的实用极简选型

盲目在 TB 以下规模搭建 HDFS + Hive + Spark + ZooKeeper 会消耗大量运维人力。

| 数据规模 | 推荐最小栈 | 说明 |
| --- | --- | --- |
| `< 100 GB` | PostgreSQL 只读从库 + `dbt` / `DuckDB` | 低成本、零集群运维 |
| `100 GB – 10 TB` | `ClickHouse`（或云托管数仓）+ `Python/dbt` + 轻量调度 | 性价比高、聚合响应快 |
| `> 10 TB` / 高并发实时 | `Spark / Flink + Kafka + Iceberg` 湖仓体系 | 满足扩展性与批流统一 |

### 第 19 课 `【核心必学】` `DuckDB`：单机嵌入式 OLAP 利器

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

### 第 20 课 `【核心必学】` 批流架构演进：Lambda vs Kappa

| 维度 | Lambda 架构 | Kappa 架构 |
| --- | --- | --- |
| **链路结构** | 离线批处理（T+1 准）+ 实时流（秒级近似）双轨并行 | 单一流处理引擎处理全部数据，重算依赖重放或湖表快照 |
| **核心优势** | 离线链路稳健容错、易兜底 | 仅维护一套业务逻辑代码，口径一致 |
| **主要代价** | 同一逻辑写两遍，双端结果易不一致 | 对消息队列留存周期与流引擎回溯能力要求更高 |

### 第 21 课 `【求职考证】` 数据工程师面试高频 5 问

1. **为什么分 `ODS → DWD → DWS → ADS` 四层？** 隔离源系统变更风险、复用公共清洗与汇总逻辑、统一指标口径、降低单条 SQL 复杂度。
2. **怎么保证 ETL 重跑幂等？** 按业务日期分区覆盖写入（`DELETE + INSERT`、`INSERT OVERWRITE` 或 `MERGE`），严禁无条件盲目追加 `INSERT`。
3. **Spark 数据倾斜怎么定位与处理？** 观察 Spark UI Task 时长分布定位倾斜 Stage 与热点 Key → 过滤无效 NULL → 小表 Broadcast Join → 大表加随机盐做两阶段聚合。
4. **Flink Watermark 的作用是什么？** 追踪事件时间进展的逻辑时钟，平衡数据乱序容忍度与窗口触发延迟。
5. **ClickHouse 的优势与禁区？** 列存+稀疏索引+向量化擅长海量聚合；不适合高并发单行事务更新与高频单条写入。

### 第 22 课 `【进阶精通】` 用 DuckDB + Python 搭建迷你分层数仓

本地跑通四层闭环：① 将源 CSV 按 `dt` 分区转存 `ods/dt=YYYY-MM-DD/orders.parquet`（ODS）；② 用 DuckDB SQL 过滤测试单、按 `order_id` 去重、金额转为整数分并补齐维度（DWD）；③ 按日 × 品类汇总订单量与 GMV，采用覆写逻辑（DWS/ADS）；④ Python 断言连跑两次行数与金额完全一致、`order_id` 零重复、核心列零 NULL，输出经营指标 JSON。

## 附录

### 附录 A 主流数据组件速查表

| 组件 | 核心角色 | 适用场景 |
| --- | --- | --- |
| `Parquet / Iceberg` | 列式文件 / 事务数据湖表格式 | 低成本对象存储底座 |
| `Spark / Flink` | 大规模批处理 / 实时流处理 | TB 级离线与毫秒级实时计算 |
| `ClickHouse / DuckDB` | 分布式实时 OLAP / 单机嵌入式 OLAP | 聚合分析与快速看板 |
| `Airflow / dbt` | 任务调度编排 / SQL 建模测试 | 依赖管理与 SQL 工程化 |
| `Debezium / Kafka` | binlog CDC 采集 / 分布式消息缓冲 | 实时增量解耦管道 |

### 附录 B 5 大高频故障速查清单

1. **重跑一次总额翻倍**：ETL 非幂等（盲目 append）→ 改为按分区覆盖或 `MERGE`。
2. **小文件风暴拖垮存储与查询**：流写未攒批或未定期 Compaction → 控制批量大小并定时合并文件。
3. **ClickHouse 写入崩溃/查询卡顿**：单行高频更新或插入 → 上游 Kafka 攒批入库。
4. **上游改字段导致静默脏数据**：缺乏 Schema 告警与 DQ 阻断 → 挂行数波动、唯一键与金额守恒断言。
5. **敏感数据扩散泄密**：明文入公用数仓或无权限隔离 → `ODS → DWD` 脱敏并实行行列级最小权限。

## 附录 C：数仓幂等增量 SQL 与 Airflow/dbt 实用模板

### 1. 幂等按日分区重跑（`DELETE + INSERT`）

```sql
-- 任意重跑 2026-12-26 多少次结果完全一致，不产生重复行
DELETE FROM dwd_orders_daily WHERE dt = '2026-12-26';
INSERT INTO dwd_orders_daily (dt, user_id, gmv_cents, order_cnt)
SELECT '2026-12-26' AS dt,
       user_id,
       SUM(amount_cents) AS gmv_cents,
       COUNT(DISTINCT order_id) AS order_cnt
FROM ods_orders_raw
WHERE created_at >= '2026-12-26 00:00:00'
  AND created_at <  '2026-12-27 00:00:00'
  AND status = 'PAID'
GROUP BY user_id;
```

### 2. dbt 数据质量测试声明（`schema.yml`）

```yaml
version: 2

models:
  - name: dwd_orders_daily
    columns:
      - name: order_id
        tests: [not_null, unique]
      - name: gmv_cents
        tests: [not_null]
      - name: status
        tests:
          - accepted_values:
              values: ['PAID', 'REFUNDED']
```

## 附录 D：可运行阶梯实验与验收指南（含失败路径）

#### D1 诚实证据边界声明

- 本附录提供**内置 21 行脏订单数据、仅依赖 Python 标准库 `sqlite3` 可本地运行**的端到端 **ODS→DWD→DWS→ADS** 小实验（含幂等重跑与 3 条 DQ 断言）。
- 未在本机部署任何真实分布式组件（Hive / Spark / Flink / Airflow / ClickHouse）；SQLite 仅用于验证数据建模与 SQL 逻辑，不能替代生产级集群压测、调度重试与权限治理（生产配置以官方文档为准）。
- 本课为进阶课，建议具备基础 SQL 与 Python 读写能力。

#### D2 阶梯实验（ODS→DWD → DWS/ADS → 幂等重跑 → DQ 断言）

```python
# dw_lab.py — 仅依赖 Python 标准库：sqlite3 + datetime + decimal
import sqlite3
from datetime import datetime, timezone, timedelta
from decimal import Decimal

RAW = [
 ("O1001","u001","数码","1200.50","2026-12-01T10:00:00+08:00","PAID"),
 ("O1001","u001","数码","1200.50","2026-12-01T02:00:00Z","PAID"),            # 同订单重复(时区不同)
 ("O1002","u002","服饰","89.90","2026-12-01T23:30:00+08:00","PAID"),
 ("O1003","u003","食品","45.00","2026-12-02T08:15:00+08:00","REFUNDED"),
 ("O1004","u004","数码",None,"2026-12-02T09:00:00+08:00","PAID"),             # NULL 金额
 ("O1005","u005","家居","199.00","2026-12-02T11:20:00+08:00","PAID"),
 ("O1005","u005","家居","199.00","2026-12-02T11:20:00+08:00","PAID"),        # 完全重复
 ("O1006","u006","服饰","59.90","2026-12-03T00:10:00+08:00","PAID"),
 ("O1007","TEST","测试单","999.00","2026-12-03T09:00:00+08:00","PAID"),      # 测试单
 ("O1008","u008","食品","-30.00","2026-12-03T10:00:00+08:00","PAID"),         # 负数脏值
 ("O1009","u009","","88.00","2026-12-04T12:00:00+08:00","PAID"),             # 空品类
 ("O1010","u010","数码","300.00","2026-12-04T13:00:00+08:00","REFUNDED"),
 ("O1011","u011","食品","20.00","2026-12-05T05:00:00Z","PAID"),
 ("O1012","u012","服饰","150.00","2026-12-05T20:00:00-05:00","PAID"),        # 时区→北京次日
 ("O1013","u013","家居","420.00","2026-12-06T07:00:00+08:00","PAID"),
 ("O1014","u014","数码","99.99","2026-12-06T08:00:00+08:00","PAID"),
 ("O1015","u015","食品","12.30","2026-12-06T09:00:00+08:00","REFUNDED"),
 ("O1016","u016","服饰","66.00","2026-12-06T10:00:00+08:00","PAID"),
 ("O1017","u017","家居","233.00","2026-12-06T11:00:00+08:00","PAID"),
 ("O1018","u018","数码","777.00","2026-12-06T12:00:00+08:00","CANCELLED"),
 ("O1020","u020","数码","1,200.50","2026-12-06T14:00:00+08:00","PAID"),
]

def to_cents(x):
    if x is None:
        return None
    return int(Decimal(str(x).replace(',', '').strip()) * 100)

def to_bjdate(t):
    dt = datetime.fromisoformat(t.replace('Z', '+00:00'))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone(timedelta(hours=8)))
    return dt.astimezone(timezone(timedelta(hours=8))).date().isoformat()

c = sqlite3.connect(':memory:')
c.execute('CREATE TABLE ods_orders(order_id TEXT, user_id TEXT, category TEXT, amount_text TEXT, order_time TEXT, status TEXT)')
c.executemany('INSERT INTO ods_orders VALUES(?,?,?,?,?,?)', RAW)
print('ODS 原样行数:', c.execute('SELECT count(*) FROM ods_orders').fetchone()[0])

c.execute('CREATE TABLE stg_orders(order_id TEXT,user_id TEXT,category TEXT,amount_cents INTEGER,order_date TEXT,status TEXT,is_null_amount INTEGER)')
for oid, uid, cat, amt, ts, st in RAW:
    c.execute('INSERT INTO stg_orders VALUES(?,?,?,?,?,?,?)', (oid, uid, (cat or '').strip() or '未分类', to_cents(amt) if amt is not None else 0, to_bjdate(ts), st, 1 if amt is None else 0))

c.execute('CREATE TABLE dwd_orders(order_id TEXT PRIMARY KEY,user_id TEXT,category TEXT,amount_cents INTEGER NOT NULL,order_date TEXT,status TEXT,is_null_amount INTEGER)')
c.execute("""INSERT INTO dwd_orders
 WITH r AS (SELECT *, ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY order_date) rn
            FROM stg_orders
            WHERE user_id <> 'TEST' AND status <> 'CANCELLED' AND amount_cents >= 0)
 SELECT order_id,user_id,category,amount_cents,order_date,status,is_null_amount FROM r WHERE rn=1""")
print('DWD 行数:', c.execute('SELECT count(*) FROM dwd_orders').fetchone()[0])

c.execute("""CREATE TABLE dws_daily_category AS
 SELECT order_date, category, COUNT(*) orders,
   SUM(CASE WHEN status='PAID' THEN amount_cents ELSE 0 END) gmv_cents,
   SUM(CASE WHEN status='REFUNDED' THEN amount_cents ELSE 0 END) refund_cents
 FROM dwd_orders GROUP BY 1,2""")
print('DWS rows:', c.execute('SELECT count(*) FROM dws_daily_category').fetchone()[0])

c.execute("""CREATE TABLE ads_summary AS
 SELECT ROUND(SUM(CASE WHEN status='PAID' THEN amount_cents ELSE 0 END)/100.0,2) gmv_yuan,
  ROUND(SUM(CASE WHEN status='REFUNDED' THEN amount_cents ELSE 0 END)*100.0/SUM(CASE WHEN status='PAID' THEN amount_cents ELSE 0 END),2) refund_rate_pct,
  ROUND(SUM(CASE WHEN status='PAID' THEN amount_cents ELSE 0 END)/100.0/(SELECT COUNT(*) FROM dwd_orders WHERE status='PAID'),2) avg_order_yuan
 FROM dwd_orders""")
print('ADS:', c.execute('SELECT * FROM ads_summary').fetchone())

def snap():
    return c.execute('SELECT count(*), COALESCE(SUM(amount_cents),0) FROM dwd_orders').fetchone()

s1 = snap()
c.execute("DELETE FROM dwd_orders")
c.execute("""INSERT INTO dwd_orders WITH r AS (SELECT *, ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY order_date) rn FROM stg_orders WHERE user_id <> 'TEST' AND status <> 'CANCELLED' AND amount_cents >= 0) SELECT order_id,user_id,category,amount_cents,order_date,status,is_null_amount FROM r WHERE rn=1""")
print('幂等重跑 before/after:', s1, snap(), 'same=', s1 == snap())
print('DQ1 主键唯一(0=通过):', c.execute('SELECT COUNT(*)-COUNT(DISTINCT order_id) FROM dwd_orders').fetchone()[0])
print('DQ2 总额守恒(paid=382679):', c.execute("SELECT SUM(amount_cents) FROM dwd_orders WHERE status='PAID'").fetchone()[0])
print('DQ3 非负(0=通过):', c.execute('SELECT COUNT(*) FROM dwd_orders WHERE amount_cents<0').fetchone()[0])
c.execute('INSERT INTO dwd_orders SELECT order_id||"_copy",user_id,category,amount_cents,order_date,status,is_null_amount FROM dwd_orders')
print('直接重复 INSERT 就翻倍 ->', snap())
```

**预期输出（关键行）**

```text
ODS 原样行数: 21
DWD 行数: 16
DWS rows: 13
ADS: (3826.79, 9.34, 294.37)
幂等重跑 before/after: (16, 418409) (16, 418409) same= True
DQ1 主键唯一(0=通过): 0
DQ2 总额守恒(paid=382679): 382679
DQ3 非负(0=通过): 0
直接重复 INSERT 就翻倍 -> (32, 836818)
```

**失败路径对照**：① 跳过 `ROW_NUMBER()` 去重 → `O1001`/`O1005` 重复计入；② 不过滤 `TEST`/`CANCELLED`/负数 → DWD 混入脏行；③ 不统一时区至 UTC+8 → `O1012` 错归前一日；④ 未清理旧结果直接 `INSERT` → 行数与总额直接翻倍（`16→32`，`418409→836818`）。

#### D3 常见故障排查表

| 症状 | 根因 | 排查命令/方法 | 正确修复 |
| --- | --- | --- | --- |
| 跑两次总额翻倍 | 全量 `INSERT` 非幂等 | 对比两次 `count(*), sum(amount)` | `DELETE/TRUNCATE` + 重装、分区覆盖或 `MERGE` |
| 行数比原单多 | 未去重或多表 JOIN 膨胀 | `COUNT(*) - COUNT(DISTINCT order_id)` | `ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY ...)` 取 `rn=1` |
| 日期跨天偏移 | 时区混杂（`+08:00`/`Z`/`-05:00`） | 抽查 `order_time` 原始串 | 统一解析为带时区时间并转为目标业务时区（如 UTC+8） |
| 金额 `0.1` 尾差 | 使用 `REAL`/`float` 存钱 | 检查字段类型 | `Decimal` 转为整数分存储 |
| 汇总偏小或报错 | `NULL` 参与运算 | `WHERE amount IS NULL` | `COALESCE(amount, 0)` 并增加 `is_null_amount` 标记 |
| 查询慢出现全表扫 | 未建索引或未命中分区 | `EXPLAIN QUERY PLAN` | 按 `order_date` 分区并建立联合索引 `(order_date, category)` |
| Airflow 补数卡死 | 下游未释放锁或并发超配额 | 查 Task 日志与 Pool 配额 | 调整并发槽位、拆分大分区补数 |
| ClickHouse 报合并超时 | 高频单行写入造成碎 Part | 查 `system.parts` 计数 | 改为攒批写入并降低写入频率 |

#### D4 验收练习题（4 题）

<details>
<summary>1. ODS→DWD 阶段为什么必须用 ROW_NUMBER() 去重？</summary>
上游重推或时区差异会导致同一 `order_id` 出现多条（如 `O1001`、`O1005`），直接聚合会虚高金额。`ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY order_date) = 1` 保证订单粒度唯一。
</details>

<details>
<summary>2. 为什么金额采用整数分而非 float？时区如何统一？</summary>
浮点数存在二进制精度误差（`0.1 + 0.2 != 0.3`），应使用 `Decimal` 转整数分。时区统一用 `fromisoformat`（将 `Z` 转为 `+00:00`）后再 `astimezone(UTC+8).date()`，避免 `O1012` 跨日归错分区。
</details>

<details>
<summary>3. 如何验证 ETL 任务具备幂等性？</summary>
同一批次连续执行两次后比对行数与金额快照 `(16, 418409)` 应完全相同；若盲目追加 `INSERT` 会变成 `(32, 836818)`。
</details>

<details>
<summary>4. 列出 3 条基础 DQ 断言及预期值。</summary>
① 主键唯一：`COUNT(*) - COUNT(DISTINCT order_id) = 0`；② 总额守恒：`SUM(paid amount_cents) = 382679`；③ 非负校验：`COUNT(amount_cents < 0) = 0`。任一异常即阻断下游更新。
</details>

## 工程要点与常用工具

### 一、核心工程要点
1. 天级/小时级 ETL 必须实现重跑幂等（分区覆盖写或 `MERGE`），避免补数导致 GMV 翻倍。
2. 严守 `ODS → DWD → DWS → ADS` 分层边界，禁止报表直接关联大体积 ODS 裸表。
3. 上游字段变更与静默脏数据依赖 Schema 告警与自动化 DQ 断言兜底。

### 二、故障处置顺序
1. 冻结下游看板与导出任务，防止错误数据扩散；
2. 追溯数据血缘定位异常层与最近变更 SQL，修复后按幂等分区重跑；
3. 补齐小文件合并任务与上游变更通知门禁。

### 三、常用工具组合
- **dbt**：SQL 模块化建模、依赖血缘与数据质量测试。
- **ClickHouse / DuckDB**：海量宽表快速聚合与单机验证。
- **Airflow / Dagster**：任务编排、重试与历史补数。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`OLAP`** | Online Analytical Processing | 分析型查询：扫海量历史数据做汇总报表 |
| **`ETL`** | Extract, Transform, Load | 数据搬运三步：抽取 → 清洗加工 → 装入数仓 |
| **`CDC`** | Change Data Capture | 变更数据捕获：盯数据库日志实时同步改动到下游 |
| **`CSV`** | Comma-Separated Values | 逗号分隔纯文本表格，Excel 和代码都能直接读写 |
| **`OLTP`** | Online Transaction Processing | 交易型数据库：扛下单/扣款等高频小事务 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`GMV`** | Gross Merchandise Volume | 成交总额流水，不等于真正到手的净利润 |
| **`DAG`** | Directed Acyclic Graph | 有向无环图：任务按依赖排开且不能形成死循环 |
| **`OOM`** | Out Of Memory | 内存溢出：程序吃光内存被系统强杀 |
| **`ELT`** | Extract, Load, Transform | 先装入数仓再用 SQL 加工清洗 |
| **`YAML`** | YAML Ain't Markup Language | 靠缩进表示层级的配置文件格式（Docker/K8s/CI 常用） |
| **`TTL`** | Time To Live | 生存时间：网络包最多跳多少次，或缓存多久自动过期 |
| **`SLA`** | Service Level Agreement | 对外承诺的服务可用率合同（如 `99.9%`） |
| **`S3`** | Simple Storage Service | 对象存储协议标准，用来存图片、视频和备份 |


### 精通级毕业验收项目与交付标准（数据工程与数据仓库：Spark / Flink / Airflow / ClickHouse）

- **综合实战任务**：围绕一组真实/脱敏样本数据完成清洗、指标建模、可视化看板或实验检验报告。核心检验术语：`OLAP`、`ETL`、`CDC`、`CSV`。
- **安全与边界红线**：严守用户隐私脱敏与数据最小可见原则。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 口径唯一明确、可一键重跑复现，并写清结论的适用边界与反例 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 直接拿均值下结论，忽略辛普森悖论、幸存者偏差与脏数据 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
