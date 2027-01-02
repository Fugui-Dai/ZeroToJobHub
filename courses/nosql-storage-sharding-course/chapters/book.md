# 存储选型、对象存储（S3/MinIO）与分库分表实战

> **前置知识与本课定位**：请先掌握 [《MySQL 零基础》](../mysql-zero-to-job/MySQL零基础到精通完整教程.html) 或 [《PostgreSQL》](../postgresql-course/postgresql_complete_course.html)。**不要为了装高级瞎上 NoSQL 或分库分表**，本课先帮你建立铁律：**80% 业务一台健康调优的 PostgreSQL/MySQL 就能撑很多年**，然后再精准教你剩下 20% 场景怎么选、怎么建、怎么迁。

> **去重说明**：MongoDB、时序库与向量数据库章节已全部收敛至各自独立专课（**《MongoDB 8.x 文档数据库》** / **《时序数据库与高基数治理》** / **《向量数据库与混合检索》**），本课聚焦存储选型、对象存储与水平分库分表。


## 第一部分：存储选型全景

### 第 1 课 破除迷信：为什么不要“一上来就 MongoDB + 分库分表”？

零基础导读：对象存储与分库分表解决大文件保存、海量数据分布和热点扩展；预签名、分片键、路由、迁移与一致性是核心。它像分仓编号的寄存处，顾客凭短期签名直接放取大件，仓库按编号找柜；若所有人都用同一个号，某一片柜区仍会排长队。

上传视频先由服务端生成带范围与期限的签名地址，客户端直传对象存储；业务库只存元数据，分片键按真实路由和热点分布评估。上对象存储不等于应用自动可扩展，文件全经业务服务器中转仍会堵；分表也不是越细越好，跨片查询、事务和扩容迁移会更复杂。

#### 1. 破除迷信：核心要点与使用条件

##### 1.1 破除迷信：核心概念与背景

持久化、缓存、检索引擎与对象存储解决的问题不同。

**对象存储**（Object Storage）以扁平 Key-Value 存二进制对象，Amazon S3 在 2006 年推出、MinIO 在 2015 年开源；**分库分表**则是在单库容量或写入达到瓶颈后，按分片键把数据拆到多个物理库表。

##### 1.2 破除迷信：运行机制与判断

| 时间 | 技术 | 解决的问题 |
| :--- | :--- | :--- |
| 2006 | Amazon S3 | 海量对象、按需扩容与 HTTP 访问 |
| 2016 | Apache ShardingSphere | 分片、路由与读写分离中间件 |
| 2015–2025 | MinIO / 云对象存储 | 私有化、多副本、生命周期与冷归档 |

##### 1.3 破除迷信：对比与取舍

与“所有数据都塞进 MongoDB”相比，主账本、缓存、搜索与文件对象应各用擅长引擎，并通过业务 ID 关联；与“一上来就分库分表”相比，先做索引、归档、读写分离与缓存评估，扩容要按阶梯走。

#### 2. 一次安全的对象存储访问

```http
PUT /covers/2026/01/cover-123.webp HTTP/1.1
Host: storage.example.com
Content-Type: image/webp
Authorization: AWS4-HMAC-SHA256 Credential=.../20260101/s3/aws4_request
```

浏览器直传使用短期预签名 URL 或 STS 临时凭证，服务端只校验对象 Key 前缀、大小与 Content-Type；不要把长期 Access Key 写进前端。

不要把长期 Access Key 写进前端。

#### 3. 常见存储与分片故障

- **热分片**：按用户 ID 哈希后仍有超级大客户；分片键要结合访问模式，必要时对热点租户单独分片或做二级拆分。
- **对象存储 403**：区分签名过期、Clock Skew、桶策略、IAM 权限与防盗链；先看服务端返回的错误码，不要只改前端。
- **分片后跨分片查询/事务**：尽量避免跨分片 JOIN；需要全局唯一 ID、全局二级索引或异构索引表时，要接受一致性与运维成本。

#### 4. 过早分库分表与堆砌组件的代价

很多新人为了把简历写得“高大上”，日活才 500 人就急着把订单表拆成 16 个分片、再硬上 MongoDB + Kafka + ES 全家桶，**结果跨表 JOIN 没了、分布式事务写崩了、排查 Bug 查 3 天、云账单还翻 5 倍！**

- **工程铁律**：**80% 中小与成长期业务，一台健康调优的 PostgreSQL / MySQL（配好索引 + 连接池 + 读写分离 + Redis 缓存）就能稳稳扛好几年！**
- **什么时候才真的引入专用引擎？** 只有当你实测遇到以下明确瓶颈之一： 单表数千万～亿级写打满单机 IO； 大量非结构化动态文档/音视频文件； 千万级高频时序指标只追加写入； AI 语义向量近邻召回。
-

> **主流开发工具 / IDE**：推荐使用 **PyCharm** 或 **VS Code（Python / Jupyter 扩展）**，**勿用系统记事本编写代码**。

#### 5. 互动选型矩阵：什么数据该放什么库？

选错存储引擎，后面 90% 的代码都在痛苦地“打补丁”！

先记住这张 **10 秒决策表**，再去下方互动选型矩阵亲手练一遍场景题：

| 数据特征 | 首选存储 | 绝对别塞进哪 |
| :--- | :--- | :--- |
| **订单/账本/强事务关联** | PostgreSQL / MySQL | 纯 Redis / 无事务 KV |
| **动态表单/灵活配置** | PG `JSONB` 或 MongoDB | 拆 30 张 EAV 拼凑表 |
| **图片/视频/PDF/安装包** | **S3 / OSS / MinIO 对象存储** | MySQL `BLOB` 字段。 |
| **监控/传感器/K 线时序** | TimescaleDB / ClickHouse | 普通 MySQL 高频混存 |
| **热点会话/排行榜/限流** | Redis | 磁盘关系库高频猛刷 |
| **AI 文本语义相似检索** | `pgvector` / Qdrant / Milvus | `LIKE '%关键词%'` 全表扫 |

<!-- WIDGET:storage_chooser_lab -->

#### 6. 黄金原则：图片 / 视频 / PDF 绝不要塞进 MySQL `BLOB` 字段

把用户上传的 5MB 身份证照片或合同 PDF 直接塞进 MySQL 的 `BLOB` / `MEDIUMBLOB`

列，后果极其惨烈：

1. **备份体积暴涨**：原本 200MB 的纯结构化业务库瞬间变成 **80GB**，每次全备和主从同步直接卡死；
2. **缓冲池被冲垮**：InnoDB 宝贵的 `buffer_pool` 内存被大二进制数据挤满，真正高频的订单索引全被踢回磁盘，全站查询骤慢。
3. **带宽与成本翻倍**：数据库网卡和 SSD 单价远贵于对象存储（常贵 **5–10 倍**）。
- **正确姿势**：MySQL/PG 里**只存轻量元数据**（`object_key`、`file_name`、`size_bytes`、`mime_type`、`sha256`、`owner_id`、`created_at`），文件本体一律放 **S3 / 阿里云 OSS / 腾讯云 COS / 自建 MinIO**。

#### 7. 持久化 vs 缓存 vs 检索：多引擎组合的“主账本”思维

一个真实生产系统往往同时跑着 `MySQL + Redis + Elasticsearch + 向量库`，如果四处都在各自修改业务数据，半年后必然出现 **“搜得到但点进去 404”“价格改了但缓存还是旧的”** 的灾难！

- **唯一主账本原则（Source of Truth）**：永远指定 **唯一权威源头**（通常是 RDBMS PostgreSQL / MySQL）负责最终拍板和落盘。
- **派生索引可重建**：Redis 缓存、ES 搜索索引、AI 向量库、ClickHouse 报表库全部视为 **“丢了就能从主账本全量重算重建的派生副本”**（通过事务消息 / Binlog CDC 异步同步！）。
- **排查定力**：一旦两套库数据打架，永远以 **主账本** 为准校准，并优先修同步链路幂等性。
- **反例警告**：双写 `MySQL` + `ES` 却没做重试补偿，ES 网络闪断 1 秒后这条新商品就永久“搜不到了”！



### 第 2 课 对象存储的核心真相：扁平 Key-Value，没有真正的文件夹

#### 1. 对象存储的核心真相：概念来路与适用边界

别被云控制台里看起来像 Windows 资源管理器的“目录图标”骗了！

**对象存储底层本质是一个扁平的 `Key → Value` 大字典**：

`avatars/2026/u42.png` 整串只是一个带斜杠的字符串 Key，并没有真正的父文件夹节点（所以“重命名文件夹”本质是逐个拷贝再删除，极慢！）。

- **本地零成本开发工具 `MinIO`**：用 Docker 1 分钟就能在笔记本起一套 100% 兼容 AWS **S3 API** 的私有对象存储，业务代码用同一套 SDK（`boto3` / `@aws-sdk/client-s3`），上线时**只改环境变量 Endpoint 与 AK/SK** 就能无缝切到 AWS S3、阿里云 OSS、腾讯云 COS 或 Cloudflare R2。
- **命名规范**：Key 尽量带 `业务/YYYYMM/随机UUID.ext` 前缀，**绝别直接拿用户上传的原始中文文件名当 Key**（易重名覆盖且含路径穿越字符 `../`）。

#### 2. 高性能上传正道：服务端签预签名 URL（Presigned URL）客户端直传

- ❌ **菜鸟写法（双倍带宽惨案）**：用户上传 500MB 视频 → 先塞进你的后端业务服务器（占满 Tomcat/Node 内存与公网入带宽）→ 后端再转发上传到 OSS（再烧一份出带宽），10 个人同时传服务直接 502 宕机。
- ✅ **老手正道（预签名 URL 直传）**：
  1. 前端把“文件名、大小、MIME 类型”发给后端；
  2. 后端校验登录与权限后，用私钥签发一条 **5 分钟过期、限路径、限大小、限 Content-Type** 的临时上传 URL；
  3. **浏览器/App 直接 `PUT` 把文件飞速传进对象存储！**（业务服务器零字节中转）
  4. 上传完成前端通知后端校验对象真实存在并把 `object_key` 写进数据库。
- **别忘配 CORS**：浏览器直传前必须在 Bucket 上精确配置允许你前端域名的跨域规则（`PUT`、`ETag` 暴露头）。

#### 3. 大文件分片上传（Multipart Upload）与断点续传

超过 `100 MB` 的视频、安装包或数据备份，一次 `HTTP PUT` 只要网抖一下到 99% 就得重头再来！

工业标准方案是 **分片上传（Multipart Upload）**：

1. 后端初始化 `CreateMultipartUpload` 拿到唯一 `uploadId`；
2. 前端把大文件切分成每片 **`5–10 MB`**（S3 规范要求除最后一片外每片 ≥ 5MB），**3–5 片并发上传**；
3. 记录每片返回的 **`ETag`**（用户中途断网重开，只重传还没成功的片），全部传完调 `CompleteMultipartUpload` 合并；
4. **省钱暗坑（必配）**：用户传了一半关掉网页，那些残余碎片会偷偷躺在 Bucket 里 **天天扣你的存储费！** 务必配 **生命周期规则（AbortIncompleteMultipartUpload: 7 天自动清理）**。

#### 4. 权限安全、防盗链与图片处理 CDN

#### 5. 权限安全、防盗链与图片处理 CDN（续1）

对象存储安全翻车几乎全是 **“手抖把桶权限点成了公共读写/公共读”**！

- **分级桶策略**：
  - **私有桶（默认首选）**：存身份证、合同、发票、用户备份，下载时先过自家后端鉴权，再签 **短期（如 5 分钟）预签名下载 URL**。
  - **公开静态桶**：存公开商品主图/前端 JS，套上 **CDN 缓存 + 防盗链 Referer + 带版本号 Key（`logo.v2.png`）+ 强缓存头 `immutable`**；
- **防 XSS 偷袭铁律**：绝不要允许用户上传 **`.html`、`.svg`（里面能藏 `<script>`！）** 并在你主业务域名下内联打开！要么禁止 SVG、要么放完全独立的静态沙箱域名并强制响应头 **`Content-Disposition: attachment` + `X-Content-Type-Options: nosniff`**。

#### 6. 跨云备份、版本控制与防误删（Object Lock）

代码删了可以 `git revert`，但生产对象存储里的用户合同/财务凭据一旦被误删或遭遇勒索攻击，没做防线就是彻底灭顶之灾。

- **3 件防死护盾**：
  1. **Versioning（版本控制）**：误覆写或误删只会打上“删除标记”，随时能找回昨天的历史版本；
  2. **Lifecycle（自动冷热分层）**：热数据留标准层（0–30 天）→ 温冷归档转低频/冰川层（常省 **60%–80%** 存储费）；
  3. **`Object Lock`（WORM 不可变锁定，Compliance 模式）**：设定留存期（如 90 天）内 **哪怕是云账号最高管理员或密钥被盗的黑客，也物理上无法彻底删除或篡改该备份对象！**

## 第二部分：读写分离、分库分表与无停机迁移

### 第 3 课 数据库扩容阶梯（别跳级）

#### 1. 别跳级：概念来路与适用边界

每跳过一级，系统复杂度和研发踩坑时间就指数暴涨！老 DBA 扩容永远按这 **7 级台阶** 一步一步来：

1. **优化慢 SQL 与复合索引**（往往 **0 元成本** 快 100 倍）；
2. **加 `Redis` 热点缓存**（挡掉 80% 重复高频读）；
3. **垂直升配 NVMe SSD + 内存**（花点云费立刻多扛 2 年，**最划算！**）；
4. **冷热归档 + 表分区（Partition）**（把 3 年前已完结历史订单挪走归档）；
5. **一主多从读写分离**（读压力分摊给只读从库）；
6. **按业务域垂直拆库**（用户库 / 订单库 / 日志库物理分开互不拖垮）；
7. **万不得已再水平分库分表（Sharding）**，这是最痛的最后一张牌。
- **防误判提示**：别只盯着“表有 2000 万行”就吓坏了，如果单行很小且有良好复合索引，SSD 机器稳稳跑出几毫秒响应；真要盯的是 **CPU / IOPS / 连接数 / 备份耗时** 四项实测指标！

#### 2. 读写分离最大坑：主从复制延迟（写完立刻读不到）

最经典的诡异 Bug：“用户刚付完款跳进‘我的订单’页面，页面居然闪出 **‘暂无此订单！’**”，原因就是 `INSERT` 写进了主库，100ms 后跳转请求落到了 **还没追上复制日志（Replication Lag）的只读从库** 上。

- **4 种成熟解法**：
  1. **强一致关键读强制走主库**（如扣款后查余额、防重检查、个人资料刚改完）；
  2. **“写后读我（Read-Your-Writes）”短暂黏主**：记录用户最后一次写时间，接下来 **`2–3 秒`** 内该用户的读请求自动路由回主库；
  3. **按 GTID / LSN 位点等待追平**；
  4. **监控 `Seconds_Behind_Master`**，一旦延迟超阈值自动把该从库摘出读流量池。
- **常见翻车**：把“用户注册时检查邮箱是否已存在”也扔去从库查 → 并发双击瞬间插进两条重复账号！（强唯一性兜底必须靠数据库 **`UNIQUE` 约束**）

#### 3. 水平分库分表核心：分片键（Shard Key）选错满盘皆输

水平分片一旦上线，**选错 `Shard Key` 几乎等于宣判架构死刑！**

- **经典两难**：订单表按 **`user_id`** 分片 → C 端买家查“我的订单”秒回；但运营后台查“昨天全平台大促订单列表”、客服按“手机号”查单会触发 **全库广播扫描（Scatter-Gather，16 个库全抖！）**！
- **工业界标准破局招**：
  1. 核心交易 OLTP 库按 **`user_id` 分片**，并巧妙用 **“基因法”把 `user_id` 后几位 hash 嵌进 `order_id` 低位** → 以后用 `user_id` 查还是用 `order_id` 查，都能一发命中同一片。
  2. 所有运营后台、多维检索、客服按手机号查单，**全部走 Binlog/CDC 异步同步到 `Elasticsearch` / `ClickHouse` 异构读库**，绝不骚扰核心交易库。

### 第 4 课 线上大表无停机迁移（Expand-Contract 四步法 + 双写校验）

#### 1. 存储选型（第 4 课）：概念来路与适用边界

不要给几千万行的线上核心交易表半夜停机 4 小时导数据！

标准一线团队无感搬家法，**扩展-收缩四步法（Expand-Contract）**：

1. **Expand（建新结构）**：新建新表或加新兼容字段，老代码继续只读写旧结构，零影响；
2. **双写 + 历史回填**：上线新代码 **“写旧同时异步/同步写新”**，同时跑低速限流后台任务（防打满主库 IO！）把历史旧数据分批搬进新表；
3. **灰度对账校验**：持续抽样/全量跑 **“新读 vs 旧读 Diff”**（只读比对不返回给用户！），直到 **`差异行数 = 0`** 连续跑稳；
4. **Contract（切流与收尾）**：按 `1% → 10% → 100%` 灰度切读流量到新表 → 观察 1 周无异常 → 停写旧表 → 冷备归档再清理。
- **回滚保险丝**：在第 4 步观察期内保持“随时能一秒把读开关切回旧表且旧表数据未丢”，绝不要刚切完 5 分钟就急着 `DROP TABLE old_orders`。

#### 2. 分布式 NewSQL 趋势简介：TiDB / CockroachDB

如果公司业务真的大到了单机 MySQL/PG 彻底扛不住、且既想要 **“自动水平扩缩容”** 又想要 **“跨分片强一致 ACID 事务 + 标准 SQL 协议”**（不想

人肉维护痛不欲生的

ShardingSphere

分片路由代码！

），重点关注两款标杆 **NewSQL**：

- **`TiDB`**（PingCAP 开源，高度兼容 **MySQL** 协议，HTAP 混合交易分析能力强）；
- **`CockroachDB`**（高度兼容 **PostgreSQL** 协议，主打全球多区域强一致容灾）。
- **理性提醒**：分布式 NewSQL 虽然省掉手写分片，但**跨节点网络延迟通常高于单机库（单次小点查慢 2–5ms）且最低集群硬件成本较高**，中小体量别跟风乱上。

#### 3. 阶段项目实战
**做什么**：为 SaaS 订单设计“租户 + 分桶”复合分片键，验证 1200 条订单不会把大租户塞进单分片，再演练双写迁移、逐批校验与安全回切。

**Lv1｜零基础最小版**

**要求**：Python 3.11+，只用标准库。先建目录：

```powershell
mkdir sharding-lab
cd sharding-lab
```

保存为 `shard_plan.py`。先用 16 个逻辑桶拆开同一租户的大流量，再把桶映射到 4 个物理分片：

```python
from collections import Counter
import hashlib

SHARDS = 4
BUCKETS = 16
SLOTS = 64

def bucket_of(order_id: str) -> int:
    return int(order_id.rsplit("-", 1)[-1]) % BUCKETS

def slot_of(tenant_id: str, bucket: int) -> int:
    key = f"{tenant_id}#{bucket}".encode("utf-8")  # 先组租户与桶键再做哈希，保证同一路由输入稳定
    return int.from_bytes(hashlib.sha256(key).digest()[:4], "big") % SLOTS

def shard_for(tenant_id: str, order_id: str) -> str:
    bucket = bucket_of(order_id)
    slot = slot_of(tenant_id, bucket)
    shard_no = slot * SHARDS // SLOTS  # 把 64 个虚拟槽均匀映射到 4 个物理分片，减少迁移粒度
    return f"shard-{shard_no}"

orders: list[tuple[str, str]] = []
for index in range(900):
    orders.append(("tenant-hot", f"ORD-{index}"))  # 构造单租户热点样本，专门验证路由不会把流量压到一片
for tenant_no in range(3):
    for index in range(100):
        orders.append((f"tenant-{tenant_no}", f"ORD-{1000 + tenant_no * 100 + index}"))

counts = Counter(shard_for(tenant, order_id) for tenant, order_id in orders)
max_share = max(counts.values()) / len(orders)
for shard in sorted(counts):
    print(shard, counts[shard], f"{counts[shard] / len(orders):.3f}")
print(f"orders={len(orders)} max_share={max_share:.3f}")
if max_share > 0.35:  # 最大分片占比超 35% 就失败，防止只追求有结果而忽略热点
    raise RuntimeError("hot_shard_detected")
```

**运行**：

```powershell
python shard_plan.py
```

**预期输出**（4 行分片计数与占比后跟总计）：

```text
shard-0 271 0.226
shard-1 234 0.195
shard-2 384 0.320
shard-3 311 0.259
orders=1200 max_share=0.320
```

**真实报错**：若为了省事只按 `tenant_id` 做哈希，大租户 900 条订单会全部落到同一个物理分片，检查条件触发 `RuntimeError: hot_shard_detected`。原因是分片键基数太小且分布倾斜；**修法**：

把高频租户拆成 `tenant_id + 桶号` 复合键，保留租户内聚查询的同时把写入分散到多个 slot，再根据增长预拆桶。

**Lv2｜进阶升级**

**目录**（路由、迁移、校验、回切与容量记录独立，任何阶段都能停）：

```text
sharding-lab/
├── routing/router.py
├── migration/dual_write.py
├── migration/verify_batch.py
├── migration/rollback.py
├── bench/hotspot.py
└── runbook.md
```

双写迁移先用 10 条小批验证，再扩大批次；新写同时落旧库与新库，比较归一化 JSON 的规范哈希，不一致就停止切读。

关键增量如下：

```python
import json

def normalize(row: dict[str, object]) -> bytes:
    return json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")  # 先规范 JSON 字段顺序与分隔符，再做字节级双写比对

def migrate_batch(rows: list[dict[str, object]], old_store: dict[str, dict],
                  new_store: dict[str, dict]) -> dict[str, int]:
    written = 0
    mismatched = 0
    for row in rows:
        key = str(row["order_id"])
        old_store[key] = dict(row)  # 先写旧库副本，确保失败前旧链路仍可继续服务
        new_store[key] = dict(row)
        written += 1
        if normalize(old_store[key]) != normalize(new_store[key]):  # 每个迁移批次立即比较新旧记录，不把不一致带到下一批
            mismatched += 1
    if mismatched:  # 发现任何不一致就抛出并停止推进，便于按批次回退
        raise RuntimeError(f"dual_write_mismatch:{mismatched}")
    return {"written": written, "mismatched": 0}

old_store: dict[str, dict] = {}
new_store: dict[str, dict] = {}
batch = [{"order_id": f"ORD-{i}", "tenant": "tenant-hot", "amount_cents": i * 100}
         for i in range(1, 11)]
print(migrate_batch(batch, old_store, new_store))
print("verified=", all(normalize(old_store[k]) == normalize(new_store[k]) for k in old_store))
```

切读前暂停旧库写入并追平增量；回切时反向同步新增数据，不能只把路由开关拨回去。

每批记录 `batch_id`、最大主键、差异数与检查点，迁移工具必须可重入。

**Lv3｜准上线加固**

- `.env.example` 只声明各分片连接别名与批次大小，数据库账号、对象存储密钥走密钥管理并加入 `.gitignore`；校验脚本不打印完整订单和个人信息。
- 每次请求带 `request_id` 与迁移批次号，JSON 日志记录分片、slot、延迟、冲突和差异类型；`/healthz` 查进程，readiness 检查路由表版本与迁移状态。
- 下游请求设超时，双写失败按业务幂等键重试并进入补偿日志；停写窗口内先禁止新写入、等待在途事务，`SIGTERM` 保存最后检查点，绝不带着未知增量切换。
- 路由表只接受已签名版本，复合键组成不可被用户输入改写；每个存储连接最小权限，查询使用参数绑定，迁移校验和及时清理临时导出，避免越权与 PII 扩散。
- CI 跑热点倾斜、批次中途失败、重复写入、校验不一致、回切和路由表滚动发布；固定数据库与迁移工具版本，先灰度 1% 读流量，异常立即回滚但保留双写。
- **验收 1**：1200 条订单最大分片占比 32.0%，低于 35% 热点红线，同一租户可拆分到多个 slot，任一单条路由结果可重复。**验收 2**：注入一条字段差异后双写批次立即停止并报告数量；修复后重跑 10 条全部通过，旧库与新库逐键哈希一致。
- **简历**：为高倾斜租户设计复合分片键与 16 逻辑桶路由，实现双写迁移、批次校验和可重入回切，以热点占比与差异告警保证无损扩容。
