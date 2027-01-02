# HTML5 + CSS3 + JavaScript 前端全链路（15 课）

### 第 1 课 网页与 Web 标准

#### 1. 网页、HTML 与 Web 标准

##### 1.1 网页与网站

- **网页**：浏览器里打开的**单个页面**，本质是一个 `.html` 文件。
- **网站**：一堆相关网页的集合（如首页、商品页、购物车页）。

##### 1.2 HTML 是什么

**`HTML`**：全称 **`HyperText Markup Language`**（**超文本标记语言**）：

- **超文本**：它不只是干巴巴的文字，还能装**图片、声音、视频、链接**。
- **标记语言**：用一对对**标签**（比如 `<h1>...</h1>`）告诉浏览器：这是大标题，那是正文。

##### 1.3 请求流程、架构与三件套

```text
输入网址 → 浏览器发请求 → 服务器返回网页文件 → 浏览器把网页画出来
```

| 架构 | 是什么 | 怎么用 | 例子 |
| :--- | :--- | :--- | :--- |
| **B/S** | 浏览器 / 服务器 | **打开网址就能用**，不用装软件 | 淘宝网页、知乎网页 |
| **C/S** | 客户端 / 服务器 | **得先下载安装**，体验强但更新麻烦 | 微信电脑版、英雄联盟 |

> **重点记这一句**：我们做网页，讲求 **Web 标准**，核心就是把 **结构、样式、行为** 分开写：各管各的，以后好改也不容易乱。

| 三件套（扩展名） | 干嘛用 | 打个比方 |
| :--- | :--- | :--- |
| **HTML**（`.html`） | **结构**（有什么内容） | 人体骨架 / 毛坯房 |
| **CSS**（`.css`） | **样式**（长什么样） | 衣服化妆 / 室内装修 |
| **JavaScript**（`.js`） | **行为**（怎么动起来） | 动作表情 / 水电开关 |

#### 2. 第一个 HTML 页面

按 3 步运行：

1. **建文件**：桌面建个英文文件夹 `my-web`，里面新建文本文档，改名叫 **`index.html`**。
2. **写代码**：复制下面代码粘进去，`Ctrl + S` 保存。
3. **打开看**：**双击 `index.html`**，浏览器就会把它画出来。

```html-demo
<!doctype html>
<!-- 声明：我写的是现代 HTML5 网页（必须放第 1 行） -->
<!-- 整个网页的最大容器，zh-CN 表示中文 -->
<html lang="zh-CN">
<head>
  <!-- 编码设置：不写它，中文会变乱码！ -->
  <meta charset="utf-8">
  <!-- 手机适配：以后写手机页必加 -->
  <meta
    name="viewport"
    content="width=device-width, initial-scale=1"
  >
  <!-- 浏览器标签页上的文字 -->
  <title>我的第一个网页</title>
</head>
<body>
  <!-- 真正给用户看的东西，全部写在这里面！ -->
  <h1>你好！这是我的第一个网页</h1>
  <p title="鼠标停在这里会有小提示">我刚写下人生第一段 HTML 代码。</p>
  <button type="button">我是个按钮</button>
</body>
</html>
```

**成功了长这样**：标签页显示 **`我的第一个网页`**，白纸里出现大标题、一段话和一个按钮。

#### 3. HTML 基本结构

| 标签 | 记住这句话就够了 |
| :--- | :--- |
| **`<!doctype html>`** | 放**第 1 行**，告诉浏览器按 **HTML5** 来解析 |
| **`<html>`** | 包住整个网页的最大盒子 |
| **`<head>`** | 放**给浏览器看的设置**（编码、标题、手机缩放） |
| **`<meta charset="utf-8">`** | **防止中文乱码**，每次必写 |
| **`<meta name="viewport" content="width=device-width, initial-scale=1">`** | 让网页在**手机上**按正常比例缩放（固定写法，直接抄） |
| **`<title>`** | 浏览器**标签页**上显示的标题 |
| **`<link rel="icon" href="./favicon.ico">`** | 浏览器标签页上的**小图标**（`favicon`） |
| **`<meta name="description" content="...">`** | 搜索引擎结果里显示的**网页简介** |
| **`<meta property="og:title" content="...">`** | 转发到微信/飞书等平台时的卡片标题（配 `og:image` 设封面） |
| **`<body>`** | 放**给用户看的内容**（标题、文字、图、按钮） |

**标签写法的 4 条规矩**：

- **成对出现**：大部分标签有头有尾，如 `<p>` 开始，`</p>` 结束；少数**单标签**（`<br>`、`<hr>`、`<img>`）自己就能闭合。
- **空标签不写 `/`** ：现代 **HTML5** 推荐写 `<meta charset="utf-8">`、`<img>`、`<br>`（见到带 `/` 的旧写法也正常）。
- **属性写在开始标签里**：像 `<p title="提示文字">`，`title` 是**属性名**，引号里是**属性值**。
- **统一写小写**：HTML 虽然不区分大小写（`<P>` 和 `<p>` 都能跑），但**咱们统一写小写**，干净又规范。

#### 4. 常见问题

- **中文变成「浣犲ソ」乱码？** 检查 `<head>` 里有没有写 **`<meta charset="utf-8">`**，并确认保存编码是 **`UTF-8`**。

### 第 2 课 开发工具VS Code

#### 1. 安装与首次运行

1. **装软件**：打开 [VS Code 官网](https://code.visualstudio.com/) 下载安装稳定版。
2. **装必备插件**：左侧方块图标搜索安装 **`Chinese (Simplified)`**（中文包）和 **`Live Server`**（保存自动刷新）。
3. **打开项目**：「文件 → 打开文件夹」，选择第 1 课的 `my-web`。
4. **新建并运行**：新建 `index.html`，输入 `!` 按 `Tab` 生成骨架，写 `<h1>你好</h1>`，`Ctrl + S` 保存，右键 **`Open with Live Server`**。

> **注意**：`F12` 是**浏览器**的开发者工具快捷键，不是 **VS Code** 的快捷键。写代码优先用 `Live Server`（`http://`），别一直双击 `file://`。

#### 2. 插件清单与常用快捷键

| 插件名 | 作用 |
| :--- | :--- |
| **`Chinese (Simplified)`** | 中文界面语言包 |
| **`Live Server`** | 保存自动刷新浏览器（替代老旧 `open in browser`） |
| **`Prettier`** | 自动格式化对齐代码 |
| **`Auto Rename Tag`** | 改开始标签时自动同步结束标签 |
| **`Code Spell Checker`** | 拼写检查，少犯低级拼写错误 |
| **`CSS Peek`** | 在 HTML 里直接跳转查看对应 CSS 样式 |
| **`HTML CSS Support`** | 在 HTML 的 `class` 属性里自动补全 CSS 类名 |
| **`JavaScript (ES6) code snippets`** | 常用 JS / ES6 代码片段快捷补全 |
| **`ESLint`** | 检查 JavaScript 语法与常见代码问题 |
| **`One Dark Pro`** | 经典暗色配色主题（可选，按个人喜好安装） |

| 操作 | 按键（Win / Mac） | 作用 |
| :--- | :--- | :--- |
| **生成骨架** | `!` + `Tab` | 一键生成完整 **HTML5** 结构 |
| **自动排版** | `Shift + Alt + F` / `Shift + Option + F` | 对齐缩进，整理乱代码 |
| **注释切换** | `Ctrl + /` / `Cmd + /` | 注释或取消当前行 |
| **复制当前行** | `Shift + Alt + ↓` / `Shift + Option + ↓` | 快速复制相似代码 |
| **元素检查** | `F12`（点左上角小箭头） | 点网页元素直接定位标签 |

#### 3. Emmet 常用缩写

输入缩写按 **`Tab`** 自动展开（前身 `Zen Coding`）：

| 缩写 + `Tab` | 生成结果 | 说明 |
| :--- | :--- | :--- |
| **`!`** | 完整 HTML5 文档骨架 | 新建页起步 |
| **`div*3`** | 3 个 `<div></div>` | `*` 重复生成 |
| **`ul>li*3`** | `<ul>` 内套 3 个 `<li>` | `>` 父子嵌套 |
| **`div+p`** | `<div>` 后跟 `<p>` | `+` 兄弟并排 |
| **`.demo` / `div.demo` / `#two`** | 带 `class` / `id` 的 `<div>` | 快速写类名与 ID |
| **`.demo$*3`** | `demo1`、`demo2`、`demo3` | `$` 自动递增 |

#### 4. 常见问题与 F12 技巧

| 现象 | 原因 | 处理 |
| :--- | :--- | :--- |
| **`!` 不生成骨架** | 后缀不是 `.html` 或语言模式不对 | 确认后缀与右下角 `HTML` 模式 |
| **标签原样显示** | 用了中文全角 `< > / "` | 切英文输入法重打符号 |
| **没有 Live Server** | 没装插件或未打开文件夹 | 装插件并用「打开文件夹」打开 |
| **F12 找不到标签** | 停在别的面板 | 切 `Elements`，点左上角箭头选元素 |

- **F12 常用操作**：`Ctrl + 滚轮` 放大字号，`Ctrl + 0` 还原；`Network` 筛选 `404` 查裂图/缺失文件；`Ctrl + Shift + M` 切换手机视图。

### 第 3 课 常用 HTML 标签

#### 1. 标题、段落与注释

- **`<h1>` ~ `<h6>`**：数字越小字越大，自动加粗、独占一行；**一页只留 1 个 `<h1>`**。
- **`<p>`**：段落标签（代码里直接回车**不会换行**）。
- **`<br>`**：强制换行。
- **`<hr>`**：水平分隔线。
- **`<!-- -->`**：HTML 注释（**不会显示**在页面里）。

```html-demo
<!-- 这是 HTML 注释：页面里看不见 -->
<h1>H1 一级标题</h1>
<h2>H2 二级标题</h2>
<h3>H3 三级标题</h3>
<h4>H4 四级标题</h4>
<h5>H5 五级标题</h5>
<h6>H6 六级标题</h6>
<hr>
<p>代码里
换行了，但网页里还是连在一起。</p>
<p>加 br 才能真换行：<br>掉到下一行了。</p>
```

#### 2. 文本强调与装饰

- **推荐语义标签**：
  - **`<strong>`**：重点加粗（替代 `<b>`）。
  - **`<em>`**：强调斜体（替代 `<i>`）。
  - **`<ins>`**：新增 / 下划线（替代 `<u>`）。
  - **`<del>`**：删除线（替代 `<s>`）。
- **已废弃**：早年 **`<font>`** 标签在 **HTML5** 已废弃，颜色与字号改用 CSS。

```html-demo
<p><strong>重点加粗（strong）</strong>，普通 <b>加粗（b）</b>。</p>
<p><em>强调斜体（em）</em>，普通 <i>斜体（i，常放图标）</i>。</p>
<p><u>下划线（u）</u>，<s>原价 99（s）</s>，现价 <mark>19.9（mark）</mark>。</p>
<p>价格改动：<del>¥199</del> <ins>¥99</ins>（del 删除 / ins 新增）。</p>
<p>上下标：H<sub>2</sub>O、x<sup>2</sup>（sub 下标 / sup 上标）。</p>
<blockquote>学网页最好的方式是多动手敲代码。</blockquote>
<pre><code>第 1 行：这里   保留多个空格
第 2 行：换行也原样保留</code></pre>
```

#### 3. 图像 `<img>` 与路径（相对路径 / 绝对路径）

- **`<img>` 常用属性**（旧属性 `border` 已过时，边框改用 CSS）：
  - **`src`**：图片地址。
  - **`alt`**：图裂了或读屏软件朗读的文字（**必写**）。
  - **`title`**：鼠标悬停时的提示文字。
  - **`width`**：提前留出宽度，防页面抖动。
  - **`height`**：提前留出高度，防页面抖动。
  - **`loading="lazy"`**：首屏以下图片懒加载（**首屏大图别加**，会拖慢首屏显示）。

```html-demo
<figure>
  <img
    src="data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' width='260' height='110'%3E%3Crect width='260' height='110' rx='10' fill='%23dbeafe'/%3E%3Ccircle cx='56' cy='55' r='26' fill='%232563eb'/%3E%3Ctext x='96' y='50' font-size='16' fill='%230f172a' font-family='sans-serif'%3E%E9%A3%8E%E6%99%AF%E7%A4%BA%E4%BE%8B%E5%9B%BE%3C/text%3E%3Ctext x='96' y='74' font-size='12' fill='%23475569' font-family='sans-serif'%3Eimg + figure + figcaption%3C/text%3E%3C/svg%3E"
    alt="蓝色示例图片"
    title="悬停提示：这是一张示例图"
    width="260"
    height="110"
    loading="lazy"
  >
  <figcaption>图 1：figure + figcaption 配图注</figcaption>
</figure>
<p>
  <strong>图裂时 alt 救场：</strong>
  <img
    src="missing.png"
    alt="（这里本来是一只小猫）"
    width="160"
  >
</p>
<p>
  <strong>内联 SVG 矢量图标（放大不糊，图形参数不用背）：</strong>
  <svg
    width="28"
    height="28"
    viewBox="0 0 28 28"
    role="img"
    aria-label="笑脸图标"
    style="vertical-align:middle;"
  >
    <circle
      cx="14"
      cy="14"
      r="12"
      fill="#facc15"
      stroke="#ca8a04"
      stroke-width="2"
    />
    <circle cx="10" cy="11" r="1.8" fill="#0f172a" />
    <circle cx="18" cy="11" r="1.8" fill="#0f172a" />
    <path
      d="M9 17c1.5 2.5 8.5 2.5 10 0"
      fill="none"
      stroke="#0f172a"
      stroke-width="2"
      stroke-linecap="round"
    />
  </svg>
</p>
```

**相对路径规则**（禁写死 `C:\Users\...`，文件名用小写英文 + 短横线）：

```text
my-web/
├── index.html          ← 当前文件
├── logo.png            ← 同级：./logo.png
├── images/
│   └── cat.webp        ← 下一级：./images/cat.webp
└── pages/
    └── about.html      ← 上一级：../images/cat.webp
```

- **`./`**：当前文件夹。
- **`/`**：进入下一级文件夹。
- **`../`**：退回上一级文件夹。
- **多尺寸响应式图 `<picture>`**：`<picture><source media="(max-width:600px)" srcset="small.webp"><img src="big.webp" alt="..."></picture>`（手机加载小图、电脑加载大图）。

**绝对路径规则**（常见 3 种写法）：

- **本地盘符绝对路径（❌ 严禁写进网页）**：如 `C:\Users\你\Desktop\cat.webp` 或 `/Users/you/cat.webp`——**只在你这台电脑有效**，换台电脑或上传到服务器立刻裂图。
- **站点根绝对路径（`/` 开头）**：如 `/images/cat.webp`——固定从**网站根目录**开始找（适合 `Live Server` 或正式域名；直接双击 `file://` 打开会找不到）。
- **网络绝对路径（`https://` 开头）**：如 `https://example.com/images/cat.webp`——直接引用网上公开图片（**依赖联网**，对方删图或防盗链也会裂图）。

| 路径类型 | 示例 | 适合场景 | 注意事项 |
| :--- | :--- | :--- | :--- |
| **相对路径（推荐）** | `./images/cat.webp`、`../logo.png` | **日常项目首选**，整包搬家不裂图 | 注意当前文件所在层级 |
| **站点根绝对路径** | `/images/cat.webp` | `Live Server` / 正式网站部署 | 双击 `file://` 打开会失效 |
| **网络绝对路径** | `https://example.com/cat.webp` | 引用外部图床 / CDN | 断网、删图或防盗链会裂图 |
| **本地盘符绝对路径** | `C:\Users\...\cat.webp` | **禁止使用** | 换设备必裂图 |

#### 4. 超链接 `<a>`

- **`<a>` 常用属性**：
  - **`href`**：网址 / 空链接 `#` / 页内锚点 `#marker` / 跨页锚点 `b.html#marker` / `mailto:` / `tel:`。
  - **`target`**：`_self`（当前，默认） / `_blank`（新标签） / `_parent`（父窗口） / `_top`（顶层）。
  - **`rel="noopener noreferrer"`**：配 `target="_blank"` 防新开页反向控制原页。
  - **`download`**：点击直接下载文件而非预览，如 `<a href="./resume.pdf" download>下载简历</a>`（仅同源链接稳定生效）。
  - **锚点写法**：目标元素加 **`id="marker"`**（取代旧 `<a name="marker">`）。

```html-demo
<p><a href="#marker">页内锚点跳转</a></p>
<p>
  <a
    href="https://developer.mozilla.org/zh-CN/"
    target="_blank"
    rel="noopener noreferrer"
  >新标签打开 MDN（安全写法）</a>
</p>
<p><a href="mailto:hi@example.com">发邮件</a> · <a href="tel:4001234567">打电话</a></p>
<hr>
<p id="marker">已跳到 #marker</p>
```

#### 5. 特殊字符

在 HTML 里，`<`、`>`、`&` 等符号直接打会被浏览器当成标签；想原样显示这些**特殊字符**，必须写成对应的 **HTML 实体**（末尾**必带 `;`**；先熟记 `&lt;`、`&gt;`、`&amp;`）：

| 显示 | 实体写法 | 说明 |
| :--- | :--- | :--- |
| **空格** | `&nbsp;` | 不换行空格 |
| **`<` / `>`** | `&lt;` / `&gt;` | 小于号 / 大于号（**别写反**） |
| **`"` / `&`** | `&quot;` / `&amp;` | 双引号 / 和号 |
| **`©` / `®`** | `&copy;` / `&reg;` | 版权 / 注册商标 |
| **`¥` / `°`** | `&yen;` / `&deg;` | 人民币 / 摄氏度 |
| **`±` / `×` / `÷`** | `&plusmn;` / `&times;` / `&divide;` | 正负 / 乘 / 除 |
| **`²`** | `&sup2;` | 平方上标 |

```html-demo
<p>显示标签：&lt;p&gt;文字&lt;/p&gt;；温度：26&deg;C；价格：&yen;99。</p>
```

#### 6. 列表（`<ul>` / `<ol>` / `<dl>`）

- **`<ul>`、`<ol>` 与 `<li>`**：无序列表和有序列表里只直接放 `<li>`。
- **`<dl>`、`<dt>` 与 `<dd>`**：名词解释用定义列表，标题与解释成对出现。
- **常见类型**：`ul` 符号有 `disc` / `square` / `circle`；`ol` 的 `type` 有 `1` / `A` / `a` / `I` / `i`，加 `reversed` 倒序；做导航时常用 `<ul><li><a>...</a></li></ul>`，去掉小圆点交给后续 **CSS**。

```html-demo
<h3>购物清单（ul + 嵌套）</h3>
<ul>
  <li>牛奶
    <ul>
      <li>纯牛奶</li>
      <li>酸奶</li>
    </ul>
  </li>
  <li>面包</li>
</ul>
<h3>步骤（ol）</h3>
<ol type="A" start="1">
  <li>洗菜切菜</li>
  <li>热锅倒油</li>
  <li>翻炒出锅</li>
</ol>
<h3>倒序榜单（ol reversed）</h3>
<ol reversed start="3">
  <li>冠军：HTML5</li>
  <li>亚军：CSS3</li>
  <li>季军：JavaScript</li>
</ol>
<h3>名词解释（dl / dt / dd）</h3>
<dl>
  <dt>HTML</dt>
  <dd>网页的内容骨架。</dd>
  <dt>CSS</dt>
  <dd>网页的外观样式。</dd>
</dl>
```

#### 7. 数据表格 `<table>`

- **原则**：表格只放二维数据，**绝不用来给网页排版**。
- **核心标签逐个认识**（按书写顺序）：

| 标签 / 属性 | 中文含义 | 作用与写法要点 |
| :--- | :--- | :--- |
| **`<table>`** | 表格容器 | 最外层包裹标签，所有表格内容都写在它里面 |
| **`<caption>`** | 表格标题 | 紧跟 `<table>` 后面，默认显示在表格上方 |
| **`<colgroup>` / `<col>`** | 列分组 / 列 | 放在 `<caption>` 后、`<thead>` 前，配合 `span="2"` 统一给多列设样式 |
| **`<thead>`** | 表头区 | 包裹列名那一行（内部放 `<tr>` 和 `<th>`） |
| **`<tbody>`** | 表体区 | 包裹真正的数据行（内部放 `<tr>` 和 `<td>`；一张表可写多个 `<tbody>`） |
| **`<tfoot>`** | 表尾区 | 包裹合计、汇总或备注行 |
| **`<tr>`** | 表格一行 | table row，里面只能直接放 `<th>` 或 `<td>` |
| **`<th>`** | 表头单元格 | table header，文字默认加粗居中；加 `scope="col"`（列头）或 `scope="row"`（行头）便于读屏识别 |
| **`<td>`** | 数据单元格 | table data，放具体数据 |
| **`colspan` / `rowspan`** | 合并单元格 | `colspan="2"` **横跨 2 列**，`rowspan="2"` **竖跨 2 行**；被合并占用的格子**不要再多写 `<td>`** |

```html-demo
<style>
  table { border-collapse: collapse; width: 100%; font-size: 13px; color: #0f172a; background: #ffffff; }
  th, td { border: 1px solid #94a3b8; padding: 6px 8px; text-align: center; color: #0f172a; }
  thead th { background: #e2e8f0; color: #0f172a; }
  tfoot td { background: #f8fafc; font-weight: 700; color: #0f172a; }
</style>
<table>
  <caption><strong>月度学习与开支记录</strong></caption>
  <colgroup>
    <col span="2" style="background:#eff6ff;">
    <col style="background:#fef9c3;">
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
      <td rowspan="2">1 月<br>（rowspan="2"）</td>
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
      <td colspan="2">合计（tfoot）</td>
      <td>¥180</td>
    </tr>
  </tfoot>
</table>
```

- **合并口诀**：跨列用 **`colspan`**（横向），跨行用 **`rowspan`**（纵向），写完合并记得删掉被挤占的 `<td>`。

**`<colgroup>` 与 `<col>` 整列控制**：

- **干嘛用**：不用给几十个 `<td>` 逐个写样式，一次给**整列**统一设宽度或底色。
- **放哪里**：必须紧跟 `<caption>` 后面、**`<thead>` 前面**。
- **`span` 属性**：`<col span="2">` 表示同时控制连续的 **2 列**（不写默认 1 列）。
- **新手易踩坑**：`<col>` 上设 **`background`** 和 **`width`** 有效，但设文字颜色 **`color`** 或 **`text-align`** **不生效**（文字样式要写到 `th` / `td` 上）。

**表格细边框、留白与对齐方式**：

- **细边框（告别丑双线）**：浏览器默认相邻单元格各自画一条边框，看起来是**双层粗线**（`border-collapse: separate`）；加一句 **`border-collapse: collapse;`** 就能合并成干净的 **1px 细线**。
- **单元格留白**：用 **`padding`** 让文字别贴着边框线（替代旧属性 `cellpadding`）。
- **水平对齐（`text-align`）**：专业表格习惯——**文字左对齐（`left`）**、**表头居中（`center`）**、**金额/数字右对齐（`right`）**，小数点更好比大小。
- **垂直对齐（`vertical-align`）**：跨行（`rowspan`）或行高较大时，用 **`top`（顶对齐）/ `middle`（居中，默认）/ `bottom`（底对齐）**。
- **宽表防撑破手机屏**：外层套 **`<div style="overflow-x:auto;"><table>...</table></div>`**，窄屏可左右滑动，不会撑爆整页。
- **斑马纹与悬停高亮**：行多时加 **`tbody tr:nth-child(even)`**（隔行淡底色）与 **`tbody tr:hover`**（鼠标移上变亮），看数据不容易串行。
- **标题位置**：`<caption>` 默认在表上方，想放表下方可写 **`caption-side: bottom;`**。

```html-demo
<style>
  .t-wrap { display: flex; flex-wrap: wrap; gap: 14px; font-size: 12.5px; color: #0f172a; }
  .t-demo { background: #ffffff; color: #0f172a; }
  .t-demo th, .t-demo td { border: 1px solid #64748b; padding: 6px 10px; color: #0f172a; }
  .t-sep { border-collapse: separate; border-spacing: 3px; }
  .t-col { border-collapse: collapse; }
  .t-col tbody tr:nth-child(even) { background: #f1f5f9; }
  .t-col tbody tr:hover { background: #fef9c3; }
</style>
<div class="t-wrap">
  <table class="t-demo t-sep">
    <caption><strong>默认双线（separate）</strong></caption>
    <tr><th>项目</th><th>金额</th></tr>
    <tr><td>书本</td><td>¥60</td></tr>
  </table>
  <table class="t-demo t-col">
    <caption><strong>细边框 + 斑马纹（collapse）</strong></caption>
    <colgroup>
      <col style="width:90px;">
      <col style="width:76px;background:#eff6ff;">
    </colgroup>
    <thead><tr><th>项目</th><th>金额</th></tr></thead>
    <tbody>
      <tr><td style="text-align:left;">左对齐文字</td><td style="text-align:right;">¥60.00</td></tr>
      <tr><td style="text-align:left;">第二行（悬停试）</td><td style="text-align:right;">¥120.50</td></tr>
      <tr><td style="vertical-align:top;height:44px;text-align:left;">顶对齐 top</td><td style="vertical-align:bottom;text-align:right;">底对齐 bottom</td></tr>
    </tbody>
  </table>
</div>
```

**已退役的旧 HTML4 属性对照表**（了解即可，老代码里能看懂，新项目一律用右侧 CSS）：

| 已过时旧写法（HTML4） | 现代 CSS 写法 | 作用 |
| :--- | :--- | :--- |
| **`border="1"`** | `border: 1px solid ...;` + **`border-collapse: collapse;`** | 合并干净细边框 |
| **`cellpadding="8"`** | `th, td { padding: 8px; }` | 单元格内文字留白 |
| **`cellspacing="0"`** | `border-spacing: 0;` 或 **`border-collapse: collapse;`** | 单元格之间缝隙 |
| **`align="center"`** | `text-align: left / center / right;` | 水平对齐 |
| **`valign="top"`** | `vertical-align: top / middle / bottom;` | 垂直对齐 |

#### 8. 表单与常用控件

```html-demo
<form
  method="post"
  action="result.html"
  enctype="multipart/form-data"
  style="font-size:13px;line-height:1.9;"
>
  <fieldset style="border:1px solid #94a3b8;border-radius:8px;padding:10px 12px;">
    <legend style="padding:0 6px;font-weight:700;">用户信息（fieldset + legend）</legend>

    <label for="u-name">姓名：</label>
    <input
      id="u-name"
      type="text"
      name="username"
      maxlength="20"
      placeholder="请输入姓名"
      required
    >
    <br>

    <label for="u-pwd">密码：</label>
    <input
      id="u-pwd"
      type="password"
      name="pwd"
      placeholder="请输入密码"
    >
    <br>

    <label for="u-mail">邮箱：</label>
    <input
      id="u-mail"
      type="email"
      name="email"
      placeholder="name@example.com"
    >
    <br>

    性别：
    <input
      id="g-m"
      type="radio"
      name="gender"
      value="m"
      checked
    >
    <label for="g-m">男</label>
    <input
      id="g-f"
      type="radio"
      name="gender"
      value="f"
    >
    <label for="g-f">女</label>
    <br>

    爱好：
    <input
      id="h-1"
      type="checkbox"
      name="hobby"
      value="html"
      checked
    >
    <label for="h-1">HTML</label>
    <input
      id="h-2"
      type="checkbox"
      name="hobby"
      value="css"
    >
    <label for="h-2">CSS</label>
    <br>

    <label for="u-city">城市：</label>
    <select id="u-city" name="city">
      <option value="bj" selected>北京</option>
      <option value="sh">上海</option>
      <option value="sz">深圳</option>
    </select>
    <br>

    <label for="u-bio">简介：</label><br>
    <textarea
      id="u-bio"
      name="bio"
      cols="32"
      rows="2"
      placeholder="多行文本域 textarea"
    ></textarea>
    <br>

    只读（会提交）：
    <input
      type="text"
      name="role"
      value="学员"
      readonly
      style="width:70px;"
    >
    禁用（不提交）：
    <input
      type="text"
      name="ban"
      value="不可改"
      disabled
      style="width:70px;"
    >
    <input
      type="hidden"
      name="usercode"
      value="123"
    >
    <br>

    <label for="u-file">附件：</label>
    <input
      id="u-file"
      type="file"
      name="files"
    >
    <div style="margin-top:8px;">
      <button type="submit">提交</button>
      <input type="reset" value="重填">
      <input type="button" value="普通按钮（配 JS）">
    </div>
  </fieldset>
</form>
```

- **`<form>` 属性**：
  - **`action`**：提交目标地址。
  - **`method`**：`get`（拼在网址后，**密码禁用**） / `post`（放请求体，日常首选）。
  - **`enctype="multipart/form-data"`**：含 `<input type="file">` 上传文件时**必加**。
- **`<input>` 10 种经典 `type`**：
  - **`text`**：单行文本（默认）。
  - **`password`**：密码框。
  - **`checkbox`**：复选框（同组 `name` 相同）。
  - **`radio`**：单选框（同组 `name` 相同且写 `value`）。
  - **`submit`**：提交按钮（现代开发常用 **`<button type="submit">`**）。
  - **`reset`**：重置按钮。
  - **`button`**：普通按钮（配合 JS 使用）。
  - **`image`**：图片按钮（`<input type="image" src="login.gif" alt="登录">`）。
  - **`file`**：文件选择框。
  - **`hidden`**：**隐藏控件**（页面不显示、不占位置，但随表单照常提交 `name=value`）。
- **`<input>` 常用 HTML5 新 `type`**（自带格式校验与手机键盘适配）：
  - **`email`**：邮箱输入框。
  - **`url`**：网址输入框。
  - **`search`**：搜索框（带清空按钮）。
  - **`number`**：数字输入框（可配 `min` / `max` / `step`）。
  - **`date`**：日期选择器。
- **控制属性**：
  - **`name`**：字段名（**不写不提交**）。
  - **`value`**：初始值（`radio`、`hidden` 必写）。
  - **`placeholder`**：输入框内的灰色提示文字（不会随表单提交）。
  - **`required`**：提交前必填校验。
  - **`autocomplete`**：控制浏览器自动填充（如 `autocomplete="off"` 关闭验证码联想）。
  - **`inputmode="numeric"`**：手机端聚焦时直接弹出数字键盘（验证码、金额常用）。
  - **`pattern`**：简单格式校验（如 `pattern="\d{6}"` 限制 6 位数字）。
  - **`size`**：可见宽度。
  - **`maxlength`**：最大字符数。
  - **`checked`**：默认选中。
  - **`readonly`**：只读（**会提交**） vs **`disabled`**：禁用（**不提交**）。
- **配套标签**：
  - **`<label for="id">`**：点击文字即可聚焦对应控件。
  - **`<select>`**：下拉选择框，支持 `size`、`multiple` 等属性。
  - **`<option>`**：下拉选项，`selected` 可设置默认选中。
  - **`<datalist>`**：输入联想候选框（既能自己打字，也能下拉选，配 `<input list="id">`）。
  - **`<textarea cols rows>`**：多行文本框。
  - **`<fieldset>`**：把一组相关表单控件放进同一分组。
  - **`<legend>`**：为所在 `<fieldset>` 提供分组标题。

```html-demo
<label for="u-lang">想学的方向（datalist 可输可选）：</label>
<input id="u-lang" list="lang-list" placeholder="输入或点开选择">
<datalist id="lang-list">
  <option value="HTML5">
  <option value="CSS3">
  <option value="JavaScript">
</datalist>
```

> **`hidden` 安全红线**：`<input type="hidden">` 只是**看不见**，并非加密！按 **F12** 就能看到并修改 `value`。**严禁**放密码、密钥、价格或权限标志，后端必须重校。

#### 9. 音视频（`<audio>` / `<video>`）

- **音视频常用属性**：
  - **`src`**：地址（音频 `mp3 / wav / ogg`，视频优先 **`mp4`**）。
  - **`controls`**：显示播放控件。
  - **`loop`**：循环播放。
  - **`autoplay`**：自动播放（现代浏览器须同时加 **`muted`**）。
  - **`muted`**：静音播放。
  - **`preload`**：`auto` / `none`（有 `autoplay` 时忽略）。
  - **`poster`**：视频封面图。
  - **`width`**：视频显示宽度。
  - **`height`**：视频显示高度。

```html-demo
<p><strong>音频（换成真实 .mp3 即可播放）：</strong></p>
<audio
  controls
  loop
  preload="none"
>
  <source src="./demo.mp3" type="audio/mpeg">
  <source src="./demo.ogg" type="audio/ogg">
  你的浏览器不支持 audio 标签。
</audio>
<p style="margin-top:8px;"><strong>视频（多 source 从上往下匹配）：</strong></p>
<video
  controls
  width="280"
  height="100"
  poster="data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' width='280' height='100'%3E%3Crect width='280' height='100' fill='%230f172a'/%3E%3Cpolygon points='128,32 128,68 156,50' fill='%23ffffff'/%3E%3Ctext x='64' y='86' font-size='11' fill='%2394a3b8' font-family='sans-serif'%3E%E6%8D%A2%E6%88%90%E7%9C%9F%E5%AE%9E+.mp4+%E8%B7%AF%E5%BE%84%E5%8D%B3%E5%8F%AF%E6%92%AD%E6%94%BE%3C/text%3E%3C/svg%3E"
>
  <source src="./movie.mp4" type="video/mp4">
  <source src="./movie.webm" type="video/webm">
  你的浏览器不支持 video 标签。
</video>
```

- **格式兼容**：主流浏览器均支持 **MP4**（首选），WebM/Ogg 备选；IE 已退役。

#### 10. 内嵌页面（`<iframe>`）

**内嵌页面 `<iframe>`** 用来在当前网页里嵌入另一个页面（如地图、文档或外链视频）：

- **`src`**：要嵌入的网页地址（`srcdoc` 可直接写一段测试 HTML）。
- **`title`**：说明小窗口是什么内容（**必写**，方便读屏器识别）。
- **`width` / `height`**：小窗口的宽高。
- **`loading="lazy"`**：滚到附近再加载，加快首屏打开速度。
- **`allowfullscreen`**：允许内嵌视频全屏播放。
- **`sandbox`**：开启安全沙箱，限制嵌入页乱跳或执行危险脚本（嵌入不可信页面时**必加**）。

```html-demo
<iframe
  title="内嵌示例卡片"
  width="320"
  height="80"
  srcdoc="<p style='font-family:sans-serif;margin:16px;'>这是一个独立的 iframe 小窗口</p>"
></iframe>
```

#### 11. 常用全局属性与折叠框

**6 个常用全局属性**（几乎可加在任意标签上）：

- **`id`**：元素的**唯一**“身份证号”（同一页不能重复；常配合锚点 `#id` 或 `<label for="id">`）。
- **`class`**：元素的**分组名**（可以重复，也能空格写多个；后续 CSS 挑样式最常用）。
- **`title`**：鼠标悬停时显示提示文字。
- **`contenteditable="true"`**：让元素文字直接在网页上可编辑。
- **`hidden`**：把任意元素隐藏且不占位置（与表单 **`<input type="hidden">`** 不同，后者用于随表单提交字段）。
- **`data-*`**：自定义数据属性（如 `<button data-id="101">删除</button>`），给元素挂上额外信息，方便后续程序读取。

```html-demo
<p title="我是悬停提示">鼠标停在这句话上 1 秒试试（title）</p>
<p
  contenteditable="true"
  style="background:#fef9c3;color:#0f172a;padding:6px 8px;border:1px dashed #ca8a04;border-radius:6px;"
>点我直接改字（contenteditable="true"）</p>
<p hidden>你看不见我（hidden）</p>
<details>
  <summary>点我展开（零 JS 原生折叠框）</summary>
  <p>用 details + summary 实现，不用写一行 JS。</p>
</details>
<p>发布时间：<time datetime="2027-01-01">2027 年 1 月 1 日</time></p>
<p>学习进度：<progress value="70" max="100">70%</progress> 70%</p>
<p>
  电量水位：
  <meter
    value="0.6"
    min="0"
    max="1"
  >60%</meter> 60%
</p>
```

**原生弹窗 `<dialog>`**（现代浏览器自带弹窗标签；加上 `open` 属性默认打开，纯 HTML 结构示例）：

```html
<dialog open>
  <p>这是一个原生 HTML5 弹窗</p>
  <form method="dialog">
    <button type="submit">关闭</button>
  </form>
</dialog>
```

#### 12. 本课标签速查表

| 类别 | 标签 | 作用 |
| :--- | :--- | :--- |
| **标题** | `<h1>` ~ `<h6>` | 一至六级标题（一页 1 个 `<h1>`） |
| **正文 / 注释** | `<p>` `<br>` `<hr>` `<!-- -->` | 段落 / 换行 / 横线 / 注释 |
| **强调 / 修订** | `<strong>` `<em>` `<mark>` `<del>` `<ins>` `<sub>` `<sup>` | 加粗 / 斜体 / 高亮 / 删改 / 上下标 |
| **引用 / 代码** | `<blockquote>` `<pre>` `<code>` | 引用 / 保留空格换行 / 行内代码 |
| **折叠 / 弹窗 / 嵌入** | `<details>` `<summary>` `<dialog>` `<iframe>` | 折叠框 / 原生弹窗 / 内嵌子页面 |
| **时间 / 进度** | `<time>` `<progress>` `<meter>` | 语义时间 / 进度条 / 度量值 |
| **列表** | `<ul>` `<ol>` `<li>` `<dl>` `<dt>` `<dd>` | 无序 / 有序 / 定义列表 |
| **媒体** | `<img>` `<picture>` `<source>` `<svg>` `<figure>` `<figcaption>` `<video>` `<audio>` | 图片 / 响应式图源 / 矢量图标 / 图注 / 音视频 |
| **链接** | `<a href target rel>` `<link rel="icon">` | 跳页 / 锚点 / 邮件 / 电话 / 标签页图标 |
| **表格** | `<table>` `<caption>` `<colgroup>` `<col>` `<thead>` `<tbody>` `<tfoot>` `<tr>` `<th>` `<td>` | 二维数据表 |
| **表单** | `<form>` `<input>` `<button>` `<label>` `<select>` `<option>` `<datalist>` `<textarea>` `<fieldset>` `<legend>` | 收集用户输入（含 `type="hidden"` 隐藏字段） |
| **盒子** | `<div>` / `<span>` | 无样式容器（见第 4 课） |

> **常见误区**：想空几格缩进别连敲空格（浏览器只认 1 个），间距统一交给后续 **CSS**。

### 第 4 课 盒子与 HTML5 语义化骨架

**`<div>`**（Division，“分区”）没有默认外观，用来把相关内容**打包成一个盒子**，方便后续整体上色、加边框、排版。

#### 1. 裸 `<div>` 与卡片打包

不加样式时 `<div>` 就是普通换行容器；包在一起后就能整体做卡片：

```html-demo
<div>裸 div 1（独占一行）</div>
<div>裸 div 2</div>

<div style="margin-top:10px;padding:12px;border:2px solid #2563eb;border-radius:10px;background:#eff6ff;color:#0f172a;width:240px;">
  <h3 style="margin:0 0 6px;">课程卡片</h3>
  <p style="margin:0 0 8px;">标题 + 介绍 + 按钮，装进同一个 div。</p>
  <button type="button">开始学习</button>
</div>
```

#### 2. 大盒子套小盒子

做网页排版就是逐层套盒子（示例 `style` 中的 `display:flex` 仅用于演示横排，CSS 课会细讲）：

```html-demo
<div style="border:2px solid #0f172a;padding:8px;border-radius:8px;background:#f8fafc;color:#0f172a;">
  <div style="background:#fee2e2;color:#0f172a;padding:6px;border-radius:4px;margin-bottom:6px;">顶部盒子（Logo + 导航）</div>
  <div style="display:flex;gap:6px;margin-bottom:6px;">
    <div style="flex:2;background:#dbeafe;color:#0f172a;padding:10px;border-radius:4px;">左边内容</div>
    <div style="flex:1;background:#dcfce7;color:#0f172a;padding:10px;border-radius:4px;">右边栏</div>
  </div>
  <div style="background:#e2e8f0;color:#0f172a;padding:6px;border-radius:4px;">底部盒子（版权）</div>
</div>
```

#### 3. `<div>` 与 `<span>` 对比

- **`<div>`**：自己占一行（大容器）。
- **`<span>`**：只包住行内几个字（不换行）。

```html-demo
<div style="background:#fef3c7;border:1px solid #d97706;padding:4px 8px;">div：独占一行</div>
<p>一句话里只给<span style="background:#fde68a;color:#b45309;font-weight:700;padding:0 4px;">这四个字</span>换色，用 span（不换行）。</p>
```

#### 4. HTML5 语义化骨架

**「语义化」一句话说透**：就是**看标签名字，就知道这块是干嘛的**。

就像搬家打包，纸箱外面写「**厨房 / 卧室 / 书房**」，比每个箱子都写「箱子」好找得多：

| 以前全用 `<div>`（看不出用途） | 现在用语义化标签（一眼看懂） | 页面里的位置 |
| :--- | :--- | :--- |
| `<div id="top">` | **`<header>`** | 页头 / Logo |
| `<div id="menu">` | **`<nav>`** | 导航栏 |
| `<div id="content">` | **`<main>`** | 中间主内容（一页 1 个） |
| `<div class="block">` | **`<section>`** | 某一段主题区块 |
| `<div class="post">` | **`<article>`** | 一篇独立文章 / 卡片 |
| `<div id="side">` | **`<aside>`** | 侧边栏 |
| `<div id="bottom">` | **`<footer>`** | 页脚 / 版权 |

> **重点记这一句**：这些标签**长相和 `<div>` 一模一样**（都是独占一行的盒子），区别只是名字有含义：自己好读代码、搜索引擎好收录（即 **SEO**）、读屏器好识别（即**无障碍 / A11y**）。

下面预览里的 `style` 只是为了给每个区域涂上不同颜色方便辨认：

```html-demo
<header style="background:#fee2e2;color:#0f172a;padding:6px 10px;border-radius:6px;">header（页头 / Logo）</header>
<nav style="background:#ffedd5;color:#0f172a;padding:6px 10px;margin-top:5px;border-radius:6px;">nav（导航栏）</nav>
<div style="display:flex;gap:6px;margin-top:5px;">
  <main style="flex:2;background:#dbeafe;color:#0f172a;padding:8px 10px;border-radius:6px;">
    <strong>main（唯一主内容）</strong>
    <section style="background:#e0f2fe;color:#0f172a;padding:6px;margin-top:5px;border:1px dashed #38bdf8;border-radius:4px;">section（主题区块）</section>
    <article style="background:#eff6ff;color:#0f172a;padding:6px;margin-top:5px;border:1px solid #93c5fd;border-radius:4px;">article（独立文章）</article>
  </main>
  <aside style="flex:1;background:#dcfce7;color:#0f172a;padding:8px 10px;border-radius:6px;">aside（侧边栏）</aside>
</div>
<footer style="background:#f1f5f9;color:#0f172a;padding:6px 10px;margin-top:5px;border-radius:6px;">footer（页脚 / 版权）</footer>
```

#### 5. 语义化使用规范

1. **纯打包排版**：放心用 `<div>`，不必强求全换成语义标签。
2. **大结构区域**：优先用 `<header>` / `<nav>` / `<main>` / `<section>` / `<article>` / `<aside>` / `<footer>`。
3. **禁止 `<div onclick>` 假装按钮**（`onclick` 是绑定点击事件的 JS 属性）：交互用 `<button>`，跳转用 `<a href>`，键盘 `Tab` 才能聚焦。
4. **`<p>` 里别塞 `<div>`**：会被浏览器强行拆开导致布局错乱。
5. **纯图标按钮补 `aria-label`**：按钮里只有图标没有文字时，加上 `aria-label="关闭"` 让读屏器读出含义。
6. **键盘 `tabindex` 原则**：优先用原生 `<button>` / `<a href>`，**不要**乱写正数 `tabindex`（如 `tabindex="2"`）打乱 `Tab` 切换顺序。

<!-- WIDGET:html5_semantic_lab -->

### 第 5 课 块级、行内与行内块

**先用生活打个比方（10 秒看懂）**：把网页想象成**写作文的横线本**，每个 HTML 标签放进去都有自己的「**占位脾气**」——这就是**显示模式（Display）**：

- **块级（`block`）= 大纸箱**：哪怕里面只写 1 个字，也**自己霸占一整行**，下一个标签只能掉到下一行。
- **行内（`inline`）= 便利贴 / 荧光笔**：有多长就占多长，**能和别人并排坐**；但**直接改宽高没用**。
- **行内块（`inline-block`）= 排排坐的小砖块**：**既能并排坐，又能自由调宽高**。

#### 1. 块级元素（`block`）：自己独占一整行

- **4 个特点**：
  1. **独占一行**：前后自动换行，不能和别的块级并排。
  2. **默认铺满整行**：不写宽度时，宽度等于外层容器的 **100%**。
  3. **听话能调宽高**：写 `width`、`height` 都生效。
  4. **肚量大**：里面一般能装其他块级或行内标签。
- **常见代表标签**：`div`、`p`、`h1`–`h6`、`ul`、`ol`、`li`、`header`、`nav`、`main`、`section`、`article`、`aside`、`footer`、`table`、`form`。

```html-demo
<div style="background:#fee2e2;color:#0f172a;border:2px solid #dc2626;padding:6px;margin-bottom:6px;width:220px;">
  块级盒子 1（设了 width: 220px）
</div>
<div style="background:#fee2e2;color:#0f172a;border:2px solid #dc2626;padding:6px;width:220px;">
  块级盒子 2（右边明明空着，我还是换行）
</div>
```

> **观察重点**：盒子 1 右边还空着一大截，但盒子 2 **依然自动掉到下一行**——这就是「**独占一行**」。

#### 2. 行内元素（`inline`）：只占字那么宽，能并排

- **4 个特点**：
  1. **不会换行**：一行放得下就挨着并排坐。
  2. **有多长占多长**：默认宽度由里面的文字决定。
  3. **直接调宽高无效**：写 `width`、`height` 浏览器会直接忽略！
  4. **上下外边距无效**：`margin-top` / `margin-bottom` 撑不开上下距离（左右可以）。
- **常见代表标签**：`span`、`a`、`strong`、`em`、`b`、`i`、`mark`、`del`、`ins`、`code`、`label`。

```html-demo
<span style="background:#dbeafe;color:#0f172a;border:2px solid #2563eb;padding:3px 6px;width:300px;height:80px;">行内 span 1（写了 width:300px 但没用）</span>
<span style="background:#dbeafe;color:#0f172a;border:2px solid #2563eb;padding:3px 6px;">行内 span 2（并排坐）</span>
```

> **观察重点**：第一个 `span` 明明写了 `width: 300px; height: 80px;`，但框还是**紧紧包住文字**——因为它是行内元素，**不能直接调宽高**。

#### 3. 行内块元素（`inline-block`）：能并排，也能调宽高

- **3 个特点**：
  1. **能并排显示**：像行内元素一样，一行放得下就挨着排。
  2. **能自由调宽高**：像块级元素一样，`width`、`height` 和上下 `margin` 都生效。
  3. **默认按内容大小**：不写宽高时，只占本身大小。
- **常见代表标签**：`img`、`button`、`input`、`select`、`textarea`。

```html-demo
<button type="button" style="background:#dcfce7;color:#0f172a;border:2px solid #16a34a;width:130px;height:44px;">行内块按钮 1</button>
<button type="button" style="background:#dcfce7;color:#0f172a;border:2px solid #16a34a;width:130px;height:44px;">行内块按钮 2</button>
```

> **观察重点**：两个按钮既**并排在同一行**，又都稳稳变成了**宽 130px、高 44px**——这就是行内块的好处。

#### 4. 一张表彻底分清三种模式

| 对比项 | **`block`（块级）** | **`inline`（行内）** | **`inline-block`（行内块）** |
| :--- | :--- | :--- | :--- |
| **生活比喻** | 大纸箱 | 便利贴 | 排排坐的小砖块 |
| **独占一行？** | **是**（自动换行） | 否 | 否 |
| **能否直接并排？** | **不能** | **能** | **能** |
| **设 `width` / `height`？** | **能** | **不能**（无效） | **能** |
| **上下 `margin`？** | **能** | **不能**（无效） | **能** |
| **默认宽度** | 撑满父容器 100% | 由内容决定 | 由内容决定 |
| **常见标签** | `div`、`p`、`h1–h6`、`ul`、`li` | `span`、`a`、`strong`、`em` | `img`、`button`、`input` |

#### 5. 新手最常踩的 5 个坑

1. **`<p>` 或 `<h1>–<h6>` 里别塞 `<div>`**：文字段落里强行放块级盒子，浏览器会把它**自动拆成两段**，排版容易乱。
2. **`<span>` 里别塞 `<div>`**：小容器别装大容器（**HTML5 特例**：`<a>` 超链接可以包住整张卡片）。
3. **按钮/图片之间莫名有小缝隙**：两个 `inline` / `inline-block` 标签在代码里**换行或敲了空格**，浏览器会渲染出一个约 3–4px 的空隙。
4. **`<td>` 不是行内块**：表格单元格默认显示模式是 **`table-cell`**，别把它和 `inline-block` 混为一谈。
5. **想改某个标签的默认脾气？**：不用换标签，后续学 **CSS** 后写一行 **`display`** 就能切换（例如让 `<span>` 变块级、让 `<div>` 变行内块）。

#### 6. 提前感受：用 CSS `display` 切换显示模式

下面预览用 **`display`** 强行改变标签的默认脾气，并顺带预览后面 CSS 会学的 `none` / `flex` / `grid`（**`<style>` 里的代码现在不用背**）：

```html-demo
<style>
  body { margin: 12px; font-family: system-ui, sans-serif; font-size: 12.5px; color: #0f172a; background: #ffffff; }
  .d-block { display: block; background: #dcfce7; color: #0f172a; padding: 5px 8px; margin-bottom: 6px; border-radius: 4px; }
  .d-inline { display: inline; background: #dbeafe; color: #0f172a; padding: 2px 6px; border-radius: 4px; }
  .d-ib { display: inline-block; width: 115px; height: 34px; line-height: 34px; text-align: center; background: #fee2e2; color: #0f172a; margin: 8px 4px 8px 0; border-radius: 4px; }
  .d-none { display: none; }
  .d-flex { display: flex; justify-content: space-between; gap: 6px; margin-bottom: 6px; }
  .d-flex div, .d-grid div { background: #fef3c7; color: #0f172a; padding: 5px 8px; border-radius: 4px; text-align: center; }
  .d-grid { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 6px; }
</style>
<span class="d-block">span 改成 block（变成独占一行）</span>
<div class="d-inline">div 改成 inline 1</div>
<div class="d-inline">div 改成 inline 2</div>
<br>
<div class="d-ib">inline-block 1</div>
<div class="d-ib">inline-block 2</div>
<div class="d-none">display: none（彻底隐藏不占位置）</div>
<div class="d-flex"><div>Flex 1</div><div>Flex 2</div><div>Flex 3</div></div>
<div class="d-grid"><div>Grid 1</div><div>Grid 2</div><div>Grid 3</div></div>
```

> **延伸阅读**：无障碍（A11y）见 [前端测试与 A11y](../frontend-testing-playwright-vitest/前端测试_Playwright_Vitest_A11y与国际化实战教程.html)；脚本加载（`defer / async`）、防 XSS / `iframe sandbox` 与浏览器渲染管线见本书第 10–15 课。

### 第 6 课 前端辅助工具

做网页除了 **VS Code** 和浏览器，平时还要看设计稿、量尺寸、取色、压图片、查兼容性。这些工具**不涉及 CSS/JS 代码**，按需要认识即可。

#### 1. 截图、贴图与取色：`Snipaste`

**`Snipaste`** 是一款免费、轻量的截图工具，能把截下的图**直接贴在屏幕上**对比网页效果，上手非常快。

- **`F1`**：开始截图，同时可**测量像素大小**、画箭头和写文字。
- **`F3`**：把截好的图**置顶显示在桌面**上，方便对照临摹。
- **取色**：点击贴图，按 **`Alt`** 取当前像素色值（按 **`Shift`** 切换 HEX / RGB 等取色格式）。
- **`Esc`**：取消当前截图或关闭贴图显示。

#### 2. 设计稿查看与切图

##### 2.1 `Adobe Photoshop`（老 `.psd` 设计稿）

零基础学 HTML **没必要专门装好几个 G 的 PS**；只有遇到老项目发来的 **`.psd`** 文件时，才需要用它量尺寸和导出图片：

1. **打开文件**：文件 → 打开（选 `.psd` 稿）。
2. **显示标尺**：按 **`Ctrl + R`**（或「视图 → 标尺」）。
3. **切换单位**：右击标尺，把单位改成**像素**。
4. **缩放视图**：**`Ctrl + 加号`** 放大，**`Ctrl + 减号`** 缩小。
5. **拖动画面**：按住**空格键**变成小手，拖动视图。
6. **测量大小**：用**选区工具**拖动框选，即可看到宽高像素。

##### 2.2 `PxCook`（像素大厨）

**`PxCook`** 是一款本地切图设计工具，支持自动识别 **`.psd`** 文件里的文字、颜色和间距。

- **开发面板**：自动智能识别文字、颜色与距离。
- **设计面板**：手动测量尺寸和颜色。
- **新建步骤**：
  1. **项目 → 新建项目**。
  2. **输入项目名 → 选择 `Web` → 点击「创建本地项目」**。

> **现状提示**：如今新公司大多已转向在线协作平台（见下方 `Figma` / `蓝湖`），`PS` 与 `PxCook` 主要在接老项目 `.psd` 稿时用到。

#### 3. 现代前端常用辅助工具

- **`Figma`**：全球主流 UI 设计稿平台，**浏览器打开**就能看尺寸、颜色并导图（PNG / SVG）。
- **`蓝湖`**：国内常用在线标注平台，支持**查看切图与团队协作交付**。
- **`MasterGo`**：国产在线 UI 工具，支持**多人协作与设计规范管理**。
- **`即时设计`**：国内常用的在线 **UI 设计与标注交付**平台。
- **`Squoosh`**：浏览器内**调整格式、尺寸与压缩质量**（如转 WebP）。
- **`TinyPNG`**：在线**无感压缩 PNG / JPEG**，减小图片体积。
- **`Can I Use`（`caniuse.com`）**：查某个 HTML 标签或属性在**各浏览器支不支持**。
- **`W3C Validator`**：粘入 `.html` **排查漏闭合标签与错误嵌套**。

#### 4. 工具怎么选（速查表）

| 场景 | 推荐工具 | 一句话说明 |
| :--- | :--- | :--- |
| **日常截图 / 取色 / 贴图** | **`Snipaste`** | 免费轻量，开发必备 |
| **看现代 UI 设计稿 / 导图** | **`Figma` / `蓝湖` / `MasterGo`** | 浏览器打开即用 |
| **接老项目 `.psd` 稿** | **`Photoshop` / `PxCook`** | 按需使用，不必提前装 |
| **压缩网页大图** | **`Squoosh` / `TinyPNG`** | 体积更小、加载更快 |
| **查兼容性 / 查 HTML 错误** | **`Can I Use` / `W3C Validator`** | 上线前核查最稳 |

## 第二部分：CSS3 基础、布局与实战（第 7–9 课）

### 第 7 课 CSS3 简介

#### 1. CSS 是什么与演进

##### 1.1 CSS 是什么

**`CSS`**：全称 **`Cascading Style Sheets`**（**层叠样式表**），是给网页穿衣服、排布局的语言：

- **层叠（Cascading）**：多条规则同时作用在同一个元素上时，按**来源、权重和顺序**叠加裁决。
- **样式表（Style Sheets）**：只负责**颜色、字号、间距、位置**等外观，不负责创建文字和按钮。
- **CSS 是样式表语言，不是标记语言。**
- **文件扩展名**：**`.css`**（单独保存成样式文件供网页引入）。

##### 1.2 解析流程与为什么需要 CSS

```text
下载 HTML + CSS → 分别解析为 DOM / CSSOM → 计算最终样式 → 画到屏幕
```

早期网页把颜色、字号全写在 HTML 属性里，改一次全站配色要翻遍每个页面；CSS 把外观抽出来统一管，**一处改、全站变**。

##### 1.3 版本演进与三件套分工

| 版本 | 年份 | 一句话记住 |
| :--- | :--- | :--- |
| **CSS1** | 1996 | 诞生，首次实现**结构与样式分离**（字体、颜色、边距） |
| **CSS2 / 2.1** | 1998–2011 | 奠定**盒模型、定位、浮动**经典基线 |
| **CSS3（模块化）** | 1999 起 | 不再捆绑发版，拆成圆角、阴影、动画、**Flex、Grid** 等独立模块分别升级 |
| **如今** | 持续演进 | **没有统一的 CSS4**，新增变量、`clamp()`、`:has()`、`@container` 等模块 |

| 写法 / 分工 | **负责什么** | 一句话类比 |
| :--- | :--- | :--- |
| **HTML** | 结构（有什么内容） | 毛坯房 / 骨架 |
| **CSS** | **样式（长什么样、放哪儿）** | 室内装修 / 穿搭 |
| **JavaScript** | 行为（点一下怎么动） | 水电开关 / 动作 |

#### 2. 引入方式与基本语法

写 CSS 只需要记住一个固定句式：**「先点名（选择器），再在大括号里写要怎么打扮它（属性名: 属性值;）」**：

```css
/* 选择器 { 属性名: 属性值; } */
.notice {
  color: #2563eb;   /* 文字颜色 */
  padding: 12px;    /* 内边距 */
}
```

- **书写规矩**：多条声明用分号 `;` 隔开；选择器与属性名小写；类名推荐短横线写法（如 `card-title`）。

| 引入方式 | 写法 / 位置 | 适用场景 |
| :--- | :--- | :--- |
| **外部样式表** | `<link rel="stylesheet" href="style.css">` | 正式项目首选（结构与样式彻底分离） |
| **内部样式表** | `<head>` 里的 `<style>...</style>` | 单文件演示或离线小工具 |
| **行内样式** | `style="color: red"` | 临时调试或 JS 动态计算（权重过高，慎用） |

> **旧写法对比**：CSS 里还见过 `@import url("style.css");`（属于 CSS2.1）。它会在 HTML 渲染后才异步拉取样式，容易闪屏；**新项目统一用 `<link rel="stylesheet">`**。

#### 3. CSS 注释

写 CSS 时，可以用**注释**给代码做备注，或者临时关掉某一行样式方便调试。浏览器运行网页时会自动跳过注释里的内容。

- **唯一语法**：**`/* 注释内容 */`**（单行、多行都用这一种写法）。
- **快捷操作**：在 VS Code 里选中代码，按 **`Ctrl + /`**（Mac 按 `Cmd + /`）就能快速添加或取消注释。

```css
/* 1. 单行注释：说明这条规则的用途 */
.title {
  color: #2563eb; /* 行尾注释也可以 */
  /* font-size: 20px;  临时禁用这一行，不用删代码 */
}

/*
  2. 多行注释：
  用来给整个模块写标题、作者或改动说明
*/
.card {
  padding: 12px;
}
```

| 对比项 | CSS 注释 | HTML 注释 |
| :--- | :--- | :--- |
| **写法** | **`/* 说明 */`** | **`<!-- 说明 -->`** |
| **写在哪里** | `.css` 文件或 `<style>` 标签内 | HTML 标签之间 |
| **单行 / 多行** | 同一套写法 | 同一套写法 |

- **3 个常见坑**：
  1. 原生 CSS **不支持 `// 单行注释`**（写了会导致该行或后续样式失效；只有 Sass / Less 等工具才支持）。
  2. **不能嵌套**：不要在 `/* ... */` 里再写 `/* ... */`，第一个 `*/` 就会提前结束注释。
  3. **用户仍能看得到**：浏览器虽然不渲染注释，但打开「查看源代码」或 F12 都能看到，**不要写密码或隐私信息**。

#### 4. 4 个基础选择器

- **`p { ... }`**（**标签选择器**）：选中所有 `<p>`。
- **`.note { ... }`**（**类选择器**）：选中 `class="note"`，可多处复用（**主力推荐**）。
- **`#hero { ... }`**（**ID 选择器**）：选中 `id="hero"`，页面唯一。
- **`* { ... }`**（**通配符选择器**）：选中所有元素，通常只用于统一 `box-sizing`。

```html-demo
<style>
  /* 页面基础字体与外边距 */
  body { margin: 16px; font-family: system-ui, sans-serif; color: #0f172a; background: #ffffff; }
  /* 标签选择器：所有 <p> 默认灰字 */
  p { color: #475569; }
  /* 类选择器：复用蓝字加粗 */
  .note { color: #2563eb; font-weight: 700; }
  /* ID 选择器：唯一重点区块 */
  #hero {
    padding: 12px;
    background: #0f172a;
    color: #fff;
    border-radius: 8px;
  }
</style>
<p>标签选择器：所有段落默认灰色。</p>
<p class="note">类选择器：同一类样式可以复用。</p>
<p id="hero">ID 选择器：给唯一的重点区域上深色底。</p>
```

**第 1 个小盒子示例**：把上面的基础概念组合起来，看看怎么做出一张蓝底圆角卡片（`padding` 是字离边框的距离，`border-radius` 是圆角）：

```html-demo
<style>
  body { margin: 16px; font-family: system-ui, sans-serif; color: #0f172a; background: #ffffff; }
  /* 第一张样式卡片：宽高、内边距、边框、圆角 */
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
<div class="card">颜色、背景、边框、宽高。</div>
```

#### 5. 样式没生效先查 4 件事

1. **路径**：`<link href="css/style.css">` 与目录层级是否一致。
2. **符号**：`class` 用 `.`，`id` 用 `#`，标签名不加前缀。
3. **拼写**：如 `color`（非 `colour`）、`border-radius`（非 `border-radids`）。
4. **覆盖**：是否被后写的规则或更高权重覆盖。

#### 6. 组合、属性、伪类与伪元素

基础选择器一次只点一种名；真实网页元素往往层层嵌套，所以还需要更精准的“点名手法”——先记住两句口诀：

- **看家谱**：外层包着内层叫**父子 / 后代**（如 `div` 里包 `p`）；排在同一层的叫**兄弟**。
- **单冒号 vs 双冒号**：**单冒号 `:`（伪类）** 选“某种状态或第几个”；**双冒号 `::`（伪元素）** 给元素前后“凭空多出一点小装饰”。

**组合选择器**（按家谱层级与兄弟关系选中）：

- **`,`（并集）**：同时选中多个目标（`h3, .tag`）。
- **空格（后代）**：选中内部所有后代（`.box p`）。
- **`>`（子代）**：只选中直接第一层子元素（`.box > p`）。
- **`+`（相邻兄弟）**：只选中紧挨在后面的 1 个兄弟（`h3 + p`）。
- **`~`（通用兄弟）**：选中后面所有同级兄弟（`h3 ~ span`）。
- **紧贴连写（交集）**：**同时满足**多个条件（`p.hot`，表示“既是 `<p>` 又带 `hot` 类”）。

```html-demo
<style>
  body { margin: 14px; font-family: system-ui, sans-serif; font-size: 13px; color: #0f172a; background: #ffffff; }
  .box > p { color: #2563eb; font-weight: 700; }     /* 只选中直接子元素 p */
  .box p { margin: 4px 0; }                          /* 所有后代 p 都加间距 */
  .title, .badge { background: #fef3c7; padding: 2px 6px; border-radius: 4px; }
  .title + p { border-left: 3px solid #16a34a; padding-left: 8px; }
  .title ~ span { color: #e11d48; margin-right: 6px; }
</style>
<div class="box">
  <span class="title">标题（.title）</span>
  <p>紧跟在标题后的子代 p（吃 > 和 +）</p>
  <div><p>孙子元素 p（只吃后代，不吃 >）</p></div>
  <span class="badge">同级标签 A</span>
  <span>同级标签 B</span>
</div>
```

**属性选择器**（按 HTML 属性匹配）：

- **`[attr]`**：带该属性即选中（`[data-hot]`）。
- **`[attr="val"]`**：完全等于（`input[type="email"]`）。
- **`[attr^="val"]`**：以 `val` 开头（`a[href^="https"]`）。
- **`[attr$="val"]`**：以 `val` 结尾（`a[href$=".pdf"]`）。
- **`[attr*="val"]`**：包含 `val`（`a[href*="doc"]`）。

```html-demo
<style>
  body { margin: 14px; font-family: system-ui, sans-serif; font-size: 13px; color: #0f172a; background: #ffffff; }
  input[type="text"] { border: 2px solid #94a3b8; padding: 4px 8px; border-radius: 6px; }
  input[type="email"] { border: 2px solid #2563eb; padding: 4px 8px; border-radius: 6px; }
  a[href^="https"] { color: #059669; font-weight: 700; }
  a[href$=".pdf"]::after { content: " [PDF]"; color: #dc2626; font-size: 11px; }
  [data-hot] { background: #fee2e2; color: #b91c1c; padding: 2px 6px; border-radius: 999px; font-size: 12px; }
</style>
<p>
  <input
    type="text"
    placeholder="普通文本" />
  <input
    type="email"
    placeholder="邮箱框（蓝边）" />
</p>
<p>
  <a href="https://example.com">安全外链</a> ·
  <a href="./guide.pdf">下载手册</a> ·
  <span data-hot="1">热门</span>
</p>
```

**常用伪类**（交互状态与位置）：

- **`:hover`**：鼠标悬停时。
- **`:focus`**：获得焦点时。
- **`:active`**：鼠标按下瞬间。
- **`:checked`**：单选或复选框被勾选。
- **`:first-child`**：第 1 个子元素。
- **`:last-child`**：最后 1 个子元素。
- **`:nth-child(even)`**：偶数项子元素。
- **`:not(.skip)`**：排除指定选择器。
- **超链接四态（严格 LVHA 顺序）**：**`a:link` → `a:visited` → `a:hover` → `a:active`**（口诀「爱恨原则」`LoVe HAte`；顺序写反会导致 `:hover` 或 `:active` 不生效！）。
- **其他常用伪类**：结构类 `:nth-last-child` / `:nth-of-type` / `:first-of-type` / `:last-of-type` / `:only-child`；表单状态类 `:disabled` / `:enabled` / `:required` / `:optional`；空节点 `:empty`（如 `div:empty { display: none; }`）。

```html-demo
<style>
  body { margin: 14px; font-family: system-ui, sans-serif; font-size: 13px; color: #0f172a; background: #ffffff; }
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
<button
  type="button"
  class="btn">悬停 / 按下</button>
<input
  type="text"
  placeholder="点击触发 :focus"
  style="padding:5px 8px;margin-left:8px;border:1px solid #cbd5e1;border-radius:6px;" />
<ul>
  <li>第 1 项（:first-child）</li>
  <li>第 2 项（:nth-child(even)）</li>
  <li class="skip">第 3 项（:not(.skip) 排除）</li>
  <li>第 4 项（偶数行 + 悬停高亮）</li>
</ul>
```

**常用伪元素**（双冒号 `::`）：

- **`::before`**：在元素内容前插入装饰（**必写 `content: ""`**）。
- **`::after`**：在元素内容后插入装饰（**必写 `content: ""`**）。
- **`::placeholder`**：输入框占位文字样式。
- **`::selection`**：鼠标拖选文字时的背景与文字色。
- **`::first-letter` / `::first-line`**：块级元素的首字母 / 第一行（常做首字下沉排版）。

**常用鼠标光标（`cursor`）**：

| 取值 | 光标形状 | 常见场景 |
| :--- | :--- | :--- |
| **`default`** | 默认箭头 | 普通文字/容器外 |
| **`pointer`** | 小手 | 按钮、可点击链接与卡片 |
| **`text`** | 工字型 | 输入框、可选文字 |
| **`move`** | 十字箭头 | 可拖拽面板 |
| **`wait` / `help` / `crosshair`** | 忙 / 问号 / 十字 | 加载中 / 帮助提示 / 截图取点 |

```html-demo
<style>
  body { margin: 14px; font-family: system-ui, sans-serif; font-size: 13px; color: #0f172a; background: #ffffff; }
  .tag::before { content: "★ "; color: #f59e0b; }
  .tag::after {
    content: " NEW";
    font-size: 10px;
    background: #e11d48;
    color: #fff;
    padding: 1px 5px;
    border-radius: 4px;
    margin-left: 4px;
  }
  input::placeholder { color: #e11d48; font-style: italic; }
  p::selection { background: #fde047; color: #0f172a; }
</style>
<p class="tag">现代 CSS 伪元素</p>
<p>
  <input
    type="text"
    placeholder="::placeholder 改色提示字"
    style="padding:5px 8px;border:1px solid #cbd5e1;border-radius:6px;width:240px;" />
</p>
<p>拖选这一行文字，查看 <strong>::selection</strong> 选中高亮。</p>
```

#### 7. 选择器速查表

| 类型 | 写法示例 | 选中对象 |
| :--- | :--- | :--- |
| **通配符** | `*` | 全部元素 |
| **基础** | `p` / `.note` / `#hero` | 标签 / 类 / 唯一 ID |
| **组合** | `p.a` / `a, b` / `a b` / `a > b` / `a + b` / `a ~ b` | 交集 / 并集 / 后代 / 子代 / 相邻 / 后续兄弟 |
| **属性** | `[type="email"]` / `[href^="https"]` / `[href$=".pdf"]` | 精确 / 开头 / 结尾匹配 |
| **伪类** | `:hover` / `:focus` / `:nth-child(even)` / `:not(.skip)` | 状态 / 位置 / 排除 |
| **伪元素** | `::before` / `::after` / `::placeholder` / `::selection` / `::first-letter` | 前后装饰 / 提示字 / 选中 / 首字首行 |

*(现代伪类 `:is()` / `:where()` / `:has()` 见第 9 课第 4 节。)*

#### 8. 层叠、继承与权重

##### 8.1 冲突判定顺序

两条规则同时改一个属性时，浏览器按以下 **4 步**由高到低裁决：

1. **来源与重要性**：浏览器默认 < 作者样式 < 作者 `!important` < 用户 `!important`。
2. **`@layer` 级联层**：CSS3 新增的“样式分层袋”，后声明的层压过先声明的层（第 9 课第 7 节会细讲）。
3. **选择器权重**：来源与层相同时比较 `(A, B, C)`。
4. **源码顺序**：以上全相同时，后写的赢。

```html-demo
<style>
  .btn {
    display: inline-flex;
    padding: 8px 16px;
    border-radius: 8px;
    border: none;
    background: #2563eb;
    color: #fff;
    cursor: pointer;
  }
  /* 与 .btn 权重同为 (0,1,0)，写在后面所以覆盖背景色 */
  .btn-danger { background: #dc2626; }
</style>
<button
  type="button"
  class="btn">主按钮</button>
<button
  type="button"
  class="btn btn-danger">危险按钮（后写覆盖）</button>
```

##### 8.2 权重计算 `(A, B, C)`

**通俗记法**：把 `(A, B, C)` 当成三位数——**ID 是百位、类是十位、标签是个位**，但**永远不进位**（写 100 个类也赢不过 1 个 ID！）。

- **`A` 位**：ID 选择器（`#header`）个数。
- **`B` 位**：类（`.btn`）、属性（`[disabled]`）、伪类（`:hover`）个数。
- **`C` 位**：标签（`div`）与伪元素（`::before`）个数。
- **铁律**：**位与位之间不进位**，`(0, 100, 0)` 也输给 `(1, 0, 0)`。

| 选择器写法 | 权重 `(A, B, C)` | 工程建议 |
| :--- | :--- | :--- |
| `div p span` | `(0, 0, 3)` | 弱，易被类覆盖 |
| **`.btn`** | `(0, 1, 0)` | **推荐主力**，扁平好维护 |
| `.card .btn:hover` | `(0, 3, 0)` | 适中，尽量不超 3 层 |
| `#app .card .btn` | `(1, 2, 0)` | 过重，换肤难覆盖 |
| `style="..."` | 内联样式 | 仅留给 JS 动态计算 |
| `!important` | 最高覆盖 | 仅用于无障碍或工具类兜底 |

##### 8.3 继承规则

- **会自动继承**：`color`、`font-family`、`line-height` 等文字属性。
- **不会继承**：`width`、`padding`、`margin`、`border`、`display` 等盒属性。
- **表单控件特例**：`button / input / textarea / select` 默认常不继承字体，项目里常补一句：

```css
body { font-family: system-ui, "PingFang SC", sans-serif; line-height: 1.6; }
button, input, textarea, select { font: inherit; }
```

- **`inherit`**：强制继承父元素的值。
- **`unset`**：可继承属性取继承值，否则回到初始值。
- **行高继承避坑**：父级写**无单位倍数** `line-height: 1.5` 时，字号 `14px` 的子元素实际行高自动算成 `1.5 × 14 = 21px`；若写死 `line-height: 24px`，子元素会原样继承 `24px`（大标题容易挤重叠）。

##### 8.4 `!important` 常见问题

**`!important` 是什么**：写在属性值后面（如 `color: red !important;`），能**强行插队覆盖所有常规权重**——相当于“不管谁说的，就听我的”。但它会让样式越来越难改：

- **滥用 `!important`**：改暗色模式时被迫叠 `#id + !important`，越改越乱。先在 `F12 → Styles` 找到划掉你样式的规则。
- **偏好 `#header .btn`**：1 个 `#id` 压过 100 个 `.class`，日常样式统一使用扁平 `.class`。

#### 9. 颜色、文字与单位

##### 9.1 常用文字属性

| 需求 | 属性 | 常用写法与注意点 |
| :--- | :--- | :--- |
| **字体族** | `font-family` | `"PingFang SC", "Microsoft YaHei", sans-serif`（末尾留通用族） |
| **粗细 / 斜体** | `font-weight` / `font-style` | 正文 `400`、强调 `600/700`；斜体 `italic` |
| **对齐** | `text-align` | `left / center / right / justify`（两端对齐；排内部行内内容，非居中块本身） |
| **首行缩进** | `text-indent` | `2em`（随当前字号自动伸缩） |
| **行高** | `line-height` | 正文 `1.6`（优先无单位倍数）；**单行文字垂直居中**：让 `line-height` 等于盒子高度 |
| **装饰线** | `text-decoration` | `none / underline / overline / line-through`（改粗细用 `text-decoration-thickness`） |
| **大小写** | `text-transform` | `uppercase / lowercase / capitalize`（只改外观，不改表单原值） |
| **字间距** | `letter-spacing` | 徽标可设 `0.08em`，中文正文通常不额外拉宽 |
| **列表符号** | `list-style` | `none`（去点后仍需保留焦点与可访问名称） |

- **`font` 复合简写**：固定顺序 **`font: font-style font-weight font-size/line-height font-family;`**（例：`font: italic 700 14px/1.6 "PingFang SC", sans-serif;`，必须至少含字号和字体族）。
- **`vertical-align`**：用于行内元素、图片与表格基线对齐，块级居中请用 Flex / Grid。

```html-demo
<style>
  body { margin: 24px; font-family: system-ui, "PingFang SC", sans-serif; color: #0f172a; background: #ffffff; }
  .article { max-width: 52ch; line-height: 1.6; }   /* ch ≈ 一个数字 0 的宽度，52ch 读起来最舒服 */
  .article h2 { font-size: 1.4rem; font-weight: 700; }
  .lead { color: #475569; text-indent: 2em; }
  .token { text-transform: uppercase; letter-spacing: 0.06em; }
  .price { text-decoration: line-through; color: #94a3b8; }
  /* 单行省略三件套：需配限定宽度 */
  .one-line {
    width: 20em;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  ul { list-style: square; padding-inline-start: 1.5em; }
</style>
<article class="article">
  <h2>短说明排印示例</h2>
  <p class="lead">首行缩进两字，无单位行高随字号自动缩放。</p>
  <p>状态 <span class="token">ok</span>，旧价 <span class="price">¥99</span>，现价 ¥49。</p>
  <p class="one-line">容器变窄后，这一行不会换行，末尾显示省略号。</p>
  <ul>
    <li>列表保留语义</li>
    <li>标记样式可更换</li>
  </ul>
</article>
```

**单行与多行文本溢出省略号**：

- **单行（3 件套）**：`white-space: nowrap; overflow: hidden; text-overflow: ellipsis;`（须限宽）。
- **多行（5 件套）**：`overflow: hidden; text-overflow: ellipsis; display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 2;`（`2` 可改为想保留的行数）。

```html-demo
<style>
  body { margin: 14px; font-family: system-ui, sans-serif; font-size: 13px; color: #0f172a; background: #ffffff; }
  .line-1 {
    width: 240px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    padding: 6px 8px;
    background: #eff6ff;
    border-radius: 6px;
    margin: 0 0 8px;
  }
  .line-2 {
    width: 240px;
    display: -webkit-box;
    -webkit-box-orient: vertical;
    -webkit-line-clamp: 2;
    overflow: hidden;
    line-height: 1.5;
    padding: 6px 8px;
    background: #fef9c3;
    border-radius: 6px;
    margin: 0;
  }
</style>
<p class="line-1">单行省略：这段文字非常长，超出 240px 后会自动变成省略号。</p>
<p class="line-2">多行省略：这段文字同样非常长，第一行写不下会自动换行到第二行，超出两行后才在末尾显示省略号。</p>
```

##### 9.2 颜色与透明度

CSS 里最常见的 **4 种写颜色方式**：

- **十六进制 `#2563eb`**：最常见，设计师给的色号直接复制粘贴。
- **`rgb(37, 99, 235)`**：红、绿、蓝三原色（0–255）混出颜色。
- **`background: rgb(15 23 42 / 0.7)`**（旧写法 `rgba()`）：只让**背景**半透明，文字保持清晰。
- **`opacity: 0.7`**：让背景、文字、边框**整块**一起变淡。
- **`hsl()`**：把色相 / 饱和度 / 亮度拆开，调悬停色只需调整亮度。

**背景（`background`）常用子属性速查**：

- **`background-color` / `background-image`**：底色与 `url(...)` 背景图（默认平铺）。
- **`background-repeat`**：`repeat` / `repeat-x` / `repeat-y` / `no-repeat`。
- **`background-attachment`**：`scroll`（随内容滚） / `fixed`（固定视口背景）。
- **`background-position`**：方位词（`top/center/bottom` + `left/center/right`）、百分比或像素（只写 1 个值时，另一个默认 `center` / `50%`）。
- **`background-size`**：`cover`（铺满可裁切） / `contain`（完整可留白）。
- **复合简写**：`background: #0f172a url(bg.webp) no-repeat right center/cover;`（**位置与尺寸之间必须用 `/` 连接**）。

##### 9.3 常用单位与选型

| 单位 | 参考基准 | 推荐用途 | 常见误区 |
| :--- | :--- | :--- | :--- |
| **`px`** | 逻辑像素 | `1px` 细边框、圆角、图标 | 字号全写死 `px` 会阻碍系统放大 |
| **`rem`** | `<html>` 根字号（默认 `16px`） | 字号、全局间距 | `1.5rem = 24px` |
| **`em`** | 当前元素字号 | 按钮内边距 `0.5em 1em` | 多层嵌套 `0.8em` 会越乘越小 |
| **`%`** | 父容器对应尺寸 | 弹性宽度 `100%` | 写 `height: 100%` 需父级定高 |
| **`dvh`** | 手机动态可视高度 | 全屏 Hero / 登录页 | `100vh` 在手机易被地址栏遮挡 |

**综合预览**（下面用到了 `--brand` **CSS 变量**与 `place-items: center` **全屏居中**，先感受整体写法，第 8–9 课会细讲）：

```css
:root {
  --text-main: #0f172a;                 /* 深石板灰，比纯黑更柔和 */
  --text-muted: #475569;                /* 保证对比度 ≥ 4.5:1 */
  --brand: hsl(221 83% 53%);
  --brand-hover: hsl(221 83% 45%);      /* 仅调低亮度 8% 得到悬停色 */
}

body {
  margin: 0;
  font-family: system-ui, -apple-system, "Segoe UI", "PingFang SC", sans-serif;
  font-size: 1rem;
  line-height: 1.65;
  color: var(--text-main);
}

.article { max-width: 65ch; margin-inline: auto; padding: 1.5rem; }

.hero-screen {
  min-height: 100vh;                    /* 旧浏览器回退 */
  min-height: 100dvh;                   /* 动态贴合手机可视高度 */
  display: grid;
  place-items: center;
}

.btn-primary {
  font-size: 1rem;
  padding: 0.6em 1.2em;                 /* 随按钮字号等比缩放 */
  background: var(--brand);
  color: #fff;
  border-radius: 0.5rem;
}
.btn-primary:hover { background: var(--brand-hover); }
```

> **注意**：不要再给 `<html>` 写 `font-size: 62.5%`（会破坏依赖默认 `1rem` 的组件库）。正文建议 **≥ 14px**，移动端输入框建议 **≥ 16px**（防止 iOS 自动放大）。

**推荐 CSS 属性书写顺序（4 组黄金口诀）**：

1. **布局定位**：`display`、`position`、`float`、`clear`、`visibility`、`overflow`（`display` 放第 1 行）。
2. **自身尺寸**：`width`、`height`、`margin`、`padding`、`border`、`background`。
3. **文本排版**：`color`、`font`、`line-height`、`text-align`、`text-decoration`、`white-space`。
4. **其他修饰**：`content`、`cursor`、`border-radius`、`box-shadow`、`text-shadow`、`transform`。

#### 10. 盒模型与 `box-sizing`

##### 10.1 四层结构与 `box-sizing`

每个 HTML 元素都是一个**矩形盒子**，从里到外分为 4 层：

```text
外边距 margin（盒子之间的间距）
┌──────────────────────────────────┐
│ 边框 border                      │
│ ┌──────────────────────────────┐ │
│ │ 内边距 padding（背景会延伸）  │ │
│ │ ┌──────────────────────────┐ │ │
│ │ │ 内容 content             │ │ │
│ │ └──────────────────────────┘ │ │
│ └──────────────────────────────┘ │
└──────────────────────────────────┘
```

- **`padding`**：内容到边框的留白，背景色会铺到此区域。
- **`border`**：三要素简写 `border: 2px solid #cbd5e1;`（粗细、线型 `solid 实线 / dashed 虚线 / dotted 点线`、颜色）；单边用 `border-top` / `border-bottom`。
- **`margin`**：盒子与外部盒子的距离。
- **`border-radius`**：圆角，正方形配 `50%` 得**正圆头像**；长方形设**高度的一半**（或 `999px`）得**胶囊按钮**。

**四值简写顺序**（`padding` / `margin` 通用，按**上 → 右 → 下 → 左**顺时针）：

| 写法 | 对应方向 |
| :--- | :--- |
| `padding: 8px;` | 四边均为 `8px` |
| `padding: 8px 16px;` | 上下 `8px` / 左右 `16px` |
| `padding: 8px 16px 24px;` | 上 `8px` / 左右 `16px` / 下 `24px` |
| `padding: 8px 12px 16px 20px;` | 上 / 右 / 下 / 左 |

> **盒子撑大 3 种情况**：① 未指定 `width/height` 时 `padding` **不会**撑大盒子；② 传统 `content-box` 下需手动做减法（如 `200 - 40 - 20 = 140px`）；③ **现代首选 `box-sizing: border-box;`**（内减模式，写多宽就是多宽）。

**入门推荐重置**（这 4 行抄进每个新项目的开头，专门防算错宽度、清掉浏览器自带的多余白边，优于粗暴的 `* { margin: 0; padding: 0; }`）：

```css
/* 统一所有元素及伪元素使用 border-box */
*, *::before, *::after { box-sizing: border-box; }
/* 只清掉常见默认外边距 */
body, h1, h2, h3, p, ul, ol, figure { margin: 0; }
ul, ol { padding-inline-start: 1.25rem; }
```

##### 10.2 `border-box` 与 `content-box` 对比

1. 新建 `box-demo.html`，复制下方代码并保存。
2. 双击在浏览器打开，对比上下两个框的总宽。

```html-demo
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>盒模型对比</title>
<style>
  /* 全局统一 border-box：width 包含内容 + padding + border */
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 24px; font-family: system-ui, sans-serif; color: #1e293b; }

  .box {
    width: 240px;
    padding: 20px;
    border: 4px solid #2563eb;
    margin-bottom: 16px;
    background: #eff6ff;
  }

  /* 旧默认 content-box：width 只算内容区，总宽变成 240 + 40 + 8 = 288px */
  .box-old {
    box-sizing: content-box;
    border-color: #dc2626;
    background: #fef2f2;
  }
</style>
</head>
<body>
  <div class="box">border-box：总宽严格 240px</div>
  <div class="box box-old">content-box：实际撑到 288px</div>
</body>
</html>
```

- **成功了长这样**：蓝框总宽精确 **`240px`**；红框明显向右凸出 **`48px`**，实际宽 **`288px`**。

##### 10.3 居中、轮廓与溢出

除了宽高和边框，日常做卡片最常碰到三件事：**怎么居中**、**文字太长怎么变省略号**、**键盘按 Tab 的焦点框怎么画**（先看效果，`display: grid` 第 8 课会细讲）：

```html-demo
<style>
  body { margin: 24px; font-family: system-ui, sans-serif; color: #0f172a; background: #ffffff; }
  .profile {
    width: min(100%, 320px);
    margin-inline: auto;              /* 定宽块级盒子水平居中 */
    padding: 20px;
    border: 1px solid #dbeafe;
    border-radius: 16px;
    background: #eff6ff;
    box-shadow: 0 8px 24px rgb(15 23 42 / 0.12);
  }
  .avatar {
    width: 72px;
    height: 72px;
    border-radius: 50%;
    background: #2563eb;
    color: #fff;
    display: grid;
    place-items: center;
  }
  /* 单行省略三件套（必须有限定宽度） */
  .clip { width: 180px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  /* 焦点轮廓不占布局空间 */
  button:focus-visible { outline: 3px solid #f59e0b; outline-offset: 3px; }
</style>
<div class="profile">
  <div class="avatar">你</div>
  <p class="clip">这一行太长时只显示一行，并在末尾显示省略号</p>
  <button type="button">按 Tab 查看焦点轮廓</button>
</div>
```

| 属性 | 核心特点 | 常用场景 |
| :--- | :--- | :--- |
| **`overflow`** | `visible`（默认）/ `hidden`（裁切）/ `scroll`（常驻滚动条）/ `auto`（超出才出滚动条） | 圆角裁切、局部滚动面板（勿掩盖布局溢出） |
| **`outline`** | 画在边框外，**不占布局空间** | 键盘焦点环、调试红框 |
| **`margin-inline: auto`** | 平分左右剩余空间 | 定宽块级元素水平居中 |
| **`box-shadow`** | `水平偏移 垂直偏移 模糊 扩展 颜色 inset`（**不占空间**；默认外阴影，**写 `outset` 无效**） | 与 `text-shadow: 水平 垂直 模糊 颜色` 区分 |
| **`transition`** | `transition: transform 0.25s ease;`（状态平滑过渡） | **易错点：写在元素本身，不要写在 `:hover` 里！** |

##### 10.4 常见问题

- **两个 `width: 50%` 卡片加了 `padding` 后换行**：未写 `*, *::before, *::after { box-sizing: border-box; }`。
- **`margin-bottom: 20px` 遇上 `margin-top: 30px` 间距只有 `30px`**：上下相邻普通块级元素发生**外边距折叠（Margin Collapse）**，取较大值而非相加；建议统一单向写 `margin-bottom` 或改用父容器 **`gap`**。
- **行内元素上下 `margin` 不生效**：行内元素改用 `inline-block` 或 Flex 子项后再控宽高与上下间距。

- **F12 调试盒模型**：选中元素 → 右侧 **Computed**，悬停四色盒模型图可直接核对 `content / padding / border / margin` 像素值。
- **父子外边距塌陷（3 种解法）**：子元素 `margin-top` 带着父元素一起下移时：① **推荐**取消子 `margin`，改给父元素加 `padding-top`（配 `border-box`）；② 给父元素加 `border-top: 1px solid transparent`；③ 给父元素加 `overflow: hidden` 或现代 **`display: flow-root`**（触发独立 BFC）。

**真实项目里怎么放 CSS 文件？** 别把几千行 CSS 全塞一个文件里，通常按职责拆成这 4 个小文件：

```text
styles/
├── tokens.css           # CSS 变量：颜色、间距、字号、圆角、暗色主题
├── reset.css            # box-sizing 与最小重置
├── layout.css           # Grid / Flex 页面骨架
└── components.css       # 按钮、卡片、表单组件
```

#### 11. 隐藏方式与浮动遗留

`display` 的 6 种基础显示模式已在**第 5 课**演练过。
本课补齐 CSS 中最常混淆的两件事：**三种「看不见」**与**旧项目里的 `float`**。

##### 11.1 三种隐藏方式对比

| 写法 | 还占位置吗 | 能点击 / 聚焦吗 | 典型用途 |
| :--- | :--- | :--- | :--- |
| **`display: none`** | 不占 | 不能（同时移出无障碍树） | 彻底隐藏当前不展示的区块 |
| **`visibility: hidden`** | 占 | 不能 | 保留版式空位，只让内容不可见 |
| **`opacity: 0`** | 占 | **默认仍能点、可聚焦** | 淡入淡出过渡（禁用交互需另配 `pointer-events: none`） |

```html-demo
<style>
  body { margin: 16px; font-family: system-ui, sans-serif; color: #0f172a; background: #ffffff; }
  .row { display: flex; gap: 8px; padding: 10px; background: #f1f5f9; border-radius: 8px; }
  .item { padding: 8px 12px; background: #2563eb; color: #fff; border-radius: 6px; }
  /* 改这里对比 none / visibility: hidden / opacity: 0 */
  .is-hidden { visibility: hidden; }
</style>
<div class="row">
  <span class="item">A</span>
  <span class="item is-hidden">B（被隐藏）</span>
  <span class="item">C</span>
</div>
```

> **常见误区**：把 `display: none` 当成「保留空位隐身」。只是视觉隐藏但仍需读屏访问时，不能一律用 `display: none`。

##### 11.2 `float` 遗留与 `display: flow-root`

- **`float: left`**：让元素向左浮动，文字在右侧环绕。
- **`float: right`**：让元素向右浮动，文字在左侧环绕。
- **现代取舍**：**新布局直接用 Flex 布局（Flexbox）或 Grid 网格布局**，不再用 `float` 搭整页栏目。
- **维护旧代码**：浮动子元素会让父容器**高度塌陷**（爸爸包不住飘起来的孩子，高度缩成 0）；现代清除浮动只需给父容器加 **`display: flow-root`**，无需再塞空 `<div>` 或抄复杂 clearfix。

<details class="ztjh-deepdive">
<summary>维护老项目：浮动 3 特性与清除浮动 4 种经典方法对比</summary>

- **浮动 3 特性**：① **脱标**（不占标准流位置）；② **一行显示、顶部对齐**（放不下换行）；③ **具有行内块特性**（如 `span` 设浮动后宽高生效）。老项目准则：**一浮全浮**（兄弟元素通常一起浮）。
- **4 种清除浮动方法**：① **额外标签法（隔墙法）**——浮动末尾塞 `<div style="clear:both"></div>`（必须是块级，略冗余）；② **父级 `overflow: hidden`**（会裁切角标/下拉菜单）；③ **单伪元素法** `.clearfix::after { content:""; display:block; clear:both; }`；④ **双伪元素法（老项目最常用）**：`.clearfix::before, .clearfix::after { content:""; display:table; } .clearfix::after { clear:both; }`。
- **现代替代**：以前「版心 + 左浮 + 右浮 + `:nth-child(4n)` 去右边距」的商品墙，新项目直接写 **`display: grid; gap: 14px;`** 即可，零塌陷、零算边距。

</details>

#### 12. 定位五态与 `z-index`

##### 12.1 五种 `position` 对比

**先懂一个词——「文档流」**：默认情况下，网页元素像排队一样**一个接一个往下/往右放**，这叫普通文档流；而「**脱离文档流**」就像元素**飘了起来**，不再占原来的位置，后面的元素会自动补上来。

| `position` 值 | 脱离文档流 | 定位参考系 | 常见场景 |
| :--- | :--- | :--- | :--- |
| **`static`** | 否 | 普通流 | 默认值（`top/left/z-index` 无效） |
| **`relative`** | 否（占位） | 自身原位置 | 给 `absolute` 子元素当锚点 |
| **`absolute`** | 是 | **最近非 `static` 祖先** | 角标、下拉菜单、关闭按钮 |
| **`fixed`** | 是 | 视口（除非祖先含 `transform/filter`） | 底部 Tab 栏、回到顶部、遮罩 |
| **`sticky`** | 否 | 最近滚动容器 | 吸顶导航栏、冻结表头（**必写 `top/left/right/bottom` 之一**） |

- **经典口诀——「子绝父相」**：父容器需要占位所以用 `relative`，角标/弹窗子元素不占原位所以用 `absolute`。
- **绝对定位盒子居中（`margin: auto` 不管用）**：先写 `left: 50%; top: 50%;`，再配 **现代推荐 `transform: translate(-50%, -50%);`**（无需知道自身宽高；老代码可见负 `margin-left / margin-top` 减自身宽高一半）。

##### 12.2 角标、吸顶与安全区示例

```html-demo
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta
  name="viewport"
  content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>定位五态</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 0; font-family: system-ui, sans-serif; min-height: 180vh; color: #0f172a; background: #ffffff; }
  /* 用 overflow-x: clip 防止横向溢出，同时不破坏 sticky */
  .page { overflow-x: clip; }

  /* 1) sticky 吸顶栏 */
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
    position: relative;
    width: 240px;
    margin: 24px;
    padding: 20px;
    border: 1px solid #cbd5e1;
    border-radius: 12px;
    background: #fff;
  }
  .hot-badge {
    position: absolute;
    top: -10px;
    right: -10px;
    padding: 4px 10px;
    border-radius: 999px;
    background: #ef4444;
    color: #fff;
    font-size: 12px;
  }

  /* 3) fixed 底部栏 + env(safe-area-inset-bottom) 给 iPhone 底部小黑条留白 */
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
  <header class="topbar">sticky 吸顶导航栏（向下滚动观察）</header>
  <article class="product-card">
    <span class="hot-badge">HOT</span>
    <h4>机械键盘</h4>
    <p>右上角徽章靠 relative + absolute 定位。</p>
  </article>
  <footer class="bottom-bar">fixed 底部栏（适配安全区）</footer>
</body>
</html>
```

##### 12.3 `z-index` 层叠上下文

**用生活打个比方**：把层叠上下文想成**两个透明文件夹**——如果**文件夹 A** 压在 **文件夹 B** 下面，就算 A 里面那张纸写着 `z-index: 99999`，也永远压不过 B！

- **不是全局绝对高度**：父容器设置了 `opacity < 1`、`transform`、`filter`、`position: relative + z-index` 或 `isolation: isolate`，都会创建独立的**层叠上下文**。
- **层级比较**：若父容器 `z-index: 1`，其内部子元素写 `z-index: 99999` 仍压不过隔壁 `z-index: 2` 的兄弟容器。
- **变量管理**：用语义变量统一层级，杜绝到处写 `999999`：
  `--z-sticky: 20; --z-dropdown: 40; --z-modal: 60; --z-toast: 80;`
- **生效前提**：**普通 `static` 元素写 `z-index` 无效**！仅对非 `static` 定位元素及 Flex / Grid 子项生效。
- **`isolation: isolate`**：把组件内部的角标/遮罩关在独立层叠上下文里，避免污染外层。

##### 12.4 常见问题

- **`sticky` 不吸顶**：按序查 3 点：① 是否漏写 `top: 0`；② 祖先是否有 `overflow: hidden / auto / scroll`（改 `overflow-x: clip`）；③ 父容器高度是否不高于子元素。
- **`fixed` 跑偏**：祖先若带 `transform` 或 `filter`，`fixed` 会退化成相对该祖先定位。弹窗（Modal）建议挂到 `<body>` 末尾。

### 第 8 课 Flex 布局（Flexbox）与 Grid 网格布局

#### 1. Flex 布局（Flexbox）主轴与交叉轴

##### 1.1 主轴与交叉轴

**Flex 布局**（英文全称 **`Flexible Box Layout`**，中文叫**弹性盒子布局**，简称 **`Flexbox`**，代码里写 **`display: flex;`**）——两者完全是同一个东西。它像**一串糖葫芦**：竹签方向叫**主轴（Main Axis）**，垂直方向叫**交叉轴（Cross Axis）**。

- **`justify-content`**：控制**主轴**分布（`flex-start / center / flex-end / space-between / space-around / space-evenly`）。
- **`align-items`**：控制**交叉轴**对齐（`stretch / center / flex-start / flex-end / baseline`）。

| `flex-direction` | 主轴（`justify-content`） | 交叉轴（`align-items`） |
| :--- | :--- | :--- |
| **`row`（默认）** | 水平 → | 垂直 ↓ |
| **`column`** | 垂直 ↓ | 水平 → |
| **`row-reverse`** | 水平 ← | 垂直 ↓ |
| **`column-reverse`** | 垂直 ↑ | 水平 → |

##### 1.2 居中与双轴切换示例

```html-demo
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>Flexbox 主轴与交叉轴</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 24px; font-family: system-ui, sans-serif; display: grid; gap: 16px; color: #0f172a; background: #ffffff; }

  /* 1) 水平垂直居中 */
  .center-box {
    display: flex;
    justify-content: center;      /* 主轴居中 */
    align-items: center;          /* 交叉轴居中 */
    height: 120px;
    border: 2px dashed #3b82f6;
    border-radius: 10px;
    background: #eff6ff;
  }

  /* 2) 横向两端对齐 + 垂直居中 */
  .toolbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 12px 16px;
    background: #f1f5f9;
    border-radius: 10px;
  }

  /* 3) column 切换后，justify-content 管上下，align-items 管左右 */
  .card-vertical {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    align-items: flex-start;      /* 防止子按钮被默认 stretch 拉满 */
    height: 160px;
    width: 240px;
    padding: 16px;
    border: 1px solid #cbd5e1;
    border-radius: 12px;
  }
</style>
</head>
<body>
  <div class="center-box">水平垂直居中</div>
  <div class="toolbar">
    <strong>标题</strong>
    <button type="button">操作</button>
  </div>
  <div class="card-vertical">
    <p>按钮贴底且保持自然宽度</p>
    <button type="button">立即查看</button>
  </div>
</body>
</html>
```

##### 1.3 常见误区

- **`flex-direction: column` 后靠右不生效**：此时主轴已变竖直，水平对齐须改用 **`align-items: flex-end`**，或给单个子项写 **`align-self: flex-end`**。
- **基线对齐**：不同字号的标题与价格可用 **`align-items: baseline`** 对齐文字底线。

#### 2. `gap` 间距与 `flex-wrap` 换行

##### 2.1 `gap` 与自动换行

现代 Flexbox 原生支持 **`gap`**（如 `gap: 10px 8px` 分别控制行距和列距），只在子项之间留白，首尾贴边整齐。

```html-demo
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>gap 与 flex-wrap</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 24px; font-family: system-ui, sans-serif; color: #0f172a; background: #ffffff; }

  .tag-cloud {
    display: flex;
    flex-wrap: wrap;              /* 放不下时自动换行（默认 nowrap 会挤压） */
    gap: 10px 8px;                /* 行距 10px，列距 8px */
    align-content: flex-start;    /* 多行整体贴顶，不拉散行间空隙 */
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
    white-space: nowrap;          /* 标签文字不拆行 */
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

##### 2.2 `align-items` 与 `align-content` 区别

- **`align-items`**：管**单行内**高矮不一的兄弟元素彼此怎么对齐。
- **`align-content`**：仅在 `flex-wrap: wrap` 产生**多行**且容器有富余高度时生效，管多行整体如何分布。

> **兼容性**：主流现代浏览器均已支持 Flexbox `gap`；仅需兼容极旧内嵌 WebView 时才考虑负 margin 回退。

#### 3. `flex: 1` 与 `min-width: 0`

##### 3.1 4 种常用 `flex` 简写

`flex` 是 **`flex-grow`**（抢余量）、**`flex-shrink`**（缩比例）、**`flex-basis`**（初始宽度）三者的简写：

| 写法 | 等价展开 | 含义 | 常见用途 |
| :--- | :--- | :--- | :--- |
| **`flex: 1`** | `1 1 0%` | 忽略内容宽，平分剩余空间 | 固定侧栏 + 自适应主区、等宽列 |
| **`flex: auto`** | `1 1 auto` | 先按内容算，多余再均分 | 长短不一的按钮组 |
| **`flex: none`** | `0 0 auto` | 不放大也不缩小 | 图标、头像、定宽按钮 |
| **`flex: 0 0 240px`** | `0 0 240px` | 锁死 `240px` | 桌面端固定侧边栏 |

##### 3.2 用 `min-width: 0` 防止长内容撑破容器

Flex 子项默认 **`min-width: auto`**，宽度不能小于内部最长不换行词。
主区设 `flex: 1` 后放入长 URL、省略标题或 `<pre>` 时，易出现横向溢出。

```html-demo
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>flex: 1 与 min-width: 0</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 24px; font-family: system-ui, sans-serif; color: #0f172a; background: #ffffff; }

  .layout {
    display: flex;
    gap: 16px;
    max-width: 560px;
    padding: 12px;
    border: 2px solid #0f172a;
    border-radius: 12px;
  }
  .sidebar {
    flex: 0 0 120px;              /* 锁死 120px */
    padding: 12px;
    background: #dbeafe;
    border-radius: 8px;
  }
  .main {
    flex: 1;
    min-width: 0;                 /* 解除 min-width: auto 限制，防止撑破 */
  }
  .ellipsis-title {
    margin: 0 0 8px;
    overflow: hidden;
    text-overflow: ellipsis;      /* 父级有 min-width: 0 才会生效 */
    white-space: nowrap;
  }
  .long-url {
    margin: 0;
    overflow-wrap: anywhere;      /* 长网址强制折行 */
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

> **竖向同理**：`flex-direction: column` 遇内部滚动区或 `<pre>` 撑破高度时，把 **`min-width: 0` 换成 `min-height: 0`**。

#### 4. 导航栏与 `margin-left: auto`

##### 4.1 一行把右侧按钮推到底

在 Flex 容器内，**`margin-left: auto`**（逻辑属性 `margin-inline-start: auto`）
会吸干左侧所有剩余空白，无需为对齐多套一层 `<div>`。

```html-demo
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>Flex 导航栏与 margin-left: auto</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 0; font-family: system-ui, sans-serif; background: #f8fafc; color: #0f172a; }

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

  /* 吃光左侧空白，把操作区整体推到最右 */
  .nav-actions { margin-left: auto; display: flex; gap: 8px; }

  /* 竖向卡片同理：margin-top: auto 让底部按钮齐平 */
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
    margin-top: auto;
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
      <button type="button">切换主题</button>
      <button type="button">登录</button>
    </div>
  </header>

  <article class="card">
    <h4>标题长短不一也没关系</h4>
    <p>底部按钮靠 margin-top: auto 自动贴底。</p>
    <a class="card-cta" href="#">开始学习</a>
  </article>
</body>
</html>
```

> **窄屏防挤压**：在 `375px` 屏宽下，给 `.logo` 和按钮加 **`white-space: nowrap; flex-shrink: 0;`**，防止文字竖着折行。

##### 4.2 双层 Flex 图文卡片（2×2 布局）

真实页面里常把 **Flex 套两层**使用：外层 `<ul>` 负责换行排成两列，内层每个 `<li>` 负责左侧图标 + 右侧文案：

```html-demo
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 14px; font-family: system-ui, sans-serif; color: #0f172a; background: #f8fafc; }
  /* 外层 Flex：自动换行 + 两端对齐 */
  .sol-list {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    max-width: 520px;
  }
  /* 内层 Flex：左图标 + 右文案 */
  .sol-item {
    flex: 1 1 220px;
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 12px;
    border: 1px solid #cbd5e1;
    border-radius: 10px;
    background: #ffffff;
  }
  .sol-icon {
    flex: 0 0 42px;
    height: 42px;
    border-radius: 10px;
    background: #dbeafe;
    color: #1d4ed8;
    font-weight: 700;
    display: grid;
    place-items: center;
  }
  .sol-text h4 { margin: 0 0 3px; font-size: 14px; }
  .sol-text p { margin: 0; font-size: 12px; color: #475569; }
</style>
<ul class="sol-list">
  <li class="sol-item"><span class="sol-icon">01</span><div class="sol-text"><h4>直播电商方案</h4><p>外层管换行，内层管图文。</p></div></li>
  <li class="sol-item"><span class="sol-icon">02</span><div class="sol-text"><h4>本地生活服务</h4><p>图标锁定 42px 不被挤压。</p></div></li>
  <li class="sol-item"><span class="sol-icon">03</span><div class="sol-text"><h4>内容营销中心</h4><p>窄屏自动收拢成单列。</p></div></li>
  <li class="sol-item"><span class="sol-icon">04</span><div class="sol-text"><h4>数据分析看板</h4><p>gap 自动留出均匀间距。</p></div></li>
</ul>
```

#### 5. Flex 与 Grid 怎么选

##### 5.1 核心区别与分工

- **Flexbox**：一维布局，一次只管**一条轴**（行或列），内容主导宽度。
- **CSS Grid**：二维布局，同时锁定**行与列**，先画轨道再放内容。
- **常用搭配**：**页面大骨架用 Grid，局部组件用 Flex。**

| 对比维度 | **Flexbox（一维）** | **CSS Grid（二维）** |
| :--- | :--- | :--- |
| **控制方向** | 单轴（行 **或** 列） | 双轴（行 **和** 列） |
| **主导方式** | 内容决定宽窄 | 轨道决定宽窄（`fr / minmax`） |
| **适用场景** | 导航栏、按钮组、标签云、表单行 | 整页后台骨架、卡片墙、Bento 看板 |
| **末行不满时** | 用 `flex: 1` 会被拉伸变宽 | 严格对齐上方列线 |

##### 5.2 Grid 骨架 + Flex 内部组合示例

```html-demo
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>Grid 骨架 + Flex 顶栏</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 0; font-family: system-ui, sans-serif; color: #0f172a; background: #ffffff; }

  /* 宏观二维骨架：用 Grid */
  .app-shell {
    display: grid;
    grid-template-columns: 160px 1fr;   /* 左 160px 固定，右 1fr 吃满剩余 */
    grid-template-rows: 48px 1fr;       /* 顶栏 48px，主体自动撑满 */
    min-height: 220px;
  }
  /* 顶栏是一维横条：用 Flex */
  .app-header {
    grid-column: 1 / -1;                /* 横跨全部列 */
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 0 16px;
    background: #0f172a;
    color: #fff;
  }
  .app-header .spacer { margin-left: auto; }
  .app-side { padding: 14px; background: #f1f5f9; border-right: 1px solid #e2e8f0; }
  /* Grid 子项同样加 min-width: 0 防长内容撑宽轨道 */
  .app-main { padding: 16px; min-width: 0; }
</style>
</head>
<body>
  <div class="app-shell">
    <header class="app-header">
      <strong>控制台</strong>
      <span class="spacer">管理员</span>
    </header>
    <aside class="app-side">左侧导航</aside>
    <main class="app-main">主内容区（Grid 管骨架，Flex 管顶栏）</main>
  </div>
</body>
</html>
```

> **注意 `fr` 与 `%` 区别**：`grid-template-columns: 50% 50%; gap: 20px;` 总宽为 `100% + 20px` 会溢出；改写 **`1fr 1fr`** 会先扣掉 `gap` 再平分。

#### 6. 自适应卡片墙（`auto-fit` / `minmax`）

##### 6.1 无需媒体查询自动算列数

```css
.cards-grid {
  display: grid;
  /* 每张卡最窄 240px，宽屏自动增列并平分剩余宽度 */
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 16px;
}
```

##### 6.2 `auto-fit` 与 `auto-fill` 区别

假设容器宽 `1000px`，当前只有 **2 张卡片**：

- **`auto-fit`（卡片墙常用）**：折叠多余空列，现有 2 张卡片横向铺满整行。
- **`auto-fill`（保留等宽槽位）**：保留右侧空列占位，卡片维持原本列宽靠左排列。

##### 6.3 窄屏防溢出写法：`min(260px, 100%)`

```html-demo
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta
  name="viewport"
  content="width=device-width, initial-scale=1">
<title>自适应卡片墙</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 16px; font-family: system-ui, sans-serif; background: #f8fafc; color: #0f172a; }

  .cards-grid {
    display: grid;
    /* 视口窄于 260px 时自动退化为 100%，杜绝横向滚动条 */
    grid-template-columns: repeat(auto-fit, minmax(min(260px, 100%), 1fr));
    gap: 16px;
  }
  .card {
    padding: 18px;
    background: #fff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
  }
  .card h4 { margin: 0 0 6px; }
  .card p { margin: 0; color: #475569; font-size: 14px; }
</style>
</head>
<body>
  <section class="cards-grid">
    <article class="card"><h4>卡片 1</h4><p>调整窗口宽度，列数自动变化。</p></article>
    <article class="card"><h4>卡片 2</h4><p>无需手写 @media 断点。</p></article>
    <article class="card"><h4>卡片 3</h4><p>gap 自动管理行列间距。</p></article>
    <article class="card"><h4>卡片 4</h4><p>窄屏自动收拢为单列。</p></article>
  </section>
</body>
</html>
```

> **常见误区**：在 `320px` 窄屏且容器含内边距时，写死 `minmax(300px, 1fr)` 会触发横向滚动条；始终套一层 **`min(260px, 100%)`**。

#### 7. 跨行跨列与 Bento 便当盒布局

##### 7.1 两种网格画法

- **`grid-column: span 2`**：让卡片横向跨两列。
- **`grid-row: span 2`**：让卡片纵向跨两行，适合突出重点卡的 Bento 网格。
- **`grid-template-areas`**：用字符草图命名区域，适合整页固定骨架。

```html-demo
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta
  name="viewport"
  content="width=device-width, initial-scale=1">
<title>Bento 便当盒布局</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 20px; font-family: system-ui, sans-serif; background: #f1f5f9; color: #0f172a; }

  /* 移动优先：小屏默认单列 */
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

  /* 桌面宽屏：切到 3 列 Bento */
  @media (min-width: 768px) {
    .bento {
      grid-template-columns: repeat(3, 1fr);
      grid-auto-rows: minmax(140px, auto);
    }
    .tile-hero { grid-column: span 2; }  /* 横跨 2 列 */
    .tile-tall { grid-row: span 2; }     /* 纵跨 2 行 */
  }
</style>
</head>
<body>
  <section class="bento">
    <div class="tile tile-hero"><h3>主视觉 Hero（span 2）</h3><p>突出核心信息。</p></div>
    <div class="tile tile-tall"><h4>纵跨卡片（row span 2）</h4><p>适合放置动态列表。</p></div>
    <div class="tile"><h4>数据 A</h4><p>98.6% 满意度</p></div>
    <div class="tile"><h4>数据 B</h4><p>0 依赖离线运行</p></div>
  </section>
</body>
</html>
```

##### 7.2 用 `grid-template-areas` 搭整页骨架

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

> **注意点**：
> - `grid-template-areas` 每行名称数必须相同，同名区域须组成**矩形**，空位用 `.` 表示。
> - 窄屏单列下不要保留 `grid-column: span 2`，否则会多造出隐式列挤歪布局。
> - 若需自动填补留白可加 `grid-auto-flow: dense;`，但注意它可能打乱视觉与键盘 Tab 顺序。

#### 8. `place-items: center` 与 `subgrid` 对齐

##### 8.1 两行居中：`place-items: center`

`place-items` 是 `align-items` 与 `justify-items` 的简写：

```css
.empty-state {
  display: grid;
  place-items: center;   /* 水平垂直同时居中 */
  min-height: 240px;
}
```

##### 8.2 用 `subgrid` 对齐多张卡片的标题、正文与按钮

单卡用 `flex-direction: column` 只能让**底部按钮**齐平，正文起点仍会高低错落。
**`subgrid`** 让卡片继承父网格行轨，标题、正文与按钮三条线同时对齐：

```html-demo
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>Subgrid 卡片三线对齐</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 24px; font-family: system-ui, sans-serif; background: #f8fafc; color: #0f172a; }

  .pricing {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 16px;
  }
  .plan {
    display: grid;
    /* 卡片横跨父网格 3 条行轨（标题 / 描述 / 按钮） */
    grid-row: span 3;
    /* 继承父网格行高 */
    grid-template-rows: subgrid;
    gap: 10px;
    padding: 18px;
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
      <button type="button">立即开通</button>
    </article>
    <article class="plan">
      <h4>折成两行的专业版套餐标题示例</h4>
      <p>隔壁标题折行时，描述起点和底部按钮依然水平齐平。</p>
      <button type="button">立即开通</button>
    </article>
    <article class="plan">
      <h4>团队版</h4>
      <p>中等长度的介绍文字。</p>
      <button type="button">联系顾问</button>
    </article>
  </section>
</body>
</html>
```

> **注意点**：
> - `grid-row: span N` 的 `N` 须与卡片直系子元素数量一致（加了角标请包进标题盒或改 `span 4`）。
> - 若需兼容 2023 年前老浏览器，可用 `flex-direction: column` + `margin-top: auto` 降级。

#### 9. 图片与视频防变形（`aspect-ratio` / `object-fit`）

##### 9.1 `<img>` 与 `background` 分工

- **`<img>`**：页面正文内容，支持 `alt` 语义、无障碍读屏与懒加载。
- **`background`**：纯装饰背景，不占语义。渐变背景建议先写 `background-color` 回退：

```css
.hero {
  background-color: #0f172a;                 /* 图片未加载时的底色 */
  background-image: linear-gradient(135deg, #1d4ed8, #7c3aed);
  background-size: cover;                    /* cover 铺满裁切 / contain 完整留白 */
  background-position: center;
  background-repeat: no-repeat;
}
```

##### 9.2 `aspect-ratio` 与 `object-fit`

`aspect-ratio` 锁定容器比例（防加载跳动 CLS），`object-fit` 控制图片填充方式：

| `object-fit` 值 | 表现效果 | 适用场景 |
| :--- | :--- | :--- |
| **`cover`（常用）** | 等比铺满，超出裁切 | 封面图、头像、海报 |
| **`contain`** | 完整显示，不裁切（可留白） | 商品白底图、Logo、图表 |
| **`fill`（默认）** | 强行拉伸，易变形 | 基本不用 |

```html-demo
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>aspect-ratio 与 object-fit</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 24px; font-family: system-ui, sans-serif; display: flex; gap: 20px; flex-wrap: wrap; color: #0f172a; background: #ffffff; }

  .media-card {
    width: 300px;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    overflow: hidden;
    background: #fff;
  }
  /* 16:9 封面槽位：图片未加载前已占好高度 */
  .thumb {
    width: 100%;
    aspect-ratio: 16 / 9;
    background: linear-gradient(135deg, #3b82f6, #8b5cf6);
  }
  .thumb img, .thumb video {
    display: block;                /* 去掉底部行内基线缝隙 */
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center 20%;   /* 人像焦点偏上，防裁掉头顶 */
  }
  /* 1:1 圆形头像 */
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
      <svg
        viewBox="0 0 400 225"
        width="100%"
        height="100%"
        aria-label="示例封面">
        <rect width="400" height="225" fill="#1e293b"/>
        <circle cx="200" cy="112" r="56" fill="#38bdf8"/>
      </svg>
    </div>
    <div style="padding: 12px;">16:9 封面槽位（零跳动）</div>
  </article>
  <div class="avatar" aria-label="1:1 圆形头像"></div>
</body>
</html>
```

> **常见误区**：同时写 `width: 100%`、`aspect-ratio: 16 / 9` 与固定 `height: 300px` 时，显式 `height` 会压过比例导致失真。

<details class="ztjh-deepdive">
<summary>维护老项目与图标选型：SVG vs Iconfont vs CSS 精灵图</summary>

| 方案 | 本质 / 优点 | 短板 | 适用场景 |
| :--- | :--- | :--- | :--- |
| **内联 SVG（现代首选）** | 矢量不糊、可改色、零额外请求 | 极复杂插画体积大 | 绝大多数新项目图标 |
| **字体图标（Iconfont）** | 图标本质是字体，体积小、单色改色方便 | 仅单色；加载失败变方框 | 维护老项目 / 批量单色图标 |
| **CSS 精灵图（Sprite）** | 多张小图拼一张大图，减少 HTTP 请求 | 改图麻烦、高分屏易糊 | 老项目背景图维护 |

- **精灵图 3 步**：① 建与小图等大的盒子；② 设 `background-image` 为精灵图；③ 用 **`PxCook`** 量目标小图左上角坐标，**取负值**填入 `background-position`（如 `-256px -276px`）。
- **Iconfont（iconfont.cn）5 步**：① 选图标加购物车 → 添加到项目 → 下载本地；② 解压改名 `iconfont` 放到项目目录（参考包内 `demo_index.html`）；③ 引入 `<link rel="stylesheet" href="./iconfont/iconfont.css">`；④ 标签加双类名 `<span class="iconfont icon-xxx"></span>`；⑤ **易错点：改大小和颜色必须用 `.iconfont` 类选择器，不要用 `span` 标签选择器**（`.iconfont` 优先级高于 `span`，否则覆盖失败）。
- **自定义上传**：可在 iconfont 官网上传 `.svg` 矢量图生成字体图标。
- **裁剪提示**：旧的 `clip: rect(...)` 已过时，请改用 `clip-path`。

</details>

#### 10. Flex 布局（Flexbox）与 Grid 实时演练台

下方演练台内置零依赖实时预览，按下面 **4 个步骤**逐一拖动观察：

<!-- WIDGET:css_layout_lab -->

##### 10.1 4 个观察任务

1. **切换主轴**：在 Flexbox 模式下将方向从 `row` 改为 `column`，观察 `justify-content` 改为控制垂直方向。
2. **对比换行**：增加卡片或收窄容器，对比 `nowrap`（挤压）与 `wrap`（自动折行）。
3. **观察 `gap`**：拖动 `gap` 从 `0px` 到 `24px`，确认最外圈边缘始终对齐。
4. **对比 Flex 与 Grid**：切换到 Grid 模式调小最小列宽，观察末行卡片与上方列线的对齐差异。

> **排错技巧**：按 `F12` → Elements 面板点击元素旁的 `flex` 或 `grid` 徽章，可直接叠加显示真实轴线与轨道辅助线。

### 第 9 课 CSS 响应式、主题、动效与实战

#### 1. 移动优先响应式与断点规范

##### 1.1 4 个核心概念

**移动优先（Mobile-First）**：基础 CSS 先适配窄屏，变宽后再用 `min-width` 逐级增强。

| 概念 | 含义 | 写法影响 |
| :--- | :--- | :--- |
| **物理像素** | 屏幕硬件发光点 | 同尺寸屏幕可排 2 倍、3 倍点 |
| **CSS 像素** | 样式里的 `px` 逻辑单位 | 浏览器自动映射到物理像素 |
| **布局视口** | 排版所用的页面宽度 | 漏写 `viewport` 会按约 `980px` 缩放 |
| **`DPR`** | 每 1 个 CSS 像素对应的物理像素 | `DPR=2` 时 `200px` 图宜配 `400px` 位图 |

```html
<img
  src="cover-640.jpg"
  srcset="cover-640.jpg 640w, cover-1280.jpg 1280w"
  sizes="(min-width: 800px) 50vw, 100vw"
  width="640"
  height="360"
  alt="文章封面">
```

- **单位建议**：容器用 Grid / Flex + 百分比，字号用 `rem / clamp()`，整屏高度用 `min-height: 100dvh`；不建议硬改全页 `rem + flexible.js`。

##### 1.2 `@media` 断点规范

- 移动优先下 `min-width` 从**小到大**排列（`max-width` 从大到小）。
- 禁止用 `user-scalable=no` 锁死手机缩放。
- **完整 `@media` 与外部引入**：`@media screen and (min-width: 768px) { ... }`（常见类型 `screen` 屏幕 / `print` 打印 / `speech` 读屏 / `all` 默认；方向 `orientation: portrait / landscape`）；也可直接在 `<link>` 上挂条件：`<link rel="stylesheet" media="(max-width: 768px)" href="./mobile.css">`。

| 断点 | 代表设备 | 常见变化 |
| :--- | :--- | :--- |
| **`< 640px`（默认）** | 手机竖屏 | 单列堆叠、触控目标 `≥ 44px` |
| **`min-width: 640px`** | 大屏手机 | 双列卡片 |
| **`min-width: 768px`** | 平板竖屏 | 导航展开、双栏布局 |
| **`min-width: 1024px`** | 笔记本 | 侧边栏常驻、三到四列网格 |
| **`min-width: 1280px`** | 桌面大屏 | 限制内容 `max-width` 并居中 |

##### 1.3 移动优先响应模板

```css
/* 默认：手机单列（无需媒体查询） */
.page-layout {
  display: grid;
  grid-template-columns: 1fr;
  gap: 16px;
  width: min(100% - 32px, 1200px);   /* 左右各留 16px，最宽 1200px */
  margin-inline: auto;
}
.mobile-only { display: block; }
.desktop-nav { display: none; }

/* 平板（≥ 768px）：双列 + 展开导航 */
@media (min-width: 768px) {
  .mobile-only { display: none; }
  .desktop-nav { display: flex; gap: 20px; }
  .page-layout { grid-template-columns: 1fr 1fr; }
}

/* 桌面（≥ 1024px）：左固定侧栏 + 右主区 */
@media (min-width: 1024px) {
  .page-layout { grid-template-columns: 240px 1fr; gap: 24px; }
}
```

##### 1.4 必写 `<meta name="viewport">`

```html
<meta
  name="viewport"
  content="width=device-width, initial-scale=1">
```

> **常见问题**：漏写这行标签时，手机会把自己当成 `980px` 宽桌面屏缩放，所有 `@media` 断点失效。

<details class="ztjh-deepdive">
<summary>国内面试与老项目适配：PxCook 2x、rem / flexible.js 与 vw</summary>

- **二倍图与 `PxCook 2x`**：设计师常以 `375px` 逻辑屏输出 `750px` 二倍图。用 **`PxCook`** 打开 `750px` 设计稿时，在设置中切为 **`2x`** 模式，测出来的宽度自动按 `375px` 基准折算，写代码直接照抄。
- **`rem` 等比适配方案**（`1rem = <html> font-size`）：把视口分成 `10` 份（如 `375px → 37.5px`），公式：**`rem 值 = 设计稿 px ÷ (视口宽 ÷ 10)`**（例：`68 ÷ 37.5 = 1.813rem`）。老项目常用手淘 **`flexible.js`** 自动设置根字号（须放在 `<body>` 内引入）。
- **`vw` 等比适配方案**（无需 JS）：`1vw = 1% 视口宽`，公式：**`vw 值 = 设计稿 px ÷ (视口宽 ÷ 100)`**（例：`375px` 下 `68 ÷ 3.75 = 18.13vw`）。
- **关键避坑**：**只用 `vw`，不要和 `vh` 混用！** 全面屏手机屏幕修长，若宽用 `vw` 高用 `vh`，正方形卡片会被拉成长方形变形。
- **现代新项目建议**：日常布局用 **Flex / Grid + 百分比**，字号用 **`rem / clamp()`**，全屏高度用 **`100dvh`**，不再强改全页 `flexible.js`。

</details>

#### 2. CSS 变量与日夜双主题

##### 2.1 语义化变量与一键换肤

将色值抽成**语义化 CSS 变量**（`--bg`、`--surface`、`--text`、`--accent`）。
切换 `data-theme="dark"` 时只改变量值，组件样式一行不动。

> **运行方式**：含 `<script>` 交互（离线预览沙箱会禁用脚本），保存为 `theme-toggle.html` 双击用浏览器打开即可点击换肤。

```html
<!doctype html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<title>CSS 变量日夜双主题</title>
<style>
  /* 1) 亮色默认语义变量 */
  :root {
    color-scheme: light;          /* 同步原生滚动条与表单控件 */
    --bg: #f8fafc;
    --surface: #ffffff;
    --text: #0f172a;
    --text-muted: #475569;
    --border: #e2e8f0;
    --accent: #2563eb;
  }

  /* 2) 暗色仅覆盖变量值 */
  html[data-theme="dark"] {
    color-scheme: dark;
    --bg: #0b1120;
    --surface: #1e293b;
    --text: #f1f5f9;
    --text-muted: #94a3b8;
    --border: #334155;
    --accent: #60a5fa;
  }

  /* 3) 组件只消费变量 */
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
    <p>所有颜色由语义变量统一控制。</p>
    <button
      type="button"
      class="toggle-btn"
      id="btn">切换日/夜主题</button>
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

##### 2.2 命名与系统偏好

- **用语义名**：写 `--surface`、`--text-muted`，勿写 `--white`（暗色模式下会变成矛盾的 `--white: #1e293b`）。
- **勿漏 `color-scheme: dark`**：否则原生滚动条与下拉框仍会刺眼发白。
- **跟随系统**：可叠加 `@media (prefers-color-scheme: dark)`。

#### 3. 流体排版 `clamp()` 与容器查询

##### 3.1 `clamp(最小值, 理想值, 最大值)`

用一行替代多档字号 `@media`，让字号与间距随视口平滑缩放并锁住上下限：

```css
/* 最小 24px，中间随视口平滑缩放，最大 48px */
h1 { font-size: clamp(1.5rem, 1rem + 2.5vw, 3rem); }

/* 区块上下留白同样可用 */
.section { padding-block: clamp(2rem, 5vw, 5rem); }
```

- **中间项带 `rem`**：写 `1rem + 2.5vw`（非纯 `5vw`），保证浏览器放大默认字号时标题同步缩放。

##### 3.2 `@container` 容器查询

`@media` 看的是**整块屏幕宽度**；`@container` 让组件根据**自身父容器宽度**切换布局，同一卡片放进宽主区或窄侧栏都能自适应。

```html-demo
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>@container 容器查询</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 20px; font-family: system-ui, sans-serif; display: grid; gap: 20px; color: #0f172a; background: #ffffff; }

  /* 1) 父容器声明为查询容器 */
  .slot { container-type: inline-size; border: 1px dashed #94a3b8; padding: 12px; }
  .slot-wide { max-width: 560px; }
  .slot-narrow { max-width: 260px; }

  /* 2) 默认窄形态：竖向 */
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

  /* 3) 父容器宽 >= 400px 时切为横向 */
  @container (min-width: 400px) {
    .profile-card { flex-direction: row; align-items: center; }
  }
</style>
</head>
<body>
  <div class="slot slot-wide">
    <div class="profile-card">
      <div class="avatar"></div>
      <div>宽主区：自动横向排布</div>
    </div>
  </div>
  <div class="slot slot-narrow">
    <div class="profile-card">
      <div class="avatar"></div>
      <div>窄侧栏：自动竖向堆叠</div>
    </div>
  </div>
</body>
</html>
```

> **常见问题**：
> - `@container` 不生效：多数是漏给**父容器**加 `container-type: inline-size`（不要加在组件自身）。
> - 勿写 `container-type: size`（易导致高度塌陷为 `0`）。
> - 多层嵌套时可加 `container-name: card-slot;` 精确匹配。

#### 4. 逻辑属性与 `:is()` / `:where()` / `:has()`

##### 4.1 逻辑属性

按书写方向自动映射，比物理方向更简短且天然兼容多语言（如从右到左 RTL）：

| 传统物理写法 | **现代逻辑简写** | 中文横排含义 |
| :--- | :--- | :--- |
| `margin-left` + `margin-right` | **`margin-inline`** | 左右外边距 |
| `padding-top` + `padding-bottom` | **`padding-block`** | 上下内边距 |
| `margin-left` | **`margin-inline-start`** | 行首外边距 |
| `top/right/bottom/left: 0` | **`inset: 0`** | 四边同时归零 |

##### 4.2 3 个现代选择器

- **`:is(h1, h2, h3) a`**：批量合并前缀，权重取括号内**最高值**。
- **`:where(h1, h2, h3) a`**：语法同 `:is()`，但**权重恒为 `0`**，最适合做重置。
- **`:has()`**：按内部后代状态反过来选中**父容器**。

```html-demo
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>:has() 与逻辑属性</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 24px; font-family: system-ui, sans-serif; display: grid; gap: 12px; color: #0f172a; background: #ffffff; }

  /* :where() 零权重重置 */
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
  /* 内部 checkbox 被勾选时，高亮整个父卡片 */
  .option-card:has(input:checked) {
    border-color: #2563eb;
    background: #eff6ff;
  }
</style>
</head>
<body>
  <label class="option-card"><input type="checkbox"> 方案 A：基础入门</label>
  <label class="option-card"><input type="checkbox" checked> 方案 B：进阶实战（已选高亮）</label>
</body>
</html>
```

> **性能提醒**：不要写 `* :has(*)` 这类无边界通配扫描，始终挂在具体类名上（如 `.option-card:has(...)`）。

#### 5. `transform`、`animation` 与 60fps

- **`transition`**：状态 A 到 B 的平滑过渡（如悬停、展开）。
- **`@keyframes` + `animation`**：沿时间轴经历多个关键帧（如旋转加载、入场）。

##### 5.1 `transform` 常用函数

`transform` 只改变视觉形态，不挤压周围元素布局：

| 函数 | 作用 | 常用单位 |
| :--- | :--- | :--- |
| **`translate(x, y)`** | 平移 | `px` 或 `%`（相对自身） |
| **`rotate(angle)`** | 旋转 | `deg`（正值顺时针） |
| **`scale(x, y)`** | 缩放 | 无单位倍数 |
| **`skew(x, y)`** | 倾斜 | `deg`（正文慎用） |

- **`transform-origin`**：旋转/缩放中心点，默认中心，可改为 `top left` 等。
- **两个高频细节**：① `translate(%)` 的百分比参照**盒子自身宽高**；② **多重转换先平移再旋转**（`transform: translateX(120px) rotate(360deg);`），因为旋转会带动元素坐标轴一起转。

```html-demo
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 14px; font-family: system-ui, sans-serif; color: #0f172a; background: #ffffff; display: flex; flex-wrap: wrap; gap: 16px; }
  /* 1) 双开门 hover */
  .door-box {
    position: relative;
    display: flex;
    width: 220px;
    height: 92px;
    overflow: hidden;
    border-radius: 10px;
    background: #0f172a;
    color: #fff;
    place-items: center;
    justify-content: center;
  }
  .door {
    position: absolute;
    top: 0;
    width: 50%;
    height: 100%;
    display: grid;
    place-items: center;
    font-weight: 700;
    transition: transform 0.35s ease;
  }
  .door-l { left: 0; background: #2563eb; }
  .door-r { right: 0; background: #1d4ed8; }
  .door-box:hover .door-l { transform: translateX(-100%); }
  .door-box:hover .door-r { transform: translateX(100%); }

  /* 2) 播放按钮缩放淡入 */
  .video-card {
    position: relative;
    width: 220px;
    height: 92px;
    overflow: hidden;
    border-radius: 10px;
    background: linear-gradient(135deg, #334155, #0ea5e9);
    color: #fff;
    display: grid;
    place-items: center;
    font-size: 13px;
  }
  .video-card::after {
    content: "▶";
    position: absolute;
    left: 50%;
    top: 50%;
    width: 44px;
    height: 44px;
    line-height: 44px;
    text-align: center;
    border-radius: 50%;
    background: rgba(15, 23, 42, 0.78);
    color: #fff;
    opacity: 0;
    transform: translate(-50%, -50%) scale(2.4);
    transition: transform 0.25s ease, opacity 0.25s ease;
  }
  .video-card:hover::after {
    opacity: 1;
    transform: translate(-50%, -50%) scale(1);
  }
</style>
<div class="door-box">
  <span>惊喜内容</span>
  <div class="door door-l">左门</div>
  <div class="door door-r">右门</div>
</div>
<div class="video-card">悬停看播放按钮缩放</div>
```

```html-demo
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body {
    min-height: 200px;
    margin: 0;
    display: grid;
    place-items: center;
    font-family: system-ui, sans-serif;
    background: #f8fafc; color: #0f172a; }
  .demo { display: flex; align-items: center; gap: 32px; padding: 24px; }
  .card {
    width: 180px;
    padding: 18px;
    border-radius: 14px;
    background: #fff;
    border: 1px solid #e2e8f0;
    /* 显式列出需要过渡的属性，勿用 transition: all */
    transition: transform 180ms ease, box-shadow 180ms ease;
  }
  .card:hover, .card:focus-visible {
    transform: translateY(-6px) rotate(-1deg);
    box-shadow: 0 16px 30px rgb(15 23 42 / 0.16);
  }
  .loader {
    width: 44px;
    height: 44px;
    border-radius: 50%;
    border: 5px solid #dbeafe;
    border-top-color: #2563eb;
    animation: spin 800ms linear infinite;
  }
  @keyframes spin { to { transform: rotate(1turn); } }
  /* 尊重系统「减少动态效果」设置 */
  @media (prefers-reduced-motion: reduce) {
    .card { transition: none; }
    .card:hover, .card:focus-visible { transform: none; }
    .loader { animation: none; }
  }
</style>
<div class="demo">
  <article class="card" tabindex="0">悬停或按 Tab 聚焦上浮。</article>
  <div
  class="loader"
  role="status"
  aria-label="正在加载"
></div>
</div>
```

##### 5.2 `@keyframes` 常用控制

```css
.notice {
  animation-name: notice-in;
  animation-duration: 320ms;
  animation-timing-function: ease-out;
  animation-fill-mode: both;        /* 延迟前取首帧，结束后保尾帧 */
}
@keyframes notice-in {
  from { opacity: 0; transform: translateY(-12px); }
  to   { opacity: 1; transform: translateY(0); }
}
```

- **简写时间顺序**：`animation: notice-in 320ms 100ms ease-out both;`（第 1 个为**持续时间**，第 2 个为**延迟**）。
- **无障碍兜底**：必须配 `@media (prefers-reduced-motion: reduce)` 减弱或关闭非必要位移。

**`animation` 完整 8 个子属性速查**：

| 子属性 | 作用与常用值 |
| :--- | :--- |
| `animation-name` / `animation-duration` | 动画名与时长（**两者必填**） |
| `animation-timing-function` | `linear` / `ease-in-out` / `cubic-bezier(...)` / **`steps(N)`（逐帧跳变）** |
| `animation-delay` | 延迟启动时间（双时间值时：**第 1 个时长，第 2 个延迟**） |
| `animation-iteration-count` | 播放次数，或 **`infinite`（无限循环）** |
| `animation-direction` | `normal` / `reverse` / **`alternate`（来回交替）** |
| `animation-fill-mode` | `none` / `forwards`（停末帧）/ `backwards` / `both` |
| `animation-play-state` | **`paused`（暂停）** / `running`，常配 `:hover` 悬停暂停 |

- **多组动画必用逗号分隔**：`animation: run 1s steps(12) infinite, move 3s forwards;`（漏逗号会导致整行失效）。
- **两个经典套路**：① **无缝走马灯**——在图片列表末尾补齐与可视区等宽的「替身图」，配合 `linear infinite` 与 `:hover { animation-play-state: paused; }`；② **精灵图逐帧动画**——用 `steps(12)` 从 `0 0` 跳到 `-1680px 0`（每帧 `140px × 12`）。

**3D 翻转与透视基础**

- **`translate3d(x, y, z)`**：必须用逗号写全 **3 个值**，少写一个不生效。
- **`perspective: 800px–1200px`**：**必须加给直接父级**（加给爷爷辈不生效），才有近大远小透视。
- **`transform-style: preserve-3d`**：让子级留在真 3D 空间（如正面 `translateZ(20px)`、顶面 `rotateX(90deg) translateZ(20px)`）；仍须保证关闭动画后内容完整可读。

```html-demo
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 18px; font-family: system-ui, sans-serif; color: #0f172a; background: #ffffff; display: flex; gap: 16px; }
  /* perspective 必须加在直接父级上！ */
  .nav3d { list-style: none; padding: 0; margin: 0; display: flex; gap: 12px; perspective: 800px; }
  .nav3d li {
    position: relative;
    width: 110px;
    height: 40px;
    transform-style: preserve-3d;
    transition: transform 0.35s ease;
    cursor: pointer;
  }
  .nav3d li:hover { transform: rotateX(-90deg); }
  .nav3d span {
    position: absolute;
    inset: 0;
    display: grid;
    place-items: center;
    font-size: 13px;
    font-weight: 600;
    border-radius: 6px;
    color: #fff;
  }
  .nav3d .front { background: #2563eb; transform: translateZ(20px); }
  /* 顶面先绕 X 轴转 90° 再沿新 Z 轴推 20px */
  .nav3d .top { background: #0f172a; transform: rotateX(90deg) translateZ(20px); }
</style>
<ul class="nav3d">
  <li><span class="front">首页</span><span class="top">Home</span></li>
  <li><span class="front">课程</span><span class="top">Courses</span></li>
</ul>
```

##### 5.3 性能选型与伪元素阴影技巧

| 动画属性 | 触发阶段 | 流畅度 | 推荐替代 |
| :--- | :--- | :--- | :--- |
| **`top / left / margin`** | Layout → Paint → Composite | 易卡顿 | **`transform: translate3d(...)`** |
| **`width / height`** | Layout → Paint → Composite | 易卡顿 | 按需用 **`transform: scale(...)`** |
| **`background / box-shadow`** | Paint → Composite | 中等 | 大面积改用伪元素 **`opacity`** 淡入 |
| **`transform / opacity`** | **仅 Composite（GPU）** | **稳 60fps** | **首选** |

```css
.anim-card {
  position: relative;
  transition: transform 0.25s cubic-bezier(0.22, 1, 0.36, 1);
}
/* 用伪元素过渡 opacity 模拟阴影淡入，避免直接动画 box-shadow */
.anim-card::after {
  content: "";
  position: absolute;
  inset: 0;
  border-radius: inherit;
  box-shadow: 0 18px 36px -12px rgba(15, 23, 42, 0.22);
  opacity: 0;
  transition: opacity 0.25s ease;
  pointer-events: none;
}
.anim-card:hover { transform: translateY(-4px); }
.anim-card:hover::after { opacity: 1; }
```

> **注意**：不要批量写 `will-change: transform;`（会暴涨显存）；不要写 `transition: all 0.3s;`（会误动画无关属性）。

#### 6. 渐变、柔和阴影与玻璃拟态

##### 6.1 渐变与半透明背景

- **`linear-gradient`**：线性渐变背景（前面保留 `background-color` 回退）。
- **`radial-gradient`**：径向渐变背景。
- **`rgb(0 0 0 / 0.3)`** 只透明背景；**`opacity: 0.3`** 会让内部文字一起变淡。

```html-demo
<style>
  body { margin: 24px; font-family: system-ui, sans-serif; background: #f8fafc; color: #0f172a; }
  .banner {
    padding: 28px;
    border-radius: 18px;
    color: #fff;
    background-color: #1d4ed8;
    background-image:
      radial-gradient(circle at 85% 20%, #60a5fa 0, transparent 32%),
      linear-gradient(135deg, #1d4ed8, #6d28d9);
  }
  .veil {
    margin-top: 12px;
    padding: 12px;
    color: #0f172a;
    background: rgb(255 255 255 / 0.82);
    border-radius: 10px;
  }
</style>
<section class="banner">
  <h3>渐变标题区</h3>
  <p class="veil">文字放在高不透明底板上，背景再花也清晰可读。</p>
</section>
```

**实用案例：产品渐变遮罩（hover 淡入 + 文字 `z-index` 压顶）与径向高光按钮**：

```html-demo
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 14px; font-family: system-ui, sans-serif; color: #0f172a; background: #f8fafc; display: flex; flex-wrap: wrap; gap: 16px; align-items: center; }
  .prod-card {
    position: relative;
    width: 240px;
    height: 110px;
    border-radius: 12px;
    overflow: hidden;
    background: linear-gradient(120deg, #93c5fd, #e0f2fe 55%, #bfdbfe);
    border: 1px solid #cbd5e1;
  }
  .prod-mask {
    position: absolute;
    inset: 0;
    background-image: linear-gradient(transparent 20%, rgba(15, 23, 42, 0.72));
    opacity: 0;
    transition: opacity 0.25s ease;
  }
  .prod-title {
    position: absolute;
    left: 12px;
    bottom: 10px;
    z-index: 2;
    margin: 0;
    font-size: 13px;
    color: #0f172a;
    transition: color 0.25s ease;
  }
  .prod-card:hover .prod-mask { opacity: 1; }
  .prod-card:hover .prod-title { color: #ffffff; }
  .gloss-btn {
    padding: 10px 22px;
    border: none;
    border-radius: 999px;
    color: #fff;
    font-weight: 700;
    cursor: pointer;
    background-color: #2563eb;
    background-image: radial-gradient(60px 28px at 32% 24%, rgba(255, 255, 255, 0.42), transparent);
  }
</style>
<div class="prod-card">
  <div class="prod-mask"></div>
  <p class="prod-title">悬停卡片查看渐变遮罩</p>
</div>
<button type="button" class="gloss-btn">径向高光按钮</button>
```

##### 6.2 阴影、毛玻璃与细滚动条

```css
/* 1) 多层柔和阴影：近层轮廓 + 远层氛围 */
.elevated-card {
  background: #ffffff;
  border: 1px solid rgba(15, 23, 42, 0.08);
  border-radius: 16px;
  box-shadow:
    0 1px 2px rgba(15, 23, 42, 0.05),
    0 12px 28px -8px rgba(15, 23, 42, 0.12);
}

/* 2) 毛玻璃吸顶栏：保持底色透明度足够高，保证对比度 >= 4.5:1 */
.glass-header {
  background: rgba(255, 255, 255, 0.78);
  -webkit-backdrop-filter: blur(14px) saturate(160%);
  backdrop-filter: blur(14px) saturate(160%);
  border-bottom: 1px solid rgba(15, 23, 42, 0.08);
}
html[data-theme="dark"] .glass-header {
  background: rgba(15, 23, 42, 0.78);
  border-bottom-color: rgba(148, 163, 184, 0.16);
}
/* 旧浏览器无模糊支持时抬高底色透明度 */
@supports not (backdrop-filter: blur(1px)) {
  .glass-header { background: rgba(255, 255, 255, 0.96); }
}

/* 3) 细滚动条（标准 + WebKit） */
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

> **性能提醒**：`backdrop-filter: blur()` 合成开销较高，只用在顶栏或弹窗遮罩等少数区域，切勿挂在长列表每张卡片上。

#### 7. CSS 工程方案选型与 `@layer`

##### 7.1 三种主流方案对比

学完前面的 CSS 基础与布局后，项目选型主要看团队规模与工程形态（最终产物均编译为原生 CSS）：

| 方案 | 优点 | 短板 | 适用场景 |
| :--- | :--- | :--- | :--- |
| **原生 CSS + 变量 + `@layer`** | 零构建、零依赖、最轻量 | 多人需约定命名规范（如 BEM） | 静态站、个人作品集、离线工具 |
| **CSS Modules** | 自动哈希类名，避免冲突 | 跨组件共享需配合变量 | React / Vue 中大型后台 |
| **Tailwind CSS** | 免起类名、设计尺度统一 | 跳过原生 CSS 会难排查 | 高频迭代团队与设计系统 |

<details class="ztjh-deepdive">
<summary>按需了解：Less 预处理器速查（看懂老项目）</summary>

- **本质与插件**：`.less` 浏览器不识别，须编译为 `.css` 引入；VS Code 装 **`EaSy LESS`** 保存自动编译。
- **变量与注释**：`@brand: #2563eb;`；`// 单行注释` **不会**编译到 CSS，`/* 块注释 */` **会**编译。
- **运算与除法坑**：`+ - *` 直接写；**除法必须加小括号 `()`**（如 `width: (68 / 37.5rem);` → `1.81333333rem;`）或 `./`。
- **嵌套与 `&` 坑**：默认嵌套生成后代选择器；伪类必须加 **`&`**（`&:hover` 编译为 `a:hover`，**不加 `&` 会误变成 `a :hover`**）。
- **导入与导出（写在文件第 1 行）**：`@import './base.less';`；导出到目录 `// out: ./css/`（**目录名末尾必加 `/`**）；禁止导出 `// out: false`。

</details>

<details class="ztjh-deepdive">
<summary>按需了解：Bootstrap 5 速查（12 栅格 / 常用类 / 图标）</summary>

- **版本特点**：Bootstrap v5 **不依赖 jQuery、不支持 IE**，下载后引入 `bootstrap.min.css`（交互组件再补 `bootstrap.min.js`）。VS Code 可装 **`IntelliSense for CSS class names in HTML`** 自动补全类名。
- **12 栅格骨架**：`版心 (.container) → 行 (.row) → 列 (.col-*-*)`，例：`.col-xl-3 .col-md-6 .col-sm-12` 表示 `≥1200px` 一行 4 列、`≥768px` 一行 2 列、`≥576px` 一行 1 列。
- **常用全局类**：按钮 `btn` / `btn-success` / `btn-warning` / `btn-lg` / `btn-sm`；表格 `table` / `table-striped` / `table-hover` / `table-success`。
- **Bootstrap Icons**：引入 `font/bootstrap-icons.css` 后写 `<span class="bi-android2"></span>`，同样用 `.bi-android2` 改字号与颜色。

</details>

##### 7.2 用原生 `@layer` 管理优先级

```css
/* 后声明的层永远压过先声明的层 */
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

#### 8. 综合实战：响应式作品集与日夜主题

##### 8.1 零基础最小版

将前面 CSS3 核心能力（变量、Grid 自适应、`clamp()`、动效降级）压缩成一份可直接双击运行的单文件：

```html
<!doctype html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<meta
  name="viewport"
  content="width=device-width, initial-scale=1">
<title>响应式主题卡片</title>
<style>
  /* 主题变量集中在根节点 */
  :root { --bg:#f8fafc; --card:#ffffff; --text:#0f172a; --accent:#2563eb; }
  html[data-theme="dark"] { --bg:#0b1120; --card:#1e293b; --text:#f1f5f9; --accent:#60a5fa; }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    min-height: 100dvh;
    display: grid;
    place-items: center;
    padding: 16px;
    font-family: system-ui, sans-serif;
    background: var(--bg);
    color: var(--text);
  }
  .grid {
    width: min(100%, 920px);
    display: grid;
    gap: 16px;
    grid-template-columns: repeat(auto-fit, minmax(min(240px, 100%), 1fr));
  }
  .card {
    padding: 20px;
    border-radius: 16px;
    background: var(--card);
    border: 1px solid color-mix(in srgb, var(--text) 15%, transparent);
    transition: transform .2s ease;
  }
  .card:hover { transform: translateY(-3px); }
  .card h2 { margin: 0 0 8px; font-size: clamp(1.25rem, 3vw, 1.75rem); }
  .card a { color: var(--accent); }
  @media (prefers-reduced-motion: reduce) {
    .card { transition: none; }
    .card:hover { transform: none; }
  }
</style>
</head>
<body>
  <main class="grid">
    <article class="card"><h2>卡片一</h2><p>流式字号与自适应网格</p><a href="#a">查看</a></article>
    <article class="card"><h2>卡片二</h2><p>暗色主题由变量切换</p><a href="#b">查看</a></article>
  </main>
  <script>
    // 按 D 键切换日/夜主题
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

- **成功了长这样**：保存为 `theme-min.html` 双击打开，`320px` 手机单列、`768px` 以上并排，按 `D` 键日夜同步切换且无横向滚动。
- **常见错误**：若去掉 `min(240px, 100%)` 改写 `minmax(240px, 1fr)`，`320px` 窄屏会出现横向滚动条。

##### 8.2 完整单文件源码（`portfolio.html`）

<details class="ztjh-deepdive" open>
<summary>展开完整源码（复制保存为 portfolio.html 双击打开）</summary>

```html
<!doctype html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<meta
  name="viewport"
  content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>林澈 · 前端与交互作品集</title>
<style>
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
    overflow-x: clip;
    font-family: system-ui, -apple-system, "PingFang SC", sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.6;
  }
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
    margin-left: auto;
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
        <p>基于 CSS Grid 与 clamp() 打造，手机与宽屏均零错位。</p>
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

##### 8.3 通关验收清单

- 点击右上角「切换日/夜」，背景、卡片与滚动条同步变色。
- `F12` 切到 **`375px`** 手机宽，Console 执行 `document.documentElement.scrollWidth > window.innerWidth` 返回 **`false`**。
- 向下滚动，`topbar` 吸顶不消失，卡片悬停上浮顺滑。

> **配套工程**：[taskhub-fullstack](../../projects/taskhub-fullstack/README.md)（可练习补齐响应式布局、高对比主题与触控尺寸）。

##### 8.4 进阶目录结构与上线检查

```text
portfolio-site/
├── src/features/portfolio/{ui,state,tokens,assets}/
├── src/shared/{layout,typography,a11y}/
├── public/images/
├── scripts/check-tokens.mjs
└── .github/workflows/pages.yml
```

| 层 | 职责 | 边界 |
| :--- | :--- | :--- |
| **`tokens`** | 亮暗主题变量、间距与断点 | 不散落私有色值 |
| **`layout`** | 容器、网格、流体字号与焦点环 | 不耦合具体文案 |
| **`ui/state`** | 作品卡、筛选与主题状态 | 最小化持久化 |

- **配置与隐私**：外部链接与统计配置分离，不把令牌放进 `localStorage`。
- **对比度与主题**：亮暗两套主题正文、按钮与焦点环均通过对比度检查。
- **性能与动效**：仅动画 `transform / opacity`，`prefers-reduced-motion` 下停用位移。
- **响应式与键盘**：`320px–1440px` 无横向溢出，触控目标 `≥ 44px`，键盘 Tab 顺序一致。

## 第三部分：JavaScript 核心、异步与实战（第 10–15 课）

### 第 10 课 JavaScript 简介与基础语法

#### 1. JavaScript 简介

##### 1.1 JavaScript 是什么与演进

**1.1 JavaScript 是什么**

**`JavaScript`**：简称 **`JS`**，是让网页「动起来、能交互」的编程语言。

- **命名由来**：1995 年由布兰登·艾奇设计，原名 Mocha / LiveScript，后为借 Java 热度改名：**它和 Java 没有血缘关系。**
- **定位**：**HTML** 管结构，**CSS** 管样式，**JS** 管逻辑与交互；浏览器原生内置，无需装编译器。
- **文件扩展名**：**`.js`**（ES 模块也常用 **`.mjs`**）。

**1.2 执行链路与版本演进**

```text
JS 源码 (.js / .mjs) → 词法语法解析 → AST 抽象语法树 → Ignition 解释执行 → TurboFan JIT 优化
```

| 版本 | 年份 | 关键变化 |
| :--- | :--- | :--- |
| **ES5** | 2009 | 严格模式 `'use strict'`、`JSON`、数组 `map / filter / reduce` |
| **ES6（ES2015）** | 2015 | **`let / const`**、箭头函数、`class`、`Promise`、`import / export`、`Map / Set` |
| **ES2017–2020** | 2017–20 | **`async / await`**、可选链 `?.`、空值合并 `??`、`BigInt` |
| **ES2022–2024** | 2022–24 | 顶层 `await`、类私有字段 `#x`、`Object.hasOwn`、`toSorted()` |

**1.3 核心概念与工具**

| 核心概念 | 一句话含义 |
| :--- | :--- |
| **`V8`** | Chrome 与 Node.js 使用的高性能 JS 引擎 |
| **`DOM`** | 网页文档对象模型（操作标签与文字） |
| **`BOM`** | 浏览器对象模型（`window` / `location` / `history`） |
| **`ESM`** | 现代原生模块系统（`import / export`） |
| **`CommonJS`** | 早期 Node.js 模块语法（`require()`） |

- **开发工具**：前端/JS 推荐 **VS Code + Chrome DevTools**（无需安装 JDK），**不要用系统记事本写代码**。

##### 1.2 第一个 JS 交互页面

1. 新建 `hello-js.html`，复制下方代码保存后双击打开。
2. 或按 `F12` → `Console` 直接粘贴 `<script>` 里的语句运行。

> **运行方式**：含 `<script>` 交互（离线预览沙箱会禁用脚本），按上方步骤保存为 `hello-js.html` 双击打开即可点击变身。

```html
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <title>我的第一段 JS</title>
</head>
<body>
  <h1 id="title">点按钮之前：我是普通标题</h1>
  <button id="btn" type="button">点我变身</button>
  <script>
    // 1) 记录点击次数（需要重新赋值，用 let）
    let count = 0;
    // 2) 抓取页面元素（不会改指向，用 const）
    const title = document.querySelector("#title");
    // 3) 监听点击事件：改文字 + 换背景色
    document.querySelector("#btn").addEventListener("click", () => {
      count += 1;
      title.textContent = `你已经点了 ${count} 次`;
      document.body.style.background = count % 2 === 1 ? "#fef3c7" : "#dbeafe";
    });
  </script>
</body>
</html>
```

- **成功了长这样**：首次点击标题显示「你已经点了 1 次」且底色变暖黄；再次点击变浅蓝。

##### 1.3 变量声明：`const` 与 `let`

- **`const`（默认首选）**：不可重新赋值（注意对象**内部属性仍可改**，需冻结用 `Object.freeze()`）。
- **`let`**：仅在确需重新赋值时使用（如计数器 `count`）。
- **告别 `var`**：`var` 无块级作用域且存在变量提升，现代代码一律不用。

```js
const appName = "ZeroToJobHub"; // 不可重新赋值
let retryCount = 0;             // 允许重新赋值
retryCount += 1;

if (true) {
  let inner = "只在 if 块内生效";
  console.log(appName, retryCount, inner); // ZeroToJobHub 1 只在 if 块内生效
}
// console.log(inner); // 取消注释报 ReferenceError
```

##### 1.4 常见问题

- **JS 代码直接印在网页上**：忘记套在 `<script>...</script>` 标签内。
- **`TypeError: Assignment to constant variable`**：误给 `const` 重新赋值，改用 `let`。
- **`ReferenceError: Title is not defined`**：JS 区分大小写，`title` 与 `Title` 不同。

#### 2. 比较运算、数据类型、深浅拷贝与金额精度

##### 2.1 永远用 `===`，告别 `==`

- **`==`**：会触发危险的隐式类型转换（`"0" == 0`、`"" == false` 均为 `true`）。
- **`===`**：严格相等，类型与值都相同才为真。
- **`!==`**：严格不等，类型或值不同时为真。

```js
console.log("0" == 0);           // true（隐式强转，危险）
console.log("0" === 0);          // false（类型不同直接判假）
console.log(null === undefined); // false
console.log(NaN === NaN);        // false（NaN 不等于自身）
console.log(Number.isNaN(NaN));  // true（判断 NaN 的正确方式）
```

- **表单坑**：`<input>.value` 永远是字符串，比较数字前先显式转换：`Number(input.value) === 18`。

##### 2.2 原始类型、引用类型与深浅拷贝

- **原始类型（按值复制，互不影响）**：`string`、`number`、`boolean`、`null`、`undefined`、`symbol`、`bigint`。
- **引用类型**（对象、数组、函数）：直接赋值只复制**内存地址**，改一处两边一起变。

```js
const origin = { name: "套餐A", meta: { price: 99 } };
const shallow = { ...origin };         // 浅拷贝：嵌套对象仍共享引用
const deep = structuredClone(origin);  // 深拷贝：现代原生 API

shallow.meta.price = 199;
console.log("原对象被影响:", origin.meta.price); // 199
console.log("深拷贝独立:", deep.meta.price);     // 99
```

- **避坑**：勿用 `JSON.parse(JSON.stringify(obj))`（会丢 `undefined`、毁 `Date`、遇循环引用崩溃）。`structuredClone()` 不支持函数与 DOM 节点（仅用于纯数据）。

##### 2.3 浮点数精度与大整数 ID

IEEE 754 浮点下 `0.1 + 0.2 === 0.30000000000000004`。
安全整数上限约 16 位（`Number.MAX_SAFE_INTEGER`）。

- **金额一律存整数「分」运算**，展示时再除以 `100`；复杂汇率用 `decimal.js` / `big.js`。
- **超过 16 位的订单 / 雪花 ID 一律按字符串传输**（避免末尾变 `0`）。

```js
const priceCents = 1990; // 19.90 元
const feeCents = 10;     // 0.10 元
console.log(((priceCents + feeCents) / 100).toFixed(2)); // "20.00"

const orderId = "1829348129384712345"; // 字符串无损保留
```

#### 3. 函数、箭头函数、解构、可选链与空值合并

##### 3.1 箭头函数、默认参数与剩余参数

```js
// 默认参数 discount = 1 + 剩余参数 ...prices（自动打包成真数组）
const calcTotal = (discount = 1, ...prices) =>
  prices.reduce((sum, p) => sum + p, 0) * discount;

console.log(calcTotal(0.8, 100, 50, 50)); // 160
console.log(calcTotal(undefined, 30, 20)); // 50
```

- **返回对象字面量坑**：箭头函数写 `id => { id, ok: true }` 会被解析为函数体返回 `undefined`；必须加小括号：**`id => ({ id, ok: true })`**。

##### 3.2 解构赋值、可选链 `?.` 与空值合并 `??`

```js
const resp = { user: { name: "林同学", score: 0 } };
const { name, score } = resp.user;
const city = resp.user?.address?.city ?? "未填写"; // 中途遇 null/undefined 安全返回

console.log(name, city);   // 林同学 未填写
console.log(score || 60);  // 错误：60（把合法的 0 误判为假）
console.log(score ?? 60);  // 正确：0（?? 只拦 null 和 undefined）
```

- **解构防崩**：可能为空的对象先加兜底：`const { name = "游客" } = apiData ?? {};`。

#### 4. 数组高阶方法（`map / filter / reduce`）

##### 4.1 6 个常用不可变方法

| 方法 | 作用 | 返回值 |
| :--- | :--- | :--- |
| **`map`** | 逐项变形 | 等长新数组 |
| **`filter`** | 按条件筛选 | 子集新数组 |
| **`reduce`** | 汇总折叠为一个值 | 任意累积值 |
| **`find`** | 找第 1 个匹配项 | 元素或 `undefined` |
| **`some`** | 是否至少 1 项满足 | 布尔值 |
| **`every`** | 是否全部满足 | 布尔值 |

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

console.log("已支付(分):", paidTotal);                  // 5500
console.log("存在未支付:", orders.some((o) => !o.paid)); // true
```

##### 4.2 常见误区

- **`reduce` 漏传初始值**：空数组 `[]` 调用会直接抛 `TypeError`，务必传第 2 个参数（如 `0`）。
- **`sort()`**：排序，会**修改原数组**（ES2023+ 用不伤原数组的 **`toSorted()`**）。
- **`reverse()`**：反转，会**修改原数组**（ES2023+ 用不伤原数组的 **`toReversed()`**）。

#### 5. `Map / Set` 与对象遍历

##### 5.1 `Map`、`Set` 与 `Object.entries`

- **`Map`**：键可为任意类型（对象、数字均可），自带 `.size`，适合字典与缓存。
- **`Set`**：自动去重集合，原始类型数组去重写 **`[...new Set(arr)]`**。
- **遍历普通对象**：优先 `Object.entries(obj)` 配合解构，避免 `for...in` 扫出原型链属性。

```js
const uniqueTags = [...new Set(["js", "ts", "js", "node"])];
console.log(uniqueTags); // ['js', 'ts', 'node']

const rates = new Map([["CNY", 1], ["USD", 7.2]]);
rates.set("EUR", 7.8);
for (const [currency, rate] of rates) {
  console.log(`${currency}: ${rate}`);
}
```

##### 5.2 对象数组按 `id` 去重

`new Set(users)` 无法去重内容相同但引用不同的对象；按字段去重用 **`Map`**：

```js
const users = [{ id: 1, name: "A" }, { id: 1, name: "A" }, { id: 2, name: "B" }];
const uniqueUsers = [...new Map(users.map((u) => [u.id, u])).values()];
console.log(uniqueUsers); // [{ id: 1, name: "A" }, { id: 2, name: "B" }]
```

### 第 11 课 作用域、闭包、`this` 与原型链

#### 1. 词法作用域与闭包

##### 1.1 词法作用域与作用域链

- **词法（静态）作用域**：函数能访问哪些外部变量，在**写代码的位置**就已确定，与调用位置无关。
- **作用域链**：查找变量时从内向外逐级查找的链路。

```js
const site = "全局站点";
function outer() {
  const site = "外层模块";
  function inner() {
    console.log(site); // 找定义时的外层："外层模块"
  }
  return inner;
}
outer()(); // 输出：外层模块
```

- **常见误区**：内层变量与外层同名产生**变量遮蔽**；非严格模式漏写 `let / const` 会污染全局 `globalThis`。

##### 1.2 闭包与内存泄漏提醒

**闭包（Closure）**：内部函数离开外层函数后，仍保留对外层词法变量的引用（防抖、节流、私有状态与 Hooks 底层都依赖闭包）。

```js
function createCounter() {
  let count = 0; // 私有状态，外部无法直接修改
  return {
    inc: () => ++count,
    get: () => count,
  };
}
const counter = createCounter();
console.log(counter.inc(), counter.inc(), counter.get()); // 1 2 2
```

- **泄漏红线**：闭包引用的大 DOM 树或缓存数组在函数销毁前不会回收；挂载的事件监听与定时器在不需要时必须 `removeEventListener` / `clearInterval`。

#### 2. `this` 指向与原型链

##### 2.1 `this` 指向 4 条规则

1. **默认调用 `fn()`**：严格模式下为 `undefined`。
2. **方法调用 `obj.fn()`**：点号前面是谁，`this` 就是谁。
3. **显式绑定 `call / apply / bind`**：传入谁就是谁。
4. **`new Fn()`**：指向新创建的实例。

- **箭头函数特例**：**没有自己的 `this`**，直接继承诞生时外层作用域的 `this`。

```js
const player = {
  name: "疾风",
  greet() {
    setTimeout(() => console.log(`你好，${this.name}`), 10); // 继承 player
  },
};
player.greet(); // 你好，疾风
```

- **常见误区**：直接传 `btn.addEventListener("click", player.greet)` 会丢失 `player`，`this` 变成按钮元素；改写 `() => player.greet()` 或 `.bind(player)`。

##### 2.2 原型链与 `class` 本质

JS 是**原型委托模型**：先查实例自身，找不到再逐级向上查原型链至 `null`。
原型链路径：`Dog.prototype → Animal.prototype → Object.prototype → null`（**`class` 只是语法糖**）。

```js
class Animal {
  constructor(name) { this.name = name; }
  speak() { return `${this.name} 发出声音`; }
}
class Dog extends Animal {
  speak() { return `${this.name}: 汪汪`; }
}
const d = new Dog("旺财");
console.log(d.speak());                                // 旺财: 汪汪
console.log(Object.getPrototypeOf(d) === Dog.prototype); // true
```

- **严禁污染原生原型**：不要往 `Array.prototype` 等内置对象上挂自定义方法。

### 第 12 课 DOM、事件、浏览器 API 与模块化

#### 1. DOM 查询与安全操作

##### 1.1 静态集合与实时（live）集合

- `getElementById`：按 ID 直查。
- `querySelectorAll`：返回**静态 `NodeList`**（增删节点不会自动变化）。
- **`getElementsByClassName`** 与 **`children`**：返回**实时 `HTMLCollection`**，边遍历边删除会漏删元素。

```js
// 正确：先转为静态数组快照再删除
for (const el of Array.from(document.getElementsByClassName("row"))) {
  el.remove();
}
```

##### 1.2 安全渲染（`textContent` 防 XSS）与批量挂载

- **安全红线**：展示任何用户或接口不可信文本，**一律用 `textContent`**，严禁拼 `innerHTML` / `insertAdjacentHTML`（防 **XSS 跨站脚本攻击**）。
- **性能优化**：批量插入节点先装进 **`DocumentFragment`** 离屏容器，最后一次性 `append` 上树；上万节点应改用分页或虚拟滚动。

```js
function appendItems(listEl, rows) {
  const frag = document.createDocumentFragment();
  for (const text of rows) {
    const li = document.createElement("li");
    li.textContent = text; // 自动转义 HTML，杜绝 XSS
    frag.append(li);
  }
  listEl.append(frag);
}
```

#### 2. 事件传播与事件委托

##### 2.1 捕获、目标与冒泡

一次点击经历 3 个阶段：**捕获（`window → 父级`）→ 目标（`target`）→ 冒泡（`父级 → window`）**。

- **`stopPropagation()`**：阻止继续向后续节点传播。
- **`stopImmediatePropagation()`**：同时阻止当前节点剩余监听器。
- **`preventDefault()`**：**只取消浏览器默认行为**（如跳转或表单提交），不影响冒泡。

##### 2.2 事件委托与 `closest()`

只在共同父容器挂 **1 个监听**，统一接管所有子按钮事件。
配合 **`e.target.closest()`** 向上识别（防点中内部 `<span>` / `<svg>` 失效）：

```js
const list = document.getElementById("todo-list");
list?.addEventListener("click", (event) => {
  if (!(event.target instanceof Element)) return;
  const btn = event.target.closest("button[data-action='delete']");
  if (!btn || !list.contains(btn)) return;
  btn.closest("li[data-id]")?.remove();
});
```

- **不冒泡事件**：`focus / blur / mouseenter / mouseleave / scroll` 不冒泡，改用 `focusin / focusout` 或 `{ capture: true }`。

#### 3. BOM 与常用浏览器 API

##### 3.1 BOM 核心对象与单页路由

| BOM 对象 | 作用 | 高频 API |
| :--- | :--- | :--- |
| **`window`** | 窗口总管家 | `innerWidth`、`scrollTo()`、`matchMedia()`、`setTimeout()` |
| **`location`** | 地址栏读写 | `pathname`、`new URLSearchParams(location.search)` |
| **`history`** | 历史栈 | `back()`、`pushState()`、`replaceState()` |
| **`navigator`** | 设备与浏览器信息 | `language`、`onLine`、`clipboard` |

- **Hash 路由（`/#/orders/1`）**：无需服务端配置，适合静态离线托管。
- **History 路由（`/orders/1`）**：正式站点首选，服务端须配置 SPA Fallback 回退至 `index.html`。

```js
function navigate(path) {
  history.pushState({ path }, "", path); // pushState 不触发 popstate，需主动渲染
  renderRoute(path);
}
window.addEventListener("popstate", () => renderRoute(location.pathname));
```

##### 3.2 三类观察者、剪贴板与原生控件

- **`IntersectionObserver`**：图片懒加载、曝光埋点。
- **`ResizeObserver`**：容器尺寸变化监听（Canvas/图表自适应）。
- **`MutationObserver`**：监听 DOM 结构与属性变更。
- **清理铁律**：组件卸载时务必调用 **`observer.disconnect()`**；`URL.createObjectURL(file)` 用完调用 **`URL.revokeObjectURL(url)`**。

```js
// Clipboard API 需 HTTPS/localhost + 用户手势，务必捕获权限拒绝
async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    return false;
  }
}
```

- **`<details>` 与 `<summary>`**：原生折叠面板，展开状态变化触发 `toggle`。
- **`<dialog>`**：原生弹窗，`showModal()` 自动居中并支持按 `Esc` 关闭。
- **`<progress>`**：表示任务完成进度。
- **`<meter>`**：表示已知范围内的度量值。

#### 4. 浏览器存储与 ES Modules

##### 4.1 浏览器存储全景对比

| 存储方案 | 典型容量 | 同步/异步 | 随请求发送 | 安全边界 |
| :--- | :--- | :--- | :--- | :--- |
| **Cookie** | ~4 KB | 同步 | 是 | 敏感登录态须设 **`HttpOnly + Secure + SameSite=Lax`** |
| **`localStorage`** | ~5 MB | 同步 | 否 | **同源 XSS 全可读，禁存密码与长期令牌** |
| **`sessionStorage`** | ~5 MB | 同步 | 否 | 仅当前标签页有效，XSS 同样可读 |
| **IndexedDB** | 大 | 异步事务 | 否 | 结构化离线缓存与大表 |
| **Cache Storage** | 大 | 异步 | 否 | Service Worker 缓存请求响应 |
| **OPFS** | 大 | 异步 | 否 | 大型离线文件 / SQLite-Wasm |

- **`localStorage` 只存字符串**：存取对象与布尔值务必走 `JSON.stringify / JSON.parse` 并包 `try / catch`（兼容无痕模式）。

```js
function saveTheme(theme) {
  try { localStorage.setItem("app_theme", JSON.stringify(theme)); } catch {}
}
function loadTheme() {
  try { return JSON.parse(localStorage.getItem("app_theme") || '"light"'); } catch { return "light"; }
}
```

##### 4.2 ES Modules（`import / export`）

给每个 `.js` 文件独立作用域，告别全局 `window` 命名冲突：

```js
// math.js — 推荐命名导出，便于 Tree-shaking
export const TAX_RATE = 0.06;
export function addTax(cents) {
  return Math.round(cents * (1 + TAX_RATE));
}

// main.js — 浏览器原生 ESM 需带 .js 后缀
import { addTax } from "./math.js";
console.log(addTax(1000)); // 1060
```

- **常见误区**：双击 `file://` 打开 `type="module"` 会被跨域拦截，开发期请用本地静态服务器（如 Vite 或 `npx serve`）。

### 第 13 课 异步编程、事件循环与网络请求

#### 1. 单线程与事件循环（Event Loop）

##### 1.1 单线程为何能并发发请求

- **JS 主线程**：只负责按顺序执行代码。
- **异步任务**：网络、定时器与 IO 交给浏览器 / Node 底层处理，完成后排队等主线程空闲执行。

- **阻塞警告**：主线程内写死循环或同步大计算会让点击、滚动与动画全部卡死，重 CPU 计算应移入 **Web Worker**（见第 14 课）。

##### 1.2 调用栈、微任务与宏任务

- **微任务（Microtask，高优）**：`Promise.then / catch / finally`、`queueMicrotask`、`await` 后半段。
- **宏任务（Macrotask）**：`setTimeout`、`setInterval`、点击/IO 回调。

```text
1. 执行一个宏任务（Script / setTimeout / 点击回调）
2. 一口气清空全部微任务（含微任务期间新产生的微任务）
3. 到渲染帧时：rAF → Style → Layout → Paint → Composite
4. 取下一个宏任务，循环往复
```

```js
console.log("1 同步");
setTimeout(() => console.log("4 宏任务 setTimeout"), 0);
Promise.resolve()
  .then(() => console.log("2 微任务 1"))
  .then(() => console.log("3 微任务 2"));
// 输出顺序：1 → 2 → 3 → 4
```

- **常见误区**：`setTimeout(fn, 0)` 不是立刻执行，须等同步代码和**全部微任务**清空；微任务里无限递归会永久卡死渲染。

<!-- WIDGET:browser_loop_lab -->

#### 2. `Promise`、`async / await` 与微任务调度

##### 2.1 `Promise` 状态与并发组合

`Promise` 有三种不可逆状态：`pending`（等待）、`fulfilled`（成功）、`rejected`（失败）。

- **`Promise.all`**：并发执行，**全部成功才返回**，任一失败整体 reject。
- **`Promise.allSettled`**：等全部结束返回各自状态，适合推荐位等非核心模块。

```js
const wait = (ms, val) => new Promise((r) => setTimeout(() => r(val), ms));
const [profile, stats] = await Promise.all([
  wait(100, { user: "小明" }),
  wait(100, { unread: 5 }),
]);
console.log(profile.user, stats.unread); // 并发耗时约 100ms
```

##### 2.2 `async / await` 与错误处理

- **`async`**：标记的函数必然返回 `Promise`。
- **`await`**：只暂停当前函数并让出主线程，用 `try / catch / finally` 统一兜底。

```js
async function fetchUserName(ok) {
  try {
    const data = await (ok ? Promise.resolve({ name: "陈工" }) : Promise.reject(new Error("超时")));
    return data.name;
  } catch (err) {
    console.warn("降级:", err.message);
    return "匿名访客";
  }
}
```

- **`forEach` 坑**：`list.forEach(async x => await save(x))` **不会等待**。串行用 `for (const x of list) await save(x)`；并发用 `await Promise.all(list.map(save))`。

##### 2.3 调度 API 边界

- **`queueMicrotask`**：仍在渲染前执行，禁止递归塞重任务。
- **`requestAnimationFrame`（`rAF`）**：对齐屏幕刷新率（60Hz ≈ 16.7ms），切后台自动降频，动画位移须乘真实时间差 `dt`。
- **`requestIdleCallback`**：仅用于可丢弃的日志/预计算任务，须带 `{ timeout }`。

#### 3. `fetch`、超时取消与防抖节流

##### 3.1 `fetch` 必判 `res.ok` 与超时取消

- **核心坑**：HTTP **`404 / 500` 不会进入 `catch`**，必须显式判断 `if (!res.ok) throw ...`；`res.json()` 也要 `await`。
- **防竞态与超时**：新请求发起时用 **`AbortController.abort()`** 取消旧请求，并在 `finally` 清理定时器。

```js
let activeController = null;

async function searchWithAbort(keyword, timeoutMs = 5000) {
  activeController?.abort();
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
    clearTimeout(timer);
  }
}
```

- **Node.js 基线**：新项目选择受支持的偶数 LTS 线（Node 22/24/26，具体支持窗口以 nodejs.org 为准），避免继续使用已 EOL 的 Node 16/18。

##### 3.2 防抖（Debounce）、节流（Throttle）与 `passive`

- **防抖**：停止触发后等 `wait` 毫秒再执行最后一次（适合搜索框输入、窗口 resize）。
- **节流**：每 `interval` 毫秒内最多执行一次（适合滚动监听、防连点）。

```js
function debounce(fn, wait = 250) {
  let timer = null;
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), wait);
  };
}

function throttle(fn, interval = 300) {
  let last = 0;
  return (...args) => {
    const now = Date.now();
    if (now - last >= interval) { last = now; fn(...args); }
  };
}

// 滚动监听合并到 rAF 并显式声明 passive: true，避免阻塞滚动合成
let ticking = false;
window.addEventListener("scroll", () => {
  if (ticking) return;
  ticking = true;
  requestAnimationFrame(() => { ticking = false; });
}, { passive: true });
```

#### 4. 流式响应（SSE）与跨域（CORS）

##### 4.1 `ReadableStream` 分块解码

TCP 分块不对齐消息边界，JSON 或多字节中文可能被劈成两半。
务必用 **`TextDecoder({ stream: true })`** 按 `\n` 拼接缓冲：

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
    buffer = lines.pop() ?? ""; // 留存末尾不完整半行
    for (const line of lines) {
      if (line.trim()) onMessage(JSON.parse(line));
    }
  }
  buffer += decoder.decode();
  if (buffer.trim()) onMessage(JSON.parse(buffer));
}
```

##### 4.2 CORS 与预检请求 `OPTIONS`

同源要求**协议 + 主机名 + 端口**完全一致。CORS 是服务端授权浏览器放宽读取的响应头机制，**不是认证手段**。

| 场景 | 必须返回的服务端响应头 | 错误后果 |
| :--- | :--- | :--- |
| **公开匿名接口** | `Access-Control-Allow-Origin: *` | 正常 |
| **携带 Cookie / 凭据** | 精确域名 + `Access-Control-Allow-Credentials: true` | 返回 `*` 直接被拦截 |
| **非简单请求（JSON / 自定义头）** | `OPTIONS` 预检返回 `Allow-Methods`、`Allow-Headers`、`204` | 报 `CORS error` |

- **排错**：CORS 报错只能在服务端配置（或开发期 Vite proxy 代理）修复，前端加 `mode: "no-cors"` 只会拿到不可读响应。

### 第 14 课 浏览器渲染、动画与 Worker

#### 1. 浏览器渲染管线与回流重绘

##### 1.1 从输入 URL 到像素上屏

- **关键指标**：**`TTFB`**（首字节）→ **`FCP`**（首次内容绘制）→ **`LCP`**（最大首屏内容）→ **`INP`**（交互响应延迟）。
- **多进程架构**：Browser 主进程、Network 服务、GPU 进程与站点隔离的 Renderer 进程；JS、样式、布局与绘制大多抢占**同一条渲染主线程**。
- **脚本加载**：常规业务 `<script>` 一律加 **`defer`** 或 **`type="module"`**，避免阻塞 HTML 解析；`async` 下载完即执行，不保顺序。

##### 1.2 渲染管线 5 步与性能代价

```text
Parse（DOM + CSSOM）→ Style（Computed Style）→ Layout（回流）→ Paint（重绘）→ Composite（GPU 合成）
```

| 修改属性类别 | 典型属性 | 重算阶段 | 代价 |
| :--- | :--- | :--- | :--- |
| **几何属性** | `width / height / top / left / margin / font-size` | Layout → Paint → Composite | **高** |
| **视觉属性** | `color / background / box-shadow / border-color` | Paint → Composite | **中** |
| **合成属性** | **`transform / opacity`** | **仅 Composite** | **极低** |

- **选择器匹配**：浏览器**从右向左**匹配 CSS 选择器，尽量使用扁平语义类名（如 `.card-link-label`）。

##### 1.3 避免布局抖动（Layout Thrashing）

```js
// 错误：读写交错，迫使浏览器同步重排 N 次
for (const el of boxes) {
  el.style.width = `${el.offsetWidth + 10}px`;
}

// 正确：读阶段与写阶段分离
const widths = boxes.map((el) => el.offsetWidth);
boxes.forEach((el, i) => {
  el.style.width = `${widths[i] + 10}px`;
});
```

- **DevTools 排错**：
  - `F12 → Console` 检测右侧溢出：遍历 `getBoundingClientRect().right > document.documentElement.clientWidth + 1` 并加红框 `outline`。
  - `Elements → Computed` 核对四色盒模型；点 `flex / grid` 徽章查看轨道。
  - `Rendering → Paint flashing` 抓取多余重绘区域。

#### 2. Canvas 2D 与高清动画循环

##### 2.1 路径、状态栈与 HiDPI 适配

Canvas 2D 是**即时模式位图**（不保留 DOM，交互须自管命中检测与无障碍替代）。
- 新路径必调 **`beginPath()`**。
- 变换用 **`save()` / `restore()`** 保护。
- 缓冲宽高须乘 **`devicePixelRatio`**（防高清屏发糊）。

```js
function fitCanvasHiDPI(canvas, ctx) {
  const rect = canvas.getBoundingClientRect();
  const dpr = window.devicePixelRatio || 1;
  canvas.width = Math.max(1, Math.round(rect.width * dpr));
  canvas.height = Math.max(1, Math.round(rect.height * dpr));
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0); // 用 setTransform 绝对重置，勿用 scale 累乘
  return { width: rect.width, height: rect.height, dpr };
}
```

##### 2.2 帧率无关的 `dt` 动画循环与 WAAPI

```js
let lastTime = 0;
let x = 0;
const SPEED = 180; // px / 秒

function tick(now) {
  if (!lastTime) lastTime = now;
  const dt = Math.min((now - lastTime) / 1000, 0.05); // 钳制 50ms，防切后台瞬移
  lastTime = now;
  x += SPEED * dt;
  requestAnimationFrame(tick);
}
requestAnimationFrame(tick);
```

- **零 GC 意识**：高频动画循环内复用预分配对象与 `Float32Array`，避免每帧 `new` 大数组。
- **Web Animations API**：尊重 `prefers-reduced-motion: reduce`；`anim.finished.catch(() => {})` 防取消时报错。
- **合成克制**：只对少数正在动画的元素临时加 `will-change: transform`，勿全站常驻。

#### 3. Web Worker 与 `OffscreenCanvas`

##### 3.1 Worker 消息协议与零拷贝转移

Worker 在独立线程运行，无 DOM / `window`，适合重型 JSON 解析、图像滤波与导出：

```js
const worker = new Worker(new URL("./calc.worker.js", import.meta.url), { type: "module" });
const buf = new Float32Array(1_000_000).buffer;
// 第 2 参数转移所有权（零拷贝），转移后主线程 buf.byteLength 变为 0
worker.postMessage({ id: "job-1", buffer: buf }, [buf]);
worker.onmessage = (e) => console.log("结果:", e.data);
// 页面卸载时必调：worker.terminate();
```

##### 3.2 `OffscreenCanvas` 离屏图像处理

```js
// worker.js：解码 → drawImage 裁剪 → convertToBlob 压缩
const off = new OffscreenCanvas(256, 256);
const blob = await off.convertToBlob({ type: "image/webp", quality: 0.8 });
self.postMessage({ blob });
```

- **释放资源**：消费完 `ImageBitmap` 调用 **`bitmap.close()`**，消费完 ObjectURL 调用 **`URL.revokeObjectURL(url)`**。

### 第 15 课 诊断、安全、面试与综合实战

#### 1. 性能诊断、内存泄漏与前端安全

##### 1.1 Performance 火焰图与三次快照排查泄漏

- **Performance 基准**：固定 `4× CPU slowdown`，用 `performance.mark / measure` 定位长任务（>50ms）。
- **Memory 三次快照法**：基准拍 S1 → 反复开关组件 5 次拍 S2 → 对比筛查 **`Detached`**（游离 DOM）与 `Retainers` 引用链。

```text
组件卸载清理清单：
[ ] setInterval / setTimeout         → clearInterval / clearTimeout
[ ] addEventListener                 → removeEventListener 或 AbortController({ signal })
[ ] Resize/Intersection/MutationObs  → observer.disconnect()
[ ] fetch / EventSource              → abort() / close()
[ ] ObjectURL / ImageBitmap / Worker → revokeObjectURL() / close() / terminate()
```

##### 1.2 Shadow DOM 与 CSP / `iframe sandbox`

- **Shadow DOM 不是安全沙箱**：只隔离样式与选择器；向 `shadowRoot.innerHTML` 拼不可信输入仍会触发 **XSS**。
- **CSP 响应头**：限制脚本与资源来源，尽量避免 `'unsafe-inline'`：

```text
Content-Security-Policy: default-src 'self'; script-src 'self' 'nonce-<random>'; style-src 'self'; object-src 'none'; frame-ancestors 'none'
```

- **`postMessage` 校验**：同时检查 `event.origin`、`event.source` 与数据结构，禁向 `"*"` 发送敏感数据；`iframe sandbox` 不要同时开 `allow-scripts allow-same-origin`。

```js
const TRUSTED_ORIGIN = "https://widget.example.com";
window.addEventListener("message", (e) => {
  if (e.origin !== TRUSTED_ORIGIN) return;
  if (e.source !== widgetFrame.contentWindow) return;
  if (typeof e.data !== "object" || e.data === null || e.data.type !== "READY") return;
  handleWidgetReady();
});
```

#### 2. 框架衔接与高频面试题

##### 2.1 与 Vue / React / H5 框架的衔接

React / Vue 底层都落回**微任务批处理、DOM 补丁、事件委托与合成渲染**。
虚拟 DOM 不消除真实回流；卸载钩子（`useEffect` 清理 / `onUnmounted`）须执行本课第 1 节清理清单。

##### 2.2 5 道高频面试题

1. **`===` vs `==`**：严格比较类型与值，杜绝 `"" == 0` 隐式强转。
2. **闭包**：内层函数保留外层词法环境引用，用于私有状态、防抖节流；长生命周期注意防泄漏。
3. **Event Loop**：同步 → 清空全部微任务 → 渲染 / 下一个宏任务。
4. **`Promise.all` vs `allSettled`**：前者一败全败，后者等全部结束返回各自状态。
5. **`this` 指向**：普通函数看调用点，箭头函数继承外层词法 `this`。

```js
// 白板常考：async 函数在第一个 await 之前仍是同步执行
async function test() {
  console.log("1");
  await Promise.resolve();
  console.log("3");
}
test();
console.log("2");
// 输出顺序：1 → 2 → 3
```

#### 3. 综合实战：异步防抖搜索器

##### 3.1 零框架最小实现

本案例串联 5 项核心能力：
- **防抖** + **`AbortController`** + **`res.ok`** + **`textContent` 防 XSS** + **`DocumentFragment`**。

```js
// 挂载到含 <input id="kw">、<p id="status">、<ul id="results"> 的页面即可运行
let controller = null;
let timer = null;

async function doSearch(keyword, statusEl, listEl) {
  controller?.abort(); // 取消上一次未完成请求
  controller = new AbortController();
  statusEl.textContent = "搜索中...";
  try {
    const url = `https://api.github.com/search/repositories?q=${encodeURIComponent(keyword)}&per_page=5`;
    const res = await fetch(url, { signal: controller.signal });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const { items = [] } = await res.json();
    listEl.replaceChildren();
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
    if (err.name === "AbortError") return; // 静默忽略主动取消
    statusEl.textContent = `加载失败：${err.message}`;
  }
}

document.querySelector("#kw")?.addEventListener("input", (e) => {
  const kw = e.target.value.trim();
  clearTimeout(timer);
  if (!kw) return;
  timer = setTimeout(() => {
    doSearch(kw, document.querySelector("#status"), document.querySelector("#results"));
  }, 300);
});
```

- **常见错误**：漏写 `if (err.name === "AbortError") return;` 会让用户正常快速打字时满屏报错。

##### 3.2 工程目录与最新请求守卫

```text
search-console/
├── src/features/search/{ui,state,api,types}/
├── src/shared/{dom,http,storage}/
├── public/index.html
└── .github/workflows/web.yml
```

```js
// 代次守卫：即使底层忽略取消信号，迟到的旧响应也无法覆盖新结果
export function createLatestRunner({ fetcher, timeoutMs = 6000 }) {
  let generation = 0;
  let active = null;
  return async function run(query, onSuccess, onError) {
    active?.abort();
    active = new AbortController();
    generation += 1;
    const mine = generation;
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
```

##### 3.3 验收检查项

- **防竞态**：快速输入 5 个词后只有最后一个结果上屏，取消旧请求不弹错误提示。
- **防 XSS**：输入 `<img onerror=alert(1)>` 仅作纯文本展示，零脚本执行。
- **可访问与释放**：加载/空/错/成功四态互斥，状态区配 `aria-live`，卸载时清理监听与定时器。
