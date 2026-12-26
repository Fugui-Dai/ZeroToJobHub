## 阶段 5：Redis 写进代码与高频业务实战（第 36～38 课）

> **阶段导读**：从这一阶段起，你不再只是在黑框里敲命令玩玩具，而是真正把 Redis 接进后端服务里，写出**连接池、Pipeline 提速、Lua 原子脚本、生产级分布式锁、滑动窗口限流与多机登录态**！

---

### 第 36 课：用代码连接 Redis（客户端、连接池与序列化）

> **🎯 本课目标**：掌握 Java / Go / Python 三种语言连接 Redis 的标准姿势，彻底理解**连接池**和**序列化避坑**，写出第一个“缓存查询接口”。
> **⏱ 预计耗时**：45 分钟 ｜ **📍 阶段**：阶段 5 ｜ **🔑 核心词**：Lettuce/Redisson、go-redis、redis-py、连接池、序列化、Cache-Aside

#### 1. 大白话引入

如果每次查 Redis 都要“TCP 三次握手 → 验证密码 → 发 `GET` → 四次挥手断开”，光打电话接通就花了好几毫秒！
**连接池（Connection Pool）**就像**公司前台预先借好 20 条专线电话**：谁要用直接拿起话筒说话，用完放回池里给下一个请求复用，零等待！

#### 2. 序列化大坑提醒（新手必看！）

在 Java 里，Spring 默认的 `RedisTemplate` 会用 `JdkSerializationRedisSerializer`，结果你去可视化工具里一看 Key，变成了一串火星文 `\xac\xed\x00\x05t\x00\x04user`！
**最佳实践**：Key 永远用 **UTF-8 字符串**（如 `StringRedisSerializer`），Value 用 **JSON**（人类可读、跨语言互通，Go/Python 也能读 Java 写进去的缓存！）。

#### 3. 动手敲一敲（经典 Cache-Aside 缓存查询接口，三语言对照！）

```java
// 【Java - Spring Boot + StringRedisTemplate + Jackson JSON】
// 依赖：spring-boot-starter-data-redis
@Service
public class ProductService {
    private final StringRedisTemplate redis;
    private final ProductMapper mapper;
    private final ObjectMapper json;

    public Product getById(Long id) throws Exception {
        String key = "shop:product:" + id;
        // 1. 先查 Redis
        String cached = redis.opsForValue().get(key);
        if (cached != null) {
            return json.readValue(cached, Product.class);
        }
        // 2. 没命中 → 查 MySQL
        Product p = mapper.findById(id);
        if (p == null) {
            return null; // (第43课这里会加上“缓存空值防穿透”！)
        }
        // 3. 回填 Redis 并加随机过期时间防雪崩（30分钟 + 0~5分钟抖动）
        long ttl = 1800 + ThreadLocalRandom.current().nextInt(300);
        redis.opsForValue().set(key, json.writeValueAsString(p), Duration.ofSeconds(ttl));
        return p;
    }
}
```

```go
// 【Go - go-redis/v9】go get github.com/redis/go-redis/v9
rdb := redis.NewClient(&redis.Options{
    Addr:     "127.0.0.1:6379",
    Password: "Redis@2026!",
    DB:       0,
    PoolSize: 50, // 连接池大小
})

func GetProduct(ctx context.Context, id uint64) (*Product, error) {
    key := fmt.Sprintf("shop:product:%d", id)
    // 1. 先查 Redis
    val, err := rdb.Get(ctx, key).Result()
    if err == nil {
        var p Product
        _ = json.Unmarshal([]byte(val), &p)
        return &p, nil
    }
    if err != redis.Nil {
        return nil, err // Redis 故障需记录/降级
    }
    // 2. 没命中 → 查 MySQL
    p, err := queryMySQL(ctx, id)
    if err != nil || p == nil {
        return nil, err
    }
    // 3. 回填 Redis（带随机 TTL）
    bs, _ := json.Marshal(p)
    ttl := time.Duration(1800+rand.Intn(300)) * time.Second
    _ = rdb.Set(ctx, key, bs, ttl).Err()
    return p, nil
}
```

```python
# 【Python - redis-py】pip install redis
import json, random, redis

pool = redis.ConnectionPool(
    host="127.0.0.1", port=6379, password="Redis@2026!",
    db=0, decode_responses=True, max_connections=50,
)
rdb = redis.Redis(connection_pool=pool)

def get_product(product_id: int):
    key = f"shop:product:{product_id}"
    cached = rdb.get(key)
    if cached is not None:
        return json.loads(cached)
    product = query_mysql(product_id)
    if product is None:
        return None
    ttl = 1800 + random.randint(0, 300)
    rdb.set(key, json.dumps(product, ensure_ascii=False), ex=ttl)
    return product
```

#### 4. 新手最常踩的坑（⚠️ 红线提醒）

> **⚠️ 两个高频生产坑**：① **绝别每次请求里 `new Redis()` 新建连接池！** 连接池必须全局单例复用，否则瞬间耗尽服务器端口；② **一定要设置合理的超时时间**（如连接超时 2s、读超时 1s），别让 Redis 抖一下就把全站所有接口拖死等待 60 秒！

#### 5. 验收练习与自测题

- **🎯 验收标准**：说明为什么 Python 示例里设置了 `decode_responses=True`（以及不设会怎样）。

<details>
<summary>点击查看自测题答案与解析</summary>

- **答**：不设置 `decode_responses=True` 时，`redis-py` 默认返回字节串 `bytes`（例如 `b'hello'`）而不是字符串 `'hello'`，写代码时每次都得手动 `.decode('utf-8')` 非常容易出错。

</details>

---

### 第 37 课：提速利器与复合原子操作（Pipeline / 事务 / Lua）

> **🎯 本课目标**：掌握批量提速 10～50 倍的 **Pipeline（管道）**、搞懂 **Redis 事务为什么不支持回滚**，学会写第一段 **Lua 原子脚本**！
> **⏱ 预计耗时**：45 分钟 ｜ **📍 阶段**：阶段 5 ｜ **🔑 核心词**：Pipeline、MULTI/EXEC/WATCH、不回滚、Lua 脚本、EVAL/EVALSHA

#### 1. 大白话引入

- **Pipeline（管道）**：把 1000 句 `SET` 打包塞进一个快递箱一次发给 Redis，等它一次回信——**把 1000 个 RTT 压成 1 个 RTT！**（注意：Pipeline **不保证原子性**，中间可以插进别人的命令，且一次别塞 10 万条防撑爆缓冲区，建议每批 **500～2000 条**。）
- **Redis 事务（`MULTI / EXEC / WATCH`）**：把几条命令放进队列里打包按顺序执行，中间不被别人插队。
  - **⚠️ 面试超高频坑**：**Redis 事务不支持像 MySQL 一样的运行时出错回滚！** 如果第 2 条命令因为类型不对报错（比如对字符串做了 `INCR`），第 1 条和第 3 条依然照常成功！Redis 作者认为这种报错是程序员写代码 Bug，开发测试时就该改好，为了极致速度和简单性故意不做回滚。
  - **`WATCH`（乐观锁）**：`EXEC` 之前如果有人偷偷改了我盯着的 Key，整个事务自动取消返回 `(nil)`。
- **Lua 脚本（王炸神器！）**：把一段**带 `if/else` 判断 + 多次读写**的小程序直接发到 Redis 服务端里执行。因为 Redis 核心是单线程，**整段 Lua 脚本执行期间，没有任何其他命令能插进来——天生强原子性 + 只有 1 次网络 RTT！**

#### 2. 动手敲一敲（Pipeline 实测提速 + Lua 原子扣库存！）

```python
# 【Python】亲眼对比不用 Pipeline vs 使用 Pipeline 写 10000 条数据的耗时！
import time, redis
rdb = redis.Redis(host="127.0.0.1", port=6379, password="Redis@2026!", decode_responses=True)

t1 = time.perf_counter()
for i in range(10000):
    rdb.set(f"bench:normal:{i}", i, ex=60)
print(f"普通逐条写耗时: {(time.perf_counter()-t1)*1000:.1f} ms")

t2 = time.perf_counter()
pipe = rdb.pipeline(transaction=False)
for i in range(10000):
    pipe.set(f"bench:pipe:{i}", i, ex=60)
    if (i + 1) % 1000 == 0:   # 分批提交，避免单批过大
        pipe.execute()
print(f"Pipeline 批量写耗时: {(time.perf_counter()-t2)*1000:.1f} ms")
# 通常普通耗时 1500~4000 ms，Pipeline 仅 30~100 ms（快几十倍！）
```

```lua
-- 【Lua 脚本】原子“查库存 → 足够才扣减”（秒杀核心雏形！）
-- KEYS[1]: 库存 key   ARGV[1]: 扣减数量
local stock = tonumber(redis.call('GET', KEYS[1]))
if (not stock) then
    return -1            -- 商品不存在
end
local num = tonumber(ARGV[1])
if (stock < num) then
    return 0             -- 库存不足
end
redis.call('DECRBY', KEYS[1], num)
return 1                 -- 扣减成功！
```

```bash
# 直接在 redis-cli 里测试这段 Lua 脚本！
redis-cli -a "Redis@2026!" SET stock:item:1 10
redis-cli -a "Redis@2026!" EVAL "local s=tonumber(redis.call('GET',KEYS[1])); if (not s) then return -1 end; if (s<tonumber(ARGV[1])) then return 0 end; redis.call('DECRBY',KEYS[1],ARGV[1]); return 1" 1 stock:item:1 3
# 返回 (integer) 1，再查 GET stock:item:1 变成 "7"！
```

#### 3. 新手最常踩的坑（⚠️ 红线提醒）

> **⚠️ 两个红线**：① **Lua 脚本必须极短、极快！** 绝不能在 Lua 里写死循环或调外部网络，否则直接卡死整个单线程 Redis！（Redis Cluster 下，Lua 里操作的所有 `KEYS` 必须落在**同一个槽位**，第 46 课详讲 **Hash Tag**）；② 生产里通常用 `SCRIPT LOAD` + **`EVALSHA`** 传哈希值调用，避免每次都重复传长脚本文本。

#### 4. 验收练习与自测题

- **🎯 验收标准**：说出 `Pipeline`、`MULTI/EXEC`、`Lua` 三者各自最适合干嘛。

<details>
<summary>点击查看自测题答案与解析</summary>

- **`Pipeline`**：纯**批量提速**（省 RTT，不保证原子性，不能根据上一条结果写 `if`）；
- **`MULTI/EXEC`**：无条件依赖的简单打包（**无运行时回滚**）；
- **`Lua`**：需要**“先读再判断再改”的强原子复合逻辑**（如释放分布式锁、秒杀扣库存）。

</details>

---

### 第 38 课：高频业务实战三连（分布式锁 / 滑动窗口限流 / 共享登录态）

> **🎯 本课目标**：彻底掌握面试出场率 TOP 3 的 Redis 业务设计——能脱稿画图讲清**分布式锁的 5 步演进与看门狗**！
> **⏱ 预计耗时**：50 分钟 ｜ **📍 阶段**：阶段 5 ｜ **🔑 核心词**：分布式锁、防误删、看门狗 WatchDog、Redisson、滑动窗口限流、共享 Session

#### 1. 专题一：分布式锁完整 5 步演进（面试王炸题！）

场景：3 台服务器同时抢最后 1 张票，单机锁管不住其他机器，大家约定一起去 Redis 抢同一把锁 `lock:ticket:1`：

| 进化版本 | 做法 | 解决了啥 | 还留着什么致命隐患 |
| :--- | :--- | :--- | :--- |
| **V1** | `SETNX lock 1` → 执行完 `DEL lock` | 抢到锁的才能进 | 机器中途**断电/崩溃**没执行 `DEL`，锁永远死锁！ |
| **V2** | `SETNX` 后紧接着 `EXPIRE lock 30` | 想加自动过期 | 两条命令**不是原子**的！刚 `SETNX` 就断电还是死锁！ |
| **V3** | **`SET lock 1 NX EX 30`** | 原子加锁 + 过期 | **误删别人锁！** A 执行太慢超过 30 秒锁自动过期，B 抢到了锁；A 干完活直接 `DEL lock`，把 **B 的锁**给删了！ |
| **V4** | `SET lock 唯一UUID NX EX 30` + **Lua 脚本判断是自己才 `DEL`** | 原子加锁 + 原子安全解锁防误删 | **业务还没跑完锁就提前过期了！** |
| **V5（生产推荐！）** | 直接用成熟库（如 Java **`Redisson`**）：加 **看门狗（WatchDog）后台自动续期** | 业务没完每隔 10 秒自动把过期时间续回 30 秒；宕机后无人续期自动释放 | 极端主从切换丢锁（若需极致强一致需看 `Redlock` 争议或改用 etcd/ZK） |

```lua
-- V4 必背：安全释放分布式锁 Lua 脚本（判断 Value 等于自己的 UUID 才删！）
if redis.call("GET", KEYS[1]) == ARGV[1] then
    return redis.call("DEL", KEYS[1])
else
    return 0
end
```

#### 2. 专题二：用 ZSet 实现精确“滑动窗口限流”

需求：**同一用户 60 秒内最多调 10 次下单接口**（固定窗口在 00:59 和 01:00 交界处可能被连刷 20 次，滑动窗口彻底消除临界毛刺！）：

```lua
-- KEYS[1]: limit:user:1001   ARGV[1]: 当前毫秒时间戳   ARGV[2]: 窗口毫秒(60000)   ARGV[3]: 限制次数(10)   ARGV[4]: 唯一member
local now = tonumber(ARGV[1])
local window = tonumber(ARGV[2])
local limit = tonumber(ARGV[3])
-- 1. 踢出窗口外的老记录
redis.call('ZREMRANGEBYSCORE', KEYS[1], 0, now - window)
-- 2. 看当前窗口内已经有几次请求
local count = redis.call('ZCARD', KEYS[1])
if count >= limit then
    return 0   -- 超过限制，拒绝！返回 HTTP 429
end
-- 3. 放行：记录本次请求，并顺手刷新整 Key 过期时间防止冷数据永久占内存
redis.call('ZADD', KEYS[1], now, ARGV[4])
redis.call('PEXPIRE', KEYS[1], window)
return 1
```
*(💡 细节：`member` 用 `now .. "-" .. 随机唯一ID`，防止同一毫秒两个并发请求因 member 相同被 ZSet 去重算成 1 次！)*

#### 3. 专题三：多机共享登录态（Redis Token 最佳实践）

1. 用户登录成功 → 后端生成随机无意义长串 `token = uuid()`；
2. 把用户信息（`userId`、`role`、`nickname`）存进 Redis **Hash**：`login:token:{token}`，设过期时间 `30 分钟`；
3. 前端把 `token` 放在请求头 `Authorization: Bearer {token}` 带来；
4. 拦截器每次校验：查 Redis 拿到用户信息 → **顺手把过期时间重新续回 30 分钟**（像你一直刷 App 就不会突然掉线，30 分钟不操作自动过期！）；
5. **想强制踢某个账号下线 / 修改密码让全设备退出**：直接 `DEL` 对应的 Redis Key，秒生效！

#### 4. 验收练习与自测题

- **🎯 验收标准**：脱稿说出分布式锁从 V1 演进到 V5 分别修了哪 4 个 Bug。

<details>
<summary>点击查看自测题答案与解析</summary>

1. V1→V2：加过期时间防宕机死锁；
2. V2→V3：用 `SET key val NX EX` 保证加锁和设过期**原子**；
3. V3→V4：存入唯一 `UUID` + **Lua 脚本**先比对再删除，保证**不误删别人的锁**；
4. V4→V5：**看门狗自动续期**，避免业务耗时超过 TTL 导致锁提前失效。

</details>
