# springboot-demo-app（配套可运行骨架工程）

对应教程：**《Spring Boot 从零项目经验到求职完整教程（49 课 · v1.1 · 2026-12 版）》**

基于 **Spring Boot 4.1.1** 模块化 Starter（已在本机缓存并实测 `mvn test` 全绿；2026-12 最新稳定版为 **4.2.1**，兼容 JDK 17 / 21 / 25 LTS），零外部数据库依赖即可直接启动与测试。

## 目录结构（对照第 6～11、28～29 课）
- `common/`：统一响应 `Result<T>`、错误码枚举 `ErrorCode`、业务异常 `BizException`、`TraceIdFilter`（MDC 链路号）、`GlobalExceptionHandler`
- `controller/`：`HelloController` (`/hello`)、`BookController` (`/api/v1/books`)
- `service/`：`BookService`（构造器注入、内存 `ConcurrentHashMap` 模拟存储、显式校验）
- `dto/` · `entity/` · `vo/`：严格隔离入参、存储实体与返回视图（演示隐藏 `internalNote`、金额用整数“分”转元、ID 字符串化）
- `src/test/`：JUnit 5 + AssertJ 单元测试（`BookServiceTest`）+ Spring Boot 4 `@WebMvcTest` / `@MockitoBean` 切片测试（`BookControllerTest`）
- `Dockerfile` & `docker-compose.yml`：容器化部署模板

## 一键运行与测试（Windows / macOS / Linux）
```bash
# 1. 跑全部测试（三端通用）
mvn test

# 2. 启动服务（默认监听 http://localhost:8080）
mvn spring-boot:run
# Windows 若控制台中文乱码，可先运行 chcp 65001 或附加 -Dfile.encoding=UTF-8
```

## 接口体验示例（浏览器 / Apifox / 命令行）

**macOS / Linux（Terminal）或 Windows Git Bash**：
```bash
curl "http://localhost:8080/hello?name=Spring"
curl "http://localhost:8080/api/v1/books"
curl "http://localhost:8080/api/v1/books/1001"
curl -X POST "http://localhost:8080/api/v1/books" \
  -H "Content-Type: application/json" \
  -d '{"title":"MySQL 实战","author":"示例作者","priceCent":6800}'
curl -X DELETE "http://localhost:8080/api/v1/books/1002"
curl "http://localhost:8080/actuator/health"
```

**Windows PowerShell**（注意：`curl` 在 PowerShell 中是 `Invoke-WebRequest` 别名，建议用 `curl.exe` 或 `Invoke-RestMethod`）：
```powershell
curl.exe "http://localhost:8080/hello?name=Spring"
curl.exe "http://localhost:8080/api/v1/books"
curl.exe -X POST "http://localhost:8080/api/v1/books" -H "Content-Type: application/json" -d '{\"title\":\"MySQL 实战\",\"author\":\"示例作者\",\"priceCent\":6800}'
curl.exe -X DELETE "http://localhost:8080/api/v1/books/1002"
curl.exe "http://localhost:8080/actuator/health"
```
查看响应头可看到自动生成的 `X-Trace-Id`，与控制台日志里的 `[traceId]` 一一对应！

## 进阶改造路线
- **第 9 课**：取消 `pom.xml` 中 `spring-boot-starter-validation` 注释，给 `BookCreateDTO` 加上 `@NotBlank`/`@Min` 并补 `MethodArgumentNotValidException` 处理器。
- **第 14 课**：取消 MySQL + `mybatis-plus-spring-boot4-starter` 注释，把 `BookService` 里的内存 `store` 替换为 Mapper。
