# Android 应用开发入门到 Jetpack Compose 实战（24 课 + 2 附录）

> **权威官方文档**：[Android Developers 官方中文指南](https://developer.android.com/develop?hl=zh-cn) · [Jetpack Compose 官方教程](https://developer.android.com/compose?hl=zh-cn) · [Android Studio 官网下载](https://developer.android.com/studio?hl=zh-cn) · [Material 3 设计规范](https://m3.material.io/)
>
> **课程衔接定位**：本课专门填补 [《Kotlin 零基础到求职》](../kotlin-zero-to-job/Kotlin_零基础到精通与跨平台实战教程.html) 到 [《Android 自定义 View 精通》](../android-custom-view-course/Android自定义View精通_三大流程_事件分发_Canvas与Compose教程.html) 与 [《Android Framework 底层》](../android-framework-course/android_framework_course.html) 之间的应用开发断层！先做出能装在自己手机上跑的完整现代化 App，再向底层源码冲刺。

## 阶段一：环境搭建、项目骨架与生命周期（第 1–5 课）

### 第 1 课 `【核心必学】` Android Studio 零坑安装、Gradle 镜像与真机 USB 调试
> **大白话类比**：Android Studio 是造 App 的全自动车间，**Gradle** 是管原料采购和组装打包的厂长，**ADB（Android Debug Bridge）**是电脑连手机的数据线对讲机。

- **避坑 3 件套**：① 项目路径**严禁含中文或空格**；② Android SDK 与 Gradle 缓存尽量放容量充足的非系统盘（如 `D:\AndroidSDK`）；③ 真机连电脑在“开发者选项”开 USB 调试后，敲 `adb devices` 看到 `device`（不是 `unauthorized`）即通！

### 第 2 课 `【核心必学】` 一眼看懂现代 Android 项目目录与 `AndroidManifest.xml`
- `app/src/main/java`：Kotlin 业务代码。
- `app/src/main/res`：图标、图片、多语言字符串（`strings.xml`，硬编码中文到代码里以后做多语言会哭！）。
- `AndroidManifest.xml`：App 的**户口本**——声明有哪些页面、需要申请哪些权限（联网/相机/定位）、桌面图标和 App 名称。
- `build.gradle.kts`：管理最低支持系统版本（`minSdk`）、目标版本（`targetSdk`）和第三方依赖库。

### 第 3 课 `【核心必学】` Activity 生命周期深度直觉（附互动模拟器）
手机内存宝贵，系统随时可能因为切后台、来电话或旋转屏幕销毁重建你的页面。先在下面模拟器里点一遍 5 种场景，彻底记住为什么状态不能随便塞在 Activity 普通变量里：

> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `android_lifecycle_sim`。

### 第 4 课 `【核心必学】` Intent 页面跳转、深链（Deep Link）与运行时权限合规
- 显式 `Intent` 跳自己 App 内部页面；隐式 `Intent` 调起系统浏览器、拨号、分享面板。
- **权限隐私红线**：相机、定位、通讯录、相册等敏感权限**绝不能在 App 一打开时弹窗全要一遍**（应用商店直接拒审！），必须在用户点击对应功能那一刻再申请，并优雅处理用户点击“拒绝/不再询问”的兜底引导。

### 第 5 课 `【核心必学】` 线程铁律：为什么主线程（UI 线程）绝对不能联网或查大数据库？
> **大白话类比**：主线程每秒要画 60–120 帧画面，每帧预算只有 **8–16 毫秒**！如果在主线程里等 2 秒网络请求，界面会彻底冻住，超过 5 秒系统直接弹出 **ANR（Application Not Responding）崩溃弹窗**。一切耗时 I/O 一律放进 Kotlin 协程 `Dispatchers.IO`！

## 阶段二：Jetpack Compose 现代声明式 UI 精通（第 6–12 课）

### 第 6 课 `【核心必学】` 告别繁琐 XML：Jetpack Compose 声明式思维大白话
> **大白话类比**：传统 XML 像“自己手动擦黑板改数字（`textView.text = ...`）”，漏改一处界面就不同步；**Jetpack Compose** 像“Excel 公式”——你只管描述 `UI = f(State)`，只要数据 `State` 变了，Compose 自动只重绘变化的那一小块屏幕！

### 第 7 课 `【核心必学】` 三大基础布局积木：`Column / Row / Box` 与 `Modifier` 链式顺序坑
- `Column` 竖排、`Row` 横排、`Box` 叠罗汉（加角标/浮层）。
- **新手必踩坑——`Modifier` 顺序决定一切！**
  - `.padding(16.dp).background(Color.Blue)`：先留白再涂蓝（蓝色在里面，像外边距）。
  - `.background(Color.Blue).padding(16.dp)`：先涂蓝再留白（蓝色包着留白，像内边距）。

### 第 8 课 `【核心必学】` 状态（State）、`remember`、`rememberSaveable` 与状态提升
- 普通局部变量在 Compose 重组（Recomposition）时会重置；用 `remember { mutableStateOf(...) }` 跨重组保活，用 `rememberSaveable` 跨横竖屏旋转保活。
- **单向数据流（UDF）黄金原则**：状态往下传（参数），事件往上传（Lambda 回调 `onClick`），让子组件变成纯无状态可复用积木！

### 第 9 课 `【核心必学】` 长列表不卡顿神器：`LazyColumn` 与稳定 `key`
1,000 条商品列表绝不能用 `Column + verticalScroll`（会一次性创建 1,000 个节点爆内存！），必须用 **`LazyColumn`** 按需只渲染屏幕可见的那 10 项，并传入唯一 **`key = { it.id }`** 防止删改条目时错位闪烁！

### 第 10 课 `【核心必学】` Material 3 主题、日夜深浅色、Edge-to-Edge 状态栏适配
- 用 `Scaffold` 规范搭出 TopAppBar + 内容区 + BottomBar + FAB 悬浮按钮，正确消费 `innerPadding` 防止内容被顶部状态栏或底部导航条遮挡！

### 第 11 课 `【核心必学】` Compose 副作用（`LaunchedEffect / DisposableEffect`）与防死循环
切忌在 `@Composable` 函数体里直接发网络请求或启动协程（每次重组都会狂发请求！）；一次性初始化或随 key 变化触发的异步任务必须放进 **`LaunchedEffect(key)`** 中。

### 第 12 课 `【核心必学】` Navigation Compose 类型安全路由与返回栈管理
配置 `NavHost`、页面间只传递轻量 ID（如 `detail/{orderId}`，**严禁把整张大图或巨型对象塞进路由参数！**），优雅处理底部 Tab 切换不丢失滚动位置。

## 阶段三：数据持久化、网络通信与 MVVM 架构（第 13–18 课）

### 第 13 课 `【核心必学】` `ViewModel` + `StateFlow`：打造坚不可摧的 UI 状态机
把页面状态统一收口为一个不可变 `data class UiState(val loading: Boolean, val items: List<Item>, val error: String?)`，通过 `MutableStateFlow` 暴露只读 `StateFlow`，在 Compose 中使用 **`collectAsStateWithLifecycle()`**（退后台自动暂停收集，省电零泄漏！）。

### 第 14 课 `【核心必学】` 网络层实战：`OkHttp` + `Retrofit` + `Kotlin Serialization`
- 配好统一 `BaseUrl`、超时时间（连接 10s / 读取 15s）、统一 Token 拦截器（`Interceptor`）与 `Authenticator` 无感刷新 Token。
- 所有网络响应在 Repository 层用 `Result` / 密封类封装，把异常转换为用户看得懂的友好中文提示，绝不直接抛堆栈崩溃。

### 第 15 课 `【核心必学】` 图片加载：`Coil 3` 异步解码、内存缓存与列表顺滑技巧
永远不要直接用 `BitmapFactory` 把 4000×3000 原图塞进 ImageView（瞬间 OOM 闪退！）。用 Coil 的 `AsyncImage` 自动按控件尺寸降采样、双层缓存并带占位图过渡。

### 第 16 课 `【核心必学】` 本地存储双剑客：`DataStore`（轻量配置）与 `Room`（SQLite 数据库）
- 替代老旧易卡主线程的 `SharedPreferences` → 用基于协程和 Flow 的 **`Preferences DataStore`**。
- 离线缓存与复杂本地记录 → 用 **`Room`**（编译期检查 SQL 拼写错误，DAO 直接返回 `Flow<List<Task>>`，数据库一变 UI 自动刷新！）。

### 第 17 课 `【进阶精通】` 后台任务合规：`WorkManager` 替代乱开常驻 Service
现代 Android 严厉限制后台保活。需要“有网时自动同步本地草稿/定时备份”的可靠延迟任务，一律交给官方 **`WorkManager`**，兼容各家国产 ROM 且极省电。

### 第 18 课 `【进阶精通】` 依赖注入直觉（Hilt）与分层架构（UI → ViewModel → Repository）
不用一上来死记注解：先理解“不要在 ViewModel 里到处 `new Retrofit()`，而是由外部统一提供单例仓库”，便于换 Mock 数据写单测、解耦业务层！

## 阶段四：性能排障、安全加固与上架发布（第 19–24 课）

### 第 19 课 `【进阶精通】` 用 Android Studio Profiler & LeakCanary 揪出卡顿与内存泄漏
- 内存泄漏头号元凶：把短命的 `Activity Context` 传进全局单例或长生命周期协程里（需要 Context 时优先用 `applicationContext`！）。
- 用 Layout Inspector 查看 Compose 重组次数，给不该高频重组的列表项数据类加上 `@Immutable` / 稳定不可变集合。

### 第 20 课 `【进阶精通】` 移动安全底线：HTTPS 校验、密钥不硬编码与 R8 混淆
- 严禁把服务端私密 API Key / 管理员密码明文写死在 `BuildConfig` 或 APK 里（反编译 `jadx` 3 秒全看光！敏感请求必须经自己后端中转鉴权）。
- 发布版开启 `isMinifyEnabled = true` 与 `isShrinkResources = true`（R8 压缩混淆，APK 体积直降 40%+），并配好 ProGuard 保留规则。

### 第 21 课 `【进阶精通】` 兼容传统 View 系统与自定义绘制衔接
真实企业老项目常是“老 XML 页面 + 新 Compose 页面共存”：学会用 `ComposeView` 在老页面嵌入新组件，以及用 `AndroidView` 在 Compose 里嵌入地图/WebView；想深入自定义绘制与事件分发，直接衔接 [《Android 自定义 View 精通》](../android-custom-view-course/Android自定义View精通_三大流程_事件分发_Canvas与Compose教程.html)。

### 第 22 课 `【进阶精通】` 离线优先（Offline-First）架构与弱网体验打磨
先读本地 Room 缓存立刻出首屏（0ms 等待）→ 后台静默拉取接口更新 Room → Flow 自动刷新界面，就算坐地铁进隧道断网依然丝滑可用！

### 第 23 课 `【进阶精通】` 签名密钥（Keystore）安全保管与正式包（AAB / APK）构建
**保命警告**：签名证书 `.jks` / `.keystore` 文件与密码**绝不能提交到 Git，同时必须加密冷备份 2 份**！一旦弄丢，你永远无法给线上已发布的 App 推送覆盖更新！

### 第 24 课 `【通关实战】` 独立开发并真机运行一款“离线优先个人记账/任务 App”
完整串联 Jetpack Compose + Navigation + ViewModel/StateFlow + Room 本地库 + 日夜主题 + R8 签名 Release APK，真机装包实测横竖屏旋转不丢数据、断网可用！完成后即可自信向 [《Android Framework 源码》](../android-framework-course/android_framework_course.html) 与 [《JNI / NDK》](../jni-ndk-course/JNI与Android_NDK跨语言原生开发教程.html) 迈进！

## 附录
### 附录 A Android 现代官方推荐技术栈对照表（2026）
| 模块 | 过时/传统方案 | 现代官方首选 |
| --- | --- | --- |
| 界面 UI | XML + `findViewById` | Jetpack Compose + Material 3 |
| 异步并发 | `AsyncTask` / RxJava 简单场景 | Kotlin 协程 + `Flow / StateFlow` |
| 轻量键值存储 | `SharedPreferences` | Jetpack `DataStore` |
| 本地数据库 | 手写 `SQLiteOpenHelper` | Jetpack `Room` |
| 后台任务 | 裸 `Service` 保活 | `WorkManager` |

### 附录 B ADB 真机调试常用 6 条救命命令
- `adb devices`：查已连接手机列表
- `adb logcat *:E`：只过滤 Error 级崩溃日志
- `adb install -r app-debug.apk`：覆盖安装测试包
- `adb reverse tcp:8000 tcp:8000`：让真机直接访问你电脑本地运行的后端接口！
- `adb shell pm clear com.your.pkg`：一键清空 App 本地缓存模拟首次安装
- `adb shell dumpsys activity top`：查看当前栈顶 Activity

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. UI 状态统一收口到 `ViewModel + StateFlow`，Compose 里用 `collectAsStateWithLifecycle()` 收集；绝不把业务数据存 Activity 普通属性，一转屏就清空。
2. 长列表一律用 `LazyColumn` 并显式提供稳定 `key = { it.id }`；`Modifier` 链式顺序决定内外边距和点击热区范围，先写 `.padding()` 和后写 `.padding()` 效果完全相反！
3. 签名证书 `.jks / .keystore` 绝不入 Git 且必须加密冷备两份；敏感 API Key 绝不写死在 APK 的 `BuildConfig` 中（反编译 `jadx` 3 秒全明文）。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 经典上线事故：在 `@Composable` 函数体直接发网络请求或未在 `LaunchedEffect` 中控制副作用，导致界面每次输入一个字母就向后端狂轰 50 次接口！救火顺序：① 打开 Layout Inspector 看重组计数；② 将副作用移入 `ViewModel.init` 或 `LaunchedEffect(key)`；③ 对列表数据类加 `@Immutable` 减少无效重组。

### 三、随身工具箱与老手组合口诀
- Android Studio（内置 Layout Inspector 查看 Compose 重组次数与 Profiler 抓内存/卡顿）
- ADB 命令行（`adb reverse tcp:8000 tcp:8000` 让真机直连本机后端调试神技）
- LeakCanary（开发期自动揪出 Activity/Fragment 内存泄漏）

> **组合用法口诀**：单向数据流 UI = f(State) → ViewModel + StateFlow 管状态 → Room 缓存 + Retrofit 网络 → Profiler 验零泄漏 → R8 混淆签名打包

### 四、「一招验真」带徒弟自检
- **通关动作**：真机安装你的 Release APK，连续旋转横竖屏 3 次 + 切后台再切回 + 断网重启，界面数据完整不丢、无 ANR 卡顿、无隐私权限未授权提前弹窗。
