# DeepSeek 第二轮主控总任务单：全站 358 门课程对标有道云标准补强自治轮询（2026-12-31）

> **状态**：`READY_FOR_DEEPSEEK`（PM 已签发；**全部 `R2-T1 ~ R2-T10` 完成前，严禁每改完 1 个任务或 1 门课就停下来找用户或 PM 确认！**）  
> **PM（主代理）职责**：制定本总单、边界红线与 100 分验收门禁；DeepSeek 全部批次完成后，由 PM 统一终审。  
> **DeepSeek（施工方）职责**：按 `docs/deepseek_round2_state.json` 队列全程自治轮询：**「读课 → 备份图解/起源卡 → 真实施工补强 → 重建 HTML（如需）→ 回注图解与起源卡 → 100 分自检 → 失败当场自修 → 落盘检查点 → 立刻下一门」**，直到全部 10 个任务清空，最后生成总验收报告并一次性通知用户请 PM 终审。

---

## 0. 开工前置与不可越界红线（Gate 0）

### A. 现行实测基线（2026-12-31 PM 现场实测）
- **仓库根目录**：`E:\ZeroToJobHub`
- **当前规模**：**`358` 门课程**（`340` 门原生 builder 课 + `18` 门镜像/数据驱动课；`IT=215`, `hobby=143`） / **`42` 个一级扁平分类** / **`11,599` 节正课** / **`71` 条路线图** / **`96.88 MB`**
- **必须先读的 2 份权威规范**：
  1. `E:\ZeroToJobHub\docs\COURSE_AUTHORING_STANDARD.md`（全站唯一常驻编写标准）
  2. `E:\ZeroToJobHub\docs\YOUDAO_NOTE_TEMPLATE.md`（有道云笔记 1 页万能模板 + Java 基础新旧对照样板）
- **第 1 轮（2026-12-30）已达成项（本轮勿重复返工）**：
  - 旧 `ZTJH_TEXTBOOK_UPGRADE_2026_12_30` 套话块：**`0` 处**；
  - 黑名单灌水套话：**`0` 处**；
  - 悬空 `以后讲` / `TODO` / `FIXME`：**`0` 处**；
  - 11 套有道云笔记标杆核心词已基本全部落地（仅剩 `ai-app-architecture-llmops-gateway-course` 一处 `MemorySaver` vs `PostgresSaver` 注记微调）。

### B. 绝对红线（违反任意 1 条终审直接打回）
1. **严禁修改 18 门镜像 / 数据驱动课的 HTML 正文或内联 JS**：`practical-english-course` + 17 门 `source_dir != null` 镜像课（`c-zero-to-job`、`cpp-zero-to-job`、`java-mybatis-handbook`、`springboot-zero-to-job`、`mysql-zero-to-job`、`postgresql-course`、`redis-zero-to-job`、`linux-ubuntu-course`、`nginx-zero-to-job`、`docker-devops-course`、`android-framework-course`、`apple-dev-course`、`nodejs-fullstack-handbook`、`embedded-course`、`unity-3d-course`、`cocos-creator-38`、`ai-agent-course`）。**例外**：它们在 `data/course-origins.json` 中的元数据**允许且必须**在 `R2-T1~T3` 中补齐，然后统一由 `scripts/inject_origins.py` 安全注入 `<!-- ZTJH_ORIGIN_START..END -->`！
2. **严禁触碰原目录**：`C:\Users\11154\.gemini\antigravity\scratch` 零写入。
3. **严禁擅自 Git 操作**：绝不执行 `git commit`、`git push`、`git reset --hard`。
4. **严禁打开浏览器**：绝不启动有头/无头浏览器或打开任何网页（屏幕隐私）。
5. **严禁新建/保留测试文件**：绝不创建 `test_*.py`、`*.test.ts`、`*.spec.*`。
6. **严禁破坏分类与排序**：绝不改动 `data/courses.manifest.json` 中的 `tracks`（42 个）、`order`（1..358）、`prereq_level` 与 `roadmaps`（71 条）；仅当某门课正课节数变化时允许同步 `lessons` / `meta_tag`。
7. **严禁降级运行时缓存版本**：保持 `unified-theme.css?v=17`、`reader-chrome.js?v=12`、`course.css?v=11`、`course.js?v=10`。
8. **严禁模板灌水 & 严禁泄露隐私/破解链接**：
   - `version_why` / `diff_vs_prev` 必须**真实考证、紧扣该技术/学科命名与演进史**，严禁用同一句万能套话循环填表！
   - 跨课新增对比表/框图/自测题重复率必须 `< 15%`；每道自测题必须针对该课真实概念，**拒绝“请总结本课要点”这类废话题**。
   - **严禁**任何真实账号、密码、Token、API Key、手机号、个人邮箱或软件破解下载引导。
9. **严禁丢图、严禁丢起源卡、严禁写反术语或过时 API**：每次重建 HTML 必执行第 3 节「保活协议」。

---

## 1. 真实构建与校验 CLI 接口速查表（Windows PowerShell 5.1）

| 用途 | 命令（用 `;` 分隔，禁用 `&&`） |
| :--- | :--- |
| 单课重建 HTML | `python -B E:\ZeroToJobHub\scripts\hobby_book_builder.py E:\ZeroToJobHub\courses\<slug>` |
| 注入起源与版本卡 | `python -B E:\ZeroToJobHub\scripts\inject_origins.py` |
| 重建全站目录索引 | `python -B E:\ZeroToJobHub\scripts\build_catalog.py` |
| 全站静态体检 | `python -B E:\ZeroToJobHub\scripts\verify_hub.py` |
| JS 语法校验 | `node --check <file.js>` |

> 读取/校验 JSON 一律用 `python -c "import json; ..."`（避免 PowerShell 5.1 GBK 编码误报）。

---

## 2. 本轮 10 大具名任务清单（与 `docs/deepseek_round2_state.json` 一一对应）

### 【R2-T1｜起源与版本演进补强 · 核心 IT（131 门）】
- **范围**：`docs/deepseek_round2_state.json` → `tasks["R2-T1"].queue`（`dev` + `client` 组缺少 `version_why` 或 `diff_vs_prev` 的课程，含 17 门镜像课的 JSON 元数据）。
- **做法**：只编辑 `data/course-origins.json` 中对应 `items[slug]`（**严禁改动原有合法字段，严禁写入裸 Markdown 符号 `` ` `` 或 `**`**）：
  - **`version_why`**：讲清**为什么叫这个名字、为什么是当前版本号、有没有下一大版本 / 命名或协议演变规律**（如 C++11/17/20/23/26 年份制、Spring Boot 3 vs 4、K8s v1.x 三月一小版、Android API Level 与甜点代号、WebSocket RFC 6455、OAuth 2.1 等）。
  - **`diff_vs_prev`**：讲清**和前代 / 易混技术最关键的 2–4 个区别**（如 MySQL 5.7 vs 8.4 LTS、Redis 7 vs 8、Kafka KRaft vs ZooKeeper、React Native 新旧架构、Vulkan vs OpenGL ES、IPv4 vs IPv6）。
  - 纯方法论/非版本号类 IT 课（如《系统设计 10 大案例》《Code Review》），在 `version_why` 写清**为何按这套行业术语命名及演进阶段**，在 `diff_vs_prev` 对比**与传统做法/易混概念的核心差异**。
- **验收**：全部 131 门 `version_why` 与 `diff_vs_prev` 非空、无 Markdown 残渣、无跨课雷同模板句；完成后运行 `python -B E:\ZeroToJobHub\scripts\inject_origins.py` 并核验注入成功。

### 【R2-T2｜起源与版本演进补强 · AI / 硬件（62 门）】
- **范围**：`tasks["R2-T2"].queue`（`ai` + `hw` 组）。
- **重点例子**：LoRA/QLoRA、vLLM/SGLang、MCP/A2A、CUDA/Triton、STM32、FreeRTOS、Matter/LoRa/Zigbee、Modbus/OPC UA、ROS 2 vs ROS 1、PLC/SCADA、ESP32-IDF v5 vs v4。
- **验收**：同 `R2-T1`，完成后运行 `inject_origins.py`。

### 【R2-T3｜起源与版本演进补强 · 通识 / 商业 / 财法 / 生活（142 门）】
- **范围**：`tasks["R2-T3"].queue`（`start` + `biz` + `finance` + `life` 组）。
- **做法**：非软件版本课不许硬编假版本号！`version_why` 讲清**该学科/流派/标准/工具的命名来源与现代版本基线**（如普拉提 Pilates 姓氏来源与现代康复流派演进、Adobe/Figma 年度版、金税四期 vs 三期、劳动法/民法典关键修订节点、HYROX 命名）；`diff_vs_prev` 讲清**与常见误区/旧观念/易混项目的核心区别**。
- **验收**：同 `R2-T1`，全部 `358/358` 起源卡 `version_why` 与 `diff_vs_prev` 100% 覆盖后跑一次 `inject_origins.py`（并检查无裸 `` ` `` / `**`）。

### 【R2-T4｜易混概念对比速查表补齐（17 门：<3 表 → ≥3 表）】
- **范围**：`tasks["R2-T4"].queue`（17 门当前 `<3` 张 `<table>` 的原生课）。
- **做法**：在对应课程 `chapters/book.md`（或多章 `course.json["chapters"]`）**紧扣正文核心易混点**补齐至 **`≥ 3` 张 Markdown 对比表**（每行一条清晰差异 + 直给结论），重建 HTML 并严格执行图解/起源卡保活协议！
- **验收**：17 门 HTML 内 `<table>` 均 `≥ 3`，无空单元格/占位符，无跨课雷同表。

### 【R2-T5｜闭卷自测与复盘题补齐 · dev（25 门）】
- **范围**：`tasks["R2-T5"].queue`（含 `java-core-se-course`、`typescript-language-course`、`csharp-dotnet-course`、`jvm-internals-gc-concurrency-tuning`、`software-testing-automation-course`、`kafka-deep-dive-course`、`system-design-whiteboard-cases` 等）。
- **做法**：按 `YOUDAO_NOTE_TEMPLATE.md` 第 8 节，在关键阶段末或收尾附录新增 **`闭卷自测与参考答案`**（每门 **3–6 道**真实场景/排错/内存/对比题，**用 `<details class="qa-box">` 折叠参考答案**，避免剧透！严禁“请总结本课”类空题）。
- **验收**：25 门均检出真实闭卷自测题 + 可折叠参考答案；`cards == toc == total` 且附录字母与 `book.md` 一致。

### 【R2-T6｜闭卷自测与复盘题补齐 · client / ai / hw（21 门）】
- **范围**：`tasks["R2-T6"].queue`。
- **验收**：同 `R2-T5`（注意硬件/强电/无人机相关题目须强调安全前置红线）。

### 【R2-T7｜闭卷自测与复盘题补齐 · start / biz / finance / life（30 门）】
- **范围**：`tasks["R2-T7"].queue`（含 `career-interview-ai-portfolio`、英语听说/文档、普拉提、体检、育儿、理财法务等）。
- **验收**：同 `R2-T5`（生活/医疗/法律/理财题须遵守免责与转介红线，严禁编造诊疗或投资结论）。

### 【R2-T8｜结构框图破零 · 全站 0 框图课程（87 门）】
- **范围**：`tasks["R2-T8"].queue`（`dev=30`, `ai/client/hw=29`, `start/biz/finance/life=28`）。
- **做法**：按课程核心机制补 **`≥ 2` 张（IT 重点课建议 `≥ 4` 张）** 清晰紧凑（单行 ≤ 72 英文等宽字符，防手机横向撑爆！）的 ASCII 结构/流程/内存/状态机/关系框图，**每个框里必写清「存什么 / 做什么 / 何时触发」**，严禁留“以后讲”！
- **验收**：87 门 `0` 框图清零，框图边框对齐干净无错位，重建后图解与起源卡 100% 保活。

### 【R2-T9｜结构框图加厚 · IT 组 1–3 张框图补足 ≥4 张（53 门）】
- **范围**：`tasks["R2-T9"].queue`。
- **验收**：53 门 IT 课每门均达 `≥ 4` 张有效结构框图（ASCII + SVG + WebP 合计），框图紧扣课程核心链路。

### 【R2-T10｜结构框图加厚 · 非 IT 组补足 ≥4 张 + 零散精修（77 门）】
- **范围**：`tasks["R2-T10"].queue` + 精修项：
  - `ai-app-architecture-llmops-gateway-course`：补充 **`LangGraph MemorySaver`（内存原型态）与 `PostgresSaver`（生产持久化态）** 代码注记对比。
- **验收**：77 门均达 `≥ 4` 张有效结构/流程/决策框图（如急救流程、谈判四步、商业漏斗、健身分化周期），且精修项落实。

---

## 3. 重建保活协议（每次调用 `hobby_book_builder.py` 必做！）

1. **重建前备份**：从原 `<slug>/<main_html>` 中提取**全部** `<figure class="ztjh-inline-illus">...</figure>`（注意扫描整份 HTML，而非仅 `<main>`！）及所属课节标题特征、全部 `widgets/*.html` 声明、原 `ztjh-origin-card`。
2. **合并同课任务**：若某门课同时出现在 `R2-T4` + `R2-T5` + `R2-T8`，**建议一次读入 `book.md` 把表 + 自测 + 框图一次性补齐再重建 1 次**，省时且零冲突！
3. **重建后回注与校验**：
   - 保持 `unified-theme.css?v=17`、`reader-chrome.js?v=12`、`course.css?v=11`、`course.js?v=10`；
   - 按 `<article\b[^>]*\bid="lesson-N"[^>]*>` 精准回注全部 `<figure class="ztjh-inline-illus">`（禁盲搜 `id="lesson-N"` 误伤侧栏 `data-toc-id`！）；
   - 运行 `python -B E:\ZeroToJobHub\scripts\inject_origins.py` 回注起源与版本卡（或批量任务尾统一注入并校验）；
   - 断言：**重建后 `ztjh-inline-illus` 数量 == 重建前数量**、**`<article class="lesson-card">` == TOC 链接数 == `window.ZTJH_COURSE.total`**、**无空课节**、**`book.md` `### 附录 X` 字母集与主 HTML 完全一致**、**`ztjh-deepdive` 仍保留 `open`**。

---

## 4. 自治轮询状态机（绝不中途停下问用户！）

```text
FOR task_id IN [R2-T1, R2-T2, R2-T3, R2-T4, R2-T5, R2-T6, R2-T7, R2-T8, R2-T9, R2-T10]:
  WHILE state.tasks[task_id].queue 非空:
    1. 取下一批（R2-T1~T3 建议 5–8 门 JSON 批量精修；R2-T4~T10 建议 3–5 门原生课，且同课命中多个后续任务时一次做完并同步勾选对应 done[]！）
    2. 按第 2、3 节要求真实施工 + 保活重建 + 单课 100 分自检
    3. 任一项失分或报错 -> 原地自修（单课最多 3 轮；仍失败则写入 state.blocked[] 并附精确原因，继续下一门，绝不卡死！）
    4. 更新 E:\ZeroToJobHub\docs\deepseek_round2_state.json（每批必落盘）
    5. 立刻继续下一批，绝不中断找用户确认！

FINALIZE:
  1. 运行 python -B E:\ZeroToJobHub\scripts\inject_origins.py（确保 358/358 全覆盖无重复、无裸 markdown）
  2. 若有正课数变化，同步更新 data/courses.manifest.json 对应课程 lessons / meta_tag
  3. 运行 python -B E:\ZeroToJobHub\scripts\build_catalog.py
  4. 同步 index.html 中 data/catalog.js?v=<新md5前8位> 与 statTotalLessons（若有变化）
  5. 运行 python -B E:\ZeroToJobHub\scripts\verify_hub.py（报错即修，直到 PASS）
  6. 运行一次全站复盘脚本，输出：
     - course-origins.json: 缺少 version_why / diff_vs_prev 数（目标 0 / 0）
     - 340 原生课: 0 框图数 / <4 框图数 / <3 表数 / 缺自测数（目标全 0）
     - 黑名单套话命中数（目标 0）+ 跨课重复度抽检
     - 18 门镜像/数据驱动课零篡改声明
  7. 写入总验收报告：E:\ZeroToJobHub\docs\DEEPSEEK_ROUND2_FINAL_REPORT_2026-12-31.md
  8. 全部完成后，一次性通知用户「R2-T1 ~ R2-T10 全部完成，请 PM 终审」
```

---

## 5. 单课 100 分自检表（低于 90 分禁止入 `done[]`）

| 维度 | 分值 | 通过条件 |
|---|---:|---|
| 真实内容与去水化 | 25 | 无黑名单套话、无占位符、无跨课复制粘贴，内容紧扣本课实际技术/学科 |
| 起源/版本规范（R2-T1~T3） | 20 | `version_why` + `diff_vs_prev` 完整准确，无裸 `` ` `` / `**` |
| 表格/自测/框图达标（R2-T4~T10） | 25 | `tables ≥ 3`、有真实闭卷自测题+折叠答案、框图达标且每个框写清「存什么/何时触发」 |
| 保活与结构一致 | 20 | 图解数量 100% 守恒、`cards == toc == total`、无空卡片、`book.md` 附录字母同步、起源卡未丢 |
| 合规与离线洁净 | 10 | 0 外部 CDN `<script>`、0 破解/隐私泄露、保留安全免责红线、缓存版本未降级 |
