# Jetpack Compose 现代声明式 UI 实战

> **定位与前置**：本课独立承接移动端的 **Jetpack Compose** 现代声明式 UI 体系（已从《Android 应用开发（43 课）》基础课中拆分独立）。开始前建议已具备 [《Kotlin 零基础》](../kotlin-zero-to-job/Kotlin_零基础到精通与跨平台实战教程.html) 与 [《Android 应用开发（43 课）》](../android-app-zero-to-pro/Android应用开发入门到JetpackCompose实战教程.html) 基础（`Activity`、`ViewModel`、协程、`Flow`）。


## 第一部分：Compose 声明式基础、布局、状态与导航

### 第 1 课 告别繁琐 XML：Jetpack Compose 声明式思维大白话

零基础导读：Jetpack Compose 用可组合函数描述界面，状态变化触发重组，Modifier、列表、副作用、导航与自定义布局共同组织应用。它像一座按新状态重排的舞台，演员的台词和灯光写在同一张舞台指令里；导演不必手动移动每把椅子，但状态放错地方仍会重复搭景。

列表筛选词提升到屏幕层，滚动列表用稳定项键；副作用随进入和离开正确启动取消，导航参数先验证，再根据输入变化观察重组范围。重组不是每次重画整屏，也不必完全避免；在重组里发请求、捕获会变对象或用不稳定键，才是重复任务、闪烁与卡顿的常见来源。

> **大白话类比**：传统 XML 像“自己手动擦黑板改数字（`textView.text = ...`）”，漏改一处界面就不同步；**Jetpack Compose** 像 **Excel 公式**，你只管描述 `UI = f(State)`，只要数据 `State` 变了，Compose 编译器会自动只重绘变化的那一小块屏幕（这个过程叫 **重组 Recomposition**）。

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

### 第 2 课 三大基础布局积木：`Column / Row / Box` 与 `Modifier` 链式顺序坑
- `Column`（竖排）、`Row`（横排）、`Box`（叠罗汉，做角标/遮罩/居中最常用）。
- **新手必踩坑，`Modifier` 顺序决定一切（从外向内层层包裹）！**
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

### 第 3 课 状态（State）、`rememberSaveable`、`derivedStateOf` 与状态提升
- **`remember`**：只跨重组保活，**横竖屏一转就重置**。
- **`rememberSaveable`**：额外存进 `Bundle`，**跨转屏和进程重建保活**（基本类型天然支持，复杂对象用 `@Parcelize` 或自定义 `Saver`）。
- **`derivedStateOf`**：当高频变化状态（如 `listState.firstVisibleItemIndex`）只需要算出一个低频结果（如“是否显示回到顶部按钮”）时，包一层 `derivedStateOf` 防止整屏疯狂重组。
- **状态提升（State Hoisting / 单向数据流 UDF）**：**状态往下传（参数），事件往上传（Lambda 回调）**，子组件不私藏状态，才能复用到任何页面、也方便 Preview 和测试。

| 存储方式 | 跨重组 | 跨横竖屏旋转 | 跨进程被杀重建（Process Death）；适合存什么 |
| :--- | :--- | :--- | :--- |
| `remember` | ✅ | ❌ | ❌；临时动画态、展开/收起开关 |
| `rememberSaveable` | ✅ | ✅ | ✅（`< 500KB`）；输入框草稿、选中 Tab、弹窗状态 |
| `ViewModel` + `StateFlow` | ✅ | ✅ | ❌（须配合 `SavedStateHandle`）；页面完整业务状态、网络结果 |
| `SavedStateHandle` | ✅ | ✅ | ✅（`< 500KB`）；路由 ID、筛选词、表单草稿键 |
| `Room` / `DataStore` | ✅ | ✅ | ✅（永久）；业务数据、长文本草稿、用户设置 |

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

### 第 4 课 Compose 长列表：`LazyColumn`、`LazyRow` 与稳定 `key`
1, 000 条列表绝不能用 `Column + verticalScroll`（一次创建 1, 000 个节点直接卡死/爆内存）。
用 **`LazyColumn`** 按需只渲染屏幕可见项，
并传入唯一且稳定的 **`key`** 与 **`contentType`**（多种卡片混排时大幅提升复用效率）：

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

### 第 5 课 Material 3、暗色模式、Edge-to-Edge、`Predictive Back` 与无障碍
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

### 第 6 课 Compose 副作用全家桶与防死循环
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

### 第 7 课 Navigation Compose 类型安全路由与返回栈管理
现代 Navigation Compose（2.8+）支持配合 `Kotlinx Serialization` 写*

*类型安全路由， 彻底告别手拼字符串 `"detail/${id}"` 拼错闪退：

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

## 第二部分：Compose 自定义布局、Canvas 绘制与手势

### 第 8 课 Compose `Layout` 自定义容器（自带“只测量一次”铁律！）
- 传统 View 里 `LinearLayout(weight)` 或 `RelativeLayout` 嵌套深了会触发“二次测量指数爆炸”（嵌套 6 层测 `2⁶ = 64` 次）。

**Jetpack Compose** 立下铁律：

**每个子项单次布局最多只能 `measure()` 一次**，违者直接抛异常！而且自定义容器不用写 3 个构造器和 `LayoutParams`，15 行 Kotlin 搞定：

而且自定义容器不用写 3 个构造器和 `LayoutParams`，15 行 Kotlin 搞定：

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

### 第 9 课 Compose `Canvas` + `drawWithCache`（别每帧重建 `Path/Brush`）
Compose 里自绘图形非常清爽：

没有繁琐继承、没有 `attrs.xml`，自带 `dp.toPx()` 和状态驱动重绘。

简单图形用 **`Canvas(modifier)`**；简单图形用 **`Canvas(modifier)`**；复杂路径与渐变请搭配 *

*`Modifier.drawWithCache`**，它像 `onSizeChanged()`，**只在尺寸或依赖变化时重建 `Path / Brush`，动画每帧零分配复用！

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
- **新手踩坑点**：① 在 `Canvas { ... }` 里面读取一个高频动画 `State` 时，把动画值直接当参数传进了外层 `@Composable` 函数，导致每次数值变化触发整个函数**重组（Recomposition）**，正确做法是传 Lambda `progressProvider: () -> Float`，只在最内层绘制阶段读取，彻底跳过重组和布局阶段，帧率飙满。

### 第 10 课 Compose `pointerInput` 手势协程与 `SubcomposeLayout`
传统 View 写拖拽或双击要散落在 `DOWN / MOVE / UP / CANCEL` 四个分支里维护一堆标志位。

Compose 把手势改造成了线性协程 **`Modifier.pointerInput`**：

按顺序“等按下 → 监听移动并消费 → 等抬起”，可读性大幅提升！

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
- **新手踩坑点**：`pointerInput(Unit)` 的 key 传死成 `Unit`，却在闭包里面捕获了会变化的普通外部状态参数，结果闭包里一直读到的是第一次渲染时的陈旧旧值，要么把该状态传作 `pointerInput(stateKey)` 的 key，要么用 `rememberUpdatedState` 包装。

### 第 11 课 Compose 综合实战：可交互圆环仪表盘 + 签名板
大厂 Android 面试最看重“双栈通吃”，老项目里一堆 View 体系代码你能修能写，新模块里 Jetpack Compose 自定义绘制与手势你能优雅落地！
亲手完成这套双栈对照毕业项目，把 25 课全部知识点一次炼成肌肉记忆：

**双栈毕业作品 6 项硬核验收清单**：
1. **传统 View 版圆环仪表盘**：继承 `View`，用 `attrs.xml` 暴露颜色/线宽，`onMeasure` 用 `resolveSize` 完美支持 `wrap_content` 与 `padding`，`onSizeChanged` 预分配 `RectF` 与 `SweepGradient`，`FontMetrics` 精确基线居中画数值，`onDetachedFromWindow` 安全取消 `ValueAnimator`，`onDraw` 零对象分配；
2. **传统 View 版手写签名板**：放进外层竖向 `ScrollView` 中，落笔签字时用内部拦截法 `requestDisallowInterceptTouchEvent(true)` 丝滑不抢滑，`ACTION_CANCEL` 正确收尾；
3. **Compose 版圆环仪表盘 + 签名板**：用 `drawWithCache` 缓存画刷、`progressProvider: () -> Float` Lambda 延迟读取跳过重组、`pointerInput + detectDragGestures` 捕获签名轨迹并 `consume()` 防冲突；
4. **终极体检**：打开 Android Studio **Layout Inspector** 验证真实边界与层级，打开 **Debug GPU Overdraw** 确认无大面积深红，在横竖屏旋转与系统大字体下全程稳稳 60/120fps！
- **新手踩坑点**：做签名板时每来一个 `MOVE` 点就用 `lineTo` 画折线，快速甩笔签字全是难看的尖角锯齿，用相邻两点的中点做 **`quadTo` 二阶贝塞尔曲线平滑插值**，立刻写出书法级丝滑笔迹。

#### 1. Compose 仪表盘与签名板：核心要点与使用条件

**做什么**：拖动画布时签名线与圆环同步刷新，证明手势采集、状态更新和画布绘制三条链路都已接通。

最低基线：Android Studio 当前稳定版、Kotlin 2.0+、Jetpack Compose BOM（以项目实际锁定的稳定版为准）。先建文件：

先建文件：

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

在支持 Compose Preview 的 Android Studio 版本里打开预览，或在真机可调试包中把 `GaugeSignatureDemo()` 放进 `setContent`。**预期输出**：

蓝色进度停在 `72%` 位置； 从画布左侧拖到右侧，黑色签名字迹连续跟随；外侧列表可以正常滚动，落笔期间不会被抢事件。

**预期输出**：蓝色进度停在 `72%` 位置；从画布左侧拖到右侧，黑色签名字迹连续跟随；外侧列表可以正常滚动，落笔期间不会被抢事件。

**真实报错与修法**：若导出预览位图时尺寸仍为 0，会看到 `java.lang.IllegalArgumentException: width and height must be > 0`。原因是在 `onSizeChanged

` 前就按 `measuredWidth` 创建 `Bitmap`；修法是在导出函数第一行写 `if (width <=

0 || height <= 0) error("等待布局完成")`，且只在 `sizeChanged` 后触发导出。

原因是在 `onSizeChanged` 前就按 `measuredWidth` 创建 `Bitmap`；**真实报错与修法**：

若导出预览位图时尺寸仍为 0，会看到 `java.lang.IllegalArgumentException: width and height must be > 0`。原因是在 `onSizeChanged

` 前就按 `measuredWidth` 创建 `Bitmap`；修法是在导出函数第一行写 `if (width <=

0 || height <= 0) error("等待布局完成")`，且只在 `sizeChanged` 后触发导出。



### 第 12 课 Compose 深度原理与 Navigation 3

- **为什么同样代码有的列表丝滑 120fps，有的卡成 PPT？**
  - **稳定性机制**：Compose 编译器把参数分为稳定（基本类型、`String`、`@Immutable`、不可变集合 `kotlinx.collections.immutable`）和不稳定（普通 `List`、`var` 数据类）。启用 **`Strong Skipping Mode`** 后，即使含不稳定参数也可按实例引用相等跳过重组，但若每次父组件都新建 `listOf(...)` 或非记忆化 Lambda，仍会反复触发子项重算。
  - **科学排查**：打开 `composeCompiler { reportsDestination = ... }` 导出 **Compose Compiler Metrics**，一眼找出所有 `restartable skippable` 失败的 Composable。
- **高级布局与交互动效组件**：
  - **`SharedTransitionLayout` + `LookaheadScope`**：两行代码做出列表卡片飞进详情页的丝滑**共享元素转场**；
  - **`HorizontalPager`**： 原生手势跟手轮播与底部抽屉（别再手搓嵌套 `Dialog` 模拟底部弹窗）；
  - **`ModalBottomSheet`**： 原生手势跟手轮播与底部抽屉（别再手搓嵌套 `Dialog` 模拟底部弹窗）；
  - **`NestedScrollConnection`**：实现顶部折叠搜索栏、下拉联动吸顶动画；
  - **`CompositionLocal`**：只用于主题色、字体、密度等横切全局依赖，**绝不要拿 `CompositionLocal` 偷渡 `ViewModel` 或业务状态**（会把依赖关系藏进黑盒，彻底毁掉可测性）；
  - **`snapshotFlow`**： 把 `LazyListState` 转成 Flow 做埋点防抖、异步加载独立状态、跨容器无损搬运视频播放器等重状态组件。
  - **`produceState`**： 把 `LazyListState` 转成 Flow 做埋点防抖、异步加载独立状态、跨容器无损搬运视频播放器等重状态组件。
  - **`movableContentOf`**： 把 `LazyListState` 转成 Flow 做埋点防抖、异步加载独立状态、跨容器无损搬运视频播放器等重状态组件。

#### 1. Navigation 3（状态驱动返回栈新范式）

- **`Navigation 3`（2026 状态驱动返回栈新范式）**：
  - 区别于老版把返回栈黑盒关在 `NavController` 里，`Navigation 3` 把返回栈交还给你自己持有（`rememberNavBackStack()` / `SnapshotStateList<NavKey>`），配合 `@Serializable` 强类型路由键、`NavDisplay` + `entryProvider`，天然兼容自适应分栏与 Compose Multiplatform。
