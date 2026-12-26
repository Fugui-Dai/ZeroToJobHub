# 现代 JavaScript 核心编程：ES6+ / 异步 / DOM / 事件循环（24 课 + 2 附录）

> **官方权威文档直链**（适配基线：`ECMAScript (ES2024+) · Node.js LTS` · 核验 `2026-12`）：[MDN JavaScript 指南](https://developer.mozilla.org/zh-CN/docs/Web/JavaScript/Guide) · [现代 JavaScript 教程](https://zh.javascript.info/) · [Node.js 官网](https://nodejs.org/)
> *安全提示：**永远警惕 `innerHTML` 拼接用户输入引发 XSS 漏洞！** 展示纯文本一律用 `textContent`！*

> **课程拆分说明**：已与 [《HTML5 与 CSS3 网页排版》](../html-css-js-foundation/HTML_CSS_JS_零基础到实战教程.html) 独立拆分！学完本课可无缝衔接 [《TypeScript 核心语言》](../typescript-language-course/TypeScript零基础到类型体操与工程实战教程.html) 与 [《Node.js 全栈》](../nodejs-fullstack-handbook/nodejs_fullstack_complete_handbook.html)。

## 阶段一：核心语法与常见怪癖避坑（第 1–7 课）
### 第 1 课 `【零基础必修】` `const`、`let` 与告别老古董 `var`
默认写 **`const`**，真要重新赋值才用 `let`；彻底告别变量提升作用域泄漏的 `var`！
### 第 2 课 `【零基础必修】` **永远用 `===`，告别坑人的 `==`！**
`"0" == 0`、`"" == false` 会做隐式类型强转导致无数灵异 Bug！一律使用严格相等 **`===` / `!==`**。
### 第 3 课 `【零基础必修】` 数据类型、引用拷贝与深/浅拷贝
原始值按值存；对象/数组按引用存！`{ ...obj }` 只是**浅拷贝**，嵌套对象现代可用原生 **`structuredClone(obj)`**！
### 第 4 课 `【核心必学】` 现代函数、箭头函数与默认/剩余参数
### 第 5 课 `【核心必学】` 解构赋值、可选链 `?.` 与空值合并 `??`
**注意 `??` vs `||`**：`0 || 10` 会错变 `10`！而 **`0 ?? 10` 正确保留 `0`！**（`??` 只在 `null/undefined` 时兜底！）。
### 第 6 课 `【核心必学】` 数组高阶 6 剑客：`map / filter / reduce / find / some / every`
### 第 7 课 `【核心必学】` `Map` / `Set` 与对象遍历（去重神技 `[...new Set(arr)]`）

<details>
<summary>自测：为什么分页参数或得分默认兜底时，const count = input ?? 10 比 const count = input || 10 更安全？</summary>
当 input 合法为 0 或空字符串时，|| 会把它当成假值误覆盖成 10；?? 只在左侧为 null 或 undefined 时才触发默认值！
</details>

## 阶段二：JS 灵魂：作用域、闭包、原型与 `this`（第 8–12 课）
### 第 8 课 `【核心必学】` 词法作用域与作用域链
### 第 9 课 `【核心必学】` **闭包（Closure）大白话与内存泄漏提醒**
内部函数记住了诞生时外部函数的局部变量（像背着一个私人小背包！）——防抖、节流、私密计数器全靠它！
### 第 10 课 `【核心必学】` `this` 指向 4 条铁律（看“谁调用它”！）
普通函数看调用点；箭头函数**没有自己的 `this`**，直接继承外层！
### 第 11 课 `【进阶精通】` 原型链与 `class` 语法糖本质
### 第 12 课 `【核心必学】` 浮点数坑与金额处理（同用整数“分”！）
JS 里 `0.1 + 0.2 === 0.30000000000000004`，**算钱绝不直接加减小数！**

## 阶段三：异步编程与事件循环 Event Loop（第 13–18 课）
### 第 13 课 `【核心必学】` 为什么 JS 是单线程却能同时发 10 个请求？
### 第 14 课 `【核心必学】` **`Event Loop`：宏任务 vs 微任务（面试必考！）**
执行顺序：**同步代码 → 清空所有微任务（`Promise.then / queueMicrotask`） → 渲染/下一轮宏任务（`setTimeout`）**！
### 第 15 课 `【核心必学】` `Promise` 链式与 `Promise.all` / `allSettled`
互不依赖的 3 个接口别傻等 `await a(); await b(); await c();`——用 **`Promise.all([a(), b(), c()])`** 并发省 2/3 时间！
### 第 16 课 `【核心必学】` `async / await` 与 `try / catch` 错误兜底
### 第 17 课 `【核心必学】` `fetch` 巨坑：**HTTP `404 / 500` 不会自动 reject！**
务必手动检查 **`if (!res.ok) throw new Error(...)`**！并用 `AbortController` 做请求超时与取消！
### 第 18 课 `【核心必学】` 防抖（Debounce）与节流（Throttle）手写直觉
搜索框输完停 300ms 再发请求用防抖；滚动监听每 100ms 触发一次用节流！

<details>
<summary>自测：用 fetch() 请求一个返回 HTTP 500 的后端接口时，catch 块会自动捕获到错误吗？</summary>
不会！fetch 只有在断网/CORS 阻断/超时中止等网络级失败时才会 reject；404 和 500 都会正常 resolve，必须检查 if (!res.ok) 手动抛错。
</details>

## 阶段四：DOM、事件委托、模块化与实战（第 19–24 课）
### 第 19 课 `【核心必学】` 安全 DOM 操作（`textContent` 防 XSS！）
### 第 20 课 `【核心必学】` 事件冒泡、捕获与 **事件委托**
给 1000 个列表按钮挂监听，只需在父 `<ul>` 上挂 1 个监听器用 `e.target.closest(...)`！
### 第 21 课 `【核心必学】` `localStorage` / `sessionStorage` / Cookie 边界
**绝不把高敏凭证存进普通 `localStorage` 暴露给 XSS 脚本！**
### 第 22 课 `【核心必学】` ES Modules（`import / export`）与告别全局变量污染
### 第 23 课 `【求职考证】` JS 高频面试 5 连问
`===` vs `==`、闭包、Event Loop 微任务宏任务、`Promise.all` vs `allSettled`、`this` 指向。
### 第 24 课 `【通关实战】` 纯 JS 异步关键词防抖搜索器（零框架）
用 `AbortController` 取消过期旧请求 + `textContent` 安全渲染 + 错误/加载/空状态三态处理！

<details>
<summary>自测：为什么绝不能把用户输入的昵称直接塞进 el.innerHTML = userInput？</summary>
若用户输入包含恶意 <script> 或事件属性标签（如 onerror），会被浏览器直接当作代码执行触发 XSS 窃取登录态。纯文本必须用 el.textContent。
</details>

## 附录
### 附录 A JS 核心速记
- 默认 `const` · 严格 `===` · 兜底 `??` · 安全深拷 `structuredClone` · 并发 `Promise.all` · 安全渲染 `textContent`。

### 附录 B 5 大 JS 高频坑
1. `fetch()` 忘查 `res.ok`。
2. 把 `0` 用 `||` 错误覆盖成默认值。
3. 互相独立的异步请求写成串行 `await`。
4. 拼接 `innerHTML` 引发 XSS。
5. 用 `==` 触发奇葩隐式类型转换。

## 附录 C：现代 JavaScript 核心高频手写与异步模板

### 1. 事件循环顺序实测（微任务永远抢在宏任务前！）
```js
console.log("1 sync");
setTimeout(() => console.log("4 macro: setTimeout"), 0);
Promise.resolve().then(() => console.log("3 micro: Promise.then"));
console.log("2 sync");
// 必然输出顺序：1 → 2 → 3 → 4
```

### 2. `fetch` 超时 + 错误状态检查（别忘 `res.ok`！）
```js
async function fetchJson(url, timeoutMs = 5000) {
  const ac = new AbortController();
  const timer = setTimeout(() => ac.abort(), timeoutMs);
  try {
    const res = await fetch(url, { signal: ac.signal });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return await res.json();
  } finally {
    clearTimeout(timer);
  }
}
```

### 3. 防抖（Debounce）与数组不可变更新
```js
const debounce = (fn, wait = 250) => {
  let t;
  return (...args) => { clearTimeout(t); t = setTimeout(() => fn(...args), wait); };
};
const todos = [{ id: 1, done: false }];
const updated = todos.map((x) => (x.id === 1 ? { ...x, done: true } : x)); // 不修改原数组
```

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 永远用 `===` 与 `!==`（彻底告别 `'' == 0`、`null == undefined` 魔幻行为）；判断数字注意 `NaN !== NaN`，用 `Number.isNaN()`。
2. 用 `fetch` 必须手动检查 **`if (!res.ok) throw ...`**（`404`/`500` 不会自动抛异常！），且涉及大整型 ID 务必按字符串处理防 `2^53-1` 失精。
3. 做对象深拷贝现代环境优先用原生 **`structuredClone(obj)`**，别再盲用 `JSON.parse(JSON.stringify())`（会默默丢掉 `Date`、`undefined` 和函数！）。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：把宏任务 `setTimeout(0)` 当比微任务 `Promise.then` 先跑、异步循环里用 `var` 或乱用 `forEach(async ...)` 导致顺序全乱、浅拷贝 `{...obj}` 改嵌套字段污染原状态。救火顺序：① 用 `for...of` 或 `Promise.all` 替代 `forEach(async)`；② 嵌套对象用 `structuredClone` 深拷贝；③ `catch` 绝不空写吞异常。

### 三、随身工具箱与老手组合口诀
- Chrome DevTools Console / Sources（条件断点 + `console.table()` 美化数组）
- ESLint + Prettier（自动拦掉漏 `await`、死变量与风格争议）
- Vitest（毫秒级现代单元测试）

> **组合用法口诀**：默认 `const` + 严格模式 `===` → 异步统一 `async/await` 配 `AbortController` 可取消 → 浏览器 Sources 断点与 Performance 排查卡顿。

### 四、「一招验真」带徒弟自检
- **通关动作**：不跑代码先纸上写出一段含同步代码、`setTimeout(0)`、`Promise.resolve().then()`、`async/await` 的精确打印顺序，再跑 `node` 验证是否全对。
