# iOS 自定义 View 精通：UIKit / Core Graphics / CALayer / SwiftUI Canvas

> **官方权威文档直链**（适配基线：`iOS 17/18+ · Swift 5.10/6 · UIKit & SwiftUI · 需 macOS + Xcode` · 核验 `2026-12`）：[Apple Core Animation 指南](https://developer.apple.com/documentation/quartzcore) · [Apple Core Graphics](https://developer.apple.com/documentation/coregraphics) · [SwiftUI Canvas](https://developer.apple.com/documentation/swiftui/canvas) · [SwiftUI Layout 协议](https://developer.apple.com/documentation/swiftui/layout)
> *平台提醒：编译运行 SwiftUI / UIKit 真机调试与上架 iOS **必须使用 macOS + Xcode**！*

> **前置与定位**：紧接 [《Apple / iOS 开发》](../apple-dev-course/apple_dev_course.html)。系统按钮卡片人人会拖，真正区分中高级 iOS 工程师的，是 **亲手吃透 `frame/bounds`、`CALayer` 渲染树与离屏渲染、`hitTest` 手势冲突、以及现代 SwiftUI `Shape`/`Canvas`/`Layout` 协议！**

## 阶段一：`UIView` 几何本质、生命周期与自动布局（第 1–7 课）

### 第 1 课 `【核心必学】` **`UIView` 和 `CALayer` 的真实分工**
每个 `UIView` 背后都有一个 `CALayer`（渲染奴隶）：**`CALayer` 管显示内容、阴影、圆角与动画；`UIView` 是它的管家，额外负责触摸事件（`UIResponder`）和 Auto Layout！**

### 第 2 课 `【核心必学】` 彻底吃透 **`frame`、`bounds`、`center` 与 `anchorPoint`**
- `frame`：**自己在父 View 坐标系**里的位置尺寸（旋转 `transform` 后 `frame` 会变成外接大框，**别再读/写已旋转 View 的 `frame`！改用 `bounds + center`！**）；
- `bounds`：**自己内部坐标系**的原点与大小（改 `bounds.origin` 就是 **`UIScrollView` 滚动的底层原理！**）。

### 第 3 课 `【核心必学】` 交互模拟：亲手拖动 `bounds.origin` 与 `anchorPoint`！
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `ios_frame_bounds_lab`。

### 第 4 课 `【核心必学】` `layoutSubviews` vs `setNeedsLayout` vs `layoutIfNeeded`
- **`setNeedsLayout()`**：异步打“脏标记”，等下一个 RunLoop 渲染周期统一重排（**性能好！**）；
- **`layoutIfNeeded()`**：**立刻同步**触发布局（常用来配合约束变更放进 `UIView.animate` 里做平滑动画！）。
- **死循环巨坑**：绝不要在 `layoutSubviews()` 里无条件再调 `setNeedsLayout()` 或改自己约束引发无限递归！

### 第 5 课 `【核心必学】` 自适应大小：`intrinsicContentSize`、`Hugging` 与 `Compression`
自定义标签/徽章想在 `UIStackView` 和 Auto Layout 里自动撑开不写死宽高？重写 **`intrinsicContentSize`**，内容变了就调 **`invalidateIntrinsicContentSize()`**！

### 第 6 课 `【核心必学】` 抗锯齿清晰度：`point`（逻辑点）vs `pixel`（物理像素 `@2x/@3x`）
画 `1px` 极细分割线别写 `height = 1`（在 `@3x` 屏上是 3 物理像素太粗！），用 **`1.0 / traitCollection.displayScale`**，并留意 `contentScaleFactor`！

### 第 7 课 `【核心必学】` `init(frame:)` vs `init?(coder:)` 与暗黑模式 `registerForTraitChanges`
支持 iOS 17+ 新 API `registerForTraitChanges([UITraitUserInterfaceStyle.self])`，在深浅色切换时动态更新 `CALayer` 的 `cgColor`（**`CGColor` 不会自己跟着暗黑模式变！必须手动刷新！**）。

## 阶段二：Core Graphics、`UIBezierPath` 与高性能自绘（第 8–13 课）

### 第 8 课 `【核心必学】` **别盲目重写 `draw(_ rect:)`！**（显存杀手真相）
空重写一个 `override func draw(_ rect: CGRect) {}` 都会让 UIKit 给整个 View 分配一块 **全尺寸 `w×h×4×scale²` 后备位图内存**！能用 `CAShapeLayer`、`CAGradientLayer` 或 `UIImageView` 拼的，就别开 `draw(_:)`！

### 第 9 课 `【核心必学】` 现代绘制模板：`UIBezierPath` 与 `CAShapeLayer` 矢量进度环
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

### 第 10 课 `【核心必学】` 离屏渲染生成图片：弃用老 API，换 `UIGraphicsImageRenderer`！
支持广色域与自动 `@2x/@3x` 且省内存。

### 第 11 课 `【核心必学】` Core Text / `NSAttributedString` 精确文字排版与测量
画居中数字用 `boundingRect` + `NSParagraphStyle`；高性能弹幕/长文本列表避开重复算文本高度（做高度缓存字典！）。

### 第 12 课 `【核心必学】` `Core Graphics` 上下文栈（`saveGState / restoreGState`）与渐变裁剪
在 `draw(_:)` 里做缩放/旋转/裁剪前必配对 `saveGState()` 与 `restoreGState()`！

### 第 13 课 `【核心必学】` 高级图元：`CAGradientLayer`、`CAReplicatorLayer`（酷炫加载菊花/音波！）
`CAReplicatorLayer` 把 1 个小圆点复制旋转 12 份并自动错开动画延迟，15 行代码零图片做出极客级活动指示器！

<details>
<summary>自测：为什么在 UIKit 中哪怕重写一个完全空白的 override func draw(_ rect: CGRect) {} 也会额外消耗大量内存？</summary>
只要子类实现了 draw(_:)，系统就会认为该视图需要 CPU 自定义位图绘制，从而为其 CALayer 分配一块按物理分辨率（宽高 × scale² × 4 字节）计算的完整 Backing Store 位图缓冲区；若只是纯色/圆角/渐变/路径，应改用 CAShapeLayer 或 CAGradientLayer 避开此开销。
</details>

## 阶段三：Core Animation、`CALayer` 与 **离屏渲染避坑**（第 14–18 课）

### 第 14 课 `【核心必学】` **`maskToBounds = true` + `shadowOpacity > 0` = 阴影瞬间消失！**
最经典 iOS 双胞胎需求：“圆角卡片还要带投影！”——正道：**外层透明 View 只放 `shadow`（`masksToBounds = false`），内层子 View 放 `cornerRadius` + `masksToBounds = true`**，并且**务必设置 `shadowPath`** 让 GPU 不用逐像素算阴影（帧率飙升！）。

### 第 15 课 `【核心必学】` 什么操作会触发昂贵的 **离屏渲染（Offscreen Rendering）**？
`layer.mask` 复杂遮罩、圆角裁剪叠加子内容/阴影（未优化路径）、`shouldRasterize = true` 未缓存命中。打开真机 Simulator/Xcode **`Color Off-screen Rendered`** 一秒满屏黄块现形！

### 第 16 课 `【核心必学】` 隐式动画（独立子 Layer）vs 显式动画（`CABasicAnimation`）
**陷阱**：`CABasicAnimation` 默认播完会弹回原位！**务必先改 Model Layer 的真实属性目标值**，再添加 `fromValue → toValue` 动画，别滥用 `isRemovedOnCompletion = false + fillMode = .forwards`（会导致动画假象与真实点击热区错位！）。

### 第 17 课 `【核心必学】` 三棵渲染树真相：`Model / Presentation / Render`
一个正在飞动的按钮点不中？因为触摸 `hitTest` 默认测的是终点 **Model Layer**！想点中飞行中的动画元素要读 `layer.presentation()`！

### 第 18 课 `【核心必学】` 弹簧物理动画 `UIViewPropertyAnimator`（可打断可拖动！）
现代 iOS 手感灵魂：跟手拖到一半松开或反拖都能丝滑接续物理速度，告别僵硬匀速直线！

## 阶段四：响应者链、`hitTest` 与手势冲突（第 19–22 课）

### 第 19 课 `【核心必学】` **`hitTest(_:with:)` 与 `point(inside:with:)`**（反向遍历！）
寻找最佳响应者从最外层 `UIWindow` 开始，对 `subviews` **倒序（最上面优先！）** 查询。
- **神技 1**：给小图标 `×` **扩大点击热区到 `44×44pt`**（Apple HIG 最低触控标准！）；
- **神技 2**：让凸出父 View 边界的圆按钮也能点中！
```swift
override func point(inside point: CGPoint, with event: UIEvent?) -> Bool {
    bounds.insetBy(dx: -12, dy: -12).contains(point) // 四周各无形扩大 12pt 点击热区！
}
```

### 第 20 课 `【核心必学】` `UIGestureRecognizer` 竞争与 `require(toFail:)` / 并发识别
单击与双击并存用 `singleTap.require(toFail: doubleTap)`；自定义滑动手势别乱吃掉 `UIScrollView` 竖滑，实现 `gestureRecognizerShouldBegin` 判断速度方向 `abs(v.x) > abs(v.y)`！

### 第 21 课 `【核心必学】` 排查“按钮怎么点都没反应？” 5 秒清单
① `isUserInteractionEnabled == false`（`UILabel`/`UIImageView` 默认就是 `false`！）；② `alpha <= 0.01` 或 `isHidden == true`；③ 超出父 View `bounds` 范围；④ 被上层透明 View 挡住；⑤ 手势吞掉了事件。

### 第 22 课 `【核心必学】` 跨层无障碍（VoiceOver `isAccessibilityElement` / `accessibilityFrame`）
确保自定义控件同样能被读屏器正确念出标签、数值与增减操作。

## 阶段五：**现代 SwiftUI 自定义 `Shape`、`Canvas` 与 `Layout` 协议**（第 23–26 课）

### 第 23 课 `【核心必学】` 自定义矢量 `Shape`（自带动画 `animatableData`！）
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
```

### 第 24 课 `【核心必学】` SwiftUI **`Canvas`**（高性能千级粒子/图表直接绘）
结合 `TimelineView(.animation)` 在 60/120Hz ProMotion 屏上流畅画出成百上千粒子、星轨或 K 线图，不会撑爆 SwiftUI View 树！

### 第 25 课 `【核心必学】` SwiftUI **`Layout` 协议**（`sizeThatFits` + `placeSubviews`）
iOS 16+ 原生打造 `FlowLayout`、径向菜单或瀑布流，彻底告别老式 `GeometryReader + PreferenceKey` 奇技淫巧！

### 第 26 课 `【核心必学】` 毕业实战：用 `CAShapeLayer` 与 SwiftUI 各实现一套圆环仪表盘 + 可放大热区图标按钮
验收：暗黑模式自动变色、`shadowPath` 无掉帧、热区 `≥44pt`、Instruments 零离屏黄块与零内存泄漏！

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
