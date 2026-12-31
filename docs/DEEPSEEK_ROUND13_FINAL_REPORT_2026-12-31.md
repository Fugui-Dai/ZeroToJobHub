# ZeroToJobHub Round 13 终版报告

> 状态：`SELF_CHECKED`  
> 日期：2026-12-31  
> 范围：以 HTML5 零基础课为标杆，完成共享实时预览引擎、CSS/JavaScript 入门纠偏、标题与标签精修、5 门前端课实时预览卡、全站重建及 3 轮自检。  
> 约束确认：未修改 18 门只读镜像/数据驱动课；未改 `slug`、`output_basename`、`storage_prefix`；未引入外链 CDN；未使用 `innerHTML` 拼接；未创建测试文件；未打开浏览器；未执行 `git add` / `git commit` / `git push`。

## 1. 任务完成总览

| 任务 | 状态 | 实测结果 |
|---|---|---|
| R13-T1 | `SELF_CHECKED` | 新增共享 `assets/course-runtime/html_demo_live.js`，`node --check` 退出码 0；builder 自动注入共享脚本并保护 `<script>` 块；HTML5 保留 16 张 `html-demo` |
| R13-T2 | `SELF_CHECKED` | CSS 课 24 → 25 课，新增第 1 课破冰、原 display 课改为 CSS 视角、课号连续；共 15 张 `html-demo` |
| R13-T3 | `SELF_CHECKED` | JavaScript 课 DOM/存储/模块阶段调到异步阶段之前，49 个正课标题连续；3 张既有图解已回注 |
| R13-T4 | `SELF_CHECKED` | 6 门短课移除虚高“精通”，`book.md`、`course.json`、manifest 三处标题同步 |
| R13-T5 | `SELF_CHECKED` | 6 门孤立 `【求职考证】` 改 `【核心必学】`；NoSQL 附录合并为 1 个高质量速查附录 |
| R13-T6 | `SELF_CHECKED` | 40 门超长标题三处同步，去掉课数后缀后的主标题最大 23 字 |
| R13-T7 | `SELF_CHECKED` | 7 门入门/软技能课阶段一去除“底层”硬词，改为“入门直觉/先看懂/基础” |
| R13-T8 | `SELF_CHECKED` | `mobile-h5-course`、Tailwind、Vue 3、React、微信小程序各补 4 张离线 `html-demo` |
| R13-T9 | `SELF_CHECKED` | 65 门本轮课程批量重建；完成 3 轮自检、目录重建、首页同步、发布检查与 `verify_hub.py PASS` |

本轮新增预览卡共 35 张：CSS 15 张 + T8 五门各 4 张。受检 7 门课合计 51 张 `html-demo`，其中 HTML5 16 张为标杆保留。

## 2. 主要改动

### 2.1 共享预览底座

- 新增 `assets/course-runtime/html_demo_live.js`：支持 `html-demo` 左代码右预览、`iframe sandbox=""`、改改看、还原、复制、暗色主题刷新。
- `scripts/hobby_book_builder.py` 在含 `lang-html-demo` 时自动注入共享脚本；`normalize_widget_html()` 先保护 `<script>` 块再处理 `<style>/<body>`。
- `courses/html-css-js-foundation/widgets/html5_semantic_lab.html` 删除重复预览引擎，只保留语义化自检台逻辑。

### 2.2 课程结构纠偏

- CSS：新增第 1 课 CSS 引入、标签/类/ID 选择器与颜色背景边框；原盒模型后移为第 2 课；原重复 display 课重写为 CSS 布局身份切换课；后续课号重排至第 25 课。
- JavaScript：DOM/BOM/存储/模块化阶段移至异步阶段前；课号与内部引用复核，保持 49 课 + 4 附录。
- NoSQL：多个重复附录合并为一个《NoSQL 选型、排障与最小实验速查》，独有知识点和安全边界无损保留。

### 2.3 资产与历史内容保活

- 全站最终 `inline_illus = 329`。本轮重建后从快照/HEAD 回注 10 张图解，涉及 CSS、SQL、Kotlin、Git、资产配置、公司财务课程。
- 全站最终 `ztjh-deepdive open = 72`。补回 29 个既有展开块：19 个位于本轮重建课，10 个位于前序误重建的 Kotlin/Git/公司财务课。
- 全站最终 `origin_cards = 353`、`comment_leaks = 0`、`external_scripts = 0`。
- 验收过程中修复一处历史进度键冲突：为 `desktop-reverse-engineering-lab` 的 `window.ZTJH_COURSE` 显式绑定唯一 `doneKey = rev_desktop_lab_v1_done`，manifest 恢复对应唯一键，最终 `Unique done keys: 353 / 353`。

## 3. 40 门标题精简前后对照

| # | slug | 修改前 | 修改后 |
|---|---|---|---|
| 1 | `high-concurrency-net-io-course` | 高并发网络编程与服务端 IO 深入：TCP / TLS / HTTP/2・3 / epoll / Netty / io_uring | 高并发网络 IO 深入（24 课 + 2 附录） |
| 2 | `cross-border-payment-stripe-applepay` | 出海支付与订阅内购全链路：Stripe / Apple Pay / StoreKit 2 / Google Play / PayPal（30 课 + 3 附录） | 出海支付与订阅内购全链路（30 课 + 3 附录） |
| 3 | `autosar-qnx-hypervisor-course` | 车载 QNX、Hypervisor 与 AUTOSAR（CP/AP）架构实战：一芯多屏 / SOME/IP / ASPICE（24 课 + 2 附录） | 车载 QNX 与 AUTOSAR 架构实战（24 课 + 2 附录） |
| 4 | `linux-android-driver-course` | Linux 内核与 Android 驱动开发实战：字符设备 / DTS / I2C / SPI / 屏显与 HAL（40 课 + 3 附录） | Linux 内核与 Android 驱动实战（40 课 + 3 附录） |
| 5 | `elasticsearch-opensearch-course` | Elasticsearch / OpenSearch 搜索与日志分析深入：倒排索引 / 分词 / BM25 / 向量混合 | 搜索与日志分析实战（24 课 + 2 附录） |
| 6 | `paid-ads-media-buying-course` | 电商与出海付费投放：千川 / 聚光 / 万相台 / Meta / Google Ads（32 课 + 3 附录） | 电商与出海付费投放（32 课 + 3 附录） |
| 7 | `backend-perf-troubleshooting-course` | 服务端性能调优、可观测性与线上排障实战：Profiling / GC / 慢 SQL / eBPF / 故障复盘 | 服务端性能调优与线上排障（24 课 + 2 附录） |
| 8 | `distributed-systems-consensus-course` | 分布式系统深入：CAP / Raft / 分布式锁 / 分布式事务 / 幂等与容错（32 课 + 4 附录） | 分布式系统核心原理与实战（32 课 + 4 附录） |
| 9 | `cloud-arch-iac-finops-course` | 多云架构实战：AWS / 阿里云 / 腾讯云 / IaC / 灾备与 FinOps（62 课 + 附录） | 多云架构与 FinOps 实战（62 课 + 附录） |
| 10 | `wireshark-network-forensics-course` | 网络抓包与流量取证实战：Wireshark / TCP-IP / HTTP / TLS / PCAP | 网络抓包与流量取证实战（24 课 + 2 附录） |
| 11 | `backend-business-patterns-course` | 业务后端核心实战：支付对账 / 异步任务 / Webhook / 导入导出 / 时区与多租户 | 业务后端核心模式实战（24 课 + 2 附录） |
| 12 | `domestic-ecommerce-course` | 国内电商全平台：淘系 / 拼多多 / 京东 / 抖音 / 小红书与私域 | 国内电商全平台运营实战（26 课 + 2 附录） |
| 13 | `ai-coding-ide-cursor-claudecode-course` | AI 编程工程化：Cursor / Claude Code / Windsurf / Copilot 规则体系与大仓重构（32 课 + 3 附录） | AI 编程工程化实战（32 课 + 3 附录） |
| 14 | `model-compression-quantization-edge-ai-course` | 模型压缩、量化蒸馏与端侧 AI 部署：PTQ/QAT、剪枝、蒸馏与 ONNX/TensorRT/NPU（32 课 + 3 附录） | 模型压缩与端侧 AI 部署（32 课 + 3 附录） |
| 15 | `car-projection-dev-course` | 车载互联投屏开发：Android Auto / CarPlay / CarLife+ / HiCar（36 课 + 3 附录） | 车载互联投屏开发实战（36 课 + 3 附录） |
| 16 | `cicd-github-actions-ansible-course` | CI/CD 自动化流水线与 Ansible 配置管理：GitHub Actions / GitLab CI / 安全发布 | CI/CD 流水线与 Ansible（24 课 + 2 附录） |
| 17 | `python-sec-automation-course` | 安全分析与合规审计自动化工程：Python / 二进制解析 / YARA / CI 流水线（30 课 + 2 附录） | 安全分析与合规审计自动化（30 课 + 2 附录） |
| 18 | `modern-re-ecosystem-rea-course` | 现代多形态软件分析、固件审计与 AI 辅助逆向工作流（含 REA / Electron / .NET / Wasm） | 现代软件分析与逆向工作流（24 课 + 2 附录） |
| 19 | `mcp-a2a-agent-evals-course` | MCP / A2A 协议与 AI Agent 测评工程：Evals / Tracing / Guardrails | MCP / A2A 与 Agent 测评（24 课 + 2 附录） |
| 20 | `webpack-build-course` | 现代前端构建与工程化：Webpack 5 / Vite / Monorepo / 微前端（52 课 + 附录） | 现代前端构建与工程化（52 课 + 附录） |
| 21 | `wechat-alipay-payment-course` | 微信支付与支付宝支付全端接入实战：手机端 / 电脑端 / 回调验签 / 退款与对账（32 课 + 2 附录） | 微信支付与支付宝全端接入（32 课 + 2 附录） |
| 22 | `vulkan-metal-dx12-modern-gpu` | 现代显式图形 API：Vulkan / Metal / DX12 / WebGPU（28 课 + 2 附录） | 现代显式图形 API 实战（28 课 + 2 附录） |
| 23 | `api-grpc-graphql-course` | 现代 API 架构与跨语言通信：REST / gRPC / GraphQL / WebSocket | 现代 API 架构与跨语言通信（22 课 + 2 附录） |
| 24 | `kafka-deep-dive-course` | Apache Kafka 分布式消息队列深度实战：KRaft / 分区 / 零拷贝 / 积压治理 | Kafka 分布式消息队列实战（24 课 + 2 附录） |
| 25 | `cross-border-ecommerce-course` | 跨境电商出海：Amazon / TikTok Shop / Shopee / Temu 与独立站 | 跨境电商出海实战（26 课 + 2 附录） |
| 26 | `local-llm-vllm-sglang-course` | 本地大模型部署与高并发推理服务：Ollama / vLLM / SGLang / 量化与压测 | 本地大模型部署与推理服务（24 课 + 2 附录） |
| 27 | `electrician-strong-current-course` | 实用强电电工与工业电气控制：220V/380V 安全 / 配电 / 电机控制与持证备考 | 实用强电电工与电气控制（26 课 + 3 附录） |
| 28 | `rl-llm-alignment-course` | 强化学习（RL）与大模型后训练对齐：SFT / RLHF / DPO / GRPO | 强化学习与大模型后训练对齐（20 课 + 2 附录） |
| 29 | `data-analysis-excel-bi` | 数据分析与办公自动化：Excel / SQL / Pandas / BI 实战 | 数据分析与办公自动化（22 课 + 2 附录） |
| 30 | `electronics-circuits-foundation` | 低压电子电路基础：芯片/单片机/物联网/无人机必修（24 课 + 2 附录） | 低压电子电路基础（24 课 + 2 附录） |
| 31 | `zipai-paohuzi-zero-to-pro` | 字牌（跑胡子 / 扯胡子 / 长牌 / 大贰）零基础到上桌教程（纯娱乐版） | 字牌零基础到上桌教程（纯娱乐版）（22 课 + 2 附录） |
| 32 | `app-pc-store-publishing-course` | App 与 PC 软件上架发布全流程实战：Google Play / App Store / 华为・小米・OPPO 与 Win・macOS・Linux 分发（36 课 + 3 附录） | App 与 PC 软件上架实战（36 课 + 3 附录） |
| 33 | `embedded-linux-yocto-uboot-bringup-course` | 嵌入式 Linux 系统构建与 Bring-up：U-Boot、Buildroot/Yocto、根文件系统与 A/B OTA（32 课 + 3 附录） | 嵌入式 Linux 系统构建实战（32 课 + 3 附录） |
| 34 | `vector-db-pgvector-milvus-qdrant` | AI 时代向量数据库与混合检索实战：pgvector / Qdrant / Milvus 的召回、过滤、内存与容灾（28 课 + 2 附录） | 向量数据库与混合检索实战（28 课 + 2 附录） |
| 35 | `bi-visualization-tableau-powerbi-dashboard-course` | 商业智能（BI）与数据可视化精通：Tableau / Power BI / Superset、看板设计与数据叙事（32 课 + 3 附录） | 商业智能与数据可视化实战（32 课 + 3 附录） |
| 36 | `wireless-lpwan-nfc-uwb-rf-course` | 短距与广域无线协议全景：NFC、UWB、Zigbee/Thread/Matter、LoRa 与蜂窝 IoT（32 课 + 3 附录） | 短距与广域无线协议实战（32 课 + 3 附录） |
| 37 | `jni-ndk-course` | JNI 与 Android NDK 跨语言原生开发：Java/Kotlin ↔ C/C++（40 课 + 3 附录） | JNI 与 Android NDK 开发（40 课 + 3 附录） |
| 38 | `sqlite-local-first-course` | SQLite 嵌入式数据库与 Local-First 应用实战：WAL / FTS5 / 备份与 Web Wasm | SQLite 与 Local-First 实战（22 课 + 2 附录） |
| 39 | `mq-search-distributed` | 消息队列可靠性与选型：RabbitMQ / RocketMQ / Kafka 与分布式一致性（24 课 + 附录） | 消息队列可靠性与选型（24 课 + 附录） |
| 40 | `high-availability-dr-chaos-engineering` | 高可用、异地多活与混沌工程：SLA/SLO、RPO/RTO、单元化、脑裂与事故复盘（28 课 + 2 附录） | 高可用与混沌工程实战（28 课 + 2 附录） |

## 4. 三轮自检实测

### 第 1 轮：结构与语法

- `node --check assets/course-runtime/html_demo_live.js`：退出码 `0`。
- 受影响课程 widget 内联脚本：检查 `54` 段，语法错误 `0`；另有 `1` 段 `application/json` 数据块按类型跳过。
- 可写原生课结构：`non_seq = 0`、`dup_h2 = 0`、`app_badges = 0`。
- 全站本地链接由 `verify_hub.py` 校验：`broken_links = 0`（最终 PASS）。
- 只读说明：全站原始扫描中 18 门只读镜像保留了少量既有结构（如 `springboot-zero-to-job` 的 lesson-0 总览、`android-framework-course` 的重复标题），按只读红线未改动；可写课程均为 0。

### 第 2 轮：一致性与边界

- 65 门本轮课程的三处显式课数标注冲突 `0`；40 门标题在 `book.md` / `course.json` / manifest 三处一致。
- 65 门课程的 `slug` / `output_basename` / `storage_prefix` 相对 HEAD 改动 `0`。
- 18 门只读镜像课程目录 `git diff = 0`。
- `html-demo` 统计：HTML5 `16`、CSS `15`、T8 五门各 `4`；合计 `51`。
- 新增预览内容中外链 `<script src="http(s)…"> = 0`、`innerHTML` 拼接 `= 0`；共享运行时 `innerHTML = 0`。
- 说明：HTML5 manifest 的 `lessons = 18` 是含附录的统计口径，主标题三处均明确为 11 课；本轮未为改统计口径而破坏目录总数。

### 第 3 轮：产物与回退核验

- 最终资产：`inline_illus = 329`、`origin_cards = 353`、`ztjh-deepdive open = 72`。
- 安全与清洁：`comment_leaks = 0`、`external_scripts = 0`。
- `git status --porcelain` 中 `test_*.py` / `*.test.*` / `*.spec.*` 新增或残留：`0`。
- 未执行 `git add` / `git commit` / `git push`。
- 首页：`data/catalog.js?v=931ea75a`，`statTotalLessons = 11,433`。

## 5. 最终命令与原文输出

### build_catalog.py

```text
[OK] courses=353 (IT=216, hobby=137), lessons=11433, total_size=102.04MB, catalog.js=578.8KB, course-details.js=562.6KB, search-index.js=1615.6KB (17107 headings)
```

### release_check.py --check-only

```text
[OK] CSS brace balance verified (4 files)
[OK] JS syntax verified (5 files)
[OK] release_check --check-only passed
```

### verify_hub.py 末尾原文

```text
Verified HTML files scanned: 665
Courses: 353 (IT=216, hobby=137), Lessons=11433, Size=102.04MB
Unique done keys: 353 / 353
External scripts: 0, gstatic remnants: 0
Scratch source path absent on this Windows user (skipped); mirrored courses intact in courses/: 17/17
PASS: ZeroToJobHub static portal passed all checks!
```

## 6. 交付结论

- R13-T1 ～ R13-T9 全部完成并标记 `SELF_CHECKED`。
- 静态验收命令全部通过，最终等待 PM 终审验收。
- 本地改动未提交，未执行任何 Git 历史修改操作。
