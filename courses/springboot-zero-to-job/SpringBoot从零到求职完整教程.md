# Spring Boot 从零项目经验到求职完整教程（49 课 · v1.1 · 2026-12 版）

> 适用人群：**刚看完黑马 Java 基础（JavaSE），没有项目与职场经验，想系统学透 Spring Boot 及后端求职全部必备知识，最终能独立交付项目、拿到 Java 后端 Offer 的学习者。**
>
> 技术基线（2026 年 12 月最新）：**JDK 25 LTS（兼容 17 / 21） + Spring Boot 4.2.x（兼容 4.1.x / 3.5.x） + MySQL 8.4 LTS + Redis 8.2+（原理与 7.x 通用） + Maven 3.9+ + Docker**（文中凡涉及黑马老视频常见的 JDK 8 / Boot 2.x 写法差异，均已明确标注）。

---

## 导读：如何使用本教程（先读这 3 分钟）

### 1. 这套教程的“生活化”学习法
每个抽象概念都按固定节奏拆解：
1. **一句话人话 + 类比**：先用开餐厅、跑外卖、搬仓库等生活场景建立直觉。
2. **核心知识点与代码**：最小可运行、真实职场规范写法，拒绝玩具代码。
3. **常见报错与踩坑**：提前告诉你新手 90% 会栽在哪。
4. **面试怎么问**：直接攒面试答题素材，不是死背八股。
5. **动手小作业**：学完不敲等于零，做完再勾掉右上角/标题前的复选框。

### 2. 两个关键投递节点（千万别“全部学完才投简历”！）

| 节点 | 学到哪里 | 可以做什么 |
| --- | --- | --- |
| **节点 A（试水投递）** | 完成 **第 0～30 课**（项目 1 部署上线）+ 提前刷 **60～80 道** LeetCode 简单/中等题 | **开始投实习 / 初级开发岗**，用真实面试题倒逼自己查漏补缺 |
| **节点 B（冲刺强 Offer）** | 完成 **第 0～48 课**（项目 2 带压测上线 + 场景设计 + 模拟面试） | 冲刺正式校招 / 中小型核心团队 / 高潜后端岗位 |

> **学习周期参考**（以真正敲代码、调试、部署为准，不是 2 倍速刷视频）：
> - 全职学习（6～8h/天）：节点 A 约 **1.5～2 个月**；节点 B 约 **4～6 个月**。
> - 业余学习（2～3h/天）：节点 A 约 **3.5～5 个月**；节点 B 约 **9～14 个月**。

### 3. Spring Boot 2 / 3 / 4 版本差异速查表（防被老教程坑）

| 对比项 | Spring Boot 2.x（老项目/老视频） | Spring Boot 3.x（主流过渡） | Spring Boot 4.x（最新稳定代） |
| --- | --- | --- | --- |
| 最低 JDK | JDK 8 | JDK 17（推荐 21） | JDK 17（推荐 21 / 25 LTS） |
| Servlet / 校验包名 | `javax.servlet.*` / `javax.validation.*` | `jakarta.servlet.*` / `jakarta.validation.*` | `jakarta.*`（Jakarta EE 11） |
| JSON 库 Jackson | Jackson 2（`com.fasterxml.jackson.*`） | Jackson 2（`com.fasterxml.jackson.*`） | **Jackson 3（`tools.jackson.*`）** |
| 自动配置注册文件 | `META-INF/spring.factories` | `AutoConfiguration.imports` | `AutoConfiguration.imports`（模块化更细） |
| 测试 Mock 注解 | `@MockBean` / `@SpyBean` | `@MockBean` / `@SpyBean` | **`@MockitoBean` / `@MockitoSpyBean`** |
| 特色新能力 | 基础 Web/Boot 生态 | GraalVM 原生、Observation | 原生 API 版本控制、声明式 HTTP、JSpecify 空安全、虚拟线程；**4.2.x（Spring 7.1）新增原生 OpenTelemetry/OTLP、AMQP 1.0，并正式弃用 `RestTemplate` / `TestRestTemplate`** |

### 4. 新手最懵的 20 个高频名词“一表通”（餐厅类比）

| 名词 | 一句话人话 | 餐厅类比 |
| --- | --- | --- |
| JDK | 编译和运行 Java 的基础环境 | 灶台与厨具箱 |
| 框架（Framework） | 别人搭好的半成品骨架 | 水电通好的样板店 |
| Spring / Spring Boot | 老牌大框架 / 开箱即用的精装版 | 散装零件盒 / 拎包开店 |
| Maven / `pom.xml` | 自动下载管理依赖的工具 / 购物清单 | 采购员 / 采购单 |
| Starter | 把常用一组依赖打包好的组合包 | 火锅开业套餐 |
| 内嵌 Tomcat / 端口 | 接收网络请求的内置窗口 / 窗口编号 | 点餐前台 / 8080 号窗口 |
| 自动配置 | 启动时按依赖自动打开默认开关 | 看菜下碟的智能店长 |
| HTTP / RESTful | 浏览器和后端对话的规则 / 接口设计风格 | 点餐语言 / 标准菜单格式 |
| JSON | 前后端传数据最常用的文本格式 | 统一格式的小票 |
| Controller | 接单并校验参数的入口层 | 前台服务员 |
| Service | 处理核心业务规则的逻辑层 | 掌勺厨师长 |
| Repository / Mapper | 读写数据库的持久层 | 仓库管理员 |
| Entity / DTO / VO | 对应表 / 接参传参 / 返回给前端的对象 | 货架单 / 点菜单 / 上菜摆盘 |
| 注解（Annotation） | 贴在类/方法上的说明标签 | 食材标签（易碎/加急） |
| IoC / 容器 | 不自己 `new`，由 Spring 统一创建管理对象 | 中央厨房统一配货 |
| Bean | 交给 Spring 容器管理的那个对象 | 中央厨房登记过的厨具 |
| DI（依赖注入） | 容器把需要的 Bean 自动递给你 | 服务员开台，厨房自动把锅递到位 |
| AOP | 不改业务代码，在前后统一加日志/权限/事务 | 统一装在厨房门口的打卡机 |
| 事务（Transaction） | 一组数据库操作要么全成功、要么全回滚 | 转账：扣钱和加钱必须同时成 |
| 中间件（Redis/MQ） | 帮主服务分担压力的独立工具组件 | 备菜台（缓存）/ 叫号机（队列） |

---

# 阶段一：环境搭建、JavaSE 强化衔接与工程化地基（第 0～6 课）

> 目标：第一天把开发环境配齐验证好；不重复学黑马讲过的 `if/for` 和 OOP，直接补齐**面试最爱问的集合/IO 底层**和**工程工具**，把第一个 Spring Boot 项目跑起来。

## 第 0 课：环境安装与第一天上手清单

**一句话人话**：写代码之前先把“灶台、锅碗瓢盆、水电燃气”一次装好并验收——否则后面每课都会被环境报错卡住心态。

**生活类比**：这就像正式开业前的**厨房验收单**，每一项都敲一条验证命令，看到绿灯再往下走。

### 1. 必装工具总表（2026 年推荐组合 · Windows / macOS / Linux）

| 工具 | 推荐版本 | 作用 | Windows / macOS / Linux 安装要点 |
| --- | --- | --- | --- |
| **JDK** | **JDK 25 LTS**（最新 LTS；企业存量 `JDK 21` / `17` 亦完全兼容 Boot 4） | 编译运行 Java 代码 | 统一配好 `JAVA_HOME` 并把 `bin` 放进 `PATH` 最前面；macOS 注意区分 **Apple Silicon（M1–M4, arm64）** 和 Intel（x64）；Linux 务必装 **`jdk`（含 `javac`）** 别只装 `jre` |
| **IDEA** | IntelliJ IDEA 2024+ / 2025+（Community 社区版也可完整学完） | 写代码与断点调试 | 社区版没有内置 Spring 向导时，直接用网页 [start.spring.io](https://start.spring.io) 生成 ZIP 解压打开；macOS 选对应芯片版本（Apple Silicon / Intel） |
| **Maven** | **Maven 3.9+** | 下载依赖与打包 | IDEA 内置即可；也建议装独立版并配置 `MAVEN_HOME` + 阿里云镜像加速（三端均支持命令行 `mvn`） |
| **MySQL** | **MySQL 8.4 LTS**（注意：`8.0` 已于 2026.04 停更 EOL） | 主数据库 | 三端均推荐用 **Docker**（`mysql:8.4`）最干净；字符集统一 **`utf8mb4`**，新版本默认禁用旧 `mysql_native_password`（Connector/J 8/9 原生兼容 `caching_sha2_password`） |
| **Redis** | **Redis 8.2+ 稳定版**（`8.0` 短期版已于 2026.12 EOL；原生内置 JSON/搜索/时序） | 内存缓存/分布式锁 | Windows 官方无原生新版，推荐 **Docker**（`redis:8.2-alpine` 或 `redis:8-alpine`）；macOS 可 `brew install redis` 或 Docker；Linux 可 `apt/dnf` 或 Docker（老项目 7.x 用法完全通用） |
| **Git** | 最新稳定版 | 代码版本管理 | 配好 `user.name`、`user.email`；Windows 用安装包/winget，macOS 自带或 `brew install git`，Linux 用 `apt/dnf` |
| **Apifox** | 最新桌面版（或 Postman） | 调试 HTTP 接口、管理接口文档 | Windows / macOS / Linux（AppImage）均有官方桌面版 |
| **Docker** | Desktop（Win/Mac）/ Engine（Linux） | 一键起 MySQL/Redis/MQ/MinIO/ES | Windows 开启 WSL2 后端并限内存（4～6GB）；macOS 装 Docker Desktop（M 芯片注意 `arm64/amd64` 镜像兼容）；Linux 装 **Docker Engine + Compose 插件**更轻量 |
| **可选 DB 客户端** | DBeaver（免费）/ DataGrip / Navicat | 可视化看表、跑 `EXPLAIN` | 三端通用且零成本首选 **DBeaver Community** |

### 1.1 三大系统一键安装与环境变量速查

**Windows（PowerShell / CMD）**：
```powershell
# 推荐用 winget 一键安装（Win10/11 自带），也可去官网下载安装包
winget install EclipseAdoptium.Temurin.21.JDK
winget install Git.Git
winget install Docker.DockerDesktop
# 图形界面配置环境变量：系统属性 → 环境变量 → 系统变量
# 新建 JAVA_HOME = D:\dev\jdk-21（路径不要含中文/空格）
# 编辑 Path，把 %JAVA_HOME%\bin 上移到最前面（防止被旧 JDK 8 抢占）
# 验证实际调用的 java 路径：
where java
```

**macOS（Terminal · zsh，M 系列芯片与 Intel 通用）**：
```bash
# 若未装 Homebrew，先按 brew.sh 官网命令安装
brew install --cask temurin@21 docker
brew install maven git redis dbeaver-community

# 在 ~/.zshrc 末尾追加（自动适配多版本 JDK 与芯片架构）
export JAVA_HOME=$(/usr/libexec/java_home -v 21)
export PATH="$JAVA_HOME/bin:$PATH"
source ~/.zshrc

# 查看本机所有已装 JDK 与路径：
/usr/libexec/java_home -V
which -a java
```

**Linux（Ubuntu/Debian 用 `apt`，CentOS/Rocky/Fedora 用 `dnf`）**：
```bash
# Ubuntu / Debian
sudo apt update && sudo apt install -y openjdk-21-jdk maven git curl lsof
# CentOS / Rocky / Fedora（可选替代）
# sudo dnf install -y java-21-openjdk-devel maven git curl lsof

# 写入 ~/.bashrc（若用 zsh 则写 ~/.zshrc）
echo 'export JAVA_HOME=$(dirname $(dirname $(readlink -f $(which javac))))' >> ~/.bashrc
echo 'export PATH="$JAVA_HOME/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc

# 若安装 Docker Engine 后不想每次加 sudo（重新登录生效）：
# sudo usermod -aG docker $USER
# 多版本 JDK 切换：sudo update-alternatives --config java
```

### 2. 第一天必改的 4 个 IDEA 设置（防无数莫名红线）
> 菜单入口差异：Windows / Linux 是 **`File → Settings`**（`Ctrl + Alt + S`）；macOS 是 **`IntelliJ IDEA → Settings`**（`Cmd + ,`）。项目结构快捷键：Win/Linux `Ctrl + Alt + Shift + S`，macOS `Cmd + ;`。

1. **文件编码全设 UTF-8**：`Settings → Editor → File Encodings`，全部选 `UTF-8`，勾选 `Transparent native-to-ascii conversion`。
2. **开启 Lombok 注解处理**：`Settings → Build → Compiler → Annotation Processors`，勾选 `Enable annotation processing`（否则用了 `@Data` / `@Slf4j` 依然满屏红线报错！）。
3. **指定 JDK（21 / 25 LTS）与 Maven 配置文件**：`Project Structure → SDK` 选 `21` 或 `25`（下文安装命令以仓库最普及的 `21` 为例，装 `25` 同理切换）；`Settings → Build → Build Tools → Maven` 指定你的 `settings.xml` 与本地仓库路径（Windows 尽量别放快满的 C 盘，macOS/Linux 默认 `~/.m2/repository` 即可）。
4. **必装插件（精简实用）**：`Lombok`、`MyBatisX`（或同类跳转插件）、`Translation`（划词翻译报错神技）、`Alibaba Java Coding Guidelines`（可选，帮你养成规约）。

### 3. Maven 阿里云镜像配置（`settings.xml`）
配置文件位置：
- **Windows**：`%USERPROFILE%\.m2\settings.xml`（例如 `C:\Users\你的用户名\.m2\settings.xml`）
- **macOS / Linux**：`~/.m2/settings.xml`（若目录不存在先 `mkdir -p ~/.m2`）

不配镜像国内下载 Spring Boot 依赖可能慢到怀疑人生甚至超时：
```xml
<settings>
  <mirrors>
    <mirror>
      <id>aliyunmaven</id>
      <mirrorOf>central</mirrorOf>
      <name>阿里云公共仓库</name>
      <url>https://maven.aliyun.com/repository/public</url>
    </mirror>
  </mirrors>
</settings>
```

### 4. IDEA 每天敲 100 遍的快捷键（Windows / Linux / macOS 对照）

| 常用操作 | Windows / Linux | macOS |
| --- | --- | --- |
| 全局搜类 / 文件 / 设置 | `Shift` 连按两下 | `Shift` 连按两下 |
| 全局搜文本（读老代码神技） | `Ctrl + Shift + F` | `Cmd + Shift + F` |
| 一键格式化代码 | `Ctrl + Alt + L` | `Cmd + Option + L` |
| 万能修复提示（导包/生成方法） | `Alt + Enter` | `Option + Return` |
| 跳到定义 / 跳到接口实现类 | `Ctrl + B` / `Ctrl + Alt + B` | `Cmd + B` / `Cmd + Option + B` |
| 最近打开的文件 | `Ctrl + E` | `Cmd + E` |
| 查看方法被谁调用（Find Usages） | `Alt + F7` | `Option + F7` |
| 断点单步跳过 / 步入 / 恢复运行 | `F8` / `F7` / `F9` | `F8` / `F7` / `F9`（部分 Mac 需加 `Fn`） |
| 调试时实时求值（Evaluate） | `Alt + F8` | `Option + F8` |

### 5. 第一天验收命令（三端终端通用 · 逐条跑绿再进第 1 课！）
```bash
java -version          # 期望看到 openjdk version "21.x.x"
javac -version         # 期望也是 21.x.x（别和 java -version 不一致！）
mvn -version           # 期望看到 Apache Maven 3.9+ 且 Java version 为 21
git --version          # 期望看到 git version 2.x
docker --version       # 期望看到 Docker version 2x.x（若暂不学 Docker 可留到第 27 课再装）
```

- **常见踩坑（分系统）**：
  - **Windows**：装过黑马 JDK 8 的电脑上 `java -version` 还是 `1.8`——检查环境变量 `PATH` 里有没有旧的 `Oracle\Java\javapath` 排在前面！用户名含中文偶尔会让工具报错，尽量把 JDK、Maven 仓库、项目放**纯英文无空格路径**（如 `D:\dev\jdk21`、`D:\code\`）；另外 PowerShell 里 `curl` 是别名，要调真实 curl 用 `curl.exe`。
  - **macOS**：装完新 JDK 若仍显示旧版本，用 `/usr/libexec/java_home -V` 确认并检查 `~/.zshrc` 是否执行了 `source ~/.zshrc`；M 系列芯片（arm64）如果某老旧镜像启动慢或报平台不匹配，留意 `--platform linux/amd64`。
  - **Linux**：运行 `javac` 提示找不到命令，通常是因为只装了 JRE，补装 `openjdk-21-jdk`（或 `java-21-openjdk-devel`）即可；执行 `docker ps` 报 `permission denied`，把当前用户加入 `docker` 组并重新登录。
- **动手作业**：跑通上面 5 条验证命令并把截图/记录保存好；用 Docker（或本机安装包）拉起 MySQL 8，并用 DBeaver 成功连上建一个测试库 `sb_study`。

---

## 第 1 课：集合底层核心（ArrayList、HashMap、String、equals & hashCode）

**一句话人话**：集合是你每天装数据的容器，面试官问底层不是刁难你，而是怕你把程序写慢、写爆内存或写错 Bug。

**生活类比**：`ArrayList` 像能自动换大桌子的长排餐桌；`HashMap` 像带编号抽屉的药柜，靠“药名算出的哈希号”直接定位抽屉，不用从头翻。

### 核心知识点
1. **`ArrayList` 扩容**：底层是 `Object[]` 数组。默认无参构造第一次 `add` 时分配容量 `10`；装满后扩容为原来的 **1.5 倍**（`oldCapacity + (oldCapacity >> 1)`），并复制数组。**实战建议**：已知大概数量时 `new ArrayList<>(expectedSize)` 减少扩容拷贝。
2. **`HashMap`（JDK 8+）必背原理**：
   - 底层结构：**数组 + 链表 + 红黑树**。
   - **为什么容量总是 2 的幂？** 为了把耗时的取模 `hash % n` 优化成位运算 `(n - 1) & hash`，且让散列更均匀。
   - **为什么负载因子默认 `0.75`？** 时间与空间的折中：太小浪费内存且频繁扩容；太大哈希冲突多、链表变长查询慢。
   - **什么时候转红黑树？** 单个桶链表长度 ≥ **8** 且数组总长度 ≥ **64**（数组小于 64 会先扩容而不是树化）；节点数降到 ≤ **6** 退回链表。
   - **线程安全吗？** **不安全！** 多线程并发 `put` 可能导致数据覆盖甚至扩容问题，并发场景用 `ConcurrentHashMap`。
3. **`String` 不可变性**：底层字符数组（JDK 9+ 改用 `byte[]` + 编码标记省内存）且类被 `final` 修饰。每次拼接产生新对象，**循环里拼字符串必须用 `StringBuilder`**（线程不安全但快）；`StringBuffer` 加了 `synchronized` 几乎很少在新代码里用。
4. **`equals` 与 `hashCode` 契约**：如果 `a.equals(b)` 为 `true`，则 `a.hashCode()` 必须等于 `b.hashCode()`。只重写 `equals` 不重写 `hashCode`，同一个逻辑对象放进 `HashSet` 或作 `HashMap` 的 Key 时会“查无此人”。

```java
// 正确写法示例：Java 16+ 的 record 自动生成正确的 equals/hashCode/toString
public record UserKey(Long tenantId, String username) {}

// 老式类需要同时重写（IDEA 可一键生成，或用 Objects.equals / Objects.hash）
// 循环拼接字符串规范：
StringBuilder sb = new StringBuilder();
for (String name : names) {
    sb.append(name).append(',');
}
```

- **常见踩坑**：在 `for-each` 遍历 `ArrayList` 时直接调用 `list.remove(x)` 会抛 `ConcurrentModificationException`（应使用 `Iterator.remove()` 或 `list.removeIf(...)`）；用 `Arrays.asList(...)` 或 `List.of(...)` 返回的集合调 `add/remove` 会抛 `UnsupportedOperationException`。
- **面试高频**：`HashMap` 的 `put` 流程？为什么 `String` 不可变？`HashMap` 允许 `null` 键吗？（允许 1 个 `null` 键、多个 `null` 值；`ConcurrentHashMap` **不允许** `null` 键/值，防止并发下 `get` 返回 `null` 产生歧义。）
- **动手作业**：写一段代码故意只重写 `equals` 不重写 `hashCode`，把两个字段相同的对象放进 `HashSet`，打印 `set.size()` 验证它变成 `2`，然后修好它。

---

## 第 2 课：Spring 底层必用的 5 个 Java 特性

**一句话人话**：Spring Boot 的所有“黑魔法”底层都不是魔法，全靠这 5 个 JavaSE 特性拼出来的。

**生活类比**：**注解**是贴在货箱上的标签；**反射**是仓库扫描仪，运行中看清标签并拆箱调方法；**动态代理**是在原方法外面套一个代办中介，先验票再办事；**泛型**是防拿错药的规格标签；**Lambda/Stream** 是流水线加工。

### 核心知识点
1. **泛型（Generics）**：把类型检查提前到编译期，如统一返回体 `Result<T>`、通用分页 `PageResult<T>`。注意 Java 是**类型擦除**，运行期 `List<String>` 和 `List<Integer>` 都是 `List`，所以反序列化泛型 JSON 时需要传递 `TypeReference`。
2. **注解（Annotation）**：本身没有任何逻辑，**只是元数据标记**！必须配合反射/字节码工具才有威力。记住两个元注解：`@Target`（贴在哪：类/方法/字段）和 `@Retention(RetentionPolicy.RUNTIME)`（保留到运行期才能被 Spring 扫描到）。
3. **反射（Reflection）**：在程序**运行时**通过 `Class<?>` 对象获取类的字段、构造器、方法并调用。Spring 创建 Bean、把请求参数塞进对象、扫描注解全靠反射。缺点是比直接调用慢、绕过部分访问限制，框架通常配合缓存使用。
4. **动态代理（Dynamic Proxy）**：Spring AOP 和 `@Transactional` 的核心。
   - **JDK 动态代理**：基于**接口**生成代理类（`Proxy.newProxyInstance`），目标类必须实现接口。
   - **CGLIB 代理**：基于**继承**生成目标类子类并重写方法，所以 `final` 类或 `final/private` 方法无法被代理。
5. **Lambda / Stream / `Optional`**：让集合过滤、映射、分组代码更清晰。注意 Stream 别嵌套太深导致难调试；`Optional` 主要用于返回值表达“可能为空”，别把它当方法参数或实体字段。

```java
@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
public @interface LogTime {
    String value() default "";
}

// Stream 常用组合：过滤启用用户 -> 按 ID 建 Map（注意重复 key 处理！）
Map<Long, String> idToName = users.stream()
        .filter(u -> u.enabled())
        .collect(Collectors.toMap(
                User::id,
                User::name,
                (oldVal, newVal) -> newVal // 必须写合并策略，防重复 key 抛异常
        ));
```

- **常见踩坑**：`Collectors.toMap` 遇到重复 Key 或 `value` 为 `null` 会直接抛异常；自定义注解忘记写 `@Retention(RetentionPolicy.RUNTIME)` 导致反射永远读不到。
- **面试高频**：JDK 动态代理和 CGLIB 区别？自定义注解为什么能生效？泛型擦除是什么？
- **动手作业**：定义一个 `@AutoRun` 注解，写一个 `main` 方法通过反射扫描一个类里所有带 `@AutoRun` 的方法并自动执行它们（这就是迷你版 Spring 扫描器！）。

---

## 第 3 课：IO / NIO 模型与 Netty 概念认知

**一句话人话**：搞懂计算机怎么“收发数据”，你才能真正理解 Tomcat 并发瓶颈、Redis 为什么快，以及 Dubbo/网关为什么用 Netty。

**生活类比**：
- **BIO（阻塞 IO）**：1 个服务员死等 1 桌客人点菜，客人犹豫 10 分钟，服务员就傻站 10 分钟（1 线程 1 连接）。
- **NIO（非阻塞 / IO 多路复用）**：1 个大堂经理（Selector/epoll）同时盯着 100 桌，哪桌举手（就绪事件）才派人去处理那一桌。

### 核心知识点
1. **BIO vs NIO vs AIO**：
   - BIO：面向流（Stream），同步阻塞，适合连接数极少且简单的场景。
   - NIO：面向缓冲区（Buffer）和通道（Channel），核心是 **Selector（多路复用器）**，底层在 Linux 上对应 **epoll**，单/少线程可支撑海量连接。
2. **零拷贝（Zero-Copy）**：传统读文件发网络要在“磁盘 → 内核缓冲区 → 用户缓冲区 → Socket 缓冲区 → 网卡”来回复制 4 次 + 多次上下文切换；`sendfile`/`mmap` 省去用户态来回搬运，大幅提升文件下载、Kafka 吞吐量。
3. **Netty 是什么**：Java 界最出名的高性能异步事件驱动 NIO 框架（封装了 JDK NIO 复杂且有历史 Bug 的 API，解决了粘包/拆包问题）。**初级开发一般不直接手写 Netty 业务**，但你用的 **Spring WebFlux、RocketMQ、Dubbo、Nacos、Redisson** 底层都有它。
4. **Java 21 虚拟线程（Virtual Threads）与传统 NIO**：虚拟线程让你能用“写同步阻塞代码的简单方式”，跑出极高的 IO 并发吞吐，大幅降低传统 Tomcat 线程池被慢 IO 打满的风险。

- **常见踩坑**：在普通 IO 操作（`InputStream` / `BufferedReader`）里忘记用 `try-with-resources` 关流，导致文件句柄泄漏（`Too many open files`）。
- **面试高频**：BIO、NIO、epoll 的区别？为什么 Kafka / Nginx / Redis 并发高？零拷贝是什么？
- **动手作业**：画一张对比图（纸笔或文档）：传统文件拷贝 vs 零拷贝分别经过哪些缓冲区；用 `try-with-resources` 安全读取一个文本文件并统计行数。

---

## 第 4 课：HTTP、Web 与前后端分离基础

**一句话人话**：后端就是“听懂 HTTP 请求、干完活、按 HTTP 规则吐回 JSON 结果”的程序。

**生活类比**：HTTP 就是**点餐协议**。前端发来的请求 = 一张点餐小票（去哪个窗口 `URL`、要买还是退 `Method`、会员卡号 `Header`、点什么菜 `Body`）；后端回的响应 = 状态灯（`200` 成功 / `404` 没这菜 / `500` 厨房炸了）+ 做好的菜（`JSON`）。

### 核心知识点
1. **HTTP 请求结构**：请求行（`POST /api/orders HTTP/1.1`）+ 请求头（`Content-Type: application/json`、`Authorization: Bearer xxx`）+ 请求体（JSON 数据）。
2. **常用方法与幂等性**（面试高频！）：
   - `GET`：查询（安全、幂等，参数放 URL）
   - `POST`：新增/复杂操作（**非幂等**，参数放 Body）
   - `PUT`：全量更新（幂等）
   - `PATCH`：局部更新
   - `DELETE`：删除（幂等）
   - *幂等*：同一个请求执行 1 次和执行 10 次，系统最终结果一致。
3. **必背状态码**：`200` 成功、`201` 创建成功、`301/302` 重定向、`400` 参数错、`401` 未登录、`403` 已登录但没权限、`404` 资源不存在、`409` 状态/唯一键冲突、`429` 限流、`500` 服务端代码崩了、`502` 网关收到上游坏响应、`504` 上游超时。
4. **JSON**：键值对文本，注意 **Java 的 `Long`（如 19 位雪花 ID）直接传给前端 JS 会精度丢失**（JS `Number` 安全整数仅 2^53 - 1），生产里通常把长整型 ID 序列化为字符串！
5. **Cookie / Session / Token 区别**：
   - **Cookie**：浏览器自动存、自动带的小纸条（受同源/CORS/CSRF 影响）。
   - **Session**：状态存在**服务端内存或 Redis**，浏览器 Cookie 里只放 `sessionId` 钥匙。
   - **Token（如 JWT）**：服务端签发一张带防伪签名的通行证，前端通常放 `Authorization` 请求头里，天生适合 App/小程序/跨域场景。

- **常见踩坑**：前端发 `GET` 却带 JSON Body（很多代理/服务器不支持）；混淆 `401`（你是谁？）和 `403`（我知道你是谁，但你不配）。
- **面试高频**：GET 和 POST 的区别？401 和 403 区别？Cookie、Session、JWT 各自优缺点？
- **动手作业**：打开浏览器开发者工具（Windows/Linux 按 `F12`，macOS 按 `Cmd + Option + I`）→ `Network`，随便访问一个网站点一个按钮，找一条 API 请求，指出它的 URL、Method、状态码、Request Headers、`Content-Type` 和返回 JSON。并安装 **Apifox**（或 Postman）。

---

## 第 5 课：Maven、Git 协作与 IDEA 断点调试实战

**一句话人话**：学会这三个工具，你才算从“学生写作业”跨进“工程师协作开发”。

**生活类比**：Maven = 管采购和打包的总务；Git = 给代码拍“时光机快照”并让多人不互相覆盖；IDEA 断点调试 = 让时间静止、逐行查案的慢动作回放器。

### 核心知识点
1. **Maven 核心**：
   - **GAV 坐标**：`groupId`（公司/组织）、`artifactId`（项目名）、`version`（版本），唯一标识一个 JAR 包。
   - **常用生命周期**：`clean`（删旧 `target/`）→ `compile` → `test` → `package`（打成 JAR）→ `install`（装进本地仓库）。
   - **依赖传递与冲突**：A 依赖 B(2.0)，C 依赖 B(1.8)，Maven 按“**最短路径优先 → 先声明优先**”仲裁。排查冲突用 IDEA 的 Maven 依赖树或命令 `mvn dependency:tree`。
   - **依赖作用域 `<scope>`**：`compile`（默认全阶段）、`test`（仅测试）、`runtime`（运行期才需要，如 MySQL 驱动）、`provided`（编译需要，部署时容器提供）。
   - **国内提速**：在 Maven `settings.xml` 配置国内镜像仓库（如阿里云 Maven 镜像）。
2. **Git 每天必用命令**：
   ```bash
   git clone <仓库地址>
   git checkout -b feat/order-export   # 切新功能分支，别直接在 main 上改！
   git status && git diff              # 提交前一定先看改了啥
   git add . && git commit -m "feat: add order export"
   git pull origin main --rebase       # 同步主干减少无用 merge 节点
   git push -u origin feat/order-export
   ```
   - **解决冲突原则**：先看清 `<<<<<<<` / `=======` / `>>>>>>>` 两边各自改了什么业务含义，**绝对不要盲目点 “Accept Mine” 覆盖同事代码！**
   - 必须配置 `.gitignore`（排除 `target/`、`.idea/`、`*.log`、真实密码配置）。
3. **IDEA 断点调试三板斧**：
   - 普通断点 + `Step Over (F8)` / `Step Into (F7)` / `Resume (F9)`。
   - **条件断点**（右键断点写 `orderId == 1001L`），循环 1000 次不用傻按。
   - **Evaluate Expression（Win/Linux `Alt + F8`，macOS `Option + F8`）**：程序暂停时实时跑一段表达式验证假设。

- **常见踩坑**：在 `pom.xml` 里改完依赖忘记点 IDEA 右侧“Reload All Maven Projects”；把 `target/` 或含数据库密码的文件 `git push` 上去。
- **面试高频**：Maven 依赖冲突怎么解决？`git merge` 和 `git rebase` 区别？
- **动手作业**：在本地建一个 Git 仓库，故意制造一次两个分支修改同一行引发的冲突，亲手解决并提交。

---

## 第 6 课：第一个 Spring Boot 项目跑起来

**一句话人话**：今天亲手把 Spring Boot 这家“精装餐厅”开张营业，在浏览器里访问到你写的第一个接口。

**生活类比**：去 [start.spring.io](https://start.spring.io) 勾好套餐生成毛坯框架 → 用 IDEA 打开等 Maven 送货 → 点绿三角通电 → 打开 `http://localhost:8080/hello` 看前台出餐。

### 标准项目目录结构
```text
demo-app/
├── pom.xml                             # 采购清单（父依赖 spring-boot-starter-parent + 所需 Starter）
├── src/main/java/com/example/demo/
│   ├── DemoApplication.java            # 唯一启动类（放最外层包！）
│   ├── controller/                     # 接单层
│   ├── service/                        # 业务层（接口 + impl 或小项目直接类）
│   ├── mapper/ (或 repository/)        # 数据层
│   ├── entity/ dto/ vo/                # 数据对象
│   ├── config/                         # 配置类
│   └── common/                         # 统一返回、异常、常量、工具
├── src/main/resources/
│   ├── application.yml                 # 核心配置文件
│   └── mapper/                         # MyBatis XML 文件
└── src/test/java/...                   # 单元测试
```

### 最小 `pom.xml` 复制模板（Spring Boot 4.x & 3.5.x 对照）
> 注意：下面以 **Spring Boot 4.x** 模块化 Starter 为例（`spring-boot-starter-webmvc`）。若你用 **Spring Boot 3.5.x**，只需把 3 个坐标改回老名字：`spring-boot-starter-webmvc` → `spring-boot-starter-web`、`spring-boot-starter-webmvc-test` → `spring-boot-starter-test`、`mybatis-plus-spring-boot4-starter` → `mybatis-plus-spring-boot3-starter`。

```xml
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>

    <parent>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-parent</artifactId>
        <version>4.2.1</version> <!-- 2026-12 最新稳定版；配套骨架工程暂保留已缓存测通的 4.1.1 -->
        <relativePath/>
    </parent>

    <groupId>com.example</groupId>
    <artifactId>demo-app</artifactId>
    <version>0.0.1-SNAPSHOT</version>

    <properties>
        <java.version>17</java.version> <!-- 推荐升至 21 以使用虚拟线程 -->
    </properties>

    <dependencies>
        <!-- Web MVC 核心（内嵌 Tomcat + Jackson 3） -->
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-webmvc</artifactId>
        </dependency>
        <!-- 参数校验（需要用数据库/校验时打开） -->
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-validation</artifactId>
        </dependency>
        <!-- 健康检查与监控端点 -->
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-actuator</artifactId>
        </dependency>
        <!-- MySQL 驱动 + MyBatis-Plus（接入数据库时取消注释，MP 需 >= 3.5.13 适配 Boot 4）
        <dependency>
            <groupId>com.mysql</groupId>
            <artifactId>mysql-connector-j</artifactId>
            <scope>runtime</scope>
        </dependency>
        <dependency>
            <groupId>com.baomidou</groupId>
            <artifactId>mybatis-plus-spring-boot4-starter</artifactId>
            <version>3.5.19</version>
        </dependency>
        -->
        <!-- WebMVC 测试（JUnit 5 + MockMvc + @MockitoBean） -->
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-webmvc-test</artifactId>
            <scope>test</scope>
        </dependency>
    </dependencies>

    <build>
        <plugins>
            <plugin>
                <groupId>org.springframework.boot</groupId>
                <artifactId>spring-boot-maven-plugin</artifactId>
            </plugin>
        </plugins>
    </build>
</project>
```

> 同目录下已附赠一套可直接用 IDEA 打开运行、带完整测试与 `Dockerfile` 的配套骨架工程：`springboot-demo-app/`。

### 最小启动类与第一个接口
```java
@SpringBootApplication // 核心组合注解：默认扫描本类所在包及所有子包！
public class DemoApplication {
    public static void main(String[] args) {
        SpringApplication.run(DemoApplication.class, args);
    }
}

@RestController
public class HelloController {
    @GetMapping("/hello")
    public String hello(@RequestParam(defaultValue = "world") String name) {
        return "Hello, " + name;
    }
}
```

- **看懂启动日志 3 个关键点**：
  1. `Starting DemoApplication using Java 21...`（确认 JDK 和版本没错）
  2. `Tomcat started on port 8080 (http)`（确认内嵌服务器端口）
  3. `Started DemoApplication in 1.5 seconds`（启动成功！）
- **新手最常遇的 3 个启动报错**：
  1. `Port 8080 was already in use`：上一个程序没关，改 `server.port: 8081` 或杀掉旧进程。
  2. `404 Whitelabel Error Page`：包放歪了（启动类没在 Controller 的上层包）或 URL 拼错。
  3. `Unsupported class file major version`：编译/运行的 JDK 版本不匹配（如 Boot 3/4 误用了 JDK 8）。
- **动手作业**：创建 JDK 21 + Spring Boot 项目（勾选 Web 依赖），启动后分别用浏览器和 Apifox 请求 `/hello?name=你的名字`，再故意把 `server.port` 改成 `9090` 并重启验证。

---

# 阶段二：Spring Boot 核心接口开发（第 7～12 课）

> 目标：独立写出**结构规范、参数严谨、日志清晰、文档齐全**的企业级 HTTP 接口。

## 第 7 课：Controller 与参数绑定（JSON 与时间坑）

**一句话人话**：Controller 的本职只有三件事：**接住参数 → 交给 Service → 包好结果返回**，千万别把业务逻辑全堆在里面！

### 4 种最常见的传参方式

| 场景 | URL/请求示例 | 注解 | 注意点 |
| --- | --- | --- | --- |
| 路径参数 | `GET /api/users/42` | `@PathVariable Long id` | 适合资源唯一标识 |
| 查询参数 | `GET /api/users?page=1&size=10` | `@RequestParam(defaultValue = "1") int page` | 默认必填，可配 `required = false` |
| JSON 请求体 | `POST /api/users` + JSON Body | `@RequestBody UserCreateDTO dto` | **一个方法只能有一个** `@RequestBody`；GET 一般不用 |
| 请求头 | `Header: X-Token: abc` | `@RequestHeader("X-Token") String token` | 常用于版本、设备、鉴权信息 |

```java
@RestController // = @Controller + @ResponseBody（方法返回值直接序列化为 JSON）
@RequestMapping("/api/v1/users")
public class UserController {
    @GetMapping("/{id}")
    public UserVO getById(@PathVariable Long id) { ... }

    @PostMapping
    public Long create(@RequestBody UserCreateDTO dto) { ... }
}
```

- **Jackson 与日期时间坑**：
  - 前后端时间格式建议统一为 `yyyy-MM-dd HH:mm:ss` 或 ISO-8601（带时区 `GMT+8` / `UTC`），别让前端收到 `[2026, 12, 26, 15, 30]` 这种数组！
  - **版本差异**：Boot 2/3 用 `com.fasterxml.jackson.*`（如 `@JsonFormat`）；**Boot 4 升级为 Jackson 3（`tools.jackson.*`）**，迁移或抄旧博客时留意包名变化。
  - **雪花算法 Long 精度坑**：前端 JS 超过 16 位数字会变 `...00`，序列化 `Long` 主键时常配置为 String。
- **常见踩坑**：用 `@Controller` 忘了加 `@ResponseBody` 导致把返回值当成网页模板名去找然后报 404/500；DTO 忘了无参构造或 Getter/Setter 导致反序列化字段全是 `null`（用 `record` 或 Lombok `@Data` 可规避）。
- **动手作业**：写一个包含 `GET /books/{id}`、`GET /books?keyword=&page=`、`POST /books` 的内存版（先用 `Map` 模拟）Controller，用 Apifox 全测通，包含 `LocalDateTime` 字段并确认输出是可读字符串。

---

## 第 8 课：标准分层架构与对象职责

**一句话人话**：别把一个饭店所有活都让老板一个人干——分层就是“各司其职”，以后改表结构不炸前端，换数据库不炸业务。

### 标准三层调用链
```text
HTTP 请求 → Controller（接参/校验/封装响应）
              ↓ 传 DTO / Query
            Service（核心业务规则/事务边界/编排）
              ↓ 传 Entity
            Mapper / Repository（纯 SQL / 数据读写）
              ↓
            MySQL / Redis
```
**返回时反过来**：`Entity` → 转成 **`VO`**（脱敏、拼接前端要展示的字段，**绝不把 `password` 哈希返回给前端！**）。

### 5 个天天打架的对象名词一次性分清

| 名称 | 全称 | 用在哪 | 例子（用户模块） |
| --- | --- | --- | --- |
| **POJO** | Plain Old Java Object | 统称简单 Java 类 | 上面所有对象广义上都算 POJO |
| **Entity / DO** | Data Object | **1:1 对应数据库表** | `UserEntity`（含 `passwordHash`、`deleted`） |
| **DTO** | Data Transfer Object | 接口入参 / 服务间传参 | `UserRegisterDTO`（含 `username`、`password`、`inviteCode`） |
| **Query** | 查询对象 | 列表搜索/分页条件 | `UserPageQuery`（含 `keyword`、`pageNum`、`pageSize`） |
| **VO** | View Object | **返回给前端展示** | `UserVO`（只含 `id`、`nickname`、`avatar`，无密码！） |

- **对象转换工具**：字段少时直接手写转换方法/构造器（最清晰、编译期安全）；字段多时强烈推荐 **MapStruct**（编译期生成纯 setter 代码，性能远高于反射版 `BeanUtils.copyProperties`）。
- **常见踩坑**：图省事直接拿 `Entity` 接 `@RequestBody`——用户随便多传一个 `"role": "ADMIN"` 就可能把管理员权限改出来（**Mass Assignment 越权漏洞**）！
- **动手作业**：设计用户注册和查询详情两组对象（`UserEntity`、`UserRegisterDTO`、`UserVO`），确保 `password` 不会出现在返回 JSON 中。

---

## 第 9 课：统一响应体、参数校验与全局异常处理

**一句话人话**：不管接口成功还是炸了，给前端的“小票格式”必须永远长一个样，别让前端一会儿收 JSON、一会儿收 Tomcat 报错网页。

### 1. 统一响应体 `Result<T>` + 错误码枚举
```java
public record Result<T>(int code, String message, T data, String traceId) {
    public static <T> Result<T> ok(T data) {
        return new Result<>(0, "ok", data, MDC.get("traceId"));
    }
    public static <T> Result<T> fail(ErrorCode ec, String detail) {
        return new Result<>(ec.code(), detail != null ? detail : ec.message(), null, MDC.get("traceId"));
    }
}
```
### 2. 参数校验（Bean Validation）
前端校验只为体验，**后端校验才为安全**（别人完全能绕过页面直接用 Apifox/curl 调你接口）。
```java
public record UserCreateDTO(
    @NotBlank(message = "用户名不能为空")
    @Size(min = 3, max = 20, message = "用户名长度 3~20")
    String username,
    @Email(message = "邮箱格式不正确")
    String email,
    @Min(value = 18, message = "需年满 18 岁")
    Integer age
) {}

@PostMapping
public Result<Long> create(@Valid @RequestBody UserCreateDTO dto) { ... }
```
### 3. 自定义业务异常 + `@RestControllerAdvice` 全局兜底
```java
public class BizException extends RuntimeException {
    private final ErrorCode errorCode;
    public BizException(ErrorCode errorCode, String message) {
        super(message);
        this.errorCode = errorCode;
    }
    public ErrorCode getErrorCode() { return errorCode; }
}

@Slf4j
@RestControllerAdvice
public class GlobalExceptionHandler {
    @ExceptionHandler(BizException.class)
    public Result<Void> handleBiz(BizException e) {
        log.warn("业务异常: code={}, msg={}", e.getErrorCode().code(), e.getMessage());
        return Result.fail(e.getErrorCode(), e.getMessage());
    }

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public Result<Void> handleValid(MethodArgumentNotValidException e) {
        String msg = e.getBindingResult().getFieldErrors().stream()
                .map(err -> err.getField() + ": " + err.getDefaultMessage())
                .findFirst().orElse("参数不合法");
        return Result.fail(ErrorCode.BAD_REQUEST, msg);
    }

    @ExceptionHandler(Exception.class)
    public Result<Void> handleUnknown(Exception e) {
        log.error("系统未知异常", e); // 详细堆栈只打进后端日志，绝不吐给前端！
        return Result.fail(ErrorCode.INTERNAL_ERROR, "服务开小差了，请稍后再试");
    }
}
```

- **常见踩坑**：**把异常堆栈直接 `return e.getMessage()` 给前端**（会暴露 SQL、表名、包名等安全信息）；在 `try-catch` 里把异常吞掉只写 `e.printStackTrace()`。
- **面试高频**：`GlobalExceptionHandler` 底层原理是什么？（Spring MVC 的 `ExceptionHandlerExceptionResolver`。）`@Valid` 和 `@Validated` 区别？（后者是 Spring 的，支持**分组校验**和校验 `@RequestParam`/`@PathVariable` 单个参数。）
- **动手作业**：故意传空用户名触发校验异常、抛一次 `BizException`、除零触发未知异常，验证三者返回的 JSON 结构完全一致且系统异常不泄漏堆栈。

---

## 第 10 课：配置管理与多环境隔离

**一句话人话**：开发连本地测试库，上线连正式生产库——绝不能每次上线前手动改代码！

### 核心知识点
1. **`application.yml` 规则**：冒号后面**必须有一个空格**；缩进只用空格绝不用 Tab。
2. **读取配置的两种姿势**：
   - 单个简单值：`@Value("${app.upload-dir}")`
   - **成组配置（推荐！）**：`@ConfigurationProperties(prefix = "app.storage")`，类型安全、支持校验（`@Validated`）、IDE 自动补全提示。
3. **多环境 Profile**：
   - `application.yml`（公共配置 + `spring.profiles.active: dev`）
   - `application-dev.yml`（开发）、`application-test.yml`（测试）、`application-prod.yml`（生产）
   - 上线启动时切换：`java -jar app.jar --spring.profiles.active=prod`
4. **安全红线**：数据库密码、Redis 密码、JWT 密钥、第三方 API Key **绝不能写死提交到 Git！** 用环境变量占位符：
   ```yaml
   spring:
     datasource:
       url: ${DB_URL:jdbc:mysql://localhost:3306/app_dev}
       username: ${DB_USER:root}
       password: ${DB_PASSWORD} # 生产环境强制由环境变量注入
   ```
5. **配置优先级（高 → 低）**：命令行参数 `--server.port=9090` > 环境变量 > 外部 `application-{profile}.yml` > JAR 包内 `application-{profile}.yml` > JAR 包内 `application.yml`。

- **常见踩坑**：YAML 里 `yes`/`no`/`on`/`off` 不加引号会被解析成布尔值；把 `prod` 的真实密码提交到了公开 GitHub 仓库（立刻会被爬虫扫走！）。
- **动手作业**：创建 `dev` 和 `prod` 两套 Profile，配置不同端口和自定义 `app.greeting`；打包后用命令行参数切换成 `prod` 验证生效。

---

## 第 11 课：日志体系与接口文档

**一句话人话**：代码在自己电脑能断点调试，**上了服务器只能靠日志破案！**

**生活类比**：`MDC traceId` 就像医院给每个病人发的“门诊号”，病人去了化验科、拍片室、药房（多个类和线程），搜一下这个门诊号就能把他这一趟的全套记录串起来。

### 核心知识点
1. **SLF4J + Logback**：代码里只面向 SLF4J 接口写（`log.info("下单成功, orderId={}, userId={}", orderId, userId)`），**永远用 `{}` 占位符，别用 `+` 拼接**（日志级别关闭时可避免无谓字符串拼接）。
2. **日志级别规范**：`ERROR`（必须有人报警处理）、`WARN`（可预期的异常/降级/业务拒绝）、`INFO`（关键业务节点：启动、下单、支付回调）、`DEBUG`（排查细节，生产默认关闭）。
3. **日志红线**：**绝不打印明文密码、身份证号、银行卡号、Token 全文**；循环里慎打 `INFO` 日志防止打爆磁盘；一定要配置**日志滚动策略**（按天 + 按大小切分，保留 14～30 天）。
4. **MDC `traceId`**：在最外层 Filter 生成一个 `UUID` 放进 `MDC.put("traceId", id)`，`finally` 里必须 **`MDC.clear()`**（否则 Tomcat 线程复用会导致串号！）。
5. **接口文档 OpenAPI / Swagger**：集成 **`springdoc-openapi`**——**Spring Boot 4 对应 `3.x` 分支**（如 `org.springdoc:springdoc-openapi-starter-webmvc-ui:3.2.0`），Boot 3 对应 `2.x`，用注解生成可在线调试的交互式文档；生产环境通常关闭 Swagger 页面以防暴露接口面。

- **常见踩坑**：在异常日志里写 `log.error("出错了: {}", e.getMessage())` 把堆栈丢掉了！正确写法是 `log.error("下单失败, orderId={}", orderId, e)`（异常对象放最后一位且不加 `{}`）。
- **动手作业**：写一个 `TraceIdFilter`，在 Logback 日志模板里加入 `[%X{traceId}]`，请求一次接口后在响应头和控制台日志里看到同一个 `traceId`。

---

## 第 12 课：文件处理、Filter/Interceptor、跨域 CORS 与外部接口调用

**一句话人话**：这一课把 Web 开发最后 4 个日常边角但天天碰到的功能一次配齐。

### 核心知识点
1. **`Filter`（过滤器）vs `Interceptor`（拦截器）**：
   - **Filter** 属于 Servlet 规范，在 `DispatcherServlet` **之前**执行，拿不到 Spring 的 Controller 方法/注解信息，适合做 **TraceId、编码、底层安全过滤**。
   - **Interceptor** 属于 Spring MVC，在 `DispatcherServlet` **之后**、Controller **之前**执行，能拿到 `HandlerMethod` 注解，适合做 **登录校验、权限检查、接口耗时**。
   - 执行顺序：`Filter 前 → DispatcherServlet → Interceptor preHandle → Controller → Interceptor postHandle → afterCompletion → Filter 后`。
2. **跨域（CORS）**：浏览器“同源策略”限制（协议/域名/端口任一不同就算跨域）。例如前端 `http://localhost:5173` 调后端 `http://localhost:8080`。**它是浏览器的安全限制，不是后端收不到请求！** 通过 Spring 的 `CorsConfiguration` 配置允许的源/方法/请求头解决；注意**配了 `allowCredentials(true)` 时 `allowedOrigins` 不能写 `*`，要写具体域名或 `allowedOriginPatterns`**。
3. **文件上传下载**：使用 `MultipartFile`；**必须校验**：文件大小上限、允许的后缀/MIME 类型、**重命名文件（UUID）防止 `../../` 路径穿越攻击**；生产大文件推荐走对象存储（OSS/MinIO，见第 27 课）。
4. **调用外部 HTTP 接口**：
   - **Spring Boot 3.2+ / 4 推荐**：`RestClient`（同步、流畅 API）或**声明式 HTTP 接口（`@HttpExchange`）**，Boot 4 已将其作为一等公民支持（测试推荐 `RestTestClient`）。
   - 认识旧代码里的 `RestTemplate`（**Spring Boot 4.2 起已正式标记弃用**，仅维护老项目时会见到）和 `WebClient`（响应式/非阻塞场景）。
   - **铁律**：调用任何外部 HTTP 接口**必须设置连接超时和读取超时**，否则对方卡死会把你线程池拖垮！

- **常见踩坑**：写了一个 `Interceptor` 但忘了实现 `WebMvcConfigurer.addInterceptors` 注册它；用 `RestClient`/`RestTemplate` 没设超时时间。
- **面试高频**：Filter、Interceptor 和 AOP 的区别及执行顺序？什么是跨域，怎么解决？
- **动手作业**：写一个拦截器统计每个接口耗时并打印 `WARN`（如果超过 200ms），再用 `RestClient` 调一个公开测试 API 并设置 2 秒超时。

---

# 阶段三：MySQL 与数据持久层（第 13～19 课）

> 目标：不只停留在 `SELECT *`，要能设计好表、写对事务、看懂索引、查出慢 SQL、回答底层 MVCC/锁/分库分表。

## 第 13 课：MySQL 建表规范与 SQL 进阶

**一句话人话**：表设计歪了，后面写一万行 Java 代码都是在打补丁。

### 企业建表 7 条铁律
1. **表名/字段名**全小写 + 下划线（如 `order_item`、`create_time`），**绝不用拼音和 SQL 保留字**（如 `order`、`desc`）。
2. **主键**：自增 `BIGINT UNSIGNED` 或分布式 ID，**尽量别用 UUID 字符串做 InnoDB 主键**（无序插入会导致 B+ 树频繁页分裂，性能差）。
3. **金额字段**：**必须用 `DECIMAL(12, 2)` 或整数“分” `BIGINT`**，**绝对禁止用 `FLOAT`/`DOUBLE`**（浮点精度会丢钱！）。
4. **时间字段**：推荐 `DATETIME`（范围大、不受时区隐式转换坑），通用审计字段 `create_time`、`update_time`。
5. **非空与默认值**：尽量 `NOT NULL` + 合理默认值，减少查询中到处判 `NULL` 和索引统计偏差。
6. **逻辑关联 + 索引**：大厂/高并发业务通常**不建物理外键**（影响并发写入和分库分表），改为应用层维护一致性 + 给关联字段建索引；业务唯一约束（如手机号、订单号）**必须加唯一索引 `UNIQUE KEY`** 兜底防并发重复插入！
7. **禁止 `SELECT *`**：浪费网络带宽、无法走覆盖索引、表加字段时容易反序列化报错。

```sql
CREATE TABLE `t_order` (
  `id`          BIGINT UNSIGNED NOT NULL COMMENT '订单主键',
  `order_no`    VARCHAR(32)     NOT NULL COMMENT '业务订单号',
  `user_id`     BIGINT UNSIGNED NOT NULL COMMENT '下单用户ID',
  `amount_cent` BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '实付金额(分)',
  `status`      TINYINT         NOT NULL DEFAULT 0 COMMENT '0待支付 1已支付 2已取消',
  `deleted`     TINYINT         NOT NULL DEFAULT 0 COMMENT '逻辑删除 0否 1是',
  `create_time` DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `update_time` DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_order_no` (`order_no`),
  KEY `idx_user_status_time` (`user_id`, `status`, `create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='订单主表';
```

- **动手作业**：设计一套“在线课程/预约系统”的 4 张核心表（用户、课程/资源、预约单、支付流水），每张表都标出主键、唯一索引和普通查询索引。

---

## 第 14 课：连接池与 ORM（HikariCP、MyBatis / MyBatis-Plus 对比 JPA）

**一句话人话**：每次查库都重新建立 TCP 连接和登录太慢了，**连接池**就是提前备好一群待命的传菜员；**ORM** 就是帮你把 SQL 查询结果自动装进 Java 对象里。

### 技术选型真相（国内招聘视角）

| 方案 | 特点 | 适用场景 | 国内求职占比 |
| --- | --- | --- | --- |
| **HikariCP** | Spring Boot 默认数据库连接池，极快 | 几乎所有项目 | 标配 |
| **MyBatis** | 手写 SQL 极灵活、方便调优 | 复杂报表、慢 SQL 要求高 | **极高** |
| **MyBatis-Plus (MP)** | MyBatis 增强版，单表 CRUD 零 SQL + 复杂仍可写 XML | 绝大多数业务项目 | **国内最主流** |
| **Spring Data JPA** | 面向对象、零 SQL、方法名自动生成查询 | 欧美/外企/标准领域模型 | 中等（外企偏多） |

### 致命安全红线：`#{}` vs `${}`
- **`#{name}`（预编译占位符）**：先编译 SQL 模板（`WHERE name = ?`），再把参数安全传进去——**100% 防止 SQL 注入**。
- **`${name}`（纯字符串拼接）**：直接拼进 SQL！如果用户输入 `' OR '1'='1`，整个数据库就泄密或被删库！仅允许在严格白名单校验后的动态表名/排序列名里使用。

### MyBatis 动态 SQL XML 完整示例（`src/main/resources/mapper/OrderMapper.xml`）
> 单表简单查询用 MyBatis-Plus `LambdaQueryWrapper`；多条件组合、复杂 JOIN 或报表 SQL 放 XML 里最清晰、最好调优！

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE mapper PUBLIC "-//mybatis.org//DTD Mapper 3.0//EN"
        "https://mybatis.org/dtd/mybatis-3-mapper.dtd">
<mapper namespace="com.example.demo.mapper.OrderMapper">

    <select id="searchOrders" resultType="com.example.demo.entity.OrderEntity">
        SELECT id, order_no, user_id, amount_cent, status, create_time
        FROM t_order
        <where>
            deleted = 0
            <if test="userId != null">
                AND user_id = #{userId}
            </if>
            <if test="orderNo != null and orderNo != ''">
                AND order_no = #{orderNo}
            </if>
            <if test="statuses != null and statuses.size() > 0">
                AND status IN
                <foreach collection="statuses" item="s" open="(" separator="," close=")">
                    #{s}
                </foreach>
            </if>
        </where>
        ORDER BY id DESC
        LIMIT #{offset}, #{size}
    </select>
</mapper>
```
*细节提醒*：`<where>` 会自动去掉多余的开头 `AND`/`OR`；所有参数都用 `#{}` 预编译占位符防注入；`collection="statuses"` 为空时必须先判断 `statuses.size() > 0`，否则生成 `IN ()` 直接 SQL 语法报错！

- **常见踩坑**：在 MyBatis-Plus 的 `QueryWrapper` 里把列写成 `"user_name"` 硬编码字符串（推荐用 **`LambdaQueryWrapper`** `User::getUsername`，重命名字段时编译期就能报错！）。
- **动手作业**：在你的 Spring Boot 项目中接入 MySQL + HikariCP + MyBatis-Plus，完成用户表的增删改查接口，并把 SQL 日志打出来验证走的是 `?` 预编译参数。

---

## 第 15 课：持久层高频实战技巧

**一句话人话**：真正干活时，单纯 `insert/selectById` 只占 20%，剩下 80% 都是分页、批量、并发防重和表变更管理。

### 6 个企业必备技巧
1. **分页与深分页优化**：常规用分页插件（MyBatis-Plus `PaginationInnerInterceptor`）。注意 **`LIMIT 1000000, 10` 会非常慢**（数据库要先扫描丢弃前 100 万行）。优化办法：**游标分页**（记住上一页最后一条的 `id`，下一页 `WHERE id > lastId ORDER BY id LIMIT 10`）或**延迟关联**（先只查主键 ID，再 JOIN 取整行）。
2. **批量插入**：别在 `for` 循环里调 1000 次 `mapper.insert()`（1000 次网络往返！）——用批量 SQL `INSERT INTO ... VALUES (...), (...), (...)`（每批 500～1000 条）并检查连接串开启 `rewriteBatchedStatements=true`。
3. **逻辑删除 + 唯一索引冲突坑！**：`UNIQUE KEY(username)` 遇上逻辑删除（`deleted=1`），下次同名注册就会报唯一键冲突！解法：改成 `UNIQUE KEY(username, deleted_token)`（未删为 0，删除时填 `id`），或直接把历史数据移到归档表。
4. **审计字段自动填充**：实现 `MetaObjectHandler`，自动填 `createTime` / `updateTime` / `createBy`，别在每个 Service 里手写一遍。
5. **乐观锁 vs 悲观锁**：
   - **悲观锁**：`SELECT ... FOR UPDATE`，查的时候就锁住行，适合冲突极高的短事务。
   - **乐观锁**：表加 `version` 字段，`UPDATE t SET stock = stock - 1, version = version + 1 WHERE id = ? AND version = ? AND stock > 0`。不加数据库行锁等待，判断受影响行数是否为 `1`。
6. **数据库变更管理（Flyway）**：把所有 `CREATE/ALTER TABLE` 脚本编成 `V1__init.sql`、`V2__add_status.sql` 放进代码仓库跟着上线，告别“我本地改了表忘了通知上线同学导致炸服”。

- **动手作业**：往表里插 1 万条测试数据，对比 `for` 循环单条插入和批量插入的耗时；再写出一条扣库存防超卖的 SQL（`WHERE id = ? AND stock >= ?`）。

---

## 第 16 课：Spring 事务管理与 8 大失效场景

**一句话人话**：事务保证“转账扣钱 + 加钱”绑定成原子操作，但 `@Transactional` 是新手踩坑最多的注解，面试几乎必问！

### 核心知识点
1. **ACID**：原子性（Undo Log）、一致性、隔离性（锁 + MVCC）、持久性（Redo Log）。
2. **四大隔离级别**：读未提交 → 读已提交（RC）→ **可重复读（RR，MySQL InnoDB 默认）** → 串行化。
3. **常用传播行为（重点记 3 个）**：
   - `REQUIRED`（默认）：有事务就加入，没事务就新建。
   - `REQUIRES_NEW`：不管外面有没有，**挂起外层，独立开一个新事务**（适合“不管下单成没成，审计日志必须落库”）。
   - `NESTED`：嵌套子事务（基于 Savepoint，子回滚不影响父，父回滚子跟着回滚）。

### `@Transactional` 8 大常见失效场景（面试必背！）
1. **同类内部自调用**：`this.b()` 没走 Spring 代理对象！（解法：拆到另一个 Bean 或避免自调用。）
2. **方法不是 `public`**（JDK/Spring 默认 AOP 限制）。
3. **异常被 `try-catch` 吞掉**没再抛出来。
4. **抛出受检异常（如 `IOException`）**：默认只回滚 `RuntimeException` 和 `Error`！生产规范：**永远显式写 `@Transactional(rollbackFor = Exception.class)`**。
5. **数据库引擎不支持事务**（如用了 MyISAM 而非 InnoDB）。
6. **目标类没被 Spring 容器管理**（自己 `new` 出来的）。
7. **多线程调用**：新线程拿不到当前线程 `ThreadLocal` 里的数据库连接/事务上下文。
8. **传播行为配错**（如配成 `NOT_SUPPORTED` / `NEVER`）。

- **额外大坑（长事务）**：**千万别在 `@Transactional` 方法里调远程 HTTP 接口、发邮件或做大文件处理！** 会把数据库连接池瞬间占满拖垮整站！
- **动手作业**：亲手写代码复现其中 3 个失效场景（自调用、吞异常、受检异常），确认数据库里数据真的没回滚，再逐个修好。

---

## 第 17 课：MySQL 索引底层与慢 SQL 调优

**一句话人话**：没有索引的查询就像一页页翻整本新华字典；有索引就是先查目录拼音表，3 次跳转定位到那一页。

### 核心知识点
1. **为什么 InnoDB 用 B+ 树而不是二叉树/哈希/B 树？**
   - 哈希不支持范围查询（`>`, `<`, `BETWEEN`）和排序；
   - B+ 树**非叶子节点只存索引键不存整行数据**，树极矮（3 层就能存约 2000 万行！），**磁盘 IO 次数极少**；
   - **叶子节点之间用双向链表相连**，范围查询和排序极其高效。
2. **聚簇索引 vs 二级索引 vs 回表 vs 覆盖索引**：
   - **聚簇索引**：主键 B+ 树，叶子节点直接存**整行数据**。
   - **二级索引（普通索引）**：叶子节点只存**索引列 + 主键值**。查其它列需要拿着主键值再回主键树查一次，这叫**回表**。
   - **覆盖索引**：你要查的列全都在这个二级索引里，**不用回表**，`EXPLAIN` 的 `Extra` 会出现 `Using index`，飞快！
3. **最左前缀原则**：联合索引 `(a, b, c)` 相当于按 `a` → `a,b` → `a,b,c` 排序。`WHERE b = 1` 无法直接走索引；`WHERE a = 1 AND b > 2 AND c = 3` 中 `c` 在范围查询后通常无法用于定位。
4. **`EXPLAIN` 重点看 4 列**：`type`（争取 `const`/`ref`/`range`，警惕 `ALL` 全表扫描）、`key`（实际命中哪个索引）、`rows`（预估扫描行数）、`Extra`（看到 `Using index` 笑，看到 `Using filesort` / `Using temporary` 警惕）。
5. **索引失效常见坑**：对索引列做函数/运算（`WHERE YEAR(create_time)=2026`）、隐式类型转换（字符串列传数字不加引号）、左模糊 `LIKE '%abc'`、`OR` 一侧没索引、**N+1 查询**（先查 100 个订单，再循环发 100 次 SQL 查用户 → 改成一次 `WHERE id IN (...)`）。

- **动手作业**：给 10 万条数据表写一条 `LIKE '%foo'` 和一条对时间列用 `DATE()` 的慢 SQL，用 `EXPLAIN` 对比修复前后的 `type` 与 `rows`。

---

## 第 18 课：MySQL 并发控制与三大日志（MVCC、锁、死锁）

**一句话人话**：十个人同时改同一张表、同时查同一份账，MySQL 靠 **MVCC（多版本快照）**让“读不堵写、写不堵读”，靠 **锁** 防两个“写”打架，靠 **三大日志** 保证断电不丢数据。

### 1. 三大日志分工（别再混了！）

| 日志 | 层级 | 作用 |
| --- | --- | --- |
| **Redo Log（重做日志）** | InnoDB 引擎层 | **崩溃恢复（Crash-Safe）**，物理日志，先写日志再刷盘（WAL），保障 **持久性 D** |
| **Undo Log（回滚日志）** | InnoDB 引擎层 | **回滚事务 + 实现 MVCC 多版本**，逻辑日志，保障 **原子性 A** |
| **Binlog（归档日志）** | MySQL Server 层 | **主从复制 + 数据恢复**，逻辑日志 |

*两阶段提交*：Redo Log `prepare` → 写 Binlog → Redo Log `commit`，保证主从数据一致。

### 2. MVCC（多版本并发控制）
- 每行记录有隐藏列 `trx_id`（最后修改事务 ID）和 `roll_pointer`（指向 Undo Log 历史版本链）。
- 事务快照读时生成 **ReadView**（记录当前活跃事务列表）。
  - **RC（读已提交）**：**每次 SELECT** 都生成新的 ReadView（所以可能读到别人刚提交的数据 → 不可重复读）。
  - **RR（可重复读）**：只在**第一次 SELECT** 时生成一次 ReadView，整个事务看同一份快照（解决不可重复读，并配合 **Next-Key Lock 临键锁** 基本避免幻读）。

### 3. 锁与死锁排查
- InnoDB 锁粒度：记录锁（Record Lock）、间隙锁（Gap Lock，RR 下锁住区间防幻读）、临键锁（Next-Key Lock = 记录+间隙）。
- **死锁常见原因**：事务 1 先锁 A 再锁 B，事务 2 先锁 B 再锁 A。
- **解决**：查 `SHOW ENGINE INNODB STATUS` 看死锁日志；**业务上按固定顺序加锁**、拆分大事务、给更新条件加准确索引（否则行锁可能退化锁更多行！）。

- **面试高频**：Redo/Undo/Binlog 各自干嘛？RC 和 RR 的 MVCC 区别？InnoDB 怎么解决幻读？
- **动手作业**：开两个 MySQL 客户端窗口，手动 `BEGIN;` 演示事务 A 更新未提交时，事务 B 在 RR 模式下看到的还是旧快照（MVCC 生效！）。

---

## 第 19 课：大数据量处理与分库分表入门

**一句话人话**：当单表到了几千万行，索引再优秀也开始喘气——这时候不是马上盲目上分库分表，而是**按成本从低到高逐级扩容**！

### 面试经典：“单表 5000 万行怎么办？”（标准升级梯子）
1. **第 1 层（最省事，先查SQL）**：补索引、消深分页、加 Redis 缓存、优化字段（拆分大字段如文章正文 `TEXT` 到副表）。
2. **第 2 层（读写分离）**：1 主多从，写走主库、报表/查询走从库（注意主从延迟问题：刚下单立刻查可能查不到 → 强制查主库）。
3. **第 3 层（冷热分离 / 归档 / 分区表）**：订单表只留近 6 个月热数据，历史订单定时归档到冷库或 ClickHouse/ES；或按月用 MySQL 分区表方便 `DROP PARTITION` 秒删旧数据。
4. **第 4 层（分库分表，最后大招）**：
   - **垂直拆分**：按业务拆库（用户库、订单库、商品库）；按冷热字段拆表。
   - **水平拆分**：同一张大表按规则（如 `hash(user_id) % 8` 或按时间）拆到 `t_order_0 ~ t_order_7`。常用中间件：**ShardingSphere**。

### 分库分表带来的 4 个痛苦（所以别乱拆！）
1. **分片键选择难**：按 `user_id` 分片，用户查自己订单飞快，但**运营按时间查全站订单**或按 `merchant_id` 查就会**跨所有分片广播查询**。解法：异构索引表（或同步一份到 **Elasticsearch** 专门做多维检索）。
2. **跨库分页/排序/JOIN 难**：不要做跨库 JOIN，改为内存组装或冗余字段。
3. **分布式 ID**：不能再用各表自增 ID 了（会撞车），改用雪花算法/号段（见第 41 课）。
4. **扩容迁移难**：从 8 表扩到 16 表时数据重分布（常用 2 的幂次倍扩容、双写校验迁移）。

### MySQL 主从同步原理与主从延迟解法（面试超高频）
读写分离不是魔法，背后靠 **3 个线程 + 2 个日志** 把主库改动抄到从库：
```text
主库写操作 → 写 Binlog
   → 主库 Binlog Dump 线程推送 Binlog 给从库
   → 从库 I/O 线程接收并写入本地 Relay Log（中继日志）
   → 从库 SQL 线程读取 Relay Log 并重放 SQL（单线程/多线程并行回放）
```
- **为什么会有主从延迟？** 大事务（一次性更新 50 万行）、从库机器配置差、高并发写主库但从库回放慢。结果就是：**用户刚付完款跳转到订单列表，查从库居然还是“待支付”！**
- **4 种工程解法**：
  1. **关键写后读强制走主库**（最常用，如刚下单/改密后立刻查）。
  2. **缓存过渡**：写主库同时把关键状态短暂写进 Redis，紧接着的读先走缓存。
  3. **半同步复制（Semi-Sync）**：主库提交前至少等一个从库收到并落盘 Relay Log 再返回成功（牺牲一点点延迟换更高可靠性）。
  4. **拆大事务 + 升级从库硬件 + 开启并行复制（MTS）**。

- **动手作业**：画一个“用户下单表 1 亿行”方案图：说明你选什么分片键、运营后台按手机号/日期查单怎么解决、历史订单怎么归档，并标出“下单后立即跳转详情页”如何避免主从延迟。

---

# 阶段四：Spring 核心原理与安全（第 20～25 课）

> 目标：跨越“只会贴注解”的初级阶段，真正讲清 **IoC、Bean 生命周期、AOP、MVC 流程、自动配置** 并亲手写出 Starter 和权限系统。

## 第 20 课：IoC 与 DI 深度拆解（含循环依赖三级缓存）

**一句话人话**：以前你想用对象得自己 `new`（自己找零件组装）；**IoC（控制反转）**把创建权交给 Spring 容器，**DI（依赖注入）**就是你需要哪个零件，容器直接给你递过来。

### 核心知识点
1. **常用注册 Bean 注解**：`@Component`（通用）、`@Service`（业务）、`@Repository`（持久层，额外带数据异常转换）、`@Controller`/`@RestController`（Web）、`@Configuration` + `@Bean`（注册第三方类，如 `RestClient`/`RedisTemplate`）。
2. **注入方式对比（生产必选构造器注入！）**：
   - 字段注入 `@Autowired private UserService userService;`：**不推荐！** 无法设 `final`、脱离容器没法直接 `new` 写单元测试、容易隐藏“依赖过多（代码坏味道）”。
   - **构造器注入（官方推荐）**：
     ```java
     @Service
     @RequiredArgsConstructor // Lombok 自动为 final 字段生成构造器；单构造器时 Spring 自动注入
     public class OrderService {
         private final UserService userService;
     }
     ```
3. **同接口多实现冲突**：报错 `NoUniqueBeanDefinitionException` → 用 `@Primary` 指定默认，或注入处加 `@Qualifier("alipayService")`。
4. **循环依赖 & 三级缓存（高频原理题）**：
   - 场景：A 依赖 B，B 依赖 A。**构造器注入的循环依赖 Spring 无法解决**（直接启动失败；解法：拆出公共 C 服务或重构边界，别无脑加 `@Lazy` 掩盖设计烂味！）。
   - **Setter/字段注入**单例循环依赖靠 **三级缓存**：
     - 一级 `singletonObjects`：成品 Bean。
     - 二级 `earlySingletonObjects`：半成品 Bean（防止重复创建代理对象）。
     - 三级 `singletonFactories`：保存 `ObjectFactory` 工厂，**核心目的只有一个：需要被代理时提前生成 AOP 代理对象**，保证最终注入的引用和成品是同一个对象！
   - *Boot 2.6+ 默认已禁止循环依赖*，所以平时应该从架构上杜绝它。
5. **常考小点：`BeanFactory` vs `ApplicationContext`**：
   - `BeanFactory` 是 Spring 最顶层的核心接口，只提供最基础的 Bean 管理（且默认**延迟加载**，第一次 `getBean` 才创建）；
   - `ApplicationContext` 继承自 `BeanFactory`，是日常真正用的“完整容器”，额外提供**国际化、事件发布（`ApplicationEvent`）、资源加载、环境变量**，且默认**启动时就预实例化所有单例 Bean**（配置错启动就能立刻发现！）。

- **面试高频**：IoC 和 DI 区别？`BeanFactory` 和 `ApplicationContext` 区别？为什么推荐构造器注入？为什么三级缓存不能只用二级缓存？
- **动手作业**：把项目里所有字段 `@Autowired` 改成 `private final` + `@RequiredArgsConstructor`，并故意写一个 A↔B 循环依赖看 Spring Boot 的清晰报错信息。

---

## 第 21 课：Bean 生命周期与作用域

**一句话人话**：一个 Bean 从图纸（`BeanDefinition`）变成能干活的对象再光荣退休，要经过一条严格的标准流水线——理解它，你才知道在哪里做自定义扩展。

### 作用域（Scope）与线程安全大坑
- **`singleton`（默认单例）**：整个容器只有 **1 个实例**，所有并发请求共用！
  - **铁律**：**绝对禁止在 `Controller`/`Service` 里定义可变的共享成员变量！**（如 `private Long currentUserId;` — 会导致 A 用户串到 B 用户的数据！请求级数据放方法局部变量或用完即清的 `ThreadLocal`。）
- `prototype`（每次获取新建）、`request`（每个 HTTP 请求一个）、`session`（每个会话一个）。

### 生命周期核心流程（抓主干，不用死记几十个类名）
```text
1. 扫描解析 → 生成 BeanDefinition（图纸）
2. 实例化（调用构造器分配内存，属性此时还是 null）
3. 属性填充（完成 DI 依赖注入）
4. Aware 回调（如 BeanNameAware、ApplicationContextAware）
5. BeanPostProcessor.postProcessBeforeInitialization（前置扩展）
6. 初始化（@PostConstruct → InitializingBean → init-method）
7. BeanPostProcessor.postProcessAfterInitialization（后置扩展 → AOP 动态代理就在这里生成！）
8. 就绪，放入一级缓存供业务使用
9. 容器关闭时销毁（@PreDestroy → DisposableBean）
```

- **常见踩坑**：在**构造器**里直接访问 `@Autowired` 字段或 `@Value` 字段（报 `NullPointerException`！因为属性填充在构造器之后，应在 `@PostConstruct` 或改用构造器注入！）。
- **面试高频**：Bean 是线程安全的吗？Bean 生命周期有哪些阶段？AOP 代理是在生命周期哪一步产生的？
- **动手作业**：写一个 Bean，分别在构造器、`@PostConstruct`、`BeanPostProcessor` 前/后置、`@PreDestroy` 打日志，启动再停止项目，亲眼观察打印顺序。

---

## 第 22 课：AOP 与动态代理实战

**一句话人话**：如果每个接口都要记操作日志、校验防重复提交、算耗时，复制粘贴 100 遍太蠢了——**AOP** 让你写一次“切面”，自动套用到所有打了标记的方法前后。

### 5 个术语一秒懂
- **切面（Aspect）**：你要横切加进去的功能类（如 `OpLogAspect`）。
- **连接点（JoinPoint）**：所有可能被拦截的方法。
- **切点（Pointcut）**：规则表达式——“到底拦截哪些方法”（推荐拦截**自定义注解** `@annotation(...)` 最精准）。
- **通知（Advice）**：在什么时候执行（`@Before`/`@After`/`@AfterReturning`/`@AfterThrowing`/最常用的 **`@Around` 环绕通知**）。
- **织入（Weaving）**：生成代理对象把切面套上去的过程。

### 实战：自定义注解 + AOP 记录操作日志
```java
@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
public @interface OpLog {
    String action();
}

@Slf4j
@Aspect
@Component
public class OpLogAspect {
    @Around("@annotation(opLog)")
    public Object around(ProceedingJoinPoint pjp, OpLog opLog) throws Throwable {
        long start = System.currentTimeMillis();
        try {
            Object result = pjp.proceed(); // 放行执行原业务方法
            log.info("操作成功 action={} cost={}ms", opLog.action(), System.currentTimeMillis() - start);
            return result;
        } catch (Throwable e) {
            log.warn("操作失败 action={} err={}", opLog.action(), e.getMessage());
            throw e; // 必须继续抛出，否则全局异常处理器和事务都会失效！
        }
    }
}
```

- **常见踩坑**：在 `@Around` 里忘了 `return pjp.proceed()` 导致接口永远返回空；吞掉异常没重抛；同类自调用不触发切面（原因与 `@Transactional` 同源：没走代理对象！）。
- **动手作业**：再写一个 `@NoRepeatSubmit` 注解切面（先用内存 `ConcurrentHashMap` 占位演示，学完第 34 课后升级成 Redis 版）。

---

## 第 23 课：Spring MVC 请求全流程 & Spring Boot 自动配置源码

**一句话人话**：今天揭开两大黑盒——**一条请求到底怎么找到你的方法？** 和 **Spring Boot 为什么啥都没配就能跑？**

### 1. Spring MVC 核心调度链
```text
HTTP 请求
 → Filter 链（编码/TraceId/安全）
 → DispatcherServlet（总调度员，前端控制器）
 → HandlerMapping（按 URL + Method 找到目标 Controller 方法和拦截器链）
 → HandlerInterceptor.preHandle()
 → HandlerAdapter（调用参数解析器绑定 @RequestBody/@PathVariable 等，反射执行方法）
 → HttpMessageConverter（Jackson 把返回值序列化为 JSON）
 → （若抛异常 → ExceptionHandlerExceptionResolver 交给 @RestControllerAdvice）
 → HandlerInterceptor.postHandle() / afterCompletion()
 → 写回 HTTP 响应
```

### 2. Spring Boot 自动配置核心原理
1. `@SpringBootApplication` 是三合一注解：
   - `@SpringBootConfiguration`（标记配置类）
   - `@ComponentScan`（扫描当前包及子包）
   - `@EnableAutoConfiguration`（核心！）
2. `@EnableAutoConfiguration` 导入 `AutoConfigurationImportSelector`，读取各 Starter 包下 `META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports`（*Boot 2.x 是 `spring.factories`*）里列出的候选自动配置类。
3. 每个自动配置类都贴满 **条件装配注解**：
   - `@ConditionalOnClass`：类路径上有这个类才生效（比如加了 Redis 依赖才配 Redis）。
   - `@ConditionalOnMissingBean`：**你自己没手写定义，它才提供默认 Bean**（所以你的自定义配置永远能覆盖默认！）。
   - `@ConditionalOnProperty`：配置文件里某个开关打开才生效。

- **调试神技**：在 `application.yml` 加 `debug: true`，启动时 Spring Boot 会直接打印一份 **ConditionEvaluationReport**（哪些自动配置生效了、哪些没生效及原因）！
- **动手作业**：打开 `debug: true` 启动项目，在控制台找一个 `Positive matches`（生效）和一个 `Negative matches`（未生效）的自动配置类，读懂原因。

---

## 第 24 课：亲手封装一个自定义 Starter

**一句话人话**：学会“用别人写的 Starter”是初级，能“**按公司规范自己封装一个 Starter 给全团队用**”就是简历上的亮眼工程能力！

### 最小 Starter 结构（例如 `greeting-spring-boot-starter`）
```text
greeting-spring-boot-starter/
├── pom.xml
├── src/main/java/com/example/greeting/
│   ├── GreetingProperties.java          # @ConfigurationProperties(prefix = "app.greeting")
│   ├── GreetingService.java             # 提供的核心能力类
│   └── GreetingAutoConfiguration.java   # @AutoConfiguration + 条件装配
└── src/main/resources/
    └── META-INF/spring/
        └── org.springframework.boot.autoconfigure.AutoConfiguration.imports
```

```java
@AutoConfiguration
@EnableConfigurationProperties(GreetingProperties.class)
@ConditionalOnProperty(prefix = "app.greeting", name = "enabled", havingValue = "true", matchIfMissing = true)
public class GreetingAutoConfiguration {
    @Bean
    @ConditionalOnMissingBean // 允许业务方自定义覆盖！
    public GreetingService greetingService(GreetingProperties props) {
        return new GreetingService(props.getPrefix());
    }
}
```
在 `AutoConfiguration.imports` 中写入一行全限定类名：
`com.example.greeting.GreetingAutoConfiguration`

- **最佳实践**：写完后执行 `mvn install` 装入本地仓库，在另一个干净项目引入该依赖，零 Java 配置直接注入 `GreetingService` 使用；再自己声明一个同类型 `@Bean` 验证默认实现自动退让。
- **常见踩坑**：在 Starter 模块打包时误用了 `spring-boot-maven-plugin` 打成不可引用的可执行 Fat JAR（工具/Starter 库**必须是普通 JAR**！）。
- **动手作业**：亲手做完 `greeting-spring-boot-starter`，在另一个项目成功引用、配置覆盖并写进你的个人作品集。

---

## 第 25 课：认证授权与 Web 安全（RBAC + Spring Security）

**一句话人话**：**认证**是确认“你是谁（登录）”；**授权**是确认“你能干什么（权限）”。安全漏一个洞，上线就是裸奔。

### 核心知识点
1. **密码存储红线**：**绝不明文存，也绝不裸用 MD5/SHA1**（彩虹表秒破）！必须用慢哈希加盐算法 **`BCryptPasswordEncoder`**（内置随机盐，相同密码每次哈希结果都不同）。
2. **Session vs JWT 生产选型**：
   - **JWT 难点**：天生无状态，**没法立即强制踢下线或改权限生效**！生产常见折中方案：**短效 Access Token（15～30 分钟）+ Redis 管理的 Refresh Token（7 天）**，或直接 **随机 UUID 不透明 Token + Redis 存用户会话**（简单可控，改权限秒生效！）。
3. **RBAC 经典五表模型**：`sys_user`（用户）、`sys_role`（角色）、`sys_permission`（菜单/接口权限）、`sys_user_role`、`sys_role_permission`。用户不直接绑权限，而是通过角色解耦。
4. **Spring Security 核心概念**：底层就是一串 **`SecurityFilterChain`**（本质是 Filter 链）。前后端分离下通常关闭默认表单登录和无状态 API 的 CSRF、设置 `SessionCreationPolicy.STATELESS`，把你的 Token 解析过滤器插到 `UsernamePasswordAuthenticationFilter` 之前，把用户信息放进 `SecurityContextHolder`。*注意：Boot 3/4 使用 Lambda DSL 写法，别抄 Boot 2 早已废弃的 `WebSecurityConfigurerAdapter`！*
5. **Web 五大高危漏洞红线**：
   - **SQL 注入**（禁止 `${}` 拼参）
   - **水平越权（最常见！）**：A 用户把 URL 的 `/orders/1001` 改成 `/orders/1002` 就看到了 B 的订单 → **后端查询/修改必须带 `AND user_id = #{currentUserId}`！**
   - **垂直越权**：普通用户直接调 `/admin/deleteUser` → 方法级 `@PreAuthorize("hasAuthority('user:delete')")`。
   - **XSS**：前端渲染转义 + 后端过滤富文本。
   - **敏感数据脱敏**：返回手机号 `138****1234`、身份证号脱敏。
6. **OAuth2 / OIDC 与 CSRF 原理速懂（安全面试高频补充）**
   - **OAuth2（开放授权）**：解决“**在不把密码交给第三方的前提下，让它代你访问有限资源**”（如用 GitHub/微信登录某网站、或小程序授权）。最安全常用的是 **授权码模式（Authorization Code）**：跳转认证服务器登录 → 回调带回一次性短效 `code` → 后端带着 `code` + `client_secret` **服务端私密换取** `access_token`（前端全程碰不到密钥）。
   - **OIDC（OpenID Connect）**：在 OAuth2 之上补了一层标准**身份认证**协议，额外签发 JWT 格式的 **`id_token`**（明确告诉你“登录的是哪个用户”），企业单点登录（SSO）标准做法。
   - **CSRF（跨站请求伪造）原理与防护**：攻击者诱导已登录的你点开恶意网页，恶意网页悄悄向银行接口发起表单/请求，**浏览器会自动带上你的银行 Cookie**！
     - *防护 3 招*：① Cookie 设置 **`SameSite=Lax`（或 `Strict`）**；② 表单/写接口校验随机 **CSRF Token**（恶意网站读不到）；③ 前后端分离把 JWT 放 **`Authorization: Bearer ...` 请求头**而非 Cookie（浏览器不会自动跨站附带，天然免疫传统 CSRF）。
7. **企业 SaaS 必备概念：多租户数据隔离（`tenant_id`）**
   - 如果你做一套系统卖给 100 家不同公司（租户 A 绝不能看到租户 B 的数据！），有 3 种隔离方式：
     - **独立数据库**（隔离最强、最贵，适合大客户）；
     - **独立 Schema**（中等折中）；
     - **共享库共享表 + `tenant_id` 字段**（最省成本、最常见！每张业务表带 `tenant_id`，用 MyBatis-Plus `TenantLineInnerInterceptor` 自动在所有 SQL 里拼接 `AND tenant_id = ?`，防止程序员漏写造成严重数据串户事故！）。

- **动手作业**：实现一套登录 + 获取当前用户信息 + 管理员接口鉴权的最小 RBAC 闭环，并用 Apifox 验证“普通用户调管理员接口返回 `403`、未登录返回 `401`、A 查 B 订单被拒绝”。

---

# 阶段五：企业高频业务、工程规范与项目 1（第 26～30 课）

> 目标：补齐网课不教但公司天天写的硬功夫，并完成 **【里程碑项目 1】** 真正部署上线。学完本阶段即可到达 **节点 A（试水投实习 / 初级岗）**！

## 第 26 课：企业高频业务套路实战（导入导出、状态机、延时关单、对账）

**一句话人话**：CRUD 谁都会，但业务里最容易出资损事故的恰恰是**报表爆内存、订单乱跳状态、回调丢失**这 4 件事。

### 4 大天天遇到的业务套路
1. **大文件 Excel 导入导出（Apache Fesod / FastExcel · 原 EasyExcel）**：用传统 Apache POI 读 10 万行 Excel 会把整个文件加载进内存 → **直接 OOM 炸服！** 过去大家常用阿里 **EasyExcel**（基于 SAX 流式逐行读取/分批写入），但 **EasyExcel 已于 2025 年 9 月归档停更**——原班作者先推出 API 兼容的 **FastExcel（`cn.idev.excel:fastexcel`）**，现已正式演进进入 Apache 孵化器成为 **Apache Fesod（`org.apache.fesod:fesod-sheet`）**！新项目优先选 Apache Fesod（面试说出这条演进路线非常加分），每攒 500 条批量校验落库一次，并设置 `Content-Type` 与防中文乱码的 `Content-Disposition`。
2. **订单状态机**：
   - 合法流转示例：`待支付(0) → 已支付(1) → 已发货(2) → 已完成(3)`，以及 `待支付(0) → 已取消(4)`。
   - **绝对禁止只写 `UPDATE t_order SET status = 1 WHERE id = ?`！**
   - **正确写法（CAS 条件更新）**：`UPDATE t_order SET status = 1 WHERE id = ? AND status = 0`（判断受影响行数为 `1` 才算流转成功！防“刚超时取消又收到支付回调”造成状态乱跳）。
3. **延时关单（下单 30 分钟未支付自动取消）**：
   - *小项目/低量*：定时任务每分钟扫 `status=0 AND expire_time <= NOW()`（必须加索引 + 分批 limit 100）。
   - *中高并发*：MQ 延时消息 / 死信队列（见第 35 课）或 Redis 延迟队列；**生产最佳实践：MQ 延时为主 + 定时扫表兜底补偿！**
4. **对账与补偿**：外部支付回调可能因网络抖动丢失。必须有 **主动查单重试任务 + T+1 日终账单对账**（比对本库订单与渠道账单，标记差异告警人工或自动补单）。

- **动手作业**：画一张完整的订单状态转移表（哪些旧状态允许跳到哪些新状态），并写出一个 `OrderStateMachine` 校验类 + CAS 更新 SQL。

---

## 第 27 课：第三方服务对接与实时推送（支付沙箱、OSS、WebSocket/SSE）

**一句话人话**：学会把你写的单机程序接到真实世界——能收钱、能存图片视频、能主动给浏览器推消息。

### 核心知识点
1. **第三方支付接入通用流程（以支付宝/微信沙箱为例）**：
   ```text
   前端点付款 → 后端创建本地待支付订单 → 后端调支付平台下单API拿到支付链接/参数
   → 用户在沙箱完成付款 → 支付平台异步回调你的公网接口（Notify URL）
   → 【关键 3 步】① 验签（防伪造请求！） ② 校验订单号和实付金额 ③ 幂等更新状态 + 立刻按要求返回 success
   ```
   *绝对禁止信任前端传来的“支付成功”或金额参数！*
2. **对象存储（OSS / MinIO）**：生产图片/视频/文档绝不存服务器本地磁盘（集群扩容就丢、占机器 IO）。使用 **MinIO（本地 Docker 就能跑的兼容 S3 的对象存储）** 或阿里云 OSS。进阶推荐 **前端直传（后端只签发临时预签名 URL / STS 凭证）**，省掉文件经过你应用服务器的带宽！
3. **服务端实时推送（轮询 vs SSE vs WebSocket）**：
   - **短轮询**：前端每隔 3 秒问一次，简单但费资源。
   - **SSE（Server-Sent Events）**：基于 HTTP 单向长连接，**服务端往前端推流**（大屏数据、**大模型 AI 逐字流式输出**最爱用！Spring MVC `SseEmitter` 几行就搞定）。
   - **WebSocket**：全双工双向长连接，适合聊天室、协同编辑（注意集群部署下连接在某一台机器内存里，跨机推送需配合 Redis Pub/Sub 或 MQ）。

- **动手作业**：本地用 Docker 启动一个 MinIO 容器，写接口完成“生成预签名上传/下载 URL”，并用 Apifox 走通传图 + 查看；再写一个 10 行的 `SseEmitter` 逐秒推送计数。

---

## 第 28 课：自动化测试、设计模式与开发规约

**一句话人话**：不会写测试就只能每次改完代码重启手动点一遍；不懂设计模式就会把 Service 写成 1500 行 `if-else` 噩梦。

### 1. 单元测试（JUnit 5 + AssertJ + Mockito）
- 只测一个 Service 逻辑时**不用启动整个 Spring 和连 MySQL**！用 `@ExtendWith(MockitoExtension.class)` + `@Mock` + `@InjectMocks` 毫秒级跑完。
- 做 Web 层切片测试（`@WebMvcTest`）需要替换 Spring Bean 时：Boot 2/3 用 `@MockBean`，**Boot 4 用 `@MockitoBean`**。
- **测什么最值？** 金额计算、状态机流转、边界值（0/负数/null/超长）、异常处理分支。

```java
@ExtendWith(MockitoExtension.class)
class OrderServiceTest {
    @Mock OrderMapper orderMapper;
    @InjectMocks OrderService orderService;

    @Test
    void shouldRejectCancelWhenAlreadyPaid() {
        when(orderMapper.selectById(1L)).thenReturn(paidOrder());
        assertThatThrownBy(() -> orderService.cancel(1L))
                .isInstanceOf(BizException.class);
    }
}
```

### 2. 最实用的 7 个设计模式（告别满屏 `if-else`）
- **策略模式 + 工厂/Map 注册**：多种支付方式（支付宝/微信/余额）、多种通知渠道（短信/邮件/站内信），配合 Spring 自动注入 `Map<String, PayStrategy>` 一行路由！
- **模板方法模式**：固定骨架流程（校验 → 执行 → 记日志），子类填差异步骤。
- **责任链模式**：审批流、多级风控/参数校验链（Servlet Filter、Spring Security 链就是）。
- **观察者模式**：下单成功后通知积分、发短信、清缓存（Spring `ApplicationEvent`）。
- **代理模式**：Spring AOP / 事务 / 缓存注解。
- **建造者模式**：字段多且可选的对象构建（`@Builder`）。

### 3. 《阿里巴巴 Java 开发手册》核心红线摘录
- 禁止用 `Executors.newFixedThreadPool` / `newCachedThreadPool`（无界队列/线程易 OOM），必须手动 `new ThreadPoolExecutor(...)`。
- 禁止用 `SimpleDateFormat` 作为静态共享变量（线程不安全！用 `DateTimeFormatter`）。
- 浮点数判等不用 `==`，金额用 `BigDecimal` 且构造用 **`new BigDecimal("0.1")`**（绝不用 `double` 构造）和 `compareTo` 比较（`equals` 会连小数位数一起比）。
- `try-catch` 里别做复杂业务，资源必须在 `finally` 或 `try-with-resources` 关闭。

- **动手作业**：把一段“按 `payType` 写 3 个 `if-else` 的支付代码”重构为 **策略模式 + Spring `List/Map` 注入**，并给它写 2 个 Mockito 单元测试跑绿。

---

## 第 29 课：Linux + Nginx + Docker 部署实战

**一句话人话**：只在 `localhost:8080` 跑过的代码叫玩具；**敲几条命令把完整服务装进容器、挂上 Nginx、打开公网域名能访问，才叫上线！**

### 1. 服务器与本机排障必背命令（Linux / macOS / Windows 对照）
线上服务器几乎都是 Linux，本机开发则按你自己的系统查：
```bash
# ===== Linux（线上主流）=====
tail -f app.log                           # 实时滚日志
grep -n -C 10 "ERROR" app.log             # 搜报错并看前后 10 行上下文
ps -ef | grep java                        # 看 Java 进程 PID
ss -tlnp | grep 8080                      # 看哪个进程占了 8080 端口
free -h && df -h && top                   # 看内存、磁盘、CPU

# ===== macOS（本地排查）=====
lsof -nP -iTCP:8080 -sTCP:LISTEN          # 查 8080 端口占用进程 PID
kill -9 <PID>                             # 强杀卡死进程（先尝试 kill <PID> 优雅停）
```
```powershell
# ===== Windows PowerShell（本地排查）=====
Get-Content app.log -Wait -Tail 50        # 等价 tail -f
Select-String -Path app.log -Pattern "ERROR" -Context 3,3
netstat -ano | findstr 8080               # 查端口占用，最后一列是 PID
taskkill /PID <PID> /F                    # 结束占用进程
```

> **macOS Apple Silicon（M1–M4）部署提示**：在 Mac 本机打的 Docker 镜像默认是 `linux/arm64`，传到常见 `x86_64` 云服务器会报 `exec format error`！跨架构打包用：`docker buildx build --platform linux/amd64 -t your-app:1.0 .`

### 2. Dockerfile（多阶段构建 + 非 root 更安全）
```dockerfile
FROM eclipse-temurin:21-jdk AS builder
WORKDIR /app
COPY . .
RUN ./mvnw -q -DskipTests package

FROM eclipse-temurin:21-jre
WORKDIR /app
COPY --from=builder /app/target/*.jar app.jar
EXPOSE 8080
ENTRYPOINT ["java", "-Xms256m", "-Xmx512m", "-jar", "app.jar"]
```

### 3. Docker Compose 一键编排应用 + MySQL + Redis（完整模板）
把下面保存为项目根目录 `docker-compose.yml`（敏感密码放到同目录 `.env` 文件且加入 `.gitignore`，**绝不提交密码到 Git**！），一条 `docker compose up -d --build` 全拉起来：

```yaml
services:
  mysql:
    image: mysql:8.4
    container_name: demo-mysql
    restart: unless-stopped
    environment:
      MYSQL_ROOT_PASSWORD: ${DB_PASSWORD:-ChangeMe_123456}
      MYSQL_DATABASE: sb_study
      TZ: Asia/Shanghai
    ports:
      - "127.0.0.1:3306:3306"   # 生产切勿裸露 3306 到 0.0.0.0 公网！
    volumes:
      - mysql_data:/var/lib/mysql
    healthcheck:
      test: ["CMD-SHELL", "mysqladmin ping -h 127.0.0.1 -u root -p$$MYSQL_ROOT_PASSWORD --silent"]
      interval: 10s
      timeout: 5s
      retries: 6

  redis:
    image: redis:8.2-alpine
    container_name: demo-redis
    restart: unless-stopped
    command: ["redis-server", "--appendonly", "yes", "--requirepass", "${REDIS_PASSWORD:-ChangeRedis_123}"]
    ports:
      - "127.0.0.1:6379:6379"
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD-SHELL", "redis-cli -a $$REDIS_PASSWORD ping | grep PONG"]
      interval: 10s
      timeout: 5s
      retries: 5

  app:
    build: .
    container_name: demo-app
    restart: unless-stopped
    depends_on:
      mysql:
        condition: service_healthy
      redis:
        condition: service_healthy
    environment:
      SPRING_PROFILES_ACTIVE: prod
      DB_URL: jdbc:mysql://mysql:3306/sb_study?useUnicode=true&characterEncoding=utf8&serverTimezone=Asia/Shanghai
      DB_USER: root
      DB_PASSWORD: ${DB_PASSWORD:-ChangeMe_123456}
      REDIS_HOST: redis
      REDIS_PASSWORD: ${REDIS_PASSWORD:-ChangeRedis_123}
    ports:
      - "8080:8080"

volumes:
  mysql_data:
  redis_data:
```

### 4. Nginx 反向代理与负载均衡
```nginx
upstream backend_cluster {
    server 127.0.0.1:8080;
    server 127.0.0.1:8081;
}
server {
    listen 80;
    server_name api.example.com;
    location /api/ {
        proxy_pass http://backend_cluster;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```
生产建议配 HTTPS（如 Let's Encrypt 免费证书 / Caddy 自动签发）。

### 5. 生产发布策略与回滚预案（真实上班必会）
上线绝不是“直接杀旧进程覆盖 JAR 包”——出 Bug 时必须能在 **1 分钟内退回上一版**：
- **停机发布**：半夜停服更新（只适合极小内部工具）。
- **滚动发布（Rolling，最常用）**：逐台/逐 Pod 把旧版换成新版，全程不断服务。
- **蓝绿发布**：同时备一套“蓝（旧）”和“绿（新）”环境，验证绿环境没问题后 Nginx 一键切流量；出事秒切回蓝环境。
- **灰度 / 金丝雀发布**：先切 5% 流量（或内部员工账号）到新版观察报错率与延迟，稳了再放量到 20% → 50% → 100%。
- **数据库兼容铁律（Expand & Contract）**：**代码改了但旧容器还在跑时，绝不能直接删列或改列名！** 必须分两步走：① 先加新列并双写兼容旧版 → ② 等全量切完新版再清理旧列。

### 6. 不用 Docker 直上云服务器必会的 3 件小事（防火墙 / 守护 / HTTPS）
1. **放行端口（两道门都要开！）**：云厂商控制台的 **安全组** 只放行 `22`(SSH)、`80`(HTTP)、`443`(HTTPS)，**绝不对公网开放 `3306`/`6379`！** 服务器系统防火墙命令：
   ```bash
   # Ubuntu / Debian (ufw)
   sudo ufw allow 22,80,443/tcp && sudo ufw enable && sudo ufw status
   # CentOS / Rocky (firewalld)
   sudo firewall-cmd --permanent --add-service={http,https} && sudo firewall-cmd --reload
   ```
2. **后台守护与开机自启（`systemd`）**：别直接 `java -jar app.jar` 跑（关掉 SSH 窗口进程就死了！）。新建 `/etc/systemd/system/demo-app.service`：
   ```ini
   [Unit]
   Description=Spring Boot Demo App
   After=network.target mysql.service

   [Service]
   User=appuser
   WorkingDirectory=/opt/demo-app
   Environment="SPRING_PROFILES_ACTIVE=prod"
   EnvironmentFile=/opt/demo-app/.env
   ExecStart=/usr/bin/java -Xms256m -Xmx512m -jar /opt/demo-app/app.jar
   Restart=always
   RestartSec=5

   [Install]
   WantedBy=multi-user.target
   ```
   启用与看日志：`sudo systemctl daemon-reload && sudo systemctl enable --now demo-app && sudo journalctl -u demo-app -f`
3. **免费 HTTPS 证书（二选一）**：
   - Nginx + **Certbot**：`sudo certbot --nginx -d api.example.com`（自动改 Nginx 并配定时续期）；
   - **Caddy**（更省事）：写两行 `api.example.com { reverse_proxy 127.0.0.1:8080 }` 自动申请续签 HTTPS！

- **常见踩坑**：Docker 容器里用 `localhost` 连 MySQL（连的是容器自己！要写 Compose 里的服务名如 `mysql`）；没挂 `volume` 重启容器后表数据全没了；Spring Boot JAR 启动忘了限制 `-Xmx` 吃光整台小服务器内存被 OOM Killer 杀掉。
- **动手作业**：把你的 Spring Boot + MySQL 写成 `Dockerfile` + `docker-compose.yml`，本地一键跑起来，用 `docker logs -f` 看启动日志并成功访问接口。

---

## 第 30 课：【里程碑项目 1】规范单体业务系统（可投实习节点 A！）

**一句话人话**：现在把第 1～29 课全串起来，亲手做出一个**敢把 GitHub 链接和演示地址直接贴在简历最上面**的完整系统！

### 推荐选题（避开烂大街的“原封不动外卖/点评”）
- 任选一个有**真实状态流转 + 多角色权限 + 文件/导出**的细分业务：
  - **小型场地/自习室/诊所预约系统**（时段防重冲突 + 状态机 + 取消/退款 + 导出流水）
  - **企业工单/报修与审批系统**（RBAC + 状态流转 + 附件 MinIO + 责任链/策略 + SSE 通知）
  - **轻量进销存/课程报名系统**（SKU 库存扣减 + Excel 批量导入导出 + 对账统计）

### 必须达到的 8 项验收标准（做到就能写进简历！）
1. 先写 `docs/design.md`：需求清单、**ER 图**、核心接口时序图。
2. 规范分包分层 + `Entity`/`DTO`/`VO` 严格隔离 + MapStruct 转换。
3. 统一 `Result<T>` + 错误码 + 参数校验 + `@RestControllerAdvice` + `MDC traceId` 日志。
4. RBAC 五表 + 登录认证（BCrypt + Token）+ 防水平/垂直越权。
5. Flyway 管理建表脚本 + 核心业务表合理索引（用 `EXPLAIN` 验证关键查询）。
6. 至少 1 个**业务状态机 + CAS 更新**、1 个**策略模式重构点**、1 个**Apache Fesod / FastExcel（原 EasyExcel）流式导出**。
7. 至少 **10 个 JUnit 5 + Mockito 核心单元测试**全部通过。
8. **Docker Compose 一键部署上线**（哪怕是自己电脑+文档录像或最低配云服务器）+ 写一份带截图和踩坑复盘的 `README.md`！

> **到达节点 A！** 如果你在校找实习或想试水初级岗，做完这一课 + 刷 **60～80 道** LeetCode 高频简单/中等题，**现在就可以开始边投简历边继续学第 31～48 课！**

---

# 阶段六：并发、JVM 与核心中间件（第 31～37 课）

> 目标：拿下 Java 后端中级面试**最值钱、淘汰率最高**的核心硬实力。

## 第 31 课：Java 并发编程进阶 JUC

**一句话人话**：单线程写代码像一个厨师按顺序做菜；多线程高并发像十个厨师共用一口锅、一台收银机——协调不好就炒糊、算错账、死锁。

### 高频核心知识图谱
1. **并发三要素与 JMM（Java 内存模型）**：原子性、可见性、有序性。线程有工作内存，共享变量在主内存。
2. **`volatile`**：保证**可见性**和**禁止指令重排序**（内存屏障），但**不保证原子性**（`count++` 依然会丢更新！原子累加用 `AtomicLong` / `LongAdder`）。
3. **`synchronized` 锁升级（HotSpot）**：无锁 → 偏向锁（JDK 15+ 默认废弃）→ 轻量级锁（CAS 自旋）→ 重量级锁（挂起线程切内核态）。
4. **`ReentrantLock` 与 AQS 思想**：可中断、可超时获取、可公平锁、多条件队列 `Condition`。底层 **AQS（`volatile int state` + CLH 双向等待队列）**。
5. **线程池 `ThreadPoolExecutor` 七大参数（必背！）**：`corePoolSize`、`maximumPoolSize`、`keepAliveTime`、`unit`、`workQueue`（有界队列！）、`threadFactory`（给线程起有意义的名字方便排查！）、`handler`（4 种拒绝策略：`Abort`/`CallerRuns`/`Discard`/`DiscardOldest`）。
   - 执行顺序：**核心线程 → 阻塞队列 → 非核心线程 → 拒绝策略**。
   - **一定要使用有界队列并按 IO 密集/CPU 密集合理估算线程数！**
6. **`ConcurrentHashMap`**：JDK 8 放弃分段锁，改用 **CAS + `synchronized` 锁桶头节点**，并发度高且不支持 `null` 键值。
7. **`ThreadLocal` 内存泄漏坑**：`Entry` 继承 `WeakReference`（Key 是弱引用，Value 是强引用！）。Tomcat 线程池复用线程，用完**不调用 `remove()`** 会导致 **Value 内存泄漏 + 下一个请求串号**！
8. **`CompletableFuture` 与 Java 21 虚拟线程**：用 `CompletableFuture.allOf` 并行编排多个下游查询（一定要传自定义线程池，别用默认 `ForkJoinPool` 堵死公共池！）；IO 密集型在 Spring Boot 3.2+/4 开启 `spring.threads.virtual.enabled=true`（注意避免长时间 `synchronized` 固定载体线程——JDK 24+ 已进一步改善）。

- **动手作业**：写一个并行聚合接口（模拟同时查用户信息 200ms、订单列表 300ms、积分 250ms），用 `CompletableFuture` 把总耗时从 750ms 降到 ~300ms，并用 `finally { threadLocal.remove(); }` 演示线程安全清理。

---

## 第 32 课：JVM 底层与线上故障排查

**一句话人话**：当线上程序突然变慢、卡顿（STW）或者直接报 `OutOfMemoryError` 挂掉时，JVM 就是你手里唯一能破案的 X 光机。

### 1. 内存区域（JDK 8+）
- **线程私有**：程序计数器、虚拟机栈（局部变量/方法栈帧，递归太深报 `StackOverflowError`）、本地方法栈。
- **线程共享**：**堆（Heap，对象实例所在地，GC 主战场）**、**元空间（Metaspace，类元信息，使用本地内存）**。

### 2. 类加载与双亲委派
加载 → 验证 → 准备 → 解析 → 初始化。**双亲委派**：收到类加载请求先向上委派给父加载器（启动 → 平台/扩展 → 应用），防止核心类如 `java.lang.String` 被恶意篡改。（Tomcat 为隔离多 Web 应用会打破双亲委派。）

### 3. 垃圾回收（GC）核心
- **如何判断对象已死？** **可达性分析**（从 GC Roots 出发：栈帧引用、静态变量、常量、活跃线程等）。
- **算法**：标记-清除（碎片）、标记-复制（新生代 Survivor，无碎片）、标记-整理（老年代）。
- **主流收集器**：**G1**（JDK 9+ 默认，分 Region、可预测停顿时间）、**ZGC**（亚毫秒级超低停顿，适合大堆低延迟服务）。

### 4. 线上排障“标准四件套”（面试最爱问实战！）
- **CPU 100% 飙高**：`top` 找 Java PID → `top -Hp <pid>` 找最耗 CPU 线程 tid → `printf "%x\n" <tid>` 转 16 进制 → `jstack <pid> | grep -A 30 <hex>` 直接锁定代码行！（或用 **Arthas** 的 `thread -n 3` 一秒出结果。）
- **OOM 排查**：启动必须加 `-XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=/logs/dump.hprof`，出事后用 MAT / JProfiler 打开快照看谁占了最大内存；平时用 `jstat -gcutil <pid> 1000` 盯 GC 频率。
- **Arthas 神技**：`watch` 线上实时看方法入参返回值、`trace` 定位接口里到底哪一行代码最慢（无需重启加日志！）。

- **动手作业**：写一段小代码限制 `-Xmx64m` 故意触发 `Heap OOM` 生成 `hprof`，再写一个死循环跑起来用 `jstack` 找到那一行代码（模拟真实线上救火！）。

---

## 第 33 课：Redis 缓存核心与常见灾难

**一句话人话**：MySQL 存在磁盘上（稳但相对慢），Redis 存在内存里（快几十上百倍）——它就是**放在仓库门口的常用备菜台**。

### 核心知识点
1. **5 大常用结构 + 业务场景**：
   - `String`（缓存 JSON、计数器 `INCR`、分布式锁）
   - `Hash`（存对象部分字段、购物车）
   - `List`（简单队列、最新消息列表）
   - `Set`（去重、共同好友交集）
   - `ZSet`（**排行榜**、延时任务，底层 **压缩列表/listpack + 跳表 SkipList**）
   - *进阶*：`Bitmap`（签到统计）、`HyperLogLog`（百万 UV 估算）、`Geo`（附近的人）。
2. **序列化坑**：Spring Boot 默认 `RedisTemplate` 用 JDK 序列化，存进去一堆 `\xac\xed` 乱码！**必须配置 `StringRedisSerializer` 管 Key + JSON 序列化管 Value**（或直接用 `StringRedisTemplate` 手动转 JSON，最干净可控）。
3. **Cache-Aside（旁路缓存）标准读写**：
   - 读：先读 Redis → 未命中读 MySQL → 回写 Redis（**一定要设 TTL 过期时间**）。
   - 写：**先更新 MySQL，再删除 Redis**（不要“更新 Redis”，容易因并发乱序写进脏数据！删失败可配合 MQ/重试机制补偿）。
4. **缓存三大灾难与标准解法**：
   - **缓存穿透**（查**根本不存在**的 ID，直接穿透打爆 DB）：① 缓存空值（设短 TTL） ② **布隆过滤器**拦截（如 Redisson `RBloomFilter`） ③ 接口参数合法性校验。
   - **缓存击穿**（**某个热点 Key** 过期瞬间并发狂涌 DB）：① 互斥锁重建（只有一个线程去查库回填） ② 热点永不过期/逻辑过期异步刷新。
   - **缓存雪崩**（**大批 Key 同时过期**或 Redis 宕机）：① 过期时间加随机抖动（`30min + random(0~5min)`） ② Redis 哨兵/集群高可用 ③ 本地缓存（Caffeine）多级兜底 + 限流降级。
5. **大 Key 与热 Key**：大 Key（如 10MB String 或百万元素 Hash）会阻塞 Redis 单线程；热 Key（单个爆款瞬间 10 万 QPS 打在同一分片）用本地 Caffeine 缓存扛住。

- **动手作业**：在 Spring Boot 里配置好 JSON 序列化 `RedisTemplate`，实现“查商品详情走 Cache-Aside + 空值防穿透 + 随机 TTL 防雪崩 + 更新商品时先改库再删缓存”。

---

## 第 34 课：Redis 分布式锁与高级实战

**一句话人话**：单机部署时 `synchronized` 管得住；项目开了 3 台机器（集群），3 台机器各自的 `synchronized` 互不相认——必须找一个大家都能看到的**公用锁（Redis）**！

### 正确手写分布式锁的 4 个要点（缺一个都是线上 Bug！）
1. **加锁原子性**：`SET lock:order:1 <uniqueToken> NX EX 30`（`NX` 不存在才设，`EX` 过期防死锁；**绝不能 `setnx` 和 `expire` 分两条命令写！**）。
2. **解锁原子性（防误删别人的锁！）**：A 业务卡顿超过 30 秒锁自动过期，B 拿到锁后 A 才醒来直接 `DEL` 就会把 B 的锁删掉！**必须用 Lua 脚本**先比对 `uniqueToken` 是不是自己的，再 `DEL`：
   ```lua
   if redis.call('get', KEYS[1]) == ARGV[1] then
       return redis.call('del', KEYS[1])
   else
       return 0
   end
   ```
3. **锁续期（看门狗）**：业务可能跑 40 秒但锁 TTL 是 30 秒。**生产别自己重复造轮子，直接用 `Redisson` 的 `RLock`！** 它自带 Lua 脚本和 WatchDog 自动续期（默认每 10 秒检查续回 30 秒）。
4. **注意**：Redis 主从异步复制存在极小概率丢锁，资金极度敏感核心仍需数据库唯一键 / 乐观锁最终兜底。

### 另两个超实用 Redis 实战
- **Lua 原子扣减防超卖**（秒杀必备）：在 Redis 里用一段 Lua 脚本“查库存 → 判断 ≥ 购买数 → `decrby` 扣减”，单线程原子执行绝不超卖！
- **ZSet 实时排行榜**：`ZINCRBY rank:daily 10 userId` + `ZREVRANGE rank:daily 0 9 WITHSCORES`。
- **防重复提交 / 限流**：用自定义注解 + AOP + Redis `SET NX EX 5` 拦截连点 2 次下单请求。

### Redis 高可用架构：哨兵 vs 集群 & RedLock 争议（面试高频）
- **主从复制**：一主多从读写分离，但主挂了需要人工切换。
- **哨兵模式（Sentinel）**：独立哨兵节点群盯住主从，主节点宕机时自动投票选出新主并通知客户端（**解决高可用 failover，不解决单机内存上限**）。
- **切片集群（Redis Cluster）**：把整个键空间划分为 **16384 个哈希槽（Hash Slot）**，按 `CRC16(key) % 16384` 分散到多个主节点上（每个主配从节点）。既扛大内存又扛高 QPS！*小坑*：多 Key 操作（如 `MGET`/Lua）必须落在同一个槽，否则报错，可用 `{orderId}` Hash Tag 强制落同槽。
- **RedLock（红锁）争议**：为防止“Redis 主从异步复制瞬间主挂了导致锁丢失”，有人提出同时向 5 台独立 Redis 主节点加锁，超过半数（≥3 台）成功才算拿到锁。但分布式专家 Martin Kleppmann 指出在 **GC STW 长时间停顿、时钟跳跃**下它仍不绝对安全，而且部署运维极重。**工程务实结论**：大多数业务直接用**单主 Redis（Redisson）+ 数据库唯一索引/乐观锁兜底**；极严苛协调场景改用 ZooKeeper / etcd（基于强一致 Raft/ZAB 协议）。

- **动手作业**：把第 22 课的 `@NoRepeatSubmit` 切面升级为 Redis 版本；再写一段 `Redisson` `RLock` 示例（切记 **`tryLock` 成功后才在 `finally` 判 `isHeldByCurrentThread()` 后 `unlock()`**！）。

---

## 第 35 课：消息队列 MQ 实战与四大难题

**一句话人话**：如果每个用户下单都同步等“扣库存 + 加积分 + 发短信 + 通知仓库”全做完，接口慢死还容易挂——**MQ（消息队列）**就像餐厅的“出单小票机”，下单只管啪地扔张小票进去就立刻响应用户，后厨慢悠悠按能力消化。

### 选型对比与 3 大核心价值
- **价值**：**异步解耦**、**削峰填谷**（秒杀 1 万/秒先存进队列，数据库按 500/秒稳稳吃）、**广播通知**。
- **对比**：**RabbitMQ**（延迟低、路由灵活、中小业务极其好上手）；**RocketMQ**（阿里系，电商/金融最爱，原生事务消息/延时消息极强）；**Kafka**（吞吐量怪兽，日志采集/大数据流首选）。

### 面试必答：MQ 生产级 4 大难题
1. **消息不丢失**（三段都要防！）：
   - *生产端*：开启 Confirm/事务回调确认 Broker 收到。
   - *Broker*：队列和消息都开启**持久化**（刷盘）+ 多副本。
   - *消费端*：关闭自动 ACK，改为**业务落库成功后手动 ACK**。
2. **消息不重复消费（消费者幂等！）**：网络抖动重试必然会收到重复消息，**核心铁律：所有 MQ 消费者必须天然幂等！**（靠业务唯一键 / Redis 防重 / 状态机 CAS 条件更新。）
3. **顺序消息**：需要严格顺序的消息（如同一订单“创建 → 支付 → 发货”），用 `orderId` 哈希投递到**同一个队列/分区**，且单线程顺序消费。
4. **消息积压与死信队列**：某条“毒消息”一直报错重试会卡死队列 → 重试 N 次后打进**死信队列（DLQ）**报警人工介入；大积压时临时扩容消费者或把消息快速转发到多倍临时队列并行处理。

### Kafka 核心原理与高吞吐秘密（面试超高频！）
1. **核心概念 5 件套**：
   - **Topic（主题）**：逻辑消息分类（如 `order-events`）。
   - **Partition（分区）**：一个 Topic 拆成多个物理有序的 append-only 日志文件，分散在不同 Broker 机器上（**并发和扩容的最小单位**）。
   - **Consumer Group（消费者组）**：组内多个消费者共同瓜分分区，**同一条消息在同一个组内只会被一个消费者消费**；不同组之间互不影响（广播）。*注意*：消费者数量超过分区数时，多余的消费者会闲置！
   - **Offset（偏移量）**：每个消费者记录“我读到这个分区的第几条了”（存在内部 `__consumer_offsets` 主题里）。
   - **Rebalance（重平衡）**：消费者上下线/超时失联时，重新分配分区给组内成员（期间会短暂停止消费，要避免频繁 GC 停顿引发 Rebalance 风暴）。
2. **为什么 Kafka 磁盘读写却快到百万 QPS？**
   - **顺序追加写磁盘**（省掉随机寻道，比内存随机写慢不了多少）；
   - **PageCache（操作系统页缓存）**（直接借用 OS 内存缓存热点数据，规避 JVM 堆内存 GC 停顿）；
   - **零拷贝（`sendfile`）**（直接从页缓存发网卡，省去拷贝进用户态）；
   - **批量发送 + 压缩 + 分区并行**。

- **动手作业**：Docker 启 RabbitMQ（或 RocketMQ），实现“下单后发延时 30 分钟（演示改 10 秒）消息到死信队列，到期检查订单仍为待支付则自动取消”，并故意连发两条同样消息验证消费端幂等！

---

## 第 36 课：异步事件、定时任务与可观测性

**一句话人话**：把系统做“解耦、准时、透明”——出问题之前报警先叫，别等用户骂上热搜才发现服务挂了。

### 核心知识点
1. **Spring Event 进程内解耦**：`ApplicationEventPublisher.publishEvent(...)`；**致命坑**：订单事务还没提交，监听器就收到事件发邮件了（后来事务回滚了怎么办？）→ 用 **`@TransactionalEventListener(phase = TransactionPhase.AFTER_COMMIT)`**！
2. **`@Async` 异步注意点**：必须搭配 `@EnableAsync` + **自定义 `ThreadPoolTaskExecutor`**（拒绝默认 `SimpleAsyncTaskExecutor` 无限建线程）；同样有**同类自调用失效坑**，且异步异常要配 `AsyncUncaughtExceptionHandler`。
3. **定时任务**：
   - 单机简单任务：`@Scheduled(cron = "...")`。**集群坑**：开 3 台机器，每天凌晨 3 点同样的对账任务会跑 3 遍！
   - 分布式调度：**XXL-Job**（调度中心统一派发、支持失败重试、日志、分片广播跑大数据任务）。
4. **可观测性三件套（Metrics / Logs / Traces）**：
   - **Spring Boot Actuator**：暴露 `/actuator/health`（配合 K8s/Docker 的 Liveness/Readiness 探针）、`/actuator/prometheus`。**安全红线**：生产环境绝不能把 `/actuator/env`、`/actuator/heapdump` 暴露在公网！
   - **Prometheus + Grafana**（指标监控看板：QPS、P99 延迟、JVM GC、线程池活跃度、数据库连接池）。
   - **优雅停机（Graceful Shutdown）**：`server.shutdown: graceful`，发版重启时先拒收新请求，等正在处理的请求在 30 秒内做完再退出，避免请求被拦腰斩断！

- **动手作业**：配置 `server.shutdown: graceful` 和 Actuator 的 `health` + `prometheus` 端点，验证用 `SIGTERM` 停止服务时正在睡 3 秒的请求依然能完整返回 `200`！

---

## 第 37 课：Elasticsearch 搜索与基础前端联调

**一句话人话**：用户搜“蓝牙降噪耳机”，MySQL `LIKE '%蓝牙%耳机%'` 既慢又搜不准——**Elasticsearch（ES）** 就是专门给海量数据做全文搜索和多条件组合过滤的引擎。

### 1. Elasticsearch 核心入门
- **为什么快？** MySQL 索引靠 B+ 树，ES 靠 **倒排索引**（像书末尾的关键词索引：“蓝牙 → 出现在文档 1, 5, 9”）。
- **核心概念对照 MySQL**：`Index` ≈ 表、`Document` ≈ 行（JSON）、`Mapping` ≈ 表结构。
- **分词**：中文需要装 **IK 分词器**（`ik_max_word` 建索引细拆分，`ik_smart` 搜索粗拆分）。
- **与 MySQL 数据同步 3 套常见方案**：
  1. 业务写 MySQL 后发 MQ 异步更新 ES（推荐解耦、常用）。
  2. **Canal** 伪装成 MySQL 从库监听 Binlog 同步（零入侵代码）。
  3. 定时全量/增量扫表（适合不要求实时的报表）。
- *原则*：**MySQL 永远是主真相来源（存核心事务数据），ES 只是可重建的搜索加速副库。**

### 2. 够用的前端联调认知（不当全栈，但不扯皮）
- 会用浏览器开发者工具（Win/Linux `F12`、macOS `Cmd + Option + I`）的 **Network**（看真实发出的 URL、Payload、Headers、状态码、跨域报错）和 **Console**。
- 分清前端常见问题：`404` 路径拼错、`CORS` 后端没放行、JSON 字段驼峰/下划线对不上、`OPTIONS` 预检请求被你的鉴权拦截器拦掉了（**拦截器必须放行 `OPTIONS`！**）。

- **动手作业**：Docker 启一个单机 ES（可选装 IK），创建一个商品索引写入 20 条中文数据，用 Spring Data / REST Client 完成关键词高亮搜索与价格区间过滤。

---

# 阶段七：分布式微服务、云原生与项目 2（第 38～43 课）

> 目标：理解**什么时候该拆、怎么拆、拆了怎么稳**，了解云原生和 AI 集成，做出 **【里程碑项目 2】**（冲刺中厂与强 Offer 的王牌）。

## 第 38 课：微服务边界与核心组件

**一句话人话**：微服务就是把一家巨型综合酒店拆成独立的“前台、餐厅、保洁、账房”四家子公司——互不连累、各自扩容，但代价是沟通全靠打电话（网络不可靠）。

> **重要面试认知**：**不是所有项目都要上微服务！** 团队不到 10 人、QPS 几百、业务还在摸索期，**模块化单体**开发和排障效率远高于微服务，瞎拆只会造出“分布式单体”。

### 微服务 4 大核心组件（Spring Cloud Alibaba 体系）
1. **Nacos（注册中心 + 配置中心）**：每个服务启动时报个到（服务名 → IP:Port），定期心跳保活；同时集中管理多服务配置，支持热刷新不用重启。
2. **Spring Cloud Gateway（API 网关）**：所有外部流量的统一大门——统一路由转发、统一鉴权、统一 CORS、统一限流、统一日志。底层基于 WebFlux/Netty 异步非阻塞，别在网关写阻塞查数据库逻辑！
3. **OpenFeign / 声明式 HTTP 接口（远程调用）**：让你像调本地接口一样调别的服务，背后发 HTTP 请求 + 负载均衡（Spring Cloud LoadBalancer）。*在 Spring Boot 3/4 里，原生 `@HttpExchange` 声明式接口也可替代部分轻量场景。*
4. **链路追踪**：跨 4 个服务后光看单个 `traceId` 不够，需传递请求头（Micrometer Tracing + Zipkin/SkyWalking），画出一张完整调用耗时瀑布图。

- **动手作业**：建一个极简多模块工程：`gateway`、`user-service`、`order-service`，接入 Nacos，做到“客户端只请求网关，网关鉴权后转发订单服务，订单服务远程调用用户服务拿昵称”。

---

## 第 39 课：RPC 框架认知：Dubbo / gRPC 与 HTTP 差异

**一句话人话**：微服务内部“自己人之间对话”，除了用 HTTP + JSON（好懂但有点啰嗦），还可以用 **RPC**（二进制更紧凑、长连接更快、像调用本地方法）。

### HTTP vs RPC 对比（面试常问）

| 维度 | HTTP / REST（如 OpenFeign） | RPC（如 Dubbo / gRPC） |
| --- | --- | --- |
| 适用场景 | **对外开放接口**、跨语言、简单微服务 | **内部高并发高频调用**、低延迟 |
| 协议与传输 | HTTP/1.1 或 HTTP/2，短/长连接 | 自定义二进制协议（Dubbo）或 HTTP/2（gRPC） |
| 序列化 | JSON（文本，可读但体积大） | Hessian2 / Protobuf / Kryo（二进制，极小极快） |
| 生态代表 | OpenFeign / `RestClient` | **Apache Dubbo**（国内阿里/老牌大厂极多）、**gRPC**（跨语言/云原生） |

- **Dubbo 核心架构**：Provider（暴露服务）→ 注册到 Nacos/ZooKeeper → Consumer 订阅地址列表并本地缓存 → 直连 Provider 发起 RPC 调用（支持集群容错、多种负载均衡策略）。
- **动手作业**：整理一页对照笔记——画出你未来项目里“对外走 Gateway + HTTP/JSON，对内高并发核心链路可选 RPC”的边界图。

---

## 第 40 课：微服务稳定性与容错（限流、熔断、降级）

**一句话人话**：下游“积分服务”卡死 5 秒，如果不隔离保护，上游“订单服务”所有线程很快都会等死，**整站连带崩盘（级联雪崩）！**

### 4 种保命手段
1. **超时与重试（慎用重试！）**：必须设合理超时；**只有幂等读操作才允许自动重试**，非幂等的下单/扣款绝不能瞎重试（会引发重试风暴把快挂的下游彻底踩死）。
2. **限流算法（面试高频）**：
   - 固定窗口（临界突刺问题）
   - 滑动窗口（更平滑）
   - 漏桶（恒定速率出水，强平滑）
   - **令牌桶（最常用，Guava/Sentinel）**：平时匀速往桶放令牌，允许一定程度的**突发流量**。
   - 单机限流 vs 分布式集群限流（Redis/Gateway）。
3. **熔断（Circuit Breaker，Sentinel / Resilience4j）**：就像家里的空气开关——下游 10 秒内错误率超过 50%，直接**跳闸打开熔断器**，后续请求不再发给下游而是直接走降级；过一段冷却时间放少量探测请求试探（半开状态），恢复正常再合闸！
4. **降级（Fallback）**：保核心、舍边缘。双十一期间推荐列表挂了就返回默认热门兜底、积分暂时不实时算，**确保“下单付款”核心主链路活着！**

- **动手作业**：在你的 `order-service` 给调 `user-service` 配上 Sentinel/Resilience4j 熔断降级规则，把 `user-service` 故意停掉，验证订单服务不会报 500 超时拖死，而是毫秒级返回兜底值。

---

## 第 41 课：分布式一致性难题（ID、幂等、分布式事务）

**一句话人话**：以前所有数据在一张数据库表里，一个 `@Transactional` 搞定；现在订单库、库存库、积分库各管各的，**怎么保证“扣完库存一定生出订单、钱不白扣”？**

### 1. 分布式 ID
- 数据库自增（分表撞车）、UUID（太长无序伤 InnoDB 索引）。
- **雪花算法（Snowflake，64 bit）**：1 位符号 + **41 位时间戳** + **10 位机器 ID** + **12 位序列号**（每毫秒每机可产 4096 个有序 ID！）。*坑点*：① **时钟回拨**导致 ID 重复（报错等待/备用 workerId） ② 返回前端 JS 转 **String** 防精度丢失。
- **号段模式**（如美团 Leaf）：一次从 DB 领 1000 个 ID 放内存慢慢发，稳且无时钟问题。

### 2. 全链路幂等性 4 大打法
- **唯一索引**：`UNIQUE KEY(request_no)` 或业务键（终极兜底）。
- **Token 令牌机制**：进下单页先领一个一次性 Token 放 Redis，提交时 Lua 原子验证并删除。
- **状态机 CAS**：`WHERE id = ? AND status = 0`。
- **分布式锁 / 防重表**。

### 3. 分布式事务（现实工程首选“最终一致性”！）
- **2PC / 3PC & Seata AT**：强一致性开销大、锁资源时间长，只适合并发不高、内部可控的强一致场景。
- **TCC（Try-Confirm-Cancel）**：把业务拆成“预留冻结 → 确认 → 回滚释放”，性能好但代码侵入极大（多见资金核心）。
- **生产最推荐：本地消息表 / RocketMQ 事务消息 → 最终一致性！**
  - 订单库本地事务里同时写 **`t_order` + `t_outbox_event`（状态待发送）** → 后台/MQ 可靠投递给下游 → 下游**幂等消费**（失败重试 + 告警兜底）。

- **动手作业**：设计并画出一张“下单扣库存 + 发券”的 **本地消息表最终一致性时序图**，标清每一步如果宕机重启系统会如何自愈。

---

## 第 42 课：CI/CD、K8s 基础与 Spring AI 加分项

**一句话人话**：把“手动打包上传”升级成“推代码自动测试部署”；顺带花两天给简历插上 **2026 年最吃香的 Spring AI 技能翼**！

### 1. CI/CD 流水线（GitHub Actions 思路）
每次 `git push` 或提 PR → 自动拉代码 → `mvn test` 跑单测 → 构建 Docker 镜像 → 推镜像仓库 → 自动部署测试环境。写一个 `.github/workflows/ci.yml` 就能零成本给你的 GitHub 项目挂上绿色的测试通过徽章！

### 2. Kubernetes（K8s）最低必知 5 个词
- **Pod**：K8s 调度最小单元（通常包着 1 个业务容器）。
- **Deployment**：管 Pod 副本数量、滚动无损更新、挂了自动重启。
- **Service**：给一组动态变 IP 的 Pod 提供固定访问入口和内部负载均衡。
- **ConfigMap / Secret**：配置与敏感密钥解耦注入。
- **Probe（探针）**：`livenessProbe`（卡死就重启）、`readinessProbe`（连通 DB/Redis 才接流量）——直接对接 Spring Boot Actuator！

### 3. Spring AI 2.1.x 大模型应用集成（高性价比加分项！）
用 Spring Boot 4 + **Spring AI 2.1.x**（已对齐 Spring Framework 7 与 Jackson 3）接入大模型 API 只需几天，却能立刻让简历脱颖而出：
- **基础对话 & 流式输出（SSE）**：把 LLM 输出逐字推给前端。
- **Prompt 模板与结构化输出**：让模型严格按你的 Java `record` JSON 返回数据。
- **Tool Calling（函数调用）**：告诉模型“你可以调我的 `queryOrderStatus(orderId)` Java 方法查真实订单库”。
- **MCP（Model Context Protocol）**：AI 工具接入的统一标准协议，Spring AI 已支持构建 MCP Server / Client，让不同 Agent 无缝调用你的后端能力。
- **RAG（检索增强生成）**：把公司 PDF/帮助文档切片 → 向量化（Embedding）存入向量库（如 PGVector/Milvus）→ 用户提问时先检索最相关片段拼进 Prompt，**大幅减少模型胡说八道（幻觉）**。

- **动手作业**：给你的项目 1 加上 `.github/workflows/ci.yml`（push 时自动执行 `mvn test`）；再做个小 Demo：用 Spring Boot 写一个接口对接兼容 OpenAI 格式的大模型 API，支持 SSE 流式输出和 1 个 Tool Calling 查库函数。

---

## 第 43 课：【里程碑项目 2】高并发 / 分布式核心系统（冲刺节点 B 王牌！）

**一句话人话**：项目 1 证明你能“把业务做规范”；**项目 2 证明你能“扛住流量、定位瓶颈、写出量化优化指标”！**

### 推荐选题（挑一个做出深度，远胜抄 3 个烂大街项目！）
- **高并发优惠券秒杀 / 抢票系统**：Redis Lua 预扣防超卖 + MQ 异步落库 + 令牌桶限流 + 熔断降级 + 幂等防刷 + 定时对账。
- **企业级短链服务（Short URL）**：布隆过滤器防穿透 + 发号器/Base62 编码 + 多级缓存（Caffeine + Redis）+ 跳转 302 异步统计 UV/PV（MQ + HyperLogLog）。

### 简历最值钱的“压测与优化证据链”
用 **JMeter / k6 / wrk** 本地或测试机做对比压测，真实记录下这份表格：

| 优化阶段 | 做了什么 | QPS | P99 延迟 | 错误率 / 超卖 |
| --- | --- | --- | --- | --- |
| 基线版 | 纯 MySQL 悲观锁扣库存 | *填你实测值* | *实测值* | 0 超卖，瓶颈在 DB 行锁 |
| 优化 1 | 乐观锁 + 索引优化 + 移出非核心日志 | *实测值* | *实测值* | ... |
| 优化 2 | Redis Lua 预扣 + MQ 异步下单 + 本地缓存 | *实测值* | *实测值* | 0 超卖、0 丢单 |

### JMeter 压测手把手 6 步实操（新手零门槛）
1. **安装启动**：确保已装 JDK，解压 Apache JMeter → **Windows** 运行 `bin\jmeter.bat`；**macOS / Linux** 运行 `sh bin/jmeter.sh`（macOS 也可直接 `brew install jmeter` 后执行 `jmeter`）先用 GUI 编排脚本。
2. **新建线程组**：右键 `Test Plan → Add → Threads → Thread Group`，配置：
   - `Number of Threads`（并发用户数，先从 `50 → 200 → 500` 梯度加压）；
   - `Ramp-up period`（多少秒内逐步拉起全部线程，如 `10` 秒）；
   - `Loop Count`（循环次数，或勾选 Forever + `Duration` 压满 `60` 秒）。
3. **配请求头 + 多账号参数化**：
   - 加 `HTTP Header Manager`：`Content-Type: application/json`、`Authorization: Bearer ${token}`；
   - 若测“每人限抢一单”，加 `CSV Data Set Config` 提前生成 1000 个测试用户 Token 轮换发请求！
4. **加 HTTP 请求 + 业务断言（极其重要！）**：
   - 填入协议/IP/端口/路径/JSON Body；
   - 加 **`JSON Assertion`** 判断 `$.code == 0`（**别只看 HTTP 200！** 很多接口报错也返回 HTTP 200 + `{"code":500}`，不加断言你测出假的高吞吐！）。
5. **先小流量跑通，再用无界面 CLI 正式压测！**
   - GUI 图形界面自己非常吃 CPU/内存，会严重拖低实测 QPS！正式压测关掉 GUI，执行：
     ```bash
     jmeter -n -t seckill.jmx -l result.jtl -e -o ./report_html
     ```
   - 打开 `./report_html/index.html` 直接截图看精美图表报告（**Throughput = QPS**、**99th pct = P99 延迟**、**Error % = 错误率**）。
6. **3 个压测防踩坑**：① 先**预热** 10～20 秒（让 JVM JIT 编译和数据库连接池建好）；② 压测完**核对数据库真实数据**（卖出数 + 剩余库存必须严格等于初始库存！）；③ 标注压测硬件环境（如“本地 4C8G Docker”），诚实专业不吹牛。

### 每个项目必须备好“3 个真实难点与踩坑复盘”
示例（一定要是你自己真遇到并亲手解决的！）：
- “压测时发现 Redis 并发高后 `HikariPool` 报错超时，排查出是因为……”
- “模拟杀掉 MQ 消费者后重启发现重复扣款，通过唯一索引 + 状态机修复……”
- “用 Arthas `trace` 发现某接口 80% 耗时卡在 JSON 序列化/N+1 SQL，优化后从 480ms 降到 42ms。”

---

# 阶段八：计算机基础、算法、系统设计与求职闭环（第 44～48 课）

> 目标：打通入职第一周能力 + 笔试算法 + 开放系统设计 + 面试表达，真正把学习变现成 Offer！

## 第 44 课：团队协作、读老代码与 AI 提效规范

**一句话人话**：学校/网课都是“从零建空项目”，**真实入职 80% 时间是在读懂、维护、安全修改别人写的祖传代码！**

### 1. 标准研发协作 6 步
`需求评审（挑模糊点和异常分支！）` → `写简版技术方案/ER图/接口契约` → `前后端联调约定` → `分支开发 + 单元测试` → `提交 PR + Code Review` → `测试验收 + 灰度发布 + 监控观察`

### 2. 安全读懂祖传代码 4 步法
1. **先抓入口**：从 URL 或定时任务名字全局搜进 `Controller`，别从工具类乱看。
2. **跑起来打断点**：跟完一次完整请求，顺手画出简易调用链和涉及的表。
3. **只改最小范围**：先写测试固定原有行为，**不要第一天上班就手痒顺手“重构”别人没出 Bug 的旧模块！**
4. **查 Git Blame**：看不懂某行怪异 `if` 判断时，看提交记录和注释，十有八九那是当年防某个奇葩线上 Bug 的补丁！

### 3. 2026 程序员用 AI 的正确姿势（与底线）
- **狠狠提效**：让 AI 生成 DTO/Converter/单元测试草稿、翻译报错堆栈、解释陌生代码、做初轮 Code Review。
- **守住底线**：**每一行 AI 生成的代码都必须亲眼审查逻辑、并发安全、SQL 索引、权限校验与密钥安全！** 绝不直接复制粘贴看不懂的代码提交（面试手撕和线上面试追问时，它救不了你）。

- **动手作业**：去 GitHub 找一个陌生的中小型开源 Spring Boot 项目，不看文档讲解，20 分钟内定位并画出一个核心接口从 Controller 到 SQL 的完整调用链。

---

## 第 45 课：计算机网络与操作系统高频考点

**一句话人话**：大中厂一面必问的“内功”，决定面试官认为你是“API 搬砖工”还是“有底层潜力的工程师”。

### 计算机网络核心
1. **在浏览器输入 URL 按回车发生了什么？** DNS 解析 → TCP 三次握手 →（若 HTTPS 则 TLS 握手）→ 发 HTTP 请求 → Nginx 转发 → 后端处理 → 响应返回 → 浏览器解析渲染 →（连接复用或四次挥手）。
2. **TCP 三次握手 vs 四次挥手**：
   - *为何三次*：确认双方收发能力都正常 + 防止已失效的旧连接请求突然到达浪费资源。
   - *为何四次*：TCP 全双工，服务端收到 FIN 后可能还有数据没发完，所以 ACK 和 FIN 得分开发。
   - **`TIME_WAIT` 等待 2MSL**：保证最后的 ACK 能被对方收到 + 让本次连接的残留报文在网络里彻底消失。
3. **TCP vs UDP**：可靠有序面向连接 vs 无连接低延迟（视频通话/DNS/HTTP3 QUIC）。
4. **HTTPS/TLS 握手**：**非对称加密**（RSA/ECDHE + CA 证书防中间人）用来安全协商出“对称密钥”，**后续真正传数据用高速对称加密**。
5. **HTTP/1.1 vs HTTP/2 vs HTTP/3**：HTTP/2 多路复用+头部压缩（仍有 TCP 队头阻塞）→ HTTP/3 基于 UDP 的 QUIC。

### 操作系统核心
1. **进程 vs 线程 vs 协程（虚拟线程）**：进程是资源分配最小单位（独立地址空间）；线程是 CPU 调度最小单位（共享进程内存，切换有内核态开销）；虚拟线程是用户态轻量调度（极廉价）。
2. **死锁 4 个必要条件**：互斥、占有且等待、不可剥夺、循环等待（**破坏任意一个**，如统一加锁顺序破坏循环等待，即可防死锁）。
3. **用户态 vs 内核态 / 阻塞 IO vs `epoll`**：`epoll` 用事件驱动红黑树+就绪链表替代 `select/poll` 的每次 O(n) 全量拷贝轮询，连接数上万依然飞快。

- **动手作业**：不看笔记，对着镜子或录音在 3 分钟内口头讲完“输入 URL 发生了什么”和“HTTPS 为什么既用非对称加密又用对称加密”。

---

## 第 46 课：数据结构底层与面试高频算法

**一句话人话**：笔试手撕代码不是为了让你工作中手写红黑树，而是筛选你的**逻辑严密性、边界意识和基本功**。

### 1. 必知 5 大高级数据结构“原理概念”（不用背代码）
- **跳表（SkipList）**：多层链表实现近似二分查找，增删改查 O(log n)，实现简单，**Redis `ZSet` 底层核心**。
- **布隆过滤器（Bloom Filter）**：一个位数组 + k 个哈希函数。特点：**说“不存在”100% 确定不存在；说“存在”有极小误判率；原生不支持删除**。
- **红黑树**：自平衡二叉搜索树（非严格平衡，旋转次数比 AVL 少），`HashMap`、`TreeMap` 底层。
- **B 树 vs B+ 树**：见第 17 课（MySQL InnoDB 索引）。
- **一致性哈希**：把节点和数据映射到 `0 ~ 2^32 - 1` 的哈希环上，加减缓存/分片节点时只迁移相邻小部分数据，可用**虚拟节点**解决数据倾斜。

### 2. LeetCode 高频模板清单（刷 Hot 100 的核心子集）
1. **数组 & 哈希**：两数之和、字母异位词分组、最长连续序列、和为 K 的子数组（前缀和 + Hash）
2. **双指针 & 滑动窗口**：移动零、盛最多水的容器、三数之和、无重复字符的最长子串
3. **链表**：反转链表、环形链表（快慢指针）、合并两个有序链表、相交链表、**LRU 缓存（HashMap + 双向链表，超高频！）**
4. **栈 & 二叉树**：有效括号、二叉树前中后序与层序遍历、最大深度、翻转、最近公共祖先、验证二叉搜索树
5. **二分 & 回溯 & 贪心**：搜索旋转排序数组、全排列、子集、跳跃游戏
6. **基础 DP**：爬楼梯、打家劫舍、零钱兑换、最长递增子序列、编辑距离
7. **排序**：手写**快排**（随机基准防退化）、**归并排序**、堆（Top K 问题）

### 面试手撕满分 5 步习惯
`确认输入范围和空值边界` → **`先口头讲思路和复杂度`** → `边写边说结构` → `自己找个样例（含空/单元素）人肉跑一遍` → `分析时间/空间复杂度并主动问有没有更优解`。

---

## 第 47 课：高频开放场景与系统设计题

**一句话人话**：当面试官说“来设计一个短链系统”时，他不想要标准答案，他想看**你像不像一个能独立扛系统的工程师！**

### 通用 5 步答题框架
1. **问清需求与量级**：多少用户？读多写少还是写多读少？预估 QPS / 存储容量？强一致还是最终一致？
2. **画高层架构图**：客户端 → Nginx/Gateway → 业务服务 → 缓存/MQ/DB/ES。
3. **设计核心数据模型**：关键表字段 + 索引 + 唯一约束。
4. **攻克核心瓶颈**：并发热点、防超卖、幂等、缓存击穿、数据增长。
5. **兜底与高可用**：限流降级、异常补偿、监控告警、故障恢复。

### 5 道超高频真题速查答案骨架
| 题目 | 核心痛点与王牌解法 |
| --- | --- |
| **短链系统** | 发号器/雪花 ID → Base62 转短码（6～7 位）→ 布隆过滤器防恶意穿透 → Caffeine+Redis 缓存 → `302` 跳转（方便统计点击，301 会被浏览器强缓存）→ MQ 异步落库统计 PV/UV |
| **优惠券/库存秒杀** | 静态页 CDN + 按钮防抖 + 网关/接口限流 → Redis Lua 原子预扣+防一人多单 → MQ 异步落 MySQL 订单 → 唯一索引兜底 → 延时消息未支付回补库存 |
| **抢红包** | 预拆 vs 实时拆（**二倍均值法**：保证均值公平且至少 0.01 元）→ 金额用“分”整数 → Redis List 弹出或 Lua 扣减防超发 → MQ 异步入账 + 对账 |
| **接口防刷限流** | Nginx IP 限流 + Gateway 令牌桶 + 用户维度 Redis 滑动窗口（Lua） + 异常高频封禁/风控 |
| **百万游戏排行榜** | Redis `ZSet`（同分按时间排序技巧：`score = 积分 + (最大时间戳 - 当前时间戳) / 10^N`）+ 定时快照落 MySQL |

- **动手作业**：挑 2 道真题，在白纸上按“5 步框架”限 15 分钟画出架构图和核心表，录音复述一遍听哪里卡壳。

---

## 第 48 课：求职冲刺闭环：简历、投递策略与模拟面试

**一句话人话**：技术占 70%，**“让面试官在 30 秒内觉得你靠谱、值得给机会”**占另外 30%。

### 1. 简历写法（STAR 法则 + 量化数字）
- **千万别写**：“负责用户模块和订单模块的增删改查。”（毫无信息量，人人都会。）
- **改成这样**：“针对高并发下单超卖与 DB 行锁瓶颈，设计 **Redis Lua 预扣 + MQ 异步落库 + 唯一索引幂等**链路；经 JMeter 压测（本地 4C8G Docker 环境），接口 QPS 从 `XXX` 提升至 `XXX`，P99 延迟由 `XXXms` 降至 `XXXms`，压测 1 万并发 0 超卖。”
- 控制在 **1～2 页**，技术栈诚实写（**“精通”慎用！** 写上简历的每一个词都会被追问到底，不会的果断删掉！），**附上 GitHub 仓库 + 演示地址/录屏**。

#### 可直接填空修改的一页简历模板（Markdown）
```markdown
# 张三 | Java 后端开发工程师（实习 / 校招 / 初级）
手机：138-XXXX-XXXX | 邮箱：xxx@example.com | 城市：XXX
GitHub：https://github.com/yourname | 个人技术文档/演示：https://your-demo.example.com

## 教育背景
**XX 大学** · 计算机科学与技术（本科） | 2023.09 – 2027.06

## 核心技能（按熟练度排列，慎写“精通”）
- **Java 基础**：熟悉集合底层（HashMap/ArrayList）、反射/注解/动态代理、JUC 线程池与常用并发工具、JVM 内存结构与基础排障（jstack/Arthas）。
- **后端框架**：熟练使用 Spring Boot（3.x/4.x）、Spring MVC、Spring Security、MyBatis-Plus，理解 IoC/Bean 生命周期、AOP、事务失效场景与自动配置原理。
- **数据库与中间件**：熟悉 MySQL 索引/MVCC/锁与 EXPLAIN 调优、Redis 缓存/Lua 分布式锁、RabbitMQ/RocketMQ 削峰与幂等消费。
- **工程与部署**：熟练 Git/Maven/JUnit 5+Mockito，能独立编写 Dockerfile / docker-compose.yml 并使用 Nginx 部署及 JMeter 压测。

## 项目经历（挑 2 个最深的项目，务必有真实量化数据！）
### 1. XX 预约 / 工单审批系统（独立开发 · 已 Docker 部署） | 2026.XX – 2026.XX
- **技术栈**：Spring Boot + MyBatis-Plus + MySQL 8.4 + Redis + MinIO + Docker Compose
- **核心贡献**：
  - 独立完成 ER 建模、RBAC 五表鉴权与防水平/垂直越权校验，Flyway 管理表结构变更；
  - 基于 **CAS 条件更新状态机** 解决取消/回调并发状态冲突，结合策略模式重构多通道通知，消除冗余 `if-else`；
  - 接入 Apache Fesod / FastExcel（原 EasyExcel）流式导出万级流水防止内存溢出，编写 XX 个核心 Mockito 单测保障主链路。
- **成果与复盘**：GitHub 附完整设计文档、演示地址与 3 条踩坑复盘（如 XXX 慢 SQL 经联合索引优化从 XXXms 降至 XXXms）。

### 2. 高并发优惠券秒杀 / 短链核心模块 | 2026.XX – 2026.XX
- **技术栈**：Spring Boot + Redis（Lua/Redisson）+ RocketMQ + Sentinel + JMeter
- **核心贡献**：
  - 设计 **Redis Lua 预扣库存 + 一人一单防重 + MQ 异步落库 + 数据库唯一索引兜底** 链路，解决 DB 行锁瓶颈；
  - 针对消息重试与死信积压，实现基于唯一键+状态机的消费者幂等与超时未支付回补库存。
- **压测结果**（环境：本地 4C8G Docker，JMeter CLI）：QPS 由 `XXX` 提升至 `XXX`，P99 延迟从 `XXXms` 降至 `XXXms`，1 万并发压测 **0 超卖、0 丢单**。

## 其他 / 个人优势
- 累计刷题 LeetCode XXX 道（覆盖 Hot 100 高频题型），保持输出技术排查笔记（附链接）。
```

### 2. 务实投递策略（区分两类人群）
- **在校生 / 应届生**：**一段对口实习的含金量 ＞ 多学 5 个框架！** 提前盯死春招/秋招/暑期实习批次，节点 A 一完成立刻投。
- **已毕业 / 社招零经验转行**：保持清醒务实——纯零经验直投中大厂社招核心开发难度极高。第一份工作可同步关注：**中小型业务团队、初级 Java/全栈、测试开发/实施/数据开发（后续内部转开发）、或口碑尚可的过渡岗**，同时用真实上线、有清晰架构和踩坑复盘的独立作品拉开差距。

### 3. 面试高频追问应对 & 反问清单
- 遇不会的问题：**千万别瞎编！** 坦诚说“这块源码我还没深入看过，但按我理解原理大概是……，面试后我立刻查证”，展现排查思路和诚实态度。
- **值得反问面试官的问题**：
  1. “这个岗位入职前 3 个月主要负责哪类业务，技术栈版本大概是什么？”
  2. “团队目前在研发规范、测试部署、Code Review 上大概是什么流程？”
  3. “如果我有幸加入，您最希望新人在哪些方面快速补齐？”

### 4. 求职前 10 项硬核自检（勾满 8/10 果断海投！）
- [ ] 不看教程，20 分钟从零搭起带校验、统一响应、异常、日志、MySQL、文档的规范 Spring Boot 项目。
- [ ] 独立设计合理表结构并用 `EXPLAIN` 判断索引是否生效、解释回表与覆盖索引。
- [ ] 能用代码复现并解释 `@Transactional` 至少 3 种失效场景。
- [ ] 清晰讲出 Spring MVC 请求流转、Bean 生命周期、自动配置原理与自己封装 Starter 的经历。
- [ ] 讲清并写出 Redis 防穿透/击穿/雪崩、Lua 原子解锁、Cache-Aside 一致性。
- [ ] 用 MQ 做过异步解耦与延时关单，并实现了消费者幂等。
- [ ] 能解释 JUC 线程池参数、`ThreadLocal` 泄漏、JVM 排障四件套（`jstat`/`jstack`/HeapDump/Arthas）。
- [ ] 会用 Git 分支解冲突，用 Docker Compose 在 Linux 上一键启动并查日志排错。
- [ ] 对简历上的 2 个项目，每个都能流畅讲出 **3 个真实遇到的难点、排查过程与量化结果**。
- [ ] 刷完并能讲清 LeetCode 高频基础题 + 2 道以上开放系统设计题。

---

## 附录 A：学习避坑 6 条铁律
1. **看会了 ≠ 会写**：每课必须亲手敲一遍、故意写错看一次报错、再改对。
2. **别把“单体”没打牢就堆微服务全家桶**：面试官问穿索引/事务/线程安全一样挂。
3. **八股一定要挂靠到你的项目里**：背出来的概念没人信，你讲“我项目里踩过这个坑所以……”面试官立刻信你。
4. **不要被老版本教程误导**：分清 `javax` vs `jakarta`、`com.fasterxml.jackson` vs `tools.jackson`、`@MockBean` vs `@MockitoBean`。
5. **千万别等“全部学完”才去投简历**：先到节点 A 边投边学，面试是最快的老师。
6. **每学完一课，回到本页勾选进度**，把你的错题、报错截图和踩坑记录攒成个人技术博客/仓库，那就是你最强 Offer 加速器。

---

## 附录 B：新手 25 个高频红字报错急救表

> 卡住时先按 **`Ctrl + F`（Win/Linux）/ `Cmd + F`（macOS）** 或顶部搜索框粘贴报错里的英文关键词，10 秒定位原因！

| # | 报错原文 / 现象 | 常见原因 | 10 秒修法 |
| --- | --- | --- | --- |
| 1 | `Port 8080 was already in use` | 上一次启动的服务没关，或别的程序占用了端口 | 停掉旧进程或改 `server.port: 8081`；查占用：Linux `ss -tlnp \| grep 8080`、macOS `lsof -iTCP:8080 -sTCP:LISTEN`、Win `netstat -ano \| findstr 8080` |
| 2 | `NoSuchBeanDefinitionException` | 类忘了加 `@Service`/`@Component`/`@Repository`，或包放在了启动类所在包之外 | 补注解，确认启动类位于最外层父包下；第三方类用 `@Configuration` + `@Bean` 注册 |
| 3 | `NoUniqueBeanDefinitionException` | 同一个接口有 2 个及以上实现类，Spring 不知道注入哪个 | 默认实现加 `@Primary`，或在注入处加 `@Qualifier("beanName")` |
| 4 | `The dependencies of some of the beans form a cycle` | A 依赖 B 且 B 依赖 A（循环依赖，Boot 2.6+ 默认禁止） | 拆出公共 C 服务或理顺职责；别靠全局开 `allow-circular-references` 掩盖设计问题 |
| 5 | `404 Whitelabel Error Page` | URL 拼错、Controller 包放歪了、没加 `@RestController` | 对照启动日志检查映射路径，确认 Controller 在启动类同包或子包 |
| 6 | `405 Method Not Allowed` | 前端用了 `GET`，后端写的是 `@PostMapping`（或反过来） | 核对 HTTP 方法注解与前端/Apifox 请求方法是否一致 |
| 7 | `415 Unsupported Media Type` | 后端有 `@RequestBody`，前端没传 `Content-Type: application/json` | Apifox/前端请求头加上 `Content-Type: application/json` |
| 8 | `400 Required request parameter 'xxx' is not present` | `@RequestParam` 默认必填，但 URL 查询参数漏传或名拼错 | 补齐参数名，或改为 `@RequestParam(required = false, defaultValue = "...")` |
| 9 | `HttpMessageNotReadableException` | JSON 语法错、多逗号、类型不匹配（如数字字段传了 `"abc"`、日期格式不对） | 检查请求 Body JSON 格式；日期字段加 `@JsonFormat` 或统一 ISO 格式 |
| 10 | `CORS policy: No 'Access-Control-Allow-Origin'` | 浏览器跨域拦截，或鉴权拦截器把 `OPTIONS` 预检请求拦成了 401 | 配 `CorsConfiguration`（有 `allowCredentials(true)` 时别写 `allowedOrigins("*")`）；拦截器放行 `OPTIONS` |
| 11 | `Unsupported class file major version 65 / 61` | 运行 JDK 版本低于编译/框架要求（如 Boot 3/4 误用了 JDK 8） | 统一 IDEA SDK、Maven 和 `JAVA_HOME` 到 **JDK 21 / 25**；排查命令：Win `where java`、macOS `/usr/libexec/java_home -V`、Linux `update-alternatives --config java` |
| 12 | `Invalid bound statement (not found)` | MyBatis Mapper 接口和 XML 对不上 | 检查：① XML `namespace` 等于接口全类名；② 方法名等于 `id`；③ `mapper-locations` 路径配对；④ 编译后的 `target/` 里确实打进去了 |
| 13 | `Communications link failure` | MySQL 没启动、IP/端口错、或 Docker 容器里错误写了 `localhost` | 先用 DBeaver 测连通；Docker Compose 内主机名写服务名如 `mysql`，别写 `localhost` |
| 14 | `Access denied for user 'root'@'...'` | 数据库密码错、环境变量没注入、或用户无远程连接权限 | 核对 `application.yml` 与环境变量；Docker 环境核查初始化密码 |
| 15 | `HikariPool-1 - Connection is not available, request timed out` | 连接池耗尽：慢 SQL、长事务里调远程 HTTP、或泄漏连接 | 检查 `@Transactional` 里有没有外部接口调用、慢 SQL 加索引、排查未关的原生 JDBC 连接 |
| 16 | `Duplicate entry 'xxx' for key 'uk_...'` | 插入/更新违反了唯一索引（常见于并发重复提交或逻辑删除冲突） | 业务捕获 `DuplicateKeyException` 转友好提示；做好幂等防重和逻辑删除唯一键设计 |
| 17 | `Field 'xxx' doesn't have a default value` / `Data truncation` | 插入时漏传了 `NOT NULL` 无默认值的列，或字符串超字段长度/类型溢出 | 检查 Entity 字段赋值与建表语句；别随意放宽字段约束，先确认业务必填规则 |
| 18 | `NullPointerException` 出现在构造器中 | 在构造器里直接访问了 `@Autowired` / `@Value` 字段（此时尚未完成属性填充） | 改为**构造器注入**，或把初始化逻辑移到 `@PostConstruct` |
| 19 | `BeanCreationException` / `ScannerException`（YAML 解析失败） | `application.yml` 冒号后漏了空格，或混用了 Tab 缩进 | 冒号后补一个空格，全改为 2 个空格缩进，特别检查 `yes/no/on/off` 是否需加引号 |
| 20 | `OutOfMemoryError: Java heap space` | 大查询一次 `selectList` 拉全表、大 Excel 用 POI 全读进内存、静态集合只增不减 | 改分页/流式（Apache Fesod / FastExcel，原 EasyExcel）；加 `-XX:+HeapDumpOnOutOfMemoryError` 导快照用 MAT 分析 |
| 21 | `StackOverflowError` | 无限递归，或 JSON 序列化双向关联对象（如 `User → Orders → User`）陷入死循环 | 查堆栈定位循环调用；返回前端用 **VO** 隔离，不要直接把带双向关联的 Entity 序列化 |
| 22 | `ConcurrentModificationException` | 在 `for-each` 循环里直接对 `ArrayList`/`HashMap` 做 `remove`/`add` | 改用 `list.removeIf(...)` 或 `Iterator.remove()` |
| 23 | `InvalidDefinitionException: Java 8 date/time type LocalDateTime` | Jackson 2 缺 `jackson-datatype-jsr310` 模块或用了手 `new ObjectMapper()` | 用 Spring Boot 自动配置的 `ObjectMapper`（Boot 4 用 Jackson 3 原生支持），别随便手动 `new` |
| 24 | `401` / `SignatureException` / `BCrypt` 密码总校验失败 | 密码入库没加密或重复二次加密；JWT 密钥不一致/已过期/前端漏带 `Bearer ` 前缀 | 用 `encoder.matches(raw, hashed)` 校验（别比较两次 `encode` 的结果！）；核对 `Authorization` 请求头格式 |
| 25 | `Too many open files` / `Cannot bind`（Docker/Linux） | IO 流未关闭导致文件句柄泄漏；宿主机端口已被其他容器占满 | 所有流改用 `try-with-resources`；用 `docker ps` 看端口映射或 `ulimit -n` 检查上限 |

---

## 附录 C：面试高频 30 题 60 秒口头标准答法

> **怎么练**：别只用眼睛扫！每题都尝试合上答案，用**“结论先行 → 核心机制 → 工程实践/踩坑”**三段式大声说出 60 秒。

### Java 基础与并发（第 1～7 题）
1. **`HashMap` 的 `put` 流程和关键参数？**
   > 先对 Key 算扰动哈希（高 16 位异或低 16 位，减少低位冲突），再通过 `(n - 1) & hash` 定位数组桶（所以容量必须是 2 的幂）。桶空直接放；冲突就比对 `hash` 和 `equals`，相同就覆盖值，不同就尾插链表；链表长度达到 **8** 且数组长度达到 **64** 时转成红黑树（不足 64 先扩容）；节点数降到 6 退回链表。元素数超过 `容量 × 0.75` 时触发 2 倍扩容。并发场景它不安全，得用 `ConcurrentHashMap`。
2. **`ConcurrentHashMap` 在 JDK 8 里怎么保证线程安全？**
   > JDK 8 放弃了 1.7 的 Segment 分段锁，底层还是数组+链表+红黑树。桶为空时用 **CAS** 无锁写入；有哈希冲突时只用 **`synchronized` 锁住当前桶的头节点**，锁粒度极小、并发度更高。而且它不允许 `null` 键值，因为并发下 `get` 返回 `null` 分不清是“不存在”还是“值为 null”。
3. **`volatile` 能保证线程安全吗？**
   > 不能完全保证。`volatile` 只保证**可见性**（写立即刷主存、读使工作内存失效）和**禁止指令重排序**（插入内存屏障，比如双检锁单例防拿到半成品对象），但**不保证原子性**，像 `count++` 依然会丢更新。原子计数要用 `AtomicLong` 或高并发下的 `LongAdder`。
4. **说说线程池七大参数和任务提交执行顺序？**
   > 七个参数是：核心线程数、最大线程数、空闲存活时间、时间单位、阻塞队列、线程工厂、拒绝策略。执行顺序是：先占满核心线程 → 再进**有界**阻塞队列 → 队列满了才创建非核心线程直到最大线程数 → 都满了触发拒绝策略（常用 `AbortPolicy` 报错或 `CallerRunsPolicy` 由调用者线程回压）。生产上我们绝不用 `Executors` 快捷工厂，避免无界队列或无限线程把内存撑爆，而且线程工厂一定要起业务名方便 `jstack` 排查。
5. **`ThreadLocal` 为什么会内存泄漏？Tomcat 里怎么避坑？**
   > 每个 `Thread` 里有一个 `ThreadLocalMap`，它的 `Entry` 对 Key（`ThreadLocal` 对象）是**弱引用**，但对 Value 是**强引用**。如果外部强引用断了，GC 回收掉 Key 后 Entry 就变成 `key=null, value=强引用`，而 Tomcat 线程池里的线程长期存活不销毁，这个 Value 就一直回收不掉造成泄漏，更严重的是下次复用线程还可能读到上一个用户的登录态数据（串号）。所以铁律是在 `finally` 里必须调用 **`remove()`**。
6. **JDK 动态代理和 CGLIB 有什么区别？**
   > JDK 动态代理通过反射基于**接口**生成实现类，所以目标类必须实现接口，生成速度较快；CGLIB 通过字节码基于**继承**生成子类并重写方法，无需接口，但 `final` 类或 `final/private` 方法无法被代理。Spring Boot 默认倾向于 CGLIB（`proxy-target-class=true`），避免注入具体实现类时报错。
7. **`equals` 和 `hashCode` 为什么必须一起重写？**
   > Java 规定 `equals` 相等的两个对象，`hashCode` 必须相等。像 `HashMap`/`HashSet` 查找时是先按 `hashCode` 定位桶，再用 `equals` 比较；如果只重写 `equals` 不重写 `hashCode`，两个逻辑相同的对象算出的哈希不同、落进不同桶里，集合就会误判它们不相等。

### JVM 调优与排障（第 8～10 题）
8. **线上突然 CPU 飙高 100%，你怎么排查？**
   > 四步走：`top` 找到最耗 CPU 的 Java 进程 PID → `top -Hp <pid>` 找出该进程里最耗 CPU 的线程 tid → `printf "%x\n" <tid>` 转成 16 进制 → `jstack <pid> | grep -A 30 <hex>` 直接锁定具体线程栈和代码行。如果是用 Arthas，直接敲 `thread -n 3` 一秒就能看到最忙的 3 个线程，常见元凶是死循环、频繁 Full GC 或正则回溯。
9. **OOM 怎么定位？**
   > 启动参数提前加上 `-XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=...`，出事时自动保存堆快照。日常先用 `jstat -gcutil <pid> 1000` 看老年代和 Full GC 是否持续飙升降不下来；拿到 `hprof` 文件后用 MAT 的 Dominator Tree 看是哪个对象树吃光了堆内存（常见：一次性全表查询、静态缓存无上限、POI 读大 Excel）。
10. **双亲委派是什么？什么时候会被打破？**
    > 类加载器收到加载请求时，不会先自己找，而是先委派给父加载器（应用 → 平台/扩展 → 启动），父找不到才自己加载。好处是避免重复加载，并保护核心类如 `java.lang.String` 不被恶意伪造。Tomcat 部署多个应用且各自依赖不同版本库时、以及 SPI（如 JDBC 驱动加载）场景，都会打破双亲委派。

### Spring 与 Spring Boot（第 11～16 题）
11. **`BeanFactory` 和 `ApplicationContext` 区别？**
    > `BeanFactory` 是最基础的 IoC 容器接口，默认懒加载；`ApplicationContext` 继承了它，增加事件发布、国际化、环境变量、资源解析等企业能力，并在容器启动时预实例化单例 Bean，让我们启动期就能暴露配置错误，业务开发实际用的都是 `ApplicationContext`。
12. **Spring Bean 是线程安全的吗？**
    > 默认是 `singleton` 单例作用域，所有请求线程共用一个实例，Spring **不保证**它内部状态的线程安全。只要 `Controller`/`Service` 是无状态的（不定义可变成员变量，数据全走局部变量或不可变依赖），就是天然安全的；一旦放了可变成员变量就会串数据。
13. **Spring Bean 生命周期核心步骤？**
    > 解析出 `BeanDefinition` 图纸 → 构造器实例化 → 属性填充（DI 依赖注入） → `Aware` 接口回调 → `BeanPostProcessor` 前置处理 → 初始化（`@PostConstruct`、`InitializingBean`、`init-method`） → `BeanPostProcessor` 后置处理（**AOP 动态代理就在这里生成**） → 放入单例池就绪 → 容器关闭时执行 `@PreDestroy`/`destroy`。
14. **三级缓存解循环依赖，为什么不能只用二级缓存？**
    > 一级存成品，二级存提前暴露的半成品，三级存 `ObjectFactory`。如果 Bean 没有 AOP 代理，两级其实够用；但一旦存在 AOP，按生命周期本该在初始化后才创建代理，三级缓存把“生成代理的逻辑”包在工厂里延迟执行——**只有真正发生循环依赖时**才提前触发代理，避免破坏正常 Bean 的生命周期约定，同时保证二级缓存防止同一半成品重复生成不同代理对象。当然，构造器循环依赖三级也解不了，工程上应靠合理拆模块彻底避免。
15. **`@Transactional` 哪些情况会失效？**
    > 最常见的 5 个：① 同类内部 `this.b()` 自调用（没走代理对象）；② 方法不是 `public`；③ 异常被 `try-catch` 吞掉了；④ 抛出了受检异常但没写 `rollbackFor = Exception.class`；⑤ 开了新线程执行（事务上下文绑在当前线程 `ThreadLocal`）。另外数据库表引擎不支持事务或目标类不是 Spring Bean 也会失效。
16. **说一下 Spring MVC 完整请求流程 & Spring Boot 自动配置原理？**
    > MVC 流程：请求先过 `Filter` → 到 `DispatcherServlet` → 找 `HandlerMapping` 定位 Controller 和拦截器 → 过 `preHandle` → `HandlerAdapter` 绑定参数并调用方法 → `MessageConverter` 转 JSON → 异常走 `@RestControllerAdvice` → `postHandle`/`afterCompletion` 返回。
    > 自动配置：`@SpringBootApplication` 包含 `@EnableAutoConfiguration`，启动时通过 `AutoConfigurationImportSelector` 加载各 JAR 的 `AutoConfiguration.imports`（Boot 2 是 `spring.factories`），再根据 `@ConditionalOnClass`、`@ConditionalOnMissingBean`、`@ConditionalOnProperty` 等条件决定是否装配默认 Bean——用户自己配了就退让，没配就自动顶上。

### MySQL 数据库（第 17～21 题）
17. **InnoDB 为什么用 B+ 树做索引？**
    > 哈希不支持范围和排序；二叉树太高导致磁盘 IO 次数多；普通 B 树非叶子节点也存整行数据，导致每页能存的索引项少。B+ 树非叶子节点只存键和指针，高度只有 3～4 层就能存两千万行（最多 3 次磁盘 IO），而且叶子节点用双向链表连起来，`BETWEEN`、`ORDER BY` 顺序扫飞快。
18. **什么是回表和覆盖索引？最左前缀怎么理解？**
    > 二级索引叶子节点只存“索引列 + 主键值”；如果 SELECT 要的字段不在二级索引里，就要拿主键值回聚簇索引树再查一次整行，叫**回表**。如果查询列全在二级索引里直接返回，叫**覆盖索引**（`EXPLAIN` 见 `Using index`）。联合索引 `(a,b,c)` 先按 `a` 再按 `b` 再按 `c` 排，所以查询要从最左列 `a` 开始连续匹配，跳过 `a` 或在范围查询列后的字段通常无法用于定位。
19. **Redo Log、Undo Log、Binlog 各自干嘛？**
    > Redo Log 是 InnoDB 层的物理日志，靠 WAL 保障崩溃后数据不丢（**持久性 D**）；Undo Log 是 InnoDB 层的逻辑日志，用于事务回滚和构建 MVCC 版本链（**原子性 A**）；Binlog 是 Server 层的逻辑归档日志，用于**主从复制**和按时间点恢复。提交时用“两阶段提交”保证 Redo 和 Binlog 一致。
20. **MVCC 怎么实现 RC 和 RR 两个隔离级别？**
    > 每行隐藏 `trx_id` 和 `roll_pointer` 连成 Undo Log 历史版本链，快照读时生成 `ReadView`（含当前活跃事务 ID 列表），按规则判断哪些历史版本对自己可见。**读已提交（RC）每次 SELECT 都新建 ReadView**，所以能看到别人刚提交的修改；**可重复读（RR）只在第一次 SELECT 时建一次 ReadView**，整场事务看同一份快照，并配合 Next-Key Lock 临键锁基本解决幻读。
21. **单表 5000 万行、或者主从延迟怎么处理？**
    > 按成本递增：先查慢 SQL/补索引/消深分页/加缓存 → 读写分离（关键写后读强制走主库或短期走缓存防延迟） → 冷热归档/分区表（热数据只留近半年，多维检索同步到 ES） → 最后才上水平分库分表（如按 `user_id` 取模拆表，配套分布式 ID 和异构索引）。

### Redis 与消息队列（第 22～26 题）
22. **缓存穿透、击穿、雪崩分别是什么，怎么防？**
    > **穿透**是查库里根本不存在的 ID → 空值短 TTL + 布隆过滤器 + 参数校验；**击穿**是单个超热点 Key 失效瞬间打爆 DB → 互斥锁重建或逻辑过期异步刷新；**雪崩**是大批 Key 同时过期或 Redis 宕机 → TTL 加随机抖动 + 哨兵/集群高可用 + Caffeine 本地缓存 + 限流降级。
23. **为什么写数据库时推荐“先更新 MySQL，再删除 Redis”？**
    > 直接“更新缓存”在两个并发写线程乱序时很容易把旧值覆盖回缓存造成长期脏数据；而且每次写都算新缓存可能白算（懒加载更省）。先更新 DB 再删缓存，极端并发读-写交叉也有极小概率脏读，可配合 TTL 兜底；删缓存失败则用 MQ/重试保障最终一致。
24. **手写 Redis 分布式锁要注意什么？**
    > 三大关键：① 加锁必须一条原子命令 `SET key uniqueValue NX EX 30`（带随机唯一值防误删 + 过期防死锁）；② 解锁必须用 **Lua 脚本**先比对唯一值是不是自己的再 `DEL`，否则 A 卡顿锁过期后醒来会删掉 B 的锁；③ 业务超 TTL 需要续期，所以生产直接用 **Redisson WatchDog**，核心资损链路再叠加数据库唯一键兜底。
25. **MQ 怎么保证不丢失、不重复消费？**
    > **不丢**：三段加固——生产者开 Confirm/事务回调、Broker 开启消息与队列持久化及多副本、消费者关自动 ACK 等业务落库成功后再手动 ACK。**不重**：网络重试下“至少投递一次”是常态，所以**消费者必须做成幂等**——靠业务唯一索引、Redis 防重或状态机 CAS 条件更新。
26. **Kafka 为什么吞吐量这么高？**
    > 核心是四个工程极致：**磁盘顺序追加写**（省去磁头寻道）、依赖操作系统 **PageCache**（避开 JVM 堆 GC）、**零拷贝 `sendfile`**（少两次内存拷贝和上下文切换），加上**分区并行 + 批量压缩发送**。

### 分布式、网络与项目深挖（第 27～30 题）
27. **怎么设计一个全链路幂等接口？**
    > 按场景组合：前端按钮防抖 + 进页面先领一次性 Token（Redis Lua 原子核销）→ 后端对请求流水号加防重锁 → 最终由数据库 **`UNIQUE KEY(request_no)` 唯一索引**或**状态机 CAS 更新（`WHERE status=0`）** 兜底，保证重复点 10 次也只成功扣一次款、生一笔单。
28. **微服务分布式事务一般怎么选型？**
    > 能不拆尽量不拆；必须跨服务时，强一致 Seata AT / TCC 代价和侵入都高，**绝大多数互联网业务首选“最终一致性”**：在主事务库里同时写业务表 + **本地消息表（或 RocketMQ 事务消息）**，保证消息必发出，下游消费者**幂等落库 + 失败重试 + 告警补偿**。
29. **浏览器输入 URL 到页面展示发生了什么？HTTPS 为何混用两种加密？**
    > DNS 解析域名 → TCP 三次握手 → TLS 握手 → 发 HTTP 请求经 Nginx/Gateway 转发到后端服务查缓存/DB → 返回响应渲染页面。HTTPS 握手阶段用**非对称加密**（配合 CA 证书验真防中间人）安全协商出一个临时“对称密钥”，因为非对称加解密慢几百倍，后续真实传数据全部切换成高速**对称加密**。
30. **“讲一个你项目里最难忘的线上/压测难题？”（通用高分答法模板）**
    > 用 **STAR**：① **背景（S）**：项目什么量级/压测目标；② **问题（T）**：遇到了什么具体异常或指标不达标（如超卖、P99 飙到 800ms、`HikariPool` 超时）；③ **行动（A）**：你用什么工具定位（`EXPLAIN`/Arthas `trace`/`jstack`/压测对比）、排除了哪些猜测、最终怎么改的；④ **结果（R）**：实测前后指标对比数字 + 学到了什么复盘规范。**一定要讲你自己真跑过、真修过的经历！**
