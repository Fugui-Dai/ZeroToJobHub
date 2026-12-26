# React 19 + Next.js 全栈与 ECharts 数据可视化教程

> **官方下载、环境安装与权威文档直链**（适配基线：`React 19 · Next.js` · 核验 `2026-12`）：[Node.js 官网](https://nodejs.org/en/download) · [VS Code 官网](https://code.visualstudio.com/download) · [Git 官网](https://git-scm.com/downloads)  
> *安全提示：一律从上方 `https://` 官网或官方 GitHub Releases 下载，拒绝第三方高速下载站与破解包；安装路径避免中文与空格，版本参数以官方最新文档为准。*

国内中小型后台常用 **Vue 3**（见 **[TypeScript + Vue 3](../typescript-vue3-course/TypeScript_Vue3_工程化求职教程.html)**），而**大厂前端、海外远程岗、AI 产品独立开发者**最主流的是 **React + Next.js**，再搭上做数据大屏与看板的 **ECharts**！学完本课，你就打通了前端生态另一半江山。

> **前置建议**：建议先熟悉 ES6 / Fetch / Promise（**[HTML/CSS/JS 前端底座](../html-css-js-foundation/HTML_CSS_JS_零基础到实战教程.html)**）与基础 TS（**[TypeScript + Vue 3](../typescript-vue3-course/TypeScript_Vue3_工程化求职教程.html)** 前 7 课）。

## 阶段一：现代 React 19 核心思维（第 1–8 课）

### 第 1 课：React 与 Vue 哲学差异（一张表秒懂，不站队吵架）`【零基础必修】`
- **Vue 3**：模板语法优雅、开箱即用全家桶（Router/Pinia），靠响应式 Proxy 自动追踪改哪块 DOM；
- **React**：**“UI 就是状态的函数：`UI = f(state)`”**，一切皆 JSX/TSX（JS 里写界面），不可变数据驱动重新渲染，生态最大（Next.js / React Native / AI SDK 原生优先！）。

**5 分钟练习**：用一句话说出你认为 JSX 把 HTML 写进 JS 里最爽的 1 个点（组件条件分支/类型提示极强）。
<details>
<summary>自测：React 函数组件里能像写 Vue `reactive` 一样直接改 `user.name = "新名字"` 触发页面更新吗？</summary>
不能！必须调用 `setUser({ ...user, name: "新名字" })` 传入新对象引用，触发 React 重渲染。
</details>
### 第 2 课：JSX / TSX 规则与组件拆分`【零基础必修】`
记住 4 个和 HTML 不一样的小细节：① `class` 改写 **`className`**；② `for` 改写 `htmlFor`；③ 所有标签必须闭合（`<img />`）；④ JS 表达式用单花括号 `{title}`，返回多个同级元素用 `<>...</>` 包裹。

**5 分钟练习**：写一个接收 `{ title: string; count?: number }` props 的 `<StatCard />` 函数组件。
<details>
<summary>自测：在 JSX 里写 `{items.length && <List />}` 有什么著名的渲染坑？</summary>
当 `items.length` 为 `0` 时，页面会尴尬地渲染出一个数字 `0`！应写成 `{items.length > 0 && <List />}`。
</details>
### 第 3 课：`useState` 与不可变更新铁律`【核心必学】`
```tsx
const [items, setItems] = useState<string[]>([]);
// 添加：setItems(prev => [...prev, "新任务"]);
// 删除：setItems(prev => prev.filter((_, i) => i !== idx));
```
**记住函数式更新**：连续更新两次必须写 **`setCount(c => c + 1)`**，别写两次 `setCount(count + 1)`（闭包里拿的是旧快照！）。

**5 分钟练习**：解释为什么 `items.push("x"); setItems(items);` 画面不会刷新。
<details>
<summary>自测：React 靠什么快速判断 `useState` 的值到底变没变？</summary>
浅比较（`Object.is`）；传入同一个数组引用时，React 认为“没变”直接跳过重渲染。
</details>
### 第 4 课：告别滥用 `useEffect`！（React 面试第一坑）`【核心必学】`
新手最爱把一切全塞进 `useEffect`！**官方核心原则**：
- **能从 props/state 直接算出来的值（如过滤后列表、总价）→ 直接在渲染函数里算（或 `useMemo`），绝不要开新 state + `useEffect` 同步！**
- **`useEffect` 只用来跟外部系统同步**：订阅事件、定时器、WebSocket、手动操作 DOM、外部库（如 **ECharts**！），且**必须返回清理函数 `return () => ...`！**

> ⚠️ **严格模式双执行提醒**：开发期 `<StrictMode>` 会故意执行 2 次 `useEffect` 帮你抓漏写清理函数的 Bug，别慌——那是保护你！

**5 分钟练习**：找出“用户选了筛选项后在 `useEffect` 里 `setFilteredList`”哪里多余。
<details>
<summary>自测：`useEffect` 漏写依赖数组 `[]` 且内部调了 `setState` 会发生什么？</summary>
无限渲染死循环，瞬间卡死浏览器标签页！
</details>
### 第 5 课：`useRef`、`useMemo` 与 `useCallback`（克制使用）`【核心必学】`
- **`useRef`**：① 拿真实 DOM 节点（如 ECharts 容器 `div`、聚焦输入框）；② 存“改了不需要重渲染”的跨渲染变量（如定时器 ID）；
- **`useMemo` / `useCallback`**：只在**真的存在昂贵计算**或**传给 `React.memo` 子组件防无效重绘**时才加，别满篇无脑套！（React 19 生态的 React Compiler 也正在逐步自动化这一步。）

**5 分钟练习**：区分 `useState` 和 `useRef` 各自改值时会不会触发页面重渲染。
<details>
<summary>自测：在 React 组件里挂载 ECharts 实例的 DOM 容器引用该用 `useState` 还是 `useRef`？</summary>
`useRef<HTMLDivElement>(null)`。
</details>
### 第 6 课：React 19 新亮点速览（`useActionState` / 表单 / 乐观更新）`【进阶精通】`
React 19 大幅简化了以前繁琐的表单提交与异步状态：`useActionState`（一键管理提交中/结果/错误）、`useOptimistic`（先秒改 UI 再等后端确认，失败自动回滚！）、`<title>`/`<meta>` 原生提升到 `<head>`、无需再手动写 `forwardRef`！*(注：具体 API 签名以 React 官方最新文档为准。)*

**5 分钟练习**：用“点赞按钮先变红再等接口返回”解释什么是“乐观更新（Optimistic UI）”。
<details>
<summary>自测：使用 `useOptimistic` 时如果后端接口意外返回 500 失败了，界面应该怎样？</summary>
自动回滚恢复到操作前的真实服务端状态并给出友好错误提示。
</details>
### 第 7 课：全局状态选型（Context / Zustand / TanStack Query）`【核心必学】`
**黄金现代分工（别再上来啃晦涩老 Redux！）：**
- **服务端异步缓存数据**（接口列表/详情/自动重试/分页/去重）→ **`TanStack Query`（React Query）**！
- **极简纯客户端全局状态**（主题/侧边栏/登录态 UI）→ **`Zustand`**（10 行代码搞定，吊打旧样板！）
- **极低频配置**（语言/主题）→ `React Context`。

**5 分钟练习**：判断“后端商品列表数据”应该手塞进 Zustand/Redux 还是交给 TanStack Query 管理缓存。
<details>
<summary>自测：为什么不建议把所有高频变化的状态都塞进同一个巨大的 React Context 里？</summary>
Context 值一变，所有消费它的子组件都会整体触发重渲染，易引发性能卡顿。
</details>
### 第 8 课：表单与校验（React Hook Form + Zod）`【核心必学】`
用 **Zod** 写一份 Schema 同时生成 **TS 静态类型 + 运行时前后端共用校验规则**，配 React Hook Form 实现非受控高性能表单校验！

**5 分钟练习**：列出把 Zod Schema 同时给前端表单和后端 API 校验复用的好处。
<details>
<summary>自测：为什么 TS 编译期类型不能替代 Zod 运行时表单/接口校验？</summary>
TS 类型打包进浏览器后会被彻底擦除，拦不住用户输入错误或后端脏数据。
</details>
## 阶段二：Next.js App Router 全栈实战（第 9–17 课）

### 第 9 课：为什么 React 生态要套一层 Next.js？`【零基础必修】`
纯 React SPA 只有一份空 `<div id="root"></div>`——**SEO 差、首屏白屏慢、还得自己搭后端 API**。**Next.js**（App Router）给你补齐：**服务端渲染 SSR / 静态生成 SSG、文件即路由、API Route Handlers、图片/字体优化与 SEO 友好！**

**5 分钟练习**：对比“内部管理后台”和“面向谷歌/百度搜索的博客电商官网”哪个更需要 SSR/SSG。
<details>
<summary>自测：纯客户端渲染 SPA 网页的 HTML 源码刚返回时里边往往只有什么？</summary>
几乎只有空壳挂载节点和 `<script>` 标签，要等 JS 下载执行完才画出正文。
</details>
### 第 10 课：App Router 文件约定（`layout` / `page` / `loading` / `error`）`【核心必学】`
目录即路由：`app/courses/[slug]/page.tsx` 就是 `/courses/:slug`！内置 4 件套：`layout.tsx`（共享顶栏侧栏不销毁！）、`page.tsx`（正文）、`loading.tsx`（自动骨架屏）、`error.tsx`（局部错误兜底边界）。

**5 分钟练习**：设计一个含首页、课程详情页、仪表盘页面的 `app/` 目录树。
<details>
<summary>自测：切换同一 `layout.tsx` 下的两个子页面时，导航栏状态会被销毁重建吗？</summary>
不会，`layout` 在导航间保持挂载，只替换子页面区域。
</details>
### 第 11 课：RSC 服务端组件 vs `"use client"` 客户端组件`【核心必学】`
**Next.js 最容易把新手绕晕的黄金边界**：
- **默认全都是 Server Component（服务端组件）**：在服务器上跑，**可直接安全查数据库/读服务端密钥，且零 JS 发到浏览器！**（不能用 `useState`、`onClick`、`window`）；
- **只有需要交互事件、状态、浏览器 API 或 ECharts 时**，才在**最叶子组件**顶部加 **`"use client"`**！

> ⚠️ **安全铁律**：永远别在顶层 `layout.tsx` 乱加 `"use client"`——那会把整页变成客户端包且丧失 RSC 性能优势；**密钥变量绝不加 `NEXT_PUBLIC_` 前缀！**

**5 分钟练习**：判断“读取 DB 课程列表”与“点击点赞按钮”各自该放 Server 还是 Client 组件。
<details>
<summary>自测：在组件里直接调用 `window.localStorage` 或 `echarts.init` 时忘了加 `"use client"` 会报什么错？</summary>
服务端渲染阶段找不到 `window` 或报错“Hooks/浏览器 API 只能在客户端组件中使用”。
</details>
### 第 12 课：数据获取、缓存策略与 Server Actions`【核心必学】`
Server Component 直接 `await fetch(...)` 或直接调 ORM；写表单提交可用 **Server Actions**（`"use server"` 函数，本质是自动暴露的 HTTP POST 端点！）。
> ⚠️ **安全红线**：每个 Server Action 都可以被外部直接构造请求调用！**内部必须重新校验当前用户登录态、资源归属权和 Zod 入参！**

**5 分钟练习**：牢记——`"use server"` 不是魔法私密函数，必须当作公开 API 端点做鉴权与校验！
<details>
<summary>自测：Next.js 的 `Server Action` 执行前最易被新手遗漏的安全动作是什么？</summary>
用户身份鉴权、权限归属检查与入参运行时校验（如 Zod）。
</details>
### 第 13 课：Route Handlers（写 REST API 与 AI 流式 SSE）`【核心必学】`
在 `app/api/chat/route.ts` 导出 `export async function POST(req: Request)` 即可编写标准后端接口，还能直接用 `ReadableStream` 返回 **AI 大模型打字机流式 SSE 响应**（安全保管 `OPENAI_API_KEY` 在服务端！）。

**5 分钟练习**：画出“浏览器 → Next.js `/api/chat` → 读服务端环境变量 → 调大模型 → 流式吐回浏览器”的链路。
<details>
<summary>自测：为什么调用付费大模型 API 应该走 Next.js `/api/chat` 而不是在客户端组件里直接 `fetch` 官方接口？</summary>
避免 API Key 暴露在浏览器 Network 面板被别人一键偷走刷爆账单。
</details>
### 第 14 课：SEO 元数据、`sitemap` 与性能优化（`next/image`）`【核心必学】`
导出 `export const metadata`（或动态 `generateMetadata`）自动生成 `<title>`、Open Graph 分享图；用 `<Image />` 自动转 WebP、懒加载与防页面抖动（CLS）；用 `dynamic(..., { ssr: false })` 懒加载重型图表或富文本编辑器。

**5 分钟练习**：检查一张不写宽高比例的大图加载时为什么会让下面的文字突然往下“跳”一截（CLS 布局偏移）。
<details>
<summary>自测：把重型 ECharts 图表或只跑浏览器的组件做按需引入时常用哪种选项？</summary>
`next/dynamic` 并设置 `{ ssr: false }`。
</details>
### 第 15 课：连接数据库（Prisma / Drizzle ORM + PostgreSQL）`【进阶精通】`
现代全栈黄金搭档：**Drizzle ORM / Prisma + PostgreSQL**（衔接 **[PostgreSQL 70 课](../postgresql-course/postgresql_complete_course.html)**），配合连接池防止 Serverless 环境打爆数据库最大连接数！

**5 分钟练习**：了解 Serverless/Edge 函数高频冷启动为什么需要数据库池化器（如 PgBouncer）。
<details>
<summary>自测：直接把 Prisma/Drizzle 实例放进组件每次请求都 `new PrismaClient()` 会有什么灾难？</summary>
开发期热重载和并发下迅速耗尽数据库最大连接数报错。
</details>
### 第 16 课：鉴权与中间件安全（注意别只靠 `middleware`！）`【进阶精通】`
现代安全铁律：Cookie 设 `HttpOnly` + `Secure` + `SameSite=Lax`；**`middleware` 只做粗粒度跳转优化，真安全鉴权必须在每个敏感 Server Action / Route Handler / DB 查询处二次校验！**（防绕过漏洞！）

**5 分钟练习**：回想 JavaWeb / Vue 课里的同一条金律——**“永远不要只依赖前端/入口跳转层做唯一权限门锁！”**
<details>
<summary>自测：在 Next.js 里把加密密钥写进 `NEXT_PUBLIC_SECRET` 会发生什么？</summary>
打包时会明文内联进客户端公开 JS，所有人打开 F12 都能看见！
</details>
### 第 17 课：部署上线（Vercel / Docker `standalone` + Nginx）`【核心必学】`
- 快速上线：Vercel 托管（注意免费/商业条款与海外节点延迟）；
- 自托管/国内服务器：在 `next.config` 开 **`output: 'standalone'`**，配合多阶段 Docker 镜像体积骤降，前端挂 Nginx 反向代理 HTTPS！

**5 分钟练习**：记住开启 `output: 'standalone'` 可以极大瘦身 Docker 部署镜像。
<details>
<summary>自测：如果 Next.js 应用部署到自建 Linux Docker，需要把本地 `.env.local` 打包进镜像吗？</summary>
绝对不要！环境变量应通过运行期 `docker compose` / K8s Secret 注入。
</details>
## 阶段三：ECharts 数据可视化与看板实战（第 18–22 课）

### 第 18 课：ECharts 核心架构与在 React 中的正确挂载`【核心必学】`
**生命周期 4 步铁律（不漏内存泄漏！）**：
1. 在 `useRef` 容器上调用 `const chart = echarts.init(domRef.current)`；
2. 监听窗口/容器尺寸变化（**推荐 `ResizeObserver`！**）调用 `chart.resize()`；
3. 数据变化时调用 **`chart.setOption(option, { notMerge: false })`**；
4. 组件卸载清理函数里**必调 `observer.disconnect(); chart.dispose();`！**

**5 分钟练习**：写出 React 挂载 ECharts 并防缩放变形和内存泄漏的 4 步生命周期。
<details>
<summary>自测：组件反复切换路由卸载时忘了调用 `chart.dispose()` 会怎样？</summary>
Canvas 与事件监听器持续泄漏，内存一路上涨且可能报错 DOM 已销毁。
</details>
### 第 19 课：选对图表类型（别乱用 3D 炫酷饼图！）`【核心必学】`
- **看时间趋势** → 折线图 / 面积图；
- **比类别大小** → 柱状图 / 条形图（**超过 7 类改横排条形图！**）；
- **看占比** → 饼图 / 环形图（**分类超过 5 个别用饼图！**）；
- **看两变量相关性** → 散点图；
- **看转化流失** → 漏斗图；
- **看分布密度** → 热力图。

**5 分钟练习**：纠错——想对比 18 个省份的年度销售额，该用“18 块彩色的饼图”还是“按高低排序的水平条形图”？
<details>
<summary>自测：为什么数据可视化专家强烈反对给普通业务汇报用“3D 倾斜饼图”？</summary>
透视角度严重扭曲人眼对面积大小的判断，导致误导决策！
</details>
### 第 20 课：交互联动、按需引入瘦身与空态兜底`【核心必学】`
**别一把梭 `import * as echarts from 'echarts'`（瞬间胖 1 MB！）：** 使用 **`echarts/core` 按需引入**只用用到的图表与渲染器（Canvas/SVG）！配 `tooltip` 格式化单位、图例筛选、点击事件下钻与“暂无数据”友好空态。

**5 分钟练习**：了解 `echarts` 按需引入通常能把首屏图表包体积缩减超过一半。
<details>
<summary>自测：图表数据量高达 10 万个折线点导致浏览器卡死时，ECharts 有什么开箱优化参数？</summary>
开启采样降频（`sampling: 'lttb'`）或 `large: true` 大数据模式。
</details>
### 第 21 课：响应式数据大屏与暗黑主题切换`【进阶精通】`
用统一语义色板切换 Light / Dark 主题（背景、坐标轴线、文字对比度、tooltip 配色同步！）；大屏适配优先结合 CSS Grid + `ResizeObserver`，少用粗暴写死 `transform: scale()` 导致文字模糊鼠标偏移。

**5 分钟练习**：检查深色大屏看板上的坐标轴辅助文字是否满足基础对比度可读要求。
<details>
<summary>自测：同一个看板从浅色切到深色主题，只改网页背景色不改 ECharts 文字色会怎样？</summary>
坐标轴标签黑字融进深色背景彻底看不见！必须同步更新 option 或重新应用 dark 主题。
</details>
### 第 22 课：AI 协作画 ECharts 与审查检查点`【核心必学】`
把 **“字段名 + 样例 3 行 + 希望回答的业务问题 + 深浅色主题”** 喂给 AI，让它吐 `option` JSON，你重点核查 3 处：① X/Y 轴单位与百分比是否除错（防 `0.15` 直接显示成 `0.15%`！）；② 是否按需引入和 `dispose()` 清理；③ 无数据时有没有友好占位。

**5 分钟练习**：检查一段模拟接口数据为 `[]` 空数组时，你的图表区域长什么样。
<details>
<summary>自测：后端返回销售额数组里掺了 `null` 缺值，折线图应该怎么优雅处理？</summary>
明确设置 `connectNulls` 行为并配 tooltip 说明“当日无数据”，切勿悄悄当 `0` 误导业务！
</details>
## 阶段四：性能、生态与求职（第 23–24 课）

### 第 23 课：React / Next.js 高频面试 8 问`【求职考证】`
重点吃透：Virtual DOM 与 Fiber 调和思想、Key 的作用（**别用 index!**）、`useEffect` 依赖与清理、受控 vs 非受控表单、RSC 服务端组件 vs Client 组件边界、Next.js 缓存与 Server Action 安全、ECharts 内存泄漏与大数据优化、Vue 3 vs React 理性对比！

**5 分钟练习**：不看稿用 40 秒讲透 React 服务端组件（RSC）和传统 SSR 的差异。
<details>
<summary>自测：React 的 `useState` 批处理更新（Automatic Batching）有什么好处？</summary>
同一事件里连续调用多次 `setState` 会合并成 1 次统一重渲染，避免无意义性能浪费。
</details>
### 第 24 课：毕业实战：个人学习/业务数据全栈看板`【求职考证】`
用 **Next.js App Router + TypeScript + Zustand/TanStack Query + ECharts + PostgreSQL** 做出 **《全栈任务与学习数据分析看板》**：支持筛选下钻、浅深色切换、导出 CSV、Zod 校验、Server Action 鉴权与 `standalone` Docker 部署！（可先对照本仓库 **[TaskHub 全栈毕业项目](../../projects/taskhub-fullstack/README.md)** 体验后端 + 前端 + 测试完整闭环！）

**5 分钟练习**：列出你看板上准备放的 3 张图表（如：趋势折线图 + 分类条形图 + 完成率环形图）。
<details>
<summary>自测：作品集看板如果全是假死写的写死数组，怎么让它更有求职含金量？</summary>
接上真实 SQLite/Postgres 数据库、CRUD 增删改后图表实时联动更新，并补上 E2E/接口校验测试！
</details>
## 附录

### 附录 A：Vue 3 ↔ React 19 概念速查对照
| 概念 | Vue 3 | React 19 |
| :--- | :--- | :--- |
| 组件状态 | `ref()` | `useState()` |
| 衍生缓存 | `computed()` | 直接算 / `useMemo()` |
| 副作用清理 | `watch` / `onUnmounted` | `useEffect` + 返回清理函数 |
| DOM 引用 | `ref="el"` | `useRef()` |
| 轻量全局状态 | Pinia | Zustand / Context |
| 全栈框架 | Nuxt | Next.js |

### 附录 B：ECharts 与 React 避坑 Checklist
- [ ] 容器外层有明确高度（如 `height: 320px`），否则图表高 0 看不见！
- [ ] `useEffect` 返回清理函数调 `dispose()` + `ResizeObserver.disconnect()`
- [ ] 大包生产启用 `echarts/core` 按需引入
- [ ] 切换深浅色主题同步更新坐标轴与 tooltip 文字色

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. React `useEffect` 80% 都是滥用！**能直接渲染期算出来的派生值别放 `useEffect + setState`**；发数据请求优先用 **TanStack Query** 管缓存/重试/竞争态取消！
2. Next.js App Router 最大安全坑：**绝不要在 `'use client'` 组件或传给客户端的 Props 里泄露服务端数据库密钥/私密字段**；务必在 Server Action 内重新校验用户权限！
3. ECharts 页面销毁/切换路由必调 `chart.dispose()` 并防抖监听 `ResizeObserver`，否则切 10 次页面内存暴涨且图表变形。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：`useEffect` 漏依赖出旧闭包 Bug 或无限死循环发请求、Next.js 把服务端秘钥误写进 `'use client'` 组件泄露、ECharts 销毁不 `dispose()` 占满内存。救火顺序：① 严格遵守 ESLint hooks 规则不乱关警告；② 查浏览器 Network 与组件渲染次数定位死循环；③ 图表组件在清理函数里 `chart.dispose()` + `ResizeObserver` 断开。

### 三、随身工具箱与老手组合口诀
- React DevTools Profiler（高亮是谁引发了无意义整页重渲染）
- TanStack Query Devtools（透视请求缓存新鲜度与后台刷新）
- Next Bundle Analyzer（把巨型第三方包拆成按需动态导入）

> **组合用法口诀**：优先 Server Components 拉数据并保持秘钥仅在服务端 → React 19 `useEffect` 只干外部同步不派生状态 → 交互图表配空态/错误态/尺寸自适应。

### 四、「一招验真」带徒弟自检
- **通关动作**：写一个带窗口缩放监听和 `ResizeObserver` 的 ECharts 封装组件，反复切路由 5 次验证控制台零报错、容器不拉伸且实例已销毁。
