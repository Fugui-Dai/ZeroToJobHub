## 阶段 7：Redis 高可用、集群与线上运维（第 44～48 课）

> **阶段导读**：一台 Redis 再快，机器一拔电全公司也得瘫痪！这 5 课教你大公司怎么把 Redis 部署成 **“主从不丢、哨兵自愈、集群扩容量、故障秒定位、监控大盘一目了然”** 的钢铁架构。

---

### 第 44 课：主从复制（一主二从，读写分离）

> **🎯 本课目标**：搭起“1 个老板写 + 2 个小弟读”的复制架构，彻底理解**全量同步**、**增量同步**、**无盘复制**与**主从延迟**隐患。
> **⏱ 预计耗时**：40 分钟 ｜ **📍 阶段**：阶段 7 ｜ **🔑 核心词**：Master/Replica、读写分离、replid、offset、复制积压缓冲区、主从延迟

#### 1. 大白话引入

一台 Redis 读压力扛不住了，或者怕它挂了数据没备份，就找两个小弟（**从节点 Replica**，旧称 Slave）实时照抄老板（**主节点 Master**）的数据：
- **默认规矩**：只有老板能**写**，小弟默认**只读**（写压力一般小，读压力分摊给多个小弟，这叫 **读写分离**）。

#### 2. 核心原理：主从怎么同步数据？（面试必画！）

记住两个关键身份证：**`replid`**（数据集编号，标识跟着哪个老板）和 **`offset`**（抄到流水账第几个字节了）。

1. **全量同步（第一次相认 / 断开太久追不上了）**：
   - 从节点发 `PSYNC ? -1` → 主节点在后台 **`BGSAVE` 拍一张 RDB 快照**发给从节点；
   - 发快照期间主节点还在接收新写入，先暂存在 **复制缓冲区（replication buffer）** 里；
   - 从节点清空旧数据、加载完 RDB 后，主节点把暂存的增量命令补发过去！
2. **增量同步（网络闪断几秒重连）**：
   - 从节点报出自己之前的 `replid` 和 `offset`；
   - 只要这个位置还在主节点的 **复制积压缓冲区（`repl_backlog_buffer`，一块固定大小的环形内存）** 里没被覆盖，主节点**直接把漏掉的那几条命令补发过去**，不用重拍大快照！

> **💡 优化点**：① **主从级联架构（主 → 从 → 从）**，避免 10 个小弟同时找老板要 RDB 把老板打爆；② **无盘复制（`repl-diskless-sync yes`）**：直接把 RDB 通过网络流发给从节点，不先写本地硬盘，减轻磁盘 IO 压力！

#### 3. 动手敲一敲（Docker 快速体验“一主二从”，Windows / macOS / Linux 通用！）

```bash
docker network create redis-net
docker run -d --name r-master --network redis-net -p 6379:6379 redis:8-alpine
docker run -d --name r-slave1 --network redis-net -p 6380:6379 redis:8-alpine redis-server --replicaof r-master 6379
docker run -d --name r-slave2 --network redis-net -p 6381:6379 redis:8-alpine redis-server --replicaof r-master 6379

# 进主库看一眼角色和连接的小弟
docker exec -it r-master redis-cli INFO replication
# 在主库写，去从库立刻能读到！
docker exec -it r-master redis-cli SET hello "from-master"
docker exec -it r-slave1 redis-cli GET hello   # 输出："from-master"
# 试着在从库写：会报错 READONLY You can't write against a read only replica!
```

#### 4. 新手最常踩的坑（⚠️ 红线提醒）

> **⚠️ 两个坑**：① 主从默认是**异步复制**，老板刚写成功回给用户“OK”还没来得及抄给小弟，这瞬间老板挂了 → **会丢一小段数据**；② **主从延迟**：读到过期未同步的旧数据（强一致场景如分布式锁绝不能读从库！）。

#### 5. 验收练习与自测题

- **🎯 验收标准**：说明如果 `repl_backlog_buffer` 设得太小，线上网络抖动 1 分钟可能引发什么可怕后果。

<details>
<summary>点击查看自测题答案与解析</summary>

- **答**：旧的 `offset` 会被新写入迅速覆盖，所有重连的从节点都无法走增量同步，被迫**同时触发全量 RDB 同步（复制风暴）**，瞬间打爆主节点的 CPU、内存与网卡！

</details>

---

### 第 45 课：哨兵模式 Sentinel（故障自动转移与防脑裂）

> **🎯 本课目标**：解决主从模式最大痛点——“老板半夜 3 点宕机了，难道要人爬起来手动改配置？”，搞懂哨兵选举流程与**脑裂防护**！
> **⏱ 预计耗时**：35 分钟 ｜ **📍 阶段**：阶段 7 ｜ **🔑 核心词**：Sentinel、主观下线 sdown、客观下线 odown、故障转移 Failover、脑裂 Split-Brain

#### 1. 大白话引入

主从模式里，小弟挂了不要紧，但如果**老板（Master）突然断电了**，整个系统就没法写入了！
**哨兵（Sentinel）** 就是**雇来 3 个（必须是奇数，方便投票！）专门盯梢的保安**：每 1 秒向老板发 `PING` 查岗；一旦确认老板真凉了，保安们投票选出一个头领，**自动挑最靠谱的小弟提拔成新老板**，并通知业务客户端连新地址！

#### 2. 故障转移 4 步流程（面试必考！）

1. **主观下线（sdown）**：保安 A 发现老板超时没回 `PING`，心里犯嘀咕：“我觉得老板挂了。”
2. **客观下线（odown）**：保安 A 去问其他保安，**凑够法定票数（`quorum`，如 3 票里至少 2 票）**也说挂了 → 大家盖章：“老板**确实挂了**！”
3. **选主（从节点挑新老板）**：按顺序过滤/PK：
   - 踢掉已断线/失联太久的；
   - 优先选 **优先级（`replica-priority`）最高（数字越小越高）** 的；
   - 再选 **复制偏移量 `offset` 最大**（数据抄得最全！）的；
   - 还平手就选 `runid` 字典序最小的。
4. **扶正与通告**：向新老板发 `SLAVEOF NO ONE`；让其他小弟改认新老板；通过发布订阅通知客户端切换地址！

#### 3. 什么是“脑裂（Split-Brain）”？怎么防？

想象**机房网络突然断开**：旧老板本身没死，只是和保安、小弟失联了。保安们以为老板死了，提拔了一个新老板！结果**同一时刻出现两个老板**——部分老客户还傻傻往旧老板里写数据；等网络恢复，旧老板被迫降级成小弟并清空重同步，**期间写入的数据全部蒸发！**

**防脑裂双保险配置（背下来！）**：
```conf
min-replicas-to-write 1       # 老板身边至少得连着 1 个活着的小弟，否则拒绝写入！
min-replicas-max-lag 10       # 而且小弟心跳延迟不能超过 10 秒！
```
一旦旧老板被网络孤立，它连不到小弟，立刻**自我熔断拒绝写入**，从源头杜绝数据白写丢失！

> **🧪 一键亲手演练**：想真正 `docker stop` 杀掉老板、亲眼看哨兵自动切换新主？直接复制 **附录 C.2** 的 `sentinel.conf` 与 `docker-compose.yml` 即可 1 分钟跑起来！

#### 4. 验收练习与自测题

- **🎯 验收标准**：说出为什么哨兵至少要部署 **3 个（奇数个）**而不是 2 个。

<details>
<summary>点击查看自测题答案与解析</summary>

- **答**：哨兵故障转移需要**超过半数（majority）**投票选出执行切换的 Leader。2 个哨兵挂掉 1 个就剩 1 个，凑不满过半票且无法容错；3 个哨兵允许挂 1 个还能正常运行（2/3 达成多数）。

</details>

---

### 第 46 课：Redis Cluster 分片集群（海量数据扩展）

> **🎯 本课目标**：解决单机内存上限瓶颈（比如需要存 200GB 热数据），彻底搞懂 **16384 个哈希槽（Hash Slot）**、Gossip 协议、`MOVED/ASK` 重定向与 **Hash Tag**！
> **⏱ 预计耗时**：45 分钟 ｜ **📍 阶段**：阶段 7 ｜ **🔑 核心词**：Redis Cluster、16384 Hash Slot、CRC16、Gossip、MOVED/ASK、Hash Tag

#### 1. 大白话引入

哨兵模式再稳，**每台机器还是得存一份一模一样的全量数据**（比如单机最大 64GB，你就只能装 64GB）。
要存 200GB 怎么办？**开多家分店（数据分片）！**
**Redis Cluster**（官方去中心化集群）直接把所有 Key 分成了 **`16384` 个小格子（哈希槽 Hash Slot）**：
- 假设 3 主 3 从（每主配 1 个从做高可用备份）：
  - 主节点 A 管槽 `0 ~ 5460`
  - 主节点 B 管槽 `5461 ~ 10922`
  - 主节点 C 管槽 `10923 ~ 16383`
- 任何 Key 来了，算一下 **`CRC16(key) % 16384`** → 算出在哪个槽，就直接发给哪台主节点！

```diagram
Key "user:1001" ─▶ CRC16 % 16384 = 7205 ─▶ 落在 [主节点B: 5461~10922] (配从节点B')
```

#### 2. 面试 4 连追问（答上来稳加分！）

1. **为什么槽数是 `16384` 而不是 `65536`（2 的 16 次方）？**
   - 节点间靠 **Gossip 协议**每秒互相发心跳包同步槽位表（用位图 bitmap 表示）：`16384 ÷ 8 = 2KB`；如果用 `65536`，每次心跳包就要 `8KB`（浪费 4 倍带宽！）；且 Redis Cluster 通常不超过 1000 个节点，16384 槽完全绰绰有余！
2. **`MOVED` 和 `ASK` 重定向有啥区别？**
   - **`MOVED`**：永久搬家！客户端连错店了，节点告诉你“这个槽归 `B` 管，下次直接去 `B`，顺手更新你本地槽位缓存！”；
   - **`ASK`**：**正在扩缩容搬家途中**的临时跳转，只这一次过去问新店，先别改本地槽位映射！
3. **跨节点能执行 `MGET`、`MSET` 或多 Key Lua 吗？**
   - **默认不行！** 会报错 `CROSSSLOT Keys in request don't hash to the same slot`！
   - **解法：Hash Tag `{}`**！只对大括号里的内容算哈希！例如 **`order:{1001}:info`** 和 **`order:{1001}:items`** 都只对 `1001` 算槽位，保证落进**同一台机器**，完美支持批量与 Lua！
4. **Cluster 模式的限制**：只支持 `db0`（不能 `SELECT 1`）；多个独立槽位 Key 无法放进同一个事务。

> **🧪 一键亲手演练**：想在自己电脑上搭出完整 **3 主 3 从 Cluster 集群** 并亲眼看到 `-> Redirected to slot`？直接复制 **附录 C.3** 的 `docker-compose.yml` 运行即可！

#### 3. 验收练习与自测题

- **🎯 验收标准**：说出 `user:{42}:cart` 和 `user:{42}:profile` 为什么一定会落到 Redis Cluster 的同一台分片上。

<details>
<summary>点击查看自测题答案与解析</summary>

- **答**：因为带了 **Hash Tag `{42}`**，Redis Cluster 只会拿大括号里的子串 `"42"` 去计算 `CRC16("42") % 16384`，所以两个 Key 算出的槽位编号必然完全相同！

</details>

---

### 第 47 课：线上故障排查与安全加固

> **🎯 本课目标**：手握一份“Redis 线上出事救命清单”——会抓 **大 Key / 热 Key**、会查 **`SLOWLOG`**、看懂延迟尖峰元凶，并做好 **ACL 安全加固**！
> **⏱ 预计耗时**：45 分钟 ｜ **📍 阶段**：阶段 7 ｜ **🔑 核心词**：大 Key、热 Key、SLOWLOG、INFO、MEMORY USAGE、THP/Swap、ACL

#### 1. 大 Key 与热 Key：Redis 线上两大头号杀手！

| 杀手 | 长啥样（经验阈值） | 危害 | 发现工具 | 根治办法 |
| :--- | :--- | :--- | :--- | :--- |
| **大 Key** | String > 10KB～1MB；Hash/List/Set/ZSet 元素 > 5000～10000 | 读写卡死单线程、打爆网卡、集群内存严重倾斜、删除卡顿 | `redis-cli --bigkeys`、`MEMORY USAGE key`、离线解析 RDB（`rdbtools`） | **拆分成多个小 Key**（如按用户/日期分桶）；删大 Key 一定用异步 **`UNLINK`**；开启 `lazyfree` |
| **热 Key** | 某 1 个 Key 瞬间 QPS 远高于其他（如热搜第一明星官宣），打满单台分片 CPU/网卡 | 单机过载拖垮整个分片（Cluster 扩机器也没用，它只在 1 台上！） | `redis-cli --hotkeys`（需开启 LFU）、客户端代理监控、京东 HotKey 等 | **JVM/Go 本地缓存（如 Caffeine）**挡在最前面；或把热 Key 复制多份加后缀（`hot:1`、`hot:2`）分散到不同节点随机读 |

#### 2. 线上排查 4 步急救命令

```bash
# 1. 抓慢查询！（先确认配置：slowlog-log-slower-than 10000 微秒，即 10ms）
redis-cli -a "Redis@2026!" SLOWLOG GET 20

# 2. 体检单 Key 占用字节数（绝不乱扫全库，先定向查）
redis-cli -a "Redis@2026!" MEMORY USAGE shop:cart:1001

# 3. 测本机/网络固有延迟毛刺（持续跑着观察最大值）
redis-cli -a "Redis@2026!" --latency

# 4. 重点盯 INFO 里的关键指标：
#   connected_clients（连接数） / used_memory_human / mem_fragmentation_ratio（碎片率 >1.5 警惕！）
#   evicted_keys（因内存满被迫淘汰数，狂涨要报警！） / keyspace_hits & keyspace_misses（算命中率！）
#   latest_fork_usec（最近一次 BGSAVE fork 阻塞微秒数！）
```

#### 3. 隐藏的操作系统级“延迟尖峰”元凶

1. **Linux 透明大页（THP）**：会让 `BGSAVE` 的 `fork()` 写时复制变慢十几倍 → **生产必须关闭！**
2. **内存 Swap（交换分区）**：物理内存不够，系统把 Redis 热数据搬去硬盘，延迟瞬间飙到几百毫秒 → 调低 `vm.swappiness` 并留够内存冗余（建议至少留 **30% 余量** 给 COW）；
3. **AOF 刷盘阻塞**：磁盘 IO 被同机其他服务占满时，主线程写 AOF 可能被迫等待（可配 `no-appendfsync-on-rewrite yes` 权衡）。

#### 4. 安全加固清单（上线必做！）

- 绑定内网 IP，绝不对公网裸露 `6379`；设置超长强密码；
- **ACL 最小权限（Redis 6+）**：给业务账号只开读写命令，禁掉管理命令：
  ```text
  ACL SETUSER app_user on >StrongPass123 ~shop:* +@read +@write -@dangerous
  ```
- 禁用或重命名高危命令：`FLUSHALL`、`FLUSHDB`、`KEYS`、`CONFIG`、`DEBUG`。

#### 5. 验收练习与自测题

- **🎯 验收标准**：说出“如果监控显示某个分片节点 CPU 爆了，但其他分片很闲，大概率遇到了什么问题？怎么解？”。

<details>
<summary>点击查看自测题答案与解析</summary>

- **答**：大概率遇到了 **热 Key（或该分片存在频繁访问的大 Key / 慢命令）**！处理：先查 `SLOWLOG`、`--hotkeys` / `--bigkeys` 定位；热 Key 上 **本地二级缓存** 或 **多副本随机分散读**；大 Key 做拆分！

</details>

---

### 第 48 课：监控、压测、选型与多级缓存

> **🎯 本课目标**：会用 `redis-benchmark` 量化性能、知道监控大盘盯哪 6 个核心指标、能横向对比 **Redis vs Memcached vs 本地缓存**，并了解 **Valkey** 开源生态背景。
> **⏱ 预计耗时**：35 分钟 ｜ **📍 阶段**：阶段 7 ｜ **🔑 核心词**：redis-benchmark、Prometheus、Grafana、Caffeine、多级缓存、Memcached、Valkey

#### 1. 动手敲一敲：亲自压测你的 Redis！

```bash
# 50 并发客户端，共发 10 万次 SET 和 GET 请求（只用本地测试环境！）
docker exec -it learn-redis redis-benchmark -a "Redis@2026!" -t set,get -n 100000 -c 50 -q
# 典型输出参考：SET/GET 轻松达到 60,000 ~ 120,000 requests per second！
# 顺手感受一下 Pipeline 批量压测（-P 16）：速度会飙到几十万甚至上百万 QPS！
docker exec -it learn-redis redis-benchmark -a "Redis@2026!" -t set,get -n 100000 -c 50 -P 16 -q
```

#### 2. Prometheus + Grafana 监控大盘必盯 6 大指标

通常用 **`redis_exporter`** 采集指标喂给 **Prometheus**，在 **Grafana** 里画曲线并配飞书/企微告警：
1. **QPS / 命令耗时 P99**（99% 的请求耗时，比平均值真实得多！）
2. **内存使用率**（超过 75%～80% 预警，防 `fork` OOM）
3. **缓存命中率**（`hits / (hits + misses)`，突然暴跌说明雪崩或业务发错 Key！）
4. **淘汰 Key 数 `evicted_keys`**（突然飙升 = 内存不够用了）
5. **连接数 `connected_clients`**（防连接池泄漏打满上限）
6. **主从复制延迟与断开告警**

#### 3. 架构选型对比 + 多级缓存架构

| 组件 | 存储位置 | 数据结构 | 持久化/集群 | 典型速度 |
| :--- | :--- | :--- | :--- | :--- |
| **本地缓存（Caffeine / Go-cache）** | 后端程序自身内存 | 任意对象 | 无（重启丢、多机难同步） | **纳秒～微秒（最快！零网络！）** |
| **Redis** | 独立缓存服务器内存 | **极丰富**（5 大+工具箱） | 完善（RDB/AOF/哨兵/Cluster） | 亚毫秒（受网络 RTT 制约） |
| **Memcached** | 独立缓存服务器内存 | 仅简单 KV（多线程） | 无持久化、无原生集群 | 亚毫秒（老牌，现多被 Redis 替代） |

**大厂超热点“多级缓存架构”**：
```diagram
用户请求 ─▶ [CDN / Nginx OpenResty 缓存] ─▶ [后端本地内存 Caffeine (防热Key!)] ─▶ [Redis 集群] ─▶ [MySQL]
```
*(小难点：多机本地缓存更新后如何同步失效？**发一条 Redis Pub/Sub 或 MQ 广播**，通知所有后端节点清空本地那条旧缓存！)*

#### 4. 行业小常识：Redis 8.x 与 Valkey 9.x（2026 最新生态）

2024 年 Redis 调整协议后，Linux 基金会推出了完全 BSD-3 开源的 **`Valkey`**（2026 年 12 月已演进至 **Valkey 9.2.2**，带来无 fork 快照/全量同步、大 ZSet B+ 树底层与原生 Hot Key 检测等特性）；而官方 Redis 也于 **Redis 8.0**（2025 年 5 月）加入 **AGPLv3** 三协议回归开源，并将 **JSON / Search / TimeSeries / 布隆过滤器** 等整合进核心且新增 **Vector Sets**（2026 年 12 月最新稳定线 **Redis 8.12**）。**面试里顺口提一句，会显得你非常关注技术前沿！** 详表见 **附录 D.5**，所有基础命令与原理在两者上 **99% 通用**。

#### 5. 验收练习与自测题

- **🎯 验收标准**：说明为什么监控接口/缓存延迟要重点看 **P99 / P95**，而不能只看“平均耗时”。

<details>
<summary>点击查看自测题答案与解析</summary>

- **答**：平均值会被大量极快请求“摊平”掩盖真实卡顿！比如 99 个请求 1ms、1 个请求超时 5000ms，平均值只有 51ms 看起来还行，但每 100 个用户就有 1 个人卡到怀疑人生！**P99** 能真实暴露长尾慢请求。

</details>
