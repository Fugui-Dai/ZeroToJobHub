# Android 自定义 View 精通：三大流程 / 事件分发 / Canvas / Compose

> **官方权威文档直链**（适配基线：`Android SDK 35+ · Kotlin · Jetpack Compose` · 核验 `2026-12`）：[Android 自定义视图组件](https://developer.android.com/develop/ui/views/layout/custom-views/create-view) · [Android 触摸事件管理](https://developer.android.com/develop/ui/views/touch-and-input/gestures/viewgroup) · [Compose 自定义布局](https://developer.android.com/develop/ui/compose/layouts/custom) · [Compose Graphics / Canvas](https://developer.android.com/develop/ui/compose/graphics/draw/overview)

> **前置与定位**：紧接 [《Android 基础与 Framework》](../android-framework-course/android_framework_course.html) 与 [《Kotlin 零基础》](../kotlin-zero-to-job/Kotlin_零基础到精通与跨平台实战教程.html)。系统控件画不出酷炫仪表盘、手势签名板、瀑布流、弹性下拉刷新？吃透本课，传统 **View 体系** 和现代 **Jetpack Compose 自定义绘制/布局** 一把通吃！

## 阶段一：自定义 View 分类与三大核心流程（第 1–7 课）

### 第 1 课 `【核心必学】` 4 种自定义路线怎么选？
1. **继承现有控件**（如带清空按钮的 `EditText`）；
2. **组合控件**（继承 `ConstraintLayout` / `FrameLayout` 拼 XML/代码）；
3. **自绘控件**（继承 `View` 重写 `onMeasure` + `onDraw`，如仪表盘/波形/折线图）；
4. **自定义容器**（继承 `ViewGroup` 重写 `onMeasure` + `onLayout`，如流式标签 `FlowLayout`！）。

### 第 2 课 `【核心必学】` 坐标系、`padding` vs `margin` 与 `dp / sp` 换算
Android 屏幕原点在左上角（Y 轴向下！）；记住铁律：**`margin` 由父容器 `ViewGroup` 负责计算，`padding` 必须由你自己的 `View` 在 `onMeasure` 和 `onDraw` 里亲自减去！**（新手忘减 `padding` 必画歪！）

### 第 3 课 `【核心必学】` 彻底吃透 `MeasureSpec`（高 2 位 Mode + 低 30 位 Size）
- **`EXACTLY`**：父容器定死精确值（`match_parent` 且父定宽，或写死 `100dp`）；
- **`AT_MOST`**：不超过上限（`wrap_content` 常用！）；
- **`UNSPECIFIED`**：不限制（常见于 `ScrollView` / `RecyclerView` 测量子项！）。

### 第 4 课 `【核心必学】` 交互推演：`MeasureSpec` 计算 & 触摸事件 U 型分发模拟器
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `android_measurespec_lab`。

### 第 5 课 `【核心必学】` **头号经典坑：`wrap_content` 居然表现得像 `match_parent`！**
View 默认 `onMeasure()` 对 `AT_MOST` 和 `EXACTLY` 一视同仁全用了 `specSize`！重写时**必须自己处理 `AT_MOST` 并配合 `resolveSize()` 返回真实内容宽高**！
```kotlin
override fun onMeasure(widthMeasureSpec: Int, heightMeasureSpec: Int) {
    val desiredW = (contentWidth + paddingLeft + paddingRight)
    val desiredH = (contentHeight + paddingTop + paddingBottom)
    setMeasuredDimension(
        resolveSize(desiredW, widthMeasureSpec),
        resolveSize(desiredH, heightMeasureSpec)
    )
}
```

### 第 6 课 `【核心必学】` `onLayout` 摆放子 View 与自定义 `LayoutParams`
写一个流式换行 `FlowLayout`：遍历子 View（跳过 `View.GONE`！）→ 先调 `measureChildWithMargins()` → 记录每行宽度超限就换行 → 最后在 `onLayout()` 里给每个子 View 调用 **`child.layout(l, t, r, b)`**！

### 第 7 课 `【核心必学】` 构造器、`attrs.xml` 自定义属性与 `typedArray.recycle()`
在 `res/values/attrs.xml` 声明 `declare-styleable`，Kotlin 中读取后**务必用 `.use { ... }`（或 `recycle()`）释放池对象！**

## 阶段二：Canvas、Paint、Path 与文字基线精绘（第 8–14 课）

### 第 8 课 `【核心必学】` **铁律：严禁在 `onDraw()` 里 `new Paint()` / `new Path()` / `decodeBitmap()`！**
手机 120Hz 刷新意味着 **`onDraw()` 每秒最多跑 120 次**！每帧创建对象会瞬间触发频繁 GC 掉帧卡成幻灯片——全部在初始化或 `onSizeChanged()` 里预创建复用！

### 第 9 课 `【核心必学】` `Paint` 常用核心属性（抗锯齿、线帽、虚线、着色器 Shader）
常开 `Paint(Paint.ANTI_ALIAS_FLAG)`；用 `LinearGradient` / `SweepGradient` 画出渐变圆环进度条，用 `CornerPathEffect` 或 `DashPathEffect` 做圆角虚线！

### 第 10 课 `【核心必学】` `Path`、`PathMeasure` 与炫酷轨迹进度动画
用 `PathMeasure(path, false).getSegment(start, stop, dst, true)` 轻松写出“心电图/勾号/跑道加载”动态描绘动画！（记得硬件加速旧版本兼容性：`dst.lineTo(0f, 0f)` 小坑）。

### 第 11 课 `【核心必学】` **文字垂直居中永远别用 `height / 2`！算准 `FontMetrics` 基线！**
```kotlin
val fm = textPaint.fontMetrics
// baseline = 中心 Y 坐标 - (top + bottom) / 2
val baseline = centerY - (fm.ascent + fm.descent) / 2f
canvas.drawText(label, centerX, baseline, textPaint)
```
配合 `textPaint.textAlign = Paint.Align.CENTER` 实现绝对肉眼居中的圆形徽章文字！

### 第 12 课 `【核心必学】` `Canvas` 状态栈（`save/restore`）、裁剪 `clipPath` 与矩阵变换
画旋转刻度盘别用三角函数算 60 个坐标！`canvas.withRotation(angle, cx, cy) { drawLine(...) }`（AndroidX KTX `withSave`/`withTranslation`/`withRotation` 干净防漏 `restore()`！）。

### 第 13 课 `【核心必学】` `PorterDuff.Mode` / `BlendMode` 混合遮罩与离屏缓冲坑
做圆形头像遮罩或刮刮乐必须用 **`saveLayer()` + `clear/dst_in/src_in`**！提醒：`saveLayer` 开销极高（会创建额外离屏纹理），尽量限定最小脏矩形区域，或圆角场景优先用 `clipPath` / `Outline`！

### 第 14 课 `【核心必学】` `invalidate()` vs `postInvalidate()` 与脏区重绘
主线程更新调用 `invalidate()`；后台线程安全刷新用 `postInvalidate()`；属性变化先判值真的变了再触发重绘！

<details>
<summary>自测：为什么在自定义 View 的 onDraw() 方法里绝对不要写 val paint = Paint()？</summary>
onDraw() 在滑动或动画期间每秒可能执行 60–120 次；频繁创建对象会产生大量短命内存垃圾，触发 GC 停顿导致明显掉帧卡顿。Paint、Path、RectF、Shader 等应作为成员变量在初始化或 onSizeChanged() 中预先分配并复用。
</details>

## 阶段三：触摸事件分发与滑动冲突终极解法（第 15–19 课）

### 第 15 课 `【核心必学】` **牢记 U 型责任链**：`dispatch → onIntercept → onTouchEvent`
1. `ACTION_DOWN` 从 `Activity → Window → DecorView → ViewGroup → 子 View` 逐层传递；
2. 谁在 `onTouchEvent` 返回 **`true`** 消费了 `DOWN`，后续整个事件序列（`MOVE / UP`）就只交给它！
3. 如果某 `ViewGroup` 中途拦截，下层子 View 会收到一次 **`ACTION_CANCEL`**（写自定义按压态时**必须把 `CANCEL` 当成 `UP` 复位！**）。

### 第 16 课 `【核心必学】` 滑动冲突两大标准模板（**外部拦截法 vs 内部拦截法**）
场景：`ViewPager2` 横向翻页里面嵌套竖向 `RecyclerView` 或左右拖拽进度条！
- **外部拦截法（最常用推荐！）**：父 `ViewGroup` 重写 `onInterceptTouchEvent`，`DOWN` 绝不拦截（`false`），`MOVE` 判断 **`|dx| > |dy| && |dx| > touchSlop`** 才返回 `true` 拦截！
- **内部拦截法**：子 View 在 `DOWN` 时调 `parent.requestDisallowInterceptTouchEvent(true)`，`MOVE` 发现不是自己该滑的方向再还给父 `false`。

### 第 17 课 `【核心必学】` `touchSlop`、`VelocityTracker` 与 `OverScroller` 惯性飞滑
绝不要写死 `if (abs(dx) > 10)`！不同 DPI 手机不一样，必须用 **`ViewConfiguration.get(context).scaledTouchSlop`**！惯性松手甩动（Fling）用 `VelocityTracker`（记得 `recycle()`！）+ `OverScroller` + `computeScroll()`！

### 第 18 课 `【核心必学】` `NestedScrollingParent3 / Child3` 现代嵌套滑动
做折叠吸顶头部（类似京东/淘宝商品详情）别再硬改 `onInterceptTouchEvent` 互相打架了！用 `NestedScrolling` 协议在**同一手势中丝滑接力分摊滚动增量 `consumed[]`**！

### 第 19 课 `【核心必学】` 多指触控（缩放/平移双指捏合）与 `ACTION_POINTER_DOWN/UP`
跟踪手指用 **`pointerId` 而非 `pointerIndex`**（第一根手指抬起时，第二根手指的 index 会从 1 变 0，直接用 index 必瞬间闪跳飞走！），缩放优先直接用 `ScaleGestureDetector`。

## 阶段四：动画、硬件加速与渲染性能（第 20–22 课）

### 第 20 课 `【核心必学】` 属性动画 `ValueAnimator` / `ObjectAnimator` 与插值器
用 `ValueAnimator.ofFloat(0f, 1f)` 驱动自定义进度/波浪，记得在 **`onDetachedFromWindow()` 里 `animator.cancel()`** 彻底防内存泄漏与后台空转耗电！

### 第 21 课 `【核心必学】` `SurfaceView` vs `TextureView` vs 普通 `View` 怎么选？
- 普通 UI/图表/交互 → **`View` / Compose**；
- 独立后台线程高频绘制（游戏、示波器、相机预览）→ **`SurfaceView`**（独立 Buffer 省拷贝但层级特殊）；需要旋转透明动画混合 → **`TextureView`**。

### 第 22 课 `【核心必学】` 渲染性能排查与无障碍 `AccessibilityNodeProvider`
开开发者选项 **“调试 GPU 过度绘制（Debug GPU Overdraw）”** 消灭大面积深红色（4x+）！自定义绘制按钮别忘了 `contentDescription` / 键盘焦点与 TalkBack 支持！

## 阶段五：**现代 Jetpack Compose 自定义布局与 Canvas 绘制**（第 23–26 课）

### 第 23 课 `【核心必学】` Compose `Layout` 自定义容器（自带“只测量一次”铁律！）
Compose 强行禁止像旧 View 那样“反复 measure 两次导致指数卡顿”，用几行 Kotlin 就能写完自定义 `FlowRow`：
```kotlin
@Composable
fun SimpleColumn(modifier: Modifier = Modifier, content: @Composable () -> Unit) {
    Layout(content = content, modifier = modifier) { measurables, constraints ->
        val placeables = measurables.map { it.measure(constraints.copy(minHeight = 0)) }
        val h = placeables.sumOf { it.height }
        val w = placeables.maxOfOrNull { it.width } ?: 0
        layout(w.coerceIn(constraints.minWidth, constraints.maxWidth), h) {
            var y = 0
            placeables.forEach { it.placeRelative(0, y); y += it.height }
        }
    }
}
```

### 第 24 课 `【核心必学】` Compose `Canvas` + `drawWithCache`（别每帧重建 `Path/Brush`！）
```kotlin
@Composable
fun RingProgress(progress: Float, modifier: Modifier = Modifier.size(120.dp)) {
    Canvas(modifier) {
        val stroke = Stroke(width = 12.dp.toPx(), cap = StrokeCap.Round)
        drawArc(Color.LightGray, 0f, 360f, false, style = stroke)
        drawArc(Color(0xFF16A34A), -90f, 360f * progress.coerceIn(0f, 1f), false, style = stroke)
    }
}
```

### 第 25 课 `【核心必学】` Compose `pointerInput` 手势协程与 `SubcomposeLayout`
理解 `awaitEachGesture { awaitFirstDown(); ... }` 处理拖拽/长按/多指，只有在**依赖测量结果决定组合哪些子项**时才用高开销 `SubcomposeLayout`。

### 第 26 课 `【核心必学】` 毕业实战：分别用旧 View 和 Compose 实现可交互圆环仪表盘 + 签名板
验收：支持 `wrap_content`、`padding`、文字严格基线居中、按压 `CANCEL` 复位、`onDetachedFromWindow` 停动画、60/120fps 零 GC 抖动！

<details>
<summary>自测：为什么在自定义 View 中处理拖拽按压状态时，除了 ACTION_UP，还必须把 ACTION_CANCEL 也当作松手复位处理？</summary>
当用户的手指先落在子 View 上触发了 ACTION_DOWN，随后滑动幅度触发了父容器（如 RecyclerView / ViewPager）拦截时，子 View 收不到 ACTION_UP，只会收到一次 ACTION_CANCEL。如果漏处理 CANCEL，按钮会永久卡在“按下高亮态”！
</details>

## 附录 A：自定义 View 必查清单
`resolveSize` 处理 `wrap_content` · 减去 `padding` · 预分配 `Paint/Path` · 处理 `ACTION_CANCEL` · 用 `pointerId` 追多指 · 用 `scaledTouchSlop` · `onDetachedFromWindow` 取消动画 · `TypedArray` 必 `recycle/use`！

## 附录 B：配套阅读
- 深入框架与 RenderThread → [《Android 基础与 Framework》](../android-framework-course/android_framework_course.html)
- 底层图形与 Shader → [《OpenGL ES 图形开发》](../opengl-es-graphics-course/OpenGL与OpenGL_ES跨平台图形开发实战教程.html)

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. onDraw() 里哪怕只 new 一个小 RectF，120Hz 刷屏 1 分钟也是 7200 个垃圾对象！全部提到成员属性并在 onSizeChanged() 更新坐标，顺手把 ValueAnimator 在 onDetachedFromWindow() cancel 掉防内存泄漏！
2. 滑动冲突别在父子两边同时乱写判断！优先用外部拦截法（父 DOWN 永远返回 false，MOVE 判 |dx|>|dy| 且 > scaledTouchSlop 再截），遇复杂吸顶直接切 NestedScrolling。
3. 调试自定义 View 布局别靠猜：用 Layout Inspector 直接看真实测出来的宽高/基线/层级，再用「GPU 过度绘制」把深红区域压到蓝色/绿色！

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：`onDraw` 里疯狂 `new Paint()` / `Bitmap` 引发频繁 GC 掉帧、`wrap_content` 没处理 `AT_MOST` 结果直接撑满全屏、内外滑动冲突父容器抢死事件。救火顺序：① 把所有 `Paint/Path/RectF` 提成成员变量预初始化；② `onMeasure` 显式区分 `EXACTLY / AT_MOST` 兜底默认宽高；③ 用 `requestDisallowInterceptTouchEvent` 或明确方向阈值解冲突。

### 三、随身工具箱与老手组合口诀
- Android Studio Layout Inspector（实时 3D 拆解 View 树与测绘边界）
- Perfetto + Debug GPU Overdraw（抓掉帧、RenderThread 与过度绘制）
- Compose Animation Preview（无需装真机秒调动画曲线）

> **组合用法口诀**：绘制前开 GPU 渲染分析线 & Layout Inspector → 复杂文字对齐必用 `FontMetrics` 基线公式 → 写完用横竖屏旋转/大字体/多密度实测。

### 四、「一招验真」带徒弟自检
- **通关动作**：手写一个支持 `wrap_content` 与 `padding`、文字严格垂直居中且 `onDraw` 零对象分配的圆形进度条，并演示滑块拖动时外层 `ScrollView` 不抢事件。
