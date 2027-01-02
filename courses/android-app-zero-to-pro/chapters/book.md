# Android 应用开发（43 课）

> **课程定位**：43 节主课覆盖 Android 工程基础、四大组件、存储权限、Kotlin 协程与 Flow、传统 XML/View、网络与数据层、性能、安全和发布交付。原课程的自定义 View 与 Canvas 已拆为独立专课，应用主线与系统底层阅读路线保持连续。

> **拆分衔接**：需要继续学习 MeasureSpec、自定义绘制、触摸事件 U 型分发、滑动冲突、动画与渲染性能，请进入 [《Android 自定义 View、Canvas 绘制与事件分发（20 课）》](../android-custom-view-canvas-course/android_custom_view_canvas_course.html)。本课第 25 课保留从传统 View 进入专课的桥接说明。

> **学习边界**：代码示例以 Android Developers 官方现行 API 为准，未在本机 Android Studio 或真机编译运行；依赖版本、Target SDK、签名和商店审核规则须在施工时按官方最新文档复核。API Key、AppSecret、签名密钥与用户隐私不得硬编码或写入日志。

## 第一部分：Android 工程基础、组件、存储与系统交互

### 第 1 课 Android Studio、`JDK`、`AVD` 模拟器与真机 USB 调试

零基础导读：Android 应用用组件声明入口与生命周期，以 Kotlin 协程和 Flow 管理异步，再配合界面、数据层、依赖注入、测试与发布形成完整工程。它像按房间与门牌装配的应用楼，页面是房间，清单和意图是门牌，进程和后端会按系统通知开门关门；代码不能假设住户永远在屋里。

做离线列表时由界面订阅状态，数据层从本库返回并请求网络；页面重建仍保留需要的数据，分页、失败与权限拒绝都有明确显示和重试。Android 不是网页套壳，四大组件也不由你随时 new；页面销毁后请求仍回写、权限只写清单或主线程阻塞，都会在真机出问题。

#### 1. Android Studio：概念来路与适用边界

##### 1.1 Android Studio：核心概念与背景

为打破封闭移动系统垄断，Android 联盟开源了安卓系统；从早期 Java/XML 到今天 Kotlin + Jetpack Compose，它撑起了全球数十亿手机。

**关键节点**：

- **2008**：首台 Android 手机问世，开启开放移动生态
- **2011**：Fragment/ActionBar 成型，应用爆发增长
- **2017**：Jetpack 架构组件与 Kotlin 成为官方路线
- **2021+**：Jetpack Compose 声明式 UI 全面普及

#### 2. 动手核验：Android Studio、`JDK`、`AVD` 模拟器与真机 USB 调试

**② 最小可跑步骤**：按这 4 步配好并验证设备连接：
1. **JDK 版本**：在 `Settings → Build, Execution, Deployment → Build Tools → Gradle → Gradle JDK` 选中 **JDK 17**（Embedded JDK / JetBrains Runtime 17）。
2. **路径规范**：项目路径**严禁含中文或空格**；SDK / AVD 放非系统盘（如 `D:\AndroidSDK`）。
3. **打开设备**：在 **Device Manager** 新建一台 Pixel 模拟器（或真机打开「开发者选项 → USB 调试」并插线授权）。
4. **命令行验证连接**：

**④ 新手最常踩的 2 个报错 / 坑**：
1. **`SDK location not found`**：在项目根目录新建 `local.properties`，写入 `sdk.dir=D\:\\AndroidSDK`（路径按你本机实际位置改）。
2. **`unauthorized` 或模拟器极慢**：前者检查手机屏幕是否漏点“允许 USB 调试”；后者去电脑 BIOS 开启虚拟化（VT-x / AMD-V），并在模拟器选带 `Google APIs` 的 `x86_64`（Apple Silicon 选 `arm64-v8a`）镜像。

#### 3. 底层结构：Android Studio、`JDK`、`AVD` 模拟器与真机 USB 调试

**① 痛点 / 画面感**：

把 **Android Studio** 想象成造 App 的全自动工厂，**JDK** 是发动机，**Gradle** 是管原料和打包的厂长，**AVD** 是电脑里的虚拟手机，**ADB** 是连真机的数据线对讲机。新手 90% 的劝退都发生在“还没写第一行代码，环境就报一堆红错”。

新手 90% 的劝退都发生在“还没写第一行代码，环境就报一堆红错”。

```bash
# 1. 验证电脑已经连上真机或模拟器（状态必须是 device）
adb devices

# 2. 若显示 unauthorized，先点手机弹窗“始终允许”，再重启 adb
adb kill-server
adb start-server

# 3. 只看 Error 级别崩溃日志（排查闪退最快命令）
adb logcat *:E

```

**③ 预期效果 / 输出**：

看到如下输出且状态为 `device`，就说明你的电脑已经能直接往手机/模拟器装 App 了！在 Android Studio 点绿色三角形 Run 后，手机屏幕会弹出 `"Hello Android!"`。

在 Android Studio 点绿色三角形 Run 后，手机屏幕会弹出 `"Hello Android!"`。

```text
List of devices attached
emulator-5554   device

```

**想深入了解原理 / 工程规范（延伸）**

#### 4. 停手条件：Android Studio、`JDK`、`AVD` 模拟器与真机 USB 调试

- **为什么必须是 JDK 17**：现代 AGP（Android Gradle Plugin 8.x）强制要求 JDK 17；乱用老旧 JDK 8 或过新未兼容版本都会导致 Gradle Sync 直接失败。
- **磁盘空间规划**：单个 AVD 镜像约占 5–10 GB，建议设置环境变量 `GRADLE_USER_HOME`（如 `D:\GradleCache`）避免 C 盘爆满。
- **Gradle 拉依赖超时**：检查网络代理或官方推荐镜像源配置，切记不要复制来源不明的第三方私有仓库。

### 第 2 课 项目目录、`AndroidManifest.xml` 与 `minSdk / targetSdk`

**① 痛点 / 画面感**：刚新建完工程，左侧冒出二三十个文件夹瞬间发懵？

先稳住，先像参观一栋办公楼一样，只记住**每天必打交道的 3 个地方**：
- `app/src/main/java`（或 `kotlin`）：业务代码（`Activity`、`ViewModel`、Compose UI）。
- `app/src/main/res`：**资源抽屉**（`drawable/` 图片、`values/strings.xml` 文字、`values/themes.xml` 主题）。**用户看得见的文字一律放 `strings.xml`**。
- `app/src/main/AndroidManifest.xml`：App 的**户口本**，向系统声明包名、所有组件、权限与启动入口。

**② 最小可跑步骤**：

看懂这份最小 `AndroidManifest.xml`，顺手记住 `build.gradle.kts` 里的 3 个 SDK 数字（完整双写法见附录 D）：
- **`compileSdk`**：编译时可用的最高 API 版本（跟最新稳定版走）。
- **`minSdk`**：最低支持哪一代系统（如 `24` = Android 7.0+，越低兼容成本越高）。
- **`targetSdk`**：承诺已按哪一代系统的权限/后台/Edge-to-Edge 规则完成适配。

```xml
<!-- app/src/main/AndroidManifest.xml 核心骨架（逐行中文注释） -->
<manifest xmlns:android="http://schemas.android.com/apk/res/android">

    <!-- 普通权限：联网无需运行时弹窗，但必须声明 -->
    <uses-permission android:name="android.permission.INTERNET" />
    <!-- 危险权限（Android 13+）：除了声明，还需代码弹窗申请 -->
    <uses-permission android:name="android.permission.POST_NOTIFICATIONS" />

    <application
        android:name=".MyApp"
        android:label="@string/app_name"
        android:icon="@mipmap/ic_launcher"
        android:supportsRtl="true"
        android:enableOnBackInvokedCallback="true"
        android:theme="@style/Theme.MyApp">
        <!-- Android 12+ 铁律：含 intent-filter 的组件必须显式写 exported！ -->
        <activity
            android:name=".MainActivity"
            android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
    </application>
</manifest>

```

**③ 预期效果 / 输出**：
- 打开 `res/values/strings.xml`，把 `<string name="app_name">MyApp</string>` 改成 `我的第一个App`，重新 Run 到手机或模拟器。
- 回到手机桌面，图标下方名称立刻变成 **`我的第一个App`**，点击图标能稳定拉起 `MainActivity`！

**④ 新手最常踩的 2 个报错 / 坑**：
1. **`Apps targeting S+ require that an explicit value for android:exported be defined`**：Android 12+ 装机直接失败。只要 `<activity>/<service>/<receiver>` 里包含 `<intent-filter>`，必须补上 `android:exported="true"`（不对外暴露的组件写 `false`）。
2. **调接口报 `Permission denied (missing INTERNET permission)`**：忘了在 `AndroidManifest.xml` 顶部声明 `<uses-permission android:name="android.permission.INTERNET" />`。

**想深入了解原理 / 工程规范（延伸）：五层架构、API 演进、完整目录树与能力地图**

#### 1. 项目目录：核心结构与关键关系

```text
┌──────────────────────────────────────────────────────────┐
│ 5. 系统应用层 (System Apps)   电话 / 短信 / 桌面 / App   │
├──────────────────────────────────────────────────────────┤
│ 4. Java/Kotlin API 框架层 (Framework)                    │
│    AMS / WMS / PackageManager / ContentProvider / View   │
├──────────────────────────────────────────────────────────┤
│ 3. 原生库与运行时层 (Native C/C++ + ART & Zygote)        │
│    ART (AOT/JIT) · Zygote · OpenGL/Vulkan · SQLite · SSL │
├──────────────────────────────────────────────────────────┤
│ 2. 硬件抽象层 (HAL / AIDL HIDL)                          │
│    Camera / Audio / Bluetooth / Sensor 标准硬件接口      │
├──────────────────────────────────────────────────────────┤
│ 1. Linux 内核层 (Linux Kernel)                           │
│    进程调度 / 内存管理 / Binder IPC / 安全沙箱 / 驱动    │
└──────────────────────────────────────────────────────────┘

```

- **App 启动简链路**：点击桌面图标 → Launcher 通过 Binder 通知 `ActivityManagerService` → `Zygote` fork 新进程 → 启动 **ART 运行时** → 创建 `Application` → 回调 `MainActivity.onCreate()`。

#### 2. Android 版本演进与 API Level 对照表

| 系统版本 | API Level | 开发必须记住的关键变化 |
| :--- | :--- | :--- |
| **Android 5.0** | API 21 | **ART** 全面取代 Dalvik；Material Design |
| **Android 6.0** | API 23 | **运行时权限**（危险权限不能只写 Manifest，必须弹窗申请） |
| **Android 7.0** | API 24 | 多窗口分屏；**`FileProvider`** 取代裸 `file://` URI |
| **Android 8.0** | API 26 | **通知渠道 `NotificationChannel`** 必填；后台服务受限 |
| **Android 10–11** | API 29–30 | **分区存储 `Scoped Storage`**；包可见性 `<queries>` |
| **Android 12** | API 31 | 含 `intent-filter` 的组件必须显式写 **`android:exported`** |
| **Android 13** | API 33 | 通知改为危险权限 **`POST_NOTIFICATIONS`**；细化媒体权限 |
| **Android 14** | API 34 | **前台服务**必须声明 `foregroundServiceType` |
| **Android 15** | API 35 | **强制 Edge-to-Edge** 边到边沉浸显示；开始支持 **`16 KB` 页大小** |
| **Android 16** | API 36 | `16 KB` 页对齐进一步收紧；大屏自适应窗口限制放开（以官方最新文档为准） |

#### 3. AndroidX 与旧版 Support Library 对照

早年 Google 用 **`android.support.*`（Support Library）** 解决低版本

兼容，但版本号混乱（`v4`、`v7`、`v13`、`28.0.0`）。

从 2018 年起官方全面切换为 **`AndroidX`**（统一迁入 `androidx.*` 包名，**新项目一律只用 AndroidX**）：

| 旧版 Support Library（已停止维护） | 现代 AndroidX（现行标准） |
| :--- | :--- |
| `android.support.v7.app.AppCompatActivity` | `androidx.appcompat.app.AppCompatActivity` |
| `android.support.v4.app.Fragment` | `androidx.fragment.app.Fragment` |
| `android.support.v7.widget.RecyclerView` | `androidx.recyclerview.widget.RecyclerView` |
| `android.support.constraint.ConstraintLayout` | `androidx.constraintlayout.widget.ConstraintLayout` |
| `android.support.design.widget.*` | `com.google.android.material.*` |

#### 4. 完整工程目录树、`res/` 资源与分辨率密度桶

```text
MyAndroidApp/
├── settings.gradle.kts        # 声明工程名、仓库源与模块列表
├── build.gradle.kts           # 根构建脚本（统一插件版本）
├── gradle.properties          # JVM 内存、AndroidX 等构建开关
├── gradle/libs.versions.toml  # Version Catalog：集中管理依赖版本
├── local.properties           # 本机 sdk.dir（严禁提交 Git）
└── app/
    ├── build.gradle.kts       # 模块脚本（minSdk/targetSdk/依赖/签名）
    ├── proguard-rules.pro     # R8/ProGuard 混淆保留规则
    └── src/main/
        ├── AndroidManifest.xml
        ├── java/com/example/app/ # Kotlin / Java 源码
        ├── assets/               # 原样打包文件（无 R.id）
        └── res/                  # 资源目录（自动生成 R 类 ID）
            ├── drawable/         # 矢量图 XML、shape、selector
            ├── drawable-mdpi/    # 1x 基准（160 dpi）
            ├── drawable-hdpi/    # 1.5x（240 dpi）
            ├── drawable-xhdpi/   # 2x（320 dpi）
            ├── drawable-xxhdpi/  # 3x（480 dpi）
            ├── drawable-xxxhdpi/ # 4x（640 dpi）
            ├── mipmap-*/         # 桌面启动图标（不随语言裁剪）
            ├── layout/           # 传统 XML 布局（Compose 可不用）
            ├── values/           # strings / colors / themes
            ├── values-night/     # 深色模式覆盖资源
            ├── values-zh-rCN/    # 多语言覆盖资源
            ├── xml/              # FileProvider、网络安全配置
            └── raw/              # 原生音频/视频/证书（有 R.raw.*）

```

- **单位速记**：**`px`** = 物理像素；**`dp`** = 密度无关像素（`xxhdpi` 下 `1 dp = 3 px`）；**`sp`** = 字体专用缩放像素（跟随系统字体大小）。

#### 5. 零基础核心能力导航地图

| 基础主题 | 对应章节 | 关键概念 |
| :--- | :--- | :--- |
| 四大组件 ①：`Activity` | 第 3、51 课 | 生命周期、状态保存、`LaunchMode` |
| **`Intent` 与传参** | 第 4 课 | 显式 / 隐式 Intent、`Bundle`、`Parcelable`、深链 |
| 四大组件 ②：`Service` | 第 5 课 | 启动式（Started）、绑定式（Bound）、前台服务 |
| 四大组件 ③：`BroadcastReceiver` | 第 6 课 | 动态 / 静态注册、有序广播与防伪 |
| 四大组件 ④：`ContentProvider` | 第 7、9 课 | 跨进程数据共享、`ContentResolver`、`MediaStore` |
| **存储与权限** | 第 8–10 课 | 分区存储、运行时权限、`FileProvider` |
| 布局控件 / `RecyclerView` / `Fragment` | 第 12–14 课 | `ConstraintLayout`、`ViewHolder`、`DiffUtil`、`FragmentManager` |
| Jetpack Compose | 第 15–21 课 | 声明式 UI、`State`、`LazyColumn`、Navigation |
| **网络与通知** | 第 16～17、22 课 | TCP / UDP / HTTP / HTTPS、`OkHttp` / `Retrofit`、`NotificationChannel`、`WorkManager` |

#### 6. 2026 Android 目标基线：Android 16 / API 36 与 Google Play 要求

- **Android 版本要分三层看**：`minSdk` 决定能安装到多老的设备，`compileSdk` 决定编译时能调用哪些 API，`targetSdk` 决定系统按哪一版行为规则运行你的应用。
- 2026 年新建或升级项目以 **Android 16 / API 36** 为当前目标基线，同时兼容企业老设备仍需保留的较低 `minSdk`；具体 AGP、Gradle、JDK 与 compileSdk 的兼容矩阵以 Android 官方文档为准，不能只改一个数字。

- Google Play 会按年度提高新应用和更新的目标 API 要求，具体截止日期、Wear/Android TV 等例外与扩展申请以 Play Console 官方政策为准。
- **面向 API 36 要回归**：**16 KB 内存页对齐**（所有含原生 `.so` 的 APK/AAB）、Edge-to-Edge/WindowInsets、前台服务类型、通知权限、后台启动限制、照片选择器和隐私披露；老项目不能只在 `build.gradle` 改 `targetSdk 36` 就发布。
- **AsyncTask 自 Android 11（API 30）起已废弃**，新代码统一用 Kotlin 协程 + Flow，阻塞 I/O 放在合适的调度器，异步取消要跟生命周期绑定。
- 验证至少跑低版本模拟器/真机、Android 16 设备、`bundletool`/APK Analyzer、Play 内部测试轨和崩溃/ANR 回归。

### 第 3 课 Activity 生命周期深度直觉（附互动模拟器）

**一句话：Activity 生命周期深度直觉（附互动模拟器）。**

#### 1. Android 应用开发零基础到精通（第 3 课）：核心要点与使用条件

手机内存像一间小公寓，系统随时可能为了腾地方给前台新客人，把你后台休眠的页面直接“清退重建”，哪怕用户只是**旋转了一下横竖屏、切了暗色模式或改了系统语言**，你的页面都会销毁重来！

先把下面互动模拟器里的 5 种场景全部点一遍，直观记住 **`onCreate → onStart → o nResume → onPause → onStop → onDestroy`**：

<!-- WIDGET:android_lifecycle_sim -->

#### 2. 最小可跑步骤

在 `onSaveInstanceState` 保存极小 UI 草稿，在 `onCreate` 恢复（业务数据放 `ViewModel`）：

```kotlin
class DemoActivity : AppCompatActivity() {
    override fun onSaveInstanceState(outState: Bundle) {
        super.onSaveInstanceState(outState)
        // 只存极小的基础类型（草稿 ID / 短文本），严禁塞大图或大列表！
        outState.putString("draft_title", "未保存标题")
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        // 首次进入为 null；旋转屏幕或进程重建后拿到恢复值
        val draft = savedInstanceState?.getString("draft_title")
    }
}

```

**③ 预期效果 / 输出**：旋转屏幕一次时，Logcat 按顺序依次打印：

```text
onPause → onStop → onSaveInstanceState → onDestroy
→ onCreate(savedInstanceState != null) → onStart → onResume

```

因为从 `savedInstanceState` 取回了 `draft_title`，用户的输入草稿不会随转屏凭空消失。

**④ 新手最常踩的 2 个报错 / 坑**：
1. **把业务列表存 Activity 普通成员变量**：一转屏实例销毁新建，变量直接归零！
2. **往 `Bundle` 里塞大图或大 JSON**：超过约 1MB 会直接闪退抛 **`TransactionTooLargeException`**；只存轻量 ID，重建后再去 `Room` / 接口拉完整数据。

**想深入了解原理 / 工程规范（延伸）**

- **成对申请、成对释放**：`onCreate` 初始化 / `onDestroy` 释放；`onStart` 注册监听 / `onStop` 取消；`onResume` 开相机或动画 / `onPause` 暂停。
- **进程被杀（Process Death）**：切后台久了连 `ViewModel` 也会被系统回收！关键表单 ID 与当前页状态要配合 **`SavedStateHandle`** 或本地数据库 `Room` 持久化，别只在内存里撑着。

### 第 4 课 Intent 页面跳转、`Bundle`、`Parcelable` 与深链（Deep Link）

> **大白话类比**：`Intent` 是你寄给系统的“跑腿单”，写明收件人是谁就是**显式 Intent**（跳自己页面），只写“帮我找个能打开网页的 App”就是**隐式 Intent**。

- **传递复杂对象：用 `Parcelable`，不用慢吞吞的 `Serializable`**
  - `Serializable` 靠 Java 反射，开销大；Android 官方首选 `Parcelable`，加上 Kotlin 插件 `kotlin-parcelize` 后只需一个 `@Parcelize` 注解自动生成序列化代码。
  - **大小铁律**：`Intent / Bundle` 走 Binder 事务缓冲区（全进程共享上限约 1MB），**页面间只传轻量 ID（如 `orderId = 1024L`）**，目标页再用 ID 去 `Room` / 接口取完整数据。

```kotlin
// build.gradle.kts 开启 plugins { id("kotlin-parcelize") }
@Parcelize
data class FilterArgs(
    val category: String,
    val onlyUnread: Boolean
) : Parcelable

// 显式 Intent 跳转并传参
val intent = Intent(this, DetailActivity::class.java).apply {
    putExtra("filter", FilterArgs(category = "work", onlyUnread = true))
}
startActivity(intent)

// 隐式 Intent 调起系统浏览器（务必注意无应用可接时别崩）
val webIntent = Intent(Intent.ACTION_VIEW, Uri.parse("https://developer.android.com"))
try {
    startActivity(webIntent)
} catch (e: ActivityNotFoundException) {
    // 友好提示用户“未找到可打开链接的应用”
}

```

- **拿回传结果（现代标准）**：使用 **`registerForActivityResult`**（`ActivityResultContracts.StartActivityForResult()`）替代已废弃的 `startActivityForResult`，回调集中且类型安全，避免 `onActivityResult` 里堆满魔法数字 `requestCode`。
- **深链（Deep Link / App Links）**：在 `<activity>` 的 `<intent-filter>` 配 `<data android:scheme="https" android:host="app.example.com" android:pathPrefix="/order" />`，加上 `android:autoVerify="true"` 和服务端 `/.well-known/assetlinks.json`，用户点网页链接就能直接跳进你 App 对应订单页（避免“选择打开方式”弹窗）。

### 第 5 课 `Service` 服务专项精通（启动式 / 绑定式 / 前台服务与后台限制）

#### 1. 启动式 / 绑定式 / 前台服务与后台限制：操作顺序与验收点

**一句话：Service 服务专项精通（启动式 / 绑定式 / 前台服务与后台限制）。**

`Service` 不会自动创建子线程，**默认仍运行在主线程（UI 线程）**；在其中执行 `Thread.sleep(6000)` 等阻塞操作同样会触发 **ANR**。

- **两套启动模式与完整生命周期**：
  1. **启动式 `startService()` / `startForegroundService()`**：`onCreate() → onStartCommand() → (持续运行直到 stopSelf()/stopService()) → onDestroy()`。重点返回值：`START_STICKY`（系统内存吃紧杀掉后会尝试重建但 `intent=null`，适合音乐/监听服务）、`START_NOT_STICKY`（被杀不再自动重启，最省电安全）、`START_REDELIVER_INTENT`（重传最后一次 Intent，适合可靠下载）。
  2. **绑定式 `bindService()`**：`onCreate() → onBind() → (客户端通过 IBinder 直接调用服务方法！) → onUnbind() → onDestroy()`。**当最后一个绑定者调用 `unbindService()` 后，服务会自动销毁**（记得在 `onStop/onDestroy` 解绑防泄漏）。
- **Android 8.0+**：
- **14+ 前台服务保命铁律**：
  - 后台直接 `startService()` 会在 App 切后台几分钟内抛 **`IllegalStateException`** 闪退！需要持续运行（如导航、音乐播放、录音、定位）**必须使用前台服务（Foreground Service）**：启动后 **5 秒内**调用 `startForeground(id, notification)` 挂出用户可见的常驻通知。
  - **Android 14+（API 34+）强制要求**：必须在 `AndroidManifest.xml` 声明具体的 **`android:foregroundServiceType`**（如 `mediaPlayback`、`location`、`dataSync`）并申请对应权限，**漏写直接崩溃或被 Google Play 拒审！**

```kotlin
// Android 14+ 最小可用前台音乐服务骨架
class PlayerService : Service() {
    private val binder = LocalBinder()
    inner class LocalBinder : Binder() {
        fun getService(): PlayerService = this@PlayerService
    }

    override fun onBind(intent: Intent?): IBinder = binder

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        // 注意：必须先建好 NotificationChannel，并在启动 5 秒内挂出通知！
        val notif = NotificationCompat.Builder(this, "media_ch")
            .setContentTitle("正在播放音频")
            .setSmallIcon(android.R.drawable.ic_media_play)
            .build()
        ServiceCompat.startForeground(
            this, 1001, notif,
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q)
                ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK else 0
        )
        return START_NOT_STICKY
    }
}

```

#### 2. Android 应用开发零基础到精通｜`Service` 服务专项精通：核查与边界

- **现代选型口诀**：**可延迟 / 需联网 / 定期同步**的后台任务一律用 **`WorkManager`**；**用户明确感知的持续运行**（播放/导航/通话/运动轨迹）才用 **前台 `Service`**。

### 第 6 课 `BroadcastReceiver` 广播专项（动态 / 静态 / 有序与安全防伪）

#### 1. 动态 / 静态 / 有序与安全防伪：对比项与选择依据

**一句话：BroadcastReceiver 广播专项（动态 / 静态。**

> **大白话类比**：广播就像校园里的“大喇叭通知”，发送方只管喊一声“放学了 / 断网了 / 电量低于 15%”，所有提前拿小本本登记了想听这句话的接收者（`BroadcastReceiver`）都会立刻收到通知。

- **两大注册方式与生死区别**：
  1. **动态注册（`ContextCompat.registerReceiver`）**：跟页面/服务生命周期绑定，**`onStart` 注册、`onStop` 必须 `unregisterReceiver()`**（漏解绑必泄漏 `Activity`）。App 关闭后收不到广播。
  2. **静态注册（写在 `AndroidManifest.xml` `<receiver>`）**：**Android 8.0+ 严厉禁止静态接收绝大多数隐式系统广播**（如旧版监听联网切换 `CONNECTIVITY_CHANGE` 已失效，防 50 个 App 同时被唤醒卡死手机），只保留少数白名单（如开机 `BOOT_COMPLETED`、时区变化等）。
- **标准广播 vs 有序广播**：普通 `sendBroadcast()` 所有接收者并发无序收到；`sendOrderedBroadcast()` 按 `android:priority` 从高到低依次收到，高优先级可调用 **`abortBroadcast()` 截断**。
- **Android 14+ 安全红线**：动态注册自定义广播**必须显式传入 `RECEIVER_EXPORTED`（允许外部 App 发）或 `RECEIVER_NOT_EXPORTED`（仅自家 App 内收发）**，否则在 Android 14 真机直接抛 `SecurityException` 闪退。
- **生命周期红线 & 现代替代**：`onReceive()` 跑在主线程且只有约 **10 秒** 预算，**严禁在里面做网络请求、大文件 IO 或 `Thread.sleep`**（耗时工作用 `goAsync()` 或丢给 `WorkManager`）。**应用内组件间发事件不再用已废弃的 `LocalBroadcastManager`，一律改用 Kotlin `SharedFlow`！**

```kotlin
// Android 14+ 动态注册自定义广播（成对在 onStart 注册 / onStop 解绑）
private val syncReceiver = object : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action == "com.example.SYNC_DONE") { /* 更新轻量状态 */ }
    }
}

override fun onStart() {
    super.onStart()
    ContextCompat.registerReceiver(
        this, syncReceiver, IntentFilter("com.example.SYNC_DONE"),
        ContextCompat.RECEIVER_NOT_EXPORTED // 仅自家 App 收发，防外部伪造！
    )
}

override fun onStop() {
    super.onStop()
    unregisterReceiver(syncReceiver) // 必解绑，防 Activity 泄漏
}

```

#### 2. Android 应用开发零基础到精通｜`BroadcastReceiver` 广播专项：核查与边界

- **预期效果**：在 Android 14 真机上调用 `sendBroadcast(Intent("com.example.SYNC_DONE"))` 稳定收到回调，不会抛 `SecurityException`；切到后台自动解绑。

### 第 7 课 `ContentProvider` 跨进程共享与 `ContentResolver` 实战

#### 1. ContentProvider 跨进程共享：核心要点与使用条件

**一句话：ContentProvider 跨进程共享与。**

普通 App 内部存数据用 `Room` + `DataStore`；普通 App 内部存数据用 `Room` + `DataStore`；只有当你需要 **“读取系统公共数据库（通讯录、通话记录、日历、媒体库）”** 或 **“把自家 App 数据安全开放给另一个 App 查询”** 时，才轮到 `ContentProvider` 登场。

- **看懂统一资源地址（`URI`）**：`content://com.example.provider/tasks/42`
  - `content://`（固定协议头） · `com.example.provider`（唯一 `authority` 门牌号） · `/tasks`（表路径） · `/42`（具体某行记录 ID）。
- **调用方用 `ContentResolver` 做标准 CRUD**（**保命必写 `.use {}` 自动关 `Cursor`，漏关会直接耗尽系统句柄崩溃！**）：

```kotlin
// 使用 ContentResolver 安全读取系统相册图片列表（需先按 Android 13+/14+ 申请对应媒体权限）
fun queryRecentImages(context: Context): List<Pair<Uri, String>> {
    val result = mutableListOf<Pair<Uri, String>>()
    val projection = arrayOf(
        MediaStore.Images.Media._ID,
        MediaStore.Images.Media.DISPLAY_NAME
    )
    val sortOrder = "${MediaStore.Images.Media.DATE_ADDED} DESC"
    // .use { ... } 保证查询结束或抛异常时 100% 关闭 Cursor，绝不泄漏！
    context.contentResolver.query(
        MediaStore.Images.Media.EXTERNAL_CONTENT_URI,
        projection, null, null, sortOrder
    )?.use { cursor ->
        val idCol = cursor.getColumnIndexOrThrow(MediaStore.Images.Media._ID)
        val nameCol = cursor.getColumnIndexOrThrow(MediaStore.Images.Media.DISPLAY_NAME)
        while (cursor.moveToNext()) {
            val id = cursor.getLong(idCol)
            val uri = ContentUris.withAppendedId(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, id)
            result.add(uri to cursor.getString(nameCol))
        }
    }
    return result
}

```

#### 2. Android 应用开发零基础到精通｜`ContentProvider` 跨进程共享：核查与边界

- **自己开发 `ContentProvider` 的安全底线**：使用 `UriMatcher` 严格匹配路径；**凡不需要暴露给其他 App 的 Provider 一律设 `android:exported="false"`**；若必须导出，务必配置专属 `android:permission` 并严格使用参数化查询（`selection + selectionArgs`），**严禁拼接 SQL 字符串防注入偷库！**

### 第 8 课 Android 文件管理全景（4 大存储区域、流读写与缓存清理）

很多初学者写文件连路径都分不清，不是报 `EACCES Permission denied` 就是卸载残留垃圾文件。

一张表彻底看懂 Android 文件系统 4 大区域：

| 存储区域 | 获取路径 API | 是否需要权限 | 卸载 App 后；适合放什么 |
| :--- | :--- | :--- | :--- |
| **内部专属文件** | `context.filesDir` | ❌ 免权限 | 自动删除；隐私配置、草稿、私有导出、数据库旁文件 |
| **内部专属缓存** | `context.cacheDir` | ❌ 免权限 | 自动删除；临时缩略图、接口缓存（系统磁盘满会自动清理） |
| **外部专属目录** | `context.getExternalFilesDir(null)` | ❌ 免权限 | 自动删除；稍大的下载附件、离线语音包（其他 App 通常不可随便访问） |
| **共享公共目录** | **`MediaStore` / `SAF`** | 按版本/免权 | **保留在手机！**；存进系统相册的照片/视频、用户要长期保存的导出 PDF |

```kotlin
// 1. 安全读写私有文本文件（Kotlin .use 自动关流，绝不泄漏文件句柄！）
fun saveDraft(context: Context, name: String, content: String) {
    // 铁律：严禁直接把用户传的 ../evil 拼进文件名（路径穿越漏洞！）
    val safeName = File(name).name
    val target = File(context.filesDir, safeName)
    target.writeText(content, Charsets.UTF_8)
}

// 2. 递归统计应用缓存目录体积（字节）并在设置页实现“一键清理缓存”
fun dirSizeBytes(dir: File?): Long {
    if (dir == null || !dir.exists()) return 0L
    return dir.walkTopDown().filter { it.isFile }.sumOf { it.length() }
}
fun clearAppCache(context: Context) {
    context.cacheDir?.deleteRecursively()
    context.externalCacheDir?.deleteRecursively()
}

```

- **大文件防爆盘检查**：下载几十 MB 视频或压缩包前，先用 **`StatFs(context.filesDir.path).availableBytes`** 校验剩余空间是否充裕；所有文件读写一律放进 `withContext(Dispatchers.IO)`，绝不在主线程读大文件引发 ANR。

### 第 9 课 现代存储适配：`Scoped Storage` 分区存储、`MediaStore` 与 `SAF`

#### 1. 现代存储适配：形成机制与判断依据

**一句话：Scoped Storage 分区存储、MediaStore 与 SAF。**

> **为什么老教程里的 `Environment.getExternalStorageDirectory()` + `"/sdcard/xxx.jpg"` 全部报错了？** 因为 Android 10/11 起强制启用 **分区存储（Scoped Storage）**，防止某一个手电筒 App 偷窥你微信聊天记录和全部私人照片。

- **场景 1：把生成的图片 / 截图保存进手机系统相册（`MediaStore`，Android 10+ 无需申请写存储权限）**

```kotlin
fun savePngToGallery(context: Context, displayName: String, pngBytes: ByteArray): Uri? {
    val values = ContentValues().apply {
        put(MediaStore.Images.Media.DISPLAY_NAME, "$displayName.png")
        put(MediaStore.Images.Media.MIME_TYPE, "image/png")
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            put(MediaStore.Images.Media.RELATIVE_PATH, Environment.DIRECTORY_PICTURES + "/MyApp")
            put(MediaStore.Images.Media.IS_PENDING, 1) // 写入期间先隐藏，防止相册扫到半张坏图！
        }
    }
    val resolver = context.contentResolver
    val uri = resolver.insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, values) ?: return null
    resolver.openOutputStream(uri)?.use { it.write(pngBytes) }
    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
        values.clear()
        values.put(MediaStore.Images.Media.IS_PENDING, 0) // 写完再正式公开！
        resolver.update(uri, values, null, null)
    }
    return uri
}

```

- **场景 2：让用户自由挑/存任意文档（`SAF` — Storage Access Framework，彻底免权限）**
  - **打开文件**：`ActivityResultContracts.OpenDocument()` → 返回 `content://` Uri → 用 `contentResolver.openInputStream(uri)?.use { ... }` 流式读取；
  - 新建保存（导出 CSV/PDF/备份 JSON）：`ActivityResultContracts.CreateDocument("application/json")`；
  - **选整个文件夹**：`ActivityResultContracts.OpenDocumentTree()`，若需重启 App 后继续访问，调用 `contentResolver.takePersistableUriPermission(uri, flags)`。
#### 2. Android 应用开发零基础到精通｜现代存储适配：核查与边界

- **审核红线**：绝不要为了图省事去申请 **`MANAGE_EXTERNAL_STORAGE`（所有文件管理权限）**，除非你的 App 核心本质就是专业文件管理器/杀毒/网盘备份工具，否则 **Google Play 会直接拒审打回！**

### 第 10 课 运行时权限与 `FileProvider` 跨应用安全共享文件

#### 1. 运行时权限：对比项与选择依据

**一句话：运行时权限与 FileProvider 跨应用安全共享文件。**

> **合规红线**：相机、定位、麦克风、通讯录、通知、媒体等敏感权限**严禁在 App 一启动就打包全要一遍**（Google Play 和国内商店直接拒审）。正确节奏是：**用户点击相关按钮那一刻 → 解释为什么需要 → 再发起请求 → 优雅处理拒绝和“不再询问”。**

```kotlin
// 1. 运行时权限（View 体系用 registerForActivityResult(RequestPermission())，Compose 用 rememberLauncherForActivityResult；Android 13 细化 READ_MEDIA_IMAGES；Android 14 支持用户只授权“部分照片”！）
val requestCamera = rememberLauncherForActivityResult(
    contract = ActivityResultContracts.RequestPermission()
) { granted ->
    if (granted) { /* 授权成功 */ } else { /* 友好说明原因 + 去系统设置按钮 */ }
}

// 2. 系统照片选择器 Photo Picker：选相册图片完全无需申请任何存储权限！
val pickMedia = rememberLauncherForActivityResult(
    contract = ActivityResultContracts.PickVisualMedia()
) { uri -> if (uri != null) { /* 拿临时授权 content:// Uri */ } }

```

- **轻重提示控件选择**：`Toast`（短提示、不拦截操作）/ `Snackbar`（底部浮条、可带“撤销”按钮）/ `AlertDialog`（强确认弹窗，用于不可逆删除或敏感权限前解释）。
- **`FileProvider` 完整三步曲（彻底告别 Android 7.0+ `FileUriExposedException` 闪退）**：
当你要把私有目录下的图片/PDF 分享给微信、传给系统相机存高清原图、或唤起 APK 安装器时，**绝不能传 `file:///...`**，
必须转换成安全的 `content://` Uri：
  1. 新建 **`res/xml/file_paths.xml`**，按需最小化暴露子目录；
  2. 在 `AndroidManifest.xml` 注册 **`FileProvider`**（必须 `android:exported="false"` + `android:grantUriPermissions="true"`）；
  3. 用 `FileProvider.getUriForFile()` 生成安全 `content://` Uri 并授临时读权限：

```xml
<!-- res/xml/file_paths.xml -->
<paths>
    <cache-path name="shared_cache" path="share/" />
    <files-path name="camera_photos" path="photos/" />
</paths>

```

```kotlin
val shareUri = FileProvider.getUriForFile(context, "${context.packageName}.fileprovider", pdfFile)
val shareIntent = Intent(Intent.ACTION_SEND).apply {
    type = "application/pdf"
    putExtra(Intent.EXTRA_STREAM, shareUri)
    addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION) // 只给接收方这一次临时读权限
}
context.startActivity(Intent.createChooser(shareIntent, "分享报告"))

```

#### 2. Android 应用开发零基础到精通｜运行时权限与 `FileProvider` 跨应用安全共享文件：核查与边界

- **预期效果**：弹出系统分享面板，微信/邮件 App 可正常读取这份 PDF，且不会暴露你 App 的私有文件系统路径。

## 第二部分：协程、传统 XML、架构与现代数据链路

### 第 11 课 线程铁律、`Handler` 认知与 Kotlin 协程（`Coroutine`）实战

> **大白话类比**：主线程（UI 线程）每秒要画 60–120 帧画面，每帧只有 **8–16 毫秒**预算。如果在主线程里等 2 秒网络请求，屏幕冻死，超过 **5 秒** 系统直接弹 **ANR（Application Not Responding）**！

- **老项目里的 `Handler + Looper`**：主线程通过消息队列不断取消息画界面；子线程想改 UI，以前靠 `Handler(Looper.getMainLooper()).post { ... }` 投递回主线程（底层机制详见 [《Android Framework》](../android-framework-course/android_framework_course.html)）。
- **现代首选 Kotlin 协程（`Coroutine`）**：写起来像同步代码一样从上往下读，实际自动切线程、异常可 `try/catch`、**页面销毁自动取消防泄漏**。

```kotlin
class ArticleViewModel(private val repo: ArticleRepo) : ViewModel() {
    fun loadDetail(id: Long) {
        // viewModelScope 默认跑在 Dispatchers.Main.immediate，ViewModel 销毁时自动 cancel
        viewModelScope.launch {
            try {
                // withContext 切到 IO 线程池读网络/数据库；返回后自动切回主线程！
                val article = withContext(Dispatchers.IO) { repo.fetchById(id) }
                // 这里已经在主线程，安全更新 StateFlow / UI 状态
                _uiState.update { it.copy(article = article, loading = false) }
            } catch (e: CancellationException) {
                throw e // 保命铁律：绝不能吞掉 CancellationException，否则结构化并发取消机制失效！
            } catch (e: IOException) {
                _uiState.update { it.copy(error = "网络开小差了，请稍后重试", loading = false) }
            }
        }
    }
}

```

- **三个调度器别用反**：`Dispatchers.Main`（只更新 UI、极轻计算）、`Dispatchers.IO`（网络、读写文件、数据库）、`Dispatchers.Default`（JSON 大解析、排序、图像处理等 CPU 密集计算）。
- **主线程发同步网络请求的报错**：直接在主线程调用阻塞网络接口会立刻抛出 **`NetworkOnMainThreadException`**；一律切到 `Dispatchers.IO` 或异步回调。
- **读老项目 / AOSP 源码的 Java 速览**：新 App 多写 Kotlin，但 AOSP `frameworks/base` 中大量系统服务仍是 Java。进阶前先认熟 5 点：接口（`interface` 定契约）与实现类（`implements`）、`static`（全类共享）与 `final`（不可改）、封装 / 继承（`extends`） / 多态、`try / catch / finally`（`finally` 必执行用于释放锁/流），以及泛型 `List<String>`（编译期防类型错塞）。

---

### 第 12 课 XML 常用控件、`ConstraintLayout` 与 `ViewBinding`

- **布局进化**：老式多层嵌套 `LinearLayout` / `RelativeLayout` 会导致重复测量变卡；传统体系首选 **`ConstraintLayout`**（扁平化一层搞定复杂对齐，用 `app:layout_constraintStart_toEndOf`、`0dp` 即 `match_constraint`）。
- **`ViewBinding` 替代 `findViewById`**：在 `build.gradle.kts` 打开 `buildFeatures { viewBinding = true }`，编译期自动生成类型安全的 `ActivityMainBinding`，**绝不会找错 ID 或空指针崩溃**。

```xml
<!-- res/layout/item_task.xml：用 ConstraintLayout 扁平排布标题和右侧开关 -->
<androidx.constraintlayout.widget.ConstraintLayout
    xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:padding="16dp">

    <TextView
        android:id="@+id/tvTitle"
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:ellipsize="end"
        android:maxLines="1"
        app:layout_constraintStart_toStartOf="parent"
        app:layout_constraintEnd_toStartOf="@id/cbDone"
        app:layout_constraintTop_toTopOf="parent"
        app:layout_constraintBottom_toBottomOf="parent" />

    <CheckBox
        android:id="@+id/cbDone"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        app:layout_constraintEnd_toEndOf="parent"
        app:layout_constraintTop_toTopOf="parent"
        app:layout_constraintBottom_toBottomOf="parent" />
</androidx.constraintlayout.widget.ConstraintLayout>

```

### 第 13 课 长列表：`RecyclerView`、`Adapter` 与 `DiffUtil / ListAdapter`

- **核心原理（回收复用）**：1,000 条数据屏幕一次只放得下 10 行，滑出顶部的 `ViewHolder` 会放进回收池，直接换个数据从底部进来，省内存、极顺滑。
- **别再盲敲 `notifyDataSetChanged()`！** 它会强制刷新全屏所有可见行、丢掉插入删除动画。现代传统列表一律继承 **`ListAdapter<T, VH>(diffCallback)`**，底层用 **`DiffUtil`** 自动算出最小差异局部刷新。

```kotlin
data class TaskItem(val id: Long, val title: String, val done: Boolean)

class TaskAdapter(private val onToggle: (TaskItem) -> Unit) :
    ListAdapter<TaskItem, TaskAdapter.VH>(Diff) {

    class VH(val binding: ItemTaskBinding) : RecyclerView.ViewHolder(binding.root)

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): VH {
        val binding = ItemTaskBinding.inflate(LayoutInflater.from(parent.context), parent, false)
        return VH(binding)
    }

    override fun onBindViewHolder(holder: VH, position: Int) {
        val item = getItem(position)
        holder.binding.tvTitle.text = item.title
        holder.binding.cbDone.setOnCheckedChangeListener(null) // 复用坑：先清旧监听再设值！
        holder.binding.cbDone.isChecked = item.done
        holder.binding.cbDone.setOnCheckedChangeListener { _, _ -> onToggle(item) }
    }

    object Diff : DiffUtil.ItemCallback<TaskItem>() {
        override fun areItemsTheSame(a: TaskItem, b: TaskItem) = a.id == b.id       // 是否同一条记录
        override fun areContentsTheSame(a: TaskItem, b: TaskItem) = a == b        // 内容有没有变（data class 自动比较）
    }
}

```

### 第 14 课 `Fragment` 生命周期、防内存泄漏与经典坑点

- **Fragment 最大头号坑**：Fragment 的**实例寿命比它的 View 寿命长**（放进返回栈时只销毁 View 不销毁 Fragment）！所以 Fragment 里用 `ViewBinding` **必须在 `onDestroyView()` 把 `_binding = null`**，否则视图树整个泄漏在内存里。
- 同样，Fragment 中观察 `Flow / LiveData` 必须用 **`viewLifecycleOwner`** 而不是 `this`。

```kotlin
class TaskListFragment : Fragment(R.layout.fragment_task_list) {
    private var _binding: FragmentTaskListBinding? = null
    private val binding get() = _binding!! // 仅在 onViewCreated ~ onDestroyView 之间合法访问

    override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
        super.onViewCreated(view, savedInstanceState)
        _binding = FragmentTaskListBinding.bind(view)
        // 用 viewLifecycleOwner，视图销毁自动停止收集
        viewLifecycleOwner.lifecycleScope.launch {
            viewLifecycleOwner.repeatOnLifecycle(Lifecycle.State.STARTED) {
                viewModel.uiState.collect { state -> /* 刷新 RecyclerView */ }
            }
        }
    }

    override fun onDestroyView() {
        super.onDestroyView()
        _binding = null // 保命必写：释放 ViewBinding 防内存泄漏
    }
}

```

---

### 第 15 课 `ViewModel` + `StateFlow` + `SharedFlow`（附 `LiveData` 老项目对照）

- **持续状态用 `StateFlow`**（如 loading / 列表 / 错误文案，永远有当前值、自带防抖去重）；
- **一次性事件用 `SharedFlow` / `Channel`**（如弹 Toast、跳登录页，用 `StateFlow` 弹 Toast 会导致旋转屏幕又弹一次）；
- **老项目里的 `LiveData`**：生命周期感知但绑定 Android 平台；新代码一律 `StateFlow`，老项目可通过 `.asFlow()` / `.asLiveData()` 平滑互转。

```kotlin
data class TaskUiState(
    val loading: Boolean = false,
    val items: List<TaskItem> = emptyList(),
    val error: String? = null
)

class TaskViewModel(private val repo: TaskRepository) : ViewModel() {
    private val _uiState = MutableStateFlow(TaskUiState(loading = true))
    val uiState: StateFlow<TaskUiState> = _uiState.asStateFlow() // 对外只暴露只读，防 UI 乱改

    // 一次性事件（extraBufferCapacity 防止未收集时丢失）
    private val _events = MutableSharedFlow<String>(extraBufferCapacity = 1)
    val events: SharedFlow<String> = _events.asSharedFlow()

    fun saveTask(title: String) {
        if (title.isBlank()) {
            _events.tryEmit("标题不能为空")
            return
        }
        viewModelScope.launch { /* 写入 repo */ }
    }
}

// Compose 收集标准写法（退后台自动暂停收集，省电零泄漏！）
val state by viewModel.uiState.collectAsStateWithLifecycle()

```

### 第 16 课 计算机网络“够用版”基础（TCP / UDP / HTTP / HTTPS / Socket）

#### 一句话大白话
大厂和手机厂面试常把「**操作系统 + 算法 + 计算机网络**」并称基础三件套。学完这一课，以后就算面试官突然拐到网络上，你也能稳稳接住。

#### 1. 寄快递视角看分层与协议
```text
应用层 (HTTP / HTTPS / DNS)  ← 决定信纸上写什么格式（网页/JSON/接口）
传输层 (TCP / UDP)           ← 决定怎么送（挂号信必须确认 vs 喊话发出去不管）
网络层 (IP)                  ← 决定收件地址（哪台机器）
链路层 (Wi-Fi / 蜂窝 / 以太网) ← 真正走网线或无线电波
```

#### 2. TCP vs UDP（面试必对比）
| 维度 | TCP（像打电话/挂号信） | UDP（像寄明信片/对讲机） |
| --- | --- | --- |
| 连接 | 先建立连接（三次握手） | 不用建连，直接发 |
| 可靠性 | 丢了重传、乱序排好、流量/拥塞控制 | 可能丢包、乱序 |
| 速度与开销 | 稍微慢一点、头大（20B+） | 更快更轻量（头 8B） |
| 常见场景 | 登录、接口请求、下载、HTTP/HTTPS | 语音通话、直播低延迟、DNS、游戏实时位置 |

#### 3. TCP 三次握手与四次挥手（秒懂版）
- **三次握手（建立连接）**：① 客户端：“听得到我吗？”（`SYN`）→ ② 服务端：“听得到，你听得到我吗？”（`SYN+ACK`）→ ③ 客户端：“我也听得到，开聊！”（`ACK`）。*为什么不是两次？防止网络里兜圈迟到的旧请求让服务端白等。*
- **四次挥手（断开连接）**：① A：“我说完了”（`FIN`）→ ② B：“知道了，等我把话说完”（`ACK`）→ ③ B：“我也说完了”（`FIN`）→ ④ A：“收到，拜拜！”（`ACK`）。**注意**：A 发完最后一次 `ACK` 后要等 `2MSL`（`TIME_WAIT` 状态），防止 B 没收到重发 `FIN`，也防旧包串到新连接里。

#### 4. HTTP vs HTTPS（为什么更安全？）
- **HTTP** 是明文送信，中间路由器随便偷看篡改。
- **HTTPS** = HTTP + **TLS 加密**。聪明的地方在于**混合加密**：先用**非对称加密**（公钥加密、私钥解密，配合权威证书 **CA** 防假冒网站）安全地商量出一把临时暗号，聊天全程改用更快的**对称加密**。

#### 5. Android 里的网络与 Socket
- **Socket** 是操作系统给你操作 TCP/UDP 的插口。Android 的网络连接管家是 **`ConnectivityService`** 和 **`NetworkStack`**（Mainline 模块），帮你在 Wi-Fi、5G、蓝牙共享之间无缝选路；另外 Framework 本地通信（如 `Zygote`、`InputChannel`）也常用 **Unix Domain Socket**（不走网卡，只在手机本机传）。

#### 面试常问
- **问：HTTPS 为什么不全程用非对称加密，而要“非对称交换密钥 + 对称传数据”？**
- **答**：非对称加密（如 RSA/ECDH）计算开销大、慢；对称加密（如 AES）速度极快。先用非对称+证书安全协商会话密钥，再用对称加密传业务数据，兼顾安全性与性能。

#### 动手小练习
思考一个日常场景：你在地铁里用微信语音通话，为什么它底层更倾向 UDP 而不是死磕 TCP 重传？*（提示：两秒前没听清的半个字，重传过来反而卡住现在的声音！）*

---

### 第 17 课 网络层实战：`OkHttp` + `Retrofit` + `Kotlinx Serialization`（附 `Gson` 对照）

- 为什么推荐 `Kotlinx Serialization` 替代老 `Gson`？**`Gson` 靠反射，遇到 Kotlin 非空字段后端返 `null` 会悄悄塞进 `null` 等你崩溃**；`Kotlinx Serialization` 在编译期生成解析代码、严格遵守 Kotlin 可空类型。
- **生产必配 4 件套**：**超时时间**、**鉴权拦截器（`Interceptor`）**、**无感刷新 Token（`Authenticator`）**、**仅 Debug 构建打印 `HttpLoggingInterceptor`**（Release 严禁打印 Token/密码到 Logcat）。

```kotlin
val json = Json { ignoreUnknownKeys = true; coerceInputValues = true } // 后端加新字段不崩！

val okHttp = OkHttpClient.Builder()
    .connectTimeout(10, TimeUnit.SECONDS)
    .readTimeout(15, TimeUnit.SECONDS)
    .addInterceptor { chain ->
        val req = chain.request().newBuilder()
            .header("Authorization", "Bearer ${tokenStore.current()}") // 统一带 Token
            .build()
        chain.proceed(req)
    }
    .build()

interface TaskApi {
    @GET("api/v1/tasks")
    suspend fun fetchTasks(@Query("page") page: Int): List<TaskDto> // 直接 suspend，不用 Call.enqueue 回调地狱
}

```

### 第 18 课 图片加载：`Coil 3` 异步解码、降采样与缓存

- 永远别直接 `BitmapFactory.decodeFile()` 把手机拍的 4000×3000 原图塞进小头像（一张未压缩 `ARGB_8888` 就占 `4000×3000×4 ≈ 48MB` 内存，
几张直接 **`OutOfMemoryError`**）。

```kotlin
// 1. 全局自定义 ImageLoader（在 Application 中实现 SingletonImageLoader.Factory）
val imageLoader = ImageLoader.Builder(context)
    .memoryCache {
        MemoryCache.Builder().maxSizePercent(context, 0.25).build() // 最多占可用堆内存 25%
    }
    .diskCache {
        DiskCache.Builder()
            .directory(context.cacheDir.resolve("coil_cache"))
            .maxSizeBytes(128L * 1024 * 1024) // 磁盘缓存上限 128MB
            .build()
    }
    .crossfade(true)
    .build()

// 2. Compose 中按控件尺寸降采样 + 占位图 + 失败兜底 + 无障碍描述
AsyncImage(
    model = ImageRequest.Builder(LocalContext.current)
        .data(imageUrl)
        .size(Size(288, 288))    // 明确目标像素尺寸时解码更省内存
        .crossfade(true)          // 淡入过渡，减少闪烁
        .build(),
    contentDescription = "商品封面图", // 无障碍描述别漏！
    contentScale = ContentScale.Crop,
    modifier = Modifier.size(96.dp).clip(RoundedCornerShape(12.dp))
)

```

- **高频进阶细节**：
  - **格式与硬件位图**：列表头像/封面优先由服务端返回 **WebP** 缩略图；Coil 默认开启 `allowHardware(true)` 把像素放显存省 Java 堆，只有需要用 `Canvas` 读取像素或截图时才设 `.allowHardware(false)`。
  - **动图与 SVG**：GIF/动画 WebP、SVG 需分别引入对应 Decoder 扩展模块，不要误以为开箱即全部支持；注意 `Coil 3` 默认不带网络引擎，需按需接入 `coil-network-okhttp`。
  - **OOM 排查口诀**：先看原图尺寸是否未降采样 → 再看是否关闭了缓存键导致 URL 带变动签名参数（每次都重下重解码）→ 最后查是否在列表里持有巨大 `Bitmap` 引用。

### 第 19 课 本地存储：`Preferences DataStore` 与 `Room`（含数据库迁移）

- **轻量配置（深浅色、开关、引导页已读）**：用基于协程/Flow 的 **`Preferences DataStore`**，彻底告别易卡主线程且可能丢数据的 `SharedPreferences`。
- **结构化业务数据**：用 **`Room`**（编译期校验 SQL 语法！DAO 直接返回 `Flow<List<TaskEntity>>`，数据库一改 UI 自动刷新）。
- **重要警告**：上线后修改表结构必须编写 `Migration`。**不要在正式版启用 `fallbackToDestructiveMigration()`**，否则用户升级后本地数据会被清空。

```kotlin
@Entity(tableName = "tasks")
data class TaskEntity(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val title: String,
    val done: Boolean = false,
    val updatedAt: Long = System.currentTimeMillis()
)

@Dao
interface TaskDao {
    @Query("SELECT * FROM tasks ORDER BY updatedAt DESC")
    fun observeAll(): Flow<List<TaskEntity>> // 响应式观察，表变更自动推新列表

    @Upsert // Room 2.5+ 插入或更新一步搞定
    suspend fun upsert(task: TaskEntity)
}

// 正式版数据库升级：从 v1 给 tasks 表安全新增 priority 列
val MIGRATION_1_2 = object : Migration(1, 2) {
    override fun migrate(db: SupportSQLiteDatabase) {
        db.execSQL("ALTER TABLE tasks ADD COLUMN priority INTEGER NOT NULL DEFAULT 0")
    }
}

```

### 第 20 课 大数据分页加载：`Paging 3` 与 `RemoteMediator`

当接口一次可能返回几千/几万条记录（商品流、动态、聊天记录）时，别手写一堆 `page / isLoading / hasMore / 防抖` 变量，
用官方 **`Paging 3`** 接管滑动触发下一页、错误重试与 **`RemoteMediator` 本地缓存（断网照样翻页）**。

```kotlin
class TaskPagingSource(private val api: TaskApi) : PagingSource<Int, TaskDto>() {
    override suspend fun load(params: LoadParams<Int>): LoadResult<Int, TaskDto> {
        val page = params.key ?: 1
        return try {
            val data = api.fetchTasks(page)
            LoadResult.Page(
                data = data,
                prevKey = if (page == 1) null else page - 1,
                nextKey = if (data.isEmpty()) null else page + 1
            )
        } catch (e: IOException) {
            LoadResult.Error(e) // 列表底部自动切出“点击重试”状态
        }
    }

    override fun getRefreshKey(state: PagingState<Int, TaskDto>): Int? = null
}

// Compose 中同时处理首屏刷新 / 底部追加 / 失败重试三种 LoadState：
// val items = viewModel.pagerFlow.collectAsLazyPagingItems()
// when (val s = items.loadState.refresh) {
//     is LoadState.Loading -> FullScreenSpinner()
//     is LoadState.Error -> RetryBanner(onRetry = { items.retry() })
//     else -> LazyColumn { /* items.loadState.append 同理处理底部加载更多或重试 */ }
// }

```

- **切记 `.cachedIn(viewModelScope)`**：在 `ViewModel` 里对 `Pager(...).flow.cachedIn(viewModelScope)`，否则每次横竖屏转屏或返回页面都会丢失已拉取分页并重新打爆第一页接口。

### 第 21 课 离线优先（`Offline-First`）架构与单一数据源（SSOT）

> **大白话类比**：用户坐地铁进隧道点开 App，如果屏幕转圈圈等 10 秒接口返回“网络错误”，体验极差。**离线优先** = **先 0ms 读本地 `Room` 立刻出画面（SSOT 单一数据源）→ 后台静默请求接口 → 结果写回 `Room` → `Flow` 自动刷新界面！**

- **写操作同样抗弱网（Outbox 发件箱模式）**：用户新建/修改任务时，先写进本地 `Room`（标记 `syncStatus = PENDING` 并生成客户端 UUID 作为 **`clientRequestId` 幂等键**），立刻给用户成功反馈；再由 **`WorkManager`** 在检测到有网时后台补传服务器，服务端按 `clientRequestId` 去重防插两条。

| 同步策略 | 适用业务 | 冲突处理方式 | 风险提醒 |
| :--- | :--- | :--- | :--- |
| **Last-Write-Wins（最后写入胜）** | 个人笔记、简单偏好 | 比较服务端 `updatedAt` 时间戳（勿信本地时钟） | 多端同时改可能静默覆盖对方字段 |
| **字段级合并 / 版本号乐观锁** | CRM、协作任务、记账 | 携带 `version`，冲突返 `409` 由端侧提示合并 | 需要前端提供冲突 UI 或合并逻辑 |
| **操作日志重放（Event/CRDT）** | 多人文档、白板 | 记录增量操作序列自动收敛 | 实现成本高，普通增删改查别过度设计 |

```kotlin
// 推荐仓库层 SSOT 结构：UI 永远只观察 Room Flow，不直接消费 Retrofit 返回列表
class TaskRepository(
    private val dao: TaskDao,
    private val api: TaskApi,
    private val syncScheduler: SyncScheduler
) {
    fun observeTasks(): Flow<List<TaskEntity>> = dao.observeAll()

    suspend fun addLocalFirst(title: String) {
        val clientId = UUID.randomUUID().toString()
        dao.upsert(TaskEntity(clientRequestId = clientId, title = title, syncStatus = "PENDING"))
        syncScheduler.enqueueImmediateSync() // 交 WorkManager 联网补传
    }

    suspend fun refreshFromRemote(): Result<Unit> = runCatching {
        val remote = api.fetchTasks()
        dao.upsertSyncedInTransaction(remote) // 仅覆盖已同步行，别冲掉本地 PENDING 草稿！
    }
}

```

- **头号大坑**：全量刷新接口返回后，不要直接 `DELETE FROM tasks` 再 `INSERT ALL`；如果用户还有 `PENDING` 未上传数据，会被瞬间清空，务必用事务只更新已同步记录，或保留 `syncStatus != 'SYNCED'` 的本地脏行。

### 第 22 课 通知渠道（`NotificationChannel`）与后台任务 `WorkManager`

1. **通知渠道（Android 8.0+ 必建）**：不先建 Channel 直接发通知会静默失败、啥也不弹！Android 13+ 还要先申请 `POST_NOTIFICATIONS` 运行时权限。
2. **后台任务（`WorkManager`）**：现代系统严厉限制后台常驻保活与杀进程；凡“联网后自动同步草稿 / 每天定时提醒”等可靠任务，一律交给 **`WorkManager`**，支持约束条件（仅 Wi-Fi / 充电中）与失败指数退避重试。

```kotlin
// 1. 创建通知渠道（应用启动时调一次，重复调用无副作用）
if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
    val ch = NotificationChannel("sync_channel", "数据同步通知", NotificationManager.IMPORTANCE_DEFAULT)
    context.getSystemService(NotificationManager::class.java).createNotificationChannel(ch)
}

// 2. 用 WorkManager 提交“仅联网时执行”的可靠同步任务
val req = OneTimeWorkRequestBuilder<SyncWorker>()
    .setConstraints(Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build())
    .setBackoffCriteria(BackoffPolicy.EXPONENTIAL, 30, TimeUnit.SECONDS) // 失败自动退避重试
    .build()
WorkManager.getInstance(context).enqueueUniqueWork("sync_tasks", ExistingWorkPolicy.KEEP, req)

```

### 第 23 课 依赖注入（`Hilt`）与分层架构（对比 `Dagger / Koin`）

> **大白话类比**：不要让厨师（`ViewModel`）每次做菜都自己跑出去种菜养猪（到处 `new Retrofit()`、`Room.databaseBuilder()`）；由专门的供应链管家（**依赖注入框架**）统一配好原料递进来，这样写单元测试时才能轻松把真接口换成假 Mock。

- **选型对比**：**`Hilt`**（Google 官方封装在 `Dagger` 之上，编译期安全、Android 生态标配）、**`Dagger`**（老牌重型，定制极强但学习陡峭）、**`Koin`**（纯 Kotlin DSL，上手超快、无注解处理器开销，适合中小项目和 Kotlin Multiplatform）。

```kotlin
@HiltAndroidApp class MyApp : Application() // 1. 挂载全应用依赖容器

@Module
@InstallIn(SingletonComponent::class)
object NetworkModule {
    @Provides @Singleton
    fun provideTaskApi(okHttp: OkHttpClient): TaskApi =
        Retrofit.Builder()
            .baseUrl("https://api.example.com/")
            .client(okHttp)
            .addConverterFactory(Json { ignoreUnknownKeys = true }.asConverterFactory("application/json".toMediaType()))
            .build()
            .create(TaskApi::class.java)
}

@HiltViewModel
class MainViewModel @Inject constructor(private val repo: TaskRepository) : ViewModel() // 2. 自动注入！

```

---

## 第三部分：性能安全、发布交付与高频系统能力

### 第 24 课 性能与崩溃排障与启动加速与流畅度进阶

| 排查工具 | 适用问题 | 用法 |
| :--- | :--- | :--- |
| **`LeakCanary`** | Activity / Fragment 内存泄漏 | 只需 `debugImplementation(...)` 一行依赖，零代码自动弹泄漏引用链！（头号元凶：把短命 `Activity Context` 塞进单例/长协程，应改用 `applicationContext`） |
| **`StrictMode`** | 开发期悄悄在主线程读写磁盘/网络 | 在 Debug 版 `Application.onCreate()` 开启 `detectAll().penaltyLog()`，一踩线立刻在 Logcat 告警 |
| **`Android Studio Profiler`** | 掉帧卡顿、CPU 飙升、内存抖动 | 录一段滑动/操作，看火焰图找出耗时最长的函数和频繁 GC 分配 |
| **`Layout Inspector`** | Compose 无效疯狂重组 | 开启 Recomposition Counts，一眼揪出输入 1 个字就重组 50 次的列表项，给参数加 `@Immutable` / 不可变集合 |
| **`App Inspection`** | 查本地库、网络与后台任务 | Android Studio 内置实时透视 **Room / SQLite 表数据**、网络请求参数与响应体，以及 **`WorkManager` 任务状态** |
| **`ANR` 排查** | 主线程卡超 5 秒（输入事件）/ 10 秒（前台广播） | 看 `/data/anr/traces.txt`、`adb bugreport` 或 Play Vitals 中 `main` 线程卡在哪一把锁或 I/O 上 |
| **`Perfetto` / `dumpsys meminfo`** | 系统级卡顿与原生内存暴涨 | 用 `adb shell dumpsys meminfo com.your.pkg` 区分 Java Heap / Native Heap / Graphics 显存 |

- **线上高频 6 类内存泄漏速查**：① 单例/静态字段持有 `Activity`；② `Handler` 非静态内部类延迟消息未 `removeCallbacksAndMessages(null)`；③ 广播/监听器/传感器注册了没在 `onStop/onDestroy` 反注册；④ `WebView` 未从父容器移除就调 `destroy()`；⑤ `Fragment` 把 View 绑定存属性但未在 `onDestroyView` 置空；⑥ 长生命周期协程作用域（如 `GlobalScope`）捕获了界面对象。
- **线上崩溃监控闭环**：正式版必接 **`Firebase Crashlytics`** 或 **`Sentry`**（需在用户**同意隐私政策后**初始化），自动按版本聚合同类崩溃并配合 `mapping.txt` 还原混淆堆栈。

<hr class="ztjh-merge-sep" />

**衔接：启动加速与流畅度进阶：`Baseline Profile` 与包体优化**

- **先分清 3 种启动指标**（面试必考）：
  - **冷启动（Cold Start）**：进程不存在，从零拉起 `Application` + 首个 `Activity`（优化重点！健康目标通常 `< 1.5s`）；
  - **温启动（Warm Start）**：进程还在，但 `Activity` 被重建；
  - **热启动（Hot Start）**：进程与 `Activity` 都在后台，直接切回前台。
- **冷启动提速 4 步法**：① 用 **`Jetpack App Startup`** 统一梳理初始化依赖，非首屏必需 SDK（广告/分享/反馈）全部懒加载或同意隐私后异步初始化；② 首帧 `Application.onCreate()` 禁同步读大文件/数据库；③ 接入 **`Baseline Profile`（基准配置文件）** + **`Macrobenchmark`** 实测对比，安装时提前 AOT 编译热点启动/滑动路径，官方典型案例可明显缩短冷启动和减少首滑掉帧；④ 排查主线程绘制过度渲染（**Debug GPU Overdraw** 消灭大面积深红，减少无意义背景色叠加）。
- **包体瘦身三板斧（先开 `APK Analyzer` 找最大的文件）**：① 大位图转 `WebP` / 矢量图 `VectorDrawable`；② 开 R8 代码压缩和资源收缩（`isMinifyEnabled` + `isShrinkResources`）；③ 按架构拆分 ABI（`arm64-v8a` 为主流）与 `resourceConfigurations` 裁掉不需要的多语言资源。

### 第 25 课 传统 View 与自定义绘制衔接

- 若老项目 XML / `Fragment` 中需要嵌入声明式 UI，或反向嵌入 `WebView`/地图，使用 `ComposeView`（设置 `ViewCompositionStrategy.DisposeOnViewTreeLifecycleDestroyed` 防泄漏）与 `AndroidView`；完整的 Compose 教学请直接阅读独立课程 [《Jetpack Compose 现代声明式 UI 实战》](../jetpack-compose-course/Jetpack_Compose现代声明式UI实战教程.html)。
- **进阶路线**：需要深入三大测量布局绘制流程、事件分发冲突与 `Canvas` 自绘，继续往下读本课后续 **自定义 View 精通** 章节。

> **衔接新课**：自定义 View、Canvas、触摸分发、动画与渲染性能已独立为 [《Android 自定义 View、Canvas 绘制与事件分发（20 课）》](../android-custom-view-canvas-course/android_custom_view_canvas_course.html)，完成本课基础后可直接继续。

### 第 26 课 自动化测试：`JUnit`、`Espresso` 与 UI 冒烟

- **金字塔原则**：底盘多写毫秒级 **`JUnit` 单元测试**（跑在 JVM 无需手机，测 `ViewModel`、`Repository`、日期/金额计算与 `StateFlow`）；XML 页面用 **`Espresso`** 做 UI 自动化（Compose UI Testing 详见 [《Jetpack Compose 实战》](../jetpack-compose-course/Jetpack_Compose现代声明式UI实战教程.html)）；少量端到端冒烟验证。
- **`Fake` 优先于过度 `Mock`**：写一个内存版 `FakeTaskRepository`（带 `MutableStateFlow`）比用 `Mockito/MockK` 堆十行 `every { ... } returns ...` 更贴近真实行为、重构不容易碎！测 `Flow` 异步发射序列时推荐使用 **`Turbine`** 库（`flow.test { assertEquals(..., awaitItem()) }`）。需要依赖简单 Android Framework 类（如 `Uri` / `SharedPreferences`）又不想开模拟器时，可用 **`Robolectric`** 在 JVM 本地仿真运行。

```kotlin
// JUnit + kotlinx-coroutines-test 测 ViewModel（纯 JVM 秒跑，无需模拟器）
class TaskViewModelTest {
    @Test
    fun blankTitle_emitsErrorMessage() = runTest {
        val vm = TaskViewModel(FakeTaskRepository())
        // 收集一次性事件验证空标题不会入库且发出友好提示
        val events = mutableListOf<String>()
        val job = launch { vm.events.collect { events.add(it) } }
        vm.saveTask("   ")
        advanceUntilIdle()
        assertEquals(listOf("标题不能为空"), events)
        job.cancel()
    }
}

```

### 第 27 课 移动安全底线

- **安全三条红线**：① **严禁硬编码服务端私密 API Key / AK-SK 到 `BuildConfig` 或代码**（反编译 `jadx` 3 秒全看光！敏感接口一律走自己后端中转鉴权）；② 正式版禁用明文 HTTP（如下方 `network_security_config.xml`）；③ `WebView` 默认关闭非必要 `JS` 桥接与本地文件访问（详见第 53 课）。

```xml
<!-- res/xml/network_security_config.xml（并在 Manifest <application> 中引用） -->
<network-security-config>
    <base-config cleartextTrafficPermitted="false" />
    <!-- 仅在 Debug 构建变体里覆盖允许连本地测试服 -->
</network-security-config>

```

- **R8 代码混淆瘦身**：在 `release` 构建开启 `isMinifyEnabled = true`、`isShrinkResources = true`（注意：用了反射 / Gson / JNI 的类必须加 `@Keep` 或 `-keep` 规则，否则正式包字段名变 `a/b/c` 全解析为空值闪退！Kotlinx Serialization 编译期生成代码，对 R8 更友好）。
- **`mapping.txt` 保命存档与堆栈还原**：每次发版产生的 `app/build/outputs/mapping/release/mapping.txt` 必须归档上传至 Crashlytics / Sentry，或本地用 SDK 自带的 **`retrace`** 命令还原线上 `a.b.c()` 混淆堆栈！生物识别、`Keystore` 与防篡改详见第 27 课。

<hr class="ztjh-merge-sep" />

**衔接：签名密钥（`Keystore`）安全保管与正式包（`AAB / APK`）构建**

- **保命警告**：签名证书 `.jks / .keystore` 与密码**绝不能提交到 Git**，必须**加密冷备份 2 份**（一旦丢失，永远无法给线上已发布 App 推送覆盖更新！Google Play 强烈建议开启 **Play App Signing**，把 Upload Key 和真实 App Signing Key 分开，哪怕 Upload Key 丢了还能找 Google 重置）。
- **APK 签名演进（V1 → V4）**：老 **V1（JAR 签名）** 慢且易被改元数据；**V2（全文件校验，Android 7.0+）** 防篡改且验签快；**V3（支持密钥轮换，Android 9+）**；**V4（流式增量安装，适合调试大包）**。正式发布务必保留 V2/V3。

```bash
# 生成正式发布用 Keystore（务必妥善冷备，密码勿写入命令行历史或仓库）
keytool -genkeypair -v -keystore release-upload.jks \
  -keyalg RSA -keysize 2048 -validity 10000 -alias upload
# 校验已签 APK 签名方案版本
apksigner verify --verbose app-release.apk

```

- **`AAB` vs `APK`**：Google Play 上架强制提交 **`AAB`（Android App Bundle）**（商店按用户手机 CPU/屏幕密度下发瘦身切片）；国内应用商店与官网直装通常需要 **`APK`**，并用 **`productFlavors`** 区分多渠道或开发/测试/生产环境（完整 Gradle 写法见附录 D，多商店提审详见第 29 课与 [《App 上架实战》](../app-store-publishing-course/App上架发布全流程实战_GooglePlay_AppStore_华米OV_鸿蒙教程.html)）。

### 第 28 课 `GitHub Actions` CI 自动化流水线

别再每次手动“点了 Build 忘了跑测试就发包”。

配一份最小 CI，每次 push/PR 自动检查编译、Lint 和单元测试：

```yaml
# .github/workflows/android-ci.yml（最小可用 CI，需按项目 JDK/SDK 版本核对）
name: Android CI
on:
  push: { branches: [ "main" ] }
  pull_request: { branches: [ "main" ] }
jobs:
  build-and-check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: "17" # 与 AGP 8.x 对齐
      - uses: gradle/actions/setup-gradle@v4
      - name: 编译 + 单元测试 + Lint
        run: ./gradlew testDebugUnitTest lintDebug assembleDebug

```

- 正式签名的 `KEYSTORE_BASE64` / 密码放进仓库 **GitHub Secrets**，构建时临时解码、用完删除，**严禁贴进 YAML 或仓库！**
- **建议追加静态质量门禁**：在 CI 中串联 **`ktlintCheck` / `spotlessCheck`**（格式统一）、**`detekt`**（圈复杂度/潜在空指针/长函数拦截）与 **`lintRelease`**，让代码风格问题在 PR 阶段就被自动拦截，而不是靠人工 Code Review 吵架。
- **`AGP 9.x` 构建新标准（搭配 Gradle 9+）**：① **内置 Kotlin（Built-in Kotlin）**，精简插件配置；② 全面切到新版公开 DSL 接口（移除旧 Variant API，统一用懒加载 **`androidComponents {}`**）；③ 做 KMP 跨端共享模块改用专用插件 **`com.android.kotlin.multiplatform.library`**；④ **R8** `-keepattributes` 优化更严格，升级前务必核对反射/序列化保留规则。

### 第 29 课 上架合规清单：`Google Play` 与国内应用商店隐私红线

写完代码不代表能过审！以下是真实拒审高频区（**每年政策有变动，以官方最新审核文档为准**）：
1. **隐私政策“同意前零收集”**：用户未主动点击“同意隐私协议”前，**严禁初始化任何会读取设备 ID / OAID / 定位 / 安装列表的第三方 SDK**（如统计、广告、推送）！
2. **权限最小化与场景说明**：每个危险权限必须有明晰业务场景；不要为了“以后可能用”提前申请。
3. **账号注销与数据删除**：只要有注册登录功能，App 内必须提供方便可达的**注销账号入口**。
4. **`Target SDK`、`16 KB` 页对齐与合规披露**：跟进官方年度 `Target SDK` 与 **Android 15/16 `16 KB` 内存页对齐**要求（详见第 62 课）；Google Play 需填写《数据安全表单》并推荐配合**灰度放量（Staged Rollout：1% → 10% → 50% → 100%）**；国内商店需准备软件著作权 / ICP App 备案 / 第三方 SDK 清单与隐私政策链接。
5. **系统自动备份隐私防漏**：默认 `android:allowBackup="true"` 可能把用户登录态或本地草稿自动上传云盘，应在 Manifest 中明确配置 `android:dataExtractionRules` 与 `android:fullBackupContent` 排除敏感 `DataStore` 与密钥库相关文件。

---

### 第 30 课 独立开发并真机运行「离线优先个人记账 / 任务 App」

把本课 1–34 课真正串成一个**能放进简历、能当面演示的作品**：
- **核心功能**：新增/编辑/勾选/删除（`Room` + `Upsert` + `Migration`）+ 搜索过滤（`derivedStateOf`）+ 分类统计 + 远程同步模拟（`Retrofit` + `Offline-First` + `WorkManager` 退避重试）+ 到点提醒（`NotificationChannel` + 运行时权限）。
- **工程质量验收清单（逐项打勾）**：
  - [ ] 使用 `ViewModel + StateFlow + collectAsStateWithLifecycle()`，连续旋转横竖屏 3 次不丢输入和列表滚动位置；
  - [ ] 暗色模式、Edge-to-Edge（不遮状态栏与手势条）、无障碍 `contentDescription` 与 `sp` 大字号正常；
  - [ ] 飞行模式断网冷启动秒开有数据，连网后自动同步无重复记录；
  - [ ] `LeakCanary` 连续切换页面无泄漏告警，`StrictMode` 无主线程 I/O 违规；
  - [ ] 至少 5 条 `JUnit` 单元测试 + 1 条 `Compose Testing` 关键路径通过；
  - [ ] `release` 包开启 `R8` 混淆 + `mapping.txt` 归档 + 独立 `Keystore`（未入 Git）签名安装成功；
  - [ ] 无 `BuildConfig` 硬编码密钥、隐私弹窗同意前零 SDK 初始化。

完成后，你已经真正打通了现代 Android 应用开发全链路！

接下来可根据方向继续进阶：

| 你在本课已掌握的 App 能力 | 背后对应的 Framework 与 AOSP 课程（147 课） |
| :--- | :--- |
| 点 ▶ 安装并启动 App | `PMS` 安装（第 23 课）+ `Zygote / ATMS` 启动（第 17、22 课） |
| `Activity` 7 个生命周期回调 | `ClientTransaction` 与 `ActivityThread`（第 22 课 & 走读 3） |
| `Intent` 跨页 / `startService` / 广播 | `Binder` 一次拷贝与 `AMS` 调度（第 18–19、24 课） |
| 协程切主线程 / `Handler` | `Looper` + `epoll` + `SyncBarrier`（第 20 课 & 走读 4） |
| `ConstraintLayout` / `Compose` 掉帧 | `VSync` + `Choreographer` + `SurfaceFlinger`（第 28、32、34 课） |
| `Dialog` / 键盘遮挡 / 全面屏避让 | `WMS`、`Window Token`、`Insets`、`IMMS`（第 30–31、66–67 课） |
| `Room` / `MediaStore` 读写慢 | `vold` + 分区存储 `FUSE`（第 26 课） |
| `Logcat` / 卡顿 / `LeakCanary` | `traces.txt`、`Tombstone`、`Perfetto`、`hprof`（第 39–45 课） |

- **第五至第八部分（第 31～50 课 · 自定义 View 与绘制实战）**
- [《Android Framework 与 AOSP 完整教程（147 课）》](../android-framework-course/android_framework_course.html)
- [《JNI / NDK》](../jni-ndk-course/JNI与Android_NDK跨语言原生开发教程.html)
- [《App 上架实战》](../app-store-publishing-course/App上架发布全流程实战_GooglePlay_AppStore_华米OV_鸿蒙教程.html)

### 第 31 课 Activity 启动模式（`LaunchMode`）与任务栈深度专题

> **大白话类比**：把手机屏幕想象成一叠扑克牌（**Task 任务栈**），按返回键就是抽走最上面那张。如果不懂启动模式，点通知跳首页、微信支付回调跳订单页、重复点按钮时，用户按 5 次返回键还退不出去，甚至出现“两个登录页叠在一起”的灵异 Bug！

| 启动模式 | 入栈行为 | 典型适用场景 | 经典坑点 |
| :--- | :--- | :--- | :--- |
| **`standard`**（默认） | 每次启动都在栈顶新建实例 | 普通详情页、商品页 | 连点两次按钮叠两层相同页面（应防抖） |
| **`singleTop`** | 仅当**已在栈顶**时复用，触发 `onNewIntent()` | 通知点击页、搜索结果页 | 不在栈顶时仍会新建一份。 |
| **`singleTask`** | **栈内复用**：清掉它上面的所有页面回到它，触发 `onNewIntent()` | **App 首页、主框架页** | 会把上方临时页面全销毁；配合 `taskAffinity` 会开新任务栈。 |
| **`singleInstance`** | 独占一个独立任务栈，栈里永远只有它自己 | 来电界面、闹钟全屏提醒 | 跳转体验割裂，日常业务极少用 |

```kotlin
// 常见实战：从通知或支付结果页安全回到首页并清空中间页，同时传入最新 Intent
val intent = Intent(context, MainActivity::class.java).apply {
    flags = Intent.FLAG_ACTIVITY_CLEAR_TOP or Intent.FLAG_ACTIVITY_SINGLE_TOP
    putExtra("open_tab", "orders")
}
context.startActivity(intent)

// 对应在 MainActivity 里记得覆盖 onNewIntent，否则拿到的还是老 intent！
override fun onNewIntent(intent: Intent) {
    super.onNewIntent(intent)
    setIntent(intent) // 关键！更新 getIntent() 返回值
    handleOpenTab(intent.getStringExtra("open_tab"))
}

```

- **进程被杀恢复（Process Death）防坑**：用户在后台切微信聊了半小时，系统为省内存杀掉了你的进程；切回时系统会按任务栈重建页面，普通内存单例全归零！关键页面参数务必通过 **`SavedStateHandle`** 或 `rememberSaveable` 保存（勿塞大图/大列表，防 `TransactionTooLargeException`）。

### 第 32 课 `PendingIntent`、`AlarmManager`、`JobScheduler` 与 `Doze` 省电适配

> **核心变化**：Android 6.0 引入 **Doze（低电耗模式）** 与 **App Standby（应用待机）**，手机息屏静置几分钟就会冻结网络、延迟普通闹钟和后台任务；盲目做“双进程保活 / 无声音乐保活”不仅耗电被杀，还会被 Google Play 与国内商店直接下架！

| 调度工具 | 核心特点 | 推荐业务场景 | 关键权限 / 版本红线 |
| :--- | :--- | :--- | :--- |
| **`WorkManager`**（首选） | 内部按版本自动委托 `JobScheduler`；可持久化、重启不丢、支持约束与退避 | 同步草稿、传日志、定期拉缓存 | 非精确时间；受省电策略影响可能微调窗口 |
| **`AlarmManager`** | 按墙上时钟触发，支持唤醒 CPU | **真正的用户闹钟、准点日程提醒** | Android 12+ 精确闹钟需 `SCHEDULE_EXACT_ALARM` / `USE_EXACT_ALARM` 审核。 |
| **`JobScheduler`** | 系统统一批处理窗口调度后台作业 | 系统级或仅需 API 21+ 精细控制的场景 | 普通业务 App 优先直接用 `WorkManager` |
| **前台服务（`Foreground Service`）** | 弹常驻通知，用户明确感知 | 导航、播放音乐、录音、下载 | Android 14+ 必声明 `foregroundServiceType`。 |

```kotlin
// Android 12+ 创建 PendingIntent 必须显式声明 FLAG_IMMUTABLE 或 FLAG_MUTABLE（否则直接崩溃！）
val tapIntent = Intent(context, MainActivity::class.java).apply {
    flags = Intent.FLAG_ACTIVITY_SINGLE_TOP
}
val pendingIntent = PendingIntent.getActivity(
    context,
    1001,
    tapIntent,
    PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE // 默认一律优先不可变！
)

```

- **安全红线**：能用 **`FLAG_IMMUTABLE`** 就绝不用 `FLAG_MUTABLE`，可变 `PendingIntent` 搭配隐式 `Intent` 可能被第三方 App 劫持篡改目标组件与参数（PendingIntent 劫持漏洞）。只有通知快捷回复（`RemoteInput`）、聊天气泡等少数场景才需要 `FLAG_MUTABLE` 且必须用显式 `Intent`。

### 第 33 课 `WebView` 混合容器与 JS 桥接安全

90% 的商业 App 都要内嵌 H5（活动页、帮助中心、协议页、小程序容器）。

`WebView` 是**最容易出安全漏洞和内存泄漏的组件之一**，上线前必过以下清单：

```kotlin
// 在 Compose 中通过 AndroidView 托管时务必配好安全默认配置与销毁清理
fun createSafeWebView(context: Context): WebView = WebView(context).apply {
    settings.apply {
        javaScriptEnabled = true                // 仅在加载可信 H5 时开启
        domStorageEnabled = true                // 支持 localStorage / sessionStorage
        allowFileAccess = false                 // 关闭本地 file:// 读取防信息泄露！
        allowContentAccess = false
        mixedContentMode = WebSettings.MIXED_CONTENT_NEVER_ALLOW // 禁 HTTPS 混载 HTTP
        safeBrowsingEnabled = true
    }
    webViewClient = object : WebViewClient() {
        override fun shouldOverrideUrlLoading(view: WebView, req: WebResourceRequest): Boolean {
            val scheme = req.url.scheme?.lowercase()
            // 只放行 https，严防任意自定义 Scheme / intent:// 跳转攻击
            return scheme != "https"
        }
    }
}

```

- **JS 桥接（`@JavascriptInterface`）三大铁律**：
  1. 绝不要在加载**不可信第三方网页**的 WebView 里注入拥有敏感原生能力（读通讯录/发请求/取 Token）的 Bridge 对象。
  2. 每次收到 JS 调用必须在原生侧**校验当前 `webView.url` 的 Origin 域名白名单**（`https://app.example.com`），不要相信 JS 自己传上来的域名参数。
  3. 优先考虑现代 **`WebViewCompat.addWebMessageListener`**（天然按 origin 规则隔离），老项目用 `@JavascriptInterface` 时参数一律按不可信字符串做 Schema 校验。
- **白屏与内存泄漏优化**：销毁时严格按顺序：`loadDataWithBaseURL(null, "", "text/html", "utf-8", null)` → `clearHistory()` → 从父 `ViewGroup` 移除 → `destroy()`；独立进程（`android:process=":web"`）可隔离大内存，但会增加跨进程通信成本，中小 App 按需选用。

### 第 34 课 相机与音视频：`CameraX`、`Media3 / ExoPlayer` 与画中画（`PiP`）

老式 `Camera1/Camera2` 状态机极其繁琐、机型碎片化严重， 官方已统一主推 **`CameraX`**（自动兼容大部分厂商机型并绑定 `LifecycleOwner`）； 音视频播放已统一收归 **`Jetpack Media3`（内置 `ExoPlayer` +`MediaSession`）**。

```kotlin
// 1. CameraX 极简绑定预览 + 拍照（自动随 Lifecycle 启停相机，告别手写释放漏电）
val provider = ProcessCameraProvider.getInstance(context).get()
val preview = Preview.Builder().build().also { it.surfaceProvider = previewView.surfaceProvider }
val imageCapture = ImageCapture.Builder()
    .setCaptureMode(ImageCapture.CAPTURE_MODE_MINIMIZE_LATENCY)
    .build()
provider.unbindAll()
provider.bindToLifecycle(lifecycleOwner, CameraSelector.DEFAULT_BACK_CAMERA, preview, imageCapture)

// 2. Media3 ExoPlayer 最小播放与生命周期释放
val player = ExoPlayer.Builder(context).build().apply {
    setMediaItem(MediaItem.fromUri(videoUrl))
    prepare()
    playWhenReady = true
}
// 切勿漏释放解码器硬件资源：在 DisposableEffect.onDispose / onDestroy 调用 player.release()

```

- **音频焦点与后台播放**：播音频/播客时配合 **`MediaSessionService`**（前台服务类型 `mediaPlayback`）自动对接锁屏控制条、蓝牙耳机按键与来电暂停（Audio Focus）；视频支持 **画中画（PiP）** 时在 Manifest 给 Activity 配 `android:supportsPictureInPicture="true"`，并在 `onUserLeaveHint()` 调用 `enterPictureInPictureMode(...)`（Android 12+ 推荐 `setAutoEnterEnabled(true)`）。
- **扫码/人脸实战提示**：直接用 `CameraX ImageAnalysis` + `ML Kit` 离线模型即可完成低延迟二维码识别，注意每帧分析结束**必须调用 `imageProxy.close()`**，否则相机管线会立刻卡死停帧。

### 第 35 课 系统入口与自适应大屏：`SplashScreen`、`App Links`、`Shortcuts`、`Glance` 与折叠屏

- **现代冷启动闪屏（`SplashScreen` API）**：Android 12+ 强制接管系统冷启动画面；**别再手写一个 `SplashActivity` `Handler.postDelayed(2000)` 白白拖慢 2 秒！** 引入 `androidx.core:core-splashscreen`，在 `MainActivity.onCreate()` 调 `installSplashScreen()`，配合 `setKeepOnScreenCondition { isLoading }` 仅在必要数据就绪瞬间放行。
- **App Links（防劫持深链）**：普通 `https://` Intent Filter 会弹出“用哪个 App 打开”选择框且可能被仿冒 App 抢占；在自己域名部署 `/.well-known/assetlinks.json` 声明包名与签名 SHA-256 指纹，并在 Manifest 配 `android:autoVerify="true"`，用户点链接直接秒开你的 App。
- **桌面小组件（`Jetpack Glance`）与快捷方式（`App Shortcuts`）**：`Glance` 允许用类似 Compose 的声明式语法写桌面 Widget（底层自动转 `RemoteViews`）；长按图标快捷菜单（如“扫一扫 / 记一笔”）用 `res/xml/shortcuts.xml` 静态配置，10 行代码显著提升高频复访。
- **折叠屏与平板自适应（`WindowSizeClass`）**：别再用 `if (isTablet)` 写死！改用 **`currentWindowAdaptiveInfo().windowSizeClass`** 按宽度断点动态切换布局：

| 宽度级别 | 典型设备 | 推荐导航与布局骨架 |
| :--- | :--- | :--- |
| **`Compact` (< 600dp)** | 手机竖屏 | 底部 `NavigationBar` + 单列列表跳详情 |
| **`Medium` (600–840dp)** | 小平板 / 折叠屏展开竖屏 | 侧边 `NavigationRail` + 紧凑双栏 |
| **`Expanded` (> 840dp)** | 大平板 / 横屏桌面窗口 | `NavigationDrawer` + `ListDetailPaneScaffold` 主从分栏 |

### 第 36 课 推送架构（`FCM` / 厂商通道）、实时 `WebSocket` 与多模块工程化

- **国内 vs 海外推送真相**：海外一律 **`FCM`（Firebase Cloud Messaging）**；国内手机没有 GMS 服务，且系统会杀后台，想要高到达率必须**抽象统一推送接口 `PushGateway`**，按设备品牌路由接入华为/小米/OPPO/vivo/荣耀系统级厂商通道，并把通知点击统一映射成规范化 **Deep Link**（注意：仅在用户同意隐私协议后初始化推送 SDK）。
- **App 内实时双向通信**：聊天、协同、订单实时状态别自己瞎写长轮询，用 `OkHttp WebSocket` 配合指数退避重连 + 心跳 + `StateFlow`（完整协议帧、安全红线与服务端集群见 [《WebSocket 实时双向通信》](../websocket-realtime-course/WebSocket实时双向通信_RFC6455到高并发集群精通教程.html)）。
- **大厂多模块架构 & Version Catalog（`libs.versions.toml`）**：项目超过 20 个页面后，把所有代码塞进单一 `:app` 模块会导致改一行文案全量编译 3 分钟！标准分层：
  - `:app`（仅壳子、导航图组装、Application 初始化、签名）
  - `:feature:*`（按业务拆分：`:feature:home`、`:feature:order`，**feature 之间禁止互相直接依赖！**）
  - `:core:*`（`:core:ui` 设计系统、`:core:network`、`:core:database`、`:core:model`）
  - 统一用 **`gradle/libs.versions.toml`** 收口所有依赖版本，用 **`buildTypes`（`debug`/`release`）× `productFlavors`（`dev`/`prod` 或渠道）** 组合出完整 `Build Variant`。

<hr class="ztjh-merge-sep" />

**衔接：生物识别（`BiometricPrompt`）、`Android Keystore` 与防篡改**

- **生物识别正确姿势**：不要仅依赖 `if (authSucceeded) unlockApp()`；高安全场景（支付确认、查看私钥）必须把 **`BiometricPrompt.CryptoObject`** 绑定 **`Android Keystore`** 里生成的硬件级密钥（`setUserAuthenticationRequired(true)`），这样即使攻击者用 Frida Hook 了 UI 回调返回“验证成功”，没有真实指纹/面容解锁 Keystore 也拿不到解密密钥！
- **高安全本地密钥存储**：令牌/敏感配置用 `Keystore` 主密钥加密后再存 `DataStore`（注意早期 `EncryptedSharedPreferences` 已被 Jetpack Security 标记弃用，新项目优先直接基于 `Keystore` + `Tink` / `DataStore`）。
- **网络安全与防篡改进阶**：
  - **证书固定（Certificate Pinning）**：在 `network_security_config.xml` 中为关键域名配置 `<pin-set>`（务必同时配**备用公钥指纹 + 过期时间**，否则证书轮换当天全站断网）；
  - **应用完整性校验**：Google Play 生态接入 **`Play Integrity API`**（在**服务端**校验令牌判断设备是否被篡改/模拟器/盗版包！客户端本地判断 `isRooted()` 只能做辅助风控，绝不能作为唯一安全门禁）。

## 第四部分：协程深度、Room、网络与生产治理

### 第 37 课 国际化 `i18n` / `RTL`、动态下发、`KMP` 与高频面试 10 连问

- **出海必备 `i18n` 与 `RTL`**：① 所有用户可见文本抽进 `res/values/strings.xml` + `values-zh-rCN/`、`values-en/`，严禁硬编码中文拼接（用占位符 `%1$s` 适配不同语序，用 `<plurals>` 处理英文单复数）；② 布局属性统一用 **`start / end`** 替代 `left / right`，在 Manifest 配 `android:supportsRtl="true"`，即可自动镜像适配阿拉伯语等从右到左语言。
- **动态特性下发与端内更新**：大型海外 App 可用 **Play Feature Delivery** 把低频重型模块（AR/大辞典）按需下载；通过 **Play In-App Update** 提示版本升级（支持后台静默更新与强更）。
- **跨平台新趋势：`KMP`**： 把业务逻辑层（`Repository` / 网络 `Ktor` / `SQLDelight` 或 `Room KMP` / `ViewModel`）用 Kotlin 写一次同时编进 Android（原生）和 iOS（原生 Framework），UI 可选双端原生或 Compose Multiplatform 共享；对比学习见 [《Kotlin 零基础到求职》](../kotlin-zero-to-job/Kotlin_零基础到精通与跨平台实战教程.html)。
- **`Compose Multiplatform`**： 把业务逻辑层（`Repository` / 网络 `Ktor` / `SQLDelight` 或 `Room KMP` / `ViewModel`）用 Kotlin 写一次同时编进 Android（原生）和 iOS（原生 Framework），UI 可选双端原生或 Compose Multiplatform 共享；对比学习见 [《Kotlin 零基础到求职》](../kotlin-zero-to-job/Kotlin_零基础到精通与跨平台实战教程.html)。

#### 1. 国际化 i18n / RTL：对比项与选择依据
1. `Activity` 四种 `LaunchMode` 与 `FLAG_ACTIVITY_CLEAR_TOP` 组合的行为区别？`onNewIntent` 为何必须调 `setIntent()`？
2. 进程被系统回收重建（Process Death）后，哪些状态还在、哪些会丢？`ViewModel` 和 `SavedStateHandle` 各保什么？
3. `Fragment` 为什么必须在 `onDestroyView` 清空 `ViewBinding`，或给 `ComposeView` 设置 `DisposeOnViewTreeLifecycleDestroyed`？
4. `StateFlow` 与 `SharedFlow` 有何区别？Compose 中为什么要用 `collectAsStateWithLifecycle()` 而不是 `collectAsState()`？
5. `Room` 离线优先（SSOT）刷新时为什么不能直接清空整表？正式版升级如何防用户数据丢失？
6. `PendingIntent` 在 Android 12+ 为何强制指定 `FLAG_IMMUTABLE`？`FLAG_MUTABLE` 的劫持风险是什么？
7. `WebView` 注入 JS Bridge 为什么容易出高危漏洞？如何安全收口 Origin 与 `allowFileAccess`？
8. 什么是 `ANR`、`OOM` 与冷/温/热启动？线上如何结合 `Baseline Profile`、`LeakCanary`、`retrace` 定位与优化？
9. `APK` 签名 V1/V2/V3 有何区别？为什么推荐开启 `Play App Signing`？
10. `BiometricPrompt` 为什么建议配合 `CryptoObject + Android Keystore` 而不是仅信布尔回调？

### 第 38 课 协程与 Flow 深水区：`SupervisorJob`、`WhileSubscribed`、`Mutex` 与取消铁律

- **头号隐形炸弹，`CancellationException` 绝不能被吞掉！**
很多人喜欢写 `try { api.ca

ll() } catch (e: Exception) { showError() }`，结果用户快速退出页面触发协程取消时，
**取消异常也被你当成“网络错误”吞了**，导致协程停不下来、页面已销毁还在更新状态！

```kotlin
// 正确做法：重抛 CancellationException，或使用 runCatching 的安全包装
suspend fun <T> safeCall(block: suspend () -> T): Result<T> = try {
    Result.success(block())
} catch (ce: CancellationException) {
    throw ce // 绝对禁止吞掉协程取消信号！
} catch (e: Exception) {
    Result.failure(e)
}

// 搜索防抖 + 自动取消旧请求 + WhileSubscribed(5_000) 跨转屏保活上游流
val searchResults: StateFlow<List<TaskItem>> = queryFlow
    .debounce(300)
    .distinctUntilChanged()
    .flatMapLatest { q -> repo.searchTasks(q) } // 新输入立刻取消上一次过时搜索！
    .stateIn(
        scope = viewModelScope,
        started = SharingStarted.WhileSubscribed(5_000), // 转屏 5 秒内不断流，退后台超 5 秒自动省电！
        initialValue = emptyList()
    )

```

- **结构化并发 4 把锁/工具**：
  - **`SupervisorJob` vs 普通 `Job`**：一个子协程抛异常，`Job` 会连坐取消**所有兄弟协程**；用 `supervisorScope { ... }` 让列表刷新失败不会连带打死个人信息加载。
  - **`CoroutineExceptionHandler`**：仅对根协程（`launch`）有效，放进 `async` 或子协程内不会生效。
  - **`Mutex`**： `Mutex.withLock` 防并发重复下单/刷新 Token；`Semaphore(3)` 限制同时最多 3 个文件下载。
  - **`Semaphore`**： `Mutex.withLock` 防并发重复下单/刷新 Token；`Semaphore(3)` 限制同时最多 3 个文件下载。
  - **`callbackFlow`**：把定位/蓝牙/传感器等老回调 API 优雅转成冷流，**必配 `awaitClose { unregister() }`** 防泄漏；CPU 密集循环里定期调 `ensureActive()` 响应取消。

### 第 39 课 OkHttp 工业级实战：`Authenticator` 并发刷新 Token、`Multipart` 与缓存

#### 1. OkHttp 工业级实战：核心要点与使用条件

**一句话：Authenticator 并发刷新 Token、Multipart 与缓存。**

App 上线后最经典的故障之一：

**Access Token 过期瞬间，首页同时发了 5 个请求，5 个全部 401 → 同时并发调 5 次 `/refresh-token` → 服务端把刷新令牌轮换作废 → 用户被无故踢下线！**

```kotlin
class TokenRefreshAuthenticator(
    private val tokenStore: TokenStore,
    private val authApi: AuthApi
) : Authenticator {
    private val lock = Any() // 并发锁：确保同一时刻只有一个线程刷新 Token！

    override fun authenticate(route: Route?, response: Response): Request? {
        // 防死循环：同一个请求重试超过 2 次直接放弃并跳登录页
        if (responseCount(response) >= 2) return null
        val failedToken = response.request.header("Authorization")?.removePrefix("Bearer ")
        synchronized(lock) {
            val currentToken = tokenStore.accessToken()
            // 若别的线程已经刷新成功，直接复用新 Token 重发，不再重复调刷新接口！
            if (currentToken != null && currentToken != failedToken) {
                return response.request.newBuilder()
                    .header("Authorization", "Bearer $currentToken")
                    .build()
            }
            val newToken = authApi.refreshBlocking(tokenStore.refreshToken() ?: return null)
                ?: return null
            tokenStore.save(newToken)
            return response.request.newBuilder()
                .header("Authorization", "Bearer ${newToken.accessToken}")
                .build()
        }
    }
    private fun responseCount(res: Response): Int {
        var c = 1; var r = res.priorResponse
        while (r != null) { c++; r = r.priorResponse }
        return c
    }
}

```

- **大文件上传（`Multipart`）与进度监听**：用 `MultipartBody.Builder()` 配合流式 `RequestBody` 分块写字节，**严禁把 200MB 视频 `readBytes()` 一口气读进内存！**
- **HTTP 缓存（`Cache-Control`）**：给 `OkHttpClient` 配 `Cache(cacheDir, 20L * 1024 * 1024)`，静态字典/省市区数据由服务端返回 `max-age` 即可零流量秒开，别盲目自己手写“拦截器强改 Cache-Control”破坏语义！
#### 2. Android 应用开发零基础到精通｜OkHttp 工业级实战：核查与边界

- **拦截器分工**：`addInterceptor`（应用层：统一加 Header/Log/重试）vs `addNetworkInterceptor`（网络层：能看到重定向和真实压缩传输字节）；**正式版务必关闭 `HttpLoggingInterceptor.Level.BODY`**, 防止密码、Token 和用户隐私刷爆 Logcat。

### 第 40 课 Room 进阶：`@Relation`、`@TypeConverter`、`FTS`、`AutoMigration` 与备份隔离

- **复杂建模三件套**：
  - **`@TypeConverter`**：把 `Instant` / 枚举等转成 `Long`/`String`（注意**别拿 `Double/Float` 存金额！**金额一律用 `Long` 存“分”）；
  - **`@Embedded` + `@Relation`**：用 `@Transaction` 原子查出“订单 + 订单明细列表”一对多结构，避免 N+1 循环查库；
  - **`@Fts4` 全文搜索**：几十万条本地笔记/聊天记录做关键词检索，别再 `WHERE content LIKE '%词%'` 全表扫描卡死，建立 `FTS` 虚拟表查询速度快几个数量级。
- **升级省心工具**：简单加列、改表名优先开启 **`autoMigrations = [AutoMigration(from = 1, to = 2)]`**（Room 自动生成 diff SQL 并需把 `exportSchema = true` 产生的 JSON Schema 文件提交到 Git 以便自动化迁移测试）。
- **并发与性能**：Room 默认开启 **`WAL`（Write-Ahead Logging）** 支持读写并发；批量插入 1 万条记录务必包在 `@Transaction` 里（否则 1 万次单独 fsync 慢 50 倍）。
- **`Proto DataStore`**：轻量配置若字段多且要求严格类型安全，从 `Preferences DataStore` 升级为 `Proto DataStore`；并配合 `res/xml/data_extraction_rules.xml` 阻止敏感本地令牌被云备份泄露。

```kotlin
// Room 一对多原子查询：一次查出“订单 + 订单明细”，杜绝 N+1 循环查库
data class OrderWithItems(
    @Embedded val order: OrderEntity,
    @Relation(parentColumn = "id", entityColumn = "orderId")
    val items: List<OrderItemEntity>
)

@Transaction
@Query("SELECT * FROM orders WHERE id = :orderId")
suspend fun getOrderWithItems(orderId: Long): OrderWithItems?

```

### 第 41 课 现代架构 `MVI`、`MVVM` 选型与前后台全局感知

> Compose 深度原理（稳定性、`Strong Skipping Mode`、共享元素转场与 `Navigation 3`）已独立拆至 [《Jetpack Compose 现代声明式 UI 实战》](../jetpack-compose-course/Jetpack_Compose现代声明式UI实战教程.html) 第 12 课。

#### 1. `MVI` vs `MVVM` 与 `ProcessLifecycleOwner`

- **`MVI` vs `MVVM` 怎么选？**
  - 简单表单页 `MVVM`（`UiState` + 若干方法）最清爽；
  - 强状态互斥、多步向导、复杂交易页推荐 **`MVI`**：单一不可变 `State` + 显式 `Intent/Action` 输入 + 唯一 `Effect`（一次性 Toast / 跳转，用 `Channel` 而非易重放的 `SharedFlow` 发出，避免转屏弹两次）。
- **全局前后台感知**：用 **`ProcessLifecycleOwner.get().lifecycle`** 监听整个 App 切前台/退后台（比如退后台超 5 分钟重新弹指纹锁、停止高频轮询心跳），**绝不要用 `Activity.onStop()` 误判整个 App 退后台**（页面跳页面也会触发）。

### 第 42 课 系统生态与硬件与Android 15 / 16 关键适配

- **`Credential Manager` + `Passkey`（通行密钥）**：现代 Android 统一登录入口，同时承接密码管理器自动填充、Google 登录与基于公钥密码的免密 Passkey（彻底告别易钓鱼的明文短信/弱口令）。
- **定位与地理围栏（`FusedLocationProvider` + `Geofence`）**：
  - 先区分 **`ACCESS_COARSE_LOCATION`（模糊）** 与 **`ACCESS_FINE_LOCATION`（精确）**；
  - **Android 11+ 合规红线**：需要后台定位（`ACCESS_BACKGROUND_LOCATION`）时**必须先申请前台定位成功，再单独引导用户去设置页开“始终允许”**，且 Google Play 需拍视频证明核心业务必须用到后台定位，否则 100% 拒审！
- **传感器**：
- **`NFC`**：
- **系统分享**：
- **动态取色**：
  - `SensorManager`（加速度/陀螺仪/光感）务必在 `onPause()` 反注册，否则后台狂耗电；
  - `NFC` 读卡注意前台调度 `enableForegroundDispatch`，仅在需要时启用；
  - 调系统分享面板用 `Intent.createChooser(Intent(Intent.ACTION_SEND), ...)`，附带文件务必走 `FileProvider`（第 10 课）；
  - **剪贴板（`Clipboard`）**：Android 13+ 复制敏感信息记得给 `ClipDescription.EXTRA_IS_SENSITIVE = true`，系统会自动遮罩防旁人窥视；
  - **Material You 动态取色（`Dynamic Color`）**：Android 12+ 可从壁纸自动提取主题色（`dynamicLightColorScheme`），品牌色强的 App 可保留自有设计系统。

<hr class="ztjh-merge-sep" />

**衔接：Android 15 / 16 关键适配：`16 KB` 页对齐、强制 `Edge-to-Edge` 与 `bundletool`**

- **2025–2026 头号发版拦路虎：`16 KB` 内存页对齐（16 KB Page Size）**：
  - 传统 Android 用 `4 KB` 内存页，Android 15/16 新设备引入 `16 KB` 页提升性能；**只要你的 APK/AAB 里含有任何 `.so` 原生库（自己写的 NDK 或第三方 SDK，如音视频/数据库/加密库）且未按 16 KB ELF 对齐，在 16 KB 设备上直接启动崩溃，Google Play 也将拒绝更新！**
  - **排查三步**：① 升级 AGP 8.5.1+ / NDK r28+（默认 16 KB 对齐）；② 用 Android Studio **APK Analyzer** 或下方 `llvm-readelf` 命令检查对齐值 `>= 0x4000`；③ 升级第三方老旧 `.so` SDK，在 `16 KB` AVD 模拟器实测冷启动。

```bash
# 检查原生库 ELF LOAD 段对齐（输出 align 0x4000 或 0x10000 才达标；0x1000 会崩！）
llvm-readelf -l libnative.so | grep LOAD

```

- **强制 `Edge-to-Edge`（Android 15+）**：`targetSdk 35+` 默认启用全面屏沉浸绘制，状态栏与手势条透明覆盖内容，务必全页面配合 `enableEdgeToEdge()` 与 `WindowInsets.safeDrawing` / `Modifier.imePadding()`（防键盘遮挡输入框）。
- **`R8 Full Mode` 与 `bundletool` 验包**：开启 R8 Full Mode 压缩率更高但更严格（Gson/反射类更容易被优化掉属性，模板见附录 F）；上架 Google Play 前可用官方 **`bundletool build-apks --local-testing`** 在真机本地实测 AAB 拆包安装结果。

### 第 43 课 质量门禁、线上 Vitals 治理、灰度放量与架构师 8 问

- **工程质量三道自动化门禁**：
  1. **静态检查**：`ktlint`/`Spotless`（统一格式）+ `Detekt`（复杂函数/坏味道）+ `Android Lint`；
  2. **UI 零回归截图测试**：用 **`Paparazzi`** 或 **`Roborazzi`** 在 JVM 上毫秒级给每个 Compose 组件拍快照对比像素 diff，改主题色/改字体时一眼抓出溢出与截断。
  3. **监控与灰度放量**：发布新版本**绝不要 100% 全量推！** 先用 **`Feature Flag`（远程开关）** 保护高风险新功能 + **Google Play Staged Rollout（1% → 5% → 20% → 100%）** 观察 **`Play Vitals`** 核心健康线：
     - 崩溃率（Crash Rate） `< 1.09%`；
     - ANR 率 `< 0.47%`；
     - 慢渲染帧（Slow Rendering > 16ms）与冻结帧（Frozen Frames > 700ms）；
     - 异常耗电与过度持有 `WakeLock`。

#### 1. 质量门禁：对比项与选择依据
1. 为什么 `try { ... } catch (e: Exception)` 在协程里可能引发隐蔽 Bug？`SupervisorJob` 和普通 `Job` 有何差异？
2. `SharingStarted.WhileSubscribed(5_000)` 里的 `5_000` 毫秒到底解决了什么真实场景问题？
3. 首页并发 5 个请求同时遇到 401，用 OkHttp `Authenticator` 如何避免 5 次并发刷新 Token 把会话弄作废？
4. Room 批量写 1 万条为何必须用 `@Transaction`？全文搜索为什么不该用 `LIKE '%kw%'`？
5. Compose 的稳定性与 `Strong Skipping Mode` 是什么？为什么不要用 `CompositionLocal` 传递 `ViewModel`？
6. `android:allowBackup="true"` 有什么隐私风险？`ProcessLifecycleOwner` 与 `Activity.onStop()` 的区别？
7. 什么是 **Android 15/16 的 `16 KB` 内存页对齐**？如何排查第三方 `.so` 是否达标？
8. 如何设计一套从 PR 检查（`Detekt`/截图测试）→ 灰度放量 → `Play Vitals` 止损回滚的完整发版体系？

#### 2. 毕业最小交付

完成一个离线优先的小应用：首页列表、详情、编辑、权限检查和进程重建恢复。

提交可运行构建、状态恢复录屏、空/错/加载三类界面、基础测试结果与一份依赖及权限说明。
