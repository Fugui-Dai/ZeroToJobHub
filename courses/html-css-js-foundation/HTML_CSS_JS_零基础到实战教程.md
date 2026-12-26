# HTML5 与 CSS3 现代网页排版教程（含 JS 入门过渡）

> **官方下载、环境安装与权威文档直链**（适配基线：`HTML5 / CSS3 / ES6+` · 核验 `2026-12`）：[VS Code 官网](https://code.visualstudio.com/download) · [Node.js 官网](https://nodejs.org/en/download) · [Git 官网](https://git-scm.com/downloads)  
> *安全提示：一律从上方 `https://` 官网或官方 GitHub Releases 下载，拒绝第三方高速下载站与破解包；安装路径避免中文与空格，版本参数以官方最新文档为准。*

> **拆分导航**：本课聚焦 **HTML5 语义化与 CSS3 现代排版**（保留 JS 入门过渡）。若要系统深学 ES6+、异步 `async/await`、事件循环与 DOM 工程，请前往独立姊妹课 [《现代 JavaScript 核心编程》](../javascript-core-course/现代JavaScript核心编程_ES6_异步_DOM_事件循环教程.html)。

不管你未来想做 **Vue / React、微信小程序、Node.js 全栈，还是只是能看懂并改漂亮自己 AI 生成的网页**，这“前端三剑客”都是绕不过去的地基。  
> **大白话总比喻（盖房子）**：**HTML** ＝ 钢筋水泥毛坯骨架（有标题、段落、按钮）；**CSS** ＝ 装修配色排版（好不好看、手机上挤不挤）；**JavaScript** ＝ 水电智能开关（点按钮弹窗、搜东西过滤、发请求拿数据）。

*(注：本课通用浏览器标准，不区分操作系统差异；只需任意现代浏览器 + VS Code 即可开练。学完无缝衔接 **[TypeScript + Vue 3](../typescript-vue3-course/TypeScript_Vue3_工程化求职教程.html)** 与 **[Node.js 全栈](../nodejs-fullstack-handbook/nodejs_fullstack_complete_handbook.html)**。)*

## 阶段一：HTML5 网页骨架与语义化（第 1–6 课）

### 第 1 课：第一个网页与 VS Code 实时预览`【零基础必修】`
新建 `index.html`，在 VS Code 里输入 `!` 按回车（Emmet 快捷展开标准骨架），装一个 Live Server 插件即可保存自动刷新。认清核心结构：`<!DOCTYPE html>`、`<head>`（给浏览器看的设置，如 UTF-8 与 `viewport`）、`<body>`（给用户看的画面）。

**5 分钟练习**：创建一个含标题 `<h1>` 和一段介绍 `<p>` 的 `index.html` 并在浏览器打开。
<details>
<summary>自测：`<head>` 里的 `<meta name="viewport" ...>` 忘了写会怎样？</summary>
在手机上打开时网页会按电脑宽度缩成蚂蚁字，无法正常适配。
</details>
### 第 2 课：语义化标签（别满屏全写 `<div>`）`【零基础必修】`
用 `<header>`、`nav`、`<main>`、`<section>`、`<article>`、`<footer>` 表达结构含义，既方便搜索引擎 SEO，也方便屏幕阅读器（无障碍）和 AI 准确理解你的页面。

**5 分钟练习**：把一份个人主页草稿划分出 `header / nav / main / footer`。
<details>
<summary>自测：跳页面链接用 `<a>` 还是 `<button>`？</summary>
跳转链接用 `<a href="...">`，执行动作（提交/弹窗/切换）用 `<button type="button">`。
</details>
### 第 3 课：图片、音视频、列表与表格`【零基础必修】`
图片必写 **`alt`** 文字（图挂了或视障用户也能读）；表格用 `<table><thead><tbody><tr><th><td>` 展示二维数据，**别再用表格给网页排版布局！**（那是 2005 年的老古董做法。）

**5 分钟练习**：写一个 3 行课程表表格并配一张带 `alt` 的图片。
<details>
<summary>自测：为什么 `<img loading="lazy">` 对长网页有用？</summary>
让屏幕外暂时看不到的图片延迟加载，首屏打开更快更省流量。
</details>
### 第 4 课：表单、输入控件与原生校验`【核心必学】`
`<form>` + `<label for="email">` + `<input type="email" required>` + `<select>` + `<textarea>`。给 `input` 绑定 `label` 后，点击文字也能聚焦输入框，手机端还能自动弹出正确键盘（如数字/邮箱键盘）！

**5 分钟练习**：做一个含邮箱、密码和“记住我”复选框的登录表单。
<details>
<summary>自测：前端加了 `required` 校验，后端还需要再校验一次吗？</summary>
必须！前端校验只管体验，用户随时能绕过前端直接发请求。
</details>
### 第 5 课：路径铁律（相对路径 vs 绝对路径）`【零基础必修】`
`./img/a.png`（当前目录）、`../assets/s.css`（上一级目录）。**绝对别把图片路径写成 `C:\Users\...\a.png`！** 一发给别人或传上服务器全部裂图！

**5 分钟练习**：模拟 `pages/about.html` 引用外层 `assets/logo.png` 的正确相对路径。
<details>
<summary>自测：上两级目录怎么写？</summary>
`../../`。
</details>
### 第 6 课：浏览器 DevTools（F12）必会 4 个面板`【零基础必修】`
1. **Elements**：点元素实时改 CSS；2. **Console**：看红色 JS 报错；3. **Network**：查接口 404/500 与慢资源；4. **手机图标（Device Toolbar）**：秒测窄屏效果。

**5 分钟练习**：按 F12 选中当前课程标题，把文字颜色临时改成红色看效果（刷新即恢复）。
<details>
<summary>自测：在 F12 Elements 里改完 CSS 会自动保存到硬盘文件吗？</summary>
不会，只是临时调试预览，必须改回你的 `.css` 源码。
</details>
## 阶段二：CSS3 装修、Flexbox / Grid 与响应式（第 7–14 课）

### 第 7 课：选择器、优先级与 CSS 变量`【零基础必修】`
优先级记忆：`!important`（少用！）＞ 内联 `style` ＞ `#id` ＞ `.class` ＞ 标签名。现代 CSS 必用 **自定义属性（变量）**：`:root { --accent: #2563eb; }`，一键换深浅色主题就靠它！

**5 分钟练习**：写出用 `[data-theme="dark"]` 覆盖 `--bg` 与 `--text` 的变量块。
<details>
<summary>自测：两个相同权重的选择器冲突时谁生效？</summary>
写在文件更后面的那一条（层叠顺序）。
</details>
### 第 8 课：盒模型（Box Model）与 `box-sizing: border-box``【核心必学】`
每个元素都是一个快递箱：`content`（物品）+ `padding`（泡沫缓冲）+ `border`（纸箱壁）+ `margin`（箱子间距离）。**开局第一行 CSS 铁律：`*, *::before, *::after { box-sizing: border-box; }`！** 否则设了 `width: 200px` 再加 `padding: 20px` 盒子会胖成 `240px` 直接撑破布局！

**5 分钟练习**：画一张草图区分 `padding`（内边距）和 `margin`（外边距）。
<details>
<summary>自测：开启 `box-sizing: border-box` 后，`width: 200px; padding: 20px;` 的盒子总宽度是多少？</summary>
`200px`（padding 和 border 算在 200px 里面）。
</details>
### 第 9 课：Flexbox 一维布局（日常 80% 排版神器）`【核心必学】`
水平导航栏、卡片按钮两端对齐、万能垂直居中——全靠 `display: flex`！记住主轴 `justify-content`、交叉轴 `align-items`、换行 `flex-wrap: wrap` 与间距 `gap`。

> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `flexbox_lab`。

**5 分钟练习**：在上方调试台把 3 个方块调成“水平居中 + 底部对齐 + 间距 28px”。
<details>
<summary>自测：怎么用 3 行 Flex 代码实现文字在盒子里绝对水平垂直居中？</summary>
`display: flex; justify-content: center; align-items: center;`。
</details>
### 第 10 课：CSS Grid 二维网格布局（书架卡片神器）`【核心必学】`
一句话做出免媒体查询的自适应卡片墙：
```css
.grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 16px;
}
```

**5 分钟练习**：对比 Flexbox（一维排一行或一列）和 Grid（二维行列网格）各自最拿手的地方。
<details>
<summary>自测：`1fr` 在 Grid 里代表什么？</summary>
按比例分配剩余可用空间的 1 份（fraction）。
</details>
### 第 11 课：定位（`relative` / `absolute` / `fixed` / `sticky`）`【核心必学】`
- `sticky`：吸顶导航栏神器；
- `fixed`：右下角“回到顶部”悬浮按钮；
- **口诀“子绝父相”**：子元素 `absolute` 时，必须在最近的父容器上写 `position: relative` 拴住它，否则会跑到整个屏幕角落！

**5 分钟练习**：解释为什么右上角小红点徽章常用“父 `relative` + 子 `absolute`”。
<details>
<summary>自测：`position: sticky; top: 0;` 失效最常见的原因是什么？</summary>
某个祖先元素设置了 `overflow: hidden` 截断了粘性滚动。
</details>
### 第 12 课：排版、配色对比度与响应式媒体查询`【核心必学】`
正文行高建议 `1.6～1.75`、阅读行宽控在 `60～75ch`；**文字与背景对比度达标**（别用浅灰字写白底！）。移动端优先写 `@media (max-width: 768px) { ... }` 收起多列为单列。

**5 分钟练习**：检查你平时看过的网页在手机宽度下有没有讨厌的“底部横向滚动条”。
<details>
<summary>自测：使用 `min(92vw, 1200px)` 控制容器宽度有什么好处？</summary>
宽屏不超过 1200px 防散架，窄屏自动留出左右呼吸边距。
</details>
### 第 13 课：过渡、动效与 `prefers-reduced-motion``【进阶精通】`
优先只对 `transform` 和 `opacity` 做动画（GPU 合成流畅不重排），别猛动 `width`/`top`/`left`。尊重系统“减弱动态效果”设置。

**5 分钟练习**：给按钮加一个悬停轻微上浮 `transition: transform .15s ease;`。
<details>
<summary>自测：为什么动画改 `transform: translateY(-2px)` 比改 `margin-top` 更流畅？</summary>
不触发整个页面的布局重排（Reflow），性能开销极低。
</details>
### 第 14 课：现代 CSS 工具格局（手写 CSS vs Tailwind）`【看方向选学】`
学扎实原生 CSS 后，Tailwind CSS（类名原子化）看 10 分钟就能上手；**千万别跳过原生 CSS 直接死背 Tailwind 类名！**

**5 分钟练习**：把 `.btn { padding: 8px 16px; border-radius: 8px; }` 对照理解原子类思想。
<details>
<summary>自测：为什么离线单文件网页要避免直接引外网 Tailwind CDN JS？</summary>
断网白屏、加载闪烁且体积冗余；应使用构建后的静态 CSS 或手写精简样式。
</details>
## 阶段三：现代 JavaScript 核心与 DOM 交互（第 15–22 课）

### 第 15 课：`let` / `const` 与告别 `var` 坑`【零基础必修】`
铁律：**默认全用 `const`，确实需要重新赋值才用 `let`，彻底忘掉老古董 `var`（函数作用域泄漏/变量提升坑王）！** 比较永远用严格相等 **`===`**，别用会乱转类型的 `==`！

**5 分钟练习**：猜一猜 `0 == ""` 和 `0 === ""` 分别是什么，并在控制台验证。
<details>
<summary>自测：`const arr = [1, 2]; arr.push(3);` 会报错吗？</summary>
不会！`const` 锁死的是变量指向的引用地址，不禁止修改数组内部内容。
</details>
### 第 16 课：箭头函数、解构赋值、模板字符串与扩展运算符`【核心必学】`
```js
const { name, age = 18 } = user;
const merged = { ...defaults, ...custom };
const msg = `你好，${name}（${age} 岁）`;
const double = (n) => n * 2;
```

**5 分钟练习**：用解构 + `...` 合并两份配置对象，不改动原对象。
<details>
<summary>自测：`const b = { ...a };` 是深拷贝还是浅拷贝？</summary>
浅拷贝（第一层新建，嵌套对象仍共享引用）。
</details>
### 第 17 课：数组高阶三剑客（`map` / `filter` / `reduce`）`【核心必学】`
现代前端每天都在写：`filter`（筛出符合条件的）→ `map`（变形为新数组/HTML 卡片）→ `reduce`（汇总求和）。它们**不破坏原数组**，代码干净极了！

**5 分钟练习**：从商品数组中筛出 `price > 50` 的项并算出总价。
<details>
<summary>自测：`map` 和 `forEach` 最大的区别是什么？</summary>
`map` 会返回一个同长度的新数组；`forEach` 只执行副作用，返回 `undefined`。
</details>
### 第 18 课：DOM 操作与 XSS 安全防线`【核心必学】`
选中元素：`document.querySelector(".btn")`；改文本用 **`el.textContent = userInput`**（安全转义！）。**绝不要把不可信的用户输入直接塞进 `el.innerHTML = userInput`（XSS 脚本注入漏洞！）**。

**5 分钟练习**：写一个点击按钮让计数器 +1 并更新 `textContent` 的脚本。
<details>
<summary>自测：`textContent` 与 `innerHTML` 在渲染 `<script>` 或 `<img>` 标签时有什么区别？</summary>
`textContent` 只当纯文本显示非常安全；`innerHTML` 会当作 HTML 解析执行，易引发 XSS。
</details>
### 第 19 课：事件监听与事件委托（高性能秘诀）`【核心必学】`
有一张 500 行的表格，别给 500 个按钮各绑一个 `addEventListener`！把监听挂在父容器 `table` 上，利用**事件冒泡**判断 `e.target.closest("[data-action]")`，既省内存又自动支持动态新增的行！

**5 分钟练习**：写出用 `dataset` + `closest()` 实现列表删除按钮委托的伪代码。
<details>
<summary>自测：表单提交事件监听里不写 `e.preventDefault()` 会发生什么？</summary>
浏览器会按默认行为整页刷新提交表单，导致 JS 状态丢失。
</details>
### 第 20 课：Promise、`async / await` 与事件循环（Event Loop）`【核心必学】`
JS 是**单线程**，靠事件循环处理异步不卡界面。现代写法一律用 **`async/await` + `try/catch`**（告别一层套一层的“回调地狱”！）。多个互不依赖的请求用 `Promise.all([...])` 并发提速。

**5 分钟练习**：用 `setTimeout` 包裹一个 `Promise` 实现 `sleep(ms)` 函数。
<details>
<summary>自测：`Promise.all` 中如果某 1 个请求失败了会怎样？</summary>
整个 `Promise.all` 立即 reject 进入 `catch`；若希望互不连坐需用 `Promise.allSettled`。
</details>
### 第 21 课：`fetch` 请求接口、错误处理与 `localStorage``【核心必学】`
> ⚠️ **经典陷阱**：`fetch()` 遇到服务器返回 `404` 或 `500` **并不会自动抛异常**！必须手动检查 `if (!res.ok) throw new Error(res.status)`！
本地存小配置用 `localStorage.setItem("key", JSON.stringify(obj))`，读取时务必包 `try/catch`（防脏 JSON 或无痕模式报错）。

**5 分钟练习**：封装一个安全的 `safeReadJSON(key, fallback)` 函数。
<details>
<summary>自测：为什么绝不能把用户明文密码或敏感 API Key 放进 `localStorage`？</summary>
任何同源 JS 都能读取 `localStorage`，一旦遭遇 XSS 立刻全盘泄露。
</details>
### 第 22 课：ES 模块（`import` / `export`）与常见作用域陷阱`【核心必学】`
`<script type="module" src="./main.js"></script>` 天然拥有独立模块作用域、严格模式，彻底告别全局变量打架！

**5 分钟练习**：把一个小工具函数拆成 `export function formatTime()` 并在另一文件 `import` 使用。
<details>
<summary>自测：为什么 `type="module"` 在直接双击 `file://` 打开时常报错？</summary>
浏览器的 CORS 安全策略拦截了 `file://` 下的模块加载，开发时需启本地 HTTP 服务（如 Live Server）。
</details>
## 阶段四：综合实战与进阶衔接（第 23–26 课）

### 第 23 课：防抖（Debounce）与节流（Throttle）`【核心必学】`
- **防抖**：像电梯关门——一直有人按搜索键就不发请求，等用户停手 300ms 再查一次；
- **节流**：像技能冷却 CD——滚动屏幕每秒触发 60 次，限制每 100ms 最多算 1 次。

**5 分钟练习**：说出“搜索框实时联想”和“页面滚动吸顶计算”分别用哪个。
<details>
<summary>自测：高频搜索框不加防抖会造成什么后果？</summary>
打 10 个字发出 10 次接口请求，且先发的慢请求可能后返回覆盖最新结果。
</details>
### 第 24 课：无障碍（A11y）与表单体验打磨`【核心必学】`
确保纯键盘 `Tab` 可聚焦按钮、弹窗支持 `Esc` 关闭、焦点框清晰、图片有 `alt`、颜色不是唯一状态提示（配图标或文字）。

**5 分钟练习**：试着不碰鼠标，只用 `Tab` 和 `Enter` 操作一遍 ZeroToJobHub 首页筛选。
<details>
<summary>自测：给纯图标按钮（如 `✕`）应该加什么属性方便屏幕阅读器读懂？</summary>
`aria-label="关闭"`。
</details>
### 第 25 课：综合实战：纯原生待办清单（CRUD + 搜索 + 持久化）`【求职考证】`
不依赖任何框架，完成：① 添加/勾选/删除（事件委托）；② 关键词搜索（防抖）；③ 全部/未完成/已完成筛选；④ `localStorage` 自动保存与 JSON 导入导出。做到这一步，你已经真正入门前端！

**5 分钟练习**：列出这个 Todo 应用的 3 个状态字段（如 `items`、`filter`、`query`）。
<details>
<summary>自测：先改数据状态再统一调用 `render()`，比到处零散手动增删 DOM 节点好在哪？</summary>
单一数据源不容易出现“统计数字和列表行数对不上”的幽灵 Bug（这也是 Vue/React 的核心思想！）。
</details>
### 第 26 课：下一步直通 TypeScript + Vue 3`【求职考证】`
当页面超过 5 个模块、手动 `render()` 开始繁琐时，就是请出框架的最佳时机！立刻衔接 **[TypeScript + Vue 3（24 课）](../typescript-vue3-course/TypeScript_Vue3_工程化求职教程.html)**。

**5 分钟练习**：用一句话总结为什么“先懂原生三剑客，学 Vue/React 只需两天”。
<details>
<summary>自测：Vue/React 底层最终还是编译输出什么给浏览器渲染？</summary>
HTML（DOM）+ CSS + JavaScript。
</details>
## 附录

### 附录 A：CSS / JS 高频速查
| 需求 | 现代写法 |
| :--- | :--- |
| 盒模型防撑破 | `*, *::before, *::after { box-sizing: border-box; }` |
| 居中布局 | `display: flex; justify-content: center; align-items: center;` |
| 自适应卡片墙 | `display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));` |
| 安全写入文本 | `el.textContent = value;` |
| 严格判等 | `a === b` |

### 附录 B：高频新手报错急救
| 现象 | 常见原因 | 解决 |
| :--- | :--- | :--- |
| `Cannot read properties of null` | JS 在 DOM 还没加载前就执行，或选择器拼错 | `<script>` 放 `</body>` 前或加 `defer` |
| `fetch` 没报错但拿不到数据 | 忘了检查 `res.ok` 或忘了 `await res.json()` | 补 `if (!res.ok) throw ...` 与 `await` |
| 布局横向溢出出滚动条 | 固定像素宽太大或 `padding` 撑破 | 开 `border-box`，用 `%`/`fr`/`max-width: 100%` |

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 写 CSS 第一天必加全局 **`*, *::before, *::after { box-sizing: border-box; }`**——否则加个 `padding` 盒子就撑爆换行！
2. 排版优先用 **Flexbox（一维排一行）+ CSS Grid（二维网格）**，少碰 `position: absolute` 硬写死像素；遇到样式死活不生效，直接 DevTools Computed 面板看是谁权重更高盖掉了它！
3. 图片加 `max-width: 100%; height: auto; display: block;` 防撑破移动端与底部神秘 4px 空白缝。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：用 `px` 写死宽窄一换手机就横向溢出、滥用 `z-index: 99999` 依然被父级层叠上下文压住、`<div onclick>` 没键盘焦点无障碍全挂。救火顺序：① 开 DevTools 切手机视口查谁撑宽（常是 `min-width: 0` 缺失或图片缺 `max-width: 100%`）；② 检查父级 `transform/opacity` 是否新建层叠上下文；③ 按钮用 `<button>`、跳转用 `<a>`。

### 三、随身工具箱与老手组合口诀
- Chrome DevTools（Grid/Flex 可视化叠加层 + Lighthouse 性能/无障碍体检）
- VS Code + Live Server / Prettier（保存自动刷新与统一排版）
- Can I Use（用新 CSS 特性前 1 秒查浏览器兼容性）

> **组合用法口诀**：语义化标签打底 → Flexbox/Grid 负责布局 + `clamp()` 做流体字号 → DevTools 切换 375px / 768px / 1440px 三档视口验收。

### 四、「一招验真」带徒弟自检
- **通关动作**：不用定位 hack，1 分钟内写出一个手机单列、桌面 3 列自适应、超长英文单词不会撑破边框的卡片网格，并可用 Tab 键正常切换焦点。
