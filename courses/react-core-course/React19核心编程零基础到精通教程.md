# React 19 核心编程零基础到精通（26 课 + 2 附录）

> **零基础定位**：专为想把 React 基本功彻底扎牢的同学打造（先学本课，再进阶 [React 19 + Next.js + ECharts 全栈课](../react-nextjs-echarts-course/React19_Nextjs与ECharts全栈教程.html)）。  
> **官方权威入口**：[React 19 官方文档（react.dev）](https://react.dev/) · [React 19 中文文档](https://zh-hans.react.dev/) · [Vite 官网](https://vite.dev/)（版本易变项以官方文档为准）。

## 阶段一：从零看懂 React 思维与 JSX（第 1–6 课）

### 第 1 课 为什么用 React？—— `UI = f(state)` 声明式心智 `【零基础必修】`
- **大白话**：写原生 DOM 像自己逐块拆装乐高；React 只需**描述“当数据长这样时，页面应该长啥样”**，数据一变 React 自动帮你高效 diff 更新真实 DOM。

### 第 2 课 环境准备：用 Vite 10 秒创建 React 19 + TS 工程 `【零基础必修】`
```bash
# 确保 Node.js LTS 已安装（Win / macOS / Linux 通用）
npm create vite@latest my-react-app -- --template react-ts
cd my-react-app
npm install
npm run dev
```

### 第 3 课 JSX 语法本质：它不是 HTML 字符串！ `【零基础必修】`
- JSX 会被编译成 `jsx()` 函数调用返回轻量对象树；记住 4 个高频写法：`className`、`htmlFor`、`{表达式}`、以及**必须只有一个根节点（或用 `<>...</>` Fragment）**。
- **安全红线**：React 默认自动转义 `{userInput}` 防 XSS；除非先用 DOMPurify 净化，**严禁滥用 `dangerouslySetInnerHTML`**。

### 第 4 课 函数组件与 Props（只读！绝不在子组件直接改 Props） `【零基础必修】`
- **铁律**：数据**单向向下流动**（父 → 子传 `props`）；子组件想改父状态，由父组件传一个回调函数下来（如 `onDelete(id)`）。

### 第 5 课 条件渲染与列表渲染：`key` 的生死铁律 `【核心必学】`
- 优先用三元 `cond ? <A /> : <B />`；小心 **`count && <Tag />`** 当 `count === 0` 时页面会尴尬印出数字 `0`！改成 `count > 0 && <Tag />`。
- **铁律**：`map` 列表的 `key` 必须用**稳定唯一业务 ID**，绝不要图省事拿数组下标 `index`（增删/重排会串输入框状态！）。

### 第 6 课 组件组合（`children`）优于过度抽象 `【核心必学】`
- 学会像拼积木一样写 `<Card><Title /><Body /></Card>`，把变化内容通过 `children` 塞进去——既解耦，又能天然避免无谓重渲染！

## 阶段二：State、事件与表单实战（第 7–12 课）

### 第 7 课 `useState` 原理与批量更新（Snapshot 快照模型） `【核心必学】`
- 每次渲染的 `state` 都是一张**不可变快照**：连写三次 `setCount(count + 1)` 只会 `+1`，想基于最新值累加必须用 **`setCount(c => c + 1)`** 函数式更新！

### 第 8 课 不可变更新（Immutability）：改对象与数组绝不原地 mutate `【核心必学】`
- 改对象用 `{ ...user, name: '新名' }`；数组增 `[...list, item]`、删 `list.filter(...)`、改 `list.map(...)`——原地 `push` 引用地址没变，React 会直接忽略不刷新！

### 第 9 课 事件处理、阻止默认行为与受控/非受控表单 `【核心必学】`
- 表单推荐**受控组件**（`value={val} onChange={e => setVal(e.target.value)}`）或现代表单库 `React Hook Form` + `Zod` 校验。

### 第 10 课 状态提升（Lifting State Up）与“单一数据源” `【核心必学】`
- 两个兄弟组件要共享/同步状态时，把状态提到它们最近的共同父组件里统一管，**绝不各自拷贝一份靠 Effect 互相同步**。

### 第 11 课 互动速查：React 19 常见场景该用哪个 Hook？ `【核心必学】`
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `react_hooks_render_lab`。

### 第 12 课 阶段实战：完整 CRUD 待办清单（增删改查 + 筛选 + `localStorage`） `【核心必学】`
- 要求：带稳定 `crypto.randomUUID()` 作为 `key`、空态提示、筛选（全部/未完/已完）全在渲染期派生计算而非另存一份 state！

## 阶段三：Hooks 深入与 React 19 现代写法（第 13–19 课）

### 第 13 课 `useEffect` 的真正定位：只做外部系统同步！ `【核心必学】`
- **官方核心忠告（You Might Not Need an Effect）**：派生计算、响应用户点击事件、重置非外部状态**都不要塞进 `useEffect`**！
- 真正的用武之地：订阅定时器/事件、操作第三方 DOM 库、同步 `document.title`、或配合清理函数发请求。

### 第 14 课 `useEffect` 清理函数、严格模式双跑与竞态 Bug `【核心必学】`
- React `StrictMode` 开发环境故意 mount → unmount → mount 帮你提前暴露**漏清定时器/监听/请求竞态**的隐患！
- 异步请求必配 `AbortController` 或 `let ignore = false; return () => { ignore = true; }`。

### 第 15 课 `useRef`：不触发重渲染的“储物盒”与 DOM 句柄 `【核心必学】`
- 聚焦输入框 `inputRef.current?.focus()`、保存上一次 `timerId`、存储高频坐标均放 `useRef`；**绝不要在渲染期间直接读写 `ref.current`**。

### 第 16 课 `useReducer` + `useContext`：复杂状态机与小范围共享 `【核心必学】`
- 当多个子字段总是一起联动变化（加载中/成功/失败/重试），用 `useReducer` 把状态迁移写进纯函数，比 6 个零散 `useState` 清晰 10 倍。

### 第 17 课 自定义 Hooks（`useXxx`）：把业务逻辑抽成可复用资产 `【核心必学】`
- 遵循 **Hooks 两条铁律**：只能在组件/自定义 Hook **顶层**调用（禁放 `if / for` 分支里！）；只能在 React 函数内调用。

### 第 18 课 React 19 重磅新特性：`useActionState`、`useFormStatus`、`useOptimistic`、`use()` `【进阶精通】`
- 表单提交告别手写一堆 `loading/error`；乐观更新（点赞瞬间变红、失败自动回滚）原生一线支持；`ref` 已可直接当普通 `prop` 传递，减少 `forwardRef` 样板！

### 第 19 课 错误边界（Error Boundary）与 `Suspense` 优雅兜底 `【核心必学】`
- 配合 `react-error-boundary` 把某个坏图表/坏卡片关在局部错误提示里，**别因一个子组件抛错让整站白屏**。

## 阶段四：生态、性能调优与工程测试（第 20–26 课）

### 第 20 课 路由管理：React Router v7 核心用法 `【核心必学】`
- 嵌套路由 `<Outlet />`、动态参数 `useParams`、查询参数 `useSearchParams`、路由级懒加载 `React.lazy + Suspense` 及权限守卫组件。

### 第 21 课 服务端数据状态：为什么别再把 API 全塞进全局 Redux？ `【核心必学】`
- 区分 **Client State（弹窗/主题/表单草稿）** 与 **Server State（远端列表/详情缓存）**：后者交 **TanStack Query / SWR** 自动处理缓存、去重、失效刷新与报错重试！

### 第 22 课 客户端全局状态：Zustand vs Redux Toolkit 怎么选？ `【核心必学】`
- 中小项目与日常后台优先 **Zustand**（API 极简、支持精确 selector 防重渲染）；超大型强规范协作团队可选 **Redux Toolkit**。

### 第 23 课 React 渲染性能优化：`React.memo`、`useMemo`、`useCallback` 与 Compiler `【进阶精通】`
- **先用 React DevTools Profiler 抓真实慢组件再优化！**
- 最便宜有效的优化往往不是到处包 `memo`，而是：**把变化快的 state 下沉到小叶子组件**，或者用 `children` 组合隔离重渲染。
- *关注 React Compiler 官方稳定进展，未来可自动减少手写 `useMemo/useCallback`。*

### 第 24 课 TypeScript × React 19 最佳实践 `【核心必学】`
- 用 `ComponentProps<'button'>` 继承原生属性、用判别联合类型建模异步状态（`{ status: 'idle' } | { status: 'ok'; data: T } | { status: 'err'; msg: string }`），彻底消灭不可能的非法状态组合！

### 第 25 课 自动化测试：Vitest + React Testing Library `【进阶精通】`
- **像真实用户一样测试**：优先用 `getByRole` / `getByLabelText` / `userEvent.click`，别去测内部私有 state 名或 Fragile CSS 类名！

### 第 26 课 毕业项目 & 进阶衔接路线 `【求职考证】`
- 独立做出带「搜索防抖 + 增删改查 + 路由切换 + 错误边界 + 至少 5 条 RTL 单测」的小型工作台，然后无缝衔接 [React 19 + Next.js + ECharts 全栈可视化课](../react-nextjs-echarts-course/React19_Nextjs与ECharts全栈教程.html)！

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
<details><summary>自测 1：为什么官方反复强调“能直接在渲染期算出来的值，不要放进 `useState + useEffect`”？</summary>
因为那会导致每次父状态变化先用旧派生值渲染一次，再触发 Effect 执行 `setState` 强行再渲染第二次——既慢又容易出现一帧闪烁和状态不同步。直接 `const filtered = items.filter(...)` 更简单、永远同步。
</details>

<details><summary>自测 2：为什么 StrictMode 下我的 `useEffect` 在开发模式跑了两遍？是 React 的 Bug 吗？</summary>
不是 Bug，只在开发模式触发！React 故意模拟“挂载 → 卸载 → 再挂载”，帮你提前抓出没写清理函数（`clearInterval`、`removeEventListener`、`abort`）的隐形内存泄漏和竞态问题，生产构建只跑一次。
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

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. **写下任何一个 `useEffect` 前先问自己：“这是同步外部系统，还是我懒得在渲染期/事件里算？”** 砍掉多余 Effect，项目里一半的神秘双渲染和死循环直接消失。
2. **先分清 Client State 与 Server State**：远端接口数据一律交 **TanStack Query / SWR** 管缓存和重试，别再用手搓 `useEffect + useState(loading/error/data)` 折磨自己和队友。
3. **性能优化先开 React DevTools Profiler 抓真凶**；最立竿见影的招数往往是把高频变化的 `state` 下沉到小叶子组件，而不是满屏糊 `useMemo/useCallback`。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：为了省事拿 `index` 当 `key` 结果删列表第一项时输入框文字全串行；或者把 `list.length && <Box />` 写成页面上冒出个 `0`；或者把 `setInterval` 里的 `setCount(count + 1)` 锁死在旧闭包永远停在 `1`。救火顺序：① 先开浏览器控制台看 React 警告与 `StrictMode` 双跑提示；② 查是否原地 mutate 了对象/数组或依赖数组漏项；③ 用 React DevTools Components 面板观察实际重渲染了哪棵子树。

### 三、随身工具箱与老手组合口诀
- React DevTools（Components 查 props/state，Profiler 抓重渲染元凶）
- TanStack Query + React Hook Form + Zod（现代 React 项目黄金铁三角）
- Vitest + React Testing Library（按真实用户视角写稳健回归测试）

> **组合用法口诀**：组件先按 `children` 组合拆分 → 派生值渲染期直算 → 远端数据交 Query、表单交 RHF+Zod → 慢组件先 Profiler 再精准优化。

### 四、「一招验真」带徒弟自检
- **通关动作**：亲手写一个带「输入框 + 列表新增/删除」的组件，故意先用 `key={index}` 并往每行填字再删掉第 1 行亲眼看串行翻车，再改成稳定 `id` 证明彻底修复，并确保全组件 **0 个多余的派生 `useEffect`**。
