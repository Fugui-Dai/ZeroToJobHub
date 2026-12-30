# 一级分类拆分与内聚度体检报告（2026-12-30）

> 原则：一级扁平无二级嵌套，单类理想容量 **`5–11` 门课程**；主题明显分叉且拆完每类均 **`≥5` 门** 才拆分，避免产生 `≤3` 门的空心碎分类，不为拆而拆。

## 一、全站 42 个原分类决策总表（最终执行：**42 → 47 个一级扁平分类**）

### A. 本轮执行拆分的 5 个大分类（`13–15` 门 → 均落入 `5–9` 门理想区间）

| 原分类（门数） | 拆分后新分类 1 | 拆分后新分类 2 | 拆分理由 |
| :--- | :--- | :--- | :--- |
| **`cat-database` (15)** | **`cat-database`｜SQL 与关系型** (6)：SQL、SQLite、MySQL、PG、Oracle、迁移/CDC/灾备 | **`cat-data-nosql`｜NoSQL·缓存·搜索·MQ** (9)：Redis、MongoDB、分片、ClickHouse、时序库、向量库、MQ/ES/Kafka | 事务型关系库与内存缓存/分析/搜索/消息队列属于两套截然不同的知识模型 |
| **`cat-lang-algo` (15)** | **`cat-lang-algo`｜系统与 JVM 语言** (8)：Kotlin、体系结构、C、C++、Qt、Rust、Maven/Gradle、JVM | **`cat-cs-algo`｜算法·编译与系统设计** (7)：FP、正则/AST、DSA、LeetCode、DDD/设计模式、OS/网络、系统设计白板 | 语言语法工具链与计算机核心内功/面试设计清晰分离 |
| **`cat-arch` (14)** | **`cat-arch`｜API·认证与支付账务** (9)：API/gRPC、WebSocket、IAM、社交登录、业务后端、多租户 SaaS、微信/支付宝、跨境支付、账务清结算 | **`cat-arch-dist`｜高并发·分布式与容灾** (5)：网关/Service Mesh、高并发 IO、分布式共识、高可用/混沌、性能排障 | 业务中台与底层分布式一致性/容灾属不同进阶台阶 |
| **`cat-iot` (13)** | **`cat-iot`｜ESP32·MQTT 与云固件** (7)：ESP32、MQTT、IoT 全链路、ESP-IDF/LVGL、蜂窝低功耗、EMQX/OTA、AI 语音小智 | **`cat-iot-apps`｜智能家居·安防·工业量产** (6)：UV/开关/Android 控端、HA/Node-RED、小程序 BLE 配网、NVR/Frigate、Modbus/OPC UA、认证量产 | 固件协议开发与场景落地/工业量产受众清晰区隔 |
| **`cat-sports-outdoor` (13)** | **`cat-sports-outdoor`｜耐力·户外与格斗** (7)：跑步、跳绳、骑行、游泳、徒步、攀岩、格斗体能 | **`cat-ball-sports`｜球类运动** (6)：球类通识、羽毛球、乒乓球、网球、篮球、足球 | 有氧耐力/户外安全与对抗球类技战术分属不同兴趣人群 |

### B. 经评估**暂不拆分、保持内聚**的大分类（`11–14` 门）

| 分类（门数） | 保留理由 | 后续触发拆分条件 |
| :--- | :--- | :--- |
| **`cat-ai-app` (14)** | 图像视频仅 3 门（Diffusion/ComfyUI/AI 视频），拆出不足 5 门会造成碎分类；与 Agent/工作流同属应用层 | 若 AI 视觉/视频再新增 ≥2 门，再拆为 `AI 图像与视频创作` |
| **`cat-ops` (13)** | 全为一条线性学习链路（Linux → Nginx → Docker → CI/CD → K8s → 云/可观测/SELinux） | 若云安全/网络再扩充 ≥3 门再考虑拆分 |
| **`cat-ai-model` (13)** | 全为连续递进的大模型与 ML 工程主线（零基础 → PyTorch → Transformer → RL → 推理量化） | 保持整体连贯性 |
| **`cat-mobile` / `cat-auto-sys` / `cat-game` / `cat-embedded` / `cat-manufacturing` / `cat-pilates` / `cat-life` (均为 11)** | 均在单类 `≤11` 的舒适区间内，主题单一清晰 | 未来任一类新增至 ≥14 门再评估 |

---

## 二、同步维护结果
- `data/courses.manifest.json`：已从 **`42` 类** 平滑升级为 **`47` 个扁平一级分类**（最小 **`5`** 门，最大 **`14`** 门，平均 **`8.6`** 门/类）。
- 全量课程 `order` 已按最新分类与前置依赖顺序重排为严格连续 **`1..404`**。
- 全部 **`60` 条学习路线图** 保持 **`404/404`** 覆盖，零断步、零孤岛。
- `README.md`、`DESIGN.md` 中相关分类数同步更新至 **`47`**。

---

## 三、二次复核升级（**47 → 49 个一级扁平分类**，2026-12-30）

| 原分类（门数） | 调整后分类 1 | 调整后分类 2 | 调整理由 |
| :--- | :--- | :--- | :--- |
| **`cat-ops` (13)** | **`cat-ops`｜Linux 与网络** (6)：Ubuntu、服务器调优、DNS/TLS/CDN、Nginx、零信任、SELinux | **`cat-cloud-k8s`｜容器·云原生与可观测** (7)：Docker、CI/CD、多云、IaC/FinOps、K8s/SRE、GitOps、Prometheus/OTel | 操作系统与网络底座 vs 容器/云原生/可观测平台分层清晰 |
| **`cat-ai-app` (14)** + `ai-video-generation-course`（自 `cat-video-live` 9→8 移入） | **`cat-ai-app`｜AI 应用与 Agent** (10)：Agent 使用、提示词、Vibe Coding、工作流、飞书钉钉、Cursor/Claude Code、RAG、AI Agent、MCP/A2A、LLMOps | **`cat-ai-media`｜AI 图像与音视频** (5)：多模态办公、Diffusion、ComfyUI、AI 视频生成、角色一致性 | 办公/开发/Agent 工作流与 AI 图像/音视频创作彻底分离，同时让 `cat-video-live` 回归纯人工后期/C4D/直播（8 门） |
| **`cat-ai-model` (13)** | 保持不变（13） | — | 零基础 → 数学 → PyTorch → Transformer → 预训练/LoRA → 对齐 → 推理量化属于连续主线，强拆会割裂多模态与推理 |

- 最新统计：**`49` 个一级扁平分类**，最小 **`5`** 门，最大 **`13`** 门，均值 **`8.24`** 门/类；严格连续 `order: 1..404`；`60` 条路线图 `404/404` 全覆盖。

---

## 四、上线前终审（**49 → 50 个一级扁平分类**，2026-12-30）

| 原分类（门数） | 调整后分类 1 | 调整后分类 2 | 调整理由 |
| :--- | :--- | :--- | :--- |
| **`cat-game` (11)** | **`cat-game`｜游戏引擎与设计** (6)：数值关卡、Blender 3D/XR、Godot 4、Cocos、Unity 3D、UE5 | **`cat-graphics-netcode`｜图形·Shader 与联机** (5)：WebGL/Shader、OpenGL ES、Vulkan/DX12/Metal、三端发布、联机同步与反外挂 | 创作设计/引擎研发与底层图形 API/联机同步清晰分叉，拆后均达 `≥5` 门 |
| **`cat-ai-model` (13)** / `cat-mobile` / `cat-auto-sys` / `cat-embedded` / `cat-manufacturing` / `cat-pilates` / `cat-life` (均 11) | 保持不变 | — | 子方向要么不足 5 门（易成碎分类），要么强拆会割裂连续进阶路径 |

- 最终统计：**`50` 个一级扁平分类**，最小 **`5`** 门，最大 **`13`** 门，均值 **`8.08`** 门/类；严格连续 `order: 1..404`；`60` 条路线图 `404/404` 全覆盖。


---

## 五、极致细粒度重构（**50 → 113 个一级扁平分类**，2026-12-30）

> 取消原先「单类必须 ≥5 门」的硬门槛，按**「打开分类名就能准确知道里面是什么，绝不硬拼拼盘」**全面重构，并同步修复全部 `12` 处历史 `course.group != track.group` 错位及 `3` 处跨大类归属优化。

- **重点修正**：
  - 原 `Java 与企业级后端`（混入 C#、PHP）+ `系统与 JVM 语言`（混入 C/C++/Qt/Rust/计组 与 Kotlin/Maven/JVM）彻底拆清：
    - `Java 与 JVM`（8）：Java SE → JavaWeb → MyBatis → Maven/Gradle → Spring Boot → Spring Cloud Alibaba → JVM/GC → 合集
    - `Kotlin`（1）、`Go 语言`（1）、`C# 与 .NET`（1）、`PHP 与 Laravel`（1）、`C 与 C++`（2）、`Rust`（1）、`Python 后端`（3）、`Node.js / TS 后端`（2）、`Serverless 与 Wasm`（2）、`服务端导论`（1）
    - `Qt 6 桌面 GUI` 迁入 `桌面应用开发`（与 `Electron / Tauri 2` 同类）
  - 彻底拆开 `Git / SVN / 协作与测试`（拆出 `技术求职与面试`、`测试与性能压测`、`Git / SVN 与协作`）、`缓存·NoSQL·搜索与 MQ`（拆出 `Redis 与 NoSQL`、`OLAP 与时序库`、`向量数据库`、`消息队列与搜索`）、`硬件嵌入式` 与 `Android 底层与车载`（合并 6 门车载课为 `智能座舱与车载`）、`居家与生活技能`（拆出 `健康·就医与育儿`、`做饭·咖啡与烘焙`、`居家·穿搭与个护`、`买车与旅行`）、`个人/企业财税与法务`（独立 `法律与合同合规` 与 `房产与房贷`）等。
- **跨大类修正（15 门）**：
  - 修复 12 处 `course.group != track.group` 错位：`ai-video-generation-course`（biz→ai）、`mep-plumbing-hvac-electrical-course` & `interior-drawings-renovation-qa-course`（dev→hw）、`figma-ui-design-delivery-course`（dev→biz）、`everyday-law-rights-defense-course` / `behavioral-economics-course` / `industry-cycles-business-history-course`（start→finance）、`table-tennis-zero-to-pro` / `tennis-zero-to-pro` / `health-checkup-medical-guide-course` / `scientific-parenting-family-edu-course` / `travel-planning-safety-course`（start→life）。
  - 合理归位 3 门：`cs-math-logic-foundation`（start→dev）、`automotive-electronics-adas` & `autosar-qnx-hypervisor-course`（hw→client）。
- **最终分布（8 大领域 · 113 个一级分类 · 399 门课 · 零错位）**：
  - `起步与通识`：12 类 / 31 门
  - `编程与工程`：39 类 / 118 门
  - `移动·图形·游戏`：10 类 / 42 门
  - `AI 与大数据`：10 类 / 36 门
  - `硬件与制造`：10 类 / 47 门
  - `商业·产品·创作`：11 类 / 40 门
  - `金融·财税·法务`：5 类 / 20 门
  - `生活与艺术`：16 类 / 65 门
  - 全部 `60` 条路线图保持 `399/399` 全覆盖，`order: 1..399` 严格连续。


---

## 六、前端整合与 Java Web 全栈路线补充（**113 → 111 类 / 60 → 61 条路线**，2026-12-30）

- **合并前端核心分类**：`cat-html-css`（3）+ `cat-js-browser`（2）+ `cat-fe-frameworks`（4）→ **`cat-web-frontend`｜Web 前端（9 门）**，按学习顺序排列：`HTML5` → `CSS 现代布局` → `Tailwind` → `JavaScript 核心` → `浏览器原理与 Canvas` → `TypeScript` → `Vue 3` → `React 19` → `Next.js`。其余 `H5 与小程序`（3）、`桌面应用开发`（2）、`前端工程化`（4）保持独立。
- **修正 `java-backend` 学习顺序**：将 `jvm-internals-gc-concurrency-tuning` 后移至 `springboot-zero-to-job` 之后（按 `编程入门 → Git → Java SE → SQL → MySQL → Maven/Gradle → JavaWeb → MyBatis/MP → Spring Boot → JVM/GC → Linux → 合集` 排列）。
- **新增路线 `java-web-fullstack`（`Java Web 全栈经典组合线`）**：14 步串联 `HTML5 → CSS → JS → Java SE → SQL → MySQL → Maven/Gradle → JavaWeb → MyBatis/MP → Spring Boot → Vue 3 → React 19 → Redis → Docker`（`coreCount: 10`）。
- **最终统计**：`111` 个一级扁平分类、`61` 条学习路线图（`399/399` 全覆盖）、`399` 门课（`order: 1..399` 严格连续，零 `group/track` 错位）。


---

## 七、自然组合收敛与全栈路线补全（**111 → 99 类 / 61 → 68 条路线**，2026-12-30）

- **11 组同方向小分类自然合并（`-12`）**：
  - `电脑与办公`（6）、`英语学习`（6）、`图形与游戏联机`（5）、`AI 基础与经典 ML`（3）、`数据分析与数仓`（7）、`产品·项目与售前`（5）、`摄影与视频制作`（8）、`个人理财与房产`（6）、`居家与饮食生活`（6）、`棋牌与桌游`（6）、`养宠与园艺`（5）。
  - 核心编程语言与高辨识方向（`Java 与 JVM`、`Kotlin`、`Go`、`C# 与 .NET`、`PHP 与 Laravel`、`C 与 C++`、`Rust`、`Python 后端`、`Node.js / TS 后端`、`Serverless 与 Wasm`、`服务端导论`、`向量数据库`、`防骗与隐私`、`亲密关系与婚恋` 等）全部保持独立。
- **修复 3 条缺失 `group` 的路线图**：`daily-life-survival` → `life`、`civil-engineering-path` → `hw`、`economics-mastery-path` → `finance`。
- **新增 7 条跨分类经典组合路线**：
  1. `node-ts-fullstack`（`Node.js / TS 现代全栈组合线`）
  2. `python-web-fullstack`（`Python Web 全栈与自动化组合线`）
  3. `go-cloud-native-microservices`（`Go 云原生微服务组合线`）
  4. `ai-app-fullstack`（`AI 应用全栈工程师组合线`）
  5. `android-app-to-bsp`（`Android 应用 → 底层系统全链路`）
  6. `cpp-qt-embedded-path`（`C/C++ + Qt 桌面 + 嵌入式实战线`）
  7. `home-buying-renovation-path`（`买房 → 装修 → 入住刚需线`）
- **最终统计（8 大领域 · 99 类 · 68 条路线 · 399 门课 · 零错位）**：
  - `start` 9 类 / 31 门 · `dev` 37 类 / 118 门 · `client` 9 类 / 42 门 · `ai` 8 类 / 36 门 · `hw` 10 类 / 47 门 · `biz` 9 类 / 40 门 · `finance` 4 类 / 20 门 · `life` 13 类 / 65 门；`order: 1..399` 严格连续；`68` 条路线图 `399/399` 全覆盖。


---

## 八、第二轮自然组合收敛与闭环路线补全（**99 → 79 类 / 68 → 72 条路线**，2026-12-30）

- **14 组强烈推荐合并 + 6 组可选合并（`-20`）**：
  - `编程与服务端入门`（3，`dev` 置顶：`命令行与环境基础`、`编程入门`、`服务端导论`）
  - `认知·学习与精力`（7）、`职场沟通与社会化`（8）
  - `Linux·网络与 Nginx`（6）、`容器·云原生与可观测`（7）、`API·认证与 SaaS`（6）、`分析·时序与向量库`（3）
  - `计基·算法与设计`（7）、`Web·云与 AI 安全`（8）、`逆向分析与应急取证`（9）
  - `Java / Kotlin 与 JVM`（9）、`C / C++ 与 Rust`（3）、`Node.js / TS 与边缘计算`（4）
  - `移动应用开发`（7）、`大模型训练与推理 Infra`（7）、`电路·芯片与嵌入式`（7）
  - `创业与经营管理`（7）、`电商与直播带货`（6）、`体态·减脂与恢复`（6）、`音乐与舞蹈`（10）
- **保持独立的生态与垂直刚需**：`Go 语言`（1）、`C# 与 .NET`（1）、`PHP 与 Laravel`（1）、`防骗与隐私`（1）、`亲密关系与婚恋`（1）、`桌面应用开发`（2）、`机器人与无人机`（2）、`无线通信协议`（2）、`区块链与 Web3`（2）、`销售与招投标`（2）、`买车与旅行`（2）、`健康·就医与育儿`（3）。
- **新增 4 条跨分类闭环组合路线**：
  1. `wechat-ecosystem-fullpath`（`微信生态全链路线`）
  2. `php-indie-site-overseas`（`PHP 独立站与跨境建站变现线`）
  3. `smart-hardware-mass-production`（`智能硬件从画板到量产上市线`）
  4. `content-commerce-livestream-loop`（`内容种草与直播带货闭环线`）
- **最终统计（8 大领域 · 79 类 · 72 条路线 · 399 门课 · 零错位）**：
  - `start` 6 类 / 29 门 · `dev` 27 类 / 120 门 · `client` 8 类 / 42 门 · `ai` 7 类 / 36 门 · `hw` 9 类 / 47 门 · `biz` 7 类 / 40 门 · `finance` 4 类 / 20 门 · `life` 11 类 / 65 门；`order: 1..399` 严格连续；`72` 条路线图 `399/399` 全覆盖。


---

## 九、课程级去重合并：`JavaScript 与浏览器全链路`（**399 → 398 门课**，2026-12-30）

- **合并原因**：原 `javascript-core-course`（24 课）缺 `BOM`（`window`/`location`/`history`/`navigator`），而 `browser-internals-dom-events-canvas`（32 课）第 7–20 课大量重复 DOM/事件/防抖节流/Event Loop/fetch/存储。
- **方案 A 落地**：去重合并为 1 门完整课程 **`javascript-core-course`｜JavaScript 与浏览器全链路（49 课 + 4 附录）**：
  - 阶段一（1–7）：ES6+ 核心语法与怪癖避坑
  - 阶段二（8–12）：作用域、闭包、原型与 `this`（保留 `03-closure-scope.webp`、`02-prototype-chain.webp`）
  - 阶段三（13–21）：异步、Event Loop（保留 `01-event-loop-task-queue.webp` + `browser_loop_lab.html` 互动实验）、`queueMicrotask`/`rAF`、`fetch`/`AbortController`、防抖节流/`passive`、SSE/流、CORS
  - 阶段四（22–29）：DOM 查询、安全 DOM/`DocumentFragment`、事件捕获冒泡、事件委托、**BOM 完整总览与单页路由**、观察者/剪贴板/文件 API、浏览器存储全景、ES Modules
  - 阶段五（30–35）：浏览器渲染管线、多进程、解析建树、CSSOM、布局回流重绘合成
  - 阶段六（36–42）：Canvas 2D、HiDPI、零 GC 动画、WAAPI、图层合成、Web Worker、`OffscreenCanvas`
  - 阶段七（43–49）：DevTools Performance/Memory、Shadow DOM、CSP/`iframe sandbox`、框架衔接、面试 5 连问、异步防抖搜索器综合实战
  - 附录 A–D：核心速记与渲染/存储速查、15 道折叠自测、60fps 排障清单、高频手写异步模板
- **清理同步**：删除 `courses/browser-internals-dom-events-canvas/`；保留原 `output_basename` 与 `storage_prefix`（`dev_js_v1`）；更新 `frontend-perf-core-web-vitals` 先修链接、`frontend-miniprogram` 路线图、`course-origins.json`（`358`）、`doubao-placeholders.json`（`659`）；`build_catalog.py` 重建（`398` 门 / `12,427` 节正课 / `102.54 MB` / `order: 1..398` / 路线 `398/398`）。


---

## 十、全站 13 组重复/重叠课程整合与去重（**398 → 386 门课**，2026-12-30）

> 全部合并均在**零丢失独有课节、互动实验（widgets）与离线 WebP 图解**前提下执行；保留原目标课程 `output_basename`、`storage_prefix` 与封面资源；只读镜像 `java-mybatis-handbook` 按规则未动。

- **11 组同主题合并（`-12` 门）**：
  1. `auth-security-iam-course`（48 课，2 实验）← `auth-social-login-course`
  2. `industrial-plc-newenergy`（64 课，2 实验，3 图解）← `industrial-automation-plc-scada-vfd-course`
  3. `data-engineering-warehouse`（54 课，1 实验）← `realtime-streaming-lakehouse-flink-iceberg-course`
  4. `mobility-stretching-myofascial`（60 课，2 实验）← `post-workout-recovery-stretching-course`
  5. `home-plants-balcony-gardening-course`（64 课，2 实验）← `potted-plants-zero-to-master-course`
  6. `pet-care-cat-dog-basics-course`（96 课，3 实验）← `cat-care-zero-to-master-course` + `dog-care-zero-to-master-course`
  7. `webpack-build-course`（52 课，2 实验，2 图解）← `vite-monorepo-microfrontends`
  8. `cloud-arch-iac-finops-course`（62 课，2 实验）← `cloud-china-aws-aliyun-tencent`
  9. `android-aosp-bsp-rk-allwinner`（80 课，2 实验）← `android-porting-rom-ota-course`
  10. `mqtt-protocol-zero-to-master-course`（54 课，2 实验）← `iot-cloud-emqx-ota-platform-course`
  11. `personal-finance-tax-course`（54 课，1 实验，1 图解）← `personal-income-tax-filing-course`
- **2 门综合课去重瘦身（`-18` 节重复课）**：
  - `mq-search-distributed`（32 → **24 课**，聚焦 MQ 可靠性与选型；移除与 ES 专课重复的 8 课，并将 `02-cluster-shard-replica.webp` 迁入 `elasticsearch-opensearch-course` 内联展示）
  - `nosql-storage-sharding-course`（24 → **14 课**，聚焦存储选型、S3/OSS/MinIO 与水平分库分表；移除与 MongoDB/时序/向量专课重复的 10 课）
- **清理与同步**：重写 8 个跨课 HTML 链接、移除 36 条过期 `配图占位` 行（`Final leftover HTML refs: []`）；清理 `course-origins.json`（`347`）与 `doubao-placeholders.json`（`622`）；删除 12 个旧课程目录与多余封面/缩略图；重建索引 **`386` 门课 / `12,409` 节正课 / `102.22 MB` / `order: 1..386` / `72` 条路线 `386/386` 全覆盖**。


---

## 十一、合并 `AI 办公与工作流` 与 `Agent 与 RAG 工程`（**79 → 78 类**，2026-12-30）

- `cat-ai-office`（5）+ `cat-ai-agent-eng`（5）→ **`cat-ai-agent`｜AI 办公·工作流与 Agent（10 门）**，按学习顺序排列：Agent 使用 → 提示词与上下文 → Vibe Coding → n8n/Dify/Coze 工作流 → 飞书/钉钉/企微二开 → AI 编程 IDE → 企业 RAG → AI Agent 72 课 → MCP/A2A/Evals → LLMOps 网关。
- **最终统计**：`8` 大领域 / **`78` 个一级扁平分类**（`ai` 领域现 6 类）/ `72` 条路线图 / `386` 门课（`order: 1..386` 严格连续）。


---

## 十二、物联网三合一：`物联网 IoT 与无线`（**78 → 76 类**，2026-12-30）

- `cat-iot-esp`（6）+ `cat-iot-apps`（6）+ `cat-wireless`（2，自 `client` 迁入 `hw`）→ **`cat-iot`｜物联网 IoT 与无线（14 门）**，按学习链路排序：`入门全景 / ESP32 三阶 → MQTT·EMQX / 蓝牙 Wi-Fi / 广域无线 / 低功耗 → 全屋智能 / BLE 配网 / Android 控端 / 安防 NVR → 工业 Modbus·OPC UA / 认证量产`。
- 顺手修正 `iot-zero-to-architect-fullpath` 路线标题中的过时门数（`15 门 → 14 门`）。
- **最终统计**：`8` 大领域 / **`76` 个一级扁平分类** / `72` 条路线图 / `386` 门课（`client` 7 类/39 门、`hw` 8 类/47 门，`order: 1..386` 严格连续，零 `group/track` 错位）。


---

## 十三、全站 76 个分类内部学习顺序总重排（2026-12-30）

- **排序策略**：对全部 **76 个一级分类 × 386 门课** 执行 **Kahn 拓扑排序 + 难度梯度（`零基础/入门 → 需先修 → 进阶/进阶深入`）+ 人工实战链路微调**。
- **修复全部 5 处类内先修倒挂**（`cat-automotive`、`cat-ai-media`、`cat-personal-fin`、`cat-posture-rehab`×2）以及 **29 个分类的顺序跳变**。
- **关键人工链路微调**（全部经校验 `0` 倒挂）：
  - `cat-java-jvm`：`Java SE → Kotlin → JavaWeb → MyBatis → Maven/Gradle → Spring Boot → Spring Cloud Alibaba → JVM/GC → Java 历史合集（垫底）`
  - `cat-linux-net`：`Linux 与 Ubuntu → DNS/CDN/TLS → 生产 Linux 调优 → Nginx → 零信任组网 → SELinux`
  - `cat-mobile-eng`：`离线同步推送 → MVI/组件化/CI → APM 性能治理 → App 与 PC 上架实战`
  - `cat-pilates`：`普拉提基础 → 功能解剖 → 脊柱评估 → 颈肩腰髋 → Reformer → 凯迪拉克/椅/桶 → 带课编排 → 开店与安全运营`
  - `cat-posture-rehab`：`运动科学·防伤与营养 → 体态优化 → 核心腹肌减脂 → 拉伸筋膜恢复 → 孕产修复`
  - `cat-ecommerce-live`：`电商算账 → 国内电商 → 跨境电商 → DTC 独立站 → 真人直播 → AI 直播`
  - `cat-iot`：`物联网全景 → ESP32 三阶 → MQTT·EMQX → 蓝牙 Wi-Fi / 广域无线 / 野外低功耗 → 全屋智能 / BLE 配网 / 控端 / 安防 → 工业 Modbus·OPC UA / 认证量产`
- **前端运行态同步**：[app.js](file:///E:/ZeroToJobHub/assets/app.js) 中 `LEVEL_RANK` 补齐 `"入门": 0` 与 `"进阶深入": 2`，确保门户排序徽标与清单 100% 一致；`order: 1..386` 严格连续，**类内先修倒挂 = `0`**。
