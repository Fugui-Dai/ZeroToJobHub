# 编程零基础启蒙：从大白话到程序思维与第一个小程序（22 课 + 2 附录）

> **权威免费起步资源**：[Python 官方文档](https://docs.python.org/zh-cn/3/) · [MDN Web Docs 入门](https://developer.mozilla.org/zh-CN/docs/Learn_web_development) · [VS Code 官网](https://code.visualstudio.com/) · [CS50 哈佛计算机导论公开课](https://cs50.harvard.edu/)
>
> **前置知识**：若对文件扩展名、路径、压缩包还不熟悉，先阅读 [《电脑硬件与基础操作》](../computer-basics-first-mile/零基础电脑与数字素养先导课_第一公里必修.html)；学完本课后，你可以无痛衔接到 [《Python 零基础到求职》](../python-zero-to-job/Python_零基础到后端自动化与AI教程.html)、[《HTML/CSS/JS 前端基础》](../html-css-js-foundation/HTML_CSS_JS_零基础到实战教程.html)、[《Java SE 核心语言》](../java-core-se-course/Java_SE核心语言零基础到进阶_JDK21教程.html) 或 [《C 语言零基础》](../c-zero-to-job/index.html)。

## 阶段一：破除恐惧——电脑到底是怎么听懂人话的？（第 1–4 课）

### 第 1 课 `【零基础必修】` 写代码不是“高深数学”，而是“把做事步骤写死给死脑筋听”
> **大白话类比**：电脑本质上是一个**算得极快、但完全没有常识的实习生**。你跟朋友说“帮我把盐拿过来”，朋友会自己找厨房、开柜子、拿盐瓶；但你跟电脑说“算个平均分”，它什么都不懂，你必须按顺序写死：**第一步拿全部数字、第二步加起来、第三步数清有几个、第四步拿总和除以个数**。

程序（Program）就是一份**精确到每一步的菜谱**，编程语言（Python / JS / Java / C）只是写菜谱用的“规范语法”，避免出现“适量盐”“少许油”这种模糊话。

- **打破 3 个最常见误区**：
  1. “我数学不好能学编程吗？”——90% 的日常开发（网站、App、自动化脚本、后台接口）只用到初中加减乘除和逻辑判断，只有图形学/算法竞赛/底层 AI 科研才重度用高数线代。
  2. “我英语不好能学吗？”——常用编程关键字就 30 多个（`if` 如果、`else` 否则、`for` 循环、`return` 返回），配合本中心的 [《英语零基础到职场精通（72 课）》](../practical-english-course/英语零基础到职场精通完整教程_1至72课.html) 边写边认完全够用。
  3. “是不是要背下所有代码？”——绝对不是！20 年老程序员每天也在查文档，真正要练的是**拆解问题的思路**。

#### 程序从代码到运行的全景链路

```text
需求拆解 ──► 写源码 (.py/.js) ──► 解释器/编译器翻译为机器指令 ──► CPU 执行 + 内存读写 ──► 输出结果
```

### 第 2 课 `【零基础必修】` 从人类代码到 `0` 和 `1`：解释型 vs 编译型
> **大白话类比**：电脑芯片底层只认识通电（`1`）和断电（`0`）。**编译型语言**（C / C++ / Go / Rust）像**整本外文书先请翻译一次性翻成中文出版**，以后看书飞快；**解释型语言**（Python / JavaScript）像**带个同声传译边念边翻**，改一句话立刻能听见结果，最适合新手起步。

| 类型 | 代表语言 | 上手速度 | 运行速度 | 典型去向 |
| --- | --- | --- | --- | --- |
| 解释型 / 脚本 | Python、JavaScript | 极快，写完即跑 | 日常够用 | 自动化、AI、网页交互 |
| 字节码虚拟机 | Java、C#、Kotlin | 中等，工程规范强 | 很快 | 大厂后端、Android、游戏 |
| 原生编译型 | C、C++、Go、Rust | 需管内存/类型 | 极快 | 嵌入式、系统内核、高并发 |

**选型建议**：入门阶段不要过度纠结语言排名。先用 Python 或 JavaScript 掌握基本程序结构，之后迁移到其他语言成本很低。

### 第 3 课 `【零基础必修】` 输入 → 处理 → 输出（IPO）：万变不离其宗的黄金骨架
> **大白话类比**：任何软件无论多庞大——从手机计算器到微信、淘宝、大模型——拆到最底层永远只有三步：**输入（Input）→ 处理（Process）→ 输出（Output）**。就像榨汁机：放进苹果（输入）→ 刀片打碎过滤（处理）→ 倒出果汁（输出）。

- **点外卖**：输入（选菜+地址+付款）→ 处理（算满减+派单给骑手）→ 输出（显示预计送达时间）。
- **体温筛查**：输入（38.2℃）→ 处理（判断是否 ≥ 37.3℃）→ 输出（亮红灯提示复测）。


### 第 4 课 `【零基础必修】` 工具就位：主流 IDE（VS Code）与终端
> **大白话类比**：系统记事本像纯白纸，没有语法高亮和报错提醒；**VS Code**（或其他主流 IDE，如 PyCharm / IntelliJ IDEA）像带自动纠错、代码补全和调试器的专业工作台；**终端（Terminal / PowerShell）**则是直接向电脑发送命令的对讲机。

| 工具 | 作用 | 安装校验命令 |
| :--- | :--- | :--- |
| **VS Code** | 写代码、高亮括号、一键运行 | 打开扩展市场安装 `Python` 官方扩展 |
| **Python 3** | 运行 `.py` 程序（入门推荐） | `python --version`（macOS/Linux 用 `python3 --version`） |
| **PowerShell / 终端** | 切换目录、执行脚本、看报错 | `pwd` 查看当前所在目录 |

```powershell
# 创建练习目录并在 VS Code 中打开
mkdir $HOME\code-lab
cd $HOME\code-lab
code .
```

1. **禁止使用 Word 写代码**：Word 会把英文引号 `"` 变成中文弯引号 `“”`，并混入隐形格式导致报错。
2. **三个基础习惯**：写代码时切**英文半角输入法**；在系统文件管理器勾选显示**文件扩展名**（`.py` / `.js` / `.html`）；修改后按 `Ctrl + S` 保存再运行。

## 阶段二：程序核心五件套（第 5–11 课）

### 第 5 课 `【零基础必修】` 变量（Variable）：贴标签的收纳盒
> **大白话类比**：变量不是数学解方程的 `x`，而是贴着名字标签的收纳盒。`age` 盒子里先装 `25`，过生日后取出旧值放入 `26`，标签不变。

```text
赋值语句:  total = price * count
                  │
           先算右边: 39.9 * 3 = 119.7
                  │
                  ▼
内存标签:  [ total ] ◄── 存入 119.7
```

```python
price = 39.9       # 盒子名 price，存入小数 39.9
count = 3          # 盒子名 count，存入整数 3
total = price * count
print(total)       # 输出 119.7

# 常见错误：把变量名写成以数字开头（报错 SyntaxError）
# 1price = 39.9    # 错误写法
unit_price = 39.9  # 正确写法：见名知意，用下划线连接
```

- `=` 是**赋值**（右边结果装进左边盒子），不是数学上的“两边相等”。因此 `score = score + 10` 表示“取出旧分加 10 再存回”。

### 第 6 课 `【零基础必修】` 数据类型：数字、文字与真假开关不能乱混
> **大白话类比**：同样写着 `100`，放在钱包里是**钞票（数字 `100`）**可以拿去加减乘除；印在门牌号上是**文字（字符串 `"100"`）**，两个门牌号拼一起是 `"100" + "100" = "100100"` 而不是 `200`。

| 数据类型 | 英文名 | 例子 | 能做什么 |
| --- | --- | --- | --- |
| 整数 / 小数 | `int` / `float` | `18`, `3.14` | 加减乘除、比大小（注意算钱别用 float，用整数分或 Decimal） |
| 字符串 | `str` / `string` | `"你好"`, `"100"` | 拼接、截取、查找关键词 |
| 布尔值 | `bool` | `True` / `False` | 只有“是/否”两态，控制条件开关 |
| 空值 | `None` / `null` | `None` | 表示“盒子里现在明确啥也没有” |

### 第 7 课 `【零基础必修】` 条件判断（`if / elif / else`）：让程序像十字路口一样自己做选择
> **大白话类比**：条件判断就是地铁闸机——**如果**刷卡余额够，**就**开闸放行；**否则如果**有月卡，**也**放行；**否则**亮红灯提醒充值。

```python
temp = 38.0
if temp >= 37.3:
    print("体温偏高，请休息并复测")
elif temp < 35.5:
    print("测量可能偏低，请重新夹紧体温计")
else:
    print("体温正常")
```

- **两个极易搞混的符号**：`=` 是赋值（装进盒子），`==` 才是判断“两边是不是相等”！
- **组合条件**：`and`（并且，两个都满足才成立）、`or`（或者，满足任意一个就成立）、`not`（取反）。

### 第 8 课 `【零基础必修】` 循环（`for / while`）：批量重复执行
> **大白话类比**：`for` 循环适合“已知集合或次数”（如把筐里 10 个苹果逐个清洗）；`while` 循环适合“直到条件不再成立为止”（如密码输错就继续重试）。

```python
# for 循环：累计 1..5 的总和
total = 0
for n in range(1, 6):   # 注意 range(1, 6) 生成 1, 2, 3, 4, 5（不含 6）
    total += n
print("总和:", total)    # 输出 15

# while 循环跟踪表：每轮必须改变终止变量，否则形成死循环
balance = 100
weeks = 0
while balance < 300:
    balance += 100
    weeks += 1
print("达标周数:", weeks)  # 2
```

| 轮次 | 循环前 `balance` | 条件 `balance < 300` | 循环后 `balance` | `weeks` |
| :---: | :---: | :---: | :---: | :---: |
| 1 | 100 | True | 200 | 1 |
| 2 | 200 | True | 300 | 2 |
| 3 | 300 | False（退出） | 300 | 2 |

- **终止失控（死循环）**：终端按 **`Ctrl + C`** 可强制中止。
- **`break` vs `continue`**：`break` 立刻退出整层循环；`continue` 跳过本轮剩余代码直接进下一轮。

### 第 9 课 `【零基础必修】` 互动演练：变量、条件与循环模拟器
直接修改模拟器里的“目标价格”“每周存钱”和“最多周数”，观察每一周的状态变化：

<!-- WIDGET:prog_sandbox -->

核对两组参数：① `target=300, weekly=100, maxWeeks=6`（观察第几周触发 `break`）；② `target=500, weekly=50, maxWeeks=6`（观察为何走到分支 B）。

### 第 10 课 `【零基础必修】` 函数（Function）：把常用步骤打包成一键微波炉按钮
> **大白话类比**：微波炉面板上的“解冻 3 分钟”就是一个**函数**——你不用每次自己算功率和秒数，只要放进食材（**参数 Parameter**），按下按钮（**调用函数**），它就吐出热好的菜（**返回值 Return**）。

```python
def calc_discount(price, rate):
    final_price = round(price * rate, 2)
    return final_price

print(calc_discount(100, 0.8))  # 80.0
print(calc_discount(299, 0.7))  # 209.3
```

- **核心价值**：① 告别复制粘贴（改一处算法全局生效）；② 把 500 行大难题拆成 10 个 30 行的小积木，一眼看懂。
- **区分 `print` 和 `return`**：`print` 只是把结果印在屏幕上给人看，程序拿不到它继续算；`return` 才是把结果正式交回给调用者继续往下算。

### 第 11 课 `【零基础必修】` 作用域（Scope）：客厅的公用电视 vs 卧室的私人物品
> **大白话类比**：在函数外面定义的叫**全局变量**（客厅公共冰箱，谁都能拿）；在函数里面定义的叫**局部变量**（你卧室抽屉里的日记，函数跑完就收起来，外面直接拿会报“找不到”）。尽量少改全局变量，把需要的数据通过参数传进去、用 `return` 传出来，代码就不会互相打架。

## 阶段三：数据容器、文件与互联网直觉（第 12–16 课）

### 第 12 课 `【核心必学】` 列表 / 数组（List）：按编号排队的储物柜（从 `0` 开始）
> **大白话类比**：存 50 个姓名不需要建 50 个变量，而是用一排连号储物柜 `names`。

```text
names = [ "张三",   "李四",   "王五" ]
正向索引:   0        1        2
反向索引:  -3       -2       -1   (Python 专属)
```

```python
names = ["张三", "李四", "王五"]
names.append("赵六")      # 追加到末尾
print(names[0], names[-1])  # 张三 赵六
print(len(names))           # 4（合法最大索引是 3，访问 names[4] 会报 IndexError）
```

### 第 13 课 `【核心必学】` 字典 / 对象（Dict / JSON）：按名称查找的通讯录
> **大白话类比**：列表按位置编号取数据，字典按**键名（Key）**取数据。互联网接口最常用的 **JSON** 与字典语法高度一致。

```python
user = {"name": "小林", "city": "成都", "vip": True}
print(user.get("city"))         # 成都
print(user.get("phone", "未填"))  # 键不存在时返回默认值，避免 KeyError
```

### 第 14 课 `【核心必学】` 内存 vs 硬盘与文件读写
> **大白话类比**：**内存（RAM）**像书桌桌面，存取快但关程序即清空；**硬盘（SSD/文件）**像文件柜，断电不丢。

```python
import json
from pathlib import Path

data = [{"item": "早餐", "cents": 1200}]  # 金额用整数分，避免 float 精度误差
path = Path("records.json")
path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
loaded = json.loads(path.read_text(encoding="utf-8"))
print(loaded[0]["item"], loaded[0]["cents"] / 100)  # 早餐 12.0
```

- 中文读写统一显式指定 `encoding="utf-8"`，避免 Windows 默认编码引发乱码。

### 第 15 课 `【核心必学】` 库 / 包（Library）与 API
- **库（Library / Package）**：他人封装好的标准工具箱（如 Python 内置 `json`、`pathlib`、`datetime`，或第三方 `pandas`）。
- **API（接口）**：程序之间约定的点菜格式——调用方发请求，服务方按固定 JSON 字段返回结果。

### 第 16 课 `【核心必学】` 前端、后端与数据库：HTTP 往返示意

```text
用户浏览器 (前端: 界面与交互)
   │  HTTP 请求:  GET /api/orders?page=1
   ▼
服务器程序 (后端: 鉴权、校验、算钱、业务逻辑)
   │  SQL 查询:   SELECT id, amount_cents FROM orders LIMIT 20;
   ▼
数据库 (MySQL / PostgreSQL / SQLite: 持久化总账本)
   │
   └── 返回 JSON 响应: {"ok": true, "items": [...]} ──► 前端渲染展示
```

- 前端代码运行在用户设备上，可被查看和篡改；凡涉及价格计算、权限判断、数据写入，必须在后端再次校验。

## 阶段四：读懂报错、拆解难题与科学用 AI（第 17–22 课）

### 第 17 课 `【核心必学】` 读懂报错（Traceback）与高频错误对照表
读报错采用**倒序定位法**：先看最后一行（错误类型与原因），再往上找指向**你自己文件名与行号**的那一行。

| 报错类型 | 常见触发原因 | 错误写法 | 正确写法 |
| :--- | :--- | :--- | :--- |
| `SyntaxError` | 漏冒号、括号不配对、中文引号 | `if x == 1` | `if x == 1:` |
| `IndentationError` | `if`/`for`/`def` 下方缩进不统一 | 混用 Tab 与空格 | 统一用 4 个空格 |
| `NameError` | 变量拼写错或未定义先使用 | `print(usre)` | `print(user)` |
| `TypeError` | 类型混用（如字符串加整数） | `"价格:" + 10` | `f"价格:{10}"` |
| `IndexError` | 列表索引超出 `len(list)-1` | `["a","b"][2]` | `["a","b"][1]` |
| `KeyError` | 字典访问了不存在的键名 | `d["missing"]` | `d.get("missing")` |

### 第 18 课 `【核心必学】` 逻辑 Bug 排障三步法
程序不报错但结果不对时，按三步定位：
1. **打印关键中间值**：在计算前后输出变量值与类型（`print(type(x), repr(x))`）；
2. **最小复现**：把疑似出错的 5 行单独拿出来运行，排除无关代码干扰；
3. **橡皮鸭法**：逐行用大白话复述“这一行期望做什么、实际写了什么”，通常能直接发现条件反写或变量名覆盖。

### 第 19 课 `【核心必学】` 借助 AI 提速的正确姿势
参考 [《AI Agent 使用实战》](../ai-agent-usage-guide/AI_Agent_与编程工具实战使用全套教程.html) 与 [《Vibe Coding》](../vibe-coding-course/VibeCoding氛围编程实战_从原型到安全上线教程.html)：

| 提问方式 | 示例 | 学习效果 |
| :--- | :--- | :--- |
| **低效（代写）** | “帮我把记账作业写完。” | 看不懂逻辑，一改需求就卡壳 |
| **高效（教学）** | “这段 Python 报 `TypeError`，请用大白话解释哪一行错、为什么错，再给最小修改方案。” | 真正理解根因并能复现修复 |

- 严禁把 API Key、数据库密码或个人隐私文件粘贴进外部聊天窗口。

### 第 20 课 `【核心必学】` 选语言不迷路：按你的目标挑第一门正式主语言
| 你的核心目标 | 最推荐第一门语言 | 本中心直达下一课 |
| --- | --- | --- |
| 办公自动化 / 数据分析 / AI 大模型 | **Python** | [Python 零基础到求职](../python-zero-to-job/Python_零基础到后端自动化与AI教程.html) |
| 做网页 / 小程序 / App 界面 | **HTML + CSS + JavaScript** | [HTML/CSS/JS 前端基础](../html-css-js-foundation/HTML_CSS_JS_零基础到实战教程.html) |
| 进大厂做企业后端 / Android | **Java** 或 **Kotlin** | [Java SE 核心](../java-core-se-course/Java_SE核心语言零基础到进阶_JDK21教程.html) / [Kotlin 零基础](../kotlin-zero-to-job/Kotlin_零基础到精通与跨平台实战教程.html) |
| 单片机 / 嵌入式 / 底层性能 | **C 语言** | [C 语言零基础到求职](../c-zero-to-job/index.html) |

### 第 21 课 `【核心必学】` 综合拆解：把“个人每日记账本”拆成 4 个函数
在写代码前，先用中文列 4 个模块：
1. `add_record(records, item, cents)`：往列表里追加一条字典记录（金额以整数“分”存储，避免 `float` 误差）。
2. `show_summary(records, budget_cents)`：累加总支出并判断是否超预算。
3. `save_to_file(records, path)` / `load_records(path)`：用 `json` 与 `utf-8` 读写本地文件。
4. `main()`：用 `while True` 提供菜单（`1` 记一笔 / `2` 看汇总 / `3` 退出）。

### 第 22 课 `【进阶精通】` 完整可运行小程序：`budget_helper.py`
在 VS Code 新建 `budget_helper.py`，逐行敲入并运行 `python budget_helper.py`（金额采用整数分，避免小数误差）：

```python
import json
from pathlib import Path

DATA_FILE = Path("budget_records.json")


def load_records() -> list[dict]:
    if not DATA_FILE.exists():
        return []
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def save_records(records: list[dict]) -> None:
    DATA_FILE.write_text(
        json.dumps(records, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def add_record(records: list[dict], item: str, yuan_text: str) -> None:
    # 使用 Decimal 避免 float 误差后再转整数分
    from decimal import Decimal
    cents = int((Decimal(yuan_text) * 100).to_integral_exact())
    if cents <= 0:
        raise ValueError("金额必须大于 0")
    records.append({"item": item.strip(), "cents": cents})


def show_summary(records: list[dict], budget_cents: int = 10000) -> None:
    total = sum(r["cents"] for r in records)
    print(f"已记 {len(records)} 笔，合计 {total / 100:.2f} 元")
    if total > budget_cents:
        print(f"提醒：已超出预算 {(total - budget_cents) / 100:.2f} 元")


def main() -> None:
    records = load_records()
    while True:
        choice = input("\n1.记一笔  2.看汇总  3.保存并退出 > ").strip()
        if choice == "1":
            item = input("项目名: ")
            amount = input("金额(元, 如 18.50): ")
            try:
                add_record(records, item, amount)
                print("已添加")
            except Exception as exc:
                print("输入无效:", exc)
        elif choice == "2":
            show_summary(records)
        elif choice == "3":
            save_records(records)
            print("已保存到", DATA_FILE.resolve())
            break
        else:
            print("请输入 1、2 或 3")


if __name__ == "__main__":
    main()
```

跑通后，可继续进入 [《Git 零基础到精通》](../git-zero-to-pro/Git版本控制零基础到团队协作与急救精通教程.html) 或你选定的主语言课程。

## 附录
### 附录 A 编程高频 25 个英文关键字大白话速查
| 关键字 | 大白话含义 | 常见用途 |
| --- | --- | --- |
| `if / else` | 如果 / 否则 | 条件分支判断 |
| `for / while` | 挨个重复 / 只要满足就重复 | 循环处理批量数据 |
| `break / continue` | 立刻停下 / 跳过本次 | 控制循环节奏 |
| `def / function` | 定义一个功能包 | 封装可复用函数 |
| `return` | 交出计算结果 | 函数向外返回数据 |
| `import` | 借用现成工具箱 | 引入标准库或第三方库 |
| `try / except` | 尝试做 / 出错了兜底 | 防止程序意外崩溃 |
| `True / False / None` | 真 / 假 / 空无 | 状态开关与空值标记 |

### 附录 B 零基础前 30 天每天 30 分钟成长打卡表
- **第 1 周**：学完本课 + 装好 VS Code 与 Python/Node，亲手敲完 5 个 20 行内小练习。
- **第 2 周**：学 [《命令行与 Shell》](../cli-terminal-shell-foundation/命令行终端与开发环境通用基础_Win_macOS_Linux教程.html) + [《Git 零基础到精通》](../git-zero-to-pro/Git版本控制零基础到团队协作与急救精通教程.html)，把每天练习存进 Git 仓库。
- **第 3–4 周**：进入你的主语言课程前两阶段，做出 1 个自己真的会每天用的小工具（记账、批量改文件名、自动提醒）。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. 学第一门语言绝不要抄着敲完就关掉——每学完 1 个概念（比如 `if` 或 `for`），立刻自己改掉 2 个数字或条件故意弄错一次，亲眼看红字报错长什么样，以后排错快 5 倍。
2. 写代码前先用纯中文在纸上写出 3–5 步流程（输入→处理→输出），再翻译成代码；90% 新手卡壳不是不会语法，而是脑子里步骤本身是糊的。
3. 严格区分 `=`（把右边装进左边盒子）和 `==`（问两边是否相等），区分 `print`（给人看）和 `return`（交给下一行程序继续算），少踩一半基础坑。

### 二、新人最常「交学费」常见问题与排查顺序
> ⚠️ 最大常见问题：看着视频觉得“全听懂了”，一关视频新建空白文件连第一行都敲不出来（教程地狱）！标准排查顺序：① 关掉视频只留需求描述；② 先用中文写注释列出步骤；③ 每次只写 5 行就运行一次验证，绝不一口气盲写 80 行再跑。

### 三、随身工具箱与老手组合口诀
- VS Code（官方免费代码编辑器，开启自动保存与中英文符号高亮插件）
- Python 3 官方解释器（交互式 `python` 窗口随时当超级计算器练手）
- 浏览器 F12 Console 控制台（零安装直接敲 JavaScript 验证逻辑）

> **组合用法口诀**：中文拆步骤 → 切英文半角输入法 → 写 5 行跑一次 → 报错先看最后一行 → 跑通再微调加功能


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
| **`SSD`** | Solid State Drive | 固态硬盘：无机械转动部件，读写快静音，系统和软件首选装它上面 |
| **`RAM`** | Random Access Memory | 运行内存（内存条）：程序干活时的临时桌面，断电数据清空 |
| **`HTTP`** | HyperText Transfer Protocol | 网页明文传输协议，浏览器和服务器沟通的基础规则 |
| **`Git`** | Git | 分布式版本控制工具：记录代码历史、支持分支协作和回滚 |


### 附：零基础写第一个程序时的 6 大高频报错翻译表

| 常见报错关键词 | 大白话是什么意思 | 第一步怎么修 |
| :--- | :--- | :--- |
| **`SyntaxError`** | 语法写错了（少括号、少引号、中英文标点混用） | 重点检查报错那一行以及**它的上一行**有没有漏 `)`、`"` 或冒号 `:` |
| **`IndentationError`** | 代码缩进不整齐（Python 靠空格对齐分块） | 统一只用 4 个空格，不要一会儿 Tab 一会儿空格 |
| **`NameError: xxx is not defined`** | 用了一个还没起名/拼错大小写的变量或函数 | 核对拼写与大小写（`score` 和 `Score` 是两个不同的名字） |
| **`TypeError`** | 把类型不对的东西放一起算了（如文字 `"10"` 加数字 `5`） | 先用 `int()` / `str()` 转成同一种类型再运算 |
| **`IndexError: list index out of range`** | 去清单里取第 N 个，但清单没那么长（编号从 `0` 开始） | 3 个元素的列表合法下标只有 `0, 1, 2`，别取 `3` |
| **“不是内部或外部命令”** | 电脑找不到 `python` / `node`（没加入 `PATH`） | 重装勾选 `Add to PATH`，或关掉旧终端重新打开再试 |

**写程序防卡死小习惯**：① 每写 5–10 行就跑一次，别闷头写 200 行再一起调；② 把报错**第一行类型 + 最后一行原因 + 自己改动的那 10 行**复制出来分析，学会先看线索再改代码；③ 改之前先备份或用 Git 留一个能跑通的版本。


### 精通级毕业验收项目与交付标准（编程入门：程序思维与第一个小程序（22 课 + 2 附录））

- **综合实战任务**：完成一份可复用的标准化文档/环境操作包（含备份、路径核对与快捷键清单）。核心检验术语：`JSON`、`API`、`IDE`、`SSD`。
- **安全与边界红线**：软件一律从官网下载，保留原始备份防覆盖丢失。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 新机器按步骤可 10 分钟内复现操作，无路径报错或文件乱码 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 只在自己电脑凭记忆点点点，换设备或发给同事就打不开/乱码 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
