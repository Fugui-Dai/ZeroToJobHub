# 现代 JavaScript 核心编程：ES6+ / 异步 / DOM / 事件循环（24 课 + 2 附录）

> **课程拆分说明**：已与 [《HTML5 与 CSS3 网页排版》](../html-css-js-foundation/HTML_CSS_JS_零基础到实战教程.html) 独立拆分！学完本课可无缝衔接 [《TypeScript 核心语言》](../typescript-language-course/TypeScript零基础到类型体操与工程实战教程.html) 与 [《Node.js 全栈》](../nodejs-fullstack-handbook/nodejs_fullstack_complete_handbook.html)。

## 阶段一：核心语法与常见怪癖避坑（第 1–7 课）

### 第 1 课 `【零基础必修】` `const`、`let` 与告别老古董 `var`

变量就是存放数据的抽屉。老派 JS 只有 `var`，它像个没装隔板的通铺大抽屉——你在 `if` 或 `for` 大括号里放进去的变量，居然会顺着缝隙漏到外面污染全局，还会出现“先使用后声明居然不报错（变量提升）”的怪事。现代 ES6+ 铁律很简单：**默认全写 `const`**（把标签焊死，不许改指向），只有像计数器这样确实要重新赋值的变量才改用 **`let`**，两者都严格遵守大括号 `{}` 的块级作用域，彻底把 `var` 送进博物馆。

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

**新手最容易踩的坑**：以为 `const user = { name: "小张" }` 就连里面的 `name` 也不能改。`const` 约束的是“变量不能重新指向别的对象”（`user = {}` 会报错），但对象里面的属性 `user.name = "老张"` 依然可以修改；真要冻结内部属性得用 `Object.freeze()`。


#### JavaScript 引擎架构、ECMAScript 版本演进与工程目录

```text
JS 源码 (.js/.mjs)
   │ 词法/语法解析
   ▼
AST 抽象语法树 ──► Ignition 字节码解释器 ──► TurboFan JIT 优化机器码
   │ 运行时配合
   ▼
调用栈 (Call Stack) + 堆内存 (Heap) + 事件循环 (Microtask / Macrotask) + Web APIs
```

| 版本 | 关键特性 |
| --- | --- |
| ES5 (2009) | 严格模式 `'use strict'`、JSON、`Array.map/filter/reduce` |
| ES6 / ES2015 | `let/const`、箭头函数、`class`、`Promise`、`import/export`、`Map/Set` |
| ES2017–2020 | `async/await`、可选链 `?.`、空值合并 `??`、`BigInt` |
| ES2022–2024 | 顶层 `await`、类私有字段 `#x`、`Object.hasOwn`、`toSorted()` |

```text
my-js-app/
├── package.json         # 项目元数据、scripts、"type": "module" 与依赖
├── index.html           # 浏览器入口（<script type="module" src="./src/main.js">）
└── src/
    ├── main.js          # 入口脚本
    ├── utils/           # 纯函数工具模块
    └── api/             # fetch / HTTP 请求封装
```

- **核心基础名词**：**`V8`**（Chrome 与 Node.js 使用的 JS 引擎）、**`DOM`**（文档对象模型）、**`BOM`**（浏览器对象模型）、**`ESM`**（标准 `import/export` 模块系统）、**`CommonJS`**（早期 Node.js `require()` 模块系统）。


> **主流开发工具 / IDE**：推荐使用 **IntelliJ IDEA**（Community / Ultimate；配合 JDK，亦可用 VS Code），**勿用系统记事本编写代码**。

### 第 2 课 `【零基础必修】` 永远用 `===`，告别坑人的 `==`。

JS 里最臭名昭著的坑就是双等号 `==`：它像个过度热心的中介，看两边类型不一样，就会擅自帮你做隐式类型转换——结果整出 `"0" == 0` 为 `true`、`"" == false` 为 `true`、`[] == ![]` 居然也为 `true` 的魔幻名场面！现代工程只有一条铁律：**永远使用严格相等 `===` 和严格不等 `!==`**，类型不一样直接判 `false`，绝不自作聪明乱转换。

```js
console.log("0" == 0);          // true（危险的隐式强转！）
console.log("0" === 0);         // false（字符串 !== 数字，清晰安全）
console.log(null === undefined);// false
console.log(NaN === NaN);       // false（特例：NaN 谁都不等！）
console.log(Number.isNaN(NaN)); // true（判断 NaN 的唯一正解）
```

**新手最容易踩的坑**：表单 `<input>` 读出来的 `input.value` 永远是**字符串**（比如 `"18"`），跟数字 `18` 用 `===` 比较会返回 `false`。正确做法不是退回去用 `==`，而是先显式转成数字再比：`Number(input.value) === 18`。

### 第 3 课 `【零基础必修】` 数据类型、引用拷贝与深/浅拷贝

JS 的数据分两大阵营：**原始类型**（`string`、`number`、`boolean`、`null`、`undefined`、`symbol`、`bigint`）和**引用类型**（对象、数组、函数）。生活类比：复制原始类型就像复印身份证，你在复印件上涂改不影响原件；而直接写 `const b = a` 复制对象，相当于只配了一把同一个房间的钥匙，改 `b.name` 会把 `a.name` 一起改掉！用展开运算符 `{ ...a }` 也只是**浅拷贝**（只复制第一层，里面嵌套的子对象还是同一把钥匙）；现代浏览器和 Node 17+ 要做真正的嵌套**深拷贝**，直接用原生 **`structuredClone(obj)`**。

```js
const origin = { name: "套餐A", meta: { price: 99 } };
const shallow = { ...origin };
const deep = structuredClone(origin);

shallow.meta.price = 199;
console.log("原对象被浅拷贝误伤:", origin.meta.price); // 预期：199
console.log("深拷贝毫发无损:", deep.meta.price);      // 预期：99
```

**新手最容易踩的坑**：用老套路 `JSON.parse(JSON.stringify(obj))` 做深拷贝，结果悄悄把对象里的 `undefined` 键删没了、把 `Date` 变成了字符串、遇到循环引用还直接抛异常！除函数外，现代项目优先认准 `structuredClone()`。

### 第 4 课 `【核心必学】` 现代函数、箭头函数与默认/剩余参数

函数是可复用的操作说明书。ES6 的**箭头函数 `=>`** 不只是少打一个 `function` 关键字，它写回调函数时极其清爽，单行表达式还能自动 `return`。同时告别以前在函数里写一堆 `if (a === undefined) a = 1` 和难用的 `arguments` 伪数组，直接用**默认参数**和**剩余参数 `...rest`**（把多余参数自动打包成真数组），参数意图一眼看穿。

```js
// 默认参数 + 剩余参数 + 箭头函数简写
const calcTotal = (discount = 1, ...prices) =>
  prices.reduce((sum, p) => sum + p, 0) * discount;

console.log(calcTotal(0.8, 100, 50, 50)); // 预期：160
console.log(calcTotal(undefined, 30, 20)); // 预期：50（触发默认折扣 1）
```

**新手最容易踩的坑**：用箭头函数直接返回对象字面量时写成 `const make = id => { id, ok: true }`，JS 引擎会把 `{}` 误当成函数体大括号，结果返回 `undefined`！正确写法必须给对象外面套一层小括号：`const make = id => ({ id, ok: true })`。

### 第 5 课 `【核心必学】` 解构赋值、可选链 `?.` 与空值合并 `??`

以前拿深层接口数据要写满屏恐怖的 `if (res && res.user && res.user.profile)`。现代 JS 送了三件顺手神兵：**解构赋值**像精准拆快递，直接把对象里想要的字段拆成同名变量；**可选链 `?.`** 像安全探路杖，走到半路遇到 `null` 或 `undefined` 就礼貌停步返回 `undefined`，绝不报错崩白屏；**空值合并 `??`** 则是精准兜底，**只在左侧是 `null` 或 `undefined` 时才给默认值**，完美保护合法的 `0` 和空字符串 `""`。

```js
const resp = { user: { name: "林同学", score: 0 } };
const { name, score } = resp.user;
const city = resp.user?.address?.city ?? "未填写"; // 安全探路不报错

console.log(name, city);         // 预期：林同学 未填写
console.log(score || 60);        // 错误坑：60（把合法的 0 分误判成假！）
console.log(score ?? 60);        // 正确值：0（?? 只拦 null / undefined）
```

**新手最容易踩的坑**：解构一个可能为 `null` 或 `undefined` 的对象（例如 `const { name } = apiData`），当场炸出 `TypeError: Cannot destructure property 'name' of 'undefined'`。安全习惯是给源头加兜底：`const { name = "游客" } = apiData ?? {}`。

### 第 6 课 `【核心必学】` 数组高阶 6 剑客：`map / filter / reduce / find / some / every`

别再什么需求都手写 `for (let i = 0; i < arr.length; i++)` 了！数组的 6 个高阶方法对应 6 种直觉动作，而且**都不会修改原数组**（天然契合 React/Vue 不可变状态理念）：`map` 是流水线逐个变形（10 个进 10 个出）；`filter` 是筛子只留合格项；`reduce` 是把整堆数据压成一个汇总结果（如求和）；`find` 找第一个命中元素；`some` 问“至少有一个满足吗”；`every` 问“是不是全都满足”。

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

**新手最容易踩的坑**：调用 `reduce` 时忘记传第二个参数（初始值 `0`），当数组恰好为空 `[]` 时直接抛出 `TypeError: Reduce of empty array with no initial value` 崩溃！另外警惕 `arr.sort()` 和 `arr.reverse()` 会**原地篡改原数组**，现代 ES2023+ 请改用不伤原数组的 `arr.toSorted()` 和 `arr.toReversed()`。

### 第 7 课 `【核心必学】` `Map` / `Set` 与对象遍历（去重神技 `[...new Set(arr)]`）

普通对象 `{}` 的 key 只能是字符串或 Symbol，而且自带原型属性容易撞名；**`Map`** 是真正专业的高性能键值字典，连对象和数字都能直接当 key，还自带 `.size` 统计个数；**`Set`** 则是天生不收重复成员的“VIP 俱乐部”，用来给数组去重只需一行 `[...new Set(arr)]`！遍历普通对象时，告别容易扫出原型脏属性的 `for...in`，优先用 `Object.entries(obj)` 配合解构。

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

**新手最容易踩的坑**：以为 `[...new Set(users)]` 能把两个内容一样的对象 `{ id: 1 }` 和 `{ id: 1 }` 去重，原因是两个对象引用地址不同，`Set` 会当成两个不同元素！对象数组按 `id` 去重请用 `Map`：`[...new Map(users.map(u => [u.id, u])).values()]`。

## 阶段二：JS 灵魂：作用域、闭包、原型与 `this`（第 8–12 课）

### 第 8 课 `【核心必学】` 词法作用域与作用域链

**作用域**就是变量的“户籍管辖区”。JS 采用的是**词法作用域（静态作用域）**——大白话讲，一个函数能访问哪些外部变量，在**你写下代码的物理位置**就已经拍板定死了，跟它后来在哪里被调用毫无关系！当你在一个函数里找变量 `x` 时，引擎先翻自己口袋，没有就往外一层办公室找，一路找到全局作用域，这条“由内向外逐级上报”的路线就是**作用域链**。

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

面试官最爱问“什么是闭包”，背书背到头秃不如记一个画面：**闭包就是内部函数离开老家时，顺手背走的一个“私人小背包”**。正常情况下，外层函数执行完，它的局部变量就被垃圾回收扔掉了；但如果内部函数引用了外层的局部变量，并被返回出去继续活着，JS 引擎就会把那些变量打包放进小背包让内部函数一直背着。防抖节流、私有状态封装、React Hooks 底层全靠闭包！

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

**新手最容易踩的坑**：闭包背着的变量在函数被销毁前永远不会释放，如果你把一个监听事件或定时器的闭包里顺手引用了一个巨大的 DOM 树或几十 MB 缓存数组，页面切换时又忘了 `removeEventListener` / `clearInterval`，内存就会只涨不跌导致页面越用越卡（内存泄漏）。

### 第 10 课 `【核心必学】` `this` 指向 4 条铁律（看“谁调用它”！）

掌握以下 4 条规则即可确定 `this` 指向：**① 默认调用** `fn()`，严格模式下 `this` 是 `undefined`；**② 对象方法调用** `obj.fn()`，**点号前面是谁，`this` 就是谁**；**③ 显式绑定** `fn.call(target)` / `apply` / `bind`，你指谁就是谁；**④ `new Fn()`** 指向新造出来的实例。最后一条黄金特例：**箭头函数没有自己的 `this`**，它直接沿用诞生时外层作用域的 `this`，所以写 `setTimeout` 或数组回调时用箭头函数永远不会丢 `this`。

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

**新手最容易踩的坑**：把对象的方法直接当回调传给按钮点击事件（如 `btn.addEventListener("click", player.greet)`），此时点号调用关系断开，`this` 变成了按钮 DOM 元素而非 `player`！解决方法：要么包一层箭头函数 `() => player.greet()`，要么 `.bind(player)`。

### 第 11 课 `【进阶精通】` 原型链与 `class` 语法糖本质

Java/C++ 是先画类图纸再盖房子，JS 本质上采用原型委托模型——每个对象背后都藏着一个内部指针指向它的“长辈对象（原型 `prototype`）”。当你读 `dog.eat()` 时，先看 `dog` 自己有没有，没有就顺着原型链找 `Dog.prototype`，再没有找 `Animal.prototype`，一直找到尽头 `null`。ES6 引入的 **`class` 关键字只是包在原型链外面的一层“语法糖”**，让你写起来像传统面向对象，底层跑的依然是原型继承！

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

在浏览器的控制台敲下 `0.1 + 0.2`，弹出来的居然是 `0.30000000000000004`！这不是 JS 独有的 Bug，而是全球通用的 IEEE 754 双精度浮点数标准决定的（就像十进制表示不了精确的 `1/3`）。更隐蔽的还有大整数坑：JS 安全整数上限是 `Number.MAX_SAFE_INTEGER`（约 16 位数字 `9007199254740991`），后端发来的 19 位雪花订单 ID 一进 JSON 末尾几位全变 `0`！实战铁律：**算钱一律转成整数“分”运算，展示时再除 100；超长 ID 一律按字符串传输**。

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

## 阶段三：异步编程与事件循环 Event Loop（第 13–18 课）

### 第 13 课 `【核心必学】` 为什么 JS 是单线程却能同时发 10 个请求？

如果 JS 只有一个主厨（单线程），为什么网页同时拉 10 个接口页面还能流畅滚动不卡死？答案在于**分工外包**：JS 引擎只负责炒菜（执行 JS 代码），但浏览器和 Node 底层自带强大的多线程“后勤部”（网络模块、定时器、文件 IO）。当 JS 发起一个 `fetch` 网络请求时，主厨只需把单子递给网络部门，**不等结果立刻回去干下一件活**；等 200ms 后网络部门拿到数据，再把回调排到队伍里等主厨空了去端菜——这就是“非阻塞异步 IO”。

```js
console.log("1. 客人点单（同步）");
setTimeout(() => console.log("3. 菜炒好了端上桌（异步回调）"), 100);
console.log("2. 服务员继续接待下一桌（同步不被阻塞）");
// 预期顺序：1 → 2 → 3
```

**新手最容易踩的坑**：在主线程里写超级耗时的同步死循环（比如直接遍历 1 亿次计算或解析几十 MB 同步 JSON），主厨被锁死在灶台前动弹不得，浏览器连点击按钮和渲染动画都卡死假死！重 CPU 任务请丢给 `Web Worker` 后台线程去算。

### 第 14 课 `【核心必学】` `Event Loop`：宏任务 vs 微任务（面试必考。）

**事件循环（Event Loop）**就是主厨的叫号排班机制，任务队列分两级：**微任务（Microtask）是 VIP 加塞通道**，包括 `Promise.then/catch/finally`、`queueMicrotask`、`await` 后半段；**宏任务（Macrotask）是普通排队区**，包括 `setTimeout`、`setInterval`、IO 事件。排班铁律只需背一句：**先干完当前全部同步代码 → 一口气清空所有微任务（连微任务新产生的微任务也清光）→ 必要时渲染页面 → 再取下一个宏任务**。

```js
console.log("A 同步");
setTimeout(() => console.log("D 宏任务 setTimeout"), 0);
Promise.resolve()
  .then(() => console.log("B 微任务1"))
  .then(() => console.log("C 微任务2"));
// 预期精确顺序：A 同步 → B 微任务1 → C 微任务2 → D 宏任务 setTimeout
```

**新手最容易踩的坑**：以为 `setTimeout(fn, 0)` 是“立刻执行”，它需要等当前同步代码和**全部微任务**清空后才会执行。而且如果微任务里递归无限产生新微任务，主线程会永远卡在清空微任务阶段，页面直接饿死无响应。

### 第 15 课 `【核心必学】` `Promise` 链式与 `Promise.all` / `allSettled`

以前的异步全靠回调套回调，写五层缩进像“回调地狱”。**`Promise`** 就像餐厅给你的“取餐叫号牌”，只有三种不可逆状态：等待中（`pending`）、已出餐（`fulfilled`）、做糊了（`rejected`）。面对多个互不依赖的异步任务，千万别傻傻排队一个个等，用 **`Promise.all`** 同时起飞，全部成功就一起返回结果数组；如果希望“即使个别接口挂了，其余成功的也要照常展示”，就换 **`Promise.allSettled`**。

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

**新手最容易踩的坑**：写 `Promise.all([p1, p2, p3])` 时没意识到它是“一荣俱荣，一损俱损”——只要其中一个接口 500 报错，整个 `Promise.all` 立刻 reject，另外两个已经拿到的数据全作废！非核心模块（如推荐位、广告位）聚合务必改用 `Promise.allSettled`。

### 第 16 课 `【核心必学】` `async / await` 与 `try / catch` 错误兜底

`async / await` 并不是新造了多线程，它只是 **`Promise` 的终极可读性语法糖**——让你能像写同步代码一样从上往下优雅地写异步逻辑！标记了 `async` 的函数**必然返回一个 Promise**；函数里遇到 `await` 时，会优雅地暂停当前函数把主线程让出去，等后面的 Promise 出结果再从下一行接着跑，并且可以直接用最熟悉的 `try / catch / finally` 统一接住异步异常和关闭加载态。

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

**新手最容易踩的坑**：在数组的 `.forEach(async item => { await save(item); })` 里用 `await`。`forEach` 根本不会等待异步回调完成，循环瞬间跑完、顺序全乱还抓不住报错。顺序执行请用 `for (const item of list) { await save(item); }`，并发执行请用 `await Promise.all(list.map(save))`。

### 第 17 课 `【核心必学】` `fetch` 巨坑：HTTP `404 / 500` 不会自动 reject。

现代浏览器和 Node 18+ 都内置了原生 `fetch()` 发网络请求，但 90% 的新手第一次用都会栽在一个惊天设计细节上：**只要服务器给了响应，哪怕状态码是 `404 Not Found` 或 `500 Internal Server Error`，`fetch` 依然算“通信成功”而不会进入 `catch` 块！**只有彻底断网、域名解析失败或主动取消才会 reject。此外，原生 `fetch` 默认没有超时时间，必须用 **`AbortController` + `AbortSignal.timeout(ms)`** 防止接口无限挂死。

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

### 第 18 课 `【核心必学】` 防抖（Debounce）与节流（Throttle）手写直觉

这两个高频面试手写题用生活场景一秒区分：**防抖（Debounce）像坐电梯**——最后一个人进门后等 3 秒再关门，如果在第 2 秒又冲进来一个人，计时器重新清零再等 3 秒（适合搜索框输入、窗口 resize）；**节流（Throttle）像游戏技能冷却 CD**——不管你一秒狂按 20 次键盘，技能每 500 毫秒最多只能放出 1 次（适合滚动加载、防止按钮狂点重复下单）。两者底层全靠前面第 9 课学的**闭包**记住定时器或上次时间戳。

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

## 阶段四：DOM、事件委托、模块化与实战（第 19–24 课）

### 第 19 课 `【核心必学】` 安全 DOM 操作（`textContent` 防 XSS。）

浏览器把 HTML 标签解析成一棵可编程的“家族树”，这就是 **DOM**。你可以用 `document.querySelector()` 像 CSS 一样精准抓到元素，再修改文字、样式或插入新节点。但这里埋着前端头号安全红线 **XSS（跨站脚本攻击）**：如果你把用户输入的评论或昵称直接塞给 `el.innerHTML`，黑客只要填 `<img src=x onerror="alert('盗号')">`，浏览器就会把恶意代码当真执行！**铁律：展示任何来自用户或后端的纯文本，100% 使用 `textContent`**，浏览器会老老实实把它当纯文字显示。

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

**新手最容易踩的坑**：在 `for` 循环里每循环一次就 `list.appendChild(li)` 并且同步读取 `el.offsetHeight`，导致浏览器连续触发上千次页面重排（Layout Thrashing）卡成幻灯片！批量插节点请先装进内存盒子 `document.createDocumentFragment()`，最后一次性 `append` 上树。

### 第 20 课 `【核心必学】` 事件冒泡、捕获与事件委托

当你点击列表里某个按钮时，点击事件像水底冒出的气泡，会从按钮一路向上传给 `<li>`、`<ul>`、`<body>` 直到 `document`，这就是**事件冒泡**（反向从外往内传叫捕获）。利用冒泡，前辈们发明了省内存神技——**事件委托**：假设页面有 1000 个动态增删的待办按钮，别傻傻绑定 1000 个监听器，只需在共同的父级 `<ul>` 上挂 **1 个监听器**，再用 `e.target.closest("button")` 精准认出点的是哪一颗按钮，连后续动态新增的按钮也自动生效。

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

**新手最容易踩的坑**：直接判断 `e.target.tagName === "BUTTON"`，结果按钮里面包了个 `<span>` 图标，用户点在图标上时 `e.target` 是 `<span>` 而不是 `<button>`，点击竟然没反应！永远用 **`e.target.closest("button")`** 向上寻找最近的按钮祖先，稳如泰山。

### 第 21 课 `【核心必学】` `localStorage` / `sessionStorage` / Cookie 边界

浏览器给前端准备了三个“随身记事本”：**`localStorage`** 是永久记事本（约 5MB，关掉浏览器下次打开还在，适合存主题深浅色、草稿）；**`sessionStorage`** 是当前标签页临时便签（关标签就没，适合多步表单暂存）；**`Cookie`** 则是每次发同源请求都会自动贴在信封上的小邮票（仅 4KB）。最关键的安全红线：**`localStorage` 对页面上跑的每一段 JS 完全透明，绝不能把高敏登录凭证（如 Refresh Token）存进 `localStorage`！**真正敏感的登录态应由后端种 **`HttpOnly + Secure + SameSite` Cookie**，让 JS 根本摸不到。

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

**新手最容易踩的坑**：忘了 `localStorage` **只能存字符串**，直接 `localStorage.setItem("user", { a: 1 })`，存进去的是毫无用处的 `"[object Object]"`；取出布尔值 `"false"` 直接放进 `if ("false")` 判断居然为真！读写对象/布尔值务必走 `JSON.stringify` / `JSON.parse` 并包 `try/catch`。

### 第 22 课 `【核心必学】` ES Modules（`import / export`）与告别全局变量污染

早年网页引入 5 个 `<script>` 标签，全挤在全局 `window` 里，A 文件定义了个 `format()`，B 文件一不小心也写了个 `format()`，当场互相覆盖排查到怀疑人生。**ES Modules（ESM）**给每个 `.js` 文件盖了独立房间：房间里的变量默认全私有，想给别人用就显式 **`export`**，要用别人的就 **`import`**。在浏览器里给标签加 `type="module"`，在 Node.js 里在 `package.json` 写 `"type": "module"`，就能享受原生模块化和自动严格模式。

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

**新手最容易踩的坑**：一是在本地双击打开 `file://` HTML 文件跑 `type="module"` 会被浏览器 CORS 安全策略拦截，开发务必用本地服务器（如 `npx serve` 或 Vite）；二是混用老式 Node `require()`（CommonJS）和现代 `import`（ESM）导致报错，新项目统一全面拥抱 ESM。

### 第 23 课 `【求职考证】` JS 高频面试 5 连问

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

### 第 24 课 `【进阶精通】` 纯 JS 异步关键词防抖搜索器（零框架）

学完原生 JS 的最高试金石，就是不靠 React/Vue，亲手写出一个能扛住真实网络抖动的**防抖搜索器**！它把本课最核心的 5 项内功拧成一股绳：**防抖**减少无效请求 + **`AbortController`** 自动掐断还在路上的过期旧请求（防“先发后至”把新结果覆盖成旧结果！）+ **`res.ok`** 检查 + **`textContent`** 零 XSS 渲染 + 加载/空/错三态清晰反馈。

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

### 1. 事件循环顺序实测（微任务永远抢在宏任务前。）
```js
console.log("1 sync");
setTimeout(() => console.log("4 macro: setTimeout"), 0);
Promise.resolve().then(() => console.log("3 micro: Promise.then"));
console.log("2 sync");
// 必然输出顺序：1 → 2 → 3 → 4
```

### 2. `fetch` 超时 + 错误状态检查（别忘 `res.ok`。）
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

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. 永远用 `===` 与 `!==`（彻底告别 `'' == 0`、`null == undefined` 魔幻行为）；判断数字注意 `NaN !== NaN`，用 `Number.isNaN()`。
2. 用 `fetch` 必须手动检查 **`if (!res.ok) throw ...`**（`404`/`500` 不会自动抛异常。），且涉及大整型 ID 务必按字符串处理防 `2^53-1` 失精。
3. 做对象深拷贝现代环境优先用原生 **`structuredClone(obj)`**，别再盲用 `JSON.parse(JSON.stringify())`（会默默丢掉 `Date`、`undefined` 和函数。）。

### 二、新人最常「交学费」常见问题与排查顺序
> ⚠️ 常见问题：把宏任务 `setTimeout(0)` 当比微任务 `Promise.then` 先跑、异步循环里用 `var` 或乱用 `forEach(async ...)` 导致顺序全乱、浅拷贝 `{...obj}` 改嵌套字段污染原状态。排查顺序：① 用 `for...of` 或 `Promise.all` 替代 `forEach(async)`；② 嵌套对象用 `structuredClone` 深拷贝；③ `catch` 绝不空写吞异常。

### 三、随身工具箱与老手组合口诀
- Chrome DevTools Console / Sources（条件断点 + `console.table()` 美化数组）
- ESLint + Prettier（自动拦掉漏 `await`、死变量与风格争议）
- Vitest（毫秒级现代单元测试）

> **组合用法口诀**：默认 `const` + 严格模式 `===` → 异步统一 `async/await` 配 `AbortController` 可取消 → 浏览器 Sources 断点与 Performance 排查卡顿。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`DOM`** | Document Object Model | 浏览器把网页 HTML 变成的节点树，JS 靠改它更新页面 |
| **`XSS`** | Cross-Site Scripting | 跨站脚本攻击：往网页塞恶意 JS 偷凭证或冒充操作 |
| **`ESM`** | ECMAScript Modules | 现代 JS 官方模块语法（`import / export`） |
| **`JDK`** | Java Development Kit | Java 开发工具包（含编译器和运行时） |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
| **`HTTP`** | HyperText Transfer Protocol | 网页明文传输协议，浏览器和服务器沟通的基础规则 |
| **`CORS`** | Cross-Origin Resource Sharing | 浏览器同源安全放行规则，前后端不同域名常报它 |
| **`BOM`** | Bill of Materials | 物料清单：造产品所需的全部零件规格与数量表 |
| **`CPU`** | Central Processing Unit | 中央处理器（电脑大脑），负责跑程序、做计算和调度任务 |


### 精通级毕业验收项目与交付标准（现代 JavaScript 核心编程：ES6+ / 异步 / DOM / 事件循环）

- **综合实战任务**：独立交付一个包含表单校验、加载/空/报错态与移动端适配的小型静态/前端页面。核心检验术语：`JSON`、`DOM`、`XSS`、`ESM`。
- **安全与边界红线**：上线前校验资源相对路径大小写与第三方脚本依赖。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 浏览器零控制台报错，桌面与手机均无横向溢出，键盘可基本操作 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 只画了“有数据”的理想图，一断网或输入空值就白屏 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
