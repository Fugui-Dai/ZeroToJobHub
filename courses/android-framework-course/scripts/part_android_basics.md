## 阶段零：Android 应用开发零基础必修（前置第 B1～B20 课）

> **如果你还没写过完整的 Android App，先从这里起步！** 这一段用 20 课把现代 Android 开发（**Kotlin + Jetpack Compose + View 双轨 + MVVM + Room + Retrofit + Gradle + 调试**）从零讲通，学完不仅能独立写出一个完整 App，还会把 **每一项基础和后面的 Framework 课程无缝挂钩**。
> *已有扎实 Android App 开发基础的同学，可直接跳过本阶段，从下面「阶段一：第 1 课」开始！*

---

### 第 B1 课：认识 Android App 工程结构 & 跑通 Hello World
`[基础]` `[零基础]` `[实战]`

#### 一句话大白话
新建一个 Android 项目就像领到一间**装修好的样板房毛坯**：代码放客厅，图片文字放储藏室，说明书贴大门口，包工头（`Gradle`）负责把它们打包成 `.apk` 安装包！

#### 关键目录地图
```text
MyFirstApp/
├── app/
│   ├── build.gradle.kts        ← 本模块打包说明书（包名、最低版本、依赖库）
│   └── src/main/
│       ├── AndroidManifest.xml ← 全 App 总户口本（四大组件、权限、桌面入口）
│       ├── java/com/demo/...   ← Kotlin / Java 业务代码
│       ├── res/                ← 资源库（layout 布局、drawable 图片、values 文字/颜色）
│       └── assets/             ← 原样打包进 APK 的文件（字体/JSON/配置）
├── gradle/libs.versions.toml   ← 统一管理第三方库版本号
└── settings.gradle.kts         ← 工程总目录（声明包含哪些模块）
```
- **运行方式（Windows / macOS / Linux 通用）**：装好 Android Studio → 点 `Device Manager` 建一台虚拟手机（AVD），或者真机打开「开发者选项 → USB 调试」连数据线，点绿色 ▶ 按钮跑起来！（Linux 若报 `no permissions`，把用户加入 `plugdev` 组并配好 `udev` 规则，详见附录六。）
- **常见坑点**：国内拉 Gradle 依赖慢时，检查网络/镜像配置；工程路径**不要含中文或空格**。
- **连接 Framework**：点 ▶ 背后就是 Studio 调 `adb install` 找手机里的 `PMS`（第 24 课）安装并调 `am start` 找 `ATMS`（第 23 课）启动！

---

### 第 B2 课：Kotlin 极速入门（够写 80% Android App 的语法）
`[基础]` `[核心]`

#### 一句话大白话
Kotlin 是 Google 官方首推的现代 Android 语言，**比 Java 简短一半，而且自带“防空指针护盾”**。

```kotlin
// 1. 变量：val 只读（优先用！），var 可改
val name: String = "Android"
var count = 0

// 2. 空安全（最大神器！杜绝一半 NullPointerException）
var nickname: String? = null        // 带 ? 才允许存 null
val len = nickname?.length ?: 0     // 安全调用 ?. + 空值兜底 ?:

// 3. 数据类（自动生成 equals / hashCode / toString / copy）
data class User(val id: Long, val name: String)

// 4. 函数、默认参数与 Lambda
fun greet(user: String = "新手", block: (String) -> Unit) {
    block("你好，$user")
}

// 5. 集合链式操作 & when 表达式（加强版 switch）
val big = listOf(1, 5, 2, 8).filter { it > 3 }.map { it * 10 } // [50, 80]
val label = when (count) {
    0 -> "未开始"
    in 1..5 -> "进行中"
    else -> "已完成"
}
```
- **记住 3 个实用特性**：`object`（天然单例）、扩展函数（如 `fun String.isPhone(): Boolean`）、`companion object`（类似 Java `static`）。
- **动手练习**：写一个 `data class Task(val id: Int, val title: String, val done: Boolean)`，用 `filter { !it.done }` 筛出未完成任务。

---

### 第 B3 课：Java 极速入门（看懂老项目与 AOSP 源码必备）
`[基础]` `[核心]`

#### 一句话大白话
新 App 多写 Kotlin，但 **AOSP `frameworks/base` 里大量核心服务依然是 Java**，所以读懂 Java 面向对象是通往 Framework 的必经门票。

```java
// 接口（定规矩） + 实现类（干活）
public interface OnClickListener {
    void onClick();
}

public class Button implements OnClickListener {
    private static int sTotal = 0;   // static：全类共用一份
    private final String mLabel;     // final：赋值后不可改

    public Button(String label) {
        this.mLabel = label;
        sTotal++;
    }

    @Override
    public void onClick() {
        System.out.println("点击了：" + mLabel);
    }
}
```
- **面向对象三大特征**：**封装**（`private` 藏细节暴露方法）、**继承**（`extends` 复用扩展）、**多态**（父类/接口引用指向不同子类，运行时走各自重写方法）。
- **异常处理**：`try { ... } catch (IOException e) { ... } finally { /* 必执行，释放资源/解锁！ */ }`。
- **泛型 `<T>`**：如 `List<String>`，编译期就防住把数字误塞进字符串列表。
- **连接 Framework**：后面第 7 课进阶讲 `HashMap`、四种引用、`volatile` 和线程池，无缝衔接！

---

### 第 B4 课：四大组件之首：`Activity` 生命周期与 `Intent` 跳转
`[基础]` `[核心]` `[高频]`

#### 一句话大白话
`Activity` 就是手机上的**一张完整页面**（如微信聊天列表页、设置页）。它从出生到销毁要按顺序经历 **7 个生命周期回调**。

```text
启动：onCreate() → onStart() → onResume()   ← 此时页面可见且能点！
切走：onPause()  → onStop()                 ← 被别的页面挡住或按了 Home
切回：onRestart() → onStart() → onResume()
关闭：onPause()  → onStop()  → onDestroy()  ← 页面彻底销毁
```
- **页面跳转与传参（`Intent`）**：
```kotlin
// 显式跳转（指明目标页面）
val intent = Intent(this, DetailActivity::class.java).apply {
    putExtra("item_id", 42L)
}
startActivity(intent)

// 隐式跳转（只说动作，让系统找合适的 App，如打开网页）
startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://source.android.com")))
```
- **拿回传结果**：现代用 **`registerForActivityResult`**（替代已废弃的 `startActivityForResult`）。
- **旋转屏幕坑点**：横竖屏切换默认会销毁并重建 `Activity`！轻量临时数据存 `onSaveInstanceState` / 业务状态放 `ViewModel`（第 B15 课）。
- **连接 Framework**：这些回调全由 `ATMS` 经 `ClientTransaction` 遥控 `ActivityThread` 触发（见第 23 课 & 走读 3）！

---

### 第 B5 课：传统 UI 布局：XML 常用控件、`ConstraintLayout` 与 `ViewBinding`
`[基础]` `[核心]`

#### 一句话大白话
虽然 Compose 是新趋势，但老项目、系统 App（如 Settings/Launcher）里仍满是 **XML 布局**。把它想成“用标记语言画家具摆放图”。

- **4 大基础容器**：`LinearLayout`（排排坐）、`FrameLayout`（叠罗汉）、`RelativeLayout`（老式相对定位）、**`ConstraintLayout`**（现代推荐，用约束把控件连成一张**扁平**网，减少嵌套卡顿！）。
- **单位避坑（面试必问）**：
  - **`px`**：物理像素点（直接写死在小屏大屏会大小错乱，别用！）；
  - **`dp`**：密度无关像素，管**宽/高/间距**（不同分辨率屏幕物理尺寸一致）；
  - **`sp`**：缩放无关像素，专门管**文字大小**（会跟着系统“调大字体”设置一起缩放！）。
- **`ViewBinding`（替代 `findViewById`）**：在 `build.gradle.kts` 打开 `buildFeatures { viewBinding = true }`，自动生成带类型且空安全的绑定类，省心防崩。
- **连接 Framework**：XML 最终被 `LayoutInflater` 反射变成 `View` 对象树，交 `ViewRootImpl` 走 `measure → layout → draw`（第 29 课）！

---

### 第 B6 课：长列表神器：`RecyclerView` 完全上手
`[基础]` `[核心]` `[高频]`

#### 一句话大白话
朋友圈几万条动态如果一次性全创建 `View`，内存直接爆掉！**`RecyclerView`** 像电影胶片：**屏幕上能看 8 条就只造 10 个框，滑出去的框洗干净换新字滚回下面复用**。

- **三件套**：① `LayoutManager`（决定竖排/横排/网格）；② `ViewHolder`（缓存每一项里面的 `TextView/ImageView`）；③ `Adapter`（`onCreateViewHolder` 造空框，`onBindViewHolder` 填数据，`getItemCount` 报总数）。
- **局部刷新神器 `ListAdapter + DiffUtil`**：别再粗暴调用 `notifyDataSetChanged()` 全量闪屏重绘！`DiffUtil` 自动对比新旧列表只刷新变了的那一行，丝滑又省电。
- **性能铁律**：**绝不在 `onBindViewHolder` 里做磁盘读写、正则大解析或频繁 `new` 大对象**，否则滑起来必掉帧（第 67 课详解四级缓存）。

---

### 第 B7 课：页面碎片与导航：`Fragment` 与 Jetpack Navigation
`[基础]` `[核心]`

#### 一句话大白话
现在主流 App 常采用“**一个 `Activity` 外壳 + 多个 `Fragment` 页面碎片**”（比如底部 4 个 Tab 切换）。

- **经典大坑（必防！）**：`Fragment` 自己的生命周期比它的 **View 生命周期更长**（回退栈里的 Fragment 会销毁 View 但保留对象）。因此在 `Fragment` 里观察数据时，**务必使用 `viewLifecycleOwner`**（别用 `this`），防止 View 重建后重复订阅和内存泄漏！
- **页面跳转管理**：
  - 传统/老项目：**Jetpack Navigation 2.x**（`NavController` + `NavGraph`）；
  - **2026 新项目首选：Jetpack Navigation 3（`Nav3`）**——专为 Compose 设计，把回退栈交还给开发者自己持有（基于 `SnapshotStateList<T>` 状态列表 + `@Serializable` 类型安全路由键，配合 **`NavDisplay` + `entryProvider`**），`add()` 压栈、`removeLastOrNull()` 出栈，清晰直观且天然适配 Compose Multiplatform 与自适应分栏！

---

### 第 B8 课：现代 UI 新主流：`Jetpack Compose` 入门（2026 标配）
`[基础]` `[核心]`

#### 一句话大白话
老 View 是**“命令式”**（你手动喊：`textView.text = "2"`）；**Compose 是“声明式”**（你只写 `UI = f(数据)`——数据从 1 变 2，框架自动重画变了的那一小块！）。

```kotlin
@Composable
fun CounterCard() {
    // remember + mutableStateOf：记住状态，值一变自动触发局部重组（Recomposition）！
    var count by remember { mutableStateOf(0) }
    Column(modifier = Modifier.padding(16.dp)) {
        Text(text = "已点击：$count 次")
        Button(onClick = { count++ }) { Text("点我 +1") }
    }
}
```
- **常用排版积木**：`Column`（竖排）、`Row`（横排）、`Box`（叠放）、`LazyColumn`（Compose 版高性能长列表，替代 `RecyclerView`！）。
- **状态提升（State Hoisting）**：让子组件无状态，把 `count` 和 `onIncrement` 回调提给父组件或 `ViewModel`，更好复用与测试。
- **连接 Framework**：Compose 底层最终仍运行在原生窗口与 `RenderNode/Skia` 渲染管线上（见第 57 课对比 View / Compose / Flutter）。

---

### 第 B9 课：资源、主题、深浅色与多语言/大屏适配
`[基础]`

#### 一句话大白话
别把中文文案和颜色值硬写死在代码里！抽到 `res/` 资源文件夹后，换语言、换深浅色、适配平板折叠屏全都自动生效：

- `res/values/strings.xml`（默认） / `values-en/strings.xml`（英文） / `values-night/colors.xml`（深色模式） / `layout-sw600dp/`（平板大屏）。
- **Material 3 主题** + 动态取色；
- **Edge-to-Edge（边到边显示，现代强制趋势！）**：内容铺满到状态栏和手势条底下，然后用 **`WindowInsets`**（如 `padding(WindowInsets.systemBars)` 或 `ViewCompat.setOnApplyWindowInsetsListener`）给按钮留出安全避让距，防被刘海和键盘挡住！
- **连接 Framework**：系统 OEM 的 **`RRO`**（第 6 课）正是靠覆盖这些资源 ID 给系统换肤；避让区对应 `WMS Insets`（第 32 课）。

---

### 第 B10 课：运行时权限与常用系统交互（通知 / 选图 / 弹窗）
`[基础]` `[核心]`

#### 一句话大白话
涉及隐私的能力（相机、定位、麦克风、Android 13+ 发通知），**光在 Manifest 写一行不够**，必须在真正用到时弹窗请用户点头！

- **危险权限标准 3 步**：① Manifest 声明 `<uses-permission>`；② 用 `ContextCompat.checkSelfPermission` 查有没有；③ 没有就用 `registerForActivityResult(RequestPermission())` 发起请求（被拒两次后引导去设置页）。
- **现代省心方案**：选用户相册照片直接拉起系统 **`Photo Picker`**（**免申请任何存储权限！** 更隐私合规）。
- **通知（Notification）**：Android 8+ 必须先建 **通知渠道（Channel）**，Android 13+ 必须先申请 `POST_NOTIFICATIONS` 权限。
- **轻重提示选择**：`Toast`（短提示不拦截操作） / `Snackbar`（底部带撤销按钮） / `AlertDialog`（强确认弹窗）。

---

### 第 B11 课：后台组件：`Service`、`BroadcastReceiver`、`ContentProvider`、`WorkManager`
`[基础]` `[核心]`

#### 一句话大白话
App 不光有界面，还要放歌、听网络断连、给别的 App 共享数据、或者定时备份——这 4 位分工明确：

| 组件 | 什么时候用？ | 现代避坑铁律 |
| --- | --- | --- |
| **`Service`** | 后台放音乐、导航定位、持续下载 | 长时间运行必须升级为带通知的**前台服务（声明具体 `foregroundServiceType`！）** |
| **`BroadcastReceiver`** | 听系统/内部广播（电量低、屏幕亮灭） | Manifest 里必须显式写 **`android:exported="true/false"`**；尽量用动态注册 |
| **`ContentProvider`** | 跨 App 规范共享结构化数据 | 平时读系统相册/联系人用 **`ContentResolver`** 即可 |
| **`WorkManager`** | **可靠后台延迟/周期任务首选！**（如“连上 Wi-Fi 且充电时上传日志”） | 重启手机也不会丢，底层自动按版本选 `JobScheduler` |

- **连接 Framework**：第 25 课带你揭秘这三大组件的 `AMS` 调度与 Android 14 新广播队列！

---

### 第 B12 课：本地数据存储：`DataStore`、`Room` 数据库与分区存储
`[基础]` `[核心]`

#### 一句话大白话
App 关掉再开不想数据全丢，按数据大小选 3 种“抽屉”：

1. **轻量配置（深色开关、用户 ID）→ `Jetpack DataStore`**：现代官方用来取代老 `SharedPreferences`（老 SP 的 `commit()` 阻塞、`apply()` 甚至可能拖慢退出引发 **ANR**！）；`DataStore` 基于协程异步安全。
2. **结构化数据（笔记、聊天记录、缓存列表）→ `Room` 数据库**：SQLite 的编译期类型安全封装，核心三件套：`@Entity`（表结构）、`@Dao`（增删改查方法）、`@Database`（库入口），查询直接返回 `Flow<List<Note>>` 改完表界面自动刷新！
3. **文件存储**：私有文件放 `context.filesDir` / `cacheDir`（**免权限，卸载自动清**）；公共相册下载目录走 **`MediaStore`**（遵循 **Scoped Storage 分区存储**，第 27 课讲底层 `FUSE`）。

---

### 第 B13 课：网络请求与 JSON 解析：`OkHttp` + `Retrofit`
`[基础]` `[核心]`

#### 一句话大白话
App 绝大部分内容都从服务器拉回来。**`OkHttp`** 是干苦力的快递货车，**`Retrofit`** 是把接口写成清爽 Kotlin/Java 方法的“下单前台”！

```kotlin
interface ApiService {
    @GET("users/{id}")
    suspend fun getUser(@Path("id") id: Long): UserDto  // 配合协程自动异步！
}
```
- **核心流程**：`OkHttpClient`（配超时、统一加 Token 的 `Interceptor` 拦截器、日志拦截器）→ 交给 `Retrofit` + JSON 转换器（`kotlinx.serialization` / `Gson` / `Moshi`）→ 直接返回强类型数据类。
- **常见坑点**：① 别在主线程发同步网络请求（直接抛 `NetworkOnMainThreadException`！）；② Android 9+ 默认禁止不加密的明文 **`http://`**，正式接口必须用 **`https://`**；③ 做好断网、超时、非 200 状态码的异常兜底 `try/catch`（或 `Result` 包装）。

---

### 第 B14 课：异步编程实战：线程、`Handler` 用法与协程 / `Flow`
`[基础]` `[核心]` `[高频]`

#### 一句话大白话
**Android 铁律：耗时的活（网络、数据库、大文件）不准放主线程干，改 UI 必须切回主线程！**

- **演进史**：早年用 `Thread` + `Handler` 或早已废弃的 `AsyncTask`（易漏内存），现在新项目统一用 **Kotlin 协程 + `Flow`**：
```kotlin
// 在 ViewModel 里发起异步请求：页面销毁时 viewModelScope 自动取消，绝不泄漏！
viewModelScope.launch {
    val data = withContext(Dispatchers.IO) { repo.fetchRemote() } // 切 IO 线程
    _uiState.value = UiState.Success(data)                        // 回主线程改 UI！
}
```
- **三大调度器记住**：`Dispatchers.Main`（更新 UI）、`Dispatchers.IO`（网络/读写文件/DB）、`Dispatchers.Default`（重计算/排序/JSON 大解析）。
- **连接 Framework**：协程切回 `Main` 底层依然是往主线程 `Looper/Handler` 队列丢消息（第 21 课 & 走读 4）！

---

### 第 B15 课：现代 App 架构：`MVVM / MVI`、`ViewModel` 与 `Hilt`
`[基础]` `[核心]`

#### 一句话大白话
新手常把网络、数据库、点击全塞进一个 `Activity`，写到 2000 行改一行崩三处。现代架构把职责切干净：**单向数据流（UDF）**！

```text
Compose / Activity (只管画界面 + 把点击告诉 ViewModel)
   ↓ 用户事件 (Event)         ↑ 只读 StateFlow<UiState>
ViewModel (持有 UI 状态、调协程；旋转屏幕绝不销毁！)
   ↓
Repository (决定读本地 Room 还是拉远程 Retrofit)
   ↓
DataSource (Room DAO / Retrofit Api / DataStore)
```
- **`Hilt` 依赖注入（概念秒懂）**：以前 `ViewModel` 需要 `Repository`，`Repository` 需要 `Api` 和 `Dao`，全靠手写 `new` 一串传下去；加 `@HiltViewModel` + `@Inject`，框架自动帮你组装好递过来，换测试假数据也超方便！

---

### 第 B16 课：图片加载、动画与多媒体基础（`Coil` / `Glide` / `Media3` / `CameraX`）
`[基础]`

#### 一句话大白话
千万别自己用 `BitmapFactory` 裸加载网上 4K 大图——**三张就能把内存撑爆 OOM**！用成熟的开源/官方轮子：

- **图片加载**：Kotlin/Compose 常用 **`Coil`**，经典 View 常用 **`Glide`**（自动帮你做**内存 → 磁盘 → 网络三级缓存**、按控件真实尺寸压缩下采样、随页面生命周期暂停取消！）。
- **动画**：View 属性动画 `ObjectAnimator` / `ValueAnimator`；Compose 用 `animateDpAsState` / `AnimatedVisibility` 几行代码丝滑搞定。
- **视频播放**：统一用 **`Jetpack Media3 / ExoPlayer`**（支持 HLS/DASH/缓存/硬件解码）。
- **拍照扫码**：用 **`CameraX`**（屏蔽不同品牌手机相机碎片化大坑，底层封装 `Camera2`，见第 58 课）。

---

### 第 B17 课：`Gradle` 构建、签名、混淆（`R8`）与上架包 `AAB`
`[基础]` `[实战]`

#### 一句话大白话
写完代码怎么变成能发给别人装的正式安装包？全靠 **`Gradle`** 这位总包工头！

- **`build.gradle.kts`** 核心 4 项：`namespace`、`applicationId`（App 唯一身份证）、`minSdk`（最低兼容版本）、`targetSdk`（声明适配到哪代系统行为，很重要！）。
- **Version Catalog (`gradle/libs.versions.toml`)**：所有库版本集中管理在一个文件，告别各模块版本打架。
- **2026 构建新标准：`AGP 9.x`（搭配 Gradle 9+）**：① **内置 Kotlin（Built-in Kotlin）**，精简插件配置；② 全面切到**新版公开 DSL 接口**并移除旧 Variant API（统一用懒加载 `androidComponents {}`）；③ 若做 **KMP 跨端共享模块**，改用专用插件 `com.android.kotlin.multiplatform.library`；④ **R8** `-keepattributes` 优化更严格。
- **`debug` vs `release`**：`debug` 调试包不混淆可断点；`release` 正式包用自己的 **`.jks` 签名密钥**签好（**密钥千万别上传 Git，也别弄丢，丢了以后永远无法覆盖更新！**）。
- **`R8` 代码压缩混淆**：删掉没用的代码资源、把类名方法名改成 `a/b/c` 防轻松反编译（注意给反射/JSON 模型类加 `@Keep` 或混淆规则 `-keep`）。
- **`APK` vs `AAB`**：直接发给朋友装选 `.apk`；上架 Google Play 用 `.aab`（按用户机型只下需要的资源和 `.so`，省下载流量）。
- **连接 Framework**：AOSP 系统源码里改用 **`Soong / Android.bp`** 构建（第 5 课），概念相通！

---

### 第 B18 课：App 调试与性能自检工具（Android Studio 内置）
`[基础]` `[实战]`

#### 一句话大白话
学会下面 5 个工具，遇到 App 闪退、画面歪了、接口没回来、内存一直涨，再也不靠狂写 `Log.d` 瞎猜：

1. **Logcat**：按 `package:mine level:error` 精准过滤自己 App 报错，第一时间看堆栈末尾的 `Caused by:`。
2. **断点调试（Debugger）**：点行号左侧打红点 → 点小虫子运行 → 单步步入/步过看变量实时值。
3. **Layout Inspector**：实时透视手机当前界面的 **3D View 层级树**，查嵌套过深、被透明层挡住、边距偏差。
4. **App Inspection**：可视化直接查看手机里的 **Room/SQLite 数据库表**、网络请求参数/响应体、以及 `WorkManager` 任务状态！
5. **Profiler + `LeakCanary`**：开发期挂上 **`LeakCanary`**（一行依赖，零代码），哪个 `Activity/Fragment` 关了还漏内存，通知栏直接给你弹出完整引用链！

---

### 第 B19 课：常见坑、安全合规与自动化测试基础
`[基础]`

#### 一句话大白话
上线之前守住这 **3 条底线**，少背 80% 线上事故锅：

1. **5 大高频内存泄漏元凶**：① `static` 静态变量持有 `Activity/Context`；② 非静态内部类 `Handler` 跑延迟任务；③ 注册监听/广播/EventBus 忘了反注册；④ 单例误传 `Activity` 而没传 `applicationContext`；⑤ 未关闭的游标/流或忘了取消的协程。
2. **安全与合规底线**：**绝不把私钥/AppSecret 硬编码进客户端**；用参数化查询防 SQL 注入；敏感信息加密存放；遵守隐私合规（**用户同意隐私政策前，绝不偷偷采集设备 ID/位置/装机列表！**）。
3. **质量自测两板斧**：纯业务计算（如 `ViewModel`/工具类）用 **`JUnit + Mockito / Turbine`** 写本地单元测试（毫秒级跑完）；关键界面流程用 **`Espresso` / Compose UI Test** 验证。

---

### 第 B20 课：【毕业过渡课】完整「待办记事本 App」& 无缝切入 Framework 对照表
`[基础]` `[实战]`

#### 一句话大白话
把 B1～B19 学的全部串起来，做一个最小但五脏俱全的 **「待办记事本 App」**：
- **功能闭环**：① `Compose` / `RecyclerView` 列表 + 新增/完成/删除；② `Room` 本地持久化（杀进程不丢）；③ `DataStore` 记住深色主题偏好；④ `ViewModel + StateFlow` 单向数据流；⑤ `WorkManager` 提醒未完成任务；⑥ 模拟一次 `Retrofit` 云同步；⑦ 挂上 `LeakCanary` 验证零泄漏！

#### 过渡总桥：你写的每一行 App 代码 ↔ 背后的 Framework 大课
| 你在 App 里刚用到的东西 | 背后对应的 Framework / 系统原理课 |
| --- | --- |
| 点 ▶ 安装并启动 App | `PMS` 安装（第 24 课）+ `Zygote`/`ATMS` 启动（第 18、23 课） |
| `Activity` 7 个生命周期回调 | `ClientTransaction` 与 `ActivityThread`（第 23 课 & 走读 3） |
| `Intent` 跨页 / `startService` / 广播 | `Binder` 一次拷贝与 `AMS` 调度（第 19～20、25 课） |
| 协程切主线程 / `Handler` | `Looper` + `epoll` + `SyncBarrier`（第 21 课 & 走读 4） |
| `ConstraintLayout` / `Compose` 掉帧 | `VSync` + `Choreographer` + `SurfaceFlinger`（第 29、33、35 课） |
| 弹窗 `Dialog` / 键盘遮挡 / 全面屏避让 | `WMS`、`Window Token`、`Insets`、`IMMS`（第 31～32、67～68 课） |
| `Room` / `MediaStore` 读写慢 | `vold` + 分区存储 `FUSE`（第 27 课） |
| `Logcat` / 卡顿 / `LeakCanary` | `traces.txt`、`Tombstone`、`Perfetto`、`hprof`（第 40～46 课） |

> 🎉 **完成阶段零，你已经具备扎实的现代 Android 开发基础！** 现在正式踏入 **「阶段一：第 1 课」**，从 App 开发者跃迁为看透整座系统的 **Android Framework 工程师**！

---
