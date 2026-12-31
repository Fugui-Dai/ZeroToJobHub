# Vibe Coding 氛围编程实战：从零做出真产品到安全上线（22 课 + 2 附录）

> **一分钟学习坐标**
> - **现行基线**：把 AI 原型方法与 SDD、版本控制、自动验证结合；生产基线以可测试、可回滚和最小权限为准。
> - **主线范围**：Agent 协作模式 → 控制闭环 → SDD 流水线
> - **完成证据**：
> - **边界提醒**：不把真实密钥、客户数据和未授权源码输入外部模型；生产改动保留审批、最小权限、依赖核验、监控与回滚。

> 本课程衔接 [AI Agent 工具实战使用](../ai-agent-usage-guide/AI_Agent_与编程工具实战使用全套教程.html)（解决软件安装、配 Key、`/init` 与规则文档）与 [AI Agent 开发](../ai-agent-course/AI_Agent_零基础到就业全套教程.html)（解决代码级构建 Agent）。  
> 本课聚焦一件事：**用自然语言配合工程规格驱动 AI 高效做出能跑、能改、可上线、可维护的软件产品**，覆盖从原型构建到安全与架构底线。各类 AI IDE / CLI 功能与定价策略更新较快，具体命令与菜单以官方文档为准。

### 零基础核心工作流全景（开课前速览）

```text
模糊需求
   │
   ▼
[1. 规格书 SPEC.md + Non-goals] ──► [2. 规则文件 AGENTS.md]
   │
   ▼
[3. 切片任务 /plan] ──► AI 生成最小闭环代码 (IDE / CLI)
   │
   ▼
[4. 人工验收: 正常 + 四态 + 破坏性输入] ──► [5. git diff 审查 + git commit 存档]
   │                                              │ (发现 bug)
   ▼ (全部切片完成)                               └─► 报错四要素回喂（≤3次停手回滚）
[6. 安全红线扫描: 密钥/注入/XSS/越权/幻觉包]
   │
   ▼
[7. 部署上线 (静态托管 / Docker + Nginx HTTPS)]
```

- **高频术语表（大白话速查）**：

| 术语 | 大白话含义 | 在 Vibe Coding 中的位置 |
| :--- | :--- | :--- |
| **MVP（最小可行产品）** | 仅保留最核心 1–2 个能闭环的功能 | 防止第 1 轮对话就做出臃肿半成品 |
| **Diff（代码差异）** | 红色删掉的行、绿色新增的行 | 验收 AI 有没有顺手误删旧功能 |
| **Context（上下文窗口）** | AI 当前能“记住”的办公桌面积 | 塞太满就失忆、反复改错 |
| **Parameterized Query（参数化查询）** | 把 SQL 命令和用户输入彻底分开 | 根治 SQL 注入删库漏洞 |
| **XSS（跨站脚本）** | 用户往文本框塞 JS 代码并在别人浏览器执行 | 用 `textContent` 而非 `innerHTML` 拦截 |
| **IDOR（水平越权）** | 改 URL 里的 `id=2` 偷看别人数据 | 后端每次查询须核验资源归属当前用户 |
| **Slopsquatting（幻觉包抢注）** | AI 编造假包名，攻击者在 npm/PyPI 抢注木马 | 安装新包前必去官方仓库核查 |

---

## 阶段一：认识 Vibe Coding 与避开早期神话（第 1–4 课）

### 第 1 课 `【零基础必修】` 什么是 Vibe Coding（氛围编程）：大白话与准确边界

**大白话定义**：Vibe Coding（常译作“氛围编程”，由 Andrej Karpathy 在 2025 年普及）指的是——**开发者主要用自然语言描述目标、交互感受与问题现象，由 AI 负责编写代码、修改缺陷与执行终端命令，人担任“产品负责人 + 验收官”的角色**。

**生活类比**：
- 传统手写代码：自己砌墙、调水泥、接电线；
- Vibe Coding：担任**甲方 + 监理**，明确提出“带飘窗的书房、插座留左侧、承重墙不能动”，再拿验房锤逐项验收。

**纯 Vibe vs 规格驱动（Spec-Driven）适用边界**：

| 场景 | 纯 Vibe（凭感觉快冲） | Spec-Driven（规格驱动 + 验收） |
| :--- | :--- | :--- |
| 10 分钟个人小工具 / 一次性脚本 / 演示原型 | 高效，可直接跑通 | 反而偏重，过度设计 |
| 作品集 / 开源工具 / 多人协作仓库 | 易越改越乱、需求漂移 | 建议采用规格 + Git 切片 |
| **涉及账号、支付、个人隐私与资金的生产系统** | **高危：易越权、漏密钥、删库** | 强制代码审查 + 自动化测试 + 安全门禁 |

**误区纠偏**：不看代码逻辑做静态演示原型完全可行；若直接把未审查的 AI 生成代码接入真实支付或用户数据，往往留下隐蔽越权与注入漏洞。目标是从“盲点 Accept”进阶为“会拆需求、会看 Diff、会守红线的 AI 产品工程师”。

### 第 2 课 `【零基础必修】` 15 分钟第一个闭环：不配复杂环境先跑通真网页

零基础起步无需先折腾 Node / Docker / 数据库：
1. 新建纯英文无空格空文件夹（如 `D:\vibe\todo-demo`）。
2. 使用 AI IDE / CLI 打开该目录（推荐 **Cursor / Antigravity / Claude Code / Codex**，勿用系统记事本手动拼代码）。
3. 发送最小明确需求：
   > “在当前目录新建纯静态、离线可用的 `index.html`，实现极简待办清单（添加、勾选完成、删除、`localStorage` 刷新持久化、浅深色切换）。不引入任何外部框架和 CDN，渲染待办文本一律使用 `textContent`。”
4. 双击生成的 `index.html` 在浏览器里完成增删改、刷新页面验证，并按 `F12` 确认 `Console` 无红色报错。

**最小验收单**：
- 空标题点击添加：不会插入空白项。
- 输入 `<img src=x onerror=alert(1)>`：仅按纯文本显示，不弹窗。
- 刷新页面：原有待办项与完成状态完整保留。

### 第 3 课 `【零基础必修】` 工具选型地图：什么时候用网页对话、IDE 还是终端 CLI

| 工具形态 | 代表工具 | 最擅长场景 | 不擅长场景 |
| :--- | :--- | :--- | :--- |
| **网页对话 / Canvas / Artifacts** | 各类官方 Web 端 | 单文件小工具、文案/规格草稿、画流程图、学概念 | 多文件仓库、本地联调、跑 Git 与测试 |
| **AI 编辑器 / 桌面 IDE** | Cursor、Antigravity、VS Code 插件 | 多文件全栈开发、边看目录树与 Diff 边调 UI | 批量无头脚本、远程服务器自动化维护 |
| **终端 CLI Agent** | Claude Code、Codex CLI、DeepSeek Harness 等 | 批量重构、跑测试修报错、查 Git 历史、构建部署 | 细粒度可视化像素对齐调整 |

> 软件官方下载与三端安装命令见顶部直链，`/init`、`AGENTS.md`、MCP 与子代理配置见 [AI Agent 工具实战使用](../ai-agent-usage-guide/AI_Agent_与编程工具实战使用全套教程.html)。

### 第 4 课 `【零基础必修】` Vibe Coding 黄金心态：你永远是“验收官”，不是“打字机旁观者”

三个核心角色转换：
1. **不必死背所有 API 语法**，但须看懂**输入是什么、输出是什么、数据存在哪、哪些地方可能出错**。
2. **把 AI 当作“手速极快但容易自信编造的新人实习生”**：它能写出漂亮代码，但偶尔会捏造不存在的包名、漏掉空值判断、或顺手删掉旧逻辑。
3. **小步快跑胜过一步登天**：每次仅推进 1 个可验证小目标，验通立刻存档再开下一步。

---


把 AI 当快速结对程序员，但验收责任不能外包。拿到代码先读运行入口、数据流和失败路径，再运行最小场景；AI 说“已经完成”不等于文件存在、依赖合法、测试通过。需求要拆成可观察行为：输入什么、得到什么、哪些情况要拒绝、错误如何显示，而不是只说“帮我做个高级功能”。如果答案引用了不存在的命令或库版本，应让它给出文件路径、命令输出或官方依据，并在本地复核。

一个可靠循环是：写验收句→限制改动范围→小步生成→人工读关键 diff→执行验证→把真实错误回喂。让 AI 改文件名、接口和依赖前先确认影响面，保存可回退点；对密钥、权限、支付、删除数据和并发锁要更严格。验收产出不是“聊天很顺”，而是干净环境可复现、离线和异常路径有处理、变更清单能解释。错误做法是完全粘贴、看到编译过就交付，或把看不懂的代码留在核心链路；不会解释的部分迟早会在事故里变成无人能修的黑箱。

## 阶段二：把模糊想法变成 AI 听得懂的规格书（第 5–9 课）

### 第 5 课 `【核心必学】` 一句话 vs 规格驱动（SPEC）：在线提示词生成器

同样让 AI 做一个记账网页，两种提示词的结果差距巨大：
- **模糊 Vibe**：“帮我做个好看的记账软件，功能齐全一点。” → AI 擅自塞进重型框架、假登录页、多余图表库。
- **清晰 Spec**：覆盖 **① 目标用户与核心流程 ② 技术栈 ③ 视觉方向 ④ Non-goals（不做什么）⑤ 安全底线 ⑥ 验收标准**。

<!-- WIDGET:vibe_spec_builder -->

**可直接复用的 `SPEC.md` 文件模板**（放在项目根目录供 AI 读取）：

```markdown
# 产品规格书：极简个人记账本（SPEC.md）

## 1. 目标与核心流程
- 单人本地离线使用；支持新增收入/支出、按月查看合计、按分类筛选、导出 JSON 备份。

## 2. 技术栈
- 纯静态 HTML + CSS + 原生 JavaScript；数据存储使用 `localStorage`；零外部 CDN 与框架。

## 3. 视觉与适配
- 浅灰白底 + 单一主色，8px 间距网格，支持浅/深色切换，375px 手机宽度不横向溢出。

## 4. Non-goals（明确不做）
- 不做登录注册、不做后端数据库、不做多币种汇率换算、不做云端同步。

## 5. 安全与边界底线
- 渲染用户输入一律使用 `textContent` 防 XSS；金额校验须为有限正数且保留 2 位小数（存储用整数“分”避免浮点误差）。

## 6. 验收标准
- [ ] 空态有明确引导文案，无报错
- [ ] 刷新页面数据不丢失
- [ ] 导入损坏 JSON 弹出友好提示而非白屏
- [ ] `0.1 + 0.2` 金额汇总严格等于 `0.30`
```

### 第 6 课 `【核心必学】` 写好 `Non-goals`（不要做什么），省掉 70% 的垃圾代码

AI 的默认倾向是“过度设计”。只想要本地清单，它常自作主张添加登录、权限、Redux、多语言与 Dockerfile。

**直接贴入提示词的 4 句约束语**：
1. “只做 MVP 最小闭环，不提前搭建未来可能用到的抽象层或工厂类。”
2. “不引入新第三方依赖，能用语言标准库或浏览器原生 API 解决的就用原生。”
3. “只修改完成当前需求必需的文件，不顺手重构或美化无关文件。”
4. “遇到需求歧义先列出 2–3 个问题确认，不要自行假设拍板。”

**错误做法 vs 正确做法**：
- 错误做法：“做成企业级可扩展架构。” → 产出 15 个空壳目录与一堆无法运行的接口。
- 正确做法：“先用单文件或 3 个小模块跑通读写闭环；明确暂不需要权限与插件系统。”

**`Non-goals` 常见漏写清单（按项目类型直接抄）**：

| 项目类型 | 建议直接写入 `Non-goals` 的约束 |
| :--- | :--- |
| **个人离线工具** | 不做登录注册、不接云数据库、不接第三方埋点、不引入打包构建器 |
| **MVP SaaS 原型** | 暂不做多租户计费、不做 SSO、不做国际化多语言、不做自定义主题编辑器 |
| **数据看板 / 报表** | 暂不做实时 WebSocket 推送、不做拖拽自定义仪表盘、仅支持 CSV/JSON 导出 |

### 第 7 课 `【核心必学】` 像产品经理一样给 AI 划“核心用户路径 + 四态”

AI 默认只画“有数据时的理想画面”，上线后高频翻车点集中在另外三种状态：

| 页面状态 | 触发条件 | 最小合格表现 |
| :--- | :--- | :--- |
| **理想态（Ideal）** | 正常加载并有业务数据 | 层级清晰、长文本折行正常、操作反馈明确 |
| **空态（Empty）** | 首次打开或筛选结果为空 | 提示“暂无记录”并提供“新建第一条”引导按钮 |
| **加载态（Loading）** | 异步请求或导入耗时 | 按钮禁用防连点重复提交 + 轻量状态提示 |
| **错误态（Error）** | 断网、非法输入、后端 4xx/5xx | 显示可理解中文原因与“重试/返回”入口，不白屏 |

> 深入产品拆解与原型设计见 [互联网产品经理](../product-manager-course/互联网产品经理零基础到求职教程.html) 与 [UI / UX 设计](../ui-ux-design-course/UI_UX与平面视觉设计零基础教程.html)。

### 第 8 课 `【核心必学】` 项目宪章：`AGENTS.md` / `CLAUDE.md` / `GEMINI.md` 模板

**大白话定义**：规则文档相当于贴在工地入口的《施工守则》，AI 每次启动任务前自动加载，省去每轮重复交代“用中文、别写密钥、先验再交”。

**生产实用版 `AGENTS.md` 模板（置于项目根目录）**：

```markdown
# AGENTS.md — 项目协作与工程红线

## 技术栈与运行方式
- 后端：Python 3.11+ / FastAPI / SQLite（参数化查询）
- 前端：原生 HTML + CSS + ES Module（无构建步骤）
- 启动命令：`uvicorn app.main:app --reload --host 127.0.0.1 --port 8000`

## 语言与编码约定
- 注释、文档、回复与界面文案使用简体中文；变量/函数使用清晰英文语义名。
- 金额字段统一以整数“分”（cents）存储与计算，禁止使用浮点数直接相加。

## 安全红线
- 禁止将 API Key、数据库密码、签名密钥硬编码入代码或前端 JS；统一从 `.env` 读取。
- 所有 SQL 使用参数化占位符 `?`，禁止 f-string 或 `+` 拼接用户输入。
- 所有多用户接口必须校验 `resource.owner_id == current_user.id`。
- 前端渲染外部/用户输入一律使用 `textContent`，禁用未转义的 `innerHTML`。

## 变更边界与验证
- 仅修改当前任务涉及的文件，不擅自删除或重写无关功能。
- 新增第三方依赖前先说明用途并核实官方包名。
- 改动完成后给出修改文件清单、语法/测试验证结果及手动复核步骤。
```

- **不同工具读取规则的常见文件名**（以各工具官方最新文档为准）：通用 `AGENTS.md`、Claude Code `CLAUDE.md`、Gemini CLI/Antigravity `GEMINI.md`、Cursor `.cursor/rules/*.mdc`。内容尽量精简在 50–150 行内，避免塞入无关百科占据上下文。

**Cursor 模块化规则文件示例（`.cursor/rules/backend-security.mdc`）**：

```markdown
---
description: 后端 API 与数据库安全编码约束
globs: ["backend/**/*.py", "app/**/*.py"]
alwaysApply: false
---
- 所有 SQL 使用参数化查询占位符 `?` 或 `%s`，严禁 f-string 拼接变量。
- 所有读取或修改私有资源接口必须显式校验 `owner_id == current_user.id`。
- 密码哈希使用 `scrypt` / `argon2` / `bcrypt`，禁止明文或裸 MD5/SHA1。
- 金额统一使用整数“分”或 `Decimal`，禁止使用 `float` 直接加减乘除。
- 错误响应不得返回完整 traceback、数据库连接串或环境变量值。
```

### 第 9 课 `【进阶精通】` 先规划再写代码：用 `/plan` 模式和任务切片防止失控

不要在单条长提示词里要求 AI “一次性完成全栈前后端、登录、支付、导出与部署”。

**四刀切片节奏**（以“个人书单与笔记应用”为例）：
1. **第 1 刀（骨架 + 静态假数据）**：验证页面布局、配色、导航与移动端显示 → `git commit -m "feat: static layout"`。
2. **第 2 刀（真实读写持久化）**：接入 `localStorage` / SQLite / API → 亲自增删改查刷新验证 → `git commit -m "feat: crud storage"`。
3. **第 3 刀（校验、四态与安全边界）**：补齐空值/超长拦截、空态/错误态、XSS/越权防护 → `git commit -m "fix: validation and security"`。
4. **第 4 刀（文档、测试与上线配置）**：补 `README.md`、`.gitignore`、自动化测试与部署配置 → `git commit -m "chore: ready for deploy"`。

---

## 阶段三：上下文管理、调试排错与防回退（第 10–14 课）

### 第 10 课 `【核心必学】` 为什么“对话越长 AI 越蠢”：上下文窗口卫生

**大白话类比**：AI 上下文窗口就是一张办公桌。桌上堆满 50 张作废截图、过期报错和跑偏对话后，模型注意力被严重稀释，开始遗忘开头规则甚至重复改回旧 Bug。

**3 个卫生习惯**：
1. **一功能一干净会话**：完成并提交一个功能后直接开新会话，不再拖着旧任务尾巴聊天。
2. **及时交接与压缩**：长会话出现重复兜圈子迹象时，使用 `/compact` 或让 AI 生成简短 `HANDOFF.md`（已完成/当前卡点/关键文件/下一步），再喂给新会话。
3. **精准喂上下文**：只贴相关文件与报错片段；把 `node_modules/`、`dist/`、`.venv/`、二进制图片与日志大文件排除在上下文之外。

### 第 11 课 `【核心必学】` Git 是 Vibe Coding 的“存档读档大法”（不会就必崩）

详细团队协作见 [Git / Maven / Gradle](../git-zero-to-pro/Git版本控制零基础到团队协作与急救精通教程.html)。Vibe Coding 只需先熟用这组存档与回滚命令：

```bash
# 1) 初始化仓库并做第一次基准存档
git init
git add .
git commit -m "chore: init project"

# 2) 每次让 AI 改完代码，先看动了哪些文件和具体哪几行
git status
git diff --stat
git diff

# 3) 亲手验证功能正常后，立刻存档
git add -A
git commit -m "feat: add monthly filter"

# 4) AI 改崩了想放弃本次未提交修改（执行前先确认 git status 无手工心血！）
git restore .

# 5) 探索危险大改时，单独开实验分支，失败直接丢弃不污染主线
git checkout -b exp/refactor-storage
```

**错误做法 vs 正确做法**：
- 错误做法：连续让 AI 改 8 轮从不 Commit，最后页面全白屏却找不到刚才好用的版本。
- 正确做法：每跑通一个可演示小点立刻 Commit；AI 每次提改动先扫一遍 `git diff --stat` 确认没误删文件。

### 第 12 课 `【核心必学】` 高效报 Bug 公式：别再只说“不对 / 报错了”

- **低效报错**：“点了没反应，帮我修好。” → AI 靠猜连改 3 个文件引入新问题。
- **四要素精准报错模板**：

```text
1. 复现操作：我在「新建账单」弹窗将金额留空，点击「保存」按钮。
2. 实际结果：弹窗关闭但列表新增一条金额为 `NaN` 的记录；浏览器 Console 报错：
   Uncaught TypeError: Cannot read properties of undefined (reading 'toFixed') at app.js:142
3. 预期结果：阻断提交，在金额框下方红色提示「请输入大于 0 的有效金额」。
4. 要求：先定位根因并说明准备修改哪几行，不要顺手改其他样式或数据结构。
```

**“三振出局”防死循环规则**：同一个 Bug 让 AI 连续修改 **3 次** 仍未彻底解决时，立即停止叠加补丁。回滚到上一版干净 `git commit`，开一个全新会话，要求它先写最小复现测试或打印关键变量追踪根因。

### 第 13 课 `【进阶精通】` 摆脱“AI 塑料感 UI”：让页面真正好看耐看

AI 默认生成网页常见套路：高饱和紫蓝渐变、乱加发光投影、多层圆角卡片嵌套、Emoji 满屏堆砌。

**四条去模板化视觉指令**：
1. **指定克制参考风格**：“参考 Linear / Notion / Apple 官网的信息层级，中性灰白底 + 单一主色（如 `#2563EB`），去重渐变与发光阴影。”
2. **锁定间距与排版系统**：“字号严格分 3 级（标题 24px / 正文 15px / 辅助 13px），间距基于 `4px/8px` 倍数，表格数字启用 `font-variant-numeric: tabular-nums`。”
3. **写死移动端检查线**：“在 `375px` 宽度下不出现横向滚动条，按钮点击热区不小于 `44×44px`。”
4. **视觉反馈闭环**：将渲染截图传给支持看图的模型，逐项指明位置（如“左上角导航太挤折行、弱提示灰字对比度不足”）。

### 第 14 课 `【进阶精通】` 防“缝合怪代码”：定期让 AI 做健康体检与瘦身

连续堆叠 5–8 个功能后，单文件常膨胀至上千行，逻辑互相缠绕。

**只读审计提示词模板**：
> “请以只读模式审查当前仓库（先不要改动任何文件），按高/中/低优先级输出清单：① 超过 300 行且职责混杂的文件 ② 明显复制粘贴的重复逻辑 ③ 未使用的死代码或幽灵依赖 ④ 未捕获的异步异常/空值风险。每个问题给出文件路径、行号与建议拆分方式。”

确认列表后，每次仅选最值得修的 **1 项** 新开会话重构，改完跑回归测试再 Commit。

---


AI 连续迭代容易留下“缝合怪”：重复的工具函数、三层名字不同的封装、早已废弃的配置、复制来但没人用的依赖，以及每个功能顺手接入的一套库。健康体检先让 AI 只读扫描目录和依赖图，要求列出重复实现、死代码、循环依赖、过大文件、错误吞没、硬编码密钥和未使用资源；再由人确认哪些是真实问题。不要直接说“帮我全面重构”，那会把风险扩散到无法审阅。

瘦身按可观测收益排序：删除无入口代码和重复依赖，合并同类工具，给公共函数补边界样例，把大文件按职责拆分，最后清理配置。每轮只动一个主题，用类型检查/测试/构建和关键行为对比验证；性能优化要有前后数据，不靠代码看起来短。验收要求变更说明写清删除的依据、迁移路径和回滚；错误做法是盲目追求行数、一次换框架或让 AI 自动删“看起来没用”的代码。维护性提升应让新成员更快找到入口，而不是制造更抽象的迷宫。

## 阶段四：安全红线、测试与防爆雷（第 15–18 课）

### 第 15 课 `【核心必学】` 安全第一条：API Key、数据库密码与 `.gitignore`

**全球高频事故**：将大模型 API Key 写死在前端 JS 或推送至公开 GitHub 仓库，数分钟内被自动化扫描脚本盗刷。

**三条硬规则**：
1. **前端 HTML/JS 永远不放收费私钥**：浏览器里按 `F12` 即可完整读取。调用收费模型必须经过后端服务代理。
2. **密钥统一放 `.env` 或系统环境变量**，仓库只提交不含真实值的 `.env.example`。
3. **泄露后必须立刻吊销轮换**：仅在新提交里删除旧 Key 无效，因为 Git 历史记录中依然明文存在。

**标准 `.gitignore` 最小模板（项目第一分钟建好）**：

```gitignore
# 环境变量与密钥（绝不入库）
.env
.env.*
!.env.example
*.pem
*.key

# 依赖与构建缓存
node_modules/
dist/
build/
.venv/
__pycache__/
*.pyc

# 本地数据库与日志
*.db
*.sqlite
*.sqlite3
*.log
.DS_Store
```

**提交前快速自扫明文密钥命令**：

```bash
# 排查工作区是否意外写入常见密钥前缀（PowerShell / Git Bash 通用）
git grep -n -E "sk-[A-Za-z0-9_-]{16,}|AKIA[0-9A-Z]{16}|BEGIN (RSA|EC|OPENSSH) PRIVATE KEY"
```

**`.env.example` 安全占位模板（允许提交 Git，真实值仅写本机 `.env`）**：

```dotenv
# 复制为 .env 后填入真实值；严禁把 .env 提交至版本库
APP_ENV=development
DATABASE_URL=sqlite:///./local_dev.db
SESSION_SECRET=replace-with-random-64-hex-chars
LLM_API_BASE_URL=https://api.example.com/v1
LLM_API_KEY=your-api-key-here
```

**一键生成高熵随机签名密钥命令**：

```bash
# Python 标准库生成 32 字节（64 位十六进制）随机密钥
python -c "import secrets; print(secrets.token_hex(32))"
```

### 第 16 课 `【核心必学】` 后端与数据库安全 4 颗地雷（上线前必扫）

| 高危地雷 | 典型错误做法 | 正确做法 |
| :--- | :--- | :--- |
| **SQL 注入** | `cur.execute(f"SELECT * FROM notes WHERE title='{q}'")` | `cur.execute("SELECT * FROM notes WHERE title = ?", (q,))` |
| **XSS 跨站脚本** | `el.innerHTML = item.title` | `el.textContent = item.title`（需富文本时用可信消毒库） |
| **水平越权（IDOR）** | `SELECT * FROM orders WHERE id = ?`（未验归属） | `SELECT * FROM orders WHERE id = ? AND user_id = ?` |
| **明文/弱哈希密码** | 存明文密码或裸 `md5(password)` | 使用 `argon2` / `bcrypt` / 标准库 `hashlib.scrypt` 加随机盐 |

**Python 正确示范对比（`scrypt` 密码哈希 + 防越权参数化查询）**：

```python
import hashlib, hmac, os, sqlite3

def hash_password(password: str) -> str:
    salt = os.urandom(16)
    dk = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1)
    return f"{salt.hex()}:{dk.hex()}"

def verify_password(password: str, stored: str) -> bool:
    salt_hex, hash_hex = stored.split(":")
    dk = hashlib.scrypt(password.encode("utf-8"), salt=bytes.fromhex(salt_hex), n=2**14, r=8, p=1)
    return hmac.compare_digest(dk.hex(), hash_hex)  # 恒定时间比对防时序攻击

def get_user_note(conn: sqlite3.Connection, note_id: int, current_user_id: int):
    # 同时校验 note_id 与 current_user_id，彻底阻断水平越权
    cur = conn.execute(
        "SELECT id, title, content FROM notes WHERE id = ? AND owner_id = ?",
        (note_id, current_user_id),
    )
    return cur.fetchone()
```

> 完整安全全栈样板见本项目 [projects/taskhub-fullstack/](../../projects/taskhub-fullstack/README.md)（已实现 `scrypt` + HMAC Token + 越权防御）。

**前端 XSS 安全渲染对照示例（JavaScript）**：

```javascript
// 错误做法：直接拼接 innerHTML，用户输入 <img src=x onerror=...> 会立即执行恶意脚本
// listEl.innerHTML += `<li>${item.title}</li>`;

// 正确做法：使用 DOM API + textContent，浏览器严格按纯文本渲染
function renderNoteList(listEl, items) {
  listEl.replaceChildren();
  if (!items.length) {
    const empty = document.createElement("p");
    empty.className = "empty-state";
    empty.textContent = "暂无记录，点击右上角新建第一条。";
    listEl.appendChild(empty);
    return;
  }
  const frag = document.createDocumentFragment();
  for (const item of items) {
    const li = document.createElement("li");
    const title = document.createElement("span");
    title.textContent = String(item.title ?? "");
    const price = document.createElement("strong");
    price.textContent = `¥${((item.priceCents ?? 0) / 100).toFixed(2)}`;
    li.append(title, price);
    frag.appendChild(li);
  }
  listEl.appendChild(frag);
}
```

**安全后端路由最小示范（FastAPI 参数化 + 归属校验 + Pydantic 输入边界）**：

```python
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/subs", tags=["subscriptions"])

class SubCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=80)
    price_cents: int = Field(..., gt=0, le=100_000_000)  # 拒绝 0、负数与浮点误差
    cycle: str = Field(..., pattern="^(monthly|yearly)$")

@router.delete("/{sub_id}")
def delete_subscription(sub_id: int, current_user=Depends(get_current_user), db=Depends(get_db)):
    # 关键：同时按 id 与 owner_id 删除，避免用户 A 改 ID 删掉用户 B 数据
    cur = db.execute("DELETE FROM subs WHERE id = ? AND owner_id = ?", (sub_id, current_user.id))
    db.commit()
    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="记录不存在或无权限操作")
    return {"deleted": True, "id": sub_id}
```

### 第 17 课 `【核心必学】` 让 AI 自己写测试 + 你来做“破坏性手测”

不要只测“正常输入能否成功”，上线前专门用“捣蛋输入”验证系统抗摔性：

| 测试维度 | 故意构造的破坏性输入 | 合格预期 |
| :--- | :--- | :--- |
| **空与极端值** | `""`、全空格、`-999`、`0`、`99999999999` | 被校验拦截，无 `NaN`/崩溃 |
| **注入与脚本** | `' OR '1'='1`、`<script>alert(1)</script>` | 仅作普通字符处理或被拒绝 |
| **格式边界** | `2026-01-31` 加 1 个月、损坏的 `.json` 文件 | 日期不溢出、导入报错友好不白屏 |
| **并发重复** | 网络慢时连点 5 次提交按钮 | 按钮禁用或后端幂等去重，只落 1 条记录 |
| **账号越权** | 用账号 A 的 Token 请求账号 B 的订单 ID | 返回 `403/404`，不泄露任何字段 |

**核心函数测试提示词**：“请只针对金额计算、日期顺延与 JSON 导入校验写出边界单元测试（`pytest` / `unittest`），覆盖空值、负数、浮点精度、月末日期溢出与非法格式。”（深入见 [软件测试与自动化压测](../software-testing-automation-course/软件测试_自动化与性能压测实战教程.html)）。

**`unittest` 边界用例骨架参考（仅作示例模板）**：

```python
import calendar
from datetime import date

def add_one_month(d: date) -> date:
    """安全的月底加月：2026-01-31 -> 2026-02-28，避免溢出成 3 月。"""
    year = d.year + (d.month // 12)
    month = (d.month % 12) + 1
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, min(d.day, last_day))

def calc_monthly_cents(price_cents: int, cycle: str) -> int:
    if price_cents <= 0:
        raise ValueError("金额必须大于 0")
    if cycle == "monthly":
        return price_cents
    if cycle == "yearly":
        return round(price_cents / 12)
    raise ValueError(f"不支持的周期: {cycle}")
```

**破坏性手测后必问 AI 的一句收口指令**：
> “上述边界逻辑已修改，请同步说明是否影响了已有存档格式（向后兼容旧 `localStorage` 数据吗？），并列出还需要人工复核的 3 个 UI 交互点。”

### 第 18 课 `【进阶精通】` 幻觉包与“供应链投毒”防范

AI 偶尔会编造看似真实的第三方库名（**Slopsquatting / 幻觉包**），攻击者可能提前在 npm / PyPI 上抢注同名恶意包窃取环境变量。

**安装新依赖前 3 秒核查**：
1. 直接访问 npm / PyPI / GitHub 官方页面确认包名拼写完全一致、下载量合理且近期有正常维护。
2. 优先使用标准库或业界公认基础库，不为 5 行工具函数引入冷门小包。
3. 留意开源协议（商业闭源项目特别检查 GPL 传染性等条款，不确定时查证官方 License）。
4. 锁定依赖版本（`package-lock.json` / `poetry.lock` / `requirements.txt`），防止自动拉取被投毒的新补丁版本。

---

## 阶段五：部署上线、真实项目工作流与职业化（第 19–22 课）

### 第 19 课 `【核心必学】` 部署上线路径地图（从本地到公网网址）

| 项目形态 | 常用部署方式 | 安全与运维底线 |
| :--- | :--- | :--- |
| **纯静态网页（HTML / Vue / React）** | GitHub Pages / Cloudflare Pages / Vercel / Nginx | 确认打包产物无任何后端私钥与 `.env` 文件 |
| **全栈接口 + 数据库（FastAPI / Node / Java）** | 云主机 + Docker Compose + Nginx HTTPS | 仅开放 `80/443`，数据库端口（`3306/5432`）只绑 `127.0.0.1` 或内网 |
| **微信小程序** | 微信开发者工具上传 → 云开发/备案域名 → 提审 | 个人/企业类目与支付权限差异以微信官方最新规范为准 |

**安全 Docker Compose 端口隔离示意**（数据库不裸露公网）：

```yaml
services:
  db:
    image: postgres:16-alpine
    restart: unless-stopped
    environment:
      POSTGRES_PASSWORD: ${DB_PASSWORD}   # 从未入库的 .env 读取
    ports:
      - "127.0.0.1:5432:5432"             # 仅本机可连，禁写成 "5432:5432"
    volumes:
      - pg_data:/var/lib/postgresql/data
volumes:
  pg_data:
```

> 详见 [Nginx 与运维](../nginx-zero-to-job/Nginx_从零到求职完整教程.html) 与 [Docker 与云原生](../docker-devops-course/零基础到云原生运维与Docker全能实战教程.html)。

**Nginx 反向代理全栈应用最小安全配置骨架（HTTPS 生产域名须配置真实证书）**：

```nginx
server {
    listen 443 ssl;
    server_name app.example.com;

    # 基础安全响应头（降低点击劫持与 MIME 嗅探风险）
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "DENY" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;

    client_max_body_size 10M;

    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 30s;
    }

    location / {
        root /var/www/app/dist;
        try_files $uri $uri/ /index.html;
    }
}
```

**上公网前必查 4 个网络/配置开关**：
1. 关闭后端调试模式（如 FastAPI 不带 `--reload`，Flask 禁 `DEBUG=True`）。
2. 数据库与缓存仅监听 `127.0.0.1` 或容器内网桥接网络，防火墙仅放行 `80 / 443 / SSH（限源 IP 或密钥登录）`。
3. 后端响应关闭详细异常堆栈外泄，仅返回规范中文提示与请求 `trace_id`。
4. 备份脚本定时转储数据库文件并做一次“恢复演练”（未验证过恢复的备份不算真备份）。

### 第 20 课 `【进阶精通】` 完整实战演练：用 Vibe Coding 从 0 造一个“可展示全栈作品”

推荐题目——**《个人订阅与账单到期提醒器》**：
1. **写规格**：使用第 5 课生成器输出 `SPEC.md`，含 4 条 `Non-goals` 与安全边界。
2. **定规则**：编写 `AGENTS.md`（技术栈、金额用分计算、XSS/SQL 规范、验证要求）。
3. **切片迭代（4 轮 Commit）**：静态骨架 → 真实 CRUD 持久化 → 月均折算/7 天到期标红/搜索筛选 → 破坏性边界手测与安全审计。
4. **交付上线**：补齐 `README.md`（架构图 + 启动步骤 + 安全设计点）并录一段简洁演示动图（衔接 [求职通关与 AI 作品集](../career-interview-ai-portfolio/求职通关_简历重构与AI时代作品集教程.html)）。

### 第 21 课 `【进阶精通】` 什么时候该“停掉 Vibe”，回归手写与硬核基础

Vibe Coding 放大的永远是工程师原本的判断力。以下 4 类场景须回归扎实的计算机基础或由资深工程师复核：
1. **核心并发、锁与资金一致性**：扣款超卖、分布式锁、事务隔离、接口幂等。
2. **生产性能雪崩**：慢 SQL 执行计划优化、内存泄漏、N+1 查询（详见 [算法思维](../dsa-algorithms-course/数据结构与算法思维_AI时代笔试与精通教程.html) 与 [网络/OS/系统设计](../network-os-sysdesign-course/计算机网络_OS_消息队列与系统设计深入教程.html)）。
3. **法律合规与高敏隐私**：医疗诊断、金融交易、儿童数据与跨境数据传输。
4. **多人长期演进的大型遗留系统**：复杂领域边界变更需先做设计评审而非局部盲改。


以下信号说明该暂停 Vibe，回到脚本/算法/系统基础：连续多轮修一个报错却越来越糟、问题涉及内存安全/并发/分布式一致性、数据迁移不可逆、性能瓶颈无法靠改参数解释、供应链或安全边界不明。此时先冻结改动，写清最小复现、已尝试方案和观测证据，再手画调用时序/状态机或读官方协议。不要用更长的提示词掩盖模型不知道的约束。

回归手写不是永远不用 AI，而是把问题切成可理解的模块：自己先确定不变量、输入边界和验证方法，再让 AI 做脚手架、测试样例或解释陌生 API。时间盒可按一小时或两轮无进展触发，先缩小到最小案例、关闭无关插件、查官方文档；若仍无解，做只读实验而不是继续堆补丁。验收是有可复现根因、最小修复和回归检查，而非“终于碰巧能跑”。错误做法是让 AI 一次重写整个模块、关掉错误日志、或复制不明脚本执行；基础能力用于判断证据，AI 用于扩大试验速度。

### 第 22 课 `【核心必学】` AI 时代的长期竞争力：品味、拆解、验证与交付

写样板代码的边际成本快速下降，以下 4 种能力愈发稀缺：
1. **真问题嗅觉**：识别真实高频痛点，定义最小高价值闭环。
2. **清晰拆解力**：把模糊愿望切分成模块边界、数据契约、Non-goals 与验收指标。
3. **严格验证力**：识破 AI 隐形越权、幻觉包、浮点坑与糟糕抽象。
4. **闭环交付力**：稳定上线、监控报错、收集真实反馈持续迭代。

---


长期竞争力不在“谁提示词更长”，而在四件事：品味能判断方案是否简单、安全、符合用户；拆解能把模糊目标变成可验证接口和行为；验证能设计反例、读日志、测边界并区分相关与因果；交付能把变更、文档、监控和回滚交到团队手里。AI 可以快速生成十种实现，你需要用成本、维护性、平台约束和失败模式筛选，而不是被第一段顺滑的代码带走。

练习时可每周选一个小需求，要求自己做三件事：先写验收与风险清单，再让 AI 生成两个方案，最后用固定样本测量并解释取舍。保留失败记录和修复前后差异，亲自跑一次新环境安装；对关键概念做“能否向新人解释并预测改坏什么”的自测。作品集要显示问题、约束、决策、数据和复盘，而非只有截图。错误做法是把效率等同于复制速度、拒绝所有工具或盲信所有工具；可持续的竞争力是让工具放大你的判断与责任，而不是替代它们。
若无法说清一次变更对安全、成本和维护的影响，就还没有完成交付。

#### Lv1｜零基础最小版

做什么：给 AI 生成的一次代码变更打分，检查是否越过任务范围、携带密钥或缺少验证证据。

最低版本：Python 3.11+。建文件：`python -c "from pathlib import Path; Path('scope_gate.py').write_text('', encoding='utf-8')"`。

```python
import re

change = {
    "requested": ["src/price.py", "tests/test_price.py"],
    "changed": ["src/price.py", "tests/test_price.py"],
    "tests": {"passed": 12, "failed": 0},
    "rollback": "restore commit AAA111",
    "diff": "+ total = max(0, subtotal - coupon)",
}

# 只允许任务白名单内文件，模型顺手改 README 也必须先解释并获得同意
unexpected = set(change["changed"]) - set(change["requested"])
assert not unexpected, f"越界文件：{sorted(unexpected)}"
# 禁止把常见密钥形态带进变更，发现即阻断而非“稍后清理”
secret_pattern = re.compile(r"(?:sk-[A-Za-z0-9_-]{12,}|password\s*=\s*['\"][^'\"]+)")
assert not secret_pattern.search(change["diff"]), "diff 含疑似密钥"
assert change["tests"]["failed"] == 0 and change["tests"]["passed"] >= 1
assert change["rollback"].startswith("restore commit ")

print({
    "gate": "PASS",
    "files": len(change["changed"]),
    "tests": change["tests"]["passed"],
    "rollback": change["rollback"],
})
```

运行：`python scope_gate.py`。预期输出：`{'gate': 'PASS', 'files': 2, 'tests': 12, 'rollback': 'restore commit AAA111'}`。

真实报错：把 `README.md` 也写进 `changed` 会报 `AssertionError: 越界文件：['README.md']`；原因：测试替 AI 扩大了需求边界。修法：恢复需求范围，或先更新任务卡并补一个明确的 README 验收项。

#### Lv2｜进阶升级（正规大厂分层）

```text
feature-delivery/
├── src/features/pricing/{ui,state,api,types}/
├── src/shared/{errors,telemetry,schema}/
├── prompts/{feature_card,review_checklist}/
├── evals/{unit_cases,prompt_regression}/
├── ci/{lint,test,build,rollback_check}/
└── docs/{adr,runbook,change_log}/
```

增量风险算分把“核心逻辑、配置、迁移、文档”赋不同权重；超过阈值强制拆 PR，并自动要求回滚或灰度证据。

```python
WEIGHT = {"src/": 3, "migrations/": 5, "config/": 4, "docs/": 1, "tests/": 1}

def risk_budget(changed: list[str], changed_lines: int) -> dict:
    # 空变更不应产生风险分，避免 CI 把无改动 PR 误判为需要审批
    if not changed:
        return {"score": 0, "requires_split": False}
    # 路径权重集中配置，调整时必须同步评审规则与回滚阈值
    # 按路径类别加权，数据库迁移与核心源码比文档更贵
    score = sum(next((w for p, w in WEIGHT.items() if f.startswith(p)), 2)
                for f in changed)
    score += min(changed_lines // 100, 5)
    # 超过 12 分必须拆分或由负责人审批，阻止巨型补丁一次落地
    return {"score": score, "requires_split": score > 12}

print(risk_budget(["src/price.py", "migrations/001.sql", "tests/test_price.py"], 240))
```

#### Lv3｜准上线加固清单

- 配置与密钥：AI 工具配置、模型令牌不含在仓库；`.env.example` 只写变量名，CI 扫描常见密钥模式。
- 过程可观测：每次 AI 变更记录需求号、提示词版本、模型、diff 摘要、测试耗时与人工评审结论。
- 稳定性：生成任务设置超时、最大轮次与预算；失败保留工作树快照，不无限自动重试或覆盖用户改动。
- 安全：默认建议模式运行；命令白名单、网络与文件权限显式授予，依赖安装先锁定来源并审许可证。
- 交付门禁：CI 至少跑单测、类型检查、安全扫描和构建；数据库迁移必须有备份、灰度与回退脚本。
- 回滚：每个功能独立提交并附 `restore commit` 指令，灰度指标恶化时停止扩量并回到上一稳定版本。

验收：① 人为塞入 `.env` 或越界文件，门禁必须拒绝并显示具体路径；② 同一需求重复生成两次，测试、风险分与回滚命令可追溯。  
简历示例：建立 AI 代码变更门禁，将 40 次功能改造的越界文件拦截率提升至 100%，缺陷回归下降 35%。
## 附录

### 附录 A Vibe Coding 上线前 10 项必查安全与质量清单

| 序号 | 检查项 | 通过标准 |
| :--- | :--- | :--- |
| 1 | 密钥隔离 | 代码、前端 JS、构建产物与 Git 历史均无明文 API Key/密码 |
| 2 | `.gitignore` | 已忽略 `.env`、`node_modules/`、构建缓存与本地数据库 |
| 3 | 防注入 / XSS | SQL 全参数化；用户输入渲染不裸插 `innerHTML` |
| 4 | 越权校验 | 多用户接口均校验 `resource.owner_id == current_user.id` |
| 5 | 依赖真实性 | 所有新增第三方包已在官方源核实拼写、维护与协议 |
| 6 | 四态完整 | 正常 / 空数据 / 加载中 / 错误提示均已妥善处理 |
| 7 | 破坏性手测 | 空值、负数、超长、脚本标签、刷新、连点不崩溃 |
| 8 | 移动端适配 | `375px` 窄屏不横向溢出，按钮点击热区清晰 |
| 9 | 版本存档 | 关键里程碑已 `git commit`，可随时回滚 |
| 10 | 账单与免责 | 调收费 API 已设消费硬上限；涉及医疗/金融/法务已加明确风险提示 |

### 附录 B 10 个即拿即用的 Vibe Coding 高效提示词模板

| 场景 | 可直接复制的指令骨架 |
| :--- | :--- |
| **开新项目** | “先别写代码，先给我：文件清单、数据结构、3 个风险点、最小实现计划，等我确认。” |
| **防乱改范围** | “只修改 `xxx` 文件中的 `yyy` 函数，不要动其他样式、依赖和无关逻辑。” |
| **解释陌生代码** | “请用大白话 + 生活类比逐段解释这段代码做了什么，以及哪一行最容易出 Bug。” |
| **定位报错** | “不要盲改。先结合这段报错堆栈分析最可能的 2 个根因，并告诉我怎么验证。” |
| **安全审查** | “以安全审计视角只读扫描当前代码：重点查硬编码密钥、SQL 注入、XSS、越权和未处理异常。” |
| **补边界测试** | “请针对核心函数写出 5 个边界/异常测试用例（空值、负数、超长、非法格式、重复提交）。” |
| **瘦身重构** | “把超过 300 行的逻辑按职责拆成干净小函数，保持外部行为不变，并列出改动摘要。” |
| **优化 UI** | “去掉多余渐变和装饰，改成高对比度克制极简风格，使用清晰留白与 8px 网格，适配手机竖屏。” |
| **总结交接** | “请输出简短 `HANDOFF.md`：已完成什么、当前卡在哪、下一步是什么，方便开新会话继续。” |
| **上线检查** | “假设这个项目明天要给 100 个真实陌生人使用，列出最可能崩溃或被攻击的 5 个地方。” |

### 附录 C 端到端真实复盘案例：《个人订阅与账单到期提醒器》4 轮演练

1. **第 1 轮（只规划，不动手）**  
   输入：“我要做纯静态离线的《个人订阅与账单到期提醒器》（支持增删改、月/年付换算成月均支出、7 天内到期标红、导出/导入 JSON 备份）。**先别写代码**，给我文件清单、数据结构和 3 个边界坑。”  
   验收：确认数据结构含 `cycle`、`nextBillDate`、`priceCents`（整数分）、提醒阈值，且无多余后端/登录框架。
2. **第 2 轮（最小闭环）**  
   输入：“按上面方案在 `sub-tracker/index.html` 实现最小可用版（含空态提示、浅深色切换、移动端适配）。数据存 `localStorage`，渲染订阅名一律用 `textContent` 防 XSS。”  
   验收：添加 3 条 → 刷新仍在 → 删除最后一条显示空态 → `git commit -m "feat: mvp tracker"`。
3. **第 3 轮（破坏性手测抓 Bug）**  
   实测输入：价格 `-10`、日期留空、订阅名 `<img src=x onerror=alert(1)>`、`2026-01-31` 续费下个月。  
   发现问题：负数拉低总支出、日期溢出成 `3/3`。发指令：“只修价格校验（必须 > 0）和月底加月日期截断逻辑，不改布局样式。” → 验证后 `git commit -m "fix: validation and date overflow"`。
4. **第 4 轮（上线前体检与交付）**  
   输入：“请只读审查 `index.html` 的 XSS、JSON 导入损坏文件异常与 `375px` 宽度溢出风险，并补充简洁 `README.md`。”  
   验收：故意导入损坏 `.json` 文件弹出友好中文提示而非白屏 → 推送至 GitHub Pages 完成发布。

### 附录 D 常见报错速查表

| 现象 / 报错 | 最常见原因 | 排查与修复动作 |
| :--- | :--- | :--- |
| `CORS policy blocked` | 浏览器前端直连不同域名/端口后端 | 开发期配同源代理或白名单 CORS（跨域资源共享）；禁止无限制 `*` 带凭据 |
| `401 Unauthorized / 403 Forbidden` | Token 过期、未附请求头或归属校验拦截 | 打开 DevTools Network 核对 `Authorization` 头与用户 ID |
| `Cannot read properties of undefined` | 接口返回空/报错结构未判空 | 在访问深层字段前加可选链与明确空态/错误态分支 |
| `ModuleNotFoundError / Cannot find module` | 依赖未装进当前虚拟环境或 AI 编造了幻觉包名 | 核对激活的 `.venv` / `node_modules`，去官方源确认包名 |
| `0.1 + 0.2 === 0.30000000000000004` | 直接用二进制浮点数算钱 | 统一转为整数“分”或 `Decimal` 存储与计算 |

#### R3 定向补强 · vibe-coding-course

##### 反适用边界：什么时候不要用
需求只是在内部演示一天的原型，可以快速生成页面；涉及真实支付、患者数据、生产权限或长期维护的软件，不能以“能运行”代替边界与代码审查，改用逐模块实现和可审计验收。模型生成的依赖、安装脚本与许可证需要可控来源，不能盲目运行；改密码、密钥和备份必须在独立权限系统操作，不能交给编辑器代理自动写。已有项目只改文案时改用确定性搜索替换，避免大模型重构一片文件。

##### 学习方法：让每次生成都可证伪
先写用户故事与五条失败样例，再让工具生成最小改动；随即阅读完整 diff，解释数据流和每处外部调用。假学习是不断追加“修一下”直到画面看似正常，却没有复现原故障；正确循环是保存失败输入、最小化复现、明确验收，再手工检查安全与资源释放。每个小功能都从干净检出重建一次，证明文件没有靠临时残留才成功。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. 高效出真产品的固定节奏：**1 页纸需求规格（含 Non-goals 与验收标准）→ 最小可跑 MVP → 亲手走完主链路 → 每通一刀立刻 `git commit` 存档。**
2. 安全底线 4 条：**① API Key 禁入前端 JS 与 Git；② 后端查库校验登录与数据归属；③ SQL 参数化 + `textContent` 防注入与 XSS；④ 禁止在生产数据上让 AI 一键运行未经审查脚本。**
3. 同一 Bug 连续打补丁超过 3 次仍未好：停止继续堆代码，回滚上一版存档，带着完整报错原文开新会话先定位根因。

### 二、常见事故复盘与排查顺序
> **典型事故**：全靠自然语言快冲出炫酷页面，却漏掉后端鉴权、密钥硬编码进仓库、数据库端口暴露公网，改 1 个 Bug 引发 3 个回归。
> **排查顺序**：① 立刻停加新功能，`git commit` 锁定当前可用快照（泄露密钥马上吊销轮换）；② 按「密钥 / 鉴权与越权 / 注入与 XSS / 异常处理」逐项审计；③ 把膨胀模块拆成小而可测的函数并补边界用例。

### 三、随身工具箱与老手组合口诀
- **Git / GitHub**：每个里程碑一个可回滚节点
- **浏览器 DevTools（Console / Network）**：抓真实报错堆栈与请求载荷贴给 AI
- **Cloudflare Pages / Vercel / Docker + Nginx**：静态原型低成本上线；全栈服务做好端口隔离与 HTTPS

> **组合用法口诀**：先写 1 页纸最小需求规格书（含边界与禁项）→ 每实现一个可见闭环立刻跑通并 commit → 上线前做一遍普通用户视角 + 攻击者视角双走查。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`XSS`** | Cross-Site Scripting | 跨站脚本攻击：往网页塞恶意 JS 偷凭证或冒充操作 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`CLI`** | Command Line Interface | 命令行界面：在黑框/终端里敲指令操作电脑或工具 |
| **`MVP`** | Minimum Viable Product | 最小可行产品：花最少成本先做出核心能用版本去验证 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
| **`HTTPS`** | HTTP Secure | 加了 TLS 锁的加密网页协议，防窃听防篡改 |
| **`CORS`** | Cross-Origin Resource Sharing | 浏览器同源安全放行规则，前后端不同域名常报它 |
| **`WebSocket`** | WebSocket | 一次握手后双方随时互相发消息的双向长连接 |
| **`SaaS`** | Software as a Service | 软件即服务：按月/年订阅的云端软件 |
| **`SSO`** | Single Sign-On | 单点登录：公司内登一次，全部内部系统免重复输密码 |
| **`SSH`** | Secure Shell | 加密远程登录协议，运维安全连进 Linux 服务器敲命令 |
| **`MCP`** | Model Context Protocol | 让 AI Agent 统一连接外部工具与数据的开放协议 |
| **`HMAC`** | Hash-based Message Authentication Code | 带共享密钥的消息防篡改签名 |


### 精通级毕业验收项目与交付标准（Vibe Coding 实战：从原型到安全上线）

- **综合实战任务**：搭建一个带固定评测集、失败案例集与成本上限记录的 AI 应用/工作流原型。核心检验术语：`XSS`、`API`、`CLI`、`MVP`。
- **安全与边界红线**：API Key 绝不入库，外发敏感资料前先脱敏并标注 AI 生成。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 每次改提示词或知识库都能对比准确率、延迟与单次 Token 成本 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 只测 2 个满意提问就宣布上线，无防幻觉兜底与输入输出校验 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |

## 专题精修：Vibe Coding 与规范驱动的关键判据与可复现验收

### 现行基线

- 把 AI 原型方法与 SDD、版本控制、自动验证结合；生产基线以可测试、可回滚和最小权限为准。

### 版本与高风险纠偏

- Vibe Coding 不等于不验证；每个 AI 改动必须有 Given/When/Then、可重复检查与 Git 小步存档。
- 多 Agent 采用 Leader-Worker、Pipeline 或 Peer-to-Peer 时都要写清接口、互斥写范围和汇总责任，不能让多个代理无协调改同一文件。
- SDD 产物至少包含 PRD.md、用户故事、Given/When/Then、SPEC.md、质量规范和 specs/ 目录；模糊目标不得直接生成生产系统。
- 生产前核对 SQL 注入、IDOR 越权、硬编码密钥与 Slopsquatting 幻觉包，依赖必须来自官方注册表并核验用途和许可证。
- AI 原型进入生产必须通过 Git 存档、Lint/TypeCheck/单测、监控与回滚，原型探索边界不能默默变成生产承诺。

### 易混概念对照

| 易混概念 A | 易混概念 B | 核心区别 | 实战取舍 |
| :--- | :--- | :--- | :--- |
| PRD | SPEC | PRD 说明用户问题与行为验收，SPEC 固化实现边界、接口和质量约束 | 只写 PRD 容易留下技术歧义 |
| 原型 | 生产 | 原型允许快速试错，生产要求安全、可观测、可回滚 | 切换前必须补齐工程门禁 |

### 术语核对

| 术语 | 英文全称 | 工程含义 |
| :--- | :--- | :--- |
| Vibe Coding | intent-led AI-assisted coding | 用自然语言意图驱动生成，但必须用证据验收 |
| SDD | Spec-Driven Development | 先写 PRD/SPEC/验收再让 AI 实现 |
| MECE | Mutually Exclusive Collectively Exhaustive | 任务拆分不重不漏 |
| Given/When/Then | behavior scenario syntax | 给定前提、触发动作、预期结果 |
| Slopsquatting | AI hallucinated package attack | 幻觉包名被恶意注册的风险 |
| Plan-Act-Observe-Reflect | agent control loop | 计划、执行、观察、反思的闭环 |

### 结构、内存与执行链图解

#### Agent 协作模式

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Agent 协作模式                                                                 │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] Leader 分派目标与边界                                                   │
│                                       ▼                                        │
│ [处理] Worker 在隔离任务中实现                                                 │
│                                       ▼                                        │
│ [处理] 流水线按产物逐段交接                                                    │
│                                       ▼                                        │
│ [输出] Peer 互审后汇总到验收                                                   │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 控制闭环

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 控制闭环                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] Plan 写步骤和成功判据                                                   │
│                                       ▼                                        │
│ [处理] Act 只执行当前小步                                                      │
│                                       ▼                                        │
│ [处理] Observe 收集测试与日志                                                  │
│                                       ▼                                        │
│ [输出] Reflect 修订计划或停止                                                  │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### SDD 流水线

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ SDD 流水线                                                                     │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 模糊想法写 PRD 用户故事                                                 │
│                                       ▼                                        │
│ [处理] Given/When/Then 定义行为                                                │
│                                       ▼                                        │
│ [处理] SPEC 固化接口与约束                                                     │
│                                       ▼                                        │
│ [输出] specs/ 作为实现上下文                                                   │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### MECE 拆解

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ MECE 拆解                                                                      │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 按用户旅程划分互斥模块                                                  │
│                                       ▼                                        │
│ [处理] 补齐错误与边界分支                                                      │
│                                       ▼                                        │
│ [处理] 每项映射验收证据                                                        │
│                                       ▼                                        │
│ [输出] 集成后检查整体覆盖                                                      │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 生产防线

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 生产防线                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 漏洞清单扫描                                                            │
│                                       ▼                                        │
│ [处理] 依赖包真实性核验                                                        │
│                                       ▼                                        │
│ [处理] Git 小步存档                                                            │
│                                       ▼                                        │
│ [输出] Lint/TypeCheck/测试门禁                                                 │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 上线切换

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 上线切换                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 探索原型标记非生产                                                      │
│                                       ▼                                        │
│ [处理] 补威胁建模和监控                                                        │
│                                       ▼                                        │
│ [处理] 隔离密钥与最小权限                                                      │
│                                       ▼                                        │
│ [输出] 灰度发布并保留回滚                                                      │
└────────────────────────────────────────────────────────────────────────────────┘
```

### 真实报错与修复

- **ModuleNotFoundError after AI install**：核对官方包名、来源与版本，删除疑似幻觉依赖并恢复锁定文件。
- **Tests pass but authorization bypass exists**：补充负向权限用例与威胁模型，不能只以 happy path 通过作为验收。

> [!WARNING]
> **安全与合规边界**：不把真实密钥、客户数据和未授权源码输入外部模型；生产改动保留审批、最小权限、依赖核验、监控与回滚。
