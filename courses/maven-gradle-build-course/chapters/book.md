# Maven 与 Gradle 构建工具实战（Java / Kotlin 专属）（20 课 + 3 附录 + 模板速查）


> **课程拆分说明**：因为 **Git 是全语言通用技能**，而 Maven / Gradle 主要服务 **Java / Kotlin / Android** 生态，现已拆分为独立课程！通用 Git 请看 [《Git 版本控制实战》](../maven-gradle-build-course/Maven与Gradle构建工具实战_Java与Kotlin教程.html)。

## 阶段一：构建工具与 Maven 核心（第 1–10 课）

### 第 1 课 `【核心必学】` 为什么不能手动到处复制 `.jar` 包？

- 二十年前写 Java 项目，想连个数据库或解析 JSON，得自己上网到处找 `.jar` 包拖进 `lib/` 目录；更崩溃的是，A 包依赖 B 包，B 包又依赖 C 包，手工找齐 40 个 jar 还要祈祷版本别打架，换台电脑更是全员崩溃。
- **Maven 和 Gradle 就像“全自动智能采购 + 流水线打包厂”**：你只需在清单里写明“我要 Spring Boot 3.4”，它就自动把主包和所有间接依赖按版本配齐下载，还能一键完成**清理、编译、跑单测、打部署包**，让全团队和服务器按同一份配方稳定出货！

```bash
# 体验标准 Maven 工程目录约定（约定大于配置，零手工配路径）
# src/main/java        放业务源码
# src/main/resources   放配置文件
# src/test/java        放单元测试源码
mvn -v   # 预期输出 Apache Maven 3.9.x 与当前绑定的 JDK 21 路径
```

**新手最容易踩的坑**：把下载下来的 `.jar` 包手工硬塞进 Git 仓库提交，导致仓库体积暴涨几百 MB 还跟 `pom.xml` 版本打架；正确做法永远是在 `pom.xml` 或 `build.gradle.kts` 里声明依赖，并把 `target/`、`build/` 放进 `.gitignore`。

> **主流开发工具 / IDE**：推荐使用 **IntelliJ IDEA**（Community / Ultimate；配合 JDK，亦可用 VS Code），**勿用系统记事本编写代码**。

#### 2026 构建基线：先锁 JDK，再谈 Maven / Gradle

- 构建工具的第一基线不是插件版本，而是“用哪个 JDK 编译、在哪个 JDK 上测试、产物面向哪个字节码版本”。
- 2026 年建议以 **JDK 21 LTS** 作为教学与多数项目主线，新项目评估 **Java 25 LTS**；企业老工程仍可保留 JDK 8/11/17，但要在 `pom.xml`、Gradle toolchain 与 CI 镜像中明确锁定，不能依赖某台机器碰巧安装的默认 Java。

- Maven 3.9.x 与 Gradle 8.x/后续稳定版的具体小版本、插件兼容矩阵以 Apache Maven 与 Gradle 官方发布说明为准；本课不写死无法核实的补丁号。
- Maven 可用 `maven.compiler.release`，Gradle 优先用 Java toolchain，把编译、测试和发布使用的 JDK 统一起来。
- 验证时执行 `./mvnw -v` 或 `./gradlew -version`，输出应同时出现预期 JDK 与构建工具版本；如果 CI 与本机不一致，先修工具链，再排查业务代码。 日期格式化示例使用 `DateTimeFormatter`，旧 `SimpleDateFormat` 不要进入共享构建脚本或并发代码。
### 第 2 课 `【核心必学】` 依赖坐标三要素：`groupId : artifactId : version`

- 全球 Maven Central 仓库里躺着上千万个开源组件，构建工具怎么精准定位到你要的那一个？
- 靠的就是快递寄件式的**三维坐标（简称 GAV）**：**`groupId`** 是组织域名倒写（相当于“公司地址”，如 `com.fasterxml.jackson.core`）；**`artifactId`** 是具体产品名（相当于“商品名”，如 `jackson-databind`）；**`version`** 是精确版本号（相当于“生产批次”，如 `2.18.2`）。
- 填对这三个坐标，全世界任何一台联网电脑拉下来的都是二进制逐字节一模一样的包。

```xml
<!-- 在 pom.xml 的 <dependencies> 内声明 Jackson JSON 库 -->
<dependency>
  <groupId>com.fasterxml.jackson.core</groupId>
  <artifactId>jackson-databind</artifactId>
  <version>2.18.2</version>
</dependency>
```

**新手最容易踩的坑**：从老博客随手复制一段十年前的 `groupId` 或不存在的乱编版本号，导致报 `Could not find artifact ...`！查坐标和最新稳定版本，请直接去官网 [Maven Central 搜索](https://central.sonatype.com/) 复制官方片段，绝不盲抄来路不明的旧贴。
### 第 3 课 `【核心必学】` 本地仓库、`settings.xml` 与官方/镜像加速

- Maven 下载过的 jar 包并不会每次重新从网上拉，而是会存进你电脑里的“私人中转仓”——**本地仓库**（Windows 在 `%USERPROFILE%\.m2\repository`，macOS/Linux 在 `~/.m2/repository`）。
- 第一次构建时如果直连海外中央仓库龟速甚至超时，你可以在 `~/.m2/settings.xml` 里配置国内可信 HTTPS 镜像站（如阿里云或高校镜像）作为加速代理，速度立刻从 10KB/s 飙到满宽带。

```xml
<!-- 路径：~/.m2/settings.xml（Windows：%USERPROFILE%\.m2\settings.xml） -->
<settings xmlns="http://maven.apache.org/SETTINGS/1.0.0">
  <mirrors>
    <mirror>
      <id>aliyunmaven</id>
      <mirrorOf>central</mirrorOf>
      <name>Aliyun Central Mirror</name>
      <url>https://maven.aliyun.com/repository/public</url>
    </mirror>
  </mirrors>
</settings>
```

- **新手最容易踩的坑**：一是把 `<mirrorOf>` 盲写成 `*`，结果把公司内部私服也一并劫持到公网镜像，导致拉不到公司内部包（正确做法是写 `central` 或 `*,!internal-repo`）；二是中途断网留下残缺的 `.lastUpdated` 文件导致死活不重下，删掉对应版本目录再执行 `mvn clean compile -U` 即可强刷复活。
### 第 4 课 `【核心必学】` Maven 三套生命周期与高频命令

Maven 把构建动作拆成了三条互相独立的流水线：**`clean`**（把上次的 `target/` 扫干净）、**`default`**（核心打包流水线：`validate → compile → test → package → verify → install → deploy`）和 **`site`**（生成站点文档）。

这就像洗车流水线：只要你敲后半段的 **`mvn package`**，它会自动把前面的 `compile` 和 `test` 全部顺次跑完，不用你一个个手动敲。

```bash
mvn clean compile              # 清理旧产物并重新编译主代码
mvn test                       # 编译并运行全部 JUnit 单元测试
mvn clean package              # 清理 + 编译 + 跑测试 + 打出 target/*.jar
mvn clean package -DskipTests  # 临时跳过跑测试快速打包（正式发布前严禁跳过！）
mvn clean install              # 打包并安装到本地 .m2 仓库，供本机其他模块引用
```


**新手最容易踩的坑**：分不清 `-DskipTests` 和 `-Dmaven.test.skip=true`——前者还会编译测试代码只是不跑，后者连测试代码都不编译，结果测试类早改报错了自己全不知道；更致命的是把跳测试当成日常习惯，把低级 Bug 直接打进上线包。

### 第 5 课 `【核心必学】` 依赖作用域 `scope`（`compile / provided / runtime / test`）

- 装修房子买材料，有的要永久砌进墙里，有的只在施工时借来用两天。
- Maven 的 **`<scope>`** 就是控制每个 jar 包在“编译、测试、打包上线”三个阶段分别出不出场的开关：默认 **`compile`** 全程都在且会打进最终包；**`test`** 只在跑单元测试时生效（如 JUnit），绝不会混进生产包增加体积；**`provided`** 表示编译需要，但运行环境自带（如 Tomcat 自带的 Servlet API、Lombok 编译期注解）；**`runtime`** 表示写代码不用直接调用它的类，运行起来才需要（如 MySQL JDBC 驱动）。

```xml
<!-- JUnit 5 仅用于测试阶段，绝不打进生产 Jar -->
<dependency>
  <groupId>org.junit.jupiter</groupId>
  <artifactId>junit-jupiter</artifactId>
  <version>5.11.0</version>
  <scope>test</scope>
</dependency>
<!-- MySQL 驱动仅需运行时加载，代码层只面向标准 JDBC 接口编程 -->
<dependency>
  <groupId>com.mysql</groupId>
  <artifactId>mysql-connector-j</artifactId>
  <version>8.4.0</version>
  <scope>runtime</scope>
</dependency>
```

**新手最容易踩的坑**：忘记给 JUnit、Mockito 或测试辅助库加 `<scope>test</scope>`，结果不小心在主业务代码 `src/main/java` 里误 import 了测试包里的类，或者把几十 MB 测试框架全打进了线上生产包。
### 第 6 课 `【核心必学】` 排错绝技：依赖冲突与 `mvn dependency:tree`

- Java 后端最经典的灵异事故：本地编译一片绿灯，一启动或调某个接口瞬间抛出 **`NoSuchMethodError`** 或 **`NoClassDefFoundError`**！
- 90% 的真相就是**传递依赖冲突**：你的项目直接引入了 A 和 B，A 偷偷带进了 `guava 33.0`，B 偷偷带进了老掉牙的 `guava 18.0`，Maven 按“路径最短优先 + 声明靠前优先”选错了老版本！

别瞎删仓库重装，一条 **`mvn dependency:tree`** 就像给依赖拍 X 光片，3 秒抓出真凶，再用 `<exclusions>` 剔除老包或在 `<dependencyManagement>` 统一锁死版本。

```bash
# 精准过滤查看到底是谁把冲突包（例如 jackson）拉进了项目，-Dverbose 能看到被覆盖的旧版本
mvn dependency:tree -Dverbose -Dincludes=com.fasterxml.jackson.core:*
```

```xml
<!-- 从捣乱的依赖里把老旧传递依赖精准剔除 -->
<dependency>
  <groupId>com.example</groupId>
  <artifactId>legacy-sdk</artifactId>
  <version>1.2.0</version>
  <exclusions>
    <exclusion>
      <groupId>com.google.guava</groupId>
      <artifactId>guava</artifactId>
    </exclusion>
  </exclusions>
</dependency>
```

**新手最容易踩的坑**：发现冲突后，不去排除源头老包，而是在本地 IDE 里手动改库顺序糊弄过关——结果自己电脑跑起来了，代码一上测试服务器照样当场 `NoSuchMethodError` 炸机。
### 第 7 课 `【核心必学】` 多模块父子工程（`pom` 聚合与继承）

- 项目做大后，订单、用户、公共工具全塞在一个工程里会乱成一锅粥。
- Maven 的**多模块父子工程**就像集团总公司与各分公司：根目录建一个打包方式为 `<packaging>pom</packaging>` 的**父工程**，承担两大职责——**聚合（`<modules>`）**让你在根目录敲一次命令就能按依赖顺序一键构建全部子模块；**继承（`<dependencyManagement>`）**让父工程像采购总部一样把所有依赖版本号（以及 Spring Boot BOM）集中锁死，各子模块需要什么只需写 `groupId` 和 `artifactId`，**不写版本号**，彻底杜绝子模块之间版本各唱各的调。

```xml
<!-- 父工程根 pom.xml 核心骨架 -->
<packaging>pom</packaging>
<modules>
  <module>common-core</module>
  <module>order-service</module>
</modules>
<dependencyManagement>
  <dependencies>
    <dependency>
      <groupId>org.slf4j</groupId>
      <artifactId>slf4j-api</artifactId>
      <version>2.0.16</version>
    </dependency>
  </dependencies>
</dependencyManagement>
```

```bash
# 只构建 order-service 及其依赖的上游模块（-am = also-make），大型项目提速神器！
mvn clean package -pl order-service -am -DskipTests
```

- **新手最容易踩的坑**：在父工程里把子模块用的库错写进了 `<dependencies>` 而不是 `<dependencyManagement>`，导致本来完全不需要数据库的纯工具子模块也被迫背上了一堆 MySQL 和 Spring 依赖！ 记住：父工程统一管版本一律放 `<dependencyManagement>`。
### 第 8 课 `【核心必学】` `mvnw`（Maven Wrapper）：统一全团队构建版本

- 团队协作常听到一句经典推锅台词：“明明在我电脑上打包好好的，怎么到你电脑和 CI 服务器就报错？ ”排查半天发现你装的是 Maven 3.6，同事装的是 3.9，CI 装的是 3.8！
- **Maven Wrapper（`./mvnw` / `mvnw.cmd`）**就是项目随身携带的“版本锁定脚本”——只需在项目里生成一次并提交进 Git，以后全团队哪怕电脑上**压根没装全局 Maven**，直接敲 `./mvnw clean package` 就会自动下载并使用项目锁定的唯一精确版本。

```bash
# 在项目根目录初始化生成 Maven Wrapper（锁定为 3.9.9）
mvn wrapper:wrapper -Dmaven=3.9.9

# 以后全团队与 CI 统一使用项目自带 Wrapper 构建：
./mvnw clean verify      # macOS / Linux
.\mvnw.cmd clean verify  # Windows PowerShell
```

- **新手最容易踩的坑**：把 `.mvn/wrapper/maven-wrapper.properties` 误加进了 `.gitignore` 没提交进仓库，或者在 Linux/macOS 上提交 `./mvnw` 时忘了保留可执行权限（`git update-index --chmod=+x mvnw`），导致 CI 报 `Permission denied`。
### 第 9 课 `【核心必学】` 可执行 Fat Jar（Spring Boot Maven Plugin）

- 新手第一次敲 `mvn package` 打出 `app.jar`，兴冲冲去跑 `java -jar target/app.jar`，结果当场泼冷水：`no main manifest attribute` 或 `NoClassDefFoundError`！
- 因为普通 jar 包里**只装了你自己写的 `.class` 文件，压根没把你依赖的第三方 jar 装进去**。

- 而生产部署最流行的 **Fat Jar（胖包 / 可执行 Uber Jar）**就像一套“拎包入住精装房”，借助 `spring-boot-maven-plugin`（或纯 Java 项目的 `maven-shade-plugin`），把你的代码、入口 `Main-Class` 清单和全部依赖一次性打包成单个自包含 jar，拷到任何装有 JDK 21 的服务器上 `java -jar` 一行秒启。

```xml
<!-- 在 pom.xml 的 <build><plugins> 中加入可执行胖包插件（Spring Boot 示例） -->
<plugin>
  <groupId>org.springframework.boot</groupId>
  <artifactId>spring-boot-maven-plugin</artifactId>
  <executions>
    <execution>
      <goals><goal>repackage</goal></goals>
    </execution>
  </executions>
</plugin>
```

```bash
mvn clean package
java -jar target/demo-app-1.0.0.jar   # 预期：直接启动应用，无需手动拼 -cp classpath
```

- **新手最容易踩的坑**：打完胖包后，看到 `target/` 里同时躺着 `demo.jar`（几十 MB）和 `demo.jar.original`（几十 KB），一不小心把不能独立运行的 `.original` 拷到线上去跑，直接报找不到主类！
- 另外如果是给别的模块当依赖库的普通二方包，**绝对不要**打成 Spring Boot 胖包（否则别的工程引不进里面的类）。
### 第 10 课 `【核心必学】` `SNAPSHOT` vs `RELEASE` 与私服概念

- 公司内部开发的公共 SDK 会放在内部私服（如 Nexus、Artifactory）里共享给各个业务组，版本号末尾带不带 **`-SNAPSHOT`** 含义天差地别：**`1.0.0-SNAPSHOT`（快照版）**就像“施工中的草稿”，允许研发反复覆盖发布，下游每次带 `-U` 构建都会去检查有没有新更新；而 **`1.0.0`（正式版 `RELEASE`）**就像“已盖章归档的正式合同”，**一经发布绝对不可篡改**，本地缓存后永远稳定复现，保障上线绝不因依赖悄悄变动而翻车！

```bash
# 开发联调期，上游刚推了新的 1.0.0-SNAPSHOT，加 -U 强制立刻拉取最新快照：
mvn clean compile -U

# 将当前工程发布到 <distributionManagement> 配置的公司私服：
mvn clean deploy
```

**新手最容易踩的坑**：上线前把带着 `-SNAPSHOT` 的依赖直接带进了生产环境！万一明天同事顺手推了个不兼容的新快照，下次紧急热修复重新打包时直接把线上炸穿。铁律：**任何发往生产的分支，严禁残留 `SNAPSHOT` 依赖**（可用 `maven-enforcer-plugin` 在 CI 自动拦截）。
## 阶段二：Gradle Kotlin DSL 与排错实战（第 11–20 课）

### 第 11 课 `【核心必学】` Maven vs Gradle 怎么选？

- 很多人学完 Maven 看到 Gradle 犯嘀咕：两个都能打 Java 包，该怎么选？
- 打个生活比方：**Maven 像标准化快餐连锁（麦当劳）**，XML 规范死板、菜单固定，哪怕换十个新人接手一眼就懂，所以传统企业 Java/Spring Cloud 后端用得极广；**Gradle 则像现代化智能定制厨房**，用真正的编程语言 **Kotlin DSL** 写构建脚本，而且拥有极其强悍的**增量编译 + 构建缓存（Build Cache）**，改一行代码只重编受影响的局部模块，大型项目构建速度常常比 Maven 快 3–10 倍，也是 **Android、Kotlin、KMP 生态的唯一官方标准**。

```bash
# 一句话选型口诀：
# 1) 传统 Spring Boot/Cloud 企业后端、追求极简零学习成本 → 优先 Maven
# 2) Android、Kotlin、KMP、大型多模块或需要复杂定制构建流水线 → 闭眼选 Gradle (Kotlin DSL)
```

**新手最容易踩的坑**：写 Gradle 时被网上的十年前老博客误导，还在盲目混用老旧的 Groovy 语法（`build.gradle` 无类型补全、报错难排查）；新项目请统一选用带完整 IDE 自动补全和编译期类型检查的 **Kotlin DSL（`build.gradle.kts`）**。
### 第 12 课 `【核心必学】` 读懂 `build.gradle.kts` 与 `settings.gradle.kts`

- 打开一个 Gradle 工程，最关键的就这两份核心图纸：**`settings.gradle.kts`** 是“项目总花名册”（位于根目录），告诉 Gradle 项目叫什么名字、包含哪些子模块（`include(":app", ":core")`）；而每个模块里的 **`build.gradle.kts`** 是“该模块的施工单”，里面四块标准区块清清楚楚：`plugins {}` 装插件、`java { toolchain {} }` 锁死 JDK 版本、`repositories {}` 配仓库、`dependencies {}` 列依赖。

```kotlin
// settings.gradle.kts
rootProject.name = "shop-platform"
include(":core", ":api")

// api/build.gradle.kts
plugins {
    java
    application
}
java {
    toolchain { languageVersion.set(JavaLanguageVersion.of(21)) } // 精准锁定 JDK 21！
}
repositories { mavenCentral() }
dependencies {
    implementation(project(":core"))
    testImplementation(platform("org.junit:junit-bom:5.11.0"))
    testImplementation("org.junit.jupiter:junit-jupiter")
}
tasks.test { useJUnitPlatform() }
```

**新手最容易踩的坑**：忘了在 `build.gradle.kts` 里写 `tasks.test { useJUnitPlatform() }`！缺了这一行，哪怕你引了 JUnit 5 并写了 20 个 `@Test` 方法，跑 `./gradlew test` 也会静悄悄 0 测试通过，让你误以为测试全过了。
### 第 13 课 `【核心必学】` `./gradlew` Wrapper 铁律

- 在 Gradle 世界里，版本迭代飞快（Gradle 7、8、9 插件 API 差异显著），所以社区有一条比 Maven 更刚性的铁律：**永远使用项目根目录自带的 `./gradlew`（Windows 为 `.\gradlew.bat`），绝不乱敲本机全局安装的 `gradle` 命令！**`gradle/wrapper/gradle-wrapper.properties` 文件精确锁死了当前项目所需的 Gradle 版本和校验哈希，克隆完任何开源 Android 或 Spring Boot 项目，直接 `./gradlew build` 就能零配置复现原作者的构建环境。

```bash
# 查看当前项目锁定的 Wrapper 版本并跑完整构建校验
./gradlew --version
./gradlew clean build      # macOS / Linux
.\gradlew.bat clean build  # Windows PowerShell

# 仅在确实要升级项目 Gradle 版本时，用官方任务一键更新 Wrapper：
./gradlew wrapper --gradle-version 8.12 --distribution-type bin
```

- **新手最容易踩的坑**：看到 IDE 报错就自己去手动改全局环境变量换本机 Gradle 版本，结果跟项目插件要求越改越不兼容；记住先看 `gradle/wrapper/gradle-wrapper.properties` 里的 `distributionUrl` 和对应插件兼容矩阵，统一通过 Wrapper 运行。
### 第 14 课 `【核心必学】` `implementation` vs `api` vs `compileOnly` vs `testImplementation`

- 这是 Gradle 最体现工程智慧的设计之一！
- 假设模块 A 依赖 B，B 依赖工具库 C：在 B 的 `build.gradle.kts` 里，如果用 **`implementation`** 引 C，就相当于告诉外界“C 是我内部干活的工具，A 你看不见也别直接用它”——好处巨大：以后 C 升级改实现，只需重编 B，不用牵连重编 A，大型项目增量编译提速数倍！

只有当 B 的对外公开方法签名里**直接暴露了 C 的类**时，才用 **`api`**（需要 `java-library` 插件）。而 **`compileOnly`** 对应 Maven 的 `provided`（如 Lombok），**`testImplementation`** 对应 `test`。

```kotlin
plugins { `java-library` }

dependencies {
    api("org.slf4j:slf4j-api:2.0.16")          // 对外暴露的接口类型，透传给调用方
    implementation("com.google.guava:guava:33.3.1-jre") // 内部实现细节，绝不向外泄漏！
    compileOnly("org.projectlombok:lombok:1.18.36")     // 仅编译期使用
    testImplementation("org.junit.jupiter:junit-jupiter:5.11.0")
}
```


**新手最容易踩的坑**：从老项目抄来过时且早已废弃的 `compile(...)` 写法，在 Gradle 8+ 里直接报语法错误 `Unresolved reference: compile`！直接记住：**90% 业务依赖首选 `implementation`，千万别滥用 `api` 破坏模块边界**。

### 第 15 课 `【核心必学】` 版本目录（Version Catalog：`libs.versions.toml`）

- 当你的多模块 Android 或后端工程有 15 个子模块时，把 `"com.squareup.okhttp3:okhttp:4.12.0"` 这种硬编码字符串散落在 15 个 `build.gradle.kts` 里，升一次版本号能改到怀疑人生。
- Gradle 官方推出的标准解药是 **Version Catalog**：只要在 `gradle/libs.versions.toml` 里建一份全项目唯一的“价格表”，Gradle 就会自动生成带 IDE 智能提示的强类型对象 `libs.xxx`，一键统一管版本、还能用 `[bundles]` 把一整套相关库打包成一句话引入。

```toml
# 文件路径：gradle/libs.versions.toml（Gradle 会自动识别，无需手动配路径）
[versions]
junit = "5.11.0"
jackson = "2.18.2"

[libraries]
junit-jupiter = { module = "org.junit.jupiter:junit-jupiter", version.ref = "junit" }
jackson-databind = { module = "com.fasterxml.jackson.core:jackson-databind", version.ref = "jackson" }
```

```kotlin
// 在任意子模块的 build.gradle.kts 中丝滑引用（支持点号自动补全！）
dependencies {
    implementation(libs.jackson.databind)
    testImplementation(libs.junit.jupiter)
}
```

- **新手最容易踩的坑**：在 `libs.versions.toml` 里给别名写了中横线（如 `jackson-databind`），在 Kotlin 脚本里却忘了**中横线会自动变成点号**（`libs.jackson.databind`），写减号直接报语法错；改完 `.toml` 后记得在 IDEA/Android Studio 里点一下 **Sync Gradle** 刷新生成提示。
### 第 16 课 `【核心必学】` 排查 Gradle 依赖冲突：`./gradlew dependencies`

- 跟 Maven 不同，Gradle 处理传递依赖冲突的默认规则非常激进直观：**自动选择版本最高的那个（Highest Version Wins）**，大多数情况下挺省心，但万一某个大版本升级有破坏性改动，一样会炸出 `NoSuchMethodError`！
- 排查冲突有两个核武器：**`./gradlew dependencies`** 看整棵依赖树（带箭头 `1.12 -> 2.18` 的地方一眼看出谁被升级替换了），以及更精准的 **`./gradlew dependencyInsight`**，专门追问某一个具体包到底是谁带进来的、为什么选了当前版本。

```bash
# 查看运行时完整依赖树（可配合 --configuration compileClasspath）
./gradlew :api:dependencies --configuration runtimeClasspath

# 精准审讯单个冲突包（例如 jackson-databind）的来龙去脉：
./gradlew :api:dependencyInsight --dependency jackson-databind --configuration runtimeClasspath
```

```kotlin
// 在 build.gradle.kts 中排除某个依赖带进来的旧子包
dependencies {
    implementation("com.example:legacy-sdk:1.2.0") {
        exclude(group = "commons-logging", module = "commons-logging")
    }
}
```

**新手最容易踩的坑**：直接在根工程敲 `./gradlew dependencies`，结果多模块工程只打印了空的根项目依赖树！查具体子模块一定要带模块前缀（如 `:app:dependencies` 或 `:api:dependencies`）。
### 第 17 课 `【核心必学】` 构建缓存与提速技巧（`--build-cache` / Daemon）

- 觉得 Gradle 慢，90% 是因为没打开它真正厉害的“加速四件套”！
- Gradle 就像个记性极好的老管家：**Daemon（常驻后台进程）**让 JVM 保持热机，省去每次启动冷开销；**增量编译**只重编改过的文件；**并行构建（`org.gradle.parallel=true`）**同时编互不依赖的子模块；**构建缓存（`--build-cache`）**甚至连你切 Git 分支回退后的编译产物也能瞬间命中复用（控制台看到任务后面标着 `UP-TO-DATE` 或 `FROM-CACHE` 就说明一毫秒跳过没白干活）。

```properties
# 文件路径：项目根目录 gradle.properties（全团队共享提速配置）
org.gradle.daemon=true
org.gradle.parallel=true
org.gradle.caching=true
org.gradle.configuration-cache=true
org.gradle.jvmargs=-Xmx2g -XX:+UseParallelGC
```

```bash
# 想知道到底哪个任务拖慢了构建？加 --profile 生成本地可视化耗时报告！
./gradlew clean build --profile
```

**新手最容易踩的坑**：一遇到小问题就条件反射敲 `./gradlew clean build`，每次都把辛苦攒下的增量编译成果全删干净从零重编，白白把 3 秒的增量构建拖成 2 分钟！正常开发直接跑 `./gradlew build` 或 `./gradlew test`，只有真怀疑缓存脏了才偶尔加 `clean`。
### 第 18 课 `【核心必学】` Android `externalNativeBuild` / CMake 衔接直觉

- 做音视频处理、游戏引擎、AI 端侧推理或高性能加解密的 Android 应用时，纯 Java/Kotlin 算力不够，需要调用 C/C++ 原生库（通过 JNI 编译成 `.so` 动态库）。
- Gradle 的 **`externalNativeBuild`** 就像“跨语言总控台”：你不用手工在命令行敲复杂的 NDK 交叉编译命令，只需把一份标准 `CMakeLists.txt` 路径填进 `app/build.gradle.kts`，点一次 `./gradlew assembleDebug`，Gradle 就会自动调起 NDK + CMake 把 `arm64-v8a` 等架构的 `.so` 编译好并精准打包进 APK。

```kotlin
// Android app/build.gradle.kts 衔接 CMake 原生 C/C++ 编译的核心片段
android {
    defaultConfig {
        ndk {
            abiFilters += listOf("arm64-v8a") // 精准控制目标 CPU 架构，防 APK 体积翻倍
        }
    }
    externalNativeBuild {
        cmake {
            path = file("src/main/cpp/CMakeLists.txt")
            version = "3.22.1"
        }
    }
}
```

- **新手最容易踩的坑**：一是项目路径带中文或空格，Windows 下 CMake/Ninja 调用链直接报莫名其妙的找不到文件错；二是本机没通过 Android Studio SDK Manager 安装对应版本的 **NDK** 和 **CMake**，或者忘了配置 `abiFilters` 把 `x86`、`armeabi-v7a` 等全塞进包里导致 APK 暴涨几十 MB。
### 第 19 课 `【核心必学】` CI/CD（自动化测试与发布流水线） 依赖缓存与锁版本复现

- 本地能跑只是第一步，代码推上 GitHub Actions / GitLab CI 自动流水线才是真战场。 如果每次跑 CI 都是全新空白容器，每次都重下 500MB Maven/Gradle 依赖，一次构建要耗 8 分钟！
- 工程老手做 CI 必抓两件事：**第一件「缓存依赖目录」**（把 `~/.m2/repository` 或 `~/.gradle/caches` 按 `pom.xml`/`gradle/libs.versions.toml` 的文件哈希做缓存，下次跑直接 30 秒过关）；**第二件「严格锁死版本」**（绝不写 `1.2.+` 这种动态漂移版本，确保今天能编过的代码，两年后回滚依然 100% 比特级复现）。

```yaml
# .github/workflows/ci.yml — GitHub Actions 官方 Gradle 自动缓存与校验示例
name: CI
on: [push, pull_request]
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: "21"
      - uses: gradle/actions/setup-gradle@v4   # 自动接管 Gradle 依赖与构建缓存！
      - run: ./gradlew check --no-daemon       # CI 一次性环境加 --no-daemon 省内存
```

- **新手最容易踩的坑**：在依赖版本里图省事写动态通配符（例如 `"com.squareup.okhttp3:okhttp:4.+"`），结果某天半夜上游发了个带 Bug 的新版，你一行代码没改，CI 突然全红！ 记住：**依赖版本号永远写死精确版本，升级交给 Renovate / Dependabot 提 PR 走测试**。
### 第 20 课 `【进阶精通】` 亲手排查 1 次依赖版本冲突并跑通 `./gradlew check`

学构建工具最怕“看懂了命令，真出报错就抓瞎”。这个通关实验让你亲手演练一次真实一线救火现场：**故意制造冲突 → 精准侦察 → 优雅排雷 → 全量门禁通关**！
1. 用 `gradle init`（或直接用下方附录 C 模板）建一个 Java 21 Kotlin DSL 工程；
2. 引入一个带旧传递依赖的库（或同时声明两个版本的 `slf4j-api` / `jackson-databind`）；
3. 敲 `./gradlew dependencyInsight` 亲眼看到 `old -> new` 的冲突仲裁记录；
4. 用 `exclude(...)` 或 `platform(...)` BOM 统一锁定版本，再补一条 JUnit 5 测试验证运行时版本正确；
5. 最后执行 **`./gradlew clean check`**，看到绿色 `BUILD SUCCESSFUL` 且测试 100% 通过即正式出师。

```bash
# 完整通关排查与验收四连击：
./gradlew --version
./gradlew dependencyInsight --dependency jackson-databind --configuration runtimeClasspath
./gradlew clean check --info    # check 会一并触发 test 与各类静态检查任务
```


**新手最容易踩的坑**：只跑了 `./gradlew assemble`（只打产物、**不跑任何测试和静态检查**）就宣布构建通过！记住 Gradle 里的验收黄金命令永远是 **`./gradlew check`** 或 **`./gradlew build`**，Maven 里则是 **`mvn clean verify`**。

#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：从一份可验证的 Maven 父 POM 起步，再用 Gradle Version Catalog 与 BOM 约束收敛传递依赖，解决 `lib`、`app` 两模块里的版本冲突并打通可复现构建门禁。

**Lv1｜零基础最小版**

**要求**：Apache Maven 3.9+、JDK 21（JDK 17 也能执行 `validate`）。先建目录：

```powershell
mkdir build-conflict-lab
cd build-conflict-lab
```

保存为 `pom.xml`。这里不靠某个模块偷偷 `force`，而是在父层统一声明依赖版本，让子模块继承同一组坐标：

```xml
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
  <modelVersion>4.0.0</modelVersion>
  <groupId>demo.build</groupId>
  <artifactId>conflict-parent</artifactId>
  <version>1.0.0</version>
  <packaging>pom</packaging>

  <properties>
    <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
    <maven.compiler.release>21</maven.compiler.release> <!-- 统一 Java 21 release，开发和 CI 不依赖各自本机 JDK -->
    <jackson.version>2.18.2</jackson.version>
    <guava.version>33.4.0-jre</guava.version>
  </properties>

  <dependencyManagement> <!-- 父 POM 只约束版本，子模块不重复指定依赖版本 -->
    <dependencies>
      <dependency>
        <groupId>com.fasterxml.jackson.core</groupId>
        <artifactId>jackson-databind</artifactId>
        <version>${jackson.version}</version> <!-- 通过属性集中管理版本，升级时只改一处 -->
      </dependency>
      <dependency>
        <groupId>com.google.guava</groupId>
        <artifactId>guava</artifactId>
        <version>${guava.version}</version>
      </dependency>
      <dependency>
        <groupId>org.junit.jupiter</groupId>
        <artifactId>junit-jupiter</artifactId>
        <version>5.11.4</version>
        <scope>test</scope>
      </dependency>
    </dependencies>
  </dependencyManagement>

  <build>
    <pluginManagement> <!-- 固定编译器插件版本，避免插件漂移改变构建结果 -->
      <plugins>
        <plugin>
          <groupId>org.apache.maven.plugins</groupId>
          <artifactId>maven-compiler-plugin</artifactId>
          <version>3.13.0</version>
        </plugin>
      </plugins>
    </pluginManagement>
  </build>
</project>
```

**运行**：

```powershell
mvn -q validate
if ($LASTEXITCODE -eq 0) { Write-Output "POM_OK" }
```

**预期输出**：

```text
POM_OK
```

**真实报错**：把 `<module>lib</module>` 加进父 POM 却没有创建 `lib/pom.xml`，Maven 会报 `Child module <项目绝对路径>\lib of <项目绝对路径>\pom.xml does not exist`。原因是聚合模块在 `validate` 前就解析模块目录；**修法**：要么同时创建子模块 POM 并声明 `<parent>`，要么先删除 `<modules>`，等目录骨架齐全再启用聚合。

**Lv2｜进阶升级**

**目录**（Gradle 8.10+ 侧以共享 catalog 约束版本，模块只声明需要什么）：

```text
build-conflict-lab/
├── settings.gradle.kts
├── gradle.properties
├── lib/build.gradle.kts
├── app/build.gradle.kts
└── docs/dependency-report.md
```

把下面保存为 `settings.gradle.kts`，它集中声明插件仓库、模块与内联 Version Catalog；再把 `org.gradle.configuration-cache=true` 写进 `gradle.properties`，用锁文件固化版本，保证同一提交在不同机器上选中同一依赖：

```kotlin
pluginManagement {
    repositories {
        gradlePluginPortal()
        mavenCentral()
    }
}

rootProject.name = "build-conflict-lab"
include("lib", "app")

dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS) // 禁止子项目私加仓库，确保依赖来源统一可审计
    repositories { mavenCentral() }
    versionCatalogs {
        create("libs") { // 把所有依赖坐标集中在版本目录，模块只引用别名
            version("jackson", "2.18.2") // 版本号只声明一次，坐标和模块引用共享同一事实源
            version("guava", "33.4.0-jre")
            library("jackson-databind", "com.fasterxml.jackson.core", "jackson-databind")
                .versionRef("jackson") // 库坐标引用版本键，杜绝同一 Jackson 出现多个版本
            library("guava", "com.google.guava", "guava").versionRef("guava")
        }
    }
}
```

在 `app/build.gradle.kts` 使用 `implementation(libs.jackson.databind)`，在 `lib/build.gradle.kts` 使用 `api(libs.guava)`；若冲突仍存在，用 `resolutionStrategy.force` 仅限定位到确切原因后短期止血，长期把兼容版本写回 catalog。用 `./gradlew dependencyInsight --dependency jackson-databind -c runtimeClasspath` 查看“谁带进来”，不要凭猜测删依赖。

**Lv3｜准上线加固**

- Gradle/Maven 仓库凭据只从 `.env.example` 对应的环境变量或 CI Secret 读取，`.gitignore` 排除 `local.properties`、`.gradle/`、`target/` 与签名文件；仓库 URL 固定 HTTPS。
- 构建日志附 `build_id`、提交 SHA 和触发人，开启 `--scan` 前必须脱敏环境；发布产物生成校验和并上传制品库，健康检查脚本验证下载后的 `/healthz`。
- 依赖下载与构建设置总超时；发布任务按 `build_id` 幂等，网络失败按指数退避且不重复发布同一版本；收到 `SIGTERM` 时停止派发新构建并等待当前归档完成。
- 锁定 Maven/Gradle 插件和依赖版本，启用依赖校验与许可证白名单；禁止未知仓库和动态版本 `+`，构建脚本不执行外部输入，发布令牌只授予目标仓库最小权限。
- CI 固定 Maven/Gradle 与 JDK 21 版本，执行 `clean check dependencyLock`；配置缓存若失败先定位不可序列化任务，不直接全局关闭校验；制品带版本与 SHA，保留上一版用于回滚。
- **验收 1**：`mvn -q validate` 返回 0；`./gradlew dependencyInsight` 中 `jackson-databind` 只保留一个版本且来源能追到 catalog。**验收 2**：连续两次 `./gradlew clean check --configuration-cache` 第二次命中缓存，归档 SHA-256 一致。
- **简历**：示例目标：统一 6 个模块的 Maven/Gradle 依赖，传递冲突降至 0，开启配置缓存后构建时间下降 35%。

## 附录
### 附录：速查表与自查清单（合并）

#### 附录 A Maven vs Gradle 常用命令对照
| 动作 | Maven | Gradle |
| --- | --- | --- |
| 清理编译打包 | `mvn clean package` | `./gradlew clean build` |
| 仅跑测试 | `mvn test` | `./gradlew test` |
| 查依赖树 | `mvn dependency:tree` | `./gradlew dependencies` |
| 跳过测试打包 | `mvn package -DskipTests` | `./gradlew assemble -x test` |

#### 附录 B 5 大高频构建坑点
1. 网络超时卡死下载 → 检查官方/可信 HTTPS 镜像配置与 JDK 版本。
2. 工程路径带中文/空格导致 Windows 构建异常。
3. 多版本 JDK 混装，`JAVA_HOME` 指向错误版本。
4. 依赖冲突触发运行时 `NoSuchMethodError`。
5. 把下载残缺的 `.lastUpdated` 缓存留着不清理重试。

### 附录 C Groovy DSL 与 Kotlin DSL 逐块对照（`build.gradle` ↔ `build.gradle.kts`）

> **一句话结论**：Gradle 支持两种写脚本的语言 —— **Groovy DSL** 写在 `build.gradle` / `settings.gradle` 里，**Kotlin DSL** 写在 `build.gradle.kts` / `settings.gradle.kts` 里。两者调用的是同一套 Gradle API、产出完全一样的构建结果，区别只在「语言语法」和「类型检查时机」：Groovy 是动态语言，写错名字要到执行时才报；Kotlin 是静态语言，IDE 里就能标红。**同一模块二选一，不同模块可以各自不同。**

#### 一、同一份 JVM 模块脚本，两种写法全文对照

```groovy
// build.gradle（Groovy DSL）—— 一个 JVM 库/应用的完整脚本
plugins {
    id 'java'                                               // Java 编译插件，提供 compileJava / jar 等任务
    id 'org.jetbrains.kotlin.jvm' version '1.9.24'          // Kotlin 编译插件，版本必须显式写
}

group = 'com.example'      // 坐标的 group（发布到仓库时用）
version = '1.2.0'          // 坐标的版本号

repositories {
    mavenCentral()         // 依赖从 Maven 中央仓库下载
}

dependencies {
    implementation 'com.google.guava:guava:33.2.0-jre'              // 编译+运行都需要的依赖
    testImplementation 'org.junit.jupiter:junit-jupiter:5.10.2'     // 只在单元测试里可见
}

tasks.named('test') {      // 拿到内置的 test 任务并追加配置
    useJUnitPlatform()     // 让测试跑在 JUnit 5 平台上（不开这行 JUnit5 测试不会执行）
}

def buildStamp = new Date().format('yyyyMMdd')   // Groovy 动态变量：今天日期当版本戳

tasks.register('hello') {  // 自定义任务 hello
    doLast {               // 任务执行阶段（不是配置阶段）才跑
        println "hello from Groovy, build $buildStamp"   // 双引号才能插值 $buildStamp
    }
}
```


```kotlin
// build.gradle.kts（Kotlin DSL）—— 与上面等价，差别在语法与类型
plugins {
    java                                                    // 官方核心插件可以直接当函数调
    kotlin("jvm") version "1.9.24"                          // Kotlin JVM 插件有简写形式 kotlin("jvm")
}

group = "com.example"      // 必须用 =，否则语法错误
version = "1.2.0"

repositories {
    mavenCentral()
}

dependencies {
    implementation("com.google.guava:guava:33.2.0-jre")             // 必须带括号
    testImplementation("org.junit.jupiter:junit-jupiter:5.10.2")
}

tasks.named<Test>("test") {  // 必须写泛型：告诉编译器这个任务的类型是 Test
    useJUnitPlatform()       // 同上，启用 JUnit 5
}

val buildStamp = java.time.format.DateTimeFormatter.ofPattern("yyyyMMdd")
    .format(java.time.LocalDate.now())  // 不把线程不安全的旧 SimpleDateFormat 放进共享构建逻辑

tasks.register("hello") {
    doLast {
        println("hello from Kotlin, build $buildStamp")   // 字符串模板同样支持 $变量
    }
}
```


#### 二、逐项差异速查表

| 位置 | Kotlin DSL（`.kts`） | Groovy DSL | 关键点 |
| --- | --- | --- | --- |
| 应用插件（旧式） | `apply(plugin = "java")` | `apply plugin: 'java'` | 新代码统一用 `plugins { }` 块 |
| 插件块 | `id("java")` / `kotlin("jvm") version "1.9.24"` | `id 'java'` / `id 'org.jetbrains.kotlin.jvm' version '1.9.24'` | Kotlin 侧有 `kotlin("...")` 简写 |
| 属性赋值 | `group = "com.example"` | `group 'com.example'` 或 `group = 'com.example'` | Groovy 两种都行，Kotlin **必须 `=`** |
| 依赖声明 | `implementation("组:名:版")` | `implementation '组:名:版'` | 括号 + 双引号 vs 可省括号 + 单引号 |
| BOM 平台 | `implementation(platform("org.springframework.boot:spring-boot-dependencies:3.2.5"))` | `implementation platform('org.springframework.boot:spring-boot-dependencies:3.2.5')` | Groovy 里 `platform` 是方法调用，别漏空格 |
| 定义任务 | `tasks.register("hello") { }` | `tasks.register('hello') { }` 或 `task hello { }` | 推荐 `register`（懒加载）；`task` 是老写法 |
| 任务动作 | `doLast { }` / `doFirst { }` | `doLast { }` | 老的 `task x << { }` 在 Gradle 5 已删除，别再抄老博客 |
| 任务类型 | `tasks.register<Delete>("clean2") { delete("build") }` | `task clean2(type: Delete) { delete 'build' }` | Kotlin 用泛型指定类型 |
| 修改已有任务 | `tasks.named<Test>("test") { useJUnitPlatform() }` | `tasks.named('test') { useJUnitPlatform() }` | Kotlin 必须写类型参数 |
| 扩展属性 | `val code: Int by extra(1)` / `extra["code"] = 1` | `ext.code = 1` | Groovy 用 `ext` 命名空间 |
| 读项目属性 | `project.findProperty("env") as String?` | `project.findProperty('env')` | Kotlin 要显式转型 |
| 判断属性存在 | `project.hasProperty("ci")` | `project.hasProperty('ci')` | 用法一致 |
| 变量声明 | `val` / `var`（有类型） | `def`（动态） | Groovy 的 `def` 是「什么都能装」 |
| 字符串插值 | `"版本 $version"` | `"版本 $version"`（单引号不插值） | Groovy 单引号是纯字面量 |
| 条件判断 | `if (isCi) { }` | `if (isCi) { }` | 基本一致 |
| 遍历集合 | `list.forEach { println(it) }` | `list.each { println it }` | Groovy 用 `each` |
| 创建配置块 | `create("release") { }` / `getByName("release")` | `release { }` / `signingConfigs.release` | 动态属性在 Kotlin 里不存在 |
| `settings` 引入模块 | `include(":app", ":core")` | `include ':app', ':core'` | 文件名也要跟着改为 `.kts` |
| 版本目录 | `implementation(libs.guava)`（两种都支持） | 同左 | 见第七节 |

#### 三、三个必须理解的语义差异（不是语法糖的问题）

- **1）Groovy 的「属性赋值」其实是方法调用。** `compileSdk 34` 在 Groovy 里等价于调一个叫 `compileSdk(34)` 的方法，靠 Gradle 的动态代理接住；Kotlin DSL 没有这种魔法，属性就是属性，**必须 `compileSdk = 34`**，少了 `=` 直接编译报错。
- 同理布尔属性在 Android 插件里带 `is` 前缀（`isMinifyEnabled`），这是从 Groovy 迁移时最高频的报错来源。

**2）Groovy 的 `def` 不做类型检查。** `def v = "1.0"` 后面误写成 `v.lengh()` 也能通过脚本编译，跑构建时才炸；Kotlin 里 `val v = "1.0"` 打错立刻标红。这是 Kotlin DSL 最大的收益。

**3）Kotlin DSL 的脚本要编译。** 首次配置会有额外开销（脚本编译），之后走缓存；换来的是 IDE 补全、跳转、重构都能用。**配置缓存（configuration cache）在 `.kts` 上更稳**，因为强类型脚本不会在配置阶段做动态查找。

#### 四、扩展属性：`ext` 与 `extra` 的对应写法

项目里常见的「把版本号集中到一处」的写法：

```groovy
// Groovy
ext {                                  // ext = 往项目对象上挂自定义属性，全工程可读
    compileSdk = 34                    // 属性名随便取
    minSdk = 24
    roomVersion = '2.6.1'
}
// 使用
android { compileSdk compileSdk }      // 注意：名字相同容易绕晕，实际读的是 ext 里的 compileSdk
dependencies { implementation "androidx.room:room-runtime:$roomVersion" }  // 双引号才能插值
```


```kotlin
// Kotlin DSL
val compileSdkVersion: Int by extra(34)        // by extra：把值托管到 extra 属性里
val minSdkVersion: Int by extra(24)            // 必须写类型，否则读的时候要强转
val roomVersion: String by extra("2.6.1")
// 使用
android { compileSdk = compileSdkVersion }     // 读出来直接用，带类型
dependencies { implementation("androidx.room:room-runtime:$roomVersion") }
```


> **更推荐的做法**：别用 `ext`/`extra` 到处传变量，直接上**版本目录** `gradle/libs.versions.toml`，两种 DSL 都支持，而且 IDE 能补全：

```toml
# gradle/libs.versions.toml
[versions]
room = "2.6.1"                                            # 版本只写一次，下面引用它
[libraries]
room-runtime = { module = "androidx.room:room-runtime", version.ref = "room" }  # version.ref 指向上面的键
```


```kotlin
// 两种 DSL 写法完全一样
dependencies { implementation(libs.room.runtime) }        // libs.<别名>，IDE 能补全、改版本不用动代码
```


#### 五、多模块 `settings.gradle` 的对照

```groovy
// settings.gradle
rootProject.name = 'demo'                              // 根工程名
include ':app', ':core', ':feature:login'              // 三个模块：:feature:login 对应磁盘 feature/login/
```


```kotlin
// settings.gradle.kts
rootProject.name = "demo"                              // 双引号
include(":app", ":core", ":feature:login")             // 括号 + 逗号，模块路径写法完全一致
```


注意：`settings` 文件与各模块的 `build` 文件**必须成对切换**（`settings.gradle.kts` 配 `build.gradle.kts`），只改一半会出现「模块找不到」的怪错。

#### 六、从 Groovy 迁到 Kotlin DSL 的 7 步

1. **先备份**：整个工程打个压缩包或 Git 建分支，改坏了能回。
2. **从 `settings` 开始**：`settings.gradle` → `settings.gradle.kts`，只改文件名与 `include` 括号，跑一次 `gradlew help` 确认能识别模块。
3. **改根 `build`**：`build.gradle` → `build.gradle.kts`，`plugins { }` 加括号与双引号，属性加 `=`。
4. **一个模块一个模块改**：别一次全改，改完一个就 `gradlew :app:assembleDebug` 验一次。
5. **处理动态访问**：所有 `xxx.yyy` 形式的动态属性（`signingConfigs.release`、`productFlavors.free`）改成 `getByName("...")` 或 `create("...")`。
6. **修类型报错**：`tasks.named<Test>("test")` 补泛型；`findProperty` 补 `as String?`；`proguardFiles` 补括号。
7. **全量验证**：`gradlew clean build --warning-mode all`，再跑一次 `gradlew help --configuration-cache` 看配置缓存是否兼容。

> **半自动方案**：`gradle init` 在交互式向导里能把现有 Groovy 脚本转成 Kotlin DSL，但只处理标准结构，自定义任务与复杂插件配置仍需手工核对，转完必须逐行 diff。

#### 七、什么时候继续用 Groovy

- 老工程稳定运行、团队没人熟 Kotlin：**不必强行迁**，Groovy 完全是被支持的官方 DSL。
- 需要在脚本里写大量「动态拼装」逻辑（读环境变量拼任务名、反射式配置）：Groovy 的灵活性更省事。
- 其它情况（新项目、要给团队看、要 IDE 强校验）：选 Kotlin DSL。

> **自测 3 问**：① `compileSdk 34` 在 `.kts` 里为什么报错？（答：Kotlin 没有「省略 `=` 的赋值」，必须 `compileSdk = 34`）② `signingConfigs.release` 在 `.kts` 里该怎么写？（答：`signingConfigs.getByName("release")`）③ 老的 `task hello << { }` 为什么不能用了？（答：`<<` 操作符在 Gradle 5 被移除，改用 `doLast { }`）

#### 附录 D：可直接复制使用的 `pom.xml`、`build.gradle.kts` 与 `build.gradle` 模板

#### R3 定向补强 · maven-gradle-build-course

##### 反适用边界：什么时候不要用
- 只有一个源码文件和几个依赖的小练习，直接 `javac` 或 IDE 运行更快，不应先设计多模块聚合工程。 团队没有独立发布边界时，拆成十几个 Maven 模块只会把一次改动变成跨仓联调；先按部署单元与所有权拆分。
- Gradle 的配置缓存也不会自动修正可变的构建逻辑，插件读取环境变量、动态时间戳前必须先确认是否破坏缓存与可重现性。 不要用“跳过测试”解决环境依赖，改用一个明确定义的测试标签或独立不稳定的部署任务；生产发布必须继续要求制品校验与可追溯版本。

##### 最小实践闭环：一次可重建的依赖升级
- 选一个示例服务，先在 Wrapper 与原锁文件下记录 Java 版本、已解析依赖图、测试结果和制品校验和。 把单个日志或序列化依赖升级一个小版本，规则是先看官方迁移说明，再运行编译与测试，最后启动一次真实端口冒烟。
- 若冲突出现的版本不在直接声明中，用依赖树和 Gradle `dependencyInsight` 找路径，通过平台 BOM 或排除冲突解决，不逐个加“碰巧有效”的版本。 完成证据包含命令、依赖差异、失败再修复记录、制品哈希和回滚命令；在全新目录删除本机缓存后仍能构建，才算闭环。

### 1. Maven 核心 `pom.xml` 与高频命令
```xml
<project xmlns="http://maven.apache.org/POM/4.0.0">
  <modelVersion>4.0.0</modelVersion>
  <groupId>com.example</groupId>
  <artifactId>demo-app</artifactId>
  <version>1.0.0</version>
  <properties>
    <maven.compiler.release>21</maven.compiler.release>
    <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
  </properties>
  <dependencies>
    <dependency>
      <groupId>org.junit.jupiter</groupId>
      <artifactId>junit-jupiter</artifactId>
      <version>5.11.0</version>
      <scope>test</scope>
    </dependency>
  </dependencies>
</project>
```

```bash
mvn clean test -DskipTests=false              # 清理并跑单测
mvn dependency:tree -Dincludes=com.fasterxml* # 精准定位依赖冲突谁拉进来的！
mvn package -DskipTests                       # 快速打 Jar（提交 CI 前必须跑测试！）
```


### 2. Gradle Kotlin DSL（`build.gradle.kts`）核心结构
```kotlin
plugins {
    java
    application
}
java {
    toolchain { languageVersion.set(JavaLanguageVersion.of(21)) }
}
repositories { mavenCentral() }
dependencies {
    testImplementation(platform("org.junit:junit-bom:5.11.0"))
    testImplementation("org.junit.jupiter:junit-jupiter")
}
tasks.test { useJUnitPlatform() }
application { mainClass.set("com.example.Main") }
```

```bash
./gradlew --version                           # 优先用 Wrapper！团队零版本差异
./gradlew check --info                        # 构建 + 完整测试校验
./gradlew dependencies --configuration runtimeClasspath
```


### 3. Gradle Groovy DSL（`build.gradle`）同款结构

```groovy
plugins {
    id 'java'
    id 'application'
}
java {
    toolchain { languageVersion = JavaLanguageVersion.of(21) }
}
repositories { mavenCentral() }
dependencies {
    testImplementation platform('org.junit:junit-bom:5.11.0')
    testImplementation 'org.junit.jupiter:junit-jupiter'
}
tasks.named('test') { useJUnitPlatform() }
application { mainClass = 'com.example.Main' }
```


和上面第 2 节逐行对照看：结构完全一样，差别只在括号、引号和 `=`。**Android 项目里 `app` 模块的完整双版本（含签名、多渠道、packaging）**见 [《Android 应用开发入门到 Jetpack Compose 实战》](../android-app-zero-to-pro/Android应用开发入门到JetpackCompose实战教程.html) 的**附录 D**。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. 依赖冲突报 `NoSuchMethodError` 时别盲删重装！Maven 用 **`mvn dependency:tree -Dverbose`**、Gradle 用 **`./gradlew dependencies`** 3 秒抓出是谁带进了老版本 jar。
2. 团队永远提交并使用 **`./mvnw` / `./gradlew` Wrapper**，杜绝“我电脑 3.8 能过你 3.9 炸了”。
3. Maven 本地下载断网留下 `.lastUpdated` 残文件会死活不重试——清理掉对应目录再 `-U` 强制刷新即可。

### 二、新人最常「交学费」常见问题与排查顺序
> ⚠️ 常见问题：jar 包冲突线上报 `NoSuchMethodError`、`mvn clean package` 漏 `-DskipTests` 与生产依赖错乱、Gradle 代理拉包卡死半小时。排查顺序：① 跑 `mvn dependency:tree -Dincludes=冲突包` 或 `gradle dependencies` 找双版本来源；② 用 `<exclusions>` 剔除老版本或 BOM 统一锁定；③ 国内镜像写进 `settings.xml`/`init.gradle`。

### 三、随身工具箱与老手组合口诀
- Maven Helper 插件（IDEA 可视化一键查看与 Exclude 冲突依赖）
- Gradle Build Scan（`--scan` 精准定位哪一步构建拖慢 60 秒）
- Renovate / Dependabot（自动安全提 PR 升级依赖与 CVE 补丁）

> **组合用法口诀**：多模块项目用 `<dependencyManagement>` / Version Catalog 集中锁版本 → 提交前跑 `./gradlew build` 或 `mvn verify` → CI 开启依赖缓存。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
| **`JDK`** | Java Development Kit | Java 开发工具包（含编译器和运行时） |
| **`BOM`** | Bill of Materials | 物料清单：造产品所需的全部零件规格与数量表 |
| **`NDK`** | Native Development Kit | 在 Android 里编译 C/C++ 原生库的工具包 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`SDK`** | Software Development Kit | 软件开发工具包：打包好可直接调用的代码库与文档 |
| **`PR`** | Pull Request | 合并请求：提交代码前请队友审查改动再合入主分支 |
| **`JVM`** | Java Virtual Machine | Java 虚拟机：把字节码翻译给不同系统运行 |
| **`HTTPS`** | HTTP Secure | 加了 TLS 锁的加密网页协议，防窃听防篡改 |
| **`APK`** | Android Package | Android 应用安装包（`.apk`） |
| **`XML`** | eXtensible Markup Language | 尖括号成对标签的结构化数据格式（Android 布局常用） |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`JNI`** | Java Native Interface | 让 Java/Kotlin 与 C/C++ 原生库互相调用的桥梁 |
| **`CVE`** | Common Vulnerabilities and Exposures | 全球公开漏洞编号（如 `CVE-2024-xxxx`） |


### 精通级毕业验收项目与交付标准（Maven 与 Gradle 构建工具实战（Java / Kotlin 专属））

- **综合实战任务**：用本课语言实现一个小型可编译、可测、带清晰内存/错误边界的命令行工具。核心检验术语：`IDE`、`JDK`、`BOM`、`NDK`。
- **安全与边界红线**：锁定工具链版本并记录跨平台差异。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 开启严格编译/静态检查零高危告警，能解释关键数据结构与复杂度代价 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 只抄语法片段能跑就行，遇到空指针、越界或并发竞争就崩 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
