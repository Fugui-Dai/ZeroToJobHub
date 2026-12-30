# NoSQL、对象存储与海量数据架构：MongoDB / S3・MinIO / 时序库 / 向量库 / 分库分表

> **前置知识与本课定位**：请先掌握 [《MySQL 零基础》](../mysql-zero-to-job/MySQL零基础到精通完整教程.html) 或 [《PostgreSQL》](../postgresql-course/postgresql_complete_course.html)。**不要为了装高级瞎上 NoSQL 或分库分表**——本课先帮你建立铁律：**80% 业务一台健康调优的 PostgreSQL/MySQL 就能撑很多年**，然后再精准教你剩下 20% 场景怎么选、怎么建、怎么迁。

## 阶段一：存储选型全景（第 1–4 课）

### 第 1 课 `【核心必学】` 破除迷信：为什么不要“一上来就 MongoDB + 分库分表”？
很多新人为了把简历写得“高大上”，日活才 500 人就急着把订单表拆成 16 个分片、再硬上 MongoDB + Kafka + ES 全家桶——**结果跨表 JOIN 没了、分布式事务写崩了、排查 Bug 查 3 天、云账单还翻 5 倍！**
- **工程铁律**：**80% 中小与成长期业务，一台健康调优的 PostgreSQL / MySQL（配好索引 + 连接池 + 读写分离 + Redis 缓存）就能稳稳扛好几年！**
- **什么时候才真的引入专用引擎？** 只有当你实测遇到以下明确瓶颈之一：① 单表数千万～亿级写打满单机 IO；② 大量非结构化动态文档/音视频文件；③ 千万级高频时序指标只追加写入；④ AI 语义向量近邻召回。
- 

> **主流开发工具 / IDE**：推荐使用 **PyCharm** 或 **VS Code（Python / Jupyter 扩展）**，**勿用系统记事本编写代码**。

### 第 2 课 `【核心必学】` 互动选型矩阵：什么数据该放什么库？
选错存储引擎，后面 90% 的代码都在痛苦地“打补丁”！先记住这张 **10 秒决策表**，再去下方互动选型矩阵亲手练一遍场景题：

| 数据特征 | 首选存储 | 绝对别塞进哪 |
| :--- | :--- | :--- |
| **订单/账本/强事务关联** | PostgreSQL / MySQL | 纯 Redis / 无事务 KV |
| **动态表单/灵活配置** | PG `JSONB` 或 MongoDB | 拆 30 张 EAV 拼凑表 |
| **图片/视频/PDF/安装包** | **S3 / OSS / MinIO 对象存储** | MySQL `BLOB` 字段。 |
| **监控/传感器/K 线时序** | TimescaleDB / ClickHouse | 普通 MySQL 高频混存 |
| **热点会话/排行榜/限流** | Redis | 磁盘关系库高频猛刷 |
| **AI 文本语义相似检索** | `pgvector` / Qdrant / Milvus | `LIKE '%关键词%'` 全表扫 |

<!-- WIDGET:storage_chooser_lab -->

### 第 3 课 `【核心必学】` 黄金原则：图片 / 视频 / PDF 绝不要塞进 MySQL `BLOB` 字段。
把用户上传的 5MB 身份证照片或合同 PDF 直接塞进 MySQL 的 `BLOB` / `MEDIUMBLOB` 列，后果极其惨烈：
1. **备份体积暴涨**：原本 200MB 的纯结构化业务库瞬间变成 **80GB**，每次全备和主从同步直接卡死；
2. **缓冲池被冲垮**：InnoDB 宝贵的 `buffer_pool` 内存被大二进制数据挤满，真正高频的订单索引全被踢回磁盘，全站查询骤慢。
3. **带宽与成本翻倍**：数据库网卡和 SSD 单价远贵于对象存储（常贵 **5–10 倍**）。
- **正确姿势**：MySQL/PG 里**只存轻量元数据**（`object_key`、`file_name`、`size_bytes`、`mime_type`、`sha256`、`owner_id`、`created_at`），文件本体一律放 **S3 / 阿里云 OSS / 腾讯云 COS / 自建 MinIO**。

### 第 4 课 `【核心必学】` 持久化 vs 缓存 vs 检索：多引擎组合的“主账本”思维
一个真实生产系统往往同时跑着 `MySQL + Redis + Elasticsearch + 向量库`——如果四处都在各自修改业务数据，半年后必然出现 **“搜得到但点进去 404”“价格改了但缓存还是旧的”** 的灾难！
- **唯一主账本原则（Source of Truth）**：永远指定 **唯一权威源头**（通常是 RDBMS PostgreSQL / MySQL）负责最终拍板和落盘。
- **派生索引可重建**：Redis 缓存、ES 搜索索引、AI 向量库、ClickHouse 报表库全部视为 **“丢了就能从主账本全量重算重建的派生副本”**（通过事务消息 / Binlog CDC 异步同步！）。
- **排查定力**：一旦两套库数据打架，永远以 **主账本** 为准校准，并优先修同步链路幂等性。
- **反例警告**：双写 `MySQL` + `ES` 却没做重试补偿，ES 网络闪断 1 秒后这条新商品就永久“搜不到了”！

## 阶段二：MongoDB 文档数据库实战（第 5–9 课）

### 第 5 课 `【核心必学】` 文档模型核心抉择：内嵌（Embed）vs 引用（Reference）
学 MongoDB 最容易把关系库思路照搬过来（建 10 个集合每次 `$lookup` 连表），或者反过来把一切全塞进一个文档爆掉 **`16 MB` BSON 硬上限**。

| 判断维度 | 内嵌（Embed） | 引用（Reference） |
| :--- | :--- | :--- |
| **数量关系** | 一对一 / **有明确上限的一对少**（如 1–20 条） | 一对多（**可能无限增长！**）或独立更新 |
| **读写模式** | 几乎总是跟着父文档**一起读出来** | 经常需要单独分页、筛选、按条件改 |
| **典型好例子** | **订单里的收货地址快照、订单项** | 文章与百万条评论、商品与库存流水 |

- **致命坑**：绝不要往用户或文章文档里的 `comments: []` 数组无限 `$push`——涨破 16MB 直接写入失败报错，而且每次追加都导致文档频繁搬迁写放大。

### 第 6 课 `【核心必学】` 复合索引（ESR 法则）与聚合管道（Aggregation）
MongoDB 复合索引顺序背死这 3 个字母——**`ESR` 法则**：
1. **`E`quality（等值精确匹配 `=` / `in`）** 放最前面；
2. **`S`ort（排序字段 `sort`）** 放中间（直接利用索引有序性，消灭昂贵内存排序 `SORT`）；
3. **`R`ange（范围查询 `>` / `<` / `between`）** 放最后面。
- **聚合管道性能顺序**：把 **`$match`（过滤越狠越好）** 和 **`$project`（早丢无关大字段）** 尽量写在管道最开头，这样才能命中索引、少搬内存数据，再进 `$group` 做分组统计。
- **验真习惯**：写完任何高频查询必跟一句 **`.explain("executionStats")`**——死盯 `winningPlan` 必须是 **`IXSCAN`**（严禁 `COLLSCAN` 全表扫描），且 `totalDocsExamined` 尽量接近 `nReturned`。

### 第 7 课 `【核心必学】` 多文档事务与 MongoDB 副本集（Replica Set）
很多人印象还停留在“MongoDB 不支持事务”——**4.0+ 副本集 / 4.2+ 分片集群已支持多文档 ACID 事务**（注意：**单机独立 `standalone` 实例不支持事务！** 本地开发也要起单节点副本集 `rs.initiate()`）。
- **性能取舍真相**：跨多文档事务要维护快照隔离与多锁协调，**延迟和吞吐损耗明显高于单文档原子更新**。
- **老手设计原则**：① 能把“扣库存+记日志”等强原子状态收进同一文档时，优先用 **`$inc` / `$set` / `$addToSet` + 条件查询**（如 `{ stock: { $gte: 1 } }`）实现无事务极速原子更新；② 真正涉及跨集合资金/扣减一致性时，老老实实开事务（或仍交由 PG/MySQL 处理）并配好 `TransientTransactionError` 自动重试。

### 第 8 课 `【核心必学】` MongoDB vs PostgreSQL `JSONB`：什么时候直接用 PG 就够了？
想省掉一套数据库运维人力？先问自己一句：“**我到底需要 MongoDB 的分布式横向分片，还是仅仅想存一点不固定字段的 JSON？**”
- **选 PostgreSQL `JSONB` + `GIN` 索引**：如果核心业务仍是订单、用户、财务强事务关联，只是商品属性/动态表单/Webhook 载荷结构多变——**一张 PG 表同时拥有 ACID 关联事务 + 灵活 JSON 查询**，直接少养一整套 Mongo 集群。
- **选独立 MongoDB 集群**：如果业务天生就是超大量级半结构化文档存储、高并发写入与灵活分片扩展，且团队熟悉副本集/OPS 运维调优。
- **3 分钟对比**：`JSONB` 最大坑是更新一个嵌套小字段也会重写整行触发 MVCC 写放大——如果是**每秒千次高频局部改大 JSON 文档**，再考虑 MongoDB。

### 第 9 课 `【核心必学】` MongoDB 生产防坑：连接池、TTL 索引与无鉴权勒索
公网上“MongoDB 被黑客清空只留一条比特币勒索信”的惨剧几乎年年上演！上线前逐项核对这 **4 道护身符**：
1. **强制开启鉴权 + 私有网段隔离**：开启 `SCRAM-SHA-256` 强密码认证 + TLS 加密 + 安全组禁 `0.0.0.0/0` 开 `27017`。
2. **善用 `TTL` 索引自动扫垃圾**：给验证码、临时会话、过期日志字段建 `createIndex({ expireAt: 1 }, { expireAfterSeconds: 0 })`，后台自动悄悄清理（注意：会有分钟级延迟，业务校验仍要判过期时间）；
3. **盯紧连接池上限与慢查**：合理配 `maxPoolSize` 防止突发流量打爆连接数；开启慢查日志（`slowOpThresholdMs: 100`）；
4. **关注 WiredTiger 缓存比例**：单机容器化部署务必明确限制 `cacheSizeGB`，避免吃光宿主机内存被 OOM Kill。

## 阶段三：对象存储 S3 / OSS / MinIO 工程实战（第 10–14 课）

### 第 10 课 `【核心必学】` 对象存储的核心真相：扁平 Key-Value，没有真正的文件夹
别被云控制台里看起来像 Windows 资源管理器的“目录图标”骗了！**对象存储底层本质是一个扁平的 `Key → Value` 大字典**：`avatars/2026/u42.png` 整串只是一个带斜杠的字符串 Key，并没有真正的父文件夹节点（所以“重命名文件夹”本质是逐个拷贝再删除，极慢！）。
- **本地零成本开发工具 `MinIO`**：用 Docker 1 分钟就能在笔记本起一套 100% 兼容 AWS **S3 API** 的私有对象存储，业务代码用同一套 SDK（`boto3` / `@aws-sdk/client-s3`）——上线时**只改环境变量 Endpoint 与 AK/SK** 就能无缝切到 AWS S3、阿里云 OSS、腾讯云 COS 或 Cloudflare R2。
- **命名规范**：Key 尽量带 `业务/YYYYMM/随机UUID.ext` 前缀，**绝别直接拿用户上传的原始中文文件名当 Key**（易重名覆盖且含路径穿越字符 `../`）。

### 第 11 课 `【核心必学】` 高性能上传正道：服务端签预签名 URL（Presigned URL）客户端直传。
- ❌ **菜鸟写法（双倍带宽惨案）**：用户上传 500MB 视频 → 先塞进你的后端业务服务器（占满 Tomcat/Node 内存与公网入带宽）→ 后端再转发上传到 OSS（再烧一份出带宽），10 个人同时传服务直接 502 宕机。
- ✅ **老手正道（预签名 URL 直传）**：
  1. 前端把“文件名、大小、MIME 类型”发给后端；
  2. 后端校验登录与权限后，用私钥签发一条 **5 分钟过期、限路径、限大小、限 Content-Type** 的临时上传 URL；
  3. **浏览器/App 直接 `PUT` 把文件飞速传进对象存储！**（业务服务器零字节中转）
  4. 上传完成前端通知后端校验对象真实存在并把 `object_key` 写进数据库。
- **别忘配 CORS**：浏览器直传前必须在 Bucket 上精确配置允许你前端域名的跨域规则（`PUT`、`ETag` 暴露头）。

### 第 12 课 `【核心必学】` 大文件分片上传（Multipart Upload）与断点续传
超过 `100 MB` 的视频、安装包或数据备份，一次 `HTTP PUT` 只要网抖一下到 99% 就得重头再来！工业标准方案是 **分片上传（Multipart Upload）**：
1. 后端初始化 `CreateMultipartUpload` 拿到唯一 `uploadId`；
2. 前端把大文件切分成每片 **`5–10 MB`**（S3 规范要求除最后一片外每片 ≥ 5MB），**3–5 片并发上传**；
3. 记录每片返回的 **`ETag`**（用户中途断网重开，只重传还没成功的片），全部传完调 `CompleteMultipartUpload` 合并；
4. **省钱暗坑（必配）**：用户传了一半关掉网页，那些残余碎片会偷偷躺在 Bucket 里 **天天扣你的存储费！** 务必配 **生命周期规则（AbortIncompleteMultipartUpload: 7 天自动清理）**。

### 第 13 课 `【核心必学】` 权限安全、防盗链与图片处理 CDN
对象存储安全翻车几乎全是 **“手抖把桶权限点成了公共读写/公共读”**！
- **分级桶策略**：
  - **私有桶（默认首选）**：存身份证、合同、发票、用户备份——下载时先过自家后端鉴权，再签 **短期（如 5 分钟）预签名下载 URL**。
  - **公开静态桶**：存公开商品主图/前端 JS——套上 **CDN 缓存 + 防盗链 Referer + 带版本号 Key（`logo.v2.png`）+ 强缓存头 `immutable`**；
- **防 XSS 偷袭铁律**：绝不要允许用户上传 **`.html`、`.svg`（里面能藏 `<script>`！）** 并在你主业务域名下内联打开！要么禁止 SVG、要么放完全独立的静态沙箱域名并强制响应头 **`Content-Disposition: attachment` + `X-Content-Type-Options: nosniff`**。

### 第 14 课 `【核心必学】` 跨云备份、版本控制与防误删（Object Lock）
代码删了可以 `git revert`，但生产对象存储里的用户合同/财务凭据一旦被误删或遭遇勒索攻击，没做防线就是彻底灭顶之灾。
- **3 件防死护盾**：
  1. **Versioning（版本控制）**：误覆写或误删只会打上“删除标记”，随时能找回昨天的历史版本；
  2. **Lifecycle（自动冷热分层）**：热数据留标准层（0–30 天）→ 温冷归档转低频/冰川层（常省 **60%–80%** 存储费）；
  3. **`Object Lock`（WORM 不可变锁定，Compliance 模式）**：设定留存期（如 90 天）内 **哪怕是云账号最高管理员或密钥被盗的黑客，也物理上无法彻底删除或篡改该备份对象！**

## 阶段四：时序数据库与 AI 向量数据库（第 15–19 课）

### 第 15 课 `【核心必学】` 时序数据特征：高写入、只追加、按时间范围聚合
服务器 CPU 监控指标、工业/车机 IoT 传感器温湿度、量化行情 K 线都属于典型的 **时序数据（Time-Series）**，它跟普通订单表有 3 个截然不同的脾气：
1. **写极多、几乎不随机 `UPDATE`**：每秒都在按时间戳源源不断只追加（Append-only）；
2. **查必带时间范围 + 聚合降采样**：很少只查“昨天 14:23:05.12 这一条”，而是查“过去 24 小时每 5 分钟平均延迟”；
3. **老数据越陈旧越便宜**：近 7 天保留秒级明细，30 天以前降采样成小时均值并自动压缩淘汰。
- **高基数警报**：不要把每次请求都不一样的随机 ID、UUID 或完整报错长文塞进时序库的 `Tag / Label` 列里——否则索引直接炸爆内存。

### 第 16 课 `【核心必学】` 主流时序引擎选型：`TimescaleDB` / `ClickHouse` / `InfluxDB` / `Prometheus`
选对发动机能省下 90% 硬盘和查询等待时间：

| 引擎 | 最擅长主场 | 关键优点 | 绝对避坑 |
| :--- | :--- | :--- | :--- |
| **`TimescaleDB`** | 团队已在用 PostgreSQL 的物联网/业务时序 | **完全兼容 PG SQL + `time_bucket`**、超表自动压缩分区 | 不必另养新运维栈 |
| **`ClickHouse`** | 海量日志/APM/广告/多维报表宽表分析 | 列存压缩率极高、扫数亿行聚合 **百毫秒级！** | **严禁高频单行 `UPDATE/DELETE`！** |
| **`Prometheus / VM`** | K8s / 主机 / 微服务运维指标监控 | 拉模式抓取 + PromQL 告警生态无敌 | 严禁塞 `user_id` 高基数 Label。 |

- 
### 第 17 课 `【核心必学】` 向量数据库核心原理：Embedding 与余弦相似度 / HNSW
大模型把一段文本、一张图片或一段语音压缩成几百～几千个浮点数字（如 **`1536` 维 `Embedding` 向量**）——语义越接近的东西，在多维空间里 **夹角越小（余弦相似度越接近 `1.0`）**。
- **为什么不用暴力精确全扫？** 100 万条 × 1536 维每次都算余弦，单次查询就要扫好几 GB 内存，延迟直接爆掉。
- **生产标配近似最近邻（ANN）索引**：
  - **`HNSW`（分层可导航小世界图）**：像“高速 → 省道 → 村道”多层跳表一样搜近邻，**召回率高、查询极快（毫秒级！）**，代价是**比较吃内存**且建索引慢一点；
  - **`IVFFlat`**：先聚类成桶再只搜最近几个桶，省内存但调不好参数容易漏召回。
- **切换模型必重建坑**：更换 `Embedding` 模型（哪怕同样是 `1536` 维）后，**新旧向量不在同一语义空间，必须全量重算重灌**，绝不能混存。

### 第 18 课 `【核心必学】` 向量存储选型：`pgvector` vs `Qdrant` vs `Milvus`
AI 项目里别一听到 RAG 就盲目拉起一套庞大的分布式 Milvus 集群！先按真实数据量级冷静选：
- **百万向量以内 + 必须和业务权限表 `JOIN` 联查**（如“只搜本租户、我所在部门可见的文档！”）：**首选 `PostgreSQL + pgvector`（开 `HNSW` 索引）**——**少一套独立中间件，备份/事务/权限一套 SQL 全搞定！**
- **千万级～十亿级专业向量检索**：再上专职向量引擎 **`Qdrant`**（Rust 编写、轻量、元数据过滤强）或 **`Milvus`**（分布式超大规模）。
- **生产召回率杀手锏——混合检索（Hybrid Search）**：纯向量对**专有型号、错误码、人名**经常搜歪！务必配合 **`BM25` 关键词 + 向量召回 + `RRF` 融合排序 + Reranker 重排**，上线前拿黄金题集验召回率 `Recall@K`。

### 第 19 课 `【核心必学】` AI 时代文档检索防漏权：元数据过滤必须在检索时生效
这是企业级 AI 知识库里 **最隐蔽也最致命的安全漏洞**。
- ❌ **错误“后过滤”**：先从全公司向量库里捞出语义最像的 `Top 20` 条（结果里面 18 条是高管薪酬机密），再在后端把无权看的 18 条扔掉 → 不仅**白白浪费召回只剩 2 条烂答案**，一旦某步代码漏判就直接**越权泄密！**
- ✅ **正确“预过滤（Pre-filtering）”**：把 `tenant_id`、`dept_id`、`acl_role` 存成向量库的过滤元数据字段，在 **执行 HNSW/向量检索的同一瞬间先按权限圈定范围**（并给这些过滤列建好索引），既安全又保证稳稳召回满 `Top K` 条合规资料。
- **自测方法**：拿一个“无权看 HR 文档”的测试账号故意问薪酬制度，必须 **100% 召回 0 条且不泄密**！

## 阶段五：读写分离、分库分表与无停机迁移（第 20–24 课）

### 第 20 课 `【核心必学】` 数据库扩容阶梯（别跳级）
每跳过一级，系统复杂度和研发踩坑时间就指数暴涨！老 DBA 扩容永远按这 **7 级台阶** 一步一步来：
1. **优化慢 SQL 与复合索引**（往往 **0 元成本** 快 100 倍）；
2. **加 `Redis` 热点缓存**（挡掉 80% 重复高频读）；
3. **垂直升配 NVMe SSD + 内存**（花点云费立刻多扛 2 年，**最划算！**）；
4. **冷热归档 + 表分区（Partition）**（把 3 年前已完结历史订单挪走归档）；
5. **一主多从读写分离**（读压力分摊给只读从库）；
6. **按业务域垂直拆库**（用户库 / 订单库 / 日志库物理分开互不拖垮）；
7. **万不得已再水平分库分表（Sharding）**——这是最痛的最后一张牌。
- **防误判提示**：别只盯着“表有 2000 万行”就吓坏了——如果单行很小且有良好复合索引，SSD 机器稳稳跑出几毫秒响应；真要盯的是 **CPU / IOPS / 连接数 / 备份耗时** 四项实测指标！

### 第 21 课 `【核心必学】` 读写分离最大坑：主从复制延迟（写完立刻读不到）
最经典的诡异 Bug：“用户刚付完款跳进‘我的订单’页面，页面居然闪出 **‘暂无此订单！’**”——原因就是 `INSERT` 写进了主库，100ms 后跳转请求落到了 **还没追上复制日志（Replication Lag）的只读从库** 上。
- **4 种成熟解法**：
  1. **强一致关键读强制走主库**（如扣款后查余额、防重检查、个人资料刚改完）；
  2. **“写后读我（Read-Your-Writes）”短暂黏主**：记录用户最后一次写时间，接下来 **`2–3 秒`** 内该用户的读请求自动路由回主库；
  3. **按 GTID / LSN 位点等待追平**；
  4. **监控 `Seconds_Behind_Master`**，一旦延迟超阈值自动把该从库摘出读流量池。
- **常见翻车**：把“用户注册时检查邮箱是否已存在”也扔去从库查 → 并发双击瞬间插进两条重复账号！（强唯一性兜底必须靠数据库 **`UNIQUE` 约束**）

### 第 22 课 `【核心必学】` 水平分库分表核心：分片键（Shard Key）选错满盘皆输
水平分片一旦上线，**选错 `Shard Key` 几乎等于宣判架构死刑！**
- **经典两难**：订单表按 **`user_id`** 分片 → C 端买家查“我的订单”秒回；但运营后台查“昨天全平台大促订单列表”、客服按“手机号”查单会触发 **全库广播扫描（Scatter-Gather，16 个库全抖！）**！
- **工业界标准破局招**：
  1. 核心交易 OLTP 库按 **`user_id` 分片**，并巧妙用 **“基因法”把 `user_id` 后几位 hash 嵌进 `order_id` 低位** → 以后用 `user_id` 查还是用 `order_id` 查，都能一发命中同一片。
  2. 所有运营后台、多维检索、客服按手机号查单，**全部走 Binlog/CDC 异步同步到 `Elasticsearch` / `ClickHouse` 异构读库**，绝不骚扰核心交易库。

### 第 23 课 `【核心必学】` 线上大表无停机迁移（Expand-Contract 四步法 + 双写校验）
不要给几千万行的线上核心交易表半夜停机 4 小时导数据！标准大厂无感搬家法——**扩展-收缩四步法（Expand-Contract）**：
1. **Expand（建新结构）**：新建新表或加新兼容字段，老代码继续只读写旧结构，零影响；
2. **双写 + 历史回填**：上线新代码 **“写旧同时异步/同步写新”**，同时跑低速限流后台任务（防打满主库 IO！）把历史旧数据分批搬进新表；
3. **灰度对账校验**：持续抽样/全量跑 **“新读 vs 旧读 Diff”**（只读比对不返回给用户！），直到 **`差异行数 = 0`** 连续跑稳；
4. **Contract（切流与收尾）**：按 `1% → 10% → 100%` 灰度切读流量到新表 → 观察 1 周无异常 → 停写旧表 → 冷备归档再清理。
- **回滚保险丝**：在第 4 步观察期内保持“随时能一秒把读开关切回旧表且旧表数据未丢”，绝不要刚切完 5 分钟就急着 `DROP TABLE old_orders`。

### 第 24 课 `【核心必学】` 分布式 NewSQL 趋势简介：`TiDB` / `CockroachDB`
如果公司业务真的大到了单机 MySQL/PG 彻底扛不住、且既想要 **“自动水平扩缩容”** 又想要 **“跨分片强一致 ACID 事务 + 标准 SQL 协议”**（不想人肉维护痛不欲生的 ShardingSphere 分片路由代码！），重点关注两款标杆 **NewSQL**：
- **`TiDB`**（PingCAP 开源，高度兼容 **MySQL** 协议，HTAP 混合交易分析能力强）；
- **`CockroachDB`**（高度兼容 **PostgreSQL** 协议，主打全球多区域强一致容灾）。
- **理性提醒**：分布式 NewSQL 虽然省掉手写分片，但**跨节点网络延迟通常高于单机库（单次小点查慢 2–5ms）且最低集群硬件成本较高**——中小体量别跟风乱上。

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

### 附录 D：可运行阶梯实验与验收指南（含失败路径）

#### D1 诚实证据边界声明

- 本附录的 Python 3 标准库脚本（`hashlib` / `bisect` / `collections`）是**本机实跑**的输出；它验证**算法与选型直觉**。
- **不是真实集群**：本机没有真实的 MongoDB 多节点副本集/分片集群，也没有跑真实数据迁移与故障演练；MongoDB 的 `$match` 聚合、索引语法只是照官方文档的示意，**未在本机 mongod 上执行**。容量公式是手算估算，不替代压测。不能把本附录称作「生产级精通」。
- 真正上线前必须用 3 节点以上副本集 + `mongos` 分片集群做 `explain("executionStats")`、负载压测和故障切换演练（以 MongoDB 官方文档为准）。

#### D2 阶梯实验（4 个递进：取模 vs 一致性哈希 → 倾斜 → 文档建模 → 容量估算）

**实验 1+2：3→4 节点扩容迁移率 + 分片键选型与热点倾斜计算（直接跑）**

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# shard_lab.py — 只用标准库：hashlib/bisect/collections
import hashlib, bisect
from collections import Counter

KEYS = [f"user:{i}" for i in range(100_000)]       # 10 万个模拟 key
def h(s: str) -> int:                                # 统一哈希到 32-bit 整数
    return int(hashlib.md5(s.encode()).hexdigest()[:8], 16)

def shard_mod(key, n): return h(key) % n             # 朴素取模：node = hash(key)%N

def build_ring(nodes, vnodes=200):                   # 每个物理节点 200 个虚拟节点
    return sorted((h(f"{node}#{v}"), node) for node in nodes for v in range(vnodes))
def shard_ch(key, ring):                             # 顺时针找第一个 vnode
    i = bisect.bisect_left([x[0] for x in ring], h(key))  # ring 已按 hash 排序
    return ring[i % len(ring)][1]

r3, r4 = build_ring(["A","B","C"]), build_ring(["A","B","C","D"])
mig_mod = sum(shard_mod(k,3)!=shard_mod(k,4) for k in KEYS)/len(KEYS)*100  # 取模迁移
mig_ch  = sum(shard_ch(k,r3)!=shard_ch(k,r4) for k in KEYS)/len(KEYS)*100  # 一致性哈希
print("3→4 节点扩容：取模迁移 %.1f%% / 一致性哈希(200 虚拟节点) 迁移 %.1f%%" % (mig_mod, mig_ch))

def skew(fn, keys=KEYS):                             # 最大单片占比 = 最热分片占比
    return max(Counter(fn(k) for k in keys).values())/len(keys)*100
def bad_low_card(k, n=4):                            # 低基数：90% 的 key 都是同一 status
    return 0 if int(k.split(":")[1]) < 90000 else int(k.split(":")[1]) % n
print("低基数分片键（90%% 同值）最大单片占比 %.1f%%" % skew(bad_low_card))
def bad_monotonic(k, n=4):                           # 时间/自增 id 单调递增 → 新数据全挤末尾
    return min(int(k.split(":")[1]) * n // 100000, n-1)
print("单调递增时间分片键 最近 1 万条新增 最大单片占比 %.1f%%" % skew(bad_monotonic, KEYS[90000:]))
print("高基数 user_id 取模 最大单片占比 %.1f%%" % skew(lambda k: h(k)%4))
```

**预期输出（本机 Python 3 实跑，真实粘贴）**

```text
3→4 节点扩容：取模迁移 74.7% / 一致性哈希(200 虚拟节点) 迁移 20.5%
低基数分片键（90% 同值）最大单片占比 92.5%
单调递增时间分片键 最近 1 万条新增 最大单片占比 100.0%
高基数 user_id 取模 最大单片占比 25.2%
```

- **失败路径 1（取模扩容）**：3→4 节点有 **74.7%** key 要搬家（几乎全迁）；一致性哈希只有 **20.5%**（约 1/4，虚拟节点把波动压小）。
- **失败路径 2（低基数）**：按 `status` 分片 90% 同值 → 单片 **92.5%**，一台机器热死。**选错分片键 = 白分片**。
- **失败路径 3（单调时间）**：用 `created_at`/自增 id 分片，最近 1 万条新增全落最后一片 → **100%** 写爆。应当用高基数、均匀、有局部性的 `user_id`（高基数取模约 25.2%）。

**实验 3：文档「嵌入 vs 引用」的 16MB 硬上限（Python 实跑）**

```python
# doc_model_lab.py — 每条评论约 500 字节的粗略体量估算
for n in (100, 10_000, 50_000):
    size = n * 500                               # 字节
    print(n, "条评论 =", round(size/1024/1024, 2), "MB", ">16MB?" , size > 16*1024*1024)
# 订单 + 订单项（一对少）适合内嵌；文章 + 无限评论（一对多、无限增长）必须拆独立集合 reference + article_id 索引
```

预期：`100 → 0.05MB False`、`10000 → 4.77MB False`、`50000 → 23.84MB True`（超过 MongoDB 单文档 16MB 硬上限）。
**规则**：一对少且一起读 → 内嵌（订单项）；一对多无限长/独立更新 → 引用（评论单独集合 `post_id` 建索引 + 分页）；库存扣减用单文档原子 `$inc` 或条件更新，不做读-改-写。

**实验 3b：Redis Key 命名与大 Key / 热 Key 建模正反例对照**

- **好名字**：`业务:对象:ID:字段`，如 `user:1001:profile`、`order:20261227001:items`、`cart:u:1001`——可读、可 grep、可设 TTL，集群同 slot 可用 `{userId}` hash tag。
- **✗ 反例：大 Key（Big Key）**——把一个 `users:all` 的 String 装全站 10 万用户 JSON（读一次锁全网卡、删/过期时阻塞主线程）。✓ 正解：拆 `user:{id}:profile` 小 Hash + `HSCAN` 分批；大集合改 ZSET/分页。
- **✗ 反例：热 Key（Hot Key）**——秒杀 `stock:hot:1` 单 key 被 10 万 QPS 打穿单核。✓ 正解：本地缓存 + 拆分 `stock:hot:1:{0..9}` 多副本 + 限流。
- **✗ 反例：永不过期的巨列表**——`LPUSH feed:global` 无限长（内存爆、O(N) 查改）。✓ 改 `ZSET` + `ZREMRANGEBYRANK` 只留最近 500 条 + TTL。
- **口诀**：键名有命名空间、单 key 体积可控、热 key 分片打散、冷数据设 TTL；上线前用 `redis-cli --bigkeys` / `--hotkeys` 先扫一遍。

**实验 4：ESR 索引 + 容量估算公式**

- **ESR**：复合索引字段顺序 `Equality → Sort → Range`。例如 `db.orders.find({status:"PAID"}).sort({created_at:-1})` → 建 `{status:1, created_at:-1}`（等值字段在前=第一个 E，排序字段 S）；把顺序反过来成 `{created_at:1,status:1}` 会走低效扫描。
- **容量公式**：`需要容量 = 日增数据量 × 留存天数 × 副本数 ÷（单机可用容量 ×（1−安全余量））`。
- 实算（可自己敲）：`daily=20GB, days=365, copies=3, cap=2000GB, usage=0.7` → `20×365×3 = 21900GB`，单机可用 `2000×0.7=1400GB` → **15.6 台**。
- **失败路径**：按 `status` 建单字段索引、或只存 `created_at` 不存范围字段；或忘记副本数 3 倍与 30% 安全余量，买到装不下。

#### D3 常见踩坑排查表

| 症状 | 根因 | 排查命令/方法 | 正确修复 |
|---|---|---|---|
| 加 1 台机 80% key 都搬家 | 用 `hash(key)%N` 取模分片 | 看分片迁移日志；跑本附录脚本 | 一致性哈希 + 虚拟节点 or 预分桶 |
| 一个分片 CPU 100% 其他空转 | 低基数/热点 key 分片（status/城市） | `db.collection.getShardDistribution()`；看最大片 | 改高基数分片键：user_id；热点加随机前缀 |
| 新数据全写最后一片 | 用自增 ID/时间戳单调 key | 看分片数据量分布与写入热点 | 避免单调键，用 `_id hashed` 或散列前缀 |
| 文档越来越大直到报 16MB | 把无限评论嵌进文章数组 | `Object.bsonsize(doc)`；看 `$push` 增长 | 改引用：comments 独立集合 + post_id 索引 |
| 查询很慢 `COLLSCAN` | 缺索引/索引前缀没按 ESR | `explain("executionStats")` 看 COLLSCAN | 按 ESR 建复合索引并核对 `totalDocsExamined` |
| 容量估算买小/买大 | 忘副本数/安全余量/索引体积 | 套公式 `日增×天数×副本÷(单机可用×0.7)` | 留 30% 余量并压测后再扩容 |

#### D4 验收自测题（4 题，先答再看）

<details>
<summary>1. 3 台扩到 4 台：取模分片和一致性哈希各迁移多少？为什么？</summary>
本附录实测 **取模 74.7%**（因为 `hash%N` 的 N 变了几乎所有桶号都变）；**一致性哈希 20.5%**（≈1/4，只有落在新增节点的虚拟节点区间的 key 要搬）。设计取舍：一致性哈希虚拟节点多、实现复杂但扩容省搬数据；小规模可用预分桶。
</details>

<details>
<summary>2. 用 status（90% 都是 PAID）做分片键会出什么问题？怎么修？</summary>
**最大单片占比 92.5%**，形成热点，单机 CPU/IO 打满。改选高基数、均匀、有局部性的 `user_id` 等；热点大 key 可加 hash 前缀/拆桶。用本附录 `skew()` 或真实 `getShardDistribution()` 复测。
</details>

<details>
<summary>3. 为什么文章下的评论量大了不能一直嵌在文章文档里？</summary>
**MongoDB 单文档硬上限 16MB**，实验里 5 万条×500B=23.84MB 直接超限；还会使文档写放大、缓存污染。改引用：`comments` 独立集合 + `post_id` 索引 + 分页查询（`{post_id:1, created_at:-1}`）。一对少且一起读（订单项）才内嵌。
</details>

<details>
<summary>4. `db.orders.find({status:"PAID"}).sort({created_at:-1})` 应建什么索引？顺序怎么写？</summary>
按 **ESR**：等值 E（status）在前、排序 S（created_at）在后 → `{status:1, created_at:-1}`。可 `explain("executionStats")` 看 `totalDocsExamined` 是否大减；顺序颠倒会变低效扫描。设计取舍：复合索引有写入成本，别为每个查询都堆。
</details>


## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. 数据库扩容不要跳级！按顺序榨干前一步：**慢 SQL 与索引 → Redis 缓存 → 升级 SSD/内存 → 历史冷热归档分区 → 读写分离 → 最后才是水平分库分表！**
2. 图片、视频、PDF 绝不进 MySQL `BLOB`！统一丢对象存储并用 **服务端签预签名 URL 让客户端直传**，省掉业务服务器双倍带宽。
3. MongoDB 复合索引牢记 **ESR 法则（等值 → 排序 → 范围）**；单个文档绝不能无限 `push` 评论突破 `16MB` 上限。

### 二、新人最常「交学费」常见问题与排查顺序
> ⚠️ 常见问题：把强事务财务账本硬塞进 MongoDB 导致对账灾难、对象存储桶设成公共读泄露百万用户身份证、没想好分片键就强行分库分表查询全变广播。排查顺序：① 先查公网桶 ACL 立即改私有 + 预签名 URL 访问；② 能垂直拆库和加读写分离绝不早分表；③ 分片键必贴合最核心高频查询。

### 三、随身工具箱与老手组合口诀
- MinIO（本地 Docker 1 分钟起 100% S3 兼容对象存储联调）
- MongoDB Compass / explain("executionStats")（一眼抓全表扫描 `COLLSCAN`）
- pgvector / ClickHouse（先评估能否少维护一套中间件）

> **组合用法口诀**：关系/财务账本守 PostgreSQL/MySQL → 大文件放 S3/MinIO 私有桶 → 文档/日志/时序/向量各归其位并用冷热归档控存储成本。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`S3`** | Simple Storage Service | 对象存储协议标准，用来存图片、视频和备份 |
| **`TTL`** | Time To Live | 生存时间：网络包最多跳多少次，或缓存多久自动过期 |
| **`SSD`** | Solid State Drive | 固态硬盘：无机械转动部件，读写快静音，系统和软件首选装它上面 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`HNSW`** | Hierarchical Navigable Small World | 向量库最常用的高速近邻搜索索引 |
| **`ACID`** | Atomicity, Consistency, Isolation, Durability | 数据库事务四大铁律：要么全成要么全回滚 |
| **`UUID`** | Universally Unique Identifier | 随机生成的全局唯一编号，多机生成也不易撞车 |
| **`NoSQL`** | Not Only SQL | 非关系型数据库统称（Redis/MongoDB 等） |
| **`NVMe`** | Non-Volatile Memory Express | 固态硬盘高速通信协议，比老式 SATA 快数倍 |
| **`CDN`** | Content Delivery Network | 内容分发网络：把静态资源缓存到离用户最近的节点加速 |
| **`CDC`** | Change Data Capture | 变更数据捕获：盯数据库日志实时同步改动到下游 |
| **`XSS`** | Cross-Site Scripting | 跨站脚本攻击：往网页塞恶意 JS 偷凭证或冒充操作 |
| **`TLS`** | Transport Layer Security | 传输层安全加密协议，给网络连接上锁（SSL 的现代版） |
| **`SVG`** | Scalable Vector Graphics | 矢量图格式：无限放大不模糊，适合图标 Logo |


### 精通级毕业验收项目与交付标准（NoSQL、对象存储与海量数据架构：MongoDB / S3・MinIO / 时序库 / 向量库 / 分库分表）

- **综合实战任务**：设计一套缓存/检索/消息队列实战方案（含键设计、过期淘汰、积压与一致性策略）。核心检验术语：`S3`、`TTL`、`SSD`、`JSON`。
- **安全与边界红线**：内网隔离部署，设内存上限与防雪崩随机过期。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 模拟缓存击穿/消息重复消费/节点切换后系统仍能自稳并输出指标 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 把缓存当唯一真相来源，或自动提交位移导致故障丢消息 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
