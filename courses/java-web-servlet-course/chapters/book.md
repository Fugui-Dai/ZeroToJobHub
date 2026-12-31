# JavaWeb 原生底层与工程衔接完整教程（Win / macOS / Linux 三端）


> **项目查重与课程分工说明**：
> - **Java 核心语法 + OOP + 集合并发 + JVM + JDBC + MyBatis + 三端 JDK** → 项目内 **[Java 与 MyBatis（100 课）](../java-mybatis-handbook/Java_MyBatis_零基础到求职全套教程.html)** 已完整覆盖。
> - **企业级 Spring Boot 框架、安全鉴权、统一异常与项目实战** → 项目内 **[Spring Boot（49 课）](../springboot-zero-to-job/SpringBoot从零到求职完整教程.html)** 已完整覆盖。
> - **本课定位**：补齐两者之间最易缺失的底层原理桥——搞懂 **HTTP → Tomcat → Servlet → Filter → Cookie/Session → MVC → AJAX/CORS → 安全防线 → Spring MVC 映射本质**。版本、依赖坐标与 API 行为以 Tomcat / Jakarta EE / Spring 官方最新文档为准。

## 地基准备：工程目录、工具链与核心术语表

### 传统 Maven WAR 工程标准目录树

```text
javaweb-demo/
├── pom.xml                             # 声明 jakarta.servlet-api（scope=provided）与 Jackson
└── src/main/
    ├── java/com/example/web/
    │   ├── filter/
    │   │   ├── EncodingAndTraceFilter.java   # UTF-8 编码 + TraceId 注入
    │   │   └── AuthFilter.java               # 登录态拦截（返回 401）
    │   ├── listener/AppContextListener.java  # 启动/销毁资源钩子
    │   ├── servlet/ItemServlet.java          # HTTP 路由入口（相当于 Controller）
    │   ├── service/ItemService.java          # 业务规则与事务边界
    │   └── dao/ItemDao.java                  # 数据库访问（参数化 SQL）
    ├── resources/
    │   └── db.properties                     # 连接池模板（敏感密码改走环境变量）
    └── webapp/
        ├── index.html                        # 公开静态资源（浏览器可直接访问）
        └── WEB-INF/                          # 受保护目录（浏览器禁止直接 URL 访问）
            ├── web.xml                       # 部署描述符（Jakarta EE 5+/6+）
            ├── classes/                      # 编译后的字节码（打包生成）
            └── lib/                          # 运行依赖 Jar（打包生成）
```

### 主流开发工具、IDE 与抓包调试工具

| 工具 | 适用场景 | 推荐用法 |
| --- | --- | --- |
| **IntelliJ IDEA** | 编写 Servlet/Filter、配置 Tomcat 调试、单步跟踪调用栈 | 用断点观察 `FilterChain` → `service()` → `doGet()` 完整栈帧，勿用记事本编写代码 |
| **VS Code（Extension Pack for Java）** | 轻量阅读代码与编辑 XML/HTML/JS | 搭配 Maven 命令行编译调试 |
| **Apache Tomcat 10.1 / 11** | Servlet 容器（对应 `jakarta.servlet.*`） | 排障首看 `logs/catalina.out` 与 `logs/localhost.*.log` |
| **浏览器 DevTools / `curl -v` / Postman** | 观察原始 HTTP 状态码、请求头、`Set-Cookie` 与 302 跳转 | 接口报错先脱离前端页面用 `curl -i` 验证原始报文 |

### 核心术语对照表

| 术语 | 大白话定义 | 对应 Spring Boot 概念 |
| --- | --- | --- |
| **Servlet 容器（Tomcat）** | 负责监听端口、解析 HTTP 报文、管理线程并调度 Java 类 | 内嵌 Tomcat |
| **Servlet** | 接收 `HttpServletRequest` 并写出 `HttpServletResponse` 的处理器 | `@RestController` |
| **Filter** | 在请求进出 Servlet 前后执行的安检门链条 | `Filter`（位于 `DispatcherServlet` 之前） |
| **Listener** | 监听应用或会话生命周期事件的回调钩子 | `ApplicationListener` |
| **WAR 包** | 遵循 `webapp/ + WEB-INF/` 规范的 Web 归档包 | 可执行 Fat JAR |
| **Cookie / Session** | 浏览器保存的小键值 / 服务端保存的会话对象 | Spring Session / 无状态 JWT |

---

## 阶段一：HTTP 与 Tomcat 三端部署（第 1–6 课）

### 第 1 课：为什么学了 Spring Boot 还要懂一点 JavaWeb 底层？`【零基础必修】`

Spring Boot 自动配置了 `DispatcherServlet`、内嵌 Tomcat、过滤器与异常解析器。但底层 HTTP 协议与 Servlet 规范并未消失：线上出现 `405 Method Not Allowed`、POST 中文乱码、Cookie 跨站丢失、`Filter` 与 `Interceptor` 执行顺序错乱、或者上传文件引发路径穿越时，排查路径始终回到这一层。

```text
浏览器 / curl
     │  HTTP 报文 (TCP)
     ▼
  Tomcat（线程池 + HTTP 解析 + 路由匹配）
     │
     ▼
  Filter 链（编码 -> 日志/TraceId -> 跨域 -> 鉴权）
     │  chain.doFilter(req, resp)
     ▼
  Servlet（相当于 Controller，解析参数/JSON）
     │
     ▼
  Service（业务校验/事务）──► DAO（连接池 + 预编译 SQL）──► 数据库
```

**实操**：对照上方流程图，标注出「未登录拦截」和「数据库事务回滚」各自应当落在哪个节点。

### 第 2 课：HTTP 请求/响应全景（方法、状态码、请求头、Body）`【零基础必修】`

HTTP 是纯文本（HTTP/1.1）的无状态请求-响应协议。原始报文示例：

```http
POST /api/items HTTP/1.1
Host: localhost:8080
Content-Type: application/json; charset=UTF-8
Cookie: JSESSIONID=9F2A...

{"name":"键盘","price":299.00}
```

```http
HTTP/1.1 201 Created
Content-Type: application/json; charset=UTF-8
X-Trace-Id: a1b2c3d4e5f6

{"code":0,"msg":"ok","data":{"id":101}}
```

| 分类 | 常见值 | 语义与工程注意 |
| --- | --- | --- |
| 方法 | `GET` / `POST` / `PUT` / `DELETE` | `GET` 用于查询且应幂等，参数暴露在 URL；`POST` 提交新建；`PUT` 全量更新；`DELETE` 删除 |
| 成功/跳转 | `200` / `201` / `301` / `302` | `301` 永久重定向（浏览器会强缓存）；`302` 临时重定向 |
| 客户端错 | `400` / `401` / `403` / `404` / `405` | `401` 未认证（没登录）；`403` 已认证但无权限；`405` 方法不匹配 |
| 服务端错 | `500` / `502` / `503` | `500` 未捕获异常；`502` 反向代理连不上后端；`503` 过载/维护 |

> **安全提示**：密码、Token 与身份证号等敏感信息不得通过 `GET` 查询字符串（如 `?pwd=123`）传输，URL 会被浏览器历史、代理访问日志与 `Referer` 头记录。

**实操**：打开浏览器 DevTools → Network，刷新任意页面，观察一条请求的 Method、Status、Request Headers 与 Response Headers。

### 第 3 课：Windows / macOS / Linux 三端安装 Tomcat 与 `JAVA_HOME` `【零基础必修】`

Tomcat 10.1 / 11 遵循 Jakarta EE 规范，使用 **`jakarta.servlet.*`** 包名（Tomcat 9 及更早版本使用 `javax.servlet.*`）。具体支持的 JDK 下限以 Tomcat 官网文档为准。

- **Windows**：下载官方 `.zip` 解压至纯英文无空格路径（如 `D:\dev\tomcat10`）；配置用户环境变量 `JAVA_HOME` 指向 JDK 根目录；执行 `bin\startup.bat` 启动，`bin\shutdown.bat` 关闭。
- **macOS**：`brew install tomcat` 或解压官方 `.tar.gz`；进入目录执行 `chmod +x bin/*.sh && ./bin/startup.sh`。
- **Linux**：解压至 `/opt/tomcat`，在 `/etc/profile.d/java.sh` 或服务 unit 文件设置 `JAVA_HOME` 后运行 `./bin/startup.sh`。生产部署默认仅绑定内网或反向代理，避免直接暴露管理后台 `manager` 应用。

```xml
<!-- pom.xml 核心依赖（Tomcat 10+/11+ 必须用 jakarta 且 scope=provided） -->
<dependency>
    <groupId>jakarta.servlet</groupId>
    <artifactId>jakarta.servlet-api</artifactId>
    <version>6.0.0</version>
    <scope>provided</scope>
</dependency>
```

- **典型错误 vs 正确做法**：

| 典型错误 | 正确做法 |
| --- | --- |
| Tomcat 10+ 项目导入 `javax.servlet.*` | 统一改为 `jakarta.servlet.*` 并对齐 Spring Boot 3+ 生态 |
| 将 `jakarta.servlet-api` 设为默认 `compile` 打进 `WEB-INF/lib` | 设为 `<scope>provided</scope>`，防止与容器自带 API 冲突 |

**实操**：执行 `java -version` 与启动 Tomcat，访问 `http://localhost:8080` 验证端口监听状态。

### 第 4 课：WAR 包、目录结构与 `WEB-INF/web.xml` `【核心必学】`

`webapp/` 是 Web 应用根目录，Servlet 规范强制保护 `WEB-INF/`——浏览器直接请求 `/WEB-INF/web.xml` 或 `/WEB-INF/classes/...` 会被容器拒绝并返回 `404`。

```xml
<!-- src/main/webapp/WEB-INF/web.xml（Jakarta EE 6.0 最小示例） -->
<?xml version="1.0" encoding="UTF-8"?>
<web-app xmlns="https://jakarta.ee/xml/ns/jakartaee"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="https://jakarta.ee/xml/ns/jakartaee
                             https://jakarta.ee/xml/ns/jakartaee/web-app_6_0.xsd"
         version="6.0">
    <display-name>javaweb-demo</display-name>
    <session-config>
        <session-timeout>30</session-timeout>
        <cookie-config>
            <http-only>true</http-only>
        </cookie-config>
    </session-config>
</web-app>
```

**实操**：说明 `logo.png` 放在 `webapp/static/` 与误放在 `WEB-INF/static/` 时的访问结果差异。

### 第 5 课：Servlet 是什么？生命周期与单例线程安全铁律 `【核心必学】`

Servlet 生命周期由容器统一托管：`构造 → init()`（默认首次请求或启动时执行 1 次）→ `service()`（每个请求由工作线程池并发调用）→ `destroy()`（容器停机执行 1 次）。

> **线程安全铁律**：Tomcat 默认对每个 Servlet 类仅创建一个实例，由多个工作线程并发调用 `doGet`/`doPost`。类成员变量会被所有在线用户共享；保存当前登录用户或请求数据会导致跨用户数据泄露。

- **典型错误 vs 正确做法**：

| 典型错误 | 正确做法 |
| --- | --- |
| `private String currentUser;` 存在 Servlet 字段中 | 请求级状态一律放入方法局部变量、`request.setAttribute()` 或 `ThreadLocal`（`finally` 中清理） |
| 在 `doGet` 里向非线程安全 `HashMap` 并发写入 | 无状态设计；若确需进程内缓存，改用 `ConcurrentHashMap` |

**实操**：检查一段含类字段 `private int count = 0;` 的计数器 Servlet，解释高并发下 `count++` 为何丢失更新。

### 第 6 课：`HttpServletRequest` 与 `HttpServletResponse` 实战 `【核心必学】`

接收 JSON 并返回 JSON 的最小无状态 Servlet 示例（依赖 `jackson-databind`）：

```java
import com.fasterxml.jackson.databind.ObjectMapper;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.*;
import java.io.IOException;
import java.util.Map;

@WebServlet("/api/echo")
public class EchoServlet extends HttpServlet {
    // ObjectMapper 初始化完成后线程安全，可作为只读常量复用
    private static final ObjectMapper MAPPER = new ObjectMapper();

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws IOException {
        req.setCharacterEncoding("UTF-8");
        resp.setContentType("application/json;charset=UTF-8");

        @SuppressWarnings("unchecked")
        Map<String, Object> body = MAPPER.readValue(req.getInputStream(), Map.class);
        String clientIp = req.getRemoteAddr();
        Map<String, Object> result = Map.of("code", 0, "msg", "ok", "data", body, "ip", clientIp);
        MAPPER.writeValue(resp.getOutputStream(), result);
    }
}
```

- **常见踩坑**：`req.getInputStream()` 与 `req.getReader()` 只能读取**一次**；若某个日志 Filter 提前消费了输入流且未用 `HttpServletRequestWrapper` 缓存字节，Servlet 内读取将得到空流。

- **可重复读取 Body 的最小 Wrapper 思路**：

```java
public class CachedBodyRequest extends HttpServletRequestWrapper {
    private final byte[] body;

    public CachedBodyRequest(HttpServletRequest req) throws IOException {
        super(req);
        // 生产必须限制最大读取字节数，防止超大恶意请求撑爆堆内存
        this.body = req.getInputStream().readAllBytes();
    }

    @Override
    public ServletInputStream getInputStream() {
        ByteArrayInputStream bais = new ByteArrayInputStream(body);
        return new ServletInputStream() {
            @Override public int read() { return bais.read(); }
            @Override public boolean isFinished() { return bais.available() == 0; }
            @Override public boolean isReady() { return true; }
            @Override public void setReadListener(ReadListener l) {}
        };
    }
}
```

**实操**：用 `curl.exe -i -X POST http://localhost:8080/api/echo -H "Content-Type: application/json" -d "{\"msg\":\"你好\"}"` 测试响应头与中文输出。

---

## 阶段二：会话状态、过滤器与 MVC（第 7–13 课）

### 第 7 课：转发（Forward）vs 重定向（Redirect）`【核心必学】`

| 对比项 | 请求转发 `req.getRequestDispatcher(...).forward(...)` | 重定向 `resp.sendRedirect(...)` |
| --- | --- | --- |
| HTTP 请求次数 | 1 次（服务器内部移交） | 2 次（服务端先回 `302` + `Location`） |
| 浏览器地址栏 | 不变 | 变为目标 URL |
| 共享 `request` 域属性 | 共享 | 不共享（新请求） |
| 可否跳转外部站点 | 仅站内路径 | 支持任意外站 URL |
| 典型场景 | 服务端内部路由、视图渲染 | **PRG 模式**（POST 提交订单后 302 跳 GET 结果页，防 F5 重复提交） |

**实操**：画出用户提交表单 `POST /orders` 后若采用 `forward` 与采用 `sendRedirect` 时按下浏览器刷新键的差别。

### 第 8 课：Cookie（浏览器小纸条）与安全属性 `【核心必学】`

HTTP 无状态，服务端通过响应头 `Set-Cookie` 下发小段键值，浏览器后续匹配域名与路径时自动在 `Cookie` 请求头回传。

```http
Set-Cookie: sid=opaque_random_token; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=86400
```

| 属性 | 防护目标 | 风险提示 |
| --- | --- | --- |
| `HttpOnly` | 禁止前端 JS（`document.cookie`）读取 | 缺少此项时，一旦存在 XSS（跨站脚本攻击） 漏洞会话标识会被直接窃取 |
| `Secure` | 仅在 HTTPS 连接下传输 | 缺少此项时，明文 HTTP 请求会泄露会话凭据 |
| `SameSite=Lax/Strict` | 限制跨站请求携带 Cookie，缓解 CSRF（跨站请求伪造） | 跨域联调需配合 `None; Secure`，不得随意关闭防护 |
| `Max-Age` / `Expires` | 控制有效期 | 未设置时为会话级 Cookie，关闭浏览器失效 |

**实操**：在浏览器 DevTools → Application → Cookies 查看任意已登录网站的 `HttpOnly`、`Secure`、`SameSite` 属性配置。

### 第 9 课：Session（服务端储物柜）与分布式集群痛点 `【核心必学】`

Session 将用户状态保存在服务端内存，只把随机编号 `JSESSIONID` 写入浏览器 Cookie：

```text
单机模式：浏览器 (JSESSIONID=abc) ──► Tomcat 内存 Map["abc" -> User(42)]

多机痛点：浏览器 (JSESSIONID=abc) ──► 负载均衡 ──► 节点 B（内存中无 "abc" -> 被迫重新登录）

集群解法：节点 A / 节点 B ──► 共享 Redis（集中存 Session + TTL）  或  无状态签名 JWT
```

- **会话安全习惯**：用户登录成功后调用 `oldSession.invalidate()` 并创建新 Session（防止**会话固定攻击 Session Fixation**）；密码修改或登出时立即销毁服务端会话。

**实操**：对比“Redis 集中 Session”与“无状态 JWT”在“管理员立即踢人下线”这一需求上的实现难度差异。

### 第 10 课：Filter（过滤器）全链路拦截（编码、日志、登录校验）`【核心必学】`

Filter 采用责任链模式（洋葱模型），请求进入顺序与响应返回顺序相反：

```text
请求 ──► EncodingFilter(前) ──► AuthFilter(前) ──► Servlet
响应 ◄── EncodingFilter(后) ◄── AuthFilter(后) ◄──┘
```

- **登录拦截 `AuthFilter` 示例**：

```java
@WebFilter("/api/*")
public class AuthFilter implements Filter {
    @Override
    public void doFilter(ServletRequest sreq, ServletResponse sres, FilterChain chain)
            throws IOException, ServletException {
        HttpServletRequest req = (HttpServletRequest) sreq;
        HttpServletResponse resp = (HttpServletResponse) sres;

        if ("/api/login".equals(req.getServletPath())) {
            chain.doFilter(req, resp);
            return;
        }
        HttpSession session = req.getSession(false); // false：未登录时不主动创建空 Session
        if (session == null || session.getAttribute("userId") == null) {
            resp.setStatus(HttpServletResponse.SC_UNAUTHORIZED);
            resp.setContentType("application/json;charset=UTF-8");
            resp.getWriter().write("{\"code\":401,\"msg\":\"unauthorized\"}");
            return; // 终止链条，不再调用 chain.doFilter
        }
        chain.doFilter(req, resp);
    }
}
```

- **常见踩坑**：用 `@WebFilter` 注解注册多个 Filter 时执行顺序不保证可控；对顺序有严格要求（编码必须先于鉴权）时应在 `web.xml` 显式声明 `<filter-mapping>` 顺序。此外，**忘记调用 `chain.doFilter(req, resp)` 会导致请求静默卡断并返回空白页**。

**实操**：指出上面代码中 `req.getSession(false)` 若写成 `req.getSession()` 会带来什么内存浪费。

### 第 11 课：Listener（监听器）与应用生命周期 `【核心必学】`

Filter 拦截**请求**，Listener 监听**生命周期事件**。常见接口为 `ServletContextListener`（应用启动/关闭）与 `HttpSessionListener`（会话创建/销毁）。

```java
@WebListener
public class AppContextListener implements ServletContextListener {
    @Override
    public void contextInitialized(ServletContextEvent sce) {
        // 初始化全局只读配置或数据库连接池，存入 ServletContext
    }
    @Override
    public void contextDestroyed(ServletContextEvent sce) {
        // 停机时优雅关闭连接池、线程池，避免资源泄漏与重启报错
    }
}
```

**实操**：列举两个适合放入 `contextDestroyed()` 的清理动作。

### 第 12 课：JSP 历史地位与为什么现代企业已告别它 `【零基础必修】`

JSP（Jakarta Server Pages）允许在 HTML 中嵌入 Java 标签，运行期会被 Tomcat 翻译成 `.java` Servlet 文件再编译执行。现代新项目普遍采用前后端分离（前端 Vue/React/静态构建 + 后端 JSON REST API），原因包括：前后端职责解耦、支持多端（Web/App/小程序）共用同一套 API、易于静态资源 CDN 缓存。学习策略：**能读懂遗留老系统维护代码即可，无需深耗时间在复杂 JSP 标签库上**。

**实操**：对比“服务端模板直出 HTML”与“前后端分离返回 JSON”在 SEO 与多端复用方面的差异。

### 第 13 课：MVC 分层架构（Controller / Service / DAO）`【核心必学】`

| 层级 | 核心职责 | 禁止混入的内容 |
| --- | --- | --- |
| **Controller（Servlet）** | 解析 HTTP 参数/JSON、格式校验、调用 Service、封装响应码与 JSON | SQL 语句、多步业务事务逻辑 |
| **Service** | 业务规则判断、权限归属校验、事务边界协调、调用多个 DAO | `HttpServletRequest` / `HttpServletResponse` 对象 |
| **DAO / Mapper** | 执行参数化 SQL、结果集映射到实体对象 | HTTP 状态码、业务流程跳转 |

- **DAO 层参数化查询 + `try-with-resources` 完整示例**：

```java
public class ItemDao {
    private final DataSource dataSource;

    public ItemDao(DataSource dataSource) {
        this.dataSource = dataSource;
    }

    public Optional<Item> findByIdAndOwner(long itemId, long userId) throws SQLException {
        String sql = "SELECT id, name, price FROM items WHERE id = ? AND user_id = ?";
        try (Connection conn = dataSource.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql)) {
            ps.setLong(1, itemId);
            ps.setLong(2, userId); // 防 IDOR 越权：SQL 直接绑定归属用户
            try (ResultSet rs = ps.executeQuery()) {
                if (!rs.next()) return Optional.empty();
                return Optional.of(new Item(rs.getLong("id"), rs.getString("name"), rs.getBigDecimal("price")));
            }
        }
    }
}
```

- **Service 层手动事务边界示意（多步写操作同成同败）**：

```java
public void createOrderWithStockCheck(long userId, long itemId, int qty) throws SQLException {
    try (Connection conn = dataSource.getConnection()) {
        boolean prev = conn.getAutoCommit();
        conn.setAutoCommit(false);
        try {
            // 1. 原子扣减库存：UPDATE items SET stock = stock - ? WHERE id = ? AND stock >= ?
            // 2. 插入订单记录：INSERT INTO orders (...)
            conn.commit();
        } catch (Exception ex) {
            conn.rollback(); // 任一步失败立即回滚
            throw ex;
        } finally {
            conn.setAutoCommit(prev); // 归还连接池前恢复自动提交状态
        }
    }
}
```

**实操**：将「用户下单扣库存并写订单表」拆解到 Controller / Service / DAO 三层各自的方法签名中。

---

## 阶段三：前后端交互、安全与过渡 Spring Boot（第 14–22 课）

### 第 14 课：AJAX / Fetch 前后端异步通信与 JSON 交互 `【核心必学】`

前端使用 `fetch` 发送异步请求并按统一 JSON 协议解析（衔接 **[HTML/CSS/JS 前端底座](../html-css-js-foundation/HTML_CSS_JS_零基础到实战教程.html)**）：

```javascript
async function loadItems() {
  const res = await fetch("/api/items", { credentials: "same-origin" });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const payload = await res.json(); // 约定 { code: 0, msg: "ok", data: [...] }
  if (payload.code !== 0) throw new Error(payload.msg);
  return payload.data;
}
```

**实操**：写出 `POST /api/items` 返回成功与参数校验失败（`400`）两组标准 JSON 报文。

### 第 15 课：跨域（CORS）真相与 3 种正规解法 `【核心必学】`

同源策略比较三要素：**`协议 + 域名 + 端口`**（例如 `http://localhost:5173` 与 `http://localhost:8080` 端口不同即跨域）。**CORS（跨域资源共享） 是浏览器拦截响应的安全策略，请求可能早已到达后端并执行了写入**。

- **带白名单的 CORS Filter 示例**：

```java
String origin = req.getHeader("Origin");
List<String> allowList = List.of("http://localhost:5173", "https://app.example.com");
if (origin != null && allowList.contains(origin)) {
    resp.setHeader("Access-Control-Allow-Origin", origin);
    resp.setHeader("Vary", "Origin");
    resp.setHeader("Access-Control-Allow-Credentials", "true");
    resp.setHeader("Access-Control-Allow-Methods", "GET,POST,PUT,DELETE,OPTIONS");
    resp.setHeader("Access-Control-Allow-Headers", "Content-Type,Authorization");
}
if ("OPTIONS".equalsIgnoreCase(req.getMethod())) {
    resp.setStatus(HttpServletResponse.SC_NO_CONTENT); // 预检请求直接放行
    return;
}
```

> **安全红线**：响应携带 `Access-Control-Allow-Credentials: true` 时，不得将 `Access-Control-Allow-Origin` 设为通配符 `*`，也不得无校验直接反射请求头中的任意 `Origin`。

**工程 3 种解法**：① 后端白名单 Filter；② 开发期 Vite/Webpack devServer 代理；③ 生产期 Nginx 同域反向代理（最推荐）。

**实操**：判断 `https://a.example.com` 与 `http://a.example.com`、`https://a.example.com:8443` 是否同源。

### 第 16 课：文件上传与下载（`Multipart` 安全红线）`【核心必学】`

`@MultipartConfig(maxFileSize = 5 * 1024 * 1024, maxRequestSize = 10 * 1024 * 1024)` 开启文件上传解析后，存储环节必须落实 4 项防护：

1. **限制文件大小**：防止恶意大文件打满磁盘与内存。
2. **白名单校验后缀与真实文件头（Magic Number）**：不轻信请求头 `Content-Type` 或原始后缀。
3. **UUID 随机重命名 + 规范化路径核验**：用户传入 `../../etc/passwd` 或 `shell.jsp` 会造成路径穿越与任意代码执行；用 `UUID.randomUUID() + ".png"` 保存，并用 `targetPath.toRealPath()` 确认仍在指定存储目录内。
4. **存储目录与执行隔离**：放到 `webapp/` 之外的专用目录，关闭脚本解析；下载接口强制输出 `Content-Disposition: attachment` 与 `X-Content-Type-Options: nosniff`。

- **安全上传 Servlet 关键代码骨架**：

```java
@WebServlet("/api/upload")
@MultipartConfig(fileSizeThreshold = 1024 * 1024, maxFileSize = 5L * 1024 * 1024, maxRequestSize = 6L * 1024 * 1024)
public class UploadServlet extends HttpServlet {
    private static final Path BASE_DIR = Path.of("/var/app/uploads").toAbsolutePath().normalize();
    private static final Set<String> ALLOW_EXT = Set.of(".png", ".jpg", ".jpeg");

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws IOException, ServletException {
        Part part = req.getPart("file");
        String orig = part.getSubmittedFileName();
        String safeName = orig == null ? "" : Path.of(orig).getFileName().toString().toLowerCase();
        String ext = safeName.contains(".") ? safeName.substring(safeName.lastIndexOf('.')) : "";
        if (!ALLOW_EXT.contains(ext)) {
            resp.sendError(HttpServletResponse.SC_BAD_REQUEST, "unsupported file type");
            return;
        }
        // 读取前 4 字节校验 PNG/JPEG 文件头魔数（执行完整校验），再用 UUID 重命名保存
        Path target = BASE_DIR.resolve(UUID.randomUUID() + ext).normalize();
        if (!target.startsWith(BASE_DIR)) {
            resp.sendError(HttpServletResponse.SC_FORBIDDEN, "invalid path");
            return;
        }
        try (InputStream in = part.getInputStream()) {
            Files.copy(in, target);
        }
        resp.setContentType("application/json;charset=UTF-8");
        resp.getWriter().write("{\"code\":0,\"msg\":\"ok\"}");
    }
}
```

**实操**：写出 `Path safe = baseDir.resolve(uuidName).normalize(); if (!safe.startsWith(baseDir)) throw ...;` 的防御检查。

### 第 17 课：Web 四大安全必修（SQL 注入 / XSS / CSRF / 越权）`【核心必学】`

| 漏洞类型 | 典型错误写法 | 正确防御写法 |
| --- | --- | --- |
| **SQL 注入** | `"SELECT * FROM user WHERE name='" + name + "'"` | `PreparedStatement` 占位符 `?` / MyBatis `#{name}` |
| **XSS（跨站脚本）** | 前端 `div.innerHTML = userBio;` | 使用 `textContent` / 框架默认转义；富文本先经严格净化库 |
| **CSRF（跨站伪造）** | 仅靠无 `SameSite` 的 Cookie 鉴权写操作 | 设 `SameSite=Lax/Strict`、校验 CSRF Token 或用 Header Bearer Token |
| **IDOR（越权）** | `SELECT * FROM order WHERE id = ?` | `SELECT * FROM order WHERE id = ? AND user_id = ?`（绑定当前登录主体） |

**实操**：排查一份包含删除接口 `DELETE /api/notes?id=12` 的代码，列出只校验登录未校验归属的风险。

### 第 18 课：连接池（HikariCP / Druid）与优雅关闭 `【核心必学】`

每次请求现场新建 TCP 三次握手与数据库认证连接会耗费数十毫秒，高并发下迅速耗尽数据库连接上限。连接池在应用启动时预建连接、借用归还并执行健康探测：

```properties
# 示例参数（按实际并发与数据库 max_connections 压测调整）
jdbcUrl=jdbc:mysql://127.0.0.1:3306/app?useSSL=true&serverTimezone=Asia/Shanghai
maximumPoolSize=20
minimumIdle=5
connectionTimeout=3000
idleTimeout=600000
# 密码通过环境变量 DB_PASSWORD 读取，严禁提交到仓库
```

- **铁律**：连接、Statement、ResultSet 一律包裹在 `try-with-resources` 中，确保异常路径也能及时归还连接，防止连接池泄漏耗尽导致全站卡死。

**实操**：解释为什么 `maximumPoolSize` 并非越大越好（结合数据库 CPU 上下文切换与锁竞争）。

### 第 19 课：从原生 Servlet 手搓 mini-MVC 到看懂 Spring MVC `【进阶精通】`

Spring MVC 的本质是**前控制器模式（Front Controller）**：由一个中心 `DispatcherServlet` 统一接管所有请求，再根据 URL 与注解分派给普通方法。

```java
// 极简 mini-DispatcherServlet 骨架（仅展示核心派发思想）
@WebServlet("/app/*")
public class MiniDispatcherServlet extends HttpServlet {
    private final Map<String, Method> routes = new HashMap<>();
    private final Map<String, Object> controllers = new HashMap<>();

    @Override
    protected void service(HttpServletRequest req, HttpServletResponse resp) throws IOException {
        String path = req.getPathInfo();
        Method handler = routes.get(req.getMethod() + " " + path);
        if (handler == null) {
            resp.setStatus(HttpServletResponse.SC_NOT_FOUND);
            return;
        }
        // 反射调用对应 Controller 方法 -> 将返回值通过 Jackson 序列化写入 resp
    }
}
```

理解了这层结构，再看 **[Spring Boot（49 课）](../springboot-zero-to-job/SpringBoot从零到求职完整教程.html)** 中的 `@RestController`、`@GetMapping`、`HandlerInterceptor` 与全局 `@RestControllerAdvice` 便一目了然。

**实操**：对照说明 `Filter`（Servlet 规范，拦所有静态与动态请求）与 `HandlerInterceptor`（Spring MVC 规范，可拿到目标 Controller 方法信息）的差异。

### 第 20 课：三端打包 WAR 部署 Tomcat vs Spring Boot 内嵌 Jar `【核心必学】`

| 维度 | 传统 `WAR` + 外置 Tomcat | 现代 `Fat JAR` + 内嵌 Tomcat |
| --- | --- | --- |
| 部署方式 | 复制 `.war` 到 Tomcat `webapps/`，多应用共享容器 | `java -jar app.jar` 单进程独立运行，契合容器/Docker |
| 依赖冲突 | 共享容器 `lib/` 易引发版本冲突 | 各服务依赖独立隔离 |
| 内存与运维 | 单 Tomcat 宿多个小应用省基础内存 | 微服务弹性伸缩、灰度回滚简单 |

**实操**：编写两条分别适用于本地调试和容器构建的部署步骤清单。

- **Tomcat `conf/server.xml` 常见生产关注项（参数以 Tomcat 官方文档为准）**：

| 配置项 | 常见建议 | 说明 |
| --- | --- | --- |
| `<Connector port="8080" address="127.0.0.1">` | 前置 Nginx 反代时仅绑定回环 | 防止绕过网关直连 Tomcat 端口 |
| `maxThreads` / `acceptCount` | 结合压测与下游数据库池容量设定 | 线程过多增加上下文切换，反而拉高尾延迟 |
| `server=" "`（或移除默认报错版本页） | 减少暴露容器精确版本号 | `ErrorReportValve showServerInfo="false"` |
| `connectionTimeout="20000"` | 按业务超时预算收敛 | 避免慢连接长时间霸占工作线程 |

### 第 21 课：JavaWeb 高频面试题速查 `【求职考证】`

1. `GET` 与 `POST` 语义、幂等性、缓存与安全边界（注：HTTP 协议未限制 URL 长度，限制来自浏览器与反向代理）。
2. `Forward` 与 `Redirect` 的请求次数、地址栏变化、作用域与 PRG 模式。
3. `Cookie`、`Session` 与 `JWT` 的存储位置、扩展性、吊销难度与安全属性。
4. Servlet 生命周期及为何必须保持无状态单例。
5. `Filter` 与 `Interceptor` 的所属规范、触发时机与能力差异。
6. `javax.servlet` 与 `jakarta.servlet` 命名空间迁移背景（Tomcat 9 vs 10+）。
7. CORS 预检请求 `OPTIONS` 的触发条件与 `Allow-Credentials` 限制。
8. SQL 注入、XSS、CSRF、越权、文件上传路径穿越的成因与修复方案。

**实操**：不看笔记默写以上第 3、4、7 题的核心要点关键词。

### 第 22 课：无缝衔接路线：接下来直通哪 3 门课？`【求职考证】`

1. Java 语言与持久层未通关 → **[Java 与 MyBatis（100 课）](../java-mybatis-handbook/Java_MyBatis_零基础到求职全套教程.html)**；
2. 补齐依赖与构建工程化 → **[Git / Maven / Gradle（22 课）](../maven-gradle-build-course/Maven与Gradle构建工具实战_Java与Kotlin教程.html)**；
3. 进入现代企业项目与高并发 → **[Spring Boot（49 课）](../springboot-zero-to-job/SpringBoot从零到求职完整教程.html)** + **[MySQL](../mysql-zero-to-job/MySQL零基础到精通完整教程.html)** + **[Redis](../redis-zero-to-job/Redis与后端开发零基础到精通完整教程（全68课）.html)**。

**实操**：对照当前薄弱环节，明确下一阶段主攻的 1 门课与 1 个小项目目标。

---

## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A：原生 JavaWeb 与 Spring Boot 概念对照表

| 原生 JavaWeb | Spring Boot / Spring MVC | 作用 |
| :--- | :--- | :--- |
| `HttpServlet` | `@RestController` | 处理 HTTP 请求 |
| `@WebServlet("/a")` | `@GetMapping("/a")` | 路由映射 |
| `Filter` | `Filter` + `HandlerInterceptor` | 拦截日志、编码与鉴权 |
| `web.xml` | `application.yml` / 自动装配 | 配置与启停 |
| `WAR` + 外置 Tomcat | Fat `JAR` + 内嵌 Tomcat | 打包运行 |

#### 附录 B：三端 Tomcat 排障急救表

| 问题现象 | 常见原因 | 排查与解决 |
| :--- | :--- | :--- |
| `ClassNotFoundException: javax.servlet.*` | Tomcat 10+ 切换至 Jakarta 命名空间 | 全部改导 `jakarta.servlet.*` 并核对 `pom.xml` |
| `Address already in use: 8080` | 旧 Tomcat 进程未退出或端口冲突 | 运行 `shutdown.bat`/`.sh`、排查 PID 或改 `conf/server.xml` 端口 |
| 静态资源或接口报 `404` | 部署上下文路径（Context Path）不匹配 | 检查访问 URL 是否遗漏 `/项目名` 或路由映射错拼 |
| `POST` 中文变 `???` 或乱码 | 请求/响应/控制台编码不一致 | 最前置 Filter 设 `UTF-8`，检查 `Content-Type` 字符集与终端编码 |
| 页面空白且无报错 | Filter 漏调 `chain.doFilter()` 或异常被空 `catch` 吞掉 | 逐个检查 Filter 分支路径与 `logs/catalina.out` |
| `403` / 跨域拦截 | CORS 响应头缺失、预检 `OPTIONS` 被 AuthFilter 拦截 | AuthFilter 放行 `OPTIONS`，生产用 Nginx 同域反代 |

### 附录 C：无状态 UTF-8 编码 + TraceId Filter 最小模板

```java
import jakarta.servlet.*;
import jakarta.servlet.annotation.WebFilter;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.util.UUID;

// 规范：Filter 与 Servlet 实例严禁保存请求级可变字段（多线程共享会导致串号）
@WebFilter("/*")
public class EncodingAndTraceFilter implements Filter {
    @Override
    public void doFilter(ServletRequest req, ServletResponse res, FilterChain chain)
            throws IOException, ServletException {
        req.setCharacterEncoding("UTF-8");
        res.setCharacterEncoding("UTF-8");
        String traceId = UUID.randomUUID().toString().replace("-", "").substring(0, 12);
        if (res instanceof HttpServletResponse httpRes) {
            httpRes.setHeader("X-Trace-Id", traceId);
        }
        chain.doFilter(req, res); // 遗漏此行会阻断后续全部 Filter 与 Servlet
    }
}
```

#### R3 定向补强 · java-web-servlet-course

##### 反适用边界：什么时候不要用
Servlet 实例通常由容器共享，不能把一个请求的用户名写进成员变量；改用请求参数、方法局部变量或明确无状态组件。过滤器适合认证、字符集与统一响应头的横切处理，业务分支不应全塞进 `Filter`。请求体先读一次后没有保留，后续解析只能得到空内容；包装器要限制读取长度，避免恶意大包进入内存。只用一次 JSON 接口的页面不必引入完整 MVC，现代 Spring Web 可使用函数式端点。`sendRedirect` 与 `forward` 不是样式差别：前者让浏览器发新请求、地址栏改变，后者留在服务端传递请求属性；需要 POST 后的幂等结果就用重定向并核对会话消息。

##### 闭卷自测：容器与请求边界
<details class="qa-box">
<summary>1. 为什么单例 Servlet 的 `request` 字段会串用户？</summary>
<p>多个容器线程共用同一实例，字段被并发覆盖。请求对象属于单次处理，必须作为参数传入方法。</p>
</details>
<details class="qa-box">
<summary>2. `doGet` 已向响应写内容，再 `sendRedirect` 会怎样？</summary>
<p>提交响应后不能再改状态与头，可能抛 `IllegalStateException`。应在写正文前决定转发或重定向，并立即返回。</p>
</details>
<details class="qa-box">
<summary>3. 会话超时与注销有什么区别？</summary>
<p>超时由容器清理且客户端旧 ID 失效；主动注销应让服务端会话失效并清理应用保存的关联状态，按策略删受控 Cookie。仅让前端忘掉令牌不等于服务端注销。</p>
</details>

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点

1. 学习 Servlet 的价值在于看清 **Filter 链、Cookie/Session、请求转发 Forward vs 重定向 Redirect（302）** 的完整 HTTP 边界，日后面对 Spring MVC 异常可直达根因。
2. 中文乱码基本源于请求/响应编码不一致：在最前置 Filter 统一设 `UTF-8`，同时核查数据库 `utf8mb4` 与终端编码。
3. Jakarta EE 9+ 包名已由 `javax.servlet.*` 迁至 `jakarta.servlet.*`，混合老依赖包会触发 `ClassNotFoundException` 或 `NoClassDefFoundError`。

### 二、常见问题与排查顺序

> 典型问题：Servlet 类字段保存用户状态造成高并发串号、POST 中文乱码、Filter 遗漏 `chain.doFilter()` 引发白屏、鉴权 Filter 拦截了 CORS `OPTIONS` 预检请求。排查顺序：① 清理 Servlet/Filter 可变成员字段；② 核验前置 Filter 的编码与放行分支；③ 对照 `catalina.out` 异常首行与 `curl -i` 原始响应头定位层级。

### 三、随身工具箱与组合用法

- **Apache Tomcat**：核心日志必看 `logs/catalina.out` 与 `logs/localhost.*.log`
- **`curl -i` / Postman**：脱离前端直看原始 HTTP 状态码、`Set-Cookie` 与 `Location`
- **IntelliJ IDEA**：单步跟踪 `FilterChain` → `DispatcherServlet` → Controller 调用栈

> **组合用法口诀**：浏览器 DevTools Network 抓原报文 → 用 `curl -v` 单独复现接口与 Cookie/Header → 查看 Tomcat `catalina.out` 异常栈首行定位根因。


### 精通级毕业验收项目与交付标准（JavaWeb 原生底层教程（Tomcat / Servlet / MVC））

- **综合实战任务**：构建一条可追溯的企业级业务链路（分层清晰、事务边界明确、异常补偿与审计日志）。要求用大白话准确解释本课核心概念并能独立演示。
- **安全与边界红线**：关键依赖版本与配置外置，留存回滚与降级开关。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 能画出调用与事务边界，模拟下游超时仍保证账/状态一致 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 把事务包住远程 HTTP 调用导致长锁拖垮连接池 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
