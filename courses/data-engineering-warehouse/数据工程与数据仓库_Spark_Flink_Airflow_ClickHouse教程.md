# 数据工程与数据仓库：Spark / Flink / Airflow / ClickHouse（22 课 + 2 附录）

> **官方权威文档直链**（适配基线：`Spark · Flink · Airflow · ClickHouse · dbt` · 核验 `2026-12`）：[Apache Spark](https://spark.apache.org/docs/latest/) · [Apache Flink](https://flink.apache.org/) · [Apache Airflow](https://airflow.apache.org/docs/) · [ClickHouse 文档](https://clickhouse.com/docs) · [dbt 文档](https://docs.getdbt.com/)
> *安全提示：分析集群同样严禁裸露公网与混入明文生产 PII 数据；对大表跑批测试先用抽样小分区防爆内存与算力账单。*

> **前置知识与本课定位**：请先掌握 [《数据分析 Excel/SQL/Pandas》](../data-analysis-excel-bi/数据分析与办公自动化_Excel_SQL_Pandas_BI教程.html) 与基础 [《MySQL》](../mysql-zero-to-job/MySQL零基础到精通完整教程.html)/[《Linux》](../linux-ubuntu-course/Linux_Ubuntu_零基础到求职完整教程.html)。数据分析师负责“看懂结果”，**数据工程师负责铺好每天稳定流转亿级数据的管道和仓库！**

## 阶段一：数仓认知与经典分层（第 1–5 课）
### 第 1 课 `【核心必学】` OLTP（业务库）vs OLAP（分析库）
绝别直接在大几亿行的线上交易 MySQL 上跑全表 `GROUP BY` 报表——会把用户下单拖挂！业务库追求**高并发单行读写（行存）**，分析库追求**海量聚合扫描（列存）**。
### 第 2 课 `【核心必学】` ETL vs ELT 与现代数据栈
以前先洗再存（ETL）；如今存储便宜，流行先抽进湖仓再靠 SQL/`dbt` 转换建模（ELT）。
### 第 3 课 `【核心必学】` 数仓经典四层架构（`ODS → DWD → DWS → ADS`）
`ODS`（原汁原味贴源备份）→ `DWD`（清洗去重明细宽表）→ `DWS`（按天/品类轻度汇总）→ `ADS`（直接喂看板的应用指标层）。
### 第 4 课 `【核心必学】` 维度建模：事实表、维度表与星型模型
订单流水是**事实表**（数字可加），商品/门店/日期是**维度表**（描述属性）。记住：**指标口径必须写进统一字典，避免两个部门算出来的“GMV”差 300 万！**
### 第 5 课 `【核心必学】` 缓慢变化维（SCD Type 1 / Type 2）
客户搬家换城市了，去年的历史订单算老城市还是新城市？用拉链表/SCD2 记录 `valid_from / valid_to` 即可精准回溯历史真相！

## 阶段二：列存存储与批流引擎（第 6–11 课）
### 第 6 课 `【核心必学】` 现代文件格式：`Parquet` 与列式压缩
相比 CSV，**Parquet** 按列存储 + 强压缩 + 自带 Schema 类型，查询只读需要的 2 列，速度常快 **10–50 倍**！
### 第 7 课 `【进阶精通】` 数据湖表格式（`Iceberg` / `Delta` / `Hudi`）
给对象存储上的海量 Parquet 加上 ACID 事务、时间旅行回滚与 Schema 演化能力。
### 第 8 课 `【进阶精通】` `Apache Spark` 分布式批处理直觉
理解 Driver / Executor、`Transformation`（懒加载）vs `Action`（真正触发计算）、宽依赖 **`Shuffle`（最慢瓶颈！）** 与数据倾斜治理（加盐打散热点 Key）。
### 第 9 课 `【进阶精通】` `Apache Flink` 实时流处理核心
万物皆流：区分事件时间（Event Time）vs 处理时间、`Watermark` 水位线（处理网络迟到数据！）、窗口聚合与 Checkpoint 端到端一致性。
### 第 10 课 `【核心必学】` 实时极速 OLAP：`ClickHouse`
MergeTree 引擎 + 向量化执行，让十亿行日志/看板查询在毫秒到秒级返回！**避坑**：别把它当 MySQL 做高频单行 `UPDATE / DELETE`！
### 第 11 课 `【核心必学】` 增量同步与 CDC（`Debezium`）
监听数据库 binlog 捕获新增/变更/删除事件，零侵入实时推向 Kafka / 数仓。

<details>
<summary>自测：为什么绝不应该在生产线上业务 MySQL 里直接跑跨半年的大表报表聚合？</summary>
MySQL 行存引擎适合高频点查与事务，全表聚合会占满 CPU、磁盘 IO 与 Buffer Pool，直接拖慢甚至打死用户的正常下单与登录。
</details>

## 阶段三：调度编排、转换与数据质量（第 12–17 课）
### 第 12 课 `【核心必学】` `Apache Airflow` DAG 任务编排
定义有向无环图（依赖关系、重试、告警、补数 Backfill）。**铁律**：每个任务必须设计成 **幂等（重跑 3 次结果和跑 1 次完全一样，绝不把数据翻倍！）**。
### 第 13 课 `【核心必学】` `dbt`（SQL 工程化转换）
像写软件一样写 SQL 数仓模型：Git 版本控制、Jinja 宏复用、自动依赖血缘图与断言测试！
### 第 14 课 `【核心必学】` 数据质量 6 维度与防“静默脏数据”
完整性、唯一性、准确性、一致性、及时性、有效性。每次产出自动校验：行数骤降 > 30%、主键重复、核心字段出现 NULL，立刻阻断下游发报！
### 第 15 课 `【核心必学】` 数据血缘与元数据治理
看板数字错了？靠血缘图 10 秒反查它依赖了哪 5 张上游表和哪段 SQL！
### 第 16 课 `【核心必学】` 数据安全与脱敏合规
数仓最容易堆成“全公司隐私裸奔宝库”：入仓即做手机号/身份证哈希或掩码脱敏，按最小权限开列级/行级访问控制。
### 第 17 课 `【进阶精通】` 云数仓成本优化 4 招
分区裁剪（只扫昨天分区！）、选对列存压缩、合并碎小文件（Small File Problem）、离线集群用完自动停机。

## 阶段四：选型、面试与通关实战（第 18–22 课）
### 第 18 课 `【核心必学】` 中小团队实用极简栈（别盲目抄大厂全家桶！）
日增量几百万行内：**PostgreSQL / DuckDB / ClickHouse + Python/dbt + 定时脚本** 就飞快好用，别一上来就硬堆 Hadoop 全家桶！
### 第 19 课 `【核心必学】` `DuckDB`：笔记本上的单机分析神器
免装服务器直接秒查 GB 级 CSV/Parquet，学习 SQL 数仓与数据清洗性价比无敌！
### 第 20 课 `【核心必学】` 批流一体 Lambda vs Kappa 架构演进
理解历史双套维护痛点与现代流批统一趋势。
### 第 21 课 `【求职考证】` 数据工程师面试高频 5 问
数仓分层意义、幂等性怎么保证、Spark 数据倾斜排查、Flink Watermark 原理、ClickHouse 适用与不适用场景。
### 第 22 课 `【通关实战】` 用 DuckDB + Python 搭一个“ODS→DWD→DWS→ADS”迷你数仓
拿一份公开订单 CSV → 转存 Parquet（ODS）→ 清洗去重（DWD）→ 按日/地区聚合（DWS）→ 校验行数与金额守恒并输出 JSON/看板指标（ADS）！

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
