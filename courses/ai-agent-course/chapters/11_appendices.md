## 附录：速查表、术语字典、扩展词条与打卡计划

> 这部分**不是新加的负担课**，而是你写代码、查词、排错和制定学习节奏时随时翻的“工具箱”。建议把 HTML 版加到浏览器书签，卡壳时直接用左侧搜索框搜报错关键词或术语。

### 附录 A：一页速查表与 32 个高频英文报错翻译卡

> **一句话记住它**：命令和报错不用死背，把这张表当成贴在显示器边的便利贴。

#### 1. Windows（PowerShell）/ macOS（zsh）/ Linux（bash）常用命令对照

| 你想干什么 | Windows PowerShell | macOS（zsh） | Linux（Ubuntu / Debian bash） |
|---|---|---|---|
| 安装 Python（3.12） | `winget install Python.Python.3.12`（或官网勾选 `Add to PATH`） | `brew install python@3.12` | `sudo apt install -y python3 python3-venv python3-pip` |
| 看 Python 版本 | `python --version` | `python3 --version` | `python3 --version` |
| 看当前在哪个文件夹 | `pwd` | `pwd` | `pwd` |
| 列出文件（含隐藏） | `ls -Force` | `ls -la` | `ls -la` |
| 进子目录 / 退上一层 | `cd labs` / `cd ..` | `cd labs` / `cd ..` | `cd labs` / `cd ..` |
| 新建文件夹 | `mkdir demo` | `mkdir demo` | `mkdir demo` |
| 复制文件（如 `.env`） | `Copy-Item .env.example .env` | `cp .env.example .env` | `cp .env.example .env` |
| 创建 Python 虚拟环境 | `python -m venv .venv` | `python3 -m venv .venv` | `python3 -m venv .venv` |
| 激活虚拟环境 | `.\.venv\Scripts\Activate.ps1` | `source .venv/bin/activate` | `source .venv/bin/activate` |
| 临时设置环境变量 | `$env:LLM_API_KEY="sk-..."` | `export LLM_API_KEY="sk-..."` | `export LLM_API_KEY="sk-..."` |
| 看末尾日志并实时滚动 | `Get-Content app.log -Tail 50 -Wait` | `tail -n 50 -f app.log` | `tail -n 50 -f app.log` |
| 搜索文件里的 `ERROR` | `Select-String "ERROR" app.log` | `grep -n "ERROR" app.log` | `grep -n "ERROR" app.log` |
| 查谁占了 8000 端口 | `Get-NetTCPConnection -LocalPort 8000` | `lsof -i :8000` | `ss -tulpn \| grep 8000` |
| 终止卡住的命令 | `Ctrl + C` | `Ctrl + C` | `Ctrl + C` |

#### 2. Git / SQL / Docker / pytest 高频速查

| 场景 | 常用命令（直接抄） | 大白话说明 |
|---|---|---|
| Git 看改动状态 | `git status` / `git diff` | 哪些文件改了、具体改了哪几行 |
| Git 存档并推送 | `git add .` → `git commit -m "说明"` → `git push` | 拍快照并上传到 GitHub |
| Git 开新分支 | `git checkout -b feat/rag` | 在平行世界改功能，不弄坏主线 |
| Git 看历史 | `git log --oneline -n 10` | 看最近 10 次存档记录 |
| SQL 查与统计 | `SELECT dept, COUNT(*) FROM users GROUP BY dept;` | 按部门统计人数 |
| SQL 联表 | `SELECT * FROM a JOIN b ON a.id = b.a_id;` | 把两张有共同编号的表拼一起 |
| SQL 看慢查询 | `EXPLAIN ANALYZE SELECT ...;` | 看数据库到底有没有用上索引 |
| Docker 启动全家桶 | `docker compose up -d --build` | 后台重新打包并启动服务 |
| Docker 看日志 | `docker compose logs -f api` | 实时查看 `api` 容器输出 |
| pytest 跑测试 | `pytest -q` / `pytest -k weather -v` | 快速跑全部 / 只跑名字含 `weather` 的测试 |
| ruff 检查与格式化 | `ruff check .` / `ruff format .` | 抓低级错 + 一键统一排版 |

#### 3. 32 个新手最高频英文报错翻译卡

| # | 你看到的报错关键词 | 人话翻译 | 第一步怎么修 |
|---|---|---|---|
| 1 | `SyntaxError: invalid syntax` | 语法写错了（像标点打错） | 重点看报错行**和它的上一行**：是否漏了冒号 `:`、括号或引号 |
| 2 | `IndentationError` | 缩进没对齐 | Python 靠空格分代码块，统一用 4 个空格，别混用 Tab |
| 3 | `NameError: name 'x' is not defined` | 叫了一个没定义过的名字 | 检查拼写、大小写，或者变量是不是写在后面/函数里面了 |
| 4 | `ModuleNotFoundError: No module named '...'` | 没装这个包，或用错了 Python | 确认已激活 `.venv`，再运行 `pip install 包名` |
| 5 | `ImportError: cannot import name ...` | 包里有东西找不到或名字变了 | 检查文件名是否与官方包撞名（比如自己建了 `openai.py`），核对版本 |
| 6 | `TypeError: ... takes X positional arguments` | 函数传参个数不对 | 对照函数定义检查多传/少传了参数 |
| 7 | `TypeError: 'NoneType' object is not ...` | 你以为有东西，其实是空的 `None` | 往上查哪一步函数忘了 `return` 或没找到数据 |
| 8 | `TypeError: unsupported operand type(s)` | 不同类型乱相加（如数字加文字） | 先用 `int()` / `float()` / `str()` 转成同一种类型 |
| 9 | `ValueError: invalid literal for int()` | 想把非数字文字转整数 | 比如 `int("12.5")` 或 `int("abc")`，先清洗或改用 `float()` |
| 10 | `KeyError: 'city'` | 字典里没有 `'city'` 这个键 | 改用 `d.get("city", "默认值")`，并打印 `d.keys()` 看真实键名 |
| 11 | `IndexError: list index out of range` | 列表下标越界（一共 3 个却取第 5 个） | 先判断 `if len(items) > idx:`，记住编号从 `0` 开始 |
| 12 | `AttributeError: ... has no attribute ...` | 这个对象没有你叫的那个方法/字段 | 先 `print(type(obj))` 看它到底是什么类型 |
| 13 | `ZeroDivisionError` | 除数是 `0` | 计算前加 `if total == 0: return 0` |
| 14 | `FileNotFoundError` | 找不到文件 | 用 `pwd` 看当前目录，改用 `pathlib.Path(__file__).resolve().parent` 拼路径 |
| 15 | `UnicodeDecodeError: 'gbk' codec` | Windows 默认用 GBK 读了 UTF-8 文件 | 打开文件永远加上 `encoding="utf-8"` |
| 16 | `PermissionError` | 没权限或文件正被 Excel 占着 | 先关掉正在打开该文件的软件，或换到有权限的目录 |
| 17 | `JSONDecodeError` | 这段文字不是合法 JSON | 打印原文！常见原因：AI 多写了说明文字、用了单引号或末尾多逗号 |
| 18 | `pydantic.ValidationError` | 数据格式不符合 Pydantic 规则 | 看报错提示具体哪个字段缺失或类型不对 |
| 19 | `RecursionError` | 自己调自己陷入死循环 | 检查递归终止条件，或 Agent 循环是否漏了 `max_steps` |
| 20 | `TimeoutError` / `ReadTimeout` | 对方太慢、超时断开了 | 调大超时参数、检查网络代理，并加有限次指数退避重试 |
| 21 | `ConnectionError` / `ConnectError` | 压根没连上目标地址 | 核对 `base_url` 拼写、端口是否启动、本地是否断网/代理冲突 |
| 22 | `HTTP 400 Bad Request` | 请求格式或参数写错了 | 核对模型名、消息角色顺序、工具 JSON Schema 字段 |
| 23 | `HTTP 401 Unauthorized` | 身份密钥无效或没传 | 检查 `LLM_API_KEY` 环境变量是否真的加载、有无多余空格 |
| 24 | `HTTP 403 Forbidden` | 你是谁我知道，但没权限访问 | 检查账号权限、额度状态、IP 白名单或 RBAC 角色 |
| 25 | `HTTP 404 Not Found` | 网址路径或模型名不存在 | 核对 `base_url` 是否多/少了 `/v1`，模型名是否拼错 |
| 26 | `HTTP 429 Too Many Requests` | 请求太快或余额/额度限流了 | 加退避重试、降低并发数，或检查账单余额与速率限制 |
| 27 | `HTTP 500 / 502 / 503` | 对方服务器暂时炸了或维护 | 先等几秒重试，必要时自动切备用模型/兜底提示 |
| 28 | `CORS policy`（浏览器报错） | 前端网页和后端不在同一个域名/端口 | 在 FastAPI 正确配置 `CORSMiddleware`，仅放行自家前端域名 |
| 29 | `PSSecurityException`（PowerShell） | Windows 禁止运行激活脚本 | 在当前窗口运行 `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`（或直接用 `.venv\Scripts\python.exe`） |
| 30 | `port is already in use` | 8000 端口已被旧程序占着 | 关掉旧终端进程（macOS `lsof -i :8000` / Linux `ss -tulpn \| grep 8000`），或换端口 `--port 8001` |
| 31 | `ensurepip is not available`（Linux） | Ubuntu / Debian 没装 venv 组件 | 运行 `sudo apt install -y python3-venv`，删掉半成品 `.venv` 后重建 |
| 32 | `externally-managed-environment`（macOS / Linux） | 系统禁止直接往全局 Python 装包 | 别加 `--break-system-packages`！先创建并激活 `.venv` 再 `pip install` |

---

### 附录 B：全书高频名词统一术语表（分类速查）

> **一句话记住它**：遇到不熟的英文词，先看大白话，再顺着课号跳回正文细看。

#### 1. 编程、网络与数据库

| 术语 | 大白话一句话 | 对应课次 |
|---|---|---|
| **venv（虚拟环境）** | 每个项目独立的 Python “小房间”，防包版本打架 | 第 2 课 |
| **JSON** | 软件之间通用的“统一表格纸条”格式 | 第 10 课 |
| **HTTP / REST API** | 网页和软件互相发请求、拿数据的标准通信规矩 | 第 10 课 |
| **SSE（Server-Sent Events）** | 服务器顺着一条连接“一点一点往外推字”的流式协议 | 第 11、48 课 |
| **WebSocket** | 双方随时都能互相发消息的“对讲机”长连接 | 第 11 课 |
| **async / await（协程）** | 等待网络返回时先去干别的活，不傻站着 | 第 14 课 |
| **pytest / Mock** | 自动测试工具 / “假道具”，测试时不真发邮件或扣钱 | 第 15 课 |
| **SQL / JOIN / 索引 / 事务** | 查表语言 / 拼表 / 查书目录 / 要么全成要么全撤 | 第 17–18 课 |
| **ORM / Migration（Alembic）** | 用 Python 对象操作数据库表 / 给表结构做“版本升级” | 第 19 课 |
| **Pydantic / Schema** | 给数据定字段规格并自动校验“填没填对” | 第 8、23 课 |
| **JWT / OAuth 2.0 / RBAC** | 登录通行证 / 第三方授权协议 / 按角色分权限 | 第 49 课 |
| **Webhook** | 别人系统发生事了，主动敲你的接口通知你 | 第 50 课 |
| **幂等性（Idempotency）** | 同一个请求不小心来两遍，业务结果也只生效一次 | 第 50 课 |
| **CI/CD（GitHub Actions）** | 一提交代码就自动测试、打包、上线的流水线 | 第 58 课 |
| **Docker / Container** | 打包代码和运行环境的“集装箱”，换电脑照样跑 | 第 58 课 |

#### 2. 大模型与 Agent 核心

| 术语 | 大白话一句话 | 对应课次 |
|---|---|---|
| **LLM（大语言模型）** | 读文字吐文字的“超级大脑” | 第 1、20 课 |
| **Token** | 模型切分文字的最小字块，用来算上下文长度和账单 | 第 20 课 |
| **Temperature（温度）** | 控制回答稳重（低）还是发散有创意（高）的旋钮 | 第 20 课 |
| **Hallucination（幻觉）** | 模型一本正经地编造不存在的事实或引用 | 第 20 课 |
| **Prompt / System Prompt** | 发给模型的指令 / 提前写好的“岗位说明书” | 第 22 课 |
| **Few-shot（少样本示例）** | 在提示词里放 2–3 个标准问答例子给模型照着抄 | 第 22 课 |
| **Context Engineering** | 精心安排 AI 书桌上放哪些资料、怎么压缩和省钱 | 第 24 课 |
| **Tool / Function Calling** | 模型提出“帮我调用某工具和参数”，由你的程序执行 | 第 26 课 |
| **ReAct 循环** | 想一步 → 做一步 → 看结果 → 再想，直到能答 | 第 27 课 |
| **短期 / 长期 / 情景记忆** | 当前聊天 / 跨天偏好事实 / 过去做过的经历记录 | 第 28 课 |
| **Plan-and-Execute / Reflection** | 先列计划再逐项执行 / 做完自己挑毛病再改一版 | 第 29 课 |
| **Workflow vs Agent** | 提前画死的固定流程图 vs 让模型自主决定下一步 | 第 38 课 |
| **MCP（Model Context Protocol）** | 给 AI 工具定的“通用 USB 接口”协议 | 第 41 课 |
| **LangGraph / Checkpointer** | 把 Agent 写成有状态流程图 / 自动存档断点续跑 | 第 42–43 课 |
| **HITL（Human-in-the-Loop）** | 发邮件、退款、删库前暂停，等人点“同意” | 第 43 课 |
| **Multi-Agent（多智能体）** | 多个各司其职的 Agent 分工协作（注意别过度使用） | 第 44 课 |
| **Skills / Sandbox（沙盒）** | 按需加载的操作手册 / 隔离防炸机的代码运行小黑屋 | 第 45 课 |
| **VLM / ASR / TTS** | 看懂图片的模型 / 语音转文字 / 文字转语音 | 第 46 课 |

#### 3. RAG、评估、安全与模型进阶

| 术语 | 大白话一句话 | 对应课次 |
|---|---|---|
| **RAG（检索增强生成）** | 让 AI 开卷考试：先查自家资料再照着回答 | 第 32 课 |
| **Embedding（向量化）** | 把文字变成数字坐标，意思像的挨得近 | 第 32 课 |
| **Chunking / Overlap** | 把长文档切成小卡片 / 相邻卡片留一点重叠防腰斩 | 第 33 课 |
| **pgvector / Qdrant** | 专门高效搜索数字坐标的向量数据库方案 | 第 34 课 |
| **BM25 + 混合检索 / RRF** | 关键词搜 + 语义搜双保险，并用排名融合打分 | 第 35 课 |
| **Rerank（重排）** | 先粗选 20 段，再用更精细模型挑出最准的 5 段 | 第 35 课 |
| **ACL（访问控制列表）** | 检索前硬过滤权限，防员工搜出别人的机密 | 第 36 课 |
| **Recall / Faithfulness** | 资料有没有翻全（召回率）/ 有没有照着答没瞎编（忠实度） | 第 37 课 |
| **Tracing / Trace ID** | Agent 的“行车记录仪” / 串联一次请求全部日志的编号 | 第 52 课 |
| **Eval / LLM-as-a-Judge** | 用题库自动考试打分 / 让裁判模型按评分表打分 | 第 53 课 |
| **Prompt Injection（提示词注入）** | 混在输入里的恶意假指令，诱导 AI 越权或泄密 | 第 55 课 |
| **PII 脱敏 / PIPL** | 隐藏手机号、身份证等隐私 / 个人信息保护法合规 | 第 55 课 |
| **TTFT（首字延迟）** | 用户发问到看见第一个字蹦出来等多久 | 第 57 课 |
| **缓存穿透 / 击穿 / 雪崩** | 查不存在数据 / 热点刚过期 / 大批缓存同时失效 | 第 56 课 |
| **SFT / LoRA / DPO / GRPO** | 监督微调 / 低成本插件微调 / 偏好对齐 / 强化学习优化 | 第 62 课 |
| **vLLM / 量化（Quantization）** | 高并发开源模型推理引擎 / 把参数压瘦省显存 | 第 63 课 |

---

### 附录 C：面试偶尔会追问的 4 个扩展词条

> **一句话记住它**：下面这 4 个词不用单独开课，面试时能用 3 句话讲清“是什么、什么时候用、和主线怎么配合”就非常加分。

#### 1. `uv`：现代 Python 包与环境管理神器
- **大白话**：以前建项目要用 `python -m venv` + `pip install` + `requirements.txt`，速度偏慢、不同电脑装出来的版本有时不一致。`uv` 是一个超快的新一代工具，把“装 Python、建虚拟环境、装包、锁版本（`uv.lock`）”打包成一条命令。
- **常见命令速览**：

```bash
uv init my-agent          # 新建项目（自动生成 pyproject.toml）
uv add openai pydantic    # 安装依赖并写进锁文件
uv sync                   # 在另一台电脑一键复原一模一样的环境
uv run pytest             # 不用手动激活环境，直接用项目环境跑测试
```
- **记住一句话**：学会了 `pip + venv` 再看 `uv` 一眼就会；本教程 `labs/` 里同时给了 `requirements.txt` 和 `pyproject.toml`，两种工具都能用。

#### 2. A2A（Agent-to-Agent 协议）
- **大白话**：面试官问完 MCP，经常顺嘴追问：“那两家不同团队、不同语言写的 Agent 怎么互相派活？”
  - **MCP** = **Agent 连工具**（像给员工插上键盘、鼠标、U 盘）。
  - **A2A** = **Agent 连 Agent**（像公司 A 的客服主管给公司 B 的物流专员发协作工单）。
- **核心直觉**：A2A 现由 **Linux 基金会旗下 AAIF** 托管，已发布 **v1.0 稳定版**（基于 HTTP / JSON-RPC / SSE / gRPC 等通用 Web 标准）。每个对外协作的 Agent 公开一张“名片（Agent Card）”，写清自己擅长什么、接受什么任务、怎么鉴权；对方通过标准任务接口提交请求、看状态、拿结果，不用互相偷看对方内部代码。
- **什么时候别用**：如果只是同一个项目里的 2 个模块（比如“搜索函数 + 总结函数”），普通函数调用或 LangGraph 子图就够了，**别为了赶时髦上 A2A**。

#### 3. LiteLLM（多厂商模型统一网关思路）
- **大白话**：老板今天说用 DeepSeek 便宜，明天客户要求换通义千问，后天某接口突然挂了要自动切备用模型。**统一网关**就像一个“万能电源转接头”：业务代码永远只对接一套统一格式，背后按配置切换不同厂商、统一算钱、统一限流和失败切换（Fallback）。
- **面试加分回答**：哪怕小项目没部署独立的 LiteLLM 网关，你也可以像第 9 课学的“适配器模式”那样，在代码里封装一层 `LLMClient`，把模型名、超时、重试、备用切换和 Token 账单收口到一个地方——**核心是把业务和模型厂商解耦**。

#### 4. GraphRAG 与线上监控三件套（Prometheus / Grafana / Sentry）
- **GraphRAG（知识图谱增强检索）**：普通 RAG 是把文档切成孤立卡片找最像的段落，遇到“**谁通过哪家公司间接投资了 B 项目，并总结共同风险？**”这种跨很多文档串关系的全局/多跳问题会漏线索。GraphRAG 先把人物、公司、事件和关系抽成一张关系网（图谱），再结合向量检索回答。**代价很贵**（建图谱要花大量 Token 和维护成本），所以**90% 的普通制度问答先用混合检索 + Rerank，真遇到强关系推理再考虑 GraphRAG**。
- **监控三件套名字混个脸熟**：
  - **Prometheus**：定时收集数字指标（每秒请求数、报错率、接口耗时）的“数据表收集员”。
  - **Grafana**：把 Prometheus 的数字画成折线图大屏和发报警的“仪表盘”。
  - **Sentry**：一旦代码抛出未捕获异常，自动抓下完整报错堆栈并通知开发者的“黑匣子报警器”。
  - 与 **Langfuse** 分工：前三者管**传统服务健康**（CPU、内存、500 报错）；Langfuse 管 **AI 业务过程**（Prompt、工具入参出参、Token 成本、Eval 分数）。

---

### 附录 D：零基础 36 周打卡学习计划表（每天约 2 小时）

> **一句话记住它**：按表推进，第 28 周就能开始试投练手，**千万别等到第 36 周才第一次打开招聘软件**。

| 周次 | 学习课程 | 本周核心产出（做出来才算过关） |
|---|---|---|
| **第 1–2 周** | 第 1–4 课 | 装好 VS Code + Python + `.venv`，跑通 `labs/01_hello_python.py` |
| **第 3–4 周** | 第 5–9 课 | 写完 CSV 记账脚本，上传第一个 GitHub 仓库（确认无密钥泄露） |
| **第 5–6 周** | 第 10–13 课 | 用 `httpx` 调公开 API，熟悉 Linux 常用命令，分清进程/线程/协程 |
| **第 7–8 周** | 第 14–16 课 | 跑通并发请求与重试、`pytest` 假工具测试，手画 6 种数据结构 |
| **第 9–10 周** | 第 17–19 课 | 用 SQL 写完 10 道统计/JOIN 查询，用 Pandas 汇总示例账单 |
| **第 11–12 周** | 第 20–23 课 | 接通至少 1 个模型 API，做出稳定的 Pydantic 结构化提取小工具 |
| **第 13–14 周** | 第 24–25 课 | 完成“邮件信息提取与 Token 账单估算器”阶段实战 |
| **第 15–17 周** | 第 26–29 课 | 不靠框架手写出带 3 个工具、步数保护和简单记忆的原生 ReAct 循环 |
| **第 18 周** | 第 30–31 课 | 跑通并扩展 `labs/04_mini_assistant`，写出 1 页极简 PRD |
| **第 19–21 周** | 第 32–34 课 | 跑通 `labs/03_rag_cosine_chunk.py`，再用 `pgvector` 或 Qdrant 建库 |
| **第 22–23 周** | 第 35–37 课 | 加入混合检索 + 权限硬过滤，建 20 条黄金题测 Recall 与忠实度 |
| **第 24–26 周** | 第 38、41–43 课 | 写出 1 个 MCP Server + 带 HITL 人工审批的 LangGraph 流程 *(实施/产品线可重点加第 39–40 课)* |
| **第 27–28 周** | 第 48–51 课 | 用 FastAPI + 简单前端做出能流式打字、带出处和赞踩的界面 *(开始尝试联系朋友/小店做试点)* |
| **第 29–30 周** | 第 52–56 课 | 接入链路日志/Tracing、自动 Eval 回归、脱敏与模型路由降本 |
| **第 31–32 周** | 第 58–59、64 课 | 用 Docker + GitHub Actions 真上线**毕业项目 1**（此时即可开始投递第一批简历练面试！） |
| **第 33–34 周** | 第 65–67 课 | 做出**毕业项目 2**（按兴趣选加第 44–47 课），刷熟 25–30 道高频基础算法题 |
| **第 35–36 周** | 第 68–72 课 | 打磨 GitHub README + 90 秒视频 + 量化简历，模拟面试 3 轮，密集投递与复盘 |

> **选修安排**：第 60–63 课（数学/PyTorch/Transformer/微调/本地部署）建议在拿到面试机会或入职后，再按需挑着学；若你明确想冲 AI 实施 / 低代码 / 产品岗，可在第 18 周后直接优先冲第 32–40、53、55、68–71 课，把周期压缩到 **10–14 周**。

---

### 附录 E：配套 `labs/` 练习文件夹使用说明

为了让你不用再怕“复制粘贴代码缩进乱了”，本教程同目录下已经附带了一个**开箱即跑、默认零 API 花费**的练习文件夹 `labs/`：

```text
ai-agent-course/
├── AI_Agent_零基础到就业全套教程.html   # 离线交互式电子书（双击即看）
├── AI_Agent_零基础到就业全套教程.md     # 单文件 Markdown 完整教材
├── build_course.py                      # 合并生成脚本
├── chapters/                            # 分章源稿（00–11）
└── labs/                                # 可直接运行的配套练习包
    ├── README.md                        # 练习包中文指引
    ├── .env.example                     # 环境变量模板（复制成 .env 后再填密钥）
    ├── .gitignore                       # 保护 .env / .venv / *.db 不传上 GitHub
    ├── requirements.txt                 # pip 依赖清单（分阶段标注）
    ├── pyproject.toml                   # uv / ruff / pytest 现代配置
    ├── data/
    │   ├── sample_expenses.csv          # 示例账单数据
    │   ├── sample_kb.txt                # 示例公司制度知识库
    │   └── eval_golden.jsonl            # 示例 10 条 Eval 黄金测试集
    ├── 01_hello_python.py               # 第 3–5 课：变量/循环/函数/报错处理
    ├── 02_json_and_csv.py               # 第 6、10 课：读 CSV 汇总并生成 JSON
    ├── 03_rag_cosine_chunk.py           # 第 32–33 课：零依赖切块 + 相似度检索
    └── 04_mini_assistant/               # 第 31 课：个人天气与记账小助理（离线可跑）
        ├── assistant.py
        └── test_assistant.py
```

**三平台跑起来（不需要任何 API Key）：**

*Windows（PowerShell）：*

```powershell
cd "C:\Users\11154\.gemini\antigravity\scratch\ai-agent-course\labs"
python 01_hello_python.py
python 02_json_and_csv.py
python 03_rag_cosine_chunk.py
python 04_mini_assistant/test_assistant.py
```

*macOS（zsh）与 Linux（bash）（若已把文件夹拷到 `~/ai-agent-course`）：*

```bash
cd ~/ai-agent-course/labs
python3 01_hello_python.py
python3 02_json_and_csv.py
python3 03_rag_cosine_chunk.py
python3 04_mini_assistant/test_assistant.py
```

> **安全提醒**：以后真正接大模型 API 时，把 `.env.example` 复制一份改名为 `.env` 再填密钥，并立刻在平台后台设置**每月消费上限报警**。`.gitignore` 已经帮你挡住 `.env`，上传 GitHub 前再跑一遍 `git status` 确认列表里没有 `.env`。
