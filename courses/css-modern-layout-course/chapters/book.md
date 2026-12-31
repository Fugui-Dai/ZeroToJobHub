# CSS 现代布局零基础到 Flex / Grid 响应式与动效精通（24 课 + 2 附录）

> **一分钟学习坐标**
> - **现行基线**：以当前浏览器稳定版支持的 CSS 为基线：全局 box-sizing: border-box，一维用 Flexbox、二维用 Grid，组件自适应优先 @container，标题与小间距可用 clamp()。float 只保留文字环绕等历史/特殊用途，新页面布局不用它；雪碧图仅作历史方案了解，图标优先内联 SVG 或 SVG Sprite。
> - **主线范围**：层叠与计算样式管线 → content-box 盒模型 → border-box 盒模型
> - **完成证据**：同一组件随父容器改变，字号不超过边界，无横向滚动，SVG 图标清晰且可换色。
> - **边界提醒**：样式来源须自有或获授权，字体、图标和图片遵守许可证；不要让焦点样式消失，不要把关键说明只放在颜色或动画中。动画避免闪烁、突然位移与无限高耗合成层，并支持 prefers-reduced-motion 降级。

> **权威官方文档**：[MDN CSS 官方中文手册](https://developer.mozilla.org/zh-CN/docs/Web/CSS) · [web.dev Learn CSS](https://web.dev/learn/css) · [Can I Use 浏览器兼容性查询](https://caniuse.com/)
>
> **为什么把 CSS 布局单独拆成 24 课？** 过去把 HTML + CSS + JS 塞在同一本入门书里，新手写网页时 **80% 的崩溃都花在“元素怎么死活不居中、手机端怎么爆屏错位、样式为什么覆盖不掉”**！本课彻底告别过时的 `float` 清除浮动黑魔法，用现代 **Flexbox + CSS Grid + CSS 变量 + 响应式** 一气呵成打通前端视觉内功！所有示例均无需任何框架与外链，保存为 `.html` 文件双击即可离线查看效果。

## 阶段一：零基础重塑认知——盒模型与层叠真相（第 1–5 课）

### 第 1 课 `【零基础必修】` 一切皆盒子：彻底搞懂 `box-sizing: border-box`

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

```html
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

### 第 2 课 `【零基础必修】` 行内 vs 块级 vs 行内块：为什么 `<span>` 设宽高没反应？

#### ① 痛点 / 画面感

给 `<a>` 链接或 `<span>` 标签写了 `width: 120px; height: 40px; margin-top: 20px;`，刷新页面却纹丝不动？不是浏览器坏了，是它们的「交通规则（`display`）」不一样：

- **`block`** 像**大卡车**：独占一整行车道，宽高和上下间距都管用。
- **`inline`** 像**排队过桥的行人**：顺着文字挨着走，你强行塞给他「占地 2 米宽」的牌子他根本不听。
- **`inline-block` / `inline-flex`** 像**可停靠的小板凳**：既能并排坐，又能自定义长宽。

#### ② 最小可跑步骤（1-2-3）

1. 新建 `display-demo.html`，完整复制下方代码保存。
2. 双击用浏览器打开，对比红框 `<span>`、蓝底标签和深色 `● 在线` 胶囊。
3. 打开 `F12` 鼠标悬停在红框上，确认它的宽度根本没变成 `140px`。

```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>display 三态对比</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 24px; font-family: system-ui, sans-serif; line-height: 1.6; }

  /* ✗ 反例：inline 元素设宽高和上下 margin 完全不生效 */
  .inline-bad {
    width: 140px;
    height: 44px;
    margin-top: 24px;      /* 无效！ */
    background: #fee2e2;
    border: 1px solid #ef4444;
  }

  /* ✓ 正例 1：改用 inline-block，既并排又能定尺寸 */
  .chip-block {
    display: inline-block;
    width: 120px;
    padding: 6px 10px;
    margin: 8px 6px 8px 0;
    text-align: center;
    background: #dbeafe;
    border-radius: 6px;
  }

  /* ✓ 正例 2：现代最推荐 inline-flex，图标与文字天然垂直居中 */
  .badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 4px 12px;
    border-radius: 999px;
    background: #0f172a;
    color: #fff;
    font-size: 13px;
  }
</style>
</head>
<body>
  <p>这是一段文字，里面混着 <span class="inline-bad">无效宽高 span</span> 看看高度变化了吗？</p>
  <div>
    <span class="chip-block">标签 A</span>
    <span class="chip-block">标签 B</span>
    <span class="badge">● 在线</span>
  </div>
</body>
</html>
```

#### ③ 预期效果 / 输出

- **第一行红框**：紧贴「无效宽高 span」几个字的大小，既没有变宽成 `140px`，也没有撑高到 `44px`，上下间距也没推开任何文字。
- **第二行**：两个蓝底圆角「标签 A」「标签 B」乖乖并排且宽度一致（`120px`）；旁边黑色胶囊「● 在线」圆点与文字稳稳垂直居中。

#### ④ 新手报错现场（两个高频坑）

- **坑 1：给 `<span>` 或 `<a>` 设宽高没反应** — 先看它默认是不是 `inline`，改用 `display: inline-block` 或更推荐的 `display: inline-flex`。
- **坑 2：两个 `inline-block` 中间莫名有 `4px` 缝隙，或 `<img>` 底部多出一条白边** — HTML 换行被当成空格；图片默认按文字基线对齐。统一重置 `img { display: block; max-width: 100%; }`，并排按钮改用父级 `display: flex; gap: 8px;`。

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 工程规范（选读）</summary>

| `display` 类型 | 代表标签 | 能否并排 | `width / height` | 上下 `margin` | 典型场景 |
| --- | --- | --- | --- | --- | --- |
| `block` | `div / p / h1 / section / ul` | 否（独占一行） | 生效 | 生效 | 页面区块、文章段落、卡片容器 |
| `inline` | `span / a / strong / em / code` | 是（随文本换行） | **无效** | **无效**（左右有效） | 文内高亮词、行内超链接 |
| `inline-block` | `img / input / button`（近似） | 是 | 生效 | 生效 | 旧式徽章、图文混排小按钮 |
| `inline-flex` | 自定义容器 | 是 | 生效 | 生效 | **现代首选**：带图标的徽章、胶囊按钮 |

**小练习与答案**：为什么 `<span>` 加 `padding-top: 20px` 能看到背景变高，却不推开上一行文字？因为行内元素的垂直 `padding` 和 `border` 只会「画」出来，不参与行高（line-box）布局计算，所以会盖住上下行文字；需撑开空间请改用 `inline-block` 或 `inline-flex`。

</details>

### 第 3 课 `【零基础必修】` 选择器权重（Specificity）与 `!important` 戒断指南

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

### 第 4 课 `【零基础必修】` 颜色、字体排印与相对单位（`px / rem / em / % / dvh`）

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

### 第 5 课 `【零基础必修】` 定位五态（`static / relative / absolute / fixed / sticky`）与 `z-index` 层叠上下文

> **大白话类比**：网页里的元素默认像书页上的段落（`static`）。`relative` 是**原地留坑、微调姿势**；`absolute` 是**撕下来贴在最近的定位父卡片角上**；`fixed` 是**钉在屏幕玻璃上的悬浮按钮**；`sticky` 是**滚到顶就自动磁吸住的便签条**。

| `position` 值 | 是否脱离文档流 | 定位参考系 | 典型实战场景 |
| --- | --- | --- | --- |
| `static` | 否 | 正常排版 | 所有元素默认值（`top/left/z-index` 无效） |
| `relative` | 否（占位保留） | 自身原位置 | 当 `absolute` 子元素的定位锚点 |
| `absolute` | 是（不占位） | **最近非 `static` 祖先** | 卡片右上角角标、下拉菜单、关闭按钮 |
| `fixed` | 是 | 浏览器视口（除非祖先有 `transform/filter`） | 底部 Tab 栏、回到顶部按钮、全屏遮罩 |
| `sticky` | 否 | 最近滚动容器 | 吸顶导航栏、长表格冻结表头、字母索引 |

#### 可直接运行的角标 + 吸顶 + 安全区代码

```html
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

## 阶段二：Flexbox 一维弹性布局精通（第 6–10 课）

### 第 6 课 `【核心必学】` Flexbox 核心心法：先分清“主轴”与“交叉轴”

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

```html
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

### 第 7 课 `【核心必学】` `gap` 间距与 `flex-wrap` 自动换行

早期写标签栏或商品列表时，通常要写 `.tag { margin-right: 8px; margin-bottom: 8px; }` 再补 `.tag:last-child { margin-right: 0; }`，一旦换行最右边依然歪掉。

现代 Flexbox 原生支持 **`gap`**（可写 `gap: 12px` 或 `gap: 16px 8px` 分别控制行距与列距），**只在元素之间留空，首尾干干净净**。

```html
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

### 第 8 课 `【核心必学】` 彻底搞懂 `flex: 1` 与 `min-width: 0` 防文字撑爆神坑。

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

```html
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

### 第 9 课 `【核心必学】` 导航栏、底部操作栏与 `margin-left: auto` 推右神技

> **大白话类比**：在 Flex 容器里，`margin: auto` 像一块**贪吃海绵**，会把那个方向上所有剩余的空白一口气吸干，从而把元素精准顶到另一端。

以前做顶栏「左侧 Logo + 中间 3 个菜单 + 右侧登录/主题按钮」，初学者常常多包好几层 `<div>` 再用 `justify-content: space-between`。

无需多层嵌套！直接给「想开始靠右的那个元素」加一句 **`margin-left: auto;`**（逻辑属性写法 **`margin-inline-start: auto;`**），代码瞬间少一半嵌套。

```html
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

### 第 10 课 `【核心必学】` 互动演练——Flexbox & CSS Grid 实时排布演练台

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

## 阶段三：CSS Grid 二维网格大师（第 11–15 课）

### 第 11 课 `【核心必学】` 什么时候用 Flex，什么时候用 Grid？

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

### 第 12 课 `【核心必学】` 1 行代码实现零媒体查询响应式卡片墙。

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

```html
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

### 第 13 课 `【核心必学】` 跨行跨列（`grid-column: span 2`）与 Bento 便当盒布局

> **大白话类比**：苹果发布会和高级 SaaS 官网最爱的 **Bento（便当盒）布局**，就是把规则网格中的部分单元格**合并单元格**——重点数据卡横跨两列（`span 2`），竖向时间轴纵跨两行（`grid-row: span 2`），主次一眼分明。

CSS Grid 提供两种画图方式：
1. **`grid-template-areas`**：像画 ASCII 字符地图一样直观，特别适合整页宏观骨架；
2. **`grid-column: span 2` / `grid-row: span 2`**：适合卡片数量不固定、需要突出第 1 张重点卡的 Bento 网格。

#### 可直接运行的 Bento 便当盒实战

```html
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

### 第 14 课 `【进阶精通】` 居中终极简写 `place-items: center` 与 `subgrid` 对齐神技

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

```html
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

### 第 15 课 `【核心必学】` 图片与视频防变形：`aspect-ratio` + `object-fit: cover`

> **大白话类比**：把一张竖拍自拍硬塞进横屏相框，直接拉伸会变“大饼脸”。`aspect-ratio` 负责**先锁死相框比例（如 16:9）**，`object-fit: cover` 负责**像摄影师一样等比放大并居中裁掉多余边缘**，主角永远不畸变。

再也不用记忆古老的 `padding-top: 56.25%` 占位黑魔法了，现代 CSS 一行搞定封面图、视频播放器、正方形头像，并且能从根源杜绝页面加载时的**内容跳动（CLS，Cumulative Layout Shift）**。

| `object-fit` 值 | 表现效果 | 适用场景 |
| --- | --- | --- |
| `cover`（最常用） | 填满容器，保持比例，超出部分裁切 | 封面图、头像、Banner 海报 |
| `contain` | 完整显示整张图，不裁切（可能留白边） | 电商商品白底图、Logo、图表截图 |
| `fill`（默认） | 强行拉伸填满，会变形。 | 几乎从不使用 |

#### 可直接运行的封面图与头像防变形代码

```html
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

## 阶段四：响应式、主题系统与 60fps 动效深入（第 16–24 课）

### 第 16 课 `【核心必学】` 移动优先响应式设计与常用断点规范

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

### 第 17 课 `【核心必学】` CSS 自定义属性（变量）与一键日夜双主题架构

> **大白话类比**：给按钮写死 `#2563eb` 就像在每面墙上直接刷油漆，想改色得重新刮墙。改用**语义化 CSS 变量**（`--bg`, `--surface`, `--text`, `--accent`）就像给全屋装了**总配电箱与开关**——切换 `data-theme="dark"` 时，只改 `:root` 里那几个变量值，全站几百个组件瞬间换肤。

```html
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

### 第 18 课 `【进阶精通】` 流体排版 `clamp()` 与容器查询 `@container`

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

```html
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

### 第 19 课 `【进阶精通】` 逻辑属性（`margin-inline` / `padding-block`）与现代选择器 `:is() / :where() / :has()`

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

### 第 20 课 `【进阶精通】` 丝滑 60fps 动效黄金法则：只动画 `transform` 和 `opacity`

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

### 第 21 课 `【进阶精通】` 玻璃拟态、柔和阴影与滚动条美化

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

### 第 22 课 `【进阶精通】` 浏览器渲染管线：Parse → Style → Layout → Paint → Composite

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

### 第 23 课 `【进阶精通】` CSS 工程化选型：原生态 CSS 变量 vs CSS Modules vs Tailwind CSS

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

### 第 24 课 `【进阶精通】` 纯手写一个响应式“个人作品集 + 日夜主题”页面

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

## 附录
### 附录：速查表与自查清单（合并）

#### 附录 A 现代 CSS 布局 12 句保命速查代码
- 全局盒模型：`*, *::before, *::after { box-sizing: border-box; }`
- 完美居中：`display: grid; place-items: center;`
- 响应式卡片墙：`grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 16px;`
- 防 Flex 文本撑爆：`min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;`
- 吸顶不失效：父级用 `overflow-x: clip;` 替代 `overflow-x: hidden;`

#### 附录 B 浏览器 DevTools 排 CSS 错 3 步法
1. 右键「检查」看右侧 **Computed（计算样式）** 面板，确认实际生效的宽高与内外边距；
2. 点击元素的 `flex` / `grid` 蓝色小徽章，直接在页面上点亮网格辅助线；
3. 若页面出现莫名横向滚动条，在控制台临时加 `* { outline: 1px solid red; }` 一秒揪出撑出屏幕的罪魁祸首。

### 附录 C：可运行阶梯实验与验收指南（含失败路径）

#### C1 诚实证据边界声明

- 下面是一个**纯离线单文件 `layout_lab.html`**（无 CDN、无任何外链、无 JS 依赖）：复制到桌面双击就能用 Chrome/Edge 打开看效果。**零基础友好**，每行关键 CSS 都有中文注释。
- 本附录**未打开浏览器实测**（遵循交付约定）；给你的是「按 DevTools 30 秒验证步骤自己看」的静态实验页。真机 Safari/微信 WebView 的 `dvh`、容器查询支持与行为可能有差异——**以一线的 Can I Use / 官方文档为准**。这不是“精通 CSS”的证书，只是一个可动手的阶梯实验。

#### C2 阶梯实验（3 个递进：Flex min-width:0 → Grid 自适应 → 100dvh/容器查询/无障碍）

**把下面整段保存为 `layout_lab.html`，双击 Chrome/Edge 打开。**

```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CSS 现代布局三件套实验</title>
<style>
  /* ① 重置：* 所有盒子 width 都含 padding/border，打开后尺寸不再越算越大 */
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 0; padding: 16px; font-family: system-ui, sans-serif; }

  /* ① Flex：主轴（row 从左到右）/交叉轴（align-items 上下居中） */
  .flex-demo { display: flex; align-items: center; gap: 12px;
               border: 1px dashed #888; padding: 8px; }
  .flex-label { flex: 0 0 90px; background: #dbeafe; }   /* 不放大不缩小，固定 90px */
  .flex-text  { flex: 1 1 auto; min-width: 0;            /* ★ 关键：允许 flex 子项缩到最小内容以下 */
                overflow-wrap: anywhere; }
  .flex-text-bad { flex: 1 1 auto; }                     /* ✗ 反例：故意不写 min-width:0 */
  .flex-bad-box { display: flex; gap: 12px; border: 1px dashed #dc2626; padding: 8px; }
  /* ↑ 长 URL 放进 .flex-text-bad 会撑破整行（横溢）；
       .flex-text 加了 min-width: 0 就不会 */

  /* ② Grid 自适应卡片墙：自动换列，一行能放 220px 宽的卡就尽量放 */
  .cards { display: grid; gap: 12px;
           grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); }
  .card { border: 1px solid #94a3b8; border-radius: 10px; padding: 16px; }

  /* ③ 移动端视口：100dvh 动态视口（地址栏弹出/收起会跟着变） */
  .hero { height: 100vh;      /* 旧浏览器回退 */
          height: 100dvh;     /* 新：Safari/微信地址栏伸缩后不顶出滚动条 */
          display: grid; place-items: center; border: 1px solid #888; }

  /* ③ 容器查询：父容器声明 container-type，@container 按“父容器宽度”换样式 */
  .wrap { container-type: inline-size; }
  @container (min-width: 420px) { .card { outline: 2px solid #16a34a; } }

  /* ③ 无障碍：系统开启「减少动态效果」→ 关闭所有动画/过渡 */
  @media (prefers-reduced-motion: reduce) {
    *, *::before, *::after { animation: none !important; transition: none !important; }
  }
  .pulse { animation: pulse 1s infinite alternate; }
  @keyframes pulse { from { opacity: .5; } to { opacity: 1; } }
</style>
</head>
<body>
  <section class="flex-demo">
    <div class="flex-label">标签</div>
    <div class="flex-text">https://example.com/aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa</div>
  </section>

  <section class="flex-bad-box">
    <div class="flex-label">反例</div>
    <div class="flex-text-bad">https://example.com/aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa</div>
  </section>

  <div class="wrap">
    <div class="cards">
      <div class="card">卡片 1</div><div class="card">卡片 2</div><div class="card">卡片 3</div>
    </div>
  </div>

  <section class="hero"><p>我是 100dvh（不是被 100vh 顶出滚动条的）</p></section>
</body>
</html>
```

**预期（肉眼可验证）**：正例 flex 的长 URL 自动换行不撑破；反例那块会把页面**横向撑出滚动条**（这就是没有 `min-width: 0` 的经典失败）。卡片墙在 1000px 宽约 4 列、400px 宽 1 列（`repeat(auto-fit, minmax(220px, 1fr))` 自动算列）。`@container (min-width: 420px)` 时卡片出现绿边；系统“减少动态效果”时 `.pulse` 动画停止。

**DevTools 30 秒验证步骤**
1. F12 / Elements：选中 `.flex-text` → **Computed** 面板 → 看 **盒模型**（width 已含 padding/border）；把 `min-width: 0` 勾掉/取消看它立刻撑破（失败路径），再加回来。
2. Elements 面板小齿轮 → 勾 Show **Flex**/Grid **叠加层（overlay）**：看主轴/交叉轴的线，确认 `justify-content` 控主轴、`align-items` 控交叉轴。
3. Ctrl+Shift+M 切设备工具栏，**切换手机宽度 375px → 768px → 1200px** 看断点/列数；Console 输入 `document.documentElement.scrollWidth > innerWidth` 为 true 说明有横向溢出（应 false）。
4. DevTools → Rendering → 勾 `prefers-reduced-motion: reduce`，看动画是否被关。

**失败路径演示**：① 删掉 `.flex-text` 的 `min-width: 0` → 长 URL 撑爆 → 出现横向滚动；② 把 `repeat(auto-fit, minmax(220px, 1fr))` 写死成 `repeat(3, 1fr)` 在 375px 手机 3 列挤成一团（改成 auto-fit）；③ 只写 `height: 100vh` 在手机 Safari/微信地址栏展开时多出一截滚动 → 换 `100dvh`；④ 用 `@media` 而不是 `@container` 做组件自适应 → 换容器/侧栏宽度时失效。

#### C3 常见踩坑排查表

| 症状 | 根因 | 排查命令/方法 | 正确修复 |
|---|---|---|---|
| 一行文字把容器撑出横向滚动条 | flex 子项默认 `min-width:auto`，长串单词不换行 | Console 看 `scrollWidth>innerWidth`；Computed 查 min-width | 子项加 `min-width: 0; overflow-wrap: anywhere;` |
| 卡片墙小屏也强制 3 列挤爆 | 写死 `repeat(3,1fr)` | Device Toolbar 375px 看 | `repeat(auto-fit, minmax(220px,1fr))` |
| 手机上 100vh 多出可滚动条 | 地址栏收回前 vh 按最大高度算 | 手机/模拟看底部多白/滚动 | 用 `100dvh`（并保留 100vh 回退） |
| 容器查询没生效 | 父级没设 `container-type: inline-size` | Elements 看能不能点 `@container` | 父容器设 `container-type:inline-size` |
| 系统开了减少动效仍狂闪 | 缺 `prefers-reduced-motion` 兜底 | DevTools Rendering 模拟 | 加 `@media (prefers-reduced-motion: reduce)` 关闭动画 |
| 盒子设 width:200 加 padding 变成 240 | 默认 `content-box` | Computed 盒模型看 | `*{box-sizing:border-box}` |

#### C4 验收自测题（4 题，先答再看）

<details>
<summary>1. 一根长 URL 把 flex 容器撑爆，最可能缺哪一行？为什么？</summary>
缺 `min-width: 0;`（flex 子项默认 `min-width:auto` = 最小内容宽度，长串不肯换行就撑爆）。给子项加 `min-width:0; overflow-wrap:anywhere;`。设计取舍：全局 flex 子项都设 min-width:0 可能让内容过窄，按需加给“应允许收缩”的那项。
</details>

<details>
<summary>2. `repeat(auto-fit, minmax(220px, 1fr))` 和 `repeat(3, 1fr)` 的区别？</summary>
auto-fit 会按容器宽度尽量放 220px 的列并自动换列（手机 1 列、900px 约4列），列少时 1fr 拉伸填满；固定 3 列在 375px 会挤爆。设计取舍：auto-fit 灵活，auto-fill 保留空列；卡片墙 220–260 常用。
</details>

<details>
<summary>3. 为什么移动端用 `100dvh` 代替 `100vh`？旧浏览器怎么办？</summary>
手机浏览器地址栏展开/收起会改变**动态视口**，100vh 按最大视口算会多出滚动条；100dvh 跟随动态高度。先写 `height:100vh; height:100dvh;` 回退，再以官方兼容表为准。设计取舍：dvh 可能因地址栏伸缩导致布局轻微跳动。
</details>

<details>
<summary>4. `@container` 相比 `@media` 在组件自适应上有什么好处？怎样开启？</summary>
@container 按**父容器**宽度（不是整个视口）换样式，更适合可放侧栏/主区的卡片组件；父级要 `container-type:inline-size`。设计取舍：容器查询更组件化，但支持较新，需看目标浏览器（Can I Use）。
</details>


#### R3 定向补强 · css-modern-layout-course

##### 反适用边界：什么时候不要用
Flexbox 适合一维排列，不应拿嵌套百分比硬模拟双向表格；行列需要一起对齐时改用 Grid。`position: absolute` 只处理浮层、角标与覆盖层，不承担整页主布局；普通图标也能用正常文档流时，不要为炫技新增定位。`clamp()` 适合有上下限的连续字号，不能让正文自动缩到无法阅读，窄屏仍要检查 200% 缩放。动画若改变宽高触发布局，优先改 `transform`；但拖拽落点、打印版式和测量本身需要真实尺寸时，应使用布局属性并测量性能代价。

##### 学习方法：用约束实验建立布局直觉
先只写 DOM，画出主轴、可用宽度和最小内容宽度，再写 CSS；随后把视口改到 320px、横竖屏及 200% 缩放，记录溢出从哪个盒子开始。对 Grid/Flex 各做一次“删掉关键声明”的对照实验，观察 `min-width: auto`、换行和 `minmax(0, 1fr)` 的影响。假学习是收集漂亮代码片段却不解释包含块；完成时应能提交三层证据：问题截图、Computed 数值、修复后键盘与缩放结果。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. 所有项目 CSS 顶部第一行写死 `*, *::before, *::after { box-sizing: border-box; }`，并给 Flex 子项中可能含长文本/代码块的容器加上 `min-width: 0`，消灭 70% 莫名撑爆错位。
2. 用 `grid-template-columns: repeat(auto-fit, minmax(260px, 1fr))` 搭配 `gap` 做卡片墙，1 行自动完成桌面到手机响应式，彻底摆脱满屏媒体查询。
3. 做悬停/抽屉/弹窗动效时，只对 `transform` 和 `opacity` 做过渡（GPU 合成层 60fps），绝不动画 `width / height / top / left` 引发整页重排掉帧。

### 二、新人最常「交学费」常见问题与排查顺序
> ⚠️ 最气人常见问题：给导航栏设了 `position: sticky; top: 0;` 死活不吸顶，或者手机端莫名多出一条 20px 横向滚动条！排查顺序：① 查 `sticky` 的所有祖先元素是否设了 `overflow: hidden`（改为 `overflow-x: clip` 立刻痊愈）；② 在控制台注入 `* { outline: 1px solid red; }` 一秒揪出溢出宽度的元凶元素。

### 三、随身工具箱与老手组合口诀
- Chrome / Edge DevTools Layout 面板（一键高亮 Flex/Grid 网格辅助线）
- Computed 面板与盒模型可视化图（3 秒定位到底是 margin 还是 padding 顶歪了）
- Can I Use（上线前核查 `clamp` / `:has()` / `dvh` / `@container` 目标浏览器兼容度）

> **组合用法口诀**：box-sizing 重置 → 一维用 Flex 二维用 Grid → 语义变量管配色 → 移动优先写断点 → DevTools 375px 窄屏验溢出


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`DOM`** | Document Object Model | 浏览器把网页 HTML 变成的节点树，JS 靠改它更新页面 |
| **`WCAG`** | Web Content Accessibility Guidelines | 网页无障碍标准（对比度、键盘可达、读屏支持） |
| **`SaaS`** | Software as a Service | 软件即服务：按月/年订阅的云端软件 |
| **`CLS`** | Cumulative Layout Shift | 累积布局偏移：加载时元素乱跳的程度（越接近 0 越好） |
| **`CDN`** | Content Delivery Network | 内容分发网络：把静态资源缓存到离用户最近的节点加速 |
| **`GPU`** | Graphics Processing Unit | 图形处理器（显卡），专管画面渲染、视频编解码和 AI 并行计算 |
| **`URL`** | Uniform Resource Locator | 统一资源定位符，就是浏览器地址栏里完整的网址 |


### 精通级毕业验收项目与交付标准（CSS 现代布局：Flexbox、Grid、响应式与动效（24 课 + 2 附录））

- **综合实战任务**：独立交付一个包含表单校验、加载/空/报错态与移动端适配的小型静态/前端页面。核心检验术语：`DOM`、`WCAG`、`SaaS`、`CLS`。
- **安全与边界红线**：上线前校验资源相对路径大小写与第三方脚本依赖。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 浏览器零控制台报错，桌面与手机均无横向溢出，键盘可基本操作 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 只画了“有数据”的理想图，一断网或输入空值就白屏 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |

## 专题精修：CSS 现代布局的关键判据与可复现验收

### 现行基线

- 以当前浏览器稳定版支持的 CSS 为基线：全局 box-sizing: border-box，一维用 Flexbox、二维用 Grid，组件自适应优先 @container，标题与小间距可用 clamp()。float 只保留文字环绕等历史/特殊用途，新页面布局不用它；雪碧图仅作历史方案了解，图标优先内联 SVG 或 SVG Sprite。

### 版本与高风险纠偏

- 定位属性按英文方位词正确拼写 bottom；top/right/bottom/left 只有配合非 static 的 position 才按预期偏移。
- float 在现代页面只用于文字环绕等特殊场景；栏目并排交给 Flexbox，二维页面交给 Grid，不要继续用 clearfix 搭整页。
- HTTP/2+ 下减少请求数不再是首要目标；图标优先 SVG/SVG Sprite，可缩放、可访问且支持多色，PNG 雪碧图只作历史知识。
- 媒体查询看视口，@container 看组件父容器；可复用卡片应按容器宽度做响应式，而不是绑定整个屏幕。
- clamp(min, preferred, max) 用于流体排版并保留上下界；不要用它替代布局系统，也不要产生不可读的过小字号。

### 易混概念对照

| 易混概念 A | 易混概念 B | 核心区别 | 实战取舍 |
| :--- | :--- | :--- | :--- |
| content-box | border-box | content-box 的声明宽高不含 padding/border | border-box 把它们算在声明宽高内，现代项目通常全局采用后者（图片等特例除外）。 |
| Flexbox | CSS Grid | Flexbox 面向一维内容伸缩与对齐 | Grid 面向二维行列和区域安排，复杂卡片整体与卡片内部可组合使用。 |
| position: relative | transform: translate | relative 保留原文档流位置并影响绝对定位包含块 | transform 通常只改变视觉盒子，可能建立新的包含块与合成层。 |
| float | Flex/Grid | float 原本服务文字环绕，需清理浮动 | Flex/Grid 有明确的轴、间隙和空间分配，现代栏目布局优先它们。 |
| @media | @container | 媒体查询依据视口或设备能力 | 容器查询依据组件父容器尺寸，可让同一组件在不同列宽下真正复用。 |

### 术语核对

| 术语 | 英文全称 | 工程含义 |
| :--- | :--- | :--- |
| CSSOM | CSS Object Model | 浏览器解析样式后形成的计算样式结构 |
| Flexbox | Flexible Box Layout | 按主轴与交叉轴分配一维弹性空间的布局模型 |
| Grid | CSS Grid Layout | 同时控制行列与区域的二维布局模型 |
| Container Query | CSS Container Queries | 按父容器可用尺寸切换后代样式 |
| DPR | Device Pixel Ratio | 设备像素与 CSS 像素的数量比 |
| SVG | Scalable Vector Graphics | 可缩放、可继承颜色且支持多色细节的矢量图形格式 |

### 最小验证命令

```bash
python -m http.server 8000
# 预期：本地服务启动，页面刷新可看到样式更新
DevTools → Elements → Computed
# 预期：能查看 width/height、padding、border 与 box-sizing 的计算结果
DevTools → Layout
# 预期：打开 Flex/Grid 叠加线后可看到主轴、交叉轴与网格区域
DevTools → Styles → :hov
# 预期：强制 :hover/:focus 状态并核对 position 定位参照
```

### 操作顺序与通过证据

1. **建立可预测盒模型**：在全局重置中设置 box-sizing: border-box，使用 DevTools Computed 对照 padding 与 border；给可收缩子项加 min-width: 0。 通过证据：声明 width 与最终可见宽度一致，长词或图片不会无故撑破 Grid/Flex 轨道。
2. **画出一维与二维轴**：创建一个 Flex 导航和 Grid 卡片墙，打开 DevTools Layout 叠加线，写出主轴、交叉轴与行列区域。 通过证据：Flex 对齐方向与方向词一致，Grid 在窄屏自动重排且无需绝对定位。
3. **核对 position 参照**：建立 relative 父容器与 absolute 子元素，分别改 top/right/bottom/left 并记录参照边界；逐字核对方位属性的正确拼写。 通过证据：子元素始终相对正确包含块定位，离开该父容器不会意外挂到 body。
4. **完成组件级响应式**：给卡片容器设置 container 与 @container，用 clamp() 设标题区间，并在 320px、600px、1200px 宽度验收。 通过证据：同一组件随父容器改变，字号不超过边界，无横向滚动，SVG 图标清晰且可换色。

### 工具链选择

| 工具链 | 验证动作 | 通过证据 |
| :--- | :--- | :--- |
| Chrome/Edge DevTools | Layout 面板打开 Flex/Grid 叠加层 | 主交叉轴、轨道名与区域可视化 |
| Firefox Grid Inspector | 检查命名网格区域与对齐 | 能复现关键断点与可访问顺序 |
| Stylelint | 项目已配置时运行 `npm run lint:css` | 无阻断性语法/规范错误，结果来自项目锁定配置 |
| 本地静态服务 | `python -m http.server 8000` | 跨多宽度刷新一致，无 404 |

### 结构、内存与执行链图解

#### 层叠与计算样式管线

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 层叠与计算样式管线                                                             │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 作者/用户代理规则按来源排序                                             │
│                                       ▼                                        │
│ [处理] 层叠、!important 与 specificity 竞争                                    │
│                                       ▼                                        │
│ [处理] 继承和 var() 展开                                                       │
│                                       ▼                                        │
│ [输出] Computed 中得到最终计算值                                               │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### content-box 盒模型

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ content-box 盒模型                                                             │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] content：width/height 只指内容区                                        │
│                                       ▼                                        │
│ [处理] padding 加在内容区外                                                    │
│                                       ▼                                        │
│ [处理] border 再向外增加                                                       │
│                                       ▼                                        │
│ [输出] 可见宽度 = content + padding + border                                   │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### border-box 盒模型

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ border-box 盒模型                                                              │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] width/height 包含 content/padding/border                                │
│                                       ▼                                        │
│ [处理] Grid/Flex 分配的轨道更容易预测                                          │
│                                       ▼                                        │
│ [处理] 内容区由 padding/border 反推                                            │
│                                       ▼                                        │
│ [输出] min-width: 0 处理长内容溢出                                             │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### Flexbox 主轴与交叉轴

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Flexbox 主轴与交叉轴                                                           │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] flex-direction 决定主轴方向                                             │
│                                       ▼                                        │
│ [处理] justify-content 分配主轴                                                │
│                                       ▼                                        │
│ [处理] align-items 对齐交叉轴                                                  │
│                                       ▼                                        │
│ [输出] flex-basis/grow/shrink 决定伸缩与换行                                   │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### Grid 行列与区域

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Grid 行列与区域                                                                │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] grid-template-columns/rows 定义轨道                                     │
│                                       ▼                                        │
│ [处理] fr 分配剩余空间                                                         │
│                                       ▼                                        │
│ [处理] grid-area 把项目放入二维区域                                            │
│                                       ▼                                        │
│ [输出] minmax/auto-fit 做可重复卡片布局                                        │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### position 参照与包含块

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ position 参照与包含块                                                          │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] static：正常文档流                                                      │
│                                       ▼                                        │
│ [处理] relative：保留原位并相对自身偏移                                        │
│                                       ▼                                        │
│ [处理] absolute：相对最近非 static 祖先的 padding box                          │
│                                       ▼                                        │
│ [输出] fixed/sticky：按视口或滚动约束定位                                      │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 组件容器查询闭环

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 组件容器查询闭环                                                               │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 父容器声明 container-type: inline-size                                  │
│                                       ▼                                        │
│ [处理] @container 读取父容器可用宽度                                           │
│                                       ▼                                        │
│ [处理] 子组件在宽/窄布局间切换                                                 │
│                                       ▼                                        │
│ [输出] 容器变化触发重新计算而不只看 viewport                                   │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 流体字号 clamp 与可读性

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 流体字号 clamp 与可读性                                                        │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] min 设最低可读尺寸                                                      │
│                                       ▼                                        │
│ [处理] preferred 用 vw/百分比随宽度变化                                        │
│                                       ▼                                        │
│ [处理] max 设桌面最大尺寸                                                      │
│                                       ▼                                        │
│ [输出] 缩放字体与长内容后验证截断和行高                                        │
└────────────────────────────────────────────────────────────────────────────────┘
```

### 可运行案例：响应式卡片容器闭环

```html
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 0; font: 16px/1.6 system-ui; }
  .cards { display: grid; gap: 1rem; grid-template-columns: repeat(auto-fit, minmax(min(100%, 16rem), 1fr)); }
  .card { container-type: inline-size; padding: 1rem; border: 1px solid #bbb; }
  .card h2 { margin: 0 0 .5rem; font-size: clamp(1.125rem, 2vw + 1rem, 1.5rem); }
  @container (min-width: 26rem) { .card { display: grid; grid-template-columns: 8rem 1fr; gap: 1rem; } }
</style>
<section class="cards">
  <article class="card"><h2>盒模型</h2><p>border-box 让轨道宽度可预测。</p></article>
  <article class="card"><h2>容器查询</h2><p>组件随父容器宽度重排。</p></article>
</section>
```

**预期结果**：320px 下卡片单列且无横向滚动；容器达到阈值后卡片内部转为两列；标题在最小/最大字号之间连续变化；Computed 显示 box-sizing 为 border-box。

### 真实报错与修复

- **元素的 width 比设置值大**：检查 box-sizing、padding、border 和子内容最小尺寸；先看 Computed 盒模型再改 width，不要反复猜像素。
- **position: absolute 跑到页面顶部**：最近非 static 祖先不存在或定位层级选错；给预期父元素设 position: relative 并确认包含块。
- **Grid 子项把轨道撑爆**：默认 min-width:auto 会采用内容最小尺寸；设置 min-width: 0 或 minmax(0, 1fr)，同时检查图片 max-width: 100%。
- **position 方位属性被浏览器忽略**：浏览器只识别 bottom 等标准方位名；DevTools Styles 中划掉的属性就是无效声明，修正后再观察实际偏移。

### 老工程师的边界提醒

- 布局验收同时记录视口宽度、容器宽度、字体缩放和截图；只看桌面 Chrome 不能证明移动端可读。
- Grid 的可访问顺序由 DOM 决定；grid-area 视觉重排不得与 Tab 顺序冲突。
- 动画优先 transform 与 opacity 可减少布局计算，但不能用 will-change 无上限常驻；用 Performance 面板确认合成层收益。
- SVG 要有 title/aria-hidden 与合理 viewBox；装饰性图标不重复朗读，可交互图标仍应放在语义 button 中。

> [!WARNING]
> **安全与合规边界**：样式来源须自有或获授权，字体、图标和图片遵守许可证；不要让焦点样式消失，不要把关键说明只放在颜色或动画中。动画避免闪烁、突然位移与无限高耗合成层，并支持 prefers-reduced-motion 降级。
