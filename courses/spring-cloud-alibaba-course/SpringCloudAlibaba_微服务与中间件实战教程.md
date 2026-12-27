# Spring Cloud Alibaba 微服务与中间件实战教程

> **官方下载、环境安装与权威文档直链**（适配基线：`Spring Cloud Alibaba` · 核验 `2026-12`）：[Spring Cloud Alibaba 官网](https://sca.aliyun.com/) · [Eclipse Temurin JDK](https://adoptium.net/) · [IntelliJ IDEA 官网](https://www.jetbrains.com/idea/download/) · [Docker Desktop 官网](https://www.docker.com/products/docker-desktop)  
> *安全提示：一律从上方 `https://` 官网或官方 GitHub Releases 下载，拒绝第三方高速下载站与破解包；安装路径避免中文与空格，版本参数以官方最新文档为准。*

本课专门补齐 ZeroToJobHub 对标国内 Java 就业班（黑马 / 尚硅谷体系）最核心的后半段硬实力：**Spring Cloud Alibaba 微服务全家桶 + 消息队列真收发 + Elasticsearch 搜索引擎 + XXL-JOB 分布式调度 + SkyWalking 链路追踪！**

> **与项目内已有课程的衔接**：
> - Java 核心与 MyBatis → **[Java 与 MyBatis（100 课）](../java-mybatis-handbook/Java_MyBatis_零基础到求职全套教程.html)**
> - Servlet / Tomcat 原生桥 → **[JavaWeb 原生底座（22 课）](../java-web-servlet-course/JavaWeb_Servlet与Tomcat原生全套教程.html)**
> - 单体企业后端 → **[Spring Boot（49 课）](../springboot-zero-to-job/SpringBoot从零到求职完整教程.html)**
> - 底层原理与容量估算 → **[网络 / OS / MQ / 系统设计（24 课）](../network-os-sysdesign-course/计算机网络_OS_消息队列与系统设计深入教程.html)**

## 阶段一：微服务拆分与注册/配置/调用/网关（第 1–8 课）

### 第 1 课：单体 vs 微服务（别一上来就盲拆 20 个服务！）`【零基础必修】`
**大白话类比**：单体应用＝一家全能大饭店（所有菜在一个厨房炒，沟通快、好部署）；微服务＝美食城里拆开的 10 个独立档口（川菜/饮品/收银各自独立扩容，但**多了一堆送餐协调、对账、掉线容错成本**！）。
**诚实原则**：日活几千的小项目用单体 Spring Boot 绰绰有余！真到了“多团队并行发版、局部模块流量爆高需要单独扩容、故障不能连坐”时才上微服务。

**5 分钟练习**：说出微服务相比单体多出来的 2 个痛点（分布式事务、链路排障复杂度/网络延迟）。
<details>
<summary>自测：一个 3 人初创团队做后台管理系统，第一天就上 12 个微服务 + K8s 是聪明架构还是过度设计？</summary>
典型的过度设计！会耗光精力在配置、联调和运维上，推荐先写“模块化单体（Modular Monolith）”，未来真有瓶颈再按边界拆。
</details>

### 第 2 课：版本对齐灾难预防（Spring Boot ↔ Cloud ↔ Alibaba）`【核心必学】`
国内 Java 微服务第一道劝退坑就是**版本乱配报错启动不起来**！**铁律**：永远去 Spring Cloud Alibaba 官方 Wiki 的版本对照表核对三件套矩阵（`Spring Boot` ↔ `Spring Cloud` ↔ `Spring Cloud Alibaba`），并用父 `pom.xml` 的 `<dependencyManagement>` 锁死 BOM 版本，绝不随便给某个子模块升单独版本！

**5 分钟练习**：牢记启动报 `NoSuchMethodError` 或 `ClassNotFoundException` 时第一反应查 `mvn dependency:tree` 版本矩阵！
<details>
<summary>自测：为什么在 Spring Cloud 项目里升级单个 `spring-boot-starter` 小版本可能直接搞炸网关或 Nacos？</summary>
各组件通过自动装配依赖特定 Spring/Spring Boot 内部 API，版本不配套会在启动期或运行期报类缺失/签名冲突。
</details>

### 第 3 课：Nacos 服务注册与发现（告别写死 IP 端口！）`【核心必学】`
以前订单服务调商品服务写死 `http://127.0.0.1:8081/item`——商品扩容 3 台或换 IP 直接瘫痪！**Nacos** 像“动态通讯录黄页”：启动时主动打卡报上名号与健康心跳，调用方只需按服务名 `http://item-service` 拉列表并经 **LoadBalancer** 轮询/负载均衡！

> ⚠️ **安全红线**：生产 Nacos 控制台**严禁开公网且必须开启鉴权**（改掉默认弱口令 `nacos/nacos`！历史上大量企业因 Nacos 裸奔公网被入侵！）。

**5 分钟练习**：画出“Provider 启动注册 → 心跳续约 → Consumer 拉取本地缓存列表 → 负载均衡调用”的 4 步图。
<details>
<summary>自测：如果 Nacos 注册中心突然短暂宕机 2 分钟，已经启动在跑的微服务还能互相调用吗？</summary>
通常还能！Consumer 本地会缓存一份最近拉取的服务实例列表，短时断连靠缓存兜底（但期间新实例上下线无法感知）。
</details>

### 第 4 课：Nacos 配置中心与动态热刷新`【核心必学】`
把 20 个微服务的活动开关、限流阈值、公共数据源集中放进 Nacos（按 `Namespace` 隔开 dev/test/prod、`Group` 分业务、`DataId` 分文件），配合 `@RefreshScope` 改个开关**免重启秒生效**！
*(记住：**真密码与 API Key 仍需加密或通过 K8s Secret/环境变量注入，不裸奔明文配置表！**)*

**5 分钟练习**：设计一个“dev / test / prod”三环境清晰的 Nacos Namespace 划分方案。
<details>
<summary>自测：多环境共用一套 Nacos 时，最稳妥隔离开发与生产配置的层级字段是什么？</summary>
<code>Namespace（命名空间）</code>（每个环境独立 ID，避免手滑把测试配置发到生产）。
</details>

### 第 5 课：OpenFeign 声明式远程调用与超时重试`【核心必学】`
不用手写丑陋的 `RestTemplate` 拼 URL！写一个带 `@FeignClient("item-service")` 的接口，调用远端就像调用本地 Service 一样丝滑！
**生产 3 项必配**：① 连接超时与读取超时（**绝不无限等！**）；② **写操作接口慎开自动重试**（防非幂等扣两次钱！）；③ 开启底层连接池（Apache HttpClient / OkHttp）代替默认 JDK 裸连接！

**5 分钟练习**：解释为什么 `POST /order/deduct` 扣款接口如果开了 Feign 盲重试会出资损灾难。
<details>
<summary>自测：OpenFeign 默认使用哪种 HTTP 底层客户端、高并发下为什么推荐换成连接池实现？</summary>
默认无池化 `HttpURLConnection`，每次新建连接开销高；换连接池可复用 TCP 长连接大幅降延迟。
</details>

### 第 6 课：Spring Cloud Gateway 统一网关（路由 / 鉴权 / 跨域）`【核心必学】`
Gateway 是整个微服务的**唯一大门保安**（基于 WebFlux 异步非阻塞 Netty，**千万别在里面塞阻塞 JDBC 查库！**）：
- **路由谓词（Predicates）**：按路径 `/api/order/**` → `lb://order-service` 动态转发；
- **全局过滤器（GlobalFilter）**：统一 **JWT 验签**、把解析出的 `userId` 放进受信任内部请求头往下传、统一日志与耗时统计、统一 CORS 跨域配置！

> ⚠️ **致命安全坑**：下游内部服务必须**屏蔽公网直访**，防止攻击者绕过 Gateway 伪造请求头 `X-User-Id: 1` 冒充管理员！

**5 分钟练习**：写出一条 `Path=/api/orders/**` 配 `StripPrefix=1` 的 Gateway 转发前后路径结果。
<details>
<summary>自测：为什么绝不能在 Spring Cloud Gateway 里直接写阻塞式的 `Thread.sleep` 或慢 MyBatis 同步查库？</summary>
Gateway 底层是响应式 Netty 少线程事件循环模型，阻塞操作会瞬间卡死整个网关吞吐量！
</details>

### 第 7 课：微服务统一认证与内部透传（JWT + ThreadLocal）`【核心必学】`
Gateway 验签成功后透传用户信息 → 各微服务通过 MVC `Interceptor` 写入 `ThreadLocal` 上下文 → **务必在 `afterCompletion` 中调用 `ThreadLocal.remove()`！**（否则线程池复用导致**A 用户拿到 B 用户的身份串号！**）。

**5 分钟练习**：解释为什么 Tomcat 线程池环境下 `ThreadLocal` 用完不 `remove()` 会同时造成“内存泄漏 + 串号”。
<details>
<summary>自测：OpenFeign 跨微服务调用下游时，原请求里的 `Authorization` 或用户上下文会自动带过去吗？</summary>
不会自动带！需要编写 Feign `RequestInterceptor` 手动透传必要上下文头。
</details>
### 第 8 课：Docker Compose 一键拉起微服务依赖底座`【核心必学】`
开发机不用手动装 5 个笨重安装包！用一份 `compose.yaml` 一键起 `MySQL + Redis + Nacos + RabbitMQ + Elasticsearch`（给每个容器设 `mem_limit` 内存上限防吃爆笔记本内存！详见 **[Docker 课](../docker-devops-course/零基础到云原生运维与Docker全能实战教程.html)**）。

**5 分钟练习**：列出本地笔记本跑 5 个 Java 微服务中间件时最该注意的硬件资源项（`mem_limit` 与容器启动健康检查顺序）。
<details>
<summary>自测：在 `docker-compose.yml` 里只写 `depends_on: [mysql]` 就能保证 MySQL 已经能连上执行 SQL 了吗？</summary>
不能！默认只保证容器进程启动了；须配 `healthcheck` + `condition: service_healthy` 或业务侧重试。
</details>
## 阶段二：稳定性、分布式事务与消息队列实战（第 9–15 课）

### 第 9 课：Sentinel 限流、熔断与热点参数保护`【核心必学】`
保护下游不被突发流量冲垮的“智能电闸”：
- **QPS 限流**（直接快速失败 / Warm Up 预热 / 排队等待）；
- **熔断降级**（慢调用比例 / 异常比例超阈值 → 跳闸返回友好兜底，半开探测恢复）；
- **热点参数限流**（专门拦住抢购同一个爆款 `skuId` 的疯狂流量！）；
- **流控规则持久化**：默认规则放内存重启就丢，生产需同步至 Nacos 持久化！

**5 分钟练习**：为“商品详情查接口”设计一个 Sentinel 熔断后的友好兜底返回值。
<details>
<summary>自测：Sentinel 默认控制台配的限流规则在微服务重启后还在吗？</summary>
不在！默认仅存内存，生产必须配置数据源（如 Nacos）实现双向持久化。
</details>
### 第 10 课：Seata 分布式事务（AT vs TCC vs 最终一致性）`【进阶精通】`
单机 `@Transactional` 管不住跨“订单库 + 库存库 + 账户库”的三个独立微服务！
- **Seata AT 模式**：无侵入，靠 `undo_log` 自动反向回滚补偿（**中小并发强一致好上手，但有全局锁吞吐损耗**）；
- **TCC 模式**：手写 Try（预留）/ Confirm（确认）/ Cancel（释放），性能高但代码繁琐；
- **最大努力 / 最终一致性（大厂高并发首选！）**：**本地消息表 / RocketMQ 事务消息 + 消费端幂等！**

> ⚠️ **选型提醒**：高并发秒杀核心链路尽量别套全局分布式强锁（AT 锁会打崩 TPS），改用“预扣 + 异步消息最终一致”！

**5 分钟练习**：对比 AT 模式（易上手锁偏重）与“本地事务 + MQ 最终一致性”（高并发稳健）各自适合的场景。
<details>
<summary>自测：使用 Seata AT 模式时，每个参与事务的业务数据库里通常必须提前建好什么表？</summary>
`undo_log` 回滚日志表。
</details>
### 第 11 课：RabbitMQ 真实战：交换机、RoutingKey 与死信队列`【核心必学】`
掌握 4 种 Exchange：`Direct`（精准路由）、`Topic`（通配符 `#`/`*`）、`Fanout`（广播扇出，下单同时通知积分/短信/统计）、`Headers`。
**经典延迟任务神器**：`TTL（消息过期时间） + DLX（死信交换机）`——或直接用官方延迟插件，实现 **“订单 15 分钟未支付自动取消并回滚库存！”**

**5 分钟练习**：画出“创建订单 → 发 15 分钟延迟消息 → 到期进死信队列 → 消费者查库仍未支付则关单还库存”的闭环图。
<details>
<summary>自测：RabbitMQ 消费者处理业务抛异常且未捕获时，如果不设最大重试次数与死信队列会发生什么？</summary>
消息不断无限重回队列重复报错消费，瞬间打满 CPU 和日志磁盘（“毒丸消息”事故）！
</details>
### 第 12 课：RocketMQ / Kafka 工程核心配置差异`【核心必学】`
- **RabbitMQ**：灵活路由 + 延迟任务顺手，吞吐万级；
- **RocketMQ**：国内电商金融重镇（原生延迟档位 + 半事务消息 Half Message 保障“扣库存与发消息”原子一致）；
- **Kafka**：日志/点击流/CDC 变更数据采集百万级吞吐王！
**共同底线**：**手动 ACK/Commit + 唯一业务 ID 幂等防重 + 死信兜底告警**！

**5 分钟练习**：解释什么是 RocketMQ 的“半事务消息（Half Message）”二次确认流程。
<details>
<summary>自测：在 Kafka 里，一个 Topic 只有 3 个分区却起了 6 个同组消费者实例，会怎样？</summary>
最多只有 3 个消费者能分到分区干活，另外 3 个会闲置（分区数决定同组并发消费上限！）。
</details>
### 第 13 课：Elasticsearch 搜索引擎核心原理（倒排索引！）`【核心必学】`
为什么 MySQL `LIKE '%白色运动鞋%'` 在千万级商品表上慢到爆炸？因为 B+ 树索引对前导 `%` 失效，只能全表扫！
**ES（Elasticsearch）大白话类比**：书后面的**索引词汇表**（倒排索引）——“白色 → [商品 3, 18, 92]”、“运动鞋 → [商品 3, 45, 92]”，配合 **IK 中文分词器** 秒出交集高亮与按相关度打分！

**5 分钟练习**：记住铁律：**MySQL 存交易真相（强事务），ES 只做搜索加速副库（可重建！绝不拿 ES 当唯一主库！）**。
<details>
<summary>自测：MySQL 和 Elasticsearch 同时存商品数据时，哪个做业务交易的“唯一事实来源”？</summary>
MySQL！ES 仅用于检索/聚合视图，通过 Canal 或 MQ 异步同步并允许定期全量重建。
</details>
### 第 14 课：ES 实战：Mapping、DSL 查询与 MySQL 增量同步`【进阶精通】`
记住 `keyword`（**不分词**，精准筛选状态/品牌/分类）vs `text`（**分词**，搜标题正文）；掌握 `bool`（`must` / `filter` **不参与打分可缓存提速！** / `should`）组合查询；
**同步 MySQL → ES 主流三法**：① 双写（易不一致，慎用）；② 业务改库发 **MQ 异步更新**；③ **Canal 监听 MySQL Binlog**（彻底解耦业务代码，大厂最爱！）。

**5 分钟练习**：区分“商品分类 ID”和“商品详细介绍正文”在 ES Mapping 里分别该用 `keyword` 还是 `text`。
<details>
<summary>自测：ES 查询里把“价格区间 >= 100”放进 `filter` 而不是 `must` 有什么性能好处？</summary>
<code>filter</code> 不计算相关性分数 `_score`，且结果可被 ES 底层 BitSet 缓存，查询更快。
</details>
### 第 15 课：Canal 与多级缓存同步策略（防雪崩/双删陷阱）`【进阶精通】`
配合 Redis（热数据）+ Caffeine（本地进程内极速缓存）+ MySQL + ES 组成多级读写架构；当发现冷门老商品改价后页面还显示旧价时，排查思路：**Binlog/MQ 是否积压 → ES refresh_interval → 本地缓存/Redis TTL 是否未清**。

**5 分钟练习**：画出“读请求：Caffeine 本地 → Redis 分布式 → MySQL 落库”的三级读取漏斗。
<details>
<summary>自测：为什么多实例部署时给商品价格加了进程内 `Caffeine` 本地缓存，改价后容易出现“刷一下新价、再刷一下又变旧价”？</summary>
只有收到改价消息或到期失效的那台实例更新了本地缓存，其他实例还留着旧值（需配 MQ 广播失效或极短 TTL）。
</details>
## 阶段三：调度、可观测性与大型项目拆解（第 16–22 课）

### 第 16 课：XXL-JOB 分布式定时任务（告别单机 `@Scheduled` 重复跑！）`【核心必学】`
单体用 `@Scheduled` 没问题；微服务一扩容 4 台机器，凌晨 2 点的对账脚本会被**同时执行 4 遍（发 4 份券！）**！
**XXL-JOB**（调度中心 + 执行器集群）完美解决：**路由策略（轮询/故障转移/分片广播！）+ 失败告警 + 日志溯源 + 手动补跑重算**！

**5 分钟练习**：用“分片广播”思路设计一个把 100 万待处理账单平均切给 4 台机器同时跑的方案（`id % shardTotal == shardIndex`）。
<details>
<summary>自测：Spring Boot 集群扩容成 5 台实例后，直接用原生 `@Scheduled` 会引发什么严重事故？</summary>
5 台实例会各自触发同一份定时任务，导致重复发短信、重复扣款或数据脏写。
</details>
### 第 17 课：分布式链路追踪（SkyWalking / OpenTelemetry）`【核心必学】`
一次下单请求穿越 `Gateway → 订单 → 商品 → 库存 → MQ → 积分` 耗时 3.5 秒，到底是谁慢了？
给每个入口请求发一个全局唯一 **`traceId`** 沿所有日志和 HTTP/MQ 头透传！打开 **SkyWalking / Jaeger / Tempo** 一眼看到甘特瀑布图：哪条 SQL 或哪台 Redis 卡了 3.2 秒无处遁形！

**5 分钟练习**：说出日志（Logs）、指标（Metrics · Prometheus/Grafana）、链路（Traces · SkyWalking/OTel）三支柱各自回答什么问题。
<details>
<summary>自测：线上报了一个跨 6 个微服务的偶发报错，排查第一步最想在日志里搜哪个字段？</summary>
全局唯一的 <code>traceId</code>（一键串起这次请求在所有服务的完整日志）。
</details>
### 第 18 课：Prometheus + Grafana 监控报警与压测入门`【进阶精通】`
盯核心 **黄金四信号（Golden Signals）**：**延迟（P95/P99，别只看平均耗时！）、流量（QPS）、错误率（5xx 比例）、饱和度（CPU/内存/连接池/GC）**！

**5 分钟练习**：解释为什么“平均响应 50ms”可能掩盖了“1% 的大客户每次都在等 8 秒超时”（**长尾 P99 延迟！**）。
<details>
<summary>自测：看接口性能报告时，为什么 `P99` 往往比 `平均值（Avg）` 更能反映真实糟糕体验？</summary>
平均值容易被大量 5ms 简单请求拉低，掩盖掉关键链路偶尔卡几秒的毛刺问题。
</details>
### 第 19 课：拆解尚硅谷/黑马级大型商城/外卖项目共性架构`【核心必学】`
把《苍穹外卖》《黑马点评》《谷粒商城》《尚医通》拆开看，核心都是这 **6 块通用积木**：
1. 后台 RBAC 权限管理（用户/角色/菜单/操作日志）；
2. 商品/内容 SPU/SKU 模型 + **ES 搜索**；
3. 购物车（未登录本地/Redis → 登录后合并）+ 优惠券规则引擎；
4. 订单状态机 + **延迟关单（MQ）** + 支付回调**验签与幂等**；
5. 高并发秒杀/抢券（**Redis Lua + 限流 + 异步落单**）；
6. 报表统计 + 对象存储 OSS/MinIO + 定时对账（XXL-JOB）。

**5 分钟练习**：选 1 个你最想写进简历的项目场景，把上述 6 块积木画出属于你自己的精简 MVP 3 块。
<details>
<summary>自测：电商系统里“商品 SPU”和“SKU”有什么区别（拿 iPhone 举例）？</summary>
SPU 是标准产品单元（如“iPhone 16 Pro”）；SKU 是库存最小售卖单元（如“黑色 256GB 国行”，管真实价格与库存！）。
</details>
### 第 20 课：支付回调验签、对账与防资损铁律`【核心必学】`
接微信/支付宝等真实支付时牢记 4 条：**① 绝不信前端说“我付好了”**；**② 后端收到回调必验官方签名与金额一致性**；**③ 回调可能重复发 N 次，必须幂等处理**；**④ 每天凌晨跑定时对账脚本核对本地订单状态与支付平台账单！**

**5 分钟练习**：找出“前端支付成功跳回页面后顺便调后端 `/api/markPaid?orderId=123`”的致命漏洞（任何人都能直接调接口白嫖订单！）。
<details>
<summary>自测：为什么订单支付状态必须以“服务端验签后的支付平台异步回调 / 主动查单结果”为准？</summary>
前端请求可被抓包伪造，且用户可能付完款立刻关掉手机没触发前端跳转。
</details>
### 第 21 课：微服务的 CI/CD 与灰度发布思路`【进阶精通】`
代码合入 `main` → Maven 单测 + 镜像构建推私库 → 先发 **10% 灰度实例（Canary）** 盯监控错误率和 P99 10 分钟 → 稳了再全量滚动替换，异常 10 秒切回旧镜像版本！

**5 分钟练习**：列出发版同时改“数据库删字段 + 改代码”时为什么必须分两步（先兼容旧代码加新字段上线，稳定后再删旧字段！）。
<details>
<summary>自测：微服务做无停机滚动发版时，为什么老代码和新代码会短暂并存运行？</summary>
为保证流量不中断，实例是一批批替换的；因此接口契约和数据库变更必须讲究“向后兼容”。
</details>
### 第 22 课：AI Agent 辅助写微服务时的 5 大防坑检查`【核心必学】`
1. 检查父子 `pom.xml` 有没有被 AI 塞进冲突版本号；
2. 检查 Feign / MQ / 数据库有没有配**超时、幂等、手动 ACK 与事务回滚**；
3. 检查 Gateway 与内部服务有没有**屏蔽直访防伪造头**；
4. 检查 `ThreadLocal` 有没有在 `finally`/`afterCompletion` 里 `remove()`；
5. 检查 Nacos / 支付 / ES 密钥有没有误写死进仓库。

**5 分钟练习**：用本课第 22 课当你的 `AGENTS.md` 补充条款，派给 AI 写微服务模块时贴进去！
<details>
<summary>自测：AI 写好一个 RabbitMQ 消费者后，你扫代码第一眼最该核查哪两件事？</summary>
是否做了基于业务唯一键的<strong>幂等防重</strong>，以及失败重试上限与死信队列处理（防无限重投毒丸消息）。
</details>
## 阶段四：微服务求职深挖（第 23–24 课）

### 第 23 课：Spring Cloud Alibaba 高频面试 10 问速通`【求职考证】`
重点吃透：Nacos AP/CP 模式与心跳原理、OpenFeign 负载均衡与超时、Gateway 工作原理与异步防阻塞、Sentinel 滑动窗口与熔断三态、Seata AT/TCC/最终一致选型、RabbitMQ 消息不丢不重保序、ES 倒排索引与同步、XXL-JOB 分片、SkyWalking traceId 透传、支付幂等对账！

**5 分钟练习**：不看稿用 30 秒讲清“Nacos 挂了怎么办 / MQ 重复消费怎么办 / 分布式事务怎么选”。
<details>
<summary>自测：面试官问“你项目为什么没用 Seata 而用了 MQ 最终一致性？”怎么答显得老道？</summary>
从业务强弱一致性与吞吐权衡作答：“核心扣款同库保强一致，下游积分/通知/统计允许几百毫秒最终一致，避免全局锁拖垮并发性能。”
</details>
### 第 24 课：毕业实战路线：怎么把项目做出“黑马/尚硅谷级”说服力？`【求职考证】`
不用一次手敲 30 个微服务！选 **3 个核心服务（网关 + 订单 + 商品/任务）+ MySQL + Redis + RabbitMQ + ES（可选）**，配 `docker-compose.yml` 一键起、跑通 k6/JMeter 压测前后对比、录 2 分钟演示 GIF 并写出完整的 **`AGENTS.md` + 自动化测试 + 3 层追问笔记**！（可先参考本仓库新建的 **[TaskHub 全栈毕业项目](../../projects/taskhub-fullstack/README.md)** 体验完整闭环！）

**5 分钟练习**：写下你的 3 服务精简架构图和 1 个核心压测/优化目标。
<details>
<summary>自测：面试官更看重“堆了 15 个复制粘贴但没压测也没搞懂的微服务”还是“3 个边界清晰、有幂等/限流/监控和真实压测数据的服务”？</summary>
后者！能扛住连续 3 层追问的精简闭环完胜花哨堆砌的壳子。
</details>
## 附录

### 附录 A：Spring Cloud Alibaba 全家桶职责速查
| 组件 | 职责 | 替代的老旧组件 |
| :--- | :--- | :--- |
| **Nacos** | 注册中心 + 配置中心 | Eureka + Config |
| **OpenFeign** | 声明式 HTTP 远程调用 | RestTemplate / Ribbon |
| **Gateway** | 统一路由、鉴权、跨域网关 | Zuul 1.x |
| **Sentinel** | 限流、熔断、热点保护 | Hystrix（已停更） |
| **Seata** | 分布式事务（AT / TCC / Saga） | 手写复杂补偿 |
| **XXL-JOB** | 分布式定时任务调度 | 单机 `@Scheduled` |
| **SkyWalking** | 分布式链路追踪 | Zipkin / 人工翻日志 |

### 附录 B：微服务高频故障排查清单
| 症状 | 优先检查 |
| :--- | :--- |
| 服务调用报 `503 Service Unavailable` | Nacos 实例是否注册且健康、服务名大小写是否匹配 |
| 改了配置没生效 | 是否加了 `@RefreshScope`、Namespace 是否选错 |
| 消息疯狂重复执行 | 是否未手动 ACK、未加异常重试上限、消费端缺少幂等键 |
| 接口偶发串号 | `ThreadLocal` 是否忘了 `remove()`、Nginx/Gateway 头是否被绕过 |

### 附录 C：Spring Cloud Gateway 路由 + 限流 + Nacos 隔离配置模板

```yaml
spring:
  application:
    name: api-gateway
  cloud:
    nacos:
      discovery:
        server-addr: ${NACOS_ADDR:127.0.0.1:8848}
        namespace: ${NACOS_NS:dev-namespace-id} # 环境强制隔离！
        group: SHOP_GROUP
    gateway:
      httpclient:
        connect-timeout: 1500
        response-timeout: 5s # 严禁无超时无限挂死
      routes:
        - id: order-service
          uri: lb://order-service
          predicates:
            - Path=/api/orders/**
          filters:
            - StripPrefix=1
            - name: CircuitBreaker
              args:
                name: orderCB
                fallbackUri: forward:/fallback/orders
```

### 附录 D：可运行阶梯实验与验收指南（含失败路径）

#### D1 诚实证据边界声明

- 本附录的 Python 标准库脚本（令牌桶/滑动窗口、熔断三态、SQLite Outbox）**本机 Python 3 可实跑**，验证的是**核心算法与一致性直觉**。
- **本机无 JVM、无 Nacos / Sentinel / Seata 集群、也没有启动 Spring Cloud 服务**：所有 Spring Cloud 版本矩阵、配置项与组件行为只是按官方文档的说明，**未在本机运行**；以 Spring Cloud Alibaba / Nacos / Sentinel 官方最新文档为准。画个 Seata AT 图不等于原子事务跑通。
- 本课 `prereq_level=进阶`。

#### D2 阶梯实验（4 个递进：限流 → 熔断 → Outbox → 线上排查）

**实验 1+2：令牌桶 & 滑动窗口限流（放行 vs 超限 429）**

```python
# rate_cb_outbox_lab.py（节选）— 只用标准库
class TokenBucket:
    def __init__(self, capacity, refill_per_sec):
        self.cap=capacity; self.rate=refill_per_sec; self.tokens=capacity; self.last=0.0
    def allow(self, now):                    # 用虚拟时间，方便复现
        self.tokens=min(self.cap, self.tokens + (now-self.last)*self.rate); self.last=now
        if self.tokens>=1: self.tokens-=1; return True   # 有令牌 → 放行
        return False                                    # 没令牌 → 429 Too Many Requests
b=TokenBucket(5,1.0)                          # 桶容量5、每秒补1个
print("令牌桶 t=0 连发7次:", [b.allow(0) for _ in range(7)])  # 前5 True，后2 False(429)
print("令牌桶 t=1 再试:", b.allow(1))           # 补1个 → True

class SlidingWindow:
    def __init__(self, limit, window=1.0): self.limit=limit; self.window=window; self.hits=[]
    def allow(self, now):
        self.hits=[t for t in self.hits if now-t < self.window]  # 滑掉窗口外
        if len(self.hits)<self.limit: self.hits.append(now); return True
        return False
sw=SlidingWindow(3)
print("滑动窗口(1秒3次) t=0:", [sw.allow(0) for _ in range(4)])  # T T T F→429
print("滑动窗口 t=1:", sw.allow(1.0))                         # 旧记录过期→True
```

**预期输出**：`[True, True, True, True, True, False, False]`；`t=1 再试 True`；`[True, True, True, False]`；`滑动窗口 t=1: True`。
**失败路径**：不设限流 → 突发打爆下游 503；窗口按固定整分钟切（漏掉跨分钟双倍流量）→用滑动窗口；只限流不熔断 → 下游已死还反复打（见下）。**配置落点**：Sentinel 规则（流控 QPS/线程数）**要持久化到 Nacos 数据源**，不要只在控制台点、重启就丢（**Sentinel 规则持久化**）。

**实验 3：熔断器三态状态机 `CLOSED → OPEN → HALF_OPEN → CLOSED`**

```python
class CB:
    def __init__(self, fail=3, cooldown=2.0): self.state='CLOSED'; self.fail=fail; self.cool=cooldown; self.nfail=0; self.opened=-1
    def call(self, now, ok):
        if self.state=='OPEN':
            if now-self.opened >= self.cool: self.state='HALF_OPEN'   # 冷却到 → 半开探一次
            else: print('  [OPEN] fast-fail 429/503(不调用下游)'); return 'FAIL'
        if self.state=='HALF_OPEN':
            if ok: self.state='CLOSED'; self.nfail=0; print('  探测成功 -> CLOSED'); return 'OK'
            else: self.state='OPEN'; self.opened=now; print('  探测失败 -> OPEN'); return 'FAIL'
        if ok: self.nfail=0; return 'OK'
        self.nfail+=1
        if self.nfail>=self.fail: self.state='OPEN'; self.opened=now; print('  连续失败%d -> OPEN'%self.nfail)
        return 'FAIL'
cb=CB(fail=3,cooldown=2.0)
print("CLOSED 3连败:", [cb.call(0,False) for _ in range(3)], cb.state)        # ['FAIL','FAIL','FAIL'] OPEN
print("OPEN 冷却中:", cb.call(0.5,True), cb.state)                           # FAIL OPEN
print("冷却后 HALF_OPEN 成功:", cb.call(2.5,True), cb.state)                  # OK CLOSED
print("恢复后再调:", cb.call(3.0,True), cb.state)                             # OK CLOSED
```

**预期输出**：`连续失败3 -> OPEN`；`CLOSED 3连败: ['FAIL', 'FAIL', 'FAIL'] OPEN`；`OPEN 冷却中: FAIL OPEN`；`冷却后 HALF_OPEN 成功: OK CLOSED`（过程中打印 探测成功 -> CLOSED）。
**失败路径**：阈值太低→刚抖就熔断；冷却期还调下游→打垮；HALF_OPEN 探测失败→必须回 OPEN（别直接放行）；没有熔断→雪崩。状态机要线程安全/原子更新。

**实验 4：SQLite 本地事务 + Outbox 消息表 + 幂等消费（替代“画个 Seata 图就完事”）**

```python
import sqlite3
c=sqlite3.connect(':memory:')
c.executescript('''CREATE TABLE orders(id INTEGER PRIMARY KEY,status TEXT);
CREATE TABLE outbox(event_id TEXT PRIMARY KEY,type TEXT,payload TEXT,state TEXT DEFAULT 'PENDING');
CREATE TABLE consumed(event_id TEXT PRIMARY KEY);''')
def pay(order_id):
    with c:                                  # 同一本地事务：改订单 + 写 outbox，要么都成
        c.execute("UPDATE orders SET status='PAID' WHERE id=?",(order_id,))
        c.execute("INSERT INTO outbox(event_id,type,payload) VALUES(?,?,?)",(f"evt-{order_id}","ORDER_PAID",str(order_id)))
c.execute("INSERT INTO orders VALUES(1,'PENDING')"); pay(1)
print("事务内订单+outbox:", c.execute('select status from orders where id=1').fetchone()[0], c.execute("select count(*) from outbox where state='PENDING'").fetchone()[0])
def consume():
    for (eid,) in c.execute("select event_id from outbox where state='PENDING'").fetchall():
        r=c.execute('INSERT OR IGNORE INTO consumed(event_id) VALUES(?)',(eid,))
        print('  消费成功' if r.rowcount==1 else '  幂等跳过', eid)   # 第2次被 PK 拦 → 不重复给钱
        c.execute("UPDATE outbox SET state='DONE' WHERE event_id=?",(eid,))
consume(); consume()
print('consumed count:', c.execute('select count(*) from consumed').fetchone()[0])
```

**预期输出**：`事务内订单+outbox: PAID 1`；`消费成功 evt-1`；第二次 `consume()` 无 PENDING → `consumed count: 1`（不重复）。
**失败路径**：只改订单、另起连接写 MQ（无同一事务）→ 中间崩订单已 PAID 消息丢 → 永远对不上（用 Outbox）；消费端 `INSERT` 无唯一键→重复消费发两次券→**幂等消费** `consumed(event_id PK)` `INSERT OR IGNORE`；outbox 必须和业务同一本地事务提交。

**实验 4b：线上微服务排查清单（Nacos / Sentinel / Gateway / TraceId）**

| 症状 | 排查步骤 |
|---|---|
| 服务找不到实例 | Nacos 命名空间/Group/集群是否一致；看「服务列表→实例数」；健康检查是否 **临时实例→失联心跳** |
| 规则改了没生效/重启丢 | Sentinel 规则是否**持久化**到 Nacos 数据源（datasource 配置） |
| 网关 404/500 | Gateway 路由 predicate/path 是否匹配；StripPrefix；**鉴权透传** header（token）有没有丢；白名单 |
| 一个请求一条链查不动 | header 带 **TraceId**（W3C traceparent）、日志 MDC、Sleuth/Micrometer tracing + Zipkin/SkyWalking 全链路串联 |
| 反复重启/级联雪崩 | Nacos 健康、Sentinel 熔断/降级规则、线程池/超时/重试全链路；看 metrics |
| 配置读不到 | Nacos namespace/group/dataId 三元组 + 环境 profile 别搞错 |

#### D3 常见翻车排查表

| 症状 | 根因 | 排查命令/方法 | 正确修复 |
|---|---|---|---|
| 突发流量把服务打挂 | 无限流 | 看 QPS、线程数；看 Sentinel 规则 | 令牌桶/滑动窗口，超限 429 |
| 下游挂了还把上游拖死 | 无熔断 | 连续失败→看熔断状态 | CLOSED→OPEN→HALF_OPEN，冷却+探测 |
| 订单改了消息丢 | 非同一事务 | 比订单状态 vs 消息表 | 本地事务写 Outbox 再异步发 |
| 同一消息消费两次 | 无幂等 | 查 consumed 表/日志 | event_id 唯一键 INSERT OR IGNORE |
| 改规则重启丢失 | Sentinel 未持久化 | 看 datasource 配置 | 规则持久化 Nacos |
| 链路查不到 TraceId | 没透传/没接入 | 看 header 与 MDC | 网关把 TraceId 透传全链路 |

#### D4 验收自测题（4 题，先答再看）

<details>
<summary>1. 令牌桶 vs 滑动窗口怎么选？被限流返回什么码？</summary>
令牌桶允许突发（桶内 token 一次性放）、平滑补令牌；滑动窗口严格按近 N 秒计数。超限返回 **429 Too Many Requests**（可带 Retry-After）。脚本结果：容量5连发7→前5 True后2 False；滑动1秒3次第4 False。
</details>

<details>
<summary>2. 熔断器三态流转？冷却期为什么 FAST_FAIL？</summary>
CLOSED 连续失败达阈值→OPEN（直接 fast-fail，不打下游）；到冷却时间→HALF_OPEN 放1个试探，成功→CLOSED、失败→回 OPEN。fast-fail 保护下游不被继续打爆。
</details>

<details>
<summary>3. 为什么用 Outbox 能解决“订单已支付但消息丢失”？</summary>
把“改订单状态”和“insert outbox 消息”放同一本地事务，要么都成；异步 relay 用 outbox→MQ（至少一次）。消费端：`consumed(event_id PK)` + INSERT OR IGNORE 做幂等消费，重复消息不重复发券。这也叫最终一致性。
</details>

<details>
<summary>4. 微服务排查清单最少记哪 4 项？</summary>
① Nacos 注册中心/命名空间+Group 隔离；② Sentinel 规则**持久化**；③ Gateway 路由+鉴权**透传** header；④ **TraceId** 全链路（traceparent/MDC/SkyWalking）。还要看健康检查、超时重试、熔断降级。
</details>


## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 别为了凑微服务数量把 3 人团队项目拆 12 个服务！先模块化单体跑通业务，真有独立扩缩容/多团队边界再拆。
2. Nacos / Sentinel / Gateway 生产铁律：**开启 Nacos 鉴权并隔离内网**（史上大量配置泄漏！）；所有 Feign 调用必设**明确连接/读取超时 + 退避慎用多层重试**。
3. Seata AT 模式能解决部分简单跨库，但高并发核心交易尽量避开长锁，优先上 **Outbox 本地消息表 + 下游幂等**。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：Nacos 没配 namespace/group 隔离导致测试流量打到生产、Feign 默认超时太短引发级联重试雪崩、Sentinel 规则重启丢失。救火顺序：① 立刻核查服务注册中心 IP 与命名空间；② 调大下游连接/读取超时并关非幂等接口自动重试；③ 规则持久化到 Nacos/数据库。

### 三、随身工具箱与老手组合口诀
- SkyWalking / OpenTelemetry（一图定位跨服务慢调用发生在哪一跳）
- Sentinel Dashboard（可视化限流、降级与热点参数规则）
- Spring Cloud LoadBalancer + k6（灰度验证与网关压测）

> **组合用法口诀**：启动前核验 Nacos Namespace → Gateway 统一鉴权与限流 → 链路故障开 TraceId 沿「网关→服务A→服务B」定位首个变慢节点。

### 四、「一招验真」带徒弟自检
- **通关动作**：在脑中或纸上画出服务 A 调服务 B 变慢时，没有熔断降级为何会 10 秒内把整个网关线程池打满，并写出 2 个止血配置项。
