# Kotlin 零基础到精通：Android / 后端 / 协程与跨平台（26 课 + 2 附录）

> **官方下载、环境安装与权威文档直链**（适配基线：`Kotlin 2.x · JDK 17/21 · Gradle` · 核验 `2026-12`）：[Kotlin 官网](https://kotlinlang.org/) · [Kotlin 官方文档](https://kotlinlang.org/docs/home.html) · [Kotlin 协程指南](https://kotlinlang.org/docs/coroutines-overview.html) · [Android Kotlin 开发者页](https://developer.android.com/kotlin) · [IntelliJ IDEA 官网](https://www.jetbrains.com/idea/)
> *安全提示：一律从上方 `https://` 官网下载 JDK、IntelliJ IDEA Community 与 Android Studio，拒绝破解版激活工具与第三方“高速下载器”；安装路径避免中文与空格，版本细节以官方最新文档为准。*

> **前置知识与本课定位**：**零基础可直接学！** 你**不需要先学会 Java 才能学 Kotlin**（建议先浏览 [《命令行与环境基础》](../cli-terminal-shell-foundation/命令行终端与开发环境通用基础_Win_macOS_Linux教程.html) 避免卡在 `PATH` 和 `JAVA_HOME`）。Kotlin 是 Google 官方首推的 **Android 开发语言**，同时也支持 **Spring Boot / Ktor 后端** 以及 **Kotlin Multiplatform（KMP）跨平台开发**。如果你将来想让 Kotlin/Java 去调用 C/C++ 原生库，学完本课后再衔接 [《JNI 与 Android NDK 开发》](../jni-ndk-course/JNI与Android_NDK跨语言原生开发教程.html)！

## 阶段一：全景认知与 Win / macOS / Linux 环境搭建（第 1–4 课）

### 第 1 课 `【零基础必修】` Kotlin 到底是什么？它和 Java 什么关系？

**生活类比**：Java 像建了 30 年、地基稳如磐石的大厦（JVM 生态极其庞大）；Kotlin 是用同一套地基重新设计的 **现代化精装房**——它编译成和 Java 完全一样的字节码，能 **100% 直接调用任何老 Java 库**，但代码量常减少 30%–40%，还天生把最让人头疼的空指针（`NullPointerException`）提前拦在了编译阶段！

**纠偏常见误解**：
- ❌ “学 Kotlin 只能写安卓 App” → 错！除了 Android，它也是非常舒服的后端语言（Spring Boot / Ktor）和跨平台方案（KMP / Compose Multiplatform）。
- ❌ “必须先啃完 100 课 Java 才能学 Kotlin” → 错！纯新手直接从 Kotlin 入门反而更少踩模板代码泥潭；去公司维护老项目时再补读 Java 即可。

### 第 2 课 `【零基础必修】` 三端环境安装（Windows / macOS / Linux）

Kotlin 跑在 **JVM（Java 虚拟机）** 上，所以先装 **`JDK 17` 或 `JDK 21`（LTS 长期支持版）**，再装 **IntelliJ IDEA**（写纯 Kotlin/后端）或 **Android Studio**（写安卓 App）。

| 平台 | 推荐安装命令（JDK + 检查） | 注意事项 |
| --- | --- | --- |
| **Windows** | `winget install EclipseAdoptium.Temurin.21.JDK` | 装完**重开终端**，运行 `java -version`；IDE 选英文路径如 `D:\dev\` |
| **macOS** | `brew install --cask temurin@21` 或 `brew install kotlin` | Apple Silicon 与 Intel 选对应包，确认 `JAVA_HOME` 指向正确目录 |
| **Linux (Ubuntu)** | `sudo apt update && sudo apt install -y openjdk-21-jdk` | 可用官方 SDKMAN 管理多版本 JDK 与 Kotlin |

**新手验证**：在 IntelliJ IDEA 新建 Kotlin 项目（Build System 选 `Gradle - Kotlin DSL`），跑通你的第一句 `println("Hello, Kotlin!")`。

### 第 3 课 `【零基础必修】` 读懂 Kotlin 极简程序结构与 Gradle 作用

```kotlin
fun main() {
    println("你好，Kotlin 2.x!")
}
```

不需要像老 Java 那样先包一层 `public class Main { public static void main(String[] args) }`！同时记住 `build.gradle.kts` 是项目的“依赖与构建管家”（相当于 Python 的 `pyproject.toml` 或前端的 `package.json`），可配合 [《Git、Maven 与 Gradle》](../git-maven-gradle-course/Git_Maven_Gradle_零基础到协作教程.html) 深入掌握。

### 第 4 课 `【核心必学】` 一眼看懂 Kotlin vs Java（离线对照器）

> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `kotlin_java_compare`。

<details>
<summary>自测：为什么 Kotlin 编译成 JVM 字节码后能和 Java 项目无缝共存？</summary>
因为两者运行在同一个 JVM 虚拟机上，Kotlin 编译产物就是标准 .class 字节码文件，互相调用几乎零运行时桥接损耗。
</details>

## 阶段二：核心语法基石与“空安全”铁律（第 5–9 课）

### 第 5 课 `【零基础必修】` `val` vs `var` 与类型推断

- **`val`（优先使用！）**：只读引用（不能重新赋值，相当于 JS 的 `const` / Java 的 `final`）；
- **`var`**：可变变量（只在确实需要修改时才用！）；
- Kotlin 支持**静态类型推断**：写 `val age = 18` 时，编译器自动知道它是 `Int`，不用啰嗦重复类型，但**依然是强类型语言**（不能把字符串塞进 `age`！）。

**黄金习惯**：默认全部写 `val`，只有编译器提醒或确实要改值时再改成 `var`，Bug 数量直接砍半！

### 第 6 课 `【零基础必修】` 基础类型、字符串模板与范围表达式

```kotlin
val name = "林小满"
val score = 92
val msg = "$name 的成绩是 $score，是否满分：${score == 100}"
val ok = score in 60..100   // 闭区间判断，可读性完爆 score >= 60 && score <= 100
```

**数值安全提示**：涉及金额、财务与结算时，绝不用 `Double/Float` 直接加减，改用 **`java.math.BigDecimal`** 或存整数“分”！

### 第 7 课 `【零基础必修】` 流程控制：`if` / `when` 都是表达式！

在 Kotlin 里，没有三元运算符 `a ? b : c`，因为 **`if` 本身就能直接返回结果**；`when` 更是升级版超级 `switch`：

```kotlin
val level = when (score) {
    in 90..100 -> "优秀"
    in 80..89 -> "良好"
    in 60..79 -> "及格"
    else -> "待加强"
}
```

### 第 8 课 `【核心必学】` Kotlin 招牌绝技：空安全（Null Safety）

传统语言最大噩梦之一就是线上的 `NullPointerException`（被称为“十亿美元的错误”）。Kotlin 直接在 **类型系统里把“能不能为空”拆成两种类型**：
- `String`：**绝不允许存 `null`**；
- `String?`：**允许存 `null`**，直接调 `.length` 编译器直接报错拦住你！

处理 `String?` 的 4 个武器：
1. **安全调用 `?.`**：`nick?.length`（为空时返回 `null`，不崩！）；
2. **Elvis 默认值 `?:`**：`nick?.length ?: 0`（为空时兜底返回 `0`）；
3. **非空作用域 `let`**：`nick?.let { println("昵称：$it") }`；
4. **高危操作符 `!!`（慎用！）**：强行发誓“它绝不为空”，结果一旦为空照样当场炸崩溃！

<details>
<summary>自测：拿到一个可空变量 val email: String? = getEmail()，最安全的取长度写法是什么？</summary>
email?.length ?: 0。既避免直接崩溃，又给出了明确的默认值；绝不要随手写 email!!.length。
</details>

### 第 9 课 `【核心必学】` 循环、异常处理与 `try` 表达式

- 遍历：`for (item in list)`、带下标 `for ((i, item) in list.withIndex())`、`repeat(3) { ... }`；
- 异常：Kotlin **没有强制受检异常（checked exception）**，但遇到网络/文件/解析失败仍应精准 `try / catch` 具体异常，**绝不写空的 `catch (e: Exception) {}` 吞掉报错！**

## 阶段三：函数式思维与现代集合操作（第 10–14 课）

### 第 10 课 `【核心必学】` 函数默认参数、命名参数与单表达式函数

告别 Java 里为了少传一个参数写 5 个重载函数的痛苦！

```kotlin
fun createUser(name: String, role: String = "viewer", active: Boolean = true) =
    "$name [$role] active=$active"

// 调用时直接写参数名，顺序清晰不会传错！
val u = createUser(name = "周明", active = false)
```

### 第 11 课 `【核心必学】` 高阶函数、Lambda 与 `trailing lambda`

如果函数最后一个参数是函数，可以把大括号挪到圆括号外面——这也是 Jetpack Compose / Ktor DSL 长得那么优雅的秘密：

```kotlin
fun measure(tag: String, block: () -> Unit) {
    val start = System.currentTimeMillis()
    block()
    println("$tag 耗时 ${System.currentTimeMillis() - start}ms")
}
measure("加载数据") { Thread.sleep(10) }
```

### 第 12 课 `【核心必学】` 扩展函数：不改源码也能给任何类加方法

```kotlin
fun String.isSafeUsername(): Boolean = this.length in 3..20 && all { it.isLetterOrDigit() || it == '_' }
println("dev_01".isSafeUsername())
```

**提醒**：扩展函数是静态分发的（不是真的篡改了 `String` 类），**别滥用导致团队不知道方法从哪冒出来的！**

### 第 13 课 `【核心必学】` 只读 vs 可变集合与常用变换链

Kotlin 把集合接口严格分成两派：
- **只读**：`listOf()`、`setOf()`、`mapOf()`（默认推荐！）；
- **可变**：`mutableListOf()`、`mutableSetOf()`、`mutableMapOf()`。

高频 5 连：`map`（变换）、`filter`（筛选）、`groupBy`（分组）、`associateBy`（转 Map 提速查询）、`any / all / none`。处理**百万级多步流水线**时，改用 **`.asSequence()`** 懒计算，避免每一步都创建临时大列表！

### 第 14 课 `【核心必学】` 5 大作用域函数（`let / run / with / apply / also`）不绕晕

**记住一张极简速选口诀，别死背**：
- 判空后使用它 → **`?.let { ... }`**
- 给新对象批量配置属性并返回对象本身 → **`apply { ... }`**
- 顺便打日志/校验但不改变链条结果 → **`also { ... }`**
- 计算出一个新结果 → **`run` / `with`**

**防滥用提醒**：别把 `let/run/apply` 套 4 层俄罗斯套娃，可读性比炫技重要 100 倍！

## 阶段四：面向对象、现代建模与泛型（第 15–19 课）

### 第 15 课 `【核心必学】` 类、主构造函数、属性与 `init` 块

Kotlin 默认类是 **`final`（不可随意继承）**，想允许被继承必须显式写 **`open`**——这迫使你在设计时思考清楚继承边界！属性的 getter/setter 自动隐藏在点语法后面（如 `user.name`）。

### 第 16 课 `【核心必学】` `data class`、`object` 与 `companion object`

- **`data class`**：业务实体/DTO 神器（自动生成 `equals`、`hashCode`、`toString`、`copy`）；
- **`object`**：原生线程安全**单例**；
- **`companion object`**：放工厂方法与常量（如 `User.fromJson(...)`），替代 Java 的 `static`。

### 第 17 课 `【进阶精通】` `sealed class / interface`：让状态机永远不漏分支！

做前端/Android/后端状态流转时，最怕“加了 1 种新状态，忘了改某处 `switch`”。用 **`sealed interface`** 搭配 **`when` 表达式**，一旦漏处理某一个分支，**编译器直接拒绝通过！**

```kotlin
sealed interface UiState<out T> {
    data object Loading : UiState<Nothing>
    data class Success<T>(val data: T) : UiState<T>
    data class Error(val message: String) : UiState<Nothing>
}
```

### 第 18 课 `【进阶精通】` 泛型型变（`in` / `out`）与 `reified`

- **`out T`（协变，只生产不消费）**：如只读 `List<out E>`，`List<String>` 可以当成 `List<Any>` 传进去；
- **`in T`（逆变，只消费不生产）**：如比较器 `Comparable<in T>`；
- **`inline fun <reified T>`**：保留运行时泛型类型信息（在 JSON 解析和类型转换里超级方便！）。

### 第 19 课 `【核心必学】` Kotlin 与 Java 双向互操作实操

- **Kotlin 调 Java**：直接调用，注意来自 Java 的未知可空值叫 **平台类型 `String!`**（务必立刻补判空，别盲目当非空用！）；
- **Java 调 Kotlin**：常用 `@JvmStatic`（生成真静态方法）、`@JvmOverloads`（给默认参数生成多个 Java 重载构造函数）、`@JvmField`。

<details>
<summary>自测：为什么 Kotlin 调用 Java 返回的 String! 时，仍可能触发空指针异常？</summary>
因为如果 Java 方法没加 @Nullable/@NotNull 注解，Kotlin 编译器不知道它到底会不会返回 null，只能标成平台类型 String!。边界处必须做显式判空或用 String? 接住。
</details>

## 阶段五：协程、`Flow` 与结构化并发精通（第 20–23 课）

### 第 20 课 `【进阶精通】` 协程（Coroutines）本质：不是“另一个线程”！

**生活类比**：线程像“雇了 100 个昂贵的全职服务员每人死等一桌菜”；**协程像“1 个机灵的服务员”**——A 桌点完菜等厨房做菜（**挂起 `suspend`**，不阻塞线程！），他立刻去给 B 桌倒水点菜，菜好了再回来端！所以开 10,000 个协程很轻松，开 10,000 个线程直接爆内存！

### 第 21 课 `【进阶精通】` `launch`、`async`、`Dispatchers` 与结构化并发

- **`launch`**：发出去干活不关心返回值（返回 `Job` 用于取消）；
- **`async` + `await()`**：并发执行多个任务并拿回结果（返回 `Deferred<T>`）；
- **调度器（`Dispatchers`）**：
  - `Dispatchers.Main`：Android/UI 界面更新（**严禁在 Main 线程做耗时网络或读写盘！**）；
  - `Dispatchers.IO`：网络请求、文件读写、数据库；
  - `Dispatchers.Default`：CPU 密集计算（排序、图像处理、解析大 JSON）。
- **红线**：**绝不随意使用 `GlobalScope.launch`！**（容易内存泄漏/页面关了任务还在偷跑）；一律绑定生命周期作用域（如 `viewModelScope`、`lifecycleScope` 或 `coroutineScope`）。

### 第 22 课 `【进阶精通】` 取消协作与异常处理

协程取消是 **“协作式”** 的：如果你在协程里写死循环纯计算，记得调 `ensureActive()` 或检查 `isActive` 才能及时停下来！同时 **千万不要在 `catch (e: Exception)` 里不小心吞掉 `CancellationException`**，否则父协程取消信号会失效！

### 第 23 课 `【进阶精通】` `Flow` / `StateFlow` 响应式数据流

- **冷流 `Flow<T>`**：有人 `collect` 时才开始生产数据（适合网络轮询、分页/搜索防抖 `debounce`）；
- **热流 `StateFlow<T>`**：始终持有最新一份状态（现代 Android ViewModel + Jetpack Compose 的黄金搭档！）。

## 阶段六：三大就业方向落地与通关项目（第 24–26 课）

### 第 24 课 `【核心必学】` 方向一：Android 现代开发（Jetpack Compose）

衔接 [《Android 基础与 Framework》](../android-framework-course/android_framework_course.html)：用 **Kotlin + Jetpack Compose + ViewModel + StateFlow + Coroutines + Retrofit/Room** 就是目前 Android 现代开发的主流标准栈。当涉及高性能音视频/图像处理/复用 C++ 库时，继续进阶 [《JNI 与 Android NDK 开发》](../jni-ndk-course/JNI与Android_NDK跨语言原生开发教程.html)。

### 第 25 课 `【核心必学】` 方向二：JVM 后端（Spring Boot / Ktor）与 KMP 跨平台

- **后端**：Spring Boot 3 对 Kotlin 有官方一等支持（也可用轻量原生协程框架 **Ktor**），配合 PostgreSQL/Redis 与 Docker 即可独立上线 API 服务；
- **跨平台（KMP）**：把业务逻辑、网络与数据库用 Kotlin 写一份，同时输出 Android 与 iOS（搭配 SwiftUI 或 Compose Multiplatform）。

### 第 26 课 `【通关实战】` 毕业小项目：命令行异步待办 + JSON 存储器（附测试）

不用写 10 万行，把今天学到的 **空安全 + `data class` + `sealed interface` + 集合变换 + 协程 + 单元测试** 串成一个真实 CLI 作品：
1. 定义 `Task(id, title, done, tag)` 与 `sealed interface CommandResult`；
2. 实现 `add / list / done / stats` 四个子命令，输入为空或非法 ID 时走优雅错误处理绝不崩溃；
3. 用 `kotlin.test` / JUnit 5 写至少 5 条核心单元测试并用 Gradle 跑通 `./gradlew test`；
4. 推到个人 GitHub，写清 README 与运行截图，可作为学习 Android 或 Ktor 后端前的硬核起步作品！

<details>
<summary>自测：学完 Kotlin 后想进军 Android 原生 C/C++ 音视频/算法优化，下一步该补哪两样基础？</summary>
先补齐 C/C++ 内存与指针基础，再学习《JNI 与 Android NDK 跨语言原生开发》，掌握类型签名、引用表防泄漏、CMake 与 ABI/16KB 页对齐。
</details>

## 附录

### 附录 A Kotlin 高频关键字与易混点速查表

| 关键字/符号 | 含义 | 记忆提醒 |
| --- | --- | --- |
| `val` / `var` | 只读引用 / 可变变量 | 优先 `val`，少用 `var` |
| `?` / `?.` / `?:` | 可空类型 / 安全调用 / Elvis 默认值 | 远离滥用 `!!` |
| `data class` | 数据模型类 | 自动生成 `equals/hashCode/copy/toString` |
| `sealed interface` | 受限层级建模 | 配合 `when` 编译期查漏分支 |
| `suspend` | 可挂起函数 | 不阻塞线程，不等于自动开后台线程 |
| `Flow` / `StateFlow` | 冷数据流 / 持有状态的热流 | Android UI 状态首选 `StateFlow` |
| `@JvmStatic` | 暴露给 Java 静态调用 | 互操作必备注解 |

### 附录 B 新手 6 大高频报错排错清单

1. **Gradle 首次同步卡死/超时**：检查 JDK 版本与网络，配置官方/可信高校镜像，确认工程路径无中文空格。
2. **`Unresolved reference`**：检查拼写、`import`、依赖是否写进 `build.gradle.kts` 并重新 Sync Gradle。
3. **`Smart cast to 'String' is impossible`**：该变量是可变的 `var`（多线程可能改动），改用 `val local = x` 接住或用 `?.let {}`。
4. **`Suspend function should be called only from a coroutine`**：普通函数不能直接调 `suspend` 函数，请放进 `coroutineScope` / `viewModelScope.launch` 或加 `suspend`。
5. **Android 主线程报错 `NetworkOnMainThreadException`**：网络/DB 耗时调用切到 `withContext(Dispatchers.IO)`。
6. **Java 调 Kotlin 找不到默认参数方法**：给 Kotlin 函数加上 `@JvmOverloads`。

### 附录 C：可运行阶梯实验与验收指南（含失败路径）

#### C1 诚实证据边界声明

- **本机探测：`kotlinc` / `kotlin` 均 NOT FOUND** → 下面的 Kotlin 代码是**依据 Kotlin 官方公开语法写的静态示例，未在本机编译运行**（`javac` 有但不等 Kotlin 编译器）。以 Kotlin 官方文档为准。
- 本附录另附一个 **Node 24 可实跑**的“空安全链式求值 vs 强解包崩溃”对照（`?.`/`??` 的 JS 语法和 Kotlin 的 `?.`/`?:` 心智一致），输出为真实运行输出。
- 本课 `零基础`：先会「安全调用」再记语法。

#### C2 阶梯实验（4 个递进：空安全 → data class → 集合链 → 协程/Platform Type）

**实验 1：空安全 `?` / `?.` / `?:` vs 滥用 `!!` → NullPointerException 失败路径**

```kotlin
// Kotlin 语法示意（未在本机编译；kotlinc 未安装）
data class Profile(val name: String?)
data class User(val profile: Profile?)
val user: User? = null
val a: String = user?.profile?.name ?: "匿名游客"   // ?. 遇 null 短路 → ?: 取默认值（不崩）
val b: String = user!!.profile!!.name!!            // ✗ !! 强解包 → NullPointerException 崩溃
```
```javascript
// kotlin_null_safety_demo.mjs — Node 24 实跑（与 Kotlin ?. ?: !! 心智一致）
const user = null;                                      // val user: User? = null
console.log("① ?. + ?: 兜底:", user?.profile?.name ?? "匿名游客"); // 匿名游客
const u2 = { profile: { name: "小满" } };
console.log("② 有值时:", u2?.profile?.name ?? "匿名游客");          // 小满
try { const bad = user.profile.name; }                // 等于 Kotlin 的 user!!.profile.name
catch (e) { console.log("③ !! 强解包 =>", e.name + ": " + e.message); }
function loadName(u){ if(u==null) return "匿名游客"; return u.profile?.name ?? "匿名游客"; }
console.log("④ 早返回兜底:", loadName(user));
console.log("⑤ 安全链再调方法:", user?.profile?.name?.toUpperCase() ?? "匿名游客".toUpperCase());
```
**预期输出**：`① ?. + ?: 兜底: 匿名游客`；`② 有值时: 小满`；`③ !! 强解包 => TypeError: Cannot read properties of null (reading 'profile')`；`④ 早返回兜底: 匿名游客`；`⑤ 安全链再调方法: 匿名游客`。
**失败路径**：能空的对象用 `!!` 强解包 → 运行时 `NullPointerException`（Kotlin 的 NPE 根本羞耻）；`safeCall` 后没用 `?:` 兜底仍给 String 非空赋值 → 编译报错。**规则：能空就 `?`，调用链用 `?.`，末了 `?:` 给默认；`!!` 只当“确证非空”的例外并写注释。**

**实验 2：`data class` vs Java POJO（为什么少写 80 行）**

| | `data class User(val id: Long, val name: String)` | Java POJO（手写） |
|---|---|---|
| 构造+字段 | 一行 | 字段+构造+getter/setter |
| equals/hashCode | 自动 | 手写好几段 |
| toString | 自动 | 手写 |
| 复制改字段 | `u.copy(name="x")` | new 一个 + 逐字段 |
| 解构 | `val (id,name)=u` | 没有 |

**失败路径**：data class 里只有 `var` 又 mutable 放 HashMap 当 key（hashCode 变了下标找不到）→ key 用不可变字段；`copy()` 是浅拷贝 → 嵌套对象共享引用；data class 必须至少 1 个主构造参数；`equals` 默认按字段值比。

**实验 3：集合链式操作（filter/map/sorted/take 不产生中间 list）**

```kotlin
// 静态示意（未编译）
val names = users.filter { it.active }   // 只留活跃
                 .sortedBy { it.score }   // 按分排
                 .map { it.name }       // 取名字
                 .take(3)              // 取前3
                 .toList()             // 终止操作才真算
// 误区：每一步都 .toList() → 中间集合翻倍；应惰性序列/链式一步到底
```
**失败路径**：在集合里 `list.add` 未初始化 null；链式里用 `!!` 又撞 null；只调 `map` 不终止（Sequence 懒）不执行；把 `filter` 写成 `map` 返回 Boolean。

**实验 4：协程 `suspend` / 结构化并发心智模型 + 互操作 Platform Type 防雷**

```kotlin
// 静态示意（未在本机编译）
suspend fun loadUser(id: Long): User? = withContext(Dispatchers.IO) { api.get(id) }
viewModelScope.launch {          // 结构化并发：viewModel 销毁 → 子协程自动取消
   val u = loadUser(1) ?: return@launch
   text = u.name
}
// 父作用域里 coroutineScope { async{} }：一个子抛异常 -> 兄弟全取消；不要 GlobalScope（泄漏）
val s: String = javaObj.getName()   // ✗ Platform Type 平台类型 String! 可 null → 付给非空 String 不会报，运行时 NPE!
val t: String? = javaObj.getName()  // ✓ 接成可空，再 ?: 兜底或 requireNotNull
```
**失败路径**：`GlobalScope.launch` 无父结构化 → 泄漏/不自动取消；`launch{}` 的异常不传播给父（用 `coroutineScope` 或 `async.await`）；从 Java 拿的 `Platform Type`（`String!`）当非空 → 中招 NPE；阻塞调用 `Thread.sleep` 占主线程 → `withContext(Dispatchers.IO)`。

#### C3 常见翻车排查表

| 症状 | 根因 | 排查方法 | 正确修复 |
|---|---|---|---|
| 运行时 NullPointerException | 滥用了 `!!`；Platform Type 当非空 | 看栈里哪行 `!!`/Java 返回 | `?.` 链 + `?:` 默认；接 `String?` 不接 `String` |
| 编译报 “Type mismatch: inferred type String?” | 可空没处理就赋非空 | 看报错类型带? | `?:` elvis 或早返回 `if(x==null)` |
| data class 放 HashMap 丢了 | 用了可变字段/没重写 | 查 hashCode | key 用不可变 val；copy() 是浅拷 |
| 集合链空 result | 没终止算子/中间 `.toList()` | 打断点看是不是 Sequence | 一次链式；别每步 toList |
| 协程异常整个崩/泄漏 | GlobalScope/异常没传播 | 看 job 层级/CoroutineExceptionHandler | viewModelScope/structured；coroutineScope 包；`supervisorScope` |
| Java 方法返回值偶发 NPE | Platform Type（String!）可为 null | 看 Java 是否有 @Nullable | 变量声明 String?；`requireNotNull`/`?:` |

#### C4 验收自测题（4 题，先答再看）

<details>
<summary>1. `?.`、`?:`、`!!` 各是什么？为什么 `!!` 是坑？</summary>
`?.` 安全调用（左侧null就短路返回null）；`?:` elvis 左侧null就给默认（`name ?: "匿名游客"`）；`!!` 强说不为null，若是null→NullPointerException。本机Node例输出 ③ `TypeError...reading 'profile'`，① 兜底 匿名游客。能空就 ?、用 ?.、末了 ?:。
</details>

<details>
<summary>2. data class 比 Java POJO 多了什么？copy 浅拷贝注意什么？</summary>
自动生成 equals/hashCode/toString/copy/componentN；例 `u.copy(name="x")`。copy 是**浅拷贝**，嵌套对象共享引用→改嵌套会影响原对象（需深 copy）；`var` 作 HashMap key 变哈希会查不到→用不可变 val。
</details>

<details>
<summary>3. 结构化并发是什么？为什么不要 GlobalScope？</summary>
`viewModelScope.launch{}` / `coroutineScope{}` 的子协程随父生命周期，父取消→子取消，子异常→兄弟取消；GlobalScope 无父、活到进程结束→泄漏、无法取消、异常没法收。`suspend fun` 只能协程里调；`withContext(Dispatchers.IO)` 切 IO 线程。
</details>

<details>
<summary>4. 什么是 Platform Type？怎么防雷？</summary>
从 Java 来的类型编译器不能判可空（显示 `String!`）——可能 null 但提醒弱。不要直接赋给非空 `String`，声明 `String?` 并用 `?:`/`requireNotNull`/`@Nullable` 校验。本机 `kotlinc` 未装，Kotlin 片段未编译，以上依官方语法；Node 演示已实跑。
</details>


## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 写 Kotlin 尽量**戒掉 `!!` 强行非空断言**（那是自己给自己埋 `NullPointerException`！），改用 `?.let {}`、`?: return` 或 `requireNotNull(x) { "清晰原因" }`。
2. 协程最容易踩的坑：**千万别在 `catch (e: Exception)` 里顺手吞掉 `CancellationException`**！那会彻底破坏结构化并发，让已退出页面的协程继续僵尸运行！
3. Android/服务端共享模型善用 `data class` + `sealed interface` 配合 `when` 穷尽检查，重构加状态时编译器直接告诉你漏改了哪处。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：滥用 `!!` 非空断言上线照样 NPE、在协程里吞掉 `CancellationException` 导致任务永远停不下来、把 `GlobalScope` 到处乱开引起内存泄漏。救火顺序：① 全项目搜 `!!` 换成 `?.` / `?:` / 契约校验；② `catch (e: Exception)` 必重新抛出 `CancellationException`；③ 绑定 `viewModelScope` / 结构化作用域。

### 三、随身工具箱与老手组合口诀
- IntelliJ IDEA / Android Studio（自带 Java → Kotlin 转换与协程调试面板）
- ktlint / detekt（统一风格与静态揪出协程/空安全隐患）
- Turbine（专测 Kotlin `Flow` 异步流数据的优雅小库）

> **组合用法口诀**：用 `data class` + `sealed interface` 建模状态 → 并发统一走 `CoroutineScope` + `Flow` → 配合 Kotlin 官方静态规则与 `ktlint` 守门。

### 四、「一招验真」带徒弟自检
- **通关动作**：写出一段在 `suspend` 函数里捕获通用异常后导致协程取消失效的反例，再修复并证明外部 `job.cancel()` 后能立刻停机回收。
