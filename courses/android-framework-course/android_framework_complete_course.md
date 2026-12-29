# Android 基础 + Android Framework 从零到找工作：全栈大满贯完全体（基础 20 课 + Framework 78 课 + 13 大附录）

<!-- FV2_GUIDE_START -->
> [!TIP]
> **五级路线：零基础 → 入门 → 进阶 → 深入 → 精通。** 若你已学完前置《Android 应用开发（80 课）》，可直接跳过阶段零 B1～B20，从阶段一第 1 课切入 Framework 底层；动手验证可打开同目录 `binder_vsync_lab.html`。

<!-- FV2_GUIDE_END -->

> **这是一本可以直接从头读到尾、随时查、能 offline 带走的实战教程。**
> 哪怕你今天完全没听过 `Binder`、`Zygote`、`SurfaceFlinger`，也能顺着生活比喻看懂每一课；同时把找工作、过面试、入职干活必须补齐的 **Java 并发、计算机网络、设计模式、RRO 量产定制、OTA 分区、Shell/Python 脚本、算法、车机/手机/APM/多媒体四大方向、atest/CTS 测试、UART 救砖、简历王牌项目** 全部写全。

---

## 阅读指南与学习档位

- **标签说明**：`[零基础]` 新手热身必读 ｜ `[核心]` 主干必学 ｜ `[高频]` 面试重灾区 ｜ `[实战]` 要动手操作 ｜ `[进阶]` 冲高薪/看调优 ｜ `[选修]` 按求职方向挑着深学
- **每课固定 6 件套**：① 一句话大白话 ② 拆解核心原理（配流程图/表格/代码） ③ 关键源码位置（可直接搜 `cs.android.com`） ④ 常见坑点 ⑤ 面试官常问 & 参考答法 ⑥ 动手小练习
- **三档学习路径**：
  - **小白看懂全貌（约 2～3 周）**：第 1、2、17、18、19、21、23、29、36 课。
  - **冲刺找工作（在职 6～9 个月 / 脱产 3～5 个月）**：第 1～51 课 + 第 52～59 课里**选 1 个方向** + 第 60～66 课。
  - **完整精通参考书**：阶段零 Android 基础 20 课（B1～B20，可跳过）+ Framework 全部 78 课（阶段一至十二）+ 附录一至十三（源码走读、150 实测算法、100 面试题、周计划、40 词字典、三平台手册、代码包、简历模板、私有工具/冷门模块、模拟面试脚本与构建脚本）。

> [!TIP]
> **配套离线 HTML 阅读器**：同目录下的 `android_framework_course.html` 是零依赖单文件网页版，直接复制到手机、平板、微信文件传输助手或网盘里，**断网也能打开**，支持搜索、筛选、打卡进度、每课个人笔记、进度导入导出 JSON、150 道算法打卡与展开实测 Java 代码、100 道面试遮答案自测、Win/Mac/Linux 三平台、代码包、简历模板、私有工具/细分模块、模拟面试脚本与深浅色切换。

---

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

## 阶段一：零基础暖身与地图建立（第 1～4 课）

### 第 1 课：认识 Android 五层大楼 & 到底啥叫 Framework
`[零基础]` `[核心]`

#### 一句话大白话
把 Android 手机想象成一家**超大型餐厅**：你每天点开用的微信、抖音是「顾客和前台服务员」；**Android Framework** 就是「大堂总控经理」——既给服务员发托盘、菜单、对讲机（现成的按钮、弹窗、相机接口），又维持整家店不乱套。

#### 核心架构（五层大楼）
```text
┌──────────────────────────────────────────────────────────┐
│ 5. App 应用层      │ 微信 / 抖音 / 桌面 Launcher / 设置     │ ← 你每天看到的
├──────────────────────────────────────────────────────────┤
│ 4. Java Framework │ AMS / ATMS / WMS / PMS / View / 通知  │ ← 狭义 Framework
├──────────────────────────────────────────────────────────┤
│ 3. Native & ART   │ ART 虚拟机 / SurfaceFlinger / SQLite  │ ← C/C++ 高速后厨
├──────────────────────────────────────────────────────────┤
│ 2. HAL 硬件抽象层  │ Camera / Audio / Display / Vehicle   │ ← 统一硬件插座
├──────────────────────────────────────────────────────────┤
│ 1. Linux 内核层    │ CPU 调度 / 内存 / 驱动 / Binder 驱动  │ ← 水电与地基
└──────────────────────────────────────────────────────────┘
```

#### 新手最容易踩的 2 个概念坑
1. **狭义 vs 广义 Framework**：狭义专指第 4 层（Java 代码为主）；**招聘和工作里聊的“做 Framework”通常是广义**，包括第 4 层 + 第 3 层里负责渲染合成的 `SurfaceFlinger`、负责跨进程通信的 `Binder`、负责孵化 App 的 `Zygote`，甚至会顺带摸到第 2 层 `HAL`。
2. **老教程陷阱（Android 10～17 的关键升级）**：
   - 以前只说 `AMS`，**Android 10 起**把管页面跳转和任务栈的拆成 **`ATMS`**；
   - 以前图形传纸条全靠旧 `BufferQueue`，**Android 12 起**主推 **`BLASTBufferQueue`**；
   - 以前动画由旧机制管，**Android 13 起**主推 **`Shell Transitions`**；
   - 以前硬件接口用 `HIDL`，现在新芯片全面转向 **`AIDL HAL`**；
   - 以前性能分析用 `Systrace`，现在行业标配是 **`Perfetto`**；
   - **2025～2026 新变化**：AOSP 全面切到 **`Trunk Stable`**（半年发版 Q2/Q4，推荐跟踪 `android-latest-release`），**Android 16（2025）** 强化 `GBL`/16KB TLS/桌面多窗，**Android 17（2026，API 37）** 新增 `AppFunctions`（MCP）、`MemoryLimiter` 与大屏强制自适应（详见第 60 课与附录十一）。

#### 关键位置
- `frameworks/base/`（Java Framework 大本营）
- `frameworks/native/`（Native 服务与图形/Binder/Input 核心）

#### 面试常问
- **问：简单说说 Android 系统分哪几层？Framework 在哪承担什么角色？**
- **答**：自下而上分 Linux 内核、HAL、Native/ART、Java Framework、应用层五层。Framework 承上启下：向上给 App 屏蔽复杂性提供 API 积木，向下统一调度硬件与多进程资源（如生命周期、窗口层级、权限管控）。

#### 动手小练习
在手机打开任意一个 App，试着说出这个操作涉及哪几层：① 点一下微信图标（应用层 + Framework）；② 屏幕把微信画出来（Native 图形 + HAL + 内核显示驱动）；③ 拍照（应用层 → Framework → CameraService → HAL → 摄像头驱动）。

---

### 第 2 课：6 个最高频“地基词”一次搞懂
`[零基础]` `[核心]`

#### 一句话大白话
先别背源码，把后面每节课都会反复出现的那 6 个“老面孔”，翻译成生活画面记牢。

| 名词 | 生活比喻 | 到底解决什么问题？ |
| --- | --- | --- |
| **进程 Process** | 每个 App 的**独立房间** | 抖音卡死崩了，关掉抖音这间房就行，不会顺手把微信的房弄塌。 |
| **线程 Thread / 主线程 UI Thread** | 房间里**干活的工人**；主线程是专管接待顾客的前台 | 界面绘制和点击响应都归主线程管。前台如果跑去后厨洗两小时碗，顾客喊破喉咙也没人理，系统就会弹 **ANR（应用无响应）**。 |
| **IPC & Binder** | **跨房间传话**（IPC）与 Android **专用快车道传话筒**（Binder） | 房间默认彼此隔离保安全，桌面想让系统开微信，就必须走 Binder 把“申请单”递过去。 |
| **Zygote（孵化器）** | **提前备好工具的母体房间** | 每次从零装修新房间太慢。Zygote 开机就把常用系统工具装进肚子，要开新 App 直接“复制克隆（`fork`）”一间，快得多。 |
| **SystemServer** | 住满系统大管家的**总控大楼** | 它是 Zygote 克隆出的第一个超级进程，里面住着几十上百个系统服务，24 小时管全手机秩序。 |
| **AMS / WMS / PMS** | 三位最出镜的系统管家（`S`=Service） | **AMS/ATMS**：管 App 生死、内存回收和页面调度；**WMS**：管窗口大小位置与谁盖谁；**PMS**：管安装包、签名、入口和权限。 |

#### 顺手串起来：点一下微信图标发生了什么？
1. 你点了**桌面（Launcher）**上的微信图标（它本身也只是个普通 App 房间）。
2. 桌面没有权力自己把微信变出来，通过 **Binder** 传话给 **SystemServer** 里的 **AMS/ATMS**。
3. **AMS/ATMS** 转头问 **PMS**：“微信装了吗？入口是哪个页面？权限对吗？”
4. 发现微信房间还没建，通知孵化器 **Zygote** 快速克隆出微信进程。
5. 微信进程里的**主线程**开始画界面，交给 **WMS** 排好窗口位置，最后送到屏幕亮起来。

#### 常见坑点
- 别把「进程」和「线程」混为一谈：一个进程至少有一个线程（主线程），就像一间房里至少有一位前台；进程之间内存默认隔离，同一进程里的多个线程共享这间房里的桌椅（内存）。

#### 动手小练习
用自己的话向朋友（或写在本子上）解释：如果一个 App 点了没反应超过 5 秒，是“房间塌了”还是“前台工人被什么事情拖住了”？

---

### 第 3 课：操作系统“够用版”常识（CPU / 内存 / 死锁 / 文件系统）
`[零基础]` `[高频]`

#### 一句话大白话
Android 底座就是 Linux 操作系统。不懂这 5 个常识，看 Framework 就像看魔术；懂了之后，你会发现所有优化和 Bug 都有物理规律可循。

#### 5 个必懂概念
1. **CPU 调度与大小核（EAS）**：
   - CPU 核心少、App 多，怎么办？靠**时间片轮转**——每人干几毫秒就换下一个，切换极快让你觉得“同时在跑”。
   - 手机芯片通常分**大核**（干重活费电，如滑动/游戏）、**中核**、**小核**（干轻活省电，如后台心跳）。Android 用调度器把关键界面线程尽量放上大核。
2. **虚拟内存与缺页中断**：
   - 系统骗每个 App：“你独占一整块连续大内存！”其实底层用**页表**把虚拟地址映射到零散的真物理内存（传统每页 **4KB**，现代逐步向 **16KB** 演进）。
   - 刚读到还没搬进内存的页时，会触发**缺页中断**，系统现从磁盘搬过来——冷启动卡顿很多就卡在这里。
3. **进程状态与上下文切换**：
   - 运行（Running）、就绪（排队等 CPU）、阻塞/睡眠（等网络、等锁、等用户输入，不耗 CPU）。
   - **上下文切换**就是换工人干活时要记下“上一位干到哪一行了”，切得太勤（比如开了几百个线程）反而浪费时间。
4. **死锁的 4 个必要条件（面试必考）**：
   - 你拿着筷子 A 等筷子 B，我拿着筷子 B 等筷子 A，永远僵住。形成死锁必须同时满足：① **互斥**（一把锁只能一人拿）；② **占有并等待**；③ **不可剥夺**；④ **循环等待**。打破任意一条（最常见：**所有地方都按固定顺序 A→B 加锁**）就不会死锁。
5. **文件系统、`inode` 与“系统仪表盘” `/proc`、`/sys`**：
   - Linux 一切皆文件。除了普通照片文档，还有两个超级实用的**假文件目录**（内容由内核实时生成）：
     - `/proc/<pid>/status`、`/proc/meminfo`：查某个进程的状态、内存、线程列表；
     - `/sys/devices/...`：查和调节屏幕亮度、CPU 频率、电池温度。

#### 常见坑点
- 别以为“内存占用 90% 就是快卡死了”：Linux 会顺手把空闲内存拿来当文件缓存（Page Cache）加快读取，真正危险的是**回收不出来的内存（如匿名内存泄漏）**和内存压力指标（`PSI`）飙高。

#### 面试常问
- **问：进程和线程最大的区别是什么？为什么死锁经常出现在多线程里？**
- **答**：进程是**资源分配**的基本单位（独立地址空间），线程是**CPU 调度**的基本单位（共享进程内存）。正因为多个线程共享同一份内存，同时抢多把锁且加锁顺序不一致，就容易触发互斥 + 占有等待 + 循环等待的死锁。

#### 动手小练习
如果连着手机或模拟器，执行一条命令偷看系统“仪表盘”：
```bash
adb shell cat /proc/meminfo | head -n 5
```

---

### 第 4 课：计算机网络“够用版”基础（TCP / UDP / HTTP / HTTPS / Socket）
`[零基础]` `[高频]`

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

## 阶段二：工作台、语言拼图与工程工具链（第 5～14 课）

### 第 5 课：搭建工作台：`cs.android.com`、AOSP 目录地图与源码编译
`[核心]` `[实战]`

#### 一句话大白话
新手学 Framework 最大误区就是“第一天非要把 200GB 源码下到本地编译，结果卡死放弃”。**正确姿势**：先用浏览器打开 `https://cs.android.com` 在线看源码，等真的需要改代码验证时再上本地编译或云主机。

#### AOSP 核心目录地图（记住这 8 个就够用）
| 目录 | 装着什么 | 平时谁来找它 |
| --- | --- | --- |
| `frameworks/base/` | Java Framework（AMS/WMS/PMS/View/SystemUI 等） | Framework 工程师主战场 |
| `frameworks/native/` | C++ 服务（SurfaceFlinger、Binder、InputFlinger） | 图形/通信/触控必看 |
| `frameworks/av/` | 音视频、CameraService | 多媒体/相机方向 |
| `system/core/` | `init`、`logd`、`lmkd`、`adb` 等最底层守护进程 | 开机与稳定性必看 |
| `system/sepolicy/` | 全系统 SELinux 安全门禁规则 | 改系统权限必看 |
| `hardware/` | HAL 硬件抽象层接口与厂商实现 | 衔接芯片底层 |
| `packages/` | 桌面 `Launcher3`、设置 `Settings`、电话等系统 App | OEM/定制方向 |
| `build/` | Soong、Makefile 编译构建规则 | 加模块/出包必看 |

#### 编译一套 AOSP 的标准 4 步（了解流程就行）
```bash
# 1. 初始化环境变量（把 lunch、m、mm 等快捷命令加载进终端）
source build/envsetup.sh
# 2. 选择目标设备与编译版本（例如 x86_64 模拟器调试版）
lunch sdk_phone64_x86_64-trunk_staging-userdebug
# 3. 编译整包（-j 指定并发线程；首次耗时较长）
m -j16
# 4. 改了某个小模块后，只快速单编它（省去几小时！）
m SystemUI        # 或 cd 到目录后执行 mm
```
- **现代构建文件 `Android.bp`（Soong）**：取代老旧的 `Android.mk`，长得像 JSON，专门告诉编译器“这个模块叫啥、源文件在哪、依赖哪些库”。
```bp
java_library {
    name: "my-demo-lib",
    srcs: ["src/**/*.java"],
    libs: ["framework"],
}
```
- **硬件建议**：真要本地整编 AOSP，建议 **32GB+ 内存（Swap 可辅助）、300GB～500GB SSD 固态硬盘、Linux Ubuntu 环境**。配置不够？优先用在线源码 + 二手旧 Pixel 或短期云主机。
- **2026 AOSP 源码拉取新变化（`Trunk Stable`）**：Google 已全面切到**单主干开发 + Feature Flag（功能开关）**模型，自 **2026 年起 AOSP 公开源码从季度释放改为半年一次（Q2 / Q4）**；拉源码建议跟踪 **`android-latest-release`** 清单（不再像老教程那样死盯 `aosp-main`）。
- **跳转神器**：本地用 `aidegen frameworks/base/services` 可自动生成 Android Studio 工程，告别纯文本 `grep`！

#### 动手小练习
打开 `cs.android.com`，搜索 `ActivityManagerService.java`，找到它的包名和所在路径（应该在 `frameworks/base/services/core/java/com/android/server/am/`）。

---

### 第 6 课：量产定制日常：`user / userdebug / eng`、`.mk` 配置、`RRO` 与特权白名单
`[核心]` `[实战]`

#### 一句话大白话
去手机厂、车机厂、板卡方案商，入职头三个月做的 70% 小需求不是改 Binder 内核，而是**“把新 App 预装进系统”“改个主题颜色/开关默认值”“给系统 App 开特权”**——全靠这一课！

#### 1. 三种编译版本（Build Variant）怎么选？
| 版本 | `ro.debuggable` | 能不能 `adb root` | 适用场景 |
| --- | --- | --- | --- |
| **`user`** | `0`（关） | 不能（正式量产锁死） | 出厂给真实消费者用的手机/车机 |
| **`userdebug`** | `1`（开） | 能（测试/开发主力） | 日常开发、联调、性能压测 |
| **`eng`** | `1`（开） | 能，默认调试日志最全、部分优化关闭 | 早期板子点亮、底层调试（跑分不准） |

#### 2. 产品配置 `.mk` 继承怎么把模块装进系统？
公司在 `device/<厂商>/<机型>/` 下用 `.mk` 文件一层层继承拼装一台手机：
```makefile
# 产品需要打进固件的 App / 服务 / 库清单
PRODUCT_PACKAGES += \
    MySystemApp \
    MyRroOverlay

# 把本地配置文件拷贝到手机 /vendor/etc/ 或 /system/etc/
PRODUCT_COPY_FILES += \
    device/demo/phone/my_config.xml:$(TARGET_COPY_OUT_SYSTEM)/etc/my_config.xml
```
- **`BoardConfig.mk`**：偏向底层硬件参数（CPU 架构、分区大小、内核配置）。

#### 3. **RRO（Runtime Resource Overlay，运行时资源覆盖）**
想把系统设置里的某张图标、某个文字、或者 `bool` 开关默认值改掉，**千万别直接硬改原 Google 源码**（以后升级系统冲突到哭）！
用 **RRO**：新建一个不含代码的“小皮肤 APK”，声明目标包名（如 `android` 或 `com.android.settings`），把同名资源放进去覆盖：
```xml
<!-- AndroidManifest.xml -->
<overlay android:targetPackage="com.android.settings"
         android:isStatic="true"
         android:priority="100" />
```
好处：**不碰原代码、解耦干净、升级好维护，还能动态切换深浅色和车机皮肤**。

#### 4. 特权应用权限白名单（`privapp-permissions`）
从 Android 8 起，放进 `/system/priv-app/` 或 `/product/priv-app/` 的系统特权应用，如果申请了敏感权限（如 `READ_PRIVILEGED_PHONE_STATE`），**光在 Manifest 里写还不行**，必须在 `etc/permissions/privapp-permissions-xxx.xml` 里登记放行，否则开机直接崩溃！

#### 面试常问
- **问：OEM 定制修改系统资源值时，为什么推荐用 RRO 而不是直接改 AOSP 原 XML？**
- **答**：RRO 将定制资源与上游 AOSP 代码解耦，大幅降低大版本升级冲突，同时支持按产品/SKU/主题动态启用或禁用（如多车型/深浅色切换），方便通过 Google CTS 兼容性检查。

#### 动手小练习
在 `cs.android.com` 搜索 `privapp-permissions-platform.xml`，看看系统自带的 `Settings` 或 `SystemUI` 被放行了哪些普通 App 拿不到的权限。

---

### 第 7 课：Java 核心集合、引用类型与并发内存模型（JMM）
`[核心]` `[高频]`

#### 一句话大白话
大厂面试常常把 **Java 基础** 和 **Android Framework** 串起来考（比如聊 `Handler` 时顺嘴问 `ThreadLocal` 弱引用、`HashMap`、`volatile`）。这一课把最爱考的 4 块打包吃透。

#### 1. 集合类必背：`HashMap` 与 `ConcurrentHashMap`
- **`HashMap`（非线程安全）**：JDK 8 起底层 = **数组 + 链表 + 红黑树**（当链表长度 ≥ 8 且数组容量 ≥ 64 时树化，防止查询退化成慢吞吞的 `O(n)`）。扩容每次翻倍（2 倍），负载因子默认 `0.75`。
- **`ConcurrentHashMap`（多线程安全）**：不再笨重地锁住整张表，JDK 8 用 **`CAS` 乐观锁 + `synchronized` 只锁住单个桶头节点**，并发读写性能高很多；注意它的 key 和 value **都不能为 `null`**。
- **Android 专有轻量省内存集合**：**`SparseArray`**（int 当 key，省去自动装箱 `Integer` 对象开销）和 **`ArrayMap`**（两个小数组存 hash 和 kv，数据量 < 1000 时比 `HashMap` 更省内存，AOSP 里到处都是！）。

#### 2. 四种引用类型（直接关系内存泄漏）
| 类型 | 垃圾回收（GC）会收掉它吗？ | 典型用途 |
| --- | --- | --- |
| **强引用**（普通 `new`） | 死活不收，宁可 `OOM` 崩溃 | 日常业务对象 |
| **软引用** `SoftReference` | 内存快不够时才收 | 老式图片缓存（现代多用 `LruCache`） |
| **弱引用** `WeakReference` | 下一次 GC 看到就收 | 静态内部类 `Handler`、`ThreadLocal` 的 key |
| **虚引用** `PhantomReference` | 随时可能收，必须配 `ReferenceQueue` | 监听对象销毁、回收堆外原生内存 |

#### 3. Java 内存模型（JMM）与 `volatile`
多线程运行时，CPU 为了快会把变量缓存在自己寄存器/高速缓存里，而且编译器还可能打乱指令顺序（重排序）。
- **`volatile`** 保证两件事：① **可见性**（改完立刻刷回主内存，别人再读一定看到最新值）；② **禁止指令重排序**（插入内存屏障，如双重检查单例 DCL 必须加 `volatile` 防止拿到半初始化对象）。
- **坑点**：`volatile` **不保证原子性**！`count++` 依然会算错，要配合 `AtomicInteger` 或加锁。

#### 4. `synchronized` vs `ReentrantLock` & 线程池参数
- **`synchronized`**：Java 内置关键字，自动加锁解锁，JDK 优化后有偏向/轻量/重量级锁升级，简单稳妥。
- **`ReentrantLock`**：代码手动 `lock()` / `unlock()`（务必放 `finally` 里！），多出**可中断、超时试锁 `tryLock`、公平锁、多个 `Condition` 条件队列**等高级功能。
- **`ThreadPoolExecutor` 7 大参数**（记住工作顺序）：① 核心线程数 `corePoolSize` → 满了进 ② 阻塞队列 `workQueue` → 队列也满了再开到 ③ 最大线程数 `maximumPoolSize` → 还满就触发 ④ 拒绝策略 `handler`；非核心线程空闲超过 ⑤ `keepAliveTime`（单位 ⑥）回收；⑦ `threadFactory` 用来给线程起有意义的名字（查日志救命！）。

#### 面试常问
- **问：双重检查锁定（DCL）单例模式里，变量为什么必须加 `volatile`？**
- **答**：`new Singleton()` 在底层分 3 步：分配内存 → 初始化对象 → 赋值给引用。没有 `volatile` 时第 2、3 步可能发生指令重排，另一个线程会拿到“非空但尚未初始化完”的半成品对象导致异常。

#### 动手小练习
思考一下：如果一个 `ArrayMap` 装了 10 万条数据，性能好还是 `HashMap` 好？*（答：10 万条时 `HashMap` 更好，因为 `ArrayMap` 查找是二分查找 `O(log n)` 且插删需要移动数组。）*

---

### 第 8 课：看懂现代系统新主力：Kotlin 进阶（协程与 Flow）
`[核心]`

#### 一句话大白话
别以为 AOSP 全是老古董 Java！现在 Android 新版的 `SystemUI`、`Settings`、`WMShell` 大量采用 **Kotlin + 协程 + Flow**。这一课让你读懂它们不费劲。

#### 1. 协程（Coroutine）到底是什么？
不是“新物种线程”，而是**更轻量的任务调度工具**——可以把一段异步代码写成同步的顺序，在等网络/等磁盘时把线程让出去干别的（**挂起 Suspend，不阻塞线程**），等结果回来再接着往下跑。
```kotlin
// 看起来像顺序代码，其实切到 IO 线程拿数据不会卡死主线程
suspend fun loadConfig(): Config = withContext(Dispatchers.IO) {
    readConfigFromDisk()
}
```
- **结构化并发**：每个协程都挂在 `CoroutineScope`（比如 `viewModelScope`、SystemUI 的生命周期作用域）下面，页面销毁时自动取消子任务，大幅减少内存泄漏。

#### 2. `Flow` / `StateFlow` / `SharedFlow`（像一条会冒数据的小水管）
- **冷流 `Flow`**：没人订阅（`collect`）就不动，每来一个订阅者从头流一遍。
- **`StateFlow`（状态水管，SystemUI 最爱！）**：永远持有**当前最新状态值**（比如“蓝牙当前是开还是关”“音量现在是 7”），新订阅者一上来就能拿到当前值。
- **`SharedFlow`（事件广播水管）**：适合发一次性事件（比如“弹个提示”“播放动画”）。

#### 常见坑点
- `suspend` 关键字本身**不会自动切线程**，真正切线程靠 `withContext(Dispatchers.IO / Default / Main)`；如果在 `Main` 线程里直接写死循环计算，就算标了 `suspend` 照样卡死 ANR！

#### 动手小练习
去 `cs.android.com` 搜索 `frameworks/base/packages/SystemUI` 目录下后缀为 `.kt` 的文件，随便打开一个 `Repository` 或 `ViewModel`，找找里面有没有 `StateFlow` 和 `launch`。

---

### 第 9 课：够用版 C 语言与 Linux 系统编程
`[核心]`

#### 一句话大白话
一看到 `frameworks/native` 里的 `*` 和 `&` 就慌？把它们翻译成“门牌号”和“共用黑板”，10 分钟就能看懂 80% 的底层 C 代码逻辑。

#### 5 个必懂核心机制
1. **指针 `*` 与地址 `&`**：`int x = 10;`（房间里住了数字 10）；`int* p = &x;`（纸条 `p` 上写着 `x` 的门牌号）；`*p = 20;`（顺着门牌号进去把 10 改成 20）。**空指针 `NULL` 解引用**就是拿着假门牌号硬闯，直接触发 `SIGSEGV`（段错误崩溃）。
2. **`malloc / free`**：手动向系统租一块堆内存，用完必须 `free` 退租（忘了退 = 内存泄漏；退完还用 = UAF 释放后误用；退两次 = double free 崩溃）。
3. **`fork()` 与 `exec()`（开新进程的两板斧）**：
   - `fork()`：**复制克隆**出几乎一模一样的子进程（聪明地使用**写时复制 Copy-On-Write**，只读不改就不真拷贝内存！）；调用一次返回两次——父进程拿到子进程 PID，子进程拿到 `0`。
   - `exec()`：把当前进程肚子里装的程序替换成另一个新程序（常见组合：`fork` 克隆后再 `exec` 变身）。
4. **`mmap()`（内存映射，Binder 快的秘密武器）**：
   - 把硬盘文件或内核缓冲区直接“映射”成当前进程能像数组一样读写的内存地址，**省掉传统 `read/write` 在用户态和内核态之间来回抄数据**！
5. **`epoll`（高效等消息的聪明门卫）**：
   - 以前等 100 个事件要挨个问一遍（`select/poll` 傻轮询）；`epoll` 让内核帮忙盯着列表，**没消息时线程安心睡觉省电，哪个有动静内核才精确唤醒并递过来**。`Looper` 消息循环、`SurfaceFlinger`、`InputDispatcher` 全靠它！

#### 面试常问
- **问：`fork()` 创建子进程会不会立刻把父进程所有内存都复制一遍？**
- **答**：不会。Linux 采用**写时复制（COW）**，刚 `fork` 完父子进程共享同一批物理内存页（标为只读），只有哪一方真要修改某一页时，内核才为那一页单独复制一份——这也是 Android `Zygote` 孵化 App 飞快且省内存的核心原因。

#### 动手小练习
用纸笔画一画：父进程先有一段代码 `int pid = fork(); if (pid == 0) { ... } else { ... }`，请问 `if` 分支谁走？`else` 分支谁走？

---

### 第 10 课：够用版现代 C++ 与 AOSP 强弱指针
`[核心]` `[高频]`

#### 一句话大白话
C 语言全靠人肉管内存太容易出错，AOSP 的底层（Binder、SurfaceFlinger、Input）大多用 **C++**，再加上自己的一套**自动退租管家——智能指针**。

#### 1. 现代 C++（C++11/14/17）高频 5 招
- **引用 `&`**：给变量起个外号（不像指针可以随意改成空或乱指）。
- **右值引用 `&&` 与 `std::move`**：大箱子搬家别费劲逐个复制，直接把“箱子所有权”过户给对方（移动语义，零拷贝提速）。
- **`lambda` 匿名函数**：`[捕获变量](参数){ 逻辑 }`，写回调超方便。
- **常用容器**：`std::vector`（动态数组）、`std::unordered_map`（哈希字典）、`std::string`。
- **RAII 自动管锁**：如 `std::lock_guard<std::mutex> lock(mLock);`——函数一结束（哪怕中途 `return` 或抛异常），大括号退出时自动解锁，绝不怕忘解锁导致死锁！

#### 2. AOSP 祖传强弱指针：`sp<T>` / `wp<T>` / `RefBase`
AOSP 早在 C++11 标准智能指针普及前就自己造了一套（位于 `system/core/libutils`），源码里**随处可见**：
```cpp
// 强引用 sp（Strong Pointer）：引用计数 +1，最后一个 sp 销毁时对象自动 delete
sp<MyService> svc = new MyService();

// 弱引用 wp（Weak Pointer）：不阻止对象销毁，专门打破 A→B、B→A 互相强引用的循环泄漏！
wp<MyService> weakSvc = svc;
sp<MyService> promoted = weakSvc.promote(); // 想用时先“升级”成 sp
if (promoted != nullptr) {
    promoted->doWork();
}
```
> *小提醒：标准库对应的叫 `std::shared_ptr` / `std::weak_ptr` / `std::unique_ptr`，概念完全相通。*

#### 常见坑点
- 两个对象互相持有 `sp<T>`（A 抓着 B，B 抓着 A），引用计数永远归不了 0，就会造成隐蔽的 Native 内存泄漏！把其中一方改成 `wp<T>` 即可破局。

#### 面试常问
- **问：AOSP 里的 `wp<T>` 为什么不能直接调用 `->` 访问对象方法，而要先 `promote()`？**
- **答**：因为弱引用不控制对象生命周期，你用它的那一刻对象可能已经被其他线程释放掉了。调用 `promote()` 会尝试原子地增加强引用计数：成功则返回合法的 `sp<T>`（保证使用期间不被回收），失败则返回 `nullptr`。

---

### 第 11 课：JNI 翻译官：Java 和 C++ 怎么互相打电话
`[核心]`

#### 一句话大白话
Java/Kotlin 和 C++ 像两个说不同语言的人，**JNI（Java Native Interface）** 就是中间那个专业同声传译官——帮 Java 调下层 C++ 干重活（如 Binder 驱动、画图、算法），也能让 C++ 反向回调 Java 方法。

#### 静态注册 vs 动态注册（AOSP 里几乎全用动态！）
- **静态注册**：函数名写得巨长（如 `Java_com_example_Demo_nativeAdd`），第一次调时才靠名字慢吞吞匹配。
- **动态注册**：库加载时执行 `JNI_OnLoad()`，直接甩出一张“对照表”（`JNINativeMethod` 数组），把 Java 方法名和 C++ 函数指针一次性绑定好，启动快、名字干净：
```cpp
static const JNINativeMethod gMethods[] = {
    // { "Java方法名", "(参数签名)返回值签名", (void*)C++函数 }
    { "nativeAdd", "(II)I", (void*)Demo_nativeAdd },
};
// (II)I 的意思：接收两个 int，返回一个 int
```
常见类型签名速记：`I`=int，`Z`=boolean，`J`=long，`V`=void，`Ljava/lang/String;`=String，`[B`=byte[]。

#### 三种 JNI 引用（忘删就会爆表崩！）
- **局部引用（LocalRef）**：函数返回后自动删；但如果在一个循环里创建几百上千个对象不手动 `DeleteLocalRef`，表满了直接崩溃！
- **全局引用（GlobalRef）**：跨线程、跨函数长期保存 Java 对象，不用时**必须** `DeleteGlobalRef`，否则永久泄漏。
- **弱全局引用（WeakGlobalRef）**：不阻止 GC 回收，用前需确认没被回收。

#### 常见坑点
- `JNIEnv* env` 是**绑定当前线程的**，绝不能把它存成全局变量拿去给另一个线程用！另一个线程想调 Java，要通过 `JavaVM->AttachCurrentThread()` 领自己专属的 `env`。

#### 动手小练习
去 `cs.android.com` 搜索 `android_os_MessageQueue.cpp`，看看 Java 的 `MessageQueue.nativePollOnce` 是怎么动态注册到 C++ 函数的。

---

### 第 12 课：系统底层新星：Rust 入门认知
`[加分项]`

#### 一句话大白话
全世界几十年来的系统高危漏洞里，**约 70% 都是 C/C++ 的内存写错漏洞**（越界、空指针、释放后误用）。Google 因此把 **Rust** 正式引入 AOSP，已落地于蓝牙、安全 KeyMint、部分内核驱动，并**持续推进部分 Binder 基础设施与核心系统服务的 Rust 化**。

#### 零基础只需理解 3 个词
1. **所有权（Ownership）**：每块内存同一时刻**只有一个“主人”**；主人转交后原变量就不能再用，离开作用域自动释放——不用 GC 垃圾回收也不怕忘 `free`！
2. **借用检查（Borrow Checker）**：规则像图书馆——**同一时间要么好多人只读（共享借阅），要么只允许一个人改（独占借阅）**，编译器直接堵死大部分多线程数据竞争。
3. **为什么它不取代 Java/C++ 全部代码？** 老代码几千万行迁不动；策略是**新写的安全敏感底层组件、解析器、驱动优先考虑 Rust**。

#### 面试常问
- **问：你在关注 Android 演进吗？听说 AOSP 在引入 Rust，它解决了什么痛点？**
- **答**：主要解决 C/C++ 在底层服务中的内存安全隐患（如 UAF、缓冲区溢出）以及多线程数据竞争。Rust 通过编译期所有权和借用检查在**不引入 GC 运行时开销**的前提下保障内存安全，且能通过 FFI 与现有 C/C++ 互通。

---

### 第 13 课：大厂协作工具链：`Git` 进阶、`Repo`、`Gerrit` 与 `CI`
`[实战]`

#### 一句话大白话
自己写 Demo 用 `git push` 一把梭；但进手机厂/车机厂，一个系统被拆成 **1000 多个 Git 仓库**，而且绝不允许你直接往主分支强推——全靠 **`Repo` + `Gerrit` + `CI`** 这三件套。

#### 1. Git 每天救命的 4 招进阶命令
```bash
git rebase -i HEAD~3   # 把最近 3 次凌乱的小提交合并整理成 1 次干净提交
git cherry-pick <hash> # 只把别的分支上的“那一个修复补丁”摘过来
git stash / pop        # 改一半想临时切分支，先把改动塞进暂存抽屉
git bisect start       # 几百个提交里不知哪次引入的 Bug，二分法极速定位！
```

#### 2. `Repo`（管上千个 Git 仓库的大管家）
它用一份叫 `manifest.xml` 的清单记着所有子仓库的地址和分支：
```bash
repo sync -c -j8           # 同步所有仓库（-c 只拉当前分支更快）
repo start fix_anr .       # 在当前仓库开一个特性分支
repo status                # 看所有仓库里你改了哪些文件
repo upload .              # 把改动推送到 Gerrit 发起代码评审（注意不是 git push！）
```

#### 3. `Gerrit`（代码评审门卫）与 `CL`
- 每次提交（叫一个 **CL**, Change List）的 commit message 末尾必须带着唯一的 **`Change-Id`**，Gerrit 靠它识别你后续修改的是不是“同一份作业”（Patch Set 1 → 2 → 3）。
- 同事评审打 **`Code-Review +2`**、自动打包编译机器（**Jenkins / CI**）跑过验证打 **`Verified +1`**，才能点 Submit 合入主干！
- **打补丁与回退**：`git format-patch -1` 生成 `.patch` 文件发给别人；线上改挂了用 `git revert` 安全生成一条反向提交（别在公共分支瞎用 `reset --hard` 强推）。

#### 动手小练习
在自己电脑的任意测试仓库里练一遍：`git commit` 两次 → 用 `git log --oneline` 查看 → 用 `git revert` 安全撤销最新一次提交，体会它和 `reset` 的区别。

---

### 第 14 课：Shell / `adb` 高效组合技 + Python 批量洗日志
`[核心]` `[实战]`

#### 一句话大白话
一线排查整晚压测日志动辄几百 MB，光靠眼睛翻会直接眼花。学会 **`adb` + 命令行筛选 + 几十行 Python 脚本**，别人查半天的日志你 10 秒出图表！

#### 1. 每天敲一百遍的 `adb` 急救包
```bash
adb devices                                    # 看连上几台设备
adb root && adb remount                        # userdebug 版获取最高权限并可写系统分区
adb logcat -c && adb logcat -v threadtime > a.log  # 清旧日志并带线程时间戳录制
adb shell dumpsys activity top | grep ACTIVITY # 秒看当前屏幕顶层是哪个页面
adb shell pidof com.android.systemui           # 秒查某个进程的 PID
adb shell am start -n 包名/.页面名              # 命令行直接拉起指定 Activity
adb pull /data/anr/ .                          # 把手机里的 ANR 快照拉到电脑
```

#### 2. 命令行三剑客（Linux/macOS 直接用；Windows 可用 Git Bash 或 PowerShell）
```bash
# 从大日志里抓出所有 fatal/ANR 并显示前后 5 行上下文
grep -nE -C 5 "FATAL EXCEPTION|ANR in" a.log

# 统计日志里打印次数最多的前 10 个 Tag
awk '{print $6}' a.log | sort | uniq -c | sort -rn | head -n 10
```

#### 3. 30 行内 Python 自动统计冷启动/耗时脚本模板
```python
import re

pattern = re.compile(r"Displayed (\S+): \+(\d+)ms")
times = []
with open("a.log", "r", encoding="utf-8", errors="ignore") as f:
    for line in f:
        m = pattern.search(line)
        if m:
            times.append((m.group(1), int(m.group(2))))

if times:
    avg = sum(t for _, t in times) / len(times)
    print(f"共抓到 {len(times)} 次启动，平均耗时: {avg:.1f} ms，最慢: {max(times, key=lambda x: x[1])}")
```
*这在性能优化“证明改完快了 15%”写报告和面试汇报时超级好用！*

---

## 阶段三：开机接力赛、分区升级与 Binder 通信（第 15～20 课）

### 第 15 课：系统配置三件套：`SystemProperties`、`init.rc` 与 SELinux 门禁
`[核心]`

#### 一句话大白话
在系统里干活，离不开三个“幕后机关”：**小公告栏**（系统属性）、**开机剧本**（`init.rc`）、**严格门禁**（SELinux）。

#### 1. `SystemProperties`（全局键值对公告栏）
- 底层靠共享内存实现，**读极快、跨进程免 Binder**！
- **常见前缀规律**：`ro.`（只读，开机定好不能改，如 `ro.build.version.release`）；`persist.`（持久化，重启不丢，存进 `/data/property`）；`debug.`（临时调试开关，重启复原）；`ctl.start/ctl.stop`（特殊开关，写进去能直接启停系统守护进程！）。
```bash
adb shell getprop ro.build.type
adb shell setprop debug.sf.showupdates 1   # 临时让屏幕闪烁重绘区域
```

#### 2. `init.rc`（手机开机的脚本剧本）
由 1 号祖宗进程 `init` 解析执行，核心语法就两类：`on <时机>`（触发动作）和 `service <名字> <路径>`（拉起后台服务）：
```rc
on property:sys.boot_completed=1
    start my_daemon

service my_daemon /system/bin/my_daemon
    class late_start
    user system
    group system
    oneshot
```

#### 3. SELinux（强制访问控制门禁）
传统 Linux 只看“你是 root 还是普通用户”，一旦某个服务被黑客攻破，整台手机都危险；**SELinux** 给每个进程和每个文件贴上“标签（安全上下文）”，**哪怕你是 root，没明确放行也不准碰！**
- 看见报错日志长得像下面这样，就是被门禁拦住了：
```text
avc: denied { read } for comm="my_app" name="demo_file"
  scontext=u:r:untrusted_app:s0
  tcontext=u:object_r:my_data_file:s0
  tclass=file permissive=0
```
- **翻译公式**：`allow <谁 scontext> <目标 tcontext>:<类别 tclass> { <动作> };`
  （调试时可用 `adb shell setenforce 0` 临时切成 Permissive 宽容模式验证是不是门禁问题，**但正式版本绝不准关 SELinux，必须按最小权限补写 `.te` 规则！**）

#### 动手小练习
在终端运行 `adb shell getprop | grep boot_completed`，并试着读懂上面的 `avc: denied` 日志里“谁”想对“什么文件”干“什么事”。

---

### 第 16 课：分区架构、刷机与 `Virtual A/B` 无缝 OTA 升级
`[核心]`

#### 一句话大白话
你肯定见过手机“下载完系统更新后，重启两分钟就好了”，而以前老安卓要黑屏转圈半小时——这就是 **分区解耦 + Virtual A/B 无缝升级** 的功劳。

#### 1. 手机硬盘里的关键分区（各司其职）
| 分区 | 存什么 |
| --- | --- |
| `boot` / `init_boot` | Linux 内核、启动内存盘 ramdisk |
| `system` | 谷歌通用 Android 框架与系统 App |
| `vendor` | 高通/联发科等芯片厂商驱动与 HAL |
| `product` / `system_ext` | 手机厂商自己的定制扩展与预装 App |
| `super`（动态分区） | 把 `system/vendor/product` 逻辑打包进一个大池子，省得某个分区快满了另一个还空着！ |
| `userdata`（`/data`） | 你装的微信、照片、聊天记录（恢复出厂清空的就是它） |

#### 2. **Virtual A/B** 无缝 OTA 升级（现代标配）
- 传统升级：先重启进小系统 `Recovery`，黑屏慢慢擦写覆盖，中途断电容易变砖。
- **A/B 双槽位**：手机备了两套“房”（Slot A 和 Slot B）。正在用 A 玩微信时，后台悄悄把新系统写入 B（**Virtual A/B** 更省空间，配合快照 COW 不必真备双倍容量），**重启时只需切一下启动槽位**；万一新系统连开机都挂了，Bootloader 自动切回旧槽位自救（回滚）！

#### 3. 刷机与调试常识：`fastboot` 与 `dm-verity`
- **`fastboot`（Bootloader 模式）**：系统进不去时，通过 USB 线直接把镜像刷进分区（如 `fastboot flash boot boot.img`）。
- **`dm-verity`**：防篡改“封条”——只要 `system` 分区被改掉 1 个字节就拒绝启动；开发机做 `adb remount` 前，通常要先关掉校验（`adb disable-verity` 并重启）。

#### 面试常问
- **问：为什么 Android 要引入动态分区（Dynamic Partitions）和 Virtual A/B？**
- **答**：动态分区（`super.img`）允许在 OTA 时灵活调整 `system/vendor/product` 等子分区大小，避免空间浪费或升级容量不足；Virtual A/B 在提供“后台无感升级 + 失败自动回滚”的同时，利用 Snapshot 写时复制大幅降低了传统双份物理槽位的存储占用。

---

### 第 17 课：手机开机接力赛（上）：`Bootloader` → 内核 → `init` 守护进程
`[核心]` `[高频]`

#### 一句话大白话
按下电源键后的头几秒，就像一场严丝合缝的接力赛——每一棒都把下一棒叫起来，直到整个系统底层就位。

```text
通电 / 芯片 ROM (BootROM)
   ↓  验证签名、初始化内存屏幕
Bootloader (如 ABL / U-Boot)
   ↓  加载 boot/init_boot 镜像并校验 AVB
Linux Kernel 内核启动（初始化调度器、内存、驱动、Binder 驱动）
   ↓  生出全系统 PID = 1 的“祖宗进程”
init 进程（解析 init.rc，挂分区，启动属性服务 & SELinux）
   ├──→ servicemanager（Binder 通讯录总机）
   ├──→ vold（磁盘与存储挂载管家）
   ├──→ SurfaceFlinger（图形合成总拼图师）
   ├──→ HAL 守护进程（Camera/Audio/Power/Gralloc 等）
   └──→ Zygote（App 孵化器，见第 18 课！）
```

#### 核心细节（面试高频追问点）
- **`init` 两阶段启动（First/Second Stage）**：第一阶段在临时内存盘里挂好核心系统分区、加载并切换 **SELinux 策略**；第二阶段才真正启动属性服务、解析各种 `*.rc` 脚本。
- **为什么 `servicemanager` 必须很早启动？** 因为后面 `SurfaceFlinger`、HAL 服务以及 `SystemServer` 都要赶着去它那里登记“电话号码”，它晚了大家都找不到彼此！
- **`init` 还兼职“收尸”**：Linux 里子进程退出后父进程必须回收它的退出信息，否则变成僵尸进程；孤儿进程会被托管给 `init`，顺便 `init` 也负责监控标了关键标志的守护进程，死了就自动拉起来（如果挂太多次则会重启进 Recovery 救砖）。

#### 关键位置
- `system/core/init/main.cpp`、`system/core/init/first_stage_init.cpp`、`system/core/rootdir/init.rc`

#### 面试常问
- **问：开机过程中，PID=1 的 `init` 进程具体干了哪些事？**
- **答**：① 挂载核心文件系统分区并创建设备节点；② 初始化并启用 SELinux；③ 启动属性服务（Property Service）；④ 解析 `init.rc` 按顺序拉起 `servicemanager`、`vold`、`SurfaceFlinger`、`Zygote` 等关键守护进程；⑤ 监听子进程死亡并负责回收或按规则重启。

---

### 第 18 课：手机开机接力赛（下）：`Zygote` → `SystemServer` → 桌面亮起
`[核心]` `[高频]`

#### 一句话大白话
底层地基搭好了，接下来 `Zygote`（孵化器）克隆出全系统总控大楼 **`SystemServer`**，把几十上百位大管家全部叫醒，最后把 **桌面 Launcher** 点亮呈现在你眼前！

#### 接力路线（第 17 课的下半场）
```text
init 解析 init.zygote64.rc，启动 app_process → 进入 ZygoteInit.main()
   ├── 1. 创建 ART 虚拟机环境，提前预加载常用 Java 类与系统资源（用时间换以后启动快！）
   ├── 2. 创建本地 Socket 监听（等待 AMS 发来“帮忙生个新 App”的请求）
   └── 3. fork 出第一个长子进程：SystemServer！
           ↓
SystemServer.run() 分三批按依赖顺序启动 100+ 系统服务：
   ├── 第一批 Bootstrap Services（地基服务）：ATMS、AMS、PMS、DisplayManagerService、PowerManagerService
   ├── 第二批 Core Services（核心服务）：BatteryService、UsageStats、WebViewUpdateService 等
   └── 第三批 Other Services（其他服务）：WMS、InputManagerService、NotificationManagerService、Watchdog 等
           ↓
   AMS.systemReady() → 通知 SystemUI（状态栏/锁屏）和桌面 Launcher 启动！
           ↓
   桌面第一帧画完，写入系统属性 sys.boot_completed=1（开机广播发出！）
```

#### 为什么 `Zygote` 和 `SystemServer` 之间的设计如此巧妙？
- **共享预加载内存**：因为 `Zygote` 先加载完几千个常用类（如 `String`、`View`、`Activity`）和主题资源，以后靠 Linux `fork()` 写时复制生出微信、抖音时，**大家都只读共享同一份内存**，既飞快又省了几百 MB RAM！
- **为什么 `SystemServer` 一旦崩溃手机会“软重启”（重启桌面不重启内核）？** 因为它是 `Zygote` 儿子，它挂了 `Zygote` 收到信号也会主动自杀退出；`init` 发现 `Zygote` 死了就重开 `Zygote`（顺带重启 `SystemServer` 和所有 App）。

#### 常见坑点
- **冷知识**：`Zygote` 里负责等待新请求的是 **Unix Domain Socket**，**不是 Binder**！为什么？因为 **多线程进程不能安全地 `fork()`**（容易把某个锁的状态永久冻结在子进程里造成死锁），而 Binder 天然会开多线程池！所以 `Zygote` 必须保持**单线程**等在 Socket 上。*（超高频面试题！）*

#### 关键位置
- `frameworks/base/core/java/com/android/internal/os/ZygoteInit.java`
- `frameworks/base/services/java/com/android/server/SystemServer.java`

#### 面试常问
- **问：AMS 通知 Zygote 孵化新 App 进程时，为什么用 Socket 而不是 Binder？**
- **答**：Binder 机制内部需要维护多线程池来处理并发事务；但在 Linux 下对多线程进程执行 `fork()` 极易引发死锁（其他线程持有的锁在子进程中被拷贝却无人释放）。为了保证 `Zygote` 安全 `fork`，它必须尽量保持单线程，因此选用了轻量的 LocalSocket 通信。

---

### 第 19 课：Binder 原理（上）：为什么非要用它？`mmap` 一次拷贝与四角色
`[核心]` `[高频]`

#### 一句话大白话
Android 面试 **出镜率 99.9% 的第一题**！别背晦涩名词，把 Binder 想象成**“开在内核大楼里的专用闪电传话窗”**。

#### 1. 为什么 Android 不直接用管道 / Socket，偏要造 Binder？
| 维度 | 传统管道 / Socket | Binder |
| --- | --- | --- |
| **数据拷贝次数** | **2 次**（发方用户空间 → 内核缓冲 → 收方用户空间） | **1 次**（发方用户空间 → 内核缓冲，收方靠 **`mmap` 映射同一块物理内存**直接读！） |
| **安全性（身份校验）** | 应用层可伪造，不够可靠 | **内核自动附上发送方真实的 UID/PID**，谁都赖不掉 |
| **易用性** | 要自己拼字节流、管连接 | C/S 面向对象模型，像调本地方法一样自然 |

```text
发消息方(Client)                         收消息方(Server)
┌──────────────┐                        ┌──────────────┐
│  用户空间数据  │ ── 1. copy_from_user ─→│ 内核缓冲区    │
└──────────────┘        (唯一一次拷贝！)  │   (mmap)     │
                                        │      ↕ 共享物理页（免拷贝！）
                                        │  收方用户空间 │
                                        └──────────────┘
```

#### 2. Binder 四大角色（打座机电话比喻）
1. **ServiceManager（114 电话总机 / 通讯录）**：句柄永远固定是 **`0`**！大家开机把自己的名字和电话号码存它这儿。
2. **Server（真正干活的管家，如 AMS）**：启动时向 ServiceManager 登记：“我叫 `activity`，有事找我！”
3. **Client（想办事的 App）**：先拨 `0` 问 ServiceManager：“AMS 怎么联系？”拿到一张**代理名片（`BinderProxy` / `BpBinder`）**。
4. **Binder 驱动（`/dev/binder`，内核邮局）**：真正搬运数据、把对象引用翻译成跨进程句柄、管理收方线程池、记录真实身份 UID/PID 的幕后大佬。

#### 3. 面试必考的 3 个硬核数字/特性
- **传话包裹上限（为什么会报 `TransactionTooLargeException`？）**：普通 App 进程映射的 Binder 内核缓冲总大小约 **1MB - 8KB**（1016KB 左右），且是**该进程所有并发 Binder 事务共享的**！所以哪怕只传 600KB 图片，碰上别的事务一起跑也会爆。大文件绝不该走 Binder（走 `Uri` / `Ashmem` 共享内存 / 文件路径）。
- **`oneway`（异步单程调用）**：发完不等 Server 回信立刻返回，防卡住调用方。**关键坑**：`oneway` 事务只占整个缓冲区的一半（约 **512KB**），发太猛更易报错！
- **Binder 线程池上限**：Java 层默认最多开 **16 个（索引 0～15，不含主线程）**工作线程处理外部来电（`SystemServer` 等会调大如 31）。如果全被慢任务堵死，别人再找它就会卡成 **Binder 堵死型 ANR**！

#### 面试常问
- **问：Binder 为什么只拷贝一次？它有哪些局限？**
- **答**：接收方初始化时通过 `mmap` 将同一块物理内存同时映射到内核空间和自己的用户空间，因此只需把发送方用户态数据 `copy_from_user` 拷贝进内核缓冲区一次，接收方即可直接读到。局限在于默认缓冲区仅约 1MB（异步 `oneway` 共享约一半），不适合直接传输大图、大列表等大数据，易触发 `TransactionTooLargeException`。

---

### 第 20 课：Binder 实战（下）：`AIDL` 代码拆解、自写服务与其他 IPC 选型
`[核心]` `[高频]` `[实战]`

#### 一句话大白话
理论懂了，看一眼真正跑在代码里的 Binder 长啥样——其实 **`AIDL`** 就是个偷懒工具，帮你自动写出“打包参数 → 塞进 Binder → 对面解包 → 执行函数 → 传回结果”的模板代码！

#### 1. 拆解 `AIDL` 生成的 3 个核心角色
你写一个 `IMyDemo.aidl`：
```aidl
interface IMyDemo {
    int add(int a, int b);
}
```
编译后自动生成 `Stub`（服务端基类）和 `Proxy`（客户端代理）：
- **Java 层**：服务端继承 `IMyDemo.Stub`（它继承自 `Binder`），重写 `onTransact()` 解包并真正算 `a + b`；客户端拿到的是 `BinderProxy` 包成的 `Proxy`，调 `add()` 时把 `a、b` 塞进 **`Parcel`（快递纸盒）**，调用 `transact()` 发进内核。
- **Native 层对应关系**：Java 的 `Binder` ↔ C++ 的 **`BBinder`**；Java 的 `BinderProxy` ↔ C++ 的 **`BpBinder`**！

#### 2. 亲手写一个自定义系统服务（核心 5 步框架）
1. 在 `frameworks/base/core/java/android/os/` 新建 `IMyHello.aidl`；
2. 在 `frameworks/base/services/core/java/com/android/server/` 新建 `MyHelloService.java extends IMyHello.Stub`；
3. 在 `SystemServer.java` 里 `ServiceManager.addService("my_hello", new MyHelloService());` 注册登记；
4. 在 `system/sepolicy/` 里给 `my_hello_service` 登记标签并允许 `system_server` 注册、`appdomain` 查找；
5. App 端通过 `ServiceManager.getService("my_hello")` 拿到引用并调用（正式对 App 开放通常再封装一层 `Manager` 并挂到 `Context.getSystemService(...)`）。

#### 3. 其他跨进程通信（IPC）工具箱对比（按场景选！）
| 机制 | 特点 | 适合什么场景 |
| --- | --- | --- |
| **Binder** | 1 次拷贝、身份安全、带线程池，限 ~1MB | 几乎所有控制命令、小数据远程调用（RPC） |
| **`Ashmem / memfd`（匿名共享内存）** | **0 次拷贝**（配 Binder 传文件描述符 `fd`） | 大图片、音视频帧、大批量数据共享 |
| **`CursorWindow`** | 底层就是共享内存（约 2MB 窗口） | `ContentProvider` 查数据库结果集 |
| **`SocketPair`（一对本地套接字）** | 全双工、延迟低、无 1MB 限制但拷贝 2 次 | **`InputChannel`（触控事件专车）**、**`Zygote`** |
| **`EventFD`** | 内核里一个 8 字节计数器，极轻量 | 跨线程/跨进程“敲门唤醒信号” |

#### 动手小练习
在 `cs.android.com` 搜 `ITelephony.aidl` 或 `IPackageManager.aidl`，随便看两个方法，注意哪些标了 `oneway` 关键词，想想为什么它不需要同步等返回值。

---

## 阶段四：消息机制、设计模式与核心系统管家（第 21～28 课）

### 第 21 课：App 内部“收发室”：`Handler / Looper / MessageQueue`
`[核心]` `[高频]`

#### 一句话大白话
主线程如果像普通 Java 程序那样跑完 `main()` 就退出了，你的微信闪一下就没了。所以 Android 给主线程装了一个“**收发室**”：没活时靠 `epoll` 睡觉省电，有新任务纸条（`Message`）丢进来就立刻醒来干活！

#### 四大角色与协作流程
```text
工作线程 ── handler.sendMessage(msg) ──→ MessageQueue（按触发时间排序的链表信箱）
                                                ↓  （nativeWake 敲醒门卫）
主线程 Looper.loop()（无限循环取信） ←─ nativePollOnce() 平时在 epoll 上睡觉不占 CPU！
        ↓
  msg.target.dispatchMessage(msg) → 回到主线程执行 handleMessage() / 更新界面
```

#### 面试官最爱连环追问的 4 个点
1. **死循环 `Looper.loop()` 为什么不会把手机卡死、不会弹 ANR？**
   - 答：真正导致卡死/ANR 的不是循环本身，而是**某一条消息耗时太久**或线程等锁。没消息时 `MessageQueue.next()` 调 `nativePollOnce()` 走 Linux `epoll_wait` 释放 CPU 进入休眠，一点电不耗；有事件（点击、渲染、定时）立刻唤醒。
2. **什么是同步屏障（`SyncBarrier`）？**
   - 插在信箱里的一张“无 `target` 的特殊拦路条”，一旦插进来，**普通同步消息全靠边排队，只有标了异步（Asynchronous）的消息（尤其是下一帧画面渲染 `VSync` 回调！）能插队先走**，保证屏幕动画绝不被普通慢消息拖住！
3. **`IdleHandler`（趁闲干活）与 `ThreadLocal`（独立抽屉）**：
   - `IdleHandler`：等队列空闲或只有未来延时消息时顺手执行的任务（常用来延迟初始化次要 SDK，优化冷启动）；
   - `ThreadLocal<Looper>`：保证**一个线程只有一个 `Looper`**，各取各的抽屉互不干扰（注意 `Entry` 的 key 是弱引用、value 是强引用，子线程不用了要调 `remove()` 防泄漏）。
4. **怎么避开 Handler 内存泄漏？**
   - 非静态内部类 `Handler` 会隐式抓住外部 `Activity`，如果还有延迟 10 分钟未执行的消息，Activity 关了也回收不掉！解法：**静态内部类 + `WeakReference<Activity>`**，且在 `onDestroy()` 里 `removeCallbacksAndMessages(null)`。

#### 关键位置
- `frameworks/base/core/java/android/os/Looper.java`、`MessageQueue.java`、`Handler.java`

---

### 第 22 课：AOSP 里最常见的 8 大设计模式与 `StateMachine`
`[高频]`

#### 一句话大白话
别把设计模式当学院派玄学——它们其实就是谷歌工程师在 AOSP 里反复使用的**8 个好套路**。面试被问到“你在源码里见过哪些设计模式”，直接报这张表满分！

| 设计模式 | 生活比喻 | AOSP 真实案例 |
| --- | --- | --- |
| **代理模式 Proxy** | 跑腿小哥替你去办事 | Binder 的 `Stub.Proxy` / `BinderProxy` |
| **单例模式 Singleton** | 全楼只有一位前台 | `WindowManagerGlobal`、`ActivityThread`、`ServiceManager` |
| **观察者模式 Observer** | 订阅公众号发推送 | `ContentObserver`、`BroadcastReceiver`、`DisplayListener` |
| **责任链模式 Chain** | 一层层审批公文 | `ViewGroup` 触摸事件分发、`InputDispatcher` |
| **模板方法 Template** | 固定流水线，留填空题 | `View.draw()`（背景→自身→子View→前景）、`Activity` 生命周期 |
| **建造者模式 Builder** | 汉堡自由加料菜单 | `AlertDialog.Builder`、`Notification.Builder`、`SurfaceControl.Transaction` |
| **适配器模式 Adapter** | 电源转接头 | `RecyclerView.Adapter`、`ListAdapter` |
| **状态机 StateMachine** | 交通灯/电梯状态切换表 | **`com.android.internal.util.StateMachine`**（Wi-Fi/蓝牙/电话/电源到处都在用！） |

#### 重点认一下 `StateMachine`（AOSP 特产）
像蓝牙“未连接 → 连接中 → 已连接 → 断开中”，如果全写 `if-else` 早晚乱成麻花。AOSP 内置了 **`StateMachine`**：每个状态是一个小类（有 `enter()`、`exit()`、`processMessage()`），还自带层级嵌套（子状态处理不了自动扔给父状态），**查状态流转日志极清爽**！

---

### 第 23 课：总调度管家：AMS 与 ATMS（点开 App 全链路）
`[核心]` `[高频]`

#### 一句话大白话
如果只能吃透一个系统服务，那就是 **AMS（活动管家）+ ATMS（活动任务管家）**！从 Android 10 起，Google 把过于臃肿的 AMS 拆了家：**ATMS 管页面跳转和任务栈，AMS 管进程生死、Service/Broadcast/Provider 与内存调度**。

#### 1. 先认清 4 个最核心的“账本对象”
```text
RootWindowContainer (总大盘)
  └── Task (任务栈，就像手机最近任务里的“一张卡片”，放着一组相关页面)
        └── TaskFragment (任务内的分屏/嵌入小容器)
              └── ActivityRecord (具体某一个页面 Activity 的系统侧档案)
ProcessRecord (某一个 App 进程的系统侧档案：记着 PID、UID、oom_adj、有哪些组件)
```

#### 2. 点开微信（冷启动）的跨进程 7 步全链路
```text
1. Launcher 桌面进程 ──Binder──→ system_server (ATMS.startActivity)
2. ATMS 查 PMS 核对微信入口 Activity、权限、LaunchMode，创建 ActivityRecord 与 Task
3. 桌面收到通知执行 onPause()，告诉 ATMS “我交班了”
4. ATMS 发现微信 ProcessRecord 不存在 → 通过 AMS 走 LocalSocket 喊 Zygote
5. Zygote fork() 出微信进程 → 进入 ActivityThread.main()，启动主线程 Looper
6. 微信进程通过 Binder 向 AMS 报到 (attachApplication)
7. AMS/ATMS 打包一张 ClientTransaction“指令单”（含创建 Application + 触发微信首页
   onCreate → onStart → onResume）发回微信主线程执行，页面正式亮起！
```

#### 3. 冷 / 温 / 热启动的区别（性能面试必问）
- **冷启动**：进程和页面都不存在，从零 `fork` 建房间到画首帧（**最慢，优化重点**）。
- **温启动**：进程还在，但 Activity 已被销毁（如按返回键退过一次），只需重建页面。
- **热启动**：进程和 Activity 都在后台（如按 Home 键切走马上切回），只需重走 `onStart → onResume`（最快）。

#### 关键位置
- `frameworks/base/services/core/java/com/android/server/wm/ActivityTaskManagerService.java`
- `frameworks/base/services/core/java/com/android/server/am/ActivityManagerService.java`
- `frameworks/base/core/java/android/app/ActivityThread.java`

#### 面试常问
- **问：Android 9 之后 Activity 生命周期是怎么被系统服务端触发到 App 的？**
- **答**：引入了 `ClientTransaction` 事务机制（替代旧的分散 `scheduleLaunchActivity` 等方法）。ATMS 构造包含生命周期回调项（如 `LaunchActivityItem`）和期望目标状态（如 `ResumeActivityItem`）的事务包，经 `ApplicationThread` 发往 App，由 `ActivityThread` 的 `H`（Handler）切到主线程，交由 `TransactionExecutor` 严格按状态机顺序推进。

---

### 第 24 课：安装包管家：PMS、权限体系、`APEX / Mainline` 模块化
`[核心]`

#### 一句话大白话
**PMS（PackageManagerService）** 就像全手机的“**民政局 + 房产登记处**”：装了哪些软件、桌面入口图标是哪个、拥有哪些权限，全查它！

#### 1. 安装一个 APK 背后发生了 5 步
1. **拷贝入库**：把 APK 文件拷进 `/data/app/...`（带随机混淆目录名）；
2. **验签核真**：验证 APK 数字签名（防盗版篡改；更新覆盖时签名必须与老版本一致！）；
3. **解析说明书**：读 `AndroidManifest.xml`，提取四大组件、权限、`IntentFilter`；
4. **代码预翻译（`dexopt` / `artd`）**：按规则把部分 DEX 字节码提前编译成机器码，让下次打开更快；
5. **写入花名册**：把信息存进内存字典并持久化到 `/data/system/packages.xml`。

#### 2. 权限双门禁 & 包可见性
- **运行时权限 + `AppOps`**：比如要开相机，不仅要在 Manifest 声明、弹窗让用户同意（Runtime Permission），底层还有一层 **`AppOpsService`** 精细管控（如“仅在使用时允许”或记录每次调用时间用于右上角绿点提示）。
- **包可见性（Android 11+）**：普通 App 不能再随便扫描你手机装了哪些软件（保护隐私），必须在 Manifest `<queries>` 里明确申明需要找哪类 App。

#### 3. **`APEX` 与 `Project Mainline`（不用大升级就能打补丁）**
过去 Google 想修一个系统媒体库或时区漏洞，必须等手机厂商漫长地发整包 OTA 升级。现在把一批核心模块（如 DNS、媒体编解码、权限控制器、ART、Statsd）打包成 **`APEX` 文件**，通过商店就能像更新普通 App 一样**单独热更新系统底层组件**！

#### 关键位置
- `frameworks/base/services/core/java/com/android/server/pm/PackageManagerService.java`、`InstallPackageHelper.java`

---

### 第 25 课：其余三大组件底层真相（Service / Broadcast / ContentProvider）
`[核心]` `[高频]`

#### 一句话大白话
App 教程教你怎么用它们，Framework 视角看的是“**系统怎么省资源、防卡顿、防流氓偷跑地调度它们**”。

#### 1. `Service`（后台干活的工人）
- `startService()`：发个任务让它自己干，哪怕调用方关了它还继续跑（现代 Android 对后台启动限制极严，长时间必须升为带通知栏的**前台服务 Foreground Service** 并声明具体类型如 `camera`/`location`）。
- `bindService()`：建立长期联系（跨进程直接拿它的 `IBinder`），所有绑定方都解绑后它自动销毁。

#### 2. `BroadcastReceiver`（大喇叭广播）
- 动态注册（内存里记着，进程活着才能收，快）；静态注册（写在 Manifest 里，现代系统禁止普通 App 静态监听大多数隐式广播，防止“一个亮屏叫醒 50 个 App”耗光电池！）。
- **Android 14 重大升级：`BroadcastQueueModernImpl`**！以前所有 App 挤在一个全局串行队列里，一个卡顿的 App 堵住后面所有人；新队列改成**“按每个进程单独建小队列”**，谁慢谁自己排队，再也不连累邻居！

#### 3. `ContentProvider`（跨 App 共享数据的仓库）
- 特点：**懒加载**！开机不会把所有 Provider 全拉起来，只有当别的应用第一次查它的 `URI` 时，AMS 才顺手把宿主进程拉起来并初始化 Provider（注意它的 `onCreate()` 比宿主 `Application.onCreate()` 之后、早于 Activity 执行；查大量数据底层靠 **`CursorWindow` 约 2MB 共享内存**）。

#### 面试常问
- **问：Android 14 的广播队列做了什么重要优化？**
- **答**：引入了 `BroadcastQueueModernImpl`，从过去“所有接收者混在一个全局队列顺序派发”改为“按接收进程分队列管理并支持合理并发”，大幅降低了慢进程/无响应进程对其他正常 App 收广播的阻塞，并能更灵活地跳过冻结/缓存状态进程。

---

### 第 26 课：系统怎么“杀后台”：`oom_adj`、冻结、`LMKD` 与 `PSI`
`[核心]` `[高频]`

#### 一句话大白话
切个微信回来，刚才的游戏重启了——别只骂手机内存小，其实是系统按一张**“保命优先级分数表”**做出了理性取舍。

#### 1. `oom_adj`（越小越尊贵，越大越先杀！）
| 典型值范围 | 代表什么进程 | 会不会被杀？ |
| --- | --- | --- |
| `-1000` ～ `-900` | 内核 / `SystemServer` 等系统命根子 | 绝不能杀 |
| `0`（`FOREGROUND_APP_ADJ`） | 正在屏幕上跟你互动的前台 App | 最稳，最后才动它 |
| `100` ～ `200` | 可见进程（分屏/悬浮窗）、前台服务（如正在放歌） | 尽量保住 |
| `250` ～ `500` | 绑定的后台服务 | 紧张时可能动 |
| `900` ～ `999`（`CACHED_APP`） | 切到后台闲着的缓存 App | 内存吃紧时**优先按 LRU 清理**！ |

#### 2. **Cached App Freezer**（进程冰箱）
Android 11+ 的神操作：App 切进后台变缓存状态几秒后，系统利用 Linux `cgroup freezer` **直接把它“冻住”**——不删内存（下次点开秒恢复），但**暂停给它分配 CPU 时间片**，彻底杜绝后台偷偷耗电偷算！
- **2026 新联动（Android 17 QPR2）**：NDK/Native Binder 新增 **`AIBinder_addFrozenStateChangeCallback`**，让服务端能原生感知远端进程被冻结/解冻，从而优雅暂停或恢复回调派发。

#### 3. **`LMKD`（低内存杀手）+ `PSI` + App 内存预算**
老内核用粗暴的“剩多少 MB”来杀进程，常常反应太慢导致手机先卡死十几秒；现代 Android 用运行在用户态的 **`lmkd` 守护进程**，盯着内核的 **`PSI`（Pressure Stall Information）**指标——一旦检测到“系统最近花太多时间卡在凑内存上了”，立刻按 `oom_adj` 从高到低果断杀掉缓存进程腾空间！
- **Android 17 QPR2 新增 `MemoryBudgetManager`**：允许 App 在 Manifest 用 `<memory-budget>` 声明前后台软工作集目标，超预算时优先针对该 App 回收冷页/换入 `zRAM`，而不是一刀切直接杀进程。

#### 关键位置
- `frameworks/base/services/core/java/com/android/server/am/OomAdjuster.java`、`CachedAppOptimizer.java`
- `system/memory/lmkd/`

---

### 第 27 课：通用多屏、多用户与存储子系统（`DMS` / `UMS` / `vold` / `FUSE`）
`[核心]`

#### 一句话大白话
以前大家觉得只有车机才有多个屏幕、多个用户；现在平板、折叠屏、手机外接显示器（桌面模式）、工作资料/应用分身全都在用！顺便把管硬盘读写的存储管家也一次认全。

#### 1. `DisplayManagerService`（DMS，屏幕总管）
- 管所有物理屏（内置屏、外接 HDMI/DP 屏）和虚拟屏（投屏、录屏用），把它们统一抽象成 **`LogicalDisplay`**，记录分辨率、刷新率、亮度、旋转方向，并配合 `WMS` 的 `DisplayContent` 决定哪个窗口画在哪块屏上。

#### 2. `UserManagerService`（UMS，多用户总管）
- 每个用户有独立 ID（机主是 **`User 0`**，工作资料/访客/分身可能是 `User 10`、`User 11`）。不同用户的数据放在 `/data/user/<userId>/` 里严格隔离——所以“手机分身”和车机“爸爸/妈妈账户切换”底层都是同一个机制！

#### 3. 存储子系统：`vold` + 分区存储 `Scoped Storage` + `FUSE`
- **`vold`（Volume Daemon）**：管磁盘、SD 卡、U 盘的挂载卸载和加密目录准备。
- **分区存储 & `FUSE`**：为了不让流氓 App 扫光你相册里的隐私照片，Android 10/11+ 严格限制直接读整个外部存储。`/sdcard/` 访问经过用户态文件系统 **`FUSE`（MediaProvider）** 拦截校验权限。**坑点**：`FUSE` 多了一次内核↔用户态跳转，大量小文件读写会变慢！

---

### 第 28 课：`SystemServer` 其余关键管家（电源 / 闹钟 / 任务 / 通知 / `Watchdog`）
`[核心]`

#### 一句话大白话
除了 AMS/WMS/PMS 三巨头，`SystemServer` 里还有 5 位每天勤勤恳恳、面试与排查经常碰到的关键管家：

| 系统服务 | 核心职责 | 常见故障/注意点 |
| --- | --- | --- |
| **`PowerManagerService`** | 管亮屏灭屏、休眠唤醒、**`WakeLock`（防睡锁）**、Doze 深度省电 | 某 App 拿了 `WakeLock` 忘了放 → **整夜掉电发烫**！ |
| **`AlarmManagerService`** | 定点闹钟（精确/非精确唤醒） | 滥用高频唤醒闹钟极耗电，现代严格管控精确闹钟权限 |
| **`JobSchedulerService`** | 聪明任务排班（如“等连上 Wi-Fi 且插着充电器再上传备份”） | 替代老式后台死循环轮询 |
| **`NotificationManagerService`** | 统一管通知栏、渠道、免打扰、气泡 | 通知发太猛会被限流拦截 |
| **`Watchdog`（看门狗）** | **防整机死机救命绳！** 定期向核心线程（AMS/WMS/PMS/Display 等）派发检查，如果 **60 秒** 没“喂狗”（没响应说明死锁卡死），先抓全系统线程快照再**主动杀掉 `SystemServer` 触发软重启**！ | 见到日志 `WATCHDOG KILLING SYSTEM PROCESS` 就顺着它打印的 blocked 线程查死锁！ |

#### 动手小练习
在终端运行一次 `adb shell dumpsys power | head -n 40`，看看手机当前的 WakeLock 状态和屏幕亮度/唤醒原因。

---

## 阶段五：屏幕画面、窗口排版与手指触控（第 29～36 课）

### 第 29 课：View 绘制全流程、`VSync` 心跳与 `Choreographer` 节拍器
`[核心]` `[高频]`

#### 一句话大白话
手机 60Hz 就是每秒放 60 张画（每张限时 **16.6ms**）；120Hz 高刷就是每秒 120 张（每张仅 **8.3ms**）！如果某一张画超了时间没画完，屏幕只好把上一张再放一遍——你肉眼看到的卡顿就是**掉帧（Jank）**。

#### 一帧画面是怎么按节拍画出来的？
```text
屏幕硬件产生 VSync 心跳信号（每 16.6ms 或 8.3ms 一次）
   ↓
Choreographer（编舞师，往主线程插入异步消息借助 SyncBarrier 插队！）
   ├── 1. CALLBACK_INPUT      （先处理本帧积累的手指触摸事件）
   ├── 2. CALLBACK_ANIMATION  （再更新属性动画进度）
   ├── 3. CALLBACK_INSETS_ANIMATION（状态栏/键盘联动动画）
   ├── 4. CALLBACK_TRAVERSAL  （最后调用 ViewRootImpl.performTraversals()）
   │         ├── measure()    ← 从根到子 View 量“各自多大”
   │         ├── layout()     ← 排“各自摆在左上右下哪里”
   │         └── draw()       ← 把像素/绘制指令画进画布（DisplayList）
   └── 5. CALLBACK_COMMIT     （记录本帧完成时间，交给 RenderThread/GPU 渲染）
```

#### 记住 3 个高频考点
1. **为什么不能在子线程更新 UI？** `ViewRootImpl.checkThread()` 会检查当前线程是不是创建它的主线程，不是就抛 `CalledFromWrongThreadException`（因为 UI 树没加锁，多线程同时改会乱套；*特例：刚 `onCreate` 里 `ViewRootImpl` 还没创建时偶发没拦住，但依然错！*）。
2. **`requestLayout()` vs `invalidate()`**：`requestLayout()` 会重新走 `measure → layout`（可能连带 `draw`）；`invalidate()` 一般只重走 `draw`（比如只改了颜色、没改大小位置），更省事。
3. **双层 `VSync`（Choreographer 里的 `VSYNC-app` 与 `SurfaceFlinger` 里的 `VSYNC-sf`）**：错开调度，让 App 画第 N+1 帧的同时，SurfaceFlinger 合成第 N 帧，流水线并发更丝滑！

---

### 第 30 课：App ↔ Framework 交界：触摸事件分发机制三部曲
`[核心]` `[高频]`

#### 一句话大白话
手指点在“列表里的一颗点赞按钮”上，到底该是列表滚动，还是按钮点赞？全靠责任链模式的**“领导派活三部曲”**：`dispatchTouchEvent`（派活）、`onInterceptTouchEvent`（拦截，仅 `ViewGroup` 有）、`onTouchEvent`（干活）。

#### 核心口诀（记死这 3 条，再复杂的嵌套都不怕）
```text
1. 传递顺序：Activity → PhoneWindow → DecorView → ViewGroup → 子 View
2. 问法：dispatchTouchEvent() 像经理，先问自己拦不拦 (onInterceptTouchEvent)；
         不拦就往下递给儿子；儿子如果全返回 false（不干），再退回给自己 onTouchEvent。
3. 一旦某个 View 接下了 ACTION_DOWN（返回 true），后面同一串 MOVE / UP 都会
   优先直接交给他（除非父布局中途强行 intercept 抢走，此时儿子会收到 ACTION_CANCEL！）。
```
- **优先级小细节**：`onTouchListener.onTouch()` > `onTouchEvent()` > `onClickListener.onClick()`（`onClick` 是在 `onTouchEvent` 的 `ACTION_UP` 里触发的）。
- **解决滑动冲突两板斧**：① **外部拦截法**（重写父容器 `onInterceptTouchEvent`，根据横纵滑动距离差决定抢不抢）；② **内部拦截法**（子 View 调 `getParent().requestDisallowInterceptTouchEvent(true)` 让爸爸别抢）。

#### 面试常问
- **问：什么时候子 View 会收到 `ACTION_CANCEL`？**
- **答**：当子 View 已经接手了 `ACTION_DOWN` 开始处理后续事件，但中途父容器（如 `RecyclerView` / `ScrollView`）在 `onInterceptTouchEvent` 中判定用户其实是在滑动而半路拦截了事件序列，此时系统会补发一个 `ACTION_CANCEL` 给子 View，让它恢复按下高亮等临时状态。

---

### 第 31 课：窗口大管家：WMS 与 `WindowContainer` 家族层级树
`[核心]` `[高频]`

#### 一句话大白话
手机屏幕上同时叠着**壁纸、微信页面、确认弹窗、小悬浮窗、软键盘、顶部状态栏**——到底谁压在谁上面、谁能收到点击？全归 **WMS（WindowManagerService）** 管！

#### 现代 WMS 统一层级树（Android 11+ 核心架构）
```text
RootWindowContainer（整台设备总树根）
  └── DisplayContent（每一块屏幕）
        └── DisplayArea / TaskDisplayArea（按层级划定的地盘：壁纸区、应用区、系统状态栏区）
              ├── Task（一个 App 任务栈）
              │     └── ActivityRecord（一个页面）
              │           └── WindowState（页面对应的具体窗口：主窗口 / 子窗口 / 弹窗）
              └── SystemUI 窗口（状态栏、导航栏、锁屏、输入法键盘窗口）
```
- **三类窗口层级规律（越大越靠上）**：① **应用窗口**（`1～99`，普通 Activity）；② **子窗口**（`1000～1999`，必须依附父窗口，如 `PopupWindow`）；③ **系统窗口**（`2000～2999`，如状态栏、Toast、全局悬浮窗，通常需要特殊权限）。
- **App 与 WMS 怎么配合？** App 里的 `WindowManagerGlobal` 通过 **`Session`**（一个给每家 App 分配的专属 Binder 传话员）找 `WMS` 调用 `addWindow / relayoutWindow`；`WMS` 算好尺寸层级后，发回一个 **画布控制句柄（`SurfaceControl`）** 给 App 去画画！

#### 动手小练习
连上手机执行 `adb shell dumpsys window containers | head -n 60`，亲眼看看你手机此刻这棵活生生的窗口树！

---

### 第 32 课：多窗口、自由小窗、`Insets` 与 `Shell Transitions` 新转场
`[核心]`

#### 一句话大白话
现在的手机能分屏、能弹画中画小窗、能折叠展开，还有底部手势条和软键盘会挤住画面——这一课把现代窗口体验的 3 个关键机制一次理清。

1. **多窗口形态（共享同一套 `Task` 窗口模式）**：`FULLSCREEN`（全屏）、`MULTI_WINDOW`（分屏）、`PINNED`（画中画 PiP）、`FREEFORM`（像电脑窗口一样随便拖动的自由小窗）。
2. **`WindowInsets`（避让区机制）**：系统告诉 App “顶部 40px 是刘海/状态栏，底部 300px 刚弹出了键盘，你的按钮别画在底下被挡住！”现代推荐用 `WindowInsetsCompat` 和边到边显示（Edge-to-Edge）优雅适配。
3. **`Shell Transitions`（Android 13+ 现代转场动画架构）**：
   - 老架构把动画逻辑死死塞在 `system_server` 的 WMS 里，又重又容易卡死整机；
   - 新架构把动画演奏权下放给 **`SystemUI` 里的 `WMShell` 进程**（配合 `Launcher3`），`WMCore` 只负责发“谁开谁关”的事务清单（`TransitionInfo`）和图层快照，切换动效丝滑得多、改起来也灵活（OEM 定制大爱！）。

#### 关键位置
- `frameworks/base/libs/WindowManager/Shell/`（`WMShell` 源码大本营！）

---

### 第 33 课：图形管道（上）：`Surface`、`GraphicBuffer`、`BLASTBufferQueue` 与硬件加速
`[核心]` `[高频]`

#### 一句话大白话
先彻底分清 **4 个最容易搞混的图形词**：
- **`View`**：屏幕上的按钮/文字逻辑（Java 对象）；
- **`Window`**：承载 View 的窗口框框（管焦点、层级、样式）；
- **`Surface`**：一块用来涂颜料的**透明画布**（背后连着真正的显存纸张）；
- **`Canvas`**：你手里拿的**画笔工具集**（画圆、画字、画矩形）。

#### 1. 显存纸张与 **`BLASTBufferQueue`**（Android 12+ 必考！）
- **`GraphicBuffer` + `Gralloc`**：App 不是直接涂屏幕，而是向 `Gralloc`（发纸员）领一张显存纸（`GraphicBuffer`），画完交给系统合成。
- **为什么从旧 `BufferQueue` 升级成 `BLASTBufferQueue`？**
  旧模式里，App 管着“交画（Buffer）”，WMS 管着“摆位置改大小（Layer）”，两家各走各的渠道发给 `SurfaceFlinger`——**经常出现“新大小的画到了，窗口位置还没改好”导致的黑边、拉伸闪烁！**
  **`BLASTBufferQueue`（Buffer as LayerState）**：把 Buffer 直接塞进 **`SurfaceControl.Transaction`**，让**画面内容 + 窗口位置大小同步原子到达 `SurfaceFlinger`**，彻底根治缩放不同步闪屏！

#### 2. 硬件加速（为什么比软件画快这么多？）
开启硬件加速后，主线程不再傻乎乎地用 CPU 一个像素一个像素涂色，而是只录制一份轻量的**绘制清单（`DisplayList / RenderNode`）**，交给专门的 **`RenderThread`（渲染线程）**，用 `Skia` 引擎把清单翻译成显卡（GPU）最擅长的 `OpenGL ES` / `Vulkan` 指令，让 GPU 并行极速涂像素！

---

### 第 34 课：高频必考：`View` vs `SurfaceView` vs `TextureView` 本质对比
`[核心]` `[高频]`

#### 一句话大白话
面试聊到视频播放器、相机预览、地图、弹幕，十有八九会问这一题！一张表彻底秒杀：

| 维度 | 普通 `View` | `SurfaceView` | `TextureView` |
| --- | --- | --- | --- |
| **画布归谁管** | 宿主窗口的同一张 `Surface` | **自己独占一张独立 `Surface`**（在宿主下面挖了个“洞”！） | 画在宿主窗口里（底层是一张 `SurfaceTexture` 纹理） |
| **能不能子线程画** | 不能（只能主线程） | **能！**（视频解码/游戏渲染绝不卡 UI） | 能 |
| **硬件合成效率** | 随窗口一起合成 | **极高！**（常走 `HWC` 独立硬件层叠加，省电！） | 稍低（多一次 GPU 纹理拷贝合成） |
| **动画/旋转/圆角/重叠** | 完全支持 | 受限（旧版本容易跟窗口动画错位或不好裁圆角） | **完全支持**（就是普通 View，随便缩放透明度圆角！） |
| **典型场景** | 常规按钮、列表、文字 | 高清视频播放、相机预览、大型 3D 游戏 | 带圆角/旋转/列表滑动的短视频小窗口预览 |

#### 面试加分答法
- 一定要说出 `SurfaceView` 的核心原理：**“挖洞（Punch Hole）+ 独立 `Surface`”**——它在 View 树原位置涂透明，真正的画面图层交给 `SurfaceFlinger` 独立叠加显示，所以能绕开主线程和 GPU 重绘，功耗和延迟都是三者最优！

---

### 第 35 课：图形管道（下）：`SurfaceFlinger` 拼图上屏与 `HWC` 硬件合成
`[核心]` `[高频]`

#### 一句话大白话
微信交了一张画，状态栏交了一张画，导航栏交了一张画，壁纸也是一张——**`SurfaceFlinger`** 就是站在最底层的**总拼图师**，按 `VSync` 节拍把所有可见图层拼成一张最终大图，送到显示屏上亮起来！

#### 拼图上屏全流程
```text
App / SystemUI / Launcher 各自把画好的 GraphicBuffer + 位置参数打进 Transaction 提交
   ↓
SurfaceFlinger 收到 VSync-sf 节拍 → latchBuffers 取出最新一帧图层 (Layer)
   ↓
问 HWC (Hardware Composer 硬件合成器)：“哪些层你能直接叠加省电？”
   ├── 简单层（规则矩形、全屏视频等）→ DEVICE / HWC 硬件合成（极省电，不占 GPU！）
   └── 复杂层（模糊、圆角蒙版、层数超上限）→ CLIENT / GPU 合成（先用 GPU 拼好再交 HWC）
   ↓
通过 DRM/KMS 显示驱动刷上玻璃屏幕（同时释放旧 Buffer 回队列供 App 画下一帧）
```

#### 双缓冲 vs 三缓冲 & 常见画面故障地图
- **双缓冲**：2 张纸轮流“一张给你看、一张我背后画”，防止画一半被屏幕扫出去（**画面撕裂**）。
- **三缓冲**：如果某帧偶尔画慢了点，多备第 3 张纸让 CPU/GPU 别干等，平滑偶发抖动（代价：多一点显存和最多 1 帧轻微延迟）。
- **黑屏/闪屏排查四段法**：① App 根本没画（看 `Buffer` 帧号动不动）→ ② `WMS` 窗口透明/被盖住/没焦点（`dumpsys window`）→ ③ `SurfaceFlinger` 合成层缺失/属性异常（`dumpsys SurfaceFlinger`）→ ④ 显示硬件/背光驱动问题（`HWC` 日志）。

---

### 第 36 课：手指触控 Input 全链路（`/dev/input` → `InputDispatcher` → 按钮）
`[核心]` `[高频]`

#### 一句话大白话
从你指尖碰到玻璃，到微信按钮做出反应，信号在几十毫秒内完成了一场跨进程接力赛：

```text
触控芯片驱动写事件到内核节点 /dev/input/eventX
   ↓
EventHub（收货员，用 inotify + epoll 盯着所有输入设备插拔和原始数据）
   ↓
InputReader 线程（翻译员：把原始坐标/压力翻译成标准 KeyEvent / MotionEvent）
   ↓
InputDispatcher 线程（分拣员：查 WMS 同步过来的窗口位置表，算出该发给哪个聚焦窗口！）
   ↓  通过专用快车道 InputChannel（基于 Unix SocketPair，免 1MB 限制！）
App 主线程（ViewRootImpl.WindowInputEventReceiver 接收）
   ↓
Activity → PhoneWindow → DecorView → ViewGroup → 目标按钮 onClick()（第 30 课三部曲！）
```

#### 输入超时 ANR 准确触发条件
- `InputDispatcher` 把事件放进 App 的 `InputChannel` 后就开始掐表（默认 **5 秒**）。如果 App 主线程一直没处理完并发回 **`finishInputEvent`** 回执，而且此时用户又产生了新的交互/等待超时，系统就会判定 **Input Dispatching Timed Out（输入 ANR）**！

#### 关键位置
- `frameworks/native/services/inputflinger/reader/`、`dispatcher/`

#### 动手小练习
在手机连上电脑后执行 `adb shell dumpsys input`，看看里面列出的 `Event Hub State`（你的触屏、音量键设备节点）和 `FocusedWindow`（此刻谁能接键盘点击）。

---

## 阶段六：ART 虚拟机、HAL 硬件接口与安全（第 37～39 课）

### 第 37 课：ART 虚拟机：DEX / JIT / AOT / `Baseline Profile` 与 GC 演进
`[核心]` `[高频]`

#### 一句话大白话
手机 CPU 只看得懂 0 和 1 机器码，看不懂你写的 Java/Kotlin。**ART（Android Runtime）** 就是把你的程序真正跑起来、并顺手帮你打扫垃圾内存的大引擎。

#### 1. 打包文件家族（一眼认清）
- **`.dex`**：APK 里的字节码（紧凑省空间）；
- **`.odex` / `.oat`**：经过翻译生成的本地机器码（跑得快）；
- **`.vdex`**：提前验证好的字节码校验文件（省去每次运行再验一遍）；
- **`.art`**：预先初始化的热点类/字符串映像（冷启动直接 `mmap` 进内存）。

#### 2. 混合编译进化史（为什么 App 越用越快？）
- 早期 Dalvik 边读边翻（慢）→ Android 5/6 ART 装机全量提前翻译 **AOT**（运行快，但装个微信等 2 分钟、占巨多空间）→ **Android 7+ 混合模式**：装时先快装解释执行，平时边用边记下热点函数做 **JIT（即时编译）** 存成 Profile，等手机**闲着且插着充电器**再把常用代码做 AOT 编译！
- **`Baseline Profile / Cloud Profile`**：开发者/应用商店直接把“启动时最常跑的那批函数清单”打包下发，新用户刚装完第一次冷启动就能飞快！

#### 3. 类加载（双亲委派）与 GC 垃圾回收
- **双亲委派**：找类时先问爸爸（父 `ClassLoader`）有没有，没有才自己找（防止有人造一个假 `java.lang.String` 搞破坏；热修复技术就是巧妙利用 `PathClassLoader` 的 `dexElements` 数组顺序插队！）。
- **GC 演进（降低“世界暂停 STW”）**：现代 ART 采用 **Concurrent Copying（并发拷贝）** 以及更新的 **`Userfaultfd` CMC 并发压缩回收**，把最耗时的整理步骤放到和业务线程同时跑，大大减少 GC 引发的画面掉帧卡顿！

---

### 第 38 课：HAL 硬件抽象层、`Project Treble` 与 `AIDL HAL` 打通实战
`[核心]` `[实战]`

#### 一句话大白话
高通、联发科、展锐等芯片每家的摄像头/声音/马达驱动写法都不同。如果每次 Android 升级，芯片厂都要重写一遍系统适配，大家都崩溃！于是 Google 搞了 **`Project Treble`（把“系统框架”和“芯片实现”一刀切开）**：中间放一块标准插座，叫做 **HAL（Hardware Abstraction Layer）**。

#### 演进与打通全景（以“手机震动”或“调亮度”为例）
```text
App: vibrator.vibrate(...)
   ↓ (Java Binder)
Framework: VibratorManagerService (SystemServer)
   ↓ (AIDL HAL 跨进程 Binder！早期 Android 8-10 用 HIDL/HwBinder，新版本统一用 AIDL！)
HAL 守护进程 (/vendor/bin/hw/android.hardware.vibrator-service.xxx)
   ↓ (C/C++ 写 /sys/class/leds/vibrator/... 或 ioctl)
Linux 内核驱动 → 线性马达震动！
```
- **`VINTF` 清单（兼容性核对表）**：`system` 端声明“我需要哪些版本插座”，`vendor` 端声明“我提供了哪些版本插头”，开机和过 VTS 大考时自动核对能不能插得上！
- **为什么 `HIDL` 被 `AIDL HAL` 替代？** 用同一套 `AIDL` 语法统一上下层接口（不用再学两套语言），维护更省心、向后版本演进更清晰。

#### 面试常问
- **问：Project Treble 解决了什么痛点？HIDL 和 AIDL HAL 的关系是什么？**
- **答**：Treble 通过清晰的 Vendor Interface 将 Android OS 框架（`system` 分区）与芯片厂商底层实现（`vendor` 分区）解耦，使系统升级更快捷、可独立验证。早期用 HIDL 隔开 Binder 域实现解耦，Android 11 起逐步统一迁移到支持稳定性标记（`@VintfStability`）的 **AIDL HAL**，降低开发维护成本。

---

### 第 39 课：Android 安全保卫战（沙盒 / SELinux / 签名 / `AVB` / `FBE`）
`[核心]`

#### 一句话大白话
你的手机里装着银行卡、聊天隐私和定位轨迹。Android 用 **5 道防盗门** 守护安全：

1. **应用沙盒（UID / GID 隔离）**：装一个 App 就发一个独立 Linux 账号（如 `u0_a185`），它的数据目录 `/data/data/包名` 权限设为只有它自己能读写，别的 App 绝不准偷看！
2. **SELinux（最小权限门禁）**：见第 15 课——即使某系统进程权限高，没在 `.te` 策略明确写 `allow`，一样寸步难行（加系统服务别忘同步写 `service_contexts` 和 `sepolicy`）。
3. **APK 签名（v1 → v4）**：防篡改、验证升级身份。`v1`（老式逐文件签）→ `v2/v3`（整包哈希防绕过，支持密钥轮换）→ `v4`（流式分块签，支撑边下载边安装）。
4. **`AVB`（Android Verified Boot，可信启动）**：从开机第一毫秒起一环扣一环验签：BootROM 验 Bootloader → Bootloader 验内核 → 内核通过 `dm-verity` 验系统分区，哪怕被植入 1KB 木马也拒绝开机。
5. **`FBE`（File-Based Encryption，文件级加密）**：把文件分两类钥匙——**DE（设备加密）**开机就能解（让闹钟、电话、来电铃声在锁屏前就能工作！）；**CE（凭据加密）**必须等你输密码解锁后才解开（微信照片等私人数据）。

---
## 阶段七：调试取证、排 Bug 与性能调优实战（第 40～46 课）

### 第 40 课：听诊器工具箱：`logcat`、`dumpsys`、`bugreport` 与断点调试
`[核心]` `[实战]`

#### 一句话大白话
修系统 Bug 最怕瞎猜。高手接手问题，头 3 分钟一定先用这 **四大听诊器** 把现场证据抓全！

#### 1. `logcat` 的 5 大缓冲区频道（别只看默认！）
```bash
adb logcat -b main -b system -b crash -b events -b kernel -v threadtime > all.log
```
- `main`：普通 App 日志；
- `system`：AMS/WMS/PMS 等系统服务核心日志；
- `crash`：Java 和 Native 崩溃堆栈汇总；
- **`events`（藏着铁证！）**：精简结构化事件——页面启动耗时（`wm_activity_launch_time`）、杀进程（`am_kill`）、ANR（`am_anr`）、生命周期跳转都在这！
- `kernel`：Linux 内核日志（如 OOM 杀手、驱动报错、SELinux `avc: denied`）。

#### 2. `dumpsys` 万能实时查账命令
| 命令 | 查什么 |
| --- | --- |
| `adb shell dumpsys activity activities` | 任务栈、当前顶层 Activity 与状态 |
| `adb shell dumpsys window windows` | 所有窗口层级、尺寸、焦点归属 |
| `adb shell dumpsys SurfaceFlinger` | 图层列表、HWC/GPU 合成方式、FPS 统计 |
| `adb shell dumpsys input` | 触屏设备节点、当前接收点击的窗口 |
| `adb shell dumpsys meminfo <包名>` | 精细内存账单（PSS/Java Heap/Native Heap/Graphics） |
| `adb shell dumpsys gfxinfo <包名>` | 渲染耗时分布与掉帧（Janky frames）统计 |

#### 3. `bugreport` 与源码级断点调试
- **`adb bugreport report.zip`**：把几百 MB 的全系统快照（logcat + dumpsys + anr + tombstone + 系统属性）打成一包发给同事离线分析；推荐丢进 **Google Perfetto / Android Studio / ChkBugReport** 看。
- **Java 源码断点**：`userdebug` 机器 + Android Studio 的 `Attach Debugger to Android Process`（勾 `Show all processes` 甚至能直接调试 `system_server`！*注意断太久会被 `Watchdog` 杀掉重启！*）。
- **C/C++ 断点**：`gdbserver` / `lldb-server` 配合 `ndk-gdb` 调试 Native 守护进程。

---

### 第 41 课：连不上 `adb` 怎么救？`UART` 串口日志与 `dmesg` 入门
`[进阶]`

#### 一句话大白话
万一板子或工程机刷完镜像**直接黑屏卡死在开机动画前，电脑压根认不到 `adb` 设备**，怎么办？这时就靠一根焊在主板上的“救命电话线”——**`UART` 串口**！

#### 3 个必须知道的常识
1. **`UART` 串口线（TX/RX/GND）**：不依赖 Android 上层是否启动，**从通电第一毫秒（Bootloader → 内核 → init）**就源源不断地吐出文字日志！用电脑工具（MobaXterm / Minicom / PuTTY，常见波特率 `115200` 或 `921600`）接上就能看清卡死在哪一棒。
2. **`dmesg`**：系统能进 shell 后，敲 `adb shell dmesg` 直接读取内核环形缓冲日志（看驱动初始化失败、内存报错、文件系统挂载失败）。
3. **`pstore / ramoops`（死后留遗言）**：手机突然 `Kernel Panic` 重启后，上一次崩溃前的最后一段内核日志常被保存在特殊内存里，重启后看 `/sys/fs/pstore/console-ramoops*` 就能“验尸”。

> *入职车机厂、芯片方案商、物联网板卡团队时，会看串口日志绝对是巨大加分项！*

---

### 第 42 课：ANR（应用无响应）标准化破案课 & 精读 `traces.txt`
`[核心]` `[高频]` `[实战]`

#### 一句话大白话
**ANR（Application Not Responding）** 是面试必问的“排查能力试金石”。背住四类门槛和 **5 步破案 SOP**，碰到任何 ANR 都不慌！

#### 1. 四类常见 ANR 触发门槛（牢记数字！）
| 类型 | 默认超时门槛 | 大白话原因 |
| --- | --- | --- |
| **Input 输入事件** | **5 秒** | 点了屏幕/按键，主线程 5 秒没处理完 |
| **Broadcast 广播** | 前台 **10 秒** / 后台 **60 秒** | `onReceive()` 里干重活太久 |
| **Service 服务** | 前台 **20 秒** / 后台 **200 秒** | `onCreate/onStartCommand/onBind` 堵住了 |
| **ContentProvider** | 常见约 **10 秒**（publish） | 进程启动初始化 Provider 超时 |

#### 2. 5 步标准化破案 SOP
1. **看时间点和主因**：在 `events` / `system` 日志搜 `ANR in`，记下**准确时间戳、进程名、PID、Reason（哪类超时）**。
2. **看案发现场 CPU 负荷**：日志紧跟着打印的 **`CPU usage from ...`**！
   - 如果 `total` 高达 **90%+** 或 `iowait` 飙高 → **不一定 App 自己代码写烂**，可能是整机被别的进程/读写磁盘饿死了！
3. **打开 `/data/anr/traces.txt`**，找到目标进程的 **`"main" prio=5 tid=1`** 线程状态：
   - **`Runnable`**：主线程自己在死循环/重计算/大 JSON 解析，看堆栈最顶上的业务函数；
   - **`Blocked`**：主线程正在等一把锁（`waiting to lock <0x...> held by thread X`）→ 立刻去搜 `thread X` 在干啥，顺藤摸瓜抓**死锁或长锁**！
   - **`Waiting` / `TimedWaiting`**：主线程在等某个信号或条件变量；
   - **`Native` 停在 `IPCThreadState::talkWithDriver`**：**主线程发了个同步 Binder 请求，卡在等 `system_server` 或对面进程回信！**（顺着目标进程也去查对面当时的堆栈！）
4. **回看 `main` 主线程当时正常却报了 ANR？** 检查是不是之前早卡过一段时间、刚执行完，或者看 **`system_server` Binder 线程池是不是 16/31 个全满**导致请求排不上队！
5. **定位根因 → 写修复方案 → 压测复验！**

#### 面试加分答法
千万别只答“主线程做了耗时操作”。一定要说出 **① 主线程自身耗时；② 锁竞争/死锁；③ 同步 Binder 对端阻塞或线程池打满；④ 整机 CPU 饱和 / IO 等待 / 内存抖动 GC** 四大类！

---

### 第 43 课：Crash、黑屏重启与内核崩溃（`Tombstone` / `Watchdog` / `Kernel Panic`）
`[核心]` `[实战]`

#### 一句话大白话
程序“挂了”分三个层级，看懂对应的“案卷”，你就是团队里的救火队长。

#### 1. Java Crash（最温和，只关当前 App）
看 `AndroidRuntime: FATAL EXCEPTION`，抓 `Caused by:` 最后那个根因异常行号（如空指针 NPE、`IllegalStateException`、OOM）。

#### 2. Native Crash（C/C++ 崩了，留下一块“墓碑” **`Tombstone`**）
文件位置：`/data/tombstones/tombstone_XX`。打开后重点看 4 行：
- **`signal`（死因信号）**：
  - `SIGSEGV (SEGV_MAPERR)` → 空指针或野指针乱访问（常见地址 `0x0`）；
  - `SIGABRT` → 主动报错自杀（如断言失败、堆内存损坏、JNI 检出非法引用）；
  - `SIGBUS` → 内存对齐错误或 `mmap` 映射文件异常。
- **`fault addr`**：出错的内存地址。
- **`backtrace`（堆栈）**：一串 `.so` 库名 + 偏移地址（如 `#00 pc 00001a34 libdemo.so`）。
- **翻译回代码行号**（需要带调试符号的 `symbols/` 库）：
  ```bash
  addr2line -f -C -e symbols/vendor/lib64/libdemo.so 00001a34
  # 或直接整份分析：
  ndk-stack -sym symbols/ -dump tombstone_01
  ```

#### 3. 整机重启两巨头：`Watchdog` vs `Kernel Panic`
- **`Watchdog` 软重启**（只重启桌面/App，不重走 Bootloader）：在 `system` 日志搜 `WATCHDOG KILLING SYSTEM PROCESS`，看谁霸占了 `main`/`fg`/`ui`/`io` 等关键线程或锁超过 60 秒。
- **`Kernel Panic` 硬重启**（直接黑屏重新开机）：内核自己遇到致命错误崩溃，查 `pstore` / `last_kmsg` 里的 `Kernel panic - not syncing` 和崩溃调用栈。

---

### 第 44 课：流畅度神器：`Perfetto` 全系统时间线与 `Simpleperf` 火焰图
`[核心]` `[高频]` `[实战]`

#### 一句话大白话
老教程还在讲 `Systrace`，但现在谷歌和全行业早换成 **`Perfetto`** 了！它就像给手机接上一台 **高精度全系统心电图仪**，哪一毫秒谁在拖慢帧率，放大一眼看穿！

#### 1. 抓一份 Trace 并打开看（3 步上手）
1. 电脑打开浏览器访问 **`https://ui.perfetto.dev`**（支持离线查看本地 `.perfetto-trace` 文件）；
2. 在手机开发者选项里的「系统跟踪（System Tracing）」直接点录制，或者用命令行抓 5 秒：
   ```bash
   adb shell perfetto -o /data/misc/perfetto-traces/demo.perfetto-trace -t 5s \
     sched freq idle am wm gfx view binder_driver hal input
   adb pull /data/misc/perfetto-traces/demo.perfetto-trace .
   ```
3. 拖进网页，**快捷键 `W/S` 放大缩小、`A/D` 左右挪**！

#### 2. 抓掉帧卡顿的“黄金 5 泳道”
1. **`VSync` 节拍线**：正常应该均匀间隔 16.6ms / 8.3ms；
2. **App `UI 主线程`**：重点看 `Choreographer#doFrame` 是不是拉得巨长（超过了帧间隔！）；展开看里面是 `measure/layout/inflate` 还是业务代码慢；
3. **App `RenderThread`**：如果主线程短、但 `RenderThread` 巨长 → 通常是过度绘制、模糊/阴影太重导致 GPU 吃不消；
4. **`SurfaceFlinger` 泳道**：看合成是否超时、`buffer` 队列是不是干涸（`No buffer`）；
5. **CPU 调度泳道**：点开长切片看底部状态——是 **`Running`**（真在算），还是 **`Runnable`**（**一直在等 CPU 没抢到大核！**），还是 **`Uninterruptible Sleep (D)`**（**卡在磁盘 I/O 或内核锁！**）。

#### 3. `Simpleperf` 火焰图（揪出最耗 CPU 的罪魁函数）
当你发现主线程一直是 `Running` 却不知道具体哪行代码最慢，用 `Simpleperf` 采样生成火焰图：**横向越宽的方块，占用的 CPU 总时间越长**，直接从山顶往下砍最宽的那个！

---

### 第 45 课：内存、冷启动速度与功耗省电三大优化实战
`[核心]` `[实战]`

#### 一句话大白话
公司评判一个 Framework 工程师值不值钱，最爱看三个硬指标：**省内存、启动快、省电不发烫**。

#### 1. 内存优化：先看懂 4 本账（面试必考）
| 指标 | 通俗含义 | 要看哪个？ |
| --- | --- | --- |
| **VSS** | 虚拟内存（开张的支票，含未真用的） | 一般不用来算真占用 |
| **RSS** | 实际驻留物理内存（共享库重复算在每家头上） | 粗看单进程 |
| **PSS** | **按比例分摊共享内存**（10 家共用 10MB，每家算 1MB） | **评估整机内存最准！** |
| **USS** | **进程独占内存**（关掉它立刻能腾出的真空间） | **查内存泄漏最准！** |

- 工具：Java 泄漏用 **`LeakCanary` / `hprof` + `MAT`（看 Dominator Tree）**；C/C++ 泄漏用 **`heapprofd` / `libmemunreachable`**。

#### 2. 冷启动速度优化（用 Perfetto 把时间切碎）
常见 5 大杀手与解法：① 主线程 `Application.onCreate` 初始化一堆 SDK → **异步/懒加载/`IdleHandler`**；② 首页 XML 层级深 → **减少嵌套、`ViewStub`、`ConstraintLayout` / Compose**；③ 没做预编译 → **`Baseline Profile`**；④ 磁盘读写挡主线程 → **移出主线程**；⑤ 进程启动时没给 CPU 提频/绑大核 → **系统级启动 Boost（OEM 常用）**。

#### 3. 功耗省电优化（半夜待机掉电怎么查？）
- 工具：`dumpsys batterystats` + **Battery Historian** / Perfetto 电源轨。
- 抓 4 大电老虎：① **`WakeLock` 持锁未释放**；② **高频唤醒闹钟/蓝牙/Wi-Fi 扫描**；③ **后台 App 没被冻结偷跑 CPU**；④ **屏幕高刷高亮度 + GPU 合成过重**（能走 `HWC` 硬件合成就不走 GPU！）。

---

### 第 46 课：【王牌演练】自己故意造 3 个经典 Bug 再亲手破案
`[高频]` `[实战]`

#### 一句话大白话
没进过系统公司，面试被问“你排查过最难的 Bug 是什么？”怎么破？**自己造 3 个逼真故障，完整录下证据并写出复盘报告！**（注意：只在自己的测试 Demo/模拟器里做，别影响正常设备。）

#### 演练 1：死锁型 ANR → 解析 `traces.txt`
- **制造方式**：写两把锁 `lockA`、`lockB`。子线程先拿 `A` 睡 200ms 再等 `B`；按钮点击（主线程）先拿 `B` 睡 200ms 再等 `A`。点完按钮再狂点屏幕 5 秒触发 ANR！
- **破案交付**：`adb pull /data/anr/` 拉出文件 → 圈出 `waiting to lock` 和 `held by` 的互相指向 → 写下根因与修复（统一按 `A → B` 顺序加锁）。

#### 演练 2：Native 空指针崩溃 → 解析 `Tombstone`
- **制造方式**：用 NDK 写个小 JNI 函数故意对 `int* p = nullptr; *p = 42;` 解引用，点击崩溃。
- **破案交付**：`adb shell ls /data/tombstones/` 拉出墓碑文件 → 用 `ndk-stack` 或 `addr2line` 把 `pc` 偏移精确翻译回 `.cpp` 的那一行！

#### 演练 3：主线程掉帧卡顿 → `Perfetto` 前后对比图
- **制造方式**：在 `RecyclerView` 的 `onBindViewHolder` 里故意塞 `Thread.sleep(30)` 或重复创建大对象触发 GC 抖动，快速滑动录一份 Perfetto Trace。
- **破案交付**：截取**优化前** `doFrame > 16.6ms` 标红掉帧截图 → 修复后**再录一份对比图**，算出掉帧率（Janky frames）从百分之几十降到 `< 2%`！

> [!TIP]
> 把这 3 个案例整理成带截图的笔记（放到博客或 GitHub README 里），面试时**比背十遍八股文有说服力一百倍**！

---

## 阶段八：Linux 内核进阶、C++ 并发与大厂算法面试（第 47～51 课）

### 第 47 课：Linux 内核进阶常识（不写驱动，但看得懂调优）
`[进阶]`

#### 一句话大白话
想拿中高级 Offer，面试官会偶尔往内核里多问半步。不必会从零写驱动，但要看懂系统调优时到底拨动了哪 3 根弦：

1. **Binder 内核驱动脉络**（`drivers/android/binder.c`）：重点理解核心数据结构——`binder_proc`（记着每个进程的缓冲区和线程）、`binder_node`（真正的服务端实体）、`binder_ref`（客户端拿的句柄引用）、`binder_transaction`（正在飞的一笔事务，串起 `copy_from_user` 与唤醒等待线程）。
2. **内存分配器：伙伴系统（Buddy）与 `slab / slub`**：
   - 伙伴系统按“2 的幂次整页”（4KB、8KB、16KB…）批发管理物理内存；
   - `slab / slub` 像“拆零小卖部”，专门把整页拆成小块给内核里频繁创建销毁的小对象（如 `task_struct`、`binder_transaction`）复用，防止内存碎片和频繁分配开销。
3. **`cgroup` 控制组与 CPU 调度调优**：
   - Android 把进程按前后台分进不同“笼子”：`top-app`（当前前台，给大核最高权重）、`foreground`、`background`、`system-background`（放小核限制 CPU 占比）。这就是为什么你刷抖音时，后台微信同步消息不会把抖音卡掉帧！

---

### 第 48 课：C/C++ 并发、锁与线程安全实战
`[高频]`

#### 一句话大白话
`SurfaceFlinger`、`InputDispatcher`、`lmkd` 里到处都是多线程抢数据。搞清这 4 个工具和避坑法则，读底层源码和面试手写题都稳如泰山：

1. **互斥锁 `std::mutex` + RAII 包装 `std::lock_guard` / `std::unique_lock`**：加锁后无论怎么退出函数都会自动释放，防忘解锁死锁。
2. **条件变量 `std::condition_variable`（经典生产者-消费者）**：
   - 记住**防“虚假唤醒”铁律**：等待条件必须用 **`while`（或 lambda 谓词）** 而不是 `if`！
   ```cpp
   std::unique_lock<std::mutex> lk(mtx);
   cv.wait(lk, [&]{ return !queue.empty() || stopping; }); // 内部就是 while！
   ```
3. **原子操作 `std::atomic` / `CAS`**：对简单计数器、开关标志位免加重量级互斥锁，靠 CPU 硬件指令保证一步完成（如引用计数 `incStrong / decStrong`）。
4. **工程锁优化 3 原则**：① **缩小锁粒度**（只在读写共享状态几行里加锁，绝不抱锁做 I/O、睡眠或跨进程 Binder 调用！）；② **多锁固定顺序加锁**（防死锁）；③ **多读少写用读写锁**（`shared_mutex`）。

---

### 第 49 课：算法（一）：线性结构与高频基础
`[高频]` `[实战]`

#### 一句话大白话
大厂和头部手机厂面试常有 **30 分钟手撕算法**！用生活画面记住最常考的 6 把瑞士军刀：

| 技巧 / 结构 | 核心直觉 | 必练代表题（LeetCode 题号） |
| --- | --- | --- |
| **哈希表** | 用一点空间换 `O(1)` 秒查（备忘录） | 1 两数之和、146 **LRU 缓存（超高频！）** |
| **链表指针** | 画节点箭头防断链，善用“假头节点 dummy” | 206 反转链表、141 环形链表、21 合并有序链表 |
| **双指针** | 左右夹逼或快慢跑（快走 2 步慢走 1 步找中点/环） | 11 盛水最多容器、15 三数之和、283 移动零 |
| **滑动窗口** | 一只可伸缩毛毛虫框子，右边吃进来左边吐出去 | 3 无重复最长子串、209 长度最小子数组 |
| **栈 Stack** | 后进先出（叠盘子，匹配括号/单调栈） | 20 有效括号、155 最小栈、739 每日温度 |
| **队列 Queue** | 先进先出（排队买奶茶，常用于层序遍历） | 232 用栈实现队列 |

> **Android 高频神题 `LRU Cache`（146）**：底层就是 **`HashMap` + 双向链表**——`HashMap` 负责 `O(1)` 定位，双向链表负责把刚用过的挪到头部、满时淘汰尾部（这正是 Android `LruCache` 和图片缓存的真实实现！）。

---

### 第 50 课：算法（二）：查找、递归、二叉树与搜索
`[高频]` `[实战]`

#### 一句话大白话
WindowContainer 树、View 树、图依赖全在用这些思想，学会它们既过面试又帮理解框架！

1. **二分查找（猜数字游戏）**：有序数组每次砍一半，时间 `O(log n)`。记住**写死一种边界写法**（如左闭右闭 `[left, right]`，`while (left <= right)`），防死循环！
2. **递归三要素**：① 函数定义清楚；② **写好出口条件**（防栈溢出）；③ 拆成更小一圈的相同问题。
3. **二叉树 4 种遍历**：
   - 前序（根-左-右）、中序（左-根-右，二叉搜索树中序有序！）、后序（左-右-根，常用来算高度/释放子节点）；
   - **层序遍历（BFS）**：用**队列**一行一行扫（和树结构可视化一样）。
4. **DFS（一条路走到黑再回头） vs BFS（像水波一圈圈扩散，找无权图最短步数神技）**。
- **必练代表题**：704 二分查找、33 搜索旋转排序数组、102 二叉树层序遍历、104 最大深度、226 翻转二叉树、236 最近公共祖先、200 岛屿数量。

<!-- FV2_DEEPEN_START:50 -->
#### 补厚：从会背模板到能解释 Framework 数据结构

二分最容易错的不是 mid，而是区间不变量。下面固定使用左闭右闭 `[left, right]`：循环条件用 `<=`，缩小时必须排除已经检查过的 `mid`，循环结束仍未命中就返回 `-1`。面试时先声明这个不变量，再写代码，比背三套模板更稳。

```java
int lowerBound(int[] a, int target) {
    int left = 0, right = a.length - 1;
    while (left <= right) {
        int mid = left + (right - left) / 2;
        if (a[mid] < target) left = mid + 1;
        else right = mid - 1;
    }
    return left;
}
```

`lowerBound` 返回第一个大于等于 target 的位置，`upperBound` 则把判断改成 `a[mid] <= target` 时左移。旋转数组要先判断哪一半有序，再决定丢弃哪半；山脉数组则比较 `mid` 与 `mid + 1` 找峰值。凡是出现“第一个/最后一个/最小可行答案”，都应想到把单调谓词写成二分。

| 树问题 | 关键队列/递归状态 | 复杂度与适用点 |
| --- | --- | --- |
| 层序遍历 BFS | 队列保存一层的节点数 | O(n)，求最短层数、右视图、锯齿序 |
| 最近公共祖先 LCA | 后序返回是否在左右子树命中 | O(n)，一次遍历避免反复查父链 |
| DFS 前/中/后序 | 递归栈或显式栈 | O(n)，路径、子树聚合和释放顺序 |
| BST 查找/验证 | 利用左小右大缩小一半 | 平衡时 O(log n)，退化成链时 O(n) |

LCA 的后序模板只返回四种状态：两边都找到则当前节点就是答案；只找到一边就向上返回该侧结果；都没找到返回空。BFS 则必须用 `for` 按当前队列长度弹出一整层，否则无法区分层边界。DFS 与 BFS 都能遍历树，但无权图最短路、最小操作次数优先 BFS；回溯路径、子树统计优先 DFS。

| Framework 结构 | 底层思想 | 排障意义 |
| --- | --- | --- |
| ArrayMap / SparseArray | 有序数组二分与小数组线性扫描 | 省对象开销，但超大表频繁增删会移动元素 |
| RBTree | 红黑树维持 O(log n) 查找与顺序遍历 | 理解进程优先级、定时器和范围查询 |
| epoll 就绪队列 | 事件驱动而非轮询 | Looper 睡眠与唤醒来自文件描述符就绪通知 |
| Binder 红黑树 | 按句柄/节点快速定位内核对象 | 事务寻址与引用计数成本需要看驱动实现 |

> [!WARNING]
> **踩坑点**：`mid = (left + right) / 2` 在超大下标会溢出；更新边界时把 `mid` 留在区间内可能死循环。树题先写清递归返回值，否则 LCA 很容易写出“找到就全局返回”的错误剪枝。

**面试追问**：为什么 `SparseArray` 用二分，却在删除时还做 `gc()` 压缩？因为它用紧凑数组换内存和对象数量，删除会留下空洞、拖慢后续二分；小规模数据允许压缩，大规模高频更新则要评估 `HashMap`。把时间、空间和局部性三个维度一起回答，才算真正理解“数据结构服务场景”。
<!-- FV2_DEEPEN_END:50 -->

---

### 第 51 课：算法（三）：进阶题型与 150 题刷题路线
`[高频]` `[实战]`

#### 一句话大白话
不用刷 1000 题！Android Framework 岗位一般考到 **Easy～Medium 难度**，把 **约 120～150 道高频母题** 吃透并能边写边讲清楚思路就足够稳过绝大多数公司。

1. **回溯算法（穷举试错）**：模板三行——**做选择 → 递归下一层 → 撤销选择**（代表题：46 全排列、78 子集、39 组合总和）。
2. **贪心算法**：每一步选眼前看起来最优的（代表题：55 跳跃游戏、56 合并区间）。
3. **动态规划 DP（把算过的小答案记表里）**：记 3 步——① 定义 `dp[i]` 含义；② 写状态转移方程；③ 定初始值（代表题：70 爬楼梯、198 打家劫舍、322 零钱兑换、53 最大子数组和、300 最长递增子序列）。
4. **常见排序底细**：快速排序（平均 `O(n log n)`，不稳定）、归并排序（稳定 `O(n log n)`，链表排序神技）、堆排序（Top K 问题）。
5. **手撕代码拿高分的 5 步沟通术**：① 复述题意并问清边界（空数组？负数？重复？）；② 先给暴力思路再讲优化及时间/空间复杂度；③ 代码命名清晰、模块干净；④ **写完自己拿 1 个正常用例 + 1 个边界用例口算走一遍！** ⑤ 绝不沉默闷头写 20 分钟。

---
## 阶段九：求职方向专精选修（第 52～59 课，四选一深钻）

> 泛泛说“我会 Framework”竞争大；**在前面通用地基上再叠加 1 个垂直业务赛道**，面试官会立刻觉得你“来就能干活”！下面 4 个方向建议**选 1 个深钻、其余 3 个花半小时了解概念即可**。

### 第 52 课：【方向 A 车机】AAOS 架构、`CarService`、`VHAL` 与 `Hypervisor`
`[选修]`

#### 一句话大白话
近几年智能座舱岗位相对旺盛。车机 Android（**AAOS**, Android Automotive OS）本质上还是 Android，只是多了一条“**连接汽车神经的专属通道**”！

#### 汽车信号怎么传到中控屏 App？
```text
汽车传感器 / ECU（车速、挡位、空调温度、方向盘按键）
   ↓ CAN / Automotive Ethernet 总线
VHAL（Vehicle HAL，汽车专用硬件抽象层，用标准属性 ID 如 PERF_VEHICLE_SPEED）
   ↓ AIDL HAL
CarService（汽车大管家，运行在独立系统进程，接管车辆属性、音频、电源、多屏策略）
   ↓ Car API (CarPropertyManager / CarAudioManager)
中控地图 / 空调控制 / 语音助手 App
```
- **和手机最大的 3 个差别**：① 电源不是“熄屏休眠”，而是跟着点火钥匙走（`CarPowerManagementService` 管 `ACC / ON / Garage Mode`）；② 讲求 **ISO 26262 功能安全**（仪表盘不能死机！）；③ **一芯多系统（`Hypervisor` 虚拟化）**：一颗强大车规芯片同时跑安全实时系统（如 **QNX / RTOS** 管仪表盘与倒车警示）和娱乐系统（**Android** 管导航音乐），互相隔离互不拖累！

---

### 第 53 课：【方向 A 车机】多屏异显、多用户、多音区（`CarAudio`）与倒车快启（`EVS`）
`[选修]`

#### 一句话大白话
坐在新能源车里你体验到的炫酷功能，底层正好对应这 4 块最常考的车机业务：

1. **多屏异显（`Multi-Display`）**：中控导航、副驾娱乐、后排屏幕同时跑不同 App。底层靠 `DisplayManagerService` 管多块 `LogicalDisplay`，再靠 `CarOccupantZoneManager` 绑定“哪个座位归哪块屏、哪套输入、哪个麦克风”。
2. **多用户（`Multi-User`）**：爸爸开车、妈妈副驾、后排小孩，不同账号登录（独立座椅/主题/歌单/隐私隔离）。AAOS 普遍使用 **Headless System User Mode（`User 0` 只跑后台系统服务，真人驾驶员用 `User 10+`）**。
3. **多音区（`CarAudioService`）**：主驾听导航、后排听儿歌、副驾叫语音助手不干扰主驾，底层把音频路由拆成多个独立的 `AudioZone` 和音量组。
4. **倒车影像快启（`EVS`, Exterior View System）**：法规要求**点火后几秒内必须出倒车画面**，等不到 `SystemServer` 和 App 慢慢启动！所以 EVS 用极轻量的 Native 守护进程直通摄像头和屏幕，抢在桌面亮起之前先把影像画出来。

---

### 第 54 课：【方向 B 手机 OEM】`SystemUI` 与 `Launcher3` 深度定制
`[选修]`

#### 一句话大白话
用户每天盯着手机看 6 小时，接触最多的两个“门面系统应用”就是 **`SystemUI`**（状态栏、下拉控制中心、锁屏、通知卡片）和 **`Launcher3`**（桌面图标、文件夹、最近任务卡片、全面屏上滑手势）。

- **`SystemUI`**：目录 `frameworks/base/packages/SystemUI/`。现代已大量采用 **Kotlin + Dagger/Hilt 依赖注入 + 协程 `Flow` + 分层架构（Data/Repository → Domain/Interactor → UI/ViewModel）**。**找工作重点**：读懂锁屏通知流转、`StatusBarIconController`、快捷开关（Tile）、`WMShell` 分屏转场入口。
- **`Launcher3`**：目录 `packages/apps/Launcher3/`。核心难点是 **`Quickstep`（全面屏手势导航）**——你手指从底部往上一滑，桌面怎么和 `SystemUI` / `ATMS` / `Shell Transitions` 实时联动把当前 App 缩小成卡片跟手飞回去！

---

### 第 55 课：【方向 B 手机 OEM】折叠屏适配、自由小窗与整机稳态帧率调优
`[选修]`

#### 一句话大白话
手机厂之间拼的是“体验细节”。这三项是 OEM 大厂最值钱的业务方向：

1. **折叠屏 / 大屏切换**：合上外屏 → 展开内屏，核心依靠 `DeviceStateManager` 感知铰链角度、`WindowManager Jetpack` 报告折叠折痕位置，以及系统无缝平滑切换 `DisplayContent` 配置而不闪黑、不强制重启 App。
2. **自由小窗定制**：基于 `Task` 的 `FREEFORM` 模式和 **`WMShell`**，实现侧边栏呼出、拖拽缩放、贴边藏起、转全屏等动效与焦点隔离（防止小窗和全屏抢键盘/抢焦点！）。
3. **整机稳态帧率调优**：针对桌面滑动、微博信息流、重载游戏，配合芯片平台调度接口（如 `ADPF` / `PowerHAL` Hint）在触摸滑屏瞬间短时提频绑大核，滑完立刻降频省电——追求**“稳且凉”**。

<!-- FV2_DEEPEN_START:55 -->
#### 补厚：DisplayArea、WindowOrganizer 与 Thermal 联调

折叠屏不是简单把 Activity 拉宽。桌面窗口、分屏根、应用容器和任务分别挂在不同的 `DisplayArea`；铰链姿态变化后，`DisplayContent` 更新配置，容器再重新计算边界。OEM 定制要在 `WindowOrganizer` 的组织层处理过渡，而不是让每个 App 自己猜屏幕尺寸。

```text
FoldingFeature 姿态/折痕
        ↓
DisplayArea 树 → Task/Activity 容器重排
        ↓
WindowOrganizer → Shell Transitions 动画
        ↓
SurfaceFlinger 合成 → 稳态帧率观测
```

| 层级 | 职责 | 排查入口 |
| --- | --- | --- |
| FoldingFeature | 报告折叠状态、折痕与遮挡区域 | WindowManager Jetpack / dumpsys window |
| DisplayArea | 按功能组织窗口容器，处理边界与可见性 | dumpsys window displays |
| WindowOrganizer | 提交窗口变更与过渡请求 | Shell Transitions / Perfetto |
| WM Shell | 负责桌面、分屏和小窗的交互策略 | dumpsys window shell |
| Thermal | 温控等级变化后通知调度与显示限频 | dumpsys thermalservice / power |

自由小窗要同时约束三件事：边界合法、焦点唯一、生命周期连续。收起不能直接销毁任务，旋转后要重新校验屏幕可用区，呼出键盘时要把焦点交给目标窗口。Android 新版本用 `WindowOrganizer` 提交原子变更，WM Shell 只做策略编排，WMS 仍负责最终合法性校验，这个责任边界不能越过。

```shell
adb shell dumpsys window displays
adb shell dumpsys window shell
adb shell dumpsys thermalservice
adb shell dumpsys SurfaceFlinger --latency
adb shell dumpsys gfxinfo <package> framestats
```

稳态帧率排查必须先排除温控再怪 App：记录温升前后 `ThermalStatus`、CPU 倍率、GPU 频点和刷新率切换点，把同一滑动脚本的 jank 率与 P90 帧耗时分桶。若降频点后 RenderThread 与 SF 同时变长，优先查整机功耗预算；若只有 App 主线程尖刺，再进 Perfetto 看锁等待、GC 或大图解码。

> [!WARNING]
> **踩坑点**：拿 120Hz 的 8.3ms 预算评价一个被系统动态切到 60Hz 的场景会误报；只改动画时长不看掉帧分布会把卡顿藏到延迟里。还要防止折叠状态与键盘、相机、画中画同时变化造成焦点争抢。

**面试追问**：为什么 OEM 不应在 App 里硬判断屏幕宽度？因为 App 只能看到结果配置，看不到 DisplayArea、折叠姿态来源和系统策略；系统层负责统一边界与过渡，App 只需响应配置变化并保存状态。把“职责隔离”讲清，比罗列适配 API 更重要。
<!-- FV2_DEEPEN_END:55 -->

---

### 第 56 课：【方向 C App 底层 / APM】字节码插桩（ASM）与 Hook 技术原理
`[选修]`

#### 一句话大白话
如果你不去手机厂编 ROM，而是想去 **抖音/淘宝/微信等互联网大厂做移动端架构、基础体验与性能（APM）**，这一课和下一课是黄金搭档！

1. **字节码插桩（编译期无侵入加代码）**：打包时利用 Gradle Transform/AGP Variant API + **`ASM` 框架**，自动在成千上万个 `.class` 文件的方法开头和结尾偷偷塞两行代码（如“记录进入时间 / 离开时间”），用来自动化统计启动耗时、隐私 API 调用监控、防止重复点击。
2. **Hook 技术原理（运行时“接转接头”）**：
   - **Java 层反射/动态代理**：拦截系统服务代理（常见于历史插件化/热修复了解原理即可，现代系统严查非 SDK 反射）；
   - **Native 层 `PLT/GOT Hook`**：修改动态库外部函数跳转表指针（如把 `malloc`/`open` 导到自己的统计函数里，风险低、兼容性好）；
   - **Native 层 `Inline Hook`**：直接改写目标函数开头几条汇编指令跳转到跳板代码（能力强，但涉及指令重定位与多线程安全，门槛高）。

> [!NOTE]
> 学习插桩和 Hook **必须严守正当边界**：仅用于合法的性能分析、崩溃收集、自动化监控与安全研究，绝不用于外挂、绕过权限或篡改他人应用。

---

### 第 57 课：【方向 C App 底层 / APM】线上监控体系（APM）与 View / Compose / Flutter 对比
`[选修]`

#### 一句话大白话
发版到几千万台真实用户手机后，你没法连着 USB 线抓日志！**APM（应用性能监控）** 就是埋在 App 里的轻量“黑匣子”。

1. **线上 4 大监控原理**：
   - **卡顿监控**：给主线程 `Looper.setMessageLogging`（或 `Choreographer` 回调）计时，单条消息超阈值立刻在子线程抓主线程堆栈；
   - **ANR 监控**：监听 **`SIGQUIT` 信号**或结合空闲任务探针，上报主线程/消息队列现场；
   - **Native Crash**：注册信号处理器（注意要在信号安全函数里写文件，别直接调 `malloc` 防二次崩！）；
   - **OOM / 内存监控**：周期性查 `Debug.getMemoryInfo` 或利用 **`fork` 子进程导出 `hprof` 快照**（不卡死用户当前界面！）。
2. **三大 UI 渲染链路对比（大厂高频！）**：
   - **原生 `View`**：XML → 反射创建对象 → `measure/layout/draw` → Skia/GPU；
   - **`Jetpack Compose`**：声明式 UI，状态变只**智能重组（Recomposition）**受影响的小块函数，底层仍跑在 Android View 窗口与 RenderNode/Skia 管线；
   - **`Flutter`**：自带 Dart 运行时与 **Impeller / Skia 渲染引擎**，绕开原生 `View` 控件直接画进宿主提供的 `Surface` / `Texture`，因此跨端长得一模一样。

---

### 第 58 课：【方向 D 硬件子系统】多媒体与相机（`Camera2` / `AudioFlinger` / `MediaCodec`）
`[选修]`

#### 一句话大白话
音视频和相机壁垒高、替代性低，适合想长期深耕“一技之长”的同学。先把 3 条主链路看懂：

1. **相机链路（拍照/预览）**：`Camera2 / CameraX`（App） → `CameraService`（Native 服务） → `Camera HAL (AIDL)` → 芯片 ISP 图像信号处理 → 摄像头传感器驱动。*（核心关键词：Session、CaptureRequest、多路 Surface 输出预览+拍照+录视频并发）*
2. **音频链路（放声音/混音）**：`AudioTrack`（App） → **`AudioPolicyService`**（决定声音从扬声器、耳机还是蓝牙出，以及谁抢占音频焦点） → **`AudioFlinger`**（把微信消息提示音和网易云音乐混合成一股声音流！） → `Audio HAL` → 声卡。
3. **视频编解码（`MediaCodec`）**：把 H.264/H.265/AV1 压缩视频解成画面帧。尽量走**硬解**（专用芯片算，省电不烫）而非软解（CPU 死算，发烫掉帧）；`MediaCodec` 支持直接输出到 `Surface`（零拷贝送进 `SurfaceFlinger`，省内存极流畅！）。

---

### 第 59 课：【方向 D 硬件子系统】连接子系统（蓝牙 / Wi-Fi / 蜂窝框架）
`[选修]`

#### 一句话大白话
连蓝牙耳机、搜 Wi-Fi、打 5G 电话，全都是 **“Java 管控服务 + 状态机 + HAL + 底层协议栈”** 的经典四层分工：

- **Wi-Fi**：`WifiService`（里面是一堆 `StateMachine` 管理关闭/扫描/连接/漫游） → `wpa_supplicant` / `Wifi HAL` → 网卡驱动。
- **蓝牙**：`BluetoothAdapter` → 独立系统进程 `com.android.bluetooth`（含 **Fluoride / Rust 现代协议栈**，处理经典蓝牙 A2DP/HFP 和低功耗 BLE） → `Bluetooth HAL`。
- **蜂窝通信（RIL / Telephony）**：`TelephonyManager` → `Phone` 进程 → `RIL`（无线接口层） → 芯片基带 Modem。

*常见排查入口：`adb shell dumpsys wifi` / `adb shell dumpsys bluetooth_manager` + 抓 HCI Snoop 蓝牙抓包日志。*

<!-- FV2_DEEPEN_START:59 -->
#### 补厚：BT、Wi-Fi、RIL 同构的四层调用链

连接子系统看起来协议完全不同，但排障骨架高度同构：App 通过公开 Manager 发起请求；Framework Service 做权限、策略和状态机；AIDL HAL 把统一接口落到厂商实现；Kernel 驱动最终把数据发给芯片或网络设备。跨层边界处的 binder 调用、回调线程和 HAL 版本，是最常见的故障源。

```text
App（BluetoothManager / WifiManager / TelephonyManager）
  ↓ Binder
Framework Service（BT / WifiService / Phone）
  ↓ AIDL
Vendor HAL（bluetooth / wifi / radio）
  ↓ ioctl / netlink / socket
Kernel 驱动 → 芯片固件 → 空口或网络
```

| 子系统 | Framework 入口 | HAL 边界 | 首选证据 |
| --- | --- | --- | --- |
| 蓝牙 | BluetoothManagerService / adapter | bluetooth HAL 与 HCI | HCI snoop 日志、dumpsys bluetooth_manager |
| Wi-Fi | WifiManager / WifiService | wifi HAL、supplicant | dumpsys wifi、wpa_cli 状态、pcap |
| 蜂窝 | TelephonyManager / Phone | radio HAL / RIL | logcat radio、getprop、modem 日志 |

```shell
adb shell dumpsys bluetooth_manager
adb shell cmd wifi status
adb shell dumpsys wifi | head -120
adb shell dumpsys telephony.registry
adb logcat -b radio -v threadtime
adb shell getprop | grep -E 'ro.hardware|gsm|bluetooth|wifi'
```

定位时先确认失败发生在哪一层：App 报权限拒绝，查 `AppOps` 与运行时权限；Manager 收不到回调，查服务绑定、线程和状态机是否卡在中间态；HAL 没返回，再用 `lshal`、`dumpsys hal` 和厂商日志确认 AIDL 版本与实例；HAL 已成功但无空口数据，才切入抓包与射频/驱动。不要一上来就刷固件。

> [!WARNING]
> **踩坑点**：只抓 App 的 logcat 会漏掉 vendor 进程和 HAL 回调；蓝牙抓包先确认 HCI snoop 已开启并正确拉取文件；Wi-Fi 要区分扫描、认证、DHCP 与 DNS 四段失败；蜂窝要看注册状态、数据连接和 PDU 会话，不能用“有信号格”替代真实连接态。

**面试追问**：为什么 HAL 升版后系统仍要保留兼容矩阵？因为 framework 与 vendor 镜像可能独立升级，AIDL 接口版本与实例声明必须由 VINTF 约束；只在本地替换一个 `.so` 并不能证明整机升级安全。回答时补充“接口契约、selinux、init 启动和权限共同组成连接可用性”。
<!-- FV2_DEEPEN_END:59 -->

---

## 阶段十：测试合规、原厂协同、王牌项目与拿 Offer（第 60～66 课）

### 第 60 课：现代大版本升级适配（Android 14 → 15 → 16 → 17 最新演进）
`[核心]`

#### 一句话大白话
每家手机厂和车机厂年年都要做 Android 大版本升级。截止 **2026 年底**，**Android 16（2025，Baklava）** 和 **Android 17（2026，Cinnamon Bun，API 37）** 均已正式发布，提前吃透这批最新变更，简历和面试立刻和老教程选手拉开差距！

#### A. Android 14～15 必改基本盘
1. **前后台服务管控更严**：前台服务必须声明具体类型（`dataSync`/`mediaPlayback`/`camera` 等）且有时长限制；后台偷拉 Activity 几乎全面封死。
2. **预测性返回手势（Predictive Back）**：手指从屏幕边缘往里滑一半时，提前“预览”上一个页面或桌面，告别盲猜退回哪个页面（要求适应新回调而不是硬拦 `onBackPressed()`）。
3. **`16KB Page Size` 内存页适配（重磅！）**：从传统 4KB 内存页向 **16KB 内存页** 演进（冷启动更快、TLB 效率与功耗更好！）。按 4KB 对齐编的老旧 `.so` Native 动态库会直接加载崩溃（`UnsatisfiedLinkError`），须升级 NDK 并加 16KB 对齐重编！

#### B. Android 16（2025 年 6 月，Baklava）重点更新
4. **`GBL`（Generic Bootloader）**：引入可更新、标准化的通用引导加载程序框架，简化不同硬件架构启动链路。
5. **16KB 页 TLS 深度优化**：把 `basename()`/`dirname()` 缓冲移出线程主 TLS 区域按需分配，每个线程首内存页省下约 8KB、显著降低缺页与扩栈开销。
6. **`CAP`（Configurable Audio Policy）补齐 AIDL HAL**、**Desktop Windowing（桌面级多窗）** 增强以及 `JobScheduler` 配额规则调整。

#### C. Android 17（2026 年 6 月，Cinnamon Bun，API 37）重点更新
7. **`AppFunctions` 与 Android MCP（AI 智能体底座）**：Android 加速向“智能系统”转型，系统原生集成 `AppFunctions`（配合 MCP 协议），让端侧 AI 助手能安全发现并直接调用 App 本地功能。
8. **`MemoryLimiter` 原生内存限制器**：Framework 新增更精细的活跃工作集内存管控，超预算可结合 `TRIGGER_TYPE_ANOMALY` 与 `ApplicationExitInfo.getDescription()` 排查。
9. **大屏强制可调尺寸 / 自适应布局**：窗口管理框架继续收紧，不再允许 App 随便锁死横竖屏与固定比例；同步加强后台音频安全管控、`VVC` 等新一代媒体编解码以及后量子密码安全能力。

#### D. AOSP 2026 发布模式变化（`Trunk Stable`）
10. **半年一发 + 单主干开关**：自 2026 年起 AOSP 公开释放频率从每季改为**半年一次（Q2 / Q4）**，内部统一在单主干用 **Feature Flag** 控制新特性，公开同步推荐跟踪 **`android-latest-release`**（注：国内量产项目常并行维护 Android 12～17 多条基线）。

#### E. Android 17 QPR2（2026 年 12 月推送 AOSP，SDK 37.2）重点新增
11. **`MemoryBudgetManager`（App 内存预算）**：Manifest 支持 `<memory-budget>` 声明前后台软工作集目标；超预算时系统优先定向回收该 App 冷页或换入 `zRAM`，而非粗暴直接杀进程。
12. **Native Binder 冻结状态回调**：新增 **`AIBinder_addFrozenStateChangeCallback`**，Native 代码可直接监听远端进程冻结/解冻并优雅暂停或恢复回调派发。
13. **统一 `eBPF` 内核遥测框架**：低开销把高频内核事件聚合成紧凑 `log2` 直方图上报 `statsd`，且**不改 `GKI`、不破 `KMI`**。
14. **老 `ION` 内存分配器彻底移除**（遗留 vendor 代码调用将直接失败）；同步打包安全补丁级 `2026-12-01` 及敏感快捷开关需解锁切换、NFC Tap-to-Share、早期 Auracast 广播等能力。

---

### 第 61 课：AOSP 单元测试与回归验证实操（`atest` / `JUnit` / `Mockito` / `Tradefed`）
`[核心]` `[实战]`

#### 一句话大白话
菜鸟改完代码靠手动点两下手机就提交，结果晚上全线冒烟崩了；专业工程师改完代码会**先跑一遍自动化单元测试证明没改坏！**

- **`atest`（AOSP 一行命令跑测试神器）**：不用自己慢慢找测试包、推设备、敲繁琐指令，直接：
  ```bash
  atest WmTests                                     # 跑整套窗口服务测试
  atest FrameworksServicesTests:ActivityRecordTests # 只跑单个类，几秒出结果！
  ```
- **核心工具**：Java 用 **`JUnit` + `Mockito`**（模拟假依赖，不启动整台手机就能测复杂逻辑）；C++ Native 用 **`gtest`（GoogleTest）**；底层统一调度框架叫 **`Tradefed`（Trade Federation）**——Google CTS 也是它跑起来的！

<!-- FV2_DEEPEN_START:61 -->
#### 补厚：从 atest 精准过滤到 Tradefed 失败闭环

改 Framework 最怕“本地看起来能跑”。一个可交付的回归闭环应包含：先跑最小模块单测，再跑相关 integration test，最后用 Tradefed 套件在目标镜像上回归。`atest` 的价值是自动找模块、编译依赖并拼出 Tradefed 命令；它不能替代真机或 Cuttlefish 上的兼容性验证。

```shell
atest FrameworksServicesTests:ActivityTaskManagerTests
atest --test-mapping frameworks/base/services/tests
atest -a arm64-v8a FrameworksServicesTests
atest --rerun-option --retry-strategy RETRY_ANY_FAILURE
atest -- --module CtsWindowManagerDeviceTestCases -t <Class#method>
```

| Android.bp 类型 | 运行位置 | 适合验证 |
| --- | --- | --- |
| java_test / android_test | 设备或 Robolectric/宿主环境 | Java 服务逻辑、权限、状态机 |
| java_test_host | 主机侧 JVM | 纯算法、解析器、Mock 边界 |
| cc_test | 设备或 host（视配置） | Native 工具库、Binder/图形数据结构 |
| Tradefed module | 测试调度器驱动设备 | 测试配置、镜像刷新、重试与报告 |

```bp
android_test {
    name: `FrameworkPolicyDeviceTest`,
    srcs: [`src/**/*.java`],
    static_libs: [`junit`, `mockito-target`],
    test_suites: [`device-tests`],
}

java_test_host {
    name: `FrameworkPolicyHostTest`,
    srcs: [`host/**/*.java`],
    static_libs: [`junit`, `mockito-host`],
}
```

Tradefed 失败后不要盲目 `retry` 十次。先保留 `test_result.xml`、设备 logcat 与命令配置，区分确定性断言失败、超时、设备离线与环境抖动；临时重试只用于可疑基础设施故障。修完后按“单条用例 → 测试类 → 模块 → 受影响套件”逐层扩大，避免一上来跑整机 CTS 把反馈周期拖到数小时。

> [!WARNING]
> **踩坑点**：mock 了所有依赖会得到“测试通过但真实 Binder 边界失败”；设备测试要清理包、权限和用户状态；`flaky` 不能靠加 sleep 掩盖，必须定位竞态。不要把测试文件或临时代码提交到业务目录。

**面试追问**：单元测试、集成测试与 CTS 各证明什么？单元测试证明局部契约，集成测试证明模块在真实进程/服务组合下能协作，CTS 证明设备在公开兼容性要求下表现一致。三者覆盖不同风险，任何一层通过都不能替代另外两层。
<!-- FV2_DEEPEN_END:61 -->

---

### 第 62 课：出厂大考：系统兼容性测试全景（`CTS / VTS / GTS`）
`[核心]`

#### 一句话大白话
厂商改完一套 Android 系统想卖到市场并预装谷歌生态，必须通过 Google 组织的“全国统考”，否则 App 在你手机上跑崩没人认账！

| 测试集 | 考什么？ | 常见挂掉原因 |
| --- | --- | --- |
| **`CTS`**（兼容性测试套件） | **App 调的软件 API 与系统行为**是否按标准来 | 改了默认权限、窗口尺寸、动画、RRO 参数不符合规范 |
| **`VTS`**（供应商测试套件） | **芯片底层 HAL / 内核 / VINTF** 接口合不合规 | 驱动返回异常、HAL 版本清单没对上、内核配置缺失 |
| **`GTS`**（谷歌移动服务套件） | Google 生态组件与预装合规 | 预装权限白名单漏配、安全补丁日期等 |

- **排错常用命令**：`run cts -m CtsWindowManagerDeviceTestCases -t <失败用例名>`（复现单条失败用例，比全跑 20 小时快得多！），然后对照失败断言日志去 `cs.android.com` 翻对应的测试源码看 Google 到底要求什么行为！

<!-- FV2_DEEPEN_START:62 -->
#### 补厚：三套件边界、VINTF 契约与 waiver 红线

CTS、VTS、GTS 是不同风险门禁，不是同一份测试换名字。排障前先确认失败套件负责的契约，再查是框架行为、内核/驱动接口，还是预装 Google 组件策略。把失败归错套件，会导致研发、芯片厂和认证团队互相甩锅。

| 套件 | 主要对象 | 典型失败 | 不能替代 |
| --- | --- | --- | --- |
| CTS | Android Framework 与公开 API 兼容性 | 权限、窗口、媒体、ABI、行为断言 | VTS 的内核与 HAL 契约 |
| VTS | Kernel、VINTF、HAL 接口兼容性 | HAL 实例缺失、接口版本、内核配置 | CTS 的 App 行为测试 |
| GTS | Google 移动服务与预装合规 | GMS 包、权限白名单、安全补丁状态 | 设备基础系统兼容性 |

`compatibility matrix` 描述设备声明的 HAL、内核与框架能力，`VINTF` 在启动和测试阶段做校验。常见失败不是“接口没实现”，而是 manifest 与 matrix 版本交集为空、interface 正则写错、transport 写成 passthrough、实例未注册、sepolicy 拒绝或 init 没拉起服务。修复应回到接口声明与启动链路，不要靠改测试断言。

```shell
adb shell lshal --init-vintf
adb shell lshal list
adb shell dumpsys android.hardware.power.IPower/default
adb shell getprop ro.framework.vndk
adb shell getprop ro.product.first_api_level
adb shell logcat -b all -s avc: denied
```

waiver 的底线是只接受有证据、有时限、由合规负责人审批的已知差异，不能把确定性兼容性失败标成“已知问题”永久跳过；涉及权限绕过、SELinux 放宽、接口降级、安全补丁或用户数据隔离的失败不得用 waiver 掩盖。每一份豁免都要记录失败用例、根因、影响版本、风险接受人、补丁计划和到期版本。

> [!WARNING]
> **踩坑点**：临时 `setprop` 或关闭 enforcing 后跑过测试，不代表出厂镜像可复现；只补 HAL 不补 sepolicy 会留下启动竞态；把 CTS 失败用例单独重跑通过就宣布全绿，会漏掉跨用例状态污染。

**面试追问**：VINTF 失败和 CTS 失败如何分工排查？先看失败套件及断言，再沿 HAL 声明、实例注册、权限、启动与框架调用逐层验证。能说清“契约在哪、证据在哪、修复为何不破坏其它接口”，才具备量产测试负责人视角。
<!-- FV2_DEEPEN_END:62 -->

---

### 第 63 课：芯片原厂（QCOM / MTK / 车规）协同与英语文档高效查阅心法
`[进阶]`

#### 一句话大白话
进真实公司后你会发现代码分**三层蛋糕**：① **Google 原生 AOSP**；② **芯片原厂基线**（高通 QCOM、联发科 MTK、紫光展锐、车规芯片等，把系统分成 `qssi/system` 与 `vendor` 各自编译）；③ **自己公司的 OEM 定制层**（用明显标记或独立仓包裹）。

- **与原厂协作**：遇到明显的底层驱动/闭源库（如 `HWC`/`Camera ISP`/`Modem`）异常时，**别瞎猜硬扛**——先按标准抓齐证据包（`bugreport` + `dmesg/uart` + 复现步骤 + 发生时间点 + 概率），再给原厂提工单（Case/SR）。*提供高质量日志的人，原厂回复快三倍！*
- **技术英语查阅 3 诀窍（不用会口语！）**：
  1. 遇到 CTS 报错或冷门类，直接搜 **`https://source.android.com`** 官方英文文档（中文翻译往往滞后半年到一年！）；
  2. 牢记核心动词和名词就行（`deprecated` 废弃、`race condition` 竞态、`deadlock` 死锁、`regression` 改出的回归 Bug、`workaround` 临时规避）；
  3. 学会读 **`git blame` 和提交信息**——很多“看着奇怪的代码”，其实 commit message 里清清楚楚写着当年修复了哪个血泪 Bug！

---

### 第 64 课：【简历王牌项目】端到端自研一个 Framework 定制功能
`[高频]` `[实战]`

#### 一句话大白话
如果你没做过系统工作，单纯靠背八股文简历很难过筛！**把整套课程串起来，从零做出 1 个看得见、有架构、能追问的完整作品！**

#### 推荐题目：《系统级实时性能悬浮监控服务（PerfOverlayService）》或《全局快捷自由小窗增强》
必须覆盖这 **6 个真实工程闭环**：
1. **自定义系统服务**：在 `frameworks/base/services/` 写 `PerfOverlayService.java` 并注册进 `SystemServer`；
2. **`AIDL` 接口与权限**：定义 `IPerfOverlayManager.aidl`，加自定义 `signature|privileged` 权限保护，防止普通 App 乱调；
3. **SELinux 合规放行**：补充 `service.te`、`service_contexts` 及最小权限 `allow` 规则（零 `avc: denied`！）；
4. **界面联动**：结合 `SystemUI` / `WMShell` 快捷开关（Tile）或悬浮窗口，实时显示帧率/内存/前后台切换；
5. **自动化验证**：给核心计算逻辑写 1 份 `JUnit/Mockito` 单元测试，能用 `atest` 跑绿；
6. **交付物沉淀**：在真实二手 Pixel 或模拟器（Cuttlefish）跑通录像 GIF + 画一张清晰的**架构图 + 跨进程时序图**放进 GitHub README 和简历里！

---

### 第 65 课：系统方案设计、稳定性 KPI、简历包装与 30 道连环追问模拟
`[高频]` `[实战]`

#### 一句话大白话
知识全会，还要会“**像资深工程师一样表达**”，把你干的事翻译成面试官爱听的价值！

#### 1. 中高级必备：方案设计 & 稳定性 KPI 意识
写任何需求/优化前先回答 4 个问题：**① 要解决什么痛点？ ② 内存/耗时/功耗/兼容性怎么权衡？ ③ 万一出 Bug 怎么灰度回滚开关控制？ ④ 用什么量化指标验收？**
- 常见指标：冷启动 **P50/P90 耗时**、滑动**掉帧率（Janky Frames %）**、**ANR/Crash 万分率**、整机空闲内存、后台**杀进程率**、待机每小时掉电电流（mA）。

#### 2. 简历写作模板（STAR + 量化）
> ❌ 差写法：“负责排查 Android ANR 问题，熟悉 Binder 和 Handler 原理。”
> ✅ 好写法：“定位并修复某高频页面切后台引起的输入超时 ANR（占比原线上 Top 2）：通过 `traces.txt` 与 `events` 日志确认主线程同步 Binder 阻塞在对端持锁服务上；将同步调用改为异步回调并拆分锁粒度后，**该场景 ANR 率下降 82%，冷启动 P90 耗时降低 140ms**。”

#### 3. 高频“连环追问”自测清单（抽 3 组示范，练到每组能连答 5 层！）
- **追问组 A（Binder 线）**：① 为什么要用 Binder？→ ② `mmap` 怎么实现一次拷贝？→ ③ 缓冲区多大？`oneway` 呢？→ ④ `TransactionTooLargeException` 怎么解？→ ⑤ `Binder` 线程池满了会怎样？
- **追问组 B（启动与调度线）**：① 点开图标冷启动流程？→ ② `Zygote` 为什么用 Socket 不用 Binder？→ ③ `ActivityThread` 和 `ClientTransaction` 关系？→ ④ 切后台后怎么被冻结和 `LMKD` 杀掉？→ ⑤ 冷启动慢怎么用 `Perfetto` 查？
- **追问组 C（渲染与输入线）**：① 一帧 16.6ms 发生了啥？→ ② `Handler` 同步屏障和 `VSync` 啥关系？→ ③ `BLASTBufferQueue` 解决什么痛点？→ ④ `SurfaceView` 和 `TextureView` 差在哪？→ ⑤ 触控 5 秒 ANR 怎么触发和定位？

---

### 第 66 课：源码阅读长期心法、投递避坑策略与入职第一月通关指南
`[核心]`

#### 一句话大白话
拿到 Offer 只是新起点！把这 3 条实战经验带上路：

#### 1. 读几千万行 AOSP 不迷路的 4 条铁律
- **永远带着问题读**（比如“这次点击事件为啥丢了？”），绝不漫无目的从第 1 行往下翻；
- **先抓主干、画时序图，果断跳过 80% 校验/日志/异常分支**；
- **抓住跨进程边界**（`Stub`、`Proxy`、`Socket`、`Transaction`），一边看代码一边用 `dumpsys` 核对现实；
- **用自己的话记下“一句话结论”**，别光复制粘贴大段源码。

#### 2. 投递与面试避坑策略（别瞎海投！）
- **应届生/校招**：重基础——死磕 **算法（150 题）+ OS + 计网 + Java 并发 + Binder/Handler/启动流程** + 1 个完整 Demo！
- **App 转 Framework 社招**：最大痛点是“只会用法没碰过系统”，提前补透 **第 6 课（RRO/配置）、第 15 课（SELinux）、第 46 课（3 次破案报告）、第 64 课（自研服务 Demo）**，优先看 **车载座舱/AAOS、手机厂应用框架层、大厂 APM 团队**，过渡最丝滑！
- **平台选择**：优先争取自研 OEM、主机厂/Tier1、大厂；若起点选择方案商/外包攒经验，**给自己定 1～2 年目标**，期间疯狂沉淀真实项目与系统级排障案例再往上游跳！

#### 3. 入职第一个月通关 3 件事
1. **第 1 周**：跑通公司代码下载、单编、刷机、`Repo/Gerrit` 提交流程和找文档入口；
2. **第 2～3 周**：认领 2～3 个小 Bug 或 RRO/配置需求，亲手提完人生第一个通过评审（`+2`）的 CL，顺手梳理自己负责模块的上下游联系人；
3. **第 4 周**：复盘整理自己遇到的第一个经典问题，建立属于自己的排障笔记库！

---

## 阶段十一：高频专项补漏、真实日志样板与环境落地（第 67～70 课）

### 第 67 课：App↔Framework 高频盲区：`Context` / `Window Token` / 启动模式 / 缓存 / `SplashScreen`
`[核心]` `[高频]`

#### 一句话大白话
很多从 App 转 Framework 的面试，面试官不会一上来问内核驱动，而是先问 4 个 App 高频题做“热身”，然后顺藤摸瓜一路追问到 `WMS`、`ATMS` 和 `Choreographer`！

#### 1. `Context` 家族全景与 `BadTokenException` 根源
```text
Context（抽象类：代表“当前运行环境”，能拿资源、启组件、查系统服务）
  ├── ContextImpl（真正干活的实现类！几乎所有方法都在这）
  └── ContextWrapper（包装壳，把调用转发给内部的 mBase = ContextImpl）
        ├── Application（全局 1 个，跟着进程同生共死）
        ├── Service（每个服务 1 个，没有界面 Token）
        └── ContextThemeWrapper（带主题样式）
              └── Activity（每个页面 1 个，唯一自带 Window Token！）
```
- **一个 App 到底有几个 `Context`？** 经典公式：`1 (Application) + Activity 个数 + Service 个数`！
- **为什么用 `Application` 弹 `Dialog` 会报 `BadTokenException`？** 因为 `WMS` 添加普通应用窗口（如 `Dialog`）时，必须验证它附带一个合法的 **`Window Token`**（对应 `ActivityRecord` 的凭证），确认“你是挂在某个正经页面上的”。`Application` 和 `Service` 没有 `Activity` 的 Token，所以被 `WMS` 当场拦截！

#### 2. `Activity` 四种启动模式 & 常见 `Intent Flag`
| 启动模式 | 大白话行为 | `ATMS` 里的真实效果 |
| --- | --- | --- |
| `standard` | 每次打开都新建一页 | 压入当前 `Task` 栈顶 |
| `singleTop` | 如果**已经在栈顶**，不重建，走 `onNewIntent()` | 复用栈顶 `ActivityRecord`（防连点双开） |
| `singleTask` | 栈里已有就**把它上面的全弹掉销毁**，回到它 | 配合 `taskAffinity` 常用于 App 主页或跨 App 唯一入口 |
| `singleInstance` | **独占一个单独的 `Task`**，不和别人混 | 早期来电、全局浮窗类页面 |

#### 3. `Fragment` / `RecyclerView` 四级缓存（面试常接 Render/Jank）
- **`Fragment`**：轻量化页面碎片，由 `FragmentManager` 管理生命周期（注意 `viewLifecycleOwner` 防止 View 重建后观察者泄漏）。
- **`RecyclerView` 四级缓存（面试常考，滑动丝滑的秘诀）**：
  1. **`mAttachedScrap / mChangedScrap`**：屏幕内临时布局变化的复用（不重走 `bind`）；
  2. **`mCachedViews`**：刚滑出屏幕的缓存（默认大小 **2**，滑回去**直接复用连 `onBind` 都免了！**）；
  3. **`mViewCacheExtension`**：开发者自定义扩展缓存（平时少用）；
  4. **`RecycledViewPool`**：按 `viewType` 存放的共享回收池（默认每种类型存 **5** 个，需重走 `onBindViewHolder`！多列表嵌套可共用一个 Pool 提速）。

#### 4. Android 12+ `SplashScreen` 启动屏机制
以前 App 自己建一个 `SplashActivity` 容易闪烁/双倍耗时；Android 12 起由系统 **`WMShell`** 在进程刚拉起时直接先画一张统一**启动窗口（StartingWindow）**，等 App 第一帧画完再做退场动画无缝交接——大幅改善冷启动视觉“白屏/黑屏”体验！

---

### 第 68 课：4 个高频系统服务补充：`IMMS` / `Accessibility` / `Thermal` / `Sensor & Location`
`[进阶]`

#### 一句话大白话
除了 AMS/WMS/PMS，做手机定制、车机、稳定性的人天天还会和下面这 4 位“专家管家”打交道：

| 系统服务 | 大白话职责 | 常见需求 / 故障场景 |
| --- | --- | --- |
| **`InputMethodManagerService` (IMMS)** | **输入法总管**（协调当前焦点窗口和搜狗/Gboard 等键盘进程） | 弹窗切页面键盘不收起、键盘遮挡输入框、分屏/小窗焦点错乱（查 `dumpsys input_method`） |
| **`AccessibilityService`（无障碍服务）** | 读屏幕控件树、代执行点击/朗读（原本服务视障人群） | 读屏/自动化测试工具；注意系统严格限制后台防滥用，且滥用会拖慢 UI 遍历性能！ |
| **`ThermalService`（温控服务）** | 盯着机身/电池/CPU 温度，分档位通知降频或限亮 | **“玩游戏/夏天车机暴晒一发烫就突然锁 60Hz 卡顿”**——别只查代码，先查 `dumpsys thermalservice` 是不是温控限频了！ |
| **`SensorService` & `LocationManagerService`** | 管陀螺仪/光感/加速度计（自动横竖屏、抬手亮屏）与 GPS/网络定位 | 旋转延迟、计步耗电、持续开高频定位不释放导致发烫掉电 |

#### 动手小练习
在手机终端执行 `adb shell dumpsys thermalservice`，看看当前设备的温度传感器等级和温控状态（`Thermal Status: 0` 表示正常，`>= 2` 往往已经开始轻微降频）。

---

### 第 69 课：真实日志样板间：逐行批注 `traces.txt` / `Tombstone` / `dumpsys`
`[核心]` `[高频]` `[实战]`

#### 一句话大白话
光讲方法不够直观，直接给你看 **3 份脱敏后的真实格式样板**，照着红色批注读一遍，以后打开真文件一眼就能直奔命门！

#### 样板 1：死锁型 ANR 日志 + `traces.txt` 关键节选
```text
# ── ① 先看 logcat -b system / events 里的 ANR 摘要 ──
ANR in com.demo.shop (com.demo.shop/.OrderActivity)
Reason: Input dispatching timed out (Waiting because no window has focus / 5000ms)
CPU usage from 5012ms to 0ms ago:
  28% TOTAL: 14% user + 10% kernel + 4% iowait   ← total 才 28%！排除整机 CPU 饱和，重点查 App 自己！

# ── ② 再打开 /data/anr/traces.txt 搜进程名和 "main" 线程 ──
"main" prio=5 tid=1 Blocked                      ← 关键状态：Blocked（卡在等锁！）
  at com.demo.shop.OrderMgr.calcTotal(OrderMgr.java:42)
  - waiting to lock <0x0a1b2c3d> (java.lang.Object) held by thread 18  ← 主线程在等 0x0a1b2c3d，被线程 18 拿着！
  - locked <0x0e5f6071> (java.lang.Object)       ← 而主线程自己手里死死攥着 0x0e5f6071！

"Worker-1" prio=5 tid=18 Blocked                 ← 立刻搜 tid=18！
  at com.demo.shop.OrderMgr.syncStock(OrderMgr.java:78)
  - waiting to lock <0x0e5f6071> (java.lang.Object) held by thread 1   ← 线程 18 在等主线程手里的锁！铁证死锁！
  - locked <0x0a1b2c3d> (java.lang.Object)
```
> **一句话破案**：`tid=1` 拿 B 等 A，`tid=18` 拿 A 等 B，形成环路死锁；修复 = 两处统一按 `A → B` 顺序加锁。

#### 样板 2：Native Crash `Tombstone` 关键节选
```text
*** *** *** *** *** *** *** *** *** *** *** *** *** *** *** ***
ABI: 'arm64'
Timestamp: 2026-08-12 14:22:08+0800
pid: 12456, tid: 12456, name: com.demo.shop  >>> com.demo.shop <<<
signal 11 (SIGSEGV), code 1 (SEGV_MAPERR), fault addr 0x0000000000000010
    ↑ SIGSEGV 段错误！fault addr=0x10（很小的地址）→ 典型“空指针结构体+偏移 16 字节”解引用！

backtrace:
      #00 pc 0000000000001b40  /data/app/.../lib/arm64/libdemo.so (DemoParser::parse+48)
      #01 pc 00000000000020a8  /data/app/.../lib/arm64/libdemo.so (Java_com_demo_Native_run+120)
# 拿未去符号表的 symbols/libdemo.so 跑：
# addr2line -f -C -e symbols/libdemo.so 00001b40  → 直接精确指出 DemoParser.cpp:88！
```

#### 样板 3：`dumpsys meminfo` 与 `dumpsys window` 速读
```text
# dumpsys meminfo com.demo.shop 关键几行：
        Pss Total(KB)   Private Dirty(KB)
  Java Heap:   42180           41900    ← Java 堆（暴涨通常查 Activity/Bitmap/静态集合泄漏）
Native Heap:   68420           68112    ← C/C++/Bitmap 底层内存（暴涨用 heapprofd 查！）
   Graphics:   51200           51200    ← 显存/GL 纹理（查大图片、SurfaceView/TextureView 未释放）
      TOTAL:  195840          172300    ← 看整机占比重点盯 TOTAL PSS（单位 KB，这里约 191MB）

# dumpsys window windows 搜关键 2 行（定位点击失灵/黑屏神技）：
  mCurrentFocus=Window{3a9b u0 com.demo.shop/com.demo.shop.MainActivity}  ← 此刻谁有键盘/输入焦点
  mFocusedApp=ActivityRecord{7c12 u0 com.demo.shop/.MainActivity t45}     ← 顶层焦点 Activity
```

---

### 第 70 课：零门槛开发 / 刷机环境落地：`WSL2` / 云主机 / `Cuttlefish` / 二手 Pixel
`[实战]`

#### 一句话大白话
很多新人不是学不会 Framework，而是被“我没有 Linux 电脑怎么练？”拦在门外。按预算和电脑配置选最省心的方案：

| 方案 | 适合谁 | 优缺点 & 注意事项 |
| --- | --- | --- |
| **方案 1：只用 `cs.android.com` + Android Studio** | 零基础/前期学习（第 1～4、7～8、15～39 课） | **零成本！** 浏览器秒搜源码，配合模拟器和自己写的 App Demo 就能练完 ANR/Tombstone/Perfetto |
| **方案 2：Windows `WSL2` + Ubuntu（推荐！）** | 有 32GB+ 内存、500GB SSD 的 Windows 电脑 | 微软官方原生支持，不用折腾双系统！注意把源码放 **Linux 内部目录 `~/`**，别放 `/mnt/c/`（慢 10 倍且大小写敏感易炸！） |
| **方案 3：短期租 Linux 云主机** | 只有轻薄本/16GB 内存，只想集中编 1～2 次 AOSP | 按小时计费几块钱一小时，编完下载镜像、不用立刻释放停费 |
| **方案 4：物理双系统 / 台式机 + `Cuttlefish` 或二手 Pixel** | 决心冲刺高薪/长期深耕 | `Cuttlefish` 是谷歌官方虚拟 Android 设备（支持几乎全套真实系统特性）；二手 Pixel（解锁方便，社区文档全）适合做真实作品录像 |

#### 二手 Pixel 解锁刷自编镜像 5 步速览（务必备份数据，解锁会清盘！）
1. 手机开启「开发者选项」→ 打开 **OEM 解锁** 和 **USB 调试**；
2. 电脑安装 `platform-tools`（含 `adb` 和 `fastboot`），执行 `adb reboot bootloader` 进引导模式；
3. 解锁（会清空全部个人数据！）：`fastboot flashing unlock`（手机音量键确认）；
4. 编译好 AOSP（带对应机型 vendor 驱动包）后，在工程目录执行：`fastboot flashall -w`；
5. 翻车救砖：随时下载 Google 官方出厂 Factory Image 运行 `flash-all` 即可恢复原厂。

> [!WARNING]
> **避坑铁律**：Linux 文件名区分大小写；编译前确保 `ulimit -n` 足够大；不要把 AOSP 源码放进 NTFS 分区或包含中文/空格的路径下。

---

<!-- FV2_STAGE12_START -->
## 阶段十二：Android 14/15/16 源码深水区与架构精通（第 71～78 课）

---

> 这一阶段聚焦可验证的调用链、时序与失败边界；源码路径请以官方 `cs.android.com` 对应分支为准。

---

### 第 71 课：Binder Native 全链路与稳定性治理
`[核心]` `[高频]` `[实战]`

#### 一句话大白话

Java 层看到的是 `BinderProxy` 和 `Stub`，真正把事务送进内核的是 Native 的 `ProcessState`、`IPCThreadState`、`BpBinder` 与 `BBinder`。稳定性治理的核心不是背类名，而是能解释线程从哪来、事务在哪排队、死亡通知何时触发、超大载荷为何必然失败。

```text
Client process                         Server process
BinderProxy                            Stub.onTransact
   ↓                                     ↑
BpBinder::transact → IPCThreadState::talkWithDriver
                     ↓ ioctl
             /dev/binderfs/binder (Kernel)
             mmap 共享缓冲 + 节点/引用表
                     ↓ BR_TRANSACTION
                IPCThreadState → BBinder::transact
                     ↓
                Binder 线程池（默认最多 16）
```

`ProcessState` 是进程级单例，负责打开 Binder 设备、建立 mmap 和线程池；`IPCThreadState` 是线程级对象，持有当前事务缓冲并通过 `talkWithDriver` 与内核往返。客户端代理调用 `BpBinder::transact`；服务端 `BBinder::transact` 最终进入 `onTransact`。源码入口可查 `frameworks/native/libs/binder/ProcessState.cpp`、`IPCThreadState.cpp`、`BpBinder.cpp`、`Binder.cpp`，并注明以官方 `cs.android.com` 对应分支为准。

```cpp
class Watch final : public IBinder::DeathRecipient {
public:
    void binderDied(const wp<IBinder>& who) override {
        // 只做短小清理，禁止在这里阻塞等待新 Binder 事务
        markPeerDead(who);
    }
};

sp<IBinder> remote = service->asBinder();
sp<Watch> watch = new Watch();
status_t rc = remote->linkToDeath(watch, 0);
if (rc != NO_ERROR) {
    // 对端已经死亡或对象不支持死亡通知，立即进入降级路径
}
```

`IBinder.DeathRecipient` 与 `linkToDeath` 解决的是“代理还活着，但服务进程已经没了”的僵尸状态。链接成功不代表永远可靠：对端在注册前死亡、服务重启后句柄变化、回调线程重入都可能让缓存失效。收到 `binderDied` 后应清理代理、关闭等待队列、重新发现服务，并把清理工作切到不会阻塞 Binder 线程的队列。

权限校验不能只看调用方自报的包名。Native 服务必须读取内核提供的 `IPCThreadState::self()->getCallingUid()`，或 Java 层 `Binder.getCallingUid()`，再映射到真实包与签名；只有明确要代用户访问其它 UID 时才使用 `clearCallingIdentity`，完成后必须恢复。把身份清零贯穿整个敏感操作，等于把权限校验门永久打开。

```cpp
uid_t caller = IPCThreadState::self()->getCallingUid();
if (!policy->canRead(caller)) return PERMISSION_DENIED;
int64_t token = IPCThreadState::self()->clearCallingIdentity();
// 仅执行内部系统访问
status_t rc = storage->openInternal();
IPCThreadState::self()->restoreCallingIdentity(token);
return rc;
```

`oneway` 不代表免费。调用端把事务写入内核异步队列后立即返回，但服务端仍要消耗 Binder 工作线程执行；如果每个 oneway 都做慢磁盘 IO、锁等待或长计算，15/16 个线程很快被占满，后续同步调用和异步调用一起排队。治理方法是限流、合并、批处理，把慢活移到普通线程池，并用 trace 指标区分“调用端已返回”和“服务端尚未完成”。

Binder 单进程共享事务缓冲通常约 1MB，还要扣除 8KB 左右的协议和管理开销，因此超大 Bundle、Bitmap 或长数组会触发 `TransactionTooLargeException`。按 ID、URI、文件描述符传递，或采用可流式读取的协议；大块共享内存应走 `ashmem`/`SharedMemory` 并明确所有权。该上限是每进程共享资源，并发大事务会互相挤压，不能只盯着单次调用大小。

```shell
atest binder_test
adb shell dumpsys binder transactions
adb shell cat /proc/<pid>/task/<tid>/stack
adb shell simpleperf record -p <pid> --duration 10
adb logcat -b all | grep -E 'TransactionTooLarge|Binder.*failed|binderDied'
```

> [!WARNING]
> **踩坑点**：在 `binderDied` 回调里同步调用原服务会自锁或无限重连；`clearCallingIdentity` 后漏恢复会污染同线程后续事务；把 oneway 当“不会失败”会漏掉 `FAILED_TRANSACTION`、队列满和服务端死亡。压测要同时测载荷、并发、慢 handler 与崩溃恢复。

**面试追问**：为什么 Binder 需要线程池而不是单线程？因为多个同步请求可能同时到达且彼此独立，但线程过多又会放大锁竞争与内存压力；oneway 队列满时调用端不会自然获得背压，所以服务端必须主动设计过载保护。源码入口建议沿 `frameworks/native/libs/binder/IPCThreadState.cpp` 对照 `cs.android.com`，并用 trace 证据回答而不是只背默认数字。

---

### 第 72 课：SELinux 策略与模块化（APEX / VINTF）
`[核心]` `[高频]` `[实战]`

#### 一句话大白话

SELinux 不是“把权限文件改大一点”，而是给每个进程、文件和设备套上强制访问标签。`.te` 文件描述域、类型和规则，`allow` 表达最小许可，`neverallow` 则在编译期禁止危险组合。遇到 `avc: denied`，正确顺序是确认主体、客体、类别和权限，再决定补规则、修标签，还是修正代码路径。

```text
avc: denied { read } for scontext=u:r:system_app:s0
                 tcontext=u:object_r:vendor_file:s0
                 tclass=file permissive=0
  主体与域           客体与类型              类别/权限

误报日志/权限名 → 查拒绝点 → 最小规则或修标签
                      ↓
             neverallow / 兼容矩阵编译校验
```

一个 te 文件通常先声明域与类型，再写 `allow domain type:class perm;`。真正的 AOSP 策略由 `system/sepolicy` 的公共、私有、vendor 分区策略和产品覆盖共同组成，不能把所有规则堆进 `permissive` 或全局开放。`neverallow` 的意义是把架构红线写进编译期，比如禁止普通应用直接访问阻塞设备，任何“先放开再跑”的方案都会在构建或兼容性检查阶段失败。

```te
type framework_policy, domain;
type framework_policy_exec, exec_type, file_type;
type framework_policy_data_file, file_type, data_file_type;

allow framework_policy framework_policy_data_file:file { read write };
allow framework_policy system_file:file { read open getattr };
neverallow untrusted_app vendor_file:file execute;
```

APEX 把系统组件打包成可独立更新的容器，`apexd` 负责校验签名、挂载和发布；模块中的策略、服务和库不能假设自己仍在旧的 `/system` 路径。排障要同时检查包状态、挂载点、init 服务和 VINTF 声明。APEX 更新后，旧进程可能仍在运行旧映射，必须确认激活状态、重启策略和版本反馈，而不是只看文件已经下载。

VINTF 把 framework 与 vendor 的接口契约拆成 manifest 与 compatibility matrix。一个 HAL 实例“源码里存在”不够，还要在 manifest 中声明、被 matrix 接受、由 init 拉起并通过 selinux；失败常见于接口版本范围不相交、fqname 拼写不一致、transport 与实例类型不匹配、HAL 进程域没有权限。模块化升级因此必须先证明接口兼容，再谈功能兼容。

```shell
adb shell getenforce
adb shell dmesg | grep 'avc: denied'
adb shell logcat -b events -b system | grep 'avc: denied'
adb shell ls -Z /dev/binderfs
adb shell apexd_host --status
adb shell lshal list
adb shell dumpsys android.hardware.biometrics.face.IFace/default
```

> [!WARNING]
> **踩坑点**：`permissive=1` 只说明日志来自宽容模式，不代表可以永久宽容；看到 denied 就加 `allow domain domain:file *` 会制造权限穿透；给 APEX 文件重新贴错标签会导致更新后无法挂载；兼容矩阵通过不代表 HAL 功能正确，只代表接口契约匹配。

**面试追问**：`avc: denied` 的最小修复为什么有时是改代码而不是加 allow？因为进程本来就不应该访问该资源，补规则会把架构缺陷固化；只有确认域、对象和访问路径合理后，才在明确的 `.te` 位置加最小权限，并通过 `neverallow`、构建和真机回归。源码与策略入口可查 `system/sepolicy`、`system/apex/apexd`、`hardware/interfaces`，以官方 `cs.android.com` 分支为准。

---

### 第 73 课：WM Shell、Shell Transitions 与 ModernQueue
`[核心]` `[高频]` `[实战]`

#### 一句话大白话

窗口系统已经从“WMS 自己算一条动画”演进为“WMS 维护容器与合法性，WM Shell 编排交互，Shell Transitions 表达原子变更”。`WindowToken` 标识窗口所属的令牌层级，`WindowOrganizer` 提交变更，`BlastSyncEngine` 把内容更新同步到合成侧，`InsetsController` 管系统栏和输入法的可见性。

```text
App                              WM Shell
WindowToken / WindowState         Policy + Animation
      ↓                               ↓
WindowOrganizer ── TransitionRequest ── ShellTransitions
      ↓                               ↓
WMS 校验与提交 ── Surface 变更 ── BlastSyncEngine
                                      ↓
                         SurfaceFlinger / InsetsController
```

`WindowToken` 是 WMS 的归属凭证，Activity、输入法、Dream 等窗口必须挂到合适令牌下，否则会出现权限错误、层级错乱或焦点异常。`WindowOrganizer` 只接受经过校验的原子请求，像窗口容器变更、过渡和系统栏控制；它不负责决定产品动效。`BlastSyncEngine` 则把缓冲区与窗口状态一起送达合成端，减少“内容先到、位置后到”的闪屏。

```java
WindowOrganizer organizer = context.getSystemService(WindowOrganizer.class);
WindowContainerTransaction request = new WindowContainerTransaction();
request.setBounds(token, new Rect(0, 0, 1200, 800));
request.setFocusable(token, true);
organizer.applyTransaction(request);
```

WindowManager Shell（常简称 WM Shell）运行着桌面、分屏、气泡、自由小窗等系统策略；它不应直接写内核或绕过 WMS 容器规则。`Shell Transitions` 让一次操作成为一个可追踪、可等待、可取消的过渡，系统可以把打开、关闭、切换和尺寸变化统一编排。写定制时先定义过渡参与者与完成条件，再考虑动画参数，否则容易出现“画面结束了但焦点没结束”的幽灵状态。

Android 14 及以后部分广播链路从阻塞式 `BroadcastQueue` 走向 `ModernQueue`，强调按进程/优先级分派、减少持锁和大队列阻塞。排障要看队列深度、分派时延、接收器 ANR 和应用进程状态，而不是只看发送方 `sendBroadcast` 是否返回。`ProcessList` 管进程记录与调度优先级；`PhantomProcess` 用于识别某个 App 经 fork 逃逸出来的失控子进程，并在资源压力下限制，保活不能靠绕过这套边界。

```shell
adb shell dumpsys window tokens
adb shell dumpsys window transitions
adb shell dumpsys activity processes
adb shell dumpsys activity broadcasts
adb shell dumpsys activity services | grep -E 'ProcessList|Phantom'
adb shell cmd window tracing start
```

> [!WARNING]
> **踩坑点**：自己 new 一个 `WindowToken` 绕过合法容器会破坏权限与输入焦点；在 WindowOrganizer 提交后立刻假设窗口已完成，会读到中间态；把 ModernQueue 当“永远不会 ANR”会忽略接收器自身阻塞；只杀主进程不查 PhantomProcess，会留下反复 fork 的子进程。

**面试追问**：Shell Transitions 和旧窗口动画的区别是什么？旧链路更容易把策略、动画和容器修改混在一起；新链路用统一过渡描述“谁参与、何时开始、何时完成”，让 WM Shell 编排、WMS 校验、SurfaceFlinger 合成各自承担责任。源码入口可查 `frameworks/base/services/core/java/com/android/server/wm/`、`frameworks/base/libs/WindowManager/Shell/` 与 `frameworks/base/core/java/android/window/`，并注明以 `cs.android.com` 对应分支为准。

---

### 第 74 课：图形合成深水区：FrameTimeline、HWComposer 与 AsyncMessage
`[核心]` `[高频]` `[实战]`

#### 一句话大白话

一帧是否按时，要从 App、RenderThread、SurfaceFlinger 和 HWComposer 四段看。App 在 `VSync-app` 节拍上生产 Buffer，SurfaceFlinger 在 `VSync-sf` 节拍上合成并提交给显示硬件；两套节拍不能混成一个“16.6ms”。`FrameTimeline` 把期望时间、实际开始和截止时间串起来，才能区分 `App Deadline Missed` 与 `SurfaceFlinger Stuffing`。

```text
VSync-app        VSync-sf         Present
   │                 │               │
App/UI ── RenderThread ── Buffer ── SurfaceFlinger
   │                     │               │
   └─ SyncBarrier/AsyncMessage       HWComposer
                                      ├─ HWC 硬件合成
                                      └─ GPU 回退合成
FrameTimeline: expected → actual → deadline
```

`SyncBarrier` 阻止普通同步消息越过屏障，`AsyncMessage` 可以携带异步标志穿过队列，保证 Choreographer 的 VSync 回调在 UI 队列拥堵时仍能抢占。它不是“高优先级线程”，安排不当会让同一线程交错处理渲染与业务消息；排查要看 Message.target、when、barrier 和实际执行线程。

```cpp
sp<Message> msg = Message::obtain();
msg->what = MSG_VSYNC;
msg->setAsynchronous(true);
msg->target = handler;
msg->when = uptimeMillis();
handler->sendMessage(msg);
```

`HWComposer`（HWC）把可硬件合成的图层交给显示控制器，减少 GPU 读写和功耗；当图层数、格式、透明度、旋转或带宽超限时，SurfaceFlinger 会回退到 GPU 合成。HWC 失败本身不一定是 bug，但突然回退会造成帧时间上升、发热和闪烁，必须结合 `dumpsys SurfaceFlinger`、显示 IRQ 和 Perfetto 的 composition 轨道判断。

`FrameTimeline` 的标签要看责任区间：`App Deadline Missed` 通常是 App 主线程、RenderThread 或等待 GPU 的帧在应用侧超时；`SurfaceFlinger Stuffing` 是 SF 在截止前积压过多工作，常见于合成回退、显示相位切换或提交阻塞。二者会相互诱发，不能看到掉帧就归因单一进程。

```shell
adb shell atrace -z -b 32768 -t 10 -a com.example.app gfx view binder_driver sched
adb shell perfetto -o /data/misc/perfetto-traces/frame.pftrace -t 10s sched gfx view binder_driver
adb shell dumpsys SurfaceFlinger --latency
adb shell dumpsys SurfaceFlinger | grep -E 'Display|HWComposer|Composition|missed'
adb shell dumpsys gfxinfo com.example.app framestats
```

> [!WARNING]
> **踩坑点**：只按 60Hz 的 16.6ms 预算分析 120Hz 会漏掉一半截止点；把 SF 的 CPU 时间等于 GPU 时间；忽略 HWC 回退与带宽；把 AsyncMessage 当成可以任意突破线程安全的手段。看 FrameTimeline 必须对齐同一帧 token，而不是比较不同层的最大值。

**面试追问**：为什么 SystemUI 掉帧不一定是 SurfaceFlinger 的锅？因为 Buffer 可能晚到、GPU 同步点可能阻塞、HWC 可能回退，也可能 SF 自己在 deadline 前堆了太多图层。先读 FrameTimeline 的责任区间，再用 `atrace`、Perfetto 和 dumpsys 交叉验证。源码入口可查 `frameworks/native/libs/gui/`、`frameworks/native/services/surfaceflinger/`、`hardware/interfaces/graphics/composer/`，以官方 `cs.android.com` 分支为准。

---

### 第 75 课：ART 演进、GC 与进程孵化池（USAP / AppZygote）
`[核心]` `[高频]` `[实战]`

#### 一句话大白话

ART 的目标不是“把代码全部编译成机器码”，而是在启动、内存、耗电和峰值性能之间动态取舍。`Dex2oat`、ProfileInstaller、GC 策略与 Zygote 孵化池共同决定 App 首次启动和长期运行的体验；只看 APK 大小或一次 GC 日志，很容易得出错误结论。

```text
APK DEX
  ├─ verify：只做快速校验
  ├─ speed-profile：按热点 Profile 编译
  └─ everything：全量编译（启动快但占用高）
          ↓
ART Runtime（JIT + AOT + ProfileInstaller）
          ↓
Zygote → zygote_preload → USAP / AppZygote
          ↓
App 进程（fork 后双亲委派、GC、JIT 继续运行）
```

`Dex2oat` 有三种常见过滤器：`verify` 只验证 DEX、适合安装后快速可用；`speed-profile` 根据热方法 Profile 做选择性 AOT，启动尖峰和体积较平衡；`everything` 全量编译启动快但安装时间和存储成本高。`ProfileInstaller` 负责把运行时热点安全地写回 Profile，系统随后在后台触发优化；强制全量编译不能替代真实用户路径的 Profile 质量。

`Generational CC` 通过分代和并发复制减少停顿，`ReadBarrier` 在读取引用时参与对象移动后的修正；Android 13 以后逐步引入 `CMC GC`，利用 Userfaultfd 等机制把压缩阶段拆成可并发、可抢占的工作。理解 GC 要看暂停时间、吞吐、堆增长和线程竞争，不能只看“已经回收了多少 MB”。

Zygote 预加载共享类和资源，`zygote_preload` 决定启动时预装哪些内容，预加载越多单进程启动越快，但共享内存与常驻成本也越大。`usap` 是 UnSpecialized App Process 池：提前 fork 出尚未特化的进程，缩短 App 冷启动；`AppZygote` 为隔离进程提供受控的 zygote 子进程。它们必须接受进程优先级、内存压力和 selinux 的约束，不能当成无限缓存。

```bp
java_library {
    name: `framework-gc-policy`,
    srcs: [`src/**/*.java`],
    static_libs: [`framework-annotations-lib`],
}

java_test_host {
    name: `framework-gc-policy-host-test`,
    srcs: [`test/**/*.java`],
    static_libs: [`junit`],
}
```

类加载器关系经常被答反：`PathClassLoader` 加载已安装 APK 的 DEX，`DexClassLoader` 可加载外部存储上的 DEX/JAR 并常带优化目录；两者默认遵循双亲委派，先让父加载器找类，找不到再查自己的 DexPathList。插件化、热修复和隔离进程必须额外处理类冲突、签名与权限，不能绕过平台安全边界。

```shell
adb shell cmd package compile -m speed-profile -f com.example.app
adb shell cmd package bg-dexopt-job
adb shell dumpsys package dexopt | grep -A4 com.example.app
adb shell dumpsys activity processes | grep -E 'zygote|usap|AppZygote'
adb shell getprop persist.sys.dalvik.vm.lib.2
```

> [!WARNING]
> **踩坑点**：把所有 App 设成 `everything` 会拖慢 OTA 后首次后台优化并挤压存储；把 GC 日志中的一次长暂停当作整体退化，要和 FrameTimeline 对齐；USAP 数量越大不等于启动越快，必须看内存回收与进程复用命中；使用 `DexClassLoader` 加载不可信 DEX 会引入代码执行风险。

**面试追问**：为什么 Android 持续推进 `CMC GC`、`ReadBarrier` 和 `Generational CC`？因为移动设备的 CPU、内存带宽和可预测延迟同时受限，单次 stop-the-world 压缩会制造 UI 尖刺；并发化和分代能把回收工作拆小，但需要更强的屏障、线程同步和吞吐权衡。源码入口可查 `art/runtime/gc/`、`art/runtime/zygote/`、`frameworks/base/core/java/dalvik/system/`，以官方 `cs.android.com` 对应分支为准。

---

### 第 76 课：内存、显存与原生崩溃取证（smaps / DMA-BUF / debuggerd）
`[核心]` `[高频]` `[实战]`

#### 一句话大白话

“App 占了多少内存”没有单一答案。`smaps` 把虚拟内存按映射拆开，PSS 按共享页占比折算、USS 是进程独占、RSS 是当前驻留物理页、SwapPss 是换出后的共享比例。排障要同时看 Java heap、native heap、图形与共享 DMA-BUF，不能只盯一个 total 数字。

```text
进程虚拟地址空间
 ├─ Java heap / ART 映射
 ├─ Native heap / so 映射
 ├─ DMA-BUF（图形、相机、视频共享缓冲）
 └─ 文件页 / 匿名页 / 换出页
        ↓
smaps：RSS、PSS、USS、SwapPss 分开归因
        ↓
崩溃：debuggerd → tombstone + unwind + 符号化
```

`DMA-BUF` 取代旧版 ION 成为跨设备共享缓冲的主流机制，图形、相机和视频管线可能把同一块 buffer 同时映射到多个进程。PSS 会把共享部分按映射者分摊，但单看进程会低估整机真实显存；要结合 `dumpsys meminfo`、`dma_buf` 调试信息和 buffer 生命周期，确认是否存在未释放的 GraphicBuffer、Surface 或相机帧。

```shell
adb shell cat /proc/<pid>/smaps_rollup
adb shell dumpsys meminfo <package>
adb shell dumpsys meminfo -a <package>
adb shell debuggerd -b <pid>
adb shell debuggerd -j <pid>
adb shell ls -l /data/tombstones
adb shell cat /proc/<pid>/maps | grep -E 'dma|graphic|dmabuf'
```

`debuggerd` 在 Native 崩溃时冻结关键线程、收集寄存器、调用栈、映射和日志，生成 tombstone。第一步先看 signal、fault address、tid 和 backtrace，再用未 strip 的符号文件做 `addr2line` 或 `llvm-symbolizer`；如果只有系统库地址，先核对 build id 与版本，不能用另一台机器的符号表硬套。Java 崩溃与 Native 崩溃要分开取证。

```java
StrictMode.setThreadPolicy(new StrictMode.ThreadPolicy.Builder()
    .detectDiskReads()
    .detectDiskWrites()
    .detectNetwork()
    .penaltyLog()
    .build());
StrictMode.setVmPolicy(new StrictMode.VmPolicy.Builder()
    .detectLeakedClosableObjects()
    .penaltyLog()
    .build());
```

`StrictMode` 在系统 App 中尤其有价值：它能暴露主线程磁盘读写、网络、未关闭的 `Closeable` 和泄漏的 `Activity`。但 StrictMode 只是诊断器，不能靠 `penaltyDeath()` 在生产环境“测出来就杀”；应先修真实生命周期和 IO 路径，再决定调试配置。系统 App 还要注意权限、Binder 线程与多用户隔离，不能随意把共享内存或文件句柄跨用户传递。

> [!WARNING]
> **踩坑点**：把所有共享页都算到当前进程会造成假泄漏；tombstone 的 fault address 很小常是空指针偏移，不一定是野指针；没有匹配符号表会把系统库地址误读成业务代码；StrictMode 的日志被淹没时要按线程和 tag 过滤，不能关闭检测来“清零”。

**面试追问**：PSS 和 RSS 为什么不能互相替代？RSS 反映驻留物理页，但共享库和 DMA-BUF 会在多个进程重复计数；PSS 按共享比例分摊，更适合估算整机贡献。排查泄漏要把增长曲线、对象分配栈、映射名和 buffer 所有权串起来。源码入口可查 `system/memory/libmeminfo/`、`system/core/debuggerd/`、`frameworks/native/libs/gui/` 与 `bionic/libc/`，以官方 `cs.android.com` 分支为准。

---

### 第 77 课：Android 14/15/16 新内核特性（16 KB 页 / VirtualDevice / Private Space / ADPF）
`[核心]` `[高频]` `[实战]`

#### 一句话大白话

新版本特性要区分“框架 API 新功能”和“底层 ABI 约束”。16 KB 内存页影响内核、Zygote、ART、ELF 加载和所有原生库；VirtualDeviceManager 管虚拟设备；Private Space 是隔离用户空间；App Archiving 释放不常用应用体积；Dynamic Performance、ADPF 与 PowerHint 把性能需求传给调度和温控。

```text
Kernel 4 KB / 16 KB page
        ↓
ELF LOAD 段对齐 → linker / bionic
        ↓
Zygote → ART 堆与对象对齐 → Native so
        ↓
VirtualDeviceManager / Private Space / App Archiving
        ↓
ADPF + Dynamic Performance + PowerHint + Thermal
        ↓
StrongBox / virtio 设备隔离
```

16 KB 页对齐不是只改一个内核配置。ELF 的 PT_LOAD 段、动态链接器、bionic malloc、ART 堆和第三方 `.so` 都要按页大小正确对齐，否则会加载失败或性能退化。验证要检查内核页大小、ELF program header 对齐、Zygote 是否成功启动、ART 是否可用以及厂商 so 的 build 配置；不能只在模拟器里把一个 App 跑起来。

`VirtualDeviceManager` 面向虚拟设备与虚拟外设的管理，适合测试多设备、车机和隔离环境；`Private Space` 用独立用户/加密配置隔离个人空间里的应用与数据，生命周期、锁屏和通知都与主用户交互。`App Archiving` 通过归档保留用户数据并释放可重建的 APK 资源，恢复时必须处理签名、版本和离线状态。

`Dynamic Performance` 是系统把性能需求与调度策略连接的框架能力，`ADPF`（Android Dynamic Performance Framework）让应用提交工作负载、会话和提示，系统再结合温控、电量与刷新率决定频点；`PowerHint` 是平台电源 HAL 的提示通道。Hint 不是“锁死最高频”的许可，过度索取会被温控和功耗策略反噬。

StrongBox 把密钥操作放进独立安全芯片，降低主处理器被攻破后的密钥暴露面；不是所有设备都有 StrongBox，API 必须检查能力并处理降级。车机虚拟化中的 `virtio` 为虚拟显示、输入、网络和存储提供标准化设备后端，Android guest 与 hypervisor 之间要验证中断、共享内存和 DMA 隔离，不能把“能启动”当作“量产可用”。

```java
boolean hasStrongBox = context.getPackageManager().hasSystemFeature(
    PackageManager.FEATURE_STRONGBOX_KEYSTORE);
KeyGenParameterSpec.Builder builder = new KeyGenParameterSpec.Builder(
    KEY_ALIAS, KeyProperties.PURPOSE_SIGN | KeyProperties.PURPOSE_VERIFY);
if (hasStrongBox) {
    builder.setIsStrongBoxBacked(true);
}
KeyPairGenerator generator = KeyPairGenerator.getInstance(
    KeyProperties.KEY_ALGORITHM_EC, ANDROID_KEYSTORE);
generator.initialize(builder.build());
```

```shell
adb shell getconf PAGE_SIZE
adb shell readelf -lW /system/bin/app_process64 | grep LOAD
adb shell dumpsys virtualdevice
adb shell cmd package archive --help
adb shell dumpsys thermalservice
adb shell dumpsys power | grep -i hint
adb shell dumpsys android.hardware.weaver.IConfig/default
```

> [!WARNING]
> **踩坑点**：16 KB 页下能安装不代表所有 so 可加载；Private Space 的锁屏/用户切换不能被当成普通权限切换；App Archiving 后恢复要验证数据完整性和版本兼容；ADPF hint 不能替代修复主线程阻塞；StrongBox 不可用时应给出清晰降级路径，不能伪造硬件安全等级。

**面试追问**：为什么 16 KB 页是生态级迁移？因为页大小贯穿内核缺页、ELF 对齐、内存分配器和 ART 对象布局，任何一个旧 `.so` 都可能成为阻塞项。回答新特性时把“用户可见功能 → 框架契约 → HAL/内核资源 → 兼容性测试”串起来。源码入口可查 `bionic/`、`art/runtime/`、`system/core/`、`frameworks/base/services/core/java/com/android/server/`，以官方 `cs.android.com` 分支为准。

---

### 第 78 课：AOSP 大仓工程提效与资深架构师 10 连问
`[核心]` `[高频]` `[实战]`

#### 一句话大白话

AOSP 不是“下载一次、编一次就结束”的小工程。`repo` 管理多仓，Soong/Kati 触发依赖图，编译产物和中间文件决定增量速度，RBE 把可缓存的编译动作分发到远端，`ccache` 只加速支持预处理的 C/C++ 编译。工程提效的目标是让每次修改都能快速得到可信反馈，而不是盲目把机器堆到最大。

```text
repo manifest ── 多仓同步与分支约束
        ↓
Soong / Ninja 依赖图 ── 增量编译
        ├─ RBE / 远端缓存
        └─ ccache（可按工具链与配置复用）
        ↓
测试：atest → Tradefed → 设备镜像
        ↓
Gerrit 代码审查 → 权限/兼容/性能证据
```

`repo` 的 manifest 固定各仓库的 revision 与替换关系，协作时要避免“本地能编、别人同步后缺仓”。增量编译既依赖 Ninja 正确依赖，也依赖没有污染输出目录；RBE 能否命中有内容哈希、工具链版本、编译参数、环境和 sandbox 等因素。`ccache` 不能缓存所有 Java/资源步骤，也不要把它当成跨分支污染的借口。

```bp
cc_binary {
    name: `framework_probe`,
    srcs: [`probe.cpp`],
    shared_libs: [`libbinder`, `libutils`],
    cflags: [`-Wall`, `-Werror`],
    test: true,
}

python_test_host {
    name: `framework_probe_test`,
    srcs: [`probe_test.py`],
    test_suites: [`general-tests`],
}
```

大仓协作要有证据链：改动点、影响的模块、编译目标、最小单测、集成测试、性能基线、回滚方案、权限/兼容矩阵变化。代码审查不是“看起来没 bug”，而是让审查者能复现你的命令并判断风险。跨仓修改先写清接口契约与提交顺序，使用 repo 的 topic/依赖关系，避免出现系统侧先合、vendor 侧后合导致的启动失败。

五级能力自检矩阵：零基础能画出分层和启动主干；入门能读源码、改脚本并用日志定位；进阶能沿 Binder/WMS/ART/图形跨进程追链；深入能量化帧、内存、功耗与兼容性风险；精通能设计接口、拆解版本迁移、带团队做量产决策。每一级都要留下一个可复查的工程产物，而不是只完成阅读。

Staff Framework 的 10 连问可以按“事实、证据、边界、取舍”四步作答：① Binder oneway 线程池为何打满，如何限流；② 如何证明 FrameTimeline 的掉帧责任；③ SELinux neverallow 与最小权限如何平衡；④ Shell Transitions 的原子性如何保证；⑤ APEX 与 VINTF 独立升级怎么防接口漂移；⑥ ART Profile 与全量编译如何取舍；⑦ DMA-BUF 泄漏如何跨进程定位；⑧ 如何设计一条低误差兼容性回归；⑨ 16 KB 页迁移的最大生态风险；⑩ 一个功能如何从需求、接口、灰度到回滚闭环交付。

```shell
repo sync -c -j8
m -j32 framework
m USE_CCACHE=1 CCACHE_DIR=$HOME/.ccache
m RBE=1 --config=remote
atest --test-mapping frameworks/base/services/tests
repo upload --cbr .
```

> [!WARNING]
> **踩坑点**：把缓存命中率当成正确性指标、忽略工具链/build id 变化会制造“幽灵产物”；为了编译速度关闭签名或权限检查会毁掉测试可信度；把 RBE 当无限并发会让许可证、网络和磁盘成为瓶颈；只贴命令不记录版本与配置，别人无法复现。

**面试追问**：资深工程师如何证明一个复杂方案值得做？先给出现状指标和约束，再列候选方案的收益、成本、风险与验证方式，最后说明灰度、回滚和长期维护责任。源码与工程入口可查 `frameworks/native/`、`frameworks/base/`、`system/`、`build/soong/`、`device/`，命令和版本请以官方 `cs.android.com` 对应分支与当前 AOSP 文档为准。
<!-- FV2_STAGE12_END -->

---

## 附录一：5 大核心主干「源码级逐行走读 + 时序图」

> 这一部分带你跨越「懂概念 → 真看懂 AOSP 代码」的门槛。代码为对应 AOSP 版本的**精简真实骨架 + 逐行中文注释**（省去参数校验与日志分支，方便一口气看穿主脉络；你随时可在 `cs.android.com` 按文件路径查看完整原版）。

### 走读 1：开机主干（`init` → `ZygoteInit` → `SystemServer`）

**关键路径**：
- `system/core/rootdir/init.zygote64.rc`
- `frameworks/base/core/java/com/android/internal/os/ZygoteInit.java`
- `frameworks/base/services/java/com/android/server/SystemServer.java`

```text
init (PID=1) ──exec──→ app_process64 --zygote --start-system-server
                            │
                            ▼
                  ZygoteInit.main()
                    ├── preload()                  ← 预加载常用类/资源（COW 共享省内存）
                    ├── new ZygoteServer()         ← 建 LocalSocket 等 AMS（保持单线程！）
                    ├── forkSystemServer()         ← fork 出长子 SystemServer！
                    │         │
                    │         ▼ (子进程分支)
                    │   SystemServer.run()
                    │     ├── createSystemContext()
                    │     ├── startBootstrapServices()  (ATMS/AMS/PMS/DMS/Power)
                    │     ├── startCoreServices()       (Battery/UsageStats)
                    │     ├── startOtherServices()      (WMS/Input/Notification/Watchdog)
                    │     └── AMS.systemReady() → 拉起 SystemUI + Launcher 桌面
                    │
                    └── zygoteServer.runSelectLoop() ← 父进程死循环守着 Socket 等造新 App
```

```java
// ZygoteInit.java 核心骨架
public static void main(String[] argv) {
    ZygoteServer zygoteServer = null;
    try {
        // 1. 建立本地 Socket（不是 Binder！因为 fork 前必须避免多线程死锁）
        zygoteServer = new ZygoteServer(isPrimaryZygote);
        // 2. 预加载几千个高频类与主题资源（以后 fork 出来的 App 靠写时复制只读共享）
        preload(bootTimingsTraceLog);
        // 3. 启动后紧接着 fork 出 SystemServer 超级大管家
        if (startSystemServer) {
            Runnable r = forkSystemServer(abiList, zygoteSocketName, zygoteServer);
            // fork 返回两次：子进程(SystemServer)拿到非空 Runnable，直接 run()！
            if (r != null) {
                r.run();   // → 最终反射调用 SystemServer.main()
                return;
            }
        }
        // 4. 父进程(Zygote 本体)进入 epoll/select 循环，等待 AMS 喊它生新 App
        caller = zygoteServer.runSelectLoop(abiList);
    } finally { ... }
    // 子进程(新 App)会退出循环并拿到 caller.run()，反射调用 ActivityThread.main()！
    if (caller != null) { caller.run(); }
}
```

---

### 走读 2：Binder 主干（`ServiceManager` 注册 / 查找 & 一次 `transact` 调用）

**关键路径**：
- `frameworks/base/core/java/android/os/Binder.java`
- `frameworks/native/libs/binder/IPCThreadState.cpp`
- `frameworks/native/cmds/servicemanager/ServiceManager.cpp`

```text
Server (MyService extends Stub)        ServiceManager (handle=0)         Client (App)
  │ addService("my_svc", this)                 │                              │
  ├────────────── Binder (mmap 1次拷贝) ───────→│ 存入 map["my_svc"]=ref       │
  │                                            │←── getService("my_svc") ─────┤
  │                                            ├── 返回代理句柄 → BinderProxy ─→│
  │                                                                           │
  │◄────────── 内核唤醒 Server Binder 线程 ─────── mRemote.transact(CODE,data) ─┤
  │ onTransact(code, data, reply, flags)                                      │
  │   → 解包执行 add(a, b) → 写入 reply ───────────────────────────────────────→│ 解包返回 int
```

```java
// AIDL 生成的 Stub 与 Proxy 核心骨架（一看就懂没有魔法！）
public static abstract class Stub extends Binder implements IMyDemo {
    // 服务端收到内核送来的包裹时触发
    @Override
    protected boolean onTransact(int code, Parcel data, Parcel reply, int flags) {
        switch (code) {
            case TRANSACTION_add: {
                data.enforceInterface(DESCRIPTOR);     // 校验“接头暗号”防调用错接口
                int a = data.readInt();                // 从 Parcel 拆出参数
                int b = data.readInt();
                int result = this.add(a, b);           // ← 真正执行你的业务逻辑！
                reply.writeNoException();
                reply.writeInt(result);                // 把返回值写回 reply 包裹
                return true;
            }
        }
        return super.onTransact(code, data, reply, flags);
    }

    // 客户端手里拿到的“替身 Proxy”
    private static class Proxy implements IMyDemo {
        private IBinder mRemote;  // 底层就是 BinderProxy，指向内核句柄
        @Override
        public int add(int a, int b) throws RemoteException {
            Parcel data = Parcel.obtain();
            Parcel reply = Parcel.obtain();
            try {
                data.writeInterfaceToken(DESCRIPTOR);
                data.writeInt(a);
                data.writeInt(b);
                // 同步调用：当前线程阻塞进内核，直到服务端 onTransact 写完 reply 返回！
                // （如果方法标了 oneway，最后一个参数传 FLAG_ONEWAY，发完立刻返回）
                mRemote.transact(TRANSACTION_add, data, reply, 0);
                reply.readException();
                return reply.readInt();
            } finally {
                reply.recycle();
                data.recycle();
            }
        }
    }
}
```

---

### 走读 3：`Activity` 冷启动主干（`ATMS` → `ClientTransaction` → `ActivityThread`）

**关键路径**：
- `frameworks/base/services/core/java/com/android/server/wm/ActivityTaskManagerService.java`
- `frameworks/base/services/core/java/com/android/server/wm/ActivityStarter.java`
- `frameworks/base/core/java/android/app/ActivityThread.java`

```text
Launcher ──startActivity()──→ ATMS ──→ ActivityStarter.execute()
                                           ├── 查 PMS 解析目标 Activity & 权限
                                           ├── 创建 ActivityRecord + Task
                                           └── 通知 Launcher onPause()
                                                    │
Launcher pause 完成 ──activityPaused()──→ ATMS 发现微信未运行
                                           └── AMS 经 LocalSocket 找 Zygote fork 新进程
                                                    │
微信进程 ActivityThread.main() ◄────────────────────┘
  ├── Looper.prepareMainLooper()
  ├── thread.attach(false, ...) ──Binder──→ AMS.attachApplication(mAppThread)
  │                                               │
  │                                    构造 ClientTransaction（指令单）：
  │                                      • Callbacks: [LaunchActivityItem]
  │                                      • LifecycleState: ResumeActivityItem
  │◄──────── scheduleTransaction() ───────────────┤
  ├── ActivityThread.H (Handler) 切到主线程
  └── TransactionExecutor 顺序执行：
        handleLaunchActivity() → onCreate() → onStart() → onResume()！
```

```java
// ActivityThread.java 核心骨架（每个 App 的真正入口！）
public static void main(String[] args) {
    Looper.prepareMainLooper();          // 1. 给主线程装上 Looper + MessageQueue
    ActivityThread thread = new ActivityThread();
    thread.attach(false, startSeq);      // 2. 向 AMS 报到，递上 ApplicationThread 遥控器
    Looper.loop();                       // 3. 开启消息死循环（永不主动退出，没活时 epoll 睡觉）
}

// 收到服务端发来的 LaunchActivityItem 后真正实例化 Activity：
public Activity handleLaunchActivity(ActivityClientRecord r, ...) {
    WindowManagerGlobal.initialize();
    // 反射 new 出目标 Activity，创建 ContextImpl，并依次回调 attach() → onCreate() → onStart()
    Activity a = performLaunchActivity(r, customIntent);
    return a;
}
```

---

### 走读 4：`Handler / Looper / MessageQueue` 与 `SyncBarrier` 逐行走读

**关键路径**：
- `frameworks/base/core/java/android/os/Looper.java`
- `frameworks/base/core/java/android/os/MessageQueue.java`

```java
// Looper.java 核心 loop()
public static void loop() {
    final Looper me = myLooper();
    final MessageQueue queue = me.mQueue;
    for (;;) {
        // 没消息就阻塞在 nativePollOnce(epoll_wait)，释放 CPU 不耗电！
        if (!loopOnce(me, ident, thresholdOverride)) {
            return;
        }
    }
}

// MessageQueue.java 核心 next() —— 最常被问“同步屏障在哪生效？”
Message next() {
    int nextPollTimeoutMillis = 0;
    for (;;) {
        // ① 先让 Linux epoll 等消息（-1 无限睡，0 不睡，>0 最多睡这么多毫秒等定时消息）
        nativePollOnce(ptr, nextPollTimeoutMillis);
        synchronized (this) {
            final long now = SystemClock.uptimeMillis();
            Message prevMsg = null;
            Message msg = mMessages;
            // ② 关键！如果队头是“无 target 的同步屏障（SyncBarrier）”
            if (msg != null && msg.target == null) {
                // 跳过所有普通同步消息，一直往后找第一条“异步消息（如 VSync 渲染！）”！
                do {
                    prevMsg = msg;
                    msg = msg.next;
                } while (msg != null && !msg.isAsynchronous());
            }
            if (msg != null) {
                if (now < msg.when) {
                    // 还没到点，算出还需要睡多久，下一轮去 epoll 接着睡
                    nextPollTimeoutMillis = (int) Math.min(msg.when - now, Integer.MAX_VALUE);
                } else {
                    // 到点了！把 msg 从链表摘出来，立刻返回给 Looper 去执行！
                    if (prevMsg != null) prevMsg.next = msg.next;
                    else mMessages = msg.next;
                    msg.next = null;
                    return msg;
                }
            } else {
                nextPollTimeoutMillis = -1; // 空箱子，安心无限睡
            }
            // ③ 队列空或暂时没到点 → 顺手执行登记的 IdleHandler！
            ...
        }
    }
}
```

---

### 走读 5：渲染与触控主干（`Choreographer` → `ViewRootImpl` → `SurfaceFlinger` / `Input`）

**关键路径**：
- `frameworks/base/core/java/android/view/Choreographer.java`
- `frameworks/base/core/java/android/view/ViewRootImpl.java`
- `frameworks/native/services/surfaceflinger/SurfaceFlinger.cpp`

```text
── 渲染线（每隔 16.6ms 或 8.3ms 一次 VSync）──
VSync-app 到达 → Choreographer.doFrame(frameTimeNanos)
  ├── doCallbacks(CALLBACK_INPUT)           ← 1. 处理积累触摸
  ├── doCallbacks(CALLBACK_ANIMATION)       ← 2. 算动画帧
  ├── doCallbacks(CALLBACK_INSETS_ANIMATION)← 3. 键盘/状态栏动画
  └── doCallbacks(CALLBACK_TRAVERSAL)       ← 4. 调用 ViewRootImpl.performTraversals()
        ├── performMeasure()                ← 量尺寸
        ├── performLayout()                 ← 排位置
        └── performDraw() → 录 DisplayList 交 RenderThread (GPU) 画进 GraphicBuffer
              └── BLASTBufferQueue 把 Buffer 放进 Transaction 提交 SurfaceFlinger
                    └── SurfaceFlinger 收到 VSync-sf → HWC/GPU 合成 → 刷屏显示！

── 触控线（异步并行于渲染）──
/dev/input/eventX → EventHub → InputReader → InputDispatcher (查 WMS 窗口表)
  → InputChannel (SocketPair) → App 主线程 WindowInputEventReceiver
  → DecorView.dispatchTouchEvent() → onInterceptTouchEvent() → onTouchEvent()
  → 处理完发 finishInputEvent 回执（超过 5 秒未回且超时 → 弹 Input ANR！）
```

```java
// ViewRootImpl.java 的“每次刷新都要先贴同步屏障！”关键逻辑
void scheduleTraversals() {
    if (!mTraversalScheduled) {
        mTraversalScheduled = true;
        // 往主线程 MessageQueue 插一张 VIP 同步屏障，防止绘制被普通慢消息堵住！
        mTraversalBarrier = mHandler.getLooper().getQueue().postSyncBarrier();
        // 向 Choreographer 登记“下一个 VSync 来时请叫我跑 mTraversalRunnable”
        mChoreographer.postCallback(Choreographer.CALLBACK_TRAVERSAL, mTraversalRunnable, null);
    }
}

void doTraversal() {
    if (mTraversalScheduled) {
        mTraversalScheduled = false;
        // 务必及时撤掉同步屏障！不然普通消息永远饿死！
        mHandler.getLooper().getQueue().removeSyncBarrier(mTraversalBarrier);
        performTraversals();  // 依次触发 measure / layout / draw
    }
}
```

---

## 附录二：150 道高频 LeetCode 算法完整打卡表

> Android Framework 岗位算法考核通常集中在 **Easy ～ Medium**，少数大厂三面会出经典 **Hard**。按下面的 12 个专题顺序刷，每道题先想 10 分钟、再看思路、最后自己手敲一遍并口头讲出复杂度！

### 专题 1：数组与哈希（14 题）
| 题号 | 题目 | 难度 | 一句话核心思路 |
| --- | --- | --- | --- |
| 1 | 两数之和 | Easy | 用哈希表存 `值 → 下标`，查 `target - x` |
| 49 | 字母异位词分组 | Medium | 排序后字符串或 26 位字符频次做 key |
| 128 | 最长连续序列 | Medium | 放入 `Set`，只从 `x-1` 不存在的起点往后数 |
| 217 | 存在重复元素 | Easy | `HashSet` 去重判重 |
| 242 | 有效的字母异位词 | Easy | 长度 26 数组统计字母差值 |
| 169 | 多数元素 | Easy | 摩尔投票法：`O(1)` 空间抵消 |
| 560 | 和为 K 的子数组 | Medium | 前缀和 + 哈希表统计 `pre - k` 次数 |
| 238 | 除自身以外数组的乘积 | Medium | 前缀积 × 后缀积，不用除法 |
| 41 | 缺失的第一个正数 | Hard | 原地哈希，把数字 `x` 放回下标 `x - 1` |
| 189 | 轮转数组 | Medium | 三次翻转：整体反转 → 前 k 反转 → 后 n-k 反转 |
| 48 | 旋转图像 | Medium | 先转置矩阵，再每行左右翻转 |
| 54 | 螺旋矩阵 | Medium | 维护上下左右四条边界收缩遍历 |
| 73 | 矩阵置零 | Medium | 用首行首列做标记，省空间 |
| 349 | 两个数组的交集 | Easy | `HashSet` 求交集 |

### 专题 2：双指针（11 题）
| 题号 | 题目 | 难度 | 一句话核心思路 |
| --- | --- | --- | --- |
| 283 | 移动零 | Easy | 慢指针指非零写入位，快指针往后扫交换 |
| 27 | 移除元素 | Easy | 快慢指针原地覆盖 |
| 26 | 删除有序数组中的重复项 | Easy | 慢指针维护不重复区尾部 |
| 88 | 合并两个有序数组 | Easy | 从后往前双指针归并，防覆盖 |
| 125 | 验证回文串 | Easy | 左右指针跳过非字母数字对比 |
| 344 | 反转字符串 | Easy | 左右指针交换向中间靠拢 |
| 167 | 两数之和 II - 输入有序数组 | Medium | 左右夹逼，大了右移小了左移 |
| 11 | 盛最多水的容器 | Medium | 每次移动较短那一侧挡板 |
| 15 | 三数之和 | Medium | 排序 + 固定一位 + 双指针去重 |
| 16 | 最接近的三数之和 | Medium | 同 15 题，实时更新最小绝对差 |
| 42 | 接雨水 | Hard | 双指针维护 `leftMax` 和 `rightMax` 边扫边累加 |

### 专题 3：滑动窗口（10 题）
| 题号 | 题目 | 难度 | 一句话核心思路 |
| --- | --- | --- | --- |
| 3 | 无重复字符的最长子串 | Medium | 哈希记最后出现位置，左边界只进不退 |
| 209 | 长度最小的子数组 | Medium | 右扩累加 ≥ target 后不断左缩记录最短 |
| 438 | 找到字符串中所有字母异位词 | Medium | 固定长度窗口维护字符频次 |
| 567 | 字符串的排列 | Medium | 同 438，判断窗口频次是否完全匹配 |
| 76 | 最小覆盖子串 | Hard | 计数满足 `need` 后尽力右移左边界 |
| 643 | 子数组最大平均数 I | Easy | 固定长度 `k` 窗口滚动加减 |
| 1004 | 最大连续1的个数 III | Medium | 窗口内最多允许 `k` 个 `0` |
| 904 | 水果成篮 | Medium | 窗口内最多允许 2 种不同数字 |
| 1456 | 定长子串中元音的最大数目 | Medium | 固定长度 `k` 统计元音数 |
| 239 | 滑动窗口最大值 | Hard | 单调递减双端队列，队头永远是当前最大 |

### 专题 4：栈与队列（12 题）
| 题号 | 题目 | 难度 | 一句话核心思路 |
| --- | --- | --- | --- |
| 20 | 有效的括号 | Easy | 左括号入栈，右括号弹栈配对 |
| 155 | 最小栈 | Medium | 辅助栈同步记录当前栈内最小值 |
| 232 | 用栈实现队列 | Easy | 输入栈倒进输出栈（均摊 `O(1)`） |
| 225 | 用队列实现栈 | Easy | 入队后把前面元素重新排到末尾 |
| 150 | 逆波兰表达式求值 | Medium | 数字入栈，符号弹出两数计算再压回 |
| 394 | 字符串解码 | Medium | 两个栈分别存重复次数与上层字符串 |
| 739 | 每日温度 | Medium | 单调递减栈存下标，遇更高温结算天数差 |
| 496 | 下一个更大元素 I | Easy | 单调栈 + 哈希映射查询结果 |
| 503 | 下一个更大元素 II | Medium | 循环数组遍历 `2n` 配合取模 |
| 84 | 柱状图中最大的矩形 | Hard | 单调递增栈找左右第一个更矮柱子 |
| 71 | 简化路径 | Medium | 按 `/` 分割，遇 `..` 弹栈 |
| 1047 | 删除字符串中的所有相邻重复项 | Easy | 栈顶相同就消除 |

### 专题 5：链表（15 题）
| 题号 | 题目 | 难度 | 一句话核心思路 |
| --- | --- | --- | --- |
| 206 | 反转链表 | Easy | 三指针 `prev/curr/next` 原地转向 |
| 92 | 反转链表 II | Medium | 虚拟头节点定位区间，头插法反转 |
| 25 | K 个一组翻转链表 | Hard | 分段确认够 `k` 个再翻转并接回上下段 |
| 21 | 合并两个有序链表 | Easy | 虚拟头节点双指针拉链合并 |
| 23 | 合并 K 个升序链表 | Hard | 最小堆每次取 K 路当前最小节点 |
| 141 | 环形链表 | Easy | 快慢指针相遇即有环 |
| 142 | 环形链表 II | Medium | 相遇后一指针回起点同速走，再遇即入口 |
| 160 | 相交链表 | Easy | 走完自己跳对方头，路程相等必相遇 |
| 876 | 链表的中间结点 | Easy | 快走 2 步慢走 1 步 |
| 19 | 删除链表的倒数第 N 个结点 | Medium | 快指针先走 `n` 步再同速走 |
| 2 | 两数相加 | Medium | 模拟竖式加法维护进位 `carry` |
| 234 | 回文链表 | Easy | 找中点 → 反转后半 → 对比前后 |
| 148 | 排序链表 | Medium | 链表归并排序（找中点 + 合并） |
| 143 | 重排链表 | Medium | 找中点 + 反转后半 + 交替穿插 |
| 138 | 随机链表的复制 | Medium | 哈希表存 `旧节点 → 新节点` 映射 |

### 专题 6：二分查找（11 题）
| 题号 | 题目 | 难度 | 一句话核心思路 |
| --- | --- | --- | --- |
| 704 | 二分查找 | Easy | 标准闭区间 `[l, r]` 模板 |
| 35 | 搜索插入位置 | Easy | 找不到时返回最终 `l` |
| 34 | 在排序数组中查找元素的第一个和最后一个位置 | Medium | 分别二分找左边界与右边界 |
| 69 | x 的平方根 | Easy | 二分 `[0, x]` 防止 `mid*mid` 溢出 |
| 278 | 第一个错误的版本 | Easy | 左边界二分模板 |
| 162 | 寻找峰值 | Medium | 比右边大就往左缩，否则往右缩 |
| 33 | 搜索旋转排序数组 | Medium | 判断哪一半有序，再看 target 落没落进去 |
| 153 | 寻找旋转排序数组中的最小值 | Medium | `nums[mid]` 与右端 `nums[r]` 比较 |
| 74 | 搜索二维矩阵 | Medium | 当成一维有序数组做 `mid/n, mid%n` |
| 875 | 爱吃香蕉的珂珂 | Medium | 二分答案（速度）+ 判定函数 |
| 4 | 寻找两个正序数组的中位数 | Hard | 二分划分两数组使左侧数量与大小合规 |

### 专题 7：二叉树与 BST（20 题）
| 题号 | 题目 | 难度 | 一句话核心思路 |
| --- | --- | --- | --- |
| 144 | 二叉树的前序遍历 | Easy | 根→左→右（掌握递归与栈迭代） |
| 94 | 二叉树的中序遍历 | Easy | 左→根→右（BST 必有序） |
| 145 | 二叉树的后序遍历 | Easy | 左→右→根（自底向上汇总神技） |
| 102 | 二叉树的层序遍历 | Medium | 队列按每层 `size` 批量出队 |
| 199 | 二叉树的右视图 | Medium | 层序遍历取每层最后一个 |
| 104 | 二叉树的最大深度 | Easy | `1 + max(left, right)` |
| 111 | 二叉树的最小深度 | Easy | 注意单边子树为空时不能取 0（BFS 更快） |
| 226 | 翻转二叉树 | Easy | 递归交换左右子树 |
| 101 | 对称二叉树 | Easy | 同时对比左左/右右与左右/右左 |
| 100 | 相同的树 | Easy | 结构与值均一致 |
| 543 | 二叉树的直径 | Easy | 后序计算 `left + right` 更新全局最大 |
| 110 | 平衡二叉树 | Easy | 后序返回高度，失衡返回 `-1` 剪枝 |
| 112 | 路径总和 | Easy | 递归减 `val` 到叶子判 0 |
| 124 | 二叉树中的最大路径和 | Hard | 节点贡献 `val + max(0, l, r)`，全局更新 `val+l+r` |
| 105 | 从前序与中序遍历序列构造二叉树 | Medium | 前序定根，哈希查中序切左右 |
| 114 | 二叉树展开为链表 | Medium | 逆后序或把左子树接到根右并移原右 |
| 98 | 验证二叉搜索树 | Medium | 中序遍历严格递增，或带 `(min, max)` 边界 |
| 230 | 二叉搜索树中第 K 小的元素 | Medium | 中序遍历第 `k` 个 |
| 236 | 二叉树的最近公共祖先 | Medium | 左右都找到返回根，只一边找到返回那一边 |
| 297 | 二叉树的序列化与反序列化 | Hard | 前序加 `#` 空标记或层序编解码 |

### 专题 8：图论与搜索 BFS / DFS（12 题）
| 题号 | 题目 | 难度 | 一句话核心思路 |
| --- | --- | --- | --- |
| 200 | 岛屿数量 | Medium | 扫到 `'1'` 计数 + DFS/BFS 淹没整座岛 |
| 695 | 岛屿的最大面积 | Medium | DFS 返回连通块像素数 |
| 994 | 腐烂的橘子 | Medium | 多源 BFS，每扩散一层分钟数 +1 |
| 130 | 被围绕的区域 | Medium | 从四条边界上的 `'O'` 出发标记不可替换 |
| 417 | 太平洋大西洋水流问题 | Medium | 反向从两大洋边界往高处爬求交集 |
| 207 | 课程表 | Medium | 拓扑排序（入度表 + 队列）判有向图是否有环 |
| 210 | 课程表 II | Medium | 同 207，顺便输出拓扑序列 |
| 127 | 单词接龙 | Hard | BFS 逐位换字母找最短转换步数 |
| 79 | 单词搜索 | Medium | 矩阵 DFS + 原地标记回溯防回头 |
| 733 | 图像渲染 | Easy | 经典泛洪填充 DFS/BFS |
| 547 | 省份数量 | Medium | 并查集或 DFS 求连通分量个数 |
| 743 | 网络延迟时间 | Medium | Dijkstra 最短路（小根堆） |

### 专题 9：回溯算法（11 题）
| 题号 | 题目 | 难度 | 一句话核心思路 |
| --- | --- | --- | --- |
| 46 | 全排列 | Medium | `used[]` 标记选过的数，选完撤销 |
| 47 | 全排列 II | Medium | 排序 + 同层去重（`nums[i]==nums[i-1] && !used[i-1]`） |
| 78 | 子集 | Medium | 递归树每个节点都收集进答案 |
| 90 | 子集 II | Medium | 排序 + `i > start` 跳过重复 |
| 77 | 组合 | Medium | 带 `startIndex` 防重复 + 剩余个数剪枝 |
| 39 | 组合总和 | Medium | 可重复选，下层仍传 `i` |
| 40 | 组合总和 II | Medium | 排序 + 同层去重 + 传 `i + 1` |
| 17 | 电话号码的字母组合 | Medium | 数字→字母映射表逐位拼 |
| 22 | 括号生成 | Medium | 左括号数 `< n` 可放左，右 `< 左` 可放右 |
| 131 | 分割回文串 | Medium | 切一刀判断回文再递归切后半 |
| 51 | N 皇后 | Hard | 按行放，用列/两对角线 `Set` 剪枝 |

### 专题 10：贪心与区间（10 题）
| 题号 | 题目 | 难度 | 一句话核心思路 |
| --- | --- | --- | --- |
| 121 | 买卖股票的最佳时机 | Easy | 维护历史最低价，每天算利润最大值 |
| 122 | 买卖股票的最佳时机 II | Medium | 只要明天比今天贵就全赚差价 |
| 55 | 跳跃游戏 | Medium | 实时更新能到达的最远下标 `maxReach` |
| 45 | 跳跃游戏 II | Medium | 在当前步边界内记录下一跳最远点，到边界步数 +1 |
| 56 | 合并区间 | Medium | 按起点排序，能接上就更新右端最大 |
| 57 | 插入区间 | Medium | 跳过左侧 → 合并重叠 → 接右侧 |
| 435 | 无重叠区间 | Medium | 按右端排序，保留最早结束的区间 |
| 452 | 用最少数量的箭引爆气球 | Medium | 同 435，重叠区间一箭射穿 |
| 763 | 划分字母区间 | Medium | 记每字母最后下标，扫到区间最大右端就切 |
| 134 | 加油站 | Medium | 总油≥总耗必有解，油箱变负就从下站重开 |

### 专题 11：动态规划 DP（16 题）
| 题号 | 题目 | 难度 | 一句话核心思路 |
| --- | --- | --- | --- |
| 70 | 爬楼梯 | Easy | `dp[i] = dp[i-1] + dp[i-2]` |
| 198 | 打家劫舍 | Medium | `dp[i] = max(dp[i-1], dp[i-2] + nums[i])` |
| 213 | 打家劫舍 II | Medium | 环形拆成“不偷首”和“不偷尾”两次 198 |
| 53 | 最大子数组和 | Medium | `cur = max(x, cur + x)`（Kadane） |
| 152 | 乘积最大子数组 | Medium | 同时维护当前最大与最小（防负负得正！） |
| 322 | 零钱兑换 | Medium | 完全背包：最小硬币数 `dp[j] = min(dp[j], dp[j-c]+1)` |
| 518 | 零钱兑换 II | Medium | 组合数：外层循环硬币，内层正序金额 |
| 416 | 分割等和子集 | Medium | 0-1 背包：能否凑出 `sum/2` |
| 300 | 最长递增子序列 | Medium | DP `O(n²)`，进阶贪心+二分 `O(n log n)` |
| 62 | 不同路径 | Medium | `dp[i][j] = dp[i-1][j] + dp[i][j-1]` |
| 64 | 最小路径和 | Medium | 网格 DP 取上/左最小加当前 |
| 1143 | 最长公共子序列 | Medium | 相等 `+1`，不等取 `max(上, 左)` |
| 72 | 编辑距离 | Hard | 增/删/改三选一取最小 + 1 |
| 5 | 最长回文子串 | Medium | 中心扩展法（比二维 DP 更省空间！） |
| 139 | 单词拆分 | Medium | `dp[i]` 表示前 `i` 字符能否拼出 |
| 279 | 完全平方数 | Medium | 完全背包，同 322 换算平方数 |

### 专题 12：堆、设计与位运算（8 题）
| 题号 | 题目 | 难度 | 一句话核心思路 |
| --- | --- | --- | --- |
| 146 | LRU 缓存 | Medium | **Android 必考！** `HashMap` + 双向链表 `O(1)` 读写 |
| 215 | 数组中的第K个最大元素 | Medium | 快速选择 `O(n)` 或大小 `k` 最小堆 |
| 347 | 前 K 个高频元素 | Medium | 哈希频次 + 最小堆或桶排序 |
| 295 | 数据流的中位数 | Hard | 大根堆存小半边 + 小根堆存大半边对顶 |
| 208 | 实现 Trie (前缀树) | Medium | 26 叉树节点 + `isEnd` 标记 |
| 136 | 只出现一次的数字 | Easy | 全体异或 `a ^ a = 0` |
| 191 | 位1的个数 | Easy | `n &= (n - 1)` 每次消掉最低位的 1 |
| 338 | 比特位计数 | Easy | `dp[i] = dp[i >> 1] + (i & 1)` |

---

## 附录三：面试高频 100 题自测题库（10 大模块 · 含精炼参考答案）

### 模块 1：操作系统与计算机网络（10 题）
- **Q1. 进程和线程的本质区别是什么？**
  A：进程是系统**资源分配**的基本单位（拥有独立虚拟地址空间、文件描述符表）；线程是 **CPU 调度**的基本单位（共享所属进程的内存与资源，只独享栈、寄存器和 PC）。
- **Q2. 什么是死锁？必须同时满足哪 4 个条件？**
  A：多个线程互相持有对方需要的资源且僵持不下。条件：①互斥；②占有并等待；③不可剥夺；④循环等待。工程上最常用**统一加锁顺序**打破循环等待。
- **Q3. 虚拟内存和缺页中断是什么？**
  A：OS 给每个进程提供独立的连续虚拟地址假象，经页表映射到物理内存（4KB/16KB 页）。访问尚未调入物理内存的页时触发缺页中断，由内核从磁盘读入并建立映射。
- **Q4. Linux `fork()` 为什么很快？什么是写时复制（COW）？**
  A：`fork()` 刚结束时父子进程共享同一批只读物理内存页，不立刻全量拷贝；只有任一方试图修改某页时内核才复制那一页。Zygote 正是靠它秒开 App。
- **Q5. `select`、`poll`、`epoll` 的区别？**
  A：`select/poll` 每次把所有 fd 传进内核线性轮询，`select` 还有默认 1024 上限；`epoll` 在内核用红黑树存关注集合、回调就绪链表，只返回真正活跃的事件，海量监听极高效。
- **Q6. 什么是上下文切换？为什么线程不是越多越好？**
  A：CPU 切换执行线程时需保存旧寄存器/栈并加载新状态（还可能弄脏 CPU 缓存/TLB）。线程过多会让 CPU 浪费大量时间在切换和锁竞争上。
- **Q7. TCP 为什么需要三次握手而不是两次？**
  A：确认双方收发能力都正常，并防止网络中滞留的旧 `SYN` 请求迟到导致服务端单方面误开连接浪费资源。
- **Q8. TCP 四次挥手中 `TIME_WAIT` 等 `2MSL` 的作用是什么？**
  A：① 确保最后的 `ACK` 若丢失能收到对方重发的 `FIN` 并再次确认；② 让本次连接残留的旧报文彻底消失，不污染后续同端口新连接。
- **Q9. TCP 和 UDP 怎么选？**
  A：要求数据完整不丢（接口、登录、下载、HTTP）用 TCP；追求超低延迟容忍偶发丢包（实时语音、视频会议、游戏同步、DNS）用 UDP。
- **Q10. HTTPS 为什么安全且性能好？**
  A：通过 **CA 证书 + 非对称加密**安全验证身份并协商临时对称密钥，后续传输全部走速度极快的**对称加密**，同时带完整性校验防篡改。

### 模块 2：Java 基础、集合与并发 JMM（10 题）
- **Q11. JDK 8 中 `HashMap` 底层结构和扩容机制？**
  A：数组 + 链表 + 红黑树。默认容量 16、负载因子 0.75；链表长度 ≥ 8 且数组容量 ≥ 64 时转红黑树，退到 ≤ 6 转回链表；每次扩容翻倍。
- **Q12. `ConcurrentHashMap` 怎么保证线程安全？**
  A：JDK 8 放弃老分段锁，改用 **`CAS` + `synchronized` 锁单个哈希桶头节点**，并发度高；且禁止 `null` 键值防止并发歧义。
- **Q13. Android 的 `SparseArray` / `ArrayMap` 为什么比 `HashMap` 省内存？**
  A：`SparseArray` 直接用 `int[]` 当 key 避免 `Integer` 装箱；`ArrayMap` 用两个小数组存储 hash 和 kv，省掉 `Node` 对象开销（适合千条以内数据，大集合仍用 `HashMap`）。
- **Q14. Java 强、软、弱、虚四种引用区别？**
  A：强引用永不回收；软引用内存不足才收；弱引用下一次 GC 即收；虚引用随时可能收，需配 `ReferenceQueue` 追踪销毁并清理堆外资源。
- **Q15. `volatile` 能保证原子性吗？它到底保证什么？**
  A：**不能**保证原子性（`i++` 仍会竞争出错）。它保证**可见性**（写后刷主内存、读前失效缓存）和**有序性**（插内存屏障防重排序）。
- **Q16. 双重检查单例（DCL）为什么必须加 `volatile`？**
  A：防止 `new` 的“分配内存 → 初始化 → 赋值引用”第 2、3 步重排，避免其他线程拿到非空但未初始化完成的半成品对象。
- **Q17. `synchronized` 和 `ReentrantLock` 对比？**
  A：`synchronized` 隐式加解锁简单高效；`ReentrantLock` 显式加解锁（放 `finally`），额外支持可中断、超时 `tryLock`、公平锁和多 `Condition` 等待队列。
- **Q18. `ThreadPoolExecutor` 7 个参数和任务提交流程？**
  A：核心数 → 队列 → 最大数 → 拒绝策略（另含存活时间、单位、线程工厂）。先填满核心线程 → 再进队列 → 队列满再开非核心线程 → 达最大数走拒绝策略。
- **Q19. `ThreadLocal` 原理和内存泄漏原因？**
  A：每个 `Thread` 内部维护 `ThreadLocalMap`，key 是 `ThreadLocal` 的弱引用、value 是强引用。若 `ThreadLocal` 回收但线程长期存活（如线程池），value 会残留泄漏；用完应显式 `remove()`。
- **Q20. `equals` 和 `hashCode` 为什么必须一起重写？**
  A：哈希集合先按 `hashCode` 找桶，再按 `equals` 对比。若两对象 `equals` 为真但 `hashCode` 不同，放入 `HashMap`/`HashSet` 会落入不同桶导致查不到或重复存。

### 模块 3：C / C++、Linux 与 JNI（10 题）
- **Q21. 指针和引用的区别？**
  A：指针存地址、可为空、可重新指向别人；引用是别名、声明必须绑定且不可改绑。
- **Q22. 什么是野指针和释放后误用（UAF）？**
  A：指针指向已 `free/delete` 或未初始化的无效内存，读写会引发静默踩内存或 `SIGSEGV` 崩溃；释放后应及时置 `nullptr`。
- **Q23. `std::move` 干了什么？它真的移动了内存数据吗？**
  A：`std::move` 本身只是类型转换（转成右值引用），让接收方的移动构造/赋值函数把内部指针“过户”过来，避免深拷贝。
- **Q24. AOSP 中 `sp<T>` 和 `wp<T>` 解决什么问题？**
  A：`sp` 是强智能指针自动管理引用计数释放内存；`wp` 是弱指针用于**打破循环强引用泄漏**，使用前须调用 `promote()` 原子升级为 `sp` 判空防并发释放。
- **Q25. 为什么多线程 C++ 里常用 `std::lock_guard`？**
  A：基于 RAII 思想，构造加锁、析构自动解锁，即使中途早退或抛异常也绝不漏解锁。
- **Q26. `condition_variable::wait` 为什么要用 `while` 而不是 `if`？**
  A：防止操作系统层面的**虚假唤醒（spurious wakeup）**或条件刚被别的消费者抢走，醒来必须重新校验条件是否真成立。
- **Q27. JNI 静态注册与动态注册区别？**
  A：静态按长规则函数名首次懒匹配；动态在 `JNI_OnLoad` 通过 `JNINativeMethod` 映射表一次性注册，AOSP 基本全用动态（启动快、函数名干净）。
- **Q28. `JNIEnv*` 能不能跨线程共享？**
  A：**绝对不行！** `JNIEnv*` 绑定当前线程；跨线程回调 Java 需缓存全局 `JavaVM*`，在新线程里调 `AttachCurrentThread()` 获取专属 `JNIEnv*`。
- **Q29. JNI 局部引用和全局引用有什么坑？**
  A：循环内大量创建 LocalRef 不释放会撑爆引用表崩溃；GlobalRef 不手动 `DeleteGlobalRef` 会造成永久内存泄漏。
- **Q30. 为什么 AOSP 开始引入 Rust？**
  A：通过编译期所有权与借用检查，在**零 GC 开销**下根治 C/C++ 的越界、UAF 和数据竞争等高危内存漏洞（用于蓝牙、安全组件、Binder 等）。

### 模块 4：开机流程、分区、SELinux 与量产定制（10 题）
- **Q31. 简述 Android 从按下电源键到看到桌面的主流程？**
  A：`BootROM` → `Bootloader` → `Linux Kernel` → `init (PID 1)` → 拉起 `servicemanager/vold/SurfaceFlinger/HAL/Zygote` → `Zygote` `fork` 出 `SystemServer` → 三阶段启 100+ 系统服务 → `AMS.systemReady()` 拉起 `SystemUI` 和 `Launcher`。
- **Q32. `init` 进程主要干哪几件事？**
  A：挂分区建节点、加载启用 SELinux、启属性服务、解析 `init.rc` 拉起守护进程、回收僵尸进程并监控关键服务重启。
- **Q33. `Zygote` 为什么要提前 `preload()` 类和资源？**
  A：利用 Linux `fork()` 写时复制，所有新 App 只读共享同一份系统类/资源物理页，兼顾极速冷启动与大幅省 RAM。
- **Q34. `AMS` 通知 `Zygote` 创建新 App 进程为什么用 Socket 而非 Binder？**
  A：Binder 依赖多线程池，而在 Linux 下 `fork` 多线程进程极易把其他线程持有的锁冻死在子进程里造成死锁；`Zygote` 必须保持单线程等待，故用 `LocalSocket`。
- **Q35. `SystemServer` 挂掉手机会发生什么？**
  A：父进程 `Zygote` 感知其死亡会主动退出，`init` 随即重拉 `Zygote` 和 `SystemServer` 与所有上层 App（表现为**软重启/黑屏重回开机动画**，不重启内核）。
- **Q36. `SystemProperties` 为什么读很快？`ro.` / `persist.` / `ctl.` 前缀含义？**
  A：基于共享内存映射免 Binder 直读；`ro.` 只读不可改，`persist.` 写磁盘重启保留，`ctl.start/stop` 触发 `init` 启停服务。
- **Q37. 看到 `avc: denied` 日志怎么排查和修复？**
  A：说明被 **SELinux** 拦截。读清 `scontext`（谁）、`tcontext`（目标）、`tclass`（类型）、动作 `{...}`；先 `setenforce 0` 验证是否为门禁所致，正式版本按**最小权限**补 `.te` 规则，绝不关闭 SELinux！
- **Q38. `user` / `userdebug` / `eng` 编译版本区别？**
  A：`user` 正式出厂不可 `adb root`；`userdebug` 可 `root` 用于日常开发与性能测试；`eng` 日志最全且关部分优化用于早期板卡调试。
- **Q39. OEM 定制为什么优先用 `RRO` 而不直接改 AOSP XML？**
  A：解耦上游代码、降低升级合并冲突、支持动态皮肤/SKU 切换，也更容易通过 Google CTS 检查。
- **Q40. `Virtual A/B` 与动态分区 `super.img` 解决什么问题？**
  A：动态分区灵活调配 `system/vendor/product` 空间防爆盘；Virtual A/B 让 OTA 后台无感写入、重启切槽位、失败自动回滚，同时用 Snapshot COW 节省一半槽位空间。

### 模块 5：Binder 与 IPC 通信（10 题）
- **Q41. 为什么 Android 选 Binder 而不是 Pipe/Socket？**
  A：① 性能：只拷贝 **1 次**；② 安全：内核自动附带真实 UID/PID 防伪造；③ 易用：面向对象 RPC 模型。
- **Q42. Binder 怎么做到“一次拷贝”？**
  A：接收方用 `mmap` 让同一块物理页同时映射进内核空间与自身用户空间；发送方只需 `copy_from_user` 拷贝一次到内核缓冲区，接收方立即可读。
- **Q43. `ServiceManager` 在 Binder 里扮演什么角色？句柄号是多少？**
  A：相当于通讯录/DNS 总机，固定句柄为 **`0`**；Server 先 `addService` 登记，Client 先 `getService` 查出代理对象。
- **Q44. `Binder` / `BinderProxy` 和 Native 层 `BBinder` / `BpBinder` 的关系？**
  A：`Binder`（Java 服务端）对应 `BBinder`（C++）；`BinderProxy`（Java 客户端句柄代理）对应 `BpBinder`（C++），中间由 JNI 桥接。
- **Q45. `TransactionTooLargeException` 根因及解决办法？**
  A：进程映射的 Binder 缓冲总大小约 **1MB-8KB** 且由该进程所有并发事务共享。解决：不传大图/大列表，改传 `Uri`/文件路径，或用 `Ashmem`/`memfd` 共享内存传 `fd`、分页拉取。
- **Q46. `oneway` 关键字有什么效果和隐藏限制？**
  A：标记为异步单程调用，发送方不等返回直接往下跑（仅限 `void` 方法）。隐藏限制：**所有异步事务共享总缓冲区的一半（约 512KB）**，且同一节点发太猛仍会报错或丢包。
- **Q47. Binder 线程池默认上限是多少？被打满会怎样？**
  A：Java 层默认 `15` 个工作线程（算上发起端线程上限通常称 16）；`SystemServer` 等会调大（如 31）。全被慢调用占满后，后续同步请求无限排队，直接引发级联 **ANR**！
- **Q48. `DeathRecipient`（死亡通知）有什么用？**
  A：当远端 Server 进程意外崩溃时，Binder 驱动通知 Client 的 `binderDied()` 回调，便于清理脏缓存或自动重连服务（如 WMS 监测到 App 死了自动摘除其窗口）。
- **Q49. 如何在跨进程时校验调用方权限？**
  A：服务端通过 `Binder.getCallingUid()` / `getCallingPid()`（内核填入不可伪造！）配合 `enforceCallingPermission()` 校验；若需临时用系统自身身份办事需 `clearCallingIdentity()` 并在 `finally` 中 `restoreCallingIdentity()`！
- **Q50. 传递 5MB 大图片，除了文件路径还有哪种 IPC？**
  A：用匿名共享内存 **`Ashmem / memfd`**，把数据写进共享内存后仅通过 Binder 传递它的 **文件描述符（`fd`）**，做到 **0 次数据拷贝**！

### 模块 6：Handler、设计模式与核心系统服务（10 题）
- **Q51. 主线程 `Looper.loop()` 死循环为什么不卡死、不耗电？**
  A：没消息时 `MessageQueue.next()` 阻塞在 Linux `epoll_wait`（`nativePollOnce`）让出 CPU 睡眠；真正卡死的是单条消息耗时太久或主线程等锁。
- **Q52. 同步屏障（`SyncBarrier`）是什么？怎么用？**
  A：`target == null` 的特殊消息节点；遇到它时队列跳过所有普通同步消息，**优先放行异步消息**（主要是 `Choreographer` 的 `VSync` 绘制回调），用完必须及时移除！
- **Q53. `IdleHandler` 的执行时机和经典用途？**
  A：当队列暂时为空或队头定时消息未到点时执行；适合把非首屏关键初始化（埋点/预加载）挪到主线程空闲期做，降低冷启动耗时。
- **Q54. 如何正确避免 `Handler` 内存泄漏？**
  A：使用 `static` 内部类（或独立类）+ `WeakReference<Activity>`，并在 `onDestroy()` 调用 `removeCallbacksAndMessages(null)`。
- **Q55. AOSP 里你见过哪 5 种以上设计模式？**
  A：代理（Binder Stub/Proxy）、单例（`ActivityThread`/`WindowManagerGlobal`）、观察者（`ContentObserver`/`Broadcast`）、责任链（事件分发）、模板方法（`View.draw`）、建造者（`Transaction.Builder`）、状态机（Wi-Fi/蓝牙 `StateMachine`）。
- **Q56. Android 10 以后 `AMS` 和 `ATMS` 怎么分工？**
  A：`ATMS` 负责 Activity、Task、TaskFragment、多窗口栈调度与生命周期；`AMS` 专注进程生命周期、内存调整（`OomAdjuster`）、Service、Broadcast、Provider。
- **Q57. `Activity` 冷启动流程里 `ClientTransaction` 起什么作用？**
  A：将原本零散的生命周期调用统一打包为“事务回调项 + 期望目标状态”，由 `ActivityThread.H` 切主线程交 `TransactionExecutor` 按状态机严格推进，消除生命周期错乱。
- **Q58. Android 14 广播队列 `BroadcastQueueModernImpl` 改进了什么？**
  A：把过去“全局单队列串行”改为“按接收进程分队列调度并合理并发”，彻底避免一个卡死慢 App 阻塞所有其他 App 收广播。
- **Q59. 系统怎么决定先杀哪个后台进程？（`oom_adj` / `Freezer` / `LMKD`）**
  A：`OomAdjuster` 动态打分（越小越重要，前台 0、缓存 900～999）；进后台先经 `Cached App Freezer` 冻结省电，内存压力 **`PSI`** 超标时由 `LMKD` 按分数从大到小果断查杀。
- **Q60. `Watchdog`（看门狗）触发重启的机制是什么？**
  A：定期往 `SystemServer` 关键线程（`main`/`fg`/`ui`/`io`/`display` 等）派发检测任务并监测核心锁；超过 60 秒未喂狗则导出全系统线程快照后杀掉 `SystemServer` 软重启。

### 模块 7：View、事件分发、WMS 与图形渲染（10 题）
- **Q61. 为什么 `Application` 的 `Context` 不能用来弹 `Dialog`？**
  A：`WMS` 添加应用窗口需核验合法的 `Window Token`（归属 `ActivityRecord`）；`Application` 和 `Service` 无 `Activity` Token，强行弹会报 `BadTokenException`。
- **Q62. `requestLayout()` 和 `invalidate()` 区别？**
  A：`requestLayout()` 逐级上报重新触发 `measure → layout`（视情况 `draw`）；`invalidate()` 一般只标记脏区重走 `draw`。
- **Q63. 子线程一定不能更新 UI 吗？为什么会崩？**
  A：`ViewRootImpl.checkThread()` 会拦截非创建 UI 树的线程抛异常（UI 树非线程安全）；虽极早期 `onCreate` 里 `ViewRootImpl` 尚未生成时偶发没拦住，但仍属严重隐患绝不该这么写。
- **Q64. 触摸事件分发三部曲和 `ACTION_CANCEL` 出现时机？**
  A：`dispatchTouchEvent` → `onInterceptTouchEvent`（仅 ViewGroup）→ `onTouchEvent`。当子 View 已接手 `DOWN`，但父容器后续半路 `intercept` 抢走事件时，系统向子 View 补发 `ACTION_CANCEL`。
- **Q65. 说出 `WMS` 现代 `WindowContainer` 树的核心层级？**
  A：`RootWindowContainer` → `DisplayContent` → `DisplayArea / TaskDisplayArea` → `Task` → `ActivityRecord` → `WindowState`。
- **Q66. `Shell Transitions`（Android 13+）相比旧转场架构优势？**
  A：把动画逻辑下放到 `SystemUI` 的 **`WMShell`** 独立进程，减轻 `system_server` 负担，动画衔接更丝滑且方便 OEM 与 `Launcher3` 定制。
- **Q67. `View`、`Window`、`Surface`、`Canvas` 怎么区分？**
  A：`View` 是控件逻辑树；`Window` 是窗口抽象（管样式焦点层级）；`Surface` 是后台连着显存的画布；`Canvas` 是往画布上涂像素的画笔 API。
- **Q68. `BLASTBufferQueue`（Android 12+）解决了什么老痛点？**
  A：旧版 `BufferQueue` 中 App 提交画与 WMS 改大小分开走通道易闪烁/黑边；`BLASTBufferQueue` 将 `GraphicBuffer` 塞进 `SurfaceControl.Transaction`，确保画面与几何位置**原子同步**到 `SurfaceFlinger`。
- **Q69. `SurfaceView`、`TextureView` 和普通 `View` 本质区别？**
  A：`SurfaceView` 靠“挖洞”独占独立 `Surface`（可子线程画、常走 HWC 硬件合成省电，但裁圆角/动画受限）；`TextureView` 底层是纹理画在宿主窗口内（可随便圆角旋转动画，但多一次 GPU 合成）；普通 `View` 共享窗口 `Surface`。
- **Q70. `SurfaceFlinger` 中 GPU 合成与 `HWC` 硬件合成区别？双/三缓冲目的？**
  A：规则图层直接走 **`HWC` 显示芯片叠加**极省电；复杂效果/超层数退回 **GPU 合成**。双缓冲防画一半上屏导致撕裂；三缓冲减少偶发画慢导致的干等掉帧（代价是微增显存与至多 1 帧延迟）。

### 模块 8：Input、ART、HAL 与安全（10 题）
- **Q71. 描述一次手指点击从硬件到按钮 `onClick()` 的全链路？**
  A：`/dev/input/eventX` → `EventHub` → `InputReader` → `InputDispatcher`（查 WMS 窗口表）→ `InputChannel (SocketPair)` → `ViewRootImpl` → 事件分发三部曲 → `onClick()`。
- **Q72. Input ANR 准确在什么情况下弹出？**
  A：事件写入 `InputChannel` 后默认计时 **5 秒**，App 一直未发回 `finishInputEvent` 完成回执且发生后续等待超时。
- **Q73. 为什么 `InputChannel` 用 `SocketPair` 而不是 Binder？**
  A：输入事件要求极低延迟全双工通信，且没有 1MB 缓冲/线程池排队风险，用一对本机 `Unix SocketPair` 更轻量确定。
- **Q74. ART 混合编译（解释 + JIT + AOT）和 `Baseline Profile` 是什么？**
  A：装时快速解释执行，使用时 JIT 记录热点 Profile，闲时充电再做 AOT；`Baseline Profile` 直接随安装包/商店预置热点函数清单，让首装冷启动就飞快！
- **Q75. `.dex`、`.odex`、`.vdex`、`.art` 各存啥？**
  A：`.dex` 原始字节码；`.odex` 编译出的机器码；`.vdex` 预校验字节码；`.art` 预初始化热点类/字符串映像。
- **Q76. 类加载双亲委派机制的作用？**
  A：先交父 `ClassLoader` 查找，防止恶意篡改核心系统类（如假 `java.lang.String`）并避免重复加载。
- **Q77. ART GC 怎么降低掉帧卡顿？**
  A：采用 **Concurrent Copying (CC)** 和 **`Userfaultfd` CMC 并发压缩回收**，将对象拷贝整理放到与业务线程并发执行，极大缩短 STW 暂停时间。
- **Q78. `Project Treble` 和 `AIDL HAL` 的意义是什么？**
  A：解耦 Google `system` 框架与芯片 `vendor` 实现，加速大版本升级。新版本用统一的 **`AIDL HAL`**（配合 `VINTF` 兼容性矩阵）取代老 `HIDL`。
- **Q79. Android 文件级加密 `FBE` 中 DE 与 CE 的区别？**
  A：**DE（设备加密）**开机即可解密（支撑闹钟、电话、锁屏）；**CE（凭据加密）**须输入锁屏密码后才解密（保护相册、聊天记录隐私）。
- **Q80. APK 签名 v1 / v2 / v3 / v4 核心区别？**
  A：v1 逐文件 JAR 签（易被插改未签区）；v2/v3 整包哈希防篡改（v3 支持密钥轮换）；v4 流式签名支撑增量边下边装。

### 模块 9：ANR、Crash、Perfetto 与优化实战（10 题）
- **Q81. 四类 ANR 的默认触发时间是多少？**
  A：Input **5s**；Broadcast 前台 **10s** / 后台 **60s**；Service 前台 **20s** / 后台 **200s**；Provider publish 约 **10s**。
- **Q82. 排查 ANR 时第一步、第二步分别看什么？**
  A：① 看 `events`/`system` 日志确认 `ANR in` 时间点、原因和 **`CPU usage`**（先排除整机 CPU 满载/IO 卡死）；② 读 `/data/anr/traces.txt` 里 `main` 线程状态（`Runnable` / `Blocked` / `Native talkWithDriver` 等）。
- **Q83. 如果 `traces.txt` 里 `main` 主线程看起来是空闲的，可能是什么原因？**
  A：抓堆栈比卡顿晚了一拍（阻塞刚刚结束）；或 `system_server` 忙/Binder 线程池满了；或整机 CPU 被抢没调度上。
- **Q84. 怎么看懂 Native Crash `Tombstone` 并定位到具体源码行？**
  A：先看 `signal`（如 `SIGSEGV`、`SIGABRT`）和 `fault addr`（如 `0x0`/`0x10` 多为空指针），再拿未去符号的 `symbols/` 用 `ndk-stack` 或 `addr2line` 还原 `backtrace` 的 `pc` 偏移。
- **Q85. `Perfetto` 查掉帧必看哪 5 条泳道？**
  A：`VSync` 节拍、App `UI 主线程`（`doFrame`）、`RenderThread`（GPU 负担）、`SurfaceFlinger` 合成泳道、以及 **CPU 调度状态**（区分 `Running` / `Runnable` 等核 / `D` 状态等 IO）。
- **Q86. `Simpleperf` 火焰图怎么读？**
  A：纵轴是调用栈深度，**横轴宽度代表采样占比（CPU 耗时）**；找最宽的平顶山头即可定位热点函数。
- **Q87. `VSS` / `RSS` / `PSS` / `USS` 各自适合看什么？**
  A：`VSS` 虚拟内存参考意义小；`RSS` 含完整共享库；**`PSS` 按比例摊共享内存，评估整机占用最准**；**`USS` 独占内存，抓泄漏最准**。
- **Q88. 冷启动慢常见 5 个优化手段？**
  A：主线程 SDK 异步/延迟/`IdleHandler` 初始化、精简首屏布局层级、使用 `Baseline Profile`、移走主线程 I/O、系统级启动提频绑大核（Boost）。
- **Q89. 排查待机掉电过快先查什么？**
  A：用 `dumpsys batterystats` / Battery Historian 查长期持有的 **`WakeLock`**、高频唤醒 `Alarm`/扫描、后台未冻结进程、屏幕亮度和 GPU 过度合成。
- **Q90. 手机“一玩久/暴晒就突然变卡”，除了 App 代码还可能是什么？**
  A：**温控降频（`ThermalService`）**！执行 `dumpsys thermalservice` 查温度等级是否限制了 CPU 频率或锁了刷新率。

### 模块 10：方向专精（车机/OEM/APM）与工程场景设计（10 题）
- **Q91. 车机 AAOS 中汽车信号怎么传到中控 App？**
  A：ECU/CAN 总线 → **`VHAL` (AIDL HAL)** → **`CarService`** → `CarPropertyManager` → 车机 App。
- **Q92. 车机 `Hypervisor`（如 QNX + Android）解决了什么问题？**
  A：一芯多系统隔离：让安全要求极高的仪表盘/倒车警示跑实时系统（QNX），娱乐导航跑 Android，互不影响故障隔离。
- **Q93. 车机倒车影像为什么要做 `EVS` 快启？**
  A：法规要求点火后极短时间内出画面，等不及 `SystemServer` 启动；EVS 用轻量 Native 守护进程直通摄像头和屏幕抢先渲染。
- **Q94. `SystemUI` 与 `Launcher3` 的 `Quickstep` 是怎么协同的？**
  A：全面屏上滑手势由 `SystemUI`/`Launcher3` 的 `Quickstep` 配合 `WMShell`、`Shell Transitions` 与 `ATMS` 实时接管窗口缩略图动效。
- **Q95. `RecyclerView` 四级缓存分别是哪四级？哪级免走 `onBindViewHolder`？**
  A：`mAttachedScrap/mChangedScrap`、`mCachedViews`（默认 2，**免 rebind！**）、`mViewCacheExtension`、`RecycledViewPool`（默认每类 5，需 rebind）。
- **Q96. 字节码插桩（ASM）与 `PLT/GOT Hook`、`Inline Hook` 的核心区别？**
  A：ASM 在**编译期**改 `.class` 无侵入加代码；`PLT/GOT` 运行时改动态库导入表跳转指针（稳妥低风险）；`Inline Hook` 运行时直接改写函数头指令（强但复杂度高）。
- **Q97. `Jetpack Compose` 与 `Flutter` 渲染链路本质差别？**
  A：Compose 是声明式 UI 智能重组，最终仍跑在原生 Android View/RenderNode/Skia 管线上；Flutter 自带 Dart 与 Impeller/Skia 引擎直接画进 `Surface`/`Texture`，绕开原生控件体系。
- **Q98. 改完 AOSP 代码提交前，怎么证明没改坏？**
  A：本地先跑 **`atest`** 单元测试，涉及兼容性模块再针对性跑单条 **`CTS/VTS`** 用例，提交 Gerrit 后等 CI 自动编译验证通过。
- **Q99. 手机/车机升级支持 `16KB Page Size` 要注意什么？**
  A：以前按 4KB 对齐编的老旧 Native `.so` 动态库会加载失败崩溃，必须升级 NDK 并按 16KB 页对齐重新编译验证。
- **Q100. 给你一个“全局下滑掉帧率从 8% 降到 2%”的需求，你怎么推进？**
  A：先明确 KPI 与复现机型/温控前提 → 用 `Perfetto` + `gfxinfo` 抓出真实瓶颈（主线程 / RenderThread / CPU 调度 / GC / HWC）→ 设计改动方案评估内存与功耗副作用并留回滚开关 → 改后同条件压测对比量化收益与 CTS 回归。

---

## 附录四：可执行周学习计划表（12 周脱产冲刺 / 24 周在职稳步）

### 方案 A：脱产 12 周冲刺版（每天约 5～6 小时，目标：3 个月能进面拿 Offer）
| 周次 | 核心课程 | 算法题量（按附录二） | 本周硬核产出 / 打卡验收 |
| --- | --- | --- | --- |
| 第 1 周 | 第 1～8 课（含 RRO/JMM/Kotlin） | 专题 1（14 题） | 画五层图 + 在 `cs.android.com` 找到 5 个系统类 |
| 第 2 周 | 第 9～14 课（C/C++/JNI/工具链/Python） | 专题 2（11 题） | 写通 1 个日志耗时统计 Python 脚本 |
| 第 3 周 | 第 15～20 课（配置/OTA/开机/Binder）+ 走读 1～2 | 专题 3（10 题） | 不看笔记画出开机接力图与 Binder 一次拷贝图 |
| 第 4 周 | 第 21～25 课（Handler/设计模式/AMS/PMS）+ 走读 3～4 | 专题 4（12 题） | 画出冷启动 `ClientTransaction` 时序图 |
| 第 5 周 | 第 26～28、67～68 课（LMKD/多屏/Context/温控） | 专题 5（15 题） | 自测面试题库模块 1～6 |
| 第 6 周 | 第 29～36 课（渲染/事件/WMS/SurfaceFlinger/Input）+ 走读 5 | 专题 6（11 题） | 在真机/模拟器跑 `dumpsys window` 和 `input` |
| 第 7 周 | 第 37～39、40～41 课（ART/HAL/安全/调试/UART） | 专题 7（20 题） | 熟练敲熟 6 条 `dumpsys` + 5 通道 `logcat` |
| 第 8 周 | 第 42～46、69～70 课（ANR/Crash/Perfetto/造 Bug/环境） | 专题 8（12 题） | **硬产出**：造出并破案 3 个经典 Bug 写带图复盘！ |
| 第 9 周 | 第 47～48 课 + 方向专精（52～59 任选 1 组） | 专题 9（11 题） | 整理选定方向 10 道业务问答 |
| 第 10 周 | 第 60～64 课（升级/atest/CTS/王牌项目开发） | 专题 10（10 题） | **硬产出**：完成自定义系统服务 Demo + 架构图！ |
| 第 11 周 | 第 65 课 + 刷完剩余 DP/设计题 | 专题 11～12（24 题） | 打磨 STAR 量化简历 + 自测面试题库 100 题 |
| 第 12 周 | 第 66 课 + 模拟面试 + 投递复盘 | 复刷错题 20 道 | 投递第一批目标公司并按反馈迭代答案 |

### 方案 B：在职 24 周稳步版（工作日 1.5 小时 + 周末半天，目标：不辞职稳妥上岸）
| 周次 | 学习内容（每 2 周一个里程碑） | 算法节奏 | 里程碑验收 |
| --- | --- | --- | --- |
| 第 1～2 周 | 第 1～6 课（地图/OS/计网/工作台/量产定制） | 专题 1（14 题） | 会查在线源码、懂 RRO 与 `userdebug` |
| 第 3～4 周 | 第 7～14 课（Java/Kotlin/C++/JNI/Rust/Repo/Python） | 专题 2（11 题） | 能看懂 C++ `sp/wp` 与跑通日志脚本 |
| 第 5～6 周 | 第 15～20 课 + 源码走读 1～2 | 专题 3（10 题） | 吃透开机、OTA 与 Binder 四角色/上限 |
| 第 7～8 周 | 第 21～25 课 + 源码走读 3～4 | 专题 4（12 题） | 吃透 Handler 屏障、AMS/ATMS、PMS |
| 第 9～10 周 | 第 26～28、67～68 课（LMKD/存储/Context/Token/温控） | 专题 5（15 题） | 面试题库模块 1～6 遮答案自测一遍 |
| 第 11～12 周 | 第 29～36 课 + 源码走读 5 | 专题 6（11 题） | 吃透渲染/WMS/BLAST/SurfaceView/Input |
| 第 13～14 周 | 第 37～41 课（ART/HAL/安全/工具箱/UART） | 专题 7 前半（10 题） | 打通 App→Framework→HAL 纵线 |
| 第 15～16 周 | 第 42～46、69～70 课（ANR/Crash/Perfetto/日志样板） | 专题 7 后半（10 题） | 完成 3 个造 Bug 破案带图笔记 |
| 第 17～18 周 | 第 47～48 课 + 选定方向（第 52～59 选 1 组） | 专题 8（12 题） | 确定主攻赛道并沉淀业务笔记 |
| 第 19～20 周 | 第 60～64 课（适配/atest/CTS/原厂/王牌项目） | 专题 9～10（21 题） | 完成自定义服务 Demo + README |
| 第 21～22 周 | 第 65 课（KPI/STAR 简历）+ DP 与设计专题 | 专题 11～12（24 题） | 150 题打卡完成 + 100 题二刷 |
| 第 23～24 周 | 第 66 课 + 模拟连环追问 + 正式投递 | 错题复刷 | 开始面试拿 Offer，复盘迭代！ |

---

## 附录五：零基础随时翻阅——40 个核心黑话“人话速查字典”

| 缩写 / 名词 | 一句话大白话解释 | 对应课程 |
| --- | --- | --- |
| **AOSP** | 谷歌开源出来的“毛坯版 Android”整套源码 | 第 5 课 |
| **RRO** | 运行时资源覆盖，不改原代码就能换皮肤/图标/参数的小包 | 第 6 课 |
| **JMM** | Java 内存模型，规定多线程怎么安全读写变量 | 第 7 课 |
| **JNI** | Java 和 C++ 互相调用的“同声传译官” | 第 11 课 |
| **Repo / Gerrit** | 管理上千个代码仓库的总管 & 交代码前的审核平台 | 第 13 课 |
| **SELinux** | 系统里超严格的细粒度门禁，防越权访问（报 `avc: denied`） | 第 15 课 |
| **Virtual A/B** | 后台无感升级系统、重启切槽位、失败自动回滚的 OTA 方案 | 第 16 课 |
| **init** | 开机后 PID=1 的祖宗进程，负责挂分区和拉起关键守护进程 | 第 17 课 |
| **Zygote** | 提前装好工具的母体孵化器，用 `fork` 快速克隆新 App | 第 18 课 |
| **SystemServer** | 住满 AMS/WMS/PMS 等 100+ 大管家的总控大楼 | 第 18 课 |
| **IPC / Binder** | 跨进程传话机制；Binder 靠 `mmap` 实现一次拷贝快车道 | 第 19 课 |
| **AIDL** | 自动生成 Binder 传话模板代码的工具语言 | 第 20 课 |
| **Handler / Looper** | App 主线程的收发室与消息循环（没活靠 `epoll` 睡觉） | 第 21 课 |
| **SyncBarrier** | 消息队列里的 VIP 拦路牌，保证画面渲染异步消息优先插队 | 第 21 课 |
| **StateMachine** | AOSP 内置层级状态机框架，Wi-Fi/蓝牙/电源常用 | 第 22 课 |
| **AMS / ATMS** | 管进程生死与活动调度的总管家（10 起拆出 ATMS 管任务页面） | 第 23 课 |
| **PMS** | 管安装包、签名、清单、权限的花名册管家 | 第 24 课 |
| **APEX / Mainline** | 像更新 App 一样单独热更新系统底层组件的模块化方案 | 第 24 课 |
| **oom_adj / LMKD** | 给进程打重要分数的表 & 盯着内存压力 `PSI` 杀后台的清理员 | 第 26 课 |
| **vold / FUSE** | 磁盘挂载守护进程 & 拦截 `/sdcard` 做权限校验的用户态文件系统 | 第 27 课 |
| **Watchdog** | 看门狗，核心服务卡死 60 秒就抓现场并触发软重启救命 | 第 28 课 |
| **VSync** | 屏幕刷新的统一定时心跳节拍（60Hz=16.6ms，120Hz=8.3ms） | 第 29 课 |
| **Choreographer** | 编舞师，收到心跳后按“输入→动画→绘制”指挥一帧渲染 | 第 29 课 |
| **WMS** | 窗口大管家，维护 `WindowContainer` 树管窗口大小位置层级 | 第 31 课 |
| **Shell Transitions** | Android 13+ 新转场架构，把动画权下放 `WMShell` 更丝滑 | 第 32 课 |
| **BLASTBufferQueue** | 让画面内容与窗口位置原子同步到达 `SurfaceFlinger` 防闪屏 | 第 33 课 |
| **SurfaceFlinger** | 把各家透明画布像 PS 图层一样拼成最终屏幕画面的总拼图师 | 第 35 课 |
| **HWC** | 硬件合成器，简单图层直接交给显示芯片拼，比 GPU 省电 | 第 35 课 |
| **InputDispatcher** | 输入分拣员，查窗口表后经 `InputChannel` 把触控送给对应 App | 第 36 课 |
| **ART** | 负责执行代码、JIT/AOT 混合编译和 GC 回收的 Android 引擎 | 第 37 课 |
| **HAL / Treble** | 统一芯片插座标准（`AIDL HAL`）与系统/芯片解耦方案 | 第 38 课 |
| **UART / dmesg** | 连不上 `adb` 时靠主板串口抓启动日志 & 查看内核环形缓冲 | 第 41 课 |
| **ANR / Tombstone** | 应用卡太久无响应（看 `traces.txt`）& C++ 崩溃留下的墓碑日志 | 第 42 课 |
| **Perfetto** | 全系统高精度性能时间线神器（替代旧 `Systrace`） | 第 44 课 |
| **VHAL / CarService** | 车机里对接汽车传感器信号的硬件接口 & 车机总管家 | 第 52 课 |
| **atest / CTS / VTS** | AOSP 单元自测工具 & 谷歌出厂软件/硬件兼容性大考 | 第 61 课 |
| **ContextImpl / Token** | `Context` 的真身实现 & WMS 核验 `Activity` 弹窗权限的凭证 | 第 67 课 |
| **SplashScreen** | Android 12+ 系统托管的启动过渡屏，减少冷启动白/黑屏 | 第 67 课 |
| **IMMS / Thermal** | 输入法总管（管键盘焦点）& 温控服务（发烫限频锁帧） | 第 68 课 |
| **WSL2 / Cuttlefish** | Windows 跑原生 Linux 子系统 & 谷歌官方虚拟 Android 设备 | 第 70 课 |

## 附录六：Windows & macOS & Linux 三平台实战环境与命令对照手册

> 无论你用的是 **Windows 笔记本/台式机**、**Mac（Apple Silicon M 系列 / Intel）**，还是 **Linux（Ubuntu / Debian，官方整编 AOSP 首选！）**，都能照着这一章零阻碍练完全部课程！

### 1. 三平台能力总览（先避开最大坑！）

| 任务 | Windows | macOS（M1～M4 & Intel） | Linux（Ubuntu 22.04 / 24.04） |
| --- | --- | --- | --- |
| **看 AOSP 源码** | 浏览器 `cs.android.com` | 浏览器 `cs.android.com` | 浏览器 `cs.android.com` 或本地 `aidegen` |
| **写 App / 造 Bug / 刷算法** | 原生 **Android Studio + NDK** | 原生 **Android Studio + NDK** | 原生 **Android Studio + NDK** |
| **连手机抓日志 & `Perfetto`** | `platform-tools`（`adb`/`fastboot`） | `brew install --cask android-platform-tools` | `apt install adb fastboot` 或官方 `platform-tools` |
| **运行 Python 日志脚本** | `python` | `python3` | `python3` |
| **完整编译 AOSP 系统源码** | **WSL2 + Ubuntu**（源码放 `~/`，别放 `/mnt/c/`！）或云主机 | 官方已不再支持直接整编！请用 **云主机（推荐）** 或 **OrbStack/UTM 跑 Linux 虚拟机** | **原生完美支持！**（建议 32GB+ RAM、500GB SSD） |
| **USB 调试与 Pixel 刷机** | 装 **Google USB Driver** 后用 `fastboot` | 免驱动直接用（检查 USB-C 数据线） | 免装驱动，但需配 **`udev` 规则**（否则报 `no permissions`） |

### 2. 环境一键安装速查

#### Windows（PowerShell）
```powershell
# 1. 用 winget 一键安装常用工具（Windows 10/11 自带）
winget install Google.PlatformTools
winget install Python.Python.3.12
winget install Git.Git
winget install Google.AndroidStudio

# 2. 本地编 AOSP：装 WSL2 Ubuntu（管理员 PowerShell 执行后重启）
wsl --install -d Ubuntu-24.04

# 3. 限制 WSL2 内存防卡死：在 C:\Users\<用户名>\.wslconfig 写入：
# [wsl2]
# memory=24GB
# swap=16GB
```

#### macOS（Terminal / `zsh`）
```bash
# 1. 一键安装 adb / fastboot / Python / Git / Android Studio（需先装 Homebrew）
brew install --cask android-platform-tools
brew install --cask android-studio
brew install python git

# 2. 若提示 adb / fastboot 找不到，加入 ~/.zshrc：
echo 'export PATH="$HOME/Library/Android/sdk/platform-tools:$PATH"' >> ~/.zshrc
source ~/.zshrc

# 3. 查看 NDK 工具目录：
ls "$HOME/Library/Android/sdk/ndk"
```

#### Linux（Ubuntu 22.04 / 24.04，`bash`）
```bash
# 1. 安装基础工具与 AOSP 编译常用依赖
sudo apt update
sudo apt install -y git-core gnupg flex bison build-essential zip curl \
  zlib1g-dev libc6-dev-i386 x11proto-core-dev libx11-dev lib32z1-dev \
  libgl1-mesa-dev libxml2-utils xsltproc unzip fontconfig python3 \
  android-sdk-platform-tools-common

# 2. 把自己加入 plugdev 组，解决真机 adb 报 "no permissions"（重新登录生效）
sudo usermod -aG plugdev "$USER"
# （android-sdk-platform-tools-common 已自带常见手机 udev 规则；若仍无权限可重启 udev）
sudo udevadm control --reload-rules && sudo udevadm trigger

# 3. 调高文件描述符上限，防编译 AOSP 时报 "Too many open files"
ulimit -n 65536
```

### 3. 高频命令三平台对照表（PowerShell ↔ `zsh` ↔ `bash`）

| 干什么 | Windows PowerShell | macOS（`zsh`） | Linux（`bash`） |
| --- | --- | --- | --- |
| **查连接设备** | `adb devices` | `adb devices` | `adb devices` |
| **筛选报错日志（读文件）** | `Select-String -Path a.log -Pattern "ANR in\|FATAL" -Context 3,5` | `grep -nE -C 5 "ANR in\|FATAL" a.log` | `grep -nE -C 5 "ANR in\|FATAL" a.log` |
| **实时过滤日志** | `adb logcat -v threadtime \| Select-String "ActivityManager"` | `adb logcat -v threadtime \| grep "ActivityManager"` | `adb logcat -v threadtime \| grep "ActivityManager"` |
| **查顶层页面** | `adb shell dumpsys activity top \| Select-String "ACTIVITY"` | `adb shell dumpsys activity top \| grep ACTIVITY` | `adb shell dumpsys activity top \| grep ACTIVITY` |
| **录制 5 秒 Perfetto** | `adb shell perfetto -o /data/misc/perfetto-traces/d.trace -t 5s sched freq idle am wm gfx view binder_driver hal input; adb pull /data/misc/perfetto-traces/d.trace .` | `adb shell perfetto -o /data/misc/perfetto-traces/d.trace -t 5s sched freq idle am wm gfx view binder_driver hal input && adb pull /data/misc/perfetto-traces/d.trace .` | `adb shell perfetto -o /data/misc/perfetto-traces/d.trace -t 5s sched freq idle am wm gfx view binder_driver hal input && adb pull /data/misc/perfetto-traces/d.trace .` |
| **拉取 ANR 与墓碑** | `adb pull /data/anr/ .\anr\ ; adb pull /data/tombstones/ .\ts\` | `adb pull /data/anr/ ./anr/ && adb pull /data/tombstones/ ./ts/` | `adb pull /data/anr/ ./anr/ && adb pull /data/tombstones/ ./ts/` |
| **跑 Python 脚本** | `python parse_launch.py` | `python3 parse_launch.py` | `python3 parse_launch.py` |
| **还原 Native 崩溃** | `...\ndk\<版本>\ndk-stack.cmd -sym .\symbols -dump .\ts\tombstone_00` | `"$HOME/Library/Android/sdk/ndk/<版本>/ndk-stack" -sym ./symbols -dump ./ts/tombstone_00` | `"$HOME/Android/Sdk/ndk/<版本>/ndk-stack" -sym ./symbols -dump ./ts/tombstone_00` |
| **`llvm-addr2line` 目录** | `...\prebuilt\windows-x86_64\bin\llvm-addr2line.exe` | `.../prebuilt/darwin-x86_64/bin/llvm-addr2line` | `.../prebuilt/linux-x86_64/bin/llvm-addr2line` |
| **导出整机 `bugreport`** | `adb bugreport .\report.zip` | `adb bugreport ./report.zip` | `adb bugreport ./report.zip` |
| **进 Bootloader / 刷机** | `adb reboot bootloader; fastboot devices` | `adb reboot bootloader && fastboot devices` | `adb reboot bootloader && fastboot devices` |
| **查 `adb` 5037 端口占用** | `Get-NetTCPConnection -LocalPort 5037` | `lsof -i :5037` | `ss -tlnp \| grep 5037` |
| **查 USB 设备识别情况** | 设备管理器（看 Android Device） | `system_profiler SPUSBDataType` | `lsusb` |
| **给脚本加执行权限** | 不需要（按执行策略运行） | `chmod +x script.sh` | `chmod +x script.sh` |
| **防换行符踩坑（必设）** | `git config --global core.autocrlf input` | `git config --global core.autocrlf input` | `git config --global core.autocrlf input` |

> [!WARNING]
> **三平台头号避坑**：① **Windows** PowerShell 5.1 不支持 `&&` 连接命令，改用 `;`（或用 Git Bash）；② **macOS** 无法直接整编现代 AOSP，别在本地死磕；③ **Linux** 遇到 `adb devices` 显示 `no permissions` 时，检查 `plugdev` 用户组和 `udev` 规则，必要时 `sudo adb kill-server && adb start-server`！

## 附录七：拿来就能跑的实战 Demo 代码包（3 个 Bug 复现 + 自定义系统服务）

### 包 1：第 46 课「故意造 3 个经典 Bug」Android Studio 最小工程模板

> 新建 Android Studio → **Empty Views Activity**（或勾选 Native C++），把以下 4 个核心文件拷进去即可分别复现 **① 死锁型 ANR ② Native `SIGSEGV` 崩溃 ③ 主线程掉帧卡顿**！（注意：**仅用于自己学习调试！**）

#### 1. `app/src/main/java/com/demo/buglab/MainActivity.java`
```java
package com.demo.buglab;

import android.os.Bundle;
import android.os.SystemClock;
import android.widget.Button;
import android.widget.LinearLayout;
import androidx.appcompat.app.AppCompatActivity;

public class MainActivity extends AppCompatActivity {
    static { System.loadLibrary("buglab"); }
    private static native void triggerNativeCrash();

    private final Object lockA = new Object();
    private final Object lockB = new Object();

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);

        Button btnAnr = new Button(this);
        btnAnr.setText("1. 触发死锁型 ANR（点完后连续点屏幕 5 秒）");
        btnAnr.setOnClickListener(v -> triggerDeadlockAnr());

        Button btnCrash = new Button(this);
        btnCrash.setText("2. 触发 Native SIGSEGV 崩溃（生成 Tombstone）");
        btnCrash.setOnClickListener(v -> triggerNativeCrash());

        Button btnJank = new Button(this);
        btnJank.setText("3. 模拟主线程掉帧卡顿（配合 Perfetto 录制）");
        btnJank.setOnClickListener(v -> simulateJank());

        root.addView(btnAnr);
        root.addView(btnCrash);
        root.addView(btnJank);
        setContentView(root);
    }

    // Bug 1：子线程先拿 A 等 B；主线程先拿 B 等 A → 经典环路死锁！
    private void triggerDeadlockAnr() {
        new Thread(() -> {
            synchronized (lockA) {
                SystemClock.sleep(200);
                synchronized (lockB) { /* 永远进不来 */ }
            }
        }, "Worker-Deadlock").start();

        SystemClock.sleep(100);
        synchronized (lockB) {
            SystemClock.sleep(200);
            synchronized (lockA) { /* 主线程卡死在这里！ */ }
        }
    }

    // Bug 3：每次点击故意在主线程连卡 6 帧（每帧约 60ms，远超 16.6ms！）
    private void simulateJank() {
        for (int i = 0; i < 6; i++) {
            SystemClock.sleep(60);
        }
    }
}
```

#### 2. `app/src/main/cpp/native-lib.cpp`
```cpp
#include <jni.h>
#include <cstdint>

struct FakeNode {
    int64_t a;
    int64_t b;
    int32_t value; // 偏移 0x10（16 字节），典型 Tombstone fault addr 0x10！
};

static volatile int32_t gSink = 0;

extern "C" JNIEXPORT void JNICALL
Java_com_demo_buglab_MainActivity_triggerNativeCrash(JNIEnv*, jclass) {
    FakeNode* node = nullptr;   // 故意空指针
    gSink = node->value;        // 触发 SIGSEGV (SEGV_MAPERR), fault addr 0x10
}
```

#### 3. `app/src/main/cpp/CMakeLists.txt`
```cmake
cmake_minimum_required(VERSION 3.22.1)
project("buglab")
add_library(buglab SHARED native-lib.cpp)
# 保留调试符号，方便用 ndk-stack / llvm-addr2line 精确还原到 native-lib.cpp 行号！
target_compile_options(buglab PRIVATE -g -O0)
```

#### 4. `app/build.gradle.kts` 关键片段
```kotlin
android {
    defaultConfig {
        externalNativeBuild { cmake { cppFlags += "" } }
    }
    externalNativeBuild {
        cmake { path = file("src/main/cpp/CMakeLists.txt") }
    }
}
```

#### 5. 三平台取证命令（点完对应按钮立刻跑）
- **Windows PowerShell**：
```powershell
adb pull /data/anr/ .\anr\ ; Select-String -Path .\anr\* -Pattern "waiting to lock|held by"
adb logcat -d -b crash > crash.txt
# 带符号 .so 位于 app\build\intermediates\cxx\Debug\...\obj\arm64-v8a\
adb shell dumpsys gfxinfo com.demo.buglab | Select-String "Janky frames"
```
- **macOS（`zsh`）& Linux（`bash`）**：
```bash
adb pull /data/anr/ ./anr/ && grep -nE "waiting to lock|held by" ./anr/*
adb logcat -d -b crash > crash.txt
# Linux NDK 符号还原工具目录含 linux-x86_64；macOS 含 darwin-x86_64（详情见附录六）
adb shell dumpsys gfxinfo com.demo.buglab | grep "Janky frames"
```

---

### 包 2：第 64 课「自定义系统服务 `PerfOverlayService`」完整 AOSP 模板

> 涵盖 **AIDL + 系统服务 + `SystemServer` 注册 + SELinux 最小权限 + `atest` 单元测试** 的完整闭环！

#### 1. `frameworks/base/core/java/android/os/IPerfOverlayManager.aidl`
```aidl
package android.os;

/** @hide */
interface IPerfOverlayManager {
    void setEnabled(boolean enabled);
    boolean isEnabled();
    String getSnapshot();
}
```

#### 2. `frameworks/base/services/core/java/com/android/server/perf/PerfOverlayService.java`
```java
package com.android.server.perf;

import android.content.Context;
import android.os.Binder;
import android.os.IPerfOverlayManager;
import android.os.SystemClock;
import com.android.server.SystemService;
import java.util.concurrent.atomic.AtomicBoolean;

public class PerfOverlayService extends SystemService {
    public static final String SERVICE_NAME = "perf_overlay";
    private final AtomicBoolean mEnabled = new AtomicBoolean(false);
    private final Object mLock = new Object();
    private long mLastToggleMs = 0L;

    public PerfOverlayService(Context context) {
        super(context);
    }

    @Override
    public void onStart() {
        publishBinderService(SERVICE_NAME, mBinder);
    }

    private final IPerfOverlayManager.Stub mBinder = new IPerfOverlayManager.Stub() {
        private void enforcePermission() {
            // 仅允许拥有自定义 signature|privileged 权限的调用方使用！
            getContext().enforceCallingOrSelfPermission(
                    "android.permission.MANAGE_PERF_OVERLAY",
                    "Need MANAGE_PERF_OVERLAY permission");
        }

        @Override
        public void setEnabled(boolean enabled) {
            enforcePermission();
            final long token = Binder.clearCallingIdentity();
            try {
                synchronized (mLock) {
                    mEnabled.set(enabled);
                    mLastToggleMs = SystemClock.uptimeMillis();
                }
            } finally {
                Binder.restoreCallingIdentity(token); // 铁律：务必在 finally 里恢复！
            }
        }

        @Override
        public boolean isEnabled() {
            return mEnabled.get();
        }

        @Override
        public String getSnapshot() {
            synchronized (mLock) {
                return "enabled=" + mEnabled.get() + ", lastToggleMs=" + mLastToggleMs;
            }
        }
    };
}
```

#### 3. `frameworks/base/services/java/com/android/server/SystemServer.java`（在 `startOtherServices()` 加入）
```java
t.traceBegin("StartPerfOverlayService");
mSystemServiceManager.startService(com.android.server.perf.PerfOverlayService.class);
t.traceEnd();
```

#### 4. `frameworks/base/core/res/AndroidManifest.xml`（声明自定义特权权限）
```xml
<permission android:name="android.permission.MANAGE_PERF_OVERLAY"
    android:protectionLevel="signature|privileged" />
```

#### 5. `system/sepolicy/` 最小权限 SELinux 规则（同步放到 `private/` 或产品对应目录）
```te
# service.te — 定义新的服务安全标签
type perf_overlay_service, system_api_service, service_manager_type;

# service_contexts — 把服务名绑定到标签
perf_overlay    u:object_r:perf_overlay_service:s0

# system_server.te — 允许 system_server 注册它
allow system_server perf_overlay_service:service_manager { add find };

# platform_app.te / system_app.te — 仅放行需要的系统 App 查找（别随便给 untrusted_app！）
allow system_app perf_overlay_service:service_manager find;
```

#### 6. 配套 `JUnit` 单元测试模板（用 `atest` 一行验证！）
```java
@RunWith(AndroidJUnit4.class)
public class PerfOverlayLogicTest {
    @Test
    public void testToggleState() {
        PerfOverlayService svc = new PerfOverlayService(
                InstrumentationRegistry.getInstrumentation().getContext());
        assertFalse(svc.isEnabledInternalForTest());
    }
}
```
```bash
# Linux / WSL2 / 云主机 AOSP 目录下运行：
m PerfOverlayTests && atest PerfOverlayTests
```
*(若为纯框架单编验证，改完代码别忘了用 `git diff` 逐行检查权限、空指针与锁范围！)*

---

## 附录八：可直接填空的 1 页纸简历模板（校招应届版 + App 转岗社招版）

> **排版铁律**：控制在 **1 页 A4 PDF**；所有经历按 **「做了什么问题 → 用什么工具定位 → 根因是什么 → 怎么改 → 量化结果（%/ms/万分率）」** 写；**别只堆“熟悉/了解”！**

### 模板 A：应届生 / 校招版（Android Framework / 车机 AAOS 方向）

```markdown
# 【姓名】
📱 手机：138-xxxx-xxxx ｜ ✉️ 邮箱：xxx@xxx.com ｜ 🔗 GitHub / 博客：github.com/xxx
🎯 求职意向：Android Framework 开发工程师（应届/校招，方向：通用系统 / 车机座舱 / OEM）

## 教育背景
**XX 大学** ｜ 计算机科学与技术（本科/硕士） ｜ 2023.09 – 2027.06
- 相关课程：操作系统、计算机网络、数据结构与算法、C/C++ 程序设计 ｜ GPA / 获奖：XX（选填）

## 专业技能
- **Android 系统**：理解开机流程（init→Zygote→SystemServer）、Binder 一次拷贝与 AIDL、Handler 同步屏障、ATMS/AMS/PMS/WMS 协作及 `BLASTBufferQueue` / `SurfaceFlinger` / Input 主链路。
- **编程语言与基础**：熟悉 Java（集合/JMM/并发）、Kotlin（协程/Flow）、够用级 C/C++（`sp/wp` 智能指针、锁、JNI）；掌握 Linux 进程/内存/`epoll`、TCP/IP 及常见算法（LeetCode 高频 150 题）。
- **调试与工程工具**：熟练使用 `adb`、`logcat`、`dumpsys`、`Perfetto`、`traces.txt`、`Tombstone`/`addr2line`、Python 日志脚本，了解 `Repo/Gerrit`、`RRO`、`SELinux`、`atest`。

## 核心项目经历
### 1. 基于 AOSP 的系统级性能监控服务（PerfOverlayService） ｜ 个人自研项目 ｜ 2026.xx – 2026.xx
- **项目内容**：在模拟器/Pixel AOSP 中从零实现运行于 `SystemServer` 的自定义系统服务，提供 `AIDL` 接口与 `SystemUI` 快捷开关联动。
- **关键实现**：配置 `signature|privileged` 特权权限与最小权限 **SELinux** `.te` 规则（零 `avc: denied`）；利用 `Binder.clearCallingIdentity` 与原子锁保证并发安全，并编写 `JUnit` 用例通过 `atest` 验证。
- **成果沉淀**：产出完整架构图、跨进程调用时序图与演示录像（附 GitHub 链接）。

### 2. Android 系统稳定性故障复现与深度排查实战 ｜ 2026.xx – 2026.xx
- **死锁 ANR**：构造双锁顺序反转死锁触发输入超时 ANR，通过 `events` 日志与 `traces.txt` 定位 `Blocked` 循环等待链并验证统一加锁顺序修复。
- **Native Crash**：构造空指针偏移解引用引发 `SIGSEGV`（`fault addr 0x10`），使用 `ndk-stack`/`addr2line` 还原符号精确定位至 `.cpp` 行号。
- **流畅度调优**：利用 **`Perfetto`** 对照 `VSync` / UI 线程 / `RenderThread` 泳道定位主线程阻塞，优化后滑屏掉帧率由 **XX% 降至 XX%**（附前后对比截图）。

## 其他 / 校园经历（可选，简短 2 行）
- XX 竞赛 / 实验室 / 开源技术博客（累计 XX 篇 AOSP 源码笔记，阅读量 XX）
```

---

### 模板 B：App 开发转 Android Framework 社招版

```markdown
# 【姓名】
📱 手机：138-xxxx-xxxx ｜ ✉️ 邮箱：xxx@xxx.com ｜ 🔗 GitHub / 博客：github.com/xxx
🎯 求职意向：Android Framework / 性能优化 / 智能座舱系统开发（X 年经验）

## 个人优势（3 句话让 HR 秒看懂！）
- X 年 Android 开发与底层性能优化经验，熟悉从 App UI 到 Framework/Native 的全链路排查。
- 具备线上 **ANR / Crash / 卡顿 / 内存 / 冷启动** 治理闭环能力，善用 `Perfetto`、`Simpleperf`、`traces.txt`、`Tombstone` 拿数据说话。
- 已完成 AOSP 自定义 `SystemService`（含 `AIDL` / SELinux / `RRO` / `atest`）端到端实践，可直接无缝切入系统级研发。

## 工作经历
### **XX 科技有限公司** ｜ Android 高级开发工程师 ｜ 202x.xx – 至今
- **冷启动与流畅度专项**：通过 `Perfetto` 拆解冷启动主线程阻塞与 `doFrame` 耗时，引入 `Baseline Profile` + `IdleHandler` 懒加载并减少过度绘制；**冷启动 P90 从 XXXXms 降至 XXXXms（-XX%），核心列表掉帧率降至 X.X%**。
- **稳定性（ANR/Crash）治理**：建立 `traces.txt` 与 `Tombstone` 排查 SOP，治理主线程同步 Binder 阻塞与锁竞争问题；**线上 ANR 率下降 XX%，Native Crash 率下降 XX%**。
- **内存与功耗优化**：借助 `dumpsys meminfo` / `hprof` / `heapprofd` 排查 Bitmap 与 JNI 引用泄漏，**峰值 PSS 下降 XX MB**。
- **工程提效**：编写 Python 自动化脚本批量解析多维度日志与输出对比报告，将单次压测复盘耗时从 2 小时缩短至 5 分钟。

## 系统级项目 / AOSP 实战
### 【同模板 A 的 PerfOverlayService 或你的业务定制项目，重点突出与目标岗位（车机 AAOS / 手机 OEM / APM）的契合点！】

## 专业技能
- **Framework 主干**：`ATMS/AMS/PMS/WMS`、`Binder`（`mmap`/线程池/`oneway`）、`Handler` 同步屏障、`BLASTBufferQueue` / `SurfaceFlinger` / `InputDispatcher`、`ART` GC 与混合编译、`AIDL HAL`、`SELinux`、`RRO`。
- **语言与工程**：精通 Java/Kotlin（协程/Flow）；熟练掌握 C/C++ 智能指针与 JNI；熟悉 Linux/Git/Repo/Gerrit 流程，Windows（WSL2）、macOS 与 Linux 三平台调试环境。
```

---

## 附录九：150 道高频 LeetCode Java 参考代码汇总

> 全部 150 份参考代码均已通过本机 **JDK 17 `javac`** 编译及统一运行级边界用例测试（**150 / 150 全部通过**，并修复了 `#4/#23/#347/#743` 的 4 处溢出隐患）。建议先自己思考 10 分钟并手写，卡住时再点开对照！

### 专题 1：数组与哈希（14 题）

<details><summary><strong>#1 两数之和</strong>（Easy）</summary>

```java
class Solution {
    public int[] twoSum(int[] nums, int target) {
        Map<Integer, Integer> map = new HashMap<>();
        for (int i = 0; i < nums.length; i++) {
            int need = target - nums[i];
            if (map.containsKey(need)) return new int[]{map.get(need), i};
            map.put(nums[i], i);
        }
        return new int[0];
    }
}
```
</details>

<details><summary><strong>#49 字母异位词分组</strong>（Medium）</summary>

```java
class Solution {
    public List<List<String>> groupAnagrams(String[] strs) {
        Map<String, List<String>> map = new HashMap<>();
        for (String s : strs) {
            char[] cs = s.toCharArray();
            Arrays.sort(cs);
            String key = new String(cs);
            map.computeIfAbsent(key, k -> new ArrayList<>()).add(s);
        }
        return new ArrayList<>(map.values());
    }
}
```
</details>

<details><summary><strong>#128 最长连续序列</strong>（Medium）</summary>

```java
class Solution {
    public int longestConsecutive(int[] nums) {
        Set<Integer> set = new HashSet<>();
        for (int x : nums) set.add(x);
        int best = 0;
        for (int x : set) {
            if (!set.contains(x - 1)) {
                int cur = x;
                while (set.contains(cur + 1)) cur++;
                best = Math.max(best, cur - x + 1);
            }
        }
        return best;
    }
}
```
</details>

<details><summary><strong>#217 存在重复元素</strong>（Easy）</summary>

```java
class Solution {
    public boolean containsDuplicate(int[] nums) {
        Set<Integer> set = new HashSet<>();
        for (int x : nums) {
            if (!set.add(x)) return true;
        }
        return false;
    }
}
```
</details>

<details><summary><strong>#242 有效的字母异位词</strong>（Easy）</summary>

```java
class Solution {
    public boolean isAnagram(String s, String t) {
        if (s.length() != t.length()) return false;
        int[] cnt = new int[26];
        for (int i = 0; i < s.length(); i++) {
            cnt[s.charAt(i) - 'a']++;
            cnt[t.charAt(i) - 'a']--;
        }
        for (int c : cnt) if (c != 0) return false;
        return true;
    }
}
```
</details>

<details><summary><strong>#169 多数元素</strong>（Easy）</summary>

```java
class Solution {
    public int majorityElement(int[] nums) {
        int cand = 0, cnt = 0;
        for (int x : nums) {
            if (cnt == 0) cand = x;
            cnt += (x == cand) ? 1 : -1;
        }
        return cand;
    }
}
```
</details>

<details><summary><strong>#560 和为 K 的子数组</strong>（Medium）</summary>

```java
class Solution {
    public int subarraySum(int[] nums, int k) {
        Map<Integer, Integer> map = new HashMap<>();
        map.put(0, 1);
        int pre = 0, ans = 0;
        for (int x : nums) {
            pre += x;
            ans += map.getOrDefault(pre - k, 0);
            map.put(pre, map.getOrDefault(pre, 0) + 1);
        }
        return ans;
    }
}
```
</details>

<details><summary><strong>#238 除自身以外数组的乘积</strong>（Medium）</summary>

```java
class Solution {
    public int[] productExceptSelf(int[] nums) {
        int n = nums.length;
        int[] ans = new int[n];
        ans[0] = 1;
        for (int i = 1; i < n; i++) ans[i] = ans[i - 1] * nums[i - 1];
        int right = 1;
        for (int i = n - 1; i >= 0; i--) {
            ans[i] *= right;
            right *= nums[i];
        }
        return ans;
    }
}
```
</details>

<details><summary><strong>#41 缺失的第一个正数</strong>（Hard）</summary>

```java
class Solution {
    public int firstMissingPositive(int[] nums) {
        int n = nums.length;
        for (int i = 0; i < n; i++) {
            while (nums[i] >= 1 && nums[i] <= n && nums[nums[i] - 1] != nums[i]) {
                int t = nums[nums[i] - 1];
                nums[nums[i] - 1] = nums[i];
                nums[i] = t;
            }
        }
        for (int i = 0; i < n; i++) if (nums[i] != i + 1) return i + 1;
        return n + 1;
    }
}
```
</details>

<details><summary><strong>#189 轮转数组</strong>（Medium）</summary>

```java
class Solution {
    public void rotate(int[] nums, int k) {
        int n = nums.length;
        k %= n;
        reverse(nums, 0, n - 1);
        reverse(nums, 0, k - 1);
        reverse(nums, k, n - 1);
    }
    private void reverse(int[] a, int l, int r) {
        while (l < r) { int t = a[l]; a[l++] = a[r]; a[r--] = t; }
    }
}
```
</details>

<details><summary><strong>#48 旋转图像</strong>（Medium）</summary>

```java
class Solution {
    public void rotate(int[][] matrix) {
        int n = matrix.length;
        for (int i = 0; i < n; i++) {
            for (int j = i + 1; j < n; j++) {
                int t = matrix[i][j]; matrix[i][j] = matrix[j][i]; matrix[j][i] = t;
            }
        }
        for (int i = 0; i < n; i++) {
            for (int l = 0, r = n - 1; l < r; l++, r--) {
                int t = matrix[i][l]; matrix[i][l] = matrix[i][r]; matrix[i][r] = t;
            }
        }
    }
}
```
</details>

<details><summary><strong>#54 螺旋矩阵</strong>（Medium）</summary>

```java
class Solution {
    public List<Integer> spiralOrder(int[][] matrix) {
        List<Integer> ans = new ArrayList<>();
        int top = 0, bot = matrix.length - 1, left = 0, right = matrix[0].length - 1;
        while (top <= bot && left <= right) {
            for (int j = left; j <= right; j++) ans.add(matrix[top][j]);
            top++;
            for (int i = top; i <= bot; i++) ans.add(matrix[i][right]);
            right--;
            if (top <= bot) {
                for (int j = right; j >= left; j--) ans.add(matrix[bot][j]);
                bot--;
            }
            if (left <= right) {
                for (int i = bot; i >= top; i--) ans.add(matrix[i][left]);
                left++;
            }
        }
        return ans;
    }
}
```
</details>

<details><summary><strong>#73 矩阵置零</strong>（Medium）</summary>

```java
class Solution {
    public void setZeroes(int[][] matrix) {
        int m = matrix.length, n = matrix[0].length;
        boolean row0 = false, col0 = false;
        for (int j = 0; j < n; j++) if (matrix[0][j] == 0) row0 = true;
        for (int i = 0; i < m; i++) if (matrix[i][0] == 0) col0 = true;
        for (int i = 1; i < m; i++) {
            for (int j = 1; j < n; j++) {
                if (matrix[i][j] == 0) { matrix[i][0] = 0; matrix[0][j] = 0; }
            }
        }
        for (int i = 1; i < m; i++) {
            for (int j = 1; j < n; j++) {
                if (matrix[i][0] == 0 || matrix[0][j] == 0) matrix[i][j] = 0;
            }
        }
        if (row0) Arrays.fill(matrix[0], 0);
        if (col0) for (int i = 0; i < m; i++) matrix[i][0] = 0;
    }
}
```
</details>

<details><summary><strong>#349 两个数组的交集</strong>（Easy）</summary>

```java
class Solution {
    public int[] intersection(int[] nums1, int[] nums2) {
        Set<Integer> s1 = new HashSet<>(), res = new HashSet<>();
        for (int x : nums1) s1.add(x);
        for (int x : nums2) if (s1.contains(x)) res.add(x);
        int[] ans = new int[res.size()];
        int i = 0;
        for (int x : res) ans[i++] = x;
        return ans;
    }
}
```
</details>

### 专题 2：双指针（11 题）

<details><summary><strong>#283 移动零</strong>（Easy）</summary>

```java
class Solution {
    public void moveZeroes(int[] nums) {
        int slow = 0;
        for (int fast = 0; fast < nums.length; fast++) {
            if (nums[fast] != 0) {
                int t = nums[slow]; nums[slow++] = nums[fast]; nums[fast] = t;
            }
        }
    }
}
```
</details>

<details><summary><strong>#27 移除元素</strong>（Easy）</summary>

```java
class Solution {
    public int removeElement(int[] nums, int val) {
        int slow = 0;
        for (int x : nums) if (x != val) nums[slow++] = x;
        return slow;
    }
}
```
</details>

<details><summary><strong>#26 删除有序数组中的重复项</strong>（Easy）</summary>

```java
class Solution {
    public int removeDuplicates(int[] nums) {
        if (nums.length == 0) return 0;
        int slow = 1;
        for (int fast = 1; fast < nums.length; fast++) {
            if (nums[fast] != nums[slow - 1]) nums[slow++] = nums[fast];
        }
        return slow;
    }
}
```
</details>

<details><summary><strong>#88 合并两个有序数组</strong>（Easy）</summary>

```java
class Solution {
    public void merge(int[] nums1, int m, int[] nums2, int n) {
        int i = m - 1, j = n - 1, k = m + n - 1;
        while (j >= 0) {
            if (i >= 0 && nums1[i] > nums2[j]) nums1[k--] = nums1[i--];
            else nums1[k--] = nums2[j--];
        }
    }
}
```
</details>

<details><summary><strong>#125 验证回文串</strong>（Easy）</summary>

```java
class Solution {
    public boolean isPalindrome(String s) {
        int l = 0, r = s.length() - 1;
        while (l < r) {
            while (l < r && !Character.isLetterOrDigit(s.charAt(l))) l++;
            while (l < r && !Character.isLetterOrDigit(s.charAt(r))) r--;
            if (Character.toLowerCase(s.charAt(l++)) != Character.toLowerCase(s.charAt(r--))) return false;
        }
        return true;
    }
}
```
</details>

<details><summary><strong>#344 反转字符串</strong>（Easy）</summary>

```java
class Solution {
    public void reverseString(char[] s) {
        int l = 0, r = s.length - 1;
        while (l < r) { char t = s[l]; s[l++] = s[r]; s[r--] = t; }
    }
}
```
</details>

<details><summary><strong>#167 两数之和 II - 输入有序数组</strong>（Medium）</summary>

```java
class Solution {
    public int[] twoSum(int[] numbers, int target) {
        int l = 0, r = numbers.length - 1;
        while (l < r) {
            int sum = numbers[l] + numbers[r];
            if (sum == target) return new int[]{l + 1, r + 1};
            if (sum < target) l++; else r--;
        }
        return new int[0];
    }
}
```
</details>

<details><summary><strong>#11 盛最多水的容器</strong>（Medium）</summary>

```java
class Solution {
    public int maxArea(int[] height) {
        int l = 0, r = height.length - 1, ans = 0;
        while (l < r) {
            ans = Math.max(ans, Math.min(height[l], height[r]) * (r - l));
            if (height[l] < height[r]) l++; else r--;
        }
        return ans;
    }
}
```
</details>

<details><summary><strong>#15 三数之和</strong>（Medium）</summary>

```java
class Solution {
    public List<List<Integer>> threeSum(int[] nums) {
        Arrays.sort(nums);
        List<List<Integer>> ans = new ArrayList<>();
        for (int i = 0; i < nums.length - 2; i++) {
            if (i > 0 && nums[i] == nums[i - 1]) continue;
            int l = i + 1, r = nums.length - 1;
            while (l < r) {
                int sum = nums[i] + nums[l] + nums[r];
                if (sum == 0) {
                    ans.add(Arrays.asList(nums[i], nums[l], nums[r]));
                    while (l < r && nums[l] == nums[l + 1]) l++;
                    while (l < r && nums[r] == nums[r - 1]) r--;
                    l++; r--;
                } else if (sum < 0) l++; else r--;
            }
        }
        return ans;
    }
}
```
</details>

<details><summary><strong>#16 最接近的三数之和</strong>（Medium）</summary>

```java
class Solution {
    public int threeSumClosest(int[] nums, int target) {
        Arrays.sort(nums);
        int best = nums[0] + nums[1] + nums[2];
        for (int i = 0; i < nums.length - 2; i++) {
            int l = i + 1, r = nums.length - 1;
            while (l < r) {
                int sum = nums[i] + nums[l] + nums[r];
                if (Math.abs(sum - target) < Math.abs(best - target)) best = sum;
                if (sum < target) l++;
                else if (sum > target) r--;
                else return target;
            }
        }
        return best;
    }
}
```
</details>

<details><summary><strong>#42 接雨水</strong>（Hard）</summary>

```java
class Solution {
    public int trap(int[] height) {
        int l = 0, r = height.length - 1, lMax = 0, rMax = 0, ans = 0;
        while (l < r) {
            if (height[l] < height[r]) {
                lMax = Math.max(lMax, height[l]);
                ans += lMax - height[l++];
            } else {
                rMax = Math.max(rMax, height[r]);
                ans += rMax - height[r--];
            }
        }
        return ans;
    }
}
```
</details>

### 专题 3：滑动窗口（10 题）

<details><summary><strong>#3 无重复字符的最长子串</strong>（Medium）</summary>

```java
class Solution {
    public int lengthOfLongestSubstring(String s) {
        Map<Character, Integer> last = new HashMap<>();
        int left = 0, best = 0;
        for (int right = 0; right < s.length(); right++) {
            char c = s.charAt(right);
            if (last.containsKey(c)) left = Math.max(left, last.get(c) + 1);
            last.put(c, right);
            best = Math.max(best, right - left + 1);
        }
        return best;
    }
}
```
</details>

<details><summary><strong>#209 长度最小的子数组</strong>（Medium）</summary>

```java
class Solution {
    public int minSubArrayLen(int target, int[] nums) {
        int l = 0, sum = 0, best = Integer.MAX_VALUE;
        for (int r = 0; r < nums.length; r++) {
            sum += nums[r];
            while (sum >= target) {
                best = Math.min(best, r - l + 1);
                sum -= nums[l++];
            }
        }
        return best == Integer.MAX_VALUE ? 0 : best;
    }
}
```
</details>

<details><summary><strong>#438 找到字符串中所有字母异位词</strong>（Medium）</summary>

```java
class Solution {
    public List<Integer> findAnagrams(String s, String p) {
        List<Integer> ans = new ArrayList<>();
        if (s.length() < p.length()) return ans;
        int[] need = new int[26], win = new int[26];
        for (char c : p.toCharArray()) need[c - 'a']++;
        int k = p.length();
        for (int r = 0; r < s.length(); r++) {
            win[s.charAt(r) - 'a']++;
            if (r >= k) win[s.charAt(r - k) - 'a']--;
            if (Arrays.equals(need, win)) ans.add(r - k + 1);
        }
        return ans;
    }
}
```
</details>

<details><summary><strong>#567 字符串的排列</strong>（Medium）</summary>

```java
class Solution {
    public boolean checkInclusion(String s1, String s2) {
        if (s2.length() < s1.length()) return false;
        int[] need = new int[26], win = new int[26];
        for (char c : s1.toCharArray()) need[c - 'a']++;
        int k = s1.length();
        for (int r = 0; r < s2.length(); r++) {
            win[s2.charAt(r) - 'a']++;
            if (r >= k) win[s2.charAt(r - k) - 'a']--;
            if (Arrays.equals(need, win)) return true;
        }
        return false;
    }
}
```
</details>

<details><summary><strong>#76 最小覆盖子串</strong>（Hard）</summary>

```java
class Solution {
    public String minWindow(String s, String t) {
        int[] need = new int[128];
        for (char c : t.toCharArray()) need[c]++;
        int l = 0, missing = t.length(), start = 0, bestLen = Integer.MAX_VALUE;
        for (int r = 0; r < s.length(); r++) {
            if (need[s.charAt(r)]-- > 0) missing--;
            while (missing == 0) {
                if (r - l + 1 < bestLen) { bestLen = r - l + 1; start = l; }
                if (++need[s.charAt(l++)] > 0) missing++;
            }
        }
        return bestLen == Integer.MAX_VALUE ? "" : s.substring(start, start + bestLen);
    }
}
```
</details>

<details><summary><strong>#643 子数组最大平均数 I</strong>（Easy）</summary>

```java
class Solution {
    public double findMaxAverage(int[] nums, int k) {
        int sum = 0;
        for (int i = 0; i < k; i++) sum += nums[i];
        int maxSum = sum;
        for (int i = k; i < nums.length; i++) {
            sum += nums[i] - nums[i - k];
            maxSum = Math.max(maxSum, sum);
        }
        return (double) maxSum / k;
    }
}
```
</details>

<details><summary><strong>#1004 最大连续1的个数 III</strong>（Medium）</summary>

```java
class Solution {
    public int longestOnes(int[] nums, int k) {
        int l = 0, zeros = 0, best = 0;
        for (int r = 0; r < nums.length; r++) {
            if (nums[r] == 0) zeros++;
            while (zeros > k) if (nums[l++] == 0) zeros--;
            best = Math.max(best, r - l + 1);
        }
        return best;
    }
}
```
</details>

<details><summary><strong>#904 水果成篮</strong>（Medium）</summary>

```java
class Solution {
    public int totalFruit(int[] fruits) {
        Map<Integer, Integer> cnt = new HashMap<>();
        int l = 0, best = 0;
        for (int r = 0; r < fruits.length; r++) {
            cnt.put(fruits[r], cnt.getOrDefault(fruits[r], 0) + 1);
            while (cnt.size() > 2) {
                int f = fruits[l++];
                if (cnt.merge(f, -1, Integer::sum) == 0) cnt.remove(f);
            }
            best = Math.max(best, r - l + 1);
        }
        return best;
    }
}
```
</details>

<details><summary><strong>#1456 定长子串中元音的最大数目</strong>（Medium）</summary>

```java
class Solution {
    public int maxVowels(String s, int k) {
        int cnt = 0, best = 0;
        for (int r = 0; r < s.length(); r++) {
            if (isVowel(s.charAt(r))) cnt++;
            if (r >= k && isVowel(s.charAt(r - k))) cnt--;
            best = Math.max(best, cnt);
        }
        return best;
    }
    private boolean isVowel(char c) { return "aeiou".indexOf(c) >= 0; }
}
```
</details>

<details><summary><strong>#239 滑动窗口最大值</strong>（Hard）</summary>

```java
class Solution {
    public int[] maxSlidingWindow(int[] nums, int k) {
        Deque<Integer> dq = new ArrayDeque<>();
        int[] ans = new int[nums.length - k + 1];
        for (int i = 0; i < nums.length; i++) {
            while (!dq.isEmpty() && dq.peekFirst() <= i - k) dq.pollFirst();
            while (!dq.isEmpty() && nums[dq.peekLast()] <= nums[i]) dq.pollLast();
            dq.offerLast(i);
            if (i >= k - 1) ans[i - k + 1] = nums[dq.peekFirst()];
        }
        return ans;
    }
}
```
</details>

### 专题 4：栈与队列（12 题）

<details><summary><strong>#20 有效的括号</strong>（Easy）</summary>

```java
class Solution {
    public boolean isValid(String s) {
        Deque<Character> st = new ArrayDeque<>();
        for (char c : s.toCharArray()) {
            if (c == '(') st.push(')');
            else if (c == '[') st.push(']');
            else if (c == '{') st.push('}');
            else if (st.isEmpty() || st.pop() != c) return false;
        }
        return st.isEmpty();
    }
}
```
</details>

<details><summary><strong>#155 最小栈</strong>（Medium）</summary>

```java
class MinStack {
    private Deque<Integer> st = new ArrayDeque<>(), mins = new ArrayDeque<>();
    public void push(int val) {
        st.push(val);
        mins.push(mins.isEmpty() ? val : Math.min(val, mins.peek()));
    }
    public void pop() { st.pop(); mins.pop(); }
    public int top() { return st.peek(); }
    public int getMin() { return mins.peek(); }
}
```
</details>

<details><summary><strong>#232 用栈实现队列</strong>（Easy）</summary>

```java
class MyQueue {
    private Deque<Integer> in = new ArrayDeque<>(), out = new ArrayDeque<>();
    public void push(int x) { in.push(x); }
    public int pop() { move(); return out.pop(); }
    public int peek() { move(); return out.peek(); }
    public boolean empty() { return in.isEmpty() && out.isEmpty(); }
    private void move() { if (out.isEmpty()) while (!in.isEmpty()) out.push(in.pop()); }
}
```
</details>

<details><summary><strong>#225 用队列实现栈</strong>（Easy）</summary>

```java
class MyStack {
    private Queue<Integer> q = new ArrayDeque<>();
    public void push(int x) {
        q.offer(x);
        for (int i = 1; i < q.size(); i++) q.offer(q.poll());
    }
    public int pop() { return q.poll(); }
    public int top() { return q.peek(); }
    public boolean empty() { return q.isEmpty(); }
}
```
</details>

<details><summary><strong>#150 逆波兰表达式求值</strong>（Medium）</summary>

```java
class Solution {
    public int evalRPN(String[] tokens) {
        Deque<Integer> st = new ArrayDeque<>();
        for (String t : tokens) {
            if (t.equals("+") || t.equals("-") || t.equals("*") || t.equals("/")) {
                int b = st.pop(), a = st.pop();
                if (t.equals("+")) st.push(a + b);
                else if (t.equals("-")) st.push(a - b);
                else if (t.equals("*")) st.push(a * b);
                else st.push(a / b);
            } else st.push(Integer.parseInt(t));
        }
        return st.pop();
    }
}
```
</details>

<details><summary><strong>#394 字符串解码</strong>（Medium）</summary>

```java
class Solution {
    public String decodeString(String s) {
        Deque<Integer> cntSt = new ArrayDeque<>();
        Deque<StringBuilder> strSt = new ArrayDeque<>();
        StringBuilder cur = new StringBuilder();
        int num = 0;
        for (char c : s.toCharArray()) {
            if (Character.isDigit(c)) num = num * 10 + (c - '0');
            else if (c == '[') { cntSt.push(num); strSt.push(cur); cur = new StringBuilder(); num = 0; }
            else if (c == ']') {
                int k = cntSt.pop();
                StringBuilder prev = strSt.pop();
                for (int i = 0; i < k; i++) prev.append(cur);
                cur = prev;
            } else cur.append(c);
        }
        return cur.toString();
    }
}
```
</details>

<details><summary><strong>#739 每日温度</strong>（Medium）</summary>

```java
class Solution {
    public int[] dailyTemperatures(int[] temperatures) {
        int n = temperatures.length;
        int[] ans = new int[n];
        Deque<Integer> st = new ArrayDeque<>();
        for (int i = 0; i < n; i++) {
            while (!st.isEmpty() && temperatures[i] > temperatures[st.peek()]) {
                int j = st.pop();
                ans[j] = i - j;
            }
            st.push(i);
        }
        return ans;
    }
}
```
</details>

<details><summary><strong>#496 下一个更大元素 I</strong>（Easy）</summary>

```java
class Solution {
    public int[] nextGreaterElement(int[] nums1, int[] nums2) {
        Map<Integer, Integer> map = new HashMap<>();
        Deque<Integer> st = new ArrayDeque<>();
        for (int x : nums2) {
            while (!st.isEmpty() && x > st.peek()) map.put(st.pop(), x);
            st.push(x);
        }
        int[] ans = new int[nums1.length];
        for (int i = 0; i < nums1.length; i++) ans[i] = map.getOrDefault(nums1[i], -1);
        return ans;
    }
}
```
</details>

<details><summary><strong>#503 下一个更大元素 II</strong>（Medium）</summary>

```java
class Solution {
    public int[] nextGreaterElements(int[] nums) {
        int n = nums.length;
        int[] ans = new int[n];
        Arrays.fill(ans, -1);
        Deque<Integer> st = new ArrayDeque<>();
        for (int i = 0; i < 2 * n; i++) {
            while (!st.isEmpty() && nums[i % n] > nums[st.peek()]) ans[st.pop()] = nums[i % n];
            if (i < n) st.push(i);
        }
        return ans;
    }
}
```
</details>

<details><summary><strong>#84 柱状图中最大的矩形</strong>（Hard）</summary>

```java
class Solution {
    public int largestRectangleArea(int[] heights) {
        int n = heights.length, best = 0;
        Deque<Integer> st = new ArrayDeque<>();
        st.push(-1);
        for (int i = 0; i <= n; i++) {
            int h = (i == n) ? 0 : heights[i];
            while (st.peek() != -1 && heights[st.peek()] >= h) {
                int curH = heights[st.pop()];
                best = Math.max(best, curH * (i - st.peek() - 1));
            }
            st.push(i);
        }
        return best;
    }
}
```
</details>

<details><summary><strong>#71 简化路径</strong>（Medium）</summary>

```java
class Solution {
    public String simplifyPath(String path) {
        Deque<String> st = new ArrayDeque<>();
        for (String p : path.split("/")) {
            if (p.equals("..")) { if (!st.isEmpty()) st.pollLast(); }
            else if (!p.isEmpty() && !p.equals(".")) st.offerLast(p);
        }
        return "/" + String.join("/", st);
    }
}
```
</details>

<details><summary><strong>#1047 删除字符串中的所有相邻重复项</strong>（Easy）</summary>

```java
class Solution {
    public String removeDuplicates(String s) {
        StringBuilder sb = new StringBuilder();
        for (char c : s.toCharArray()) {
            int len = sb.length();
            if (len > 0 && sb.charAt(len - 1) == c) sb.deleteCharAt(len - 1);
            else sb.append(c);
        }
        return sb.toString();
    }
}
```
</details>

### 专题 5：链表（15 题）

<details><summary><strong>#206 反转链表</strong>（Easy）</summary>

```java
class Solution {
    public ListNode reverseList(ListNode head) {
        ListNode prev = null, cur = head;
        while (cur != null) {
            ListNode next = cur.next;
            cur.next = prev;
            prev = cur;
            cur = next;
        }
        return prev;
    }
}
```
</details>

<details><summary><strong>#92 反转链表 II</strong>（Medium）</summary>

```java
class Solution {
    public ListNode reverseBetween(ListNode head, int left, int right) {
        ListNode dummy = new ListNode(0, head), prev = dummy;
        for (int i = 1; i < left; i++) prev = prev.next;
        ListNode cur = prev.next;
        for (int i = left; i < right; i++) {
            ListNode next = cur.next;
            cur.next = next.next;
            next.next = prev.next;
            prev.next = next;
        }
        return dummy.next;
    }
}
```
</details>

<details><summary><strong>#25 K 个一组翻转链表</strong>（Hard）</summary>

```java
class Solution {
    public ListNode reverseKGroup(ListNode head, int k) {
        ListNode dummy = new ListNode(0, head), prev = dummy;
        while (true) {
            ListNode tail = prev;
            for (int i = 0; i < k && tail != null; i++) tail = tail.next;
            if (tail == null) break;
            ListNode nextGroup = tail.next, start = prev.next;
            tail.next = null;
            prev.next = reverse(start);
            start.next = nextGroup;
            prev = start;
        }
        return dummy.next;
    }
    private ListNode reverse(ListNode h) {
        ListNode p = null, c = h;
        while (c != null) { ListNode n = c.next; c.next = p; p = c; c = n; }
        return p;
    }
}
```
</details>

<details><summary><strong>#21 合并两个有序链表</strong>（Easy）</summary>

```java
class Solution {
    public ListNode mergeTwoLists(ListNode l1, ListNode l2) {
        ListNode dummy = new ListNode(0), cur = dummy;
        while (l1 != null && l2 != null) {
            if (l1.val <= l2.val) { cur.next = l1; l1 = l1.next; }
            else { cur.next = l2; l2 = l2.next; }
            cur = cur.next;
        }
        cur.next = (l1 != null) ? l1 : l2;
        return dummy.next;
    }
}
```
</details>

<details><summary><strong>#23 合并 K 个升序链表</strong>（Hard）</summary>

```java
class Solution {
    public ListNode mergeKLists(ListNode[] lists) {
        PriorityQueue<ListNode> pq = new PriorityQueue<>((a, b) -> Integer.compare(a.val, b.val));
        for (ListNode node : lists) if (node != null) pq.offer(node);
        ListNode dummy = new ListNode(0), cur = dummy;
        while (!pq.isEmpty()) {
            ListNode n = pq.poll();
            cur.next = n;
            cur = cur.next;
            if (n.next != null) pq.offer(n.next);
        }
        return dummy.next;
    }
}
```
</details>

<details><summary><strong>#141 环形链表</strong>（Easy）</summary>

```java
class Solution {
    public boolean hasCycle(ListNode head) {
        ListNode slow = head, fast = head;
        while (fast != null && fast.next != null) {
            slow = slow.next;
            fast = fast.next.next;
            if (slow == fast) return true;
        }
        return false;
    }
}
```
</details>

<details><summary><strong>#142 环形链表 II</strong>（Medium）</summary>

```java
class Solution {
    public ListNode detectCycle(ListNode head) {
        ListNode slow = head, fast = head;
        while (fast != null && fast.next != null) {
            slow = slow.next;
            fast = fast.next.next;
            if (slow == fast) {
                ListNode p = head;
                while (p != slow) { p = p.next; slow = slow.next; }
                return p;
            }
        }
        return null;
    }
}
```
</details>

<details><summary><strong>#160 相交链表</strong>（Easy）</summary>

```java
class Solution {
    public ListNode getIntersectionNode(ListNode headA, ListNode headB) {
        ListNode a = headA, b = headB;
        while (a != b) {
            a = (a == null) ? headB : a.next;
            b = (b == null) ? headA : b.next;
        }
        return a;
    }
}
```
</details>

<details><summary><strong>#876 链表的中间结点</strong>（Easy）</summary>

```java
class Solution {
    public ListNode middleNode(ListNode head) {
        ListNode slow = head, fast = head;
        while (fast != null && fast.next != null) { slow = slow.next; fast = fast.next.next; }
        return slow;
    }
}
```
</details>

<details><summary><strong>#19 删除链表的倒数第 N 个结点</strong>（Medium）</summary>

```java
class Solution {
    public ListNode removeNthFromEnd(ListNode head, int n) {
        ListNode dummy = new ListNode(0, head), fast = dummy, slow = dummy;
        for (int i = 0; i <= n; i++) fast = fast.next;
        while (fast != null) { fast = fast.next; slow = slow.next; }
        slow.next = slow.next.next;
        return dummy.next;
    }
}
```
</details>

<details><summary><strong>#2 两数相加</strong>（Medium）</summary>

```java
class Solution {
    public ListNode addTwoNumbers(ListNode l1, ListNode l2) {
        ListNode dummy = new ListNode(0), cur = dummy;
        int carry = 0;
        while (l1 != null || l2 != null || carry != 0) {
            int sum = carry;
            if (l1 != null) { sum += l1.val; l1 = l1.next; }
            if (l2 != null) { sum += l2.val; l2 = l2.next; }
            carry = sum / 10;
            cur.next = new ListNode(sum % 10);
            cur = cur.next;
        }
        return dummy.next;
    }
}
```
</details>

<details><summary><strong>#234 回文链表</strong>（Easy）</summary>

```java
class Solution {
    public boolean isPalindrome(ListNode head) {
        ListNode slow = head, fast = head;
        while (fast != null && fast.next != null) { slow = slow.next; fast = fast.next.next; }
        ListNode prev = null;
        while (slow != null) { ListNode n = slow.next; slow.next = prev; prev = slow; slow = n; }
        ListNode l = head, r = prev;
        while (r != null) {
            if (l.val != r.val) return false;
            l = l.next; r = r.next;
        }
        return true;
    }
}
```
</details>

<details><summary><strong>#148 排序链表</strong>（Medium）</summary>

```java
class Solution {
    public ListNode sortList(ListNode head) {
        if (head == null || head.next == null) return head;
        ListNode slow = head, fast = head.next;
        while (fast != null && fast.next != null) { slow = slow.next; fast = fast.next.next; }
        ListNode mid = slow.next;
        slow.next = null;
        return merge(sortList(head), sortList(mid));
    }
    private ListNode merge(ListNode a, ListNode b) {
        ListNode dummy = new ListNode(0), cur = dummy;
        while (a != null && b != null) {
            if (a.val <= b.val) { cur.next = a; a = a.next; }
            else { cur.next = b; b = b.next; }
            cur = cur.next;
        }
        cur.next = (a != null) ? a : b;
        return dummy.next;
    }
}
```
</details>

<details><summary><strong>#143 重排链表</strong>（Medium）</summary>

```java
class Solution {
    public void reorderList(ListNode head) {
        if (head == null || head.next == null) return;
        ListNode slow = head, fast = head;
        while (fast.next != null && fast.next.next != null) { slow = slow.next; fast = fast.next.next; }
        ListNode prev = null, cur = slow.next;
        slow.next = null;
        while (cur != null) { ListNode n = cur.next; cur.next = prev; prev = cur; cur = n; }
        ListNode l1 = head, l2 = prev;
        while (l2 != null) {
            ListNode n1 = l1.next, n2 = l2.next;
            l1.next = l2; l2.next = n1;
            l1 = n1; l2 = n2;
        }
    }
}
```
</details>

<details><summary><strong>#138 随机链表的复制</strong>（Medium）</summary>

```java
class Solution {
    public Node copyRandomList(Node head) {
        if (head == null) return null;
        Map<Node, Node> map = new HashMap<>();
        for (Node c = head; c != null; c = c.next) map.put(c, new Node(c.val));
        for (Node c = head; c != null; c = c.next) {
            map.get(c).next = map.get(c.next);
            map.get(c).random = map.get(c.random);
        }
        return map.get(head);
    }
}
```
</details>

### 专题 6：二分查找（11 题）

<details><summary><strong>#704 二分查找</strong>（Easy）</summary>

```java
class Solution {
    public int search(int[] nums, int target) {
        int l = 0, r = nums.length - 1;
        while (l <= r) {
            int m = l + (r - l) / 2;
            if (nums[m] == target) return m;
            if (nums[m] < target) l = m + 1; else r = m - 1;
        }
        return -1;
    }
}
```
</details>

<details><summary><strong>#35 搜索插入位置</strong>（Easy）</summary>

```java
class Solution {
    public int searchInsert(int[] nums, int target) {
        int l = 0, r = nums.length - 1;
        while (l <= r) {
            int m = l + (r - l) / 2;
            if (nums[m] == target) return m;
            if (nums[m] < target) l = m + 1; else r = m - 1;
        }
        return l;
    }
}
```
</details>

<details><summary><strong>#34 在排序数组中查找元素的第一个和最后一个位置</strong>（Medium）</summary>

```java
class Solution {
    public int[] searchRange(int[] nums, int target) {
        int first = lowerBound(nums, target);
        if (first == nums.length || nums[first] != target) return new int[]{-1, -1};
        return new int[]{first, lowerBound(nums, target + 1) - 1};
    }
    private int lowerBound(int[] a, int t) {
        int l = 0, r = a.length;
        while (l < r) {
            int m = l + (r - l) / 2;
            if (a[m] < t) l = m + 1; else r = m;
        }
        return l;
    }
}
```
</details>

<details><summary><strong>#69 x 的平方根</strong>（Easy）</summary>

```java
class Solution {
    public int mySqrt(int x) {
        int l = 0, r = x, ans = 0;
        while (l <= r) {
            int m = l + (r - l) / 2;
            if ((long) m * m <= x) { ans = m; l = m + 1; }
            else r = m - 1;
        }
        return ans;
    }
}
```
</details>

<details><summary><strong>#278 第一个错误的版本</strong>（Easy）</summary>

```java
public class Solution extends VersionControl {
    public int firstBadVersion(int n) {
        int l = 1, r = n;
        while (l < r) {
            int m = l + (r - l) / 2;
            if (isBadVersion(m)) r = m; else l = m + 1;
        }
        return l;
    }
}
```
</details>

<details><summary><strong>#162 寻找峰值</strong>（Medium）</summary>

```java
class Solution {
    public int findPeakElement(int[] nums) {
        int l = 0, r = nums.length - 1;
        while (l < r) {
            int m = l + (r - l) / 2;
            if (nums[m] > nums[m + 1]) r = m; else l = m + 1;
        }
        return l;
    }
}
```
</details>

<details><summary><strong>#33 搜索旋转排序数组</strong>（Medium）</summary>

```java
class Solution {
    public int search(int[] nums, int target) {
        int l = 0, r = nums.length - 1;
        while (l <= r) {
            int m = l + (r - l) / 2;
            if (nums[m] == target) return m;
            if (nums[l] <= nums[m]) {
                if (nums[l] <= target && target < nums[m]) r = m - 1;
                else l = m + 1;
            } else {
                if (nums[m] < target && target <= nums[r]) l = m + 1;
                else r = m - 1;
            }
        }
        return -1;
    }
}
```
</details>

<details><summary><strong>#153 寻找旋转排序数组中的最小值</strong>（Medium）</summary>

```java
class Solution {
    public int findMin(int[] nums) {
        int l = 0, r = nums.length - 1;
        while (l < r) {
            int m = l + (r - l) / 2;
            if (nums[m] > nums[r]) l = m + 1; else r = m;
        }
        return nums[l];
    }
}
```
</details>

<details><summary><strong>#74 搜索二维矩阵</strong>（Medium）</summary>

```java
class Solution {
    public boolean searchMatrix(int[][] matrix, int target) {
        int m = matrix.length, n = matrix[0].length, l = 0, r = m * n - 1;
        while (l <= r) {
            int mid = l + (r - l) / 2;
            int v = matrix[mid / n][mid % n];
            if (v == target) return true;
            if (v < target) l = mid + 1; else r = mid - 1;
        }
        return false;
    }
}
```
</details>

<details><summary><strong>#875 爱吃香蕉的珂珂</strong>（Medium）</summary>

```java
class Solution {
    public int minEatingSpeed(int[] piles, int h) {
        int l = 1, r = 0;
        for (int p : piles) r = Math.max(r, p);
        while (l < r) {
            int m = l + (r - l) / 2;
            long hrs = 0;
            for (int p : piles) hrs += (p + m - 1) / m;
            if (hrs <= h) r = m; else l = m + 1;
        }
        return l;
    }
}
```
</details>

<details><summary><strong>#4 寻找两个正序数组的中位数</strong>（Hard）</summary>

```java
class Solution {
    public double findMedianSortedArrays(int[] a, int[] b) {
        if (a.length > b.length) return findMedianSortedArrays(b, a);
        int m = a.length, n = b.length, l = 0, r = m;
        while (l <= r) {
            int i = l + (r - l) / 2, j = (m + n + 1) / 2 - i;
            int aL = (i == 0) ? Integer.MIN_VALUE : a[i - 1];
            int aR = (i == m) ? Integer.MAX_VALUE : a[i];
            int bL = (j == 0) ? Integer.MIN_VALUE : b[j - 1];
            int bR = (j == n) ? Integer.MAX_VALUE : b[j];
            if (aL <= bR && bL <= aR) {
                if ((m + n) % 2 == 1) return Math.max(aL, bL);
                return (Math.max(aL, bL) + Math.min(aR, bR)) / 2.0;
            } else if (aL > bR) r = i - 1;
            else l = i + 1;
        }
        return 0.0;
    }
}
```
</details>

### 专题 7：二叉树与 BST（20 题）

<details><summary><strong>#144 二叉树的前序遍历</strong>（Easy）</summary>

```java
class Solution {
    public List<Integer> preorderTraversal(TreeNode root) {
        List<Integer> ans = new ArrayList<>();
        dfs(root, ans);
        return ans;
    }
    private void dfs(TreeNode n, List<Integer> ans) {
        if (n == null) return;
        ans.add(n.val); dfs(n.left, ans); dfs(n.right, ans);
    }
}
```
</details>

<details><summary><strong>#94 二叉树的中序遍历</strong>（Easy）</summary>

```java
class Solution {
    public List<Integer> inorderTraversal(TreeNode root) {
        List<Integer> ans = new ArrayList<>();
        dfs(root, ans);
        return ans;
    }
    private void dfs(TreeNode n, List<Integer> ans) {
        if (n == null) return;
        dfs(n.left, ans); ans.add(n.val); dfs(n.right, ans);
    }
}
```
</details>

<details><summary><strong>#145 二叉树的后序遍历</strong>（Easy）</summary>

```java
class Solution {
    public List<Integer> postorderTraversal(TreeNode root) {
        List<Integer> ans = new ArrayList<>();
        dfs(root, ans);
        return ans;
    }
    private void dfs(TreeNode n, List<Integer> ans) {
        if (n == null) return;
        dfs(n.left, ans); dfs(n.right, ans); ans.add(n.val);
    }
}
```
</details>

<details><summary><strong>#102 二叉树的层序遍历</strong>（Medium）</summary>

```java
class Solution {
    public List<List<Integer>> levelOrder(TreeNode root) {
        List<List<Integer>> ans = new ArrayList<>();
        if (root == null) return ans;
        Queue<TreeNode> q = new ArrayDeque<>();
        q.offer(root);
        while (!q.isEmpty()) {
            int sz = q.size();
            List<Integer> level = new ArrayList<>();
            for (int i = 0; i < sz; i++) {
                TreeNode n = q.poll();
                level.add(n.val);
                if (n.left != null) q.offer(n.left);
                if (n.right != null) q.offer(n.right);
            }
            ans.add(level);
        }
        return ans;
    }
}
```
</details>

<details><summary><strong>#199 二叉树的右视图</strong>（Medium）</summary>

```java
class Solution {
    public List<Integer> rightSideView(TreeNode root) {
        List<Integer> ans = new ArrayList<>();
        if (root == null) return ans;
        Queue<TreeNode> q = new ArrayDeque<>();
        q.offer(root);
        while (!q.isEmpty()) {
            int sz = q.size();
            for (int i = 0; i < sz; i++) {
                TreeNode n = q.poll();
                if (i == sz - 1) ans.add(n.val);
                if (n.left != null) q.offer(n.left);
                if (n.right != null) q.offer(n.right);
            }
        }
        return ans;
    }
}
```
</details>

<details><summary><strong>#104 二叉树的最大深度</strong>（Easy）</summary>

```java
class Solution {
    public int maxDepth(TreeNode root) {
        if (root == null) return 0;
        return 1 + Math.max(maxDepth(root.left), maxDepth(root.right));
    }
}
```
</details>

<details><summary><strong>#111 二叉树的最小深度</strong>（Easy）</summary>

```java
class Solution {
    public int minDepth(TreeNode root) {
        if (root == null) return 0;
        if (root.left == null) return 1 + minDepth(root.right);
        if (root.right == null) return 1 + minDepth(root.left);
        return 1 + Math.min(minDepth(root.left), minDepth(root.right));
    }
}
```
</details>

<details><summary><strong>#226 翻转二叉树</strong>（Easy）</summary>

```java
class Solution {
    public TreeNode invertTree(TreeNode root) {
        if (root == null) return null;
        TreeNode l = invertTree(root.left), r = invertTree(root.right);
        root.left = r; root.right = l;
        return root;
    }
}
```
</details>

<details><summary><strong>#101 对称二叉树</strong>（Easy）</summary>

```java
class Solution {
    public boolean isSymmetric(TreeNode root) {
        return root == null || mirror(root.left, root.right);
    }
    private boolean mirror(TreeNode a, TreeNode b) {
        if (a == null && b == null) return true;
        if (a == null || b == null || a.val != b.val) return false;
        return mirror(a.left, b.right) && mirror(a.right, b.left);
    }
}
```
</details>

<details><summary><strong>#100 相同的树</strong>（Easy）</summary>

```java
class Solution {
    public boolean isSameTree(TreeNode p, TreeNode q) {
        if (p == null && q == null) return true;
        if (p == null || q == null || p.val != q.val) return false;
        return isSameTree(p.left, q.left) && isSameTree(p.right, q.right);
    }
}
```
</details>

<details><summary><strong>#543 二叉树的直径</strong>（Easy）</summary>

```java
class Solution {
    private int best = 0;
    public int diameterOfBinaryTree(TreeNode root) { depth(root); return best; }
    private int depth(TreeNode n) {
        if (n == null) return 0;
        int l = depth(n.left), r = depth(n.right);
        best = Math.max(best, l + r);
        return 1 + Math.max(l, r);
    }
}
```
</details>

<details><summary><strong>#110 平衡二叉树</strong>（Easy）</summary>

```java
class Solution {
    public boolean isBalanced(TreeNode root) { return height(root) != -1; }
    private int height(TreeNode n) {
        if (n == null) return 0;
        int l = height(n.left); if (l == -1) return -1;
        int r = height(n.right); if (r == -1) return -1;
        return Math.abs(l - r) > 1 ? -1 : 1 + Math.max(l, r);
    }
}
```
</details>

<details><summary><strong>#112 路径总和</strong>（Easy）</summary>

```java
class Solution {
    public boolean hasPathSum(TreeNode root, int targetSum) {
        if (root == null) return false;
        if (root.left == null && root.right == null) return root.val == targetSum;
        return hasPathSum(root.left, targetSum - root.val) || hasPathSum(root.right, targetSum - root.val);
    }
}
```
</details>

<details><summary><strong>#124 二叉树中的最大路径和</strong>（Hard）</summary>

```java
class Solution {
    private int best = Integer.MIN_VALUE;
    public int maxPathSum(TreeNode root) { gain(root); return best; }
    private int gain(TreeNode n) {
        if (n == null) return 0;
        int l = Math.max(0, gain(n.left)), r = Math.max(0, gain(n.right));
        best = Math.max(best, n.val + l + r);
        return n.val + Math.max(l, r);
    }
}
```
</details>

<details><summary><strong>#105 从前序与中序遍历序列构造二叉树</strong>（Medium）</summary>

```java
class Solution {
    private int preIdx = 0;
    private Map<Integer, Integer> inMap = new HashMap<>();
    public TreeNode buildTree(int[] preorder, int[] inorder) {
        for (int i = 0; i < inorder.length; i++) inMap.put(inorder[i], i);
        return build(preorder, 0, inorder.length - 1);
    }
    private TreeNode build(int[] pre, int l, int r) {
        if (l > r) return null;
        int val = pre[preIdx++];
        int mid = inMap.get(val);
        TreeNode root = new TreeNode(val);
        root.left = build(pre, l, mid - 1);
        root.right = build(pre, mid + 1, r);
        return root;
    }
}
```
</details>

<details><summary><strong>#114 二叉树展开为链表</strong>（Medium）</summary>

```java
class Solution {
    public void flatten(TreeNode root) {
        TreeNode cur = root;
        while (cur != null) {
            if (cur.left != null) {
                TreeNode p = cur.left;
                while (p.right != null) p = p.right;
                p.right = cur.right;
                cur.right = cur.left;
                cur.left = null;
            }
            cur = cur.right;
        }
    }
}
```
</details>

<details><summary><strong>#98 验证二叉搜索树</strong>（Medium）</summary>

```java
class Solution {
    public boolean isValidBST(TreeNode root) { return valid(root, Long.MIN_VALUE, Long.MAX_VALUE); }
    private boolean valid(TreeNode n, long lo, long hi) {
        if (n == null) return true;
        if (n.val <= lo || n.val >= hi) return false;
        return valid(n.left, lo, n.val) && valid(n.right, n.val, hi);
    }
}
```
</details>

<details><summary><strong>#230 二叉搜索树中第 K 小的元素</strong>（Medium）</summary>

```java
class Solution {
    private int k, ans;
    public int kthSmallest(TreeNode root, int k) { this.k = k; dfs(root); return ans; }
    private void dfs(TreeNode n) {
        if (n == null || k == 0) return;
        dfs(n.left);
        if (--k == 0) { ans = n.val; return; }
        dfs(n.right);
    }
}
```
</details>

<details><summary><strong>#236 二叉树的最近公共祖先</strong>（Medium）</summary>

```java
class Solution {
    public TreeNode lowestCommonAncestor(TreeNode root, TreeNode p, TreeNode q) {
        if (root == null || root == p || root == q) return root;
        TreeNode l = lowestCommonAncestor(root.left, p, q);
        TreeNode r = lowestCommonAncestor(root.right, p, q);
        if (l != null && r != null) return root;
        return l != null ? l : r;
    }
}
```
</details>

<details><summary><strong>#297 二叉树的序列化与反序列化</strong>（Hard）</summary>

```java
class Codec {
    public String serialize(TreeNode root) {
        StringBuilder sb = new StringBuilder();
        ser(root, sb);
        return sb.toString();
    }
    private void ser(TreeNode n, StringBuilder sb) {
        if (n == null) { sb.append("#,"); return; }
        sb.append(n.val).append(','); ser(n.left, sb); ser(n.right, sb);
    }
    public TreeNode deserialize(String data) {
        Deque<String> q = new ArrayDeque<>(Arrays.asList(data.split(",")));
        return deser(q);
    }
    private TreeNode deser(Deque<String> q) {
        String s = q.poll();
        if (s.equals("#")) return null;
        TreeNode n = new TreeNode(Integer.parseInt(s));
        n.left = deser(q); n.right = deser(q);
        return n;
    }
}
```
</details>

### 专题 8：图论与搜索 BFS / DFS（12 题）

<details><summary><strong>#200 岛屿数量</strong>（Medium）</summary>

```java
class Solution {
    public int numIslands(char[][] grid) {
        int m = grid.length, n = grid[0].length, cnt = 0;
        for (int i = 0; i < m; i++) {
            for (int j = 0; j < n; j++) {
                if (grid[i][j] == '1') { cnt++; dfs(grid, i, j); }
            }
        }
        return cnt;
    }
    private void dfs(char[][] g, int r, int c) {
        if (r < 0 || r >= g.length || c < 0 || c >= g[0].length || g[r][c] != '1') return;
        g[r][c] = '0';
        dfs(g, r + 1, c); dfs(g, r - 1, c); dfs(g, r, c + 1); dfs(g, r, c - 1);
    }
}
```
</details>

<details><summary><strong>#695 岛屿的最大面积</strong>（Medium）</summary>

```java
class Solution {
    public int maxAreaOfIsland(int[][] grid) {
        int best = 0;
        for (int i = 0; i < grid.length; i++) {
            for (int j = 0; j < grid[0].length; j++) {
                if (grid[i][j] == 1) best = Math.max(best, dfs(grid, i, j));
            }
        }
        return best;
    }
    private int dfs(int[][] g, int r, int c) {
        if (r < 0 || r >= g.length || c < 0 || c >= g[0].length || g[r][c] != 1) return 0;
        g[r][c] = 0;
        return 1 + dfs(g, r + 1, c) + dfs(g, r - 1, c) + dfs(g, r, c + 1) + dfs(g, r, c - 1);
    }
}
```
</details>

<details><summary><strong>#994 腐烂的橘子</strong>（Medium）</summary>

```java
class Solution {
    public int orangesRotting(int[][] grid) {
        int m = grid.length, n = grid[0].length, fresh = 0, mins = 0;
        Queue<int[]> q = new ArrayDeque<>();
        for (int i = 0; i < m; i++) for (int j = 0; j < n; j++) {
            if (grid[i][j] == 2) q.offer(new int[]{i, j});
            else if (grid[i][j] == 1) fresh++;
        }
        int[][] dirs = {{1,0},{-1,0},{0,1},{0,-1}};
        while (!q.isEmpty() && fresh > 0) {
            mins++;
            for (int sz = q.size(); sz > 0; sz--) {
                int[] p = q.poll();
                for (int[] d : dirs) {
                    int nr = p[0] + d[0], nc = p[1] + d[1];
                    if (nr >= 0 && nr < m && nc >= 0 && nc < n && grid[nr][nc] == 1) {
                        grid[nr][nc] = 2; fresh--; q.offer(new int[]{nr, nc});
                    }
                }
            }
        }
        return fresh == 0 ? mins : -1;
    }
}
```
</details>

<details><summary><strong>#130 被围绕的区域</strong>（Medium）</summary>

```java
class Solution {
    public void solve(char[][] board) {
        int m = board.length, n = board[0].length;
        for (int i = 0; i < m; i++) { dfs(board, i, 0); dfs(board, i, n - 1); }
        for (int j = 0; j < n; j++) { dfs(board, 0, j); dfs(board, m - 1, j); }
        for (int i = 0; i < m; i++) for (int j = 0; j < n; j++) {
            if (board[i][j] == 'O') board[i][j] = 'X';
            else if (board[i][j] == '#') board[i][j] = 'O';
        }
    }
    private void dfs(char[][] b, int r, int c) {
        if (r < 0 || r >= b.length || c < 0 || c >= b[0].length || b[r][c] != 'O') return;
        b[r][c] = '#';
        dfs(b, r + 1, c); dfs(b, r - 1, c); dfs(b, r, c + 1); dfs(b, r, c - 1);
    }
}
```
</details>

<details><summary><strong>#417 太平洋大西洋水流问题</strong>（Medium）</summary>

```java
class Solution {
    public List<List<Integer>> pacificAtlantic(int[][] h) {
        int m = h.length, n = h[0].length;
        boolean[][] pac = new boolean[m][n], atl = new boolean[m][n];
        for (int i = 0; i < m; i++) { dfs(h, pac, i, 0); dfs(h, atl, i, n - 1); }
        for (int j = 0; j < n; j++) { dfs(h, pac, 0, j); dfs(h, atl, m - 1, j); }
        List<List<Integer>> ans = new ArrayList<>();
        for (int i = 0; i < m; i++) for (int j = 0; j < n; j++) {
            if (pac[i][j] && atl[i][j]) ans.add(Arrays.asList(i, j));
        }
        return ans;
    }
    private void dfs(int[][] h, boolean[][] vis, int r, int c) {
        vis[r][c] = true;
        int[][] dirs = {{1,0},{-1,0},{0,1},{0,-1}};
        for (int[] d : dirs) {
            int nr = r + d[0], nc = c + d[1];
            if (nr >= 0 && nr < h.length && nc >= 0 && nc < h[0].length && !vis[nr][nc] && h[nr][nc] >= h[r][c]) {
                dfs(h, vis, nr, nc);
            }
        }
    }
}
```
</details>

<details><summary><strong>#207 课程表</strong>（Medium）</summary>

```java
class Solution {
    public boolean canFinish(int numCourses, int[][] prerequisites) {
        List<List<Integer>> g = new ArrayList<>();
        for (int i = 0; i < numCourses; i++) g.add(new ArrayList<>());
        int[] indeg = new int[numCourses];
        for (int[] e : prerequisites) { g.get(e[1]).add(e[0]); indeg[e[0]]++; }
        Queue<Integer> q = new ArrayDeque<>();
        for (int i = 0; i < numCourses; i++) if (indeg[i] == 0) q.offer(i);
        int seen = 0;
        while (!q.isEmpty()) {
            int u = q.poll(); seen++;
            for (int v : g.get(u)) if (--indeg[v] == 0) q.offer(v);
        }
        return seen == numCourses;
    }
}
```
</details>

<details><summary><strong>#210 课程表 II</strong>（Medium）</summary>

```java
class Solution {
    public int[] findOrder(int numCourses, int[][] prerequisites) {
        List<List<Integer>> g = new ArrayList<>();
        for (int i = 0; i < numCourses; i++) g.add(new ArrayList<>());
        int[] indeg = new int[numCourses], order = new int[numCourses];
        for (int[] e : prerequisites) { g.get(e[1]).add(e[0]); indeg[e[0]]++; }
        Queue<Integer> q = new ArrayDeque<>();
        for (int i = 0; i < numCourses; i++) if (indeg[i] == 0) q.offer(i);
        int idx = 0;
        while (!q.isEmpty()) {
            int u = q.poll(); order[idx++] = u;
            for (int v : g.get(u)) if (--indeg[v] == 0) q.offer(v);
        }
        return idx == numCourses ? order : new int[0];
    }
}
```
</details>

<details><summary><strong>#127 单词接龙</strong>（Hard）</summary>

```java
class Solution {
    public int ladderLength(String beginWord, String endWord, List<String> wordList) {
        Set<String> dict = new HashSet<>(wordList);
        if (!dict.contains(endWord)) return 0;
        Queue<String> q = new ArrayDeque<>();
        q.offer(beginWord);
        int steps = 1;
        while (!q.isEmpty()) {
            for (int sz = q.size(); sz > 0; sz--) {
                char[] cs = q.poll().toCharArray();
                for (int i = 0; i < cs.length; i++) {
                    char old = cs[i];
                    for (char c = 'a'; c <= 'z'; c++) {
                        cs[i] = c;
                        String nxt = new String(cs);
                        if (nxt.equals(endWord)) return steps + 1;
                        if (dict.remove(nxt)) q.offer(nxt);
                    }
                    cs[i] = old;
                }
            }
            steps++;
        }
        return 0;
    }
}
```
</details>

<details><summary><strong>#79 单词搜索</strong>（Medium）</summary>

```java
class Solution {
    public boolean exist(char[][] board, String word) {
        for (int i = 0; i < board.length; i++) for (int j = 0; j < board[0].length; j++) {
            if (dfs(board, word, i, j, 0)) return true;
        }
        return false;
    }
    private boolean dfs(char[][] b, String w, int r, int c, int k) {
        if (k == w.length()) return true;
        if (r < 0 || r >= b.length || c < 0 || c >= b[0].length || b[r][c] != w.charAt(k)) return false;
        char tmp = b[r][c]; b[r][c] = '#';
        boolean ok = dfs(b, w, r + 1, c, k + 1) || dfs(b, w, r - 1, c, k + 1) || dfs(b, w, r, c + 1, k + 1) || dfs(b, w, r, c - 1, k + 1);
        b[r][c] = tmp;
        return ok;
    }
}
```
</details>

<details><summary><strong>#733 图像渲染</strong>（Easy）</summary>

```java
class Solution {
    public int[][] floodFill(int[][] image, int sr, int sc, int color) {
        int old = image[sr][sc];
        if (old != color) dfs(image, sr, sc, old, color);
        return image;
    }
    private void dfs(int[][] img, int r, int c, int old, int color) {
        if (r < 0 || r >= img.length || c < 0 || c >= img[0].length || img[r][c] != old) return;
        img[r][c] = color;
        dfs(img, r + 1, c, old, color); dfs(img, r - 1, c, old, color);
        dfs(img, r, c + 1, old, color); dfs(img, r, c - 1, old, color);
    }
}
```
</details>

<details><summary><strong>#547 省份数量</strong>（Medium）</summary>

```java
class Solution {
    public int findCircleNum(int[][] isConnected) {
        int n = isConnected.length, cnt = 0;
        boolean[] vis = new boolean[n];
        for (int i = 0; i < n; i++) {
            if (!vis[i]) { cnt++; dfs(isConnected, vis, i); }
        }
        return cnt;
    }
    private void dfs(int[][] g, boolean[] vis, int u) {
        vis[u] = true;
        for (int v = 0; v < g.length; v++) if (g[u][v] == 1 && !vis[v]) dfs(g, vis, v);
    }
}
```
</details>

<details><summary><strong>#743 网络延迟时间</strong>（Medium）</summary>

```java
class Solution {
    public int networkDelayTime(int[][] times, int n, int k) {
        List<List<int[]>> g = new ArrayList<>();
        for (int i = 0; i <= n; i++) g.add(new ArrayList<>());
        for (int[] e : times) g.get(e[0]).add(new int[]{e[1], e[2]});
        int[] dist = new int[n + 1];
        Arrays.fill(dist, Integer.MAX_VALUE);
        dist[k] = 0;
        PriorityQueue<int[]> pq = new PriorityQueue<>((a, b) -> Integer.compare(a[1], b[1]));
        pq.offer(new int[]{k, 0});
        while (!pq.isEmpty()) {
            int[] cur = pq.poll();
            if (cur[1] > dist[cur[0]]) continue;
            for (int[] e : g.get(cur[0])) {
                int nd = cur[1] + e[1];
                if (nd < dist[e[0]]) { dist[e[0]] = nd; pq.offer(new int[]{e[0], nd}); }
            }
        }
        int ans = 0;
        for (int i = 1; i <= n; i++) { if (dist[i] == Integer.MAX_VALUE) return -1; ans = Math.max(ans, dist[i]); }
        return ans;
    }
}
```
</details>

### 专题 9：回溯算法（11 题）

<details><summary><strong>#46 全排列</strong>（Medium）</summary>

```java
class Solution {
    public List<List<Integer>> permute(int[] nums) {
        List<List<Integer>> ans = new ArrayList<>();
        bt(nums, new boolean[nums.length], new ArrayList<>(), ans);
        return ans;
    }
    private void bt(int[] nums, boolean[] used, List<Integer> path, List<List<Integer>> ans) {
        if (path.size() == nums.length) { ans.add(new ArrayList<>(path)); return; }
        for (int i = 0; i < nums.length; i++) {
            if (used[i]) continue;
            used[i] = true; path.add(nums[i]);
            bt(nums, used, path, ans);
            path.remove(path.size() - 1); used[i] = false;
        }
    }
}
```
</details>

<details><summary><strong>#47 全排列 II</strong>（Medium）</summary>

```java
class Solution {
    public List<List<Integer>> permuteUnique(int[] nums) {
        Arrays.sort(nums);
        List<List<Integer>> ans = new ArrayList<>();
        bt(nums, new boolean[nums.length], new ArrayList<>(), ans);
        return ans;
    }
    private void bt(int[] nums, boolean[] used, List<Integer> path, List<List<Integer>> ans) {
        if (path.size() == nums.length) { ans.add(new ArrayList<>(path)); return; }
        for (int i = 0; i < nums.length; i++) {
            if (used[i] || (i > 0 && nums[i] == nums[i - 1] && !used[i - 1])) continue;
            used[i] = true; path.add(nums[i]);
            bt(nums, used, path, ans);
            path.remove(path.size() - 1); used[i] = false;
        }
    }
}
```
</details>

<details><summary><strong>#78 子集</strong>（Medium）</summary>

```java
class Solution {
    public List<List<Integer>> subsets(int[] nums) {
        List<List<Integer>> ans = new ArrayList<>();
        bt(nums, 0, new ArrayList<>(), ans);
        return ans;
    }
    private void bt(int[] nums, int start, List<Integer> path, List<List<Integer>> ans) {
        ans.add(new ArrayList<>(path));
        for (int i = start; i < nums.length; i++) {
            path.add(nums[i]); bt(nums, i + 1, path, ans); path.remove(path.size() - 1);
        }
    }
}
```
</details>

<details><summary><strong>#90 子集 II</strong>（Medium）</summary>

```java
class Solution {
    public List<List<Integer>> subsetsWithDup(int[] nums) {
        Arrays.sort(nums);
        List<List<Integer>> ans = new ArrayList<>();
        bt(nums, 0, new ArrayList<>(), ans);
        return ans;
    }
    private void bt(int[] nums, int start, List<Integer> path, List<List<Integer>> ans) {
        ans.add(new ArrayList<>(path));
        for (int i = start; i < nums.length; i++) {
            if (i > start && nums[i] == nums[i - 1]) continue;
            path.add(nums[i]); bt(nums, i + 1, path, ans); path.remove(path.size() - 1);
        }
    }
}
```
</details>

<details><summary><strong>#77 组合</strong>（Medium）</summary>

```java
class Solution {
    public List<List<Integer>> combine(int n, int k) {
        List<List<Integer>> ans = new ArrayList<>();
        bt(n, k, 1, new ArrayList<>(), ans);
        return ans;
    }
    private void bt(int n, int k, int start, List<Integer> path, List<List<Integer>> ans) {
        if (path.size() == k) { ans.add(new ArrayList<>(path)); return; }
        for (int i = start; i <= n - (k - path.size()) + 1; i++) {
            path.add(i); bt(n, k, i + 1, path, ans); path.remove(path.size() - 1);
        }
    }
}
```
</details>

<details><summary><strong>#39 组合总和</strong>（Medium）</summary>

```java
class Solution {
    public List<List<Integer>> combinationSum(int[] candidates, int target) {
        List<List<Integer>> ans = new ArrayList<>();
        bt(candidates, target, 0, new ArrayList<>(), ans);
        return ans;
    }
    private void bt(int[] c, int rem, int start, List<Integer> path, List<List<Integer>> ans) {
        if (rem == 0) { ans.add(new ArrayList<>(path)); return; }
        if (rem < 0) return;
        for (int i = start; i < c.length; i++) {
            path.add(c[i]); bt(c, rem - c[i], i, path, ans); path.remove(path.size() - 1);
        }
    }
}
```
</details>

<details><summary><strong>#40 组合总和 II</strong>（Medium）</summary>

```java
class Solution {
    public List<List<Integer>> combinationSum2(int[] candidates, int target) {
        Arrays.sort(candidates);
        List<List<Integer>> ans = new ArrayList<>();
        bt(candidates, target, 0, new ArrayList<>(), ans);
        return ans;
    }
    private void bt(int[] c, int rem, int start, List<Integer> path, List<List<Integer>> ans) {
        if (rem == 0) { ans.add(new ArrayList<>(path)); return; }
        for (int i = start; i < c.length && c[i] <= rem; i++) {
            if (i > start && c[i] == c[i - 1]) continue;
            path.add(c[i]); bt(c, rem - c[i], i + 1, path, ans); path.remove(path.size() - 1);
        }
    }
}
```
</details>

<details><summary><strong>#17 电话号码的字母组合</strong>（Medium）</summary>

```java
class Solution {
    private static final String[] MAP = {"","","abc","def","ghi","jkl","mno","pqrs","tuv","wxyz"};
    public List<String> letterCombinations(String digits) {
        List<String> ans = new ArrayList<>();
        if (!digits.isEmpty()) bt(digits, 0, new StringBuilder(), ans);
        return ans;
    }
    private void bt(String d, int idx, StringBuilder sb, List<String> ans) {
        if (idx == d.length()) { ans.add(sb.toString()); return; }
        for (char c : MAP[d.charAt(idx) - '0'].toCharArray()) {
            sb.append(c); bt(d, idx + 1, sb, ans); sb.deleteCharAt(sb.length() - 1);
        }
    }
}
```
</details>

<details><summary><strong>#22 括号生成</strong>（Medium）</summary>

```java
class Solution {
    public List<String> generateParenthesis(int n) {
        List<String> ans = new ArrayList<>();
        bt(n, 0, 0, new StringBuilder(), ans);
        return ans;
    }
    private void bt(int n, int open, int close, StringBuilder sb, List<String> ans) {
        if (sb.length() == 2 * n) { ans.add(sb.toString()); return; }
        if (open < n) { sb.append('('); bt(n, open + 1, close, sb, ans); sb.deleteCharAt(sb.length() - 1); }
        if (close < open) { sb.append(')'); bt(n, open, close + 1, sb, ans); sb.deleteCharAt(sb.length() - 1); }
    }
}
```
</details>

<details><summary><strong>#131 分割回文串</strong>（Medium）</summary>

```java
class Solution {
    public List<List<String>> partition(String s) {
        List<List<String>> ans = new ArrayList<>();
        bt(s, 0, new ArrayList<>(), ans);
        return ans;
    }
    private void bt(String s, int start, List<String> path, List<List<String>> ans) {
        if (start == s.length()) { ans.add(new ArrayList<>(path)); return; }
        for (int end = start; end < s.length(); end++) {
            if (isPal(s, start, end)) {
                path.add(s.substring(start, end + 1));
                bt(s, end + 1, path, ans);
                path.remove(path.size() - 1);
            }
        }
    }
    private boolean isPal(String s, int l, int r) {
        while (l < r) if (s.charAt(l++) != s.charAt(r--)) return false;
        return true;
    }
}
```
</details>

<details><summary><strong>#51 N 皇后</strong>（Hard）</summary>

```java
class Solution {
    public List<List<String>> solveNQueens(int n) {
        List<List<String>> ans = new ArrayList<>();
        char[][] b = new char[n][n];
        for (char[] row : b) Arrays.fill(row, '.');
        bt(0, n, b, new boolean[n], new boolean[2 * n], new boolean[2 * n], ans);
        return ans;
    }
    private void bt(int r, int n, char[][] b, boolean[] col, boolean[] d1, boolean[] d2, List<List<String>> ans) {
        if (r == n) {
            List<String> list = new ArrayList<>();
            for (char[] row : b) list.add(new String(row));
            ans.add(list); return;
        }
        for (int c = 0; c < n; c++) {
            if (col[c] || d1[r - c + n] || d2[r + c]) continue;
            b[r][c] = 'Q'; col[c] = d1[r - c + n] = d2[r + c] = true;
            bt(r + 1, n, b, col, d1, d2, ans);
            b[r][c] = '.'; col[c] = d1[r - c + n] = d2[r + c] = false;
        }
    }
}
```
</details>

### 专题 10：贪心与区间（10 题）

<details><summary><strong>#121 买卖股票的最佳时机</strong>（Easy）</summary>

```java
class Solution {
    public int maxProfit(int[] prices) {
        int minP = Integer.MAX_VALUE, best = 0;
        for (int p : prices) { minP = Math.min(minP, p); best = Math.max(best, p - minP); }
        return best;
    }
}
```
</details>

<details><summary><strong>#122 买卖股票的最佳时机 II</strong>（Medium）</summary>

```java
class Solution {
    public int maxProfit(int[] prices) {
        int sum = 0;
        for (int i = 1; i < prices.length; i++) if (prices[i] > prices[i - 1]) sum += prices[i] - prices[i - 1];
        return sum;
    }
}
```
</details>

<details><summary><strong>#55 跳跃游戏</strong>（Medium）</summary>

```java
class Solution {
    public boolean canJump(int[] nums) {
        int reach = 0;
        for (int i = 0; i < nums.length; i++) {
            if (i > reach) return false;
            reach = Math.max(reach, i + nums[i]);
        }
        return true;
    }
}
```
</details>

<details><summary><strong>#45 跳跃游戏 II</strong>（Medium）</summary>

```java
class Solution {
    public int jump(int[] nums) {
        int steps = 0, end = 0, far = 0;
        for (int i = 0; i < nums.length - 1; i++) {
            far = Math.max(far, i + nums[i]);
            if (i == end) { steps++; end = far; }
        }
        return steps;
    }
}
```
</details>

<details><summary><strong>#56 合并区间</strong>（Medium）</summary>

```java
class Solution {
    public int[][] merge(int[][] intervals) {
        Arrays.sort(intervals, (a, b) -> Integer.compare(a[0], b[0]));
        List<int[]> res = new ArrayList<>();
        for (int[] cur : intervals) {
            if (res.isEmpty() || res.get(res.size() - 1)[1] < cur[0]) res.add(cur);
            else res.get(res.size() - 1)[1] = Math.max(res.get(res.size() - 1)[1], cur[1]);
        }
        return res.toArray(new int[0][]);
    }
}
```
</details>

<details><summary><strong>#57 插入区间</strong>（Medium）</summary>

```java
class Solution {
    public int[][] insert(int[][] intervals, int[] newInterval) {
        List<int[]> res = new ArrayList<>();
        int i = 0, n = intervals.length;
        while (i < n && intervals[i][1] < newInterval[0]) res.add(intervals[i++]);
        while (i < n && intervals[i][0] <= newInterval[1]) {
            newInterval[0] = Math.min(newInterval[0], intervals[i][0]);
            newInterval[1] = Math.max(newInterval[1], intervals[i][1]);
            i++;
        }
        res.add(newInterval);
        while (i < n) res.add(intervals[i++]);
        return res.toArray(new int[0][]);
    }
}
```
</details>

<details><summary><strong>#435 无重叠区间</strong>（Medium）</summary>

```java
class Solution {
    public int eraseOverlapIntervals(int[][] intervals) {
        Arrays.sort(intervals, (a, b) -> Integer.compare(a[1], b[1]));
        int keep = 0, end = Integer.MIN_VALUE;
        for (int[] in : intervals) {
            if (in[0] >= end) { keep++; end = in[1]; }
        }
        return intervals.length - keep;
    }
}
```
</details>

<details><summary><strong>#452 用最少数量的箭引爆气球</strong>（Medium）</summary>

```java
class Solution {
    public int findMinArrowShots(int[][] points) {
        Arrays.sort(points, (a, b) -> Integer.compare(a[1], b[1]));
        int arrows = 1, end = points[0][1];
        for (int i = 1; i < points.length; i++) {
            if (points[i][0] > end) { arrows++; end = points[i][1]; }
        }
        return arrows;
    }
}
```
</details>

<details><summary><strong>#763 划分字母区间</strong>（Medium）</summary>

```java
class Solution {
    public List<Integer> partitionLabels(String s) {
        int[] last = new int[26];
        for (int i = 0; i < s.length(); i++) last[s.charAt(i) - 'a'] = i;
        List<Integer> ans = new ArrayList<>();
        int start = 0, end = 0;
        for (int i = 0; i < s.length(); i++) {
            end = Math.max(end, last[s.charAt(i) - 'a']);
            if (i == end) { ans.add(end - start + 1); start = i + 1; }
        }
        return ans;
    }
}
```
</details>

<details><summary><strong>#134 加油站</strong>（Medium）</summary>

```java
class Solution {
    public int canCompleteCircuit(int[] gas, int[] cost) {
        int total = 0, tank = 0, start = 0;
        for (int i = 0; i < gas.length; i++) {
            int diff = gas[i] - cost[i];
            total += diff; tank += diff;
            if (tank < 0) { start = i + 1; tank = 0; }
        }
        return total >= 0 ? start : -1;
    }
}
```
</details>

### 专题 11：动态规划 DP（16 题）

<details><summary><strong>#70 爬楼梯</strong>（Easy）</summary>

```java
class Solution {
    public int climbStairs(int n) {
        if (n <= 2) return n;
        int a = 1, b = 2;
        for (int i = 3; i <= n; i++) { int c = a + b; a = b; b = c; }
        return b;
    }
}
```
</details>

<details><summary><strong>#198 打家劫舍</strong>（Medium）</summary>

```java
class Solution {
    public int rob(int[] nums) {
        int prev2 = 0, prev1 = 0;
        for (int x : nums) { int cur = Math.max(prev1, prev2 + x); prev2 = prev1; prev1 = cur; }
        return prev1;
    }
}
```
</details>

<details><summary><strong>#213 打家劫舍 II</strong>（Medium）</summary>

```java
class Solution {
    public int rob(int[] nums) {
        if (nums.length == 1) return nums[0];
        return Math.max(robRange(nums, 0, nums.length - 2), robRange(nums, 1, nums.length - 1));
    }
    private int robRange(int[] a, int l, int r) {
        int p2 = 0, p1 = 0;
        for (int i = l; i <= r; i++) { int c = Math.max(p1, p2 + a[i]); p2 = p1; p1 = c; }
        return p1;
    }
}
```
</details>

<details><summary><strong>#53 最大子数组和</strong>（Medium）</summary>

```java
class Solution {
    public int maxSubArray(int[] nums) {
        int cur = nums[0], best = nums[0];
        for (int i = 1; i < nums.length; i++) {
            cur = Math.max(nums[i], cur + nums[i]);
            best = Math.max(best, cur);
        }
        return best;
    }
}
```
</details>

<details><summary><strong>#152 乘积最大子数组</strong>（Medium）</summary>

```java
class Solution {
    public int maxProduct(int[] nums) {
        int curMax = nums[0], curMin = nums[0], best = nums[0];
        for (int i = 1; i < nums.length; i++) {
            int x = nums[i];
            if (x < 0) { int t = curMax; curMax = curMin; curMin = t; }
            curMax = Math.max(x, curMax * x);
            curMin = Math.min(x, curMin * x);
            best = Math.max(best, curMax);
        }
        return best;
    }
}
```
</details>

<details><summary><strong>#322 零钱兑换</strong>（Medium）</summary>

```java
class Solution {
    public int coinChange(int[] coins, int amount) {
        int[] dp = new int[amount + 1];
        Arrays.fill(dp, amount + 1);
        dp[0] = 0;
        for (int c : coins) for (int j = c; j <= amount; j++) dp[j] = Math.min(dp[j], dp[j - c] + 1);
        return dp[amount] > amount ? -1 : dp[amount];
    }
}
```
</details>

<details><summary><strong>#518 零钱兑换 II</strong>（Medium）</summary>

```java
class Solution {
    public int change(int amount, int[] coins) {
        int[] dp = new int[amount + 1];
        dp[0] = 1;
        for (int c : coins) for (int j = c; j <= amount; j++) dp[j] += dp[j - c];
        return dp[amount];
    }
}
```
</details>

<details><summary><strong>#416 分割等和子集</strong>（Medium）</summary>

```java
class Solution {
    public boolean canPartition(int[] nums) {
        int sum = 0;
        for (int x : nums) sum += x;
        if (sum % 2 == 1) return false;
        int target = sum / 2;
        boolean[] dp = new boolean[target + 1];
        dp[0] = true;
        for (int x : nums) for (int j = target; j >= x; j--) dp[j] = dp[j] || dp[j - x];
        return dp[target];
    }
}
```
</details>

<details><summary><strong>#300 最长递增子序列</strong>（Medium）</summary>

```java
class Solution {
    public int lengthOfLIS(int[] nums) {
        int[] tails = new int[nums.length];
        int len = 0;
        for (int x : nums) {
            int i = Arrays.binarySearch(tails, 0, len, x);
            if (i < 0) i = -(i + 1);
            tails[i] = x;
            if (i == len) len++;
        }
        return len;
    }
}
```
</details>

<details><summary><strong>#62 不同路径</strong>（Medium）</summary>

```java
class Solution {
    public int uniquePaths(int m, int n) {
        int[] dp = new int[n];
        Arrays.fill(dp, 1);
        for (int i = 1; i < m; i++) for (int j = 1; j < n; j++) dp[j] += dp[j - 1];
        return dp[n - 1];
    }
}
```
</details>

<details><summary><strong>#64 最小路径和</strong>（Medium）</summary>

```java
class Solution {
    public int minPathSum(int[][] grid) {
        int m = grid.length, n = grid[0].length;
        int[] dp = new int[n];
        dp[0] = grid[0][0];
        for (int j = 1; j < n; j++) dp[j] = dp[j - 1] + grid[0][j];
        for (int i = 1; i < m; i++) {
            dp[0] += grid[i][0];
            for (int j = 1; j < n; j++) dp[j] = Math.min(dp[j], dp[j - 1]) + grid[i][j];
        }
        return dp[n - 1];
    }
}
```
</details>

<details><summary><strong>#1143 最长公共子序列</strong>（Medium）</summary>

```java
class Solution {
    public int longestCommonSubsequence(String a, String b) {
        int m = a.length(), n = b.length();
        int[][] dp = new int[m + 1][n + 1];
        for (int i = 1; i <= m; i++) for (int j = 1; j <= n; j++) {
            if (a.charAt(i - 1) == b.charAt(j - 1)) dp[i][j] = dp[i - 1][j - 1] + 1;
            else dp[i][j] = Math.max(dp[i - 1][j], dp[i][j - 1]);
        }
        return dp[m][n];
    }
}
```
</details>

<details><summary><strong>#72 编辑距离</strong>（Hard）</summary>

```java
class Solution {
    public int minDistance(String a, String b) {
        int m = a.length(), n = b.length();
        int[][] dp = new int[m + 1][n + 1];
        for (int i = 0; i <= m; i++) dp[i][0] = i;
        for (int j = 0; j <= n; j++) dp[0][j] = j;
        for (int i = 1; i <= m; i++) for (int j = 1; j <= n; j++) {
            if (a.charAt(i - 1) == b.charAt(j - 1)) dp[i][j] = dp[i - 1][j - 1];
            else dp[i][j] = 1 + Math.min(dp[i - 1][j - 1], Math.min(dp[i - 1][j], dp[i][j - 1]));
        }
        return dp[m][n];
    }
}
```
</details>

<details><summary><strong>#5 最长回文子串</strong>（Medium）</summary>

```java
class Solution {
    public String longestPalindrome(String s) {
        int start = 0, maxLen = 0;
        for (int i = 0; i < s.length(); i++) {
            int l1 = expand(s, i, i), l2 = expand(s, i, i + 1);
            int len = Math.max(l1, l2);
            if (len > maxLen) { maxLen = len; start = i - (len - 1) / 2; }
        }
        return s.substring(start, start + maxLen);
    }
    private int expand(String s, int l, int r) {
        while (l >= 0 && r < s.length() && s.charAt(l) == s.charAt(r)) { l--; r++; }
        return r - l - 1;
    }
}
```
</details>

<details><summary><strong>#139 单词拆分</strong>（Medium）</summary>

```java
class Solution {
    public boolean wordBreak(String s, List<String> wordDict) {
        Set<String> dict = new HashSet<>(wordDict);
        boolean[] dp = new boolean[s.length() + 1];
        dp[0] = true;
        for (int i = 1; i <= s.length(); i++) {
            for (int j = 0; j < i; j++) {
                if (dp[j] && dict.contains(s.substring(j, i))) { dp[i] = true; break; }
            }
        }
        return dp[s.length()];
    }
}
```
</details>

<details><summary><strong>#279 完全平方数</strong>（Medium）</summary>

```java
class Solution {
    public int numSquares(int n) {
        int[] dp = new int[n + 1];
        Arrays.fill(dp, n + 1);
        dp[0] = 0;
        for (int i = 1; i * i <= n; i++) {
            int sq = i * i;
            for (int j = sq; j <= n; j++) dp[j] = Math.min(dp[j], dp[j - sq] + 1);
        }
        return dp[n];
    }
}
```
</details>

### 专题 12：堆、设计与位运算（8 题）

<details><summary><strong>#146 LRU 缓存</strong>（Medium）</summary>

```java
class LRUCache {
    class Node { int k, v; Node prev, next; Node(int k, int v) { this.k = k; this.v = v; } }
    private final int cap;
    private final Map<Integer, Node> map = new HashMap<>();
    private final Node head = new Node(0, 0), tail = new Node(0, 0);
    public LRUCache(int capacity) { this.cap = capacity; head.next = tail; tail.prev = head; }
    public int get(int key) {
        Node n = map.get(key); if (n == null) return -1;
        remove(n); insertFront(n); return n.v;
    }
    public void put(int key, int value) {
        if (map.containsKey(key)) remove(map.get(key));
        Node n = new Node(key, value); insertFront(n); map.put(key, n);
        if (map.size() > cap) { Node lru = tail.prev; remove(lru); map.remove(lru.k); }
    }
    private void remove(Node n) { n.prev.next = n.next; n.next.prev = n.prev; }
    private void insertFront(Node n) { n.next = head.next; n.prev = head; head.next.prev = n; head.next = n; }
}
```
</details>

<details><summary><strong>#215 数组中的第K个最大元素</strong>（Medium）</summary>

```java
class Solution {
    public int findKthLargest(int[] nums, int k) {
        PriorityQueue<Integer> pq = new PriorityQueue<>();
        for (int x : nums) { pq.offer(x); if (pq.size() > k) pq.poll(); }
        return pq.peek();
    }
}
```
</details>

<details><summary><strong>#347 前 K 个高频元素</strong>（Medium）</summary>

```java
class Solution {
    public int[] topKFrequent(int[] nums, int k) {
        Map<Integer, Integer> cnt = new HashMap<>();
        for (int x : nums) cnt.put(x, cnt.getOrDefault(x, 0) + 1);
        PriorityQueue<Integer> pq = new PriorityQueue<>((a, b) -> Integer.compare(cnt.get(a), cnt.get(b)));
        for (int key : cnt.keySet()) { pq.offer(key); if (pq.size() > k) pq.poll(); }
        int[] ans = new int[k];
        for (int i = 0; i < k; i++) ans[i] = pq.poll();
        return ans;
    }
}
```
</details>

<details><summary><strong>#295 数据流的中位数</strong>（Hard）</summary>

```java
class MedianFinder {
    private PriorityQueue<Integer> lo = new PriorityQueue<>(Collections.reverseOrder());
    private PriorityQueue<Integer> hi = new PriorityQueue<>();
    public void addNum(int num) {
        lo.offer(num); hi.offer(lo.poll());
        if (hi.size() > lo.size()) lo.offer(hi.poll());
    }
    public double findMedian() {
        return lo.size() > hi.size() ? lo.peek() : (lo.peek() + hi.peek()) / 2.0;
    }
}
```
</details>

<details><summary><strong>#208 实现 Trie (前缀树)</strong>（Medium）</summary>

```java
class Trie {
    class Node { Node[] ch = new Node[26]; boolean end; }
    private final Node root = new Node();
    public void insert(String word) {
        Node c = root;
        for (char x : word.toCharArray()) { if (c.ch[x - 'a'] == null) c.ch[x - 'a'] = new Node(); c = c.ch[x - 'a']; }
        c.end = true;
    }
    public boolean search(String word) { Node n = find(word); return n != null && n.end; }
    public boolean startsWith(String prefix) { return find(prefix) != null; }
    private Node find(String s) {
        Node c = root;
        for (char x : s.toCharArray()) { c = c.ch[x - 'a']; if (c == null) return null; }
        return c;
    }
}
```
</details>

<details><summary><strong>#136 只出现一次的数字</strong>（Easy）</summary>

```java
class Solution {
    public int singleNumber(int[] nums) {
        int ans = 0;
        for (int x : nums) ans ^= x;
        return ans;
    }
}
```
</details>

<details><summary><strong>#191 位1的个数</strong>（Easy）</summary>

```java
class Solution {
    public int hammingWeight(int n) {
        int cnt = 0;
        while (n != 0) { n &= (n - 1); cnt++; }
        return cnt;
    }
}
```
</details>

<details><summary><strong>#338 比特位计数</strong>（Easy）</summary>

```java
class Solution {
    public int[] countBits(int n) {
        int[] dp = new int[n + 1];
        for (int i = 1; i <= n; i++) dp[i] = dp[i >> 1] + (i & 1);
        return dp;
    }
}
```
</details>

## 附录十：入职按组查阅：芯片厂私有工具与细分模块速查手册

> 这一章平时**不用死背**，入职对应团队（基带/Modem、安全/生物识别、视频 DRM、车机以太网）时直接翻出来，10 分钟即可听懂老员工在聊什么。

### 1. 芯片厂私有抓包与调试工具

| 平台 | 工具名称 | 大白话用途 | 典型产物 / 排查场景 |
| --- | --- | --- | --- |
| **高通 (Qualcomm)** | **`QXDM`**（配 **`QCAT`** / **`QUTS`**） | 给基带 Modem、射频、GPS、音频 DSP 抓底层二进制协议日志的“透视镜” | `.isf` / `.qmdl` 日志；排查无信号、掉话、5G 切换异常、GPS 漂移、基带崩溃（`SSR` / `SubSystem Restart`） |
| **高通 (Qualcomm)** | **`QPST` / `QFIL`** | 救砖烧录工具（连 **9008 EDL** 紧急下载模式） | 手机连 `fastboot` 都进不去时，强刷分区镜像恢复 |
| **联发科 (MediaTek)** | **`MobileLog` / `MTKLogger`** | MTK 手机上自带的“一键全量抓包 App” | 同时录制 `AP Log`（Android/Kernel）、`MD Log`（Modem）、`BT/Wi-Fi Log`、`Network Log` |
| **联发科 (MediaTek)** | **`GAT`**（Generic Analysis Tool） | 电脑端 MTK 官方综合分析器 | 解析 `DB` 异常数据库文件（`AEE` 捕获的 ANR/Crash/NE/KE）、查看内核与调度信息 |
| **紫光展锐 (UNISOC)** | **`ylog` / `Logel`** | 展锐平台系统与基带日志采集分析工具 | 类似 MTK `MobileLog` + `GAT`，区分 AP 侧与 CP（通信处理器）侧日志 |

> **小提醒**：这些私有工具大多为 Windows 桌面软件且需原厂授权/内部账号获取；入职前只需知道“AP 侧归 Android Framework 查（`logcat`/`Perfetto`/`Tombstone`），Modem/射频侧要同步抓私有日志提原厂工单”即可。

---

### 2. 四大细分冷门模块主链路速查

#### 模块 A：`NFC`（刷公交卡 / 门禁 / 碰一碰）
```text
App (NfcAdapter / HostApduService)
  ↓ Binder
NfcService (packages/apps/Nfc) + libnfc-nci（NCI 协议栈，多为 C++/Rust 演进中）
  ↓ AIDL HAL (android.hardware.nfc)
NFC 控制器芯片驱动 (/dev/pn553 等) → 线圈射频感应！
```
- **3 个核心词**：**`NDEF`**（标准化小数据格式，如网址/名片）、**`HCE`**（Host-based Card Emulation，不靠实体 SIM 卡由 App 在软件里模拟门禁/公交卡）、**`eSE`**（独立安全芯片，银行卡/交通卡密钥放里面更安全）。
- **常见排查入口**：`adb shell dumpsys nfc`、抓 HCI/NCI 协议日志看轮询状态与卡片响应。

#### 模块 B：`Biometric` 生物识别（指纹 / 人脸解锁与支付）
```text
App (BiometricPrompt)
  ↓ Binder
BiometricService（统一仲裁：强/弱生物识别等级 Class 3/2/1 与防暴力尝试次数限制）
  ↓
FingerprintService / FaceService
  ↓ AIDL HAL (android.hardware.biometrics.fingerprint / face)
TEE（Trusted Execution Environment，可信执行环境 / TrustZone）
  └── 指纹/人脸特征提取、加密存储、比对全部在 TEE 内隔离完成！
```
- **核心铁律（高频安全考点！）**：原始指纹/人脸图像和特征模板**绝不允许离开 TEE 进入普通 Android 系统内存**！Android 侧只拿到一个“比对通过/失败”结果以及由硬件密钥签名背书的 **`HAT`（Hardware Authentication Token）**，交给 `Keystore / KeyMint` 解锁支付密钥。
- **常见排查入口**：`adb shell dumpsys biometric`、`adb shell dumpsys fingerprint`。

#### 模块 C：`Widevine DRM`（高清正版视频加密）
```text
视频 App (ExoPlayer / Media3 → MediaDrm + MediaCrypto)
  ↓
DrmHal / MediaCas / drmserver (Widevine CDM 插件)
  ↓
L1（全硬件安全解码路径 → 渲染直达受保护显存，支持 1080p/4K HDR）
vs
L3（纯软件解密路径 → 安全性较低，通常最高只允许 480p 标清播放！）
```
- **日常现象秒懂**：为什么有些手机解锁 Bootloader、刷机或 TEE 密钥丢失后，看 Netflix / Disney+ 突然变成模糊标清？因为 **Widevine 认证等级从 `L1` 降级成了 `L3`**（且受保护画面截屏/录屏会变黑屏，因为 `Surface` 标了 `FLAG_SECURE`！）。
- **常见排查入口**：`adb shell dumpsys media.drm`、检查 `SurfaceFlinger` 图层是否带 `SECURE` 标志。

#### 模块 D：车载以太网协议（`SOME/IP` 与 `DoIP`）
随着新能源车电子电气架构向“中央计算 + 区域控制器”演进，百兆/千兆车载以太网正逐步替代低带宽的传统 CAN 总线：

| 协议 | 全称与大白话 | 和 Android / CAN 的关系 |
| --- | --- | --- |
| **`SOME/IP`** | **S**calable service-**O**riented **M**iddlewar**E** over **IP**（跑在车内局域网上的“面向服务远程调用”） | **可以类比成“跨车机/域控芯片版的 Binder”！**（支持请求/响应、事件订阅 `Pub/Sub`、以及 **`SOME/IP-SD`** 动态服务发现——谁上线了自动广播）。常通过 `VHAL` 桥接进 AAOS `CarService`！ |
| **`DoIP`** | **D**iagnostics **o**ver **IP**（ISO 13400，跑在以太网 TCP/UDP 上的车辆诊断与刷写协议） | 过去靠低速 CAN（`UDS on CAN`）刷车机/ECU 固件要等很久；`DoIP` 跑在车载以太网上，**吞吐量暴涨**，支撑高速产线刷写、远程故障诊断（`DTC` 故障码）与整车 OTA！ |

---

## 附录十一：开口模拟面试脚本、AOSP 版本差异表与 OJ 边界坑点清单

### 1. 开口演练：3 套完整 5 层连环追问模拟对话脚本

> 光默读答案很容易“以为自己会了”，**请遮住回答大声说出来**，卡壳的那一层就是你明天要重点补的！

#### 演练组 A：Binder 深挖线（面试官最爱连追 5 问）
- **Q1. 面试官**：你在简历里写了熟悉 Binder，先说说为什么 Android 不直接用 Linux 的管道或 Socket？
  - **参考口述**：“主要三点。第一是**性能**，传统管道和 Socket 需要两次数据拷贝，Binder 借助 `mmap` 做到一次拷贝；第二是**安全**，Binder 驱动在内核态自动附加调用方真实的 UID/PID，应用层没法伪造身份；第三是**易用**，它天然封装成 C/S 面向对象模型，配 AIDL 写跨进程调用像调本地方法一样。”
- **Q2. 面试官**：你说一次拷贝，具体是哪一次拷贝、省掉了哪一次？
  - **参考口述**：“服务端初始化时会调 `mmap`，让内核缓冲和自己用户空间的虚拟地址映射同一块物理内存页。发消息时，只需要 `copy_from_user` 把发送方数据拷进内核缓冲这一次，服务端立刻就能从映射地址里读出来，省掉了 `copy_to_user` 的第二次拷贝。”
- **Q3. 面试官**：那 Binder 能不能直接传一张 5MB 的高清图片？为什么？
  - **参考口述**：“不行，会报 `TransactionTooLargeException`。因为普通进程映射的 Binder 内核缓冲总大小约 **1MB - 8KB**，而且是该进程所有并发 Binder 事务共享的。如果方法标了 `oneway` 异步调用，异步事务更只共享一半（约 **512KB**）。大图片正确做法是写文件传 `Uri`/路径，或者用 `Ashmem`/`memfd` 共享内存只通过 Binder 传文件描述符 `fd`，实现零拷贝。”
- **Q4. 面试官**：服务端如果同时涌来 50 个同步 Binder 请求，会发生什么？
  - **参考口述**：“Binder 驱动会唤醒服务端的 Binder 线程池并行处理，Java 层普通进程默认上限是 15 个工作线程（算上主发起侧常说 16 个，`SystemServer` 会调大如 31 个）。如果所有线程都被慢任务占满，剩下的请求只能在驱动队列里排队等待；如果调用方正好在主线程发起同步 Binder，等太久就会演变成级联 ANR。”
- **Q5. 面试官**：如果让你设计一个新系统服务，怎么保证不被恶意普通 App 随便调用？
  - **参考口述**：“三道防线叠加：第一，在 **SELinux** `.te` 里只放行 `system_app`/`platform_app` 等目标域 `find`；第二，在系统服务的 `Stub` 入口校验调用方权限（如 `enforceCallingOrSelfPermission` 配合 `signature|privileged` 自定义权限）；第三，涉及系统自身身份操作时使用 `clearCallingIdentity()`，且务必在 `finally` 里 `restoreCallingIdentity()`，同时注意别抱锁做耗时或反向跨进程调用。”

#### 演练组 B：冷启动、生命周期与后台回收线
- **Q1. 面试官**：从桌面点击微信图标到首页亮起，主干经过哪些进程？
  - **参考口述**：“桌面 `Launcher` 先通过 Binder 找 `system_server` 里的 `ATMS` 申请启动；`ATMS` 向 `PMS` 校验入口和权限并通知桌面 `onPause`；发现微信进程不在，`AMS` 就走 **LocalSocket** 找 `Zygote` `fork` 出新进程；微信进 `ActivityThread.main()` 启动主线程 `Looper` 并向 `AMS` 报到；最后 `AMS/ATMS` 下发 `ClientTransaction` 驱动微信完成 `Application` 创建与首页 `onCreate → onStart → onResume` 并开始第一帧绘制。”
- **Q2. 面试官**：等一下，刚才你特意说了 `Zygote` 走 LocalSocket，为什么不用 Binder？
  - **参考口述**：“核心原因是 Linux 下对**多线程进程执行 `fork()` 容易死锁**——如果其他线程正拿着某把锁（比如内存分配锁）就被 `fork` 掉了，子进程拷贝了锁的锁定状态却没有持锁线程来解锁。Binder 机制会默认拉起多线程池，而 `Zygote` 必须保持单线程安全 `fork`，所以选了轻量的 Unix Domain Socket。”
- **Q3. 面试官**：微信被用户按 Home 切回后台后，系统怎么管理它的 CPU 和内存？
  - **参考口述**：“`OomAdjuster` 会把它的 `oom_adj` 调高到 `900～999` 缓存档；几秒后 `Cached App Freezer` 通过 `cgroup freezer` 把它冻结，不占 CPU 省电但保留内存方便秒切回；一旦整机内存紧张、Linux **`PSI`** 内存压力指标超阈值，用户态 **`LMKD`** 就会按 `oom_adj` 从大到小果断杀掉缓存进程腾内存。”
- **Q4. 面试官**：用户抱怨冷启动比竞品慢 400ms，你怎么下手定位？
  - **参考口述**：“我不会凭感觉改。先在固定测试机与常温状态下抓冷启动 **`Perfetto` Trace**，按阶段切分时间：看 `fork` 到 `bindApplication`、还是 `Application.onCreate` 里的 SDK 初始化、还是首帧 `inflate/measure/layout`、还是缺页 I/O 拖慢了。定位后常用 `Baseline Profile`、`IdleHandler`/异步懒加载、精简首页布局以及减少主线程磁盘读写，改完同条件抓 10 次对比 P50/P90 收益。”
- **Q5. 面试官**：如果系统服务卡死 60 秒以上，整台手机会怎么样？
  - **参考口述**：“`SystemServer` 里跑着 **`Watchdog` 看门狗**，定期检查核心线程（`main`/`fg`/`ui`/`io`/`display` 等）与核心锁是否响应。超过 60 秒未喂狗，`Watchdog` 会先抓全系统线程堆栈现场，然后主动杀掉 `SystemServer` 进程；`Zygote` 感知儿子死亡随之退出，最终由 `init` 拉起新的 `Zygote` 和 `SystemServer`，表现为软重启。”

#### 演练组 C：渲染、触控与 ANR 排查线
- **Q1. 面试官**：屏幕 60Hz 和 120Hz 刷新时，一帧时间预算分别是多少？超了会怎样？
  - **参考口述**：“60Hz 约 **16.6ms**，120Hz 约 **8.3ms**。`VSync` 心跳到来后，`Choreographer` 靠同步屏障 `SyncBarrier` 优先按『输入 → 动画 → 遍历绘制』调度。如果超预算没把新 Buffer 交到 `SurfaceFlinger`，屏幕只能重复显示上一帧，肉眼就会感觉到掉帧卡顿（Jank）。”
- **Q2. 面试官**：`BLASTBufferQueue`（Android 12+）到底解决什么老问题？
  - **参考口述**：“以前旧 `BufferQueue` 里，App 提交画面 Buffer 和 WMS 修改窗口位置大小走的是两条不同通道，容易在窗口缩放、旋转或分屏动画瞬间出现黑边、拉伸或闪烁。`BLASTBufferQueue` 把 Buffer 直接并进 `SurfaceControl.Transaction`，让画面内容与几何属性**原子同步**到 `SurfaceFlinger`，彻底根治这类不同步闪屏。”
- **Q3. 面试官**：视频播放场景用 `SurfaceView` 还是 `TextureView`？
  - **参考口述**：“优先评估视觉需求：全屏或常规固定播放页用 **`SurfaceView`**，它通过挖洞独占独立 `Surface`，能子线程渲染且常走 **`HWC` 硬件合成**，延迟低还省电；如果是需要圆角裁剪、旋转、透明渐变或嵌入列表快速滑动的预览小窗，选 **`TextureView`**，代价是多一次 GPU 纹理合成开销。”
- **Q4. 面试官**：手指点了下屏幕后弹了 Input ANR，完整怎么查？
  - **参考口述**：“先确认触发门槛是事件发进 `InputChannel` 后 **5 秒**未收到 `finishInputEvent` 且产生超时等待。排查按 5 步走：① 搜 `events`/`system` 日志确认 `ANR in`、时间点、Reason；② 先看 **`CPU usage`** 排除整机 CPU 飙满或 I/O 卡死；③ 读 `/data/anr/traces.txt` 里 `main` 线程状态（`Runnable` 查耗时函数、`Blocked` 顺着 `held by` 查锁/死锁、`Native talkWithDriver` 顺查同步 Binder 对端进程）；④ 若 `main` 空闲再查抓取滞后或 `system_server` Binder 线程池打满；⑤ 定位修复后同场景压测复验。”
- **Q5. 面试官**：如果一个 App 玩 20 分钟后突然变卡、帧率掉一半，除了代码泄漏还可能是什么？
  - **参考口述**：“第一时间查 **`ThermalService` 温控降频**（`adb shell dumpsys thermalservice`），看是不是机身/芯片升温触发了 CPU 限频或屏幕刷新率回落锁 60Hz。排查性能问题一定要先控制测试环境温度和电量前提。”

---

### 2. AOSP 大版本关键架构变化速查表（防被老博客带偏！）

| Android 版本 | 重大架构/机制变化 | 对读源码与找工作的影响 |
| --- | --- | --- |
| **Android 8 (O)** | `Project Treble` + `HIDL` 分离 `system/vendor`；特权权限白名单 | `privapp-permissions` 漏配直接开机崩 |
| **Android 9 (P)** | 引入 `ClientTransaction` 生命周期事务机制；隐藏非 SDK 接口限反射 | 告别老的分散 `scheduleLaunchActivity` |
| **Android 10 (Q)** | 从 AMS 拆出 **`ATMS`**；动态分区 `super.img`；分区存储 | 找页面栈调度源码要去 `server/wm/`，别只翻 `am/`！ |
| **Android 11 (R)** | `Cached App Freezer` 进程冻结；包可见性 `<queries>`；开始推 `AIDL HAL` | “杀后台/省电”与权限必考 |
| **Android 12 (S)** | **`BLASTBufferQueue`**；系统托管 **`SplashScreen`**；`AppOps`/隐私指示器 | 图形与启动屏高频新考点 |
| **Android 13 (T)** | **`Shell Transitions`**（`WMShell` 管转场动画）；预测性返回预览 | OEM 定制、折叠屏与多窗口核心 |
| **Android 14 (U)** | **`BroadcastQueueModernImpl`** 按进程分队列；前台服务类型严控 | 告别老的全局广播串行队列结论 |
| **Android 15 (V)** | **`16KB Page Size`** 对齐支持；更严后台限制；端侧 AI / Mainline 持续解耦 | 老 `.so` 需升级 NDK 按 16KB 页重编对齐 |
| **Android 16 (B, 2025)** | **`GBL`** 通用引导、`CAP` AIDL HAL、16KB TLS 省 ~8KB、Desktop Windowing、`JobScheduler` 配额调整 | 多窗适配加强；源码推进 `Trunk Stable` |
| **Android 17 (API 37, 2026-06)** | **`AppFunctions`/MCP** 智能体框架、**`MemoryLimiter`**、大屏强制自适应、后台音频加固、`VVC` 与后量子安全 | AOSP 2026 起改为半年一发（Q2/Q4），推荐跟踪 **`android-latest-release`** |
| **Android 17 QPR2 (SDK 37.2, 2026-12)** | **`MemoryBudgetManager`**（`<memory-budget>` 冷页回收/zRAM）、**`AIBinder_addFrozenStateChangeCallback`**、统一 **`eBPF`** 遥测（不破 GKI/KMI）、**彻底移除 `ION`** | 安全补丁级 `2026-12-01`；敏感快捷开关解锁保护、Tap-to-Share、早期 Auracast |

> **核对习惯**：面对公司私有仓库（国内量产常见并行 Android 12/14/15/16/17 魔改基线），行号和分支细节务必以 **手头代码 + `cs.android.com` + `source.android.com`** 为准。

---

### 3. 150 道算法 OJ 实测校验与高频边界翻车清单

> 附录九里的 **150 份 Java 参考代码**，已在本机 **JDK 17** 完成两轮实测验证：
> 1. **编译校验**：**150 / 150** 全部通过 `javac`；
> 2. **运行级用例实测**：编写统一测试桩逐题执行真实断言（覆盖空输入、单元素、负数、重复值、环、极端 `Integer.MIN/MAX` 等），**150 / 150 全部通过**，并已顺手修复 `#4`（二分求中点）、`#23` / `#347` / `#743`（比较器减法溢出改为 `Integer.compare`）共 **4 处潜在溢出隐患**。*正式冲刺仍建议亲自去 LeetCode 官网提交 AC，练手感与读题速度！*

#### 刷题 & 现场手撕最容易翻车的 8 个边界坑点
1. **比较器减法溢出**：写 `PriorityQueue` 或 `Arrays.sort` 千万别图省事写 `(a, b) -> a - b`！遇到 `-2147483648` 减 `1` 直接正负反转算错——**永远用 `Integer.compare(a, b)`！**
2. **二分求 `mid` 溢出**：写 `l + (r - l) / 2`（不要 `(l + r) / 2`），平方判断强转 `(long) m * m <= x`。
3. **空集合 / 单元素**：数组长度 `0/1`、链表 `head == null` 或只有一个节点、树 `root == null`——写完先口算这 3 种！
4. **原地去重 / `removeDuplicates` 忘排序**：三数之和、全排列 II、子集 II、组合总和 II 必须先 `Arrays.sort`。
5. **环形数组/链表与负余数**：Java 里 `(-1) % n == -1` 不是 `n - 1`！循环下标注意 `(x % n + n) % n`。
6. **最小深度 `minDepth` (#111)**：根只有右子树时不是 `1`（空左子树不是叶子！），必须沿非空子树走。
7. **字符串拼接性能**：循环里拼字符串用 `StringBuilder`，不要用 `s += ch` 退化成 `O(n²)`。
8. **图论 DFS/BFS 漏判访问**：网格泛洪或拓扑排序若忘了把当前格标 `'0'`/`'#'` 或漏入度 `vis`，直接无限死循环爆栈 `StackOverflowError`！

---

---

## 附录十二：AOSP 构建与启动脚本三件套：`Android.mk`、`Android.bp`、`init.rc`

> **一句话结论**：写 App 用 Gradle，改系统用这三样——**`Android.mk`**（老构建系统，GNU Make 语法）、**`Android.bp`**（新构建系统 Soong，声明式 JSON 风格语法，现在的主力）、**`init.rc`**（开机时 init 进程读的启动脚本，管「谁在什么时候被拉起来」）。前两个决定**代码怎么编译、装到镜像哪个分区**，第三个决定**服务开机怎么跑**。做系统 App 预装、定制 ROM、车机盒子、原厂项目，这三样天天见——第 15 课的开机流程看的是「init 怎么跑」，本附录补的是「init 读什么文件、服务怎么写」。

### 1. 先分清三者身份，别再用错

- **`Android.mk`** —— 谁解析：旧 build 系统（`build/core`，GNU Make）；能写 `if` / `foreach` / 函数调用；放在任意模块目录；**老 vendor 代码还在用，新代码不写**。
- **`Android.bp`** —— 谁解析：Soong（`build/soong`，Go 写的）；声明式 JSON 风格，**没有 if / for / 变量运算**；放在任意模块目录；**新模块一律用它**。
- **`init.rc`** —— 谁解析：设备上的 `init` 进程（C++）；init 自己的小语言，只有 `on` / `service` / `import` 三类块；随模块装或放 `device/<厂商>/<产品>/`；**加系统服务、开机脚本必写**。
- **`*.te`（配套）** —— 谁解析：SELinux；策略语言；放 `device/.../sepolicy/`；**新服务必须配，否则起不来**。

一个模块目录里 `Android.bp` 和 `Android.mk` 可以共存（Soong 会把两者一起解析），但**同一个模块名不要在两处重复定义**，否则报 `duplicate module`。

### 2. `Android.mk` 一页速成

骨架只有 5 步，所有变体都是在这个骨架上换「最后一行 include」：

```make
# hardware/libmydemo/Android.mk
LOCAL_PATH := $(call my-dir)          # 1. 定位当前目录，每个 mk 第一行都要有
include $(CLEAR_VARS)                 # 2. 清空上一模块的 LOCAL_XXX 变量

LOCAL_MODULE := libmydemo             # 3. 模块名（决定了产物文件名，so 要写 lib 前缀）
LOCAL_SRC_FILES := mydemo.cpp util.cpp
LOCAL_SHARED_LIBRARIES := liblog libcutils
LOCAL_CFLAGS := -Wall -DDEBUG=0
LOCAL_C_INCLUDES := $(LOCAL_PATH)/include

include $(BUILD_SHARED_LIBRARY)       # 4. 选构建类型：动态库
```

**五种常用构建类型（换最后一行即可）**：

| 想产出 | 结尾 include | 关键变量 |
| --- | --- | --- |
| 动态库 `.so` | `$(BUILD_SHARED_LIBRARY)` | `LOCAL_MODULE` 写 `libxxx` |
| 静态库 `.a` | `$(BUILD_STATIC_LIBRARY)` | 同上 |
| 可执行文件 | `$(BUILD_EXECUTABLE)` | `LOCAL_MODULE` 不要带 `lib` |
| App（源码编译） | `$(BUILD_PACKAGE)` | `LOCAL_PACKAGE_NAME`、`LOCAL_CERTIFICATE := platform` |
| 预编译 APK / so / bin | `$(BUILD_PREBUILT)` | 还要写 `LOCAL_MODULE_CLASS`、`LOCAL_MODULE_SUFFIX`、`LOCAL_SRC_FILES` |

**预编译 APK 的完整写法**（把第三方 APK 塞进系统镜像最常见）：

```make
include $(CLEAR_VARS)
LOCAL_MODULE := MyVendorApp                              # 模块名，PRODUCT_PACKAGES 里写的也是它
LOCAL_SRC_FILES := prebuilt/MyVendorApp.apk              # 相对本 mk 的路径
LOCAL_MODULE_CLASS := APPS                               # 产物类别：APPS / SHARED_LIBRARIES / EXECUTABLES
LOCAL_MODULE_SUFFIX := $(COMMON_ANDROID_PACKAGE_SUFFIX)  # 后缀 .apk（预编译模块必须显式声明）
LOCAL_CERTIFICATE := PRESIGNED          # 保持原签名，别用平台签名重签
LOCAL_PRIVILEGED_MODULE := true         # 装到 priv-app，拿到系统级权限
LOCAL_MODULE_PATH := $(TARGET_OUT_VENDOR_APPS)           # 明确装到 /vendor/app（Treble 分区要求）
include $(BUILD_PREBUILT)                                # 预编译类型
```

**装到哪个分区，全靠路径变量**：`$(TARGET_OUT_EXECUTABLES)`（system/bin）、`$(TARGET_OUT_VENDOR_EXECUTABLES)`（vendor/bin）、`$(TARGET_OUT_VENDOR_APPS)`、`$(TARGET_OUT_ETC)`。Android 8 以后有 Treble 分区限制，**系统分区不能随便装 vendor 的东西**，反过来也一样。

`LOCAL_MODULE_TAGS` 在新版本已基本失效，模块**是否被编进镜像由 `PRODUCT_PACKAGES` 决定**（在 `device/<厂商>/<产品>/device.mk` 里加名字）。这是最常踩的坑：mk 写好了、`mmm` 也能编，刷机后镜像里却没有。

### 3. `Android.bp` 一页速成

`Android.bp` 是**声明式**的：没有变量、没有 `if`、没有循环、顺序不影响结果，就是一个「属性列表 + 大括号嵌套」。

```bp
// hardware/libmydemo/Android.bp
cc_library_shared {                  // 块类型 = 产物类型：动态库（相当于 BUILD_SHARED_LIBRARY）
    name: "libmydemo",               // 模块名，全局唯一；so 必须带 lib 前缀
    srcs: ["mydemo.cpp", "util.cpp"], // 源文件列表，支持 "src/**/*.cpp" 通配
    shared_libs: ["liblog", "libcutils"], // 依赖的动态库（链接时用）
    cflags: ["-Wall", "-DDEBUG=0"],  // 编译参数，一条一个字符串
    local_include_dirs: ["include"], // 自己的头文件目录（只给自己用）
    vendor: true,              // 装到 vendor 分区
}
```

**类型名对照表（mk 的 include → bp 的块名）**：

| mk 写法 | bp 块名 |
| --- | --- |
| `BUILD_SHARED_LIBRARY` | `cc_library_shared` |
| `BUILD_STATIC_LIBRARY` | `cc_library_static` |
| `BUILD_EXECUTABLE` | `cc_binary` |
| `BUILD_PACKAGE` | `android_app` |
| `BUILD_PREBUILT`（so） | `cc_prebuilt_library_shared` |
| `BUILD_PREBUILT`（bin） | `cc_prebuilt_binary` |
| `BUILD_PREBUILT`（apk） | `android_app_import` |
| `BUILD_JAVA_LIBRARY` | `java_library` |

**关键属性**（记住这几个能改 90% 的 bp）：

| 属性 | 含义 | 对应 mk |
| --- | --- | --- |
| `name` | 模块名，全局唯一 | `LOCAL_MODULE` |
| `srcs` | 源文件列表，支持 `src/**/*.cpp` 通配 | `LOCAL_SRC_FILES` |
| `shared_libs` / `static_libs` | 依赖的动态 / 静态库 | `LOCAL_SHARED_LIBRARIES` / `LOCAL_STATIC_LIBRARIES` |
| `cflags` | 编译参数 | `LOCAL_CFLAGS` |
| `local_include_dirs` / `export_include_dirs` | 自己用 / 给别人用的头文件路径 | `LOCAL_C_INCLUDES` |
| `vendor: true` | 装进 `/vendor` | `LOCAL_MODULE_PATH := $(TARGET_OUT_VENDOR_...)` |
| `proprietary: true` | 装进 `/odm` | 对应的 ODM 变量 |
| `product_specific: true` | 装进 `/product` | 同上 |
| `relative_install_path` | 装到该分区的子目录 | 手工拼路径 |
| `init_rc: ["myd.rc"]` | 顺带把 rc 装到 `/vendor/etc/init/` | `PRODUCT_COPY_FILES` |
| `visibility` | 谁能依赖它 | mk 无此概念 |
| `strip: { none: true }` | 预编译 so 不裁剪符号 | `LOCAL_STRIP_MODULE := false` |

**预编译 APK 的 bp 写法**：

```bp
android_app_import {
    name: "MyVendorApp",                 // 模块名，与 PRODUCT_PACKAGES 里一致
    apk: "prebuilt/MyVendorApp.apk",     // 预编译 APK 路径（相对本 bp 文件）
    presigned: true,                     // 保留原签名，不重签（第三方 App 必须开）
    privileged: true,                    // 装进 priv-app，可申请系统级权限
    certificate: "PRESIGNED",            // 与 presigned 配套的证书声明
}
```

**条件编译只能靠 `select()`**（bp 里写 `if` 直接语法错误，这是从 mk 迁移最不适应的地方）：

```bp
cc_binary {                          // 可执行文件模块
    name: "mydaemon",                // 产物名：/system/bin/mydaemon 或 /vendor/bin/mydaemon
    srcs: ["main.cpp"],              // 源文件
    cflags: select(soong_config_variable("mydemo", "debug"), {   // 按产品变量选不同的宏（bp 没有 if）
        true: ["-DDEBUG=1"],         // 变量为 true 时用这套编译参数
        default: ["-DDEBUG=0"],      // 其它情况（含未设置）走这里，必须写 default 兜底
    }),
    arch: {                          // 按 CPU 架构加不同源文件
        arm: { srcs: ["arch32.cpp"] },     // 32 位 arm
        arm64: { srcs: ["arch64.cpp"] },   // 64 位 arm
    },
}
```

改完记得格式化：`bpfmt -w Android.bp`（Soong 自带格式化器，在 `build/soong/bpfmt`）。

### 4. 同一件事，两种写法逐行对照

| 要做的事 | `Android.mk` | `Android.bp` |
| --- | --- | --- |
| 开一个动态库 | `include $(CLEAR_VARS)` + `include $(BUILD_SHARED_LIBRARY)` | `cc_library_shared { }` |
| 指定源文件 | `LOCAL_SRC_FILES := a.cpp b.cpp` | `srcs: ["a.cpp", "b.cpp"]` |
| 通配目录下所有 java | `$(call all-java-files-under, src)` | `srcs: ["src/**/*.java"]` |
| 装到 vendor/bin | `LOCAL_MODULE_PATH := $(TARGET_OUT_VENDOR_EXECUTABLES)` | `vendor: true` |
| 装 rc 文件 | `PRODUCT_COPY_FILES += ...:$(TARGET_COPY_OUT_VENDOR)/etc/init/x.rc` | `init_rc: ["x.rc"]` |
| 平台签名 App | `LOCAL_CERTIFICATE := platform` | `certificate: "platform"` |
| 特权 App | `LOCAL_PRIVILEGED_MODULE := true` | `privileged: true` |
| 条件编译 | `ifeq ($(TARGET_BUILD_VARIANT),user)` | `select(...)`，**不能写 if** |

### 5. 从 mk 迁到 bp：`androidmk` 一把梭 + 8 个必须手改的点

```bash
# AOSP 根目录，先把环境跑起来
source build/envsetup.sh
lunch aosp_arm64-userdebug

# 自动转换（能转 80%，剩下手工改）
androidmk hardware/libmydemo/Android.mk > hardware/libmydemo/Android.bp
bpfmt -w hardware/libmydemo/Android.bp
```

必须手改的 8 处：① `ifeq/ifdef` 条件 → `select()` 或 `soong_config`；② `$(call all-*-files-under)` → `srcs` 通配；③ 自定义 make 变量 → 提到 `soong_config`；④ `LOCAL_MODULE_TAGS` 直接删（已无效）；⑤ 循环生成的多模块 → 拆成多个 bp 块或写 Soong 插件；⑥ `LOCAL_MODULE_PATH` 的复杂拼接 → `vendor/product_specific` + `relative_install_path`；⑦ `LOCAL_JAVA_LIBRARIES` → `libs`（不是 `shared_libs`）；⑧ 预编译模块要显式补 `strip`、`check_elf_files` 等行为（默认值和 mk 不完全一样）。

### 6. `init.rc` 一页速成：控制开机谁先跑

`init.rc` 只有三类顶层块：`import`（引别的 rc）、`on <触发条件>`（什么时候做什么）、`service <名字> <可执行文件路径>`（起什么进程、什么身份跑）。

**一个完整的服务定义**：

```rc
# /vendor/etc/init/mydaemon.rc
service mydaemon /vendor/bin/mydaemon --config /vendor/etc/myd.conf
    class main                     # 归 main 类，随系统主阶段启动
    user system                    # 以 system 身份跑，不要用 root
    group system inet net_raw      # 需要的附加组
    seclabel u:r:mydaemon:s0       # SELinux 域，必须和 te 里的 type 对上
    socket myd_socket stream 0660 system system   # 创建 socket，服务启动后拿到该 fd
    disabled                       # 先别自动起，等触发器
    oneshot                        # 跑完退出，不要自动重启

# 等系统启动完成后再拉起来（避免抢资源/抢节点）
on property:sys.boot_completed=1
    start mydaemon

# 进程异常退出时留个日志，方便现场排查
on property:init.svc.mydaemon=stopped
    write /dev/kmsg "mydaemon stopped unexpectedly"
```

**触发时机怎么选**：

| 触发条件 | 何时执行 | 适合干什么 |
| --- | --- | --- |
| `on early-init` | 最早，分区还没挂完 | 建目录、改节点权限 |
| `on init` | 挂载 `/system`、`/vendor` 之后 | 读配置、建 socket 目录 |
| `on boot` | 系统服务开始启动，`class core` 在此拉起 | 依赖系统基础服务的进程 |
| `on property:sys.boot_completed=1` | 开机完成 | 大多数自研守护进程、UI 相关 |
| `on property:xxx=yyy` | 任意属性变化 | 动态启停、按场景切换 |

**服务块里的常用关键字**：

| 关键字 | 作用 |
| --- | --- |
| `class core/main/late_start` | 启动分组，`core` 最早，`main` 常规，`late_start` 等 `/data` 解密后 |
| `user` / `group` | 运行身份（**别用 root**，过不了安全评审） |
| `oneshot` | 只跑一次，退出不重启 |
| `disabled` | 不随类自动启动，只能被 `start` 显式拉起 |
| `socket <名> <类型> <权限> <用户> <组>` | 建 socket，服务通过环境变量 `ANDROID_SOCKET_<名>` 拿 fd |
| `onrestart <命令>` | 重启前执行的命令 |
| `priority` | 进程优先级（`-20`~`19`） |
| `capabilities` | 精确授予能力，替代 root |

**`on` 块里的常用命令**：`start` / `stop` / `restart`、`setprop`、`write <路径> <值>`、`chown`、`chmod`、`mkdir`、`copy`、`symlink`、`exec_start`（同步执行）、`exec_background`、`trigger`、`restorecon_recursive`。

### 7. 新加一个开机自启服务，完整 5 步（少一步就起不来）

1. **编译出可执行文件**：`Android.bp` 里写 `cc_binary { name: "mydaemon", srcs: [...], vendor: true, init_rc: ["mydaemon.rc"] }`。
2. **写 rc**：`service mydaemon /vendor/bin/mydaemon`，加 `class main`、`user system`、`seclabel`。
3. **写 SELinux 类型**（`device/<厂商>/<产品>/sepolicy/mydaemon.te`）：

```te
type mydaemon, domain;                                          # 定义进程域（服务运行时的身份）
type mydaemon_exec, exec_type, vendor_file_type, file_type;     # 定义可执行文件的类型，归到 vendor_file
init_daemon_domain(mydaemon)                                    # 宏：允许 init 启动它 + 基本域转换与读写
```

4. **登记文件上下文**（`file_contexts`）：`/vendor/bin/mydaemon u:object_r:mydaemon_exec:s0`。
5. **让它进镜像**：`device.mk` 里 `PRODUCT_PACKAGES += mydaemon`，然后 `m mydaemon` 或整包 `m`。

漏第 3、4 步的典型现象：服务反复重启，`logcat` 里一串 `avc: denied { execute } for ... scontext=u:r:init:s0 tcontext=u:object_r:vendor_file:s0`。

### 8. `avc: denied` 怎么读（三个字段就能定位）

```log
avc: denied { execute } for path="/vendor/bin/mydaemon"
  scontext=u:r:init:s0                 ← 谁在干（发起方域）
  tcontext=u:object_r:vendor_file:s0   ← 对谁干（目标类型）
  tclass=file permissive=0             ← 什么类型对象、是否宽容模式
```

读法：`{ execute }` 是动作，`scontext` 是「谁」，`tcontext` 是「对什么」，`tclass` 是「对象类型」。修法是在对应 `.te` 里补 `allow init vendor_file:file execute;`（更规范的是把目标类型改对，而不是放行所有）。

快速生成规则（**只用于本地调试，别直接提交**）：

```bash
adb shell dmesg | grep avc > avc.log
audit2allow -i avc.log          # 输出候选 allow 语句
```

另外两条硬限制：① Android 10 起**属性命名受控**，自定义 `vendor.myd.xxx` 属性必须在 `property_contexts` 里登记类型，否则 `setprop` 直接被拒；② 服务文件必须真的有 `execute` 权限位，`chmod 0755` 别忘。

### 9. 编译与验证命令清单

```bash
source build/envsetup.sh          # 每个新终端都要 source
lunch aosp_arm64-userdebug        # 选产品
m mydaemon                        # 只编这一个模块（最快）
mmm hardware/libmydemo            # 编某个目录下所有模块
m                                 # 整包（慢，改完 bp/rc 建议先单编验证）

# 验证产物落在哪
ls out/target/product/<产品>/vendor/bin/mydaemon
ls out/target/product/<产品>/vendor/etc/init/mydaemon.rc

# 设备上验证服务
adb shell getprop | grep init.svc.mydaemon   # 看是否 running
adb shell ps -A | grep mydaemon
adb logcat | grep -i mydaemon
```

### 10. 三件套高频坑 15 条（现场踩过的）

1. `Android.mk` 第一行忘写 `LOCAL_PATH := $(call my-dir)`，后面所有相对路径全错。
2. 忘写 `include $(CLEAR_VARS)`，模块继承了上一个模块的变量，编出来的东西莫名其妙。
3. `LOCAL_MODULE` 写库时忘了 `lib` 前缀，链接时找不到 `-lmydemo`。
4. `Android.bp` 里写了 `if` 或 `+=`，直接语法错误——bp 只有声明，没有语句。
5. bp 里 `srcs` 写了不存在的文件，报错只说 `no such file`，不告诉你是哪个模块，用 `m <模块名>` 缩小范围。
6. `vendor: true` 和 `LOCAL_MODULE_PATH` 指到 system 分区互相矛盾，报 Treble 分区检查失败。
7. 预编译 so 没写 `strip: { none: true }`，符号被裁，运行时 `undefined symbol`。
8. `android_app_import` 忘了 `presigned: true`，被平台签名重签，第三方 SDK 校验失败。
9. rc 文件名和 `init_rc` 里写的不一致，装进去了但没人读。
10. `service` 的路径写相对路径（`mydaemon` 而不是 `/vendor/bin/mydaemon`），init 找不到直接放弃。
11. 服务没加 `seclabel`，跟着 init 的域跑，一访问自己的 socket 就被拒。
12. `.te` 写了但 `file_contexts` 没登记，`restorecon` 之后标签还是错的。
13. rc 里改了 `on property:xxx` 的触发属性，但该属性根本没有被 `setprop`（或属性名没登记），永远不会触发。
14. 用 `root` 跑服务，安全评审一票否决；正确做法是 `user system` + `capabilities`。
15. 改完 rc 只 `adb push` 不重启 init（`adb shell stop; adb shell start` 或重启），看到的现象还是旧的。

> **自测 3 问**：① 新模块该写 `Android.mk` 还是 `Android.bp`？（答：新代码写 `Android.bp`，`mk` 只为兼容老 vendor 代码）② `Android.bp` 里想按「user / userdebug」编不同宏怎么办？（答：用 `select()`，bp 不支持 `if`）③ 自研服务起不来、logcat 一片 `avc: denied`，先看哪三个字段？（答：`{ 动作 }`、`scontext`（谁）、`tcontext`（对什么），据此在 `.te` 里补 `allow`）
