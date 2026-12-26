# iOS 自定义 View 精通：UIKit / Core Graphics / CALayer / SwiftUI Canvas

> **官方权威文档直链**（适配基线：`iOS 17/18+ · Swift 5.10/6 · UIKit & SwiftUI · 需 macOS + Xcode` · 核验 `2026-12`）：[Apple Core Animation 指南](https://developer.apple.com/documentation/quartzcore) · [Apple Core Graphics](https://developer.apple.com/documentation/coregraphics) · [SwiftUI Canvas](https://developer.apple.com/documentation/swiftui/canvas) · [SwiftUI Layout 协议](https://developer.apple.com/documentation/swiftui/layout)
> *平台提醒：编译运行 SwiftUI / UIKit 真机调试与上架 iOS **必须使用 macOS + Xcode**！*

> **前置与定位**：紧接 [《Apple / iOS 开发》](../apple-dev-course/apple_dev_course.html)。系统按钮卡片人人会拖，真正区分中高级 iOS 工程师的，是 **亲手吃透 `frame/bounds`、`CALayer` 渲染树与离屏渲染、`hitTest` 手势冲突、以及现代 SwiftUI `Shape`/`Canvas`/`Layout` 协议！**

## 阶段一：`UIView` 几何本质、生命周期与自动布局（第 1–7 课）

### 第 1 课 `【核心必学】` `UIView` 和 `CALayer` 的真实分工
很多 iOS 新手背过“View 背后有个 Layer”，却搞不清苹果为啥非要拆成两层。打个最传神的比方：**`CALayer` 是站在画室里默默干活的“像素画师”**（负责存位图内容、圆角、阴影、渐变和核心动画，因为属于 QuartzCore 框架，所以 macOS 和 iOS 能共用同一套渲染底层）；而 **`UIView` 是画师的“对外管家”**，继承自 `UIResponder`，替画师接管手指触摸事件、Auto Layout 约束计算，同时充当底层 `CALayer` 的 `delegate`！

**核心代码印证**：
```swift
// 改 UIView 的背景色和尺寸，本质上全都是管家转发给背后的 root layer 执行！
let card = UIView(frame: CGRect(x: 20, y: 80, width: 160, height: 100))
card.layer.cornerRadius = 14        // 直接指挥画师切圆角
card.layer.borderWidth = 1.0        // 直接指挥画师描边
// 若只需画纯装饰线条、渐变、进度环且不需要响应点击，直接用 CALayer/CAShapeLayer 更省内存！
```
- **架构启示**：高并发滚动列表（如 IM 气泡、K 线图）里，能用轻量 `CALayer` 子层替代冗余 `UIView` 层级的地方，能明显减少响应者链与布局遍历开销。
- **新手踩坑点**：① 给一个独立添加的 `CALayer` 设 `UITapGestureRecognizer`（报错！`CALayer` 不继承 `UIResponder`，无法直接挂手势，必须由宿主 `UIView` 接管触摸再判断 `hitTest`）；② 忘记 `CALayer` 颜色属性用 **`CGColor`** 而非 `UIColor`，漏掉 `.cgColor` 编译不过。

### 第 2 课 `【核心必学】` 彻底吃透 `frame`、`bounds`、`center` 与 `anchorPoint`
这四个几何属性是 iOS 布局地基，一混淆整个界面就乱飞。把它们想成“墙上挂着的一幅带取景框的画”：
- **`frame`**：画框在**父视图墙面坐标系**里的左上角位置与外接尺寸；
- **`bounds`**：画框**自己内部坐标系**的原点与大小（默认 `(0, 0, w, h)`）；把 `bounds.origin.y` 改成 `100`，相当于窗口往下挪了 100pt，画里的子视图就会顺势往上滚 100pt——这就是 **`UIScrollView` 滚动的底层全部真相！**
- **`center` & `anchorPoint`**：`anchorPoint`（范围 `0~1`，默认 `(0.5, 0.5)` 中心点）是把画钉在墙上的**图钉在画纸上的位置**，而 `center`（图层叫 `position`）是这颗图钉**钉在父视图墙面上的坐标**！

**铁律代码警告**：
```swift
// 一旦给 view 做了旋转或缩放 transform，它的 frame 会变成“包住斜矩形的超大外接框”！
box.transform = CGAffineTransform(rotationAngle: .pi / 4)
// ❌ 千万别再读/改 box.frame，否则图形立刻拉伸变形！
// ✅ 改用 bounds 控制自身大小 + center 控制位置：
box.bounds.size = CGSize(width: 120, height: 120)
box.center = CGPoint(x: 200, y: 300)
```
- **新手踩坑点**：① 改了 `layer.anchorPoint = CGPoint(x: 0, y: 0)` 想绕左上角旋转，结果整个视图瞬间向右下跳了半个身位（因为 `position` 没跟着同步补偿！）；② 旋转后还拿 `frame.width` 去算子视图布局，导致子视图莫名越变越大。

### 第 3 课 `【核心必学】` 交互模拟：亲手拖动 `bounds.origin` 与 `anchorPoint`！
几何坐标系光靠脑补很容易绕晕，下面这个交互实验室让你亲手拨动 `bounds.origin` 和 `anchorPoint` 的滑块，把抽象公式变成一眼看穿的肌肉记忆！

> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `ios_frame_bounds_lab`。

**建议跟着做这 3 次动手实验**：
1. **验证 `UIScrollView` 原理**：固定父容器不动，把父容器的 **`bounds.origin.x / y` 往正数方向拖**，亲眼看看里面的子视图为什么反而往左上角移动——记住：改变父视图 `bounds.origin` 等价于移动摄像机取景框！
2. **验证 `anchorPoint` 偏移现象**：把 `anchorPoint` 从 `(0.5, 0.5)` 拖到 `(0, 0)`，观察图形如何在 `position/center` 钉子不动的情况下发生整体位移；
3. **验证旋转后的 `frame` 外接框**：把旋转角度拖到 `45°`，对比 `bounds.size`（纹丝不动）与 `frame.size`（明显膨胀变大），彻底牢记旋转后绝不碰 `frame`！
- **新手踩坑点**：以为修改一个视图的 `bounds.origin` 会移动**它自己**在父视图上的位置（错！它自己纹丝不动，动的是它**内部所有子视图**的相对可视位置）。

### 第 4 课 `【核心必学】` `layoutSubviews` vs `setNeedsLayout` vs `layoutIfNeeded`
布局刷新就像“餐厅叫服务员重新摆桌”：如果每多来一位客人就立刻停下所有活重排大厅，效率会彻底崩盘。UIKit 巧妙地拆出了三个分工明确的方法：
- **`layoutSubviews()`**：真正执行子视图坐标计算的施工车间（**绝不要自己直接调用它！** 交给系统调度）；
- **`setNeedsLayout()`**：异步打上一张**“待重排脏标记”**，即使你一帧内调了 10 次，系统也会合并到当前 RunLoop 结束前的渲染周期**统一只算一次**（性能极佳！）；
- **`layoutIfNeeded()`**：立刻检查是否有脏标记，有就**马上同步触发** `layoutSubviews()`。

**Auto Layout 平滑约束动画标准模板**：
```swift
// 1. 先改约束常量（注意写在动画闭包外面！）
heightConstraint.constant = isExpanded ? 240 : 80
// 2. 在动画闭包内调用父视图 layoutIfNeeded()，让系统同步补间每一帧位置！
UIView.animate(withDuration: 0.3, delay: 0, usingSpringWithDamping: 0.8, initialSpringVelocity: 0) {
    self.view.layoutIfNeeded()
}
```
- **新手踩坑点**：① 在 `layoutSubviews()` 里无条件又修改自己的约束或调用 `setNeedsLayout()`，触发 CPU 100% 无限死循环卡死主线程；② 每次滑一下 `UIScrollView` 都会高频触发容器的 `layoutSubviews()`，切忌在里面做耗时的创建对象或网络请求！

### 第 5 课 `【核心必学】` 自适应大小：`intrinsicContentSize`、`Hugging` 与 `Compression`
为什么系统自带的 `UILabel` 和 `UIButton` 在 Auto Layout 里只用给个左上角位置，不用写死宽高就能自动贴合文字大小，而你自己继承 `UIView` 写的自定义徽章一放进 `UIStackView` 就直接塌成 `0×0` 消失？答案在于 **`intrinsicContentSize`（固有内容尺寸）**——相当于组件主动举手向布局引擎汇报：“按我里面的内容，我天生最舒服的大小是这么大！”

**让自定义徽章完美融入 Auto Layout 的模板**：
```swift
final class PillBadge: UIView {
    var text: String = "" {
        didSet { label.text = text; invalidateIntrinsicContentSize() } // 内容变了务必通知引擎重算！
    }
    private let label = UILabel()
    override var intrinsicContentSize: CGSize {
        let s = label.intrinsicContentSize
        return CGSize(width: s.width + 20, height: s.height + 10)
    }
}
```
- **两大抗拉抗压优先级**：**Content Hugging（内容抱紧，防被拉宽）** 越高越不愿变胖；**Compression Resistance（抗压缩，防被挤扁）** 越高越宁可挤别人也不截断自己（比如“标题 + 时间戳”同行时，给右侧时间戳设 `CompressionResistance = .required` 防日期显示成 `2026...`！）。
- **新手踩坑点**：① 更新了自定义 View 内部文字或图标却忘了调 **`invalidateIntrinsicContentSize()`**，导致容器死活不跟着撑大；② 在 `intrinsicContentSize` 里去读当前 `bounds.width`（循环依赖导致首次布局尺寸错误）。

### 第 6 课 `【核心必学】` 抗锯齿清晰度：`point`（逻辑点）vs `pixel`（物理像素 `@2x/@3x`）
设计师验收时常挑刺：“这条分割线怎么看着又粗又糊？”因为 iOS 开发写坐标用的是逻辑单位 **`point（pt）`**，而在 Retina 屏上 1pt 等于 `2×2`（`@2x`）甚至 `3×3`（`@3x`）颗真实物理发光像素！如果你傻傻写 `line.height = 1`，在 iPhone Pro 的 `@3x` 屏上画出来就是粗壮的 3 物理像素大黑条！

**精准画发丝级 1 物理像素线**：
```swift
// ✅ 永远别写死 0.5！用 traitCollection.displayScale 兼容 @2x / @3x 全机型！
let onePixel = 1.0 / max(traitCollection.displayScale, 1.0)
separatorHeightConstraint.constant = onePixel

// 若在 draw(_:) 里画 1px 线，记得让线条中心对齐物理像素中心防半像素发虚抗锯齿！
```
- 当手动创建 `CALayer` 子层并自己填充位图内容时，务必同步设置 **`sublayer.contentsScale = traitCollection.displayScale`**，否则默认是 `1.0`，图标在真机上瞬间糊成马赛克！
- **新手踩坑点**：① 用已废弃的 `UIScreen.main.scale`（多窗口 iPad / 外接显示器场景不准），现代 iOS 应优先取当前视图的 `traitCollection.displayScale`；② 给控件坐标算出带小数点的 `x = 12.333` 导致文字与细线边缘发虚，可用 `ceil(v * scale) / scale` 做像素对齐。

### 第 7 课 `【核心必学】` `init(frame:)` vs `init?(coder:)` 与暗黑模式 `registerForTraitChanges`
写自定义控件时总得同时面对两套初始化入口：`init(frame:)` 给纯代码创建走，`init?(coder:)` 给 Storyboard/XIB 反序列化走——把公共搭建抽成一个 `private func setupUI()` 让两个入口都调，省心又防漏！更隐蔽的坑在于**暗黑模式切换**：`UIColor.systemBackground` 这种动态颜色用在 `UIView.backgroundColor` 上会自动随深浅色切换变身，可一旦通过 `.cgColor` 赋给了 **`CALayer.borderColor` 或 `CAShapeLayer.strokeColor`**，它就被拍平成了一张静态快照，切暗黑模式时**死活不变色！**

**iOS 17+ 官方推荐暗黑模式动态刷新写法**：
```swift
private func setupUI() {
    updateLayerColors()
    // 替代已废弃的 traitCollectionDidChange(_:)
    registerForTraitChanges([UITraitUserInterfaceStyle.self]) { (self: Self, _) in
        self.updateLayerColors()
    }
}
private func updateLayerColors() {
    // 必须在当前 traitCollection 上下文中重新解析 .cgColor！
    layer.borderColor = UIColor.separator.resolvedColor(with: traitCollection).cgColor
}
```
- **新手踩坑点**：① 在 `init(frame:)` 里直接按 `frame.size` 计算子层路径（用 Auto Layout 初始化时 `frame` 往往还是 `.zero`！一切依赖尺寸的路径计算必须放进 **`layoutSubviews()`** 里）；② 只在 `init` 里设了一次 `layer.borderColor`，切到深色模式后浅灰卡片边框刺眼发白。

<details>
<summary>自测：为什么一个已经设置过旋转 transform 的 UIView，不能再通过读取或修改它的 frame 来调整大小和位置？</summary>
UIView 的 frame 是视图在父坐标系中的轴对齐外接矩形；一旦应用了旋转或倾斜 transform，frame 会膨胀为包住斜矩形的更大矩形，此时读写 frame 会导致坐标系反算错误甚至视图拉伸变形。正确做法是改用不受 transform 影响的 bounds.size 控制尺寸、center 控制位置。
</details>

## 阶段二：Core Graphics、`UIBezierPath` 与高性能自绘（第 8–13 课）

### 第 8 课 `【核心必学】` 别盲目重写 `draw(_ rect:)`！（显存杀手真相）
很多从旧教材学来的开发者习惯在每个自定义类里顺手留一个空模板 `override func draw(_ rect: CGRect) {}`——这行“什么都没干”的空代码，其实是隐藏的**内存核弹**！一旦 UIKit 发现子类实现了 `draw(_:)`，系统就会认为你要用 CPU 手绘像素，立刻给它的 `CALayer` 分配一块全尺寸后备位图内存（Backing Store）：**`内存开销 = W × H × scale² × 4 字节`**。算一笔账：一个全屏 `430×932pt` 在 `@3x` 屏上的空 `draw(_:)`，**单张就白白吃掉约 `14.4 MB` 显存！** 如果你放进列表滑一滑，OOM 闪退分分钟找上门。

**老师傅选型红线**：
- 纯色背景/圆角/边框 → 直接用 `UIView.layer` 属性；
- 渐变色 → **`CAGradientLayer`**；
- 矢量线条/圆环/折线/虚线 → **`CAShapeLayer` + `UIBezierPath`**（走 GPU 矢量光栅化，零位图膨胀！）；
- 只有真正需要复杂位图混合、定制文字路径或密集静态图表时，才开启 `draw(_:)` 或改用 `UIGraphicsImageRenderer` 后台异步绘成图片再贴上 `UIImageView`！
- **新手踩坑点**：在 Xcode 模板新建 `UIView` 子类时忘记删掉自带注释解开后留下的空 `draw(_:)` 方法，白白浪费十几 MB 内存。

### 第 9 课 `【核心必学】` 现代绘制模板：`UIBezierPath` 与 `CAShapeLayer` 矢量进度环
把 `UIBezierPath` 想成“设计师用铅笔勾出的数学路径蓝图”，把 `CAShapeLayer` 想成“照着蓝图用 GPU 毫秒级喷绘线条的机械臂”。相比在 `draw(_:)` 里每次改进度都让 CPU 重画整张位图，用 `CAShapeLayer` 只需改一下 **`strokeEnd`（`0.0 ~ 1.0`）**，不但零位图内存开销，还天生自带 60/120fps 丝滑硬件隐式动画！

```swift
final class RingView: UIView {
    private let progressLayer = CAShapeLayer()
    var progress: CGFloat = 0.7 { didSet { progressLayer.strokeEnd = max(0, min(1, progress)) } }

    override init(frame: CGRect) {
        super.init(frame: frame)
        progressLayer.fillColor = UIColor.clear.cgColor
        progressLayer.strokeColor = UIColor.systemBlue.cgColor
        progressLayer.lineWidth = 10
        progressLayer.lineCap = .round
        layer.addSublayer(progressLayer)
    }
    required init?(coder: NSCoder) { fatalError("use init(frame:)") }

    override func layoutSubviews() {
        super.layoutSubviews()
        let r = min(bounds.width, bounds.height) / 2 - 10
        let c = CGPoint(x: bounds.midX, y: bounds.midY)
        progressLayer.path = UIBezierPath(arcCenter: c, radius: r,
                                          startAngle: -.pi / 2, endAngle: 1.5 * .pi, clockwise: true).cgPath
        progressLayer.frame = bounds
    }
}
```
> GPU 矢量光栅化 + 零内存位图膨胀，丝滑支持 `strokeEnd` 动画！
- **新手踩坑点**：① 写圆弧起始角度填了 `0`（3 点钟方向！）而不是 `-.pi / 2`（12 点钟正上方）；② 忘记在 `layoutSubviews()` 里更新 `progressLayer.path` 与 `frame`，屏幕旋转或约束变化后进度环留在原地错位！

### 第 10 课 `【核心必学】` 离屏渲染生成图片：弃用老 API，换 `UIGraphicsImageRenderer`！
需要把代码画好的水印海报、二维码分享卡片或带圆角的缩略图导成 `UIImage`？如果你在网上抄到老代码 `UIGraphicsBeginImageContextWithOptions`，立刻扔掉！它不仅默认按老旧 sRGB 8-bit 强占最大内存、不支持 P3 广色域，还会忘记配对 `EndImageContext` 造成上下文泄漏。iOS 10+ 官方早已全面转向现代闭包式 **`UIGraphicsImageRenderer`**——像带自动回收池的智能照相机，能根据绘制内容自动选用最省内存的像素格式（纯灰度甚至只占 1 字节/像素，直接省 75% 内存！）。

**现代高效生图模板**：
```swift
func makeAvatarImage(size: CGSize, color: UIColor) -> UIImage {
    let format = UIGraphicsImageRendererFormat.default()
    format.opaque = false // 需要透明背景时设为 false，不透明卡片设为 true 更省内存与合成开销！
    let renderer = UIGraphicsImageRenderer(size: size, format: format)
    return renderer.image { ctx in
        color.setFill()
        UIBezierPath(ovalIn: CGRect(origin: .zero, size: size)).fill()
    }
}
```
- **额外优势**：`UIGraphicsImageRenderer` 是线程安全的，可放进后台线程（如 `Task.detached`）提前合成大图或解码缩放，完全不阻塞主线程！
- **新手踩坑点**：在 `UITableViewCell` 复用期间每滚一行都在主线程现场调 `renderer.image` 重绘圆角大图，照样掉帧——合成好的图务必按 Key 存入 `NSCache` 复用！

### 第 11 课 `【核心必学】` Core Text / `NSAttributedString` 精确文字排版与测量
在仪表盘中心画一个大号百分比数字，或者做高性能图文混排弹幕、信息流卡片时，靠肉眼微调 `y + 5` 换台字体大小就全歪了！`NSAttributedString` 配合 `NSParagraphStyle` 就像“专业排版游标卡尺”，能精确量出任意字体、行距、富文本在限定宽度下的真实包围盒。

**精准测量与高性能缓存模板**：
```swift
let attrs: [NSAttributedString.Key: Any] = [
    .font: UIFont.monospacedDigitSystemFont(ofSize: 28, weight: .bold), // 等宽数字防进度跳动左右抖动！
    .foregroundColor: UIColor.label
]
let text = "86%" as NSString
let size = text.size(withAttributes: attrs)
// 精确居中绘制坐标：
let drawRect = CGRect(x: bounds.midX - size.width / 2, y: bounds.midY - size.height / 2,
                      width: size.width, height: size.height)
text.draw(in: drawRect, withAttributes: attrs)
```
- **大招细节**：动态跳动的倒计时/百分比数字务必用 **`UIFont.monospacedDigitSystemFont`**（等宽数字字体），否则数字从 `1` 变 `8` 时宽度忽宽忽窄，整个数字会在圆心左右发抖！
- **新手踩坑点**：① 长列表（如聊天记录）在 `heightForRowAt` 里每次滚动都重复调用多行 `boundingRect(with:options:.usesLineFragmentOrigin)` 计算高度导致滑动掉帧——必须按消息 ID 做高度缓存字典；② 多行测高忘了传 `.usesLineFragmentOrigin` 选项，算出来永远只有 1 行高度！

### 第 12 课 `【核心必学】` `Core Graphics` 上下文栈（`saveGState / restoreGState`）与渐变裁剪
`CGContext` 像“画家手里唯一一支画笔和一块可旋转画布”——如果你把画布顺时针转了 `30°`、把画笔设成红色虚线、又剪了个圆形遮罩，画完如果不还原，后面所有代码全都会歪着画成红色虚线还被圆框切掉！所以 Core Graphics 提供了**状态栈（`saveGState()` 存档 + `restoreGState()` 读档）**，就像游戏打 Boss 前先存个档，用完立刻一键回溯到干干净净的原始画布！

**安全渐变裁剪示范**：
```swift
override func draw(_ rect: CGRect) {
    guard let ctx = UIGraphicsGetCurrentContext() else { return }
    ctx.saveGState() // 存档：保护外部坐标系与裁剪区不被污染
    defer { ctx.restoreGState() } // 用 defer 确保无论中途如何 return 必配对读档！

    UIBezierPath(roundedRect: rect.insetBy(dx: 8, dy: 8), cornerRadius: 16).addClip()
    let colors = [UIColor.systemBlue.cgColor, UIColor.systemTeal.cgColor] as CFArray
    if let grad = CGGradient(colorsSpace: CGColorSpaceCreateDeviceRGB(), colors: colors, locations: [0, 1]) {
        ctx.drawLinearGradient(grad, start: .zero, end: CGPoint(x: rect.maxX, y: rect.maxY), options: [])
    }
}
```
- **新手踩坑点**：① 只写了 `saveGState()` 却漏写 `restoreGState()`（或中途 `return` 跳过了），导致后续绘制偏移错乱（养成立刻写 **`defer { ctx.restoreGState() }`** 的好习惯！）；② 在 `draw(_:)` 里频繁创建 `CGColorSpace` 或复杂路径，把不变对象提成静态常量更高效。

### 第 13 课 `【核心必学】` 高级图元：`CAGradientLayer`、`CAReplicatorLayer`（酷炫加载菊花/音波！）
想做微信语音跳动音波条、抖音脉冲雷达波纹，或者 12 瓣渐变加载菊花？新手往往在 `for` 循环里傻傻手写 12 个 `UIView` 加 12 个定时器动画，代码又臭又难同步。Core Animation 早就藏好了两大零位图神兵：**`CAGradientLayer`**（支持线性 `.axial`、径向 `.radial`、甚至圆锥扫描 `.conic` 渐变！）和 **`CAReplicatorLayer`**（“克隆复印机”，只写 1 个小圆点，就能按角度/位移/延迟自动克隆出 N 份！）。

**15 行代码零图片造极客加载菊花**：
```swift
let replicator = CAReplicatorLayer()
replicator.frame = CGRect(x: 0, y: 0, width: 60, height: 60)
replicator.instanceCount = 12                                      // 克隆 12 份
replicator.instanceTransform = CATransform3DMakeRotation(.pi * 2 / 12, 0, 0, 1) // 每份转 30°
replicator.instanceDelay = 1.0 / 12.0                              // 自动错开动画波浪相位！

let dot = CALayer()
dot.frame = CGRect(x: 27, y: 4, width: 6, height: 6)
dot.cornerRadius = 3; dot.backgroundColor = UIColor.systemBlue.cgColor
replicator.addSublayer(dot)

let anim = CABasicAnimation(keyPath: "opacity")
anim.fromValue = 1.0; anim.toValue = 0.15; anim.duration = 1.0; anim.repeatCount = .infinity
dot.add(anim, forKey: "fade")
```
- **新手踩坑点**：① `CAReplicatorLayer` 的 `frame` 忘了设置导致绕 `(0, 0)` 点旋转飞出屏幕外；② App 退到后台再切回前台时核心动画被系统默认移除停住——记得给无限循环动画加上 **`anim.isRemovedOnCompletion = false`**！

<details>
<summary>自测：为什么在 UIKit 中哪怕重写一个完全空白的 override func draw(_ rect: CGRect) {} 也会额外消耗大量内存？</summary>
只要子类实现了 draw(_:)，系统就会认为该视图需要 CPU 自定义位图绘制，从而为其 CALayer 分配一块按物理分辨率（宽高 × scale² × 4 字节）计算的完整 Backing Store 位图缓冲区；若只是纯色/圆角/渐变/路径，应改用 CAShapeLayer 或 CAGradientLayer 避开此开销。
</details>

## 阶段三：Core Animation、`CALayer` 与离屏渲染避坑（第 14–18 课）

### 第 14 课 `【核心必学】` `masksToBounds = true` + `shadowOpacity > 0` = 阴影瞬间消失！
这是 iOS 面试和日常业务排第一的双胞胎难题：“设计师给的卡片既要有 `16pt` 圆角裁切里面的大图，四周还要飘着一层柔和投影！”新手把 `cornerRadius`、`masksToBounds = true` 和 `shadowOpacity = 0.2` 写到同一个 `UIView` 上，一运行傻眼了——阴影消失得无影无踪！道理很简单：**`masksToBounds = true` 就像拿着剪刀沿边框把外面一切剪干净，而外阴影恰恰长在边框外面，一刀全剪没了！**

**零掉帧工业级双容器标准解法**：
```swift
// 外层容器：专门负责画柔和投影（严禁开启 masksToBounds！）
shadowView.layer.shadowColor = UIColor.black.cgColor
shadowView.layer.shadowOpacity = 0.12
shadowView.layer.shadowRadius = 12
shadowView.layer.shadowOffset = CGSize(width: 0, height: 6)
// ⚡ 性能核武：在 layoutSubviews 里明确提供 shadowPath，省去 GPU 逐像素扫描透明通道！
shadowView.layer.shadowPath = UIBezierPath(roundedRect: shadowView.bounds, cornerRadius: 16).cgPath

// 内层容器：填满 shadowView，专门负责圆角裁切图片内容！
clipView.layer.cornerRadius = 16
clipView.layer.masksToBounds = true
```
- **新手踩坑点**：① 加了阴影却死活不设 **`shadowPath`**，列表一滑动 GPU 每帧都要全像素动态计算阴影边界直接掉到 30fps；② 设了 `shadowPath` 却写在 `init` 里而不是 `layoutSubviews()` 里，屏幕适配变宽后阴影框还停留在原来的小方块里错位！

### 第 15 课 `【核心必学】` 什么操作会触发昂贵的离屏渲染（Offscreen Rendering）？
正常渲染像“画家直接往展板（帧缓冲区）上从底到顶一层层叠画，画完即忘”，快如闪电；而**离屏渲染**则是“遇到复杂裁切或遮罩时，GPU 被迫先另找一块临时白纸（离屏缓冲区），把多个图层合成完裁好，再搬回主展板”——上下文来回切换极度吃 GPU 带宽，列表里一排 8 张卡片同时触发就能让 120Hz ProMotion 旗舰机掉帧发热！

**四大离屏渲染高频元凶与排查法**：
1. **`layer.mask`**：给图层加复杂遮罩几乎必然触发离屏渲染（纯圆角/简单镂空优先用 `CAShapeLayer` 盖遮挡色或预处理图片）；
2. **圆角 + 子内容裁切**：iOS 9+ 给纯 `UIImageView` 设 `cornerRadius + clipsToBounds` 已由系统优化免离屏，但**复合容器（带背景色 + 子视图 + 边框）同时开启圆角裁剪**仍可能触发；
3. **未设 `shadowPath` 的动态阴影**；
4. **滥用 `shouldRasterize = true`**：如果视图内容每帧都在变（如播放动画或滚动文字），光栅化缓存反复失效重建，性能反而比不开更差！
- **1 秒抓凶手**：在 Xcode Simulator 菜单选 **`Debug → Color Off-screen Rendered`**（真机在 Instruments → Core Animation 里开），屏幕上所有触发离屏渲染的区域立刻糊上一层刺眼的**荧光黄色**！
- **新手踩坑点**：看到网上教程说“加 `shouldRasterize = true` 能优化圆角”，结果给每秒都在跳动的倒计时卡片加上了光栅化，帧率不升反降！

### 第 16 课 `【核心必学】` 隐式动画（独立子 Layer）vs 显式动画（`CABasicAnimation`）
为什么你改一个自己 `addSublayer` 加上去的独立 `CALayer` 的 `opacity` 或 `backgroundColor` 时，它会自动柔和过渡 `0.25s`（**隐式动画**），而改 `UIView.layer` 的属性却瞬间跳变？因为 `UIView` 作为根图层的 `delegate`，默认关闭了隐式动画，只在 `UIView.animate` 闭包里才放行！

**显式动画 `CABasicAnimation` 头号经典坑——播完瞬间弹回原位！**
```swift
// ❌ 千万别只加 anim 却不改真实属性，也别滥用 fillMode = .forwards + isRemovedOnCompletion = false！
// ✅ 正道：先更新 Model Layer 最终值，再补上从旧值到新值的显式动画！
let oldX = badgeLayer.position.x
let newX = oldX + 120
badgeLayer.position.x = newX // 1. 真实属性立刻到位（关闭隐式动画可在 CATransaction 里设 disableActions = true）

let anim = CABasicAnimation(keyPath: "position.x")
anim.fromValue = oldX
anim.toValue = newX
anim.duration = 0.35
anim.timingFunction = CAMediaTimingFunction(name: .easeInEaseOut)
badgeLayer.add(anim, forKey: "slideX")
```
- **关闭独立子 Layer 隐式动画**：列表滚动复用更新进度条不想出现延迟拖尾，用 `CATransaction.begin(); CATransaction.setDisableActions(true); ...; CATransaction.commit()` 一键消掉延迟感！
- **新手踩坑点**：抄老博客写 `isRemovedOnCompletion = false; fillMode = .forwards` 假装动画停在了终点，结果用户点屏幕上的新按钮完全点不中（因为真实 Model 坐标还停在原地！）。

### 第 17 课 `【核心必学】` 三棵渲染树真相：`Model / Presentation / Render`
你是否遇到过这种灵异事件：屏幕上有一个气球正慢慢从下往上飘（正在做 `UIView.animate` 或 `CABasicAnimation`），用户伸手去点正在半空飞行的气球，却怎么点都没反应；反而是去点它最终还没到达的屋顶位置，竟然点中了？！秘密全藏在 Core Animation 的**三棵树**里：
- **模型树（Model Layer Tree，`view.layer`）**：记录动画的**最终目标状态**——也是系统默认 `hitTest` 检测点击的依据！
- **呈现树（Presentation Layer Tree，`view.layer.presentation()`）**：记录**此时此刻屏幕上肉眼看到的真实飞行中途位置**；
- **渲染树（Render Tree）**：系统私有进程 `BackBoardd/RenderServer` 内部用于逐帧上屏的私有副本。

**点中飞行中按钮的唯一神技**：
```swift
// 在父视图的触摸或点击回调中，改用 presentation() 层的 frame 判断命中！
override func touchesBegan(_ touches: Set<UITouch>, with event: UIEvent?) {
    guard let pt = touches.first?.location(in: self) else { return }
    if let flyingFrame = balloonView.layer.presentation()?.frame, flyingFrame.contains(pt) {
        print("精准击中半空飞行中的气球！")
    }
}
```
- **新手踩坑点**：① 在 UIView 动画期间默认会关闭目标视图的交互，记得给动画选项加上 **`.allowUserInteraction`**；② `layer.presentation()` 在视图未上屏或非动画态时可能返回 `nil`，务必用可选绑定安全解包。

### 第 18 课 `【核心必学】` 弹簧物理动画 `UIViewPropertyAnimator`（可打断可拖动！）
老式 `UIView.animate` 像“点着引信的二踢脚”——一旦发射就只能干瞪眼等它播完，中途想停住或顺着手指往回拖根本做不到。而苹果自带抽屉面板、App 切换卡片那种“跟手拉到一半松开自动弹回、速度越快弹得越高”的顶级手感，全靠 **`UIViewPropertyAnimator`**：它把动画变成了一台**带进度条（`fractionComplete`）和物理弹簧（`UISpringTimingParameters`）的随时可暂停倒带机！**

**可手势驱动 + 可中途打断核心用法**：
```swift
let timing = UISpringTimingParameters(dampingRatio: 0.78)
let animator = UIViewPropertyAnimator(duration: 0.45, timingParameters: timing)
animator.addAnimations {
    self.sheetView.transform = .identity
}
// 手指拖动时实时绑定进度（0.0 ~ 1.0）：
// animator.fractionComplete = dragProgress
// 松手决定反向回弹还是继续滑完：
// animator.isReversed = shouldCancel
// animator.continueAnimation(withTimingParameters: nil, durationFactor: 0)
```
- **新手踩坑点**：① 创建了 `UIViewPropertyAnimator` 并拖拽后，用户离开页面未停止它，导致视图销毁时系统报错断言崩溃——切记在 `deinit` 或退出前按序调 `animator.stopAnimation(true)` 与 `finishAnimation(at: .current)`；② 在动画闭包里强引用 `self` 且将 `animator` 存为属性，忘记 `[weak self]` 引发循环引用内存泄漏！

<details>
<summary>自测：为什么使用 CABasicAnimation 做位移动画时，不推荐用 isRemovedOnCompletion = false + fillMode = .forwards 来让视图“停留在终点”？</summary>
fillMode = .forwards 只是让 Presentation Layer 的视觉假象停在终点，并没有真正更新 Model Layer 的坐标！这不仅会让动画对象常驻内存无法自动释放，还会导致点击热区与画面位置彻底错位（点画面点不中，点起点才触发）。正确做法是先直接修改 Model Layer 目标属性，再补加 fromValue → toValue 动画。
</details>

## 阶段四：响应者链、`hitTest` 与手势冲突（第 19–22 课）

### 第 19 课 `【核心必学】` `hitTest(_:with:)` 与 `point(inside:with:)`（反向遍历！）
手指点在屏幕上，UIKit 怎么知道你到底想点哪一个按钮？它像“从大楼顶层往下逐间敲门问谁在点的位置”：从 `UIWindow` 开始调用 `hitTest(_:with:)`，先问自己 `point(inside:with:)` 在不在框内，在的话再对 `subviews` **倒序（最晚添加、盖在最上面的子视图优先！）** 递归追问，直到找到最深层那个命中者！

**一线两大高频神技**：
```swift
// 神技 1：无形扩大关闭小图标“×”的点击热区，满足 Apple HIG 最低 44×44pt 触控标准！
final class ExpandedButton: UIButton {
    override func point(inside point: CGPoint, with event: UIEvent?) -> Bool {
        let dx = max(0, (44 - bounds.width) / 2)
        let dy = max(0, (44 - bounds.height) / 2)
        return bounds.insetBy(dx: -dx, dy: -dy).contains(point)
    }
}
// 神技 2：让凸出 TabBar 父容器顶部的中间大圆按钮也能响应点击——在父容器重写 hitTest，把坐标 convert 给子按钮主动询问！
```
- **新手踩坑点**：① 给一个 `20×20pt` 的子按钮扩了 `point(inside:)`，但它的父容器自己只有 `24×24pt`——手指落在父容器之外时，父容器自己在 `hitTest` 第一关就返回 `nil` 截断了遍历，子按钮根本没机会被问到！② 重写 `hitTest` 时忘了先判断 `isHidden || alpha <= 0.01 || !isUserInteractionEnabled`。

### 第 20 课 `【核心必学】` `UIGestureRecognizer` 竞争与 `require(toFail:)` / 并发识别
页面里同时装了“单击看详情、双击点赞、横滑切卡片、竖滑滚列表”，手势们就像“路口没红绿灯的四辆车”，全挤在一起互相抢事件！掌握 `UIGestureRecognizerDelegate` 的三个核心调度阀门，手势冲突立刻服服帖帖：

**三大标准仲裁模板**：
```swift
// 1. 单击与双击共存：让单击先等双击判定失败再触发（避免双击时先闪一下单击！）
singleTap.require(toFail: doubleTap)

// 2. 自定义横滑手势不抢 UIScrollView 竖滑：按速度矢量精准判定方向！
func gestureRecognizerShouldBegin(_ gr: UIGestureRecognizer) -> Bool {
    guard let pan = gr as? UIPanGestureRecognizer else { return true }
    let v = pan.velocity(in: self)
    return abs(v.x) > abs(v.y) // 仅当明显横向滑动时才启动本手势
}

// 3. 允许两个手势同时生效（如捏合缩放 + 双指旋转图片）：
func gestureRecognizer(_ gr: UIGestureRecognizer,
                       shouldRecognizeSimultaneouslyWith other: UIGestureRecognizer) -> Bool { true }
```
- **新手踩坑点**：① 给整个父视图加了 `UITapGestureRecognizer`（用来点空白收键盘），却忘了把 **`tap.cancelsTouchesInView = false`**，结果里面 `UITableViewCell` 的点击选中事件全被吞死没反应！② 盲目对所有手势都返回 `shouldRecognizeSimultaneouslyWith = true`，导致横滑卡片时底下的页面跟着满屏乱滚。

### 第 21 课 `【核心必学】` 排查“按钮怎么点都没反应？” 5 秒清单
“我明明写了 `addTarget`，怎么戳烂屏幕都没进回调？！”别猜来猜去乱加手势，老师傅总结的**“事件失踪 5 秒铁律排查表”**按顺序扫一眼，99% 的案子当场破案：

1. **查交互开关（最隐蔽！）**：目标视图或它的**任意一位祖先父视图**是不是 `isUserInteractionEnabled == false`？（牢记：**`UIImageView` 和 `UILabel` 默认就是 `false`！** 往 `UIImageView` 上塞了个子按钮，不把图片 `isUserInteractionEnabled` 改成 `true` 永远点不中！）；
2. **查可见性**：`isHidden == true` 或 **`alpha <= 0.01`** 的视图会被系统直接跳过不参与点击测试；
3. **查越界裁切**：哪怕没开 `clipsToBounds` 肉眼能看见按钮凸出在父视图外边，**超出父视图 `bounds` 范围的区域默认无法接收点击**！
4. **查透明盖板**：点一下 Xcode 底部的 **Debug View Hierarchy（3D 视图分层）** 旋转视角，看看是不是有个忘了移除的透明蒙层正严严实实盖在按钮上头；
5. **查手势劫持**：是不是外层容器挂了个 `cancelsTouchesInView = true` 的手势把触摸提前吃掉了！
- **新手踩坑点**：遇到点不中就病急乱投医地往按钮上套一层 `UITapGestureRecognizer`，掩盖了父视图尺寸写错成 `height = 0` 的真正病根。

### 第 22 课 `【核心必学】` 跨层无障碍（VoiceOver `isAccessibilityElement` / `accessibilityFrame`）
用系统 `UIButton` 时，苹果免费送了你全套盲人读屏（VoiceOver）与字体放大支持；可一旦你纯手绘了一个自定义评分星条或圆形滑块，在视障用户眼里它就是一块“沉默的黑砖”，甚至过不了欧美大厂或政府项目的合规审核！给自定义控件装上无障碍标签其实只需要 5 行代码，既显专业功底，也是大厂高级岗加分项。

**自定义滑动条无障碍标准接入**：
```swift
isAccessibilityElement = true
accessibilityLabel = "进度调节"
accessibilityValue = "\(Int(progress * 100))%"
accessibilityTraits = [.adjustable] // 声明可上下轻扫调节数值！

override func accessibilityIncrement() { progress = min(1, progress + 0.1) }
override func accessibilityDecrement() { progress = max(0, progress - 0.1) }
```
- **如何验货**：不需要猜，在 Mac 上打开 Xcode 菜单 **`Open Developer Tool → Accessibility Inspector`**，点一下瞄准镜图标指向模拟器的自定义控件，立刻看到它播报的文案、特征值与热区是否达标！
- **新手踩坑点**：① 把包含多个按钮的整个自定义父容器设成了 `isAccessibilityElement = true`，结果系统把里面的子按钮全部屏蔽了，读屏用户根本无法单独选中里面的按钮；② 数值变化后没同步更新 `accessibilityValue`，读屏器一直念旧数字。

<details>
<summary>自测：把一个可点击的 UIButton 添加为 UIImageView 的子视图，布局和位置都完全正常，为什么点击按钮时完全没有响应？</summary>
因为 UIImageView（以及 UILabel）的 isUserInteractionEnabled 默认值都是 false！在 hitTest 沿视图树向下查找响应者时，只要遇到任意父视图 isUserInteractionEnabled == false，就会直接跳过它及其所有子视图返回 nil。把该 UIImageView 的 isUserInteractionEnabled 设为 true 即可恢复正常点击。
</details>

## 阶段五：现代 SwiftUI 自定义 `Shape`、`Canvas` 与 `Layout` 协议（第 23–26 课）

### 第 23 课 `【核心必学】` 自定义矢量 `Shape`（自带动画 `animatableData`！）
进入 SwiftUI 时代，画一个动态波浪、缺角优惠券或雷达六边形再也不用繁琐管理 `layoutSubviews` 和 `CAShapeLayer` 生命周期！实现 **`Shape` 协议**就像“只写一张纯数学坐标系公式”，尺寸变了自动重算，更神奇的是：只要暴露一个 **`animatableData`** 计算属性，SwiftUI 就会自动以 60/120fps 帮你插值算出每一帧的丝滑形变！

```swift
struct WaveShape: Shape {
    var phase: CGFloat
    var animatableData: CGFloat {
        get { phase }
        set { phase = newValue }
    }
    func path(in rect: CGRect) -> Path {
        var p = Path()
        p.move(to: CGPoint(x: 0, y: rect.midY))
        for x in stride(from: 0, through: rect.width, by: 4) {
            let y = rect.midY + sin((x / rect.width) * .pi * 2 + phase) * 16
            p.addLine(to: CGPoint(x: x, y: y))
        }
        return p
    }
}
// 如需同时动画两个参数（如 phase 与 amplitude），把 animatableData 类型设为 AnimatablePair<CGFloat, CGFloat>！
```
- **新手踩坑点**：给 `Shape` 外面套了 `.animation(.linear)`，波浪却瞬间跳变没有平滑动画——99% 是忘了实现 **`var animatableData`**，SwiftUI 不知道该对哪个属性做逐帧插值！

### 第 24 课 `【核心必学】` SwiftUI `Canvas`（高性能千级粒子/图表直接绘）
如果你在 SwiftUI 里用 `ForEach(0..<1500)` 拼出 1500 个 `Circle()` 视图来做烟花粒子、实时音频频谱或股票 K 线图，SwiftUI 光维护这 1500 个 View 节点的 Diff 树就能把主线程跑冒烟！现代 SwiftUI 提供了 **`Canvas`**——一块绕过繁重 View 树、直接调用高性能底层 2D/Metal 渲染的“极速直绘画布”，配搭 **`TimelineView(.animation)`**，在 120Hz ProMotion 屏上稳稳画上千动态图形毫无压力！

**`TimelineView + Canvas` 丝滑帧动画骨架**：
```swift
TimelineView(.animation) { timeline in
    let t = timeline.date.timeIntervalSinceReferenceDate
    Canvas { context, size in
        for i in 0..<200 {
            let x = (sin(t + Double(i)) * 0.4 + 0.5) * size.width
            let y = Double(i) / 200.0 * size.height
            let rect = CGRect(x: x, y: y, width: 4, height: 4)
            context.fill(Path(ellipseIn: rect), with: .color(.cyan.opacity(0.7)))
        }
    }
}
```
- **超实用细节**：如果 `Canvas` 里需要画图标或复杂子视图，可以用 `symbols:` 参数提前注册 SwiftUI View，然后在闭包里 `context.resolveSymbol(id:)` 毫秒级重复盖章绘制！
- **新手踩坑点**：① 在 `Canvas` 渲染闭包里去修改外部 `@State` 变量（严禁在绘制期产生状态副作用，会触发死循环报警）；② 对于完全静态不变的复杂多图层图形，别忘了试试给普通视图加 **`.drawingGroup()`** 开启 Metal 离屏合并加速。

### 第 25 课 `【核心必学】` SwiftUI `Layout` 协议（`sizeThatFits` + `placeSubviews`）
以前在 SwiftUI 里写一个“自动换行的热门搜索标签流（FlowLayout）”简直是噩梦，得用 `GeometryReader` 配合 `PreferenceKey` 折腾两轮刷新还会闪烁。iOS 16+ 苹果终于端出了原生终极武器——**`Layout` 协议**！它和 UIKit 的 `onMeasure + onLayout` 异曲同工，只用实现两个清爽的纯函数：
- **`sizeThatFits(proposal:subviews:cache:)`**：根据父级给的建议空间 `proposal`，量完所有子视图算出容器自己最终要多大；
- **`placeSubviews(in:proposal:subviews:cache:)`**：遍历每个子视图调用 `subview.place(at:proposal:)` 精准摆坐标！

**极简 `FlowLayout` 核心逻辑**：
```swift
struct FlowLayout: Layout {
    var spacing: CGFloat = 8
    func sizeThatFits(proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) -> CGSize {
        let maxW = proposal.width ?? .infinity
        var x: CGFloat = 0, y: CGFloat = 0, rowH: CGFloat = 0
        for s in subviews {
            let sz = s.sizeThatFits(.unspecified)
            if x + sz.width > maxW && x > 0 { x = 0; y += rowH + spacing; rowH = 0 }
            x += sz.width + spacing; rowH = max(rowH, sz.height)
        }
        return CGSize(width: min(maxW, x), height: y + rowH)
    }
    func placeSubviews(in bounds: CGRect, proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) {
        var x = bounds.minX, y = bounds.minY, rowH: CGFloat = 0
        for s in subviews {
            let sz = s.sizeThatFits(.unspecified)
            if x + sz.width > bounds.maxX && x > bounds.minX { x = bounds.minX; y += rowH + spacing; rowH = 0 }
            s.place(at: CGPoint(x: x, y: y), proposal: ProposedViewSize(sz))
            x += sz.width + spacing; rowH = max(rowH, sz.height)
        }
    }
}
```
- **新手踩坑点**：① 在 `placeSubviews` 里把起点错写成了 `(0, 0)` 而不是 **`(bounds.minX, bounds.minY)`**，导致容器被加上 `.padding()` 后所有子标签全跑偏飞到左上角！② 面对上百个子项时把重复测算结果放进 `cache` 参数避免重复调 `sizeThatFits`。

### 第 26 课 `【核心必学】` 毕业实战：用 `CAShapeLayer` 与 SwiftUI 各实现一套圆环仪表盘 + 可放大热区图标按钮
把前面 25 课的硬核内功落到真刀真枪的双栈对比作品里！同时写一版 **UIKit 经典版** 和一版 **SwiftUI 现代版**，放进你的个人作品集或面试演示 Demo，直接降维打击普通只会拖 Storyboard 的候选人！

**工业级 5 项硬核验收清单**：
1. **双栈圆环仪表盘**：UIKit 版采用 `CAShapeLayer` + `CAGradientLayer` 渐变环 + 等宽数字 `UILabel`（零 `draw(_:)` 位图膨胀）；SwiftUI 版采用 `Shape` + `animatableData` 平滑驱动进度动画；
2. **双容器零离屏圆角阴影卡片**：外层专画阴影并动态更新 `shadowPath`，内层 `masksToBounds = true` 裁切圆角内容；
3. **暗黑模式全适配**：UIKit 通过 `registerForTraitChanges` 动态更新 `CALayer` 的 `cgColor`，深浅色一键丝滑切换无白边残留；
4. **44×44pt 隐形扩热区按钮 + 无障碍**：UIKit 重写 `point(inside:with:)`，SwiftUI 用 `.frame(minWidth: 44, minHeight: 44).contentShape(Rectangle())`，并补全 VoiceOver 标签与数值朗读；
5. **性能终验**：在 Xcode 打开 `Color Off-screen Rendered` 确认**零荧光黄块**，进出页面用 Instruments → Leaks 确认**零循环引用内存泄漏**！
- **新手踩坑点**：验收只在默认亮色模式和竖屏看了一眼就收工——务必真机/模拟器测一遍 **横竖屏旋转 + 暗黑模式切换 + 系统最大动态字体**，全都稳如泰山才算真正出师！

<details>
<summary>自测：为什么在 UIKit 中把一个 View 的 layer.cornerRadius 设为 12 且 masksToBounds = true 后，给它加的阴影会彻底消失？</summary>
masksToBounds = true 会沿层边界裁切掉所有超出圆角矩形之外的绘制内容，而外投影阴影恰恰画在边界之外！正确做法是用两层视图：外层透明容器专画阴影（masksToBounds = false + 设置 shadowPath），内层子视图负责圆角内容裁切。
</details>

## 附录 A：UIKit ↔ SwiftUI 自定义对照速查
| 能力 | UIKit / Core Animation | SwiftUI (iOS 16+) |
| :--- | :--- | :--- |
| **自定义矢量路径** | `UIBezierPath` + `CAShapeLayer` | `Shape` + `animatableData` |
| **高频自绘图表/粒子** | `draw(_:)` / Metal | `Canvas` + `TimelineView` |
| **自定义流式容器** | `layoutSubviews` + `intrinsicContentSize` | `Layout` 协议 |
| **扩大按钮热区** | `point(inside:with:)` | `.contentShape(Rectangle())` |

## 附录 B：配套阅读
- 整体 iOS 基础与上架 → [《Apple / iOS 开发》](../apple-dev-course/apple_dev_course.html)
- Shader 与实时 GPU 渲染 → [《OpenGL ES 图形开发》](../opengl-es-graphics-course/OpenGL与OpenGL_ES跨平台图形开发实战教程.html)

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 给圆角卡片加阴影永远双层视图 + 提前设 shadowPath，而且别随便重写空 draw(_:) 白吃几 MB 位图内存；暗黑模式切换一定要手动刷新 CALayer 的 cgColor！
2. 遇到“自定义按钮点不中” 90% 逃不过 4 个原因：父 View bounds 裁掉了凸出部分 / UIImageView 默认 isUserInteractionEnabled = false / 旋转后还在读 frame / 忘了给 CABasicAnimation 更新真实 Model 属性！
3. 真机调试滑不顺手先开 Color Off-screen Rendered 抓离屏黄块，再用 Debug View Hierarchy 一键旋转 3D 看是哪层透明 View 偷挡了手势！

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：同时写 `cornerRadius` + `masksToBounds = true` + `shadow` 直接把圆角和阴影废掉或触发离屏渲染掉帧、扩热区没重写 `point(inside:with:)` 点不到小按钮、误改 `transform` 后还按 `frame` 算布局错乱。救火顺序：① 阴影放外层容器、圆角裁切放内层或显式传 `shadowPath`；② 真机开 Color Offscreen-Rendered 高亮排查黄块；③ 缩放旋转场景改用 `bounds + center`。

### 三、随身工具箱与老手组合口诀
- Xcode Debug View Hierarchy（3D 旋转透视重叠层与约束）
- Instruments（Core Animation + Time Profiler + Leaks 抓掉帧黄块与泄漏）
- Color Off-screen Rendered / Blended Layers（真机渲染优化标配开关）

> **组合用法口诀**：静态矢量优先 `CAShapeLayer` + `UIBezierPath` → 性能用 Instruments Core Animation 盯掉帧与离屏黄块 → 新组件优先对标 SwiftUI `Shape/Canvas/Layout`。

### 四、「一招验真」带徒弟自检
- **通关动作**：做一个 20pt 小图标但点击热区达 44×44pt 的按钮（重写 `point(inside:)`），并用阴影外层 + 裁切内层双容器实现零离屏渲染的圆角卡片阴影。
