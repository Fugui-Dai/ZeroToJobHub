> **前置跳转**：尚未掌握 [HTML5 + CSS3 + JS 前端全链路](../html-css-js-foundation/HTML_CSS_JS_零基础到实战教程.html) 的同学请先学习对应课程，本课不再重复其基础内容。

# Tailwind CSS、设计系统与可访问组件库实战

> 官方文档直链（离线正文仅作参考，不加载外部资源）：[Tailwind CSS 官方文档](https://tailwindcss.com/docs) · [WAI-ARIA Authoring Practices](https://www.w3.org/WAI/ARIA/apg/) · [WCAG 2.2 快速参考](https://www.w3.org/WAI/WCAG22/quickref/)
>
> **版本基线**：`Tailwind CSS v4（CSS-first @theme 配置）· WAI-ARIA APG · WCAG 2.2`（Tailwind 配置指令、无头库 API 与浏览器支持边界易变，请以官方最新文档为准）。前置建议：已掌握 HTML/CSS、Flexbox/Grid 与至少一种组件框架（React / Vue）。

**大白话定义（建筑标准化预制件类比）**：手写散落 CSS 类似现场逐块裁砖，换一面墙全得敲掉重做；Tailwind 是把颜色、字号、间距收束成**有限积木块**；设计系统是**整栋楼的模数、色板、五金接口与验收标准**。

核心收益不是缩短类名，而是让视觉约束、交互状态、键盘行为与多品牌换肤成为可组合、可审计的工程合同。

### 主流开发环境与设计系统架构

| 工具 | 作用 | 规范建议 |
| :--- | :--- | :--- |
| **VS Code + Tailwind CSS IntelliSense** | 类名补全、悬停预览真实 CSS、冲突类名告警 | 禁用系统记事本编写代码 |
| **ESLint + Prettier (`prettier-plugin-tailwindcss`)** | 统一类名排序与代码规范 | 避免 PR 评审消耗在类名顺序争议 |
| **Node.js LTS + pnpm + Vite** | 锁定依赖、极速构建与按需扫描产物 | 提交 `pnpm-lock.yaml`，定期运行 `pnpm audit` |
| **Chrome DevTools（Elements / Computed / Accessibility）** | 核验最终计算样式、CSS 变量取值与 ARIA 角色 | 改完样式必查 `Computed` 与键盘路径 |
| **Storybook（离线本地运行）** | 孤立展示组件状态矩阵、暗色、长文案与交互测试 | 覆盖默认/加载/禁用/错误/空态 |

```text
Figma Variables (JSON) ──► Token 转换脚本 (CI 校验) ──► CSS Variables (@layer tokens)
                                                               │
                                                               ▼
业务页面 / 应用 ◄── 皮肤层 (Tailwind v4 @theme + cva) ◄── 无头行为层 (ARIA + 键盘 + 焦点机)
```














## 第一部分：Token、标尺与主题；Tailwind 工程与现代配置

### 第 1 课 从手写 CSS 到 Atomic CSS 的思维转换

零基础导读：Tailwind 是原子化 CSS 工具，Atomic CSS（原子化样式）把间距、颜色、排版拆成小类；设计令牌与无头组件再把这些选择收成统一规则。它像一只贴着统一尺寸标签的零件柜，按钮、输入框和卡片从同一套尺寸与颜色取料，不允许每处随手切出一个新规格。

做后台表单时，先定字号、间距和焦点颜色令牌，再用可复用按钮与对话框组件组合页面，最后检查键盘与窄屏。类名很长不等于维护灾难，真正难维护的是到处写死魔法值；Tailwind 也不会自动让界面可访问或有设计系统。

#### 1. 思维转换：核心结构与关键关系

##### 1.1 思维转换：版本与演进

**Tailwind CSS** 是一套 utility-first CSS 框架：

它把颜色、间距、排版和状态写进可组合类名，再由构建器扫描源码生成真正用到的 CSS。

它由 Adam Wathan 在 2017 年发布，早期靠 PostCSS 插件运行；v3 强化 JIT，

##### 1.2 思维转换：运行机制与判断

v4 改用 Oxide 扫描与 CSS-first 的 `@theme`，设计令牌可以直接写在 CSS 中。

| 节点 | 变化 | 工程影响 |
| :--- | :--- | :--- |
| 2017 | Tailwind CSS 首次发布 | 用组合类替代大量语义类名 |
| 2021 | JIT 成为主线 | 任意值按源码扫描按需生成 |
| 2025 | v4 Oxide 与 `@theme` | 配置前移到 CSS，扫描与增量编译更快 |

##### 1.3 思维转换：做法、误区与边界

它和 Bootstrap 的差别不在“谁类名短”。

Bootstrap 提供成套组件外观；Tailwind 只提供视觉积木，组件结构、状态合同与无障碍行为仍由项目自己负责。

#### 2. 第一个 Tailwind 页面

先在已有 Vite 项目中安装 Tailwind CLI 和框架插件，再让入口样式导入 Tailwind：

```css
@import "tailwindcss";

.status-dot {
  @apply inline-block h-2.5 w-2.5 rounded-full bg-emerald-500;
}
```

在页面中组合语义化 HTML 与工具类。下面的按钮没有自定义组件层，适合验证构建链是否生效：

```html
<button class="rounded-lg bg-slate-900 px-4 py-2 text-sm font-semibold text-white transition hover:bg-slate-700 focus-visible:outline-2 focus-visible:outline-offset-2">
  保存草稿
</button>
```

**看到什么**：圆角深色按钮在悬停时变浅，键盘聚焦时仍保留清晰轮廓；DevTools 的 Styles 面板能看到生成的工具类规则。

#### 3. 令牌、类名与组件边界

| 层 | 负责什么 | 不该做什么 |
| :--- | :--- | :--- |
| **Primitive** | 原始色阶、间距、字号 | 直接表达“危险按钮”等业务语义 |
| **Semantic** | surface、text、danger、focus 等角色 | 反向引用某个页面名称 |
| **Component** | 按钮、弹窗、表格的局部合同 | 绕过语义层重新发明全局色板 |

多层主题切换时，页面只消费 Semantic 令牌。

`dark:` 变体可以补局部状态，但整站换肤应修改语义变量，避免在几十个页面分别覆盖颜色。

#### 4. 常见报错与排查

- **页面完全没有样式**：确认入口 CSS 含 `@import "tailwindcss";`，且构建命令把入口和输出文件指向同一项目。
- **开发时正常、生产丢类名**：不要拼接 `bg-${color}-500` 这类运行期字符串；改为完整类名映射，或把候选类放入可扫描源码。
- **任意值失控**：`p-[13px]`、`p-[17px]` 偶然出现可以审查，成片出现应回到 Token 或组件变体，否则主题和密度无法统一。

#### 5. 语义化 BEM 与原子类的核心差异

传统 BEM 把结构语义写进类名（如 `.order-card__price--danger`），原子类把单一视觉属性暴露为可组合工具（如 `text-sm font-semibold text-danger`）。

Tailwind 扫描源码提取候选类，仅打包实际命中的规则。

| 维度 | 传统 BEM | Tailwind Atomic CSS |
| :--- | :--- | :--- |
| **复用单位** | CSS 选择器块 | 框架组件 + Design Token |
| **样式体积** | 随页面数量线性膨胀 | 趋于收敛（重复组合零额外字节） |
| **命名心智** | 高（反复起名） | 低（仅在组件层命名语义） |
| **风险点** | 死样式不敢删、层级覆盖冲突 | 任意值 `[#123456]` 泛滥退化为内联样式 |

```tsx
// 错误：到处写任意值与散落色值，主题切换与全局调整失效
<div className="rounded-[11px] bg-[#fef2f2] p-[17px] text-[#b91c1c]">异常告警</div>

// 正确：消费语义 Token 工具类，结构重复超过 2 处立即抽组件
<div className="rounded-md border border-danger-border bg-danger-surface p-4 text-danger-text">
  异常告警
</div>
```

**动手验证**：将一张订单卡片拆为原子类，标出至少 3 处应抽为组件或 Token 的重复决策。

重复结构与交互抽组件；重复色值/间距抽 Token；任意值类仅作受控例外并注明原因。

<!-- WIDGET:token_scale_lab -->

#### 6. CSS Custom Properties 与三层 Design Token

- **Primitive（基础层）**：色阶、间距、字体等原始值（如 `--p-blue-600`），与业务语义无关。
- **Semantic（语义层）**：表达界面角色（如 `--bg-surface`、`--text-danger`、`--ring-focus`），是**明暗与多品牌切换的唯一接口**。
- **Component（组件层）**：局部组件决策（如 `--btn-primary-bg`），**只许引用 Semantic，禁止反向污染全局语义**。

```css
@layer tokens {
  /* 1. Primitive：原始色阶与标尺（极少改动） */
  :root {
    --p-slate-50: #f8fafc;
    --p-slate-900: #0f172a;
    --p-red-50: #fef2f2;
    --p-red-300: #fca5a5;
    --p-red-700: #b91c1c;
    --p-space-4: 1rem;
  }

  /* 2. Semantic：角色映射（随主题切换） */
  :root {
    --color-surface: var(--p-slate-50);
    --color-ink: var(--p-slate-900);
    --color-danger-bg: var(--p-red-50);
    --color-danger-border: var(--p-red-300);
    --color-danger-text: var(--p-red-700);
  }

  /* 3. Component：局部组件契约 */
  .alert-danger {
    --alert-bg: var(--color-danger-bg);
    --alert-border: var(--color-danger-border);
    background: var(--alert-bg);
    border: 1px solid var(--alert-border);
    color: var(--color-danger-text);
    padding: var(--p-space-4);
  }
}
```

**动手验证**：为告警卡片写出 primitive、semantic、component 三层变量，指明哪一层在暗色模式下替换。 暗色模式仅覆写 Semantic 映射；暗色模式仅覆写 Semantic 映射；业务页面与组件禁止直接消费 `--p-*` 基础色阶。

> 图解占位 `P-195`：基础色板→语义变量→组件样式三层 Design Token 映射图。目标文件 `assets/illustrations/tailwind-design-system-components/01-three-layer-design-tokens.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

### 第 2 课 间距、字号、圆角与阴影的标尺体系

#### 1. 圆角与阴影的标尺体系：操作顺序与验收点

标尺把连续像素收束为离散节奏，通常以 `4px`（`0.25rem`）为最小原子格。

| 维度 | 推荐有限档位 | 适用位置 |
| :--- | :--- | :--- |
| **间距（Spacing）** | `2 (8px)` / `4 (16px)` / `6 (24px)` / `8 (32px)` | 元素内距 / 卡片内距 / 区块间距 / 页面留白 |
| **圆角（Radius）** | `sm (4px)` / `md (8px)` / `lg (12px)` / `full` | 徽标 / 输入框与按钮 / 卡片与弹窗 / 头像与胶囊 |
| **控制高度（Control）** | `sm (32px)` / `md (40px)` / `lg (48px)` | 密集表格 / 常规表单 / 移动主触控按钮（建议 ≥44px 热区） |
| 层级阴影（Elevation） | `none` / `sm` / `md` / `lg` | 扁平背景 / 卡片微浮 / 下拉气泡 / 模态对话框 |

**错误写法 vs 正确写法**：表单里同时混用 `p-[13px]`、`p-[15px]`、`p-[18px]`、`rounded-[5px]`、`rounded-[9px]` 会摧毁视觉节奏；统一收束为 `p-4`/`p-6` 与 `rounded-md`/`rounded-lg`。

例外须记录业务场景与复核周期。

**动手验证**：为表单面板定义 3 档间距、3 档圆角、3 档阴影，并列出禁止组合。

嵌套圆角遵循“外圆角 ≈ 内圆角 + 内边距”；标尺越少越易维持一致性。

#### 2. 暗黑模式不是简单反色

直接 `filter: invert(1)` 会破坏图片色相、降低阴影层次并导致高饱和亮色刺眼。

合格的暗色模式需重新映射**表面亮度梯度**（越浮在上层的弹窗越亮）、**边框可见性**、**焦点环对比度**以及原生控件配色（`color-scheme`）。

```css
:root {
  color-scheme: light;
  --color-bg-canvas: #f8fafc;
  --color-bg-raised: #ffffff;
  --color-ink-primary: #0f172a;
  --color-ink-muted: #475569;
  --color-border-subtle: #e2e8f0;
  --color-focus-ring: #2563eb;
}

[data-theme="dark"] {
  color-scheme: dark; /* 让原生滚动条、select 下拉、日期选择器同步切暗色 */
  --color-bg-canvas: #0b1120;
  --color-bg-raised: #131c31; /* 抬升层比底布更亮，替代在暗底几乎看不见的阴影 */
  --color-ink-primary: #e2e8f0;
  --color-ink-muted: #94a3b8;
  --color-border-subtle: #25334f;
  --color-focus-ring: #60a5fa;
}
```

**动手验证**：检查日/夜两套 `surface`、`muted`、`border`、`focus` 对比度（正文 ≥4.5:

1，焦点环/UI 边界 ≥3:

1）。

暗底忌用纯黑 `#000` 配纯白 `#fff` 长文阅读；阴影弱化时改用 1px 亮灰边框与表面阶梯区分层级。

### 第 3 课 多品牌主题、密度与组件级覆盖

三类正交维度必须**独立挂载**，避免互相覆盖：

```html
<!-- 品牌与明暗挂根节点；密度可全局或局部容器切换 -->
<html lang="zh-CN" data-brand="acme" data-theme="light">
  <body>
    <section data-density="compact" class="space-y-2">
      <!-- 表格密集区：仅覆盖 --control-height / --cell-py，不改动品牌色 -->
    </section>
  </body>
</html>
```

**首屏防闪白（FOUC）与 CSP 安全注意**：

若从 `localStorage` 读取主题，初始化小脚本须在首屏绘制前同步执行；在启用严格 CSP 的站点中，给该 `<script>` 绑定服务端生成的随机 **`nonce`**，或改用服务端读 Cookie 直接输出 `data-theme`，禁止为了防闪白放宽 `script-src 'unsafe-inline'`。

**动手验证**：画出 `data-brand`、`data-theme`、`data-density` 到组件变量的覆盖依赖图。

品牌/明暗控色系与字体，密度控高度与间距，组件级只作用于容器子树；严禁跨层相互篡改。

#### 1. 多品牌主题：核心要点与使用条件

> 说明：下面全部用原生 CSS 等价模拟 Tailwind 类名的视觉效果，**零 CDN、离线可看**；真实项目仍应在构建阶段生成对应工具类，而不是手写这层模拟样式。

```html-demo
<style>
  .p-4 { padding: 1rem; }
  .bg-blue-600 { background: #2563eb; }
  .text-white { color: #fff; }
  .rounded-xl { border-radius: .75rem; }
  .font-bold { font-weight: 700; }
</style>
<div class="p-4 bg-blue-600 text-white rounded-xl font-bold">Atomic CSS：一个类只做一件事</div>
```

```html-demo
<style>
  :root { --color-primary: #2563eb; --color-surface: #eff6ff; --radius-lg: 14px; --space-3: 12px; }
  .token-card { padding: var(--space-3); background: var(--color-surface); border: 1px solid var(--color-primary); border-radius: var(--radius-lg); color: #1e3a8a; }
</style>
<div class="token-card">Semantic Token：颜色、间距、圆角都从变量来</div>
```

```html-demo
<style>
  .btn { border: 0; padding: 9px 14px; border-radius: 9px; background: #2563eb; color: #fff; cursor: pointer; }
  .btn:hover { background: #1d4ed8; }
  .btn:focus-visible { outline: 3px solid #93c5fd; outline-offset: 2px; }
  .btn:disabled { background: #cbd5e1; color: #64748b; cursor: not-allowed; }
</style>
<button class="btn">hover / focus-visible</button>
<button class="btn" disabled>disabled</button>
```

```html-demo
<style>
  .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 10px; }
  .tile { padding: 12px; border-radius: 10px; background: #dcfce7; color: #166534; }
</style>
<div class="grid"><div class="tile">响应式卡片 A</div><div class="tile">响应式卡片 B</div><div class="tile">响应式卡片 C</div></div>
```


### 第 4 课 Tailwind v4 的 `@theme`、CSS 优先与扫描边界

Tailwind v4 采用 CSS-first 配置（指令语法与版本变更以官方文档为准），直接用 `@theme` 把设计变量注册为工具类（同时暴露为 CSS 自定义属性）：

```css
/* src/styles/app.css */
@import "tailwindcss";

/* 声明暗色变体绑定 data-theme="dark" */
@custom-variant dark (&:where([data-theme="dark"], [data-theme="dark"] *));

/* 显式纳入共享组件包源码路径，防止扫描遗漏 */
@source "../components";
@source "../../packages/ui/src";

@theme {
  --color-brand: #2563eb;
  --color-brand-hover: #1d4ed8;
  --radius-card: 0.75rem;
  --font-sans: "Inter", system-ui, -apple-system, sans-serif;
}
```

**经典灾难：动态拼接类名导致生产环境样式丢失**

```tsx
// 错误：构建扫描器无法解析运行时字符串拼接，bg-red-600 等类不会被生成
function Badge({ color }: { color: "red" | "green" | "blue" }) {
  return <span className={`bg-${color}-100 text-${color}-700`}>状态</span>;
}

// 正确：静态完整类名映射表（每个完整字符串都可被静态扫描器捕获）
const BADGE_MAP = {
  red: "bg-red-100 text-red-700",
  green: "bg-green-100 text-green-700",
  blue: "bg-blue-100 text-blue-700",
} as const;

function Badge({ color }: { color: keyof typeof BADGE_MAP }) {
  return <span className={BADGE_MAP[color]}>状态</span>;
}
```

**动手验证**：配置 `@theme` 后构建生产包，用产物 CSS 检索确认静态映射类全部存在且未混入垃圾类。

Tailwind 仅提取源码里以完整字面量出现的候选类；运行时变化一律走静态映射或 CSS 变量。

#### 1. Tailwind CSS（第 4 课）：概念来路与适用边界

Tailwind CSS v4.x 的核心变化是 **Oxide** 新一代扫描与构建引擎，以及以 **`@theme`** 为中心的 CSS-first 配置方式：

设计 token 可以直接用 CSS 自定义属性表达，构建器扫描源码生成所需工具类，不再默认依赖一棵庞大的 `tailwind.config.js` 配置树。

v4.x 的具体插件 API、浏览器要求和小版本行为以 tailwindcss.com 官方文档为准，本文不固定某个补丁号。

新项目把 token 层放在 `@theme`，再通过语义变量映射到组件主题；不要让组件直接依赖大量原始色号和魔法间距。

迁移旧 v3 项目时，要先核对配置文件、插件、`@apply`、自定义 safelist 与第三方 UI 包，再比较 CSS 产物体积和暗色/亮色主题对比度。

Oxide 并不自动解决设计系统治理：Token 命名、无障碍对比度、组件变体与版本化仍要有审查。

验收时执行生产构建、检查输出 CSS 是否包含主题变量、键盘焦点和双主题渲染是否保持可用，不能只看开发服务器里类名有没有变色。

### 第 5 课 移动优先断点与响应式组合

#### 1. 移动优先断点：操作顺序与验收点

Tailwind 断点为 `min-width` 语义：

无前缀类作用于所有屏幕（从 `0px` 起），`md:` / `lg:` 在视口达到阈值后**向上覆盖**。

```tsx
<section className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
  <article className="min-w-0 rounded-lg border border-slate-200 p-4">卡片 1</article>
  <article className="min-w-0 rounded-lg border border-slate-200 p-4">卡片 2</article>
  <article className="min-w-0 rounded-lg border border-slate-200 p-4">卡片 3</article>
</section>
```

易踩坑：Grid / Flex 子项默认 `min-width: auto`，遇到长 URL 或大表格会顶破屏幕产生横向滚动条，必须加 **`min-w-0`** 允许收缩；断点按“内容何处拥挤变形”确定，勿追手机型号像素。

**动手验证**：在 DevTools `320×568`、`768×1024`、`1440×900` 三个视口验证无横向溢出。 先做单列可读与触控热区，再逐步放宽多列；先做单列可读与触控热区，再逐步放宽多列；页面级栅格用视口断点，独立组件用容器查询。

#### 2. 容器查询与组件自适应

同一张统计卡片既可能放在 `240px` 窄侧栏，也可能放在 `640px` 主内容区。

视口断点（`md:`）只看窗口宽度，无法感知父容器空间；容器查询（`@container`）让组件按**最近容器宽度**切换布局：

```tsx
<div className="@container">
  <article className="flex flex-col gap-3 rounded-lg border p-4 @md:flex-row @md:items-center @md:justify-between">
    <div>
      <p className="text-sm text-slate-500">本月订单</p>
      <p className="text-2xl font-semibold tabular-nums">1,284</p>
    </div>
    <span className="text-sm text-emerald-700">+12.4%</span>
  </article>
</div>
```

**注意**：`@container` 会对容器应用 containment，不可在未设宽度约束或内部依赖内容撑开父宽度的位置滥用多层嵌套。

**动手验证**：把同一卡片分别放进 `240px` 侧栏与 `640px` 主区，确认前者纵向、后者横向。

组件响应父容器而非窗口；仅在布局确实随容器分叉的边界声明 `@container`。

### 第 6 课 状态变体、`group` 与 `peer` 的边界

#### 1. 状态变体：操作顺序与验收点

优先将样式直接绑定到真实语义状态（`aria-expanded`、`data-[state=open]`、`focus-visible`、`disabled`），而非单独维护一份容易失步的视觉 class：

```tsx
<button
  type="button"
  aria-expanded={open}
  className="group inline-flex items-center gap-2 rounded-md px-3 py-2 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600 aria-expanded:bg-slate-100"
>
  展开详情
  <span aria-hidden="true" className="transition-transform group-aria-expanded:rotate-180">▾</span>
</button>
```

**错误写法 vs 正确写法**：

- **错误**：用 `focus:outline-none` 直接消灭键盘焦点环，或用 `hover` 替代键盘可达状态。
- **正确**：使用 **`focus-visible:`**（鼠标点击不留粗框，键盘 `Tab` 聚焦清晰可见）。使用 `peer` 时核对 DOM 顺序，因为 CSS 兄弟选择器只向**后**匹配。

**动手验证**：纯键盘 `Tab` + `Enter` 操作展开按钮，确认视觉箭头、底色与 `aria-expanded` 同步变化。

ARIA/data 属性是唯一真实状态源，Tailwind 变体只做视觉投影。

#### 2. clsx、tailwind-merge 与类名冲突治理

`clsx` 负责按条件拼接字符串；`tailwind-merge` 识别 Tailwind 同一样式组（如 `px-4` 与 `px-0`），确保后者覆盖前者而非依赖 CSS 源表先后顺序：

```ts
// src/lib/cn.ts
import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

// 效果对比：
// clsx("px-4 py-2", "px-0")  → "px-4 py-2 px-0"（结果取决于编译后 CSS 顺序，极不稳定）
// cn("px-4 py-2", "px-0")    → "py-2 px-0"（稳定消除冲突）
```

**注意**：`tailwind-merge` 仅解决字符串冲突，不解决设计契约问题。

组件对外暴露 `className` 逃生口时，明确仅用于外边距/宽度等定位微调，不鼓励业务方随意覆盖核心高度与配色。

**动手验证**：实现 `cn()` 并验证 `px-4` + `px-0`、`text-sm` + `text-base` 与条件 `false`/`undefined` 输出。

自定义 `@theme` 字体尺寸/颜色组若与默认命名重叠，需在 `extendTailwindMerge` 中同步注册组规则。

### 第 7 课 `cva` 与变体 API 设计

`cva`（`class-variance-authority`）将基础样式、语义变体、组合规则与默认值收敛为类型化 API：

```tsx
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/cn";

const buttonVariants = cva(
  "inline-flex items-center justify-center rounded-md font-medium transition-colors focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600 disabled:pointer-events-none disabled:opacity-50",
  {
    variants: {
      intent: {
        primary: "bg-blue-600 text-white hover:bg-blue-700",
        secondary: "border border-slate-300 bg-white text-slate-900 hover:bg-slate-50",
        danger: "bg-red-600 text-white hover:bg-red-700",
      },
      size: {
        sm: "h-8 px-3 text-xs",
        md: "h-10 px-4 text-sm",
        lg: "h-12 px-6 text-base",
      },
    },
    defaultVariants: { intent: "primary", size: "md" },
  },
);

type ButtonProps = React.ButtonHTMLAttributes<HTMLButtonElement> &
  VariantProps<typeof buttonVariants> & { loading?: boolean };

export function Button({ intent, size, loading, className, disabled, children, ...rest }: ButtonProps) {
  return (
    <button
      type={rest.type ?? "button"}
      disabled={disabled || loading}
      aria-busy={loading || undefined}
      className={cn(buttonVariants({ intent, size }), className)}
      {...rest}
    >
      {children}
    </button>
  );
}
```

**动手验证**：设计 `Alert` 的 `tone`（`info` / `warning` / `danger`）变体，确保 `danger` 同时具备图标或文字前缀而非仅靠红色。

变体命名对齐业务语义（`intent`、`tone`、`density`），而非 CSS 属性名（`bgBlue`）。

## 第二部分：无头组件与可访问交互

### 第 8 课 无头组件：行为逻辑与视觉皮肤解耦

#### 1. 无头组件：操作顺序与验收点

```text
┌──────────────────────────────────────────────────────────┐
│ 皮肤层（Tailwind CSS + Token + cva）                      │
│   圆角、颜色、间距、过渡动画、暗色映射                     │
├──────────────────────────────────────────────────────────┤
│ 无头行为层（Radix / React Aria / Ark UI / 原生 dialog）   │
│   状态机、ARIA 关联、Tab 焦点陷阱、Escape、滚动锁、归还焦点│
└──────────────────────────────────────────────────────────┘
```

验收准则：**删掉全部 CSS 文件**，组件依然可以通过键盘完成打开、切换、选择、关闭与提交，读屏器能播报完整名称与状态。

**动手验证**：列出 `Dialog` 行为层的输入/状态/事件清单与皮肤层职责边界。 行为层拥有状态与无障碍契约；皮肤层只读取 `data-state`、`aria-*` 渲染视觉。

> 图解占位 `P-196`：无头行为逻辑层与视觉皮肤层解耦的组件架构图。目标文件 `assets/illustrations/tailwind-design-system-components/02-headless-component-anatomy.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

#### 2. Radix UI、React Aria 与 Ark UI 的选型

| 对比维度 | Radix UI | React Aria Components | Ark UI |
| :--- | :--- | :--- | :--- |
| **框架绑定** | React | React | React / Vue / Solid |
| **设计哲学** | 可组合 Primitives + `data-state` | 跨端交互 Hooks + 严格 A11y | Zag.js 跨框架状态机 |
| **表单/国际化** | 需搭配表单库与自建 i18n | 内置较完善的国际化与交互适配 | 统一状态机跨栈一致 |
| **适用团队** | React + shadcn/Tailwind 主流团队 | 高无障碍合规与桌面/触控混用产品 | 多框架并存的企业设计系统 |

选型前必查当前版本官方变更日志、SSR 兼容性、表单集成与弹层冲突处理（以官方最新文档为准）。

**动手验证**：用“带搜索和键盘选中的 Combobox”对比三者改造成本、受控 API 与测试复杂度。

优先核验目标框架绑定、必须的 WAI-ARIA 键盘行为与长期维护成本，不看首页动效 demo。

### 第 9 课 shadcn/ui：源码复制而非黑盒依赖

#### 1. shadcn/ui：概念来路与适用边界

`shadcn/ui` 将组件源码直接写入你的仓库，**你同时获得完全控制权与维护升级责任**。

底层依赖（如 Radix Primitives、`class-variance-authority`）仍存在于 `package.json`。

**安全与供应链审计要点**：

- 仅从官方 registry 或内部锁定镜像获取代码，勿随意执行来源不明的远程 CLI 安装脚本。
- **复制进仓的源码必须做安全审查**：检查是否存在未经消毒的 **`dangerouslySetInnerHTML`**、内联事件或硬编码外链资源。
- 保留依赖锁文件，记录每份组件的来源版本与本地修改 diff，定期跑 `pnpm audit` 排查基础包漏洞。

**动手验证**：为仓内一个复制组件建立记录表：上游来源版本、底层依赖、本地定制点、单测/交互验收项。

源码入库即自担安全与 A11y 升级责任；无差异记录的复制件会在两次大版本迭代后失控。

#### 2. 焦点陷阱、初始焦点与焦点归还

模态 `Dialog` 打开与关闭的 4 个关键生命周期节点：

1. **记录触发源**：打开前保存 `const opener = document.activeElement as HTMLElement | null`。
2. **初始焦点**：焦点移入弹窗标题或首个表单控件（危险确认弹窗默认聚焦“取消”防误敲回车）。
3. **循环锁定与背景隔离**：`Tab` / `Shift+Tab` 在弹窗可聚焦节点内循环；背景节点设 `inert`（防鼠标与键盘穿透）。
4. **关闭归还**：优先把焦点还给 `opener`；若触发节点已被异步删除，则回退到稳定父级标题或主容器。

嵌套弹层必须维护**单一顶层栈**：按 `Escape` 时仅关闭栈顶一层，禁止每个弹层各自挂全局 `window.addEventListener("keydown")` 导致连环全关。

**动手验证**：测试两层嵌套弹窗：打开 A → 打开 B → 按 Esc 仅关 B → 再按 Esc 关 A → 焦点回到最初按钮。

优先复用原生 `<dialog>.showModal()` 或成熟无头库，避免手写漏洞百出的焦点陷阱。

#### 3. Portal、层叠上下文与顶层弹层

当按钮位于 `overflow: hidden` 或带 `transform` 的卡片内部时，局部子菜单会被裁切或被相邻卡片遮挡。

Portal 把 DOM 挂载到 `document.body` 末尾（保留框架 Context 与合成事件冒泡），但须集中管理 `z-index` 层级 Token：

```css
@layer tokens {
  :root {
    --z-base: 0;
    --z-sticky: 100;
    --z-dropdown: 200;
    --z-overlay: 300;
    --z-modal: 400;
    --z-popover: 500; /* 弹窗内部的下拉/日期选择器必须高于 modal */
    --z-toast: 600;
    --z-tooltip: 700;
  }
}
```

**错误写法 vs 正确写法**：禁止业务代码到处写 `z-[9999]`、`z-[99999]` 军备竞赛。

一旦原生 `<dialog>` 进入 Top Layer，普通高 `z-index` 的 `toast` 无法盖过它，必须将消息反馈策略与弹层体系统筹设计。

**动手验证**：在 `Dialog` 内打开一个 `Select` 下拉并触发一条 `Toast`，确认三者层级与点击穿透行为正确。 层级是系统合同；层级是系统合同；Portal 只移动 DOM 节点，不自动处理滚动锁、焦点归还与 Escape 栈。

### 第 10 课 键盘模式：Escape、方向键与 roving tabindex

复合控件（Tabs、Toolbar、Menu、Listbox）采用 **roving tabindex**：

整组只保留 **1 个** `Tab` 停靠点（当前项 `tabindex="0"`，其余 `tabindex="-1"`），组内靠方向键移动。

| 控件角色 | `Tab` | 方向键 | `Home` / `End`；`Enter` / `Space`；`Escape` |
| :--- | :--- | :--- | :--- |
| `tablist` | 进出整组 | `←`/`→`（纵向 `↑`/`↓`） | 首/末标签；激活（手动模式）；— |
| `menu` | 离开菜单 | `↑`/`↓` 循环 | 首/末菜单项；执行并关闭；关闭并还焦点 |
| `dialog` | 内部循环 | 正常浏览 | —；激活聚焦按钮；关闭顶层弹窗 |

```ts
function moveTabIndex(keys: string[], currentIndex: number, key: string): number {
  const last = keys.length - 1;
  if (key === "ArrowRight" || key === "ArrowDown") return currentIndex === last ? 0 : currentIndex + 1;
  if (key === "ArrowLeft" || key === "ArrowUp") return currentIndex === 0 ? last : currentIndex - 1;
  if (key === "Home") return 0;
  if (key === "End") return last;
  return currentIndex;
}
```

**动手验证**：给 4 个标签页绑定方向键与 `Home`/`End`，确认按一次 `Tab` 直接跳过其余 3 个标签进入面板内容。

禁止给每个菜单项都设 `tabindex="0"`，否则键盘用户需要连续按十几次 Tab 才能离开导航组。

## 第三部分：企业组件库工程

### 第 11 课 受控与非受控组件的状态合同

#### 1. 非受控组件的状态合同：操作顺序与验收点

- **非受控**：调用方传 `defaultOpen` / `defaultValue`，组件内部持有状态。
- **受控**：调用方传 `open` + `onOpenChange`（或 `value` + `onValueChange`），组件只发出变更请求，**最终状态以父级传入为准**。

```ts
import { useCallback, useState } from "react";

interface ControllableParams<T> {
  value?: T;
  defaultValue: T;
  onChange?: (next: T) => void;
}

export function useControllableState<T>({ value, defaultValue, onChange }: ControllableParams<T>) {
  const [inner, setInner] = useState<T>(defaultValue);
  const isControlled = value !== undefined;
  const current = isControlled ? value : inner;

  const setValue = useCallback(
    (next: T) => {
      if (!isControlled) setInner(next);
      onChange?.(next);
    },
    [isControlled, onChange],
  );
  return [current, setValue] as const;
}
```

**动手验证**：用 `useControllableState` 实现 `Switch`，验证父级传 `value={true}` 且忽略 `onChange` 时开关不会被内部强制翻转为 `false`。

同一组件生命周期内勿在受控与非受控之间切换（`value` 从 `undefined` 变具体值）；`defaultValue` 仅作初始值。

#### 2. 复合组件 Pattern 与 Context 边界

将 `Tabs` 拆成 `Tabs.Root`、`Tabs.List`、`Tabs.Trigger`、`Tabs.Content`，比塞进一个 20 个 prop 的大黑盒组件

（`<Tabs items={[]} renderIcon={} headerExtra={} />`）灵活得多：

| 子组件 | ARIA 角色 / 属性 | 职责 |
| :--- | :--- | :--- |
| `Tabs.Root` | 无额外角色 | 持有 `value` 与 `useId()` 前缀，提供小型 Context |
| `Tabs.List` | `role="tablist"` | 承载方向键 roving tabindex |
| `Tabs.Trigger` | `role="tab"` `aria-selected` `aria-controls="{baseId}-p-{value}"` | 切换触发器，通过 `value` 关联面板 |
| `Tabs.Content` | `role="tabpanel"` `aria-labelledby="{baseId}-t-{value}"` | 仅在激活时可见（或 `hidden`） |

**注意**：Context 仅服务该复合组件内部协作，禁止混入路由、用户登录态等无关业务数据。

**动手验证**：验证动态新增/移除一个 tab 项及跳过 `disabled` 项时，`aria-controls` 与 `aria-labelledby` 仍一一对应。

用 `useId()` 生成稳定唯一前缀，严禁靠数组下标或 DOM 顺序配对触发器与面板。

### 第 12 课 表单组件：Label、错误与校验时机

把可访问名称（`label`）、说明（`help`）与报错（`error`）用独立 ID 关联：

```tsx
export function FormField({
  id,
  label,
  hint,
  error,
  required,
}: {
  id: string;
  label: string;
  hint?: string;
  error?: string;
  required?: boolean;
}) {
  const hintId = hint ? `${id}-hint` : undefined;
  const errId = error ? `${id}-err` : undefined;
  const describedBy = [hintId, errId].filter(Boolean).join(" ") || undefined;

  return (
    <div className="space-y-1.5">
      <label htmlFor={id} className="block text-sm font-medium text-slate-900">
        {label}
        {required ? <span aria-hidden="true" className="ml-0.5 text-red-600">*</span> : null}
      </label>
      <input
        id={id}
        required={required}
        aria-invalid={error ? true : undefined}
        aria-describedby={describedBy}
        className="h-10 w-full rounded-md border border-slate-300 px-3 aria-invalid:border-red-600"
      />
      {hint ? <p id={hintId} className="text-xs text-slate-500">{hint}</p> : null}
      {error ? <p id={errId} role="alert" className="text-xs text-red-700">{error}</p> : null}
    </div>
  );
}
```

**校验时机规则**：首次输入不立即狂报红错；优先在 **失焦（blur）** 或 **提交（submit）** 时报错，报错后一旦用户修改则实时清除；提交失败时将焦点移至错误摘要或首个报错字段。

**动手验证**：打开 DevTools Accessibility 面板检查 `FormField` 的 Name（标签名）与 Description（提示

+

错误文案）。

名称、提示、错误是三条独立语义关系；报错须用文字 + `aria-invalid` 双重表达，不得仅改边框色。

### 第 13 课 表格、排序、选择与虚拟滚动的设计系统接口

#### 1. Tailwind CSS（第 13 课）：操作顺序与验收点

- **排序表头**：在 `<th scope="col" aria-sort="ascending | descending | none">` 内放 `<button type="button">` 触发排序，保证纯键盘可操作。
- **三态勾选**：全选复选框须同步 `checkbox.indeterminate = selectedCount > 0 && selectedCount < total`（DOM 属性，无法仅靠 HTML 属性设置）。
- **虚拟滚动边界**：隐藏屏幕外行节点会破坏浏览器的 `Ctrl+F` 与表行计数，须通过 `aria-rowcount` / `aria-rowindex` 向辅助技术报告总行数与当前索引。

```tsx
<th scope="col" aria-sort={sortDir}>
  <button type="button" onClick={onToggleSort} className="inline-flex items-center gap-1 font-medium">
    下单金额
    <span aria-hidden="true">{sortDir === "ascending" ? "↑" : sortDir === "descending" ? "↓" : "↕"}</span>
  </button>
</th>
```

**动手验证**：用键盘触发排序并选中 2/5 行，核验表头 `aria-sort` 更新与全选框 `indeterminate` 状态。

批量操作条须明确“已选当前页 N 项”还是“跨页全量 M 项”，防止误删整表数据。

#### 2. Drawer、Toast 与 Command 面板的反馈架构

按任务阻碍程度分级选择反馈容器：

| 场景 | 推荐容器 | 自动消失 | 焦点策略 |
| :--- | :--- | :--- | :--- |
| **字段格式错误** | Inline 错误文字 | 否（修正后消失） | 提交失败时移至首个错误控件 |
| **轻操作成功（已复制链接）** | `Toast`（`aria-live="polite"`） | 是（3–5 秒） | 不抢焦点 |
| 保存失败 / 网络断开 / 余额不足 | 持久 `Banner` 或带重试按钮的提示 | **否** | 用户主动处理 |
| **不可逆危险动作（删除项目）** | 模态 `AlertDialog` | 否 | 锁定焦点，默认聚焦“取消” |
| **保留主视图的侧边详情编辑** | `Drawer` | 否 | 打开锁焦点，关闭还焦点 |
| 全局快捷检索与指令（`Cmd+K`） | `Command`（Combobox + Listbox） | 否 | 焦点留在输入框，用 `aria-activedescendant` 标高亮项 |

**动手验证**：把一个“保存草稿失败”错误从自动消失 Toast 升级为持久 Banner + 重试按钮，并说明理由。 关键错误绝不能在用户分心 4 秒后自动蒸发；关键错误绝不能在用户分心 4 秒后自动蒸发；不可用命令应显示禁用原因或引导权限入口。

### 第 14 课 图标规范、SVG Sprite 与 Storybook 文档

统一图标 `viewBox` 网格（如 `0 0 24 24`）与 `strokeWidth`，颜色通过 `currentColor` 继承文字语义。

```tsx
interface IconProps extends React.SVGProps<SVGSVGElement> {
  name: string;
  size?: 16 | 20 | 24;
  label?: string; // 有 label 视为语义图标；省略则视为装饰图标
}

export function Icon({ name, size = 20, label, className, ...rest }: IconProps) {
  const decorative = !label;
  return (
    <svg
      width={size}
      height={size}
      aria-hidden={decorative || undefined}
      aria-label={label}
      role={decorative ? undefined : "img"}
      focusable="false"
      className={cn("shrink-0", className)}
      {...rest}
    >
      <use href={`#icon-${name}`} />
    </svg>
  );
}
```

**安全与 CSP 注意**：SVG Sprite 禁止来自不可信用户上传（SVG 本质可执行内联 `<script>` 造成

XSS（跨站脚本攻击））；`<use href="external.svg#id">` 受同源与 CSP 约束，离线场景优先内联精简 Sprite 或编译期构建组件。

**Storybook 矩阵标准**：每个公共组件至少覆盖 Default、Disabled、Loading、Error、Dark Theme、Long Text（长文案换行/截断）6 个稳定场景。

**动手验证**：检查纯图标按钮在 Accessibility 面板的名称是否可读且内部 `<svg>` 不被重复念读。

按钮已有文字时图标设为装饰性 `aria-hidden`；纯图标按钮在 `<button>` 上写 `aria-label`。

## 第四部分：设计协作与发布治理

### 第 15 课 Figma Variables 与 Auto Layout 到前端 Token

#### 1. Figma Variables：操作顺序与验收点

映射原则：**语义对语义，意图对约束**。

Figma Auto Layout 的 `Gap` / `Padding` / `Fill` / `Hug` 对应

Flexbox/Grid

与容器宽度；Figma Variables 的 Mode（Light / Dark、Compact / Comfortable）对应 `[data-theme]` / `[data-density]`。

```json
{
  "color": {
    "surface": {
      "canvas": {
        "$type": "color",
        "$value": "{primitive.slate.50}",
        "$description": "页面最底层背景"
      }
    }
  },
  "spacing": {
    "card-pad": { "$type": "dimension", "$value": "16px" }
  }
}
```

**无法直接自动导出的部分**：断点折行时机、键盘交互顺序、超长翻译文本溢出策略与动画降级（`prefers-reduced-motion`）仍须前端人工建模验收。

**动手验证**：转换一张卡片的明暗变量表为上述结构化 JSON，并列出 1 项需人工补充的响应式行为。

勿机械导出所有图层坐标；导出工具只搬运值，语义契约由设计与前端共同评审。

#### 2. Token 同步流水线、版本与 PR 检查

```text
Figma Variables 导出 (JSON)
   ──► Schema 校验（重复名 / 循环引用 / 非法色值 / WCAG 对比度）
   ──► 转换脚本生成（tokens.css + tokens.ts + tokens.d.ts）
   ──► 自动开 PR 附带 diff 报告（删除项标 Breaking，触发阻断检查）
   ──► 人工评审后合并并按 SemVer 发布
```

禁止将设计工具的在线 API / 文件 URL 作为运行时依赖。

重命名 Token 时先保留 `@deprecated` 兼容别名一个周期，扫描全仓消费端完成迁移后再移除。

**动手验证**：列出 3 条 CI 阻断规则（如删除被引用 Token、出现循环引用、正文与背景对比度低于 4.5:

1）。 单一事实源、可重复转换、差异可审阅；单一事实源、可重复转换、差异可审阅；运行时永远只读取已构建的静态产物。

### 第 16 课 组件包打包、导出与 Tree Shaking

#### 1. 组件包打包：操作顺序与验收点

发布内部组件包时，避免把整套框架或全部图标打进消费端首屏 bundle：

```json
{
  "name": "@acme/ui",
  "version": "1.2.0",
  "type": "module",
  "sideEffects": ["*.css"],
  "exports": {
    "./button": { "types": "./dist/button.d.ts", "import": "./dist/button.js" },
    "./dialog": { "types": "./dist/dialog.d.ts", "import": "./dist/dialog.js" },
    "./styles.css": "./dist/styles.css"
  },
  "peerDependencies": {
    "react": "^19.0.0",
    "react-dom": "^19.0.0"
  }
}
```

- **`sideEffects: ["*.css"]`**：告诉打包器 JS 模块纯无副作用可摇树，同时防止样式导入被误删。
- **`peerDependencies`**：避免把两份 React 打进应用导致 Hook 上下文崩溃。
- **验证方式**：在真实消费应用里跑 `vite-bundle-visualizer` 等分析器，确认仅引用 `@acme/ui/button` 时不含 `dialog` 代码。

**动手验证**：配置分路径 `exports`，验证只导入 Button 后构建产物中不存在 Dialog 模块标识。 公开入口决定摇树边界与 API 稳定面；公开入口决定摇树边界与 API 稳定面；体积指标以真实消费端产物为准。

#### 2. 设计走查：把“感觉不对”变成可验证差异

将主观评价拆解为可复现的工程工单：

| 模糊反馈 | 可验证走查单模板 |
| :--- | :--- |
| “按钮看着有点歪” | 环境：Chrome 13x / 1440px / 缩放 100% / `@acme/ui@1.2.0`。组件：`Button (size=md)`。期望：文字与左侧图标垂直居中，行高 20px、总高 40px（`--control-md`）。实际：图标父容器 `display: inline` 导致下沉 2px。影响：全站含图标按钮均偏移。修复位置：组件库 `Icon` 补 `block/shrink-0` 并对齐 `inline-flex items-center`。 |

**动手验证**：挑选页面一处视觉瑕疵，按“环境 / 版本 / 期望 Token / 实际 Computed 值 / 根因层”写出工单。

共性缺陷回流组件库或 Token 层修复，禁止在业务页面打 `!important` 补丁。

### 第 17 课 避免过度抽象与设计系统治理

组件抽象遵循“**三次法则**”：同一模式在不同业务域稳定重复 3 次、语义合同一致时再进组件库；一次性活动页留在业务目录。

每个公开组件须明确 5 项元数据：

1. **Owner**：维护者或负责小组。
2. **生命周期状态**：`experimental` / `stable` / `deprecated`。
3. **无障碍验收记录**：键盘路径、对比度、读屏名验证日期。
4. **使用率追踪**：统计全仓引用次数，季度清理零使用变体。
5. **弃用迁移路径**：提供替代组件与自动 codemod 或迁移文档，保留宽限周期后再删除。

**动手验证**：为一项待弃用组件 `OldModal` 撰写迁移清单（替代 API、差异点、影响仓库数与下线日期）。

治理重在清晰所有权、兼容策略与退出机制，而非堆叠冗长审批流程。

#### 1. 避免过度抽象：概念来路与适用边界

**做什么**：扫描一份组件库清单，拦下缺 Owner、缺无障碍记录、零引用或没有迁移替代的弃用组件，并输出季度清理名单。

最低版本：`Node.js 22.6+`（建议当前 LTS；类型擦除参数以 Node 官方最新文档为准）。

建目录并创建文件：

```bash
mkdir design-system-guard && cd design-system-guard
```

完整代码 `tokens.ts`：

```ts
type Lifecycle = "experimental" | "stable" | "deprecated";
type Component = {
  name: string; owner: string; lifecycle: Lifecycle;
  a11yChecked: boolean; usages: number; replacement?: string;
};

const inventory: Component[] = [
  // 稳定组件必须有明确负责人和真实引用，防止“发布即失养”
  { name: "Button", owner: "design-platform", lifecycle: "stable", a11yChecked: true, usages: 84 },
  { name: "OldModal", owner: "design-platform", lifecycle: "deprecated", a11yChecked: true, usages: 9, replacement: "Dialog" },
  // 实验组件允许先小范围试用，但不能伪装成全站稳定 API
  { name: "CommandMenu", owner: "search-ui", lifecycle: "experimental", a11yChecked: true, usages: 3 },
];

function audit(list: Component[]) {
  const violations: string[] = [];
  for (const item of list) {
    if (!item.owner.trim()) violations.push(`${item.name}: missing-owner`);
    if (!item.a11yChecked) violations.push(`${item.name}: missing-a11y`);
    if (item.lifecycle === "stable" && item.usages === 0) {
      violations.push(`${item.name}: unused-stable`);
    }
    if (item.lifecycle === "deprecated" && !item.replacement) {
      violations.push(`${item.name}: missing-replacement`);
    }
  }
  const cleanup = list
    .filter(item => item.lifecycle === "deprecated" && item.usages === 0)
    .map(item => item.name);
  return { violations, cleanup };
}

const result = audit(inventory);
console.log(JSON.stringify(result));
if (result.violations.length) process.exitCode = 1;
```

运行命令：`node --experimental-strip-types tokens.ts`

预期输出（当前清单没有违规、没有零引用弃用项）：

```json
{"violations":[],"cleanup":[]}
```

**故意改错**：删掉 `OldModal` 的 `replacement` 后，进程退出码变为 `1`，输出 `OldModal: missing-replacement`；原因是弃用组件没有下家必须阻断；修法：补上替代组件 `Dialog` 后再进入迁移排期。

#### 2. Lv2｜进阶升级（正规一线团队目录结构）

```text
design-system/
├── package.json
├── packages/{tokens,ui,icons}/src
├── apps/admin/src/features/{orders,reports,shell}/ui
├── stories/a11y/              # 键盘与对比度验收样例
├── scripts/codemods/          # 旧 API 自动迁移脚本
├── docs/deprecations/         # 下线窗口与责任人
└── .github/workflows/design.yml
```

| 层 | 负责什么 | 不该放什么 |
| :--- | :--- | :--- |
| `tokens` | 颜色、间距、圆角与主题契约 | 业务文案与请求逻辑 |
| `ui` | 可复用、可访问的组件行为 | 某后台专属页面状态 |
| `apps` | 业务流程与页面编排 | 私自复制第三套按钮样式 |

关键增量 `theme.css`：把 Token、Tailwind 主题变量和焦点可见性绑定成同一契约。

```css
@import "tailwindcss";

@theme {
  /* 颜色只在 Token 层定义，业务组件禁止再写十六进制散值 */
  --color-brand-600: #155eef;
  --color-brand-50: #eff6ff;
  --radius-control: 0.625rem;
  --shadow-focus: 0 0 0 3px rgb(21 94 239 / 0.25);
}

@layer components {
  .ds-button {
    display: inline-flex;
    align-items: center;
    min-height: 2.75rem;
    padding-inline: 1rem;
    border-radius: var(--radius-control);
    background: var(--color-brand-600);
    color: white;
  }
  /* 键盘用户必须看见焦点，不能用 outline:none 隐藏操作反馈 */
  .ds-button:focus-visible {
    outline: none;
    box-shadow: var(--shadow-focus);
  }
}
```

#### 3. Lv3｜准上线加固门禁（5 项）

- **版本与密钥边界**：发布包只含公开 Token，实验开关用构建环境注入；私有 npm 凭据写入 CI Secret，仓库仅提供 `.env.example` 和 `.gitignore`。
- **可访问与视觉回归**：每个 stable 组件固定跑键盘路径、焦点可见、WCAG 对比度与亮暗主题快照；Axe 失败或视觉差异超阈值即阻断合并。
- **弃用生命周期**：deprecated 必须登记 Owner、替代 API、受影响仓库、迁移脚本与下线日期；公告期内每周统计引用，禁止无通知删除。
- **供应链与构建门禁**：锁文件冻结安装，检查依赖许可证、包导出体积与重复 Token；生产包关闭源映射公开并保留可追溯版本号。
- **回滚与可观测**：按语义化版本发布，保留上一稳定包和 Storybook 快照；灰度应用出现事件量或错误率异常时，逐级回到旧版本并对比渲染错误日志。
- **可测验收**： 注入一个缺替代组件的 deprecated 条目，治理脚本必须返回非零； 同一业务页切换亮暗主题，键盘能到达所有按钮且焦点环清晰、组件包不重复生成颜色类。
