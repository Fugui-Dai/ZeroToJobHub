# DeepSeek 第三轮主控总任务单：导师四件套 + 架构模式 + 反适用边界 深度自治轮询（2026-12-31）

> **状态**：`READY_FOR_DEEPSEEK`（PM 已签发；**预计深度执行 1–2 小时；全部 `R3-T1 ~ R3-T10` 清空并完成三次自检前，严禁每改完 1 个任务就停下来找用户或 PM 确认！**）  
> **核心理念**：**宁少勿水、宁精勿灌！** 上一轮（R2）已验证通过的结构/图解/起源卡必须 100% 保活；本轮严禁任何 Python 脚本模板批量拼接句子，必须按课程真实学科逐批手工级精修 + **查证资料** + **强制 3 次独立自检（Triple-Pass）**。

---

## 0. 开工前置与现行实测基线（Gate 0）

- **仓库根目录**：`E:\ZeroToJobHub`
- **现行基线**：**`358` 门课程**（`340` 原生 + `18` 镜像/数据驱动；`IT=215, hobby=143`）/ **`42` 分类** / **`11,599` 正课** / **`71` 路线** / **`97.52 MB`** / **`329` 张离线 WebP 图解（`in_main=307`）** / **`358/358` 起源卡**
- **必读权威规范（4 份）**：
  1. `E:\ZeroToJobHub\docs\COURSE_AUTHORING_STANDARD.md`（9 大黄金法则、6 层语义配色、架构演进与 MVC/MVP/MVVM/MVI + DAO/DTO/VO 规范）
  2. `E:\ZeroToJobHub\docs\YOUDAO_NOTE_TEMPLATE.md`（1 页万能模板 + Java 样板 + 命令行记账本 CLI 示范）
  3. `E:\ZeroToJobHub\docs\deepseek_round3_state.json`（精确队列：`328` 门去重原生课，`R3-T1 ~ R3-T10`）
  4. `E:\ZeroToJobHub\docs\deepseek_round3_gap_hints.json`（每门课实测缺失项标签：`dontuse` / `project` / `tools` / `method` / `quiz` / `diagram0`）

### 绝对红线（PM 终审一票否决）
1. **严禁脚本模板灌水（最高红线！）**：
   - 严禁用 Python 批量把同一套句子/框图/自测题塞进多门课；
   - 严禁出现 R2 曾被打回的任何黑名单套话（如 `核对权限、授权与不可逆边界`、`留证：权限清单`、`闭卷复盘「`、`遇到「`、`差别不只在工具名称`、`不是营销口号` 等）；
   - **严禁错域拼接**（绝不给理财/减脂/普拉提/心理课塞软件安全/测试/权限/日志/代码词；也绝不给 `maven`/`regex` 硬塞 `MVVM`！）；
   - **体积控制红线**：全站最终体积控制在 **≤ `101.0 MB`**（现为 `97.52 MB`，健康精修增量约 `+1.0 ~ +3.0 MB`；严禁暴增 `+6 MB` 以上废话！）。
2. **严禁修改 18 门镜像 / 数据驱动课**：`practical-english-course` + 17 门 `source_dir != null` 镜像课零改动！
3. **严禁触碰原目录**：`C:\Users\11154\.gemini\antigravity\scratch` 零写入。
4. **严禁 Git 提交 / 浏览器 / 测试文件**：严禁 `git commit` / `git push` / `git reset --hard`、严禁开浏览器、严禁新建或保留 `test_*.py` / `*.test.ts` / `*.spec.*`。
5. **严禁改动分类与排序**：绝不改动 `tracks`（42）、`order`（1..358）、`prereq_level`、`roadmaps`（71）；仅在某门正课数变化时同步 `lessons` / `meta_tag`。
6. **严禁降级运行时缓存版本**：保持 `unified-theme.css?v=17`、`reader-chrome.js?v=12`、`course.css?v=11`、`course.js?v=10`。
7. **严禁隐私泄露与破解**：禁收任何真实账号/密码/Token/手机号/邮箱/破解下载站；只导向官网与免费开源渠道。

---

## 1. 每门课按需补强的 6 大内容模块（对照 `gap_hints.json` 精准补缺，已有勿重复！）

1. **`dontuse`（反适用边界）**：明确写清 **2–3 条「什么时候不要用它 → 改用什么」**（贴合该课程真实边界，如小项目别硬拆微服务、复杂 HTML 别用正则解析、急性痛别硬练拉伸）。
2. **`method`（学习方法与假学习避坑）**：写清**推荐先后顺序 + 练习配比（看少练多/费曼输出）+ 1 个常见假学习陷阱**。
3. **`tools`（工具与软件清单 · 官方免费/开源优先）**：表格列 **用途｜推荐工具｜官方渠道（禁破解）｜怎么选**；生活/运动/心智类写清「零器材/低成本靠谱工具或自查表」，勿硬编软件！
4. **`project`（最小实战项目 / 练习闭环）**：
   - **IT / AI / 硬件课**：1 个 **1–3 小时可跑通的真实小项目**（MVP 3–5 条功能 + 最小目录/接线骨架 + **可核验完成证据** + 进阶加分项）；
   - **通识 / 商业 / 财法 / 生活课**：按学科改成**真实行动闭环练习**（例：做一份 30 天记账复盘表 / 一次 5 分钟演讲录像复盘 / 一周体态打卡与自检），绝不硬写代码目录！
5. **`quiz`（真实闭卷自测题）**：补 **2–4 道有明确对错判断的学科真题** + `<details class="qa-box">` 折叠参考答案（严禁“请总结本课要点”类空题）。
6. **`diagram0`（紧凑真实结构框图）**：仅对 `0` 框图课补 **1–3 张**紧凑清晰的 ASCII 流程/分层/决策框图（**单行 ≤ 72 等宽字符，严禁把中文词语截成两半！** 每个框写清存什么/做什么/何时触发）。

### 专项架构补充要求（仅适用于对应任务！）
- **UI / 前端 / 移动端 / 后端框架课（`R3-T1 ~ R3-T3` 中真正适用者）**：清晰辨析 **`MVC / MVP / MVVM / MVI`**（并点破 **MVVM 起源于微软 WPF/Silverlight 2005，并非 Android 独有**，以及后端 Spring MVC vs 客户端 MVC 的区别）。
- **后端 / 数据库 / 移动端数据层课（`R3-T2 ~ R3-T4` 中真正适用者）**：清晰辨析 **`DAO / Mapper / Repository`** 及 **`Entity(PO/DO) / DTO / VO`**（含红线：Entity 别直接返前端、别在 DAO 里写业务逻辑）。

---

## 2. 10 大具名任务队列（与 `docs/deepseek_round3_state.json` 一一对应）

- **【R3-T1｜Web 前端与小程序旗舰深度补强（13 门）】**：`html-css-js-foundation`、`css-modern-layout-course`、`tailwind-design-system-components`、`javascript-core-course`、`typescript-language-course`、`typescript-vue3-course`、`react-core-course`、`react-nextjs-echarts-course`、`wechat-miniprogram-cloud`、`mobile-h5-course`、`uniapp-taro-cross-platform-course`、`webpack-build-course`、`frontend-perf-core-web-vitals`、`frontend-testing-playwright-vitest`（实际缺项 `13` 门）
- **【R3-T2｜Java / 多语言后端 / Rust 核心补强（14 门 · 含 MVC/MVVM/DAO）】**：`java-core-se-course`、`java-web-servlet-course`、`mybatis-plus-orm-course`、`spring-cloud-alibaba-course`、`jvm-internals-gc-concurrency-tuning`、`kotlin-zero-to-job`、`python-zero-to-job`、`python-fastapi-django-prod`、`nestjs-prisma-trpc-fullstack`、`go-backend-course`、`csharp-dotnet-course`、`php-laravel-modern-backend`、`rust-systems-course` 等（缺项 `14` 门）
- **【R3-T3｜移动 / 桌面 / 游戏旗舰补强（10 门 · 含 MVC/MVP/MVVM/MVI/Repository）】**：Android / HarmonyOS / Flutter / RN / KMP / MVI / 桌面 / 游戏引擎旗舰
- **【R3-T4｜架构 / 支付 / 数据库 / 中间件核心补强（20 门 · 含 Entity/DTO/VO）】**：API/IAM/支付/对账/分布式/高可用/系统设计/SQL/SQLite/Oracle/MongoDB/Kafka/ES
- **【R3-T5｜AI Agent / 大模型 / ESP32 硬件旗舰补强（14 门）】**：Agent/Prompt/Vibe Coding/RAG/MCP/LLMOps/vLLM/电路/STM32/ESP32 全系/MQTT/Home Assistant
- **【R3-T6｜其余 dev 开发运维安全测试课补强（50 门）】**
- **【R3-T7｜其余 client 底层 / 车载 / 图形 / 音视频课补强（24 门）】**
- **【R3-T8｜其余 AI / 数据 / 硬件 / 物联网 / 强电课补强（43 门）】**
- **【R3-T9｜通识 / 职场 / 英语 / 商业 / 财法课补强（79 门 · 贴合学科）】**
- **【R3-T10｜生活 / 普拉提 / 运动 / 音乐 / 棋牌 / 宠植课补强（61 门 · 贴合学科）】**

> **强烈建议深度优先**：`R3-T1 ~ R3-T5`（共 71 门核心旗舰课）必须精雕细琢、逐门查证官方现行版本；`R3-T6 ~ R3-T10` 同样严守「零套话、只补真缺项、贴合本课真实内容」，宁可精炼几行干货，也绝不注水！

---

## 3. 强制「三次独立自检（Triple-Pass）」与自治轮询状态机

```text
FOR task_id IN [R3-T1 .. R3-T10]:
  WHILE state.tasks[task_id].queue 非空:
    取一小批（3–5 门）-> 逐门读取 deepseek_round3_gap_hints.json[slug] + 原 Markdown 正文:

    【Pass 1 · 查证与真实施工】
      - 若当前环境支持联网/文档搜索：核对官方最新 LTS/稳定版本、工具官网 URL、废弃 API 与架构最佳实践；
        若无法联网：绝不编造未核实版本号/参数/价格，显式写“以官方最新文档为准”。
      - 备份原 HTML 全部 <figure class="ztjh-inline-illus"> 与 widgets 声明。
      - 仅针对 gaps 中缺失项，手写紧扣该课内容的精炼增量内容（不重复已有章节！）。
      - 运行 python -B E:\ZeroToJobHub\scripts\hobby_book_builder.py E:\ZeroToJobHub\courses\<slug> 重建 HTML。
      - 按 <article\b[^>]*\bid="lesson-N"[^>]*> 精准回注全部 <figure class="ztjh-inline-illus">。
      - 确保 unified-theme.css?v=17 / reader-chrome.js?v=12 / course.css?v=11 / course.js?v=10 未降级，
        选读 <details class="ztjh-deepdive"> 保留 open。

    【Pass 2 · 反灌水、事实与学科贴合度复查】
      - 逐条检查新增内容：
        1) 有无跨课复制粘贴或黑名单套话？
        2) 有无错域术语（如理财/减脂课里出现代码/权限/日志词；Maven 里出现 MVVM）？
        3) ASCII 框图是否单行 ≤72 字符且无切断中文词语？
        4) 是否含真实账号/密码/Token/破解站？
        5) 医疗/强电/机械/金融/法律/棋牌课是否守住安全与免责红线？
      - 发现任意问题 -> 原地修正并重新重建！

    【Pass 3 · 结构保活与增重校验】
      - 校验：inline_illus 数量 == 备份数；cards == toc == total；0 空课卡；
        book.md 附录字母 == HTML 附录字母；0 外部 CDN <script>；
        单课 HTML 增量合理（一般 +2KB ~ +12KB，严禁暴涨无意义垃圾）。
      - 任一项失败 -> 原地修复并重跑 Pass 3（最多 3 轮，仍失败记入 state.blocked[] 继续下一门）。

    【落盘检查点】
      - 在 state.course_checks[slug] 记录 {"pass1": "ok", "pass2": "ok", "pass3": "ok", "gaps_fixed": [...], "bytes_delta": N}
      - 将已达标 slug 移入 state.tasks[task_id].done[] 并立刻落盘 deepseek_round3_state.json
      - 绝不停下问用户，立刻进入下一批！

FINALIZE:
  1. 运行 python -B E:\ZeroToJobHub\scripts\inject_origins.py（确保 358/358 起源卡无丢失无重复）
  2. 若有正课数变化，同步 data/courses.manifest.json 对应课程 lessons / meta_tag
  3. 运行 python -B E:\ZeroToJobHub\scripts\build_catalog.py，同步 index.html 中 data/catalog.js?v=<新md5前8位>
  4. 运行全站反灌水扫描（R2 黑名单 + 新增句高频重复前缀/后缀检测）+ 确认总体积 ≤ 101.0 MB
  5. 运行 python -B E:\ZeroToJobHub\scripts\verify_hub.py（报错即修直到 PASS）
  6. 写入总验收报告：E:\ZeroToJobHub\docs\DEEPSEEK_ROUND3_FINAL_REPORT_2026-12-31.md
     （按 R3-T1~R3-T10 列出前后缺口对比、3 次自检汇总、体积变化、18 门镜像课零改动声明、
       抽样 5 门不同组别新增段落原文、verify_hub.py 原样输出）
  7. 至此才一次性通知用户：「R3-T1 ~ R3-T10 全部完成并完成三次自检，请 PM 终审」
```
