# Java SE 核心语言零基础到进阶（JDK 21 LTS）（24 课 + 2 附录）

> **课程拆分说明**：本课**只讲纯净的 Java SE 语言核心**（不含 MyBatis/Spring）。想学数据库持久层请接 [《MyBatis 与 MyBatis-Plus 实战》](../mybatis-plus-orm-course/MyBatis与MyBatisPlus实战精通教程.html)；想看 100 课一站式老合集请看 [《Java 与 MyBatis（100 课合集）》](../java-mybatis-handbook/Java_MyBatis_零基础到求职全套教程.html)。建议先完成 [《命令行与环境基础》](../cli-terminal-shell-foundation/命令行终端与开发环境通用基础_Win_macOS_Linux教程.html)。

## 阶段一：三端环境与基础语法（第 1–6 课）

### 第 1 课 `【零基础必修】` JDK、JRE、JVM 与一次编译到处运行

很多人刚学 Java 就被 JDK、JRE、JVM 三个缩写劝退。用生活类比说明：**JVM（Java 虚拟机）就像各地通用的“同声传译员”**，Windows、macOS、Linux 三国语言不通，但你写好的 `.java` 源码先经 `javac` 翻译成统一的“国际标准乐谱”——`.class` 字节码，只要电脑上装了对应系统的 JVM，它就能把同一份 `.class` 现场演奏出来，这就是“一次编译，到处运行”。而 **JRE** 是“传译员 + 基础词典（运行时类库）”，**JDK** 则是开发者的全套工具箱（包含 JRE 以及 `javac` 编译器、调试器等），写代码装 JDK 就够了。

```java
// 保存为 Hello.java，终端执行：javac Hello.java && java Hello
public class Hello {
    public static void main(String[] args) {
        System.out.println("你好，JDK 21！"); // 预期输出：你好，JDK 21！
    }
}
```

**新手最容易踩的坑**：文件名和 `public class` 类名大小写不一致（例如文件叫 `hello.java` 但类写 `public class Hello`），或者运行 `java Hello.class` 多加了 `.class` 后缀，都会立刻报 `ClassNotFoundException` 或编译失败；记住编译带 `.java`，运行只写类名 `java Hello`。

#### JDK 版本演进与标准 Java 工程目录结构

| 版本 | 类型 | 核心特征 |
| --- | --- | --- |
| JDK 8 | 历史 LTS | Lambda、Stream API、Optional、`java.time` |
| JDK 11 | LTS | `var`（10）、标准 `HttpClient`、移除 JavaFX/EE 模块 |
| JDK 17 | LTS | `record`、`sealed` 类、文本块、Switch 模式匹配预览 |
| JDK 21 | 主流 LTS | **虚拟线程（Virtual Threads）**、记录模式、序列化集合 |
| JDK 25 | 新一代 LTS | 持续演进，生产采用前核查 Spring/中间件官方支持矩阵 |

```text
my-java-app/
├── pom.xml (或 build.gradle.kts)  # 构建与依赖管理
└── src/
    ├── main/java/com/example/     # 业务源码（包名对应目录层级）
    ├── main/resources/            # 配置文件（application.yml 等）
    └── test/java/com/example/     # 单元测试源码
```


#### Java 平台三层体系与基础名词对照

```text
JDK (开发工具包: javac / jdb / jar)
 └── JRE (运行环境: 核心类库 java.lang / java.util / java.io)
      └── JVM (虚拟机: 类加载 ClassLoader → 字节码执行/JIT → GC 垃圾回收)
```

- **核心术语速查**：**字节码（`.class`）** = `javac` 编译出的跨平台中间指令；**`Classpath`** = JVM 查找类的路径；**对象（堆 Heap）vs 局部变量（栈 Stack）**；**值传递铁律** = Java 所有参数均为值传递（对象传递的是引用地址的拷贝）。


> **主流开发工具 / IDE**：推荐使用 **IntelliJ IDEA**（Community / Ultimate；配合 JDK，亦可用 VS Code），**勿用系统记事本编写代码**。

### 第 2 课 `【零基础必修】` 三端安装 JDK 21 LTS（Win / macOS / Linux）

选 JDK 版本就像买家用电器：别追半年就停更的尝鲜版，企业生产和面试统一认准 **LTS（长期支持版）**，目前主流黄金基线就是 **JDK 21 LTS**。你可以把它理解成给电脑装上“Java 发电站”和“总闸（环境变量 `PATH` 与 `JAVA_HOME`）”，系统只有通过 `PATH` 才能在任意目录下找到 `java` 和 `javac` 命令。三端推荐直接用官方包管理器一键安装，最省心也不易下错版本：

```bash
# Windows (PowerShell 管理员模式)
winget install EclipseAdoptium.Temurin.21.JDK

# macOS (Homebrew)
brew install --cask temurin@21

# Linux (Ubuntu / Debian)
sudo apt update && sudo apt install -y openjdk-21-jdk

# 安装完毕后务必「重新打开」终端，验证版本号：
java -version   # 预期包含：openjdk version "21.x.x"
javac -version  # 预期包含：javac 21.x.x
```

**新手最容易踩的坑**：安装完没关闭重启旧终端，敲 `java -version` 依然提示“不是内部或外部命令”；或者旧电脑里残留了 JDK 8，导致 `JAVA_HOME` 指向旧路径、IDE 和命令行版本打架。排查时 Windows 跑 `where java`、macOS/Linux 跑 `which -a java` 一眼锁定冲突。

### 第 3 课 `【零基础必修】` 变量、8 大基本类型与 `BigDecimal` 算钱铁律

变量就像带标签的储物盒，Java 是强类型语言，每个盒子在造出来时就规定好能放什么尺寸的东西。8 大基本类型分为 4 类：整数（`byte`、`short`、`int`、`long`，默认用 `int`，超 21 亿用 `long` 且末尾加 `L`）、小数（`float`、`double`）、单字符（`char`）和真假（`boolean`）。**但只要涉及钱、积分、税率，绝对禁止用 `double`！**因为电脑用二进制存小数，就像十进制写不尽 `1/3` 一样，二进制写不尽 `0.1`，会凭空差出几厘钱。算钱必须请出财务专用算盘 **`BigDecimal`**，并且构造时**一定要传字符串**。

```java
import java.math.BigDecimal;

public class MoneyDemo {
    public static void main(String[] args) {
        System.out.println(0.1 + 0.2); // 灾难输出：0.30000000000000004
        BigDecimal price = new BigDecimal("0.1");
        BigDecimal fee = new BigDecimal("0.2");
        System.out.println(price.add(fee)); // 精确输出：0.3
    }
}
```

**新手最容易踩的坑**：虽然用了 `BigDecimal`，却手滑写成 `new BigDecimal(0.1)`（传了 `double` 数字而非 `"0.1"` 字符串），结果把二进制误差原封不动带进了对象里，打印出来是 `0.10000000000000000555...`；记死：**金额构造永远带双引号，或用 `BigDecimal.valueOf(0.1)`**。

### 第 4 课 `【零基础必修】` `String` 不可变、`equals()` vs `==` 与 `StringBuilder`

在 Java 里，`String` 是一张“过塑封死的纸条”——一旦创建内容就不能原地修改，执行 `s = s + "a"` 时会在内存中创建新字符串对象再切换引用。如果你在 `for` 循环里拼一万次字符串，就会造出一万张废纸把内存拖慢，此时必须换用“可反复擦写的白板” **`StringBuilder`**。另一个头号考题是比相等：`==` 比较的是“两张纸条是不是同一张物理纸（内存地址）”，而 `equals()` 才是“逐字核对上面写的内容一不一样”。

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
        System.out.println(sb.toString());        // 预期输出：第1项 第2项 第3项
    }
}
```

**新手最容易踩的坑**：写 `userInput.equals("admin")` 时，如果用户没传参导致 `userInput` 是 `null`，程序当场抛出 `NullPointerException` 崩溃。养成条件反射：要么把确定非空的字面量放左边 `"admin".equals(userInput)`，要么直接上 `Objects.equals(a, b)`。

### 第 5 课 `【零基础必修】` 流程控制（含现代 `switch` 表达式）与数组

程序默认从上往下一条道走到黑，流程控制就是给它装上“红绿灯（`if/else`）”、“分岔路口（`switch`）”和“跑圈计时器（`for` / `while`）”。数组 `int[]` 则是一排连号的快递柜，长度一旦定好就不能伸缩，靠从 `0` 开始的下标瞬间开柜。在 JDK 21 中，最爽的升级是**现代 `switch` 表达式**：用箭头 `->` 直接返回值，彻底消灭了传统 `switch` 忘写 `break` 导致把下面所有分支全顺带执行一遍（贯穿 Bug）的历史顽疾。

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
        System.out.println("折扣=" + discount + "%，总分=" + sum); // 预期：折扣=85%，总分=275
    }
}
```

**新手最容易踩的坑**：数组下标越界 `ArrayIndexOutOfBoundsException`！一个长度为 3 的数组，合法下标只有 `0、1、2`，写 `for (int i = 0; i <= scores.length; i++)` 多了个 `=` 就会踩空报错；只读遍历时优先用增强 `for (int s : scores)`，根本不给下标出错的机会。

### 第 6 课 `【零基础必修】` 方法、重载与值传递真相

方法就是把一段反复要干的活封装成“一键微波炉”——给它原料（参数），它按流程加热并端出成品（返回值）。**重载（Overload）**则是同一个名字的微波炉支持不同规格的食材，比如 `pay(int cents)` 和 `pay(BigDecimal yuan)`，靠参数个数或类型区分。至于面试必问的“值传递”，大白话讲：**Java 里永远只有值传递！**传基本类型是复印一张纸，改复印件不影响原件；传对象时，复印的是“家门钥匙（引用地址）”，方法里拿着复制的钥匙进门把沙发换了（改属性），外面看得到；但如果在方法里把复制的钥匙扔掉换了把新房钥匙（`p = new Person()`），外面你手里那把旧钥匙丝毫不受影响。

```java
public class PassByValueDemo {
    static void tryChange(int[] arr) {
        arr[0] = 99;            // 拿着同一把钥匙改了房里的家具：外面可见！
        arr = new int[]{1, 2};  // 仅替换了形参自己的局部钥匙：不影响外面！
    }
    public static void main(String[] args) {
        int[] data = {10, 20};
        tryChange(data);
        System.out.println(data[0]); // 预期输出：99（绝不是 1！）
    }
}
```

**新手最容易踩的坑**：误以为在方法里写 `user = new User("新名字")` 能把调用方的变量换掉，结果外部变量还是原来的旧对象。想要“换新对象”给外部，老老实实通过 `return` 返回新对象让调用方接收。

## 阶段二：面向对象与现代 Java 建模（第 7–11 课）

### 第 7 课 `【核心必学】` 类、对象、封装、构造方法与 `static`

如果把盖房子当成写程序，**类（Class）就是建筑图纸，对象（Object）是用这张图纸真实盖出来的每一栋房子**。**封装**就是把水电管线藏在墙里（字段设为 `private`），只留标准开关（`public` 方法）给外面按，避免别人乱改数据（比如把银行余额直接改成 `-9999`）。**构造方法**是交房时的初始化流程，而 **`static`（静态）**属于整个小区的公共设施（如小区大门门牌号），挂在“类”本身上，不需要先造一栋房子就能直接用 `ClassName.xxx` 访问。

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
        // 预期输出：小李 余额(分)=700，总开户=1
    }
}
```

**新手最容易踩的坑**：在 `static` 静态方法（比如 `main`）里直接访问非静态的实例变量，编译器马上红线报错 `non-static variable cannot be referenced from a static context`——因为静态方法启动时可能还没 `new` 出任何对象，不知道你要读哪栋房子的属性。

### 第 8 课 `【核心必学】` 继承、多态、抽象类 vs `interface` 接口

**继承（`extends`）**是“父子血缘关系”，比如 `Dog extends Animal`，但 Java 只允许单继承（一个亲爹）；而 **接口（`interface`）**是“职业技能证书”，一个人只能有一个亲爹，却可以同时考驾照、电工证、英语六级（多实现 `implements`）。**多态**则是大老板发号施令：“所有能发通知的组件，立刻发送！”至于底下具体是发短信、发邮件还是钉钉，调用方压根不用 `if/else` 操心。架构界有条铁律：**组合优于继承，优先面向接口编程**——能靠注入接口完成的功能，尽量别拉出四五层深继承树把自己绕晕。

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
        alert(new SmsNotifier(), "服务器恢复");   // 预期：[短信] 服务器恢复
        alert(new EmailNotifier(), "账单已生成"); // 预期：[邮件] 账单已生成
    }
}
```

**新手最容易踩的坑**：为了少写两行复用代码，强行让毫不相干的类去 `extends` 父类（比如让 `OrderService` 继承 `DateUtils`），导致父类一改全线效果显著；记住：**只有真正满足“A 是 B 的一种（is-a）”时才用继承，工具复用一律靠组合或静态方法**。

### 第 9 课 `【核心必学】` 现代 Java 特性：`record` 与 `sealed` 类

老派 Java 最被人吐槽的就是“写个只存 3 个字段的数据包，要写 60 行 `private` 字段、构造方法、`getter`、`equals`、`hashCode` 和 `toString`”。JDK 17/21 的 **`record`（记录类）**彻底终结了这种体力活——它就像一张不可篡改的“快递电子面单”，一行代码编译器自动帮你生成全套方法且天生不可变。再配合 **`sealed`（密封类/接口）**，相当于在公司门口贴告示：“本公司只承认 `Alipay` 和 `WechatPay` 两种支付方式，闲人免进”，以后写 `switch` 时编译器就能帮你盯紧有没有漏掉某个分支。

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
        System.out.println(msg); // 预期输出：支付成功：ORD-1001，金额(分)=9900
    }
}
```

**新手最容易踩的坑**：习惯性去敲 `ok.getOrderId()` 找 getter，结果编译报错——`record` 的访问器直接叫**字段同名方法**（`ok.orderId()`），没有 `get` 前缀；同时 `record` 字段天生 `final`，想“修改”必须 `new` 一个新实例。

### 第 10 课 `【核心必学】` `equals()` 与 `hashCode()` 必须成对重写铁律

把 `HashMap` / `HashSet` 想象成一座大图书馆：`hashCode()` 决定这本书应该放进**哪一排书架（桶号）**，而 `equals()` 是走到那一排书架后，一本本翻开核对**是不是同一本书**。Java 强制规定：**如果两个对象 `equals()` 相等，它们的 `hashCode()` 必须完全相同**。如果你只重写了 `equals()` 却忘了重写 `hashCode()`，就会出现极其灵异的事故：两本内容一模一样的书，因为默认按内存地址算出的书架号不同，找书时压根没去那个书架找，直接返回 `null`。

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
        System.out.println(map.get(new UserKey(7L))); // 预期输出：架构师
    }
}
```

**新手最容易踩的坑**：一是只改 `equals` 不改 `hashCode` 导致 `HashSet` 去重失效；二是把放进 `HashMap` 当 Key 的对象字段后来又改了值，导致 `hashCode` 变了，对象彻底在集合里“失联”且引发内存泄漏。日常写数据 Key 首选 `record`（不可变且自动成对生成）。

### 第 11 课 `【核心必学】` 异常处理最佳实践（绝不空 `catch` 吞错）

程序跑在真实世界里，网络会断、文件会丢、用户会瞎输，异常机制就是给代码装上“急诊分诊台”。Java 把异常分成三类：`Error`（像内存彻底爆了，救不了别硬拦）、**受检异常**（如 `IOException`，编译器逼你必须处理）和 **非受检 `RuntimeException`**（如参数非法 `IllegalArgumentException`）。处理文件、数据库连接等外部资源时，一定要用 **`try-with-resources`** 语法，它就像商场自动感应门——不管里面正常走出来还是摔跤抛异常，出门时都会自动帮你把资源关严实，绝不漏句柄。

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
            System.out.println("合法端口=" + parsePort(reader.readLine())); // 预期：合法端口=8080
        } catch (IOException | IllegalArgumentException e) {
            System.err.println("配置读取失败: " + e.getMessage()); // 绝不空 catch！
        }
    }
}
```

**新手最容易踩的坑**：为了消除红色波浪线，顺手写下 `catch (Exception e) {}`（空块把报错生吞了），或者只写 `e.printStackTrace()` 后继续往下执行，结果程序表面没崩、数据全错，半夜排查日志一条线索都没有！记住：**抓到异常要么记录完整堆栈并做降级，要么包装成业务异常往上抛**。

## 阶段三：集合、泛型、函数式与 IO（第 12–17 课）

### 第 12 课 `【核心必学】` `List` 选型：`ArrayList` vs `LinkedList`

数组长度定死了不好用，Java 集合框架里的 `List` 就是“会自动扩容的弹性清单”。面试常问 `ArrayList` 和 `LinkedList` 怎么选，很多老教材背口诀说“查多用 ArrayList，增删多用 LinkedList”——**现实工程里 95% 以上场景都该直接选 `ArrayList`！**生活类比：`ArrayList` 是紧紧挨在一起的一排座位，CPU 缓存顺手就能一整排读进来，随机找第 500 号快如闪电；`LinkedList` 像玩寻宝游戏，每个节点只写着下一个节点在哪，哪怕要在中间插一个元素，光走到中间就得一步步跳过去，内存还更碎。

```java
import java.util.*;

public class ListDemo {
    public static void main(String[] args) {
        List<String> tasks = new ArrayList<>(List.of("写代码", "摸鱼", "发版"));
        tasks.removeIf(t -> t.equals("摸鱼")); // 安全删除元素标准写法
        tasks.add("复盘");
        System.out.println(tasks); // 预期输出：[写代码, 发版, 复盘]
    }
}
```

**新手最容易踩的坑**：一边用 `for (String t : tasks)` 遍历，一边在循环体里调用 `tasks.remove(t)`，当场炸出 `ConcurrentModificationException`！遍历删除务必用 **`tasks.removeIf(...)`** 或显式 `Iterator.remove()`；另外 `List.of(...)` 创建的是不可变列表，直接 `.add()` 会报 `UnsupportedOperationException`。

### 第 13 课 `【核心必学】` `HashMap` 底层原理与并发坑

`HashMap` 是 Java 程序员最常用的键值集合，你可以把它想象成“一排带编号的储物柜（数组）”。存一对 `key -> value` 时，先算 `key` 的哈希值决定放几号柜；如果不同 key 撞到了同一个柜子（哈希冲突），就在柜子里挂成一串**链表**；JDK 8+ 很聪明，当同一柜子里挂超过 8 个元素且总柜子数达到 64 时，会自动把链表升级成**红黑树**，防止查找退化成慢吞吞的逐个翻找。**但务必记住：普通 `HashMap` 完全不是线程安全的！**多线程同时往里塞数据，轻则数据被默默覆盖丢失，重则触发诡异异常。

```java
import java.util.concurrent.ConcurrentHashMap;

public class MapDemo {
    public static void main(String[] args) {
        var counter = new ConcurrentHashMap<String, Integer>();
        counter.merge("click", 1, Integer::sum); // 原子累加，线程安全！
        counter.merge("click", 1, Integer::sum);
        System.out.println("点击次数=" + counter.get("click")); // 预期输出：点击次数=2
    }
}
```

**新手最容易踩的坑**：一是在多线程场景（比如 Spring Controller 里的成员变量缓存）直接用普通 `HashMap`，并发一高数据就丢，必须换 **`ConcurrentHashMap`**；二是先 `if (map.containsKey(k))` 再 `map.put(k, map.get(k) + 1)`，这两步合起来不原子，改用 `merge` 或 `compute` 一步到位。

### 第 14 课 `【核心必学】` 泛型（类型擦除）与 PECS（`? extends` / `? super`）

泛型 `<T>` 就像给快递箱贴上“仅限生鲜”或“仅限图书”的标签：以前没有泛型时，`List` 什么都能塞，取出来再强转，一不小心把书塞进生鲜箱，运行时当场 `ClassCastException`。用了 `List<String>`，编译器在写代码阶段就帮你拦住错类型。但要明白 **类型擦除**：泛型标签主要给编译器看，编译成 `.class` 后会被擦成 `Object`。至于看着唬人的通配符，记一句 **PECS 口诀（Producer Extends, Consumer Super）**：只往外**读（生产）**数据用 `? extends Number`，只往里**写（消费）**数据用 `? super Integer`。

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
        System.out.println(sum(List.of(10, 20, 30)));     // 预期：60.0
        System.out.println(sum(List.of(1.5, 2.5)));       // 预期：4.0
    }
}
```

**新手最容易踩的坑**：以为 `Integer` 是 `Number` 的子类，所以 `List<Integer>` 就能直接传给要求 `List<Number>` 的参数，结果编译直接报错！因为泛型默认不支持协变（否则别人往你的整数列表里塞个小数就乱套了），必须按读写需求加上 `? extends` 或 `? super`。

### 第 15 课 `【核心必学】` Lambda、`Stream API` 与 `Optional`

传统处理集合总要写一堆 `for` 循环、建临时列表、写 `if` 过滤。**Lambda** 让你可以把“一小段行为”当参数直接传进去，而 **`Stream API`** 就像工厂流水线：原料进场 → 筛选（`filter`）→ 加工变形（`map`）→ 打包出厂（`toList()`），代码读起来像英语句子一样直白。**`Optional`** 则是“可能为空的礼盒”，逼调用方拆盒前先想好没东西时怎么办，减少满天飞的空指针。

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
        System.out.println(clean); // 预期：[ALICE, VIP_BOB]
        System.out.println(findVip(list).orElse("无VIP")); // 预期：VIP_bob
    }
}
```

**新手最容易踩的坑**：一是把 `Optional` 当成普通字段塞进实体类或方法参数里，反而多此一举——`Optional` 的最佳位置**仅仅是方法返回值**；二是拿到 `Optional` 不做判断直接调 `.get()`，空的照样抛 `NoSuchElementException`，请用 `.orElse(...)` / `.orElseThrow(...)`。

### 第 16 课 `【核心必学】` 日期时间新标准：`java.time`（告别老 `Date` / `SimpleDateFormat`）

Java 早期自带的 `Date` 和 `SimpleDateFormat` 是出了名的设计黑历史：月份居然从 0 开始（`11` 代表 12 月），而且 `SimpleDateFormat` 内部偷偷改共享成员变量，**在多线程下绝对线程不安全**，高并发时格式化出来的年份会串成别人的！从 JDK 8 起的 **`java.time`** 包彻底重做了时间体系，所有对象都像 `String` 一样**不可变且天生线程安全**：本地日期用 `LocalDate`，本地日期时间用 `LocalDateTime`，跨时区时间戳用 `Instant`，格式化统一用 **`DateTimeFormatter`**。

```java
import java.time.*;
import java.time.format.DateTimeFormatter;

public class TimeDemo {
    private static final DateTimeFormatter FMT = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm");
    public static void main(String[] args) {
        LocalDateTime now = LocalDateTime.of(2026, 12, 26, 18, 30);
        LocalDateTime deadline = now.plusDays(7); // 返回新对象，原 now 不变
        System.out.println("开始=" + now.format(FMT) + "，截止=" + deadline.format(FMT));
        // 预期：开始=2026-12-26 18:30，截止=2027-01-02 18:30
    }
}
```

**新手最容易踩的坑**：调了 `now.plusDays(7);` 却忘了拿变量接住返回值，以为 `now` 自己已经加了 7 天！因为 `java.time` 对象全是不可变的，所有加减方法都会返回一个**新对象**；另一个大坑是在 `DateTimeFormatter` 里把年份写成大写的 `YYYY`（周历年），年底跨周时会莫名其妙多出一年，记住永远用小写 **`yyyy`**。

### 第 17 课 `【核心必学】` 文件 IO、`Path/Files` 与 UTF-8 编码

老式 Java 读个小文件要套三四层 `FileInputStream`、`InputStreamReader`、`BufferedReader`，写完手都酸。现代 Java（NIO.2）提供了 **`Path` + `Files`** 黄金组合：`Path` 是精确的地址门牌号（自动适配 Windows `\` 和 Linux `/`），`Files` 是一键搬运工。小文本直接 `Files.readString` / `Files.writeString`，超大文件（几个 G 的日志）则用 `Files.lines()` 按行流式读取，绝不一口气撑爆内存。**切记：读写文本一律显式指定 `StandardCharsets.UTF_8`！**

```java
import java.nio.charset.StandardCharsets;
import java.nio.file.*;

public class FileDemo {
    public static void main(String[] args) throws Exception {
        Path file = Path.of("demo_notes.txt");
        Files.writeString(file, "第一行：Java 21\n第二行：UTF-8 不乱码\n", StandardCharsets.UTF_8);
        try (var lines = Files.lines(file, StandardCharsets.UTF_8)) {
            lines.forEach(System.out::println); // 预期逐行打印两行中文，且自动关闭流
        }
        Files.deleteIfExists(file);
    }
}
```

**新手最容易踩的坑**：一是用 `Files.lines()` 没包在 `try-with-resources` 里，底层文件句柄一直占着，Windows 下后面删文件直接报错被占用；二是硬拼 `"C:\\dir\\" + name` 路径且不传 UTF-8，换台电脑中文全变“锟斤拷”，用 `Path.of("dir", name)` + `StandardCharsets.UTF_8` 彻底免疫。

## 阶段四：并发编程、JVM 与工程进阶（第 18–24 课）

### 第 18 课 `【进阶精通】` 线程安全三要素、原子类、`synchronized` 与 `ReentrantLock`

多线程就像多个厨师共用同一口锅和同一张账本：如果不定规矩，就会撞出**三大并发顽疾**——**原子性**（`count++` 包含读、加、写三步，两个人同时读到 10 都写回 11，少算一次）、**可见性**（A 改了数据还在自己 CPU 缓存里，B 根本看不见）、**有序性**（指令重排）。解决工具按轻重排个队：简单计数直接上无锁的 **`AtomicInteger`**（底层靠硬件 CAS 一次搞定）；代码块互斥用 **`synchronized`**（JVM 自动加锁解锁，省心）；需要可中断、超时等锁或公平锁时，再请出 **`ReentrantLock`**。

```java
import java.util.concurrent.atomic.AtomicInteger;

public class ConcurrencyDemo {
    public static void main(String[] args) throws InterruptedException {
        var safeCount = new AtomicInteger(0);
        Runnable task = () -> { for (int i = 0; i < 10_000; i++) safeCount.incrementAndGet(); };
        Thread t1 = new Thread(task), t2 = new Thread(task);
        t1.start(); t2.start(); t1.join(); t2.join();
        System.out.println("精确结果=" + safeCount.get()); // 必然输出：精确结果=20000
    }
}
```

**新手最容易踩的坑**：用了 `ReentrantLock` 的 `lock()` 却把 `unlock()` 写在普通代码末尾而没放进 `finally` 块——一旦中间抛了异常，这把锁就永远解不开，后面所有线程全死等卡死！记死：**`lock()` 紧跟 `try { ... } finally { lock.unlock(); }`**。

### 第 19 课 `【进阶精通】` 线程池 `ThreadPoolExecutor` 与 JDK 21 虚拟线程（Virtual Threads）

每来一个请求就 `new Thread()`，就像餐厅每来一桌客人就临时招一个厨师、吃完再辞退——招聘和辞退开销极大，客流一猛直接破产（OOM）。**线程池**就是养一支固定人数的厨师团队（核心线程数）+ 排队区（有界队列），人手可控。但传统平台线程 1:1 绑定操作系统线程，几千个就吃光内存。**JDK 21 的核心主力特性“虚拟线程（Virtual Threads）”**像极轻量的“影分身”，由 JVM 调度，遇到查数据库/调 HTTP 等阻塞 IO 时自动把底座平台线程让给别人干活，单机轻松扛起数十万并发 IO！

```java
import java.util.concurrent.*;

public class VirtualThreadDemo {
    public static void main(String[] args) throws Exception {
        try (var executor = Executors.newVirtualThreadPerTaskExecutor()) {
            Future<String> f = executor.submit(() -> {
                Thread.sleep(50); // 模拟网络 IO 阻塞，不霸占 OS 线程
                return "完成于 " + Thread.currentThread();
            });
            System.out.println(f.get()); // 预期包含：VirtualThread[#...]
        }
    }
}
```

**新手最容易踩的坑**：传统线程池切忌直接调 `Executors.newFixedThreadPool`（队列默认无界 `Integer.MAX_VALUE`，任务积压直接撑爆堆内存）或 `newCachedThreadPool`（线程数无上限）；生产自定义请显式 `new ThreadPoolExecutor(...)` 配有界队列。高并发 IO 场景在 JDK 21+ 直接优先用虚拟线程，且**不要去池化虚拟线程**（用完即弃）。

### 第 20 课 `【进阶精通】` `CompletableFuture` 异步编排

做饭时如果傻傻等米饭煮熟 30 分钟后再开始切菜炒菜，全家都要饿晕；正确做法是电饭煲按下煮饭的同时去炒菜，两边都好了再一起端上桌。在 Java 里，**`CompletableFuture`** 就是这套“并行做饭 + 汇总上菜”的编排指挥官：查用户余额、查优惠券、查库存三个互不依赖的远程接口同时发出去，最后用 `thenCombine` 或 `allOf` 把结果拼到一起，接口响应时间从 `200+200+200=600ms` 瞬间压到 `200ms`。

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
        System.out.println(summary); // 预期输出：用户:小王 | 积分:980
    }
}
```

**新手最容易踩的坑**：所有 `supplyAsync` 都不传自定义线程池，全挤在 JVM 默认公用的 `ForkJoinPool.commonPool()` 里——这个公共池线程数极少（约等于 CPU 核数），一旦里面跑了慢 SQL 或慢 HTTP，全系统的并行流和异步任务会一起被堵死！IO 密集异步务必传入专用线程池或虚拟线程执行器。

### 第 21 课 `【核心必学】` 反射、注解与动态代理（Spring/MyBatis 的魔法底座）

初学者学到 Spring 的 `@Autowired`、`@Transactional` 和 MyBatis 只写接口就能查库，总觉得像变魔术。撕开魔术幕布，底座就三件套：**注解（Annotation）**是贴在类或方法上的“便利贴标签”（本身不干活）；**反射（Reflection）**是程序运行时的“X 光透视镜”，能照出任意类的字段、方法和便利贴并动态调用；**动态代理（Proxy）**则是“明星经纪人”——你以为你在直接调用目标方法，其实先经过了经纪人，它在方法前后偷偷帮你开了事务、打了日志、查了缓存。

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
        m.invoke(new ReflectDemo()); // 预期先打印 [拦截标签] 扣款操作，再打印 执行真实扣款...
    }
}
```

**新手最容易踩的坑**：自定义注解时忘了加 `@Retention(RetentionPolicy.RUNTIME)`！Java 注解默认保留策略是 `CLASS`，运行起来后就被 JVM 丢掉了，反射调用 `getAnnotation(...)` 永远返回 `null`，排查半天还以为反射坏了。

### 第 22 课 `【进阶精通】` JVM 内存结构（堆/栈/元空间）与双亲委派类加载

理解 JVM 内存，拿一家书房类比最清楚：**堆（Heap）**是大家共用的大仓库，几乎所有 `new` 出来的对象都堆在这儿，也是垃圾回收的主战场；**虚拟机栈（Stack）**是每个线程私有的“工作桌面”，每次调方法就放上一张“任务便签（栈帧）”记着局部变量，方法结束便签立刻撕掉；**元空间（Metaspace）**存的是类的图纸（类元数据），用的是本地内存。至于**双亲委派机制**，就是“遇事先问老领导”：你要加载 `java.lang.String`，子加载器绝不自己瞎加载，先一层层汇报给最顶级的启动类加载器，防止黑客自己写个山寨 `String` 类偷换核心库。

```java
public class JvmMemDemo {
    public static void main(String[] args) {
        Runtime rt = Runtime.getRuntime();
        long maxMb = rt.maxMemory() / (1024 * 1024);
        long freeMb = rt.freeMemory() / (1024 * 1024);
        System.out.println("堆最大可用(MB)=" + maxMb + "，当前空闲(MB)=" + freeMb);
        System.out.println("String 加载器=" + String.class.getClassLoader()); // null 代表顶级引导加载器
        System.out.println("本类加载器=" + JvmMemDemo.class.getClassLoader()); // AppClassLoader
    }
}
```

**新手最容易踩的坑**：分不清 `StackOverflowError` 和 `OutOfMemoryError` 的根因——写了个没出口的死递归把线程桌面叠穿，报的是**栈溢出** `StackOverflowError`；往 `static List` 里死命塞对象不释放把大仓库塞满，报的才是**堆内存溢出** `OutOfMemoryError: Java heap space`。

### 第 23 课 `【进阶精通】` GC 垃圾回收直觉（`G1` / `ZGC`）与 OOM 排查

C/C++ 程序员要自己手动 `free` 回收内存，忘还就漏、多还就崩；Java 的 **GC（垃圾回收器）**像自动保洁阿姨，从栈变量、静态变量这些“根节点（GC Roots）”顺藤摸瓜，**连不上的对象就是没人要的垃圾**，定期清走。JDK 21 默认用 **G1 GC**（把大堆切成一块块小格子，优先扫垃圾最多的格子，兼顾吞吐和低停顿）；如果对延迟极其苛刻（如金融撮合、实时网关），可以直接开启 **分代 ZGC（`-XX:+UseZGC -XX:+ZGenerational`）**，停顿时间能压到亚毫秒级。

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

**新手最容易踩的坑**：线上服务报了 OOM，第一反应直接重启完事，既没开 `-XX:+HeapDumpOnOutOfMemoryError` 留现场，也没保留 GC 日志，结果三天后半夜准时再崩一次。真正排查要把 `.hprof` 拖进 Eclipse MAT / VisualVM，一眼揪出霸占 80% 堆内存的“罪魁集合”。

### 第 24 课 `【进阶精通】` CLI 记账工具（`record` + `BigDecimal` + `Files` + `JUnit 5`）

纸上谈兵千遍，不如亲手把前 23 课的精华拧成一根绳！这个通关项目不依赖任何花哨框架，只用纯正 JDK 21 核心库打造一个**命令行记账本**：用 **`record`** 建不可变账目模型，用 **`BigDecimal`**（字符串构造）杜绝差 1 分钱，用 **`java.time.LocalDate`** 记日期，用 **`Files` + UTF-8 CSV** 持久化到磁盘，支持 `add` 记一笔、`list` 查明细、`sum` 算总支出。下面给你可直接编译运行的完整骨架，练完再给它补上 5 条 JUnit 5 单测（覆盖负数拦截、小数精度、空文件汇总）。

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

**新手最容易踩的坑**：记账备注里用户一旦输入英文逗号 `,`（例如 `"午餐,加鸡腿"`），直接 `split(",")` 会把整行 CSV 切错位！进阶练习时要学会校验输入或改用 JSON/转义处理，并且为 `args.length < 3` 与非数字金额做好友好提示，别让用户看到一屏红色堆栈。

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
> **⚠️ 避坑**：金额必须用 `new BigDecimal("0.1")` **字符串构造**（别传 `double 0.1`）；虚拟线程内警惕旧版 `synchronized` 包裹长阻塞 IO 导致载体线程钉住（Pinning，JDK 24+ 已极大改进）。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. 重写 `equals()` 就**必须同时重写 `hashCode()`**，否则放进 `HashMap/HashSet` 里找都找不到！集合遍历删除元素必用 `Iterator.remove()` 或 `removeIf()`。
2. 处理文件、流、JDBC 连接一律套 **`try-with-resources`** 自动关闭，别赌自己记得在 `finally` 里写 `close()`。
3. JDK 21 新项目果断拥抱 **`record` DTO + `sealed interface` + `switch` 模式匹配**，代码减半且编译器帮你防漏分支。

### 二、新人最常「交学费」常见问题与排查顺序
> ⚠️ 常见问题：拿 `==` 比较 `String`/`Integer`（128 以外全错）、拿 `double` 算钱差 1 分、在 `for-each` 循环里删集合报 `ConcurrentModificationException`。排查顺序：① 字符串用 `Objects.equals`，金额用 `BigDecimal(String)`；② 遍历删除改用 `Iterator.remove` 或 `removeIf`；③ 空指针用 `Optional` 和边界早返回封口。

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
