# Maven 与 Gradle 构建工具实战（Java / Kotlin 专属）（20 课 + 2 附录）

> **官方下载与权威文档直链**（适配基线：`Maven 3.9 · Gradle 8.x Kotlin DSL` · 核验 `2026-12`）：[Apache Maven 官网](https://maven.apache.org/) · [Gradle 官方文档](https://docs.gradle.org/) · [Maven Central 搜索](https://central.sonatype.com/)
> *安全提示：所有依赖坐标与仓库镜像仅认准官方 `https://` Maven Central 或可信高校/云厂商 HTTPS 镜像，切勿使用不明来历私服！*

> **课程拆分说明**：因为 **Git 是全语言通用技能**，而 Maven / Gradle 主要服务 **Java / Kotlin / Android** 生态，现已拆分为独立课程！通用 Git 请看 [《Git 版本控制实战》](../git-maven-gradle-course/Git_Maven_Gradle_零基础到协作教程.html)。

## 阶段一：构建工具与 Maven 核心（第 1–10 课）
### 第 1 课 `【核心必学】` 为什么不能手动到处复制 `.jar` 包？
构建工具帮你自动管：**下载依赖 + 解决传递依赖 + 编译打包 + 跑测试 + 生成可发布产物！**
### 第 2 课 `【核心必学】` 依赖坐标三要素：`groupId : artifactId : version`
### 第 3 课 `【核心必学】` 本地仓库、`settings.xml` 与官方/镜像加速
三端本地缓存位置：Windows `%USERPROFILE%\.m2\repository`；macOS/Linux `~/.m2/repository`。
### 第 4 课 `【核心必学】` Maven 三套生命周期与高频命令
`clean`（清旧产物）→ `compile` → `test` → `package`（打 jar/war）→ `install`（装本地仓库）；常用 `mvn clean package -DskipTests`（**提醒：正式发布前必须跑测试！**）。
### 第 5 课 `【核心必学】` 依赖作用域 `scope`（`compile / provided / runtime / test`）
测试框架 JUnit 必须放 `<scope>test</scope>`，防打进生产胖包！
### 第 6 课 `【核心必学】` **排错绝技：依赖冲突与 `mvn dependency:tree`**
遇 `NoSuchMethodError` / `ClassNotFoundException`，90% 是传递依赖引入了两个不同版本！用 **`dependency:tree -Dincludes=...`** 一秒揪出罪魁祸首并用 `<exclusions>` 或 `<dependencyManagement>` 锁定！
### 第 7 课 `【核心必学】` 多模块父子工程（`pom` 聚合与继承）
### 第 8 课 `【核心必学】` **`mvnw`（Maven Wrapper）**：统一全团队构建版本
### 第 9 课 `【核心必学】` 可执行 Fat Jar（Spring Boot Maven Plugin）
### 第 10 课 `【核心必学】` `SNAPSHOT` vs `RELEASE` 与私服概念

<details>
<summary>自测：项目启动突然报 NoSuchMethodError（但本地编译明明没报错），最先应该敲什么 Maven 命令？</summary>
mvn dependency:tree，排查是否因为间接传递依赖混入了旧版本 jar 覆盖了新版类方法签名。
</details>

## 阶段二：Gradle Kotlin DSL 与排错实战（第 11–20 课）
### 第 11 课 `【核心必学】` Maven vs Gradle 怎么选？
传统企业 Java/Spring Cloud 多用 **Maven**（规范死板稳定）；**Android、Kotlin、KMP 与复杂定制多模块** 绝对首选 **Gradle**（构建脚本可编程 + 增量缓存极快！）。
### 第 12 课 `【核心必学】` 读懂 `build.gradle.kts` 与 `settings.gradle.kts`
### 第 13 课 `【核心必学】` **`./gradlew` Wrapper 铁律**
永远优先执行工程自带的 **`./gradlew build`（Win: `gradlew.bat build`）**，别乱用本机全局安装的 Gradle 版本！
### 第 14 课 `【核心必学】` `implementation` vs `api` vs `compileOnly` vs `testImplementation`
多模块项目优先 **`implementation`**，不泄漏内部依赖且增量编译快得多！
### 第 15 课 `【核心必学】` 版本目录（Version Catalog：`libs.versions.toml`）
现代 Android/Kotlin 统一集中管理依赖版本号的标准写法！
### 第 16 课 `【核心必学】` 排查 Gradle 依赖冲突：`./gradlew dependencies`
### 第 17 课 `【核心必学】` 构建缓存与提速技巧（`--build-cache` / Daemon）
### 第 18 课 `【核心必学】` Android `externalNativeBuild` / CMake 衔接直觉
### 第 19 课 `【核心必学】` CI/CD 依赖缓存与锁版本复现
### 第 20 课 `【通关实战】` 亲手排查 1 次依赖版本冲突并跑通 `./gradlew check`

<details>
<summary>自测：在克隆别人的 Gradle/Android 开源项目时，为什么应该用 ./gradlew 而不是全局 gradle 命令？</summary>
项目可能依赖特定 Gradle 版本特性，使用自带 Wrapper 能确保所有人与 CI 环境运行完全一致的构建版本，避免神秘兼容报错。
</details>

## 附录
### 附录 A Maven vs Gradle 常用命令对照
| 动作 | Maven | Gradle |
| --- | --- | --- |
| 清理编译打包 | `mvn clean package` | `./gradlew clean build` |
| 仅跑测试 | `mvn test` | `./gradlew test` |
| 查依赖树 | `mvn dependency:tree` | `./gradlew dependencies` |
| 跳过测试打包 | `mvn package -DskipTests` | `./gradlew assemble -x test` |

### 附录 B 5 大高频构建坑点
1. 网络超时卡死下载 → 检查官方/可信 HTTPS 镜像配置与 JDK 版本。
2. 工程路径带中文/空格导致 Windows 构建异常。
3. 多版本 JDK 混装，`JAVA_HOME` 指向错误版本。
4. 依赖冲突触发运行时 `NoSuchMethodError`。
5. 把下载残缺的 `.lastUpdated` 缓存留着不清理重试。

## 附录 C：可直接复制使用的 `pom.xml` 与 `build.gradle.kts` 模板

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

<details>
<summary>自测：团队项目里为什么强烈推荐用 ./gradlew 或 ./mvnw Wrapper 脚本，而不是让每人本机自己装全局 Gradle/Maven？</summary>
Wrapper 会把项目精确锁定的构建工具版本记录在配置文件中并自动下载一致版本，彻底消除“我电脑能打包、同事电脑报错版本不兼容”的经典环境事故。
</details>

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 依赖冲突报 `NoSuchMethodError` 时别盲删重装！Maven 用 **`mvn dependency:tree -Dverbose`**、Gradle 用 **`./gradlew dependencies`** 3 秒抓出是谁带进了老版本 jar！
2. 团队永远提交并使用 **`./mvnw` / `./gradlew` Wrapper**，杜绝“我电脑 3.8 能过你 3.9 炸了”。
3. Maven 本地下载断网留下 `.lastUpdated` 残文件会死活不重试——清理掉对应目录再 `-U` 强制刷新即可！

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：jar 包冲突线上报 `NoSuchMethodError`、`mvn clean package` 漏 `-DskipTests` 与生产依赖错乱、Gradle 代理拉包卡死半小时。救火顺序：① 跑 `mvn dependency:tree -Dincludes=冲突包` 或 `gradle dependencies` 找双版本来源；② 用 `<exclusions>` 剔除老版本或 BOM 统一锁定；③ 国内镜像写进 `settings.xml`/`init.gradle`。

### 三、随身工具箱与老手组合口诀
- Maven Helper 插件（IDEA 可视化一键查看与 Exclude 冲突依赖！）
- Gradle Build Scan（`--scan` 精准定位哪一步构建拖慢 60 秒）
- Renovate / Dependabot（自动安全提 PR 升级依赖与 CVE 补丁）

> **组合用法口诀**：多模块项目用 `<dependencyManagement>` / Version Catalog 集中锁版本 → 提交前跑 `./gradlew build` 或 `mvn verify` → CI 开启依赖缓存。

### 四、「一招验真」带徒弟自检
- **通关动作**：用一条命令查出当前项目某个传递依赖（如 `jackson-databind` 或 `slf4j-api`）到底是谁引进来的、实际生效的是哪一个版本。
