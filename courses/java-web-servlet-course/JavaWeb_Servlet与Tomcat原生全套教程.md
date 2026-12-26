# JavaWeb 原生底层与工程衔接完整教程（Win / macOS / Linux 三端）

> **官方下载、环境安装与权威文档直链**（适配基线：`JDK 17/21 · Tomcat 10+` · 核验 `2026-12`）：[Eclipse Temurin JDK](https://adoptium.net/) · [Apache Tomcat 官网](https://tomcat.apache.org/) · [IntelliJ IDEA 官网](https://www.jetbrains.com/idea/download/) · [Apache Maven 官网](https://maven.apache.org/download.cgi)  
> *安全提示：一律从上方 `https://` 官网或官方 GitHub Releases 下载，拒绝第三方高速下载站与破解包；安装路径避免中文与空格，版本参数以官方最新文档为准。*

> **先看项目查重说明（不重复造轮子！）**：
> - **Java 核心语法 + OOP + 集合并发 + JVM + JDBC + MyBatis + 三端 JDK** → 项目内 **[Java 与 MyBatis（100 课）](../java-mybatis-handbook/Java_MyBatis_零基础到求职全套教程.html)** **已经完整覆盖**！
> - **企业级 Spring Boot 框架、安全鉴权、统一异常与项目实战** → 项目内 **[Spring Boot（49 课）](../springboot-zero-to-job/SpringBoot从零到求职完整教程.html)** **已经完整覆盖**！
> - **本课补齐中间那块最容易缺失的“原理解剖桥”**：搞懂 **HTTP → Tomcat → Servlet → Filter → Cookie/Session → MVC → AJAX → 为什么 Spring Boot 能省那么多事！**

## 阶段一：HTTP 与 Tomcat 三端部署（第 1–6 课）

### 第 1 课：为什么学了 Spring Boot 还要懂一点 JavaWeb 底层？`【零基础必修】`
用“自动驾驶”比喻：Spring Boot 像自动驾驶汽车，帮你在底层自动配好了 `DispatcherServlet`、内置 Tomcat、拦截器、过滤器。不懂原生的后果是——一旦线上报 `405 Method Not Allowed`、中文乱码、Cookie 跨站丢了、`Filter` 和 `Interceptor` 执行顺序乱了，你只能干瞪眼。

**5 分钟练习**：画一条请求链：`浏览器 → HTTP → Tomcat → Filter → Servlet → Service → DAO → 数据库`。
<details>
<summary>自测：Spring Boot 的 `DispatcherServlet` 本质上是什么？</summary>
一个继承自原生 `HttpServlet` 的超级“总前台分发员”。
</details>
### 第 2 课：HTTP 请求/响应全景（方法、状态码、请求头、Body）`【零基础必修】`
记住高频 4 方法：`GET`（查，幂等）、`POST`（增/提交）、`PUT`（全量改）、`DELETE`（删）。高频状态码：`200` 成功、`301/302` 重定向、`400` 参数错、`401` 未登录、`403` 无权限、`404` 找不到、`405` 方法不对、`500` 服务端炸了。

> ⚠️ **常见坑**：敏感密码绝不能用 `GET` 拼在 URL `?pwd=123` 里！会被浏览器历史、Nginx 日志全盘记录。

**5 分钟练习**：打开浏览器 F12 → Network，刷新任意网页查看一条请求的 Status、Method 与 Headers。
<details>
<summary>自测：`401` 和 `403` 有什么本质区别？</summary>
`401` 是“你是谁？请先登录”；`403` 是“我知道你是谁，但你没权碰这个资源”。
</details>
### 第 3 课：Windows / macOS / Linux 三端安装 Tomcat 与 `JAVA_HOME``【零基础必修】`
Tomcat 是“接待 HTTP 并转交给 Java 类处理的服务员”。选 **Tomcat 10.1 / 11（对应 Jakarta EE `jakarta.servlet.*` 包名）**！
- **Windows**：下载官网 `.zip` 解压到纯英文无空格路径（如 `D:\dev\tomcat10`）；设环境变量 `JAVA_HOME`；启动 `bin\startup.bat`。
- **macOS**：`brew install tomcat` 或解压 `.tar.gz`；执行 `chmod +x bin/*.sh` 后运行 `./bin/startup.sh`。
- **Linux**：解压到 `/opt/tomcat`，配 `JAVA_HOME`，`./bin/startup.sh`（注意 `8080` 端口防火墙放行）。

> ⚠️ **致命大坑（老教程重灾区）**：Tomcat 9 用的是 `javax.servlet.*`；Tomcat 10/11 和 Spring Boot 3+ 全部切到了 **`jakarta.servlet.*`**！包名导错一运行就 `ClassNotFoundException`！

**5 分钟练习**：确认本地 `JAVA_HOME` 指向正确 JDK，访问 `http://localhost:8080` 看到小猫欢迎页（或报错页排查原因）。
<details>
<summary>自测：Windows 控制台跑 Tomcat 日志中文变乱码怎么办？</summary>
检查 `conf/logging.properties` 与终端代码页（UTF-8 `chcp 65001`）。
</details>
### 第 4 课：WAR 包、目录结构与 `WEB-INF/web.xml``【核心必学】`
JavaWeb 规范目录：`webapp/` 下放静态 HTML/CSS，而 **`WEB-INF/` 目录是保险柜**（浏览器不能直接 URL 访问里面任何文件！），存放 `web.xml`、`classes/` 与 `lib/`。

**5 分钟练习**：说出 `WEB-INF/` 为什么不能放公开图片 `logo.png`。
<details>
<summary>自测：直接访问 `http://localhost:8080/app/WEB-INF/web.xml` 会返回什么？</summary>
`404`（容器强制保护 `WEB-INF` 禁止外部直访）。
</details>
### 第 5 课：Servlet 是什么？生命周期与单例线程安全铁律`【核心必学】`
继承 `HttpServlet`，重写 `doGet`/`doPost` 并贴 `@WebServlet("/hello")`。生命周期：`init()`（只跑 1 次）→ `service()`（每个请求都跑）→ `destroy()`（停机跑 1 次）。

> ⚠️ **史上最经典 JavaWeb 炸雷**：**Tomcat 默认对每个 Servlet 只建 1 个实例（单例多线程共享）！** 如果你在 Servlet 类里写成员字段 `private String currentUser;`，A 和 B 同时访问就会**串号泄露彼此隐私**！业务变量一律放方法局部变量里！

**5 分钟练习**：解释为什么 `Servlet` 里不能用成员变量存当前登录用户。
<details>
<summary>自测：`init()` 和 `doGet()` 分别执行几次？</summary>
`init()` 默认只执行 1 次；每来一次 GET 请求 `doGet()` 就执行 1 次。
</details>
### 第 6 课：`HttpServletRequest` 与 `HttpServletResponse` 实战`【核心必学】`
掌握获取参数（`getParameter` / 读取 JSON Body 流）、获取请求头、设置响应类型 **`resp.setContentType("application/json;charset=UTF-8")`** 和输出中文。

**5 分钟练习**：画出读取 JSON 请求体并用 Jackson/Gson 转成 Java 对象的 3 步流程。
<details>
<summary>自测：响应返回中文乱码时最该先检查哪一行代码？</summary>
在获取 Writer **之前**调用 `resp.setContentType("text/html;charset=UTF-8")`（或 `application/json;charset=UTF-8`）。
</details>
## 阶段二：会话状态、过滤器与 MVC（第 7–13 课）

### 第 7 课：转发（Forward）vs 重定向（Redirect）`【核心必学】`
- **请求转发 `forward`**：餐厅里前台内部把菜单递给后厨——**1 次请求**、地址栏不变、共享 `request` 域数据、只能跳站内；
- **重定向 `sendRedirect`**：前台告诉客人“请去隔壁窗口重新排队”——**2 次请求**、地址栏改变、可跳外站（防表单重复提交神器 PRG 模式！）。

**5 分钟练习**：用“提交订单成功后防按 F5 重复扣款”说明该选转发还是重定向。
<details>
<summary>自测：哪种跳转会保留原本存在 `request.setAttribute(...)` 里的参数？</summary>
请求转发（Forward）。
</details>
### 第 8 课：Cookie（浏览器小纸条）与安全属性`【核心必学】`
HTTP 天生失忆。Cookie 是服务器发给浏览器的小纸条，下次请求自动带上。**安全三属性必会**：`HttpOnly`（防 JS XSS 窃取）、`Secure`（仅 HTTPS 传）、`SameSite=Lax/Strict`（防 CSRF 跨站伪造）。

**5 分钟练习**：在浏览器 F12 → Application → Cookies 查看任意网站的 `HttpOnly` 与 `SameSite` 勾选状态。
<details>
<summary>自测：给登录凭证 Cookie 加上 `HttpOnly` 属性主要是防什么攻击？</summary>
防止 XSS 恶意脚本通过 `document.cookie` 偷走登录态。
</details>
### 第 9 课：Session（服务端储物柜）与分布式集群痛点`【核心必学】`
Session 把隐私数据存在服务器内存，只把一把钥匙编号 `JSESSIONID` 放到浏览器 Cookie 里。**痛点**：多台服务器做负载均衡时，A 机器存了 Session，下次请求落到 B 机器就不认识了！解法：**Redis 集中存 Session** 或无状态 **JWT**（见现有 Redis 与 Spring Boot 课）。

**5 分钟练习**：画一张“浏览器带 `JSESSIONID` → 查服务器 Session → 识别登录用户”的图。
<details>
<summary>自测：用户关掉浏览器但没清服务器内存，Session 会立刻消失吗？</summary>
不会，需等待超时过期（默认常见 30 分钟）或代码显式调用 `session.invalidate()`。
</details>
### 第 10 课：Filter（过滤器）全链路拦截（编码、日志、登录校验）`【核心必学】`
Filter 像大楼门口的连续安检门：请求进 Servlet 前先过 `Filter 1 → Filter 2`；响应出来时倒着再过 `Filter 2 → Filter 1`！**关键行**：放行必须调用 **`chain.doFilter(req, resp)`**，忘了写页面永远一片白！

**5 分钟练习**：画出未登录请求访问 `/api/profile` 时被 AuthFilter 直接返回 `401` 的分支。
<details>
<summary>自测：`Filter` 中如果不调用 `chain.doFilter`，后面的 Servlet 还会执行吗？</summary>
不会，请求直接在该过滤器被拦截返回。
</details>
### 第 11 课：Listener（监听器）与应用生命周期`【核心必学】`
监听应用启动/销毁（`ServletContextListener`）、Session 创建/销毁（统计在线人数等），是初始化全局配置或优雅清理资源的钩子。

**5 分钟练习**：区分 `Filter`（拦请求）和 `Listener`（听事件）各自职责。
<details>
<summary>自测：想在 Web 应用启动完毕时初始化一份只读字典缓存，适合用哪个监听器？</summary>
`ServletContextListener` 的 `contextInitialized` 方法。
</details>
### 第 12 课：JSP 历史地位与为什么现代企业已告别它`【零基础必修】`
老教程爱教 20 课 JSP + JSTL + EL 表达式。诚实告诉你：**今天的互联网新项目 95%+ 都是前后端分离（Vue/React + JSON API），JSP 只需“能看懂老系统维护代码、知道它本质会被 Tomcat 编译成 Servlet”即可，绝不要把宝贵时间全耗在 JSP 语法上！**

**5 分钟练习**：对比“服务端拼 HTML（JSP）”和“前后端分离返回 JSON”各自适合什么场景。
<details>
<summary>自测：JSP 文件第一次被访问时，Tomcat 底层把它转成了什么？</summary>
一个 Java Servlet 源码并编译执行。
</details>
### 第 13 课：MVC 分层架构（Controller / Service / DAO）`【核心必学】`
- **Controller（Servlet）**：收参数、校验、调 Service、回 JSON；
- **Service**：核心业务规则与事务边界；
- **DAO / Mapper（MyBatis）**：专心读写数据库。
绝不要把 SQL 写进 Servlet，也绝不要把 HTTP `HttpServletResponse` 塞进 DAO！

**5 分钟练习**：把“用户下单扣库存”拆进 Controller / Service / DAO 三层各自的职责里。
<details>
<summary>自测：把 `try/catch` 数据库事务控制放在三层中的哪一层最合理？</summary>
Service 业务逻辑层（因为一个业务可能包含多次跨表 DAO 操作）。
</details>
## 阶段三：前后端交互、安全与过渡 Spring Boot（第 14–22 课）

### 第 14 课：AJAX / Fetch 前后端异步通信与 JSON 交互`【核心必学】`
现代网页不再整页刷新，而是用 JS `fetch('/api/items')` 偷偷向 Servlet 要 JSON 数据再局部更新页面（衔接 **[HTML/CSS/JS 前端底座](../html-css-js-foundation/HTML_CSS_JS_零基础到实战教程.html)**）。

**5 分钟练习**：写一段接收 `POST` JSON 的返回体规范：`{ "code": 0, "msg": "ok", "data": ... }`。
<details>
<summary>自测：前端用 `fetch` 传 JSON 时请求头应该设置什么？</summary>
`Content-Type: application/json`。
</details>
### 第 15 课：跨域（CORS）真相与 3 种正规解法`【核心必学】`
浏览器同源策略规定：`协议 + 域名 + 端口` 任一不同就算跨域（例如 `localhost:5173` 调 `localhost:8080`）。**注意：CORS 是浏览器拦的，不是后端没收到！** 解法：① 后端 Filter 正确回 `Access-Control-Allow-Origin` 与预检 `OPTIONS`；② 开发期 Vite 代理；③ 生产期 Nginx 同域反代。

> ⚠️ **安全红线**：允许携带 Cookie（`Allow-Credentials: true`）时，绝不能把 `Allow-Origin` 设成通配符 `*`！

**5 分钟练习**：判断 `http://localhost:8080` 与 `http://localhost:5173` 是否同源。
<details>
<summary>自测：用 `curl` 或 Postman 调同一个后端接口为什么从来不报跨域错？</summary>
同源策略是**浏览器**保护用户的安全机制，非浏览器工具不强制拦截。
</details>
### 第 16 课：文件上传与下载（`Multipart` 安全红线）`【核心必学】`
上传文件必须做到 4 防：① 限制大小；② 校验扩展名与真实文件头 MIME；③ **用 UUID 随机重命名**（防 `../../` 路径穿越覆盖系统文件！）；④ 存到非可执行静态目录并关闭脚本解析。

**5 分钟练习**：解释为什么直接用用户传上来的文件名 `req.getPart().getSubmittedFileName()` 保存非常危险。
<details>
<summary>自测：恶意文件名 `../../etc/passwd` 属于什么漏洞？</summary>
路径穿越（Path Traversal）漏洞。
</details>
### 第 17 课：Web 四大安全必修（SQL 注入 / XSS / CSRF / 越权）`【核心必学】`
- **SQL 注入**：用预编译 `?` / MyBatis `#{}`（禁用 `${}` 拼用户输入）；
- **XSS**：前端渲染用户内容优先转义文本（别无脑 `innerHTML`）；
- **CSRF**：`SameSite` Cookie 或 Header 传递 Bearer Token；
- **越权（IDOR）**：后端查数据时必带 `AND user_id = ?` 校验归属。

**5 分钟练习**：自查自己写过的 Demo 接口有没有哪一处只校验了“已登录”没校验“资源是不是他的”。
<details>
<summary>自测：MyBatis 里 `#{id}` 和 `${id}` 哪个防 SQL 注入？</summary>
`#{id}`（预编译占位符）；`${id}` 是直接字符串拼接，有极高注入风险。
</details>
### 第 18 课：连接池（HikariCP / Druid）与优雅关闭`【核心必学】`
每次请求现建 TCP+MySQL 认证连接要几十毫秒，并发一高就崩。**数据库连接池**就像车队提前发动好 20 辆车随时待命，用完归还！

**5 分钟练习**：对比“每次 `DriverManager.getConnection`”与连接池复用的差别。
<details>
<summary>自测：用完从连接池借出的连接调用 `conn.close()` 时发生了什么？</summary>
并没有真的断开物理 TCP，而是把连接安全归还回池子里给别人复用。
</details>
### 第 19 课：从原生 Servlet 手搓 mini-MVC 到看懂 Spring MVC`【进阶精通】`
如果你用 1 个中心 `DispatcherServlet` 读取路径 → 反射调方法 → 自动转 JSON，你就**亲手发明了简化版 Spring MVC**！再回头看 **[Spring Boot（49 课）](../springboot-zero-to-job/SpringBoot从零到求职完整教程.html)** 的 `@RestController` 和 `@RequestMapping`，一切魔法瞬间透明！

**5 分钟练习**：把 `@WebServlet`、`Filter`、`web.xml` 各自对应到 Spring Boot 里的哪个概念。
<details>
<summary>自测：原生 `Filter` 和 Spring MVC `Interceptor` 哪个执行得更靠外层（更早）？</summary>
`Filter`（属于 Servlet 容器层，比 Spring 的 `Interceptor` 更靠外）。
</details>
### 第 20 课：三端打包 WAR 部署 Tomcat vs Spring Boot 内嵌 Jar`【核心必学】`
传统做法：打成 `.war` 丢进外部 Tomcat 的 `webapps/` 目录启动；现代主流（Spring Boot）：直接内嵌 Tomcat 打成 `app.jar`，`java -jar app.jar` 三端秒起（或塞进 Docker）。

**5 分钟练习**：对比 WAR 外置部署与可执行 Fat JAR 部署的 2 个差异。
<details>
<summary>自测：现代微服务/Docker 场景普遍采用哪种打包形态？</summary>
内嵌 Servlet 容器的可执行 JAR 包。
</details>
### 第 21 课：JavaWeb 高频面试题速查`【求职考证】`
重点吃透：GET vs POST、Forward vs Redirect、Cookie vs Session vs JWT、Servlet 生命周期与线程安全、`Filter` vs `Interceptor`、`javax` vs `jakarta`、CORS 预检请求 `OPTIONS`、常见安全漏洞防线。

**5 分钟练习**：一口气不看稿说出 Cookie 和 Session 的 3 个区别。
<details>
<summary>自测：为什么跨域 `POST` JSON 请求时浏览器会先发一次 `OPTIONS` 请求？</summary>
这叫 CORS 预检（Preflight）请求，先询问服务器是否允许该来源、方法与自定义头。
</details>
### 第 22 课：无缝衔接路线：接下来直通哪 3 门课？`【求职考证】`
1. 还没写完 Java 基础 & MyBatis → 回去啃 **[Java 与 MyBatis（100 课）](../java-mybatis-handbook/Java_MyBatis_零基础到求职全套教程.html)**；
2. 补构建协作 → **[Git / Maven / Gradle（22 课）](../git-maven-gradle-course/Git_Maven_Gradle_零基础到协作教程.html)**；
3. 直奔企业级项目求职 → **[Spring Boot（49 课）](../springboot-zero-to-job/SpringBoot从零到求职完整教程.html)** + **[MySQL](../mysql-zero-to-job/MySQL零基础到精通完整教程.html)** + **[Redis](../redis-zero-to-job/Redis与后端开发零基础到精通完整教程（全68课）.html)**！

**5 分钟练习**：对照你的目标岗位，在 3 门后续课里勾出本周主攻的第 1 门。
<details>
<summary>自测：现代新项目里还需要花两周精学 JSP 标签库吗？</summary>
不需要，了解原理即可，把精力投向 REST API + Vue/React + Spring Boot。
</details>
## 附录

### 附录 A：原生 JavaWeb 与 Spring Boot 概念对照表
| 原生 JavaWeb | Spring Boot / Spring MVC | 作用 |
| :--- | :--- | :--- |
| `HttpServlet` | `@RestController` | 处理 HTTP 请求 |
| `@WebServlet("/a")` | `@GetMapping("/a")` | 路由映射 |
| `Filter` | `Filter` + `HandlerInterceptor` | 拦截日志/鉴权 |
| `web.xml` | `application.yml` / 自动装配 | 配置与启停 |
| `WAR` + 外置 Tomcat | Fat `JAR` + 内嵌 Tomcat | 打包运行 |

### 附录 B：三端 Tomcat 排障急救卡
| 问题 | 原因 | 解决 |
| :--- | :--- | :--- |
| `javax.servlet` 报错 | Tomcat 10+ 切到了 Jakarta 命名空间 | 改导 `jakarta.servlet.*` |
| `Address already in use: 8080` | 旧 Tomcat 未停 | 运行 `shutdown.bat`/`.sh` 或改 `conf/server.xml` 端口 |
| `404` 静态或 Servlet 找不到 | 上下文路径错或映射拼错 | 检查 URL 是否漏了 `/项目名` |

### 附录 C：无状态 UTF-8 编码 + TraceId Filter 最小模板

```java
import jakarta.servlet.*;
import jakarta.servlet.annotation.WebFilter;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.util.UUID;

// 铁律：Filter / Servlet 实例严禁保存请求级可变字段（线程共享会串号）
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
        chain.doFilter(req, res); // 漏写这句会导致整站白屏！
    }
}
```

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 学 Servlet 的核心不是以后手写 `doGet`，而是亲眼看清 **Filter 链、Cookie/Session、请求转发 Forward（服务端内跳 URL 不变）vs 重定向 Redirect（302 浏览器再发一次请求）**——看懂了这些，Spring MVC 报错就不神秘了。
2. 中文乱码 100% 是请求/响应编码不一致：统一在入口 Filter 设 `UTF-8`，Tomcat `server.xml` 检查 URIEncoding，控制台也切 UTF-8。
3. Jakarta EE 9+ 包名已从 `javax.servlet.*` 迁至 **`jakarta.servlet.*`**！导错 Tomcat 10+ 依赖包会报 `ClassNotFoundException`。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：Servlet 成员变量存了用户状态造成线程串号（A 看到 B 的订单）、POST 中文乱码、Filter 没调 `chain.doFilter()` 页面白屏。救火顺序：① 立刻清查 Servlet 类字段（必须无状态！）；② 最前置 Filter 统一设 UTF-8；③ 核查 `Filter/Interceptor` 执行顺序与异常透传。

### 三、随身工具箱与老手组合口诀
- Apache Tomcat（日志必看 `catalina.out` 与 `localhost.*.log`）
- curl -i / Postman（直看原始 HTTP 请求头、Set-Cookie 与 302 Location）
- IntelliJ IDEA（单步跟踪 `DispatcherServlet` → Filter 调用栈）

> **组合用法口诀**：调试 HTTP 请求先开浏览器 Network 看原报文 → 查 Tomcat `catalina.out` 异常首行 → 用 `curl -v` 脱离页面单独验接口与 Cookie/Header。

### 四、「一招验真」带徒弟自检
- **通关动作**：画出一次请求从浏览器出发经过 `Filter → DispatcherServlet → Controller → Filter` 的完整进出顺序，并解释为何不能在 Servlet 实例变量里存登录用户 ID。
