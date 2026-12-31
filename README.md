# ZeroToJobHub · 零基础到精通全能离线学习中心（359 门 · 43 个一级扁平分类）

这是一个把 `C:\Users\11154\.gemini\antigravity\scratch` 中 **17 门 IT 零基础到求职系列教程**（只读镜像），与本项目原生创建的 **343 门课程**（全面覆盖心智与认知、社交职场关系、英语学习、前端/后端/架构支付/数据库/运维云/语言算法/Git 测试/安全逆向、移动端与 Android 底层车载、游戏 3D/音视频无线、AI 应用与算法、数据分析、硬件嵌入式与 ESP32、强电电工与 PLC 新能源、产品创业/电商增长/设计剪辑、财税法务与日常维权/经济学、普拉提体态、运动健身、音乐舞蹈、居家健康与生活）及 **4 套可运行实战工程** 统一整合的 **100% 离线静态学习中心**。

> **重要承诺**：原目录 `C:\Users\11154\.gemini\antigravity\scratch` 全程**只读不改、不移动、不删除**；`courses/` 中 342 门原生课程与 17 门镜像课程均受 [AGENTS.md](./AGENTS.md) 保护。

## 当前规模（最新实测）

- **总课程**：**359 门**（IT / AI / 硬件 / 工控 **216 门** + 起步 / 商业产品创作 / 金融财税法务 / 生活艺术与运动 **143 门**）
  - `起步与通识` **23** · `编程与工程` **110** · `移动·图形·游戏` **41** · `AI 与大数据` **38** · `硬件与制造` **27** · `商业·产品·创作` **40** · `金融·财税·法务` **19** · `生活与艺术` **61**
- **总正课**：**11,619 节正课** + **329 张精准内联高清 WebP 图解** + **4 套可运行实战工程**
- **老师傅经验层、六层语义重点着色 & 课程由来/版本历史卡片**：全部 **359 门课** 已完整挂载 `course-origins.json`（`359/359`）由来、命名与版本演进卡片（含 `version_why` 与 `diff_vs_prev`）；全部 **359 门课** 统一接入 `unified-theme.css?v=17` + `reader-chrome.js?v=12`（含六层语义重点着色与 Callout 统一；与首页 `1280px` 居中容器及 `36/28/14px` 边距 1:1 对齐）
- **分类与路线**：**43 个一级扁平分类**（开发组首位直达 `Web 前端`、`软件测试` 独立单列，零 `group/track` 错位） + **71 条学习路线图（359/359 全覆盖、71/71 零基础起点、0 断链、0 重复）**
- **索引与体积**：`courses/` **`98.78 MB`**，首屏 `data/catalog.js` **`588.4 KB`**（抽屉详情懒加载 `data/course-details.js` **`565.1 KB`**），`data/search-index.js` **`1,612.8 KB`**（**17,397 个章节标题**）

## 快速入口

- **[index.html](./index.html)** — 唯一纯静态总门户（**直接双击打开，无需启动本地服务**；配备 [site.webmanifest](./site.webmanifest) 及专属离线品牌 Logo 与多尺寸 Favicon，采用 **Precision Docs** 日夜两套默认主题 `G · 极光白纸` / `H · 曜石深空`，已通过 `postMessage` 支持 `file://` 与 `http://` 全端主题、字号、阅读翻页模式 `上一节·下一节 / 一直下滑连读` 实时联动；卡片固定详细模式展示标签与先修信息）。
  - *`file://` 模式说明*：浏览器出于安全策略把不同本地文件视为不同来源，因此双击 `index.html` 直接阅读时，**每门课自身可正常打卡、切换深浅色、并用该课顶部的“导出/导入”保存单课进度**；跨课总进度聚合与跨 iframe 快捷键/主题联动仅在同源 HTTP 环境（如部署到 GitHub Pages 等静态托管）下生效。
- **[projects/taskhub-fullstack/README.md](./projects/taskhub-fullstack/README.md)** — 可运行全栈毕业项目（FastAPI + SQLite + `scrypt` + HMAC + 离线看板 + Docker）。
- **[projects/backend-auth-outbox-starter/README.md](./projects/backend-auth-outbox-starter/README.md)** — 零依赖服务端参考工程（Python + SQLite WAL + `scrypt` + HttpOnly Session + IDOR 防御 + 幂等下单 + Outbox + `/metrics`，8/8 断言通过）。
- **[projects/ai-rag-eval-starter/README.md](./projects/ai-rag-eval-starter/README.md)** — 零依赖 AI RAG + Prompt 注入防线 + Eval 评测样板（Python 标准库 + SQLite FTS5 + 引用溯源 + 拒答防幻觉 + 12 题黄金评测集，12/12 断言通过）。
- **[projects/binary-app-auditor/README.md](./projects/binary-app-auditor/README.md)** — 零依赖合规二进制与移动安装包静态安全体检工程（Python 3 标准库 + PE/ELF/Mach-O/APK 魔数与香农熵 + RWX/ASLR/DEP/PIE/RELRO 核验 + Zip-Slip/敏感文件/脱敏密钥扫描 + JSON/Markdown 报告与 CI 门禁）；另含 **`projects/reverse-engineering-lab/samples/Vault.class`** 逆向教学样本目录（`1.2 KB`）。
- **[AGENTS.md](./AGENTS.md)** — 本项目常驻导师身份与协作红线（教授级导师 × 20 年一线老师傅）。
- **[docs/COURSE_AUTHORING_STANDARD.md](./docs/COURSE_AUTHORING_STANDARD.md)** — 全站唯一常驻编写标准（9 大黄金法则、六层语义重点着色、架构模式与 `DAO/DTO/VO`、新手防迷路规范）。
- **[docs/YOUDAO_NOTE_TEMPLATE.md](./docs/YOUDAO_NOTE_TEMPLATE.md)** — 有道云笔记 1 页万能模板与《Java 基础》新旧对照样板。
- **[DESIGN.md](./DESIGN.md)** — 架构设计与 Apple Editorial v7.1 视觉规范。
- **[CHANGELOG.md](./CHANGELOG.md)** — 版本变更日志（已记录至 `v1.0.12`）。
- **[LICENSE](./LICENSE)** — 代码、脚本与门户采用 MIT 协议；课程图文内容仅限个人学习与非商业交流。
- **[docs/DOUBAO_IMAGE_PLACEHOLDERS_2026-12-28.md](./docs/DOUBAO_IMAGE_PLACEHOLDERS_2026-12-28.md)** — 全站占位图总清单（**`6 / 640` 已落盘挂载、`634` 张待续**，单一权威源 [docs/doubao-placeholders.json](./docs/doubao-placeholders.json)）。

## 核心亮点

1. **零基础 → 业务实战 → 深入进阶闭环**：从电脑第一公里、26 字母英语、命令行、服务端零基础导论，一路打通主流语言、框架、数据库、认证授权、业务模式、高并发 IO、分布式一致性、性能排障、云架构与 K8s。
2. **跨界实用全覆盖**：涵盖 AI Agent / MCP・A2A / Evals / vLLM / ComfyUI / AI 视频一致性、模具 / 五金 / CNC / AutoCAD-SolidWorks / 强电电工、Adobe PS-AI-PR-AE / 剪映 / 达芬奇-LR、个人与公司财务/合同合规、运动与乐理艺术。
3. **Precision Docs 视觉系统 + 阅读器优化**：默认固定 `G · 极光白纸` / `H · 曜石深空` 日夜双主题（全站统一 `unified-theme.css?v=5` 实时联动）；所有课程图解直接内联嵌入对应课节正文（底部不再堆砌图解速览，点击图片支持放大缩放）；支持用户自选 `上一节 · 下一节` 或 `一直下滑连读`；首页首屏 `catalog.js` 与抽屉 `course-details.js` 懒加载分离，搭配 `640×360` WebP 缩略图与 `content-visibility: auto`。
4. **全量自动化体检工具**：提供 [scripts/verify_hub.py](./scripts/verify_hub.py)（按需运行），用于校验零外链 `<script>`、零 `gstatic` 残留、进度键唯一、离线高亮与序号脚本精确单次注入、零坏链、零真实重复 ID、零注释泄漏、零原始未渲染 LaTeX 泄漏与路线图全闭环。

## 常用命令

- **一键构建 + 刷新 Hash + 全量校验**：`python -B scripts/release_check.py`（自动串联 `build_catalog.py` → 更新 `index.html` 的 `?v=` content hash → CSS 括号与 JS 语法检查 → `verify_hub.py`）
- **CI 自动门禁**：[.github/workflows/verify.yml](./.github/workflows/verify.yml)（每次 push/PR 到 `main` 自动执行 `node --check`、`release_check.py --check-only` 与 `verify_hub.py`）
- **单步重建 / 体检**：`python -B scripts/build_catalog.py` → `python -B scripts/verify_hub.py`
- **单课进度迁移**：在课程自己顶部点「导出」保存单课 JSON，在另一设备或静态托管下打开同一门课点「导入」即可。
