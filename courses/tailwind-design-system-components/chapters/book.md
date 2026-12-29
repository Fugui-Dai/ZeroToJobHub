# Tailwind CSS、设计系统与可访问组件库实战

> 官方文档直链（100% 离线正文只把链接作为参考，不加载外部资源）：[Tailwind CSS 官方文档](https://tailwindcss.com/docs) · [WAI-ARIA Authoring Practices](https://www.w3.org/WAI/ARIA/apg/) · [WCAG 2.2 快速参考](https://www.w3.org/WAI/WCAG22/quickref/)
>
> 版本基线：`Tailwind CSS 现代 CSS-first 配置 · WAI-ARIA APG · WCAG 2.2`；前置建议：需先掌握 HTML/CSS、现代布局与至少一种前端组件框架。

Tailwind 的价值不是把 CSS 换成更长的类名，而是把设计约束变成可组合接口；设计系统的价值也不是组件数量，而是让颜色、间距、状态、键盘行为与发布流程跨团队一致。本课从原子类、三层 Token、无头组件与源码组件库一路走到主题、文档、打包和治理。

**离线学习约定**：每课先完成最小闭环，再做边界与失败分支，最后保存可复测证据。正文中的代码、命令和结论均不依赖 CDN、在线字体或远程脚本。

## 阶段一：零基础 · Token、标尺与主题（第 1–5 课）

### 第 1 课：从手写 CSS 到 Atomic CSS 的思维转换`【零基础必修】`
传统 BEM 把结构语义写进类名，原子类把单一视觉决策写成可组合工具；Tailwind 通过扫描源文件只生成实际用到的类。它适合把设计约束映射成有限组合，但任意值类若到处出现会重新制造散落样式。命名是否美观不是核心，渲染结果、可发现性和修改半径才是。

**自测与复盘**：把一张卡片的标题、间距、圆角与状态拆成原子类，再指出三处应抽成组件或 Token 而不是继续拼类名。
<details>
<summary>参考要点</summary>
重复的结构与交互应组件化；重复的具体颜色或空间值应 Token 化；任意值类只作有边界的逃生口。
</details>

<!-- WIDGET:token_scale_lab -->

### 第 2 课：CSS Custom Properties 与三层 Design Token`【零基础必修】`
Primitive 保存色阶、数值和字体等原始值；Semantic 描述 surface、text、danger、focus 等角色；Component 描述 button-primary-bg 等局部决策。CSS 自定义属性让运行时换肤无需重建类名，语义层才能隔离主题变化，组件层避免每个按钮自行猜色。Token 不是数量越多越好，而是每层有明确所有者与命名规则。

**自测与复盘**：为一张告警卡片写出 primitive color、semantic danger、component alert-border 三层变量，并说明哪层可随主题变。
<details>
<summary>参考要点</summary>
基础层少改，语义层表达角色，组件层只消费语义；改组件层不能反向污染全局语义。
</details>

> 图解占位 `P-195`：基础色板→语义变量→组件样式三层 Design Token 映射图。目标文件 `assets/illustrations/tailwind-design-system-components/01-three-layer-design-tokens.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

### 第 3 课：间距、字号、圆角与阴影的标尺体系`【零基础必修】`
标尺把离散决策变成节奏：4/8 基准、排版层级、圆角与控制高度、阴影 elevation 都要有上限和用途。Tailwind spacing 基于统一比例，字号还需考虑行高与字重；阴影在不同主题下要以边框、表面层级和对比度补偿。标尺应约束组合，而不是禁止所有例外。

**自测与复盘**：为一个表单面板确定 3 档间距、3 档圆角、3 档阴影，并指出禁用组合和例外审批条件。
<details>
<summary>参考要点</summary>
标尺越少越容易一致；例外要有场景、所有者与复核方式，不能通过任意值悄悄扩散。
</details>

### 第 4 课：暗黑模式不是简单反色`【零基础必修】`
暗色主题要重新处理表面层级、文本对比、边框可见性、阴影、图片与状态色；纯黑背景和纯白文本可能眩目，饱和亮色在暗底也可能对比不足。Tailwind 的 dark 变体需要与 data-theme/class 策略一致，浏览器字段、滚动条、selection 与原生控件也要跟随 color-scheme。

**自测与复盘**：为卡片选择日/夜各一套 surface、muted、border、primary，并用对比度工具验证文字与焦点环。
<details>
<summary>参考要点</summary>
暗色主题是另一套语义映射，不是 filter invert；每个交互状态都必须重新验对比度。
</details>

### 第 5 课：多品牌主题、密度与组件级覆盖`【核心必学】`
品牌主题改变品牌色和字体，密度主题改变控制高度与间距，组件级覆盖只作用于局部区域；三者若混在同一层会互相覆盖。通过根属性选择 semantic 变量，再让组件 Token 引用语义层，可在运行时切换；用户设置需要存偏好并处理闪烁，服务端渲染首屏不能先错后闪。

**自测与复盘**：设计一个根节点主题属性和一个局部 density 属性，画出它们到组件变量的依赖图。
<details>
<summary>参考要点</summary>
根级负责品牌/明暗，局部负责密度或特殊场景；初始化主题要在首屏绘制前确定，避免闪白。
</details>

## 阶段二：入门 · Tailwind 工程与现代配置（第 6–11 课）

### 第 6 课：Tailwind v4 的 @theme、CSS 优先与扫描边界`【核心必学】`
@theme 用 CSS 变量定义设计值，使主题变量与工具类共享一套源；现代版本减少 JavaScript 配置的集中膨胀，但项目仍要明确源文件扫描范围、第三方类名、动态拼接类和内容安全策略。不能运行时拼接完整类名字符串时让扫描器猜，最好用静态映射或 CSS 变量。

**自测与复盘**：用 @theme 定义品牌主色、圆角与字体，验证扫描包含组件库、模板与动态映射文件且不生成垃圾样式。
<details>
<summary>参考要点</summary>
扫描器依赖可静态发现的候选类；主题由 CSS 变量承载，动态状态使用静态完整类映射。
</details>

### 第 7 课：移动优先断点与响应式组合`【核心必学】`
Tailwind 断点通常表达 min-width，基础类服务小屏，逐步增加空间处理；移动优先不是只缩小桌面稿，而是先保证触控目标、可读行宽和内容优先级。断点应围绕布局何时失效，不同时追设备型号；复杂组件可用容器查询，页面级栅格再用视口断点。

**自测与复盘**：把一个三栏仪表盘改为小屏单列、中屏双列、大屏三栏，并验证 320px 无横向溢出。
<details>
<summary>参考要点</summary>
布局阈值来自内容拥挤程度；断点是分支策略，不是设备标签，触控与文本放大都要检查。
</details>

### 第 8 课：容器查询与组件自适应`【核心必学】`
容器查询让组件根据最近容器宽度改变内部布局，比读取视口更可复用；容器本身要有明确尺寸或可测量约束，样式选择器与逻辑耦合要控制。Tailwind 的容器查询变体适合卡片、侧栏和设计系统组件，但不应把整个页面所有样式都嵌套到多层查询。

**自测与复盘**：让统计卡片在 260px 以下纵向排列、以上横向排列，并放进宽窄两个容器验证。
<details>
<summary>参考要点</summary>
组件响应父容器而非窗口；容器需可测量，查询层数遵循能解释布局变化的最小集合。
</details>

### 第 9 课：状态变体、group 与 peer 的边界`【核心必学】`
hover、focus-visible、aria-expanded、data-state 等变体应映射真实交互状态；group 适用于父状态影响子样式，peer 依赖文档顺序与后续兄弟。视觉状态不能替代 ARIA 状态或原生 disabled，焦点环不能用 hover 代替。状态类通常与无头组件给出的 data/aria 属性协作，减少手工同步漏项。

**自测与复盘**：为一个展开菜单写 aria-expanded、data-state 与焦点可见样式，验证键盘打开关闭时视觉和语义同步。
<details>
<summary>参考要点</summary>
ARIA/data 属性作为机器可读状态源，Tailwind 只做表现；peer 要核对 DOM 顺序，group 要限制作用范围。
</details>

### 第 10 课：clsx、tailwind-merge 与类名冲突治理`【核心必学】`
clsx 适合按条件组合类字符串，tailwind-merge 用于处理同一个样式组中后写覆盖前写的冲突，而 cva 可把 variants 变成类型化 API。三者不能替代组件边界：如果调用者不断传任意类覆盖内部布局，内部样式会固化难改。为组件保留 className 逃生口时，要定义允许覆盖的视觉意图。

**自测与复盘**：实现 Button 的 variant、size、loading 与可选 className，并测试传 px-0 与默认 px-4 的合并结果。
<details>
<summary>参考要点</summary>
合并工具解决字符串冲突而非设计冲突；保留覆盖口也要定义合同、优先级和测试样例。
</details>

### 第 11 课：cva 与变体 API 设计`【核心必学】`
cva 将 base、variants、compoundVariants 和 defaultVariants 组织成可枚举组件皮肤，使调用方只选业务意图；类型系统可以限制非法组合。变体不要直接对应所有 CSS 属性，应该对应组件语义，例如 intent、tone、size、density。加载、禁用、危险确认等行为仍是逻辑层职责，不靠 skin 决定。

**自测与复盘**：设计 Alert 的 tone 与 emphasis 变体，保证 danger 不只靠红色且每种组合都有文本/图标语义。
<details>
<summary>参考要点</summary>
变体描述可批准的设计选择；行为状态由逻辑属性驱动，危险语义不得只靠颜色表达。
</details>

## 阶段三：进阶 · 无头组件与可访问交互（第 12–17 课）

### 第 12 课：无头组件：行为逻辑与视觉皮肤解耦`【核心必学】`
无头组件提供状态机、ARIA 属性、键盘与焦点管理，不规定外观；皮肤层用 Tailwind 把 Token 与状态映射成视觉。选择无头库时评估语义完整性、受控能力、SSR、组合模型和升级策略，不要只看样式自由度。真正难的不是弹窗圆角，而是滚动锁、焦点归还、冲突关闭与屏幕阅读器名称。

**自测与复盘**：画出一个 Dialog 无头层与皮肤层的输入、状态输出和事件接口，去掉皮肤后仍应能用键盘完成流程。
<details>
<summary>参考要点</summary>
行为层拥有可访问状态与键盘合同，皮肤层只消费；删掉 CSS 后组件仍需具备语义与可操作路径。
</details>

> 图解占位 `P-196`：无头行为逻辑层与视觉皮肤层解耦的组件架构图。目标文件 `assets/illustrations/tailwind-design-system-components/02-headless-component-anatomy.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

### 第 13 课：Radix UI、React Aria 与 Ark UI 的选型`【核心必学】`
Radix 偏可组合 primitives 与 data-state，React Aria 强调跨设备交互与 hooks，Ark UI 提供多框架状态机；框架绑定、组件覆盖范围、样式方式和团队技术栈决定选择。不能只看首页 demo：要检查当前版本的键盘、表单集成、SSR、弹层冲突和可维护性，并以官方文档为准。

**自测与复盘**：用同一需求“组合框支持搜索和键盘选择”比较三种方案，列出绑定、可控状态、测试与迁移成本。
<details>
<summary>参考要点</summary>
选型先列必须行为和现有框架约束，再比较覆盖度、控制力与长期维护；一致性比 demo 炫技重要。
</details>

### 第 14 课：shadcn/ui：源码复制而非黑盒依赖`【核心必学】`
源码组件模式把组件实现复制进你的仓库，你可以改行为与外观，也要承担后续修复、升级和安全审计责任。它不是“零依赖”，Radix 等基础库仍存在；本地源码应只从官方 registry 或可信锁定来源获取，了解许可证与更新记录。复制后要建立与上游差异清单、测试和升级策略。

**自测与复盘**：列出一个被复制组件的上游版本、本地修改、依赖、测试与预计合并上游修复的流程。
<details>
<summary>参考要点</summary>
源码归你维护，收益是可控，代价是升级责任；没有差异记录与测试的复制会迅速腐烂。
</details>

### 第 15 课：焦点陷阱、初始焦点与焦点归还`【核心必学】`
模态 Dialog 打开时焦点进入语义合适的标题、首个字段或指定元素，Tab/Shift+Tab 在模态范围循环，背景用 inert 或 aria-hidden 隔离；关闭时把焦点还给触发控件。嵌套弹层由顶层栈决定谁能响应 Escape，不能每个组件都全局抢键。自动聚焦不能破坏屏幕阅读器上下文与用户意图。

**自测与复盘**：实现两层嵌套对话框的焦点流，验证打开、Escape、遮罩关闭、异步删除触发节点后的焦点归属。
<details>
<summary>参考要点</summary>
焦点归还目标若已消失要选稳定父级；嵌套弹层用统一栈管理，每层只处理自己的键盘事件。
</details>

### 第 16 课：Portal、层叠上下文与顶层弹层`【核心必学】`
Portal 将 DOM 渲染到别处但保留组件树事件/context，解决被 overflow/transform 裁切与 z-index 困在局部层叠上下文的问题；它也可能破坏祖先样式继承与文档顺序。z-index 要有语义层级表，能用原生 dialog 的顶层能力时优先理解其行为，多个 toast/tooltip/dialog 需统一管理，不能让每库自定百万级数值。

**自测与复盘**：给 dialog、drawer、popover、toast、tooltip 分配集中层级与关闭优先级，并验证嵌套弹出。
<details>
<summary>参考要点</summary>
层级是系统合同，不是各组件随机数；Portal 只搬 DOM，不自动解决焦点、滚动锁与冲突管理。
</details>

### 第 17 课：键盘模式：Escape、方向键与 roving tabindex`【核心必学】`
菜单常用方向键移动当前项，Tab 离开菜单或按规范退出；tabs 的方向键切换并配合 aria-controls，但面板内容若复杂还要考虑 Tab 进入。roving tabindex 让一整组只保留一个 Tab 停靠点，当前项为 0 其余 -1；不要给每个菜单项都设 tabindex=0。所有键盘行为应遵循所实现模式对应的 WAI-ARIA 规范。

**自测与复盘**：实现可横向/纵向切换的 tabs，验证左右键、Home/End、Enter/Space、焦点可见与 ARIA 引用。
<details>
<summary>参考要点</summary>
键盘模式以角色规范为准；roving tabindex 是焦点管理技术，不是替代语义角色与状态属性。
</details>

## 阶段四：深入 · 企业组件库工程（第 18–23 课）

### 第 18 课：受控与非受控组件的状态合同`【核心必学】`
非受控组件内部持有值并接受 defaultValue/defaultOpen，受控组件值来自 props 并通过回调请求变更；两者混用时状态来源会模糊。统一用 open/onOpenChange 或 value/onValueChange 表达，内部只镜像未受控状态，且不要在 props 变化时覆盖用户输入。表单库集成要处理 name、ref、reset 与校验时机。

**自测与复盘**：写一个同时支持受控与非受控的 Switch，验证 from true 变 false 的受控拒绝和非受控正常切换。
<details>
<summary>参考要点</summary>
受控模式由父级决定最终值，回调只是请求；default 只用于首次非受控状态，不能在 props 更新时重放。
</details>

### 第 19 课：复合组件 Pattern 与 Context 边界`【核心必学】`
Tabs、Select、Accordion 等复合组件由父子协作，共享状态不应通过层层 props 传递；小型 context 提供状态与稳定 action，子组件通过约定挂载。API 要可预测：item 有稳定 value、root 管状态、trigger/content 引用同一 id。复合结构不能假设 DOM 顺序，Context 也不应成为任意业务数据的全局仓库。

**自测与复盘**：设计 Tabs.Root/List/Trigger/Content 的接口与 ARIA 关系，并验证禁用项和动态增删。
<details>
<summary>参考要点</summary>
Root 持有机器状态，触发器与面板通过 value/id 关联；Context 只服务该复合模式，不承载无关业务。
</details>

### 第 20 课：表单组件：Label、错误与校验时机`【核心必学】`
输入要有可访问名称，label 用 for/id 关联或包裹；help 与 error 通过 aria-describedby 关联，invalid 状态由 aria-invalid 与文本共同表达。校验时机避免首次输入就狂报错：失焦、提交或异步服务端失败后展示，修正时及时撤销。受控表单需要稳定 name 与 value 类型，错误摘要要把焦点带到问题处。

**自测与复盘**：构建 Input、Field、FormError 三件套，验证屏幕阅读器读取名称、提示、错误与必填状态。
<details>
<summary>参考要点</summary>
名称、描述、错误都是独立关系；验证由逻辑决定时机，颜色只是增强，错误摘要提供恢复路径。
</details>

### 第 21 课：表格、排序、选择与虚拟滚动的设计系统接口`【核心必学】`
数据表格要区分展示表与可操作网格，列头 sort 按钮汇报 asc/desc/none，选择状态支持全选、部分选择与 indeterminate，批量操作需显示范围。固定列、虚拟行和可展开行会改变 DOM 与焦点，不能破坏列头关联；移动端可切换卡片但信息与操作顺序要一致。

**自测与复盘**：为订单表定义列、排序状态、选择键与批量操作接口，验证键盘排序和部分选择的屏幕阅读器文本。
<details>
<summary>参考要点</summary>
排序是按钮状态，选择是全/部分/无三态；虚拟化隐藏 DOM 时保留可理解的导航与计数反馈。
</details>

### 第 22 课：Drawer、Toast 与 Command 面板的反馈架构`【核心必学】`
Drawer 适合保留上下文的侧任务，Dialog 适合需要决策的模态任务；两者焦点与关闭策略不同。Toast 是非阻塞短暂反馈，关键错误不能只靠自动消失，应提供持久详情或重试；live region 要控制语气与重复。Command 面板是带搜索的组合框与列表，拥有输入焦点、active descendant、分组和命令禁用原因。

**自测与复盘**：为保存结果设计 inline error、toast、持久 banner 的升级规则，并实现 Command 面板键盘上下选择。
<details>
<summary>参考要点</summary>
反馈强度匹配任务阻碍：可恢复轻反馈用 toast，需要确认用 dialog，持续失败保留持久入口；命令须说明禁用原因。
</details>

### 第 23 课：图标规范、SVG Sprite 与 Storybook 文档`【核心必学】`
图标是语言不是装饰：统一网格、描边、尺寸、颜色继承与光学修正，按钮中的图标不得替代文字名称，纯图标按钮要有 aria-label 与 tooltip。SVG Sprite 减少重复但注意 symbol id 全局唯一、外部引用、缓存与 CSP；Storybook 记录状态矩阵、键盘、受控 API、可访问名称、暗色与溢出，视觉回归只捕获稳定场景。

**自测与复盘**：定义一个图标组件的 size/tone/decorative API，并在 Storybook 矩阵覆盖默认、禁用、加载、错误、暗色与长文案。
<details>
<summary>参考要点</summary>
装饰图标 aria-hidden，语义图标需名称；文档与回归必须覆盖状态和数据，不只展示漂亮默认态。
</details>

## 阶段五：精通 · 设计协作与发布治理（第 24–28 课）

### 第 24 课：Figma Variables 与 Auto Layout 到前端 Token`【核心必学】`
Figma Variables 的模式（明暗/品牌）可对应语义 Token，集合与作用域映射到前端层；Auto Layout 的 gap、padding、hug/fill 与约束映射到 Flex/Grid 和容器查询。不能机械导出所有图层属性，设计意图要映射为可组合组件 API，并记录无法一一对应的差异与检查方式。

**自测与复盘**：把一个带明暗模式和紧密/舒适模式的卡片变量表映射成 JSON Token，并指出一项无法直接导出的布局语义。
<details>
<summary>参考要点</summary>
设计变量映射角色与模式，布局映射意图与约束；导出只搬运值，语义和响应式行为仍需人工建模。
</details>

### 第 25 课：Token 同步流水线、版本与 PR 检查`【核心必学】`
设计工具导出、转换器、schema 校验、构建产物和消费端应形成单向流水线；差异 PR 要显示删除/修改值、受影响主题与对比度。Token 版本遵循变更级别，重命名保留兼容别名或迁移说明；不能把设计工具文件 URL 当作运行时依赖。流水线要锁定格式版本并验证重复名、循环引用与无效颜色。

**自测与复盘**：设计从 Figma 变量到 CSS 变量、TS 类型和组件包的流程图，在 PR 中加入删除 Token 的阻断检查。
<details>
<summary>参考要点</summary>
单一来源、可重复转换、差异可审阅；删除或重命名必须做消费者扫描与迁移，运行时只用生成产物。
</details>

### 第 26 课：组件包打包、导出与 Tree Shaking`【核心必学】`
库要有稳定入口、组件分路径导出、样式与 sideEffects 声明、类型声明和 peerDependencies，避免把 React/Vue 或整套图标打进每个页面。打包器要保留具名导出与纯函数标注，CSS 变量可随包分发但与 Tailwind 扫描策略协调。用消费端真实应用分析产物，而不是只看库自身 bundle。

**自测与复盘**：为 Button、Dialog 和图标设计 exports，并验证只引用 Button 的消费端不包含 Dialog 业务代码。
<details>
<summary>参考要点</summary>
公开入口决定 API 与摇树边界；框架和宿主样式作为 peer/契约，产物要在真实消费端检查。
</details>

### 第 27 课：设计走查：把“感觉不对”变成可验证差异`【核心必学】`
走查先核对任务路径、信息层级、间距节奏、字体、状态与可访问性，再用 Token、截图和度量定位。不要用截图逐像素代替语义判断：响应式、数据长度、字体缩放和主题都可能让像素不同。缺陷描述包含环境、Token/组件版本、期望角色、实际影响与复现数据，修复后回流到组件或 Token 而不只改单页。

**自测与复盘**：把“按钮有点歪”改写成可复现走查项，定位是图标基线、控制高度、Token 映射还是布局约束问题。
<details>
<summary>参考要点</summary>
走查描述证据与设计合同，不凭喜好；共性问题回到系统层修，不留下页面级补丁。
</details>

### 第 28 课：避免过度抽象与设计系统治理`【核心必学】`
组件库不应预知所有业务：先出现稳定重复模式，再抽象通用接口；一次性需求留在业务层。每个公开组件有 owner、状态、版本、可访问性验收、依赖和弃用计划；每季度根据使用率与问题关闭无用变体。Token 与组件变更要有 RFC/迁移说明，但流程重量与影响范围匹配。

**自测与复盘**：判断三个重复场景中哪些该抽为变体、槽或独立组件，并为一项弃用组件写迁移与保留周期。
<details>
<summary>参考要点</summary>
抽象由稳定共性驱动；不同业务语义不宜硬并入同一组件。治理关注所有权、兼容与退出机制，而非无限评审。
</details>

### 附录 A：3 层 Token 规范模板

| 层 | 例子 | 所有者 | 允许变化 |
| --- | --- | --- | --- |
| Primitive | color.blue.600、space.4、radius.2 | 品牌/基础 | 新增色阶或标尺，不直接表达页面角色 |
| Semantic | surface.raised、text.muted、danger.bg、focus.ring | 主题系统 | 随明暗、品牌、密度切换 |
| Component | button.height.md、dialog.overlay、alert.border | 组件 owner | 随组件尺寸/状态变化 |

命名顺序建议：`category.role.variant.state`；禁止组件名反向进入全局语义，如 `semantic.pageA.blue`。

### 附录 B：12 道折叠自测

<details>
<summary>1. Tailwind 为什么不生成全部工具类？</summary>
它扫描可静态发现的候选类并按需生成，体积与项目实际使用相关。
</details>
<details>
<summary>2. Primitive 能否直接被业务页面大量引用？</summary>
不建议；页面应消费语义/组件层，否则主题切换和重构困难。
</details>
<details>
<summary>3. 暗黑模式为什么不能只反色？</summary>
表面层级、对比、阴影、图片和状态色都需要重新映射。
</details>
<details>
<summary>4. clsx 与 tailwind-merge 分工是什么？</summary>
clsx 组合条件类，merge 处理同组 Tailwind 冲突的后者覆盖。
</details>
<details>
<summary>5. 容器查询与视口断点怎么选？</summary>
组件按父容器适配用容器查询，页面整体布局再考虑视口断点。
</details>
<details>
<summary>6. 无头组件到底“无头”在哪里？</summary>
它保留状态、语义、键盘和焦点逻辑，不绑定视觉皮肤。
</details>
<details>
<summary>7. 源码复制 shadcn/ui 后谁是维护者？</summary>
你的仓库是维护者，需要记录上游差异、升级与安全修复职责。
</details>
<details>
<summary>8. Dialog 关闭后焦点应去哪？</summary>
优先回到打开它的触发控件；若已消失则去稳定的逻辑位置。
</details>
<details>
<summary>9. 为什么不能给菜单每项都设 tabindex=0？</summary>
会破坏 roving tabindex 的单停靠点模式和键盘方向键模型。
</details>
<details>
<summary>10. 受控组件的内部状态能否覆盖 props？</summary>
不能；受控最终值由父级 props 决定，回调只是请求变更。
</details>
<details>
<summary>11. 图标按钮怎样有可访问名称？</summary>
用可见文字或 aria-label，装饰性 SVG 设 aria-hidden 且 focusable=false。
</details>
<details>
<summary>12. 何时才应把业务模式抽进组件库？</summary>
模式重复且语义合同稳定、所有权与无障碍验收明确后再抽象。
</details>

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 先改 Token 再改组件，先改组件再改页面；直接在页面覆盖颜色，三个月后一定出现十个“近似主色”。
2. 无头逻辑和皮肤分仓思维：去掉 CSS 仍能用键盘完成核心任务，才说明组件行为不是靠鼠标 demo 撑起来的。
3. 每个公共组件交四份材料：API 状态矩阵、键盘/屏幕阅读器验收、Storybook 稳定场景、使用与弃用数据；少一份都可能把问题推给业务方。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
翻车现场：动态拼 Tailwind 类名导致生产没样式；把焦点陷阱写在全局 keydown 里导致两个弹层同时抢 Escape；用红色代替错误文本；为了一个活动页把特殊颜色写进 semantic；复制 shadcn 后长期不合并关键无障碍修复。救火顺序：① 先确认 DOM 真实属性与计算样式；② 检查扫描/构建产物和 Theme 映射；③ 用键盘与屏幕阅读器复现；④ 回退到行为层、皮肤层还是 Token 层；⑤ 加最小回归场景并把规则写进组件文档。

### 三、随身工具箱与老手组合口诀
工具：Tailwind 官方文档、组件源码、浏览器计算样式与无障碍树、Storybook、axe 类静态检查（只作起点）、对比度计算器、设计 Token schema。口诀：值进 Token，行为进无头，变体进 cva，组合进插槽，语义进 ARIA，稳定进文档。
