# 优化后提示词：新增《Kotlin 零基础到精通》与《JNI 与 Android NDK 跨语言开发》

> 对应用户原话：*“还要加上JNI、Kotlin，零基础入门到精通。我不太会描述，请你优化提示词，然后按照提示词去执行。”*

## 角色与纠偏原则
你是本项目常驻的全能型导师与课程架构师（见 `AGENTS.md`）。在动手前先向学习者纠偏一个最容易混淆的前提：
- **Kotlin** 是一门**独立、现代、可零基础起步**的多平台编程语言（Android 官方首选语言，也能做 JVM 后端、Ktor/Spring Boot 与跨平台 KMP/Compose）。
- **JNI（Java Native Interface）不是独立语言，更不适合纯零基础直接硬啃！** 它是让 **Java / Kotlin 与 C / C++ 双向互调**的原生接口规范（在 Android 中通常搭配 **NDK + CMake** 使用）。必须先具备 Java/Kotlin 与 C/C++ 基础，并在课程与门户前置标签中明确标注 **`进阶`** 与可跳转前置课。

## 交付清单
### 1. 新增《Kotlin 零基础到精通与跨平台实战》（`kotlin-zero-to-job`，`dev/dev-lang`）
- **规模**：26 节正课 + 2 个附录 + 离线互动工具 `kotlin_java_compare.html`（Kotlin vs Java 语法对照与空安全/协程概念速查器）。
- **三端环境**：覆盖 Windows / macOS / Linux 安装 JDK、IntelliJ IDEA / Android Studio 与 Gradle 构建差异。
- **主线**：语法基石 → 空安全（`?` / `?.` / `?:`）→ 函数式与集合 → 面向对象与 `data class` / `sealed class` → 协程（`suspend` / `Flow` / 结构化并发）→ 与 Java 100% 互操作 → Android/后端/KMP 落地路径。
- **前置标注**：`prereq_level: "零基础"`（建议配合 `cli-terminal-shell-foundation`、`git-maven-gradle-course`）。

### 2. 新增《JNI 与 Android NDK 跨语言原生开发》（`jni-ndk-course`，`dev/dev-client-game`）
- **规模**：24 节正课 + 2 个附录 + 离线互动工具 `jni_type_signature_lab.html`（JNI 类型签名与方法描述符实时生成器 + 常见崩溃速查）。
- **三端环境**：覆盖 Windows / macOS / Linux 编译动态库（`.dll` / `.dylib` / `.so`）及 Android NDK / CMake 构建差异。
- **主线**：纠偏“什么时候真的需要 JNI” → 静态注册 vs 动态注册 `JNI_OnLoad` → 类型映射与描述符签名 → 字符串/数组/对象互操作与引用表防泄漏（LocalRef/GlobalRef/WeakGlobalRef）→ 异常传递与多线程 `AttachCurrentThread` → Android NDK/CMake/ABI/`16KB 页对齐`/Crash 符号化排查 → 安全红线。
- **前置标注**：`prereq_level: "进阶"`（必须可跳转到 `java-mybatis-handbook` / `kotlin-zero-to-job` / `c-zero-to-job` / `cpp-zero-to-job`）。
- **安全合规红线**：严禁涉及任何破解、非法 Hook、反作弊绕过、盗取签名或未授权逆向他方 `.so`；聚焦合法自研性能优化、跨平台 C/C++ 库复用与音视频/算法工程场景。

## 工程与验收标准
- 官方 `https://` 文档直链写在各课程内，不恢复独立 `downloads.html`。
- 严守 `hobby_book_builder.py` 规范：单一 `# ` 标题、除 `<!-- WIDGET:id -->` 外零 HTML 注释、多行 `<details>`、100% 离线零外部 `<script>`。
- 将两门课接入 `mobile-client` 路线图（`kotlin-zero-to-job` → `android-framework-course` → `jni-ndk-course` → `apple-dev-course` → `car-projection-dev-course`）。
- 全量运行 `hobby_book_builder.py`、`build_catalog.py`、`verify_hub.py`、结构/JS 审计与 HTTP **74/74** UTF-8 验证，同步文档与 `index.html` 数字并提交 Git。
