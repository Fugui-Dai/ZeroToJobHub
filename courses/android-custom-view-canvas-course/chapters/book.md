# Android 自定义 View、Canvas 绘制与事件分发（20 课）

> **先修与定位**：先完成 [《Android 应用开发（43 课）》](../android-app-zero-to-pro/Android应用开发入门到JetpackCompose实战教程.html) 中的 Activity、传统 View、布局、协程与性能基础。本课聚焦自定义 View 的测量、布局、绘制、触摸事件分发、滑动协作、属性动画和 Surface/TextureView 选型。

> **学习方法**：每课先画清父 View、子 View 与事件流的关系，再用小尺寸实验复现问题；涉及 `onDraw()` 的代码只演示可复现的最小实现。路径测量、坐标换算、事件分发与重绘边界均以 Android 官方 `View`、`Canvas`、`MotionEvent` 文档为准。

> **安全边界**：本课面向自有或明确授权的应用调试，不提供绕过系统安全、窃听或攻击他人设备的方法。性能结论应结合 Layout Inspector、Profiler 与真机帧数据复核。

## 第一部分：路线选型、坐标体系与布局测量

### 第 1 课 4 种自定义路线怎么选？

零基础导读：自定义 View 围绕测量、布局、绘制、触摸分发、滑动冲突和动画，需要理解坐标、父容器约束与重绘范围。它像一块自己画刻度的手绘板，先问清画板被分多大，再决定每笔落在哪；手指经过父子两块板时，还要约定谁接住滑动。画折线图时按测量规格算尺寸，只重绘变化区域；

手指横拖与纵向列表共存时，先按方向和阈值判断，再决定是否交给父容器继续滚动。绘制时创建大量对象不会自动更快，requestLayout、invalidate 也不能随便全调用；固定像素、忽略字体缩放和触摸取消，会在设备间错乱。

遇到自定义 UI 需求时，不要默认直接继承 `View` 从零绘制。

Android 传统 View 体系有 4 条难度递进的路线，**能用前两种解决的绝不硬写后两种**：
1. **继承现有控件**：在现成控件上微调增强（如继承 `AppCompatEditText` 顺手在右侧加一键清空图标，自带输入法、光标、剪贴板全部能力）；
2. **组合控件**：继承 `ConstraintLayout` / `FrameLayout`，用 XML 或代码拼装一个可复用顶栏/商品卡片，只需对外暴露少量业务属性；
3. **自绘控件**：继承 `View`，亲手重写 `onMeasure()` + `onDraw()`，适合系统完全没有的图形（仪表盘、股票 K 线、声波条、手写签名板）；
4. **自定义容器**：继承 `ViewGroup`，重写 `onMeasure()` + `onLayout()`，负责按特殊规则摆放子控件（流式换行标签 `FlowLayout`、环形转盘菜单）。
- **新手踩坑点**：① 想做个带图标和标题的简单按钮，却去继承裸 `View` 自己画图画字，结果漏掉点击水波纹、无障碍和文字换行踩一地坑；② 继承旧版 `EditText` 而不是 `AppCompatEditText`，丢失 Material 主题着色兼容。

### 第 2 课 坐标系、`padding` vs `margin` 与 `dp / sp` 换算

Android 屏幕坐标系就像“你书桌上的一张稿纸”：

左上角是原点 `(0, 0)`，X 轴向右增大，**Y 轴向下增大**（和初中数学课 Y 轴向上刚好相反）。

同时死记一条铁律：

**`margin`（外边距）归父容器 `ViewGroup` 管，`padding`（内边距）归你自己的 `View` 管！** 继承裸 `View` 自绘时若不主动扣除 `pad

ding`，XML 里写的 `android:padding="20dp"` 会彻底失效。

同时死记一条铁律：

**`margin`（外边距）归父容器 `ViewGroup` 管，`padding`（内边距）归你自己的 `View` 管！** 继承裸 `View` 自绘时若不主动扣除 `pad

ding`，XML 里写的 `android:padding="20dp"` 会彻底失效。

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

### 第 3 课 彻底吃透 `MeasureSpec`（高 2 位 Mode + 低 30 位 Size）

父容器和子 View 怎么商量“你到底该占多大地方”？

为了极致省内存（不每次测量都 `new` 一个对象），Android 工程师玩了个极客位运算花招，
把**测量模式（2 bit）**和**参考尺寸（30 bit）**压缩塞进了一个普通的 `Int` 里，这就是 **`MeasureSpec`**。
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

<hr class="ztjh-merge-sep" />

**衔接：交互推演：`MeasureSpec` 计算 & 触摸事件 U 型分发模拟器**

`MeasureSpec` 的“父规格 + 子 LayoutParams → 子规格”转换矩阵，以及触摸事件的 U 型传递链，是 Android 面试和排障最容易脑子打结的两大硬骨头。下面这个交互实验室把两者合并推演，点一点立刻彻底通透！

下面这个交互实验室把两者合并推演，点一点立刻彻底通透！

<!-- WIDGET:android_measurespec_lab -->

**建议跟着做这 3 组对照推演**：
1. **看穿 `wrap_content` 的诞生**：把父容器设为 `EXACTLY 300dp`，子 View 选 `wrap_content`，观察生成的子 `MeasureSpec` 为什么自动变成了 **`AT_MOST 300dp`**；
2. **看穿嵌套 `ScrollView` 场景**：把父容器切到 `UNSPECIFIED`，看看子 View 选 `match_parent` 和 `wrap_content` 时的最终模式变化；
3. **验证触摸 U 型拦截链**：勾选父 `ViewGroup` 拦截开关 vs 子 `View` 消费 `ACTION_DOWN` 开关，追踪事件如何沿 `Activity → ViewGroup → View` 下沉、消费或中途触发 **`ACTION_CANCEL`**。
- **新手踩坑点**：误以为子 View 的 `MeasureSpec` 仅仅由子自己的 `layout_width` 决定，记住：**它永远是“父容器的 `MeasureSpec`”与“子 View 自己的 `LayoutParams`”共同博弈出来的产物！**

### 第 4 课 头号经典坑：`wrap_content` 居然表现得像 `match_parent`

每个新手写完第一个裸继承 `View` 的自绘控件，在 XML 里写上 `android:layout_width="wrap_content"`，
一运行却发现它居然把整屏撑满，活脱脱一个 `match_parent`！

真相就在 `View.java` 源码里：

系统默认 `getDefaultSize()` 对 `AT_MOST` 和 `EXACTLY` 一视同仁，全直接返回了上限 **`specSize`**。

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

### 第 5 课 `onLayout` 摆放子 View 与自定义 `LayoutParams`

写自定义容器（继承 `ViewGroup`，如热门标签自动换行 `FlowLayout`）就像“体育委员给全班排方阵”。

先在 `onMeasure()` 里量完每个同学的宽高（加上 `margin`）算出一共几行；先在 `onMeasure()` 里量完每个同学的宽高（加上 `margin`）算出一共几行； 再到

`onLayout()` 里发号施令，告诉每人站到哪个 `(left, top, right, bottom)` 格子。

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

### 第 6 课 构造器、`attrs.xml` 自定义属性与 `typedArray.recycle()`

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

## 第二部分：Paint、Path、文字与 Canvas 绘制

### 第 7 课 铁律：严禁在 `onDraw()` 里 `new Paint()` / `new Path()` / `decodeBitmap()`

这是一条写进大厂 Android 代码规范第一页的铁律！
现代手机多为 **90Hz / 120Hz 高刷屏**，滑动时 **`onDraw()` 每秒最多调 120 次**（每帧预算仅 `8.3ms`）。

若你在 `onDraw()` 里随手写 `val paint = Paint()` 或 `RectF(...)`，1 分钟就造出 7, 200 个短命垃圾对象，直接把 GC 逼到停顿掉帧。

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

### 第 8 课 `Paint` 常用核心属性（抗锯齿、线帽、虚线、着色器 Shader）

`Canvas` 是画纸，`Paint` 就是你手里那支全能魔法画笔，粗细、空心实心、圆润端点、彩虹渐变全由它定！

想要画出精致不粗糙的商业级 UI，下面这组配置每天都要用到：
- **必开抗锯齿**：`Paint(Paint.ANTI_ALIAS_FLAG or Paint.DITHER_FLAG)`，消除斜线与圆弧边缘难看的阶梯锯齿；
- **描边与线帽**：`style = Paint.Style.STROKE`，配合 `strokeCap = Paint.Cap.ROUND`（圆头进度条灵魂）和 `strokeJoin = Paint.Join.ROUND`（折线拐角不尖刺）；
- **虚线与圆角折线**：`pathEffect = DashPathEffect(floatArrayOf(12f, 8f), phase)`（把 `phase` 做动画就能做出蚂蚁行军虚线）；
- **渐变着色器 Shader**：`LinearGradient`（线性）、`RadialGradient`（光晕）、**`SweepGradient`（扫描圆环彩虹仪表盘绝配）**。
- **新手踩坑点**：① 画圆环进度条时把半径算成了 `width / 2f` 却没减去 `strokeWidth / 2f`，因为描边是沿路径**内外各扩展一半宽度**的，忘减一半线宽会导致圆环四边被啃平切掉！② 使用 `SweepGradient` 起点默认在 3 点钟方向，记得给 Shader 配一个 `Matrix().apply { setRotate(-90f, cx, cy) }` 转到 12 点钟。

### 第 9 课 `Path`、`PathMeasure` 与炫酷轨迹进度动画

想做出支付宝付款成功的“圆圈画完立刻一笔勾出对号”、或者心电图动态向前爬行的丝滑特效？

别自己用三角函数硬算 500 个点坐标！

把整条形状画进一条 **`Path`** 里，
然后请出神奇的“智能裁缝尺” **`PathMeasure`**，它能精确量出任意复杂贝塞尔曲线的总长度，并按进度 `0f..1f` 截取其中任意一段。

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

### 第 10 课 文字垂直居中永远别用 `height / 2`！算准 `FontMetrics` 基线

给圆形徽章中间画数字时，新手常写 `canvas.drawTex

t("99", width / 2f, height / 2f, textPaint)`，
结果数字明显**飘在圆心上方**！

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

### 第 11 课 `Canvas` 状态栈（`save/restore`）、裁剪 `clipPath` 与矩阵变换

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
- **变换顺序反直觉真相**：Canvas 的变换矩阵是从下往上（代码倒序）作用于图形的，记住口诀：**“写代码时，想把谁放中心转，就先 `translate` 到目标中心，再 `rotate/scale`，最后在 `(0, 0)` 原点画图”**！
- **新手踩坑点**：① 用 `canvas.clipPath(roundRectPath)` 切圆角图片时，发现斜边有微弱锯齿，高版本系统已支持硬件加速抗锯齿，但静态图片圆角更推荐使用 **`ViewOutlineProvider`（`clipToOutline = true`）** 或 `BitmapShader`，更丝滑且支持阴影！② 手写 `save()` / `restore()` 中途遇到 `return` 导致栈不配对直接崩溃。

### 第 12 课 `PorterDuff.Mode` / `BlendMode` 混合遮罩与离屏缓冲坑

想做“刮刮乐擦除”、“星形头像抠图”或“双圆重叠镂空”，就要用像素混合 **`PorterDuffXfermode`（API 29+ 升级为 `BlendMode`）**。

底层规则很简单：

先画底图（DST），再盖贴纸（SRC）按规则混合，例如 **`SRC_IN`** 只保留两者重叠处的源图内容。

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

### 第 13 课 `invalidate()` vs `postInvalidate()` 与脏区重绘

改了自定义进度条的 `progress` 属性后，画面怎么纹丝不动？
因为 Android 不会每改一个字段就盲目重画，你得主动敲锣通知渲染管线：

“我的数据变了，下一帧 VSync 信号到来时请重新调用我的 `onDraw()`！”

”
- **`invalidate()`**：只能在**主线程（UI 线程）**调用，打上重绘脏标记等待下一次 16.6ms/8.3ms VSync 刷新；
- **`postInvalidate()`**：可在**任意后台子线程**安全调用，内部通过 `Handler` 切回主线程触发重绘；
- **`requestLayout()`**：不仅要重画，连**大小或位置都变了**（比如标签文字变长了需要重新 `onMeasure + onLayout`）时才调用它，开销比单纯 `invalidate()` 大得多。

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

## 第三部分：触摸分发、滑动协作、动画与渲染实战

### 第 14 课 牢记 U 型责任链：`dispatch → onIntercept → onTouchEvent`

Android 触摸事件分发是高频核心考点，可类比为 **“任务单逐级派发（父容器 → 子容器 → 目标 View）”**：
1. **向下传递（`dispatchTouchEvent`）**：手指刚按下（`ACTION_DOWN`），任务单从 `Activity → PhoneWindow → DecorView → ViewGroup → 子 View` 逐级往下派；
2. **中层拦截（`onInterceptTouchEvent`，仅 `ViewGroup` 有）**：部门经理看了一眼觉得这活该自己干（返回 `true`），就截胡自己处理；否则放行（`false`）给下属；
3. **向上汇报（`onTouchEvent`）**：如果最底层子 View 接下了 `ACTION_DOWN`（返回 `true`），本轮整个手势序列（后续所有 `MOVE` 与 `UP`）就认准它了；如果谁都不接（全返回 `false`），任务单沿 U 型原路退回给老板 `Activity`。

**最常漏写的生死分支，`ACTION_CANCEL`！**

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

### 第 15 课 滑动冲突两大标准模板（外部拦截法 vs 内部拦截法）

项目里最让人崩溃的交互莫过于“横滑的 `ViewPager2` 里面套了竖滑的 `RecyclerView`”或者“

竖向

`ScrollView`

里嵌了个横向拖动的自定义滑块”，
手指刚一动，父子互相抢事件，要么滑不动、要么滑斜了乱翻页！牢记下面两套标准模板，任何滑动冲突迎刃而解：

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
- **新手踩坑点**：外部拦截法里把 `ACTION_DOWN` 返回了 `true`，父容器一上来就把事件截死，子 View 里的所有按钮点击和滑动将彻底瘫痪。

### 第 16 课 `touchSlop`、`VelocityTracker` 与 `OverScroller` 惯性飞滑

自己写滑动控件时，最容易露怯的“山寨感”有两处：

一是轻点按钮手指稍微抖了 2 像素就被误判成滑动，二是手指用力一甩松开后页面戛然而止像撞了墙！
配齐 Android 官方手感三件套，立刻拥有原生列表般的丝滑物理惯性：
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

### 第 17 课 `NestedScrollingParent3 / Child3` 现代嵌套滑动

传统 `onInterceptTouchEvent` 有个死穴：

**同一根手指按住不松手**的一次手势里，父容器一旦拦截，就无法在中途顺滑把剩余距离交还给子 View！

而打开电商详情页时，手指上滑先折叠吸顶大图，**不用抬手**，底部列表就能无缝接着滚，这就是现代 **`NestedScrolling` 嵌套滑动协议**的魔力。

**核心接力机制（像接力赛分摊距离 `consumed[]`）**：
1. **子发起、父先吃（`onNestedPreScroll`）**：手指在子 `RecyclerView` 上向上滑了 `dy = 50px`，子先礼貌地把 `50px` 报给实现了 `NestedScrollingParent3` 的父容器：“老大，你的吸顶头还没完全折叠，这 `50px` 你先吃掉多少？”
2. **父扣账、子吃剩（`onNestedScroll`）**：父容器如果吃掉了 `30px` 用来折叠头部（写入 `consumed[1] = 30`），子列表就拿剩下的 `20px` 自己无缝滚动！如果子滑到顶还有多余下拉距离，还能二次反馈给父做下拉刷新或阻尼回弹。
- **工程省力诀窍**：日常业务优先直接用官方基于此协议封好的 **`CoordinatorLayout` + `AppBarLayout` + `CollapsingToolbarLayout`**，只有定制特殊手势联动时再亲自实现 `NestedScrollingParent3`。
- **新手踩坑点**：自定义父容器实现嵌套滑动时忘了把 `NestedScrollingParentHelper` 挂进 `onNestedScrollAccepted / onStopNestedScroll`，导致 `nestedScrollAxes` 状态错乱。

<hr class="ztjh-merge-sep" />

**衔接：多指触控（缩放/平移双指捏合）与 `ACTION_POINTER_DOWN/UP`**

做图片浏览器双指捏合放大、画板双指平移时，几乎所有人第一次都会撞见一个诡异 Bug：

“第一根手指按住拖动好好的，放上第二根手指再抬起第一根手指，图片瞬间像瞬移一样猛飞出屏幕！ ”根源在于没分清 **`pointerIndex`（临时座位号，会随时重排）** 和 **`pointerId`（身份证号，抬起前永久不变）**。

做图片浏览器双指捏合放大、画板双指平移时，几乎所有人第一次都会撞见一个诡异 Bug：

“第一根手指按住拖动好好的，放上第二根手指再抬起第一根手指，图片瞬间像瞬移一样猛飞出屏幕！ ”根源在于没分清 **`pointerIndex`（临时座位号，会随时重排）** 和 **`pointerId`（身份证号，抬起前永久不变）**。

**多指追踪防瞬移铁律**：
- 必须用 **`event.actionMasked`**（而非老旧 `event.action`）区分 **`ACTION_POINTER_DOWN`**（非第一根手指按下）与 **`ACTION_POINTER_UP`**（非最后一根手指抬起）；
- 全程记录当前主控手指的 **`activePointerId = event.getPointerId(0)`**，每次读坐标先通过 `val idx = event.findPointerIndex(activePointerId)` 反查当前索引；当主控手指抬起时，立刻把接力棒交接给另一根还在屏幕上的手指并重置 `lastX/lastY` 防止坐标跳变。
- **省力王牌**：双指缩放图片直接接入系统内置的 **`ScaleGestureDetector`**（顺手拿到精准缩放中心点 `focusX / focusY` 和缩放比 `scaleFactor`），省掉 80 行踩坑代码。
- **新手踩坑点**：在多指场景下使用 `event.action` 判断，由于高 8 位混入了手指索引，导致 `ACTION_POINTER_DOWN` 根本进不去 `when` 分支。

### 第 18 课 属性动画 `ValueAnimator` / `ObjectAnimator` 与插值器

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
- **新手踩坑点**：① 给加载菊花开了 `repeatCount = ValueAnimator.INFINITE` 无限循环动画，却忘了在 `onDetachedFromWindow()` 里 `cancel()`，用户早已关闭页面，但 `Animator` 死死持有内部类监听器与 View 引用，既造成**整个 Activity 内存泄漏**又在后台默默狂耗电！② 在 `ObjectAnimator.ofFloat(view, "myProgress", ...)` 里开了 R8/ProGuard 代码混淆，忘记给对应的 `setMyProgress` 加 `@Keep` 注解，导致线上 Release 包反射找不到 setter 动画彻底失效。

### 第 19 课 `SurfaceView` vs `TextureView` vs 普通 `View` 怎么选？

95% 的日常 UI、仪表盘、手势签名板老老实实用普通 **`View` 或 Compose** 即可。

95% 的日常 UI、仪表盘、手势签名板老老实实用普通 **`View` 或 Compose** 即可。 但当你接到“实时 60fps 示波器、满屏弹幕游戏、视频播放器、相机预览”这类每秒重绘整屏的高负载任务时，在主线程里用普通 `View` 硬画会把按钮点击都卡死！ 这时就该请出两位特种兵：

这时就该请出两位特种兵：

| 对比维度 | 普通 `View` | `SurfaceView` | `TextureView` |
| :--- | :--- | :--- | :--- |
| **绘制线程** | 仅限主线程 | **支持独立后台子线程双缓冲绘制！** | 支持后台线程（底层走 SurfaceTexture） |
| **性能与内存** | 常规 | **最省内存、低延迟（独立硬件图层）** | 略高于 SurfaceView（需 GPU 纹理拷贝） |
| **动画/圆角/裁剪** | 完美支持 | 传统层级特殊（易出现滑动黑边，API 24+ 有改善） | **像普通 View 一样完美支持旋转、透明、圆角与列表滚动！** |

- **一句话选型铁律**：全屏固定机位游戏/示波器/高帧视频选 **`SurfaceView`**（极致流畅省电）；需要塞进 `RecyclerView` 跟着滚动或做圆角透明缩放动画的视频/预览选 **`TextureView`**。
- **新手踩坑点**：在 `SurfaceView` 后台绘制线程里死循环 `while (running)` 画画，结果页面退后台 `surfaceDestroyed()` 时没加锁安全停掉线程，导致调用 `lockCanvas()` 直接闪退。

<hr class="ztjh-merge-sep" />

**衔接：渲染性能排查与无障碍 `AccessibilityNodeProvider`**

“我感觉我的自定义 View 挺流畅啊”，别靠自己旗舰机肉眼感觉！

放进中低端机一滑，帧率掉成狗。

老手交付自定义控件前，必做两项专业体检：**渲染性能体检**与**无障碍体检**！

**真机 3 步性能体检**：
1. 打开手机开发者选项里的 **“调试 GPU 过度绘制（Debug GPU Overdraw）”**：屏幕会自动按同一像素被重复涂刷的次数染色（原色/蓝 1x/绿 2x 优秀，淡红 3x 警戒，**深红 4x+ 必须立即优化！**），删掉自定义容器里多余的 `background`，多图层重叠卡片用 `canvas.clipRect()` 跳过被完全遮挡的不可见部分。
2. 打开 **“GPU 渲染模式分析 → 在屏幕上显示为条形图”**：盯紧那条绿色 16.6ms（60Hz）水平基准线，任何冲破绿线的柱子立刻用 Android Studio **Profiler / Perfetto** 定位卡在哪一行！
3. **无障碍合规**：单纯自定义按钮别忘了补 `contentDescription` 与最小 `48×48dp` 触控热区；若一个自定义 `View` 内部纯用 Canvas 画出了多个可独立点击的区域（如日历网格），重写 **`ExploreByTouchHelper`（`AccessibilityNodeProvider`）** 让 TalkBack 读屏框能精准跳到每一个虚拟子格子上。
- **新手踩坑点**：在 XML 根布局写了 `background="#FFFFFF"`，内层容器又写了一遍 `background="#FFFFFF"`，自定义 View 自己又 `drawColor(WHITE)`，白白把同一块屏幕涂了 3 层深红过度绘制。

### 第 20 课 毕业实战：传统自定义 View 圆环仪表盘（`GaugeView.kt`）

> Compose 版圆环仪表盘与签名板已独立拆至 [《Jetpack Compose 现代声明式 UI 实战》](../jetpack-compose-course/Jetpack_Compose现代声明式UI实战教程.html) 第 11 课。

#### 1. 分层目录与 `GaugeView.kt` 实现

```text
android-dual-stack/
├── app/src/main/java/demo/gauge/        # Compose 入口与状态适配
├── feature-gauge/src/main/java/gauge/   # 圆环 View、尺寸与动画生命周期
├── feature-sign/src/main/java/sign/     # 签名手势、轨迹平滑与导出
├── core-ui/src/main/java/theme/         # 颜色、尺寸与设计令牌
└── core-test/src/test/java/contract/    # View 与 Compose 状态等价测试

```

| 层 | 只负责 | 不应负责 |
| :--- | :--- | :--- |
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

#### 2. 准上线加固与验收清单

- **状态与敏感输入隔离**：签名位图只在内存短期持有，导出文件写入应用私有目录；日志不打印用户轨迹或字段内容。
- **生命周期与取消**：`animator.cancel()`、`pointerInput` 随组合销毁、导出任务在页面退出后不可回调已销毁 View。
- **性能门禁**：`onDraw` 零 `Paint/RectF/Path` 分配；基线机连续拖动 30 秒，掉帧率与内存峰值纳入发布报告。
- **可访问性与适配**：提供 `contentDescription`、字重可缩放、深浅主题、横竖屏和 200% 字体截图；触控目标不小于 48dp。
- **安全边界**：不记录签名字迹到日志，不以“截屏”代替用户授权导出；文件分享前重设私有 URI 权限和过期时间。
- **交付与回滚**：CI 执行 lint、单元测试与基准测试；发布记录版本号、映射文件和回退到上一 AAB 的步骤。

**验收标准**：① 真机上快速连续签字 100 次无手势抢占、无崩溃，离页后无动画泄漏；

② 自定义 View 与 Compose 两套实现在相同输入下的百分比误差小于 0.01。

简历量化表述：

用 2 套 UI 实现可交互仪表盘/签名组件，将 onDraw 临时对象分配降为 0，并覆盖旋转、大字和生命周期回归场景。
