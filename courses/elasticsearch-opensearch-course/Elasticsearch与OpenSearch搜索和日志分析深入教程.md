# Elasticsearch / OpenSearch 搜索与日志分析深入：倒排索引 / 分词 / BM25 / 向量混合

> **官方直链**（适配基线：`Elasticsearch 8.x/9.x · OpenSearch 2.x/3.x` · 核验 `2026-12`）：[Elasticsearch 官方文档](https://www.elastic.co/guide/en/elasticsearch/reference/current/index.html) · [OpenSearch 官方文档](https://opensearch.org/docs/latest/)
> *定位：对 [《消息队列与搜索引擎通识》](../mq-search-distributed/分布式消息队列与搜索引擎_Kafka_RabbitMQ_RocketMQ_ES教程.html) 的**独立搜索引擎深挖版**；切记 ES 是**派生检索库**，**绝不能取代 MySQL/PG 当主账本！***

## 阶段一：原理、Mapping 与中文分词（第 1–8 课）

### 第 1 课 `【核心必学】` 为什么 `LIKE '%手机%'` 慢死，而 ES 毫秒级返回？

在 MySQL 里执行 `WHERE title LIKE '%降噪%'`，就像把一本 1,000 页的厚书从第一页逐字读到最后一页找词，百万商品扫完得十几秒；而 Elasticsearch 底层 Lucene 的核武器是**倒排索引（Inverted Index）**——相当于书末尾那张**关键词索引表**：“降噪 → 第 12、89、304 页”。为了再加速，ES 在词典前挂了一层极省内存的 **`FST`（有限状态转换器）** 驻留内存，瞬间定位磁盘上的倒排列表；对于价格、时间戳和经纬度范围查询，则改用 **`BKD 树`** 空间划分索引，把亿级文档的范围检索压到几毫秒内。

```text
正排（MySQL 行存储）          倒排索引（Lucene / ES）
doc 1: 华为 降噪 耳机   ──▶    "降噪" ──▶ [doc 1, doc 2]
doc 2: 索尼 降噪 蓝牙   ──▶    "耳机" ──▶ [doc 1]
                               "索尼" ──▶ [doc 2]
```

```bash
# 查看词项如何被切分并进入倒排词典（调试必备 _analyze 接口）
curl -s -X POST "http://localhost:9200/_analyze" -H 'Content-Type: application/json' -d '{
  "analyzer": "standard",
  "text": "Sony WH-1000XM5 Noise Canceling"
}'
```

> **生产避坑**：千万别把 ES 当成业务唯一主数据库（Source of Truth）！ES 缺乏跨文档 ACID 事务，且刷新延迟与宕机风险高于关系库；**永远以 MySQL/PostgreSQL 为主账本，ES 只做可随时重建的派生搜索视图**。

### 第 2 课 `【核心必学】` Mapping 设计铁律：`text`（分词模糊搜）vs `keyword`（精确过滤/聚合/排序）

建 ES 索引时，新手最容易搞混的两个字符串类型就是 **`text`** 和 **`keyword`**。把 **`text`** 想象成**粉碎机**：写进去 `"北京市朝阳区"`, 它会被切碎成 `北京 / 朝阳 / 区` 扔进倒排表，专门用来做**全文模糊搜索**，但**绝不能拿来排序或分组聚合**；把 **`keyword`** 想象成**真空塑封袋**：整串原封不动封存，专门用来做**精确等值匹配（状态码、订单号、标签）、排序和聚合统计**。如果一个字段（如商品标题）既要全文搜、又要偶尔精确去重，就用 `fields` 多字段特性同时存两份！

```json
PUT /products_v1
{
  "mappings": {
    "properties": {
      "sku_code":   { "type": "keyword" },
      "status":     { "type": "keyword" },
      "price_cents":{ "type": "integer" },
      "title": {
        "type": "text",
        "analyzer": "ik_max_word",
        "fields": { "raw": { "type": "keyword", "ignore_above": 256 } }
      }
    }
  }
}
```

> **生产避坑**：如果你不预先定义 Mapping，ES 默认会把每个字符串同时存成 `text` + `.keyword` 两份，导致**磁盘和内存凭空膨胀一倍**；生产索引建库第 1 天务必手写显式 Mapping！

### 第 3 课 `【核心必学】` 已建字段类型改不了！必须用 Index Alias（别名）+ `_reindex` 零停机切索引

在 MySQL 里 `ALTER TABLE` 能直接改列类型，但在 ES 里**一旦某个字段建成了 `text`（或主分片数定死），就永远不能原地修改**——因为底层的倒排索引段是不可变的。解决办法就是架构界最经典的**“加一层间接指针”**：应用代码永远只读写**别名（Alias，如 `products_read`）**，绝不写死真实索引名 `products_v1`。需要改字段或扩分片时，后台新建 `products_v2`，用 **`_reindex`** 把旧数据洗进新索引，最后一条原子操作瞬间把别名切到 `v2`，线上用户 0 毫秒感知！

```json
POST /_reindex?wait_for_completion=false
{
  "source": { "index": "products_v1" },
  "dest":   { "index": "products_v2" }
}
```

```json
POST /_aliases
{
  "actions": [
    { "remove": { "index": "products_v1", "alias": "products_read" } },
    { "add":    { "index": "products_v2", "alias": "products_read" } }
  ]
}
```

> **生产避坑**：`_reindex` 跑大索引时记得加 `wait_for_completion=false` 异步拿 task_id 轮询，并在迁移期间把目标索引的 `refresh_interval` 临时调成 `-1`、副本数调成 `0`，导完再恢复，迁移速度立翻 5 倍！

### 第 4 课 `【核心必学】` 中文分词实战：`IK`（`ik_max_word` 建索引 / `ik_smart` 搜索词）+ 自定义业务词库热更新

ES 自带的 `standard` 分词器对中文极不友好——它把 `"中华人民共和国"` 暴力切成 7 个单字，搜 `"中华"` 能把 `"中式豪华"` 也误召回来。中文搜索的标配是 **`analysis-ik` 插件**，最经典的黄金组合是**写入用 `ik_max_word`（最细粒度穷举切分，尽量多召回）+ 查询用 `ik_smart`（最粗粒度智能切分，精准匹配意图）**。对于行业新词（如 `"遥遥领先"`、`"黑神话"`、品牌型号），配置 IK 远程 HTTP 扩展词典，运营在后台改完词库，ES 每分钟自动热拉更新，不用重启集群！

```json
PUT /articles_v1
{
  "mappings": {
    "properties": {
      "title": {
        "type": "text",
        "analyzer": "ik_max_word",
        "search_analyzer": "ik_smart"
      }
    }
  }
}
```

```bash
# 验证 IK 两种切词粒度差异
curl -s -X POST "http://localhost:9200/_analyze" -H 'Content-Type: application/json' \
  -d '{"analyzer":"ik_max_word","text":"无线主动降噪耳机"}'
```

> **生产避坑**：扩展词库更新后**只对新写入的文档和新的搜索词生效**，历史已经写进倒排索引的旧文档不会自动重新分词！核心词典大改后需配合 `_update_by_query` 或 `_reindex` 重刷老文档。

### 第 5 课 `【核心必学】` 查询核心：`bool` 四子句（`filter` 走缓存不算分！`must` 算相关性分！）

ES 查询语句（Query DSL）里出镜率最高的就是 **`bool` 复合查询**，它有四个子句：`must`（必须满足且计算相关性 `_score`）、`filter`（必须满足但**不打分、自动进 Bitset 缓存**）、`should`（加分项 / OR 条件）、`must_not`（排除项且不打分）。打个比方：去相亲网站筛人，“所在城市=上海、年龄≤35”这种硬门槛全丢进 **`filter`**，ES 会把结果做成二进制位图放缓存，下次毫秒级复用；只有“自我介绍里提到喜欢徒步咖啡”这种需要算匹配度的模糊文本才放进 **`must`**。

```json
POST /products_read/_search
{
  "query": {
    "bool": {
      "must": [{ "match": { "title": "降噪 耳机" } }],
      "filter": [
        { "term": { "status": "ON_SALE" } },
        { "range": { "price_cents": { "lte": 100000 } } }
      ],
      "must_not": [{ "term": { "brand": "BANNED_BRAND" } }]
    }
  }
}
```

> **生产避坑**：新手最常犯的性能低级错就是把 `status`、`tenant_id`、`created_at` 范围全塞进 `must`！不仅白烧大量 CPU 算毫无意义的评分，还白白错失了 ES 最强的 Filter Cache 加速。

### 第 6 课 `【核心必学】` `BM25` 相关性打分直觉与 `multi_match` 字段权重（`title^3`）

搜索“无线耳机”，为什么商品 A 排在商品 B 前面？背后站着经典算法 **`BM25`（Best Matching 25）**。用大白话说，它按三条生活直觉给文档打分：① **词频饱和（TF）**：文章里提到“耳机”3 次比 1 次相关，但堆砌 100 次“耳机”并不会得分高 30 倍（防关键词作弊）；② **物以稀为贵（IDF）**：越冷门的词（如 `XM5`）命中权重越高，满大街都是的“的/无线”权重极低；③ **短文本优先**：10 字标题命中比 3,000 字说明书命中含金量高得多。业务上还能用 `^权重` 人为加权，让标题命中比详情页命中重要 3 倍。

```json
POST /products_read/_search
{
  "query": {
    "multi_match": {
      "query": "降噪耳机",
      "fields": ["title^3", "subtitle^1.5", "description"]
    }
  }
}
```

> **生产避坑**：如果业务需要把销量、好评率融进综合排序，别把全量数据拉到内存里算，用 ES 的 **`function_score`（结合 `field_value_factor` 加 `log1p` 平滑）** 直接在检索阶段平滑融合文本相关性与商业权重。

### 第 7 课 `【核心必学】` 聚合分析（Aggregations）：桶聚合 `terms` + 指标聚合 + 价格分档

电商搜索页左侧常见的“按品牌筛选（华为 120 件、索尼 85 件）”、“价格区间（0–500 / 500–1000）”、“最高/最低均价”，全靠 ES 的 **Aggregations（聚合引擎）** 一次请求顺带算出。聚合分两大门派：**桶聚合（Bucket）** 负责分组归类（对应 SQL `GROUP BY`，如 `terms`、`range`、`date_histogram`）；**指标聚合（Metric）** 负责组内统计（对应 `AVG / MAX / SUM / COUNT`）。两者像俄罗斯套娃一样任意嵌套，几千万行日志秒级出报表。

```json
POST /products_read/_search
{
  "size": 0,
  "query": { "term": { "status": "ON_SALE" } },
  "aggs": {
    "by_brand": {
      "terms": { "field": "brand", "size": 10 },
      "aggs": {
        "avg_price": { "avg": { "field": "price_cents" } }
      }
    }
  }
}
```

> **生产避坑**：做纯统计聚合时务必加上 **`"size": 0`**（不要返回原始命中文档，省去海量网络传输和反序列化）；同时注意多节点 `terms` 聚合默认是**近似值**，高基数字段（如 `user_id`）做 `terms` 会瞬间打爆节点内存！

### 第 8 课 `【核心必学】` 向量混合检索：BM25 关键词 + `kNN / dense_vector` + `RRF` 融合重排（RAG 黄金搭档！）

纯关键词搜索有个死穴：用户搜“适合通勤安静听歌的装备”，商品标题写的是“主动降噪头戴式耳机”，字面一个字没重，BM25 直接交白卷。纯向量搜索也有死穴：搜精确型号 `RTX-4090D` 或错误码 `ERR_5023`，向量反而经常语义发散找偏。大模型 RAG 时代的最强王炸是**混合检索（Hybrid Search）**：**BM25 抓精确词 + `dense_vector` HNSW 抓语义理解**，再用 **`RRF`（Reciprocal Rank Fusion，倒数排名融合）** 无参数平滑合并两路榜单，召回率和准确率双双拉满！

```json
PUT /kb_chunks_v1
{
  "mappings": {
    "properties": {
      "content": { "type": "text", "analyzer": "ik_max_word" },
      "embedding": { "type": "dense_vector", "dims": 1024, "index": true, "similarity": "cosine" }
    }
  }
}
```

```json
POST /kb_chunks_v1/_search
{
  "retriever": {
    "rrf": {
      "retrievers": [
        { "standard": { "query": { "match": { "content": "通勤降噪耳机" } } } },
        { "knn": { "field": "embedding", "query_vector": [0.02, -0.11, "..."], "k": 20, "num_candidates": 100 } }
      ],
      "rank_window_size": 50,
      "rank_constant": 60
    }
  }
}
```

> **生产避坑**：高维浮点向量极其吃内存（100 万条 1536 维 float32 向量光 HNSW 图就要吃掉约 6–8 GB 物理内存）！生产务必开启 **`int8_hnsw`（标量量化）**，内存占用直降 75% 且召回精度损失不到 1%。

<details>
<summary>自测：为什么在 ES 建表时，订单状态 status 应该设为 keyword，而商品标题 title 设为 text？</summary>
keyword 不分词、整串存储，专门用于精确匹配（term）、聚合统计和排序；text 会经过分词器切词进入倒排索引，专门用于全文模糊检索，不适合直接做精确聚合或排序。
</details>

## 阶段二：写入性能、分页与数据同步（第 9–15 课）

### 第 9 课 `【核心必学】` 近实时（NRT）真相：`Refresh`（1s 可搜）→ `Flush`（`translog` 落盘）→ `Segment Merge`

为什么刚往 ES 写入一条订单，立刻紧接着去查有时候查不到，等 1 秒又能查到了？因为 ES 是**近实时（Near Real-Time, NRT）**架构。新文档写进来，先落内存 Buffer 并同步追加到防断电日志 **`translog`**；每隔 **`1s`（`refresh_interval`）**，Buffer 被刷成一个新的 Lucene 小分段（Segment）进入操作系统 **Page Cache**，此时**数据立刻可被搜索**（还没真正 fsync 到磁盘主文件）；等 `translog` 攒大或过 30 分钟，才触发 **`Flush`** 正式把段刷盘并清空 `translog`；后台同时不停做 **`Segment Merge`**，把零碎小段合并成大段并真正物理清理标记为删除的旧文档。

```json
# 写多读少的日志/大批量导入场景：把刷新间隔拉长到 30s，写入吞吐立涨 3 倍！
PUT /app-logs-2026/_settings
{
  "index": {
    "refresh_interval": "30s"
  }
}
```

> **生产避坑**：千万别在每次业务写完一条文档后就带 `?refresh=true` 强制立即刷新！高并发下每秒生成成千上万个微型 Segment，会直接把磁盘 I/O 和 Merge 线程池瞬间打瘫。

### 第 10 课 `【核心必学】` 批量写入必用 `_bulk` API（每批 `5–15 MB`），绝不逐条 `POST`！

逐条 `POST /products/_doc` 往 ES 灌 10 万条数据，好比搬家公司每次只扛 1 个水杯跑 10 万趟——光 HTTP 握手、节点路由转发、线程池排队就能把协调节点打到怀疑人生。官方唯一推荐的高吞吐写姿势是 **`_bulk` 批量接口**，把几百到几千条增删改操作打包进一次请求，每批原始体积控制在 **`5–15 MB`** 黄金甜点区间，写入速率轻松从每秒几百条飙升到每秒数万条！

```bash
# 注意 _bulk 使用 NDJSON（每两行一组，文件末尾必须有换行符！）
curl -s -X POST "http://localhost:9200/_bulk" -H "Content-Type: application/x-ndjson" --data-binary '
{"index":{"_index":"products_v1","_id":"1001"}}
{"title":"索尼降噪耳机","price_cents":199900,"status":"ON_SALE"}
{"update":{"_index":"products_v1","_id":"1002"}}
{"doc":{"price_cents":89900}}
'
```

> **生产避坑**：**`_bulk` 返回 HTTP `200 OK` 并不代表全部写入成功！** 即使里面有一半文档因为字段类型冲突失败，外层 HTTP 状态码依然是 200；代码里**必须检查响应 JSON 中的 `"errors": true`** 并遍历 `items` 挑出失败项告警或重试！

### 第 11 课 `【核心必学】` 深度分页红线：告别 `from: 50000`，改用 `search_after` + `PIT`！

用户点到第 500 页（`from: 50000, size: 10`），为什么 ES 节点直接卡死甚至 OOM？因为分布式分页是这样干活的：假设索引有 5 个主分片，协调节点根本不知道全局第 50,001 名在哪个分片，只能命令**5 个分片各自把前 50,010 条全查出来排好序发回协调节点**，协调节点把 **250,050 条数据**堆进内存再归并排序，最后只吐给你区区 10 条，扔掉 25 万条！所以 ES 默认强行拦死 `from + size > 10000`。深度翻页或全量导出，一律用 **`PIT`（Point in Time 视图快照）+ `search_after`（游标翻页）**，每次只查下一页 10 条，耗时恒定几毫秒！

```json
# 1. 创建 1 分钟有效的只读 PIT 快照，防止翻页期间新数据插入导致漏页/重复
POST /products_read/_pit?keep_alive=1m

# 2. 携带上一页最后一条的 sort 游标值，零内存爆炸丝滑翻到第 10 万页
POST /_search
{
  "size": 20,
  "pit": { "id": "46ToAwMDaWR5...", "keep_alive": "1m" },
  "sort": [ { "price_cents": "asc" }, { "_shard_doc": "desc" } ],
  "search_after": [ 19900, 482 ]
}
```

> **生产避坑**：千万别听信网上过时文章去调大 `index.max_result_window=1000000`，那是亲手给集群埋定时 OOM 炸弹！前端 C 端搜索直接产品侧限制最多翻前 100 页，后台导出任务全切 `search_after + PIT`（并记得用完 `DELETE /_pit` 释放资源）。

### 第 12 课 `【核心必学】` 禁用野生通配符前导匹配 `'*abc'`（全词典扫描打爆 CPU！）

业务提了个看似简单的需求：“用户输手机尾号 8848 也能搜出订单，用 `wildcard: "*8848"` 吧！”千万按住他！倒排词典（FST）是按词的**前缀字母顺序**组织的，查 `"abc*"` 还能走前缀范围快速定位；一旦在最前面加了通配符 **`*` 或 `?`**，ES 就只能把几千万个词条从头到尾全扫一遍做正则匹配，一条查询就能把整台数据节点 CPU 瞬间打满 100%！如果真有中缀/后缀子串搜索需求，正确做法是在写入时用 **`ngram` / `wildcard` 专用字段类型**预建索引，以空间换时间。

```json
PUT /orders_v1
{
  "mappings": {
    "properties": {
      "phone_tail": { "type": "wildcard" }
    }
  }
}
```

```json
# 在集群级禁止消耗巨大的前导通配符/正则全扫（防误写慢查询打死线上）
PUT /_cluster/settings
{
  "persistent": { "search.allow_expensive_queries": false }
}
```

> **生产避坑**：`wildcard` 字段类型虽然把 `*8848*` 提速了几十倍，但索引体积会变大，仅建议给订单号、日志链路 ID、手机号等短标识字段使用，绝不要给整篇长文章正文设为 `wildcard`。

### 第 13 课 `【核心必学】` MySQL/PG → ES 同步 3 方案（Outbox MQ / Canal・Debezium CDC / 双写补偿）

既然 MySQL 是主账本、ES 是搜索视图，怎么把两边数据对齐？一线工程只有三条成熟路线：
1. **同步双写（仅限 Demo/极小项目）**：写完 MySQL 顺手发 HTTP 写 ES——网络一抖 ES 失败就出现脏数据，必须配定时对账任务；
2. **业务发 MQ / Outbox 模式（中大型推荐）**：业务改库的同时在本地事务里写发件箱表或发 Kafka，消费者批量 `_bulk` 刷新 ES，天然削峰填谷、还能顺手聚合多张宽表；
3. **Canal / Debezium CDC 监听 Binlog（零侵入首选）**：伪装从库抓数据库底层日志投递到 Kafka 再进 ES，业务代码零耦合。

```text
[MySQL/PG 主库] ──Binlog/WAL──▶ [Debezium/Canal] ──▶ [Kafka] ──▶ [宽表聚合 Worker] ──_bulk──▶ [ES 集群]
                                                                       ▲
                                                           (按 updated_at 兜底每日核对)
```

> **生产避坑**：MQ 异步消费写入 ES 时可能出现消息乱序（旧更新晚到覆盖了新数据）！务必把数据库里的 **`version` 或毫秒 `updated_at`** 传给 ES 的 **`version_type=external`** 参数，让 ES 自动拒收版本号更小的陈旧消息！

### 第 14 课 `【核心必学】` `Nested` 数组与避免字段爆炸（Mapping Explosion，关 `dynamic` 瞎建字段！）

ES 里藏着两个结构设计巨坑：第一，普通 JSON 对象数组（如 `comments: [{author:"张三", score:5}, {author:"李四", score:1}]`）在 ES 底层会被**扁平化成平行数组** `author:[张三,李四]`、`score:[5,1]`，导致搜“张三且评分=1”居然莫名其妙命中！需要保持数组内对象关联关系时，必须显式声明为 **`"type": "nested"`**。第二，绝不能把用户自定义动态 Key（如 `{"attr_99812": "红色"}`）直接丢进默认索引——每个新 Key 都会在集群全局元数据（Cluster State）里永久加一个字段，很快突破 1,000 字段红线引发**Mapping Explosion（字段爆炸）**拖垮整个集群！

```json
PUT /products_v2
{
  "mappings": {
    "dynamic": "strict",
    "properties": {
      "specs": {
        "type": "nested",
        "properties": {
          "k": { "type": "keyword" },
          "v": { "type": "keyword" }
        }
      }
    }
  }
}
```

> **生产避坑**：生产核心业务索引强烈建议设 **`"dynamic": "strict"`**（出现未定义字段直接拒写报错）或 **`"dynamic": false`**（存原文但不建索引），动态扩展属性一律转成 `[{"k":"颜色","v":"黑"}]` 的 `nested` 或 `flattened` 字段存储！

### 第 15 课 `【核心必学】` 日志场景降本：`Data Stream` + `ILM` 热温冷自动滚动删除

把微服务日志全灌进一个叫 `app-logs` 的单索引？三个月后涨成 5TB 巨无霸，删过期数据慢如蜗牛还极易炸分片！ELK / OpenSearch 日志平台的标准省钱降本大法是 **`Data Stream`（数据流）+ `ILM`（Index Lifecycle Management，索引生命周期管理）**：系统自动按大小（如单分片满 50GB）或按天滚动（Rollover）切分新索引——最近 3 天放高速 SSD **热节点（Hot）**扛写入，4–30 天自动迁到廉价大盘 **温/冷节点（Warm/Cold）**只读压缩，满 90 天整块索引秒级 **`Delete`** 释放空间，全自动无人值守！

```json
PUT /_ilm/policy/logs_90d_policy
{
  "policy": {
    "phases": {
      "hot":    { "actions": { "rollover": { "max_primary_shard_size": "40gb", "max_age": "1d" } } },
      "warm":   { "min_age": "3d",  "actions": { "forcemerge": { "max_num_segments": 1 }, "shrink": { "number_of_shards": 1 } } },
      "delete": { "min_age": "90d", "actions": { "delete": {} } }
    }
  }
}
```

> **生产避坑**：千万别在日志索引里用 `DELETE BY QUERY` 逐行删除 90 天前的旧日志！那会触发海量的段重写与磁盘 IO 风暴；用 ILM 按周期整块删除底层滚动索引，几乎 0 开销瞬间释放几百 GB 空间。

<details>
<summary>自测：为什么在写入 ES 的数据同步任务中，推荐使用 version_type=external 配合数据库的 updated_at 时间戳？</summary>
异步消息队列或并发同步任务中，较早生成的更新事件可能晚于最新事件到达 ES；开启 external version 后，ES 会拒绝版本号小于等于当前已存版本的写入，彻底防止陈旧数据反覆盖新数据。
</details>

## 阶段三：分片规划、集群调优与防雪崩（第 16–24 课）

### 第 16 课 `【核心必学】` 交互计算器：分片数量与 JVM 堆内存规划

ES 集群 80% 的莫名宕机、查询超时和节点失联，追根溯源都是上线前拍脑袋瞎配了分片数和内存！规划集群只需记住三个硬约束：① 单分片目标体积落在 **`10 GB – 50 GB`**；② 单节点承载的分片总数不超过 **`每 GB JVM 堆内存 20 个分片`**（例如 16GB 堆的节点最多扛 320 个分片）；③ 堆内存严格控制在物理内存 50% 以内且封顶 `31 GB`。下面用交互计算器输入你的预计数据量与机器规格，一键算出最优主分片数与节点拓扑：

> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `es_shard_calc_lab`。

```bash
# 一秒体检线上集群每个节点的分片负载与堆内存水位
curl -s "http://localhost:9200/_cat/allocation?v"
curl -s "http://localhost:9200/_cat/nodes?v&h=name,heap.percent,ram.percent,cpu,load_1m,node.role"
```

> **生产避坑**：规划容量时别忘了算上**副本分片（Replica）翻倍占用**和**至少预留 20%–30% 的磁盘水位安全线**（超过 `85%` 低水位线停止分配新分片，超过 `95%` 洪水线整库直接锁定只读！）。

### 第 17 课 `【核心必学】` 单个分片甜点大小：`10 GB – 50 GB`！（别建几千个 1MB 碎分片！）

很多新手以为分片越多并发越快，按天建索引、每天开 10 个主分片 1 个副本，一年攒出 7,300 个每个只有几 MB 的“碎玻璃分片”！殊不知**每个 Shard 本质上都是一个完整的 Lucene 独立实例**，就算里面只有 1 条数据，照样要常驻占用 JVM 堆内存、文件句柄和元数据开销。过多碎分片（Oversharding）会直接把集群拖入无休止的 Full GC；反过来单分片大到 200 GB，一旦节点重启恢复搬运数据能耗时半天。把单个分片稳稳控制在 **`10 GB – 50 GB`**，是全行业用血泪换来的黄金甜点区。

```bash
# 揪出集群里所有小于 1GB 的碎分片或大于 60GB 的巨无霸分片
curl -s "http://localhost:9200/_cat/shards?v&s=store:desc&h=index,shard,prirep,docs,store,node" | head -n 20
```

> **生产避坑**：中小业务总数据量不到 20GB 的索引，**主分片数直接设为 `1`（配 1 个副本保高可用）**就够了！别被老版本默认 5 个主分片的过时教程误导，ES 7+ 默认就是 1 个主分片。

### 第 18 课 `【核心必学】` JVM 堆铁律：不超过机器物理内存的 50%，且 ≤ `31 GB`（保 Compressed Oops 指针压缩！）

给一台 128 GB 内存的豪华服务器装 ES，把 JVM 堆内存设成 `-Xms96g -Xmx96g` 听起来很豪气？老师傅告诉你：**这会直接让性能暴跌！** 背后藏着两条铁律：① **Lucene 极度依赖操作系统的文件系统缓存（Page Cache）**来缓存倒排索引文件，如果堆把内存全占光，搜索每次都要落物理磁盘，慢到怀疑人生；② JVM 有一项叫 **Compressed Oops（压缩普通对象指针）**的黑科技，堆在约 `31 GB` 以下时用 32 位压缩指针寻址，一旦超过 `32 GB` 阈值指针立刻膨胀为 64 位，**设 40GB 堆实际能放的对象比 31GB 还少**，且 GC 停顿暴涨！

```bash
# config/jvm.options.d/heap.options（64GB 物理机标准黄金配置）
-Xms30g
-Xmx30g
```

```bash
# 启动后验真：日志里必须出现 heap size [30gb], compressed ordinary object pointers [true]
grep -i "compressed ordinary object pointers" /var/log/elasticsearch/*.log
```

> **生产避坑**：`-Xms` 和 `-Xmx` 必须设成**完全相等**（防运行时堆动态扩缩触发额外抖动），且在 `/etc/elasticsearch/elasticsearch.yml` 开启 `bootstrap.memory_lock: true` 严禁操作系统把 ES 堆内存交换到 Swap 磁盘分区！

### 第 19 课 `【核心必学】` 集群红黄绿健康态与防脑裂（Master 节点奇数 3 台）

ES 的集群健康灯就像交通信号灯，一眼就能看穿生死：**`Green`（绿灯）** 代表所有主分片和副本分片全员健康；**`Yellow`（黄灯）** 代表主分片全在、服务可正常读写，但**部分副本分片没地方分配**（典型原因：你只起了一台单机节点却设了 1 个副本，ES 绝不会把主副分片放同一台机器！）；**`Red`（红灯）** 代表**已有主分片丢失离线**，此时数据残缺，属于最高级别 P0 故障！为了防止网络分区引发两拨节点各选一个主节点的**脑裂（Split Brain）**，生产具备 Master 资格的节点数必须配为**奇数（3 台起步）**，让法定多数票（Quorum = `N/2 + 1`）永远唯一。

```bash
# 一键查看集群红黄绿状态，并定位具体是哪块分片卡在 UNASSIGNED
curl -s "http://localhost:9200/_cluster/health?pretty"
curl -s "http://localhost:9200/_cluster/allocation/explain?pretty"
```

> **生产避坑**：千万别搭“2 台节点”的所谓高可用 ES 集群！2 节点的法定票数是 `2/2 + 1 = 2`，挂掉任意 1 台整个集群立刻失去多数派陷入不可用，比单机故障面还翻倍；**高可用集群最少 3 节点起步**。

### 第 20 课 `【核心必学】` 慢查询日志定位、断路器（Circuit Breaker）与 OOM 排查

线上突然有接口耗时飙到 10 秒，或者客户端频繁收到 `circuit_breaking_exception: [parent] Data too large`，千万别慌！**断路器（Circuit Breaker）** 其实是 ES 的保命保险丝——当某条畸形大聚合或深分页估算内存快撑爆 JVM 堆（默认超 95%）时，它宁愿直接报错掐死这条查询，也不让整个节点 OOM 崩溃拖垮全站。排查慢查询和内存刺客，只需要开启**索引级慢查询日志**并配合 **`profile: true`**，就能精确到毫秒揪出是哪个子句拖慢了全场。

```json
# 为索引动态开启慢查询日志（超过 500ms 即记录 WARN 级完整 DSL）
PUT /products_read/_settings
{
  "index.search.slowlog.threshold.query.warn": "500ms",
  "index.search.slowlog.threshold.fetch.warn": "200ms"
}
```

```json
# 抓到可疑查询后加上 profile: true，透视每个子句精确耗时（纳秒级）
POST /products_read/_search
{
  "profile": true,
  "query": { "match": { "title": "无线降噪" } }
}
```

> **生产避坑**：遇到 `circuit_breaking_exception` 别盲目调高断路器百分比！先去查 `_tasks?detailed=true&actions=*search` 揪出元凶查询（常见于高基数 `terms` 聚合、巨型 `terms` 列表或没限制 `size` 的查询），从查询端根治。

### 第 21 课 `【核心必学】` 头号安全事件：禁用公网无鉴权 `9200`（历史上无数企业库被勒索清空！）

ES 在互联网安全史上留过血淋淋的教训：早年版本默认关闭密码认证且监听 `9200` 端口，无数开发者图省事在云服务器把 `9200` 对公网开放，结果上线不到 20 分钟，全网自动化僵尸脚本就把索引删光，只留下一个名叫 `please_read_me_btc` 的勒索索引！从 ES 8.x 起官方终于强制默认开启安全认证与 TLS，但生产依然必须守住三条铁底线：**① 防火墙与安全组严禁公网暴露 `9200/9300`；② 全程强制 HTTPS + 强密码/API Key；③ 按业务分配只读/只写最小角色（RBAC）**。

```yaml
# elasticsearch.yml 强制绑定内网网卡并开启安全与 TLS
network.host: 10.0.1.15
xpack.security.enabled: true
xpack.security.http.ssl.enabled: true
xpack.security.transport.ssl.enabled: true
```

> **生产避坑**：绝对不要把 `elastic` 超级管理员账号直接配进业务微服务代码里！用 Kibana 或 `/_security/api_key` 为每个应用签发**仅能读写指定索引的最小权限 API Key**，即便业务侧泄露也伤不到其他索引。

### 第 22 课 `【核心必学】` Elasticsearch vs OpenSearch 许可协议与选型对照

2021 年 Elastic 公司修改开源协议（从 Apache 2.0 切换为 SSPL / Elastic License，2024 年又补加 AGPLv3），AWS 随即基于 ES 7.10 分叉发起了完全 Apache 2.0 协议的 **OpenSearch** 开源项目。如今两者都已高度成熟：如果你追求**最新 Lucene 极致向量量化、ES|QL 新查询语言和商业版开箱即用生态**，且不做“把 ES 包装成云托管服务转售”的生意，**Elasticsearch 8/9** 非常稳健；如果你要求**纯粹宽松的 Apache 2.0 协议、深度托管在 AWS OpenSearch Service**、且想免费使用告警/异常检测/SQL 插件，**OpenSearch 2/3** 性价比拉满。

```text
核心差异速览：
- 许可协议：ES (AGPLv3 / SSPL / Elastic License)  vs  OpenSearch (纯 Apache 2.0)
- 高级特性：ES 部分安全/机器学习/跨集群复制收费     vs  OpenSearch 安全/告警/异常检测全免费开源
- 客户端库：切勿混用！ES 8+ 官方客户端会校验服务端标识，OpenSearch 须用 opensearch-py / opensearch-js
```

> **生产避坑**：两者的核心 Query DSL 和 Mapping 语法至今依然 **90%+ 高度兼容**，但在写应用层代码时务必封装一层薄薄的 `SearchClient` 适配器，且升级前确认所用中文 IK 分词插件版本与服务端小版本号**严格一一对应**。

### 第 23 课 `【核心必学】` 灾备快照（Snapshot to S3/OSS）与定期恢复演练

哪怕 ES 是派生检索库，如果全量 50 亿条历史日志或商品宽表索引遭误删，靠从头跑一遍全量回灌可能要花 12 小时，期间搜索全瘫！ES 原生内置了**增量物理快照（Snapshot & Restore）**机制：把整个集群的段文件直接增量备份到 **S3 / 阿里云 OSS / 腾讯云 COS**。首次全量备份后，后续每天只传新增的 Lucene Segment 块，又快又省钱；真发生误删索引事故，几分钟就能从对象存储一键拉回！

```json
# 1. 注册 S3 对象存储快照仓库
PUT /_snapshot/prod_s3_backup
{
  "type": "s3",
  "settings": { "bucket": "company-es-snapshots", "base_path": "prod-cluster", "compress": true }
}

# 2. 触发异步增量快照（建议配合 SLM 策略每天自动定时执行）
PUT /_snapshot/prod_s3_backup/snap_20261226?wait_for_completion=false
{ "indices": "products_*", "include_global_state": false }
```

> **生产避坑**：和 SQLite 一样，**绝对不要直接用 Linux `cp` 或 `rsync` 拷贝运行中 ES 节点的数据目录当备份**！拷贝出来的分段和元数据必坏无疑，官方唯一受支持的备份方式就是 Snapshot API，且每季度务必在测试环境演练一次真正 `_restore`！

### 第 24 课 `【核心必学】` 毕业实战：建商品搜索索引（别名 + IK + 权重 + 过滤缓存 + 滚动重建）

把整门课的精华浓缩成一套可直接上线复用的**商品搜索索引生产脚本**：严格显式 Mapping（关闭 `dynamic` 防字段爆炸）+ 中文 `ik_max_word / ik_smart` 黄金分词 + `Alias` 读写别名隔离 + `bool.filter` 缓存加速与 `title^3` 加权 + `search_after` 游标翻页。直接复制到 Kibana Dev Tools 或用 `curl` 跑通即可验真！

```json
PUT /shop_products_v1
{
  "settings": { "number_of_shards": 1, "number_of_replicas": 1 },
  "mappings": {
    "dynamic": "strict",
    "properties": {
      "sku_id":      { "type": "keyword" },
      "status":      { "type": "keyword" },
      "category":    { "type": "keyword" },
      "price_cents": { "type": "integer" },
      "sales":       { "type": "integer" },
      "title":       { "type": "text", "analyzer": "ik_max_word", "search_analyzer": "ik_smart" },
      "desc":        { "type": "text", "analyzer": "ik_max_word", "search_analyzer": "ik_smart" }
    }
  },
  "aliases": { "shop_products": {} }
}
```

```json
POST /shop_products/_search
{
  "size": 10,
  "query": {
    "bool": {
      "must": [{ "multi_match": { "query": "主动降噪耳机", "fields": ["title^3", "desc"] } }],
      "filter": [
        { "term": { "status": "ON_SALE" } },
        { "range": { "price_cents": { "gte": 20000, "lte": 200000 } } }
      ]
    }
  },
  "sort": [ "_score", { "sales": "desc" }, { "sku_id": "asc" } ]
}
```

> **生产避坑**：多字段排序里最后拼上一个唯一决胜字段（如 `sku_id: asc`），不仅保证同分商品翻页顺序绝对稳定不漂移，也顺带为下一跳无缝启用 `search_after` 铺平了道路！

<details>
<summary>自测：为什么在 Elasticsearch 中，JVM 堆内存通常建议不超过 31GB（即便服务器有 128GB 内存）？</summary>
超过约 31–32GB 后 JVM 无法再启用 Compressed Oops 指针压缩，对象指针体积翻倍反而大幅降低有效堆容量；剩余物理内存交给操作系统 Page Cache 缓存 Lucene 倒排索引文件，搜索反而快得多！
</details>

<details>
<summary>自测：查询“状态等于 ON_SALE 且价格 ≤ 1000 元”时，为什么放 bool.filter 比放 bool.must 更快？</summary>
filter 上下文只判断“是否匹配（Yes/No）”而不计算相关性 _score，且 Elasticsearch 会自动缓存高频 filter 的 Bitset 位图供后续请求毫秒级复用。
</details>

## 附录 A：避坑速查
- 主分片数创建后**不可直接原地改**（须建新索引 + 别名切换）。
- 金额/订单号/状态码一律用 `keyword` 或整数，**别用 `text` 分词**！

## 附录 B：配套衔接
- 与关系库/向量库选型对比 → [《NoSQL、对象存储与海量存储》](../nosql-storage-sharding-course/NoSQL_对象存储与海量数据架构_MongoDB_S3_时序_向量_分库分表教程.html)

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. ES 两大不可违背硬件铁律：**① 单分片控制在 `10–50 GB`（拒绝几千个几 MB 碎分片）；② JVM 堆不超过物理内存 50% 且 ≤ `31 GB`（保指针压缩 + 留一半内存给 Lucene OS Cache！）**。
2. 建索引第 1 天一定加 **Alias（别名）** 并关闭无节制 `dynamic` 字段爆炸——将来改 Mapping 只需新建索引 `_reindex` 后原子切别名，零停机！
3. 精确条件/状态/时间范围一律丢进 **`bool.filter`**（走 Bitset 缓存不算分！）；深度翻页用 **`search_after + PIT`** 别用 `from: 50000`！

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：放任 ES 默认 dynamic mapping 把字段全建歪、把 1 个节点硬分 50 个主分片导致堆内存炸裂、深翻页 `from=50000` 把节点 OOM。救火顺序：① 禁公网裸露（开 TLS/鉴权）并立刻关闭问题大查询；② 深翻页改用 `search_after` + `PIT`；③ 按「单分片 10–50GB」重规划索引并走 alias 切换。

### 三、随身工具箱与老手组合口诀
- Elasticvue / Kibana Dev Tools（高效调试 DSL、`_analyze` 看 IK 分词结果）
- Rally（官方 ES 基准压测工具）
- _cat/shards & _cat/nodes?v（命令行 1 秒查分片分布、红黄绿健康与堆水位）

> **组合用法口诀**：提前写死显式 Mapping（区分 `text` / `keyword` / 向量）→ 用 ILM 自动滚存冷热日志索引 → 查慢词必用 `_analyze` 与 `profile: true`。

### 四、「一招验真」带徒弟自检
- **通关动作**：用 `_analyze` API 对比 `standard` 与中文分词器对同一句长文本的切词差异，并写出一条使用 `search_after` 而非 `from/size` 的翻页查询。
