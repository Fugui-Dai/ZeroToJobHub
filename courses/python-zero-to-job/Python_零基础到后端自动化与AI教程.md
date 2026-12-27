# Python 零基础到后端、自动化与 AI 工程完整教程（Win / macOS / Linux 三端）

> **官方下载、环境安装与权威文档直链**（适配基线：`Python 3.11/3.12 · uv` · 核验 `2026-12`）：[Python 官网](https://www.python.org/downloads/) · [uv 包管理器 (GitHub)](https://github.com/astral-sh/uv/releases) · [PyCharm 官网](https://www.jetbrains.com/pycharm/download/) · [VS Code 官网](https://code.visualstudio.com/download)  
> *安全提示：一律从上方 `https://` 官网或官方 GitHub Releases 下载，拒绝第三方高速下载站与破解包；安装路径避免中文与空格，版本参数以官方最新文档为准。*

Python 是公认对零基础最友好的语言——语法几乎像读英语句子，却是 **办公自动化、Web 后端、数据分析、爬虫合规采集、AI 大模型与 Agent 开发** 的绝对霸主。

> **与项目内已有课程的衔接**：打牢本课后，可直接进入 **[AI Agent 开发（72 课）](../ai-agent-course/AI_Agent_零基础到就业全套教程.html)**、**[AI Agent 工具实战使用（36 课）](../ai-agent-usage-guide/AI_Agent_与编程工具实战使用全套教程.html)** 或 **[PostgreSQL](../postgresql-course/postgresql_complete_course.html) / [Docker](../docker-devops-course/零基础到云原生运维与Docker全能实战教程.html)**。

## 阶段一：三端环境、虚拟环境与入门语法（第 1–7 课）

### 第 1 课：为什么全世界都爱 Python？能拿来干什么？`【零基础必修】`
用“瑞士军刀”来比喻：C/C++ 像高速跑车（快但难开），Python 像随时掏出来就能拧螺丝、剪线、开瓶盖的万能刀。它最适合 **胶水整合（调用 C++/Rust 算力库）、快速验证想法、脚本自动化、FastAPI 接口与 AI 应用**。

> ⚠️ **防误导提醒**：别信“3 天学会 Python 月入三万”广告！Python 语法简单，真正值钱的是**解决问题、读写工程代码、数据库与业务理解**。

**5 分钟练习**：写下 2 件你想用 Python 替代手工重复动作的日常小事。
<details>
<summary>自测：Python 算“运行极快”还是“开发极快”的语言？</summary>
开发极快；重算力场景通常通过调用底层 C/C++/CUDA 库（如 NumPy、PyTorch）提速。
</details>
### 第 2 课：Windows / macOS / Linux 三端安装与虚拟环境（`venv` / `uv`）`【零基础必修】`
新手 90% 的崩溃来自“**直接往系统全局乱装包，结果 A 项目和 B 项目版本打架**”！养成铁律：**一个项目一个独立虚拟环境！**

- **Windows**：从 `python.org` 安装时务必勾选 **`Add python.exe to PATH`**（或用 `winget install Python.Python.3.12`）。
- **macOS**：推荐 `brew install python`（别动系统自带老 Python）。
- **Linux**：系统自带 `python3`，通常需补装 `sudo apt install -y python3-venv python3-pip`。
- **强烈推荐现代工具 `uv`**：一个超快的单文件工具同时管 Python 版本、虚拟环境与依赖锁文件。

> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `py_env_gen`。

> ⚠️ **PowerShell 激活报错坑**：Windows 激活 `.venv` 若提示“禁止运行脚本”，仅对当前用户放行：`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`（不要改成 Unrestricted）。

**5 分钟练习**：用上方生成器为你电脑上的一个空目录创建 `.venv` 并确认 `pip list` 干净清爽。
<details>
<summary>自测：为什么绝不应该把 `.venv/` 提交进 Git？</summary>
体积大且绑死本机系统与路径；只提交 `requirements.txt` 或 `pyproject.toml` + `uv.lock`。
</details>
### 第 3 课：变量、数据类型、f-string 与输入输出`【零基础必修】`
Python 不用提前声明类型：`name = "阿明"`, `age = 22`, `price = 19.9`, `ok = True`。最爽的字符串拼接是 **f-string**：`print(f"{name} 今年 {age} 岁")`（记得前面那个 `f`！）。

> ⚠️ **新手坑**：`input()` 拿到的永远是**字符串**！算 `age + 1` 前必须先 `int(age)`，且用 `try/except ValueError` 防输错字母崩溃。

**5 分钟练习**：写 5 行 BMI 计算脚本，用 `f"{bmi:.1f}"` 保留一位小数。
<details>
<summary>自测：`type("123")` 和 `type(123)` 分别是什么？</summary>
`str` 和 `int`。
</details>
### 第 4 课：条件判断、缩进铁律与循环`【零基础必修】`
Python 不用 `{}` 花括号，靠 **4 个空格缩进** 划分代码块！掌握 `if / elif / else`、`for item in items:`、`range()`、`while`、`break/continue`。

> ⚠️ **隐形炸弹**：绝不要混用 Tab 和空格！编辑器统一设成“1 Tab = 4 空格”。

**5 分钟练习**：写一个 1–100 的猜数字小游戏（提示偏大/偏小，最多猜 7 次）。
<details>
<summary>自测：`range(5)` 生成哪些数字？</summary>
`0, 1, 2, 3, 4`（左闭右开，不含 5）。
</details>
### 第 5 课：四大核心容器（`list` / `tuple` / `dict` / `set`）`【零基础必修】`
- `list` `[1, 2, 3]`：有序可变清单；
- `tuple` `(10, 20)`：有序**不可变**坐标/返回值；
- `dict` `{"id": 1, "name": "A"}`：键值对字典（查值最快！）；
- `set` `{"a", "b"}`：无序**自动去重**集合。

> ⚠️ **可变默认值坑**：切片 `b = a` 只是起外号指向同一列表！要真正复制浅拷贝用 `a.copy()` 或 `a[:]`。

**5 分钟练习**：把 `[1, 2, 2, 3, 3, 3]` 去重，并统计每个数字出现次数。
<details>
<summary>自测：为什么查某个键时优先 `d.get("key", 默认值)` 而不是 `d["key"]`？</summary>
键不存在时 `.get()` 安全返回默认值，而 `d["key"]` 会直接抛 `KeyError` 崩溃。
</details>
### 第 6 课：推导式与切片（写出地道 Python）`【核心必学】`
```python
evens = [x * 2 for x in range(10) if x % 2 == 0]
names = {u["id"]: u["name"] for u in users}
last_three = items[-3:]
reversed_str = "hello"[::-1]
```

> ⚠️ **可读性底线**：推导式最多嵌套 1 层！写出 3 层嵌套一行天书会让明天早晨的你自己都看不懂。

**5 分钟练习**：用一行列表推导式把 `["  a ", "B", "  c"]` 清理为 `["a", "b", "c"]`。
<details>
<summary>自测：`nums[-1]` 取的是列表哪个元素？</summary>
最后一个元素。
</details>
### 第 7 课：函数、参数、类型标注（Type Hints）与作用域`【核心必学】`
养成给现代 Python 加类型标注的好习惯（FastAPI、Pydantic 与 AI 工具审查都靠它）：
```python
def calc_discount(price: float, rate: float = 0.9) -> float:
    return round(price * rate, 2)
```

> ⚠️ **Python 十大经典坑之首**：**绝不要写 `def add(item, box=[]):`！** 可变默认参数只创建一次，下次调用会残留上次数据！永远改写为 `box: list | None = None`。

**5 分钟练习**：写出一个安全合并字典并带类型标注的函数。
<details>
<summary>自测：`*args` 和 `**kwargs` 分别把参数收集成什么？</summary>
位置参数收集成 `tuple`，关键字参数收集成 `dict`。
</details>
## 阶段二：工程基础、文件自动化与面向对象（第 8–14 课）

### 第 8 课：模块、包与 `if __name__ == "__main__":``【核心必学】`
把功能拆成多个 `.py` 文件方便复用；顶层执行脚本务必包进 `if __name__ == "__main__":`，这样别人 `import` 你的函数时不会误跑一遍脚本。

**5 分钟练习**：新建 `utils.py` 和 `main.py` 演练跨文件导入。
<details>
<summary>自测：为什么绝不能把自己写的脚本命名为 `json.py` 或 `requests.py`？</summary>
会遮蔽标准库或第三方库，导致 `import json` 报错循环导入！
</details>
### 第 9 课：跨平台路径 `pathlib` 与文件读写（UTF-8）`【核心必学】`
**忘掉老式的字符串拼路径！** 统一用 `pathlib.Path`：
```python
from pathlib import Path
p = Path("data") / "notes.txt"
p.parent.mkdir(parents=True, exist_ok=True)
p.write_text("你好 Python", encoding="utf-8")
```

> ⚠️ **Windows 编码大坑**：Windows 下 `open()` 默认编码常常不是 UTF-8！养成肌肉记忆：**每次读写文本必传 `encoding="utf-8"`**。

**5 分钟练习**：写一个脚本列出某目录下所有 `.md` 文件并统计总大小。
<details>
<summary>自测：为什么 `with open(...) as f:` 比手动 `f.close()` 更安全？</summary>
就算中间报错退出，上下文管理器也会保证自动关闭文件。
</details>
### 第 10 课：JSON、CSV 与办公表格自动化（Excel 批处理）`【核心必学】`
用标准库 `json`（记得 `ensure_ascii=False` 让中文不转 `\uXXXX`）、`csv`（Windows 导出给 Excel 打开可用 `utf-8-sig`），以及 `openpyxl`/`pandas` 轻松替代几小时的手工汇总复制。

**5 分钟练习**：读入一份 CSV 账单，按类别求和后输出一份摘要 JSON。
<details>
<summary>自测：为什么把含中文的 CSV 存给 Windows Excel 双击看时常用 `encoding="utf-8-sig"`？</summary>
带上 UTF-8 BOM，避免 Excel 误判为 GBK 打开变乱码。
</details>
### 第 11 课：异常捕获、日志 `logging` 与调试器`【核心必学】`
用具体的异常类捕获（如 `FileNotFoundError`, `json.JSONDecodeError`），用 `logging` 代替满屏散落 `print()`，善用 VS Code 断点单步看变量。

> ⚠️ **绝对禁止**：写裸 `except: pass`！连 `Ctrl+C` 退出信号和语法错都会被吞掉。

**5 分钟练习**：给一个除法与文件读取函数补上友好错误提示。
<details>
<summary>自测：想在日志里顺带打印完整报错堆栈，应调用什么方法？</summary>
`logging.exception("处理失败")`。
</details>
### 第 12 课：面向对象、`@dataclass` 与魔术方法`【核心必学】`
只是装数据的类直接用 `@dataclass`，省下 80% 样板 `__init__` 和 `__repr__`；需要强校验（特别是 API 入参 / AI 结构化输出）用 **`Pydantic BaseModel`**！

**5 分钟练习**：定义一个 `@dataclass` 课表项 `Lesson(title, minutes, done=False)`。
<details>
<summary>自测：Pydantic 相比普通 `@dataclass` 最大的杀手锏是什么？</summary>
运行时自动做类型校验、转换与 JSON 序列化/反序列化（FastAPI 与 AI 工程标配）。
</details>
### 第 13 课：正则表达式与文本清洗实战`【核心必学】`
掌握 `\d`、`+`、`*?`（非贪婪）、分组 `()` 与原始字符串 `r"..."`。用它快速提取日志里的 IP、日期、状态码，但**别用正则硬解析复杂 HTML/JSON**（用专用解析器！）。

**5 分钟练习**：用 `re.findall` 从一段混合文本中提取所有 `YYYY-MM-DD` 日期。
<details>
<summary>自测：正则前面加 `r`（如 `r"\d+"`）的作用是什么？</summary>
声明原始字符串，防止 Python 把反斜杠提前当转义符吃掉。
</details>
### 第 14 课：装饰器、生成器（`yield`）与上下文管理器`【进阶精通】`
- **装饰器**：给函数套一层“外挂”（计时、重试、鉴权、缓存 `@lru_cache`）；
- **生成器 `yield`**：按需一次吐一行，处理 10 GB 大日志文件只占几 MB 内存！

**5 分钟练习**：写一个计算任意函数运行耗时的 `@timer` 装饰器。
<details>
<summary>自测：读取 20 GB 日志文件时为什么用 `for line in f:` 而不是 `f.readlines()`？</summary>
`readlines()` 会把整个文件全塞进内存直接撑爆（OOM）；逐行迭代是惰性流式读取。
</details>
## 阶段三：网络、Web 后端、并发与测试（第 15–21 课）

### 第 15 课：HTTP 客户端 `httpx` / `requests` 与合规采集底线`【核心必学】`
调用 API 必设 **`timeout=10`**（防止无限挂死）并检查 `resp.raise_for_status()`。做网页采集前必读 `robots.txt`、尊重频次限制与服务条款，**绝不绕过登录墙、付费墙、验证码或窃取隐私数据！**

**5 分钟练习**：写一段带超时和异常处理的公共 JSON API 请求脚本。
<details>
<summary>自测：为什么请求接口时绝不应该省略 `timeout` 参数？</summary>
默认可能永久阻塞，导致脚本或后台任务死锁挂死。
</details>
### 第 16 课：FastAPI 现代后端入门（自带 Swagger 接口文档）`【核心必学】`
```python
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class TodoIn(BaseModel):
    title: str

@app.post("/todos")
def create_todo(item: TodoIn):
    return {"ok": True, "title": item.title}
```
启动 `uvicorn main:app --reload`，打开 `/docs` 自动得到可点的交互式文档！

**5 分钟练习**：增加 `GET /health` 与带查询参数的 `GET /search?q=` 接口。
<details>
<summary>自测：FastAPI 靠什么自动生成参数校验和 OpenAPI 文档？</summary>
Python 类型标注（Type Hints）+ Pydantic 模型。
</details>
### 第 17 课：连接 SQLite / PostgreSQL（SQLAlchemy 与参数化防注入）`【核心必学】`
永远用**参数化查询**（`?` 或 `:name` 占位符）或 ORM，绝不把用户输入用 f-string 拼进 SQL 语句！

**5 分钟练习**：使用内置 `sqlite3` 完成建表、参数化插入和查询。
<details>
<summary>自测：`cursor.execute(f"SELECT * FROM u WHERE name='{s}'")` 有什么致命风险？</summary>
SQL 注入漏洞，攻击者可窃取甚至清空整张表！
</details>
### 第 18 课：并发三选一：多线程 / 多进程 / `asyncio``【进阶精通】`
记住口诀：**IO 密集**（调 LLM API、发几十个 HTTP）用 `asyncio` 或 `ThreadPoolExecutor`；**CPU 密集**（图像处理、重计算）用 `ProcessPoolExecutor`（绕开 GIL 全局解释器锁）。

**5 分钟练习**：对比“串行请求 5 个 1 秒接口（5s）”与 `asyncio.gather` 并发（约 1s）的思路。
<details>
<summary>自测：为什么普通 Python 多线程跑纯数学循环往往变不快？</summary>
受传统 CPython GIL 限制，同一时刻只有一个线程执行 Python 字节码（计算密集用多进程或底层 C 扩展）。
</details>
### 第 19 课：pytest 单元测试与代码质量工具（Ruff）`【核心必学】`
函数以 `test_` 开头，直接用 `assert` 断言；配合 **`ruff check` / `ruff format`** 一秒统一风格与抓出低级 Bug（如未用变量、危险默认值）。

**5 分钟练习**：为第 7 课的 `calc_discount` 写 3 个 `pytest` 测试用例并跑绿。
<details>
<summary>自测：如何让同一个测试函数自动跑 4 组不同输入输出？</summary>
使用 `@pytest.mark.parametrize(...)`。
</details>
### 第 20 课：配置安全、`.env` 与 API Key 管理`【核心必学】`
用 `os.getenv("OPENAI_API_KEY")` 或 `pydantic-settings` 读密钥；项目里只放 `.env.example`，把 `.env` 加进 `.gitignore`（详见 **[AI Agent 工具实战使用](../ai-agent-usage-guide/AI_Agent_与编程工具实战使用全套教程.html)**）。

**5 分钟练习**：用 `os.environ.get` 读取一个可选配置并提供默认值。
<details>
<summary>自测：硬编码在 `.py` 里的 Key 推送到 GitHub 后只删掉该行再提交就安全了吗？</summary>
不安全！Git 历史仍永久保留，必须立即去后台吊销旧 Key 并换新。
</details>
### 第 21 课：定时任务、命令行工具（`argparse`/`typer`）与打包`【进阶精通】`
用 `argparse`（零依赖）或 `typer` 把你的脚本变成专业 CLI 工具；Windows/macOS/Linux 分发小工具可用 `PyInstaller`（注意它不是交叉编译，要在对应平台打包）或直接推荐 `uvx`。

**5 分钟练习**：写一个接收 `--input` 和 `--output` 参数的批量重命名预览脚本（加 `--dry-run` 安全预览！）。
<details>
<summary>自测：给批处理脚本加 `--dry-run` 参数有什么价值？</summary>
正式改名/删除前先打印“将要做什么”，避免手滑把几千个文件改崩。
</details>
## 阶段四：数据、AI 工程衔接与求职（第 22–26 课）

### 第 22 课：数据分析三件套鸟瞰（NumPy / Pandas / Matplotlib）`【看方向选学】`
`NumPy`（向量矩阵高速算）→ `Pandas`（Excel 加强版，筛选透视清洗）→ `Matplotlib`（画趋势图/柱状图）。记住：**先明确业务问题再画图，别拿花里胡哨的 3D 饼图唬人。**

**5 分钟练习**：列出用 Pandas 处理销售表常见的 3 步（读入 → 清洗空值/异常 → 分组汇总）。
<details>
<summary>自测：处理十万行表格计算时为什么 Pandas 比手写 Python `for` 循环快得多？</summary>
底层采用连续内存数组与 C 语言向量化运算。
</details>
### 第 23 课：Python 对接大模型 API 与 AI 工程衔接`【核心必学】`
用 `httpx` 或官方 SDK 调 LLM 接口，掌握流式输出、超时重试、Token 预算与 Pydantic 结构化 JSON 解析。进阶实战直接衔接本项目 **[AI Agent 开发（72 课）](../ai-agent-course/AI_Agent_零基础到就业全套教程.html)**。

**5 分钟练习**：写出调用 API 时“超时 + 429 指数退避重试 + 最多 3 次”的伪代码。
<details>
<summary>自测：为什么接大模型做自动化管道必须做输出校验？</summary>
模型输出是概率文本，偶发格式漂移或幻觉字段；用 Pydantic/JSON Schema 校验能及时拦下异常。
</details>
### 第 24 课：Linux 部署、Docker 化与 systemd`【进阶精通】`
把 FastAPI 装进轻量 `python:3.12-slim` 容器（先 `COPY pyproject.toml` / `requirements.txt` 装依赖，再 `COPY .` 利用 Docker 层缓存加速构建），通过 Nginx 反向代理对外暴露 HTTPS。

**5 分钟练习**：检查 Dockerfile 中为什么要把 `pip install` 放在 `COPY . .` 之前。
<details>
<summary>自测：为什么 Docker 运行层不建议只用 `fastapi dev`？</summary>
生产应使用不带热重载、支持合理 worker 并发与优雅退出的正式服务启动方式。
</details>
### 第 25 课：Python 求职高频考点清单`【求职考证】`
重点：可变 vs 不可变类型、`is` vs `==`、深拷贝 vs 浅拷贝、GIL 与并发选型、装饰器与生成器、默认可变参数坑、虚拟环境与依赖锁、FastAPI/Pydantic 与 SQL 索引基础。

**5 分钟练习**：解释 `a = [1,2]; b = [1,2]` 时 `a == b` 和 `a is b` 分别是什么。
<details>
<summary>自测：`a == b` 与 `a is b` 分别比较什么？</summary>
`==` 比较值相等，`is` 比较是不是内存里同一个对象（如判空写 `x is None`）。
</details>
### 第 26 课：毕业实战与作品集路线`【求职考证】`
做 1 个真实解决问题的全栈小项目：**《自动化日志/账单分析 + FastAPI 看板》** 或 **《个人学习资料 RAG 检索小助手》**，附 `pyproject.toml`/`uv.lock`、`.env.example`、`pytest` 通过截图、Dockerfile 与简洁 README。

**5 分钟练习**：确定你的 Python 主攻方向（后端 / 自动化数据 / AI 工程）并写出下一步 4 周打卡目标。
<details>
<summary>自测：面试官最反感什么样的 Python 作品集？</summary>
只放了一个从网上抄的爬豆瓣脚本、没有虚拟环境清单、硬编码了密码且自己讲不清代码逻辑。
</details>
## 附录

### 附录 A：三端 Python 环境速查
| 操作 | Windows (PowerShell) | macOS | Linux (Ubuntu) |
| :--- | :--- | :--- | :--- |
| 安装 | `winget install Python.Python.3.12` | `brew install python` | `sudo apt install -y python3 python3-venv python3-pip` |
| 建环境 | `python -m venv .venv` | `python3 -m venv .venv` | `python3 -m venv .venv` |
| 激活 | `.\.venv\Scripts\Activate.ps1` | `source .venv/bin/activate` | `source .venv/bin/activate` |
| 退出 | `deactivate` | `deactivate` | `deactivate` |

### 附录 B：高频报错急救卡
| 报错 | 原因 | 解决 |
| :--- | :--- | :--- |
| `ModuleNotFoundError` | 包没装在**当前激活的虚拟环境**里 | 检查终端解释器路径与是否激活 `.venv` |
| `UnicodeDecodeError: 'gbk'` | Windows 读取 UTF-8 文件漏写编码 | 补 `encoding="utf-8"` |
| `IndentationError` | 缩进不一致或混用 Tab 与空格 | 全文件统一 4 空格缩进 |

### 附录 C：完整可运行实战骨架（FastAPI + SQLite + 参数化查询 + 自动化测试）

把下面 2 个文件放到空目录即可体验“后端接口 → 参数化防注入 → 自动关闭连接 → 单元测试”的完整闭环（参考本仓库实测通过的 `projects/taskhub-fullstack/`）：

```python
# app.py — 需先 pip install fastapi uvicorn pydantic
from contextlib import closing
import sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

DB = "notes.db"
app = FastAPI(title="Notes Demo")

def init_db() -> None:
    with closing(sqlite3.connect(DB)) as conn, conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS notes ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "title TEXT NOT NULL)"
        )

init_db()

class NoteIn(BaseModel):
    title: str = Field(min_length=1, max_length=120)

@app.get("/notes")
def list_notes():
    with closing(sqlite3.connect(DB)) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT id, title FROM notes ORDER BY id DESC").fetchall()
        return [dict(r) for r in rows]

@app.post("/notes", status_code=201)
def create_note(body: NoteIn):
    with closing(sqlite3.connect(DB)) as conn, conn:
        # 必须用 ? 占位符参数化，绝不 f-string 拼接 SQL！
        cur = conn.execute("INSERT INTO notes (title) VALUES (?)", (body.title.strip(),))
        return {"id": cur.lastrowid, "title": body.title.strip()}

@app.delete("/notes/{note_id}")
def delete_note(note_id: int):
    with closing(sqlite3.connect(DB)) as conn, conn:
        cur = conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="未找到该笔记")
        return {"deleted": note_id}
```


第二个文件 `test_notes.py`（与 `app.py` 同目录）：

```python
# test_notes.py — 需先 pip install fastapi httpx（unittest 属标准库）
import os
import tempfile
import unittest

from fastapi.testclient import TestClient

import app as notes_app


class NotesApiTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old_db = notes_app.DB
        notes_app.DB = os.path.join(self.tmp.name, "notes_test.db")
        notes_app.init_db()
        self.client = TestClient(notes_app.app)

    def tearDown(self):
        self.client.close()
        notes_app.DB = self.old_db
        self.tmp.cleanup()

    def test_create_then_list(self):
        r = self.client.post("/notes", json={"title": "  第一条笔记  "})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json()["title"], "第一条笔记")
        self.assertEqual(self.client.get("/notes").json()[0]["title"], "第一条笔记")

    def test_empty_title_rejected(self):
        self.assertEqual(self.client.post("/notes", json={"title": ""}).status_code, 422)

    def test_delete_missing_returns_404(self):
        self.assertEqual(self.client.delete("/notes/99999").status_code, 404)


if __name__ == "__main__":
    unittest.main()
```

运行：`python -m unittest test_notes -v`（需先 `pip install fastapi httpx`）。

**运行与排错要点**：
- 启动：`uvicorn app:app --reload --port 8000` → 打开 `http://127.0.0.1:8000/docs` 直接网页测试接口。
- 常见报错 `TypeError: Object of type Row is not JSON serializable` → 忘记把 `sqlite3.Row` 转成 `dict(r)`。
- 常见报错 `ResourceWarning: unclosed database` → 用 `from contextlib import closing` 包裹 `sqlite3.connect(...)`（`with conn:` 只提交事务，不负责关闭连接！）。
- 常见报错 `422 Unprocessable Entity` → 前端传参字段名或类型与 `Pydantic` 模型不一致，先看返回 JSON 里的 `loc` 字段。
- 常见报错 `RuntimeWarning: coroutine '...' was never awaited` → 调 `async def` 函数时漏写了 `await`。

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 永远别往系统全局 Python 乱 `pip install`！每个项目建独立虚拟环境（现役首选 **`uv`**，比 pip+venv 快 10–100 倍！）并锁死版本依赖。
2. 两大经典阴坑：① 默认参数别写可变对象 `def f(x=[])`（全调用共享同一个列表！改用 `x=None`）；② 遍历列表时不要原地 `.remove()` 增删元素。
3. 生产脚本必加类型注解 + `ruff` 检查 + `pathlib.Path`（跨 Win/macOS/Linux 路径零斜杠烦恼！）+ 外部 `requests/httpx` 必带 `timeout=`。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：全局 `pip install` 把系统 Python 依赖搞炸、函数默认参数写成可变对象 `def f(x=[])` 跨调用串数据、读大文件全量 `.read()` 吃爆内存。救火顺序：① 立刻用 `uv` 或 `venv` 重建干净虚拟环境并锁依赖；② 默认参数改 `None` 在函数内新建列表；③ 大文件改逐行迭代/生成器。

### 三、随身工具箱与老手组合口诀
- uv（一站式 Python 版本管理 + 极速包安装 + 虚拟环境）
- ruff（Rust 写的毫秒级 Lint + 格式化，取代 flake8/black/isort）
- pytest + py-spy（高效测试 + 零侵入生产火焰图剖析）

> **组合用法口诀**：`uv init` / `pyproject.toml` 锁死环境 → `ruff` 格式化与静态查错 → 关键逻辑挂 `pytest` 单元测试与类型标注 `mypy/pyright`。

### 四、「一招验真」带徒弟自检
- **通关动作**：故意写 `def add(item, bucket=[]):` 连调两次亲眼看到串数据，再改成 `bucket=None` 修复，并跑通一条 `ruff check && pytest` 命令。
