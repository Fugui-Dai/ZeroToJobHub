# React 19 核心编程零基础到精通（15 课 + 2 附录）


> **零基础定位**：专为想把 React 基本功彻底扎牢的同学打造（先学本课，再进阶 [React 19 + Next.js + ECharts 全栈课](../react-nextjs-echarts-course/React19_Nextjs与ECharts全栈教程.html)）。
> **官方权威入口**：[React 19 官方文档（react.dev）](https://react.dev/) · [React 19 中文文档](https://zh-hans.react.dev/) · [Vite 官网](https://vite.dev/)（版本易变项以官方文档为准）。

## 阶段一：从零看懂 React 思维与 JSX（第 1–5 课）

### 第 1 课 为什么用 React？—— `UI = f(state)` 声明式心智 `【零基础必修】`

**① 痛点 / 画面感**：写原生 DOM（`getElementById` + 手动改文字/加 class/删节点）就像盖完房子后每次换家具都亲自敲墙补漆，页面一复杂状态到处对不上。

React 给你一张“数据驱动的蓝图”——**`UI = f(state)`**（翻译成人话就是：**界面长什么样，完全由当前数据决定**）。你只需描述“当 `count` 等于某个数时页面长啥样”，数据一变，React 自动算差异并刷新真实 DOM！

| 维度 | 原生 JS（命令式手改 DOM） | React（声明式 `UI = f(state)`） |
| --- | --- | --- |
| 点按钮 +1 | `count++; numEl.textContent = count` | 只调用 `setCount(c => c + 1)` |
| 3 处同步显示 | 逐个找节点改 3 遍 | 写 3 处 `{count}`，自动全同步 |
| 心智负担 | 盯着“要动哪几个 DOM 节点” | 盯着“由哪几个最小 State 决定” |

**② 最小可跑步骤**：下面这段 10 行组件就是一个完整的 React 计数器（放进 `src/App.tsx` 即可运行）：

```tsx
import { useState } from "react";

export default function App() {
  const [count, setCount] = useState(0); // 状态：初始值为 0
  return (
    <main>
      <p>当前点击：{count} 次</p>
      <button type="button" onClick={() => setCount((c) => c + 1)}>点我 +1</button>
    </main>
  );
}
```

**③ 预期效果 / 输出**：
- **初始画面**：浏览器显示一行文字 `当前点击：0 次` 和一个按钮 `点我 +1`。
- **连点 2 下按钮后**：不用写任何 `getElementById`，页面自动重绘为 `当前点击：2 次`。
- **底层发生了什么**：每次调用 `setCount`，React 用新的 `count` 重新执行 `App()`，对比新旧界面差异，只把 `<p>` 里的数字文本节点改成 `2`。

**④ 新手最常踩的 2 个报错 / 坑**：
1. **用普通变量 `let count = 0` 代替 `useState`**：点了按钮后 `count` 在控制台确实加了 1，但**页面纹丝不动**——因为普通变量变化不会通知 React 重新渲染，必须用 `useState`。
2. **手痒混写 `document.querySelector(...).innerText = ...`**：偷偷改 React 管理的 DOM 会让真实 DOM 与虚拟树彻底脱节，下次重渲染直接覆盖或引发诡异错乱。

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 工程规范（选读）</summary>

- **虚拟 DOM（Virtual DOM）**：React 用轻量 JS 对象树描述界面，状态变化时先对比新旧树（Diff），只把真实变化提交给浏览器 DOM，减少不必要的重排重绘。
- **Fiber 架构**：React 16+ 的增量调和引擎，把大任务拆成可中断的工作单元，让高优先级交互（输入、点击）不被大列表渲染阻塞。
- **受控组件（Controlled Component）**：表单值（如 `<input value={text} onChange={e => setText(e.target.value)} />`）完全由 React `state` 驱动，是表单校验与状态同步的标准写法。

> **主流开发工具 / IDE**：推荐使用 **WebStorm** 或 **VS Code（ESLint / Prettier / TypeScript 扩展）**，**勿用系统记事本编写代码**。

</details>

### 第 2 课 环境准备：用 Vite 10 秒创建 React 19 + TS 工程 `【零基础必修】`

**① 痛点 / 画面感**：以前用老旧 `create-react-app` 起步就像开老式蒸汽火车，启动等半分钟、改一行代码热更新卡半天。现代官方推荐的 **Vite** 基于原生 ES Module 秒级冷启动，敲完代码毫秒级热更新。

**② 最小可跑步骤**：在终端依次执行下面 4 条命令（需已安装 Node.js LTS v20/v22+）：

```bash
npm create vite@latest my-react-app -- --template react-ts
cd my-react-app
npm install
npm run dev
```

**③ 预期效果 / 输出**：终端出现如下信息，用浏览器打开 `http://localhost:5173/` 就能看到 React + Vite 欢迎页；修改 `src/App.tsx` 保存后页面瞬间无刷新更新：

```text
  VITE v6.x.x  ready in 280 ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
```

**④ 新手最常踩的 2 个报错 / 坑**：
1. **`'npm' 不是内部或外部命令`**：未安装 Node.js 或安装后没重启终端窗口。先装 Node.js LTS，再运行 `node -v` 确认输出版本号。
2. **项目建在带中文/空格路径或继续用已停更的 `create-react-app`**：可能引发依赖脚本路径解析失败或安全漏洞报错。务必用纯英文短路径 + `vite` 的 `react-ts` 模板起步。

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 工程规范（选读）</summary>

重点认识两个文件：`src/main.tsx`（挂载入口与 `<StrictMode>`）和 `src/App.tsx`（根组件）。项目起步就用 TypeScript（`react-ts`），编译期就能帮你提前挡掉一半拼写和空值低级错。

**标准 Vite + React 工程目录结构**：

```text
my-react-app/
├── package.json     # scripts（dev/build）与依赖清单
├── index.html       # 单页 HTML 入口，含 <div id="root"></div>
├── vite.config.ts   # Vite 构建、代理与插件配置
├── tsconfig.json    # TypeScript 编译选项
└── src/
    ├── main.tsx     # createRoot(document.getElementById('root')!)
    ├── App.tsx      # 根组件
    ├── components/  # 通用 UI 组件
    ├── pages/       # 路由页面
    └── hooks/       # 自定义 Hook
```

</details>

### 第 3 课 JSX 语法本质：它不是 HTML 字符串 `【零基础必修】`

**① 痛点 / 画面感**：刚看 React 代码的人常以为“怎么把 HTML 直接写进 JS 里了？”其实 JSX 只是语法糖——构建工具会在编译期把它翻译成普通函数调用，返回一张极轻的 JS 描述对象（React Element）。

**② 最小可跑步骤**：写一个展示用户名和状态标签的 JSX 组件：

```tsx
export function UserBanner() {
  const name = "林同学";
  const isVip = true;
  return (
    <>
      <h2 className="title">欢迎，{name}</h2>
      <p style={{ color: isVip ? "#0891b2" : "#64748b" }}>
        {isVip ? "VIP 会员" : "普通用户"}
      </p>
    </>
  );
}
```

**③ 预期效果 / 输出**：浏览器渲染出一个标题 `欢迎，林同学`（带 CSS class `title`）和一行青色文字 `VIP 会员`，且 DOM 里**不会多出一层无用的 `<div>` 包裹**（因为用了空标签 `<>...</>` Fragment）。

**④ 新手最常踩的 2 个报错 / 坑**：
1. **组件名写成小写 `<userBanner />`**：React 会把它当成不存在的原生 HTML 标签处理，页面一片空白也不报错！所有自定义组件名必须**首字母大写**。
2. **返回两个并列顶层标签或误写 `class=`**：并列标签直接报 `JSX expressions must have one parent element`（包一层 `<>...</>` 解决）；HTML 属性 `class` 要写 `className`，`<label for>` 要写 `htmlFor`。

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 工程规范（选读）</summary>

- **编译真相**：`<Button type="primary">提交</Button>` 会被编译成 `jsx(Button, { type: "primary", children: "提交" })`，这就是为什么 `{}` 内只能写有返回值的表达式（三元、变量、`map`），不能直接写 `if / for` 语句。
- **内联样式**：传 JS 对象且属性名用小驼峰，如 `style={{ fontSize: 16 }}`。
- **安全红线**：React 默认自动转义 `{userInput}` 防 XSS（跨站脚本攻击）；除非先经 **DOMPurify** 严格白名单净化，**严禁滥用 `dangerouslySetInnerHTML`**。

</details>

### 第 4 课 函数组件与 Props（只读！绝不在子组件直接改 Props）等 2 个连续主题

#### 1. 函数组件与 Props（只读！绝不在子组件直接改 Props）

- **大白话类比**：函数组件就像一台干净的榨汁机——**Props** 是你投进去的水果原料，组件只负责榨出对应果汁（UI），**绝不能偷偷篡改外部水果篮里的原料**！想改父组件的数据，必须调用父组件递下来的回调函数（如 `onClose()`）向上汇报。
- **核心代码范式**：
```tsx
interface BadgeProps { label: string; onClose: () => void; }
export function TagBadge({ label, onClose }: BadgeProps) {
  return <span>{label} <button type="button" onClick={onClose}>×</button></span>;
}
```
- **预期效果**：渲染 `<TagBadge label="React" onClose={() => remove("React")} />` 会显示 `React ×`；点击 `×` 时父组件收到通知并移除该标签，子组件不直接修改 `label`。
- **常见避坑**：React 是严格的**单向数据流（数据向下传、事件向上冒）**！避免在子组件里写 `props.user.name = '新名'` 直接修改传入对象，否则谁改了数据查不到源头。

#### 2. 条件渲染与列表渲染：`key` 的生死铁律

- **大白话类比**：给列表每一项发 **`key`**，就像给全班同学发独一无二的身份证号。若拿“座位排号（数组下标 `index`）”当身份证，一旦第 1 个人离开、后面往前挪，React 会把第 1 个人的输入框草稿硬塞到第 2 个人头上！
- **核心正确写法**：
```tsx
export function TaskList({ items }: { items: { id: string; title: string }[] }) {
  return (
    <>
      {items.length > 0 && <p>共 {items.length} 条</p>}
      {items.length > 0 ? (
        <ul>{items.map((item) => <li key={item.id}>{item.title}</li>)}</ul>
      ) : <p>暂无任务</p>}
    </>
  );
}
```
- **预期效果**：`items` 为空时显示 `暂无任务`（**绝不会尴尬印出数字 `0`**）；有数据时显示条数和列表，删掉第一项其余行状态不串位。
- **常见避坑**：别写 `{count && <Badge />}`（`count === 0` 会印出 `0`），左侧必须转布尔值 `count > 0 && ...`；更不能写 `key={Math.random()}`（每次重渲染销毁重建 DOM，输入每敲一字就失焦）。

### 第 5 课 组件组合（`children`）优于过度抽象 `【核心必学】`

- **大白话类比**：新手封组件爱塞 30 个配置 props 做“万能大锅菜”；高手像拼乐高积木，做好干净外壳 `<Card>`，把多变的内部内容通过 **`children`** 传进去。
- **核心代码示例**：
```tsx
function Card({ title, children }: { title: string; children: React.ReactNode }) {
  return <section className="card"><h3>{title}</h3><div>{children}</div></section>;
}
// 使用：<Card title="个人简介"><p>内容自由组合，无需堆 20 个 prop</p></Card>
```
- **预期效果**：外壳 `<Card>` 自身局部状态更新时，父级传进来的 `children` 引用未变，React **天然跳过整棵 `children` 子树的无谓重渲染**。
- **常见避坑**：别在只写两个页面时就急着抽出过度通用的“超级组件”！等同样结构真实重复 3 次以上后再提炼。

#### 可视化速懂：React 组件树与渲染前后对照

> 说明：以下为 React 渲染结果的 **离线静态对照**，用 HTML/CSS 把组件树和状态前后变化画出来，不是在浏览器里直接运行 React；真实交互请在 Vite + React 工程中验证。

```html-demo
<style>
  .flow { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
  .panel { padding: 12px; border-radius: 10px; background: #eff6ff; color: #1e3a8a; }
</style>
<div class="flow">
  <div class="panel"><strong>state = { count: 0 }</strong><br>UI：0 条已完成</div>
  <div class="panel"><strong>state = { count: 1 }</strong><br>UI：1 条已完成</div>
</div>
```

```html-demo
<style>
  .tree { border: 1px dashed #94a3b8; border-radius: 10px; padding: 10px; }
  .child { margin-top: 8px; padding: 10px; background: #dcfce7; border-radius: 8px; color: #166534; }
</style>
<div class="tree"><strong>Parent：title = "今日任务"</strong><div class="child">Child：只读 props.title → 今日任务</div></div>
```

```html-demo
<style>
  .row { display: flex; gap: 8px; flex-wrap: wrap; }
  .item { padding: 8px 11px; border-radius: 8px; background: #fef3c7; color: #92400e; }
</style>
<div class="row"><span class="item">key=a · 写作业</span><span class="item">key=b · 背单词</span><span class="item">key=c · 运动</span></div>
```

```html-demo
<style>
  .snap { display: grid; gap: 8px; }
  .before { padding: 10px; background: #fee2e2; border-radius: 8px; color: #991b1b; }
  .after { padding: 10px; background: #dcfce7; border-radius: 8px; color: #166534; }
</style>
<div class="snap"><div class="before">旧数组：['A', 'B']</div><div class="after">新数组：['A', 'B', 'C']（不原地 mutate）</div></div>
```

## 阶段二：State、事件与表单实战（第 6–8 课）

### 第 6 课 useState` 原理与批量更新（Snapshot 快照模型）等 2 个连续主题

#### 1. useState` 原理与批量更新（Snapshot 快照模型）

- **大白话类比**：每次组件渲染看到的 `state`，就像手机刚拍下的一张**不可变定格照片（Snapshot）**！你在点击事件里连续喊三次 `setCount(count + 1)`，手里拿的都是同一张 `count = 0` 的照片，最终只加了 1！
- **核心函数式更新与批量提交**：
```tsx
// ❌ 连续 3 次都基于旧快照 count=0 -> 最终只变成 1
setCount(count + 1); setCount(count + 1); setCount(count + 1);

// ✅ 函数式更新队列：每次基于最新前值累加 -> 正确变成 3
setCount((c) => c + 1); setCount((c) => c + 1); setCount((c) => c + 1);
```
- **预期效果**：点击一次按钮后页面直接从 `0` 跳到 `3`（React 18/19 自动批量合并为 1 次重渲染）。
- **常见避坑**：调用 `setCount(5)` 后紧接着下一行 `console.log(count)` 打印的仍是旧值，这是快照模型的正常表现。读取 `localStorage` 等耗时初值时记得传惰性函数 `useState(() => JSON.parse(...))`。

#### 2. 不可变更新（Immutability）：改对象与数组绝不原地 mutate

- **大白话类比**：React 判断数据变没变，靠的是极快的 `Object.is` **看内存地址（门牌号）**。如果你直接 `list.push(item)`，门牌号纹丝不动，React 觉得“没变嘛”，直接拒绝刷新！
- **核心不可变操作示例**：
```tsx
setUser((u) => ({ ...u, name: "新名" }));                       // 改对象
setList((prev) => [...prev, item]);                              // 增
setList((prev) => prev.filter((x) => x.id !== id));              // 删
setList((prev) => prev.map((x) => x.id === id ? { ...x, done: !x.done } : x)); // 改
```
- **预期效果**：每次更新都生成新引用，React 立即识别变化并重绘列表；排序请先拷贝 `[...list].sort(...)` 或用 `list.toSorted(...)`。
- **常见避坑**：`sort()`、`reverse()`、`splice()` 都会悄悄原地修改原数组！深层嵌套超过 3 层时可用轻量库 `use-immer`。

### 第 7 课 事件处理、阻止默认行为与受控/非受控表单等 2 个连续主题

#### 1. 事件处理、阻止默认行为与受控/非受控表单

- **大白话类比**：**受控表单**像副驾驶实时握方向盘（`value={val}` + `onChange`）；**非受控表单**提交时用 `new FormData(e.currentTarget)` 一次性取值，零多余重渲染。
- **核心表单规范示例**：
```tsx
const handleSubmit = (e: React.FormEvent<HTMLFormElement>) => {
  e.preventDefault(); // 首行必写：阻止浏览器整页刷新！
  const data = new FormData(e.currentTarget);
  console.log("提交邮箱：", data.get("email"));
};
// <form onSubmit={handleSubmit}><input name="email" /><button type="submit">提交</button></form>
```
- **预期效果**：点击提交或按回车键后页面**不刷新**，控制台打印输入的邮箱值。企业级复杂表单首选 **React Hook Form + Zod**。
- **常见避坑**：别写 `<button onClick={handleDelete(id)}>`（会在渲染瞬间立即执行删除！），必须传函数引用 `onClick={() => handleDelete(id)}`；普通非提交按钮记得标 `type="button"`。

#### 2. 状态提升（Lifting State Up）与“单一数据源”

- **大白话类比**：两个人要同步看同一本账本，最聪明的办法是把账本放在客厅茶几上（**提升到最近公共父组件**），谁看改的都是同一份。
- **核心派生直算原则**：
```tsx
// ✅ Single Source of Truth：能算出来的绝不另开 useState！
const visibleTasks = filter === "todo" ? tasks.filter((t) => !t.done) : tasks;
const totalPrice = cart.reduce((sum, item) => sum + item.price, 0);
```
- **预期效果**：增删改任意一项后，`visibleTasks` 与 `totalPrice` 当次渲染自动精确同步，彻底消灭“两份状态对不上”的 Bug。
- **常见避坑**：只把状态提升到**“刚好需要共享的最近共同父节点”**，别一股脑全塞到最顶层 `<App />` 拖慢全站。

### 第 8 课 互动速查：React 19 常见场景该用哪个 Hook？等 2 个连续主题

#### 1. 互动速查：React 19 常见场景该用哪个 Hook？

- **大白话类比**：别拿着 `useState + useEffect` 一把锤子看啥都像钉子。按场景选对趁手 Hook，代码量直接砍半、Bug 率直线下降。
- **动手提示**：在下方互动实验室里切换真实业务场景（派生计算、DOM 句柄、表单提交、乐观点赞、远端数据等），即刻对比最恰当的 React 19 Hook 与渲染行为。
<!-- WIDGET:react_hooks_render_lab -->
- **常见避坑**：简单表单提交优先看 React 19 `useActionState`，远端列表查询缓存直接上 TanStack Query，省掉无数竞态与缓存 Bug。

#### 2. 阶段实战：完整 CRUD 待办清单（增删改查 + 筛选 + `localStorage`）

- **大白话类比**：不亲手做一个五脏俱全的待办清单，就像学开车只摸方向盘不上路。这个小项目精准串联了列表 Key、不可变更新、受控表单、派生计算与本地持久化五大真功夫。
- **惰性读取与安全持久化核心写法**（完整可跑版见文末 **附录 C**）：
```tsx
const [tasks, setTasks] = useState<Task[]>(() => {
  try {
    const raw = JSON.parse(localStorage.getItem("tasks") || "[]");
    return Array.isArray(raw) ? raw : [];
  } catch { return []; }
});
```
- **预期效果**：新增任务支持回车与空白校验；切换/删除用不可变更新；筛选与计数渲染期直算；本地缓存损坏时安全回退空数组不白屏。
- **常见避坑**：直接 `useState(JSON.parse(localStorage.getItem(...)))` 不仅每次渲染都重复解析，缓存一损坏还会整页白屏！

## 阶段三：Hooks 深入与 React 19 现代写法（第 9–12 课）

### 第 9 课 useEffect` 的真正定位：只做外部系统同步等 2 个连续主题

#### 1. useEffect` 的真正定位：只做外部系统同步

- **大白话类比**：`useEffect` 不是“生命周期万能垃圾桶”，它是**连接 React 与外部非 React 系统（定时器、WebSocket、`document.title`、第三方图表）的逃生舱**！
- **官方忠告（You Might Not Need an Effect）**：
```tsx
// ❌ 伪 Effect：监听 prop 变化去重置子组件 state
// ✅ 正解：给子组件换 key，React 自动彻底重置！
<EditForm key={selectedUser.id} user={selectedUser} />
```
- **预期效果**：切换用户时旧表单草稿、报错和滚动位置瞬间重置干净，少一次多余的二次渲染。
- **常见避坑**：写每个 `useEffect` 前先问：“能不能靠渲染期 `const` 派生或 `onClick/onSubmit` 事件解决？” 删掉 70% 伪 Effect，应用瞬间又快又稳！

#### 2. useEffect` 清理函数、严格模式双跑与竞态 Bug

- **大白话类比**：快速依次输入 `"Re"` 和 `"React"` 发出请求 A 和 B。若慢请求 A 晚于快请求 B 返回，页面会被旧 `"Re"` 覆盖——这就是**异步竞态 Bug**！开发期 `<StrictMode>` 故意双跑，正是为了逼出漏写清理函数的隐患。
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
- **预期效果**：Network 面板中过期的 `"Re"` 请求立刻标为 `canceled`，界面最终稳稳停在 `"React"` 的结果上。
- **常见避坑**：千万别删 `main.tsx` 的 `<StrictMode>`；它只在本地开发期生效，打包生产零开销。

### 第 10 课 useRef`：不触发重渲染的“储物盒”与 DOM 句柄等 3 个连续主题

#### 1. useRef`：不触发重渲染的“储物盒”与 DOM 句柄

- **大白话类比**：`useState` 像墙上的电子公告屏，一改全屋重看（重渲染）；`useRef` 像揣在兜里的私密小纸条（`{ current: value }`），跨渲染持久保留值但**绝不触发重渲染**。
- **核心代码示例（自动聚焦输入框）**：
```tsx
const inputRef = useRef<HTMLInputElement>(null);
const focusInput = () => inputRef.current?.focus(); // 在事件或 Effect 内读写
// <input ref={inputRef} /><button type="button" onClick={focusInput}>聚焦</button>
```
- **预期效果**：点击“聚焦”按钮后光标直接落入输入框，且组件**不会发生任何多余重渲染**。
- **常见避坑**：**严禁在渲染主体期间（Render Phase）直接读写 `ref.current`**，否则会破坏并发渲染纯度导致 UI 闪烁不一致。

#### 2. useReducer` + `useContext`：复杂状态机与小范围共享

- **大白话类比**：6 个互相牵扯的 `useState` 像一团耳机线；**`useReducer`** 把所有状态转移收口到一个纯函数状态机里，再配 **`useContext`** 跨层透传，告别 Props 层层透传地狱！
- **核心示例**：
```tsx
type Action = { type: "INC" } | { type: "RESET" };
function reducer(state: number, action: Action) {
  return action.type === "INC" ? state + 1 : 0;
}
// const [count, dispatch] = useReducer(reducer, 0);
```
- **预期效果**：调用 `dispatch({ type: "INC" })` 后状态从 `0` 变 `1`，`RESET` 归零；`reducer` 是纯函数，脱离 React 就能直接单元测试。
- **常见避坑**：**别把每秒都在变的高频状态（如打字、鼠标坐标）塞进全站顶层 Context！** 它会让所有后代跟着重渲染；高频状态拆分或改用 Zustand selector。

#### 3. 自定义 Hooks（`useXxx`）：把业务逻辑抽成可复用资产

- **大白话类比**：多个页面都要写“防抖搜索词”或“监听窗口宽度”，抽成 `useDebounce` 自定义 Hook 就像录成快捷键，组件瞬间清爽。
- **核心示例**：
```tsx
export function useDebounce<T>(value: T, ms = 300): T {
  const [debounced, setDebounced] = useState(value);
  useEffect(() => {
    const id = setTimeout(() => setDebounced(value), ms);
    return () => clearTimeout(id); // 每次新输入取消旧定时器
  }, [value, ms]);
  return debounced;
}
```
- **预期效果**：用户连续快速输入 `"react"` 时，`debounced` 只在停手 300ms 后更新一次，大幅减少接口请求。
- **常见避坑**：遵守两条铁律——**只在顶层调用**（不放 `if/for` 里）、**必须以小写 `use` 开头**；且多个组件调用同一个 Hook **共享的是逻辑，绝不共享同一份 state**！

### 第 11 课 React 19 重磅新特性：`useActionState`、`useFormStatus`、`useOptimistic`、`use()` `【进阶精通】`

- **大白话类比**：React 19 把过去最烦人的表单提交三连模板（`isPending`、`error`、乐观更新失败回滚）全部升级为开箱即用的原生能力！
- **核心代码示例（`useActionState` 接管异步表单）**：
```tsx
const [error, submitAction, isPending] = useActionState(async (_prev: string | null, fd: FormData) => {
  const name = String(fd.get("name") || "").trim();
  if (!name) return "用户名不能为空";
  await api.rename(name);
  return null;
}, null);
// <form action={submitAction}><input name="name" /><button disabled={isPending}>{isPending ? "保存中…" : "保存"}</button></form>
```
- **预期效果**：提交期间按钮自动禁用并切换文案为 `保存中…`；留空提交自动回显 `用户名不能为空`，不用手写一堆 `try/finally setLoading`。
- **其余三大新利器速记**：`useFormStatus()`（子按钮直读父 `<form>` 的 `pending`）；`useOptimistic()`（点赞先变红、失败自动回滚）；`use(promiseOrContext)`（可条件调用）+ 函数组件**直接收 `ref` prop**（告别啰嗦 `forwardRef`）。
- **常见避坑**：切忌在渲染里写 `use(fetch(...))` 现造新 Promise，会触发无限 Suspend 死循环！

#### React 19.x：Compiler 与 `useEffectEvent` 的正确期待

React 19.x 是 2026 年的主流演进线，本课示例使用 React 19。**React Compiler** 试图在符合规则的组件与 Hook 中自动做更多记忆化优化，**`useEffectEvent`** 用来表达 Effect 中“读取最新值但不把该值作为依赖重新触发”的事件逻辑；它们的能力边界、稳定状态和 API 细节以 react.dev 官方版本说明为准，不要把某个 RC 行为当成所有 19.x 版本都有的保证。

Compiler 不能替代清晰的数据流：条件调用 Hook、在渲染中修改外部状态、读取不稳定闭包等违规代码，不会因为打开编译器就自动安全；开发者仍要按 Rules of React 写组件，并用 profiler 验证真实瓶颈。`useEffectEvent` 也不应被用作“隐藏依赖数组”的魔法，Effect 仍然要处理取消、竞态和清理。升级时先让 ESLint、测试与开发构建无警告，再小范围启用编译器或采用新 Hook，逐步观察行为与性能，而不是把所有 `useMemo/useCallback` 机械删光。

### 第 12 课 错误边界（Error Boundary）与 `Suspense` 优雅兜底 `【核心必学】`

- **大白话类比**：轮船底舱有水密隔舱，一个舱室进水不影响整艘船航行。**Error Boundary** 隔离单个故障组件，绝不让整站瞬间白屏！
- **核心搭配示例**：
```tsx
<ErrorBoundary fallback={<p>图表加载失败，请刷新重试</p>}>
  <Suspense fallback={<p>图表加载中…</p>}>
    <LazyChart />
  </Suspense>
</ErrorBoundary>
```
- **预期效果**：懒加载期间展示骨架提示，组件渲染报错时只降级当前小卡片，导航栏与其他页面照常可用。
- **常见避坑**：Error Boundary **捕获不到 `onClick` 事件处理器和异步 `setTimeout/Promise` 里的报错**！这些仍须自己 `try/catch` 或交由 Query 错误态处理。

## 阶段四：生态、性能调优与工程测试（第 13–15 课）

### 第 13 课 路由管理：React Router v7 核心用法等 3 个连续主题

#### 1. 路由管理：React Router v7 核心用法

- **大白话类比**：单页应用切页面像精密铁路道岔——URL 一变，只替换布局壳子里的 `<Outlet />`，顶栏侧栏纹丝不动。
- **核心 URL 筛选同步示例**：
```tsx
const [params, setParams] = useSearchParams();
const q = params.get("q") ?? "";
// 更新搜索词时同步到地址栏 ?q=react，刷新不丢、链接可分享！
const onSearch = (next: string) => setParams(next ? { q: next } : {}, { replace: true });
```
- **预期效果**：搜索后浏览器地址栏变为 `?q=react`，按 F5 刷新页面筛选结果原样保留。
- **常见避坑**：列表搜索词、筛选标签、当前页码尽量存 `useSearchParams`；重型页面用 `React.lazy` + `<Suspense>` 拆分 chunk。

#### 2. 服务端数据状态：为什么别再把 API 全塞进全局 Redux？

- **大白话类比**：把接口数据囤进 Redux 就像生鲜不贴保质期——容易过期、重复请求、切回标签页也不会自动刷新。
- **核心状态二分法**：
  - **Client State（纯客户端界面态）**：侧栏折叠、暗黑模式、弹窗开关、本地草稿。
  - **Server State（远端服务端缓存态）**：一切来自后端的数据 → 交给 **TanStack Query（React Query）** 或 **SWR**！
```tsx
const { data, isPending, error } = useQuery({
  queryKey: ["orders", { status, page }], // 完整包含影响结果的所有参数！
  queryFn: () => fetchOrders(status, page),
});
```
- **预期效果**：切回浏览器标签页自动静默刷新，相同 `queryKey` 并发自动去重，写操作后 `invalidateQueries` 精准更新。
- **常见避坑**：别再把 `useQuery` 的 `data` 复制一份塞进本地 `useState`，那会破坏自动缓存同步。

#### 3. 客户端全局状态：Zustand vs Redux Toolkit 怎么选？

- 服务端缓存交给 TanStack Query 后，轻巧的 **Zustand** 10 行零 Provider 直接上手；几十人协作、需要强规范审计追踪的超大型应用则选 **Redux Toolkit（RTK）**。
- **核心 Zustand 精确订阅写法**：
```tsx
// ✅ 精确 selector：只有 count 变化才触发本组件重渲染！
const count = useCounterStore((s) => s.count);
// ❌ 踩坑写法：const { count } = useCounterStore();（Store 里任何字段变化都会拖累重渲染！）
```
- **预期效果**：无关字段 `theme` 切换时，只订阅了 `s.count` 的组件完全不重渲染。
- **常见避坑**：selector 返回新对象 `{ a: s.a, b: s.b }` 必须包 `useShallow`，否则每次引用不同会触发无限重渲染报错。

### 第 14 课 React 渲染性能优化：`React.memo`、`useMemo`、`useCallback` 与 Compiler等 2 个连续主题

#### 1. React 渲染性能优化：`React.memo`、`useMemo`、`useCallback` 与 Compiler

- **大白话类比**：盲目在每个组件糊满 `memo / useMemo`，就像没量体温先吃退烧药——代码更难读，有时比对成本还更高！
- **黄金优化顺序**：① 先开 **React DevTools Profiler** 抓耗时 >16ms 的慢组件；② **下沉高频 state** 到小叶子组件或用 `children` 组合隔离；③ 确有昂贵计算再精准加 `useMemo`（并关注 **React Compiler** 自动记忆化）。
```tsx
// ✅ 把高频输入的 query 状态关在叶子组件里，别连累下方千行大表！
function SearchInput({ onSubmit }: { onSubmit: (q: string) => void }) {
  const [text, setText] = useState("");
  return <input value={text} onChange={(e) => setText(e.target.value)} onBlur={() => onSubmit(text)} />;
}
```
- **预期效果**：打字时只重绘 `<SearchInput>`，旁边的重型图表/表格零卡顿。
- **常见避坑**：给子组件包了 `React.memo`，父组件却传每次现造的 `style={{ color: 'red' }}` 或 `onClick={() => ...}`，缓存直接失效。

#### 2. TypeScript × React 19 最佳实践

- **大白话类比**：用好 TS 判别联合类型，编译器直接把 `isLoading=true 且 error!=null` 这类非法状态组合在写代码那一秒扼杀！
- **核心必会 TS 技巧**：
```tsx
// 1. 继承原生 HTML 元素全部属性（省去手写 onClick/disabled/aria-*）
type ButtonProps = React.ComponentProps<"button"> & { variant?: "primary" | "ghost" };

// 2. 判别联合类型建模异步状态
type AsyncState<T> =
  | { status: "idle" }
  | { status: "loading" }
  | { status: "ok"; data: T }
  | { status: "err"; message: string };
```
- **预期效果**：判断 `state.status === "ok"` 后，TS 自动收窄类型并安全补全 `state.data`，无需任何 `as` 断言。
- **常见避坑**：少用老派 `React.FC`，直接给函数参数写解构类型即可；坚决拒绝随手 `as any`。

### 第 15 课 自动化测试：Vitest + React Testing Library等 2 个连续主题

#### 1. 自动化测试：Vitest + React Testing Library

- **大白话类比**：测咖啡机关心的是“按美式按钮能不能出热咖啡”，而不是内部电线颜色。**React Testing Library（RTL）** 强调“像真实用户一样按文案和角色测组件”。
- **核心测试示例**：
```tsx
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, test } from "vitest";
import App from "./App";

test("点击 +1 后数字变为 1", async () => {
  render(<App />);
  await userEvent.click(screen.getByRole("button", { name: "点我 +1" }));
  expect(screen.getByText("当前点击：1 次")).toBeInTheDocument();
});
```
- **预期效果**：运行 `npx vitest run` 毫秒级输出绿灯 `PASS`；以后重构内部代码但交互不变时，测试依然全绿。
- **常见避坑**：优先 `getByRole` > `getByLabelText` > `getByText`；别直接读私有 state 或靠脆弱的 CSS class 查找元素。

#### 2. 毕业项目 & 进阶衔接路线

- **毕业验收清单**：
  1. **功能完整**：至少 2 个嵌套路由页面 + URL 同步搜索防抖与筛选 + 完整 CRUD 列表（稳定唯一 `key` + 不可变更新）。
  2. **架构规范**：区分 Client State 与 Server State、零多余派生 `useEffect`、局部 `<ErrorBoundary>` + `<Suspense>` 兜底。
  3. **质量保障**：TypeScript 零 `any` 通过，至少 5 条 Vitest + RTL 用户行为测试。
```bash
npx tsc --noEmit && npx vitest run && npm run build
```
- **预期效果**：三条命令全零报错，完成后即可丝滑进阶 [React 19 + Next.js + ECharts 全栈可视化课](../react-nextjs-echarts-course/React19_Nextjs与ECharts全栈教程.html)。
- **常见避坑**：写简历别只写“完成了增删改查”，突出你的工程决策（URL 持久化筛选态、派生计算消除冗余 Effect、`AbortController` 与 ErrorBoundary 兜底）。

> **配套实战工程**：[taskhub-fullstack](../../projects/taskhub-fullstack/README.md) 可直接运行。建议动手：对照离线前端练习组件状态、列表更新与错误提示。

##### Lv1｜零基础最小版（10 分钟跑通）

**做什么**：写一个可运行的 React 任务卡片核心，用 reducer 做不可变状态迁移，稳定 key 让列表更新不丢 DOM 状态。

最低版本：`Node.js 22 LTS` 与 React 19 生态（以 React 官方最新文档为准）。新建项目并创建 `src/TaskBoard.tsx`：

```tsx
import { useReducer } from "react";

type Task = { id: string; title: string; done: boolean };
type Action =
  | { type: "add"; task: Task }
  | { type: "toggle"; id: string }
  | { type: "remove"; id: string };

function reduce(state: Task[], action: Action): Task[] {
  switch (action.type) {
    case "add":
      // 先按 id 去重，双击提交不会在列表里出现两张相同卡片
      // 返回新数组而不是原地改动，React 才能识别状态变化
      return state.some(item => item.id === action.task.id)
        ? state : [action.task].concat(state);
    case "toggle":
      return state.map(item =>
        item.id === action.id
          ? Object.assign({}, item, { done: !item.done }) : item);
    case "remove":
      return state.filter(item => item.id !== action.id);
  }
}

export default function TaskBoard() {
  const [tasks, dispatch] = useReducer(reduce, []);
  return (
    <section aria-labelledby="task-title">
      <h2 id="task-title">今日任务</h2>
      <button onClick={() => dispatch({ type: "add", task: {
        id: "task-reading", title: "完成 React 复盘", done: false,
      } })}>添加示例</button>
      <ul>
        {tasks.map(task => (
          <li key={task.id}>
            <button onClick={() => dispatch({ type: "toggle", id: task.id })}>
              {task.done ? "已完成" : "待完成"}：{task.title}
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}
```

预期输出：点击“添加示例”新增卡片，重复点击不会出现重复项，切换完成态只更新目标行。**故意改错（真实报错/现象）**：把 `key={task.id}` 改成数组下标，删除首项后再切换会读到错误的行；原因是列表复用错位；修法：始终使用稳定业务 id 作为 key。

##### Lv2｜进阶升级（正规大厂目录结构）

```text
task-console/
├── src/features/tasks/{ui,state,api,types}/
├── src/features/filters/{ui,state}/
├── src/shared/{http,components,error-boundary}/
├── tests/{unit,e2e}/
├── vite.config.ts
└── .github/workflows/react.yml
```

| 层 | 职责 | React 约束 |
|---|---|---|
| `ui` | 组件、可访问交互、错误边界 | 不用派生数据塞 `useEffect` |
| `state` | reducer、URL 筛选、缓存失效 | 更新不可变，不原地改数组 |
| `api` | 取消、重试、DTO 映射 | 不把服务端字段直接遍洒 UI |

关键增量 `src/features/filters/useDebouncedValue.ts`：延迟筛选并清理定时器，避免每个按键都改 URL。

```ts
import { useEffect, useRef, useState } from "react";

export function useDebouncedValue<T>(value: T, delayMs = 250): T {
  const [snapshot, setSnapshot] = useState(value);
  useEffect(() => {
    const timer = window.setTimeout(() => setSnapshot(value), delayMs);
    // 值再次变化或组件卸载时撤销旧定时器，迟到回调不会覆盖新筛选
    return () => window.clearTimeout(timer);
  }, [value, delayMs]);
  return snapshot;
}

export function useUrlSearchSync(value: string, onChange: (next: string) => void) {
  const callbackRef = useRef(onChange);
  useEffect(() => {
    callbackRef.current = onChange;
  }, [onChange]);
  const debounced = useDebouncedValue(value);
  useEffect(() => {
    const next = debounced.trim();
    const url = new URL(window.location.href);
    // 空值移除查询参数，刷新页面后能恢复同一筛选条件且不留脏参数
    if (next) url.searchParams.set("q", next);
    else url.searchParams.delete("q");
    window.history.replaceState({}, "", url);
    callbackRef.current(next);
  }, [debounced]);
  return debounced;
}
```

##### Lv3｜准上线加固门禁（6 项）

- **配置与密钥**：只把真正的公开 API 地址放进构建变量，用户令牌由 HttpOnly 会话管理；源码与日志不打印环境文件内容，第三方脚本使用严格 CSP 且生产关闭 React 开发警告。
- **可观测与错误边界**：每个 API 请求带 `request_id`，错误边界展示重试操作与可复制编号；日志只记录组件/路由、脱敏用户号与错误摘要，不把表单和令牌整包上报。
- **稳定性与状态**：URL 是筛选和分页真源，写操作用幂等键并锁按钮；搜索传 AbortController，组件卸载后不 setState；Client State 与 Server State 分离，只在真实外部同步时使用 Effect。
- **可访问与安全**：表单 label、错误 `aria-describedby`、焦点管理和键盘路径完整；渲染一律文本转义，禁止把富文本直接塞 `dangerouslySetInnerHTML`，外链使用安全 rel。
- **CI 与回滚**：保留原有 `tsc`、Vitest、生产构建命令，并增加越权、重复提交和错误边界用例；静态产物按哈希发布，旧 API 向后兼容，异常时回滚入口且保留上一版本 chunks。
- **可测验收**：① 嵌套路由刷新后筛选条件不丢，慢搜索只有最后一个响应更新；② 人为抛错只被局部 ErrorBoundary 捕获，重复提交 10 次仅产生 1 条记录，生产产物无测试密钥。
- 简历量化句：交付 React 任务工作台，URL 状态恢复率 100%，重复提交 0 条，子组件重渲染减少 40%，关键交互 P95 90 ms，自动化验收 18 项全绿。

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

<details>
<summary>1. 为什么不能在子组件直接修改 props？</summary>
React 遵循单向数据流（数据向下、事件向上），直接改 props 会破坏变更来源追踪，且易导致父子视图不同步；应调用父组件传入的回调函数。
</details>
<details>
<summary>2. 为什么连续调三次 setCount(count + 1) 只加了 1？</summary>
同一渲染周期内的 count 是不可变快照（Snapshot），三次调用读到的都是旧值；应改为函数式更新 `setCount(c => c + 1)`。
</details>
<details>
<summary>3. 列表渲染什么时候不能用数组下标 index 当 key？</summary>
只要列表支持新增、删除、排序或筛选，就绝不能用 index；必须用稳定唯一的业务 ID，否则组件本地状态（如输入框草稿）会串行错位。
</details>
<details>
<summary>4. useEffect 依赖里漏写变量会怎样？</summary>
回调闭包会一直读到旧渲染周期的“过期变量”（Stale Closure），导致逻辑读错数据或发错请求参数。
</details>
<details>
<summary>5. 为什么不要删除 main.tsx 中的 StrictMode？</summary>
StrictMode 只在开发期触发双跑帮你提前揪出漏写清理函数的副作用和内存泄漏，打包生产构建时零运行时开销。
</details>
<details>
<summary>6. Error Boundary 能捕获哪些错误，捕获不到哪些？</summary>
能捕获子树渲染期、生命周期和构造函数里的同步错误；捕获不到 `onClick` 等事件处理器和异步 `Promise`/`setTimeout` 里的报错。
</details>
<details>
<summary>7. 为什么推荐用 TanStack Query 而不是把 API 全存进 Zustand/Redux？</summary>
接口数据属于有保质期的 Server State，TanStack Query 内置缓存键、并发去重、聚焦刷新与失效重试，避免手写大量易错胶水代码。
</details>
<details>
<summary>8. 性能优化时为什么不建议随处包 React.memo 和 useMemo？</summary>
它们本身也有内存与浅比较成本且降低可读性；应先用 DevTools Profiler 定位真瓶颈，优先通过下沉 state 或 children 组合隔离重渲染。
</details>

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

- **预期效果**：初始浏览器标签页标题自动变成 `待办（1）`；新增一条任务后变为 `待办（2）`；切到「仅未完成」自动隐藏已完成项，且**全程没有任何冗余的 `filteredTasks` state 或派生 `useEffect`**。

#### R3 定向补强 · react-core-course

##### 反适用边界：什么时候不要用
能从 `props` 直接算出的筛选结果改用渲染期计算或 `useMemo`，不要先放进 State 再用 Effect 追着同步，否则会多一次旧界面渲染。只在一个组件内部使用的取值不创建 Context；高频移动的鼠标坐标若让整棵 Context 重渲染，改用局部状态或外部 store 订阅。不要给每个组件默认包 `memo`、每行回调默认包 `useCallback`，应先用 Profiler 找到昂贵且 props 稳定的边界。纯静态宣传页改用 Astro 或普通 HTML，不必为几十个按钮交付整套客户端路由；SSR 首屏数据也应尽量留在服务端，不能把完整数据库记录无条件序列化给浏览器。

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
