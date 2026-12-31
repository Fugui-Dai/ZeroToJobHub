# HTML5 + CSS3 + JavaScript 前端全链路（79 课 + 5 附录）

> **一句话看懂这门课**：一本打通 Web 前端三件套！先用 **5 课**搭好 **HTML5** 骨架（标题/排版/图片/链接/表格/`<div>`/语义化），再用 **25 课**精通现代 **CSS3**（选择器全家桶/盒模型/Flexbox/Grid/响应式/主题变量/60fps 动效），最后用 **49 课**吃透 **JavaScript**（ES6+/闭包/原型/DOM/事件循环/Promise/fetch/CORS/渲染原理/Canvas/Worker/性能与安全）。
>
> **阅读提示**：HTML + CSS 章节带**左代码 · 右实时预览**（点「改改看」亲手改字看效果），JS 章节带**事件循环互动演练台**与 **3 张 3D 原理图解**。无障碍（A11y）专题详见 [前端测试与 A11y](../frontend-testing-playwright-vitest/前端测试_Playwright_Vitest_A11y与国际化实战教程.html)。
>
> **权威官方文档**：[MDN HTML](https://developer.mozilla.org/zh-CN/docs/Web/HTML) · [MDN CSS](https://developer.mozilla.org/zh-CN/docs/Web/CSS) · [MDN JavaScript](https://developer.mozilla.org/zh-CN/docs/Web/JavaScript) · [javascript.info](https://zh.javascript.info/)

## 第一部分：HTML5 零基础入门（第 1–5 课）

### 第 1 课 第一个网页

#### 1. 跟着做 3 步

1. 桌面新建文件夹 `my-web`（用英文，别带空格）。
2. 在里面新建文本文档，改名叫 **`index.html`**（注意把末尾 `.txt` 删掉！）。
3. 复制下面左边代码粘进去，`Ctrl+S` 保存，**双击用 Chrome/Edge 打开**。

```html-demo
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>我的第一个网页</title>
</head>
<body>
  <h1>你好！这是我的第一个网页</h1>
  <p>我只写了十几行字，浏览器就自动把标题放大加粗了。</p>
  <button type="button">我是个按钮</button>
</body>
</html>
```

#### 2. 先认识这 5 行“骨架”（记住就行，不用背！）

| 标签 | 人话意思 | 好比什么 |
| :--- | :--- | :--- |
| `<!doctype html>` | 告诉浏览器：“我是现代 HTML5 网页” | 写在文档最顶上的声明 |
| `<html> ... </html>` | 整个网页的大袋子（`lang="zh-CN"` 中文 / `lang="en"` 英文） | 书的封面和封底 |
| `<head> ... </head>` | **不直接显示在正文里**的设置（标题、编码、手机缩放） | 快递盒上的标签 |
| `<body> ... </body>` | **真正给用户看的内容**（标题、文字、图、按钮） | 快递盒里的东西 |
| `<meta charset="utf-8" />` | 让中文不变成乱码 | 统一字典 |

#### 3. `head` 放设置，`body` 放内容

- **`<head>`**：不直接显示在正文里，放标题、编码、手机缩放等设置。
- **`<body>`**：真正给用户看的内容；本课里的 `<h1>`、`<p>`、`<button>` 都放在这里。

> **新手提醒**：凡是想让用户**在白纸页面里亲眼看到**的东西，一律放进 `<body> ... </body>` 里面；`<head>` 只放设置和引入资源，别把正文塞进去。

### 第 2 课 VS Code

**目标**：告别记事本！装好写代码神器 **VS Code**，学会 **5 个每天必用的动作**，写网页速度翻 10 倍。

#### 1. 准备 2 个工具（免费、官方）

| 工具 | 干嘛用 | 怎么装 |
| :--- | :--- | :--- |
| **VS Code** | 写网页的记事本加强版（自动补全、报错标红） | 官网搜 `code.visualstudio.com` 下载安装 |
| **Live Server 插件** | **改完一保存，浏览器自动刷新** | VS Code 左侧点方块图标 → 搜 `Live Server` → 安装 |

*(顺便装上中文语言包：搜 `Chinese (Simplified)` 点安装后重启；再装 `Prettier` 负责自动排版。注意名字正确拼写是 **VS Code**。)*

#### 2. 5 个每天必按的快捷键（练一遍就会）

| 操作 | 按键（Windows / Mac） | 干嘛用 |
| :--- | :--- | :--- |
| **一键生成网页骨架** | 输入 `!` 再按 `Tab` | 1 秒生成完整 `<!doctype html>...` |
| **自动排版对齐** | `Shift + Alt + F`（Mac：`Shift + Option + F`） | 代码乱成一团？按一下立刻整齐 |
| **注释 / 取消注释** | `Ctrl + /`（Mac：`Cmd + /`） | 临时藏起一行代码不删除 |
| **复制当前行** | `Shift + Alt + ↓` | 写相似列表/表格超快 |
| **打开浏览器调试** | `F12`（点左上角**小箭头**再点网页元素） | 指哪看哪！立刻看到它是什么标签 |

#### 3. 推荐免费插件清单（按需安装）

| 插件名 | 干嘛用 |
| :--- | :--- |
| **`Chinese (Simplified)`** | VS Code 中文界面语言包 |
| **`Live Server`** | 改完保存自动刷新浏览器（首选，替代老旧 `open in browser`） |
| **`Prettier`** | 一键自动格式化对齐代码 |
| **`Auto Rename Tag`** | 改开始标签 `<div>` 时自动同步改结束标签 `</div>` |
| **`CSS Peek`** | 按住 `Ctrl` 点 HTML 类名直接跳到对应 CSS 规则 |
| **`Code Spell Checker`** | 拼写检查，少犯英文变量/标签拼错低级坑 |
| **`HTML CSS Support`** | 写 HTML 的 `class` 时自动提示 CSS 样式名 |
| **`JavaScript (ES6) code snippets`** | 输入缩写快速补全 ES6 语法片段 |
| **`IntelliJ IDEA Keybindings`** | 在 VS Code 里沿用 IDEA 快捷键（按需） |
| **`ESLint`** | 自动标红 JavaScript 语法与规范问题 |
| **`One Dark Pro`** | 护眼又清晰的深色代码主题（装完记得点击「设置颜色主题」） |
| **`Lingma`（通义灵码）** | 阿里 AI 编程辅助插件（按需选装） |

#### 4. Emmet 速写神技（前身 Zen Coding，打几个字母按 `Tab` 秒变代码！）

| 输入缩写 + `Tab` | 生成结果 | 用途 |
| :--- | :--- | :--- |
| `!` | 完整 HTML5 文档骨架 | 新建页面 1 秒起步 |
| `div*3` | 3 个 `<div></div>` | `*` 批量复制 |
| `ul>li*3` | `<ul>` 里套 3 个 `<li>` | `>` 父子嵌套 |
| `div+p` | `<div>` 后面紧跟 `<p>` | `+` 兄弟并排 |
| `.demo` / `div.demo` / `#two` | `<div class="demo">` / `<div id="two">` | 快速带类名 / ID |
| `.demo$*3` | `demo1`、`demo2`、`demo3` | `$` 自动递增编号 |
| `w200` / `lh26`（CSS） | `width: 200px;` / `line-height: 26px;` | 写样式飞快 |

#### 5. 切图与取色辅助工具

- **`Snipaste`**（免费轻量）：`F1` 截图并测像素宽高 / 画箭头，`F3` 钉在屏幕最前面，悬停按 **`Alt`** 吸取颜色色号（按 **`Shift`** 切换 HEX/RGB 等取色模式，`Esc` 关闭）。
- **`Figma` / `PxCook`（像素大厨）**：现代团队首选 **Figma**；老项目 `.psd` 拖进 PxCook 新建 Web 项目即可测量（**开发面板**自动识别，识别不出时切到**设计面板**手动量尺寸与颜色）。
- *（老式切图常用 Adobe Photoshop：`Ctrl+R` 开标尺并右键改为像素，`Ctrl`+加/减缩放，按住空格抓手拖动，框选测尺寸；现已基本被 Figma / PxCook 取代。）*

#### 6. 保存 → 自动刷新最小闭环

1. 用 VS Code 打开 `my-web` 文件夹，新建 `demo.html`。
2. 输入 `!` 按 `Tab`，在 `<body>` 里写一行 `<h1>hello</h1>`，`Ctrl+S` 保存。
3. 在文件上**右键 → `Open with Live Server`**，浏览器自动打开 `http://127.0.0.1:5500/demo.html`。
4. 改字 → 按 `Ctrl+S` → **右边浏览器自己就变了！**

> **提示**：写代码阶段尽量用 `Live Server` 打开，不要直接双击 `file://`；后面图片、CSS、JS 和接口请求在 `http://` 下才和真实网站一致。
> **F12 调试小技巧**：
> - **`Ctrl + 滚轮`** 放大 F12 字号，**`Ctrl + 0`** 还原。
> - 左侧看 HTML 结构，右侧看 CSS 样式：**可以直接改数值（`↑`/`↓` 箭头或输入）并点颜色块调色**，刷新后恢复。
> - 右侧样式面板**一片空白** → 多半是类名写错或 CSS 文件路径引错。
> - 样式前面出现**黄色叹号** → 属性名或属性值拼写错误。
> - 改了代码还是旧的 → **`Ctrl + Shift + R`** 强刷（或在 `Network` 勾选 `Disable cache`）；图片/CSS 报红 → `Network` 筛选 `404`；看手机效果 → 点 `F12` 手机图标（`Ctrl + Shift + M`）。

### 第 3 课 最常用排版标签

**目标**：这一课最舒服——**不用背理论**，挨个看右边真实效果，点「改改看」亲自改字玩一遍！

#### 1. 标题 `<h1>` ~ `<h6>`（数字越小，字越大）

- `<h1>` 最大（通常一页只放 1 个主标题），`<h6>` 最小；**标题会自动加粗、独占一行**。

```html-demo
<h1>我是 H1 大标题（全页老大）</h1>
<h2>我是 H2 二级标题</h2>
<h3>我是 H3 三级标题</h3>
<h4>我是 H4 四级标题</h4>
<h5>我是 H5 五级标题</h5>
<h6>我是 H6 最小标题</h6>
```

#### 2. 段落 `<p>`、换行 `<br>`、分割线 `<hr>` 与注释 `<!-- -->`

- 直接在代码里按回车**不会换行**，浏览器会把多个空格/回车合成 1 个空格；要分段用 `<p>`，要强制换行用 `<br>`，要画一条横线用 `<hr>`，写给自己看的备注用 `<!-- 注释 -->`（**不会显示在网页里**）。

```html-demo
<!-- 这是 HTML 注释：网页里看不见，只给写代码的人看 -->
<p>这是第一段文字。我在代码里
换行了，但网页里还是连在一起。</p>
<p>想真换行？在这里加个 br：<br />看！我真的掉到下一行了。</p>
<hr />
<p>上面那条灰线就是 &lt;hr /&gt; 画出来的分割线。</p>
```

#### 3. 文字装饰：粗斜、下划线、删改、高亮

```html-demo
<p><strong>重点加粗（strong）</strong>，普通 <b>加粗（b）</b>。</p>
<p><em>强调斜体（em）</em>，普通 <i>斜体（i，常放图标）</i>。</p>
<p><u>下划线（u）</u>，<s>原价 99 元（s）</s>，现在只要 <mark>19.9 元（mark）</mark>！</p>
<p>价格改动：<del>¥199</del> <ins>¥99</ins>（del 删除 / ins 新增）。</p>
```

- **推荐语义替换**：加粗优先用 **`<strong>`**（替代 `<b>`），斜体优先用 **`<em>`**（替代 `<i>`），下划线/新增优先用 **`<ins>`**（替代 `<u>`），删除优先用 **`<del>`**（替代 `<s>`）。
- **过时提醒**：早年用的 **`<font>`** 标签已在 HTML5 废弃，改用 CSS 的 `color` 与 `font-size`。

#### 4. 小字、上下标、缩写、引号、拼音注音、时间与地址

```html-demo
<p>水的化学式：H<sub>2</sub>O；数学平方：x<sup>2</sup>。</p>
<p><small>附注小字（small）：最终解释权归示例站点所有。</small></p>
<p>把鼠标停在 <abbr title="HyperText Markup Language">HTML</abbr> 上试试（abbr 缩写提示）。</p>
<p>孔子说：<q>温故而知新</q>（q 自动加引号）。</p>
<p>拼音注音：<ruby>汉<rp>(</rp><rt>hàn</rt><rp>)</rp>字<rp>(</rp><rt>zì</rt><rp>)</rp></ruby>（ruby + rt）。</p>
<p>定义术语：<dfn>DOM</dfn> 是浏览器把网页拆成的元素树；编号：<data value="9801">商品 #9801</data>。</p>
<p>发布时间：<time datetime="2026-12-31">2026 年 12 月 31 日</time>（time 机器可读时间）。</p>
<address>联系我们：北京市朝阳区示例路 1 号 · hi@example.com（address 地址）</address>
```

#### 5. 列表：无序 `<ul>`、有序 `<ol>`（正序/倒序）、嵌套与说明列表 `<dl>`

- 记住固定搭档：**`<ul>` / `<ol>` 里面只直接放 `<li>`**；名词配解释用 **`<dl>` + `<dt>` + `<dd>`**。

```html-demo
<h3>购物清单（无序列表 ul + 嵌套）</h3>
<ul>
  <li>牛奶
    <ul>
      <li>纯牛奶</li>
      <li>酸奶</li>
    </ul>
  </li>
  <li>面包</li>
</ul>
<h3>做饭步骤（有序列表 ol，可用 type / start）</h3>
<ol type="A" start="1">
  <li>洗菜切菜</li>
  <li>热锅倒油</li>
  <li>翻炒出锅</li>
</ol>
<h3>倒计时榜单（ol 加 reversed 倒序）</h3>
<ol reversed start="3">
  <li>冠军：HTML5</li>
  <li>亚军：CSS3</li>
  <li>季军：JavaScript</li>
</ol>
<h3>名词解释（说明列表 dl / dt / dd）</h3>
<dl>
  <dt>HTML</dt>
  <dd>负责网页里有什么内容（骨架）。</dd>
  <dt>CSS</dt>
  <dd>负责网页长什么样子（皮肤）。</dd>
</dl>
```

- **列表常见样式属性**：
  - **`ul` 的符号（CSS `list-style-type`）**：`disc`（实心圆，默认）、`square`（实心方块）、`circle`（空心圆）。
  - **`ol` 的编号（`type`）**：`1`（数字）、`A` / `a`（大小写字母）、`I` / `i`（大小写罗马数字）。
  - **去掉列表圆点（做导航必备）**：写 CSS `li { list-style: none; }`。

#### 6. 引用、代码、键盘按键与程序输出

- `<pre>` 会**原样保留空格和换行**，常和 `<code>` 搭档放多行代码。

```html-demo
<blockquote>
  学前端最好的方式不是背标签，而是边写边看效果。
  <br /><cite>—— 学习笔记（cite 出处）</cite>
</blockquote>
<p>行内代码：用 <code>console.log("hi")</code> 打印文字。</p>
<p>快捷键：按 <kbd>Ctrl</kbd> + <kbd>S</kbd> 保存文件（kbd 按键）。</p>
<p>程序输出：<samp>保存成功，共 128 字节</samp>（samp 输出结果）。</p>
<p>公式变量：面积 = <var>a</var> × <var>b</var>（var 变量）。</p>
<pre><code>第 1 行：这里   有很多空格
第 2 行：换行也会原样保留！</code></pre>
```

#### 7. 图片 `<img>`、图文卡片 `<figure>`、图形 `<svg>` 与音视频

- **`<img>` 常用属性**：
  - **`src`**：图片在哪里。
  - **`alt`**：**图裂了或读屏软件读给视障朋友听的文字**（必须写！）。
  - **`title`**：鼠标悬停在图片上时显示的提示文字。
  - **`width` / `height`**：提前留好位子，页面不乱跳。
  - **`loading="lazy"`**：首屏以下图片可加 `loading="lazy"` 懒加载。
  - *（旧属性 `border` 已过时，给图片加边框改用 CSS `border`。）*

```html-demo
<figure>
  <img src="data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' width='260' height='110'%3E%3Crect width='260' height='110' rx='10' fill='%23dbeafe'/%3E%3Ccircle cx='56' cy='55' r='26' fill='%232563eb'/%3E%3Ctext x='96' y='50' font-size='16' fill='%230f172a' font-family='sans-serif'%3E%E9%A3%8E%E6%99%AF%E7%A4%BA%E4%BE%8B%E5%9B%BE%3C/text%3E%3Ctext x='96' y='74' font-size='12' fill='%23475569' font-family='sans-serif'%3Eimg + figure + figcaption%3C/text%3E%3C/svg%3E"
       alt="蓝色示例图片" title="悬停提示：这是一张示例图" width="260" height="110" loading="lazy" />
  <figcaption>图 1：用 figure + figcaption 给图片配图注</figcaption>
</figure>
<p><strong>图裂了时 alt 会救场：</strong><img src="missing.png" alt="（这里本来是一只小猫）" width="160" /></p>
<p><strong>内联 SVG 小图标：</strong>
  <svg width="28" height="28" viewBox="0 0 28 28" role="img" aria-label="笑脸图标" style="vertical-align:middle;">
    <circle cx="14" cy="14" r="12" fill="#facc15" stroke="#ca8a04" stroke-width="2" />
    <circle cx="10" cy="11" r="1.8" fill="#0f172a" />
    <circle cx="18" cy="11" r="1.8" fill="#0f172a" />
    <path d="M9 17c1.5 2.5 8.5 2.5 10 0" fill="none" stroke="#0f172a" stroke-width="2" stroke-linecap="round" />
  </svg>
  （放大缩小永远清晰不糊！）
</p>
```

- **音频 `<audio>` 与视频 `<video>`（支持多 `<source>` 格式回退）**：
  - **`src`**：音频/视频文件地址（音频常用 `mp3 / wav / ogg`，视频优先 **`mp4`**，辅以 `webm / ogg`）。
  - **`controls`**：显示播放 / 暂停 / 进度条控件。
  - **`loop`**：播完自动循环播放。
  - **`autoplay`**：自动播放（现代浏览器要求同时加 **`muted`** 静音才会生效）。
  - **`muted`**：默认静音播放。
  - **`preload`**：`auto`（预加载） / `none`（不预加载）；若设了 `autoplay` 会被忽略。
  - **`poster`**：`<video>` 加载前显示的封面图。
  - **`width` / `height`**：视频窗口宽高（像素）。

```html-demo
<p><strong>音频播放器（换成真实 .mp3 路径即可播放）：</strong></p>
<audio controls loop preload="none">
  <source src="./demo.mp3" type="audio/mpeg" />
  <source src="./demo.ogg" type="audio/ogg" />
  你的浏览器不支持 audio 标签。
</audio>
<p style="margin-top:8px;"><strong>视频播放器（多 source 从上往下匹配）：</strong></p>
<video controls width="280" height="100" poster="data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' width='280' height='100'%3E%3Crect width='280' height='100' fill='%230f172a'/%3E%3Cpolygon points='128,32 128,68 156,50' fill='%23ffffff'/%3E%3Ctext x='64' y='86' font-size='11' fill='%2394a3b8' font-family='sans-serif'%3E%E6%8D%A2%E6%88%90%E7%9C%9F%E5%AE%9E+.mp4+%E8%B7%AF%E5%BE%84%E5%8D%B3%E5%8F%AF%E6%92%AD%E6%94%BE%3C/text%3E%3C/svg%3E">
  <source src="./movie.mp4" type="video/mp4" />
  <source src="./movie.webm" type="video/webm" />
  你的浏览器不支持 video 标签。
</video>
```

- **视频格式兼容性速记**：现代浏览器（Chrome / Firefox / Edge / Safari / Opera）均支持 **MP4**（首选）；WebM/Ogg 可作备选；IE 已彻底退役无需兼容。
- **多尺寸图片 `<picture>`**：电脑/手机自动换图时用 `<picture><source media="(max-width:600px)" srcset="small.webp" /><img src="big.webp" alt="..." /></picture>`。

#### 8. 超链接 `<a>` 与路径口诀（解决 90% 的“图片裂了”！）

```html-demo
<p><a href="#bottom-note">点我跳到下面锚点（页内）</a></p>
<p><a href="https://developer.mozilla.org/zh-CN/" target="_blank" rel="noopener noreferrer">新标签页打开 MDN（安全写法）</a></p>
<p><a href="mailto:hi@example.com">发邮件联系</a> · <a href="tel:4001234567">拨打电话</a></p>
<hr />
<p id="bottom-note">你跳到了 #bottom-note 这里！</p>
```

- **超链接 `<a>` 常用属性**：
  - **`href`**：跳去哪里（网址 / 空链接 `#` / 同页锚点 `#marker` / 跨页锚点 `b.html#register` / `mailto:` / `tel:`）。
  - **`target`**：打开窗口位置：
    - `_self`：当前窗口打开（默认）。
    - `_blank`：新标签页打开。
    - `_parent`：父窗口打开（多用于 `iframe`）。
    - `_top`：最顶层窗口打开。
  - **`rel="noopener noreferrer"`**：配 `target="_blank"` 一起写，防止新开的陌生网页反向控制你原来的页面。
  - **锚点写法提醒**：在目标元素上直接加 **`id="marker"`**（现代 HTML5 标准，取代旧写法 `<a name="register">`）。
    - **同页跳转**：`<a href="#marker">跳到 B</a>` → `<h2 id="marker">B 位置</h2>`
    - **跨页跳转**：`a.html` 写 `<a href="b.html#register">去 B 页注册区</a>` → `b.html` 写 `<h2 id="register">注册位置</h2>`

```text
my-web/
├── index.html          ← 你现在写代码的文件
├── logo.png            ← 同级目录：./logo.png
├── images/
│   └── cat.webp        ← 下一级目录（/）：./images/cat.webp
└── pages/
    └── about.html      ← 在这里找 cat.webp：../images/cat.webp
```

- **`./`**：就在**当前文件夹**找；**`/`**：进入**下一级文件夹**；**`../`**：往**上一级文件夹**退一步再找。
- **禁写死 `C:\Users\...\cat.png`**：发给朋友或放服务器上绝对裂图！
- **文件名全小写英文 + 短横线**（`my-cat.webp`），别用中文和空格。

#### 9. 特殊字符（实体）速查表与通用属性

- 想在网页上直接写出 `<p>`、`©` 或连续多个空格，要用“替身写法”（**实体末尾必须带分号 `;`**！）。

| 显示效果 | 实体写法 | 说明 |
| :--- | :--- | :--- |
| 空格 | `&nbsp;` | 不换行空格（连续写多个可空多格） |
| `<` | `&lt;` | 小于号（less than，**别和 `&gt;` 写反！**） |
| `>` | `&gt;` | 大于号（greater than） |
| `"` | `&quot;` | 双引号 |
| `&` | `&amp;` | 和号 |
| `©` | `&copy;` | 版权符号 |
| `®` | `&reg;` | 注册商标 |
| `¥` | `&yen;` | 人民币 |
| `°` | `&deg;` | 摄氏度 / 角度 |
| `±` | `&plusmn;` | 正负号 |
| `×` / `÷` | `&times;` / `&divide;` | 乘号 / 除号 |
| `²` | `&sup2;` | 平方（上标 2） |

- 下面 3 个通用属性几乎可以加在**任意标签**上：
  - **`title`**：鼠标悬停时显示的小提示文字。
  - **`contenteditable="true"`**：让这段文字直接在网页上可编辑。
  - **`hidden`**：把元素藏起来不显示（不占位置，和表单的 `<input type="hidden">` 不是一回事，见下面单独说明）。

```html-demo
<p>不换行空格：你&nbsp;&nbsp;&nbsp;&nbsp;好（4 个 &amp;nbsp;）</p>
<p>打出尖括号：&lt;h1&gt;标题&lt;/h1&gt;（&amp;lt; 和 &amp;gt;）</p>
<p>常用符号：&copy; 版权 · &reg; 商标 · &yen; 99 · 26&deg;C · &plusmn;5 · 3&times;4&divide;2 · x&sup2;</p>
<hr />
<p title="我是鼠标悬停时才会出现的小提示！">把鼠标停在这句话上 1 秒试试（title 属性）</p>
<p contenteditable="true" style="background:#fef9c3;padding:6px 8px;border:1px dashed #ca8a04;border-radius:6px;">点我直接打字改内容！（contenteditable="true"）</p>
<p hidden>你看不见我，因为我带了 hidden 属性！</p>
```

- **`hidden` 隐藏控件（`<input type="hidden">`）**：见下面 **第 11 节「常用表单控件速查」**（这里先记住：通用 `hidden` 属性隐藏**任意标签**，`<input type="hidden">` 则是**表单专用隐藏控件**，看不见但会随表单一起提交）。

#### 10. 数据表格 `<table>`（结构、合并、`colgroup` 与细边框）

- 展示成绩单、价格表、课程表这种“有行有列的数据”。记住：**表格只放数据，绝不用来给整个网页排版！**

```html-demo
<style>
  table { border-collapse: collapse; width: 100%; font-size: 13px; }
  th, td { border: 1px solid #94a3b8; padding: 6px 8px; text-align: center; }
  thead th { background: #e2e8f0; }
  tfoot td { background: #f8fafc; font-weight: 700; }
</style>
<table>
  <caption><strong>月度学习与开支记录</strong></caption>
  <colgroup>
    <col span="2" style="background:#eff6ff;" />
    <col style="background:#fef9c3;" />
  </colgroup>
  <thead>
    <tr>
      <th scope="col">月份</th>
      <th scope="col">项目</th>
      <th scope="col">金额</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td rowspan="2">1 月<br />（rowspan="2"）</td>
      <td>买书</td>
      <td>¥100</td>
    </tr>
    <tr>
      <td>云笔记会员</td>
      <td>¥80</td>
    </tr>
    <tr>
      <td colspan="2"><strong>备注：colspan="2" 横跨两列</strong></td>
      <td>—</td>
    </tr>
  </tbody>
  <tfoot>
    <tr>
      <td colspan="2">合计（tfoot 表尾）</td>
      <td>¥180</td>
    </tr>
  </tfoot>
</table>
```

- **表格结构标签（建议按此顺序写）**：
  - **`<table>`**：整个表格。
  - **`<caption>`**：表格上方居中的标题。
  - **`<colgroup>` / `<col span="2">`**：按整列批量设置背景色或宽度。
  - **`<thead>`**：表头区域（内部必须包 `<tr>` 与加粗居中的 `<th>`）。
  - **`<tbody>`**：主体数据区域。
  - **`<tfoot>`**：表尾汇总区域。
  - *（HTML 规范顺序：`<caption>` → `<colgroup>` → `<thead>` → `<tbody>` → `<tfoot>`；旧 HTML4 中 `<tfoot>` 允许写在 `<tbody>` 前，现代统一放最后最清晰。）*
  - **`<tr>` / `<th>` / `<td>`**：一行 / 表头单元格（建议加 `scope="col"`） / 普通单元格。
- **合并单元格属性**：
  - **`colspan="2"`**：横着跨合并 2 列。
  - **`rowspan="2"`**：竖着跨合并 2 行。
- **现代细边框与对齐写法（替代旧 HTML4 属性）**：
  - **`border-collapse: collapse;`**：把双层粗框合并成干爽的单线细边框。
  - **`width`**：表格宽度用 CSS `width`（替代旧 HTML4 `width` 属性）。
  - **`padding`**：控制文字到边框的距离（替代旧属性 `cellpadding`）。
  - **`border-spacing`**：控制单元格之间的缝隙（替代旧属性 `cellspacing`）。
  - **`text-align` / `vertical-align`**：控制水平（`left / center / right`）与垂直（`top / middle / bottom / baseline`）对齐（替代旧属性 `align / valign / border="1"`）。

#### 11. 常用表单控件速查（`<form>` / `<input>` / `<label>` / `<select>` / `<textarea>` / `<fieldset>`）

- 收集用户输入并提交给服务器时使用（下面一个例子把常用控件一次看全，直接可点着玩！）：

```html-demo
<form method="post" action="result.html" style="font-size:13px;line-height:1.8;">
  <fieldset style="border:1px solid #94a3b8;border-radius:8px;padding:10px 12px;">
    <legend style="padding:0 6px;font-weight:700;">用户信息（fieldset + legend）</legend>

    <label for="u-name">姓名：</label>
    <input
      id="u-name"
      type="text"
      name="username"
      maxlength="20"
      placeholder="请输入姓名"
    />
    <br />

    <label for="u-pwd">密码：</label>
    <input
      id="u-pwd"
      type="password"
      name="pwd"
      placeholder="请输入密码"
    />
    <br />

    性别：
    <input id="g-m" type="radio" name="gender" value="m" checked />
    <label for="g-m">男</label>
    <input id="g-f" type="radio" name="gender" value="f" />
    <label for="g-f">女</label>
    <br />

    爱好：
    <input id="h-1" type="checkbox" name="hobby" value="html" checked />
    <label for="h-1">HTML</label>
    <input id="h-2" type="checkbox" name="hobby" value="css" />
    <label for="h-2">CSS</label>
    <br />

    <label for="u-city">城市：</label>
    <select id="u-city" name="city">
      <option value="bj" selected>北京</option>
      <option value="sh">上海</option>
      <option value="sz">深圳</option>
    </select>
    <br />

    <label for="u-bio">简介：</label><br />
    <textarea id="u-bio" name="bio" cols="32" rows="2" placeholder="多行文本域 textarea"></textarea>
    <br />

    只读（会提交）：<input type="text" name="role" value="学员" readonly style="width:70px;" />
    禁用（不提交）：<input type="text" name="ban" value="不可改" disabled style="width:70px;" />
    <input
      type="hidden"
      name="usercode"
      value="123"
    />
    <br />

    <label for="u-file">附件：</label>
    <input id="u-file" type="file" name="files" />
    <div style="margin-top:8px;">
      <input type="submit" value="提交" />
      <input type="reset" value="重填" />
      <input type="button" value="普通按钮（配 JS）" />
    </div>
  </fieldset>
</form>
```

- **`<form>` 核心属性**：
  - **`action`**：把表单数据发到哪个地址。
  - **`method`**：提交方式：
    - `get`（默认）：数据拼在网址后面（如 `?name=admin&pwd=admin`），**密码绝不能用 `get`**！
    - `post`：数据放在请求体里，不会出现在地址栏，日常表单提交优先用 `post`。
  - **`enctype="multipart/form-data"`**：表单里含 `<input type="file">` 上传文件时**必须**加这个属性。
- **`<input>` 全部 10 种常用 `type`**：
  - **`text`**：单行文本框（默认值）。
  - **`password`**：密码框（输入内容显示为圆点）。
  - **`checkbox`**：复选框（同一组 `name` 保持相同）。
  - **`radio`**：单选按钮（同一组 `name` 必须相同，并写上 `value`）。
  - **`submit`**：提交按钮（默认提交整个表单）。
  - **`reset`**：重置按钮（恢复初始默认值）。
  - **`button`**：普通按钮（默认无动作，配合 JS 使用）。
  - **`image`**：图片按钮（`<input type="image" src="login.gif" alt="登录" />`）。
  - **`file`**：文件选择框（记得给 `<form>` 加 `enctype="multipart/form-data"`）。
  - **`hidden`**：**隐藏控件**（页面上看不见、不占位置，但随表单照常提交 `name=value`）。
- **`<input>` 常用控制属性**：
  - **`name`**：提交给服务器时的字段名（**不写 `name` 不会提交**）。
  - **`value`**：初始值（`radio` 必写，`hidden` 存放隐藏值）。
  - **`size`**：初始可见宽度（`text/password` 按字符数计；现代推荐改用 CSS `width`）。
  - **`maxlength`**：`text/password` 允许输入的最大字符数。
  - **`checked`**：`radio/checkbox` 默认选中。
  - **`readonly`**：只读（用户不能改，但**会随表单提交**）。
  - **`disabled`**：禁用（用户不能改，且**不会随表单提交**）。
- **其他常用表单标签**：
  - **`<label for="id">`**：绑定控件的 `id`——点击文字就能自动聚焦输入框/勾选项，体验更好。
  - **`<select>` + `<option>`**：下拉选择框（`<option selected>` 默认选中；加 `size="行数"` / `multiple` 支持多选）。
  - **`<textarea cols="列" rows="行">`**：多行文本域。
  - **`<fieldset>` + `<legend>`**：带边框的表单分组与分组标题。

> **`hidden` 安全提醒**：`<input type="hidden">` 只是**视觉上不显示**，并不是加密！任何人在网页上按 **F12** 都能看到并修改 `value`。**绝不要**把密码、密钥、商品价格或管理员标志放进隐藏控件里，后端必须自己重新校验。

#### 12. 本课标签速查表

| 类别 | 标签 | 一句话作用 | 默认显示 |
| :--- | :--- | :--- | :--- |
| 标题 | `<h1>` ~ `<h6>` | 一级到六级标题（一页只留 1 个 `<h1>`） | 块级 |
| 正文 / 注释 | `<p>` / `<br>` / `<hr>` / `<!-- -->` | 段落 / 换行 / 横线 / 隐藏注释 | `<p>` `<hr>` 块级 |
| 装饰 | `<strong>` `<em>` `<u>` `<s>` `<mark>` | 重点加粗 / 强调斜体 / 下划线 / 删除线 / 黄底高亮 | 行内 |
| 修订 | `<del>` `<ins>` `<small>` `<sub>` `<sup>` | 删除 / 新增 / 小字附注 / 下标 / 上标 | 行内 |
| 语义 | `<abbr>` `<q>` `<ruby><rt>` `<dfn>` `<time>` | 缩写提示 / 短引号 / 拼音注音 / 术语 / 时间 | 行内 |
| 列表 | `<ul>` `<ol>` `<li>` / `<dl>` `<dt>` `<dd>` | 圆点 / 编号（支持 `reversed`） / 名词解释列表 | 块级 |
| 代码 | `<blockquote>` `<cite>` `<code>` `<pre>` `<kbd>` `<samp>` | 引用 / 出处 / 代码 / 保留空格换行 / 按键 / 输出 | `blockquote` `pre` 块级 |
| 媒体 | `<img>` `<figure>` `<figcaption>` `<svg>` `<video>` `<audio>` | 图片 / 图注容器 / 矢量图标 / 视频 / 音频 | 多为行内块 / 块级 |
| 链接 | `<a href target rel>` | 跳页面 / 锚点 / 邮件 / 电话 | 行内 |
| 表格 | `<table>` `<caption>` `<colgroup>` `<thead>` `<tbody>` `<tfoot>` `<tr>` `<th>` `<td>` | 二维数据表（支持 `colspan` / `rowspan` / 细边框） | 表格块 |
| 隐藏控件 | `<input type="hidden">` | 表单里看不见、但会随表单一起提交的字段 | 不显示 |
| 表单 | `<form>` `<input>` `<label>` `<select>` `<option>` `<textarea>` `<fieldset>` `<legend>` | 收集用户输入并提交（含 10 种 `type`、`readonly`/`disabled`、`enctype`） | 混合 |
| 盒子 | `<div>` / `<span>` | 无样式纯容器（下一课专门讲透！） | 块级 / 行内 |

> **新手小误区**：很多人想做“空几格缩进”就拼命敲空格，浏览器其实只认 1 个！间距和美化统一留给本课**第二部分（CSS）**去管。

### 第 4 课 `<div>` 盒子与 HTML5 语义化骨架

**一句话**：`<div>`（Division 的缩写，意思是“分区”）本身**没有任何默认样子**，就像搬家用的透明纸箱——**把相关内容装在一起，方便以后整体上色、加边框、改大小、排成卡片！**

#### 1. 裸 `<div>` vs 把东西“装进纸箱”

- 没加样式时，`<div>` 只会让内容**独占一行**；一旦给它加边框和背景（后面学 CSS），你立刻就能看清它是一个真正的盒子！

```html-demo
<div>我是裸 div 1（没加样式，只是独占一行）</div>
<div>我是裸 div 2</div>

<div style="margin-top:10px;padding:12px;border:2px solid #2563eb;border-radius:10px;background:#eff6ff;width:240px;">
  <h3 style="margin:0 0 6px;">课程卡片</h3>
  <p style="margin:0 0 8px;">标题 + 介绍 + 按钮，全装进同一个 div 里！</p>
  <button type="button">开始学习</button>
</div>
```

#### 2. 大盒子套小盒子（所有漂亮网页都是这样搭出来的）

- 打开任何网站（淘宝、B 站、博客），在脑海里画框：**整个页面就是一个大 `<div>`，里面再一层层套小 `<div>`。**

```html-demo
<div style="border:2px solid #0f172a;padding:8px;border-radius:8px;background:#f8fafc;">
  <div style="background:#fee2e2;padding:6px;border-radius:4px;margin-bottom:6px;">
    顶部大盒子（Logo + 导航）
  </div>
  <div style="display:flex;gap:6px;margin-bottom:6px;">
    <div style="flex:2;background:#dbeafe;padding:10px;border-radius:4px;">左边内容盒子</div>
    <div style="flex:1;background:#dcfce7;padding:10px;border-radius:4px;">右边栏盒子</div>
  </div>
  <div style="background:#e2e8f0;padding:6px;border-radius:4px;">底部盒子（版权信息）</div>
</div>
```

#### 3. `<div>` 和 `<span>` 怎么区分？（一眼看懂）

```html-demo
<div style="background:#fef3c7;border:1px solid #d97706;padding:4px 8px;">
  我是 div：一整个方块，霸道独占一行
</div>
<p>一句话里只想给<span style="background:#fde68a;color:#b45309;font-weight:700;padding:0 4px;">这四个字</span>换颜色，就用 span（不换行！）。</p>
```

#### 4. 升级版 `<div>`：HTML5 语义化骨架（自带用途门牌）

**一句话**：以前网页全是 `<div>`（好比整栋大楼所有房间门牌都写“房间”）；HTML5 提供了**自带用途门牌**的标签，让人、读屏器和搜索引擎都能一眼分清哪块是页头、哪块是正文。

```html-demo
<header style="background:#fee2e2;padding:6px 10px;border-radius:6px;">header（页头 / Logo）</header>
<nav style="background:#ffedd5;padding:6px 10px;margin-top:5px;border-radius:6px;">nav（导航栏：首页 · 文章 · 关于）</nav>
<div style="display:flex;gap:6px;margin-top:5px;">
  <main style="flex:2;background:#dbeafe;padding:8px 10px;border-radius:6px;">
    <strong>main（唯一主内容）</strong>
    <article style="background:#eff6ff;padding:6px;margin-top:5px;border:1px solid #93c5fd;border-radius:4px;">article（独立文章）</article>
  </main>
  <aside style="flex:1;background:#dcfce7;padding:8px 10px;border-radius:6px;">aside（侧边栏）</aside>
</div>
<footer style="background:#f1f5f9;padding:6px 10px;margin-top:5px;border-radius:6px;">footer（页脚 / 版权）</footer>
```

- **常见语义标签（各司其职）**：
  - **`<header>`**：页头 / Logo。
  - **`<nav>`**：导航栏。
  - **`<main>`**：全页唯一主内容区。
  - **`<article>`**：独立文章 / 卡片。
  - **`<aside>`**：侧边栏。
  - **`<footer>`**：页脚 / 版权信息。

#### 5. 新手用 `<div>` 的 4 条黄金规则

1. **纯粹为了分组打包/排版** → 放心用 `<div>`（比如把卡片的图、标题、按钮包在一起，或加个外层居中盒子），不用强迫症全换成 `<section>`！
2. **有明确用途的大区域** → 优先换成上面的语义标签（`<header>` / `<nav>` / `<main>` / `<article>` / `<aside>` / `<footer>`）。
3. **绝对别拿 `<div onclick="...">` 假装按钮！** 按钮用 `<button>`，跳页面用 `<a href>`——否则按键盘 `Tab` 键根本点不到它。
4. **`<p>` 里别塞 `<div>`！** `<p>` 只能装文字和行内元素，塞进 `<div>`/`<ul>`/`<h2>` 会被浏览器强行拆开导致样式乱掉。

<!-- WIDGET:html5_semantic_lab -->

### 第 5 课 块级 / 行内 / 行内块（3 个彩色方块一眼看懂！）

**目标**：这是新手排布局前最关键的一课——**为什么有的标签自己占一行，有的能并排，有的调宽高没用？** 看右边彩色边框秒懂！

```html-demo
<div style="background:#fee2e2;border:2px solid #dc2626;padding:6px;margin-bottom:6px;width:220px;">
  块级 block（div / p / h1）<br />独占一行，能调宽高
</div>
<div style="background:#fee2e2;border:2px solid #dc2626;padding:6px;margin-bottom:10px;width:220px;">
  下一个块级自动掉到新行
</div>

<span style="background:#dbeafe;border:2px solid #2563eb;padding:2px 6px;width:300px;">行内 span（调 width 无效）</span>
<span style="background:#dbeafe;border:2px solid #2563eb;padding:2px 6px;">并排挤在一起</span>

<div style="margin-top:12px;">
  <button type="button" style="background:#dcfce7;border:2px solid #16a34a;width:130px;height:40px;">行内块 1</button>
  <button type="button" style="background:#dcfce7;border:2px solid #16a34a;width:130px;height:40px;">行内块 2</button>
</div>
```

| 显示模式（3 种） | 代表标签 | 能不能并排？ | 能不能设宽高？ | 一句话记忆 |
| :--- | :--- | :--- | :--- | :--- |
| **`block`（块级）** | `div`、`p`、`h1–h6`、`ul`、`li`、`section` | **不能**（霸道独占一行） | **能** | 像**一摞砖头**，一块占一行 |
| **`inline`（行内）** | `span`、`a`、`strong`、`em` | **能**（从左到右排） | **不能**（内容多大它多大） | 像**一行文字**，顺着流 |
| **`inline-block`（行内块）** | `img`、`button`、`input` | **能** | **能** | **结合两者优点**，又排排坐又能改大小 |

> **嵌套铁律 & 常见误区**：
> - **文字类块级标签不能套块级元素**：例如 `<p>`、`<h1>`–`<h6>` 里面**绝不能放 `<div>`**（浏览器会强行把 `<p>` 提前闭合！）；
> - **行内元素只放文本或其他行内元素**：`<span>` 等不要包 `<div>`（HTML5 特例：`<a>` 可以包整张卡片）；
> - 早年笔记只讲块级和行内两种，漏了 **`inline-block`**（另外表格单元格 `<td>` 默认其实是 `table-cell`，不是 `inline-block`）；
> - 相邻行内 / 行内块之间会出现一条小缝隙，是因为 HTML 代码里的换行/空格被当成了一个空格。

#### 用 CSS `display` 切换 6 种显示模式（直接看效果！）

```html-demo
<style>
  body { margin: 12px; font-family: system-ui, sans-serif; font-size: 12.5px; }
  .d-block { display: block; background: #dcfce7; padding: 5px 8px; margin-bottom: 6px; border-radius: 4px; }
  .d-inline { display: inline; background: #dbeafe; padding: 2px 6px; border-radius: 4px; }
  .d-ib { display: inline-block; width: 115px; height: 34px; line-height: 34px; text-align: center; background: #fee2e2; margin: 8px 4px 8px 0; border-radius: 4px; }
  .d-none { display: none; }
  .d-flex { display: flex; justify-content: space-between; gap: 6px; margin-bottom: 6px; }
  .d-flex div, .d-grid div { background: #fef3c7; padding: 5px 8px; border-radius: 4px; text-align: center; }
  .d-grid { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 6px; }
</style>
<span class="d-block">span → display: block（独占一行）</span>
<div class="d-inline">div → inline 1</div>
<div class="d-inline">div → inline 2</div>
<br />
<div class="d-ib">inline-block 1</div>
<div class="d-ib">inline-block 2</div>
<div class="d-none">display: none（你看不见我！）</div>
<div class="d-flex"><div>Flex 1</div><div>Flex 2</div><div>Flex 3</div></div>
<div class="d-grid"><div>Grid 1</div><div>Grid 2</div><div>Grid 3</div></div>
```

*(上面 `flex` 和 `grid` 的进阶用法将在后面的第三、四部分细讲，第 8 课继续展开 `display` 切换技巧。)*

> **延伸阅读（已归入对应专课，不重复讲）**：无障碍（A11y）见 [前端测试与 A11y](../frontend-testing-playwright-vitest/前端测试_Playwright_Vitest_A11y与国际化实战教程.html)；脚本加载（`defer / async`）、防 XSS / `iframe sandbox` 与浏览器渲染流水线（DOM / CSSOM / Layout / Paint）见本书**第六–十二部分（JavaScript 核心，第 31–79 课）**。

## 第二部分：CSS 引入、盒模型与层叠真相（第 6–11 课）

### 第 6 课 `【零基础必修】` 先让页面变好看：CSS 引入、选择器全家桶与第一眼样式

#### ① 先跑通：给 HTML 穿上一件衣服

HTML 负责“页面上有什么”，CSS（Cascading Style Sheets，层叠样式表）负责“它长什么样”。就像装修房子：HTML 是墙和家具，CSS 是颜色、灯光、尺寸与间距。

CSS 有三种引入方式：

| 写法 | 放在哪里 | 适合场景 | 注意 |
| --- | --- | --- | --- |
| 外部样式表 | `<link rel="stylesheet" href="style.css">` | 真实项目首选 | 路径错一点就完全不生效 |
| 内部样式表 | `<head>` 里的 `<style>…</style>` | 单文件小练习、离线演示 | 页面多了会越来越难维护 |
| 行内样式 | `style="color:red"` | 临时调试或 JS 动态计算 | 优先级高，滥用后很难覆盖 |

三种最常用的选择器：

- `p { ... }`：标签选择器，选中所有 `<p>`；
- `.note { ... }`：类选择器，选中 `class="note"` 的元素，可复用；
- `#hero { ... }`：ID 选择器，选中 `id="hero"` 的唯一元素。

#### ② 改改看：选择器与第一眼样式

```html-demo
<style>
  body { margin: 16px; font-family: system-ui, sans-serif; }
  p { color: #475569; }
  .note { color: #2563eb; font-weight: 700; }
  #hero { padding: 12px; background: #0f172a; color: #fff; border-radius: 8px; }
</style>
<p>标签选择器：所有段落默认灰色。</p>
<p class="note">类选择器：同一类样式可以复用。</p>
<p id="hero">ID 选择器：给唯一的重点区域上深色底。</p>
```

```html-demo
<style>
  body { margin: 16px; font-family: system-ui, sans-serif; }
  .card {
    width: 220px;
    height: 96px;
    padding: 14px;
    color: #fff;
    background: #2563eb;
    border: 4px solid #93c5fd;
    border-radius: 12px;
  }
</style>
<div class="card">颜色、背景、边框、宽高，一眼就能看见。</div>
```

#### ③ 组合选择器（选“谁里面的谁”、“谁旁边的谁”）

- **`,`**（并集选择器）：同时选中多个元素（`h3, .tag`）。
- **空格**（后代选择器）：选中里面的**所有**后代，不管隔几层（`.box p`）。
- **`>`**（子代选择器）：只选中**直接第一层**亲儿子（`.box > p`）。
- **`+`**（相邻兄弟选择器）：只选中**紧挨在后面那一个**兄弟（`h3 + p`）。
- **`~`**（通用兄弟选择器）：选中后面**所有同级**兄弟（`h3 ~ span`）。

```html-demo
<style>
  body { margin: 14px; font-family: system-ui, sans-serif; font-size: 13px; }
  .box > p { color: #2563eb; font-weight: 700; }   /* 只变蓝直接子元素 p */
  .box p { margin: 4px 0; }                        /* 所有后代 p 都有间距 */
  .title, .badge { background: #fef3c7; padding: 2px 6px; border-radius: 4px; } /* 并集 */
  .title + p { border-left: 3px solid #16a34a; padding-left: 8px; } /* 紧跟的 1 个 p */
  .title ~ span { color: #e11d48; margin-right: 6px; } /* 后面所有同级 span */
</style>
<div class="box">
  <span class="title">标题（.title）</span>
  <p>我紧跟在标题后面（子代 + 相邻兄弟）</p>
  <div><p>我是孙子元素 p（只吃后代，不吃 > 子代）</p></div>
  <span class="badge">同级标签 A</span>
  <span>同级标签 B</span>
</div>
```

#### ④ 属性选择器（按 HTML 属性挑人）

- **`[attr]`**：带有这个属性就选中（`[data-hot]`）。
- **`[attr="val"]`**：属性值**完全等于** `val`（`input[type="email"]`）。
- **`[attr^="val"]`**：属性值**开头**是 `val`（`a[href^="https"]`）。
- **`[attr$="val"]`**：属性值**结尾**是 `val`（`a[href$=".pdf"]`）。
- **`[attr*="val"]`**：属性值**包含** `val`（`a[href*="doc"]`）。

```html-demo
<style>
  body { margin: 14px; font-family: system-ui, sans-serif; font-size: 13px; }
  input[type="text"] { border: 2px solid #94a3b8; padding: 4px 8px; border-radius: 6px; }
  input[type="email"] { border: 2px solid #2563eb; padding: 4px 8px; border-radius: 6px; }
  a[href^="https"] { color: #059669; font-weight: 700; }
  a[href$=".pdf"]::after { content: " [PDF]"; color: #dc2626; font-size: 11px; }
  [data-hot] { background: #fee2e2; color: #b91c1c; padding: 2px 6px; border-radius: 999px; font-size: 12px; }
</style>
<p><input type="text" placeholder="普通文本" /> <input type="email" placeholder="邮箱框（蓝边）" /></p>
<p><a href="https://example.com">安全外链</a> · <a href="./guide.pdf">下载手册</a> · <span data-hot="1">热门</span></p>
```

#### ⑤ 常用伪类（状态与位置，直接悬停/点击试试！）

- **`:hover`**：鼠标悬停上去时。
- **`:focus`**：输入框或按钮获得焦点时。
- **`:active`**：鼠标正按下去的那一瞬间。
- **`:checked`**：单选/复选框被勾选时。
- **`:first-child` / `:last-child`**：父元素里的第一个 / 最后一个孩子。
- **`:nth-child(even)`**：偶数行（隔行变色超方便！）。
- **`:not(.disabled)`**：排除掉带 `.disabled` 的元素。

```html-demo
<style>
  body { margin: 14px; font-family: system-ui, sans-serif; font-size: 13px; }
  .btn { padding: 6px 14px; border: 0; border-radius: 8px; background: #2563eb; color: #fff; cursor: pointer; }
  .btn:hover { background: #1d4ed8; }
  .btn:active { transform: scale(0.96); }
  input:focus { outline: 2px solid #f59e0b; border-color: #f59e0b; }
  ul { list-style: none; padding: 0; margin: 10px 0 0; }
  li { padding: 5px 8px; border-radius: 4px; }
  li:nth-child(even) { background: #f1f5f9; }
  li:first-child { font-weight: 700; color: #2563eb; }
  li:not(.skip):hover { background: #dbeafe; }
  .skip { color: #94a3b8; }
</style>
<button type="button" class="btn">悬停 / 按下我</button>
<input type="text" placeholder="点我触发 :focus" style="padding:5px 8px;margin-left:8px;border:1px solid #cbd5e1;border-radius:6px;" />
<ul>
  <li>第 1 项（:first-child 蓝字加粗）</li>
  <li>第 2 项（:nth-child(even) 灰底）</li>
  <li class="skip">第 3 项（带 .skip，被 :not 排除）</li>
  <li>第 4 项（偶数行 + 悬停变蓝）</li>
</ul>
```

#### ⑥ 伪元素（双冒号 `::`，给元素“凭空加装饰”）

- **`::before` / `::after`**：在内容前面 / 后面插入小图标、徽标或装饰线（**必须写 `content: ""`** 才会出现！）。
- **`::placeholder`**：设置输入框里灰色的提示字颜色。
- **`::selection`**：设置鼠标选中文字时的高亮底色（选中下面文字试试！）。

```html-demo
<style>
  body { margin: 14px; font-family: system-ui, sans-serif; font-size: 13px; }
  .tag::before { content: "★ "; color: #f59e0b; }
  .tag::after { content: " NEW"; font-size: 10px; background: #e11d48; color: #fff; padding: 1px 5px; border-radius: 4px; margin-left: 4px; }
  input::placeholder { color: #e11d48; font-style: italic; }
  p::selection { background: #fde047; color: #0f172a; }
</style>
<p class="tag">现代 CSS 伪元素</p>
<p><input type="text" placeholder="我是 ::placeholder 改色的提示字" style="padding:5px 8px;border:1px solid #cbd5e1;border-radius:6px;width:240px;" /></p>
<p>用鼠标拖选这一行文字，看看 <strong>::selection</strong> 黄色选中底色！</p>
```

#### ⑦ 选择器一页速查表

| 类型 | 写法示例 | 选中谁 |
| :--- | :--- | :--- |
| 通配符 | `*` | 页面上所有元素 |
| 标签 / 类 / ID | `p` / `.note` / `#hero` | 指定标签 / 同类元素 / 唯一 ID 元素 |
| 组合 | `a, b` / `a b` / `a > b` / `a + b` / `a ~ b` | 并集 / 后代 / 直接子代 / 相邻兄弟 / 后续兄弟 |
| 属性 | `[type="email"]` / `[href^="https"]` / `[href$=".pdf"]` | 精确等于 / 开头匹配 / 结尾匹配 |
| 伪类 | `:hover` / `:focus` / `:nth-child(even)` / `:not(.skip)` | 悬停 / 聚焦 / 偶数子项 / 排除指定类 |
| 伪元素 | `::before` / `::after` / `::placeholder` / `::selection` | 前后装饰 / 提示文字 / 选中文本高亮 |

*(进阶现代伪类 `:is()` / `:where()` / `:has()` 见第 25 课，权重计算规则见第 9 课。)*

#### ⑧ 预期效果

- 第一张卡里，普通段落是灰色，`.note` 变蓝加粗，`#hero` 出现深色底、白字与圆角；
- 第二张卡里，蓝色方块的外框、内边距、圆角和 `220 × 96` 的盒子尺寸都能直接观察。

#### ⑨ 新手两个真坑

- **样式没生效**：先看 `<link>` 的相对路径是否正确，再看选择器是否漏了点 `.` 或井号 `#`。
- **同一元素颜色被谁覆盖**：先查选择器权重，再看谁写在后面；不要一上来就堆 `!important`。

#### ⑩ 10 秒自检

能说出“标签、`.class`、`#id`、组合（`>`/`+`/`~`）、属性（`[type=...]`）、伪类（`:hover`）与伪元素（`::before`）分别选中谁”，并独立写出一条包含颜色、背景、边框、宽高的规则，就过关。

### 第 7 课 `【零基础必修】` 一切皆盒子：彻底搞懂 `box-sizing: border-box`

#### ① 痛点 / 画面感

你一定遇到过这种抓狂瞬间：「我明明写了两个 `width: 50%` 的卡片并排，为什么第二张掉到下一行去了？」

把网页上的每个按钮、图片、段落都想象成一个**快递纸箱**：

- 最里面是**货物**（`content`）
- 防撞泡沫是**内边距**（`padding`）
- 纸箱壁厚是**边框**（`border`）
- 箱子之间的走廊是**外边距**（`margin`）

默认模式下，浏览器算宽度**只算货物不算纸箱壁和泡沫**，一加 `padding` 就会变胖撑破整行。

#### ② 最小可跑步骤（1-2-3）

1. 新建文件 `box-demo.html`，完整复制下方代码粘进去并保存。
2. 双击 `box-demo.html`，用 Chrome 或 Edge 打开。
3. 肉眼对比上下两个方框的总宽度。

```html-demo
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>盒模型对比实验</title>
<style>
  /* ★ 所有现代项目第一行必写重置：连伪元素 ::before / ::after 也统一 */
  *, *::before, *::after { box-sizing: border-box; }

  body { margin: 24px; font-family: system-ui, sans-serif; color: #1e293b; }

  .box {
    width: 240px;
    padding: 20px;
    border: 4px solid #2563eb;
    margin-bottom: 16px;      /* 外边距控制两个箱子之间的走廊 */
    background: #eff6ff;
  }

  /* 反例：故意还原为旧默认 content-box，肉眼立刻看到它变胖了 48px */
  .box-old {
    box-sizing: content-box;
    border-color: #dc2626;
    background: #fef2f2;
  }
</style>
</head>
<body>
  <div class="box">border-box：总宽严格 240px</div>
  <div class="box box-old">content-box：实际撑到 288px！</div>
</body>
</html>
```

#### ③ 预期效果 / 输出

- 浏览器里会出现上下两个圆角直角方框：
  - **上面的蓝框**（`border-box`）：总宽度稳稳停在 **`240px`**，文字在里面安静居中留白。
  - **下面的红框**（`content-box`）：明明也写了 `width: 240px`，但肉眼明显比蓝框**向右多凸出一大截（`48px`）**，实际总宽被撑到了 `288px`！

#### ④ 新手报错现场（先避开这两个坑）

- **坑 1：两个 `width: 50%` 卡片加了 `padding` 后换行掉下来**
  原因就是忘了在 CSS 第一行写 `*, *::before, *::after { box-sizing: border-box; }`。加上后心算宽度永远零误差。
- **坑 2：上下两个盒子分别写了 `margin-bottom: 20px` 和 `margin-top: 30px`，间距却不是 `50px` 而是 `30px`！**
  这就是「外边距折叠（Margin Collapse）」。布局内部间距优先用父容器 **`gap`**，或统一只写单方向 `margin-bottom`。

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 工程规范（选读）</summary>

| 属性 | 默认 `content-box` 计算方式 | 现代 `border-box` 计算方式 |
| --- | --- | --- |
| `width: 200px` | 仅指货物宽度（不含泡沫与纸箱壁） | **最终总宽度**（货物 + 内边距 + 边框） |
| 再加 `padding: 20px; border: 2px solid` | 实际占用 `200 + 40 + 4 = 244px` | 实际占用仍是 **`200px`**，内容区自动缩为 `156px` |
| 两张 `width: 50%` 卡片加内边距 | 总宽超过 `100%`，立刻换行爆掉 | 总宽严格等于 `100%`，心算零出错 |

**外边距折叠补充**：父子元素之间，若父容器没有 `border` 或 `padding`，子元素的 `margin-top` 会「顶穿」父容器。

**DevTools 排错**：按 `F12` → 选中元素 → 点右侧 **Computed（计算样式）**，最上方会画出蓝/绿/黄/橙四色盒模型图，悬停数字就能实时高亮 `content / padding / border / margin`。

**小练习与答案**：把一个 `300px` 宽的卡片加 `16px` 内边距和 `2px` 边框，在 `box-sizing: border-box` 下内容区还剩多少？答案：`300 - 16*2 - 2*2 = 264px`（可在 DevTools Computed 蓝色区直接核验）。

**CSS 渲染管线与样式文件组织结构**：

```text
HTML + CSS -> DOM + CSSOM -> Render Tree
           -> Layout(几何计算) -> Paint(绘制) -> Composite(合成)
```

- **三大基础规则**：**层叠（Cascade）**决定同属性冲突谁赢；**优先级（Specificity）** `!important > 内联 > #id > .class/属性/伪类 > 元素`；**盒模型**全局统一 `*, *::before, *::after { box-sizing: border-box; }`。

```text
styles/
├── tokens.css           # CSS 变量：颜色、间距、字号、圆角、暗色主题
├── reset.css            # 最小化重置默认边距与 box-sizing
├── layout.css           # 页面级 Grid / Flex 骨架
└── components.css       # 按钮、卡片、表单组件样式
```

</details>

### 第 8 课 `【零基础必修】` 用 `display` 切换布局身份：块、行内、弹性与网格

这一课只从 CSS 视角看 `display`：同一个 `<div>` 或 `<span>`，换一个值就能换一种排布身份。标签的默认行为、语义和无障碍基础见 [HTML5 零基础入门](../html-css-js-foundation/HTML_CSS_JS_零基础到实战教程.html)，这里不再重复铺开。

| `display` 值 | 排布结果 | 什么时候用 |
| --- | --- | --- |
| `block` | 独占一行，宽高与上下间距生效 | 页面区块、卡片外层 |
| `inline` | 跟着文字走，宽高通常不生效 | 文内高亮词、链接 |
| `inline-block` | 能并排，也能设置宽高 | 旧式小标签、图文混排 |
| `flex` | 变成一维弹性容器 | 导航、工具栏、横向卡片 |
| `grid` | 变成二维网格容器 | 多列卡片墙、整页骨架 |
| `none` | 从布局与无障碍树中移除 | 隐藏不需要展示的区域 |

```html-demo
<style>
  body { margin: 16px; font-family: system-ui, sans-serif; }
  .box { padding: 8px 12px; margin: 6px 0; background: #dbeafe; border-radius: 8px; }
  .row { display: flex; gap: 8px; padding: 10px; background: #f1f5f9; }
  .row > * { padding: 8px 12px; background: #2563eb; color: #fff; border-radius: 8px; }
  .hide { display: none; }
</style>
<div class="box">block：默认独占一行</div>
<span class="box">inline：宽高不听使唤</span>
<span class="box" style="display:inline-block;width:150px">inline-block：能定宽</span>
<div class="row">
  <span>flex 子项 A</span><span>flex 子项 B</span><span class="hide">你看不见我</span>
</div>
```

**一眼看懂**：`display` 改的是“这个盒子怎样参与父级布局”，不是给盒子涂颜色。看到元素不并排、宽高无效或消失，先查 `display`，再查尺寸与间距。

**常见真坑**：把 `display: none` 当成“隐身但保留位置”。它不占位、不可聚焦，也会从无障碍树中消失；只是视觉上藏起来、仍要让读屏和键盘访问时，应使用合适的语义隐藏方案，而不是一律 `none`。

**10 秒自检**：能在同一份 HTML 里把同一个元素依次改成 `block`、`inline-block`、`flex`、`grid`、`none`，并说出每次布局发生了什么变化。

### 第 9 课 `【零基础必修】` 选择器权重（Specificity）与 `!important` 戒断指南

#### ① 痛点 / 画面感

两条 CSS 规则同时给同一个按钮涂颜色，到底听谁的？把它想成**扑克牌比大小**：内联 `style=""` 是王牌，`#id` 是 A，`.class / :hover / [attr]` 是 K，标签 `div / p` 是 2。先比最高档谁多，同分再看「谁写在后面」。

#### ② 最小可跑步骤（1-2-3）

1. 新建 `specificity-demo.html`，复制下面代码并保存。
2. 双击用浏览器打开，看两个按钮分别是什么颜色。
3. 打开 `F12 → Styles`，观察 `.btn` 的蓝色背景是如何被划掉的。

```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>选择器权重与 @layer</title>
<style>
  /* 现代神技：@layer 显式声明层级，靠前的层权重永远低于靠后的层 */
  @layer reset, base, components, utilities;

  @layer base {
    /* 虽然这里写了 #nav .link，但在 base 层里，会被后面的 components 层轻松覆盖 */
    #nav .link { color: #64748b; }
  }

  @layer components {
    .btn {
      display: inline-flex;
      padding: 8px 16px;
      border-radius: 8px;
      border: none;
      background: #2563eb;
      color: #fff;
      cursor: pointer;
    }
    .btn-danger { background: #dc2626; } /* 同权重 (0,1,0)，写在后面赢！ */
  }

  /* 反例演示：不要写成 body div.wrap ul li a.link，以后改样式得抄更长一串 */
  /* 正确做法：直接给目标加语义化类名，例如 .nav-link */
</style>
</head>
<body>
  <button class="btn">主按钮</button>
  <button class="btn btn-danger">危险按钮（靠源码顺序覆盖）</button>
</body>
</html>
```

#### ③ 预期效果 / 输出

- 页面上会出现两个圆角白字按钮：**左边「主按钮」是蓝色**，**右边「危险按钮」是红色**。
- 在 `F12 → Styles` 中点选右边的红色按钮，能看到 `.btn-danger` 的红色压住了 `.btn` 的蓝色（因为权重同为 `(0, 1, 0)`，后写的赢）。

#### ④ 新手报错现场（权重战争）

- **坑 1：写不动就猛加 `!important`** — 今天用它救活一个按钮，下周改暗黑模式就得叠 `#id` + `!important`，三个月后没人敢动这段 CSS。先在 `Styles` 面板找「哪条规则划掉了我的样式」。
- **坑 2：习惯用 `#header .btn` 写样式** — 1 个 `#id` 的威力压过 100 个 `.class`，后续组件换肤极难覆盖。主力全用单层扁平 `.class`。

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 工程规范（选读）</summary>

用三元组 `(A, B, C)` 精确计算权重：
- **A 位**：ID 选择器（`#header`）个数；
- **B 位**：类（`.btn`）、属性（`[disabled]`）、伪类（`:hover`、`:focus`）个数；
- **C 位**：元素标签（`div`、`a`）和伪元素（`::before`）个数。

注意：**位与位之间不进位！** `(0, 100, 0)` 也打不过 `(1, 0, 0)`。

| 选择器写法 | 权重 `(A, B, C)` | 胜负评价 |
| --- | --- | --- |
| `div p span` | `(0, 0, 3)` | 弱，容易被任何类覆盖 |
| `.btn` | `(0, 1, 0)` | **推荐主力**，扁平好维护 |
| `.card .btn:hover` | `(0, 3, 0)` | 适中，注意尽量别叠超过 3 层 |
| `#app .card .btn` | `(1, 2, 0)` | 过重，后续换主题/改状态极难覆盖 |
| `style="color: red"` | 内联样式 | 几乎无敌，只留给 JS 动态计算坐标 |
| `color: red !important` | 核武器 | **慎用！** 只有无障碍/工具类兜底才考虑 |

**小练习与答案**：`.nav a.active` `(0, 2, 1)` 与 `#nav a` `(1, 0, 1)` 哪个权重高？`#nav a` 获胜（A 位 `1 > 0`），这就是老手几乎不用 `#id` 写样式的原因。

</details>

### 第 10 课 `【零基础必修】` 颜色、字体排印与相对单位（`px / rem / em / % / dvh`）

> **大白话类比**：`px` 是**钢尺刻死**的 1 厘米；`rem` 是**全屋共享的字号基准**（改一个根字号，全站文字等比放大）；`100dvh` 则是**会跟着手机地址栏自动伸缩的弹性卷尺**。

#### 1. 常用单位速查与选型

| 单位 | 参考基准 | 推荐用途 | 常见误区 |
| --- | --- | --- | --- |
| `px` | 逻辑像素 | `1px` 细边框、圆角、图标固定尺寸 | 把所有字号写死 `px` 会阻碍系统大字号缩放 |
| `rem` | 根元素 `<html>` 字号（默认 `16px`） | 字号、全局间距、区块内边距 | `1.5rem = 24px`，心算只需乘 `16` |
| `em` | 当前元素（或父元素）字号 | 按钮内边距 `0.5em 1em`（随按钮字号等比变大） | 多层嵌套 `font-size: 0.8em` 会越乘越小 |
| `%` | 父容器对应尺寸 | 弹性宽度、`width: 100%` | 高度写 `height: 100%` 需父级有确定高度 |
| `dvh` | 手机动态可视高度 | 整屏 Hero、全屏登录页 | 写 `100vh` 在手机 Safari 会被地址栏顶出滚动条 |

#### 2. 现代排印与颜色实用代码

```css
/* 基准字体排印：舒适阅读的 3 个黄金参数 */
:root {
  --text-main: #0f172a;                 /* 避免纯黑 #000，深石板灰更护眼 */
  --text-muted: #475569;                /* 次要文字，保证对比度 >= 4.5:1 */
  --brand-hsl: 221 83% 53%;             /* HSL 把色相/饱和度/亮度拆开，调悬停态超方便 */
  --brand: hsl(var(--brand-hsl));
  --brand-hover: hsl(221 83% 45%);      /* 只把亮度降 8%，立刻得到协调的按压色 */
}

body {
  margin: 0;
  font-family: system-ui, -apple-system, "Segoe UI", "PingFang SC", sans-serif;
  font-size: 1rem;                      /* 跟随浏览器设置，默认 16px */
  line-height: 1.65;                    /* 中文正文 1.6~1.8 最透气 */
  color: var(--text-main);
}

.article {
  max-width: 65ch;                      /* 1ch ≈ 字符 '0' 宽，锁定每行舒适阅读长度 */
  margin-inline: auto;
  padding: 1.5rem;
}

.hero-screen {
  min-height: 100vh;                    /* 旧浏览器回退 */
  min-height: 100dvh;                   /* ★ 现代手机自动贴合真实可视高度 */
  display: grid;
  place-items: center;
}

.btn-primary {
  font-size: 1rem;
  padding: 0.6em 1.2em;                 /* 用 em：字号改成 1.25rem 时按钮会自动等比放大 */
  background: var(--brand);
  color: #fff;
  border-radius: 0.5rem;
}
.btn-primary:hover { background: var(--brand-hover); }
```

> **避坑提醒**：很多初学者给 `<html>` 写 `font-size: 62.5%` 假装 `1rem = 10px`，但在部分第三方组件库里会把所有默认 `1rem` 组件瞬间缩小到 62.5%！现代浏览器直接用默认 `16px` 基准 + CSS 变量（如 `--space-4: 1rem`）反而更稳。另外，**正文最小别小于 `14px`**（移动端输入框建议 `≥ 16px`，避免 iOS Safari 点击聚焦时强行自动放大页面）。

<details>
<summary>小练习：把 `.hero-screen` 的 `min-height: 100dvh` 改成 `height: 100dvh`，内容变多时会怎样？</summary>
写死 `height: 100dvh` 会导致内容超出屏幕时溢出或被裁切；用 `min-height: 100dvh` 既能在内容少时铺满整屏，又能在内容多时自然向下撑开滚动。
</details>

### 第 11 课 `【零基础必修】` 定位五态（`static / relative / absolute / fixed / sticky`）与 `z-index` 层叠上下文

> **大白话类比**：网页里的元素默认像书页上的段落（`static`）。`relative` 是**原地留坑、微调姿势**；`absolute` 是**撕下来贴在最近的定位父卡片角上**；`fixed` 是**钉在屏幕玻璃上的悬浮按钮**；`sticky` 是**滚到顶就自动磁吸住的便签条**。

| `position` 值 | 是否脱离文档流 | 定位参考系 | 典型实战场景 |
| --- | --- | --- | --- |
| `static` | 否 | 正常排版 | 所有元素默认值（`top/left/z-index` 无效） |
| `relative` | 否（占位保留） | 自身原位置 | 当 `absolute` 子元素的定位锚点 |
| `absolute` | 是（不占位） | **最近非 `static` 祖先** | 卡片右上角角标、下拉菜单、关闭按钮 |
| `fixed` | 是 | 浏览器视口（除非祖先有 `transform/filter`） | 底部 Tab 栏、回到顶部按钮、全屏遮罩 |
| `sticky` | 否 | 最近滚动容器 | 吸顶导航栏、长表格冻结表头、字母索引 |

#### 可直接运行的角标 + 吸顶 + 安全区代码

```html-demo
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>定位五态与层叠上下文</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 0; font-family: system-ui, sans-serif; min-height: 180vh; }

  /* 父容器避免 overflow: hidden，改用 overflow-x: clip，sticky 才不会失效！ */
  .page { overflow-x: clip; }

  /* 1) sticky 吸顶导航栏 */
  .topbar {
    position: sticky;
    top: 0;
    z-index: 20;
    padding: 12px 16px;
    background: rgba(255, 255, 255, 0.92);
    backdrop-filter: blur(8px);
    border-bottom: 1px solid #e2e8f0;
  }

  /* 2) relative + absolute 贴角徽章 */
  .product-card {
    position: relative;           /* ★ 定位锚点 */
    width: 240px;
    margin: 24px;
    padding: 20px;
    border: 1px solid #cbd5e1;
    border-radius: 12px;
    background: #fff;
  }
  .hot-badge {
    position: absolute;           /* 相对 .product-card 四边定位 */
    top: -10px;
    right: -10px;
    padding: 4px 10px;
    border-radius: 999px;
    background: #ef4444;
    color: #fff;
    font-size: 12px;
  }

  /* 3) fixed 底部操作条 + 刘海屏/小黑条安全区适配 */
  .bottom-bar {
    position: fixed;
    left: 0;
    right: 0;
    bottom: 0;
    z-index: 30;
    padding: 12px 16px calc(12px + env(safe-area-inset-bottom));
    background: #0f172a;
    color: #fff;
    text-align: center;
  }
</style>
</head>
<body class="page">
  <header class="topbar">我是 sticky 吸顶导航栏（往下滚动试试）</header>
  <article class="product-card">
    <span class="hot-badge">HOT</span>
    <h4>机械键盘</h4>
    <p>右上角徽章靠 relative + absolute 精准贴角。</p>
  </article>
  <footer class="bottom-bar">fixed 底部栏（已适配 iPhone 底部安全区）</footer>
</body>
</html>
```

#### 彻底破解 `z-index: 99999` 依然被挡住的层叠上下文真相

> **避坑提醒**：`z-index` 不是全局绝对高度！一旦某个父容器设置了 `opacity < 1`、`transform`、`filter`、`position: relative + z-index` 或 **`isolation: isolate`**，它就会创建独立的**层叠上下文（Stacking Context）**。打个比方：**爸爸的 `z-index` 只有 `1`，就算儿子写 `z-index: 99999`，也永远打不过隔壁 `z-index: 2` 的叔叔！**

- **工程规范**：用 CSS 变量统一管理层叠层级，例如 `--z-sticky: 20; --z-dropdown: 40; --z-modal: 60; --z-toast: 80;`，杜绝满屏 `999999` 的军备竞赛；在组件内部用 `isolation: isolate;` 把内部角标/遮罩关在独立小盒子里，绝不污染外部页面。
- **注意 `fixed` 陷阱**：如果祖先元素有 `transform: translateY(0)` 或 `filter: blur(...)`，里面的 `position: fixed` 会瞬间退化成相对那个祖先定位！弹窗（Modal）通常应该挂载在 `<body>` 末尾。

<details>
<summary>小练习：为什么 `position: sticky; top: 0;` 有时候完全不吸顶？按顺序检查哪 3 点？</summary>
① 有没有忘记写触发阈值（`top: 0` 等）？② 任意祖先元素是否设置了 `overflow: hidden / auto / scroll`（横向防溢出请改用 `overflow-x: clip`）？③ 父容器高度是否比子元素还矮（sticky 只在自己的直接父容器范围内滑动）？
</details>

## 第三部分：Flexbox 一维弹性布局（第 12–16 课）

### 第 12 课 `【核心必学】` Flexbox 核心心法：先分清“主轴”与“交叉轴”

> **大白话类比**：Flexbox 就像**一串穿在竹签上的糖葫芦**。竹签方向叫**主轴（Main Axis）**，垂直于竹签的方向叫**交叉轴（Cross Axis）**。默认 `flex-direction: row`（竹签横着放），改成 `column`（竹签竖着放），两条轴线立刻互换 90°。

记住两句口诀，Flex 永远不晕：
- **`justify-content`** 管**主轴**怎么分布（`flex-start` / `center` / `flex-end` / `space-between` / `space-evenly`）；
- **`align-items`** 管**交叉轴**怎么对齐（`stretch` 默认拉满 / `center` / `flex-start` / `flex-end` / `baseline`）。

| `flex-direction` | 主轴（`justify-content` 方向） | 交叉轴（`align-items` 方向） |
| --- | --- | --- |
| `row`（默认） | 水平从左到右 → | 垂直从上到下 ↓ |
| `column` | 垂直从上到下 ↓ | 水平从左到右 → |
| `row-reverse` | 水平从右到左 ← | 垂直从上到下 ↓ |

#### 可直接运行的万能居中与双轴切换代码

```html-demo
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>Flexbox 主轴与交叉轴</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 24px; font-family: system-ui, sans-serif; display: grid; gap: 16px; }

  /* 1) 万能水平垂直居中（3 行封神） */
  .center-box {
    display: flex;
    justify-content: center;      /* 主轴居中 */
    align-items: center;          /* 交叉轴居中 */
    height: 120px;
    border: 2px dashed #3b82f6;
    border-radius: 10px;
    background: #eff6ff;
  }

  /* 2) 横向排布：两端对齐 + 垂直居中 */
  .toolbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 12px 16px;
    background: #f1f5f9;
    border-radius: 10px;
  }

  /* 3) 竖向排布：改成 column 后，justify-content 管上下，align-items 管左右！ */
  .card-vertical {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    align-items: flex-start;      /* 子按钮保持自身宽度，不被默认 stretch 拉成整行 */
    height: 160px;
    width: 240px;
    padding: 16px;
    border: 1px solid #cbd5e1;
    border-radius: 12px;
  }
</style>
</head>
<body>
  <div class="center-box">我永远在正中央！</div>
  <div class="toolbar"><strong>标题</strong><button>操作</button></div>
  <div class="card-vertical">
    <p>按钮贴底且保持自然宽度</p>
    <button>立即查看</button>
  </div>
</body>
</html>
```

> **避坑提醒**：当你写了 `flex-direction: column` 后还想让内部按钮“靠右”或“别被拉伸”，**不要调 `justify-content`**——此时主轴已经变成竖直方向，水平对齐得改 **`align-items: flex-end`**，或者只给那个子项写 **`align-self: flex-end`**！另外，`align-items: baseline` 非常实用，能让不同字号的标题和价格数字底线完美平齐。

<details>
<summary>小练习：为什么 `align-items: center` 有时候看起来“没生效”？</summary>
先检查父容器有没有多余的交叉轴高度！如果父容器高度刚好等于文字行高，子元素就已经占满高度了，自然看不出“居中”效果。在 DevTools 点击元素旁的 `flex` 小徽章就能一眼看到容器边界。
</details>

### 第 13 课 `【核心必学】` `gap` 间距与 `flex-wrap` 自动换行

早期写标签栏或商品列表时，通常要写 `.tag { margin-right: 8px; margin-bottom: 8px; }` 再补 `.tag:last-child { margin-right: 0; }`，一旦换行最右边依然歪掉。

现代 Flexbox 原生支持 **`gap`**（可写 `gap: 12px` 或 `gap: 16px 8px` 分别控制行距与列距），**只在元素之间留空，首尾干干净净**。

```html-demo
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>gap 与 flex-wrap 标签云</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 24px; font-family: system-ui, sans-serif; }

  .tag-cloud {
    display: flex;
    flex-wrap: wrap;              /* ★ 放不下时自动折行，默认 nowrap 会强行挤压 */
    gap: 10px 8px;                /* 行间距 10px，列间距 8px */
    align-content: flex-start;    /* 多行整体贴顶排列，不拉散行间空隙 */
    max-width: 360px;
    padding: 16px;
    border: 1px dashed #64748b;
    border-radius: 12px;
  }

  .tag {
    padding: 6px 12px;
    border-radius: 999px;
    background: #e0f2fe;
    color: #0369a1;
    font-size: 14px;
    white-space: nowrap;          /* 单个标签文字不要在内部断行 */
  }
</style>
</head>
<body>
  <div class="tag-cloud">
    <span class="tag">HTML5</span>
    <span class="tag">CSS Flexbox</span>
    <span class="tag">CSS Grid</span>
    <span class="tag">Container Queries</span>
    <span class="tag">响应式布局</span>
    <span class="tag">60fps 动效</span>
  </div>
</body>
</html>
```

#### 分清 `align-items` vs `align-content`

- **`align-items`**：管**单行内**各个元素彼此怎么对齐（例如高矮不一的按钮居中对齐）。
- **`align-content`**：只有开启 `flex-wrap: wrap` 产生**多行**且容器有富余高度时才生效，它管“这好几行作为一个整体”是贴顶、居中还是撑开分布。

> **避坑提醒**：`gap` 在早年的 iOS 14.0 以前 Safari 的 Flexbox 中不支持（Grid 早支持），如今主流版本已全面支持。如果你的产品必须兼容极老内嵌 WebView，才需回退到负 margin 方案；否则直接用 `gap`。

<details>
<summary>小练习：如果去掉 `.tag-cloud` 的 `flex-wrap: wrap`，同时给每个 `.tag` 加 `flex-shrink: 0` 会发生什么？</summary>
标签既不换行也不肯缩小，会直接捅破 `360px` 的虚线框造成横向溢出！这恰好适合用来做手机端可左右滑动的胶囊菜单（再配合 `overflow-x: auto;`）。
</details>

### 第 14 课 `【核心必学】` 彻底搞懂 `flex: 1` 与 `min-width: 0` 防文字撑爆神坑。

> **大白话类比**：`flex` 是三个开关的缩写——**`flex-grow`（有富余空间时抢几份）**、**`flex-shrink`（空间不够时缩几份）**、**`flex-basis`（分配前的理想初始宽度）**。

记住最常用的 4 种简写，覆盖 95% 业务场景：

| 写法 | 等价展开 | 大白话含义 | 典型用途 |
| --- | --- | --- | --- |
| `flex: 1` | `1 1 0%` | 忽略自身内容宽度，平分剩余空间 | 左侧固定侧边栏 + 右侧自适应主区、等宽三列 |
| `flex: auto` | `1 1 auto` | 先按内容宽度算，有多余再均分 | 文字长短不一的标签按钮组 |
| `flex: none` | `0 0 auto` | 死活不放大也不缩小，锁死本尺寸 | 图标、头像、固定宽度按钮 |
| `flex: 0 0 240px` | `0 0 240px` | 强制锁死精确 `240px` | 桌面端固定左侧导航栏 |

#### 20 年老前端实用保命技：`min-width: 0`

当你给右侧主内容区设了 `flex: 1`，里面却放了一段很长的英文 URL、`white-space: nowrap` 省略号标题或 `<pre><code>` 代码块时，**页面会莫名出现横向爆屏滚动条**！原因：Flex 子项默认 **`min-width: auto`**，浏览器规定“子项再怎么缩，也不能比它里面最长的不可换行单词更窄”。

```html-demo
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>flex: 1 与 min-width: 0 实战</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 24px; font-family: system-ui, sans-serif; }

  .layout {
    display: flex;
    gap: 16px;
    max-width: 560px;
    padding: 12px;
    border: 2px solid #0f172a;
    border-radius: 12px;
  }

  .sidebar {
    flex: 0 0 120px;              /* 锁死 120px 不放大不缩小 */
    padding: 12px;
    background: #dbeafe;
    border-radius: 8px;
  }

  .main {
    flex: 1;                      /* 自动吃满剩余宽度 */
    min-width: 0;                 /* 解除默认 min-width: auto 限制，防止内容撑破 */
  }

  .ellipsis-title {
    margin: 0 0 8px;
    overflow: hidden;
    text-overflow: ellipsis;      /* 只有父级 min-width: 0，省略号才会触发！ */
    white-space: nowrap;
  }

  .long-url {
    margin: 0;
    overflow-wrap: anywhere;      /* 长网址强制换行，绝不撑破卡片 */
    color: #475569;
    font-size: 13px;
  }
</style>
</head>
<body>
  <div class="layout">
    <aside class="sidebar">侧栏 120px</aside>
    <main class="main">
      <h4 class="ellipsis-title">这是一条非常非常非常非常长的文章标题用于测试省略号</h4>
      <p class="long-url">https://example.com/very/long/path/without/any/spaces/aaaaaaaaaaaaaaaaaaaaaaaa</p>
    </main>
  </div>
</body>
</html>
```

> **避坑提醒**：`flex-direction: column` 竖直排版遇到内部 `<pre>` 或滚动列表撑爆高度时，对应要把 **`min-width: 0` 换成 `min-height: 0`**！这是写全屏后台双栏滚动区域时最常遇到的隐蔽 Bug。

<details>
<summary>小练习：为什么 `flex: 1` 让两个兄弟容器严格等宽，而 `flex: auto` 会一个宽一个窄？</summary>
因为 `flex: 1` 把 `flex-basis` 设成了 `0%`，浏览器直接把整个容器宽度 1:1 切分；而 `flex: auto` 先按各自文字长度分配初始宽，只平分“多出来的空白”。
</details>

### 第 15 课 `【核心必学】` 导航栏、底部操作栏与 `margin-left: auto` 推右神技

> **大白话类比**：在 Flex 容器里，`margin: auto` 像一块**贪吃海绵**，会把那个方向上所有剩余的空白一口气吸干，从而把元素精准顶到另一端。

以前做顶栏「左侧 Logo + 中间 3 个菜单 + 右侧登录/主题按钮」，初学者常常多包好几层 `<div>` 再用 `justify-content: space-between`。

无需多层嵌套！直接给「想开始靠右的那个元素」加一句 **`margin-left: auto;`**（逻辑属性写法 **`margin-inline-start: auto;`**），代码瞬间少一半嵌套。

```html-demo
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>Flex 导航栏与 margin-left: auto</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 0; font-family: system-ui, sans-serif; background: #f8fafc; }

  .navbar {
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 12px 24px;
    background: #fff;
    border-bottom: 1px solid #e2e8f0;
  }
  .logo { font-weight: 700; font-size: 18px; color: #0f172a; text-decoration: none; }
  .nav-link { color: #475569; text-decoration: none; font-size: 14px; }

  /* ★ 关键一行：吃光左侧所有剩余空白，把后面元素一起推到最右 */
  .nav-actions { margin-left: auto; display: flex; gap: 8px; }

  /* 进阶：同一招在竖向卡片里实现“底部按钮永远齐平” */
  .card {
    display: flex;
    flex-direction: column;
    width: 260px;
    min-height: 200px;
    margin: 24px;
    padding: 16px;
    background: #fff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
  }
  .card-cta {
    margin-top: auto;             /* ★ 吃光上方空白，永远贴住卡片底部 */
    align-self: flex-start;
    padding: 8px 14px;
    border-radius: 8px;
    background: #2563eb;
    color: #fff;
    text-decoration: none;
  }
</style>
</head>
<body>
  <header class="navbar">
    <a class="logo" href="#">ZeroToJob</a>
    <a class="nav-link" href="#">课程</a>
    <a class="nav-link" href="#">练习</a>
    <div class="nav-actions">
      <button>切换主题</button>
      <button>登录</button>
    </div>
  </header>

  <article class="card">
    <h4>标题长短不一也没关系</h4>
    <p>底部按钮会靠 margin-top: auto 自动贴齐底线。</p>
    <a class="card-cta" href="#">开始学习</a>
  </article>
</body>
</html>
```

> **避坑提醒**：在手机窄屏下（如 `375px`），导航栏按钮一多会挤压 Logo 导致文字竖着折行。给 `.logo` 和按钮加上 **`white-space: nowrap; flex-shrink: 0;`**，或在窄屏用 `@media` 收起次要文字菜单。

<details>
<summary>小练习：如果在一排 4 个项目里，给第 2 个加 `margin-left: auto` 且给第 4 个加 `margin-left: auto`，会出现什么效果？</summary>
两块“海绵”会平分整行的剩余空白：第 1 个贴左，第 2、3 个偏中间，第 4 个贴右。用这个原理就能轻松实现“左侧图标 + 居中标题 + 右侧按钮”的三段式栏位。
</details>

### 第 16 课 `【核心必学】` 互动演练——Flexbox & CSS Grid 实时排布演练台

光看概念不如亲手拨动参数！下方演练台内置了零依赖实时预览，建议你带着下面 **4 个实验任务** 逐一拖动测试，把“主轴/交叉轴、换行、`gap`、自适应网格”刻进肌肉记忆：

<!-- WIDGET:css_layout_lab -->

#### 动手实验清单（边拖边观察变化）

1. **体验主轴切换**：在 Flexbox 模式下把方向从 `row` 切成 `column`，观察原本管左右的 `justify-content` 是否立刻变成了管上下。
2. **验证 `flex-wrap`**：把卡片数量增加或把宽度拉窄，对比 `nowrap`（挤成瘦条）与 `wrap`（优雅折行）的差异。
3. **感受 `gap` 的整洁**：拖动 `gap` 滑块从 `0px` 到 `24px`，注意最外圈贴边始终对齐，不会在容器边缘凭空多出一圈边距。
4. **对比 Flex 与 Grid**：切换到 Grid 模式，把最小列宽调成 `180px` 左右，慢慢拖动视口/列宽，感受最后一行在 Flex `wrap`（可能留出参差空缺）和 Grid `auto-fit`（列线笔直对齐）上的本质区别。

> **小提示**：看完演练台后，建议你随便打开浏览器按下 F12 → 在 Elements 面板点击带 `flex` 或 `grid` 标志的小胶囊，**真实网页的轴线与轨道辅助线**会直接浮现在画面上，排错效率翻十倍。

<details>
<summary>自检：什么场景下把演练台切成 Flex 更合适，什么场景切 Grid？</summary>
如果元素只需要沿“一条线”流动（比如顶部按钮栏、标签云、表单单行），Flex 最直观；如果希望“第 1 行和第 2 行的卡片左右边缘严格对齐在同一条竖线上”，Grid 天生胜出。
</details>

## 第四部分：CSS Grid 二维网格布局（第 17–21 课）

### 第 17 课 `【核心必学】` 什么时候用 Flex，什么时候用 Grid？

> **大白话类比**：**Flexbox 是“内容推着排”的一维糖葫芦串**，元素宽多少就占多少；**CSS Grid 是“先画好格子再摆货”的二维棋盘**，横纵两条线同时锁死对齐！

新手常犯的错误是学了 Grid 就想把全站每个按钮都写成 Grid，或者学了 Flex 死活不肯碰 Grid。推荐做法是 **“页面大骨架用 Grid，局部组件用 Flex”**，按场景组合使用。

| 对比维度 | Flexbox（一维） | CSS Grid（二维） |
| --- | --- | --- |
| 控制方向 | 一次只管一条轴（行 **或** 列） | 同时精确控制 **行和列** |
| 尺寸主导权 | 内容主导（各自宽度可灵活伸缩） | 布局主导（先定义列宽轨道 `fr / minmax`） |
| 适合场景 | 导航栏、按钮组、标签云、表单行、单列卡片内部 | 整页后台骨架、商品卡片墙、Bento 仪表盘、日历 |
| 最后一行不足时 | 靠 `flex: 1` 会被拉伸得和上面宽窄不一 | 严格贴合上方列轨道，绝不歪斜 |

#### 可直接运行的“Grid 骨架 + Flex 内部”组合示范

```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>Grid 搭骨架 + Flex 排组件</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 0; font-family: system-ui, sans-serif; }

  /* 宏观二维骨架：用 Grid */
  .app-shell {
    display: grid;
    grid-template-columns: 200px 1fr;   /* 左 200px 固定，右 1fr 吃满剩余 */
    grid-template-rows: 56px 1fr;       /* 顶栏 56px，内容区自动铺满 */
    min-height: 100dvh;
  }

  /* 顶栏是一条线：内部用 Flex */
  .app-header {
    grid-column: 1 / -1;                /* 横跨所有列（第 1 条线到最后 1 条线） */
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 0 20px;
    background: #0f172a;
    color: #fff;
  }
  .app-header .spacer { margin-left: auto; }

  .app-side { padding: 16px; background: #f1f5f9; border-right: 1px solid #e2e8f0; }
  .app-main { padding: 20px; min-width: 0; } /* Grid 子项同样加 min-width: 0 防撑爆！ */
</style>
</head>
<body>
  <div class="app-shell">
    <header class="app-header">
      <strong>控制台</strong>
      <span class="spacer">管理员</span>
    </header>
    <aside class="app-side">左侧导航</aside>
    <main class="app-main">主内容区（Grid 管宏观，Flex 管顶栏）</main>
  </div>
</body>
</html>
```

> **避坑提醒**：`fr`（fraction 剩余份数）和 `%` 不一样！如果你写 `grid-template-columns: 50% 50%; gap: 20px;`，总宽会变成 **`100% + 20px`** 直接横向溢出；改写 **`1fr 1fr`** 会先扣掉 `20px` 的 `gap`，再把剩余空间完美平分。

<details>
<summary>小练习：为什么给 `main` 也写上 `min-width: 0`？</summary>
CSS Grid 的 `1fr` 等价于 `minmax(auto, 1fr)`，如果里面放了超长 `<pre>` 代码块同样会把轨道撑宽。加上 `min-width: 0`（或把轨道写成 `minmax(0, 1fr)`）就能彻底封死横向溢出。
</details>

### 第 18 课 `【核心必学】` 1 行代码实现零媒体查询响应式卡片墙。

过去要让一个商品列表在桌面显示 4 列、平板显示 2 列、手机显示 1 列，你得写 3 个 `@media` 媒体查询还要手动调百分比宽度。CSS Grid 只用一行就能让浏览器**自动根据容器宽度计算能塞几列**：

```css
.cards-grid {
  display: grid;
  /* 每张卡最窄 240px，宽屏自动增加列数并按 1fr 平分剩余宽度 */
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 16px;
}
```

#### `auto-fit` vs `auto-fill` 到底有什么区别？

假设容器宽 `1000px`，但此刻**只有 2 张卡片**：
- **`auto-fit`（卡片墙首选）**：会把多余的空白列折叠成 `0`，让现有 2 张卡片各自放大拉伸，把 `1000px` 整行填满；
- **`auto-fill`（保持等宽空槽）**：依然保留看不见的空列位置，现有 2 张卡片保持 `240px` 左右靠左整齐排列，不会突然变胖成巨无霸。

#### 防极窄屏爆屏升级版：`min(260px, 100%)`

```html-demo
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>零媒体查询响应式卡片墙</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 16px; font-family: system-ui, sans-serif; background: #f8fafc; }

  .cards-grid {
    display: grid;
    /* ★ 终极防爆写法：如果手机比 260px 还窄，自动退化成 100%，绝不横溢 */
    grid-template-columns: repeat(auto-fit, minmax(min(260px, 100%), 1fr));
    gap: 16px;
  }

  .card {
    padding: 20px;
    background: #fff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
  }
  .card h4 { margin: 0 0 8px; }
  .card p { margin: 0; color: #475569; font-size: 14px; }
</style>
</head>
<body>
  <section class="cards-grid">
    <article class="card"><h4>卡片 1</h4><p>拉动窗口宽度，观察列数自动变化。</p></article>
    <article class="card"><h4>卡片 2</h4><p>零 @media 媒体查询实现自适应。</p></article>
    <article class="card"><h4>卡片 3</h4><p>间距靠 gap 自动管理，边缘整齐。</p></article>
    <article class="card"><h4>卡片 4</h4><p>手机端自动收拢成单列全宽。</p></article>
  </section>
</body>
</html>
```

> **避坑提醒**：如果在 320px 超窄屏设备上给容器加了 `padding: 24px`（实际可用宽只剩 `272px`），而你写的是 `minmax(300px, 1fr)`，就会爆出 28px 横向滚动条！记住用 **`minmax(min(260px, 100%), 1fr)`** 这道保险锁。

<details>
<summary>小练习：把上方代码里的 `auto-fit` 改成 `auto-fill`，并删掉 2 张卡片（只留 2 张），在桌面宽屏下对比差别。</summary>
`auto-fit` 会把剩下的 2 张卡片横向铺满整屏；`auto-fill` 会让这 2 张卡片乖乖待在左半边，右侧留下两个隐形空列位置，非常适合搜索结果页或商品筛选列表。
</details>

### 第 19 课 `【核心必学】` 跨行跨列（`grid-column: span 2`）与 Bento 便当盒布局

> **大白话类比**：苹果发布会和高级 SaaS 官网最爱的 **Bento（便当盒）布局**，就是把规则网格中的部分单元格**合并单元格**——重点数据卡横跨两列（`span 2`），竖向时间轴纵跨两行（`grid-row: span 2`），主次一眼分明。

CSS Grid 提供两种画图方式：
1. **`grid-template-areas`**：像画 ASCII 字符地图一样直观，特别适合整页宏观骨架；
2. **`grid-column: span 2` / `grid-row: span 2`**：适合卡片数量不固定、需要突出第 1 张重点卡的 Bento 网格。

#### 可直接运行的 Bento 便当盒实战

```html-demo
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bento 便当盒布局</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 20px; font-family: system-ui, sans-serif; background: #f1f5f9; }

  /* 移动优先：小屏先老老实实单列排 */
  .bento {
    display: grid;
    grid-template-columns: 1fr;
    gap: 14px;
    max-width: 960px;
    margin-inline: auto;
  }

  .tile {
    padding: 20px;
    border-radius: 16px;
    background: #fff;
    border: 1px solid #e2e8f0;
  }
  .tile-hero { background: #0f172a; color: #fff; }
  .tile-tall { background: #dbeafe; }

  /* 桌面宽屏：切到 3 列 Bento 便当盒 */
  @media (min-width: 768px) {
    .bento {
      grid-template-columns: repeat(3, 1fr);
      grid-auto-rows: minmax(140px, auto);
    }
    .tile-hero { grid-column: span 2; }  /* 横跨 2 列做主视觉卡 */
    .tile-tall { grid-row: span 2; }     /* 纵跨 2 行做右侧亮点卡 */
  }
</style>
</head>
<body>
  <section class="bento">
    <div class="tile tile-hero"><h3>主视觉 Hero（span 2）</h3><p>一眼锁定最核心信息。</p></div>
    <div class="tile tile-tall"><h4>纵跨卡片（row span 2）</h4><p>适合放置动态列表或竖图。</p></div>
    <div class="tile"><h4>数据 A</h4><p>98.6% 满意度</p></div>
    <div class="tile"><h4>数据 B</h4><p>0 依赖离线运行</p></div>
  </section>
</body>
</html>
```

#### 用 `grid-template-areas` 搭整页骨架（像画草图一样直白）

```css
.portal {
  display: grid;
  gap: 12px;
  grid-template-columns: 220px 1fr;
  grid-template-areas:
    "head head"
    "nav  main"
    "foot foot";
}
.portal > header { grid-area: head; }
.portal > nav    { grid-area: nav; }
.portal > main   { grid-area: main; }
.portal > footer { grid-area: foot; }
```

> **避坑提醒**：`grid-template-areas` 每一行的名称数量必须完全相等，且每个同名区域只能拼成**完整矩形**（不能拼成 L 形），写空位用英文句点 `.` 表示。此外，手机窄屏下需要取消 `grid-column: span 2`，否则在 1 列网格里硬写 `span 2` 会强行多造出一条隐式窄列把画面挤歪。

<details>
<summary>小练习：如果一个 Bento 网格里某个 `span 2` 卡片导致上一行右侧留出了一块白洞，有什么属性可以自动填洞？</summary>
给网格容器加 `grid-auto-flow: dense;`，浏览器会自动把后面的小卡片往前塞进空洞。但注意这可能打乱视觉顺序和键盘 Tab 阅读顺序，有严格先后逻辑的列表慎用。
</details>

### 第 20 课 `【进阶精通】` 居中终极简写 `place-items: center` 与 `subgrid` 对齐神技

#### 1. 两行终极居中：`place-items: center`

`place-items` 是 `align-items` 与 `justify-items` 的合体简写。给任意弹窗容器或空状态页写上两行，水平垂直同时居中：

```css
.empty-state {
  display: grid;
  place-items: center;   /* 等价于 align-items: center; justify-items: center; */
  min-height: 240px;
}
```

#### 2. 多张卡片标题长短不一，如何让标题、正文、按钮三条线全齐平？

过去在单卡内部用 `display: flex; flex-direction: column;` + 底部 `margin-top: auto` 能让**底部按钮**齐平，但中间的**正文起始线**依然高低错落。现代 CSS **`subgrid`（子网格）** 终于彻底终结了这个千年难题：让每张卡片直接继承外层大网格的行线。

```html-demo
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>Subgrid 卡片内部三线严丝合缝</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 24px; font-family: system-ui, sans-serif; background: #f8fafc; }

  .pricing {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 16px;
  }

  .plan {
    display: grid;
    /* ★ 卡片横跨外层网格的 3 条行轨（标题行 / 描述行 / 按钮行） */
    grid-row: span 3;
    /* ★ 继承父网格的行高，于是相邻卡片的标题、描述、按钮严丝合缝对齐！ */
    grid-template-rows: subgrid;
    gap: 10px;
    padding: 20px;
    background: #fff;
    border: 1px solid #cbd5e1;
    border-radius: 12px;
  }
  .plan h4, .plan p { margin: 0; }
  .plan p { color: #475569; font-size: 14px; }
  .plan button { padding: 8px 14px; border-radius: 8px; border: none; background: #2563eb; color: #fff; }
</style>
</head>
<body>
  <section class="pricing">
    <article class="plan">
      <h4>基础版</h4>
      <p>短描述。</p>
      <button>立即开通</button>
    </article>
    <article class="plan">
      <h4>这是一个故意写得很长很长会折成两行的专业版套餐标题</h4>
      <p>哪怕隔壁标题折了两行，我的描述起点和底部按钮依然水平齐平！</p>
      <button>立即开通</button>
    </article>
    <article class="plan">
      <h4>团队版</h4>
      <p>中等长度的功能介绍文字，展示三列对齐效果。</p>
      <button>联系顾问</button>
    </article>
  </section>
</body>
</html>
```

> **避坑提醒**：使用 `subgrid` 前必须记住两件事：① 子卡片的 `grid-row: span N` 的数字 `N` 要与卡片内部直系子元素个数（如标题、描述、按钮 3 个）一一对应；② 目标用户若包含非常老的浏览器（2023 年前 Chrome/Safari），先在 Can I Use 确认，并可用 `flex-direction: column` + `margin-top: auto` 做优雅降级。

<details>
<summary>小练习：如果某张 `.plan` 卡片里多插了一个“热销”`<span class="tag">`，为什么三线对齐会突然错位？</summary>
因为卡片内部变成了 4 个直系子元素，而 `grid-row: span 3` 只留了 3 条轨道！解法是把“标题 + 角标”包在一个 `<div>` 里，或者把 `span 3` 改为 `span 4`。
</details>

### 第 21 课 `【核心必学】` 图片与视频防变形：`aspect-ratio` + `object-fit: cover`

> **大白话类比**：把一张竖拍自拍硬塞进横屏相框，直接拉伸会变“大饼脸”。`aspect-ratio` 负责**先锁死相框比例（如 16:9）**，`object-fit: cover` 负责**像摄影师一样等比放大并居中裁掉多余边缘**，主角永远不畸变。

再也不用记忆古老的 `padding-top: 56.25%` 占位黑魔法了，现代 CSS 一行搞定封面图、视频播放器、正方形头像，并且能从根源杜绝页面加载时的**内容跳动（CLS，Cumulative Layout Shift）**。

| `object-fit` 值 | 表现效果 | 适用场景 |
| --- | --- | --- |
| `cover`（最常用） | 填满容器，保持比例，超出部分裁切 | 封面图、头像、Banner 海报 |
| `contain` | 完整显示整张图，不裁切（可能留白边） | 电商商品白底图、Logo、图表截图 |
| `fill`（默认） | 强行拉伸填满，会变形。 | 几乎从不使用 |

#### 可直接运行的封面图与头像防变形代码

```html-demo
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>aspect-ratio 与 object-fit</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 24px; font-family: system-ui, sans-serif; display: flex; gap: 20px; flex-wrap: wrap; }

  .media-card {
    width: 300px;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    overflow: hidden;
    background: #fff;
  }

  /* 1) 16:9 视频/文章封面：还没加载出图片前就已经占好精确高度 */
  .thumb {
    width: 100%;
    aspect-ratio: 16 / 9;          /* 支持 16 / 9、4 / 3、1 / 1 等任意比例 */
    background: linear-gradient(135deg, #3b82f6, #8b5cf6);
  }
  .thumb img, .thumb video {
    display: block;                /* 消灭底部 4px 行内缝隙 */
    width: 100%;
    height: 100%;
    object-fit: cover;             /* 等比铺满不拉伸 */
    object-position: center 20%;   /* ★ 人像秘技：焦点略偏上，防止把头顶裁掉！ */
  }

  /* 2) 完美圆形头像 */
  .avatar {
    width: 72px;
    aspect-ratio: 1 / 1;
    border-radius: 50%;
    object-fit: cover;
    background: #cbd5e1;
  }
</style>
</head>
<body>
  <article class="media-card">
    <div class="thumb">
      <!-- 换成任意横图/竖图都会自动裁成 16:9 -->
      <svg viewBox="0 0 400 225" width="100%" height="100%" aria-label="示例封面">
        <rect width="400" height="225" fill="#1e293b"/>
        <circle cx="200" cy="112" r="56" fill="#38bdf8"/>
      </svg>
    </div>
    <div style="padding: 12px;">16:9 封面槽位（零布局抖动）</div>
  </article>
  <div class="avatar" aria-label="1:1 圆形头像"></div>
</body>
</html>
```

> **避坑提醒**：如果一张图片同时设置了 `width: 100%`、`aspect-ratio: 16/9` 又误写了固定 `height: 300px`，显式宽高会压过 `aspect-ratio` 导致比例失效！记得把 `height` 删掉或设为 `auto`（容器内铺满时才写 `height: 100%`）。

<details>
<summary>小练习：为什么人像海报常用 `object-position: center top` 而不是默认 `center`？</summary>
竖拍人物的头部通常在图片上方三分之一处。默认居中裁切成横图时容易“只剩肚子和脖子”，加上 `object-position: center top` 或 `center 20%` 就能稳稳保住人脸。
</details>

## 第五部分：响应式、主题系统与 60fps 动效（第 22–30 课）

### 第 22 课 `【核心必学】` 移动优先响应式设计与常用断点规范

> **大白话类比**：与其先把豪华三层别墅建好再拿锤子敲碎塞进手机屏幕（桌面优先），不如**先搭好精巧单人帐篷（手机基础样式），屏幕变宽后再一层层加装客厅和阳台（`min-width` 增强）**。

这就是行业标配的**移动优先（Mobile-First）**：基础 CSS 不包任何媒体查询，天然适配 `375px` 手机；只用 **`min-width`** 逐级向上增强，避免大量互相覆盖的冗余代码。

| 断点宽度 | 代表设备 | 常见布局变化 |
| --- | --- | --- |
| `< 640px`（默认） | 手机竖屏 | 单列堆叠、字号适中、触控按钮高度 `≥ 44px` |
| `min-width: 640px` | 大屏手机 / 小平板 | 双列卡片、表单标签与输入框并排 |
| `min-width: 768px` | 平板竖屏 | 导航栏展开、出现两栏 Bento |
| `min-width: 1024px` | 笔记本 / 平板横屏 | 侧边栏常驻、三到四列网格 |
| `min-width: 1280px` | 桌面大屏 | 限制内容 `max-width` 并居中，避免文字拉成无限长行 |

#### 可直接运行的移动优先三栏响应模板

```css
/* ① 默认：手机端单列（无媒体查询） */
.page-layout {
  display: grid;
  grid-template-columns: 1fr;
  gap: 16px;
  width: min(100% - 32px, 1200px);   /* 左右各留 16px 呼吸边距，桌面最宽 1200px */
  margin-inline: auto;
}

.mobile-only { display: block; }
.desktop-nav { display: none; }

/* ② 平板（≥ 768px）：展开横向导航，双列布局 */
@media (min-width: 768px) {
  .mobile-only { display: none; }
  .desktop-nav { display: flex; gap: 20px; }
  .page-layout { grid-template-columns: 1fr 1fr; }
}

/* ③ 桌面（≥ 1024px）：切为左侧固定导航 + 右侧主区 */
@media (min-width: 1024px) {
  .page-layout { grid-template-columns: 240px 1fr; gap: 24px; }
}
```

#### 绝不能漏的一行 HTML `<meta>`

```html
<meta name="viewport" content="width=device-width, initial-scale=1">
```

> **避坑提醒**：如果你忘了在 `<head>` 写上面这行 `viewport` 元标签，手机浏览器会假装自己是 `980px` 宽的桌面显示器并把整页缩成蚂蚁字，你写的所有 `@media` 断点在真机上全都会**失效**！另外，手机端按钮可点击区域建议至少 **`44px × 44px`**，防止手指误触。

<details>
<summary>小练习：`width: min(100% - 32px, 1200px); margin-inline: auto;` 代替了哪 3 行传统 CSS？</summary>
它一行替代了 `width: 100%; max-width: 1200px; padding-inline: 16px;` 外加额外容器嵌套，既保证了窄屏两侧有 16px 边距，又限制了超宽屏最大宽度。
</details>

### 第 23 课 `【核心必学】` CSS 自定义属性（变量）与一键日夜双主题架构

> **大白话类比**：给按钮写死 `#2563eb` 就像在每面墙上直接刷油漆，想改色得重新刮墙。改用**语义化 CSS 变量**（`--bg`, `--surface`, `--text`, `--accent`）就像给全屋装了**总配电箱与开关**——切换 `data-theme="dark"` 时，只改 `:root` 里那几个变量值，全站几百个组件瞬间换肤。

```html-demo
<!doctype html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<title>CSS 变量日夜双主题</title>
<style>
  /* 1) 第 1 层：白天默认语义令牌 */
  :root {
    color-scheme: light;          /* 让系统滚动条与原生表单控件同步适配亮色 */
    --bg: #f8fafc;
    --surface: #ffffff;
    --text: #0f172a;
    --text-muted: #475569;
    --border: #e2e8f0;
    --accent: #2563eb;
  }

  /* 2) 第 2 层：暗色模式只需重写变量值，组件 CSS 一行不用改！ */
  html[data-theme="dark"] {
    color-scheme: dark;
    --bg: #0b1120;
    --surface: #1e293b;
    --text: #f1f5f9;
    --text-muted: #94a3b8;
    --border: #334155;
    --accent: #60a5fa;
  }

  /* 3) 组件只消费“语义变量”，绝不写死色值 */
  *, *::before, *::after { box-sizing: border-box; }
  body {
    margin: 0;
    padding: 24px;
    font-family: system-ui, sans-serif;
    background: var(--bg);
    color: var(--text);
    transition: background-color 0.2s ease, color 0.2s ease;
  }
  .theme-card {
    max-width: 360px;
    padding: 20px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
  }
  .theme-card p { color: var(--text-muted); }
  .toggle-btn {
    padding: 8px 14px;
    border: none;
    border-radius: 8px;
    background: var(--accent);
    color: #fff;
    cursor: pointer;
  }
</style>
</head>
<body>
  <div class="theme-card">
    <h3>一键换肤卡片</h3>
    <p>所有颜色全部来自语义化变量，维护成本几乎为零。</p>
    <button class="toggle-btn" id="btn">切换日/夜主题</button>
  </div>
  <script>
    const root = document.documentElement;
    document.getElementById('btn').onclick = () => {
      root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
    };
  </script>
</body>
</html>
```

> **避坑提醒**：命名变量一定要用**语义名**（`--surface`、`--text-muted`、`--danger`），不要命名为 `--white` 或 `--black`——否则切到暗色模式时你会出现 `--white: #1e293b;` 这种令人崩溃的代码！另外，若想默认跟随用户系统设置，可再补一段 `@media (prefers-color-scheme: dark)`。

<details>
<summary>小练习：为什么 `html[data-theme="dark"]` 比 `.dark` 好维护，以及忘记写 `color-scheme: dark` 会发生什么？</summary>
`html[data-theme="dark"]` 语义明确且方便扩展多套主题（如 `ocean`、`forest`、`sepia`）；忘记写 `color-scheme: dark` 时，页面虽然黑了，但原生滚动条、`<select>` 下拉框和日期选择器可能依然刺眼发白。
</details>

### 第 24 课 `【进阶精通】` 流体排版 `clamp()` 与容器查询 `@container`

#### 1. `clamp(最小值, 理想流体值, 最大值)`：告别断崖式跳字号

以前手机标题 `24px`、桌面 `48px` 要写好几个 `@media`。`clamp()` 只需一行，字号就会随着窗口宽度**丝滑无极缩放**，同时锁死上下限绝不会太小或太大：

```css
/* 最小 1.5rem(24px)，中间随视口宽平滑变化，最大锁死 3rem(48px) */
h1 { font-size: clamp(1.5rem, 1rem + 2.5vw, 3rem); }

/* 不仅能管字号，区块内边距同样丝滑！ */
.section { padding-block: clamp(2rem, 5vw, 5rem); }
```

小技巧：中间项写成 **`1rem + 2.5vw`**（而不是纯 `5vw`），是为了保证用户在浏览器里放大默认字号时，标题依然能跟着放大，兼顾无障碍合规。

#### 2. `@container` 容器查询：真正的组件级自适应

`@media` 只看**整个浏览器窗口**有多宽。但如果同一个商品卡片既放在宽敞的 `900px` 主区域（希望横向左图右文），又放进狭窄的 `260px` 侧边栏（希望竖向上图下文），`@media` 就彻底瞎了。**`@container` 让组件只看“自己爸爸有多宽”！**

```html-demo
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>@container 容器查询实战</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 20px; font-family: system-ui, sans-serif; display: grid; gap: 20px; }

  /* ① 父容器声明为“查询容器”（只监听行内宽度，最常用） */
  .slot { container-type: inline-size; border: 1px dashed #94a3b8; padding: 12px; }
  .slot-wide { max-width: 560px; }
  .slot-narrow { max-width: 260px; }

  /* ② 默认窄形态：竖向堆叠 */
  .profile-card {
    display: flex;
    flex-direction: column;
    gap: 12px;
    padding: 16px;
    background: #fff;
    border: 1px solid #cbd5e1;
    border-radius: 12px;
  }
  .avatar { width: 64px; height: 64px; border-radius: 50%; background: #3b82f6; flex-shrink: 0; }

  /* ③ 当父容器宽度 >= 400px 时，自动变身横向布局！ */
  @container (min-width: 400px) {
    .profile-card { flex-direction: row; align-items: center; }
  }
</style>
</head>
<body>
  <div class="slot slot-wide">
    <div class="profile-card"><div class="avatar"></div><div>宽主区：自动横向排布</div></div>
  </div>
  <div class="slot slot-narrow">
    <div class="profile-card"><div class="avatar"></div><div>窄侧栏：自动竖向堆叠</div></div>
  </div>
</body>
</html>
```

> **避坑提醒**：写完 `@container` 发现纹丝不动？99% 是忘了给**父祖先**加 `container-type: inline-size`（注意不能加在要查询的组件自己身上）。另外，绝对不要使用 `container-type: size`，否则高度会塌陷成 `0`。

<details>
<summary>小练习：如果页面同时有多层嵌套容器，如何精确指定 `@container` 听哪个爸爸的话？</summary>
给父容器起个名字 `container-name: card-slot;`（或简写 `container: card-slot / inline-size;`），然后写成 `@container card-slot (min-width: 400px) { ... }` 即可精准匹配。
</details>

### 第 25 课 `【进阶精通】` 逻辑属性（`margin-inline` / `padding-block`）与现代选择器 `:is() / :where() / :has()`

#### 1. 逻辑属性：少写一半代码，天生支持多语言

传统 `margin-left / right` 绑死了物理方向，遇到阿拉伯语（从右到左 RTL）就得全部翻修。现代**逻辑属性**按书写方向自动映射，而且写起来更简短：

| 传统物理写法 | 现代逻辑简写 | 含义（横排中文/英文下） |
| --- | --- | --- |
| `margin-left` + `margin-right` | **`margin-inline`** | 左右外边距（如 `margin-inline: auto;` 水平居中） |
| `padding-top` + `padding-bottom` | **`padding-block`** | 上下内边距（如 `padding-block: 16px;`） |
| `margin-left` | `margin-inline-start` | 行首外边距（RTL 自动变右侧） |
| `top / right / bottom / left: 0` | **`inset: 0`** | 四边同时归零（常用于全屏遮罩） |

#### 2. 3 个常用现代选择器：`:is()` / `:where()` / `:has()`

- **`:is(h1, h2, h3) a`**：批量合并重复前缀，权重取括号内**最高**的一项；
- **`:where(h1, h2, h3) a`**：和 `:is()` 语法完全一样，但**权重恒为 `0`**！写重置样式时极度好用，后续随便一个类名就能覆盖；
- **`:has()`（传说中的“父选择器”）**：以前 CSS 只能从父找子，现在终于能**“如果盒子里包含某个东西，就给盒子本身换样式”**！

```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>:has() 与逻辑属性实战</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 24px; font-family: system-ui, sans-serif; display: grid; gap: 12px; }

  /* :where() 零权重重置，随时可被普通 .class 覆盖 */
  :where(h3, h4, p) { margin-block: 0; }

  .option-card {
    display: flex;
    align-items: center;
    gap: 10px;
    max-width: 340px;
    padding-block: 14px;
    padding-inline: 16px;
    border: 2px solid #cbd5e1;
    border-radius: 12px;
    cursor: pointer;
    transition: border-color 0.2s, background-color 0.2s;
  }

  /* ★ 纯 CSS 实现：当卡片内部 checkbox 被勾选时，高亮整个父卡片！零 JS！ */
  .option-card:has(input:checked) {
    border-color: #2563eb;
    background: #eff6ff;
  }

  /* 进阶：没有配图的文章卡片自动调小内边距 */
  .post-card:not(:has(img)) { background: #f8fafc; }
</style>
</head>
<body>
  <label class="option-card"><input type="checkbox"> 方案 A：零基础入门</label>
  <label class="option-card"><input type="checkbox" checked> 方案 B：进阶实战（已选高亮）</label>
</body>
</html>
```

> **避坑提醒**：`:has()` 威力巨大，但切忌写出 `* :has(*)` 这种无边界全局扫描选择器，否则 DOM（网页文档结构树） 变动频繁时会有样式计算开销。尽量把 `:has()` 挂载在具体的类名容器上（如 `.card:has(...)`）。

<details>
<summary>小练习：用 `inset` 属性把全屏弹窗遮罩层原本的 5 行定位代码精简成 2 行。</summary>
写成 `position: fixed; inset: 0;` 即可，等价于 `top: 0; right: 0; bottom: 0; left: 0;`。
</details>

### 第 26 课 `【进阶精通】` 丝滑 60fps 动效黄金法则：只动画 `transform` 和 `opacity`

> **大白话类比**：改变 `width / height / top / left / margin` 就像**在家里推倒承重墙重盖**，浏览器被迫把整页尺寸重新测量（**Reflow 回流**），帧率瞬间掉成 PPT；只改 **`transform`（位移/缩放/旋转）** 和 **`opacity`（透明度）** 则像**把画在透明玻璃片上的贴纸轻轻滑过去**，直接交给显卡 GPU 合成层处理，稳稳 60fps 丝滑如黄油。

| 动画属性 | 触发阶段 | 流畅度 | 正确替代写法 |
| --- | --- | --- | --- |
| `top / left / margin` | Layout → Paint → Composite | 易卡顿掉帧 | **`transform: translate3d(x, y, 0)`** |
| `width / height` | Layout → Paint → Composite | 易卡顿掉帧 | **`transform: scale(...)`**（按需） |
| `background-color / box-shadow` | Paint → Composite | 中等（大面积慎动画） | 悬停轻量微变可用，大面积用伪元素淡入 `opacity` |
| **`transform` / `opacity`** | **仅 Composite（GPU）** | **稳 60fps 丝滑** | **首选黄金组合！** |

#### 可直接运行的卡片微交互 + 无障碍兜底代码

```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>60fps 丝滑交互动效</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 32px; font-family: system-ui, sans-serif; background: #f8fafc; }

  .anim-card {
    position: relative;
    width: 280px;
    padding: 20px;
    border-radius: 14px;
    background: #fff;
    border: 1px solid #e2e8f0;
    /* ★ 只过渡 transform 和 opacity，并配上轻盈的缓动曲线 */
    transition: transform 0.25s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.25s ease;
  }
  .anim-card::after {
    content: "";
    position: absolute;
    inset: 0;
    border-radius: inherit;
    box-shadow: 0 18px 36px -12px rgba(15, 23, 42, 0.22);
    opacity: 0;                   /* ★ 阴影不直接动画，改用伪元素控制 opacity 淡入！ */
    transition: opacity 0.25s ease;
    pointer-events: none;
  }
  .anim-card:hover {
    transform: translateY(-4px);  /* GPU 上浮 4px，绝不改 margin-top */
  }
  .anim-card:hover::after { opacity: 1; }

  /* 无障碍铁律：尊重系统“减少动态效果”设置，照顾晕动症用户 */
  @media (prefers-reduced-motion: reduce) {
    .anim-card, .anim-card::after { transition: none; }
    .anim-card:hover { transform: none; }
  }
</style>
</head>
<body>
  <article class="anim-card">
    <h4>鼠标悬停试试</h4>
    <p>上浮与阴影都只走 GPU 合成层，丝滑零卡顿。</p>
  </article>
</body>
</html>
```

> **避坑提醒**：不要为了追求性能给大量元素统一添加 `will-change: transform;`！它会把每个元素强行提升成独立显存纹理，在低端手机上反而引发显存暴涨和页面闪白。只在确实马上要执行高频动画的那 1~2 个元素上临时使用。

<details>
<summary>小练习：为什么 `transition: all 0.3s;` 在专业团队里通常不被推荐？</summary>
因为 `all` 会把浏览器不经意改动的 `width`、`font-size`、`border` 甚至颜色主题切换全部套上动画，不仅耗性能还容易产生“弹窗刚打开时闪烁乱跳”的怪异副作用。务必显式列出需要过渡的属性名！
</details>

### 第 27 课 `【进阶精通】` 玻璃拟态、柔和阴影与滚动条美化

> **大白话类比**：生硬的 `1px solid #000` 黑框和死黑大投影像“剪纸贴在白墙上”；**多层柔和阴影 + 适度半透明毛玻璃**则像**自然窗光照在磨砂亚克力板上**，空间层次高级又不刺眼。

#### 高质感视觉细节三件套

```css
/* 1) 多层柔和阴影：一层近处勾勒轮廓 + 一层远处晕染氛围 */
.elevated-card {
  background: #ffffff;
  border: 1px solid rgba(15, 23, 42, 0.08);
  border-radius: 16px;
  box-shadow:
    0 1px 2px rgba(15, 23, 42, 0.05),
    0 12px 28px -8px rgba(15, 23, 42, 0.12);
}

/* 2) 玻璃拟态吸顶栏：必须给足半透明底色保证文字对比度 >= 4.5:1 */
.glass-header {
  background: rgba(255, 255, 255, 0.78);
  -webkit-backdrop-filter: blur(14px) saturate(160%); /* 兼容 Safari */
  backdrop-filter: blur(14px) saturate(160%);
  border-bottom: 1px solid rgba(15, 23, 42, 0.08);
}

/* 暗色主题下切换深色半透明底色 */
html[data-theme="dark"] .glass-header {
  background: rgba(15, 23, 42, 0.78);
  border-bottom-color: rgba(148, 163, 184, 0.16);
}

/* 3) 现代优雅细滚动条（标准属性 + WebKit 兼容） */
.scroll-area {
  scrollbar-width: thin;
  scrollbar-color: rgba(100, 116, 139, 0.45) transparent;
}
.scroll-area::-webkit-scrollbar { width: 8px; height: 8px; }
.scroll-area::-webkit-scrollbar-thumb {
  background: rgba(100, 116, 139, 0.45);
  border-radius: 999px;
}
.scroll-area::-webkit-scrollbar-track { background: transparent; }
```

> **避坑提醒**：毛玻璃 `backdrop-filter: blur()` 是出了名的“质感双刃剑”：① 如果背后滚过深色图片，透明度太低（如 `0.2`）文字立刻看不清，务必保证 **WCAG AA 文字对比度 ≥ 4.5:1**；② 手机端不要在长列表的 100 张卡片上全开大半径 `blur(24px)`，GPU 合成压力极大，只用在顶部导航栏或弹窗遮罩 1~2 处即可。

<details>
<summary>小练习：如果老旧浏览器不支持 `backdrop-filter`，如何让文字依然清晰可读？</summary>
使用 `@supports not (backdrop-filter: blur(1px))` 把背景底色提高到不透明或 `0.96` 透明度；此外把基础 `background` 设成 `rgba(255,255,255,0.82)` 本身就足够安全清晰。
</details>

### 第 28 课 `【进阶精通】` 浏览器渲染管线：Parse → Style → Layout → Paint → Composite

把一串 HTML 和 CSS 变成屏幕上的彩色像素，浏览器需要走过 5 道流水线：

1. **Parse（解析）**：把 HTML 解析成 DOM 树，把 CSS 解析成 CSSOM 树；
2. **Style（样式计算）**：结合选择器权重、继承与变量算出每个节点最终 CSS 值（即 DevTools 的 **Computed**）；
3. **Layout（布局 / 回流 Reflow）**：算清每个盒子的精确宽高和 `(x, y)` 坐标；
4. **Paint（绘制 / 重绘 Repaint）**：把颜色、文字、边框、阴影画到像素图层上；
5. **Composite（合成）**：由显卡 GPU 把多个图层按 `z-index` 和 `transform / opacity` 拼成最终一帧画面。

| 操作示例 | 从哪一步重算？ | 性能代价 |
| --- | --- | --- |
| 修改 `width / height / padding / font-size` | Layout → Paint → Composite | **高**（可能波及整棵子树） |
| 修改 `color / background-color / border-color` | Paint → Composite | **中**（不改变几何位置） |
| 修改 `transform / opacity` | 仅 **Composite** | **极低**（GPU 合成直通车） |

#### 防止“布局抖动（Layout Thrashing）”的黄金铁律

如果你用 JS 写了循环：*“读一次 `el.offsetHeight` → 立刻改 `el.style.height` → 再读下一个 `el.offsetHeight`”*，浏览器会被迫**同步强行重排 N 次**！正确写法是“**先集中读完所有几何属性，再集中写入样式**”，或者用 `requestAnimationFrame` 统一合并到下一帧。

#### DevTools 30 秒精准排错三板斧

- **最快的 CSS 一行显形**：临时加上 `* { outline: 1px solid red; }`（不会改变元素宽高），一秒看出哪个盒子撑出了屏幕；想直接定位具体元素，把下面脚本贴进 `F12 → Console`：

```javascript
/* 排查“手机端莫名多出 20px 横向滚动条”：粘贴进 Console 一键显形！ */
(() => {
  const vw = document.documentElement.clientWidth;
  document.querySelectorAll('*').forEach(el => {
    const rect = el.getBoundingClientRect();
    if (rect.right > vw + 1) {
      el.style.outline = '2px solid #ef4444';
      console.warn('横向溢出元凶：', el, `right=${rect.right} > vw=${vw}`);
    }
  });
})();
```

- **看几何与边距**：Elements → Computed 盒模型图；
- **看 Flex/Grid 轨道**：点击元素旁 `flex` / `grid` 徽章开启彩色虚线叠加层；
- **抓掉帧真凶**：打开 **Rendering → Paint flashing**（重绘区域会闪绿框），如果只是滑动一个抽屉结果整屏闪绿，立刻检查是不是动画了 `left / top / width`。

<details>
<summary>小练习：修改元素的 `visibility: hidden` 和 `display: none`，哪个会触发 Layout（回流）？</summary>
`display: none` 会把元素彻底移出文档流，因此触发 **Layout + Paint + Composite**；`visibility: hidden` 依然占据原来的空间位置，只触发 **Paint**，适合需要频繁显隐且不希望周围文字跳动的场景。
</details>

### 第 29 课 `【进阶精通】` CSS 工程化选型：原生态 CSS 变量 vs CSS Modules vs Tailwind CSS

学完前面 22 课，你经常会困惑：“线上项目该写原生 CSS，还是上 Tailwind CSS？”记住：**所有工具最终编译出来还是原生 CSS**，选型只看团队规模和项目形态：

| 方案 | 优点 | 短板 | 最适合场景 |
| --- | --- | --- | --- |
| **原生 CSS + 自定义变量**（+ `@layer`） | **零构建、零依赖、最轻量**，离线双击即用，标准永不过时 | 多人协作需自觉遵守命名规范（如 BEM） | 个人作品集、静态官网、离线教材/小工具 |
| **CSS Modules**（如 `Card.module.css`） | 构建时自动生成唯一哈希类名，**100% 杜绝全局样式撞车** | 跨组件复用需结合变量；略多文件切换 | 中大型 React / Vue 业务中台与组件库 |
| **Tailwind CSS**（原子类） | 写 JSX/HTML 时不用反复起类名、自带严谨间距/色阶规范、产物体积可控 | HTML 标签 class 较长；初学者若跳过原生 CSS 会看不懂调试面板 | 快速迭代的产品团队、设计系统高度统一的全栈项目 |

#### 用原生 `@layer` 管好架构（不依赖任何框架也能零冲突）

```css
/* 显式声明 4 个优先级层：后面的层永远压过前面的层 */
@layer reset, tokens, components, utilities;

@layer reset {
  *, *::before, *::after { box-sizing: border-box; }
}
@layer tokens {
  :root { --accent: #2563eb; --radius: 12px; }
}
@layer components {
  .card { border-radius: var(--radius); padding: 16px; }
}
@layer utilities {
  .text-accent { color: var(--accent); }
}
```

> **选型口诀**：**别在还没搞懂 `flex: 1` 和 `min-width: 0` 时就一头扎进 Tailwind 死背类名！** 只要盒模型、Flex、Grid、变量和层叠上下文扎牢了，任何 CSS 工程方案你都能在半天内无痛切换。

<details>
<summary>小练习：为什么说 Tailwind CSS 依然需要理解 CSS 权重与 `@media`？</summary>
因为 Tailwind 里的 `md:grid-cols-3` 就是 `@media (min-width: 768px)`，`min-w-0` 就是 `min-width: 0`，`flex-1` 就是 `flex: 1 1 0%`。当你遇到样式没生效时，最终还是要回到 DevTools 看真实 CSS 属性排查。
</details>

### 第 30 课 `【进阶精通】` 纯手写一个响应式“个人作品集 + 日夜主题”页面

#### Lv1｜零基础最小版（10 分钟跑通）

先保存下面的单文件，10 分钟看到主题变量、Grid 自适应与动效降级；原有完整 188 行作品集源码继续保留在后。

```html
<!doctype html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>响应式主题卡片</title>
<style>
  /* 主题变量集中在根节点，切换 data-theme 时不用改组件规则 */
  :root { --bg:#f8fafc; --card:#ffffff; --text:#0f172a; --accent:#2563eb; }
  html[data-theme="dark"] { --bg:#0b1120; --card:#1e293b; --text:#f1f5f9; --accent:#60a5fa; }
  * { box-sizing: border-box; }
  body { margin:0; min-height:100dvh; display:grid; place-items:center; padding:16px;
         font-family:system-ui,sans-serif; background:var(--bg); color:var(--text); }
  /* Grid auto-fit + minmax 让卡片不写媒体查询也能在手机单列显示 */
  .grid { width:min(100%, 920px); display:grid; gap:16px;
          grid-template-columns:repeat(auto-fit,minmax(min(240px,100%),1fr)); }
  .card { padding:20px; border-radius:16px; background:var(--card);
          border:1px solid color-mix(in srgb, var(--text) 15%, transparent);
          transition:transform .2s ease; }
  .card:hover { transform:translateY(-3px); }
  .card h2 { margin:0 0 8px; font-size:clamp(1.25rem, 3vw, 1.75rem); }
  .card a { color:var(--accent); }
  @media (prefers-reduced-motion: reduce) { .card { transition:none; } .card:hover { transform:none; } }
</style>
</head>
<body>
  <main class="grid">
    <article class="card"><h2>卡片一</h2><p>流式字号与自适应网格</p><a href="#a">查看</a></article>
    <article class="card"><h2>卡片二</h2><p>暗色主题由变量切换</p><a href="#b">查看</a></article>
  </main>
  <script>
    // 演示切换，不带入真实令牌或外部依赖
    document.addEventListener("keydown", (event) => {
      if (event.key.toLowerCase() === "d") {
        const root = document.documentElement;
        root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
      }
    });
  </script>
</body>
</html>
```

运行命令：保存为 `theme-min.html` 双击打开，按 `D` 键或改 `data-theme`。预期输出：320px 手机单列、768px 以上并排，两张卡片背景与文字随 `data-theme` 同步切换，无横向滚动。
故意改错：把 `.grid` 的 `minmax(min(240px,100%),1fr)` 改为 `minmax(240px,1fr)`（报错/现象：320px 手机出现横向滚动条）；原因是 240px 最小列宽超过容器；修法：恢复 `min(240px,100%)`。

**以下为原有完整作品源码与验收清单（保留）**：

把前面 23 课的绝招融会贯通！本课提供一份**零框架、零外链、双击即运行**的单文件作品集 `portfolio.html`。

**预期画面与包含模块**：
1. 顶部 `sticky` 玻璃拟态 Flex 导航栏（左侧品牌 + 右侧 `margin-left: auto` 推右的日/夜切换按钮）。
2. 中间移动优先 Bento Hero（桌面 2:1 双栏，手机自动单列，`clamp()` 流体大标题）。
3. 下方零媒体查询作品卡片墙（`auto-fit + minmax(min(260px, 100%), 1fr)` + `16:9` 封面 + 底部链接齐平）。
4. `transform / opacity` 60fps 悬停上浮 + `prefers-reduced-motion` 无障碍兜底 + 语义化日夜双主题（含 `color-scheme`）。

<details class="ztjh-deepdive" open>
<summary>展开完整单文件源码（portfolio.html，复制保存后双击打开）</summary>

```html
<!doctype html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>林澈 · 前端与交互作品集</title>
<style>
  /* 1) 重置与语义主题变量 */
  *, *::before, *::after { box-sizing: border-box; }
  :root {
    color-scheme: light;
    --bg: #f8fafc;
    --surface: #ffffff;
    --glass: rgba(255, 255, 255, 0.82);
    --text: #0f172a;
    --muted: #475569;
    --border: #e2e8f0;
    --accent: #2563eb;
    --accent-soft: #dbeafe;
  }
  html[data-theme="dark"] {
    color-scheme: dark;
    --bg: #0b1120;
    --surface: #1e293b;
    --glass: rgba(15, 23, 42, 0.82);
    --text: #f1f5f9;
    --muted: #94a3b8;
    --border: #334155;
    --accent: #60a5fa;
    --accent-soft: rgba(59, 130, 246, 0.18);
  }

  body {
    margin: 0;
    overflow-x: clip;                  /* 防横溢同时保 sticky 生效 */
    font-family: system-ui, -apple-system, "PingFang SC", sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.6;
  }

  /* 2) 吸顶 Flex 玻璃导航栏 */
  .topbar {
    position: sticky;
    top: 0;
    z-index: 20;
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 12px max(16px, env(safe-area-inset-left));
    background: var(--glass);
    -webkit-backdrop-filter: blur(12px);
    backdrop-filter: blur(12px);
    border-bottom: 1px solid var(--border);
  }
  .brand { font-weight: 700; white-space: nowrap; flex-shrink: 0; }
  .theme-btn {
    margin-left: auto;                 /* 一行把按钮推到最右 */
    white-space: nowrap;
    flex-shrink: 0;
    padding: 7px 14px;
    border: 1px solid var(--border);
    border-radius: 999px;
    background: var(--surface);
    color: var(--text);
    cursor: pointer;
  }

  .container {
    width: min(100% - 32px, 1080px);
    margin-inline: auto;
    padding-block: clamp(1.5rem, 4vw, 3rem);
    display: grid;
    gap: 28px;
  }

  /* 3) 移动优先 Bento Hero */
  .hero { display: grid; grid-template-columns: 1fr; gap: 16px; }
  .hero-main, .hero-side {
    padding: clamp(1.25rem, 3vw, 2rem);
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 18px;
  }
  .hero-main h1 {
    margin: 0 0 10px;
    font-size: clamp(1.6rem, 1.1rem + 2.5vw, 2.75rem);
    line-height: 1.2;
  }
  .hero-main p, .hero-side p { margin: 0; color: var(--muted); }
  .hero-side { background: var(--accent-soft); border-color: transparent; }

  @media (min-width: 768px) {
    .hero { grid-template-columns: 2fr 1fr; }
  }

  /* 4) 零媒体查询响应式卡片墙 */
  .works {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(260px, 100%), 1fr));
    gap: 18px;
  }
  .work-card {
    display: grid;
    grid-template-rows: auto auto 1fr auto;
    gap: 10px;
    padding: 14px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    transition: transform 0.22s ease;
  }
  .work-card:hover { transform: translateY(-4px); }
  .cover {
    width: 100%;
    aspect-ratio: 16 / 9;
    border-radius: 10px;
    display: grid;
    place-items: center;
    color: #fff;
    font-weight: 700;
    background: linear-gradient(135deg, #2563eb, #7c3aed);
  }
  .work-card h3, .work-card p { margin: 0; }
  .work-card p { color: var(--muted); font-size: 14px; min-width: 0; overflow-wrap: anywhere; }
  .work-link {
    justify-self: start;
    color: var(--accent);
    text-decoration: none;
    font-size: 14px;
    font-weight: 600;
  }

  @media (prefers-reduced-motion: reduce) {
    .work-card { transition: none; }
    .work-card:hover { transform: none; }
  }
</style>
</head>
<body>
  <header class="topbar">
    <span class="brand">林澈 · Portfolio</span>
    <button class="theme-btn" id="themeBtn" type="button">切换日/夜</button>
  </header>

  <main class="container">
    <section class="hero">
      <div class="hero-main">
        <h1>用简洁现代的 CSS 构建丝滑网页体验</h1>
        <p>专注于响应式设计、无障碍排印与零依赖 60fps 前端交互。</p>
      </div>
      <aside class="hero-side">
        <h3>当前状态</h3>
        <p>开放前端实习与远程协作，欢迎随时交流。</p>
      </aside>
    </section>

    <section class="works">
      <article class="work-card">
        <div class="cover">Bento 控制台</div>
        <h3>数据看板模板</h3>
        <p>基于 CSS Grid 与 clamp() 打造，手机与超宽屏均零错位。</p>
        <a class="work-link" href="#">查看详情 →</a>
      </article>
      <article class="work-card">
        <div class="cover" style="background:linear-gradient(135deg,#0ea5e9,#10b981)">日夜阅读器</div>
        <h3>离线技术电子书</h3>
        <p>语义变量驱动多套主题切换，支持系统减少动态效果偏好。</p>
        <a class="work-link" href="#">查看详情 →</a>
      </article>
      <article class="work-card">
        <div class="cover" style="background:linear-gradient(135deg,#f59e0b,#ef4444)">组件工坊</div>
        <h3>容器查询卡片库</h3>
        <p>借助 @container 在宽主区与窄侧栏间自动切换横竖形态。</p>
        <a class="work-link" href="#">查看详情 →</a>
      </article>
    </section>
  </main>

  <script>
    const btn = document.getElementById('themeBtn');
    const root = document.documentElement;
    btn.addEventListener('click', () => {
      root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
    });
  </script>
</body>
</html>
```

</details>

#### 你的通关验收清单

- [ ] 把上面完整代码保存为 `portfolio.html`，双击打开并点击右上角「切换日/夜」，背景、卡片、滚动条全部同步变色；
- [ ] 打开 DevTools 切设备工具栏到 **`375px`** 手机宽度，在 Console 运行 `document.documentElement.scrollWidth > window.innerWidth`，结果必须为 **`false`**；
- [ ] 向下滚动页面，确认 `topbar` 稳稳吸顶不消失，鼠标悬停作品卡片上浮顺滑且无文字抖动。

> **配套实战工程**：[taskhub-fullstack](../../projects/taskhub-fullstack/README.md) 可直接运行。建议动手：为待办界面补响应式布局、高对比主题和触控尺寸。

#### Lv2｜进阶升级（正规大厂目录结构）

```text
portfolio-site/
├── src/features/portfolio/{ui,state,tokens,assets}/
├── src/shared/{layout,typography,a11y}/
├── public/images/
├── scripts/check-tokens.mjs
├── tests/visual/theme-matrix.spec.ts
└── .github/workflows/pages.yml
```

| 层 | 职责 | 维护边界 |
|---|---|---|
| `tokens` | 亮暗主题颜色、间距、圆角与断点 | 不散落页面私有十六进制色 |
| `layout` | 容器、网格、流式字号与焦点环 | 不绑定具体作品文案 |
| `ui/state` | 作品卡、筛选与主题状态 | 状态只做最小持久化 |

关键增量 `src/shared/layout/container.css`：用容器查询让组件按自身宽度响应，而不是猜页面宽度。

```css
@layer tokens, layout, components;

@layer tokens {
  :root {
    /* 组件断点由容器宽度决定，同一卡片放进侧栏和主栏都保持可读 */
    --card-min: 16rem;
    --space-fluid: clamp(1rem, 2.5vw, 2rem);
  }
}

@layer components {
  .project-shell {
    container-type: inline-size;
    display: grid;
    gap: var(--space-fluid);
  }
  /* 容器不足 36rem 时改单列，不依赖整页媒体查询带来的耦合 */
  @container (min-width: 36rem) {
    .project-shell {
      grid-template-columns: minmax(0, 2fr) minmax(12rem, 1fr);
      align-items: start;
    }
  }
}
```

#### Lv3｜准上线加固门禁（6 项）

- **配置与隐私**：作品图、第三方统计与外部链接配置分离，密钥只在部署平台 Secret；不以本地 localStorage 存令牌，履历与图片版权状态随内容资产登记。
- **主题与对比度**：`html[data-theme="light"]` 与 `html[data-theme="dark"]` 显式定义，同时提供系统偏好兜底；正文、按钮、焦点环、边框在两种主题与系统交叉场景都通过对比度检查。
- **性能与动效**：移动优先，图片声明尺寸并懒加载重资源，字体用本地栈；只动画 `transform/opacity`，`prefers-reduced-motion` 时停用位移和长过渡，关闭动画仍能完整操作。
- **响应式与可访问**：320px 至 1440px 无横向溢出，长 Latin 串可换行；键盘顺序与视觉顺序一致，淡入内容不能靠 `opacity:0` 永久隐藏，触控目标不小于 44px。
- **CI 与回滚**：流水线检查 Token 未重复定义、亮暗截图、HTML/链接与静态体积预算；产物按哈希发布，入口清单原子切换，回滚只恢复上一版静态目录和主题默认值。
- **可测验收**：① 在 320/375/768/1440 四档宽度与亮/暗两主题下无横向滚动、无控件越界；② 注入缺失 Token 时检查脚本非零退出，禁用动画后所有内容与链接仍可用。
- 简历量化句：完成响应式作品集，覆盖 4 个断点与 2 套主题，布局偏移 0，首屏 CSS 压缩后 18 KB，Lighthouse 性能与无障碍达到 96 分。

## 第六部分：JS 核心语法与常见怪癖避坑（第 31–37 课）

### 第 31 课 `【零基础必修】` 5 行 JS 让网页「点一下就变」——再认识 `const` 与 `let`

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

### 第 32 课 `【零基础必修】` 永远用 `===`，告别坑人的 `==`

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

### 第 33 课 `【零基础必修】` 数据类型、引用拷贝与深/浅拷贝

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

### 第 34 课 `【核心必学】` 现代函数、箭头函数与默认/剩余参数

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

### 第 35 课 `【核心必学】` 解构赋值、可选链 `?.` 与空值合并 `??`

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
### 第 36 课 `【核心必学】` 数组高阶 6 剑客：`map / filter / reduce / find / some / every`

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
### 第 37 课 `【核心必学】` `Map` / `Set` 与对象遍历（去重神技 `[...new Set(arr)]`）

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

## 第七部分：JS 灵魂：作用域、闭包、原型与 `this`（第 38–42 课）

### 第 38 课 `【核心必学】` 词法作用域与作用域链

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

### 第 39 课 `【核心必学】` 闭包（Closure）大白话与内存泄漏提醒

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

### 第 40 课 `【核心必学】` `this` 指向 4 条铁律（看“谁调用它”！）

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

### 第 41 课 `【进阶精通】` 原型链与 `class` 语法糖本质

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

### 第 42 课 `【核心必学】` 浮点数坑与金额处理（同用整数“分”！）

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

## 第八部分：JS DOM、事件、BOM、存储与模块化（第 43–50 课）

### 第 43 课 `【核心必学】` DOM 查询、遍历与选择器成本（live vs 静态集合）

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

### 第 44 课 `【核心必学】` 安全 DOM 操作（`textContent` 防 XSS）与 `DocumentFragment` 批量更新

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

### 第 45 课 `【核心必学】` 事件传播：捕获、目标与冒泡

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

### 第 46 课 `【核心必学】` 事件委托与动态列表（`e.target.closest()` 铁律）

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

### 第 47 课 `【核心必学】` BOM（`window` / `location` / `history` / `navigator`）与单页路由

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

### 第 48 课 `【核心必学】` 观察者、表单、剪贴板与文件 API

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

#### 原生交互控件联动：`<details>` / `<dialog>` / `<progress>` / `<meter>`

做折叠问答、模态弹窗和进度条时，**优先用浏览器自带的语义标签，再用少量 JS 联动状态**——天然支持键盘 `Esc` / `Tab`、`Ctrl+F` 自动展开与无障碍播报，不用从零手搓 `<div>` 假控件：

- **`<details><summary>`**：零 JS 可展开/收起；需要监听或同步状态时听 `toggle` 事件（`el.open`）。
- **`<progress value="7" max="14">`**：任务进度条，JS 直接改 `el.value`。
- **`<meter value="0.72" min="0" max="1" low="0.2" high="0.8">`**：区间仪表（如磁盘占用/强度）。
- **`<dialog>`**：模态弹窗，调用 `dialog.showModal()` 自动居中加遮罩、按 `Esc` 关闭，监听 `close` 事件读 `dialog.returnValue`。

```js
const dialog = document.querySelector("#confirmDialog");
const openBtn = document.querySelector("#openConfirm");
openBtn?.addEventListener("click", () => dialog?.showModal());
dialog?.addEventListener("close", () => {
  console.log("用户选择：", dialog.returnValue || "取消");
});
```

**实操验收**：实现观察元素进入视口加载图片并调用 `io.unobserve(el)`；测试拒绝剪贴板权限时的 UI 降级提示。
<details>
<summary>参考要点</summary>
观察器在组件卸载或不再需要时必须 `disconnect()`，避免游离 DOM 泄漏。
</details>

### 第 49 课 `【核心必学】` 浏览器存储全景与同源安全边界（`localStorage` / Cookie / IndexedDB）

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

### 第 50 课 `【核心必学】` ES Modules（`import / export`）与告别全局变量污染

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

## 第九部分：JS 异步编程、事件循环与网络请求（第 51–59 课）

### 第 51 课 `【核心必学】` 为什么 JS 是单线程却能同时发 10 个请求？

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

### 第 52 课 `【核心必学】` Event Loop：调用栈、宏任务与微任务队列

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

### 第 53 课 `【核心必学】` `Promise` 链式与 `Promise.all` / `allSettled`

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

### 第 54 课 `【核心必学】` `async / await` 与 `try / catch` 错误兜底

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
### 第 55 课 `【核心必学】` `queueMicrotask` 边界与 `requestAnimationFrame` / `requestIdleCallback`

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

### 第 56 课 `【核心必学】` `fetch` 巨坑、`AbortController` 与超时竞态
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
### 第 57 课 `【核心必学】` 防抖（Debounce）、节流（Throttle）与 `passive` 滚动性能
#### 核心内容

**一句话：防抖（Debounce）、节流（Throttle）与 passive 滚动性能。**

这两个高频手写题用生活场景一秒区分（底层全靠第 39 课的**闭包**记住定时器或时间戳）：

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
### 第 58 课 `【核心必学】` 流式响应、SSE 与 `ReadableStream`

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

### 第 59 课 `【核心必学】` CORS、预检 `OPTIONS` 与凭据铁律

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

## 第十部分：浏览器渲染原理（第 60–65 课）

### 第 60 课 `【零基础必修】` 输入 URL 到像素上屏：先建立全链路地图

页面加载至少包含 4 个独立里程碑：**TTFB**（首字节到达）→ **FCP**（首个文字/背景绘制）→ **LCP**（最大首屏内容出现）→ **INP**（用户点击到下一帧视觉响应的交互延迟）。

**实操验收**：打开 `Network` + `Performance` 录制一张静态 HTML + CSS 背景图页面，标出 TTFB、DOMContentLoaded、load 与 FCP 时间点。
<details>
<summary>参考要点</summary>
分“导航与网络 → 解析与样式 → 布局绘制合成”三段；每一段都可能成为首屏慢或交互卡顿的独立瓶颈。
</details>

### 第 61 课 `【零基础必修】` 浏览器多进程架构与渲染线程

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

### 第 62 课 `【零基础必修】` HTML 字节流、预加载扫描器与 DOM 构建

- 解析器遇到普通 `<script>` 暂停建树并等待执行；`defer` 与 `type="module"` 并行下载并在 HTML 解析完后按顺序执行；`async` 下载完毕立即执行（不保顺序）。
- **预加载扫描器（Preload Scanner）** 会提前扫字节流并行拉取图片/CSS/JS，但JS 运行后动态 `document.createElement("img")` 插入的资源无法享受提前扫描。

**实操验收**：用 `Network` 瀑布图对比普通、`defer`、`async` 三种脚本与 `DOMContentLoaded`、`load` 竖线（蓝线/红线）的相对位置。
<details>
<summary>参考要点</summary>
DOM 是浏览器解析后生成的活对象树，不等同源码文本；常规业务脚本一律加 `defer` 或 `type="module"`。
</details>
### 第 63 课 `【零基础必修】` CSSOM、层叠与计算样式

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

### 第 64 课 `【核心必学】` 渲染树、布局与像素不是一回事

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

### 第 65 课 `【核心必学】` 回流、重绘与合成的排查顺序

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

## 第十一部分：Canvas 2D、动画与 Worker（第 66–72 课）

### 第 66 课 `【核心必学】` Canvas 2D 上下文、路径与状态栈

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

### 第 67 课 `【核心必学】` HiDPI 画布与 devicePixelRatio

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

### 第 68 课 `【核心必学】` 零 GC 动画循环与 `dt` 时间步长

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

### 第 69 课 `【核心必学】` Web Animations API 与 CSS 动画协作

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

### 第 70 课 `【核心必学】` `transform`、`opacity` 与图层合成

仅对**即将动画的少数节点**临时挂载 `will-change: transform`，动画结束立即移回 `auto`。全站给几百张卡片常驻 `will-change: transform` 会创建大量 GPU 纹理图层，暴增显存甚至在低端手机崩溃。

**实操验收**：打开 DevTools `Layers` 面板对比滥用常驻 `will-change` 与按需开启的显存与图层数差异。
<details>
<summary>参考要点</summary>
位移一律用 `transform: translate3d(x, y, 0)` 而非 `top`/`left`；`filter: blur(...)` 大面积动画极耗 GPU 填充率。
</details>

### 第 71 课 `【核心必学】` Web Worker、消息协议与 Transferable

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

### 第 72 课 `【核心必学】` `OffscreenCanvas`、缩放裁剪与 Blob 图像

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

## 第十二部分：性能诊断、安全工程、面试与综合实战（第 73–79 课）

### 第 73 课 `【核心必学】` DevTools Performance：定位长任务与交互延迟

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

### 第 74 课 `【核心必学】` Memory：游离 DOM、监听器与闭包泄漏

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

### 第 75 课 `【核心必学】` Shadow DOM、槽与 Web Components 生命周期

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

### 第 76 课 `【核心必学】` CSP、iframe sandbox 与第三方脚本隔离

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

### 第 77 课 `【核心必学】` 与 Vue、React 和 H5 框架的衔接

无论 React Fiber 还是 Vue 响应式，最终都落回同一套浏览器原语：微任务批量刷新、DOM 补丁、事件委托与合成器渲染。
- 虚拟 DOM diff 降低手写 DOM 复杂度，但**不消除真实布局重排与大列表渲染成本**。
- 框架组件卸载钩子（`useEffect` 清理、`onUnmounted`）必须接管第 74 课清理清单中的全部资源。

**实操验收**：在任意框架组件中同时治理一个长列表（虚拟滚动或分页）、一个 Canvas 组件与一个 `ResizeObserver`，验证卸载后零残留。
<details>
<summary>参考要点</summary>
框架层优化（`memo`/`computed`）是否生效，最终由 DevTools `Performance` 主线程轨道裁决。
</details>

### 第 78 课 `【求职考证】` JS 与浏览器高频面试 5 连问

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

### 第 79 课 `【进阶精通】` 纯 JS 异步关键词防抖搜索器（零框架综合实战）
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
| 高清屏 Canvas 文字/线条模糊 | 仅设 CSS 尺寸未按 `devicePixelRatio` 扩缓冲 | Elements 比较 `canvas.width` 与渲染尺寸 | 按第 67 课 `fitCanvasHiDPI` 重设缓冲 |
| 搜索框偶现旧结果覆盖新结果 | 网络竞态无取消机制 | `Network` 看慢请求晚于快请求完成 | 接入 `AbortController` + 清理定时器 |
| 跨域请求报 `CORS policy` | 服务端缺头或 `*` 与凭据混用 | `Network` 查 `OPTIONS` 与 `Access-Control-*` | 服务端配精确来源头；开发期配代理 |
| 单页应用刷新后返回 404 | 服务端未配置 History SPA Fallback | `Network` 看文档请求状态码 | Nginx `try_files $uri /index.html` |
| 页面长时间使用内存持续上涨 | 未销毁定时器/监听器/观察器/Worker/ObjectURL | `Memory` 三次堆快照筛 `Detached` | 对照第 74 课清理清单补全 `abort`/`disconnect` |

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

### 附录 E：零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`DOM`** | Document Object Model | 浏览器把网页 HTML 变成的节点树，JS 靠改它更新页面 |
| **`WCAG`** | Web Content Accessibility Guidelines | 网页无障碍标准（对比度、键盘可达、读屏支持） |
| **`SaaS`** | Software as a Service | 软件即服务：按月/年订阅的云端软件 |
| **`CLS`** | Cumulative Layout Shift | 累积布局偏移：加载时元素乱跳的程度（越接近 0 越好） |
| **`CDN`** | Content Delivery Network | 内容分发网络：把静态资源缓存到离用户最近的节点加速 |
| **`GPU`** | Graphics Processing Unit | 图形处理器（显卡），专管画面渲染、视频编解码和 AI 并行计算 |
| **`URL`** | Uniform Resource Locator | 统一资源定位符，就是浏览器地址栏里完整的网址 |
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
