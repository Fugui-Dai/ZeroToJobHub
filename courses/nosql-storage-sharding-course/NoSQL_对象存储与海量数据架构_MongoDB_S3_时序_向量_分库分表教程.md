# NoSQL、对象存储与海量数据架构：MongoDB / S3・MinIO / 时序库 / 向量库 / 分库分表

> **官方权威文档直链**（适配基线：`MongoDB 8.x · S3 API / MinIO · TimescaleDB · pgvector / Milvus / Qdrant` · 核验 `2026-12`）：[MongoDB 官方文档](https://www.mongodb.com/docs/) · [MinIO S3 兼容文档](https://min.io/docs/minio/container/index.html) · [TimescaleDB 文档](https://docs.timescale.com/) · [pgvector 官方仓库](https://github.com/pgvector/pgvector) · [Qdrant 文档](https://qdrant.tech/documentation/) · [Apache ShardingSphere](https://shardingsphere.apache.org/)
> *安全提示：所有数据库与 MinIO 控制台严禁无鉴权暴露公网；对象存储桶（Bucket）默认设**私有**，敏感文件一律走临时预签名 URL！*

> **前置知识与本课定位**：请先掌握 [《MySQL 零基础》](../mysql-zero-to-job/MySQL零基础到精通完整教程.html) 或 [《PostgreSQL》](../postgresql-course/postgresql_complete_course.html)。**千万别为了装高级瞎上 NoSQL 或分库分表**——本课先帮你建立铁律：**80% 业务一台健康调优的 PostgreSQL/MySQL 就能撑很多年**，然后再精准教你剩下 20% 场景怎么选、怎么建、怎么迁！

## 阶段一：存储选型全景（第 1–4 课）

### 第 1 课 `【核心必学】` 破除迷信：为什么不要“一上来就 MongoDB + 分库分表”？
盲目上分布式数据库带来的代价是：跨表 JOIN 消失、分布式事务难写、排查复杂、成本翻倍。**铁律**：先用单机 RDBMS + 合理索引 + 读写分离 + Redis 缓存，真到瓶颈（单表数千万行写打满、非结构化文件、海量时序或向量检索）再引入专用引擎！

### 第 2 课 `【核心必学】` 互动选型矩阵：什么数据该放什么库？
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `storage_chooser_lab`。

### 第 3 课 `【核心必学】` **黄金原则：图片 / 视频 / PDF 绝不要塞进 MySQL `BLOB` 字段！**
塞进数据库会导致备份体积爆炸、缓冲池被大字段冲垮、带宽昂贵。数据库里**只存元数据（URL/Object Key、大小、MIME、SHA-256、归属人）**，文件本体一律存 **对象存储（S3 / 阿里云 OSS / 腾讯云 COS / 自建 MinIO）**！

### 第 4 课 `【核心必学】` 持久化 vs 缓存 vs 检索：多引擎组合的“主账本”思维
永远指定**唯一真实数据源（Source of Truth）**（通常是 RDBMS）。Elasticsearch、Redis、向量库都是**可从主账本重建的派生索引**——这样哪怕派生库炸了，也能全量重建不丢钱！

## 阶段二：MongoDB 文档数据库实战（第 5–9 课）

### 第 5 课 `【核心必学】` 文档模型核心抉择：内嵌（Embed）vs 引用（Reference）
- **内嵌**（适合一对少、一起读、不无限膨胀）：收货地址快照、订单项。
- **引用**（适合一对多/无限增长、独立更新）：用户与百万条评论、商品与库存。
- **致命坑**：单个 BSON 文档硬上限 **`16 MB`**！绝不要把“所有评论”塞进文章数组里无限 `push`！

### 第 6 课 `【核心必学】` 复合索引（ESR 法则）与聚合管道（Aggregation）
记忆口诀 **ESR**：复合索引字段顺序遵循 **`E`quality（等值） → `S`ort（排序） → `R`ange（范围）**。用 `$match`（尽量放最前走索引）→ `$group` → `$project` 实现统计报表。

### 第 7 课 `【核心必学】` 多文档事务与 MongoDB 副本集（Replica Set）
MongoDB 4.0+ 副本集支持多文档 ACID 事务，但性能损耗大于单文档原子更新（`$inc`、`$addToSet`）。设计模式优先用**单文档原子操作**覆盖业务一致性。

### 第 8 课 `【核心必学】` MongoDB vs PostgreSQL `JSONB`：什么时候直接用 PG 就够了？
如果你的核心业务仍是强关联事务（订单、财务），只是偶尔需要存动态表单配置或扩展属性，**PostgreSQL `JSONB` + GIN 索引** 往往让你少维护一整套数据库集群！

### 第 9 课 `【核心必学】` MongoDB 生产防坑：连接池、TTL 索引与无鉴权勒索
给日志/临时会话加 **TTL 索引**自动过期清理；生产务必开启 SCRAM 认证 + TLS + 私有子网隔离，并用 `explain("executionStats")` 盯死 `COLLSCAN`（全表扫描）。

## 阶段三：对象存储 S3 / OSS / MinIO 工程实战（第 10–14 课）

### 第 10 课 `【核心必学】` 对象存储的核心真相：扁平 Key-Value，没有真正的文件夹
`avatars/2026/u42.png` 只是一个带斜杠的字符串 Key；所谓“文件夹”只是控制台按前缀 `/` 折叠显示。本地开发推荐用 **MinIO** 1 分钟启动 S3 兼容环境，上线无缝切换到 AWS S3 / OSS / R2！

### 第 11 课 `【核心必学】` **高性能上传正道：服务端签预签名 URL（Presigned URL）客户端直传！**
- ❌ 错误：前端把 500MB 视频传给后端服务器 → 后端再转发 OSS（占双倍带宽、打爆后端内存！）。
- ✅ 正确：前端向后端申请一次性临时签名（限定大小/MIME/路径/5 分钟过期）→ **浏览器直接上传对象存储** → 回调后端校验入库。

### 第 12 课 `【核心必学】` 大文件分片上传（Multipart Upload）与断点续传
超过 `100 MB` 的文件按 `5–10 MB` 分片并发上传；记录已成功 `ETag` 实现断网续传，并配置**生命周期规则**自动清理未完成的残余分片（防白交存储费！）。

### 第 13 课 `【核心必学】` 权限安全、防盗链与图片处理 CDN
私有 Bucket（证件/合同/账单）访问必须经后端鉴权后签发短期下载 URL；公开素材走 CDN 缓存 + `Cache-Control: immutable` + 版本号 Key（`logo.v2.png`），严禁传可执行 HTML/SVG 造成同域 XSS（或强制独立静态域名与 `Content-Disposition: attachment`）！

### 第 14 课 `【核心必学】` 跨云备份、版本控制与防误删（Object Lock）
核心备份桶打开 **Versioning + Lifecycle 归档 + WORM 不可变锁定**——哪怕运维密钥失窃，攻击者也无法彻底销毁备份！

<details>
<summary>自测：为什么用户上传 1GB 视频文件时，推荐“预签名 URL 前端直传”而不是先发给业务后端？</summary>
先发给后端会让业务服务器承受双倍网络带宽、磁盘/内存临时缓存压力和请求超时风险；直传对象存储把流量压力直接卸载给高吞吐的对象存储集群，后端只做轻量的权限校验与签发。
</details>

## 阶段四：时序数据库与 AI 向量数据库（第 15–19 课）

### 第 15 课 `【核心必学】` 时序数据特征：高写入、只追加、按时间范围聚合
服务器监控指标（CPU/延迟）、IoT 传感器、K 线行情都属于时序数据。核心特征是**几乎不随机 `UPDATE`**、按时间窗 `time_bucket` 降采样聚合、老数据自动压缩与淘汰。

### 第 16 课 `【核心必学】` 主流时序引擎选型：`TimescaleDB` / `ClickHouse` / `InfluxDB` / `Prometheus`
- 已有 PG 技术栈：**TimescaleDB**（超级表 Hypertable + 自动分区压缩，SQL 零学习成本！）。
- 海量日志/APM/宽表分析：**ClickHouse**（列存压缩率极高、聚合快到飞起）。
- K8s 监控指标：**Prometheus / VictoriaMetrics**。

### 第 17 课 `【核心必学】` 向量数据库核心原理：Embedding 与余弦相似度 / HNSW
大模型把文本/图片变成几百到几千维浮点向量，业务要找“语义最像的前 10 条”。精确扫描太慢，生产使用 **HNSW（分层可导航小世界图）** 或 **IVFFlat** 近似最近邻（ANN）索引。

### 第 18 课 `【核心必学】` 向量存储选型：`pgvector` vs `Qdrant` vs `Milvus`
- **百万级向量内** + 需要和业务表 `JOIN` 权限过滤（“只搜本租户可见文档”）：**首选 PostgreSQL + `pgvector`**（省一套中间件！）。
- **千万级到十亿级专职向量检索**：**Qdrant / Milvus** + 混合检索（BM25 关键词 + 向量召回 + RRF 融合排序）。

### 第 19 课 `【核心必学】` AI 时代文档检索防漏权：元数据过滤必须在检索时生效
千万不要先召回全公司 Top 50 再在后端丢掉无权限的 48 条（结果只剩 2 条甚至答错！）；要把 `tenant_id` / `acl_role` 设为**向量库的预过滤元数据条件**。

## 阶段五：读写分离、分库分表与无停机迁移（第 20–24 课）

### 第 20 课 `【核心必学】` 数据库扩容阶梯（别跳级！）
1. **优化 SQL 与索引** → 2. **加 Redis 缓存** → 3. **垂直升级 SSD/内存** → 4. **冷热数据归档 / 分区表（Partition）** → 5. **一主多从读写分离** → 6. **按业务域垂直拆库** → 7. **万不得已再水平分库分表！**

### 第 21 课 `【核心必学】` 读写分离最大坑：主从复制延迟（写完立刻读不到！）
用户刚提交订单跳转到订单页，从库还没同步过来显示“订单不存在”！解决：**强一致读走主库**（如支付后/修改后 2 秒内强制主库读）、或按会话记录 LSN/GTID 位点等待追平。

### 第 22 课 `【核心必学】` 水平分库分表核心：分片键（Shard Key）选错满盘皆输
- 按 `user_id` 分片：C 端查“我的订单”极快；但运营后台查“昨天全平台订单”会**全库广播（散射聚合）**！
- **解法**：**核心交易库按 `user_id/order_id` 分片（并把 `user_id` 基因嵌入 `order_id`）**，运营统计/多维检索同步到 **ClickHouse / Elasticsearch** 异构读库！

### 第 23 课 `【核心必学】` 线上大表无停机迁移（Expand-Contract 四步法 + 双写校验）
1. **建新表/加新字段**（兼容旧代码）；2. **双写**（写旧同时写新）+ 后台任务回填历史数据；3. **灰度对比校验**（旧读 vs 新读 diff 为 0）；4. **切读到新表** → 观察一周 → 停止双写 → 归档旧表。

### 第 24 课 `【核心必学】` 分布式 NewSQL 趋势简介：`TiDB` / `CockroachDB`
当业务真的需要“水平扩展 + 强一致分布式事务 + 标准 SQL 协议”且预算充足时，了解 **TiDB**（兼容 MySQL 协议）与 **CockroachDB**（兼容 PG 协议），不必再手写极其痛苦的 Sharding 代码！

<details>
<summary>自测：订单表按 user_id 水平分 16 张表后，客服想用“下单手机号”查订单变慢怎么办？</summary>
查非分片键会触发跨 16 张表的广播扫描。工程正道是：建轻量的“索引映射表”（phone -> user_id），或通过 Binlog/CDC 将宽表数据异步同步到 Elasticsearch 专供客服多维度检索。
</details>

## 附录 A：主流存储引擎容量与延迟量级速查
- **Redis**：内存 µs–1ms，适合热点缓存/会话/计数器（注意成本与淘汰策略）。
- **MySQL / PG**：NVMe 索引读 1–10ms，单机稳妥支撑千万级行数（取决于索引与内存命中率）。
- **S3 / OSS / MinIO**：高吞吐几十–百毫秒首字节，单对象可达 TB 级，成本远低于数据库硬盘。
- **ClickHouse**：列存扫数亿行聚合百毫秒级，但**严禁高频单行 UPDATE/DELETE**！

## 附录 B：配套阅读路径
- 上游基础：[《MySQL》](../mysql-zero-to-job/MySQL零基础到精通完整教程.html) · [《PostgreSQL》](../postgresql-course/postgresql_complete_course.html) · [《Redis》](../redis-zero-to-job/Redis与后端开发零基础到精通完整教程（全68课）.html)
- 下游进阶：[《分布式系统深入》](../distributed-systems-consensus-course/分布式系统深入_CAP_Raft_分布式锁_事务_幂等与容错教程.html) · [《数据工程与数仓》](../data-engineering-warehouse/数据工程与数据仓库_Spark_Flink_Airflow_ClickHouse教程.html)

### 附录 C：S3 / MinIO 私有桶预签名 URL 与 MongoDB 索引实操模板

```python
# 1) 私有对象存储生成 5 分钟过期的预签名下载 URL（不暴露 AK/SK 与公共读）
# pip install boto3（仅示例；生产凭证走环境变量或 IAM Role）
import os
import boto3

s3 = boto3.client(
    "s3",
    endpoint_url=os.environ["S3_ENDPOINT"],
    aws_access_key_id=os.environ["S3_ACCESS_KEY"],
    aws_secret_access_key=os.environ["S3_SECRET_KEY"],
)

presigned = s3.generate_presigned_url(
    ClientMethod="get_object",
    Params={"Bucket": "private-invoices", "Key": "2026/12/inv_1001.pdf"},
    ExpiresIn=300,  # 5 分钟自动失效
)
print(presigned)
```

```javascript
// 2) MongoDB：为高频查询建立复合索引（ESR 原则：Equality → Sort → Range）
db.events.createIndex({ tenant_id: 1, event_type: 1, created_at: -1 });

// 用 explain("executionStats") 确认走 IXSCAN 且 totalDocsExamined 接近 nReturned
db.events
  .find({ tenant_id: "t_01", event_type: "pay_ok" })
  .sort({ created_at: -1 })
  .limit(20)
  .explain("executionStats");
```

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 数据库扩容千万别跳级！按顺序榨干前一步：**慢 SQL 与索引 → Redis 缓存 → 升级 SSD/内存 → 历史冷热归档分区 → 读写分离 → 最后才是水平分库分表！**
2. 图片、视频、PDF 绝不进 MySQL `BLOB`！统一丢对象存储并用 **服务端签预签名 URL 让客户端直传**，省掉业务服务器双倍带宽。
3. MongoDB 复合索引牢记 **ESR 法则（等值 → 排序 → 范围）**；单个文档绝不能无限 `push` 评论突破 `16MB` 上限！

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：把强事务财务账本硬塞进 MongoDB 导致对账灾难、对象存储桶设成公共读泄露百万用户身份证、没想好分片键就强行分库分表查询全变广播。救火顺序：① 先查公网桶 ACL 立即改私有 + 预签名 URL 访问；② 能垂直拆库和加读写分离绝不早分表；③ 分片键必贴合最核心高频查询。

### 三、随身工具箱与老手组合口诀
- MinIO（本地 Docker 1 分钟起 100% S3 兼容对象存储联调）
- MongoDB Compass / explain("executionStats")（一眼抓全表扫描 `COLLSCAN`）
- pgvector / ClickHouse（先评估能否少维护一套中间件！）

> **组合用法口诀**：关系/财务账本守 PostgreSQL/MySQL → 大文件放 S3/MinIO 私有桶 → 文档/日志/时序/向量各归其位并用冷热归档控存储成本。

### 四、「一招验真」带徒弟自检
- **通关动作**：演示用 MinIO/S3 私有桶生成一个 5 分钟过期的预签名下载 URL，验证 5 分钟内可下载且去掉签名参数后直接返回 `403 AccessDenied`。
