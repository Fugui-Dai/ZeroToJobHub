# Java SE 核心语言零基础到进阶（JDK 21 LTS）（24 课 + 2 附录）

> **官方下载与权威文档直链**（适配基线：`JDK 21 LTS` · 核验 `2026-12`）：[Adoptium Temurin JDK 21](https://adoptium.net/) · [Oracle Java 21 文档](https://docs.oracle.com/en/java/javase/21/) · [IntelliJ IDEA 官网](https://www.jetbrains.com/idea/)
> *安全提示：一律从上方 `https://` 官网下载 JDK 与 IDEA，拒绝激活破解工具；安装路径避免中文与空格。*

> **课程拆分说明**：本课**只讲纯净的 Java SE 语言核心**（不含 MyBatis/Spring）。想学数据库持久层请接 [《MyBatis 与 MyBatis-Plus 实战》](../mybatis-plus-orm-course/MyBatis与MyBatisPlus实战精通教程.html)；想看 100 课一站式老合集请看 [《Java 与 MyBatis（100 课合集）》](../java-mybatis-handbook/Java_MyBatis_零基础到求职全套教程.html)。建议先完成 [《命令行与环境基础》](../cli-terminal-shell-foundation/命令行终端与开发环境通用基础_Win_macOS_Linux教程.html)。

## 阶段一：三端环境与基础语法（第 1–6 课）
### 第 1 课 `【零基础必修】` JDK、JRE、JVM 与一次编译到处运行
`源码 .java → javac 编译 → 字节码 .class → JVM 跨平台解释/JIT 执行`。
### 第 2 课 `【零基础必修】` 三端安装 JDK 21 LTS（Win / macOS / Linux）
- Windows：`winget install EclipseAdoptium.Temurin.21.JDK`
- macOS：`brew install --cask temurin@21`
- Linux (Ubuntu)：`sudo apt update && sudo apt install -y openjdk-21-jdk`
装完**重开终端**验证 `java -version` 与 `javac -version`。
### 第 3 课 `【零基础必修】` 变量、8 大基本类型与 **`BigDecimal` 算钱铁律**
`byte/short/int/long/float/double/char/boolean`；**涉及金额财务一律用 `BigDecimal`（传字符串构造 `new BigDecimal("0.1")`！）**，绝不用 `double`！
### 第 4 课 `【零基础必修】` `String` 不可变、`equals()` vs `==` 与 `StringBuilder`
**头号新手坑**：`==` 比引用地址，比字符串内容 **永远用 `"abc".equals(s)`**（常量放左边防 `NullPointerException`！）。
### 第 5 课 `【零基础必修】` 流程控制（含现代 `switch` 表达式）与数组
JDK 21 `switch` 支持箭头 `->` 无需担心忘写 `break` 穿透！
### 第 6 课 `【零基础必修】` 方法、重载与值传递真相
**Java 里只有值传递！**（传对象传的是“引用地址的拷贝”——在方法里改对象属性会影响外面，但把形参重新 `= new` 不会改掉调用方原变量！）。

<details>
<summary>自测：为什么比较两个用户输入字符串相等时必须用 Objects.equals(a, b) 而不能用 a == b？</summary>
== 比较的是内存地址是否同一对象，从网络或输入读取的字符串往往是不同对象实例；Objects.equals() 比较真实字符内容且天然防止空指针。
</details>

## 阶段二：面向对象与现代 Java 建模（第 7–11 课）
### 第 7 课 `【核心必学】` 类、对象、封装、构造方法与 `static`
### 第 8 课 `【核心必学】` 继承、多态、抽象类 vs `interface` 接口
优先“**面向接口编程 + 组合优于继承**”；`interface` 是能力契约。
### 第 9 课 `【核心必学】` 现代 Java 神器：`record` 与 `sealed` 类
JDK 17/21 **`record User(long id, String name) {}`** 一行顶以前 60 行 getter/equals/hashCode/toString！
### 第 10 课 `【核心必学】` `equals()` 与 `hashCode()` 必须成对重写铁律
放进 `HashMap` / `HashSet` 的对象如果只改 `equals` 不改 `hashCode`，会导致“明明相等却找不到”的诡异 Bug！
### 第 11 课 `【核心必学】` 异常处理最佳实践（绝不空 `catch` 吞错！）
区分 `Error` / 受检异常 / 非受检 `RuntimeException`；资源一律用 **`try-with-resources`** 自动关闭防泄漏！

## 阶段三：集合、泛型、函数式与 IO（第 12–17 课）
### 第 12 课 `【核心必学】` `List` 选型：`ArrayList` vs `LinkedList`
现实 95% 场景都用 **`ArrayList`**（CPU 缓存友好，随机读极快！）。
### 第 13 课 `【核心必学】` **`HashMap` 底层原理与并发坑**
数组 + 链表 + 红黑树（JDK 8+ 阈值 8/64）；**多线程绝不直接用普通 `HashMap`（用 `ConcurrentHashMap`！）**。
### 第 14 课 `【核心必学】` 泛型（类型擦除）与 PECS（`? extends` / `? super`）
### 第 15 课 `【核心必学】` Lambda、`Stream API` 与 `Optional`
声明式 `.filter().map().toList()`；`Optional` 主要用作 **返回值**，别随便当字段或方法参数！
### 第 16 课 `【核心必学】` 日期时间新标准：`java.time`（告别老 `Date` / `SimpleDateFormat`！）
`SimpleDateFormat` 线程不安全！新代码一律用不可变线程安全的 **`LocalDateTime` / `Instant` / `DateTimeFormatter`**！
### 第 17 课 `【核心必学】` 文件 IO、`Path/Files` 与 UTF-8 编码
读写文件永远显式传 `StandardCharsets.UTF_8`，防 Windows 默认编码中文乱码！

<details>
<summary>自测：为什么在多线程环境里绝不能拿 SimpleDateFormat 或普通 HashMap 当全局共享变量？</summary>
两者都不是线程安全的，并发调用会出现日期错乱、异常甚至数据覆盖丢失。应分别改用 DateTimeFormatter 和 ConcurrentHashMap。
</details>

## 阶段四：并发编程、JVM 与工程进阶（第 18–24 课）
### 第 18 课 `【进阶精通】` 线程安全三要素、原子类、`synchronized` 与 `ReentrantLock`
### 第 19 课 `【进阶精通】` 线程池 `ThreadPoolExecutor` 与 JDK 21 **虚拟线程（Virtual Threads）**
**绝不无脑用 `Executors.newCachedThreadPool()`（线程爆炸 OOM！）**；JDK 21 高并发 IO 可直接尝试轻量级 `Executors.newVirtualThreadPerTaskExecutor()`！
### 第 20 课 `【进阶精通】` `CompletableFuture` 异步编排
### 第 21 课 `【核心必学】` 反射、注解与动态代理（Spring/MyBatis 的魔法底座！）
### 第 22 课 `【进阶精通】` JVM 内存结构（堆/栈/元空间）与双亲委派类加载
### 第 23 课 `【进阶精通】` GC 垃圾回收直觉（`G1` / `ZGC`）与 OOM 排查
### 第 24 课 `【通关实战】` CLI 记账工具（`record` + `BigDecimal` + `Files` + `JUnit 5`）
写一个支持 `add / sum / list` 的命令行记账本（金额用 `BigDecimal`，数据 UTF-8 JSON/CSV 持久化，附 5 条 JUnit 5 单测）！

<details>
<summary>自测：为什么 JDK 21 的虚拟线程非常适合高并发 HTTP/数据库 IO，却不能让单个纯 CPU 死循环变快？</summary>
虚拟线程在遇到阻塞 IO 时会自动让出载体平台线程给其他虚拟线程跑，大幅提升并发吞吐；但纯 CPU 密集计算依然受物理核心数限制。
</details>

## 附录
### 附录 A 现代 Java 21 核心速查
- **`record`** 不可变数据类；**`BigDecimal("1.0")`** 精确金额；**`java.time`** 线程安全时间；**`ConcurrentHashMap`** 线程安全映射；**`Virtual Threads`** 高并发 IO 轻量线程。

### 附录 B 6 大 Java 新手翻车清单
1. 用 `==` 比较字符串。
2. 用 `double` 计算金额。
3. 重写 `equals` 忘重写 `hashCode`。
4. 跨线程共享 `SimpleDateFormat` 或 `HashMap`。
5. 空 `catch (Exception e) {}` 静默吞报错。
6. 忘了用 `try-with-resources` 关闭流与数据库连接。

## 附录 C：JDK 21 LTS 可直接编译运行的核心代码模板

### 1. `record` + `sealed interface` + `switch` 模式匹配（现代 Java 丝滑写法）
```java
sealed interface Shape permits Circle, Rect {}
record Circle(double r) implements Shape {}
record Rect(double w, double h) implements Shape {}

public class Main {
    static double area(Shape s) {
        return switch (s) {
            case Circle c -> Math.PI * c.r() * c.r();
            case Rect r   -> r.w() * r.h();
        };
    }
    public static void main(String[] args) {
        System.out.printf("area = %.2f%n", area(new Circle(3)));
    }
}
```

### 2. 集合 Stream、金额 `BigDecimal` 与 `try-with-resources`
```java
import java.math.BigDecimal;
import java.nio.file.*;
import java.util.*;

var total = List.of(new BigDecimal("19.90"), new BigDecimal("0.10"))
        .stream().reduce(BigDecimal.ZERO, BigDecimal::add); // 精确 20.00，绝不用 double!

try (var lines = Files.lines(Path.of("README.md"))) {
    System.out.println("lines=" + lines.count()); // 自动关闭文件句柄！
}
```

### 3. JDK 21 虚拟线程（Virtual Threads）：轻量化高并发 IO
```java
try (var exec = java.util.concurrent.Executors.newVirtualThreadPerTaskExecutor()) {
    for (int i = 0; i < 10_000; i++) {
        int id = i;
        exec.submit(() -> { Thread.sleep(100); return id; });
    }
}
```
> **⚠️ 避坑**：金额必须用 `new BigDecimal("0.1")` **字符串构造**（别传 `double 0.1`！）；虚拟线程内警惕旧版 `synchronized` 包裹长阻塞 IO 导致载体线程钉住（Pinning，JDK 24+ 已极大改进）。

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 重写 `equals()` 就**必须同时重写 `hashCode()`**，否则放进 `HashMap/HashSet` 里找都找不到！集合遍历删除元素必用 `Iterator.remove()` 或 `removeIf()`。
2. 处理文件、流、JDBC 连接一律套 **`try-with-resources`** 自动关闭，别赌自己记得在 `finally` 里写 `close()`！
3. JDK 21 新项目果断拥抱 **`record` DTO + `sealed interface` + `switch` 模式匹配**，代码减半且编译器帮你防漏分支。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：拿 `==` 比较 `String`/`Integer`（128 以外全错）、拿 `double` 算钱差 1 分、在 `for-each` 循环里删集合报 `ConcurrentModificationException`。救火顺序：① 字符串用 `Objects.equals`，金额用 `BigDecimal(String)`；② 遍历删除改用 `Iterator.remove` 或 `removeIf`；③ 空指针用 `Optional` 和边界早返回封口。

### 三、随身工具箱与老手组合口诀
- IntelliJ IDEA（Ctrl+Alt+V 提取变量、Stream Trace 可视化看流步骤！）
- JShell（JDK 自带交互式验证小语法，不用建项目建 `main`！）
- JMH（Java 官方微基准压测神器，别用 `currentTimeMillis` 瞎测性能）

> **组合用法口诀**：JDK 21 LTS 编写 → 优先 `record` / `List.of` 减少可变状态 → `IDE 警告清零 + JUnit 5` 覆盖空值、负数、并发边界。

### 四、「一招验真」带徒弟自检
- **通关动作**：写一段 10 行 Java 代码证明 `new BigDecimal(0.1)` 与 `new BigDecimal("0.1")` 的区别，并用 `try-with-resources` 安全读取文件防句柄泄漏。
