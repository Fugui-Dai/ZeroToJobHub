# 全站课程排序与零基础地基体检修复提示词

> 生成日期：`2026-12-29`
> 适用范围：`E:\ZeroToJobHub` 全部 32 个分类、374 门课程（跳过 17 门只读镜像正文的改动，但可调整镜像在分类中的排序位置）

---

## 优化版提示词（可直接复用）

> 请你以资深计算机与通识课程架构师、教材总编辑身份，对 `E:\ZeroToJobHub` 执行两项全站级审查与修复：
>
> ### 一、全站课程排序审查与重排（严守「前置先修在前」）
> 1. 逐一检查 32 个分类下的全部 374 门课程顺序，遵循 **「导论/原理 → 语言/底层基础 → 核心工具/框架 → 专项/实战项目 → 架构/调优/测试/上架 → 综合合集/镜像」** 的递进原则；
> 2. 消除所有明显的前置倒置（如：`JavaWeb` 在 `Java SE` 之前、`微信小程序` 在 `JavaScript` 之前、`向量库/OLAP/MongoDB` 在 `MySQL/PostgreSQL` 之前、`App 上架发布` 排在移动端第一课、`WireGuard` 在 `Linux` 之前、`STM32/PCB` 在 `嵌入式导论` 之前、`IoT 综合项目` 在 `IoT 全链路入门` 之前、`API 架构` 在 `WebSocket` 之后、`GD&T` 在 `模具/CNC` 之后、`品牌 VI` 在 `PS/AI` 之后、`财报/个人财务` 与 `宏观` 乱序等）；
> 3. **严禁修改任何课程 `slug` 或 `main_html` 文件名**；仅调整 `data/courses.manifest.json` 顺序（及必要时修正归属分类与分类说明文案），完成后重跑 `build_catalog.py`。
>
> ### 二、零基础地基完整度体检与补齐（以 Android 为样板并横扫核心课）
> 1. 围绕 **「零基础初学者能独立跑通且不缺前置概念」** 五大支柱逐课核查：
>    - **系统/引擎架构全景**（如 Android 五层架构 Linux Kernel/HAL/ART/Zygote/Framework、Flutter 三层、HarmonyOS 架构、React Fiber/Virtual DOM、JVM/JRE/JDK）；
>    - **版本演进与新旧兼容对照**（如 Android 版本与 API Level、AndroidX vs Support Library、JDK 8/17/21、Python/Go 模块演进）；
>    - **工程目录与构建文件全解**（如 Android `res/drawable-mdpi/hdpi/xhdpi/xxhdpi/xxxhdpi`、`values/`、`layout/`、`mipmap/`、`AndroidManifest.xml`、`settings.gradle.kts`、`build.gradle.kts`、`libs.versions.toml`、`gradle.properties`、`proguard-rules.pro`；前端 `package.json` + 目录树；Go `go.mod`）；
>    - **核心基础组件与机制导航**（如 Android `Intent`、布局控件、`RecyclerView`、`Fragment`、`BroadcastReceiver`、`ContentProvider`、运行时权限、`NotificationChannel`、`Service`（含 Bound/Foreground）、`OkHttp/Retrofit`）；
>    - **环境与排障入门**（安装、工具链、常见报错）。
> 2. 先输出真实客观的全站体检报告（不虚报、不掩盖薄弱课），**优先补齐缺口最大的 `android-app-zero-to-pro` 及核心开发基础课**；语言风格直白易懂、零口水话，严禁改动围栏代码块示例语义与安全红线；
> 3. 修改课程 Markdown 后，严格按 `hobby_book_builder.py` → `inject_illustrations.py` → `inject_placeholders.py` → `build_catalog.py` 重建并同步统计文档。
