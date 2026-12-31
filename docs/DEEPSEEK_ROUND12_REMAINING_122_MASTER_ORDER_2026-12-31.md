# DeepSeek 第十二轮主控总任务单：其余 `122` 门原生技术课补齐「Lv1 跑通 → Lv2 大厂分层 → Lv3 准上线加固」（R12-T1 ~ R12-T12）

> **状态**：`READY_AFTER_R11`（**必须等第十一轮 `R11` 全部完成并通过 `verify_hub.py` 后再启动！严禁与 `R11` 并行写同一仓库！**）  
> **核心目标**：补齐全站 `199` 门原生技术课中**不在 `R11` 里的其余 `122` 门**（`dev` 55 + `client` 21 + `ai` 26 + `hw` 20），使全站 **`199 / 199` 门原生技术课 100% 达到「零基础可跑 → 正规大厂分层 → 准上线加固」统一标准！**

---

## 0. 开工前置与 PM 实测基线（Gate 0）

- **启动前提检查**：确认 `docs/DEEPSEEK_ROUND11_FINAL_REPORT_2026-12-31.md` 已落盘且 `verify_hub.py` 为 `PASS`；**严禁回退或改写 `R11` 的 `77` 门！**
- **PM 实测 `122` 门缺口**（逐门精确标记已写入 `docs/deepseek_round12_state.json` `course_info`）：
  - **缺 `<pre>` 代码**：**`73` 门**（`has_code=false` → 需完整补齐 `Lv1 + Lv2 + Lv3`）
  - **已有 `<pre>` 代码**：**`49` 门**（`has_code=true` → **保留现有好代码！仅补缺失的 `Lv2` 大厂分层目录树/增量代码 与/或 `Lv3` 准上线加固门禁，严禁重复堆代码！**）
  - **缺正规大厂分层目录树**：**`119 / 122` 门**（`has_tree=false`）
  - **缺准上线加固清单**：**`48 / 122` 门**（`has_prod=false`）

---

## 1. 多代理并行拓扑（5 条纯领域泳道 · 零文件重叠）

| 角色 | 负责范围 | 写入权限 | 严禁触碰 |
|---|---|---|---|
| **Worker-A** | `R12-T1`（dev 14）+ `R12-T2`（dev 14）= **`28` 门** | 仅自己队列 `courses/<slug>/` | 其他 Worker 课、`R11` 77 门、`manifest`/`catalog`/`index.html`、`18` 镜像课 |
| **Worker-B** | `R12-T3`（dev 14）+ `R12-T4`（dev 13）= **`27` 门** | 仅自己队列 `courses/<slug>/` | 同上 |
| **Worker-C** | `R12-T5`（client 11）+ `R12-T6`（client 10）= **`21` 门** | 仅自己队列 `courses/<slug>/` | 同上 |
| **Worker-D** | `R12-T7`（ai 13）+ `R12-T8`（ai 13）= **`26` 门** | 仅自己队列 `courses/<slug>/` | 同上 |
| **Worker-E** | `R12-T9`（hw 10）+ `R12-T10`（hw 10）= **`20` 门** | 仅自己队列 `courses/<slug>/` | 同上 |
| **Researcher** | 联网查证各栈最新官方 API / 目录惯例 / 依赖写法 | **只读**（仅向 Worker 提供依据与 URL） | 不改文件 |
| **QA-Inspector** | `R12-T11` 三次独立审查 + 退回返工 | 仅审验并退回对应 Worker 修复 | 不放过缺陷 |
| **Final-Integrator** | `R12-T12` **串行总收口**（等 A–E 与 QA 全过再跑！） | `inject_origins.py` → `build_catalog.py` → `release_check.py --check-only` → `verify_hub.py` + `state.json` + 终审报告 | 禁改 `18` 镜像课 |

> **目标节定位**：优先增强 `docs/deepseek_round12_state.json` 中每门课指定的 `target_lid`（即该课现有的毕业实战/综合实战课，或最后一节正课末尾），**不新加空壳课节号**！

---

## 2. 按缺口差异化补齐规则（零灌水 · 不重复造轮子）

### 情况 A｜`has_code == false`（`73` 门）→ 完整补齐 `Lv1 + Lv2 + Lv3`
1. **Lv1｜零基础最小版（10 分钟跑通）**：1 句目标 + exact 建文件命令与最低版本 + **25–65 行完整可复制 `<pre><code>`（关键行中文注释，禁 `TODO`/`...`/`此处省略`，语言 100% 匹配课程）** + 运行命令与真实预期输出 + **1 个故意改错真实坑（报错→原因→1 行修法）**。
2. **Lv2｜进阶升级 + 正规大厂分层目录树（`≤72` 列）**：
   - Java/Spring：`controller / service / repository / dto / entity / config / exception`
   - Go：`cmd/<app>/ + internal/{handler,service,store,middleware,config}/`
   - Python：`app/{api,services,repositories,schemas,core}/`
   - 前端/端侧：`src/features/<mod>/{ui,state,api,types}` + `shared/`
   - 嵌入式/STM32/ESP32：`app/ + drivers/ + bsp/ + protocol/ + config/`
   - AI/数据：`pipelines/ + prompts/ + evals/ + serving/ + configs/`
   - 云/运维/K8s：`infra/ + k8s/{base,overlays/{dev,prod}}/ + .github/workflows/`
   - 另附 **15–45 行关键增量 `<pre><code>`**（DTO/Entity 分离、幂等、并发锁、超时重试、事务索引、限流、DMA/中断安全、评测回归或 TLS/鉴权校验）。
3. **Lv3｜准上线加固清单（5–7 条真标准）**：配置密钥隔离（`.env.example`/`.gitignore`）、结构化日志+`request_id`/`trace_id`+脱敏+`/healthz`、超时/幂等/退避/`SIGTERM` 优雅停机、SQL 参数化/校验/限流/最小权限（或硬件 `WDT`+`RDP`+低压限流）、CI 门禁与回滚思路 + **2 条可测验收标准 + 1 句简历量化描述**。

### 情况 B｜`has_code == true`（`49` 门）→ **保留现有代码，精准补缺！**
- 保留该节原有可运行 `<pre><code>`，**仅补充缺失的**：
  - 若 `has_tree == false`：补 **大厂标准分层目录树（`≤72` 列）** + 分层职责短表（3 行）+ 15–35 行关键分层/加固增量代码（若原代码已含则免重复）；
  - 若 `has_prod == false`：补 **Lv3 准上线加固清单（5–7 条）** + **1 句简历量化描述**；
  - 若缺「故意改错看 1 个真坑」或预期输出，顺手补齐 1 条（不重复啰嗦）。

---

## 3. 安全、质量、保活绝对红线（PM 终审一票否决）

1. **最终目标**：`R12` 完成后，连同 `R11` 的 `77` 门，全站 **`199 / 199` 门原生技术课**全部拥有：真实 `<pre>` 代码、大厂分层目录树（`≤72` 列）、准上线加固清单、预期输出与真坑排查！
2. **严禁跨课复制粘贴模板代码**（`≥3` 门重复代码块 = **`0`**！）；严禁 `TODO` / `...` / `此处省略` / 捏造 API 或补丁号！
3. **安全零容忍**：SQL 100% 参数化、零硬编码真实密钥、禁教关防火墙/公网裸露 `3306`/`6379`/`1883`、`RDP L2` 调试板误导、`strcpy`/`sprintf` 当正例、未授权渗透/破解代码；硬件课严守 `220V`/`380V`、`3.3V` 防烧、`BKIN` 与低压限流红线！
4. **资产与体积保活**：
   - 重建 HTML 后精准回注 **`ztjh-inline-illus`（`329`）**、**`.prereq-card`（`335`）**、挂件与 **`origin_cards`（`353`）**；保持 `ztjh-deepdive open = 72`、`cards == toc == total`、`v20/v13` 未降级、`0 &lt;!--` 泄漏、`0` 断链！
   - `courses/` 总体积增量 **`≤ +6.0 MB`（较 `R11` 完工值）**，绝对上限 **`≤ 109.5 MB`**！
5. **硬禁令**：严禁修改 `18` 门镜像/数据驱动课与 `scratch` 原目录；严禁修改 `R11` 已验收的 `77` 门；严禁改 `tracks`/`order`/`roadmaps`/`course-origins.json`；严禁 `git add`/`commit`/`push`/`reset --hard`、开浏览器、向仓库保留 `test_*.py` / `*.test.*` / `*.spec.*` 测试文件！

---

## 4. 强制「三次独立检查（Triple-Pass）」与最终交付

- **Pass 1（完整度 & 运行验证）**：`122 / 122` 门逐门核查 `Lv1/Lv2/Lv3` 齐备、`<pre>` 语言匹配、目录树 `≤72` 列、无 `TODO`/`...`；本机有运行时（Python/Node/GCC/javac）的样本尽量在临时目录实跑验证（跑完即删，不进仓库！）。
- **Pass 2（安全、反复制 & 零基础可读性）**：SQL 参数化、零密钥、无安全反例当正例、关键行中文注释清晰、跨 `≥3` 门重复代码块 = `0`、硬件与免责红线零删减。
- **Pass 3（资产与全站门禁）**：`Final-Integrator` 串行执行 `inject_origins.py` → `build_catalog.py` → `release_check.py --check-only` → `verify_hub.py`（全 `PASS`），确认 `329` 图解、`353` 起源卡、`72` open、`18` 镜像零改动、体积达标。
- 写入 `E:\ZeroToJobHub\docs\DEEPSEEK_ROUND12_FINAL_REPORT_2026-12-31.md`（含 **3 门不同领域原文抽样**、**实机跑通 vs 未实机编译工具链清单**、`verify_hub.py` 原样输出、`199 / 199` 总达标声明），最后一次性通知用户：「R12-T1 ~ R12-T12 全部完成并完成三次自检，请 PM 终审」。
