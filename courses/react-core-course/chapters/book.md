# React 19 核心编程零基础到精通（26 课 + 2 附录）

> **零基础定位**：专为想把 React 基本功彻底扎牢的同学打造（先学本课，再进阶 [React 19 + Next.js + ECharts 全栈课](../react-nextjs-echarts-course/React19_Nextjs与ECharts全栈教程.html)）。  
> **官方权威入口**：[React 19 官方文档（react.dev）](https://react.dev/) · [React 19 中文文档](https://zh-hans.react.dev/) · [Vite 官网](https://vite.dev/)（版本易变项以官方文档为准）。

## 阶段一：从零看懂 React 思维与 JSX（第 1–6 课）

### 第 1 课 为什么用 React？—— `UI = f(state)` 声明式心智 `【零基础必修】`
- **大白话类比**：写原生 DOM（`getElementById` + 手动改文字/添 class/删节点）就像盖完房子后每次换家具都亲自敲墙补漆，页面一复杂状态到处对不上；React 则是给你一张“数据驱动的蓝图”——**`UI = f(state)`**，你只需声明“当数据长这样时页面应该长啥样”，数据一变 React 自动对比差异并高效更新真实 DOM！
- **核心心智转变**：不再思考“点完按钮要把哪 5 个 DOM 节点藏起来、改哪个红点数字”，而是思考“界面由哪几个最小核心状态（State）决定，点完按钮怎么更新 State”。
- **常见避坑**：刚从 jQuery/原生 JS 转 React 的同学，最容易手痒混写 `document.querySelector(...).innerText = ...` 去偷偷改 React 管理的 DOM——那样会让真实 DOM 与 React 虚拟树彻底脱节，引发诡异错乱。

#### React 渲染原理速览：虚拟 DOM、Fiber 与受控组件

- **虚拟 DOM（Virtual DOM）**：React 用轻量 JS 对象树描述界面，状态变化时先对比新旧树（Diff），只把真实变化提交给浏览器 DOM，减少重排重绘。
- **Fiber 架构**：React 16+ 的增量调和引擎，将大任务拆成可中断的工作单元，让高优先级交互（输入、点击）不被大列表渲染阻塞。
- **受控组件（Controlled Component）**：表单值（如 `<input value={text} onChange={e => setText(e.target.value)} />`）完全由 React `state` 驱动，是表单校验与状态同步的标准写法。


> **主流开发工具 / IDE**：推荐使用 **WebStorm** 或 **VS Code（ESLint / Prettier / TypeScript 扩展）**，**勿用系统记事本编写代码**。

### 第 2 课 环境准备：用 Vite 10 秒创建 React 19 + TS 工程 `【零基础必修】`
- **大白话类比**：以前用老旧 `create-react-app` 起步就像开老式蒸汽火车，启动等半分钟、改一行代码热更新卡半天；现代官方推荐的 **Vite** 则是磁悬浮，基于原生 ES Module 秒级冷启动，敲完代码毫秒级热更新。
- **核心脚手架命令**：
```bash
# 确保 Node.js LTS（v20/v22+）已安装（Win / macOS / Linux 通用）
npm create vite@latest my-react-app -- --template react-ts
cd my-react-app
npm install
npm run dev
```
  - 重点认识 `src/main.tsx`（挂载入口与 `<StrictMode>`）和 `src/App.tsx`（根组件）。
- **常见避坑**：**不要再使用已停止维护的 `create-react-app`。** 同样不要把项目建在带中文或特殊空格的深层目录里；项目一启动就用 TypeScript（`react-ts`），编译期就能帮你提前挡掉一半拼写和空值低级错。

#### 标准 Vite + React 工程目录结构与 `package.json`

```text
my-react-app/
├── package.json         # 项目名称、scripts（dev/build）、dependencies 与 devDependencies
├── index.html           # 单页唯一 HTML 入口，含 <div id="root"></div>
├── vite.config.ts       # Vite 构建、代理与插件配置
├── tsconfig.json        # TypeScript 编译选项
└── src/
    ├── main.tsx         # 挂载根组件 createRoot(document.getElementById('root')!)
    ├── App.tsx          # 根组件
    ├── components/      # 通用 UI 组件
    ├── pages/           # 路由页面
    └── hooks/           # 自定义 Hook
```

### 第 3 课 JSX 语法本质：它不是 HTML 字符串 `【零基础必修】`
- **本质**：JSX 是语法糖——构建工具在编译期会把 `<Button type="primary">提交</Button>` 翻译成普通的 `jsx(Button, { type: "primary", children: "提交" })` 函数调用，返回一张极轻的 JS 描述对象（React Element）。
- **核心 4 条语法铁律**：
  1. 避开 JS 保留字：`class` 改写 `className`，`<label for>` 改写 `htmlFor`，内联样式传对象 `style={{ fontSize: 16 }}`。
  2. `{表达式}` 内只能写有返回值的表达式（三元、变量、`map`），不能直接写 `if / for` 语句。
  3. 组件返回必须只有**唯一根节点**（不想多套无用 `<div>` 就用空标签 Fragment `<>...</>`）。
  4. **安全红线**：React 默认自动转义 `{userInput}` 防 XSS；除非先经 **DOMPurify** 严格白名单净化，**严禁滥用 `dangerouslySetInnerHTML`**。
- **常见避坑**：所有自定义组件名必须**首字母大写**（如 `<UserCard />`）；写成小写 `<userCard />` 会被 React 当成原生 HTML 标签处理导致完全不渲染。

### 第 4 课 函数组件与 Props（只读！绝不在子组件直接改 Props） `【零基础必修】`
- **大白话类比**：函数组件就像一台干净的榨汁机——**Props** 是你投进去的水果原料，组件只负责榨出对应果汁（UI），**绝不能偷偷篡改外部水果篮里的原料**！如果子组件想改父组件的数据，必须按父组件递下来的“遥控器回调函数”（如 `onDelete(id)`）向上汇报，由父组件自己更新。
- **核心代码范式**：
```tsx
interface BadgeProps { label: string; onClose: () => void; }
export function TagBadge({ label, onClose }: BadgeProps) {
  return <span>{label} <button type="button" onClick={onClose}>×</button></span>;
}
```
- **常见避坑**：React 是严格的**单向数据流（数据向下传、事件向上冒）**！避免在子组件里写 `props.user.name = '新名'` 直接修改传入的对象，否则谁改了数据根本查不到源头，还会破坏 React 变更检测。

### 第 5 课 条件渲染与列表渲染：`key` 的生死铁律 `【核心必学】`
- **大白话类比**：给列表每一项发 **`key`**，就像给全班同学发独一无二的身份证号。如果拿“座位排号（数组下标 `index`）”当身份证，一旦第一排同学请假离开，后面所有人往前挪一格，React 就会张冠李戴把原来第 1 个人的输入框草稿硬塞到第 2 个人头上！
- **核心正确写法**：
  - 条件渲染首选三元 `isReady ? <Panel /> : <Empty />`；用短路与 `&&` 时**左侧必须明确转为布尔值**（`count > 0 && <Badge count={count} />`），绝不写 `count && <Badge />`（当 `count === 0` 时页面会尴尬印出数字 `0`）。
  - 列表渲染 `items.map(item => <Row key={item.id} item={item} />)`，**`key` 必须是稳定、唯一的业务 ID**。
- **常见避坑**：更不能写 `key={Math.random()}` 或 `key={crypto.randomUUID()}` 在渲染期现算！那会导致每次父组件重渲染时所有子组件都被强制销毁重建，输入框每敲一个字就失去焦点。

### 第 6 课 组件组合（`children`）优于过度抽象 `【核心必学】`
- **大白话类比**：新手封组件爱搞“万能配置大锅菜”——写一个 `<Modal title subtitle showIcon iconType footerButtons align ... />` 塞 30 个 props，越改越臃肿；高手写组件像拼乐高积木，只做好干净外壳 `<Card><Header /><Body /></Card>`，把变化万千的内部内容通过 **`children`** 或具名插槽 prop 传进去。
- **核心性能红利**：不仅代码极度解耦，而且当外壳组件自身的局部 state 变化重渲染时，由父级传进来的 `children` 引用没变，React 会**天然跳过整棵 `children` 子树的无谓重渲染**。
- **常见避坑**：别在项目刚写两个页面时就急着抽出过度通用的“超级万能组件”！等同样结构在不同地方真实重复出现 3 次以上，看清哪些不变、哪些多变后，再用 `children` 组合自然提炼。

## 阶段二：State、事件与表单实战（第 7–12 课）

### 第 7 课 `useState` 原理与批量更新（Snapshot 快照模型） `【核心必学】`
- **大白话类比**：每一次组件渲染看到的 `state`，就像手机刚拍下的一张**不可变定格照片（Snapshot）**！你在点击事件里连续喊三次 `setCount(count + 1)`，手里拿的都是同一张 `count = 0` 的照片，喊三遍都是“改成 `0 + 1`”，结果最终只加了 1！
- **核心函数式更新与批量提交**：
```tsx
// ❌ 连续 3 次都基于旧快照 count=0 -> 最终只变成 1
setCount(count + 1); setCount(count + 1); setCount(count + 1);

// ✅ 函数式更新队列：每次基于最新前值累加 -> 正确变成 3
setCount((c) => c + 1); setCount((c) => c + 1); setCount((c) => c + 1);
```
  - React 18/19 会自动把同一事件、定时器或异步回调里的多次 `setState` **批量合并为一次重渲染**（Automatic Batching）。
- **常见避坑**：调用 `setCount(5)` 后紧接着下一行 `console.log(count)` 打印出来的依然是旧值，这不是 Bug，正是快照模型的体现！若初始化 `useState` 很耗时（如读 `localStorage`），记得传惰性初始化函数 `useState(() => JSON.parse(...))`，别直接写 `useState(JSON.parse(...))` 导致每次渲染都重复解析。

### 第 8 课 不可变更新（Immutability）：改对象与数组绝不原地 mutate `【核心必学】`
- **大白话类比**：React 判断数据变没变，用的不是“拿放大镜逐个字比对”，而是极快的 `Object.is` **看门牌号（内存引用地址）**！如果你直接 `list.push(newItem)` 原地往旧数组里塞东西，门牌号纹丝不动，React 扫一眼觉得“没变嘛”，直接拒绝刷新页面！
- **核心不可变操作速查**：
  - 改对象：`setUser(u => ({ ...u, name: "新名" }))`；
  - 数组增：`setList(prev => [...prev, item])`；
  - 数组删：`setList(prev => prev.filter(x => x.id !== id))`；
  - 数组改：`setList(prev => prev.map(x => x.id === id ? { ...x, done: !x.done } : x))`；
  - 数组排序：先拷贝再排 `[...list].sort(...)`（或现代原生不改原数组的 `list.toSorted(...)`）。
- **常见避坑**：`sort()`、`reverse()`、`splice()` 都会悄悄原地修改原数组！如果深层嵌套对象超过 3 层，手写一堆展开运算符容易漏，直接引入轻量库 `use-immer`（`draft.a.b.c = 1`）写起来既像可变又保证底层严格不可变。

### 第 9 课 事件处理、阻止默认行为与受控/非受控表单 `【核心必学】`
- **大白话类比**：**受控表单**像副驾驶手里握着同步方向盘（React state 是唯一数据源，`value={val} onChange={...}` 实时掌控每个按键，适合即时校验和联动）；**非受控表单**像放手让 DOM 自己管输入，提交时再一次性用 `new FormData(e.currentTarget)` 拿走所有值，零多余重渲染。
- **核心表单规范**：
  - 用 `<form onSubmit={handleSubmit}>` 包裹输入区，首行必写 `e.preventDefault()` 阻止浏览器整页刷新，且顺手白捡“按回车自动提交”和无障碍键盘支持！
  - 复杂企业级多字段表单首选 **React Hook Form + Zod**，兼顾极佳输入性能与强类型 Schema 校验。
- **常见避坑**：绝对不要把 `<button onClick={handleDelete(id)}>` 写成直接加括号调用（那会在渲染瞬间立刻触发删除），必须传函数引用 `onClick={() => handleDelete(id)}`；同时表单内普通非提交按钮记得标 `type="button"`，防误触提交。

### 第 10 课 状态提升（Lifting State Up）与“单一数据源” `【核心必学】`
- **大白话类比**：客厅和卧室的两个人要同步看同一本账本，最愚蠢的办法是每人抄一份副本，改完再发微信互相通知对方抄写（极易不同步）；最聪明的办法是把账本统一放在客厅茶几上（**提升到最近公共父组件**），谁看都看同一份，谁改都改这一份。
- **核心设计原则**：
  - **Single Source of Truth（单一数据源）**：凡是能通过已有 state 计算出来的派生值（如筛选后的列表 `visibleTasks`、购物车总价 `totalPrice`、未完成数量 `remaining`），**一律在渲染期直接用普通 `const` 算出来**，绝不另建一个 `useState` 去同步拷贝。
- **常见避坑**：如果把全站状态直接一路提升到最顶层 `<App />`，会导致任何小输入触发整站重渲染——只提升到**“刚好需要共享的最近共同父节点”**即可，别提太高！

### 第 11 课 互动速查：React 19 常见场景该用哪个 Hook？ `【核心必学】`
- **大白话类比**：React 19 的 Hook 工具箱越来越丰富，新人最容易拿着锤子看啥都像钉子（比如不管啥需求全塞进 `useState + useEffect`）。按场景选对趁手工具，代码量直接砍半、Bug 率直线下降。
- **动手提示**：在下方互动实验室里选择你遇到的真实业务场景（派生计算、DOM 句柄、表单提交、乐观点赞、远端数据等），即刻定位最恰当的 React 19 Hook 与渲染行为对比。
<!-- WIDGET:react_hooks_render_lab -->
- **常见避坑**：不要所有异步请求都默认手敲 `useState(loading) + useState(data) + useEffect(fetch)`——简单表单提交看 React 19 `useActionState`，远端列表查询缓存直接上 TanStack Query，省掉无数竞态与缓存 Bug。

### 第 12 课 阶段实战：完整 CRUD 待办清单（增删改查 + 筛选 + `localStorage`） `【核心必学】`
- **大白话类比**：学完前两阶段所有基石概念，不做一个五脏俱全的待办清单就像学开车只摸方向盘不上路。这个小项目虽只有 80 行代码，却精准覆盖了列表 Key、不可变更新、受控表单、派生计算与本地持久化五大真功夫。
- **核心验收标准**（可对照附录 C 可运行完整源码自检）：
  1. 新增任务生成稳定唯一 ID（`crypto.randomUUID()`），支持回车提交与空白校验。
  2. 切换完成、编辑与删除均严格使用**函数式 + 不可变更新**。
  3. “全部 / 未完成 / 已完成”筛选与剩余计数全部在**渲染期直接派生**，零多余 `filteredList` state。
  4. 惰性初始化读取 `localStorage`，变更时安全持久化并处理空列表优雅占位。
- **常见避坑**：从 `localStorage` 反序列化数据时务必套一层 `try / catch` 并校验是合法数组，否则一旦本地缓存损坏成非法 JSON，整个页面打开就会直接白屏崩溃。

## 阶段三：Hooks 深入与 React 19 现代写法（第 13–19 课）

### 第 13 课 `useEffect` 的真正定位：只做外部系统同步。 `【核心必学】`
- **大白话类比**：`useEffect` 不是“组件生命周期万能垃圾桶”，它是**连接 React 世界与外部非 React 世界的逃生舱**！所谓外部系统，指的是浏览器定时器、WebSocket、`document.title`、ECharts/地图等第三方 DOM 库，以及网络同步。
- **官方核心忠告（You Might Not Need an Effect）**：
  - ❌ 计算派生数据（如 `fullName` / 筛选列表）→ 直接渲染期 `const` 计算。
  - ❌ 响应用户点击行为（如点提交发 POST 请求）→ 直接写在 `onClick / onSubmit` 事件处理器里。
  - ❌ 监听某个 prop 变化去重置子组件所有内部表单 state → 直接给子组件换一个 **`key={userId}`**，React 自动重置干净。
- **常见避坑**：写每个 `useEffect` 前先默念一遍：“如果我把这坨 Effect 删掉，能不能靠渲染期计算或事件函数解决？” 删掉 70% 的伪 Effect，你的应用瞬间又快又稳！

### 第 14 课 `useEffect` 清理函数、严格模式双跑与竞态 Bug `【核心必学】`
- **大白话类比**：你快速在搜索框依次输入 `"Re"` 和 `"React"`，发出了请求 A 和请求 B。万一先发的慢请求 A 比后发的快请求 B 晚 1 秒返回，页面就会被过时的 `"Re"` 结果覆盖——这就是经典的**异步竞态 Bug**！而 React 开发期 `<StrictMode>` 故意帮你“挂载 → 卸载 → 再挂载”跑两遍，正是为了提前逼出你忘写清理函数的隐患！
- **核心防竞态标准写法**：
```tsx
useEffect(() => {
  const controller = new AbortController();
  fetch(`/api/search?q=${encodeURIComponent(query)}`, { signal: controller.signal })
    .then((r) => r.json())
    .then(setResults)
    .catch((err) => { if (err.name !== "AbortError") setError(err.message); });
  return () => controller.abort(); // 依赖变更或卸载时立刻取消过期旧请求！
}, [query]);
```
- **常见避坑**：不要删除 `main.tsx` 中的 `<StrictMode>`；`StrictMode` 只在本地开发模式生效、打包生产零开销，它是帮你提前拦下内存泄漏和定时器的免费质检员。

### 第 15 课 `useRef`：不触发重渲染的“储物盒”与 DOM 句柄 `【核心必学】`
- **大白话类比**：`useState` 像挂在墙上的电子公告屏，一改数字全屋人都得抬头重新看一遍（触发重渲染）；`useRef` 像你揣在兜里的私密小纸条（`{ current: value }`），跨渲染持久保留值，随时改里面的 `.current` 但**绝不惊动页面重渲染**。
- **核心两大正规用途**：
  1. **持有真实 DOM 句柄**：自动聚焦输入框 `inputRef.current?.focus()`、滚动到消息底部 `bottomRef.current?.scrollIntoView()`、测量元素宽高或初始化第三方图表/视频实例。
  2. **保存非视图易变值**：存放 `setInterval` 返回的 `timerId`、记录上一次滚动坐标或防抖句柄。
- **常见避坑**：**严禁在组件渲染主体期间（Render Phase）直接读或写 `ref.current`**（除极少数惰性初始化外）！应在事件处理器或 `useEffect` 内读写，否则会破坏 React 渲染纯度并在并发模式下产生难以复现的诡异 UI 不一致。

### 第 16 课 `useReducer` + `useContext`：复杂状态机与小范围共享 `【核心必学】`
- **大白话类比**：当一个模块有 6 个互相牵扯的 `useState`（加载中、错误码、当前页、筛选条件、选中项、弹窗开合），到处散落 `setXxx` 就像一团理不清的耳机线；**`useReducer`** 把所有状态转移收口到一个纯函数状态机里（`dispatch({ type: 'RETRY' })`），再配合 **`useContext`** 穿透传给深层子组件，告别“Props 层层透传地狱”！
- **核心组合要点**：
  - Reducer 是纯函数 `(state, action) => nextState`，天然极易单测、一眼看清所有合法状态迁移。
  - Context 适合低频变化的小范围共享（主题、语言、当前登录用户、单个复杂表单上下文）。
- **常见避坑**：**绝不要把每秒都在变的高频状态（如鼠标坐标、输入框实时打字）塞进最顶层全站 Context！** Context 值一变，所有消费它的后代都会跟着重渲染；必要时把 `StateContext` 和 `DispatchContext` 拆开，或改用支持细粒度 selector 的 Zustand。

### 第 17 课 自定义 Hooks（`useXxx`）：把业务逻辑抽成可复用资产 `【核心必学】`
- **大白话类比**：如果 5 个页面都要写“防抖搜索词”、“监听窗口宽度”或“同步 `localStorage`”，把它们封装成 `useDebounce`、`useLocalStorage` 自定义 Hook，就像把常用复合动作录制成快捷键，既保持组件极度清爽，又能复用带状态的业务逻辑。
- **核心两条不可违背的 Hooks 铁律**：
  1. **只在顶层调用**：绝不能把 `useState / useEffect / useXxx` 放进 `if` 条件、`for` 循环或提前 `return` 之后（React 底层按调用顺序链表对应每个 Hook 的槽位，顺序一乱状态全串）。
  2. **只在 React 函数组件或自定义 Hook 内调用**，且命名必须严格以小写 `use` 开头（让 ESLint 插件能自动校验依赖与规则）。
- **常见避坑**：多个组件同时调用同一个自定义 Hook（比如两个输入框各自调 `useDebounce`），它们**共享的是逻辑代码，绝不共享同一份 state**！想跨组件共享同一份数据，需配合状态提升、Context 或外部状态库。

### 第 18 课 React 19 重磅新特性：`useActionState`、`useFormStatus`、`useOptimistic`、`use()` `【进阶精通】`
- **大白话类比**：React 19 把过去最烦人的表单提交三连模板（`isPending`、`error`、防重复提交、乐观更新失败回滚）全部升级为开箱即用的原生能力！点赞瞬间变红不等接口转圈、按钮提交中自动禁用、传 `ref` 告别啰嗦的 `forwardRef`，写起来爽感拉满。
- **核心四大新利器速记**：
  - **`useActionState(actionFn, initialState)`**：接管异步表单 Action，自动返回 `[state, formAction, isPending]`。
  - **`useFormStatus()`**：表单内任意深层提交按钮直接读取父 `<form>` 的 `{ pending }` 自动变灰，无需层层传 `isLoading` prop。
  - **`useOptimistic(value, updateFn)`**：点赞/发评论先瞬间乐观展示新状态，请求成功自动对齐、失败自动无缝回滚。
  - **`use(promiseOrContext)`** & **原生 `ref` prop**：`use()` 可在条件语句里读取 Context 或解包 Promise（配合 `Suspense`）；函数组件直接从 `props` 解构 `ref`，逐步告别 `forwardRef` 样板。
- **常见避坑**：`use(promise)` 切忌在每次渲染里直接 `use(fetch(...))` 现造新 Promise，那样会触发无限 Suspend 死循环！Promise 必须来自服务端组件传递、外部缓存框架或稳定引用。

### 第 19 课 错误边界（Error Boundary）与 `Suspense` 优雅兜底 `【核心必学】`
- **大白话类比**：远洋轮船底舱都设有独立水密隔舱——哪怕某个角落触礁漏水，关上隔舱门整艘船依然稳稳航行。**Error Boundary（错误边界）** 就是前端页面的水密隔舱：某个第三方图表组件意外报错时，只把那个小卡片降级成“加载失败，点击重试”，绝不让整站瞬间白屏崩溃！
- **核心搭配**：
  - 推荐使用社区标准轻量库 **`react-error-boundary`**（`<ErrorBoundary FallbackComponent={...} onReset={...}>`）包裹独立业务区块。
  - 配合 **`<Suspense fallback={<Skeleton />}>`** 统一声明式承接异步懒加载组件或异步数据的等待骨架屏。
- **常见避坑**：Error Boundary **只能捕获渲染期间、生命周期与构造函数里的同步异常**，**捕获不到事件处理器 `onClick` 内部和异步 `setTimeout / Promise` 里的报错**！按钮点击里的异步请求依然必须自己用 `try / catch` 或 Query 错误状态妥善处理。

## 阶段四：生态、性能调优与工程测试（第 20–26 课）

### 第 20 课 路由管理：React Router v7 核心用法 `【核心必学】`
- **大白话类比**：单页应用（SPA）里切页面不像传统网站那样重新向服务器整页刷新，**React Router** 像精密的铁路道岔——浏览器地址栏 URL 一变，瞬间把对应页面组件切换进指定布局壳子的 `<Outlet />` 占位区里，既保留顶栏侧栏不闪烁，又支持前进后退与分享直达链接。
- **核心必会能力**：
  - 嵌套路由与布局复用（`<Outlet />`）、动态路径参数（`useParams`）、URL 筛选查询参数（`useSearchParams` —— 刷新页面筛选条件不丢失）。
  - 路由级代码分割：`const ReportPage = React.lazy(() => import("./pages/Report"))` 搭配 `<Suspense>`，让首屏打包体积瘦身一半以上。
  - 权限守卫包装组件：未登录自动 `<Navigate to="/login" replace state={{ from: location }} />`。
- **常见避坑**：凡是列表的**搜索关键词、筛选标签、当前页码**，强烈建议同步存进 URL `useSearchParams` 而不是只存内存 `useState`！这样用户刷新页面或把链接发给同事时，看到的画面完全一致，体验专业度立刻拉满。

### 第 21 课 服务端数据状态：为什么别再把 API 全塞进全局 Redux？ `【核心必学】`
- **大白话类比**：把后端接口拉回来的商品列表、用户信息放进传统全局 Redux 里，就像把生鲜超市的菜全囤进自家冰箱还不贴保质期——过 5 分钟菜不新鲜了（数据过期）、同时开两个弹窗重复发两遍一模一样的请求（没去重）、切回标签页也不会自动更新，全靠手写几百行 `loading / error / cache` 胶水代码折磨自己。
- **核心状态二分法**：
  - **Client State（纯客户端界面态）**：侧边栏折叠、主题暗黑模式、弹窗显隐、未提交的本地草稿。
  - **Server State（远端服务端缓存态）**：一切来自后端数据库的数据 → 全部交给 **TanStack Query（React Query）** 或 **SWR**！自动搞定缓存键管理、并发去重、窗口聚焦静默刷新、分页预取、失败重试与变更失效（`invalidateQueries`）。
- **常见避坑**：使用 TanStack Query 时，**查询键 `queryKey` 必须完整包含影响结果的所有参数**（如 `["orders", { status, page }]`），且绝对不要再把 `useQuery` 返回的 `data` 复制一份塞进本地 `useState` 里破坏自动刷新。

### 第 22 课 客户端全局状态：Zustand vs Redux Toolkit 怎么选？ `【核心必学】`
- 把服务端缓存交给 TanStack Query 后，需要全局共享的客户端状态通常较少，选 **Zustand** 就像开轻巧灵动的电车——10 行代码零 Provider 嵌套直接上路；超大型几十人协作、需要强规范中间件与完整时间旅行审计追踪的企业级应用，则选现代 **Redux Toolkit（RTK）**。
- **核心 Zustand 精确订阅写法**：
```tsx
// ✅ 精确 selector：只有 count 变化才触发本组件重渲染！
const count = useCounterStore((s) => s.count);
// ❌ 踩坑写法：const { count } = useCounterStore();（Store 里任何无关字段变化都会拖累重渲染！）
```
- **常见避坑**：避免在 Zustand selector 里每次返回现拼的新对象 `useStore(s => ({ a: s.a, b: s.b }))` 却不加 `useShallow`！每次新对象引用不同会让 React 误以为数据变了，直接引发无限重渲染报错。

### 第 23 课 React 渲染性能优化：`React.memo`、`useMemo`、`useCallback` 与 Compiler `【进阶精通】`
- **大白话类比**：盲目在每个组件和每个函数外面糊满 `React.memo / useMemo / useCallback`，就像还没量体温就先吃一盒退烧药——不仅让代码满屏样板难以阅读，有时比对依赖和额外分配内存的成本比直接重渲染还慢。
- **核心优化黄金顺序**：
  1. **先抓真凶**：打开 **React DevTools Profiler** 录一段操作，肉眼锁定真实耗时 >16ms 的慢组件。
  2. **结构优化（最便宜最有效）**：把高频变化的 `state`（如输入框、悬停态）**下沉到独立小叶子组件**，或利用第 6 课的 **`children` 组合**天然隔离重渲染；超长列表上虚拟滚动（`@tanstack/react-virtual`）。
  3. **精准缓存与未来演进**：确有昂贵计算或传给 `React.memo` 重型子组件的回调，再按需加 `useMemo / useCallback`；同时关注官方 **React Compiler** 演进，逐步由编译器自动完成细粒度记忆化。
- **常见避坑**：如果你给子组件包了 `React.memo`，却在父组件传了一个每次现写的新对象 `style={{ color: 'red' }}` 或新箭头函数 `onClick={() => ...}`，那 `React.memo` 相当于形同虚设、白包一场。

### 第 24 课 TypeScript × React 19 最佳实践 `【核心必学】`
- **大白话类比**：写 React 不用好 TypeScript，就像晚上不开车灯跑山路——拼错一个 prop 名或漏处理一种加载失败态，全要等上线用户崩溃报错才能发现；用好 TS 判别联合类型，编译器直接把非法状态组合在写代码那一秒扼杀在摇篮里。
- **核心必会 TS 技巧**：
```tsx
// 1. 继承原生 HTML 元素全部属性（省去手写 onClick/disabled/aria-*）
type ButtonProps = React.ComponentProps<"button"> & { variant?: "primary" | "ghost" };

// 2. 判别联合类型建模异步状态（彻底消灭 isLoading=true 且 error!=null 的荒谬组合！）
type AsyncState<T> =
  | { status: "idle" }
  | { status: "loading" }
  | { status: "ok"; data: T }
  | { status: "err"; message: string };
```
- **常见避坑**：少用老派 `React.FC`（历史版本隐式注入 `children` 带来不少困惑），直接给函数参数显式写解构类型即可；并且坚决对随手写 `as any` 强制断言说不，每一处 `as` 都是绕过类型安全网的漏洞。

### 第 25 课 自动化测试：Vitest + React Testing Library `【进阶精通】`
- **大白话类比**：测一个咖啡机好不好用，用户关心的是“按美式按钮能不能流出热咖啡”，而不是“内部某根 3 号电线是不是红色的”。**React Testing Library（RTL）** 的核心哲学就是**“像真实用户一样测组件”**——按可见文案、按钮角色（Role）和表单标签查找元素并模拟真实点击输入！
- **核心稳健断言规范**：
  - 查询优先级：`getByRole('button', { name: '提交' })` > `getByLabelText` > `getByText`（尽量少用脆弱的 CSS class 或内部组件名）。
  - 用 `@testing-library/user-event` 模拟真实用户连续敲击键盘和焦点切换；异步出现的元素用 `await screen.findByText(...)`。
- **常见避坑**：绝不要在测试里直接去读组件的私有内部 state 或 Mock 掉太多核心子组件！好的前端测试应该做到：**当你重构内部代码结构但用户交互没变时，测试依然全绿；一旦把功能改坏了，测试立刻精准爆红！**

### 第 26 课 毕业项目 & 进阶衔接路线 `【求职考证】`
- **大白话类比**：学完 25 课就像集齐了所有零件，最后用一个小而精、工程化拉满的“小型个人工作台”把它们严丝合缝地装配在一起，既检验真本事，也是冲击前端/全栈岗位最硬核的作品集底座！
- **核心毕业验收清单**：
  1. **功能完整**：至少 2 个嵌套路由页面 + URL 同步搜索防抖与筛选 + 完整 CRUD 列表（稳定唯一 `key` + 乐观/不可变更新）。
  2. **架构规范**：严格区分 Client State 与 Server State（接入 TanStack Query 风格或规范异步封装）、全链路零多余派生 `useEffect`、局部 `<ErrorBoundary>` + `<Suspense>` 兜底。
  3. **质量保障**：TypeScript 零 `any` 严格通过，覆盖至少 5 条面向真实用户行为的 Vitest + RTL 单测，完成后即可丝滑进阶 [React 19 + Next.js + ECharts 全栈可视化课](../react-nextjs-echarts-course/React19_Nextjs与ECharts全栈教程.html)。
- **常见避坑**：写简历描述这个项目时，别只干巴巴写“使用 React 完成了增删改查”！写出你的真实工程决策（如“以 URL SearchParams 持久化筛选态、以派生计算消除冗余 Effect、以 `AbortController` 与 ErrorBoundary 兜底竞态与白屏”），面试官眼睛立刻发亮！

## 附录与自测

### 附录 A：React 新手 5 大高频坑速查
| 现象 | 原因 | 立即修复 |
| :--- | :--- | :--- |
| 页面印出尴尬的数字 `0` | `{list.length && <List />}` | 改为 `{list.length > 0 && <List />}` |
| `useEffect` 无限发请求崩掉 | 依赖数组包含每次渲染新造的对象/函数，且内部又 `setState` | 移除冗余 Effect 或稳定引用/拆基本类型依赖 |
| 改了数组但视图不更新 | 用了 `list.push(x)` 原地变异 | 改为 `setList(prev => [...prev, x])` |
| 删掉第一条输入框内容窜行 | `key={index}` | 换成稳定唯一业务 `id` |
| 定时器里的计数永远停在 `1` | 闭包捕获旧快照 `count=0` | 改为函数式更新 `setCount(c => c + 1)` |

### 附录 B：高频自测问答

### 附录 C：React 19 完整可跑核心实验室（不可变更新 + 派生状态 + AbortController）

```tsx
import { useEffect, useState } from "react";

interface Task {
  id: string;
  title: string;
  done: boolean;
}

export function TaskApp() {
  const [tasks, setTasks] = useState<Task[]>([
    { id: "t1", title: "理解 UI = f(state)", done: true },
    { id: "t2", title: "写完一条 React Testing Library 测试", done: false },
  ]);
  const [draft, setDraft] = useState("");
  const [filter, setFilter] = useState<"all" | "todo">("all");

  // ✅ 派生状态直接计算，严禁另存一份 filteredTasks + useEffect！
  const visible = filter === "todo" ? tasks.filter((t) => !t.done) : tasks;
  const remaining = tasks.filter((t) => !t.done).length;

  useEffect(() => {
    const prev = document.title;
    document.title = `待办（${remaining}）`;
    return () => { document.title = prev; }; // 清理同步副作用
  }, [remaining]);

  const addTask = (e: React.FormEvent) => {
    e.preventDefault();
    const title = draft.trim();
    if (!title) return;
    // ✅ 函数式 + 不可变更新 + 稳定唯一 key
    setTasks((prev) => [...prev, { id: crypto.randomUUID(), title, done: false }]);
    setDraft("");
  };

  const toggle = (id: string) =>
    setTasks((prev) => prev.map((t) => (t.id === id ? { ...t, done: !t.done } : t)));

  return (
    <section>
      <form onSubmit={addTask}>
        <input value={draft} onChange={(e) => setDraft(e.target.value)} placeholder="新增任务…" />
        <button type="submit">添加</button>
      </form>
      <button type="button" onClick={() => setFilter((f) => (f === "all" ? "todo" : "all"))}>
        当前：{filter === "all" ? "全部" : "仅未完成"}（剩余 {remaining}）
      </button>
      {visible.length > 0 ? (
        <ul>
          {visible.map((t) => (
            <li key={t.id}>
              <label>
                <input type="checkbox" checked={t.done} onChange={() => toggle(t.id)} />
                {t.title}
              </label>
            </li>
          ))}
        </ul>
      ) : (
        <p>暂无任务</p>
      )}
    </section>
  );
}
```

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. **写下任何一个 `useEffect` 前先问自己：“这是同步外部系统，还是我懒得在渲染期/事件里算？”** 砍掉多余 Effect，项目里一半的神秘双渲染和死循环直接消失。
2. **先分清 Client State 与 Server State**：远端接口数据一律交 **TanStack Query / SWR** 管缓存和重试，别再用手搓 `useEffect + useState(loading/error/data)` 折磨自己和队友。
3. **性能优化先开 React DevTools Profiler 抓真凶**；最立竿见影的招数往往是把高频变化的 `state` 下沉到小叶子组件，而不是满屏糊 `useMemo/useCallback`。

### 二、新人最常「交学费」常见问题与排查顺序
> ⚠️ 常见问题：为了省事拿 `index` 当 `key` 结果删列表第一项时输入框文字全串行；或者把 `list.length && <Box />` 写成页面上冒出个 `0`；或者把 `setInterval` 里的 `setCount(count + 1)` 锁死在旧闭包永远停在 `1`。排查顺序：① 先开浏览器控制台看 React 警告与 `StrictMode` 双跑提示；② 查是否原地 mutate 了对象/数组或依赖数组漏项；③ 用 React DevTools Components 面板观察实际重渲染了哪棵子树。

### 三、随身工具箱与老手组合口诀
- React DevTools（Components 查 props/state，Profiler 抓重渲染元凶）
- TanStack Query + React Hook Form + Zod（现代 React 项目黄金铁三角）
- Vitest + React Testing Library（按真实用户视角写稳健回归测试）

> **组合用法口诀**：组件先按 `children` 组合拆分 → 派生值渲染期直算 → 远端数据交 Query、表单交 RHF+Zod → 慢组件先 Profiler 再精准优化。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`DOM`** | Document Object Model | 浏览器把网页 HTML 变成的节点树，JS 靠改它更新页面 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`CRUD`** | Create, Read, Update, Delete | 增、删、改、查，业务软件最基本的四种操作 |
| **`XSS`** | Cross-Site Scripting | 跨站脚本攻击：往网页塞恶意 JS 偷凭证或冒充操作 |
| **`WebSocket`** | WebSocket | 一次握手后双方随时互相发消息的双向长连接 |
| **`SPA`** | Single Page Application | 单页应用：点菜单不整页刷新，只换局部内容 |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`URL`** | Uniform Resource Locator | 统一资源定位符，就是浏览器地址栏里完整的网址 |
