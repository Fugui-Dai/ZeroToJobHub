# ZeroToJobHub 项目全景与课程编写黄金标准

> **唯一常驻规范（Single Source of Truth · 根目录永久保护文件）** · 生效基线：`2027-01-01`  
> 本文汇总了从 **11 份有道云笔记标杆**、全站统一阅读器 `v9.0`、六层语义重点着色体系及多次新手防迷路整理中确立的所有项目级标准。**今后任何新建课程、修订正文、调整分类或委派子代理 / DeepSeek 批量施工，均以本文为验收基准。**

---

## 一、项目全景与现行基线

| 维度 | 现行实时基线（以 `data/catalog.json` 为准） |
|---|---|
| 项目定位 | **100% 纯静态、零外部依赖、可完全离线使用**的「零基础到精通」系统化学习门户 |
| 课程规模 | **365 门课程**（`349` 门统一阅读器原生课 + `15` 门旧版镜像 + `1` 门数据驱动课；`IT=221`, `hobby=144`） |
| 正课总数 | **6,453 节正课**，总包约 **90.05 MB** |
| 分类与路线 | **46 个一级扁平分类** · **83 条全闭环学习路线** |
| 顶部「介绍」卡 | **365 / 365** 门已覆盖（`data/course-origins.json` + `scripts/inject_origins.py`，常驻不可折叠，紧贴 `<h1>` 下方，仅第 1 课显示） |
| 离线图解 | 正文内联 **328 张** WebP 图解（迁移后原生 309 + 镜像 19；`assets/illustrations/` 磁盘共 **347 张**） |
| 统一运行时 | `unified-theme.css?v=21` · `reader-chrome.js?v=13` · `html_demo_live.js` · `lesson_order_badges.js` · `course.css?v=11` · `course.js?v=10` |

> **教学灵魂**：同时具备**大学教材的体系完整性**与**20 年一线老师傅的实战直觉**——让完全零基础的成年学习者既看得懂、跑得通、不迷路，又学到现代生产基线而非过时八股。

---

## 二、课程正文 9 大黄金法则（源自有道云笔记标杆）

写任何一门新课或重构老课，**必须同时满足以下 9 条**，禁止空话套话、跳步或“以后再讲”：

### 1. 一眼看懂的脉络总览（不要全藏进折叠块）
每门课开篇必须说清 **5 件事**：
- **是什么**（一句话定义 + 大白话生活类比）
- **为什么叫这个名字 / 版本号**（如 `HTML5` 为什么是 `5`、为什么没有 `HTML6`；`ES6 = ES2015`；`Python 2 vs 3`；`JDK LTS` 周期）
- **发展脉络 / 现行基线**（历史关键节点时间轴 + 明确标注当前主流推荐/LTS 版本）
- **体系组成与分支**（如 Java SE / EE / ME、ESP32 S3 / C3 / C6 怎么选）
- **什么时候不要用它（反适用边界）**：与“是什么”成对写清**不适用场景及替代方案**（防新手“手里有锤子看啥都像钉子”，如小项目硬上微服务、复杂 HTML 用正则解析、用 `float` 算钱）
- **核心特点与组件关系**

> 对应机制：`data/course-origins.json` 的 `lead`、`timeline`、`version_why`、`diff_vs_prev`、`why_now` 字段。

### 2. 术语中英双标 + 前置冷知识顺手补齐
- 每个核心缩写首次出现必须写清：**`英文缩写 (英文全称) 中文大白话`**（如 `JVM (Java Virtual Machine) Java 虚拟机`、`DOM (Document Object Model) 网页文档结构树`）。
- 涉及底层概念时顺带补齐小白常卡壳的基础常识（如 `bit`/`byte` 换算、`1KB=1024B`、进制、端序、常见接口定义），**严禁默认读者已经懂了**。

### 3. 手把手编号步骤 + 每步验证命令与预期输出
- 安装、配置、命令行操作一律用 **`1 / 2 / 3 / 4`** 编号分步写清（路径、环境变量、勾选框讲透）。
- **每一步必附验证命令与预期终端输出**，并用明确颜色标出历史包袱与高频坑（如“老 JDK 8 需配 `CLASSPATH` / `tools.jar`，现代 JDK 11+/21 已废弃，勿再手配”）。

### 4. 易混淆概念单独对比成节 / 成表
- 凡新手必混的概念（`public class` vs `class`、`==` vs `equals`、`GET` vs `POST`、`浅拷贝` vs `深拷贝`、`进程` vs `线程`、`HTML5` vs `HTML 4/XHTML`、`TCP` vs `UDP`），必须单开对比小节或表格，**每条差异单独成行、直给结论**。

### 5. 抽象流程、内存分区与架构演进必配结构化框图
- 编译/执行流程、请求链路、内存空间（栈/堆/元空间/方法区）、协议握手、分层架构等抽象机制，必配清晰的 ASCII/SVG 框图或离线 WebP 图解。
- **每个框里必须写清「存什么、何时分配/释放/触发」**，严禁在图里留“以后再讲”的悬空坑。
- **涉及工程/系统类课程时，必补「架构分层职责 + 从小到大的演进路径」**（例如 `单机 → 分层 → 模块化单体 → 分布式/微服务`，以及客户端/前端/后端 `MVC / MVP / MVVM / MVI / Clean / DDD`、数据层 `DAO / Mapper / Repository` 与对象 `Entity / DTO / VO` 选型对比与适用边界，标清**触发升级的真实瓶颈**，防止新手过度设计）。

### 6. 先跑通 3 分钟正反馈 + 真实报错现场 + 综合小案例收尾
- 开篇尽早给出**可复制即跑的最小示例**，让新手 3 分钟看到结果。
- 必列 **2–3 个真实报错原文 + 触发原因 + 修复动作**。
- 工具/语言类课尽量用小案例闭环，并说明**标准库 vs 框架的现代取舍**（例如现代 C++ / Qt 6 优先标准库容器与智能指针）。

### 7. 老师傅避坑口诀与安全红线
- 拒绝“多练习、多总结”等废话；必须给出**真实命令、关键参数、行内口诀、踩坑现场与顺手工具**。
- 主动拆穿营销噱头与死胡同（如“7 天速成”“局部减脂”“`float` 算钱”“API Key 贴进仓库”“保本高息/挂名法人/带电接线”）。

### 8. 图解卫生：宁缺毋滥，图随正文
- **严禁为了凑数量塞图或留空白占位卡片**（`.ztjh-ph-sec`）。
- 每张图必须放在**直接对应的主题课节**正文里（禁止全堆在 `lesson-1` 或页面底部“图解速览”）；图注统一用**清晰中文**，无重复图。

### 9. 导师四件套闭环：学习方法 + 经验技巧 + 工具清单 + 实战项目
- **学习方法与路径**：写清推荐先后顺序、练习配比（看少练多/费曼输出/间隔复习）与假学习陷阱。
- **老师傅经验与技巧**：给真实口诀、快捷键、排错直觉与「弯路 → 稳妥做法」。
- **工具软件清单**：表格列清用途、推荐免费/开源工具与**官方正版渠道**（禁破解/不明下载站），标出已过时不推荐工具。
- **最小实战项目闭环**：每个大主题/阶段必配 **1 个真实痛点小项目**（含 MVP 3–5 条功能、覆盖知识点、目录骨架、**可核验完成证据**与进阶加分项），绝不停在零散知识点清单。

---

## 三、六层语义重点着色与 Callout 规范

详见：[semantic_emphasis_color_system_prompt.md](file:///E:/ZeroToJobHub/prompts/semantic_emphasis_color_system_prompt.md)  
实现位置：`assets/course-runtime/unified-theme.css?v=17` + `assets/course-runtime/reader-chrome.js?v=12`（全站 365 门课自动生效，无需逐篇手动写 inline style）。

| 层级 | `data-ztjh-sem` | 浅色 / 深色 / 米黄 | 语义用途 | 克制要求 |
|---|---|---|---|---|
| ① **墨黑加粗** | *(默认)* | `#0f172a` / `#f0f6fc` / `#2f2618` | 普通重点、步骤标题、常规术语 | **占比保持 85–95%**，绝不花哨 |
| ② **警示深红** | `danger` | `#b91c1c` / `#ff7b72` / `#9f1239` | 安全/合规红线、严禁、不可逆、永久删除、`--force`/`rm -rf`/`SQL 注入`/`XSS`/`CSRF`、触电/爆仓/死锁/`\bOOM\b` | 短领起词可配极淡红底；使用词边界防误伤 |
| ③ **铁锈橙** | `deprecated` / `.ztjh-sem-dep` | `#c2410c` / `#fb923c` / `#9a3412` | 替代、取代、过期、已废弃、已弃用、已退役、已淘汰、已过时、不再推荐、不再维护、旧写法、老旧 | 与红（红线）和琥珀（易错）明显区分；加粗与正文普通词均自动着橙 |
| ④ **深琥珀棕** | `warn` | `#9a5200` / `#e3b341` / `#8a4b00` | 常见误区、踩坑、注意：、易错、兼容边界、报错排查 | 与致命红区分：红=不能碰，琥珀=容易错 |
| ⑤ **森林翠绿** | `tip` | `#116329` / `#56d364` / `#1f6234` | 最佳实践、推荐、正确做法、口诀、一句话看懂、`LTS`、防呆 | 传达「这样做最稳」 |
| ⑥ **精准钴蓝** | `concept` | `#0550ae` / `#79c0ff` / `#1e4e79` | 大白话类比、核心框架、定义：、原理：、本质：、简称/全称 | 与主色 `--ztjh-accent` 统一 |
| ⑦ **深靛紫** | `meta` | `#6639ba` / `#d2a8ff` / `#5b2c8a` | 为什么叫这个名字、和前代区别、现行基线、面试高频、思考自测 | 呼应有道云笔记紫红区分风格 |

- **长句克制**：`> 30` 字的长加粗句子默认保持墨黑加粗（除明确红线标题外），不把整段涂成亮色。
- **提示框统一**：`.callout-danger`（红）/ `.callout-warn/.callout-pit/.callout-warning`（琥珀）/ `.callout-tip/.callout-try`（绿）/ `.callout-gist/.callout-goal/.callout-note`（蓝）/ `.callout-quiz/.callout-task`（紫）。
- **悬停说明**：不在每节课顶部塞图例卡片，统一用原生 `title` 属性提示。

---

## 四、阅读器体验与结构卫生标准

1. **统一阅读器外壳 v9.0**：全站 365 门课统一 `52px`/`44px` 毛玻璃顶栏、`296px` 侧边栏、**与首页 1:1 一致的正文容器宽度 `max-width: 1280px`**（桌面左右 `36px` / `≤1280px` `28px` / `≤900px` `14px`）。**不添加**右侧竖线章节圆点锚点栏。
2. **专注模式零重复**：
   - `一分钟学习坐标` / `大厂零冗余分工` / `环境与工具清单` 等开篇区块由 `.ztjh-preamble` 自动托管，**只在第 1 节显示**。
   - `实战要点与随身工具箱` 等收尾区块由 `.ztjh-postamble` 自动托管，**只在最后一节显示**。
   - 打印模式（`@media print`）完整恢复全部内容。
3. **选读默认展开**：`<details class="ztjh-deepdive">`（「选读」）默认带 `open`；仅测验答案框（`.qa-box`）保持默认折叠。
4. **按内容动态合并碎章**：不设死板“几课合并”，看内容连贯性——合并拆成 `上/中/下` 的同主题短课、微小相邻附录及重复知识点（用 `hr.ztjh-merge-sep` 分隔）。
5. **结构严格一致**：原生课必须满足 **`lesson-card 数量 == TOC 链接数量 == window.ZTJH_COURSE.total`**，零空课节卡片，零真实重复 DOM `id`，`chapters/book.md` 附录字母集合与主 HTML 一致。

---

## 五、新手防迷路：分类与排序铁律

1. **绝不放劝退大杂烩在前面**：已移除 `编程入门与程序思维` 与 `计基与面试`（解散并入对应领域）；**开发组（`dev`）第 1 个分类直达 `Web 前端`**。
2. **分类内部严格排队**：所有分类按 **`零基础 → 入门 → 主线进阶 → 压轴 / 专项 / 镜像合集`** 排序（避免进阶桌面课、SELinux、FPGA/芯片、私教开店运营挡在大众零基础前面）。
3. **前置等级强一致**：`courses.manifest.json` 的 `prereq_level` / `prereq_note` 必须与课程 HTML `.prereq-card` 徽章完全同步；**全部 83 条学习路线均须以 `零基础` 课程起步**。
4. **不为了拆而拆**：维持约 **42 个一级扁平分类** 的清爽粒度，优先修排序与标签，避免过度碎片化。

---

## 六、工程安全边界与验收清单

- **16 门镜像 / 数据驱动课保护红线**（当前 `courses/` 内 15 门 `scratch` 只读镜像 + `practical-english-course`；原 `scratch` 的 17 个源目录仍须只读保护，其中 `java-mybatis-handbook` 的副本已完整归档至 `docs/_archive/java-mybatis-handbook/`）：内含 133–639 KB 动态渲染 JS 数据，**严禁用正则批量改写其正文/JS 或剥离内联脚本**；统一外观与语义着色一律走 `unified-theme.css` + `reader-chrome.js`。
- **缓存版本同步**：修改运行时 CSS/JS 后，同步更新全部 365 门课 HTML 及 `scripts/apply_unified_theme.py`、`scripts/hobby_book_builder.py`、`scripts/sync_courses.py` 的 `?v=` 版本号。
- **发布/验收必跑命令**：
  1. `node --check assets/course-runtime/reader-chrome.js`（与改动过的 JS 文件）
  2. `python scripts/build_catalog.py`（并同步 `index.html` 中 `catalog.js?v=<hash>` 与静态数字）
  3. `python scripts/verify_hub.py`（须返回 **`PASS`**）
- **协作安全**：未经用户当次明确指令，**严禁自动 `git commit` / `git push`**、**严禁编写/遗留测试文件**、**严禁主动打开网页或浏览器**。

---

## 七、参考标杆索引

### 11 份有道云笔记标杆分析（`docs/`）
- [TEXTBOOK_UPGRADE_PLAN_FROM_YOUDAO_NOTES_2026-12-30.md](file:///E:/ZeroToJobHub/docs/TEXTBOOK_UPGRADE_PLAN_FROM_YOUDAO_NOTES_2026-12-30.md)（Java 基础）
- [CPP_QT_LVGL_NOTE_BENCHMARK_2026-12-30.md](file:///E:/ZeroToJobHub/docs/CPP_QT_LVGL_NOTE_BENCHMARK_2026-12-30.md)（C / C++ / Qt / LVGL）
- [KOTLIN_NOTE_BENCHMARK_2026-12-30.md](file:///E:/ZeroToJobHub/docs/KOTLIN_NOTE_BENCHMARK_2026-12-30.md)（Kotlin）
- [MOBILE_NOTE_BENCHMARK_2026-12-30.md](file:///E:/ZeroToJobHub/docs/MOBILE_NOTE_BENCHMARK_2026-12-30.md)（移动端）
- [FRONTEND_NOTE_BENCHMARK_2026-12-30.md](file:///E:/ZeroToJobHub/docs/FRONTEND_NOTE_BENCHMARK_2026-12-30.md)（前端）
- [PYTHON_NOTE_BENCHMARK_2026-12-30.md](file:///E:/ZeroToJobHub/docs/PYTHON_NOTE_BENCHMARK_2026-12-30.md)（Python）
- [GO_NOTE_BENCHMARK_2026-12-30.md](file:///E:/ZeroToJobHub/docs/GO_NOTE_BENCHMARK_2026-12-30.md)（Go）
- [DATABASE_NOTE_BENCHMARK_2026-12-30.md](file:///E:/ZeroToJobHub/docs/DATABASE_NOTE_BENCHMARK_2026-12-30.md)（数据库）
- [VCS_GIT_SVN_NOTE_BENCHMARK_2026-12-30.md](file:///E:/ZeroToJobHub/docs/VCS_GIT_SVN_NOTE_BENCHMARK_2026-12-30.md)（版本控制 / Git / SVN）
- [AGENT_LLM_NOTE_BENCHMARK_2026-12-30.md](file:///E:/ZeroToJobHub/docs/AGENT_LLM_NOTE_BENCHMARK_2026-12-30.md)（Agent / LLM）
- [SOFTWARE_TESTING_NOTE_BENCHMARK_2026-12-30.md](file:///E:/ZeroToJobHub/docs/SOFTWARE_TESTING_NOTE_BENCHMARK_2026-12-30.md)（软件测试）

### 可复用专项提示词（`prompts/`）
- [semantic_emphasis_color_system_prompt.md](file:///E:/ZeroToJobHub/prompts/semantic_emphasis_color_system_prompt.md)（六层语义重点着色）
- [origin_version_history_upgrade_prompt.md](file:///E:/ZeroToJobHub/prompts/origin_version_history_upgrade_prompt.md)（命名来源与版本演进补强）
- [deepseek_textbook_autoloop_prompt.md](file:///E:/ZeroToJobHub/prompts/deepseek_textbook_autoloop_prompt.md)（DeepSeek 自主轮询施工提示词）

---

## 十、第九/十轮固化的永久写法标准（速懂五拍法 + 难点拆解 + 毕业最小交付）

1. **核心原则**：**不设最低字数，也不一刀切删字——简单的长话短说，真正难懂的反直觉概念分层拆透。**
2. **速懂五拍法**：① `**一句话：解决什么麻烦 / 不学它会怎样**`（禁机械复读标题！）→ ② 可选 1 句白话类比 → ③ 对比/步骤/参数优先转 `table` / 列表 / `≤72` 列竖向图 / 最短可运行代码（普通 `<p>` 目标 `≤120` 字、硬红线 `<180` 字；长课 `≥1200` 字切清晰小标题）→ ④ 最易踩的 1 个真坑（错→对）→ ⑤ 边界与 10 秒自检。
3. **真难点不硬砍**：公认烧脑概念（如闭包/事件循环、MVCC/锁、CAP/Raft、Rust 所有权、C 指针、JVM/GC、DMA/优先级反转/FOC、Transformer 注意力/反向传播、财务三表勾稽等）单开 `#### 难点拆解`，分步短段 + 图示 + 误区纠偏讲透。
4. **防“术语炸弹”**：正文同一句禁堆 `≥3` 个未解释英文缩写；首次出现顺手带 `≤8` 字人话或拆成 `缩写 | 人话 | 干嘛用` 小词表。
5. **毕业最小交付**：每门原生课末节末尾挂 1 张紧凑 `#### 毕业最小交付` 卡（≤350 字，按学科分型：IT/硬件给可运行代码/固件/指标，金融商业给算例表，沟通英语给 1 页纸模板，生活运动给 7 天打卡挑战与停练红线）。

---

## 十一、第 1 课与开头排版黄金模板（黑马 Pink 老师板书风 · 2026-12-31 定稿）

> **实测标杆**：[`courses/html-css-js-foundation/chapters/book.md`](file:///E:/ZeroToJobHub/courses/html-css-js-foundation/chapters/book.md)（**`15 课`**，当前全站实时基线：`365` 门课 / `6,453` 节 / `90.05 MB` / `8,637` 条检索标题）。

### 1. 第 1 课固定 4 节结构（A 版讲义风短标题，禁括号堆砌与噱头词）
1. **`#### 1. <概念>、HTML 与<标准>`**（**避免与课名完全重名；课程名称禁写 `到就业`**）：下分 **`##### 1.1` / `1.2` / `1.3`** 三层短小标题，依次讲清基础名词（`网页`/`网站`）、核心定义（如 **`HTML`**：全称 **`HyperText Markup Language`**（**超文本标记语言**））、1 行请求链路图、**保留 `B/S vs C/S` 等经典入门对照表**，以及三件套/学科分工表。
2. **`#### 2. 第一个 <成品>`**：`1 / 2 / 3` 三步直跑最小可运行示例；**逐行注释写进代码里**（`<!doctype html>` 放第 1 行防怪异模式，空标签用现代 HTML5 无 `/` 写法）；紧跟 1 行 **`成功了长这样`** 反馈。
3. **`#### 3. <基本结构>`**：**2 列极简表**（`标签 ｜ 记住这句话就够了`）完整覆盖上方代码用到的每一类标签（含 `<meta name="viewport">`、`<title>`）+ 简洁书写规矩（成对 / 空标签不写 `/` / 属性 / 小写）。
4. **`#### 4. 常见问题`**：保留最容易卡住新手的真实报错与 1 句修复动作（如第 1 课乱码排查；`index.html.txt` 与保存刷新归入第 2 课常见问题表）。

### 2. 去口水话与去冗余硬规矩
- **禁止**开头堆砌「一句话看懂这门课 / 阅读提示 / 权威官方文档」大段引子。
- **禁止**噱头词与安抚废话：如 `3 分钟做出你的`、`30 秒看懂全景`、`别被名字吓到`、`光看不练假把式`、`别贪多`、`了解即可，不考背诵`、`别慌`、`下一课预告`、`小练习`。
- **禁止**多余破折号（如 `）——` 改为干净冒号 `：`）；**禁止**在课程开头/结尾强塞重复的 `实战要点与随身工具箱`、`一、核心实战 3 条关键要点`、`专题精修`、空 `安全与合规边界` 警告框。
- **禁止**机械拼接标题（`等 N 个连续主题`）与多余中文冒号（`### 第 N 课 ：`）。

### 3. 排版与留白死规矩（7 条）
| 维度 | 规范 |
| :--- | :--- |
| **段落长度** | 普通段落 **≤ 2 行（约 60 字）**，超长拆列表或表格 |
| **标题层级** | 课名用 `###`，课内小节用 `#### 1. / 2. / 3. / 4.`（自动接入左侧章节竖线时间轴） |
| **加粗规范** | 重要缩写、英文全称、中文释义、表格首列及列表词头统一加粗（如 **`HTML`**、**`HyperText Markup Language`**） |
| **表格约束** | 列数 **≤ 3 列**（最多 4 列），单格短平快，不撑爆窄屏 |
| **代码与属性** | 标签/配置含 **≥ 3 个属性时一行一个属性**；逐行注释进代码 |
| **留白分隔** | 标题、表格、代码块上下各空 1 行；不连续堆两个 `>` 引用框 |
| **语义容器** | 链路用 `text` 代码块，对比用表格，重点用 `>`，互动用 `html-demo` |

### 4. 顶部「介绍」卡片与阅读器标题栏精简（`scripts/inject_origins.py` + `unified-theme.css` + `lesson_order_badges.js`）
- **形态与位置**：常驻不可折叠 `<section class="ztjh-origin-card" aria-label="介绍">`，大标题栏 **`介绍`**（`1.08rem / 750` 透明底 + 细底线，右侧保留年代胶囊），紧贴课程主标题 `<h1>` 正下方，仅在专注模式第 1 课显示。
- **课节标题栏精简与侧栏调宽**：全局隐藏 `.lesson-head` 右侧的 `[第 X / Y 节]`（`.ztjh-pos-pill`）与 `[☐ 已学完]`（`.done-toggle` / `.done-btn`），进度与打卡统一保留在底部翻页条；`reader-chrome.js` + `unified-theme.css` 支持拖拽左侧导航栏右边缘调宽（`200px`～`min(560px, 45% 屏宽)`，双击复位 `296px`，`localStorage.ztjh_sidebar_w` 持久化，支持键盘 `←/→/Home`）；全站 348 门原生课标题已含 `第 N 课` 时不再前置重复圆圈 `①`；`html-css-js-foundation` 移除无必要的「`第一部分：HTML5 零基础入门（第 1–6 课）`」正文横幅与重复侧栏分组头（保留 `HTML5 / CSS3 / JavaScript` 横线分区）。
- **HTML5 写作细节补齐**：多标签/属性逐条换行（禁止 `<p>/<br>/<hr>` 挤同行）；「特殊字符」须配 `HTML 实体` 双标；**正文及交互小组件里出现的英文缩写/专业词（如 `SEO`、`A11y`、`CORS`、`JWT`）须就地附括号白话标注**（如 `无障碍（读屏/键盘）与 SEO（搜索排名）`），绝不假定零基础懂术语；语义化章节先给大白话类比与「全用 `<div>` vs 语义化标签」对照表；HTML5 阶段保持纯 HTML，不混入新增 CSS/JS 代码。
- **4 层视觉顺序**：① 顶部导语（自动加粗 **`TERM` 全称 `Full Name`（中文名）**，费曼式生活比喻） → ② 横向时间轴网格 → ③ 双栏并排圆点清单卡片（左「命名与版本」主题色顶线，右「与前代的区别」绿色顶线）。*（`why`「为什么值得学」条当前已全站清空停用。）*
- `data/course-origins.json` 中 `version_why` / `diff_vs_prev` 优先写为**短句数组**，由 `_format_inline()` 安全转义后渲染加粗与行内代码胶囊。**所有编程/标记/样式/查询/配置语言课程，须在 `version_why`（`介绍` 卡）及开篇定义中注明「常见扩展名」（如 `.html / .htm`、`.css`、`.js / .mjs`、`.py`、`.java`、`.go`、`.rs`、`.sql`）。**

### 5. `html-demo` 高度与多色语法高亮（`assets/course-runtime/html_demo_live.js` + `unified-theme.css`）
- **高度、白纸预览与高亮标准**：左侧代码 `.ztjh-demo-pre` `max-height: 540px`；编辑框 `.ztjh-demo-editor` `min-height: 280px; max-height: 600px`；右侧预览 `.ztjh-demo-frame` `min-height: 200px`（**无论外层浅/深色主题，始终保持默认浏览器白纸画布 `#fff` / `#0f172a` / `color-scheme: light`**，防止浅底示例变白字看不清）；顶栏极简，不显示「`边写边看效果`」「`左边是代码，右边是浏览器真实画面`」冗余文字，仅保留右侧 `改改看 / 还原 / 复制` 按钮；自适应总高 `Math.max(200, Math.min(540, lineCnt * 21 + 52))`；已支持 HTML 与 `<style>` 内 CSS 双重纯 DOM 语法高亮（零 `innerHTML`）。
- **沙箱安全红线**：预览框为 `<iframe sandbox="">`（禁用 JS），**严禁把含 `<script>` 的示例放进 `html-demo`**，改为标准 `html` 代码块并注明「保存为 `.html` 双击浏览器打开」。
- **代码高亮**（深底 `#0f172a`，纯 DOM 渲染，零 `innerHTML`，浅/深/护眼通用）：标签名珊瑚红 `#fb7185`、属性名琥珀黄 `#fbbf24`、属性值翠绿 `#34d399`、`<!doctype>` 紫色 `#c084fc`、注释斜体灰 `#64748b`。
- **正文语义分色**（复用第三节 `--ztjh-sem-*` 七层色表）：**蓝**（`concept`）用于由来卡片关键词、行内 `code` 与表格首列加粗；**紫**（`meta`）用于列表句首加粗词条；**铁锈橙**（`deprecated`）用于替代/过期/已废弃/已退役；**红 / 琥珀 / 绿**由既有语义规则自动接管。
- **禁手写颜色**：正文 Markdown **禁止**手动写 `<span style="color:...">` 内联色值，一律走 CSS 变量与语义规则自动上色，确保全站统一且深色/护眼主题高对比可读。
- **整洁章节与附录收口**：`html-css-js-foundation` 已定稿为 **`15 课`**（`stages=3`：**`HTML5` 第 1–6 课 + `CSS3` 第 7–9 课 + `JavaScript` 第 10–15 课**，零 `选读`、零附录、`4/4` 配图，含 **7 组纯离线日夜自适应交互可视化**）；凡附录内容绝大多数已在正文讲过时，直接移除附录分组，不留多余侧栏标题。
- **「介绍」卡去重与禁废话**：`data/course-origins.json` 的 `version_why` / `diff_vs_prev` 严禁照抄 `origin`、拼接时间轴事件或写“从原 XX 课拆出 / 置于第几位”等内部重构说明，没有真实技术命名/版本/前代差异时直接留空 `""`（`inject_origins.py` 自动隐藏空行）。
- **`html-demo` 暗色对比度门禁**：所有带浅色底（如 `#fff`、`#eff6ff`、`#fef9c3`、`#fee2e2`、`#dbeafe`、`#dcfce7`、`#f8fafc`）的 `html-demo` 沙箱必须显式设置 `color: #0f172a;`（`body` 无背景时同步补 `background: #ffffff;`），防止暗色主题下浅字配浅底看不清。
- **离线数据可视化规范**：严禁在 HTML/widget 中引入 CDN 版 `echarts.min.js`（违反 100% 离线红线）；课程内图表统一采用纯离线 HTML/CSS/SVG + 零 `innerHTML` 拼接 JS（使用 `textContent`/`classList`，且避免在 `data-*` 属性里写字面量 `<!--` 触发注释泄漏检查）。
