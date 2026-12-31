# DeepSeek 第六轮主控总任务单：全站闭环收口、609 节薄课深写与求职实战挂接（2026-12-31）

> **状态**：`READY_FOR_DEEPSEEK`（PM 已签发；**全部 `R6-T1 ~ R6-T10` 清空并完成三次独立自检前，严禁每改完 1 个任务就停下来找用户或 PM 确认！**）  
> **预计执行时长**：自治连续轮询约 **1–2 小时**（逐课精写 + 联网核对权威文档 + 三次独立自检 + 自动修复，**绝禁止脚本模板灌水**！）  
> **核心目标**：把全站从「结构完整、时效已刷」推到**「零空壳薄课、新手真看得懂、工程真能跑起来、路线真能闭环找到工作」**！

---

## 0. 开工前置与不可越界红线（Gate 0）

- **仓库根目录**：`E:\ZeroToJobHub`
- **现行基线**：**`353` 门课程**（`IT=216, hobby=137`）/ **`43` 个一级分类** / **`11,423` 节正课** / **`70` 条路线** / **`665` 个 HTML** / **`97.08 MB`** / **`329` 张离线 WebP 图解** / **`353/353` 起源卡** / **`353/353` `verified_date='2026-12'`** / `unified-theme.css?v=20` / `reader-chrome.js?v=13` / `catalog.js?v=12e5753f`
- **必读文件（3 份）**：
  1. `E:\ZeroToJobHub\docs\COURSE_AUTHORING_STANDARD.md`
  2. `E:\ZeroToJobHub\docs\deepseek_round6_state.json`（含 `R6-T1 ~ R6-T10` 精确队列 + **`thin_lesson_map` 全部 78 门 609 节精确 lesson-id**）
  3. `E:\ZeroToJobHub\prompts\deepseek_round6_closure_prompt.md`

### 本轮 PM 实测查出的 5 大真缺口（拒绝粉饰，逐项清零）
1. **薄课/空壳正课**：`78` 门原生课里有 **`609` 节正课正文 `< 260` 纯文本字符**（不含附录）！最重灾区：`adult-socialization-maturity-course`（29 节）、`software-testing-automation-course`（28 节）、`mobile-app-qa-appium-maestro-perf`（24 节）、`game-server-netcode-sync-anticheat`（24 节）、`career-interview-ai-portfolio`（23 节）、`game-design-economy-level-math`（23 节）、`github-tools-mastery`（22 节）、`api-load-testing-k6-jmeter-pytest`（21 节）、`vulkan-metal-dx12-modern-gpu`（20 节）。
2. **可运行实战工程脱节**：`projects/` 下已有 **4 套带 `README.md` 的可运行实战工程**（`taskhub-fullstack`、`backend-auth-outbox-starter`、`ai-rag-eval-starter`、`binary-app-auditor`），但全站求职课只有 **`10` 门**挂接了它们，**`176` 门求职课未提及**！另 `projects/reverse-engineering-lab` 缺 `README.md`。
3. **求职路线未收尾**：`70` 条路线里仅 `2` 条（`job-prep-core`、`qa-testing-route`）包含 `career-interview-ai-portfolio`；其余 **39 条技术/产品/审计求职向路线** 末尾没有收尾到简历、STAR、模拟面试与作品集课！
4. **手机端超宽 ASCII 框图**：**`25` 门课程** 含单行宽度 `> 96` 字符的 ASCII 框图，窄屏手机需横向拖拽阅读体验差。
5. **官方权威链接缺失**：`courses.manifest.json` 有 **`27` 门课程** 的 `official_links` 为空（多集中在 `start`/`life`/`english`），不利于自学查证与防过时。

### 绝对红线（PM 终审一票否决）
1. **严禁脚本 Mad-Libs 灌水 / 套话凑字数**！Round 2 的教训是硬红线：
   - 严禁出现 `"结合本节主题"`、`"对照本课核心目标"`、`"从输入到输出的完整闭环"`、`"最小可验证闭环"`、`"把本节拆成可复用模块"` 等万能废话；
   - 每节深写必须紧扣**本节标题与所属技术/场景**，给出具体：**① 大白话为什么需要它（生活/职场类比）**、**② 最小可运行代码/命令/模板/对话话术/动作要领**、**③ 1 个新手最易踩的真坑（含错 vs 对对比）**、**④ 可自查的验收产出（如运行输出/检查清单）**；
   - 正课扩写目标：**每节纯文本 `≥ 380` 字符且不超过 `1,800` 字符**，避免水文和塞满无意义空表！
2. **总仓体积硬上限**：当前 `97.08 MB`，本轮完成后 **严禁超过 `100.5 MB`**！
3. **严禁触碰 18 门镜像 / 数据驱动课**（`practical-english-course` + 17 门 `source_dir != null` 镜像课）与 `C:\Users\11154\.gemini\antigravity\scratch`！
4. **保活红线**：用 `hobby_book_builder.py` 重建 HTML 后，必按 `<article\b[^>]*\bid="lesson-N"[^>]*>` 精准回注全部 **`<figure class="ztjh-inline-illus">`** 与 **`.prereq-card`**，再跑 `inject_origins.py` 保活 `353/353` 起源卡；**严禁降级 `unified-theme.css?v=20`、`reader-chrome.js?v=13`、`course.css?v=11`、`course.js?v=10`！**
5. **严禁**：`git add` / `git commit` / `git push` / `reset --hard`、打开浏览器、新建/保留测试文件、改动 `tracks`/`order`/`prereq_level`、破坏零基础路线的起点门槛、泄露 `&lt;!--` HTML 注释、编造不存在的官方文档 URL（联网查证后再写，否则写权威机构主页）！

---

## 1. 10 大具名任务清单（与 `docs/deepseek_round6_state.json` 一一对应，78 门唯一薄课零重复）

### 【R6-T1｜软件测试 3 门与求职简历课薄课深写（4 门 · 最严重重灾区！）】
- `software-testing-automation-course`（28 节）
- `api-load-testing-k6-jmeter-pytest`（21 节）
- `mobile-app-qa-appium-maestro-perf`（24 节）
- `career-interview-ai-portfolio`（23 节）
- **额外要求**：`career-interview-ai-portfolio` 的关键课必须把简历模板、STAR 量化写法、作品集 README 骨架、AI 时代面试追问与 `projects/` 4 套工程实例打通；软件测试 3 门给出真实 Pytest/Playwright/k6/JMeter/Appium/Maestro 最小可跑脚本与断言示例。

### 【R6-T2｜前端性能、K8s 运维、GitLab 与安全薄课深写（12 门）】
- `github-tools-mastery`（22）、`frontend-perf-core-web-vitals`（13）、`kubernetes-sre-course`（9）、`gitlab-bitbucket-gitea-selfhost`（9）、`frontend-testing-playwright-vitest`（6）、`auth-security-iam-course`（5）、`enterprise-secops-course`（5）、`blockchain-web3-course`（5）、`uniapp-taro-cross-platform-course`（4）、`backend-business-patterns-course`（4）、`code-review-engineering-collaboration`（4）、`webpack-build-course`（3）
- **额外要求**：精确对照 `thin_lesson_map` 补齐真实命令、YAML/配置片段、排障思路与正反对比（严禁写已废弃的 `CentOS 7`、`Ingress-nginx` 旧默认或未标历史的 `Node 16/18`）。

### 【R6-T3｜后端排障、Rust/Kotlin、高并发与逆向安全薄课深写（12 门）】
- `backend-perf-troubleshooting-course`（2）、`kotlin-zero-to-job`（1）、`web-scraping-compliance-course`（1）、`rust-systems-course`（1）、`high-concurrency-net-io-course`（1）、`distributed-systems-consensus-course`（1）、`zero-trust-wireguard-ipv6-networking-course`（1）、`applied-cryptography-encoding-course`（1）、`reverse-engineering-zero-foundation`（1）、`windows-internals-dfir-course`（1）、`desktop-binary-analysis-defense-course`（1）、`android-reverse-engineering-lab`（1）
- **额外要求**：逐课补透「现象 → 排查命令 → 根因解释 → 修复方案」，逆向/安全课严格保持合法防御与教学红线。

### 【R6-T4｜client 移动 / 游戏 / 图形 / 车载薄课深写（10 门）】
- `game-server-netcode-sync-anticheat`（24）、`game-design-economy-level-math`（23）、`vulkan-metal-dx12-modern-gpu`（20）、`spatial-3d-blender-xr`（18）、`game-client-platforms-course`（18）、`godot-4-indie-game-dev`（17）、`unreal-engine-5-blueprint-cpp`（12）、`graphics-shader-webgl-course`（11）、`autosar-qnx-hypervisor-course`（1）、`automotive-electronics-adas`（1）
- **额外要求**：给出真实的数值公式/状态同步对比（帧同步 vs 状态同步）、Shader/GDScript/C++/Blueprint 最小片段、新手常见性能崩点与排查表。

### 【R6-T5｜ai 大模型 / Agent / 数据薄课深写（13 门）】
- `ai-video-consistency-course`（5）、`vibe-coding-course`（4）、`comfyui-workflow-mastery`（4）、`data-engineering-warehouse`（4）、`ai-ml-zero-foundation`（3）、`classic-ml-xgboost-course`（3）、`n8n-dify-coze-workflow-course`（2）、`mcp-a2a-agent-evals-course`（2）、`cs-math-logic-foundation`（2）、`dsa-algorithms-course`（2）、`pytorch-ai-engineering-course`（1）、`transformer-huggingface-course`（1）、`rl-llm-alignment-course`（1）
- **额外要求**：同步 2026 基线（`LangGraph` / `OpenAI Agents SDK` / `Claude Agent SDK` / `Google ADK` / `Microsoft Agent Framework` / `CrewAI` / `Mastra` / `PydanticAI`），给出真实输入输出样例、评测指标与失败回退策略。

### 【R6-T6｜hw 硬件 / 嵌入式 / 物联网薄课深写（4 门）】
- `drone-uav-course`（3）、`electronics-circuits-foundation`（2）、`semiconductor-chip-dev-course`（2）、`led-matrix-marquee-rgb-course`（2）
- **额外要求**：强化接线安全、供电计算、常见烧板/闪烁/飞控失控坑点与排查口诀（`led-matrix-marquee-rgb-course` 保持 220V 安全红线与 S3 安全引脚表）。

### 【R6-T7｜start / biz / finance 薄课深写（16 门 · 去空壳、补真话术与算例）】
- `adult-socialization-maturity-course`（29）、`reverse-thinking-inversion-course`（19）、`audit-zero-to-pro`（18）、`relationship-marriage-boundaries-course`（14）、`business-model-zero-to-master-course`（13）、`workplace-upward-mgmt-course`（11）、`sales-zero-to-master-course`（11）、`systems-thinking-structured-course`（10）、`public-speaking-impromptu-course`（7）、`eq-expression-eye-voice-course`（6）、`ai-product-manager-course`（4）、`finance-macro-economics-course`（4）、`workplace-comm-ppt-course`（2）、`negotiation-nvc-comm`（2）、`entrepreneurship-readiness-course`（1）、`org-structure-roles-raci-course`（1）
- **额外要求**：这类软技能/商业课最忌假大空鸡汤！每节必须有**具体生活/职场/审计/销售场景 + 错/对原话对比表（或真实数字算例，如毛利/底稿/ROI）+ 立即可做的 5 分钟小练习**。

### 【R6-T8｜life 生活 / 运动 / 棋牌薄课深写（7 门 · 补动作要领与实战牌型）】
- `scientific-parenting-family-edu-course`（18）、`zipai-paohuzi-zero-to-pro`（16）、`mahjong-zero-to-pro`（14）、`travel-planning-safety-course`（10）、`wardrobe-style-course`（9）、`hiking-zero-to-pro`（2）、`first-aid-cpr-sleep-health`（2）
- **额外要求**：育儿/急救给明确年龄段/红线警示（不构成医疗诊断）；字牌/麻将给**具体手牌示例、算胡/舍牌对比**；穿搭/徒步/旅行给**清单、尺寸/温度/路线安全参数**。

### 【R6-T9｜手机端超宽 ASCII 框图瘦身（25 门 · `> 96` 字符 → `≤ 72` 字符）】
- 按 `docs/deepseek_round6_state.json` `R6-T9` 队列的 **25 门原生课**，把单行宽度 `> 96` 字符（按 ASCII=1 / 中文=2 估算展示宽或纯字符长度均压至 `≤ 72` 字符宽）的 `<pre>` ASCII 框图重排为**窄屏友好竖向流程图 / 分段小框**，严禁丢掉原有信息！

### 【R6-T10｜求职闭环收口：4 套 `projects/` 挂接 + 39 条路线收尾求职课 + 27 门官方链接】
1. **挂接 `projects/` 可运行实战工程**：
   - 在**原生相关课程的实战/收尾课**中以自然相对链接（或清晰目录说明）挂接对应工程（目标：核心求职课挂载覆盖从 `10` 门提升至 **≥ `45` 门**）：
     - `projects/taskhub-fullstack/` → 前端/Vue/React/Next/Node/TS/全栈/测试课（如 `typescript-vue3-course`、`react-core-course`、`react-nextjs-echarts-course`、`frontend-testing-playwright-vitest`、`software-testing-automation-course`、`career-interview-ai-portfolio` 等）
     - `projects/backend-auth-outbox-starter/` → Java/Go/Python/PHP/C#/安全/鉴权/分布式事务/后端模式/压测课（如 `java-core-se-course`、`go-backend-course`、`python-zero-to-job`、`auth-security-iam-course`、`backend-business-patterns-course`、`api-load-testing-k6-jmeter-pytest`、`career-interview-ai-portfolio` 等）
     - `projects/ai-rag-eval-starter/` → AI/LLM/Agent/RAG/MCP/Prompt/评测/数据工程课（如 `ai-app-architecture-llmops-gateway-course`、`mcp-a2a-agent-evals-course`、`n8n-dify-coze-workflow-course`、`data-engineering-warehouse`、`pytorch-ai-engineering-course`、`career-interview-ai-portfolio` 等）
     - `projects/binary-app-auditor/` → 逆向/安全/DFIR/移动端安全/SecOps 课（如 `reverse-engineering-zero-foundation`、`android-reverse-engineering-lab`、`desktop-binary-analysis-defense-course`、`enterprise-secops-course`、`career-interview-ai-portfolio` 等）
   - 检查 `projects/reverse-engineering-lab/` 内容，为其补充一份纯防御教学视角的简明 `README.md`（若目录为空或含受限内容则仅写说明并在最终报告标注）。
2. **为 39 条求职向路线末尾追加 `career-interview-ai-portfolio`**（修改 `data/courses.manifest.json` 的 `roadmaps[*].steps`，**严禁改动任何路线的起点课程与顺序！仅在末尾追加，且避免重复！**）：
   - `server-backend-mastery`, `modern-backend-frameworks`, `server-backend-advanced`, `java-backend`, `java-web-fullstack`, `java-backend-cloud`, `frontend-miniprogram`, `product-design`, `python-go-cloud`, `desktop-cross-platform`, `node-ai`, `ai-power-user`, `embedded-sys`, `embodied-iot-drone`, `mobile-client`, `mobile-cross-av`, `game-dev`, `cloud-native-rust`, `data-eng-ai-infra`, `ai-deep-stack`, `engineering-mastery`, `graphics-3d-xr`, `reverse-binary-defense`, `reverse-engineering-five-steps`, `audit-career-path`, `android-aosp-bsp-path`, `esp32-ai-voice-maker-pro`, `indie-hacker-global-fullstack`, `ai-enterprise-security-compliance`, `iot-zero-to-architect-fullpath`, `node-ts-fullstack`, `python-web-fullstack`, `go-cloud-native-microservices`, `ai-app-fullstack`, `android-app-to-bsp`, `cpp-qt-embedded-path`, `wechat-ecosystem-fullpath`, `php-indie-site-overseas`, `smart-hardware-mass-production`
   - （注：加上已包含的 `job-prep-core` 与 `qa-testing-route`，合计 **41 条** 职业向路线全部实现「学习 → 工程 → 面试求职」闭环！）
3. **补齐 `27` 门课程的 `official_links`**：
   - 按 `R6-T10` 队列在 `data/courses.manifest.json` 中补齐真实可信的官方/权威文档链接（如 `MDN`、`W3C`、`NIST`、`WHO`、`CDC`、`中国红十字会`、`国家卫健委`、`国家市场监管总局`、`裁判文书网/12315`、`Figma Docs`、`Electron Docs`、`Tauri Docs`、`飞书/钉钉/企微开放平台`、`Cambridge Dictionary` 等；**严禁编造具体死链深层路径，拿不准的先联网验证或填稳定根域名官方文档**）。

---

## 2. 强制「三次独立自检（Triple-Pass）」与自治收尾

```text
FOR task_id IN [R6-T1 .. R6-T10]:
  Pass 1（精写与挂接）:
    - 备份课程全部 <figure class="ztjh-inline-illus"> 与 .prereq-card
    - 仅精写 docs/deepseek_round6_state.json thin_lesson_map 列出的薄课（或执行 T9 框图瘦身 / T10 闭环挂接）
    - 重建 HTML -> 精准按 <article id="lesson-N"> 回注图解与前置卡 -> 确认 unified-theme.css?v=20 & reader-chrome.js?v=13
  Pass 2（质量与防作弊独立复查）:
    - 重跑薄课扫描：本批课程 <260 字正课数下降至 0（或极少数纯目录/过渡课逐一说明原因）
    - 扫描 R2 黑名单套话、跨课模板重复段落、虚构补丁号、&lt;!-- 泄漏、隐私敏感词 = 0
    - T9 复查：本批 >96 字符宽框图归零；T10 复查：official_links 缺失归零、41 条求职路线收尾 career-interview-ai-portfolio
  Pass 3（结构与体积保活复查）:
    - 校验 inline_illus=329、origin_cards=353、cards==toc==total、ztjh-deepdive open=72、0 外链脚本
    - 校验 18 门镜像课零改动、总仓库体积 ≤ 100.5 MB
    - 更新 docs/deepseek_round6_state.json（移入 done，写入 course_checks[slug] 真实前后字数统计）
    - 立刻推进下一任务，绝不中途停下找用户或 PM 确认！

FINALIZE（全部 R6-T1 ~ R6-T10 完成后一次性执行）:
  1. python -B E:\ZeroToJobHub\scripts\inject_origins.py
  2. python -B E:\ZeroToJobHub\scripts\build_catalog.py
  3. python -B E:\ZeroToJobHub\scripts\release_check.py --check-only
  4. python -B E:\ZeroToJobHub\scripts\verify_hub.py
  5. 写入 E:\ZeroToJobHub\docs\DEEPSEEK_ROUND6_FINAL_REPORT_2026-12-31.md
     （含：609 节薄课修复前后对比表、R2 套话扫描=0 证明、25 门超宽 ASCII 修复结果、
       projects/ 挂接覆盖清单、41 条求职路线闭环确认、27 门 official_links 明细、
       总仓库体积变化、18 门镜像零篡改声明、verify_hub.py 原样输出）
  6. 至此才一次性通知用户：「R6-T1 ~ R6-T10 全部完成并完成三次自检，请 PM 终审」。
```
