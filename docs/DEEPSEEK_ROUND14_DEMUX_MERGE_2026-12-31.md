# Round 14 主控任务单：全站反“混章节”、章节合并瘦身与去冗余大轮巡

> **状态**：`READY_FOR_DEEPSEEK`（主控 PM 验收门禁已建立，作业全部由 DeepSeek 自主轮巡施工）
> **状态账本**：[`docs/DEEPSEEK_ROUND14_STATE.json`](./DEEPSEEK_ROUND14_STATE.json)（**22** 批，覆盖 **P0 `63` + P1 `66` + 多章节 `10` + P2 `79`** = **`218`** 门需改造课程，另附 **P3 `114`** 门抽检清单）
> **最终汇总报告落盘路径**：`docs/DEEPSEEK_ROUND14_FINAL_REPORT_2026-12-31.md`
> **基准 git HEAD**：`2a20c7de`（`v1.0.14`）— **注意**：工作区有大量已验收但未提交的本地改动，严禁 `git reset` / `git checkout` / `git commit` / `git push`！

---

## 一、背景与全站实测诊断（用数据说话）

用户反馈：**很多课程在“混章节”，一节课就几百字，硬拆成 26–32 课，不如按主题合并成扎实的一课；不能串教程/混主题；没必要的废话不写，别占空间。**

### 1.1 黄金标杆：HTML5（`html-css-js-foundation` 第 1–5 课）

> **铁律**：`html-css-js-foundation` 的 **HTML5（第 1–5 课）是本次重构的唯一风格与密度标杆，严禁修改**；该课的 **CSS（6–30 课）和 JS（31–79 课）用户尚未亲自整理，本轮暂不重写 `html-css-js-foundation`！**

| 课次 | 标题 | 总字符 | 正文字符（去代码块） | 为什么好？（标杆特征） |
| :--- | :--- | ---: | ---: | :--- |
| 第 1 课 | 3 分钟做出你的第一个网页 | 3,242 | 2,266 | 入门闭环 + 骨架/`<head>`/`<body>` + Web 背景一课讲清 |
| 第 2 课 | VS Code 安装、5 个快捷键与 F12 看网页 | 3,034 | 2,513 | 工具 + 快捷键 + 插件 + Emmet + F12 调试一课讲完，不拆成 3 课 |
| 第 3 课 | 最常用排版标签 | 15,857 | 6,633 | 把排版/列表/图片/音视频/链接/表格/表单控件/实体/速查表**聚合成 1 篇厚实字典课** |
| 第 4 课 | `<div>` 盒子与 HTML5 语义化骨架 | 2,980 | 972 | 高度相关的 `div` 与语义化自然合一，不强拆 |
| 第 5 课 | 块级 / 行内 / 行内块（3 个彩色方块一眼看懂！） | 3,119 | 1,003 | 核心概念 + 对比表 + 嵌套铁律 + `display` 预览一课收口 |

**HTML5 标杆中位数 = `3,119` 字符，零水课、零空壳、零强凑课数！**

### 1.2 全站实测现状（`323` 门原生 `book.md` 课程，共 `9,666` 课）

| 指标 | 实测数量 | 说明 |
| :--- | ---: | :--- |
| 单课 `< 300` 字符 | **302 课** | 严重空壳（含纯 `WIDGET` 占位课与几行口诀的“水课”） |
| 单课 `< 500` 字符 | **2,214 课** | 占比 **22.9%**，将近每 4 课就有 1 课是半屏水课 |
| 单课 `< 800` 字符 | **5,019 课** | 占比 **51.9%** |
| **P0 严重凑数课程** | **63 门 / 1,868 课** | 中位数 `< 450` 字符，或 `≥ 60%` 的课 `< 500` 字符 |
| **P1 明显偏薄课程** | **66 门 / 1,772 课** | `450 ≤ 中位数 < 650`，或 `≥ 30%` 的课 `< 500`，或 `≥ 3` 课 `< 300` |
| **P2 零散水课课程** | **79 门（不含待用户整理的 `html-css-js-foundation`）** | `≥ 3` 课 `< 500`，或 `≥ 1` 课 `< 300`，或中位数 `< 800` |
| **P3 密度健康课程** | **114 门 / 3,771 课** | 仅抽检是否有混主题/串课/空壳 |
| **多章节原生课程** | **10 门** | 非 `chapters/book.md` 目录结构，单独列批 `R14-M01` |
| **只读镜像课程** | **18 门** | **严禁任何读写修改**（名单见 `STATE.json`） |

### 1.3 最严重 Top 20（P0 优先开刀）

| 课程 slug | 分组 | 课数 | 中位数 | 最短课 | `<300` | `<500` (占比) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| `unreal-engine-5-blueprint-cpp` | client | 32 | 289 | 242 | 19 | 19 (59%) |
| `private-domain-crm-wechat-course` | biz | 32 | 295 | 261 | 21 | 31 (97%) |
| `ecommerce-data-ops-pricing-course` | biz | 32 | 298 | 278 | 17 | 30 (94%) |
| `dtc-shopify-brand-overseas-course` | biz | 32 | 305 | 279 | 12 | 31 (97%) |
| `content-commerce-kol-matrix-course` | biz | 32 | 308 | 279 | 10 | 31 (97%) |
| `ecommerce-zero-to-pro` | biz | 32 | 309 | 273 | 12 | 28 (88%) |
| `seo-geo-search-growth-course` | biz | 32 | 311 | 283 | 9 | 30 (94%) |
| `paid-ads-media-buying-course` | biz | 32 | 319 | 303 | 0 | 28 (88%) |
| `writing-ip-indie-global` | biz | 32 | 328 | 312 | 0 | 31 (97%) |
| `graphics-shader-webgl-course` | client | 28 | 341 | 228 | 10 | 16 (57%) |
| `wechat-miniprogram-cloud` | dev | 32 | 346 | 297 | 1 | 29 (91%) |
| `ai-livestreaming-course` | biz | 32 | 352 | 307 | 0 | 27 (84%) |
| `livestreaming-zero-to-pro` | biz | 32 | 353 | 318 | 0 | 27 (84%) |
| `brand-vi-packaging-print-course` | biz | 32 | 362 | 340 | 0 | 27 (84%) |
| `ai-video-generation-course` | ai | 32 | 362 | 333 | 0 | 26 (81%) |
| `video-audio-post-sound-design-course` | biz | 32 | 366 | 322 | 0 | 27 (84%) |
| `commercial-lighting-cinematography-course` | biz | 32 | 366 | 327 | 0 | 27 (84%) |
| `c4d-blender-commercial-3d-motion-course` | biz | 32 | 370 | 320 | 0 | 27 (84%) |
| `domestic-ecommerce-course` | biz | 26 | 373 | 86 | 3 | 23 (88%) |
| `blockchain-web3-course` | dev | 32 | 373 | 268 | 4 | 20 (62%) |

*(提示：`P0 + P1` 129 门里，有 **81 门含 `<!-- WIDGET:... -->` 互动小工具**、**41 门含内联 `<figure class="ztjh-inline-illus">` 3D WebP 配图**，严禁重建/合并时弄丢！)*

---

## 二、核心重构原则（怎么改才算“对”）

### 2.1 三条硬规则（允许推翻原课数与阶段划分！）
1. **合并优先于凑字数**：相邻、同主题、各自只有 200–550 字符的短课，**直接合并成 1 节主题完整、逻辑顺畅的扎实大课**！课数从 `32 课` 缩减到 `12–18 课` 是**加分项不是减分项**——读者打开少点一半目录、一屏看透完整脉络才是真好教程。
2. **绝不灌水与口水话**：禁止为了凑字数塞套话、`一、核心实战 3 条关键要点`、`精通级毕业验收`、`专题精修`、空表格或 AI 腔复读。**宁短勿水，宁合勿拆！**
3. **不混教程、不串学科**：如果某课里混入了明显属于**另一门专课**的大段内容（例如 HTML 里混 JS 异步、阳台绿植里混猫狗 `应激反应` 和 `Wi-Fi`、基础课里强塞高阶无关名词），**直接删去或留 1 行跨课链接指向对应专课**。

### 2.2 四档处置决策矩阵（逐课判定）

| 课型特征 | 处置动作 | 验收标准 |
| :--- | :--- | :--- |
| **相邻短课（同主题，`200–600` 字符）** | **合并（MERGE）** | 合并后单课 **≥ `1,200` 字符**（技术课含可运行代码/命令/排错；非技术课含清晰步骤/对照表/真实案例），用 `#### 1. / #### 2. / #### 3.` 清晰分层 |
| **纯 `WIDGET` 宿主短课（`70–200` 字符）** | **迁入邻课 或 补 3 步玩法** | 若与前后课主题紧邻 → 把 `<!-- WIDGET:xxx -->` 整体迁入目标课；若确需独立 → 补齐「怎么玩 / 调参数看什么 / 结论一句话」使其 ≥ `600` 字符。**严禁删除任何 `WIDGET`！** |
| **跨学科混入/纯废话过渡课** | **删除（DELETE）** | 不留“欢迎学习本阶段/小结/复习打卡”水课；跨专课大段内容改为 1 行相对链接 |
| **独立核心大课（`≥ 1,200` 字符且讲得透）** | **保留并顺手去水（KEEP）** | 不拆不水，只删废话与错位/重复段落，确保新手看得懂（先给画面感/例子再给术语）、老手看得下去 |

### 2.3 课程结构与可读性红线（“不懂技术的看得懂，懂技术的看得下去”）
- **课次连续编号**：合并/删除后，必须把 `### 第 1 课 ... 第 N 课` 重新连续编号，并同步更新：
  - `book.md` H1 标题里的课数（如 `（16 课 + 3 附录）`）
  - 内部交叉引用（如 `见第 12 课` 需按合并映射同步改号！）
  - `course.json` 的 `title` / `short_title` / `subtitle`（含课数描述）
  - `data/courses.manifest.json` 对应条目的 `title` / `short_title` / `lessons` / `meta_tag`
- **阶段命名诚实化**：**不要强凑 5 个阶段**！删掉/合并后剩 2–4 个阶段就如实写 2–4 个阶段；若课程本身跟“零基础→精通”无关，不要硬贴 `【进阶精通】` 等标签（对齐 `lesson_order_badges.js` 规则）。
- **零水模板红线**：严禁重新引入 `## 实战要点与随身工具箱`、`### 一、核心实战 3 条关键要点`、`## 专题精修`、空 `> [!WARNING] **安全与合规边界**：`、`multi_glossary`（一门课最多 1 张 `### 零基础常见名词与缩写速查表`，放在 `## 附录` 里）。
- **排版可读性**：涉及 HTML/CSS 属性或长参数列表时，**一行一个属性**，禁止糊成一坨。

---

## 三、绝对安全红线（碰一条即打回返工）

1. **严禁修改 18 门只读镜像课程**（名单见 `DEEPSEEK_ROUND14_STATE.json` 的 `readonly_mirrors`）。
2. **本轮严禁重写 `html-css-js-foundation`**（HTML5 为黄金标杆，CSS/JS 待用户整理）。
3. **100% 保护 `<!-- WIDGET:... -->` 与内联 `<figure class="ztjh-inline-illus">` 3D WebP 配图**：
   - 合并/重建某课 HTML **之前**，必须先从旧 HTML 提取所有 `<figure class="ztjh-inline-illus">...</figure>` 及其所属课次；
   - 课次合并后，把原课配图与 `WIDGET` 迁入**合并后的目标课**；
   - `hobby_book_builder.py` **不会自动保留**内联 `<figure>`，每次重建后**必须**回填并断言 `after_figs == before_figs`！
4. **严禁 `git commit` / `git push` / `git reset` / `git checkout`**（所有改动保持未提交状态，等待用户验收）。
5. **严禁新建/保留测试文件**（`test_*.py` / `*.test.ts` / `*.spec.*`），严禁启动浏览器或打开网页。
6. **严禁擅自修改 `scripts/hobby_book_builder.py`、`assets/course-runtime/*.js`、`README.md`、`AGENTS.md`、`CHANGELOG.md`**（只改课程内容 + 对应的 `course.json` / `courses.manifest.json` / `STATE.json` / 最终报告）。
7. **Windows PowerShell 5.1 语法**：不要用 `&&` / `||`，多行 Python 用 `@' ... '@ | python -`。

---

## 四、全量分批执行队列（`22` 批）

| 批次 ID | 优先级 | 批次标题 | 覆盖课程（slug） | 状态 |
| :--- | :--- | :--- | :--- | :--- |
| **`R14-P0-01`** | P0 | **严重凑数合并瘦身（第 1 批，9 门）** | `unreal-engine-5-blueprint-cpp`、`private-domain-crm-wechat-course`、`ecommerce-data-ops-pricing-course`、`dtc-shopify-brand-overseas-course`、`content-commerce-kol-matrix-course`、`ecommerce-zero-to-pro`、`seo-geo-search-growth-course`、`paid-ads-media-buying-course`、`writing-ip-indie-global` | `PENDING` |
| **`R14-P0-02`** | P0 | **严重凑数合并瘦身（第 2 批，9 门）** | `graphics-shader-webgl-course`、`wechat-miniprogram-cloud`、`ai-livestreaming-course`、`livestreaming-zero-to-pro`、`brand-vi-packaging-print-course`、`ai-video-generation-course`、`video-audio-post-sound-design-course`、`commercial-lighting-cinematography-course`、`c4d-blender-commercial-3d-motion-course` | `PENDING` |
| **`R14-P0-03`** | P0 | **严重凑数合并瘦身（第 3 批，9 门）** | `domestic-ecommerce-course`、`blockchain-web3-course`、`pilates-neck-shoulder-lower-back-rehab`、`eq-expression-eye-voice-course`、`public-speaking-impromptu-course`、`pilates-anatomy-biomechanics-cues`、`mobile-perf-apm-crash-optimization`、`photo-video-editing-course`、`hiking-zero-to-pro` | `PENDING` |
| **`R14-P0-04`** | P0 | **严重凑数合并瘦身（第 4 批，9 门）** | `typography-layout-editorial-design-course`、`mobile-offline-sync-push-deeplink`、`code-review-engineering-collaboration`、`cross-border-ecommerce-course`、`react-native-expo-new-arch-course`、`relationship-marriage-boundaries-course`、`finance-macro-economics-course`、`scientific-parenting-family-edu-course`、`adult-socialization-maturity-course` | `PENDING` |
| **`R14-P0-05`** | P0 | **严重凑数合并瘦身（第 5 批，9 门）** | `mobile-arch-mvi-modular-cicd`、`cloud-arch-iac-finops-course`、`pilates-studio-business-operations-safety`、`travel-planning-safety-course`、`workplace-upward-mgmt-course`、`pilates-teaching-class-design-cueing`、`kotlin-multiplatform-kmp-compose`、`nosql-storage-sharding-course`、`everyday-law-rights-defense-course` | `PENDING` |
| **`R14-P0-06`** | P0 | **严重凑数合并瘦身（第 6 批，9 门）** | `mahjong-zero-to-pro`、`pilates-cadillac-chair-barrel-apparatus`、`sales-zero-to-master-course`、`audit-zero-to-pro`、`business-model-zero-to-master-course`、`health-checkup-medical-guide-course`、`founder-five-capabilities-course`、`industry-cycles-business-history-course`、`distributed-systems-consensus-course` | `PENDING` |
| **`R14-P0-07`** | P0 | **严重凑数合并瘦身（第 7 批，9 门）** | `first-aid-cpr-sleep-health`、`leetcode-interview-patterns-course`、`finance-bp-powerbi-rpa-course`、`zipai-paohuzi-zero-to-pro`、`feishu-dingtalk-wecom-dev-course`、`computer-architecture-assembly-sim`、`opengl-es-graphics-course`、`system-design-whiteboard-cases`、`design-patterns-ddd-course` | `PENDING` |
| **`R14-P1-01`** | P1 | **偏薄章节合并与充实（第 1 批，11 门）** | `behavioral-economics-course`、`ai-product-manager-course`、`systems-thinking-structured-course`、`observability-prometheus-grafana-otel`、`gitops-argocd-helm-k8s-delivery`、`reverse-thinking-inversion-course`、`functional-programming-fp-course`、`modern-re-ecosystem-rea-course`、`zero-trust-wireguard-ipv6-networking-course`、`wardrobe-style-course`、`network-os-sysdesign-course` | `PENDING` |
| **`R14-P1-02`** | P1 | **偏薄章节合并与充实（第 2 批，11 门）** | `linux-server-ops-networking-tuning`、`qt-cpp-gui-course`、`negotiation-nvc-comm`、`vibe-coding-course`、`rust-systems-course`、`reverse-engineering-zero-foundation`、`automotive-electronics-adas`、`workplace-comm-ppt-course`、`ai-video-consistency-course`、`webpack-build-course`、`iot-smart-control-camera-uv-android-course` | `PENDING` |
| **`R14-P1-03`** | P1 | **偏薄章节合并与充实（第 3 批，11 门）** | `wechat-alipay-payment-course`、`english-grammar-sentence-rebuild-course`、`react-core-course`、`davinci-lightroom-color-course`、`entrepreneurship-readiness-course`、`iot-internet-of-things-course`、`figma-ui-design-delivery-course`、`serverless-cloudflare-workers-edge`、`game-client-platforms-course`、`database-migration-cdc-backup-dr`、`mq-search-distributed` | `PENDING` |
| **`R14-P1-04`** | P1 | **偏薄章节合并与充实（第 4 批，11 门）** | `mobile-app-analysis-hardening-course`、`labor-social-security-rights`、`semiconductor-chip-dev-course`、`spatial-3d-blender-xr`、`electronics-circuits-foundation`、`godot-4-indie-game-dev`、`kubernetes-sre-course`、`python-fastapi-django-prod`、`kotlin-zero-to-job`、`org-structure-roles-raci-course`、`car-buying-maintenance-safety` | `PENDING` |
| **`R14-P1-05`** | P1 | **偏薄章节合并与充实（第 5 批，11 门）** | `indie-hacker-solo-business-course`、`comfyui-workflow-mastery`、`product-manager-course`、`uniapp-taro-cross-platform-course`、`enterprise-secops-course`、`game-design-economy-level-math`、`timeseries-db-prometheus-timescale`、`game-server-netcode-sync-anticheat`、`gitlab-bitbucket-gitea-selfhost`、`vulkan-metal-dx12-modern-gpu`、`cs-math-logic-foundation` | `PENDING` |
| **`R14-P1-06`** | P1 | **偏薄章节合并与充实（第 6 批，11 门）** | `jvm-internals-gc-concurrency-tuning`、`pytorch-ai-engineering-course`、`speech-ai-asr-tts-course`、`api-load-testing-k6-jmeter-pytest`、`mcp-a2a-agent-evals-course`、`rl-llm-alignment-course`、`github-tools-mastery`、`backend-business-patterns-course`、`regex-compiler-ast-course`、`personal-finance-tax-course`、`cv-embodied-ai-course` | `PENDING` |
| **`R14-M01`** | P1-Multi | **多章节结构课程专项排查与合并（10 门）** | `ai-agent-usage-guide`、`sports-science-rehab`、`fitness-zero-to-coach`、`running-zero-to-pro`、`jump-rope-zero-to-pro`、`music-theory-rhythm-audio`、`vocal-singing-zero-to-pro`、`guitar-zero-to-pro`、`piano-zero-to-pro`、`dance-zero-to-instructor` | `PENDING` |
| **`R14-P2-01`** | P2 | **零散水课与空壳互动课手术刀合并（第 1 批，10 门）** | `iiot-modbus-rs485-opcua-gateway-course`、`mqtt-protocol-zero-to-master-course`、`pmp-agile-presales-course`、`backend-zero-to-first-api`、`b2b-saas-product-ops-course`、`supply-chain-lean-qa`、`automotive-cockpit-multiscreen-voice`、`product-growth-monetization-course`、`ui-ux-design-course`、`software-testing-automation-course` | `PENDING` |
| **`R14-P2-02`** | P2 | **零散水课与空壳互动课手术刀合并（第 2 批，10 门）** | `php-laravel-modern-backend`、`renting-home-renovation-course`、`english-tech-docs-reading-course`、`b2b-sales-bd-bidding-course`、`classic-ml-xgboost-course`、`vector-db-pgvector-milvus-qdrant`、`startup-fundraising-equity-course`、`go-backend-course`、`frontend-perf-core-web-vitals`、`learning-pkm-course` | `PENDING` |
| **`R14-P2-03`** | P2 | **零散水课与空壳互动课手术刀合并（第 3 批，10 门）** | `emotion-time-management-course`、`n8n-dify-coze-workflow-course`、`drone-uav-course`、`reading-writing-clarity-course`、`dns-cdn-tls-https-edge-network`、`oracle-database-course`、`desktop-binary-analysis-defense-course`、`nestjs-prisma-trpc-fullstack`、`automotive-can-uds-doip-someip`、`android-camera-audio-media-hal` | `PENDING` |
| **`R14-P2-04`** | P2 | **零散水课与空壳互动课手术刀合并（第 4 批，10 门）** | `home-cooking-mealprep-course`、`mongodb-document-db-course`、`android-init-boot-verified-boot`、`frontend-testing-playwright-vitest`、`autosar-qnx-hypervisor-course`、`career-planning-self-management`、`clickhouse-olap-realtime-analytics`、`electron-tauri-desktop-course`、`decision-making-cognitive-biases`、`android-hal-aidl-selinux-treble` | `PENDING` |
| **`R14-P2-05`** | P2 | **零散水课与空壳互动课手术刀合并（第 5 批，10 门）** | `english-speaking-business-course`、`iot-cellular-solar-lowpower-course`、`mobile-app-qa-appium-maestro-perf`、`diffusion-image-ai-course`、`led-matrix-marquee-rgb-course`、`wasm-edge-computing-course`、`iot-cert-mass-production-course`、`gpu-cuda-triton-infra`、`local-llm-vllm-sglang-course`、`btc-eth-tron-principles-course` | `PENDING` |
| **`R14-P2-06`** | P2 | **零散水课与空壳互动课手术刀合并（第 6 批，10 门）** | `critical-thinking-media-literacy`、`career-interview-ai-portfolio`、`kafka-deep-dive-course`、`typescript-vue3-course`、`android-reverse-engineering-lab`、`csharp-dotnet-course`、`billing-ledger-reconciliation-fin-core`、`java-web-servlet-course`、`tailwind-design-system-components`、`english-listening-shadowing-course` | `PENDING` |
| **`R14-P2-07`** | P2 | **零散水课与空壳互动课手术刀合并（第 7 批，10 门）** | `wireshark-network-forensics-course`、`react-nextjs-echarts-course`、`data-analysis-excel-bi`、`iot-nvr-rtsp-onvif-frigate-course`、`high-concurrency-net-io-course`、`cicd-github-actions-ansible-course`、`threat-modeling-sdl-supply-chain-sec`、`english-travel-daily-speaking-course`、`auth-security-iam-course`、`ai-ml-zero-foundation` | `PENDING` |
| **`R14-P2-08`** | P2 | **零散水课与空壳互动课手术刀合并（第 8 批，9 门）** | `backend-perf-troubleshooting-course`、`transformer-huggingface-course`、`api-grpc-graphql-course`、`spring-cloud-alibaba-course`、`web-scraping-compliance-course`、`applied-cryptography-encoding-course`、`windows-internals-dfir-course`、`robotics-ros2-course`、`data-engineering-warehouse` | `PENDING` |

*(P3 共 `114` 门健康密度课程，仅在最后总检阶段抽检是否有串课/空壳/重复附录，详见 `STATE.json` 的 `p3_spot_check_slugs`。)*

---

## 五、每批自主轮巡闭环协议（**至少自查 3 轮！中途不要停下来问用户**）

对 `STATE.json` 中每一个 `status == "PENDING"` 的批次，**严格按以下循环执行到全部批次 `DONE`**：

1. **读批次现状**：用 Python 打印本批每门课的逐课字数、标题、`WIDGET` 列表、内联 WebP 配图列表与阶段结构，标出每一处「混章节 / 偏薄 / 空壳 / 串课 / 重复」。
2. **制定合并映射表（先算再改）**：写清 `旧课号 → 新课号（MERGE / KEEP / DELETE）` 及每个 `WIDGET` 与配图的去向。
3. **施工改造**：
   - 修改 `chapters/book.md`（合并同主题短课、删废话与串课内容、理顺新手视角→老手深度的叙述顺序、重排连续课号与内部交叉引用、刷新 H1 课数）。
   - 同步更新 `course.json` 与 `data/courses.manifest.json`（`title`、`short_title`、`lessons`、`meta_tag`）。
   - **保存旧 HTML 全部 `<figure class="ztjh-inline-illus">` → 调用 `python scripts/hobby_book_builder.py courses/<slug>` 重建 → 逐课回填所有配图 → 断言 `after_figs == before_figs` 且 `WIDGET` 数不减！**
4. **3 轮自主检查与修复（PASS 1 / PASS 2 / PASS 3）**：
   - **第 1 轮（结构与密度门禁）**：本批每门课重新统计单课字符数——目标：**中位数 ≥ `1,000` 字符**（纯工具/清单类专题允许 ≥ `850`），**`0` 门还有 `< 350` 字符的非正当水课**，**无重复标题、无断号、无 `实战要点与随身工具箱` / `专题精修` / 空警告框残留**。不达标立刻继续合并/充实/删除！
   - **第 2 轮（读者视角 & 事实核查）**：随机抽查本批改写后的课程——零基础用户能不能顺畅读下去？有没有“先抛一堆黑话不给例子”？有没有把另一门课的内容混进来？技术版本/命令/参数/法规是否有过时错误（不确定就查资料核实）？有没有漏改“见第 X 课”交叉引用？发现问题立刻修复并重建！
   - **第 3 轮（资产与契约硬校验）**：运行 `python scripts/inject_origins.py` + `python scripts/build_catalog.py` 校验退出码 `0`；核对本批所有 `WIDGET` 数、内联 WebP 配图数（`os.path.exists` 校验相对路径全可达）、`ext_scripts=0`、`course.json` 与 `manifest` 课数零漂移、未动任何只读镜像与 `html-css-js-foundation`。
5. **更新 `docs/DEEPSEEK_ROUND14_STATE.json`**：把本批 `status` 改为 `DONE`，写入 `passes_completed: 3` 以及每门课的 `before_lessons -> after_lessons`、`before_median -> after_median`、`figs_preserved`、`widgets_preserved`。
6. **自动进入下一批**，**严禁每做完一批就停下来等用户确认**！

---

## 六、最终收尾与汇报要求（全部批次完成后）

全部批次 `DONE` 后：
1. 对全站 `351` 门课程跑一次总校验：`python scripts/build_catalog.py` + `python scripts/release_check.py --check-only` + `python scripts/verify_hub.py`（全绿 `PASS`）。
2. 对 `P3`（`114` 门）做一次只读抽检，确认无串课、无 `< 300` 字符空壳、无重复附录/模板块。
3. 写入完整汇总报告 **`docs/DEEPSEEK_ROUND14_FINAL_REPORT_2026-12-31.md`**，必须包含：
   - 全站前后总对比表（总课数变化、中位数提升、`<300` / `<500` / `<800` 课数变化、总 HTML 体积变化）
   - 逐批逐课改动明细表（`slug | 旧课数→新课数 | 旧中位数→新中位数 | 合并/删除要点 | WIDGET/配图保全数 | 3轮检查结论`）
   - P3 抽检结果与任何遗留待用户拍板事项
   - 明确声明：`0` 只读镜像修改、`0` `git commit`/`push`、`0` 新增测试文件 未改。
4. 最后才向用户汇报「Round 14 已全部完成，请主控 PM 最终验收」。
