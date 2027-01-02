# Spring Cloud Alibaba 微服务与中间件实战教程

- 本课聚焦国内 Java 后端主流微服务栈：**Spring Cloud Alibaba 全家桶（Nacos / OpenFeign / Gateway / Sentinel / Seata）+ 消息队列（RabbitMQ / RocketMQ / Kafka）+ Elasticsearch + XXL-JOB + SkyWalking**。

> **与项目内已有课程的衔接**：
> - Java 核心与 MyBatis → **[《Java SE 核心语言》](../java-core-se-course/Java_SE核心语言零基础到进阶_JDK21教程.html)** + **[《MyBatis 与 MyBatis-Plus 实战》](../mybatis-plus-orm-course/MyBatis与MyBatisPlus实战精通教程.html)**
> - Servlet / Tomcat 原生桥 → **[JavaWeb 原生底座（22 课）](../java-web-servlet-course/JavaWeb_Servlet与Tomcat原生全套教程.html)**
> - 单体企业后端 → **[Spring Boot（49 课）](../springboot-zero-to-job/SpringBoot从零到求职完整教程.html)**
> - 底层原理与容量估算 → **[网络 / OS / MQ / 系统设计（24 课）](../network-os-sysdesign-course/计算机网络_OS_消息队列与系统设计深入教程.html)**
>
> **主流开发工具 / IDE**：推荐使用 **IntelliJ IDEA**（Community / Ultimate，配合 JDK 与 Maven）或 VS Code（Extension Pack for Java），勿用系统记事本编写代码。组件版本兼容矩阵与配置参数易随大版本更新，以 [Spring Cloud Alibaba 官方文档](https://sca.aliyun.com/) 最新说明为准。

---



## 第一部分：微服务拆分与注册/配置/调用/网关

### 第 1 课 单体 vs 微服务与整体架构总览

零基础导读：Spring Cloud Alibaba 组合 Nacos 服务发现与配置、Gateway 网关、Sentinel 流量治理、Seata 分布式事务及消息、任务与监控组件。它像多门店共享的调度中心：每家店登记地址和规则，门口统一分流，繁忙时限流排队，跨店调货则要记录每一步是否成功。

下单要调用库存、支付和积分时，先约定超时与重试边界，给库存预留补偿，再以链路日志确认故障究竟发生在哪一环。拆成微服务不会自动高可用，网络调用比方法调用更容易半途失败；处处重试、没有幂等和追踪，反而会放大雪崩。

#### 1. 单体 vs 微服务：概念来路与适用边界

##### 1.1 单体 vs 微服务：核心概念与背景

**Spring Cloud Alibaba** 是阿里巴巴开源的微服务解决方案，2018 年进入 Spring Cloud 生态，把 Nacos、Sentinel、Seata、RocketMQ 等中间件接到 Spring Boot 自动装配上。

微服务不是“拆得越细越好”，而是把注册发现、配置、限流、熔断和链路治理从业务代码里拿出来。

##### 1.2 单体 vs 微服务：运行机制与判断

| 时间 | 里程碑 | 版本选型提示 |
| :--- | :--- | :--- |
| 2018 | 项目开源并进入 Spring Cloud 孵化 | 国内团队开始用 Nacos 替代部分 Eureka/Config |
| 2021–2022 | 2021.x 线支持 Spring Boot 2.6 / Spring Cloud 2021 | 升级前先对齐 BOM |
| 2022+ | 2022.x / 2023.x 面向 Spring Boot 3 与 Jakarta | 不要混用 Boot 2 的 starter |

##### 1.3 单体 vs 微服务：对比与取舍

与直接调用 HTTP 相比，OpenFeign 提供声明式客户端，但超时与重试必须在调用方配置；与 Eureka + Config 组合相比，Nacos 把注册与配置合在一个控制面，运维边界更集中。

#### 2. 最小服务注册与调用

```yaml
spring:
  application:
    name: order-service
  cloud:
    nacos:
      discovery:
        server-addr: 127.0.0.1:8848
```

在启动类上加 `@EnableDiscoveryClient`，用 `@FeignClient(name = "stock-service")` 声明接口，再调用 `GET /stock/{sku}`，服务列表里应能看到实例注册与心跳。

#### 3. 常见启动与调用故障

- **`No instances available for stock-service`**：先看 Nacos 服务列表是否有健康实例、命名空间与分组是否一致，再看调用方是否连到同一个 Nacos。
- **版本不兼容导致启动失败**：核对 Spring Boot、Spring Cloud、Spring Cloud Alibaba 三者的 BOM 对齐表，不要只升级其中一个。
- **超时后重复下单**：Feign 重试与业务幂等要一起设计；对非幂等写操作，默认不要自动重试，或使用幂等键与唯一约束兜底。

单体应用相当于一家中央厨房餐厅：所有菜品在同一进程内炒制，本地函数调用开销低、事务简单、部署容易；微服务相当于美食城里的多个独立档口：

订单、商品、库存各自独立扩缩容，但额外引入了**网络延迟、注册发现、分布式事务、链路排障与运维成本**。

**拆分边界判断**：日活较低、研发团队 1–5 人的业务优先采用**模块化单体（Modular Monolith）**；当出现多团队独立发版、局部模块流量突增需单独扩容、或核心与非核心业务必须故障隔离时，再按业务域（DDD 限界上下文）拆分。

#### 4. 典型微服务拓扑图与多模块目录树

```text
                       [ Client / App / Web ]
                                 │ HTTPS
                                 ▼
                       [ Nginx / Ingress ]
                                 │ 内网转发
                                 ▼
                 [ Spring Cloud Gateway (鉴权/路由/限流) ]
                    ├── /api/orders/** ──▶ [ order-service ]
                    ├── /api/items/**  ──▶ [ item-service  ]
                    └── /api/users/**  ──▶ [ user-service  ]
                                 │
      ┌──────────────┬───────────┼──────────┬──────────────┐
      ▼              ▼           ▼          ▼              ▼
  [ Nacos ]     [ Sentinel ]  [ MQ ]    [ MySQL/Redis ] [ ES ]
  注册/配置       限流/熔断   异步/事务   主账本/缓存     搜索副库
      └─────────────────── [ SkyWalking / Prometheus ] ───┘
```

```text
shop-cloud/
├── pom.xml                  # 父工程：统一锁死 Boot / Cloud / Alibaba BOM 版本
├── shop-common/             # 公共 DTO、错误码、UserContext、幂等注解（无业务库）
├── shop-api/                # OpenFeign 客户端接口与 Fallback 契约模块
├── shop-gateway/            # 统一网关（WebFlux，不含 JDBC 依赖）
├── order-service/           # 订单域服务（独立库）
├── item-service/            # 商品域服务（独立库 + ES 同步）
└── deploy/compose.yaml      # 本地中间件编排
```

**最动手任务**：列出微服务相比单体增加的 3 项固有成本（网络超时与部分失败、跨库事务一致性、分布式链路排障）。

---

### 第 2 课 版本对齐与父 `pom.xml` BOM 锁死

**一句话：版本对齐与父 pom.xml BOM 锁死。**

- Spring Cloud Alibaba 生态启动失败的首要原因是 `Spring Boot` ↔ `Spring Cloud` ↔ `Spring Cloud Alibaba` 三者版本矩阵不匹配（典型报错 `NoSuchMethodError`、`ClassNotFoundException`、`IncompatibleClassChangeError`）。

```xml
<!-- 父工程 pom.xml：具体版本号须以官方 Wiki 版本矩阵为准 -->
<dependencyManagement>
  <dependencies>
    <dependency>
      <groupId>org.springframework.boot</groupId>
      <artifactId>spring-boot-dependencies</artifactId>
      <version>${spring-boot.version}</version>
      <type>pom</type>
      <scope>import</scope>
    </dependency>
    <dependency>
      <groupId>org.springframework.cloud</groupId>
      <artifactId>spring-cloud-dependencies</artifactId>
      <version>${spring-cloud.version}</version>
      <type>pom</type>
      <scope>import</scope>
    </dependency>
    <dependency>
      <groupId>com.alibaba.cloud</groupId>
      <artifactId>spring-cloud-alibaba-dependencies</artifactId>
      <version>${spring-cloud-alibaba.version}</version>
      <type>pom</type>
      <scope>import</scope>
    </dependency>
  </dependencies>
</dependencyManagement>
```

**排错命令**：怀疑依赖冲突时执行 `mvn dependency:tree -Dincludes=org.springframework.*`，定位是哪个传递依赖把版本拉偏；子模块引入三件套依赖时**不写 `<version>`**，统一由父 POM 管控。**最动手任务**：在本地任意 Maven 工程演练 `mvn dependency:tree` 查找某个框架的实际生效版本。

---

### 第 3 课 Nacos 服务注册与发现

#### 1. Nacos 服务注册：操作顺序与验收点

服务之间写死 `http://127.0.0.1:8081` 在扩容或容器重启换 IP 后会立即失效。

**Nacos** 充当动态服务通讯录：Provider 启动后按服务名上报地址并发送健康心跳；Consumer 拉取实例列表缓存到本地，经 **Spring Cloud LoadBalancer** 轮询调用。

| 模式 | 适用对象 | 一致性协议 | 特点 |
| :--- | :--- | :--- | :--- |
| AP（临时实例，默认） | 常规无状态业务微服务 | Distro | 心跳超时自动摘除，强调高可用 |
| **CP（持久化实例）** | 关键固定节点或元数据 | Raft | 实例离线不主动删除，强调强一致 |

```yaml
spring:
  application:
    name: order-service
  cloud:
    nacos:
      discovery:
        server-addr: ${NACOS_ADDR:127.0.0.1:8848}
        namespace: ${NACOS_NS:dev-ns-id}   # 按 dev/test/prod 强制隔离
        group: SHOP_GROUP
        username: ${NACOS_USER}
        password: ${NACOS_PASS}
```

> **安全红线**：生产 Nacos 控制台**严禁暴露公网且必须开启鉴权**，替换默认弱口令（`nacos/nacos`），配置独立内网安全组与强密钥（`nacos.core.auth.plugin.nacos.token.secret.key`）。

**最动手任务**：画出“Provider 启动注册 → 心跳续约 → Consumer 拉取与本地缓存 → LoadBalancer选节点调用”4 步流程。

---

#### 2. Nacos 配置中心与动态热刷新

将多服务的业务开关、限流阈值与公共配置收口到 Nacos，按 **三元组隔离**：`Namespace`（环境：

dev/test/prod）→ `Group`（业务线/团队）→ `DataId`（服务/文件，如 `order-service-prod.yaml`）。

```yaml
spring:
  config:
    import:
      - optional:nacos:common-redis.yaml?group=SHOP_GROUP
      - optional:nacos:${spring.application.name}-${spring.profiles.active}.yaml?group=SHOP_GROUP
```

```java
@Component
@RefreshScope
@ConfigurationProperties(prefix = "shop.feature")
public class FeatureProps {
    private boolean flashSaleEnabled = false;
    private int maxOrderItems = 20;
    // getter / setter 略
}
```

> **凭证安全**：数据库真实密码、支付私钥与 API Key 通过 K8s Secret、环境变量或加密插件注入，不以明文存入共享配置中心。

**最动手任务**：为一家包含 3 个服务的项目设计 `Namespace / Group / DataId` 命名规范表。

---

### 第 4 课 OpenFeign 声明式远程调用与超时重试

#### 1. Spring Cloud Aliba（第 4 课）：常见误判与修正办法

**一句话：OpenFeign 让远程 HTTP 调用以 Java 接口形式声明。**

OpenFeign 让远程 HTTP 调用以 Java 接口形式声明。

生产环境需重点配置**连接池、明确超时、以及写接口禁用盲目重试**。

```java
@FeignClient(
    name = "item-service",
    contextId = "itemClient",
    fallbackFactory = ItemClientFallbackFactory.class
)
public interface ItemClient {
    @GetMapping("/internal/items/{id}")
    ItemDTO getById(@PathVariable("id") Long id);
}
```

```yaml
spring:
  cloud:
    openfeign:
      httpclient:
        hc5:
          enabled: true            # 启用连接池，替代默认 JDK 裸 URLConnection
          max-connections: 200
          max-connections-per-route: 50
      client:
        config:
          default:
            connect-timeout: 1500  # 连接超时 1.5s
            read-timeout: 3000     # 读取超时 3s（严禁无超时）
```

**错误写法 vs 正确写法**：

- ✗ 对 `POST /internal/accounts/deduct`（扣款）开启 Feign 自动重试 → 下游超时但实际已扣款，重试触发二次资损。
- ✓ 写接口默认不重试，必须保证下游支持**幂等键（`requestId` 唯一约束）**；仅对纯读接口（`GET`）在确认无雪崩风险时开启有限次退避重试。

**最动手任务**：说明为什么读超时发生后，下游事务可能实际上已经提交成功。

---

#### 2. 深度补强：Dubbo 与 OpenFeign 不是同一层能力

- OpenFeign 主要把 HTTP 调用写成像 Java 接口一样的方法，底层仍是 HTTP 与序列化；Dubbo 是一套 RPC 框架，提供接口代理、注册发现、协议编解码、负载均衡、路由、重试和治理扩展。
- Spring Cloud Alibaba 可以在同一项目里同时使用两者：对外或跨组织接口用 HTTP/JSON 更通用，内部高吞吐服务可评估 Dubbo RPC，但是否值得增加二进制协议与接口耦合，要由调用频率、团队边界和运维能力决定。

- **Dubbo 的调用链大致是**：消费端持有接口代理，按注册中心发现提供者，经过集群容错与路由后选择一台机器，使用指定协议编码请求，服务端解码并调用实现，再把结果或异常编码返回。
- Dubbo 3.x 常见协议包括 Triple 与兼容协议，序列化、超时、重试、线程池和服务版本要与治理配置一起设计；版本迭代快，应以所用版本的官方文档核对默认值和协议支持。

| 维度 | OpenFeign/HTTP | Dubbo RPC |
| :--- | :--- | :--- |
| **契约** | HTTP 方法、路径、状态码与 JSON | Java 接口、方法签名与 RPC 协议 |
| **跨语言** | 浏览器、移动端和异构服务友好 | 取决于协议与序列化实现 |
| **耦合** | 契约文档与接口版本管理 | 接口 jar 容易形成强耦合 |
| **治理** | 依赖 HTTP 客户端、网关和通用组件 | 自带较多路由、重试、负载均衡能力 |

- 最常见的事故是把超时和重试交给框架默认值。 一次下单请求如果经过三层 RPC，每层默认重试三次，实际可能放大成 27 次写请求；对非幂等接口，重试会重复扣款或重复创建。 必须明确哪些方法只读、哪些可以安全重试，设置总超时预算，跨线程传递 traceId 时清理上下文，并给提供者线程池设隔离与拒绝策略。
- Dubbo 的接口契约变更要兼容旧消费者，删除字段、改变参数含义或把可选字段变成必填，都可能让灰度发布瞬间失败。

- 安全上，Dubbo 端口不应裸露公网。 启用认证、ACL/TLS、序列化白名单与版本管理，限制可反序列化的类，避免任意字节流触发对象构造；注册中心账号、配置中心和提供者地址也要隔离。 RPC 的“远程方法调用”外观容易让开发忘记网络存在：超时、重复、乱序、部分失败都必须按分布式系统处理。
- 选择 Dubbo 前先证明 HTTP 调用确实是瓶颈，再用压测和链路数据决定，而不是因为“微服务就该上 RPC”。

### 第 5 课 Spring Cloud Gateway 统一网关（路由 / 鉴权 / 跨域）

Gateway 基于 **Spring WebFlux + Netty** 非阻塞异步事件循环，是微服务系统的唯一外部入口。

**禁止在网关过滤器里执行同步 JDBC 查库或阻塞式 IO**，否则少量慢请求即可占满 Netty EventLoop 线程导致全站瘫痪。

```java
@Component
public class AuthGlobalFilter implements GlobalFilter, Ordered {
    @Override
    public Mono<Void> filter(ServerWebExchange exchange, GatewayFilterChain chain) {
        // 先剔除外部可能伪造的内部身份头
        ServerHttpRequest.Builder req = exchange.getRequest().mutate()
            .headers(h -> { h.remove("X-User-Id"); h.remove("X-User-Role"); });

        String token = exchange.getRequest().getHeaders().getFirst(HttpHeaders.AUTHORIZATION);
        if (isPublicPath(exchange.getRequest().getURI().getPath())) {
            return chain.filter(exchange.mutate().request(req.build()).build());
        }
        Claims claims = verifyJwtOrNull(token);
        if (claims == null) {
            exchange.getResponse().setStatusCode(HttpStatus.UNAUTHORIZED);
            return exchange.getResponse().setComplete();
        }
        req.header("X-User-Id", claims.getSubject());
        return chain.filter(exchange.mutate().request(req.build()).build());
    }

    @Override
    public int getOrder() { return -100; }
}
```

> **致命安全边界**：下游微服务必须处于**内网隔离状态（禁用公网直访）**，同时网关必须先剥离客户端自带的 `X-User-Id` 再写入验签后的真实值，防止伪造管理员头越权。

**最动手任务**：给定规则 `Path=/api/orders/**` 与 `StripPrefix=1`，写出外部请求 `/api/orders/1001` 转发到 `order-service` 时的实际路径

（`/orders/1001`）。

---

### 第 6 课 微服务统一认证与内部透传（JWT + ThreadLocal）

下游服务通过 Spring MVC `HandlerInterceptor` 从受信任的内部请求头提取

`userId`

存入

`ThreadLocal`，供 Service 层读取，同时必须在请求结束后强制清理。

```java
public final class UserContext {
    private static final ThreadLocal<Long> HOLDER = new ThreadLocal<>();
    public static void set(Long userId) { HOLDER.set(userId); }
    public static Long get() { return HOLDER.get(); }
    public static void clear() { HOLDER.remove(); }
}

public class UserContextInterceptor implements HandlerInterceptor {
    @Override
    public boolean preHandle(HttpServletRequest req, HttpServletResponse res, Object h) {
        String uid = req.getHeader("X-User-Id");
        if (uid != null && !uid.isBlank()) {
            UserContext.set(Long.parseLong(uid));
        }
        return true;
    }

    @Override
    public void afterCompletion(HttpServletRequest req, HttpServletResponse res, Object h, Exception ex) {
        UserContext.clear();  // 防止 Tomcat 线程池复用引发身份串号与内存泄漏
    }
}
```

**易错点**：跨线程（`@Async`、线程池、CompletableFuture）时 `ThreadLocal` 不会自动传播，需显式传递 `userId` 参数或使用阿里巴巴 `TransmittableThreadLocal`（并在任务

`finally`

中清理）。

**最动手任务**：解释为什么 `afterCompletion` 比只放在 Controller 末尾更安全（抛出异常时同样会执行清理）。

---

### 第 7 课 Docker Compose 一键拉起微服务依赖底座

本地联调建议用 `compose.yaml` 编排中间件，配置 `mem_limit` 限制内存占用并声明 `healthcheck`（依赖服务先就绪再启上游，详情见 **[Docker 课](../docker-devops-course/零基础到云原生运维与Docker全能实战教程.html)**）。

```yaml
services:
  nacos:
    image: nacos/nacos-server:v2.4.3
    ports:
      - "127.0.0.1:8848:8848"  # 仅绑定本机回环，不对外网暴露
    environment:
      MODE: standalone
      NACOS_AUTH_ENABLE: "true"
      NACOS_AUTH_TOKEN: ${NACOS_AUTH_TOKEN}
      NACOS_AUTH_IDENTITY_KEY: ${NACOS_ID_KEY}
      NACOS_AUTH_IDENTITY_VALUE: ${NACOS_ID_VALUE}
    mem_limit: 768m

  redis:
    image: redis:7-alpine
    ports:
      - "127.0.0.1:6379:6379"
    command: ["redis-server", "--requirepass", "${REDIS_PASS}"]
    healthcheck:
      test: ["CMD", "redis-cli", "-a", "${REDIS_PASS}", "ping"]
      interval: 5s
      retries: 10
    mem_limit: 256m
```

**最动手任务**：检查本地同时起 MySQL + Redis + Nacos + RabbitMQ + ES 时，如何把端口安全限制在 `127.0.0.1` 并估算总 `mem_limit`。

---

## 第二部分：稳定性、分布式事务与消息队列实战

### 第 8 课 Sentinel 限流、熔断与热点参数保护

#### 1. Sentinel 限流：操作顺序与验收点

**一句话：Sentinel 限流、熔断与热点参数保护。**

Sentinel 围绕资源保护提供四类规则：

- **流控规则（QPS / 并发线程数）**：快速失败、Warm Up 预热、排队等待。
- **熔断降级**：慢调用比例、异常比例、异常数达到阈值后跳闸（`OPEN`），冷却后进入 `HALF_OPEN` 探测。
- **热点参数限流**：针对爆款 `skuId` 等高频单一参数单独限速。
- **规则持久化**：控制台修改默认仅存内存，重启丢失；生产须接入 Nacos 数据源持久化。

```java
@SentinelResource(
    value = "itemDetail",
    blockHandler = "itemDetailBlocked",
    fallback = "itemDetailFallback"
)
public ItemVO getDetail(Long skuId) {
    return itemClient.getById(skuId).toVO();
}

public ItemVO itemDetailBlocked(Long skuId, BlockException ex) {
    return ItemVO.degraded(skuId, "当前访问繁忙，请稍后再试");
}
```

**区分 `blockHandler` 与 `fallback`**：

`blockHandler` 专门接管 Sentinel 限流/熔断抛出的 `BlockException`；`fallback` 处理业务代码自身抛出的运行时异常。

**最动手任务**：为商品详情查询设计一个“命中熔断后返回只读基础缓存或提示”的降级方案。

---

#### 2. 深度补强：漏桶、令牌桶与 Sentinel 的限流选择

- 漏桶把请求想成倒入桶里的水，桶底按固定速率漏出：桶有容量上限，流入太快时多出来的水要么排队等待，要么被拒绝。 它擅长把突发流量整形成稳定速率，保护下游每秒只能处理固定数量的服务；代价是排队带来额外延迟，桶满时请求会被丢弃或快速失败。
- 令牌桶则相反，系统按固定速率往桶里放令牌，请求拿到令牌即可通过，桶里积累的令牌允许短时突发，因此两者对“平滑”和“突发容忍”的取舍不同。

| 算法 | 输出形态 | 是否允许突发 | 主要代价 |
| :--- | :--- | :--- | :--- |
| **固定窗口计数** | 每个时间窗内最多 N 个 | 窗口边界可出现双倍突发 | 边界不公平，计数简单 |
| **滑动窗口** | 按更细时间片估算最近窗口 | 较平滑，边界影响减小 | 需要更多计数与精度取舍 |
| **令牌桶** | 持续补充令牌，桶满后不额外积累 | 允许桶容量内突发 | 参数不当会放过瞬时峰值 |
| **漏桶** | 恒定速率流出 | 基本不允许突发，可配置队列 | 等待增加，需处理超时与丢弃 |

- Sentinel 提供流控、熔断、热点参数、集群限流和系统自适应保护。 配置限流不应只写“每秒 100 次”，还要定义资源维度、调用来源、被限后的行为、是否排队、排队多久、拒绝后返回什么。 对用户下单接口，快速失败并提示重试通常比把所有请求排队 快速更好；对后台批量任务，可以用队列平滑发送速率。
- 热点参数限流要防止恶意用户只刷一个商品 ID，同时避免高基数参数把统计内存撑爆。

- 限流只是保护层，不是容量规划。 阈值应来自压测和依赖容量：数据库连接数、下游 TPM、线程池和消息积压都要纳入；如果实际处理能力只有每秒 50 次，把入口限流设成 200 只会制造超时。 拒绝请求要带稳定错误码与重试提示，监控通过量、拒绝量、排队时长和 P99；熔断打开后还要有半开探测与恢复，不能永久拒绝。
- 把 Sentinel 规则放在代码里还是动态配置中心要有一致性和回滚方案，避免发布时把保护阈值一起带错。

### 第 9 课 Seata 分布式事务（AT vs TCC vs 最终一致性）

#### 1. AT vs TCC vs 最终一致性：操作顺序与验收点

**一句话：Seata 分布式事务（AT vs TCC vs 最终一致性）。**

跨独立数据库（订单库、库存库、账户库）的写操作无法靠单个 `@Transactional` 保证原子性。常见方案选型：

| 方案 | 一致性 | 侵入性 | 吞吐性能；适用场景 |
| :--- | :--- | :--- | :--- |
| **Seata AT** | 强（基于全局锁） | 低（依赖 `undo_log`） | 中低（锁竞争重）；低并发后台管理、内部审批流 |
| **Seata TCC** | 强/最终 | 高（手写 Try/Confirm/Cancel） | 高；资金/额度严控核心链路 |
| Outbox 本地消息表 / MQ 事务消息 | 最终一致 | 中 | 高；电商下单、发券、积分等高并发主流方案 |

> **金额精度约束**：订单与账户扣款字段在 Java 侧统一使用 **`BigDecimal`**，数据库使用 **`DECIMAL(12, 2)`** 或整数“分”，严禁用 `float`/`double` 参与资金计算。

**最动手任务**：对比 Seata AT 与“本地事务写 Outbox + MQ 异步投递 + 消费端幂等”在秒杀下单场景下的性能差异。

---

#### 2. 深度补强：Redisson Watchdog 与 Redlock 的安全争议

- Redisson 的 `RLock` 把 Redis 的 SET NX PX、Lua 脚本、可重入计数和看门狗封装成 Java 锁。 锁的持有者执行 `unlock()` 时，Lua 会比较锁的值是否属于自己再删除，避免 A 的锁过期后 B 拿到锁、A 又把 B 的锁删掉。
- Watchdog 会在业务线程仍持有锁时周期性续租；它只能延长“锁在 Redis 中的有效期”，不能确认业务一定成功，也不能阻止业务线程因 GC 停顿、网络延迟或数据库超时而超时。 显式指定 lease time 时，看门狗是否启用、何时续期要以客户端版本和行为配置为准，不要背一个固定秒数。

- Redlock 试图用多个相互独立的 Redis 主节点避免单点：客户端用同一个随机值依次向 N 个节点申请带过期时间的锁，超过半数成功且花费时间小于锁有效期，才认为获取成功；释放时也逐个用 Lua 校验值删除。
- 它看起来比单实例安全，但有一个根本争议：分布式系统里进程可能暂停，客户端在“以为还持有锁”时锁已经过期，另一个客户端已经获得锁，旧客户端恢复后仍可能写数据库。
- 这就是 Martin Kleppmann 等人指出的异步模型与 GC/网络分区问题；反方强调在有时钟和超时假设下多数派可以正确，但两种论证的假设不同，不能把 Redlock 宣称为绝对互斥。

- **还应注意时钟**：Redis 主从复制、故障切换、进程挂起和系统时钟跳变都可能影响租约有效期；Redlock 的推导假设各节点时钟漂移有上界，若无法保证这个假设，过期判断就不可靠。 Redis 持久化配置、宕机重启和网络分区也可能让同一把锁在不同节点上的状态不一致。
- 业务若需要严格的单写者保证，资源端必须使用 **fencing token**：锁服务发放单调递增的令牌，每次写请求携带令牌，存储端拒绝比已见令牌更小的请求，这样即使旧持有者恢复，也不能覆盖新持有者的结果。

实践结论可以分层：

| 目标 | Redisson/Redis 锁是否合适 | 必须补充的条件 |
| :--- | :--- | :--- |
| 防止重复计算、减少并发重建 | 通常合适 | 幂等、超时、指标和降级 |
| **定时任务避免多实例同时跑** | 适合做租约，但要接受重跑 | 任务幂等与租约续期 |
| 金融扣款、库存绝对互斥 | 不能只靠锁 | 数据库原子更新、唯一约束、fencing token、对账 |

- `tryLock` 要设置等待时间，业务临界区要尽量短，`unlock` 放在 finally 且只由持有者释放。 不要把 Redisson 当分布式事务，不要用锁名包含用户输入而制造权限绕过，也不要为了“高可用”临时增加 Redis 节点却忽略独立故障域。 先明确锁保护的不变量，再选择租约、令牌和服务端校验。

### 第 10 课 RabbitMQ 实战：交换机、RoutingKey 与死信延迟关单

四种常用交换机：`Direct`（精确匹配 RoutingKey）、`Topic`（`#` 匹配多词、`*` 匹配单词）、`Fanout`（广播给所有绑定队列）、`Headers`（按消息头属性路由）。

“下单 15 分钟未支付自动关单”常用 **TTL + DLX（死信交换机）** 或官方延迟插件实现：

```java
@Configuration
public class OrderDelayMqConfig {
    @Bean public DirectExchange orderDelayEx() { return new DirectExchange("order.delay.ex"); }
    @Bean public DirectExchange orderDlxEx() { return new DirectExchange("order.dlx.ex"); }

    @Bean
    public Queue orderDelayQueue() {
        return QueueBuilder.durable("order.delay.q")
            .ttl(15 * 60 * 1000)
            .deadLetterExchange("order.dlx.ex")
            .deadLetterRoutingKey("order.close")
            .build();
    }

    @Bean public Queue orderCloseQueue() { return QueueBuilder.durable("order.close.q").build(); }

    @Bean
    public Binding delayBind() {
        return BindingBuilder.bind(orderDelayQueue()).to(orderDelayEx()).with("order.created");
    }

    @Bean
    public Binding dlxBind() {
        return BindingBuilder.bind(orderCloseQueue()).to(orderDlxEx()).with("order.close");
    }
}
```

**避坑点**：只靠队列级别 TTL 如果每条消息过期时间不同，会出现**队头阻塞**（前面的长 TTL 消息未到期，后面的短 TTL 消息也无法出队）。

可变延迟时间需改用官方 `rabbitmq_delayed_message_exchange` 插件或 RocketMQ

延迟档位。

**最动手任务**：

- 写出消费者收到 `order.close` 消息后的 3 步幂等关单动作（查库确认仍为 `UNPAID` → 条件更新 `WHERE status='UNPAID'` → 发库存回补）。

---

### 第 11 课 RocketMQ / Kafka 核心配置差异与不丢不重底线

#### 1. Spring Cloud Aliba（第 11 课）：操作顺序与验收点

| 维度 | RabbitMQ | RocketMQ | Kafka |
| :--- | :--- | :--- | :--- |
| **定位强项** | 灵活路由、企业通知 | 国内电商/金融、原生半事务消息 | 日志/埋点/CDC 流计算高吞吐 |
| **典型单机吞吐** | 万级 TPS | 十万级 TPS | 百万级 TPS |
| **延迟消息** | TTL+DLX / 插件 | 原生支持 | 需外部时间轮/旁路调度 |

**消息可靠投递三件套**：

1. **生产不丢**：开启 Confirm 确认（Kafka `acks=all` + `enable.idempotence=true`）+ 失败落 Outbox 定时补偿。
2. **Broker 不丢**：队列与消息持久化、多副本刷盘。
3. **消费不丢不重**：**关闭自动提交（手动 ACK/Commit）** + 业务表唯一键（`event_id`）实现幂等消费 + 超过重试次数进死信队列告警人工介入。

**最动手任务**：按顺序描述 RocketMQ 半事务消息流程（发 Half 消息 → 执行本地事务 → 二次 Commit/Rollback → 异常回查事务状态）。

---

#### 2. Elasticsearch 搜索引擎核心原理（倒排索引）

MySQL B+ 树索引对前导模糊查询 `LIKE '%白色运动鞋%'` 无法定位前缀，导致千万级表全表扫描。

Elasticsearch 底层 Lucene 通过**倒排索引**建立“词项 → 文档 ID 列表”映射，配合 IK 中文分词器与 BM25 评分快速完成关键词召回与高亮。

**核心边界**：MySQL / PostgreSQL 保存交易真相（强 ACID 事务）；ES 仅作为**可随时重建的派生搜索副库**，禁止替代关系库保存唯一账本数据。

- 深入语法与调优见 [《Elasticsearch / OpenSearch 深入》](../elasticsearch-opensearch-course/Elasticsearch与OpenSearch搜索和日志分析深入教程.html)。

**最动手任务**：举例说明哪些字段适合放 MySQL，哪些查询需求适合引流到 ES。

---

#### 3. ES 实战：Mapping、DSL 查询与 MySQL 增量同步

- `keyword`：不分词，用于精确筛选（状态、品牌、类目）、排序、聚合。
- `text`：按分词器切词，用于标题与正文模糊检索。
- `bool.filter`：不计算 `_score`，自动命中 Bitset 缓存加速；`bool.must` 参与打分。

MySQL → ES 三种同步方案对比：

| 方案 | 耦合度 | 一致性 | 推荐度 |
| :--- | :--- | :--- | :--- |
| **业务同步双写** | 高 | 差（ES 抖动易丢） | 仅 Demo |
| 业务发 MQ / Outbox 异步写 | 中 | 好（可削峰聚合） | 推荐 |
| Canal / Debezium 监听 Binlog | 极低 | 好（配合 `version_type=external` 防乱序） | 大型项目首选 |

**最动手任务**：说明商品 `category_id` 与 `title` 在 ES Mapping 中分别应选 `keyword`

还是 `text`。

---

#### 4. Canal 与多级缓存同步策略（防雪崩/穿透/击穿）

常见三级读取链路：`Caffeine 本地进程缓存（微秒级） → Redis 分布式缓存（毫秒级） → MySQL 落库`。

| 缓存异常 | 现象 | 防护方案 |
| :--- | :--- | :--- |
| **穿透** | 查询根本不存在的 ID 直击 DB | 缓存短 TTL 空值或前置布隆过滤器 |
| **击穿** | 单个热点 key 过期瞬间涌入并发 | 互斥锁回源或热点逻辑过期异步刷新 |
| **雪崩** | 大批 key 同时过期或 Redis 宕机 | 基础 TTL 加随机抖动 + 多级缓存 + 限流降级 |

**价格/状态未更新排查顺序**： 查 Canal/MQ 是否消费积压；查 ES `refresh_interval`；查 Redis key TTL 与各节点 Caffeine 是否收到失效广播（Redis Pub/Sub 或 MQ

广播）。

**最动手任务**：画出三级缓存的读路径与更新数据库后的缓存失效路径。

---

## 第三部分：调度、可观测性与大型项目拆解

### 第 12 课 XXL-JOB 分布式定时任务

#### 1. Spring Cloud Aliba（第 12 课）：操作顺序与验收点

单机 `@Scheduled` 在服务水平扩容至 4 个实例后，会对同一批账单重复执行 4 次。

**XXL-JOB** 将调度中心与执行器分离，支持路由策略（轮询/故障转移/分片广播）、失败重试告警与任务日志溯源。

```java
@XxlJob("dailyReconcileHandler")
public void reconcile() {
    int shardIndex = XxlJobHelper.getShardIndex();
    int shardTotal = XxlJobHelper.getShardTotal();
    // 4 台实例各领 1/4 数据并行对账，互不重复
    List<Long> orderIds = orderMapper.findPendingIdsByShard(shardIndex, shardTotal, 500);
    for (Long id : orderIds) {
        reconcileService.verifyOne(id);
    }
    XxlJobHelper.handleSuccess("分片 " + shardIndex + "/" + shardTotal + " 完成 " + orderIds.size() + " 条");
}
```

**易错点**：任务处理器内部仍需保证幂等（手动补跑或故障转移重试时不会重复发券或重复扣款）。

**最动手任务**：写出 `id % shardTotal == shardIndex` 分片 SQL，说明新增节点扩容后的边界注意点。

---

#### 2. 分布式链路追踪（SkyWalking / OpenTelemetry）

可观测性三大支柱：

- **Logs（日志）**：记录单次事件的上下文细节。
- **Metrics（指标）**：记录系统宏观聚合数值（QPS、错误率、P99、CPU）。
- **Traces（链路）**：用一个全局 **`traceId`**（推荐 W3C `traceparent` 标准）串联一次请求穿越的所有网关、RPC、SQL 与 MQ 节点，以瀑布图定位慢跳点。

```yaml
# Spring Cloud Alibaba 微服务与中间件实战教程
logging:
  pattern:
    console: "%d{ISO8601} %-5level [%X{traceId:-},%X{spanId:-}] %logger{36} - %msg%n"
```

**最动手任务**：说明网关生成或透传 `traceId` 后，为何异步线程与 MQ 消费端需要手动将 `traceId` 写入消息头与 MDC。

---

### 第 13 课 Prometheus + Grafana 监控报警与压测入门

#### 1. Spring Cloud Aliba（第 13 课）：操作顺序与验收点

监控核心盯住 **黄金四信号（Golden Signals）**：

1. **延迟（Latency）**：盯 **P95 / P99** 分位值，而非平均响应时间（均值会掩盖少数超慢请求）。
2. **流量（Traffic）**：QPS / TPS、MQ 入队速率。
3. **错误率（Errors）**：HTTP 5xx、业务错误码异常陡增、RPC 超时比例。
4. **饱和度（Saturation）**：CPU、JVM 堆与 GC 停顿、数据库连接池活跃占比、磁盘空间。

**压测纪律**：只压测自有授权测试/预发环境，严禁对第三方或生产库无隔离直接打流；每次调优记录“改动前 vs 改动后”的 P99 与错误率数据。

**最动手任务**：计算假设 99 次请求耗时 20ms、1 次请求耗时 5000ms 时的平均值（约 69.8ms）与 P99（5000ms）。

---

#### 2. 拆解大型电商/外卖项目 6 块通用积木

主流企业级 Java 实战项目（商城、外卖、点评、预约系统）均可拆解为 6 个通用模块：

1. **RBAC 权限与审计**：用户 / 角色 / 菜单权限 + 操作审计日志。
2. **商品与内容模型**：SPU/SKU 多规格模型 + Elasticsearch 检索。
3. **购物车与营销规则**：Redis 存储未登录/登录购物车合并 + 优惠券校验。
4. **订单状态机与支付**：状态流转表 + MQ 延迟关单 + 支付回调验签与幂等。
5. **高并发抢购**：Redis Lua 原子预扣 + Sentinel 热点限流 + 异步落单。
6. **报表与基础设施**：对象存储 OSS/MinIO + XXL-JOB 定时对账与汇总。

**最动手任务**：选 1 个业务场景，裁剪出只需 3 块积木即可跑通的 MVP 闭环。

---

#### 3. 深度补强：Snowflake 雪花算法与生产可运行条件

- 雪花算法（Snowflake）把时间戳、机器编号和序列号拼成一个 64 位整数，常见布局是 1 位符号位、41 位毫秒时间、5 位数据中心、5 位工作机器、12 位同毫秒序列。
- 这样同一毫秒内同一节点最多生成 4096 个 ID，理论上按时间趋势递增；相比 UUID，数字更短、索引局部性更好，但仍不是全局严格有序，也不能单凭它推断业务事件顺序。

- 生产使用前要解决四个问题。 第一，epoch（起始时间）必须固定并写进文档，改变 epoch 会让新旧 ID 的数值顺序颠倒；41 位时间只覆盖有限年份，系统寿命和回拨策略要提前评估。
- 第二，workerId/datacenterId 不能随便用配置文件写死，容器重启、扩缩容和幽灵副本可能分配出相同编号，必须有集中分配、租约或启动校验；常见方案是 Zookeeper、数据库号段、Kubernetes 状态与租约，但不能只靠“每个 Pod 的 hostname 不同”。
- 第三，时钟回拨要明确处理：小幅等待、拒绝启动、切换备用位或报警，具体取决于可用性；把时钟简单向前跳过会破坏唯一性，向后调又会撞序列。 第四，12 位序列在极高 QPS 下会耗尽，要等待下一毫秒或使用更大位宽，不能覆盖未发出的编号。

- 雪花算法生成的 long 传给 JavaScript 时，超过 `Number.MAX_SAFE_INTEGER` 的整数会被精度截断。 API 应把 ID 序列化成字符串，或在契约里明确采用字符串 ID；不要把“Java 里是 long”直接当成 JSON 数字给前端。
- 数据库字段要能容纳 64 位整数，索引、分片和排序策略要和 ID 的时间前缀匹配。 多机房时钟同步、NTP 跳变、容器暂停都会影响时间戳，因此监控要记录生成延迟、回拨次数、workerId 冲突和序列耗尽。

- **对比其他方案**：UUID 不依赖中心协调但长度和随机性不利于聚集索引；数据库自增简单却成为单点并受分库分表限制；号段模式批量获取 ID 降低数据库压力，但服务重启可能浪费一段；Snowflake 在可控节点数与时间同步条件下兼顾性能与趋势有序。 选型时写清楚唯一性证明、故障恢复和迁移方案，比背 64 位布局更重要。

### 第 14 课 支付回调验签、对账与防资损规范

#### 1. 支付回调验签：操作顺序与验收点

接入第三方支付（微信支付/支付宝等）必须落实 4 条资金安全规范：

1. **不信任前端返回**：前端跳回“支付成功页”仅作展示，订单状态变更唯一依据是服务端收到官方异步回调或主动查单 API。
2. **严格验签与核对金额**：验证官方签名防止伪造回调，同时核对回调金额与数据库订单应付金额（分或 `BigDecimal` 精确相等）。
3. **回调幂等处理**：同一笔支付可能收到多次回调，靠 `WHERE status = 'UNPAID'` 乐观状态条件 + 唯一流水号表 `UNIQUE(channel_trade_no)` 拦截重复入账。
4. **T+1 定时对账**：每日拉取支付平台官方账单与本地流水逐笔核对，输出差异告警（掉单、长短款）。

**最动手任务**：解释为什么 `POST /api/orders/markPaid?orderId=123` 供前端直接调用属于严重安

全漏洞。

---

#### 2. 微服务的 CI/CD 与灰度发布流程

标准发布流水线：

- `代码合并 main → Maven 构建与测试 → 构建不可变 Docker 镜像推送私库 → 部署 10% 灰度实例（Canary）观察 P99/5xx → 分批全量滚动发布 → 异常回滚上一镜像标签`。

**数据库变更零停机规范（Expand-and-Contract）**：

- 禁止在同一发版窗口内“删旧列 + 上新代码”（滚动期间旧实例仍在查旧列会报错）。
- **正确步骤**： 先加新列/双写并发布兼容新旧逻辑的代码 →  回填历史数据并切换读取新列 →  稳定后再发版删除旧列。

**最动手任务**：按 Expand-and-Contract 三步设计“把 `user.name` 拆为 `first_name` /`last_name`”的发布计划。

---

#### 3. AI 辅助编写微服务时的 5 项代码审查清单

#### 4. 核心内容

**一句话：把以上 5 条整理进项目根目录 AGENTS.md 作为 AI 协作约束。**

1. 父子 `pom.xml` 是否引入了与 BOM 冲突的显式 `<version>`。
2. Feign / MQ / DB 调用是否显式配置超时、手动 ACK、幂等键与事务回滚。
3. Gateway 是否先剥离外部伪造身份头，下游是否禁止公网直访。
4. `ThreadLocal` 上下文是否在 `afterCompletion` / `finally` 中调用 `remove()`。
5. Nacos、数据库、Redis、支付与 ES 凭证是否均走环境变量/Secret，无明文硬编码。

**最动手任务**：把以上 5 条整理进项目根目录 `AGENTS.md` 作为 AI 协作约束。

---

#### 5. 深度补强：Spring AI Alibaba、LangChain4j、LangGraph4j 与 AgentScope 怎么选

微服务开始接入大模型后，常见的第一个误区是把四套框架都引进来，结果模型客户端、工具调用、消息格式和追踪各有一套。

它们解决的是不同层次的编排问题，选型应先看最复杂的业务到底只是“调用一次模型”，还是“有状态的多步图”，还是“多智能体协作”。

| 项目 | 主要定位 | 适合场景 | 选型时要核对 |
| :--- | :--- | :--- | :--- |
| Spring AI Alibaba | Spring 生态的模型接入与云厂商能力整合 | 已有 Spring Cloud、需要统一直连模型与可观测性 | 版本、模型提供方、与 Spring Boot 的兼容矩阵 |
| **LangChain4j** | Java 侧模型、Embedding、RAG、工具与 `AiServices` 抽象 | Java 应用快速组织对话、检索与工具调用 | 依赖版本、向量库适配、流式与工具调用支持 |
| **LangGraph4j** | 以有向状态图组织节点、边、状态与流程 | 多步骤 Agent、分支、循环、人工确认与恢复 | 它是社区项目，需核对维护活跃度、持久化和中断恢复能力 |
| **AgentScope** | 多智能体消息协作、角色与运行时抽象 | 多个 Agent 分工、消息路由、协作实验 | Java/Python 版本差异、运行时依赖和生产成熟度 |

- Spring AI Alibaba 适合已经在 Spring 体系中统一配置、认证、监控和网关的团队；它能减少厂商适配代码，但不要把厂商 SDK 能力直接暴露给前端，也不要把模型密钥写进 Nacos 明文配置。
- LangChain4j 的 `AiServices` 让接口式调用更自然，做 RAG 时仍要自己解决文档切分、权限过滤、召回评估和引用溯源；语义相似不等于用户有权读取。
- LangGraph4j 的图状态适合长流程编排，但每次循环、重试、人工暂停都要有状态持久化、幂等和退出条件；如果只有两步工具调用，直接写一个服务方法可能更清楚。 AgentScope 的多智能体协作演示很吸引人，但生产要明确哪个 Agent 能调用哪个工具、消息是否可伪造、预算如何共享、失败由谁补偿。

- 无论组合哪些库，最少要统一四件事：模型调用的超时与预算、工具调用的 schema 校验和服务端鉴权、全链路 trace 与租户隔离、人工确认与审计。 版本上应锁 BOM，避免 Spring AI、LangChain4j 和图形编排库各自要求不同 Jackson/HTTP 客户端版本。
- 先用最小可行组合跑通一条真实业务，再根据状态复杂度增加编排层；不要在第一天就把“多模型、多 Agent、多向量库”全部接上，否则故障时很难判断是模型、检索、网络还是状态机的问题。



### 第 15 课 Spring Cloud Alibaba 高频面试 10 问速通

#### 1. Spring Cloud Aliba（第 15 课）：操作顺序与验收点

| # | 高频问题 | 核心答题框架 |
| :--- | :--- | :--- |
| 1 | Nacos AP 与 CP 区别 | 临时实例走 Distro（可用优先、心跳摘除）；持久化走 Raft（强一致） |
| 2 | OpenFeign 调用过程与超时 | 动态代理 → LoadBalancer 选节点 → 连接池 HTTP；必配连接/读超时，写接口慎重试 |
| 3 | Gateway 为何不能写阻塞 JDBC | 基于 Netty/WebFlux 少数 EventLoop 线程，阻塞会冻结所有并发请求 |
| 4 | Sentinel 熔断三态 | `CLOSED` → 达慢调用/异常阈值 → `OPEN`（快速失败）→ 冷却后 `HALF_OPEN` 探测 |
| 5 | 分布式事务选型 | AT（低侵入但全局锁重）、TCC（高性能但代码繁琐）、Outbox+MQ（高并发最终一致） |
| 6 | RabbitMQ 延迟关单 | TTL+DLX 需防队头阻塞；动态延迟选延迟插件或 RocketMQ |
| 7 | MQ 重复消费怎么处理 | 业务唯一键（`event_id`）+ 幂等表/状态机条件更新 |
| 8 | MySQL → ES 同步 | 优先 Canal/Debezium CDC 或 Outbox MQ，配 `version_type=external` 防乱序 |
| 9 | XXL-JOB 怎么防重复跑 | 调度中心单点触发 + 分片广播 `id % shardTotal == shardIndex` + 业务幂等 |
| 10 | 支付回调防资损 | 验签 + 核金额 + 唯一流水幂等 + T+1 对账，不信前端跳转 |

**最动手任务**：限时 快速口述“Nacos 宕机短时间内服务能否继续调用”（Consumer 有本地缓存列表，存量节点可继续通，但无法感知新上下线变更）。

---

#### 2. 毕业实战路线：3 服务精简闭环

不需要堆砌 20 个空壳微服务。

- 用 **3 个业务清晰的真实服务（Gateway + Order + Item）+ MySQL + Redis + RabbitMQ + Docker Compose** 即可完整展示架构能力（可参考仓库工程 **[TaskHub 全栈毕业项目](../../projects/taskhub-fullstack/README.md)**）。

验收证据清单：

- 一键可启动的 `compose.yaml`（含健康检查、内存上限、仅绑定内网端口）。
- 完整压测前后 P99 / QPS 对比报告（注明硬件配置与样本量）。
- Outbox 消息投递 + 消费端幂等防重验证记录。
- 清晰 `README.md` 与 `AGENTS.md`。

**最动手任务**：画出个人作品的 3 服务架构图与 1 项量化性能目标。

#### 3. Lv1｜零基础最小版（短时跑通）

**做什么**：在命令行跑通订单预留库存的 Saga 状态机，重复回调不重复扣减，失败后能明确进入补偿态。

最低版本：`JDK 17+`（推荐 JDK 21 LTS，以官方最新文档为准）。建目录并创建文件：

```bash
mkdir saga-state && cd saga-state
```

完整代码 `ReservationSaga.java`：

```java
import java.util.Set;

public class ReservationSaga {
    enum State { NEW, RESERVED, CONFIRMED, COMPENSATED }

    private State state = State.NEW;
    private final Set<String> handledEvents = new java.util.HashSet<>();

    void reserve() {
        // 状态迁移只允许一次，重复消息不能把库存再次预占
        if (state == State.RESERVED || state == State.CONFIRMED) return;
        if (state != State.NEW) throw new IllegalStateException("cannot reserve " + state);
        state = State.RESERVED;
    }

    void confirm(String messageId) {
        // 同一回调重试直接返回，是消费端幂等而不是业务吞错
        if (handledEvents.contains(messageId)) return;
        if (state != State.RESERVED) throw new IllegalStateException("not reserved");
        handledEvents.add(messageId);
        state = State.CONFIRMED;
    }

    void compensate() {
        // 只有已预留但未确认的订单才释放库存，已确认订单要走退款流程
        if (state == State.NEW) {
            state = State.COMPENSATED;
            return;
        }
        if (state != State.RESERVED) throw new IllegalStateException("cannot compensate " + state);
        state = State.COMPENSATED;
    }

    public static void main(String[] args) {
        ReservationSaga saga = new ReservationSaga();
        saga.reserve();
        saga.confirm("MSG-1001");
        saga.confirm("MSG-1001");
        System.out.println("state=" + saga.state + " handled=" + saga.handledEvents.size());
    }
}
```

运行命令：`javac -encoding UTF-8 ReservationSaga.java && java ReservationSaga`

预期输出：

```text
state=CONFIRMED handled=1
```

**故意改错**：删掉 `handledEvents.contains(messageId)` 后的提前返回，第二次确认会因状态不是 `RESERVED` 抛异常；原因是把正常重复消息当成非法状态；修法：保留幂等判断，并给消息编号建唯一索引。

#### 4. Lv2｜进阶升级（正规一线团队目录结构）

```text
order-reservation/
├── services/gateway/src/main
├── services/order/src/main/java/order/{api,app,domain,infra}
├── services/inventory/src/main/java/stock/{api,app,domain,infra}
├── libs/contracts/src/main/java       # DTO 与事件版本
├── infra/compose/{mysql,redis,rabbitmq}
└── .github/workflows/service.yml
```

| 层 | 职责 | 禁止事项 |
| :--- | :--- | :--- |
| `api` | 鉴权、参数校验、错误码映射 | 不直接写库存表 |
| `app/domain` | 状态机、补偿、幂等规则 | 不依赖 Web 与消息框架 |
| `infra` | 数据库、消息、缓存适配 | 不向上泄漏驱动异常 |

关键增量 `OutboxGuard.java`：业务状态与 Outbox 事件同事务登记，发送失败可安全重试。

```java
import java.util.Set;

public final class OutboxGuard {
    record Event(String id, String aggregateId, String type, String payload) {}
    interface Store {
        boolean exists(String eventId);
        void saveEventAndChangeState(Event event);
    }

    private final Store store;
    private final Set<String> delivered = new java.util.HashSet<>();

    public OutboxGuard(Store store) {
        this.store = store;
    }

    public boolean register(Event event) {
        // Outbox 与业务变更同库事务，进程崩溃也不会出现“订单变了但事件丢了”
        if (store.exists(event.id())) return false;
        store.saveEventAndChangeState(event);
        return true;
    }

    public void markDelivered(Event event) {
        // 消费者按 event.id 去重，因此至少一次投递不会制造重复扣款
        if (delivered.add(event.id())) {
            System.out.println("acked " + event.id() + " for " + event.aggregateId());
        }
    }
}
```

#### 5. Lv3｜准上线加固门禁（5 项）

- **密钥与网络**：数据库、Redis、RabbitMQ 仅绑定容器内网，密码由环境变量或密钥中心注入；仓库只有 `.env.example`，支付签名、JWT 私钥与生产连接串绝不入库。
- **边界与可观测**：Gateway 统一认证、限流、超时和 `X-Request-Id`；下游日志带请求号、订单号哈希、服务名与耗时，手机号、地址、令牌脱敏，并暴露只读健康与指标端点。
- **事务与一致性**：本地业务表与 Outbox 同事务提交；消息消费按业务幂等表防重，重试使用退避与死信队列；库存补偿必须有超时任务和人工核对入口，禁止无上限重试。
- **容量与隔离**：Compose 为每服务配置内存上限、健康检查和依赖顺序，数据库端口不发布到宿主机公网；线程池与连接池独立限额，慢服务不得拖垮 Gateway。
- **CI 与回滚**：流水线运行编译、契约、状态机与越权测试；三服务镜像由摘要固定，数据库变更向前兼容，发布先灰度订单路由，异常时停流并回滚到上一镜像和上一兼容配置。
- **可测验收**： 同一支付回调发送 20 次只产生 1 条确认与 1 条出库事件； 停止库存服务后订单进入可追踪补偿态，恢复后最终一致且无重复消息；外网无法直连 MySQL、Redis、RabbitMQ 端口。

---
