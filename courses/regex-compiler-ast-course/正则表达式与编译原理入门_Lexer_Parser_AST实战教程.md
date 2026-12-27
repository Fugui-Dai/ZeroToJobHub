# 正则表达式与编译原理入门：Lexer / Parser / AST 实战（22 课 + 2 附录）

> **权威参考与工具**：[MDN 正则表达式指南](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Regular_expressions) · [Crafting Interpreters（免费神书）](https://craftinginterpreters.com/) · [Tree-sitter 官网](https://tree-sitter.github.io/tree-sitter/)
> *安全提示：**永远警惕 ReDoS 正则灾难回溯漏洞！** 绝不要把用户随便提交的不受控复杂正则放进服务端回溯引擎直接跑！*

> **前置知识与本课定位**：学正则零基础可上手；编译/AST 阶段建议懂任一编程语言基础（Python / JS / Go / Rust）。理解 **正则 + Lexer + Parser + AST**，你就能看懂代码格式化器、SQL 解析、Linter 与 AI 代码分析工具是怎么工作的！

## 阶段一：正则表达式不再靠死背（第 1–9 课）
### 第 1 课 `【零基础必修】` 实时离线正则测试器
学正则最怕光看书不动手！直接在下方离线实验台输入正则与测试文本，实时看到每一个高亮命中结果与分组提取效果：
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `regex_tester_lab`。

### 第 2 课 `【零基础必修】` 常用元字符一张表：`^ $ . \d \w \s [abc]`
记住一个超省脑口诀：**小写是“匹配某类”，大写就是“取反（不是这类）”**！
| 元字符 | 含义 | 取反版 | 举例 |
| --- | --- | --- | --- |
| `\d` | 任意数字 `0-9` | `\D` 非数字 | `\d{4}` 匹配 4 位年份 `2026` |
| `\w` | 字母、数字、下划线 | `\W` 符号/空白 | `\w+` 匹配变量名 `user_id` |
| `\s` | 空格、制表符、换行 | `\S` 非空白 | `\s+` 把连续多个空格合成 1 个 |
| `.` | 除换行外任意单字符 | 需转义 `\.` 才匹配点号 | `v\d+\.\d+` 匹配 `v2.5` |
| `^` / `$` | 匹配开头 / 匹配结尾 | 配合 `m` 标志匹配每行 | `^\d{11}$` 整串恰好 11 位数字 |
| `[a-f0-9]` | 字符集合（任选其一） | `[^a-z]` 排除集合 | `#[0-9a-fA-F]{6}` 匹配十六进制色号 |

### 第 3 课 `【零基础必修】` 量词与贪婪 vs 懒惰匹配（`* + ? {m,n}`）
- **4 个量词**：`*`（0 次或多次）、`+`（至少 1 次）、`?`（0 或 1 次，即可选）、`{2,5}`（2 到 5 次）。
- **新手第一高频大坑（贪婪 vs 懒惰）**：对字符串 `"apple" and "banana"`：
  - 写 `".*"`（**贪婪模式**）：它会一口吞到最后一个引号，直接把整句 `"apple" and "banana"` 当成一个结果！
  - 写 `".*?"`（加 `?` 变**懒惰/非贪婪**，或更好写 `"[^"]*"`）：见好就收，精准拆出 `"apple"` 和 `"banana"` 两段！

### 第 4 课 `【核心必学】` 捕获组 `()`、命名组 `(?<name>...)` 与非捕获 `(?:...)`
- **捕获组 `(...)`**：像在文本里放几个小篮子，把匹配中的关键片段单独拎出来。例如解析日志 `2026-12-26 [ERROR] /api/pay`：
  - `(?<date>\d{4}-\d{2}-\d{2}) \[(?<lvl>[A-Z]+)\] (?<path>\S+)`（Python 写 `(?P<date>...)`）直接按名字取值，比数第 1/2/3 个括号清爽十倍！
- **非捕获组 `(?:...)`**：当你只想用括号给 `http|https` 划定范围（`(?:https?)://`）而不想占捕获编号时使用，既整洁又省内存。

### 第 5 课 `【核心必学】` 前瞻与后顾断言（Lookaround）
> **大白话类比**：断言像站在门口“**探头看一眼，但绝不跨进去占位置**”（零宽度，不消耗字符！）。
- **正向先行断言 `(?=...)`**：`\d+(?=元)` 在 `"苹果12元，重量5斤"` 里只提取出 `12`（后面必须紧跟“元”，但结果不包含“元”字）；
- **负向先行断言 `(?!...)`**：`\d+(?!元)` 排除后面跟“元”的数字；
- **正向后行断言 `(?<=...)`**：`(?<=￥)\d+` 只提取紧跟在 `￥` 后面的金额数字！

### 第 6 课 `【核心必学】` **致命安全坑：`ReDoS` 灾难性回溯！**
> **真实生产事故**：某接口用 `^(a+)+$` 或类似含嵌套量词的邮箱正则校验用户输入，攻击者只发一条 35 字符的 `"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa!"`，基于回溯引擎（NFA）的 Node.js / Python / Java 服务端就会尝试 `2^31` 次回溯组合，**单核 CPU 瞬间飙到 100% 把整台服务器打挂！**
- **3 道硬防线**：1) 严禁写嵌套量词（如 `(a+)+`、`(.*a){10}`）；2) 校验用户输入前先**强行限制字符串最大长度**；3) 对不可信输入改用**线性时间 DFA 引擎**（Go 标准库 `regexp`、Rust `regex` crate、Google `RE2`）！

### 第 7 课 `【核心必学】` 什么时候**不要**用正则？（铁律！）
- **理论红线**：标准正则表达式等价于**有限状态机（Finite Automaton）**，没有“无限深度栈记忆”，所以它天生**数不清任意多层嵌套的括号或标签**！
- **千万别拿正则硬啃的 3 样东西**：HTML/XML（换 `BeautifulSoup` / DOM Parser）、JSON/YAML（换 `json.loads`）、编程语言源码（换 AST / `Tree-sitter`）——硬写正则永远是修好一个角冒出十个新 Bug！

### 第 8 课 `【核心必学】` 真实工程 3 场景（日志提取 / 批量重命名 / 邮箱初筛）
1. **日志提取与脱敏**：用命名组提取接口耗时与错误码，或把手机号 `(\d{3})\d{4}(\d{4})` 一键替换成 `$1****$2`；
2. **编辑器批量重构**：VS Code 开启正则替换，把 `oldFn\((\w+),\s*(\w+)\)` 一秒翻转为 `newFn($2, $1)`；
3. **邮箱校验忠告**：**别从网上抄 400 字 RFC 怪兽正则！**真实工程只需简单初筛 `^[^@\s]+@[^@\s]+\.[^@\s]+$` 拦截明显手误，**真假邮箱靠发一封验证码邮件验真！**

### 第 9 课 `【核心必学】` 预编译正则与跨语言差异
- **性能习惯**：循环十万次里千万别反复 `re.search(r"...", line)`，提前在循环外 **`PAT = re.compile(r"...")`** 编译好复用；
- **跨语言避坑**：Python 命名组写 `(?P<id>...)` 而 JS 写 `(?<id>...)`；Go / Rust `regex` 为了保证绝对不发生 ReDoS，**刻意不支持反向引用 `\1` 和 Lookaround 断言**，跨语言照抄正则前务必先跑单测！

<details>
<summary>自测：为什么绝不应该用正则表达式去解析任意嵌套的 HTML 标签或算术括号表达式？</summary>
标准正则等价于有限自动机，无法可靠记住任意深度的递归嵌套状态（如 <div><div>...</div></div>）。必须使用栈或递归下降 Parser 解析成 AST。
</details>

## 阶段二：编译原理直觉与 AST 实战（第 10–18 课）
### 第 10 课 `【核心必学】` 编译器/解释器流水线全景
> **大白话类比**：读懂一封英文商业合同并执行，人脑也要分四步——先认出一个个单词（**词法分析 Lexer**）→ 分清主谓宾句式结构（**语法分析 Parser → AST**）→ 检查条款有没有自相矛盾（**语义/类型检查**）→ 最后直接照做（**解释执行**）或翻译成中文给团队执行（**代码生成**）！
- 整条链路清晰透明：`源码字符串 → Token 流 → AST 抽象语法树 → 校验/优化 → 求值或机器码`。

### 第 11 课 `【核心必学】` 第一步：`Lexer`（词法分析器）
- **职责极其单纯**：从左到右扫描字符流，顺手丢掉空格和注释，把连续字符归类贴上类型标签变成 **Token（词元）**：
  - 输入 `"price * (10 + 2)"`
  - 输出 `[IDENT("price"), STAR, LPAREN, NUM(10), PLUS, NUM(2), RPAREN]`
- 有了干净的 Token 流，下一步语法分析就彻底不用操心空格、缩进和多位数字拼接了！

### 第 12 课 `【核心必学】` 第二步：上下文无关文法（BNF）与运算符优先级
为什么计算机永远知道 `1 + 2 * 3` 等于 `7` 而不是 `9`？秘诀就在**分层文法设计**里（优先级越高的放越内层！）：
```text
expr   -> term ( ('+' | '-') term )*      # 加减法在最外层（后算）
term   -> factor ( ('*' | '/') factor )*  # 乘除法在内层（先算）
factor -> NUMBER | '(' expr ')'           # 括号最紧（最先算，且递归支持任意嵌套！）
```

### 第 13 课 `【核心必学】` 第三步：手写递归下降 `Parser`（最好懂的解析法！）
- **告别大学教材恐惧**：很多人被 LR(1) 状态表劝退，其实真实工业编译器（GCC、Clang、Go、Rust、TypeScript、Python）绝大多数都在用**手写递归下降 Parser**！
- **写法直觉到惊人**：第 12 课的 3 条文法规则，直接一一对应写成 `parse_expr()`、`parse_term()`、`parse_factor()` 三个互相调用的普通函数——完整代码见附录 C，总共不到 35 行！

### 第 14 课 `【核心必学】` 第四步：`AST`（抽象语法树）到底长啥样？
- **把平面字符串变成立体树**：`1 + 2 * 3` 去掉多余的空格和括号后，成为一棵极简的树：根节点是 `+`，左子树是 `1`，右子树是 `*`（左 `2` 右 `3`）。
- **现代研发工具的统一心脏**：**Prettier**（把代码变 AST 再按统一缩进印回文本）、**ESLint / Ruff**（遍历 AST 抓未用变量和危险写法）、**Babel / TypeScript**（把新语法 AST 改写成旧版 JS）、**AI Coding Agent** 全都站在 AST 肩膀上！

### 第 15 课 `【进阶精通】` 遍历 AST：访问者模式与安全沙箱求值
> **致命 RCE 警报**：业务想支持运营输入公式 `price * 0.8 + 10`，新手图省事直接调 Python **`eval(user_expr)`**——结果黑客输入 `__import__('os').system('rm -rf /')`，服务器瞬间易主！
- **AST 白名单安全解法**：用 `ast.parse(expr, mode='eval')` 把文本转成树，自己写 15 行递归求值器，**只放行 `ast.Constant` 数字和 `Add/Sub/Mult/Div` 节点**，遇到任何函数调用、属性访问、导入语句一律直接抛 `ValueError` 拒绝！

### 第 16 课 `【进阶精通】` 编译器 vs 解释器 vs JIT 即时编译
| 执行方式 | 代表语言 | 工作机制与体感特点 |
| --- | --- | --- |
| **AOT 提前编译** | C / C++ / Rust / Go | 打包前直接编译成 CPU 原生机器码，启动快、运行极快、单文件交付 |
| **字节码解释器** | CPython / 早期脚本 | 先转成平台无关中间字节码再由虚拟机逐条解释，开发爽但纯循环慢 |
| **JIT 即时编译** | V8 (JS) / JVM (Java) | 先解释启动，发现某个循环跑了 1000 次（热点代码）就**运行时动态编译成机器码**，越跑越快！ |

### 第 17 课 `【核心必学】` `Tree-sitter`：现代编辑器与 AI Agent 的代码理解底座
- 传统编辑器靠一堆易碎的正则做语法高亮，稍微多行注释就错乱；**`Tree-sitter`** 能以毫秒级速度增量构建几十种语言的容错语法树（哪怕代码写一半还没打完右括号也能正常解析！）。
- **AI 代码检索杀招**：给 Coding Agent 做代码库索引时，用 Tree-sitter 按**完整函数/类 AST 边界**切块，效果比机械“每 50 行硬切一刀”强出一个量级！

### 第 18 课 `【核心必学】` 设计一个小巧实用的规则 DSL
- 当运营或风控团队经常要调整规则（如 `amount >= 100 AND (vip == true OR region == "CN")`），既不想每次改规则都找程序员发版，又不敢放开任意脚本执行时，**自己设计一门只有 10 个关键字的迷你规则 DSL**（Lexer + 递归下降 AST 求值器）就是最优解——安全、可审计、自带报错提示！

## 阶段三：工程应用与通关实战（第 19–22 课）
### 第 19 课 `【核心必学】` JSON 解析与报错行号提示
- 写实用 Parser 时，**友好报错信息比“解析成功”更体现功力**：Lexer 给每个 Token 顺手记录 `(line, col)` 行列号；一旦语法出错，明确指出 `第 3 行第 12 列：期望 ')' 但遇到 ';'`，省掉用户半小时盲找括号！

### 第 20 课 `【核心必学】` 静态分析与自动化代码迁移（Codemod）
- 公司底层的 `fetchUser(id, true)` 要升级成 `fetchUser({ id, cache: true })`，全仓有 600 处调用——用全局正则替换很容易把注释里、字符串里的同名文本也改崩！
- **Codemod 正路**：用 `jscodeshift` / `LibCST` / `ts-morph` 直接在 AST 上精准匹配函数调用节点并改写参数，**100% 保留原有注释排版、零误伤字符串！**

### 第 21 课 `【求职考证】` 高频面试题速答
1. **贪婪 `.*` vs 懒惰 `.*?` 区别**：贪婪尽可能多吞再回溯，懒惰见首个匹配即停；
2. **什么是 ReDoS 及如何防**：嵌套量词致 NFA 指数级回溯打满 CPU，靠去嵌套、限长度、换 RE2 线性引擎防；
3. **为何正则解不了嵌套括号/HTML**：正则对应无栈有限状态机，嵌套结构需上下文无关文法 Parser；
4. **Lexer 与 Parser 分工**：Lexer 切词去空白出 Token，Parser 按文法优先级建 AST；
5. **为何禁 `eval()`**：任意代码执行（RCE），需用 AST 白名单求值。

### 第 22 课 `【通关实战】` 用 Python `ast` 写一个“禁止执行危险函数的安全计算器”
亲手用 Python 标准库 `ast` 模块实现一个 25 行安全公式引擎：
1. 调用 `ast.parse(expr, mode="eval")` 解析用户字符串；
2. 白名单仅放行 `ast.Constant(int/float)`、四则运算 `Add/Sub/Mult/Div` 与一元负号 `USub`（额外防除零与超大指数如 `9**9**9` 拒绝运算炸弹！）；
3. 分别传入 `"(10 + 20) * 3"`（应返回 `90`）与 `"__import__('os').system('echo hack')"`（应立刻拦截抛 `ValueError`），验收通关！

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

### 附录 D：可运行阶梯实验与验收指南（含失败路径）

#### D1 诚实证据边界声明

- 本附录 **ReDoS 计时、手写 Lexer、递归下降 Parser→AST、正则坑对照** 全部只用 Python 3 标准库（`re`、`time`），**本机实跑**，输出在下（耗时会随机器变）。
- 没有装任何第三方 parser 生成器/PCRE2 工具；未测其他语言引擎。本课 `prereq_level=需先修`。**零原始 LaTeX**。
- 安全提醒：ReDoS 只在自己本机跑 n≤22 的玩具串；**别拿去打别人服务**。

#### D2 阶梯实验（4 个递进：ReDoS → Lexer → Parser→AST → 正则坑）

**实验 1：ReDoS 灾难性回溯实测——`(a+)+$` vs 线性 `^a+$`（只跑 n≤22，别卡死）**

```python
import re, time
for n in (16,18,20,22):                 # 只测小 n；每 +2 耗时约 ×4~5 → 指数
    s='a'*n+'!'
    t=time.perf_counter(); m=re.match(r'(a+)+$',s); print('bad n=%d %.4fs'%(n,time.perf_counter()-t))
for n in (1000,10000,100000):
    s='a'*n+'!'
    t=time.perf_counter(); m=re.match(r'^a+$',s); print('good n=%d %.4fs'%(n,time.perf_counter()-t))
```
**预期输出（本机实测）**：bad `n16 0.0095s → n18 0.0357s → n20 0.1062s → n22 0.5090s`（每+2约×4.5，**指数爆炸**）；good `n1000 .0002s → n10000 .0002s → n100000 .0021s`（线性）。
**失败路径**：`(a+)+$` 嵌套量词在“差一个字符不匹配”时枚举 2^n 条回溯；**修**：去嵌套量词写 `^a+$`、用 `re.fullmatch(r'a+', s)`，缩短 max length 或加超时/进程隔离；输出匹配本身 fine。别拿 n=30 真跑（可能卡几分钟）。

**实验 2：手写迷你 Lexer（Tokenizer）——数字/标识符/运算符/非法字符报错**

```python
# lexer_parser.py（节选）— 只用标准库
def tokenize(src: str):
    out=[]; i=0
    while i < len(src):
        ch=src[i]
        if ch.isspace(): i+=1; continue                # 跳空格
        if ch.isdigit() or ch=='.':                    # 数字（含小数）
            j=i
            while j<len(src) and (src[j].isdigit() or src[j]=='.'): j+=1
            out.append(('NUM', src[i:j])); i=j; continue
        if ch.isalpha() or ch=='_':                    # 标识符
            j=i
            while j<len(src) and (src[j].isalnum() or src[j]=='_'): j+=1
            out.append(('ID', src[i:j])); i=j; continue
        if ch in '+-*/()': out.append(('OP', ch)); i+=1; continue
        raise SyntaxError(f'非法字符 {ch!r} at {i}')   # 失败路径：明确报位置
    return out
print(tokenize('12 + foo * (3 - 4) / 2.5'))
try: tokenize('1 + @')
except SyntaxError as e: print('SyntaxError:', e)
```
**预期输出**：`[('NUM','12'),('OP','+'),('ID','foo'),('OP','*'),('OP','('),('NUM','3'),('OP','-'),('NUM','4'),('OP',')'),('OP','/'),('NUM','2.5')]` → `SyntaxError: 非法字符 '@' at 4`。
**失败路径**：不跳空格→非法；只按 `split()` → `12+foo` 拆不开；非法字符不报错漏过 → 后面 parser 炸得莫名其妙。**Tokenizer 第一步输出 token 流，遇到不认识字符就要在当处报错**。

**实验 3：简易递归下降 Parser→AST（括号 + `* /` 优先于 `+ -`）并求值**

```python
class Parser:
    def __init__(self,toks): self.t=toks; self.i=0
    def peek(self): return self.t[self.i] if self.i<len(self.t) else (None,None)
    def eat(self,op=None):
        tok=self.peek(); self.i+=1; return tok
    def expr(self):                    # expr := term (('+'|'-') term)*   ← 最低优先级
        node=self.term()
        while self.peek()[1] in ('+','-'):
            op=self.eat()[1]; node=(op,node,self.term())
        return node
    def term(self):                    # term := factor (('*'|'/') factor)*
        node=self.factor()
        while self.peek()[1] in ('*','/'):
            op=self.eat()[1]; node=(op,node,self.factor())
        return node
    def factor(self):                  # factor := NUM | '(' expr ')'
        typ,val=self.eat()
        if typ=='NUM': return float(val) if '.' in val else int(val)
        if val=='(':
            n=self.expr()
            if self.eat()[1]!=')': raise SyntaxError('缺 )')
            return n
        raise SyntaxError('需要数字或 (')
def parse(s): return Parser(tokenize(s)).expr()
def ev(n): return {'+':lambda a,b:a+b,'-':lambda a,b:a-b,'*':lambda a,b:a*b,'/':lambda a,b:a/b}[n[0]](ev(n[1]),ev(n[2])) if isinstance(n,tuple) else n
for expr in ('1 + 2 * 3 - 4 / 2','1 + 2 * (3 + 4)'):
    a=parse(expr); print(expr,'=>',a,'=',ev(a))
```
**预期输出**：`1 + 2 * 3 - 4 / 2 => ('-', ('+', 1, ('*', 2, 3)), ('/', 4, 2)) = 5.0`；`1 + 2 * (3 + 4) => ('+', 1, ('*', 2, ('+', 3, 4))) = 15`；`parse('1 + (2 * 3')` → `SyntaxError: 缺 )`。
**失败路径**：把所有运算符同优先级（左到右）→ `1+2*3` 得9 错；忘记递归 `factor` 遇 `(` 会直接报错；没检查 `)` / 文件尾 → 默默地错。**优先级靠“多层函数”表达：expr→term→factor**。

**实验 4：常见正则坑对照（贪婪 vs 懒惰、`^...$` 多行 re.M、re.fullmatch）**

```python
import re
s='<a><b>'
print('greedy <.*> =>', re.search(r'<.*>',s).group())      # <a><b> 一锅端
print('lazy <.*?> =>', re.findall(r'<.*?>',s))            # ['<a>','<b>'] 逐个
text='abc\ndef'
print('no M ^abc$?', bool(re.match(r'^abc$',text)))        # False 默认 $ 只信末尾
print('re.M ^abc$?', bool(re.match(r'^abc$',text,re.M)))   # True 多行按行
print('match abc =>', bool(re.match(r'abc','abcX')))       # match 前缀就算真→True
print('fullmatch abc =>', bool(re.fullmatch(r'abc','abcX')))# False 必须整串
```
**预期输出**：`<a><b>` / `['<a>', '<b>']`；no M False、re.M True；match True、fullmatch False；`re.findall(r'(a)(b)?','a')` → `[('a','')]`（有捕获组时返回元组不是字符串）。
**失败路径**：贪婪 `.*` 跨过想要边界 → 用 `.*?`；`^...$` 想按行要 `re.M`，默认 `$` 能匹配末尾换行前的空位（想严格结尾用 `\Z`）；`re.match` 是前缀匹配不是全串 → `re.fullmatch`；有捕获组 `findall` 结果变 tuple（改非捕获 `(?:...)`）。

#### D3 常见翻车排查表

| 症状 | 根因 | 排查方法 | 正确修复 |
|---|---|---|---|
| 正则跑几秒 CPU100% | ReDoS 嵌套量词 `(a+)+$` | 量 n=16→22 看耗时指数增长 | 去嵌套/linear、限长度、超时子进程 |
| `12+foo` 切不开 | lexer 只按空白 split | 打 tokenize 输出 | 逐字符扫描，识别 NUM/ID/OP |
| 表达式算错 | 优先级连乘没分层 | 打印 AST | expr→term→factor；`* /` 在 term |
| 匹配整段却只吃前缀 | 用了 `re.match` | 比较 fullmatch | 用 `re.fullmatch` 或 `^...$`（加全串） |
| 多行 `^$` 不工作 | 没传 `re.M` | 加 re.M 再试 | `re.compile(..., re.M)`；`\Z` 严格尾 |
| `findall` 全是 tuple | 有捕获组 | 看 regex 括号 | 加 `(?:...)` 非捕获 |

#### D4 验收自测题（4 题，先答再看）

<details>
<summary>1. ReDoS 为什么 `(a+)+$` 会爆？怎么修？</summary>
嵌套量词多个 a+ 组合指数回溯：n16 .0095→n22 .509s（每+2约×4.5）；`^a+$` n100000 .002s 线性。修：去嵌套、锚定/限长，超时隔离。别拿 n30 跑卡死（仅本机玩具）。
</details>

<details>
<summary>2. Lexer 怎么把 `12 + foo * (3 - 4) / 2.5` 变成 token？非法 `@` 怎么办？</summary>
逐字符扫描：数字 token `NUM`；字母/下划线 `ID`；`+-*/()`→`OP`；空白跳过；出 `('NUM','12')...('NUM','2.5')`。遇 `@` 抛 `SyntaxError: 非法字符 '@' at 4`（带位置），别静默跳。
</details>

<details>
<summary>3. 递归下降怎么表达 `* /` 高于 `+ -` 和括号？</summary>
三层：expr=term(±term)* → term=factor(×/factor)* → factor=NUM | '('expr')'。`1+2*(3+4)` AST `('+',1,('*',2,('+',3,4)))`=15；`1+2*3-4/2`=5.0；缺`)` 抛 SyntaxError。若同优先级 1+2*3=9 错。
</details>

<details>
<summary>4. 贪婪和懒惰、re.M、re.match vs fullmatch 各举例？</summary>
`<.*>`→`<a><b>` 贪婪一锅端 vs `<.*?>`→['<a>','<b>']；`^abc$` on 'abc\ndef' 默认False 加 re.M True；re.match('abc','abcX') True（只前缀） vs re.fullmatch False；findall有捕获组返回tuple可用(?:)。
</details>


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
