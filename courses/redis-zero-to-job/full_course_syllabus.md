# 零基础 → Redis 精通 → 可找工作：最终封板版（全 68 课 + 7 大实战附录 · Win/Mac/Linux）

> **这份大纲已经升级为最终封板版（Windows / macOS / Linux 三平台全适配）**：在 68 课基础上，已全部补齐 **7 大实战附录**（零基础开机与三平台一键装机/依赖/Vim/乱码与 CRLF 换行/时区/正则、20 症三平台高频报错急救手册、生产 `redis.conf` + 哨兵/Cluster 三平台通用版与 Linux host 版 Docker Compose + Redis 命令速查总表、Redis 进阶盲点与 `Redlock` 争论、分布式邻居概念与前端最小常识、综合项目可运行最小骨架、`Dockerfile`/SQL 窗口函数/Linux+macOS+Windows 守护与定时/Prometheus 告警/从库过期与 `WebSocket/SSE`）以及扩充后的 **简历模板（Java/Go/Python 三版）、HR 陷阱问答对照、签约核对清单**。
>
> **完整教材文件**（已同步生成到项目目录）：
> - 单个完整 Markdown 文档：[Redis与后端开发零基础到精通完整教程（全68课）.md](file:///C:/Users/11154/.gemini/antigravity/scratch/redis-zero-to-job/Redis%E4%B8%8E%E5%90%8E%E7%AB%AF%E5%BC%80%E5%8F%91%E9%9B%B6%E5%9F%BA%E7%A1%80%E5%88%B0%E7%B2%BE%E9%80%9A%E5%AE%8C%E6%95%B4%E6%95%99%E7%A8%8B%EF%BC%88%E5%85%A868%E8%AF%BE%EF%BC%89.md)
> - 离线随身交互 HTML：[Redis与后端开发零基础到精通完整教程（全68课）.html](file:///C:/Users/11154/.gemini/antigravity/scratch/redis-zero-to-job/Redis%E4%B8%8E%E5%90%8E%E7%AB%AF%E5%BC%80%E5%8F%91%E9%9B%B6%E5%9F%BA%E7%A1%80%E5%88%B0%E7%B2%BE%E9%80%9A%E5%AE%8C%E6%95%B4%E6%95%99%E7%A8%8B%EF%BC%88%E5%85%A868%E8%AF%BE%EF%BC%89.html)

---

## 阶段总览（12 阶段 · 68 课）

- **阶段 0：零基础地基与网络升级（第 1～7 课）**
  - 第 1 课：电脑是怎么跑程序的（CPU / 内存 / 硬盘 / 进程 / 线程）
  - 第 2 课：用“黑框框”指挥电脑（终端、路径、`PATH`）
  - 第 3 课：Linux 服务器入门（附 Windows / macOS 命令对照）
  - 第 4 课：网络基础（上）——IP、端口、HTTP 与必背状态码
  - 第 5 课：网络基础（下）——DNS、TCP 三次握手/四次挥手、拥塞控制、HTTPS 与 RTT
  - 第 6 课：Git 存档神器与团队协作（分支、冲突解决、PR/MR 流程）
  - 第 7 课：后端开发全景图
- **阶段 1：关系型数据库 MySQL 与 Docker（第 8～16 课）**
  - 第 8 课：认识数据库与建第一张表
  - 第 9 课：SQL 增删改查与筛选排序分页
  - 第 10 课：多表关联与表结构设计
  - 第 11 课：索引与 B+ 树直觉（最左前缀、回表、覆盖索引、`EXPLAIN`）
  - 第 12 课：事务、隔离级别与锁
  - 第 13 课：MVCC 多版本并发控制
  - 第 14 课：MySQL 三大日志（`redo log`、`undo log`、`binlog` 与两阶段提交）
  - 第 15 课：慢查询排查、深分页优化与分库分表概念
  - 第 16 课：Docker 与 Docker Compose（一键启动 MySQL + Redis）
- **阶段 2：主语言、核心内功、Web 与安全（第 17～25 课）**
  - 第 17 课：编程基础三件套（变量 / 条件 / 循环）
  - 第 18 课：整理代码的工具（函数 / 数组 / 哈希表 / 类与结构体）
  - 第 19 课：出错处理、文件读写与并发直觉
  - 第 20 课：主语言面试核心内功（Java / Go / Python 三选一）
  - 第 21 课：写出第一个 Web 接口（Spring Boot / Gin / FastAPI + JSON + 调试）
  - 第 22 课：用代码连接 MySQL（完整 CRUD 接口实战）
  - 第 23 课：工程规范与调试内功（断点 Debug、全局异常、参数校验、OpenAPI）
  - 第 24 课：日志规范、链路追踪（TraceId）与单元测试
  - 第 25 课：安全与权限管理必修课（BCrypt、Session vs JWT、RBAC、防 SQL 注入/XSS/CSRF）
- **阶段 3：Redis 零基础启蒙与上手（第 26～29 课）**
  - 第 26 课：初识 Redis 与缓存思维
  - 第 27 课：装好 Redis 并连上它
  - 第 28 课：最常用全局命令与生产红线（`EXPIRE/TTL`、禁用 `KEYS *` 改用 `SCAN`）
  - 第 29 课：Redis 的核心规矩（Key-Value、单线程为什么快、原子性、RESP）
- **阶段 4：Redis 五大数据结构 + 进阶小工具箱（第 30～35 课）**
  - 第 30 课：String（字符串）详解与实战
  - 第 31 课：Hash（哈希）详解与实战
  - 第 32 课：List（列表）详解与实战
  - 第 33 课：Set（集合）详解与实战
  - 第 34 课：ZSet（有序集合）详解与实战
  - 第 35 课：进阶数据结构与特色功能（Bitmap / HyperLogLog / GEO / Stream / Pub/Sub）
- **阶段 5：Redis 写进代码与高频业务实战（第 36～38 课）**
  - 第 36 课：用代码连接 Redis（Java/Go/Python 客户端、连接池、序列化）
  - 第 37 课：提速利器与复合原子操作（Pipeline、事务为何不回滚、Lua 脚本）
  - 第 38 课：高频业务实战三连（分布式锁完整演进与看门狗、滑动窗口限流、共享登录态）
- **阶段 6：Redis 底层原理与高并发内功（第 39～43 课）**
  - 第 39 课：底层数据结构揭秘（SDS、Dict 渐进式 rehash、跳表、listpack/quicklist）
  - 第 40 课：内存管理、过期删除与淘汰策略（LRU vs LFU）
  - 第 41 课：持久化机制深度剖析（RDB + fork/COW、AOF、混合持久化）
  - 第 42 课：网络模型与多线程真相（IO 多路复用 epoll、Reactor、6.0+ 多线程边界）
  - 第 43 课：缓存“三大坑”与双写一致性（穿透/布隆过滤器、击穿、雪崩、Canal binlog）
- **阶段 7：Redis 高可用、集群与线上运维（第 44～48 课）**
  - 第 44 课：主从复制（全量/增量同步、无盘复制、主从延迟）
  - 第 45 课：哨兵模式 Sentinel（故障转移与脑裂防护）
  - 第 46 课：Redis Cluster 分片集群（16384 哈希槽、Gossip、`MOVED/ASK`、Hash Tag）
  - 第 47 课：线上故障排查与安全加固（大 Key/热 Key、`SLOWLOG`、`INFO`、延迟尖峰、ACL）
  - 第 48 课：监控、压测、选型与多级缓存（Prometheus+Grafana、Caffeine、Valkey 背景）
- **阶段 8：分布式“好搭档”（第 49～52 课）**
  - 第 49 课：Nginx 反向代理与负载均衡
  - 第 50 课：消息队列 MQ 入门（RabbitMQ/RocketMQ/Kafka 对比 Redis Stream）
  - 第 51 课：搜索引擎 Elasticsearch 入门（倒排索引与铁三角分工）
  - 第 52 课：高并发保命三板斧与幂等性（限流、熔断、降级、防重复提交）
- **阶段 9：云服务器部署、CI/CD 与 AI 赋能（第 53～55 课）**
  - 第 53 课：上线你的第一个公网网站（云服务器、域名、Nginx+HTTPS、Docker 部署）
  - 第 54 课：GitHub Actions 自动化部署 CI/CD
  - 第 55 课：2026 职场加分课——AI 辅助开发与给项目接入大模型
- **阶段 10：数据结构、算法与精选刷题（第 56～58 课）**
  - 第 56 课：面试够用的数据结构与复杂度直觉
  - 第 57 课：高频解题套路 + 亲手写通 LRU 缓存（Java/Go/Python 实现）
  - 第 58 课：Hot 100 精选 55 题 4 周刷题路线图
- **阶段 11：企业级综合大项目与求职通关（第 59～68 课）**
  - 第 59 课：综合项目（上）：高并发秒杀 + 点评平台架构设计
  - 第 60 课：综合项目（中）：MySQL 表与 Redis Key 完整设计规范
  - 第 61 课：综合项目（下）：核心功能落地（防穿透击穿雪崩 + Lua 秒杀 + MQ 异步建单）
  - 第 62 课：综合项目收尾：压测报告、链路追踪与公网演示
  - 第 63 课：打造打动面试官的 1 页简历
  - 第 64 课：Redis + MySQL + 网络 + 语言高频面试 40 问速查
  - 第 65 课：转行 / 零经验面试破局攻略
  - 第 66 课：投递渠道、避坑指南（辨别外包/假培训）与谈薪常识
  - 第 67 课：全真模拟面试剧本
  - 第 68 课：拿到 Offer 之后：试用期前 30/60/90 天快速融入指南

---

## 随身 7 大实战附录（已全部写入单文件 MD 与 HTML）

- **附录 A**：零基础开机与开发急救课（**Win `winget` / Mac `brew` / Linux `apt` 一键装机**、IDE、Maven / `go mod` / `venv` + 国内镜像、Vim/nano/notepad/code、UTF-8 乱码 / CRLF 换行与 UTC+8 时区、正则表达式入门）
- **附录 B**：新手高频红字报错急救手册（20 症 **Win/Mac/Linux 三平台** 10 秒定位）
- **附录 C**：生产级 `redis.conf` 核心模板 + 哨兵（1主2从+3哨兵）一键 Docker Compose + Cluster（3主3从 **三平台通用桥接版 + Linux host 版**）一键 Docker Compose + Redis 一页式命令速查总表
- **附录 D**：Redis 进阶盲点与高频“冷不防”追问（`SET` 清空 TTL / `KEEPTTL`、`Redlock` 争议、`mem_fragmentation_ratio`、`MONITOR` 禁忌、RESP3 / Client-Side Caching / Redis Functions、**2026 Redis 8.x & Valkey 9.x 新特性**）
- **附录 E**：分布式邻居概念与前端最小常识（CAP/BASE、雪花算法 Snowflake 与时钟回拨、分布式事务直觉、Cookie/Storage/CORS/OAuth2 扫码登录、gRPC/Dubbo/K8s）
- **附录 F**：综合项目可运行最小骨架清单（一键 `docker-compose.yml` + `init.sql` + Prometheus `redis_exporter` 自检）
- **附录 G**：上线收尾补丁包（Java/Go/Python `Dockerfile` 多阶段构建、SQL `ROW_NUMBER()` 窗口函数/`CASE WHEN`/`WITH`、**Linux `nohup`/`tmux`/`systemctl`/`crontab` + macOS `brew services` + Windows `Start-Job`/`schtasks`**、`prometheus.yml` 与 3 条告警规则、Redis 从库过期、`WebSocket/SSE` 与电脑/手机看离线 HTML 提醒）
