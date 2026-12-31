# Android 应用开发零基础到精通（含 Jetpack Compose、自定义 View 与大厂进阶 · 80 课 + 6 附录）

> **一分钟学习坐标**
> - **现行基线**：以当前 Android Gradle Plugin、Gradle、JDK、compileSdk/targetSdk 的官方兼容矩阵为准；2026 年新建或升级项目以 **Android 16 / API 36** 为目标基线并核对 Google Play 年度目标 API 政策。新项目使用 Kotlin 协程 + Flow + Jetpack Compose/ViewBinding + ViewPager2，AsyncTask（Android 11 / API 30 起已废弃，改用 Kotlin 协程）/Volley/RxJava2/DataBinding/EventBus 等只作迁移对照。minSdk≥21 不再手动接 MultiDex。
> - **主线范围**：Activity/Compose 生命周期 → View 事件分发三层链 → Canvas/Paint 与缓存
> - **完成证据**：`assembleDebug`/`bundleRelease` 成功，Analyze APK 无可解释的大块膨胀。
> - **边界提醒**：API Key、AppSecret、签名密钥和用户隐私不得硬编码或写入日志；登录与支付走系统/官方 SDK 和最小权限。逆向、Hook、抓包只用于自有或明确书面授权应用，禁止外挂、抢红包或绕过平台安全。

> **权威官方文档**：[Android Developers 官方中文指南](https://developer.android.com/develop?hl=zh-cn) · [Jetpack Compose 官方教程](https://developer.android.com/compose?hl=zh-cn) · [Android Studio 官网下载](https://developer.android.com/studio?hl=zh-cn) · [Material 3 设计规范](https://m3.material.io/)
>
> **诚实边界说明**：本课覆盖从 **JDK / Android Studio / 传统 XML / 四大组件** 一路到 **Jetpack Compose / 协程 Flow / Room / Retrofit / Paging 3 / Hilt / 测试 / CI / 安全混淆 / 上架合规** 的完整应用开发主线；代码示例按官方公开现代写法撰写并配逐行中文注释，**未在本机 Android Studio / 真机上编译运行**，依赖版本号与商店审核规则以官方最新文档为准。想深入 Framework 源码与系统服务，学完本课后衔接 [《Framework 完整教程》](../android-framework-course/android_framework_course.html)，本课已完整内置 **阶段七至阶段十一（第 39–64 课 · 自定义 View 精通）** 与 **阶段十二–十三（第 65–80 课 · 启动模式/后台保活/WebView/CameraX/Media3/折叠屏/推送与多模块/BiometricPrompt・Keystore/协程与 OkHttp 深水区/Room 进阶/Compose 稳定性与转场/MVI・Navigation 3/Android 15–16 `16 KB` 对齐/质量门禁与灰度治理）**。
>
> **语言衔接**：建议先过一遍 [《Kotlin 零基础到求职》](../kotlin-zero-to-job/Kotlin_零基础到精通与跨平台实战教程.html)；如果你只会 Java 或正在维护老项目，直接对照文末 **附录 C（Kotlin vs Java 双写法）** 与 **附录 D（Gradle 双写法）**。

## 阶段一：环境搭建、四大组件与文件存储地基（第 1–11 课）

### 第 1 课 `【核心必学】` Android Studio、`JDK`、`AVD` 模拟器与真机 USB 调试

**① 痛点 / 画面感**：把 **Android Studio** 想象成造 App 的全自动工厂，**JDK** 是发动机，**Gradle** 是管原料和打包的厂长，**AVD** 是电脑里的虚拟手机，**ADB** 是连真机的数据线对讲机。新手 90% 的劝退都发生在“还没写第一行代码，环境就报一堆红错”。

**② 最小可跑步骤**：按这 4 步配好并验证设备连接：
1. **JDK 版本**：在 `Settings → Build, Execution, Deployment → Build Tools → Gradle → Gradle JDK` 选中 **JDK 17**（Embedded JDK / JetBrains Runtime 17）。
2. **路径规范**：项目路径**严禁含中文或空格**；SDK / AVD 放非系统盘（如 `D:\AndroidSDK`）。
3. **打开设备**：在 **Device Manager** 新建一台 Pixel 模拟器（或真机打开「开发者选项 → USB 调试」并插线授权）。
4. **命令行验证连接**：

```bash
# 1. 验证电脑已经连上真机或模拟器（状态必须是 device）
adb devices

# 2. 若显示 unauthorized，先点手机弹窗“始终允许”，再重启 adb
adb kill-server
adb start-server

# 3. 只看 Error 级别崩溃日志（排查闪退最快命令）
adb logcat *:E
```

**③ 预期效果 / 输出**：看到如下输出且状态为 `device`，就说明你的电脑已经能直接往手机/模拟器装 App 了！在 Android Studio 点绿色三角形 Run 后，手机屏幕会弹出 `"Hello Android!"`。

```text
List of devices attached
emulator-5554   device
```

**④ 新手最常踩的 2 个报错 / 坑**：
1. **`SDK location not found`**：在项目根目录新建 `local.properties`，写入 `sdk.dir=D\:\\AndroidSDK`（路径按你本机实际位置改）。
2. **`unauthorized` 或模拟器极慢**：前者检查手机屏幕是否漏点“允许 USB 调试”；后者去电脑 BIOS 开启虚拟化（VT-x / AMD-V），并在模拟器选带 `Google APIs` 的 `x86_64`（Apple Silicon 选 `arm64-v8a`）镜像。

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 工程规范（选读）</summary>

- **为什么必须是 JDK 17**：现代 AGP（Android Gradle Plugin 8.x）强制要求 JDK 17；乱用老旧 JDK 8 或过新未兼容版本都会导致 Gradle Sync 直接失败。
- **磁盘空间规划**：单个 AVD 镜像约占 5–10 GB，建议设置环境变量 `GRADLE_USER_HOME`（如 `D:\GradleCache`）避免 C 盘爆满。
- **Gradle 拉依赖超时**：检查网络代理或官方推荐镜像源配置，切记不要复制来源不明的第三方私有仓库。

</details>

### 第 2 课 `【核心必学】` 项目目录、`AndroidManifest.xml` 与 `minSdk / targetSdk`

**① 痛点 / 画面感**：刚新建完工程，左侧冒出二三十个文件夹瞬间发懵？别慌——先像参观一栋办公楼一样，只记住**每天必打交道的 3 个地方**：
- `app/src/main/java`（或 `kotlin`）：业务代码（`Activity`、`ViewModel`、Compose UI）。
- `app/src/main/res`：**资源抽屉**（`drawable/` 图片、`values/strings.xml` 文字、`values/themes.xml` 主题）。**用户看得见的文字一律放 `strings.xml`**。
- `app/src/main/AndroidManifest.xml`：App 的**户口本**——向系统声明包名、所有组件、权限与启动入口。

**② 最小可跑步骤**：看懂这份最小 `AndroidManifest.xml`，顺手记住 `build.gradle.kts` 里的 3 个 SDK 数字（完整双写法见附录 D）：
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

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 工程规范（选读）：五层架构、API 演进、完整目录树与能力地图</summary>

#### 1. Android 五层系统架构全景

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
| --- | --- | --- |
| Android 5.0 | API 21 | **ART** 全面取代 Dalvik；Material Design |
| Android 6.0 | API 23 | **运行时权限**（危险权限不能只写 Manifest，必须弹窗申请） |
| Android 7.0 | API 24 | 多窗口分屏；**`FileProvider`** 取代裸 `file://` URI |
| Android 8.0 | API 26 | **通知渠道 `NotificationChannel`** 必填；后台服务受限 |
| Android 10–11 | API 29–30 | **分区存储 `Scoped Storage`**；包可见性 `<queries>` |
| Android 12 | API 31 | 含 `intent-filter` 的组件必须显式写 **`android:exported`** |
| Android 13 | API 33 | 通知改为危险权限 **`POST_NOTIFICATIONS`**；细化媒体权限 |
| Android 14 | API 34 | **前台服务**必须声明 `foregroundServiceType` |
| Android 15 | API 35 | **强制 Edge-to-Edge** 边到边沉浸显示；开始支持 **`16 KB` 页大小** |
| Android 16 | API 36 | `16 KB` 页对齐进一步收紧；大屏自适应窗口限制放开（以官方最新文档为准） |

#### 3. AndroidX 与旧版 Support Library 对照

早年 Google 用 **`android.support.*`（Support Library）** 解决低版本兼容，但版本号混乱（`v4`、`v7`、`v13`、`28.0.0`）。

从 2018 年起官方全面切换为 **`AndroidX`**（统一迁入 `androidx.*` 包名，**新项目一律只用 AndroidX**）：

| 旧版 Support Library（已停止维护） | 现代 AndroidX（现行标准） |
| --- | --- |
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
| --- | --- | --- |
| 四大组件 ①：`Activity` | 第 3、65 课 | 生命周期、状态保存、`LaunchMode` |
| **`Intent` 与传参** | 第 4 课 | 显式 / 隐式 Intent、`Bundle`、`Parcelable`、深链 |
| 四大组件 ②：`Service` | 第 5 课 | 启动式（Started）、绑定式（Bound）、前台服务 |
| 四大组件 ③：`BroadcastReceiver` | 第 6 课 | 动态 / 静态注册、有序广播与防伪 |
| 四大组件 ④：`ContentProvider` | 第 7、9 课 | 跨进程数据共享、`ContentResolver`、`MediaStore` |
| 存储与权限 | 第 8–10 课 | 分区存储、运行时权限、`FileProvider` |
| 布局控件 / `RecyclerView` / `Fragment` | 第 12–14 课 | `ConstraintLayout`、`ViewHolder`、`DiffUtil`、`FragmentManager` |
| Jetpack Compose | 第 15–21 课 | 声明式 UI、`State`、`LazyColumn`、Navigation |
| 网络与通知 | 第 23、28、74 课 | `OkHttp` / `Retrofit` / HTTPS、`NotificationChannel`、`WorkManager` |

</details>

#### 2026 Android 目标基线：Android 16 / API 36 与 Google Play 要求

- Android 版本要分三层看：`minSdk` 决定能安装到多老的设备，`compileSdk` 决定编译时能调用哪些 API，`targetSdk` 决定系统按哪一版行为规则运行你的应用。
- 2026 年新建或升级项目以 **Android 16 / API 36** 为当前目标基线，同时兼容企业老设备仍需保留的较低 `minSdk`；具体 AGP、Gradle、JDK 与 compileSdk 的兼容矩阵以 Android 官方文档为准，不能只改一个数字。

- Google Play 会按年度提高新应用和更新的目标 API 要求，具体截止日期、Wear/Android TV 等例外与扩展申请以 Play Console 官方政策为准。
- 面向 API 36 要回归：**16 KB 内存页对齐**（所有含原生 `.so` 的 APK/AAB）、Edge-to-Edge/WindowInsets、前台服务类型、通知权限、后台启动限制、照片选择器和隐私披露；老项目不能只在 `build.gradle` 改 `targetSdk 36` 就发布。
- **AsyncTask 自 Android 11（API 30）起已废弃**，新代码统一用 Kotlin 协程 + Flow，阻塞 I/O 放在合适的调度器，异步取消要跟生命周期绑定。
- 验证至少跑低版本模拟器/真机、Android 16 设备、`bundletool`/APK Analyzer、Play 内部测试轨和崩溃/ANR 回归。
### 第 3 课 `【核心必学】` Activity 生命周期深度直觉（附互动模拟器）
**一句话：Activity 生命周期深度直觉（附互动模拟器）。**

#### ① 痛点 / 画面感

手机内存像一间小公寓，系统随时可能为了腾地方给前台新客人，把你后台休眠的页面直接“清退重建”——哪怕用户只是**旋转了一下横竖屏、切了暗色模式或改了系统语言**，你的页面都会销毁重来！

先把下面互动模拟器里的 5 种场景全部点一遍，直观记住 **`onCreate → onStart → onResume → onPause → onStop → onDestroy`**：

<!-- WIDGET:android_lifecycle_sim -->

#### ② 最小可跑步骤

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

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 工程规范（选读）</summary>

- **成对申请、成对释放**：`onCreate` 初始化 / `onDestroy` 释放；`onStart` 注册监听 / `onStop` 取消；`onResume` 开相机或动画 / `onPause` 暂停。
- **进程被杀（Process Death）**：切后台久了连 `ViewModel` 也会被系统回收！关键表单 ID 与当前页状态要配合 **`SavedStateHandle`** 或本地数据库 `Room` 持久化，别只在内存里撑着。

</details>
### 第 4 课 `【核心必学】` Intent 页面跳转、`Bundle`、`Parcelable` 与深链（Deep Link）
> **大白话类比**：`Intent` 是你寄给系统的“跑腿单”——写明收件人是谁就是**显式 Intent**（跳自己页面），只写“帮我找个能打开网页的 App”就是**隐式 Intent**。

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

- **深链（Deep Link / App Links）**：在 `<activity>` 的 `<intent-filter>` 配 `<data android:scheme="https" android:host="app.example.com" android:pathPrefix="/order" />`，加上 `android:autoVerify="true"` 和服务端 `/.well-known/assetlinks.json`，用户点网页链接就能直接跳进你 App 对应订单页（避免“选择打开方式”弹窗）。

### 第 5 课 `【核心必学】` `Service` 服务专项精通（启动式 / 绑定式 / 前台服务与后台限制）
#### 核心内容

**一句话：Service 服务专项精通（启动式 / 绑定式 / 前台服务与后台限制）。**

`Service` 不会自动创建子线程，**默认仍运行在主线程（UI 线程）**；在其中执行 `Thread.sleep(6000)` 等阻塞操作同样会触发 **ANR**。

- **两套启动模式与完整生命周期**：
  1. **启动式 `startService()` / `startForegroundService()`**：`onCreate() → onStartCommand() → (持续运行直到 stopSelf()/stopService()) → onDestroy()`。重点返回值：`START_STICKY`（系统内存吃紧杀掉后会尝试重建但 `intent=null`，适合音乐/监听服务）、`START_NOT_STICKY`（被杀不再自动重启，最省电安全）、`START_REDELIVER_INTENT`（重传最后一次 Intent，适合可靠下载）。
  2. **绑定式 `bindService()`**：`onCreate() → onBind() → (客户端通过 IBinder 直接调用服务方法！) → onUnbind() → onDestroy()`。**当最后一个绑定者调用 `unbindService()` 后，服务会自动销毁**（记得在 `onStop/onDestroy` 解绑防泄漏）。
- **Android 8.0+ / 14+ 前台服务保命铁律**：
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

#### 核查与边界

- **现代选型口诀**：**可延迟 / 需联网 / 定期同步**的后台任务一律用 **`WorkManager`**；**用户明确感知的持续运行**（播放/导航/通话/运动轨迹）才用 **前台 `Service`**。
### 第 6 课 `【核心必学】` `BroadcastReceiver` 广播专项（动态 / 静态 / 有序与安全防伪）
#### 核心内容

**一句话：BroadcastReceiver 广播专项（动态 / 静态。**

> **大白话类比**：广播就像校园里的“大喇叭通知”——发送方只管喊一声“放学了 / 断网了 / 电量低于 15%”，所有提前拿小本本登记了想听这句话的接收者（`BroadcastReceiver`）都会立刻收到通知。

- **两大注册方式与生死区别**：
  1. **动态注册（`ContextCompat.registerReceiver`）**：跟页面/服务生命周期绑定，**`onStart` 注册、`onStop` 必须 `unregisterReceiver()`**（漏解绑必泄漏 `Activity`）。App 关闭后收不到广播。
  2. **静态注册（写在 `AndroidManifest.xml` `<receiver>`）**：**Android 8.0+ 严厉禁止静态接收绝大多数隐式系统广播**（如旧版监听联网切换 `CONNECTIVITY_CHANGE` 已失效，防 50 个 App 同时被唤醒卡死手机），只保留少数白名单（如开机 `BOOT_COMPLETED`、时区变化等）。
- **标准广播 vs 有序广播**：普通 `sendBroadcast()` 所有接收者并发无序收到；`sendOrderedBroadcast()` 按 `android:priority` 从高到低依次收到，高优先级可调用 **`abortBroadcast()` 截断**。
- **Android 14+ 安全红线**：动态注册自定义广播**必须显式传入 `RECEIVER_EXPORTED`（允许外部 App 发）或 `RECEIVER_NOT_EXPORTED`（仅自家 App 内收发）**，否则在 Android 14 真机直接抛 `SecurityException` 闪退。
- **生命周期红线 & 现代替代**：`onReceive()` 跑在主线程且只有约 **10 秒** 预算——**严禁在里面做网络请求、大文件 IO 或 `Thread.sleep`**（耗时工作用 `goAsync()` 或丢给 `WorkManager`）。**应用内组件间发事件不再用已废弃的 `LocalBroadcastManager`，一律改用 Kotlin `SharedFlow`！**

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

#### 核查与边界

- **预期效果**：在 Android 14 真机上调用 `sendBroadcast(Intent("com.example.SYNC_DONE"))` 稳定收到回调，不会抛 `SecurityException`；切到后台自动解绑。
### 第 7 课 `【核心必学】` `ContentProvider` 跨进程共享与 `ContentResolver` 实战
#### 核心内容

**一句话：ContentProvider 跨进程共享与。**

普通 App 内部存数据用 `Room` + `DataStore`；只有当你需要 **“读取系统公共数据库（通讯录、通话记录、日历、媒体库）”** 或 **“把自家 App 数据安全开放给另一个 App 查询”** 时，才轮到 `ContentProvider` 登场。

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

#### 核查与边界

- **自己开发 `ContentProvider` 的安全底线**：使用 `UriMatcher` 严格匹配路径；**凡不需要暴露给其他 App 的 Provider 一律设 `android:exported="false"`**；若必须导出，务必配置专属 `android:permission` 并严格使用参数化查询（`selection + selectionArgs`），**严禁拼接 SQL 字符串防注入偷库！**
### 第 8 课 `【核心必学】` Android 文件管理全景（4 大存储区域、流读写与缓存清理）
很多初学者写文件连路径都分不清，不是报 `EACCES Permission denied` 就是卸载残留垃圾文件。一张表彻底看懂 Android 文件系统 4 大区域：

| 存储区域 | 获取路径 API | 是否需要权限 | 卸载 App 后 | 适合放什么 |
| :--- | :--- | :---: | :---: | :--- |
| **内部专属文件** | `context.filesDir` | ❌ 免权限 | 自动删除 | 隐私配置、草稿、私有导出、数据库旁文件 |
| **内部专属缓存** | `context.cacheDir` | ❌ 免权限 | 自动删除 | 临时缩略图、接口缓存（系统磁盘满会自动清理） |
| **外部专属目录** | `context.getExternalFilesDir(null)` | ❌ 免权限 | 自动删除 | 稍大的下载附件、离线语音包（其他 App 通常不可随便访问） |
| **共享公共目录** | **`MediaStore` / `SAF`** | 按版本/免权 | **保留在手机！** | 存进系统相册的照片/视频、用户要长期保存的导出 PDF |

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

### 第 9 课 `【核心必学】` 现代存储适配：`Scoped Storage` 分区存储、`MediaStore` 与 `SAF`
#### 核心内容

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
  - 打开文件：`ActivityResultContracts.OpenDocument()` → 返回 `content://` Uri → 用 `contentResolver.openInputStream(uri)?.use { ... }` 流式读取；
  - 新建保存（导出 CSV/PDF/备份 JSON）：`ActivityResultContracts.CreateDocument("application/json")`；
  - 选整个文件夹：`ActivityResultContracts.OpenDocumentTree()`，若需重启 App 后继续访问，调用 `contentResolver.takePersistableUriPermission(uri, flags)`。
#### 核查与边界

- **审核红线**：绝不要为了图省事去申请 **`MANAGE_EXTERNAL_STORAGE`（所有文件管理权限）**——除非你的 App 核心本质就是专业文件管理器/杀毒/网盘备份工具，否则 **Google Play 会直接拒审打回！**
### 第 10 课 `【核心必学】` 运行时权限与 `FileProvider` 跨应用安全共享文件
#### 核心内容

**一句话：运行时权限与 FileProvider 跨应用安全共享文件。**

> **合规红线**：相机、定位、麦克风、通讯录、通知、媒体等敏感权限**严禁在 App 一启动就打包全要一遍**（Google Play 和国内商店直接拒审）。正确节奏是：**用户点击相关按钮那一刻 → 解释为什么需要 → 再发起请求 → 优雅处理拒绝和“不再询问”。**

```kotlin
// 1. 运行时权限（Android 13 细化 READ_MEDIA_IMAGES；Android 14 支持用户只授权“部分照片”！）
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

- **`FileProvider` 完整三步曲（彻底告别 Android 7.0+ `FileUriExposedException` 闪退）**：
  当你要把私有目录下的图片/PDF 分享给微信、传给系统相机存高清原图、或唤起 APK 安装器时，**绝不能传 `file:///...`**，必须转换成安全的 `content://` Uri：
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

#### 核查与边界

- **预期效果**：弹出系统分享面板，微信/邮件 App 可正常读取这份 PDF，且不会暴露你 App 的私有文件系统路径。
### 第 11 课 `【核心必学】` 线程铁律、`Handler` 认知与 Kotlin 协程（`Coroutine`）实战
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

---

## 阶段二：传统 XML 体系必修（维护企业老项目，第 12–14 课）

> **为什么学 Compose 还要学 XML？** 因为国内和海外大量存量商业 App 仍有一半以上页面是 XML + `RecyclerView` + `Fragment`；面试官也会考你“老项目和 Compose 怎么共存”。花 3 课看懂原理，进公司立刻不慌！

### 第 12 课 `【核心必学】` XML 常用控件、`ConstraintLayout` 与 `ViewBinding`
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

### 第 13 课 `【核心必学】` 长列表：`RecyclerView`、`Adapter` 与 `DiffUtil / ListAdapter`
- **核心原理（回收复用）**：1,000 条数据屏幕一次只放得下 10 行，滑出顶部的 `ViewHolder` 会放进回收池，直接换个数据从底部进来——省内存、极顺滑。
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

### 第 14 课 `【核心必学】` `Fragment` 生命周期、防内存泄漏与经典坑点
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

## 阶段三：Jetpack Compose 现代声明式 UI 精通（第 15–21 课）

### 第 15 课 `【核心必学】` 告别繁琐 XML：Jetpack Compose 声明式思维大白话
> **大白话类比**：传统 XML 像“自己手动擦黑板改数字（`textView.text = ...`）”，漏改一处界面就不同步；**Jetpack Compose** 像 **Excel 公式**——你只管描述 `UI = f(State)`，只要数据 `State` 变了，Compose 编译器会自动只重绘变化的那一小块屏幕（这个过程叫 **重组 Recomposition**）。

```kotlin
@Composable
fun CounterScreen() {
    // remember 跨重组保活；mutableStateOf 让 Compose 能自动追踪谁读了它
    var count by rememberSaveable { mutableIntStateOf(0) }

    Column(
        modifier = Modifier.fillMaxSize().padding(24.dp),
        verticalArrangement = Arrangement.Center,
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        Text(text = "当前点击：$count 次", style = MaterialTheme.typography.headlineMedium)
        Spacer(Modifier.height(16.dp))
        Button(onClick = { count++ }) { Text("点我 +1") } // 改 state 就自动刷新 Text，不用 findViewById！
    }
}
```

- **预期效果**：屏幕正中显示 `当前点击：0 次` 和一个按钮 `点我 +1`；每点一次数字自动 +1，**旋转横竖屏后计数依然保留**（因为用了 `rememberSaveable`）。
- **给 `@Composable` 的 3 条铁律**：① 可能按任意顺序执行、② 可能并行执行、③ 可能跳过不变的部分。所以**绝不要在函数体里直接发网络请求或改外部全局变量**。

### 第 16 课 `【核心必学】` 三大基础布局积木：`Column / Row / Box` 与 `Modifier` 链式顺序坑
- `Column`（竖排）、`Row`（横排）、`Box`（叠罗汉，做角标/遮罩/居中最常用）。
- **新手必踩坑——`Modifier` 顺序决定一切（从外向内层层包裹）！**
  - `.padding(16.dp).background(Color.Blue)`：先留白再涂蓝（蓝色在里面，**像外边距**）。
  - `.background(Color.Blue).padding(16.dp)`：先涂蓝再留白（蓝色包住留白，**像内边距**）。
  - `.clip(RoundedCornerShape(12.dp)).clickable { }`：点击涟漪会被圆角裁切；反过来写涟漪会溢出成直角。

```kotlin
@Composable
fun TagBadge(text: String, onClick: () -> Unit) {
    Row(
        modifier = Modifier
            .clip(RoundedCornerShape(999.dp))       // 1. 先裁圆角，让后续背景和点击波纹都是圆角
            .background(MaterialTheme.colorScheme.primaryContainer)
            .clickable(onClick = onClick)          // 2. 点击热区覆盖整个胶囊
            .padding(horizontal = 12.dp, vertical = 6.dp), // 3. 内边距把文字撑开
        verticalAlignment = Alignment.CenterVertically
    ) {
        Text(text = text, style = MaterialTheme.typography.labelLarge)
    }
}
```

### 第 17 课 `【核心必学】` 状态（State）、`rememberSaveable`、`derivedStateOf` 与状态提升
- **`remember`**：只跨重组保活，**横竖屏一转就重置**。
- **`rememberSaveable`**：额外存进 `Bundle`，**跨转屏和进程重建保活**（基本类型天然支持，复杂对象用 `@Parcelize` 或自定义 `Saver`）。
- **`derivedStateOf`**：当高频变化状态（如 `listState.firstVisibleItemIndex`）只需要算出一个低频结果（如“是否显示回到顶部按钮”）时，包一层 `derivedStateOf` 防止整屏疯狂重组。
- **状态提升（State Hoisting / 单向数据流 UDF）**：**状态往下传（参数），事件往上传（Lambda 回调）**——子组件不私藏状态，才能复用到任何页面、也方便 Preview 和测试。

| 存储方式 | 跨重组 | 跨横竖屏旋转 | 跨进程被杀重建（Process Death） | 适合存什么 |
| --- | :---: | :---: | :---: | --- |
| `remember` | ✅ | ❌ | ❌ | 临时动画态、展开/收起开关 |
| `rememberSaveable` | ✅ | ✅ | ✅（`< 500KB`） | 输入框草稿、选中 Tab、弹窗状态 |
| `ViewModel` + `StateFlow` | ✅ | ✅ | ❌（须配合 `SavedStateHandle`） | 页面完整业务状态、网络结果 |
| `SavedStateHandle` | ✅ | ✅ | ✅（`< 500KB`） | 路由 ID、筛选词、表单草稿键 |
| `Room` / `DataStore` | ✅ | ✅ | ✅（永久） | 业务数据、长文本草稿、用户设置 |

```kotlin
@Composable
fun SearchBar(query: String, onQueryChange: (String) -> Unit, modifier: Modifier = Modifier) {
    // 无状态组件：数据由父级传入，输入变化通过回调往上传
    OutlinedTextField(
        value = query,
        onValueChange = onQueryChange,
        placeholder = { Text("搜索任务…") },
        singleLine = true,
        modifier = modifier.fillMaxWidth()
    )
}
```

### 第 18 课 `【核心必学】` Compose 长列表：`LazyColumn`、`LazyRow` 与稳定 `key`
1,000 条列表绝不能用 `Column + verticalScroll`（一次创建 1,000 个节点直接卡死/爆内存）。用 **`LazyColumn`** 按需只渲染屏幕可见项，并传入唯一且稳定的 **`key`** 与 **`contentType`**（多种卡片混排时大幅提升复用效率）：

```kotlin
@Composable
fun TaskLazyList(items: List<TaskItem>, onToggle: (Long) -> Unit) {
    val listState = rememberLazyListState()
    // 只有滚动越过第 2 项的布尔值变化时才触发重组，避免每滚动 1 像素都重绘按钮！
    val showTopBtn by remember { derivedStateOf { listState.firstVisibleItemIndex > 2 } }

    Box(Modifier.fillMaxSize()) {
        LazyColumn(
            state = listState,
            contentPadding = PaddingValues(16.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            items(
                items = items,
                key = { it.id },                     // 必传稳定 ID，防增删条目状态错位闪烁！
                contentType = { "task_row" }         // 多类型列表区分 contentType 更顺滑
            ) { task ->
                TaskRow(task = task, onClick = { onToggle(task.id) })
            }
        }
        if (showTopBtn) { /* 悬浮回到顶部按钮 */ }
    }
}
```

### 第 19 课 `【核心必学】` Material 3、暗色模式、Edge-to-Edge、`Predictive Back` 与无障碍
现代上线 App 很容易在这几处被用户骂或被商店提醒：
1. **Material 3 与暗色模式**：使用 `MaterialTheme.colorScheme.surface / onSurface` 语义色，**绝不要写死 `Color.White` 或 `Color.Black`**，否则系统一切暗色模式字直接隐身。
2. **Edge-to-Edge（全面屏沉浸，Android 15+ 默认强制）**：在 Activity `onCreate` 调 `enableEdgeToEdge()`，用 `Scaffold` **正确消费 `innerPadding`**，否则内容会被顶部状态栏或底部小白条遮住。
3. **Predictive Back（预测性返回手势）**：Android 14/15 侧滑返回时会预览上一页，不要再用老旧重写的 `onBackPressed()`，改用 `BackHandler` 与 `android:enableOnBackInvokedCallback="true"`。
4. **无障碍（TalkBack / 大字号）**：所有有意义的图标按钮必写 **`contentDescription = "删除任务"`**；点击热区至少 **`48.dp × 48.dp`**；字号一律用 **`sp`** 别用 `dp`，这样老人调大系统字体不会截断。

```kotlin
Scaffold(
    topBar = { TopAppBar(title = { Text(stringResource(R.string.app_name)) }) },
    contentWindowInsets = WindowInsets.safeDrawing // 避开刘海/状态栏/手势条/软键盘
) { innerPadding ->
    // 必须把 innerPadding 传给内容容器！
    Box(Modifier.fillMaxSize().padding(innerPadding)) { /* 页面内容 */ }
}
```

### 第 20 课 `【核心必学】` Compose 副作用全家桶与防死循环
- **`LaunchedEffect(key)`**：进组合或 `key` 变化时启动协程，离开组合自动取消（适合一次性加载、监听 `Snackbar`、倒计时）。
- **`DisposableEffect(key)`**：需要**手动清理资源**时用（注册/反注册传感器、广播、播放器回调），末尾必写 `onDispose { ... }`。
- **`SideEffect`**：**每次成功重组后**同步非 Compose 状态（如更新日志埋点、第三方库属性）。
- **`rememberUpdatedState(callback)`**：在长期运行的 `LaunchedEffect(Unit)` 里安全拿到最新的回调引用，避免读到旧闭包。

```kotlin
@Composable
fun TimerListener(onTick: () -> Unit, lifecycleOwner: LifecycleOwner = LocalLifecycleOwner.current) {
    val currentOnTick by rememberUpdatedState(onTick) // 保证回调永远是最新的

    DisposableEffect(lifecycleOwner) {
        val observer = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_RESUME) currentOnTick()
        }
        lifecycleOwner.lifecycle.addObserver(observer)
        onDispose { lifecycleOwner.lifecycle.removeObserver(observer) } // 离开页面必解绑！
    }
}
```

### 第 21 课 `【核心必学】` Navigation Compose 类型安全路由与返回栈管理
现代 Navigation Compose（2.8+）支持配合 `Kotlinx Serialization` 写**类型安全路由**，彻底告别手拼字符串 `"detail/${id}"` 拼错闪退：

```kotlin
@Serializable object HomeRoute
@Serializable data class DetailRoute(val taskId: Long) // 只传 ID，严禁塞巨型对象！

@Composable
fun AppNavHost() {
    val navController = rememberNavController()
    NavHost(navController = navController, startDestination = HomeRoute) {
        composable<HomeRoute> {
            HomeScreen(onOpenDetail = { id -> navController.navigate(DetailRoute(id)) })
        }
        composable<DetailRoute> { backStackEntry ->
            val args = backStackEntry.toRoute<DetailRoute>() // 编译期类型安全取参！
            DetailScreen(taskId = args.taskId, onBack = { navController.popBackStack() })
        }
    }
}
```

- **底部 Tab 切换保活标准写法**：`navController.navigate(tab) { popUpTo(navController.graph.findStartDestination().id) { saveState = true }; launchSingleTop = true; restoreState = true }`，切来切去不重绘、不堆满返回栈。

---

## 阶段四：状态管理、网络、存储、分页与系统交互（第 22–29 课）

### 第 22 课 `【核心必学】` `ViewModel` + `StateFlow` + `SharedFlow`（附 `LiveData` 老项目对照）
- **持续状态用 `StateFlow`**（如 loading / 列表 / 错误文案，永远有当前值、自带防抖去重）；
- **一次性事件用 `SharedFlow` / `Channel`**（如弹 Toast、跳登录页——用 `StateFlow` 弹 Toast 会导致旋转屏幕又弹一次）；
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

### 第 23 课 `【核心必学】` 网络层实战：`OkHttp` + `Retrofit` + `Kotlinx Serialization`（附 `Gson` 对照）
- 为什么推荐 `Kotlinx Serialization` 替代老 `Gson`？**`Gson` 靠反射，遇到 Kotlin 非空字段后端返 `null` 会悄悄塞进 `null` 等你崩溃**；`Kotlinx Serialization` 在编译期生成解析代码、严格遵守 Kotlin 可空类型。
- 生产必配 4 件套：**超时时间**、**鉴权拦截器（`Interceptor`）**、**无感刷新 Token（`Authenticator`）**、**仅 Debug 构建打印 `HttpLoggingInterceptor`**（Release 严禁打印 Token/密码到 Logcat）。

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

### 第 24 课 `【核心必学】` 图片加载：`Coil 3` 异步解码、降采样与缓存
永远别直接 `BitmapFactory.decodeFile()` 把手机拍的 4000×3000 原图塞进小头像（一张未压缩 `ARGB_8888` 就占 `4000×3000×4 ≈ 48MB` 内存，几张直接 **`OutOfMemoryError`**）。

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

### 第 25 课 `【核心必学】` 本地存储：`Preferences DataStore` 与 `Room`（含数据库迁移）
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

### 第 26 课 `【核心必学】` 大数据分页加载：`Paging 3` 与 `RemoteMediator`
当接口一次可能返回几千/几万条记录（商品流、动态、聊天记录）时，别手写一堆 `page / isLoading / hasMore / 防抖` 变量——用官方 **`Paging 3`** 接管滑动触发下一页、错误重试与 **`RemoteMediator` 本地缓存（断网照样翻页）**。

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

### 第 27 课 `【进阶精通】` 离线优先（`Offline-First`）架构与单一数据源（SSOT）
> **大白话类比**：用户坐地铁进隧道点开 App，如果屏幕转圈圈等 10 秒接口返回“网络错误”，体验极差。**离线优先** = **先 0ms 读本地 `Room` 立刻出画面（SSOT 单一数据源）→ 后台静默请求接口 → 结果写回 `Room` → `Flow` 自动刷新界面！**

- **写操作同样抗弱网（Outbox 发件箱模式）**：用户新建/修改任务时，先写进本地 `Room`（标记 `syncStatus = PENDING` 并生成客户端 UUID 作为 **`clientRequestId` 幂等键**），立刻给用户成功反馈；再由 **`WorkManager`** 在检测到有网时后台补传服务器，服务端按 `clientRequestId` 去重防插两条。

| 同步策略 | 适用业务 | 冲突处理方式 | 风险提醒 |
| --- | --- | --- | --- |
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

- **头号大坑**：全量刷新接口返回后，不要直接 `DELETE FROM tasks` 再 `INSERT ALL`；如果用户还有 `PENDING` 未上传数据，会被瞬间清空——务必用事务只更新已同步记录，或保留 `syncStatus != 'SYNCED'` 的本地脏行。

### 第 28 课 `【进阶精通】` 通知渠道（`NotificationChannel`）与后台任务 `WorkManager`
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

### 第 29 课 `【进阶精通】` 依赖注入（`Hilt`）与分层架构（对比 `Dagger / Koin`）
> **大白话类比**：不要让厨师（`ViewModel`）每次做菜都自己跑出去种菜养猪（到处 `new Retrofit()`、`Room.databaseBuilder()`）；由专门的供应链管家（**依赖注入框架**）统一配好原料递进来——这样写单元测试时才能轻松把真接口换成假 Mock。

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

## 阶段五：性能排障、测试、安全、CI 与上架发布（第 30–37 课）

### 第 30 课 `【进阶精通】` 性能与崩溃排障：`ANR`、`OOM`、`Profiler`、`LeakCanary`、`StrictMode`
| 排查工具 | 适用问题 | 用法 |
| --- | --- | --- |
| **`LeakCanary`** | Activity / Fragment 内存泄漏 | 只需 `debugImplementation(...)` 一行依赖，零代码自动弹泄漏引用链！（头号元凶：把短命 `Activity Context` 塞进单例/长协程，应改用 `applicationContext`） |
| **`StrictMode`** | 开发期悄悄在主线程读写磁盘/网络 | 在 Debug 版 `Application.onCreate()` 开启 `detectAll().penaltyLog()`，一踩线立刻在 Logcat 告警 |
| **`Android Studio Profiler`** | 掉帧卡顿、CPU 飙升、内存抖动 | 录一段滑动/操作，看火焰图找出耗时最长的函数和频繁 GC 分配 |
| **`Layout Inspector`** | Compose 无效疯狂重组 | 开启 Recomposition Counts，一眼揪出输入 1 个字就重组 50 次的列表项，给参数加 `@Immutable` / 不可变集合 |
| **`ANR` 排查** | 主线程卡超 5 秒（输入事件）/ 10 秒（前台广播） | 看 `/data/anr/traces.txt`、`adb bugreport` 或 Play Vitals 中 `main` 线程卡在哪一把锁或 I/O 上 |
| **`Perfetto` / `dumpsys meminfo`** | 系统级卡顿与原生内存暴涨 | 用 `adb shell dumpsys meminfo com.your.pkg` 区分 Java Heap / Native Heap / Graphics 显存 |

- **线上高频 6 类内存泄漏速查**：① 单例/静态字段持有 `Activity`；② `Handler` 非静态内部类延迟消息未 `removeCallbacksAndMessages(null)`；③ 广播/监听器/传感器注册了没在 `onStop/onDestroy` 反注册；④ `WebView` 未从父容器移除就调 `destroy()`；⑤ `Fragment` 把 View 绑定存属性但未在 `onDestroyView` 置空；⑥ 长生命周期协程作用域（如 `GlobalScope`）捕获了界面对象。
- **线上崩溃监控闭环**：正式版必接 **`Firebase Crashlytics`** 或 **`Sentry`**（需在用户**同意隐私政策后**初始化），自动按版本聚合同类崩溃并配合 `mapping.txt` 还原混淆堆栈。

### 第 31 课 `【进阶精通】` 启动加速与流畅度进阶：`Baseline Profile` 与包体优化
- **先分清 3 种启动指标**（面试必考）：
  - **冷启动（Cold Start）**：进程不存在，从零拉起 `Application` + 首个 `Activity`（优化重点！健康目标通常 `< 1.5s`）；
  - **温启动（Warm Start）**：进程还在，但 `Activity` 被重建；
  - **热启动（Hot Start）**：进程与 `Activity` 都在后台，直接切回前台。
- **冷启动提速 4 步法**：① 用 **`Jetpack App Startup`** 统一梳理初始化依赖，非首屏必需 SDK（广告/分享/反馈）全部懒加载或同意隐私后异步初始化；② 首帧 `Application.onCreate()` 禁同步读大文件/数据库；③ 接入 **`Baseline Profile`（基准配置文件）** + **`Macrobenchmark`** 实测对比——安装时提前 AOT 编译热点启动/滑动路径，官方典型案例可明显缩短冷启动和减少首滑掉帧；④ 排查主线程绘制过度渲染（**Debug GPU Overdraw** 消灭大面积深红，减少无意义背景色叠加）。
- **包体瘦身三板斧（先开 `APK Analyzer` 找最大的文件）**：① 大位图转 `WebP` / 矢量图 `VectorDrawable`；② 开 R8 代码压缩和资源收缩（`isMinifyEnabled` + `isShrinkResources`）；③ 按架构拆分 ABI（`arm64-v8a` 为主流）与 `resourceConfigurations` 裁掉不需要的多语言资源。

### 第 32 课 `【进阶精通】` 兼容传统 View 与自定义绘制衔接
- **老 XML 里嵌 Compose**：放 `<androidx.compose.ui.platform.ComposeView>`，Fragment 中务必设置 **`ViewCompositionStrategy.DisposeOnViewTreeLifecycleDestroyed`**，否则 Fragment 进回退栈只销毁 View 不销毁对象时会严重内存泄漏。

```kotlin
// 1. XML / Fragment 中安全嵌入 Compose
composeView.setViewCompositionStrategy(
    ViewCompositionStrategy.DisposeOnViewTreeLifecycleDestroyed
)
composeView.setContent { MyAppTheme { ProfileHeader(name = "林同学") } }

// 2. Compose 中安全嵌入传统 View（如地图、WebView、播放器）
AndroidView(
    factory = { ctx -> WebView(ctx).apply { settings.javaScriptEnabled = false } },
    update = { webView -> if (webView.url != currentUrl) webView.loadUrl(currentUrl) },
    onRelease = { webView -> webView.destroy() } // 释放原生资源，防泄漏！
)
```

- **进阶路线**：需要深入三大测量布局绘制流程、事件分发冲突与 `Canvas` 炫酷自绘，直接衔接本课后续 **阶段七至阶段十一（第 39–64 课 · 自定义 View 精通）**。

### 第 33 课 `【进阶精通】` 自动化测试三层：`JUnit`、`Compose Testing` 与 `Espresso`
- **金字塔原则**：底盘多写毫秒级 **`JUnit` 单元测试**（跑在 JVM 无需手机，测 `ViewModel`、`Repository`、日期/金额计算与 `StateFlow`）；中层写关键流程 **`Compose Testing`** UI 测试；老 XML 页面用 **`Espresso`**；少量端到端冒烟验证。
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

### 第 34 课 `【进阶精通】` 移动安全底线：HTTPS、`R8 / ProGuard` 混淆与 `mapping.txt`
- **安全三条红线**：① **严禁硬编码服务端私密 API Key / AK-SK 到 `BuildConfig` 或代码**（反编译 `jadx` 3 秒全看光！敏感接口一律走自己后端中转鉴权）；② 正式版禁用明文 HTTP（如下方 `network_security_config.xml`）；③ `WebView` 默认关闭非必要 `JS` 桥接与本地文件访问（详见第 67 课）。

```xml
<!-- res/xml/network_security_config.xml（并在 Manifest <application> 中引用） -->
<network-security-config>
    <base-config cleartextTrafficPermitted="false" />
    <!-- 仅在 Debug 构建变体里覆盖允许连本地测试服 -->
</network-security-config>
```

- **R8 代码混淆瘦身**：在 `release` 构建开启 `isMinifyEnabled = true`、`isShrinkResources = true`（注意：用了反射 / Gson / JNI 的类必须加 `@Keep` 或 `-keep` 规则，否则正式包字段名变 `a/b/c` 全解析为空值闪退！Kotlinx Serialization 编译期生成代码，对 R8 更友好）。
- **`mapping.txt` 保命存档与堆栈还原**：每次发版产生的 `app/build/outputs/mapping/release/mapping.txt` 必须归档上传至 Crashlytics / Sentry，或本地用 SDK 自带的 **`retrace`** 命令还原线上 `a.b.c()` 混淆堆栈！生物识别、`Keystore` 与防篡改详见第 71 课。

### 第 35 课 `【进阶精通】` 签名密钥（`Keystore`）安全保管与正式包（`AAB / APK`）构建
- **保命警告**：签名证书 `.jks / .keystore` 与密码**绝不能提交到 Git**，必须**加密冷备份 2 份**（一旦丢失，永远无法给线上已发布 App 推送覆盖更新！Google Play 强烈建议开启 **Play App Signing**——把 Upload Key 和真实 App Signing Key 分开，哪怕 Upload Key 丢了还能找 Google 重置）。
- **APK 签名演进（V1 → V4）**：老 **V1（JAR 签名）** 慢且易被改元数据；**V2（全文件校验，Android 7.0+）** 防篡改且验签快；**V3（支持密钥轮换，Android 9+）**；**V4（流式增量安装，适合调试大包）**。正式发布务必保留 V2/V3。

```bash
# 生成正式发布用 Keystore（务必妥善冷备，密码勿写入命令行历史或仓库）
keytool -genkeypair -v -keystore release-upload.jks \
  -keyalg RSA -keysize 2048 -validity 10000 -alias upload
# 校验已签 APK 签名方案版本
apksigner verify --verbose app-release.apk
```

- **`AAB` vs `APK`**：Google Play 上架强制提交 **`AAB`（Android App Bundle）**（商店按用户手机 CPU/屏幕密度下发瘦身切片）；国内应用商店与官网直装通常需要 **`APK`**，并用 **`productFlavors`** 区分多渠道或开发/测试/生产环境（完整 Gradle 写法见附录 D，多商店提审详见第 37 课与 [《App 与 PC 软件上架发布全流程实战》](../app-pc-store-publishing-course/App与PC软件上架发布全流程实战_GooglePlay_AppStore_华米OV_Win_macOS教程.html)）。

### 第 36 课 `【进阶精通】` `GitHub Actions` CI 自动化流水线
别再每次手动“点了 Build 忘了跑测试就发包”。配一份最小 CI，每次 push/PR 自动检查编译、Lint 和单元测试：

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

### 第 37 课 `【进阶精通】` 上架合规清单：`Google Play` 与国内应用商店隐私红线
写完代码不代表能过审！以下是真实拒审高频区（**每年政策有变动，以官方最新审核文档为准**）：
1. **隐私政策“同意前零收集”**：用户未主动点击“同意隐私协议”前，**严禁初始化任何会读取设备 ID / OAID / 定位 / 安装列表的第三方 SDK**（如统计、广告、推送）！
2. **权限最小化与场景说明**：每个危险权限必须有明晰业务场景；不要为了“以后可能用”提前申请。
3. **账号注销与数据删除**：只要有注册登录功能，App 内必须提供方便可达的**注销账号入口**。
4. **`Target SDK`、`16 KB` 页对齐与合规披露**：跟进官方年度 `Target SDK` 与 **Android 15/16 `16 KB` 内存页对齐**要求（详见第 79 课）；Google Play 需填写《数据安全表单》并推荐配合**灰度放量（Staged Rollout：1% → 10% → 50% → 100%）**；国内商店需准备软件著作权 / ICP App 备案 / 第三方 SDK 清单与隐私政策链接。
5. **系统自动备份隐私防漏**：默认 `android:allowBackup="true"` 可能把用户登录态或本地草稿自动上传云盘，应在 Manifest 中明确配置 `android:dataExtractionRules` 与 `android:fullBackupContent` 排除敏感 `DataStore` 与密钥库相关文件。

---

## 阶段六：综合毕业实战（第 38 课）

### 第 38 课 `【进阶精通】` 独立开发并真机运行「离线优先个人记账 / 任务 App」
把本课 1–33 课真正串成一个**能放进简历、能当面演示的作品**：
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
- **阶段七至阶段十一（第 39–64 课 · 自定义 View 精通）**
- [《Android Framework 底层源码》](../android-framework-course/android_framework_course.html)
- [《JNI / NDK》](../jni-ndk-course/JNI与Android_NDK跨语言原生开发教程.html)

## 阶段七：自定义 View 分类与三大核心流程（第 39–45 课）

### 第 39 课 `【核心必学】` 4 种自定义路线怎么选？
遇到自定义 UI 需求时，不要默认直接继承 `View` 从零绘制。Android 传统 View 体系有 4 条难度递进的路线，**能用前两种解决的绝不硬写后两种**：
1. **继承现有控件**：在现成控件上微调增强（如继承 `AppCompatEditText` 顺手在右侧加一键清空图标，自带输入法、光标、剪贴板全部能力）；
2. **组合控件**：继承 `ConstraintLayout` / `FrameLayout`，用 XML 或代码拼装一个可复用顶栏/商品卡片，只需对外暴露少量业务属性；
3. **自绘控件**：继承 `View`，亲手重写 `onMeasure()` + `onDraw()`，适合系统完全没有的图形（仪表盘、股票 K 线、声波条、手写签名板）；
4. **自定义容器**：继承 `ViewGroup`，重写 `onMeasure()` + `onLayout()`，负责按特殊规则摆放子控件（流式换行标签 `FlowLayout`、环形转盘菜单）。
- **新手踩坑点**：① 想做个带图标和标题的简单按钮，却去继承裸 `View` 自己画图画字，结果漏掉点击水波纹、无障碍和文字换行踩一地坑；② 继承旧版 `EditText` 而不是 `AppCompatEditText`，丢失 Material 主题着色兼容。

### 第 40 课 `【核心必学】` 坐标系、`padding` vs `margin` 与 `dp / sp` 换算
Android 屏幕坐标系就像“你书桌上的一张稿纸”：左上角是原点 `(0, 0)`，X 轴向右增大，**Y 轴向下增大**（和初中数学课 Y 轴向上刚好相反）。

同时死记一条铁律：**`margin`（外边距）归父容器 `ViewGroup` 管，`padding`（内边距）归你自己的 `View` 管！** 继承裸 `View` 自绘时若不主动扣除 `padding`，XML 里写的 `android:padding="20dp"` 会彻底失效。

**标准 `dp/sp` 转像素扩展函数（Kotlin 随身工具）**：
```kotlin
val Float.dp: Float get() = TypedValue.applyDimension(
    TypedValue.COMPLEX_UNIT_DIP, this, Resources.getSystem().displayMetrics
)
val Float.sp: Float get() = TypedValue.applyDimension(
    TypedValue.COMPLEX_UNIT_SP, this, Resources.getSystem().displayMetrics
)
// onDraw 时计算可用内容区：
val availW = width - paddingLeft - paddingRight
val availH = height - paddingTop - paddingBottom
```
- **区分四个边界**：`left/top/right/bottom` 是相对父容器的静态位置；做属性动画平移后，`x = left + translationX` 才是视觉真实坐标。
- **新手踩坑点**：① 直接把 `16` 当成 `16dp` 传进 `canvas.drawCircle(..., 16f)`，但 Canvas 全部参数单位均为**物理像素 `px`**，在 480dpi 高分屏上小得像芝麻！② 适配阿拉伯语等 RTL 布局时硬读 `paddingLeft` 而不考虑 `paddingStart`。

### 第 41 课 `【核心必学】` 彻底吃透 `MeasureSpec`（高 2 位 Mode + 低 30 位 Size）
父容器和子 View 怎么商量“你到底该占多大地方”？为了极致省内存（不每次测量都 `new` 一个对象），Android 工程师玩了个极客位运算花招——把**测量模式（2 bit）**和**参考尺寸（30 bit）**压缩塞进了一个普通的 `Int` 里，这就是 **`MeasureSpec`**。
- **`EXACTLY`（精确模式）**：父容器直接拍板定死尺寸（比如 XML 写了 `120dp`，或父定宽且子写 `match_parent`）；
- **`AT_MOST`（最大上限模式）**：父容器说“最多不能超过这么多，你按自己内容缩着点”（典型对应 **`wrap_content`**）；
- **`UNSPECIFIED`（不限模式）**：父容器说“想多大就多大”，常见于 `ScrollView` 或 `RecyclerView` 沿着滚动方向测量子项。

**解包标准 API**：
```kotlin
val mode = MeasureSpec.getMode(widthMeasureSpec) // 不要手写位掩码
val size = MeasureSpec.getSize(widthMeasureSpec)
```
- **生活类比**：`EXACTLY` 像“家长直接给你发一张固定 1.2 米书桌”；`AT_MOST` 像“给你 1.2 米空地，桌子买多大你自己定但别超宽”；`UNSPECIFIED` 像“无限大操场随便摆”。
- **新手踩坑点**：在 `ScrollView` 里塞自定义 View 却忘了处理 `UNSPECIFIED`，导致 `specSize` 拿回来是 `0`，直接把 View 测没了。

### 第 42 课 `【核心必学】` 交互推演：`MeasureSpec` 计算 & 触摸事件 U 型分发模拟器
`MeasureSpec` 的“父规格 + 子 LayoutParams → 子规格”转换矩阵，以及触摸事件的 U 型传递链，是 Android 面试和排障最容易脑子打结的两大硬骨头。下面这个交互实验室把两者合并推演，点一点立刻彻底通透！

<!-- WIDGET:android_measurespec_lab -->

**建议跟着做这 3 组对照推演**：
1. **看穿 `wrap_content` 的诞生**：把父容器设为 `EXACTLY 300dp`，子 View 选 `wrap_content`，观察生成的子 `MeasureSpec` 为什么自动变成了 **`AT_MOST 300dp`**；
2. **看穿嵌套 `ScrollView` 场景**：把父容器切到 `UNSPECIFIED`，看看子 View 选 `match_parent` 和 `wrap_content` 时的最终模式变化；
3. **验证触摸 U 型拦截链**：勾选父 `ViewGroup` 拦截开关 vs 子 `View` 消费 `ACTION_DOWN` 开关，追踪事件如何沿 `Activity → ViewGroup → View` 下沉、消费或中途触发 **`ACTION_CANCEL`**。
- **新手踩坑点**：误以为子 View 的 `MeasureSpec` 仅仅由子自己的 `layout_width` 决定——记住：**它永远是“父容器的 `MeasureSpec`”与“子 View 自己的 `LayoutParams`”共同博弈出来的产物！**

### 第 43 课 `【核心必学】` 头号经典坑：`wrap_content` 居然表现得像 `match_parent`。
每个新手写完第一个裸继承 `View` 的自绘控件，在 XML 里写上 `android:layout_width="wrap_content"`，一运行却发现它居然把整屏撑满，活脱脱一个 `match_parent`！

真相就在 `View.java` 源码里：系统默认 `getDefaultSize()` 对 `AT_MOST` 和 `EXACTLY` 一视同仁，全直接返回了上限 **`specSize`**。

**标准写法（使用 `resolveSize`）**：
```kotlin
override fun onMeasure(widthMeasureSpec: Int, heightMeasureSpec: Int) {
    // 1. 算出“内容真实所需尺寸 + 四周 padding”
    val desiredW = (defaultDiameterPx + paddingLeft + paddingRight)
    val desiredH = (defaultDiameterPx + paddingTop + paddingBottom)
    // 2. 用系统自带的 resolveSize() 完美兼容 EXACTLY / AT_MOST / UNSPECIFIED 三种模式！
    setMeasuredDimension(
        resolveSize(desiredW, widthMeasureSpec),
        resolveSize(desiredH, heightMeasureSpec)
    )
}
```
- **原理解析**：`resolveSize(desired, spec)` 在 `EXACTLY` 时听父级的返回 `specSize`；在 `AT_MOST` 时返回 `min(desired, specSize)`（内容够小就紧贴内容，超上限就截断不越界）；在 `UNSPECIFIED` 时返回 `desired`。
- **新手踩坑点**：① 忘了把 `paddingLeft + paddingRight` 加进 `desiredW`，导致加了内边距后图形被切掉一半；② 漏调 `setMeasuredDimension()`，运行时直接抛出 `IllegalStateException` 崩溃。

### 第 44 课 `【核心必学】` `onLayout` 摆放子 View 与自定义 `LayoutParams`
写自定义容器（继承 `ViewGroup`，如热门标签自动换行 `FlowLayout`）就像“体育委员给全班排方阵”。

先在 `onMeasure()` 里量完每个同学的宽高（加上 `margin`）算出一共几行；再到 `onLayout()` 里发号施令，告诉每人站到哪个 `(left, top, right, bottom)` 格子。

**`FlowLayout` 两大核心骨架**：
```kotlin
// 1. 若支持子 View 写 layout_margin，必须重写 generateLayoutParams 返回 MarginLayoutParams！
override fun generateLayoutParams(attrs: AttributeSet?) = MarginLayoutParams(context, attrs)

// 2. onLayout 中务必跳过 View.GONE 的隐藏子 View！
override fun onLayout(changed: Boolean, l: Int, t: Int, r: Int, b: Int) {
    var curX = paddingLeft
    var curY = paddingTop
    var rowMaxH = 0
    for (i in 0 until childCount) {
        val child = getChildAt(i)
        if (child.visibility == GONE) continue
        val lp = child.layoutParams as MarginLayoutParams
        val cw = child.measuredWidth + lp.leftMargin + lp.rightMargin
        val ch = child.measuredHeight + lp.topMargin + lp.bottomMargin
        if (curX + cw > width - paddingRight && curX > paddingLeft) {
            curX = paddingLeft; curY += rowMaxH; rowMaxH = 0
        }
        child.layout(curX + lp.leftMargin, curY + lp.topMargin,
                     curX + lp.leftMargin + child.measuredWidth, curY + lp.topMargin + child.measuredHeight)
        curX += cw; rowMaxH = maxOf(rowMaxH, ch)
    }
}
```
- **新手踩坑点**：① 在 `onLayout` 里误用 `child.width` 而不是 **`child.measuredWidth`**（在调用 `child.layout()` 之前，`child.width` 还是 `0`）；② 忘了跳过 `visibility == GONE` 的子 View，结果隐藏按钮在流式布局里占了一块诡异大空白。

### 第 45 课 `【核心必学】` 构造器、`attrs.xml` 自定义属性与 `typedArray.recycle()`
- 优秀的自定义 View 不该把颜色、线条粗细写死在 Kotlin 代码里，而要像系统 `TextView` 一样支持在 XML 布局里优雅配置 `app:ringColor="#16A34A"`！ 同时 Kotlin 的 `@JvmOverloads` 注解能帮你把 3 个啰嗦的构造方法缩成 1 行，省心又规范。

**标准声明与读取模板**：
```xml
<!-- res/values/attrs.xml -->
<resources>
  <declare-styleable name="RingProgressView">
    <attr name="ringColor" format="color" />
    <attr name="ringWidth" format="dimension" />
    <attr name="ringProgress" format="float" />
  </declare-styleable>
</resources>
```
```kotlin
class RingProgressView @JvmOverloads constructor(
    context: Context, attrs: AttributeSet? = null, defStyleAttr: Int = 0
) : View(context, attrs, defStyleAttr) {
    private var ringColor = Color.BLUE
    private var ringWidth = 8f.dp
    init {
        // AndroidX KTX 的 withStyledAttributes / .use 自动调用 recycle()，杜绝泄漏！
        context.obtainStyledAttributes(attrs, R.styleable.RingProgressView).use { a ->
            ringColor = a.getColor(R.styleable.RingProgressView_ringColor, ringColor)
            ringWidth = a.getDimension(R.styleable.RingProgressView_ringWidth, ringWidth)
        }
    }
}
```
- **新手踩坑点**：① 继承 `AppCompatEditText` / `AppCompatButton` 等带默认主题样式的控件时，盲目使用 `@JvmOverloads` 且把 `defStyleAttr` 默认填 `0`，会直接把系统默认点击边框、光标和背景主题全干没（应传 `androidx.appcompat.R.attr.editTextStyle` 或分别手写构造器）；② 忘记 `recycle()` 释放 `TypedArray` 对象池。

## 阶段八：Canvas、Paint、Path 与文字基线精绘（第 46–52 课）

### 第 46 课 `【核心必学】` 铁律：严禁在 `onDraw()` 里 `new Paint()` / `new Path()` / `decodeBitmap()`。
这是一条写进大厂 Android 代码规范第一页的铁律！现代手机多为 **90Hz / 120Hz 高刷屏**，滑动时 **`onDraw()` 每秒最多调 120 次**（每帧预算仅 `8.3ms`）。

若你在 `onDraw()` 里随手写 `val paint = Paint()` 或 `RectF(...)`，1 分钟就造出 7,200 个短命垃圾对象，直接把 GC 逼到停顿掉帧。

**零分配正确初始化姿势**：
```kotlin
private val ringPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
    style = Paint.Style.STROKE
    strokeCap = Paint.Cap.ROUND
}
private val arcBounds = RectF() // 成员变量预先分配，绝不在 onDraw 里 new！

override fun onSizeChanged(w: Int, h: Int, oldw: Int, oldh: Int) {
    super.onSizeChanged(w, h, oldw, oldh)
    // 只有控件尺寸真正改变时，才更新坐标框与渐变 Shader！
    val inset = ringPaint.strokeWidth / 2f
    arcBounds.set(paddingLeft + inset, paddingTop + inset, w - paddingRight - inset, h - paddingBottom - inset)
}
```
- **新手踩坑点**：① 避开了 `new Paint()`，却忘了在 `onDraw()` 里做字符串拼接或创建 `LinearGradient(...)` / `Path()`（同样每帧分配内存！全部提到 `onSizeChanged()` 复用，`Path` 用 `path.rewind()` 重置）；② 忽略 Android Studio 弹出的黄色 Lint 警告 **`Avoid object allocations during draw/layout operations`**。

### 第 47 课 `【核心必学】` `Paint` 常用核心属性（抗锯齿、线帽、虚线、着色器 Shader）
`Canvas` 是画纸，`Paint` 就是你手里那支全能魔法画笔——粗细、空心实心、圆润端点、彩虹渐变全由它定！想要画出精致不粗糙的商业级 UI，下面这组配置每天都要用到：
- **必开抗锯齿**：`Paint(Paint.ANTI_ALIAS_FLAG or Paint.DITHER_FLAG)`，消除斜线与圆弧边缘难看的阶梯锯齿；
- **描边与线帽**：`style = Paint.Style.STROKE`，配合 `strokeCap = Paint.Cap.ROUND`（圆头进度条灵魂）和 `strokeJoin = Paint.Join.ROUND`（折线拐角不尖刺）；
- **虚线与圆角折线**：`pathEffect = DashPathEffect(floatArrayOf(12f, 8f), phase)`（把 `phase` 做动画就能做出蚂蚁行军虚线）；
- **渐变着色器 Shader**：`LinearGradient`（线性）、`RadialGradient`（光晕）、**`SweepGradient`（扫描圆环彩虹仪表盘绝配）**。
- **新手踩坑点**：① 画圆环进度条时把半径算成了 `width / 2f` 却没减去 `strokeWidth / 2f`——因为描边是沿路径**内外各扩展一半宽度**的，忘减一半线宽会导致圆环四边被啃平切掉！② 使用 `SweepGradient` 起点默认在 3 点钟方向，记得给 Shader 配一个 `Matrix().apply { setRotate(-90f, cx, cy) }` 转到 12 点钟。

### 第 48 课 `【核心必学】` `Path`、`PathMeasure` 与炫酷轨迹进度动画
想做出支付宝付款成功的“圆圈画完立刻一笔勾出对号”、或者心电图动态向前爬行的丝滑特效？别自己用三角函数硬算 500 个点坐标！把整条形状画进一条 **`Path`** 里，然后请出神奇的“智能裁缝尺” **`PathMeasure`**——它能精确量出任意复杂贝塞尔曲线的总长度，并按进度 `0f..1f` 截取其中任意一段。

**支付成功动态勾号核心代码**：
```kotlin
private val fullPath = Path()
private val dstPath = Path()
private val pathMeasure = PathMeasure()
private var animFraction = 0f // 由 ValueAnimator 驱动 0f -> 1f

override fun onDraw(canvas: Canvas) {
    dstPath.rewind()
    dstPath.lineTo(0f, 0f) // ⚡ 经典避坑：防止旧版硬件加速下 getSegment 截取空白不绘制！
    pathMeasure.setPath(fullPath, false)
    pathMeasure.getSegment(0f, pathMeasure.length * animFraction, dstPath, true)
    canvas.drawPath(dstPath, checkPaint)
}
```
- **动态取切线方向**：调用 `pathMeasure.getPosTan(distance, pos, tan)` 还能实时拿到路径上任意一点的坐标与切线角度，轻松做出“小飞机沿曲线自动转头飞行”效果！
- **新手踩坑点**：① `Path` 包含多段不连续子轮廓（多次 `moveTo`）时，`pathMeasure.length` 只返回**第一段轮廓的长度**，必须循环调用 `pathMeasure.nextContour()` 遍历后续各段；② 忘写 `dstPath.rewind()` 导致旧轨迹反复叠加越来越粗。

### 第 49 课 `【核心必学】` 文字垂直居中永远别用 `height / 2`！算准 `FontMetrics` 基线。
给圆形徽章中间画数字时，新手常写 `canvas.drawText("99", width / 2f, height / 2f, textPaint)`，结果数字明显**飘在圆心上方**！

原因是 `drawText(text, x, y, paint)` 里的 **`y` 不是文字中心，而是英文四线三格本里的“基线（Baseline）”**。

**绝对肉眼垂直居中黄金公式（背下来受用终身）**：
```kotlin
textPaint.textAlign = Paint.Align.CENTER // X 轴自动以 centerX 水平居中
val fm = textPaint.fontMetrics
// fm.ascent 为负数（基线到字符顶），fm.descent 为正数（基线到字符底）
val baseline = centerY - (fm.ascent + fm.descent) / 2f
canvas.drawText(label, centerX, baseline, textPaint)
```
- **如何精准贴紧纯数字/大写字母（去掉拉丁字母下沉空隙）**：如果只画 `0-9` 百分比数字，还可以用 `textPaint.getTextBounds(label, 0, label.length, boundsRect)` 配合 `centerY - (boundsRect.top + boundsRect.bottom) / 2f` 实现像素级视觉绝对居中。
- **新手踩坑点**：① 画动态跳动百分比时直接用 `getTextBounds` 每帧重算垂直居中，导致 `1` 和 `8` 跳动时文字上下轻微抽搐（动态文本一律用稳定的 **`fontMetrics` 公式** 才能纹丝不动）；② 需要绘制多行自动换行富文本时，千万别自己手写循环拆行，直接用系统 **`StaticLayout`**。

### 第 50 课 `【核心必学】` `Canvas` 状态栈（`save/restore`）、裁剪 `clipPath` 与矩阵变换
- 要画一个带 60 根放射状刻度的复古机械手表盘，新手拿着 `sin / cos` 算 60 组起止坐标算得头皮发麻。 老手笑了：何必旋转笔，**转画纸**不就行了！ 用 `canvas.rotate(6f, cx, cy)` 每画一根正上方短线就把画布转 `6°`，6 行循环轻松搞定！
- 而且永远别忘了用状态栈存档还原，就像给画布“操作前拍个快照，画完立刻复原”。

**现代 Kotlin KTX 零漏写神技**：
```kotlin
// 使用 androidx.core.graphics 的 withSave / withRotation / withClip，彻底杜绝漏写 restore()！
for (i in 0 until 60) {
    canvas.withRotation(degrees = i * 6f, pivotX = cx, pivotY = cy) {
        val len = if (i % 5 == 0) 14f.dp else 7f.dp
        drawLine(cx, topEdge, cx, topEdge + len, tickPaint)
    }
}
```
- **变换顺序反直觉真相**：Canvas 的变换矩阵是从下往上（代码倒序）作用于图形的——记住口诀：**“写代码时，想把谁放中心转，就先 `translate` 到目标中心，再 `rotate/scale`，最后在 `(0, 0)` 原点画图”**！
- **新手踩坑点**：① 用 `canvas.clipPath(roundRectPath)` 切圆角图片时，发现斜边有微弱锯齿——高版本系统已支持硬件加速抗锯齿，但静态图片圆角更推荐使用 **`ViewOutlineProvider`（`clipToOutline = true`）** 或 `BitmapShader`，更丝滑且支持阴影！② 手写 `save()` / `restore()` 中途遇到 `return` 导致栈不配对直接崩溃。

### 第 51 课 `【核心必学】` `PorterDuff.Mode` / `BlendMode` 混合遮罩与离屏缓冲坑
想做“刮刮乐擦除”、“星形头像抠图”或“双圆重叠镂空”，就要用像素混合 **`PorterDuffXfermode`（API 29+ 升级为 `BlendMode`）**。

底层规则很简单：先画底图（DST），再盖贴纸（SRC）按规则混合——例如 **`SRC_IN`** 只保留两者重叠处的源图内容。

**90% 新手都会踩的“黑底惨案”避坑模板**：
```kotlin
// ❌ 直接在默认 Canvas 上设 Xfermode，因为窗体底层自带背景色，混合完边缘全变黑块！
// ✅ 必须用 saveLayer 开一块透明离屏画布，且尽量限定最小矩形 area 控显存！
val saveCount = canvas.saveLayer(boundsRect, null)
canvas.drawCircle(cx, cy, radius, maskPaint)    // 1. 先画目标形状 DST
photoPaint.xfermode = srcInMode                 // 2. 设置 SRC_IN 混合模式
canvas.drawBitmap(avatarBitmap, null, boundsRect, photoPaint) // 3. 画源图 SRC
photoPaint.xfermode = null                      // 4. 立刻清空避免污染后续绘制！
canvas.restoreToCount(saveCount)                // 5. 把合成结果盖回主画布！
```
- **性能红线**：`saveLayer()` 每帧会分配额外离屏纹理缓冲并切换 GPU 渲染目标，开销极高！**能用 `BitmapShader` 画圆形头像或 `ViewOutlineProvider` 切圆角的，坚决别动 `saveLayer`！**
- **新手踩坑点**：传 `canvas.saveLayer(null, null)` 把整块屏幕全开了离屏缓冲（极耗性能），务必传入精确包裹图形的最小 `RectF`。

### 第 52 课 `【核心必学】` `invalidate()` vs `postInvalidate()` 与脏区重绘
改了自定义进度条的 `progress` 属性后，画面怎么纹丝不动？因为 Android 不会每改一个字段就盲目重画，你得主动敲锣通知渲染管线：“我的数据变了，下一帧 VSync 信号到来时请重新调用我的 `onDraw()`！”
- **`invalidate()`**：只能在**主线程（UI 线程）**调用，打上重绘脏标记等待下一次 16.6ms/8.3ms VSync 刷新；
- **`postInvalidate()`**：可在**任意后台子线程**安全调用，内部通过 `Handler` 切回主线程触发重绘；
- **`requestLayout()`**：不仅要重画，连**大小或位置都变了**（比如标签文字变长了需要重新 `onMeasure + onLayout`）时才调用它——开销比单纯 `invalidate()` 大得多。

**优雅的属性封装（防无意义空刷耗电）**：
```kotlin
var progress: Float = 0f
    set(value) {
        val clamped = value.coerceIn(0f, 1f)
        if (field == clamped) return // 值没变就别白白触发重绘！
        field = clamped
        invalidate()
    }
```
- **新手踩坑点**：① 在子线程直接调 `invalidate()` 抛出经典的 `CalledFromWrongThreadException` 崩溃；② 只改了文字颜色却顺手调了 `requestLayout()`，触发整棵父容器链重新测量布局引发明显掉帧。

## 阶段九：触摸事件分发与滑动冲突终极解法（第 53–57 课）

### 第 53 课 `【核心必学】` 牢记 U 型责任链：`dispatch → onIntercept → onTouchEvent`
Android 触摸事件分发是高频核心考点，可类比为 **“任务单逐级派发（父容器 → 子容器 → 目标 View）”**：
1. **向下传递（`dispatchTouchEvent`）**：手指刚按下（`ACTION_DOWN`），任务单从 `Activity → PhoneWindow → DecorView → ViewGroup → 子 View` 逐级往下派；
2. **中层拦截（`onInterceptTouchEvent`，仅 `ViewGroup` 有）**：部门经理看了一眼觉得这活该自己干（返回 `true`），就截胡自己处理；否则放行（`false`）给下属；
3. **向上汇报（`onTouchEvent`）**：如果最底层子 View 接下了 `ACTION_DOWN`（返回 `true`），本轮整个手势序列（后续所有 `MOVE` 与 `UP`）就认准它了；如果谁都不接（全返回 `false`），任务单沿 U 型原路退回给老板 `Activity`。

**最常漏写的生死分支——`ACTION_CANCEL`！**
```kotlin
override fun onTouchEvent(event: MotionEvent): Boolean {
    when (event.actionMasked) {
        MotionEvent.ACTION_DOWN -> { isPressedState = true; invalidate(); return true }
        MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> {
            // 如果中途被外层 ScrollView 抢走事件，你收不到 UP，只会收到一次 CANCEL！
            isPressedState = false; invalidate()
        }
    }
    return super.onTouchEvent(event)
}
```
- **新手踩坑点**：① 在 `onTouchEvent` 里忘了给 `ACTION_DOWN` 返回 `true`，结果后面的 `ACTION_MOVE` 和 `ACTION_UP` 一个也收不到；② 漏处理 `ACTION_CANCEL`，用户按住按钮一滑动，按钮永久卡在深色“按压态”弹不回来！

### 第 54 课 `【核心必学】` 滑动冲突两大标准模板（外部拦截法 vs 内部拦截法）
项目里最让人崩溃的交互莫过于“横滑的 `ViewPager2` 里面套了竖滑的 `RecyclerView`”或者“竖向 `ScrollView` 里嵌了个横向拖动的自定义滑块”——手指刚一动，父子互相抢事件，要么滑不动、要么滑斜了乱翻页！牢记下面两套标准模板，任何滑动冲突迎刃而解：

- **模板 1：外部拦截法（最符合分发逻辑，90% 场景首选）**：
```kotlin
// 在父 ViewGroup 中重写 onInterceptTouchEvent：
override fun onInterceptTouchEvent(ev: MotionEvent): Boolean {
    return when (ev.actionMasked) {
        MotionEvent.ACTION_DOWN -> { lastX = ev.x; lastY = ev.y; false } // 铁律：DOWN 绝不拦截！
        MotionEvent.ACTION_MOVE -> {
            val dx = abs(ev.x - lastX); val dy = abs(ev.y - lastY)
            dx > dy && dx > touchSlop // 只有明显横向拖动且超阈值时，父容器才出手拦截！
        }
        else -> false // UP 也不拦截，否则子 View 无法触发点击！
    }
}
```
- **模板 2：内部拦截法**（当不能改父容器源码，如外层是系统 `ScrollView` 时）：子 View 在 `ACTION_DOWN` 调 `parent.requestDisallowInterceptTouchEvent(true)` 暂时请父容器别插手，等 `ACTION_MOVE` 发现用户其实是想竖滑再改传 `false` 把控制权还给父容器。
- **新手踩坑点**：外部拦截法里把 `ACTION_DOWN` 返回了 `true`——父容器一上来就把事件截死，子 View 里的所有按钮点击和滑动将彻底瘫痪。

### 第 55 课 `【核心必学】` `touchSlop`、`VelocityTracker` 与 `OverScroller` 惯性飞滑
自己写滑动控件时，最容易露怯的“山寨感”有两处：一是轻点按钮手指稍微抖了 2 像素就被误判成滑动，二是手指用力一甩松开后页面戛然而止像撞了墙！配齐 Android 官方手感三件套，立刻拥有原生列表般的丝滑物理惯性：
1. **防手抖最小滑动距离 `touchSlop`**：绝不写死 `if (abs(dx) > 10)`，必须读系统按屏幕密度算好的 **`val touchSlop = ViewConfiguration.get(context).scaledTouchSlop`**；
2. **甩手初速度测速仪 `VelocityTracker`**：在 `DOWN/MOVE` 喂入 `vt.addMovement(event)`，在 `UP` 调用 `vt.computeCurrentVelocity(1000)` 拿到每秒像素速度 `xVelocity`，用完务必 `vt.recycle()`；
3. **弹性惯性引擎 `OverScroller`**：松手时调 `scroller.fling(...)` 并 `invalidate()`，再重写 **`computeScroll()`** 逐帧驱动平滑减速滚动。

**`computeScroll()` 标配模板**：
```kotlin
override fun computeScroll() {
    if (scroller.computeScrollOffset()) {
        scrollTo(scroller.currX, scroller.currY)
        postInvalidateOnAnimation() // 紧贴下一帧 VSync 丝滑续播！
    }
}
```
- **新手踩坑点**：① `VelocityTracker` 只管 `obtain()` 忘了在 `UP/CANCEL` 里 `recycle()` 引发对象池泄漏；② 忘了重写 `computeScroll()`，调了 `scroller.startScroll()` 后界面纹丝不动。

### 第 56 课 `【核心必学】` `NestedScrollingParent3 / Child3` 现代嵌套滑动
传统 `onInterceptTouchEvent` 有个死穴：**同一根手指按住不松手**的一次手势里，父容器一旦拦截，就无法在中途顺滑把剩余距离交还给子 View！

而打开电商详情页时，手指上滑先折叠吸顶大图，**不用抬手**，底部列表就能无缝接着滚——这就是现代 **`NestedScrolling` 嵌套滑动协议**的魔力。

**核心接力机制（像接力赛分摊距离 `consumed[]`）**：
1. **子发起、父先吃（`onNestedPreScroll`）**：手指在子 `RecyclerView` 上向上滑了 `dy = 50px`，子先礼貌地把 `50px` 报给实现了 `NestedScrollingParent3` 的父容器：“老大，你的吸顶头还没完全折叠，这 `50px` 你先吃掉多少？”
2. **父扣账、子吃剩（`onNestedScroll`）**：父容器如果吃掉了 `30px` 用来折叠头部（写入 `consumed[1] = 30`），子列表就拿剩下的 `20px` 自己无缝滚动！如果子滑到顶还有多余下拉距离，还能二次反馈给父做下拉刷新或阻尼回弹。
- **工程省力诀窍**：日常业务优先直接用官方基于此协议封好的 **`CoordinatorLayout` + `AppBarLayout` + `CollapsingToolbarLayout`**，只有定制特殊手势联动时再亲自实现 `NestedScrollingParent3`。
- **新手踩坑点**：自定义父容器实现嵌套滑动时忘了把 `NestedScrollingParentHelper` 挂进 `onNestedScrollAccepted / onStopNestedScroll`，导致 `nestedScrollAxes` 状态错乱。

### 第 57 课 `【核心必学】` 多指触控（缩放/平移双指捏合）与 `ACTION_POINTER_DOWN/UP`
做图片浏览器双指捏合放大、画板双指平移时，几乎所有人第一次都会撞见一个诡异 Bug：“第一根手指按住拖动好好的，放上第二根手指再抬起第一根手指，图片瞬间像瞬移一样猛飞出屏幕！”根源在于没分清 **`pointerIndex`（临时座位号，会随时重排）** 和 **`pointerId`（身份证号，抬起前永久不变）**。

**多指追踪防瞬移铁律**：
- 必须用 **`event.actionMasked`**（而非老旧 `event.action`）区分 **`ACTION_POINTER_DOWN`**（非第一根手指按下）与 **`ACTION_POINTER_UP`**（非最后一根手指抬起）；
- 全程记录当前主控手指的 **`activePointerId = event.getPointerId(0)`**，每次读坐标先通过 `val idx = event.findPointerIndex(activePointerId)` 反查当前索引；当主控手指抬起时，立刻把接力棒交接给另一根还在屏幕上的手指并重置 `lastX/lastY` 防止坐标跳变。
- **省力王牌**：双指缩放图片直接接入系统内置的 **`ScaleGestureDetector`**（顺手拿到精准缩放中心点 `focusX / focusY` 和缩放比 `scaleFactor`），省掉 80 行踩坑代码。
- **新手踩坑点**：在多指场景下使用 `event.action` 判断，由于高 8 位混入了手指索引，导致 `ACTION_POINTER_DOWN` 根本进不去 `when` 分支。

## 阶段十：动画、硬件加速与渲染性能（第 58–60 课）

### 第 58 课 `【核心必学】` 属性动画 `ValueAnimator` / `ObjectAnimator` 与插值器
静态圆环只是“死图”，接上属性动画引擎才算装了发条。

**`ValueAnimator`** 按插值器（如 `DecelerateInterpolator`、`OvershootInterpolator`）持续吐出平滑过渡值，回调里更新字段并 `invalidate()` 即可动起来。

**防泄漏保命标准闭环**：
```kotlin
private var animator: ValueAnimator? = null

fun animateProgressTo(target: Float) {
    animator?.cancel() // 启动新动画前先停掉旧的，防两套动画互相拉扯抖动！
    animator = ValueAnimator.ofFloat(progress, target).apply {
        duration = 600L
        interpolator = FastOutSlowInInterpolator()
        addUpdateListener {
            progress = it.animatedValue as Float // 内部自动触发 invalidate()
        }
        start()
    }
}

override fun onDetachedFromWindow() {
    super.onDetachedFromWindow()
    animator?.cancel() // ⚡ 保命铁律：页面销毁或列表移出屏幕必须停掉无限/进行中动画！
}
```
- **新手踩坑点**：① 给加载菊花开了 `repeatCount = ValueAnimator.INFINITE` 无限循环动画，却忘了在 `onDetachedFromWindow()` 里 `cancel()`——用户早已关闭页面，但 `Animator` 死死持有内部类监听器与 View 引用，既造成**整个 Activity 内存泄漏**又在后台默默狂耗电！② 在 `ObjectAnimator.ofFloat(view, "myProgress", ...)` 里开了 R8/ProGuard 代码混淆，忘记给对应的 `setMyProgress` 加 `@Keep` 注解，导致线上 Release 包反射找不到 setter 动画彻底失效。

### 第 59 课 `【核心必学】` `SurfaceView` vs `TextureView` vs 普通 `View` 怎么选？
95% 的日常 UI、仪表盘、手势签名板老老实实用普通 **`View` 或 Compose** 即可。但当你接到“实时 60fps 示波器、满屏弹幕游戏、视频播放器、相机预览”这类每秒重绘整屏的高负载任务时，在主线程里用普通 `View` 硬画会把按钮点击都卡死！这时就该请出两位特种兵：

| 对比维度 | 普通 `View` | `SurfaceView` | `TextureView` |
| :--- | :--- | :--- | :--- |
| **绘制线程** | 仅限主线程 | **支持独立后台子线程双缓冲绘制！** | 支持后台线程（底层走 SurfaceTexture） |
| **性能与内存** | 常规 | **最省内存、低延迟（独立硬件图层）** | 略高于 SurfaceView（需 GPU 纹理拷贝） |
| **动画/圆角/裁剪** | 完美支持 | 传统层级特殊（易出现滑动黑边，API 24+ 有改善） | **像普通 View 一样完美支持旋转、透明、圆角与列表滚动！** |

- **一句话选型铁律**：全屏固定机位游戏/示波器/高帧视频选 **`SurfaceView`**（极致流畅省电）；需要塞进 `RecyclerView` 跟着滚动或做圆角透明缩放动画的视频/预览选 **`TextureView`**。
- **新手踩坑点**：在 `SurfaceView` 后台绘制线程里死循环 `while (running)` 画画，结果页面退后台 `surfaceDestroyed()` 时没加锁安全停掉线程，导致调用 `lockCanvas()` 直接闪退。

### 第 60 课 `【核心必学】` 渲染性能排查与无障碍 `AccessibilityNodeProvider`
“我感觉我的自定义 View 挺流畅啊”——别靠自己旗舰机肉眼感觉！放进中低端机一滑，帧率掉成狗。老手交付自定义控件前，必做两项专业体检：**渲染性能体检**与**无障碍体检**！

**真机 3 步性能体检**：
1. 打开手机开发者选项里的 **“调试 GPU 过度绘制（Debug GPU Overdraw）”**：屏幕会自动按同一像素被重复涂刷的次数染色（原色/蓝 1x/绿 2x 优秀，淡红 3x 警戒，**深红 4x+ 必须立即优化！**）——删掉自定义容器里多余的 `background`，多图层重叠卡片用 `canvas.clipRect()` 跳过被完全遮挡的不可见部分。
2. 打开 **“GPU 渲染模式分析 → 在屏幕上显示为条形图”**：盯紧那条绿色 16.6ms（60Hz）水平基准线，任何冲破绿线的柱子立刻用 Android Studio **Profiler / Perfetto** 定位卡在哪一行！
3. **无障碍合规**：单纯自定义按钮别忘了补 `contentDescription` 与最小 `48×48dp` 触控热区；若一个自定义 `View` 内部纯用 Canvas 画出了多个可独立点击的区域（如日历网格），重写 **`ExploreByTouchHelper`（`AccessibilityNodeProvider`）** 让 TalkBack 读屏框能精准跳到每一个虚拟子格子上。
- **新手踩坑点**：在 XML 根布局写了 `background="#FFFFFF"`，内层容器又写了一遍 `background="#FFFFFF"`，自定义 View 自己又 `drawColor(WHITE)`，白白把同一块屏幕涂了 3 层深红过度绘制。

## 阶段十一：现代 Jetpack Compose 自定义布局与 Canvas 绘制（第 61–64 课）

### 第 61 课 `【核心必学】` Compose `Layout` 自定义容器（自带“只测量一次”铁律！）
传统 View 里 `LinearLayout(weight)` 或 `RelativeLayout` 嵌套深了会触发“二次测量指数爆炸”（嵌套 6 层测 `2⁶ = 64` 次）。

**Jetpack Compose** 立下铁律：**每个子项单次布局最多只能 `measure()` 一次**，违者直接抛异常！而且自定义容器不用写 3 个构造器和 `LayoutParams`，15 行 Kotlin 搞定：

```kotlin
@Composable
fun SimpleColumn(modifier: Modifier = Modifier, content: @Composable () -> Unit) {
    Layout(content = content, modifier = modifier) { measurables, constraints ->
        // 1. 测量阶段：每个 measurable 严格只调用一次 measure()！
        val placeables = measurables.map { it.measure(constraints.copy(minHeight = 0)) }
        val h = placeables.sumOf { it.height }
        val w = placeables.maxOfOrNull { it.width } ?: 0
        // 2. 摆放阶段：用 placeRelative 自动完美支持 RTL（阿拉伯语等从右到左镜像）！
        layout(w.coerceIn(constraints.minWidth, constraints.maxWidth),
               h.coerceIn(constraints.minHeight, constraints.maxHeight)) {
            var y = 0
            placeables.forEach { it.placeRelative(0, y); y += it.height }
        }
    }
}
```
- **提前窥探子尺寸**：如果容器真的需要先知道子项的大概理想宽高再决定布局，别二次 `measure()`，用 Compose 专用的轻量查询接口 **`IntrinsicSize`（`minIntrinsicWidth / maxIntrinsicHeight`）**。
- **新手踩坑点**：直接拿父容器传来的 `constraints` 原封不动去测子项，没写 `.copy(minWidth = 0, minHeight = 0)`，结果外层如果给的是固定尺寸紧约束，里面的小标签会被强行撑成和父容器一样大。

### 第 62 课 `【核心必学】` Compose `Canvas` + `drawWithCache`（别每帧重建 `Path/Brush`）
Compose 里自绘图形非常清爽：没有繁琐继承、没有 `attrs.xml`，自带 `dp.toPx()` 和状态驱动重绘。

简单图形用 **`Canvas(modifier)`**；复杂路径与渐变请搭配 **`Modifier.drawWithCache`**——它像 `onSizeChanged()`，**只在尺寸或依赖变化时重建 `Path / Brush`，动画每帧零分配复用！**

```kotlin
@Composable
fun RingProgress(progress: Float, modifier: Modifier = Modifier.size(120.dp)) {
    Spacer(modifier.drawWithCache {
        val stroke = Stroke(width = 12.dp.toPx(), cap = StrokeCap.Round)
        val sweepBrush = Brush.sweepGradient(listOf(Color(0xFF22C55E), Color(0xFF06B6D4)))
        onDrawBehind { // 真正每帧执行，只读上面缓存好的 stroke 与 sweepBrush！
            drawArc(Color.LightGray, 0f, 360f, false, style = stroke)
            drawArc(sweepBrush, -90f, 360f * progress.coerceIn(0f, 1f), false, style = stroke)
        }
    })
}
```
- **直接写文字**：在 Compose `Canvas` 里画字别再去拿底层 `nativeCanvas` 硬凑了，官方已提供原生 **`rememberTextMeasurer()` + `drawText(textMeasurer, ...)`**，天然继承 Compose 字体与排版样式。
- **新手踩坑点**：① 在 `Canvas { ... }` 里面读取一个高频动画 `State` 时，把动画值直接当参数传进了外层 `@Composable` 函数，导致每次数值变化触发整个函数**重组（Recomposition）**——正确做法是传 Lambda `progressProvider: () -> Float`，只在最内层绘制阶段读取，彻底跳过重组和布局阶段，帧率飙满。

### 第 63 课 `【核心必学】` Compose `pointerInput` 手势协程与 `SubcomposeLayout`
传统 View 写拖拽或双击要散落在 `DOWN / MOVE / UP / CANCEL` 四个分支里维护一堆标志位。

Compose 把手势改造成了线性协程 **`Modifier.pointerInput`**：按顺序“等按下 → 监听移动并消费 → 等抬起”，可读性大幅提升！

**简洁手写拖拽/签名板手势模板**：
```kotlin
Modifier.pointerInput(Unit) {
    detectDragGestures(
        onDragStart = { offset -> /* 落笔起点 */ },
        onDrag = { change, dragAmount ->
            change.consume() // 明确声明已消费，防止外层可滚容器抢事件！
            /* 累加轨迹点 */
        },
        onDragEnd = { /* 抬笔 */ },
        onDragCancel = { /* 被系统打断复位 */ }
    )
}
```
- **何时才动用 `SubcomposeLayout`**：普通自定义布局一律用 `Layout`（性能最好）；只有当你**必须先测出父容器实际可用尺寸后，才能决定到底要组合（创建）哪些子项**时（典型案例：`LazyColumn` 按视口高度动态加载子项、或顶栏空间不够时把多余按钮折叠进“更多”菜单），才使用高开销的 `SubcomposeLayout`。
- **新手踩坑点**：`pointerInput(Unit)` 的 key 传死成 `Unit`，却在闭包里面捕获了会变化的普通外部状态参数，结果闭包里一直读到的是第一次渲染时的陈旧旧值——要么把该状态传作 `pointerInput(stateKey)` 的 key，要么用 `rememberUpdatedState` 包装。

### 第 64 课 `【核心必学】` 毕业实战：分别用旧 View 和 Compose 实现可交互圆环仪表盘 + 签名板
大厂 Android 面试最看重“双栈通吃”——老项目里一堆 View 体系代码你能修能写，新模块里 Jetpack Compose 自定义绘制与手势你能优雅落地！亲手完成这套双栈对照毕业项目，把 25 课全部知识点一次炼成肌肉记忆：

**双栈毕业作品 6 项硬核验收清单**：
1. **传统 View 版圆环仪表盘**：继承 `View`，用 `attrs.xml` 暴露颜色/线宽，`onMeasure` 用 `resolveSize` 完美支持 `wrap_content` 与 `padding`，`onSizeChanged` 预分配 `RectF` 与 `SweepGradient`，`FontMetrics` 精确基线居中画数值，`onDetachedFromWindow` 安全取消 `ValueAnimator`，`onDraw` 零对象分配；
2. **传统 View 版手写签名板**：放进外层竖向 `ScrollView` 中，落笔签字时用内部拦截法 `requestDisallowInterceptTouchEvent(true)` 丝滑不抢滑，`ACTION_CANCEL` 正确收尾；
3. **Compose 版圆环仪表盘 + 签名板**：用 `drawWithCache` 缓存画刷、`progressProvider: () -> Float` Lambda 延迟读取跳过重组、`pointerInput + detectDragGestures` 捕获签名轨迹并 `consume()` 防冲突；
4. **终极体检**：打开 Android Studio **Layout Inspector** 验证真实边界与层级，打开 **Debug GPU Overdraw** 确认无大面积深红，在横竖屏旋转与系统大字体下全程稳稳 60/120fps！
- **新手踩坑点**：做签名板时每来一个 `MOVE` 点就用 `lineTo` 画折线，快速甩笔签字全是难看的尖角锯齿——用相邻两点的中点做 **`quadTo` 二阶贝塞尔曲线平滑插值**，立刻写出书法级丝滑笔迹。


#### Lv1｜零基础最小版：先让圆环和签名响应起来

**做什么**：拖动画布时签名线与圆环同步刷新，证明手势采集、状态更新和画布绘制三条链路都已接通。

最低基线：Android Studio 当前稳定版、Kotlin 2.0+、Jetpack Compose BOM（以项目实际锁定的稳定版为准）。先建文件：

```powershell
python -c "from pathlib import Path; Path('gauge-sign-lab/src/main/java/demo').mkdir(parents=True, exist_ok=True)"
```

把下面完整代码放进 `GaugeSignature.kt`，先在 `@Preview` 或真机页面调用 `GaugeSignatureDemo()`：

```kotlin
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.gestures.detectDragGestures
import androidx.compose.foundation.layout.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.*
import androidx.compose.ui.graphics.*
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.unit.dp

@Composable
fun GaugeSignatureDemo() {
    val points = remember { mutableStateListOf<Offset>() }
    Column(Modifier.fillMaxWidth()) {
        Canvas(
            Modifier
                .fillMaxWidth()
                .height(180.dp)
                .pointerInput(Unit) {
                    detectDragGestures(
                        onDragStart = { points.clear(); points += it },
                        onDrag = { change, drag ->
                            change.consume() // 为什么：消费拖动，外层滚动容器才不会抢走签字手势
                            points += change.position
                        },
                    )
                },
        ) {
            val stroke = 16.dp.toPx()
            drawArc(
                color = Color(0xFFD8E2F0),
                startAngle = 135f,
                sweepAngle = 270f,
                useCenter = false,
                style = Stroke(stroke, cap = StrokeCap.Round),
            )
            drawArc(
                color = Color(0xFF246BFD),
                startAngle = 135f,
                sweepAngle = 270f * 0.72f, // 为什么：把示例进度集中在一处，后续可由业务状态替换
                useCenter = false,
                style = Stroke(stroke, cap = StrokeCap.Round),
            )
            if (points.size > 1) {
                val path = Path().apply {
                    moveTo(points[0].x, points[0].y)
                    for (index in 1 until points.size) {
                        val mid = (points[index - 1] + points[index]) / 2f // 为什么：用中点二次曲线消掉高速落笔产生的尖角
                        quadraticBezierTo(points[index - 1].x, points[index - 1].y, mid.x, mid.y)
                    }
                    lineTo(points.last().x, points.last().y)
                }
                drawPath(path, Color(0xFF122033), style = Stroke(5.dp.toPx(), cap = StrokeCap.Round))
            }
        }
    }
}
```

在支持 Compose Preview 的 Android Studio 版本里打开预览，或在真机可调试包中把 `GaugeSignatureDemo()` 放进 `setContent`。**预期输出**：蓝色进度停在 `72%` 位置；从画布左侧拖到右侧，黑色签名字迹连续跟随；外侧列表可以正常滚动，落笔期间不会被抢事件。

**真实报错与修法**：若导出预览位图时尺寸仍为 0，会看到 `java.lang.IllegalArgumentException: width and height must be > 0`。原因是在 `onSizeChanged` 前就按 `measuredWidth` 创建 `Bitmap`；修法是在导出函数第一行写 `if (width <= 0 || height <= 0) error("等待布局完成")`，且只在 `sizeChanged` 后触发导出。

#### Lv2｜进阶升级：双栈分层目录与自定义 View 复刻

```text
android-dual-stack/
├── app/src/main/java/demo/gauge/        # Compose 入口与状态适配
├── feature-gauge/src/main/java/gauge/   # 圆环 View、尺寸与动画生命周期
├── feature-sign/src/main/java/sign/     # 签名手势、轨迹平滑与导出
├── core-ui/src/main/java/theme/         # 颜色、尺寸与设计令牌
└── core-test/src/test/java/contract/    # View 与 Compose 状态等价测试
```

| 层 | 只负责 | 不应负责 |
|---|---|---|
| `feature-gauge` | 测量、绘制、动画取消 | 业务网络请求 |
| `feature-sign` | 触控拦截、轨迹、裁剪 | 页面路由 |
| `core-ui` | 设计令牌与主题 | 持有页面状态 |

下面的 `GaugeView.kt` 保留本节要求的旧 View 硬技能，重点在 `onSizeChanged` 预分配和离窗取消：

```kotlin
class GaugeView(context: Context, attrs: AttributeSet? = null) : View(context, attrs) {
    private val arc = RectF()
    private val paint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeCap = Paint.Cap.ROUND
        strokeWidth = resources.displayMetrics.density * 14f
    }
    private val animator = ValueAnimator.ofFloat(0f, 0.72f)
    var progress = 0f
        private set

    init {
        animator.duration = 600
        animator.addUpdateListener {
            progress = it.animatedValue as Float
            invalidate()
        }
        contentDescription = "完成度 72%"
    }

    override fun onSizeChanged(w: Int, h: Int, oldw: Int, oldh: Int) {
        val inset = paint.strokeWidth
        arc.set(inset, inset, w - inset, h - inset) // 为什么：只改尺寸时更新边界，onDraw 不再临时分配 RectF
    }

    override fun onDraw(canvas: Canvas) {
        canvas.drawArc(arc, 135f, 270f, false, paint.apply { color = 0xFFD8E2F0.toInt() })
        canvas.drawArc(arc, 135f, 270f * progress, false, paint.apply { color = 0xFF246BFD.toInt() })
    }

    override fun onAttachedToWindow() {
        super.onAttachedToWindow()
        animator.start()
    }

    override fun onDetachedFromWindow() {
        animator.cancel() // 为什么：离窗即取消动画，避免保留 Activity/View 引用
        super.onDetachedFromWindow()
    }
}
```

分层验收：View 与 Compose 对同一 `Float` 输入应得到相同扇区角度；旋转屏幕后进度与签名点仍由可保存状态恢复；把 `feature-gauge` 移除后 `feature-sign` 仍能独立编译。

#### Lv3｜准上线加固清单

- 状态与敏感输入隔离：签名位图只在内存短期持有，导出文件写入应用私有目录；日志不打印用户轨迹或字段内容。
- 生命周期与取消：`animator.cancel()`、`pointerInput` 随组合销毁、导出任务在页面退出后不可回调已销毁 View。
- 性能门禁：`onDraw` 零 `Paint/RectF/Path` 分配；基线机连续拖动 30 秒，掉帧率与内存峰值纳入发布报告。
- 可访问性与适配：提供 `contentDescription`、字重可缩放、深浅主题、横竖屏和 200% 字体截图；触控目标不小于 48dp。
- 安全边界：不记录签名字迹到日志，不以“截屏”代替用户授权导出；文件分享前重设私有 URI 权限和过期时间。
- 交付与回滚：CI 执行 lint、单元测试与基准测试；发布记录版本号、映射文件和回退到上一 AAB 的步骤。

**验收标准**：① 真机上快速连续签字 100 次无手势抢占、无崩溃，离页后无动画泄漏；② 自定义 View 与 Compose 两套实现在相同输入下的百分比误差小于 0.01。

简历量化表述：用 2 套 UI 实现可交互仪表盘/签名组件，将 onDraw 临时对象分配降为 0，并覆盖旋转、大字和生命周期回归场景。

## 阶段十二：高频业务、安全与大厂架构进阶（第 65–72 课）

> **为什么专门补这 8 课？** 学完基础组件、Compose 和自定义 View 后，进入真实商业 App 与中高级面试时，高频考题和线上翻车几乎都集中在：**任务栈启动模式、后台省电合规、WebView 容器、相机音视频、折叠屏/小组件/系统入口、推送与多模块架构、生物识别/Keystore 防篡改，以及国际化与 KMP 演进**。

### 第 65 课 `【核心必学】` Activity 启动模式（`LaunchMode`）与任务栈深度专题
> **大白话类比**：把手机屏幕想象成一叠扑克牌（**Task 任务栈**），按返回键就是抽走最上面那张。如果不懂启动模式，点通知跳首页、微信支付回调跳订单页、重复点按钮时，用户按 5 次返回键还退不出去，甚至出现“两个登录页叠在一起”的灵异 Bug！

| 启动模式 | 入栈行为 | 典型适用场景 | 经典坑点 |
| --- | --- | --- | --- |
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

### 第 66 课 `【核心必学】` `PendingIntent`、`AlarmManager`、`JobScheduler` 与 `Doze` 省电适配
> **核心变化**：Android 6.0 引入 **Doze（低电耗模式）** 与 **App Standby（应用待机）**，手机息屏静置几分钟就会冻结网络、延迟普通闹钟和后台任务；盲目做“双进程保活 / 无声音乐保活”不仅耗电被杀，还会被 Google Play 与国内商店直接下架！

| 调度工具 | 核心特点 | 推荐业务场景 | 关键权限 / 版本红线 |
| --- | --- | --- | --- |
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

- **安全红线**：能用 **`FLAG_IMMUTABLE`** 就绝不用 `FLAG_MUTABLE`——可变 `PendingIntent` 搭配隐式 `Intent` 可能被第三方 App 劫持篡改目标组件与参数（PendingIntent 劫持漏洞）。只有通知快捷回复（`RemoteInput`）、聊天气泡等少数场景才需要 `FLAG_MUTABLE` 且必须用显式 `Intent`。

### 第 67 课 `【核心必学】` `WebView` 混合容器与 JS 桥接安全
90% 的商业 App 都要内嵌 H5（活动页、帮助中心、协议页、小程序容器）。`WebView` 是**最容易出安全漏洞和内存泄漏的组件之一**，上线前必过以下清单：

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

### 第 68 课 `【核心必学】` 相机与音视频：`CameraX`、`Media3 / ExoPlayer` 与画中画（`PiP`）
老式 `Camera1/Camera2` 状态机极其繁琐、机型碎片化严重，官方已统一主推 **`CameraX`**（自动兼容大部分厂商机型并绑定 `LifecycleOwner`）；音视频播放已统一收归 **`Jetpack Media3`（内置 `ExoPlayer` + `MediaSession`）**。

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

### 第 69 课 `【进阶精通】` 系统入口与自适应大屏：`SplashScreen`、`App Links`、`Shortcuts`、`Glance` 与折叠屏
- **现代冷启动闪屏（`SplashScreen` API）**：Android 12+ 强制接管系统冷启动画面；**别再手写一个 `SplashActivity` `Handler.postDelayed(2000)` 白白拖慢 2 秒！** 引入 `androidx.core:core-splashscreen`，在 `MainActivity.onCreate()` 调 `installSplashScreen()`，配合 `setKeepOnScreenCondition { isLoading }` 仅在必要数据就绪瞬间放行。
- **App Links（防劫持深链）**：普通 `https://` Intent Filter 会弹出“用哪个 App 打开”选择框且可能被仿冒 App 抢占；在自己域名部署 `/.well-known/assetlinks.json` 声明包名与签名 SHA-256 指纹，并在 Manifest 配 `android:autoVerify="true"`，用户点链接直接秒开你的 App。
- **桌面小组件（`Jetpack Glance`）与快捷方式（`App Shortcuts`）**：`Glance` 允许用类似 Compose 的声明式语法写桌面 Widget（底层自动转 `RemoteViews`）；长按图标快捷菜单（如“扫一扫 / 记一笔”）用 `res/xml/shortcuts.xml` 静态配置，10 行代码显著提升高频复访。
- **折叠屏与平板自适应（`WindowSizeClass`）**：别再用 `if (isTablet)` 写死！改用 **`currentWindowAdaptiveInfo().windowSizeClass`** 按宽度断点动态切换布局：

| 宽度级别 | 典型设备 | 推荐导航与布局骨架 |
| --- | --- | --- |
| **`Compact` (< 600dp)** | 手机竖屏 | 底部 `NavigationBar` + 单列列表跳详情 |
| **`Medium` (600–840dp)** | 小平板 / 折叠屏展开竖屏 | 侧边 `NavigationRail` + 紧凑双栏 |
| **`Expanded` (> 840dp)** | 大平板 / 横屏桌面窗口 | `NavigationDrawer` + `ListDetailPaneScaffold` 主从分栏 |

### 第 70 课 `【进阶精通】` 推送架构（`FCM` / 厂商通道）、实时 `WebSocket` 与多模块工程化
- **国内 vs 海外推送真相**：海外一律 **`FCM`（Firebase Cloud Messaging）**；国内手机没有 GMS 服务，且系统会杀后台，想要高到达率必须**抽象统一推送接口 `PushGateway`**，按设备品牌路由接入华为/小米/OPPO/vivo/荣耀系统级厂商通道，并把通知点击统一映射成规范化 **Deep Link**（注意：仅在用户同意隐私协议后初始化推送 SDK）。
- **App 内实时双向通信**：聊天、协同、订单实时状态别自己瞎写长轮询——用 `OkHttp WebSocket` 配合指数退避重连 + 心跳 + `StateFlow`（完整协议帧、安全红线与服务端集群见 [《WebSocket 实时双向通信》](../websocket-realtime-course/WebSocket实时双向通信_RFC6455到高并发集群精通教程.html)）。
- **大厂多模块架构 & Version Catalog（`libs.versions.toml`）**：项目超过 20 个页面后，把所有代码塞进单一 `:app` 模块会导致改一行文案全量编译 3 分钟！标准分层：
  - `:app`（仅壳子、导航图组装、Application 初始化、签名）
  - `:feature:*`（按业务拆分：`:feature:home`、`:feature:order`——**feature 之间禁止互相直接依赖！**）
  - `:core:*`（`:core:ui` 设计系统、`:core:network`、`:core:database`、`:core:model`）
  - 统一用 **`gradle/libs.versions.toml`** 收口所有依赖版本，用 **`buildTypes`（`debug`/`release`）× `productFlavors`（`dev`/`prod` 或渠道）** 组合出完整 `Build Variant`。

### 第 71 课 `【进阶精通】` 生物识别（`BiometricPrompt`）、`Android Keystore` 与防篡改
- **生物识别正确姿势**：不要仅依赖 `if (authSucceeded) unlockApp()`；高安全场景（支付确认、查看私钥）必须把 **`BiometricPrompt.CryptoObject`** 绑定 **`Android Keystore`** 里生成的硬件级密钥（`setUserAuthenticationRequired(true)`），这样即使攻击者用 Frida Hook 了 UI 回调返回“验证成功”，没有真实指纹/面容解锁 Keystore 也拿不到解密密钥！
- **高安全本地密钥存储**：令牌/敏感配置用 `Keystore` 主密钥加密后再存 `DataStore`（注意早期 `EncryptedSharedPreferences` 已被 Jetpack Security 标记弃用，新项目优先直接基于 `Keystore` + `Tink` / `DataStore`）。
- **网络安全与防篡改进阶**：
  - **证书固定（Certificate Pinning）**：在 `network_security_config.xml` 中为关键域名配置 `<pin-set>`（务必同时配**备用公钥指纹 + 过期时间**，否则证书轮换当天全站断网）；
  - **应用完整性校验**：Google Play 生态接入 **`Play Integrity API`**（在**服务端**校验令牌判断设备是否被篡改/模拟器/盗版包！客户端本地判断 `isRooted()` 只能做辅助风控，绝不能作为唯一安全门禁）。

### 第 72 课 `【求职考证】` 国际化 `i18n` / `RTL`、动态下发、`KMP` 与高频面试 10 连问
- **出海必备 `i18n` 与 `RTL`**：① 所有用户可见文本抽进 `res/values/strings.xml` + `values-zh-rCN/`、`values-en/`，严禁硬编码中文拼接（用占位符 `%1$s` 适配不同语序，用 `<plurals>` 处理英文单复数）；② 布局属性统一用 **`start / end`** 替代 `left / right`，在 Manifest 配 `android:supportsRtl="true"`，即可自动镜像适配阿拉伯语等从右到左语言。
- **动态特性下发与端内更新**：大型海外 App 可用 **Play Feature Delivery** 把低频重型模块（AR/大辞典）按需下载；通过 **Play In-App Update** 提示版本升级（支持后台静默更新与强更）。
- **跨平台新趋势：`KMP` / `Compose Multiplatform`**：把业务逻辑层（`Repository` / 网络 `Ktor` / `SQLDelight` 或 `Room KMP` / `ViewModel`）用 Kotlin 写一次同时编进 Android（原生）和 iOS（原生 Framework），UI 可选双端原生或 Compose Multiplatform 共享；对比学习见 [《Kotlin 零基础到求职》](../kotlin-zero-to-job/Kotlin_零基础到精通与跨平台实战教程.html)。

#### 中高级 Android 高频面试 10 连问（自检提纲）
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

## 阶段十三：架构深水区、现代新特性与工业级交付（第 73–80 课）

> **从“能写业务”跨入“资深 / 架构级 Android 工程师”的最后一公里**：本阶段集中补齐 2025–2026 企业项目最容易踩炸的协程并发、OkHttp 无感续期、Room 进阶与备份隔离、Compose 稳定性与共享元素转场、`MVI` + `Navigation 3`、`Passkey` / 定位 / 传感器 / NFC、Android 15/16 `16 KB` 页对齐与线上 Vitals 灰度治理。

### 第 73 课 `【核心必学】` 协程与 Flow 深水区：`SupervisorJob`、`WhileSubscribed`、`Mutex` 与取消铁律
- **头号隐形炸弹——`CancellationException` 绝不能被吞掉！**
  很多人喜欢写 `try { api.call() } catch (e: Exception) { showError() }`，结果用户快速退出页面触发协程取消时，**取消异常也被你当成“网络错误”吞了**，导致协程停不下来、页面已销毁还在更新状态！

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
  - **`Mutex` / `Semaphore`**：`Mutex.withLock` 防并发重复下单/刷新 Token；`Semaphore(3)` 限制同时最多 3 个文件下载。
  - **`callbackFlow`**：把定位/蓝牙/传感器等老回调 API 优雅转成冷流，**必配 `awaitClose { unregister() }`** 防泄漏；CPU 密集循环里定期调 `ensureActive()` 响应取消。

### 第 74 课 `【核心必学】` OkHttp 工业级实战：`Authenticator` 并发刷新 Token、`Multipart` 与缓存
#### 核心内容

**一句话：Authenticator 并发刷新 Token、Multipart 与缓存。**

App 上线后最经典的故障之一：**Access Token 过期瞬间，首页同时发了 5 个请求，5 个全部 401 → 同时并发调 5 次 `/refresh-token` → 服务端把刷新令牌轮换作废 → 用户被无故踢下线！**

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
#### 核查与边界

- **拦截器分工**：`addInterceptor`（应用层：统一加 Header/Log/重试）vs `addNetworkInterceptor`（网络层：能看到重定向和真实压缩传输字节）；**正式版务必关闭 `HttpLoggingInterceptor.Level.BODY`**, 防止密码、Token 和用户隐私刷爆 Logcat。
### 第 75 课 `【核心必学】` Room 进阶：`@Relation`、`@TypeConverter`、`FTS`、`AutoMigration` 与备份隔离
- **复杂建模三件套**：
  - **`@TypeConverter`**：把 `Instant` / 枚举等转成 `Long`/`String`（注意**别拿 `Double/Float` 存金额！**金额一律用 `Long` 存“分”）；
  - **`@Embedded` + `@Relation`**：用 `@Transaction` 原子查出“订单 + 订单明细列表”一对多结构，避免 N+1 循环查库；
  - **`@Fts4` 全文搜索**：几十万条本地笔记/聊天记录做关键词检索，别再 `WHERE content LIKE '%词%'` 全表扫描卡死——建立 `FTS` 虚拟表查询速度快几个数量级。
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

### 第 76 课 `【进阶精通】` Compose 深度原理：`Strong Skipping`、稳定性报告与高级动效
- **为什么同样代码有的列表丝滑 120fps，有的卡成 PPT？**
  - **稳定性机制**：Compose 编译器把参数分为稳定（基本类型、`String`、`@Immutable`、不可变集合 `kotlinx.collections.immutable`）和不稳定（普通 `List`、`var` 数据类）。启用 **`Strong Skipping Mode`** 后，即使含不稳定参数也可按实例引用相等跳过重组，但若每次父组件都新建 `listOf(...)` 或非记忆化 Lambda，仍会反复触发子项重算。
  - **科学排查**：打开 `composeCompiler { reportsDestination = ... }` 导出 **Compose Compiler Metrics**，一眼找出所有 `restartable skippable` 失败的 Composable。
- **高级布局与交互动效组件**：
  - **`SharedTransitionLayout` + `LookaheadScope`**：两行代码做出列表卡片飞进详情页的丝滑**共享元素转场**；
  - **`HorizontalPager` / `ModalBottomSheet`**：原生手势跟手轮播与底部抽屉（别再手搓嵌套 `Dialog` 模拟底部弹窗）；
  - **`NestedScrollConnection`**：实现顶部折叠搜索栏、下拉联动吸顶动画；
  - **`CompositionLocal`**：只用于主题色、字体、密度等横切全局依赖——**绝不要拿 `CompositionLocal` 偷渡 `ViewModel` 或业务状态**（会把依赖关系藏进黑盒，彻底毁掉可测性）；
  - **`snapshotFlow` / `produceState` / `movableContentOf`**：把 `LazyListState` 转成 Flow 做埋点防抖、异步加载独立状态、跨容器无损搬运视频播放器等重状态组件。

### 第 77 课 `【进阶精通】` 现代架构 `MVI`、`Navigation 3` 与前后台全局感知
- **`MVI` vs `MVVM` 怎么选？**
  - 简单表单页 `MVVM`（`UiState` + 若干方法）最清爽；
  - 强状态互斥、多步向导、复杂交易页推荐 **`MVI`**：单一不可变 `State` + 显式 `Intent/Action` 输入 + 唯一 `Effect`（一次性 Toast / 跳转，用 `Channel` 而非易重放的 `SharedFlow` 发出，避免转屏弹两次）。
- **`Navigation 3`（2026 状态驱动返回栈新范式）**：
  - 区别于老版把返回栈黑盒关在 `NavController` 里，`Navigation 3` 把返回栈交还给你自己持有（`rememberNavBackStack()` / `SnapshotStateList<NavKey>`），配合 `@Serializable` 强类型路由键、`NavDisplay` + `entryProvider`，天然兼容自适应分栏与 Compose Multiplatform。
- **全局前后台感知**：用 **`ProcessLifecycleOwner.get().lifecycle`** 监听整个 App 切前台/退后台（比如退后台超 5 分钟重新弹指纹锁、停止高频轮询心跳），**绝不要用 `Activity.onStop()` 误判整个 App 退后台**（页面跳页面也会触发）。

### 第 78 课 `【进阶精通】` 系统生态与硬件：`Credential Manager / Passkey`、定位、传感器与 `NFC`
- **`Credential Manager` + `Passkey`（通行密钥）**：现代 Android 统一登录入口，同时承接密码管理器自动填充、Google 登录与基于公钥密码的免密 Passkey（彻底告别易钓鱼的明文短信/弱口令）。
- **定位与地理围栏（`FusedLocationProvider` + `Geofence`）**：
  - 先区分 **`ACCESS_COARSE_LOCATION`（模糊）** 与 **`ACCESS_FINE_LOCATION`（精确）**；
  - **Android 11+ 合规红线**：需要后台定位（`ACCESS_BACKGROUND_LOCATION`）时**必须先申请前台定位成功，再单独引导用户去设置页开“始终允许”**，且 Google Play 需拍视频证明核心业务必须用到后台定位，否则 100% 拒审！
- **传感器 / `NFC` / 系统分享 / 动态取色**：
  - `SensorManager`（加速度/陀螺仪/光感）务必在 `onPause()` 反注册，否则后台狂耗电；
  - `NFC` 读卡注意前台调度 `enableForegroundDispatch`，仅在需要时启用；
  - 调系统分享面板用 `Intent.createChooser(Intent(Intent.ACTION_SEND), ...)`，附带文件务必走 `FileProvider`（第 10 课）；
  - **剪贴板（`Clipboard`）**：Android 13+ 复制敏感信息记得给 `ClipDescription.EXTRA_IS_SENSITIVE = true`，系统会自动遮罩防旁人窥视；
  - **Material You 动态取色（`Dynamic Color`）**：Android 12+ 可从壁纸自动提取主题色（`dynamicLightColorScheme`），品牌色强的 App 可保留自有设计系统。

### 第 79 课 `【进阶精通】` Android 15 / 16 关键适配：`16 KB` 页对齐、强制 `Edge-to-Edge` 与 `bundletool`
- **2025–2026 头号发版拦路虎：`16 KB` 内存页对齐（16 KB Page Size）**：
  - 传统 Android 用 `4 KB` 内存页，Android 15/16 新设备引入 `16 KB` 页提升性能；**只要你的 APK/AAB 里含有任何 `.so` 原生库（自己写的 NDK 或第三方 SDK，如音视频/数据库/加密库）且未按 16 KB ELF 对齐，在 16 KB 设备上直接启动崩溃，Google Play 也将拒绝更新！**
  - **排查三步**：① 升级 AGP 8.5.1+ / NDK r28+（默认 16 KB 对齐）；② 用 Android Studio **APK Analyzer** 或下方 `llvm-readelf` 命令检查对齐值 `>= 0x4000`；③ 升级第三方老旧 `.so` SDK，在 `16 KB` AVD 模拟器实测冷启动。

```bash
# 检查原生库 ELF LOAD 段对齐（输出 align 0x4000 或 0x10000 才达标；0x1000 会崩！）
llvm-readelf -l libnative.so | grep LOAD
```

- **强制 `Edge-to-Edge`（Android 15+）**：`targetSdk 35+` 默认启用全面屏沉浸绘制，状态栏与手势条透明覆盖内容——务必全页面配合 `enableEdgeToEdge()` 与 `WindowInsets.safeDrawing` / `Modifier.imePadding()`（防键盘遮挡输入框）。
- **`R8 Full Mode` 与 `bundletool` 验包**：开启 R8 Full Mode 压缩率更高但更严格（Gson/反射类更容易被优化掉属性，模板见附录 F）；上架 Google Play 前可用官方 **`bundletool build-apks --local-testing`** 在真机本地实测 AAB 拆包安装结果。

### 第 80 课 `【求职考证】` 质量门禁、线上 Vitals 治理、灰度放量与架构师 8 问
- **工程质量三道自动化门禁**：
  1. **静态检查**：`ktlint`/`Spotless`（统一格式）+ `Detekt`（复杂函数/坏味道）+ `Android Lint`；
  2. **UI 零回归截图测试**：用 **`Paparazzi`** 或 **`Roborazzi`** 在 JVM 上毫秒级给每个 Compose 组件拍快照对比像素 diff，改主题色/改字体时一眼抓出溢出与截断。
  3. **监控与灰度放量**：发布新版本**绝不要 100% 全量推！** 先用 **`Feature Flag`（远程开关）** 保护高风险新功能 + **Google Play Staged Rollout（1% → 5% → 20% → 100%）** 观察 **`Play Vitals`** 核心健康线：
     - 崩溃率（Crash Rate） `< 1.09%`；
     - ANR 率 `< 0.47%`；
     - 慢渲染帧（Slow Rendering > 16ms）与冻结帧（Frozen Frames > 700ms）；
     - 异常耗电与过度持有 `WakeLock`。

#### 资深 / 架构级 Android 面试 8 连问（自检提纲）
1. 为什么 `try { ... } catch (e: Exception)` 在协程里可能引发隐蔽 Bug？`SupervisorJob` 和普通 `Job` 有何差异？
2. `SharingStarted.WhileSubscribed(5_000)` 里的 `5_000` 毫秒到底解决了什么真实场景问题？
3. 首页并发 5 个请求同时遇到 401，用 OkHttp `Authenticator` 如何避免 5 次并发刷新 Token 把会话弄作废？
4. Room 批量写 1 万条为何必须用 `@Transaction`？全文搜索为什么不该用 `LIKE '%kw%'`？
5. Compose 的稳定性与 `Strong Skipping Mode` 是什么？为什么不要用 `CompositionLocal` 传递 `ViewModel`？
6. `android:allowBackup="true"` 有什么隐私风险？`ProcessLifecycleOwner` 与 `Activity.onStop()` 的区别？
7. 什么是 **Android 15/16 的 `16 KB` 内存页对齐**？如何排查第三方 `.so` 是否达标？
8. 如何设计一套从 PR 检查（`Detekt`/截图测试）→ 灰度放量 → `Play Vitals` 止损回滚的完整发版体系？

## 附录
### 附录 A Android 现代官方推荐技术栈对照表（2026）
| 模块 | 过时/传统方案 | 现代官方首选 |
| --- | --- | --- |
| 界面 UI | XML + `findViewById` | Jetpack Compose + Material 3 |
| 异步并发 | `AsyncTask`（Android 11 / API 30 起已废弃，改用 Kotlin 协程）/ RxJava 简单场景 | Kotlin 协程 + `Flow / StateFlow` |
| 轻量键值存储 | `SharedPreferences` | Jetpack `DataStore` |
| 本地数据库 | 手写 `SQLiteOpenHelper` | Jetpack `Room` |
| 后台任务 | 裸 `Service` 保活 | `WorkManager` |

### 附录 B ADB 真机调试常用 6 条命令
- `adb devices`：查已连接手机列表
- `adb logcat *:E`：只过滤 Error 级崩溃日志
- `adb install -r app-debug.apk`：覆盖安装测试包
- `adb reverse tcp:8000 tcp:8000`：让真机直接访问你电脑本地运行的后端接口。
- `adb shell pm clear com.your.pkg`：一键清空 App 本地缓存模拟首次安装
- `adb shell dumpsys activity top`：查看当前栈顶 Activity

### 附录 C Android 里 Kotlin 写法与 Java 写法逐项对照（同一功能两种写法）

> **一句话结论**：Android 官方从 2019 年起走 **Kotlin 优先（Kotlin-first）**，新项目模板、Jetpack Compose、协程、官方文档默认示例全部按 Kotlin 设计；**Java 依然能写、能跑、能和 Kotlin 混编在同一模块**，但同样的功能你得多写 2–3 倍样板代码，而且 **Jetpack Compose 只能由 Kotlin 编写**（它依赖 Kotlin 编译器插件，Java 编译器无法处理 `@Composable`）。下面把同一功能的两种写法摆在一起，你对着看就知道差别在哪、代价是什么。

#### 一、先看全局：20 个高频场景，两种写法差在哪

| 场景 | Kotlin 写法 | Java 写法 | 差别要点 |
| --- | --- | --- | --- |
| 声明变量 | `val a = 1` | `final int a = 1;` | Kotlin 只分可读 `val` / 可写 `var`，类型能推断就不写 |
| 可空类型 | `var s: String? = null` | `@Nullable String s = null;` | Kotlin 把「可能为空」写进类型，编译器强制你处理 |
| 安全调用 | `s?.length` | `if (s != null) s.length();` | 一个问号省掉一层 if |
| 提供默认值 | `s ?: "默认"` | `s != null ? s : "默认"` | 空合并运算符 `?:` |
| 断言非空 | `s!!` | 直接 `.length()`，崩了才知 | `!!` 是「我保证不为空」，崩了照样 NPE，别滥用 |
| 数据模型 | `data class User(val id: Long)` | 手写字段 + getter/setter + `equals` + `hashCode` + `toString` | 一行等于 Java 四十行 |
| 单例 | `object Db { }` | 双检锁 + `volatile` + 私有构造 | Kotlin 语言级单例，线程安全天然成立 |
| 静态常量 | `companion object { const val MAX = 9 }` | `static final int MAX = 9;` | 从 Java 侧访问同样是 `Foo.MAX` |
| 字符串拼接 | `"你好 $name"` | `"你好 " + name` | 模板字符串，少一堆加号 |
| 三元运算 | `val t = if (x > 0) "大" else "小"` | `String t = x > 0 ? "大" : "小";` | Kotlin 没有 `?:` 三元，`if` 本身就是表达式 |
| 分支选择 | `when (code) { 200 -> ok(); else -> fail() }` | `switch (code) { case 200: ...; break; }` | `when` 不写 `break`，还能返回值、匹配类型与区间 |
| 集合处理 | `list.filter { it.age > 18 }.map { it.name }` | `list.stream().filter(...).map(...).collect(...)` | Kotlin 标准库直接给 `filter/map/sortedBy/groupBy` |
| 区间循环 | `for (i in 0 until 10)` | `for (int i = 0; i < 10; i++)` | `until` 左闭右开，`..` 是闭区间 |
| 扩展函数 | `fun String.isPhone(): Boolean` | `public static boolean isPhone(String s)` 工具类 | 不改原类也能加方法，调用处更像「原生 API」 |
| 属性访问 | `tv.text = "x"` | `tv.setText("x");` | Kotlin 调用 Java 的 getter/setter 会自动变属性语法 |
| 点击事件 | `btn.setOnClickListener { doIt() }` | `btn.setOnClickListener(new View.OnClickListener() { ... });` | 函数式接口在 Kotlin 里能直接写 lambda |
| 后台任务 | `lifecycleScope.launch { ... }` | `new Thread(...).start()` + `runOnUiThread(...)` | Kotlin 用协程，生命周期结束自动取消 |
| 数据库查询 | `fun all(): Flow<List<User>>` | `List<User> all();` | Kotlin 侧能直接返回 `Flow` 做响应式刷新 |
| 注解处理 | `ksp("androidx.room:room-compiler:2.6.1")` | `annotationProcessor "..."` | Kotlin 代码要用 **KSP**（或老的 kapt）解析 Room / Hilt |
| Compose UI | `@Composable fun Hello() { Text("hi") }` | **写不了** | Compose 是 Kotlin 编译器插件，Java 无对应能力 |

#### 二、对照 1：一个 Activity 的骨架

同一个「显示一句话」的页面，Java 与 Kotlin 的骨架差别：

```java
// Java 版：MainActivity.java
public class MainActivity extends AppCompatActivity {   // 继承 = Kotlin 的 ":"
    private ActivityMainBinding binding;                  // ViewBinding 对象，找控件靠它

    @Override                                            // Kotlin 里是 override 关键字，不是注解
    protected void onCreate(Bundle savedInstanceState) { // 页面创建入口
        super.onCreate(savedInstanceState);              // 必须先调父类，否则崩
        binding = ActivityMainBinding.inflate(getLayoutInflater()); // 解析 XML 生成绑定对象
        setContentView(binding.getRoot());               // 把布局挂到窗口上

        String name = getIntent().getStringExtra("name"); // 取跳转传参，可能为 null
        if (name == null) { name = "同学"; }              // 手动判空给默认值
        binding.tvHello.setText("你好，" + name);         // 拼字符串再 setText
    }
}
```

```kotlin
// Kotlin 版：MainActivity.kt
class MainActivity : AppCompatActivity() {               // ":" 表示继承/实现
    private lateinit var binding: ActivityMainBinding    // lateinit：先声明、onCreate 里再赋值

    override fun onCreate(savedInstanceState: Bundle?) { // 覆写，没有 @Override、没有分号
        super.onCreate(savedInstanceState)               // 同样要先调父类
        binding = ActivityMainBinding.inflate(layoutInflater) // layoutInflater 直接当属性用（调的是 getLayoutInflater()）
        setContentView(binding.root)                     // getRoot() 自动变 .root 属性

        val name = intent.getStringExtra("name") ?: "同学" // ?: 空合并：左为 null 就用右边
        binding.tvHello.text = "你好，$name"              // setText() 自动变 .text；$name 是字符串模板
    }
}
```

差别清单：`extends` 变 `:`、`@Override` 变 `override`、分号消失、`getRoot()` 变 `.root`、`setText` 变 `.text`、`null` 判断变 `?:`、字符串拼接变模板、`private` 字段用 `lateinit` 延迟初始化。

#### 三、对照 2：找控件与点击事件（传统 View 体系）

Android 早期 Java 项目全靠 `findViewById` + 匿名内部类，Kotlin 时代直接换成 ViewBinding + lambda：

```java
// Java：findViewById + 匿名内部类
TextView tvCount = findViewById(R.id.tv_count);   // 按 id 从布局里找控件，找不到返回 null
Button btnAdd = findViewById(R.id.btn_add);
final int[] count = {0};                          // 匿名内部类只能读 final，用 1 元素数组当“可变计数器”
btnAdd.setOnClickListener(new View.OnClickListener() {  // 必须 new 一个接口实现
    @Override
    public void onClick(View v) {                       // 点击回调
        count[0]++;                                     // 改数组里的值
        tvCount.setText("点击 " + count[0] + " 次");      // 三段字符串相加
    }
});
```

```kotlin
// Kotlin：ViewBinding + lambda（推荐在项目里统一用这种）
var count = 0                                        // var = 可写变量（val 才是只读）
binding.btnAdd.setOnClickListener {                  // 函数式接口可以直接写 lambda，省掉 new
    count++                                          // 直接改外部变量，不需要数组技巧
    binding.tvCount.text = "点击 $count 次"           // 字符串模板，setText 变属性
}
```

> **注意**：Kotlin 的 `findViewById` 现在要写泛型（`findViewById<TextView>(R.id.tv)`），老的 Kotlin Android Extensions 合成属性已被官方废弃，**新代码一律用 ViewBinding 或 Compose**。

#### 四、对照 3：后台取数据再刷 UI

这是新手最容易写出「主线程网络请求直接崩」的地方，两种语言的写法差一个时代：

```java
// Java：线程池 + 主线程 Handler 回切，手动管生命周期
private final ExecutorService pool = Executors.newSingleThreadExecutor(); // 自己维护一个后台线程池
private final Handler main = new Handler(Looper.getMainLooper());         // 绑到主线程，用来切回来

private void load() {
    pool.execute(() -> {                                    // 丢到子线程执行
        final String data = repo.fetchTitle();              // 这里绝不能在主线程做（会 NetworkOnMainThreadException）
        main.post(() -> binding.tvTitle.setText(data));     // 切回主线程才能碰 UI
    });
}
// 页面销毁时还得记得 pool.shutdownNow()，否则泄漏
```

```kotlin
// Kotlin：协程 + 生命周期作用域，页面销毁自动取消
private fun load() {
    lifecycleScope.launch {                                            // 绑定 Activity 生命周期，销毁自动取消
        val data = withContext(Dispatchers.IO) { repo.fetchTitle() }   // 切到 IO 线程池取数据，返回时自动切回主线程
        binding.tvTitle.text = data                                    // 这一行已经在主线程，可以直接刷 UI
    }
}
```

关键差异：Java 需要自己「起线程、切回来、记得关」；Kotlin 协程把「切线程 + 取消 + 异常」打包处理，`lifecycleScope` 随 Activity 销毁自动取消，不会出现「页面没了还回调崩」。

#### 五、对照 4：数据模型（最直观的样板代码差）

```java
// Java：一个三字段的模型，40 行起步
public class User {
    private long id;                                  // 字段全私有
    private String name;
    private int age;

    public User(long id, String name, int age) {       // 构造器手动赋值
        this.id = id; this.name = name; this.age = age;
    }
    public long getId() { return id; }                 // 6 个 getter/setter 全是样板
    public void setId(long id) { this.id = id; }
    public String getName() { return name; }
    public void setName(String name) { this.name = name; }
    public int getAge() { return age; }
    public void setAge(int age) { this.age = age; }

    @Override public boolean equals(Object o) { /* 一段模板代码：逐字段比较，漏一个就出 bug */ }
    @Override public int hashCode() { /* 一段模板代码：参与 equals 的字段都要算进去 */ }
    @Override public String toString() { /* 一段模板代码：打印调试用 */ }
}
```

```kotlin
// Kotlin：一行拿到 getter / equals / hashCode / toString / copy / 解构
data class User(val id: Long, val name: String, val age: Int) // val 即只读属性，编译期自动生成上面全部方法
```

多出来的 `copy()` 做局部修改特别顺手：`user.copy(age = 20)`，Java 侧只能重新 `new` 一个。

#### 六、对照 5：单例

```java
// Java：双检锁，写错一个 volatile 就线程不安全
public class DbHelper {
    private static volatile DbHelper instance;     // volatile 防指令重排序拿到半成品对象
    private DbHelper() { }                         // 私有构造，禁止外部 new
    public static DbHelper get() {
        if (instance == null) {                    // 第一重检查：避免每次都加锁
            synchronized (DbHelper.class) {        // 类锁，保证只创建一个
                if (instance == null) instance = new DbHelper(); // 第二重检查
            }
        }
        return instance;
    }
}
```

```kotlin
// Kotlin：object 天生单例，线程安全由语言保证
object DbHelper {                                   // object = 声明即单例，类加载时初始化
    fun query(sql: String): List<String> = emptyList() // 成员方法；Java 侧要写 DbHelper.INSTANCE.query(...)
}
// 调用：DbHelper.query("select 1")
```

#### 七、对照 6：Room 数据库（同一张表，两种 DAO）

实体定义两边注解一模一样，差别在 DAO 的返回值类型：

```java
// Java
@Entity(tableName = "user")                        // 声明这张表叫 user
public class User {
    @PrimaryKey(autoGenerate = true) public long id;  // 主键，自增
    @ColumnInfo(name = "name") public String name;    // 列名映射；字段必须 public 或有 getter/setter
}

@Dao                                              // 标记为 DAO 接口，Room 运行时生成实现
public interface UserDao {
    @Query("SELECT * FROM user ORDER BY id DESC")  // 编译期校验 SQL 字段是否真实存在
    List<User> getAll();                           // 同步返回：必须自己在子线程调，否则崩

    @Insert
    void insert(User user);                        // 插入，同样是同步方法
}
```

```kotlin
// Kotlin
@Entity(tableName = "user")                              // 表名
data class User(                                         // data class 自动生成构造/getter
    @PrimaryKey(autoGenerate = true) val id: Long = 0,    // 主键自增；给默认值方便 new
    @ColumnInfo(name = "name") val name: String           // 列名映射
)

@Dao
interface UserDao {
    @Query("SELECT * FROM user ORDER BY id DESC")
    fun getAll(): Flow<List<User>>   // 返回 Flow：表里数据一变自动推新值，UI 订阅即可，不用手动刷新

    @Insert
    suspend fun insert(user: User)   // suspend 挂起函数：Room 自动切到 IO 线程执行，不用自己开线程
}
```

> **注意**：Kotlin 工程里 Room 的注解处理器要用 **KSP**（`ksp("androidx.room:room-compiler:...")`），老的 `kapt` 还能用但已进入维护状态，编译更慢；Java 工程用 `annotationProcessor`。

#### 八、硬差异：Compose 为什么只能用 Kotlin

Jetpack Compose 的 `@Composable` 不是普通注解，而是一个**编译器插件**：它要在编译期改写函数签名（插入 `Composer` 参数、生成重组逻辑）。这套改写是 Kotlin 编译器插件实现的，Java 编译器里没有对应机制，所以：

- **Java 写不出 `@Composable` 函数**，也无法直接 `setContent { }`。
- Java 代码可以留在同一个模块里（例如老的 View 页面），和 Compose 页面共存互相跳转。
- 只要项目里出现 Compose，这个模块就**必须应用 Kotlin 插件**。

#### 九、互操作：混编工程必须记住的 6 条规则

1. **Java 调 Kotlin 的 `object`**：`DbHelper.INSTANCE.query(...)`，想直接 `DbHelper.query(...)` 就在方法上加 `@JvmStatic`。
2. **Java 调 Kotlin 的常量**：`companion object` 里的 `const val MAX` 会生成静态字段，Java 直接 `Foo.MAX`；普通 `val` 需要 `@JvmField` 或 getter。
3. **默认参数不生成重载**：`fun show(msg: String, flag: Boolean = true)` 在 Java 侧必须传两个参数，加 `@JvmOverloads` 才会生成单参数版本。
4. **`internal` 不是私有**：编译后是 public 且名字被改写，Java 侧能调到但名字扭曲，别拿它当访问控制。
5. **Kotlin 调 Java 的可空性靠猜**：Java 返回的类型在 Kotlin 里叫**平台类型** `String!`，编译器不强制判空，最好给 Java 方法加 `@Nullable` / `@NonNull`。
6. **受检异常**：Kotlin 没有 checked exception，Java 侧要 `catch` 的话，在 Kotlin 方法上加 `@Throws(IOException::class)`。

#### 十、编译与依赖配置上的差别

```kotlin
// Kotlin 模块（build.gradle.kts 片段）
plugins {
    id("com.android.application")               // Android 应用插件
    id("org.jetbrains.kotlin.android")          // Kotlin 编译插件：Java 工程没有这一行
    id("com.google.devtools.ksp")               // Kotlin 用 KSP 跑 Room/Hilt 注解处理（比 kapt 快）
}
android {
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17   // 设置的 Java 源码级别
        targetCompatibility = JavaVersion.VERSION_17   // 目标字节码级别
    }
    kotlinOptions { jvmTarget = "17" }          // 必须和 Java 版本一致，否则报 jvmTarget 冲突
}
dependencies {
    implementation("androidx.core:core-ktx:1.13.1") // ktx 是 Kotlin 扩展包，Java 项目用不到
    ksp("androidx.room:room-compiler:2.6.1")        // 注解处理器走 ksp 配置，不能写 annotationProcessor
}
```

- 三条硬规则：① `jvmTarget` 与 `sourceCompatibility` 必须同一版本；② Kotlin 代码的注解处理器用 `ksp`/`kapt`，不能写 `annotationProcessor`；③ `core-ktx`、`activity-ktx` 这类 `-ktx` 包只是给 Kotlin 的语法糖，Java 项目不必引入。

#### 十一、到底该选哪个：决策与迁移

- **新项目、要 Compose、要协程**：直接 Kotlin，没有第二条路。
- **老 Java 项目还能跑**：不必为了「换语言」大改，按「新功能用 Kotlin、老页面维持 Java」渐进混编，同一个 `src/main/java` 目录里 `.java` 和 `.kt` 可以并存编译。
- **迁移单个文件**：Android Studio 打开文件 → 菜单 `Code → Convert Java File to Kotlin File`（快捷键 `Ctrl+Alt+Shift+K`），转换后重点复查三处：可空性（`!!` 是否被乱插）、静态成员（是否要补 `@JvmStatic`）、集合类型（`List` 是否要改成 `MutableList`）。
- **别急着迁的地方**：已经稳定运行、无新需求的老 Activity / 老自定义 View，迁移收益低、回归成本高，先放着。

> **自测 3 问**：① 为什么 Java 写不了 Compose？（答：Compose 是 Kotlin 编译器插件，Java 编译器没有对应改写机制）② 为什么 Java 调 Kotlin 的 `object` 要写 `.INSTANCE`？（答：Kotlin 的 object 编译成单例类，实例字段名为 `INSTANCE`；加 `@JvmStatic` 才能像静态方法一样调）③ `fun f(a: Int, b: Int = 1)` 从 Java 侧怎么调？（答：必须两个参数都传，除非加 `@JvmOverloads`）

### 附录 D Android 工程的 Gradle 双写法：`build.gradle.kts`（Kotlin DSL）与 `build.gradle`（Groovy DSL）全套配置

> **一句话结论**：一个 Android 工程里跟 Gradle 有关的**核心只有 4 个文件**——`settings`、根 `build`、模块 `build`、`gradle.properties`（外加可选的版本目录 `libs.versions.toml`）。前三个分「Kotlin DSL」和「Groovy DSL」两套写法（扩展名分别带 `.kts` 和不带），后两个跟语言无关、两套通用。**同一个工程统一用一种**：要么全 `.kts`，要么全 Groovy，别混着写。下面的每段配置都带逐行注释。

#### 一、先看清：工程里到底哪几个文件要写两种版本

| 文件 | Kotlin DSL 版 | Groovy DSL 版 | 作用 |
| --- | --- | --- | --- |
| 工程设置 | `settings.gradle.kts` | `settings.gradle` | 声明去哪下插件、包含哪些模块 |
| 根构建脚本 | `build.gradle.kts`（根目录） | `build.gradle`（根目录） | 声明 Android Gradle Plugin 版本与全局插件 |
| 模块构建脚本 | `app/build.gradle.kts` | `app/build.gradle` | 编译版本、依赖、签名、打包、渠道 |
| 全局属性 | `gradle.properties` | 同左（不分语言） | 内存、AndroidX、并行构建开关 |
| 版本目录（可选） | `gradle/libs.versions.toml` | 同左（不分语言） | 集中管理依赖版本 |

#### 二、`settings.gradle` 的两套写法

```kotlin
// settings.gradle.kts —— 工程的大门：插件去哪下、哪些模块参与构建
pluginManagement {
    repositories {              // 插件（AGP / Kotlin / KSP）从这些仓库下载，顺序即优先级
        google()                // Android Gradle Plugin、AndroidX 插件
        mavenCentral()          // Kotlin、JUnit 等公共依赖
        gradlePluginPortal()    // Gradle 官方插件门户
    }
}

dependencyResolutionManagement {
    // 只允许在这里声明依赖仓库；模块里再写 repositories 会直接报错（防各模块乱配）
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()                // 依赖库第一来源
        mavenCentral()          // 依赖库第二来源
    }
}

rootProject.name = "MyApp"      // 工程名，IDE 显示名、产物前缀都用它
include(":app", ":core")        // 参与构建的模块；":core" 对应磁盘上的 core/ 目录
```

```groovy
// settings.gradle —— 与上面完全等价，只是 Groovy 语法（单引号 + 无括号）
pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}

dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)   // 同上：禁止模块内私配仓库
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.name = 'MyApp'      // Groovy 用单引号（也可用双引号）
include ':app', ':core'         // Groovy 的 include 是方法调用，参数用逗号隔开、可省括号
```

差别只有两处：字符串引号、`include` 的写法（`include(":app")` vs `include ':app'`）。

#### 三、根目录 `build.gradle` 的两套写法

新手最容易搞混的地方：**根目录的 build 脚本里不写 `android { }` 块**，只声明插件版本；真正配置 App 的 `android { }` 在 `app/build.gradle(.kts)` 里。

```kotlin
// build.gradle.kts（根目录）—— 只负责“统一插件版本”，不配置具体 App
plugins {
    // apply false = 这里只登记版本，真正应用交给 app 模块
    id("com.android.application") version "8.5.2" apply false   // 打 APK 用的应用插件
    id("com.android.library") version "8.5.2" apply false       // 打 AAR 用的库插件
    id("org.jetbrains.kotlin.android") version "1.9.24" apply false // Kotlin 编译插件
}
```

```groovy
// build.gradle（根目录）—— 与上面等价
plugins {
    id 'com.android.application' version '8.5.2' apply false
    id 'com.android.library' version '8.5.2' apply false
    id 'org.jetbrains.kotlin.android' version '1.9.24' apply false
}
```

**老项目还会见到这种历史写法**（`buildscript` + `apply plugin`，现在仍能跑，新项目别学）：

```groovy
// 老式 Groovy（Gradle 6 之前最常见的模板）
buildscript {
    repositories { google(); mavenCentral() }                       // 插件仓库：老模板必须写在 buildscript 里
    dependencies { classpath 'com.android.tools.build:gradle:7.4.2' } // 指定 AGP 版本（classpath 方式）
}
// 再在 app/build.gradle 里应用插件
apply plugin: 'com.android.application'   // 老写法：在模块里“应用”插件，而不是在 plugins{} 块里声明
```

对应的 Kotlin DSL 老式写法是 `buildscript { dependencies { classpath("com.android.tools.build:gradle:7.4.2") } }` 加 `apply(plugin = "com.android.application")`。

#### 四、`app/build.gradle` 两套全文对照（工程里最常改的那个）

```kotlin
// app/build.gradle.kts（Kotlin DSL）—— 真正决定 App 怎么编、怎么打包的文件
plugins {
    id("com.android.application")       // 应用「Android 应用」插件，产出 APK/AAB
    id("org.jetbrains.kotlin.android")  // 应用 Kotlin 编译插件；纯 Java 工程可删掉这行
}

android {
    namespace = "com.example.demo"      // 代码里的 R 类、BuildConfig 的包名（AGP 8 起替代 manifest 的 package）
    compileSdk = 34                     // 用哪个 SDK 编译（可以高于 targetSdk）

    defaultConfig {
        applicationId = "com.example.demo"  // 装机唯一标识，上架后不能改
        minSdk = 24                         // 最低支持的 Android 版本（API 24 = Android 7.0）
        targetSdk = 34                      // 面向哪个版本适配；决定系统给你上哪些新限制
        versionCode = 1                     // 内部版本号（整数，每次发版必须递增）
        versionName = "1.0"                 // 用户看到的版本号（字符串）
    }

    buildTypes {
        release {
            isMinifyEnabled = false         // 是否开 R8 混淆/瘦身（注意 Kotlin 侧带 is 前缀）
            proguardFiles(                  // Kotlin 侧必须写成函数调用，逗号分隔
                getDefaultProguardFile("proguard-android-optimize.txt"), // 官方默认规则
                "proguard-rules.pro"                                     // 项目自定义规则
            )
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17   // Java 源码语言级别
        targetCompatibility = JavaVersion.VERSION_17   // 生成的字节码级别
    }
    kotlinOptions { jvmTarget = "17" }      // Kotlin 字节码级别，必须和上面两行一致，否则报 jvmTarget 不匹配
}

dependencies {
    implementation("androidx.core:core-ktx:1.13.1")        // Kotlin 扩展包（ktx），只对 Kotlin 有意义
    implementation("androidx.appcompat:appcompat:1.7.0")   // 兼容包，AppCompatActivity 来自这里
    testImplementation("junit:junit:4.13.2")               // 只在单元测试编译期可见，不进 APK
}
```

```groovy
// app/build.gradle（Groovy DSL）—— 与上面等价，注意“没有等号、用单引号”
plugins {
    id 'com.android.application'        // 应用 Android 应用插件
    id 'org.jetbrains.kotlin.android'   // 应用 Kotlin 编译插件
}

android {
    namespace 'com.example.demo'        // 包名，Groovy 里是方法调用，不写 =
    compileSdk 34                       // 编译用 SDK 版本

    defaultConfig {
        applicationId "com.example.demo"  // 装机唯一标识
        minSdk 24                         // 最低支持版本
        targetSdk 34                      // 目标适配版本
        versionCode 1                     // 内部版本号，发版递增
        versionName "1.0"                 // 展示版本号
    }

    buildTypes {
        release {
            minifyEnabled false           // Groovy 侧不带 is 前缀（迁移到 kts 时最容易漏改的一行）
            proguardFiles getDefaultProguardFile('proguard-android-optimize.txt'), 'proguard-rules.pro' // 多参数不用括号
        }
    }

    compileOptions {
        sourceCompatibility JavaVersion.VERSION_17  // Java 源码级别
        targetCompatibility JavaVersion.VERSION_17  // 字节码级别
    }
    kotlinOptions { jvmTarget = '17' }              // Kotlin 字节码级别，必须与上面一致
}

dependencies {
    implementation 'androidx.core:core-ktx:1.13.1'        // 依赖：组:名:版本
    implementation 'androidx.appcompat:appcompat:1.7.0'   // 兼容包
    testImplementation 'junit:junit:4.13.2'               // 测试期依赖
}
```

#### 五、逐项差异表（改脚本时对着这张表改）

| 位置 | Kotlin DSL（`.kts`） | Groovy DSL | 说明 |
| --- | --- | --- | --- |
| 插件 | `id("com.android.application")` | `id 'com.android.application'` | Kotlin 必须有括号 |
| 属性赋值 | `compileSdk = 34` | `compileSdk 34` 或 `compileSdk = 34` | **`.kts` 里几乎必须写 `=`** |
| 布尔属性 | `isMinifyEnabled = false` | `minifyEnabled false` | Kotlin 侧布尔属性带 `is` 前缀，最常踩的改名坑 |
| 依赖 | `implementation("组:名:版")` | `implementation '组:名:版'` | 引号与括号 |
| 多参数函数 | `proguardFiles(a, b)` | `proguardFiles a, b` | Kotlin 必须括号逗号 |
| 命名空间 | `namespace = "..."` | `namespace '...'` | 同上 |
| 字符串插值 | 双引号 `"$version"` | 双引号可插值，单引号**不**插值 | Groovy 单引号是纯字面量 |
| 变量声明 | `val ver = "1.0"` | `def ver = '1.0'` | Groovy 动态类型 |
| 创建配置块 | `create("release") { }` | `release { }` | `signingConfigs` / `productFlavors` 必须显式 `create` |
| 读取已有配置 | `signingConfigs.getByName("release")` | `signingConfigs.release` | Kotlin 强类型，没有动态属性 |
| 自定义字段 | `buildConfigField("String", "API", "\"https://x\"")` | `buildConfigField "String", "API", "\"https://x\""` | 转义引号两边都要写 |
| 引入模块 | `include(":app")` | `include ':app'` | 见第二节 |
| 任务定义 | `tasks.register("x") { doLast { } }` | `task x { doLast { } }` | 老的 `<<` 在 Gradle 5 已删除 |

#### 六、三处最容易翻车的具体配置（两套都给）

**1）签名配置**：`.kts` 里没有现成的 `release { }`，必须 `create("release")`，buildTypes 引用时要 `getByName`。

```kotlin
// app/build.gradle.kts
android {
    signingConfigs {
        create("release") {                              // Kotlin 侧必须显式 create，名字自取
            storeFile = file("release.jks")              // 密钥库文件（放工程里就别提交到 Git）
            storePassword = System.getenv("KS_PASS")     // 密码从环境变量读，别硬编码进脚本
            keyAlias = "app"                             // 别名，keytool -list 能看到
            keyPassword = System.getenv("KEY_PASS")      // 混淆口令（与 storePassword 可能不同）
        }
    }
    buildTypes {
        release {
            signingConfig = signingConfigs.getByName("release") // 强类型读取，没有 signingConfigs.release 这种动态写法
        }
    }
}
```

```groovy
// app/build.gradle
android {
    signingConfigs {
        release {                                        // Groovy 里直接写名字就创建了配置块
            storeFile file('release.jks')                // 方法调用式赋值
            storePassword System.getenv('KS_PASS')       // 密码走环境变量
            keyAlias 'app'                               // 别名
            keyPassword System.getenv('KEY_PASS')        // 口令
        }
    }
    buildTypes {
        release { signingConfig signingConfigs.release } // 动态属性直接取
    }
}
```

**2）多渠道（flavor）**：`.kts` 必须 `create("free")`，属性用 `=` 赋值。

```kotlin
productFlavors {
    create("free") {                    // 免费版渠道，必须显式创建
        dimension = "tier"              // 所属维度（必须先声明 flavorDimensions）
        applicationIdSuffix = ".free"    // 包名加后缀 → 可与收费版同时装在手机上
    }
    create("pro") {
        dimension = "tier"
        versionNameSuffix = "-pro"       // 版本号加后缀，方便区分
    }
}
```

```groovy
productFlavors {
    free { dimension 'tier'; applicationIdSuffix '.free' }   // 免费版：包名后缀 .free
    pro  { dimension 'tier'; versionNameSuffix '-pro' }      // 收费版：版本号后缀 -pro
}
```

**3）打包排除冲突文件**：AGP 8 起 `packagingOptions` 改名 `packaging`，两种 DSL 都一样改。

```kotlin
packaging {
    resources.excludes += "/META-INF/{AL2.0,LGPL2.1}"   // 剔除第三方库带的重复许可证文件，否则打包报 duplicate
}
```

```groovy
packaging { resources.excludes += '/META-INF/{AL2.0,LGPL2.1}' }   // 同上
```

#### 七、`gradle.properties` 与版本目录：两套通用，不用写两份

这两个文件跟 DSL 无关，两种写法的工程用的是同一份：

```properties
# gradle.properties（两套通用）
org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8   # 给 Gradle 守护进程的堆内存，小机器别超 2G
org.gradle.parallel=true                             # 多模块并行构建（模块多时明显提速）
org.gradle.caching=true                              # 复用上次任务输出，二次构建更快
android.useAndroidX=true                             # 必开：使用 AndroidX（新项目默认）
android.nonTransitiveRClass=true                     # 只生成本模块的 R 类，减少重复字段、加快编译
```

```toml
# gradle/libs.versions.toml（两套通用）
[versions]                       # 版本号集中在这里，改一处全局生效
agp = "8.5.2"                    # Android Gradle Plugin
kotlin = "1.9.24"                # Kotlin 编译器
room = "2.6.1"                   # Room 数据库

[libraries]                      # 依赖别名 → 实际坐标
room-runtime = { module = "androidx.room:room-runtime", version.ref = "room" }   # version.ref 指向上面的版本
room-compiler = { module = "androidx.room:room-compiler", version.ref = "room" } # KSP 处理器

[plugins]                        # 插件别名
android-application = { id = "com.android.application", version.ref = "agp" }
```

引用时两种 DSL 写法一致：`implementation(libs.room.runtime)`，Groovy 里可以省括号写成 `implementation libs.room.runtime`。

#### 八、该用哪一种

- **新项目**：全 `.kts`。Android Studio 默认生成，写错立刻标红，`settings` / 根 build / app build 三件套都是 `.kts`。
- **老项目**：保持 Groovy 不影响任何功能，不必为「统一」大改；真要迁，一个文件一个文件换，换完先跑 `./gradlew help`，再跑一次完整 `assembleDebug`。
- **绝对不能混放**：同一目录同时存在 `build.gradle` 和 `build.gradle.kts` 时，Gradle 只用其中一个并给警告；`settings.gradle` 与 `settings.gradle.kts` 同理。
- **性能**：Kotlin DSL 首次配置略慢（脚本要先编译），命中配置缓存后差距很小；换来类型安全与 IDE 补全。**配置缓存（configuration cache）在 `.kts` 上更稳**。

> **想学 Groovy 与 Kotlin DSL 的通用语法差异（任务定义、`ext` 扩展属性、循环、版本目录、迁移 7 步）**：见 [《Maven 与 Gradle 构建工具实战》](../maven-gradle-build-course/Maven与Gradle构建工具实战_Java与Kotlin教程.html) 的 **附录 C**；那份是「JVM 通用工程」视角，本篇是「Android 工程」视角，两份配合看就齐了。

### 附录 E 自定义 View 必查清单（已自原独立课并入）
- **测量与布局**：`resolveSize` / `resolveSizeAndState` 正确处理 `wrap_content`（`AT_MOST`）· 精确扣除左右/上下 `padding` · 多子 View 遵守父容器 `MeasureSpec` 与子 View `margin`。
- **绘制性能**：`onDraw()` 内**严禁** `new Paint() / Path() / RectF()` 造成 GC 抖动 · 裁剪/保存图层成对调用 `save()/restore()` · 避免滥用高耗能 `saveLayer` 与软件离屏阴影。
- **触摸与并发安全**：松手复位同时处理 `ACTION_UP` 和 **`ACTION_CANCEL`** · 多指追踪用 **`pointerId`** 而非易变的 `pointerIndex` · 拖拽阈值使用 `ViewConfiguration.get(context).scaledTouchSlop` · 防止滑动冲突在 `onInterceptTouchEvent` 合理配合 `requestDisallowInterceptTouchEvent`。
- **资源与生命周期**：`TypedArray` 必用 `.use { ... }` 或 `try/finally recycle()` · `onDetachedFromWindow()` 取消动画/协程/监听器防泄漏 · 自定义状态保存重写 `onSaveInstanceState`。

### 附录 F 可直接复制的生产模板（`libs.versions.toml` / `proguard-rules.pro` / Manifest 安全核对）

#### F.1 现代 Version Catalog 最小骨架（`gradle/libs.versions.toml`）
```toml
[versions]
agp = "8.7.0"
kotlin = "2.1.0"
composeBom = "2025.01.00"
room = "2.6.1"
okhttp = "4.12.0"

[libraries]
compose-bom = { group = "androidx.compose", name = "compose-bom", version.ref = "composeBom" }
compose-ui = { group = "androidx.compose.ui", name = "ui" }
compose-material3 = { group = "androidx.compose.material3", name = "material3" }
room-runtime = { group = "androidx.room", name = "room-runtime", version.ref = "room" }
okhttp = { group = "com.squareup.okhttp3", name = "okhttp", version.ref = "okhttp" }

[plugins]
android-application = { id = "com.android.application", version.ref = "agp" }
kotlin-android = { id = "org.jetbrains.kotlin.android", version.ref = "kotlin" }
```
*(注：具体小版本号请按你创建项目时 Android Studio 与官方最新 Release Notes 对齐。)*

#### F.2 R8 / ProGuard 常用防踩坑模板（`proguard-rules.pro`）
```proguard
# 保留崩溃堆栈行号与文件名（配合 mapping.txt 还原！）
-keepattributes SourceFile,LineNumberTable
-renamesourcefileattribute SourceFile

# 保留 @Keep 显式标注的类/成员（反射 / Gson / JNI 入口）
-keep @androidx.annotation.Keep class * { *; }
-keepclassmembers class * {
    @androidx.annotation.Keep *;
}

# 保留 Kotlinx Serialization 生成的序列化器（切勿盲目写 -keep class com.yourpkg.** { *; } 导致零混淆！）
-keepattributes RuntimeVisibleAnnotations,AnnotationDefault
-keepclassmembers class kotlinx.serialization.json.** { *; }

# 切勿在正式包留下 Log.d / Log.v 敏感调试日志
-assumenosideeffects class android.util.Log {
    public static int d(...);
    public static int v(...);
}
```

#### F.3 上线前 `AndroidManifest.xml` 安全与合规核对表
- [ ] 所有不需要外部 App 拉起的 `Activity`/`Service`/`Receiver`/`Provider` 显式设 **`android:exported="false"`**；
- [ ] 配置 `android:networkSecurityConfig="@xml/network_security_config"` 禁用明文 HTTP；
- [ ] 配置 `android:dataExtractionRules` 与 `android:fullBackupContent` 排除敏感 `DataStore` 与密钥库文件；
- [ ] 正式版确认无 `android:debuggable="true"` 与无测试域名硬编码；
- [ ] 前台服务已按 Android 14+ 声明精确 `android:foregroundServiceType`；
- [ ] 若包含 `.so` 库，已验证 **16 KB 内存页对齐**并在 `16 KB` 模拟器启动通过；
- [ ] 同意隐私政策弹窗前**零第三方 SDK 初始化**，并保留可达的账号注销入口。

#### R3 定向补强 · android-app-zero-to-pro

##### 反适用边界：什么时候不要用
- 一个屏幕内能算出的按钮状态不要抬到全局仓库，也不要把所有对象都交给依赖注入容器；按生命周期、共享范围与测试隔离决定持有者。 设置项和登录偏好应改用 DataStore，只有关系查询、迁移与观察大量记录才使用 Room；缓存整个非结构化大对象会绕过 schema 与迁移。
- 协程适合界面发起的工作，但进程退出后仍必须完成的上传和同步改用 WorkManager，并声明幂等网络任务。 不要为了架构“纯”而把简单 CRUD 拆成七层，网络 DTO、数据库实体和界面状态只有在边界确实不同才分别建模。 Compose 也不自动修复性能：不稳定 lambda、长列表整批重算仍需看重组范围。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. UI 状态统一收口到 `ViewModel + StateFlow`，Compose 里用 `collectAsStateWithLifecycle()` 收集；绝不把业务数据存 Activity 普通属性，一转屏就清空。
2. 长列表一律用 `LazyColumn` 并显式提供稳定 `key = { it.id }`；`Modifier` 链式顺序决定内外边距和点击热区范围，先写 `.padding()` 和后写 `.padding()` 效果完全相反。
3. 签名证书 `.jks / .keystore` 绝不入 Git 且必须加密冷备两份；敏感 API Key 绝不写死在 APK 的 `BuildConfig` 中（反编译 `jadx` 3 秒全明文）。

### 二、新人最常「交学费」常见问题与排查顺序
> ⚠️ 经典上线事故：在 `@Composable` 函数体直接发网络请求或未在 `LaunchedEffect` 中控制副作用，导致界面每次输入一个字母就向后端狂轰 50 次接口！排查顺序：① 打开 Layout Inspector 看重组计数；② 将副作用移入 `ViewModel.init` 或 `LaunchedEffect(key)`；③ 对列表数据类加 `@Immutable` 减少无效重组。

### 三、随身工具箱与老手组合口诀
- Android Studio（内置 Layout Inspector 查看 Compose 重组次数与 Profiler 抓内存/卡顿）
- ADB 命令行（`adb reverse tcp:8000 tcp:8000` 让真机直连本机后端调试神技）
- LeakCanary（开发期自动揪出 Activity/Fragment 内存泄漏）

> **组合用法口诀**：单向数据流 UI = f(State) → ViewModel + StateFlow 管状态 → Room 缓存 + Retrofit 网络 → Profiler 验零泄漏 → R8 混淆签名打包


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`XML`** | eXtensible Markup Language | 尖括号成对标签的结构化数据格式（Android 布局常用） |
| **`SDK`** | Software Development Kit | 软件开发工具包：打包好可直接调用的代码库与文档 |
| **`APK`** | Android Package | Android 应用安装包（`.apk`） |
| **`JDK`** | Java Development Kit | Java 开发工具包（含编译器和运行时） |
| **`ANR`** | Application Not Responding | Android 主线程卡死弹出“应用无响应” |
| **`MVI`** | Model-View-Intent | 单向数据流架构：动作→不可变状态→重绘界面 |
| **`WebSocket`** | WebSocket | 一次握手后双方随时互相发消息的双向长连接 |
| **`Passkey`** | Passkey（通行密钥） | 用指纹/面容替代密码的防钓鱼登录技术 |
| **`NFC`** | Near Field Communication | 近场通信：几厘米一碰刷门禁或公交卡 |
| **`JVM`** | Java Virtual Machine | Java 虚拟机：把字节码翻译给不同系统运行 |
| **`WebP`** | Web Picture Format | 体积小加载快的现代网页图片格式 |
| **`PR`** | Pull Request | 合并请求：提交代码前请队友审查改动再合入主分支 |
| **`OOM`** | Out Of Memory | 内存溢出：程序吃光内存被系统强杀 |

## 专题精修：Android 应用开发的关键判据与可复现验收

### 现行基线

- 以当前 Android Gradle Plugin、Gradle、JDK、compileSdk/targetSdk 的官方兼容矩阵为准；2026 年新建或升级项目以 Android 16 / API 36 为目标基线并核对 Google Play 年度目标 API 政策。新项目使用 Kotlin 协程 + Flow + Jetpack Compose/ViewBinding + ViewPager2，AsyncTask（Android 11 / API 30 起已废弃，改用 Kotlin 协程）/Volley/RxJava2/DataBinding/EventBus 等只作迁移对照。minSdk≥21 不再手动接 MultiDex。

### 版本与高风险纠偏

- AsyncTask 自 Android 11（API 30）起已废弃，不再用于新代码；后台工作改用 Kotlin 协程 + viewModelScope/lifecycleScope，阻塞 I/O 放 Dispatchers.IO。
- Volley/RxJava2/DataBinding/EventBus 只作老项目迁移对照；新项目优先 Retrofit + 协程/Flow、ViewBinding/Compose、StateFlow 单向数据流。
- minSdk≥21 起 ART 原生支持多 Dex，不再手动继承 MultiDexApplication；是否分包仍以构建器与设备验证为准。
- ViewPager 升级为 ViewPager2 或 Compose HorizontalPager；LruCache 不要拼成 LrhCache，Retrofit 不要拼成 Retrofifit。
- 现代布局用 match_parent；Lottie 资源是 .json/.lottie，不是 csv；Android KTX 不是 KTS。

### 易混概念对照

| 易混概念 A | 易混概念 B | 核心区别 | 实战取舍 |
| :--- | :--- | :--- | :--- |
| Compose | View 体系 | Compose 通过声明式重组描述 UI | 传统 View 用 XML/ViewBinding 和命令式更新，两者可互操作但状态边界要清楚。 |
| StateFlow | EventBus | StateFlow 是类型安全、可追踪的当前状态 | EventBus 是隐式全局广播，容易造成生命周期和依赖耦合。 |
| LruCache | HashMap | LruCache 有容量/字节预算并自动淘汰 | HashMap 无上限，图片缓存用 HashMap 很容易 OOM。 |
| Scoped Storage | MANAGE_EXTERNAL_STORAGE | 现代应用优先系统选择器、MediaStore 和应用私有目录 | 广泛文件权限只给确有需要的特殊类别并接受平台审查。 |
| KSP | APT/KAPT | KSP 直接理解 Kotlin 符号，通常减少生成/构建开销 | Java 注解处理器兼容仍要按工具文档评估。 |

### 术语核对

| 术语 | 英文全称 | 工程含义 |
| :--- | :--- | :--- |
| SDK | Software Development Kit | Android 开发工具包 |
| ViewModel | Android ViewModel | 跨配置变更持有 UI 状态的组件 |
| Compose | Jetpack Compose | 声明式 Android UI 工具包 |
| StateFlow | StateFlow | 向 UI 暴露当前状态的热流 |
| LruCache | Least Recently Used Cache | 按最近使用淘汰的缓存 |
| KSP | Kotlin Symbol Processing | Kotlin 符号处理代码生成工具 |
| APK | Android Package Kit | Android 安装包 |

### 最小验证命令

```bash
gradlew.bat -v
# 预期：显示 Gradle、Kotlin 与 JVM 版本
gradlew.bat testDebugUnitTest
# 预期：单元测试通过并显示 BUILD SUCCESSFUL
gradlew.bat assembleDebug
# 预期：生成 app/build/outputs/apk/debug/app-debug.apk
gradlew.bat bundleRelease
# 预期：生成受签名的 AAB；签名密钥不入库
```

### 操作顺序与通过证据

1. **核对工具链**：在 Android Studio 和命令行确认 Gradle JDK、AGP/Kotlin 版本兼容；不要同时混用旧模板与依赖注入插件。 通过证据：`gradlew.bat -v` 显示预期版本，Sync 无阻断错误。
2. **跑通最小 UI 状态**：创建 ViewModel + MutableStateFlow，Compose 用 collectAsStateWithLifecycle 或 View 用 repeatOnLifecycle 收集。 通过证据：`testDebugUnitTest` 或小型状态测试通过，旋转/重建后状态仍存在。
3. **验证后台任务取消**：在 viewModelScope 启动 suspend 任务，离开页面时取消；用日志确认没有界面销毁后继续更新 UI。 通过证据：任务取消后不出现 UAF/泄漏，重新进入可重新加载。
4. **构建并分析发布包**：生成 debug APK 与 release AAB，使用 Android Studio Analyze APK 检查大资源、DEX 和原生库；签名密钥不入库。 通过证据：`assembleDebug`/`bundleRelease` 成功，Analyze APK 无可解释的大块膨胀。

### 工具链选择

| 工具链 | 验证动作 | 通过证据 |
| :--- | :--- | :--- |
| Android Studio | Gradle JDK 与 SDK Manager 版本 | Sync 成功，Build 无兼容阻断 |
| Gradle Wrapper | `gradlew.bat -v` | Gradle/JVM 与项目版本矩阵匹配 |
| Android SDK Build Tools | `gradlew.bat assembleDebug` | 输出 app-debug.apk |
| Android Studio Analyze APK | Build → Analyze APK | 可查看 DEX、资源、原生库与包体大小 |

### 结构、内存与执行链图解

#### Activity/Compose 生命周期

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Activity/Compose 生命周期                                                      │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 进程与 Activity 创建                                                    │
│                                       ▼                                        │
│ [处理] setContent/View 建立                                                    │
│                                       ▼                                        │
│ [处理] 配置变更触发重建                                                        │
│                                       ▼                                        │
│ [输出] ViewModel 保留状态、UI 重新收集                                         │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### View 事件分发三层链

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ View 事件分发三层链                                                            │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] Activity.dispatchTouchEvent                                             │
│                                       ▼                                        │
│ [处理] ViewGroup 分发/拦截                                                     │
│                                       ▼                                        │
│ [处理] 目标 View onTouchEvent                                                  │
│                                       ▼                                        │
│ [输出] 消费结果向上返回                                                        │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### Canvas/Paint 与缓存

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Canvas/Paint 与缓存                                                            │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 测量尺寸与创建 Bitmap                                                   │
│                                       ▼                                        │
│ [处理] Canvas 绑定 Bitmap                                                      │
│                                       ▼                                        │
│ [处理] Paint 配置颜色/抗锯齿/文字                                              │
│                                       ▼                                        │
│ [输出] LruCache 按字节预算保存并淘汰                                           │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### OkHttp/Retrofit/协程

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ OkHttp/Retrofit/协程                                                           │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] Repository 调 Retrofit suspend 方法                                     │
│                                       ▼                                        │
│ [处理] OkHttp 连接池与拦截器                                                   │
│                                       ▼                                        │
│ [处理] Dispatchers.IO 等待网络                                                 │
│                                       ▼                                        │
│ [输出] Result/Flow 回主线程更新 UI                                             │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### ViewModel 单向数据流

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ ViewModel 单向数据流                                                           │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] UI 发送 Intent/事件                                                     │
│                                       ▼                                        │
│ [处理] ViewModel 更新 MutableStateFlow                                         │
│                                       ▼                                        │
│ [处理] UI collectAsStateWithLifecycle/repeatOnLifecycle                        │
│                                       ▼                                        │
│ [输出] 渲染可验证状态并取消旧任务                                              │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### Scoped Storage 文件链路

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Scoped Storage 文件链路                                                        │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 用户通过系统选择器授权                                                  │
│                                       ▼                                        │
│ [处理] ContentResolver 读取 Uri                                                │
│                                       ▼                                        │
│ [处理] 应用私有目录保存缓存                                                    │
│                                       ▼                                        │
│ [输出] MediaStore/云备份按规则处理                                             │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### Jetpack 实现边界

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Jetpack 实现边界                                                               │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] ViewModel 持有状态                                                      │
│                                       ▼                                        │
│ [处理] Repository 管数据源                                                     │
│                                       ▼                                        │
│ [处理] Compose/ViewBinding 只渲染                                              │
│                                       ▼                                        │
│ [输出] StateFlow/SharedFlow 区分状态与一次性事件                               │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### KSP 到发布 APK/AAB

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ KSP 到发布 APK/AAB                                                             │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] KSP 处理注解生成代码                                                    │
│                                       ▼                                        │
│ [处理] Kotlin/资源编译与 DEX                                                   │
│                                       ▼                                        │
│ [处理] 签名与 R8/资源压缩                                                      │
│                                       ▼                                        │
│ [输出] Analyze APK 与真机回归                                                  │
└────────────────────────────────────────────────────────────────────────────────┘
```

### 可运行案例：ViewModel + StateFlow + 可取消协程

```text
class DemoViewModel(
    private val repository: DemoRepository
) : ViewModel() {
    private val _state = MutableStateFlow<UiState>(UiState.Loading)
    val state: StateFlow<UiState> = _state.asStateFlow()

    fun load() {
        viewModelScope.launch {
            _state.value = UiState.Loading
            _state.value = runCatching { repository.load() }
                .fold(UiState::Ready, UiState::Failed)
        }
    }
}

// Compose: val state by viewModel.state.collectAsStateWithLifecycle()
```

**预期结果**：Activity/Fragment 重建后 ViewModel 仍持有 state；离开界面时 viewModelScope 取消任务。单元测试可注入假 Repository，断言 Ready/Failed 与取消行为。

### 真实报错与修复

- **Cannot access 'androidx.xxx' which is a supertype of ... Check your module classpath**：统一 Kotlin、AGP、Compose Compiler/插件和 Jetpack 依赖版本，清理不兼容的传递依赖后再 Sync。
- **java.lang.IllegalStateException: Reading a state that was created after the snapshot was taken**：把状态读取放在正确重组作用域；不要从后台线程直接改 Compose state，使用 ViewModel 与主线程调度。
- **android.view.WindowLeaked**：Activity 销毁前关闭 Dialog/Popup 或解除窗口引用；检查生命周期收集与异步回调。
- **java.lang.OutOfMemoryError: Failed to allocate a ... byte allocation**：用 Android Studio Memory Profiler/Analyze APK 定位大 Bitmap、无上限缓存和重复图片解码；LruCache 设字节预算。

### 老工程师的边界提醒

- UI 状态用 StateFlow，一次性导航/提示用受控事件通道；不要把每个 Toast 都做成永久的 Boolean state。
- Scoped Storage 先选系统选择器/MediaStore/应用私有目录，不把 MANAGE_EXTERNAL_STORAGE 当默认万能钥匙。
- RecyclerView/ViewPager2 的 adapter 生命周期与 ViewModel 状态要分离，列表项不要持有 Activity。
- KSP 生成代码与 R8/资源压缩参数必须在发布构建验证；不要只看 debug 包体。

> [!WARNING]
> **安全与合规边界**：API Key、AppSecret、签名密钥和用户隐私不得硬编码或写入日志；登录与支付走系统/官方 SDK 和最小权限。逆向、Hook、抓包只用于自有或明确书面授权应用，禁止外挂、抢红包或绕过平台安全。
