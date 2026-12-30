# 【总任务标题】ZeroToJobHub 全站 368 门教程「图文讲义型」去水化重写与十一大笔记标杆自治轮询（任务 T1–T16）

> 适用范围：整合《1 Java基础》《1 C-C++》《3 Kotlin》《4 移动端》《5 前端》《6 Python》《7 Go》《9 Database》《10 版本控制》《Agent》《软件测试》全部 **11 份独立对标文档**，内置 PM「反模板灌水」一票否决门禁，按 **任务 T1–T16** 清晰标题分段，直接复制下面代码块转发给 DeepSeek 即可。

```markdown
# 【总任务：ZeroToJobHub 全站 368 门课程图文讲义升级 · 十一大标杆自治轮询（T1–T16）】

你是 E:\ZeroToJobHub 项目的执行开发（DeepSeek），主代理（PM）已签发最新主控总任务单。请先完整阅读以下文档再开工：
1. E:\ZeroToJobHub\AGENTS.md（重点：第 6 条「全站教程黄金写法规范」与第 5 节全部安全红线）
2. E:\ZeroToJobHub\docs\DEEPSEEK_TEXTBOOK_AUTOLOOP_MASTER_ORDER_2026-12-30.md（完整施工边界、第 2.5 节反模板灌水一票否决门禁、T1–T16 任务队列、图解保活协议与 100 分自检）
3. 十一份用户有道云笔记独立对标文档（全部保留、互不覆盖）：
   - 【T1 对标】E:\ZeroToJobHub\docs\TEXTBOOK_UPGRADE_PLAN_FROM_YOUDAO_NOTES_2026-12-30.md（《1 Java基础》23 篇 · 59 图）
   - 【T2 对标】E:\ZeroToJobHub\docs\CPP_QT_LVGL_NOTE_BENCHMARK_2026-12-30.md（《1 C-C++》61 篇 · 197 图，含 Qt 6 / LVGL / 工具链）
   - 【T3 对标】E:\ZeroToJobHub\docs\KOTLIN_NOTE_BENCHMARK_2026-12-30.md（《3 Kotlin》13 篇 · 28 图，含委托 by / 字节码反编译 / Flow）
   - 【T4 对标】E:\ZeroToJobHub\docs\MOBILE_NOTE_BENCHMARK_2026-12-30.md（《4 移动端》42 目录 · 264 篇 · 1,345 图）
   - 【T5 对标】E:\ZeroToJobHub\docs\FRONTEND_NOTE_BENCHMARK_2026-12-30.md（《5 前端》7 目录 · 39 篇 · 320 图）
   - 【T6 对标】E:\ZeroToJobHub\docs\PYTHON_NOTE_BENCHMARK_2026-12-30.md（《6 Python》2 目录 · 16 篇 · 75 图，38 处纠偏）
   - 【T7 对标】E:\ZeroToJobHub\docs\GO_NOTE_BENCHMARK_2026-12-30.md（《7 Go》1 目录 · 13 篇 · 15 图，36 处纠偏）
   - 【T8 对标】E:\ZeroToJobHub\docs\DATABASE_NOTE_BENCHMARK_2026-12-30.md（《9 Database》2 目录 · 7 篇 · 70 图，42 处纠偏）
   - 【T9 对标】E:\ZeroToJobHub\docs\VCS_GIT_SVN_NOTE_BENCHMARK_2026-12-30.md（《10 版本控制》3 目录 · 13 篇 · 158 图，32 处纠偏）
   - 【T10 对标】E:\ZeroToJobHub\docs\AGENT_LLM_NOTE_BENCHMARK_2026-12-30.md（《Agent》1 目录 · 12 篇 · 158 图，40 处纠偏）
   - 【T11 对标】E:\ZeroToJobHub\docs\SOFTWARE_TESTING_NOTE_BENCHMARK_2026-12-30.md（《软件测试》1 篇 · 32 图位，20 处纠偏）

【⚠️ PM 最高级别禁令：严禁脚本模板灌水，彻底清除旧灌水块！】
- 经 PM 抽检发现，此前全站 368 门课顶部被批量脚本注入了 `<!-- ZTJH_TEXTBOOK_UPGRADE_2026_12_30:START -->` 泛化套话块（如“先说明‘示例能运行’解决什么问题”“用途/存什么：输入/定义；任务开始时建立”“把它想成‘先画地图，再走小路’”“同上，必须在同一口径下比较”等）——此类跨课雷同的空壳模板在 PM 终审中一律判 0 分直接打回！
- 本轮必须逐门彻底清除旧模板套话块，按每门课真实学科/语言特性重写专属开篇脉络、真实易混概念对比表、真实业务结构框图与真实报错排查；PM 终审将运行全仓黑名单套话扫描与跨课重复率检查，命中任意 1 条即打回返工！

【执行模式：按 T1–T16 顺序全程自治轮询，绝不中途中断问我！】
请重置/维护检查点文件 E:\ZeroToJobHub\docs\deepseek_loop_state.json（每条记录标明所属任务编号 T1–T16），按以下 16 个具名任务顺序连续推进全部 368 门原生 builder 课程（以 data/courses.manifest.json 中 source_dir == null 且存在 course.json 为准；practical-english-course 以及全部 17 门镜像课含 c/cpp/mysql/postgresql/redis/apple-dev/android-framework/nodejs/ai-agent-course 等严禁修改！）：

- 【任务 T1｜Java SE 标杆（1 门）】：`java-core-se-course`（纠偏废弃 CLASSPATH/tools.jar/SimpleDateFormat/永久代，补运算符/数组/四种引用/网络/JUnit 5/拆细并发与反射注解代理，配 ≥10 张专属框图）
- 【任务 T2｜C++/Qt 6/LVGL 标杆（2 门）】：`qt-cpp-gui-course`、`esp32-idf-lvgl-iot-firmware-course`（多工具链、Qt 6 优先 std 容器、QMainWindow/对象树/事件循环/Model-View/QIODevice/QThread/Socket/tr()/GStreamer/Qt Graphs、LVGL 双缓冲与 PSRAM 图，禁写反单/双目运算符）
- 【任务 T3｜Kotlin 标杆（1 门）】：`kotlin-zero-to-job`（Kotlin 2.0+ K2 + JDK 21，补 IDEA 建项与 Show Kotlin Bytecode→Decompile、独立《委托 by》、enum class、`::class` vs `::class.java`、Flow/StateFlow 替代 LiveData 与背压框图，禁滥用 GlobalScope）
- 【任务 T4｜移动端 5 门标杆（5 门）】：`android-app-zero-to-pro`、`harmonyos-arkts-course`、`flutter-dart-course`、`jni-ndk-course`、`mobile-arch-mvi-modular-cicd`（淘汰 AsyncTask/Volley/RxJava2/MultiDex/DataBinding/EventBus/传统 HAL/Android.mk/JCenter/FA 模型，统一协程+Flow+Compose+ViewBinding+ViewPager2+KSP+AIDL HAL+Android.bp+16KB 页对齐；HarmonyOS 用 developer.huawei.com；禁 VMware/破解/外挂；杜绝 watch_parent/LrhCache/Retrofifit/Lottie csv/Ubuntu yum/KTS 笔误）
- 【任务 T5｜前端与微信小程序 5 门标杆（5 门）】：`html-css-js-foundation`、`css-modern-layout-course`、`mobile-h5-course`、`wechat-miniprogram-cloud`、`typescript-vue3-course`（HTML 补 inline-block 3 模式；CSS 纠偏 bottom/float 仅文字环绕/SVG 替代雪碧图/容器查询/clamp()/100dvh；小程序纠偏 wx.login() 非 wx.pluginLogin、{{ }}、2MB/20MB 分包与 lazyCodeLoading、chooseAvatar 持久化、wx.getLocation 隐私合规与云开发）
- 【任务 T6｜Python 生态 4 门标杆（4 门）】：`python-zero-to-job`（保活 3 张 WebP 与 py_env_gen.html）、`web-scraping-compliance-course`、`python-fastapi-django-prod`（保活 fastapi_schema_lab.html）、`python-pandas-polars-duckdb-analytics-course`（保活 py_analytics_lab.html）（禁收 PyCharm 破解与真实个人 QQ/邮箱；全量落实 38 处纠偏：dict 3.7+ 有序、f-string 精度、for 无块级作用域、my_list[1][1]、sorted 支持 key 与 reverse=False、文本 read 按字符、__lt__ 勿写反、双下划线名称改写、abc.ABC/Protocol、GIL 下多线程为 I/O 并发非 CPU 并行、Socket 断连防死循环、正则 [a-zA-Z]、requests 必设 timeout 且禁生产 verify=False、PySpark SparkSession+DataFrame 且 Action 后勿 .collect()+numSlices、pyecharts "label" 与合法 JSON、Pandas drop_duplicates/to_datetime、Matplotlib hist vs plot 与 unicode_minus、Selenium 4 Selenium Manager/--headless=new/quit()/WebDriverWait 并对比 Playwright、FastAPI 官网 fastapi.tiangolo.com + fastapi[standard] + 全局异常显式 status_code=500）
- 【任务 T7｜Go 语言与 Redis 标杆（1 门）】：`go-backend-course`（保活 01-goroutine-channel-pipes.webp 与 go_conc_lab.html！禁改只读镜像 redis-zero-to-job！禁收 GoLand 破解！全量落实 36 处纠偏：Go 1.22–1.25+ Go Modules 禁 GO111MODULE=off 与 GOPATH/src、go.dev + goproxy.cn、rune vs byte UTF-8 坑、init() 跨包初始化链框图、make vs new 对比、切片 append 容量内原地覆写真相+三索引切片、clear(m) 与并发 map 崩溃、type 新类型 vs 别名、双引号 string 与单引号 rune、nil interface 双字结构与 switch v := s.(type)、os.ReadFile 取代 ioutil、O_WRONLY|O_CREATE|O_APPEND+Flush 查错、GMP M:N 多核并行非单线程、defer wg.Done() 防死锁、select 超时勿滥用 default、反射合法 Tag json:"name" 与传指针修改、go-redis/v9 正确签名 TxPipelined 双返/Watch 单返/context.WithTimeout/Lua 原子性/SCAN 替代 KEYS */Docker Redis 7，配 ≥10 张专属框图）
- 【任务 T8｜关系型数据库与 SQL 标杆（3 门）】：`sql-zero-to-pro`（保活 2 张 WebP 与 sql_join_viz.html）、`oracle-database-course`（保活 3 张 WebP 与 oracle_mysql_pg_diff.html）、`sqlite-local-first-course`（保活 1 张 WebP 与 sqlite_pragma_lab.html）（禁改只读镜像 mysql-zero-to-job / postgresql-course / redis-zero-to-job！禁收 Softonic 与 DataGrip 破解！全量落实 42 处纠偏：安全登录禁命令行明文密码、`SELECT DATABASE()` 与 `-- ` 后置空格注释、DECIMAL 压缩存储与金额禁浮点、DATETIME 5 字节、TINYBLOB 二进制、INT(11) 废弃、补 JSON、DQL=Data Query Language、COMMIT/ROLLBACK 属 TCL、MySQL 8.0 废除 GRANT...IDENTIFIED BY 与 caching_sha2_password、完整 DQL 执行顺序、双引号别名才是 ANSI/Oracle/PG 标准、ON DELETE CASCADE、MySQL 无 FULL OUTER JOIN 且全外含交集、UNION 去重 vs UNION ALL 高效、NOT IN+NULL 陷阱、TRIM('a' FROM ...)、FORMAT(x,2)、COUNT(*)/COUNT(1) 含 NULL、HAVING 在 ORDER BY 前、NOW()/DATEDIFF/DATE_FORMAT(date,fmt)/%H 24小时制、`SELECT @@transaction_isolation` 替代已删 `@@tx_isolation`、InnoDB `.ibd` + MVCC/Next-Key Lock + R-Tree 5.7+ 支持、6 大索引失效实战、纠偏 CRUD（R=查 Retrieve，D=删 Delete），sql-zero-to-pro 配 ≥10 张专属框图）
- 【任务 T9｜版本控制 Git / SVN / GitLab 标杆（3 门）】：`git-zero-to-pro`（保活 2 张 WebP 与 git_rescue_sim.html）、`svn-zero-to-pro`（保活 svn_workflow_lab.html）、`gitlab-bitbucket-gitea-selfhost`（保活 git_platform_lab.html）（严禁出现任何真实个人 Token/密码/手机号/邮箱！全量落实 32 处纠偏：Git 4 状态流转图、现代 git switch/restore + main + apt install git、git diff --no-index 辨析、安全删分支 -d vs -D、合并冲突提交禁带文件名、GitHub 废弃密码改 Fine-grained PAT 最小权限、SSH ed25519 + ~/.ssh/config 多账号免密、--no-ff vs --squash vs rebase、Gitee 与 IDEA 正确颜色红/绿/蓝与项目级 .gitignore、GitFlow develop 命名与现代适用边界；SVN 补 VisualSVN + TortoiseSVN 9 种状态图标、FSFS 取代 BDB、纠偏 sc create binPath= / sc delete / REM 批处理、严守 anon-access = none + HTTPS 红线、svn resolve 解冲突与 Reverse Merge 回滚；GitLab 淘汰 EOL CentOS 7 改 Ubuntu 24.04/Rocky 9 + Docker Compose、严禁关闭防火墙、对比轻量 Gitea/Forgejo）
- 【任务 T10｜AI Agent 与本地大模型 6 门标杆（6 门）】：`ai-agent-usage-guide`（多章结构务必按 course.json["chapters"] 逐章升级！）、`ai-coding-ide-cursor-claudecode-course`（保活 3 张 WebP！）、`vibe-coding-course`、`local-llm-vllm-sglang-course`、`ai-app-architecture-llmops-gateway-course`（保活 3 张 WebP！）、`mcp-a2a-agent-evals-course`（严禁修改只读镜像 ai-agent-course！严禁出现任何真实 API Key/PAT/飞书 Secret/密码！全量落实 40 处纠偏：OpenClaw 飞书默认 pairing+per-channel-peer 隔离+最小权限+plugins.allow+gateway restart；Hermes .wslconfig 新版 [wsl2]+SOUL.md+Auxiliary 8 路由+三层记忆+SKILL.md 正文注释用 <!-- --> 非 #+Fine-grained PAT+127.0.0.1 仪表板+Docker 沙箱无害验证禁 rm -rf /；Claude Code 纠偏 HTTPS_PROXY 非 https_pnoxy、CLAUDE.md 非 CALUDE.md、~/.claude/settings.json、hasCompletedOnboarding: true、合法纯 JSON、"Write" 区分大小写、YAML 半角冒号+空格、/config & /rename、/resume 续聊、密钥禁入团队 settings.json；补齐 Codex CLI/Gemini CLI/Antigravity CLI 七工具横评；Vibe Coding 落地 SDD=PRD+SPEC+4 大上线安全防线；Ollama WSL2 systemd 显式 PATH+PEP 668 venv/uv+1.5b 仅需 2–4GB 显存纠偏+671B MoE 激活 37B+千帆 qianfan URL+1M tokens≈150–170 万字；纠偏 Streamlit/Ollama 语法与多轮记忆、SSE 双通道 reasoning_content+空 choices 防崩、滑动窗口防爆 Token、降序注释；彻底淘汰 LangChain 废弃 ConversationChain/ConversationBufferMemory，升级 LCEL+ChatOpenAI/ChatTongyi+LangGraph MemorySaver+Ollama 传 api_key="ollama"+DASHSCOPE_API_KEY 去空格+end=""）
- 【任务 T11｜软件测试与质量工程 4 门标杆（4 门）】：`software-testing-automation-course`（保活 5 张 WebP！）、`api-load-testing-k6-jmeter-pytest`（保活 2 张 WebP！）、`frontend-testing-playwright-vitest`（保活 2 张 WebP！）、`mobile-app-qa-appium-maestro-perf`（保活 2 张 WebP！）（全量落实 20 处纠偏：补齐站内 0 覆盖的场景法/错误推断法/冒烟测试/禅道&Jira/瀑布与 V·W·敏捷模型/静态与动态测试/Alpha&Beta/严重程度 Severity vs 优先级 Priority 四象限矩阵；纠偏集成测试不限于接口、灰盒测试 UI 完全可见、淘汰 IE/Win7 换现代兼容矩阵、STLC“缺陷管理”非“权限管理”、有效合并/无效不合并防缺陷屏蔽、开闭区间离点口诀、判定表《欠费或关机》第 4 列必为允许主被叫、《文件修改规则》仅第 2 列错只输 M、补全 11 状态缺陷生命周期、修正“登录”非“登陆”及发文 12 条统计一致、补齐登录防刷/抓包绕过与发文 XSS/图片白名单用例，配 ≥10 张专属框图）
- 【任务 T12｜其余 5 门核心语言主干（5 门）】：`javascript-core-course`（保活 3 张 WebP 与 browser_loop_lab.html，补 7 种原始类型含 symbol/bigint、禁 var、addEventListener）、`typescript-language-course`、`rust-systems-course`、`csharp-dotnet-course`、`php-laravel-modern-backend`
- 【任务 T13｜后端与工程 dev 全量（78 门）】：按 manifest order 遍历剩余 `group == "dev"` 原生课（含 React 19、JavaWeb/Spring/MongoDB/NoSQL/CDC/MQ/ES/K8s/SRE/Code Review/GitHub 工具/LLM 安全与逆向合规）
- 【任务 T14｜AI 与客户端 ai+client 全量（57 门）】：按 order 遍历剩余 `group in ("ai", "client")` 原生课（27 ai + 30 client）
- 【任务 T15｜硬件与嵌入式 hw 全量（45 门）】：按 order 遍历剩余 `group == "hw"` 原生课（严守强电/机械生命安全红线）
- 【任务 T16｜通识/商管/金融/生活全量（148 门）】：按 order 遍历剩余 `group in ("start", "biz", "finance", "life")` 原生课（跳过 `practical-english-course`）

【单课闭环与收尾交付】
1. 每门课执行：读课与 course.json → 备份 HTML 内全部 ztjh-inline-illus 图解与 widgets → 清除旧 ZTJH_TEXTBOOK_UPGRADE_2026_12_30 套话块 → 按黄金标准真实重写/升级 Markdown → 运行 scripts/hobby_book_builder.py 重建 HTML → 按 <article\b[^>]*\bid="lesson-N"[^>]*> 精准回注原有内联 WebP 图解并挂回 illus.css/illus.js → 跑 100 分单课自检（图解守恒、ext_scripts=0、框图与对比表达标、0 处黑名单套话残余、HTML/Markdown 洁净）→ 失分或报错当场自修（单课最多 3 轮，仍失败记入 blocked[] 继续下一门）→ 更新 deepseek_loop_state.json → 立刻下一门，绝不中断问我！
2. 绝对禁令：严禁触碰 C:\Users\11154\.gemini\antigravity\scratch 与 17 门镜像课；严禁 git commit / git push / git reset --hard；严禁打开浏览器；严禁新建/保留 test_*.py / *.test.ts / *.spec.*；严禁外部 CDN <script>；严禁收录任何软件破解链接/高危下载站与个人真实账号密码/Token/手机号/邮箱。
3. 全部 T1–T16 队列清空后统一收尾：
   - 若有课程 lesson 数/标题/摘要变更，同步更新 data/courses.manifest.json 对应字段；
   - 运行 python -B E:\ZeroToJobHub\scripts\build_catalog.py；
   - 同步更新 index.html 中 data/catalog.js?v=<新哈希前8位> 与 statTotalLessons；
   - 运行全仓黑名单套话扫描（确认 0 命中）+ python -B E:\ZeroToJobHub\scripts\verify_hub.py（报错即修直到 PASS 或如实列出剩余项）；
   - 生成总汇报 E:\ZeroToJobHub\docs\DEEPSEEK_TEXTBOOK_FINAL_REPORT_2026-12-30.md（按 T1–T16 清晰标题分段列出每门课前后课数/框图数/图解守恒/自检分、0 套话扫描原样输出、blocked 清单、17 门镜像只读未改声明、命令校验原样输出、建议 PM 重点抽查清单），然后才一次性通知我「T1–T16 全部完成，请 PM 终审」。
```
