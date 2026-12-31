# Kotlin 零基础到精通：Android / 后端 / 协程与跨平台（26 课 + 2 附录）

> **一分钟学习坐标**
> - **现行基线**：使用当前稳定 Kotlin、受支持 Gradle 与 JDK LTS；Android 端按官方工具链兼容表锁定版本。
> - **主线范围**：编译工具链 → 空安全 → 函数与不可变性
> - **完成证据**：
> - **边界提醒**：

> **前置知识与本课定位**：**零基础可直接学习**，无需先学 Java（建议先熟悉 终端基础操作 中的 `PATH` 与 `JAVA_HOME`）。
>
> Kotlin 是 Google 官方推荐的 **Android 开发语言**，也广泛用于 **Spring Boot / Ktor 后端**与 **Kotlin Multiplatform（KMP）跨平台**。需调用 C/C++ 原生库时，可衔接 [《JNI 与 Android NDK 开发》](../jni-ndk-course/JNI与Android_NDK跨语言原生开发教程.html)。版本与 API 细节以 [Kotlin 官方文档](https://kotlinlang.org/docs/home.html) 为准。
>
> **主流开发工具 / IDE**：**IntelliJ IDEA**（纯 Kotlin / 后端 / KMP）或 **Android Studio**（Android 应用），勿用系统记事本编写代码。

## 阶段一：全景认知与 Win / macOS / Linux 环境搭建（第 1–4 课）

### 第 1 课 `【零基础必修】` Kotlin 到底是什么？它与 Java 的关系

写老派 Java 时，新手最常遇到两件事：定义一个简单“用户”模型要敲五六十行样板代码，上线后又动不动被 `NullPointerException`（空指针崩溃）半夜叫醒。

**Kotlin 就是来治这两个痛点的**。它和 Java 站在同一块地基（JVM，运行 Java 程序的跨平台引擎）上，**能直接调用 100% 现成的 Java 库**，同时把“这个变量能不能为空”写进语法规则里，让你写代码时就拦住空指针。

#### 动手体验（1-2-3 最小闭环）

1. 打开浏览器访问官方在线沙盒 `play.kotlinlang.org`（暂时不想装软件也能先跑代码）。
2. 把编辑器里的内容清空，粘贴下面这 3 行代码：
   ```kotlin
   fun main() {
       val name = "Kotlin"
       println("你好，$name！空指针不再吓人。")
   }
   ```

3. 点击右上角绿色 **Run** 按钮。

**预期输出**：

```text
你好，Kotlin！空指针不再吓人。
```

#### 新手最常踩的 2 个坑

- **坑 1：以为学 Kotlin 必须先学 Java**。不需要。Kotlin 的现代语法比 Java 简洁得多，零基础直接从 Kotlin 起步更轻松。
- **坑 2：以为用了 Kotlin 就绝对不会空指针**。当你调用老 Java 库里**没标注能不能为空**的值（编译器标成 `String!`，叫“平台类型”）时，它还是可能偷偷返回 `null`。接手 Java 返回值时要主动判空（第 8、19 课会练）。

<details class="ztjh-deepdive" open><summary>想深入了解原理 / 进阶规范（选读）</summary>

Kotlin 源码既能编译给后端/Android，也能编译给 iOS 和浏览器，核心靠多目标编译器：

```text
Kotlin 源码 (*.kt)
  ├──► JVM: kotlinc ──► *.class ──► 后端 Spring/Ktor 或 Android(ART)
  ├──► Native/Wasm: ──► iOS Framework / 原生二进制（KMP 共享逻辑）
  └──► JS: Kotlin/JS ──► 浏览器 / Node.js
```

**核心术语速查表（第一次看到不懂没关系，后面每课都会反复练）**

| 术语 | 大白话定义 |
| --- | --- |
| JVM（Java 虚拟机） | 运行字节码的跨平台执行环境，负责内存分配与 GC（自动回收不再使用的内存） |
| Null Safety（空安全） | 用类型区分“绝对非空（`String`）”与“可能为空（`String?`）” |
| Platform Type（平台类型） | 来自 Java 且无空性注解的值（记作 `String!`），编译器放宽空检查，易在运行时触发 NPE（空指针异常） |
| Coroutine（协程） | 可暂停等待而不卡死底层线程的轻量级并发任务 |
| `suspend`（挂起函数） | 标记函数在等网络/磁盘时让出线程，数据回来后从原处接着跑 |
| Structured Concurrency | 结构化并发：子任务绑定父作用域，父取消则子级联取消，防后台任务失控 |
| Flow / StateFlow | 响应式异步数据流（冷流有人看才产出 / 热流一直保存最新状态） |

**标准 Kotlin Gradle 工程目录结构**

```text
my-kotlin-app/
├── settings.gradle.kts    # 工程名与子模块声明
├── build.gradle.kts       # 插件、JDK 版本与第三方依赖配置
├── gradle.properties      # 构建缓存与内存参数
├── gradlew / gradlew.bat  # 自带 Gradle 包装器（统一构建版本）
└── src/
    ├── main/kotlin/       # 业务源码
    ├── main/resources/    # 配置文件与静态资源
    └── test/kotlin/       # 单元测试源码
```

</details>

### 第 2 课 `【零基础必修】` 三端环境安装（Windows / macOS / Linux）

本地写项目时，最让人抓狂的不是语法，而是终端冷不丁甩出一句 `'java' 不是内部或外部命令`，或者 Gradle 下载半天卡死报错。按下面 3 步一次装稳，省掉 90% 的环境坑。

#### 最小可动手步骤（1-2-3）

1. **安装 JDK 21（LTS 长期支持版）**：按你的操作系统复制对应命令到终端执行。
   | 平台 | 推荐安装命令 | 备注 |
   | --- | --- | --- |
   | **Windows** | `winget install EclipseAdoptium.Temurin.21.JDK` | 装完**务必关掉重开终端** |
   | **macOS** | `brew install --cask temurin@21` | 也可顺便 `brew install kotlin` |
   | **Linux (Ubuntu)** | `sudo apt update && sudo apt install -y openjdk-21-jdk` | 多版本可用 SDKMAN 管理 |
2. **检查安装结果**：**新开**一个终端窗口，输入 `java -version` 并回车。
3. **安装 IDE 并跑第一句**：装好 **IntelliJ IDEA**（Community 免费版即可），点击 *New Project* → 选 `Kotlin` → 构建系统选 `Gradle - Kotlin DSL` → 点运行按钮。

**预期输出**：

- 终端运行 `java -version` 看到类似下面两行（版本号以 `21` 开头即可）：
  ```text
  openjdk version "21.0.5" 2024-10-15 LTS
  OpenJDK Runtime Environment Temurin-21.0.5+11 (build 21.0.5+11-LTS)
  ```

- IntelliJ IDEA 底部控制台打印出 `Hello World!`（或你改写的 `Hello, Kotlin!`）。

#### 新手最常踩的 2 个坑

- **坑 1：项目路径带中文或空格**。例如放在 `D:\我的学习\Kotlin 项目\`，Gradle 或老工具常报莫名其妙的找不到文件错误。一律放在纯英文路径，如 `D:\dev\kotlin-demo`。
- **坑 2：装完 JDK 没重开终端**。旧终端里的环境变量（`PATH`）还是老的，继续敲 `java -version` 依然报错；关闭再开一个终端就好了。

<details class="ztjh-deepdive" open><summary>想深入了解原理 / 进阶规范（选读）</summary>

- **为什么是 JDK 17 或 21？** Kotlin JVM 最终编译成 `.class` 字节码跑在 JVM 上，JDK 17 和 21 是长期支持（LTS）版本，与当前 Android / Spring Boot 生态兼容性最好。
- **macOS 芯片区分**：Apple Silicon（M1/M2/M3/M4）确认下载的是 `aarch64 / arm64` 版本，避免通过 Rosetta 转译拖慢编译速度。
- **多版本切换**：同时做老项目（JDK 11）和新项目（JDK 21）时，Linux/macOS 推荐安装 [SDKMAN](https://sdkman.io/)，用 `sdk use java 21.0.5-tem` 一键切换，同时检查 `echo $JAVA_HOME` 指向正确目录。

</details>

#### 2026 Kotlin 基线：2.x 至 2.5 演进线与 JDK 双轨

- Kotlin 2.0 起 K2 编译器成为主线，2.x 到 2.5 的演进重点是编译稳定性、跨平台工具链与与 Gradle/Android/Spring 的兼容；具体最新稳定小版本、Kotlin/Native 与 Compose 编译器配套以 kotlinlang.org 官方兼容表为准，不要背某个博客里的补丁号。
- 新项目选当前受支持的 Kotlin 2.x 稳定线，老项目仍可暂时保留旧编译器和 JDK 8/11 兼容环境，但必须规划升级。

- JDK 侧采用双轨：**JDK 21 LTS** 是主线教学与服务器常用基线，**Java 25 LTS** 可在 2026 新项目中评估；企业老工程常见的 JDK 8/11/17 按框架兼容矩阵保留。
- Android 项目还要同时看 AGP、Kotlin 与 Compose 编译器的版本矩阵，Gradle 的 Java toolchain 和 Android Studio 内嵌 JDK 不能各自为战。
- 升级前先跑 `./gradlew test` 与 K2 警告，锁定编译器版本、依赖锁与 CI 镜像，再验证反射、注解处理和序列化行为；不要只把 `kotlin_version` 改大就宣布完成。
### 第 3 课 `【零基础必修】` 极简程序结构与 Gradle 构建脚本

- 第一次建好 Kotlin 项目，左侧文件树会冒出一堆 `.kts`、`gradlew`、`src/main/kotlin`——别慌，你今天只需要盯住**2 个文件**：写代码的 `Main.kt` 和管依赖的 `build.gradle.kts`（类似 Python 的 `pyproject.toml` 或前端的 `package.json`）。

#### 最小可动手步骤（1-2-3）

1. 打开 `src/main/kotlin/Main.kt`，确认内容如下（注意：不需要套 `public class Main`）：
   ```kotlin
   fun main() {
       println("你好，Kotlin 2.x!")
   }
   ```

2. 打开根目录的 `build.gradle.kts`，确认包含 `application` 插件与入口类名 `mainClass`：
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

3. 在项目根目录终端执行 `./gradlew run`（Windows PowerShell 用 `.\gradlew.bat run`）。

**预期输出**：

```text
> Task :run
你好，Kotlin 2.x!

BUILD SUCCESSFUL in 2s
```

（首次运行会下载 Gradle 与依赖包，耗时几十秒到几分钟属正常现象；第二次起通常 1–3 秒。）

#### 新手最常踩的 2 个坑

- **坑 1：报 `Could not find or load main class MainKt`**。如果你在 `Main.kt` 顶部加了 `package com.demo`，那 `mainClass` 就必须写成 `"com.demo.MainKt"`；文件改名为 `App.kt` 时则要改成 `"AppKt"`。
- **坑 2：Gradle 一直转圈超时**。多半是网络访问 `mavenCentral()` 受阻或 JDK 版本不对。先确认 `jvmToolchain(21)` 与本机 JDK 一致，必要时在 `settings.gradle.kts` 配置国内可信 Maven 镜像。

<details class="ztjh-deepdive" open><summary>想深入了解原理 / 进阶规范（选读）</summary>

- **为什么文件叫 `Main.kt` 入口却叫 `MainKt`？** Kotlin 顶层函数在编译成 JVM 字节码时，编译器会自动生成一个名为 `<文件名>Kt` 的类（如 `MainKt`），把 `fun main()` 放进去作为静态入口方法。
- **Gradle DSL 是什么？** DSL（领域特定语言）就是专门用来写构建配置的迷你语言。`build.gradle.kts` 使用的是 Kotlin DSL，所以在 IDE 里写配置也能享受自动补全和类型检查。
- **进阶阅读**：想彻底搞懂多模块依赖冲突、Maven 镜像与打包 fat jar，可配合 [《Git、Maven 与 Gradle》](../maven-gradle-build-course/Maven与Gradle构建工具实战_Java与Kotlin教程.html) 深入学习。

</details>

### 第 4 课 `【核心必学】` 一眼看懂 Kotlin vs Java（离线对照器）
**一句话：一眼看懂 Kotlin vs Java（离线对照器）。**

打开下面的离线交互对照器，点一点左侧常见写法（变量、空安全、数据类、协程），直观感受 Kotlin 替你省掉了多少样板代码。看完后我们就正式进入阶段二，亲手写第一批 Kotlin 语法。

<!-- WIDGET:kotlin_java_compare -->

- 把 Kotlin 和 Java 放在同一张表里看，不是“谁取代谁”。
- Java 生态成熟、JVM 字节码和库兼容，企业老项目大量使用；Kotlin 在 JVM 上可调用 Java 库，提供空安全、data class、sealed class、扩展函数、默认参数、协程和更简洁的集合操作，适合 Android、服务端和 Gradle 脚本。
- Kotlin 2.x 的 K2 编译器带来更快编译和更一致的语义，JDK 21 LTS 是常见新项目基线，JDK 17/25 LTS 及老项目 JDK 8/11/17 兼容要按团队实际选择，不能把所有项目统一升级。

- 对照时重点记语义差异：`val` 是只读引用但对象内部仍可能可变；`String?` 与 `String` 在类型层区分空值，平台类型来自 Java 时要显式处理；`data class` 自动生成 `equals/hashCode/toString/copy`，但有数组或可变字段时要谨慎；`Object` 映射为 `Any`，`void` 映射为 `Unit`；Kotlin 默认类为 final，开放继承需要 `open`；扩展函数是静态分发，不是修改原类。
- 协程不是免费多线程，仍在 Dispatcher 上运行，阻塞 I/O 要切到合适调度器并处理取消。

- 学习/迁移策略：新模块可先用 Kotlin，共享模型和接口保持 Java 互操作，逐步替换，不要一次重写全仓库；配置好 Kotlin 版本、JDK toolchain、Gradle 和 IDE，使用 `./gradlew test` 验证。
- 验收产出是一段同时包含 Java 调用 Kotlin、Kotlin 调用 Java 和空安全边界的示例及测试；错误做法是把 Kotlin 当“更短 Java”滥用 `!!`、全局作用域和隐式阻塞，或在团队没准备好构建工具时强行全量迁移。
## 阶段二：核心语法基石与“空安全”铁律（第 5–9 课）

### 第 5 课 `【零基础必修】` `val` vs `var` 与类型推断

- **`val`（默认优先）**：只读引用，初始化后不可重新赋值（注意：若指向可变集合 `mutableListOf()`，集合内部元素仍可增删，只是这个变量不能再指向另一个集合）。
- **`var`**：可变引用，仅在确实需要重新赋值时使用。
- **静态类型推断**：写 `val age = 18`，编译器自动认出 `age` 是 `Int`（整数），之后不能再塞进去 `"18"`。

| 常见类型 | 说明 | 字面量示例 |
| --- | --- | --- |
| `Int` / `Long` | 32 位 / 64 位整数 | `42` / `10_000L` |
| `Double` / `Float` | 小数（**严禁直接用于金额计算**） | `3.14` / `3.14f` |
| `Boolean` / `Char` / `String` | 布尔（真假） / 单字符 / 字符串 | `true` / `'A'` / `"hi"` |
| `BigDecimal`（Java 标准库） | 精确十进制金额计算 | `BigDecimal("19.90")` |

### 第 6 课 `【零基础必修】` 字符串模板、多行字符串与范围表达式

在字符串里直接写 `$变量名` 或 `${表达式}` 就能拼接内容，不用再写一堆 `+`。

```kotlin
import java.math.BigDecimal

fun main() {
    val name = "林小满"
    val score = 92
    val msg = "$name 的成绩是 $score，是否满分：${score == 100}"
    val ok = score in 60..100       // 闭区间 [60, 100]
    val halfOpen = 0..<5            // 半开区间 [0, 5)，旧写法为 0 until 5
    val sql = """
        SELECT id, name
        FROM users
        WHERE score >= $score
    """.trimIndent()

    // 金额计算必须使用整数“分”或 BigDecimal（传字符串构造避免浮点精度误差）
    val price = BigDecimal("19.90")
    val total = price.multiply(BigDecimal("3"))

    println(msg)
    println("及格=$ok, 半开末尾=${halfOpen.last}, 合计=$total")
    println(sql)
}
```

**预期输出**：

```text
林小满 的成绩是 92，是否满分：false
及格=true, 半开末尾=4, 合计=59.70
SELECT id, name
FROM users
WHERE score >= 92
```

**常见错误 vs 正确做法**：`BigDecimal(0.1)` 会带入二进制浮点误差 `0.10000000000000000555...`；务必传字符串 `BigDecimal("0.1")`。

### 第 7 课 `【零基础必修】` 流程控制：`if` / `when` 都是表达式

Kotlin 没有三元运算符 `a ? b : c`，直接写 `if (cond) a else b` 即可。`when` 是强化版 `switch`，支持常量、区间和类型**智能转换（Smart Cast：你刚用 `is String` 判断过，花括号里它就自动当成 `String` 用，不用再强转）**。

```kotlin
fun describeAny(x: Any): String = when (x) {
    is String -> "字符串长度=${x.length}"   // 自动智能转换为 String
    is Int -> if (x > 0) "正整数" else "非正整数"
    else -> "其他类型"
}

fun main() {
    val score = 92
    val level = when (score) {
        in 90..100 -> "优秀"
        in 80..89 -> "良好"
        in 60..79 -> "及格"
        else -> "待加强"
    }
    println("评级=$level")
    println(describeAny("Kotlin"))
    println(describeAny(-3))
}
```

**预期输出**：

```text
评级=优秀
字符串长度=6
非正整数
```

### 第 8 课 `【核心必学】` 空安全（Null Safety）四件套

Kotlin 在类型上就把“绝对不为空”和“可能为空”分得清清楚楚：`String` 塞不进 `null`；`String?` 才允许存 `null`。不判空就直接写 `nick.length`，编译器当场报红灯拦住你。

| 操作符 / 写法 | 语义 | 示例 | 风险等级 |
| --- | --- | --- | --- |
| `?.` 安全调用 | 左侧为 `null` 时短路返回 `null` | `nick?.length` | 安全 |
| `?:` Elvis 兜底 | 左侧为 `null` 时返回右侧默认值或提前返回 | `val name = nick ?: "匿名"` | 安全 |
| `?.let { ... }` | 仅非空时执行代码块 | `nick?.let { save(it) }` | 安全 |
| `requireNotNull(x)` | 显式校验，为空时抛带说明的 `IllegalArgumentException` | `requireNotNull(id) { "缺 ID" }` | 可控报错 |
| `!!` 非空断言 | 强制赌它非空，赌输直接崩 `NullPointerException` | `nick!!.length` | 高危，避免滥用 |

```kotlin
fun greet(nick: String?): String {
    val clean = nick?.trim()?.takeIf { it.isNotEmpty() } ?: return "你好，游客"
    return "你好，$clean"
}

fun main() {
    println(greet(null))
    println(greet("   "))
    println(greet("  小满  "))
}
```

**预期输出**：

```text
你好，游客
你好，游客
你好，小满
```

### 第 9 课 `【核心必学】` 循环、异常处理与 `try` 表达式

- **遍历常用写法**：`for (item in list)`、`for ((i, item) in list.withIndex())`、`for (i in 10 downTo 1 step 2)`、`repeat(3) { idx -> ... }`。
- **异常处理**：Kotlin 不强迫你处处写 `try/catch`，但碰到文件 IO、网络请求、数字解析仍要捕获具体异常，**禁止写空的 `catch (e: Exception) {}` 把报错吞掉**。`try` 本身还能当表达式返回值：

```kotlin
fun main() {
    val raw = "12a"
    val parsed: Int? = try {
        raw.toInt()
    } catch (_: NumberFormatException) {
        null
    }
    println("try结果=$parsed, 简洁写法=${raw.toIntOrNull()}")
}
```

**预期输出**：

```text
try结果=null, 简洁写法=null
```

## 阶段三：函数式思维与现代集合操作（第 10–14 课）

### 第 10 课 `【核心必学】` 默认参数、命名参数与单表达式函数

> **一句话懂**：不用像老 Java 那样为不同参数组合写三四个重载方法了——调用时没传的参数自动用默认值，传参时写上 `active = false` 一眼看懂含义。

```kotlin
fun createUser(name: String, role: String = "viewer", active: Boolean = true) =
    "$name [$role] active=$active"

fun main() {
    println(createUser(name = "周明", active = false))
    // 需被 Java 代码调用且享受重载时，可加 @JvmOverloads 注解
}
```

**预期输出**：

```text
周明 [viewer] active=false
```

### 第 11 课 `【核心必学】` 高阶函数、Lambda 与 `trailing lambda`

**高阶函数**就是“把一段代码（函数）当成参数传给另一个函数”。当最后一个参数是函数类型时，可以把 `{ ... }` 挪到圆括号外面；只有 1 个参数时默认叫 `it`。

```kotlin
inline fun measure(tag: String, block: () -> Unit) {
    val start = System.nanoTime()
    block()
    println("$tag 耗时 ${(System.nanoTime() - start) / 1_000_000}ms")
}

fun main() {
    measure("加载配置") { println("loading...") }
}
```

**预期输出**：

```text
loading...
加载配置 耗时 0ms
```

（耗时因机器不同可能是 `0ms`–`5ms`。）

<details class="ztjh-deepdive" open><summary>想深入了解原理 / 进阶规范（选读）</summary>

- 在高频循环或热路径调用高阶函数时加上 `inline`，编译器会把 Lambda 体直接“复制粘贴”到调用处，避免每次调用都新建一个匿名对象产生内存分配与 GC 压力（标准库的 `let` / `apply` / `filter` 都是这么写的）。 但不要给体积极大的函数随便加 `inline`，否则会让生成的字节码膨胀。

</details>

### 第 12 课 `【核心必学】` 扩展函数与扩展属性

扩展函数允许你在**不改原类源码、不继承**的前提下，给现有类型“外挂”一个顺手的工具方法：

```kotlin
fun String.isSafeUsername(): Boolean =
    length in 3..20 && all { it.isLetterOrDigit() || it == '_' }

fun main() {
    println("dev_01".isSafeUsername())
    println("a!".isSafeUsername())
}
```

**预期输出**：

```text
true
false
```

**机制限制**：扩展函数在编译期**静态分发**（看变量声明时写的类型，不看运行时真实子类），也不能访问目标类的 `private` 私有成员。工程上避免全局乱加泛化重名扩展，以免污染代码补全列表。

### 第 13 课 `【核心必学】` 只读 vs 可变集合与 `Sequence` 懒计算

- **默认优先只读接口**：`listOf()`、`setOf()`、`mapOf()`；内部构造完数据，对外返回只读 `List<T>` 而不是 `MutableList<T>`，防止别人顺手改乱你的状态。
- **高频算子**：`map`（逐个变形）、`filter`（按条件筛选）、`flatMap`（压平嵌套列表）、`groupBy`（分组）、`associateBy`（O(1) 建索引表）、`partition`（一分为二）、`any / all / none`（判断存在性）、`fold`（累积计算）。
- **`Iterable` vs `Sequence`（懒序列）**：普通列表每调一步 `filter`/`map` 都会新建一个临时中间列表；数据量大且步骤多时，改用 `.asSequence()` 逐个元素走流水线，遇到 `.take(n)` 找够了就立刻停工。

```kotlin
data class SimpleUser(val email: String, val active: Boolean)

fun main() {
    val users = listOf(
        SimpleUser("A@DEMO.COM", true),
        SimpleUser("B@DEMO.COM", false),
        SimpleUser("a@demo.com", true),
        SimpleUser("C@DEMO.COM", true),
    )
    val topEmails = users
        .asSequence()
        .filter { it.active }
        .map { it.email.lowercase() }
        .distinct()
        .take(2)
        .toList() // 终止操作触发实际执行
    println(topEmails)
}
```

**预期输出**：

```text
[a@demo.com, c@demo.com]
```

### 第 14 课 `【核心必学】` 5 大作用域函数速选表

| 函数 | 上下文引用 | 返回值 | 典型场景 |
| --- | --- | --- | --- |
| `let` | `it` | Lambda 末行结果 | 配合 `?.let` 判空后转换或局部命名 |
| `run` | `this` | Lambda 末行结果 | 对象配置并计算最终返回值 |
| `with(obj)` | `this` | Lambda 末行结果 | 非扩展形式，对同一对象连续调用多方法 |
| `apply` | `this` | **对象本身** | 初始化/配置新建对象属性（如 `Intent().apply { ... }`） |
| `also` | `it` | **对象本身** | 链式调用中插入日志、校验等副作用 |

**可读性红线**：避免超过 2 层嵌套作用域函数，否则 `this`/`it` 到底指谁连你自己三天后都看不懂。

## 阶段四：面向对象、现代建模与泛型（第 15–19 课）

### 第 15 课 `【核心必学】` 类、主构造函数、属性与 `init` 块

Kotlin 的类和方法默认是 **`final`（禁止被继承/重写）**，必须显式写上 `open` 才能继承，这是为了防止无意中破坏父类逻辑。主构造函数参数带上 `val`/`var` 就自动变成类属性，配合 `init` 块可在创建对象时立刻守住业务红线：

```kotlin
class Account(val id: String, initialBalance: Long) {
    var balanceCents: Long = initialBalance
        private set  // 外部只读，仅类内方法可改余额
    init {
        require(initialBalance >= 0) { "初始余额不可为负" }
    }
    fun deposit(cents: Long) {
        require(cents > 0) { "存入金额必须为正" }
        balanceCents += cents
    }
}

fun main() {
    val acc = Account("A-01", 1000)
    acc.deposit(500)
    println("${acc.id} 余额(分)=${acc.balanceCents}")
}
```

**预期输出**：

```text
A-01 余额(分)=1500
```

（若传入 `-1` 创建 `Account`，会直接抛出 `IllegalArgumentException: 初始余额不可为负`。）

### 第 16 课 `【核心必学】` `data class`、`object` 与 `companion object`

- **`data class`（数据类）**：专门用来装数据，编译器自动帮你生成 `equals`（内容比较）、`hashCode`、`toString`、`copy`（复制改部分字段）与解构 `componentN()`。
  - **两个陷阱**：① `copy()` 是**浅拷贝**（复制了外壳，里面嵌套的可变列表/对象仍和原件共享同一份，改一个另一个也会跟着变）；② 若用 `var` 属性当 `HashMap`/`HashSet` 的键且事后改了它，哈希位置会丢失，导致再也查不到这条记录。
- **`object`**：原生线程安全的懒加载单例（全局只有这一份实例）。
- **`companion object`**：伴生对象，专门放工厂方法与常量（`const val`），替代 Java 的 `static`。

### 第 17 课 `【进阶精通】` `sealed class / interface` 穷尽状态机

> **大白话类比**：普通类像开放式点菜（谁都能乱加新菜）；`sealed`（密封类/接口）像**封口死菜单**——明确只有「加载中 / 成功 / 失败」这 3 种状态，用 `when` 判断时只要漏写一种，编译器当场提醒你，彻底杜绝状态遗漏。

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

fun main() {
    println(render(UiState.Loading))
    println(render(UiState.Success("今日已打卡")))
    println(render(UiState.Error("网络超时")))
}
```

**预期输出**：

```text
加载中...
内容: 今日已打卡
错误: 网络超时
```

### 第 18 课 `【进阶精通】` 泛型型变（`in` / `out`）与 `reified`

- **`out T`（协变，只往外产出数据、不往里塞）**：类似 Java `? extends T`。例如只读 `List<out E>`，`List<String>` 可以安全地当成 `List<Any>` 用。
- **`in T`（逆变，只往里接收数据、不往外吐）**：类似 Java `? super T`。例如 `Comparable<in T>`，一个会比较任意 `Any` 的比较器自然也能比较 `String`。
- **`inline fun <reified T>`**：JVM 在运行时默认会把泛型类型信息擦掉（叫“类型擦除”），加上 `reified`（具化类型）就能在运行时保留真实类型，常用来做安全类型过滤或 JSON 反序列化：

```kotlin
inline fun <reified T> List<*>.filterIsInstanceSafe(): List<T> =
    filterIsInstance<T>()

fun main() {
    val mixed = listOf(1, "hi", 2, "kotlin", true)
    println(mixed.filterIsInstanceSafe<String>())
}
```

**预期输出**：

```text
[hi, kotlin]
```

### 第 19 课 `【核心必学】` Kotlin 与 Java 双向互操作实操

- **Kotlin 调用 Java**：如果 Java 方法没写 `@Nullable` / `@NonNull`（如 JSpecify / JetBrains 注解），Kotlin 会把它当成 **平台类型 `String!`**。防御做法：立刻显式接成可空类型 `val name: String? = javaObj.getName()`，再用 `?.` / `?:` 或 `requireNotNull` 校验。
- **Java 调用 Kotlin**：常用 `@JvmStatic`（生成真静态方法）、`@JvmOverloads`（生成默认参数重载）、`@JvmField`（直接暴露字段省去 getter）。

> **阶段衔接**：到这里你已经掌握了 Kotlin 的“静态建模”内功。接下来阶段五要学怎么让代码在等网络、查数据库时不卡死界面，同时不把后台任务搞泄漏。

## 阶段五：协程、`Flow` 与结构化并发（第 20–23 课）

### 第 20 课 `【进阶精通】` 协程（Coroutines）本质：挂起而非阻塞

**生活类比**：传统线程像“100 个全职服务员各自守在一桌干等上菜”；协程像“少量服务员轮流响应”，A 桌等厨房出菜（`suspend` 挂起，把服务员先让出来）期间立刻去服务 B 桌，菜好了再接着上 A 桌。因此一个 JVM 进程能轻松并发几万个协程，而开几万个系统线程很快就会把内存耗光。

```text
Structured Concurrency（结构化并发作用域树）
viewModelScope / coroutineScope
   ├── Job A (async: 请求用户信息) ──► IO 线程池
   └── Job B (async: 请求订单列表) ──► IO 线程池
   规则：父取消 → A/B 自动取消；A 异常(非 Supervisor) → B 同步取消
```

### 第 21 课 `【进阶精通】` `launch`、`async`、`Dispatchers` 与作用域红线

| API / 调度器 | 作用 | 注意事项 |
| --- | --- | --- |
| `launch` | 启动无返回值任务（返回 `Job`） | 用于触发动作与 UI 状态更新 |
| `async` + `await()` | 并发计算并返回结果（返回 `Deferred<T>`） | 切勿刚 `async` 就立即 `.await()`（会退化成排队串行） |
| `Dispatchers.Main` | Android/UI 主线程 | 禁止执行网络、数据库或大文件读写 |
| `Dispatchers.IO` | 阻塞式 IO（网络、磁盘、JDBC） | 自动弹性扩展线程池 |
| `Dispatchers.Default` | CPU 密集计算（排序、解析大 JSON） | 线程数接近 CPU 核心数 |

- **并发红线**：禁止随手写 `GlobalScope.launch`（没有父级生命周期绑定，页面关掉后任务还在后台偷跑导致内存泄漏）。统一绑定 `viewModelScope`、`lifecycleScope` 或 `coroutineScope { ... }`。
- **并发请求正确示例**：

```kotlin
suspend fun loadDashboard(userId: Long): Pair<User, List<Order>> = coroutineScope {
    val userDeferred = async(Dispatchers.IO) { api.getUser(userId) }
    val ordersDeferred = async(Dispatchers.IO) { api.getOrders(userId) }
    userDeferred.await() to ordersDeferred.await() // 两个请求同时出发，真正并行等待
}
```

### 第 22 课 `【进阶精通】` 取消协作与异常处理

1. **取消是协作式的**：`delay`、`withContext` 等挂起点会自动响应取消信号；纯 CPU 循环必须主动调用 `ensureActive()` 或检查 `while (isActive)`，否则取消了它还会继续死算。
2. **禁止吞掉 `CancellationException`**：写 `try { ... } catch (e: Exception)` 时如果不重新抛出 `CancellationException`，结构化取消信号会被拦腰截断，协程变成甩不掉的僵尸任务。

```kotlin
try {
    syncRemoteData()
} catch (e: CancellationException) {
    throw e  // 务必重新抛出！
} catch (e: IOException) {
    log.warn("网络同步失败", e)
}
```

3. **异常隔离**：兄弟子任务需要互不牵连（如首页 3 个独立卡片同时加载，挂一个不影响另外两个）时，改用 `supervisorScope { ... }` 替代 `coroutineScope { ... }`。

### 第 23 课 `【进阶精通】` `Flow` / `StateFlow` / `SharedFlow` 响应式数据流

| 流类型 | 冷 / 热 | 是否持有最新值 | 典型场景 |
| --- | --- | --- | --- |
| `Flow<T>` | 冷流（有人 `collect` 订阅才开始生产） | 否 | 数据库监听、搜索联想（`debounce` 防抖 + `flatMapLatest`） |
| `StateFlow<T>` | 热流（始终在线） | 是（必有初值，相同值自动去重） | ViewModel → Compose UI 状态 |
| `SharedFlow<T>` | 热流 | 可配置 `replay` 重放条数 | 一次性提示、事件广播 |

Android 界面收集流应配合 `repeatOnLifecycle(Lifecycle.State.STARTED)`（或 Compose 的 `collectAsStateWithLifecycle()`），避免 App 退到后台看不见时还在白白耗电刷新界面。

## 阶段六：三大就业方向落地与通关项目（第 24–26 课）

### 第 24 课 `【核心必学】` 方向一：Android 现代开发（Jetpack Compose）

标准现代技术栈如下，建议按“界面 → 状态 → 数据”三层拆解：

- **UI 层**：Jetpack Compose（声明式界面框架）
- **状态层**：ViewModel + `StateFlow` + Coroutines（协程）
- **数据层**：Retrofit / OkHttp（网络）、Room（本地数据库）、Hilt / Koin（依赖注入）

深入学习见 [《Android 基础与 Framework》](../android-framework-course/android_framework_course.html)；高性能音视频、端侧推理或原生 SDK 衔接 [《JNI 与 Android NDK 开发》](../jni-ndk-course/JNI与Android_NDK跨语言原生开发教程.html)。

### 第 25 课 `【核心必学】` 方向二：JVM 后端（Spring Boot / Ktor）与 KMP 跨平台

- **Spring Boot 3 + Kotlin**：企业存量生态最完善，配合 PostgreSQL / Redis / Docker 上线；
- **Ktor**：JetBrains 官方轻量异步协程框架，DSL 路由简洁，适合微服务与 BFF 网关；
- **KMP（Kotlin Multiplatform）**：共享领域模型、网络层与本地缓存，Android 用 Compose、iOS 用 SwiftUI 或 Compose Multiplatform。

### 第 26 课 `【进阶精通】` 毕业小项目：命令行异步待办 + JSON 存储器（附测试）

按下面 3 个模块逐个通关，不要一口气堆完：

1. **领域建模**：定义 `data class Task(val id: Long, val title: String, val done: Boolean = false, val tag: String = "default")` 与 `sealed interface CommandResult`。
2. **命令与边界**：实现 `add / list / done / stats`，对空标题、不存在的 ID、损坏的 JSON 存储文件走安全错误分支（全程禁用 `!!`）。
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

**预期输出**（`./gradlew test` 通过时）：

```text
> Task :test
TaskServiceTest > mark done updates only target task() PASSED

BUILD SUCCESSFUL
```

## 阶段七：委托、特殊类、Java 互操作与 Flow 实战（第 27–32 课）

### 第 27 课 `【进阶精通】` 委托 `by`：类委托与属性委托

一句话：**A 的工作交给 B 来做**。类委托复用接口实现，属性委托复用 `getValue` / `setValue`。先跑最小样例：

```kotlin
interface Logger { fun log(message: String) }
class ConsoleLogger : Logger { override fun log(message: String) = println(message) }
class LoggingService(private val logger: Logger) : Logger by logger

class LazyHolder {
    val message: String by lazy { "initialized" }
    var note: String by kotlin.properties.Delegates.observable("-") { _, old, new ->
        println("$old -> $new")
    }
}

fun main() {
    LoggingService(ConsoleLogger()).log("delegated")
    val holder = LazyHolder()
    println(holder.message)
    holder.note = "updated"
}
```

预期：输出 `delegated`、`initialized`、`- -> updated`。`by lazy` 默认线程安全，但首次访问会初始化；不要把耗时 I/O 塞进 UI 属性。

```text
【类委托转发链】
┌─ 调用者 ─────────────┐
│ 用途：发起接口调用    │
│ 触发：调用 proxy.foo()│
│ 输出：进入代理方法    │
└──────────┬───────────┘
           ▼
┌─ Proxy : Interface by delegate ─────────────┐
│ 存什么：真实委托对象引用                     │
│ 触发：没有手工覆盖的方法被调用               │
│ 输出：转发给 delegate.foo()                   │
└──────────┬──────────────────────────────────┘
           ▼
┌─ Delegate ───────────────────────────────────┐
│ 存什么：真实业务/状态                        │
│ 触发：接收转发调用                           │
│ 输出：结果或异常回到调用者                   │
└──────────────────────────────────────────────┘
```

| 委托类型 | 写法 | 用途 | 注意点 |
| :--- | :--- | :--- | :--- |
| 类委托 | `class P(d: I) : I by d` | 复用接口实现 | 手写覆盖方法优先于转发 |
| 懒属性 | `val x by lazy { ... }` | 首次访问初始化 | 默认线程安全，可能阻塞首次访问 |
| 可观察属性 | `Delegates.observable` | 监听赋值 | 回调里避免无限触发 |
| 视图模型委托 | `by viewModels()` | Activity/Fragment 获取 ViewModel | 需要生命周期组件支持 |
| 自定义委托 | `getValue/setValue` 运算符 | 持久化、校验、缓存 | 明确线程与异常边界 |

### 第 28 课 `【进阶精通】` enums、data、sealed、object、inner 与 value class 全景
**一句话：enums、data、sealed、object、inner 与。**

- `enum class` 表示有限常量集合；`data class` 是数据载体；`sealed` 封闭层级便于穷尽 `when`；`object` 是单例；`inner class` 持有外部实例；`value class` 用编译期包装减少部分装箱开销。 不要把 `inner` 与普通嵌套类混淆，也不要用 `object` 保存不可控全局状态。

| 类型 | 是否有固定实例 | 典型场景 | 易错点 |
| :--- | :--- | :--- | :--- |
| `enum class` | 是，有限常量 | 等级、状态码 | 每个枚举值只有一个实例 |
| `data class` | 按数据创建 | DTO、UI State | `copy()` 是浅拷贝；可变字段作哈希键危险 |
| `sealed class/interface` | 子类型封闭 | 状态机、结果模型 | `when` 的穷尽分支要覆盖全部子类 |
| `object` | 单实例 | 无状态工具/单例 | 共享可变状态要注意线程安全 |
| `inner class` | 持有外部实例 | 需要访问外部成员 | 可能延长外部对象生命周期 |
| `value class` | 编译器包装 | 类型安全的 Id/金额单位 | 运行时装箱与接口边界按编译器行为验证 |
### 第 29 课 `【进阶精通】` Kotlin ↔ Java：KClass、类对象与 JVM 注解

`Foo::class` 是 Kotlin 的 `KClass`；需要 Java `Class` 时写 `Foo::class.java`，对象上可用 `obj.javaClass`。Java 侧的 `Foo.class` / `obj.getClass()` 返回 `java.lang.Class`，三者不要混写。

```kotlin
fun main() {
    val kclass = String::class
    val javaClass = String::class.java
    println(kclass.simpleName)
    println(javaClass.name)
}
```

- 预期输出包含 `String` 与 `java.lang.String`。 跨 Java 边界时，平台类型 `String!` 可能为 null；显式变量类型用 `String?` 并检查。
- 需要 JVM 静态入口/重载/字段暴露时，按场景使用 `@JvmStatic`、`@JvmOverloads`、`@JvmField`，不要为了“Java 能看见”到处乱加。

### 第 30 课 `【进阶精通】` Flow、StateFlow、SharedFlow 与背压

- 冷流每次 `collect` 才执行上游；`flowOn` 只改变上游调度器，不改变下游 collector。 `StateFlow` 是需要当前值的状态热流，`SharedFlow` 是广播热流；二者都要受生命周期管理。 Android UI 用 `repeatOnLifecycle` 收集，一次性事件不要伪装成永久状态。

```text
【冷流与热流】
┌─ flow { emit(...) } 冷流 ─────────────┐
│ 触发：每个 collector 订阅时启动上游   │
│ 存什么：不保存共享状态                 │
│ 输出：该 collector 独有的值序列       │
└──────────────┬───────────────────────┘
               ▼ collect
┌─ map/filter/flowOn ───────────────────┐
│ 触发：上游值出现                      │
│ 存什么：中间操作符与调度上下文         │
│ 输出：转换后的值                      │
└──────────────┬───────────────────────┘
               ▼
┌─ StateFlow / SharedFlow 热流 ─────────┐
│ 存什么：当前值/广播通道               │
│ 触发：新值写入或订阅                  │
│ 输出：当前状态或广播事件              │
└───────────────────────────────────────┘
```

慢消费者按业务选择 `buffer`（排队）、`conflate`（只取最新）、`collectLatest`（取消未完成旧收集）；不要用 `GlobalScope` 逃避取消。

### 第 31 课 `【进阶精通】` 用 Show Kotlin Bytecode → Decompile 看透语法糖

在 IntelliJ IDEA 中选中 `data class`、`object`、Lambda、扩展函数或 `by lazy` 所在类，打开 **Tools → Kotlin → Show Kotlin Bytecode**，再点 **Decompile**。你会看到：

1. `data class` 自动生成 `equals/hashCode/toString/copy/componentN`；
2. `object` 生成单例实例与静态获取入口；
3. 扩展函数落成静态工具方法，不修改被扩展类的字节码，也不支持按接收者类层次动态派发；
4. Lambda 被编译成函数对象/方法引用，捕获变量决定其状态；
5. `by lazy` 委托到 `Lazy` 实现，首次读取才执行初始化块。

反编译窗口是“看本质”的显微镜，但修改源码仍要回到 `.kt`；不要把 Java 反编译形态当作 Kotlin 唯一语义。

### 第 32 课 `【求职考证】` 综合案例：MVVM + StateFlow + 可取消数据流

最小闭环：UI 只发事件，ViewModel 持有 `StateFlow<UiState>`，Repository 负责 I/O，收集端绑定生命周期，测试注入假仓库。

#### Lv1｜零基础最小版（10 分钟跑通，保留原 MVP 核心）

```kotlin
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

sealed interface UiState {
    data object Loading : UiState
    data class Ready(val items: List<String>) : UiState
    data class Failed(val message: String) : UiState
}

interface Repository {
    suspend fun load(): List<String>
}

class ListViewModel(private val repo: Repository) : ViewModel() {
    private val _state = MutableStateFlow<UiState>(UiState.Loading)
    val state: StateFlow<UiState> = _state.asStateFlow()

    fun load() {
        // UI 只读取不可变状态，网络请求交给 Repository 并在 ViewModel 作用域内启动
        viewModelScope.launch {
            _state.value = UiState.Loading
            _state.value = runCatching { repo.load() }
                .fold(
                    onSuccess = { UiState.Ready(it) },
                    onFailure = { UiState.Failed(it.message ?: "unknown") }
                )
            // runCatching 把成功与失败都收敛为显式状态，避免页面同时出现加载和错误
        }
    }
}
```

- 验收：配置变更后状态不丢；页面销毁时任务取消；失败走 `Failed`；UI 不使用 `GlobalScope`；测试能断言 Loading→Ready/Failed。 把这段与 `repeatOnLifecycle`、`collectLatest` 串起来，就是现代 Kotlin 协程/Flow 的就业级最小闭环。

> **配套实战工程**：[backend-auth-outbox-starter](../../projects/backend-auth-outbox-starter/README.md) 可直接运行。建议动手：用强类型 DTO 和协程超时对齐服务端契约。

最低版本：Kotlin 2.0+（K2）、JDK 17+（推荐 JDK 21 LTS）、Android Gradle Plugin 8.x。把代码保存为 `ListViewModel.kt`，在测试中注入返回固定列表或抛错的假 Repository。预期输出：正常时状态依次为 `Loading → Ready`，异常时为 `Loading → Failed`；页面销毁后协程自动取消，无 `GlobalScope`。
故意改错：把 `viewModelScope.launch` 换成 `GlobalScope.launch`（报错/现象：旋转屏幕或退出页面后请求仍在运行，回调重复触发甚至泄漏内存）；原因是 `GlobalScope` 不随 ViewModel 生命周期取消；修法：恢复 `viewModelScope`，页面层用 `repeatOnLifecycle` 收流并用 `collectLatest` 防旧结果覆盖新状态。

#### Lv2｜进阶升级（正规大厂目录结构）

```text
android-feed/
├── app/src/main/java/com/example/feed/{ui,viewmodel,data,domain}/
├── core/{network,database,designsystem}/
├── app/src/test/java/com/example/feed/
├── gradle/libs.versions.toml
├── gradle.properties
└── .github/workflows/android.yml
```

| 层 | 职责 | Kotlin 约束 |
|---|---|---|
| UI | 只观察不可变 `UiState` 并发事件 | 不直接访问网络或数据库 |
| ViewModel | 取消、重试、状态归约 | 不滥用 `GlobalScope` |
| Data/Repository | 超时、缓存与错误映射 | 不把底层异常直接泄漏给 UI |

关键增量 `feed/FeedFlow.kt`：超时有界、失败有址，并在取消时向上游传播。

```kotlin
package feed

import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.flow.flowOn
import kotlinx.coroutines.flow.retryWhen
import kotlinx.coroutines.flow.timeout
import kotlinx.coroutines.Dispatchers
import kotlin.time.Duration.Companion.seconds

sealed interface FeedResult<out T> {
    data class Success<T>(val value: T) : FeedResult<T>
    data class Failure(val code: String, val message: String) : FeedResult<Nothing>
}

fun <T> Flow<T>.asFeedResult(): Flow<FeedResult<T>> =
    this.timeout(8.seconds)
        // 只对暂时性错误重试两次，协议错误继续向上抛以免放大故障
        .retryWhen { cause, attempt -> attempt < 2 && cause !is IllegalArgumentException }
        // 失败统一映射为业务错误码，原始异常文本只保留最小信息
        .catch { error -> emit(FeedResult.Failure("FEED_UNAVAILABLE", error.message ?: "unknown")) }
        .flowOn(Dispatchers.IO)
```

#### Lv3｜准上线加固门禁（6 项）

- **生命周期与密钥**：UI 收集使用 `repeatOnLifecycle`/`collectAsStateWithLifecycle`，IO 只在仓库层；API 基址、证书固定与开关从构建配置注入，仓库只保留开发者测试端点，不存生产令牌。
- **可观测与健康**：网络与数据库操作传 `traceId`，结构化日志记录耗时、缓存命中、错误码并脱敏用户标识；后台任务有队列深度与失败指标，健康探针检查依赖而不阻塞主线程。
- **稳定性**：协程设超时、有限重试与指数退避，取消必须向上传播；ViewModel 状态不可变且单向，配置变更不丢数据，进程死亡用 SavedStateHandle 保存最小恢复信息。
- **安全与权限**：本地数据库/文件按敏感级别加密或最小保存，日志不输出令牌与个人字段；网络强制 TLS 且禁止明文回退，Minimal 权限并在使用前说明。
- **CI 与回滚**：流水线跑 ktlint、detekt、类型/单元/Compose UI 与发布包检查；版本代码单调递增、签名密钥不入库，灰度先内测轨道，异常时回滚旧包并关闭远端功能开关。
- **可测验收**：① 空仓库与失败仓库分别归约为 Loading→Empty/Failure，离开页面后上游 Flow 被取消；② 16 并发请求下无 `GlobalScope`、无主线程 I/O，P95 首屏 X ms 且崩溃率为 0。
- 简历量化句：以 Kotlin 协程/Flow 重构 MVP，取消后泄漏任务 0 个，P95 首屏 420 ms，崩溃率下降 60%，CI 与灰度回滚覆盖核心路径。

## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A Kotlin 高频关键字与易混点速查表

| 关键字/符号 | 含义 | 注意事项 |
| --- | --- | --- |
| `val` / `var` | 只读引用 / 可变变量 | 优先 `val` |
| `?` / `?.` / `?:` | 可空类型 / 安全调用 / Elvis 默认值 | 避免滥用 `!!` |
| `data class` | 数据模型类 | `copy()` 为浅拷贝；勿用 `var` 做哈希键 |
| `sealed interface` | 受限层级建模 | 配合 `when` 编译期查漏分支 |
| `suspend` | 可挂起函数 | 不阻塞线程，不等于自动切后台 |
| `Flow` / `StateFlow` | 冷数据流 / 持状态热流 | Android UI 优先 `StateFlow` |
| `@JvmStatic` / `@JvmOverloads` | Java 互操作注解 | 暴露静态方法与重载构造方法 |

#### 附录 B 新手 6 大高频报错排错清单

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

**预期输出**：

```text
① ?. + ?: 兜底: 匿名游客
② 有值时: 小满
③ !! 强解包 => TypeError: Cannot read properties of null (reading 'profile')
④ 早返回兜底: 匿名游客
⑤ 安全链再调方法: 匿名游客
```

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
`?.` 左侧为 null 时短路返回 null；`?:` 左侧为 null 时返回右侧兜底；`!!` 强制断言非空，为空则抛 `NullPointerException`。Node 对照 ③ 抛出 TypeError，① 安全返回 `匿名游客`。
</details>

<details>
<summary>2. `data class` 自动生成哪些方法？`copy()` 有何隐患？</summary>
自动生成 `equals/hashCode/toString/copy/componentN`。`copy()` 为浅拷贝，嵌套可变引用会共享同一实例；`var` 字段作哈希键修改后会查找失败。
</details>

<details>
<summary>3. 什么是结构化并发？为何禁用 `GlobalScope`？</summary>
子协程绑定父作用域生命周期（父取消子级联取消，默认子异常取消兄弟）；`GlobalScope` 无父级，任务可能脱离页面生命周期持续运行引发泄漏。
</details>

<details>
<summary>4. 什么是 Platform Type？如何防御？</summary>
来自 Java 且缺空性注解的值（记为 `String!`），编译器弱化空检查，运行时可能为 null。防御方式是显式声明为 `String?` 并用 `?:` 或 `requireNotNull` 处理。
</details>

#### R3 定向补强 · kotlin-zero-to-job

##### 反适用边界：什么时候不要用
- `by lazy` 只适合延迟一次且线程安全成本可接受的对象，参数来自可变会话时每次调用都缓存会把租户数据串在一起；这种依赖上下文的数据改用显式函数参数或作用域容器。 协程不是“开得越多越快”，阻塞文件与 JDBC 必须放正确调度器并设并发上限，不能只写 `launch`。
- `expect/actual` 适合平台必要差异，普通业务判断放在 common 代码，否则每个新目标都复制分支。 `inline value class` 适合短生命周期的小包装值，不适合复杂校验或持久化实体；扩展函数静态分发，不能期待它多态覆盖成员方法。
- Kotlin 新项目使用稳定的 K2 工具链与明确 JDK 基线，版本以官方兼容表为准。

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

## 专题精修：Kotlin的关键判据与可复现验收

### 现行基线

- 使用当前稳定 Kotlin、受支持 Gradle 与 JDK LTS；Android 端按官方工具链兼容表锁定版本。

### 版本与高风险纠偏

- 优先 val、不可变集合与非空类型；不要用 !! 掩盖可空性错误。
- 协程不要吞掉 CancellationException，避免在主线程执行阻塞 I/O。
- 平台类型和 Java 互操作边界要显式校验空值与可变状态。

### 术语核对

| 术语 | 英文全称 | 工程含义 |
| :--- | :--- | :--- |
| JVM | Java Virtual Machine | Java 虚拟机 |
| KMP | Kotlin Multiplatform | Kotlin 多平台 |
| DSL | Domain-Specific Language | 领域特定语言 |
| Coroutine | Kotlin Coroutines | 协程 |
| Null Safety | Kotlin Null Safety | 可空安全 |

### 最小验证命令

```bash
kotlinc -version
# 预期：输出当前稳定 kotlinc 版本
gradle test
# 预期：测试通过并显示 BUILD SUCCESSFUL
./gradlew build
# 预期：构建成功且无未解析依赖
```

### 结构、内存与执行链图解

#### 编译工具链

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 编译工具链                                                                     │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] Kotlin 源码与 Gradle                                                    │
│                                       ▼                                        │
│ [处理] kotlinc 前端与类型检查                                                  │
│                                       ▼                                        │
│ [处理] JVM 字节码或其他目标                                                    │
│                                       ▼                                        │
│ [输出] JDK/运行时与 Android 工具链                                             │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 空安全

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 空安全                                                                         │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 可空类型 T?                                                             │
│                                       ▼                                        │
│ [处理] 安全调用 ?. / Elvis ?:                                                  │
│                                       ▼                                        │
│ [处理] 智能转换与平台类型                                                      │
│                                       ▼                                        │
│ [输出] 显式校验与非空契约                                                      │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 函数与不可变性

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 函数与不可变性                                                                 │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] val/var                                                                 │
│                                       ▼                                        │
│ [处理] data class/copy                                                         │
│                                       ▼                                        │
│ [处理] 扩展函数                                                                │
│                                       ▼                                        │
│ [输出] 集合只读视图与底层可变性                                                │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 协程调度

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 协程调度                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] CoroutineScope 启动                                                     │
│                                       ▼                                        │
│ [处理] Dispatcher 与挂起函数                                                   │
│                                       ▼                                        │
│ [处理] 结构化并发与取消                                                        │
│                                       ▼                                        │
│ [输出] 异常、超时与背压                                                        │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### Flow 数据流

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Flow 数据流                                                                    │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 冷流创建                                                                │
│                                       ▼                                        │
│ [处理] 操作符变换                                                              │
│                                       ▼                                        │
│ [处理] 收集与生命周期                                                          │
│                                       ▼                                        │
│ [输出] 异常、重试与资源释放                                                    │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### Java 互操作

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Java 互操作                                                                    │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 平台类型 T!                                                             │
│                                       ▼                                        │
│ [处理] 空值与注解                                                              │
│                                       ▼                                        │
│ [处理] SAM 转换                                                                │
│                                       ▼                                        │
│ [输出] 可变集合和线程边界                                                      │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### Android 生命周期

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Android 生命周期                                                               │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 配置变更与重建                                                          │
│                                       ▼                                        │
│ [处理] ViewModel/StateFlow                                                     │
│                                       ▼                                        │
│ [处理] 后台限制与权限                                                          │
│                                       ▼                                        │
│ [输出] 进程被杀与状态恢复                                                      │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 构建发布

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 构建发布                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] Gradle 版本目录                                                         │
│                                       ▼                                        │
│ [处理] 依赖与原生库                                                            │
│                                       ▼                                        │
│ [处理] 测试/静态检查                                                           │
│                                       ▼                                        │
│ [输出] 签名、包体与混淆边界                                                    │
└────────────────────────────────────────────────────────────────────────────────┘
```

> [!WARNING]
> **安全与合规边界**：
