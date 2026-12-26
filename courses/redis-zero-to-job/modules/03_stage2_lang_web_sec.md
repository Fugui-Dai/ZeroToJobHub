## 阶段 2：主语言、核心内功、Web 开发与安全（第 17～25 课）

> **阶段导读**：从这一阶段开始，请**只选 1 门主语言**（**Java / Go / Python**）敲练习，另外两门扫一眼对比即可。学完第 25 课，你已经能亲手写出一个**连着 MySQL、带登录加密和权限控制、规范可调试的真实后端接口**！

---

### 第 17 课：编程基础三件套（变量、条件判断、循环）

> **🎯 本课目标**：哪怕从未写过一行代码，15 分钟看懂所有编程语言共同的三大积木——变量、判断、循环。
> **⏱ 预计耗时**：30 分钟 ｜ **📍 阶段**：阶段 2 ｜ **🔑 核心词**：变量、数据类型、if/else、for/while 循环

#### 1. 大白话引入

写代码其实就像**给一个超级听话但死板的机器人写菜谱**：
- **变量** = **贴了标签的收纳盒**（比如贴着 `balance` 的盒子里装着 `100`）；
- **条件判断（`if / else`）** = “**如果**余额够 30 元，就扣款出餐；**否则**提示余额不足”；
- **循环（`for / while`）** = “把购物车里 10 件商品**一件件**算一遍价格”。

#### 2. 核心知识拆解 + 动手敲一敲（三语言对照，挑你的那一门练！）

```java
// 【Java 版】简单订单折扣计算
public class Main {
    public static void main(String[] args) {
        int[] prices = {30, 50, 120};   // 数组：装3个商品价格
        int total = 0;

        for (int p : prices) {          // 循环遍历每件商品
            total += p;
        }
        if (total >= 100) {             // 条件判断：满100减20
            total -= 20;
        }
        System.out.println("应付金额：" + total); // 输出：180
    }
}
```

```go
// 【Go 版】简单订单折扣计算
package main

import "fmt"

func main() {
    prices := []int{30, 50, 120}
    total := 0

    for _, p := range prices {
        total += p
    }
    if total >= 100 {
        total -= 20
    }
    fmt.Println("应付金额：", total) // 输出：180
}
```

```python
# 【Python 版】简单订单折扣计算
prices = [30, 50, 120]
total = 0

for p in prices:
    total += p

if total >= 100:
    total -= 20

print("应付金额：", total)  # 输出：180
```

#### 3. 新手最常踩的坑（⚠️ 红线提醒）

> **⚠️ 两个经典低级 Bug**：① `=` 是**赋值**（把右边放进左边的盒子里），`==` 才是**判断相等**；② **浮点数算钱坑**（`0.1 + 0.2 != 0.3`），所有语言里算金额都要用整数（按“分”）或高精度小数（如 Java 的 `BigDecimal`、Python 的 `Decimal`）。

#### 4. 验收练习与自测题

- **🧪 动手任务**：修改上面的代码，增加一条规则：“如果 `total >= 200`，改为减 50”。
- **🎯 验收标准**：用自己的话解释“变量”和“循环”的作用。

<details>
<summary>点击查看自测题答案与解析</summary>

- 在 `if (total >= 100)` **之前**先判断 `if (total >= 200) { total -= 50; } else if (total >= 100) { total -= 20; }`！*(顺序很重要：先写大条件，否则 200 会被 100 提前截走！)*

</details>

---

### 第 18 课：整理代码的工具（函数、数组、哈希表、类与结构体）

> **🎯 本课目标**：学会把散乱代码打包成函数与对象，并第一次亲密接触 **哈希表（Map/Dict）**——它就是 **Redis 的灵魂原型**！
> **⏱ 预计耗时**：35 分钟 ｜ **📍 阶段**：阶段 2 ｜ **🔑 核心词**：函数 Function、数组/切片、哈希表 Map/Dict、类 Class / 结构体 Struct

#### 1. 大白话引入

- **函数（方法）**：把“算运费”这 10 行步骤打包成一个按钮，起名叫 `calcFee(weight)`，以后到处按一下就行，不用复制粘贴 100 遍。
- **数组 / 列表**：按 `0, 1, 2...` 编号排成一队（⚠️ **程序员永远从 `0` 开始数！**）。
- **哈希表（`HashMap` / `map` / `dict`）**：**按名字秒找东西的储物柜**！存进去 `{"user:1001": "张三"}`，以后直接喊 `"user:1001"` **1 步秒拿到 `"张三"`**（时间复杂度 `O(1)`）——等学 Redis 时你会惊呼：**Redis 整个数据库本质上就是一个运行在内存里、超级加强版的哈希表！**
- **类 / 结构体（Object / Struct）**：自定义一种“复合表格”，把一个用户的 `id`、`name`、`phone` 打包成一个整体传参。

#### 2. 动手敲一敲（三语言演示“哈希表 + 函数”）

```java
// 【Java 版】
import java.util.HashMap;
import java.util.Map;

public class Main {
    static String findUser(Map<String, String> cache, String key) {
        return cache.getOrDefault(key, "查无此人");
    }
    public static void main(String[] args) {
        Map<String, String> cache = new HashMap<>();
        cache.put("user:1001", "张三");
        cache.put("user:1002", "李四");
        System.out.println(findUser(cache, "user:1001")); // 张三
    }
}
```

```go
// 【Go 版】
package main

import "fmt"

func findUser(cache map[string]string, key string) string {
    if name, ok := cache[key]; ok {
        return name
    }
    return "查无此人"
}

func main() {
    cache := map[string]string{
        "user:1001": "张三",
        "user:1002": "李四",
    }
    fmt.Println(findUser(cache, "user:1001")) // 张三
}
```

```python
# 【Python 版】
def find_user(cache: dict, key: str) -> str:
    return cache.get(key, "查无此人")

cache = {"user:1001": "张三", "user:1002": "李四"}
print(find_user(cache, "user:1001"))  # 张三
```

#### 3. 验收练习与自测题

- **🎯 验收标准**：说明为什么用“字典/哈希表”按用户 ID 找人，比把 100 万个人放进“数组”里一个个遍历快得多。

<details>
<summary>点击查看自测题答案与解析</summary>

- **答**：数组按名字找人得从头扫到尾（最坏扫 100 万次，`O(n)`）；哈希表通过**哈希函数**把名字直接算成格子下标，一步跳过去拿（`O(1)`）！

</details>

---

### 第 19 课：出错处理、文件读写与并发直觉

> **🎯 本课目标**：学会优雅接住报错不让程序直接崩溃，建立“并发修改共享变量会算错账”的直觉（后面学 **Redis 分布式锁** 的直接铺垫！）。
> **⏱ 预计耗时**：35 分钟 ｜ **📍 阶段**：阶段 2 ｜ **🔑 核心词**：异常 Exception/Error、资源关闭、并发、竞态条件、锁 Mutex

#### 1. 大白话引入：为什么两个人同时扣款会算错？

假设账户余额 `balance = 100`，线程 A 和线程 B **同时**来各扣 10 块钱：
1. 线程 A 读余额 → 读到 `100`；
2. 线程 B 也读余额 → **也读到 `100`！**（A 还没来得及写回！）
3. 线程 A 算出 `100 - 10 = 90` 并写入；
4. 线程 B 也算出 `100 - 10 = 90` 并写入！

结果：**扣了两次款，余额却只少了 10 块（多赚了 10 块）！** 这就叫 **竞态条件（Race Condition / 线程不安全）**，是高并发秒杀**超卖**的罪魁祸首！
**最朴素的解法**：给修改那段代码加一把 **锁（Mutex / synchronized）**，同一时间只准 1 个人进去改完出来。

#### 2. 动手敲一敲（体验异常捕获与加锁保护）

```java
// 【Java 版】异常处理 + 锁保护
import java.util.concurrent.locks.ReentrantLock;

public class SafeCounter {
    private int stock = 100;
    private final ReentrantLock lock = new ReentrantLock();

    public void deduct(int n) {
        lock.lock();
        try {
            if (stock < n) throw new IllegalStateException("库存不足");
            stock -= n;
        } finally {
            lock.unlock(); // 务必放 finally，否则报错就死锁了！
        }
    }
}
```

```go
// 【Go 版】Go 显式返回 error + defer 自动解锁（极清爽！）
package main

import (
    "errors"
    "sync"
)

type SafeCounter struct {
    mu    sync.Mutex
    stock int
}

func (c *SafeCounter) Deduct(n int) error {
    c.mu.Lock()
    defer c.mu.Unlock() // 函数退出时一定执行解锁
    if c.stock < n {
        return errors.New("库存不足")
    }
    c.stock -= n
    return nil
}
```

```python
# 【Python 版】try/except + with 自动加锁解锁
import threading

class SafeCounter:
    def __init__(self, stock: int):
        self.stock = stock
        self._lock = threading.Lock()

    def deduct(self, n: int):
        with self._lock:  # 退出 with 块自动释放锁，不怕异常
            if self.stock < n:
                raise ValueError("库存不足")
            self.stock -= n
```

#### 3. 新手最常踩的坑（⚠️ 红线提醒）

> **⚠️ 单机锁挡不住多台服务器！** 上面的 `synchronized / Mutex / Lock` 只在**同一台机器的同一个进程里**管用。等你以后部署了 3 台后端服务器抢最后 1 张票，就必须请出 **Redis 分布式锁（第 38 课）**！另外：**绝对别写空的 `catch {}` 把报错吞掉不打日志**，出了 Bug 你查到天亮都不知道哪炸了。

#### 4. 验收练习与自测题

- **🎯 验收标准**：说明为什么释放锁必须放进 `finally` / `defer` / `with` 里。

<details>
<summary>点击查看自测题答案与解析</summary>

- **答**：如果业务代码中间报错抛异常，没有 `finally/defer/with` 就会跳过解锁语句，导致这把锁**永远不释放**，后面的所有请求全部卡死！

</details>

---

### 第 20 课：主语言面试核心内功（Java / Go / Python 三选一）

> **🎯 本课目标**：补齐原基础语法课和真实面试题之间的鸿沟！**只需精读你所选的那 1 门语言模块**，先建立全局骨架，面经追问时心里有底。
> **⏱ 预计耗时**：60 分钟 ｜ **📍 阶段**：阶段 2 ｜ **🔑 核心词**：Java(HashMap/线程池/JVM/Spring) ｜ Go(Goroutine/Channel/Context) ｜ Python(async/GIL)

#### 1. 如果你选 **Java**（后端岗位最大，必背 4 大块）

1. **`HashMap` 底层原理**：
   - JDK 8 结构 = **数组 + 链表 + 红黑树**（当链表长度 ≥ 8 **且** 数组长度 ≥ 64 时转红黑树，退回阈值 6）；默认容量 `16`，负载因子 `0.75`（超过 `16×0.75=12` 时扩容为 **2 倍**）。
   - **线程不安全**！多线程请用 **`ConcurrentHashMap`**（JDK 8 用 `CAS + synchronized` 锁单个桶头节点，并发极高）。
2. **并发编程：线程池 7 大参数 + CAS**：
   - 核心参数：`corePoolSize`（常驻员工）、`maximumPoolSize`（最多临时招到多少人）、`keepAliveTime`（临时工闲多久辞退）、`unit`、`workQueue`（等待队列）、`threadFactory`、`handler`（拒绝策略）。
   - **执行顺序口诀**：先找常驻 → 满了排队 → 队也满了招临时工 → 全满执行拒绝策略！
   - **⚠️ 红线**：生产**禁止用 `Executors.newFixedThreadPool`**（默认无界队列会 OOM 爆内存），要手动 `new ThreadPoolExecutor(...)` 指定有界队列！
   - **CAS（比较并交换）**：一种乐观无锁原子指令（“我看内存值是不是 10，是的话才改成 11”），注意 ABA 问题（加版本号解决）。
3. **JVM 内存分区 & 垃圾回收（GC）**：
   - 运行时主要区：**堆**（存放几乎所有对象，GC 主战场）、**虚拟机栈**（存局部变量和方法调用）、**元空间**（存类信息）。
   - 对象怎么判断是垃圾：**可达性分析**（从 GC Roots 出发连不到的就是垃圾，不是引用计数！）。
   - 常用收集器：老项目 JDK 8 常见 Parallel/CMS，JDK 17/21/25 LTS 主流 **`G1`**（把堆分成很多小 Region，可控停顿时间）和超低延迟 **`ZGC`**。
4. **Spring 原理 & 事务 `@Transactional` 失效 5 大坑（超高频！）**：
   - **IoC（控制反转）**：以前自己 `new` 对象，现在交给 Spring 容器统一造好塞给你（依赖注入 DI）；
   - **AOP（面向切面）**：用**动态代理**把日志、权限、事务悄悄包在方法外面。
   - **事务常见失效场景**：① 同一个类内部方法互相调用（`this.b()` 没走代理！）；② 方法不是 `public`；③ 异常被 `try-catch` 吞掉没抛出去；④ 抛了受检异常却没写 `rollbackFor = Exception.class`；⑤ 数据库引擎用了不支持事务的 MyISAM。

#### 2. 如果你选 **Go**（云原生/高并发必背 3 大块）

1. **Goroutine 与 GMP 调度模型**：
   - **Goroutine（协程）**极轻（初始栈仅 **2KB**，可轻松开几十万个！相比线程动辄 1MB）；
   - **GMP**：`G`（协程任务）、`M`（操作系统真线程）、`P`（逻辑处理器队列，默认等于 CPU 核数）。P 把 G 分发给 M 跑，遇到阻塞自动把队列偷给别的 P（**工作窃取**），效率极高。
2. **Channel 与 Context**：
   - 口诀：“**不要通过共享内存来通信，而要通过通信来共享内存**”。无缓冲 Channel 会同步阻塞收发，有缓冲则像小队列；往已关闭 Channel 发数据会 `panic`！
   - **`context.Context`**：每个 HTTP/RPC/Redis 请求的第一参数！用来**传递超时取消信号、截止时间和 `TraceId`**，防止下游卡死导致协程泄漏！
3. **内存逃逸、切片陷阱与 GC**：
   - `slice`（切片）底层是“指针 + 长度 + 容量”，扩容时会先翻倍（小切片），再按平滑公式增长，传参或截取子切片时警惕共享底层数组导致意外修改！
   - **三色标记 + 混合写屏障 GC**：停顿极短（STW 通常在亚毫秒级）；注意 `map` **不是并发安全的**，并发写会直接崩溃（需加 `sync.RWMutex` 或用 `sync.Map`）。

#### 3. 如果你选 **Python**（FastAPI / AI 后端必背 3 大块）

1. **GIL（全局解释器锁）真相**：
   - CPython 默认同一时刻只有 **1 个线程**能执行 Python 字节码。所以：
     - **CPU 密集型**（算图、加密）：用**多进程 `multiprocessing`**（绕开 GIL）；
     - **IO 密集型**（查 Redis/MySQL/调接口）：多线程和 **`async/await` 异步协程**都非常快（等待网络 IO 时会自动释放 GIL！）。
2. **`async / await` 异步编程**：
   - FastAPI 的灵魂！**⚠️ 致命大坑**：在 `async def` 接口里**千万别调用同步阻塞库**（如 `time.sleep(5)` 或同步版 `requests.get`），否则整个事件循环被你一人卡死！要用 `await asyncio.sleep(5)`、`httpx.AsyncClient`、`redis.asyncio`。
3. **内存与 ORM 优化**：
   - 警惕可变默认参数坑（别写 `def f(x=[]):`，要用 `None`）；
   - SQLAlchemy 里防 **N+1 查询**（查列表时用 `selectinload / joinedload` 一次预加载，别在循环里一条条查数据库）。

#### 4. 验收练习与自测题

- **🎯 验收标准**：按你选的那一门语言，合上笔记复述出上面 3～4 个核心点里的至少 2 个（比如 Java 的 `@Transactional` 失效、Go 的 GMP 或 `context`、Python 的 GIL）。

<details>
<summary>点击查看自测题答案与解析</summary>

- **Java**：为什么类内部 `this.methodB()` 会让 `@Transactional` 失效？因为 Spring 事务靠**代理对象**织入，`this` 指向的是原始目标对象，直接绕过了代理！
- **Go**：为什么并发写普通 `map` 会直接挂掉？为了避免无察觉的数据竞争，Go 运行时检测到并发写会直接触发 `fatal error: concurrent map writes`（`recover` 都接不住！）。
- **Python**：为什么在 `async def` 里调 `time.sleep(10)` 会让所有其他用户跟着卡 10 秒？因为单线程事件循环被同步睡眠霸占，没法切换去服务其他协程！

</details>

---

### 第 21 课：写出第一个 Web 接口（JSON + 接口调试）

> **🎯 本课目标**：真正启动你的第一个后端服务！打开浏览器就能访问，并用 **JSON** 格式返回数据，学会用 Apifox / Postman / curl 调试。
> **⏱ 预计耗时**：40 分钟 ｜ **📍 阶段**：阶段 2 ｜ **🔑 核心词**：Web 框架、路由 Route、JSON、RESTful、Apifox/Postman

#### 1. 大白话引入

**JSON** 是如今互联网前后端沟通的“世界语”——长得像字典：
```json
{
  "code": 200,
  "message": "ok",
  "data": { "id": 1001, "name": "张三" }
}
```
**Web 框架**帮你把监听端口、解析 HTTP、把对象转 JSON 的脏活累活全包了，你只要写：“当有人访问 `GET /api/hello`，就回他一句 JSON！”

#### 2. 动手敲一敲（三语言各 10 行跑起来！）

```java
// 【Java - Spring Boot 4（兼容 3.x 注解写法）】先在 start.spring.io 生成项目并勾选 Spring Web
import org.springframework.web.bind.annotation.*;
import java.util.Map;

@RestController
@RequestMapping("/api")
public class HelloController {
    @GetMapping("/hello")
    public Map<String, Object> hello(@RequestParam(defaultValue = "world") String name) {
        return Map.of("code", 200, "msg", "你好, " + name);
    }
}
// 启动后访问：http://localhost:8080/api/hello?name=Redis
```

```go
// 【Go - Gin】go mod init demo && go get github.com/gin-gonic/gin
package main

import (
    "net/http"
    "github.com/gin-gonic/gin"
)

func main() {
    r := gin.Default()
    r.GET("/api/hello", func(c *gin.Context) {
        name := c.DefaultQuery("name", "world")
        c.JSON(http.StatusOK, gin.H{"code": 200, "msg": "你好, " + name})
    })
    r.Run(":8080")
}
```

```python
# 【Python - FastAPI】pip install "fastapi[standard]"
from fastapi import FastAPI

app = FastAPI()

@app.get("/api/hello")
def hello(name: str = "world"):
    return {"code": 200, "msg": f"你好, {name}"}
# 启动命令：fastapi dev main.py（访问 /docs 还自带超美交互文档！）
```

#### 3. 验收测试（用 curl 或 Apifox）

```bash
curl "http://localhost:8080/api/hello?name=ZeroToJob"
# 预期返回：{"code":200,"msg":"你好, ZeroToJob"}
```

#### 4. 新手最常踩的坑（⚠️ 红线提醒）

> **⚠️ 常见报错**：**跨域 CORS**（浏览器网页从 `localhost:5173` 调后端 `localhost:8080` 被浏览器拦住）——这不是接口坏了，需要在后端允许指定前端域名跨域；另外：**RESTful 接口命名习惯用名词复数**（如 `GET /api/users/1`、`POST /api/orders`），别写 `/getUserById`。

#### 5. 验收练习与自测题

- **🧪 动手任务**：再加一个 `POST /api/echo` 接口，接收 JSON `{"text": "hi"}` 并原样返回。
- **🎯 验收标准**：用 Apifox / Postman 或 `curl -X POST` 成功调通。

<details>
<summary>点击查看自测题答案与解析</summary>

- `curl` 测 POST 示例：`curl -X POST http://localhost:8080/api/echo -H "Content-Type: application/json" -d '{"text":"hi"}'`（记得带上 **`Content-Type: application/json`** 请求头！）。

</details>

---

### 第 22 课：用代码连接 MySQL（完整 CRUD 接口实战）

> **🎯 本课目标**：把阶段 1 的 MySQL 和阶段 2 的 Web 接口正式打通，完成一套能真正保存数据的“店铺查询 / 待办清单”接口！
> **⏱ 预计耗时**：50 分钟 ｜ **📍 阶段**：阶段 2 ｜ **🔑 核心词**：ORM、JDBC/MyBatis、GORM、SQLAlchemy、数据库连接池、参数化查询

#### 1. 大白话引入

代码不能直接“看”MySQL 文件，而是通过**数据库驱动 + 连接池**发 TCP 请求给 `3306` 端口。
- **ORM（对象关系映射）**（如 MyBatis-Plus / GORM / SQLAlchemy）：帮你把数据库里的每一行自动翻译成代码里的对象，少写大量机械代码。
- **⚠️ 铁律：永远用参数化占位符（`?` / `#{}`），绝不用字符串拼接拼 SQL！** 否则黑客传一句 `' OR '1'='1` 就能黑进你的库（第 25 课详讲 SQL 注入）。

#### 2. 动手敲一敲（极简安全的“按 ID 查商品”数据访问示例）

```java
// 【Java - MyBatis 思路】#{id} 会自动生成预编译占位符 ?，防 SQL 注入！
// Mapper 接口：
// @Select("SELECT id, name, price FROM products WHERE id = #{id}")
// Product findById(@Param("id") Long id);
// ⚠️ 千万别写 ${id}！${} 是纯字符串拼接，有严重 SQL 注入漏洞！
```

```go
// 【Go - GORM 示例】
type Product struct {
    ID    uint64 `gorm:"primaryKey" json:"id"`
    Name  string `json:"name"`
    Price int64  `json:"price"` // 单位：分
}

// 查询（GORM 自动参数化，安全！）
var p Product
err := db.WithContext(c.Request.Context()).First(&p, id).Error
if errors.Is(err, gorm.ErrRecordNotFound) {
    c.JSON(404, gin.H{"code": 404, "msg": "商品不存在"})
    return
}
```

```python
# 【Python - SQLAlchemy 参数化查询示例】
from sqlalchemy import text

def get_product(db, product_id: int):
    row = db.execute(
        text("SELECT id, name, price FROM products WHERE id = :id"),
        {"id": product_id},
    ).mappings().first()
    return dict(row) if row else None
```

#### 3. 验收练习与自测题

- **🧪 动手任务**：配合第 16 课 Docker 启动的 MySQL，跑通一个完整的 `POST /api/todos`（新增待办）、`GET /api/todos`（查询列表）、`DELETE /api/todos/{id}`（删除待办），重启后端服务后确认数据**依然存在**！
- **🎯 验收标准**：说得出 MyBatis 中 `#{}` 和 `${}` 的致命区别。

<details>
<summary>点击查看自测题答案与解析</summary>

- **答**：`#{}` 走 **PreparedStatement 预编译参数占位符（`?`）**，能彻底防御 SQL 注入；`${}` 是纯文本替换拼接，用户恶意输入直接变成 SQL 指令！

</details>

---

### 第 23 课：工程规范与调试内功（告别“土味代码”）

> **🎯 本课目标**：掌握区分“学生玩具”和“企业员工”的 4 个基本功：**断点 Debug、统一返回值 + 全局异常处理、参数校验、Swagger/OpenAPI 接口文档**。
> **⏱ 预计耗时**：40 分钟 ｜ **📍 阶段**：阶段 2 ｜ **🔑 核心词**：断点 Debug、全局异常处理、参数校验、Swagger/OpenAPI

#### 1. 大白话引入

新手写代码出错了，只会满屏写 `print("到这了1") / print("到这了2")`，改完忘删还带上线。
职业工程师用这 4 招：
1. **断点调试（Breakpoint Debug）**：在编辑器行号左侧点一下出现**红点** → 点 Debug 启动 → 请求走到这行会自动**时间静止**！你能一眼看清每个变量现在的值、逐行步进（`Step Over / Step Into`）、看调用栈！
2. **统一响应结构 + 全局异常处理**：无论哪里炸了，兜底拦截器优雅返回 `{ "code": 500, "msg": "服务开小差了，请稍后再试" }`，同时把真实报错堆栈写进后台日志——**绝不把一坨带数据库表名/密码的报错直接甩给用户看！**
3. **参数校验**：**永远不要相信前端传来的数据！**（黑客可以直接用 `curl` 绕过网页输入框。）后端必须校验：手机号格式对不对？购买数量是不是负数？价格能不能为空？
4. **接口文档（Swagger / OpenAPI）**：让代码自动生成一份网页版接口说明书，前端同事直接对着联调，不用天天微信问你“这个字段叫 `userId` 还是 `uid`？”。

#### 2. 动手敲一敲（统一参数校验思想示例）

```python
# 【Python - FastAPI + Pydantic 自动校验 & 自动生成 /docs 文档！】
from pydantic import BaseModel, Field

class CreateOrderReq(BaseModel):
    product_id: int = Field(gt=0, description="商品ID必须大于0")
    quantity: int = Field(ge=1, le=99, description="单次购买1~99件")
# 如果有人故意传 {"product_id": -1, "quantity": 0}，FastAPI 自动拦下返回 422！
```
*(Java 对应：`@Valid` + `@NotNull / @Min(1) / @Max(99)` + `@RestControllerAdvice`；Go 对应：Gin 的 `binding:"required,gt=0,lte=99"` + 全局 Recovery 中间件。)*

#### 3. 验收练习与自测题

- **🧪 动手任务**：在你的编辑器（IDEA / VS Code / GoLand / PyCharm）里打一个断点，用 `curl` 发一次请求触发它，观察变量值并单步往下走两行。
- **🎯 验收标准**：说出为什么前端已经检查了“购买数量不能为负数”，后端还是必须再检查一次。

<details>
<summary>点击查看自测题答案与解析</summary>

- **答**：前端校验只是**用户体验**，攻击者可以用 `curl` / 脚本 / 抓包工具轻松绕过前端直接调后端接口。**数据安全和业务合法性的最后防线永远在后端！**

</details>

---

### 第 24 课：日志规范、链路追踪（TraceId）与单元测试

> **🎯 本课目标**：学会像老司机一样打“出事能秒查”的日志，理解 `TraceId` 怎么把一条请求的所有动作串成一根线，并写出你的第一个自动化单元测试。
> **⏱ 预计耗时**：35 分钟 ｜ **📍 阶段**：阶段 2 ｜ **🔑 核心词**：日志级别(DEBUG/INFO/WARN/ERROR)、结构化日志、TraceId、单元测试 Unit Test

#### 1. 大白话引入

线上同时有 1000 个用户在下单，突然张三大喊“我付款报错了！”，你打开服务器日志，里面一秒钟滚过 5000 行文字——**哪一行是张三的？**

解决办法：**链路追踪 `TraceId`（挂号单号）**！
每个请求一进门，中间件就给它发一个全网唯一的随机编号（如 `traceId=9f3a8c...`），塞进这一趟所有的日志（以及传给下游服务和返回头 `X-Trace-Id`）里。以后查问题只需一句：
```bash
grep "9f3a8c" app.log
```
张三这 1 秒钟干的所有事（查缓存 → 扣库存 → 报错位置）**整整齐齐全部浮现！**

#### 2. 日志 4 个级别（别全用 ERROR 狼来了！）

| 级别 | 什么时候打 | 示例 |
| :--- | :--- | :--- |
| `DEBUG` | 本地开发排错（线上默认关闭，否则磁盘秒满） | SQL 参数、变量快照 |
| `INFO` | 关键正常业务节点 | 服务启动、用户登录、订单创建成功 |
| `WARN` | 有点异常但还能扛住 | Redis 短暂超时已降级查 DB、重试第 2 次 |
| `ERROR` | 真的出故障需要人工关注（附带完整报错堆栈！） | 扣款异常、DB 断连 |

*(⚠️ 铁律：**日志里严禁打印明文密码、身份证号、银行卡、完整 Token！** 必须脱敏！)*

#### 3. 单元测试（Unit Test）直觉

每次改完一行核心计价/扣库存代码，难道都手动点 10 遍网页重测吗？写一段**测试代码自动跑 100 遍边界情况**（0、负数、超大值、刚好卖空）——以后每次改代码或提 PR，**1 秒自动检查有没有改坏老功能**！

```go
// 【Go - 内置测试】保存为 discount_test.go，执行 go test 即可跑！
func TestCalcDiscount(t *testing.T) {
    if got := CalcDiscount(120); got != 100 {
        t.Fatalf("期望 100，实际得到 %d", got)
    }
    if got := CalcDiscount(50); got != 50 {
        t.Fatalf("期望 50，实际得到 %d", got)
    }
}
```
*(Java 用 **JUnit 5 + Mockito**；Python 用 **pytest**。)*

#### 4. 验收练习与自测题

- **🎯 验收标准**：说得出 `TraceId` 解决线上什么痛点，以及至少 2 种禁止打印进日志的敏感信息。

<details>
<summary>点击查看自测题答案与解析</summary>

- **答**：`TraceId` 用于在高并发海量日志或跨多个微服务调用时，**按单次请求精准串联并检索整条执行链路**。禁止打印明文密码、身份证、银行卡号、API 密钥、完整登录 Token。

</details>

---

### 第 25 课：安全与权限管理必修课

> **🎯 本课目标**：一次性搞懂后端开发逃不开的安全五件套：**密码加盐哈希（BCrypt）、Session vs JWT、RBAC 权限模型、防御 SQL 注入 / XSS / CSRF**。
> **⏱ 预计耗时**：50 分钟 ｜ **📍 阶段**：阶段 2 ｜ **🔑 核心词**：BCrypt、Session、JWT、RBAC、SQL 注入、XSS、CSRF

#### 1. 大白话引入

做后端开发，“**功能能跑只是及格，别让黑客一锅端了才是底线**”。如果面试时你说“用户密码我直接 `INSERT` 存进 MySQL”，或者“登录完我直接把 `userId` 放 Cookie 里”，面试官大概率当场给你判死刑！

#### 2. 核心知识拆解

##### 2.1 密码怎么存？（绝不存明文，也别裸用 MD5！）

- **错**：直接存 `"123456"`（一旦数据库泄露，全员社死！）；
- **也错**：裸存 `MD5("123456")`（黑客手里有几十亿条彩虹表，1 秒反查出来！）；
- **对**：用 **`BCrypt` / `Argon2`**——它自带**随机盐（Salt）**（同样密码 `123456`，每个人算出来的密文都不一样！），而且故意算得很慢（防黑客暴力狂猜）。校验时只需调 `bcrypt.verify(输入密码, 数据库密文)`。

##### 2.2 登录通行证：Session vs JWT（**第 38 课和 Redis 强相关！**）

| 对比维度 | **Session（+ Redis 存储）** | **JWT（JSON Web Token）** |
| :--- | :--- | :--- |
| 长什么样 | 浏览器拿随机串 `session_id`，**真实用户信息存在后端 Redis** | 把 `{uid, exp}` **打包签名**直接发给前端（无状态） |
| 优点 | **随时能秒踢人下线 / 强制封号**（删掉 Redis 里的 Key 就行！） | 服务端不存状态，跨服务验证极方便 |
| 缺点 | 需集中存一份（正好放 **Redis**，多机共享秒解！） | **签发后无法在过期前主动作废！**（真想踢人还得在 **Redis 建黑名单**！） |
| 常见实战 | 传统 Web、高安全管控后台 | 移动 App、微服务 API（常配：**短效 AccessToken + Redis 托管长效 RefreshToken**） |

> **⚠️ 致命安全提醒**：JWT 的 Payload 只是 **Base64 编码，不是加密！** 任何人都能解码看到里面写了啥——**绝不能往 JWT 里放密码或敏感隐私！** 它的安全性靠最后一段**服务器私钥签名**防篡改。

##### 2.3 RBAC 权限模型（几乎所有后台管理系统标配）

**Role-Based Access Control（基于角色的访问控制）**，拆成 5 张表清爽无比：
`用户 (User)` ⇄ `用户角色关联` ⇄ `角色 (Role: 普通用户/商家/管理员)` ⇄ `角色权限关联` ⇄ `权限 (Permission: product:delete)`。
- **好处**：新招 100 个客服，不用给每个人挨个勾 50 个权限，直接给他们挂上“客服角色”秒生效！

##### 2.4 三大经典黑客攻击与一招防死

| 攻击 | 大白话原理 | 一招防死 |
| :--- | :--- | :--- |
| **SQL 注入** | 输入框故意填 `' OR 1=1 --`，骗后端把 SQL 拼歪，直接拖走全库数据 | **永远用参数化预编译查询（`?` / `#{}`）**，绝不拼字符串！ |
| **XSS（跨站脚本）** | 评论区偷偷贴 `<script>偷Cookie发给黑客</script>`，别人一看评论就中招 | 前端输出做 **HTML 转义** + 后端过滤 + Cookie 开启 **`HttpOnly`**（JS 读不到！） |
| **CSRF（跨站请求伪造）** | 你刚登录银行没退出，点进钓鱼网站，钓鱼网站借你的浏览器 Cookie 偷偷发转账请求 | Cookie 设 **`SameSite=Lax/Strict`** + `CSRF Token` / 改用请求头传 Token |

*(还有个业务高频漏洞叫 **越权漏洞 IDOR**：张三登录后把网址里的 `orderId=1001` 改成 `1002`，就偷看到了李四的订单！**防法**：查/改订单永远带条件 `WHERE id = ? AND user_id = 当前登录用户ID`！)*

#### 3. 验收练习与自测题

- **🎯 验收标准**：回答“为什么 JWT 签发后想立刻踢某个违规用户下线很麻烦？工程里怎么解决？”。

<details>
<summary>点击查看自测题答案与解析</summary>

- **答**：因为 JWT 默认无状态，服务端不保存它，只要签名对且没过期就会放行。**工程解法**：① **短效 AccessToken（如 15 分钟）+ Redis 托管 RefreshToken**，踢人时删掉 RefreshToken；② 或把被踢的 JWT 唯一 ID（`jti`）写进 **Redis 黑名单**并设过期时间为剩余有效期，拦截器每次查一下即可。

</details>
