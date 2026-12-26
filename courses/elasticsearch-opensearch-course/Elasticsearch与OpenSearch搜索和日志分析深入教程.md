# Elasticsearch / OpenSearch 搜索与日志分析深入：倒排索引 / 分词 / BM25 / 向量混合

> **官方直链**（适配基线：`Elasticsearch 8.x/9.x · OpenSearch 2.x/3.x` · 核验 `2026-12`）：[Elasticsearch 官方文档](https://www.elastic.co/guide/en/elasticsearch/reference/current/index.html) · [OpenSearch 官方文档](https://opensearch.org/docs/latest/)
> *定位：对 [《消息队列与搜索引擎通识》](../mq-search-distributed/分布式消息队列与搜索引擎_Kafka_RabbitMQ_RocketMQ_ES教程.html) 的**独立搜索引擎深挖版**；切记 ES 是**派生检索库**，**绝不能取代 MySQL/PG 当主账本！***

## 阶段一：原理、Mapping 与中文分词（第 1–8 课）
### 第 1 课 `【核心必学】` 为什么 `LIKE '%手机%'` 慢死，而 ES 毫秒级返回？
**倒排索引**（词 → 文档 ID 列表）+ `FST` 词典 + 数字/经纬度 **`BKD 树`**！
### 第 2 课 `【核心必学】` **Mapping 设计铁律**：`text`（分词模糊搜）vs `keyword`（精确过滤/聚合/排序）
### 第 3 课 `【核心必学】` 已建字段类型改不了！必须用 **Index Alias（别名）+ `_reindex`** 零停机切索引
### 第 4 课 `【核心必学】` 中文分词实战：`IK`（`ik_max_word` 建索引 / `ik_smart` 搜索词）+ 自定义业务词库热更新
### 第 5 课 `【核心必学】` 查询核心：**`bool` 四子句**（`filter` 走缓存不算分！`must` 算相关性分！）
```json
{
  "query": {
    "bool": {
      "must": [{ "match": { "title": "降噪 耳机" } }],
      "filter": [
        { "term": { "status": "ON_SALE" } },
        { "range": { "price_cents": { "lte": 100000 } } }
      ]
    }
  }
}
```
### 第 6 课 `【核心必学】` `BM25` 相关性打分直觉与 `multi_match` 字段权重（`title^3`）
### 第 7 课 `【核心必学】` 聚合分析（Aggregations）：桶聚合 `terms` + 指标聚合 + 价格分档
### 第 8 课 `【核心必学】` 向量混合检索：BM25 关键词 + `kNN / dense_vector` + `RRF` 融合重排（RAG 黄金搭档！）

## 阶段二：写入性能、分页与数据同步（第 9–15 课）
### 第 9 课 `【核心必学】` 近实时（NRT）真相：`Refresh`（1s 可搜）→ `Flush`（`translog` 落盘）→ `Segment Merge`
### 第 10 课 `【核心必学】` 批量写入必用 **`_bulk` API**（每批 `5–15 MB`），绝不逐条 `POST`！
### 第 11 课 `【核心必学】` **深度分页红线**：告别 `from: 50000`，改用 **`search_after` + `PIT`**！
### 第 12 课 `【核心必学】` 禁用野生通配符前导匹配 `'*abc'`（全词典扫描打爆 CPU！）
### 第 13 课 `【核心必学】` MySQL/PG → ES 同步 3 方案（Outbox MQ / Canal・Debezium CDC / 双写补偿）
### 第 14 课 `【核心必学】` `Nested` 数组与避免字段爆炸（Mapping Explosion，关 `dynamic` 瞎建字段！）
### 第 15 课 `【核心必学】` 日志场景降本：`Data Stream` + **`ILM` 热温冷自动滚动删除**

## 阶段三：分片规划、集群调优与防雪崩（第 16–24 课）
### 第 16 课 `【核心必学】` 交互计算器：分片数量与 JVM 堆内存规划
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `es_shard_calc_lab`。
### 第 17 课 `【核心必学】` **单个分片甜点大小：`10 GB – 50 GB`！**（别建几千个 1MB 碎分片！）
### 第 18 课 `【核心必学】` **JVM 堆铁律：不超过机器物理内存的 50%，且 ≤ `31 GB`（保 Compressed Oops 指针压缩！）**
### 第 19 课 `【核心必学】` 集群红黄绿健康态与防脑裂（Master 节点奇数 3 台）
### 第 20 课 `【核心必学】` 慢查询日志定位、断路器（Circuit Breaker）与 OOM 排查
### 第 21 课 `【核心必学】` **头号安全事件**：禁用公网无鉴权 `9200`（历史上无数企业库被勒索清空！）
### 第 22 课 `【核心必学】` Elasticsearch vs OpenSearch 许可协议与选型对照
### 第 23 课 `【核心必学】` 灾备快照（Snapshot to S3/OSS）与定期恢复演练
### 第 24 课 `【核心必学】` 毕业实战：建商品搜索索引（别名 + IK + 权重 + 过滤缓存 + 滚动重建）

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
