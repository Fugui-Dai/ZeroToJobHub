# Python 零基础到后端、自动化与 AI 工程完整教程（Win / macOS / Linux 三端）

> **一分钟学习坐标**
> - **现行基线**：以 python.org 当前稳定 Python 3 版本及团队锁定版本为基线；环境优先 venv 或 uv，启用现代类型标注与路径对象。教学主线覆盖 Python 3.10+ 的结构化模式匹配，CPython 3.13 的 free-threaded 能力仍按实验构建与生态兼容性单独评估。
> - **主线范围**：CPython 解释执行链 → 现代环境到可复现项目 → 标量、运算与模式匹配
> - **完成证据**：服务端不会空转，连接超时可结束，线程与进程输出完成且日志带超时与错误分类。
> - **边界提醒**：只从 python.org、PyPI 与官方编辑器渠道安装软件，禁止破解脚本。网络请求必须设置 timeout 并保留 TLS 校验，密钥经环境变量或密钥服务注入；抓取行为遵守 robots、服务条款、隐私与速率限制。不打印真实 QQ、邮箱、手机号、Cookie 或令牌。

Python 语法接近自然英语，同时在**办公自动化、Web 后端、数据分析、合规采集、AI 大模型与 Agent 工程**五个方向具备成熟的生态。本课程覆盖 Windows / macOS / Linux 三端环境搭建、核心语法、工程化规范、FastAPI 后端、并发、测试、部署与求职高频考点。

> **跨课衔接**：完成本课后，可继续学习 **[AI Agent 开发（72 课）](../ai-agent-course/AI_Agent_零基础到就业全套教程.html)**、**[AI Agent 工具实战使用（36 课）](../ai-agent-usage-guide/AI_Agent_与编程工具实战使用全套教程.html)**、**[PostgreSQL](../postgresql-course/postgresql_complete_course.html)** 与 **[Docker](../docker-devops-course/零基础到云原生运维与Docker全能实战教程.html)**。
>
> **主流开发工具 / IDE**：推荐使用 **PyCharm**（Community / Professional）或 **VS Code（安装 Python、Pylance、Ruff 扩展）**。避免使用系统记事本编写代码。版本与包管理命令参数易随发行版调整，细节以 [Python 官方文档](https://docs.python.org/3/) 与 [uv 官方文档](https://docs.astral.sh/uv/) 最新说明为准。

---

## 阶段一：三端环境、虚拟环境与入门语法（第 1–7 课）

### 第 1 课：Python 能帮你做什么？3 分钟跑通第一行代码 `【零基础必修】`

学编程最怕一上来背一堆名词，却不知道这门语言能干嘛。其实你只要把 Python 当成电脑里的“智能瑞士军刀”：别人点鼠标干 2 小时的重复活，它几行英文般的指令 2 秒干完。先看 **3 个普通人立刻用得上的例子**：

1. **办公与账单自动化**：文件夹里躺着 100 份 Excel 报销单，Python 3 秒汇总总金额并生成新表（顺便给 500 张照片批量按日期重命名）。
2. **搭建 Web 接口与小工具**：用 `FastAPI` 几分钟写出一个“待办清单后端接口”，手机、网页、小程序都能来存取数据。
3. **数据分析与 AI 工程**：清洗几万行销售表出图，或者几行代码接入大模型 API，做自动总结文档、知识库问答（Agent）。

> **防误导提示**：所谓“3 天学会 Python 月入过万”属于营销噱头。语法只是工具入口，岗位核心考核的是**问题拆解、工程结构、数据库/网络基础、排错能力与业务理解**。

#### 第一步：3 分钟跑通你的第一段 Python 代码

假设你已按第 2 课装好 Python（macOS/Linux 通常敲 `python3`，Windows 通常敲 `python`）。新建一个文件 `hello.py`，填入下面 4 行：

```python
print("你好，Python！")
cups = 3
price = 18
print(f"买 {cups} 杯咖啡一共 {cups * price} 元")
```

打开终端，进入文件所在目录，执行：

```bash
python hello.py
# macOS / Linux 若提示找不到命令，改用：python3 hello.py
```

#### 预期输出

```text
你好，Python！
买 3 杯咖啡一共 54 元
```

看到这两行字，你就已经完成“写代码 → 让电脑执行 → 拿到结果”的完整闭环了！

#### 新手最容易踩的 2 个报错现场

- **报错 1**：`'python' 不是内部或外部命令`（Windows）或 `command not found: python`（macOS/Linux）。
  - **原因与解决**：安装时没勾选 `Add python.exe to PATH`，或者系统命令叫 `python3`。别慌，第 2 课会一步步装好。
- **报错 2**：`SyntaxError: invalid character '（' (U+FF08)`。
  - **原因与解决**：写代码时切成了中文输入法，把 `()` 或 `""` 打成了全角 `（）` / `“”`。切回英文半角符号重试即可。

| 适用场景 | 典型技术栈 | 备注 |
| :--- | :--- | :--- |
| 办公与文件自动化 | `pathlib`、`csv`、`openpyxl`、`python-docx` | 批量重命名、汇总报表、清理日志 |
| Web 后端与接口服务 | `FastAPI`、`Pydantic`、`SQLAlchemy`、`Uvicorn` | 自动生成 OpenAPI/Swagger 文档 |
| 数据分析与可视化 | `NumPy`、`Pandas`、`Polars`、`Matplotlib` | 清洗表格、分组聚合、出图 |
| 合规公开数据采集 | `httpx`、`selectolax`、`Scrapy`、`Playwright` | 须遵守 `robots.txt` 与法规红线 |
| AI 工程与 Agent | `httpx`、`openai` SDK、`PyTorch`、`LangGraph` | 胶水编排、结构化输出、评测 |

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 工程规范（选读）</summary>

如果把 C/C++ 比作手工调校的高性能跑车（执行快、控制细、上手门槛高），Python 就是随身工具包里的多功能刀：语法简洁，擅长用少量代码调度底层由 C/Rust 编写的高性能库（如 NumPy、PyTorch、Pydantic、Ruff）。

#### CPython 解释器执行链路

最常用的官方解释器是 **CPython**，其执行流程为：

```text
源码 (.py) ──词法/语法分析──▶ 抽象语法树 (AST)
                                  │
                                  ▼  编译
                       字节码 (.pyc, 存 __pycache__/)
                                  │
                                  ▼
                  CPython 虚拟机 (PVM) 逐条执行
            （含 GIL：多线程适合 IO，多进程适合 CPU）
```

#### 现代 Python 工程目录树

真正做项目时，推荐使用 `src/` 布局，避免本地测试误导入未安装的根目录文件：

```text
my-python-app/
├── pyproject.toml       # 项目元数据、依赖列表、Ruff/pytest/mypy 配置
├── uv.lock              # 依赖版本锁文件（提交 Git，确保团队环境一致）
├── .venv/               # 隔离虚拟环境目录（写入 .gitignore，不提交 Git）
├── .env.example         # 环境变量示例（只写键名，不写真实密钥）
├── src/
│   └── my_app/
│       ├── __init__.py  # 声明 Python 包
│       ├── main.py      # 入口文件
│       └── utils.py     # 可复用工具模块
├── tests/
│   └── test_utils.py    # 自动化单元测试（按需编写）
└── .gitignore           # 忽略 .venv/、__pycache__/、.env、*.db
```

**核心术语速查**：

- **解释器（Interpreter）**：读取 `.py` 文件并执行代码的程序（即 `python` / `python3`）。
- **包（Package）**：包含 `.py` 模块和（通常）`__init__.py` 的目录。
- **虚拟环境（Virtual Environment）**：为单个项目隔离出来的独立 Python 副本与第三方库目录。
- **依赖锁文件（Lockfile）**：精确记录每个直接/间接依赖版本号的文件，防止“我电脑上能跑，服务器报错”。

</details>

**最小练习**：列出 2 件日常需要重复手工执行的电脑操作，标注输入文件格式与期望输出结果。

---

### 第 2 课：Windows / macOS / Linux 三端安装与虚拟环境（`venv` / `uv`） `【零基础必修】`

刚装完 Python 的新手常遇到“装了 B 项目，结果 A 项目突然跑不起来了”——根因是两个项目共用同一个全局仓库，一个要 `pydantic==1.10`，另一个要 `pydantic==2.x`，版本直接打架。

解决办法就像**给每个项目单独建一个工具箱（虚拟环境 `.venv`）**，各装各的包，互不干扰。

#### 最小安装与初始化步骤

- **Windows**：从 `python.org` 安装时务必勾选 **`Add python.exe to PATH`**，或终端执行 `winget install Python.Python.3.12`。
- **macOS**：使用 `brew install python`，不要修改或卸载系统自带 Python。
- **Linux（Ubuntu/Debian）**：执行 `sudo apt update && sudo apt install -y python3 python3-venv python3-pip`。

<!-- WIDGET:py_env_gen -->

```bash
# uv 标准初始化闭环（Windows/macOS/Linux 命令一致）
uv init my-demo --python 3.12
cd my-demo
uv add httpx pydantic
uv run python -c "import httpx, pydantic; print(httpx.__version__, pydantic.__version__)"
```

#### 预期输出

```text
0.28.1 2.10.4
```

*(实际版本号会随安装时间略微更新；只要打印出两个空格分隔的版本号且没有红色报错，就说明虚拟环境和依赖都就绪了！)*

#### 新手最容易踩的 2 个报错现场

- **报错 1（Windows PowerShell）**：激活 `.venv\Scripts\Activate.ps1` 时提示“禁止运行脚本”。
  - **解决**：仅对当前用户开启本地签名策略：`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`（不要设为 `Unrestricted`）。
- **报错 2**：明明 `pip install` 成功了，运行时却报 `ModuleNotFoundError`。
  - **原因与解决**：编辑器没选中当前项目的 `.venv`。在 VS Code 中按 `Ctrl+Shift+P` → `Python: Select Interpreter`，选中 `.venv` 里的 Python 即可。

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 工程规范（选读）</summary>

#### 包管理工具对比

| 工具 | 速度 | 管理 Python 版本 | 锁文件 | 适用建议 |
| :--- | :--- | :--- | :--- | :--- |
| `venv` + `pip` | 慢 | 否（依赖系统预装） | 需手动 `pip freeze` | 零额外安装、学习理解原理 |
| `uv`（Astral） | 极快（Rust 实现） | 是（`uv python install`） | 内置 `uv.lock` | 现役新项目首选 |
| `conda` / `mamba` | 中 | 是（含 C/CUDA 库） | `environment.yml` | 传统生信/复杂二进制科学计算 |

#### 错误写法 vs 正确写法

```bash
# ✗ 错误：直接装进系统全局环境，无版本锁定
pip install fastapi uvicorn

# ✓ 正确：在独立虚拟环境内安装，并导出锁文件
python -m venv .venv
# 激活虚拟环境后：
pip install "fastapi>=0.115,<1" "uvicorn>=0.30,<1"
pip freeze > requirements.txt
```

</details>

**最小练习**：用上方命令生成器在空目录创建 `.venv`，激活后运行 `python -m pip list`，确认仅含基础包。

---

#### 2026 Python 基线：3.12–3.15、支持周期与 `uv`

Python 没有传统意义上的“每年一个 LTS 标签”，而是按次版本滚动发布；CPython 每个次版本通常获得约五年的维护窗口（常规修复加安全修复，具体年限以 python.org 的版本生命周期表为准）。2026 年的新项目应在 **Python 3.12、3.13、3.14、3.15** 中选仍受支持且依赖生态成熟的版本；企业老项目如果仍依赖只支持旧版本的二进制包，可以先保留旧解释器，但要把升级计划和安全补丁责任写清楚。

本课主线使用 `venv`/`uv` 建隔离环境。`uv` 可以把解释器、虚拟环境、锁文件与依赖安装统一起来，适合本地与 CI 复现；它不是 Python 标准库的一部分，团队要先约定安装来源和锁文件策略。建议把 `requires-python` 写入 `pyproject.toml`，用 `uv lock` 固定依赖解析结果，在 CI 中分别测试目标版本；不要把系统 Python 的全局包当作项目依赖，也不要虚构某个 `3.13.x` 的小补丁号。验证时执行 `python --version`、`uv --version` 和一次干净环境安装，确认生产与开发使用同一受支持版本。

### 第 3 课：变量、数据类型、金额精度、f-string 与输入输出 `【零基础必修】`

变量可以理解为“贴在数据对象上的标签”。很多人写财务小脚本时直接写 `0.1 + 0.2`，结果算出来居然不是 `0.3`——因为电脑底层用二进制存小数，就像十进制写不尽 `1/3` 一样。算钱必须用 `Decimal`，并且数字外面一定要加引号！

#### 最小可跑示例

保存为 `vars_demo.py` 并运行 `python vars_demo.py`：

```python
from decimal import Decimal

name = "阿明"
age = 22
print(f"{name} 今年 {age} 岁")           # f-string 格式化
print(f"占比: {2 / 3:.2%}")              # 保留两位百分比
print(f"序号: {7:04d}")                  # 左侧补 0 至 4 位

# 金额计算对比：float 二进制浮点有精度误差
print(0.1 + 0.2)
print(Decimal("0.1") + Decimal("0.2"))
```

#### 预期输出

```text
阿明 今年 22 岁
占比: 66.67%
序号: 0007
0.30000000000000004
0.3
```

#### 新手最容易踩的 2 个报错现场

- **坑 1**：`input()` 拿到的永远是字符串，直接 `age + 1` 会报 `TypeError: can only concatenate str (not "int") to str`。
- **坑 2**：用 `float` 算钱差几厘钱，或者用 `name == None` 判断空值（正确写法是 `is None`）。

```python
# ✗ 错误 1：input() 返回字符串，直接 +1 报 TypeError
age = input("年龄: ")
print(age + 1)

# ✗ 错误 2：用 float 算钱或用 == None 判断空值
total = 0.1 + 0.2
if name == None:
    pass

# ✓ 正确：显式转型 + 异常兜底 + Decimal + is None
try:
    age = int(input("年龄: ").strip())
    print(f"明年 {age + 1} 岁")
except ValueError:
    print("请输入整数年龄")

total = Decimal("0.10") + Decimal("0.20")
if name is None:
    pass
```

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 工程规范（选读）</summary>

Python 是**动态强类型**语言：变量无需事先声明类型，但不会随意把数字和字符串隐式拼在一起相加。

| 类型 | 示例 | 可变性 | 典型用途 |
| :--- | :--- | :--- | :--- |
| `int` | `42`, `-7`, `1_000_000` | 不可变 | 计数、ID、以“分”存储的金额 |
| `float` | `3.14`, `0.1` | 不可变 | 科学测量/比率（**禁止用于财务算钱**） |
| `Decimal` | `Decimal("19.90")` | 不可变 | 财务金额精确十进制计算 |
| `str` | `"阿明"`, `'ok'` | 不可变 | 文本、JSON 字段、路径名称 |
| `bool` | `True`, `False` | 不可变 | 条件开关（`bool` 是 `int` 子类） |
| `None` | `None` | 不可变 | 表示“空/缺失值”，用 `is None` 判断 |

**为什么 `Decimal("0.1")` 必须传字符串？** 如果写成 `Decimal(0.1)`，括号里的 `0.1` 会先被当成 `float` 产生二进制误差，再传进 `Decimal` 就已经晚了。也可以直接存整数“分”（如 1990 代表 19.90 元），运算最快且零误差。

</details>

**最小练习**：编写 BMI 计算脚本（`bmi = weight / (height ** 2)`），处理非法非数字输入并用 `f"{bmi:.1f}"` 保留一位小数。

---

### 第 4 课：条件判断、缩进规则与循环控制 `【零基础必修】`

Python 不使用 `{}` 花括号界定代码块，统一采用 **4 个空格缩进**。分支与循环覆盖 `if / elif / else`、`for ... in ...`、`range(start, stop, step)`、`while`、`break`、`continue` 以及循环的 `else` 子句（仅当循环未被 `break` 打断时执行）。

```python
scores = [58, 72, 91, 84]

# 用 enumerate 同时获取索引和元素，比 range(len(...)) 更清晰
for idx, score in enumerate(scores, start=1):
    if score >= 90:
        grade = "A"
    elif score >= 60:
        grade = "B"
    else:
        grade = "C"
    print(f"第 {idx} 位: {score} -> {grade}")

# 用 for-else 查找首个满足条件的元素
for s in scores:
    if s < 0:
        print("发现异常负数")
        break
else:
    print("全部成绩合法")
```

**预期输出**：

```text
第 1 位: 58 -> C
第 2 位: 72 -> B
第 3 位: 91 -> A
第 4 位: 84 -> B
全部成绩合法
```

**错误写法 vs 正确写法**：
```python
# ✗ 错误 1：混用 Tab 与空格触发 TabError
# ✗ 错误 2：冗余的布尔判断
if is_ready == True:
    pass

# ✗ 错误 3：用多层嵌套 if 堆积逻辑（箭头代码）
if user:
    if user.active:
        if user.verified:
            process(user)

# ✓ 正确：直接判真值 + 卫语句提前返回（Early Return）
if not user or not user.active or not user.verified:
    return
process(user)
```

编辑器统一配置“1 Tab = 4 个空格”，并在 Ruff 中开启缩进检查。

**最小练习**：实现 1–100 猜数字程序：每次提示“偏大 / 偏小”，最多 7 次，使用 `for ... else` 输出失败提示。

---

### 第 5 课：四大核心容器（`list` / `tuple` / `dict` / `set`） `【零基础必修】`

| 容器 | 示例 | 特性（有序 / 可变 / 可重复） | 查找复杂度 | 典型场景 |
| :--- | :--- | :--- | :--- | :--- |
| `list` | `[1, 2, 3]` | 有序 · 可变 · 可重复 | `in` 为 `O(n)` | 顺序清单、结果集 |
| `tuple` | `(10, 20)` | 有序 · 不可变 · 可重复 | `in` 为 `O(n)` | 坐标、多返回值、字典键 |
| `dict` | `{"id": 1}` | 插入序(3.7+) · 可变 · 键唯一 | 按键 `O(1)` | 索引表、JSON 对象、计数器 |
| `set` | `{"a", "b"}` | 无序 · 可变 · 元素唯一 | `in` 为 `O(1)` | 去重、白名单、交并差集 |

**引用与拷贝**：`b = a` 只增加了一个指向同一列表对象的标签，修改 `b` 会同步改动 `a`。浅拷贝使用 `a.copy()` 或 `a[:]`；包含嵌套列表/字典时使用 `copy.deepcopy(a)`。

```python
from collections import Counter

items = [1, 2, 2, 3, 3, 3]
unique_set = set(items)                  # 去重（无序）
unique_ordered = list(dict.fromkeys(items))  # 保序去重
counts = Counter(items)                  # Counter({3: 3, 2: 2, 1: 1})

user = {"id": 1, "name": "A"}
role = user.get("role", "guest")         # 键不存在时安全返回默认值
print(unique_ordered, counts, role)
```

**预期输出**：

```text
[1, 2, 3] Counter({3: 3, 2: 2, 1: 1}) guest
```

**错误写法 vs 正确写法**：
```python
# ✗ 错误 1：遍历列表时原地 remove，导致跳过紧邻元素
nums = [1, 2, 2, 3]
for n in nums:
    if n == 2:
        nums.remove(n)                   # 结果变成 [1, 2, 3]，漏删一个 2

# ✗ 错误 2：高频成员判断用 list（O(n)）
blocked_list = ["a", "b", "c", ...]
if user_id in blocked_list:
    pass

# ✓ 正确：过滤生成新列表；高频成员校验使用 set（O(1)）
nums = [n for n in nums if n != 2]
blocked_set = set(blocked_list)
if user_id in blocked_set:
    pass
```

**最小练习**：将 `["apple", "banana", "apple", "pear"]` 保序去重，并用 `Counter` 输出出现次数前 2 名。

---

### 第 6 课：推导式、切片与迭代工具（地道 Python 写法） `【核心必学】`

推导式（Comprehension）把“建空容器 → 循环 → 过滤 → 追加”压缩成可读的一行表达式；切片语法 `seq[start:stop:step]` 统一适用于 `list`、`tuple` 和 `str`（左闭右开）。

```python
users = [{"id": 1, "name": "A", "active": True}, {"id": 2, "name": "B", "active": False}]

evens = [x * 2 for x in range(10) if x % 2 == 0]         # 列表推导式
active_names = {u["id"]: u["name"] for u in users if u["active"]}  # 字典推导式
domains = {email.split("@")[1] for email in ["a@x.com", "b@x.com"]} # 集合推导式

items = [10, 20, 30, 40, 50]
first_two = items[:2]        # [10, 20]
last_three = items[-3:]      # [30, 40, 50]
reversed_str = "hello"[::-1] # "olleh"

# 大数据量求和时用生成器表达式 (...) 而非列表 [...]，避免分配整块内存
total_sq = sum(x * x for x in range(1_000_000))
print(evens, active_names, reversed_str, total_sq)
```

**预期输出**：

```text
[0, 4, 8, 12, 16] {1: 'A'} olleh 333332833333500000
```

**可读性约束**：推导式最多嵌套 1 层，且不把带副作用的函数调用（如发网络请求、写文件）塞进推导式；超过 80 字符或含复杂分支时拆回普通 `for` 循环。

**最小练习**：用一行列表推导式把 `["  a ", "B", "", "  c"]` 清理为 `["a", "b", "c"]`（过滤空串、去空格并转小写）。

---

### 第 7 课：函数、参数传递、类型标注（Type Hints）与作用域 `【核心必学】`

函数遵循“单一职责、输入明确、返回明确”原则。现代 Python（3.10+）支持 `X | Y` 联合类型与内置容器泛型（`list[str]`、`dict[str, int]`），配合 `mypy` / `pyright` / `Pylance` 可在运行前提前发现类型错误。

```python
from decimal import Decimal

def calc_discount(price: Decimal, rate: Decimal = Decimal("0.9")) -> Decimal:
    """按折扣计算折后金额（保留两位小数）。"""
    if not (Decimal("0") < rate <= Decimal("1")):
        raise ValueError("rate 必须在 (0, 1] 区间")
    return (price * rate).quantize(Decimal("0.01"))

def build_tags(tag: str, existing: list[str] | None = None) -> list[str]:
    result = list(existing) if existing is not None else []
    result.append(tag)
    return result

# 支持 *args（变长位置参数）与 **kwargs（变长关键字参数）
def log_event(event: str, /, *, level: str = "INFO", **fields: object) -> None:
    print(f"[{level}] {event} {fields}")
```

**错误写法 vs 正确写法**：
```python
# ✗ 错误：可变默认参数只初始化一次，跨调用会串数据
def add_item(item: str, box: list[str] = []) -> list[str]:
    box.append(item)
    return box
print(add_item("a"))  # ['a']
print(add_item("b"))  # ['a', 'b']  <-- 上次残留数据！

# ✓ 正确：默认值用 None，在函数体内新建容器
def add_item(item: str, box: list[str] | None = None) -> list[str]:
    if box is None:
        box = []
    box.append(item)
    return box
print(add_item("a"), add_item("b"))
```

**预期输出（修复后）**：

```text
['a'] ['b']
```

**LEGB 作用域查找顺序**：Local（函数内）→ Enclosing（外层嵌套函数）→ Global（模块顶层）→ Built-in（内置名称如 `len`、`list`）。不要把自定义变量命名为 `list`、`dict`、`str`、`id`、`type`，以免遮蔽内置函数。

**最小练习**：写出一个带完整类型标注的函数 `merge_defaults(user_cfg: dict[str, object], default_cfg: dict[str, object]) -> dict[str, object]`，不修改传入的原字典。

---

## 阶段二：工程基础、文件自动化与面向对象（第 8–14 课）

### 第 8 课：模块、包、导入机制与 `if __name__ == "__main__":` `【核心必学】`

把代码拆成职责清晰的模块（单个 `.py` 文件）与包（含 `__init__.py` 的目录），可显著降低维护成本。Python 导入时会执行目标模块的顶层代码，因此可独立运行的脚本入口须包裹在 `if __name__ == "__main__":` 内。

```python
# src/my_app/utils.py
def normalize_email(raw: str) -> str:
    return raw.strip().lower()

# src/my_app/main.py
from my_app.utils import normalize_email

def main() -> None:
    print(normalize_email("  Alice@Example.COM "))

if __name__ == "__main__":
    main()
```

**预期输出**（执行 `PYTHONPATH=src python -m my_app.main`）：

```text
alice@example.com
```

**常见导入坑点**：
- **循环导入（Circular Import）**：`a.py` 顶层 import `b.py`，`b.py` 顶层又 import `a.py`。解法是把共用数据结构抽到第三模块 `types.py` 或 `models.py`。
- **脚本名冲突**：把测试文件命名为 `json.py` 或 `httpx.py` 会遮蔽标准库/第三方库，运行直接报 `AttributeError: partially initialized module`。

**最小练习**：新建 `utils.py` 与 `main.py`，演练导入并在 `utils.py` 底部添加 `if __name__ == "__main__":` 做独立自检。

---

### 第 9 课：跨平台路径 `pathlib` 与 UTF-8 文件读写 `【核心必学】`

`pathlib.Path` 用 `/` 运算符自动适配 Windows（`\`）与 macOS/Linux（`/`），取代繁琐且易错的 `os.path.join` 字符串拼接。

```python
from pathlib import Path

base = Path("data")
target = base / "2026" / "notes.txt"
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text("你好 Python\n", encoding="utf-8")

text = target.read_text(encoding="utf-8")
md_files = sorted(base.rglob("*.md"))     # 递归查找所有 Markdown 文件
total_bytes = sum(p.stat().st_size for p in md_files)
print(f"找到 {len(md_files)} 个 md 文件，共 {total_bytes} 字节")

# 大文件逐行流式读取，避免一次性 .read() 撑爆内存
with target.open("r", encoding="utf-8") as f:
    for line in f:
        if "ERROR" in line:
            print(line.rstrip())
```

**预期输出**（假设目录内仅生成了 `notes.txt`）：

```text
找到 0 个 md 文件，共 0 字节
```

**错误写法 vs 正确写法**：
```python
# ✗ 错误 1：硬编码反斜杠路径 + Windows 未传 encoding 默认使用 GBK
f = open("data\\notes.txt", "r")
content = f.read()        # 含中文常抛 UnicodeDecodeError，且未关闭句柄

# ✓ 正确：Path + with 上下文 + 显式 encoding="utf-8"
p = Path("data") / "notes.txt"
with p.open("r", encoding="utf-8") as f:
    for line in f:
        process(line.rstrip("\n"))
```

**最小练习**：编写脚本统计指定目录下各后缀名（`.py` / `.md` / `.json`）的文件数量与总字节数。

---

### 第 10 课：JSON、CSV 与办公表格自动化（Excel 批处理） `【核心必学】`

结构化数据交换优先用标准库 `json`、`csv`，Excel 批处理使用 `openpyxl`（保样式/公式）或 `pandas`/`polars`（大表聚合清洗）。

```python
import csv
import json
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

# 读取 CSV 账单并按类别用 Decimal 精确汇总
totals: dict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
csv_path = Path("bills.csv")
with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
    for row in csv.DictReader(f):
        totals[row["category"]] += Decimal(row["amount"])

summary = {k: str(v) for k, v in sorted(totals.items())}
Path("summary.json").write_text(
    json.dumps(summary, ensure_ascii=False, indent=2),
    encoding="utf-8",
)
```

**预期输出**（生成 `summary.json` 示例）：

```json
{
  "餐饮": "128.50",
  "交通": "36.00"
}
```

**关键参数备忘**：
- `json.dumps(..., ensure_ascii=False)`：保留可读中文，不转义成 `\uXXXX`。
- `open(..., newline="", encoding="utf-8-sig")`：读写供 Windows Excel 打开的 CSV 时带 BOM，防止中文乱码与多余空行。
- 财务报表金额统一使用 `Decimal` 或整数“分”，序列化为字符串防止前端 JS `Number` 精度丢失。

**最小练习**：用上述模板构造 5 行测试 CSV，运行输出按类别汇总的 `summary.json`。

---

### 第 11 课：异常捕获、`logging` 日志与 IDE 断点调试 `【核心必学】`

工程代码用**具体异常类型**处理可预见错误，用 `logging` 模块替代散落各处的 `print()`（可按级别过滤、带时间戳、写入轮转文件）。

```python
import logging
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)
logger = logging.getLogger(__name__)

def read_config(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        logger.warning("配置文件不存在: %s", path)
        return None
    except PermissionError:
        logger.exception("无权限读取配置文件: %s", path)
        raise
```

**预期输出**（当目标文件不存在时）：

```text
2026-12-26 18:30:01,120 WARNING [__main__] 配置文件不存在: config.toml
```

**错误写法 vs 正确写法**：
```python
# ✗ 错误：裸 except 吞掉所有异常（含 KeyboardInterrupt / SyntaxError / Bug）
try:
    result = risky_call()
except:
    pass

# ✓ 正确：只捕获可恢复的具体异常，记录上下文日志；不可恢复则继续抛出
try:
    result = risky_call()
except (TimeoutError, ConnectionError) as exc:
    logger.warning("网络暂不可用，将降级处理: %s", exc)
    result = None
```

**日志安全约束**：禁止在日志中打印密码、API Key、身份证号、完整手机号或 Session Cookie；使用 `%s` 延迟格式化避免关闭 DEBUG 时仍执行无谓字符串拼接。

**调试技巧**：在 PyCharm / VS Code 行号左侧点红点设断点（F5 启动调试），重点看左侧 `Variables` 面板、`Call Stack` 调用栈，以及 `Step Over (F10)` / `Step Into (F11)`。

**最小练习**：给除法与文件读取函数加上 `ZeroDivisionError`、`FileNotFoundError` 捕获与 `logging` 输出。

---

### 第 12 课：面向对象、`@dataclass`、`Pydantic` 与魔术方法 `【核心必学】`

| 建模方式 | 适用场景 | 运行时校验 | 序列化 JSON |
| :--- | :--- | :--- | :--- |
| 普通 `class` | 含复杂状态与行为的对象（如连接池、状态机） | 手写 | 手写 |
| `@dataclass(frozen=True, slots=True)` | 内部轻量值对象（省样板 `__init__`/`__repr__`/`__eq__`） | 否（仅静态类型） | `dataclasses.asdict` |
| `Pydantic BaseModel` | 外部 API 入参、配置文件、LLM 结构化输出 | 是（强校验与类型转换） | `.model_dump_json()` |

```python
from dataclasses import dataclass
from pydantic import BaseModel, Field

@dataclass(frozen=True, slots=True)
class Lesson:
    title: str
    minutes: int
    done: bool = False

class UserPayload(BaseModel):
    name: str = Field(min_length=1, max_length=64)
    age: int = Field(ge=0, le=150)

item = Lesson(title="FastAPI 入门", minutes=30)
u = UserPayload.model_validate({"name": "阿明", "age": "22"})  # 自动校验并转型
print(item, u.model_dump())
```

**预期输出**：

```text
Lesson(title='FastAPI 入门', minutes=30, done=False) {'name': '阿明', 'age': 22}
```

**常见魔术方法**：`__repr__`（调试可读表示）、`__len__`（支持 `len(obj)`）、`__enter__/__exit__`（支持 `with` 管理资源）。

**最小练习**：定义一个不可变 `@dataclass` `Expense(category, amount_cents, note="")`，并编写 `UserPayload` 测试非法年龄抛 `ValidationError`。

---

### 第 13 课：正则表达式与文本清洗实战 `【核心必学】`

正则表达式适合提取格式规整的日志字段（IP、日期、状态码、错误号），**不适合硬解析复杂嵌套 HTML 或 JSON**（HTML 用 `selectolax`/`BeautifulSoup`，JSON 用 `json`）。

| 元字符 | 含义 | 示例 |
| :--- | :--- | :--- |
| `\d` / `\w` / `\s` | 数字 / 字母数字下划线 / 空白字符 | `\d{4}-\d{2}-\d{2}` |
| `+` / `*` / `?` | 1+ 次 / 0+ 次 / 0 或 1 次 | `[a-z]+` |
| `+?` / `*?` | 非贪婪匹配（尽量少吃字符） | `".*?"` |
| `(...)` / `(?:...)` | 捕获分组 / 非捕获分组 | `(?P<date>\d{4}-\d{2}-\d{2})` |
| `r"..."` | 原始字符串，防止反斜杠被 Python 提前转义 | `re.compile(r"\b\d+\.\d+\b")` |

```python
import re

LOG_RE = re.compile(r"(?P<date>\d{4}-\d{2}-\d{2})\s+(?P<level>INFO|WARN|ERROR)\s+(?P<msg>.+)")
line = "2026-12-26 ERROR timeout talking to db"
m = LOG_RE.search(line)
if m:
    print(m.groupdict())
```

**预期输出**：

```text
{'date': '2026-12-26', 'level': 'ERROR', 'msg': 'timeout talking to db'}
```

**性能与安全防坑**：复杂正则含嵌套量词如 `(a+)+$` 在特定输入下会触发指数级回溯（ReDoS，CPU 100% 卡死）。高频匹配务必用 `re.compile()` 预编译并避免嵌套量词。

**最小练习**：编写正则提取多行 Nginx 日志里的日期与 HTTP 状态码（3 位数字）。

---

### 第 14 课：装饰器、生成器（`yield`）与上下文管理器 `【进阶精通】`

- **装饰器**：在不修改原函数内部代码的前提下，外包一层计时、重试、鉴权或缓存（`functools.lru_cache`）逻辑；使用 `@functools.wraps(fn)` 保留原函数名与文档字符串。
- **生成器（`yield`）**：按需逐条产出结果，处理 10 GB 日志文件仅占几 MB 内存。
- **上下文管理器**：用 `with` 保证文件、锁、数据库连接在异常发生时也能可靠释放。

```python
import functools
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

def timer(fn):
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        t0 = time.perf_counter()
        try:
            return fn(*args, **kwargs)
        finally:
            print(f"{fn.__name__} 耗时 {(time.perf_counter() - t0) * 1000:.2f} ms")
    return wrapper

def iter_errors(log_path: Path) -> Iterator[str]:
    with log_path.open("r", encoding="utf-8") as f:
        for line in f:
            if "ERROR" in line:
                yield line.rstrip()

@contextmanager
def step(name: str):
    print(f"[start] {name}")
    try:
        yield
    finally:
        print(f"[end]   {name}")
```

**最小练习**：给一个求和函数挂上 `@timer` 装饰器，确认 `fn.__name__` 未变成 `"wrapper"`。

---

## 阶段三：网络、Web 后端、并发与测试（第 15–21 课）

### 第 15 课：HTTP 客户端 `httpx` / `requests` 与合规采集底线 `【核心必学】`

`httpx` 支持同步/异步双模式、HTTP/2 以及连接/读取/写入/连接池四段细粒度超时，是现代 Python 调 API 的主力客户端。

```python
import httpx

def fetch_json(url: str) -> dict:
    timeout = httpx.Timeout(connect=5.0, read=10.0, write=5.0, pool=5.0)
    headers = {"User-Agent": "MyAppClient/1.0 (+contact: ops@example.invalid)"}
    with httpx.Client(timeout=timeout, headers=headers, follow_redirects=True) as client:
        resp = client.get(url)
        resp.raise_for_status()          # 非 2xx/3xx 主动抛 HTTPStatusError
        return resp.json()
```

**错误写法 vs 正确写法**：
```python
# ✗ 错误：不设 timeout（目标服务器卡住会永久阻塞进程）且不校验状态码
data = requests.get("https://api.example.com/status").json()

# ✓ 正确：显式 timeout + raise_for_status() + 复用 Client 连接池
```

**合规底线**：

- 抓取公开网页前必须检查 `robots.txt` 与服务条款（ToS），控制低并发与请求间隔，遵守《个人信息保护法》（PIPL）。
- 严禁绕过登录墙、付费墙、验证码或采集非公开个人隐私（系统展开详见 [《合法数据采集与自动化》](../web-scraping-compliance-course/合法数据采集与自动化_Playwright_Scrapy与合规红线教程.html)）。

**最小练习**：给 `fetch_json` 增加 `429` 退避等待（优先读取响应头 `Retry-After`）与 `5xx` 最多 2 次重试。

---

### 第 16 课：FastAPI 现代后端入门（自带 OpenAPI/Swagger 文档） `【核心必学】`

FastAPI 基于 ASGI（`uvicorn`）与 `Pydantic`，用类型标注同时实现请求校验、序列化与 `/docs` 交互文档。

```python
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

app = FastAPI(title="Todo API", version="1.0.0")
_store: dict[int, str] = {}
_next_id = 1

class TodoIn(BaseModel):
    title: str = Field(min_length=1, max_length=120)

@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

@app.get("/search")
def search(q: str = Query(min_length=1, max_length=50)) -> list[dict]:
    return [{"id": k, "title": v} for k, v in _store.items() if q.lower() in v.lower()]

@app.post("/todos", status_code=201)
def create_todo(item: TodoIn) -> dict:
    global _next_id
    tid = _next_id
    _next_id += 1
    _store[tid] = item.title.strip()
    return {"id": tid, "title": _store[tid]}

@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: int) -> dict[str, int]:
    if todo_id not in _store:
        raise HTTPException(status_code=404, detail="Todo not found")
    del _store[todo_id]
    return {"deleted": todo_id}
```

启动开发服务：`uvicorn main:app --reload --port 8000`；访问 `http://127.0.0.1:8000/docs` 即可调试接口。

**预期输出（终端启动日志）**：

```text
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process using WatchFiles
INFO:     Application startup complete.
```

访问 `http://127.0.0.1:8000/health` 返回 JSON：`{"status":"ok"}`。

**最小练习**：补充 `PATCH /todos/{todo_id}` 更新标题接口，并测试传空标题时 FastAPI 返回的 `422` 响应结构。

---

### 第 17 课：连接 SQLite / PostgreSQL（参数化查询与防 SQL 注入） `【核心必学】`

SQL 注入是 Web 安全高危漏洞。SQL 引擎需要区分“指令结构”与“用户输入数据”，必须通过**参数化占位符**（SQLite 用 `?`，PostgreSQL/SQLAlchemy 用 `:name` 或 `%s`）或 ORM 传递业务参数。

**错误写法 vs 正确写法**：
```python
# ✗ 错误：f-string 拼接 SQL，输入 "' OR '1'='1" 即泄漏全表
user_email = "' OR '1'='1"
sql = f"SELECT id, email FROM users WHERE email = '{user_email}'"
conn.execute(sql)

# ✓ 正确：参数化占位符，输入永远只被当作字面量值处理
conn.execute("SELECT id, email FROM users WHERE email = ?", (user_email,))
```

生产关系库推荐 SQLAlchemy 2.x（`select()` + `Session` 上下文）与 Alembic 数据库迁移。数据库服务默认仅绑定内网地址（`127.0.0.1` 或私网网卡），禁止将数据库端口暴露至公网。

**最小练习**：用标准库 `sqlite3` 建 `books(id, title, price_cents)` 表（价格用整数“分”存），完成参数化增删改查。

---

### 第 18 课：并发三选一：多线程 / 多进程 / `asyncio` `【进阶精通】`

| 任务类型 | 瓶颈特征 | 推荐方案 | 原因 |
| :--- | :--- | :--- | :--- |
| IO 密集（大量并发连接） | 等待网络/API/数据库 | `asyncio` + `httpx.AsyncClient` | 单线程事件循环切换开销极低 |
| IO 密集（同步老库） | `requests`、阻塞驱动 | `ThreadPoolExecutor` | 等待 IO 时会释放 GIL |
| CPU 密集 | 图像处理、数值计算、压缩 | `ProcessPoolExecutor` / C/Rust 扩展 | 绕过 CPython GIL 真正多核并行 |

```python
import asyncio
import httpx

async def fetch_one(client: httpx.AsyncClient, url: str) -> int:
    resp = await client.get(url)
    return resp.status_code

async def fetch_all(urls: list[str]) -> list[int]:
    async with httpx.AsyncClient(timeout=10.0) as client:
        # 使用 Semaphore 限制并发上限，避免打满目标或本地连接池
        sem = asyncio.Semaphore(5)
        async def bounded(u: str) -> int:
            async with sem:
                return await fetch_one(client, u)
        return await asyncio.gather(*(bounded(u) for u in urls))
```

**常见误区**：在 `async def` 路由或协程里调用 `time.sleep()` 或同步 `requests.get()` 会阻塞整个事件循环，让所有并发请求一起卡死。异步函数内改用 `await asyncio.sleep()` 和 `httpx.AsyncClient`。

**最小练习**：用 `asyncio.gather` 并发 5 个 `asyncio.sleep(1)` 任务，实测总耗时接近 1 秒而非 5 秒。

---

### 第 19 课：自动化测试（`pytest`）与代码质量门禁（`ruff`） `【核心必学】`

`pytest` 让测试用例以 `test_` 开头并直接使用原生 `assert` 断言；`ruff`（Rust 实现）在毫秒级完成 Lint 检查与代码格式化，替代传统的 `flake8`、`black` 与 `isort` 组合。

```python
# tests/test_discount.py（按需在需要测试时编写）
from decimal import Decimal
import pytest
from my_app.pricing import calc_discount

@pytest.mark.parametrize("price,rate,expected", [
    ("100.00", "0.9", "90.00"),
    ("19.99", "0.5", "10.00"),
])
def test_calc_discount(price: str, rate: str, expected: str) -> None:
    assert calc_discount(Decimal(price), Decimal(rate)) == Decimal(expected)

def test_invalid_rate_raises() -> None:
    with pytest.raises(ValueError):
        calc_discount(Decimal("100.00"), Decimal("1.5"))
```

常用工程命令：
```bash
ruff check .          # 静态检查（未使用变量、危险默认值、导入顺序等）
ruff format .         # 一键统一代码格式
mypy src/             # 静态类型校验
pytest -q             # 运行测试套件
```

**预期输出（全部通过示例）**：

```text
All checks passed!
3 passed in 0.03s
```

**最小练习**：在 `pyproject.toml` 中添加 `[tool.ruff]` 规则集（如 `line-length = 100`、`select = ["E", "F", "I", "B"]`）。

---

### 第 20 课：配置安全、`.env` 与 API Key 管理 `【核心必学】`

密钥（API Key、数据库密码、JWT Secret）硬编码进源码或提交到 Git，属于高危泄漏事故——哪怕事后删除提交，历史 commit 记录仍可被扫描工具抓取。

```python
# src/my_app/settings.py — 使用 pydantic-settings 统一管理并启动即校验配置
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    database_url: str
    openai_api_key: str = ""
    request_timeout_sec: float = 10.0

settings = Settings()
```

工程检查清单：
- `.gitignore` 中包含 `.env`、`*.pem`、`*.key`、`auth_state.json`。
- 仓库仅提交 `.env.example`（如 `DATABASE_URL=postgresql://user:pass@localhost:5432/app` 占位模板）。
- 一旦密钥意外推送到远端仓库，第一动作是在云平台/API 后台**立即吊销并轮换密钥**，再清理 Git 历史（详见 **[AI Agent 工具实战使用](../ai-agent-usage-guide/AI_Agent_与编程工具实战使用全套教程.html)**）。

**最小练习**：编写 `.env.example` 并用 `os.environ.get("LOG_LEVEL", "INFO")` 实现带安全默认值的配置读取。

---

### 第 21 课：定时任务、命令行工具（`argparse` / `typer`）与打包分发 `【进阶精通】`

自动化脚本加上命令行参数与 `--dry-run` 预演模式，能大幅降低误删/误改文件的风险。

```python
import argparse
from pathlib import Path

def main() -> None:
    parser = argparse.ArgumentParser(description="批量给文件名加前缀")
    parser.add_argument("--dir", type=Path, required=True, help="目标目录")
    parser.add_argument("--prefix", required=True, help="要添加的前缀")
    parser.add_argument("--dry-run", action="store_true", help="仅预览，不实际重命名")
    args = parser.parse_args()

    for p in sorted(args.dir.iterdir()):
        if not p.is_file():
            continue
        target = p.with_name(f"{args.prefix}{p.name}")
        print(f"{p.name} -> {target.name}")
        if not args.dry_run:
            p.rename(target)

if __name__ == "__main__":
    main()
```

**预期输出**（假设 `./demo` 下有 `a.txt` 与 `b.txt`，执行 `python rename.py --dir ./demo --prefix 2026_ --dry-run`）：

```text
a.txt -> 2026_a.txt
b.txt -> 2026_b.txt
```

**分发方式选型**：
- **开发者用户**：打包为 Wheel 并通过 `uvx` 或 `pipx` 一键运行，不污染全局环境。
- **非技术桌面用户**：`PyInstaller --onefile` 生成单文件可执行程序（不是交叉编译，须分别在 Windows / macOS / Linux 目标系统构建）。
- **周期定时任务**：Linux 用 `cron` 或 `systemd timer`，Windows 用“任务计划程序”。

**最小练习**：执行 `--dry-run` 验证重命名预览逻辑不会修改任何真实文件。

---

## 阶段四：数据、AI 工程衔接与求职（第 22–26 课）

### 第 22 课：数据分析三件套鸟瞰（NumPy / Pandas / Matplotlib） `【看方向选学】`

```text
原始 CSV / Excel / SQL
       │
       ▼
  NumPy（底层连续内存数组 / 向量化矩阵计算，
         替代慢速 Python for 循环）
       │
       ▼
  Pandas / Polars（带列名与索引的二维表：
         缺失值清洗、groupby 透视、merge 关联）
       │
       ▼
  Matplotlib / Seaborn（柱状图 / 折线图 / 箱线图：
         按业务问题选图，禁用误导性 3D 饼图）
```

```python
import pandas as pd

df = pd.read_csv("sales.csv")
clean = df.dropna(subset=["category", "amount"])
report = (
    clean.groupby("category", as_index=False)["amount"]
    .sum()
    .sort_values("amount", ascending=False)
)
print(report.head(10))
```

**预期输出**（示例销售汇总表）：

```text
  category   amount
0      数码  12500.0
1      日用   4320.5
```

**选型要点**：数据量在几百 MB 以内用 `Pandas` 生态最全；单机数 GB 大表且追求低内存与多线程提速时优先选 `Polars`。

**最小练习**：梳理销售表清洗 3 步（检查空值与重复行 → 修正数据类型与异常负值 → 按月与品类分组汇总）。

---

### 第 23 课：Python 对接大模型 API 与 AI 工程衔接 `【核心必学】`

调用 LLM HTTP 接口与普通业务 API 一样，核心工程防线包括：**明确超时、指数退避重试（针对 `429`/`5xx`）、Token 上限预算、Pydantic 结构化输出校验、以及密钥走环境变量**。

```python
import asyncio
import random
import httpx
from pydantic import BaseModel

class SummaryOut(BaseModel):
    topic: str
    bullets: list[str]

async def post_with_backoff(
    client: httpx.AsyncClient,
    url: str,
    payload: dict,
    headers: dict[str, str],
    max_attempts: int = 3,
) -> dict:
    for attempt in range(1, max_attempts + 1):
        resp = await client.post(url, json=payload, headers=headers, timeout=30.0)
        if resp.status_code == 200:
            return resp.json()
        if resp.status_code in (429, 500, 502, 503, 504) and attempt < max_attempts:
            delay = (2 ** attempt) + random.uniform(0.1, 0.5)
            await asyncio.sleep(delay)
            continue
        resp.raise_for_status()
    raise RuntimeError("unreachable")
```

进阶主题（RAG、工具调用 Function Calling、MCP 协议、Agent Evals 评测）直接衔接 **[AI Agent 开发（72 课）](../ai-agent-course/AI_Agent_零基础到就业全套教程.html)**。

**最小练习**：写出解析 LLM 返回 JSON 字符串并捕获 `pydantic.ValidationError` 降级处理的流程伪代码。

---

### 第 24 课：Linux 部署、Docker 化与反向代理 `【进阶精通】`

容器化部署 Python Web 应用遵循三原则：**轻量基础镜像（`slim`）、依赖层与代码层分离（利用构建缓存）、非 root 用户运行**。

```dockerfile
FROM python:3.12-slim

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

# 先复制依赖清单安装，业务代码改动时无需重装全部第三方库
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/
RUN useradd --create-home appuser
USER appuser

EXPOSE 8000
CMD ["uvicorn", "src.my_app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

生产环境前置于 Nginx 或 Caddy 反向代理之后，由代理层终止 HTTPS/TLS、设置请求体大小上限与访问限流，并使用 `systemd` 或 Docker `restart: unless-stopped` 守护进程。

**最小练习**：核查 Dockerfile 中为何必须把 `pip install` 置于 `COPY src/ .` 之前，并确认是否创建了 `.dockerignore`（排除 `.venv/`、`.git/`、`.env`）。

---

### 第 25 课：Python 求职高频考点清单 `【求职考证】`

| 考点 | 核心回答要点 |
| :--- | :--- |
| 可变 vs 不可变 | `list`/`dict`/`set` 可变（原址改，不可做字典键）；`int`/`str`/`tuple` 不可变 |
| `==` vs `is` | `==` 比较值相等，`is` 比较内存对象身份（`None` 判断只用 `is None`） |
| 浅拷贝 vs 深拷贝 | `copy()` 只拷贝外层容器引用；`deepcopy()` 递归复制内部嵌套可变对象 |
| 可变默认参数坑 | 默认值在函数定义时求值一次，须改为 `None` 后函数内新建 |
| GIL 与并发选型 | CPython 下同一时刻单线程执行字节码；IO 密集用 `asyncio`/线程，CPU 密集用多进程 |
| 装饰器 / 生成器 | 装饰器为闭包包装增强（加 `wraps`）；生成器 `yield` 惰性求值省内存 |
| 虚拟环境与工程化 | `uv`/`venv` + 锁文件 + `ruff` + `mypy` + `pytest` |
| SQL 与 API 安全 | 参数化占位符防注入、`Decimal`/整数分存钱、`timeout`、`.env` 不入库 |

**最小练习**：手写解释 `a = [1, 2]; b = [1, 2]` 时 `a == b`（`True`）与 `a is b`（`False`）的结果差异，以及 `x = None; x is None` 的原因。

---

### 第 26 课：毕业实战与作品集路线 `【求职考证】`

简历上 1 个可运行、可复现的工程项目优于 10 个零散 Demo。推荐二选一落地：
1. **自动化日志/账单分析 + FastAPI 看板**：CSV/日志导入（流式读取 + `Decimal` 汇总）→ SQLite/PostgreSQL 参数化存储 → FastAPI 分页查询与聚合接口 → `Dockerfile` + `README`。
2. **个人技术文档 RAG 检索工具**：文档切片 → SQLite FTS5 或向量混合检索 → FastAPI 接口 + 命令行入口 → 超时重试与结构化引用输出。

作品集交付检查清单：
- `pyproject.toml` + `uv.lock`（或锁定版本的 `requirements.txt`）
- `.env.example` + 干净的 `.gitignore`（不含真实密钥与 `.venv/`）
- `ruff check` 无报错、核心逻辑附 `pytest` 测试记录
- `Dockerfile` 与含运行步骤/架构图/API 示例的 `README.md`

**最小练习**：确定主攻方向（Web 后端 / 自动化数据 / AI 工程），列出未来 4 周每周可验收的 1 个最小里程碑。

---

> **配套实战工程**：[backend-auth-outbox-starter](../../projects/backend-auth-outbox-starter/README.md) 可直接运行。建议动手：精读 server.py，再扩展一条带审计和回滚的业务流程。

#### Lv1｜零基础最小版（10 分钟跑通）

**做什么**：把几张消费小票写入内存 SQLite，用 `Decimal` 精确汇总分类金额，并输出可直接放进作品集 README 的 JSON。

最低版本：`Python 3.12+`（示例使用标准库，以官方最新文档为准）。建目录并创建文件：

```bash
mkdir receipt-report && cd receipt-report
```

完整代码 `ledger_report.py`：

```python
from decimal import Decimal, InvalidOperation
import json
import sqlite3

RAW_ROWS = [
    ("2026-12-01", "food", "42.50"),
    ("2026-12-01", "transport", "8.00"),
    ("2026-12-02", "food", "16.90"),
]

def to_cents(value: str) -> int:
    # 金额先转 Decimal 再转整数分，不能用 float 让 0.1 累加漂移污染报表
    try:
        amount = Decimal(value).quantize(Decimal("0.01"))
    except InvalidOperation as error:
        raise ValueError(f"invalid amount: {value}") from error
    if amount <= 0:
        raise ValueError("amount must be positive")
    return int(amount * 100)

def load(rows):
    db = sqlite3.connect(":memory:")
    db.execute("""
        CREATE TABLE entries (
          id INTEGER PRIMARY KEY,
          spent_on TEXT NOT NULL,
          category TEXT NOT NULL,
          cents INTEGER NOT NULL CHECK(cents > 0)
        )
    """)
    # 批量写入与 VALUES 绑定让输入始终是数据，不参与 SQL 文本拼接
    db.executemany(
        "INSERT INTO entries(spent_on, category, cents) VALUES (?, ?, ?)",
        [(day, category, to_cents(amount)) for day, category, amount in rows],
    )
    return db

db = load(RAW_ROWS)
rows = db.execute(
    "SELECT category, SUM(cents) AS total FROM entries GROUP BY category ORDER BY category"
).fetchall()
report = {category: f"{Decimal(total) / 100:.2f}" for category, total in rows}
print(json.dumps(report, ensure_ascii=False, separators=(",", ":")))
```

运行命令：`python ledger_report.py`

预期输出：

```json
{"food":"59.40","transport":"8.00"}
```

**故意改错**：把一条金额改成 `"abc"`，程序抛出 `ValueError: invalid amount: abc`；原因是脏输入绕过金额解析进入账本；修法：在入口拒绝并记录原始行号，修正数据后再导入，不能默认当 0。

#### Lv2｜进阶升级（正规大厂目录结构）

```text
receipt-workbench/
├── app/{api,services,repositories,schemas,core}/
├── cli/import_csv.py
├── migrations/001_entries.sql
├── tests/{unit,integration}/
├── pyproject.toml
└── .github/workflows/python.yml
```

| 层 | 职责 | 关键约束 |
|---|---|---|
| CLI/API | 接收文件或查询参数 | 流式读取，拒绝超大单行 |
| Service | 校验、分类、汇总口径 | 金额只用整数分或 Decimal |
| Repository | 参数化写入与事务 | 批量大小有界，失败整体回滚 |

关键增量 `services/import_ledger.py`：流式导入、逐行校验、单事务提交。

```python
import csv
from decimal import Decimal, InvalidOperation

def parse_amount(text: str) -> int:
    try:
        cents = int(Decimal(text).quantize(Decimal("0.01")) * 100)
    except InvalidOperation as error:
        raise ValueError("bad amount") from error
    if cents <= 0:
        raise ValueError("non-positive amount")
    return cents

def import_csv(path: str, repository, max_rows: int = 100_000) -> int:
    # 逐行读取并限制总量，大文件不会一次塞进内存拖垮服务
    with open(path, encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        batch = []
        for line_no, row in enumerate(reader, start=2):
            if line_no - 1 > max_rows:
                raise ValueError("too many rows")
            try:
                item = (row["date"], row["category"].strip(), parse_amount(row["amount"]))
            except (KeyError, ValueError) as error:
                raise ValueError(f"line {line_no}: {error}") from error
            batch.append(item)
    # 全部行先校验，再在一个事务里提交，避免半份报表污染账本
    repository.replace_batch(batch)
    return len(batch)
```

#### Lv3｜准上线加固门禁（5 项）

- **配置与依赖**：`pyproject.toml` 锁定直接依赖范围并生成锁文件；数据库 URL、加密密钥从环境变量读取，仓库只留 `.env.example`，虚拟环境、缓存和真实账单样本进 `.gitignore`。
- **可观测与脱敏**：导入批次号贯穿 CLI、日志与错误报告；日志记录文件名哈希、行号、耗时和拒绝原因，不打印完整卡号、手机号或商户私密备注。
- **稳定性**：文件大小、行数和字段长度均有上限；批量写入用事务和幂等批次键，失败可安全重放；请求外部服务设置超时与有限退避，SIGTERM 时停止领取新批次。
- **安全**：SQL 全参数化，上传目录与文件名隔离，禁止按用户输入拼接路径；查询权限按账本所有者过滤，报表导出前再次脱敏。
- **CI 与回滚**：流水线运行 ruff、类型检查和单元测试；每批导入生成版本号与计数摘要，发布失败时回退代码并依据批次键撤销未确认批次。
- **可测验收**：① 十万行内正常文件导入后分类合计与逐行 Decimal 对账一致，非法第 N 行报出精确行号；② 同一批次执行两次不会重复记两笔账，数据库中断后无半批数据。
- 简历量化句：交付流式账单分析工具，精确处理 10 万笔、错账 0 笔，导入耗时从 12 秒降到 3 秒，异常行定位到具体文件与行号。

## 附录

### 附录 A：三端 Python 环境命令速查

| 操作 | Windows (PowerShell) | macOS | Linux (Ubuntu/Debian) |
| :--- | :--- | :--- | :--- |
| 安装 Python | `winget install Python.Python.3.12` | `brew install python` | `sudo apt install -y python3 python3-venv python3-pip` |
| 建环境 | `python -m venv .venv` | `python3 -m venv .venv` | `python3 -m venv .venv` |
| 激活环境 | `.\.venv\Scripts\Activate.ps1` | `source .venv/bin/activate` | `source .venv/bin/activate` |
| 退出环境 | `deactivate` | `deactivate` | `deactivate` |
| 装 `uv` | `winget install astral-sh.uv` | `brew install uv` | 官方安装脚本或 `pipx install uv`（以官方最新文档为准） |

### 附录 B：高频报错排查表

| 报错信息 | 常见根因 | 排查与修复 |
| :--- | :--- | :--- |
| `ModuleNotFoundError` | 包未装入当前激活的 `.venv` | 运行 `python -c "import sys; print(sys.executable)"` 核对解释器路径 |
| `UnicodeDecodeError: 'gbk'` | Windows 下未指定 UTF-8 编码 | `open()` / `read_text()` 显式传 `encoding="utf-8"` |
| `IndentationError` / `TabError` | 缩进不一致或混用 Tab/空格 | 统一 4 空格缩进，用 `ruff format` 自动修复 |
| `AttributeError: 'NoneType' object ...` | 前置函数返回了 `None` 未判空 | 检查函数是否漏写 `return`，或调用方补 `is None` 分支 |
| `KeyError: 'foo'` | 字典不含目标键 | 使用 `.get("foo", default)` 或先用 `if "foo" in d:` 校验 |
| `TypeError: unhashable type: 'list'` | 把 `list`/`dict` 当成 `dict` 键或 `set` 元素 | 改用不可变的 `tuple` 或 `frozenset` |
| `JSONDecodeError` | 响应体非 JSON（如 502 HTML 页）或为空 | 先 `resp.raise_for_status()` 并检查 `Content-Type` |
| `TypeError: Object of type Row is not JSON serializable` | 直接返回了 `sqlite3.Row` | 显式转换为 `dict(r)` |
| `ResourceWarning: unclosed database` | `with conn:` 仅管理事务不关连接 | 用 `from contextlib import closing` 包裹连接 |
| `422 Unprocessable Entity` | 请求体字段名/类型不符合 Pydantic 模型 | 查看响应 JSON 中的 `detail[].loc` 定位字段 |
| `RuntimeWarning: coroutine '...' was never awaited` | 调用 `async def` 漏写 `await` | 补充 `await` 或通过 `asyncio.run(...)` 运行 |
| `sqlite3.OperationalError: database is locked` | 未开 WAL 或长事务持锁 | 初始化开启 `PRAGMA journal_mode=WAL; busy_timeout=5000;` |

### 附录 C：完整可运行实战骨架（FastAPI + SQLite + 参数化查询 + 自动化测试）

将下面 2 个文件置于空目录即可运行“接口校验 → 参数化防 SQL 注入 → 连接自动关闭 → 自动化测试”闭环（进阶完整版参考仓库 `projects/taskhub-fullstack/`）：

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
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.execute("PRAGMA busy_timeout = 5000;")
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
    clean = body.title.strip()
    if not clean:
        raise HTTPException(status_code=422, detail="标题不能为空白")
    with closing(sqlite3.connect(DB)) as conn, conn:
        # 使用 ? 占位符参数化，禁止 f-string 拼接 SQL
        cur = conn.execute("INSERT INTO notes (title) VALUES (?)", (clean,))
        return {"id": cur.lastrowid, "title": clean}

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

运行测试：`python -m unittest test_notes -v`；启动服务：`uvicorn app:app --reload --port 8000`（打开 `http://127.0.0.1:8000/docs`）。

**预期输出（测试通过示例）**：

```text
test_create_then_list (test_notes.NotesApiTest) ... ok
test_delete_missing_returns_404 (test_notes.NotesApiTest) ... ok
test_empty_title_rejected (test_notes.NotesApiTest) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.042s

OK
```

#### R3 定向补强 · python-zero-to-job

##### 学习方法：让解释器暴露每个误解
每个语法点先在 REPL 做最小实验，再写成一个带类型标注的小函数；同时打印输入、输出与异常，而不是只看教程运行截图。例如学习可变默认参数时，分别调用函数两次，观察列表是否共享；学习文件读取时检查编码与关闭动作。随后把函数放进独立虚拟环境，从另一个工作目录导入，确认包路径不依赖当前目录。假学习是复制一段循环却说不清迭代对象何时耗尽，或者一直全局安装包。每周围绕一个输入清洗任务完成“复现失败、定位、修复、回归”记录，能解释为什么用 `Decimal` 而非二进制浮点数、为什么异常要分层处理，才是真正掌握。

## 实战要点与随身工具箱

### 一、核心实战 3 条要点
1. 每个项目独立维护虚拟环境与锁文件（首选 `uv` + `pyproject.toml` + `uv.lock`），不往系统全局环境安装业务依赖。
2. 规避两大常见缺陷：默认参数不用可变对象（统一 `x: list | None = None`）；遍历列表时不原地 `.remove()`。
3. 工程标配四件套：类型标注（`mypy`/`pyright`）、`ruff` 检查格式化、`pathlib.Path` 跨平台路径、外部 HTTP 请求显式 `timeout=`。

### 二、常见问题排查顺序
1. 依赖/导入报错 → 先核对 `sys.executable` 是否指向当前项目 `.venv`。
2. 中文读写异常 → 检查 `encoding="utf-8"`（CSV 对 Excel 可用 `utf-8-sig`）。
3. 财务/金额误差 → 将 `float` 替换为 `Decimal` 或整数“分”。
4. 大文件内存飙升 → 将 `.read()` / `.readlines()` 改为逐行迭代或生成器 `yield`。

### 三、随身工具箱与组合用法
- `uv`：Python 版本管理 + 虚拟环境 + 极速包安装与锁文件。
- `ruff`：毫秒级静态检查与统一格式化。
- `pytest` + `py-spy`：自动化测试与低侵入生产性能火焰图剖析。

> **组合流程**：`uv init` 建环境并锁依赖 → `ruff check` 与 `ruff format` 保持规范 → 关键业务补类型标注与单元测试。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`CSV`** | Comma-Separated Values | 逗号分隔纯文本表格，Excel 和代码都能直接读写 |
| **`HTTP`** | HyperText Transfer Protocol | 网页明文传输协议，浏览器和服务器沟通的基础规则 |
| **`LLM`** | Large Language Model | 大语言模型，擅长理解和生成文字与代码 |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
| **`GIL`** | Global Interpreter Lock | Python 全局解释器锁，限制 CPU 密集多线程跑满多核 |
| **`WAL`** | Write-Ahead Logging | 预写日志：改数据前先写顺序日志，防断电丢数据 |
| **`UTF-8`** | Unicode Transformation Format 8-bit | 全球通用文字编码，保存文本和代码默认选它防中文乱码 |
| **`RAG`** | Retrieval-Augmented Generation | 检索增强生成：先搜私域资料再让 AI 照着答，少瞎编 |
| **`TLS`** | Transport Layer Security | 传输层安全加密协议，给网络连接上锁（SSL 的现代版） |
| **`SDK`** | Software Development Kit | 软件开发工具包：打包好可直接调用的代码库与文档 |
| **`PIPL`** | Personal Information Protection Law | 《个人信息保护法》：处理个人隐私的中国法律红线 |
| **`PATH`** | 环境变量 PATH | 系统查找可执行命令的目录清单；报“找不到命令”常因没加进它 |

## 专题精修：Python 全栈基础的关键判据与可复现验收

### 现行基线

- 以 python.org 当前稳定 Python 3 版本及团队锁定版本为基线；环境优先 venv 或 uv，启用现代类型标注与路径对象。教学主线覆盖 Python 3.10+ 的结构化模式匹配，CPython 3.13 的 free-threaded 能力仍按实验构建与生态兼容性单独评估。

### 版本与高风险纠偏

- Guido van Rossum 创建 Python；安装页勾选项是 Add python.exe to PATH，IDE 指集成开发环境。
- CPython 中 GIL 限制同一进程内多个线程并行执行 Python 字节码：线程适合 I/O 并发，CPU 密集型任务优先多进程；Python 3.13 free-threaded 构建需要单独验证。
- dict 自 Python 3.7 起保持插入顺序；dict/set 的键或元素必须可哈希，list、dict、set 不能直接作为键。
- for 循环不创建块级作用域，循环变量在循环结束后仍留在当前函数或模块作用域。
- 两个整数做整除精确写为 `90 // 20 == 4`，结果仍是 int；出现 float 操作数时才得到浮点结果。
- 文本模式 open(..., encoding="utf-8").read(10) 读取 10 个字符；二进制模式 read(10) 才按 10 个字节读取。
- 正则字符范围写 [a-zA-Z]，不能写包含多余 ASCII 符号区间的错误范围；裸 except 会捕获 KeyboardInterrupt 与 SystemExit，应捕获具体异常。

### 易混概念对照

| 易混概念 A | 易混概念 B | 核心区别 | 实战取舍 |
| :--- | :--- | :--- | :--- |
| list | tuple | list 可增删且不可哈希，适合同类元素的动态序列 | tuple 结构固定、元素可哈希时可作为 dict 键。 |
| == 值相等 | is 身份相同 | == 调用 __eq__ 比较值，is 比较是否同一对象 | 单例与 None 才通常用 is。 |
| sorted() | list.sort() | sorted 接受任意可迭代对象并返回新列表 | list.sort 只作用于 list、原地修改并返回 None。 |
| 多线程并发 | 多进程并行 | 线程共享进程内存，适合等待型 I/O | 进程隔离内存并可跨 CPU 核执行，代价是序列化与启动成本。 |
| def | async def | def 可被同步调用或返回 awaitable | async def 调用产生协程对象，必须在事件循环中 await 或调度。 |

### 术语核对

| 术语 | 英文全称 | 工程含义 |
| :--- | :--- | :--- |
| CPython | CPython Reference Interpreter | 最常用的 Python 官方解释器实现 |
| GIL | Global Interpreter Lock | CPython 解释器内的全局互斥锁 |
| REPL | Read-Eval-Print Loop | 逐行读取、执行并显示结果的交互环境 |
| MRO | Method Resolution Order | 多继承时按 C3 线性化寻找方法的顺序 |
| PEP | Python Enhancement Proposal | Python 语言与工程演进提案 |
| venv | Virtual Environment | 隔离解释器与第三方包的本地目录环境 |

### 最小验证命令

```bash
python --version
# 预期：显示项目约定的 Python 3 版本
python -m venv .venv
# 预期：生成隔离环境目录且无报错
python -m unittest -q
# 预期：输出 Ran N tests 与 OK
python -m compileall -q src
# 预期：语法编译通过且无错误输出
```

### 操作顺序与通过证据

1. **隔离环境**：用 `python -m venv .venv` 或 `uv venv` 创建环境，安装依赖后运行 `python --version` 与 `python -m pip list`。 通过证据：解释器路径位于项目环境，依赖清单可复现且没有写入系统全局目录。
2. **验证作用域与容器**：运行包含 for 循环、嵌套 list 和 sorted(key=...) 的最小脚本，再分别打印循环后变量、原列表与新列表。 通过证据：循环变量保留末值，原列表未被 sorted 修改，新列表顺序符合 key 与 reverse=False。
3. **验证文件与异常**：用 with open 读取 UTF-8 文本前 10 个字符，并故意触发 FileNotFoundError，记录异常链与清理动作。 通过证据：读取数量按字符计，异常类型明确，文件句柄退出后已关闭。
4. **验证并发与网络**：分别启动 socket 服务端与客户端，关闭连接观察空字节退出；用线程处理 I/O 等待，用进程池处理 CPU 任务并比较耗时。 通过证据：服务端不会空转，连接超时可结束，线程与进程输出完成且日志带超时与错误分类。

### 工具链选择

| 工具链 | 验证动作 | 通过证据 |
| :--- | :--- | :--- |
| PyCharm Community | 官方免费版创建 venv，配置项目解释器 | Run 窗口输出脚本结果，解释器路径在项目内 |
| VS Code + Python 扩展 | 选择解释器后运行 `python -m unittest -q` | Problems 与测试面板结果一致 |
| uv | `uv sync` 后运行 `uv run python --version` | 环境由 uv.lock 复现，无全局污染 |
| CPython CLI | `python -m compileall -q src` | 退出码 0，无语法错误 |

### 结构、内存与执行链图解

#### CPython 解释执行链

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ CPython 解释执行链                                                             │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] python 启动器定位解释器与 main.py                                       │
│                                       ▼                                        │
│ [处理] 词法与语法分析生成 AST                                                  │
│                                       ▼                                        │
│ [处理] 编译为字节码并形成 code object                                          │
│                                       ▼                                        │
│ [输出] CPython 求值循环执行，模块对象缓存到 sys.modules                        │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 现代环境到可复现项目

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 现代环境到可复现项目                                                           │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] uv 或 python -m venv 创建独立环境                                       │
│                                       ▼                                        │
│ [处理] pyproject.toml 声明依赖与工具                                           │
│                                       ▼                                        │
│ [处理] 锁文件固定解析结果                                                      │
│                                       ▼                                        │
│ [输出] 测试与 compileall 产出验收记录                                          │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 标量、运算与模式匹配

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 标量、运算与模式匹配                                                           │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 变量名绑定到对象引用                                                    │
│                                       ▼                                        │
│ [处理] // 对整数返回 int，对 float 返回 float                                  │
│                                       ▼                                        │
│ [处理] 显式转换与 isinstance 收窄类型                                          │
│                                       ▼                                        │
│ [输出] match...case 按结构与守卫分支                                           │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 五大容器的模型

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 五大容器的模型                                                                 │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] list 可变有序并可嵌套                                                   │
│                                       ▼                                        │
│ [处理] tuple 固定结构且可哈希时才可作键                                        │
│                                       ▼                                        │
│ [处理] str 是 Unicode 码点序列                                                 │
│                                       ▼                                        │
│ [输出] set 去重、dict 保存有序键值；按访问模式选择                             │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### sorted 与原地 sort

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ sorted 与原地 sort                                                             │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] sorted 接受任意可迭代对象                                               │
│                                       ▼                                        │
│ [处理] key 计算比较键且 reverse 默认 False                                     │
│                                       ▼                                        │
│ [处理] sorted 返回新 list                                                      │
│                                       ▼                                        │
│ [输出] list.sort 原地修改并返回 None                                           │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 文件句柄与异常边界

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 文件句柄与异常边界                                                             │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] with open 进入上下文管理                                                │
│                                       ▼                                        │
│ [处理] 文本解码或二进制读取按模式解释                                          │
│                                       ▼                                        │
│ [处理] 业务异常沿调用栈传播                                                    │
│                                       ▼                                        │
│ [输出] finally 或上下文退出释放句柄并记录原因                                  │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 类、MRO 与数据模型

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 类、MRO 与数据模型                                                             │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 实例字典保存对象属性                                                    │
│                                       ▼                                        │
│ [处理] __lt__/__eq__ 等魔术方法绑定运算符语义                                  │
│                                       ▼                                        │
│ [处理] C3 MRO 决定多继承查找顺序                                               │
│                                       ▼                                        │
│ [输出] abc.ABC 与 Protocol 表达抽象契约                                        │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### GIL 下的并发与并行

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ GIL 下的并发与并行                                                             │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] I/O 等待时线程让出执行机会                                              │
│                                       ▼                                        │
│ [处理] 线程池处理网络/磁盘并发                                                 │
│                                       ▼                                        │
│ [处理] multiprocessing 或 ProcessPoolExecutor 跨进程利用多核                   │
│                                       ▼                                        │
│ [输出] 队列传递数据并测量延迟、CPU 与内存                                      │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### TCP Socket 字节流

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ TCP Socket 字节流                                                              │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 服务端 bind/listen 后 accept                                            │
│                                       ▼                                        │
│ [处理] recv 返回字节串，空字节表示对端正常关闭                                 │
│                                       ▼                                        │
│ [处理] 按长度前缀拆分粘包或半包                                                │
│                                       ▼                                        │
│ [输出] 超时、上下文管理与异常分支共同退出                                      │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 正则与 HTTP 客户端

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 正则与 HTTP 客户端                                                             │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] re.match 锚定开头，search 扫描任意位置                                  │
│                                       ▼                                        │
│ [处理] findall 返回 list，Match 与 None 需区分                                 │
│                                       ▼                                        │
│ [处理] httpx/requests 显式 timeout 与会话复用                                  │
│                                       ▼                                        │
│ [输出] raise_for_status、TLS 校验与脱敏日志构成交付证据                        │
└────────────────────────────────────────────────────────────────────────────────┘
```

### 可运行案例：GIL、容器与异常闭环

```python
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

scores = [88, 72, 95]
ordered = sorted(scores, key=lambda value: value, reverse=False)
assert scores == [88, 72, 95]
assert ordered == [72, 88, 95]

def square(value: int) -> int:
    return value * value

if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=2) as pool:
        print(list(pool.map(square, [2, 3, 4])))
    with ProcessPoolExecutor(max_workers=2) as pool:
        print(list(pool.map(square, [5, 6])))
```

**预期结果**：脚本分别输出 [4, 9, 16] 与 [25, 36]，断言通过；sorted 未改动原 scores 列表。真实 I/O 与 CPU 任务应以计时和 profiler 验证并发收益。

### 真实报错与修复

- **TypeError: list indices must be integers or slices, not tuple**：嵌套列表用 my_list[1][1]；[1, 1] 仅适用于 NumPy 等支持元组索引的数组。
- **TypeError: unhashable type: 'list'**：dict 键与 set 元素必须可哈希；改成 tuple 或不可变值，避免把可变容器直接作键。
- **IndentationError: expected an indented block**：检查冒号后缩进；同时检查是否误把 Java/JavaScript 花括号带进 Python。
- **requests.exceptions.ReadTimeout**：请求设置合理 timeout、连接重试与业务总时限；生产禁止用 verify=False 逃避证书错误。

### 老工程师的边界提醒

- f-string 可直接控制宽度和精度，例如 f"{price:.2f}"；字符串格式化不改变数值本身的二进制浮点误差。
- 装饰器使用 functools.wraps 保留被包装函数的元信息，并以 *args、**kwargs 转发参数。
- 包目录可用 PEP 420 命名空间包，但业务包仍需清晰设置 __all__ 与公开导入边界。
- Socket 是 TCP 字节流，没有天然消息边界；必须约定长度前缀、分隔符或应用层协议。

> [!WARNING]
> **安全与合规边界**：只从 python.org、PyPI 与官方编辑器渠道安装软件，禁止破解脚本。网络请求必须设置 timeout 并保留 TLS 校验，密钥经环境变量或密钥服务注入；抓取行为遵守 robots、服务条款、隐私与速率限制。不打印真实 QQ、邮箱、手机号、Cookie 或令牌。
