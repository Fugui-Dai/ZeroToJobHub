# DeepSeek 第十一轮主控总任务单：`77` 门技术课「带零基础手把手写代码 · 毕业实战项目」多代理并行补齐（R11-T1 ~ R11-T10）

> **状态**：`READY_FOR_DEEPSEEK`（**全部 `R11-T1 ~ R11-T10` 清空并完成至少 3 次独立检查前，严禁中途停下找用户或 PM 确认！**）  
> **PM 实测痛点**：第十轮的 **`77` 门技术课**（`dev` 44 + `client` 16 + `ai` 11 + `hw` 6）`#### 毕业最小交付` **100% 为纯文字清单（`<pre>` 代码块 = `0` / `77`！）**——零基础用户根本不知道从哪一行建文件、写什么代码、跑什么命令、看到什么输出才算对！  
> **核心目标**：把这 `77` 门技术课的毕业项目全部升级为 **「零基础照着敲就能跑通的完整代码实战」**，允许 DeepSeek **多开子代理并行分工、查资料、三次独立自检、最终总收口**！

---

## 0. 多代理并行拓扑与零冲突铁律

| 角色 | 负责范围 | 写入权限 | 严禁触碰 |
|---|---|---|---|
| **Worker-A** | `R11-T1`（11 门）+ `R11-T2`（11 门） | 仅自己队列的 `22` 个 `courses/<slug>/` | 其他 Worker 课程、`manifest`、`catalog`、`index.html`、镜像课 |
| **Worker-B** | `R11-T3`（11 门）+ `R11-T4`（11 门） | 仅自己队列的 `22` 个 `courses/<slug>/` | 同上 |
| **Worker-C** | `R11-T5`（8 门）+ `R11-T6`（8 门） | 仅自己队列的 `16` 个 `courses/<slug>/` | 同上 |
| **Worker-D** | `R11-T7`（11 门）+ `R11-T8`（6 门） | 仅自己队列的 `17` 个 `courses/<slug>/` | 同上 |
| **Researcher** | 查证各语言最新官方 API/依赖写法 | **只读**（仅向 Worker 提供查证结果与官方 URL） | 不直接改文件 |
| **QA-Inspector** | `R11-T9` 三次独立审查 + 退回修复 | 审查后退回对应 Worker 修复 | 不跳过缺陷 |
| **Final-Integrator** | `R11-T10` **串行总收口**（等 Worker A–D 与 QA 全过再动！） | `inject_origins.py` → `build_catalog.py` → `release_check.py --check-only` → `verify_hub.py` + 终审报告 + `state.json` | 禁改 `18` 门镜像课 |

> **关键防冲突提醒**：若当前 DeepSeek 客户端**不支持**同时写多进程共享状态文件，则 **Worker 各自只在自己课程目录施工**，等 4 位 Worker 全部返回后再由 **Final-Integrator** 统一更新 `docs/deepseek_round11_state.json` 并跑 `build_catalog.py`！**绝不允许多个代理并发写入 `courses.manifest.json` / `index.html` / `catalog.js`！**

---

## 1. 每门技术课必填「三级渐进 · 零基础 → 大厂分层结构 → 准上线标准」

将原有纯文字 `#### 毕业最小交付` **原位升级**为 **「Lv1 入门能跑 → Lv2 进阶 + 正规大厂目录结构 → Lv3 准上线加固」**（**不新加空壳节号、不删除原有分型验收要点，严禁保留 `TODO` / `...` / `此处省略` 占位！**）：

1. **做什么（1 句人话）**：跑完后能亲眼看到什么结果（例：*“输入 10 条模拟订单，自动算复式借贷平衡 + 拦截不平衡分录 + 输出留存率”*）。
2. **Lv1｜零基础最小版（10 分钟跑通，建立正反馈！）**：
   - **第 1 步｜建目录与文件（Exact CLI 命令）**：Windows / macOS・Linux 通用的建文件与最低运行版本（如 `JDK 21` / `Python 3.12` / `Go 1.22+` / `Node 22 LTS` / `Rust 2024` / `Flutter 3.x`）。
   - **第 2 步｜可复制即跑的最小完整代码（≥1 个 `<pre><code>`，25–65 行，带关键行中文注释！）**：
     - **语言必须 100% 匹配该课主题！**（Java→Java 21；TS/前端/uni-app→TS/JS；Go→Go；Rust→Rust；SQL→SQL；Flutter→Dart 3；HarmonyOS→ArkTS；Android/AOSP→Kotlin/C++/Shell/`Android.bp`；游戏/图形→GDScript/C#/GLSL/HLSL/C++；AI/ML/数据→Python；FPGA→Verilog/SystemVerilog；硬件/无线/物联网→Arduino C++/ESP-IDF C/Python；安全/逆向→Python 防御脚本或合规静态检查命令；K8s/运维/GitOps→YAML/Shell/Dockerfile！）
     - **每段关键代码必须注释“为什么这么写”**，绝不贴 500 行工程垃圾！
   - **第 3 步｜运行命令与预期输出**：exact 运行命令 + **1 段真实格式的预期终端/JSON/表格输出**。
   - **第 4 步｜故意改错看坑（1 个真实报错 + 1 行修法）**：报错原文/现象 → 原因 → 1 行修法。
3. **Lv2｜进阶升级 + 正规大厂目录结构（加真难度 & 工业级组织！）**：
   - **大厂标准分层目录树（`≤72` 列）**，按该栈真实规范组织（例：
     - **Java/Spring Boot**：`controller / service / repository / dto / entity / config / exception`
     - **Go**：`cmd/<app>/ + internal/{handler,service,store,middleware,config}/`
     - **Python/FastAPI**：`app/{api,services,repositories,schemas,core}/`
     - **前端/Flutter/RN/HarmonyOS**：`src/features/<mod>/{ui,state,api,types}` + `shared/`
     - **嵌入式/STM32/ESP32**：`app/ + drivers/ + bsp/ + protocol/ + config/`
     - **AI/数据**：`pipelines/ + prompts/ + evals/ + serving/ + configs/`
     - **云/运维/K8s**：`infra/terraform/ + k8s/base/ + k8s/overlays/{dev,prod}/ + .github/workflows/`
   ）
   - **关键增量代码（15–45 行 `<pre><code>`，带中文注释）**：升级 1–2 个真工程能力（如：`DTO`/`Entity` 分离、统一错误码、幂等去重、并发锁、退避重试、联合索引或事务、限流与超时、DMA/中断安全、评测回归、权限与 TLS 校验等）。
4. **Lv3｜准上线加固清单（Production Readiness Gate · 5–7 条真标准）**：
   - **配置与密钥**：`.env.example` + `.gitignore`，零硬编码
   - **可观测与健康检查**：结构化 JSON 日志 + `request_id`/`trace_id` + 敏感字段脱敏 + `/healthz`
   - **稳定性**：超时（Timeout）、幂等键、指数退避重试、优雅停机（`SIGTERM`）
   - **安全与硬件底线**：SQL 参数化、入参校验、限流/CORS 白名单、最小权限（非 root / `WDT` + `RDP` + 低压限流）
   - **交付与回滚**：CI 静态检查门禁 + 版本号与回滚动作（仓库 `projects/` 有对应多文件参考工程时顺手挂接！）
   - 收尾附 **2 条可测验收标准 + 写进简历的 1 句量化描述**！

---

## 2. 10 大具名任务（对应 `docs/deepseek_round11_state.json`，精确 `77` 门零重复）

- **【R11-T1｜Worker-A：`dev` 前端/Java/数据库/安全（11 门）】**
- **【R11-T2｜Worker-A：`dev` 架构/支付/高并发/分布式（11 门）】**
- **【R11-T3｜Worker-B：`dev` 其余核心工程 批 A（11 门）】**
- **【R11-T4｜Worker-B：`dev` 其余核心工程 批 B（11 门）】**
- **【R11-T5｜Worker-C：`client` 移动/跨端/AOSP（8 门）】**
- **【R11-T6｜Worker-C：`client` 游戏/图形/音视频（8 门）】**
- **【R11-T7｜Worker-D：`ai` 大模型/算法/数据（11 门）】**
- **【R11-T8｜Worker-D：`hw` 硬件/芯片/FPGA/无线（6 门）】**
- **【R11-T9｜QA-Inspector：三次独立全检与退回返工】**
- **【R11-T10｜Final-Integrator：串行重建收口 + 终审报告】**

---

## 3. 安全、语法、保活绝对红线（PM 终审一票否决）

1. **代码块覆盖率硬指标**：`77 / 77` 门课的 `#### 毕业最小交付` **必须包含 `Lv1` 入门完整代码 + `Lv2` 正规大厂目录树与进阶增量代码（共 `≥ 2` 个真实 `<pre><code>` 代码块）+ `Lv3` 准上线加固清单 + 预期输出 + 1 个真实报错与修法 + 简历量化句！**
2. **严禁伪代码与占位符**：禁止 `TODO`、`...`、`// 此处省略`、`pass # implement me`、捏造不存在的包名/API 或未核实补丁号！能用本地编译器/解释器实跑验证的（如 Python/Node/GCC/javac），优先跑通再贴预期输出；本机无工具链的（如 Go/Flutter/Verilog/FPGA），做严格人工语法与 API 查证并如实写入报告「未实机编译项」！
3. **安全零容忍**：
   - **SQL 100% 参数化**（禁止字符串拼接！）
   - **零硬编码真实密钥/Token/密码**（一律用环境变量或占位符 `REPLACE_WITH_...`）
   - **禁止教关防火墙、公网裸露 `3306`/`6379`/`1883`、`RDP Level 2` 调试板开启、`strcpy`/`sprintf` 当正例、未授权渗透/外挂/破解代码**！
   - 硬件课严守 `3.3V` 防烧、`220V` 隔离与低压限流调试安全红线！
4. **结构与资产保活**：
   - 每门课重建 HTML 后必须精准回注原有 **`ztjh-inline-illus`（全局 `329`）**、**`.prereq-card`（`335`）**、**挂件**与 **`origin_cards`（`353`）**；保持 `ztjh-deepdive open = 72`、`cards == toc == total`、`v20/v13` 未降级、`0 &lt;!--` 泄漏、**`0` 跨课复制模板代码**！
   - `courses/` 总体积上限：**`≤ 103.5 MB`**（当前 `99.53 MB`）。
5. **硬禁令**：严禁修改 **`18` 门镜像/数据驱动课**与 `scratch` 原目录；严禁改 `tracks`/`order`/`roadmaps`/`course-origins.json`；严禁 `git add`/`commit`/`push`/`reset --hard`、开浏览器、向仓库保留 `test_*.py` / `*.test.*` / `*.spec.*` 测试文件！

---

## 4. 强制「三次独立检查（Triple-Pass）」与交付

- **Pass 1（完整度与语言匹配）**：`77 / 77` 门 `毕业最小交付` 均含 **Lv1 入门完整代码 + Lv2 大厂目录树（`≤72` 列）与进阶增量代码（共 `≥2` 个 `<pre>`，无 `TODO`/`...`）+ Lv3 准上线加固清单**、建目录命令、预期输出、1 个真实报错/修法；代码语言 100% 匹配课程；**Python/JS 等本机有运行时的样本尽可能临时目录实测（跑完删临时文件，不进仓库！）**。
- **Pass 2（安全、事实与零基础可读性）**：逐门检查 SQL 参数化、无硬编码密钥、无危险反例当正例、关键行中文注释清晰、新手能懂“为什么要这一行”、无跨课复制粘贴同一段代码（`≥3` 门重复代码块 = `0`！）。
- **Pass 3（结构、资产与全站门禁）**：`Final-Integrator` 串行执行 `inject_origins.py` → `build_catalog.py` → `release_check.py --check-only` → `verify_hub.py`（全部 `PASS`），确认 `329` 图解、`353` 起源卡、`72` open、`18` 门镜像零改动、`courses/ ≤ 103.5 MB`。
- 写入 `E:\ZeroToJobHub\docs\DEEPSEEK_ROUND11_FINAL_REPORT_2026-12-31.md`（必附 **3 门不同语言课程的完整代码实战原文抽样**、**实测跑通 vs 未实机编译工具链清单**、`verify_hub.py` 原样输出），最后一次性通知用户：「R11-T1 ~ R11-T10 全部完成并完成三次自检，请 PM 终审」。
