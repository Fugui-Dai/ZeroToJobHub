# JavaScript 与浏览器全链路：ES6+ / 异步 / DOM / BOM / 渲染与 Canvas（49 课 + 4 附录）

> **一分钟学习坐标**
> - **现行基线**：使用当前 Node.js LTS 或受支持浏览器；源码默认 const、严格相等、ESM，构建与测试版本锁定。
> - **主线范围**：解析到执行 → 事件循环 → 内存与对象
> - **完成证据**：
> - **边界提醒**：

> 官方文档直链（离线正文仅作参考，不加载外部资源）：[MDN JavaScript](https://developer.mozilla.org/zh-CN/docs/Web/JavaScript) · [MDN Web API / DOM / BOM](https://developer.mozilla.org/zh-CN/docs/Web/API) · [HTML 标准](https://html.spec.whatwg.org/) · [Chrome DevTools Performance](https://developer.chrome.com/docs/devtools/performance/)
>
> 版本基线：`ECMAScript 2024+ · WHATWG HTML/DOM · Web Animations · Canvas 2D · OffscreenCanvas`（具体 API 支持边界与性能策略以 MDN / WHATWG 官方最新文档及目标浏览器实测为准）。前置建议：已完成 `HTML5 语义化基础` 与 `CSS 现代布局精通`。

- **大白话地图（语言 + 浏览器双翼合璧）**：JavaScript 不只是 `const` / `Promise` / 数组方法，在网页里它天生带着 **DOM（改页面节点与事件）**、**BOM（控制窗口、地址栏、历史记录与剪贴板）** 以及 **浏览器渲染流水线（解析 → 布局 → 绘制 → GPU 合成）**。
- 本课将原先拆开的《JavaScript 核心编程》与《浏览器原理与 Canvas 2D》去重合并为一整条从入门到排障的主线，不再重复绕路。

### 主流开发工具 / IDE 与浏览器总览

| 工具 | 用途 | 规范建议 |
| :--- | :--- | :--- |
| **VS Code（ESLint / Prettier / TypeScript 扩展）**或 **WebStorm** | 编写调试脚本、类型提示与格式化 | 勿用系统记事本编写代码 |
| **Chrome DevTools（Elements / Network / Performance / Memory / Application）** | 录制主线程火焰图、抓强制回流、查堆快照与存储 | 所有“优化”先录基线再对比复测 |
| **Node.js LTS + pnpm + Vite** | 本地开发服务器与 Worker 模块打包测试 | 避免双击 `file://` 测试 Worker/Module/CORS |

## 阶段一：核心语法与常见怪癖避坑（第 1–7 课）

### 第 1 课 `【零基础必修】` 5 行 JS 让网页「点一下就变」——再认识 `const` 与 `let`

#### ① 痛点 / 画面感

光靠 HTML 和 CSS 做出来的网页，就像一张精美的海报——能看，但**点一下毫无反应**。JavaScript（简称 JS）就是给网页装上「大脑和手脚」的语言：让按钮点一下改文字、换颜色、弹提示、记次数。

#### ② 最小可跑步骤（1-2-3）

不用装任何环境！只需打开电脑自带的 Chrome / Edge 浏览器（二选一体验）：

- **方式 A（双击网页，推荐）**：新建 `hello-js.html`，粘贴下方代码保存后双击打开。
- **方式 B（控制台速试）**：在任意网页按 `F12` → 点 `Console`，粘贴下面 `<script>` 里的 5 行也能直接跑（改 `document.body.style.background = "lightyellow"` 立马变黄）。

```html
<!doctype html>
<html lang="zh-CN">
<head><meta charset="utf-8" /><title>我的第一段 JS</title></head>
<body>
  <h1 id="title">点按钮之前：我是普通标题</h1>
  <button id="btn" type="button">点我变身</button>
  <script>
    // 核心 5 行：抓按钮 -> 听点击 -> 变文字、换背景、弹提示
    let count = 0;
    const title = document.querySelector("#title");
    document.querySelector("#btn").addEventListener("click", () => {
      count += 1;
      title.textContent = `你已经点了 ${count} 次！背景也变色啦`;
      document.body.style.background = count % 2 === 1 ? "#fef3c7" : "#dbeafe";
    });
  </script>
</body>
</html>
```

#### ③ 预期效果 / 输出

- **刚打开时**：白底黑字，标题显示「点按钮之前：我是普通标题」，下方一个「点我变身」按钮。
- **第 1 次点击**：标题立刻变成「你已经点了 1 次！背景也变色啦」，整个页面背景变成**暖黄色**。
- **第 2 次点击**：数字自动跳成 `2`，背景切换成**浅蓝色**，每点一次都会实时累加切换！

#### 顺便记住 1 个最核心概念：变量抽屉 `const` 与 `let`

上面代码里你已经用到了两种「数据抽屉」：
- **`const`**（默认首选）：标签焊死的抽屉，不许重新指向别的东西（如 `const title = ...`）。
- **`let`**：允许改值的抽屉（如记录点击次数的 `let count = 0`）。

```js
const appName = "ZeroToJobHub"; // 不可重新赋值
let retryCount = 0;             // 允许重新赋值
retryCount += 1;

if (true) {
  let inner = "只在 if 里活着";
  console.log(appName, retryCount, inner); // 预期：ZeroToJobHub 1 只在 if 里活着
}
// console.log(inner); // 取消注释会立刻报 ReferenceError，绝不泄漏到外部
```

#### ④ 新手报错现场（先避开这两个坑）

- **坑 1：把 JS 代码直接写在 `<body>` 里没套 `<script>`** — 浏览器会把代码当普通文章原样印在网页上，一动不动。JS 必须放进 `<script>...</script>` 或 `.js` 文件里。
- **坑 2：误给 `const` 重新赋值，或变量名拼错大小写** — 控制台红字报错：
  - `TypeError: Assignment to constant variable.` → 把那个需要改值的 `const` 换成 `let`。
  - `ReferenceError: Title is not defined` → JS 区分大小写，`title` 和 `Title` 是两个变量。

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 工程规范（选读）</summary>

**为什么彻底告别老古董 `var`？** 老派 JS 只有 `var`，它没有大括号 `{}` 块级作用域——你在 `if` 或 `for` 里放进去的变量会漏到外面污染全局，还会「先使用后声明不报错（变量提升）」。现代 ES6+ 铁律：**默认全写 `const`，需要重新赋值才用 `let`**。

**`const` 常见误区**：`const user = { name: "小张" }` 约束的是「变量不能重新指向别的对象」（`user = {}` 会报错），但对象内部属性 `user.name = "老张"` 依然可以改；真要冻结内部属性得用 `Object.freeze()`。

**JavaScript 引擎架构（V8 是怎么跑 JS 的）**：

```text
JS 源码 (.js/.mjs)
   | 词法/语法解析
   v
AST 抽象语法树 -> Ignition 字节码解释器 -> TurboFan JIT 优化机器码
   | 运行时配合
   v
Call Stack + Heap + Event Loop(Microtask/Macrotask) + Web APIs
```

**ECMAScript 版本演进**：

| 版本 | 关键特性 |
| --- | --- |
| ES5 (2009) | 严格模式 `'use strict'`、JSON、`Array.map/filter/reduce` |
| ES6 / ES2015 | `let/const`、箭头函数、`class`、`Promise`、`import/export`、`Map/Set` |
| ES2017–2020 | `async/await`、可选链 `?.`、空值合并 `??`、`BigInt` |
| ES2022–2024 | 顶层 `await`、类私有字段 `#x`、`Object.hasOwn`、`toSorted()` |

**现代 JS 工程目录示例**：

```text
my-js-app/
├── package.json     # 项目元数据、scripts、"type": "module" 与依赖
├── index.html       # 入口（<script type="module" src="./src/main.js">）
└── src/
    ├── main.js      # 入口脚本
    ├── utils/       # 纯函数工具模块
    └── api/         # fetch / HTTP 请求封装
```

- **常见核心名词**：**`V8`**（Chrome 与 Node.js 使用的 JS 引擎）、**`DOM`**（文档对象模型）、**`BOM`**（浏览器对象模型，如 `window`/`location`/`history`）、**`ESM`**（标准 `import/export` 模块系统）、**`CommonJS`**（早期 Node.js `require()` 模块系统）。
- **主流开发工具**：写前端 / JS **首选 VS Code + Chrome DevTools**（无需安装 Java / JDK；如你本机已有 WebStorm 也可直接使用），切勿用系统记事本写代码。

</details>

### 第 2 课 `【零基础必修】` 永远用 `===`，告别坑人的 `==`

#### ① 痛点 / 画面感

JS 里最臭名昭著的坑就是双等号 `==`：它像个过度热心的中介，看两边类型不一样，就擅自帮你做隐式转换——结果整出 `"0" == 0` 为 `true`、`"" == false` 为 `true`、`[] == ![]` 也为 `true` 的魔幻名场面！

#### ② 最小可跑步骤（1-2-3）

1. 在任意网页按 `F12` 打开 `Console` 面板。
2. 完整粘贴下面 5 行代码并按 `Enter`。
3. 对比第 1 行和第 2 行的结果。

```js
console.log("0" == 0);          // true（危险的隐式强转！）
console.log("0" === 0);         // false（字符串 !== 数字，清晰安全）
console.log(null === undefined);// false
console.log(NaN === NaN);       // false（特例：NaN 谁都不等！）
console.log(Number.isNaN(NaN)); // true（判断 NaN 的唯一正解）
```

#### ③ 预期效果 / 输出

控制台会按顺序打印 5 行布尔值：`true`、`false`、`false`、`false`、`true`。

现代工程铁律：**永远使用严格相等 `===` 和严格不等 `!==`**，类型不同直接判 `false`。

#### ④ 新手报错现场

- **坑 1：表单 `<input>` 读出来的 `input.value` 永远是字符串**（如 `"18"`），跟数字 `18` 用 `===` 比较会得 `false`。正确做法是先显式转数字：`Number(input.value) === 18`。
- **坑 2：用 `x === NaN` 判断是否非法数字** — 永远返回 `false`！请用 `Number.isNaN(x)`。

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 工程规范（选读）</summary>

`==` 会按 ECMAScript 规范的 Abstract Equality Comparison 表格做多层强转（字符串转数字、布尔转数字、对象调用 `valueOf`/`toString`）。开启 ESLint `eqeqeq` 规则可在保存时自动拦掉所有 `==`/`!=`。

</details>

### 第 3 课 `【零基础必修】` 数据类型、引用拷贝与深/浅拷贝

#### ① 痛点 / 画面感

JS 数据分两大阵营：**原始类型**（`string`/`number`/`boolean`/`null`/`undefined`/`symbol`/`bigint`）和**引用类型**（对象、数组、函数）。

- 复制**原始类型**像**复印身份证**：在复印件上涂改，原件毫发无损。
- 直接写 `const b = a` 复制**对象**，相当于**配了同一间房的钥匙**：改 `b.meta.price`，会把 `a` 一起改掉！

#### ② 最小可跑步骤（1-2-3）

1. 按 `F12` 切到 `Console` 面板。
2. 粘贴下面 6 行代码按 `Enter`，比较浅拷贝和深拷贝。

```js
const origin = { name: "套餐A", meta: { price: 99 } };
const shallow = { ...origin };
const deep = structuredClone(origin);

shallow.meta.price = 199;
console.log("原对象被浅拷贝误伤:", origin.meta.price); // 预期：199
console.log("深拷贝毫发无损:", deep.meta.price);      // 预期：99
```

#### ③ 预期效果 / 输出

控制台打印：
- `原对象被浅拷贝误伤: 199`
- `深拷贝毫发无损: 99`

展开运算符 `{ ...origin }` 只是**浅拷贝**（只复制第一层，嵌套对象仍共用一把钥匙）；现代浏览器和 Node 17+ 做嵌套**深拷贝**，直接用原生 **`structuredClone(obj)`**。

#### ④ 新手报错现场

- **坑 1：老套路 `JSON.parse(JSON.stringify(obj))`** — 会悄悄删掉 `undefined` 属性、把 `Date` 变字符串、遇循环引用直接抛异常崩溃。
- **坑 2：往 `structuredClone()` 里塞函数或 DOM 节点** — 会报 `DataCloneError`（函数无法结构化克隆），只用于纯数据对象/数组/Date/Map/Set。

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 工程规范（选读）</summary>

原始值直接存放在栈（或引擎内联槽）里；引用类型的数据本体在堆内存（Heap），变量里只存指向它的内存地址。`structuredClone` 遵循 HTML Structured Clone 算法，天然支持循环引用、`Date`、`RegExp`、`Map`、`Set`、`ArrayBuffer`。

</details>

### 第 4 课 `【核心必学】` 现代函数、箭头函数与默认/剩余参数

函数是可复用的操作说明书。ES6 的**箭头函数 `=>`** 不只是少打一个 `function` 关键字，写回调时更清爽，单行表达式还能自动 `return`。

同时告别在函数里手写 `if (a === undefined) a = 1` 和难用的 `arguments`：直接用**默认参数**和**剩余参数 `...rest`**（自动打包成真数组），参数意图一眼看穿。

```js
// 默认参数 + 剩余参数 + 箭头函数简写
const calcTotal = (discount = 1, ...prices) =>
  prices.reduce((sum, p) => sum + p, 0) * discount;

console.log(calcTotal(0.8, 100, 50, 50)); // 预期：160
console.log(calcTotal(undefined, 30, 20)); // 预期：50（触发默认折扣 1）
```

- **新手最容易踩的坑**：用箭头函数直接返回对象字面量时写成 `const make = id => { id, ok: true }`，JS 引擎会把 `{}` 误当成函数体大括号，结果返回 `undefined`！ 正确写法必须给对象外面套一层小括号：`const make = id => ({ id, ok: true })`。

### 第 5 课 `【核心必学】` 解构赋值、可选链 `?.` 与空值合并 `??`

以前拿深层接口数据要写满屏恐怖的 `if (res && res.user && res.user.profile)`。现代 JS 送了三件顺手神兵：

- **解构赋值**：像精准拆快递，直接把对象里想要的字段拆成同名变量。
- **可选链 `?.`**：像安全探路杖，半路遇到 `null` / `undefined` 就停步返回 `undefined`，绝不崩白屏。
- **空值合并 `??`**：精准兜底，**只在左侧是 `null` 或 `undefined` 时才给默认值**，保护合法的 `0` 和 `""`。

```js
const resp = { user: { name: "林同学", score: 0 } };
const { name, score } = resp.user;
const city = resp.user?.address?.city ?? "未填写"; // 安全探路不报错

console.log(name, city);         // 预期：林同学 未填写
console.log(score || 60);        // 错误坑：60（把合法的 0 分误判成假！）
console.log(score ?? 60);        // 正确值：0（?? 只拦 null / undefined）
```

- **新手最容易踩的坑**：解构一个可能为 `null` 或 `undefined` 的对象（例如 `const { name } = apiData`），当场炸出 `TypeError: Cannot destructure property 'name' of 'undefined'`。
- 安全习惯是给源头加兜底：`const { name = "游客" } = apiData ?? {}`。
### 第 6 课 `【核心必学】` 数组高阶 6 剑客：`map / filter / reduce / find / some / every`

别再什么需求都手写 `for (let i = 0; i < arr.length; i++)` 了！这 6 个高阶方法**都不会修改原数组**（契合 React/Vue 不可变状态理念）：

- `map`：流水线逐个变形（10 个进 10 个出）；`filter`：筛子只留合格项。
- `reduce`：把整堆数据压成一个汇总结果（如求和）。
- `find`：找第一个命中元素；`some`：至少有一个满足吗；`every`：全都满足吗。

```js
const orders = [
  { id: 1, paid: true, cents: 2000 },
  { id: 2, paid: false, cents: 500 },
  { id: 3, paid: true, cents: 3500 },
];
const paidTotal = orders
  .filter((o) => o.paid)
  .map((o) => o.cents)
  .reduce((acc, n) => acc + n, 0);

console.log("已支付总额(分):", paidTotal);          // 预期：5500
console.log("存在未支付:", orders.some((o) => !o.paid)); // 预期：true
```

- **新手最容易踩的坑**：调用 `reduce` 时忘记传第二个参数（初始值 `0`），当数组恰好为空 `[]` 时直接抛出 `TypeError: Reduce of empty array with no initial value` 崩溃！
- 另外警惕 `arr.sort()` 和 `arr.reverse()` 会**原地篡改原数组**，现代 ES2023+ 请改用不伤原数组的 `arr.toSorted()` 和 `arr.toReversed()`。
### 第 7 课 `【核心必学】` `Map` / `Set` 与对象遍历（去重神技 `[...new Set(arr)]`）

普通对象 `{}` 的 key 只能是字符串或 Symbol，还自带原型属性容易撞名。现代集合给你两件利器：

- **`Map`**：真正的高性能键值字典，对象和数字都能直接当 key，自带 `.size` 统计个数。
- **`Set`**：不收重复成员的集合，数组去重只需一行 `[...new Set(arr)]`。

遍历普通对象时，告别容易扫出原型脏属性的 `for...in`，优先用 `Object.entries(obj)` 配合解构。

```js
const tags = ["js", "ts", "js", "node", "ts"];
const uniqueTags = [...new Set(tags)];
console.log(uniqueTags); // 预期：['js', 'ts', 'node']

const rates = new Map([["CNY", 1], ["USD", 7.2]]);
rates.set("EUR", 7.8);
for (const [currency, rate] of rates) {
  console.log(`${currency}: ${rate}`); // 预期依次打印 CNY: 1 / USD: 7.2 / EUR: 7.8
}
```

- **新手最容易踩的坑**：以为 `[...new Set(users)]` 能把两个内容一样的对象 `{ id: 1 }` 和 `{ id: 1 }` 去重，原因是两个对象引用地址不同，`Set` 会当成两个不同元素！
- 对象数组按 `id` 去重请用 `Map`：`[...new Map(users.map(u => [u.id, u])).values()]`。

## 阶段二：JS 灵魂：作用域、闭包、原型与 `this`（第 8–12 课）

### 第 8 课 `【核心必学】` 词法作用域与作用域链

**作用域**就是变量的「户籍管辖区」。JS 采用**词法作用域（静态作用域）**：函数能访问哪些外部变量，在**写下代码的物理位置**就拍板定死了，与后来在哪里调用无关。

在函数里找变量 `x` 时，引擎先翻自己口袋，没有就往外一层找，一路到全局作用域——这条「由内向外逐级上报」的路线就是**作用域链**。

```js
const site = "全局站点";
function outer() {
  const site = "外层模块";
  function inner() {
    console.log(site); // 顺着写代码时的外层找，找到 "外层模块"
  }
  return inner;
}
const fn = outer();
fn(); // 即使在全局调用，预期依然输出：外层模块
```

**新手最容易踩的坑**：内层变量和外层变量重名（变量遮蔽 Shadowing），导致内层修改的是局部变量，外层根本没变；或者在非严格模式下忘了写 `let`/`const` 直接 `x = 10`，悄悄在 `window`/`globalThis` 上造出了全局污染变量。

### 第 9 课 `【核心必学】` 闭包（Closure）大白话与内存泄漏提醒

面试官最爱问「什么是闭包」，背书不如记一个画面：**闭包就是内部函数离开老家时，顺手背走的「私人小背包」**。

正常情况下外层函数跑完，局部变量会被垃圾回收；但如果内部函数引用了外层局部变量并被返回出去继续活着，引擎就会打包放进小背包让它一直背着。防抖节流、私有状态封装、React Hooks 底层全靠闭包！

```js
function createCounter() {
  let count = 0; // 外面谁都碰不到，只能通过下面两个函数操作
  return {
    inc: () => ++count,
    get: () => count,
  };
}
const counter = createCounter();
console.log(counter.inc(), counter.inc(), counter.get()); // 预期：1 2 2
```

- **新手最容易踩的坑**：闭包背着的变量在函数被销毁前永远不会释放，如果你把一个监听事件或定时器的闭包里顺手引用了一个巨大的 DOM（网页文档结构树） 树或几十 MB 缓存数组，页面切换时又忘了 `removeEventListener` / `clearInterval`，内存就会只涨不跌导致页面越用越卡（内存泄漏）。

### 第 10 课 `【核心必学】` `this` 指向 4 条铁律（看“谁调用它”！）

掌握以下 4 条规则即可确定 `this` 指向：

1. **默认调用** `fn()`：严格模式下 `this` 是 `undefined`。
2. **对象方法调用** `obj.fn()`：**点号前面是谁，`this` 就是谁**。
3. **显式绑定** `fn.call(target)` / `apply` / `bind`：你指谁就是谁。
4. **`new Fn()`**：指向新造出来的实例。

**黄金特例**：**箭头函数没有自己的 `this`**，直接沿用诞生时外层作用域的 `this`，写 `setTimeout` 或数组回调时不会丢 `this`。

```js
const player = {
  name: "疾风剑豪",
  greet() {
    setTimeout(() => {
      // 箭头函数继承了 greet 里的 this（即 player）
      console.log(`你好，${this.name}`); // 预期输出：你好，疾风剑豪
    }, 10);
  },
};
player.greet();
const detached = player.greet;
// detached(); // 直接裸调会丢失 player（点号前没人了），报错或输出 undefined！
```

- **新手最容易踩的坑**：把对象的方法直接当回调传给按钮点击事件（如 `btn.addEventListener("click", player.greet)`），此时点号调用关系断开，`this` 变成了按钮 DOM 元素而非 `player`！
- 解决方法：要么包一层箭头函数 `() => player.greet()`，要么 `.bind(player)`。

### 第 11 课 `【进阶精通】` 原型链与 `class` 语法糖本质

Java/C++ 是先画类图纸再盖房子，JS 本质是原型委托模型——每个对象背后都指向一个「长辈对象（原型 `prototype`）」。

读 `dog.eat()` 时，先看 `dog` 自己有没有，没有就顺着原型链找 `Dog.prototype`、`Animal.prototype`，直到 `null`。ES6 的 **`class` 只是包在原型链外面的「语法糖」**，底层跑的依然是原型继承！

```js
class Animal {
  constructor(name) { this.name = name; }
  speak() { return `${this.name} 发出声音`; }
}
class Dog extends Animal {
  speak() { return `${this.name}: 汪汪！`; }
}
const d = new Dog("旺财");
console.log(d.speak());                        // 预期：旺财: 汪汪！
console.log(Object.getPrototypeOf(d) === Dog.prototype); // 预期：true
```

**新手最容易踩的坑**：避免往内置原型上乱挂方法（例如 `Array.prototype.mySum = ...`），这叫“污染原生原型”，一旦引入第三方库或者未来 JS 新标准推出同名方法，全项目直接炸锅！

### 第 12 课 `【核心必学】` 浮点数坑与金额处理（同用整数“分”！）

在浏览器控制台敲 `0.1 + 0.2`，结果竟是 `0.30000000000000004`！这不是 JS 独有的 Bug，而是 IEEE 754 双精度浮点数标准决定的（就像十进制写不尽 `1/3`）。

更隐蔽的是大整数坑：JS 安全整数上限是 `Number.MAX_SAFE_INTEGER`（约 16 位 `9007199254740991`），19 位雪花订单 ID 进 JSON 末尾全变 `0`！

**实战铁律**：**算钱一律转成整数「分」运算，展示再除 100；超长 ID 一律按字符串传输**。

```js
const priceCents = 1990; // 19.90 元存为 1990 分
const feeCents = 10;     // 0.10 元存为 10 分
const totalYuan = ((priceCents + feeCents) / 100).toFixed(2);
console.log("精准应付:", totalYuan); // 预期：精准应付: 20.00

// 超过 16 位的雪花 ID 必须用字符串或 BigInt
const orderId = "1829348129384712345";
console.log(orderId); // 完整无损
```

**新手最容易踩的坑**：以为用 `.toFixed(2)` 就能完美四舍五入，但 `1.005` 在二进制浮点里略小于 `1.005`，结果会吐出 `"1.00"` 而不是 `"1.01"`！电商和金融前端涉及复杂汇率与折扣时，直接用整数分或成熟高精度库 `decimal.js` / `big.js`。

## 阶段三：异步编程、事件循环与网络请求（第 13–21 课）

### 第 13 课 `【核心必学】` 为什么 JS 是单线程却能同时发 10 个请求？

如果 JS 只有一个主厨（单线程），为什么网页同时拉 10 个接口还能流畅滚动不卡死？答案在于**分工外包**：

- JS 引擎只负责炒菜（执行 JS 代码）；
- 浏览器和 Node 底层自带多线程「后勤部」（网络、定时器、文件 IO）。

发起 `fetch` 时，主厨只把单子递给网络部门，**不等结果立刻干下一件活**；200ms 后数据回来，回调排队等主厨空了去端菜——这就是「非阻塞异步 IO」。

```js
console.log("1. 客人点单（同步）");
setTimeout(() => console.log("3. 菜炒好了端上桌（异步回调）"), 100);
console.log("2. 服务员继续接待下一桌（同步不被阻塞）");
// 预期顺序：1 → 2 → 3
```

**新手最容易踩的坑**：在主线程里写超级耗时的同步死循环（比如直接遍历 1 亿次计算或解析几十 MB 同步 JSON），主厨被锁死在灶台前动弹不得，浏览器连点击按钮和渲染动画都卡死假死！重 CPU 任务请丢给 `Web Worker` 后台线程去算。

### 第 14 课 `【核心必学】` Event Loop：调用栈、宏任务与微任务队列

**事件循环（Event Loop）**就是主厨的叫号排班机制，任务队列分两级：

- **微任务（Microtask）= VIP 加塞通道**：`Promise.then/catch/finally`、`queueMicrotask`、`await` 后半段。
- **宏任务（Macrotask）= 普通排队区**：`setTimeout`、`setInterval`、IO 事件。

**排班铁律**：**先干完当前全部同步代码 → 一口气清空所有微任务（含微任务新产生的微任务）→ 必要时渲染页面 → 再取下一个宏任务**。

```js
console.log("A 同步");
setTimeout(() => console.log("D 宏任务 setTimeout"), 0);
Promise.resolve()
  .then(() => console.log("B 微任务1"))
  .then(() => console.log("C 微任务2"));
// 预期精确顺序：A 同步 → B 微任务1 → C 微任务2 → D 宏任务 setTimeout
```

**新手最容易踩的坑**：以为 `setTimeout(fn, 0)` 是“立刻执行”，它需要等当前同步代码和**全部微任务**清空后才会执行。而且如果微任务里递归无限产生新微任务，主线程会永远卡在清空微任务阶段，页面直接饿死无响应。

```text
┌───────────────────────────────────────────────────────────┐
│ 1. 执行一个宏任务（Script / setTimeout / 点击 / IO 回调）   │
│ 2. 清空全部微任务（Promise.then / queueMicrotask / Mutation）│
│ 3. 若到帧机会：rAF 回调 → Style → Layout → Paint → Composite│
│ 4. 取下一个宏任务，循环往复                                 │
└───────────────────────────────────────────────────────────┘
```

<!-- WIDGET:browser_loop_lab -->

### 第 15 课 `【核心必学】` `Promise` 链式与 `Promise.all` / `allSettled`

以前异步全靠回调套回调，写五层缩进像「回调地狱」。**`Promise`** 像餐厅给你的「取餐叫号牌」，只有三种不可逆状态：`pending`（等待）、`fulfilled`（已出餐）、`rejected`（做糊了）。

面对多个互不依赖的异步任务，别串行傻等：
- **`Promise.all`**：同时起飞，全部成功才一起返回结果数组；
- **`Promise.allSettled`**：即使个别接口挂了，其余成功的照常展示。

```js
const wait = (ms, val) => new Promise((r) => setTimeout(() => r(val), ms));

async function loadDashboard() {
  // 并发执行：总耗时约 100ms（而非串行的 100+100=200ms！）
  const [profile, stats] = await Promise.all([
    wait(100, { user: "小明" }),
    wait(100, { unread: 5 }),
  ]);
  console.log(profile.user, "未读:", stats.unread); // 预期：小明 未读: 5
}
loadDashboard();
```

- **新手最容易踩的坑**：写 `Promise.all([p1, p2, p3])` 时没意识到它是“一荣俱荣，一损俱损”——只要其中一个接口 500 报错，整个 `Promise.all` 立刻 reject，另外两个已经拿到的数据全作废！ 非核心模块（如推荐位、广告位）聚合务必改用 `Promise.allSettled`。

### 第 16 课 `【核心必学】` `async / await` 与 `try / catch` 错误兜底

`async / await` 不是多线程，它是 **`Promise` 的可读性语法糖**——让你像写同步代码一样从上往下写异步逻辑。

- 标记 `async` 的函数**必然返回一个 Promise**；
- 遇到 `await` 会暂停当前函数让出主线程，等结果回来再接着跑，并可直接用 `try / catch / finally` 统一兜底报错与关闭加载态。

```js
async function fetchUserName(ok) {
  try {
    const data = await (ok
      ? Promise.resolve({ name: "陈工" })
      : Promise.reject(new Error("网络超时")));
    return data.name;
  } catch (err) {
    console.warn("已降级处理:", err.message);
    return "匿名访客";
  }
}
fetchUserName(true).then(console.log);  // 预期：陈工
fetchUserName(false).then(console.log); // 预期警告后输出：匿名访客
```

- **新手最容易踩的坑**：在数组的 `.forEach(async item => { await save(item); })` 里用 `await`。 `forEach` 根本不会等待异步回调完成，循环瞬间跑完、顺序全乱还抓不住报错。
- 顺序执行请用 `for (const item of list) { await save(item); }`，并发执行请用 `await Promise.all(list.map(save))`。
### 第 17 课 `【核心必学】` `queueMicrotask` 边界与 `requestAnimationFrame` / `requestIdleCallback`

#### 1. `Promise` 调度与 `queueMicrotask` 的饥饿陷阱

- 递归调用 `queueMicrotask` 或无限链式 `Promise.resolve().then(loop)` 会**永久霸占步骤 2**，导致页面画面完全冻结、点击无响应，哪怕没有 `while (true)`。
- 重计算拆分必须让出到新宏任务（如 `setTimeout` / `scheduler.yield()`，以兼容性为准）或迁移至 Web Worker。

**实操验收**：观察 50 万次短循环直接微任务递归 vs 按 1 万次分批 `setTimeout(0)` 对动画帧率的影响。
<details>
<summary>参考要点</summary>
微任务不是“异步不卡顿”，它仍在同一帧渲染之前强制执行完毕。
</details>

#### 2. `requestAnimationFrame` 与 `requestIdleCallback`

`rAF` 与显示器刷新节奏对齐（60Hz ≈ 16.67ms，120Hz ≈ 8.33ms），且在后台隐藏标签页自动降频/暂停省电。`requestIdleCallback` 仅适合可丢弃的低优先级任务（日志批量上报、非关键预计算），且不同浏览器实现差异大，必须带 `{ timeout }` 或兜底。

**实操验收**：切换浏览器标签页到后台 5 秒再切回，记录 `rAF` 回调时间戳差值（可能高达 5,000ms）。
<details>
<summary>参考要点</summary>
不可把 `rAF` 当作精密后台定时器；动画运动必须基于真实时间差 `dt`。
</details>

### 第 18 课 `【核心必学】` `fetch` 巨坑、`AbortController` 与超时竞态
**一句话：fetch 巨坑、AbortController 与超时竞态。**

- 现代浏览器和受支持的 Node.js LTS（2026 视线为 Node 22/24/26，具体支持窗口以 nodejs.org 为准）都内置原生 `fetch()` 发网络请求。
- 旧资料里的 Node 16/18 均已 EOL，只能作为老项目迁移线索，不应作为新项目基线；但 90% 的新手第一次用 `fetch()` 仍会踩同一个坑：

**只要服务器给了响应，哪怕状态码是 `404` 或 `500`，`fetch` 仍算「通信成功」，不会进 `catch`！** 只有断网、域名失败或主动取消才会 reject。

此外，原生 `fetch` 默认没有超时时间，必须用 **`AbortController` + `AbortSignal.timeout(ms)`** 防止接口无限挂死。

```js
async function getJson(url, ms = 5000) {
  const res = await fetch(url, { signal: AbortSignal.timeout(ms) });
  if (!res.ok) {
    // 必写守门员！否则 404/500 会一路往下跑去解析报错 HTML 导致 JSON.parse 崩
    throw new Error(`请求失败: HTTP ${res.status}`);
  }
  return res.json();
}
// 使用示例：getJson("https://api.example.com/health").then(console.log).catch(console.error);
```

**新手最容易踩的坑**：既忘判 `if (!res.ok)`，又忘了 `res.json()` 本身也是异步返回 Promise 的（漏写 `await`），结果拿到一堆 `Promise { <pending> }` 还以为接口没返回数据。

---

#### 进阶实战：取消过期请求与超时兜底

两个最常见 `fetch` 陷阱：**① HTTP 404/500 不会进入 `catch`（必须检查 `res.ok`）；② 连续搜索时先发的慢请求晚返回，覆盖掉最新输入的结果（竞态）**。

```js
let activeController = null;

async function searchWithAbort(keyword, timeoutMs = 5000) {
  activeController?.abort(); // 立即取消上一次未完成请求
  const controller = new AbortController();
  activeController = controller;
  const timer = setTimeout(() => controller.abort(new Error("TIMEOUT")), timeoutMs);

  try {
    const res = await fetch(`/api/search?q=${encodeURIComponent(keyword)}`, {
      signal: controller.signal,
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return await res.json();
  } catch (err) {
    if (err instanceof DOMException && err.name === "AbortError") return null;
    throw err;
  } finally {
    clearTimeout(timer); // 务必释放定时器
  }
}
```

**实操验收**：用 DevTools `Network` Throttling 模拟快慢交错输入，确认只有最后一个搜索词的结果更新页面。
<details>
<summary>参考要点</summary>
请求结束必须在 `finally` 清理定时器，主动中止与真实网络故障分开处理，防止弹错误 toast 惊扰用户。
</details>

#### 2026 Node.js 基线：LTS、EOL 与浏览器运行时别混用

- Node.js 与浏览器共享部分语言和 Web API，但版本支持线完全不同。
- 旧教程里的 Node 16/18 已经 EOL（停止安全与维护更新），只能作为老项目迁移线索；2026 年新项目应在 **Node.js 22/24/26** 这条偶数版本演进线中，按 nodejs.org 的 LTS 时间表选择当前受支持的 Active LTS 或 Maintenance LTS。
- Node 22 进入维护阶段后仍可能接到安全更新，24/26 的活跃状态和具体补丁号以官网为准，本文不写死无法核实的微版本。

| 选择 | 判断方式 | 工程动作 |
|---|---|---|
| 新项目 | 选择当前 Active LTS | 在 `package.json` 的 `engines`、`.nvmrc` 与 CI 中统一声明 |
| 老项目 | 先扫描实际运行时和锁文件 | Node 16/18 已 EOL，列入迁移升级清单，不在其上继续加新依赖 |
| 浏览器代码 | 以目标浏览器支持矩阵为准 | 不用 Node 专有 API 冒充浏览器标准 API |

- `fetch`、`AbortController`、Worker 和测试运行器在不同宿主的实现细节仍有差异。 升级 Node 前先跑 `node --version`、`npm ci`（或团队包管理器）、`node --test` 与构建任务，再检查原生插件 ABI、ESM/CommonJS 互操作和 TLS/代理行为。
- 不要因为本机 `node -v` 很新就认为生产也安全，容器基础镜像、CI Runner 和部署脚本同样要锁版本。
### 第 19 课 `【核心必学】` 防抖（Debounce）、节流（Throttle）与 `passive` 滚动性能
#### 核心内容

**一句话：防抖（Debounce）、节流（Throttle）与 passive 滚动性能。**

这两个高频手写题用生活场景一秒区分（底层全靠第 9 课的**闭包**记住定时器或时间戳）：

- **防抖（Debounce）= 坐电梯**：最后一人进门等 3 秒再关门，第 2 秒又来人就重新计时（适合搜索框输入、窗口 resize）。
- **节流（Throttle）= 技能冷却 CD**：不管你一秒狂按 20 次，每 500ms 最多释放 1 次（适合滚动加载、防连点重复下单）。

```js
// 防抖：停止触发 wait 毫秒后才真正执行最后一次
function debounce(fn, wait = 300) {
  let timer = null;
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), wait);
  };
}

// 节流：每 interval 毫秒内最多执行一次
function throttle(fn, interval = 300) {
  let last = 0;
  return (...args) => {
    const now = Date.now();
    if (now - last >= interval) { last = now; fn(...args); }
  };
}
const search = debounce((kw) => console.log("发请求搜索:", kw), 200);
search("j"); search("js"); // 200ms 后只会打印一次：发请求搜索: js
```

**新手最容易踩的坑**：在 React/Vue 组件每次重新渲染时原地调用 `debounce(...)`，每次渲染都造出一个全新的闭包定时器，结果防抖彻底失效！包装后的防抖函数必须只创建一次（如放组件外或用 `useMemo` 稳定引用）。

---

#### 浏览器滚动优化：`{ passive: true }` 与 `rAF` 节流

`touchstart`/`wheel`/`scroll` 监听器若未声明 **`{ passive: true }`**，浏览器在滚动合成前必须等待 JS 确认是否调用 `preventDefault()`，导致滚动掉帧。

```js
// 滚动读取合并至 rAF，且显式声明 passive: true
let ticking = false;
window.addEventListener(
  "scroll",
  () => {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(() => {
      updateProgressBar(window.scrollY);
      ticking = false;
    });
  },
  { passive: true },
);

// 防抖（Debounce）：停止输入 250ms 后才触发一次搜索
function debounce(fn, delay = 250) {
  let timer = 0;
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), delay);
  };
}
```

**实操验收**：对比未加与加上 `passive: true` 后 DevTools Console 是否消除滚动阻塞告警，并验证快速敲字仅发 1 次防抖请求。
<details>
<summary>参考要点</summary>
防抖看“安静多久执行一次”，节流看“固定频率最多执行一次”；网络搜索防抖还需配合 `AbortController` 取消过期请求。
</details>
### 第 20 课 `【核心必学】` 流式响应、SSE 与 `ReadableStream`

TCP 分块到达的 `Uint8Array` **不对齐业务消息边界**（一条 JSON 可能被劈成两半，或多条粘在同一块）。必须使用 `TextDecoder({ stream: true })` 处理 UTF-8 多字节字符，并按 `\n` 缓冲拼接：

```js
async function readNdjsonStream(response, onMessage, signal) {
  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  signal?.addEventListener("abort", () => reader.cancel(), { once: true });

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const lines = buffer.split("\n");
    buffer = lines.pop() ?? ""; // 保留最后不完整半行
    for (const line of lines) {
      if (line.trim()) onMessage(JSON.parse(line));
    }
  }
  buffer += decoder.decode();
  if (buffer.trim()) onMessage(JSON.parse(buffer));
}
```

**实操验收**：手动把一段含中文的 JSON 行按字节对半切分送入解析器，验证不出现乱码或 `JSON.parse` 截断报错。
<details>
<summary>参考要点</summary>
未设 `{ stream: true }` 会将跨块 UTF-8 中文拆成替换字符 ``；取消流必须调用 `reader.cancel()`。
</details>

### 第 21 课 `【核心必学】` CORS、预检 `OPTIONS` 与凭据铁律

**同源判定三要素**：协议 + 主机名 + 端口完全一致。CORS（跨域资源共享） 是**服务端授权浏览器放宽 JS 跨源读取**的响应头协议，**不是用户认证机制**（`curl` 等非浏览器工具直接绕过 CORS）。

| 场景 | 必须服务端返回的响应头 | 错误配置结果 |
| :--- | :--- | :--- |
| 公开匿名 JSON 接口 | `Access-Control-Allow-Origin: *` | 正常 |
| 携带 Cookie / `Authorization` | `Access-Control-Allow-Origin: https://app.example.com`（**精确来源**）+ `Access-Control-Allow-Credentials: true` | 返回 `*` 直接被浏览器拦截 |
| 非简单请求（如 `Content-Type: application/json`、自定义头） | 处理 `OPTIONS` 预检返回 `Allow-Methods`、`Allow-Headers`、`204` | 预检失败报 `CORS error` |

**实操验收**：在 DevTools `Network` 查看跨域 `POST application/json` 的两条记录（`OPTIONS` 预检 + 实际 `POST`），核对响应头。
<details>
<summary>参考要点</summary>
CORS 报错只能由服务端配置修复（或开发期 Vite proxy 代理同源转发），前端加 `mode: "no-cors"` 只会让响应变为不可读 opaque。
</details>

## 阶段四：DOM、事件、BOM、存储与模块化（第 22–29 课）

### 第 22 课 `【核心必学】` DOM 查询、遍历与选择器成本（live vs 静态集合）

`getElementById` 直查哈希表；`querySelectorAll` 返回**静态 NodeList**；`getElementsByClassName` / `children` 返回**实时（live）HTMLCollection**。

```js
// 错误：在 live 集合边遍历边删除（跳过一半元素！）
const items = document.getElementsByClassName("row");
for (let i = 0; i < items.length; i++) items[i].remove();

// 正确：先转为静态快照再删除
for (const el of Array.from(document.getElementsByClassName("row"))) {
  el.remove();
}
```

**实操验收**：在循环外缓存容器引用，用 `performance.now()` 对比循环内重复 `querySelector` 的开销。
<details>
<summary>参考要点</summary>
真正的瓶颈常是“循环内重复查询”与误操作 live 集合；缓存节点引用前确认节点不会被整体替换。
</details>

### 第 23 课 `【核心必学】` 安全 DOM 操作（`textContent` 防 XSS）与 `DocumentFragment` 批量更新

浏览器把 HTML 解析成可编程的「家族树」，就是 **DOM**。你可以用 `document.querySelector()` 抓元素、改文字、插节点。

但这里埋着前端头号安全红线 **XSS（跨站脚本攻击）**：若把用户输入直接塞进 `el.innerHTML`，填一句 `<img src=x onerror="alert('盗号')">` 就会当真执行恶意代码！

**安全铁律**：**展示任何来自用户或后端的纯文本，100% 使用 `textContent`**，浏览器会老老实实当纯文字显示。

```js
function renderComment(container, author, content) {
  const li = document.createElement("li");
  const strong = document.createElement("strong");
  strong.textContent = `${author}：`; // 自动转义 HTML，绝对防 XSS
  const span = document.createElement("span");
  span.textContent = content;
  li.append(strong, span);
  container.append(li);
}
// 即使 content 是 "<script>alert(1)</script>"，也只会原样安全显示为文本
```

- **新手最容易踩的坑**：在 `for` 循环里每循环一次就 `list.appendChild(li)` 并且同步读取 `el.offsetHeight`，导致浏览器连续触发上千次页面重排（Layout Thrashing）卡成幻灯片！
- 批量插节点请先装进内存盒子 `document.createDocumentFragment()`，最后一次性 `append` 上树。

---

#### 进阶：离屏批次挂载（避免反复触碰主文档树）

`DocumentFragment` 是内存中的轻量离屏节点容器，往里 `append` 1,000 个元素不触碰主文档树，最后一次性挂载。

```js
const frag = document.createDocumentFragment();
for (let i = 0; i < 1000; i++) {
  const li = document.createElement("li");
  li.textContent = `条目 ${i + 1}`; // 严禁用 innerHTML 拼不可信字符串（防 XSS）
  frag.append(li);
}
listEl.append(frag);
```

**安全红线**：凡展示用户或接口不可信文本，一律使用 **`textContent`**，严禁拼接 `innerHTML` / `insertAdjacentHTML`。

**实操验收**：对比逐条 `listEl.append` 与 `DocumentFragment` 一次性挂载的 `Performance` 火焰图差异。
<details>
<summary>参考要点</summary>
若最终需插入上万节点，仅用片段仍会卡顿——应改为分页、虚拟滚动或按帧分片调度。
</details>

### 第 24 课 `【核心必学】` 事件传播：捕获、目标与冒泡

一次点击经过 3 阶段：**捕获（window → 目标父级）→ 目标（target）→ 冒泡（目标父级 → window）**。

```js
const parent = document.getElementById("parent");
const child = document.getElementById("child");

parent.addEventListener("click", () => console.log("1. parent capture"), true);
child.addEventListener("click", () => console.log("2. child target"));
parent.addEventListener("click", () => console.log("3. parent bubble"));
```

易混淆区分：`stopPropagation()` 阻止向后续节点传播（不阻同节点其他监听）；`stopImmediatePropagation()` 连同节点剩余监听一并阻止；`preventDefault()` **仅取消浏览器默认行为**（如 `<a>` 跳转、表单提交），不影响冒泡。

**实操验收**：点击 `#child` 验证控制台输出顺序，再测 `stopPropagation()` 与 `preventDefault()` 各自效果。
<details>
<summary>参考要点</summary>
捕获下行、目标触发、冒泡上行；勿在全局滥用 `stopPropagation()`，以免破坏分析统计与无头组件关闭逻辑。
</details>

### 第 25 课 `【核心必学】` 事件委托与动态列表（`e.target.closest()` 铁律）

点击列表里的按钮时，事件像水底冒出的气泡，从按钮一路往上传给 `<li>`、`<ul>`、`<body>` 直到 `document`——这就是**事件冒泡**（反向从外往内叫捕获）。

利用冒泡就能用上省内存神技 **事件委托**：1000 个动态按钮不必绑 1000 个监听器，只需在共同父级 `<ul>` 上挂 **1 个监听器**，再用 `e.target.closest("button")` 认出点的是哪颗，后续新增的按钮也自动生效。

```js
// 只需在父容器挂 1 个监听，统管成百上千个子按钮
const listEl = document.querySelector("#todo-list");
listEl?.addEventListener("click", (e) => {
  const delBtn = e.target.closest("button[data-action='delete']");
  if (!delBtn) return; // 点到空白处直接忽略
  const id = delBtn.dataset.id;
  console.log("准备删除任务 ID:", id);
});
```

- **新手最容易踩的坑**：直接判断 `e.target.tagName === "BUTTON"`，结果按钮里面包了个 `<span>` 图标，用户点在图标上时 `e.target` 是 `<span>` 而不是 `<button>`，点击竟然没反应！
- 永远用 **`e.target.closest("button")`** 向上寻找最近的按钮祖先，稳如泰山。

---

#### 进阶：边界校验与不冒泡事件

在稳定父容器上只绑定 **1 个**监听器，利用冒泡 + `closest()` 处理任意动态增删的子项：

```js
const list = document.getElementById("todo-list");
list?.addEventListener("click", (event) => {
  const target = event.target;
  if (!(target instanceof Element)) return;
  const btn = target.closest("button[data-action='delete']");
  if (!btn || !list.contains(btn)) return; // 防止匹配到外层或已离树节点

  const row = btn.closest("li[data-id]");
  row?.remove();
});
```

不冒泡事件（如 `focus`/`blur`、`mouseenter`/`mouseleave`、`scroll`）须改用 `focusin`/`focusout` 或在捕获阶段监听（`{ capture: true }`）。

**实操验收**：往列表动态插入 1,000 行含 `<svg>` 图标的删除按钮，点击图标内部仍准确删除对应行。
<details>
<summary>参考要点</summary>
`event.target` 可能是按钮内部的 `<span>`/`<svg>`，必须用 `closest()` 回溯目标控件并校验 `container.contains(btn)`。
</details>

### 第 26 课 `【核心必学】` BOM（`window` / `location` / `history` / `navigator`）与单页路由

如果说 **DOM** 管的是「网页里的标签和文字」，那 **BOM（Browser Object Model，浏览器对象模型）** 管的就是「浏览器壳子本身」——它们**都属于浏览器端 JavaScript 的内建能力**，全局直接可用：

| BOM 核心对象 | 一句话人话作用 | 常见高频用法 |
| :--- | :--- | :--- |
| **`window`** | 浏览器窗口总管家（也是全局对象） | `innerWidth`、`scrollTo()`、`open()`、`matchMedia()`、`setTimeout()` |
| **`location`** | 地址栏读写器 | `location.href`、`location.pathname`、`new URLSearchParams(location.search)` |
| **`history`** | 前进 / 后退历史栈 | `history.back()`、`history.pushState()`、`history.replaceState()` |
| **`navigator`** | 浏览器与设备信息 | `navigator.language`、`navigator.onLine`、`navigator.clipboard` |
| **`screen`** | 显示器屏幕参数 | `screen.width`、`screen.height` |

```js
// 读取地址栏查询参数（比手写正则切割稳 100 倍）
const params = new URLSearchParams(location.search);
const page = Number(params.get("page") || 1);
const isDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
console.log({ path: location.pathname, page, isDark, online: navigator.onLine });
```

---

#### 单页路由核心：Hash 路由 vs History 路由

| 路由模式 | URL 示例 | 刷新深层路径要求 | 适用场景 |
| :--- | :--- | :--- | :--- |
| Hash 路由 | `https://site/#/orders/1` | 无需服务端特殊配置 | 纯静态离线托管 / 嵌入页面 |
| History 路由 | `https://site/orders/1` | 服务端须将未知非静态路径回退至 `index.html`（SPA Fallback） | 正式 Web 应用与 SEO 配合 |

```js
function navigate(path) {
  history.pushState({ path }, "", path); // 不会触发 popstate，须主动调 render
  renderRoute(path);
}
window.addEventListener("popstate", () => renderRoute(location.pathname));
```

**实操验收**：实现含前进/后退的 2 页最小 History 路由，说明直接按 `F5` 刷新 `/orders/1` 时 Nginx/Vite 需配何种回退规则。
<details>
<summary>参考要点</summary>
`pushState` 只改地址栏与历史栈，不自动加载资源；404 页面须返回正确 HTTP 状态码而非伪装成 200。
</details>

### 第 27 课 `【核心必学】` 观察者、表单、剪贴板与文件 API

三类现代观察者取代高频 `scroll` / `setInterval` 轮询：
- `IntersectionObserver`：懒加载、曝光埋点、吸顶切换。
- `ResizeObserver`：自适应容器、ECharts/Canvas 尺寸同步。
- `MutationObserver`：监听 DOM 结构/属性变化（回调在微任务批处理）。

```js
// Clipboard API 依赖 HTTPS / localhost 安全上下文 + 用户手势，务必捕获权限拒绝
async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    return false; // 降级提示用户手动复制，勿静默吞错
  }
}
```

读取本地图片生成预览时使用 `const url = URL.createObjectURL(file)`，使用完毕后必须调用 **`URL.revokeObjectURL(url)`** 释放内存。

**实操验收**：实现观察元素进入视口加载图片并调用 `io.unobserve(el)`；测试拒绝剪贴板权限时的 UI 降级提示。
<details>
<summary>参考要点</summary>
观察器在组件卸载或不再需要时必须 `disconnect()`，避免游离 DOM 泄漏。
</details>

### 第 28 课 `【核心必学】` 浏览器存储全景与同源安全边界（`localStorage` / Cookie / IndexedDB）

浏览器给了前端三个「随身记事本」：

- **`localStorage`**：永久记事本（约 5MB，关浏览器还在，适合存主题深浅色、草稿）。
- **`sessionStorage`**：当前标签页临时便签（关标签就没，适合多步表单暂存）。
- **`Cookie`**：每次同源请求都会自动贴在信封上的小邮票（仅 4KB）。

#### 安全红线

**`localStorage` 对页面上所有 JS 完全透明，绝不能存高敏登录凭证（如 Refresh Token）！** 敏感登录态应由后端种 **`HttpOnly + Secure + SameSite` Cookie**，让 JS 摸不到。

```js
// 安全读写 JSON 配置（带容错防隐私模式或脏数据崩）
function saveTheme(theme) {
  try {
    localStorage.setItem("app_theme", JSON.stringify({ theme, at: Date.now() }));
  } catch { /* 无痕模式或存满时优雅降级 */ }
}
function loadTheme() {
  try {
    return JSON.parse(localStorage.getItem("app_theme") || "{}").theme ?? "light";
  } catch { return "light"; }
}
```

- **新手最容易踩的坑**：忘了 `localStorage` **只能存字符串**，直接 `localStorage.setItem("user", { a: 1 })`，存进去的是毫无用处的 `"[object Object]"`；取出布尔值 `"false"` 直接放进 `if ("false")` 判断居然为真！
- 读写对象/布尔值务必走 `JSON.stringify` / `JSON.parse` 并包 `try/catch`。

---

#### 浏览器存储全景对比（含 `IndexedDB` / `Cache Storage` / `OPFS`）

| 存储方案 | 典型容量 | 同步/异步 | 随请求自动发送 | 安全边界 |
| :--- | :--- | :--- | :--- | :--- |
| **Cookie** | 约 4 KB | 同步 API（`HttpOnly` 下 JS 不可读） | 是 | 设 `HttpOnly` + `Secure` + `SameSite=Lax` 存会话令牌 |
| **`localStorage`** | 约 5 MB | **同步（阻塞主线程）** | 否 | **任何同源 XSS（跨站脚本攻击） 都能窃取，禁存秘密/密码/长期令牌** |
| **`sessionStorage`** | 约 5 MB | 同步 | 否 | 仅当前标签页有效，XSS 同样可读 |
| **IndexedDB** | 大（受配额约束） | 异步 + 事务 | 否 | 结构化离线缓存、草稿与大数据表 |
| **Cache Storage** | 大（受配额约束） | 异步 | 否 | Service Worker 缓存 `Request`/`Response`（需版本清理） |
| **OPFS** | 大 | 异步（Worker 内可同步句柄） | 否 | 大型离线文件、音视频/SQLite-Wasm |

**实操验收**：检查 DevTools `Application` 面板各存储项，把错放在 `localStorage` 的敏感凭证迁回 `HttpOnly Cookie` 设计。
<details>
<summary>参考要点</summary>
所有客户端存储皆可视为用户可控不可信输入，读写时需做结构与类型校验。
</details>
### 第 29 课 `【核心必学】` ES Modules（`import / export`）与告别全局变量污染

早年网页引入 5 个 `<script>` 全挤在全局 `window` 里，A 文件和 B 文件都写了 `format()`，当场互相覆盖。

**ES Modules（ESM）**给每个 `.js` 文件盖了独立房间：变量默认私有，对外提供就写 **`export`**，要用别人的就 **`import`**。浏览器标签加 `type="module"`，Node.js 在 `package.json` 写 `"type": "module"`，即享原生模块化和自动严格模式。

```js
// math.js — 推荐优先使用命名导出，方便重构和 Tree-shaking
export const TAX_RATE = 0.06;
export function addTax(cents) {
  return Math.round(cents * (1 + TAX_RATE));
}

// main.js — 按需导入（浏览器原生 ESM 需带 .js 后缀）
import { addTax } from "./math.js";
console.log("含税价(分):", addTax(1000)); // 预期：含税价(分): 1060
```

- **新手最容易踩的坑**：一是在本地双击打开 `file://` HTML 文件跑 `type="module"` 会被浏览器 CORS 安全策略拦截，开发务必用本地服务器（如 `npx serve` 或 Vite）；二是混用老式 Node `require()`（CommonJS）和现代 `import`（ESM）导致报错，新项目统一全面拥抱 ESM。

## 阶段五：浏览器渲染原理（第 30–35 课）

### 第 30 课 `【零基础必修】` 输入 URL 到像素上屏：先建立全链路地图

页面加载至少包含 4 个独立里程碑：**TTFB**（首字节到达）→ **FCP**（首个文字/背景绘制）→ **LCP**（最大首屏内容出现）→ **INP**（用户点击到下一帧视觉响应的交互延迟）。

**实操验收**：打开 `Network` + `Performance` 录制一张静态 HTML + CSS 背景图页面，标出 TTFB、DOMContentLoaded、load 与 FCP 时间点。
<details>
<summary>参考要点</summary>
分“导航与网络 → 解析与样式 → 布局绘制合成”三段；每一段都可能成为首屏慢或交互卡顿的独立瓶颈。
</details>

### 第 31 课 `【零基础必修】` 浏览器多进程架构与渲染线程

现代 Chromium 系浏览器通常分离出：Browser 主进程（UI/标签/权限）、Network 服务、GPU 进程，以及按站点隔离（Site Isolation）的 Renderer 进程。同一文档的 **JS 执行、样式计算、布局、绘制命令生成**大多抢占同一条渲染主线程。

```js
// 阻塞演示：同步死循环占满主线程 2 秒，期间点击按钮、GIF、CSS hover 全都冻结
function blockMainThread(ms = 2000) {
  const end = performance.now() + ms;
  while (performance.now() < end) {
    // 占用主线程（仅限本地实验，禁入生产）
  }
}
```

**实操验收**：打开 Chrome 任务管理器（`Shift+Esc`）查看进程分布，并复现长任务（>50ms）如何延迟按钮响应。
<details>
<summary>参考要点</summary>
主线程单通道处理 JS 与大部分渲染阶段；一个 500ms 同步任务直接让页面掉帧 30 帧且无视点击输入。
</details>

### 第 32 课 `【零基础必修】` HTML 字节流、预加载扫描器与 DOM 构建

- 解析器遇到普通 `<script>` 暂停建树并等待执行；`defer` 与 `type="module"` 并行下载并在 HTML 解析完后按顺序执行；`async` 下载完毕立即执行（不保顺序）。
- **预加载扫描器（Preload Scanner）** 会提前扫字节流并行拉取图片/CSS/JS，但JS 运行后动态 `document.createElement("img")` 插入的资源无法享受提前扫描。

**实操验收**：用 `Network` 瀑布图对比普通、`defer`、`async` 三种脚本与 `DOMContentLoaded`、`load` 竖线（蓝线/红线）的相对位置。
<details>
<summary>参考要点</summary>
DOM 是浏览器解析后生成的活对象树，不等同源码文本；常规业务脚本一律加 `defer` 或 `type="module"`。
</details>
### 第 33 课 `【零基础必修】` CSSOM、层叠与计算样式

CSS 解析成规则树后，经来源与 `!important` → `@layer` 层叠层 → 选择器优先级（ID > class/属性/伪类 > 标签）→ 文档先后顺序，再结合继承与初始值算出每个元素的最终 Computed Style。浏览器**从右向左**匹配选择器（先找最右边的 `a` 再向上查祖先）。

```css
/* 低效且易脆弱：过深后代选择器 */
div.page main section div.card ul li a span { color: #334155; }

/* 高效且可维护：扁平语义类 */
.card-link-label { color: #334155; }
```

**实操验收**：写 3 组冲突样式预测颜色，用 `Elements → Computed` 核验胜出规则与被划掉的来源。
<details>
<summary>参考要点</summary>
只有当样式规则变化并标记脏节点时才会触发重算（Recalculate Style）；扁平类名减少匹配范围与权重战争。
</details>

### 第 34 课 `【核心必学】` 渲染树、布局与像素不是一回事

`display: none` 节点不进入渲染树（不占几何空间）；`visibility: hidden` 与 `opacity: 0` 仍占几何空间参与布局。

| 修改属性类别 | 典型属性 | 触发管线阶段 | 成本 |
| :--- | :--- | :--- | :--- |
| 几何属性 | `width`、`height`、`top`、`left`、`margin`、`font-size` | Layout → Paint → Composite | 最高 |
| 视觉绘制属性 | `color`、`background-color`、`box-shadow`、`border-color` | Paint → Composite | 中 |
| 合成友好属性 | `transform`、`opacity`（满足图层前提） | Composite（常绕过主线程布局重绘） | 最低 |

**实操验收**：分别动态修改 `width`、`color`、`transform`，在 `Performance` 面板核验触发轨道差异。
<details>
<summary>参考要点</summary>
几何变化牵动周围兄弟节点，视觉变化重刷像素，合成变化由 GPU 直接搬运已有纹理。
</details>

### 第 35 课 `【核心必学】` 回流、重绘与合成的排查顺序

循环中交替**写入样式 → 立即读取几何值（`offsetWidth` / `getBoundingClientRect()` / `scrollTop`）**，浏览器被迫丢弃批处理队列立即同步重排，称为 **Forced Synchronous Layout（布局抖动）**。

```js
// 错误：每次写完立刻读，触发 N 次强制同步回流（Layout Thrashing）
for (const el of boxes) {
  el.style.width = `${el.offsetWidth + 10}px`;
}

// 正确：读阶段与写阶段彻底分离
const widths = boxes.map((el) => el.offsetWidth);
boxes.forEach((el, i) => {
  el.style.width = `${widths[i] + 10}px`;
});
```

**实操验收**：用 `Performance` 录制 200 个元素的读写交错与读写分离版本，观察紫色 `Layout` 条纹与耗时变化。
<details>
<summary>参考要点</summary>
读写分批即可消灭绝大多数布局抖动；`will-change` 与 `contain` 仅在证据明确时局部使用。
</details>

## 阶段六：Canvas 2D、动画与 Worker（第 36–42 课）

### 第 36 课 `【核心必学】` Canvas 2D 上下文、路径与状态栈

Canvas 2D 是**即时模式位图**：绘制完成即合并为像素，不保留可点击的 DOM 对象。每次开启新图形必调 `beginPath()`，每次变换/裁切/样式修改用 `save()` 与 `restore()` 成对保护：

```js
const ctx = canvas.getContext("2d");
ctx.save();
ctx.translate(40, 40);
ctx.beginPath();
ctx.roundRect(0, 0, 180, 90, 12);
ctx.clip(); // 裁切只作用于 save/restore 之间
ctx.fillStyle = "#2563eb";
ctx.fillRect(0, 0, 180, 90);
ctx.restore(); // 坐标系与裁切区域全部还原
```

**实操验收**：在 Canvas 中绘制两段独立颜色线条，验证忘记写 `beginPath()` 会导致前一段线条被新颜色重描。
<details>
<summary>参考要点</summary>
Canvas 内的文字与按钮无法被读屏器和 `Tab` 访问，交互区域须自行维护几何命中检测并外挂可访问替代 DOM。
</details>

### 第 37 课 `【核心必学】` HiDPI 画布与 devicePixelRatio

只改 CSS 宽高（`width: 400px`）拉伸默认 `300×150` 位图缓冲会在高清屏严重发糊。正确公式：**位图缓冲 = CSS 逻辑像素 × `devicePixelRatio`**，再缩放逻辑坐标系：

```js
function fitCanvasHiDPI(canvas, ctx) {
  const rect = canvas.getBoundingClientRect();
  const dpr = window.devicePixelRatio || 1;
  canvas.width = Math.max(1, Math.round(rect.width * dpr));
  canvas.height = Math.max(1, Math.round(rect.height * dpr));
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0); // 之后仍按 CSS 逻辑坐标绘制
  return { width: rect.width, height: rect.height, dpr };
}
```

**实操验收**：将窗口在缩放 `100%` 与 `150%` 之间切换并触发重绘，对比 `fitCanvasHiDPI` 前后的 1px 直线锐利度。
<details>
<summary>参考要点</summary>
使用 `setTransform`（绝对重置）而非 `scale`（不断累乘导致画面飞出屏幕）。
</details>

### 第 38 课 `【核心必学】` 零 GC 动画循环与 `dt` 时间步长

```js
let lastTime = 0;
let x = 0;
const SPEED_PX_PER_SEC = 180;

function tick(now) {
  if (!lastTime) lastTime = now;
  const dt = Math.min((now - lastTime) / 1000, 0.05); // 钳制最大 50ms，防切后台回来瞬移
  lastTime = now;

  x += SPEED_PX_PER_SEC * dt; // 帧率无关：30/60/120Hz 移动距离完全一致
  drawFrame(x);
  rafId = requestAnimationFrame(tick);
}
let rafId = requestAnimationFrame(tick);
```

高频动画循环内避免每帧 `new` 大数组或大量临时 `{x, y}` 对象，复用预先分配的池化对象与 `Float32Array` 降低 GC 卡顿。

**实操验收**：模拟切后台 3 秒再返回，确认目标对象平滑接续而未瞬移穿越边界。
<details>
<summary>参考要点</summary>
按帧数累加（`x += 3`）会让 120Hz 屏幕跑得比 60Hz 快一倍；一切物理位移以秒为单位乘 `dt`。
</details>

### 第 39 课 `【核心必学】` Web Animations API 与 CSS 动画协作

```js
const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const anim = box.animate(
  [{ transform: "translateX(0px)" }, { transform: "translateX(240px)" }],
  { duration: reduced ? 0 : 400, easing: "cubic-bezier(0.22, 1, 0.36, 1)", fill: "forwards" },
);
// 可随时暂停/反向：anim.pause() / anim.reverse() / anim.cancel()
```

**实操验收**：在 DevTools `Rendering → Emulate CSS media feature prefers-reduced-motion` 开启 `reduce` 验证动画自动降级。
<details>
<summary>参考要点</summary>
监听 `anim.finished` 需附 `.catch(() => {})`，避免主动 `cancel()` 时抛出未捕获 Promise 拒绝。
</details>

### 第 40 课 `【核心必学】` `transform`、`opacity` 与图层合成

仅对**即将动画的少数节点**临时挂载 `will-change: transform`，动画结束立即移回 `auto`。全站给几百张卡片常驻 `will-change: transform` 会创建大量 GPU 纹理图层，暴增显存甚至在低端手机崩溃。

**实操验收**：打开 DevTools `Layers` 面板对比滥用常驻 `will-change` 与按需开启的显存与图层数差异。
<details>
<summary>参考要点</summary>
位移一律用 `transform: translate3d(x, y, 0)` 而非 `top`/`left`；`filter: blur(...)` 大面积动画极耗 GPU 填充率。
</details>

### 第 41 课 `【核心必学】` Web Worker、消息协议与 Transferable

Worker 运行在独立线程，无 DOM/window，适合重型 JSON 解析、图像滤波、哈希计算与 CSV 导出：

```js
// main.js
const worker = new Worker(new URL("./calc.worker.js", import.meta.url), { type: "module" });
const buf = new Float32Array(1_000_000).buffer;
// 第二个参数转移所有权（零拷贝），转移后主线程 buf.byteLength 变为 0！
worker.postMessage({ id: "job-1", buffer: buf }, [buf]);
worker.onmessage = (e) => console.log("结果", e.data);
// 页面卸载时必调：worker.terminate();
```

**实操验收**：验证转移 `ArrayBuffer` 后主线程 `buf.byteLength === 0`，对比普通结构化克隆与 Transferable 的发送耗时。
<details>
<summary>参考要点</summary>
消息协议须包含 `id`、`type`（progress/result/error）、`payload`；任务取消与组件销毁务必清理 Worker。
</details>

### 第 42 课 `【核心必学】` `OffscreenCanvas`、缩放裁剪与 Blob 图像

`OffscreenCanvas` 允许在 Worker 内完成图像缩放、裁剪与编码为压缩 Blob，避免主线程卡死：

```js
// worker.js（仅演示核心思路，调用前核验目标浏览器兼容）
const off = new OffscreenCanvas(256, 256);
const ctx = off.getContext("2d");
// createImageBitmap 解码 → drawImage 裁剪 → convertToBlob 压缩
const blob = await off.convertToBlob({ type: "image/webp", quality: 0.8 });
self.postMessage({ blob });
```

在主线程消费 `ImageBitmap` 后调用 **`bitmap.close()`**，消费 `URL.createObjectURL(blob)` 后调用 **`URL.revokeObjectURL(url)`**，防止显存与进程内存持续增长。

**实操验收**：对比主线程与 Worker 内裁剪 10 张 4K 照片时的主线程输入延迟（INP）差异。
<details>
<summary>参考要点</summary>
编码前先明确源矩形（勿越界）与目标像素尺寸，并按目标平台兼容性提供主线程降级路径。
</details>

## 阶段七：性能诊断、安全工程、面试与综合实战（第 43–49 课）

### 第 43 课 `【核心必学】` DevTools Performance：定位长任务与交互延迟

录制准则：**固定 CPU 降速（如 4× slowdown）与网络条件**，在关键业务步骤前后打时间戳：

```js
performance.mark("filter-start");
applyComplexFilter(rows);
performance.mark("filter-end");
performance.measure("filter-duration", "filter-start", "filter-end");
```

在 `Performance` 的 `Timings` 轨道直接定位 `filter-duration`，下钻 `Main` 火焰图找到自耗时（Self Time）最长的函数，区分脚本运算、样式重算（Recalculate Style）、强制布局（Layout）与绘制（Paint）。

**实操验收**：在 4× CPU 节流下录制一次列表筛选，输出前 3 个最慢函数及优化前后同条件对比耗时。
<details>
<summary>参考要点</summary>
每次优化只改一个变量并复测；无基线录制的“感觉变快”不具备工程说服力。
</details>

### 第 44 课 `【核心必学】` Memory：游离 DOM、监听器与闭包泄漏

内存泄漏排查采用“**三次快照法**”：初始状态拍快照 S1 → 打开再关闭目标组件 5 次拍快照 S2 → 切回基准对比 `Allocation/Retainers` 并筛查 **`Detached`**（已从页面移除但仍被 JS 闭包/全局数组/未解绑监听器死死拉住的 DOM 树）。

```text
常见泄漏源清理清单：
[ ] setInterval / setTimeout        → clearInterval / clearTimeout
[ ] window/document addEventListener→ removeEventListener 或 AbortController({ signal })
[ ] Resize/Intersection/MutationObs → observer.disconnect()
[ ] fetch / EventSource             → abort() / close()
[ ] Canvas / ECharts / WebGL        → dispose() / 释放纹理缓冲
[ ] ObjectURL / ImageBitmap / Worker→ revokeObjectURL() / close() / terminate()
```

**实操验收**：故意漏解绑一个 `window.resize` 闭包引用，用快照 S1 vs S2 抓出 Retainers 引用链并修复验证回落。
<details>
<summary>参考要点</summary>
使用 `new AbortController()` 的 `signal` 传给多个 `addEventListener`，卸载时调一次 `controller.abort()` 即可批量解绑。
</details>

### 第 45 课 `【核心必学】` Shadow DOM、槽与 Web Components 生命周期

```js
class InfoCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" }); // 注意：closed 不是安全边界！
  }
  connectedCallback() {
    this.shadowRoot.innerHTML = `<style>:host{display:block;border:1px solid #cbd5e1;padding:12px}</style><slot name="title"></slot><slot></slot>`;
  }
  disconnectedCallback() {
    // 清理事件监听、定时器与观察器
  }
}
customElements.define("info-card", InfoCard);
```

注意：**`Shadow DOM` 仅隔离样式与 DOM 选择器，不是安全沙箱**；若向 `shadowRoot.innerHTML` 拼接不可信用户输入，同样触发 XSS。

**实操验收**：编写带命名 `<slot>` 的自定义卡片并验证外部全局样式不会误染其内部结构，CSS 自定义属性仍可穿透换肤。
<details>
<summary>参考要点</summary>
勿在 `constructor` 中读取属性或操作子节点；所有副作用订阅在 `connectedCallback` 挂载、`disconnectedCallback` 清理。
</details>

### 第 46 课 `【核心必学】` CSP、iframe sandbox 与第三方脚本隔离

```text
# 推荐服务端响应头示例（按业务实际域名最小化放行）
Content-Security-Policy: default-src 'self'; script-src 'self' 'nonce-<random>'; style-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'
```

跨窗口 `postMessage` 通信必须**同时校验 `event.origin`、`event.source` 与数据结构 Schema**，禁止用 `"*"` 向不确定窗口发送敏感数据：

```js
// 错误：不验来源直接信任任意页面发来的消息
window.addEventListener("message", (e) => applyToken(e.data.token));

// 正确：严格白名单来源 + 窗口身份 + 字段校验
const TRUSTED_ORIGIN = "https://widget.example.com";
window.addEventListener("message", (e) => {
  if (e.origin !== TRUSTED_ORIGIN) return;
  if (e.source !== widgetFrame.contentWindow) return;
  if (typeof e.data !== "object" || e.data === null || e.data.type !== "READY") return;
  handleWidgetReady();
});
```

**实操验收**：为嵌入第三方组件写出最小 `sandbox` 权限（不混开 `allow-scripts allow-same-origin`）与 `postMessage` 校验函数。
<details>
<summary>参考要点</summary>
CSP 不可替代后端校验与前端输出编码；允许 `script-src 'unsafe-inline'` 会大幅削弱 CSP 的 XSS 防护价值。
</details>

### 第 47 课 `【核心必学】` 与 Vue、React 和 H5 框架的衔接

无论 React Fiber 还是 Vue 响应式，最终都落回同一套浏览器原语：微任务批量刷新、DOM 补丁、事件委托与合成器渲染。
- 虚拟 DOM diff 降低手写 DOM 复杂度，但**不消除真实布局重排与大列表渲染成本**。
- 框架组件卸载钩子（`useEffect` 清理、`onUnmounted`）必须接管第 44 课清理清单中的全部资源。

**实操验收**：在任意框架组件中同时治理一个长列表（虚拟滚动或分页）、一个 Canvas 组件与一个 `ResizeObserver`，验证卸载后零残留。
<details>
<summary>参考要点</summary>
框架层优化（`memo`/`computed`）是否生效，最终由 DevTools `Performance` 主线程轨道裁决。
</details>

### 第 48 课 `【求职考证】` JS 与浏览器高频面试 5 连问

面试前端或全栈岗位，以下 5 道基础题出现率超过 90%，别死背八股，按“一句话直觉 + 一行代码证据”答出实战气场：
1. **`===` vs `==`**：`===` 严格比类型和值，杜绝 `"" == 0` 隐式强转坑；
2. **闭包**：内层函数保留诞生时外层词法环境的引用，用于私有状态、防抖节流，但长生命周期闭包要防内存泄漏；
3. **Event Loop**：同步 → 清空全部微任务（`Promise.then`）→ 渲染/下一个宏任务（`setTimeout`）；
4. **`Promise.all` vs `allSettled`**：前者一败全败，后者等全部结束返回各自状态；
5. **`this` 指向**：普通函数看调用点（点号前是谁），箭头函数没有独立 `this`，继承外层词法 `this`。

```js
// 面试白板自检题：先心算输出顺序，再用 node 运行核对！
async function test() {
  console.log("1");
  await Promise.resolve();
  console.log("3"); // await 下方相当于放进 .then 微任务！
}
test();
console.log("2");
// 必然输出：1 → 2 → 3
```

**新手最容易踩的坑**：面试一紧张就把 `async` 函数里的代码全当成“异步后执行”！记住：**`async` 函数在遇到第一个 `await` 之前的代码全都是同步立刻执行的**，只有 `await` 之后的代码才会被挂到微任务队列里。

### 第 49 课 `【进阶精通】` 纯 JS 异步关键词防抖搜索器（零框架综合实战）
#### 核心内容

**一句话：纯 JS 异步关键词防抖搜索器（零框架综合实战）。**

学完原生 JS 的最高试金石：不靠框架，亲手写出扛住真实网络抖动的**防抖搜索器**！它把 5 项核心内功拧成一股绳：

- **防抖**减少无效请求 + **`AbortController`** 掐断过期旧请求（防「先发后至」覆盖新结果）
#### 核查与边界

- **`res.ok`** 检查 + **`textContent`** 零 XSS 渲染 + 加载/空/错三态反馈

#### Lv1｜零基础最小版（10 分钟跑通，保留原实战代码）

```js
// 挂载到含 <input id="kw">、<p id="status">、<ul id="results"> 的页面即可运行
let controller = null;
let timer = null;

async function doSearch(keyword, statusEl, listEl) {
  controller?.abort(); // 关键：立刻取消上一次尚未返回的过期旧请求！
  controller = new AbortController();
  statusEl.textContent = "搜索中...";
  try {
    const url = `https://api.github.com/search/repositories?q=${encodeURIComponent(keyword)}&per_page=5`;
    const res = await fetch(url, { signal: controller.signal });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const { items = [] } = await res.json();
    listEl.replaceChildren(); // 安全清空旧列表
    if (items.length === 0) { statusEl.textContent = "暂无匹配结果"; return; }
    const frag = document.createDocumentFragment();
    for (const repo of items) {
      const li = document.createElement("li");
      li.textContent = `${repo.full_name} (★ ${repo.stargazers_count})`;
      frag.append(li);
    }
    listEl.append(frag);
    statusEl.textContent = `找到 ${items.length} 条结果`;
  } catch (err) {
    if (err.name === "AbortError") return; // 主动取消的旧请求不算错误，静默忽略
    statusEl.textContent = `加载失败：${err.message}`;
  }
}

document.querySelector("#kw")?.addEventListener("input", (e) => {
  const kw = e.target.value.trim();
  clearTimeout(timer);
  if (!kw) return;
  timer = setTimeout(() => doSearch(kw, document.querySelector("#status"), document.querySelector("#results")), 300);
});
```

**新手最容易踩的坑**：忘了在 `catch` 里过滤 `if (err.name === "AbortError") return;`！用户正常快速打字触发取消旧请求时，页面会疯狂闪现红字“加载失败：The user aborted a request”，体验瞬间崩盘。

最低版本：现代浏览器（支持 `AbortController`、`fetch` 与 `replaceChildren`）。将代码保存为 `search.js` 并接入含 `#kw`、`#status`、`#results` 的页面，或先在浏览器控制台插入这三个节点再执行。预期输出：快速输入关键词时状态先显示“搜索中...”，稳定后显示“找到 N 条结果”或“暂无匹配结果”，过期旧请求不会覆盖新结果。
故意改错：删掉 `if (err.name === "AbortError") return;` 后快速连续输入，页面会出现 `加载失败：The user aborted a request`（报错/现象）；原因是把主动取消的旧请求当成了故障；修法：恢复 `AbortError` 过滤，并保留新请求开始时对旧控制器的 `abort()`。

#### Lv2｜进阶升级（正规大厂目录结构）

```text
search-console/
├── src/features/search/{ui,state,api,types}/
├── src/shared/{dom,http,storage}/
├── tests/{unit,browser}/
├── public/index.html
├── scripts/check-bundle.mjs
└── .github/workflows/web.yml
```

| 层 | 职责 | 关键风险 |
|---|---|---|
| `features/search` | 输入防抖、取消、缓存与三态渲染 | 旧请求覆盖新结果 |
| `shared/dom` | 安全文本节点与可访问提示 | 用 `innerHTML` 引入 XSS |
| `shared/http` | 超时、错误归一与请求号 | 把 AbortError 当用户错误 |

关键增量 `src/shared/http/latest-request.js`：取消旧请求并只允许最后版本提交 UI。

```js
export function createLatestRunner({ fetcher, timeoutMs = 6000 }) {
  let generation = 0;
  let active = null;

  return async function run(query, onSuccess, onError) {
    active?.abort();
    active = new AbortController();
    generation += 1;
    const mine = generation;
    // 每次查询都有独立代次，即使底层实现忽略取消，迟到响应也不能覆盖新结果
    const timeout = setTimeout(() => active.abort("timeout"), timeoutMs);
    try {
      const data = await fetcher(query, active.signal);
      if (mine === generation) onSuccess(data);
    } catch (error) {
      if (error?.name === "AbortError") return;
      if (mine === generation) onError(error);
    } finally {
      clearTimeout(timeout);
    }
  };
}

// 控制器由该函数独占，调用方只消费结果，不直接操作共享可变状态
```

#### Lv3｜准上线加固门禁（6 项）

- **安全渲染**：所有服务端文本经 `textContent` 或显式转义进入 DOM，禁止把 URL 参数和搜索摘要拼进 `innerHTML`；外链协议只允许 `https:`，URL 构造统一走 `URL` API。
- **会话与网络**：鉴权 Cookie 使用 HttpOnly/Secure/SameSite，源码不存真实令牌；请求带超时、取消与有限重试，只有幂等 GET 自动重试，响应先检查 `res.ok` 再解析 JSON。
- **状态与可访问**：加载、空、错误、成功四态互斥，搜索框有 label，状态区使用 `aria-live`；键盘 Esc 清空、上下选择不劫持输入法，焦点在结果更新后保持可预测。
- **性能与资源**：防抖只减少请求不替代取消，重复关键词命中短 TTL 缓存并支持失效；监听器在卸载时可移除，AbortController 与 timer 不泄漏，首屏脚本按需加载。
- **CI 与回滚**：流水线跑 ESLint、单测、浏览器关键路径与打包预算；静态资源写入内容哈希清单，发布先灰度测真实接口，异常时回滚入口与缓存策略，不改变 API 契约。
- **可测验收**：① 快速输入 5 个词后只有最后一次响应能更新列表，取消请求不出现红色报错；② `?q=<img onerror=alert(1)>` 只显示普通文本且零脚本执行，慢接口超过超时后展示可重试状态。
- 简历量化句：实现零框架搜索器，快速输入下过期请求覆盖 0 次，接口调用下降 65%，键盘流程与 XSS 回归全绿，首屏脚本 22 KB。

## 附录

### 附录 A：JS 核心速记与渲染/存储对比速查

- **JS 口诀**：默认 `const` · 严格 `===` · 兜底 `??` · 安全深拷 `structuredClone` · 并发 `Promise.all` · 安全渲染 `textContent` · 事件委托用 `closest()`。
- **JS 5 大高频坑**：① `fetch()` 忘查 `res.ok`；② 把 `0`/`""` 用 `||` 错误覆盖成默认值；③ 独立异步请求写成串行 `await`；④ 拼接 `innerHTML` 引发 XSS；⑤ 用 `==` 触发隐式类型转换。

#### 渲染阶段与存储对比表

| 现象 / 能力 | 常见触发或关键点 | 首选诊断 |
| :--- | :--- | :--- |
| 几何变化 | `width`/`height`/`top`/`left`/`font`/`content` 尺寸 | Performance `Layout` 轨道 |
| 视觉变化 | `color`/`background`/`shadow`/`border` | Performance `Paint` + 重绘闪烁 |
| 合成友好 | `transform`/`opacity`（前提：无超大图层/滥用滤镜） | `Layers` + `Composite` |
| Cookie | 自动随请求、约 4KB、`HttpOnly`/`Secure`/`SameSite` | Network 请求头、Application |
| `localStorage` | 同步、按源、字符串、XSS 可读（**禁存令牌**） | Application、安全审计 |
| IndexedDB | 异步、事务、结构化索引、离线缓存 | Application 数据库仓库 |
| Cache Storage | 缓存 `Request`/`Response`（需版本淘汰） | Application / SW 缓存 |

### 附录 B：15 道折叠自测

<details>
<summary>1. 为什么 DOMContentLoaded 早于 load？</summary>
HTML 解析完成并执行 `defer`/模块脚本即可触发 DOMContentLoaded；load 还须等待图片、样式、子框架全部完成。
</details>
<details>
<summary>2. 微任务队列何时清空？</summary>
每个宏任务结束、浏览器渲染机会之前，持续清空至队列为空。
</details>
<details>
<summary>3. 为什么 scroll 监听建议加 passive: true？</summary>
向浏览器承诺不调用 `preventDefault()`，合成器线程无需等待 JS 即可即时滚动。
</details>
<details>
<summary>4. 事件委托适用于所有事件吗？</summary>
不适用于不冒泡的事件（如 `focus`/`blur`/`mouseenter`），此类需换用冒泡替代事件或捕获监听。
</details>
<details>
<summary>5. async 与 defer 谁保证执行顺序？</summary>
`defer`（与 `type="module"`）严格按文档顺序在解析后执行；`async` 下载完即执行，不保顺序。
</details>
<details>
<summary>6. stopPropagation 会阻止 preventDefault 吗？</summary>
不会，前者控制节点传播链，后者控制元素默认行为。
</details>
<details>
<summary>7. fetch 何时才会 reject？</summary>
仅网络断开、DNS 失败、被 AbortController 中止等异常；HTTP 404/500 仍会 resolve，必须检查 `res.ok`。
</details>
<details>
<summary>8. CORS 通配 * 能携带 Cookie 吗？</summary>
不能；带凭据请求要求精确来源 `Allow-Origin` 且 `Allow-Credentials: true`。
</details>
<details>
<summary>9. localStorage 适合存认证令牌或密码吗？</summary>
不适合；同源 JS 全可读，任意 XSS 漏洞即可窃取。优先使用 `HttpOnly` + `Secure` + `SameSite` Cookie。
</details>
<details>
<summary>10. HiDPI Canvas 尺寸怎样换算？</summary>
位图缓冲宽高 = CSS 像素 × `devicePixelRatio`，再 `ctx.setTransform(dpr, 0, 0, dpr, 0, 0)` 恢复逻辑坐标。
</details>
<details>
<summary>11. 为什么按帧数累加位移会出现不同屏幕速度不一？</summary>
不同显示器刷新率（60/120/144Hz）帧间隔不同；须乘以真实时间差 `dt`（并钳制最大步长）。
</details>
<details>
<summary>12. will-change 为什么不能全站常驻？</summary>
会强制创建并保留大量 GPU 图层纹理，消耗显存并拖慢栅格化合成。
</details>
<details>
<summary>13. Transferable 转移 ArrayBuffer 后主线程还能读吗？</summary>
不能，原缓冲被分离（detached），`byteLength` 变为 0。
</details>
<details>
<summary>14. Shadow DOM 是安全沙箱吗？</summary>
不是；仅封装 DOM/CSS 选择器，向内部 `innerHTML` 拼不可信数据同样导致 XSS。
</details>
<details>
<summary>15. 内存堆快照为何要重复打开关闭 5–10 次？</summary>
单次操作可能含正常缓存；多次循环才会让未释放的泄漏对象呈线性增长并显露 Retainers 引用链。
</details>

### 附录 C：60fps 与浏览器排障清单

| 症状 | 常见根因 | DevTools 排查入口 | 修复方案 |
| :--- | :--- | :--- | :--- |
| 页面滚动/点击明显卡顿 | 主线程长任务（>50ms）或同步大计算 | `Performance` → `Main` 火焰图（标红三角） | 拆分任务或移至 Web Worker |
| 动画掉帧且满屏紫色 `Layout` 条 | 循环交错读写几何值 / 用 `top`/`left` 做动画 | `Performance` 查 Forced Reflow 警告 | 读写分离 + 改用 `transform`/`opacity` |
| 看似页面死机但 CPU 100% | 递归 `queueMicrotask` 或无限 Promise 链 | `Performance` / `Sources` 暂停调用栈 | 让出宏任务或改异步批处理 |
| 高清屏 Canvas 文字/线条模糊 | 仅设 CSS 尺寸未按 `devicePixelRatio` 扩缓冲 | Elements 比较 `canvas.width` 与渲染尺寸 | 按第 37 课 `fitCanvasHiDPI` 重设缓冲 |
| 搜索框偶现旧结果覆盖新结果 | 网络竞态无取消机制 | `Network` 看慢请求晚于快请求完成 | 接入 `AbortController` + 清理定时器 |
| 跨域请求报 `CORS policy` | 服务端缺头或 `*` 与凭据混用 | `Network` 查 `OPTIONS` 与 `Access-Control-*` | 服务端配精确来源头；开发期配代理 |
| 单页应用刷新后返回 404 | 服务端未配置 History SPA Fallback | `Network` 看文档请求状态码 | Nginx `try_files $uri /index.html` |
| 页面长时间使用内存持续上涨 | 未销毁定时器/监听器/观察器/Worker/ObjectURL | `Memory` 三次堆快照筛 `Detached` | 对照第 44 课清理清单补全 `abort`/`disconnect` |

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. **先录轨道再改代码**：卡顿排查固定节流条件录制 `Performance`，用前后数据说话，不靠主观猜测乱改框架。
2. **批量读写 + 清理表归属**：DOM 读阶段与写阶段分离，动画优先合成层；每新增一个监听、定时器、观察器、Worker 或 Blob URL 立即同步写好销毁路径。
3. **存储与隔离按安全等级分层**：会话令牌放 `HttpOnly` Cookie，大对象放 IndexedDB，响应缓存进 Cache Storage，`postMessage` 必验 `origin`、`source` 与数据结构。

### 二、常见问题与排查顺序
高频失误：循环读 `offsetWidth` 写 `style.width`；递归微任务饿死渲染；Canvas 忽略 DPR；`fetch` 不判 `res.ok` 与竞态；路由切换漏解绑监听/观察器/Worker。

- 排查顺序：**① 复现并保存 `Performance` 录制 → ② 查 `Console` / `Network` 排除 404、CORS、CSP 与异常 → ③ 看火焰图区分 JS / Style / Layout / Paint / Composite → ④ 切 `Memory` 三次快照抓 `Detached` 与引用链 → ⑤ 单变量修复后同条件复测**。

### 三、随身工具箱与组合口诀
- **工具**：Chrome DevTools（Elements / Network / Performance / Memory / Layers / Application）、`PerformanceObserver`、`web-vitals`（真实用户采集）、Lighthouse。
- **组合口诀**：先证据后属性，先批量后分帧，先清理后优化，先隔离后信任。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`DOM`** | Document Object Model | 浏览器把网页 HTML 变成的节点树，JS 靠改它更新页面 |
| **`CORS`** | Cross-Origin Resource Sharing | 浏览器同源安全放行规则，前后端不同域名常报它 |
| **`XSS`** | Cross-Site Scripting | 跨站脚本攻击：往网页塞恶意 JS 偷凭证或冒充操作 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`CSP`** | Content Security Policy | 网页安全响应头，限制页面只能加载可信来源资源 |
| **`HTTP`** | HyperText Transfer Protocol | 网页明文传输协议，浏览器和服务器沟通的基础规则 |
| **`UTF-8`** | Unicode Transformation Format 8-bit | 全球通用文字编码，保存文本和代码默认选它防中文乱码 |
| **`TTFB`** | Time To First Byte | 首字节时间：请求发出后多久收到第一个字节 |
| **`SPA`** | Single Page Application | 单页应用：点菜单不整页刷新，只换局部内容 |
| **`INP`** | Interaction to Next Paint | 点击交互到视觉反馈的时间（衡量卡不卡手） |
| **`GC`** | Garbage Collection | 垃圾回收：自动清理无用内存，太频繁会卡顿 |
| **`Wasm`** | WebAssembly | 浏览器里接近原生速度运行的二进制代码格式 |
| **`TCP`** | Transmission Control Protocol | 可靠传输协议：先握手、丢包重传，适合网页和文件 |

### 附录 D：现代 JavaScript 核心高频手写与异步模板

#### 1. 事件循环顺序实测（微任务永远抢在宏任务前。）
```js
console.log("1 sync");
setTimeout(() => console.log("4 macro: setTimeout"), 0);
Promise.resolve().then(() => console.log("3 micro: Promise.then"));
console.log("2 sync");
// 必然输出顺序：1 → 2 → 3 → 4
```

#### 2. `fetch` 超时 + 错误状态检查（别忘 `res.ok`。）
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

#### 3. 防抖（Debounce）与数组不可变更新
```js
const debounce = (fn, wait = 250) => {
  let t;
  return (...args) => { clearTimeout(t); t = setTimeout(() => fn(...args), wait); };
};
const todos = [{ id: 1, done: false }];
const updated = todos.map((x) => (x.id === 1 ? { ...x, done: true } : x)); // 不修改原数组
```

#### 精通级毕业验收项目与交付标准（JavaScript 与浏览器全链路）

- **综合实战任务**：独立交付一个零框架、带防抖搜索（`AbortController`）、事件委托列表、History/Hash 路由状态同步、HiDPI Canvas 指示图及加载/空/报错三态的页面。
- **安全与边界红线**：全程禁用不可信 `innerHTML` 拼接、禁止把敏感令牌存入 `localStorage`、组件卸载/销毁清理所有监听、定时器与观察器。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 控制台零报错，桌面与手机均无横向溢出，键盘 `Tab` 可基本操作 | 只能照抄例题，换个输入或断网就白屏 |
| **性能与排障** | 能用 DevTools `Performance` / `Memory` 定位长任务、强制回流或 `Detached` 泄漏 | 凭感觉优化，说不清 Layout / Paint / Composite |
| **边界与安全** | 能讲清 `fetch` `res.ok`、`AbortError`、XSS、CORS 与 `HttpOnly Cookie` 边界 | 混用 `==`、漏解绑事件或放任旧请求覆盖新结果 |

## 专题精修：JavaScript的关键判据与可复现验收

### 现行基线

- 使用当前 Node.js LTS 或受支持浏览器；源码默认 const、严格相等、ESM，构建与测试版本锁定。

### 版本与高风险纠偏

- 避免 var 与隐式全局变量，默认 const/let 与 ===。
- 不要用 == 触发布尔、字符串和数字的隐式转换。
- 浏览器端不要把密钥、令牌或内部接口凭证打进包。
- JavaScript 的 7 种原始类型是 string、number、boolean、undefined、null、symbol、bigint；对象、数组、函数和正则属于对象类型。
- 新代码统一使用 const 与 let，禁止使用 var；默认严格相等 ===，需要数值转换时显式写清。
- 现代事件绑定统一使用 addEventListener，不依赖内联 onclick 或覆盖 onclick 属性；函数命名使用小驼峰与动词前缀，如 canSubmit/hasPermission。
- DOM 节点关系用 parentNode/childNodes/nodeType 等方法与类型字段检查，不要把文本空白节点误当唯一元素；查询元素优先明确 selector。

### 易混概念对照

| 易混概念 A | 易混概念 B | 核心区别 | 实战取舍 |
| :--- | :--- | :--- | :--- |
| const | let | var | var 是函数作用域且会提升，现代新代码禁用 var。 |
| addEventListener | 内联 onclick | addEventListener 可添加多个监听、控制捕获并批量解绑 | 内联 onclick 混入结构且覆盖后难追踪。 |
| undefined | null | undefined 常表示未赋值或缺失属性，null 是开发者显式表示“空” | 不要用 == 在一次比较中同时混入隐式转换。 |
| Symbol 原始值 | 普通对象属性名 | Symbol 值独一无二且默认不进 for...in/JSON，常用于协议钩子或避撞键 | 它不是字符串，也不替代 Map 的业务数据键。 |
| BigInt | Number | BigInt 表示任意精度整数且不能直接与 Number 混算 | 金额仍优先整数最小货币单位或十进制库，BigInt 不能表示小数。 |

### 术语核对

| 术语 | 英文全称 | 工程含义 |
| :--- | :--- | :--- |
| ECMAScript | ECMAScript | JavaScript 语言标准 |
| AST | Abstract Syntax Tree | 抽象语法树 |
| JIT | Just-In-Time Compilation | 即时编译 |
| DOM | Document Object Model | 文档对象模型 |
| ESM | ECMAScript Modules | ES 模块 |
| LTS | Long-Term Support | 长期支持版 |
| Symbol | Symbol Primitive | ES6 提供的独一无二原始值，常作对象属性键避免命名冲突 |
| BigInt | Big Integer | ES2020 提供的任意精度整数原始值，用 n 后缀或 BigInt() 创建 |

### 最小验证命令

```bash
node --version
# 预期：输出当前受支持的 Node.js 版本
node --test
# 预期：执行 Node 测试并显示通过/失败汇总
npm test
# 预期：若 package.json 定义测试脚本，运行项目测试
```

### 工具链选择

| 工具链 | 验证动作 | 通过证据 |
| :--- | :--- | :--- |
| Node.js LTS | `node --version` 与 `node --test` | 运行受支持版本，测试汇总通过 |
| 浏览器 DevTools | Elements/Console/Sources/Performance | 节点树、事件监听与调用栈可观察 |
| ESLint | 项目已配置时运行 `npm run lint` | 禁用 var、检查未处理 Promise 与常见错误 |
| Node 内置测试器 | `node --test` | 不引入额外运行依赖即可复现最小断言 |

### 结构、内存与执行链图解

#### 解析到执行

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 解析到执行                                                                     │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 源码/模块图                                                             │
│                                       ▼                                        │
│ [处理] 解析为 AST                                                              │
│                                       ▼                                        │
│ [处理] 字节码/JIT 优化                                                         │
│                                       ▼                                        │
│ [输出] 事件循环与调用栈                                                        │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 事件循环

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 事件循环                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 调用栈同步执行                                                          │
│                                       ▼                                        │
│ [处理] 宏任务队列                                                              │
│                                       ▼                                        │
│ [处理] 微任务队列                                                              │
│                                       ▼                                        │
│ [输出] 渲染/空闲与下一轮                                                       │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 内存与对象

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 内存与对象                                                                     │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 变量绑定与作用域                                                        │
│                                       ▼                                        │
│ [处理] 堆中对象/闭包                                                           │
│                                       ▼                                        │
│ [处理] 引用可达性与 GC                                                         │
│                                       ▼                                        │
│ [输出] WeakMap/WeakRef 的边界                                                  │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 异步控制

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 异步控制                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] Promise 创建                                                            │
│                                       ▼                                        │
│ [处理] then/await 微任务                                                       │
│                                       ▼                                        │
│ [处理] 错误传播与取消                                                          │
│                                       ▼                                        │
│ [输出] 超时、并发上限与背压                                                    │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 浏览器链路

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 浏览器链路                                                                     │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] HTML 解析与 DOM                                                         │
│                                       ▼                                        │
│ [处理] CSSOM 与布局                                                            │
│                                       ▼                                        │
│ [处理] JavaScript 交互                                                         │
│                                       ▼                                        │
│ [输出] 绘制、事件与可访问性                                                    │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 模块与构建

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 模块与构建                                                                     │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 源码与依赖                                                              │
│                                       ▼                                        │
│ [处理] 打包/转译与 tree shaking                                                │
│                                       ▼                                        │
│ [处理] 静态资源与缓存                                                          │
│                                       ▼                                        │
│ [输出] 运行时兼容与 source map                                                 │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 测试与调试

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 测试与调试                                                                     │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 最小复现                                                                │
│                                       ▼                                        │
│ [处理] 断点/调用栈/网络                                                        │
│                                       ▼                                        │
│ [处理] 单元测试与浏览器回归                                                    │
│                                       ▼                                        │
│ [输出] 性能与内存快照                                                          │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 安全边界

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 安全边界                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 不可信输入与 DOM XSS                                                    │
│                                       ▼                                        │
│ [处理] CSP 与依赖审计                                                          │
│                                       ▼                                        │
│ [处理] 令牌存储/过期                                                           │
│                                       ▼                                        │
│ [输出] 网络请求与跨域边界                                                      │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### DOM 节点树与 nodeType

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ DOM 节点树与 nodeType                                                          │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] document 是 Document 根节点                                             │
│                                       ▼                                        │
│ [处理] parentNode/childNodes 建立父子与兄弟关系                                │
│                                       ▼                                        │
│ [处理] nodeType 区分元素(1)、文本(3)、注释(8)等节点                            │
│                                       ▼                                        │
│ [输出] querySelector 返回元素或 null，空值后不直接读属性                       │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### addEventListener 事件委托

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ addEventListener 事件委托                                                      │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 父容器调用 addEventListener 只登记一个监听                              │
│                                       ▼                                        │
│ [处理] 点击子元素后 event.target 指向实际目标                                  │
│                                       ▼                                        │
│ [处理] 用 event.target.closest 查语义按钮并校验边界                            │
│                                       ▼                                        │
│ [输出] AbortController 或 removeEventListener 在卸载时清理                     │
└────────────────────────────────────────────────────────────────────────────────┘
```

### 老工程师的边界提醒

- 把 7 种原始类型与对象类型分开画表：typeof null 的历史结果是 object，但 null 仍是原始值；Number.isNaN 与全局 isNaN 的转换行为不同。
- DOM 节点树不等于元素树：childNodes 可能含文本与注释节点，children 只含元素；遍历前先读 nodeType。
- addEventListener 的优势是多个监听、捕获阶段、事件委托和可取消；函数命名用 is/has/can/get/create 等动词准确表达意图。
- 浏览器与 Node.js 都有事件循环但宿主任务不同；最终行为以目标浏览器和实际网络/渲染验收为准。

> [!WARNING]
> **安全与合规边界**：
