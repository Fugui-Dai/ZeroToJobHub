# DeepSeek 主控总任务单：全站图文讲义型升级自治轮询（2026-12-30）

> **状态**：`READY_FOR_DEEPSEEK`（PM 已签发，待 DeepSeek 连续自治轮询施工；全部完成前**严禁每做完 1 门就中断找用户或 PM 确认**）  
> **PM（主代理）职责**：制定规格、边界与验收门禁；DeepSeek 全部批次完成后，由 PM 统一执行最终静态审核与返工签发。  
> **DeepSeek（施工方）职责**：按本总单顺序自主轮询 **「读课 → 施工升级 → 保留图解重建 → 自检 → 自动修复 → 更新检查点 → 下一门」**，直到全部授权范围 `DONE`，最后输出总汇报文件等待 PM 终审。

---

## 0. 开工前置与不可越界红线（Gate 0）

### A. 实测仓库基线（已由 PM 无界面校验）
- **仓库根目录**：`E:\ZeroToJobHub`
- **当前规模**：**`386` 门课程** / **`76` 个一级扁平分类** / **`72` 条路线图（`386/386`）** / **`12,409` 节正课** / **`127` 个图解目录、`378` 张正文内联 `.webp`（`18.15 MB`）**
- **课程分层（极其重要）**：
  - **可施工范围（`368` 门原生 `hobby_book_builder.py` 课程）**：`source_dir` 为 `null` 且存在 `course.json`；
    - 其中 `358` 门为单文件 `chapters/book.md`；
    - 其中 **`10` 门为多章节**（切勿误以为只有 `book.md`，必须读 `course.json["chapters"]`）：
      `ai-agent-usage-guide`、`sports-science-rehab`、`fitness-zero-to-coach`、`running-zero-to-pro`、`jump-rope-zero-to-pro`、`music-theory-rhythm-audio`、`vocal-singing-zero-to-pro`、`guitar-zero-to-pro`、`piano-zero-to-pro`、`dance-zero-to-instructor`
  - **跳过清单 1（独立结构原生课 `1` 门）**：`practical-english-course`（无 `course.json`，本轮跳过，勿破坏）
  - **严禁修改清单（`17` 门 `scratch` 只读镜像，`source_dir != null`）**：`c-zero-to-job`、`cpp-zero-to-job`、`java-mybatis-handbook`、`springboot-zero-to-job`、`mysql-zero-to-job`、`postgresql-course`、`redis-zero-to-job`、`linux-ubuntu-course`、`nginx-zero-to-job`、`docker-devops-course`、`android-framework-course`、`apple-dev-course`、`nodejs-fullstack-handbook`、`embedded-course`、`unity-3d-course`、`cocos-creator-38`、`ai-agent-course`（以 `data/courses.manifest.json` 中 `source_dir != null` 为唯一权威判断！）

### B. 绝对红线
1. **严禁触碰原目录**：绝不修改/移动/删除 `C:\Users\11154\.gemini\antigravity\scratch` 中任何文件。
2. **严禁擅自提交 Git**：绝不执行 `git commit`、`git push`、`git reset --hard`。
3. **严禁打开浏览器**：绝不启动有头/无头浏览器或打开任何网页（屏幕隐私）。
4. **严禁新建/保留测试文件**：不创建 `test_*.py`、`*.test.ts`、`*.spec.*`。
5. **严禁破坏离线与安全约束**：零外部强制 CDN `<script>`；零 `gstatic`；保留各课既有 `storage_prefix` / `done_key` / `output_basename` / `widgets/` / 安全合规红线（强电 LOTO、机械护目镜、医疗/金融/法务免责声明、反外挂/逆向授权红线、纯娱乐禁赌等）。
6. **严禁删除或丢失已有离线 `.webp` 图解与底部实验台**：重建 HTML 时必须执行「第 3 节 图解保活协议」！
7. **严禁随意更改 `data/courses.manifest.json` 的分类数/路线图/现有 slug**：仅允许更新某门课确有变化的 `lessons` 课数、`meta_tag`、`title`/`short_title`/`summary`。
8. **诚实原则**：严禁写“以后讲”“略”“自行查阅”等敷衍留白；版本易变项提示“以官方最新文档为准”；绝不捏造 API 参数、命令选项或虚假数据。

---

## 1. 真实构建与校验 CLI 接口速查表

| 用途 | 命令（Windows PowerShell 5.1，用 `;` 分隔，禁用 `&&`） |
| :--- | :--- |
| 单课重建 HTML | `python -B E:\ZeroToJobHub\scripts\hobby_book_builder.py E:\ZeroToJobHub\courses\<slug>` |
| 全站重建目录索引 | `python -B E:\ZeroToJobHub\scripts\build_catalog.py` |
| 全站静态体检 | `python -B E:\ZeroToJobHub\scripts\verify_hub.py` |
| 上线综合检查 | `python -B E:\ZeroToJobHub\scripts\release_check.py` |
| 读取/校验 JSON | 优先用 `python -c "import json; ..."`（避免 PS 5.1 GBK 误报） |

---

## 2. 全站「图文讲义型」黄金升级标准（源自 `AGENTS.md` 第 6 条 & 用户《1 Java基础》23 篇参考笔记）

> 详细对标矩阵见（**11 份独立笔记文档，互不覆盖**）：[TEXTBOOK_UPGRADE_PLAN_FROM_YOUDAO_NOTES_2026-12-30.md](./TEXTBOOK_UPGRADE_PLAN_FROM_YOUDAO_NOTES_2026-12-30.md)（《1 Java基础》23 篇 · 59 图）、[CPP_QT_LVGL_NOTE_BENCHMARK_2026-12-30.md](./CPP_QT_LVGL_NOTE_BENCHMARK_2026-12-30.md)（《1 C-C++》61 篇 · 197 图，含 Qt 6 / LVGL / 工具链）、[KOTLIN_NOTE_BENCHMARK_2026-12-30.md](./KOTLIN_NOTE_BENCHMARK_2026-12-30.md)（《3 Kotlin》13 篇 · 28 图，含委托 `by` / 字节码反编译 / Flow）、[MOBILE_NOTE_BENCHMARK_2026-12-30.md](./MOBILE_NOTE_BENCHMARK_2026-12-30.md)（《4 移动端》42 目录 · 264 篇 · 1,345 图）、[FRONTEND_NOTE_BENCHMARK_2026-12-30.md](./FRONTEND_NOTE_BENCHMARK_2026-12-30.md)（《5 前端》7 目录 · 39 篇 · 320 图）、[PYTHON_NOTE_BENCHMARK_2026-12-30.md](./PYTHON_NOTE_BENCHMARK_2026-12-30.md)（《6 Python》2 目录 · 16 篇 · 75 图，38 处深度纠偏）、[GO_NOTE_BENCHMARK_2026-12-30.md](./GO_NOTE_BENCHMARK_2026-12-30.md)（《7 Go》1 目录 · 13 篇 · 15 图，36 处深度纠偏）、[DATABASE_NOTE_BENCHMARK_2026-12-30.md](./DATABASE_NOTE_BENCHMARK_2026-12-30.md)（《9 Database》2 目录 · 7 篇 · 70 图，42 处深度纠偏）、[VCS_GIT_SVN_NOTE_BENCHMARK_2026-12-30.md](./VCS_GIT_SVN_NOTE_BENCHMARK_2026-12-30.md)（《10 版本控制》3 目录 · 13 篇 · 158 图，32 处深度纠偏）、[AGENT_LLM_NOTE_BENCHMARK_2026-12-30.md](./AGENT_LLM_NOTE_BENCHMARK_2026-12-30.md)（《Agent》1 目录 · 12 篇 · 158 图，40 处深度纠偏）及 [SOFTWARE_TESTING_NOTE_BENCHMARK_2026-12-30.md](./SOFTWARE_TESTING_NOTE_BENCHMARK_2026-12-30.md)（《软件测试》1 篇 · 32 原图位，20 处深度纠偏含 STLC/等价类/边界值/判定表/场景法/缺陷生命周期/禅道与 Jira）

---

## 2.5 反模板灌水硬红线（PM 终审一票否决门禁！）

> **PM 抽检预警**：经 PM 静态复查，上一轮曾有脚本在 368 门课顶部批量注入了 `<!-- ZTJH_TEXTBOOK_UPGRADE_2026_12_30:START -->` 通用套话块（充斥着跨课完全重复的“空壳模板”），**此类脚本拼装灌水在终审中一律判 0 分直接打回！**

本轮施工必须**100% 满足以下反水化铁律**：
1. **彻底清除旧模板套话块**：每门课施工时，必须移除或以该课**真实专属内容**完全重写旧 `ZTJH_TEXTBOOK_UPGRADE_2026_12_30` 块，**绝对禁止**全站出现以下任何一句通用套话（PM 终审将运行全仓脚本零容忍扫描，命中任意 1 条即退回返工）：
   - `先说明“示例能运行”解决什么问题、何时不适用`
   - `用最小样例、输入边界、日志或记录证明`
   - `同上，必须在同一口径下比较`
   - `用途/存什么：输入/定义；任务开始时建立，保存问题、约束与原始材料`
   - `用途/存什么：转换/处理；执行核心步骤时产生`
   - `把它想成“先画地图，再走小路”`
   - `需求与版本控制、源码与依赖、构建与运行、测试与可观测性、发布与回滚`（非相关课程不得硬套！）
2. **禁止脚本批量模板生成**：严禁用同一个 Python 模板循环把相同段落/表格/框图骨架塞进多门课！**每张结构框图、每张易混概念对比表、每条开篇脉络与报错案例必须紧扣该课程真实技术/学科细节**（例如 Python 课必须对比 `list vs tuple`、`== vs is`、`sorted() vs .sort()`、多线程 I/O 并发 vs 多进程 CPU 并行、`def vs async def`，而不是空洞的“示例能运行 vs 边界可验证”！）。
3. **跨课重复率门禁**：任意两门不同课程之间，新增导读/对比表/框图的文本重复率必须低于 `15%`；单课自检必须校验「无任何黑名单套话」，命中即强制判 `0` 分进入 `AUTO_REPAIR`！

每门施工课程**必须**逐条达标（100 分制，低于 90 分自动返工自修后再推进下一门）：

1. **开篇脉络直出（20 分）**：正文开头直出 **`是什么（大白话类比）→ 发展/版本演进（标注现行 LTS/推荐基线）→ 体系/分支适用场景 → 核心特点 → 核心组件关系框图`**，严禁把关键背景全缩进折叠块里。
2. **术语中英双标 + 前置冷知识顺手补齐（15 分）**：首次出现的英文缩写/专业术语写清 `缩写 (英文全称) 大白话`；涉及底层概念时补齐前置单位/常识（如 `bit/byte`、字节范围表、协议三要素、电路 `24-pin/8-pin` 等）。
3. **分步操作 + 验证输出 + 过时写法纠偏（15 分）**：环境安装与操作按 `1 / 2 / 3 / 4` 编号分步；每步含**验证命令 + 预期终端输出**；明确标出老教程过时写法（如 Java 勿再手配 `CLASSPATH`/`tools.jar`、勿用 `Data`/`SimpleDateFormat` 替代 `java.time`、JS 勿用 `var` 与 `==`、Python 推荐 `venv`/现代类型标注等）。
4. **易混淆概念独立对比成节（15 分）**：每门课至少 **3 组**（核心语言课 ≥ 5 组）易混概念用表格或独立小节对比（如 `public class` vs `class`、`==` vs `equals`、数组 vs 集合、抽象类 vs 接口、进程 vs 线程、并行 vs 并发、重载 vs 重写、TCP vs UDP）。
5. **结构化框图密度（20 分）**：关键执行流程、内存分布、状态机、协议链路、体系继承关系必配清晰的 **ASCII / 文本结构框图**（或保留既有离线 `.webp` 图解），**每个框里写明「存什么、何时分配/触发」**；核心编程语言课 ≥ **8 张**结构框图，其他课 ≥ **4 张**。严禁留“以后讲”等悬空空白。
6. **大专题拆细 + 正反馈 + 真实报错（15 分）**：绝不把 3–4 个重磅主题硬塞 1 课；保留并强化最小可跑示例（3 分钟见结果）、2–3 个真实报错原文与修复步骤、老手避坑口诀与安全红线。

---

## 3. 图解与运行时保活协议（每次重建 HTML 必做！）

由于 `hobby_book_builder.py` 会从 Markdown 重新生成 HTML，若该课**原本包含内联 `<figure class="ztjh-inline-illus">`**，施工前必须严格执行：

1. **重建前备份**：用 Python 提取原 HTML 中所有 `<figure class="ztjh-inline-illus">...</figure>` 及其所属课节标题关键词（`lesson` 标题去编号后前 10–15 字），存入内存变量或临时清单。
2. **重建后回注**：运行 `hobby_book_builder.py` 后：
   - 确保 `<head>` 含 `<link rel="stylesheet" href="../../assets/course-runtime/illus.css?v=4" />`；
   - 确保 `course.js` 前含 `<script src="../../assets/course-runtime/illus.js?v=3"></script>`；
   - 将备份的每个 `<figure>` 按**匹配 `<article\b[^>]*\bid="lesson-N"[^>]*>`（严禁盲用 `ht.find('id="lesson-N"')`，避免命中侧栏 `data-toc-id`！）**精准回注进对应课节正文。
3. **核验断言**：重建后断言该课 `ztjh-inline-illus` 数量 == 重建前数量，且 `assets/illustrations/<slug>/*.webp` **0 丢失、0 孤儿、0 底部图解速览画廊**。
4. **同步检查**：确保 `widgets/*.html` 声明完整、零外链 `<script>`、无未渲染原始 Markdown 残渣（如裸 `**` / 裸 `###` / 悬空反引号）、标签闭合平衡。

---

## 4. 自治轮询状态机（严禁中途停下问用户！）

DeepSeek 必须维护单一状态文件 **`E:\ZeroToJobHub\docs\deepseek_loop_state.json`**，按以下死循环持续推进，**每完成 1 批（3–5 门）就地落盘检查点，绝不停下来向用户汇报求确认，直到队列清空**：

```text
WHILE 待处理队列 queue 非空:
  1. READ: 读取 deepseek_loop_state.json，取下一门未完成课程 slug（确认 source_dir == null 且非 practical-english-course）
  2. BACKUP_META: 扫描该课现有 HTML 的 ztjh-inline-illus 图解、widgets、course.json 标题/prefix、原 lesson 数
  3. UPGRADE: 按第 2 节 6 条黄金标准升级该课 Markdown（chapters/book.md 或 course.json["chapters"] 全部章），修正过时写法/笔误，严守安全红线
  4. REBUILD: 运行 hobby_book_builder.py 重建 HTML，按第 3 节精准回注所有内联 WebP 图解
  5. SELF_CHECK: 执行第 6 节单课 100 分自检（图解数量守恒、零外链脚本、结构框图数量、开篇脉络齐全、对比表≥3组、无“以后讲/TODO/FIXME”、Markdown/HTML 标签干净）
  6. AUTO_REPAIR: 若任一项失分或报错 -> 当场原地修复 -> 重跑步骤 4-5（单课最多自修 3 轮；仍无法解决则记录到 blocked[] 并附精确原因，继续下一门，绝不卡死整条流水线！）
  7. CHECKPOINT: 更新 deepseek_loop_state.json（done[] / lessons_delta / score / blocked[] / timestamp），若本次改了课数，记录待同步清单
  8. LOOP: 立刻进入下一门，绝不中断等待人工确认！

END_WHILE

FINALIZE:
  - 若有任何课程 lesson 数变更，按需更新 data/courses.manifest.json 中对应课程的 lessons / meta_tag / title / short_title / summary（禁止增删分类或改动无关课程）
  - 运行 python -B E:\ZeroToJobHub\scripts\build_catalog.py
  - 更新 E:\ZeroToJobHub\index.html 中 data/catalog.js?v=<新sha256前8位>、statTotalLessons（若有变化）
  - 运行 python -B E:\ZeroToJobHub\scripts\verify_hub.py（若报错，当场定位修复后重跑，直到 PASS 或如实列出剩余问题）
  - 生成总验收汇报：E:\ZeroToJobHub\docs\DEEPSEEK_TEXTBOOK_FINAL_REPORT_2026-12-30.md
  - 至此才统一通知用户「全部完成，请 PM 终审」
```

---

## 5. 分批执行队列（按 T1–T16 清晰任务标题顺序连续推进）

### 【任务 T1｜Java SE 标杆】Batch 0：全站标杆样板课（`1` 门，必须第一个精雕细琢！）
- **`java-core-se-course`**（现 `24` 课 → 目标 **`32–34` 课 + 附录**，保留 `dev_javase_v1` 与 `Java_SE核心语言零基础到进阶_JDK21教程.html`）：
  - 开篇直出：Java 简介、JDK 8~25 演进表、SE/EE/ME 体系、语言特点、JDK/JRE/JVM 关系框图、**现代 JDK 21 无需手配 `CLASSPATH`/`tools.jar` 的避坑对比**；
  - 补齐 5 大缺口：**`bit`/`byte` 换算 + 8 大类型字节/取值范围完整表**、**`public class` vs `class` 多类规则**、**运算符专题**（一元/二元/三元、自增自减、短路 `&&` vs `&`）、**数组独立课**（连续内存首地址图）、**强/软/弱/虚四种引用**、**网络编程**（IP/端口/TCP/UDP/Socket/`HttpClient`）、**`JUnit 5` 单元测试实操课**；
  - 拆细 2 大拥挤块：并发拆为 `多线程基础 → volatile(JMM 内存图) → CAS 与 AtomicInteger → 锁与同步 → 线程池 7 参数流程图与 JDK 21 虚拟线程`；元编程拆为 `反射(明确 Class 对象在堆、类元数据在元空间) → 注解 → 动态代理`；
  - 必配 ≥ 10 张结构化框图（编译→运行双栏图、栈/堆/元空间三栏图、数据类型转换图、方法栈帧图、数组内存图、`Throwable` 层次图、`Collection/Map` 继承图、JMM 内存可见性图、线程池借还图、IO 分类树、代理调用链路图）；
  - 严格纠偏：禁用 `Data` 拼写错、`SimpleDateFormat` 线程不安全示例（主讲 `java.time`）、禁用永久代/手配 `CLASSPATH`/`tools.jar`。

### 【任务 T2｜C++/Qt 6/LVGL 标杆】Batch 0B：C++/Qt/LVGL 图文讲义标杆样板（`2` 门，紧随 T1 执行！）
> 注：`c-zero-to-job`、`cpp-zero-to-job` 属 `scratch` 只读镜像，**严禁修改**，仅升级原生 `Qt` 与 `LVGL` 两门课！
- **`qt-cpp-gui-course`**（保留 `Qt6_跨平台桌面GUI零基础到求职教程.html` 与原 `storage_prefix`）：对标《1 C-C++》中 `3 Qt/` 20 篇（128 图）+ 根目录 5 篇 IDE 工具链，强化：
  - **多工具链选型与分步配置**（Qt Creator / VS / CLion / VSCode + CMake/Ninja，标注 Qt 6 LTS 主线 vs Qt 5.14.2 历史兼容）；
  - **明确写出 Qt 6 官方推荐优先使用 `std` 容器**（`std::vector` 等）；
  - **必配结构框图 ≥ 10 张**：`QMainWindow` 五区布局图、对象树与父子内存回收图、信号槽/事件循环分发图、`QEvent` 捕获处理图、`QIODevice` I/O 继承树、Model/View 分离架构图、`QThread` 跨线程通信图、`QTcpSocket`/`QUdpSocket` 时序图、`tr()` 多语言 `.ts/.qm` 流程、GStreamer 管道 `element/pad` 图；
  - **补齐空缺提醒**：注明旧 `Qt Data Visualization` 在 Qt 6 中向 `Qt Graphs` 演进；**纠偏提醒**：勿将单目（`++`/`--`）与双目（`+ - * /`）写反。
- **`esp32-idf-lvgl-iot-firmware-course`**：对标 `LVGL/` 与嵌入式内存模型，强化 **LVGL 显示缓冲/双缓冲与 `ESP-IDF` 任务栈/堆/PSRAM 内存布局框图**、交叉编译/烧录分步验证输出。

### 【任务 T3｜Kotlin 标杆】Batch 0C：Kotlin 图文讲义标杆样板（`1` 门，紧随 T2 执行！）
- **`kotlin-zero-to-job`**（现 `26` 课 → 目标 **`30–32` 课 + 附录**，保留 `Kotlin_零基础到精通与跨平台实战教程.html` 与原 `storage_prefix`）：对标《3 Kotlin》13 篇（28 图），重点补齐 PM 实测检出的 **6 大缺口**：
  - **IDEA 分步建项 + `Show Kotlin Bytecode → Decompile` 反编译教学法**（教会读者用字节码透视 `data class`/`object`/`by lazy`/扩展函数/Lambda 语法糖本质）；
  - **单开独立课《委托 `by`：类委托与属性委托》**（“A 的工作交给 B 来做”：类委托、`by lazy`、`Delegates.observable`、`by viewModels()` 与自定义 `getValue`/`setValue`）；
  - **补齐 `enum class` 枚举类**，形成 `enum / data / sealed / object / inner / value class` 完整对比表；
  - **补齐 `Kotlin ↔ Java` Class 对象与注解互操作**：`Foo::class`（`KClass`）vs `Foo::class.java`（Java `Class`）vs Java `.class`/`.getClass()`，以及 `@JvmStatic`/`@JvmOverloads`/`@JvmField`/平台类型 `String!`；
  - **扩写 `Flow / StateFlow / SharedFlow` 数据流**：对标单篇 12 图密度，配 ≥ 3 张数据流框图（冷流 `emit → flowOn(只切上游) → collect`、热流 `StateFlow`/`SharedFlow`、**MVVM 中替代 `LiveData` 及对比 RxJava**、背压 `buffer`/`conflate`/`collectLatest`、`repeatOnLifecycle`）；
  - **补齐其余结构框图（全课 ≥ 10 张）**：Lambda 逐步简写图、`kotlin.collections` 只读/可变继承全景图、泛型 `in`/`out` 协逆变图、OS 线程 vs 协程状态机切换图、委托转发图；
  - **纠偏与现代基线**：统一 **Kotlin 2.0+（K2）+ JDK 21 LTS + `build.gradle.kts`**；修正笔误（`IDEA` 非 `IEAD`、`MVVM` 非 `MMVM`）；严禁示范滥用 `GlobalScope`。

### 【任务 T4｜移动端 5 门标杆】Batch 0D：移动端图文讲义标杆样板（`5` 门，紧随 T3 执行！）
> 注：`apple-dev-course`、`android-framework-course` 属 `scratch` 只读镜像，**严禁修改**！
1. **`android-app-zero-to-pro`**：对标《4 移动端》Android 应用层（自定义 View/Canvas/Paint/事件分发三层链/属性动画/OkHttp+Retrofit+协程/Drawable+LruCache/Material 3/Jetpack+Compose/Scoped Storage），全面纠偏废弃项（废弃 `AsyncTask`/`Volley`/`RxJava2`/`MultiDex`/`DataBinding`/`EventBus` → 现代协程+Flow+Compose+ViewBinding+ViewPager2），杜绝 `watch_parent`/`LrhCache`/`Retrofifit`/`Lottie csv`/`KTS` 笔误。
2. **`harmonyos-arkts-course`**：修正官方 DevEco Studio 地址（`developer.huawei.com`，严禁用 `hmxt.org`），突出 HarmonyOS NEXT 纯 Stage 模型 + ArkUI 状态管理图 + 网络/Preferences/RDB/通知。
3. **`flutter-dart-course`**：补强 Dart 语法/类/库前置与 Flutter Widget/Element/RenderObject 三棵树渲染框图。
4. **`jni-ndk-course`**：补齐 JNI 桥接图、动静态注册、线程 `AttachCurrentThread`、CMake、交叉编译 FFmpeg 与 **Android 15 强制 16KB 页对齐**，纠正 Ubuntu 装 `yum` 误用。
5. **`mobile-arch-mvi-modular-cicd`**：补齐 `MVC → MVP → MVVM → MVI` 演进对比图、组件化（**KSP 替代 APT**）、正式签名/Analyze APK 与发布到 **MavenCentral Central Portal / JitPack**。

### 【任务 T5｜前端与微信小程序 5 门标杆】Batch 0E：前端与微信小程序图文讲义标杆样板（`5` 门，紧随 T4 执行！）
1. **`html-css-js-foundation`**：补齐 VS Code 格式化与 DevTools 实时调样式分步、HTML5 语义化骨架图、块级/行内/行内块 3 模式对比表（纠偏 `VSVode`）。
2. **`css-modern-layout-course`**：补齐盒模型（`content-box` vs `border-box`）图、Flexbox/Grid 轴向图、`position` 参照图（纠偏 `buttom` → `bottom`）、明确 `float` 仅用于文字环绕、HTTP/2 下 SVG 替代雪碧图、`@container` 容器查询与 `clamp()` 流体排版。
3. **`mobile-h5-course`**：补齐物理像素/逻辑像素/DPR/Viewport 图解、`rem`/`vw` 适配对比、`100dvh` 与刘海屏安全区、2D `transform` 合成层动画。
4. **`wechat-miniprogram-cloud`**：对标《5 前端》微信小程序 13 篇（144 图），强化双线程模型图、冷/热启动与生命周期图、`{{ }}` 绑定（纠偏 `{(}}`）、自定义组件、npm 构建、2MB/20MB 分包与 `lazyCodeLoading`、**明确纠偏 `wx.login()`（标准登录）vs `wx.pluginLogin()`（仅限插件）**、`chooseAvatar` 持久化、`wx.getLocation` 隐私权限审核红线与云开发 JSON 集合模型。
5. **`typescript-vue3-course`**：补齐 Vue 3 渐进式架构图、Proxy 响应式原理图、`ref` vs `reactive` 对比、生命周期图与 Axios 拦截器链路。

### 【任务 T6｜Python 生态 4 门标杆】Batch 0F：Python 生态图文讲义标杆样板（`4` 门，紧随 T5 执行！全原生可改，0 镜像冲突）
> 详细 38 处纠偏见 [PYTHON_NOTE_BENCHMARK_2026-12-30.md](./PYTHON_NOTE_BENCHMARK_2026-12-30.md)；**严禁收录 PyCharm 破解链接/脚本与任何真实个人 QQ/邮箱！**
1. **`python-zero-to-job`**（现 `26` 课 → 建议扩至 **`30–32` 课 + 附录**，保留 3 张 WebP 图解与 `py_env_gen.html`！）：对标《6 Python》第 1–10 篇，补齐 Python 起源与解释器执行链框图、正版三端环境（PyCharm Community / VS Code / `uv`）、`match...case`、f-string 精度控制、`//` 整数除法、`not`、**纠偏 `for` 循环无块级作用域**、5 大容器（附 Java 对照表、**Python 3.7+ `dict` 有序**、**`sorted(..., key=...)` 与 `reverse=False` 默认值**、**`dict` 键可哈希**、`my_list[1][1]`）、`with open`（文本 `read(n)` 按字符）、异常传递与禁裸 `except:`、模块/`__all__`/PEP 420 命名空间包、OOP 魔术方法（**纠偏 `__lt__` 符号、双下划线名称改写原理、`abc.ABC`/`Protocol`、C3 MRO、`int | str`**）、闭包与 `@functools.wraps` 装饰器、**GIL 下多线程 I/O 并发 vs 多进程 CPU 并行框图**、TCP Socket（防断连空字节死循环）、正则（**纠偏 `[a-zA-Z]` 非 `[a-zA-z]`、`findall` 返回列表**）、`httpx`/`requests`（`timeout` + 禁 `verify=False`），配 **≥ 10 张专属业务框图**。
2. **`web-scraping-compliance-course`**：对标《6 Python》第 10、11、15 篇，补齐 `robots.txt` + 官方 API 优先（如 TMDB 官方 API）决策树、`lxml`/XPath 1-based 速查表、`urljoin` + 礼貌限速 + `utf-8-sig` CSV、`Session` 与 `timeout`/TLS 红线，强化 **Playwright vs Selenium 4（Selenium Manager / `--headless=new` / 禁降级 3.3.0 / `WebDriverWait` / `driver.quit()` / 避开 Unicode 假连字符）** 对比。
3. **`python-fastapi-django-prod`**（保留 `fastapi_schema_lab.html`！）：对标《6 Python》第 16 篇，明确官方地址 `fastapi.tiangolo.com` 与 **`pip install "fastapi[standard]"`**、3 种启动方式、RESTful 规范、`Pydantic v2`、`Depends()`、`StaticFiles`、**全局异常处理显式返回 `status_code=500`**、`async def` vs `def` 事件循环防阻塞框图。
4. **`python-pandas-polars-duckdb-analytics-course`**（保留 `py_analytics_lab.html`！）：对标《6 Python》第 12、13、14 篇，补齐 Jupyter Notebook 单元流、Pandas 2.x 清洗（**纠偏 `drop_duplicates` / `pd.to_datetime`**）、Matplotlib（**纠偏 `hist` vs `plot`、`axes.unicode_minus=False`**）、`pyecharts`（**纠偏 JSON 语法与 `"label"` 非 `"lable"`、勿覆盖内置 `map()`**）以及 **PySpark 3.x/4.x `SparkSession` + DataFrame 对比 RDD（纠偏 Action 后勿 `.collect()` 与 `numSlices`）**。

### 【任务 T7｜Go 语言与 Redis 标杆】Batch 0G：Go 高并发后端图文讲义标杆样板（`1` 门，紧随 T6 执行！）
> 详细 36 处纠偏见 [GO_NOTE_BENCHMARK_2026-12-30.md](./GO_NOTE_BENCHMARK_2026-12-30.md)；**严禁修改 `redis-zero-to-job` 只读镜像！严禁收录 GoLand 破解链接/脚本！**
1. **`go-backend-course`**（现 `34` 课 → 建议扩至 **`36–38` 课 + 附录**，保留 `01-goroutine-channel-pipes.webp` 内联图解与 `go_conc_lab.html`！）：对标《7 Go》13 篇，补齐/纠偏：
   - **现代环境基线**：Go 1.22–1.25+ Go Modules 主线（**纠偏禁用 `GO111MODULE=off` 与 `$GOPATH/src`**）、官网 `https://go.dev` + `GOPROXY=https://goproxy.cn,direct`、正版免费 VS Code + `gopls`、`go work` 多模块工作区；
   - **基础与容器补全**：补齐 **`rune` vs `byte` UTF-8 汉字遍历坑**、零值精确分类（数组/结构体是值类型非 `nil`）、`type T int` 新类型 vs `type T = int` 别名、`make` vs `new` 独立对比表、**`init()` 跨包初始化执行顺序框图**、**切片三要素与 `append` 容量内原地覆写原数组真相（+ 三索引切片 `a[1:4:4]`）**、Go 1.21+ `clear(m)` 与并发读写 `map` 致命崩溃；
   - **OOP/接口/错误处理**：纠偏单引号 `'a'` 仅限 `rune`、双引号 `"..."` 为 `string`、Getter 去 `Get` 前缀、Go 1.18+ `any`、接口双字结构与 `nil interface` 陷阱、`switch v := s.(type)`、显式 `error` + `%w`/`errors.Is`/`errors.As`（禁把 `panic`/`recover` 当业务异常）；
   - **文件/JSON/并发/网络/反射/Redis**：**`os.ReadFile`/`WriteFile` 取代废弃 `io/ioutil`**、纠偏 `O_WRONLY|O_CREATE|O_APPEND` 与检查 `Flush()` 错误、JSON 导出字段/`omitempty`/`json:"-"`/`float64` 精度坑、**纠偏 Goroutine 为 GMP M:N 多核并行（绝非单线程！）**、`defer wg.Done()` 防 `panic` 死锁、`select` 配合 `time.After`/`ctx.Done()`（勿误用 `default`）、`sync.Once`/`atomic.Int64`、TCP 服务端 `Accept` 错误 `continue` + `io.EOF` + 超时、**反射合法 Tag（`json:"name"` 必加双引号）+ 传指针修改字段 + `Type` vs `Kind`**、**`go-redis/v9` 正确签名（`TxPipelined` 双返回值、`Watch` 单返回值、`context.WithTimeout`、`defer rdb.Close()`、Lua 原子性 vs `MULTI/EXEC` 无回滚、`SCAN` 替代 `KEYS *`、Docker Redis 7 替代 2016 Windows 3.2）**。配 **≥ 10 张 Go 专属框图**！

### 【任务 T8｜关系型数据库与 SQL 标杆】Batch 0H：数据库与 SQL 图文讲义标杆样板（`3` 门，紧随 T7 执行！）
> 详细 42 处纠偏见 [DATABASE_NOTE_BENCHMARK_2026-12-30.md](./DATABASE_NOTE_BENCHMARK_2026-12-30.md)；**严禁修改 `mysql-zero-to-job`、`postgresql-course`、`redis-zero-to-job` 三门只读镜像！严禁收录 Softonic 下载站或 DataGrip 激活绕过！**
1. **`sql-zero-to-pro`**（现 `24` 课 → 建议扩至 **`28–30` 课 + 附录**，保留 `01-sql-joins-venn.webp`、`02-sql-execution-order.webp` 与 `sql_join_viz.html`！）：对标《9 Database》7 篇，全量落实 42 处纠偏：DB/DBMS/RDBMS/SQL 脉络、安全登录（禁命令行明文 `-p密码` 与空密码 root）、`SELECT DATABASE()` 与 `-- ` 后置空格注释、4 大数据类型字节表（**纠偏 `DECIMAL` 每 9 位占 4 字节、金额禁浮点、`DATETIME` 5 字节、`TINYBLOB` 为二进制、`INT(11)` 废弃、补 `JSON`**）、DDL/DML/DQL/DCL/TCL 五分类（**纠偏 `DQL`=Data Query Language、`COMMIT/ROLLBACK` 属 TCL、MySQL 8.0 废除 `GRANT...IDENTIFIED BY`、默认 `caching_sha2_password`**）、完整 DQL 执行顺序框图、六大约束与三范式/反范式权衡（纠偏 `ON DELETE CASCADE`、`AND` 替代 `&&`）、多表连接（**明确 MySQL 无 `FULL OUTER JOIN`、全外含交集、`UNION` 去重 vs `UNION ALL` 高效、`NOT IN` 遇 `NULL` 坑**）、单/多行函数（**纠偏 `TRIM('a' FROM ...)`、`FORMAT(x, 2)`、`COUNT(*)`/`COUNT(1)` 含 NULL、`HAVING` 在 `ORDER BY` 前、`NOW()`/`DATEDIFF`/`DATE_FORMAT(date, fmt)`、`%H` 24 小时制**）、事务 ACID/隔离级别（**教室隔墙类比 + `SELECT @@transaction_isolation` 替代已删 `@@tx_isolation` + InnoDB MVCC & Next-Key Lock 框图**）、InnoDB **`.ibd`** 与视图更新限制、B+Tree/R-Tree（InnoDB 5.7+ 支持）与 **6 大索引失效实战**、**纠偏 `CRUD`（R=查 Retrieve，D=删 Delete）**。配 **≥ 10 张专属框图**！
2. **`oracle-database-course`**（保留 3 张 WebP 图解与 `oracle_mysql_pg_diff.html`！）：强化 Oracle vs MySQL vs PostgreSQL 核心方言对照（双引号 `"别名"` 标准、原生 `FULL OUTER JOIN`、`TO_CHAR` vs `FORMAT`、默认 `READ COMMITTED` vs `REPEATABLE READ`、`Undo/Redo/MVCC` 框图）。
3. **`sqlite-local-first-course`**（保留 `01-wal-log-flow.webp` 与 `sqlite_pragma_lab.html`！）：强化 `STRICT` 强类型表、`PRAGMA foreign_keys = ON`、`WAL` 并发模型与索引执行计划框图。

### 【任务 T9｜版本控制 Git / SVN / GitLab 标杆】Batch 0I：版本控制图文讲义标杆样板（`3` 门，紧随 T8 执行！全原生可改，0 镜像冲突）
> 详细 32 处纠偏见 [VCS_GIT_SVN_NOTE_BENCHMARK_2026-12-30.md](./VCS_GIT_SVN_NOTE_BENCHMARK_2026-12-30.md)；**严禁出现任何真实个人 GitHub Token / 密码 / 手机号 / 邮箱！**
1. **`git-zero-to-pro`**（现 `24` 课 → 建议扩至 **`26–28` 课 + 附录**，保留 `01-git-four-zones.webp`、`02-merge-vs-rebase-tracks.webp` 与 `git_rescue_sim.html`！）：吸收《10 版本控制》`1 Git` 8 篇精华并落地全部纠偏：集中式 vs 分布式架构图、文件 4 状态机图、现代 **`git switch`/`git restore` + `main` + `apt install git`**、`git diff --no-index` 辨析、安全删分支 `git branch -d` vs `-D`、**纠偏合并冲突提交禁带文件名（`git add` 后直接 `git commit`）**、GitHub 废弃密码改用 **Fine-grained PAT（最小权限，禁全勾）**、**SSH `ed25519` + `~/.ssh/config` 多账号免密（纠偏“只能单账号”）**、`--no-ff` vs `--squash` vs `rebase` 轨道对比、国内 Gitee 与 IDEA 集成（正确颜色红/绿/蓝、三栏解冲突、项目级 `.gitignore` 优先于全局正斜杠 `excludesfile`）、GitFlow（纠偏 `develop` 命名）vs GitHub Flow / Trunk-Based 适用边界。配 **≥ 10 张专属框图**！
2. **`svn-zero-to-pro`**（保留 `svn_workflow_lab.html`！）：吸收 `2 SVN` 5 篇精华：明确现代定位（Git 主导软件工程，SVN 适用大二进制资产/精细路径权限）、补齐 **VisualSVN Server + TortoiseSVN 9 种状态图标表**、`FSFS` 取代废弃 `BerkeleyDB`、多仓库 `svnserve -d -r` 与 `authz`/`passwd` 配置、**纠偏 Windows 服务 `sc create binPath=` / `sc delete`（禁 `net delete`/`bindpath`/`svnserve.ext`/`#` 注释）**、严守 **`anon-access = none` + HTTPS 生产红线**、标准 `svn resolve` 解冲突与 Reverse Merge 服务端回滚。
3. **`gitlab-bitbucket-gitea-selfhost`**（保留 `git_platform_lab.html`！）：对比局域网自建 **GitLab CE（≥8GB RAM）vs 轻量 Gitea/Forgejo（<512MB）**、淘汰 EOL CentOS 7 改用 **Ubuntu 24.04/Rocky 9 + Docker Compose**、**严禁“关闭防火墙”（仅放行 80/443/22）**。

### 【任务 T10｜AI Agent 与本地大模型 6 门标杆】Batch 0J：AI Agent / AI 编程 / 本地推理 / LLM 全栈图文讲义标杆样板（`6` 门，紧随 T9 执行！）
> 详细 40 处纠偏见 [AGENT_LLM_NOTE_BENCHMARK_2026-12-30.md](./AGENT_LLM_NOTE_BENCHMARK_2026-12-30.md)；**严禁修改 `ai-agent-course` 只读镜像！严禁出现任何真实 API Key / GitHub PAT / 飞书 App Secret / 密码！**
1. **`ai-agent-usage-guide`**（多章结构 `00_intro.md`..`07_appendices.md`，务必按 `course.json["chapters"]` 逐章升级！）：吸收《1 OpenClaw》《2 Hermes Agent》《3 Claude Code》《6 Antigravity CLI》《DeepSeek Harness》并补齐空白的 **OpenAI Codex CLI** 与 **Gemini CLI**，构建七大 Agent 工具全景选型表；落地纠偏：`openclaw --version`（非 `openclaw-cn`）、飞书 DM 默认 `pairing`/`allowlist` + `per-channel-peer` 隔离（禁 `open`）、最小飞书权限、`plugins.allow` 白名单、`openclaw gateway restart`、`.wslconfig` 新版 `[wsl2]` 节、Hermes `SOUL.md`/三层记忆/Auxiliary 8 路由/Skill Markdown 正文用 `<!-- -->` 而非 `#` 当注释、GitHub Fine-grained PAT 最小权限、`hermes dashboard` 默守 `127.0.0.1`、Docker 沙箱无害验证（禁 `rm -rf /`）、`agy` 仅在项目目录授予工作区信任。配 **≥ 10 张专属框图**！
2. **`ai-coding-ide-cursor-claudecode-course`**（**保留 3 张 WebP 图解**！）：对标《3 Claude Code》全套实战并纠偏全部 10 处高危真坑：`HTTPS_PROXY`（非 `https_pnoxy`）、`~/.claude/CLAUDE.md`（非 `CALUDE.md`）、`~/.claude/settings.json`（非 `.claude/.claude.json`）、`hasCompletedOnboarding: true` 布尔值、合法无注释纯 JSON、`permissions.allow` 严格 PascalCase `"Write"`（非 `"write"`）、YAML Frontmatter 半角冒号+空格（禁中文 `：`）、`/config` & `/rename`、`/resume` 为恢复并继续会话、API Key 严禁提交 `.claude/settings.json`（放环境变量或 `.claude/settings.local.json`）、新项目启动三件套（`CLAUDE.md` + `settings.json` + `.gitignore`）。
3. **`vibe-coding-course`**：吸收《Vibecoding》完整方法论（Karpathy 理念、适用/禁区、Leader-Worker/Pipeline/Peer-to-Peer 多 Agent 协作、Plan-Act-Observe-Reflect 循环、MECE 拆解、SDD 规范驱动 = `PRD.md` 用户故事+Given/When/Then 验收 + `SPEC.md` + 质量规范 + `specs/` 目录管理），并补强生产上线 4 大安全防线（常见漏洞/幻觉包/Git 存档/自动化验收）。
4. **`local-llm-vllm-sglang-course`**：吸收《WSL-Linux部署Ollama》与《Win-DeepSeek部署》，补齐 CUDA、WSL2 手动 `.tar.zst` 解压与 systemd 服务（纠偏 `Environment="PATH=..."` 不展开 `$PATH` + `/etc/wsl.conf` `systemd=true` + Python 3.12 `venv`/`uv` 防 PEP 668）、PyCharm 连接 WSL2、Windows `OLLAMA_MODELS` 迁盘与 Chatbox/Cherry Studio、**纠偏 `1.5b` 量化仅需 2–4GB 显存（非 10G）及 671B MoE（激活 37B）vs 蒸馏小模型架构差异**、纠偏百度千帆 `qianfan` URL 与 1M tokens ≈ 150–170 万汉字、纠偏 Python Ollama 代码 `model=`/`messages=`/`st.session_state["message"].append({...})` 语法与多轮记忆。
5. **`ai-app-architecture-llmops-gateway-course`**（**保留 3 张 WebP 图解**！）：吸收《AI大模型》与《LangChain》，落地 Apifox/curl → OpenAI SDK（DeepSeek / 阿里云百炼 `compatible-mode/v1` / 本地 Ollama `localhost:11434/v1` 必传 `api_key="ollama"`）→ Streamlit 多会话聊天完整实战；落地纠偏：官方标准模型名标注、流式双通道 `delta.reasoning_content` + `delta.content` + `if not chunk.choices: continue`、无界上下文滑动窗口截断、禁 `%s` 格式化用户输入防 `%` 崩溃、`sort(reverse=True)` 为降序、`width="stretch"` 版本说明与 `write_stream` 防闪烁、**彻底淘汰 LangChain 0.1/0.2 已废弃的 `ConversationChain`/`ConversationBufferMemory`/`llms.Tongyi`，升级为 LangChain 0.3/1.0 LCEL + `ChatOpenAI`/`ChatTongyi` + LangGraph `MemorySaver`**、纠偏 `DASHSCOPE_API_KEY`（去空格）与 `end=""`。
6. **`mcp-a2a-agent-evals-course`**：吸收《2 Hermes Agent》MCP（本地 Stdio vs 远程 Streamable HTTP + 最小权限环境变量注入）、8 阶段生命周期 Hooks（`on_session_start`..`on_session_end`）终端审计插件、三层记忆架构（`MEMORY.md`/`USER.md` + 外挂记忆 + SQLite FTS5 `state.db`）、Docker 沙箱隔离与 Harness 上下文/费用监控评测闭环。

### 【任务 T11｜软件测试与质量工程 4 门标杆】Batch 0K：软件测试、用例设计、自动化与性能压测图文讲义标杆样板（`4` 门，紧随 T10 执行！全原生可改，0 镜像冲突）
> 详细 20 处纠偏见 [SOFTWARE_TESTING_NOTE_BENCHMARK_2026-12-30.md](./SOFTWARE_TESTING_NOTE_BENCHMARK_2026-12-30.md)；**务必 100% 保活 4 门课合计 11 张既有离线 `.webp` 图解（5 + 2 + 2 + 2）！**
1. **`software-testing-automation-course`**（**保留 5 张 WebP 图解**！）：主承载《软件测试》全篇精华并补齐站内实测 `0` 覆盖缺口（**场景法/流程图法、错误推断法、冒烟测试、禅道 & Jira、瀑布/V/W/敏捷测试模型、静态 vs 动态测试、Alpha vs Beta、严重程度 Severity vs 优先级 Priority 四象限矩阵**）；落地全部 20 处纠偏：集成测试不限于接口测试、**纠偏灰盒测试 UI 完全可见**、淘汰 IE/Win7 换现代兼容矩阵、**纠偏 STLC“缺陷管理”非“权限管理”**、讲透有效合并/无效不合并（防缺陷屏蔽）、开/闭区间离点坐标轴口诀、**纠偏判定表《欠费或关机》第 4 列“不欠费且不关机”必为允许主被叫**、纠偏《文件修改规则》仅第 2 列错应只输 `M`、补全 11 状态缺陷生命周期图与“缺陷优先级”非“权限优先级”、统一标准缺陷标题公式、修正“登录”非“登陆”及发布文章 12 条统计一致、补全登录防刷/抓包绕过/弱网与发文 XSS/图片白名单测试点。配 **≥ 10 张专属框图**！
2. **`api-load-testing-k6-jmeter-pytest`**（**保留 2 张 WebP 图解**！）：衔接“接口测试 + 性能测试”跃迁，辨析集成测试 vs 接口测试、强化性能质量模型（QPS/TPS/RT/P95/P99/并发瓶颈）。
3. **`frontend-testing-playwright-vitest`**（**保留 2 张 WebP 图解**！）：衔接“Web 自动化与现代浏览器兼容性”跃迁（Chrome/Edge/Safari/Firefox 现代矩阵替代 IE）。
4. **`mobile-app-qa-appium-maestro-perf`**（**保留 2 张 WebP 图解**！）：衔接“移动端 App 与小程序兼容性/弱网/端侧性能”跃迁（Android/iOS/HarmonyOS 真机矩阵）。

### 【任务 T12｜其余 5 门核心语言主干】Batch 1：其余核心编程语言原生主干（`5` 门，排除已提级 T3 `kotlin` / T6 `python` / T7 `go`）
> 注：`c-zero-to-job`、`cpp-zero-to-job` 为只读镜像，**严禁修改**！
1. `javascript-core-course` *(保留 3 张 WebP 图解与 `browser_loop_lab.html`！并对照《5 前端》补齐 7 种原始类型含 `symbol`/`bigint`、禁 `var`、`addEventListener` 替代 `onclick`、函数动词命名规范与 DOM 节点树图)*
2. `typescript-language-course`
3. `rust-systems-course`
4. `csharp-dotnet-course`
5. `php-laravel-modern-backend`

### 【任务 T13｜后端与工程 `dev` 全量】Batch 2：`dev` 其余原生课程（`78` 门，排除 T1/T2/T3/T5/T6/T7/T8/T9/T11/T12 中已完成的 `dev` 课程）
按 `data/courses.manifest.json` 的 `order` 顺序遍历 `group == "dev"` 且 `source_dir == null` 且未在前面批次完成的课程（重点先攻：React 19 补齐原笔记空白、JavaWeb/MyBatis/Spring Cloud/JVM、MongoDB/NoSQL/数据迁移 CDC、MQ/ES、K8s/SRE/云架构、Code Review/GitHub 协作、LLM/Agent 安全课同步密钥隔离与私聊配对红线、Web 安全与逆向取证；`android-reverse-engineering-lab` 与 `mobile-app-analysis-hardening-course` 严守授权审计与防御加固红线，禁外挂/抢红包/未授权 Hook，纠正 `frida` / Python 3.11+ 环境）。

### 【任务 T14｜AI 与客户端 `ai+client` 全量】Batch 3：`ai` + `client` 其余原生课程（`27 + 30 = 57` 门，排除 T4 的 5 门 `client` 课程、T6 的 1 门 `ai` 课程与 T10 的 6 门 `ai` 课程）
按 `order` 顺序遍历 `group in ("ai", "client")` 且 `source_dir == null` 且未在 T4 / T6 / T10 完成的课程（重点补充模型训练/推理流水线图、RAG 链路图、数据分析与 BI 课同步 Pandas/Matplotlib 纠偏、AOSP/`Android.bp`/WinScope/AIDL HAL/CarService SOA 架构图、Shader 渲染管线图；明确 AOSP 编译建议 ≥32–64GB 内存 + Python 3、AIDL HAL 取代传统 HAL/HIDL、Android 9+ Hidden API 限制）。

### 【任务 T15｜硬件与嵌入式 `hw` 全量】Batch 4：`hw` 原生课程（`45` 门，排除 T2 的 `esp32-idf-lvgl-iot-firmware-course`）
按 `order` 顺序遍历 `group == "hw"` 且 `source_dir == null` 且未在 T2 完成的课程（重点补充电路引脚/供电/LOTO 安全图、协议帧/状态机图、机械公差与工艺流程图；`stm32-hal-rtos-baremetal-course` 与 `embedded-linux-yocto-uboot-bringup-course` 强化 C 内存布局、结构体对齐、栈/堆分区与交叉编译流程；**严格保留全部强电与机械生命安全红线**）。

### 【任务 T16｜通识/商管/金融/生活全量】Batch 5：`start` + `biz` + `finance` + `life` 原生课程（`28 + 40 + 19 + 61 = 148` 门）
按 `order` 顺序遍历 `group in ("start", "biz", "finance", "life")` 且 `source_dir == null` 且排除 `practical-english-course` 的课程（重点补充流程泳道图、核心术语中英/大白话表、优劣对比表、伪科学/诈骗/健康/法律免责红线；`office-python-excel-auto-course` 同步 `utf-8-sig` CSV、`with open` 与正版环境规范）。

> **总计可施工原生课（T1–T16）**：`1 + 2 + 1 + 5 + 5 + 4 + 1 + 3 + 3 + 6 + 4 + 5 + 78 + 57 + 45 + 148 = 368` 门（经 Python 实测核验，零遗漏、零重复）。

---

## 6. 单课 100 分自检清单 & 终审报告模板

### 单课自检项（每门课施工后必跑）
1. 开篇直出脉络齐全（定义/演进/体系/特点/组件图，不藏折叠块）— 20 分
2. 术语中英双标 + 前置冷知识齐全 — 15 分
3. 操作分步 + 验证命令/预期输出 + 过时写法避坑提醒 — 15 分
4. 易混概念对比表/小节 ≥ 3 组（语言课 ≥ 5 组）— 15 分
5. 结构化框图达标（核心语言课 ≥ 8 张，其余 ≥ 4 张），无“以后讲/TODO/FIXME/略” — 20 分
6. 正反馈可跑示例 + 真实报错排查 + 安全红线完整 + 原图解 `ztjh-inline-illus` 数量 100% 守恒 + `ext_scripts == 0` — 15 分

### 终审报告文件：`E:\ZeroToJobHub\docs\DEEPSEEK_TEXTBOOK_FINAL_REPORT_2026-12-30.md`
全部批次完成后必须生成，包含：
- **总览统计**：计划 `368` 门 / 完成数 / 跳过数（`17` 镜像 + `practical-english-course`）/ 阻塞数（`blocked[]`）
- **十一大标杆任务（T1 Java SE / T2 Qt 6 & LVGL / T3 Kotlin / T4 移动端 5 门 / T5 前端与小程序 5 门 / T6 Python 生态 4 门 / T7 Go 与 Redis 1 门 / T8 关系型数据库与 SQL 3 门 / T9 版本控制 Git/SVN/GitLab 3 门 / T10 AI Agent 与本地大模型 6 门 / T11 软件测试与质量工程 4 门）详单**：原课数 → 新课数、新增课时清单、专属结构框图清单、过时写法与笔误纠偏清单（另附 17 门镜像只读未改声明 + **全仓 `0` 处旧模板灌水套话残余扫描原样输出**）
- **各批次汇总表**：每门课改动前后 `lessons`、`box_diagram_count`、`illus_before == illus_after`、`self_score`
- **全局命令校验原样输出**：`build_catalog.py` 与 `verify_hub.py` 最后结果（含 `courses` / `lessons` / `ext_scripts` / `doneKey`）
- **遗留/风险与建议 PM 重点抽查清单**（至少列出 10 门重点抽查课程与任何未能自动修复的 `blocked` 项）
- **明确声明**：未修改 `scratch`、未修改 17 门镜像、未打开浏览器、未执行 `git commit` / `git push`、无残留 `test_*.py`
