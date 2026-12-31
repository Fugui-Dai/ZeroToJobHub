# Java SE 核心语言零基础到进阶（JDK 21 LTS）（34 课 + 2 附录）

> **一分钟学习坐标**
> - **现行基线**：JDK 21 LTS（主线教学）/ Java 25 LTS（2026 新项目评估）；企业老系统仍常见 JDK 8/11/17，应保留兼容矩阵。JDK 9+ 已移除 tools.jar，JDK 11+ 不再需要生成独立 JRE，现代项目无需手工配置 CLASSPATH。
> - **主线范围**：编译到运行双栏 → JDK / JRE / JVM → 栈 / 堆 / 元空间
> - **完成证据**：
> - **边界提醒**：

> **课程拆分说明**：本课**只讲纯净的 Java SE 语言核心**（不含 MyBatis/Spring）。想学数据库持久层请接 [《MyBatis 与 MyBatis-Plus 实战》](../mybatis-plus-orm-course/MyBatis与MyBatisPlus实战精通教程.html)；想看 100 课一站式老合集请看 [《Java 与 MyBatis（100 课合集）》](../java-mybatis-handbook/Java_MyBatis_零基础到求职全套教程.html)。## 阶段一：三端环境与基础语法（第 1–6 课）

### 第 1 课 `【零基础必修】` 3 分钟跑通第一个 Java 程序（Hello World）

刚学 Java 最怕一上来被 `JDK`、`JRE`、`JVM` 三个英文缩写吓退。其实你根本不用先背概念——写完一个 Java 程序，电脑只干两件事：

1. **翻译（编译）**：用 `javac` 把你写的 `.java` 文件，翻译成机器能懂的 `.class` 文件。
2. **执行（运行）**：用 `java` 命令把这份 `.class` 跑起来，屏幕上打印结果。

#### 第一步：写下你的第一个 Java 文件

先确认电脑已装好 JDK 21（若尚未安装，直接跳看第 2 课）。新建一个纯文本文件，**严格命名为 `Hello.java`**，粘贴下面 5 行：

```java
public class Hello {
    public static void main(String[] args) {
        System.out.println("你好，JDK 21！");
    }
}
```

打开终端，进入 `Hello.java` 所在文件夹，依次执行这两条命令（Windows PowerShell / macOS / Linux 通用）：

```bash
javac Hello.java
java Hello
```

#### 预期输出

```text
你好，JDK 21！
```

同时你会发现文件夹里多出了一个 `Hello.class`——那就是 `javac` 帮我们翻译好的中间文件（字节码）。

#### 新手最容易踩的 2 个报错现场

- **报错 1**：文件名写成 `hello.java`，但代码里写的是 `public class Hello`（大小写不一致）。
  - **报错信息**：`error: class Hello is public, should be declared in a file named Hello.java`。
  - **解决**：文件名必须和 `public class` 后面的类名**一字不差、大小写完全一致**。
- **报错 2**：运行时手滑多加了 `.class` 后缀（敲成 `java Hello.class`）。
  - **报错信息**：`错误: 找不到或无法加载主类 Hello.class`。
  - **解决**：记住口诀——**编译带 `.java`，运行只写类名 `java Hello`**！

> **主流开发工具 / IDE**：推荐使用 **IntelliJ IDEA**（Community / Ultimate；配合 JDK，亦可用 VS Code），**勿用系统记事本编写代码**。

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 工程规范（选读）</summary>

#### JDK、JRE、JVM 到底是什么关系？

用生活类比：**JVM（Java 虚拟机）就像各地通用的“同声传译员”**。Windows、macOS、Linux 语言不通，但 `javac` 先把 `.java` 翻译成统一的“国际标准乐谱”——`.class` 字节码；只要电脑装了对应系统的 JVM，就能演奏同一份 `.class`，这就是“一次编译，到处运行”。

- **JRE**：传译员 + 基础词典（运行时类库）
- **JDK**：开发者的全套工具箱（包含 JRE + `javac` 编译器 + 调试器等），写代码装 JDK 就够了

```text
JDK (开发工具包: javac / jdb / jar)
 └── JRE (运行环境: 核心类库 java.lang / java.util / java.io)
      └── JVM (虚拟机: 类加载 → 字节码执行/JIT → GC 垃圾回收)
```

#### JDK 版本演进速查（JDK 8 ~ JDK 25）

| 版本 | 类型 | 核心特征 |
| --- | --- | --- |
| JDK 8 | 历史 LTS | Lambda、Stream API、Optional、`java.time` |
| JDK 11 | LTS | `var`（10）、标准 `HttpClient`、移除 JavaFX/EE 模块 |
| JDK 17 | LTS | `record`、`sealed` 类、文本块、Switch 模式匹配预览 |
| JDK 21 | 主流 LTS | **虚拟线程（Virtual Threads）**、记录模式、序列化集合 |
| JDK 25 | 新一代 LTS | 持续演进，生产采用前核查 Spring/中间件官方支持矩阵 |

#### 标准 Maven / Gradle 工程目录树

```text
my-java-app/
├── pom.xml (或 build.gradle.kts)  # 构建与依赖管理
└── src/
    ├── main/java/com/example/     # 业务源码（包名对应目录层级）
    ├── main/resources/            # 配置文件（application.yml 等）
    └── test/java/com/example/     # 单元测试源码
```

#### 核心术语速查

- **字节码（`.class`）**：`javac` 编译出的跨平台中间指令。
- **`Classpath`**：JVM 查找类文件的搜索路径。
- **堆（Heap）vs 栈（Stack）**：`new` 出来的对象放在堆，方法里的局部变量放在栈。
- **值传递铁律**：Java 所有参数均为值传递（对象传递的是引用地址的拷贝）。

</details>

### 第 2 课 `【零基础必修】` 三端安装 JDK 21 LTS（Win / macOS / Linux）

- 刚跑通概念，下一步是把 Java 装进电脑。 主线教学和多数企业项目使用 **JDK 21 LTS（长期支持版）**；2026 年新建或升级项目还应评估 **Java 25 LTS**。 企业老系统仍常见 JDK 8/11/17，按项目兼容矩阵保留，不能为了追新一刀切升级；是否为已停更老版本购买商业支持，以对应发行版官方说明为准。

#### 最小安装与验证步骤

三端推荐直接用官方包管理器一键安装，最省心也不易下错版本：

```bash
# Windows (PowerShell 管理员模式)
winget install EclipseAdoptium.Temurin.21.JDK

# macOS (Homebrew)
brew install --cask temurin@21

# Linux (Ubuntu / Debian)
sudo apt update && sudo apt install -y openjdk-21-jdk

# 安装完毕后务必「重新打开」终端，验证版本号：
java -version
javac -version
```

**预期输出**（小版本号随安装日期可能更新）：

```text
openjdk version "21.0.5" 2024-10-15 LTS
OpenJDK Runtime Environment Temurin-21.0.5+11 (build 21.0.5+11-LTS)
OpenJDK 64-Bit Server VM Temurin-21.0.5+11 (mixed mode, sharing)
javac 21.0.5
```

*(只要看到 `21.x.x` 就说明成功！)*

#### 新手最容易踩的 2 个报错现场

- **报错 1**：装完没关掉旧终端，敲 `java -version` 依然提示“不是内部或外部命令”。
  - **解决**：关闭并重新打开终端窗口，让新的环境变量生效。
- **报错 2**：旧电脑里残留了 JDK 8，导致命令行和 IDE 版本打架。
  - **解决**：Windows 跑 `where java`、macOS/Linux 跑 `which -a java` 一眼锁定多版本冲突路径，清理旧 `JAVA_HOME` 即可。

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 工程规范（选读）</summary>

- **`JAVA_HOME`**：指向 JDK 的安装根目录（如 `C:\Program Files\Eclipse Adoptium\jdk-21.x`）。
- **`PATH`**：加入 `%JAVA_HOME%\bin`（macOS/Linux 为 `$JAVA_HOME/bin`），这样任意目录都能直接调用 `java`、`javac`、`jshell`，Maven / Gradle / IDEA 也会自动识别。

</details>

#### 2026 双轨基线：JDK 21 / 25 LTS 与企业老项目 JDK 8/11/17

- Java 的版本策略要同时服务两类现实：新建项目需要受支持的新 LTS，维护中的企业系统又不可能因为一门课就全部升级。
- 2026 年教学主线保留 **JDK 21 LTS**，新项目或计划升级的项目可以评估 **Java 25 LTS**；老系统常见的 JDK 8、11、17 仍要按现有框架、容器、IDE 和供应商支持合同保留，不能把“版本旧”直接等同于“必须删掉重写”。

| 场景 | 推荐基线 | 落地动作 |
|---|---|---|
| 教程练习与新服务 | JDK 21 LTS 为主，评估 Java 25 LTS | 构建工具锁 toolchain，CI 与开发机一致 |
| 仍由厂商支持的老系统 | 维持公司批准的 JDK 8/11/17 | 先补兼容性测试与安全补丁，再制定升级窗口 |
| 升级决策 | 以实际发行版生命周期为准 | 记录 JDK、GC、依赖与容器镜像的兼容矩阵 |

- 版本号不要只看本机 `java -version`：Maven 的 compiler release、Gradle 的 Java toolchain、容器基础镜像、CI Runner 和 IDE SDK 都要对齐。
- 小补丁号与商业支持期限以 Adoptium/Eclipse Temurin、Oracle 或其他实际发行版的官方生命周期页面为准；不要照抄博客里的安全版本猜测。 JDK 9+ 已移除 `tools.jar`，现代 JDK 11/17/21/25 也不再需要手工配置 `CLASSPATH` 或生成独立 JRE。
### 第 3 课 `【零基础必修】` 变量、8 大基本类型与 `BigDecimal` 算钱铁律

变量就像带标签的储物盒：Java 要求每个盒子在造出来时就写明能放什么东西（强类型）。

**先记住全书第一条财务铁律**：只要涉及钱、积分、税率，**绝对禁止用 `double`！**因为二进制写不尽 `0.1`，算账会凭空差出几厘钱——算钱必须用 **`BigDecimal`**，并且数字外面**一定要加双引号**。

#### 最小可跑示例

保存为 `MoneyDemo.java`，依次运行 `javac MoneyDemo.java` 和 `java MoneyDemo`：

```java
import java.math.BigDecimal;

public class MoneyDemo {
    public static void main(String[] args) {
        System.out.println(0.1 + 0.2);
        BigDecimal price = new BigDecimal("0.1");
        BigDecimal fee = new BigDecimal("0.2");
        System.out.println(price.add(fee));
    }
}
```

#### 预期输出

```text
0.30000000000000004
0.3
```

#### 新手最容易踩的 2 个报错现场

- **坑 1**：用了 `BigDecimal`，却手滑写成 `new BigDecimal(0.1)`（没加双引号，传了 `double`）。
  - **后果**：二进制误差原封不动带进了对象里，打印出来是 `0.10000000000000000555...`！
  - **解决**：金额构造永远带双引号 `new BigDecimal("0.1")`，或用 `BigDecimal.valueOf(0.1)`。
- **坑 2**：给 `long` 类型赋值超大整数（如手机号 `13800138000`）忘了加末尾 `L`，编译报错 `integer number too large`。正确写法是 `long phone = 13800138000L;`。

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 工程规范（选读）</summary>

Java 的 8 大基本类型分为 4 类：

| 分类 | 类型 | 说明与常用场景 |
| :--- | :--- | :--- |
| 整数 | `byte`、`short`、`int`、`long` | 默认用 `int`，超 21 亿用 `long` 且末尾加 `L` |
| 浮点小数 | `float`、`double` | 仅用于测量/科学计算，**严禁用于财务算钱** |
| 单字符 | `char` | 单个 Unicode 字符，用单引号如 `'A'` |
| 布尔真假 | `boolean` | 只有 `true` / `false` |

**进阶建议**：数据库中存储金额也常使用“整数分”（`long amountCents = 1990L` 代表 19.90 元），计算无误差且性能最高。

</details>

### 第 4 课 `【零基础必修】` `String` 不可变、`equals()` vs `==` 与 `StringBuilder`

在 Java 里，`String` 是一张“过塑封死的纸条”——一旦创建内容就不能原地修改，执行 `s = s + "a"` 时会在内存中创建新字符串对象再切换引用。

如果在 `for` 循环里拼一万次字符串，就会造出一万张废纸拖慢内存，此时必须换用“可反复擦写的白板” **`StringBuilder`**。

另一个头号考题是比相等：`==` 比的是**内存地址（是不是同一张物理纸）**，而 `equals()` 才是**逐字核对内容一不一样**。

```java
import java.util.Objects;

public class StringDemo {
    public static void main(String[] args) {
        String a = new String("admin");
        String b = "admin";
        System.out.println(a == b);               // false（不同对象地址）
        System.out.println("admin".equals(a));    // true（常量放左边防空指针）
        System.out.println(Objects.equals(a, b)); // true（两边都可能 null 时最安全）

        StringBuilder sb = new StringBuilder();
        for (int i = 1; i <= 3; i++) sb.append("第").append(i).append("项 ");
        System.out.println(sb.toString());
    }
}
```

**预期输出**：

```text
false
true
true
第1项 第2项 第3项 
```

**新手最容易踩的坑**：

- 写 `userInput.equals("admin")` 时，如果用户没传参导致 `userInput` 是 `null`，程序当场抛出 `NullPointerException` 崩溃。
- **养成条件反射**：把确定非空的字面量放左边 `"admin".equals(userInput)`，或者直接用 `Objects.equals(a, b)`。

### 第 5 课 `【零基础必修】` 流程控制（含现代 `switch` 表达式）与数组

程序默认从上往下一条道走到黑，流程控制就是给它装上“红绿灯（`if/else`）”、“分岔路口（`switch`）”和“跑圈计时器（`for` / `while`）”。

数组 `int[]` 则是一排连号的快递柜，长度定好后不能伸缩，靠从 `0` 开始的下标瞬间开柜。

在 JDK 21 中，**现代 `switch` 表达式**用箭头 `->` 直接返回值，彻底消灭了传统 `switch` 忘写 `break` 导致的贯穿 Bug。

```java
public class FlowDemo {
    public static void main(String[] args) {
        String role = "VIP";
        int discount = switch (role) {
            case "SVIP" -> 70;
            case "VIP"  -> 85;
            default     -> 100;
        };
        int[] scores = {92, 88, 95};
        int sum = 0;
        for (int s : scores) sum += s;
        System.out.println("折扣=" + discount + "%，总分=" + sum);
    }
}
```

**预期输出**：

```text
折扣=85%，总分=275
```

**新手最容易踩的坑**：

- 数组下标越界 `ArrayIndexOutOfBoundsException`！长度为 3 的数组合法下标只有 `0、1、2`，写 `i <= scores.length` 多了个 `=` 就会踩空报错。
- 只读遍历时优先用增强 `for (int s : scores)`，根本不给下标出错的机会。

### 第 6 课 `【零基础必修】` 方法、重载与值传递真相

方法就是把一段反复要干的活封装成“一键微波炉”——给它原料（参数），它按流程加热并端出成品（返回值）。

**重载（Overload）**则是同名方法支持不同规格的参数，比如 `pay(int cents)` 和 `pay(BigDecimal yuan)`，靠参数个数或类型区分。

**面试必问的值传递**：Java 里**永远只有值传递**！

- 传基本类型：复印一张纸，改复印件不影响原件。
- 传对象：复印的是“家门钥匙（引用地址）”——拿复制的钥匙进门换沙发（改属性）外面看得到，但把局部钥匙换成新房钥匙（`p = new Person()`）完全不影响外面。

```java
public class PassByValueDemo {
    static void tryChange(int[] arr) {
        arr[0] = 99;            // 拿着同一把钥匙改了房里的家具：外面可见！
        arr = new int[]{1, 2};  // 仅替换了形参自己的局部钥匙：不影响外面！
    }
    public static void main(String[] args) {
        int[] data = {10, 20};
        tryChange(data);
        System.out.println(data[0]);
    }
}
```

**预期输出**：

```text
99
```

**新手最容易踩的坑**：误以为在方法里写 `user = new User("新名字")` 能把调用方的变量换掉，结果外部变量还是原来的旧对象。想要“换新对象”给外部，老老实实通过 `return` 返回新对象让调用方接收。

## 阶段二：面向对象与现代 Java 建模（第 7–11 课）

> **承上启下**：阶段一掌握了变量、字符串、流程控制和方法；从这一课开始，我们把零散代码打包成“现实世界里的对象”，这是看懂 Spring / MyBatis 代码的必备地基。

### 第 7 课 `【核心必学】` 类、对象、封装、构造方法与 `static`

如果把盖房子当成写程序，**类（Class）就是建筑图纸，对象（Object）是用图纸真实盖出来的每一栋房子**。

- **封装**：把字段设为 `private`（水电藏墙里），只留 `public` 方法开关，避免余额被外部直接改成 `-9999`。
- **构造方法**：交房时的初始化流程。
- **`static`（静态）**：挂在“类”本身上的公共设施，不用先 `new` 对象就能用 `ClassName.xxx` 访问。

```java
public class Account {
    private static int totalCount = 0; // 全类共享的计数器
    private final String owner;
    private int balanceCents;

    public Account(String owner, int initCents) {
        this.owner = owner;
        this.balanceCents = Math.max(0, initCents); // 封装校验，防负数
        totalCount++;
    }
    public void deposit(int cents) { if (cents > 0) balanceCents += cents; }
    public static int getTotalCount() { return totalCount; }
    public static void main(String[] args) {
        Account a = new Account("小李", 500);
        a.deposit(200);
        System.out.println(a.owner + " 余额(分)=" + a.balanceCents + "，总开户=" + Account.getTotalCount());
    }
}
```

**预期输出**：

```text
小李 余额(分)=700，总开户=1
```

- **新手最容易踩的坑**：在 `static` 静态方法（比如 `main`）里直接访问非静态的实例变量，编译器马上红线报错 `non-static variable cannot be referenced from a static context`——因为静态方法启动时可能还没 `new` 出任何对象，不知道你要读哪栋房子的属性。

### 第 8 课 `【核心必学】` 继承、多态、抽象类 vs `interface` 接口

**继承（`extends`）**是“父子血缘关系”，Java 只允许单继承（一个亲爹）；而 **接口（`interface`）**是“职业技能证书”，可以同时多实现 `implements`。

**多态**则是老板只喊一句“发通知！”，具体走短信、邮件还是钉钉，调用方不用写一堆 `if/else` 操心。

架构界铁律：**组合优于继承，优先面向接口编程**——能靠注入接口完成的功能，尽量别拉出四五层深继承树把自己绕晕。

```java
interface Notifier {
    void send(String msg);
}
class SmsNotifier implements Notifier {
    public void send(String msg) { System.out.println("[短信] " + msg); }
}
class EmailNotifier implements Notifier {
    public void send(String msg) { System.out.println("[邮件] " + msg); }
}
public class PolyDemo {
    static void alert(Notifier n, String text) { n.send(text); } // 只依赖接口
    public static void main(String[] args) {
        alert(new SmsNotifier(), "服务器恢复");
        alert(new EmailNotifier(), "账单已生成");
    }
}
```

**预期输出**：

```text
[短信] 服务器恢复
[邮件] 账单已生成
```

**新手最容易踩的坑**：为了少写两行复用代码，强行让毫不相干的类去 `extends` 父类（比如让 `OrderService` 继承 `DateUtils`），导致父类一改全线受牵连；记住：**只有真正满足“A 是 B 的一种（is-a）”时才用继承，工具复用一律靠组合或静态方法**。

### 第 9 课 `【核心必学】` 现代 Java 特性：`record` 与 `sealed` 类

老派 Java 常被吐槽：“写个只存 3 个字段的数据包，要手写 60 行 `private` 字段、构造方法、`getter`、`equals`、`hashCode` 和 `toString`。”

JDK 17/21 的 **`record`（记录类）**彻底终结了这种体力活——它像一张不可篡改的“快递电子面单”，一行代码自动生成全套方法。

再配合 **`sealed`（密封类/接口）**，相当于在门口贴告示：“本业务只承认 `PayOk` 和 `PayFail` 两种结果”，写 `switch` 时编译器能帮你盯紧有没有漏掉分支。

```java
sealed interface PayResult permits PayOk, PayFail {}
record PayOk(String orderId, int cents) implements PayResult {}
record PayFail(String reason) implements PayResult {}

public class RecordDemo {
    public static void main(String[] args) {
        PayResult res = new PayOk("ORD-1001", 9900);
        String msg = switch (res) {
            case PayOk ok   -> "支付成功：" + ok.orderId() + "，金额(分)=" + ok.cents();
            case PayFail f  -> "支付失败：" + f.reason();
        };
        System.out.println(msg);
    }
}
```

**预期输出**：

```text
支付成功：ORD-1001，金额(分)=9900
```

**新手最容易踩的坑**：习惯性去敲 `ok.getOrderId()` 找 getter，结果编译报错——`record` 的访问器直接叫**字段同名方法**（`ok.orderId()`），没有 `get` 前缀；同时 `record` 字段天生 `final`，想“修改”必须 `new` 一个新实例。

### 第 10 课 `【核心必学】` `equals()` 与 `hashCode()` 必须成对重写铁律

把 `HashMap` / `HashSet` 想象成一座大图书馆：

- **`hashCode()`** 决定这本书放进**哪一排书架（桶号）**。
- **`equals()`** 是走到那一排书架后，翻开核对**是不是同一本书**。

Java 强制规定：**如果两个对象 `equals()` 相等，它们的 `hashCode()` 必须完全相同**。只重写 `equals()` 忘了 `hashCode()`，找书时压根没去那个书架，直接返回 `null`。

```java
import java.util.*;

class UserKey {
    final long id;
    UserKey(long id) { this.id = id; }
    @Override public boolean equals(Object o) {
        return o instanceof UserKey k && this.id == k.id;
    }
    @Override public int hashCode() {
        return Long.hashCode(id); // 删掉此方法，下面 map.get 会返回 null！
    }
    public static void main(String[] args) {
        Map<UserKey, String> map = new HashMap<>();
        map.put(new UserKey(7L), "架构师");
        System.out.println(map.get(new UserKey(7L)));
    }
}
```

**预期输出**：

```text
架构师
```

**新手最容易踩的坑**：一是只改 `equals` 不改 `hashCode` 导致 `HashSet` 去重失效；二是把放进 `HashMap` 当 Key 的对象字段后来又改了值，导致 `hashCode` 变了，对象彻底在集合里“失联”且引发内存泄漏。日常写数据 Key 首选 `record`（不可变且自动成对生成）。

### 第 11 课 `【核心必学】` 异常处理最佳实践（绝不空 `catch` 吞错）

程序跑在真实世界里，网络会断、文件会丢、用户会瞎输，异常机制就是给代码装上“急诊分诊台”：

- **`Error`**：内存彻底爆了这类严重故障，别硬拦。
- **受检异常**（如 `IOException`）：编译器强制你必须处理。
- **非受检 `RuntimeException`**（如 `IllegalArgumentException`）：参数或逻辑错误。

处理文件、数据库连接等外部资源时，一定要用 **`try-with-resources`**——像商场自动感应门，不管正常走出还是摔跤抛异常，出门都会自动关严实。

```java
import java.io.*;

public class TryResourceDemo {
    static int parsePort(String raw) {
        int port = Integer.parseInt(raw);
        if (port < 1 || port > 65535) throw new IllegalArgumentException("端口越界: " + port);
        return port;
    }
    public static void main(String[] args) {
        try (var reader = new BufferedReader(new StringReader("8080"))) {
            System.out.println("合法端口=" + parsePort(reader.readLine()));
        } catch (IOException | IllegalArgumentException e) {
            System.err.println("配置读取失败: " + e.getMessage()); // 绝不空 catch！
        }
    }
}
```

**预期输出**：

```text
合法端口=8080
```

- **新手最容易踩的坑**：为了消除红色波浪线，顺手写下 `catch (Exception e) {}`（空块把报错生吞了），或者只写 `e.printStackTrace()` 后继续往下执行，结果程序表面没崩、数据全错，半夜排查日志一条线索都没有！ 记住：**抓到异常要么记录完整堆栈并做降级，要么包装成业务异常往上抛**。

## 阶段三：集合、泛型、函数式与 IO（第 12–17 课）

> **承上启下**：前面学会了用类与对象建模，接下来学习装下成千上万个对象的“弹性容器”（集合框架），以及优雅处理数据、时间与文件的日常工具。

### 第 12 课 `【核心必学】` `List` 选型：`ArrayList` vs `LinkedList`

数组长度定死了不好用，`List` 就是“会自动扩容的弹性清单”。面试常问 `ArrayList` 和 `LinkedList` 怎么选——**现实工程里 95% 以上场景都该直接选 `ArrayList`！**

- **`ArrayList`**：紧紧挨在一起的一排座位，CPU 缓存顺手读一整排，随机查第 500 号快如闪电。
- **`LinkedList`**：像寻宝游戏，每个节点只写着下一个在哪，中间插删光寻路就慢，内存还更碎。

```java
import java.util.*;

public class ListDemo {
    public static void main(String[] args) {
        List<String> tasks = new ArrayList<>(List.of("写代码", "摸鱼", "发版"));
        tasks.removeIf(t -> t.equals("摸鱼")); // 安全删除元素标准写法
        tasks.add("复盘");
        System.out.println(tasks);
    }
}
```

**预期输出**：

```text
[写代码, 发版, 复盘]
```

**新手最容易踩的坑**：

- 一边用 `for (String t : tasks)` 遍历一边调用 `tasks.remove(t)`，当场炸出 `ConcurrentModificationException`！务必改用 **`tasks.removeIf(...)`** 或显式 `Iterator.remove()`。
- `List.of(...)` 创建的是不可变列表，直接 `.add()` 会报 `UnsupportedOperationException`。

### 第 13 课 `【核心必学】` `HashMap` 底层原理与并发坑

`HashMap` 是 Java 最常用的键值集合，像“一排带编号的储物柜（数组）”。

存 `key -> value` 时先算哈希值定柜号；撞柜（哈希冲突）就挂成**链表**；JDK 8+ 当同一柜子超过 8 个元素且总柜子达到 64 时，自动升级成**红黑树**防止查找变慢。

**切记**：普通 `HashMap` **不是线程安全的**，多线程同时写入会丢数据或触发异常。

```java
import java.util.concurrent.ConcurrentHashMap;

public class MapDemo {
    public static void main(String[] args) {
        var counter = new ConcurrentHashMap<String, Integer>();
        counter.merge("click", 1, Integer::sum); // 原子累加，线程安全！
        counter.merge("click", 1, Integer::sum);
        System.out.println("点击次数=" + counter.get("click"));
    }
}
```

**预期输出**：

```text
点击次数=2
```

**新手最容易踩的坑**：

- 在多线程场景（如 Spring Controller 成员变量缓存）直接用普通 `HashMap`，必须换 **`ConcurrentHashMap`**。
- 先 `if (map.containsKey(k))` 再 `map.put(k, map.get(k) + 1)` 两步不原子，改用 `merge` 或 `compute` 一步到位。

### 第 14 课 `【核心必学】` 泛型（类型擦除）与 PECS（`? extends` / `? super`）

泛型 `<T>` 像给快递箱贴“仅限生鲜”或“仅限图书”的标签：没有泛型时，`List` 什么都能塞，取出强转容易在运行时炸出 `ClassCastException`。

**类型擦除**：泛型标签主要给编译器看，编译成 `.class` 后会被擦成 `Object`。

通配符记一句 **PECS 口诀（Producer Extends, Consumer Super）**：只往外**读（生产）**用 `? extends Number`，只往里**写（消费）**用 `? super Integer`。

```java
import java.util.*;

public class GenericDemo {
    // 只读不写（生产者）：接受 List<Integer>、List<Double> 等所有数字列表
    static double sum(List<? extends Number> nums) {
        double total = 0;
        for (Number n : nums) total += n.doubleValue();
        return total;
    }
    public static void main(String[] args) {
        System.out.println(sum(List.of(10, 20, 30)));
        System.out.println(sum(List.of(1.5, 2.5)));
    }
}
```

**预期输出**：

```text
60.0
4.0
```

**新手最容易踩的坑**：以为 `Integer` 是 `Number` 的子类，所以 `List<Integer>` 就能直接传给要求 `List<Number>` 的参数，结果编译直接报错！因为泛型默认不支持协变（否则别人往你的整数列表里塞个小数就乱套了），必须按读写需求加上 `? extends` 或 `? super`。

### 第 15 课 `【核心必学】` Lambda、`Stream API` 与 `Optional`

传统处理集合总要写一堆 `for` 循环和临时列表。**Lambda** 可以把“一小段行为”当参数传进去。

**`Stream API`** 像工厂流水线：原料进场 → 筛选（`filter`）→ 变形（`map`）→ 打包出厂（`toList()`），读起来像英语句子。

**`Optional`** 则是“可能为空的礼盒”，逼调用方拆盒前先想好没东西时怎么办。

```java
import java.util.*;

public class StreamDemo {
    static Optional<String> findVip(List<String> names) {
        return names.stream().filter(n -> n.startsWith("VIP_")).findFirst();
    }
    public static void main(String[] args) {
        var list = List.of(" tom ", "alice", "VIP_bob");
        var clean = list.stream()
                .map(String::trim)
                .filter(s -> s.length() > 3)
                .map(String::toUpperCase)
                .toList(); // JDK 16+ 简洁终止操作
        System.out.println(clean);
        System.out.println(findVip(list).orElse("无VIP"));
    }
}
```

**预期输出**：

```text
[ALICE, VIP_BOB]
VIP_bob
```

**新手最容易踩的坑**：

- `Optional` 的最佳位置**仅仅是方法返回值**，别塞进实体类字段或方法参数。
- 拿到 `Optional` 别直接调 `.get()`（空的照样抛 `NoSuchElementException`），改用 `.orElse(...)` / `.orElseThrow(...)`。

### 第 16 课 `【核心必学】` 日期时间新标准：`java.time`（告别老 `Date` / `SimpleDateFormat`）
#### 核心内容

**一句话：java.time（告别老 Date / SimpleDateFormat）。**

老版 `Date` 和 `SimpleDateFormat` 是著名的历史坑：月份从 0 开始，且**多线程下绝对不安全**，高并发格式化会串年份！

从 JDK 8 起的 **`java.time`** 彻底重做了时间体系，所有对象**不可变且天生线程安全**：

- 本地日期用 `LocalDate`，本地日期时间用 `LocalDateTime`
- 跨时区时间戳用 `Instant`，格式化统一用 **`DateTimeFormatter`**

```java
import java.time.*;
import java.time.format.DateTimeFormatter;

public class TimeDemo {
    private static final DateTimeFormatter FMT = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm");
    public static void main(String[] args) {
        LocalDateTime now = LocalDateTime.of(2026, 12, 26, 18, 30);
        LocalDateTime deadline = now.plusDays(7); // 返回新对象，原 now 不变
        System.out.println("开始=" + now.format(FMT) + "，截止=" + deadline.format(FMT));
    }
}
```

**预期输出**：

```text
开始=2026-12-26 18:30，截止=2027-01-02 18:30
```

**新手最容易踩的坑**：

- 调了 `now.plusDays(7);` 忘了接返回值！`java.time` 对象不可变，加减操作都会返回**新对象**。
- `DateTimeFormatter` 里误写大写 `YYYY`（周历年），年底跨周会莫名多一年——永远用小写 **`yyyy`**。

#### 2026 日期时间审查：`DateTimeFormatter` 替代旧 `SimpleDateFormat`

- `Date` 与 `SimpleDateFormat` 属于旧 API：`SimpleDateFormat` 在多线程共享时可能出现格式化结果串值，月份从 0 开始、格式化器可变等历史负担也不适合新代码。
- 新项目统一用 `java.time`，格式化器使用不可变、线程安全的 `DateTimeFormatter`；如果必须与老接口互操作，在边界转换成 `Instant`，不要把旧对象扩散进业务模型。

```java
import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
import java.util.Locale;

private static final DateTimeFormatter DAY =
        DateTimeFormatter.ofPattern("yyyy-MM-dd", Locale.ROOT);

LocalDate day = LocalDate.parse("2026-12-31", DAY);
```

- 格式化与解析都要明确时区、地区与异常策略：日志统一 ISO 格式，面向用户的日期按地区显示，`DateTimeParseException` 要转成可理解的参数错误。
- 代码评审看到共享静态 `SimpleDateFormat`（旧 API，线程不安全）、缺地区参数的 `Date` 格式化和用时间比较做排序时，应要求改用 `LocalDate`/`ZonedDateTime`、`DateTimeFormatter` 与明确的 `Clock`；这不是“旧写法也还行”的风格问题，而是并发安全和可维护性问题。
### 第 17 课 `【核心必学】` 文件 IO、`Path/Files` 与 UTF-8 编码
#### 核心内容

**一句话：文件 IO、Path/Files 与 UTF-8 编码。**

老式 Java 读文件要套三四层流，现代 Java（NIO.2）用 **`Path` + `Files`** 黄金组合：

- **`Path`**：自动适配 Windows `\` 和 Linux `/` 的地址门牌号。
- **小文件**：`Files.readString` / `Files.writeString`。
- **大日志**：`Files.lines()` 按行流式读取，绝不撑爆内存。**一律显式传 `StandardCharsets.UTF_8`！**

```java
import java.nio.charset.StandardCharsets;
import java.nio.file.*;

public class FileDemo {
    public static void main(String[] args) throws Exception {
        Path file = Path.of("demo_notes.txt");
        Files.writeString(file, "第一行：Java 21\n第二行：UTF-8 不乱码\n", StandardCharsets.UTF_8);
        try (var lines = Files.lines(file, StandardCharsets.UTF_8)) {
            lines.forEach(System.out::println);
        }
        Files.deleteIfExists(file);
    }
}
```

**预期输出**：

```text
第一行：Java 21
第二行：UTF-8 不乱码
```

**新手最容易踩的坑**：

- `Files.lines()` 没包在 `try-with-resources` 里，文件句柄一直占着，Windows 下删文件直接报错被占用。
- 硬拼 `"C:\\dir\\" + name` 且不传 UTF-8，换台电脑中文变“锟斤拷”。用 `Path.of("dir", name)` + `StandardCharsets.UTF_8` 彻底免疫。

#### 深度补强：对象序列化与 `serialVersionUID` 的兼容边界

- 文件读写不只有文本。 把对象保存成字节流、通过网络传给另一台 JVM，叫对象序列化；反过来恢复对象叫反序列化。 Java 原生方案是让类实现 `Serializable`，再用 `ObjectOutputStream` 与 `ObjectInputStream` 读写。
- 它适合受控进程之间的短期快照，不应直接拿来充当公开 API、长期归档格式或跨语言协议。

- `serialVersionUID` 是这条字节流的“版本约定号”。 如果发送端与接收端的类同名、字段看似一样，但版本号不同，反序列化会抛 `InvalidClassException`。 没有显式声明时，编译器会根据类名、接口、字段、方法等签名计算一个值；换一个编译器、增删一个 private 方法都可能让结果变化。
- 因此生产代码应明确写：

```java
import java.io.Serializable;

public final class OrderSnapshot implements Serializable {
    private static final long serialVersionUID = 1L;
    private final long orderId;
    private final String status;

    public OrderSnapshot(long orderId, String status) {
        this.orderId = orderId;
        this.status = status;
    }
}
```

- 版本号一致只表示“可以尝试按字段名和类型匹配”，不保证任意改动都兼容。 给类新增可忽略字段通常能读旧数据；删除字段会丢失信息；把 `int` 改成 `long`、把字段类型换成不兼容类型，旧流仍可能失败。
- `transient` 字段不会写入流，`static` 字段属于类而不是对象；敏感信息即使序列化也应先脱敏或加密，不能把密码、令牌和完整身份证号直接写进磁盘。

反序列化还是攻击面：恶意字节流可能构造出绕过构造器校验的对象，或借深嵌套、超大集合拖垮内存。只接收可信来源，并在入口限制类白名单、对象深度与数组长度，例如使用 `ObjectInputFilter`；更好的做法是改用带显式字段、长度上限和版本规则的 JSON、Protobuf 等协议。对比表如下：

| 方案 | 适合场景 | 主要代价 | 关键判断 |
|---|---|---|---|
| Java 原生序列化 | 同一受控应用内的短期对象快照 | 类型耦合强，兼容规则隐式，反序列化风险高 | 必须锁版本、限来源、做白名单 |
| JSON | 调试友好、跨语言、字段可演进 | 体积较大，类型与精度要约定 | 金额用字符串或十进制字段 |
| Protobuf 等 IDL 协议 | 跨服务、强契约、高性能传输 | 需要 schema 与代码生成 | 字段编号不能随意复用或删除 |

验证时不要只测试“今天能反序列化”。保存一份旧版本字节流，再用新版本代码反复读取，才能发现版本兼容问题；日志里也不应打印完整序列化内容，以免泄露业务数据。
## 阶段四：并发编程、JVM 与工程进阶（第 18–24 课）

> **承上启下**：前面写的都是单线程顺序程序。真正上线后，成百上千个用户会同时请求你的服务——这一阶段带你搞定并发安全、JDK 21 虚拟线程、JVM 排查与完整 CLI 项目。

### 第 18 课 `【进阶精通】` 线程安全三要素、原子类、`synchronized` 与 `ReentrantLock`

多线程就像多个厨师共用同一口锅和账本，不定规矩就会撞出**三大并发顽疾**：

- **原子性**：`count++` 分读、加、写三步，两人同时读到 10 都写回 11，少算一次。
- **可见性**：A 改了数据还在 CPU 缓存里，B 根本看不见。
- **有序性**：指令重排导致执行顺序出人意料。

#### 工具按轻重选

简单计数用无锁 **`AtomicInteger`**；代码块互斥用 **`synchronized`**；需要超时/可中断锁再上 **`ReentrantLock`**。

```java
import java.util.concurrent.atomic.AtomicInteger;

public class ConcurrencyDemo {
    public static void main(String[] args) throws InterruptedException {
        var safeCount = new AtomicInteger(0);
        Runnable task = () -> { for (int i = 0; i < 10_000; i++) safeCount.incrementAndGet(); };
        Thread t1 = new Thread(task), t2 = new Thread(task);
        t1.start(); t2.start(); t1.join(); t2.join();
        System.out.println("精确结果=" + safeCount.get());
    }
}
```

**预期输出**：

```text
精确结果=20000
```

- **新手最容易踩的坑**：用了 `ReentrantLock` 的 `lock()` 却把 `unlock()` 写在普通代码末尾而没放进 `finally` 块——一旦中间抛了异常，这把锁就永远解不开，后面所有线程全死等卡死！ 记死：**`lock()` 紧跟 `try { ... } finally { lock.unlock(); }`**。

#### 深度补强：`ThreadLocal` 的副本、泄漏与线程池串值

`ThreadLocal` 给每个线程保存一份独立值，让请求上下文、日期格式化器或链路追踪编号不必层层传参。它不是“一个键对应一个全局变量”，而是每个 `Thread` 对象内部都有一个 `ThreadLocalMap`，键是 `ThreadLocal` 的弱引用，值是对业务的强引用：

```text
一个线程 Thread
  │
  ▼
┌────────────────────────────┐
│ ThreadLocalMap             │
│ key: ThreadLocal（弱引用） │
│ value: 当前线程的值        │
└────────────────────────────┘
  │ threadLocal.remove()
  ▼
当前线程中的条目被清理
```

- 弱引用的含义是：当业务代码不再持有某个 `ThreadLocal` 对象时，键可以被回收；但只要线程还活着，Map 里的值仍可能被强引用住。 线程池里的工作线程长期存在，于是旧值就会随着线程复用被带到下一个请求。
- 代码如果只调用 `set(...)` 而不在 `finally` 中 `remove()`，可能造成内存泄漏，也可能造成用户身份、租户、追踪 ID 串到另一个用户的请求。 最稳妥的写法是：

```java
private static final ThreadLocal<String> REQUEST_ID =
        new ThreadLocal<>();

try {
    REQUEST_ID.set(requestId);
    handle();
} finally {
    REQUEST_ID.remove();
}
```

- `InheritableThreadLocal` 只在创建子线程时复制值，适合线程创建边界可预测的场景；线程池中的线程往往早已创建，之后提交任务不会再自动复制父线程上下文。
- `TransmittableThreadLocal` 一类方案会用捕获与回放机制补线程池场景，但会增加上下文传播、异步框架和清理时机的复杂度，应明确由谁捕获、谁恢复、谁清理。 对于虚拟线程，也不能把 `ThreadLocal` 当成跨任务共享变量；大量任务各自持有大对象仍会占用内存。

- `ThreadLocal` 不适合做高并发共享缓存，也不是权限校验的替代品。 它是线程作用域中的上下文槽位：请求入口设置，调用链中使用，出口必须清理。
- 排查串值时，在入口和出口打印线程名、请求 ID 与哈希值，确认“设置与清理成对”，再检查线程池、异步回调、`CompletableFuture` 和消息消费者是否复用同一工作线程。 只要线程还在池里，没清理的上下文就仍在场。

#### 深度补强：AQS 的状态、等待队列与 Condition

- `AbstractQueuedSynchronizer`（AQS）是 `ReentrantLock`、`Semaphore`、`CountDownLatch`、读写锁等同步器的共同骨架。
- 它把最难的两件事集中处理：用一个 `volatile int state` 表示同步状态，用一个 CLH 变体等待队列管理抢不到锁的线程；子类只需回答“什么状态算获取成功”“释放后如何更新状态”，不必自己写完整的排队和阻塞协议。

```text
线程 acquire()
  │ tryAcquire() 成功？──是──▶ 继续执行
  │ 否
  ▼
┌──────────────────────┐
│ FIFO 等待队列（节点）│
│ park 等待前驱释放    │
└──────────────────────┘
  │ release() / unpark
  ▼
再次竞争，失败则继续等待
```

- 独占同步器通常实现 `tryAcquire` 与 `tryRelease`，共享同步器实现 `tryAcquireShared` 与 `tryReleaseShared`。
- `ReentrantLock` 把 state 当作持有计数，重入一次加一；`Semaphore` 把 state 当作可用许可数；`CountDownLatch` 把 state 当作尚未完成的计数。 它们行为不同，因为对 state 的约定不同，而不是因为 AQS 暗中有多套锁。

`Condition` 也必须运行在这套锁协议上。调用 `await()` 前要先持有锁；等待时释放锁、进入条件队列，被 `signal()` 唤醒后重新竞争锁，所以醒来后必须在循环里重新检查条件：

```java
lock.lock();
try {
    while (!ready) {
        condition.await();
    }
    consume();
} finally {
    lock.unlock();
}
```

- 循环不是形式主义：`await()` 可能在条件仍不满足时返回，叫虚假唤醒；多个等待者被唤醒后也只有一部分能继续推进。 `signal()` 只是把等待者从条件队列转回同步队列，不会让被唤醒线程立刻越过锁。 忘记 `unlock()`、在未加锁时 `await()`、把 `tryAcquire` 实现成长时间阻塞，都会破坏协议。

- 公平锁与非公平锁的取舍也在这里：非公平模式允许新来的线程在有锁可用时先尝试，吞吐往往更高，但可能让排队者等待更久；公平模式按队列顺序分配，延迟更可预测，吞吐可能下降。 AQS 解决的是同步器基础设施，不替你决定业务锁粒度、超时、可重入性和跨进程一致性。
- 生产代码优先用 `ReentrantLock`、`Semaphore` 等成熟实现，只有需要自定义语义时才继承 AQS，并为中断、超时、取消和异常路径写验证用例。
### 第 19 课 `【进阶精通】` 线程池 `ThreadPoolExecutor` 与 JDK 21 虚拟线程（Virtual Threads）

每来一个请求就 `new Thread()`，像餐厅每来一桌客人就临时招个厨师——开销极大，客流一猛直接 OOM。

**线程池**养一支固定团队 + 排队区；但传统平台线程 1:1 绑定操作系统线程，几千个就吃光内存。

**JDK 21 虚拟线程（Virtual Threads）**像极轻量的“影分身”，遇阻塞 IO 自动让出底座平台线程，单机轻松扛数十万并发 IO！

```java
import java.util.concurrent.*;

public class VirtualThreadDemo {
    public static void main(String[] args) throws Exception {
        try (var executor = Executors.newVirtualThreadPerTaskExecutor()) {
            Future<String> f = executor.submit(() -> {
                Thread.sleep(50); // 模拟网络 IO 阻塞，不霸占 OS 线程
                return "完成于 " + Thread.currentThread();
            });
            System.out.println(f.get());
        }
    }
}
```

**预期输出**（编号随机）：

```text
完成于 VirtualThread[#21]/runnable@ForkJoinPool-1-worker-1
```

**新手最容易踩的坑**：

- 传统线程池切忌直接调 `Executors.newFixedThreadPool`（队列默认无界 `Integer.MAX_VALUE`，积压撑爆内存）或 `newCachedThreadPool`（线程无上限）；请显式 `new ThreadPoolExecutor(...)` 配有界队列。
- JDK 21+ 高并发 IO 优先用虚拟线程，且**不要池化虚拟线程**（用完即弃）。

### 第 20 课 `【进阶精通】` `CompletableFuture` 异步编排

做饭时别傻等米饭熟了再切菜；电饭煲煮饭的同时去炒菜，两边都好了一起上桌。

**`CompletableFuture`** 就是 Java 的“并行编排指挥官”：同时查余额、优惠券、库存，再用 `thenCombine` 或 `allOf` 汇总，把 `200+200+200=600ms` 压到 `200ms`。

```java
import java.util.concurrent.*;

public class AsyncDemo {
    public static void main(String[] args) {
        var userFuture = CompletableFuture.supplyAsync(() -> "用户:小王");
        var scoreFuture = CompletableFuture.supplyAsync(() -> 980);
        String summary = userFuture
                .thenCombine(scoreFuture, (u, s) -> u + " | 积分:" + s)
                .exceptionally(ex -> "降级数据: " + ex.getMessage())
                .join();
        System.out.println(summary);
    }
}
```

**预期输出**：

```text
用户:小王 | 积分:980
```

**新手最容易踩的坑**：`supplyAsync` 不传自定义线程池时全挤在 `ForkJoinPool.commonPool()`（线程数约等于 CPU 核数）。里面一旦跑慢 SQL 或慢 HTTP，全系统会被堵死！IO 密集异步务必传入专用线程池或虚拟线程执行器。

### 第 21 课 `【核心必学】` 反射、注解与动态代理（Spring/MyBatis 的魔法底座）

初学者看 Spring 的 `@Autowired`、`@Transactional` 总觉得像变魔术，撕开幕布底座就三件套：

- **注解（Annotation）**：贴在类/方法上的“便利贴标签”（本身不干活）。
- **反射（Reflection）**：运行时的“X 光透视镜”，能读取任意类的字段、方法与便利贴并动态调用。
- **动态代理（Proxy）**：“明星经纪人”——在目标方法前后偷偷帮你开事务、打日志、查缓存。

```java
import java.lang.annotation.*;
import java.lang.reflect.*;

@Retention(RetentionPolicy.RUNTIME)
@interface AuditLog { String value(); }

public class ReflectDemo {
    @AuditLog("扣款操作")
    public void pay() { System.out.println("执行真实扣款..."); }

    public static void main(String[] args) throws Exception {
        Method m = ReflectDemo.class.getMethod("pay");
        if (m.isAnnotationPresent(AuditLog.class)) {
            System.out.println("[拦截标签] " + m.getAnnotation(AuditLog.class).value());
        }
        m.invoke(new ReflectDemo());
    }
}
```

**预期输出**：

```text
[拦截标签] 扣款操作
执行真实扣款...
```

**新手最容易踩的坑**：自定义注解时忘了加 `@Retention(RetentionPolicy.RUNTIME)`！Java 注解默认保留策略是 `CLASS`，运行起来后就被 JVM 丢掉了，反射调用 `getAnnotation(...)` 永远返回 `null`，排查半天还以为反射坏了。

### 第 22 课 `【进阶精通】` JVM 内存结构（堆/栈/元空间）与双亲委派类加载
#### 核心内容

**一句话：JVM 内存结构（堆/栈/元空间）与双亲委派类加载。**

拿一家书房类比 JVM 内存最清楚：

- **堆（Heap）**：大家共用的大仓库，几乎所有 `new` 出来的对象都在这儿，也是垃圾回收主战场。
- **虚拟机栈（Stack）**：每个线程私有的“工作桌面”，每次调方法放一张栈帧便签记局部变量，返回即撕掉。
- **元空间（Metaspace）**：存类的图纸（元数据），用本地内存。

**双亲委派机制**就是“遇事先问老领导”：加载 `java.lang.String` 时先逐层汇报给顶级启动类加载器，防止山寨 `String` 偷换核心库。

```java
public class JvmMemDemo {
    public static void main(String[] args) {
        Runtime rt = Runtime.getRuntime();
        long maxMb = rt.maxMemory() / (1024 * 1024);
        long freeMb = rt.freeMemory() / (1024 * 1024);
        System.out.println("堆最大可用(MB)=" + maxMb + "，当前空闲(MB)=" + freeMb);
        System.out.println("String 加载器=" + String.class.getClassLoader());
        System.out.println("本类加载器=" + JvmMemDemo.class.getClassLoader());
    }
}
```

**预期输出**（内存数值随机器不同）：

```text
堆最大可用(MB)=4096，当前空闲(MB)=240
String 加载器=null
本类加载器=jdk.internal.loader.ClassLoaders$AppClassLoader@3fee733d
```

**新手最容易踩的坑**：分不清这两种溢出报错的根因——

- **`StackOverflowError`（栈溢出）**：写了没出口的死递归，把线程“桌面”叠穿。
- **`OutOfMemoryError: Java heap space`（堆溢出）**：往 `static List` 死命塞对象不释放，把大仓库塞满。

#### 深度补强：SPI 与 `ServiceLoader` 如何发现实现

SPI（Service Provider Interface）把“能力接口”和“具体实现”分开：核心模块只编译接口，运行时再去 classpath 或模块路径寻找实现。JDBC 是最典型的例子：应用面向 `java.sql.Driver` 编程，具体数据库驱动由厂商提供，核心代码不依赖某一家实现。

传统写法是在提供方的 `META-INF/services/接口全限定名` 文件中写实现类全名，一行一个；JDK 9 之后也可以在模块描述符里用 `provides 接口 with 实现` 声明，消费方用 `uses 接口` 声明需求。加载入口是 `ServiceLoader.load(接口.class)`：

```java
ServiceLoader<PaymentChannel> loader =
        ServiceLoader.load(PaymentChannel.class);
for (PaymentChannel channel : loader) {
    System.out.println(channel.name());
}
```

- `ServiceLoader` 是迭代式、延迟加载的：遍历到某个提供方时才会实例化它，实现类通常需要 public 无参构造器。 多个提供方的遍历顺序没有跨环境保证，也不能把“找到一个实现”当成“只有一个实现”。
- 如果要在加载前筛选，可用 JDK 9+ 的 `ServiceLoader.stream()` 查看 `Provider.type()`，再按配置选择；配置文件或业务路由应显式决定优先级，不要依赖文件扫描的偶然顺序。

- SPI 的常见坑是类加载器隔离。 Web 容器、插件系统或热部署框架可能有父加载器与子加载器，`ServiceLoader.load(...)` 默认使用线程上下文类加载器；换线程后发现服务“消失”，先检查上下文类加载器和打包位置，而不是盲目复制实现类。
- 多个 jar 重复提供同一个服务类还会造成“同名类来自不同加载器”的 `ClassCastException`，排查时要看类身份不仅看类名。

- 还要区分“发现实现”和“安全授权”。 SPI 只解决扩展点发现，不验证提供方是否可信。 插件系统中的实现代码拥有调用方授予的进程权限，必须限制可加载目录或包名、校验签名与版本，并把失败隔离为可观测的降级，而不是让任意第三方 jar 借用接口名称进入核心链路。
- 接口一旦公开，就被插件当成契约；删方法、改语义会破坏所有提供方，因此扩展点要小、稳定、带版本边界。
### 第 23 课 `【进阶精通】` GC 垃圾回收直觉（`G1` / `ZGC`）与 OOM 排查

Java 的 **GC（垃圾回收器）**像自动保洁阿姨：从栈变量、静态变量等“根节点（GC Roots）”出发，**连不上的对象就是垃圾**，定期回收。

- **G1 GC**（JDK 21 默认）：把大堆切成小格子，优先扫垃圾最多的格子，兼顾吞吐与低停顿。
- **分代 ZGC**（`-XX:+UseZGC -XX:+ZGenerational`）：延迟极苛刻场景首选，停顿压到亚毫秒级。

```bash
# 生产启动必加的“事发黑匣子”参数：发生 OOM 时自动把堆快照存盘，方便事后复盘
java -Xms256m -Xmx512m \
     -XX:+HeapDumpOnOutOfMemoryError \
     -XX:HeapDumpPath=./oom_dump.hprof \
     -Xlog:gc*:stdout:time \
     Main
# 排障现场常用命令（先用 jps 查进程 PID）：
jps -l
jstat -gcutil <PID> 1000 5   # 每秒看一次老年代占用率与 Full GC 次数
```

- **新手最容易踩的坑**：线上服务报了 OOM，第一反应直接重启完事，既没开 `-XX:+HeapDumpOnOutOfMemoryError` 留现场，也没保留 GC 日志，结果三天后半夜准时再崩一次。 真正排查要把 `.hprof` 拖进 Eclipse MAT / VisualVM，一眼揪出霸占 80% 堆内存的“罪魁集合”。

### 第 24 课 `【进阶精通】` CLI 记账工具（`record` + `BigDecimal` + `Files` + `JUnit 5`）
#### 核心内容

**一句话：CLI 记账工具（record + BigDecimal + Files。**

把前 23 课的精华拧成一根绳——不用任何框架，用纯 JDK 21 做一个**命令行记账本**：

- **`record`** 建模账目 + **`BigDecimal`**（字符串构造）杜绝差 1 分钱
- **`java.time.LocalDate`** 记日期 + **`Files` + UTF-8 CSV** 存盘
#### 核查与边界

- 支持 `add` 记一笔、`sum` 算总支出，练完可再补 5 条 JUnit 5 单测。

```java
import java.math.BigDecimal;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.LocalDate;
import java.util.*;

public class LedgerCli {
    record Entry(LocalDate date, String note, BigDecimal amount) {
        String toCsv() { return date + "," + note + "," + amount.toPlainString(); }
        static Entry fromCsv(String line) {
            String[] p = line.split(",", 3);
            return new Entry(LocalDate.parse(p[0]), p[1], new BigDecimal(p[2]));
        }
    }
    static final Path DB = Path.of("ledger.csv");

    public static void main(String[] args) throws Exception {
        if (args.length == 0) { System.out.println("用法: add 备注 金额 | list | sum"); return; }
        switch (args[0]) {
            case "add" -> {
                var e = new Entry(LocalDate.now(), args[1], new BigDecimal(args[2]));
                Files.writeString(DB, e.toCsv() + System.lineSeparator(), StandardCharsets.UTF_8,
                        StandardOpenOption.CREATE, StandardOpenOption.APPEND);
                System.out.println("已记账: " + e.toCsv());
            }
            case "sum" -> {
                if (!Files.exists(DB)) { System.out.println("总支出: 0.00"); return; }
                try (var lines = Files.lines(DB, StandardCharsets.UTF_8)) {
                    var total = lines.filter(l -> !l.isBlank()).map(Entry::fromCsv)
                            .map(Entry::amount).reduce(BigDecimal.ZERO, BigDecimal::add);
                    System.out.println("总支出: " + total.toPlainString());
                }
            }
            default -> System.out.println("未知命令: " + args[0]);
        }
    }
}
```

**预期输出**（先执行 `javac LedgerCli.java`，再依次记账并汇总）：

```bash
java LedgerCli add 午餐 28.50
java LedgerCli add 咖啡 18.00
java LedgerCli sum
```

```text
已记账: 2026-12-26,午餐,28.50
已记账: 2026-12-26,咖啡,18.00
总支出: 46.50
```

**新手最容易踩的坑**：记账备注里用户一旦输入英文逗号 `,`（例如 `"午餐,加鸡腿"`），直接 `split(",")` 会把整行 CSV 切错位！进阶练习时要学会校验输入或改用 JSON/转义处理，并且为 `args.length < 3` 与非数字金额做好友好提示，别让用户看到一屏红色堆栈。
## 阶段五：语法补全、内存模型、网络与工程化（第 25–34 课）

### 第 25 课 `【进阶精通】` 运算符、短路求值与边界表达式
#### 核心内容

**一句话：运算符 (Operator) 是告诉 JVM“对两个值做什么动作”的符号。**

- 一元运算符只处理一个操作数，例如 `!ok`、`++i`；二元运算符处理两个操作数，例如 `a + b`；三元条件运算符 `条件 ? 值1 : 值2` 用来在两个结果之间选择一个。 大白话类比：一元像按一个开关，二元像把两份材料放进机器，三元像分岔路口。


新手最容易混淆 `i++` 与 `++i`：前者先交出旧值再加一，后者先加一再交出结果。表达式里同时出现多个自增、赋值和短路运算时，可读性会迅速下降，生产代码应拆成有名字的局部变量。`&&` 与 `||` 具有短路特性：左侧结果已能决定整体结果时，右侧不会执行；`&` 与 `|` 即使作为布尔运算也不会短路。

```java
int count = 3;
System.out.println(count++); // 3
System.out.println(++count); // 5
boolean ok = count > 4 || risky(); // 左侧为 true，risky() 不执行
String label = ok ? "通过" : "重试";
```

- **验证与预期**：用 JDK 21 编译运行，前两行输出 `3`、`5`；方法 `risky()` 若未被调用就不打印。 把 `||` 改成 `|` 后 `risky()` 会被执行，借此理解“短路不是可选项，而是程序控制流的一部分”。
- 涉及除零、空值和金额时，先用 `Objects.requireNonNull`、整数除法与 `BigDecimal` 明确边界，不用复杂表达式炫技。

#### 深度补强：语法糖是编译器替你写的代码

“语法糖”不是运行时多出的一种神秘能力，而是源码写起来更顺、编译后仍落回基础结构。理解糖衣下面的展开，能解释许多看似古怪的冲突和异常。

常见展开有这些：

| 源码写法 | 编译器大致处理 | 容易忽略的边界 |
|---|---|---|
| 自动装箱、拆箱 | 插入 `Integer.valueOf`、`intValue` 一类转换 | 包装对象为 `null` 时拆箱会抛 `NullPointerException` |
| 增强 `for` 遍历集合 | 调用 `iterator()`、`hasNext()`、`next()` | 遍历中直接改集合可能触发并发修改异常 |
| 可变参数 | 把实参组织成数组 | 传 `null` 与不传参数不是同一种语义 |
| `try-with-resources` | 自动调用 `close()`，把次生异常挂到主异常 | 关闭方法抛错时不能只打印一条消息 |
| Lambda | 通过 `invokedynamic` 与 `LambdaMetafactory` 生成调用点 | 捕获的局部变量必须事实不可变 |
| `record` | 生成字段、规范构造器、访问器、`equals`、`hashCode`、`toString` | 不是“所有 ORM 都能直接实例化”的可变实体 |

- 泛型是更隐蔽的糖：`List<String>` 在运行时常只看到 `List`，具体类型检查主要发生在编译期。 因此不能靠 `instanceof List<String>` 判断元素类型，也不能用“两个泛型参数不同”来重载方法。 泛型信息若确实要留到运行时，必须通过 `Type`、反射签名或显式 `Class` 参数传递。

- Lambda 也不是匿名内部类的简单缩写。 匿名内部类会生成独立类文件并捕获 `this`；Lambda 常通过 `invokedynamic` 在首次执行时生成调用点，捕获变量也有更严格的规则。
- `this` 指外部实例，捕获局部变量需要一个 final 或事实 final 的副本；在 Lambda 里改外部计数变量会编译失败，因为那会让“捕获值”变成可变共享状态。

- 验证方法很直接：先 `javac` 编译，再执行 `javap -c -p 类名` 查看字节码。 比如 `Stream.map(x -> x + 1)` 不要靠记忆猜实现，观察字节码中的 `invokedynamic`、`valueOf`、`iterator`、`close` 调用，就能把源码语言和 JVM 指令对上。
- 写业务代码时，知道糖衣下面的成本就够了：不要为了“看起来高级”叠加流式链、可选包装与自动装箱，尤其在热点循环和空值边界处，先写出清楚的数据流和失败策略。
### 第 26 课 `【进阶精通】` 数组：连续存储、默认值、二维结构与越界

数组 (Array) 是长度固定、元素类型一致、在内存中连续排列的对象。类比一排等宽储物柜：只要知道首地址和下标，就能按固定偏移找到第 n 个格子。一维数组保存线性数据，二维数组本质是“数组的数组”，适合矩阵、表格行或棋盘。

```text
数组引用变量 ──▶ 堆对象：int[] { [0]=10, [1]=20, [2]=30 }
                        长度 3（创建后固定）
           访问 a[2]：按元素宽度计算偏移，超界触发 ArrayIndexOutOfBoundsException
```

- 新建 `new int[3]` 后元素获得默认值 `0`，对象数组默认是 `null`；局部变量本身未初始化则不能使用。 数组长度用 `a.length` 获取，没有 `length()`。 复制数组应使用 `Arrays.copyOf` 或 `System.arraycopy`，直接赋值 `b = a` 只复制引用，两个变量会指向同一块堆对象。

```java
int[] scores = {88, 92, 75};
int[] same = scores;          // 仍是同一数组
int[] copy = Arrays.copyOf(scores, 5); // 新数组，后两位为 0
scores[0] = 100;
System.out.println(same[0]);  // 100
System.out.println(copy[0]);  // 88
```

- **验证与预期**：上述输出依次为 `100` 与 `88`。 循环必须写 `i < a.length`，访问 `a[a.length]` 会立即报数组越界，而不是自动扩容。 二维数组声明为 `int[][] matrix = new int[2][3]`，遍历时先理解每一行；需要动态增删元素时改用 `ArrayList`，不要反复复制大数组。

### 第 27 课 `【进阶精通】` 强、软、弱、虚四种引用与回收语义

引用 (Reference) 决定了对象怎样被 GC 看见。Java 提供四种强度：强引用、软引用、弱引用和虚引用。大白话类比：强引用像手里抓着钥匙，软引用像“内存紧张时才交还的备用钥匙”，弱引用像“随时可能被收走的便条”，虚引用用于在对象被回收时接收通知。

| 对比项 | 强引用 | 软引用 | 弱引用 | 虚引用 |
| :--- | :--- | :--- | :--- | :--- |
| 触发/存什么 | 普通变量直接指向对象 | `SoftReference<T>` 包住对象 | `WeakReference<T>` 包住对象 | `PhantomReference<T>` 配合队列 |
| 回收倾向 | 只要可达就保留 | 内存紧张时可回收 | 下一次 GC 可回收 | 仅用于回收通知，不能取回对象 |
| 常见用途 | 普通业务对象 | 缓存候选（并非可靠缓存） | `WeakHashMap`、观察者引用 | 资源清理与可达性监控 |

```java
Object strong = new Object();
SoftReference<Object> soft = new SoftReference<>(new byte[1024 * 1024]);
WeakReference<Object> weak = new WeakReference<>(new Object());
ReferenceQueue<Object> queue = new ReferenceQueue<>();
PhantomReference<Object> phantom = new PhantomReference<>(new Object(), queue);
```

- **验证与预期**：调用 `soft.get()`、`weak.get()` 可能得到对象，也可能得到 `null`，不要依赖 GC 的精确时机；虚引用 `get()` 永远返回 `null`。 缓存要做容量上限、过期时间和指标监控，不能用“软引用一定不会 OOM”当安全承诺；敏感凭据应显式清空、设置有效期限并避免长期驻留内存。

### 第 28 课 `【进阶精通】` 网络编程：IP、端口、TCP/UDP 与 HttpClient
**一句话：网络编程：IP、端口、TCP/UDP 与 HttpClient。**

- 网络通信先看三要素：地址、端口和协议。 IP (Internet Protocol) 地址标识主机，端口标识主机上的程序入口，协议规定双方怎样说。 `IPv4` 地址有 32 位，通常写成 `192.0.2.10`；端口是 0–65535 的整数，服务端绑定端口，客户端连接“IP + 端口”。
- 大白话类比：IP 是楼，端口是房间，协议是敲门和收发物品的规则。

| 对比项 | TCP | UDP |
| :--- | :--- | :--- |
| 连接与顺序 | 面向连接、保证字节流顺序 | 无连接、报文独立、不保证顺序 |
| 场景 | HTTP/SMTP、文件传输 | DNS、实时音视频、轻量探测 |
| 代价 | 握手、重传和拥塞控制 | 应用自行处理丢包、重排与重复 |

```java
HttpClient client = HttpClient.newBuilder()
        .connectTimeout(Duration.ofSeconds(5))
        .build();
HttpRequest request = HttpRequest.newBuilder(
                URI.create("https://example.com/"))
        .timeout(Duration.ofSeconds(10))
        .GET()
        .build();
HttpResponse<String> response = client.send(request,
        HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));
System.out.println(response.statusCode());
```

- **验证与预期**：在允许访问外网的开发环境，`statusCode()` 应为 HTTP 状态码，例如 `200`；若离线、DNS 失败或超时，应捕获 `IOException`、`InterruptedException` 并打印可定位信息，不把异常吞成空白。
- Socket 编程要设置连接与读取超时、限制报文大小并关闭资源；只能测试自有或明确授权的服务，不扫描、攻击或绕过未授权系统。
### 第 29 课 `【进阶精通】` JUnit 5 单元测试：断言、夹具与边界用例

单元测试 (Unit Test) 是用自动化代码验证“一个可解释的单元在给定输入下是否得到预期输出”。JUnit 5 是 Java 主流测试框架，核心是测试方法、断言、生命周期和测试运行器。类比：它不是替程序“感觉没问题”，而是把验收条件写成可反复执行的证据。

```java
class PriceCalculatorTest {
    private PriceCalculator calculator;

    @BeforeEach
    void setUp() {
        calculator = new PriceCalculator();
    }

    @Test
    void shouldRejectNegativeAmount() {
        assertThrows(IllegalArgumentException.class,
                () -> calculator.add(new BigDecimal("-1")));
        assertEquals(new BigDecimal("12.30"),
                calculator.add(new BigDecimal("0.10")));
    }
}
```

- **验证与预期**：在 Maven/Gradle 项目执行 `mvn test` 或 `gradle test`，测试通过时应看到测试总数与 `BUILD SUCCESSFUL`/等价成功状态；失败时先读断言期望值、实际值和堆栈定位。
- 测试数据与生产数据分离，不访问真实支付、客户库或外网；每条断言对应明确业务边界，不用“只打印结果”冒充自动化验证。

### 第 30 课 `【进阶精通】` volatile、JMM 与可见性边界

JMM (Java Memory Model) 规定线程如何通过主内存、工作内存和同步动作观察共享变量。每个线程可能缓存变量副本，编译器与处理器也可能重排序；没有同步时，一个线程写入的新值不保证另一个线程立刻看见。`volatile` 提供可见性和禁止特定重排序，但不保证“读—改—写”复合操作原子性。

```text
线程 A 工作内存：flag=false ──写──▶ 主内存 flag（volatile 写发布）
线程 B 工作内存：读到 flag=true ◀──读── 主内存（volatile 读获取）
约束：A 在写 flag 之前的可见写入，对读到新 flag 的 B 可见
不保证：count++ 的读取、计算、写回三步同时完成
```

```java
public class StopFlag {
    private volatile boolean running = true;
    public void stop() { running = false; }
    public void run() {
        while (running) {
            // 执行可中断的工作
        }
    }
}
```

**验证与预期**：设置停止标志后，另一线程最终应退出循环；但若计数 `count++` 被多个线程执行，结果仍可能少算，必须用锁或原子类。不要用 `Thread.sleep` 猜同步时机，也不要把 `volatile` 当数据库事务；共享状态应尽量缩小作用域并写清可见性约定。

### 第 31 课 `【进阶精通】` CAS、AtomicInteger 与 LongAdder
#### 核心内容

**一句话：CAS、AtomicInteger 与 LongAdder。**

- CAS (Compare-And-Swap) 是一条原子指令语义：只有内存值仍等于预期旧值时，才把它替换为新值；否则返回失败并重试。 类比：柜台取号时先核对当前号码再更新，若被别人抢先更新就重新读取。 `AtomicInteger` 封装了 CAS 循环，`LongAdder` 在高竞争统计场景把计数分散到多个单元再汇总。

```java
AtomicInteger requests = new AtomicInteger();
int current;
do {
    current = requests.get();
} while (!requests.compareAndSet(current, current + 1));
System.out.println(requests.incrementAndGet());
```

**验证与预期**：多线程累加同一 `AtomicInteger` 后总数应一致；CAS 失败不是异常，而是并发冲突后的正常重试。高并发写多读少可考虑 `LongAdder`，但读取瞬时值时它不是强一致快照。CAS 还存在 ABA 风险，涉及对象状态时要用版本号、不可变对象或锁，不要仅凭“无锁”就断言更快。

#### 深度补强：`Unsafe` 能做什么，为什么业务代码别碰

- `Unsafe` 是 JDK 内部用来操作对象字段偏移、堆外内存、内存屏障、CAS 和对象分配的低层工具类，历史接口曾在 `sun.misc.Unsafe` 下，模块化以后主要位于 `jdk.internal.misc.Unsafe`。
- 名字已经把风险写在脸上：它绕过普通 Java 的可见性、类型安全、生命周期和模块封装检查，适合 JDK 自身和高性能基础设施在严格审计下使用，不是业务类绕开 `private`、单例检查或构造校验的捷径。

- 它常见的几类能力包括：按字段偏移读写对象、用 CAS 更新字段、直接分配与释放堆外内存、插入读/写内存屏障、绕过构造器分配实例。 问题在于错误不会自然变成编译错误，而可能变成 JVM 崩溃、数据竞争、悬空地址、内存泄漏或不同 JVM 版本上的不可移植行为。
- 通过反射拿 `theUnsafe` 也依赖未公开实现，升级 JDK 或使用强封装参数时可能直接失败。

业务代码应优先选公开且有契约的替代品：

| 需求 | 优先使用的公开方案 | 不要直接做的事 |
|---|---|---|
| 原子计数与 CAS | `AtomicInteger`、`AtomicLong`、`LongAdder` | 用 `Unsafe` 自己算字段偏移 |
| 发布共享变量 | `volatile`、`VarHandle`、锁 | 手写不可见的内存屏障 |
| 访问字段 | 正常封装、`MethodHandle`、模块开放的反射 | 绕过 private 改内部状态 |
| 大块堆外内存 | NIO `ByteBuffer`、JDK 21 FFM API | 手工 `allocateMemory` 后漏释放 |

`VarHandle` 是 JDK 9 后更正式的字段访问与内存序工具，`MethodHandles` 也比反射更清楚。它们仍然很强，但至少有标准 API、模块访问规则和文档化内存效果。若性能评测没有证明普通原子类、锁或无锁队列不够，就不应为了省几个纳秒付出维护与安全代价。

- 还要警惕“反序列化框架”“缓存框架”“序列化库”在内部使用低层能力，并不等于应用层可以照搬。 做代码评审时，遇到 `setAccessible(true)`、`Unsafe`、`--add-opens`、`org.openjdk.jol` 或手工对象偏移，先问三个问题：是否存在公开替代？ 是否只在受控基础设施代码中？
- 有没有版本锁定、内存上限与失败回滚测试？ 缺少任何一个，都不要把它带进普通业务模块。 安全边界同样不能用反射或 `Unsafe` 绕过；能读到一个对象字段，不代表拥有访问它的业务授权。
### 第 32 课 `【进阶精通】` 反射机制与 Class 对象的内存位置
**一句话：反射机制与 Class 对象的内存位置。**

- 反射 (Reflection) 让程序在运行时读取类、方法、字段、构造器并创建对象或调用方法。 不要混淆两个东西：`Class` 对象本体是堆中的对象，类元数据（方法字节码、字段结构、运行时常量池等）位于 Metaspace（元空间，JDK 8+ 取代永久代）。
- 大白话类比：Class 对象是“类在程序里的身份证”，元空间保存“类的详细档案”。

```text
堆 Heap：Class<Order> 对象 ──引用──▶ 类的元数据描述
元空间 Metaspace（本地内存）：字段表、方法表、字节码、常量结构
调用链：Class.forName/对象.getClass() → 获取 Method/Field → invoke → 目标对象
```

```java
Class<?> type = Class.forName("java.lang.String");
Method length = type.getMethod("length");
Object value = length.invoke("Java");
System.out.println(value); // 2
```

**验证与预期**：运行输出 `2`；找不到类或方法会抛出受检异常，需明确处理。反射绕过编译器检查但不应绕过权限、审计或输入校验；框架需要它，业务热路径应评估缓存和性能成本，并限制可加载类名与调用范围，防止不可信输入操控反射入口。
### 第 33 课 `【进阶精通】` 注解：元数据、保留策略与运行时读取

注解 (Annotation) 是给代码附加的结构化元数据，本身不直接改变程序行为；需要编译器、框架或反射读取后才产生效果。`@Retention` 决定保留到源码、字节码还是运行时，`@Target` 限制可标注的位置。类比：标签贴在包裹上，标签不会自动执行，但物流系统读取标签后决定怎么分拣。

```java
@Retention(RetentionPolicy.RUNTIME)
@Target(ElementType.METHOD)
public @interface Audit {
    String action();
    boolean required() default true;
}

public class Service {
    @Audit(action = "create-order")
    public void create() { }
}
```

**验证与预期**：通过 `method.getAnnotation(Audit.class)` 能读到 `action`；若保留策略不是 `RUNTIME`，反射读取会得到 `null`。注解值应只放静态元数据，不放密码或客户隐私；自定义注解处理器要限制扫描范围，注解不能替代参数校验与权限检查。

### 第 34 课 `【进阶精通】` 动态代理：调用链、JDK 接口代理与边界
#### 核心内容

**一句话：动态代理：调用链、JDK 接口代理与边界。**

代理 (Proxy) 在调用者和目标对象之间增加一层“接待员”，用于统一记录日志、事务、权限、重试或耗时统计。静态代理手写类，JDK 动态代理在运行时生成实现指定接口的代理类；CGLIB 等字节码方案可代理类，但受 final、构造器和框架配置限制。

```text
调用者 ──▶ Proxy 对象（拦截方法名/参数）
              │ InvocationHandler.invoke
              ├─ 前置：鉴权/日志/计时
              ├─ 目标方法反射调用目标对象
              └─ 后置：事务提交/异常转换/指标
```

```java
InvocationHandler handler = (proxy, method, args) -> {
    long start = System.nanoTime();
    try {
        return method.invoke(target, args);
    } finally {
        System.out.println(method.getName() + " ns="
                + (System.nanoTime() - start));
    }
};
Service proxy = (Service) Proxy.newProxyInstance(
        Service.class.getClassLoader(),
        new Class<?>[]{Service.class}, handler);
```

**验证与预期**：调用代理接口时目标方法执行，同时打印方法名与耗时；若目标方法抛异常，应保留原始原因并在统一层转换或记录，不能静默吞掉。代理层必须有超时、拒绝策略和可观测性；不要用代理绕过授权、篡改审计或隐藏真实调用链。

#### 深度补强：JDK 动态代理的生成、调用与失效边界

- JDK 动态代理不是提前写好某个类，而是在运行时根据接口列表生成一个实现类，再把这个类的实例交给 `InvocationHandler`。 典型入口是 `Proxy.newProxyInstance(classLoader, interfaces, handler)`。
- 它只能代理接口；如果目标类没有接口，或框架要求代理类本身，就要评估 CGLIB、字节码增强或重构出接口，不能把两种代理混为一谈。

调用链可以拆成四段：

```text
调用者 ──▶ 生成的代理对象
              │ 代理对象的方法调用
              ▼
        InvocationHandler.invoke
              │ 前置：日志/权限/计时
              ▼
        method.invoke(target, args)
              │ 后置：事务/指标/异常转换
              ▼
           业务目标对象
```

- 生成代理时，类加载器必须能看见目标接口；代理类通常会实现接口并继承 `java.lang.reflect.Proxy`，类名由 JVM 生成，不能把它的名字写进业务配置。 `equals`、`hashCode`、`toString` 等从 `Object` 继承的方法也可能进入处理器，日志切面要避免在这些方法里递归调用代理自身。
- 每个处理器的 `invoke` 都应明确三件事：是否放行、如何调用目标、何时提交或回滚。

- `method.invoke(target, args)` 抛出的异常会被包在 `InvocationTargetException` 里。 直接吞掉它，调用方就看不到真实业务异常；直接打印包装异常，又容易漏掉根因。
- 合理做法是取出 `getTargetException()` 后按原异常类型传播，或在明确的事务边界转换成领域异常，同时保留 cause。 代理不能偷偷把失败变成成功，也不能把原始业务异常伪装成权限错误。

- 代理还要警惕自调用。 目标对象内部调用自己的另一个方法，如果直接走 `this.other()`，不会经过代理对象，事务、缓存、限流等切面都不会生效。 这是 Spring 等框架里的常见“事务失效”来源之一。
- 解决办法不是给每个方法都包一层代理，而是把需要独立代理边界的方法拆到另一个受管 Bean，或改用显式事务模板；同时检查方法是否 public、调用是否来自代理入口、目标类是否被正确注入。

- 最后，动态代理只改变“如何拦截”，不自动带来线程安全、权限校验或性能。 处理器中访问的共享状态要自己保证并发安全；缓存键必须包含租户与参数；鉴权必须在服务端按资源归属做硬校验。 代理生成的类数量、类加载器生命周期和异常日志也要可观测，避免每次请求都生成新类或把代理层变成性能瓶颈。
- 用 `Proxy.isProxyClass`、接口列表和处理器单元测试能验证边界，但不要把“能拦截”误写成“已经安全”。

> **配套实战工程**：[backend-auth-outbox-starter](../../projects/backend-auth-outbox-starter/README.md) 可直接运行。建议动手：对照接口、异常、事务与 Session，把语言差异与共性分开。
#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：只用 JDK 标准库写一个小型并发订单聚合器，聚合三家供应商报价、过滤停售项并控制总超时，再看动态代理如何统一记录审计日志。

**Lv1｜零基础最小版**

**要求**：JDK 21 LTS（示例只用 JDK 17 已稳定语法，JDK 17 也可验证）。先建目录：

```powershell
mkdir quote-aggregator
cd quote-aggregator
```

保存为 `OrderAggregator.java`。`record` 自动给出不可变字段、构造器和值相等，聚合过程不修改共享集合：

```java
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

public class OrderAggregator {
    record Offer(String supplier, long priceCents, boolean available) {}
    record Quote(String orderId, List<Offer> offers, long totalCents) {}

    interface Supplier {
        CompletableFuture<List<Offer>> load(String sku, ExecutorService pool);
    }

    static Supplier delayedSupplier(String name, long priceCents, boolean available) {
        return (sku, executor) -> CompletableFuture.supplyAsync(() -> {
            try {
                Thread.sleep(60);
            } catch (InterruptedException interrupted) {
                Thread.currentThread().interrupt(); // 捕获中断后恢复中断标记，让上层线程池能正确感知取消
                throw new IllegalStateException("supplier interrupted", interrupted);
            }
            return List.of(new Offer(name, priceCents, available));
        }, executor);
    }

    static Quote aggregate(String orderId, ExecutorService pool, List<Supplier> suppliers)
            throws Exception {
        List<CompletableFuture<List<Offer>>> futures = new ArrayList<>();
        for (Supplier supplier : suppliers) {
            futures.add(supplier.load("SKU-01", pool));
        }
        CompletableFuture.allOf(futures.toArray(CompletableFuture[]::new)) // 并发发起供应商请求，再统一等待，避免串行累加延迟
                .orTimeout(800, TimeUnit.MILLISECONDS) // 给整批供应商调用设置总预算，慢请求不能无限占用线程
                .join();

        List<Offer> valid = futures.stream()
                .flatMap(future -> future.join().stream())
                .filter(Offer::available)
                .sorted(Comparator.comparingLong(Offer::priceCents))
                .toList();
        long total = valid.stream().mapToLong(Offer::priceCents).sum();
        return new Quote(orderId, valid, total);
    }

    public static void main(String[] args) throws Exception {
        ExecutorService pool = Executors.newFixedThreadPool(3);
        try {
            List<Supplier> suppliers = List.of(
                    delayedSupplier("华东仓", 12_900, true),
                    delayedSupplier("华南仓", 9_900, true),
                    delayedSupplier("停售仓", 11_000, false));
            Quote quote = aggregate("ORD-1001", pool, suppliers);
            System.out.println(quote.orderId() + " totalCents=" + quote.totalCents());
            quote.offers().forEach(offer ->
                    System.out.println(offer.supplier() + ":" + offer.priceCents()));
        } finally {
            pool.shutdownNow(); // 无论成功或失败都在 finally 收束线程池，避免进程挂住
        }
    }
}
```

**运行**：

```powershell
javac -encoding UTF-8 OrderAggregator.java
java OrderAggregator
```

**预期输出**：

```text
ORD-1001 totalCents=22800
华南仓:9900
华东仓:12900
```

**真实报错**：把 `orTimeout` 改成 20 毫秒后，`join()` 会抛 `CompletionException: java.util.concurrent.TimeoutException`。原因是 `allOf` 只等待完成，不会替调用方把异常转换成业务错误；**修法**：在边界保留 `try/catch (CompletionException)`，映射为带订单号和审计编号的 `QUOTE_TIMEOUT`，并在 `finally` 关闭线程池。

**Lv2｜进阶升级**

**目录**（领域模型、仓储接口与代理层解耦，便于用 JUnit 5 分别测试）：

```text
quote-aggregator/
├── src/domain/Offer.java
├── src/domain/Quote.java
├── src/repo/PricingRepository.java
├── src/audit/PricingAuditProxy.java
└── src/test/OrderAggregatorTest.java
```

把“成功/失败”改为泛型结果，并用 `Proxy` 在不改业务实现的前提下记录每次计价调用。下面是可直接合并进项目的增量片段：

```java
import java.lang.reflect.Proxy;
import java.util.List;
import java.util.function.Supplier;

public final class AuditSupport {
    public sealed interface Result<T> permits Ok, Err {}
    public record Ok<T>(T value) implements Result<T> {}
    public record Err<T>(String code, String message) implements Result<T> {}

    public interface PricingRepository {
        Result<Long> price(String tenantId, String sku);
    }

    static PricingRepository audited(
            PricingRepository target, List<String> records, Supplier<String> requestId) {
        return (PricingRepository) Proxy.newProxyInstance(
                PricingRepository.class.getClassLoader(),
                new Class<?>[] { PricingRepository.class },
                (proxy, method, args) -> {
                    long started = System.nanoTime();
                    Result<Long> result = (Result<Long>) method.invoke(target, args); // 代理只包装调用边界，业务实现无需感知审计逻辑
                    long costMs = (System.nanoTime() - started) / 1_000_000;
                    String outcome = result instanceof Ok<?> ? "OK" : ((Err<?>) result).code(); // 审计只记结果码，不把价格明文或联系人写进日志
                    records.add(requestId.get() + "|" + args[0] + "|" + costMs + "|" + outcome); // 统一记录请求号、租户和耗时，方便跨服务追踪
                    return result;
                });
    }

    private AuditSupport() {}
}
```

业务服务只接收 `PricingRepository` 接口；代理记录 `tenantId`、耗时与结果码，不打印价格明文或采购方联系人。集合使用 `List.copyOf` 固化 `Quote.offers()`，避免调用者修改后破坏领域对象不变量。

**Lv3｜准上线加固**

- 用 `.env.example` 声明下游地址与超时，供应商密钥由环境或密钥中心注入并加入 `.gitignore`；代码与日志中禁止出现真实 Token、数据库口令。
- 聚合入口携带 `request_id` 与 `order_id`，输出 JSON 审计日志并脱敏手机号、地址；暴露只读 `/healthz` 检查线程池拒绝策略与最近一次 GC 启动时间。
- 每个供应商调用独立超时，整单总超时 800 毫秒；按 `order_id` 建幂等键，重试只针对超时或明确可重试错误，返回前取消未完成任务，`SIGTERM` 时停止收新单并等待在途任务收尾。
- 入参校验 SKU、租户和数量边界；数据库查询全部参数化，按租户过滤，禁止把外部输入直接拼 SQL；动态代理不得吞掉参数异常，限流后返回可重试错误。
- JUnit 5 覆盖超时、供应商异常、空报价、不可变集合与代理审计；CI 固定 `--release 21`、依赖锁与单元测试，发布产物带版本号并保留上一版镜像用于回滚。
- **验收 1**：2 个可用报价加 1 个停售报价聚合得到 `22800` 分，合法项按价格升序且结果列表不可修改。**验收 2**：任一供应商超过总超时只返回一次 `QUOTE_TIMEOUT`，线程池终止后 2 秒内活动线程为 0，审计记录含同一 `request_id`。
- **简历**：基于 Java record、泛型 Result、CompletableFuture 与动态代理实现并发订单聚合器，补齐超时取消、线程池回收和审计链路，并用 JUnit 5 固化异常与不可变不变量。

## 附录
### 附录：速查表与自查清单（合并）

#### 附录 A 现代 Java 21 核心速查
- **`record`** 不可变数据类；**`BigDecimal("1.0")`** 精确金额；**`java.time`** 线程安全时间；**`ConcurrentHashMap`** 线程安全映射；**`Virtual Threads`** 高并发 IO 轻量线程。

#### 附录 B 6 大 Java 新手翻车清单
1. 用 `==` 比较字符串。
2. 用 `double` 计算金额。
3. 重写 `equals` 忘重写 `hashCode`。
4. 使用旧 API `SimpleDateFormat`（线程不安全，应改用 `java.time.format.DateTimeFormatter`）或跨线程共享 `HashMap`。
5. 空 `catch (Exception e) {}` 静默吞报错。
6. 忘了用 `try-with-resources` 关闭流与数据库连接。

#### 附录 C：JDK 21 LTS 可直接编译运行的核心代码模板

#### R3 定向补强 · java-core-se-course

##### 反适用边界：什么时候不要用
- `BigDecimal` 用于金额并不表示可以默认 `equals` 比较，标度不同会得到 false；比较数值用 `compareTo`，除法必须给标度和舍入规则。 虚拟线程适合大量阻塞等待的 I/O，不替 CPU 密集计算提速；CPU 核数仍是并行上限，限并发后才有价值。
- 动态代理只能围绕接口生成代理，普通类需要字节码方案或直接重构，不能把反射代理当装饰器万能替代。 `record` 是不可变载体，不适合需要 ORM 可变属性与无参构造的旧框架实体；流式数据用 Stream 表达短管线，需要索引、提前终止或复杂状态时改用普通循环更清楚。

##### 闭卷自测：三个故障现场
<details class="qa-box">
<summary>1. `List.of(...)` 后调用 `sort` 为什么抛异常？</summary>
<p>`List.of` 返回结构不可变集合，修改操作直接拒绝。需要排序时复制到可变集合，例如 `new ArrayList<>(source)`，不能捕获异常后继续使用原对象。</p>
</details>
<details class="qa-box">
<summary>2. `try-with-resources` 中关闭资源失败，原业务异常会怎样？</summary>
<p>原异常保留，关闭异常作为 suppressed 挂在它下面。诊断时检查两个异常，不能只打印 `getMessage()`；资源关闭顺序与声明相反。</p>
</details>
<details class="qa-box">
<summary>3. `ConcurrentHashMap` 能否避免“先查后改”的复合竞争？</summary>
<p>不能自动避免。两个线程可能同时查到 null。计数用 `merge`/`compute`，业务流程用锁或数据库原子更新，并说明回调内再更新同一映射会带来的限制。</p>
</details>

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

**预期输出**：

```text
area = 28.27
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
> **⚠️ 避坑**：金额必须用 `new BigDecimal("0.1")` **字符串构造**（别传 `double 0.1`）；虚拟线程内警惕旧版 `synchronized` 包裹长阻塞 IO 导致载体线程钉住（Pinning，JDK 24+ 已极大改进）。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. 重写 `equals()` 就**必须同时重写 `hashCode()`**，否则放进 `HashMap/HashSet` 里找都找不到！集合遍历删除元素必用 `Iterator.remove()` 或 `removeIf()`。
2. 处理文件、流、JDBC 连接一律套 **`try-with-resources`** 自动关闭，别赌自己记得在 `finally` 里写 `close()`。
3. JDK 21 新项目果断拥抱 **`record` DTO + `sealed interface` + `switch` 模式匹配**，代码减半且编译器帮你防漏分支。

### 二、新人最常「交学费」常见问题与排查顺序
> ⚠️ **常见问题**：拿 `==` 比较 `String`/`Integer`（128 以外全错）、拿 `double` 算钱差 1 分、在 `for-each` 循环里删集合报 `ConcurrentModificationException`。
>
> **排查顺序**：① 字符串用 `Objects.equals`，金额用 `BigDecimal(String)`；② 遍历删除改用 `Iterator.remove` 或 `removeIf`；③ 空指针用 `Optional` 和边界早返回封口。

### 三、随身工具箱与老手组合口诀
- IntelliJ IDEA（Ctrl+Alt+V 提取变量、Stream Trace 可视化看流步骤）
- JShell（JDK 自带交互式验证小语法，不用建项目建 `main`）
- JMH（Java 官方微基准压测工具，避免仅用 `currentTimeMillis` 估算性能）

> **组合用法口诀**：JDK 21 LTS 编写 → 优先 `record` / `List.of` 减少可变状态 → `IDE 警告清零 + JUnit 5` 覆盖空值、负数、并发边界。


### 附：Java 核心集合类与并发容器选型速查表

| 容器 / 类 | 底层结构 | 线程安全 | 典型适用场景与防坑 |
| :--- | :--- | :---: | :--- |
| **`ArrayList`** | 动态数组 | 否 | 随机下标读多、尾部追加快；中间高频插删慢 |
| **`LinkedList`** | 双向链表 | 否 | 队列/头尾增删；现代 CPU 缓存友好性通常不如 `ArrayDeque` |
| **`HashMap`** | 数组 + 链表 + 红黑树（JDK8+） | 否 | 高频 KV 查询；禁止多线程并发写（改用 `ConcurrentHashMap`） |
| **`LinkedHashMap`** | 哈希表 + 双向链表 | 否 | 保持插入顺序，或几行代码实现轻量 LRU 缓存 |
| **`TreeMap`** | 红黑树 | 否 | 按 Key 自动排序、做范围查询（如 `subMap`） |
| **`ConcurrentHashMap`** | CAS + 桶头细粒度锁 | 是 | 多线程高频读写首选；**禁止存 `null` 键或 `null` 值** |
| **`CopyOnWriteArrayList`** | 写时复制数组 | 是 | 读极多写极少（如监听器列表）；大列表频繁写会疯狂 GC |


### 精通级毕业验收项目与交付标准（Java SE 核心语言零基础到进阶（JDK 21 LTS））

- **综合实战任务**：构建一条可追溯的企业级业务链路（分层清晰、事务边界明确、异常补偿与审计日志）。要求用大白话准确解释本课核心概念并能独立演示。
- **安全与边界红线**：关键依赖版本与配置外置，留存回滚与降级开关。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 能画出调用与事务边界，模拟下游超时仍保证账/状态一致 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 把事务包住远程 HTTP 调用导致长锁拖垮连接池 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |

## 专题精修：Java的关键判据与可复现验收

### 现行基线

- JDK 21 LTS（主线教学）/ Java 25 LTS（2026 新项目评估）；企业老系统仍常见 JDK 8/11/17。JDK 9+ 已移除 tools.jar，JDK 11+ 不再需要生成独立 JRE，现代项目无需手工配置 CLASSPATH。

### 版本与高风险纠偏

- 金额使用 BigDecimal，不用 double；日期时间优先 java.time，不把线程不安全的 SimpleDateFormat 放进共享静态字段。
- Class 对象本体位于堆，类元数据位于 Metaspace；JDK 8+ 不再使用永久代。
- public class 的文件名必须与类名一致；一个 .java 文件可以有其他非 public class。

### 术语核对

| 术语 | 英文全称 | 工程含义 |
| :--- | :--- | :--- |
| JDK | Java Development Kit | Java 开发工具包 |
| JVM | Java Virtual Machine | Java 虚拟机 |
| JMM | Java Memory Model | Java 内存模型 |
| GC | Garbage Collection | 垃圾回收 |
| CAS | Compare-And-Swap | 比较并交换 |
| JUnit | Java Unit Testing | Java 单元测试框架 |

### 最小验证命令

```bash
java -version
# 预期：openjdk version "21.x" 或等价 JDK 21 输出
javac -version
# 预期：javac 21.x
mvn test
# 预期：测试总数、失败 0，最终显示 BUILD SUCCESS（若项目使用 Maven）
```

### 结构、内存与执行链图解

#### 编译到运行双栏

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 编译到运行双栏                                                                 │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 源码 .java 与包声明                                                     │
│                                       ▼                                        │
│ [处理] javac 编译与类型检查                                                    │
│                                       ▼                                        │
│ [处理] .class 字节码与常量池                                                   │
│                                       ▼                                        │
│ [输出] java 启动、JVM 加载并执行                                               │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### JDK / JRE / JVM

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ JDK / JRE / JVM                                                                │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] JDK：开发工具与编译器                                                   │
│                                       ▼                                        │
│ [处理] javac/jshell/jpackage 等工具                                            │
│                                       ▼                                        │
│ [处理] JVM：解释、JIT 与运行时                                                 │
│                                       ▼                                        │
│ [输出] 类库与执行环境                                                          │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 栈 / 堆 / 元空间

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 栈 / 堆 / 元空间                                                               │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 栈：线程栈帧与局部变量                                                  │
│                                       ▼                                        │
│ [处理] 堆：new 对象、数组、Class 对象本体                                      │
│                                       ▼                                        │
│ [处理] 元空间：类结构、方法字节码与常量                                        │
│                                       ▼                                        │
│ [输出] GC：可达性判断与回收                                                    │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 基本类型与转换

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 基本类型与转换                                                                 │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 8 种基本类型与字节宽度                                                  │
│                                       ▼                                        │
│ [处理] 自动提升与显式强转                                                      │
│                                       ▼                                        │
│ [处理] 溢出/精度损失检查                                                       │
│                                       ▼                                        │
│ [输出] BigDecimal 与字符串输出                                                 │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 方法调用栈帧

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 方法调用栈帧                                                                   │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 调用点压入参数                                                          │
│                                       ▼                                        │
│ [处理] 新栈帧保存局部变量与返回地址                                            │
│                                       ▼                                        │
│ [处理] 方法执行与异常传播                                                      │
│                                       ▼                                        │
│ [输出] 返回/异常展开并释放栈帧                                                 │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 数组连续内存

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 数组连续内存                                                                   │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 引用变量在栈或对象字段                                                  │
│                                       ▼                                        │
│ [处理] 堆中连续元素区与 length                                                 │
│                                       ▼                                        │
│ [处理] 下标边界检查                                                            │
│                                       ▼                                        │
│ [输出] 共享引用、ArrayStore 与越界风险                                         │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### Throwable 层次

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Throwable 层次                                                                 │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] Throwable 根                                                            │
│                                       ▼                                        │
│ [处理] Error 与 Exception 分支                                                 │
│                                       ▼                                        │
│ [处理] RuntimeException 与受检异常                                             │
│                                       ▼                                        │
│ [输出] 捕获、恢复、finally 与 try-with-resources                               │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### Collection / Map 全景

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Collection / Map 全景                                                          │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] Collection 接口                                                         │
│                                       ▼                                        │
│ [处理] List/Set 实现与顺序语义                                                 │
│                                       ▼                                        │
│ [处理] Map 键值结构与并发容器                                                  │
│                                       ▼                                        │
│ [输出] 按访问模式、并发与迭代要求选型                                          │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### JMM 内存可见性

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ JMM 内存可见性                                                                 │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 线程工作内存副本                                                        │
│                                       ▼                                        │
│ [处理] volatile 读写发布/获取                                                  │
│                                       ▼                                        │
│ [处理] 锁与 happens-before                                                     │
│                                       ▼                                        │
│ [输出] 原子类仅保证单变量原子操作                                              │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 线程池与虚拟线程

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 线程池与虚拟线程                                                               │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 任务提交入口                                                            │
│                                       ▼                                        │
│ [处理] 队列与核心/最大线程                                                     │
│                                       ▼                                        │
│ [处理] 借出线程执行后归还                                                      │
│                                       ▼                                        │
│ [输出] 拒绝策略、监控与虚拟线程适用边界                                        │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### IO 流分类树

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ IO 流分类树                                                                    │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 字节流 InputStream/OutputStream                                         │
│                                       ▼                                        │
│ [处理] 字符流 Reader/Writer 与编码                                             │
│                                       ▼                                        │
│ [处理] 缓冲/转换/对象流                                                        │
│                                       ▼                                        │
│ [输出] Path/Files 与现代资源关闭                                               │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 动态代理调用链

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 动态代理调用链                                                                 │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 调用者与接口                                                            │
│                                       ▼                                        │
│ [处理] Proxy 拦截与 InvocationHandler                                          │
│                                       ▼                                        │
│ [处理] 目标对象反射调用                                                        │
│                                       ▼                                        │
│ [输出] 日志、事务、异常转换与权限边界                                          │
└────────────────────────────────────────────────────────────────────────────────┘
```

> [!WARNING]
> **安全与合规边界**：
