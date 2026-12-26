# Vue 3 工程化与求职实战（配合独立 TypeScript 课）

> **官方下载、环境安装与权威文档直链**（适配基线：`TypeScript 5 · Vue 3` · 核验 `2026-12`）：[Node.js 官网](https://nodejs.org/en/download) · [VS Code 官网](https://code.visualstudio.com/download) · [Git 官网](https://git-scm.com/downloads)  
> *安全提示：一律从上方 `https://` 官网或官方 GitHub Releases 下载，拒绝第三方高速下载站与破解包；安装路径避免中文与空格，版本参数以官方最新文档为准。*

> **拆分导航**：本课聚焦 **Vue 3 工程化、组合式 API、Pinia / Router 与后台项目实战**。TypeScript 类型系统与类型体操已独立为姊妹课 [《TypeScript 零基础到类型体操与工程实战》](../typescript-language-course/TypeScript零基础到类型体操与工程实战教程.html)，建议先学或配合查阅。

**TypeScript** 给狂野的 JavaScript 戴上了“编译期安全头盔”；**Vue 3** 是国内中小型企业与全栈开发最普及的渐进式前端框架。掌握两者组合，你就能独立交付企业级管理后台、门户与全栈前端！

> **前置建议**：若对原生 DOM、ES6 箭头函数、`Promise`/`fetch` 还不熟，请先看 **[HTML/CSS/JS 前端底座（26 课）](../html-css-js-foundation/HTML_CSS_JS_零基础到实战教程.html)**。

## 阶段一：TypeScript 实用核心（拒绝炫技体操，第 1–7 课）

### 第 1 课：为什么现代项目几乎全转 TypeScript 了？`【零基础必修】`
JS 像摸黑开车——变量拼错字段名要等用户点了那个按钮才当场报错崩溃；TS 在你敲代码时就把红线画出来！记住：**浏览器不直接跑 TS，构建时会被擦除类型转回纯 JS。**

**5 分钟练习**：用一句话解释 TS 能不能提升网页运行时速度（提示：不能，它主要消灭写错与重构风险）。
<details>
<summary>自测：TS 的类型检查发生在编译期还是浏览器运行时？</summary>
编译期（开发与构建阶段）；运行时类型信息已被擦除。
</details>
### 第 2 课：基础类型、联合类型与远离 `any``【核心必学】`
掌握 `string`、`number`、`boolean`、`string[]`、联合类型 `"idle" | "loading" | "error"`。**遇事不确定类型用 `unknown`（逼你先收窄类型），绝不要满屏写 `any`（那叫 `AnyScript`，白装 TS 了！）**

**5 分钟练习**：定义一个状态联合类型 `Status` 并写一个处理函数。
<details>
<summary>自测：`any` 和 `unknown` 的核心区别是什么？</summary>
对 `any` 可随便调属性不报错；对 `unknown` 必须先做 `typeof`/判空收窄后才能安全使用。
</details>
### 第 3 课：`interface`、`type` 与可选/只读属性`【核心必学】`
```ts
export interface User {
  readonly id: number;
  name: string;
  email?: string; // 可选属性
}
```
简单记忆：定义对象结构常用 `interface`；联合/元组/复杂组合常用 `type`。

**5 分钟练习**：给一个订单对象写带 `readonly id` 和可选备注的 TS 接口。
<details>
<summary>自测：`email?: string` 代表属性可能是 `string` 或什么？</summary>
`undefined`。
</details>
### 第 4 课：泛型（`<T>`）与高频实用工具类型`【核心必学】`
日常 90% 只用到 5 个内置工具类型：**`Partial<T>`**（全变可选，适合更新表单）、**`Pick<T, K>`**（挑字段）、**`Omit<T, K>`**（排除字段，如去掉密码）、**`Required<T>`**、**`Record<K, V>`**（字典）。泛型接口：`interface ApiResp<T> { code: number; data: T }`！

**5 分钟练习**：基于 `User` 用 `Omit<User, "id">` 定义创建用户的入参类型。
<details>
<summary>自测：更新用户资料时经常只传部分字段，用哪个内置工具类型最合适？</summary>
`Partial<User>`。
</details>
### 第 5 课：类型收窄（Type Narrowing）与判别联合`【核心必学】`
用 `if ("error" in res)`、`typeof x === "string"` 或 `switch (state.kind)` 让 TS 自动知道当前分支有哪些安全字段可用。

**5 分钟练习**：写一个同时接受 `string | number` 并统一格式化为字符串的函数。
<details>
<summary>自测：用判别联合（如 `{ ok: true; data: T } | { ok: false; err: string }`）有什么好处？</summary>
判断 `res.ok` 后无需强转类型断言，编译器自动精确推断另一半字段。
</details>
### 第 6 课：`tsconfig.json` 核心选项（开启 `strict: true`）`【核心必学】`
新项目**永远开启 `"strict": true`**（含 `strictNullChecks` 防空指针）。别在老项目盲目改完再骂报错多，新建项目从第一天严格最爽。

**5 分钟练习**：了解 `npm run build` 前先跑 `vue-tsc --noEmit` 做全量类型体检。
<details>
<summary>自测：Vite 默认打包速度极快，为什么发版前还要单独跑 `tsc` / `vue-tsc`？</summary>
Vite/esbuild 默认只转译语法丢弃类型，不做完整 TypeScript 类型检查。
</details>
### 第 7 课：TypeScript 高频误区与防过度体操`【核心必学】`
少用 `as Foo` 强行欺骗编译器（除非你刚通过校验库如 Zod 验证过数据！）；更不要花一周死钻 6 层嵌套条件类型体操——业务代码以**清晰易懂**为第一准则。

**5 分钟练习**：区分“运行期后端 JSON 校验”和“编译期 TS `interface`”。
<details>
<summary>自测：后端突然把 `price` 从数字改成了字符串，TS 接口能在浏览器里自动拦住吗？</summary>
不能！TS 编译后已消失，需要运行期校验（如 Zod / 契约测试）兜底。
</details>
## 阶段二：Vite + Vue 3 组合式 API（第 8–16 课）

### 第 8 课：Vite 创建 Vue 3 + TS 项目与目录结构`【零基础必修】`
`npm create vite@latest my-vue-app -- --template vue-ts` → `npm install` → `npm run dev`。认清 `src/main.ts`（入口）、`src/App.vue`（根组件）、`src/components/`（组件）、`src/views/`（页面）、`src/stores/`（状态）。

**5 分钟练习**：用一句大白话解释什么是单文件组件 `.vue`（`<script setup lang="ts">` + `<template>` + `<style scoped>`）。
<details>
<summary>自测：`<style scoped>` 的 `scoped` 起什么作用？</summary>
给样式自动加作用域属性，防止 A 组件的 `.title` 样式污染 B 组件。
</details>
### 第 9 课：响应式心脏：`ref()` vs `reactive()``【核心必学】`
新手防晕口诀：**拿不准全用 `ref()`！**（JS 里读写记得 `.value`，`<template>` 里自动解包不用 `.value`。）`reactive()` 解构会**丢失响应式**，容易踩坑！

**5 分钟练习**：用 `ref(0)` 和 `<button @click="count++">` 写最小计数器。
<details>
<summary>自测：`const { name } = reactive({ name: "A" })` 为什么改了原对象界面不更新？</summary>
解构基本类型字段拷贝了普通值，断开了响应式 Proxy 追踪（应使用 `toRefs` 或直接用 `ref`）。
</details>
### 第 10 课：模板指令全家桶（`v-if` / `v-show` / `v-for` / `v-model`）`【核心必学】`
- `v-if` 真销毁重建（适合不常切换）；`v-show` 只改 `display: none`（适合频繁显隐）；
- **`v-for` 必绑唯一稳定 `:key="item.id"`**（**别用数组下标 `index` 做可增删排序列表的 key！**）；
- **绝不要把 `v-if` 和 `v-for` 写在同一标签上！**（先用 `computed` 过滤！）

**5 分钟练习**：写出先用 `computed` 过滤已完成项再用 `v-for` 渲染的代码。
<details>
<summary>自测：可删除列表用 `:key="index"` 会造成什么 Bug？</summary>
删除中间一项后，Vue 复用旧 DOM 节点，导致输入框草稿或勾选状态错位到下一行。
</details>
### 第 11 课：`computed`（计算属性）vs `watch`（侦听器）`【核心必学】`
- **能用 `computed` 推导的绝不用 `watch`！** `computed` 有缓存，依赖不变不重算（如购物车总价）；
- **`watch` 专门干“副作用”**（如关键词变了发 HTTP 搜索、主题变了存 `localStorage`）。

**5 分钟练习**：区分“计算折后总价”和“搜索词变化后发请求”各用谁。
<details>
<summary>自测：`computed` 和普通函数在模板里调用 3 次有什么区别？</summary>
`computed` 依赖未变时直接读缓存只算 1 次；普通函数每次渲染都会重算 3 次。
</details>
### 第 12 课：组件通信（`defineProps` / `defineEmits` / `v-model`）`【核心必学】`
记住**单向数据流**：爸爸通过 `props` 把数据传给儿子，**儿子绝不直接改 `props`！** 而是用 `emit("update", newVal)` 汇报让爸爸改。

```vue
<script setup lang="ts">
const props = defineProps<{ title: string; done?: boolean }>();
const emit = defineEmits<{ (e: "toggle"): void }>();
</script>
```

**5 分钟练习**：设计一个可复用的 `<TodoItem>` 子组件 props 与 emit 契约。
<details>
<summary>自测：为什么子组件不能直接写 `props.count++`？</summary>
违背单向数据流，会让数据来源不可追踪并被 Vue 发出警告/覆盖。
</details>
### 第 13 课：插槽（Slot）与组件封装美学`【核心必学】`
用默认插槽 `<slot />`、具名插槽 `<template #header>` 与作用域插槽封装 `<BaseModal>`、`<DataCard>` 等高复用壳子，别往一个组件里塞 40 个 `props` 配置项！

**5 分钟练习**：设计一个含标题区、内容区和底部按钮区的 `<BaseModal>` 插槽骨架。
<details>
<summary>自测：封装通用卡片组件时用插槽比传 HTML 字符串安全在哪？</summary>
保留响应式、组件事件和模板自动转义防 XSS。
</details>
### 第 14 课：生命周期与资源清理（防内存泄漏）`【核心必学】`
组合式常用：`onMounted`（DOM 就绪后发首屏请求/初始化图表）、`onUnmounted`（**必须清掉 `setInterval`、全局 `window` 事件监听和 WebSocket！**）。

**5 分钟练习**：写出挂载监听 `resize` 并在卸载时 `removeEventListener` 的成对代码。
<details>
<summary>自测：组件卸载时忘了 `clearInterval` 会导致什么后果？</summary>
每次进出页面都多出一个后台幽灵定时器，越跑越卡甚至报错。
</details>
### 第 15 课：Composable 组合式函数（`useXxx` 复用逻辑）`【核心必学】`
Vue 3 最大的亮点：把“防抖搜索”、“倒计时”、“深浅色切换”、“分页加载”抽成 `src/composables/useDebounce.ts` 纯函数，在任意组件一行调用，彻底告别 Vue 2 时代容易撞名的 Mixins！

**5 分钟练习**：写出一个 `useCounter(initial = 0)` 的 TS 签名。
<details>
<summary>自测：组合式函数按社区约定通常以什么前缀命名？</summary>
`use`（如 `useAuth`、`useTable`）。
</details>
### 第 16 课：告别 Vue 2 老教材误导`【零基础必修】`
看到仍在教 `data() { return {} }`、`mixins`、`Vuex`、`Vue CLI (webpack)`、`eventBus` 的新课程，心里亮红灯：**维护老项目需要看懂，新项目一律上 `script setup` + `Pinia` + `Vite`！**

**5 分钟练习**：列出 Vue 2 → Vue 3 三大现代替代（Options → Composition+`<script setup>`，Vuex → Pinia，Webpack/Vue CLI → Vite）。
<details>
<summary>自测：Vue 3 中组件还支持写 `template` 多根节点吗？</summary>
支持（Fragments 片段特性）。
</details>
## 阶段三：路由、状态、请求封装与上线（第 17–24 课）

### 第 17 课：Vue Router 路由、懒加载与守卫`【核心必学】`
动态导入 `component: () => import('@/views/AboutView.vue')` 实现按需分包提速！用 `router.beforeEach` 做前端页面跳转登录检查——**但记住：前端路由守卫只是防误跳体验优化，真权限永远由后端校验！**

**5 分钟练习**：写出未登录访问需认证页面时重定向到 `/login?redirect=...` 的伪代码。
<details>
<summary>自测：为什么路由切换用 `history` 模式部署到 Nginx 后刷新子路径会报 404？</summary>
Nginx 以为要找磁盘上同名文件；需配 `try_files $uri $uri/ /index.html;` 回退。
</details>
### 第 18 课：Pinia 全局状态管理（比 Vuex 简单 5 倍）`【核心必学】`
**只有真正跨多个不相邻页面共享的数据**（当前用户、购物车、全局主题）才放进 Pinia！局部筛选条件乖乖留在组件里。解构 Store 保持响应式必用 **`storeToRefs(store)`**！

**5 分钟练习**：区分“弹窗开关状态”与“当前登录用户信息”哪个适合进 Pinia。
<details>
<summary>自测：直接 `const { user } = useAuthStore()` 为什么会丢失响应式？</summary>
解构切断了代理追踪；应写 `const { user } = storeToRefs(useAuthStore())`（函数 action 直接解构即可）。
</details>
### 第 19 课：Axios 封装、拦截器与 TS 响应类型`【核心必学】`
集中管理 `baseURL`（读 `import.meta.env.VITE_API_BASE`）、`timeout`、请求拦截器自动附 Token、响应拦截器统一处理 `401` 跳登录与友好错误提示。

> ⚠️ **安全铁律**：**任何 `VITE_` 开头的环境变量最终都会被打包进浏览器公开 JS！** 绝不能把私钥、数据库密码或大模型 API Key 放进 `VITE_*`！

**5 分钟练习**：解释为什么 `VITE_OPENAI_API_KEY` 放在前端项目里等于把银行卡密码贴在公告栏。
<details>
<summary>自测：前端想调用付费 AI 模型接口，正规架构应该怎么走？</summary>
前端发给**你自己的后端**，由后端安全保管 API Key 转发请求并做鉴权与限流。
</details>
### 第 20 课：表单校验与中后台常见组件套路`【核心必学】`
熟悉“列表页三件套”：查询筛选栏（防抖/重置）+ 分页表格（Loading/空态/错误态三态齐全！）+ 新增编辑抽屉/弹窗。UI 库按需选 Element Plus / Ant Design Vue / Naive UI 之一精通即可。

**5 分钟练习**：检查一个列表页除了“有数据”外，还必须设计哪 3 种界面状态？
<details>
<summary>自测：除了正常数据态，优质列表页还必须补齐哪三态？</summary>
加载中（Loading）、空数据（Empty）与请求失败可重试（Error）。
</details>
### 第 21 课：前端性能优化实战`【进阶精通】`
1. 路由与重型弹窗异步懒加载；2. 图片压缩 WebP + `loading="lazy"`；3. 大列表（>1000 行）虚拟滚动；4. `shallowRef` 优化只读大表格；5. 打包分析查看哪个依赖把包撑胖。

**5 分钟练习**：列举 2 个能在 10 分钟内立竿见影缩小首屏体积的手段。
<details>
<summary>自测：为什么只是把一个日期格式工具 `moment` 换成 `dayjs` 或原生 `Intl` 能省下上百 KB？</summary>
按需轻量化，避免把全语言包一起塞进首屏 JS。
</details>
### 第 22 课：单元测试（Vitest）与代码规范（ESLint）`【核心必学】`
Vite 生态原生搭档 **Vitest**（配置极简、速度飞快），测核心工具函数、Composable 与关键组件交互，发版前形成 `typecheck → lint → test → build` 自动流水线。

**5 分钟练习**：写出发版前建议执行的 4 条 CI 检查顺序。
<details>
<summary>自测：`vue-tsc --noEmit` 在这条流水线里的作用是什么？</summary>
只做全量 TS + `.vue` 模板类型检查，不生成垃圾文件。
</details>
### 第 23 课：构建部署（Nginx / 静态托管 / 环境变量）`【核心必学】`
运行 `npm run build` 生成纯静态 `dist/` 目录，交给 **[Nginx](../nginx-zero-to-job/Nginx_从零到求职完整教程.html)** 配 gzip/brotli、静态长缓存、`index.html` 不缓存、`try_files` 兜底及 `/api/` 反向代理。

**5 分钟练习**：解释为什么 `assets/app.abc123.js`（带 Hash）可以长缓存 1 年，而 `index.html` 不能长缓存。
<details>
<summary>自测：如果把 `index.html` 设成强缓存 1 年，你发新版上线后老用户会怎样？</summary>
浏览器一直读旧 `index.html` 请求旧 Hash JS，看不到新功能甚至报错白屏。
</details>
### 第 24 课：毕业实战：权限管理后台 / 知识卡片工作台`【求职考证】`
完成 **《Vue 3 + TS 学习任务/订单管理后台》**：登录鉴权 + 动态菜单/按钮级显隐 + Pinia + Axios 拦截 + 分页筛选导出 + 暗黑模式 + `vue-tsc` 零报错 + Nginx 部署说明（可对接本项目 Node.js / Spring Boot / Go / FastAPI 任意后端！）。

**5 分钟练习**：画出你准备对接的后端接口路径清单与 3 个核心页面。
<details>
<summary>自测：面试问“Vue 3 按钮权限做了 `v-permission` 指令就安全了吗？”怎么答？</summary>
不安全！前端只负责界面显隐体验，真安全必须由后端每个接口校验权限。
</details>
## 附录

### 附录 A：TS 工具类型速查
| 工具 | 作用 |
| :--- | :--- |
| `Partial<T>` | 所有属性变可选 |
| `Required<T>` | 所有属性变必填 |
| `Pick<T, "a" \| "b">` | 挑选指定字段 |
| `Omit<T, "pwd">` | 剔除指定字段 |
| `Record<string, number>` | 键值字典类型 |

### 附录 B：Vue 3 高频报错急救
| 现象 | 原因 | 解法 |
| :--- | :--- | :--- |
| 改了 `ref` 数据界面不动 | 忘了写 `.value` 或解构了 `reactive` | 脚本里读写 `.value`，用 `storeToRefs` |
| 子路径刷新 404 | 生产 Nginx 缺回退规则 | 加 `try_files $uri $uri/ /index.html;` |
| 打包时报 TS 错但 `dev` 没事 | `dev` 不阻断全量类型检查 | 本地多跑 `vue-tsc --noEmit` |

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. Vue 3 `reactive()` 最大坑：**直接解构 `const { count } = state` 或整对象重赋值 `state = newObj` 会直接丢掉响应式！** 用 `toRefs()` 或优先统一使用 `ref()`！
2. 列表 `v-for` 绝不要拿数组下标 `index` 当 `:key`（增删排序必导致输入框状态错乱！），用唯一稳定业务 ID。
3. 计算派生状态用 `computed`（带缓存！），只在发请求/存本地等**副作用**时用 `watch`，且组件卸载前别忘清理 `setInterval` 和 `addEventListener`。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：解构 `reactive` 对象丢失响应式导致视图死不更新、组件销毁忘清定时器/事件监听内存泄漏、`v-for` 拿数组索引 `index` 当 `key` 删元素状态错位。救火顺序：① 解构用 `storeToRefs` / `toRefs` 或统一用 `ref`；② 副作用在 `onUnmounted` 清理；③ `v-for` 的 `key` 改唯一业务 ID。

### 三、随身工具箱与老手组合口诀
- Vue Devtools（浏览器实时透视 Pinia 状态、组件树与触发渲染耗时）
- vue-tsc（CI 里强制做 `.vue` 单文件组件完整 TS 类型检查）
- Vite Bundle Visualizer（一眼抓出把打包体积撑爆的大依赖包）

> **组合用法口诀**：`<script setup lang="ts">` + Pinia 管全局状态 → Vue DevTools 盯组件响应式与重渲染 → 路由懒加载 + 打包分析控首屏体积。

### 四、「一招验真」带徒弟自检
- **通关动作**：故意对一个 `reactive` 对象解构后再改值验证界面没变，然后改用 `toRefs` 修复；并证明列表删除首项时 `key=id` 不串输入框内容。
