# Next.js App Router 全栈与 ECharts 数据可视化看板教程

> 官方文档直链（100% 离线正文只把链接作为参考，不加载外部资源）：[Next.js 官方文档](https://nextjs.org/docs) · [React 官方文档](https://react.dev/learn) · [Apache ECharts 文档](https://echarts.apache.org/handbook/zh/get-started/)
>
> 版本基线：`React 19 · Next.js App Router · ECharts 5/6`；前置建议：需先掌握 React 19 核心 Hooks、TypeScript 与基础 HTTP 概念。

Next.js 把 React 组件、路由、服务端渲染、数据获取、缓存与部署接成一个应用框架；App Router 的关键不是多学几个文件，而是分清 Server/Client 边界、身份、缓存与失败恢复。数据可视化则要把 ECharts 生命周期、尺寸、主题、大数据性能与可访问性当成完整组件合同。

**离线学习约定**：每课先完成最小闭环，再做边界与失败分支，最后保存可复测证据。正文中的代码、命令和结论均不依赖 CDN、在线字体或远程脚本。

## 阶段一：零基础 · App Router 文件与边界（第 1–5 课）

### 第 1 课：Next.js 的定位与最小 App Router 工程`【零基础必修】`
Next.js 在 React 上提供文件路由、布局、服务端渲染、Server Components、数据缓存、Server Actions、Route Handlers 与部署构建；App Router 以 app 目录为入口。先创建最小页面、layout、全局样式和脚本，明确服务器/浏览器环境配置，理解 Next 不是 React 的替代品，而是 React 的框架层。

**自测与复盘**：搭建最小 App Router 项目，列出 app/page、layout、globals、next.config、public 与环境文件的职责。
<details>
<summary>参考要点</summary>
Next 在 React 之上组织路由、渲染和数据；先分清哪些文件在服务端运行、哪些会被打包到客户端以及各自环境变量。
</details>

<!-- WIDGET:nextjs_rsc_lab -->


> **主流开发工具 / IDE**：推荐使用 **WebStorm** 或 **VS Code（ESLint / Prettier / TypeScript 扩展）**，**勿用系统记事本编写代码**。

### 第 2 课：App Router 文件约定：page、layout、route 与私有目录`【零基础必修】`
page 暴露可访问 UI，layout 包裹子路由并保留状态，route 定义 HTTP handler，loading/error/not-found 提供路由段边界；文件夹名映射 URL 段，私有 _folder 不参与路由，route group (group) 组织布局但不进 URL。并行/拦截路由要按真实产品需要再学，不能为了结构美观制造路由冲突。

**自测与复盘**：为一个 /dashboard/orders/[id] 路径画出 page/layout/loading/error/not-found 与 route handler 的文件树。
<details>
<summary>参考要点</summary>
文件约定把 URL、UI 边界和 HTTP 入口编译成路由；布局嵌套影响状态保留与错误范围，私有/分组命名要核对 URL 结果。
</details>

### 第 3 课：嵌套 Layout、Route Groups 与状态保留`【零基础必修】`
根 layout 负责 html/body、字体和全局 provider，局部 layout 可共享侧栏/导航，导航到同 layout 下页面时布局实例与部分状态可保留。Route group 让不同 URL 区域共享一套布局而不增加路径段；不要把用户隔离数据放可跨身份共享的模块全局，布局内客户端状态也要随身份切换重置。

**自测与复盘**：设计营销与管理两个路由组、各自布局，以及身份切换时如何清理导航/弹窗状态。
<details>
<summary>参考要点</summary>
Layout 是渲染边界也是持久边界；状态保留需与身份/路由生命周期一致，分组只影响组织与布局，不改变 URL 语义。
</details>

### 第 4 课：loading、error、not-found 与错误恢复边界`【零基础必修】`
loading.tsx 在路由段加载时显示流式占位，error.tsx 必须是 Client Component 并接收 error/reset，not-found 处理 404；错误边界不能捕获同级 layout 或自身错误，需要放到更上层。错误 UI 要保留重试、返回安全页与不泄露堆栈，404 与业务无权限/空列表不同，不要把所有失败都当 500。

**自测与复盘**：为订单页面区分 loading、404、数据库失败与字段拒绝四种状态，写清 reset/reload 和用户下一步。
<details>
<summary>参考要点</summary>
失败要按语义分类并由正确路由边界处理；error 边界在客户端恢复，不吞错误、不展示内部细节，reset 只重试该段而非无限循环。
</details>

### 第 5 课：Server Components 与 Client Components 渲染边界`【核心必学】`
Server Components 在服务器渲染，可直接访问数据库/私钥，不发送组件 JS；Client Components 需在前端水合，支持 state、effect、事件与浏览器 API，并用 'use client' 标入口。导入图决定边界：服务器组件可渲染客户端组件，客户端组件不能直接导入服务器专用组件。尽量把小交互岛放叶子，不要把大页面整体变客户端。

**自测与复盘**：把搜索表单、结果图表和数据库查询拆成服务端/客户端组件，标出 Props 序列化与可发送字段。
<details>
<summary>参考要点</summary>
边界由 import graph 决定，不是文件位置；服务端保存秘密与大查询，客户端只接收可公开、可序列化的最小数据。
</details>

> 图解占位 `P-205`：服务端组件直连数据库与客户端交互岛边界示意图。目标文件 `assets/illustrations/react-nextjs-echarts-course/04-nextjs-rsc-client-boundary.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

## 阶段二：入门 · 数据、缓存、流与 Server Actions（第 6–11 课）

### 第 6 课：Server Components 直连数据库与最小数据投影`【核心必学】`
服务端组件可调用 ORM/API/文件读取，优势是减少浏览器往返、保持数据库凭据在服务端；但每个请求仍要按用户身份、租户和数据权限筛选，查询只选择必要字段，避免把 password、成本价或内部标记序列化给客户端。连接池与请求生命周期要匹配运行环境，不把连接放模块全局随意复用。

**自测与复盘**：为一个订单列表写服务端查询：按 session 用户/租户过滤、只投影页面字段，并解释为什么不在客户端 fetch 后再隐藏价格。
<details>
<summary>参考要点</summary>
服务端数据访问是权限与隐私边界；最小投影既降 payload 也防泄漏，ORM 查询必须显式带用户/租户条件，隐藏 UI 不算授权。
</details>

### 第 7 课：Client Components、状态与副作用边界`【核心必学】`
客户端组件处理输入、弹层、图表、拖拽、浏览器存储和需要局部状态的交互；useState/useEffect 是浏览器生命周期，服务端渲染时不会执行 effect。外部同步放 effect，派生值在 render/computed 逻辑计算，异步请求优先框架/查询库；组件卸载清理监听、订阅、图表与 AbortController。

**自测与复盘**：把筛选输入与图表交互放客户端，把数据库读取放服务端，说明哪个状态必须在前端且如何取消请求。
<details>
<summary>参考要点</summary>
客户端组件只为真实交互需要买单；派生状态不复制、effect 只同步外部系统，卸载清理资源，避免把 secret 或大数据 Props 带过边界。
</details>

### 第 8 课：Props 序列化、server-only 与泄漏防线`【核心必学】`
跨 Server→Client 的 Props 必须可序列化，Date Map 等需按框架支持与版本转换，函数通常只能是 Server Action 或明确边界；server-only 包可让误导入在构建期失败，NEXT_PUBLIC_ 变量会进入客户端。安全字段通过白名单 DTO/投影，日志/错误不含秘密，不要用 'use client' 组件接收完整数据库对象再自行删字段。

**自测与复盘**：为订单详情定义 Server DTO、Client Props 和禁止字段列表，并说明 server-only 与 NEXT_PUBLIC_ 的防线。
<details>
<summary>参考要点</summary>
边界两侧是不同环境与信任域；只传最小公开数据，秘密模块用 server-only 阻断误导入，公开环境变量不代表敏感值可暴露。
</details>

### 第 9 课：fetch 缓存、动态渲染与请求去重`【核心必学】`
在 Next 数据获取中要明确每次请求是否缓存、缓存多久、按什么键以及用户身份是否影响结果；fetch 缓存选项、路由动态行为和运行时数据源需一起看，不能只写 force-cache 就以为全局正确。React 请求去重只解决同一渲染路径重复调用，不替代持久缓存的键/失效；带 cookie/authorization 的结果通常不应公共缓存。

**自测与复盘**：给公共文章、用户订单和实时库存列出缓存/动态/身份维度，并指出一个可能跨用户串数据的错误配置。
<details>
<summary>参考要点</summary>
先判断数据是否用户专属、可缓存性与新鲜度，再选动态或缓存；缓存键包含身份/租户/语言等变体，请求去重不等于持久缓存。
</details>

### 第 10 课：revalidatePath、revalidateTag 与 ISR 失效`【核心必学】`
revalidatePath 按路径失效，revalidateTag 按数据标签失效，适合内容更新后让相关页面重新生成；标签要建在数据读取处，写操作成功后调用，并考虑边缘传播、批量标签、旧版本页面与立即访问。ISR/静态生成降低源站压力，但个性化数据、库存/权限与高写入场景要避免错误静态缓存。

**自测与复盘**：为商品列表和详情设计 tags：list-products、product:id，写操作后只失效相关标签并处理重建失败。
<details>
<summary>参考要点</summary>
失效策略由数据依赖决定，标签粒度太粗会抖动、太细会漏；写后失效与读时标签一致，用户专属/实时数据不盲用静态 ISR。
</details>

### 第 11 课：Streaming、Suspense 与渐进式首屏`【核心必学】`
App Router 可用 loading/Suspense 把慢查询隔离成流式片段，让页头与导航先出现，慢模块稍后替换；但首屏 LCP 内容若被放进最慢边界，用户仍会觉得慢。服务端慢任务要有独立数据、错误与超时，骨架尺寸稳定避免 CLS，客户端水合后不要重复请求同一数据。

**自测与复盘**：把仪表盘拆成快速概览、慢图表和低优先级日志三个边界，定义各自 fallback、错误与超时。
<details>
<summary>参考要点</summary>
Streaming 改变交付顺序而非让慢任务变快；关键内容优先，Suspense 边界要稳定可访问，服务端和客户端数据去重，失败可局部恢复。
</details>

## 阶段三：进阶 · 写入、鉴权与基础设施（第 12–17 课）

### 第 12 课：Server Actions 与表单写入边界`【核心必学】`
Server Action 是由表单/客户端调用的服务端函数，用 'use server' 标记，可渐进增强表单；它仍是公开网络入口，必须做身份、权限、CSRF/同源约束、输入 schema、大小限制、幂等和审计。Action 不要信任隐藏字段里的 userId/price，成功后可 revalidatePath/Tag 与 redirect，失败返回字段错误而不是丢栈。

**自测与复盘**：写创建订单 Action：从 session 取用户、Zod 校验字段、服务端计算金额、幂等键、事务写入与 revalidateTag。
<details>
<summary>参考要点</summary>
Action 是服务端入口而非可信内部函数；身份来自会话、金额服务端计算、输入/大小/权限/幂等齐全，返回可序列化错误并失效正确缓存。
</details>

### 第 13 课：Zod 运行时校验、useActionState 与表单状态`【核心必学】`
TypeScript 类型不能验证运行期 JSON/FormData，Zod 等 schema 在服务端校验并给出字段错误；客户端可复用 schema 改善体验但不能替代服务端。useActionState/useFormStatus 管理 action 结果与 pending，提交按钮反馈要防止重复并保留输入；错误映射到字段/摘要与可访问 live，成功跳转后不要让旧错误残留。

**自测与复盘**：为必填、金额范围、枚举与未知字段写 Zod schema，并把字段错误映射到 aria-describedby 与错误摘要。
<details>
<summary>参考要点</summary>
运行时 schema 是服务端信任起点，未知字段拒绝、类型/范围/枚举严格；客户端只做提前反馈，action 状态可序列化、pending/错误/成功和焦点清晰。
</details>

### 第 14 课：Route Handlers、REST 与流式响应`【核心必学】`
app/api/.../route.ts 导出 GET/POST 等 HTTP 方法，适合第三方 webhook、移动端 API、流式 SSE 或不能做 Server Action 的写入；读取 request body/size、校验 Content-Type、鉴权、限流、缓存头与错误状态码要显式。文件缓存动态行为不等于授权，webhook 需签名/时间戳/重放防护，SSE 要处理取消与连接清理。

**自测与复盘**：写一个 GET 订单列表与 POST webhook handler：鉴权、schema、状态码、Cache-Control、幂等和取消/日志脱敏。
<details>
<summary>参考要点</summary>
Route Handler 是标准 HTTP 合同，不能假设网页同源；方法/状态码/缓存/限流/签名/大小和取消都要定义，内部错误不泄露堆栈。
</details>

### 第 15 课：Middleware：边缘预检与不能承担的授权`【核心必学】`
middleware 可重定向、改写、设置安全头或做轻量会话预检，但运行环境/匹配范围与边缘限制要理解，数据库调用和完整业务授权不应塞进去。它不能替代 Route Handler/Server Action/数据层的身份校验，因为匹配可能被绕过或路径变化；安全头与 CSP 要集中管理并测试。

**自测与复盘**：列出 middleware 做重定向/安全头，以及数据层再次验权的两层职责，说明为什么只在 middleware 查 cookie 不够。
<details>
<summary>参考要点</summary>
Middleware 是请求边缘体验与预检层，不是唯一安全边界；所有敏感入口在最终资源处按会话/租户/动作重新授权，安全头用一致策略。
</details>

### 第 16 课：会话、Cookie、角色与站内授权模型`【核心必学】`
登录态可来自 Auth 服务、数据库 session 或签名 token；Cookie 需 HttpOnly/Secure/SameSite、过期与轮换，服务端从会话解析身份而非客户端传 role。授权模型区分认证、角色、资源所有权与动作权限，页面、Action、Route Handler 共用一个策略函数；退出/切换租户清缓存与会话，权限变化能失效。

**自测与复盘**：为“订单编辑”写策略函数：已登录、同租户、拥有者或管理员、订单未锁定，并说明四类入口都调用。
<details>
<summary>参考要点</summary>
身份来自可信会话，权限按动作与资源判定；页面隐藏不是授权，策略集中并在服务端每次请求/写入复验，缓存按身份隔离。
</details>

### 第 17 课：数据库、Prisma/Drizzle 与事务一致性`【核心必学】`
ORM 管理 schema、查询和迁移，连接池与服务端运行时匹配；写入跨表状态（库存/订单/支付记录）要在事务内，并处理隔离级别、唯一约束与幂等键。查询避免 N+1，只取必要字段；迁移先在兼容窗口扩展、回填、再切换，生成/发布流程可回滚。不要为了 Demo 让客户端直接拿数据库凭据。

**自测与复盘**：为下单事务列出订单、库存、幂等记录操作、并发约束、失败回滚与迁移步骤。
<details>
<summary>参考要点</summary>
ORM 是服务端数据模型，不消除事务和并发；写路径用约束/事务/幂等/审计保证一致，迁移与发布兼容，凭据绝不进客户端。
</details>

## 阶段四：深入 · ECharts、交互与大屏（第 18–23 课）

### 第 18 课：ECharts 架构与 React 挂载生命周期`【核心必学】`
ECharts 实例绑定 DOM 容器，setOption 负责数据/样式/交互配置，dispose 释放监听与画布资源；React 客户端组件在 effect 初始化，清理函数 dispose，StrictMode 重复挂载不能重复建实例。SSR 不直接生成 canvas，可给稳定尺寸容器和占位；resize 与主题变化显式更新，图表事件通过实例绑定并在卸载移除。

**自测与复盘**：写一个客户端 Chart 组件：ref 容器、effect init/setOption/dispose、严格模式不重复实例，并处理无数据。
<details>
<summary>参考要点</summary>
ECharts 是命令式实例生命周期，React 是声明式组件生命周期；创建/更新/销毁一一对应，SSR 只渲染稳定容器与可访问说明。
</details>

### 第 19 课：按需引入与 Tree Shaking`【核心必学】`
从 echarts/core 引入 init/use 与具体图表、组件、渲染器，只注册实际类型；全量 import 会把大量图表和语言打进包。注意业务是否动态切换类型、地图 GeoJSON/JSON 大小、主题与语言注册，按需边界要覆盖运行路径。用 Bundle Analyzer 与运行时加载验证，不为减几十 KB 把维护复杂度放大。

**自测与复盘**：为折线、柱状、tooltip、legend 与 grid 写最小注册表，验证构建产物不含未用 3D/地图模块。
<details>
<summary>参考要点</summary>
按需导入依赖精确注册；注册项必须覆盖所有运行分支，主题/语言/地图资源另计体积，收益用真实消费端 bundle 验证。
</details>

### 第 20 课：ResizeObserver、容器尺寸与防抖`【核心必学】`
图表宽高应由父容器约束与 CSS 决定，ResizeObserver 监听盒子变化并在下一帧/防抖后 chart.resize，卸载 disconnect；隐藏 tab/折叠容器恢复后要重新测量，不能只监听 window resize。零尺寸、快速拖拽与打印/导出需要边界策略；不要把 size 设置为固定像素和百分比混用导致循环抖动。

**自测与复盘**：实现图表在侧栏折叠、tab 切换、移动旋转下 resize，处理零尺寸并断开 observer。
<details>
<summary>参考要点</summary>
尺寸来自可测量容器，观察器只在挂载后连接；resize 合并到帧、清理 observer，隐藏状态恢复需重新测量且避免 resize 循环。
</details>

### 第 21 课：大数据量、降采样与渲染像素预算`【核心必学】`
折线几十万点会同时增加数据序列化、ECharts 配置与浏览器绘制成本；按业务先聚合到时间桶、LTTB/抽样或后端预聚合，保留 min/max/异常点以免压平尖峰。dataZoom 可按范围再请求更细数据，Web Worker 可做预处理；性能预算要看点数×像素/系列/动画，而不是只设置一个全局 threshold。

**自测与复盘**：为 50 万条时序数据设计聚合 + 缩放取细节策略，说明峰值、均值和异常如何保留。
<details>
<summary>参考要点</summary>
大数据先建模范围和精度，聚合/抽样要保住决策特征（峰谷/异常）；按可见窗口加载并限制像素与系列，Worker 分担预处理但不替代信息保真。
</details>

### 第 22 课：暗黑主题、响应式与可访问图表`【核心必学】`
主题切换要同时更新 ECharts theme/option、容器背景、tooltip 对比、系列色与边框，并触发必要的 setOption；响应式字体、标签旋转、图例换行与触摸交互影响可读性。Canvas 图表要给标题/摘要/数据表或 aria 描述，键盘无法直接浏览时要提供等价表格/下载；颜色不是唯一分类编码，动画尊重 reduced-motion。

**自测与复盘**：为折线与柱状图提供主题切换、移动布局、颜色/纹理/标签、aria 摘要与可展开数据表，并验证对比。
<details>
<summary>参考要点</summary>
主题是一套语义映射，不是只换背景；图表必须有文字/表格/可访问摘要与多编码，颜色/动画和键盘触摸边界都要验证。
</details>

### 第 23 课：看板数据流、空态、权限与错误恢复`【核心必学】`
看板由服务端数据、客户端筛选和图表交互组成，筛选条件可写 URL，查询按用户/租户授权；每个卡片/图表独立 loading/empty/error/partial，避免一个慢图表拖垮整页。缓存键包含筛选、身份和时间窗，实时刷新用可见性/间隔/取消控制；导出和 drill-down 也要做同样权限与 schema 校验。

**自测与复盘**：为多图表看板设计 URL 筛选、服务端权限、每图状态、刷新/取消、缓存失效和导出审计。
<details>
<summary>参考要点</summary>
看板是多个独立数据合同；筛选/身份/时间窗进入缓存键，图表状态隔离可恢复，导出/下钻与屏幕读取走同一授权，实时刷新有生命周期。
</details>

## 阶段五：精通 · SEO、性能、部署与毕业项目（第 24–28 课）

### 第 24 课：Metadata、sitemap、robots 与分享图`【核心必学】`
App Router 可在 layout/page 导出 metadata/generateMetadata，结合标题模板、description、canonical、alternates、Open Graph/Twitter；动态详情要基于可信内容生成，不把用户输入直接塞结构化字段。sitemap/robots 由路由与站点策略生成，私密/搜索页按规则排除；OG 图应稳定可缓存且尺寸/内容与页面一致。

**自测与复盘**：为多语言商品详情生成 metadata、canonical/hreflang、sitemap 条目与 OG 图 URL，并排除后台页面。
<details>
<summary>参考要点</summary>
元数据要真实唯一并与可见内容/URL 一致；动态生成做转义与授权，sitemap/robots 反映可抓取范围，OG 图是可缓存公开资源。
</details>

### 第 25 课：图片、字体、脚本与 Next 性能预算`【核心必学】`
next/image 提供尺寸、格式/响应式与懒加载能力但远程域名、loader、尺寸和质量要配置；首屏 LCP 图不能用懒加载和过低 quality，字体通过 subsets/display/预加载控制，第三方脚本按策略延迟。Server Components 减少客户端 JS，但 Client bundle、图表库和字体仍要测；每次改动看真实路由瀑布、LCP/INP/CLS 与 bundle。

**自测与复盘**：为一个内容详情页列 LCP 图、字体、客户端图表和第三方脚本的加载优先级与预算，并把图表降到交互后再加载。
<details>
<summary>参考要点</summary>
减少客户端 JS 不只靠 RSC 标记；关键图片/字体/脚本按首屏需要排序，图表与第三方延后但不破坏功能，预算与字段共同验证。
</details>

### 第 26 课：Docker standalone、Nginx 与环境配置`【核心必学】`
Next 可按输出模式构建 standalone 服务，镜像只保留运行所需文件；多阶段构建固定 Node/依赖版本，运行用户最小权限，环境变量/秘密由运行时注入而非烘焙。Nginx/反向代理处理 TLS、压缩、静态资源缓存、请求头与超时，健康检查/优雅关闭和连接池要匹配；边缘/Vercel 与自托管行为不同，以选定平台文档为准。

**自测与复盘**：设计多阶段镜像：依赖/构建/运行分离，非 root、运行时秘密、standalone 启动、健康检查与静态资源缓存。
<details>
<summary>参考要点</summary>
部署产物与运行配置分离，秘密运行时注入；镜像最小权限可复现，代理/缓存/超时与健康关闭有证据，平台差异经过验证。
</details>

### 第 27 课：可观测性、错误日志与 SourceMap`【核心必学】`
生产日志要带 request id、路由、用户/租户的不可逆标识（注意隐私）、版本与耗时，错误区分输入/权限/外部依赖/内部故障，不记录 token、密码、完整 PII。SourceMap 私下上传并受访问控制，客户端错误上报做采样与上下文，白屏/水合失败/图表创建失败有检测与回退；告警按影响面和版本聚合，保留回滚开关。

**自测与复盘**：为订单详情与图表页写日志字段、客户端错误边界、SourceMap 上传和三项告警阈值，并去掉敏感字段。
<details>
<summary>参考要点</summary>
日志服务排障同时保护隐私；版本/路由/request id 串联，SourceMap 不公开，客户端错误边界与降级可恢复，告警看影响面和趋势。
</details>

### 第 28 课：毕业实战：全栈交互式数据看板`【核心必学】`
完成登录/会话、服务端权限、App Router 嵌套布局、订单/指标查询、Server Action 写入、Route Handler webhook 或流、缓存标签、图表按需与降级、暗黑主题、可访问表格、部署监控。先画边界与数据流，再实现读/写/失效/失败，测试权限串租户、缓存跨用户、慢查询流式、ECharts 销毁和大数据降采样；发布前设性能预算、SourceMap 安全与回滚方案。

**自测与复盘**：提交架构图/边界清单、API 与 Action 合同、缓存标签表、图表性能与可访问记录、部署/监控/回滚和验收证据。
<details>
<summary>参考要点</summary>
毕业标准是服务端安全、缓存正确、交互可用、图表可读且资源可回收、部署可观测可回滚；每条结论都有代码路径与验证证据。
</details>

### 附录 A：App Router 文件、RSC 与缓存速查

| 位置/能力 | 运行环境 | 主要职责 | 常见边界 |
| --- | --- | --- | --- |
| page/layout | Server 默认 | 路由 UI 与共享壳 | 可含 Client 子组件；layout 状态可能持久 |
| loading/error/not-found | 路由段 | 加载/错误/404 边界 | error 需客户端；不能捕获更高层错误 |
| Server Component | 服务端 | DB、秘密、最小查询 | Props 可序列化，不发送组件 JS |
| Client Component | 浏览器/水合 | 事件、effect、图表 | 不拿 server-only/秘密，少放大边界 |
| Server Action | 服务端入口 | 表单/写入 | 重验身份/权限/schema/幂等/大小 |
| route.ts | HTTP | REST/webhook/SSE | 标准状态码/cache/签名/限制 |
| middleware | 边缘/请求 | 跳转/安全头/预检 | 非唯一授权边界，能力有限 |
| revalidateTag | 缓存失效 | 按数据标签刷新 | 读写标签一致，身份/租户隔离 |

### 附录 B：12 道折叠自测

<details>
<summary>1. 'use client' 标在父组件后子树都会发 JS 吗？</summary>
入口以下相关客户端模块会进入客户端图，服务器组件可作为 children 传入不被等同打包；边界应由导入图理解并尽量靠叶子。
</details>
<details>
<summary>2. Server Component 能直接使用 useState 吗？</summary>
不能；state/effect/浏览器 API 需要 Client Component。
</details>
<details>
<summary>3. Server Action 为什么不能信 userId/price 字段？</summary>
它们是外部输入，用户可从请求构造；身份从会话，金额/权限在服务端重新计算。
</details>
<details>
<summary>4. middleware 能作为唯一鉴权吗？</summary>
不能，匹配和运行边界有限且不是最终资源；Action/Route/数据层必须再次授权。
</details>
<details>
<summary>5. revalidatePath 与 revalidateTag 怎么选？</summary>
按路径适合少量固定页面，按标签适合多个依赖同一数据的内容；标签由读取处建立并与写后失效一致。
</details>
<details>
<summary>6. 用户订单适合公共 force-cache 吗？</summary>
不适合，缓存键/授权/隐私必须按用户或租户隔离，否则会串数据。
</details>
<details>
<summary>7. Suspense 能改进总数据耗时吗？</summary>
它改进首屏交付和局部等待，不降低慢查询本身；关键内容仍需优先与独立错误。
</details>
<details>
<summary>8. ECharts 什么时候 dispose？</summary>
组件卸载、实例替换和路由离开时；清理 resize/事件并能防 StrictMode 双挂载重复实例。
</details>
<details>
<summary>9. ECharts 按需引入最容易漏什么？</summary>
图表/组件/渲染器/主题/语言/地图等运行分支；注册必须覆盖所有动态路径并测 bundle。
</details>
<details>
<summary>10. 50 万点为什么不能直接 setOption？</summary>
序列化、配置、布局与像素绘制成本爆炸；按时间桶/抽样/可见窗口聚合，并保留异常峰谷。
</details>
<details>
<summary>11. Canvas 图表怎样做无障碍？</summary>
标题/摘要/aria 描述、等价数据表、键盘访问路径/导出、非颜色唯一编码和 reduced-motion；不要把 Canvas 当唯一文本。
</details>
<details>
<summary>12. SourceMap 为什么不能公开？</summary>
可能泄露源码、内部路径和秘密；私下上传到受控错误平台并配置访问/保留期。
</details>

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 先画 RSC/Client 边界再写文件：数据库、秘密和查询留服务端；状态、事件、浏览器 API 放最小客户端岛，不用一个 'use client' 包住整页。
2. 每个缓存键都带身份/租户/语言/时间窗语义，读写标签统一；revalidateTag 只让数据过期，不能阻止越权读取。
3. 图表组件三件事先做对：effect 内 init/setOption、清理 dispose、ResizeObserver disconnect；数据大先降采样/聚合，Canvas 之外给文字或表格。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
翻车现场：客户端 Props 带完整用户对象泄露密码；middleware 查完 cookie 就以为安全；Action 信前端价格；ISR 把私有订单公共缓存；ECharts 路由切换内存暴涨；图表数据几十万点让大屏卡死。救火顺序：① 查服务端/客户端 payload 和代码边界；② 查 Action/Route/数据层授权的每一跳；③ 查缓存键、标签与响应头；④ 查图表生命周期、尺寸、点数与 bundle；⑤ 用串租户/慢网/大数测试并做灰度和回滚。

### 三、随身工具箱与老手组合口诀
工具：Next 构建与路由调试、React DevTools Profiler、Browser Network/Performance、Bundle Analyzer、ECharts 示例与性能面板、数据库 explain/日志。口诀：秘密留服务端，边界靠叶子；身份进缓存，失效按标签；图表有生命周期，数据先聚合。
