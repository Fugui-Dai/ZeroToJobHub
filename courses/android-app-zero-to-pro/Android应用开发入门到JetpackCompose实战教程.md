# Android 应用开发入门到 Jetpack Compose 实战（24 课 + 4 附录）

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
