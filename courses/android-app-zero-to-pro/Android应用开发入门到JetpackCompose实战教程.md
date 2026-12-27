# Android 应用开发零基础到精通与 Jetpack Compose 实战（34 课 + 4 附录）

> **权威官方文档**：[Android Developers 官方中文指南](https://developer.android.com/develop?hl=zh-cn) · [Jetpack Compose 官方教程](https://developer.android.com/compose?hl=zh-cn) · [Android Studio 官网下载](https://developer.android.com/studio?hl=zh-cn) · [Material 3 设计规范](https://m3.material.io/)
>
> **诚实边界说明**：本课覆盖从 **JDK / Android Studio / 传统 XML / 四大组件** 一路到 **Jetpack Compose / 协程 Flow / Room / Retrofit / Paging 3 / Hilt / 测试 / CI / 安全混淆 / 上架合规** 的完整应用开发主线；代码示例按官方公开现代写法撰写并配逐行中文注释，**未在本机 Android Studio / 真机上编译运行**，依赖版本号与商店审核规则以官方最新文档为准。想深入 Framework 源码与系统服务，学完本课后衔接 [《Android Framework 底层》](../android-framework-course/android_framework_course.html) 与 [《Android 自定义 View 精通》](../android-custom-view-course/Android自定义View精通_三大流程_事件分发_Canvas与Compose教程.html)。
>
> **语言衔接**：建议先过一遍 [《Kotlin 零基础到求职》](../kotlin-zero-to-job/Kotlin_零基础到精通与跨平台实战教程.html)；如果你只会 Java 或正在维护老项目，直接对照文末 **附录 C（Kotlin vs Java 双写法）** 与 **附录 D（Gradle 双写法）**。

## 阶段一：环境搭建、项目骨架与四大组件地基（第 1–7 课）

### 第 1 课 `【核心必学】` Android Studio、`JDK`、`AVD` 模拟器与真机 USB 调试
> **大白话类比**：**Android Studio** 是造 App 的全自动工厂，**JDK（Java Development Kit）** 是工厂运转的发动机，**Gradle** 是管原料采购和组装打包的厂长，**AVD（Android Virtual Device）** 是电脑里的虚拟手机，**ADB（Android Debug Bridge）** 是电脑连真机的数据线对讲机。

- **装环境 4 条保命铁律**：
  1. **JDK 版本**：现代 AGP（Android Gradle Plugin 8.x）通常自带或要求 **JDK 17**（在 `Settings → Build, Execution, Deployment → Build Tools → Gradle → Gradle JDK` 中选 Embedded JDK / JetBrains Runtime 17，不要乱用老旧 JDK 8 或未兼容的最新 JDK）。
  2. **路径与缓存**：项目路径**严禁含中文或空格**；Android SDK、AVD 镜像与 Gradle 缓存（设置环境变量 `GRADLE_USER_HOME`）尽量放容量充足的非系统盘（如 `D:\AndroidSDK`、`D:\GradleCache`），单个模拟器镜像就能吃掉 5–10 GB！
  3. **AVD 模拟器**：在 **Device Manager** 新建一台 Pixel 机型，选带 `Google APIs` 的 `x86_64` 系统镜像（Apple Silicon 选 `arm64-v8a`），电脑 BIOS 开启虚拟化（VT-x / AMD-V），否则慢到怀疑人生。
  4. **真机 USB 调试**：手机「设置 → 关于手机」连点 7 次版本号开启开发者选项 → 打开 **USB 调试**（部分国产手机还需开“USB 安装”）→ 插线后点手机屏幕的“允许调试”。

```bash
# 1. 验证电脑已经连上真机或模拟器（状态必须是 device，不能是 unauthorized）
adb devices

# 2. 如果看到 unauthorized，检查手机弹窗点“始终允许”，仍不行就重启 adb 服务
adb kill-server
adb start-server

# 3. 实时只看 Error 级别崩溃日志（排查闪退最快命令）
adb logcat *:E
```

- **常见新手报错**：`SDK location not found` → 在项目根目录新建 `local.properties` 写 `sdk.dir=D\:\\AndroidSDK`；Gradle 拉依赖超时 → 检查网络代理或官方推荐镜像源配置（切记不要复制来源不明的第三方私有仓库）。

### 第 2 课 `【核心必学】` 项目目录、`AndroidManifest.xml` 与 `minSdk / targetSdk`
把 Android Studio 新建的 Empty Activity 工程想象成一栋办公楼：

- `app/src/main/java`（或 `kotlin`）：业务代码所在（`Activity`、`ViewModel`、Compose UI、Repository）。
- `app/src/main/res`：**资源抽屉**（`drawable/` 图片、`mipmap/` 桌面图标、`values/strings.xml` 多语言文案、`values/colors.xml` 配色、`values/themes.xml` 主题、`xml/` 网络安全与 FileProvider 配置）。**铁律：用户看得见的文字一律写进 `strings.xml`**，硬编码中文以后做多语言和暗色适配会非常痛苦。
- `app/build.gradle.kts`：模块“施工清单”（完整双写法见附录 D）：
  - **`compileSdk`**：编译时能调用的最高 Android API 版本（建议跟最新稳定版走）。
  - **`minSdk`**：最低支持哪一代手机系统（如 `minSdk = 24` 表示 Android 7.0 及以上能安装，越低要写的兼容代码越多）。
  - **`targetSdk`**：你承诺**已经按这一代系统的行为变更（权限、通知、后台、Edge-to-Edge）做好适配**。Google Play 与国内主流应用商店每年都会强制上调 `targetSdk` 门槛（具体年份与版本要求以官方最新公告为准）。
- `AndroidManifest.xml`：App 的**户口本**——向系统声明包名、所有组件、权限与深链。

```xml
<!-- app/src/main/AndroidManifest.xml 核心骨架（逐行中文注释） -->
<manifest xmlns:android="http://schemas.android.com/apk/res/android">

    <!-- 声明联网权限（普通权限，无需运行时弹窗，但必须写） -->
    <uses-permission android:name="android.permission.INTERNET" />
    <!-- 声明通知权限（Android 13+ 属于运行时危险权限，还需要代码里弹窗申请） -->
    <uses-permission android:name="android.permission.POST_NOTIFICATIONS" />

    <application
        android:name=".MyApp"
        android:label="@string/app_name"
        android:icon="@mipmap/ic_launcher"
        android:supportsRtl="true"
        android:enableOnBackInvokedCallback="true"
        android:theme="@style/Theme.MyApp">
        <!-- android:exported="true" 在 Android 12+ 上凡含 intent-filter 的组件必须显式写！ -->
        <activity
            android:name=".MainActivity"
            android:exported="true">
            <intent-filter>
                <!-- 告诉系统桌面：这是 App 的启动入口页面 -->
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
    </application>
</manifest>
```

### 第 3 课 `【核心必学】` Activity 生命周期深度直觉（附互动模拟器）
> **大白话类比**：手机内存像一间小公寓，系统随时可能为了腾地方给前台新客人，把你后台休眠的页面直接“清退重建”（包括**旋转横竖屏、切系统语言、切换暗色模式**）。

先把下面互动模拟器里的 5 种场景全部点一遍，彻底记住 **`onCreate → onStart → onResume → onPause → onStop → onDestroy`**（以及配置变更时的重建顺序）：

> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `android_lifecycle_sim`。

- **保命三条记忆法**：
  1. **成对申请、成对释放**：`onCreate` 初始化视图 / `onDestroy` 释放；`onStart` 注册监听 / `onStop` 取消；`onResume` 开相机或动画 / `onPause` 暂停。
  2. **绝不把业务数据存 Activity 普通成员变量**：一转屏 Activity 实例就销毁新建，变量归零！短期 UI 草稿用 `onSaveInstanceState` / `rememberSaveable`，业务数据放 **`ViewModel`**。
  3. **进程被杀（Process Death）**：切后台久了连 `ViewModel` 也会被系统回收！关键表单 ID、当前页状态要配合 **`SavedStateHandle`** 或本地数据库 `Room` 持久化，别只在内存里撑着。

```kotlin
class DemoActivity : AppCompatActivity() {
    override fun onSaveInstanceState(outState: Bundle) {
        super.onSaveInstanceState(outState)
        // 只存极小的基础类型（如当前编辑的草稿 ID / 输入文字），严禁塞大图或大列表（超 1MB 会 TransactionTooLargeException！）
        outState.putString("draft_title", "未保存标题")
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        // 进程重建或转屏后恢复（首次进入时 savedInstanceState 为 null）
        val draft = savedInstanceState?.getString("draft_title")
    }
}
```

### 第 4 课 `【核心必学】` Intent 页面跳转、`Bundle`、`Parcelable` 与深链（Deep Link）
> **大白话类比**：`Intent` 是你寄给系统的“跑腿单”——写明收件人是谁就是**显式 Intent**（跳自己页面），只写“帮我找个能打开网页的 App”就是**隐式 Intent**。

- **传递复杂对象：用 `Parcelable`，不用慢吞吞的 `Serializable`**
  - `Serializable` 靠 Java 反射，开销大；Android 官方首选 `Parcelable`，加上 Kotlin 插件 `kotlin-parcelize` 后只需一个 `@Parcelize` 注解自动生成序列化代码。
  - **大小铁律**：`Intent / Bundle` 走 Binder 事务缓冲区（全进程共享上限约 1MB），**页面间只传轻量 ID（如 `orderId = 1024L`）**，目标页再用 ID 去 `Room` / 接口取完整数据！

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

### 第 5 课 `【核心必学】` 四大组件补齐：`Service`、`BroadcastReceiver` 与 `ContentProvider`
新手常误以为 Android 只有 `Activity`。其实四大组件各司其职——哪怕现代新项目里很多场景被 `WorkManager` 和 `Room` 替代，**面试、老项目维护与系统级开发 100% 会考它们**：

| 组件 | 一句话人话定位 | 典型用途 | 现代替代/注意事项 |
| --- | --- | --- | --- |
| **`Activity`** | 一个能看得见的屏幕窗口 | 登录页、主页、详情页 | 单 Activity + Compose/Fragment 多页面 |
| **`Service`** | 没有界面的后台打工人（**默认仍跑在主线程！**） | 音乐播放、导航、文件下载（前台服务必须挂常驻通知） | 延迟/周期后台任务一律优先 `WorkManager`；Android 14+ 前台服务必须声明 `foregroundServiceType` |
| **`BroadcastReceiver`** | 监听全系统/应用内“大喇叭通知”的耳朵 | 监听网络切换、充电、电量低、开机、定时闹钟 | Android 14+ 动态注册自定义广播**必须传 `RECEIVER_EXPORTED` 或 `RECEIVER_NOT_EXPORTED`** |
| **`ContentProvider`** | 跨 App 安全共享数据的“标准窗口” | 读取系统通讯录、相册、日历，或把自己的数据给别的 App 用 | 普通 App 内部存数据只用 `Room`，不要给自己乱写导出 Provider（容易造成数据泄露！） |

```kotlin
// 1. 动态注册 BroadcastReceiver（Android 14+ 必传导出标志，防止其他 App 恶意伪造广播）
private val netReceiver = object : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        // 铁律：onReceive 跑在主线程，必须在几毫秒内完成，严禁联网或睡线程！
        val action = intent.action
    }
}

override fun onStart() {
    super.onStart()
    val filter = IntentFilter("com.example.ACTION_SYNC_DONE")
    ContextCompat.registerReceiver(
        this, netReceiver, filter, ContextCompat.RECEIVER_NOT_EXPORTED // 仅自己 App 内发广播
    )
}

override fun onStop() {
    super.onStop()
    unregisterReceiver(netReceiver) // 必须成对反注册，否则直接内存泄漏！
}
```

### 第 6 课 `【核心必学】` 运行时权限、分区存储（`Scoped Storage`）与 `FileProvider`
> **合规红线**：相机、定位、麦克风、通讯录、通知等敏感权限**严禁在 App 一启动就打包全要一遍**（Google Play 和国内商店直接拒审！）。正确节奏是：**用户点击相关按钮那一刻 → 解释为什么需要 → 再发起请求 → 优雅处理拒绝和“不再询问”。**

```kotlin
// 1. 使用现代 Activity Result API 申请相机权限（替代已废弃的 onRequestPermissionsResult）
val requestCamera = rememberLauncherForActivityResult(
    contract = ActivityResultContracts.RequestPermission()
) { granted ->
    if (granted) {
        // 授权成功：打开相机逻辑
    } else {
        // 授权被拒：用温和文案说明功能影响，提供“去系统设置开启”按钮
    }
}

// 2. 系统照片选择器 Photo Picker：Android 13+（及兼容库）选相册图片无需申请任何存储权限！
val pickMedia = rememberLauncherForActivityResult(
    contract = ActivityResultContracts.PickVisualMedia()
) { uri ->
    if (uri != null) { /* 拿到临时授权的 content:// Uri，用 Coil 显示或流式读取 */ }
}
// 触发：pickMedia.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly))
```

- **分区存储（`Scoped Storage`，Android 10/11+）**：
  - 你的私有目录 `context.filesDir` / `context.cacheDir` 读写**无需任何权限**，卸载 App 自动清除。
  - **绝不要再硬编码 `/sdcard/xxx.jpg`**！共享媒体走 `MediaStore`，让用户自己选文件走 SAF（`OpenDocument`）。
- **`FileProvider`（Android 7.0+ 共享文件必配）**：以前把 `file:///...` 直接塞进 `Intent` 给微信/相机/安装器会直接抛 **`FileUriExposedException`** 闪退；必须在 `Manifest` 注册 `FileProvider` 并配 `res/xml/file_paths.xml`，生成安全的 `content://` Uri + `FLAG_GRANT_READ_URI_PERMISSION`。

### 第 7 课 `【核心必学】` 线程铁律、`Handler` 认知与 Kotlin 协程（`Coroutine`）实战
> **大白话类比**：主线程（UI 线程）每秒要画 60–120 帧画面，每帧只有 **8–16 毫秒**预算。如果在主线程里等 2 秒网络请求，屏幕冻死，超过 **5 秒** 系统直接弹 **ANR（Application Not Responding）**！

- **老项目里的 `Handler + Looper`**：主线程通过消息队列不断取消息画界面；子线程想改 UI，以前靠 `Handler(Looper.getMainLooper()).post { ... }` 投递回主线程（底层机制详见 [《Android Framework》](../android-framework-course/android_framework_course.html)）。
- **现代首选 Kotlin 协程（`Coroutine`）**：写起来像同步代码一样从上往下读，实际自动切线程、异常可 `try/catch`、**页面销毁自动取消防泄漏**！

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

## 阶段二：传统 XML 体系必修（维护企业老项目，第 8–10 课）

> **为什么学 Compose 还要学 XML？** 因为国内和海外大量存量商业 App 仍有一半以上页面是 XML + `RecyclerView` + `Fragment`；面试官也会考你“老项目和 Compose 怎么共存”。花 3 课看懂原理，进公司立刻不慌！

### 第 8 课 `【核心必学】` XML 常用控件、`ConstraintLayout` 与 `ViewBinding`
- **布局进化**：老式多层嵌套 `LinearLayout` / `RelativeLayout` 会导致重复测量变卡；传统体系首选 **`ConstraintLayout`**（扁平化一层搞定复杂对齐，用 `app:layout_constraintStart_toEndOf`、`0dp` 即 `match_constraint`）。
- **`ViewBinding` 替代 `findViewById`**：在 `build.gradle.kts` 打开 `buildFeatures { viewBinding = true }`，编译期自动生成类型安全的 `ActivityMainBinding`，**绝不会找错 ID 或空指针崩溃**！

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

### 第 9 课 `【核心必学】` 长列表神器：`RecyclerView`、`Adapter` 与 `DiffUtil / ListAdapter`
- **核心原理（回收复用）**：1,000 条数据屏幕一次只放得下 10 行，滑出顶部的 `ViewHolder` 会放进回收池，直接换个数据从底部进来——省内存、极顺滑。
- **别再盲敲 `notifyDataSetChanged()`！** 它会强制刷新全屏所有可见行、丢掉插入删除动画。现代传统列表一律继承 **`ListAdapter<T, VH>(diffCallback)`**，底层用 **`DiffUtil`** 自动算出最小差异局部刷新！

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

### 第 10 课 `【核心必学】` `Fragment` 生命周期、防内存泄漏与经典坑点
- **Fragment 最大头号坑**：Fragment 的**实例寿命比它的 View 寿命长**（放进返回栈时只销毁 View 不销毁 Fragment）！所以 Fragment 里用 `ViewBinding` **必须在 `onDestroyView()` 把 `_binding = null`**，否则视图树整个泄漏在内存里！
- 同样，Fragment 中观察 `Flow / LiveData` 必须用 **`viewLifecycleOwner`** 而不是 `this`！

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

## 阶段三：Jetpack Compose 现代声明式 UI 精通（第 11–17 课）

### 第 11 课 `【核心必学】` 告别繁琐 XML：Jetpack Compose 声明式思维大白话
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

- **给 `@Composable` 的 3 条铁律**：① 可能按任意顺序执行、② 可能并行执行、③ 可能跳过不变的部分。所以**绝不要在函数体里直接发网络请求或改外部全局变量**！

### 第 12 课 `【核心必学】` 三大基础布局积木：`Column / Row / Box` 与 `Modifier` 链式顺序坑
- `Column`（竖排）、`Row`（横排）、`Box`（叠罗汉，做角标/遮罩/居中最常用）。
- **新手必踩坑——`Modifier` 顺序决定一切（从外向内层层包裹）！**
  - `.padding(16.dp).background(Color.Blue)`：先留白再涂蓝（蓝色在里面，**像外边距**）。
  - `.background(Color.Blue).padding(16.dp)`：先涂蓝再留白（蓝色包住留白，**像内边距**）。
  - `.clip(RoundedCornerShape(12.dp)).clickable { }`：点击涟漪会被圆角裁切；反过来写涟漪会溢出成直角！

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

### 第 13 课 `【核心必学】` 状态（State）、`rememberSaveable`、`derivedStateOf` 与状态提升
- **`remember`**：只跨重组保活，**横竖屏一转就重置**。
- **`rememberSaveable`**：额外存进 `Bundle`，**跨转屏和进程重建保活**（基本类型天然支持，复杂对象用 `@Parcelize` 或自定义 `Saver`）。
- **`derivedStateOf`**：当高频变化状态（如 `listState.firstVisibleItemIndex`）只需要算出一个低频结果（如“是否显示回到顶部按钮”）时，包一层 `derivedStateOf` 防止整屏疯狂重组！
- **状态提升（State Hoisting / 单向数据流 UDF）**：**状态往下传（参数），事件往上传（Lambda 回调）**——子组件不私藏状态，才能复用到任何页面、也方便 Preview 和测试。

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

### 第 14 课 `【核心必学】` 长列表不卡顿神器：`LazyColumn`、`LazyRow` 与稳定 `key`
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

### 第 15 课 `【核心必学】` Material 3、暗色模式、Edge-to-Edge、`Predictive Back` 与无障碍
现代上线 App 很容易在这几处被用户骂或被商店提醒：
1. **Material 3 与暗色模式**：使用 `MaterialTheme.colorScheme.surface / onSurface` 语义色，**绝不要写死 `Color.White` 或 `Color.Black`**，否则系统一切暗色模式字直接隐身！
2. **Edge-to-Edge（全面屏沉浸，Android 15+ 默认强制！）**：在 Activity `onCreate` 调 `enableEdgeToEdge()`，用 `Scaffold` **正确消费 `innerPadding`**，否则内容会被顶部状态栏或底部小白条遮住。
3. **Predictive Back（预测性返回手势）**：Android 14/15 侧滑返回时会预览上一页，不要再用老旧重写的 `onBackPressed()`，改用 `BackHandler` 与 `android:enableOnBackInvokedCallback="true"`。
4. **无障碍（TalkBack / 大字号）**：所有有意义的图标按钮必写 **`contentDescription = "删除任务"`**；点击热区至少 **`48.dp × 48.dp`**；字号一律用 **`sp`** 别用 `dp`，这样老人调大系统字体不会截断！

```kotlin
Scaffold(
    topBar = { TopAppBar(title = { Text(stringResource(R.string.app_name)) }) },
    contentWindowInsets = WindowInsets.safeDrawing // 避开刘海/状态栏/手势条/软键盘
) { innerPadding ->
    // 必须把 innerPadding 传给内容容器！
    Box(Modifier.fillMaxSize().padding(innerPadding)) { /* 页面内容 */ }
}
```

### 第 16 课 `【核心必学】` Compose 副作用全家桶与防死循环
- **`LaunchedEffect(key)`**：进组合或 `key` 变化时启动协程，离开组合自动取消（适合一次性加载、监听 `Snackbar`、倒计时）。
- **`DisposableEffect(key)`**：需要**手动清理资源**时用（注册/反注册传感器、广播、播放器回调），末尾必写 `onDispose { ... }`。
- **`SideEffect`**：**每次成功重组后**同步非 Compose 状态（如更新日志埋点、第三方库属性）。
- **`rememberUpdatedState(callback)`**：在长期运行的 `LaunchedEffect(Unit)` 里安全拿到最新的回调引用，避免读到旧闭包！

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

### 第 17 课 `【核心必学】` Navigation Compose 类型安全路由与返回栈管理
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

- **底部 Tab 切换保活标准写法**：`navController.navigate(tab) { popUpTo(navController.graph.findStartDestination().id) { saveState = true }; launchSingleTop = true; restoreState = true }`，切来切去不重绘、不堆满返回栈！

---

## 阶段四：状态管理、网络、存储、分页与系统交互（第 18–25 课）

### 第 18 课 `【核心必学】` `ViewModel` + `StateFlow` + `SharedFlow`（附 `LiveData` 老项目对照）
- **持续状态用 `StateFlow`**（如 loading / 列表 / 错误文案，永远有当前值、自带防抖去重）；
- **一次性事件用 `SharedFlow` / `Channel`**（如弹 Toast、跳登录页——用 `StateFlow` 弹 Toast 会导致旋转屏幕又弹一次！）；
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

### 第 19 课 `【核心必学】` 网络层实战：`OkHttp` + `Retrofit` + `Kotlinx Serialization`（附 `Gson` 对照）
- 为什么推荐 `Kotlinx Serialization` 替代老 `Gson`？**`Gson` 靠反射，遇到 Kotlin 非空字段后端返 `null` 会悄悄塞进 `null` 等你崩溃**；`Kotlinx Serialization` 在编译期生成解析代码、严格遵守 Kotlin 可空类型！
- 生产必配 4 件套：**超时时间**、**鉴权拦截器（`Interceptor`）**、**无感刷新 Token（`Authenticator`）**、**仅 Debug 构建打印 `HttpLoggingInterceptor`**（Release 严禁打印 Token/密码到 Logcat！）。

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

### 第 20 课 `【核心必学】` 图片加载：`Coil 3` 异步解码、降采样与缓存
永远别直接 `BitmapFactory.decodeFile()` 把手机拍的 4000×3000 原图塞进小头像（一张未压缩 `ARGB_8888` 就占 `4000×3000×4 ≈ 48MB` 内存，几张直接 **`OutOfMemoryError`**！）。

```kotlin
AsyncImage(
    model = ImageRequest.Builder(LocalContext.current)
        .data(imageUrl)
        .crossfade(true)          // 淡入过渡，减少闪烁
        .build(),                 // Coil 自动按控件实际像素尺寸降采样 + 内存/磁盘双层缓存
    contentDescription = "商品封面图", // 无障碍描述别漏！
    contentScale = ContentScale.Crop,
    modifier = Modifier.size(96.dp).clip(RoundedCornerShape(12.dp))
)
```

### 第 21 课 `【核心必学】` 本地存储：`Preferences DataStore` 与 `Room`（含数据库迁移）
- **轻量配置（深浅色、开关、引导页已读）**：用基于协程/Flow 的 **`Preferences DataStore`**，彻底告别易卡主线程且可能丢数据的 `SharedPreferences`。
- **结构化业务数据**：用 **`Room`**（编译期校验 SQL 语法！DAO 直接返回 `Flow<List<TaskEntity>>`，数据库一改 UI 自动刷新！）。
- **保命警告——上线后改表结构必须写 `Migration`！** 千万别在正式版图省事打开 `fallbackToDestructiveMigration()`——否则用户一升级 App，本地所有记账/笔记数据瞬间被清空！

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

### 第 22 课 `【核心必学】` 大数据分页加载：`Paging 3` 入门
当接口一次可能返回几千/几万条记录（商品流、动态、聊天记录）时，别手写一堆 `page / isLoading / hasMore / 防抖` 变量——用官方 **`Paging 3`** 接管滑动触发下一页、错误重试与 `RemoteMediator` 本地缓存！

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
// Compose 中：val lazyItems = viewModel.pagerFlow.collectAsLazyPagingItems()
```

### 第 23 课 `【进阶精通】` 离线优先（`Offline-First`）架构与单一数据源（SSOT）
> **大白话类比**：用户坐地铁进隧道点开 App，如果屏幕转圈圈等 10 秒接口返回“网络错误”，体验极差。**离线优先** = **先 0ms 读本地 `Room` 立刻出画面（SSOT 单一数据源）→ 后台静默请求接口 → 结果写回 `Room` → `Flow` 自动刷新界面！**

- **写操作同样抗弱网**：用户新建/修改任务时，先写进本地 `Room`（标记 `syncStatus = PENDING`），立刻给用户成功反馈；再由 **`WorkManager`** 在检测到有网时后台补传服务器，并配合服务端**幂等键（`clientRequestId`）**防止弱网重传插两条重复数据！

### 第 24 课 `【进阶精通】` 通知渠道（`NotificationChannel`）与后台任务 `WorkManager`
1. **通知渠道（Android 8.0+ 必建！）**：不先建 Channel 直接发通知会静默失败、啥也不弹！Android 13+ 还要先申请 `POST_NOTIFICATIONS` 运行时权限。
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

### 第 25 课 `【进阶精通】` 依赖注入（`Hilt`）与分层架构（对比 `Dagger / Koin`）
> **大白话类比**：不要让厨师（`ViewModel`）每次做菜都自己跑出去种菜养猪（到处 `new Retrofit()`、`Room.databaseBuilder()`）；由专门的供应链管家（**依赖注入框架**）统一配好原料递进来——这样写单元测试时才能轻松把真接口换成假 Mock！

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

## 阶段五：性能排障、测试、安全、CI 与上架发布（第 26–33 课）

### 第 26 课 `【进阶精通】` 性能与崩溃排障：`ANR`、`OOM`、`Profiler`、`LeakCanary`、`StrictMode`
| 排查神器 | 专治什么病 | 现场怎么用 |
| --- | --- | --- |
| **`LeakCanary`** | Activity / Fragment 内存泄漏 | 只需 `debugImplementation(...)` 一行依赖，零代码自动弹泄漏引用链！（头号元凶：把短命 `Activity Context` 塞进单例/长协程，应改用 `applicationContext`） |
| **`StrictMode`** | 开发期悄悄在主线程读写磁盘/网络 | 在 Debug 版 `Application.onCreate()` 开启 `detectAll().penaltyLog()`，一踩线立刻在 Logcat 告警 |
| **`Android Studio Profiler`** | 掉帧卡顿、CPU 飙升、内存抖动 | 录一段滑动/操作，看火焰图找出耗时最长的函数和频繁 GC 分配 |
| **`Layout Inspector`** | Compose 无效疯狂重组 | 开启 Recomposition Counts，一眼揪出输入 1 个字就重组 50 次的列表项，给参数加 `@Immutable` / 不可变集合 |
| **`ANR` 排查** | 主线程卡超 5 秒 | 看 `/data/anr/traces.txt` 或 Google Play Vitals 中 `main` 线程卡在哪一把锁或 I/O 调用上 |

### 第 27 课 `【进阶精通】` 启动加速与流畅度进阶：`Baseline Profile` 与包体优化
- **`Baseline Profile`（基准配置文件）**：App 首次安装启动时，ART 虚拟机默认需要“边解释跑边攒热点再 JIT 编译”，冷启动和首次滑动会明显发涩；把启动和关键列表滑动路径录制成 **Baseline Profile** 随 APK/AAB 打包，系统在安装时就提前 AOT 编译好热点代码，官方典型收益可明显缩短冷启动和减少首滑掉帧（具体收益因项目而异，需 Macrobenchmark 实测）。
- **包体瘦身三板斧**：① 位图转 `WebP` / 矢量图 `VectorDrawable`；② 开 R8 代码压缩和资源收缩（见第 30 课）；③ `resConfigs("zh", "en")` 裁掉不需要的多语言资源。

### 第 28 课 `【进阶精通】` 兼容传统 View 与自定义绘制衔接
- **老 XML 里嵌 Compose**：放 `<androidx.compose.ui.platform.ComposeView>`，调用 `setContent { MyTheme { ... } }`（Fragment 中记得配合 `ViewCompositionStrategy.DisposeOnViewTreeLifecycleDestroyed` 防泄漏！）。
- **Compose 里嵌地图 / `WebView` / 视频**：用 `AndroidView(factory = { WebView(it) }, update = { ... })`。
- **进阶路线**：需要深入三大测量布局绘制流程、事件分发冲突与 `Canvas` 炫酷自绘，直接衔接 [《Android 自定义 View 精通》](../android-custom-view-course/Android自定义View精通_三大流程_事件分发_Canvas与Compose教程.html)。

### 第 29 课 `【进阶精通】` 自动化测试三层：`JUnit`、`Compose Testing` 与 `Espresso`
- **金字塔原则**：底盘多写毫秒级 **`JUnit` 单元测试**（跑在 JVM 无需手机，测 `ViewModel`、`Repository`、日期/金额计算与 `StateFlow`）；中层写关键流程 **`Compose Testing`** UI 测试；老 XML 页面用 **`Espresso`**；少量端到端冒烟验证。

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

### 第 30 课 `【进阶精通】` 移动安全底线：HTTPS、`R8 / ProGuard` 混淆与 `mapping.txt`
- **安全三条红线**：① **严禁硬编码服务端私密 API Key / AK-SK 到 `BuildConfig` 或代码**（反编译 `jadx` 3 秒全看光！敏感接口一律走自己后端中转鉴权）；② 正式版禁用明文 HTTP（在 `network_security_config.xml` 设 `cleartextTrafficPermitted="false"`）；③ WebView 默认关闭非必要 `JS` 桥接与本地文件访问。
- **R8 代码混淆瘦身**：在 `release` 构建开启 `isMinifyEnabled = true`、`isShrinkResources = true`（注意：用了反射/Gson 的数据类必须加 `@Keep` 或 ProGuard `-keep` 规则，否则正式包解析全变空值闪退！）。
- **`mapping.txt` 保命存档**：每次发版产生的混淆映射表必须归档上传至崩溃监控平台（如 Crashlytics / Sentry），否则线上报错堆栈全是 `a.b.c()` 根本看不懂！

### 第 31 课 `【进阶精通】` 签名密钥（`Keystore`）安全保管与正式包（`AAB / APK`）构建
- **保命警告**：签名证书 `.jks / .keystore` 与密码**绝不能提交到 Git**，必须**加密冷备份 2 份**（一旦丢失，永远无法给线上已发布 App 推送覆盖更新！Google Play 强烈建议开启 Play App Signing）。
- **`AAB` vs `APK`**：Google Play 上架强制提交 **`AAB`（Android App Bundle）**（商店按用户手机 CPU/屏幕密度下发瘦身切片）；国内应用商店与官网直装通常需要 **`APK`**，并用 **`productFlavors`** 区分多渠道或开发/测试/生产环境（完整 Gradle 写法见附录 D）。

### 第 32 课 `【进阶精通】` `GitHub Actions` CI 自动化流水线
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

### 第 33 课 `【进阶精通】` 上架合规清单：`Google Play` 与国内应用商店隐私红线
写完代码不代表能过审！以下是真实拒审高频区（**每年政策有变动，以官方最新审核文档为准**）：
1. **隐私政策“同意前零收集”**：用户未主动点击“同意隐私协议”前，**严禁初始化任何会读取设备 ID / OAID / 定位 / 安装列表的第三方 SDK**（如统计、广告、推送）！
2. **权限最小化与场景说明**：每个危险权限必须有明晰业务场景；不要为了“以后可能用”提前申请。
3. **账号注销与数据删除**：只要有注册登录功能，App 内必须提供方便可达的**注销账号入口**。
4. **`Target SDK` 与合规披露**：跟进官方年度 `Target SDK` 要求；Google Play 需填写《数据安全表单》，国内商店需准备软件著作权 / ICP App 备案 / 第三方 SDK 清单与隐私政策链接。

---

## 阶段六：综合毕业实战（第 34 课）

### 第 34 课 `【通关实战】` 独立开发并真机运行「离线优先个人记账 / 任务 App」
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

完成后，你已经真正打通了现代 Android 应用开发全链路！接下来可根据方向冲刺 [《Android 自定义 View 精通》](../android-custom-view-course/Android自定义View精通_三大流程_事件分发_Canvas与Compose教程.html)、[《Android Framework 底层源码》](../android-framework-course/android_framework_course.html) 或 [《JNI / NDK》](../jni-ndk-course/JNI与Android_NDK跨语言原生开发教程.html)。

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

三条硬规则：① `jvmTarget` 与 `sourceCompatibility` 必须同一版本；② Kotlin 代码的注解处理器用 `ksp`/`kapt`，不能写 `annotationProcessor`；③ `core-ktx`、`activity-ktx` 这类 `-ktx` 包只是给 Kotlin 的语法糖，Java 项目不必引入。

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
