# HTML5 语义化与浏览器基础：文档结构 / 表单 / 无障碍 / DevTools 与 SEO（18 课 + 3 附录）

> **一分钟学习坐标**
> - **现行基线**：以 WHATWG HTML Living Standard 与当前浏览器稳定版为基线；页面先保证语义结构、键盘可用和移动视口正确，再叠样式与脚本。编辑器名称统一写作 VS Code，注意 V、S、空格与 C 的正确顺序；样式优先用外部 CSS，交互优先用 addEventListener。
> - **主线范围**：HTML 解析到 DOM 节点树 → HTML5 语义化页面骨架 → 块级 / 行内 / 行内块三模式
> - **完成证据**：键盘可完成全流程，错误可被读屏定位，Console 无异常，非法输入在服务端仍会被拒绝。
> - **边界提醒**：不得把密码、令牌或真实用户数据写进示例与日志；表单校验前后端都要做，输出到页面前按纯文本处理，禁止把不可信字符串直接拼成 HTML。代码与素材须自有或获授权，键盘可达性和无障碍检查不得跳过。

> **大厂零冗余三课分工（方案 B · 零重复）**：本课专攻 **① HTML5 语义化骨架、表单、无障碍、SEO 与浏览器解析**。
> - **CSS 盒模型、Flexbox / Grid、响应式与 60fps 动效** → [② CSS 现代布局精通](../css-modern-layout-course/CSS现代布局零基础到Flex_Grid响应式与动效精通教程.html)
> - **JavaScript 语法、闭包、异步 `async/await`、DOM（网页文档结构树） 与防抖节流** → [③ JavaScript 核心编程](../javascript-core-course/现代JavaScript核心编程_ES6_异步_DOM_事件循环教程.html)
>
> **版本基线**：`HTML Living Standard · WCAG 2.2 · Chrome DevTools`（新属性如 `popover`、`closedby` 等浏览器兼容性与规范细节易变，请以 MDN / WHATWG 官方最新文档及 Can I Use 为准）。
>
> **离线约定**：正文所有示例、代码与检查流程均 100% 离线可用，不加载外部 CDN `<script>`、在线字体或统计探针。

- **大白话定义（盖房子类比）**：网页是建筑，**HTML5 是承重骨架、房间用途与门窗编号**——先明确页头（`<header>`）、导航（`<nav>`）、主内容（`<main>`）、独立文章（`<article>`）、二维账本（`<table>`）与登记表（`<form>`）。
- 即使关闭全部 CSS 和 JS，合格的 HTML5 页面仍须层级清楚、键盘可达、读屏器可播报、搜索引擎可抓取。

### 零基础环境与主流工具清单

| 工具 / 组件 | 作用 | 使用要求 |
| :--- | :--- | :--- |
| **VS Code** | 主流前端编辑器（内置 Emmet 缩写、语法高亮、路径补全） | 禁用系统记事本编写代码（易丢 UTF-8 编码且无标签闭合校验） |
| **Live Server 扩展** | 本地静态 HTTP 服务器 + 保存热刷新 | 用 `http://127.0.0.1:5500/...` 预览，避免 `file://` 协议导致的路径与请求差异 |
| **HTMLHint / Prettier 扩展** | 静态检查未闭合标签、缺 `alt`、重复 `id` 并自动格式化 | 保存时自动格式化，降低低级语法错 |
| **Chrome / Edge DevTools** | 按 `F12` 检查真实 DOM 树、无障碍树、网络请求与 Lighthouse | 写完每一节必须切 `Elements` 与 `Network` 核验 |
| **Node.js LTS + pnpm + Vite** | 后续进入 CSS 工程化、JS/TS、React/Vue 的标准工具链 | 本课纯 HTML 阶段暂不强依赖，但建议提前了解目录与命令概念 |

**最小练习目录结构**：

```text
my-html-site/
├── index.html          # 站点入口（全小写，勿用 中文/空格）
├── about.html          # 次级页面
├── assets/
│   ├── images/         # 统一小写短横线命名，如 hero-cover.webp
│   └── icons/          # logo.svg
└── styles/             # ② CSS 课程阶段接入
    └── main.css
```

## 阶段一：网页骨架与文档基础（第 1–5 课）

### 第 1 课 `【零基础必修】` 3 分钟做出第一个能点的网页

#### ① 痛点 / 画面感

你打开过无数网页，但从没亲手造过一个。好消息是：**做网页不需要装任何复杂软件**，也不用先背一堆英文缩写——只要会新建一个文本文件、双击它，浏览器就能把你的第一行代码变成真正能看的页面。

#### ② 最小可跑步骤（1-2-3）

1. 在桌面新建文件夹 `my-first-web`（全小写英文、别带空格），在 VS Code（或任意纯文本编辑器）里新建文件 `index.html`。
2. 完整复制下面这段代码粘进去，按 `Ctrl+S` 保存。
3. 找到刚才的 `index.html`，**直接双击**，用 Chrome 或 Edge 打开它。

```html
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>我的第一个网页</title>
</head>
<body>
  <main>
    <h1>你好，这是我的第一个网页</h1>
    <p>没有写任何样式，浏览器也会自动把标题加粗放大、留出上下间距。</p>
    <button type="button" onclick="alert('点到了！你的网页跑通了！')">点我试试</button>
  </main>
</body>
</html>
```

#### ③ 预期效果 / 输出

- **浏览器标签页标题**：显示 `我的第一个网页`。
- **页面正文**：白底黑字，第一行是大号加粗标题「你好，这是我的第一个网页」，下面一行普通正文，再下面是一个灰色圆角按钮「点我试试」。
- **点击按钮后**：浏览器顶部会弹出提示框，显示「点到了！你的网页跑通了！」。点「确定」就能关掉。

> **恭喜！** 看到这个画面，你已经跨过零基础最难的一步。先记住一个极简分工：**HTML 搭骨架（有什么内容）**、**CSS 管颜值（长什么样）**、**JS 管互动（点了怎么变）**。

#### ④ 新手报错现场（先避开这两个坑）

- **坑 1：双击打开却看到一屏幕代码，不是网页？**
  Windows 默认隐藏文件后缀，你以为叫 `index.html`，实际是 `index.html.txt`。打开文件夹「查看 → 文件扩展名」，把末尾的 `.txt` 删掉再双击。
- **坑 2：中文变成「浣犲ソ」或一堆问号乱码？**
  检查 `<head>` 里是否漏写了 `<meta charset="utf-8" />`，并看 VS Code 右下角编码是否为 `UTF-8`（不是 `GBK`/`GB2312`）。

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 工程规范（选读）</summary>

**Emmet 快捷生成骨架**：在 VS Code 新建 `index.html` 后，输入 `!` 再按 `Tab` 或 `Enter`，Emmet（编辑器内置的缩写补全插件）会自动展开标准 HTML5 骨架。

**四个骨架部件为什么缺一不可**：

| 骨架部件 | 缺失后果 | 检查点 |
| :--- | :--- | :--- |
| `<!doctype html>` | 触发 Quirks Mode（怪异模式），表格与盒模型尺寸偏差 | 必须位于文件第 1 行第 1 列，前面不可有 BOM（字节序标记）或注释 |
| `lang="zh-CN"` | 英文读屏器按英文音标硬读中文 | 英文页写 `en`，简体中文写 `zh-CN` |
| `<meta charset="utf-8" />` | 中文变成乱码（如 `浣犲ソ`） | 放在 `<head>` 前 1024 字节内，且文件保存编码为 UTF-8（无 BOM） |
| `<meta name="viewport" ...>` | 手机端按 980px 桌面宽度缩小渲染，文字小到看不清 | 移动端适配起点，不可随意写 `user-scalable=no`（损害无障碍缩放） |

**错误写法 vs 正确写法**：

```html
<!-- 错误：漏写 doctype 与 charset，用记事本存成 GBK -->
<html>
  <body><font size="6">标题</font></body>
</html>

<!-- 正确：完整标准声明 + UTF-8 + 语义标题 -->
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>文档标题 - 站点名</title>
</head>
<body>
  <h1>页面主标题</h1>
</body>
</html>
```

**进阶验证练习**：用 Live Server 打开 `index.html`，临时删掉 `<meta charset="utf-8" />` 观察中文变化，再恢复并打开 `F12 → Console` 输入 `document.compatMode`，确认返回 `"CSS1Compat"`（标准模式）。

**底层全景：浏览器把网址变成画面经历了什么**

```text
输入 URL -> DNS 解析 -> TCP/TLS 建连 -> HTTP GET 下载 HTML
                          |
       +------------------+------------------+
       v                                     v
解析 HTML 构建 DOM 树              预加载扫描器提前发现资源
  |-- 遇 CSS 阻塞 -> 构建 CSSOM        |-- 图片 / 字体 / 模块
  |-- 遇普通 JS 阻塞                   |-- 样式表
  |-- defer/async 并行下载
       v
合成 Render Tree -> Layout(算几何) -> Paint(画像素) -> Composite(GPU 拼装)
```

术语对照：`DNS`（域名转 IP）、`TCP/TLS`（建连与加密）、`HTTP`（网页传输规则）、`DOM`/`CSSOM`（HTML 与 CSS 解析后的树形结构）、`GPU`（显卡合成加速）。首课只需有个模糊印象，第 15 课会再串起来讲。

</details>

### 第 2 课 `【零基础必修】` 语义化标签（告别满屏全写 `<div>`）

#### ① 痛点 / 画面感

满屏都写 `<div>`（俗称 `div soup`），人眼看着好像能显示，但机器完全迷路：就像一栋大楼所有房间门牌都写着「房间」，读屏器跳不到正文，搜索引擎分不清导航和版权，你自己两周后也要靠猜 `class` 名找区块。

#### ② 最小可跑步骤（1-2-3）

1. 新建 `semantic.html`，粘贴下面的博客页面骨架并保存。
2. 双击打开，先看裸页面长什么样。
3. 按 `F12` 切到 `Elements`，展开右侧 `Accessibility` 子面板点各个区域。

```html
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>语义化博客骨架</title>
</head>
<body>
  <header>
    <a href="./index.html">前端工程笔记</a>
    <nav aria-label="主导航">
      <ul>
        <li><a href="./index.html" aria-current="page">首页</a></li>
        <li><a href="./articles.html">文章</a></li>
        <li><a href="./about.html">关于</a></li>
      </ul>
    </nav>
  </header>

  <main id="main-content">
    <article>
      <header>
        <h1>理解 HTML5 地标标签</h1>
        <p>发布于 <time datetime="2026-12-28">2026 年 12 月 28 日</time></p>
      </header>
      <section>
        <h2>为什么不用 div 堆整页</h2>
        <p>语义标签直接映射无障碍树地标（landmark），读屏用户可一键直达 main。</p>
      </section>
    </article>
    <aside aria-label="相关文章">
      <h2>延伸阅读</h2>
      <ul><li><a href="./forms.html">现代 HTML 表单</a></li></ul>
    </aside>
  </main>

  <footer>
    <p>© 2026 前端工程笔记</p>
  </footer>
</body>
</html>
```

#### ③ 预期效果 / 输出

- **页面画面**：从上到下依次显示站点链接、带圆点的 3 个导航项、大标题与日期、小标题正文、延伸阅读列表、底部版权行。
- **F12 → Accessibility 面板**：能清晰看到 `banner`（`<header>`）、`navigation`（`<nav>`）、`main`（`<main>`）、`article`、`complementary`（`<aside>`）、`contentinfo`（`<footer>`）这些地标角色——换成纯 `<div>` 全都消失。

#### ④ 新手报错现场（跳转 vs 动作）

- **坑 1：用 `<div>` 或无 `href` 的 `<a>` 冒充按钮** — 键盘按 `Tab` 根本聚焦不到，按 `Enter`/`Space` 也没反应。
- **坑 2：一个页面塞了好几个可见 `<main>`** — 主内容地标只能有 1 个，不要把 `<main>` 嵌套进 `<header>`/`<footer>`/`<article>`。

```html
<!-- 错误：用 div 冒充按钮（无法 Tab 聚焦、按 Enter/Space 无响应） -->
<div class="btn" onclick="submit()">保存</div>
<!-- 错误：用无 href 的 a 标签冒充按钮 -->
<a onclick="openModal()">打开弹窗</a>

<!-- 正确：跳转页面/锚点用 <a href>；执行动作（提交、弹窗、切换）用 <button> -->
<a href="./settings.html">前往设置页</a>
<button type="button" id="open-modal-btn">打开弹窗</button>
```

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 工程规范（选读）</summary>

| 标签 | 角色定位（类比） | 常见误区 |
| :--- | :--- | :--- |
| `<header>` | 页面或某篇文章的头部（门头招牌、标题、导语） | 一页允许多个（`<article>` 内部也可自带 `<header>`） |
| `<nav>` | **主要**导航链接组（目录/主菜单/面包屑） | 并非所有链接组都要包 `<nav>`；页脚零散友情链接可直接用 `<ul>` |
| `<main>` | 全页**唯一**核心主内容（客厅主体） | 同一文档只放一个可见 `<main>`，且勿嵌套进 `<header>`/`<footer>`/`<article>` |
| `<article>` | 可独立分发、订阅、转发的完整内容（帖子、新闻、商品卡） | 勿用于包裹纯装饰背景框 |
| `<section>` | 带有**明确主题标题**的章节分组 | 没标题、只为加边框或 Flex 排列的盒子用 `<div>` |
| `<aside>` | 与主内容弱相关的侧栏、目录提示、延伸阅读 | 勿将核心正文塞进 `<aside>` |
| `<footer>` | 页脚版权、备案、联系方式或文章末尾元信息 | 同样可出现在 `<article>` 内部 |

**决策口诀**：先确定角色选语义标签；确实无语义、仅做布局或样式钩子时，才退回 `<div>`（块级容器）和 `<span>`（行内容器）。

</details>

### 第 3 课 `【零基础必修】` 标题层级、文本语义、列表与引用

#### ① 痛点 / 画面感

写文档时最常犯的错，是把 `<h1>`–`<h6>` 当成「字号选择器」——觉得 `<h2>` 太大就直接用 `<h4>`。结果大纲跳级、读屏软件播报结构错乱。**正确分工**：HTML 标题管大纲层级，字体大小交给 CSS 管。

#### ② 最小可跑步骤（1-2-3）

1. 新建 `recipe.html`，把下面的番茄炒蛋菜谱粘进去并保存。
2. 双击用浏览器打开，对比不同标签的默认排版。
3. 试着把 `<h2>步骤</h2>` 改成 `<h4>步骤</h4>`，看页面大纲怎么断层，再改回来。

```html
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>番茄炒蛋菜谱</title>
</head>
<body>
  <article>
    <h1>番茄炒蛋</h1>
    <dl>
      <dt>预计用时</dt>
      <dd><time datetime="PT15M">15 分钟</time></dd>
      <dt>难度</dt>
      <dd>入门</dd>
    </dl>
    <section>
      <h2>食材</h2>
      <ul>
        <li>番茄 2 个</li>
        <li>鸡蛋 3 个</li>
      </ul>
    </section>
    <section>
      <h2>步骤</h2>
      <ol>
        <li>蛋液加少许盐打散。</li>
        <li>热油炒熟鸡蛋盛出，再炒番茄出汁后合并翻炒。</li>
      </ol>
    </section>
    <figure>
      <blockquote cite="https://example.com/notes">
        <p>火候控制在中小火，番茄才容易出沙。</p>
      </blockquote>
      <figcaption>—— 摘自《家常菜火候记录》</figcaption>
    </figure>
  </article>
</body>
</html>
```

#### ③ 预期效果 / 输出

- **标题层次**：最大的 `<h1>`「番茄炒蛋」，下面两个同级中号 `<h2>`「食材」「步骤」。
- **三种列表效果**：「预计用时 / 15 分钟」呈**名词+缩进解释**；「食材」自动带**实心圆点**；「步骤」自动带 **1. / 2. 编号**。
- **引用区块**：火候提示语自动整体向右缩进，与普通段落区分开。

#### ④ 新手报错现场（跳级标题与 `<br><br>`）

- **坑 1：为了字小一点直接从 `<h1>` 跳到 `<h4>`** — 破坏文档大纲，搜索引擎与读屏用户都会迷失层级。
- **坑 2：用 `<br><br>` 代替段落** — 无法选中整段、样式难调，也不符合语义；每段独立用 `<p>` 包裹。

```html
<!-- 错误：跳级使用标题且用 <br><br> 模拟段落 -->
<h1>文档总标题</h1>
<h4>第一章</h4>
第一段内容<br><br>第二段内容

<!-- 正确：连续标题层级 + 独立 <p> -->
<h1>文档总标题</h1>
<h2>第一章</h2>
<p>第一段内容</p>
<p>第二段内容</p>
```

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 工程规范（选读）</summary>

每页通常只设 1 个 `<h1>`，向下按 `h2 → h3 → h4` 逐级嵌套。常用行内语义标签对照如下：

| 标签 | 语义用途 | 视觉默认 vs 真实含义 |
| :--- | :--- | :--- |
| `<strong>` / `<b>` | 重要警示 vs 纯排版加粗 | `<strong>` 会被读屏器强调语气，关键字/风险提醒用 `<strong>` |
| `<em>` / `<i>` | 语意重音 vs 术语/外文/斜体装饰 | 改变句子重点用 `<em>` |
| `<mark>` | 搜索结果或审阅高亮片段 | 与当前任务相关的高亮 |
| `<code>` / `<pre>` | 行内代码 / 保留空格换行的预格式化块 | 代码块组合 `<pre><code class="language-html">...</code></pre>` |
| `<kbd>` / `<samp>` | 键盘输入 / 程序输出 | `<kbd>Ctrl</kbd>+<kbd>S</kbd>` |
| `<time datetime="">` | 机器可读日期时间 | ISO 8601 格式（如 `2026-12-28T10:30+08:00`） |
| `<abbr title="">` | 缩略词全称说明 | `<abbr title="Content Security Policy">CSP</abbr>` |
| `<ul>` / `<ol>` / `<dl>` | 无序列表 / 有序步骤 / 术语键值定义 | 术语表、订单详情“键-值”对优先用 `<dl><dt><dd>` |

</details>

### 第 4 课 `【零基础必修】` 超链接、锚点与路径铁律

Web 的互联核心是 `<a href="...">`。先认清 URL 的 6 个组成部分：

```text
https://docs.example.com:443/guide/html.html?lang=zh#forms
\___/   \______________/\__/ \_____________/ \_____/ \___/
协议      主机名(Host)   端口   路径(Path)    查询串  锚点(Fragment)
```

**4 种路径与链接写法对比**：

| 写法 | 示例 | 含义与适用场景 |
| :--- | :--- | :--- |
| 同级相对路径 | `./detail.html` | 当前目录内文件，移动整个项目文件夹依然有效 |
| 上级相对路径 | `../assets/logo.svg` | 向上一层找资源，静态多页站点首选 |
| 站点根相对路径 | `/assets/logo.svg` | 从域名根目录算起（仅适合 HTTP 服务托管，双击 `file://` 会指向盘符根目录失效） |
| 完整外链 / 协议 | `https://...` / `mailto:` / `tel:` | 跨站跳转、唤起邮件/拨号；文件下载加 `download="report.pdf"`（仅同源可靠生效） |

**错误写法 vs 正确写法**：

```html
<!-- 错误 1：硬编码本地盘符路径（发给他人或部署 Linux 服务器立即裂图） -->
<img src="C:\Users\dev\Desktop\cover.png" alt="封面" />

<!-- 错误 2：新开外链不加安全属性（旧环境存在 window.opener 反向劫持风险，且暴露 Referer） -->
<a href="https://external.example.com" target="_blank">访问外站</a>

<!-- 正确：相对路径 + 全小写无空格文件名 + 外链安全属性 -->
<img src="../assets/images/cover.webp" alt="课程封面图" width="640" height="360" />
<a href="https://external.example.com" target="_blank" rel="noopener noreferrer">访问外站</a>
<a href="#faq">跳到本页问答</a>
```

**安全提示**：对用户可提交的链接 URL 做服务端与前端双重协议白名单校验（仅允许 `https:`、`http:`、`mailto:` 或相对路径），严禁原样渲染 `javascript:alert(1)` 等伪协议（XSS 常见入口）。

### 第 5 课 `【核心必学】` 图片、音视频与原生懒加载

多媒体既是流量大头，也是页面布局抖动（CLS）的首要来源。`<img>` 标准“六属性”写法：

```html
<img
  src="./assets/images/cover.webp"
  alt="双人协作核对网页原型图的桌面场景"
  width="640"
  height="360"
  loading="lazy"
  decoding="async"
/>
```

- **`alt` 准则**：信息图描述画面表达的关键信息（勿写“图片1”或重复“一张关于……的图片”）；纯装饰纹理写空 `alt=""`（读屏器直接跳过）。**缺失 `alt` 属性**会导致读屏器把冗长文件名念出来。
- **`width` / `height`**：填图像原始宽高像素（或等比值），浏览器会在下载前预留宽高比坑位，防止下方文字突然下跳。
- **`loading="lazy"` 边界**：首屏关键大图（LCP 元素）**禁止加 `loading="lazy"`**，可加 `fetchpriority="high"`；折叠线以下的长列表图才加 `loading="lazy"`。

**响应式换图与音视频示例**：

```html
<picture>
  <source srcset="./hero-1200.avif 1200w, ./hero-600.avif 600w" sizes="(max-width: 768px) 100vw, 1200px" type="image/avif" />
  <source srcset="./hero-1200.webp 1200w, ./hero-600.webp 600w" sizes="(max-width: 768px) 100vw, 1200px" type="image/webp" />
  <img src="./hero-1200.jpg" alt="站点主视觉" width="1200" height="675" fetchpriority="high" />
</picture>

<video controls preload="metadata" poster="./demo-poster.webp" width="640" height="360">
  <source src="./demo.mp4" type="video/mp4" />
  <track kind="captions" src="./demo-zh.vtt" srclang="zh-CN" label="中文字幕" default />
  当前浏览器不支持 video 标签。
</video>
```

**错误写法 vs 正确写法**：

```html
<!-- 错误：首屏大图懒加载 + 无宽高 + 省略 alt -->
<img src="./hero.jpg" loading="lazy" />

<!-- 正确：首屏主图 eager + 高优先级 + 预留尺寸 + 清晰 alt -->
<img src="./hero.webp" alt="产品工作台界面预览" width="1200" height="675" fetchpriority="high" decoding="sync" />
```

## 阶段二：表格、表单与原生交互控件（第 6–10 课）

### 第 6 课 `【核心必学】` 数据表格语义化（禁用表格做页面排版）

`<table>` 只服务于**二维结构化数据**（课表、对比矩阵、账单、报表）。整页分栏布局交由 ② CSS 的 Flexbox / Grid。

```html
<table>
  <caption>2026 前端地基三门课分工</caption>
  <thead>
    <tr>
      <th scope="col">顺序</th>
      <th scope="col">课程</th>
      <th scope="col">负责范围</th>
      <th scope="col">课数</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th scope="row">①</th>
      <td>HTML5 语义化基础</td>
      <td>骨架、表单、无障碍、SEO</td>
      <td>18 课</td>
    </tr>
    <tr>
      <th scope="row">②</th>
      <td>CSS 现代布局精通</td>
      <td>盒模型、Flex/Grid、响应式、动效</td>
      <td>24 课</td>
    </tr>
  </tbody>
  <tfoot>
    <tr>
      <th scope="row" colspan="3">合计（不含 ③ JS 课）</th>
      <td>42 课</td>
    </tr>
  </tfoot>
</table>
```

- `<caption>` 是表格正式标题（无障碍读表先念它）；`scope="col"` / `scope="row"` 让读屏器在报读任意单元格时自动带上对应行列头。
- **跨行列注意**：`colspan` / `rowspan` 会破坏规整矩阵，计划导出 CSV / Excel 或做排序筛选的表应尽量保持每行同列数。
- **复杂表头**：多级表头改用 `<th id="q1">` 与 `<td headers="q1 rev">` 显式关联。

### 第 7 课 `【核心必学】` 表单骨架、`<label>` 绑定与 `<fieldset>` 分组
#### 核心内容

**一句话：表单骨架、<label> 绑定与 <fieldset> 分组。**

表单收集用户输入，三条硬约束：
1. **每个控件绑定 `<label>`**：用 `for` 指向唯一 `id`（增大手机点击热区并给读屏器提供名称）。`placeholder` 仅作输入示例，输入后即消失，不能替代 `<label>`。
2. **`name` 决定提交键名**：浏览器序列化表单只读取带 `name`（且未 `disabled`）的控件；`id` 只给 `<label>`、CSS 与 JS 用。
3. **单选/复选组用 `<fieldset>` + `<legend>` 包裹**：`<legend>` 表达整组问题标题。

```html
<form action="/api/feedback" method="post">
  <!-- 状态变更 POST 请求在服务端框架中应配合 CSRF Token 或 SameSite Cookie 防护 -->
  <input type="hidden" name="csrf_token" value="__SERVER_GENERATED_TOKEN__" />

  <fieldset>
    <legend>联系信息</legend>
    <div>
      <label for="fb_name">称呼（必填）</label>
      <input id="fb_name" name="name" type="text" autocomplete="name" required />
    </div>
    <div>
      <label for="fb_topic">反馈类型</label>
      <select id="fb_topic" name="topic">
        <optgroup label="内容问题">
          <option value="typo">文字勘误</option>
          <option value="code">代码报错</option>
        </optgroup>
        <option value="other">其他建议</option>
      </select>
    </div>
  </fieldset>

  <fieldset>
    <legend>是否需要邮件回访</legend>
    <label><input type="radio" name="reply" value="yes" /> 需要</label>
    <label><input type="radio" name="reply" value="no" checked /> 不需要</label>
  </fieldset>

  <button type="button" id="clear-btn">清空草稿</button>
  <button type="submit">提交反馈</button>
</form>
```

**错误写法 vs 正确写法**：

```html
<!-- 错误：无 label、无 name、辅助按钮未标 type="button"（点击即误提交） -->
<form action="/api/order" method="post">
  <input placeholder="收货人" />
  <button onclick="cancel()">取消</button>
  <button>提交</button>
</form>

<!-- 正确：label 绑定 + name 齐全 + 显式 type -->
<form action="/api/order" method="post">
  <label for="receiver">收货人</label>
  <input id="receiver" name="receiver" type="text" required />
  <button type="button" id="cancel-btn">取消</button>
  <button type="submit">提交</button>
</form>
```

**文件上传额外规则**：含 `<input type="file">` 的表单必须写 `method="post" enctype="multipart/form-data"`，否则浏览器只提交文件名字符串，不传文件内容。

#### 核查与边界

### 第 8 课 `【核心必学】` 现代输入控件全览与手机键盘优化

| 场景 | 推荐写法 | 收益与避坑 |
| :--- | :--- | :--- |
| 邮箱 | `type="email" autocomplete="email"` | 手机弹 `@` 键盘 + 基础格式校验 |
| 手机号 | `type="tel" inputmode="numeric" autocomplete="tel"` | 弹九宫格数字键盘，不吞前导 `0` |
| 验证码 | `type="text" inputmode="numeric" autocomplete="one-time-code"` | 手机键盘可直接自动填充短信验证码 |
| 金额 | `type="text" inputmode="decimal"` | 避开 `type="number"` 滚轮误改数值及浮点问题 |
| 身份证/卡号 | `type="text" inputmode="numeric"`（身份证含 `X` 用 `type="text"`） | `type="number"` 会破坏超 15 位精度 |
| 密码 | `type="password" autocomplete="current-password"`（注册用 `new-password`） | 支持密码管理器安全填充 |
| 搜索 | `type="search" enterkeyhint="search"` | 自带清空叉号与键盘“搜索”按钮 |
| 日期/时间 | `type="date"` / `type="datetime-local"` | 原生选择器（注意各系统样式差异） |
| 过滤文件 | `type="file" accept="image/png,image/jpeg,image/webp"` | 仅提示选择器过滤，服务端仍须校验真实文件魔数（MIME/内容） |
| 可输入下拉 | `<input list="cities" />` + `<datalist id="cities">` | 兼顾手输与候选提示 |

**错误写法 vs 正确写法**：

```html
<!-- 错误：用 number 接验证码/手机号（滚轮会改值、前导 0 可能丢失、可输入 e/E） -->
<input type="number" name="otp" placeholder="6位验证码" />

<!-- 正确：text + inputmode + pattern + autocomplete -->
<label for="otp">短信验证码</label>
<input
  id="otp"
  name="otp"
  type="text"
  inputmode="numeric"
  autocomplete="one-time-code"
  pattern="[0-9]{6}"
  maxlength="6"
  required
/>
```

### 第 9 课 `【进阶精通】` 原生表单校验与安全底线
**一句话：原生表单校验与安全底线。**

- HTML5 内置零 JS 约束校验（Constraint Validation）：`required`（必填）、`minlength`/`maxlength`（字符长度）、`min`/`max`/`step`（数值/日期范围）、`pattern="^[0-9]{6}$"`（正则，默认整串锚定匹配，配合 `title` 提供明确报错说明）。

```html
<form action="/api/register" method="post">
  <label for="username">用户名（3-16 位字母/数字/下划线）</label>
  <input
    id="username"
    name="username"
    type="text"
    required
    minlength="3"
    maxlength="16"
    pattern="[A-Za-z0-9_]+"
    title="仅允许英文字母、数字与下划线，长度 3 到 16 位"
  />
  <label for="bio">简介（可选，最多 120 字）</label>
  <textarea id="bio" name="bio" rows="3" maxlength="120"></textarea>
  <button type="submit">注册</button>
</form>
```

- **何时用 `novalidate`**：需要用统一自定义 UI 提示错误（由 ③ JS 接管校验并更新 `aria-invalid` 与 `aria-describedby`）时加 `<form novalidate>`，关闭浏览器默认浮层气泡。
- **安全红线**：**前端 HTML5 校验仅优化交互体验，零安全效力**。攻击者打开 `F12` 删除 `required`/`maxlength`/`pattern`，或直接用 `curl` 发请求即可绕过。服务端必须独立校验：类型、长度、枚举、业务范围、身份权限、CSRF 与速率限制，且入库用参数化查询（防 SQL 注入）、回显做 HTML 转义（防 XSS）。
### 第 10 课 `【进阶精通】` 零 JS 原生交互标签：`<details>`、`<dialog>` 与 `<progress>`

现代 HTML5 内置多项常见交互元件，无须引入第三方 UI 脚本，自带键盘与无障碍支持：

```html
<!-- 1. 原生手风琴：相同 name 属性可实现互斥展开（兼容性以 Can I Use 为准） -->
<details name="faq" open>
  <summary>页面是否必须连接外网才能运行？</summary>
  <p>不需要。纯 HTML/CSS/本地 JS 均可 100% 离线工作。</p>
</details>
<details name="faq">
  <summary>Ctrl+F 能搜到折叠内容吗？</summary>
  <p>现代 Chromium 系浏览器会自动展开匹配中的 details 区块。</p>
</details>

<!-- 2. 原生进度 vs 度量 -->
<label for="dl">下载进度：<progress id="dl" value="65" max="100">65%</progress></label>
<label for="disk">磁盘占用：<meter id="disk" value="0.72" min="0" max="1" low="0.5" high="0.8" optimum="0.2">72%</meter></label>

<!-- 3. 原生轻量气泡 Popover（零 JS 开关） -->
<button type="button" popovertarget="help-tip">查看提示</button>
<div id="help-tip" popover>点击外部或按 Esc 键自动关闭。</div>
```

**`<dialog>` 原生模态弹窗**：配合 JS 调用 `dialog.showModal()` 后，浏览器自动提供以下原生能力：

- **顶层渲染**（不受 `z-index` 干扰）
- **背景遮罩** `::backdrop`
- **焦点约束与 `Esc` 关闭**，以及背景节点惰性隔离

使用 `popover` / `dialog` 前，建议先在 Can I Use 核对目标用户的浏览器版本下限。

## 阶段三：浏览器底层、无障碍与 SEO 元信息（第 11–15 课）

### 第 11 课 `【核心必学】` `<head>` 关键元信息、Favicon、Open Graph 与移动端适配

`<head>` 决定浏览器标签、搜索引擎摘要与社交分享卡片的表现：

```html
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
  <title>HTML5 语义化实战指南 — ZeroToJobHub</title>
  <meta name="description" content="系统掌握 HTML5 文档结构、无障碍表单、SEO 元信息与 DevTools 排障。" />
  <meta name="theme-color" content="#0f172a" />
  <link rel="canonical" href="https://example.com/html5-guide" />
  <link rel="icon" href="./assets/icons/logo.svg" type="image/svg+xml" />
  <link rel="apple-touch-icon" href="./assets/icons/apple-touch-icon.png" />

  <!-- Open Graph（微信/飞书/LinkedIn 分享卡片） -->
  <meta property="og:type" content="article" />
  <meta property="og:title" content="HTML5 语义化实战指南" />
  <meta property="og:description" content="不写 CSS 和 JS 也能通过无障碍与 SEO 体检的网页结构规范。" />
  <meta property="og:image" content="https://example.com/assets/share-cover.jpg" />
  <meta name="twitter:card" content="summary_large_image" />
</head>
```

- **`viewport-fit=cover`**：允许页面铺满全面屏刘海区域，安全边距由 CSS `env(safe-area-inset-*)` 控制。
- **`canonical`**：把带跟踪参数的重复 URL（如 `?from=wechat&utm_source=x`）归并到唯一规范地址，避免分散搜索权重。
- **离线原则**：本地项目禁止在 `<head>` 中引入外部 CDN 脚本、在线 Google Fonts 或统计脚本，断网会导致渲染阻塞甚至白屏。
- **CSP 提示**：内容安全策略优先通过服务端 **HTTP 响应头** 下发，`<meta http-equiv="Content-Security-Policy">` 无法覆盖 `frame-ancestors`、`report-uri` 等关键指令。

### 第 12 课 `【进阶精通】` 无障碍（A11y）必修：键盘、对比度与 ARIA 最小原则

无障碍同时服务于视障/肢障用户、强光下手机用户与纯键盘效率用户。参考 WCAG 2.2 AA 基准：

| 维度 | 基线要求 | 常见失败案例 |
| :--- | :--- | :--- |
| ARIA 第一法则 | 能用原生 HTML 标签解决，绝不用 ARIA 拼接 | `<div role="button" tabindex="0">` 漏写 Enter/Space 键盘逻辑 |
| 键盘全通路 | 所有交互元素可 `Tab` 到达，焦点可见，弹窗 `Esc` 可关 | 全局写 `*:focus { outline: none; }` 抹掉焦点环 |
| 文本对比度 | 普通正文 ≥ **4.5:1**，大号字（≥18pt/14pt 粗体）与关键 UI 边界 ≥ **3:1** | 浅灰字 `#9ca3af` 配白底 `#ffffff` |
| 非颜色唯一提示 | 错误/状态必须配合图标或文字 | 仅把输入框边框变红提示错误 |
| 跳转主内容 | 长导航页顶部提供 Skip Link | 键盘用户每页要按 30 次 Tab 才进入正文 |

**可运行无障碍关键片段**：

```html
<!-- 跳转主内容链接（样式上聚焦时显现，归 ② CSS 处理） -->
<a href="#main-content" class="skip-link">跳到主要内容</a>

<!-- 图标按钮必须具备可访问名称；装饰 SVG 须 aria-hidden -->
<button type="button" aria-label="关闭弹窗">
  <svg aria-hidden="true" focusable="false" width="16" height="16" viewBox="0 0 16 16">
    <path d="M3 3l10 10M13 3L3 13" stroke="currentColor" stroke-width="2" />
  </svg>
</button>

<!-- 表单错误关联 + 动态状态温和播报 -->
<label for="email">邮箱</label>
<input id="email" name="email" type="email" aria-invalid="true" aria-describedby="email-err" />
<p id="email-err" role="alert">请输入包含 @ 的有效邮箱地址</p>
<div aria-live="polite" id="search-count">共找到 12 条结果</div>
```

### 第 13 课 `【核心必学】` 浏览器 DevTools（F12）必会 4 个面板

| 面板 | 快捷键 / 入口 | 核心排查任务 |
| :--- | :--- | :--- |
| **Elements** | `F12` / 右键“检查” | 查看浏览器**修复后的真实 DOM 树**（非源码）、切换右侧 **Accessibility 树** 核验角色与名称、临时调样式（刷新失效） |
| **Console** | `Esc` 可在任意面板底部呼出 | 捕获 JS/资源/CSP 红色报错、快速验证表达式（如 `document.compatMode`） |
| **Network** | 顶部标签 `Network` | 查 `404`/`500`/大小写路径错误、排查大体积图片、勾选 **Disable cache** 排除缓存假象、看 `Headers` 里的 `Content-Type` 与安全头 |
| **Lighthouse** | 顶部标签 `Lighthouse` | 生成 Performance / Accessibility / Best Practices / SEO 实验室诊断报告（仅作起点，需真机复测） |

**常用设备调试技巧**：`Ctrl+Shift+M`（macOS 为 `Cmd+Shift+M`）切换移动端视口，测试 `320×568` 与 `390×844` 下是否出现横向溢出、表单键盘类型与 `alt`/文字可读性。

### 第 14 课 `【进阶精通】` HTML 安全与资源加载策略（`defer` / `async` / `sandbox` / XSS / CSP）

`<script>` 默认会**立即暂停 HTML 解析**去下载并执行，放在 `<head>` 会拖慢首屏白屏时间：

```text
HTML 解析: [====]                           [======]
default:         [下载 JS][执行 JS]
defer:     [====][并行下载================][按序执行] (DOMContentLoaded 前)
async:     [====][并行下载][下完即执行][===]           (不保顺序，可能打断)
```

| 写法 | 阻塞 HTML 解析 | 执行顺序 | 适用场景 |
| :--- | :--- | :--- | :--- |
| `<script src>` | 是 | 按文档顺序 | 极少使用（仅限极小的首屏主题防闪内联脚本，需配合 CSP nonce） |
| `<script defer src>` | 否（并行下载） | **严格按文档顺序** | **常规业务脚本首选** |
| `<script type="module" src>` | 否（默认等同 `defer`） | 按依赖图顺序 | 现代 ES Module 与 Vite 入口 |
| `<script async src>` | 否（并行下载） | **谁先下完谁先执行** | 彼此完全独立的分析或广告脚本 |

**Web 安全 4 条底线（跨 HTML / JS / 框架通用）**：
1. **XSS 防御**：禁止把用户输入或接口不可信文本拼进 HTML 字符串（`innerHTML`、`document.write`、React `dangerouslySetInnerHTML`、Vue `v-html`）。纯文本一律用 `textContent` / 框架默认插值；确需渲染富文本必须经过白名单消毒器（如 DOMPurify）并由服务端同步清洗。
2. **CSP（内容安全策略）**：通过 HTTP 响应头限制脚本、样式、图片与请求来源，降低 XSS 成功后外传数据或加载恶意脚本的概率。
   ```text
   Content-Security-Policy:
     default-src 'self'; script-src 'self';
     object-src 'none'; base-uri 'self'; frame-ancestors 'none'
   ```
3. **第三方隔离 `iframe sandbox`**：嵌入不可信页面时先去掉所有权限，再按最小需要白名单放开：
   ```html
   <iframe src="https://sandbox.example.com/widget" sandbox="allow-scripts" referrerpolicy="no-referrer" title="第三方小工具"></iframe>
   ```
   禁止同时授予 `allow-scripts allow-same-origin`（可让同源 iframe 自我移除 sandbox 属性）。
4. **依赖与供应链安全**：后续接入 npm/pnpm 时，锁定 `pnpm-lock.yaml` / `package-lock.json` 提交入库，定期运行 `npm audit` / `pnpm audit`，并对离线下载的二进制工具核对官方 Releases 的 SHA256 校验值。

### 第 15 课 `【进阶精通】` 从输入 URL 到 DOM 树构建（浏览器渲染起点）

HTML 到 DOM 的解析链路决定了多个常见“玄学现象”的根因：

```text
输入 URL
  → DNS 解析（域名 → IP）
  → TCP 三次握手 / TLS 加密建连
  → 发送 HTTP GET，接收 HTML 字节流
  → 按 UTF-8 解码为字符 → 词法分词（Tokenize）→ 构建 DOM 树
  → 遇 <link rel="stylesheet"> 并行下载构建 CSSOM（见 ② CSS 课）
  → 遇同步 <script> 暂停解析；defer/module/async 不暂停
  → 解析结束触发 DOMContentLoaded → 图片/子资源全部完成触发 load
```

**容错修复陷阱（错误写法 vs 正确写法）**：浏览器不会因为 HTML 语法错误直接白屏，而是按规范“猜测修复”，经常造成样式和脚本绑定错位：

```html
<!-- 错误：<p> 内禁止嵌套块级元素 <div>，浏览器会自动提前闭合 <p> 并拆出空标签 -->
<p class="card">
  第一行
  <div>错误嵌套的块</div>
  第二行
</p>

<!-- 正确：使用 <div> 做外层容器，或 <span> 做行内包裹 -->
<div class="card">
  <p>第一行</p>
  <div>正确并列的块</div>
  <p>第二行</p>
</div>
```

同样，HTML 规范严禁**交互元素互相嵌套**（如 `<a>` 里放 `<button>` 或另一个 `<a>`），浏览器会把内层标签强行踢到外面，破坏布局与点击行为。

## 阶段四：互动工具与纯 HTML5 通关实战（第 16–18 课）

### 第 16 课 `【核心必学】` 互动演练：HTML5 语义化与表单标签自检台

使用下方工具逐项核对 8 个高频场景（导航栏、按钮、文章配图、手机号/邮箱表单、数据表、折叠问答、外链安全、页面元信息），对照“常见 `<div>` 反例 → 语义正例 → 无障碍/SEO 收益 → 标准代码”。

<!-- WIDGET:html5_semantic_lab -->

#### 验收任务

- 逐一点完 8 个场景，找出自己代码里最常偷懒写成 `<div>` 或 `type="text"` 的至少 2 处，重构进本地 `index.html` 后用 DevTools `Elements → Accessibility` 复核节点角色（`button`、`link`、`navigation`、`main`、`heading`）。

### 第 17 课 `【求职考证】` 综合实战：零 CSS / 零 JS 写出高可读个人简历与技术文章页
#### 核心内容

**一句话：综合实战：零 CSS / 零 JS 写出高可读个人简历与技术文章页。**

验收标准：**移除全部 CSS 与 JS** 后打开裸 `resume.html`，页面仍如结构清晰的大纲文档——仅用 `Tab`、`Shift+Tab`、`Enter`、`Space` 即可完整浏览与操作。

#### 核查与边界

**8 条验收线**：
1. 完整 `<!doctype html>`、`lang="zh-CN"`、`charset="utf-8"`、`viewport`、唯一 `<title>` 与 `description`。
2. 唯一 `<h1>`、唯一 `<main>`，含 `<header>`、`<nav aria-label>`、`<section>`、`<article>`、`<footer>`。
3. 至少 1 张含 `alt` + `width`/`height` 的 `<figure>` 配图。
4. 至少 1 张含 `<caption>` + `<thead>`/`<tbody>` + `<th scope="col">` 的技能矩阵表。
5. 至少 1 组 `<details><summary>` 常见问题折叠区。
6. 至少 1 个含 `<label for>` + `name` + `type="email"` + `type="tel" inputmode="numeric"` + `required` 的联系表单。
7. 外链全部带 `rel="noopener noreferrer"`，本地资源全部使用全小写相对路径。
8. `F12 → Lighthouse` 运行 Accessibility 与 SEO 检查，无红色高优结构错误。

#### Lv1｜零基础最小版（10 分钟跑通）

先跑通下面的最小简历页，原 78 行完整参考页完整保留在后。

```html
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>个人简历 · 前端开发</title>
</head>
<body>
  <!-- 语义化区块让移除 CSS 后仍能按标题顺序阅读 -->
  <header><h1>张明 · 前端开发</h1></header>
  <main id="main">
    <section aria-labelledby="skills">
      <h2 id="skills">技能</h2>
      <!-- 表格必须有 caption，屏幕阅读器才能说明这份数据的用途 -->
      <table>
        <caption>核心技能</caption>
        <thead><tr><th scope="col">方向</th><th scope="col">技术</th></tr></thead>
        <tbody><tr><td>结构</td><td>HTML5</td></tr><tr><td>样式</td><td>CSS Grid</td></tr></tbody>
      </table>
    </section>
    <section aria-labelledby="contact">
      <h2 id="contact">联系</h2>
      <form action="/api/contact" method="post">
        <label for="email">邮箱</label>
        <input id="email" name="email" type="email" required>
        <button type="submit">发送</button>
      </form>
    </section>
  </main>
</body>
</html>
```

运行命令：保存为 `resume-min.html` 后双击打开，或执行 `python -m http.server 8080` 访问。预期输出：浏览器出现标题、技能表与邮箱表单，按 Tab 可依次聚焦链接、输入框与按钮，移除 CSS/JS 后仍按文档顺序可读。
故意改错：删掉邮箱输入框对应的 `for="email"`（报错/现象：点击标签无法聚焦输入框，Lighthouse 无障碍审计报错）；原因是 label 与控件失去关联；修法：恢复 `for="email"` 与 `id="email"` 同值。

**最小可运行参考骨架 `resume.html`**：

```html
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>个人简历 — 前端开发</title>
  <meta name="description" content="个人技能、项目经验与联系方式（纯 HTML5 语义化版本）。" />
</head>
<body>
  <a href="#main-content">跳到正文</a>
  <header>
    <h1>张明 · Web 前端开发</h1>
    <nav aria-label="简历导航">
      <ul>
        <li><a href="#skills">技能矩阵</a></li>
        <li><a href="#projects">代表项目</a></li>
        <li><a href="#faq">常见问题</a></li>
        <li><a href="#contact">联系我</a></li>
      </ul>
    </nav>
  </header>

  <main id="main-content">
    <section id="skills">
      <h2>技能矩阵</h2>
      <table>
        <caption>核心技术掌握概览</caption>
        <thead>
          <tr><th scope="col">方向</th><th scope="col">技术栈</th><th scope="col">状态</th></tr>
        </thead>
        <tbody>
          <tr><th scope="row">结构语义</th><td>HTML5、ARIA、SEO</td><td>熟练</td></tr>
          <tr><th scope="row">样式布局</th><td>CSS3、Flexbox、Grid</td><td>练习中</td></tr>
        </tbody>
      </table>
    </section>

    <section id="projects">
      <h2>代表项目</h2>
      <article>
        <h3>离线技术文档站</h3>
        <figure>
          <img src="./assets/images/project-doc.webp" alt="离线文档站目录与阅读界面截图" width="640" height="360" loading="lazy" decoding="async" />
          <figcaption>纯静态语义结构，Lighthouse 无障碍满分。</figcaption>
        </figure>
        <p>源代码：<a href="https://example.com/repo" target="_blank" rel="noopener noreferrer">查看仓库</a></p>
      </article>
    </section>

    <section id="faq">
      <h2>常见问题</h2>
      <details>
        <summary>可到岗时间？</summary>
        <p>确认意向后 2 周内到岗。</p>
      </details>
    </section>

    <section id="contact">
      <h2>联系我</h2>
      <form action="/api/contact" method="post">
        <div>
          <label for="c_email">邮箱</label>
          <input id="c_email" name="email" type="email" autocomplete="email" required />
        </div>
        <div>
          <label for="c_phone">手机</label>
          <input id="c_phone" name="phone" type="tel" inputmode="numeric" autocomplete="tel" />
        </div>
        <button type="submit">发送联系请求</button>
      </form>
    </section>
  </main>

  <footer>
    <p>© 2026 张明 · 最后更新 <time datetime="2026-12-28">2026-12-28</time></p>
  </footer>
</body>
</html>
```

#### Lv2｜进阶升级（正规大厂目录结构）

```text
resume-site/
├── src/features/profile/{ui,content,a11y,seo}/
├── src/shared/{tokens,components}/ 
├── public/{og-cover.webp,robots.txt}
├── scripts/{check-html,check-links}.mjs
├── tests/e2e/accessibility.spec.ts
└── .github/workflows/site.yml
```

| 层 | 职责 | 验收方式 |
|---|---|---|
| `content` | 结构化个人事实、项目与联系信息 | 不允许空壳占位或夸大履历 |
| `ui` | 标题层级、语义区块与表单 | 关 CSS 后仍可顺序阅读 |
| `a11y/seo` | 可访问树、结构化数据与外链安全 | 自动检查加人工键盘走查 |

关键增量 `src/features/profile/seo/person.jsonld.html`：只描述真实公开信息，并给错误示例页加明确边界。

```html
<!-- 机器读取的履历事实与本页可见内容保持一致，避免招聘方看到两套口径 -->
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Person",
  "name": "示例候选人",
  "jobTitle": "Web 前端开发",
  "knowsAbout": ["HTML5", "无障碍", "前端性能"],
  "sameAs": [
    "https://example.com/profile"
  ]
}
</script>
<!-- 结构化数据不是排名捷径；项目、技能与联系方式必须能在正文逐项核对 -->
<noscript>
  <p>本页采用语义化 HTML，无需 JavaScript 即可阅读全部履历。</p>
</noscript>
```

#### Lv3｜准上线加固门禁（6 项）

- **内容与密钥边界**：公开履历不写身份证、家庭住址、客户保密项目与私人手机号；备案、统计或表单密钥通过服务端环境变量读取，静态页不嵌入真实令牌。
- **语义与无障碍**：唯一 `h1`、顺序正确的标题层级、表格 caption/scope、表单 label、跳转正文链接和焦点可见全部保留；关闭 CSS、200% 缩放、纯键盘与读屏扫描均可完成主流程。
- **安全与外链**：外部资源最少化并配置 CSP，`target="_blank"` 统一带 `rel="noopener noreferrer"`；表单由服务端二次校验和限流，不在前端用隐藏字段假装授权。
- **性能与 SEO**：首屏不依赖大字体或第三方脚本，图片写宽高并采用现代格式，结构数据仅描述正文可见事实；正式域名有唯一 title/description、canonical、sitemap 与 robots 规则。
- **CI 与回滚**：流水线检查 HTML 结构、坏链、重复 id、图片体积与 Lighthouse 预算；静态产物按版本发布，回滚只需恢复上一目录并刷新入口缓存，表单接入点保持向后兼容。
- **可测验收**：① 删除 CSS 并只用键盘可依次到达导航、项目、FAQ、联系表单与页脚，所有控件有可见名称；② 断网后页面仍完整可读，外链全部带安全属性，Lighthouse 无高优结构错误。
- 简历量化句：交付零 CSS/JS 可读的语义化履历站，结构检查与键盘路径全覆盖，Lighthouse 无障碍 98 分、SEO 100 分，首屏资源压至 42 KB。

### 第 18 课 `【求职考证】` 毕业衔接：前端地基三门课串联路线

完成 **① HTML5 语义化地基** 后，按职责边界衔接下一阶段，无重复学习：

1. **排版、布局与响应式视觉** → [② CSS 现代布局精通（24 课）](../css-modern-layout-course/CSS现代布局零基础到Flex_Grid响应式与动效精通教程.html)（盒模型、选择器权重、Flexbox、Grid、Bento、`clamp()`、`@container`、60fps 动效与渲染管线）。
2. **交互逻辑、异步请求与安全 DOM** → [③ JavaScript 核心编程（24 课）](../javascript-core-course/现代JavaScript核心编程_ES6_异步_DOM_事件循环教程.html)（ES6+、作用域/闭包、`Event Loop`、`Promise/async-await`、`fetch`、XSS 安全 DOM 与防抖搜索实战）。
3. **工程化框架与全栈** → [TypeScript + Vue 3](../typescript-vue3-course/TypeScript_Vue3_工程化求职教程.html) / [Node.js 全栈](../nodejs-fullstack-handbook/nodejs_fullstack_complete_handbook.html)。

> **配套实战工程**：[taskhub-fullstack](../../projects/taskhub-fullstack/README.md) 可直接运行。建议动手：在离线页面练习语义化、键盘焦点与 textContent 防 XSS。

## 附录

### 附录 A HTML5 高频语义标签与表单属性速查表

| 场景 | 标准写法 | 关键提醒 |
| :--- | :--- | :--- |
| 文档标准骨架 | `<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">` | 勿漏 `doctype`，防怪异模式 |
| 地标区域 | `<header>` / `<nav aria-label>` / `<main>` / `<article>` / `<section>` / `<aside>` / `<footer>` | `<main>` 全页唯一可见 |
| 跳转 vs 动作 | 跳转 `<a href="...">`；动作 `<button type="button">` | 勿用 `<div>` 绑点击事件 |
| 首屏主图 | `<img alt="..." width="..." height="..." fetchpriority="high">` | **禁止** `loading="lazy"` |
| 折叠线以下图 | `<img alt="..." width="..." height="..." loading="lazy" decoding="async">` | 必须留宽高防 CLS |
| 验证码 / 编号 | `<input type="text" inputmode="numeric" autocomplete="one-time-code">` | 勿用 `type="number"` |
| 文件上传表单 | `<form method="post" enctype="multipart/form-data">` | 服务端二次验真实文件类型 |
| 折叠交互 | `<details><summary>标题</summary><p>内容</p></details>` | 原生键盘与搜词展开 |
| 外链安全 | `<a href="..." target="_blank" rel="noopener noreferrer">` | 防反向控制与来源泄漏 |
| 沙箱嵌入 | `<iframe src="..." sandbox="allow-scripts" title="...">` | 禁同时开 `allow-scripts allow-same-origin` |
| 非阻塞脚本 | `<script src="./app.js" defer></script>` | 保持执行顺序，推荐首选 |

### 附录 B 高频新手 HTML / 路径 / 表单报错急救

<details>
<summary>1. 图片在本机能显示，发给同事或上线后变成裂图？</summary>
检查是否误写本地绝对路径（`C:\Users\...\a.png`）或大小写不一致（Windows 不区分大小写，Linux 服务器严格区分）。统一改用全小写英文短横线文件名 + 相对路径（`./assets/images/logo.webp`）。
</details>

<details>
<summary>2. 点击表单里一个普通“取消/重置”按钮，页面直接刷新提交了？</summary>
`&lt;form&gt;` 内的 `&lt;button&gt;` 默认为 `type="submit"`。所有辅助按钮必须显式写 `type="button"`。
</details>

<details>
<summary>3. 后端接口收不到某个输入框的值？</summary>
核查是否漏写 `name="..."` 属性或误加了 `disabled`。`id` 只服务 `label`、CSS 和 JS，表单提交只认 `name`。
</details>

<details>
<summary>4. &lt;a&gt; 里嵌套了 &lt;button&gt; 或另一个 &lt;a&gt;，结构错位怎么办？</summary>
HTML 规范禁止交互元素互相嵌套，浏览器解析时会强制把内层元素踢出外层标签。改成平级兄弟节点，再用 CSS 控制布局。
</details>

<details>
<summary>5. 中文网页打开显示“浣犲ソ”或方块乱码？</summary>
同时检查两处：① `&lt;head&gt;` 开头是否有 `&lt;meta charset="utf-8" /&gt;`；② VS Code 右下角文件编码是否为 `UTF-8`（而非 GBK/GB2312）；③ 服务端响应头 `Content-Type` 是否带 `charset=utf-8`。
</details>

<details>
<summary>6. 页面明明写了响应式 CSS，手机上还是像缩小的桌面网页？</summary>
90% 是漏写了 `&lt;meta name="viewport" content="width=device-width, initial-scale=1" /&gt;`，导致手机浏览器按约 980px 虚拟视口缩放。
</details>

<details>
<summary>7. 双击本地 HTML 文件时，为什么 `fetch` 请求失败或根路径 `/logo.png` 裂图？</summary>
`file://` 协议没有域名根目录概念，且受浏览器的同源与跨域安全限制。改用 VS Code Live Server 或 `npx vite` 通过本地 HTTP 预览。
</details>

<details>
<summary>8. 为什么 `&lt;p&gt;` 里的样式突然失效，Elements 里多出空 `&lt;p&gt;&lt;/p&gt;`？</summary>
`&lt;p&gt;` 内部误嵌套了 `&lt;div&gt;`、`&lt;ul&gt;` 或 `&lt;h2&gt;` 等块级元素，浏览器自动提前闭合了 `&lt;p&gt;`。改用 `&lt;div&gt;` 作外层容器。
</details>

### 附录 C Chrome DevTools HTML / 表单 / 无障碍排障表

| 症状 | 常见根因 | 排查面板 / 命令 | 修复方案 |
| :--- | :--- | :--- | :--- |
| 盒模型高度/居中莫名怪异 | 缺失或 `doctype` 前有多余字符触发怪异模式 | Console 运行 `document.compatMode` | 文件第 1 行写 `<!doctype html>` |
| 布局错乱、兄弟元素跑偏 | 未闭合标签或非法嵌套（`<a>` 套 `<button>`、`<p>` 套 `<div>`） | Elements 对比真实 DOM 树与源码 + HTMLHint | 补齐闭合标签，拆平嵌套结构 |
| 图片/CSS/JS 丢失 | 相对路径层级错、大小写不符、空格未编码 | Network 筛选 `404` 状态码，看 Request URL | 改为全小写短横线 + 正确相对路径 |
| 页面刷新依然看到旧 HTML/脚本 | 浏览器强缓存 | Network 勾选 `Disable cache` 后硬刷（`Ctrl+Shift+R`） | 本地关闭缓存，生产靠文件名哈希 |
| 读屏器不报按钮名或跳错区 | 纯图标按钮缺 `aria-label`、全用 `<div>` 无地标 | Elements → `Accessibility` 子面板检查 Name/Role | 换原生 `<button>` + `aria-label`，补 `<main>/<nav>` |
| 提交表单缺字段或未传文件 | 漏写 `name` 或缺 `enctype="multipart/form-data"` | Network → Payload / Form Data 标签 | 补齐 `name` 与正确 `enctype` |
| 手机端输入框弹错键盘 | 全用 `type="text"` 或误用 `type="number"` | DevTools 移动模拟器 + 真机验证 | 按第 8 课对照表选 `type` 与 `inputmode` |
| 控制台报 `Refused to load/execute ... CSP` | 内联脚本/外域资源被安全策略拦截 | Console 报错详情 + Network Response Headers | 外置脚本至同源或配置合规 nonce/策略 |

#### R3 定向补强 · html-css-js-foundation

##### 反适用边界：什么时候不要用
- 语义标签不是“多用几个 section 就更规范”。 纯布局容器用 `div`，只有独立主题才用 `section`；绘图式编辑器、地图或游戏画布应提供 Canvas/WebGL 交互，同时用等效表单、文字摘要或下载文件保证无法操作画布的人仍能完成任务。
- 营销邮件受邮件客户端支持限制，不能照搬现代 HTML 表单与脚本方案，改用表格布局和内联样式，并以目标客户端实测。 未知字符串不要用 `innerHTML` 拼页面，改用 `textContent` 或经过审查的模板。

##### 学习方法：把标签记忆换成可证伪检查
- 每学一个结构都做“源码、DOM、无障碍树、键盘路径”四联核验：先预测角色和焦点顺序，再用 Elements、Accessibility 与 Tab 检查，预测错了就记录偏差。 可以故意删除一个 `label`、打乱标题层级或把 `button` 换成 `div`，比较读屏名称与键盘行为，再恢复。
- 假学习是能背出标签表却从未提交空表单、从未用键盘走完流程；本课以一张能通过窄屏与键盘检查的报名表为最小作品，不看视频时长。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点

1. **裸奔验收法**：开发完成先禁用 CSS 与 JS 检查裸 HTML——标题层级连续、导航可跳、图片带说明、表格规整、问答可折叠、表单键盘可达，再叠样式与交互。
2. **输入必绑 `label` + 必写 `name`**：少 `for/id` 导致热区小且无读屏名；少 `name` 导致提交丢字段；辅助按钮漏写 `type="button"` 会误触整表提交。
3. **相对路径 + 全小写无空格命名**：静态资源统一小写字母、数字与短横线（`banner-home.webp`），路径使用 `./` 或 `../`，确保本机、静态托管与 Linux 服务器行为一致。

### 二、常见问题与标准排查顺序

高频失误：满屏 `<div>` 丢失语义；写死 `C:\...` 路径上线全裂；首屏主图误加 `loading="lazy"` 拖慢 LCP；仅靠 HTML5 `required` 以为安全而忽略服务端校验。

- 排查顺序：**① `F12 → Elements` 比对浏览器修复后的真实 DOM 树（抓未闭合与非法嵌套）→ ② `Network` 抓 `404` 路径、大小写与表单 Payload → ③ `Lighthouse` + `Accessibility` 面板查结构与无障碍缺项 → ④ 确认服务端已补齐校验、转义、CSRF 与 CSP**。

### 三、随身工具箱与组合口诀

- **MDN Web Docs**：查标准标签属性、语义约束与示例。
- **VS Code + Emmet + Live Server + HTMLHint**：标准本地编辑、热刷新与静态语法检查。
- **Chrome DevTools（Elements / Console / Network / Lighthouse）**：定位真实 DOM、网络请求与无障碍分数。
- **Can I Use**：使用 `<dialog>`、`popover`、`details[name]` 等新特性前确认目标浏览器兼容性。

> **组合口诀**：骨架先语义，标题按层级；大图留宽高，首屏禁懒载；链接分相对，外链防反控；表单绑 label，校验靠后端；样式去② CSS，交互去③ JS。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`DOM`** | Document Object Model | 浏览器把网页 HTML 变成的节点树，JS 靠改它更新页面 |
| **`CSP`** | Content Security Policy | 网页安全响应头，限制页面只能加载可信来源资源 |
| **`XSS`** | Cross-Site Scripting | 跨站脚本攻击：往网页塞恶意 JS 偷凭证或冒充操作 |
| **`SEO`** | Search Engine Optimization | 搜索引擎优化：提升网页在搜索结果中的自然排名 |
| **`HTTP`** | HyperText Transfer Protocol | 网页明文传输协议，浏览器和服务器沟通的基础规则 |
| **`UTF-8`** | Unicode Transformation Format 8-bit | 全球通用文字编码，保存文本和代码默认选它防中文乱码 |
| **`ARIA`** | Accessible Rich Internet Applications | 给网页组件加无障碍标签供读屏软件朗读 |
| **`WCAG`** | Web Content Accessibility Guidelines | 网页无障碍标准（对比度、键盘可达、读屏支持） |
| **`LCP`** | Largest Contentful Paint | 最大内容绘制时间：衡量网页核心内容加载快慢 |
| **`CSRF`** | Cross-Site Request Forgery | 跨站请求伪造：坏网站借已登录浏览器偷发请求 |
| **`CLS`** | Cumulative Layout Shift | 累积布局偏移：加载时元素乱跳的程度（越接近 0 越好） |
| **`CDN`** | Content Delivery Network | 内容分发网络：把静态资源缓存到离用户最近的节点加速 |
| **`BOM`** | Byte Order Mark / Browser Object Model | ① HTML 文件开头隐藏的字节序标记（保存选无 BOM UTF-8）；② JS 里指浏览器对象模型 |
| **`SHA256`** | Secure Hash Algorithm 256-bit | 安全哈希指纹算法，核对下载文件完整性 |


### 精通级毕业验收项目与交付标准（HTML5 语义化与浏览器基础：文档结构 / 表单 / 无障碍 / DevTools 与 SEO（18 课 + 2 附录））

- **综合实战任务**：独立交付一个包含表单校验、加载/空/报错态与移动端适配的小型静态/前端页面。核心检验术语：`DOM`、`CSP`、`XSS`、`SEO`。
- **安全与边界红线**：上线前校验资源相对路径大小写与第三方脚本依赖。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 浏览器零控制台报错，桌面与手机均无横向溢出，键盘可基本操作 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 只画了“有数据”的理想图，一断网或输入空值就白屏 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |

## 专题精修：HTML / CSS / JavaScript 基础的关键判据与可复现验收

### 现行基线

- 以 WHATWG HTML Living Standard 与当前浏览器稳定版为基线；页面先保证语义结构、键盘可用和移动视口正确，再叠样式与脚本。编辑器名称统一写作 VS Code，注意 V、S、空格与 C 的正确顺序；样式优先用外部 CSS，交互优先用 addEventListener。

### 版本与高风险纠偏

- 编辑器名称按官方写法使用 VS Code；格式化只统一空格、缩进与换行，不代替语义检查。
- 块级元素独占一行且可设宽高；行内元素跟随文字流；行内块元素既参与行内排列又可设宽高，三种模式必须对照验证。
- 现代事件监听使用 addEventListener；不要依赖 HTML 内联 onclick，也不要覆盖同名 onclick 属性造成监听丢失。
- header/nav/main/article/section/footer 描述内容角色，不是“用了就自动高排名”；标题层级、label、alt 与键盘顺序仍要人工验收。
- 不要把密钥或用户令牌写进 HTML/JavaScript；本地预览只是开发环境，不是生产部署。

### 易混概念对照

| 易混概念 A | 易混概念 B | 核心区别 | 实战取舍 |
| :--- | :--- | :--- | :--- |
| 语义标签 | 只堆 div | 语义标签提供地标、键盘与读屏语义 | 布局容器仍可用 div，但不能用 div 替代所有内容含义。 |
| 块级元素 | 行内元素 | 块级元素独占一行且接受宽高 | 行内元素参与文字流，宽高通常不由自身直接决定，视觉需求可用 inline-block 或布局容器实现。 |
| VS Code 格式化 | 正确性验证 | 格式化只修外观 | 语法、可访问性、表单行为与响应式效果必须靠检查器和真实交互验证。 |
| addEventListener | 内联 onclick | addEventListener 可添加多个监听、成组移除并处理捕获 | 内联 onclick 混入 HTML 且容易被覆盖。 |
| 本地 file:// | 本地 HTTP 服务 | file:// 的模块、fetch 与跨文件规则更严格 | 教学验收用本地 HTTP 服务模拟站点边界，但上线仍需 HTTPS 与服务器配置。 |

### 术语核对

| 术语 | 英文全称 | 工程含义 |
| :--- | :--- | :--- |
| HTML | HyperText Markup Language | 用标签描述内容结构与含义 |
| DOM | Document Object Model | 浏览器把 HTML 解析成可查询、可修改的节点树 |
| CSSOM | CSS Object Model | 浏览器把样式规则解析成计算样式对象 |
| A11y | Accessibility | 让键盘、读屏和辅助技术也能完成任务 |
| SEO | Search Engine Optimization | 让搜索引擎正确发现、理解并索引页面 |
| DevTools | Browser Developer Tools | 浏览器内置的元素、网络、控制台和性能面板 |

### 最小验证命令

```bash
python -m http.server 8000
# 预期：终端出现 Serving HTTP on ...，浏览器访问本地地址可打开页面
node --check demo.js
# 预期：无输出且退出码为 0，表示脚本语法通过
code --version
# 预期：输出 VS Code 版本、提交号和平台架构
DevTools → Elements → Styles
# 预期：勾选/修改样式后页面即时反馈，Console 无未捕获异常
```

### 操作顺序与通过证据

1. **准备编辑器与浏览器**：在 VS Code 打开空目录，安装官方编辑器后按 Shift+Alt+F 格式化当前文件；启动本地 HTTP 服务并在浏览器打开页面。 通过证据：页面显示 Hello；源代码缩进统一；终端显示 HTTP 200。
2. **搭出语义骨架**：依次写 header/nav/main/article/section/footer，只保留一个 main，并用 h1–h6 形成不缺级的标题树。 通过证据：DevTools Elements 中地标清晰，Lighthouse 的文档结构项无明显缺标题。
3. **实测三种显示模式**：创建 span、div、button/input 或 img，分别设置 display: block/inline/inline-block，在 Styles 面板临时开关。 通过证据：能解释每行排布、基线位置、宽高和 margin 生效差异，截图带设备尺寸。
4. **验证表单与键盘路径**：用 Tab 从首个输入走到提交按钮，提交空值与错误格式，观察 label、焦点和错误提示；再用 addEventListener 统一处理。 通过证据：键盘可完成全流程，错误可被读屏定位，Console 无异常，非法输入在服务端仍会被拒绝。

### 工具链选择

| 工具链 | 验证动作 | 通过证据 |
| :--- | :--- | :--- |
| VS Code | 打开文件后 Shift+Alt+F；查看 Problems 面板 | 格式统一，Problems 显示可解释的语法问题 |
| Browser DevTools | Elements 改样式，Console 看异常，Network 看状态码 | 改动即时可见，无未捕获异常或 404 |
| 本地静态服务器 | `python -m http.server 8000` | HTTP 200 且模块、相对路径按站点规则加载 |
| 命令行语法检查 | `node --check demo.js` | 退出码 0；只检查 JS 语法，不代替浏览器行为验收 |

### 结构、内存与执行链图解

#### HTML 解析到 DOM 节点树

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ HTML 解析到 DOM 节点树                                                         │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] HTTP 响应字节按编码解码                                                 │
│                                       ▼                                        │
│ [处理] 分词器识别标签与文本                                                    │
│                                       ▼                                        │
│ [处理] 构建节点树并修正非法嵌套                                                │
│                                       ▼                                        │
│ [输出] 脚本/样式与资源加载后进入交互                                           │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### HTML5 语义化页面骨架

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ HTML5 语义化页面骨架                                                           │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] header：页眉/品牌与导航                                                 │
│                                       ▼                                        │
│ [处理] nav：主要链接地标                                                       │
│                                       ▼                                        │
│ [处理] main：唯一主体内容                                                      │
│                                       ▼                                        │
│ [输出] article/section + footer：独立内容、分区与页脚                          │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 块级 / 行内 / 行内块三模式

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 块级 / 行内 / 行内块三模式                                                     │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] block：独占一行，width/height 与垂直外边距生效                          │
│                                       ▼                                        │
│ [处理] inline：跟随文字基线，宽高设置不直接生效                                │
│                                       ▼                                        │
│ [处理] inline-block：对外像文字、对内可设宽高                                  │
│                                       ▼                                        │
│ [输出] DevTools Computed 验证 display 与盒模型                                 │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### VS Code 保存到 DevTools 验证闭环

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ VS Code 保存到 DevTools 验证闭环                                               │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] VS Code 格式化并保存文件                                                │
│                                       ▼                                        │
│ [处理] 本地服务刷新或热加载                                                    │
│                                       ▼                                        │
│ [处理] DevTools Elements 临时调样式                                            │
│                                       ▼                                        │
│ [输出] 把确认后的规则写回 CSS 并重新验证                                       │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 表单提交与浏览器约束校验

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 表单提交与浏览器约束校验                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] label 关联 input 并说明输入目的                                         │
│                                       ▼                                        │
│ [处理] required/type/pattern 做基础约束                                        │
│                                       ▼                                        │
│ [处理] submit 事件统一校验与阻止非法提交                                       │
│                                       ▼                                        │
│ [输出] 服务端再次校验并返回可读错误                                            │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 点击事件传播路径

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 点击事件传播路径                                                               │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 用户触发 button 或 input                                                │
│                                       ▼                                        │
│ [处理] 捕获阶段从 window 向目标下降                                            │
│                                       ▼                                        │
│ [处理] 目标阶段执行 addEventListener                                           │
│                                       ▼                                        │
│ [输出] 冒泡阶段配合 delegation 与 preventDefault                               │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 无障碍树与键盘检查

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 无障碍树与键盘检查                                                             │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] DOM 提供语义角色与可访问名称                                            │
│                                       ▼                                        │
│ [处理] 浏览器生成无障碍树交给读屏                                              │
│                                       ▼                                        │
│ [处理] Tab 顺序与焦点样式验证                                                  │
│                                       ▼                                        │
│ [输出] 错误信息通过 aria-describedby 关联                                      │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 样式计算到首屏绘制

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 样式计算到首屏绘制                                                             │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] HTML 生成 DOM                                                           │
│                                       ▼                                        │
│ [处理] CSS 生成 CSSOM 并计算层叠                                               │
│                                       ▼                                        │
│ [处理] 布局计算盒尺寸与位置                                                    │
│                                       ▼                                        │
│ [输出] 合成并绘制首屏，脚本避免阻塞关键资源                                    │
└────────────────────────────────────────────────────────────────────────────────┘
```

### 可运行案例：语义表单最小闭环

```html
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>基础闭环</title>
</head>
<body>
  <main>
    <form id="profile">
      <label for="name">姓名</label>
      <input id="name" name="name" required>
      <button type="submit">保存</button>
    </form>
    <p id="result" role="status">等待提交</p>
  </main>
  <script defer src="./demo.js"></script>
</body>
</html>
```

**预期结果**：本地服务打开后，Tab 能聚焦输入框和按钮；空值提交出现浏览器必填提示；填写姓名后状态区显示“已接收：姓名”，Console 无异常。

### 真实报错与修复

- **SyntaxError: Unexpected token '<'**：通常把 HTML 当 JavaScript 执行或资源路径写错；查看 Network 的 Content-Type，并用 node --check 检查纯 JS 文件。
- **button 默认提交导致页面刷新**：button 在表单内默认 type=submit；非提交按钮显式 type=button，提交逻辑中阻止默认行为后再校验。
- **脚本报 Cannot read properties of null**：DOM 尚未生成或选择器拼错；把 defer 用在普通模块脚本或等 DOMContentLoaded，并核对 id/class。
- **页面 404 或 styles.css 未生效**：重置网络过滤后检查 Network 状态与请求 URL；相对路径以当前 HTML 文件位置为基准，不要只改缓存。

### 老工程师的边界提醒

- 格式化后先看语义树再调样式：只有先确认 DOM 的角色、标题层级、表单 label 与键盘路径，视觉修改才可维护。
- DevTools 的临时改动不会自动回写源码；把验证通过的规则手动落到 CSS 后，刷新页面再复验一次。
- display 是 CSS 渲染模式，不是标签永久属性：同一标签可随布局需要切换 block/inline-block，但不能破坏焦点与语义。
- 响应式检查至少覆盖 320px 窄屏、常见手机和桌面宽度，并用键盘完成同一路径。

> [!WARNING]
> **安全与合规边界**：不得把密码、令牌或真实用户数据写进示例与日志；表单校验前后端都要做，输出到页面前按纯文本处理，禁止把不可信字符串直接拼成 HTML。代码与素材须自有或获授权，键盘可达性和无障碍检查不得跳过。
