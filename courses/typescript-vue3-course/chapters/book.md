# Vue 3 响应式、组件与工程化求职实战

> 官方文档直链（100% 离线正文只把链接作为参考，不加载外部资源）：[Vue 3 官方文档](https://vuejs.org/guide/introduction.html) · [Pinia 官方文档](https://pinia.vuejs.org/) · [Vue Router 官方文档](https://router.vuejs.org/guide/)
>
> 版本基线：`Vue 3 · TypeScript · Pinia · Vue Router`；前置建议：需先掌握 HTML/CSS、现代 JavaScript 与 TypeScript 核心。

Vue 3 的优势是渐进式接入、清晰的模板与组件模型，以及以 Proxy 为基础的响应式系统；但真正上线还要理解 ref/reactive 边界、派生值与副作用、清理、内置组件、Pinia、Router 权限、请求竞态和性能证据。本课从零搭建到中后台交付，不把 TypeScript 基础语法当成本课主体。

**离线学习约定**：每课先完成最小闭环，再做边界与失败分支，最后保存可复测证据。正文中的代码、命令和结论均不依赖 CDN、在线字体或远程脚本。

## 阶段一：零基础 · 项目、模板与组件合同（第 1–6 课）

### 第 1 课：Vue 3 的渐进式模型与工程起点`【零基础必修】`
Vue 可只在页面局部挂载，也可配合 Router、Pinia 和构建工具组成完整应用；Vue 3 使用组合式 API 组织逻辑，模板仍是声明式视图。先用 Vite 的 Vue + TypeScript 模板跑通入口、根组件、样式和开发服务器，再理解编译宏 defineProps/defineEmits，不用 Options API 的历史术语混淆当前项目。

**自测与复盘**：创建一个最小 Vue 3 + TS 项目，标出入口 main.ts、App.vue、组件目录、路由与 store 的职责。
<details>
<summary>参考要点</summary>
入口负责挂载与插件，页面/组件负责界面与交互，状态/服务负责共享数据与 I/O；先有最小闭环再引入生态。
</details>

<!-- WIDGET:vue3_reactivity_lab -->

#### 标准 Vue 3 + Vite 工程目录结构与 `package.json`

```text
my-vue-app/
├── package.json         # 项目 scripts（dev/build/type-check）与依赖清单
├── index.html           # 单页入口 HTML
├── vite.config.ts       # Vite 插件与开发代理配置
├── tsconfig.json        # TypeScript 配置
└── src/
    ├── main.ts          # createApp(App).use(router).use(pinia).mount('#app')
    ├── App.vue          # 根组件
    ├── components/      # 通用组件（.vue 单文件组件 SFC）
    ├── views/           # 路由页面
    ├── router/          # Vue Router 路由表
    ├── stores/          # Pinia 状态管理
    └── api/             # Axios 请求封装与接口类型
```


> **主流开发工具 / IDE**：推荐使用 **WebStorm** 或 **VS Code（ESLint / Prettier / TypeScript 扩展）**，**勿用系统记事本编写代码**。

### 第 2 课：模板语法、指令与稳定 key`【零基础必修】`
模板用插值、v-bind、v-on、v-if/v-show、v-for、v-model 描述视图，表达式应保持无副作用；v-if 切换节点，v-show 切换显示，v-for 必须用稳定业务 ID 作 key。不要把 v-if 与 v-for 堆在同一节点，不要用下标 key 应对可增删排序列表，否则 DOM/组件实例和输入状态会错位。

**自测与复盘**：实现可增删排序的任务列表，用稳定 id 作 key，说明为什么 index key 会让勾选状态错位。
<details>
<summary>参考要点</summary>
模板表达状态到视图的声明关系；副作用留在脚本，列表身份由业务 id 决定，条件渲染和循环尽量分层。
</details>

### 第 3 课：组件通信：Props、Emits 与 v-model 合同`【零基础必修】`
父组件通过 props 输入数据，子组件不直接修改 props，而是 emit 事件请求父级变更；v-model 是 value/update:modelValue 的语法糖，对应组件要明确 prop、事件与类型。默认值、可选字段和无效输入要用 TS 约束，事件名和载荷稳定；不要用深层可变对象绕过单向数据流。

**自测与复盘**：写一个支持 v-model 的开关组件，验证父级拒绝更新时状态仍由父级决定，并处理 disabled。
<details>
<summary>参考要点</summary>
props 是输入合同，emit 是变更请求；单向数据流让状态来源可追踪，v-model 只是清晰的双向绑定语法糖。
</details>

### 第 4 课：生命周期与资源清理表`【零基础必修】`
常用钩子有 onBeforeMount/onMounted、onBeforeUpdate/onUpdated、onBeforeUnmount/onUnmounted 与 activated/deactivated；请求、定时器、事件监听、ResizeObserver、Worker、图表和 WebSocket 都必须在对应销毁或失活阶段清理。KeepAlive 下 deactivated 不等于卸载，恢复活性时是否重新请求要明确。清理函数要成对可审阅，不能只依赖页面刷新。

**自测与复盘**：列出一个图表页创建的 interval、observer、window listener 与请求，逐项写建立时机、清理钩子和取消方式。
<details>
<summary>参考要点</summary>
生命周期管理的是组件外部资源生命周期；建立与释放必须成对，缓存组件靠 deactivated/activated 处理暂停恢复，不把它当普通卸载。
</details>

### 第 5 课：computed 与 watch：派生值 vs 副作用`【核心必学】`
computed 基于依赖缓存派生值，模板多次读取只重算一次，适合总价、过滤列表和可校验状态；watch 在特定源变化后做存本地、发请求、同步外部系统等副作用。能直接计算的值不要复制成 ref 再 watch 更新；watch 的回调参数、立即执行、深度侦听和清理语义要明确。

**自测与复盘**：把“全选价格由选中项推导”从 watch+ref 改为 computed，并只为实际需要的持久化保留 watch。
<details>
<summary>参考要点</summary>
派生状态用 computed，外部副作用用 watch/watchEffect；复制链路会让状态多源并产生更新竞态。
</details>

### 第 6 课：SFC、TypeScript 与工具链检查`【核心必学】`
单文件组件把 script setup、template、style 封装在同一文件，scoped 只限制样式作用域不提供安全隔离；defineProps/defineEmits/defineExpose 等宏由编译器处理。TypeScript 要在 IDE 与 CI 中跑 vue-tsc，模板表达式和组件 props 也要检查；环境变量、别名和 tsconfig paths 与 Vite 保持一致。

**自测与复盘**：为表单组件写带默认值的 props、类型化 emit、defineExpose，并让 vue-tsc 在模板错误时失败。
<details>
<summary>参考要点</summary>
SFC 是编译单元，类型检查覆盖脚本与模板；宏生成运行合同，样式 scoped 是隔离便利而非安全边界。
</details>

## 阶段二：入门 · ref、reactive 与侦听器（第 7–13 课）

### 第 7 课：ref 的 value 与模板自动解包`【核心必学】`
ref 可包装基本类型、对象、数组和函数，脚本中通过 .value 读写，模板顶层自动解包；在数组、Map、嵌套对象或普通 JS 函数里不会自动解包，需要显式访问。ref 重新赋值 .value 会触发依赖，模板 ref 用于拿 DOM/子组件实例，生命周期未挂载前为空；需要 shallowRef 时要清楚只有顶层替换追踪。

**自测与复盘**：写一个 ref 数组与嵌套对象，预测哪些写操作触发更新，并说明模板 ref 在 onMounted 前后值。
<details>
<summary>参考要点</summary>
ref 的响应式入口是 .value，模板顶层自动解包；容器/对象内部不保证自动解包，DOM ref 要等挂载并用类型标注。
</details>

### 第 8 课：reactive 的陷阱与适用边界`【核心必学】`
reactive 只对对象代理，返回 Proxy；直接解构 basic 字段会丢失追踪，整对象重赋值会断开旧代理链接，原始对象与代理比较也不相等。它适合稳定对象模型与嵌套访问，不适合频繁替换整个值或不确定字段；与 ref 混用时要知道 ref.value 是 reactive 时自动转换。团队可统一优先 ref，少量稳定域对象用 reactive。

**自测与复盘**：复现 const {count}=reactive 后修改不更新的现象，再用 toRefs 或 ref 解决并写出原因。
<details>
<summary>参考要点</summary>
reactive 追踪代理上的深层访问；解构会复制值、整对象替换会换根，必须用 toRefs/storeToRefs 或统一 ref。
</details>

### 第 9 课：Vue 3 Proxy 响应式：track 与 trigger 直觉`【核心必学】`
访问响应式对象属性时进入 get，依赖收集 track 把当前副作用与目标/键关联；赋值进入 set，触发 trigger 通知相关副作用重新执行。effect 调度器会批处理组件渲染与 computed；深层对象按访问惰性代理，集合类型有专门迭代依赖。Proxy 不能拦截对象外部的闭包变量或绕过代理修改原始对象，所以源码直觉要回到实际引用。

**自测与复盘**：画 dependencyMap：target→key→effects，解释读 count、改 count 与替换 reactive 根对象三种情况的差异。
<details>
<summary>参考要点</summary>
读时 track、写时 trigger，依赖按目标属性细化；必须通过代理读写，绕过代理或丢失代理都会断开追踪。
</details>

> 图解占位 `P-204`：Vue 3 Proxy track/trigger 响应式依赖收集与派发更新图。目标文件 `assets/illustrations/typescript-vue3-course/04-vue3-reactivity-proxy-flow.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

### 第 10 课：toRefs、toRef 与 storeToRefs`【核心必学】`
toRefs 把 reactive 对象每个属性转成指向原属性的 ref，保留响应式且可解构；toRef 可基于源属性创建单向链接；storeToRefs 从 Pinia store 提取 state/getter 的 ref，避免直接解构 store 丢失响应式，actions 仍可直接解构调用。使用时要区分“保留链接”与“复制当前值”，并处理解构后原对象生命周期。

**自测与复盘**：从 reactive 表单和 Pinia store 分别解构字段，使用 toRefs/storeToRefs 后验证写入回源对象。
<details>
<summary>参考要点</summary>
toRefs 生成到原属性的链接而非值副本；Pinia 用 storeToRefs 提取状态/getter，action 函数可直接解构。
</details>

### 第 11 课：computed 的缓存、setter 与依赖边界`【核心必学】`
computed getter 只在依赖变化时重新求值，模板/其他响应式计算可复用缓存；可写 computed 通过 get/set 提供受控派生修改，但不要让 setter 藏复杂副作用。computed 的依赖收集是动态的，条件分支未访问的属性不会成为依赖；不要用 async computed，异步派生应建模 loading/data/error 状态。

**自测与复盘**：实现带 setter 的全选 computed，验证部分选择、全选、单项修改三者的派生结果。
<details>
<summary>参考要点</summary>
computed 是只读或受控派生的缓存值；依赖动态收集，异步与外部副作用应拆成显式状态和流程。
</details>

### 第 12 课：watch、watchEffect 与旧异步清理`【核心必学】`
watch 精确指定源，可拿新旧值并控制 immediate/deep；watchEffect 自动收集同步执行中访问的响应式依赖，适合聚合多个源但更容易隐藏依赖。回调中的异步请求要用 onWatcherCleanup 或返回清理/局部 AbortController，取消过期结果；watch 返回停止函数并随组件作用域自动清理，手动创建时仍要管理。

**自测与复盘**：实现搜索词 watch：每次新关键词取消旧请求、处理 250ms 延迟，并证明旧结果不会覆盖新结果。
<details>
<summary>参考要点</summary>
watch 源明确，watchEffect 依赖自动但可读性低；异步回调必须取消旧工作或清理副作用，watcher 在组件销毁时停止。
</details>

### 第 13 课：Composables：可复用状态与生命周期`【核心必学】`
Composable 以 use 命名，把响应式状态、computed、watch 与生命周期封装成函数，返回 refs 或方法；内部创建的监听/定时器和请求通常随所在组件作用域清理。可接受 ref 源、配置对象和 cleanup hooks，但不能在异步回调后偷偷调用生命周期钩子；服务端渲染与单测要考虑共享状态污染，通常每次调用创建实例。

**自测与复盘**：写 useRequestState 返回 data/error/loading/reload 与取消，解释谁负责每次调用独立状态和销毁清理。
<details>
<summary>参考要点</summary>
Composable 是带生命周期的逻辑组合，不是隐藏全局单例；返回稳定接口，副作用随作用域清理，异步后不要假设有当前实例。
</details>

## 阶段三：进阶 · 内置组件、插槽与扩展机制（第 14–20 课）

### 第 14 课：插槽、具名插槽与作用域插槽`【核心必学】`
组件通过默认/具名/作用域插槽暴露组合点，父级决定内容，子级提供布局与作用域数据；作用域插槽适合列表、表格和可定制字段，不应堆几十个布尔 props。插槽内容仍属于父组件逻辑作用域，样式作用域则取决于定义和 :deep 的谨慎使用；事件和状态所有权要写明。

**自测与复盘**：把表格卡片中的标题、空态、操作区与行内容改为插槽，并说明每个插槽的数据所有权。
<details>
<summary>参考要点</summary>
插槽把结构和行为组合点开放给使用方；具名插槽负责区域，作用域插槽传数据，逻辑作用域不随渲染位置自动变成子组件。
</details>

### 第 15 课：provide/inject 与依赖注入边界`【核心必学】`
provide 提供值或符号 key，后代 inject；可 provide ref/computed 以共享变化，或只读能力对象避免后代修改内部状态。默认值防止找不到 provider，symbol/InjectionKey 在 TS 中避免字符串冲突；provider 切换、卸载和 SSR 的跨请求隔离要处理。不要把 provide 当任意全局 store，层级穿透过深时依赖关系会难追踪。

**自测与复盘**：为表单库提供 useFormContext/computed validity，并把 inject 写成类型化 InjectionKey 且设合理默认。
<details>
<summary>参考要点</summary>
provide/inject 服务同一组件树的设计协作，key 应有类型和所有权；共享只读能力优先，跨请求状态不可放模块全局。
</details>

### 第 16 课：异步组件与 defineAsyncComponent`【核心必学】`
defineAsyncComponent 接收加载函数，可配置 loading、error、delay、timeout 与重试；动态 import 把重型组件拆到需要时加载，但加载失败不能永久空白。异步边界和 Suspense 可协作，也可显式管理状态；模块加载、组件 setup 错误和超时要区分，重试要有上限并保留用户上下文。

**自测与复盘**：为图表编辑器做动态加载，覆盖慢加载、超时、重试、用户取消与卸载后不更新状态。
<details>
<summary>参考要点</summary>
异步组件是加载边界，加载函数要有失败/超时/重试策略；用户已离开时取消或忽略结果，错误必须给恢复路径。
</details>

### 第 17 课：KeepAlive：缓存什么、何时失效`【核心必学】`
KeepAlive 缓存组件实例以便快速恢复，include/exclude 可按组件名控制，activated/deactivated 处理进入离开；缓存过多会保留内存、状态和外部订阅，详情页不同 id 需用 key 或显式刷新。离开时暂停计时/轮询、回来时按策略恢复，不能假设 deactivated 就是销毁。缓存列表和最大容量要有产品与性能依据。

**自测与复盘**：设计列表/详情切换缓存：列表滚动保持、详情按 id 刷新、失活暂停轮询、退出销毁监听。
<details>
<summary>参考要点</summary>
KeepAlive 缓存实例而非免费恢复；明确 key、缓存集合和失活副作用，控制内存并区分暂停与销毁。
</details>

### 第 18 课：Teleport：DOM 位置变化与状态不变`【核心必学】`
Teleport 把渲染出的 DOM 传送到 body 等目标，组件逻辑、状态与事件仍留在原组件树，适合 modal、drawer、toast 逃避裁切和层叠上下文；目标存在性、SSR hydration、多个 teleport 顺序与 z-index 栈要管理。按 Esc、焦点锁和滚动锁属于交互层，Teleport 本身不提供这些能力。

**自测与复盘**：实现一个 Teleport 弹层，加入统一层级栈、关闭后焦点归还和 SSR 目标检查。
<details>
<summary>参考要点</summary>
Teleport 只改变 DOM 渲染位置，不改变组件状态/事件归属；弹层交互、目标存在性、层级顺序和焦点管理仍需单独实现。
</details>

### 第 19 课：Suspense：异步边界与加载体验`【核心必学】`
Suspense 等待子树中的异步依赖并展示 fallback，异步 setup 的依赖与可等待资源要真正可追踪；事件触发的请求和普通 onMounted 副作用不适合作为 Suspense 等待条件。fallback 要稳定、可访问且避免布局跳动，多块加载时进度与超时需设计，错误边界/onErrorCaptured 要能接住失败。

**自测与复盘**：为一个异步详情组件设计 Suspense loading、超时错误与重试，比较它与 onMounted 手写 loading 的区别。
<details>
<summary>参考要点</summary>
Suspense 管理子树等待状态，依赖必须被框架感知；事件请求仍走显式状态，fallback/错误/超时与可访问反馈一起设计。
</details>

### 第 20 课：自定义指令、插件与全局能力边界`【核心必学】`
自定义指令适合聚焦、点击外部、权限显隐等 DOM 级复用，但先考虑组件/composable；指令钩子需在 unmounted 清理监听与 observer，参数和修饰符要验证。插件通过 app.use 注入全局服务、组件或指令，必须避免模块全局单例跨请求污染，并提供卸载/测试隔离。全局注册越多，树摇和依赖追踪越差。

**自测与复盘**：实现 v-focus-visible 或 v-click-outside，列出 mounted/updated/unmounted 的资源与测试隔离。
<details>
<summary>参考要点</summary>
指令服务底层 DOM 副作用，组件/composable 优先；插件是应用装配边界，全局能力要少而有类型，副作用和测试隔离明确。
</details>

## 阶段四：深入 · Pinia、Router 与中后台工程（第 21–26 课）

### 第 21 课：Pinia 状态设计：state、getter、action`【核心必学】`
Pinia 的 state 是 source of truth，getter 是派生值，action 封装变更与异步流程；store 应按领域而非页面切分，避免一个巨型 useAppStore。Action 内错误要回滚或明确部分状态，异步写操作需要幂等/重复提交保护；getter 中不执行请求或 DOM 副作用，服务端数据获取与客户端 store 的职责要分清。

**自测与复盘**：把用户、权限、通知、筛选器拆成领域 store，标出哪些状态放 URL、组件本地或全局，并禁止 getter 发请求。
<details>
<summary>参考要点</summary>
Store 只承载跨组件共享的领域状态与动作；本地/URL 状态不盲目全局化，getter 纯派生，action 管流程与错误合同。
</details>

### 第 22 课：Pinia 持久化、重置与跨标签同步`【核心必学】`
持久化插件可订阅 store 写 localStorage/sessionStorage，但 schema 版本、权限切换和敏感数据必须过滤；退出登录要 reset，旧版本数据要迁移或丢弃。跨标签 storage 事件可同步偏好，但业务并发仍需服务端冲突处理。SSR 中每请求创建独立 Pinia 实例，不能共享模块单例；测试也要新建实例隔离。

**自测与复盘**：设计权限 store：按 userId 分 key、版本迁移、退出清空、SSR 每请求新实例，并说明哪些字段不可持久化。
<details>
<summary>参考要点</summary>
持久化不是自动正确：选择字段、版本/迁移、用户隔离、清理与安全比插件开关重要；SSR/测试必须每作用域独立。
</details>

### 第 23 课：Vue Router 路由记录、懒加载与错误态`【核心必学】`
Router 用 createRouter/history 建路由，路由组件可用动态 import 懒加载，meta 保存标题/权限/布局等声明；嵌套路由的父级出口与默认子路由要明确。导航失败、动态 chunk 加载失败与 404 分开处理，滚动行为与重定向要避免循环；URL 参数是外部输入，进入组件后校验并序列化。

**自测与复盘**：设计 /admin 父级布局、默认子路由、懒加载详情与 404/加载失败，说明每层渲染出口。
<details>
<summary>参考要点</summary>
路由记录是 URL 到组件树/元数据的合同；懒加载返回异步边界，失败/404 分开，参数作为不可信输入校验。
</details>

### 第 24 课：Router 守卫、动态路由权限与服务端授权`【核心必学】`
beforeEach 可做登录/权限判断与返回重定向，动态 addRoute 适合权限菜单但在退出/切换账号时必须清理旧动态路由并处理刷新恢复；守卫要可等待且避免死循环，meta 与路由名来自可信映射。前端权限只优化体验，所有 API/敏感动作必须服务端再次授权，不能因为路由隐藏就宣称安全。

**自测与复盘**：实现登录守卫、权限菜单生成、切换账号重置动态路由与 403 页面，并给对应 API 加服务端复验。
<details>
<summary>参考要点</summary>
守卫控制导航，动态路由必须按会话重建/移除；前端 UI 授权不等于后端授权，路由参数和身份都要服务端验证。
</details>

### 第 25 课：表单、校验与 API 请求层`【核心必学】`
表单状态可从本地 reactive/ref 或表单库管理，校验规则同时覆盖同步格式、异步唯一性和服务端错误；提交要防重复、保留用户输入并给字段级错误。API 层集中 baseURL、鉴权、超时、取消、错误归一化与响应 schema 校验，不能用 Axios 拦截器吞错或把 token 放日志；请求版本与缓存失效由业务定义。

**自测与复盘**：为订单表单设计校验时机、提交取消、401 跳转、字段错误回填与成功后缓存刷新，说明哪些错误可重试。
<details>
<summary>参考要点</summary>
表单与 API 层都保护用户输入与可恢复性；同步/异步/服务端错误分别归属，提交有幂等/取消，错误归一化后保留字段上下文。
</details>

### 第 26 课：Vite + Element Plus / Naive UI 中后台实战`【核心必学】`
组件库提供表格、表单、弹层与主题，但业务仍需组件封装、schema 配置、可访问状态与 CSS Token 对齐；按需导入和图标 tree shaking 控制体积，主题覆盖优先 CSS 变量/设计 Token 而非深层选择器。表格分页/排序/选择状态要同步 URL 或 store，弹窗关闭清理表单，错误/空态/加载态统一。

**自测与复盘**：搭一个用户管理页：筛选写 URL、表格分页、编辑抽屉、删除确认、toast 与空/错误态，并说明组件库哪些行为仍需自测。
<details>
<summary>参考要点</summary>
组件库是皮肤与基础行为，业务合同（查询、错误、权限、恢复）仍归应用；主题走 Token，按需导入，URL/状态与生命周期一致。
</details>

## 阶段五：精通 · 性能、测试、部署与毕业项目（第 27–32 课）

### 第 27 课：Vue 组件更新与渲染范围诊断`【核心必学】`
响应式变化触发依赖它的组件更新，大组件模板、宽范围 props、Context/provide 大对象和列表大量节点会扩大工作；先看 Vue DevTools/Performance 确认触发来源，再拆小组件、稳定 props、使用 computed/isolated state。v-once、v-memo 与手工缓存只在重复昂贵且依赖稳定时使用，不可替代清晰数据流。

**自测与复盘**：用一个搜索输入触发页面多个区域更新，定位无关组件依赖并用状态拆分/computed 收窄，记录更新次数。
<details>
<summary>参考要点</summary>
更新范围由依赖访问决定；先拆状态和缩小渲染，再讨论缓存。测量实际提交、DOM 与长任务，不以“加了 memo”作为结论。
</details>

### 第 28 课：shallowRef、shallowReactive 与 v-memo 的取舍`【核心必学】`
shallowRef 只追踪 .value 顶层替换，适合大型不可变对象或手动 triggerRef 的第三方实例；shallowReactive 只代理顶层属性。v-memo 按依赖数组缓存子树，模板复杂时应确保每个实际依赖都在数组里。它们会绕过深层响应式，调试难度上升，必须写清更新协议和失效点，不可用性能名义制造看不到的状态。

**自测与复盘**：为一个大数据表选择 shallowRef + 显式版本替换或 v-memo，说明何时必须 triggerRef、何时应退回普通 ref。
<details>
<summary>参考要点</summary>
浅响应式是性能与手工失效的交换合同；只在对象大、不可变或外部实例边界使用，依赖遗漏会造成静默不更新，需要测试。
</details>

### 第 29 课：请求取消、缓存与并发竞态治理`【核心必学】`
页面切换、路由参数变化、搜索输入和刷新按钮都可能让请求并发；AbortController 或 API 层取消旧请求，请求序号/路由 key 防旧结果写回。缓存要规范 key、失效、共享去重和 stale 策略，列表筛选可序列化到 URL；不要把敏感用户数据放全局永久缓存，服务端权限变化要能失效。

**自测与复盘**：实现列表筛选与详情请求：切换时取消、同 key 去重、返回列表保留筛选、退出登录清缓存并避免旧响应覆盖。
<details>
<summary>参考要点</summary>
请求是带生命周期的异步资源；取消不保证服务端停止但可阻止无意义写回，缓存键包含用户与筛选条件并有失效/清理。
</details>

### 第 30 课：Composable 与组件测试：Vitest + Vue Test Utils`【核心必学】`
纯 composable 可用响应式 effectScope/挂载宿主测试，组件测试用 Vue Test Utils 挂载真实事件与插槽，按角色/标签找控件，Mock 网络边界（MSW/fetch）而非到处替换子组件。测试 computed/watch 清理、路由、store 重置、异步错误和 unmount；fake timers 与 flushPromises 要配合，避免测试通过却留下定时器。

**自测与复盘**：为 useDebouncedSearch 和删除确认组件写测试：假时钟、取消、键盘关闭、错误回滚与卸载清理。
<details>
<summary>参考要点</summary>
Composable 测响应式与清理，组件测用户交互和插槽合同；只替外部网络/时间，确保每个测试新建 Pinia/Router 并卸载清副作用。
</details>

### 第 31 课：构建、环境变量与部署回滚`【核心必学】`
Vite 生产构建要检查 chunk、资源指纹、base 路径、公共环境变量和 SourceMap 策略；API 地址与功能开关从运行时配置或受控构建注入，秘密只在服务端。部署 Nginx/静态托管需 history fallback、gzip/brotli、缓存头和正确 MIME，发布先上传带 hash 资源再切 HTML；回滚不只是切文件，还要协调旧 chunk 与缓存版本。

**自测与复盘**：写发布流程：类型/测试/构建、资源上传、HTML 原子切换、健康检查、监控、回滚旧入口及旧资源保留周期。
<details>
<summary>参考要点</summary>
生产发布是资产和入口协调；带 hash 资源先存在，入口后切换并可回滚，环境公开配置不含秘密，历史 fallback 与缓存头正确。
</details>

### 第 32 课：毕业实战：权限管理后台与知识卡片工作台`【核心必学】`
综合项目包含登录/会话、服务端权限、动态路由、表格筛选与分页、表单/抽屉、详情缓存、知识卡片编辑与离线草稿。先用领域 store/路由/API 合同拆分，再实现加载/空/错/无权限与重复提交；列表筛选写 URL，详情请求可取消，草稿按用户隔离并处理冲突。测试覆盖权限切换、网络失败、表单恢复、核心用户流与卸载清理，产物和运行时监控验证上线。

**自测与复盘**：提交项目结构、路由/store/API 数据流、三组核心测试、性能记录、部署回滚与权限安全声明；逐项说明服务端授权在哪。
<details>
<summary>参考要点</summary>
毕业标准是可解释、可恢复、可测试、可部署：状态有来源、路由/权限服务端兜底、请求可取消/失效、错误可恢复、构建与回滚有证据。
</details>

## 阶段六：网络通信专项 · AJAX、Fetch 与 Axios 实战（第 33–36 课）

### 第 33 课：AJAX、XMLHttpRequest、Fetch 与 Axios 全景对照`【零基础必修】`
AJAX 不是具体框架，而是指 **AJAX（Asynchronous JavaScript and XML）指的是“页面不整页刷新，后台异步向服务器要数据并局部更新界面”的编程模式**；今天几乎所有 Vue 页面都在用 AJAX 思想，只是传输格式早就从 XML 换成了 **JSON**，发请求的工具也从老式 `XMLHttpRequest（XHR）` 演进到 **`fetch`** 与 **`Axios`**：

| 对比项 | `XMLHttpRequest`（传统 AJAX） | 原生 `fetch` | `Axios`（Vue 3 企业主力） |
| --- | :---: | :---: | :---: |
| 语法体验 | 回调嵌套繁琐 | Promise / `async-await` | Promise / `async-await` |
| HTTP 404/500 自动进 `catch`？ | 否（需判 `status`） | **否！（只因断网 reject）** | **是！（自动 reject）** |
| 自动 JSON 解析 | 否 | 需多写一步 `await res.json()` | **是！（直接 `res.data`）** |
| 请求/响应拦截器 | 无（需手包） | 无（需手包） | **原生自带！** |
| 上传进度条 `onUploadProgress` | 支持 | 较麻烦 | **开箱即用！** |
| 体积 | 浏览器内置 `0 KB` | 浏览器内置 `0 KB` | 需安装 `axios` |

**最小对照示例（Vue 3 `<script setup lang="ts">`）**：
```ts
// 1. 原生 fetch：务必手动检查 res.ok！
const res = await fetch('/api/users?page=1')
if (!res.ok) throw new Error(`HTTP ${res.status}`)
const data = await res.json()

// 2. Axios：4xx/5xx 自动抛错，自动解析 JSON
import axios from 'axios'
const { data: users } = await axios.get('/api/users', { params: { page: 1 } })
```

**自测与复盘**：为什么用 `fetch` 调一个返回 `500` 的接口时，`try / catch` 却常常抓不到错误？
<details>
<summary>参考要点</summary>
因为 `fetch` 只在网络故障或请求被阻止/取消时才 reject；HTTP 4xx/5xx 依然会 resolve 并把 `res.ok` 设为 `false`，必须在代码里显式判断 `if (!res.ok) throw ...`。
</details>

### 第 34 课：Axios 强类型封装、拦截器与 401 Token 无感刷新`【核心必学】`
中大型 Vue 3 项目绝不在 50 个 `.vue` 组件里到处散写 `axios.get('http://...')`；必须集中封装一个 **`src/utils/request.ts`**：统一 `baseURL`、超时、自动带 `Authorization` Token、错误归一化，并用队列锁解决 **多个并发请求同时 401 时的 Token 无感刷新**（绝不出现死循环狂刷刷新接口）。

```ts
// src/utils/request.ts（核心骨架）
import axios, { type AxiosError, type InternalAxiosRequestConfig } from 'axios'

export interface ApiResponse<T> {
  code: number
  message: string
  data: T
}

export const http = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  timeout: 10000,
})

http.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const token = sessionStorage.getItem('access_token') // 按项目安全策略存取，禁打印日志
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

let refreshing: Promise<string> | null = null
http.interceptors.response.use(
  (resp) => resp.data,
  async (err: AxiosError<{ message?: string }>) => {
    const cfg = err.config as (InternalAxiosRequestConfig & { _retry?: boolean }) | undefined
    if (err.response?.status === 401 && cfg && !cfg._retry) {
      cfg._retry = true
      try {
        // 共享同一个 refreshing Promise：10 个并发 401 只发 1 次刷新请求！
        if (!refreshing) {
          refreshing = axios
            .post<ApiResponse<{ token: string }>>('/api/auth/refresh', {}, { withCredentials: true })
            .then((r) => r.data.data.token)
            .finally(() => { refreshing = null })
        }
        const newToken = await refreshing
        sessionStorage.setItem('access_token', newToken)
        cfg.headers.Authorization = `Bearer ${newToken}`
        return http(cfg)
      } catch (refreshErr) {
        sessionStorage.removeItem('access_token')
        // 跳转到登录页并清理敏感会话状态
        return Promise.reject(refreshErr)
      }
    }
    return Promise.reject(new Error(err.response?.data?.message || err.message || '网络请求失败'))
  }
)
```

**安全红线**：`refresh` 接口务必通过 `_retry` 标志防死循环；绝不在 `console.log` 或报错监控里打印 `Authorization` 头与用户密码。

**自测与复盘**：页面刚打开时同时发出 5 个接口且恰好 Token 过期全返 401，上述 `refreshing` 单例锁如何避免连续发出 5 次刷新请求？
<details>
<summary>参考要点</summary>
首个 401 创建 `refreshing` Promise 发起唯一一次刷新，后续并发 401 复用同一个 `refreshing` 等待新 Token 返回，拿到后各自更新请求头并重发原请求，完成后在 `finally` 清空锁。
</details>

### 第 35 课：跨域（CORS）真相、Vite `server.proxy` 与生产 Nginx 代理`【核心必学】`
本地 `http://localhost:5173` 请求 `http://localhost:8080` 报 **`blocked by CORS policy`**，原因是**浏览器同源策略（协议 + 域名 + 端口任意一个不同就算跨域）**。注意：这是浏览器为了保护用户安全的限制，服务器其实可能已经收到请求并返回数据了。

**开发与生产两套正规解法**：
1. **本地开发（Vite 代理，仅开发期有效）**：
```ts
// vite.config.ts
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8080',
        changeOrigin: true,
        // 若后端接口没有 /api 前缀再开启 rewrite：
        // rewrite: (path) => path.replace(/^\/api/, ''),
      },
    },
  },
})
```
2. **线上生产（二选一）**：
   - **同源反代（最推荐）**：用 **Nginx** 把 `/` 指向前端静态包、把 `/api/` 转发给后端服务，前后端同源彻底绕开跨域。
   - **后端配置精确 CORS 白名单**：指定允许的源域名（如 `https://app.example.com`），携带 Cookie 时**绝不能把 `Access-Control-Allow-Origin` 写成 `*`**。

**自测与复盘**：为什么“本地 Vite 配好了 `server.proxy` 一切正常，打包 `dist/` 部署到服务器后却突然又跨域 404 了”？
<details>
<summary>参考要点</summary>
`vite.config.ts` 的 `server.proxy` 只在本地 `vite dev` 开发服务器生效，不会打包进静态 `dist/` 产物；生产环境必须由 Nginx/网关反向代理 `/api` 或由后端正确配置 CORS 白名单。
</details>

### 第 36 课：文件上传（`FormData` + 进度条）、Blob 下载与 `AbortController` 取消竞态`【核心必学】`
最后补齐 Vue 3 业务里最常写的三个高频异步动作：

```ts
import { http } from '@/utils/request'

// 1. 带进度条的文件上传（勿手动写错 Content-Type boundary，交由浏览器自动生成！）
export function uploadAvatar(file: File, onPercent: (pct: number) => void) {
  const fd = new FormData()
  fd.append('file', file)
  return http.post('/upload', fd, {
    onUploadProgress: (e) => {
      if (e.total) onPercent(Math.round((e.loaded * 100) / e.total))
    },
  })
}

// 2. 下载导出 Excel/PDF 二进制流（用完务必 revokeObjectURL 释放内存！）
export async function downloadReport(id: string) {
  const blob = await http.get<Blob>(`/reports/${id}/export`, { responseType: 'blob' }) as unknown as Blob
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `report-${id}.xlsx`
  a.click()
  URL.revokeObjectURL(url)
}

// 3. 搜索框防竞态：配合 Vue watch(keyword, (_, __, onCleanup) => ...) 取消旧请求
export function searchItems(q: string, signal: AbortSignal) {
  return http.get('/search', { params: { q }, signal })
}
```

**常见避坑**：`watch` 监听搜索词时，在 `onCleanup(() => controller.abort())` 里取消上一轮请求——就算先发的慢请求晚回来，也绝不会覆盖掉最新关键词的结果！（`catch` 里记得忽略 `axios.isCancel(err)` / `CanceledError` 别弹“请求失败”报错提示！）

**自测与复盘**：为什么用 `FormData` 上传文件时不要强行手写 `headers: { 'Content-Type': 'multipart/form-data' }`（缺失 boundary）？
<details>
<summary>参考要点</summary>
`multipart/form-data` 必须附带由浏览器动态生成的 `boundary=...` 分隔符；强行覆盖请求头会丢失 boundary，导致后端无法正确解析上传文件字段。
</details>

### 附录 A：Vue 3 响应式与生命周期速查

| 场景 | 优先选择 | 核心边界 | 清理/验证 |
| --- | --- | --- | --- |
| 基本值/数组/不确定 | ref | 脚本 .value，模板顶层自动解包 | 重新赋值、watch/update 记录 |
| 稳定对象模型 | reactive | 不解构、不整对象重赋值 | toRefs/storeToRefs |
| 派生值 | computed | 纯计算、可缓存 | 依赖变化与只读/受控 setter |
| 外部副作用 | watch/watchEffect | 明确源或动态依赖 | 取消请求、停止 watcher |
| 复用逻辑 | composable | 每次调用独立状态 | effect scope、卸载清理 |
| 全局领域状态 | Pinia | state/getter/action 分层 | reset、持久化版本、SSR 隔离 |
| 跨层级能力 | provide/inject | 同树、类型 key | provider 生命周期、只读能力 |
| 缓存页面 | KeepAlive | 缓存实例，不是销毁 | activated/deactivated 暂停恢复 |
| DOM 弹层 | Teleport | 只移动渲染位置 | 焦点、层级、关闭归还 |
| 异步等待 | Suspense | 只能感知可等待依赖 | fallback、错误、超时 |

### 附录 B：12 道折叠自测

<details>
<summary>1. 为什么 reactive 解构会丢响应式？</summary>
基本值被复制到普通变量，断开代理读写；用 toRefs/storeToRefs 或 ref。
</details>
<details>
<summary>2. reactive 整对象重赋值有什么问题？</summary>
新对象替换旧根，旧代理链接和依赖关系断开；改 .value(ref) 或显式更新字段。
</details>
<details>
<summary>3. ref 在数组里会自动解包吗？</summary>
不会，需明确访问 .value；模板顶层和 reactive 对象中的部分情况才有自动解包规则。
</details>
<details>
<summary>4. computed 能发请求吗？</summary>
不应；它应纯派生、可缓存，异步请求和失败状态属于显式副作用流程。
</details>
<details>
<summary>5. watchEffect 与 watch 怎么选？</summary>
源明确、需要新旧值时 watch；依赖同步自动收集且逻辑简单时 watchEffect，复杂异步仍要显式清理。
</details>
<details>
<summary>6. KeepAlive 离开页面会触发 unmounted 吗？</summary>
通常不会，触发 deactivated；彻底销毁才 unmounted。
</details>
<details>
<summary>7. Teleport 后事件和状态归谁？</summary>
仍归原组件树，Teleport 只改变 DOM 渲染位置；焦点/关闭栈另行实现。
</details>
<details>
<summary>8. Suspense 会等待所有事件请求吗？</summary>
不会；只等待框架能感知的异步依赖，事件触发的普通请求需显式 loading/error。
</details>
<details>
<summary>9. Pinia getter 为什么不能有副作用？</summary>
getter 是派生读取，副作用会破坏可预测/缓存/测试；写和 I/O 放 action。
</details>
<details>
<summary>10. 动态路由权限为什么不是安全边界？</summary>
前端可被篡改，所有 API 和动作仍须服务端按会话身份授权。
</details>
<details>
<summary>11. shallowRef 什么时候值得？</summary>
大型不可变数据、第三方实例或手工替换边界；需要清晰失效/trigger 合同与测试。
</details>
<details>
<summary>12. 组件卸载为什么要取消请求？</summary>
防旧结果写进已销毁/新页面状态、泄漏订阅与无意义工作；请求序号/AbortController 都要可用。
</details>

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. 状态先分本地、URL、领域 store 与服务端缓存，再决定放哪；所有状态都塞 Pinia 会把页面生命周期变成全局垃圾场。
2. 解构 reactive 前停一下：需要链接就 toRefs/storeToRefs；能 computed 的值不要 watch 回写，能取消的请求不要只靠 loading 布尔值。
3. 权限先画服务端授权与 UId 体验两列：Route meta、菜单、按钮和 store 都只是前端呈现，API/云函数/数据库才是边界。

### 二、新人最常「交学费」常见问题与排查顺序
常见问题：reactive 解构后界面不更新；watch 搜索旧响应覆盖新输入；KeepAlive 详情保留上一个 id；退出登录动态路由没移除；组件卸载图表/定时器仍在跑；把 token 放 localStorage 且日志打印。排查顺序：① 用 Vue DevTools 看状态来源与组件更新；② 查 Proxy/引用、watching 源、路由 key 与生命周期；③ 查 Network 取消/缓存和权限响应；④ 修资源清理与错误态；⑤ 用 vue-tsc/测试/真实用户路径验证。

### 三、随身工具箱与老手组合口诀
工具：Vue DevTools、vue-tsc、Vite Analyzer、Pinia/Router 调试、Vitest + Vue Test Utils、浏览器 Performance/Network。口诀：状态有来源，派生不复制；副作用有清理，请求有版本；缓存看字段，权限问服务端。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`DOM`** | Document Object Model | 浏览器把网页 HTML 变成的节点树，JS 靠改它更新页面 |
| **`SSR`** | Server-Side Rendering | 服务端渲染：服务器先拼好 HTML 再下发，首屏快利 SEO |
| **`CORS`** | Cross-Origin Resource Sharing | 浏览器同源安全放行规则，前后端不同域名常报它 |
| **`XML`** | eXtensible Markup Language | 尖括号成对标签的结构化数据格式（Android 布局常用） |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
| **`HTTP`** | HyperText Transfer Protocol | 网页明文传输协议，浏览器和服务器沟通的基础规则 |
| **`WebSocket`** | WebSocket | 一次握手后双方随时互相发消息的双向长连接 |
| **`CDN`** | Content Delivery Network | 内容分发网络：把静态资源缓存到离用户最近的节点加速 |
| **`URL`** | Uniform Resource Locator | 统一资源定位符，就是浏览器地址栏里完整的网址 |
| **`Nginx`** | Nginx | 高性能网页服务器与反向代理网关 |


### 精通级毕业验收项目与交付标准（Vue 3 响应式、组件、AJAX/Axios 与工程化求职实战（36 课 + 2 附录））

- **综合实战任务**：独立交付一个包含表单校验、加载/空/报错态与移动端适配的小型静态/前端页面。核心检验术语：`API`、`DOM`、`SSR`、`CORS`。
- **安全与边界红线**：上线前校验资源相对路径大小写与第三方脚本依赖。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 浏览器零控制台报错，桌面与手机均无横向溢出，键盘可基本操作 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 只画了“有数据”的理想图，一断网或输入空值就白屏 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
