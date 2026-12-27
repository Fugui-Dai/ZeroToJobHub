# ZeroToJobHub 全 174 门课程全量记录：零基础 → 入门 → 进阶 → 深入 → 精通

**日期：** 2026-12-27　　**范围：** `E:\ZeroToJobHub` 全 174 门（不漏一门）　　**依据：** `data/catalog.json` / `data/courses.manifest.json` / `docs/curriculum-ladder-audit.csv` / `docs/curriculum-ladder-standard.md`

> **先说清楚：** 「字/课」= 该课主 Markdown 的非空白字符 ÷ 标称课数，是**筛查线索不是评级**；「筛查判读」只是按文本量的初判。真正达标按 `docs/curriculum-ladder-standard.md` 的「可观察产出 + 可运行证据 + 自测 + 诚实边界」四条硬门槛。**全站当前没有一门能按标准判为「精通」；也不能写「学会就能保证找到工作」——那是不可兑现的承诺。**

## 一、先看总体（全 174 门）

- **规模：** 174 门 / 5,006 课 / 8 大域 × 49 子类 / 34 条路线 / 47.60 MB，`verify_hub.py` PASS（303 HTML）。
- **先修门槛（`prereqLevel`，不是成就）：** 零基础 75、需先修 55、进阶 44。
- **全 174 门主 Markdown 字数（含 27 门无 `chapters/book.md` 的镜像/平铺课）：** 4,551,252 非空白字；每课中位 430.7。分档：<250 字/课 **8**、250–400 **65**（<400 共 **73**）、400–700 **60**、700–1200 **15**、1200–2000 **16**、≥2000 **10**。
- **五级达标判断：** 零基础 → 入门：有真材料（起步路线 9 步）；入门 → 进阶：多数偏薄（73/174 <400 字/课）；进阶 → 深入：少数方向（4 套参考工程、两门逆向实验、4 门已补附录 D 样板）有实验，其余多为地图；深入 → 精通：没有可复验的端到端证据，0 门可判「精通」。
- **“确保学会了能找到工作”：不能保证，也不写保证。** 可以说的是：哪条路线对着哪类岗位、需要拿出什么可验收作品、对照真实 JD 差什么。见第四节。

## 二、五级阶梯标准（每门课统一按这个量）

| 级别 | 可观察产出 | 达标证据 |
|---|---|---|
| 零基础 | 无前置，能照步骤跑出第一个程序，能用人话解释名词 | 大白话类比 + 可复制命令 + 第一课可见结果 |
| 入门 | 独立写 50–150 行小练习，能读写文件/HTTP/SQL | 每课有练习与答案、有一个完整可跑小例 |
| 进阶 | 做出一个小项目（API+DB+鉴权+错误+测试），能讲设计 | 可跑 demo + 测试命令 + 预期输出 |
| 深入 | 能处理并发/事务/一致性/性能/故障，能看 trace 定位 | 可复现压测/故障注入/慢 SQL 对照与度量 |
| 精通 | 能独立设计、评审、实现、排障生产级系统并复盘 | 端到端工程 + 可复验证据 + 明确局限 |

**筛查判读的等级口径（仅由字/课推断，非实测）：** `<250=零基础→入门（极薄）`｜`250–300=零基础→入门（薄）`｜`300–400=入门（偏薄）`｜`400–700=入门→进阶（待实证）`｜`700–1200=进阶（文本量够）`｜`1200–2000=进阶→深入候选`｜`≥2000=深入候选（文本量高）`。

## 三、全 174 门逐门全量记录（按 8 大域分组，组内按字/课升序）

**索引：** 起步与通识 9｜编程与工程 71｜移动·图形·游戏 18｜AI 与数据 19｜硬件与前沿科技 17｜商业·产品·创作 18｜金融、财税与法务 5｜生活与艺术 17 = **174**

### 起步与通识（9 门）

| # | 课程 | slug | 课 | 先修 | 字/课 | 筛查判读 | 下一步 |
|---|---|---|---:|---|---:|---|---|
| 1 | 职场表达、PPT 与写作（20 课） | `workplace-comm-ppt-course` | 20 | 零基础 | 299 | 零基础→入门（薄） | P0：补附录D |
| 2 | 数理与逻辑基础（24 课） | `cs-math-logic-foundation` | 24 | 零基础 | 321 | 入门（偏薄） | P1：补实验 |
| 3 | 谈判、非暴力沟通与识局（20 课） | `negotiation-nvc-comm` | 20 | 零基础 | 331 | 入门（偏薄） | P1：补实验 |
| 4 | 学习法与个人知识管理（20 课） | `learning-pkm-course` | 20 | 零基础 | 344 | 入门（偏薄） | P1：补实验 |
| 5 | 网络安全与防骗常识（20 课） | `cybersecurity-privacy-course` | 20 | 零基础 | 355 | 入门（偏薄） | P1：补实验 |
| 6 | 电脑与数字素养先导课（20 课） | `computer-basics-first-mile` | 20 | 零基础 | 397 | 入门（偏薄） | P1：补实验 |
| 7 | 实用英语：26 字母到三场景（30 课） | `practical-english-course` | 30 | 零基础 | 430 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 8 | 编程零基础启蒙（22 课） | `programming-zero-primer` | 22 | 零基础 | 435 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 9 | 命令行与环境基础（24 课） | `cli-terminal-shell-foundation` | 24 | 零基础 | 441 | 入门→进阶（待实证） | P2：抽检+补证据 |

### 编程与工程（71 门）

| # | 课程 | slug | 课 | 先修 | 字/课 | 筛查判读 | 下一步 |
|---|---|---|---:|---|---:|---|---|
| 10 | CSS 现代布局精通（24 课） | `css-modern-layout-course` | 24 | 零基础 | 275 | 零基础→入门（薄） | P0：补附录D |
| 11 | 业务后端核心实战（24 课） | `backend-business-patterns-course` | 24 | 需先修 | 285 | 零基础→入门（薄） | P0：补附录D |
| 12 | NoSQL 与海量存储（24 课） | `nosql-storage-sharding-course` | 24 | 需先修 | 292 | 零基础→入门（薄） | P0：补附录D |
| 13 | 云架构 IaC 与灾备（24 课） | `cloud-arch-iac-finops-course` | 24 | 需先修 | 302 | 入门（偏薄） | 已补附录D，复评 |
| 14 | Oracle 数据库（24 课） | `oracle-database-course` | 24 | 需先修 | 315 | 入门（偏薄） | P1：补实验 |
| 15 | 认证授权与身份安全（24 课） | `auth-security-iam-course` | 24 | 需先修 | 331 | 入门（偏薄） | P1：补实验 |
| 16 | 分布式系统深入（24 课） | `distributed-systems-consensus-course` | 24 | 进阶 | 342 | 入门（偏薄） | 已补附录D，复评 |
| 17 | SQL 查询零基础到精通（24 课） | `sql-zero-to-pro` | 24 | 零基础 | 343 | 入门（偏薄） | P1：补实验 |
| 18 | 性能调优与线上排障（24 课） | `backend-perf-troubleshooting-course` | 24 | 进阶 | 354 | 入门（偏薄） | 已补附录D，复评 |
| 19 | Webpack 5 工程化（24 课） | `webpack-build-course` | 24 | 需先修 | 355 | 入门（偏薄） | P1：补实验 |
| 20 | Git 零基础到精通（24 课） | `git-zero-to-pro` | 24 | 零基础 | 359 | 入门（偏薄） | P1：补实验 |
| 21 | 高并发网络 IO 深入（24 课） | `high-concurrency-net-io-course` | 24 | 进阶 | 372 | 入门（偏薄） | 已补附录D，复评 |
| 22 | 正则与编译原理 AST（22 课） | `regex-compiler-ast-course` | 22 | 需先修 | 375 | 入门（偏薄） | P1：补实验 |
| 23 | 移动端 H5 与微信 H5（20 课） | `mobile-h5-course` | 20 | 需先修 | 383 | 入门（偏薄） | P1：补实验 |
| 24 | 企业安全工程 SecOps（24 课） | `enterprise-secops-course` | 24 | 进阶 | 393 | 入门（偏薄） | P1：补实验 |
| 25 | Rust 系统开发（24 课） | `rust-systems-course` | 24 | 需先修 | 394 | 入门（偏薄） | P1：补实验 |
| 26 | Kotlin 零基础到精通（26 课） | `kotlin-zero-to-job` | 26 | 零基础 | 398 | 入门（偏薄） | P1：补实验 |
| 27 | HTML5 与 CSS3 排版（26 课） | `html-css-js-foundation` | 26 | 零基础 | 400 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 28 | Vue 3 工程化实战（24 课） | `typescript-vue3-course` | 24 | 需先修 | 404 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 29 | 设计模式、重构与 DDD（22 课） | `design-patterns-ddd-course` | 22 | 进阶 | 411 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 30 | K8s 与 SRE 可观测性（24 课） | `kubernetes-sre-course` | 24 | 进阶 | 428 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 31 | Go 语言后端（24 课 · 三端） | `go-backend-course` | 24 | 需先修 | 437 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 32 | 服务端零基础导论（23 课） | `backend-zero-to-first-api` | 23 | 零基础 | 449 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 33 | 求职通关与面试实战（20 课） | `career-interview-ai-portfolio` | 20 | 需先修 | 451 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 34 | 微信小程序与云开发（22 课） | `wechat-miniprogram-cloud` | 22 | 需先修 | 452 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 35 | MQ 与搜索全景速览（22 课） | `mq-search-distributed` | 22 | 进阶 | 455 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 36 | WebAssembly 与边缘计算（20 课） | `wasm-edge-computing-course` | 20 | 进阶 | 457 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 37 | Git 版本控制实战（22 课） | `git-maven-gradle-course` | 22 | 需先修 | 462 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 38 | 软件测试与自动化压测（22 课） | `software-testing-automation-course` | 22 | 需先修 | 464 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 39 | React 19 + Next.js + ECharts（24 课） | `react-nextjs-echarts-course` | 24 | 需先修 | 473 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 40 | Qt 6 跨平台桌面 GUI（24 课） | `qt-cpp-gui-course` | 24 | 进阶 | 482 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 41 | Python 安全分析自动化（24 课） | `python-sec-automation-course` | 24 | 需先修 | 508 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 42 | 网络 / OS / 系统设计（24 课） | `network-os-sysdesign-course` | 24 | 进阶 | 513 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 43 | GitHub 开源效率工具（20 课） | `github-tools-mastery` | 20 | 需先修 | 514 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 44 | JavaWeb（Tomcat / Servlet · 22 课） | `java-web-servlet-course` | 22 | 需先修 | 519 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 45 | Spring Cloud Alibaba 微服务（24 课） | `spring-cloud-alibaba-course` | 24 | 进阶 | 526 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 46 | Windows 桌面逆向实战实验课（24 课） | `desktop-reverse-engineering-lab` | 24 | 需先修 | 536 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 47 | Python 零基础到就业（26 课 · 三端） | `python-zero-to-job` | 26 | 零基础 | 542 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 48 | C# 与 .NET（24 课 · 三端） | `csharp-dotnet-course` | 24 | 需先修 | 550 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 49 | 数据结构与算法思维（24 课） | `dsa-algorithms-course` | 24 | 进阶 | 568 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 50 | Wireshark 抓包与流量取证（24 课） | `wireshark-network-forensics-course` | 24 | 零基础 | 569 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 51 | 实用密码学与编码识别（24 课） | `applied-cryptography-encoding-course` | 24 | 零基础 | 582 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 52 | Web 安全与 OWASP 防护（22 课） | `web-security-owasp-lab-course` | 22 | 需先修 | 603 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 53 | API 架构：REST/gRPC/GraphQL（22 课） | `api-grpc-graphql-course` | 22 | 需先修 | 619 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 54 | 现代多形态分析与 REA 工作流（24 课） | `modern-re-ecosystem-rea-course` | 24 | 进阶 | 636 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 55 | 电脑端软件分析与恶意取证（24 课） | `desktop-binary-analysis-defense-course` | 24 | 需先修 | 637 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 56 | Windows 底层与应急取证（24 课） | `windows-internals-dfir-course` | 24 | 零基础 | 638 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 57 | React 19 核心（26 课） | `react-core-course` | 26 | 需先修 | 681 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 58 | Android App 逆向实战实验课（24 课） | `android-reverse-engineering-lab` | 24 | 需先修 | 689 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 59 | 移动 App 分析与安全加固（26 课） | `mobile-app-analysis-hardening-course` | 26 | 进阶 | 698 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 60 | 逆向工程与二进制零基础启蒙（22 课） | `reverse-engineering-zero-foundation` | 22 | 零基础 | 700 | 进阶（文本量够） | 保持抽检 |
| 61 | C 语言零基础到就业（113 课） | `c-zero-to-job` | 113 | 需先修 | 759 | 进阶（文本量够） | 保持抽检 |
| 62 | ES / OpenSearch 深入（24 课） | `elasticsearch-opensearch-course` | 24 | 需先修 | 781 | 进阶（文本量够） | 保持抽检 |
| 63 | Kafka 深度实战（24 课） | `kafka-deep-dive-course` | 24 | 进阶 | 824 | 进阶（文本量够） | 保持抽检 |
| 64 | SQLite 与本地优先（22 课） | `sqlite-local-first-course` | 22 | 零基础 | 831 | 进阶（文本量够） | 保持抽检 |
| 65 | CI/CD 与 Ansible（24 课） | `cicd-github-actions-ansible-course` | 24 | 需先修 | 847 | 进阶（文本量够） | 保持抽检 |
| 66 | JavaScript 核心编程（24 课） | `javascript-core-course` | 24 | 需先修 | 853 | 进阶（文本量够） | 保持抽检 |
| 67 | TypeScript 核心语言（22 课） | `typescript-language-course` | 22 | 需先修 | 885 | 进阶（文本量够） | 保持抽检 |
| 68 | MyBatis / MyBatis-Plus（22 课） | `mybatis-plus-orm-course` | 22 | 需先修 | 891 | 进阶（文本量够） | 保持抽检 |
| 69 | Maven 与 Gradle 构建（20 课） | `maven-gradle-build-course` | 20 | 需先修 | 920 | 进阶（文本量够） | 保持抽检 |
| 70 | Java SE 核心语言（24 课） | `java-core-se-course` | 24 | 零基础 | 1022 | 进阶（文本量够） | 保持抽检 |
| 71 | Java/MyBatis 老合集（100 课） | `java-mybatis-handbook` | 100 | 需先修 | 1210 | 进阶→深入候选 | 保持抽检 |
| 72 | C++ 入门到求职（108 课） | `cpp-zero-to-job` | 108 | 需先修 | 1372 | 进阶→深入候选 | 保持抽检 |
| 73 | Linux 与 Ubuntu（68 课） | `linux-ubuntu-course` | 68 | 需先修 | 1452 | 进阶→深入候选 | 保持抽检 |
| 74 | Node.js 全栈就业（74 课） | `nodejs-fullstack-handbook` | 74 | 需先修 | 1566 | 进阶→深入候选 | 保持抽检 |
| 75 | PostgreSQL 实战（70 课） | `postgresql-course` | 70 | 需先修 | 1572 | 进阶→深入候选 | 保持抽检 |
| 76 | Spring Boot 实战（49 课） | `springboot-zero-to-job` | 49 | 进阶 | 1668 | 进阶→深入候选 | 保持抽检 |
| 77 | MySQL 8.4/9.7 LTS（42 课） | `mysql-zero-to-job` | 42 | 需先修 | 1739 | 进阶→深入候选 | 保持抽检 |
| 78 | Nginx 与运维（48 课） | `nginx-zero-to-job` | 48 | 进阶 | 1842 | 进阶→深入候选 | 保持抽检 |
| 79 | Redis 与后端（68 课） | `redis-zero-to-job` | 68 | 进阶 | 2305 | 深入候选（文本量高） | 保持抽检 |
| 80 | Docker 与云原生（85 课） | `docker-devops-course` | 85 | 进阶 | 2465 | 深入候选（文本量高） | 保持抽检 |

### 移动·图形·游戏（18 门）

| # | 课程 | slug | 课 | 先修 | 字/课 | 筛查判读 | 下一步 |
|---|---|---|---:|---|---:|---|---|
| 81 | OpenGL / ES 图形开发（22 课） | `opengl-es-graphics-course` | 22 | 进阶 | 262 | 零基础→入门（薄） | P0：补附录D |
| 82 | HarmonyOS 鸿蒙 ArkTS（24 课） | `harmonyos-arkts-course` | 24 | 需先修 | 277 | 零基础→入门（薄） | P0：补附录D |
| 83 | Android 应用开发实战（24 课） | `android-app-zero-to-pro` | 24 | 需先修 | 285 | 零基础→入门（薄） | P0：补附录D |
| 84 | 蓝牙与 Wi-Fi 开发·含 Android（24 课） | `bluetooth-wifi-wireless-course` | 24 | 需先修 | 325 | 入门（偏薄） | P1：补实验 |
| 85 | 3D 建模与 XR 空间计算（20 课） | `spatial-3d-blender-xr` | 20 | 零基础 | 345 | 入门（偏薄） | P1：补实验 |
| 86 | 音视频 FFmpeg/WebRTC（24 课） | `av-ffmpeg-webrtc-course` | 24 | 进阶 | 361 | 入门（偏薄） | P1：补实验 |
| 87 | 车载投屏：Auto/CarPlay/HiCar（22 课） | `car-projection-dev-course` | 22 | 进阶 | 369 | 入门（偏薄） | P1：补实验 |
| 88 | 图形渲染与 Shader（20 课） | `graphics-shader-webgl-course` | 20 | 需先修 | 388 | 入门（偏薄） | P1：补实验 |
| 89 | 游戏客户端跨平台开发（22 课） | `game-client-platforms-course` | 22 | 进阶 | 398 | 入门（偏薄） | P1：补实验 |
| 90 | JNI 与 Android NDK（24 课） | `jni-ndk-course` | 24 | 进阶 | 484 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 91 | 鸿蒙 ArkTS 开发（24 课） | `harmonyos-flutter-course` | 24 | 需先修 | 632 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 92 | Flutter 与 Dart 3（22 课） | `flutter-dart-course` | 22 | 需先修 | 979 | 进阶（文本量够） | 保持抽检 |
| 93 | Android 自定义 View（26 课） | `android-custom-view-course` | 26 | 进阶 | 983 | 进阶（文本量够） | 保持抽检 |
| 94 | iOS 自定义 View（26 课） | `ios-custom-view-course` | 26 | 进阶 | 998 | 进阶（文本量够） | 保持抽检 |
| 95 | Unity 3D 游戏开发（52 课） | `unity-3d-course` | 52 | 需先修 | 1459 | 进阶→深入候选 | 保持抽检 |
| 96 | Apple / iOS 开发（66 课） | `apple-dev-course` | 66 | 需先修 | 1634 | 进阶→深入候选 | 保持抽检 |
| 97 | Android 与 Framework（90 课） | `android-framework-course` | 90 | 进阶 | 2246 | 深入候选（文本量高） | 保持抽检 |
| 98 | Cocos Creator 3.8（38 课） | `cocos-creator-38` | 38 | 需先修 | 5194 | 深入候选（文本量高） | 保持抽检 |

### AI 与数据（19 门）

| # | 课程 | slug | 课 | 先修 | 字/课 | 筛查判读 | 下一步 |
|---|---|---|---:|---|---:|---|---|
| 99 | AI 视频一致性与换装（22 课） | `ai-video-consistency-course` | 22 | 零基础 | 265 | 零基础→入门（薄） | P0：补附录D |
| 100 | ComfyUI 节点工作流（24 课） | `comfyui-workflow-mastery` | 24 | 零基础 | 315 | 入门（偏薄） | P1：补实验 |
| 101 | AI 图像生成与扩散模型（20 课） | `diffusion-image-ai-course` | 20 | 需先修 | 316 | 入门（偏薄） | P1：补实验 |
| 102 | 计算机视觉与具身智能（20 课） | `cv-embodied-ai-course` | 20 | 进阶 | 343 | 入门（偏薄） | P1：补实验 |
| 103 | AI 与机器学习零基础启蒙（22 课） | `ai-ml-zero-foundation` | 22 | 零基础 | 350 | 入门（偏薄） | P1：补实验 |
| 104 | n8n/Dify/Coze 工作流（22 课） | `n8n-dify-coze-workflow-course` | 22 | 零基础 | 362 | 入门（偏薄） | P1：补实验 |
| 105 | 经典机器学习 XGBoost（22 课） | `classic-ml-xgboost-course` | 22 | 进阶 | 366 | 入门（偏薄） | P1：补实验 |
| 106 | 强化学习与大模型对齐（20 课） | `rl-llm-alignment-course` | 20 | 进阶 | 368 | 入门（偏薄） | P1：补实验 |
| 107 | PyTorch 与 AI 工程化（24 课） | `pytorch-ai-engineering-course` | 24 | 进阶 | 394 | 入门（偏薄） | P1：补实验 |
| 108 | GPU/CUDA 与 AI Infra（20 课） | `gpu-cuda-triton-infra` | 20 | 进阶 | 416 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 109 | 数据工程与数仓（22 课） | `data-engineering-warehouse` | 22 | 进阶 | 418 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 110 | 语音 AI（ASR/TTS 对话 · 20 课） | `speech-ai-asr-tts-course` | 20 | 进阶 | 425 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 111 | 数据分析 Excel/SQL/BI（22 课） | `data-analysis-excel-bi` | 22 | 零基础 | 541 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 112 | 本地 LLM 部署与 vLLM（24 课） | `local-llm-vllm-sglang-course` | 24 | 进阶 | 552 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 113 | MCP/A2A 与 Agent 测评（24 课） | `mcp-a2a-agent-evals-course` | 24 | 需先修 | 566 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 114 | Vibe Coding 实战（22 课） | `vibe-coding-course` | 22 | 零基础 | 574 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 115 | Transformer 与 HF 框架（24 课） | `transformer-huggingface-course` | 24 | 进阶 | 655 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 116 | AI Agent 工具使用实战（36 课） | `ai-agent-usage-guide` | 36 | 零基础 | 1292 | 进阶→深入候选 | 保持抽检 |
| 117 | AI Agent 开发（72 课） | `ai-agent-course` | 72 | 进阶 | 3387 | 深入候选（文本量高） | 保持抽检 |

### 硬件与前沿科技（17 门）

| # | 课程 | slug | 课 | 先修 | 字/课 | 筛查判读 | 下一步 |
|---|---|---|---:|---|---:|---|---|
| 118 | CNC 数控与现代智造（24 课） | `cnc-machining-cad-cam-course` | 24 | 需先修 | 220 | 零基础→入门（极薄） | P0：补附录D |
| 119 | 实用强电电工控制（26 课） | `electrician-strong-current-course` | 26 | 零基础 | 224 | 零基础→入门（极薄） | P0：补附录D |
| 120 | 五金制图与表面处理（24 课） | `hardware-fasteners-metal-course` | 24 | 零基础 | 242 | 零基础→入门（极薄） | P0：补附录D |
| 121 | 模具设计与制造（24 课） | `mold-injection-stamping-course` | 24 | 零基础 | 251 | 零基础→入门（薄） | P0：补附录D |
| 122 | BTC/ETH/波场原理科普（18 课） | `btc-eth-tron-principles-course` | 18 | 零基础 | 281 | 零基础→入门（薄） | P0：补附录D |
| 123 | AutoCAD 与 SolidWorks（24 课） | `autocad-solidworks-course` | 24 | 零基础 | 304 | 入门（偏薄） | P1：补实验 |
| 124 | 低压电子电路基础（24 课） | `electronics-circuits-foundation` | 24 | 零基础 | 323 | 入门（偏薄） | P1：补实验 |
| 125 | 量子计算去泡沫通识（20 课） | `quantum-computing-intro` | 20 | 进阶 | 324 | 入门（偏薄） | P1：补实验 |
| 126 | 汽车电子与智驾基础（22 课） | `automotive-electronics-adas` | 22 | 进阶 | 332 | 入门（偏薄） | P1：补实验 |
| 127 | 半导体芯片开发与开发板（24 课） | `semiconductor-chip-dev-course` | 24 | 进阶 | 374 | 入门（偏薄） | P1：补实验 |
| 128 | 生物信息/医疗AI与双碳（20 课） | `bioinfo-health-ai-carbon` | 20 | 零基础 | 421 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 129 | 工业 PLC 与新能源全景（22 课） | `industrial-plc-newenergy` | 22 | 需先修 | 423 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 130 | 区块链与 Web3（22 课） | `blockchain-web3-course` | 22 | 进阶 | 423 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 131 | 物联网 IoT 全链路（22 课） | `iot-internet-of-things-course` | 22 | 进阶 | 431 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 132 | 无人机与开源飞控（22 课） | `drone-uav-course` | 22 | 需先修 | 434 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 133 | 机器人与 ROS 2（22 课） | `robotics-ros2-course` | 22 | 进阶 | 460 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 134 | 嵌入式开发全套（100 课） | `embedded-course` | 100 | 进阶 | 1601 | 进阶→深入候选 | 保持抽检 |

### 商业·产品·创作（18 门）

| # | 课程 | slug | 课 | 先修 | 字/课 | 筛查判读 | 下一步 |
|---|---|---|---:|---|---:|---|---|
| 135 | 剪映短视频剪辑（24 课） | `jianying-capcut-course` | 24 | 零基础 | 217 | 零基础→入门（极薄） | P0：补附录D |
| 136 | Adobe AE 动效包装（24 课） | `adobe-after-effects-course` | 24 | 需先修 | 225 | 零基础→入门（极薄） | P0：补附录D |
| 137 | Adobe PR 专业剪辑（26 课） | `adobe-premiere-pro-course` | 26 | 零基础 | 225 | 零基础→入门（极薄） | P0：补附录D |
| 138 | Adobe PS 零基础精通（26 课） | `adobe-photoshop-course` | 26 | 零基础 | 243 | 零基础→入门（极薄） | P0：补附录D |
| 139 | Adobe AI 矢量设计（24 课） | `adobe-illustrator-course` | 24 | 零基础 | 288 | 零基础→入门（薄） | P0：补附录D |
| 140 | 写作、选题与独立出海 IP（20 课） | `writing-ip-indie-global` | 20 | 零基础 | 301 | 入门（偏薄） | P1：补实验 |
| 141 | 项目管理与技术售前（22 课） | `pmp-agile-presales-course` | 22 | 零基础 | 307 | 入门（偏薄） | P1：补实验 |
| 142 | 摄影曝光调色与剪辑（22 课） | `photo-video-editing-course` | 22 | 零基础 | 364 | 入门（偏薄） | P1：补实验 |
| 143 | AI 直播与数字人（22 课） | `ai-livestreaming-course` | 22 | 需先修 | 368 | 入门（偏薄） | P1：补实验 |
| 144 | AI 生成视频实战（22 课） | `ai-video-generation-course` | 22 | 零基础 | 375 | 入门（偏薄） | P1：补实验 |
| 145 | 供应链与精益质量（20 课） | `supply-chain-lean-qa` | 20 | 零基础 | 382 | 入门（偏薄） | P1：补实验 |
| 146 | 直播实操与 OBS 推流（22 课） | `livestreaming-zero-to-pro` | 22 | 零基础 | 398 | 入门（偏薄） | P1：补实验 |
| 147 | UI / UX 与视觉设计（24 课） | `ui-ux-design-course` | 24 | 零基础 | 406 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 148 | 互联网产品经理（24 课） | `product-manager-course` | 24 | 零基础 | 416 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 149 | 电商全链路与跨境运营（24 课） | `ecommerce-zero-to-pro` | 24 | 零基础 | 443 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 150 | 国内电商全平台实战（26 课） | `domestic-ecommerce-course` | 26 | 零基础 | 662 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 151 | 达芬奇与 LR 专业调色（24 课） | `davinci-lightroom-color-course` | 24 | 零基础 | 699 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 152 | 跨境电商出海实战（26 课） | `cross-border-ecommerce-course` | 26 | 零基础 | 712 | 进阶（文本量够） | 保持抽检 |

### 金融、财税与法务（5 门）

| # | 课程 | slug | 课 | 先修 | 字/课 | 筛查判读 | 下一步 |
|---|---|---|---:|---|---:|---|---|
| 153 | 个人财务、个税与防骗（20 课） | `personal-finance-tax-course` | 20 | 零基础 | 310 | 入门（偏薄） | P1：补实验 |
| 154 | 公司财务与创业财税（24 课） | `company-finance-accounting-course` | 24 | 零基础 | 315 | 入门（偏薄） | P1：补实验 |
| 155 | 合同、知识产权与合规（22 课） | `business-law-ip-compliance` | 22 | 零基础 | 346 | 入门（偏薄） | P1：补实验 |
| 156 | 资产配置与金融工具科普（24 课） | `asset-allocation-investing-basics` | 24 | 零基础 | 389 | 入门（偏薄） | P1：补实验 |
| 157 | 金融通识与宏观经济（24 课） | `finance-macro-economics-course` | 24 | 零基础 | 398 | 入门（偏薄） | P1：补实验 |

### 生活与艺术（17 门）

| # | 课程 | slug | 课 | 先修 | 字/课 | 筛查判读 | 下一步 |
|---|---|---|---:|---|---:|---|---|
| 158 | 字牌/跑胡子教程（22 课） | `zipai-paohuzi-zero-to-pro` | 22 | 零基础 | 230 | 零基础→入门（极薄） | P0：补附录D |
| 159 | 扑克打牌教程（22 课） | `poker-cards-zero-to-pro` | 22 | 零基础 | 271 | 零基础→入门（薄） | P0：补附录D |
| 160 | 中国麻将教程（24 课） | `mahjong-zero-to-pro` | 24 | 零基础 | 279 | 零基础→入门（薄） | P0：补附录D |
| 161 | 跑得快教程（20 课） | `paodekuai-zero-to-pro` | 20 | 零基础 | 350 | 入门（偏薄） | P1：补实验 |
| 162 | 急救常识与科学睡眠（20 课） | `first-aid-cpr-sleep-health` | 20 | 零基础 | 388 | 入门（偏薄） | P1：补实验 |
| 163 | 个人穿搭与胶囊衣橱（22 课） | `wardrobe-style-course` | 22 | 零基础 | 409 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 164 | 核心肌群、腹肌与减脂（22 课） | `abs-core-fatloss-course` | 22 | 零基础 | 452 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 165 | 体态优化与社交仪态（22 课） | `posture-presence-course` | 22 | 零基础 | 501 | 入门→进阶（待实证） | P2：抽检+补证据 |
| 166 | 钢琴即兴伴奏与教学（42 课） | `piano-zero-to-pro` | 42 | 零基础 | 1672 | 进阶→深入候选 | 保持抽检 |
| 167 | 吉他弹唱、指弹与教学（42 课） | `guitar-zero-to-pro` | 42 | 零基础 | 1685 | 进阶→深入候选 | 保持抽检 |
| 168 | 声乐与流行演唱（40 课） | `vocal-singing-zero-to-pro` | 40 | 零基础 | 1704 | 进阶→深入候选 | 保持抽检 |
| 169 | 零基础舞蹈与团课教学（38 课） | `dance-zero-to-instructor` | 38 | 零基础 | 1909 | 进阶→深入候选 | 保持抽检 |
| 170 | 跳绳到花样与教练（36 课） | `jump-rope-zero-to-pro` | 36 | 零基础 | 2032 | 深入候选（文本量高） | 保持抽检 |
| 171 | 健身与力量训练（44 课） | `fitness-zero-to-coach` | 44 | 零基础 | 2074 | 深入候选（文本量高） | 保持抽检 |
| 172 | 通用乐理·节奏与录混（38 课） | `music-theory-rhythm-audio` | 38 | 零基础 | 2130 | 深入候选（文本量高） | 保持抽检 |
| 173 | 跑步到马拉松与教练（40 课） | `running-zero-to-pro` | 40 | 零基础 | 2192 | 深入候选（文本量高） | 保持抽检 |
| 174 | 运动科学·防伤与营养（36 课） | `sports-science-rehab` | 36 | 零基础 | 2197 | 深入候选（文本量高） | 保持抽检 |

**全表核对：** 行数 = 174 = catalog.totalCourses = 174；无缺漏。`docs/curriculum-ladder-audit.csv` 可对每人数。

## 四、「学会了能找到工作」的就业闸门（不写保证）

**不能把「学完 174 门」或打卡进度当就业证明。** 没有任何教材能保证录用。按 `AGENTS.md` 的诚实边界：能给的是一套可验收的「就业闸门」和对应岗位方向，不是「保证」二字。

1. **选一条主攻线，别全站通关**：`server-backend-mastery`（服务端后端全阶） / `java-backend`（Java 企业级后端） / `frontend-miniprogram`（大前端与小程序） / `qa-testing-route`（软件测试） / `ai-deep-stack`（AI 底层） / `reverse-binary-defense`（逆向与安全）等 34 条路线之一。
2. **过 4 个闸门**：① 有一个可演示作品（可运行 + 可打开）；② 有证据（README + 测试命令 + 预期输出 + 失败日志）；③ 能讲清为什么（设计取舍 + 排错故事）；④ 对照真实 JD：缺什么就补什么。
3. **最低交付样板**：用 `projects/taskhub-fullstack`（14/14 测试）或 `backend-auth-outbox-starter`（11/11）读一套完整读码，再自己做一个同量级的。
4. **不能写「保证」**：任何「学完保就业」都是营销话。就业是候选人的作品、表达、面试和市场之和；课程只能提供训练与证据。

## 五、按五级排下来：还有哪些要改（全量筛出）

- **P0 最急：求职核心 & <300 字/课（7 门）**：`opengl-es-graphics-course` 263、`ai-video-consistency-course` 265、`css-modern-layout-course` 275、`harmonyos-arkts-course` 277、`backend-business-patterns-course` 285、`android-app-zero-to-pro` 285、`nosql-storage-sharding-course` 292。
- **P1：核心 300–330（4 门）**：`oracle-database-course` 315、`comfyui-workflow-mastery` 315、`diffusion-image-ai-course` 316、`bluetooth-wifi-wireless-course` 325。
- **P2：核心 330–400（20 门）** 见全表「筛查判读=入门（偏薄）」行；最先补：`auth-security-iam-course` 331、`sql-zero-to-pro` 343、`cv-embodied-ai-course` 343、`spatial-3d-blender-xr` 345、`ai-ml-zero-foundation` 350。
- **P3 非核心/兴趣**：`life` 17 门、`biz` 的 Adobe/剪映类、`hw` 制造类等，按需再补；它们**不算就业主线**（见每行「下一步」）。
- **上轮已补 4 门样板（仍<400，复评）**：cloud-arch 302、backend-perf 354、distributed 342、high-concurrency 372。
- **旧账（非字数）：** `data-engineering-warehouse` 384 仍缺带数据集的完整实验；`spring-cloud-alibaba-course` 526、`modern-re-ecosystem-rea-course` 636 是「承诺>成品」问题；需要对 147 门逐门核「是否真有可运行证据」。

## 六、全部记录文件

- 逐门底账：`docs/curriculum-ladder-audit.csv`（174 行全：slug / group / prereq_level / lessons / md_source / non_whitespace_chars / chars_per_lesson / screen_flag / ladder_screen）
- 标准：`docs/curriculum-ladder-standard.md`
- 上轮补齐计划/执行：工作区 `ZeroToJobHub-五级阶梯达标治理计划.md` / `ZeroToJobHub-五级阶梯达标治理执行报告.md`
- 剩余清单：工作区 `ZeroToJobHub-剩余待修改课程清单.md`

*本表是文本量与标准筛查的全量记录，不是逐门实跑或就业认证；凡「未验证」不当「已达标」。*
