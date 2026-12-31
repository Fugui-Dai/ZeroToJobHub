# Figma 界面设计从零到交付：Auto Layout、组件变量、原型与前端协作（14 课 + 3 附录）


> **边界与合规/安全提示**：商用界面项目严禁直接使用未授权字体、版权图片或盗版图标库；对外分享原型或源文件时，务必关闭不必要的“可编辑/允许复制导出”权限，涉及真实客户姓名、手机号、订单号或财务报表金额等敏感信息时必须先做脱敏替换。
> **主流设计工具**：推荐使用 **Figma 桌面客户端 / 浏览器版**，搭配 **VS Code** 核对切图、Design Token JSON 与 Dev Mode 前端参数（勿用系统画图工具做界面交付）。

## 阶段一：工作流认知、画板网格与视觉基础（第 1–3 课）

### 第 1 课 界面设计全流程：线框 → 视觉 → 原型 → 交付等 2 个连续主题

#### 1. 界面设计全流程：线框 → 视觉 → 原型 → 交付

做 UI 设计不是打开软件就开始挑渐变色和圆角。专业团队把一个需求拆成四个可验证的阶段，上一阶段不拍板，绝不盲目进入下一阶段：

```text
[1. 线框 Wireframe]     [2. 高保真视觉 UI]      [3. 交互原型 Prototype]   [4. 交付 Dev Mode]
灰阶框图确认信息架构 ──► 套用字号/色彩/组件库 ──► 连线验证状态与跳转逻辑 ──► 标注/切图/Token 交接
   产出：流程图/草图        产出：响应式多端页面      产出：可点击评审链接        产出：研发走查清单
```

| 阶段 | 核心问题 | 严禁提前做的事 |
| --- | --- | --- |
| 线框图 | 字段全不全、流程通不通、主次清晰吗？ | 抠阴影、调图标描边、挑配图 |
| 高保真视觉 | 对比度达标吗、层次清楚吗、风格统一吗？ | 脱离组件库手画几十个散装按钮 |
| 交互原型 | 空态/加载/报错/弹窗关闭怎么走？ | 只连一条“理想成功路径” |
| 开发交付 | 间距/圆角/切图/Token 能不能直接写代码？ | 发一张截图让前端靠肉眼量像素 |

#### 2. Figma 界面分区与高频快捷键（Win / macOS 对照）

Figma 画布只有四个固定区域：**顶部工具栏**（选择/画板/形状/钢笔/文字/评论）、**左侧面板**（Layers 图层、Assets 组件库、Pages 页面）、**中间无限画布**、**右侧属性栏**（Design / Prototype / Dev Mode）。

| 操作 | Windows | macOS | 高频场景 |
| --- | --- | --- | --- |
| 移动 / 选择工具 | `V` | `V` | 默认回到安全指针 |
| 新建 Frame 画板 | `F` | `F` | 创建页面与模块容器 |
| 矩形 / 椭圆 / 文字 | `R` / `O` / `T` | `R` / `O` / `T` | 基础元素快速绘制 |
| 测量选中项到目标间距 | 选中后按住 `Alt` 悬停 | 选中后按住 `Option` 悬停 | 核对 8pt 网格间距 |
| 添加 / 移除 Auto Layout | `Shift + A` / `Alt + Shift + A` | `Shift + A` / `Option + Shift + A` | 构建自适应布局 |
| 创建组件 / 拆离实例 | `Ctrl + Alt + K` / `Ctrl + Alt + B` | `Cmd + Option + K` / `Cmd + Option + B` | 组件封装与谨慎拆离 |
| 穿透选中深层子元素 | `Ctrl` + 单击 | `Cmd` + 单击 | 无需反复双击进组 |
| 快速命令搜索 | `Ctrl + /` | `Cmd + /` | 调取插件与对齐命令 |
| 复制样式 / 粘贴样式 | `Ctrl + Alt + C` / `V` | `Cmd + Option + C` / `V` | 统一填充与描边 |
| 显示/隐藏布局网格 | `Shift + G` | `Shift + G` | 随时检查对齐与出血 |

> **避坑**：别用 `Ctrl + G`（Group）打包页面区块。画布整理先习惯 `F`（Frame）和 `Shift + A`（Auto Layout），这是后面一切响应式和开发对齐的地基。

### 第 2 课 Frame 与 Group 的本质区别：为什么画板绝不能用 Group 代替等 2 个连续主题

#### 1. Frame 与 Group 的本质区别：为什么画板绝不能用 Group 代替

很多转行自 Photoshop 的新手把 Frame 和 Group 当成一回事，结果交接给前端时到处是错位。

| 对比维度 | Group（编组） | Frame（画板/容器） |
| --- | --- | --- |
| 尺寸与边界 | 完全由子元素外接矩形决定 | 拥有独立宽高，可比子元素大或小 |
| 背景色 / 描边 / 圆角 | 不支持（只能给子元素加） | 原生支持填充、描边、圆角、投影 |
| 裁剪溢出（Clip content） | 不支持 | 支持（做卡片图片裁切、滚动视口必备） |
| 布局网格（Layout Grid） | 不支持 | 支持（12 栅格/移动端 4 列） |
| Constraints 约束 / Auto Layout | 不支持 | 原生支持 |
| 对应前端 HTML 概念 | 无实体（仅编辑辅助） | 真正的 `<div>` / `<section>` 盒子 |

**判断口诀**：只要这个元素以后会变成一个盒子（按钮、卡片、弹窗、导航栏、页面），**一律用 Frame**；只有临时把几条矢量线段绑在一起挪位置时，才用 Group。

#### 2. 4pt / 8pt 间距系统与三端画板网格规范（1440 / 390 / 750）

随意输入 `13px`、`17px`、`23px` 会让前端代码里塞满魔法数字。工业界通用 **8pt 基数系统**，局部紧凑图标与文字微调允许使用 **4pt 半格**：

- 常用间距阶梯：`4` / `8` / `12` / `16` / `20` / `24` / `32` / `40` / `48` / `64` / `80`。
- 圆角阶梯：`4`（输入框/标签）、`8`（按钮/小卡片）、`12`（常规卡片）、`16`（弹窗/抽屉）、`999`（胶囊按钮/头像）。

| 终端 | 基准画板宽度 | 推荐列数（Grid） | Margin（左右边距） | Gutter（列间距） | 备注 |
| --- | --- | --- | --- | --- | --- |
| 桌面 Web / SaaS | `1440px` | 12 列（居中内容区 `1200px`） | `120px` 或流式 `32px` | `24px` | 同时补一张 `1280px` 断点检查 |
| 移动端 App / H5 | `390px` | 4 列 | `16px` | `12px` | 兼容 `375px` 小屏无横向滚动 |
| 微信小程序设计稿 | `750px`（`2x` 基准） | 4 列 | `32px`（即 `32rpx`） | `24px` | 交付前务必写明 `1px = 1rpx` |

> **实操建议**：把三端 Grid 存成 Grid Style，新建页面直接一键挂载。`Shift + G` 随时开关检查元素是否严格落在列边缘。

### 第 3 课 形状、钢笔工具、布尔运算与蒙版（Mask）实战等 2 个连续主题

#### 1. 形状、钢笔工具、布尔运算与蒙版（Mask）实战

无需在 Figma 里画复杂插画，但必须熟练掌握图标修正与容器裁切：

1. **钢笔工具（`P`）**：直线点单击、曲线点拖出手柄；按住 `Shift` 锁定 `0° / 45° / 90°`；画完按 `Esc` 退出节点编辑，矢量图标统一把 `Stroke` 对齐设为 `Center` 或 `Inside` 并保持整数坐标。
2. **四种布尔运算（非破坏性，保留子图形）**：
   - `Union`（联集）：合并成一个外轮廓（如气泡框 = 圆角矩形 + 小三角）。
   - `Subtract`（减去顶层）：挖空（如环形图标、搜索框缺口）。
   - `Intersect`（交集）：只保留重叠区（如水滴形高光）。
   - `Exclude`（排除重叠）：保留不重叠区。
   - **切图前才 Flatten**：只有确定不会再改形状、需要导出干净 SVG 时，再右键 `Flatten` 或 `Outline Stroke`。
3. **蒙版（Mask）与 Clip content 的选择**：
   - 头像/banner 矩形圆角裁切 → 优先用 Frame 的 **Clip content**，性能更好且前端可以直接用 `overflow: hidden`。
   - 异形/渐变透明遮罩（如文字渐隐、地图聚光灯）→ 把遮罩形状放在底层，选中遮罩与内容按 `Ctrl + Alt + M`（Win）/ `Cmd + Control + M`（macOS）设为 Mask。

#### 2. 排版与文字样式：字号阶梯、行高、字重与中英混排细节

界面里 80% 的信息是文字，字体排版混乱会直接拉低产品可信度。

| 语义角色 | 字号（px） | 行高（px / 倍数） | 字重（Weight） | 适用位置 |
| --- | --- | --- | --- | --- |
| Display / 大标题 | `32`–`40` | `1.2`–`1.25` | `600`–`700` | 落地页主标题、大屏核心指标 |
| H1 页面标题 | `24` | `32`（1.33） | `600` | 页面顶部主标题 |
| H2 区块标题 | `18`–`20` | `26`–`28` | `600` | 卡片组、弹窗标题 |
| Body 正文 | `14`–`16` | `22`–`24`（1.5） | `400` | 列表、表单说明、正文阅读 |
| Caption 辅助文案 | `12` | `18`（1.5） | `400` | 时间戳、表单校验、角标说明 |

**中英混排与数字铁律**：
- 金额、表格数值、倒计时必须开启 OpenType **`Tabular numbers`（等宽数字）**，否则数值变动时整列会左右抖动。
- 中文行高不要低于 `1.4`，英文全大写短标签（如 `BETA`、`NEW`）可适当加字间距 `Letter spacing: +4%`。
- 不要随意使用低于 `12px` 的正文，桌面端最小辅助字也尽量守住 `12px`（移动端徽章数字例外为 `10px–11px`）。
- 同一套界面中文主字体建议固定（如系统默认 `PingFang SC` / `Microsoft YaHei` 或商用免费 `Noto Sans SC` / `MiSans`），**切勿把未获商用授权的个人免费字体放进公司产品设计稿**。

---

## 阶段二：色彩无障碍、Auto Layout 与响应式（第 4–6 课）

### 第 4 课 色彩体系与 WCAG AA 无障碍对比度（4.5:1 / 3:1）等 2 个连续主题

#### 1. 色彩体系与 WCAG AA 无障碍对比度（4.5:1 / 3:1）

浅灰白底配浅灰字是新手最爱犯的“自以为高级、实则看不清”错误。设计稿交付前必须过 **WCAG 2.1 AA 级对比度**底线：

| 元素类型 | 最低对比度（AA） | 推荐对比度（AAA） | 典型反例 |
| --- | --- | --- | --- |
| 常规正文（< 18px 常规 / < 14px 加粗） | **4.5 : 1** | 7.0 : 1 | 白底上用 `#BDBDBD` 做正文（仅 1.8:1） |
| 大字号标题（>= 18px 常规 / >= 14px 加粗） | **3.0 : 1** | 4.5 : 1 | 彩底白字亮度过高导致发虚 |
| 按钮边框、表单轮廓、状态图标 | **3.0 : 1** | — | 输入框边框 `#F2F2F2` 几乎隐形 |

**实用色板分工公式（60 / 30 / 10）**：
- `60%` 中性背景与表面色：页面底色、卡片底色、分割线、三级文字（主文字 `#111827`、次文字 `#4B5563`、弱提示 `#6B7280`，确保白底上至少 4.6:1）。
- `30%` 品牌主色：导航激活态、主按钮、链接、关键图表高亮（每个主色派生 50–900 十阶色阶，浅色背景用 50/100，悬停用 700）。
- `10%` 语义状态色：`Success`（绿）、`Warning`（橙/琥珀）、`Error/Danger`（红）、`Info`（蓝）。**不要只靠颜色表达状态**，报错必须同时配图标 + 文字说明，照顾色弱用户。

#### 2. Auto Layout 核心机制：方向、Spacing / Gap 与 Padding 盒模型

Auto Layout 就是 Figma 里的 **CSS Flexbox**。掌握它之后，改按钮文案再也不用手动拉背景框。

```text
+------------ Padding Top ------------+
|   +--------+   Gap   +----------+   |
| L |  图标  | ◄─────► | 立即提交  | R |
|   +--------+         +----------+   |
+----------- Padding Bottom ----------+
```

核心属性一次记全：
1. **Direction（排列方向）**：`Vertical`（纵向，如整张表单）、`Horizontal`（横向，如按钮/导航栏）、`Wrap`（自动换行，如标签云）。
2. **Alignment（九宫格对齐）**：控制子元素在主轴和交叉轴的对齐方式；把间距模式从固定数值改为 **`Auto`（等同 `space-between`）**，左右两组元素会自动贴紧容器两端。
3. **Gap（间距）**：子元素之间的统一间隙（对应 CSS `gap`）。
4. **Padding（内边距）**：内容区到容器边框的距离，支持四边独立设置（例如按钮 `Top/Bottom: 10`，`Left/Right: 20`）。
5. **Strokes included in layout**：勾选后描边会占布局空间，对应 CSS `box-sizing: border-box`，强烈建议开启以防边框叠加后宽高多出 `2px`。

### 第 5 课 三种尺寸模式：Hug / Fill / Fixed 与防溢出截断规律等 2 个连续主题

#### 1. 三种尺寸模式：Hug / Fill / Fixed 与防溢出截断规律

Auto Layout 出错 90% 是因为父子容器的尺寸模式互相打架。用这张表彻底理清：

| 模式 | 对应 CSS 思维 | 行为解释 | 典型用法 |
| --- | --- | --- | --- |
| `Fixed`（固定） | `width: 320px` | 宽高写死，不随内容或父容器变化 | 弹窗宽度、侧边栏、头像、图标 |
| `Hug contents`（包裹内容） | `width: fit-content` | 像保鲜膜一样紧贴子元素 + Padding | 按钮、标签 Tag、徽章 Badge |
| `Fill container`（撑满容器） | `flex: 1` / `width: 100%` | 自动拉伸填满父容器剩余空间 | 卡片内标题、表单输入框、分栏主区 |

**避坑三条铁律**：
- 只有父容器本身是 Auto Layout 时，子元素才能选择 `Fill container`。
- **防死锁**：父级设 `Hug`，子级又想设 `Fill` 会互相矛盾，Figma 会自动把其中一个退回 `Fixed`。记住：**外层定宽（Fixed/Fill），内层才能 Fill；内层定内容（Hug/Fixed），外层才能 Hug**。
- **防长文案撑爆卡片**：卡片内的标题文字设为 `Fill container` + 高度 `Hug`，并在 Text 设置里打开 `Truncate text`（限制最大行数，超长自动变 `...`）。

#### 2. Auto Layout 进阶：Wrap 换行、Absolute Position 与 Min/Max 约束

1. **Wrap（自动换行）**：用于筛选标签组、商品卡片网格。启用后会出现两个独立间距参数——**横向间距（Horizontal gap）**与**纵向行距（Vertical gap）**；子卡片配合 `Min width` 使用，就能在拖拽画板宽度时自然折行，不必再手动画多套布局。
2. **Absolute Position（绝对定位）**：图标右上角的红点角标、卡片右上角的“热销”角标、轮播图上的左右箭头——选中子元素点击属性栏右上角 `Ignore auto layout` 图标，它就脱离文档流，随后用 Constraints 锁在父容器右上角（`Right` + `Top`），同时父容器依然保持正常的 Auto Layout 排布。
3. **Min / Max Width & Height（最小/最大宽高）**：
   - 给按钮设 `Min width: 88px`：文字只有“确定”两字时不会缩成小方块，文字变成“保存并提交审核”时又能正常撑宽。
   - 给弹窗或正文阅读区设 `Max width: 720px`：大屏下不会拉成一行 100 个字的阅读灾难。
   - 给卡片网格项设 `Min width: 240px`、`Max width: 360px`：配合 `Fill` + `Wrap`，一张画板即可验证平板与桌面两种密度。

### 第 6 课 Constraints 约束与栅格响应：让桌面页安全缩放到平板与手机等 2 个连续主题

#### 1. Constraints 约束与栅格响应：让桌面页安全缩放到平板与手机

Auto Layout 解决的是“容器内部元素怎么排”，而 **Constraints（约束）** 解决的是“非 Auto Layout 的父 Frame 缩放时，子元素往哪靠边”。

| 子元素场景 | 水平约束 | 垂直约束 | 缩放表现 |
| --- | --- | --- | --- |
| 顶部导航栏 | `Left and right` | `Top` | 宽度随页面拉伸，始终吸顶 |
| 右下角悬浮按钮 | `Right` | `Bottom` | 始终锁在屏幕右下角 |
| 居中弹窗 | `Center` | `Center` | 页面变大变小都在正中央 |
| 底部 Tab Bar | `Left and right` | `Bottom` | 贴底横向撑满 |
| 图标内部矢量 | `Scale` | `Scale` | 等比缩放不散架 |

> **避坑**：在 Figma 里按住 `Ctrl`（Win）/ `Cmd`（macOS）再拖拽 Frame 边缘，可以**临时忽略 Constraints** 直接改画板尺寸；普通拖拽则会实时触发 Constraints 和 Auto Layout 响应。平时做响应式检查直接拖拽，别按住 Ctrl/Cmd。

#### 2. 综合实战：从零搭一张全自适应的电商/SaaS 数据卡片

按下面 5 步嵌套结构搭建，拖宽拖窄都不会崩：

```text
Card [Vertical Auto Layout | Fixed 320 (Min 260 / Max 400) | Padding 16 | Gap 12 | Radius 12]
 ├── MediaWrap [Frame | Fill × 160 | Clip content | Radius 8]
 │    ├── CoverImage [Fill / Scale]
 │    └── Badge [Absolute Position | Top 8, Right 8 | "热卖"]
 ├── Content [Vertical Auto Layout | Fill | Gap 8]
 │    ├── Title [Text | Fill | Truncate 2 lines | 16/24 SemiBold]
 │    └── Tags [Wrap Auto Layout | Fill | H-Gap 6, V-Gap 6]
 │         ├── Tag_1 [Hug]
 │         └── Tag_2 [Hug]
 └── Footer [Horizontal Auto Layout | Fill | Align: Space-between / Auto]
      ├── Price [Text | Hug | Tabular numbers]
      └── ActionBtn [Horizontal AL | Hug | Min-W 80 | Padding 8×16]
```

**验收测试**：① 把 `Title` 改成 40 个中文字 → 应截断为两行 `...`，不顶破卡片底部；② 把卡片宽度从 `320` 拖到 `260` → 图片随宽度等比裁剪、标签自动折行、价格和按钮仍贴左右两端；③ 把按钮文案改成“立即加入购物车” → 按钮向右自然撑开且不挤压价格。

---

## 阶段三：Components 组件、Variants 变体与 Variables 变量（第 7–9 课）

### 第 7 课 Components 主子组件原理：覆盖（Override）与 Reset 边界等 3 个连续主题

#### 1. Components 主子组件原理：覆盖（Override）与 Reset 边界

Component 是界面复用的核心：**改一处主组件（Main Component），全项目所有实例（Instance）同步更新**。

- **允许安全覆盖（Override）的属性**：文字内容、颜色填充、图标替换（Swap Instance）、阴影、透明度、显隐开关。
- **不建议在实例里强改的属性**：图层顺序、内部嵌套结构、删除子节点（Figma 也不允许删除实例子节点，只能隐藏）。
- **Detach Instance（拆离实例）是最后手段**：一旦拆离，就与主组件彻底失联。遇到局部特殊需求，先问自己“能不能给主组件加一个属性开关解决”。
- **嵌套组件命名技巧**：主组件单独集中放在名为 `Components` 的 Page 里，画板里只放实例，避免主组件被误删。

#### 2. Variants 变体矩阵：状态、尺寸、类型组合与命名规范

把同一种按钮的几十个主组件合并成一个 **Component Set（变体集合）**，右侧面板会自动变成下拉选择器和开关。

推荐采用 **`属性名=值`** 的斜杠/属性语义规范，前端代码也更容易一一对应：

| 属性名 | 推荐枚举值 | 对应前端 Props |
| --- | --- | --- |
| `Variant` / `Type` | `Primary`, `Secondary`, `Ghost`, `Danger` | `variant="primary"` |
| `Size` | `Small`, `Medium`, `Large` | `size="md"` |
| `State` | `Default`, `Hover`, `Pressed`, `Focus`, `Disabled`, `Loading` | `:hover`, `:disabled`, `loading` |

- **排布规范**：变体矩阵外框也套上 Auto Layout（或对齐整齐网格），横向放 `State`，纵向放 `Size` / `Variant`，方便设计师一眼查漏补缺（比如忘记画 `Danger` 的 `Disabled` 态）。
- **不要过度组合**：如果一个组件有 4 种类型 × 3 种尺寸 × 6 种状态 × 2 种图标位置 × 2 种圆角 = 288 个变体，文件会卡顿且维护噩梦——下一课用组件属性把数量压到 1/4。

#### 3. 组件属性化：Boolean / Text / Instance Swap 告别变体爆炸

Figma 的 **Component Properties** 允许把“有没有图标”、“文案是什么”、“换哪个图标”抽成属性，而不必复制新变体：

| 属性类型 | 解决什么问题 | 配置方式 |
| --- | --- | --- |
| `Boolean`（布尔开关） | 控制左侧图标、右侧箭头、角标显隐 | 选中图标 → `Layer` 栏点 `+` 绑定 `Show leading icon` |
| `Text`（文本属性） | 在右侧面板直接改标题/按钮文案/副文案 | 选中文字 → `Content` 栏点 `+` 绑定 `Label` |
| `Instance Swap`（实例替换） | 一键切换前置图标且不破坏图标颜色覆盖 | 选中子图标实例 → 属性栏绑定 `Leading icon` 并指定 `Preferred values` |

**黄金法则**：
- 改变**布局结构或核心交互视觉**（如 Primary vs Danger、Small vs Large、Default vs Hover）→ 用 **Variant**。
- 改变**内容或可选元素显隐**（如文本文案、图标开关、替换图标）→ 用 **Component Property**。
- 使用 `Preferred values` 限制可选图标池，能防止新同事在按钮里塞进一张照片或大插画。

### 第 8 课 Styles 与 Design Token 层次：Primitive → Semantic → Component等 2 个连续主题

#### 1. Styles 与 Design Token 层次：Primitive → Semantic → Component

Design Token 是设计与前端共享的“命名契约”。不要让前端在代码里看到 `purple-600`，而要让他看到 `color-action-primary`：

```text
第 1 层：Primitive（基础原始色值，只描述长相）
  blue/500 = #2563EB,  neutral/900 = #111827,  neutral/0 = #FFFFFF,  space/4 = 16px

第 2 层：Semantic（语义层，描述用途，主题切换发生在这里）
  bg/surface    → Light: neutral/0     | Dark: neutral/900
  text/primary  → Light: neutral/900   | Dark: neutral/50
  action/brand  → Light: blue/500      | Dark: blue/400

第 3 层：Component（组件层，按需选配，防止过度膨胀）
  button/primary/bg → action/brand
  card/padding      → space/4
```

**为什么必须分层？** 老板哪天说“把全站主色从蓝换成紫”或“新增暗黑模式”，你只需要改 Semantic 层的映射引用，成百上千个页面和组件会瞬间联动，不需要逐页找色块。

#### 2. Variables 变量实战：Color / Number / String / Boolean 与多主题 Light / Dark

Styles 适合多属性组合（如文字样式 = 字体 + 字号 + 行高 + 字重，阴影效果）；**Variables（变量）** 适合原子值与跨模式联动：

| 变量类型 | 典型用途 | 示例 |
| --- | --- | --- |
| `Color` | 主题色、语义文字/背景/边框色 | `bg/canvas`, `border/default`, `text/danger` |
| `Number` | 间距、圆角、宽高断点、透明度 | `radius/md = 8`, `spacing/card = 16` |
| `String` | 文案切换、多语言占位、变体联动 | `btn/submit = "提交"` / `"Submit"` |
| `Boolean` | 控制组件显隐、功能开关、促销角标 | `feature/show-vip-badge = true` |

**Scoping（作用域）必做**：建变量时右键进入 `Edit variable` → 勾选适用范围（例如 `bg/surface` 只勾 `Frame fill`、`Shape fill`，不勾 `Text fill`；`spacing/*` 只勾 `Gap` 和 `Padding`）。这样选文字时不会在列表里翻出几百个背景色变量。

### 第 9 课 `【进阶精通】` 品牌换肤与密度切换：用 Variable Modes 一键切换主题与间距

在 Variables 面板中创建两个或三个集合（Collection），避免把主题色和密度混在同一个矩阵里：

1. **集合 `Primitives`（单模式）**：放全部原始色阶、数字台阶，打开 `Hide from publishing` 不直接暴露给业务页使用。
2. **集合 `Theme`（双模式：`Light` / `Dark`）**：全部语义色引用 `Primitives`，分别给浅色与深色赋值。
3. **集合 `Density`（双模式：`Comfortable` / `Compact`）**：`padding/cell` 分别是 `16` / `8`，`gap/row` 分别是 `12` / `6`。

切换时选中任意父 Frame → 右侧 `Layer` 栏点六边形变量图标 → 选择 `Theme: Dark` 或 `Density: Compact`，整页瞬间换肤或切为高密度后台表格，无需复制第二份设计稿。

---

## 阶段四：交互原型与高频业务组件实战（第 10–11 课）

### 第 10 课 Prototyping 连线基础：触发器、转场动画与 Smart Animate 原理等 2 个连续主题

#### 1. Prototyping 连线基础：触发器、转场动画与 Smart Animate 原理

切到右侧 **Prototype** 面板，把元素边缘的小蓝点拖到目标画板，就完成了一条交互连线。一条完整的交互由三部分组成：**Trigger（触发） + Action（动作） + Animation（动画）**。

- **高频触发器**：`On tap`（点击）、`On drag`（滑动轮播/抽屉）、`While hovering`（桌面悬停）、`After delay`（自动弹窗/骨架屏跳转）、`Mouse enter / leave`（下拉菜单）。
- **Smart Animate（智能动画）魔法条件**：两个画板里的对应图层**必须名称完全一致、层级结构一致**，Figma 才会平滑补间它们的位置、大小、圆角、颜色和透明度；命名一旦不同就会退化成普通淡入淡出。
- **推荐动画参数**：常规弹窗/抽屉用 `Ease out`（`200ms–300ms`）；微交互开关用 `Gentle` 弹簧曲线，**不要把时长调到 `800ms` 以上**，评审时显得拖沓卡顿。

#### 2. Overlay 浮层、Scroll 滚动区域与 Sticky 吸顶导航

不要为每个弹窗都复制一整张页面画板，学会用 **Overlay** 和 **Scroll**：

1. **Open Overlay（打开浮层）**：把弹窗/下拉菜单/Action Sheet 单独做成小 Frame，连线动作选 `Open overlay`，勾选 `Close when clicking outside`（点空白关闭）与 `Add background behind overlay`（加 `rgba(0,0,0,0.45)` 遮罩）。关闭按钮连线选 `Close overlay` 即可。
2. **Scroll overflow（局部滚动）**：
   - 整页纵向滚动：画板高度设为实际内容高度，在 Prototype 面板 `Device` 选择对应设备框，设置 `Scroll behavior: Vertical`。
   - 横向滑动卡片列：把超出视口宽度的卡片 Auto Layout 放进一个固定宽度且勾选 `Clip content` 的父 Frame，把 `Overflow` 改为 **`Horizontal`**。
3. **Fixed / Sticky 吸顶吸底**：顶部导航栏或底部 Tab Bar 在 Prototype → `Scroll behavior` 设为 **`Fixed (stay in place)`**；滚动中途才吸顶的分类筛选栏设为 **`Sticky (stop at top edge)`**。

### 第 11 课 带状态的原型：用 Variables 实现条件分支与购物车计数等 3 个连续主题

#### 1. 带状态的原型：用 Variables 实现条件分支与购物车计数

高保真原型也能做真实逻辑验证（如“加购 +1、数量为 0 时禁用结算、校验登录态”）：

1. 在 Variables 新建数字变量 `cartCount = 0` 与布尔变量 `isLoggedIn = false`。
2. 把商品卡片右上角角标数字绑定到 `cartCount`。
3. 给“加入购物车”按钮添加交互：`On tap` → **`Set variable`** → `cartCount = cartCount + 1`。
4. 给“去结算”按钮添加 **`Conditional`**（条件判断）：
   - `if cartCount > 0 and isLoggedIn == true` → `Navigate to 结算页`；
   - `else if isLoggedIn == false` → `Open Overlay 登录弹窗`；
   - `else` → `Open Overlay 提示：请先选择商品`。

> **效率提示**：原型只模拟最关键的 1–2 条决策流程供评审验证，复杂的全站状态逻辑交给真实前端原型代码去跑，别在 Figma 里手搓一个完整操作系统。

#### 2. 高频组件实战（上）：表单输入框、校验提示与弹窗 Modal

表单和弹窗是中后台与 C 端最容易漏画边界态的地方，必须按“全状态清单”交付：

**表单输入框（Input）至少覆盖 6 态**：
- `Default`（带清晰 `Label` + 浅色 `Placeholder`，**绝不能用 Placeholder 替代 Label**）
- `Hover`（边框加深一级）
- `Focus`（品牌色描边 + `2px–4px` 浅色外发光 Focus ring）
- `Filled`（已输入值，支持一键清除按钮）
- `Error`（红框 + 底部红字具体原因，例如“手机号应为 11 位数字”，别只写“格式错误”）
- `Disabled`（灰底低对比不可点 + `Read-only` 只读态单独区分）

**弹窗（Modal）交付规范**：
- 桌面宽度常用三档：`Small 400px`（二次确认）、`Medium 560px`（常规表单）、`Large 720px–960px`（复杂筛选/预览）。
- 结构固定三段：`Header`（标题 + 右上角关闭 `×`）→ `Body`（可独立滚动，带 `Max height`）→ `Footer`（次操作在左、主操作在右；桌面端右对齐，危险删除用红色描边/填充并防误触）。

#### 3. 高频组件实战（下）：数据表格 Table、分页与导航栏 Navbar

**数据表格（Table）设计铁律**：
- 拆分成原子单元格组件（`Cell / Text`, `Cell / StatusTag`, `Cell / Actions`, `Cell / Avatar+Name`）再拼成列，**按“列”用 Auto Layout 组装比按“行”更容易一键调列宽和对齐**。
- 对齐规则：文本与标签**左对齐**；金额、数量、百分比**右对齐 + 等宽数字（Tabular numbers）**；状态徽章与单一操作图标可**居中**；操作列超过 3 个按钮必须收进 `更多 ···` 下拉菜单。
- 必画三态：正常多数据态、**空数据态（Empty State，说明原因+引导按钮）**、**加载骨架屏（Skeleton）**。

**导航栏（Navbar / Sidebar）**：
- 桌面顶部导航高度常用 `56px` 或 `64px`；侧边栏展开 `220px–240px`，折叠 `64px`（折叠时必配悬停 Tooltip 提示文案）。
- 移动端底部 Tab Bar 保持 `3–5` 个一级入口，高度 `56px` + 底部安全区（iOS Home Indicator 预留 `34px`），激活态同时改变图标填充形态与文字颜色。

---

## 阶段五：设计系统、团队协作与前端交付（第 12–14 课）

### 第 12 课 Design System 目录架构与图层/组件命名规范等 2 个连续主题

#### 1. Design System 目录架构与图层/组件命名规范

一个能跨团队复用的 Design System，建议按**职责拆分独立文件或 Page**：

```text
00 Cover & Status       ──► 封面、版本号、状态标签（Draft / Review / Ready for Dev / Archived）
01 Changelog            ──► 迭代记录、破坏性变更说明
02 Foundations          ──► 色彩/排版/间距/圆角/阴影/网格说明
03 Components (Core)    ──► Button / Input / Select / Tag / Modal / Table / Toast
04 Patterns             ──► 列表查询页、详情页、分步向导、空状态模板
99 Archive / Playground ──► 废弃旧版与个人实验草稿（严禁研发参考）
```

**命名规范**：
- 组件用斜杠分层便于 Assets 搜索：`Button/Primary/Medium`、`Form/Input/Default`、`Icon/24/Search`。
- 图层禁用 `Frame 48291`、`Rectangle 12`、`Copy of Copy`；交付前把关键容器改成前端友好的语义名（如 `card-header`、`price-group`、`btn-submit`）。
- 给已完成评审的页面左上角挂统一状态标签，前端只进标着 **`Ready for dev`** 的区块。

#### 2. 团队协作：Pages 分区、Branch 分支、评论闭环与版本历史

1. **Pages 分区**：一个需求文件建议拆为 `Cover`、`Explorations`（探索稿）、`Final_Ready_for_Dev`（定稿）、`Prototype`、`Components_Local`、`Archive`。**永远不要在标有 Ready for Dev 的画板上直接做改版实验**。
2. **Branch（分支，专业/企业版）**：多人同时改组件库时，先从主库 `Create branch`，改完提交 Review → 对比 Diff（视觉与属性变化）→ 审批后 `Merge to main`，避免直接覆盖同事工作。
3. **Comment（评论闭环）**：在具体元素上 `@同事` 留评，写清“问题 + 建议结论 + 截止时间”；解决后点 **`Resolve`** 归档，不要把聊天软件里的零散截图当最终决策依据。
4. **Version History（版本历史）**：每次评审通过或正式提测前，按 `Ctrl + Alt + S`（Win）/ `Cmd + Option + S`（macOS）手动保存具名快照（如 `v1.2-双十一首页提测定稿`），关键时刻能一键回溯对比。

### 第 13 课 切图导出规范：SVG / PNG / WebP 与 @1x / @2x / @3x 策略等 2 个连续主题

#### 1. 切图导出规范：SVG / PNG / WebP 与 @1x / @2x / @3x 策略

不要把所有元素都直接导出成 `@3x PNG`，那会把网页首屏和 App 包体撑爆。

| 资源类型 | 推荐格式 | 倍率策略 | 前端注意点 |
| --- | --- | --- | --- |
| 单色/双色线性与面性图标、Logo | **SVG** | 无需倍率 | 统一画板（如 `24×24`）留出血，描边转曲，删掉多余背景框 |
| 复杂渐变插画、写实照片、Banner | **WebP**（兼容保底 JPG/PNG） | Web `@1x`+`@2x`；App `@2x`+`@3x` | 照片绝不存透明 PNG，导出后可再做无损压缩 |
| 带透明通道的贴纸/立体物 | **WebP（透明）** 或 **PNG-24** | Web `@2x`；App `@2x`/`@3x` | 核对边缘无白边/黑边杂色 |
| 纯色矩形、圆角卡片、分割线、阴影 | **不切图** | — | 前端直接用 CSS / 原生属性还原 |

**导出命名规则**：全小写英文 + 短横线/下划线、无中文无空格，如 `icon-arrow-right.svg`、`banner-home-hero@2x.png`。把图标放在固定正方形 Frame（`16` / `20` / `24`）内再设为 Export，保证前端所有图标对齐基线一致。

#### 2. Dev Mode 前端交接：标注核对、CSS 变量映射与 Token 导出 JSON

切到 **Dev Mode**（`Shift + D`）或提供只读开发链接，交付的不只是像素值，而是**结构化的实现契约**：

1. **标记就绪区域（Ready for dev）**：把确认开发的需求画板选中并标为 `Ready for dev`，后续有改动写进 `Annotation` 标注说明（如交互防抖、边界截断规则、埋点事件名）。
2. **变量名对齐代码**：在 Dev Mode 里开启 Code Syntax（可为每个变量配置 Web CSS、iOS SwiftUI、Android Compose 变量名），前端看到的直接是 `var(--color-bg-surface)` 而非 `#FFFFFF`。
3. **Token 导出 JSON 与前端强类型联动**：导出的 Design Token JSON（如 W3C 格式）在 VS Code 里可直接转成 CSS 自定义属性与 TypeScript 类型声明，前端代码写错 Token 名在编译阶段就会被拦截（可结合 [《TypeScript 核心语言》](../typescript-language-course/TypeScript零基础到类型体操与工程实战教程.html) 了解工程类型约束）。

```json
{
  "color": {
    "action": {
      "primary": { "$type": "color", "$value": "#2563EB" },
      "primaryHover": { "$type": "color", "$value": "#1D4ED8" }
    }
  },
  "radius": {
    "md": { "$type": "dimension", "$value": "8px" }
  }
}
```

### 第 14 课 `【核心必学】` 响应式验收清单与设计走查（Design QA）全流程

设计不是“发出 Figma 链接”就结束，开发提测后的 **Design QA（视觉与交互走查）** 决定最终落地还原度：

1. **先大后小看框架**：先看 `1440` / `1280` / `390` 三个断点下栅格对齐、页头页脚宽度与留白比例，再抠单个图标。
2. **极端数据压力测试**：把标题换成超长中文/纯英文无空格字符串、数字换成 `¥9,999,999.00`、头像换成缺失图、列表换成 0 条与 100 条，看是否错位或出现横向滚动条。
3. **交互全态逐一触发**：核对 `Hover` / `Focus` / `Disabled` / `Loading` / `Error`、弹窗 ESC 与点击遮罩关闭、键盘 `Tab` 焦点顺序。
4. **问题分级提单（不口头喊）**：
   - `P0`（阻断/严重）：文字遮挡、对比度看不清、按钮点不动、错位崩盘 → 上线前必改。
   - `P1`（明显偏差）：圆角/字重/主色用错、图标模糊失真、间距偏差 `>= 4px` → 本迭代修复。
   - `P2`（细节优化）：动画缓动微调、`1–2px` 对齐 → 排入下一期优化池。

---

## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A：Figma 常见高频失误与排查速查表

| 现象 | 常见原因 | 一招解决 |
| --- | --- | --- |
| 拖拽画板时内部元素不动或乱飞 | 用了 Group 而不是 Frame，或 Constraints 全是默认 `Left/Top` | 转为 Frame，并给顶部/底部元素设 `Left & Right` + `Top`/`Bottom` |
| 子元素找不到 `Fill container` 选项 | 父容器不是 Auto Layout | 选中父容器按 `Shift + A` 启用 Auto Layout |
| 按钮文案变长后框不跟着宽 | 按钮外框误设 `Fixed` | 改为 `Hug contents` 并设置 `Min width` 防过窄 |
| 描边加上后盒子凭空多宽 `2px` | 未包含描边布局 | Auto Layout 设置勾选 `Strokes included in layout` |
| Smart Animate 变成生硬闪现 | 两个画板里的对应图层名称或层级不一致 | 统一图层名称（注意空格与大小写）并保持相同嵌套层级 |
| SVG 导出后前端显示变黑或粗细异常 | 保留了复杂蒙版、未转曲描边或带非零 `stroke-alignment` | 复制备份后对导出副本执行 `Outline Stroke` + `Flatten` |
| 切暗色主题后个别文字消失 | 写死了绝对色值 `#111827`，没绑语义变量 | 改绑 `text/primary` 等 Semantic Variables |
| 组件库里满屏 `Frame 1024` 搜不到 | 忽略命名与 Page 分区 | 按 `模块/类型/状态` 重命名，并清理 `Archive` 页 |

#### 附录 B：效率插件类别科普与选型建议（不绑定特定账号）

插件只用来省去重复机械操作，不要装几十个来源不明的插件拖慢客户端或泄露稿件权限：

| 插件类别 | 解决什么痛点 | 挑选原则 |
| --- | --- | --- |
| 对比度与无障碍检测 | 批量检查文字/按钮与背景的 WCAG AA/AAA 对比度 | 选支持实时预览色盲模拟与一键给出合规替代色的工具 |
| 真实感脱敏数据填充 | 把“张三 / 测试文本”换成贴近业务的模拟姓名、金额、日期 | 选可自定义中文词库且**无需上传设计稿到第三方服务器**的 |
| 矢量图标库与管理 | 统一尺寸与描边粗细的常用线性/面性图标 | 确认采用开源商用友好协议（如 MIT / Apache-2.0），禁止混用不同风格图标 |
| Design Token 同步导出 | 将 Variables/Styles 导出为 W3C JSON、CSS 变量或 Tailwind 配置 | 优先支持 Git 分支/本地 JSON 文件导出的方案，避免把核心设计库绑死在闭源收费平台 |
| 图层批量重命名与清理 | 一键清除未用样式、批量把 `Frame N` 改为规则命名 | 对整页批量修改前先用 `Ctrl/Cmd + Alt + S` 存版本快照 |
| 截图与表格转稿/图片压缩 | 导出切图时自动压缩 WebP/PNG 体积 | 对含敏感业务数据的画面，优先使用离线本地压缩工具 |

#### 附录 C：上线前设计走查与前端交付检查单

- [ ] 画板已完成桌面 `1440`（附 `1280` 检查）、移动 `390` 或小程序 `750` 基准校验，无横向滚动条。
- [ ] 全页严格执行 `4pt/8pt` 间距与统一圆角阶梯，文字全部挂载 Text Style。
- [ ] 正文与背景对比度 >= `4.5:1`，大标题与边框图标 >= `3:1`，金额与表格数字已开等宽数字（Tabular numbers）。
- [ ] 核心组件已绑定 Variables（颜色/间距/圆角），至少验证 `Light` / `Dark`（若项目支持）无漏色。
- [ ] 表单/列表/弹窗已补齐 `Default / Hover / Focus / Disabled / Loading / Error / Empty` 全状态。
- [ ] 涉及敏感姓名、手机号、订单号、内部金额的演示稿已完成脱敏替换。
- [ ] 图标统一正方形画板且导出干净 SVG；位图按 WebP/PNG 规范命名，无中文空格，无多余 `@3x` 浪费。
- [ ] Dev Mode 已将定稿标为 `Ready for dev`，关键截断、排序、防抖与异常交互已补充标注。
- [ ] 已核对所用字体、图标与配图具备合法商用授权，并保存具名 Version History 快照。


#### R3 定向补强 · figma-ui-design-delivery-course

##### 反适用边界：什么时候不要用
只有三张固定图、无重复组件时，改用普通文件与标注，不必先建大型设计系统；云画布不是生产页面，蓝色原型线也不证明键盘、读屏或真实错误处理。客户与医疗资料不要放进未批准协作空间，公开链接、评论、插件访问要检查。自动布局不能替响应式约束与长文本；不要把可访问名称只留视觉提示。Dev Mode/导出值不保证工程实现，关键状态和异常仍需一起交付。

##### 工具清单与学习方法
工具清单：Figma 官方自动布局/变量/原型/权限帮助、官方字体和使用许可、对比度/键盘检查、版本历史；插件只给最小授权，素材先有许可。学习方法先写五个任务和失败状态，再画组件，假学习是把漂亮画板当用户流程；每个交互需有返回与错误路径。

##### 最小实践闭环：一次表单交付
做“修改收货地址”，只建输入、验证、提交、失败/重试四种可复用组件；命名与真实内容长度，设置焦点顺序和错误文字，不用颜色单独表意。让一人不用解释找到错误原因，另一人按标注实现纸面流程。完成证据包括用户任务、组件/变体、Responsive检查、键盘焦点、对比度、空/错/加载、权限与素材许可、文件版本、开发验收清单；不得用禁用缩放、低对比占位或假表单诱导同意。

##### 闭卷自测
<details class="qa-box">
<summary>1. 组件实例一定能自由覆盖吗？</summary>
<p>覆盖会增加维护与冲突，核心语义通过属性/变体约束；不要绕过组件规则复制出孤岛。</p>
</details>
<details class="qa-box">
<summary>2. 原型点击为什么不能代表可用性完成？</summary>
<p>需看任务成功、错误恢复、焦点与文本增长；原型不会自动实现删除确认和数据保存。</p>
</details>
<details class="qa-box">
<summary>3. 公开设计链接的风险是什么？</summary>
<p>会暴露客户资料、未发布功能、评论和嵌入图；分享前撤敏并检查链接范围与插件。</p>
</details>

### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`SaaS`** | Software as a Service | 软件即服务：按月/年订阅的云端软件 |
| **`Auto Layout`** | 自动布局（Figma） | 让按钮、卡片像弹性盒子一样随文字增减自动对齐和伸缩 |
| **`Design Token`** | 设计令牌 | 把颜色、圆角、间距存成统一变量（如 `color-primary`），开发改一处全站生效 |
| **`Component` / `Variant`** | 组件与变体 | 做一次主按钮可多处复用；默认/悬停/禁用做成同一组件的不同状态 |
| **`Hand-off`** | 设计交付 | 给前端标清尺寸、字号、切图倍率（`1x/2x/3x`）与异常态（空态/报错） |
| **栅格系统（Grid）** | Layout Grid | 把页面横拆成 12 或 24 列的辅助对齐尺子，避免元素东歪西斜 |
