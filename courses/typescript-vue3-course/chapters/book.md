# Vue 3 响应式、组件与工程化求职实战

> **一分钟学习坐标**
> - **现行基线**：以当前稳定 Vue 3、TypeScript 严格模式、Vite、Vue Router、Pinia 与 Axios 为主线。Vue 3 使用 Composition API 和基于 Proxy 的响应式系统；单文件组件优先 script setup + TypeScript，外部输入仍做运行时校验，Axios 拦截器集中处理认证/取消但不吞掉业务错误。
> - **主线范围**：Vue 3 渐进式架构 → Proxy 响应式依赖追踪 → ref 与 reactive 更新
> - **完成证据**：Network 只出现一个刷新请求，错误提示可定位，取消请求不会污染状态。
> - **边界提醒**：令牌不写入 localStorage 的未隔离共享脚本环境，优先受控 Cookie/内存与最小权限；严禁把后端授权只放在前端路由守卫。依赖、图标、字体和接口数据须合法授权，错误日志脱敏，禁止用 any 或内联 HTML 绕过类型与 XSS 防护。

> 官方文档直链（100% 离线正文只把链接作为参考，不加载外部资源）：[Vue 3 官方文档](https://vuejs.org/guide/introduction.html) · [Pinia 官方文档](https://pinia.vuejs.org/) · [Vue Router 官方文档](https://router.vuejs.org/guide/)
>
> 版本基线：`Vue 3 · TypeScript · Pinia · Vue Router`；前置建议：需先掌握 HTML/CSS、现代 JavaScript 与 TypeScript 核心。

Vue 3 的优势是渐进式接入、清晰的模板与组件模型，以及以 Proxy 为基础的响应式系统。

真正上线项目时，还要理解 `ref`/`reactive` 边界、派生值与副作用、资源清理、Pinia、Router 权限、请求竞态和性能证据。本课从零搭建到中后台交付，不把 TypeScript 基础语法当成本课主体。

**离线学习约定**：每课先完成最小闭环，再做边界与失败分支，最后保存可复测证据。正文中的代码、命令和结论均不依赖 CDN、在线字体或远程脚本。

## 阶段一：零基础 · 项目、模板与组件合同（第 1–6 课）

### 第 1 课：Vue 3 的渐进式模型与工程起点`【零基础必修】`

#### ① 痛点 / 画面感

原生 JS 写“点按钮数字 +1”时，你既要改变量 `count++`，又得亲自 `document.getElementById('num').innerText = count`。页面一旦有 10 个地方显示这个数字，漏改一处就不同步。

Vue 3 的心智只有一句话：**你只改数据，页面自动跟着变**。把数据和模板绑定后，框架自动追踪“谁用到了 `count`”，数字一改，页面立刻同步。

| 维度 | 原生 JS（手动改 DOM） | Vue 3 响应式（改数据驱动视图） |
| --- | --- | --- |
| 数字加 1 | `count++; el.textContent = count` | 只写 `count.value++` |
| 3 处同步显示 | 找 3 个节点逐个赋值 | 模板写 3 处 `{{ count }}`，自动全同步 |
| 出错排查 | 漏更新某个节点很难定位 | 只需盯 `count` 的来源和修改点 |

#### ② 最小可跑步骤

打开一个 Vue 3 + Vite 项目，把 `src/App.vue` 替换成下面这段 14 行计数器代码：

```vue
<script setup lang="ts">
import { ref } from 'vue'

// ref(0) 把普通数字 0 变成“响应式盒子”
const count = ref(0)
const add = () => {
  count.value++ // 脚本里改 .value，页面自动更新！
}
</script>

<template>
  <p>当前点击：{{ count }} 次</p>
  <button type="button" @click="add">点我 +1</button>
</template>
```

**③ 预期效果 / 输出**：
- **初始画面**：浏览器显示一行文字 `当前点击：0 次` 和一个按钮 `点我 +1`。
- **连点 2 下按钮后**：不用写任何 `querySelector`，文字自动变为 `当前点击：2 次`。
- **终端启动输出（运行 `npm run dev` 后）**：

```text
  VITE v6.x.x  ready in 320 ms

  ➜  Local:   http://localhost:5173/
```

**④ 新手最常踩的 2 个报错 / 坑**：
1. **脚本里忘了 `.value`**：写成 `count++` 会被 TS 报错 `Operator '++' cannot be applied to type 'Ref<number>'`；模板里写 `{{ count }}` 会自动解包，不用 `.value`，但 `<script>` 里必须写 `count.value++`。
2. **模板混写原生 DOM 赋值**：别用 `document.querySelector('p').innerText = ...` 去强改 Vue 管理的节点，下次响应式刷新会把它直接覆盖回去。

<!-- WIDGET:vue3_reactivity_lab -->

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 工程规范（选读）</summary>

Vue 的“渐进式”意味着它既能只挂载在旧网页的某个 `<div id="widget">` 局部区域，也能配合 Vue Router、Pinia 与 Vite 组成完整中后台单页应用。

Vue 3 推荐使用组合式 API（`<script setup lang="ts">`）组织逻辑，编译宏 `defineProps` / `defineEmits` 会在编译期生成运行时合同；初学者不必再用 Options API 的历史术语（`data`/`methods`/`this`）混淆当前项目。

**从零创建最小工程**：

```bash
npm create vite@latest my-vue-app -- --template vue-ts
cd my-vue-app
npm install
npm run dev
```

**标准 Vue 3 + Vite 工程目录结构**：

```text
my-vue-app/
├── package.json         # scripts（dev/build/type-check）与依赖清单
├── index.html           # 单页入口 HTML（含 <div id="app"></div>）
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

> **主流开发工具 / IDE**：推荐使用 **WebStorm** 或 **VS Code（Vue Official / ESLint / Prettier 扩展）**，**勿用系统记事本编写代码**。

</details>

**自测与复盘**：创建一个最小 Vue 3 + TS 项目，标出入口 `main.ts`、`App.vue`、`components/`、`router/` 与 `stores/` 的职责。
<details>
<summary>参考要点</summary>
入口负责挂载与插件，页面/组件负责界面与交互，状态/服务负责共享数据与 I/O；先有最小闭环再引入生态。
</details>

#### Vue 2 EOL 与 Vue 3 新项目边界

- Vue 2 已于 **2023-12-31 EOL（End of Life，生命周期结束）**，不再获得官方新特性、常规修复和安全维护支持。
- 本课讲 Vue 3，是因为新项目应使用 Vue 3 + TypeScript + Vite 的现代组合；看到旧教程里 `new Vue`、Vue 2 的 `defineProperty` 响应式或 `Vue.use` 依赖写法时，要先标注为迁移材料，不能直接复制到 2026 新工程里。

- 老项目迁移要先盘点：Vue 2 插件、Element UI、全局事件总线、混入、过滤器、私有 API 和依赖 Vue 2 的第三方包。 可以借助官方迁移工具与兼容层逐步验证，但兼容层只是过渡，不应成为永久新架构。
- 迁移验收至少包含路由鉴权、表单双向绑定、异步清理、SSR/构建产物和关键交互截图；具体迁移指南与 Vue 3 当前版本以 vuejs.org 为准。 Vue 2 的安全风险不能靠“先不动”消失，应把升级窗口、责任人和回滚方案写进项目计划。
### 第 2 课：模板语法、指令与稳定 key`【零基础必修】`
**一句话：做任务列表时，新手常随手写 :key="index"。**

#### ① 痛点 / 画面感

做任务列表时，新手常随手写 `:key="index"`。看起来一切正常，可只要你在第 1 行输入框打了字、然后把第 1 行删掉，第 2 行会“抢走”第 1 行的输入草稿或勾选框状态——画面瞬间错位！

原因很简单：下标 `index` 只是“座位号”，人走了座位号会重新排；稳定业务 `id` 才是“身份证号”，永远跟着那一条任务走。

#### ② 最小可跑步骤

写一个可增删的任务列表，用稳定 `item.id` 作为 `key`，并把条件渲染与循环拆开：

```vue
<script setup lang="ts">
import { ref } from 'vue'

interface Task { id: string; text: string }
const tasks = ref<Task[]>([
  { id: 't-101', text: '买牛奶' },
  { id: 't-102', text: '学 Vue 3' },
])
const removeTop = () => tasks.value.shift()
</script>

<template>
  <button type="button" @click="removeTop">删除第一项</button>
  <!-- ✅ v-if 放在外层，不与 v-for 挤在同一个标签上 -->
  <ul v-if="tasks.length > 0">
    <li v-for="item in tasks" :key="item.id">
      <input type="text" :placeholder="item.text" />
    </li>
  </ul>
  <p v-else>暂无任务</p>
</template>
```

**③ 预期效果 / 输出**：
- 在「买牛奶」旁输入框输入 `"低脂"`，再点击「删除第一项」。
- 因为用了 `:key="item.id"`，第一整行连同它的输入框 `"低脂"` 一起被移除，「学 Vue 3」的输入框依然保持空白不串行。
- 连续删光后，页面自动显示 `暂无任务`。

**④ 新手最常踩的 2 个报错 / 坑**：
1. **把 `v-if` 和 `v-for` 写在同一个标签**：Vue 3 中 `v-if` 优先级高于 `v-for`，写成 `<li v-for="x in list" v-if="x.show">` 会报 `Property 'x' does not exist`，应先用 `computed` 过滤或包一层 `<template v-for>`。
2. **用 `index` 或 `Math.random()` 当 `key`**：前者导致删/排时状态错位，后者让每次刷新都销毁重建整个 DOM（输入框打一个字就丢焦点）。

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 工程规范（选读）</summary>

- **常用指令速查**：`{{ }}` 文本插值（自动防 XSS 转义）、`:prop`（`v-bind`）、`@click`（`v-on`）、`v-model` 表单双向绑定、`v-if`（真正增删 DOM 节点）vs `v-show`（仅切换 CSS `display: none`）。
- **无副作用铁律**：模板表达式只在“渲染时读数据”，绝不在 `{{ list.sort() }}` 或 `:class` 里修改状态、发请求或调用随机函数。
- **高频切换选 `v-show`，低频/权限切换选 `v-if`**：比如 Tab 内容面板频繁来回切用 `v-show` 省去重复挂载开销；涉及未登录隐藏的敏感面板用 `v-if` 不生成 DOM。

</details>

**自测与复盘**：实现可增删排序的任务列表，用稳定 `id` 作 `key`，说明为什么 `index` key 会让勾选状态错位。
<details>
<summary>参考要点</summary>
模板表达状态到视图的声明关系；副作用留在脚本，列表身份由业务 `id` 决定，条件渲染和循环尽量分层。
</details>
### 第 3 课：组件通信：Props、Emits 与 v-model 合同`【零基础必修】`
**一句话：组件通信：Props、Emits 与 v-model 合同。**

#### ① 痛点 / 画面感

如果子组件直接改父组件传下来的 `props.enabled = true`，画面虽然可能侥幸变一下，但一旦 5 个子组件同时改同一个对象，根本查不到是谁改坏的，Vue 控制台也会直接红字警告！

正确心智是**单向数据流**：父组件发数据（`props`），子组件想修改时发消息申请（`emit`），由父组件拍板更新。

#### ② 最小可跑步骤

写一个支持 `v-model` 与 `disabled` 的开关组件（Vue 3.4+ 可直接用 `defineModel` 或显式 `props + emits`）：

```vue
<!-- SwitchBtn.vue：子组件只管收数据和发请求 -->
<script setup lang="ts">
const props = defineProps<{ modelValue: boolean; disabled?: boolean }>()
const emit = defineEmits<{ (e: 'update:modelValue', next: boolean): void }>()

const toggle = () => {
  if (props.disabled) return
  emit('update:modelValue', !props.modelValue) // 请求父级更新，不直接改 props
}
</script>

<template>
  <button type="button" :disabled="disabled" @click="toggle">
    {{ modelValue ? '已开启' : '已关闭' }}
  </button>
</template>
```

**③ 预期效果 / 输出**：
- 父组件写 `<SwitchBtn v-model="isOpen" />`（等价于 `:model-value="isOpen" @update:model-value="isOpen = $event"`）。
- 初始显示 `已关闭`；点击后父级 `isOpen` 变为 `true`，按钮文字自动变为 `已开启`。
- 若父组件不更新 `isOpen`（例如权限不足拒绝切换），按钮画面会稳稳停留在 `已关闭`，状态永远由父级做主。

**④ 新手最常踩的 2 个报错 / 坑**：
1. **`[Vue warn]: Attempting to mutate prop "modelValue". Props are readonly.`**：直接在子组件里写了 `props.modelValue = !props.modelValue`。解决：改用 `emit('update:modelValue', ...)`。
2. **TS 类型漏传默认值或事件名拼错**：`update:modelValue` 少写一个字母时 `v-model` 点击完全没反应；用 `defineEmits<{ ... }>()` 让编辑器自动补全和拦截拼写错。

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 工程规范（选读）</summary>

- **Props 是只读输入合同**：用 `withDefaults(defineProps<...>(), { disabled: false })` 明确默认值与可选字段；不要传一个深层可变大对象让子组件偷偷改它的字段绕过单向数据流。
- **Vue 3.4+ `defineModel` 语法糖**：`const model = defineModel<boolean>({ required: true })` 会自动编译成 `modelValue` prop + `update:modelValue` emit，代码更精简，但底层合同完全一致。
- **跨多层不要盲目逐层透传**：超过 2–3 层考虑第 14 课的插槽组合或第 15 课的 `provide/inject`。

</details>

**自测与复盘**：写一个支持 `v-model` 的开关组件，验证父级拒绝更新时状态仍由父级决定，并处理 `disabled`。
<details>
<summary>参考要点</summary>
props 是输入合同，emit 是变更请求；单向数据流让状态来源可追踪，v-model 只是清晰的双向绑定语法糖。
</details>
### 第 4 课：生命周期与资源清理表`【零基础必修】`

常用钩子有 `onBeforeMount`/`onMounted`、`onBeforeUpdate`/`onUpdated`、`onBeforeUnmount`/`onUnmounted`，以及配合 `KeepAlive` 的 `onActivated`/`onDeactivated`。

核心铁律只有一条：**建立与释放必须成对**。请求、定时器、事件监听、`ResizeObserver`、Worker、图表和 WebSocket，都必须在对应的销毁或失活钩子里清理干净。

`KeepAlive` 下 `onDeactivated` 不等于卸载，页面恢复活性时是否重新请求数据要写明确，不能只依赖刷新浏览器。

```ts
import { onMounted, onUnmounted, ref } from 'vue'

const seconds = ref(0)
let timer: number | undefined

onMounted(() => {
  timer = window.setInterval(() => { seconds.value++ }, 1000)
})
onUnmounted(() => {
  window.clearInterval(timer) // 页面销毁时必须清掉，防内存泄漏与幽灵计数！
})
```

- **预期效果**：挂载后 `seconds` 每秒 +1；切走路由卸载组件后，控制台与内存中的定时器立即停止，不会越开越多。

**自测与复盘**：列出一个图表页创建的 interval、observer、window listener 与请求，逐项写建立时机、清理钩子和取消方式。
<details>
<summary>参考要点</summary>
生命周期管理的是组件外部资源生命周期；建立与释放必须成对，缓存组件靠 deactivated/activated 处理暂停恢复，不把它当普通卸载。
</details>

### 第 5 课：computed 与 watch：派生值 vs 副作用`【核心必学】`

`computed` 基于依赖缓存派生值，模板多次读取只重算一次，适合总价、过滤列表和校验状态。

`watch` 在特定源变化后做存本地、发请求、同步外部系统等副作用。能直接算出来的值，不要再复制成 `ref` 然后用 `watch` 去同步它。

```ts
import { computed, ref, watch } from 'vue'

const items = ref([{ price: 30, checked: true }, { price: 50, checked: false }])
// ✅ 派生值用 computed（带缓存）
const total = computed(() =>
  items.value.filter((i) => i.checked).reduce((sum, i) => sum + i.price, 0)
)
// ✅ 外部副作用（写 localStorage）才用 watch
watch(total, (val) => localStorage.setItem('cart_total', String(val)))
```

- **预期效果**：`total` 初始为 `30`；勾选第二项后自动重算为 `80`，同时 `localStorage.cart_total` 更新为 `'80'`。

**自测与复盘**：把“全选价格由选中项推导”从 `watch`+`ref` 改为 `computed`，并只为实际需要的持久化保留 `watch`。
<details>
<summary>参考要点</summary>
派生状态用 computed，外部副作用用 watch/watchEffect；复制链路会让状态多源并产生更新竞态。
</details>

### 第 6 课：SFC、TypeScript 与工具链检查`【核心必学】`

单文件组件（SFC）把 `<script setup>`、`<template>`、`<style>` 封装在同一文件里。注意 `scoped` 只限制样式作用域，**不提供安全隔离**。

`defineProps`、`defineEmits`、`defineExpose` 等宏由编译器处理。TypeScript 校验不能只看编辑器波浪线，要在 CI 中跑 `vue-tsc`，连模板表达式和组件 props 一起检查。

环境变量、路径别名（`@/`）和 `tsconfig.json` 的 `paths` 要与 Vite 保持一致。

```vue
<script setup lang="ts">
import { ref } from 'vue'
const inputRef = ref<HTMLInputElement | null>(null)
// 仅把需要给父组件调用的方法显式暴露出去
defineExpose({ focus: () => inputRef.value?.focus() })
</script>
<template><input ref="inputRef" /></template>
```

- **预期效果**：命令行执行 `npx vue-tsc --noEmit` 时，模板里拼错 prop 名或字段名会直接退出码非 0 报错拦截。

**自测与复盘**：为表单组件写带默认值的 props、类型化 emit、`defineExpose`，并让 `vue-tsc` 在模板错误时失败。
<details>
<summary>参考要点</summary>
SFC 是编译单元，类型检查覆盖脚本与模板；宏生成运行合同，样式 scoped 是隔离便利而非安全边界。
</details>

## 阶段二：入门 · ref、reactive 与侦听器（第 7–13 课）

### 第 7 课：ref 的 value 与模板自动解包`【核心必学】`

`ref` 可包装基本类型、对象、数组和函数；脚本中通过 `.value` 读写，模板顶层自动解包。

但在数组、Map、嵌套对象或普通 JS 函数里**不会自动解包**，需要显式访问 `.value`。模板 `ref` 用于拿 DOM 或子组件实例，在 `onMounted` 挂载前为 `null`。

```ts
import { onMounted, ref } from 'vue'

const count = ref(0)               // 模板写 {{ count }}，脚本写 count.value
const list = ref([ref(1)])         // 嵌套在数组里的 ref，模板访问也要 .value！
const titleEl = ref<HTMLElement | null>(null)

onMounted(() => {
  console.log(titleEl.value?.textContent) // 挂载后才拿到真实 DOM
})
```

- **预期效果**：`onMounted` 前 `titleEl.value` 是 `null`，挂载后打印对应标题文本；给 `count.value = 1` 触发视图更新。

**自测与复盘**：写一个 ref 数组与嵌套对象，预测哪些写操作触发更新，并说明模板 ref 在 `onMounted` 前后值。
<details>
<summary>参考要点</summary>
ref 的响应式入口是 .value，模板顶层自动解包；容器/对象内部不保证自动解包，DOM ref 要等挂载并用类型标注。
</details>

### 第 8 课：reactive 的陷阱与适用边界`【核心必学】`

`reactive` 只对对象/数组代理并返回 `Proxy`。常见两大陷阱：直接解构基本字段会丢失追踪；整对象重新赋值会断开旧代理链接。

此外，原始对象与代理对象严格比较（`===`）不相等。团队工程实践中常**统一优先用 `ref`**，仅对少量字段稳定的域对象用 `reactive`。

```ts
import { reactive, toRefs } from 'vue'

const state = reactive({ count: 0 })
const { count: broken } = state      // ❌ 普通数字副本，改 state.count 它不变！
const { count: linked } = toRefs(state) // ✅ 保持响应式链接

state.count++
// 预期结果：broken === 0，linked.value === 1
```

- **预期效果**：如上注释所示，直接解构出来的 `broken` 永远定格在 `0`，而 `toRefs` 解构的 `linked.value` 跟着变为 `1`。

**自测与复盘**：复现 `const { count } = reactive(...)` 后修改不更新的现象，再用 `toRefs` 或 `ref` 解决并写出原因。
<details>
<summary>参考要点</summary>
reactive 追踪代理上的深层访问；解构会复制值、整对象替换会换根，必须用 toRefs/storeToRefs 或统一 ref。
</details>

### 第 9 课：Vue 3 Proxy 响应式：track 与 trigger 直觉`【核心必学】`

访问响应式对象属性时进入 `get`，依赖收集 `track` 把当前副作用与 `target -> key` 关联；赋值进入 `set`，触发 `trigger` 通知相关副作用重新执行。

`effect` 调度器会批处理组件渲染与 `computed`。深层对象按访问惰性代理，但 Proxy 拦截不到对象外部闭包变量，也拦截不到绕过代理修改原始对象。

```ts
// 极简直觉模型（帮助理解 track / trigger，非源码完整实现）
const raw = { count: 0 }
const deps = new Set<() => void>()
const state = new Proxy(raw, {
  get(t, k) { /* track: 记下谁在读 */ return Reflect.get(t, k) },
  set(t, k, v) { const ok = Reflect.set(t, k, v); deps.forEach((fn) => fn()); return ok },
})
// ✅ state.count = 1 -> 进入 set -> trigger 更新视图
// ❌ raw.count = 1   -> 绕过代理 -> 页面纹丝不动！
```

- **预期效果**：通过 `state.count = 1` 修改会触发依赖更新；直接改原始对象 `raw.count = 1` 不会触发 `set` 拦截，视图无变化。

**自测与复盘**：画 `dependencyMap: target → key → effects`，解释读 `count`、改 `count` 与替换 `reactive` 根对象三种情况的差异。
<details>
<summary>参考要点</summary>
读时 track、写时 trigger，依赖按目标属性细化；必须通过代理读写，绕过代理或丢失代理都会断开追踪。
</details>

> 图解占位 `P-204`：Vue 3 Proxy track/trigger 响应式依赖收集与派发更新图。目标文件 `assets/illustrations/typescript-vue3-course/04-vue3-reactivity-proxy-flow.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

### 第 10 课：toRefs、toRef 与 storeToRefs`【核心必学】`

`toRefs` 把 `reactive` 对象的每个属性转成指向原属性的 `ref`，保留响应式且可安全解构；`toRef` 可基于源属性创建单个链接。

`storeToRefs` 专门从 Pinia store 提取 `state` 与 `getter` 的 `ref`，避免直接解构丢响应式；而 `action` 函数直接解构调用即可。

使用时要分清“保留链接”与“复制当前值”，并留意解构后原对象的生命周期。

```ts
import { storeToRefs } from 'pinia'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()
const { name, isVip } = storeToRefs(userStore) // ✅ state/getter 保留响应式
const { logout } = userStore                   // ✅ action 直接解构
```

- **预期效果**：其他组件更新 `userStore.name` 时，本组件模板里的 `{{ name }}` 同步更新；调用 `logout()` 正常执行动作。

**自测与复盘**：从 `reactive` 表单和 Pinia store 分别解构字段，使用 `toRefs`/`storeToRefs` 后验证写入回源对象。
<details>
<summary>参考要点</summary>
toRefs 生成到原属性的链接而非值副本；Pinia 用 storeToRefs 提取状态/getter，action 函数可直接解构。
</details>

### 第 11 课：computed 的缓存、setter 与依赖边界`【核心必学】`

`computed` getter 只在依赖变化时重新求值，模板与其他响应式计算可复用缓存。可写 `computed` 通过 `get`/`set` 提供受控派生修改，但不要在 setter 里藏复杂副作用。

依赖收集是**动态的**：条件分支没执行到的属性不会成为依赖。另外不要写 `async computed`，异步派生应显式建模 `loading`/`data`/`error` 状态。

```ts
import { computed, ref } from 'vue'

const items = ref([{ done: false }, { done: true }])
const allDone = computed({
  get: () => items.value.every((i) => i.done),
  set: (val: boolean) => items.value.forEach((i) => { i.done = val }),
})
// 预期效果：初始 allDone.value === false；执行 allDone.value = true 后所有项变 true
```

- **预期效果**：读取 `allDone.value` 在依赖未变时直接命中缓存；写入 `allDone.value = true` 联动把列表中每一项的 `done` 设为 `true`。

**自测与复盘**：实现带 setter 的全选 `computed`，验证部分选择、全选、单项修改三者的派生结果。
<details>
<summary>参考要点</summary>
computed 是只读或受控派生的缓存值；依赖动态收集，异步与外部副作用应拆成显式状态和流程。
</details>

### 第 12 课：watch、watchEffect 与旧异步清理`【核心必学】`

`watch` 精确指定源，可拿新旧值并控制 `immediate`/`deep`；`watchEffect` 自动收集同步执行中访问的响应式依赖，适合聚合多个源，但更容易隐藏依赖。

回调里的异步请求必须用 `onWatcherCleanup`（或第 3 参 `onCleanup`）配合 `AbortController` 取消过期结果；手动在异步后创建的 watcher 需记得调用返回的停止函数。

```ts
import { ref, watch } from 'vue'

const keyword = ref('')
const list = ref<string[]>([])

watch(keyword, async (q, _old, onCleanup) => {
  const ac = new AbortController()
  onCleanup(() => ac.abort()) // 关键词变化时立刻中止上一轮旧请求
  if (!q.trim()) { list.value = []; return }
  const res = await fetch(`/api/search?q=${encodeURIComponent(q)}`, { signal: ac.signal })
  list.value = await res.json()
})
```

- **预期效果**：快速输入 `"v"` → `"vue"` 时，Network 面板里 `"v"` 的请求显示 `canceled`，不会晚回来覆盖 `"vue"` 的搜索结果。

**自测与复盘**：实现搜索词 `watch`：每次新关键词取消旧请求、处理 250ms 延迟，并证明旧结果不会覆盖新结果。
<details>
<summary>参考要点</summary>
watch 源明确，watchEffect 依赖自动但可读性低；异步回调必须取消旧工作或清理副作用，watcher 在组件销毁时停止。
</details>

### 第 13 课：Composables：可复用状态与生命周期`【核心必学】`

Composable 约定以 `use` 命名，把响应式状态、`computed`、`watch` 与生命周期封装成函数，返回 refs 与方法；内部副作用通常随调用组件的 `effectScope` 自动清理。

不要在异步 `await` 回调后偷偷调用生命周期钩子（如 `onMounted`），那时已丢失当前组件实例。此外，SSR 场景要避免模块级共享状态引发跨请求污染。

```ts
// src/composables/useCounter.ts
import { ref } from 'vue'

export function useCounter(init = 0) {
  const count = ref(init) // 每次调用创建独立实例，互不串数据
  const inc = () => { count.value++ }
  return { count, inc }
}
```

- **预期效果**：两个组件各自调用 `useCounter()`，点击组件 A 的按钮只会让 A 的 `count` 增加，组件 B 保持不变。

**自测与复盘**：写 `useRequestState` 返回 `data`/`error`/`loading`/`reload` 与取消，解释谁负责每次调用独立状态和销毁清理。
<details>
<summary>参考要点</summary>
Composable 是带生命周期的逻辑组合，不是隐藏全局单例；返回稳定接口，副作用随作用域清理，异步后不要假设有当前实例。
</details>

## 阶段三：进阶 · 内置组件、插槽与扩展机制（第 14–20 课）

### 第 14 课：插槽、具名插槽与作用域插槽`【核心必学】`

组件通过默认/具名/作用域插槽暴露组合点，父级决定内容，子级提供布局与作用域数据。列表、表格和可定制字段优先用作用域插槽，别堆几十个布尔 props。

插槽内容仍属于**父组件逻辑作用域**，样式隔离取决于定义位置与谨慎使用的 `:deep()`。

```vue
<!-- CardList.vue：子组件把每行 item 递回父级定制展示 -->
<template>
  <ul>
    <li v-for="item in items" :key="item.id">
      <slot name="row" :item="item">{{ item.name }}</slot>
    </li>
  </ul>
</template>
<!-- 父级调用：<CardList :items="users"><template #row="{ item }"><b>{{ item.name }}</b></template></CardList> -->
```

- **预期效果**：父级不传插槽时显示默认纯文本名；传入 `#row` 后显示加粗定制内容，且点击事件仍写在父组件中访问父级状态。

**自测与复盘**：把表格卡片中的标题、空态、操作区与行内容改为插槽，并说明每个插槽的数据所有权。
<details>
<summary>参考要点</summary>
插槽把结构和行为组合点开放给使用方；具名插槽负责区域，作用域插槽传数据，逻辑作用域不随渲染位置自动变成子组件。
</details>

### 第 15 课：provide/inject 与依赖注入边界`【核心必学】`

`provide` 提供值或符号 `InjectionKey`，后代组件通过 `inject` 取用；可 `provide` `ref`/`computed` 共享响应式变化，或只读能力对象防止后代随意篡改内部状态。

默认值可防止找不到 provider 时崩溃，Symbol 配合 `InjectionKey<T>` 可在 TS 中杜绝字符串键冲突与丢失类型。

切记处理 SSR（服务端渲染）跨请求隔离；不要把 `provide` 当任意全局 store，层级穿透过深时依赖来源会变得极难追踪。

```ts
import { inject, provide, readonly, ref, type InjectionKey, type Ref } from 'vue'

const themeKey: InjectionKey<Readonly<Ref<'light' | 'dark'>>> = Symbol('theme')
// 祖先组件提供只读响应式状态
const theme = ref<'light' | 'dark'>('light')
provide(themeKey, readonly(theme))
// 任意深层后代组件消费（带兜底默认值）
const currentTheme = inject(themeKey, ref('light'))
```

- **预期效果**：祖先切换 `theme.value = 'dark'` 时后代自动更新；若后代误写 `currentTheme.value = 'light'` 会收到 readonly 警告/TS 报错。

**自测与复盘**：为表单库提供 `useFormContext`/`computed validity`，并把 `inject` 写成类型化 `InjectionKey` 且设合理默认。
<details>
<summary>参考要点</summary>
provide/inject 服务同一组件树的设计协作，key 应有类型和所有权；共享只读能力优先，跨请求状态不可放模块全局。
</details>

### 第 16 课：异步组件与 defineAsyncComponent`【核心必学】`

`defineAsyncComponent` 接收动态 `import()` 函数，可配置 `loadingComponent`、`errorComponent`、`delay`、`timeout` 与重试策略，把重型编辑器或图表拆成按需加载的独立 chunk。

加载失败绝不能永久空白：要区分模块加载错误、组件 setup 错误和超时，重试需设置上限并保留用户上下文。

```ts
import { defineAsyncComponent } from 'vue'

export const HeavyChart = defineAsyncComponent({
  loader: () => import('./HeavyChart.vue'),
  delay: 200,      // 200ms 内加载完就不闪 loading
  timeout: 10000,  // 超 10s 视为超时切错误组件
  onError(err, retry, fail, attempts) {
    attempts <= 2 ? retry() : fail()
  },
})
```

- **预期效果**：打包产物中 `HeavyChart` 会拆出独立 `.js` 文件，只有页面真正渲染它时才发起下载请求；断网重试 2 次失败后进入错误兜底态。

**自测与复盘**：为图表编辑器做动态加载，覆盖慢加载、超时、重试、用户取消与卸载后不更新状态。
<details>
<summary>参考要点</summary>
异步组件是加载边界，加载函数要有失败/超时/重试策略；用户已离开时取消或忽略结果，错误必须给恢复路径。
</details>

### 第 17 课：KeepAlive：缓存什么、何时失效`【核心必学】`

`KeepAlive` 缓存组件实例以便快速恢复，`include`/`exclude` 可按组件名控制，`max` 限制上限，`activated`/`deactivated` 处理进出钩子。

缓存过多会留住内存、状态和外部订阅；详情页不同 `id` 切换时要配 `:key="route.fullPath"` 或显式刷新，离开时暂停轮询/定时器。

```vue
<template>
  <RouterView v-slot="{ Component, route }">
    <KeepAlive :include="['UserList']" :max="5">
      <component :is="Component" :key="route.name === 'UserList' ? 'UserList' : route.fullPath" />
    </KeepAlive>
  </RouterView>
</template>
```

- **预期效果**：从用户列表点进详情再返回，列表滚动位置与筛选条件完整保留；不同用户详情（`/user/1` vs `/user/2`）不会串数据。

**自测与复盘**：设计列表/详情切换缓存：列表滚动保持、详情按 id 刷新、失活暂停轮询、退出销毁监听。
<details>
<summary>参考要点</summary>
KeepAlive 缓存实例而非免费恢复；明确 key、缓存集合和失活副作用，控制内存并区分暂停与销毁。
</details>

### 第 18 课：Teleport：DOM 位置变化与状态不变`【核心必学】`

`Teleport` 把渲染出来的 DOM 传送到 `body` 等目标节点，但组件的**逻辑、状态与事件冒泡仍留在原组件树**，最适合 modal、drawer、toast 逃避父容器 `overflow: hidden` 裁切和层叠上下文。

注意 `Teleport` 本身不提供按 Esc 关闭、焦点锁和滚动锁，这些交互要单独实现，SSR 还要检查目标节点存在性。

```vue
<template>
  <Teleport to="body">
    <div v-if="open" class="modal-mask" role="dialog" aria-modal="true">
      <div class="modal-panel">
        <slot />
        <button type="button" @click="emit('close')">关闭</button>
      </div>
    </div>
  </Teleport>
</template>
```

- **预期效果**：在 Elements 面板中 `.modal-mask` 挂载在 `<body>` 末尾，不被外层卡片裁切；但点击关闭触发的 `emit('close')` 依然直达原父组件。

**自测与复盘**：实现一个 `Teleport` 弹层，加入统一层级栈、关闭后焦点归还和 SSR 目标检查。
<details>
<summary>参考要点</summary>
Teleport 只改变 DOM 渲染位置，不改变组件状态/事件归属；弹层交互、目标存在性、层级顺序和焦点管理仍需单独实现。
</details>

### 第 19 课：Suspense：异步边界与加载体验`【核心必学】`

`Suspense` 等待子树中的异步依赖（如带顶层 `await` 的 `<script setup>` 或异步组件）并展示 `fallback`；普通点击事件触发的请求和 `onMounted` 副作用**不会被它等待**。

`fallback` 骨架要稳定防布局跳动，同时搭配 `onErrorCaptured` 错误边界接住失败与超时。

```vue
<template>
  <Suspense>
    <template #default><AsyncProfile /></template>
    <template #fallback><p>资料加载中…</p></template>
  </Suspense>
</template>
```

- **预期效果**：`AsyncProfile` 内部顶层 `await` 未完成时稳定展示 `资料加载中…`，数据全部就绪后整块原子切换为真实资料视图。

**自测与复盘**：为一个异步详情组件设计 `Suspense` loading、超时错误与重试，比较它与 `onMounted` 手写 loading 的区别。
<details>
<summary>参考要点</summary>
Suspense 管理子树等待状态，依赖必须被框架感知；事件请求仍走显式状态，fallback/错误/超时与可访问反馈一起设计。
</details>

### 第 20 课：自定义指令、插件与全局能力边界`【核心必学】`

自定义指令适合聚焦、点击外部关闭等底层 DOM 复用，但能用组件或 composable 解决的应优先不用指令。指令钩子须在 `unmounted` 清理监听与 observer。

插件通过 `app.use()` 注入全局能力，应避免模块级单例在 SSR 跨请求污染；全局注册越多，树摇（Tree Shaking）和依赖追踪就越差。

```ts
import type { Directive } from 'vue'

export const vFocus: Directive<HTMLElement> = {
  mounted: (el) => el.focus(),
}
// 使用：<input v-focus />
```

- **预期效果**：包含 `<input v-focus />` 的弹窗一打开，输入框自动获得光标焦点；无需在每个页面手写 `ref` + `onMounted`。

**自测与复盘**：实现 `v-focus-visible` 或 `v-click-outside`，列出 `mounted`/`updated`/`unmounted` 的资源与测试隔离。
<details>
<summary>参考要点</summary>
指令服务底层 DOM 副作用，组件/composable 优先；插件是应用装配边界，全局能力要少而有类型，副作用和测试隔离明确。
</details>

## 阶段四：深入 · Pinia、Router 与中后台工程（第 21–26 课）

### 第 21 课：Pinia 状态设计：state、getter、action`【核心必学】`

Pinia 的 `state` 是单一数据源（source of truth），`getter` 是纯派生值，`action` 封装状态变更与异步流程。

Store 应按**领域**（用户、通知、购物车）而非页面切分，避免一个巨型 `useAppStore`。`getter` 里绝不发请求或操作 DOM，异步写操作需防重复提交并处理失败回滚。

```ts
import { defineStore } from 'pinia'
import { computed, ref } from 'vue'

export const useCartStore = defineStore('cart', () => {
  const items = ref<{ id: string; price: number }[]>([])
  const total = computed(() => items.value.reduce((s, i) => s + i.price, 0))
  const add = (item: { id: string; price: number }) => items.value.push(item)
  const $reset = () => { items.value = [] } // Setup Store 需自实现 $reset
  return { items, total, add, $reset }
})
```

- **预期效果**：任意组件调用 `cart.add({ id: '1', price: 99 })`，顶栏角标与结算页 `cart.total` 同步更新为 `99`。

**自测与复盘**：把用户、权限、通知、筛选器拆成领域 store，标出哪些状态放 URL、组件本地或全局，并禁止 getter 发请求。
<details>
<summary>参考要点</summary>
Store 只承载跨组件共享的领域状态与动作；本地/URL 状态不盲目全局化，getter 纯派生，action 管流程与错误合同。
</details>

### 第 22 课：Pinia 持久化、重置与跨标签同步`【核心必学】`

持久化插件可订阅 store 写入 `localStorage`/`sessionStorage`，但必须过滤敏感数据、带上 schema 版本号并按用户 ID 隔离 key。

退出登录务必调用重置清空内存与本地缓存；SSR 与单元测试必须每次新建独立 Pinia 实例，绝不能共享模块单例。

```ts
const KEY = `prefs:v1:${userId}`
export function savePrefs(theme: 'light' | 'dark') {
  localStorage.setItem(KEY, JSON.stringify({ v: 1, theme }))
}
export function loadPrefs() {
  try {
    const raw = JSON.parse(localStorage.getItem(KEY) || 'null')
    return raw?.v === 1 ? raw.theme : 'light' // 版本不匹配直接回退默认
  } catch { return 'light' }
}
```

- **预期效果**：切换暗色主题并刷新页面仍保持；一旦本地 JSON 损坏或版本号不匹配，自动安全回退到 `'light'` 不白屏。

**自测与复盘**：设计权限 store：按 `userId` 分 key、版本迁移、退出清空、SSR 每请求新实例，并说明哪些字段不可持久化。
<details>
<summary>参考要点</summary>
持久化不是自动正确：选择字段、版本/迁移、用户隔离、清理与安全比插件开关重要；SSR/测试必须每作用域独立。
</details>

### 第 23 课：Vue Router 路由记录、懒加载与错误态`【核心必学】`

Router 用 `createRouter`/`createWebHistory` 建路由，页面组件用动态 `import()` 懒加载，`meta` 保存标题、权限与布局声明。

嵌套路由要明确父级 `<RouterView />` 出口与默认子路由；把 404 未匹配和动态 chunk 加载失败分开处理，URL 参数作为不可信外部输入校验。

```ts
import { createRouter, createWebHistory } from 'vue-router'

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/admin', component: () => import('@/layouts/AdminLayout.vue'),
      children: [{ path: 'users', component: () => import('@/views/Users.vue') }] },
    { path: '/:pathMatch(.*)*', component: () => import('@/views/NotFound.vue') },
  ],
})
```

- **预期效果**：访问 `/admin/users` 在 `AdminLayout` 的出口内渲染用户页；访问任意不存在路径进入 `NotFound.vue`。

**自测与复盘**：设计 `/admin` 父级布局、默认子路由、懒加载详情与 404/加载失败，说明每层渲染出口。
<details>
<summary>参考要点</summary>
路由记录是 URL 到组件树/元数据的合同；懒加载返回异步边界，失败/404 分开，参数作为不可信输入校验。
</details>

### 第 24 课：Router 守卫、动态路由权限与服务端授权`【核心必学】`

`beforeEach` 适合做登录态判断与返回重定向；动态 `addRoute` 适合权限菜单，但退出或切换账号时**必须移除旧动态路由**，避免串权和死循环。

**安全红线**：前端路由隐藏与按钮权限**只优化体验**，所有 API 与敏感动作必须在服务端再次校验会话身份与权限！

```ts
router.beforeEach((to) => {
  const authed = Boolean(sessionStorage.getItem('access_token'))
  if (to.meta.requiresAuth && !authed) {
    return { path: '/login', query: { redirect: to.fullPath } }
  }
  return true
})
```

- **预期效果**：未登录直访 `/admin/users` 自动跳转到 `/login?redirect=/admin/users`；不会发生无限重定向循环。

**自测与复盘**：实现登录守卫、权限菜单生成、切换账号重置动态路由与 403 页面，并给对应 API 加服务端复验。
<details>
<summary>参考要点</summary>
守卫控制导航，动态路由必须按会话重建/移除；前端 UI 授权不等于后端授权，路由参数和身份都要服务端验证。
</details>

### 第 25 课：表单、校验与 API 请求层`【核心必学】`

表单校验要同时覆盖同步格式、异步唯一性和服务端字段级错误；提交期间防重复点击，失败时保留用户输入别清空表单。

API 层集中管理 `baseURL`、鉴权、超时、取消与错误归一化，不要在拦截器里吞错或把 Token 打印进日志。

```ts
const submitting = ref(false)
const fieldError = ref('')

async function onSubmit(email: string) {
  if (submitting.value) return // 防连点重复提交
  submitting.value = true; fieldError.value = ''
  try { await api.createUser({ email }) }
  catch (e) { fieldError.value = e instanceof Error ? e.message : '提交失败' }
  finally { submitting.value = false }
}
```

- **预期效果**：快速连点提交按钮只发 1 次请求；后端返回 `"邮箱已存在"` 时原输入保留并在输入框下方红字回显。

**自测与复盘**：为订单表单设计校验时机、提交取消、401 跳转、字段错误回填与成功后缓存刷新，说明哪些错误可重试。
<details>
<summary>参考要点</summary>
表单与 API 层都保护用户输入与可恢复性；同步/异步/服务端错误分别归属，提交有幂等/取消，错误归一化后保留字段上下文。
</details>

### 第 26 课：Vite + Element Plus / Naive UI 中后台实战`【核心必学】`

组件库提供表格、表单、弹层与主题，但业务合同（查询、分页、权限、空/错/加载态）仍归应用自己。

按需导入和图标 tree shaking 控制体积，主题覆盖优先改 CSS 变量 / 设计 Token 而非堆深层选择器；分页与筛选建议同步到 URL 查询参数。

```ts
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const route = useRoute()
const router = useRouter()
const page = computed({
  get: () => Number(route.query.page) || 1,
  set: (p) => router.replace({ query: { ...route.query, page: String(p) } }),
})
```

- **预期效果**：翻到第 3 页时地址栏变成 `?page=3`；按 F5 刷新或把链接发给同事，打开依然稳稳停在第 3 页。

**自测与复盘**：搭一个用户管理页：筛选写 URL、表格分页、编辑抽屉、删除确认、toast 与空/错误态，并说明组件库哪些行为仍需自测。
<details>
<summary>参考要点</summary>
组件库是皮肤与基础行为，业务合同（查询、错误、权限、恢复）仍归应用；主题走 Token，按需导入，URL/状态与生命周期一致。
</details>

## 阶段五：精通 · 性能、测试、部署与毕业项目（第 27–32 课）

### 第 27 课：Vue 组件更新与渲染范围诊断`【核心必学】`

响应式变化会触发依赖它的组件更新。大组件模板、宽范围 props、`provide` 大对象和超长列表都会放大渲染开销。

先开 Vue DevTools / Performance 面板确认真实触发来源，再靠**拆小组件、下沉高频状态、稳定 props**收窄范围；`v-once` 与 `v-memo` 只在重复昂贵且依赖明确时使用。

```vue
<!-- ❌ 整个大列表包在一个组件，搜索框打 1 个字重算整页 -->
<!-- ✅ 把搜索框拆成独立组件，仅通过 emit/防抖更新查询词 -->
<SearchBox @search="onSearch" />
<ExpensiveTable :rows="filteredRows" />
```

- **预期效果**：在 Vue DevTools Highlight updates 中敲击搜索框时，只有 `<SearchBox>` 闪烁，重型表格在防抖结束前纹丝不动。

**自测与复盘**：用一个搜索输入触发页面多个区域更新，定位无关组件依赖并用状态拆分/computed 收窄，记录更新次数。
<details>
<summary>参考要点</summary>
更新范围由依赖访问决定；先拆状态和缩小渲染，再讨论缓存。测量实际提交、DOM 与长任务，不以“加了 memo”作为结论。
</details>

### 第 28 课：shallowRef、shallowReactive 与 v-memo 的取舍`【核心必学】`

`shallowRef` 只追踪 `.value` 顶层替换，适合大型不可变数组或第三方实例（如 ECharts 实例）；`shallowReactive` 只代理顶层属性。

`v-memo` 按依赖数组缓存子树，复杂模板须确保所有真实依赖都放进数组。它们换来性能的同时放弃了深层追踪，必须写清失效协议。

```ts
import { shallowRef, triggerRef } from 'vue'

const bigList = shallowRef<{ id: number; name: string }[]>([])
// ✅ 整份替换才触发更新，免除几万行对象的递归 Proxy 开销！
bigList.value = newRowsFromApi
// 若确实原地改了内部元素，必须显式调用：
// triggerRef(bigList)
```

- **预期效果**：加载 5 万行表格数据时不再被深度代理拖慢首帧；整表赋值 `bigList.value = ...` 正常刷新。

**自测与复盘**：为一个大数据表选择 `shallowRef` + 显式版本替换或 `v-memo`，说明何时必须 `triggerRef`、何时应退回普通 `ref`。
<details>
<summary>参考要点</summary>
浅响应式是性能与手工失效的交换合同；只在对象大、不可变或外部实例边界使用，依赖遗漏会造成静默不更新，需要测试。
</details>

### 第 29 课：请求取消、缓存与并发竞态治理`【核心必学】`

页面切换、路由参数变化、搜索输入和刷新按钮都可能让请求并发。用 `AbortController` 取消旧请求，并用递增请求序号防止旧响应覆盖新结果。

缓存键必须规范化（含用户与筛选条件），退出登录清空缓存，不把敏感用户数据长期驻留全局内存。

```ts
let reqSeq = 0
async function fetchList(q: string) {
  const id = ++reqSeq
  const data = await api.search(q)
  if (id !== reqSeq) return // 旧请求晚回来，直接丢弃不覆盖！
  rows.value = data
}
```

- **预期效果**：先发起慢请求 1、再发起快请求 2 并返回后，即使请求 1 随后到达也会因 `id !== reqSeq` 被静默丢弃。

**自测与复盘**：实现列表筛选与详情请求：切换时取消、同 key 去重、返回列表保留筛选、退出登录清缓存并避免旧响应覆盖。
<details>
<summary>参考要点</summary>
请求是带生命周期的异步资源；取消不保证服务端停止但可阻止无意义写回，缓存键包含用户与筛选条件并有失效/清理。
</details>

### 第 30 课：Composable 与组件测试：Vitest + Vue Test Utils`【核心必学】`

纯 composable 可用 `effectScope` 或挂载宿主验证响应式与清理。组件测试用 Vue Test Utils 挂载真实事件与插槽，优先按角色/可见文案找控件，只 Mock 网络边界（如 MSW/`fetch`）。

记得覆盖 `computed`/`watch` 清理、路由与 store 重置、异步错误和 `unmount`；使用 fake timers 时配合 `flushPromises`，避免测试结束留下悬挂定时器。

```ts
import { expect, test } from 'vitest'
import { useCounter } from '@/composables/useCounter'

test('inc adds 1', () => {
  const { count, inc } = useCounter(0)
  inc()
  expect(count.value).toBe(1)
})
```

- **预期效果**：运行 `npx vitest run` 控制台输出 `PASS  1 passed (1)`，毫秒级完成回归验证。

**自测与复盘**：为 `useDebouncedSearch` 和删除确认组件写测试：假时钟、取消、键盘关闭、错误回滚与卸载清理。
<details>
<summary>参考要点</summary>
Composable 测响应式与清理，组件测用户交互和插槽合同；只替外部网络/时间，确保每个测试新建 Pinia/Router 并卸载清副作用。
</details>

### 第 31 课：构建、环境变量与部署回滚`【核心必学】`

Vite 生产构建要检查 chunk 大小、资源哈希指纹、`base` 路径、公开环境变量与 SourceMap 策略；记住**任何 `VITE_*` 变量都会打包进前端明文**，秘密密钥只留在服务端。

部署 Nginx/静态托管需配置 `history` fallback、gzip/brotli、缓存头和正确 MIME。发布时**先上传带 hash 的静态资源，再原子切换 `index.html`**，并保留旧版本资源一段时间以便秒级回滚。

```nginx
# Nginx SPA 关键配置：避免刷新 /admin/users 出现 404
location / {
  try_files $uri $uri/ /index.html;
}
location /assets/ {
  expires 1y; # 带 content hash 的静态资源可长缓存
}
```

- **预期效果**：直接浏览器刷新 `/admin/users` 仍正常返回 `index.html` 并由 Vue Router 接管，不再报 Nginx 404。

**自测与复盘**：写发布流程：类型/测试/构建、资源上传、HTML 原子切换、健康检查、监控、回滚旧入口及旧资源保留周期。
<details>
<summary>参考要点</summary>
生产发布是资产和入口协调；带 hash 资源先存在，入口后切换并可回滚，环境公开配置不含秘密，历史 fallback 与缓存头正确。
</details>

### 第 32 课：毕业实战：权限管理后台与知识卡片工作台`【核心必学】`

综合项目包含登录/会话、服务端权限、动态路由、表格筛选与分页、表单/抽屉、详情缓存、知识卡片编辑与离线草稿。

先拆领域 store、路由与 API 合同，再逐项补齐加载/空/错/无权限态与防重复提交；列表筛选同步 URL，详情请求可取消，草稿按用户隔离并处理冲突。

```bash
# 毕业交付前本地必过 3 关
npx vue-tsc --noEmit     # 1. 脚本 + 模板零类型错误
npx vitest run           # 2. 核心单测全绿
npm run build            # 3. 生产构建成功产出 dist/
```

- **预期效果**：三条命令全部返回退出码 `0`，且 `dist/index.html` 体积合理、无硬编码密钥与控制台红字。

**自测与复盘**：提交项目结构、路由/store/API 数据流、三组核心测试、性能记录、部署回滚与权限安全声明；逐项说明服务端授权在哪。
<details>
<summary>参考要点</summary>
毕业标准是可解释、可恢复、可测试、可部署：状态有来源、路由/权限服务端兜底、请求可取消/失效、错误可恢复、构建与回滚有证据。
</details>

#### Lv1｜零基础最小版（10 分钟跑通）

**做什么**：先跑通一个纯 TypeScript 权限判定器，明确“登录成功”不等于“能改任意工作区”，再用下方原有构建门禁验收。

最低版本：`Node.js 22.6+`（建议当前 LTS；类型擦除参数以 Node 官方最新文档为准）。建目录并创建 `permission.ts`：

```ts
type Role = "viewer" | "editor" | "owner";
type Action = "read" | "edit" | "invite" | "delete";
// 角色矩阵只决定可执行动作，服务端仍必须按资源归属再次复核
const matrix: Record<Role, readonly Action[]> = {
  viewer: ["read"],
  editor: ["read", "edit"],
  owner: ["read", "edit", "invite", "delete"],
};

export function assertAllowed(role: Role, action: Action, sameWorkspace: boolean) {
  if (!sameWorkspace) {
    // 租户/工作区归属比角色优先级更高，跨区哪怕是 owner 也必须拒绝
    throw new Error("workspace_forbidden");
  }
  if (!matrix[role].includes(action)) {
    throw new Error("role_forbidden");
  }
  return { allowed: true, role, action };
}

const cases = [
  () => assertAllowed("editor", "edit", true),
  () => {
    try { return assertAllowed("editor", "delete", true); }
    catch (error) { return { blocked: (error as Error).message }; }
  },
];
console.log(JSON.stringify(cases.map(run => run())));
```

运行命令：`node --experimental-strip-types permission.ts`

预期输出：

```json
[{"allowed":true,"role":"editor","action":"edit"},{"blocked":"role_forbidden"}]
```

**故意改错**：把 `sameWorkspace` 改为 `false`，editor 编辑自己的文档也得到 `workspace_forbidden`；原因是把工作区 ID 接错了来源；修法：工作区归属必须由服务端根据资源 ID 查询，不能相信客户端只传一个布尔值。

#### Lv2｜进阶升级（正规大厂目录结构）

```text
admin-console/
├── src/features/{auth,cards,audit}/{ui,state,api,types}/
├── src/shared/{router,http,offline,components}/
├── server/src/{guards,repositories,audit}/
├── tests/{unit,e2e,permission}/
├── vite.config.ts
└── .github/workflows/web.yml
```

| 层 | 职责 | 权限边界 |
|---|---|---|
| 页面/Store | 展示无权限态、草稿与筛选 | 不把菜单隐藏当授权 |
| API/Router | 取消旧请求、动态路由与契约 | 不信任客户端角色声明 |
| Server Guard | 会话、工作区成员关系、审计 | 每次资源访问重新查库 |

关键增量 `src/features/cards/api/draft.ts`：草稿按用户与工作区隔离，版本冲突不静默覆盖。

```ts
export type Draft = { cardId: string; content: string; version: number };
export interface DraftApi {
  load(userId: string, workspaceId: string, cardId: string): Promise<Draft | null>;
  save(input: Draft & { userId: string; workspaceId: string }): Promise<Draft>;
}

export async function saveDraft(api: DraftApi, input: Draft & { userId: string; workspaceId: string }) {
  // 内容截断到 20,000 字符，避免单个离线文档撑爆请求体
  const existing = await api.load(input.userId, input.workspaceId, input.cardId);
  // 版本号不匹配说明另一台设备已改过，先提示合并而不是覆盖用户内容
  if (existing && existing.version !== input.version) {
    throw new Error("draft_conflict");
  }
  return api.save({
    userId: input.userId,
    workspaceId: input.workspaceId,
    cardId: input.cardId,
    content: input.content.slice(0, 20_000),
    version: input.version + 1,
  });
}
```

#### Lv3｜准上线加固门禁（6 项）

- **配置与密钥**：API 基址区分公开环境变量与构建期常量，令牌只放 Secure HttpOnly 会话 Cookie；仓库只留 `.env.example`，`VITE_` 前缀变量按“会被打包公开”处理。
- **可观测与脱敏**：HTTP 客户端为每个请求生成 `request_id`，错误页展示可复制编号；日志记录路由、状态、耗时和用户/工作区哈希，不记录令牌、卡片正文和邮件地址。
- **稳定性与一致性**：列表请求可取消、提交按钮防连点、写操作带幂等键；离线草稿按用户隔离并带版本号，重连先比较冲突，登出清空内存缓存，404 只回到自身工作区。
- **权限与安全**：服务端 Guard、Repository 与审计日志三层验权，跨工作区读取返回 404，导出与删除二次确认；动态路由只是体验优化，接口仍逐条检查角色与资源归属。
- **CI 与回滚**：先执行原代码中的 `vue-tsc`、Vitest 与生产构建，再跑权限矩阵与服务端契约；产物带版本号，数据库/API 兼容旧前端，灰度错误率或 403 异常升高时切回旧静态包。
- **可测验收**：① editor 访问 delete 接口必须服务端拒绝且写入审计，跨用户草稿互相不可见；② 两个标签页编辑同一卡片，后保存者收到冲突而不是静默覆盖；生产包不含任何测试令牌。
- 简历量化句：交付 Vue 3 权限后台与知识卡片工作台，越权用例拦截率 100%，草稿冲突丢失 0 条，构建体积 180 KB，关键流程 P95 交互 160 ms。

## 阶段六：网络通信专项 · AJAX、Fetch 与 Axios 实战（第 33–36 课）

### 第 33 课：AJAX、XMLHttpRequest、Fetch 与 Axios 全景对照`【零基础必修】`

**AJAX**（Asynchronous JavaScript and XML）不是具体框架，而是一种编程模式：**页面不整页刷新，后台异步向服务器要数据，再局部更新界面**。

今天几乎所有 Vue 页面都在用 AJAX 思想，只是传输格式从 XML 换成了 **JSON**，工具也从老式 `XMLHttpRequest` 演进到了 **`fetch`** 与 **`Axios`**：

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

- **预期效果**：后端返回 HTTP `500` 时，`fetch` 若漏写 `if (!res.ok)` 会误当成功继续执行；而 `Axios` 直接进入 `catch` 分支并携带 `err.response.status === 500`。

**自测与复盘**：为什么用 `fetch` 调一个返回 `500` 的接口时，`try / catch` 却常常抓不到错误？
<details>
<summary>参考要点</summary>
因为 `fetch` 只在网络故障或请求被阻止/取消时才 reject；HTTP 4xx/5xx 依然会 resolve 并把 `res.ok` 设为 `false`，必须在代码里显式判断 `if (!res.ok) throw ...`。
</details>

### 第 34 课：Axios 强类型封装、拦截器与 401 Token 无感刷新`【核心必学】`
#### 核心内容

**一句话：Axios 强类型封装、拦截器与 401 Token 无感刷新。**

中大型 Vue 3 项目绝不在 50 个 `.vue` 组件里到处散写 `axios.get('http://...')`，而是集中封装一个 **`src/utils/request.ts`**：

- 统一 `baseURL`、超时、自动带 `Authorization` Token 与错误归一化；
- 用队列锁解决**多个并发请求同时 401 时的 Token 无感刷新**，杜绝死循环狂刷刷新接口。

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

- **预期效果**：首页同时发出 5 个接口且恰好 Token 过期全返 401 时，Network 面板里只会看到 **1 次** `/api/auth/refresh`，拿到新 Token 后 5 个原请求全部无感重发成功。

**安全红线**：`refresh` 接口务必通过 `_retry` 标志防死循环；绝不在 `console.log` 或报错监控里打印 `Authorization` 头与用户密码。

#### 核查与边界

**自测与复盘**：页面刚打开时同时发出 5 个接口且恰好 Token 过期全返 401，上述 `refreshing` 单例锁如何避免连续发出 5 次刷新请求？
<details>
<summary>参考要点</summary>
首个 401 创建 `refreshing` Promise 发起唯一一次刷新，后续并发 401 复用同一个 `refreshing` 等待新 Token 返回，拿到后各自更新请求头并重发原请求，完成后在 `finally` 清空锁。
</details>
### 第 35 课：跨域（CORS）真相、Vite `server.proxy` 与生产 Nginx 代理`【核心必学】`

- 本地 `http://localhost:5173` 请求 `http://localhost:8080` 报 **`blocked by CORS policy`**，原因是**浏览器同源策略（协议 + 域名 + 端口任意一个不同就算跨域）**。 注意：这是浏览器为了保护用户安全的限制，服务器其实可能已经收到请求并返回数据了。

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

- **预期效果**：重启 `vite dev` 后，请求 `/api/users` 的真实目标地址在浏览器看来仍是同源 `http://localhost:5173/api/users`，红色 CORS 报错彻底消失。

**自测与复盘**：为什么“本地 Vite 配好了 `server.proxy` 一切正常，打包 `dist/` 部署到服务器后却突然又跨域 404 了”？
<details>
<summary>参考要点</summary>
`vite.config.ts` 的 `server.proxy` 只在本地 `vite dev` 开发服务器生效，不会打包进静态 `dist/` 产物；生产环境必须由 Nginx/网关反向代理 `/api` 或由后端正确配置 CORS 白名单。
</details>

### 第 36 课：文件上传（`FormData` + 进度条）、Blob 下载与 `AbortController` 取消竞态`【核心必学】`
#### 核心内容

**一句话：文件上传（FormData + 进度条）、Blob 下载与。**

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

- **预期效果**：上传大文件时进度百分比从 `0` 平滑涨到 `100`；导出报告时浏览器自动弹出 `report-xxx.xlsx` 下载；快速输入搜索词时旧请求被自动 abort。

**常见避坑**：`watch` 里调用 `onCleanup(() => controller.abort())` 后，记得在 `catch` 里忽略 `axios.isCancel(err)` / `CanceledError`，别给用户误弹“请求失败”报错提示！

#### 核查与边界

**自测与复盘**：为什么用 `FormData` 上传文件时不要强行手写 `headers: { 'Content-Type': 'multipart/form-data' }`（缺失 boundary）？
<details>
<summary>参考要点</summary>
`multipart/form-data` 必须附带由浏览器动态生成的 `boundary=...` 分隔符；强行覆盖请求头会丢失 boundary，导致后端无法正确解析上传文件字段。
</details>

> **配套实战工程**：[taskhub-fullstack](../../projects/taskhub-fullstack/README.md) 可直接运行。建议动手：把类型约束、表单错误和待办 API 接到真实 SQLite 数据。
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

#### R3 定向补强 · typescript-vue3-course

##### 反适用边界：什么时候不要用
- Vue 的深层 `reactive` 适合由视图频繁读取的中小对象，不适合几十万行行情、二进制缓冲或只读历史；这些数据改用普通对象、`shallowRef` 或 Web Worker 保存，只把摘要送入界面。
- 单个对话框的开关无需新建 Pinia Store，服务端缓存也不能因为“有状态”就全塞进 Store；先区分页面本地状态、跨路由状态和远端缓存。 静态文档改用服务端模板即可，不必为少量按钮加载完整单页应用。 不要用 `v-html` 展示用户评论或公告，确需富文本时采用经过白名单净化的内容和明确信任边界。
- 路由守卫只改善导航体验，隐藏按钮不构成授权；删除入口不能替代后端逐次校验权限。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. 状态先分本地、URL、领域 store 与服务端缓存，再决定放哪；所有状态都塞 Pinia 会把页面生命周期变成全局垃圾场。
2. 解构 `reactive` 前停一下：需要链接就 `toRefs`/`storeToRefs`；能 `computed` 的值不要 `watch` 回写，能取消的请求不要只靠 `loading` 布尔值。
3. 权限先画服务端授权与 UI 体验两列：Route meta、菜单、按钮和 store 都只是前端呈现，API/云函数/数据库才是边界。

### 二、新人最常「交学费」常见问题与排查顺序
- **高频故障现场**：`reactive` 解构后界面不更新；`watch` 搜索旧响应覆盖新输入；`KeepAlive` 详情保留上一个 `id`；退出登录动态路由没移除；组件卸载后定时器仍在跑；把 Token 放 `localStorage` 且日志打印。
- **5 步排查顺序**：① 用 Vue DevTools 看状态来源与组件更新；② 查 Proxy 引用、`watch` 源、路由 `key` 与生命周期；③ 查 Network 取消/缓存和权限响应；④ 修资源清理与错误态；⑤ 用 `vue-tsc`/测试/真实用户路径验证。

### 三、随身工具箱与老手组合口诀
工具：Vue DevTools、`vue-tsc`、Vite Analyzer、Pinia/Router 调试、Vitest + Vue Test Utils、浏览器 Performance/Network。

口诀：**状态有来源，派生不复制；副作用有清理，请求有版本；缓存看字段，权限问服务端。**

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

## 专题精修：TypeScript / Vue 3的关键判据与可复现验收

### 现行基线

- 以当前稳定 Vue 3、TypeScript 严格模式、Vite、Vue Router、Pinia 与 Axios 为主线。Vue 3 使用 Composition API 和基于 Proxy 的响应式系统；单文件组件优先 script setup + TypeScript，外部输入仍做运行时校验，Axios 拦截器集中处理认证/取消但不吞掉业务错误。

### 版本与高风险纠偏

- ref 可包原始值与对象并保持响应式引用身份；reactive 只适合对象/数组，解构会丢失连接，必要时用 toRefs/toRef。
- Vue 3 默认基于 Proxy 做依赖追踪，不再依赖 Vue 2 的 defineProperty 重写属性；Vue 2 已于 **2023-12-31 EOL**，只作为老项目迁移对照，新项目应使用 Vue 3。替换整对象和深层属性变化的策略不同，必须验证。
- Axios 请求拦截器按注册顺序执行，响应拦截器通常逆序返回；不要在拦截器里静默吞错或无限刷新 401，刷新令牌要单飞与限次。
- 模板事件使用 @click，路由守卫负责页面访问控制，但真正安全授权必须在服务端再次校验。
- Pinia Store 不等于持久化数据库；只把必要状态放内存，刷新恢复需明确持久化与版本迁移策略。

### 易混概念对照

| 易混概念 A | 易混概念 B | 核心区别 | 实战取舍 |
| :--- | :--- | :--- | :--- |
| ref | reactive | ref 保存可整体替换的值并通过 .value 访问，模板顶层自动解包 | reactive 适合稳定对象并直接访问属性，但解构或替换需谨慎。 |
| computed | watch | computed 声明纯派生值并缓存 | watch 响应用户副作用，必须处理异步竞态与清理，不应把业务数据重复存一份。 |
| Options API | Composition API | Options API 按选项分组适合小组件 | Composition API 按功能聚合逻辑、类型推断更好，可复用 composable。 |
| 请求拦截器 | 响应拦截器 | 请求拦截器在发送前处理配置与认证 | 响应拦截器处理结果、错误与刷新，但业务错误必须继续向上传播。 |
| v-if | v-show | v-if 真正创建/销毁节点，适合低频条件 | v-show 只切 display，切换频繁但初始成本更高，二者影响生命周期。 |

### 术语核对

| 术语 | 英文全称 | 工程含义 |
| :--- | :--- | :--- |
| SFC | Single File Component | 把模板、逻辑与样式封装在一个 .vue 文件的组件格式 |
| Composition API | Vue Composition API | 按功能组织状态与逻辑的 API 体系 |
| Proxy | JavaScript Proxy | 通过 get/set 等陷阱拦截对象读写的反射代理 |
| VDOM | Virtual DOM | 用虚拟节点树描述渲染结果并在更新时比较差异 |
| Reactivity | Fine-grained Reactivity | 依赖收集与变更触发组成的数据响应系统 |
| SPA | Single Page Application | 以客户端路由切换视图、由服务端提供数据和入口资源的应用 |

### 最小验证命令

```bash
node --version
# 预期：输出受支持的 Node.js LTS 版本
npm run type-check
# 预期：vue-tsc 类型检查通过，无 TS 错误
npm run build
# 预期：Vite 生成 dist 且无未解析导入
npm run test:unit
# 预期：组件/Store 单元测试通过并显示汇总
```

### 操作顺序与通过证据

1. **创建严格 TypeScript 项目**：按官方脚手架建立 Vue 3 + TypeScript 项目，检查 tsconfig 的 strict 与 vue-tsc 脚本；启动 dev 服务访问最小组件。 通过证据：终端无 TS/构建错误，浏览器显示计数按钮，Console 无异常。
2. **验证 Proxy 响应式**：用 ref 保存计数、reactive 保存表单，分别替换对象、解构属性并在 DevTools 观察更新；为对象变化写最小断言。 通过证据：能解释 ref.value 与 reactive 解构差异，界面在真实依赖变化时更新。
3. **建立生命周期清理**：在 onMounted 注册定时器/窗口监听，在 onUnmounted 成对移除；切换路由后确认回调不再执行。 通过证据：组件卸载后无泄漏日志，重复进入不会叠加监听。
4. **闭环 Axios 认证与错误**：创建实例、注入令牌与追踪 ID；模拟 401 只允许一个刷新请求，刷新失败清理会话并跳转；普通业务错误继续抛给调用方。 通过证据：Network 只出现一个刷新请求，错误提示可定位，取消请求不会污染状态。

### 工具链选择

| 工具链 | 验证动作 | 通过证据 |
| :--- | :--- | :--- |
| Vite | `npm run dev` / `npm run build` | 开发与生产构建均成功，产物拆分合理 |
| vue-tsc | `npm run type-check` | 模板表达式与 TS 类型检查通过 |
| Vitest + Vue Test Utils | `npm run test:unit` | 状态、事件、异步错误均有可复现断言 |
| Vue Devtools | 检查组件树、Pinia 状态与事件时间线 | 状态变化来源清楚，卸载后无异常订阅 |

### 结构、内存与执行链图解

#### Vue 3 渐进式架构

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Vue 3 渐进式架构                                                               │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 静态 HTML/CSS 无需框架也可运行                                          │
│                                       ▼                                        │
│ [处理] 局部挂载组件增强交互                                                    │
│                                       ▼                                        │
│ [处理] Router/Pinia 组织 SPA                                                   │
│                                       ▼                                        │
│ [输出] SSR/SSG 或构建工具按业务扩展                                            │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### Proxy 响应式依赖追踪

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Proxy 响应式依赖追踪                                                           │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] reactive/ref 包装状态                                                   │
│                                       ▼                                        │
│ [处理] 读取属性时 track 收集 effect                                            │
│                                       ▼                                        │
│ [处理] 写入时 trigger 标记依赖                                                 │
│                                       ▼                                        │
│ [输出] 调度器批量更新组件渲染                                                  │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### ref 与 reactive 更新

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ ref 与 reactive 更新                                                           │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] ref.value 保存可替换值                                                  │
│                                       ▼                                        │
│ [处理] 模板自动解包顶层 ref                                                    │
│                                       ▼                                        │
│ [处理] reactive 返回对象代理                                                   │
│                                       ▼                                        │
│ [输出] 整体替换/解构的响应边界分别验证                                         │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 组件生命周期

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 组件生命周期                                                                   │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] setup 执行并建立响应作用域                                              │
│                                       ▼                                        │
│ [处理] onBeforeMount 准备挂载                                                  │
│                                       ▼                                        │
│ [处理] onMounted 访问真实 DOM/启动副作用                                       │
│                                       ▼                                        │
│ [输出] onBeforeUnmount/onUnmounted 清理定时器、监听与订阅                      │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 组合式 API 逻辑复用

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 组合式 API 逻辑复用                                                            │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 把状态/派生值/computed 放入 composable                                  │
│                                       ▼                                        │
│ [处理] 副作用统一登记清理                                                      │
│                                       ▼                                        │
│ [处理] 返回值保持类型与命名清晰                                                │
│                                       ▼                                        │
│ [输出] 在组件作用域内调用并测试                                                │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### Axios 请求/响应拦截链

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Axios 请求/响应拦截链                                                          │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 调用方传入配置与 AbortSignal                                            │
│                                       ▼                                        │
│ [处理] 请求拦截器注入令牌/追踪 ID                                              │
│                                       ▼                                        │
│ [处理] Adapter 发请求并返回响应                                                │
│                                       ▼                                        │
│ [输出] 响应拦截器分类错误、刷新或透传业务错误                                  │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### Vue Router 导航守卫

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Vue Router 导航守卫                                                            │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] router.beforeEach 检查元数据与登录                                      │
│                                       ▼                                        │
│ [处理] 异步加载权限/角色                                                       │
│                                       ▼                                        │
│ [处理] 确认 next 或返回目标位置                                                │
│                                       ▼                                        │
│ [输出] 服务端 API 仍执行授权并记录拒绝                                         │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### Vite 构建与生产发布

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Vite 构建与生产发布                                                            │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 开发服务按 ESM 按需提供模块                                             │
│                                       ▼                                        │
│ [处理] Rollup 构建与代码分割                                                   │
│                                       ▼                                        │
│ [处理] 类型检查与单元测试                                                      │
│                                       ▼                                        │
│ [输出] 静态产物部署、缓存和 source map 策略                                    │
└────────────────────────────────────────────────────────────────────────────────┘
```

### 可运行案例：ref/reactive 与拦截器取消闭环

```typescript
import { ref, reactive, onUnmounted } from "vue";
import axios from "axios";

const query = ref("");
const form = reactive({ page: 1 });
const controller = new AbortController();
const client = axios.create({ baseURL: "/api", signal: controller.signal });

client.interceptors.request.use((config) => {
  config.headers.set("X-Trace-Id", crypto.randomUUID());
  return config;
});
client.interceptors.response.use(
  (response) => response,
  (error) => Promise.reject(error)
);

async function loadItems() {
  const { data } = await client.get("/items", { params: { q: query.value, page: form.page } });
  return data;
}
onUnmounted(() => controller.abort());
export { query, form, loadItems };
```

**预期结果**：type-check 通过；query.value 改变或 form.page 赋值可被模板追踪；组件卸载时请求收到取消信号；业务 500 继续进入调用方 catch，401 不会被无上限重试。

### 真实报错与修复

- **Property 'foo' does not exist on type ...**：先核对组件 props/Store 类型与导入，不用 as any 压掉错误；外部 JSON 先 unknown + schema 收窄再赋给状态。
- **Component is missing template or render function**：SFC 文件名/导入扩展或 script setup 导出方式错误；按脚手架检查构建日志和组件默认导出。
- **Cannot read properties of undefined (reading 'value')**：忘记导入 ref 或把 ref 当普通变量；检查自动导入配置并显式保留 .value 语义。
- **401 刷新风暴**：多个拦截器同时触发刷新或重试未限次；用单飞 Promise、队列与白名单路由，刷新失败立即终止。

### 老工程师的边界提醒

- 用 computed 表达派生值，避免 watch 同步两份真相；watch 只处理外部副作用，并负责取消旧请求。
- KeepAlive/页面离开会影响 onUnmounted 时机；对订阅、WebSocket、定时器与 AbortController 做可重复进入退出测试。
- Axios 拦截器真正处理的是 Promise 链；一次错误可能被多处 catch 重复提示，需约定集中提示与业务错误类型。
- 路由守卫是体验与导航控制，不是安全边界；每个 API 仍需认证、授权、参数校验和审计。

> [!WARNING]
> **安全与合规边界**：令牌不写入 localStorage 的未隔离共享脚本环境，优先受控 Cookie/内存与最小权限；严禁把后端授权只放在前端路由守卫。依赖、图标、字体和接口数据须合法授权，错误日志脱敏，禁止用 any 或内联 HTML 绕过类型与 XSS 防护。
