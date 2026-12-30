# HTML5 语义化与浏览器基础：文档结构 / 表单 / 无障碍 / DevTools 与 SEO（18 课 + 3 附录）

> **大厂零冗余三课分工（方案 B · 零重复）**：本课专攻 **① HTML5 语义化骨架、表单、无障碍、SEO 与浏览器解析**。
> - **CSS 盒模型、Flexbox / Grid、响应式与 60fps 动效** → [② CSS 现代布局精通](../css-modern-layout-course/CSS现代布局零基础到Flex_Grid响应式与动效精通教程.html)
> - **JavaScript 语法、闭包、异步 `async/await`、DOM 与防抖节流** → [③ JavaScript 核心编程](../javascript-core-course/现代JavaScript核心编程_ES6_异步_DOM_事件循环教程.html)
>
> **版本基线**：`HTML Living Standard · WCAG 2.2 · Chrome DevTools`（新属性如 `popover`、`closedby` 等浏览器兼容性与规范细节易变，请以 MDN / WHATWG 官方最新文档及 Can I Use 为准）。
>
> **离线约定**：正文所有示例、代码与检查流程均 100% 离线可用，不加载外部 CDN `<script>`、在线字体或统计探针。

**大白话定义（盖房子类比）**：网页是建筑，**HTML5 是承重骨架、房间用途与门窗编号**——先明确页头（`<header>`）、导航（`<nav>`）、主内容（`<main>`）、独立文章（`<article>`）、二维账本（`<table>`）与登记表（`<form>`）。即使关闭全部 CSS 和 JS，合格的 HTML5 页面仍须层级清楚、键盘可达、读屏器可播报、搜索引擎可抓取。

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

### 第 1 课 `【零基础必修】` 第一个 HTML5 网页与 VS Code 实时预览

在 VS Code 新建 `index.html`，输入 `!` 按 `Tab`/`Enter`，Emmet 会展开标准 HTML5 骨架。四个核心部件缺一不可：`<!doctype html>`（声明现代标准模式，防止浏览器退回怪异模式算错盒模型）、`<html lang="zh-CN">`（声明主语言，供读屏器选发音、搜索引擎判语种、翻译工具识别源语言）、`<head>`（元数据区，不直接渲染进页面正文）、`<body>`（用户可见与可交互内容）。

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
    <h1>你好，HTML5</h1>
    <p>不写 CSS，浏览器也会按文档语义给出默认层级与间距。</p>
  </main>
</body>
</html>
```

| 骨架部件 | 缺失后果 | 检查点 |
| :--- | :--- | :--- |
| `<!doctype html>` | 触发 Quirks Mode（怪异模式），表格与盒模型尺寸偏差 | 必须位于文件第 1 行第 1 列，前面不可有 BOM 或注释 |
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

**实操练习**：启动 Live Server 打开 `index.html`，临时删除 `<meta charset="utf-8" />` 观察中文变化，再恢复并打开 `F12 → Elements` 确认 `document.compatMode` 为 `"CSS1Compat"`（标准模式）。

#### 网页运行全景架构（HTML / CSS / JS 三层分工）

```text
用户输入 URL ──► DNS 解析 ──► TCP/TLS 建连 ──► HTTP GET 下载 HTML 字节流
                                                        │
                         ┌──────────────────────────────┴───────────────────────────────┐
                         ▼                                                              ▼
              解析 HTML 构建 DOM 树                                        预加载扫描器提前发现资源
         ┌───────────────┼───────────────┐                                     ┌────────┴────────┐
         ▼               ▼               ▼                                     ▼                 ▼
     遇到 CSS 阻塞   遇到普通 JS 阻塞  defer/async 并行                    图片/字体/模块       样式表
         │               │               │
         ▼               └──────┬────────┘
     构建 CSSOM 树              ▼
         └──────────► 合成 Render Tree ──► Layout（计算几何）──► Paint（绘制像素）──► Composite（GPU 拼装）
```

### 第 2 课 `【零基础必修】` 语义化标签（告别满屏全写 `<div>`）

全部用 `<div>` 堆出来的页面（俗称 `div soup`）肉眼看似能显示，但机器完全丢失结构角色：读屏器无法用快捷键跳到主内容区，搜索引擎分不清正文与页脚导航，维护者也要靠猜 `class` 名理解区块。

| 标签 | 角色定位（类比） | 常见误区 |
| :--- | :--- | :--- |
| `<header>` | 页面或某篇文章的头部（门头招牌、标题、导语） | 一页允许多个（`<article>` 内部也可自带 `<header>`） |
| `<nav>` | **主要**导航链接组（目录/主菜单/面包屑） | 并非所有链接组都要包 `<nav>`；页脚零散友情链接可直接用 `<ul>` |
| `<main>` | 全页**唯一**核心主内容（客厅主体） | 同一文档只放一个可见 `<main>`，且勿嵌套进 `<header>`/`<footer>`/`<article>` |
| `<article>` | 可独立分发、订阅、转发的完整内容（帖子、新闻、商品卡） | 勿用于包裹纯装饰背景框 |
| `<section>` | 带有**明确主题标题**的章节分组 | 没标题、只为加边框或 Flex 排列的盒子用 `<div>` |
| `<aside>` | 与主内容弱相关的侧栏、目录提示、延伸阅读 | 勿将核心正文塞进 `<aside>` |
| `<footer>` | 页脚版权、备案、联系方式或文章末尾元信息 | 同样可出现在 `<article>` 内部 |

**典型博客页语义骨架（可直接运行）**：

```html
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
```

**错误写法 vs 正确写法（跳转 vs 动作）**：

```html
<!-- 错误：用 div 冒充按钮（无法 Tab 聚焦、按 Enter/Space 无响应） -->
<div class="btn" onclick="submit()">保存</div>
<!-- 错误：用无 href 的 a 标签冒充按钮 -->
<a onclick="openModal()">打开弹窗</a>

<!-- 正确：跳转页面/锚点用 <a href>；执行动作（提交、弹窗、切换）用 <button> -->
<a href="./settings.html">前往设置页</a>
<button type="button" id="open-modal-btn">打开弹窗</button>
```

**决策口诀**：先确定角色选语义标签；确实无语义仅做布局/样式钩子时，才退回 `<div>`（块级容器）和 `<span>`（行内容器）。

### 第 3 课 `【零基础必修】` 标题层级、文本语义、列表与引用

`<h1>`–`<h6>` 负责**文档大纲层级**，视觉字号归 ② CSS 控制。每页通常只设 1 个 `<h1>`，向下按 `h2 → h3 → h4` 逐级嵌套，不可为了“小一点”直接从 `h1` 跳到 `h4`。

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

**可运行示例（菜谱与术语卡片）**：

```html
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
```

**错误写法 vs 正确写法**：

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

HTML5 内置零 JS 约束校验（Constraint Validation）：`required`（必填）、`minlength`/`maxlength`（字符长度）、`min`/`max`/`step`（数值/日期范围）、`pattern="^[0-9]{6}$"`（正则，默认整串锚定匹配，配合 `title` 提供明确报错说明）。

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

`<dialog>` 原生模态弹窗：配合 JS 调用 `dialog.showModal()` 后，浏览器自动提供**顶层渲染（不受 `z-index` 干扰）**、**背景遮罩 `::backdrop`**、**焦点约束与 `Esc` 关闭**、以及背景节点惰性隔离。使用 `popover` / `dialog` 前在 Can I Use 核对目标用户浏览器下限。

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
HTML 解析： ███████                               ██████████
default：           [下载 JS][执行 JS]
defer：     ███████[并行下载]█████████████████████[按序执行]  (DOMContentLoaded 前)
async：     ███████[并行下载][下完即执行]████████             (不保顺序，可能打断解析)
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
   Content-Security-Policy: default-src 'self'; script-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'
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

**验收任务**：逐一点完 8 个场景，找出自己代码里最常偷懒写成 `<div>` 或 `type="text"` 的至少 2 处，重构进本地 `index.html` 后用 DevTools `Elements → Accessibility` 复核节点角色（`button`、`link`、`navigation`、`main`、`heading`）。

### 第 17 课 `【求职考证】` 综合实战：零 CSS / 零 JS 写出高可读个人简历与技术文章页

验收标准：**移除全部 CSS 与 JS** 后打开裸 `resume.html`，页面仍如结构清晰的大纲文档——仅用 `Tab`、`Shift+Tab`、`Enter`、`Space` 即可完整浏览与操作。

**8 条验收线**：
1. 完整 `<!doctype html>`、`lang="zh-CN"`、`charset="utf-8"`、`viewport`、唯一 `<title>` 与 `description`。
2. 唯一 `<h1>`、唯一 `<main>`，含 `<header>`、`<nav aria-label>`、`<section>`、`<article>`、`<footer>`。
3. 至少 1 张含 `alt` + `width`/`height` 的 `<figure>` 配图。
4. 至少 1 张含 `<caption>` + `<thead>`/`<tbody>` + `<th scope="col">` 的技能矩阵表。
5. 至少 1 组 `<details><summary>` 常见问题折叠区。
6. 至少 1 个含 `<label for>` + `name` + `type="email"` + `type="tel" inputmode="numeric"` + `required` 的联系表单。
7. 外链全部带 `rel="noopener noreferrer"`，本地资源全部使用全小写相对路径。
8. `F12 → Lighthouse` 运行 Accessibility 与 SEO 检查，无红色高优结构错误。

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

### 第 18 课 `【求职考证】` 毕业衔接：前端地基三门课串联路线

完成 **① HTML5 语义化地基** 后，按职责边界衔接下一阶段，无重复学习：

1. **排版、布局与响应式视觉** → [② CSS 现代布局精通（24 课）](../css-modern-layout-course/CSS现代布局零基础到Flex_Grid响应式与动效精通教程.html)（盒模型、选择器权重、Flexbox、Grid、Bento、`clamp()`、`@container`、60fps 动效与渲染管线）。
2. **交互逻辑、异步请求与安全 DOM** → [③ JavaScript 核心编程（24 课）](../javascript-core-course/现代JavaScript核心编程_ES6_异步_DOM_事件循环教程.html)（ES6+、作用域/闭包、`Event Loop`、`Promise/async-await`、`fetch`、XSS 安全 DOM 与防抖搜索实战）。
3. **工程化框架与全栈** → [TypeScript + Vue 3](../typescript-vue3-course/TypeScript_Vue3_工程化求职教程.html) / [Node.js 全栈](../nodejs-fullstack-handbook/nodejs_fullstack_complete_handbook.html)。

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
检查是否误写本地绝对路径（<code>C:\Users\...\a.png</code>）或大小写不一致（Windows 不区分大小写，Linux 服务器严格区分）。统一改用全小写英文短横线文件名 + 相对路径（<code>./assets/images/logo.webp</code>）。
</details>

<details>
<summary>2. 点击表单里一个普通“取消/重置”按钮，页面直接刷新提交了？</summary>
<code>&lt;form&gt;</code> 内的 <code>&lt;button&gt;</code> 默认为 <code>type="submit"</code>。所有辅助按钮必须显式写 <code>type="button"</code>。
</details>

<details>
<summary>3. 后端接口收不到某个输入框的值？</summary>
核查是否漏写 <code>name="..."</code> 属性或误加了 <code>disabled</code>。<code>id</code> 只服务 <code>label</code>、CSS 和 JS，表单提交只认 <code>name</code>。
</details>

<details>
<summary>4. &lt;a&gt; 里嵌套了 &lt;button&gt; 或另一个 &lt;a&gt;，结构错位怎么办？</summary>
HTML 规范禁止交互元素互相嵌套，浏览器解析时会强制把内层元素踢出外层标签。改成平级兄弟节点，再用 CSS 控制布局。
</details>

<details>
<summary>5. 中文网页打开显示“浣犲ソ”或方块乱码？</summary>
同时检查两处：① <code>&lt;head&gt;</code> 开头是否有 <code>&lt;meta charset="utf-8" /&gt;</code>；② VS Code 右下角文件编码是否为 <code>UTF-8</code>（而非 GBK/GB2312）；③ 服务端响应头 <code>Content-Type</code> 是否带 <code>charset=utf-8</code>。
</details>

<details>
<summary>6. 页面明明写了响应式 CSS，手机上还是像缩小的桌面网页？</summary>
90% 是漏写了 <code>&lt;meta name="viewport" content="width=device-width, initial-scale=1" /&gt;</code>，导致手机浏览器按约 980px 虚拟视口缩放。
</details>

<details>
<summary>7. 双击本地 HTML 文件时，为什么 <code>fetch</code> 请求失败或根路径 <code>/logo.png</code> 裂图？</summary>
<code>file://</code> 协议没有域名根目录概念，且受浏览器的同源与跨域安全限制。改用 VS Code Live Server 或 <code>npx vite</code> 通过本地 HTTP 预览。
</details>

<details>
<summary>8. 为什么 <code>&lt;p&gt;</code> 里的样式突然失效，Elements 里多出空 <code>&lt;p&gt;&lt;/p&gt;</code>？</summary>
<code>&lt;p&gt;</code> 内部误嵌套了 <code>&lt;div&gt;</code>、<code>&lt;ul&gt;</code> 或 <code>&lt;h2&gt;</code> 等块级元素，浏览器自动提前闭合了 <code>&lt;p&gt;</code>。改用 <code>&lt;div&gt;</code> 作外层容器。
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

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点

1. **裸奔验收法**：开发完成先禁用 CSS 与 JS 检查裸 HTML——标题层级连续、导航可跳、图片带说明、表格规整、问答可折叠、表单键盘可达，再叠样式与交互。
2. **输入必绑 `label` + 必写 `name`**：少 `for/id` 导致热区小且无读屏名；少 `name` 导致提交丢字段；辅助按钮漏写 `type="button"` 会误触整表提交。
3. **相对路径 + 全小写无空格命名**：静态资源统一小写字母、数字与短横线（`banner-home.webp`），路径使用 `./` 或 `../`，确保本机、静态托管与 Linux 服务器行为一致。

### 二、常见问题与标准排查顺序

高频失误：满屏 `<div>` 丢失语义；写死 `C:\...` 路径上线全裂；首屏主图误加 `loading="lazy"` 拖慢 LCP；仅靠 HTML5 `required` 以为安全而忽略服务端校验。

排查顺序：**① `F12 → Elements` 比对浏览器修复后的真实 DOM 树（抓未闭合与非法嵌套）→ ② `Network` 抓 `404` 路径、大小写与表单 Payload → ③ `Lighthouse` + `Accessibility` 面板查结构与无障碍缺项 → ④ 确认服务端已补齐校验、转义、CSRF 与 CSP**。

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
| **`BOM`** | Bill of Materials | 物料清单：造产品所需的全部零件规格与数量表 |
| **`SHA256`** | Secure Hash Algorithm 256-bit | 安全哈希指纹算法，核对下载文件完整性 |


### 精通级毕业验收项目与交付标准（HTML5 语义化与浏览器基础：文档结构 / 表单 / 无障碍 / DevTools 与 SEO（18 课 + 2 附录））

- **综合实战任务**：独立交付一个包含表单校验、加载/空/报错态与移动端适配的小型静态/前端页面。核心检验术语：`DOM`、`CSP`、`XSS`、`SEO`。
- **安全与边界红线**：上线前校验资源相对路径大小写与第三方脚本依赖。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 浏览器零控制台报错，桌面与手机均无横向溢出，键盘可基本操作 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 只画了“有数据”的理想图，一断网或输入空值就白屏 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
