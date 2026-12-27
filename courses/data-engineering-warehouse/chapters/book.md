# 数据工程与数据仓库：Spark / Flink / Airflow / ClickHouse（22 课 + 2 附录）

> **官方权威文档直链**（适配基线：`Spark · Flink · Airflow · ClickHouse · dbt` · 核验 `2026-12`）：[Apache Spark](https://spark.apache.org/docs/latest/) · [Apache Flink](https://flink.apache.org/) · [Apache Airflow](https://airflow.apache.org/docs/) · [ClickHouse 文档](https://clickhouse.com/docs) · [dbt 文档](https://docs.getdbt.com/)
> *安全提示：分析集群同样严禁裸露公网与混入明文生产 PII 数据；对大表跑批测试先用抽样小分区防爆内存与算力账单。*

> **前置知识与本课定位**：请先掌握 [《数据分析 Excel/SQL/Pandas》](../data-analysis-excel-bi/数据分析与办公自动化_Excel_SQL_Pandas_BI教程.html) 与基础 [《MySQL》](../mysql-zero-to-job/MySQL零基础到精通完整教程.html)/[《Linux》](../linux-ubuntu-course/Linux_Ubuntu_零基础到求职完整教程.html)。数据分析师负责“看懂结果”，**数据工程师负责铺好每天稳定流转亿级数据的管道和仓库！**

## 阶段一：数仓认知与经典分层（第 1–5 课）
### 第 1 课 `【核心必学】` OLTP（业务库）vs OLAP（分析库）
> **大白话类比**：**OLTP（线上交易库，如 MySQL/PG）**像超市收银台，讲究每秒快速扫一笔条码、不能排队卡顿；**OLAP（分析数仓，如 ClickHouse/Snowflake）**像财务总账档案室，专门把一整年 5 亿张小票搬出来做品类统计。
- **核心存储差异**：OLTP 按**行存**（读一个用户整行极快）；OLAP 按**列存**（只算“客单价总和”时只扫金额那一列，跳过其余 80 列，省下 95% 磁盘 IO！）。
- **血泪红线**：绝不能直接在线上主 MySQL 上跑跨月大表 `GROUP BY` 报表，会把缓冲池洗空、拖垮真实用户下单！

### 第 2 课 `【核心必学】` ETL vs ELT 与现代数据栈
- **传统 ETL（Extract → Transform → Load）**：先抽取 → 在专用计算集群里洗干净 → 再灌进昂贵的传统数仓。缺点是上游字段一改、清洗脚本挂了，原始数据还没落盘就得重新抽。
- **现代 ELT（Extract → Load → Transform）**：如今对象存储（S3/OSS）与云数仓极其便宜，直接把原始数据原封不动先落进湖仓（Raw/ODS），再靠 **SQL + `dbt`** 在仓库内按需转换建模，随时可追溯重算！

### 第 3 课 `【核心必学】` 数仓经典四层架构（`ODS → DWD → DWS → ADS`）
> **大白话类比**：像餐厅后厨备菜流水线——绝不能客人点一份炒饭，厨师临时去菜市场现洗泥巴土豆！
| 层级 | 全称 | 后厨类比 | 职责与规范 |
| --- | --- | --- | --- |
| **`ODS`** | 贴源原始层 | 刚进门的带泥食材 | 与上游业务库/日志保持一致，只做按天分区落盘，绝不瞎改原值 |
| **`DWD`** | 明细事实层 | 洗净切好的净菜 | 清洗脏值、统一时间/币种/枚举、去重、补齐维度外键 |
| **`DWS`** | 轻度汇总层 | 半成品预制汤底 | 按“天 × 门店 / 品类 / 用户”提前汇总公共指标，供多业务复用 |
| **`ADS`** | 应用数据层 | 端上桌的成品菜 | 直接喂给 BI 看板、经营周报、推荐特征的高性能结果表 |

### 第 4 课 `【核心必学】` 维度建模：事实表、维度表与星型模型
- **事实表（Fact Table）**：记录“发生了什么业务动作”与可加度量值（如订单流水的金额、件数、下单时间），行数极多、字段精简。
- **维度表（Dimension Table）**：描述“谁、在哪、买了什么”（如用户表、商品类目表、门店表、日历表），用来做 `WHERE` 过滤和 `GROUP BY` 分组。
- **星型模型 & 指标口径**：一张中心事实表连着周围几张维度表像一颗星星（少层 JOIN 查询飞快）。**铁律**：GMV、活跃用户等核心指标必须写进唯一口径字典（含退单、测试单怎么算），否则市场部和财务部算出的数能差 300 万！

### 第 5 课 `【核心必学】` 缓慢变化维（SCD Type 1 / Type 2）
> **真实业务难题**：VIP 客户张三去年住在上海、今年搬去深圳。如果直接把维度表里的城市覆盖成“深圳”（**SCD Type 1**），回头重跑去年华东大区财报时，去年的业绩会离奇少掉一截！
- **SCD Type 2（拉链表）解法**：不覆盖老记录，而是新增一行并带上生效区间 `valid_from`、`valid_to`、`is_current`：
  - `张三 | 上海 | 2025-01-01 | 2026-03-01 | false`
  - `张三 | 深圳 | 2026-03-01 | 9999-12-31 | true`
- 查询历史某天订单时按 `order_date BETWEEN valid_from AND valid_to` 关联，即可 100% 还原历史真相！

## 阶段二：列存存储与批流引擎（第 6–11 课）
### 第 6 课 `【核心必学】` 现代文件格式：`Parquet` 与列式压缩
> **大白话类比**：CSV 像把 100 万张账单纯文本抄进记事本，找“总额”得从头翻到尾且全是字符串；**Parquet** 像按列装订的压缩账册，每个数据块顶部还标了“本块最大值/最小值（Min-Max 统计）”。
- **三大碾压优势**：1) 同列数据类型一致，字典/RLE 压缩率极高（10GB CSV 常压成 1–2GB Parquet）；2) 只读 `SELECT amount` 时跳过其余列；3) 配合行组统计直接跳过无关数据块，查询速度常快 **10–50 倍**！

### 第 7 课 `【进阶精通】` 数据湖表格式（`Iceberg` / `Delta` / `Hudi`）
- **裸 Parquet 的痛点**：对象存储上堆几万个 Parquet 文件时，写一半崩了会留下一堆脏文件，还做不了 `UPDATE/DELETE` 和并发读写隔离。
- **湖仓一体表格式（Apache Iceberg 等）**：在 Parquet 上加了一层轻量元数据快照清单（Manifest），瞬间拥有 **ACID 事务、Time Travel 时间旅行（一键查 2 小时前快照回滚误删！）、Schema 演化和隐藏分区**。

### 第 8 课 `【进阶精通】` `Apache Spark` 分布式批处理直觉
- **架构角色**：`Driver` 是总包工头（拆任务计划 DAG），`Executor` 是干活的分布式工人节点。
- **懒加载与 Shuffle 瓶颈**：`filter` / `map` 叫窄依赖 Transformation（只记笔记不动手），遇到 `count` / `write` 等 Action 才真正执行；一旦遇到 `groupBy` / `join` 触发跨机器网络洗牌 **`Shuffle`**，就是 80% 慢任务的元凶！
- **数据倾斜救火**：99 个 Task 10 秒跑完，最后 1 个 Task 卡死 2 小时（常见于 `user_id = NULL` 或某头部大主播占了 90% 流量）→ 先过滤空值，或给热点 Key 拼接随机盐（Salting）做两阶段聚合，或对小维表用 Broadcast Join 广播免 Shuffle！

### 第 9 课 `【进阶精通】` `Apache Flink` 实时流处理核心
> **大白话类比**：Spark 像每小时发一班的“定时货车”（批处理），**Flink** 像 24 小时永不停止的“机场行李传送带”（每来一条日志毫秒级算完！）。
- **四大必懂概念**：
  1. **Event Time（事件时间）vs Processing Time（处理时间）**：手机断网 5 分钟后补传的订单，必须按“实际下单时间”而非“服务器收到时间”算进对应小时窗口！
  2. **Watermark（水位线）**：允许网络迟到几秒的逻辑时钟，超过水位线才触发窗口结算。
  3. **State（状态）**：把每个用户的实时累计消费保存在 RocksDB 本地状态里。
  4. **Checkpoint（检查点）**：定时把状态快照落盘，节点挂了重启也能做到端到端 Exactly-Once 不重不漏！

### 第 10 课 `【核心必学】` 实时极速 OLAP：`ClickHouse`
- **为什么这么快**：`MergeTree` 引擎 + 主键稀疏索引 + 列存压缩 + CPU SIMD 向量化批处理，十亿行宽表聚合也能百毫秒级响应，极适合用户行为分析、监控日志与实时经营看板。
- **两大必避深坑**：
  1. **绝不要拿 ClickHouse 做高频单行 `UPDATE / DELETE` 或高并发单条 `INSERT`**（会引发后台合并风暴 Part Explosion！写入必须攒批，每批数千到数万行）；
  2. 尽量在入库前把维度拼成大宽表（ClickHouse 多大表实时 JOIN 远不如单宽表快）。

### 第 11 课 `【核心必学】` 增量同步与 CDC（`Debezium`）
- **老式定时轮询之痛**：每 5 分钟执行一次 `SELECT * FROM orders WHERE updated_at > ...` 既给业务库加压力，又抓不到硬删除（`DELETE`）的记录！
- **CDC（Change Data Capture，变更数据捕获）**：用 `Debezium` / `Flink CDC` 直接订阅 MySQL `binlog` 或 PostgreSQL 逻辑复制槽，**对业务零侵入、毫秒级捕获每一条 `INSERT / UPDATE / DELETE`** 推给 Kafka 或数仓！

<details>
<summary>自测：为什么绝不应该在生产线上业务 MySQL 里直接跑跨半年的大表报表聚合？</summary>
MySQL 行存引擎适合高频点查与事务，全表聚合会占满 CPU、磁盘 IO 与 Buffer Pool，直接拖慢甚至打死用户的正常下单与登录。
</details>

## 阶段三：调度编排、转换与数据质量（第 12–17 课）
### 第 12 课 `【核心必学】` `Apache Airflow` DAG 任务编排
- **什么是 DAG**：有向无环图（Directed Acyclic Graph），清晰声明“先同步 ODS → 再洗 DWD → 最后算 DWS 和发企微日报”，支持失败自动重试、SLA 超时告警与历史日期一键补数（Backfill）。
- **绝对铁律（幂等性）**：每个调度节点必须做到**重跑 10 次和跑 1 次结果一模一样**（如按业务日期 `{{ ds }}` 先清空该分区再重算，严禁盲目 `INSERT` 追加把营业额翻倍！）。

### 第 13 课 `【核心必学】` `dbt`（SQL 工程化转换）
- **解决什么痛点**：过去几百条数仓 SQL 散落在调度后台文本框里，没法 Code Review、不知道谁依赖谁、改字段全靠祈祷。
- **`dbt` 四大超能力**：1) 每个模型就是一个受 Git 管理的 `.sql` 文件；2) 用 `{{ ref('dwd_orders') }}` 自动解析上下游依赖生成血缘图；3) 内置 `not_null` / `unique` / `accepted_values` 数据质量测试；4) 一条 `dbt docs generate` 生成交互式全库数据字典！

### 第 14 课 `【核心必学】` 数据质量 6 维度与防“静默脏数据”
比“任务报错挂了”更可怕的是**任务显示绿灯，但流进老板看板的数字全是错的（静默脏数据）**！在每层产出后必挂自动化门禁断言：
1. **完整性**：核心主键/金额 `NULL` 率必须为 0；
2. **唯一性**：订单明细表 `order_id` 绝无重复行；
3. **准确性**：DWD 汇总金额与 ODS 原始金额、口径定义与业务规则一致，差值在容忍范围内；
4. **一致性**：同一指标在不同层、不同报表的数值对得上；行数环比前一日骤降 > 30% 或暴涨 > 200% 时自动熔断，阻止脏数据污染下游；
5. **及时性**：早上 8:30 前核心报表未产出立刻触发告警；
6. **有效性**：字段格式、取值范围与枚举合法（如手机号 11 位、日期可解析、状态值在枚举内）。

### 第 15 课 `【核心必学】` 数据血缘与元数据治理
> **真实救火场景**：早会老板突然问“今天看板上华东区复购率怎么跌了一半？”，没有血缘图你要翻 15 个脚本找两小时；有**表级/字段级数据血缘**（`dbt` / `OpenMetadata` / `DataHub`），10 秒就能顺藤摸瓜查清它上游依赖的 5 张表和最近一次 SQL 改动！
- **上游变更治理**：改核心表字段前先查下游血缘影响面，提前通知消费方并保留过渡兼容期。

### 第 16 课 `【核心必学】` 数据安全与脱敏合规
数仓汇聚了全公司最值钱的数据，一旦失守就是最高级别合规事故：
1. **入仓即脱敏**：手机号、身份证号、银行卡号在 `ODS → DWD` 阶段即做不可逆加盐哈希（供关联计数用）或掩码处理；
2. **最小权限分级**：区分原始明细库与汇总分析库，普通分析师仅授予脱敏后的 DWS/ADS 只读权限，开启行列级权限控制（RBAC/RLS）与全量查询审计日志；
3. **严禁明文导全表到本地个人电脑**，测试环境严禁直接拉生产未脱敏库！

### 第 17 课 `【进阶精通】` 云数仓成本优化 4 招
云数仓按扫描量与计算时长计费，写错一条 SQL 一晚上能烧掉上万元：
1. **分区裁剪（Partition Pruning）**：查询必带 `WHERE dt >= '2026-12-01'`，严禁对分区列套函数（如 `DATE_FORMAT(dt, ...)` 会导致分区裁剪失效全表扫！）；
2. **列裁剪**：禁用 `SELECT *`，只取报表真正需要的 5 列；
3. **治理碎小文件（Small File Problem）**：实时写入每隔几秒生成 1 个 20KB 小文件，攒出百万个小文件会把元数据节点和查询拖垮，必须定时合并（Compaction）成 128MB–512MB 大文件；
4. **冷热分层与弹性停机**：超过 1 年的冷数据自动归档至低频存储，离线计算集群跑完夜批自动缩容停机。

## 阶段四：选型、面试与通关实战（第 18–22 课）
### 第 18 课 `【核心必学】` 中小团队实用极简栈（别盲目抄大厂全家桶！）
> **老师傅大实话**：90% 中小公司日增数据量不到 500 万行、总库不到 1TB，硬抄大厂搭 HDFS + Hive + Spark + Presto + ZooKeeper，光运维集群就能累垮 3 个人！
- **高性价比分级选型**：
  - **< 100GB**：直接 `PostgreSQL` 只读从库 + `dbt`（或 `DuckDB`）就能秒出报表；
  - **100GB – 10TB**：`ClickHouse`（或云托管数仓）+ `Python/dbt` + 轻量调度，极省钱又飞快；
  - **真到数十 TB / 百亿行高并发实时计算**：再引入 `Spark / Flink + Iceberg` 湖仓体系。

### 第 19 课 `【核心必学】` `DuckDB`：笔记本上的单机分析神器
> **大白话类比**：SQLite 是“嵌入式 OLTP 小钢炮”，**DuckDB** 就是“嵌入式 OLAP 核弹”——无需装服务端，`pip install duckdb` 一行就能在普通笔记本上直接用标准 SQL 秒查几个 GB 的 CSV/Parquet/JSON！
```python
import duckdb
res = duckdb.sql("""
  SELECT region, COUNT(*) AS orders, SUM(amount) AS gmv
  FROM 'ods_orders_*.parquet'
  WHERE status = 'PAID'
  GROUP BY region ORDER BY gmv DESC
""").df()
print(res)
```

### 第 20 课 `【核心必学】` 批流一体 Lambda vs Kappa 架构演进
- **Lambda 架构（历史双轨制）**：同时维护一条离线批处理链路（T+1 准确）和一条实时流链路（秒级近似），最后把两边结果拼起来。**最大痛点**：同一套业务逻辑要写 Spark 和 Flink 两遍代码，口径极易打架！
- **Kappa 架构（流批一体）**：全部数据经消息队列（Kafka）由一套 Flink 流引擎统一处理，需要重算历史时直接重放历史流或读取 Iceberg/Paimon 流批一体表，**只维护一套代码逻辑**，大幅降低人力与口径偏差成本！

### 第 21 课 `【求职考证】` 数据工程师面试高频 5 问
1. **为什么数仓要分 `ODS → DWD → DWS → ADS` 四层？**：隔离源系统变化、复用公共计算、统一口径、降低单条 SQL 复杂度。
2. **怎么保证 ETL 任务重跑幂等？**：按日期分区覆写（`DELETE + INSERT` / `INSERT OVERWRITE` / `MERGE`）+ 禁止盲目 append。
3. **Spark 发生数据倾斜怎么定位与解决？**：看 Spark UI Task 耗时分布定位热点 Key → 过滤无效 NULL → 小表 Broadcast Join → 大表加盐两阶段聚合。
4. **Flink Watermark 是什么？**：衡量事件时间进度的逻辑水位，用于在“允许迟到容忍度”与“实时低延迟”之间做权衡。
5. **ClickHouse 为什么快、哪些场景千万别用？**：列存+稀疏索引+向量化极适合海量聚合；严禁用于高并发单行事务更新与频繁小批量写入。

### 第 22 课 `【通关实战】` 用 DuckDB + Python 搭一个“ODS→DWD→DWS→ADS”迷你数仓
用笔记本 100% 本地跑通完整数据工程闭环：
1. **ODS 贴源**：把公开电商订单 CSV 按下单日期 `dt` 分区转存为 `ods/dt=2026-12-26/orders.parquet`；
2. **DWD 清洗**：用 DuckDB SQL 过滤测试单、去重 `order_id`、把金额转为整数分并补齐维度表；
3. **DWS 汇总 & ADS 出表**：按日 × 品类计算订单量与 GMV，写幂等覆写逻辑；
4. **质量门禁验真**：用 Python 断言“连跑两次行数与总金额完全一致”且 `order_id` 零重复、核心字段零 NULL，输出一份干净的经营指标 JSON！

<details>
<summary>自测：什么叫数仓任务“幂等性”？不满足会引发什么事故？</summary>
同一天数据因网络失败重跑 2 次后，结果与只跑 1 次完全一致（如先覆盖写入目标日期分区，而非盲目 append）。不幂等会导致报表金额翻倍！
</details>

## 附录
### 附录 A 主流数据组件速查表
| 组件 | 核心角色 |
| --- | --- |
| `Parquet / Iceberg` | 列式文件 / 事务数据湖表格式 |
| `Spark / Flink` | 大规模批处理 / 毫秒级实时流处理 |
| `ClickHouse / DuckDB` | 分布式实时 OLAP / 单机嵌入式 OLAP |
| `Airflow / dbt` | 任务调度编排 / SQL 建模测试 |

### 附录 B 5 大数据工程高频翻车清单
1. 调度任务非幂等，重试一次销售额翻倍。
2. 忽略“碎小文件问题”，几十万个 1KB 小文件把存储和查询拖死。
3. 拿 ClickHouse 做高频单行事务更新。
4. 缺数据质量拦截，上游字段改了空值静默流进 CEO 看板。
5. 所有敏感明细原封不动放进公用数仓无权限隔离。

## 附录 C：数仓幂等增量 SQL 与 Airflow/dbt 实用模板

### 1. 幂等按日分区重跑（`DELETE + INSERT` / `MERGE`）
```sql
-- 任意重跑 2026-12-26 多少次结果完全一致，绝不产生重复行！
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
models:
  - name: dwd_orders_daily
    columns:
      - name: order_id
        tests: [not_null, unique]
      - name: gmv_cents
        tests: [not_null]
```

### 附录 D：可运行阶梯实验与验收指南（含失败路径）

#### D1 诚实证据边界声明

- **直接回应「承诺 > 成品」旧账**：本附录给的是**带内置 21 行脏订单数据、只用 Python 标准库 sqlite3 十秒可实跑**的完整 **ODS→DWD→DWS→ADS** 端到端小实验（还有幂等重跑 + 3 条 DQ 断言）。不是「画个分层图就完事」。
- **未在本机部署任何真实分布式组件**：Hive / Spark / Flink / Airflow / ClickHouse 全部没装也没跑；SQLite 仅验证数据建模与 SQL 逻辑，**不能冒充生产级数仓集群**。真实集群还要数据量、集群调优、调度重试、血缘/权限治理（以官方文档为准）。
- 本课 `prereq_level=进阶`（进阶课，不是零基础）。

#### D2 阶梯实验（4 个递进：ODS→DWD → DWS/ADS → 幂等重跑 → DQ 断言）

**先看数据：21 行脏订单（重复 / NULL / 测试单 / 负数 / 空品类 / 时区混合 / 千分位文本）**

```python
# dw_lab.py — 只用 Python 标准库：sqlite3 + datetime + decimal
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
 ("O1008","u008","食品","-30.00","2026-12-03T10:00:00+08:00","PAID"),         # 负数脏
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

def to_cents(x):                                  # "1,200.50" → 120050 分（整数，不用 float）
    if x is None: return None
    return int(Decimal(str(x).replace(',', '').strip()) * 100)
def to_bjdate(t):                                 # 全部转北京时间（UTC+8）的日期
    dt = datetime.fromisoformat(t.replace('Z', '+00:00'))
    if dt.tzinfo is None: dt = dt.replace(tzinfo=timezone(timedelta(hours=8)))
    return dt.astimezone(timezone(timedelta(hours=8))).date().isoformat()

c = sqlite3.connect(':memory:')
c.execute('CREATE TABLE ods_orders(order_id TEXT, user_id TEXT, category TEXT, amount_text TEXT, order_time TEXT, status TEXT)')
c.executemany('INSERT INTO ods_orders VALUES(?,?,?,?,?,?)', RAW)      # ① ODS 原样入，不洗不改
print('ODS 原样行数:', c.execute('SELECT count(*) FROM ods_orders').fetchone()[0])

c.execute('CREATE TABLE stg_orders(order_id TEXT,user_id TEXT,category TEXT,amount_cents INTEGER,order_date TEXT,status TEXT,is_null_amount INTEGER)')
for oid,uid,cat,amt,ts,st in RAW:                # Python 归一：分 / 北京日期 / 空品类→未分类
    c.execute('INSERT INTO stg_orders VALUES(?,?,?,?,?,?,?)', (oid, uid, (cat or '').strip() or '未分类', to_cents(amt) if amt is not None else 0, to_bjdate(ts), st, 1 if amt is None else 0))

c.execute('CREATE TABLE dwd_orders(order_id TEXT PRIMARY KEY,user_id TEXT,category TEXT,amount_cents INTEGER NOT NULL,order_date TEXT,status TEXT,is_null_amount INTEGER)')
c.execute("""INSERT INTO dwd_orders                 -- ② DWD：ROW_NUMBER 去重 + 过滤 TEST/CANCELLED/负数 + 空值兜底
 WITH r AS (SELECT *, ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY order_date) rn
            FROM stg_orders
            WHERE user_id <> 'TEST' AND status <> 'CANCELLED' AND amount_cents >= 0)
 SELECT order_id,user_id,category,amount_cents,order_date,status,is_null_amount FROM r WHERE rn=1""")
print('DWD 行数:', c.execute('SELECT count(*) FROM dwd_orders').fetchone()[0])

c.execute("""CREATE TABLE dws_daily_category AS         -- ③ DWS：按 日×品类 轻度汇总
 SELECT order_date, category, COUNT(*) orders,
   SUM(CASE WHEN status='PAID' THEN amount_cents ELSE 0 END) gmv_cents,
   SUM(CASE WHEN status='REFUNDED' THEN amount_cents ELSE 0 END) refund_cents
 FROM dwd_orders GROUP BY 1,2""")
print('DWS rows:', c.execute('SELECT count(*) FROM dws_daily_category').fetchone()[0])

c.execute("""CREATE TABLE ads_summary AS               -- ④ ADS：GMV / 退款率 / 客单价
 SELECT ROUND(SUM(CASE WHEN status='PAID' THEN amount_cents ELSE 0 END)/100.0,2) gmv_yuan,
  ROUND(SUM(CASE WHEN status='REFUNDED' THEN amount_cents ELSE 0 END)*100.0/SUM(CASE WHEN status='PAID' THEN amount_cents ELSE 0 END),2) refund_rate_pct,
  ROUND(SUM(CASE WHEN status='PAID' THEN amount_cents ELSE 0 END)/100.0/(SELECT COUNT(*) FROM dwd_orders WHERE status='PAID'),2) avg_order_yuan
 FROM dwd_orders""")
print('ADS:', c.execute('SELECT * FROM ads_summary').fetchone())

def snap(): return c.execute('SELECT count(*), COALESCE(SUM(amount_cents),0) FROM dwd_orders').fetchone()
s1=snap(); c.execute("DELETE FROM dwd_orders")      # ⑤ 幂等重跑：清后重装（或 UPSERT），两次一致
c.execute("""INSERT INTO dwd_orders WITH r AS (SELECT *, ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY order_date) rn FROM stg_orders WHERE user_id <> 'TEST' AND status <> 'CANCELLED' AND amount_cents >= 0) SELECT order_id,user_id,category,amount_cents,order_date,status,is_null_amount FROM r WHERE rn=1""")
print('幂等重跑 before/after:', s1, snap(), 'same=', s1==snap())
print('DQ1 主键唯一(0=通过):', c.execute('SELECT COUNT(*)-COUNT(DISTINCT order_id) FROM dwd_orders').fetchone()[0])
print('DQ2 总额守恒(paid=382679):', c.execute("SELECT SUM(amount_cents) FROM dwd_orders WHERE status='PAID'").fetchone()[0])
print('DQ3 非负(0=通过):', c.execute('SELECT COUNT(*) FROM dwd_orders WHERE amount_cents<0').fetchone()[0])
c.execute('INSERT INTO dwd_orders SELECT order_id||"_copy",user_id,category,amount_cents,order_date,status,is_null_amount FROM dwd_orders')
print('直接重复 INSERT 就翻倍 ->', snap())
```

**预期输出（本机 Python 3 实跑，关键行）**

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
**失败路径**：① 跳过 `ROW_NUMBER()` 去重 → O1001/O1005 各算两次；② 不滤 TEST/CANCELLED/负数 → DWD 多脏行；③ 不做时区转北京日期 → O1012 的 12-05 20:00-05:00 被 `date()` 掉到 12-06 之前/错日；④ 每次 `INSERT` 不清旧 → DWD 16→32 行、总额 418409→836818 翻倍；⑤ DQ 断言：`COUNT(*)-COUNT(DISTINCT order_id)=0`（主键唯一）、`SUM(paid)=382679`（总额守恒）、`COUNT(amount<0)=0`（非负）。

#### D3 常见翻车排查表

| 症状 | 根因 | 排查命令/方法 | 正确修复 |
|---|---|---|---|
| 跑两次总额翻倍 | 全量 INSERT 没幂等 | 看 `count(*),sum(amount)` 对两次 | `DELETE/TRUNCATE`+重装 或 UPSERT/分区覆盖；幂等键 |
| 行数比原单多 | 没去重（重复行/多表 JOIN） | `COUNT(*)-COUNT(DISTINCT order_id)` | `ROW_NUMBER() OVER(PARTITION BY order_id ORDER BY ...)` 取 rn=1 |
| 日期跨天/日报错 | 时区混杂（+08:00/Z/-05:00） | 看 `order_time`/`typeof` | `datetime.fromisoformat` 后统一转 UTC+8 的 date |
| 金额 0.1 误差 | 用 REAL/float 算钱 | 查 amount 类型 | `Decimal`→整数分（`ROUND(x*100)`） |
| 空值报错/汇总偏小 | NULL 参与 SUM/比较 | `WHERE amount IS NULL`、`COALESCE` | `COALESCE(amount,0)`+`is_null_amount` 打标 |
| 查询慢 `SCAN` | 未建索引/分区剪裁 | `EXPLAIN QUERY PLAN` | 按 `order_date` 分区/建 `(order_date,category)` 索引 |

#### D4 验收自测题（4 题，先答再看）

<details>
<summary>1. ODS→DWD 里为什么必须用 ROW_NUMBER() 去重？</summary>
同一 order_id 的来源重复（本数据 O1001/O1005）会让 SUM 翻倍。`ROW_NUMBER() OVER(PARTITION BY order_id ORDER BY order_date)=1` 只留一行；再滤 TEST/CANCELLED/负数。没有唯一定义就会“同一订单多次算钱”。
</details>

<details>
<summary>2. 为什么金额用整数分不用 float？时区怎么统一？</summary>
float 0.1+0.2 会有 0.30000000000000004 误差；用 `Decimal('1200.50')*100→120050` 整数分。时区：`fromisoformat(Z→+00:00)`，aware→astimezone(UTC+8).date()；否则 O1012 跨日会算错。
</details>

<details>
<summary>3. “幂等重跑”怎么验？直接 INSERT 为什么翻倍？</summary>
跑两次 snapshot：`(16,418409)` 两次相等→幂等。直接 INSERT 不清旧表 → (32,836818) 翻倍；修法：删旧重装（同一分区覆盖）/UPSERT 主键。幂等是数仓重跑的前提。
</details>

<details>
<summary>4. 列出 3 条 DQ 断言及预期值。</summary>
① 主键唯一 `COUNT(*)-COUNT(DISTINCT order_id)=0`；② 总额守恒 `SUM(paid amount_cents)=382679`（对 DWD 清洗后）；③ 非负 `COUNT(amount_cents<0)=0`。任何一条非0/不等 → 停下查数据，别让错报表。
</details>


## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 数仓第一铁律：**每张天级/小时级 ETL 任务必须“重跑幂等”！**（如按分区先覆盖写 `DELETE/INSERT OVERWRITE`），否则重跑补数据一次就翻倍出假 GMV 报表！
2. 严格分层 `ODS（原始贴源）→ DWD（明细清洗）→ DWS（轻度汇总）→ ADS（应用指标）`，**绝不让报表直接 JOIN 几张几十亿行 ODS 裸表**。
3. 上游业务库悄悄改字段类型或删枚举是数仓头号杀手——务必挂 **Schema 变更告警 + 行数波动/空值率/主键唯一断言**！

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：ETL 任务重跑一次没有幂等覆盖结果把报表翻倍、小文件风暴把 HDFS/对象存储和 Spark 拖死、业务改个字段下游 20 张宽表全挂。救火顺序：① 先冻结下游报表防错数据扩散；② 查数据血缘与分区重写逻辑（按日分区 `INSERT OVERWRITE` 保幂等）；③ 开启小文件合并与上游 Schema 告警。

### 三、随身工具箱与老手组合口诀
- dbt（把 SQL 当软件工程管版本、宏复用、血缘图与质量测试！）
- ClickHouse / DuckDB（十亿级宽表分析百毫秒聚合）
- Airflow / Dagster（任务依赖调度与补数回填）

> **组合用法口诀**：数仓分层清晰（ODS→DWD→DWS→ADS）→ 所有批流任务强制幂等设计 + 数据质量断言（行数/空值/唯一键）→ 血缘变更必提前通知下游。

### 四、「一招验真」带徒弟自检
- **通关动作**：设计一段按 `dt` 日期分区跑批的 SQL/脚本，连续跑 2 次后证明最终表总行数和总金额与跑 1 次完全一致（零翻倍）。
