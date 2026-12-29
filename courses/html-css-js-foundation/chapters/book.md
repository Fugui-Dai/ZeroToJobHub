# HTML5 语义化与浏览器基础：文档结构 / 表单 / 无障碍 / DevTools 与 SEO（18 课 + 2 附录）

> **官方下载、环境安装与权威文档直链**（适配基线：`HTML5 Living Standard` · 核验 `2026-12`）：[MDN HTML 参考](https://developer.mozilla.org/zh-CN/docs/Web/HTML) · [VS Code 官网](https://code.visualstudio.com/download) · [WHATWG HTML 规范](https://html.spec.whatwg.org/)  
> *安全提示：一律从上方 `https://` 官网下载工具；安装路径避免中文与空格，属性与兼容性以 MDN / Can I Use 最新文档为准。*

> **大厂零冗余三课分工（方案 B · 零重复）**：本课只专心讲透 **① HTML5 语义化骨架、表单、无障碍、SEO 与浏览器解析**。  
> - **CSS 盒模型、Flexbox / Grid、响应式与 60fps 动效** → 前往 [② CSS 现代布局精通](../css-modern-layout-course/CSS现代布局零基础到Flex_Grid响应式与动效精通教程.html)  
> - **JavaScript 语法、闭包、异步 `async/await`、DOM 与防抖节流** → 前往 [③ JavaScript 核心编程](../javascript-core-course/现代JavaScript核心编程_ES6_异步_DOM_事件循环教程.html)

**大白话总比喻（盖房子）**：如果一个网页是一栋房子，**HTML5 就是钢筋水泥结构与门窗图纸**——先决定哪里是大门（`<header>`）、哪里是走廊（`<nav>`）、哪里是客厅（`<main>`）、哪里是表格账本（`<table>`）、哪里是登记表（`<form>`）。哪怕**一行 CSS 和一行 JS 都不写**，一份合格的 HTML5 页面也必须清晰可读、能用键盘操作、能被搜索引擎和读屏器正确理解。

## 阶段一：网页骨架与文档基础（第 1–5 课）

### 第 1 课 `【零基础必修】` 第一个 HTML5 网页与 VS Code 实时预览

新建 `index.html`，在 VS Code 里输入 `!` 再按回车，Emmet 会自动展开标准 HTML5 骨架。不要死背，只认清四个必须存在的部件：`<!doctype html>`（告诉浏览器启用现代标准模式，别退回 20 年前的怪异模式）、`<html lang="zh-CN">`（声明页面主语言，帮助读屏器和翻译插件选对发音）、`<head>`（给浏览器、搜索引擎和分享卡片看的元数据）、`<body>`（真正呈现给用户看的内容）。

```html
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>我的第一个网页</title>
</head>
<body>
  <h1>你好，HTML5</h1>
  <p>哪怕不写 CSS，浏览器也会给出清晰的默认层级。</p>
</body>
</html>
```

为什么装 Live Server 插件？因为保存后浏览器自动刷新，反馈闭环缩短到 0.5 秒。**5 分钟练习**：创建一个含 `<h1>`、`<h2>` 和两段 `<p>` 的页面，删掉 `<meta charset="utf-8">` 看中文是否出现乱码，再加回来。

<details>
<summary>自测：<code>&lt;meta name="viewport" ...&gt;</code> 忘了写，在手机上会怎样？</summary>
手机浏览器会假装自己是一台 980px 宽的电脑屏幕，把整个网页缩成极小的蚂蚁字，必须双指放大才能看清。
</details>

### 第 2 课 `【零基础必修】` 语义化标签（告别满屏全写 `<div>`）

很多新手和偷懒的代码生成器喜欢把整页全包在 `<div>` 里，看起来也能显示，却把结构信息全扔掉了。**HTML5 地标标签**让机器和人都一眼看懂每块区域的角色：

| 标签 | 角色定位 | 常见误区 |
| :--- | :--- | :--- |
| `<header>` | 页面或某篇文章的头部（Logo、标题、导语） | 一页可以有多个（如 `<article>` 内也能有） |
| `<nav>` | **主要**导航链接组（页头菜单、侧栏目录） | 不是所有链接都要包 `<nav>` |
| `<main>` | 全页**唯一**核心主内容 | 同一文档通常只放一个可见 `<main>` |
| `<article>` | 可独立分发/订阅的完整内容（博客、卡片、帖子） | 不要拿来包纯装饰背景框 |
| `<section>` | 有**明确主题标题**的章节分组 | 没标题的纯样式盒子该用 `<div>` |
| `<aside>` | 与正文弱相关的侧栏、提示框、延伸阅读 | 别把主内容塞进 `<aside>` |
| `<footer>` | 页脚版权、备案、联系方式或文章末尾信息 | 同样可出现在文章内部 |

**黄金口诀**：先想“它是什么角色”，找不到合适语义标签时，**才退回 `<div>`（块级容器）和 `<span>`（行内容器）**。跳页面用 `<a href="...">`，执行动作（提交、弹窗、切换）用 `<button type="button">`。

<details>
<summary>自测：<code>&lt;div onclick="..."&gt;</code> 当按钮用，会丢掉哪些原生能力？</summary>
丢掉 Tab 键盘聚焦、Enter/Space 自动触发、<code>disabled</code> 禁用态和读屏器“按钮”角色播报。
</details>

### 第 3 课 `【零基础必修】` 标题层级、文本语义、列表与引用

标题 `<h1>`–`<h6>` 不是用来调字号大小的（字号归 ② CSS 管！），而是**整篇文章的大纲目录**：一个页面通常只有 1 个 `<h1>`，往下按 `h2 → h3 → h4` 逐级嵌套，不要从 `h1` 直接跳到 `h4`。常用正文语义标签：

- **强调与提醒**：`<strong>`（重要内容，读屏器会加重语气）、`<em>`（语义强调）、`<mark>`（检索高亮关键词）。
- **代码与时间**：`<code>`（行内代码）、`<pre><code>`（保留缩进的代码块）、`<kbd>`（快捷键如 `<kbd>Ctrl</kbd>+<kbd>S</kbd>`）、`<time datetime="2026-12-28">2026 年 12 月 28 日</time>`（机器可读时间）。
- **列表三兄弟**：无序列表 `<ul>`（菜单、要点）、有序列表 `<ol>`（步骤顺序）、定义列表 `<dl><dt><dd>`（术语解释、键值详情）。
- **引用与配图**：`<blockquote>`（大段引用，可配 `cite`）、`<figure>` + `<figcaption>`（图表与图注打包绑定）。

**5 分钟练习**：把一份菜谱改成语义结构：标题 `<h1>`、食材用 `<ul>`、做法步骤用 `<ol>`、烹饪时间用 `<time>`。

<details>
<summary>自测：想让一段普通文字变粗但没有“非常重要”的语义，应该用什么？</summary>
在 HTML 里保留普通 <code>&lt;p&gt;</code> 或 <code>&lt;span&gt;</code>，去 CSS 里设 <code>font-weight: 700</code>；不要滥用 <code>&lt;h3&gt;</code> 或 <code>&lt;strong&gt;</code> 凑视觉大小。
</details>

### 第 4 课 `【零基础必修】` 超链接、锚点与路径铁律

网页之所以叫“网（Web）”，靠的就是 `<a href="...">`。掌握 4 种常见目标与 **1 条安全红线**：

- **站内相对路径**（最重要！）：`./detail.html`（同级）、`../assets/logo.svg`（上一级）、`../../index.html`（上两级）。**绝对禁止把本地图片或链接写成 `C:\Users\张三\Desktop\a.png`！** 发给别人或部署上线立刻全裂。
- **页内锚点跳转**：目标元素加 `id="faq"`，链接写 `<a href="#faq">跳到问答</a>`。
- **功能协议**：`mailto:hi@example.com`（唤起邮件）、`tel:10086`（手机拨号）、`download` 属性（提示下载而非打开）。
- **外链安全红线**：凡用 `target="_blank"` 新开标签页，养成习惯补齐 `rel="noopener noreferrer"`，防止旧环境下新页反控原窗口并减少来源泄漏。

**5 分钟练习**：假设目录为 `site/docs/guide.html`，要引用 `site/images/cat.webp` 和回到 `site/index.html`，写出正确的两条相对路径（`../images/cat.webp`、`../index.html`）。

<details>
<summary>自测：根绝对路径 <code>/assets/a.css</code> 在直接双击打开本地 <code>file://</code> 时为什么容易失效？</summary>
<code>/</code> 在 <code>file://</code> 下会指向磁盘根目录（如 <code>C:/assets/a.css</code>）而不是项目根目录；本地离线站点优先使用相对路径。
</details>

### 第 5 课 `【核心必学】` 图片、音视频与原生懒加载

多媒体是网页体积大头，也是首屏抖动（CLS）的头号元凶。写 `<img>` 记住“**四件套**”：

```html
<img
  src="./cover.webp"
  alt="双人协作核对网页原型图的桌面场景"
  width="640"
  height="360"
  loading="lazy"
  decoding="async"
/>
```

- **`alt` 规则**：内容图写清“图里是什么”；纯装饰底纹必须写空 `alt=""`（让读屏器直接跳过，而不是把冗长文件名念出来）。
- **预留尺寸 `width`/`height`**：浏览器在图片下载完成前就知道宽高比，提前占好坑位，页面不会突然往下跳。
- **懒加载 `loading="lazy"`**：首屏**关键大图（LCP）不要加**（反而变慢！）；折叠线以下的长列表图再加 `loading="lazy"`。
- **响应式换图 `<picture>`**：按屏幕宽度或格式支持优先提供 WebP/AVIF，兜底 JPG；音视频 `<video controls preload="metadata" poster="...">` 避免一打开页面就偷跑几百 MB 流量。

<details>
<summary>自测：首屏正中央最重要的 Banner 大图，应该加 <code>loading="lazy"</code> 吗？</summary>
不应该！反而应该保持默认立即加载（必要时 <code>fetchpriority="high"</code>），避免推迟首屏主图渲染。
</details>

## 阶段二：表格、表单与原生交互控件（第 6–10 课）

### 第 6 课 `【核心必学】` 数据表格语义化（别再用表格给网页排版！）

用 `<table>` 给整页分栏是 2000 年代的遗留做法。现代网页中，`<table>` **只用于真正的二维数据**（课表、对比矩阵、订单账单）：

```html
<table>
  <caption>2026 前端地基三门课分工</caption>
  <thead>
    <tr>
      <th scope="col">顺序</th>
      <th scope="col">课程</th>
      <th scope="col">负责范围</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th scope="row">①</th>
      <td>HTML5 语义化基础</td>
      <td>骨架、表单、无障碍、SEO</td>
    </tr>
  </tbody>
</table>
```

`scope="col"` 标明列头、`scope="row"` 标明行头，`<caption>` 给表格一个正式标题。遇到跨列/跨行合并单元格用 `colspan`/`rowspan`，但记住：**如果是准备导入 Excel 或做筛选排序的数据表，尽量保持规整二维结构，不要滥用合并单元格。**

<details>
<summary>自测：在读屏器里，正确标注 <code>&lt;th scope="col"&gt;</code> 有什么实际好处？</summary>
读屏器移动到某个单元格时，会自动先播报对应的列名和行名，盲人用户不会迷失在数字海洋里。
</details>

### 第 7 课 `【核心必学】` 表单骨架、`<label>` 绑定与 `<fieldset>` 分组

表单是网站收集用户输入的核心通道。三条铁律：
1. **每个输入控件必须有 `<label>`**：用 `for="user_phone"` 绑定 `id="user_phone"`（切忌只写 `placeholder` 当标签——用户一打字，提示就消失，过会儿根本想不起来这格填什么！）。
2. **`name` 属性决定提交键名**：没有 `name` 的 `<input>` 在表单提交时**会被完全忽略**，后端什么也收不到！
3. **相关单选/复选框用 `<fieldset>` + `<legend>` 打包**：比如“支付方式”一组单选按钮，`<legend>` 就是这组问题的总标题。

```html
<form action="/api/feedback" method="post">
  <fieldset>
    <legend>联系信息</legend>
    <label for="fb_name">称呼</label>
    <input id="fb_name" name="name" type="text" required />
  </fieldset>
  <button type="submit">提交反馈</button>
</form>
```

**易踩坑**：`<form>` 里的普通辅助按钮（如“清空”或“发送验证码”）必须显式写 **`type="button"`**，否则默认是 `type="submit"`，一点就把整张表单交出去！

<details>
<summary>自测：用户点了 <code>&lt;label&gt;电子邮箱&lt;/label&gt;</code>，为什么光标没跳进输入框？</summary>
多半是 <code>for</code> 的值和 <code>input</code> 的 <code>id</code> 没对上（或写成了 <code>name</code>）。
</details>

### 第 8 课 `【核心必学】` 现代输入控件全览与手机键盘优化

别把所有输入框都偷懒写成 `type="text"`！选对 `type` 和 `inputmode`，免费获得更好的体验和原生校验：

| 场景 | 推荐写法 | 浏览器/手机收益 |
| :--- | :--- | :--- |
| 邮箱 | `type="email" autocomplete="email"` | 手机自动出 `@` 键 + 基础格式检查 |
| 手机号 | `type="tel" inputmode="numeric" autocomplete="tel"` | 手机直接弹九宫格数字键盘 |
| 金额/验证码 | `type="text" inputmode="decimal"` / `"numeric"` | 避免 `type="number"` 滚轮误改数值或吞前导 `0`！ |
| 搜索框 | `type="search"` | 自带清空叉号与键盘“搜索”键 |
| 日期/文件 | `type="date"` / `type="file" accept="image/*"` | 原生日期选择器 / 过滤文件类型 |
| 可选建议 | `<input list="cities">` + `<datalist id="cities">` | 既能手输也能下拉选提示项 |

**老师傅提醒**：做短信验证码或身份证号时**千万别用 `type="number"`**——它不仅会在前导 `0` 和超长数字精度上坑你，鼠标滚轮一滑还会把金额改掉！改用 `type="text" inputmode="numeric"`。

<details>
<summary>自测：为什么银行卡号、邮政编码推荐用 <code>type="text" inputmode="numeric"</code>？</summary>
它们本质上是“数字字符组成的编号”，不是用来做加减乘除的数值；这样既保留手机数字键盘，又避免滚轮误改和去掉前导 0。
</details>

### 第 9 课 `【进阶精通】` 原生表单校验与安全底线

HTML5 自带一套零 JS 校验属性：`required`（必填）、`minlength` / `maxlength`（字数）、`min` / `max` / `step`（范围）、`pattern="^[0-9]{6}$"`（正则，配合 `title` 给友好提示）。提交时浏览器会自动拦截并把焦点移到第一个不合法的输入框。

- **何时用 `novalidate`**：当你打算用自定义 JS 提示样式统一展示错误时，可以在 `<form novalidate>` 关闭默认气泡——但必须确保自定义提示依然可达且清晰（涉及 JS 部分请转 ③ JavaScript）。
- **不可妥协的安全红线**：**前端 HTML5 校验只负责改善用户体验，永远不能当安全防线！** 任何人按 F12 就能删掉 `required` 和 `maxlength` 直接伪造请求，**服务端必须对每一字段做完整二次校验**。

<details>
<summary>自测：把 <code>&lt;input type="file" accept=".png,.jpg"&gt;</code> 加上后，后端就可以放心不检查文件类型了吗？</summary>
绝对不行！<code>accept</code> 只是打开选框时的默认过滤，用户随时可以切到“所有文件”或绕过浏览器直接上传恶意脚本。
</details>

### 第 10 课 `【进阶精通】` 零 JS 原生交互标签：`<details>`、`<dialog>` 与 `<progress>`

现代 HTML5 已经把很多以前非得写几十行 JS 的组件做成了原生标签——**零脚本、自带无障碍、加载飞快**：

- **`<details>` + `<summary>`**：折叠问答、设置抽屉（就是你现在正在点的自测框！）。自带回车/空格键交互，连浏览器 `Ctrl+F` 搜到折叠区里面的字都会自动帮你展开！
- **`<dialog>`**：原生模态弹窗（配合 JS `showModal()` 开启，自动带背景遮罩 `::backdrop`、聚焦锁与按 `Esc` 关闭）。
- **`<progress value="65" max="100">`** 与 **`<meter value="0.7">`** ：前者表示**任务进度**（下载 65%），后者表示**已知区间的度量**（磁盘已用 70%）。
- **新标准 `popover` 属性**：无 JS 一键做轻量气泡提示菜单（老旧浏览器使用前先查 Can I Use）。

<details>
<summary>自测：用 <code>&lt;details&gt;</code> 做 FAQ 折叠面板，相比纯 JS 控制 <code>display: none</code> 有什么隐藏优势？</summary>
浏览器原生支持键盘操作与页面内查找自动展开，且在 JS 报错或被禁用时内容依然正常可读。
</details>

## 阶段三：浏览器底层、无障碍与 SEO 元信息（第 11–15 课）

### 第 11 课 `【核心必学】` `<head>` 关键元信息、Favicon、Open Graph 与移动端适配

`<head>` 决定了你的页面在**浏览器标签、搜索引擎结果、微信/飞书转发卡片**里的第一印象：

```html
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
<meta name="description" content="用 150 字内清晰概括本页核心价值" />
<meta property="og:title" content="分享卡片标题" />
<meta property="og:description" content="分享卡片摘要" />
<meta property="og:image" content="https://example.com/share.jpg" />
<link rel="icon" href="./assets/logo.svg" type="image/svg+xml" />
<link rel="canonical" href="https://example.com/article" />
```

- **`viewport-fit=cover`**：适配手机全面屏/刘海屏（配合 CSS `env(safe-area-inset-*)`）。
- **`<link rel="canonical">`**：避免带参数的不同 URL（如 `?from=wechat`）分散搜索权重。
- **离线注意**：纯本地项目千万不要在 `<head>` 里塞外网字体、CDN 脚本或统计探针，断网直接卡白屏。

<details>
<summary>自测：全站 100 个页面把 <code>&lt;title&gt;</code> 全写成“我的网站”，最大问题是什么？</summary>
浏览器开多个标签分不清哪页是哪页，搜索引擎也无法判断每页的主题相关性。
</details>

### 第 12 课 `【进阶精通】` 无障碍（A11y）必修：键盘、对比度与 ARIA 最小原则

无障碍不只是帮助视障或行动不便人群，也在帮助**阳光下的手机用户、单手抱娃的用户、只用键盘的高效率工程师**。牢记三条底线：
1. **ARIA 第一法则**：**能用原生 HTML 标签解决，就绝不用 ARIA 硬拼！** `<button>` 永远比 `<div role="button" tabindex="0">` 靠谱十倍。
2. **键盘全通路**：所有可点击控件都能被 `Tab` 走到、能看出明显焦点框（别全局粗暴写 `outline: none`！）、弹窗支持 `Esc` 关闭。
3. **非颜色唯一提示**：报错不能只把边框变红，还要配文字或图标（色觉障碍者分不清红绿）。动态区域（如搜索结果计数）可加 `aria-live="polite"` 温柔播报。

<details>
<summary>自测：纯图标按钮（如顶栏 <code>◐</code> 或 <code>×</code>）没有可见文字，读屏器会怎么办？必须补什么属性？</summary>
不补说明读屏器只会念“按钮”或奇怪符号；必须补 <code>aria-label="切换深浅主题"</code> / <code>aria-label="关闭"</code>。
</details>

### 第 13 课 `【核心必学】` 浏览器 DevTools（F12）必会 4 个面板

写网页不打开 F12 等于蒙眼修车。先吃透 4 个最常用的面板：
1. **Elements**：查看最终解析出的 DOM 树、增删改属性、开启 **Accessibility 树**检查语义角色；右侧临时调样式（记得改完要写回源码，刷新会丢失！）。
2. **Console**：第一时间抓红色报错、测试小表达式。
3. **Network**：看资源是否 `404` / `500`、哪张图片最大拖慢打开速度、勾选 **Disable cache** 排查缓存假象。
4. **Lighthouse**：一键跑“性能 / 无障碍 / 最佳实践 / SEO”体检报告，按红色建议逐条修复。

**5 分钟练习**：打开任意网页按 `F12` → 点手机图标切 `390×844` 窄屏 → 切 `Network` 刷新一次，找到体积最大的前 3 个资源。

<details>
<summary>自测：为什么调试更新了 CSS/JS 却看不到变化，先查哪个开关？</summary>
检查 Network 面板是否命中了浏览器强缓存（可勾选 Disable cache 或强刷 <code>Ctrl+Shift+R</code>）。
</details>

### 第 14 课 `【进阶精通】` HTML 安全与资源加载策略（`defer` / `async` / `sandbox`）

`<script>` 放在 `<head>` 里不加修饰，浏览器遇到它就会**停下 HTML 解析**去下载并执行脚本，导致页面白屏半天！三选一决策表：

| 写法 | 下载时机 | 执行时机 | 适用场景 |
| :--- | :--- | :--- | :--- |
| `<script src>`（默认） | 立即暂停解析去下载 | 下载完立刻执行 | 基本不用（除非极小同步主题防闪脚本） |
| `<script defer src>` | 并行下载，**不阻塞解析** | **HTML 解析完后按顺序**执行 | **绝大多数业务脚本首选！** |
| `<script async src>` | 并行下载，**不阻塞解析** | 谁先下完谁立刻执行（不保顺序） | 彼此完全独立的统计/插件 |

安全底线：**永远别把用户输入原样拼进 HTML 字符串**（反射/存储型 XSS，详细防御见 ③ JS）；嵌入不可信第三方网页用 `<iframe sandbox="allow-scripts">` 做沙箱隔离，并了解 HTTP 响应头 `CSP`（内容安全策略）能限制外域脚本偷跑。

<details>
<summary>自测：<code>a.js</code>（工具库）和 <code>b.js</code>（依赖 <code>a.js</code> 的主程序），应该用 <code>async</code> 还是 <code>defer</code>？</summary>
必须用 <code>defer</code>（或 ES Module）！<code>async</code> 不保证执行顺序，<code>b.js</code> 可能比 <code>a.js</code> 先跑导致报未定义错。
</details>

### 第 15 课 `【进阶精通】` 从输入 URL 到 DOM 树构建（浏览器渲染起点）

不展开 CSS 渲染管线细节（详见 ② CSS 现代布局精通 第 22 课），这里把 **HTML 这一段底层主链路** 打通，排错时瞬间通透：

```text
输入 URL
  → DNS 解析（域名 → IP）
  → TCP 握手 / TLS 加密建连
  → 发送 HTTP GET，收到 HTML 字节流
  → 解码 UTF-8 → 词法分词（Tokenize）→ 构建 DOM 树（文档对象模型）
  → 遇到 <link rel="stylesheet"> 下载并构建 CSSOM（见② CSS 课）
  → 遇到普通 <script> 暂停解析（defer/async 不暂停，见第 14 课）
  → 触发 DOMContentLoaded（DOM 就绪）→ 所有图/资源完触发 load
```

**为什么要懂这一条？** 理解了它你就明白：① `<meta charset="utf-8">` 为啥必须写在最前面；② 为啥大 `<script>` 要加 `defer` 或放 `</body>` 前；③ 为啥把 HTML 里写歪的标签忘闭合时，浏览器会尽力“容错修复”，却经常把相邻区块吞进去造成诡异错位！

<details>
<summary>自测：<code>DOMContentLoaded</code> 和 <code>load</code> 两个事件有什么区别？</summary>
<code>DOMContentLoaded</code> 在 HTML 解析成 DOM 树后立即触发（不等图片下完）；<code>load</code> 要等全部图片、样式表等外部资源都加载完成才触发。
</details>

## 阶段四：互动工具与纯 HTML5 通关实战（第 16–18 课）

### 第 16 课 `【核心必学】` 互动演练：HTML5 语义化与表单标签自检台

点击下方工具的 8 个高频网页场景（导航栏、按钮、文章配图、手机号/邮箱表单、数据表、折叠问答、外链安全、页面元信息），对照“常见 `<div>` 反例 → 正确语义正例 → 无障碍/SEO 收益 → 可复制标准代码”。

<!-- WIDGET:html5_semantic_lab -->

**练习任务**：逐一点完 8 个场景，挑 2 个你平时写代码最容易偷懒写成 `<div>` 或 `type="text"` 的地方，改写到自己的练习文件里。

### 第 17 课 `【求职考证】` 综合实战：零 CSS / 零 JS 写出高可读个人简历与技术文章页

验收 HTML5 真正学精通的标准非常简单：**彻底关掉所有 CSS 和 JS**，只打开裸 HTML 文件，你的页面依然像一份印刷排版良好的 Word 大纲——标题层次分明、导航能跳、图片有说明、表格清晰、问答能折叠、表单能填能校验、全程只用 `Tab` 和 `Enter` 都能顺畅走完！

自建 `resume.html` 必须通过以下 **8 条验收线**：
1. 具备完整 `<!doctype html>`、`lang="zh-CN"`、`charset="utf-8"`、`viewport`、独特 `<title>` 与 `description`。
2. 全页有且仅有 **1 个 `<h1>`**、**1 个 `<main>`**，包含 `<header>`、`<nav aria-label>`、`<section>`、`<article>`、`<footer>`。
3. 至少 1 张带 `alt` + `width/height` 的 `<figure>` 配图。
4. 至少 1 张用 `<caption>` + `<thead>`/`<tbody>` + `<th scope="col">` 的技能矩阵表。
5. 至少 1 个用 `<details><summary>` 实现的“常见问题”折叠区。
6. 至少 1 个含 `<label for>` + `type="email"` + `type="tel" inputmode="numeric"` + `required` 的联系表单。
7. 所有外链带 `rel="noopener noreferrer"`，所有路径为相对路径。
8. F12 → Lighthouse 跑一次 Accessibility 与 SEO（纯结构静态页即可轻松冲高分）。

### 第 18 课 `【求职考证】` 毕业衔接：前端地基三门课怎么无痛串联

你已经牢牢打好 **① HTML5 语义化地基**，接下来按清晰分工零重复往下推进：

1. **给骨架穿上现代排版与响应式皮肤** → 前往 **[② CSS 现代布局精通（24 课）](../css-modern-layout-course/CSS现代布局零基础到Flex_Grid响应式与动效精通教程.html)**（盒模型、选择器权重、Flexbox、Grid、Bento、`clamp()`、`@container`、60fps 动效与渲染管线）。
2. **给房子装上交互逻辑与数据通信** → 前往 **[③ JavaScript 核心编程（24 课）](../javascript-core-course/现代JavaScript核心编程_ES6_异步_DOM_事件循环教程.html)**（ES6+、作用域/闭包、`Event Loop`、`Promise/async-await`、`fetch`、XSS 安全 DOM 与防抖搜索实战）。
3. **再往上直通工程化框架与全栈** → [TypeScript + Vue 3](../typescript-vue3-course/TypeScript_Vue3_工程化求职教程.html) / [Node.js 全栈](../nodejs-fullstack-handbook/nodejs_fullstack_complete_handbook.html)。

<details>
<summary>自测：为什么 React / Vue / 小程序最终都要求你先懂原生 HTML5 语义化？</summary>
因为框架模板最终都会编译成浏览器的 DOM 节点；不懂语义、表单和无障碍，写出来的框架组件一样会出现 SEO 差、键盘不能用、手机弹错键盘的问题。
</details>

## 附录

### 附录 A HTML5 高频语义标签与表单属性速查表

| 场景 | 现代标准写法 |
| :--- | :--- |
| 文档标准骨架 | `<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">` |
| 主内容与导航 | `<header>` / `<nav aria-label>` / `<main>` / `<article>` / `<section>` / `<footer>` |
| 跳转 vs 动作 | 跳转用 `<a href="...">`，动作必用 `<button type="button">` |
| 媒体防抖与省流 | `<img alt="..." width="..." height="..." loading="lazy" decoding="async">` |
| 编号/验证码输入 | `<input type="text" inputmode="numeric" autocomplete="one-time-code">` |
| 折叠交互 | `<details><summary>标题</summary><p>内容</p></details>` |
| 外链安全 | `<a href="..." target="_blank" rel="noopener noreferrer">` |
| 无阻塞脚本 | `<script src="./app.js" defer></script>` |

### 附录 B 高频新手 HTML / 路径 / 表单报错急救

<details>
<summary>1. 图片在本机能显示，发给同事就变成裂图图标？</summary>
检查是否写成了绝对路径（如 <code>C:\Users\...\a.png</code>）或大小写不一致（Windows 不区分大小写，Linux 服务器严格区分！）。统一改成全小写英文短横线文件名 + 相对路径（如 <code>./img/logo.webp</code>）。
</details>

<details>
<summary>2. 点击表单里一个普通“取消/重置”按钮，页面居然直接刷新提交了？</summary>
<code>&lt;form&gt;</code> 内部的 <code>&lt;button&gt;</code> 默认就是 <code>type="submit"</code>！辅助按钮必须显式写 <code>type="button"</code>。
</details>

<details>
<summary>3. 后端接口死活收不到某个输入框的值？</summary>
90% 是忘了给这个 <code>&lt;input&gt;</code> 写 <code>name="..."</code> 属性（<code>id</code> 只给 <code>label</code> 和 CSS/JS 用，提交只认 <code>name</code>！）。
</details>

<details>
<summary>4. 为什么 <code>&lt;a&gt;</code> 链接里不小心套了另一个 <code>&lt;a&gt;</code> 或 <code>&lt;button&gt;</code>，结构全乱了？</summary>
HTML 规范严禁交互元素互相嵌套（浏览器会强行把里层标签踢出来，破坏 DOM 树结构）。
</details>

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招

1. **裸奔验收法**：写完页面先关掉 CSS 和 JS 看看结构——如果光看纯 HTML 就层次分明、能跳导航、表单好填、问答能展开，说明骨架打得极其扎实；反之框架套得再花也是豆腐渣。
2. **输入必绑 `label` + 必写 `name`**：少写 `for/id` 手机用户点不准，少写 `name` 后端收不到字段，辅助按钮忘写 `type="button"` 一点就误提交——这三条能省下新手 70% 的表单踩坑时间。
3. **相对路径 + 全小写无空格命名**：图片、页面、脚本文件名一律用小写字母、数字和短横线（`banner-home.webp`），路径全用 `./` 或 `../`——本机通、GitHub Pages 通、Linux 服务器也通。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序

常见翻车现场：满屏 `<div>` 无语义导致 SEO 和键盘操作全废；本地写 `C:\...` 盘符路径一部署全裂图；首屏主图误加 `loading="lazy"` 拖慢首屏；前端加了 `required` 就以为安全、后端零校验被人刷爆脏数据。

标准救火顺序：**① 按 `F12` Elements 检查浏览器实际修复后的 DOM 树（抓未闭合标签/非法嵌套）→ ② 切 Network 抓 `404` 路径与大小写错误 → ③ 跑 Lighthouse 看 Accessibility / SEO 扣分项 → ④ 把所有安全校验同步补回服务端**。

### 三、随身工具箱与老手组合口诀

工具箱 4 件：MDN Web Docs（查每个标签属性与例子）、VS Code + Emmet + Live Server（敲 `!` 出骨架、保存即预览）、Chrome DevTools Elements + Lighthouse（查 DOM 树与无障碍评分）、Can I Use（用 `<dialog>`/`popover` 前 1 秒看兼容）。

> **组合口诀**：骨架先语义，标题按层级；大图留宽高，首屏禁懒载；链接分相对，外链防反控；表单绑 label，校验靠后端；样式去② CSS，交互去③ JS。
