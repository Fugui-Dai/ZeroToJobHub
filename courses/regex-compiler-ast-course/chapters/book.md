# 正则表达式与编译原理入门：Lexer / Parser / AST 实战

> **权威参考与工具**：[MDN 正则表达式指南](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Regular_expressions) · [Crafting Interpreters](https://craftinginterpreters.com/) · [Tree-sitter 官网](https://tree-sitter.github.io/tree-sitter/) · [Python `re` / `ast` 官方文档](https://docs.python.org/3/library/ast.html)（API 与语法细节以官方最新文档为准）。
> **主流开发工具 / IDE**：VS Code（内置正则查找替换、AST/语法插件）、PyCharm 或 IntelliJ IDEA、本地 Python 3 / Node.js 终端；在线辅助校验可使用 regex101 与 AST Explorer。勿用系统记事本编写代码。
> **安全红线**：防范 **ReDoS 正则灾难性回溯** 与 **`eval()` 任意代码执行（RCE）**，严禁将用户提交的不受控正则直接交给回溯型引擎（NFA）执行，也严禁使用 `eval()`/`exec()` 解析用户输入的表达式。

## 第一部分：正则表达式核心与工程防坑

### 第 1 课 实时离线正则测试器

零基础导读：正则用模式描述文本；编译器把源码变成词法与语法树 AST，再让程序安全处理；必须警惕回溯爆炸造成的 ReDoS。它像反复检查车票的检票口，规则简单时一次放行，若每张票都能被无数种方式重查，队伍就会卡死在检票员手里。

提取固定日志前缀时写有边界的小正则，超长输入先限长；要计算嵌套表达式则交给词法和语法分析，不把任意代码交给求值器。正则不是解析一切文本的通用大脑，也不宜直接处理不可信的超长输入；能匹配不代表正确，嵌套重复量词可能突然卡死服务。

#### 1. 实时离线正则测试器：核心要点与使用条件

##### 1.1 实时离线正则测试器：核心概念与背景

**正则表达式**（Regular Expression，regex）用有限自动机的思路描述字符串集合，由 Stephen Kleene 在 1951–1956 年形式化；Perl 在 1987 年后加入回溯、捕获和懒匹配，形成今天常见的 PCRE 风格。

正则适合“模式匹配”，不等于解析任意嵌套语法。

##### 1.2 实时离线正则测试器：运行机制与判断

| 时间 | 里程碑 | 现实影响 |
| :--- | :--- | :--- |
| 1951–1956 | Kleene 正则与有限自动机 | 理论上的正则语言基础 |
| 1987–1997 | Perl / PCRE 普及 | 回溯、分组、断言成为工程工具 |
| 2000–2015 | 编译器与解析器课程普及 | Lexer、Parser、AST 成为语言工程主干 |

##### 1.3 实时离线正则测试器：对比与取舍

与手写状态机相比，正则表达更短、验证更快；与上下文无关文法/解析器相比，正则无法可靠处理任意深度嵌套。

遇到 HTML、JSON、编程语言源码时，应使用对应解析器而不是堆正则。

#### 2. 一个可读的匹配与替换

```js
const price = "CNY 1990";
const match = price.match(/(?<currency>[A-Z]{3})\s+(?<cents>\d+)/);
console.log(match?.groups?.currency, Number(match?.groups?.cents) / 100);
```

控制台应输出 `CNY 19.9`；给模式加 `u` 标志处理 Unicode，用 `\d` 只匹配 ASCII 数字时要注意跨语言差异。

#### 3. 常见正则与解析器问题

- **灾难性回溯**：嵌套量词如 `(a+)+$` 会在长输入上指数爆炸；改为占有量词、原子组或把匹配拆成线性扫描，并设置输入长度上限。
- **转义与字符类混淆**：在字符类里 `-` 放中间会被当范围；用户输入拼进正则前必须 `re.escape` 或 `RegExp.escape`，不要让输入改变模式。
- **用正则解析 HTML/JSON**：嵌套结构会破坏“只匹配一层”的假设，应改用 `DOMParser`、`JSON.parse` 或正式语法解析器；解析器出错时要报告位置与期望 token。

学习正则需要即时验证匹配范围、分组捕获与边界行为。先用下方离线实验台测试不同模式与文本，观察高亮命中结果与分组提取效果：

<!-- WIDGET:regex_tester_lab -->

#### 4. 零基础术语速查表

| 术语 | 大白话定义 | 生活类比 / 示例 |
| :--- | :--- | :--- |
| **正则表达式（Regex）** | 描述“字符串长什么样”的模式语言 | 快递面单上的格式模板：`11 位数字` |
| **元字符** | 在模式里有特殊含义的符号 | `\d` 代表数字，而不是字面反斜杠加 `d` |
| **量词** | 控制前面一项出现几次 | `+` 表示至少 1 次，`{2,4}` 表示 2 到 4 次 |
| **捕获组 / 非捕获组** | 决定是否把匹配片段单独提取保存 | `(\d+)` 提取数值，`(?:...)` 仅分组不保存 |
| 回溯（Backtracking） | NFA 引擎尝试失败后退回重选分支 | 走迷宫撞墙后退回上一个岔路口换道 |
| **ReDoS** | 恶意输入触发指数级回溯耗尽 CPU | `(a+)+$` 匹配 25 个 `a` 加 `!` |
| **Token（词元）** | 词法分析切出的最小语义单元 | `NUM(42)`、`IDENT("price")`、`PLUS` |
| **BNF / 上下文无关文法** | 描述可嵌套语法结构的形式规则 | `expr -> term (('+'|'-') term)*` |
| **AST（抽象语法树）** | 去掉冗余空格与括号后的树形语法结构 | `1 + 2 * 3` 拆为 `+` 节点挂 `1` 与 `2 * 3` |

#### 5. 正则引擎工作机制（NFA 回溯 vs DFA 线性）

```text
输入文本 + 正则模式
        │
        ├──► 回溯引擎（NFA）：Python re / JS RegExp / Java Pattern / PCRE
        │      • 支持反向引用 (\1) 与前后断言 (Lookaround)
        │      • 遇到嵌套量词 + 不匹配后缀时，可能指数级回溯（ReDoS）
        │
        └──► 自动机引擎（DFA / Thompson NFA）：Go regexp / Rust regex / Google RE2
               • 同步追踪所有可能状态，保证 O(n) 线性时间
               • 为保证无 ReDoS，刻意不支持反向引用与任意断言
```

### 第 2 课 常用元字符一张表：`^ $ . \d \w \s [abc]`

核心记忆规则：**小写字符类匹配某类字符，大写取反（排除该类）**。

| 元字符 | 含义 | 取反版 | 典型示例 |
| :--- | :--- | :--- | :--- |
| `\d` | 数字 `0-9`（注：Python 3 默认还匹配 Unicode 数字，加 `re.ASCII` 限定 `0-9`） | `\D` 非数字 | `\d{4}` 匹配年份 `2026` |
| `\w` | 字母、数字、下划线（Python 3 默认含中文等 Unicode 字母） | `\W` 符号/空白 | `[A-Za-z_]\w*` 匹配英文标识符 |
| `\s` | 空格、制表符 `\t`、换行 `\n\r` 等空白 | `\S` 非空白 | `\s+` 将连续空白归一为单空格 |
| `.` | 除换行符 `\n` 外任意单字符（`re.S` / `s` 标志可跨行） | 匹配字面点号须写 `\.` | `v\d+\.\d+` 匹配 `v2.5` |
| `^` / `$` | 整串开头 / 结尾（开启多行 `m` 标志后匹配每行行首/行尾） | — | `^\d{11}$` 校验 11 位数字 |
| `[a-f0-9]` | 字符集合（任选其一，内部 `.`、`+`、`*` 无量词含义） | `[^a-z]` 排除集合 | `#[0-9a-fA-F]{6}` 匹配十六进制色号 |
| `\b` | 单词边界（`\w` 与 `\W` 或串首/尾之间） | `\B` 非单词边界 | `\bcat\b` 命中 `cat`，排除 `catalog` |

**常见错误 vs 正确做法**：

| 场景 | 错误写法 | 问题 | 正确写法 |
| :--- | :--- | :--- | :--- |
| **匹配 IP 地址点号** | `\d+.\d+.\d+.\d+` | 未转义 `.` 会匹配 `1a2b3c4` | `\d{1,3}(?:\.\d{1,3}){3}`（严格校验每段 `0–255`） |
| Python 限制纯 ASCII 数字 | `\d+` | 可能误匹配全角 `１２３` 或阿拉伯数字 | `[0-9]+` 或配合 `re.ASCII` |
| **校验整串格式** | `re.match(r'\d{6}', s)` | 只锚定开头，`"123456abc"` 也返回真 | `re.fullmatch(r'[0-9]{6}', s)` |

```python
import re

text = "版本 v2.5.1，测试号 123456，全角１２３"
print(re.findall(r"v\d+\.\d+\.\d+", text))          # ['v2.5.1']
print(re.findall(r"[0-9]+", text))                  # ['2', '5', '1', '123456']
print(re.findall(r"\bcat\b", "cat catalog scat"))   # ['cat']
```

### 第 3 课 量词与贪婪 vs 懒惰匹配（`* + ? {m,n}`）

#### 1. + ? {m,n}：常见误判与修正办法

| 量词 | 含义 | 等价写法 | 懒惰（非贪婪）版 |
| :--- | :--- | :--- | :--- |
| `*` | 0 次或多次 | `{0,}` | `*?` |
| `+` | 1 次或多次 | `{1,}` | `+?` |
| `?` | 0 次或 1 次（可选） | `{0,1}` | `??` |
| `{m}` | 恰好 `m` 次 | — | — |
| `{m,n}` | 至少 `m` 次，至多 `n` 次 | — | `{m,n}?` |

- **贪婪 vs 懒惰对照**：目标文本 `"apple" and "banana"`
  - 贪婪 `".*"`：尽可能向右吞到最后一个 `"`，返回 `['"apple" and "banana"']`。
  - 懒惰 `".*?"`：尽早结束，返回 `['"apple"', '"banana"']`。
  - **推荐否定字符类 `"[^"]*"`**：无需反复回溯试探引号边界，性能更稳定，也不会跨行失控（若不允许跨行写 `"[^"\n]*"`）。

```python
import re

s = 'name="apple" price="12" tag="fruit"'
print("贪婪:", re.findall(r'".*"', s))       # ['"apple" price="12" tag="fruit"']
print("懒惰:", re.findall(r'".*?"', s))      # ['"apple"', '"12"', '"fruit"']
print("排除:", re.findall(r'"[^"]*"', s))    # ['"apple"', '"12"', '"fruit"']
```

**易错点**：懒惰量词 `.*?` 并不总是更快，当右侧锚点不存在时（如 `"apple` 缺少闭合引号），`".*?"` 仍需逐步回溯到串尾确认失败；此时否定字符类 `"[^"]*"` 失败更快、逻辑更明确。

#### 2. 捕获组 ()、命名组 (?<name>...) 与非捕获 (?:...)

- **普通捕获组 `(...)`**：提取子串并按左括号顺序编号（1、2、3…），整体匹配为组 0。
- **命名捕获组**：Python 用 `(?P<name>...)`，JS / Java / .NET 用 `(?<name>...)`。日志解析、字段抽取优先用命名组，增删括号不会错位。
- **非捕获组 `(?:...)`**：只用来限定 `|` 选择分支或量词作用范围（如 `(?:https?)://`），不分配组号、不改变 `findall` 返回结构。
- **反向引用 `\1`**： 匹配与前面某个捕获组完全相同的文本，如检测重复单词 `\b([a-zA-Z]+)\s+\1\b`（注意 Go/Rust 线性引擎不支持）。
- **`(?P=name)`**： 匹配与前面某个捕获组完全相同的文本，如检测重复单词 `\b([a-zA-Z]+)\s+\1\b`（注意 Go/Rust 线性引擎不支持）。

```python
import re

LOG_RE = re.compile(
    r"^(?P<date>\d{4}-\d{2}-\d{2})\s+"
    r"\[(?P<level>[A-Z]+)\]\s+"
    r"(?P<method>GET|POST|PUT|DELETE)\s+"
    r"(?P<path>\S+)\s+"
    r"status=(?P<status>\d{3})\s+cost=(?P<cost>\d+)ms$"
)

line = "2026-12-26 [ERROR] POST /api/pay status=502 cost=340ms"
m = LOG_RE.match(line)
if m:
    print(m.groupdict())
    # {'date': '2026-12-26', 'level': 'ERROR', 'method': 'POST',
    #  'path': '/api/pay', 'status': '502', 'cost': '340'}
```

**常见错误 vs 正确做法**：Python 中 `re.findall(r"(http|https)://\S+", text)` 只返回

`['http', 'https']`（有捕获组时仅返回组内容）。

改写为 `re.findall(r"(?:http|https)://\S+", text)` 即可返回完整 URL。

### 第 4 课 前瞻与后顾断言（Lookaround）

#### 1. Lookaround：形成机制与判断依据

断言是**零宽度位置检查**：验证当前位置前后是否满足条件，但**不消耗字符**，因此不出现在匹配结果中。

| 语法 | 名称 | 含义 | 示例（对 `"苹果12元，￥35，重量5斤"`） |
| :--- | :--- | :--- | :--- |
| `(?=...)` | 正向先行 | 右侧必须匹配 `...` | `\d+(?=元)` → `['12']` |
| `(?!...)` | 负向先行 | 右侧不能匹配 `...` | `\d+(?!\d|元)` → 排除紧跟“元”或数字的数 |
| `(?<=...)` | 正向后行 | 左侧必须匹配 `...` | `(?<=￥)\d+` → `['35']` |
| `(?<!...)` | 负向后行 | 左侧不能匹配 `...` | `(?<!￥)\d+` → 排除紧跟 `￥` 的数 |

**实用案例：千分位格式化（纯正则插入逗号）与密码多规则组合校验**

```python
import re

# 正则表达式与编译原理入门：Lexer / Parser / AST 实战
amount = "1234567890"
print(re.sub(r"(?<=\d)(?=(\d{3})+$)", ",", amount))  # 1,234,567,890

# 正则表达式与编译原理入门：Lexer / Parser / AST 实战
PWD_RE = re.compile(r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)\S{8,32}$")
print(bool(PWD_RE.match("Abc12345")), bool(PWD_RE.match("weakpass")))  # True False
```

**跨引擎限制**：Python 标准库 `re` 要求后行断言 `(?<=...)` 与 `(?<!...)` 必须是**固定宽度**

（如 `(?<=￥)` 合法，而 `(?<=\d+)` 会抛 `re.error: look-behind requires fixed-width pattern`）；JS（ES2018+）支持变长后行断言，Go `regexp` 与 Rust `regex` 均不支持 Lookaround。

#### 2. 致命安全坑：`ReDoS` 灾难性回溯

当 NFA 回溯引擎遇到**歧义的嵌套量词**（如 `(a+)+$`、`(a|aa)+$`、`([a-zA-Z]+)*$`、`(.*a){10}`），且输入末尾包含一个导致整体不匹配的字符（如 `"a" * 30 + "!"`）时，引擎会穷举约 `2^n` 种切分方式，单核 CPU 瞬间飙升至 100%，形成拒绝服务攻击（ReDoS）。

#### 3. 三类高危模式与安全改写对照

| 高危模式（NFA 指数回溯） | 为什么危险 | 安全改写（线性时间） |
| :--- | :--- | :--- |
| `^(a+)+$` | 内外量词重叠匹配同一批 `a` | `^a+$` |
| `^([a-zA-Z0-9._%+-]+)*@` | `*` 包裹 `+`，大量 `@` 缺失输入触发爆回溯 | `^[a-zA-Z0-9._%+-]+@` |
| `.*foo.*bar.*baz$` | 多段重叠 `.*` 组合回溯 | 分段 `in` / `str.find` 或原子组 / RE2 |
| `^(\s*\w+\s*)+$` | 连续 `\s*` 与 `\w+` 边界重叠 | `^\s*(?:\w+\s+)*\w+\s*$` |

#### 4. 工程 4 道防 ReDoS 硬防线

1. **消除嵌套/重叠量词**：拆分相邻可互相吞噬的字符集合，确保同一字符只有唯一归属路径。
2. **前置输入长度上限**：先判断 `if len(s) > 256: return False`，再进入正则校验。
3. **改用线性时间引擎**：处理不可信用户文本或用户自定义正则时，使用 **Google `RE2`**（Python 绑定 `google-re2`）、**Go `regexp`**、**Rust `regex`**。
4. **正则静态检测与超时隔离**：CI 中引入 `safe-regex` / `recheck` 扫描动态正则；Python 3.11+ 的第三方 `regex` 库或独立子进程可设置 `timeout`。

> **安全边界提示**：ReDoS 复现实验仅允许在本地使用 `n <= 22` 的测试串观察增长曲线，严禁向任何他人或线上服务发送恶意构造串。

### 第 5 课 什么时候不要用正则？（理论边界）

#### 1. 理论边界：常见误判与修正办法

标准正则表达式等价于**有限状态自动机（Finite Automaton）**，状态数是有限且固定的，没有可无限增长的调用栈，因此**无法精确匹配任意深度嵌套的成对结构**（如括号 `((()))`、嵌套 HTML `<div><div></div></div>`、嵌套 JSON 对象）。

| 任务类型 | 错误做法 | 正确工具 |
| :--- | :--- | :--- |
| **解析 HTML / XML** | `<div[^>]*>(.*?)</div>` | `BeautifulSoup` / `lxml` / 浏览器 DOMParser |
| 解析 JSON / YAML / TOML | 写正则抽取嵌套键值 | `json.loads` / `yaml.safe_load` / `tomllib` |
| **解析编程语言代码或重构调用** | 文本正则全局替换 | `ast` / `LibCST` / `Tree-sitter` / `ts-morph` |
| **校验复杂日期（含闰年）** | 超长日历正则 | `datetime.strptime` / `date.fromisoformat` |
| 校验复杂 URL 或 IPv4/IPv6 | 抄 300 字符正则 | `urllib.parse.urlparse` / `ipaddress.ip_address` |

```python
import ipaddress
from urllib.parse import urlparse

print(ipaddress.ip_address("2001:db8::1").version)  # 6（标准库零误差）
u = urlparse("https://example.com:8443/api?k=1")
print(u.scheme, u.hostname, u.port, u.path)         # https example.com 8443 /api
```

#### 2. 真实工程 3 场景（日志提取 / 批量重命名 / 邮箱初筛）

1. **日志提取与隐私脱敏**：在落盘或输出到 BI 前，对手机号、身份证号、邮箱做最小化脱敏（遵循数据安全与隐私合规要求，避免泄露明文 PII）：

```python
import re

PHONE_RE = re.compile(r"(?<!\d)(1[3-9]\d)\d{4}(\d{4})(?!\d)")
ID_CARD_RE = re.compile(r"(?<!\d)(\d{4})\d{10}(\d{3}[\dXx])(?!\d)")
EMAIL_RE = re.compile(r"([^@\s]{1,2})[^@\s]*(@[^@\s]+\.[^@\s]+)")

def mask_log(text: str) -> str:
    text = PHONE_RE.sub(r"\1****\2", text)
    text = ID_CARD_RE.sub(r"\1**********\2", text)
    text = EMAIL_RE.sub(r"\1***\2", text)
    return text

print(mask_log("用户 13812345678 邮箱 zhangsan@example.com 登录失败"))
# 正则表达式与编译原理入门：Lexer / Parser / AST 实战
```

2. **编辑器批量重构（VS Code 正则替换）**：查找框输入 `oldFn\((\w+),\s*(\w+)\)`，替换框输入 `newFn($2, $1)`，先在 diff 视图逐处核对是否误伤注释或字符串，再确认替换。
3. **邮箱校验原则**：不要复制来源不明的超长 RFC 邮箱正则（既难维护又常藏 ReDoS）。工程上先用简单初筛 `^[^@\s]+@[^@\s]+\.[^@\s]+$`（同时限制总长度 ≤ 254）拦截明显手误，真实有效性通过发送验证邮件确认。

### 第 6 课 预编译正则与跨语言差异对照

循环处理十万行日志时，应将 `re.compile(...)` 放在函数外或模块级复用，并用 `re.VERBOSE`（`re.X`）给复杂模式加注释提高可读性：

```python
import re

KEY_VAL_RE = re.compile(r"""
    (?P<key>[a-zA-Z_][a-zA-Z0-9_]*)   # 参数名
    \s*=\s*                           # 等号两侧允许空白
    (?:"(?P<qval>[^"]*)"|(?P<val>\S+))# 带引号值或无空白值
""", re.VERBOSE)

for m in KEY_VAL_RE.finditer('env=prod msg="hello world" code=200'):
    print(m.group("key"), "=>", m.group("qval") or m.group("val"))
```

#### 1. 预编译正则：概念来路与适用边界

| 特性 | Python `re` | JS `RegExp` | Go `regexp`；Rust `regex`；Java `Pattern` |
| :--- | :--- | :--- | :--- |
| **线性时间防 ReDoS** | 否（NFA） | 否（NFA） | 是（RE2）；是（混合 DFA）；否（NFA） |
| **命名捕获组** | `(?P<n>...)` | `(?<n>...)` | `(?P<n>...)`；`(?P<n>...)`；`(?<n>...)` |
| 反向引用 `\1` | 支持 | 支持 | 不支持；不支持；支持 |
| 前行断言 `(?=...)/(?!...)` | 支持 | 支持 | 不支持；不支持；支持 |
| 变长后行断言 `(?<=...)` | 不支持（仅定长） | 支持 | 不支持；不支持；有限支持 |
| **原子组 / 占有量词** | Python 3.11+ 支持 | 不支持 | 不支持；不支持；支持 |
| 注释模式 `(?x)` | 支持 | 不支持 | 支持；支持；支持 |

## 第二部分：编译原理直觉与 AST 实战

### 第 7 课 编译器/解释器流水线全景

#### 1. 正则表达式与编译原理入门（第 7 课）：操作顺序与验收点

处理结构化文本与编程语言的标准流水线与“阅读并执行商业合同”一致：先认词、再析句、再查矛盾、最后执行或翻译。

```text
源码文本: "price * (10 + 2)"
    │
    ▼  [1] 词法分析 Lexer
Token 流: [IDENT(price), STAR, LPAREN, NUM(10), PLUS, NUM(2), RPAREN]
    │
    ▼  [2] 语法分析 Parser（按 BNF 优先级）
AST 抽象语法树:
        (*)
       /   \
   price   (+)
          /   \
         10    2
    │
    ▼  [3] 语义分析 / 类型检查（变量是否定义？类型是否匹配？）
    │
    ├──► [4a] 解释器（直接遍历 AST 求值，如早期脚本/公式引擎）
    └──► [4b] 编译器（转成 IR → 优化 → 字节码/机器码，如 C/Rust/Java）
```

#### 2. 第一步：`Lexer`（词法分析器）

Lexer 从左到右扫描源码，跳过空白与注释，将连续字符打包为带类型、字面量、行号、列号的 `Token`。

完成词法分析后，Parser 不再关心空格缩进或多位数字拼接。

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Token:
    kind: str
    value: str
    line: int
    col: int

KEYWORDS = {"AND", "OR", "NOT", "true", "false"}

def lex(src: str) -> list[Token]:
    tokens: list[Token] = []
    i, line, col = 0, 1, 1
    while i < len(src):
        ch = src[i]
        if ch == "\n":
            i += 1; line += 1; col = 1; continue
        if ch in " \t\r":
            i += 1; col += 1; continue
        if ch.isdigit():
            start, scol = i, col
            while i < len(src) and (src[i].isdigit() or src[i] == "."):
                i += 1; col += 1
            tokens.append(Token("NUM", src[start:i], line, scol))
            continue
        if ch.isalpha() or ch == "_":
            start, scol = i, col
            while i < len(src) and (src[i].isalnum() or src[i] == "_"):
                i += 1; col += 1
            word = src[start:i]
            kind = "KW" if word in KEYWORDS else "IDENT"
            tokens.append(Token(kind, word, line, scol))
            continue
        if ch in "+-*/()":
            tokens.append(Token("OP", ch, line, col))
            i += 1; col += 1; continue
        raise SyntaxError(f"第 {line} 行第 {col} 列：非法字符 {ch!r}")
    tokens.append(Token("EOF", "", line, col))
    return tokens

print(lex("price * (10 + 2)"))
```

**易错点**：解析双字符运算符（如 `==`、`!=`、`>=`、`<=`）时，必须遵循 **最长匹配原则（Maximal Munch）**，先判断双字符 `src[i:i+2]`，再回退单字符 `=` / `!` / `>` / `<`。

### 第 8 课 第二步：上下文无关文法（BNF）与运算符优先级

#### 1. BNF：常见误判与修正办法

计算机之所以知道 `1 + 2 * 3` 等于 `7` 而不是 `9`，靠的是**分层文法（优先级越高的运算符越靠内层）**，以及用递归支持任意深度的括号嵌套：

```text
expr   -> term ( ('+' | '-') term )*      # 最低优先级：加减（左结合）
term   -> unary ( ('*' | '/') unary )*    # 较高优先级：乘除（左结合）
unary  -> ('-' | '+') unary | factor      # 一元正负号（右结合，支持 --5）
factor -> NUMBER | IDENT | '(' expr ')'   # 最高优先级：原子值与括号递归
```

**结合性常见错误**：减法 `10 - 3 - 2` 必须用 **`while` 循环** 实现左结合 `((10 - 3)

- 2) = 5`；

如果误写成右递归 `term '-' expr`，会错算成 `10 - (3 - 2) = 9`！

而幂运算 `2 ** 3 ** 2` 则相反，属于右结合 `2 ** (3 ** 2) = 512`。

#### 2. 第三步：手写递归下降 Parser

主流工业编译器（GCC、Clang、Go、Rust、TypeScript、CPython 现已用 PEG）大多采用手写或基于直观文法生成的方式，而非强行手填 LR(1) 状态表。BNF 中的每条产生式，直接一一对应一个 `parse_xxx()` 函数。

```python
from dataclasses import dataclass

@dataclass
class Num: value: float
@dataclass
class BinOp: op: str; left: object; right: object
@dataclass
class UnaryOp: op: str; operand: object

class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0

    def peek(self) -> Token:
        return self.tokens[self.pos]

    def eat(self, expected_kind: str | None = None, expected_val: str | None = None) -> Token:
        tok = self.peek()
        if expected_kind and tok.kind != expected_kind:
            raise SyntaxError(f"第 {tok.line} 行第 {tok.col} 列：期望 {expected_kind}，实际得到 {tok.kind}({tok.value!r})")
        if expected_val and tok.value != expected_val:
            raise SyntaxError(f"第 {tok.line} 行第 {tok.col} 列：期望 {expected_val!r}，实际得到 {tok.value!r}")
        self.pos += 1
        return tok

    def parse(self):
        node = self.parse_expr()
        if self.peek().kind != "EOF":
            tok = self.peek()
            raise SyntaxError(f"第 {tok.line} 行第 {tok.col} 列：多余 token {tok.value!r}")
        return node

    def parse_expr(self):
        node = self.parse_term()
        while self.peek().kind == "OP" and self.peek().value in ("+", "-"):
            op = self.eat().value
            node = BinOp(op, node, self.parse_term())
        return node

    def parse_term(self):
        node = self.parse_unary()
        while self.peek().kind == "OP" and self.peek().value in ("*", "/"):
            op = self.eat().value
            node = BinOp(op, node, self.parse_unary())
        return node

    def parse_unary(self):
        if self.peek().kind == "OP" and self.peek().value in ("+", "-"):
            return UnaryOp(self.eat().value, self.parse_unary())
        return self.parse_factor()

    def parse_factor(self):
        tok = self.peek()
        if tok.kind == "NUM":
            self.eat()
            return Num(float(tok.value) if "." in tok.value else int(tok.value))
        if tok.kind == "OP" and tok.value == "(":
            self.eat()
            node = self.parse_expr()
            self.eat("OP", ")")
            return node
        raise SyntaxError(f"第 {tok.line} 行第 {tok.col} 列：需要数字或 '('，遇到 {tok.value!r}")
```

**常见错误 vs 正确做法**：忘记在顶层 `parse()` 检查 `self.peek().kind == "EOF"`，会导致 `"1 + 2 )"` 这种尾巴带多余右括号的非法输入静默解析出 `3`。

### 第 9 课 第四步：`AST`（抽象语法树）结构与工具生态

#### 1. 抽象语法树：对比项与选择依据

对比 **CST（具体语法树）** 与 **AST（抽象语法树）**：CST 保留所有空格、注释、逗号与括号（适合代码格式化工具 **Prettier / LibCST**）；AST 去掉语法噪音，仅保留程序逻辑结构（适合类型检查、优化、求值）。

| 工具类别 | 代表工具 | 使用 AST 的方式 |
| :--- | :--- | :--- |
| **代码格式化** | Prettier / Ruff format / `gofmt` | 解析成语法树，再按统一宽度与缩进重新打印 |
| **静态检查** | ESLint / Ruff / Semgrep | 遍历 AST 匹配危险节点（如禁用 `eval`、SQL 拼接） |
| **语法转译** | Babel / TypeScript / SWC | 将新语法 AST 节点改写为兼容旧环境的 AST 节点 |
| 代码检索与 RAG（先查本地资料再让大模型作答） | Tree-sitter | 按完整函数/类 AST 边界切块，避免机械按行数截断 |

#### 2. 遍历 AST：访问者模式与安全沙箱求值

**安全红线**：业务需要支持运营配置公式 `price * 0.8 + 10` 时，直接调用 Python `eval(user_expr)` 会让攻击者通过

`__import__('os').system(...)`

获得服务器执行权限（RCE）。

正确方案是使用 `ast.parse(..., mode='eval')` + **白名单访问者求值**，并防御除零与超大指数（如 `9**9**9` 耗尽内存和 CPU 的算术炸弹）。

```python
import ast
import operator

BIN_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}
UNARY_OPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}

def safe_eval(expr: str, env: dict[str, int | float] | None = None) -> int | float:
    if len(expr) > 256:
        raise ValueError("表达式过长")
    tree = ast.parse(expr, mode="eval")
    env = env or {}

    def visit(node: ast.AST, depth: int = 0) -> int | float:
        if depth > 20:
            raise ValueError("嵌套层级过深")
        if isinstance(node, ast.Expression):
            return visit(node.body, depth + 1)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return node.value
        if isinstance(node, ast.Name) and node.id in env:
            return env[node.id]
        if isinstance(node, ast.BinOp) and type(node.op) in BIN_OPS:
            left, right = visit(node.left, depth + 1), visit(node.right, depth + 1)
            if isinstance(node.op, ast.Div) and right == 0:
                raise ZeroDivisionError("禁止除零")
            return BIN_OPS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in UNARY_OPS:
            return UNARY_OPS[type(node.op)](visit(node.operand, depth + 1))
        raise ValueError(f"不允许的语法节点: {type(node).__name__}")

    return visit(tree)

print(safe_eval("price * 0.8 + 10", {"price": 100}))  # 90.0
```

注意 Python 中 `isinstance(True, int)` 为 `True`，因此白名单里必须显式排除 `bool`。

### 第 10 课 编译器 vs 解释器 vs JIT 即时编译

#### 1. 正则表达式与编译原理入门（第 10 课）：概念来路与适用边界

| 执行方式 | 代表语言 / 运行时 | 典型特征 | 启动速度；峰值吞吐；分发形态 |
| :--- | :--- | :--- | :--- |
| **AOT 提前编译** | C / C++ / Rust / Go | 构建期编为原生机器码 | 极快（毫秒）；极高；单文件原生二进制 |
| **字节码解释器** | CPython（3.13 起实验性 JIT） / Lua | 编译为中间字节码由 VM 解释 | 快；纯循环偏慢；源码 + 运行时 |
| **JIT 即时编译** | JVM (HotSpot) / V8 (JS/Node) | 先解释启动，热点循环运行时编机器码 | 中等（需预热）；高；字节码/源码 + 虚拟机 |

实际选型并非非黑即白：现代虚拟机（JVM、V8）通常同时包含解释器、多层 JIT（C1/C2 或 Sparkplug/Maglev/TurboFan）与 GC，具体特性随版本演进，以各运行时官方最新文档为准。

#### 2. Tree-sitter：现代编辑器与 AI Agent 的代码理解底座

传统编辑器靠大量正则实现语法高亮，遇到多行模板字符串、嵌套注释或未写完的括号就会着色错乱。

`Tree-sitter` 提供：

- **容错解析（Error-Tolerant）**：代码写一半还没打完 `}`，仍能生成带 `ERROR` 节点的可用语法树。
- **增量解析（Incremental Parsing）**：用户每敲一个字符，只重新解析受影响的局部子树，耗时通常在毫秒级以内。
- **S-expression 查询语言**：用声明式模式精准抓取函数名、导入路径、类方法签名，广泛用于 IDE 跳转、代码审计与 AI Coding Agent 上下文切块。

#### 3. 设计一个小巧实用的规则 DSL

当风控/运营规则需要频繁调整（如 `amount >= 100 AND (vip == true OR region == "CN")`），既不想每次改规则都发版，又不能放开任意脚本执行时，可设计仅含少量关键字的迷你规则 DSL：

```text
or_expr  -> and_expr ( 'OR' and_expr )*
and_expr -> not_expr ( 'AND' not_expr )*
not_expr -> 'NOT' not_expr | cmp_expr | '(' or_expr ')'
cmp_expr -> IDENT ( '==' | '!=' | '>=' | '<=' | '>' | '<' ) LITERAL
```

工程落地 4 步：1) 发布规则前先走 Lexer + Parser 做静态语法与字段白名单校验；2) 将 AST 缓存到内存，避免每次请求重复解析字符串；3) 对字符串比较与集合 `IN` 限制长度，杜绝资源耗尽；4) 保留规则版本与审计日志，支持一键回滚。

## 第三部分：工程应用与通关实战

### 第 11 课 JSON 解析与报错行号提示

#### 1. JSON 解析：常见误判与修正办法

实用 Parser 的诊断信息应包含：**行列号 + 源码对应行 + `^` 指针 + 期望内容**。例如：

```text
SyntaxError: 第 3 行第 12 列：期望 ',' 或 '}'，实际遇到 ']'
  3 |   "items": [1, 2
    |            ^
```

实现技巧：1) 保留原始源码行数组 `lines = src.splitlines()`；2) 每个 Token 构造时携带 `(line, col)`；

3) 抛错辅助函数统一拼接 `lines[line - 1]` 与 `" " * (col - 1) + "^"`；4) 若需一次报出多个错误，可在遇错时跳过至下一个同步符号（如 `;`、`}`）继续解析（Panic Mode Recovery）。

#### 2. 静态分析与自动化代码迁移（Codemod）

把全仓 600 处 `fetchUser(id, true)` 迁为

`fetchUser({ id, cache: true })` 时，正则替换容易误改注释、字符串字面量与多行格式化调用。应使用 AST/CST Codemod 工具：

| 语言生态 | 推荐工具 | 特点 |
| :--- | :--- | :--- |
| **JS / TS** | `jscodeshift` / `ts-morph` | 精准识别作用域与类型签名 |
| **Python** | `LibCST` | 无损保留原有注释、空行与排版格式 |
| **Go** | `go/ast` + `go/parser` | 标准库内置 AST 工具链 |
| **多语言结构匹配** | `ast-grep`（基于 Tree-sitter） | 类代码模板语法做跨文件批量改写 |

Codemod 标准流程：小范围样本试跑 → `git diff` 人工抽查注释/字符串/边界调用 → 跑全仓静态检查与测试 → 确认无误后分

批合入。

#### 3. 高频面试题速答

1. **贪婪 `.*` vs 懒惰 `.*?` 区别**：贪婪尽可能多匹配并在后续失败时回溯；懒惰尽可能少匹配并在后续失败时向右扩张。不跨界场景优先写否定字符类（如 `[^"]*`）。
2. **什么是 ReDoS 及防御手段**：含嵌套/重叠量词的正则在 NFA 回溯引擎上遇到特定不匹配输入时产生指数级回溯打满 CPU。防御：消除嵌套量词、限制输入长度、使用 RE2 / Go `regexp` / Rust `regex` 线性引擎、配置超时与静态扫描。
3. **为何正则不能解析任意嵌套括号/HTML**：标准正则等价于有限状态机，缺少无界栈记忆，无法计数任意深度嵌套；须用上下文无关文法 Parser 或专用 DOM/JSON/AST 解析器。
4. **Lexer 与 Parser 分工**：Lexer 负责扫描字符、跳过空白注释、输出带行列号的 Token 流并拦截非法字符；Parser 负责按 BNF 优先级与结合性将 Token 流构建为 AST。
5. **为何禁用 `eval()`**：`eval()` 允许执行任意宿主语言代码（如模块导入、系统命令调用），引发严重 RCE；应采用 AST 白名单求值或受限规则 DSL。

### 第 12 课 用 Python `ast` 写一个禁止执行危险函数的安全计算器

验收清单：

1. 使用 `ast.parse(expr, mode="eval")` 解析，严禁调用 `eval()` / `exec()` / `compile()`。
2. 白名单节点仅放行 `Expression`、`Constant`（排除 `bool`，仅 `int/float`）、`BinOp`（`+ - * /` 及限幅 `**`）、`UnaryOp`（`+ -`）。
3. **拦截算术炸弹**：除数为 `0` 抛 `ZeroDivisionError`；`**` 限制底数与指数绝对值范围（如 `abs(right) > 100` 直接拒绝），防止 `9**9**9` 冻结进程；限制最大长度（≤ 256）与递归深度（≤ 20）。
4. 验证以下用例：
   - **合法**：`(10 + 20) * 3` → `90`；`-5 + 2 ** 3` → `3`；
   - **拦截**：`__import__('os').system('echo hack')`、`().__class__.__mro__`、`9**9**9`、`1 / 0`、`True + 1`（全部抛明确异常）。

#### 1. 安全计算器：概念来路与适用边界

**做什么**：用 Python `ast` 解析并自己解释四则表达式，只允许数字、加减乘除和括号，彻底拒绝属性访问、函数调用与超大表达式。

最低版本：`Python 3.12+`（以官方最新文档为准）。建目录并创建文件：

```bash
mkdir safe-calc && cd safe-calc
```

完整代码 `safe_calc.py`：

```python
import ast

MAX_NODES = 80
MAX_DEPTH = 12

class UnsafeExpression(ValueError):
    pass

def evaluate(source: str) -> int:
    try:
        tree = ast.parse(source, mode="eval")
    except SyntaxError as error:
        raise UnsafeExpression("syntax_error") from error
    nodes = list(ast.walk(tree))
    # 节点数与深度都有界，避免递归和超长表达式拖垮服务进程
    if len(nodes) > MAX_NODES:
        raise UnsafeExpression("expression_too_large")
    if depth(tree.body) > MAX_DEPTH:
        raise UnsafeExpression("expression_too_deep")

    def visit(node: ast.AST) -> int:
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and type(node.value) is int:
            return node.value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = visit(node.operand)
            return value if isinstance(node.op, ast.UAdd) else -value
        if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)):
            left, right = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Add):
                return left + right
            if isinstance(node.op, ast.Sub):
                return left - right
            if isinstance(node.op, ast.Mult):
                return left * right
            if right == 0:
                raise UnsafeExpression("division_by_zero")
            if left % right != 0:
                raise UnsafeExpression("non_integer_result")
            return left // right
        # 白名单之外统一拒绝，绝不调用 eval 或 getattr
        raise UnsafeExpression(f"forbidden_node:{type(node).__name__}")
    return visit(tree)

def depth(node: ast.AST) -> int:
    children = list(ast.iter_child_nodes(node))
    return 1 if not children else 1 + max(depth(child) for child in children)

print(evaluate("(12 + 8) * 3 - 10 / 2"))
for payload in ("2 ** 100", "__import__('os').system('id')"):
    try:
        evaluate(payload)
    except UnsafeExpression as error:
        print(f"blocked={error}")
```

运行命令：`python safe_calc.py`

预期输出：

```text
55
blocked=forbidden_node:BinOp
blocked=forbidden_node:Call
```

**故意改错**：把 `12 / 5` 放进表达式，会得到 `non_integer_result`；原因是你把计算器承诺为整数域而不是浮点；修法：要么明确写整数除法规则，要么一次切换到 `Decimal` 并在除零、精度和舍入上重新写测试。

#### 2. Lv2｜进阶升级（正规一线团队目录结构）

```text
expression-engine/
├── src/{lexer,parser,ast_policy,runtime}/
├── src/policies/{node_whitelist,resource_budget}.py
├── tests/{parser,policy,property}/
├── fixtures/{valid,malicious}/
├── pyproject.toml
└── .github/workflows/compiler.yml
```

| 层 | 职责 | 零基础提醒 |
| :--- | :--- | :--- |
| **Lexer/Parser** | 把字符变成 Token 与语法树 | 不执行业务计算 |
| **AST Policy** | 节点、深度、长度、资源预算 | 默认拒绝而非黑名单 |
| **Runtime** | 解释或编译求值 | 不调用宿主执行任意代码 |

关键增量 `src/policies/budget.py`：把所有资源上限集中成可测试策略对象。

```python
from dataclasses import dataclass
import ast

@dataclass(frozen=True)
class Budget:
    max_nodes: int = 80
    max_depth: int = 12
    max_literals: int = 30

    def check(self, tree: ast.Expression) -> None:
        nodes = list(ast.walk(tree))
        # 节点数与深度同时受限，防止宽树和深递归耗尽解释器栈
        if len(nodes) > self.max_nodes:
            raise ValueError("too_many_nodes")
        # 字面量数量单独设阈值，超长整数拼接不能只靠节点数判断
        literals = sum(isinstance(node, ast.Constant) for node in nodes)
        if literals > self.max_literals:
            raise ValueError("too_many_literals")
        if self._depth(tree.body) > self.max_depth:
            raise ValueError("too_deep")

    def _depth(self, node: ast.AST) -> int:
        children = list(ast.iter_child_nodes(node))
        return 1 if not children else 1 + max(self._depth(child) for child in children)
```

#### 3. Lv3｜准上线加固门禁（5 项）

- **密钥与运行隔区**：解析器不读取环境变量与文件系统，表达式上限由配置注入；任何外部变量必须走显式白名单表，禁止把宿主对象、模块或函数放进求值上下文。
- **可观测与脱敏**：记录表达式哈希、节点数、深度、缓存命中和拒绝节点类型，不记录原始医疗、财务或用户输入；错误码区分语法、策略、资源与除零，便于告警而不泄漏内部堆栈。
- **稳定性与资源限制**：节点、深度、字面量、整数位宽和单次求值时间均有界；解析与执行在隔离进程或线程外超时终止，缓存按哈希与版本失效，防止恶意表达式反复占用 CPU。
- **安全**：AST 采用白名单，任何 Call/Attribute/Subscript/Comprehension/Lambda 默认拒绝；不调用 `eval/exec/compile/exec`，测试覆盖导入、属性穿越、双下划线和超长幂运算，错误不泄露源码片段。
- **CI 与回滚**：流水线运行类型检查、单元/属性测试、恶意样例回归与 fuzz；语法版本与策略版本一起进入发布清单，策略误杀时回滚到上一规则集并保留被拒样本供复现。
- **可测验收**： 正常四则样例输出与手工计算一致，`2 ** 100` 与 `__import__` 均被策略拒绝； 10,000 个超长或超深输入在 X ms 内结束且内存峰值有上限，错误码分布可在指标中查询。
