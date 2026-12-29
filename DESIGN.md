# ZeroToJobHub 架构设计文档

> **项目定位**：将 `C:\Users\11154\.gemini\antigravity\scratch` 中 17 门 IT 教程（只读镜像）与 **357 门原生课程**及 **4 套可运行实战工程**，统一聚合为一个**支持 32 个一级扁平分类、443 张离线 WebP 图解、Apple Editorial v7.1 双主题（374/374 统一 `unified-theme.css?v=2` 实时联动）、374/374 老师傅压箱底与由来时间线卡片、100% 离线可用**的个人学习中心。  
> **最后同步日期**：2026-12-29（v1.0.3：**374 门 · 11,716 节正课 · courses/ 99.66 MB · 工作区 162.13 MB** + **32 个一级扁平分类** + **58 条全闭环路线图（374/374 全覆盖）** + **670 张豆包占位图总清单（6 张完成，664 张待续）** + **纯静态零服务架构**）  
> **目标目录**：`E:\ZeroToJobHub`（下方第一至三节保留最初 **17 门 `scratch` 基线** 盘点档案以便溯源）  

---

## 一、现状盘点结论

通过对 `C:\Users\11154\.gemini\antigravity\scratch` 的全量扫描，当前共有：

- **17 门主教程**，总文件数 **424 个**，总体积 **20.12 MB**。
- **29 个 HTML 文件**，其中：
  - **17 个主教程 HTML**（合计 **8.86 MB**，全部超过 260 KB）
  - **7 个辅助互动演示 / 速查卡 HTML**（`agent_loop_demo.html`、`cheatsheet.html`、`android_layers.html`、`swiftui_first_look.html`、`mcu_gpio_demo.html`、`computer_kitchen.html`、`linux_layers.html`）
  - **2 个历史版本归档 HTML**（Cocos Creator 3.8 目录下的 `历史版本（全30课）/`）
  - **3 个配套项目示例 HTML**（C 的 `http_server/www/index.html`、Nginx 的 `graduation-project/web/index.html` 与 `404.html`）
- **总课量**：**1,243 课** + **40+ 个实战附录**（具体见第三节全量表）。
- **本机环境**：已安装 **Python 3.13.0** 与 **Node.js v24.15.0**，无需额外安装运行环境。

### 关键技术发现（直接决定架构选型）

| 维度 | 扫描发现 | 架构影响 |
| :--- | :--- | :--- |
| **离线独立性** | 全部 **17 个主教程 HTML 均零外部 CSS/JS/CDN 依赖**（外部 URL 仅正文里的参考资料外链）；`agent_loop_demo.html` 与 `cheatsheet.html` 也 100% 离线 | 可直接离线使用，无需打包工具 |
| **5 个互动部件的 CDN 依赖** | `android_layers.html`、`swiftui_first_look.html`、`mcu_gpio_demo.html`、`computer_kitchen.html`、`linux_layers.html` 引用了 `https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js`，且其中 3 个缺少 `<title>` | 同步后需对**副本**做本地 Tailwind 离线化托管并补全 `<title>` |
| **内置功能成熟度** | 17 门主教程**全部自带**：响应式 `viewport`、深浅色主题、课内搜索、学习进度打卡、进度导出/导入、字号调节、`@media print` 打印样式 | 绝不能拆解重绘覆盖掉原有功能 |
| **iframe 兼容性** | 无任何课程包含 JS `top.location` / `frameElement` 防嵌套逻辑（Nginx 中命中的 `X-Frame-Options` 仅是教学配置示例文本） | 可安全嵌入 `<iframe>` 阅读壳 |
| **`localStorage` 键名** | 17 门课程使用 **17 组完全互不冲突的独立键名前缀**（仅 Cocos 示例代码文本中出现 `bestScore`） | 在同源 `localhost` 下，门户可直接聚合 17 门课真实进度并做一键全库备份 |
| **主题切换机制不统一** | 15 门使用 `data-theme="dark/light"`；`postgresql_course` 使用 `class="dark"`；`android-framework-course` 使用 `body.theme-dark/light` | 需通过配置清单 `themeAdapter` 适配，不能硬编码单一属性 |
| **Hash 路由差异** | 仅 `nodejs-fullstack-handbook` 与 `redis-zero-to-job` 使用 `location.hash` 路由 | 用 `iframe` 独立承载可避免与门户自身 URL 冲突 |
| **跨文件相对链接** | `agent_loop_demo.html` → `./AI_Agent_零基础到就业全套教程.html`；`c-zero-to-job/index.html` ↔ `cheatsheet.html` 及 `examples/`、`projects/`、`docs/` | 必须保留每门课程内部目录与文件名不变 |
| **原目录可能仍在更新** | 扫描期间检测到 `docker-devops-course` 的 HTML 在 `17:17:47` 有新写入 | 必须采用**清单驱动 + 只读增量同步脚本**，支持反复同步与扩容 |

---

## 二、方案对比与推荐

| 方案 | 做法 | 优点 | 缺点 | 结论 |
| :--- | :--- | :--- | :--- | :--- |
| **方案 A：轻量零构建门户 + 原生 `iframe` 隔离阅读壳 + 自动同步脚本** | 外层新建轻量静态门户（纯 HTML/CSS/JS），每门课以只读镜像方式保留在 `courses/<slug>/` 中，支持壳内阅读与新标签页双模式，配合 Python 生成目录与索引 | 零侵入保留 100% 原有交互与 SVG；无 CSS/JS/Hash 冲突；零 npm 构建负担；支持后续一键新增课程；可聚合跨课程进度与搜索 | 不同课程的视觉风格和配色略有差异（但可通过统一外框与主题同步弱化） | **✅ 强烈推荐** |
| **方案 B：用 VitePress / Docusaurus 重建 Markdown** | 把各目录的 `.md` 原稿导入文档框架重新渲染 | 视觉风格高度统一，框架自带搜索 | **损失极大**：会丢失 17 个 HTML 中精修的打卡、折叠答案、自测、SVG、字号调节、Cocos 互动小游戏等全部功能 | ❌ 不推荐 |
| **方案 C：硬合并为单个超大 HTML** | 把 17 个 HTML 拼成一个 ~9 MB 的单文件 | 只需分发 1 个文件 | CSS 选择器与 JS 全局变量全面冲突、Hash 路由互相打架、打开卡顿、无法增量维护 | ❌ 不推荐 |

---

## 三、课程全量清单与 6 大方向归类

按零基础学习顺序划分为 **6 大方向（Track）**，合计 **17 门课程 · 1,243 课 · 40+ 个附录**：

### 1. 底层语言与系统基础（4 门 · 389 课）

| 规范化 Slug | 原目录名 | 课程名称与规模 | 主入口文件（KB） | 附加互动页 / 配套实战资源 |
| :--- | :--- | :--- | :--- | :--- |
| `linux-ubuntu-course` | `linux-ubuntu-course` | Linux 与 Ubuntu 零基础到求职（68 课 v3.0） | `Linux_Ubuntu_零基础到求职完整教程.html` (366.5) | `widgets/computer_kitchen.html`、`widgets/linux_layers.html`（需离线化 Tailwind） |
| `c-zero-to-job` | `c-zero-to-job` | C 语言零基础到就业（113 课 + 附录 A～I） | `index.html` (407.9) | `cheatsheet.html`（一页打印速查卡）、`examples/`、`projects/`（HTTP 服务器 + 环境监测终端）、`docs/` |
| `cpp-zero-to-job` | `cpp-zero-to-job` | 零基础 C++ 从入门到精通及求职（108 课 + 8 附录） | `cpp_full_course.html` (719.4) | `exercises/`（17 个 `.cpp` 等练习文件） |
| `embedded-course` | `embedded-course` | 嵌入式全套课程（100 课 + 5 附录） | `embedded_course.html` (664.6) | `mcu_gpio_demo.html`（需离线化 Tailwind） |

### 2. 后端开发框架（3 门 · 223 课）

| 规范化 Slug | 原目录名 | 课程名称与规模 | 主入口文件（KB） | 附加互动页 / 配套实战资源 |
| :--- | :--- | :--- | :--- | :--- |
| `java-mybatis-handbook` | `java-mybatis-handbook` | Java 后端与 MyBatis 零基础到求职（100 课） | `Java_MyBatis_零基础到求职全套教程.html` (436.0) | 单文件全量完备（无子目录） |
| `springboot-zero-to-job` | `springboot-zero-to-job` | Spring Boot 从零项目经验到求职（49 课 v1.1） | `SpringBoot从零到求职完整教程.html` (449.6) | `springboot-demo-app/`（建议同步时排除 `.class` 等编译产物，保留源码与 `pom.xml`） |
| `nodejs-fullstack-handbook` | `nodejs-fullstack-handbook` | Node.js 零基础到全栈就业（74 课） | `nodejs_fullstack_complete_handbook.html` (264.0) | 单文件全量完备（Hash 路由） |

### 3. 数据库与中间件（3 门 · 180 课）

| 规范化 Slug | 原目录名 | 课程名称与规模 | 主入口文件（KB） | 附加互动页 / 配套实战资源 |
| :--- | :--- | :--- | :--- | :--- |
| `mysql-zero-to-job` | `mysql-zero-to-job` | MySQL 零基础到精通（8 阶段 · 42 课，8.4/9.7 LTS） | `MySQL零基础到精通完整教程.html` (306.4) | 单文件主教程（含构建源 `parts/`） |
| `postgresql-course` | `postgresql_course` | PostgreSQL 零基础到精通（70 课） | `postgresql_complete_course.html` (555.6) | `practice/`（13 个 SQL / 配置练习文件） |
| `redis-zero-to-job` | `redis-zero-to-job` | Redis 与后端开发零基础到精通（68 课 + 7 附录） | `Redis与后端开发零基础到精通完整教程（全68课）.html` (863.4) | 单文件全量完备（Hash 路由） |

### 4. 运维与云原生（2 门 · 133 课）

| 规范化 Slug | 原目录名 | 课程名称与规模 | 主入口文件（KB） | 附加互动页 / 配套实战资源 |
| :--- | :--- | :--- | :--- | :--- |
| `nginx-zero-to-job` | `nginx-zero-to-job` | Nginx + Linux 运维从零到求职（48 课精修版） | `Nginx_从零到求职完整教程.html` (293.3) | `graduation-project/`（含 `web/index.html`、`404.html` 及配置） |
| `docker-devops-course` | `docker-devops-course` | 云原生运维与 Docker 全能实战（85 课） | `零基础到云原生运维与Docker全能实战教程.html` (709.1)* | `labs/`（23 个实验文件） |

> *注：`docker-devops-course` 在 2026-12-26 17:17:47 检测到更新，体积以同步脚本运行时的最新状态为准。

### 5. 移动端与客户端（2 门 · 200 课）

| 规范化 Slug | 原目录名 | 课程名称与规模 | 主入口文件（KB） | 附加互动页 / 配套实战资源 |
| :--- | :--- | :--- | :--- | :--- |
| `android-framework-course` | `android-framework-course` | Framework 完整教程（20 基础 + 78 主修 + 13 附录） | `android_framework_course.html` | `android_layers.html`、`binder_vsync_lab.html` |
| `apple-dev-course` | `apple-dev-course` | Apple / iOS 开发完整教程（102 课：66 主修 + 26 自定义 View + 10 深水区精通） | `apple_dev_course.html` (440.5) | `swiftui_first_look.html`、`ios_frame_bounds_lab.html`、`ios_concurrency_perf_lab.html` |

### 6. 游戏开发与 AI 前沿（3 门 · 162 课）

| 规范化 Slug | 原目录名 | 课程名称与规模 | 主入口文件（KB） | 附加互动页 / 配套实战资源 |
| :--- | :--- | :--- | :--- | :--- |
| `cocos-creator-38` | `CocosCreator3.8完整教程（2D+3D全38课）` | Cocos Creator 3.8（2D+3D 全 38 课） | `CocosCreator3.8零基础到精通完整教程（2D+3D全38课）.html` (1009.1) | `CocosCreator3.8配套代码包（2D+3D全38课）/`（48 个 TS/Shader/工程文件）；默认跳过 `历史版本（全30课）/` |
| `unity-3d-course` | `unity-3d-course` | Unity 3D 零基础到求职实战（52 课） | `Unity3D_零基础到求职完整教程.html` (316.5) | 单文件主教程（跳过 `__pycache__/`） |
| `ai-agent-course` | `ai-agent-course` | AI Agent 开发：零基础到就业精通（72 课） | `AI_Agent_零基础到就业全套教程.html` (723.7) | `agent_loop_demo.html`（完全离线）、`labs/`（14 个实验文件） |

---

## 四、推荐学习路线图（门户首页内置可视化模块）

门户提供「学习路线图」视图，帮零基础学习者快速决定从哪门课开始、接下来学什么：

1. **Java 企业级后端求职路线**：`Linux` → `MySQL` → `Java & MyBatis` → `Spring Boot` → `Redis` → `Nginx` → `Docker`
2. **Node.js 全栈 / AI 应用开发路线**：`Linux` → `PostgreSQL` → `Node.js` → `Redis` → `Nginx` → `Docker` → `AI Agent`
3. **嵌入式 / 系统底层工程师路线**：`Linux` → `C 语言` → `C++` → `嵌入式全套`
4. **移动端与系统深度路线**：`Android 基础 + Framework` 或 `Apple / iOS 开发`
5. **游戏开发路线**：`Cocos Creator 3.8`（轻量 2D/3D 与小游戏）或 `Unity 3D`（建议辅以 `C++` 视野）

---

## 五、当前实际目录结构（374 门 · 32 一级分类 · 4 套可运行工程版）

```text
E:\ZeroToJobHub\
├── README.md                  # 项目总览、实测规模、快速入口与常见问题
├── AGENTS.md                  # 常驻导师身份（教授级 × 20 年老师傅）与防误删/安全红线
├── DESIGN.md                  # 本架构设计文档
├── PLAN.md                    # Phase 0–117 里程碑与最新实测快照
├── site.webmanifest           # 离线安全 PWA 站点清单（Logo 192/512）
├── .gitignore                 # 忽略 __pycache__、*.pyc、target/、.env、*.db、.venv/、node_modules/、cover-generations/ 等
├── index.html                 # 唯一纯静态总门户（双击即开，今日/书架/路线三视图 / 一级扁平侧栏 / 多维标签快筛 / 手机 H5 / 43 路线 / 双 Tab 抽屉阅读壳）
├── prompts/                   # 可复用优化版提示词库
├── assets/
│   ├── styles.v4.css          # 当前唯一主样式（视觉系统 v6.0：澄明晴空/静谧深海 / 零 SVG 噪点 / content-visibility / 移动端 H5）
│   ├── styles.css             # 旧版样式原样保留（用于一键回滚，index.html 未引用）
│   ├── app.js                 # 交互、预计算 O(1) 搜索缓存、29 类速览弹窗、回到顶部、双 Tab 抽屉、备份
│   ├── course-runtime/        # 共享课程运行时（SSOT，~55 KB）：course.css/js、unified-theme.css（全站 8 套主题与 v6.0 同步）、illus.css/js、code_highlight.js、lesson_order_badges.js
│   ├── covers/                # 195 张专属封面 + 195 张 640×360 WebP 缩略图 + 日夜背景
│   ├── illustrations/         # 离线高清 WebP 图解库（179 门课 / 444 张，点击放大、深浅色自适应）
│   └── vendor/
│       └── tw-offline.css     # 离线 Tailwind 轻量替代样式（供 5 个 IT 互动部件副本使用）
├── data/
│   ├── courses.manifest.json  # 374 门单一权威源（17 镜像 + 357 原生、32 一级分类、58 路线、tags[]、前置与老师傅数据）
│   ├── catalog.js             # 自动生成元数据（兼容 file:// 与 http://）
│   ├── catalog.json           # 同份 JSON 供排查与自动化校验使用
│   └── search-index.js        # 自动生成标题 + 正文高频术语索引（按需懒加载）
├── projects/
│   ├── taskhub-fullstack/     # 全栈毕业项目（FastAPI + SQLite + scrypt + HMAC + Docker）
│   ├── backend-auth-outbox-starter/ # 零依赖服务端模式参考工程（11/11 断言通过）
│   ├── ai-rag-eval-starter/   # 零依赖 AI RAG（SQLite FTS5 BM25）+ 注入防线 + Eval（12/12 通过）
│   ├── binary-app-auditor/    # 零依赖多格式 PE/ELF/Mach-O/APK 静态安全体检与合规报告工程
│   └── reverse-engineering-lab/ # 逆向教学样本目录（samples/Vault.class，1.2 KB）
├── scripts/
│   ├── sync_courses.py        # 只读增量同步脚本（仅处理 source_dir 非空的 17 门 IT 镜像副本 + 幂等注入高亮/序号）
│   ├── inject_illustrations.py # 幂等离线图解画廊注入脚本（支持中文图注、点击放大、深浅色自适应）
│   ├── inject_placeholders.py  # 幂等待豆包生成占位图注入脚本（读取 docs/doubao-placeholders.json，真图落地后自动消失）
│   ├── build_catalog.py       # 扫描全部 374 门课生成 catalog.js/json、course-details.js 与 search-index.js
│   ├── hobby_book_builder.py  # 357 门原生课程离线 HTML 构建器（默认共享运行时 + 单章不冗余导出 .md，支持 --standalone / --export-md）
│   ├── externalize_runtime.py # 幂等公共运行时外置迁移脚本（已瘦身 9.15 MB）
│   └── verify_hub.py          # 全量体检（全站 HTML、5 份 JS 语法、静态计数、外链、高亮/序号/共享运行时路径、零笔记框、坏链、路线倒置、DAG）
└── courses/                   # 17 门 IT 只读镜像 + 357 门原生课程（合计 374 个独立目录，99.66 MB）
```

> **关键设计变更说明（相比早期初稿）**：
> 1. **去掉独立 `reader.html` / `reader.js`**：为契合“所有内容显示在同一个静态网页里”的使用偏好，已将全屏 `iframe` 阅读壳直接内嵌进 `index.html`（通过 URL Hash `#read=<slug>` 记忆位置）。
> 2. **进度统计口径**：部分课程（如 9 门兴趣课与少数 IT 课）的 HTML 将“附录”也纳入可勾选列表，而 `catalog.lessons` 仅统计“正课节数”；门户统一采用 `min(已完成条目数, 正课节数)` 防止百分比超过 100%。
> 3. **同步策略**：`sync_courses.py` 默认同步主 HTML、互动演示、配套代码与 `.md`（自动跳过 `__pycache__/`、`target/`、`*.pyc`、`*.class`、`*.dumpstream` 及 Cocos `历史版本（全30课）/`），并提供 `--dry-run` 预览和 `--include-archive` 开关；绝不删除 `courses/` 中原生创建的 **347 门原生课程**及 `projects/` 下 **4 套实战工程 + 1 个逆向样本目录**。

---

## 六、关键交互与技术细节

### 1. 纯静态运行策略（双击即开，零服务依赖）

- **默认用法：直接双击 `E:\ZeroToJobHub\index.html`**
  - 通过 `<script src="data/catalog.js">` 加载目录，聚焦搜索框或切入分栏视图时按需懒加载 `data/search-index.js`（避开 `fetch()` 在 `file://` 下的 CORS 限制）。
  - **浏览器 `file://` 同源边界**：每门课自身可独立正常打卡、切换深浅色及导出/导入单课进度；若未来部署到同源 HTTP 静态托管（如 GitHub Pages），门户将自动解锁跨课总进度聚合、状态筛选、一键全库备份/恢复及跨 `iframe` 快捷键/主题联动。

### 2. 统一阅读体验（内置于 `index.html` 全屏浮层）

顶部保留一条轻量控制栏（48px 高，不影响课程自身内部侧边栏）：
- **← 书架**（关闭阅读浮层并刷新进度卡片；支持 **`Esc` 与浏览器后退**返回书架）
- **当前课程下拉快切**（按 32 个一级扁平分类分组，随时切换全部 **374 门课**）
- **本课资料 ▾**（查看前置基础与 `先学 / 顺手看` 跳转、适配基线、官网直链、内置互动工具及 **老师傅 v2 真传手册与随身工具箱**）
- **联动深浅开关**（**默认开启**，可手动切换关闭；在同源 HTTP 环境下按 `themeAdapter` 与门户同步深浅色）
- **专注模式**（一键收起顶栏，快捷键 `F`）
- **↗ 新标签**（适合打印速查卡或双屏对照学习）

### 3. 211 组 `localStorage` 键名与进度/主题适配说明

- 全部 **211 组 `doneKey` 零冲突**（已由 `scripts/verify_hub.py` 强制校验），完整键名列表以 [data/courses.manifest.json](./data/courses.manifest.json) 为唯一权威源（`Single Source of Truth`）：
  - **17 门 IT 镜像教程**：15 门使用 `data-theme`，`postgresql-course` 使用 `class="dark"`，`android-framework-course` 使用 `body.theme-dark/light`；进度格式涵盖数组、布尔映射字典及嵌套对象（`apple_dev_course_v1_state` 的 `.done` 字段），均已由 `assets/app.js` 精确适配。
  - **357 门原生课程**：统一使用 `data-theme` 与独立 `*_v1_{done,theme,font,last}` 前缀（仅 `rev_desktop_lab_v1_done` 沿用历史特例并已由 `course.js` 兼容），其中 `done` 均为数组。

> **迁移提示**：如需把单课打卡进度迁移到新设备或静态托管域名，在原课程顶部点「导出」保存单课 JSON，再打开目标处的同一门课点「导入」即可。

### 4. 同步规则（保留什么、跳过什么）

- **当前实际行为（`scripts/sync_courses.py`）**：
  - 仅同步 `courses.manifest.json` 中 `source_dir` 非空的 **17 门 IT 教程**，**绝不触碰** `courses/` 中原生创建的 **357 门原生课程**与 `projects/` 下 **4 套实战工程 + 1 个逆向样本目录**；
  - 保留主 HTML、互动演示、配套代码与 `.md` 文档，自动跳过 `__pycache__/`、`target/`、`*.pyc`、`*.class`、`*.dumpstream` 及 Cocos `历史版本（全30课）/`（如需归档可加 `--include-archive`；预览改动可加 `--dry-run`）；
  - 同步后自动执行补丁钩子，将 5 个 IT 互动部件副本的 `gstatic` Tailwind 引用替换为本地 `assets/vendor/tw-offline.css` 并补全缺失 `<title>`；并在副本末尾幂等注入 `ZTJH_MASTER_END` 与 `ZTJH_META_PANEL`；
  - **绝对红线**：仅对 `scratch` 执行只读复制，绝不包含 `move`、`rename` 或 `delete` 源文件的逻辑。

---

## 七、后续可扩展性

1. **新增第 18 门 IT 教程**：在 `courses.manifest.json` 追加一条配置（`sync_courses.py` 会自动探测 `scratch` 中未登记的新文件夹），依次重跑 `sync_courses.py` → `build_catalog.py` → `verify_hub.py` 即可自动出现在书架和搜索中。
2. **个人学习笔记 / 导出扩展**：已内置 `hub_bookmarks_v1` 收藏夹；后续可按需增加学习日志与错题/疑问笔记。
3. **跨设备静态托管（可选）**：可直接将整个仓库部署到 GitHub Pages 等静态托管，免费获得跨设备阅读与同源 `localStorage` 总进度聚合。
4. **前端工程样板与远程备份（可选）**：可在 `projects/` 补 React/Vue 前端样板工程，并通过 GitHub 远程仓库持久化版本快照。
