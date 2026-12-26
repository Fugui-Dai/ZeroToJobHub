# 正则表达式与编译原理入门：Lexer / Parser / AST 实战（22 课 + 2 附录）

> **权威参考与工具**：[MDN 正则表达式指南](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Regular_expressions) · [Crafting Interpreters（免费神书）](https://craftinginterpreters.com/) · [Tree-sitter 官网](https://tree-sitter.github.io/tree-sitter/)
> *安全提示：**永远警惕 ReDoS 正则灾难回溯漏洞！** 绝不要把用户随便提交的不受控复杂正则放进服务端回溯引擎直接跑！*

> **前置知识与本课定位**：学正则零基础可上手；编译/AST 阶段建议懂任一编程语言基础（Python / JS / Go / Rust）。理解 **正则 + Lexer + Parser + AST**，你就能看懂代码格式化器、SQL 解析、Linter 与 AI 代码分析工具是怎么工作的！

## 阶段一：正则表达式不再靠死背（第 1–9 课）
### 第 1 课 `【零基础必修】` 实时离线正则测试器
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `regex_tester_lab`。
### 第 2 课 `【零基础必修】` 常用元字符一张表：`^ $ . \d \w \s [abc]`
记住小写匹配、**大写取反**（`\d` 数字 vs `\D` 非数字；`\s` 空白 vs `\S` 非空白！）。
### 第 3 课 `【零基础必修】` 量词与贪婪 vs 懒惰匹配（`* + ? {m,n}`）
`.*` 默认 **贪婪**（一口吞到最后一个匹配！），加个 `?` 变 `.*?` 才是 **懒惰**（见好就收，提引号内容高频坑！）。
### 第 4 课 `【核心必学】` 捕获组 `()`、命名组 `(?<name>...)` 与非捕获 `(?:...)`
用分组精准拆出日志里的 `日期 / 级别 / 接口路径`，不想占编号就用 `(?:...)`。
### 第 5 课 `【核心必学】` 前瞻与后顾断言（Lookaround）
“只匹配后面紧跟着 `元` 的数字”：`\d+(?=元)`——零宽度不消耗字符！
### 第 6 课 `【核心必学】` **致命安全坑：`ReDoS` 灾难性回溯！**
像 `(a+)+$` 遇上 `"aaaaaaaaaaaaaaaaX"` 会指数级回溯让单核 CPU 当场卡死 100%！**防线**：避免嵌套量词、限制输入长度、或用线性时间引擎（如 Go/Rust **`RE2` / `regex` crate**！）。
### 第 7 课 `【核心必学】` 什么时候**不要**用正则？（铁律！）
**别用正则去硬解析嵌套 HTML / XML / JSON / 完整编程语言！** 正则理论上是“有限状态机”，数不清无限多层括号嵌套！遇到嵌套结构请老老实实请 Parser / DOM 解析器上场。
### 第 8 课 `【核心必学】` 真实工程 3 场景（日志提取 / 批量重命名 / 邮箱初筛）
提醒：**验证邮箱真有效别写 400 字怪兽正则**——简单查 `@` + 发一封验证邮件才是真靠谱！
### 第 9 课 `【核心必学】` 预编译正则与跨语言差异
在循环外编译 `re.compile(...)`，注意 Python/JS/Go/Rust 在反向引用与断言支持上差异明显。

<details>
<summary>自测：为什么绝不应该用正则表达式去解析任意嵌套的 HTML 标签或算术括号表达式？</summary>
标准正则等价于有限自动机，无法可靠记住任意深度的递归嵌套状态（如 <div><div>...</div></div>）。必须使用栈或递归下降 Parser 解析成 AST。
</details>

## 阶段二：编译原理直觉与 AST 实战（第 10–18 课）
### 第 10 课 `【核心必学】` 编译器/解释器流水线全景
`源码文本 → Lexer（词法分词） → Token 流 → Parser（语法分析） → AST（抽象语法树） → 校验/优化/求值或生成目标代码`。
### 第 11 课 `【核心必学】` 第一步：`Lexer`（词法分析器）
把 `"1 + 2 * 3"` 切成一个个带类型的积木：`[NUM(1), PLUS, NUM(2), STAR, NUM(3)]`，顺手跳过空格和注释！
### 第 12 课 `【核心必学】` 第二步：上下文无关文法（BNF）与运算符优先级
为什么 `1 + 2 * 3` 是 `7` 不是 `9`？文法把加减法放在外层 `expr`，把乘除法放在更紧的内层 `term`！
### 第 13 课 `【核心必学】` 第三步：手写递归下降 `Parser`（最好懂的解析法！）
每个文法规则就是一个函数！你不需要一开始去背晦涩的 LR 状态机表格。
### 第 14 课 `【核心必学】` 第四步：`AST`（抽象语法树）到底长啥样？
`1 + 2 * 3` 变成一棵树：根节点 `+`，左孩子 `1`，右孩子 `*`（左右孩子 `2` 和 `3`）——**所有格式化器（Prettier）、静态检查（ESLint）、AI 代码索引（Tree-sitter）都在操作这棵树！**
### 第 15 课 `【进阶精通】` 遍历 AST：访问者模式与安全沙箱求值
**防注入神招**：别把用户输入的公式 `"1 + 2"` 丢进 Python **`eval()`**（黑客能直接传 `__import__('os').system(...)` 拿你服务器！）。用 AST 白名单只放行数字与加减乘除节点安全求值！
### 第 16 课 `【进阶精通】` 编译器 vs 解释器 vs JIT 即时编译
AOT（C/Rust 直接编成机器码）、字节码解释（Python/早年 JS）、**JIT（V8/JVM 热点代码运行时编译成机器码）**。
### 第 17 课 `【核心必学】` `Tree-sitter`：现代编辑器与 AI Agent 的代码理解底座
毫秒级增量解析多语言源码，让 AI Agent 按“函数/类边界”精准切片检索而不是傻傻按行数乱砍！
### 第 18 课 `【核心必学】` 设计一个小巧实用的规则 DSL
如电商促销规则、告警过滤表达式：`price >= 100 AND tag == "vip"`，安全、可控、业务可读！

## 阶段三：工程应用与通关实战（第 19–22 课）
### 第 19 课 `【核心必学】` JSON 解析与报错行号提示
好的 Parser 出错必须告诉用户“**第 3 行第 12 列：期望 `)` 但遇到了 `;`**”，而不是干巴巴一句 `syntax error`！
### 第 20 课 `【核心必学】` 静态分析与自动化代码迁移（Codemod）
用 AST 精准把全仓 500 处旧 API 调用自动改成新 API，零正则误伤注释和字符串！
### 第 21 课 `【求职考证】` 高频面试题速答
贪婪 vs 懒惰、ReDoS 原理与防护、为什么正则解析不了嵌套结构、Lexer vs Parser、为什么禁用 `eval()`。
### 第 22 课 `【通关实战】` 用 Python `ast` 写一个“禁止执行危险函数的安全计算器”
只允许 `Constant` + `BinOp (+ - * /)`，遇到任何函数调用直接拒绝抛错，体验 AST 白名单威力！

<details>
<summary>自测：服务端需要计算用户自己输入的数学公式（如 (price * 0.8) + 10），可以直接调 eval() 吗？</summary>
绝对禁止！eval() 可执行任意代码导致远程代码执行（RCE）被接管服务器。正确做法是用轻量递归下降 Parser 或 AST 白名单节点安全求值。
</details>

## 附录
### 附录 A 正则高频速记
- `\d / \w / \s`：数字 / 单词字符 / 空白；`^ / $`：行首 / 行尾；`*? / +?`：懒惰量词；`(?:...)`：非捕获组；`(?=...)`：正向预查。

### 附录 B 5 大常见踩坑
1. 嵌套量词正则引发线上 ReDoS CPU 100%。
2. 贪婪 `.*` 把两段引号之间的内容全吞成一段。
3. 试图用正则解析嵌套 HTML/JSON/代码。
4. 用 `eval()` 直接跑用户输入表达式引发 RCE。
5. 跨语言拷贝正则忘了不同引擎对断言/转义的差异。

### 附录 C：18 行递归下降四则运算 Parser + 安全正则测试（Python）

```python
import re

# 1) 递归下降求值（支持 + - * / 与括号——正则永远做不好的嵌套语法）
TOKEN_RE = re.compile(r"\s*(\d+|[+\-*/()])")

def eval_expr(src: str) -> int:
    tokens = TOKEN_RE.findall(src)
    pos = 0

    def peek():
        return tokens[pos] if pos < len(tokens) else None

    def parse_factor() -> int:
        nonlocal pos
        tok = peek()
        if tok == "(":
            pos += 1
            val = parse_expr()
            assert peek() == ")", "缺少右括号"
            pos += 1
            return val
        assert tok and tok.isdigit(), f"非法 token: {tok}"
        pos += 1
        return int(tok)

    def parse_term() -> int:
        nonlocal pos
        val = parse_factor()
        while peek() in ("*", "/"):
            op = tokens[pos]; pos += 1
            rhs = parse_factor()
            val = val * rhs if op == "*" else val // rhs
        return val

    def parse_expr() -> int:
        nonlocal pos
        val = parse_term()
        while peek() in ("+", "-"):
            op = tokens[pos]; pos += 1
            rhs = parse_term()
            val = val + rhs if op == "+" else val - rhs
        return val

    res = parse_expr()
    assert pos == len(tokens), "存在未消费 token"
    return res

print(eval_expr("2 + 3 * (4 + 1)"))  # 输出 17
```

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 写正则永远警惕 **ReDoS 灾难回溯**（如 `(a+)+$` 遇到一串 `aaaaX` 会卡死 CPU 数十分钟！）——避免嵌套量词，或换线性时间引擎 **`re2` / Rust `regex`**。
2. 记住“**正则解不了嵌套括号/HTML/JSON**”！一旦遇到需要配对递归的结构，立刻升级成手写递归下降 Parser 或成熟 AST 解析器（绝别拿正则硬解析 HTML！）。
3. 复杂正则一定加注释标志（Verbose / `(?x)`）并配齐边界单测（空串、超长串、Unicode、换行）。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：正则写嵌套量词 `(a+)+$` 遭遇恶意输入引发 ReDoS 回溯卡死 CPU 数分钟、用正则硬解析嵌套 HTML/JSON 永远修不完边界 Bug。救火顺序：① 立刻限制输入长度或换线性时间引擎（如 RE2/Go regexp）；② 嵌套语法立刻放弃正则改写递归下降 Parser；③ 边界用模糊测试验证。

### 三、随身工具箱与老手组合口诀
- regex101.com（逐帧回放匹配步骤，一眼抓出性能回溯爆炸点！）
- AST Explorer（在线实时看 JS/TS/Python/SQL 解析后的完整语法树）
- tree-sitter（现代编辑器与代码分析神器级增量 Parser）

> **组合用法口诀**：简单词法匹配用正则并加锚点/非贪婪 → 涉及括号匹配/嵌套结构一律手写 Lexer + AST → 调试正则用可视化回溯步数器测最坏输入。

### 四、「一招验真」带徒弟自检
- **通关动作**：用一段 25 个 `a` 加一个 `!` 的恶意字符串验证嵌套量词正则为何骤慢，再写出无灾难性回溯的替代式或手写 20 行表达式求值 AST。
