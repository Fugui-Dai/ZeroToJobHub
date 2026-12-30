# Kotlin 零基础到精通：Android / 后端 / 协程与跨平台（26 课 + 2 附录）

> **前置知识与本课定位**：**零基础可直接学习**，无需先学 Java（建议先完成 [《命令行与环境基础》](../cli-terminal-shell-foundation/命令行终端与开发环境通用基础_Win_macOS_Linux教程.html) 以理解 `PATH` 与 `JAVA_HOME`）。Kotlin 是 Google 官方推荐的 **Android 开发语言**，也可用于 **Spring Boot / Ktor 后端** 以及 **Kotlin Multiplatform（KMP）跨平台**。需调用 C/C++ 原生库时可衔接 [《JNI 与 Android NDK 开发》](../jni-ndk-course/JNI与Android_NDK跨语言原生开发教程.html)。版本与 API 细节以 [Kotlin 官方文档](https://kotlinlang.org/docs/home.html) 为准。
> **主流开发工具 / IDE**：**IntelliJ IDEA**（纯 Kotlin / 后端 / KMP）或 **Android Studio**（Android 应用），勿用系统记事本编写代码。

## 阶段一：全景认知与 Win / macOS / Linux 环境搭建（第 1–4 课）

### 第 1 课 `【零基础必修】` Kotlin 到底是什么？它与 Java 的关系

**生活类比**：Java 是运行多年、生态完善的工业大厦（JVM 生态庞大）；Kotlin 建在同一块 JVM 地基之上，编译为与 Java 相同的字节码，**可 100% 调用现有 Java 库**，但大幅削减样板代码，并在类型系统中直接内置空安全（Null Safety），把大量 `NullPointerException` 提前拦截在编译期。

```text
Kotlin 源码 (*.kt)
    ├──► JVM 目标: kotlinc ──► *.class 字节码 ──► JVM（后端 Spring Boot / Ktor）或 ART/DEX（Android）
    ├──► Native / Wasm 目标: Kotlin/Native ──► iOS Framework / 原生二进制（KMP 共享逻辑）
    └──► JS 目标: Kotlin/JS ──► 浏览器 / Node.js
```

#### 核心术语速查表

| 术语 | 大白话定义 |
| --- | --- |
| JVM（Java 虚拟机） | 运行字节码的跨平台执行环境，负责内存分配与 GC |
| Null Safety（空安全） | 在编译期类型上区分“不可为 `null`（`String`）”与“可为 `null`（`String?`）” |
| Platform Type（平台类型） | 来自 Java 且无空性注解的值（记作 `String!`），编译器放宽空检查，易在运行时触发 NPE |
| Coroutine（协程） | 可挂起（不阻塞底层线程）的轻量级并发单元 |
| `suspend`（挂起函数） | 标记函数可在 IO 等待时让出线程，恢复后从挂起点继续执行 |
| Structured Concurrency | 结构化并发：子协程绑定父作用域，父取消则子级联取消，防任务泄漏 |
| Flow / StateFlow | 响应式异步数据流（冷流按需生产 / 热流始终保存最新状态） |

#### 标准 Kotlin Gradle 工程目录结构

```text
my-kotlin-app/
├── settings.gradle.kts  # 工程名与子模块声明
├── build.gradle.kts     # Kotlin 插件、JVM Toolchain 与依赖配置
├── gradle.properties    # 构建缓存与内存参数
├── gradlew / gradlew.bat# 项目自带 Gradle 包装器（统一构建版本）
└── src/
    ├── main/kotlin/     # 业务源码
    ├── main/resources/  # 配置文件与静态资源
    └── test/kotlin/     # 单元测试源码
```

### 第 2 课 `【零基础必修】` 三端环境安装（Windows / macOS / Linux）

Kotlin JVM 工程需先安装 **`JDK 17` 或 `JDK 21`（LTS）**，再安装 IntelliJ IDEA 或 Android Studio。

| 平台 | 推荐安装命令 | 注意事项 |
| --- | --- | --- |
| **Windows** | `winget install EclipseAdoptium.Temurin.21.JDK` | 装完重开终端运行 `java -version`；IDE 与项目路径避免中文与空格 |
| **macOS** | `brew install --cask temurin@21` 或 `brew install kotlin` | 区分 Apple Silicon 与 Intel 架构，确认 `JAVA_HOME` 正确 |
| **Linux (Ubuntu)** | `sudo apt update && sudo apt install -y openjdk-21-jdk` | 多版本 JDK 可用 SDKMAN 管理 |

**最小验证**：在 IntelliJ IDEA 新建 Kotlin 项目（Build System 选 `Gradle - Kotlin DSL`），运行 `println("Hello, Kotlin!")`。

### 第 3 课 `【零基础必修】` 极简程序结构与 Gradle 构建脚本

```kotlin
fun main() {
    println("你好，Kotlin 2.x!")
}
```

无需像早期 Java 那样套一层 `public class Main` 与 `String[] args`。`build.gradle.kts` 负责声明插件、依赖与编译目标（类似 Python 的 `pyproject.toml` 或前端的 `package.json`），可配合 [《Git、Maven 与 Gradle》](../maven-gradle-build-course/Maven与Gradle构建工具实战_Java与Kotlin教程.html) 深入学习。

```kotlin
// build.gradle.kts 最小骨架（插件版本号以官方最新文档为准）
plugins {
    kotlin("jvm") version "2.1.0"
    application
}
repositories { mavenCentral() }
dependencies {
    testImplementation(kotlin("test"))
}
kotlin { jvmToolchain(21) }
application { mainClass.set("MainKt") }
```

### 第 4 课 `【核心必学】` 一眼看懂 Kotlin vs Java（离线对照器）

<!-- WIDGET:kotlin_java_compare -->

## 阶段二：核心语法基石与“空安全”铁律（第 5–9 课）

### 第 5 课 `【零基础必修】` `val` vs `var` 与类型推断

- **`val`（默认优先）**：只读引用，初始化后不可重新赋值（注意：若指向可变集合 `mutableListOf()`，集合内部元素仍可增删，仅引用地址不可改）。
- **`var`**：可变引用，仅在确实需要重新赋值时使用。
- **静态类型推断**：`val age = 18` 编译期确定类型为 `Int`，不可后续赋入 `"18"`。

| 常见类型 | 说明 | 字面量示例 |
| --- | --- | --- |
| `Int` / `Long` | 32 位 / 64 位整数 | `42` / `10_000L` |
| `Double` / `Float` | 浮点（**严禁直接用于金额计算**） | `3.14` / `3.14f` |
| `Boolean` / `Char` / `String` | 布尔 / 单字符 / 字符串 | `true` / `'A'` / `"hi"` |
| `BigDecimal`（Java 标准库） | 精确十进制金额计算 | `BigDecimal("19.90")` |

### 第 6 课 `【零基础必修】` 字符串模板、多行字符串与范围表达式

```kotlin
import java.math.BigDecimal

val name = "林小满"
val score = 92
val msg = "$name 的成绩是 $score，是否满分：${score == 100}"
val ok = score in 60..100       // 闭区间 [60, 100]
val halfOpen = 0 until 5        // 半开区间 [0, 5)，新版也推荐 0..<5
val sql = """
    SELECT id, name
    FROM users
    WHERE score >= $score
""".trimIndent()

// 金额计算必须使用整数“分”或 BigDecimal（传字符串构造避免浮点精度误差）
val price = BigDecimal("19.90")
val total = price.multiply(BigDecimal("3")) // 59.70
```

**常见错误 vs 正确做法**：`BigDecimal(0.1)` 会带入二进制浮点误差 `0.10000000000000000555...`；务必传字符串 `BigDecimal("0.1")`。

### 第 7 课 `【零基础必修】` 流程控制：`if` / `when` 都是表达式

Kotlin 无三元运算符 `a ? b : c`，直接使用 `if (cond) a else b`。`when` 支持常量、区间、类型智能转换（Smart Cast）与无参条件分支：

```kotlin
val level = when (score) {
    in 90..100 -> "优秀"
    in 80..89 -> "良好"
    in 60..79 -> "及格"
    else -> "待加强"
}

fun describeAny(x: Any): String = when (x) {
    is String -> "字符串长度=${x.length}"   // 自动智能转换为 String
    is Int -> if (x > 0) "正整数" else "非正整数"
    else -> "其他类型"
}
```

### 第 8 课 `【核心必学】` 空安全（Null Safety）四件套

Kotlin 在类型系统里将可空与非空明确隔离：`String` 不可存 `null`；`String?` 允许存 `null`，未判空直接访问 `.length` 会触发编译报错。

| 操作符 / 写法 | 语义 | 示例 | 风险等级 |
| --- | --- | --- | --- |
| `?.` 安全调用 | 左侧为 `null` 时短路返回 `null` | `nick?.length` | 安全 |
| `?:` Elvis 兜底 | 左侧为 `null` 时返回右侧默认值或提前返回 | `val name = nick ?: "匿名"` | 安全 |
| `?.let { ... }` | 仅非空时执行代码块 | `nick?.let { save(it) }` | 安全 |
| `requireNotNull(x)` | 显式契约校验，空时抛 `IllegalArgumentException` | `requireNotNull(id) { "缺 ID" }` | 可控报错 |
| `!!` 非空断言 | 强制假设非空，否则抛 `NullPointerException` | `nick!!.length` | 高危，避免滥用 |

```kotlin
fun greet(nick: String?): String {
    val clean = nick?.trim()?.takeIf { it.isNotEmpty() } ?: return "你好，游客"
    return "你好，$clean"
}
```

### 第 9 课 `【核心必学】` 循环、异常处理与 `try` 表达式

- 遍历：`for (item in list)`、`for ((i, item) in list.withIndex())`、`for (i in 10 downTo 1 step 2)`、`repeat(3) { idx -> ... }`。
- 异常：Kotlin 无强制受检异常（checked exception），但 IO/网络/解析仍须显式捕获具体异常类型，禁止写空 `catch (e: Exception) {}` 吞错。`try` 本身可作为表达式返回值：

```kotlin
val parsed: Int? = try {
    raw.toInt()
} catch (_: NumberFormatException) {
    null
}
// 标准库也提供更简洁的 raw.toIntOrNull()
```

## 阶段三：函数式思维与现代集合操作（第 10–14 课）

### 第 10 课 `【核心必学】` 默认参数、命名参数与单表达式函数

```kotlin
fun createUser(name: String, role: String = "viewer", active: Boolean = true) =
    "$name [$role] active=$active"

val u1 = createUser(name = "周明", active = false)
// 需被 Java 代码调用且享受重载时，可加 @JvmOverloads 注解
```

### 第 11 课 `【核心必学】` 高阶函数、Lambda 与 `trailing lambda`

函数最后一参为函数类型时，可将 `{ ... }` 移出圆括号；单参数时默认隐式命名为 `it`。在热路径高频调用高阶函数时加 `inline` 可避免创建 Lambda 对象与分配额外开销（如标准库的 `let`/`apply`/`filter`）。

```kotlin
inline fun measure(tag: String, block: () -> Unit) {
    val start = System.nanoTime()
    block()
    println("$tag 耗时 ${(System.nanoTime() - start) / 1_000_000}ms")
}

measure("加载配置") { println("loading...") }
```

### 第 12 课 `【核心必学】` 扩展函数与扩展属性

扩展函数允许在不修改原类源码、不继承的前提下添加工具方法：

```kotlin
fun String.isSafeUsername(): Boolean =
    length in 3..20 && all { it.isLetterOrDigit() || it == '_' }

println("dev_01".isSafeUsername()) // true
```

**机制限制**：扩展函数在编译期**静态分发**（取决于变量的声明类型而非运行时子类），且不能访问目标类的 `private` 成员。工程上避免全局定义泛化重名扩展，以免污染补全列表。

### 第 13 课 `【核心必学】` 只读 vs 可变集合与 `Sequence` 懒计算

- 默认优先暴露只读接口：`listOf()`、`setOf()`、`mapOf()`；内部构造完毕对外返回 `List<T>` 而非 `MutableList<T>`。
- **高频算子**：`map`、`filter`、`flatMap`、`groupBy`、`associateBy`（O(1) 建索引）、`partition`（二分拆分）、`any / all / none`、`fold`。
- **`Iterable` vs `Sequence`**：普通集合每调用一步 `filter`/`map` 都会新建一个临时中间 `List`；元素规模大且步骤多时，改用 `.asSequence()` 逐元素流水线计算，遇 `.take(n)` 可提前终止。

```kotlin
val topEmails = users
    .asSequence()
    .filter { it.active }
    .map { it.email.lowercase() }
    .distinct()
    .take(10)
    .toList() // 终止操作触发实际执行
```

### 第 14 课 `【核心必学】` 5 大作用域函数速选表

| 函数 | 上下文引用 | 返回值 | 典型场景 |
| --- | --- | --- | --- |
| `let` | `it` | Lambda 末行结果 | 配合 `?.let` 判空后转换或局部命名 |
| `run` | `this` | Lambda 末行结果 | 对象配置并计算最终返回值 |
| `with(obj)` | `this` | Lambda 末行结果 | 非扩展形式，对同一对象连续调用多方法 |
| `apply` | `this` | **对象本身** | 初始化/配置新建对象属性（如 `Intent().apply { ... }`） |
| `also` | `it` | **对象本身** | 链式调用中插入日志、校验等副作用 |

避免超过 2 层嵌套作用域函数，否则 `this`/`it` 指代混乱，降低可读性。

## 阶段四：面向对象、现代建模与泛型（第 15–19 课）

### 第 15 课 `【核心必学】` 类、主构造函数、属性与 `init` 块

Kotlin 类和方法默认是 **`final`（禁止继承/重写）**，需显式声明 `open` 才可被继承。主构造函数参数带 `val`/`var` 即自动成为属性，可配合 `init` 执行前置不变量校验：

```kotlin
class Account(val id: String, initialBalance: Long) {
    var balanceCents: Long = initialBalance
        private set  // 外部只读，仅类内方法可改余额
    init {
        require(initialBalance >= 0) { "初始余额不可为负" }
    }
}
```

### 第 16 课 `【核心必学】` `data class`、`object` 与 `companion object`

- **`data class`**：自动生成 `equals`、`hashCode`、`toString`、`copy` 与解构 `componentN()`。
  - **两个陷阱**：1) `copy()` 是**浅拷贝**，嵌套可变集合/对象共享引用；2) 若用 `var` 属性作为 `HashMap`/`HashSet` 的键且修改了该属性，会导致哈希位置丢失查不到记录。
- **`object`**：原生线程安全的懒加载单例。
- **`companion object`**：承载工厂方法与常量（`const val`），替代 Java `static`。

### 第 17 课 `【进阶精通】` `sealed class / interface` 穷尽状态机

```kotlin
sealed interface UiState<out T> {
    data object Loading : UiState<Nothing>
    data class Success<T>(val data: T) : UiState<T>
    data class Error(val message: String, val retryable: Boolean = true) : UiState<Nothing>
}

fun render(state: UiState<String>) = when (state) {
    UiState.Loading -> "加载中..."
    is UiState.Success -> "内容: ${state.data}"
    is UiState.Error -> "错误: ${state.message}"
    // 若未来新增 Empty 状态，编译期此处立即报错，杜绝漏分支！
}
```

### 第 18 课 `【进阶精通】` 泛型型变（`in` / `out`）与 `reified`

- **`out T`（协变，只生产不消费）**：类似 Java `? extends T`。例如只读 `List<out E>`，`List<String>` 可安全视为 `List<Any>`。
- **`in T`（逆变，只消费不生产）**：类似 Java `? super T`。例如 `Comparable<in T>`，`Comparable<Any>` 可用于比较 `String`。
- **`inline fun <reified T>`**：保留运行时泛型实参类型信息（不受 JVM 类型擦除限制），常用于安全反序列化或类型过滤：

```kotlin
inline fun <reified T> List<*>.filterIsInstanceSafe(): List<T> =
    filter { it is T }.map { it as T }
```

### 第 19 课 `【核心必学】` Kotlin 与 Java 双向互操作实操

- **Kotlin 调用 Java**：Java 方法若未标注 `@Nullable`/`@NonNull`（如 JSpecify / JetBrains 注解），Kotlin 会将其视为 **平台类型 `String!`**。防御做法：立刻显式声明为可空类型 `val name: String? = javaObj.getName()`，随后通过 `?.`/`?:` 或 `requireNotNull` 校验。
- **Java 调用 Kotlin**：常用 `@JvmStatic`（生成真静态方法）、`@JvmOverloads`（生成默认参数重载）、`@JvmField`（直接暴露字段省去 getter）。

## 阶段五：协程、`Flow` 与结构化并发（第 20–23 课）

### 第 20 课 `【进阶精通】` 协程（Coroutines）本质：挂起而非阻塞

**生活类比**：线程像“100 个全职服务员各自守在一桌干等上菜”；协程像“少量服务员轮流响应”，A 桌等待厨房出菜（`suspend` 挂起，释放底层线程）期间立刻处理 B 桌请求，就绪后再恢复执行。因此单个 JVM 进程可轻松并发数万协程，而创建数万系统线程会迅速耗尽栈内存与切换开销。

```text
Structured Concurrency（结构化并发作用域树）
viewModelScope / coroutineScope
   ├── Job A (async: 请求用户信息) ──► IO 线程池
   └── Job B (async: 请求订单列表) ──► IO 线程池
   规则：父取消 → A/B 自动全部取消；A 异常(非 Supervisor) → 兄弟 B 同步取消
```

### 第 21 课 `【进阶精通】` `launch`、`async`、`Dispatchers` 与作用域红线

| API / 调度器 | 作用 | 注意事项 |
| --- | --- | --- |
| `launch` | 启动无返回值任务（返回 `Job`） | 用于触发动作与 UI 状态更新 |
| `async` + `await()` | 并发计算并返回结果（返回 `Deferred<T>`） | 切勿刚 `async` 就立即 `.await()`（会退化成串行） |
| `Dispatchers.Main` | Android/UI 主线程 | 禁止执行网络、数据库或大文件读写 |
| `Dispatchers.IO` | 阻塞式 IO（网络、磁盘、JDBC） | 自动弹性扩展线程池 |
| `Dispatchers.Default` | CPU 密集计算（排序、解析大 JSON） | 线程数接近 CPU 核心数 |

- **并发红线**：禁止随手使用 `GlobalScope.launch`（无父生命周期绑定，页面销毁后任务继续运行导致内存泄漏）。统一绑定 `viewModelScope`、`lifecycleScope` 或 `coroutineScope { ... }`。
- **并发请求正确示例**：

```kotlin
suspend fun loadDashboard(userId: Long): Pair<User, List<Order>> = coroutineScope {
    val userDeferred = async(Dispatchers.IO) { api.getUser(userId) }
    val ordersDeferred = async(Dispatchers.IO) { api.getOrders(userId) }
    userDeferred.await() to ordersDeferred.await() // 真正并行等待
}
```

### 第 22 课 `【进阶精通】` 取消协作与异常处理

1. **取消是协作式的**：挂起点（`delay`、`withContext` 等）会自动响应取消；纯 CPU 循环须主动调用 `ensureActive()` 或判断 `while (isActive)`。
2. **禁止吞掉 `CancellationException`**：写 `try { ... } catch (e: Exception)` 时若不重抛 `CancellationException`，结构化取消信号会被阻断，协程变成僵尸任务。

```kotlin
try {
    syncRemoteData()
} catch (e: CancellationException) {
    throw e  // 务必重新抛出！
} catch (e: IOException) {
    log.warn("网络同步失败", e)
}
```

3. **异常隔离**：兄弟子任务需要互不影响（如首页多个独立卡片加载）时，使用 `supervisorScope { ... }` 替代 `coroutineScope { ... }`。

### 第 23 课 `【进阶精通】` `Flow` / `StateFlow` / `SharedFlow` 响应式数据流

| 流类型 | 冷 / 热 | 是否持有最新值 | 典型场景 |
| --- | --- | --- | --- |
| `Flow<T>` | 冷流（有人 `collect` 才生产） | 否 | 数据库观察、搜索联想（`debounce` + `flatMapLatest`） |
| `StateFlow<T>` | 热流 | 是（必有初值，防重复同值） | ViewModel → Compose UI 状态 |
| `SharedFlow<T>` | 热流 | 可配置 `replay` | 一次性事件广播、消息总线 |

Android 界面收集流应配合 `repeatOnLifecycle(Lifecycle.State.STARTED)`（或 Compose 的 `collectAsStateWithLifecycle()`），避免后台不可见时持续浪费资源。

## 阶段六：三大就业方向落地与通关项目（第 24–26 课）

### 第 24 课 `【核心必学】` 方向一：Android 现代开发（Jetpack Compose）

标准现代栈：**Kotlin + Jetpack Compose + ViewModel + StateFlow + Coroutines + Retrofit/OkHttp + Room + Hilt/Koin**（详见 [《Android 基础与 Framework》](../android-framework-course/android_framework_course.html)）。高性能音视频/端侧推理/原生 SDK 衔接 [《JNI 与 Android NDK 开发》](../jni-ndk-course/JNI与Android_NDK跨语言原生开发教程.html)。

### 第 25 课 `【核心必学】` 方向二：JVM 后端（Spring Boot / Ktor）与 KMP 跨平台

- **Spring Boot 3 + Kotlin**：企业存量生态完善，配合 PostgreSQL / Redis / Docker 上线；
- **Ktor**：JetBrains 官方轻量异步协程框架，DSL 路由简洁，适合微服务与 BFF 网关；
- **KMP（Kotlin Multiplatform）**：共享领域模型、网络层与本地缓存，Android 用 Compose、iOS 用 SwiftUI 或 Compose Multiplatform。

### 第 26 课 `【进阶精通】` 毕业小项目：命令行异步待办 + JSON 存储器（附测试）

模块与验收清单：
1. **领域建模**：`data class Task(val id: Long, val title: String, val done: Boolean = false, val tag: String = "default")` 与 `sealed interface CommandResult`；
2. **命令与边界**：实现 `add / list / done / stats`，对空标题、不存在的 ID、损坏的 JSON 存储文件走安全错误分支（禁用 `!!`）；
3. **测试验收**：使用 `kotlin.test` / JUnit 5 编写至少 5 条单元测试并通过 `./gradlew test`：

```kotlin
import kotlin.test.Test
import kotlin.test.assertEquals

class TaskServiceTest {
    @Test
    fun `mark done updates only target task`() {
        val svc = InMemoryTaskService()
        val t1 = svc.add("编写文档")
        val t2 = svc.add("补充测试")
        svc.complete(t1.id)
        assertEquals(true, svc.list().first { it.id == t1.id }.done)
        assertEquals(false, svc.list().first { it.id == t2.id }.done)
    }
}
```

## 附录

### 附录 A Kotlin 高频关键字与易混点速查表

| 关键字/符号 | 含义 | 注意事项 |
| --- | --- | --- |
| `val` / `var` | 只读引用 / 可变变量 | 优先 `val` |
| `?` / `?.` / `?:` | 可空类型 / 安全调用 / Elvis 默认值 | 避免滥用 `!!` |
| `data class` | 数据模型类 | `copy()` 为浅拷贝；勿用 `var` 做哈希键 |
| `sealed interface` | 受限层级建模 | 配合 `when` 编译期查漏分支 |
| `suspend` | 可挂起函数 | 不阻塞线程，不等于自动切后台 |
| `Flow` / `StateFlow` | 冷数据流 / 持状态热流 | Android UI 优先 `StateFlow` |
| `@JvmStatic` / `@JvmOverloads` | Java 互操作注解 | 暴露静态方法与重载构造方法 |

### 附录 B 新手 6 大高频报错排错清单

| 报错现象 | 常见原因 | 解决方案 |
| --- | --- | --- |
| Gradle 首次同步超时 | JDK 版本不匹配或网络受限 | 确认 JDK 17/21、无中文路径、配置可信镜像源 |
| `Unresolved reference` | 拼写错误、漏 `import` 或未 Sync | 检查 `build.gradle.kts` 并重新 Sync Gradle |
| `Smart cast impossible` | 属性为 `var` 或跨模块开放属性 | 用 `val local = x` 接住或改用 `?.let {}` |
| `Suspend function called outside coroutine` | 在普通函数直接调 `suspend` | 包进 `coroutineScope` / `launch` 或标记 `suspend` |
| `NetworkOnMainThreadException` | Android 主线程执行网络/IO | 切至 `withContext(Dispatchers.IO)` |
| Java 调 Kotlin 找不到默认参数方法 | 未生成多参重载 | 添加 `@JvmOverloads` |

### 附录 C：可运行阶梯实验与验收指南（含失败路径）

#### C1 诚实证据边界声明

- **本机探测：`kotlinc` / `kotlin` 均 NOT FOUND → 本附录 Kotlin 代码为依据 Kotlin 官方公开语法编写的静态示例，未在本机编译运行**。最新语法细节以 Kotlin 官方文档为准。
- 附带 **Node 24 可实跑** 的空安全链式求值对比示例（`?.`/`??` 与 Kotlin `?.`/`?:` 心智模型一致），输出为实测结果。
- 本课定位：先掌握空安全与结构化并发模型，再逐步记忆语法细节。

#### C2 阶梯实验（4 个递进：空安全 → data class → 集合链 → 协程/Platform Type）

**实验 1：空安全 `?` / `?.` / `?:` vs 滥用 `!!`**

```kotlin
// Kotlin 静态示例（本机未装 kotlinc，未编译）
data class Profile(val name: String?)
data class User(val profile: Profile?)
val user: User? = null
val a: String = user?.profile?.name ?: "匿名游客"   // 安全兜底
val b: String = user!!.profile!!.name!!            // ✗ NullPointerException
```

```javascript
// kotlin_null_safety_demo.mjs — Node 24 实跑对照
const user = null;
console.log("① ?. + ?: 兜底:", user?.profile?.name ?? "匿名游客");
const u2 = { profile: { name: "小满" } };
console.log("② 有值时:", u2?.profile?.name ?? "匿名游客");
try { const bad = user.profile.name; }
catch (e) { console.log("③ !! 强解包 =>", e.name + ": " + e.message); }
function loadName(u) { if (u == null) return "匿名游客"; return u.profile?.name ?? "匿名游客"; }
console.log("④ 早返回兜底:", loadName(user));
console.log("⑤ 安全链再调方法:", user?.profile?.name?.toUpperCase() ?? "匿名游客".toUpperCase());
```

**预期输出**：`① ?. + ?: 兜底: 匿名游客`；`② 有值时: 小满`；`③ !! 强解包 => TypeError: Cannot read properties of null (reading 'profile')`；`④ 早返回兜底: 匿名游客`；`⑤ 安全链再调方法: 匿名游客`。

**实验 2：`data class` vs Java POJO**

| 能力 | `data class User(val id: Long, val name: String)` | 传统 Java POJO |
| --- | --- | --- |
| 构造与字段 | 1 行主构造 | 声明字段 + 构造 + getter/setter |
| `equals` / `hashCode` / `toString` | 自动生成 | 需手写或靠 IDE/Lombok |
| 复制改单字段 | `u.copy(name = "x")` | 重新 `new` 并逐字段赋值 |
| 解构声明 | `val (id, name) = u` | 不支持 |

**实验 3：集合链式操作与懒序列**

```kotlin
// 静态示例（未编译）
val names = users.asSequence()
    .filter { it.active }
    .sortedBy { it.score }
    .map { it.name }
    .take(3)
    .toList() // 终止算子触发计算
```

**失败路径**：忘记终止算子时 `Sequence` 不会执行；每一步 `.toList()` 会退化为创建多份中间集合。

**实验 4：协程结构化并发与 Java Platform Type 防雷**

```kotlin
// 静态示例（未编译）
suspend fun loadUser(id: Long): User? = withContext(Dispatchers.IO) { api.get(id) }
viewModelScope.launch {
    val u = loadUser(1) ?: return@launch
    text = u.name
}
val s: String = javaObj.getName()   // ✗ 平台类型 String! 若返回 null 将运行时 NPE
val t: String? = javaObj.getName()  // ✓ 显式按可空接收并校验
```

#### C3 常见翻车排查表

| 症状 | 根因 | 排查方法 | 正确修复 |
| --- | --- | --- | --- |
| 运行时 `NullPointerException` | 滥用 `!!` 或平台类型当非空 | 检查堆栈 `!!` / Java 互操作点 | 改 `?.` + `?:`；Java 返回接成 `String?` |
| 编译 `Type mismatch: String?` | 未处理可空性 | 看报错类型的 `?` | `?:` 默认值或早返回判空 |
| `data class` 放入 Map 丢失 | 用可变 `var` 当键 | 核查 `hashCode` 字段 | 键字段改不可变 `val` |
| `Sequence` 无输出 | 缺少终止操作 | 检查链表末尾 | 补 `.toList()` / `.forEach()` |
| 协程泄漏或异常丢失 | 使用 `GlobalScope` / 吞掉取消异常 | 排查作用域层级 | 绑定结构化作用域，重抛 `CancellationException` |

#### C4 验收问答（4 题，先想再展开）

<details>
<summary>1. `?.`、`?:`、`!!` 各起什么作用？为何应避免 `!!`？</summary>
<code>?.</code> 左侧为 null 时短路返回 null；<code>?:</code> 左侧为 null 时返回右侧兜底；<code>!!</code> 强制断言非空，为空则抛 <code>NullPointerException</code>。Node 对照 ③ 抛出 TypeError，① 安全返回 <code>匿名游客</code>。
</details>

<details>
<summary>2. `data class` 自动生成哪些方法？`copy()` 有何隐患？</summary>
自动生成 <code>equals/hashCode/toString/copy/componentN</code>。<code>copy()</code> 为浅拷贝，嵌套可变引用会共享同一实例；<code>var</code> 字段作哈希键修改后会查找失败。
</details>

<details>
<summary>3. 什么是结构化并发？为何禁用 `GlobalScope`？</summary>
子协程绑定父作用域生命周期（父取消子级联取消，默认子异常取消兄弟）；<code>GlobalScope</code> 无父级，任务可能脱离页面生命周期持续运行引发泄漏。
</details>

<details>
<summary>4. 什么是 Platform Type？如何防御？</summary>
来自 Java 且缺空性注解的值（记为 <code>String!</code>），编译器弱化空检查，运行时可能为 null。防御方式是显式声明为 <code>String?</code> 并用 <code>?:</code> 或 <code>requireNotNull</code> 处理。
</details>

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. **戒掉 `!!`**：用 `?.let {}`、`?: return`、`requireNotNull(x) { "原因" }` 替代强制断言。
2. **严守协程取消与异常规则**：`catch (e: Exception)` 内必须重抛 `CancellationException`；禁止滥用 `GlobalScope`。
3. **编译期封堵漏判**：用 `data class` + `sealed interface` 建模状态，借助 `when` 穷尽检查。

### 二、常见问题排查顺序
1. 线上 NPE → 全仓搜索 `!!` 与无注解 Java 互操作边界；
2. 页面关闭后仍发请求 → 检查是否使用 `GlobalScope` 或吞掉了 `CancellationException`；
3. 主线程卡顿/报错 → 检查耗时 IO 是否漏加 `withContext(Dispatchers.IO)`。

### 三、随身工具箱
- **IntelliJ IDEA / Android Studio**：自带 Java → Kotlin 转换与协程调试器
- **ktlint / detekt**：统一代码风格与静态缺陷扫描
- **Turbine**：专注测试 Kotlin `Flow` 发射序列

> **组合口诀**：`data class` + `sealed interface` 建模 → `CoroutineScope` + `StateFlow` 驱动异步 → `ktlint` + `detekt` 守门。


### 精通级毕业验收项目与交付标准（Kotlin 零基础到精通：Android / 后端 / 协程与跨平台）

- **综合实战任务**：用本课语言实现一个小型可编译、可测、带清晰内存/错误边界的命令行工具。要求用大白话准确解释本课核心概念并能独立演示。
- **安全与边界红线**：锁定工具链版本并记录跨平台差异。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 开启严格编译/静态检查零高危告警，能解释关键数据结构与复杂度代价 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 只抄语法片段能跑就行，遇到空指针、越界或并发竞争就崩 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
