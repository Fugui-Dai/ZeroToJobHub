# ZeroToJobHub · 零基础到精通全能离线学习中心（404 门 · 50 个一级扁平分类）

这是一个把 `C:\Users\11154\.gemini\antigravity\scratch` 中 **17 门 IT 零基础到求职系列教程**（只读镜像），与本项目原生创建的 **387 门课程**（全面覆盖电脑硬件与办公、心智与认知、社交职场关系、英语学习、前端/后端/架构支付/数据库/运维云/语言算法/Git 测试/安全逆向、移动端与 Android 底层车载、游戏 3D/音视频无线、AI 应用与算法、数据分析、硬件嵌入式与 ESP32、机械电工、土木建筑与机电装修、前沿科普、产品创业/电商增长/设计剪辑、财税法务与日常维权/经济学、普拉提体态、运动健身、音乐舞蹈、棋牌桌游、居家健康与生活）及 **4 套可运行实战工程** 统一整合的 **100% 离线静态学习中心**。

> **重要承诺**：原目录 `C:\Users\11154\.gemini\antigravity\scratch` 全程**只读不改、不移动、不删除**；`courses/` 中 387 门原生课程与 17 门镜像课程均受 [AGENTS.md](./AGENTS.md) 保护。

## 当前规模（v1.0.3 实测）

- **总课程**：**404 门**（技术/AI/硬件/制造 **242 门** + 起步/商业产品创作/金融财税法务/生活艺术与运动 **162 门**）
  - `起步与通识` **21** · `编程与工程` **114** · `移动·图形·游戏` **40** · `AI 与数据` **34** · `硬件与前沿科技` **38** · `商业·产品·创作` **37** · `金融、财税与法务` **17** · `生活与艺术` **63**
- **总正课**：**12,574 节正课** + **443 张本地高清 WebP 图解（已安全重压至 `21.54 MB`）+ 664 张待豆包生成占位卡（共 670 张清单，已完成 6 张）** + **333 个原生离线互动实验（100+ 已支持 `localStorage` 持久化）** + **4 套可运行实战工程**
- **老师傅经验层 & 课程由来卡片**：全站既有课程已挂载 `老师傅压箱底`、`course-origins.json` 由来时间线卡片；全部 **404 门课** 统一接入 `unified-theme.css?v=2` 实时主题联动
- **分类与路线**：**50 个一级扁平分类**（含心智与认知、社交·职场·关系、英语学习、Web 前端与跨端工程化、Python·Node·Go 与 Java 企业级后端、产品设计与创业经营、逆向工程与取证、物联网智能控制、土木建筑、经济学、养宠与园艺）+ **60 条学习路线图（404/404 全覆盖、0 断链、0 重复、0 先修倒挂）**
- **索引与体积**：工作区总体积（不含 `.git`）**`164.39 MB`**，其中 `courses/` **`100.14 MB`**，`assets/illustrations/` **`21.54 MB`**，首屏 `data/catalog.js` **`656.1 KB`**（抽屉详情懒加载 `data/course-details.js` **`630.4 KB`**），`data/search-index.js` **`1,718.7 KB`**（**18,376 个章节标题**）

## 快速入口

- **[index.html](./index.html)** — 唯一纯静态总门户（**直接双击打开，无需启动本地服务**；配备 [site.webmanifest](./site.webmanifest) 及专属离线品牌 Logo 与多尺寸 Favicon `assets/logo.svg` / `logo-192.png` / `logo-512.png` / `favicon-32.png` / `favicon.ico`，支持 8 套统一主题（默认浅色 `g` / 夜间 `h` 柔和护眼蓝，已通过 `postMessage` 支持 `file://` 与 `http://` 全端主题/字号/快捷键实时联动）/ 难度分级筛选 `全部难度・零基础・需先修・进阶深入` / 手机 H5 / 收藏 / 正文术语检索 / 全屏阅读壳；195/211 专属封面 + 8 大域兜底横幅 + 深色几何背景见 `assets/covers/`）。
  - *`file://` 模式说明*：浏览器出于安全策略把不同本地文件视为不同来源，因此双击 `index.html` 直接阅读时，**每门课自身可正常打卡、切换深浅色、并用该课顶部的“导出/导入”保存单课进度**；跨课总进度聚合与跨 iframe 快捷键/主题联动仅在同源 HTTP 环境（如部署到 GitHub Pages 等静态托管）下生效。
- **[projects/taskhub-fullstack/README.md](./projects/taskhub-fullstack/README.md)** — 可运行全栈毕业项目（FastAPI + SQLite + `scrypt` + HMAC + 离线看板 + Docker）。
- **[projects/backend-auth-outbox-starter/README.md](./projects/backend-auth-outbox-starter/README.md)** — 零依赖服务端参考工程（Python + SQLite WAL + `scrypt` + HttpOnly Session + IDOR 防御 + 幂等下单 + Outbox + `/metrics`，8/8 断言通过）。
- **[projects/ai-rag-eval-starter/README.md](./projects/ai-rag-eval-starter/README.md)** — 零依赖 AI RAG + Prompt 注入防线 + Eval 评测样板（Python 标准库 + SQLite FTS5 + 引用溯源 + 拒答防幻觉 + 12 题黄金评测集，12/12 断言通过）。
- **[projects/binary-app-auditor/README.md](./projects/binary-app-auditor/README.md)** — 零依赖合规二进制与移动安装包静态安全体检工程（Python 3 标准库 + PE/ELF/Mach-O/APK 魔数与香农熵 + RWX/ASLR/DEP/PIE/RELRO 核验 + Zip-Slip/敏感文件/脱敏密钥扫描 + JSON/Markdown 报告与 CI 门禁）；另含 **`projects/reverse-engineering-lab/samples/Vault.class`** 逆向教学样本目录（`1.2 KB`）。
- **[AGENTS.md](./AGENTS.md)** — 本项目常驻导师身份与协作红线（教授级导师 × 20 年一线老师傅）。
- **[DESIGN.md](./DESIGN.md)** — 架构设计与 Apple Editorial v7.1 视觉规范。
- **[CHANGELOG.md](./CHANGELOG.md)** — 版本变更日志（已记录至 `v1.0.3` 及最新视觉/工程改进）。
- **[LICENSE](./LICENSE)** — 代码、脚本与门户采用 MIT 协议；课程图文内容仅限个人学习与非商业交流。
- **[docs/DOUBAO_IMAGE_PLACEHOLDERS_2026-12-28.md](./docs/DOUBAO_IMAGE_PLACEHOLDERS_2026-12-28.md)** — 全站占位图总清单（**`6 / 640` 已落盘挂载、`634` 张待续**，单一权威源 [docs/doubao-placeholders.json](./docs/doubao-placeholders.json)）。

## 核心亮点

1. **零基础 → 业务实战 → 深入进阶闭环**：从电脑第一公里、26 字母英语、命令行、服务端零基础导论，一路打通主流语言、框架、数据库、认证授权、业务模式、高并发 IO、分布式一致性、性能排障、云架构与 K8s。
2. **跨界实用全覆盖**：涵盖 AI Agent / MCP・A2A / Evals / vLLM / ComfyUI / AI 视频一致性、模具 / 五金 / CNC / AutoCAD-SolidWorks / 强电电工、Adobe PS-AI-PR-AE / 剪映 / 达芬奇-LR、个人与公司财务/合同合规、运动与乐理艺术。
3. **Apple Editorial v7.1 视觉系统 + 阅读器优化**：铝灰雾底 / 纯白纸面 / OLED 纯黑双主题（全站统一 `unified-theme.css?v=2` 实时联动）；消除 iframe 内嵌态双顶栏重复、取消 Windows 中文斜体发虚；默认内联换行展示全部 47 个一级分类；首页首屏 `catalog.js` 与抽屉 `course-details.js` 懒加载分离，搭配 `640×360` WebP 缩略图与 `content-visibility: auto`。
4. **全量自动化体检工具**：提供 [scripts/verify_hub.py](./scripts/verify_hub.py)（按需运行），用于校验零外链 `<script>`、零 `gstatic` 残留、进度键唯一、离线高亮与序号脚本精确单次注入、零坏链、零真实重复 ID、零注释泄漏、零原始未渲染 LaTeX 泄漏与路线图全闭环。

## 常用命令

- **一键构建 + 刷新 Hash + 全量校验**：`python -B scripts/release_check.py`（自动串联 `build_catalog.py` → 更新 `index.html` 的 `?v=` content hash → CSS 括号与 JS 语法检查 → `verify_hub.py`）
- **CI 自动门禁**：[.github/workflows/verify.yml](./.github/workflows/verify.yml)（每次 push/PR 到 `main` 自动执行 `node --check`、`release_check.py --check-only` 与 `verify_hub.py`）
- **单步重建 / 体检**：`python -B scripts/build_catalog.py` → `python -B scripts/verify_hub.py`
- **单课进度迁移**：在课程自己顶部点「导出」保存单课 JSON，在另一设备或静态托管下打开同一门课点「导入」即可。
