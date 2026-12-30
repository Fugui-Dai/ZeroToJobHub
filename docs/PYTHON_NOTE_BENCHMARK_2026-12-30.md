# 《6 Python》有道云笔记深度拆解、纠偏与对标分析（2 目录 · 16 篇 · 75 图）

> **来源参考**：用户分享的有道云公开笔记本 `6 Python`（`https://share.note.youdao.com/s/E51ITBK3`，共 **2 个目录、16 篇笔记、75 张图示/截图、202,028 字符原文**，覆盖 Python 基础语法 → 容器/文件/异常/模块/OOP → 高阶技巧（闭包/装饰器/设计模式/多线程/Socket/正则）→ `requests` / 爬虫 / `PySpark` / `pyecharts` / `Pandas + Matplotlib` / `Selenium` / `FastAPI` 全栈脉络）  
> **制定日期**：2026-12-30  
> **配套主控总单**：[DEEPSEEK_TEXTBOOK_AUTOLOOP_MASTER_ORDER_2026-12-30.md](./DEEPSEEK_TEXTBOOK_AUTOLOOP_MASTER_ORDER_2026-12-30.md)

---

## ⚠️ 0. 隐私、版权与安全红线提醒（请作者务必先看！）

1. **个人 QQ 号 / 邮箱脱敏提醒**：`9、Python高阶技巧.note` 正则匹配示例中直接写了 **`11154067`** 与 **`11154067@qq.com`**（与本机目录特征高度重合），当前为公开分享链接，**建议将原笔记改为 `12345678` / `demo@example.com`**；站内教程中**严禁出现任何真实个人 QQ/邮箱/手机号**。
2. **严禁收录软件破解教程**：`1、Python.note` 中包含 PyCharm 商业版破解网址（`shiyrj.top`）、网盘激活包及 `PyCharm激活.vbs`（激活至 2099）步骤——站内教程**绝对禁止收录任何盗版/破解链接或脚本**！一律改为官方正版免费方案：**PyCharm Community Edition（社区免费版）/ VS Code + 官方 Python 扩展 / `uv` 现代环境管理**。
3. **生产网络与证书安全红线**：`10 、requests 网络模块.note` 中所有请求均未设 `timeout=`（线上易永久卡死），且示范了 `verify=False` 跳过 HTTPS 证书校验（易遭中间人攻击 MITM）；同时内含老教程的人人网明文账密示例——站内教程必须强制演示 **`timeout=`、环境变量加载凭证、严禁生产环境 `verify=False`**。

---

## 一、笔记本全量盘点（`2` 目录 · `16` 篇 · `75` 图）

| 序号 | 笔记标题 | 图数 | 核心覆盖 |
| :---: | :--- | :---: | :--- |
| 1 | `1、Python.note` | 10 | 历史起源（1989/1991 龟叔）、官网安装与 PATH、`python -V`、解释器执行链路、PyCharm 建项与运行、注释 |
| 2 | `2、数据类型.note` | 1 | 6 类常用值类型、`type()`/`isinstance()`、类型注解、标识符、变量/常量约定、字符串拼接/格式化/精度/比较、类型转换、`input()`、运算符、`if/elif/else`、`match...case`、`while`/`for`/`range` |
| 3 | `3、函数.note` | 0 | 函数定义与 `None`、文档字符串 `"""`、函数类型注解、局部/全局变量与 `global`、方法 vs 函数、多返回值解包、位置/关键字/缺省/`*args`/`**kwargs` 参数 |
| 4 | `4、数据容器.note` | 4 | 5 大容器（`list`/`tuple`/`str`/`set`/`dict`）且**逐个对标 Java（`ArrayList`/不可变 List/`HashSet`/`HashMap`）**、正反下标、切片、`sort(key=...)`、组包解包、通用函数、`json.dump/load` |
| 5 | `5、文件.note` | 0 | 文件分类、`open(name, mode, encoding)`、文本/二进制 6 种模式、`read`/`readlines`/`readline`/`for`、`with open`、`write` 与 `flush` 缓冲区原理 |
| 6 | `6、异常.note` | 0 | 异常概念、`try/except`（单异常/多异常/全异常）、`else`/`finally`、异常跨函数传递性 |
| 7 | `7、模块.note` | 8 | 模块导入 5 种语法、自定义模块、同名覆盖、`if __name__ == '__main__':`、`__all__` 白名单、`__init__.py` 包结构、`pip` + 清华源镜像 |
| 8 | `8、面向对象.note` | 4 | 类/对象/`self`/`__dict__`、构造方法 `__init__`、魔术方法（`__str__`/`__lt__`/`__le__`/`__eq__`）、类属性 vs 实例属性、封装（`__`）、单/多继承、复写与 `super()`、类型注解与 `Union`、多态与抽象类 |
| 9 | `9、Python高阶技巧.note` | 5 | 闭包（“记住出生时的环境”）与 `nonlocal`、装饰器与 `@` 语法糖、单例/工厂模式、进程 vs 线程与 `threading.Thread`、TCP Socket 服务端/客户端、`re` 正则（`match`/`search`/`findall`/元字符） |
| 10 | `10 、requests 网络模块.note` | 1 | HTTP 动词方法、`GET`/`POST`、`params`/`headers`/`data`/`json`、`proxies`、`cookies`/`Session`、HTTPS `verify` |
| 11 | `11、爬虫.note` | 4 | `robots.txt` 合规前置、`lxml` + XPath 语法速查表（从 1 开始）、TIOBE 榜单、CSV `DictWriter/DictReader`、TMDB Top100 分页抓取闭环 |
| 12 | `12、PySpark.note` | 9 | Spark 分布式定位、`SparkContext` + Windows Hadoop/winutils 排错、RDD 输入/计算（`map`/`flatMap`/`reduceByKey`/`filter`/`distinct`/`sortBy`）/输出（`collect`/`reduce`/`take`/`count`/`saveAsTextFile`）与分区控制 |
| 13 | `13、可视化-折现图.note` | 15 | JSON 转换、`pyecharts` 折线图/地图/动态时间线柱状图、全局配置 `set_global_opts`、主题与完整 GDP/疫情案例 |
| 14 | `14、数据分析.note` | 7 | 数据分析 4 步闭环、Jupyter Notebook 单元格优势、Pandas `DataFrame`/`Series` 读写/筛选/清洗/排序/分组、`Matplotlib` 折线/多子图/柱状/饼图与中文显示 |
| 15 | `15、Selenium 自动化测试框架.note` | 3 | ChromeDriver 配置与 Selenium 4.11+ 自动驱动管理、`detach` 选项、8 种 `By` 定位、元素交互/执行 JS/前进后退、`headless` 无头截屏 |
| 16 | `16、FastAPI.note` | 4 | FastAPI 定位与 3 种启动方式（`fastapi dev`/`uvicorn`/代码）、路由、RESTful 复数规范、`StaticFiles` + `FileResponse`、全局 `@app.exception_handler` |
| **合计** | **16 篇完整笔记** | **75** | **从零基础语法直达 Web 后端/爬虫/大数据/可视化/数据分析/浏览器自动化，实战闭环极强** |

---

## 二、值得全站借鉴的 5 大亮点

1. **跨语言类比极大降低迁移门槛**：在 `4、数据容器.note` 与 `8、面向对象.note` 中直接给出 **`list ↔ Java ArrayList`、`tuple ↔ 不可变 List`、`set ↔ HashSet`、`dict ↔ HashMap`、`__str__ ↔ toString()`** 的对照，有其他语言背景的读者秒懂。
2. **大白话一句话直击抽象概念**：如「闭包 = 一个函数记住了它出生时的环境，即使离开原来的地方，也还能继续使用当时的数据」「`__all__` 不是访问权限锁，而是 `from xxx import *` 批量导入的白名单」「Socket 好比进程间数据的搬运工」，非常适合融入全站讲义。
3. **爬虫先讲 `robots.txt` 合规意识**：先查目标站 `/robots.txt` 再分析页面结构、再拆步落盘 CSV，与本仓库合规采集红线高度契合。
4. **兼顾现代 Python 新特性**：已引入 **Python 3.10+ `match...case`**、**原生泛型类型标注 `list[str]` / `dict[str, int]`**、**Pandas 2.x `ffill()`/`bfill()`**、**FastAPI `fastapi dev` 与 `StaticFiles`**，远比老旧 Python 3.6 教材新。
5. **完整端到端小案例驱动**：从 TIOBE 榜、TMDB 榜单 CSV、动态全球 GDP 柱状图、多子图石油/人口对比到“汉字谜盒” FastAPI 静态页服务，读者能立刻看到真实产出。

---

## 三、逐篇深度纠偏与现代化清单（你在提问里说「写的不一定对」，经逐行核验共揪出 **38 处真实 Bug、概念误区、过时写法与笔误**，DeepSeek 施工时必须全部纠正！）

### 1. 基础环境与核心语法纠偏（对应第 1–3 篇）
- **拼写与概念纠偏**：`Gudio van Rossum` → **`Guido van Rossum`**；`Add Python.ext to PATH` → **`Add python.exe to PATH`**；`Python IED` → **`Python IDE`**；`bool：Treu(1)、Flase(0)` → **`True` / `False`**；`元祖` → **`元组`**；`身商` → **`身高`**；`三引号 """..."""` 严格来说是未赋值的多行字符串字面量（写在模块/类/函数首行即文档字符串 `__doc__`），Python 本身没有专用多行注释符。
- **`dict` 顺序已过时**：原笔记写 `字典：无序 Key-Value 集合` → **自 Python 3.7 起，`dict` 在语言规范层面严格保持插入顺序（有序！）**，只有 `set` 才是无序的。
- **f-string 精度控制误区**：原笔记写 `f"{占位}" 不做精度控制` → **错误！** f-string 完全支持宽度与精度控制（如 `f"{stock_price:.2f}"`、`f"{num1:5d}"`），现代 Python 全面推荐 **f-string** 替代老式 `%` 占位符（原笔记 `%` 示例还漏写了 `%d`/`%f` 且混用了中文逗号 `，`）。
- **整除 `//` 结果类型错误**：原笔记写 `90//20 输出结果 4.0` → **错误！** 两个整数做 `//` 结果仍是 `int`（`90 // 20 == 4`）；只有至少一方为 `float`（如 `90.0 // 20`）结果才是 `4.0`。
- **逻辑取反写错**：原笔记写 `not and 取反` → 应为 **`not`**！
- **⚠️ 重大作用域认知误区（`for` 循环变量）**：原笔记认为在 `for i in range(5):` 之前写 `i = 0`，循环结束后 `print(i)` 会输出 `0` → **完全错误！** Python 的 `for` 循环**没有块级作用域**，循环结束后 `i` 依然被覆盖为 **`4`**！（正确隔离方式是封装进函数或避免复用外层同名变量。）
- **方法定义缺 `self`**：`3、函数.note` 中 `class Student: def add(x, y):` 缺少缩进与首个参数 **`self`**，调用 `student.add(1, 2)` 会直接报 `TypeError`！此外 `testb()` 大小写错、无参 `say_hi()` 引用了未定义变量 `data`、`for x in name` 漏写冒号 `:`。

### 2. 数据容器、文件、异常与模块纠偏（对应第 4–7 篇）
- **多维列表下标语法错**：`my_list[1, 1]` 在原生 Python `list` 中会直接报 **`TypeError: list indices must be integers or slices, not tuple`**！原生嵌套列表必须写 **`my_list[1][1]`**（只有 NumPy 数组才支持 `[1, 1]`）。
- **⚠️ `sorted()` 重大误区（两处）**：
  1. 原笔记称“指定排序规则 `sorted()` 就无法完成了” → **完全错误！** `sorted(iterable, key=lambda x: x[1], reverse=True)` **完全支持 `key=`**，且适用任意可迭代对象并返回**新列表**；而 `list.sort()` 仅限 `list`、**原地修改**并返回 `None`！
  2. 原笔记称 `sorted(容器, reverse=True)` 的 `reverse` 默认为 `True` → **错误！** 默认值为 **`False`（升序）**！
- **字典键类型错误**：原笔记称 `key 可以是任意类型` → **错误！** `dict` 的键与 `set` 的元素都必须是**可哈希（Hashable / 不可变）类型**（`int`/`str`/`tuple` 等），用 `list`/`dict`/`set` 当 key 会立刻报 `TypeError: unhashable type`。
- **多处代码示例 Bug**：
  - `def list_for_func(){ ... }` 混入了 Java/JS 大括号 `{}`（应为 `:` + 缩进）；
  - `tuple(1, "Hello", Ture)` 报 `TypeError`（`tuple()` 只收 1 个可迭代参数）且 `True` 拼错；单元素元组不加逗号不是固定变 `str`，而是保持原值类型（如 `(1)` 是 `int`）；
  - `"dfg".index("d")` 结果是 **`0`** 而非 `1`；`my_str(index)` 误用小括号（应为 `my_str[index]`）；`set1.differnce(set2)` 拼错（应为 `difference`）；`set` 的 `while` 遍历打印的是下标 `0/1/2` 而非集合元素；
  - `name_list.index(lisi)` 缺引号且 `"下标为：" + index` 报 `TypeError`；`print(%"...")` 误把 `f"` 写成 `%"`；`stu_score.keys()` 返回 `dict_keys([...])` 视图对象；`祖包`→`组包`、`序列号`→`序列化`。
- **文件 `read(num)` 单位误区**：在文本模式（`'r'`）下，`f.read(10)` 读取的是 **10 个字符（characters）**而非 10 个字节（只有二进制模式 `'rb'` 下才按字节读）！另纠正 `print($"...")`（C# 语法 → Python `f"..."`），且 `for line in open(...)` 应改用 **`with open(...) as f:`** 防止句柄泄漏。
- **异常语法与反模式**：多处 `except` / `except Exception as e` 漏写冒号 `:`；且裸 `except:` 会连带吞掉 `Ctrl+C`（`KeyboardInterrupt`）和 `SystemExit`，工程规范要求写 **`except Exception as e:`**（优先捕获具体异常）。
- **模块与包现代补全**：自 **Python 3.3+（PEP 420）** 起，无 `__init__.py` 的目录也可作为「命名空间包（Namespace Package）」导入，但常规业务包仍推荐保留 `__init__.py`；修正 `testA()` 与 `__all__ = ['test_A']` 命名不一致、`if __name__=='__main__':` 下缺缩进。

### 3. 面向对象与高阶技巧纠偏（对应第 8–9 篇）
- **标题与拼写**：`面相对象` → **`面向对象`**；`Scoket` → **`Socket`**；`组塞` → **`阻塞`**；`共有方法` → **`公有方法`**；`__cureent_voltage` / `__kepp_single_core` 拼写错。
- **⚠️ `__lt__` / `__le__` 逻辑完全写反**：在 `__lt__(self, other)`（less than，`<`）里写了 `return self.age > other.age`，导致 `stu1 < stu2` 语义彻底倒置！正确应写 `self.age < other.age`（且可配合 `@functools.total_ordering` 自动补全全部比较方法）。
- **⚠️ 双下划线私有属性原理误解**：执行 `stu.__cureent_voltage = "哈哈哈"` 并非“无效”，而是会**动态给实例新增一个同名公有属性**（真正的类内私有属性被 Python 名称改写 Name Mangling 为 `_Student__cureent_voltage`）；且 `print(stu.__x = 1)` 报的是语法错（`print` 内不能写赋值），并非私有限制！
- **抽象类与现代类型注解**：仅写 `pass` 无法阻止外部直接实例化父类，正规抽象基类须继承 **`abc.ABC` + `@abstractmethod`**（面向接口鸭子类型可用 **`typing.Protocol`**）；Python 3.10+ 联合类型直接写 **`int | str`**，无需 `from typing import Union`；`random.randint(1, 10)` 返回类型为 **`int`** 而非 `random`；多继承方法解析顺序是 **C3 线性化 MRO**（`Cls.__mro__`）。
- **闭包与装饰器代码 Bug**：闭包 ATM 示例直接写了 `account_create(300)` 未接收返回的内部函数 `atm`（正确：`atm = account_create(0); atm(300)`）；`random.randint(1.5)` 把逗号写成了小数点且 `slee()` 漏写了 `p`；生产装饰器必须加 **`@functools.wraps(func)`** 和 `*args, **kwargs` 保留原函数元信息与参数转发。
- **⚠️ 重大并发误区（多线程“并行执行”）**：原笔记称 Python 多线程“同一时间做多件事 = 多线程并行执行” → **在 CPython 中，由于存在 GIL（全局解释器锁），同一进程内多线程在 CPU 密集计算上无法真正多核并行，属于「并发（Concurrency）」**，主要适用于 **I/O 密集型任务**（网络/磁盘/`sleep`）；真正的多核 CPU **并行（Parallelism）** 需用 **`multiprocessing` / `ProcessPoolExecutor`**（或 `asyncio` 应对高并发网络 I/O，以及关注 Python 3.13+ 实验性 Free-Threaded 无 GIL 构建）。
- **Socket 断连死循环与粘包提醒**：服务端 `while True` 中 `data = conn.recv(1024)` 必须在客户端异常断开返回空字节 `b""` 时 **`if not data: break`**，否则会陷入 100% CPU 死循环；另需说明 TCP 是字节流无消息边界（粘包/拆包需加长度前缀或分隔符）及使用 `with socket.socket() as s:`。
- **⚠️ 正则表达式 3 处致命坑**：
  1. `r'[a-zA-z]'` 是经典 ASCII 越界 Bug！大写 `Z`（90）到小写 `a`（97）之间夹着 `[ \ ] ^ _ \`` 六个符号，必须写 **`r'[a-zA-Z]'`**！
  2. `re.findall('python', s)` 返回的是 **`list[str]`**（`['python', 'python']`），不是 `<re.Match object>`；
  3. `re.match(r, s)` 返回的是 **`Match | None`** 对象，不是 `['...']` 列表。

### 4. 网络、爬虫、PySpark、可视化、数据分析、Selenium 与 FastAPI 纠偏（对应第 10–16 篇）
- **`10 、requests 网络模块.note`**：
  - 淘汰 Python 2 痕迹：`urllib2` 在 Python 3 已改为 **`urllib.request`**；`print response.text` / `print cookiejar` 缺括号在 Python 3 直接报 `SyntaxError`；
  - 拼写纠正：`Sission` / `ssion` → **`Session`**（推荐 `with requests.Session() as session:` 复用连接池）；
  - 生产护栏：每个请求**强制加 `timeout=10`** + `resp.raise_for_status()`；**严禁生产环境 `verify=False`**；补充现代异步首选 **`httpx`**。
- **`11、爬虫.note`**：
  - **合规采集优先级**：TMDB 官方提供免费结构化 REST API（`api.themoviedb.org`），应先讲「官方 API → RSS/Sitemap → 静态 HTML → 授权动态渲染」决策树；
  - **代码健壮性修复**：`TMDB_BASE_URL + movie_urls[0]` 会拼出双斜杠 `//movie/...`，应改用 **`urllib.parse.urljoin`**；补齐礼貌限速（`time.sleep`）、真实 `User-Agent`、`raise_for_status()`；Windows Excel 打开中文 CSV 提示 **`encoding="utf-8-sig"`** 防止乱码；`POST` 表单应传 `dict` 给 `data=` 而非硬拼查询串；修正 `resources/01.csv` 与 `csv_data/01.csv` 目录不一致。
- **`12、PySpark.note`（3 处必崩 Bug + 架构升级）**：
  - **⚠️ 3 处运行时必崩 Bug**：`rdd.reduce(...)`、`rdd.take(3)`、`rdd.count()` **本身就是 Action（行动算子）**，返回值已是 Python `int`/`list`，后面再调 **`.collect()` 会直接报 `AttributeError`**！
  - **参数名大小写 Bug**：`sc.parallelize(..., numslices=1)` 会报 `TypeError`，正确参数名为驼峰 **`numSlices=1`**！
  - **Windows 转义与入侵式配置**：`"D:\Python\..."` 应写 raw string **`r"D:\..."`**；避免把 `hadoop.dll` 塞进 `C:\Windows\System32`（推荐放 `%HADOOP_HOME%\bin` 或直接用 WSL2 / Docker Linux 跑 Spark）；
  - **现代 Spark 3.x/4.x 主线**：明确 RDD 是底层历史 API，生产大数据工程主力为 **`SparkSession.builder...getOrCreate()` + DataFrame / Spark SQL**（享受 Catalyst 查询优化与 Tungsten 内存引擎）；顺带纠正 `large-scala data` → `large-scale data`、`valve` → `value`、`不安分组` → `不按分组`。
- **`13、可视化-折现图.note`（JSON 语法错 + ECharts 静默失效 Bug）**：
  - 标题 `折现图` → **`折线图`**；
  - **⚠️ 3 处 JSON 错误**：`["name":"admin","age":18]` 非法（对象必须用 **`{}`**）；对已是字符串的 `data = '[...]'` 再调 `json.dumps()` 会双重转义；`'{"a":1},{"b":2}'` 无外层 `[]` 调 `json.loads()` 直接报 `JSONDecodeError`！
  - **⚠️ Pyecharts 静默失效 Bug**：全部 3 段地图代码中 `pieces` 的 `"lable"` 全部拼错了！正确键名是 **`"label"`**（写 `"lable"` 会被 ECharts 静默忽略！）；同时禁止用 `map = Map()` 覆盖 Python 内置 `map()` 函数；用 `collections.defaultdict(list)` 替代 `try/except KeyError`；用 `with open(..., encoding="utf-8")` 替代硬编码网盘路径；注明 pyecharts 默认加载远程 CDN JS，离线部署需切本地资源；纠正 `x铀`/`y铀`/`杜状图`/`单位老秒`/`确证人数`。
- **`14、数据分析.note`（方法拼错 + 图表名不符）**：
  - **`df.drop_duplicated(...)` 拼错必崩** → 正确方法是 **`df.drop_duplicates(subset=['订单号'])`**！
  - **`df['订单日期'].str.replace()` 缺必填参数**，日期标准化应首选 **`pd.to_datetime(df['订单日期'], errors='coerce')`**；
  - **图表类型名不副实**：小节标题叫 `直方图`，代码却是 `plt.plot(x, y)`（**折线图**！直方图应是 **`plt.hist()`**）；
  - **中文负号乱码必配**：设置 `plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'PingFang SC', 'Noto Sans CJK SC']` 时必须配对加 **`plt.rcParams['axes.unicode_minus'] = False`**；饼图去掉无意义的 `set_xlabel`/`set_ylabel`；纠正 `Jupyter Netobook`、`读取cvs`。
- **`15、Selenium 自动化测试框架.note`（版本误区 + Unicode 假连字符暗坑）**：
  - **⚠️ 别再教人降级 Selenium 3.3.0！**：脚本结束 Chrome 自动关闭**不是闪退 Bug**，而是正常生命周期退出；Selenium 4.6+ 内置 **Selenium Manager** 自动管理浏览器驱动，直接 `webdriver.Chrome()` 即可（旧式 `webdriver.Chrome(path)` 传字符串路径已在 Selenium 4 移除，须改用 `Service(executable_path=...)`）；
  - **⚠️ 隐蔽 Unicode 假连字符 Bug**：`chrome_options.add_argument('‐‐headless')` 中的 `‐‐` 是 Unicode `U+2010` 而非 ASCII `--`，复制运行静默失效！现代写法应为 **`options.add_argument("--headless=new")`**；
  - **资源泄漏与等待反模式**：结束用 **`driver.quit()`**（关闭进程防僵尸）而非仅关标签页的 `driver.close()`；用 **`WebDriverWait` + `EC`** 显式等待替代满屏 `time.sleep(2)`；方法名是 **`get_attribute('class')`** 非 `get(attribute)`；勿用 `input` / `next` 覆盖 Python 内置函数；`By.CSS_SELECTOR` 叫 CSS 选择器而非 bs4 语法；
  - **现代选型对照**：明确对比 **Selenium（传统生态广）vs Playwright（现代 Python 自动化/E2E 首选：自带自动等待、网络拦截、零驱动版本错配）**。
- **`16、FastAPI.note`（官网/安装/状态码 3 处关键纠偏）**：
  - **官方网址**：首选 **`https://fastapi.tiangolo.com`**（注明 `fastapi.org.cn` 为第三方中文镜像）；
  - **安装命令必补依赖**：仅 `pip install fastapi` 不含 `uvicorn` 与 `fastapi` CLI，运行 `fastapi dev` 会直接报错！正确安装命令为 **`pip install "fastapi[standard]"`**（或 `pip install fastapi uvicorn`）；
  - **⚠️ 全局异常处理状态码 Bug**：`return JSONResponse(content={"code": 500, ...})` 漏写了 **`status_code=500`**，导致服务崩溃却对外返回 **HTTP 200 OK**！必须写 `JSONResponse(status_code=500, content=...)`；
  - **补齐 FastAPI 真正杀手锏**：`Pydantic BaseModel` 请求/响应校验、`Depends()` 依赖注入、`APIRouter` 分模块、`async def` 内禁写阻塞式 `requests`/`time.sleep`、以及自动生成的 `/docs` Swagger UI。

---

## 四、仓库关联课程映射（全为原生可施工课，`0` 门镜像冲突！）

经核验 `data/courses.manifest.json`，站内 Python 生态全部为**原生 `hobby_book_builder.py` 课程**（无任何 `scratch` 只读镜像冲突），提级 **4 门核心主干为 `Batch 0F` 专项标杆**，其余 Python 延伸课在对应批次同步对标：

| 课程 slug | 现课数 | 归属组 / 批次 | 专项施工重点（必须彻底清除旧模板灌水块，全部真实重写！） |
| :--- | :---: | :---: | :--- |
| **`python-zero-to-job`** | 26（建议扩至 **30–32 课**） | `dev` / **提级 `Batch 0F` 标杆** | 保留 3 张 WebP 图解与 `py_env_gen.html`！全面对标第 1–10 篇：Python 历史与解释器执行链框图、三端正版环境（PyCharm Community / VS Code / `uv`，**禁破解**）、基础类型/精度/运算符/`match...case`/`for` 作用域真相、5 大容器（附 Java 对照表 + `dict` 3.7+ 有序 + `sorted` vs `.sort` + 可哈希键）、`with open`（字符 vs 字节）、异常传递、模块/`__all__`/命名空间包、OOP 魔术方法（修正 `__lt__`、`abc.ABC`、`Protocol`、名称改写、MRO）、闭包与 `@functools.wraps` 装饰器、GIL 下并发 vs 并行框图、TCP Socket（防空字节死循环）、正则（修正 `[a-zA-Z]`）、`httpx`/`requests`（`timeout` + TLS 安全）。配 **≥ 10 张专属业务框图**！ |
| **`web-scraping-compliance-course`** | 26 | `dev` / **提级 `Batch 0F` 标杆** | 对标第 10、11、15 篇：强化 `robots.txt` + 官方 API 优先决策树框图（如 TMDB 官方 API）、`lxml`/XPath 1-based 速查表、`urljoin` + 礼貌限速 + `utf-8-sig` CSV、`Session` 与 `timeout`/TLS 红线、**Playwright vs Selenium 4（Selenium Manager / `--headless=new` / `WebDriverWait` / `driver.quit()` / 勿降级 3.3.0）**对比。 |
| **`python-fastapi-django-prod`** | 32 | `dev` / **提级 `Batch 0F` 标杆** | 保留 `fastapi_schema_lab.html`！对标第 16 篇：明确官网 `fastapi.tiangolo.com` 与 `pip install "fastapi[standard]"`、补齐 3 种启动模式、RESTful 规范、`Pydantic v2`、`Depends()`、`StaticFiles`、**全局异常必须显式返回 `status_code=500`**、`async def` vs `def` 事件循环防阻塞框图。 |
| **`python-pandas-polars-duckdb-analytics-course`** | 32 | `ai` / **提级 `Batch 0F` 标杆** | 保留 `py_analytics_lab.html`！对标第 12、13、14 篇：补齐 Jupyter Notebook 单元流、Pandas 2.x 清洗（纠偏 `drop_duplicates` / `pd.to_datetime`）、Matplotlib（纠偏 `hist` vs `plot`、`axes.unicode_minus=False` 与多子图 `fig, axes`）、`pyecharts`（纠偏 JSON 与 `"label"` 键名、离线资源提示）以及 **PySpark 3.x/4.x `SparkSession` + DataFrame 对比 RDD（纠偏 Action 后勿 `.collect()` 与 `numSlices`）**衔接。 |
| `office-python-excel-auto-course`（28）、`data-analysis-excel-bi`（22）、`pytorch-ai-engineering-course`（24）、`software-testing-automation-course`（32）、`api-load-testing-k6-jmeter-pytest`（28）、`python-sec-automation-course`（30）、`esp32-arduino-micropython-zero-to-master-course`（32） | — | `Batch 2 / 3 / 4 / 5` | 同步执行本纠偏清单（如测试课补 Selenium 4 vs Playwright 避坑、办公课补 `utf-8-sig` CSV 与 `with open` 规范、AI 课强化 `uv`/类型标注与 `timeout` 安全）。 |
