# Elasticsearch / OpenSearch 搜索与日志分析深入：倒排索引 / 分词 / BM25 / 向量混合


> **官方直链**（适配基线：`Elasticsearch 8.x/9.x · OpenSearch 2.x/3.x` · 核验 `2026-12`，参数与许可细则以官方最新文档为准）：[Elasticsearch 官方文档](https://www.elastic.co/guide/en/elasticsearch/reference/current/index.html) · [OpenSearch 官方文档](https://opensearch.org/docs/latest/)
>
> **跨课衔接**：基础通识见 [《消息队列与搜索引擎通识》](../mq-search-distributed/分布式消息队列与搜索引擎_Kafka_RabbitMQ_RocketMQ_ES教程.html)；与关系库/向量库选型对比见 [《NoSQL、对象存储与海量存储》](../nosql-storage-sharding-course/NoSQL_对象存储与海量数据架构_MongoDB_S3_时序_向量_分库分表教程.html)。ES/OpenSearch 是**派生检索库**，不替代 MySQL/PostgreSQL 保存唯一交易账本。
>
> **主流开发工具 / IDE**：推荐使用 **Kibana Dev Tools / OpenSearch Dashboards / Elasticvue** 以及 **VS Code（REST Client / YAML 扩展）** 或 **DataGrip / DBeaver**，勿用系统记事本编写 JSON DSL 与配置。

---

## 阶段一：原理、Mapping 与中文分词（第 1–8 课）

### 第 1 课 `【核心必学】` 倒排索引原理与核心术语映射

- MySQL `WHERE title LIKE '%降噪%'` 无法利用 B+ 树前缀定位，只能逐行扫描。
- Elasticsearch 底层 Lucene 采用**倒排索引（Inverted Index）**建立“词项 → 文档 ID 列表”：好比书后索引页，想查“降噪”直接翻到页码列表 `[1, 2]`，不用从第 1 页读到最后一页。

在词典前挂内存 **`FST`（有限状态转换器）** 压缩前缀加速词项定位，用 **`Roaring Bitmap`** 压缩文档 ID 集合并做快速交/并集，对数值、时间与地理范围使用 **`BKD 树`** 索引。

```text
正排（MySQL 行存储）          倒排索引（Lucene / ES）
doc 1: 华为 降噪 耳机   ──▶    "降噪" ──▶ [doc 1, doc 2]   (Term Dictionary + Posting List)
doc 2: 索尼 降噪 蓝牙   ──▶    "耳机" ──▶ [doc 1]
                               "索尼" ──▶ [doc 2]
查询 "降噪" AND "耳机"  ──▶    Bitmap[1,2] ∩ Bitmap[1] = [doc 1]
```


#### ES ↔ 关系数据库术语对照表

| Elasticsearch / OpenSearch | MySQL / PostgreSQL | 说明 |
| :--- | :--- | :--- |
| `Cluster`（集群） | 实例组 | 由多个协同节点构成（高可用最少 3 个 Master 资格节点） |
| `Index`（索引） | 表（`Table`） | 同结构文档的逻辑集合（配合 `Alias` 别名解耦） |
| `Document`（文档） | 行（`Row`） | JSON 格式存储的单条记录 |
| `Field`（字段） | 列（`Column`） | 文档内键值，须提前定义类型 |
| `Mapping` | Schema / DDL | 字段类型与分词器定义（创建后不可原地变更类型） |
| `Shard`（分片） | 分区 / 独立子实例 | 底层就是一个完整 Lucene 实例，分主（Primary）与副（Replica） |
| `Segment`（段） | 不可变数据块 | 分片内部写入单元，只追加不原地修改，删除靠 `.del` 位图标记 |

#### 集群角色与分布式查询两阶段（Query Then Fetch）

```text
[ Client ] ──HTTPS+API Key──▶ [ Coordinating 协调节点 ]
                                  ├── [ Master 候选节点 × 3 (奇数防脑裂) ]
                                  ├── [ Data-Hot  节点 (SSD, 近3天写入+热搜) ]
                                  │      └─ Shard P0: [Memory Buffer | translog | Segments]
                                  └── [ Data-Warm/Cold 节点 (大盘, 只读压缩归档) ]

Query Then Fetch（默认搜索两阶段，假设 from=0, size=10, 3 个分片）：
  阶段 1 Query ：协调节点广播请求 → 3 个分片各自返回本地 Top 10 的 (_id, _score)
  阶段 2 Fetch ：协调节点归并排序选出全局 Top 10 → 按 _id 批量回分片拉取 _source 正文
```


`Query Then Fetch` 解释了为何 `from: 50000, size: 10` 会拖垮集群：协调节点必须在内存中汇聚 `分片数 × 50,010` 条排序键。

```bash
# 查看分词结果（调试必备 _analyze 接口）
curl -s -X POST "http://localhost:9200/_analyze" -H 'Content-Type: application/json' -d '{
  "analyzer": "standard",
  "text": "Sony WH-1000XM5 Noise Canceling"
}'
```


**最小练习**：用 `_analyze` 对比 `"北京市朝阳区"` 在 `standard` 分词器下的切分粒度，并解释为何默认分词对中文查“朝阳”易误召回或失准。

---

### 第 2 课 `【核心必学】` Mapping 设计与字段类型选型表
#### 核心内容

**一句话：Mapping 设计与字段类型选型表。**

| 字段类型 | 是否分词 | 适用场景 | 注意事项 |
| :--- | :--- | :--- | :--- |
| `text` | 是 | 标题、正文模糊搜索 | 不可直接用于精确聚合或排序 |
| `keyword` | 否 | 订单号、状态码、品牌、标签 | 精确过滤、排序与 `terms` 聚合（长文本配 `ignore_above`） |
| `integer` / `long` | 否 | 金额“分”、计数、ID | **金额推荐整数“分”或 `scaled_float`，避免 `float` 浮点误差** |
| `scaled_float` | 否 | 带固定小数位的数值（如 `scaling_factor: 100`） | 底层以整数压缩存储，无浮点精度漂移 |
| `date` | 否 | 时间戳、发布时间 | 统一 ISO-8601 UTC 或 epoch millis |
| `wildcard` | 否 | 订单号、链路 ID 等短字符串中缀/后缀匹配 | 索引略膨胀，不用于长正文 |
| `nested` | 内部独立 | 需保持对象内字段关联关系的 JSON 数组 | 防数组扁平化误匹配 |
| `flattened` | 否 | 不可控动态扩展 KV 属性 | 防 Mapping Explosion 字段爆炸 |
| `dense_vector` | 否 | RAG 向量检索（HNSW） | 评估开启 `int8_hnsw` 量化降内存 |

```json
PUT /products_v1
{
  "mappings": {
    "dynamic": "strict",
    "properties": {
      "sku_code":    { "type": "keyword" },
      "status":      { "type": "keyword" },
      "brand":       { "type": "keyword" },
      "price_cents": { "type": "integer" },
      "created_at":  { "type": "date", "format": "strict_date_optional_time||epoch_millis" },
      "extra_tags":  { "type": "flattened" },
      "title": {
        "type": "text",
        "analyzer": "ik_max_word",
        "search_analyzer": "ik_smart",
        "fields": { "raw": { "type": "keyword", "ignore_above": 256 } }
      }
    }
  }
}
```

#### 错误写法 vs 正确写法

| 场景 | 错误写法 | 正确写法 |
| :--- | :--- | :--- |
| 新建生产索引 | 不建 Mapping，依赖 `dynamic: true` 自动推断 | 显式定义 Mapping + `dynamic: "strict"`（防双份 `text+.keyword` 浪费磁盘与字段爆炸） |
| 金额字段 | `"price": { "type": "float" }` | `"price_cents": { "type": "integer" }` 或 `scaled_float`（`scaling_factor: 100`） |
| 无需检索的大字段 | 默认 `index: true` 建倒排索引 | 设置 `"index": false`（仍存 `_source` 展示，省索引空间） |
| 长日志字符串做 `keyword` | 不设长度限制 | `"ignore_above": 256`（超长文本不入倒排，避免 Lucene 32KB term 硬报错） |

**常见误区**：对已建好的索引执行 `PUT /products_v1/_mapping` 仅能**新增字段**，无法把 `status` 从 `text` 原地改为 `keyword`，也无法改 `number_of_shards`。

---
### 第 3 课 `【核心必学】` Index Alias（别名）+ `_reindex` 零停机切索引

ES 倒排索引段不可变，**字段类型与主分片数创建后无法原地修改**。应用代码统一读写别名（如 `products_read` 与 `products_write`），升级结构时新建 `products_v2`、双写追平或按水位 `_reindex` 灌数、校验条数与抽样哈希、最后原子切换别名。

```text
切换前：App读/写 ──▶ [ alias: products_read ] ──▶ products_v1
迁数中：1) 建 products_v2（新 Mapping）
        2) 异步 _reindex（v1 → v2）
        3) 增量追平切换窗口内按 updated_at 变更的数据（防丢数据）
切换瞬间：POST /_aliases 原子 remove v1 + add v2（读写零中断）
回滚预案：保留 v1 至少 7 天，异常时原子把 alias 指回 products_v1
```


```json
POST /_reindex?wait_for_completion=false&requests_per_second=1500&slices=auto
{
  "source": {
    "index": "products_v1",
    "size": 1000
  },
  "dest": {
    "index": "products_v2",
    "op_type": "index"
  }
}
```


- `wait_for_completion=false` 返回异步 `task_id`，用 `GET /_tasks/<task_id>` 轮询进度，避免客户端 HTTP 超时断连。
- `requests_per_second` 对源集群限速，防止全量扫盘打满生产 IO；`slices=auto` 按源主分片并发拉取。

```json
POST /_aliases
{
  "actions": [
    { "remove": { "index": "products_v1", "alias": "products_read" } },
    { "add":    { "index": "products_v2", "alias": "products_read" } }
  ]
}
```


迁移大索引期间可临时将目标索引设 `refresh_interval: -1`、`number_of_replicas: 0` 加速写入；完成条数核对（`GET /products_v2/_count`）后再恢复 `refresh_interval: 1s` 和 `number_of_replicas: 1`。

---

### 第 4 课 `【核心必学】` 中文分词：`IK` 读写分离与自定义词库热更新

中文检索常用 **`analysis-ik`** 插件：
- **写入（`analyzer`）**：`ik_max_word` 最细粒度穷举切词（如“主动降噪耳机”拆出主动、降噪、耳机、主动降噪等），提升召回。
- **查询（`search_analyzer`）**：`ik_smart` 智能粗粒度切词，避免把用户短语拆得过碎导致无关命中，精准表达检索意图。
- **扩展词典**：配置 `IKAnalyzer.cfg.xml` 引用 HTTP 远程词典热拉行业新词与品牌型号，无需重启节点。

```xml
<!-- config/analysis-ik/IKAnalyzer.cfg.xml -->
<properties>
  <comment>IK Analyzer 扩展配置</comment>
  <entry key="ext_dict">custom/brands.dic</entry>
  <entry key="ext_stopwords">custom/stopwords.dic</entry>
  <entry key="remote_ext_dict">http://dict-service.internal/ik/hot_words.txt</entry>
</properties>
```


远程热更新接口必须满足三项契约：响应编码为 UTF-8 纯文本、每行一词、HTTP 响应头返回 **`Last-Modified` 和/或 `ETag`**（IK 插件默认每 60 秒发 `HEAD` 请求探测变化，无变更则不拉全文）。

```bash
curl -s -X POST "http://localhost:9200/_analyze" -H 'Content-Type: application/json' \
  -d '{"analyzer":"ik_max_word","text":"无线主动降噪耳机"}'
```


**搜索框输入联想（前缀补全）**：对商品标题子字段可配 `edge_ngram`（写入 `edge_ngram`，查询用 `standard`/`ik_smart`）替代性能差的通配符查询。

词典更新仅作用于**后续新写入文档与新查询**；历史旧文档如需生效，须执行 `POST /products_read/_update_by_query?conflicts=proceed` 或 `_reindex`。

---

### 第 5 课 `【核心必学】` `bool` 四子句（`filter` 缓存加速 vs `must` 算分）

| 子句 | 逻辑语义 | 计算 `_score` | 命中 Filter Bitset 缓存 | 推荐放入内容 |
| :--- | :--- | :--- | :--- | :--- |
| `must` | AND 必须匹配 | 是 | 否 | 标题/正文关键词 `match` |
| `filter` | AND 必须匹配 | **否** | **是** | 状态、租户、类目、价格/时间范围 |
| `should` | OR 加分/至少满足 | 是 | 否 | 召回扩展词、权重提升 |
| `must_not` | NOT 排除 | **否** | **是** | 屏蔽品牌/软删状态 |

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
      "should": [
        { "match": { "tags": "长续航" } }
      ],
      "must_not": [{ "term": { "brand": "BANNED_BRAND" } }]
    }
  }
}
```


#### 两个高频逻辑陷阱

1. **多 `should` 搭配 `must`/`filter` 失效**：当同级存在 `must` 或 `filter` 时，`should` 的 `minimum_should_match` 默认变为 **`0`**（变成纯加分可选，而非“至少满足一个”）。要表达“必须满足 A 或 B”，显式设置 `"minimum_should_match": 1`。
2. **纯过滤场景误用 `must`**：把 `status`、`tenant_id`、`created_at` 全塞进 `must`，白耗 CPU 打分并丢掉 Filter Bitset 缓存加速。对无需按相关性排序的列表页，使用 `bool.filter` 或 `constant_score`。

---

### 第 6 课 `【核心必学】` `BM25` 相关性打分与 `multi_match` 字段加权

`BM25` 基于三项直觉：词频饱和（TF，防关键词堆砌作弊）、逆文档频率（IDF，冷门词如 `XM5` 权重更高）、字段长度归一化（短标题命中高于长正文）。核心调节参数：`k1`（默认 `1.2`，控制词频饱和速度，越小饱和越快）与 `b`（默认 `0.75`，控制字段长度惩罚力度，`0` 表示不按长度惩罚）。

业务常用 `^` 调整多字段权重，并用 `type: "best_fields"`（默认，取最匹配字段为主分）或 `cross_fields`（地址/型号跨字段组合命中）：

```json
POST /products_read/_search
{
  "query": {
    "function_score": {
      "query": {
        "multi_match": {
          "query": "降噪耳机",
          "fields": ["title^3", "subtitle^1.5", "description"],
          "type": "best_fields",
          "tie_breaker": 0.3
        }
      },
      "functions": [
        {
          "field_value_factor": {
            "field": "sales",
            "factor": 0.1,
            "modifier": "log1p",
            "missing": 0
          }
        }
      ],
      "boost_mode": "sum",
      "max_boost": 5
    }
  }
}
```


加 `modifier: "log1p"` 与 `max_boost` 可防止爆款商品以压倒性销量碾压文本完全无关的搜索词。调试打分来源时可在请求体加 `"explain": true`（仅限开发调试，生产禁开）。

---

### 第 7 课 `【核心必学】` 聚合分析（Aggregations）

- **桶聚合（Bucket）**：对应 `GROUP BY`（`terms`、`range`、`date_histogram`、`composite`）。
- **指标聚合（Metric）**：对应 `AVG / MAX / MIN / SUM / COUNT / cardinality`（去重计数基于 HyperLogLog++，存在可控近似误差）。

```json
POST /products_read/_search
{
  "size": 0,
  "query": { "term": { "status": "ON_SALE" } },
  "aggs": {
    "daily_trend": {
      "date_histogram": {
        "field": "created_at",
        "calendar_interval": "day",
        "time_zone": "+08:00",
        "min_doc_count": 0
      }
    },
    "by_brand": {
      "terms": { "field": "brand", "size": 10 },
      "aggs": {
        "avg_price": { "avg": { "field": "price_cents" } },
        "sku_approx": { "cardinality": { "field": "sku_code", "precision_threshold": 3000 } }
      }
    }
  }
}
```


- 纯聚合统计务必加 `"size": 0` 免传原始文档。
- 国内业务 `date_histogram` 须显式传 `"time_zone": "+08:00"`，否则按 UTC 零点切天会导致北京时间 0–8 点归入前一天。
- 多节点 `terms` 聚合默认是近似值（各分片取本地 Top N 汇总）；需要遍历全量分组结果时改用 **`composite`** 聚合配合 `after_key` 分页，禁止把高基数字段（如 `user_id`、`trace_id`）直接丢进无限制 `terms` 引发 `TOO_MANY_BUCKETS` 熔断。

---

### 第 8 课 `【核心必学】` 向量混合检索：BM25 + `kNN / dense_vector` + `RRF`

- 纯关键词漏掉语义同义表达（搜“安静坐地铁的耳机”漏掉“主动降噪”），纯向量容易丢失型号/错误码精确匹配（搜 `ERR_CONN_RESET` 召回一堆相似报错）。
- 混合检索采用 **BM25 + `dense_vector`（HNSW）+ `RRF`（倒数排名融合）**：RRF 按名次倒数 `1 / (rank_constant + rank)` 求和，天然绕开 BM25 无界得分与余弦相似度 `[0, 1]` 尺度不可直接相加的难题。

```json
PUT /kb_chunks_v1
{
  "mappings": {
    "properties": {
      "tenant_id": { "type": "keyword" },
      "content":   { "type": "text", "analyzer": "ik_max_word", "search_analyzer": "ik_smart" },
      "embedding": {
        "type": "dense_vector",
        "dims": 1024,
        "index": true,
        "similarity": "cosine",
        "index_options": { "type": "int8_hnsw" }
      }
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
        { "standard": { "query": { "bool": {
          "must": [{ "match": { "content": "通勤降噪耳机" } }],
          "filter": [{ "term": { "tenant_id": "t_1001" } }]
        } } } },
        { "knn": {
          "field": "embedding",
          "query_vector": [0.02, -0.11, "..."],
          "k": 20,
          "num_candidates": 100,
          "filter": { "term": { "tenant_id": "t_1001" } }
        } }
      ],
      "rank_window_size": 50,
      "rank_constant": 60
    }
  }
}
```

#### 向量内存粗算参考（1,000 万条 × 1024 维，未计 HNSW 图边开销）

| 量化方式 | 单向量占用 | 1,000 万向量裸内存 | 适用建议 |
| :--- | :--- | :--- | :--- |
| `float32`（`hnsw`） | `4,096 B` | ~`38 GB` | 小规模高精度基准 |
| `int8_hnsw`（标量量化） | `1,024 B` | ~`9.5 GB` | 主流生产默认（召回率损失通常极小） |
| `bbq_hnsw`（二值量化） | `128 B` | ~`1.2 GB` | 超大规模需配重排（版本支持以官方为准） |

- 多租户知识库须把 `tenant_id` 放进 **`knn.filter` 预过滤**，防止先算完全局 Top 20 再过滤导致本租户召回归零。
- 注：上述 `retriever.rrf` 为 Elasticsearch 8.x/9.x 语法（OpenSearch 使用 `search_pipeline` + normalization processor，具体版本参数以各自官方文档为准）。

---
## 阶段二：写入性能、分页与数据同步（第 9–15 课）

### 第 9 课 `【核心必学】` 近实时（NRT）：`Refresh` → `Flush` → `Segment Merge`

```text
新文档写入
├──▶ [ Indexing Buffer (JVM 堆内存) ] ──(每 refresh_interval, 默认1s
  )──▶ [ OS Page Cache 新 Segment ] (可搜索 = Refresh)
│ │
└──▶ [ translog (内存/磁盘 WAL) ] ──────(达阈值 512MB 或 30min)────
  ──▶ fsync 落盘生成 Commit Point (持久化 = Flush)
│
后台合并碎片小段 + 物理清除标记删除文档 (Merge)
```


- **`index.translog.durability`**：默认 `request`（每次写请求强制 `fsync`，防断电丢已确认数据）；高吞吐且可容忍秒级窗口丢失的非核心日志可评估 `async`（配 `sync_interval: 5s`），核心搜索索引保持 `request`。
- **`refresh_interval`**：日志类或大批量导数场景调至 `30s` 甚至 `-1`，减少小段生成与 Merge CPU 消耗。

```json
PUT /app-logs-2026/_settings
{
  "index": {
    "refresh_interval": "30s"
  }
}
```


禁止在常规业务写入时逐条附带 `?refresh=true`，否则每秒产生数百微型 Segment，迅速耗尽磁盘 IOPS 与 Merge 线程。

---

### 第 10 课 `【核心必学】` `_bulk` 批量写入与逐条错误检查

单批请求体建议控制在 **`5–15 MB`**（先用几百到 2,000 条做基准压测确认最佳值，过大反而引发 GC 停顿与协调节点内存压力）：

```bash
curl -s -X POST "http://localhost:9200/_bulk" -H "Content-Type: application/x-ndjson" --data-binary '
{"index":{"_index":"products_v1","_id":"1001"}}
{"title":"索尼降噪耳机","price_cents":199900,"status":"ON_SALE"}
{"update":{"_index":"products_v1","_id":"1002"}}
{"doc":{"price_cents":89900}}
'
```


**Python 客户端检查部分失败与 429 退避示例**：
```python
import time
from elasticsearch import Elasticsearch, helpers

# 凭证与地址从环境变量注入，勿硬编码
def safe_bulk_index(es: Elasticsearch, actions: list[dict], max_retries: int = 3) -> list[dict]:
    pending = actions
    permanent_failed: list[dict] = []
    for attempt in range(max_retries):
        retryable: list[dict] = []
        # raise_on_error=False 允许逐条收集部分失败项而非丢弃整批反馈
        for ok, item in helpers.streaming_bulk(es, pending, chunk_size=500, raise_on_error=False):
            if ok:
                continue
            op_result = next(iter(item.values()))
            status = op_result.get("status", 0)
            if status in (429, 502, 503):
                retryable.append(op_result)
            else:
                permanent_failed.append(item)
        if not retryable:
            break
        # 生产环境应保留原始 action 映射，按 status=429 指数退避后只重发失败文档
        time.sleep(2 ** attempt)
        pending = []  # 示意：实际应由原始 doc_id 映射回完整 action 后重发
        permanent_failed.extend(retryable)
    return permanent_failed
```


- **易错点**：`_bulk` 外层返回 HTTP `200 OK` 不代表全部文档写入成功，须检查响应 JSON 中的 `"errors": true` 并逐条排查失败项（OpenSearch 对应使用 `opensearch-py` 客户端，勿混用 ES 8+ 客户端）。
- 注意写 NDJSON 文件末尾必须保留一个换行符 `\n`，否则最后一条静默丢失或报解析错误。

---

### 第 11 课 `【核心必学】` 深度分页：`search_after` + `PIT` 替代 `from: 50000`

| 方案 | 实时一致性 | 随机跳页 | 内存开销 | 适用场景 |
| :--- | :--- | :--- | :--- | :--- |
| `from + size`（≤ 10,000） | 一般 | 支持 | 随偏移线性暴涨 | C 端前 50 页常规翻页 |
| `scroll`（旧方案） | 快照一致 | 不支持 | 持续占旧段与堆 | 仅兼容老版本迁移 |
| **`search_after + PIT`** | **快照一致** | 仅向后翻 | **极低（常量）** | 生产深度分页、全量导出 |

```json
POST /products_read/_pit?keep_alive=1m

POST /_search
{
  "size": 20,
  "pit": { "id": "46ToAwMDaWR5...", "keep_alive": "1m" },
  "query": { "term": { "status": "ON_SALE" } },
  "sort": [ { "price_cents": "asc" }, { "_shard_doc": "desc" } ],
  "search_after": [ 19900, 482 ]
}
```


- 每次响应最后一条记录的 `"sort"` 数组原样作为下一页的 `"search_after"` 入参；导出结束后调用 `DELETE /_pit`（传入 `{"id": "..."}`）及时释放快照引用，避免阻碍过期 Segment 合并回收磁盘。 不通过无限调大 `index.max_result_window` 绕过保护。

---

### 第 12 课 `【核心必学】` 禁用野生前导通配符 `'*abc'`

FST 词典按前缀顺序组织，`'*8848'` 会触发全词典扫描推高 CPU。短标识字段（手机号尾号、订单号、链路 ID）需要子串匹配时改用 `wildcard` 字段或 `ngram` 自定义分词器：

```json
PUT /orders_v1
{
  "settings": {
    "analysis": {
      "tokenizer": {
        "order_ngram": { "type": "ngram", "min_gram": 3, "max_gram": 4, "token_chars": ["letter", "digit"] }
      },
      "analyzer": {
        "order_ngram_idx": { "type": "custom", "tokenizer": "order_ngram" }
      }
    }
  },
  "mappings": {
    "properties": {
      "phone_tail": { "type": "wildcard" },
      "order_no": {
        "type": "text",
        "analyzer": "order_ngram_idx",
        "search_analyzer": "keyword",
        "fields": { "raw": { "type": "keyword" } }
      }
    }
  }
}

PUT /_cluster/settings
{
  "persistent": { "search.allow_expensive_queries": false }
}
```


关闭 `search.allow_expensive_queries` 后，集群会自动拦截前导通配符、无索引字段脚本查询与未优化正则查询。

---

### 第 13 课 `【核心必学】` MySQL/PG → ES 同步三方案

| 方案 | 业务侵入 | 一致性 | 推荐场景 |
| :--- | :--- | :--- | :--- |
| 同步双写 | 高 | 低（易因网络抖动不一致） | 仅 Demo |
| Outbox / MQ 异步消费 | 中 | 高（可削峰与宽表聚合） | 中大型常规业务 |
| Canal / Debezium CDC | 极低 | 高 | 零侵入大型核心架构 |

```text
[MySQL/PG 主库] ──Binlog/WAL──▶ [Debezium/Canal] ──▶ [Kafka] ──▶ [宽
  表聚合 Worker] ──_bulk──▶ [ES 集群]
▲
(定时按 updated_at 兜底对账)
```


- **乱序覆盖防护（并发迟到消息）**：异步消费写入时传递业务表 `version`（或毫秒 `updated_at`）并设 `version_type=external`，ES 只接受版本号严格更大的更新，自动拒绝更旧版本的迟到消息并返 `409 Conflict`（业务层视为幂等跳过）。 同时统一使用源表主键作 ES `_id` 保证重放幂等。

```json
PUT /products_v1/_doc/1001?version=1735200000500&version_type=external
{
  "sku_code": "XM5-BLK",
  "title": "索尼主动降噪耳机",
  "price_cents": 199900,
  "status": "ON_SALE"
}
```


---

### 第 14 课 `【核心必学】` `Nested` 数组与防字段爆炸（Mapping Explosion）

普通对象数组底层会被扁平化为平行数组：文档包含 `{k:"颜色",v:"黑"}` 与 `{k:"尺寸",v:"L"}` 时，实际存为 `k: ["颜色","尺寸"]` 与 `v: ["黑","L"]`，查询 `k="颜色" AND v="L"` 会**误匹配**。使用 `nested` 让每个数组元素作为隐藏独立子文档存储：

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

POST /products_v2/_search
{
  "query": {
    "nested": {
      "path": "specs",
      "query": {
        "bool": {
          "filter": [
            { "term": { "specs.k": "颜色" } },
            { "term": { "specs.v": "L" } }
          ]
        }
      }
    }
  }
}
```


- 核心索引推荐设 `"dynamic": "strict"`（拒绝未定义字段）或 `"dynamic": false`（仅保存 `_source` 不建索引）。
- 单索引字段总数硬上限默认 `1000`（`index.mapping.total_fields.limit`），不可控动态 KV 属性优先改用 `flattened` 或数组 `{k, v}` 模型。

---

### 第 15 课 `【核心必学】` 日志场景降本：`Data Stream` + `ILM`

Data Stream 面向追加写时序数据（日志、指标、链路），底层自动管理多个只读隐藏后备索引 `.ds-<name>-*`，写入时只允许追加（`op_type: "create"`，且文档必须含 `@timestamp`）。

```text
[应用/Filebeat] ──▶ [ Data Stream: logs-app-prod ]
                          ├── Hot  (SSD, 可写, 满 40GB 或 1天 rollover)
                          ├── Warm (HDD, 只读, shrink + forcemerge=1 压紧)
                          ├── Cold (低成本盘, 只读, 可选 searchable snapshot)
                          └── Delete (满 90 天整块物理删除, 零逐行 IO)
```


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


避免用 `DELETE BY QUERY` 逐行删除过期日志（仅标 `.del` 位图不立即释放磁盘，且触发巨量 Merge）；用 ILM 按滚动周期整块释放底层索引。

---

## 阶段三：分片规划、集群调优与防雪崩（第 16–24 课）

### 第 16 课 `【核心必学】` 分片数量与 JVM 堆内存规划计算器

规划硬约束：
1. 单分片目标体积 **`10 GB – 50 GB`**。
2. 单节点承载分片总数 ≤ **`每 GB JVM 堆 20 个分片`**（如 30 GB 堆单机建议 ≤ 600 个分片）。
3. JVM 堆 ≤ 物理内存 50% 且封顶 **`31 GB`**（保留 OS Page Cache 与指针压缩）。

**演算示例（每日 500 GB 原始日志，保留 30 天，1 主 1 副）**：
- 总数据容量估算：`500 GB × 30 × 2（主+副）= 30 TB`（计入约 25% 磁盘安全水位余量，物理盘需 ≥ `40 TB`）。
- 单日主分片数：若目标单分片 `40 GB`，`500 / 40 ≈ 13`（取 `12` 或 `15` 按节点整除分布均匀）。
- 若 30 天全放同一节点组：`30 × 12 × 2 = 720` 分片 → 按每台 30GB 堆 600 分片上限，配冷热分离（3 台 Hot + 大盘 Warm）。

<!-- WIDGET:es_shard_calc_lab -->

```bash
curl -s "http://localhost:9200/_cat/allocation?v"
curl -s "http://localhost:9200/_cat/nodes?v&h=name,heap.percent,ram.percent,cpu,load_1m,node.role"
```


磁盘水位阈值（默认）：超 **`85%` 低水位**停止向该节点分配新分片；超 **`90%` 高水位**尝试迁出已有分片；超 **`95%` 洪水线**集群自动将索引锁为只读（`read_only_allow_delete`）。

---

### 第 17 课 `【核心必学】` 单分片甜点区（`10 GB – 50 GB`）

| 失衡形态 | 症状特征 | 治理方式 |
| :--- | :--- | :--- |
| **分片过多（Oversharding）** | 大量 10MB–500MB 小分片，堆内存长期 >75%、频繁 GC、Cluster State 同步慢 | ILM 增大 rollover 阈值、使用 `_shrink` 缩减分片或 `_reindex` 合并索引 |
| **分片过大（Undersharding）** | 单分片 > 100GB，单查询延迟高、节点宕机恢复耗时数小时 | 通过 `_split` 扩容分片（要求目标分片数是原分片整数倍）或新建索引 `_reindex` |

总数据量小于 20 GB 的业务索引，主分片数设为 **`1`**（配 `1` 副本）即可。

```bash
curl -s "http://localhost:9200/_cat/shards?v&s=store:desc&h=index,shard,prirep,docs,store,node" | head -n 20
```


---

### 第 18 课 `【核心必学】` JVM 堆配置与关键 `elasticsearch.yml` 参数

**指针压缩临界点（大白话）**：JVM 开启压缩指针（Compressed OOPs）后，用 32 位偏移量即可寻址约 31–32 GB 堆内存；一旦 `-Xmx` 越过该阈值（例如设为 32g 或 40g），JVM 被迫退回 64 位指针，导致实际可用对象容量反而不如 30g，且 GC 停顿更长。

```bash
# config/jvm.options.d/heap.options（64GB 物理机示例：-Xms 与 -Xmx 保持一致）
-Xms30g
-Xmx30g
```


```bash
grep -i "compressed ordinary object pointers" /var/log/elasticsearch/*.log
```


#### 生产宿主机必备内核与配置参数表

| 配置 / 内核参数 | 示例值 | 作用 |
| :--- | :--- | :--- |
| `cluster.name` | `prod-search` | 防止误加入其他集群 |
| `node.roles` | `[data_hot, ingest]` | 区分 Master / Data / Ingest 职责 |
| `network.host` | `10.0.1.15` | 仅绑定内网网卡，禁用公网裸露 |
| `bootstrap.memory_lock` | `true` | 禁止 OS 将 JVM 堆交换到 Swap |
| `vm.max_map_count`（Linux） | `262144` | 满足 Lucene `mmap` 大量分片文件句柄映射 |
| `vm.swappiness`（Linux） | `1` | 尽量避免换出热内存页 |
| `xpack.security.enabled` | `true` | 强制开启身份认证与 RBAC（基于角色的权限控制） |
| `xpack.security.http.ssl.enabled` | `true` | 强制 HTTPS/TLS 加密 |

---

### 第 19 课 `【核心必学】` 集群红黄绿健康态与防脑裂

- **`Green`**：主分片与副本分片全部分配健康。
- **`Yellow`**：主分片可用，但部分副本未分配（常见于单节点设 `number_of_replicas: 1` 或某数据节点重启中）。
- **`Red`**：存在主分片丢失离线，属 P0 数据残缺故障。
- **防脑裂**：具备 Master 资格的节点数须为**奇数（至少 3 台）**。2 台节点法定票数为 `floor(2/2)+1 = 2`，挂掉任意 1 台即整体无法选主；3 台允许容忍 1 台宕机。

```bash
curl -s "http://localhost:9200/_cluster/health?pretty"
curl -s "http://localhost:9200/_cluster/allocation/explain?pretty"

# 磁盘清理腾出空间后（水位降至 85% 以下），解除 95% 洪水线只读锁
curl -s -X PUT "http://localhost:9200/_all/_settings" -H 'Content-Type: application/json' \
  -d '{"index.blocks.read_only_allow_delete": null}'
```


---

### 第 20 课 `【核心必学】` 慢查询日志、断路器与 `profile: true`
**一句话：慢查询日志、断路器与 profile: true。**

```json
PUT /products_read/_settings
{
  "index.search.slowlog.threshold.query.warn": "500ms",
  "index.search.slowlog.threshold.fetch.warn": "200ms"
}
```

```json
POST /products_read/_search
{
  "profile": true,
  "query": { "match": { "title": "无线降噪" } }
}
```

- 阅读 `profile` 输出重点关注 `breakdown.create_weight`、`advance` 与 `match` 耗时（单位纳秒）。 常见断路器类型：`parent`（总堆内存 95% 保护）、`request`（单次请求聚合内存）、`fielddata`（误对 `text` 字段排序/聚合膨胀）。
- 触发 `circuit_breaking_exception` 时定位并取消失控任务，勿盲目调大阈值：

```bash
# 查看正在运行的搜索耗时任务并按 task_id 强制取消
curl -s "http://localhost:9200/_tasks?detailed=true&actions=*search"
curl -s -X POST "http://localhost:9200/_tasks/<node_id>:<task_id>/_cancel"
```

---
### 第 21 课 `【核心必学】` 安全防线：禁用公网无鉴权 `9200`

公网裸露未鉴权的 `9200` 端口极易在短时间内遭遇自动化脚本删库勒索。生产环境落实三条底线：
1. 安全组/防火墙严禁公网放行 `9200` / `9300`（`9300` 为节点间内部传输协议端口，仅限内网互信）。
2. 启用 TLS 加密传输与强身份认证。
3. 使用 `/_security/api_key` 按业务签发**仅限目标索引读/写的最小权限 API Key**，禁止在微服务中复用 `elastic` 超级管理员账号。

```json
POST /_security/api_key
{
  "name": "shop-search-readonly",
  "expiration": "90d",
  "role_descriptors": {
    "shop_reader": {
      "cluster": [],
      "indices": [
        { "names": ["shop_products*"], "privileges": ["read", "view_index_metadata"] }
      ]
    }
  }
}
```


API Key 的 `encoded` 值仅返回一次，须注入密钥管理服务（Vault/KMS）或受控环境变量，禁止提交进代码仓库。

---

### 第 22 课 `【核心必学】` Elasticsearch vs OpenSearch 选型对照

| 维度 | Elasticsearch 8.x / 9.x | OpenSearch 2.x / 3.x |
| :--- | :--- | :--- |
| 开源许可 | AGPLv3 / SSPL / Elastic License（以官方最新说明为准） | 纯 Apache 2.0 |
| 高级功能（安全/告警/异常检测） | 部分收费订阅 | 全免费开源内置 |
| 生态与新特性 | Lucene 向量量化、`ES\|QL` 迭代快 | 深度整合 AWS 托管生态 |
| 官方客户端 | `elasticsearch`（须与 ES 对应） | `opensearch-py` / `opensearch-js`（勿混用） |
| 混合检索语法 | `retriever.rrf` | `search_pipeline` + normalization |

两者核心 Query DSL 高度兼容；应用层建议封装薄 `SearchClient` 接口隔离方言差异，升级前核对三件事：服务端与客户端大版本号、中文 `analysis-ik` 插件精确小版本、自定义 Script/Ingest Pipeline 语法兼容性。

---

### 第 23 课 `【核心必学】` 灾备快照（Snapshot to S3/OSS）与恢复演练

禁止用 `cp` / `rsync` 直接拷贝运行中节点的数据目录（Segment 仍在写入与 Merge，拷出结果无法恢复）。官方唯一支持的备份机制为增量物理快照 API（配合 SLM 策略定时执行，并定期演练 `_restore`）：

```json
PUT /_snapshot/prod_s3_backup
{
  "type": "s3",
  "settings": { "bucket": "company-es-snapshots", "base_path": "prod-cluster", "compress": true }
}

PUT /_slm/policy/nightly_products_backup
{
  "schedule": "0 30 2 * * ?",
  "name": "<products-snap-{now/d}>",
  "repository": "prod_s3_backup",
  "config": { "indices": ["products_*"], "include_global_state": false },
  "retention": { "expire_after": "30d", "min_count": 7, "max_count": 30 }
}

# 灾难恢复演练：还原至带后缀的独立索引，验证条数与查询后再切别名
POST /_snapshot/prod_s3_backup/products-snap-2026.12.26/_restore
{
  "indices": "products_v1",
  "rename_pattern": "products_(.+)",
  "rename_replacement": "restored_products_$1"
}
```


---

### 第 24 课 `【核心必学】` 综合实战：商品搜索索引生产脚本

#### Lv1｜零基础最小版（保留本节原实战）

以下原有代码、命令和验收标准继续作为 Lv1 主证据；保留原文不重复堆一套。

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
  "aggs": {
    "categories": { "terms": { "field": "category", "size": 10 } }
  },
  "highlight": {
    "pre_tags": ["<em>"], "post_tags": ["</em>"],
    "fields": { "title": {} }
  },
  "sort": [ "_score", { "sales": "desc" }, { "sku_id": "asc" } ]
}
```


在 `sort` 末尾追加唯一决胜字段 `sku_id: asc`，既保证同分商品翻页顺序稳定，也为无缝接入 `search_after` 做准备；前端渲染 `highlight` 片段前注意做 XSS 转义，仅放行预期的高亮标签。

##### 运行与验收补全

- **目标**：保留上面的映射与检索 DSL，把它们作为 Lv1 生产索引入口；执行前先用标准库预检映射，避免把不兼容字段直接推到线上。
- **最低版本**：Python 3.11+；Elasticsearch/OpenSearch 使用组织锁定或官方当前受支持版本。将上段映射保存为 `mapping.json`，运行 `python validate_mapping.py mapping.json`。
- **预期输出**：`MAPPING_OK fields=7 strict=True`，随后才允许向新版本索引写入。
- **故意改错看坑**：把 `sku_id` 的 `type` 改成 `text` 后会让精确聚合和排序失真，预检应输出 `TYPE_MISMATCH sku_id` 并返回非零。原因是标识列需要 `keyword`；修法：保持 `sku_id` 为 `keyword`，把全文检索字段留给 `title/desc`。

##### Lv1 可运行预检脚本

```python
import json
import sys
from pathlib import Path

REQUIRED = {
    "sku_id": "keyword",
    "status": "keyword",
    "category": "keyword",
    "price_cents": "integer",
    "sales": "integer",
    "title": "text",
    "desc": "text",
}

def validate(mapping_path: str) -> list[str]:
    # 读取保存的索引模板并把错误收集完整，便于一次修复所有字段
    raw = Path(mapping_path).read_text(encoding="utf-8").lstrip()
    # 允许直接保存课程里的 PUT 请求块，但只解析其后的纯 JSON 正文
    if raw.startswith("PUT "):
        raw = raw.split("\n", 1)[1]
    payload = json.loads(raw)
    properties = payload.get("mappings", {}).get("properties", {})
    errors = []
    # dynamic=strict 能提前拦住拼错字段，生产映射不应静默接收脏数据
    if payload.get("mappings", {}).get("dynamic") != "strict":
        errors.append("STRICT_REQUIRED")
    for field, expected_type in REQUIRED.items():
        actual = properties.get(field, {}).get("type")
        if actual != expected_type:
            errors.append(f"TYPE_MISMATCH {field}:{actual}!={expected_type}")
    return errors

if len(sys.argv) != 2:
    raise SystemExit("usage: python validate_mapping.py mapping.json")
problems = validate(sys.argv[1])
if problems:
    print("\n".join(problems))
    raise SystemExit(1)
print(f"MAPPING_OK fields={len(REQUIRED)} strict=True")
```

#### Lv2｜进阶升级（正规大厂分层结构）

```text
product-search/
├── mappings/
│   ├── products-v1.json     # 版本化字段与分析器
│   └── schema-rules.yaml    # 类型、必填与兼容约束
├── ingestion/
│   ├── source/              # 权威数据库与变更流
│   ├── transform/           # DTO 清洗、价格单位与脱敏
│   └── bulk/                # 批量写入、重试与死信
├── aliases/
│   ├── deploy-index.py      # 新索引校验与原子切换
│   └── rollback-index.py    # 别名回退到只读旧版
├── queries/                 # 过滤、排序、聚合与分页契约
└── tests/                   # 同分翻页与高亮转义回归
```

| 分层 | 职责 | 失败边界 |
| --- | --- | --- |
| `mappings/` | 版本化字段类型、分析器与兼容约束 | 未做 mapping 兼容检查不得新建索引 |
| `aliases/deploy-index.py` | 新索引灌满并校验后再原子切别名 | 任一文档或查询校验失败保持旧别名 |
| `aliases/rollback-index.py` | 一键把别名切回只读旧版 | 旧索引未保留只读快照时不得发布 |

`aliases/deploy-index.py` 用别名切换实现“先灌新索引、再原子切流”，不直接破坏在线索引：

```python
import os
import urllib.request
import json

BASE = os.environ["SEARCH_URL"].rstrip("/")
new_index = "shop_products_v2"
alias = "shop_products"

def request(method: str, path: str, body: dict | None = None):
    # URL 与凭据只从环境读取，脚本不把生产地址写死到仓库
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(
        BASE + path, data=data, method=method,
        headers={"Content-Type": "application/json"},
    )
    # 非 2xx 立即失败，阻止后续把流量切到空索引或坏索引
    with urllib.request.urlopen(req, timeout=5) as response:
        return response.status, json.loads(response.read() or b"{}")

status, _ = request("PUT", f"/{new_index}")
assert status in (200, 201)
status, _ = request("POST", "/_aliases", {
    "actions": [
        {"remove": {"index": "shop_products_v1", "alias": alias}},
        {"add": {"index": new_index, "alias": alias}},
    ]
})
assert status == 200
print(f"ALIAS_SWITCHED={alias}->{new_index}")
```

#### Lv3｜准上线加固清单（Production Readiness Gate）

- [ ] **配置隔离**：集群地址、服务账号与证书走环境变量或密钥中心；禁止无认证实例裸露公网。
- [ ] **可观测**：检索接口记录 `request_id`、索引别名、分片耗时、超时与召回数，查询词和用户字段按规范脱敏。
- [ ] **稳定性**：HTTP 客户端超时、批量写入有 byte 上限和退避；分页使用 `search_after + 唯一决胜字段`，避免深分页耗尽堆。
- [ ] **安全底线**：按索引与别名最小授权，查询强制租户过滤；高亮片段先转义后只放行受控标签，防止 DOM XSS。
- [ ] **发布与回滚**：mapping 只追加兼容字段；建新索引→回填→数量校验→别名切换，旧索引只读保留以便秒级回退。
- [ ] **CI 门禁**：测试同分翻页稳定性、敏感字段不入索引、批量失败可重试以及别名切换失败可回滚。

**可测验收**：① 20 页深分页无重复/漏项，同分商品顺序稳定；② 映射预检对错误 `keyword/text` 类型 100% 拒绝，别名切换失败不会移除旧索引指向。

简历量化表述：实现商品搜索映射预检与别名原子切换，确保同分分页稳定、错误字段上线前拦截率 100%，并保留旧索引秒级回滚。

---

## 附录 A：常见错误与报错排查表

| 报错 / 症状 | 常见根因 | 排查与修复 |
| :--- | :--- | :--- |
| `circuit_breaking_exception` | 大聚合、无限制 `size` 或深分页估内存超阈值 | 查 `_tasks?detailed=true` 定位元凶查询并限流改造 |
| `mapper_parsing_exception` | 写入字段类型与显式 Mapping 冲突 | 核对上游数据格式（如字符串数字/日期格式） |
| `TOO_MANY_BUCKETS` | 高基数字段嵌套 `terms` 聚合超桶上限 | 改为只聚合低基数字段、加过滤范围或改 `composite` |
| `cluster_block_exception: read-only` | 磁盘水位超过 `95%` 洪水线 | 清理过期索引/扩盘后手动解除 `read_only_allow_delete` |
| 集群长期 `Yellow` | 副本无法分配（如单机设 1 副本） | 开发单机设 `replicas: 0`；查 `/_cluster/allocation/explain` |
| 集群 `Red` | 主分片离线或文件损坏 | P0 排查离线节点与磁盘，必要时从 Snapshot 恢复 |
| `_bulk` HTTP 200 但部分数据缺失 | 未检查响应体 `"errors": true` | 遍历 `items` 记录并针对性重试/告警 |
| `401 / 403` 或 TLS 握手失败 | 客户端与服务端版本/证书/API Key 不匹配 | 核对最小权限 API Key、CA 证书与客户端库匹配 |
| `search_phase_execution_exception` | `from+size > 10000` 或分片执行失败 | 改用 `search_after + PIT`，核对分片日志 |
| `429 es_rejected_execution_exception` | 写/搜线程池队列打满 | 降低并发与单批 `_bulk` 大小，客户端指数退避 |
| `Document contains at least one immense term` | `keyword` 字段写入超 32KB 长文本 | 配置 `ignore_above: 256` 或改为 `text` |

### 附录：速查表与自查清单（合并）

#### 附录 B：配套衔接与常见误区对比

| 错误做法 | 正确做法 |
| :--- | :--- |
| 将精确过滤/状态/时间放进 `bool.must` | 放进 `bool.filter`（不算分、命中缓存） |
| 对 `text` 字段做 `terms` 聚合或排序 | 改用 `keyword` 或多字段 `.raw` |
| `from: 50000` 深翻页或调大 `max_result_window` | 使用 `search_after + PIT` |
| 放任 `dynamic: true` 接收任意动态键 | 设 `dynamic: strict` + `nested`/`flattened` |
| 每次单条写加 `?refresh=true` | 使用 `_bulk`（`5–15 MB`/批）并保持合理 `refresh_interval` |
| 价格字段用 `float` | 统一使用整数“分”或 `scaled_float` |
| `cp`/`rsync` 运行中数据目录做备份 | 使用 Snapshot API 备份至 S3/OSS |
| 2 台 Master 节点凑高可用 | 奇数 3 台及以上起步 |
| `-Xmx32g` 越过指针压缩临界线 | 设为 `30g` 或 `31g` 以保留 Compressed OOPs |

- 与关系库/向量库选型对比 → [《NoSQL、对象存储与海量存储》](../nosql-storage-sharding-course/NoSQL_对象存储与海量数据架构_MongoDB_S3_时序_向量_分库分表教程.html)

#### R3 定向补强 · elasticsearch-opensearch-course

##### 反适用边界：什么时候不要用
- 搜索索引不是订单主库：刷新可见有延迟，分片文档更新不是跨文档事务，重建映射与索引也可能丢历史。 需要强一致扣款、唯一约束与联表写入时改用数据库，再异步投影到搜索。
- 任意用户字段都用动态映射会产生字段爆炸和类型冲突，生产前定义显式 mapping 与模板；`keyword` 用于精确筛选，`text` 用于分词检索，二者不能凭感觉互换。 深分页或一次导出一百万条用 `from/size` 会重排序，改用搜索游标或后台导出，不把大聚合当免费统计。

##### 官方工具清单
- **Elasticsearch/OpenSearch 官方 Kibana Dev Tools 或 rest API**：先验证 mapping、analyzer、`_explain`、profile 和 shard 查询，不以总命中数判断性能。
- **官方集群健康、cat API、节点指标**：查看黄色/红色原因、分片大小与线程池拒绝，不能只看 CPU。
- **官方索引生命周期/快照工具**：验证模板回滚、滚动索引与恢复；快照不是唯一备份。
- **框架官方客户端**：查看批量失败条目与重试，不把 HTTP 200 批量响应都当成功。

##### 最小实践闭环：一千万行日志的收敛检索
- 只用课程样例生成日志，定义时间、租户、等级和消息四类字段，限制查询时间窗与租户过滤。 写一条关键词加等级的检索，再保存耗时、命中、分片和查询开销；通过字段类型、索引模板或查询形状解决一个瓶颈，并观察写入与存储代价。
- 完成证据包括 mapping、样例文档、冷热数据清理策略、批量部分失败、一次恢复与搜索相关性样例；“返回了数据”不证明排序和质量正确。

##### 闭卷自测
<details class="qa-box">
<summary>1. 为什么新写文档搜不到，稍后又出现？</summary>
<p>索引刷新不是逐写同步提交，搜索在刷新后可见。刷新更频繁会增加段合并代价。</p>
</details>
<details class="qa-box">
<summary>2. 聚合结果为什么和数据库 COUNT 不同？</summary>
<p>可能尚未刷新、分片近似统计、过滤条件或文档版本不一致。核对精度参数与数据同步时点。</p>
</details>
<details class="qa-box">
<summary>3. 排序字段应如何建模？</summary>
<p>用于排序和精确条件通常建 keyword/专门的数值或日期字段；对 text 排序没有业务排序意义，还要考虑排序内存上限。</p>
</details>

## 实战要点与随身工具箱

### 一、核心实战 3 条要点
1. 单分片控制在 `10–50 GB`；JVM 堆 ≤ 物理内存 50% 且 ≤ `31 GB`（保持指针压缩与 OS Page Cache）。
2. 首日建索引即写显式 Mapping（设 `dynamic: strict`）并挂 `Alias`，后续字段变更通过 `_reindex` + 原子切别名零停机完成。
3. 精确过滤入 `bool.filter`，深度翻页用 `search_after + PIT`，严禁公网裸露 `9200`（强制内网 + TLS + 最小权限 API Key）。

### 二、常见问题排查顺序
1. 集群异常（`Yellow`/`Red`）→ 先查 `/_cluster/health` 与 `/_cluster/allocation/explain`。
2. 节点高 CPU / OOM → 查 `_tasks?detailed=true`、慢查询日志与是否存在通配符前导匹配/高基数聚合。
3. 数据不一致 → 核对 `_bulk` 响应 `"errors"` 字段、CDC/MQ 延迟及 `version_type=external`。

### 三、随身工具箱与组合用法
- `Elasticvue` / `Kibana Dev Tools`：调试 DSL、查看 `_analyze` 分词结果。
- `Rally`：官方 ES 基准压测工具。
- `_cat/shards` & `_cat/nodes?v`：快速核查分片分布、红黄绿健康与堆水位。

> **组合流程**：显式 Mapping + Alias → ILM 滚动冷热索引 → 慢词/慢查询必查 `_analyze` 与 `profile: true`。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`JVM`** | Java Virtual Machine | Java 虚拟机：把字节码翻译给不同系统运行 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`BM25`** | Best Matching 25 | 经典关键词相关性打分算法 |
| **`HTTP`** | HyperText Transfer Protocol | 网页明文传输协议，浏览器和服务器沟通的基础规则 |
| **`TLS`** | Transport Layer Security | 传输层安全加密协议，给网络连接上锁（SSL 的现代版） |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`HNSW`** | Hierarchical Navigable Small World | 向量库最常用的高速近邻搜索索引 |
| **`GC`** | Garbage Collection | 垃圾回收：自动清理无用内存，太频繁会卡顿 |
| **`S3`** | Simple Storage Service | 对象存储协议标准，用来存图片、视频和备份 |
| **`NoSQL`** | Not Only SQL | 非关系型数据库统称（Redis/MongoDB 等） |
| **`CDC`** | Change Data Capture | 变更数据捕获：盯数据库日志实时同步改动到下游 |
| **`YAML`** | YAML Ain't Markup Language | 靠缩进表示层级的配置文件格式（Docker/K8s/CI 常用） |
| **`XSS`** | Cross-Site Scripting | 跨站脚本攻击：往网页塞恶意 JS 偷凭证或冒充操作 |
| **`UTF-8`** | Unicode Transformation Format 8-bit | 全球通用文字编码，保存文本和代码默认选它防中文乱码 |


### 精通级毕业验收项目与交付标准（Elasticsearch / OpenSearch 搜索与日志分析深入：倒排索引 / 分词 / BM25 / 向量混合）

- **综合实战任务**：设计一套缓存/检索/消息队列实战方案（含键设计、过期淘汰、积压与一致性策略）。核心检验术语：`JVM`、`API`、`BM25`、`HTTP`。
- **安全与边界红线**：内网隔离部署，设内存上限与防雪崩随机过期。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 模拟缓存击穿/消息重复消费/节点切换后系统仍能自稳并输出指标 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 把缓存当唯一真相来源，或自动提交位移导致故障丢消息 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
