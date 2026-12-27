# ZeroToJobHub · 零基础到精通全能离线学习中心（180 门 · 8 大独立域 × 55 子类）

这是一个把 `C:\Users\11154\.gemini\antigravity\scratch` 中 **17 门 AI 生成的 IT 零基础到求职系列教程**（只读镜像、**1,243 课 + 40+ 附录**），与本项目原生创建的 **163 门课程**（覆盖零基础地基桥接、独立拆分语言、React 19 核心与 Webpack 5 工程化、服务端高并发分布式全阶、Kafka/ES/SQLite/CI-CD/OWASP 安全防护、**合法二进制分析/Android 与桌面逆向实验/Windows 底层取证/Wireshark 流量取证/实用密码学/Python 安全自动化/多形态固件与 REA 协同分析/桌面与移动 App 安全加固**、AI 与 MCP/Evals/vLLM/ComfyUI/视频一致性/n8n-Dify-Coze 工作流/AI 直播与数字人、芯片/蓝牙 Wi-Fi/OpenGL ES/BTC-ETH-波场原理科普、模具/五金/CNC/AutoCAD-SolidWorks/强电电工、Adobe PS-AI-PR-AE/剪映/达芬奇-LR、**金融通识/宏观经济/资产配置防骗**与财税法务、独立拆分的国内电商与跨境电商专精、直播、运动乐理器乐舞蹈、普拉提/爬山徒步、**居家做饭备餐/租房家装验收/买车用车安全**以及纯娱乐扑克/跑得快/字牌/麻将）及 **4 套可运行实战工程** 统一整合的 **100% 离线静态学习中心**。

> **重要承诺**：原目录 `C:\Users\11154\.gemini\antigravity\scratch` 全程**只读不改、不移动、不删除**；`courses/` 中 163 门原生课程与 `projects/` 下 4 套实战工程同样受 [AGENTS.md](./AGENTS.md) 保护绝不误删。

## 当前规模（实测）

- **总课程**：**180 门**（技术/AI/硬件/制造 **125 门** + 起步/商业产品创作/金融财税法务/生活艺术与娱乐 **55 门**）
  - `起步与通识` **9** · `编程与工程` **71** · `移动·图形·游戏` **18** · `AI 与数据` **19** · `硬件与前沿科技` **17** · `商业·产品·创作` **18** · `金融、财税与法务` **6** · `生活与艺术` **22**
- **总正课**：**5,209 节正课** + **352+ 附录** + **118 个原生离线互动工具 + 10 个镜像部件/速查页** + **4 套可运行实战工程**
- **老师傅经验层（v2）**：**180 / 180 门课程全部正文末尾直出** — 合计 **1,620 项定制条目**（540 条绝招 + 540 件工具 + 180 份翻车复盘 & 救火顺序 + 180 句组合口诀 + 180 个一招验真自检）；163 门原生 HTML 重编直出 + 17 门镜像副本通过 `sync_courses.py` 幂等注入 `ZTJH_MASTER_END` 与 `ZTJH_META_PANEL`（`scratch` 原目录零写入）
- **分类、前置与路线**：**8 大独立顶级域 × 55 个超精细子分类**，**36 条学习路线图（180/180 全闭环且 36/36 零基础起步）**，**180 / 180 门全部具备 `official_links` 官网/权威入口**与前置基础标注（`2026-12` 核验）
- **索引与体积**：`courses/` 总体积 **52.34 MB**，`assets/covers/` 180/180 专属封面与背景，`data/catalog.js` **623.7 KB**，`data/search-index.js` **735.2 KB**（**8,058 个章节标题 + 正文高频术语，搜索时按需懒加载！**）

## 快速入口

- **[index.html](./index.html)** — 唯一纯静态总门户（**直接双击打开，无需启动本地服务**；配备专属离线品牌 Logo 与多尺寸 Favicon `assets/logo.svg` / `logo-192.png` / `logo-512.png` / `favicon-32.png` / `favicon.ico`，支持 8 套主题（默认「H · 暗夜竞技场」深色动漫科技风）/ 难度分级筛选 `全部难度・零基础・需先修・进阶深入` / 手机 H5 / 收藏 / 正文术语检索 / 全屏阅读壳；8 大域封面横幅 + 深色几何背景见 `assets/covers/`）。
  - *`file://` 模式说明*：浏览器出于安全策略把不同本地文件视为不同来源，因此双击 `index.html` 直接阅读时，**每门课自身可正常打卡、切换深浅色、并用该课顶部的“导出/导入”保存单课进度**；跨课总进度聚合与跨 iframe 快捷键/主题联动仅在同源 HTTP 环境（如部署到 GitHub Pages 等静态托管）下生效。
- **[projects/taskhub-fullstack/README.md](./projects/taskhub-fullstack/README.md)** — 可运行全栈毕业项目（FastAPI + SQLite + `scrypt` + HMAC + 离线看板 + Docker）。
- **[projects/backend-auth-outbox-starter/README.md](./projects/backend-auth-outbox-starter/README.md)** — 零依赖服务端参考工程（Python + SQLite WAL + `scrypt` + HttpOnly Session + IDOR 防御 + 幂等下单 + Outbox + `/metrics`，8/8 断言通过）。
- **[projects/ai-rag-eval-starter/README.md](./projects/ai-rag-eval-starter/README.md)** — 零依赖 AI RAG + Prompt 注入防线 + Eval 评测样板（Python 标准库 + SQLite FTS5 + 引用溯源 + 拒答防幻觉 + 12 题黄金评测集，12/12 断言通过）。
- **[projects/binary-app-auditor/README.md](./projects/binary-app-auditor/README.md)** — 零依赖合规二进制与移动安装包静态安全体检工程（Python 3 标准库 + PE/ELF/Mach-O/APK 魔数与香农熵 + RWX/ASLR/DEP/PIE/RELRO 核验 + Zip-Slip/敏感文件/脱敏密钥扫描 + JSON/Markdown 报告与 CI 门禁）。
- **[AGENTS.md](./AGENTS.md)** — 本项目常驻导师身份与协作红线（教授级导师 × 20 年一线老师傅）。
- **[PLAN.md](./PLAN.md)** — Phase 0 → Phase 75 全量里程碑与实测快照。
- **[DESIGN.md](./DESIGN.md)** — 架构设计文档（含最初 17 门 `scratch` 基线与当前 180 门结构）。
- **[docs/ZeroToJobHub-五级阶梯全量审计报告-合集-2026-12-27.md](./docs/ZeroToJobHub-五级阶梯全量审计报告-合集-2026-12-27.md)** — 单文件合集 v2：全 175 门逐门记录 + 四类五级标准 + 审计摘要 + 待补充优先级（逐门底账：[docs/curriculum-ladder-audit.csv](./docs/curriculum-ladder-audit.csv)）
- **[prompts/](./prompts/)** — 可复用提示词库（含 `mentor_persona.md`、`master_craftsman_tips_prompt.md`、`reverse_engineering_defense_prompt.md`、`full_audit_beginner_closure_logo_prompt.md` 等全部 22 份提示词）。

## 核心亮点

1. **零基础 → 业务实战 → 深入进阶闭环**：从电脑第一公里、26 字母英语、命令行、服务端零基础导论，一路打通主流语言、框架、数据库、认证授权、业务模式、高并发 IO、分布式一致性、性能排障、云架构与 K8s。
2. **跨界实用全覆盖**：涵盖 AI Agent / MCP・A2A / Evals / vLLM / ComfyUI / AI 视频一致性、模具 / 五金 / CNC / AutoCAD-SolidWorks / 强电电工、Adobe PS-AI-PR-AE / 剪映 / 达芬奇-LR、个人与公司财务/合同合规、运动与乐理艺术。
3. **视觉系统 v4 + 双 Tab 抽屉 + 双层 `① ② ③` 顺序编号**：新增「今日」工作台视图与 `今日 / 书架 / 路线` 三视图切换，全站采用 `assets/styles.v4.css`（日系日/夜动漫氛围背景 + 可调强度）；门户子分类内与每门课程内部均标明 `① ② ③ …` 学习顺序；阅读器右侧滑出双 Tab 抽屉（`资料 & 官网` / `老师傅真传`）覆盖全部 180 门课，配备离线代码语法高亮与暗色细滚动条。
4. **全量自动化体检**：[scripts/verify_hub.py](./scripts/verify_hub.py) 可扫描全站 HTML，校验零外链 `<script>`、零 `gstatic` 残留、**180/180** 进度键唯一、离线高亮与序号脚本精确单次注入、零笔记框残留、零坏链、零真实重复 ID、零注释泄漏、零嵌套 `<!doctype>`、零原始 `**` 泄漏、零原始未渲染 LaTeX 泄漏、Logo 与 `styles.v4.css` 全套资产就位、零失效侧栏 ID、118 个原生小工具全支持深色模式与 JS 零错、**36/36** 路线全部从 `零基础` 起步且 **180/180** 全闭环、零前置倒置与环路。

## 常用命令

- **重建目录与全量校验**：`python scripts/build_catalog.py` → `python scripts/verify_hub.py`（已内置 `node --check assets/app.js`、静态数字一致性、路线前置倒置校验）
- **单课进度迁移**：在课程自己顶部点「导出」保存单课 JSON，在另一设备或静态托管下打开同一门课点「导入」即可。
