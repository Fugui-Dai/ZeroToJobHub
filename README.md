# ZeroToJobHub · 零基础到精通全能离线学习中心（152 门 · 8 大独立域 × 45 子类）

这是一个把 `C:\Users\11154\.gemini\antigravity\scratch` 中 **17 门 AI 生成的 IT 零基础到求职系列教程**（只读镜像、**1,243 课 + 40+ 附录**），与本项目原生创建的 **135 门课程**（覆盖零基础地基桥接、独立拆分语言、React 19 核心与 Webpack 5 工程化、服务端高并发分布式全阶、Kafka/ES/SQLite/CI-CD/OWASP 安全防护、AI 与 MCP/Evals/vLLM/ComfyUI/视频一致性/n8n-Dify-Coze 工作流/AI 直播与数字人、芯片/蓝牙 Wi-Fi/OpenGL ES/BTC-ETH-波场原理科普、模具/五金/CNC/AutoCAD-SolidWorks/强电电工、Adobe PS-AI-PR-AE/剪映/达芬奇-LR、财务法务、电商直播、运动乐理器乐舞蹈以及纯娱乐扑克/字牌/麻将）及 **3 套可运行实战工程** 统一整合的 **100% 离线静态学习中心**。

> **重要承诺**：原目录 `C:\Users\11154\.gemini\antigravity\scratch` 全程**只读不改、不移动、不删除**；`courses/` 中 135 门原生课程与 `projects/` 下 3 套实战工程同样受 [AGENTS.md](./AGENTS.md) 保护绝不误删。

## 当前规模（实测）

- **总课程**：**152 门**（技术/AI/硬件/制造 **109 门** + 起步/商业产品创作/财务法务/生活艺术与娱乐 **43 门**）
  - `起步与通识` **8** · `编程与工程` **58** · `移动·图形·游戏` **16** · `AI 与数据` **18** · `硬件与前沿科技` **17** · `商业·产品·创作` **16** · `财务与法务` **3** · `生活与艺术` **16**
- **总正课**：**4,481 节正课** + **298+ 附录** + **98 个原生离线互动工具 + 10 个镜像部件/速查页** + **3 套实测通过的可运行实战工程**
- **老师傅经验层（v2）**：**152 / 152 门课程全部正文末尾直出** — 合计 **1,368 项定制条目**（456 条绝招 + 456 件工具 + 152 份翻车复盘 & 救火顺序 + 152 句组合口诀 + 152 个一招验真自检）；135 门原生 HTML 重编直出 + 17 门镜像副本通过 `sync_courses.py` 幂等注入 `ZTJH_MASTER_END` 与 `ZTJH_META_PANEL`（`scratch` 原目录零写入）
- **分类、前置与路线**：**8 大独立顶级域 × 45 个超精细子分类**，**29 条学习路线图（152/152 全闭环，6 条长路线已区分必修主线与进阶选修）**，**152 / 152 门全部具备 `official_links` 官网/权威入口**与前置基础标注（`2026-12` 核验）
- **索引与体积**：`courses/` 总体积 **37.13 MB**，`data/catalog.js` **511.0 KB**，`data/search-index.js` **603.9 KB**（**6,939 个章节标题 + 正文高频术语，搜索时按需懒加载！**）

## 快速入口

- **[index.html](./index.html)** — 唯一纯静态总门户（**直接双击打开，无需启动本地服务**；支持 7 套主题 / 4 种布局 `卡片・分栏・书脊・列表` / 手机 H5 / 收藏 / 正文术语检索 / 全屏阅读壳）。
  - *`file://` 模式说明*：浏览器出于安全策略把不同本地文件视为不同来源，因此双击 `index.html` 直接阅读时，**每门课自身可正常打卡、切换深浅色、并用该课顶部的“导出/导入”保存单课进度**；跨课总进度聚合与跨 iframe 快捷键/主题联动仅在同源 HTTP 环境（如部署到 GitHub Pages 等静态托管）下生效。
- **[projects/taskhub-fullstack/README.md](./projects/taskhub-fullstack/README.md)** — 可运行全栈毕业项目（FastAPI + SQLite + `scrypt` + HMAC + 离线看板 + Docker）。
- **[projects/backend-auth-outbox-starter/README.md](./projects/backend-auth-outbox-starter/README.md)** — 零依赖服务端参考工程（Python + SQLite WAL + `scrypt` + HttpOnly Session + IDOR 防御 + 幂等下单 + Outbox + `/metrics`，8/8 断言通过）。
- **[projects/ai-rag-eval-starter/README.md](./projects/ai-rag-eval-starter/README.md)** — 零依赖 AI RAG + Prompt 注入防线 + Eval 评测样板（Python 标准库 + SQLite FTS5 + 引用溯源 + 拒答防幻觉 + 12 题黄金评测集，12/12 断言通过）。
- **[AGENTS.md](./AGENTS.md)** — 本项目常驻导师身份与协作红线（教授级导师 × 20 年一线老师傅）。
- **[PLAN.md](./PLAN.md)** — Phase 0 → Phase 51 全量里程碑与实测快照。
- **[DESIGN.md](./DESIGN.md)** — 架构设计文档（含最初 17 门 `scratch` 基线与当前 152 门结构）。
- **[prompts/](./prompts/)** — 可复用提示词库（含 `mentor_persona.md`、`master_craftsman_tips_prompt.md` 等全部 20 份提示词）。

## 核心亮点

1. **零基础 → 业务实战 → 深入进阶闭环**：从电脑第一公里、26 字母英语、命令行、服务端零基础导论，一路打通主流语言、框架、数据库、认证授权、业务模式、高并发 IO、分布式一致性、性能排障、云架构与 K8s。
2. **跨界实用全覆盖**：涵盖 AI Agent / MCP・A2A / Evals / vLLM / ComfyUI / AI 视频一致性、模具 / 五金 / CNC / AutoCAD-SolidWorks / 强电电工、Adobe PS-AI-PR-AE / 剪映 / 达芬奇-LR、个人与公司财务/合同合规、运动与乐理艺术。
3. **清爽默认 UI + 双 Tab 抽屉**：默认卡片视图无多余小字，全部分类按需展开；阅读器右侧滑出双 Tab 抽屉（`资料 & 官网` / `老师傅真传`）覆盖全部 152 门课，默认深浅色联动且配备暗色细滚动条。
4. **全量自动化体检**：[scripts/verify_hub.py](./scripts/verify_hub.py) 扫描 **261 个 HTML**，校验零外链 `<script>`、零 `gstatic` 残留、**152/152** 进度键唯一、零坏链、零真实重复 ID、零注释泄漏、零嵌套 `<!doctype>`、零原始 `**` 泄漏（TOC/浮窗/末尾）、零失效侧栏 ID、98 个原生小工具全支持深色模式与 JS 零错、**152/152** 路线闭环、零前置环路及 `scratch` 17 目录完好。

## 常用命令

- **重建目录与全量校验**：`python scripts/build_catalog.py` → `python scripts/verify_hub.py`（已内置 `node --check assets/app.js`、静态数字一致性、路线前置倒置校验）
- **单课进度迁移**：在课程自己顶部点「导出」保存单课 JSON，在另一设备或静态托管下打开同一门课点「导入」即可。
