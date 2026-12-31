# 前端性能优化、Core Web Vitals 与 PWA 实战


> 官方文档直链（100% 离线正文仅把链接作为参考，不加载外部资源）：[web.dev Core Web Vitals](https://web.dev/articles/vitals) · [Chrome Lighthouse](https://developer.chrome.com/docs/lighthouse/overview) · [MDN Service Worker API](https://developer.mozilla.org/zh-CN/docs/Web/API/Service_Worker_API)
>
> 版本基线：`Core Web Vitals · HTTP 缓存 · Service Worker / PWA`（指标阈值与浏览器 API 支持度以官方最新文档为准）；前置建议：掌握 JavaScript、浏览器基础与常见构建工具。

性能不是零散技巧集合，而是从真实用户分位分布出发，贯穿关键请求链、主线程调度、布局稳定性、缓存分层与离线更新的可复测证据链。每项优化须对应一个用户指标、一个明确预算与一个可回滚方案。

**离线学习约定**：每课先完成最小闭环，再做边界与失败分支，最后保存可复测证据。正文中的代码、命令和结论均不依赖 CDN、在线字体或远程脚本。

## 阶段一：零基础 · 指标与测量铁律（第 1–6 课）

### 第 1 课：Core Web Vitals 与性能体验地图`【零基础必修】`

**大白话与类比**：打开一家餐馆的体验取决于三件事——主菜多久上桌（**LCP**）、点单多久有回应（**INP**）、餐桌会不会突然晃动导致夹菜夹空（**CLS**）。此外，**TTFB** 衡量服务端多久吐出第一口响应字节，**FCP** 衡量屏幕多久出现第一个可见像素。

| 指标 | 全称 | 衡量体验 | 良好（Good） | 需改进 | 较差（Poor） |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **LCP** | Largest Contentful Paint | 首屏主内容绘制完成时间 | `≤ 2.5s` | `2.5s–4.0s` | `> 4.0s` |
| **INP** | Interaction to Next Paint | 交互到下一帧呈现延迟 | `≤ 200ms` | `200ms–500ms` | `> 500ms` |
| **CLS** | Cumulative Layout Shift | 页面意外布局累计偏移 | `≤ 0.1` | `0.1–0.25` | `> 0.25` |
| **TTFB** | Time to First Byte | 请求发出到首字节返回 | `≤ 0.8s` | `0.8s–1.8s` | `> 1.8s` |
| **FCP** | First Contentful Paint | 首次渲染文本或图像像素 | `≤ 1.8s` | `1.8s–3.0s` | `> 3.0s` |

*注：具体分级标准以 web.dev Core Web Vitals 最新官方文档为准。*

**实验室数据 vs 真实用户数据（Field / RUM）**：一次桌面 Lighthouse 高分只代表固定机器与模拟网络下的基线，无法替代线上真实低端机与弱网用户的 p75 分布。

> 图解占位 `P-197`：TTFB→FCP→LCP→INP→CLS 页面加载关键时间轴。目标文件 `assets/illustrations/frontend-perf-core-web-vitals/01-core-web-vitals-timeline.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

```text
导航开始 ─► DNS/TCP/TLS ─► TTFB (首字节) ─► FCP (首像素) ─► LCP (主内容) ─► INP (交互延迟)
                                 │                │              │
                                 └─ 服务端/网络    └─ 阻塞 CSS/JS └─ 主图/字体/渲染
```

<!-- WIDGET:cwv_budget_lab -->

**主流开发与性能诊断工具**：**VS Code / WebStorm**（ESLint/Prettier/TS 扩展，勿用系统记事本）、**Chrome DevTools**（Network / Performance / Coverage / Memory）、**Lighthouse**、**Bundle Analyzer**。

<details>
<summary>参考要点</summary>
先识别指标对应的用户体验，再选测量来源；字段看 p75/p95 分布和页面分组，实验室用于复现与改动验证。
</details>

### 第 2 课：LCP：主内容何时真正可见`【零基础必修】`

LCP 候选元素通常是首屏主图、大标题块或视频封面。浏览器会持续追踪视口内最大元素，直到用户首次交互或页面卸载。官方通常将 LCP 拆为四个子阶段排查：

| 子阶段 | 含义 | 常见根因 |
| :--- | :--- | :--- |
| TTFB | HTML 响应首字节时间 | 服务端慢查询、无边缘缓存、多跳转 |
| 资源加载延迟 | HTML 返回到浏览器开始请求 LCP 图片的空档 | 图片由 JS 动态插入、误加 `loading="lazy"` |
| 资源加载耗时 | LCP 图片本身下载时间 | 原图未压缩、格式老旧、CDN 远距离 |
| 元素渲染延迟 | 资源到达后到真正绘制上屏 | 阻塞渲染 CSS/JS、主线程被长任务占满 |

<details>
<summary>参考要点</summary>
LCP 是视口内最大内容元素的渲染时间，候选变化、发现延迟、资源加载与渲染阻塞须分别排查。
</details>

### 第 3 课：INP：从输入到下一帧的完整延迟`【零基础必修】`

INP 统计整个交互周期的三段总和：**输入延迟（排队等主线程空闲）+ 事件处理耗时（JS handler）+ 呈现延迟（样式计算、Layout、Paint、Composite 下一帧上屏）**。只在 click 回调里打 `console.time` 会漏掉前后的排队与渲染成本。

**错误写法 vs 正确写法**：
- 错误：筛选按钮点击时同步对 50,000 条记录做排序、过滤并一次性重渲染全量 DOM；
- 正确：先给出即时选中反馈 → 将重计算拆片让出主线程或卸载至 Worker → 结合虚拟列表仅渲染可视窗口。

<details>
<summary>参考要点</summary>
INP 计算排队、处理与下一帧总时长，优化须同时让出主线程并缩小 DOM 渲染范围。
</details>

### 第 4 课：CLS：意外布局移动与会话窗口`【零基础必修】`

CLS 按最大突发会话窗口累计未预期布局偏移。高频诱因与修复如下：

| 诱因 | 典型表现 | 工程修复 |
| :--- | :--- | :--- |
| 图片/视频缺尺寸 | 加载完突然撑高下方文字下移 | 显式写 `width`/`height` 或 `aspect-ratio` |
| 异步广告位/横幅插入 | 顶部突然插条将正文推下去 | 提前用固定最小高度容器占位 |
| Web 字体替换 | fallback 与目标字体字宽不同 | 配置 `size-adjust` 与度量匹配或用系统字体 |
| 使用 `top`/`height` 动画 | 推动周边兄弟元素反复重排 | 改为 `transform: translate3d(...)` |

<details>
<summary>参考要点</summary>
为异步内容预留真实空间，字体使用匹配 fallback，避免在现有内容上方突然插入。
</details>

### 第 5 课：TTFB 与 FCP：等待、首像素与依赖链`【核心必学】`

用瀑布图区分责任层：
- **TTFB 慢**：优先查后端接口耗时、数据库索引、SSR 计算、CDN 命中率与多余的 HTTP 301/302 重定向；
- **TTFB 快但 FCP 慢**：优先查 `<head>` 中的同步 `<script>`、超大外链 CSS 与阻塞字体；
- **FCP 快但 LCP 慢**：浏览器先画了空骨架，但核心数据或主图请求发得太晚，需重排请求优先级或采用流式 SSR。

<details>
<summary>参考要点</summary>
TTFB 看首字节与后端路径，FCP 看首次绘制；加速前端不能替代服务端查询与缓存治理。
</details>

### 第 6 课：RUM、PerformanceObserver 与百分位思维`【核心必学】`

真实用户监控按 **页面类型、设备等级、网络类型、发布版本** 分组统计 p50、p75 与 p95（平均值极易被少数异常或多数快样本掩盖）。

```javascript
// rum.js：基于 PerformanceObserver 采集 LCP 与 CLS（零外部依赖，注意隐私去标识化）
function reportMetric(name, value) {
  const payload = JSON.stringify({
    name,
    value: Math.round(value * 1000) / 1000,
    path: location.pathname, // 去掉查询参数与用户敏感信息
    version: window.__APP_VERSION__ || 'unknown',
  });
  if (navigator.sendBeacon) {
    navigator.sendBeacon('/api/rum', payload);
  }
}

try {
  const lcpObserver = new PerformanceObserver((list) => {
    const entries = list.getEntries();
    const last = entries[entries.length - 1];
    if (last) reportMetric('LCP', last.startTime);
  });
  lcpObserver.observe({ type: 'largest-contentful-paint', buffered: true });

  let clsValue = 0;
  const clsObserver = new PerformanceObserver((list) => {
    for (const entry of list.getEntries()) {
      if (!entry.hadRecentInput) clsValue += entry.value;
    }
  });
  clsObserver.observe({ type: 'layout-shift', buffered: true });
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'hidden') reportMetric('CLS', clsValue);
  });
} catch {
  // 老旧浏览器不支持对应 entryType 时静默降级
}
```

<details>
<summary>参考要点</summary>
指标必须绑定页面类型、版本与样本量；p75 代表多数体验门槛，p95 定位长尾，且须做好隐私脱敏。
</details>

## 阶段二：入门 · 关键路径、资源与图片（第 7–12 课）

### 第 7 课：关键渲染路径与阻塞资源`【核心必学】`

解析 HTML 遇到无 `defer`/`async` 的外部脚本会暂停 DOM 构建；外部样式表会阻塞首次渲染。仅将首屏最小关键样式保留在主 CSS（或谨慎内联极小片段），其余脚本一律加 `defer` 或按路由懒加载。注意严格 CSP 策略下内联 `<style>` 需配合 `nonce` 或哈希。

<details>
<summary>参考要点</summary>
关键路径由阻塞请求与依赖链组成；只延迟非关键资源，不能延迟 LCP 主图或交互必需脚本。
</details>

- 关键渲染路径是浏览器从收到 HTML 到画出首屏必经的链路：解析 HTML 构建 DOM，遇到阻塞的 CSS 和同步脚本暂停，计算样式与布局，最后绘制和合成。
- 首屏慢时先用 Performance 面板看主线程长任务、CSS 阻塞、字体加载和图片尺寸；把非首屏 JS 加 `defer`/`async` 或拆出，首屏关键 CSS 内联或尽快返回，避免在 `<head>` 放同步统计脚本和大字体。
- 资源优先级要看 `preload`、`preconnect` 和浏览器发现时机，不要给所有资源都加高优先级。

- 用 Lighthouse 或 WebPageTest 的多轮中位数定位阻塞源，再在本地复现：关闭缓存、限速网络、模拟中端 CPU，记录 FCP、LCP、TBT 和水瀑流。 优化后验证“首屏内容是否更早出现、交互是否更早可用、是否引入布局抖动”，不要只看总分。
- 常见真坑是把所有 CSS 内联到每个页面导致 HTML 膨胀，或把关键字体延后到文本闪烁；正确做法是关键资源少而快，非关键脚本延后并在 idle 时加载。 验收时列出阻塞资源、处理方式和前后 FCP/LCP 对比。
### 第 8 课：`preload`、`prefetch`、`modulepreload` 与优先级`【核心必学】`

| 指令 | 作用范围 | 优先级 | 典型用途 | 常见误用 |
| :--- | :--- | :--- | :--- | :--- |
| `<link rel="preload">` | 当前页关键资源 | 高 | 晚发现的 LCP 主图、首屏核心 `.woff2` | 预加载过多折叠下资源抢带宽 |
| `<link rel="modulepreload">` | 当前页 ES 模块图 | 高 | 核心入口与依赖模块 | 忽略跨域 CORS（跨域资源共享） 属性匹配 |
| `<link rel="prefetch">` | 未来可能跳转的下一页 | 低（空闲） | 详情页 JS chunk | 误用于当前页关键资源 |
| `fetchpriority="high"` | 单个 `<img>`/`<link>` | 提示浏览器提权 | 首屏 LCP `<img>` 标签 | 所有图片都标 `high` 等于没标 |

```html
<!-- 首屏 LCP 主图：不懒加载 + 提权，必要时补充 preload -->
<img src="/img/hero.webp" width="1200" height="600" fetchpriority="high" decoding="async" alt="主视觉" />
```

<details>
<summary>参考要点</summary>
只预加载当前关键且晚发现的资源；资源属性要匹配真实请求，过度预加载会抢带宽并污染缓存。
</details>

### 第 9 课：图片格式、`srcset` 与尺寸选择`【核心必学】`

```html
<picture>
  <source type="image/avif" srcset="/img/card-320.avif 320w, /img/card-640.avif 640w, /img/card-960.avif 960w" sizes="(max-width: 600px) 100vw, 320px" />
  <source type="image/webp" srcset="/img/card-320.webp 320w, /img/card-640.webp 640w, /img/card-960.webp 960w" sizes="(max-width: 600px) 100vw, 320px" />
  <img src="/img/card-640.jpg" width="320" height="180" loading="lazy" alt="商品卡片" />
</picture>
```

**错误写法 vs 正确写法**：省略 `sizes` 时浏览器会默认按 `100vw` 估算，导致手机小卡片误下载 `960w` 甚至更大的图片。

<details>
<summary>参考要点</summary>
格式与尺寸是两道独立优化；先正确声明布局尺寸与候选，再根据内容选择压缩质量。
</details>

### 第 10 课：懒加载、占位与避免 CLS`【核心必学】`

首屏可见区域的 LCP 主图严禁添加 `loading="lazy"`，否则浏览器须等布局算完才发起请求，显著拖慢 LCP。折叠以下图片与 `<iframe>` 开启 `loading="lazy"`，同时统一设置 `aspect-ratio` 容器占位。

<details>
<summary>参考要点</summary>
首屏关键图保持 eager；占位容器与原图同宽高比，加载失败态不能改变布局高度。
</details>

- 懒加载不是简单给所有图片加 `loading=lazy`。 首屏主图和 LCP 图片应优先加载并预加载，视口下方图片再懒加载；图片必须写 `width`/`height` 或 `aspect-ratio`，否则图片加载前后会把文字挤走，造成 CLS。
- 占位骨架要与最终尺寸一致，不能用一张高度不同的占位图；字体切换也要预留 `font-display` 策略，避免标题从 fallback 跳到自定义字体时大幅位移。 轮播、广告位和表情组件要有固定最小高度。

- 验证时在慢网和快网下分别刷新，观察 LCP 元素是否被延后、CLS 是否来自图片、广告、弹窗或字体。 不要用 `position:absolute` 把内容移出文档流假装布局稳定，这会让用户点击错位或读屏顺序混乱。 对懒加载列表的滚动定位、打印、搜索和屏幕阅读器要确认仍能访问全部内容。
- 验收产出是 LCP 图片清单、尺寸/占位规则、CLS 来源记录和优化前后指标；错误做法是“全站 lazy”导致首屏主图也等进入视口才加载。
### 第 11 课：字体子集、`font-display` 与字体重排`【核心必学】`

| `font-display` 策略 | 行为 | 优势 | 风险 |
| :--- | :--- | :--- | :--- |
| `swap` | 立即显示 fallback，字体下好后替换 | 尽早可见文字，利好 FCP | 字宽不同易引起 CLS 闪跳 |
| `optional` | 极短阻塞后若未就绪则本次全程用 fallback | 几乎零 CLS | 首次访问未必看到品牌字体 |
| `fallback` | 短阻塞 + 有限等待切换窗口 | 折中平衡 | 慢网仍可能回退系统字 |

中文字体全量包往往达数 MB，优先使用系统字体栈或按页面用字做子集裁剪并核查字体商业授权。

<details>
<summary>参考要点</summary>
字体优化同时影响阻塞、缓存与重排；预加载仅限于首屏必要字体与实际使用字重。
</details>

### 第 12 课：代码分割、Tree Shaking 与首屏入口`【核心必学】`

结合 Bundle Analyzer 与 Chrome DevTools **Coverage（覆盖率）** 面板，定位首屏未执行的巨型依赖（如富文本编辑器、Excel 导出、图表库），改为动态 `import()` 按需拆分，同时在 UI 层面处理加载中、超时与失败重试状态。

<details>
<summary>参考要点</summary>
按用户到达路径拆包，保持共享依赖稳定；动态导入须处理加载中、失败与重试，避免永久空白。
</details>

- 代码分割和 Tree Shaking 的目标是让首屏只下载真正要执行的代码。 先看构建产物的 bundle 分析，区分路由级大块、重复依赖、未使用导出、全量图标/语言包和只在点击后才用的编辑器/图表；路由用动态 `import()`，第三方组件按需引入，CommonJS 和副作用声明要配置正确，否则压缩器不敢删除未用代码。
- 不要为了拆包把首屏关键路径拆成几十个小请求，HTTP/2 下仍要考虑连接开销和执行顺序。

- 首屏入口要能解释“哪块代码阻塞了首次交互”：用 source map 或构建统计找出最大模块，检查是否存在整库引入、polyfill 过宽、开发代码进生产、CSS-in-JS 生成过多样式。 优化后验证缓存命中、预加载策略和慢 3G 下的 FCP/LCP，不要只报 bundle 体积下降。
- Tree Shaking 依赖 ESM 与无副作用标记，动态属性访问、副作用 CSS 导入和 Babel 转 CommonJS 都可能让它失效。 验收时列出拆分前后各路由体积、首屏请求链和最值得继续拆的一块。
## 阶段三：进阶 · 主线程、渲染与交互（第 13–18 课）

### 第 13 课：长任务拆分与 `scheduler.yield``【核心必学】`

单次执行超过 **50ms** 的 JS 任务会被标记为 **Long Task（长任务）**，期间用户输入事件无法被响应。通过分片并在批次间隙主动让出主线程，即可让浏览器先处理点击与重绘：

```javascript
// 带兼容回退的协作式让出主线程函数
function yieldToMain() {
  if ('scheduler' in globalThis && typeof globalThis.scheduler.yield === 'function') {
    return globalThis.scheduler.yield();
  }
  return new Promise((resolve) => setTimeout(resolve, 0));
}

async function processInChunks(items, workerFn, chunkSize = 200, signal) {
  for (let i = 0; i < items.length; i += chunkSize) {
    if (signal?.aborted) return; // 支持用户取消过期任务
    const end = Math.min(i + chunkSize, items.length);
    for (let j = i; j < end; j += 1) {
      workerFn(items[j], j);
    }
    await yieldToMain();
  }
}
```

<details>
<summary>参考要点</summary>
让出主线程须保存进度、支持取消并设定合理块大小；特性不可用时回退异步任务。
</details>

### 第 14 课：Worker 卸载计算与传输成本`【核心必学】`

大 JSON 解析、图像像素运算、CSV 生成可迁入 Web Worker。注意 `postMessage` 默认执行结构化克隆拷贝，数据量过大时可传 `Transferable`（如 `ArrayBuffer`）零拷贝转移所有权。组件销毁时调用 `worker.terminate()` 释放线程内存。

```javascript
// 主线程传递可转移 ArrayBuffer（传递后主线程 buffer.byteLength 变为 0）
const worker = new Worker(new URL('./sort.worker.js', import.meta.url), { type: 'module' });
const floatBuf = new Float64Array(100000);
worker.postMessage({ taskId: 1, buffer: floatBuf.buffer }, [floatBuf.buffer]);
```

<details>
<summary>参考要点</summary>
Worker 改善主线程响应而非必然降低总 CPU；须实测序列化/传输成本并实现任务 ID、取消与销毁。
</details>

### 第 15 课：虚拟滚动：只渲染可视窗口`【核心必学】`

当列表达到数千至数万行时，一次性挂载全部 DOM 会严重拖慢样式计算与布局。定高虚拟列表核心公式极简：

```javascript
// 计算可视窗口起止索引（上下各预留 overscan 条缓冲行防快速滚动白屏）
function getVisibleRange({ scrollTop, containerHeight, itemHeight, totalCount, overscan = 4 }) {
  const start = Math.max(0, Math.floor(scrollTop / itemHeight) - overscan);
  const visibleCount = Math.ceil(containerHeight / itemHeight);
  const end = Math.min(totalCount, start + visibleCount + overscan * 2);
  const offsetY = start * itemHeight;
  const totalHeight = totalCount * itemHeight;
  return { start, end, offsetY, totalHeight };
}
```

> 图解占位 `P-198`：万条数据仅渲染可视窗口 DOM 的虚拟滚动原理图。目标文件 `assets/illustrations/frontend-perf-core-web-vitals/02-virtual-list-windowing.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

<details>
<summary>参考要点</summary>
窗口化依赖稳定几何与定位；动态高度测量缓存、键盘焦点保持与读屏总项数反馈是核心边界。
</details>

### 第 16 课：React 与 Vue 重复渲染精准定位`【核心必学】`

- 先通过 React Profiler / Vue DevTools 确认“哪个组件因为哪个状态频繁重渲染且确实昂贵”，再针对性优化：**状态就近下沉**（将输入框状态移出大列表父组件）通常比盲目包裹 `React.memo` / `useMemo` 更简单有效；每次渲染新建匿名对象或内联函数传给已 `memo` 子组件会导致浅比较失效，反而增加额外开销。

<details>
<summary>参考要点</summary>
先消除错误状态依赖与宽范围更新；缓存仅用于昂贵且引用稳定的子树，并以提交记录验证收益。
</details>

- React/Vue 重复渲染要先用 Profiler 和提交记录定位，再改代码。 常见原因包括父组件每次渲染都创建新对象/函数传给子组件、列表使用不稳定 key、全局状态更新导致整棵树订阅、未拆分上下文、derived state 重复计算和在渲染过程中做重计算。
- React 可用 DevTools Profiler 看哪些组件提交、为什么渲染，Vue 可用性能面板/`onRenderTracked` 看依赖追踪；不要凭感觉到处包 `memo`，先证明渲染确实造成卡顿。

- 优化手段要针对瓶颈：把状态下沉到真正使用的子组件，稳定 key 和回调，缓存昂贵计算，虚拟化长列表，拆分 Context，避免大表单每次输入都重绘整页；对慢组件用 `memo`/`useMemo` 但以 Profiler 前后对比为准。 注意优化本身有成本，缓存过多反而增加内存和复杂度。
- 验收时给出一次交互的渲染次数、耗时和提交组件列表，证明改动减少了无效工作，同时检查没有破坏表单、焦点和动画。 错误做法是把“用了 memo”当作性能结论。
### 第 17 课：请求瀑布、数据缓存与交互预取`【核心必学】`

交互后按“配置 → 权限 → 列表 → 详情”串行 `await` 会叠加多段网络往返延迟。无依赖请求改用 `Promise.allSettled([...])` 并行发起，并做好请求去重、AbortController 取消过期请求与带用户身份维度的缓存键（防止切换账号后串数据）。

<details>
<summary>参考要点</summary>
减少瀑布靠并行与合理合并；缓存键须包含租户/用户权限维度，严禁预取未授权敏感数据。
</details>

- 请求瀑布要看“谁在等谁”，而不是只看接口单次耗时。 打开 Network 的水瀑流，检查 HTML/CSS/JS 的依赖链、首屏 API 是否被脚本阻塞、串行请求能否并行、重复请求是否可合并、慢接口能否缓存或分页。
- 缓存策略按资源类型分：静态资源带内容哈希长缓存，HTML 短缓存或协商缓存，API 用明确的 `ETag`/`Cache-Control` 和业务缓存，不要把用户私有数据放进公共 CDN。 预取只用于高概率下一步操作，避免一进首页就预取所有路由和图片。

- 定位时记录请求优先级、发起者、开始/等待/下载各阶段和是否命中缓存；对慢 API 检查服务端耗时、网络 TTFB 和客户端解析。 把首屏必需请求做成并行或合并，非关键请求延后；对搜索和列表做防抖/取消，避免用户连续输入发出过期响应。 优化后验证真实用户 p75 和局域网/移动网络两种场景，防止缓存只在本地命中。
- 验收产出是请求清单：URL、触发者、优先级、是否阻塞、缓存策略、优化动作和前后对比。
### 第 18 课：输入响应、乐观更新与反馈节奏`【核心必学】`

搜索输入框合理防抖（`debounce`）并配 `AbortController` 防止慢回来的旧响应覆盖新关键词结果。点赞/收藏等幂等动作可使用乐观更新先改变 UI，但必须保留原状态快照并在接口失败时诚实回滚与提示。

<details>
<summary>参考要点</summary>
反馈先确认收到用户动作，再诚实展示处理状态与失败回滚；使用请求序号或取消令牌防竞态覆盖。
</details>

- 输入响应看 INP，不是只看页面打开速度。 用户点击按钮、输入搜索词或切换标签后，如果主线程被大计算、同步布局或长任务占住，界面就会“点了没反应”。 优化顺序是先让视觉反馈立即出现：按钮进入 pending 状态、禁用重复提交、显示骨架或进度；然后把非关键工作拆成小任务或移到 Web Worker，把大列表渲染虚拟化。
- 乐观更新可以提升体验，但必须能在服务端失败时回滚，并区分“界面已改”和“服务端已确认”。

- 用 Performance 录制一次真实交互，找出超过 50ms 的长任务、强制同步布局和多余渲染；检查事件处理是否重复绑定，动画是否在主线程做布局属性变化。 对网络请求做超时、取消和重试上限，失败时给出可恢复提示，不要按钮永久转圈。
- 验收时记录交互到下一帧的延迟、请求成功/失败两条路径和回滚表现；错误做法是“乐观更新后不处理失败”，或为了速度把所有操作都异步化却不给用户任何反馈。 还要在低端机和键盘操作下复测，确认禁用状态不会阻断辅助技术。
## 阶段四：深入 · 缓存、离线与生产监控（第 19–24 课）

### 第 19 课：HTTP `Cache-Control` 强缓存与协商缓存`【核心必学】`

| 资源类型 | 推荐 `Cache-Control` 响应头 | 行为解释 |
| :--- | :--- | :--- |
| 带哈希静态资源（JS/CSS/图/字体） | `public, max-age=31536000, immutable` | 强缓存 1 年，内容变更即换 URL |
| 入口 HTML（`index.html`） | `no-cache` | **仍可缓存**，但每次复用前向服务端协商验证（ETag/304） |
| 含用户隐私的 API 响应 | `private, no-store` | 禁止浏览器与任何共享 CDN 落盘缓存 |
| 公共低频变更字典接口 | `public, max-age=60, s-maxage=300` | 浏览器缓 60s，CDN 边缘缓 300s |

**高频误区**：`no-cache` 不等于“不缓存”，`no-store` 才是完全禁止存储。

<details>
<summary>参考要点</summary>
静态指纹长缓存，入口 HTML 可控新鲜，私有数据禁止共享缓存；正确区分 no-cache 与 no-store。
</details>

### 第 20 课：CDN、压缩、边缘缓存与缓存键`【核心必学】`

开启 Brotli（`br`，静态文本压缩率通常优于 gzip）与 gzip 兜底。设计 CDN 缓存键时须覆盖 `Accept-Encoding`、语言与租户等真实内容变体；私有带 `Authorization` 的接口严禁进入公共缓存键，防止跨用户数据泄露事故。

<details>
<summary>参考要点</summary>
缓存键覆盖内容变体与身份边界；公共静态按 hash 长期缓存，私有内容默认禁止共享缓存。
</details>

- CDN、压缩和边缘缓存解决的是“离用户近一点、传得小一点、少回源一次”。 静态资源用内容哈希文件名并设置长期 `Cache-Control`，HTML 和 API 根据敏感性设置短缓存或 `no-store`；开启 Brotli/Gzip，图片按尺寸和格式生成响应式版本，避免一张 4K 图塞进手机卡片。
- CDN 缓存键要包含会影响内容的维度：主机、路径、查询参数白名单、语言/地区（若按区域变化）和认证状态，不能把带用户 Token 的响应缓存给所有人。

- 上 CDN 后要验证缓存命中率、回源量、TTFB、地域差异和发布后的缓存刷新。 发布新版本时文件名或查询参数必须变化，HTML 不应长缓存到用户永远拿到旧入口；对个性化 API 用私有缓存或边缘计算时要确认租户隔离和鉴权。 错误做法是给 `/api/*` 统一加一年缓存，导致用户看到别人的数据或永远不更新。
- 验收产出是一张缓存策略表：资源、缓存头、缓存键、TTL、刷新方式、隐私级别和验证结果。 对多级缓存要确认删除或更新时能按标签失效，避免旧内容在边缘长期残留。
### 第 21 课：Service Worker 生命周期与缓存策略`【核心必学】`

```javascript
// sw.js：最小版本化缓存与三种策略示意
const CACHE_NAME = 'app-shell-v2';
const PRECACHE_URLS = ['/', '/index.html', '/offline.html'];

self.addEventListener('install', (event) => {
  event.waitUntil(caches.open(CACHE_NAME).then((cache) => cache.addAll(PRECACHE_URLS)));
});

self.addEventListener('activate', (event) => {
  // 激活时清理历史旧版本缓存，防止磁盘膨胀
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))
    )
  );
});

self.addEventListener('fetch', (event) => {
  const { request } = event;
  if (request.method !== 'GET') return;
  if (request.mode === 'navigate') {
    // HTML 导航优先走网络，断网时回退离线页
    event.respondWith(fetch(request).catch(() => caches.match('/offline.html')));
    return;
  }
  // 仅同源静态资源使用 Cache First 示例，严禁盲目缓存敏感私有 API
  const url = new URL(request.url);
  if (url.origin === self.location.origin && url.pathname.startsWith('/assets/')) {
    event.respondWith(
      caches.match(request).then((hit) => hit || fetch(request).then((res) => {
        if (res.ok) {
          const clone = res.clone();
          caches.open(CACHE_NAME).then((c) => c.put(request, clone));
        }
        return res;
      }))
    );
  }
});
```

> 图解占位 `P-199`：内存缓存→Service Worker→磁盘缓存→CDN→源站请求流向。目标文件 `assets/illustrations/frontend-perf-core-web-vitals/03-http-cache-sw-flow.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

<details>
<summary>参考要点</summary>
不同资源采用不同策略；缓存键须含版本且排除私有接口，谨慎控制 `skipWaiting` 以防新旧资源混用。
</details>

### 第 22 课：PWA 离线、安装与更新防白屏`【核心必学】`

在 `install` 完成后不要盲目强行 `self.skipWaiting()` 接管已打开的旧标签页——否则旧 HTML 点击路由动态加载已从新服务器删除的旧 chunk 会触发白屏。稳妥做法是检测到 `waiting` 状态后弹窗提示“发现新版本，点击刷新”，由用户安全重载。

<details>
<summary>参考要点</summary>
离线可用不等于离线一切；更新须协调 HTML/JS/缓存版本，先提示安全刷新并保留用户草稿。
</details>

- PWA 的离线、安装和更新能力要围绕“数据不丢、升级不白屏”设计。 Service Worker 先缓存应用壳和关键静态资源，再按策略缓存 API：只读列表可缓存优先或 stale-while-revalidate，写操作必须走网络并带幂等键，离线时把待提交内容放入队列并明确提示尚未同步。
- 更新时使用版本化缓存，新 Service Worker 安装后不要立刻强制刷新正在填表的页面，应先提示“有新版本，保存后更新”，并清理旧缓存避免存储膨胀。

- 测试要覆盖首次访问、二次离线启动、断网提交、恢复网络、版本升级、缓存清理和安装到桌面后的启动路径。 重点检查白屏：新 Worker 激活时旧页面请求的资源是否还在缓存，哈希文件是否被误删，离线页是否能回到可用入口。
- 验收时在 DevTools 的 Application 面板看缓存版本、激活状态和网络请求；错误做法是 `skipWaiting` 后无条件 `location.reload()` 导致用户表单丢失，或把用户隐私 API 响应缓存进公共缓存。 还要模拟存储配额不足和用户手动清缓存，确认应用能重新下载而不是永久卡在离线壳。
### 第 23 课：性能预算、CI 门禁与 Lighthouse 配置`【核心必学】`

```json
// lighthouserc.json：CI 性能预算基线示例（阈值按实际业务路由校准）
{
  "ci": {
    "assert": {
      "assertions": {
        "largest-contentful-paint": ["error", { "maxNumericValue": 2500 }],
        "cumulative-layout-shift": ["error", { "maxNumericValue": 0.1 }],
        "resource-summary:script:size": ["warn", { "maxNumericValue": 250000 }],
        "resource-summary:image:size": ["warn", { "maxNumericValue": 500000 }]
      }
    }
  }
}
```

<details>
<summary>参考要点</summary>
预算同时覆盖资源体积与体验指标；区分阻断（error）、告警（warn）与趋势追踪，减少噪声误报。
</details>

### 第 24 课：线上监控、SourceMap 与白屏自救`【核心必学】`

**安全红线**：SourceMap 只能通过 CI 私密上传至错误监控平台，**严禁将 `.map` 部署到公网目录**（防止泄露完整源码与内部接口结构）。CI 上传密钥须保存在平台 Secrets 中，禁入 Git 仓库。

```javascript
// 简化白屏检测：load 后延迟核查根节点是否存在有效渲染子元素
window.addEventListener('load', () => {
  window.setTimeout(() => {
    const root = document.getElementById('root');
    if (root && root.children.length === 0) {
      reportMetric('WHITE_SCREEN', 1);
      // 展示静态恢复提示并避免无限自动刷新循环
    }
  }, 3000);
});
```

<details>
<summary>参考要点</summary>
监控先保护隐私和版本可追溯；SourceMap 不上公网，白屏兜底不能无限刷新循环。
</details>

## 阶段五：精通 · 系统治理与优化实战（第 25–30 课）

### 第 25 课：内存、GC 与性能长尾`【核心必学】`

- 在 Chrome DevTools Memory 中采用**三快照法**排查泄漏：打开页面拍快照 1 → 重复进入退出目标视图 5 次拍快照 2 → 手动触发 GC 后拍快照 3，重点对比快照 3 中持续增长的 `Detached HTMLDivElement` 与未注销的定时器/事件监听器/ECharts/WebGL 实例。

<details>
<summary>参考要点</summary>
先确认重复操作后的净增长趋势与保留路径；组件卸载时成对清理监听、定时器与第三方实例。
</details>

- 内存和 GC 长尾常被平均值掩盖。 用 Performance/Memory 面板看 JS 堆随时间变化、GC 事件、DOM 节点数和事件监听器数量；长时间运行的单页应用如果每切换页面都增长，可能是定时器、全局事件、WebSocket、订阅、闭包或缓存没有释放。
- 对大型列表、图片和图表检查是否持有已卸载组件引用；对第三方脚本看是否持续创建定时器和对象。 不要只看一次 snapshot 的总量，要比较多次操作后的基线并找 retained size 最大的对象。

- 修复时让生命周期成对：组件挂载时订阅、卸载时退订；定时器、动画帧和网络请求可取消；缓存设上限和淘汰策略；大对象用完后断开引用，避免把整份接口响应挂在全局。 GC 长尾导致交互卡顿时，减少短生命周期大对象分配、拆分长任务和避免频繁创建大数组，比盲目调大堆更有效。
- 验收时记录操作前后的堆、DOM 节点、监听器和 GC 暂停，证明多次循环后回到稳定范围，且功能没有因为清理过早而失效。
### 第 26 课：高性能动画与帧预算`【核心必学】`

60fps 下每帧总时间预算约 `16.7ms`，扣除浏览器自身合成与系统调度后，JS 执行窗口通常不足 `10ms`；120Hz 高刷屏预算减半。动画优先使用 `transform` 与 `opacity`，仅在确实发生动画期间短期声明 `will-change`，结束后立即移除以免过多合成层耗尽移动端显存。

<details>
<summary>参考要点</summary>
帧预算属于从输入到呈现的整条链；避免长期无节制挂载 `will-change` 造成 GPU 内存膨胀。
</details>

- 高性能动画的预算是 60fps 每帧约 16.7ms，扣掉浏览器合成和脚本时间，留给主线程的工作通常只有几毫秒。 优先改 `transform` 和 `opacity`，避免每帧改 `top/left/width/height` 触发布局；用 `will-change` 只在确实需要时短暂提示合成层，滥用会增加显存。
- 滚动监听用 `requestAnimationFrame` 或 IntersectionObserver，动画用 CSS/WAAPI 能交给合成器就不要在 JS 里逐帧算；复杂粒子或大量元素考虑 Canvas/WebGL/OffscreenCanvas。

- 用 Performance 面板录制动画，查看帧率、长任务、布局/绘制次数和掉帧位置；在低端移动设备上测，不只看桌面浏览器。 隐藏标签页时暂停动画和定时器，减少后台耗电；尊重 `prefers-reduced-motion`，给对动效敏感的用户无动画路径。
- 验收产出是帧预算表和一段性能 trace：每帧脚本/样式/布局/绘制耗时、掉帧点、设备、优化前后对比。 错误做法是用 `setInterval(16)` 驱动复杂 JS 动画，或在滚动回调里同步读取布局。
### 第 27 课：第三方脚本、标签管理与供应链预算`【核心必学】`

统计埋点、客服浮窗与广告脚本常带来额外 DNS 连接、主线程阻塞及供应链投毒风险。接入前须明确所有者、数据采集范围、隐私同意控制、CSP 与 SRI（子资源完整性）校验，并将非关键脚本延迟到空闲时段加载。

<details>
<summary>参考要点</summary>
第三方脚本是业务、安全与供应链决策；限域、限权限、按同意加载并计入统一性能预算。
</details>

- 第三方脚本是首屏性能的最大不确定项：客服、统计、广告、A/B 实验、地图和支付 SDK 都可能阻塞主线程、占用网络或改变页面。
- 先列清单：谁引入、在哪个环境、何时加载、是否首屏必需、失败会怎样、数据发到哪里；用 `async/defer`、延迟到交互后或空闲时加载，给超时和失败降级，不要把验证码/支付等关键依赖异步到用户点击时才加载。 标签管理器中的触发器要审查，避免一个营销活动把十几个脚本加到所有页面。

- 供应链预算要可量化：每个脚本的体积、请求数、主线程耗时、隐私域和版本更新都要登记；设置性能预算，超出时在 CI 或监控里报警。 使用 SRI 校验静态脚本完整性，固定版本并定期升级，禁止从不明 CDN 加载未知脚本；对第三方脚本做 CSP 限制和故障隔离，避免一个挂掉拖垮全站。
- 验收时用 Network/Performance 对比加载前后的 LCP/TBT/长任务，并在断网或第三方超时时验证页面仍能完成核心操作。 错误做法是“营销要加就加”，从不算总账。
### 第 28 课：A/B 实验、灰度与真实用户指标`【核心必学】`

性能优化上线同样需灰度验证（如 5% → 25% → 100%），同时监控主指标（LCP/INP/CLS）与业务护栏指标（错误率、转化率、白屏率）。预先约定样本量、停止阈值与回滚开关，避免长期保留双份实验代码拖慢加载。

<details>
<summary>参考要点</summary>
先定义假设、主指标与护栏指标再灰度；优化不能掩盖错误率上升或可访问性退化。
</details>

- 性能 A/B 实验要保证“只改变一个变量、样本足够、指标真实”。 先把页面流量随机分为对照组和实验组，确保同一用户不会来回切版本；改动可能是图片格式、缓存策略、脚本延迟或布局，不要同时改五项还归因给其中一项。
- 核心指标看真实用户 p75 LCP/INP/CLS、跳出、转化和错误率，并设置最小样本和实验周期，避免早上线两小时就宣布胜出。 分群看设备、网络、地区和登录态，防止总体平均掩盖低端机退化。

- 灰度发布先给小比例技术用户，观察错误率、白屏、接口失败和性能分位，再逐级扩大；随时保留一键回滚和实验开关。 埋点要校验口径和采样，客户端上报失败不能把结果带偏；数据隐私要遵守授权和最小化。 验收产出是实验记录：假设、变量、分流、样本量、指标、分群、结论和是否全量。
- 错误做法是只看平均值或同一批用户反复曝光导致学习效应；合格做法是能说明改进对谁有效、是否伤害了低端设备、下一步是否继续。 样本不足时不要急着宣布胜出，应延长观察或扩大分流。
### 第 29 课：性能文化、容量评审与知识沉淀`【核心必学】`

将性能预算前置至需求与技术评审阶段，每次重大回退记录：现象影响面、页面与版本、RUM 与实验室证据、根因链、止血回滚与防回归门禁负责人。

<details>
<summary>参考要点</summary>
长效机制靠可观测、预算门禁、所有权与复盘闭环，而非依赖个人临时突击。
</details>

- 性能文化不是某个季度做一次优化，而是把“预算和证据”放进日常流程。 为每个核心页面设性能预算：首屏 JS 体积、LCP、INP、CLS、图片数量和第三方脚本数；新功能评审时评估它增加多少请求、多少主线程工作和多少数据，发布前用同一设备和网络做基线对比。
- 监控看真实用户 p75/p95，分版本、机型、网络和地区；超过预算触发告警或阻断高影响发布，而不是等到用户投诉。

- 知识沉淀要写成可复用资产：每个优化记录问题、测量方法、根因、改动、前后数据、未测边界和回退方案；常见坑整理成检查清单和代码模板，例如图片尺寸、字体预加载、脚本延迟、缓存键模板。 定期做容量评审：大促、版本升级、第三方变更和主流程改版前，先估算流量和资源增量，再决定是否扩容或降级。
- 错误做法是“性能是前端自己的事”或只保存一张优化后的总分截图；合格做法是产品、设计、后端、QA 都能看懂预算，知道哪些改动需要重新测量。 预算超限时要有明确豁免人与补测日期，不能静默放行。
### 第 30 课：综合优化实战：从 4 秒 LCP 到稳定体验`【核心必学】`

场景：内容电商首页 TTFB 慢、LCP 主图被脚本挤占、品牌字体跳动 CLS、筛选 INP 卡顿、Service Worker 发版后旧 HTML 引新 chunk 白屏。**小步迭代六步顺序**：
1. **先建基线**：按页面与设备记录优化前 RUM p75 与 DevTools 瀑布截图；
2. **治理 TTFB**：服务端慢查询加索引与边缘缓存；
3. **重排关键路径**：主图去 `lazy`、补 `fetchpriority="high"` 与 `srcset`/AVIF，非关键脚本 `defer`；
4. **消除 CLS**：固定图片/banner `aspect-ratio` 与字体 fallback 度量匹配；
5. **修复 INP**：筛选计算分片/Worker 卸载并接虚拟列表；
6. **修复 SW 更新**：取消强行 `skipWaiting`，改为检测 `waiting` 后引导刷新，逐项留可回滚提交并观察灰度字段数据。

<details>
<summary>参考要点</summary>
按影响面从大到小一次改一类并设护栏；服务端、资源、主线程和缓存协同，最终以真实字段与错误率确认。
</details>

> **配套实战工程**：[taskhub-fullstack](../../projects/taskhub-fullstack/README.md) 可直接运行。建议动手：测离线首页首屏、交互响应和静态资源传输预算。

#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：运行一个离线性能预算检查器，提前拦截超大首屏图、无尺寸图片、阻塞脚本和过重 JS，再给出移动端 Lighthouse 的复测命令与判定门槛。

**Lv1｜零基础最小版**

**要求**：Node.js 24+。先建目录：

```powershell
mkdir shop-home-perf
cd shop-home-perf
```

保存为 `budget-check.ts`，脚本把首屏 HTML 与产物体积放在同一张预算表里，任何一项超标即失败退出：

```ts
interface AssetBudget {
  name: string;
  url: string;
  kib: number;
  limitKib: number;
  kind: "js" | "css" | "hero";
}

const html = `<!doctype html>
<html lang="zh-CN">
<head>
  <link rel="preload" as="image" href="/hero.webp" fetchpriority="high">
  <link rel="stylesheet" href="/app.css">
  <script src="/app.js" defer></script>
</head>
<body>
  <main><h1>周末家居季</h1><img src="/hero.webp" width="960" height="540" alt="客厅沙发"></main>
</body>
</html>`;

const assets: AssetBudget[] = [ // 预算按 KiB 固化到代码，CI 比较的是同一口径
  { name: "hero", url: "/hero.webp", kib: 148, limitKib: 180, kind: "hero" },
  { name: "main-js", url: "/app.js", kib: 112, limitKib: 120, kind: "js" },
  { name: "main-css", url: "/app.css", kib: 38, limitKib: 60, kind: "css" },
];

const baseChecks = [
  { name: "LCP 图有 preload", pass: html.includes('rel="preload" as="image"') },
  { name: "LCP 图优先抓取", pass: html.includes('fetchpriority="high"') },
  { name: "首屏图写宽高", pass: /<img[^>]+width="960"[^>]+height="540"/.test(html) },
  { name: "脚本延迟执行", pass: /<script[^>]+src="\/app\.js"[^>]+defer/.test(html) },
];
const checks = baseChecks.concat(assets.map((asset) => ({
    name: `${asset.name} <= ${asset.limitKib} KiB`,
    pass: asset.kib <= asset.limitKib,
  })));

for (const asset of assets) {
  console.log(`${asset.name}: ${asset.kib.toFixed(1)} KiB / ${asset.limitKib} KiB`);
}
for (const check of checks) {
  console.log(`${check.pass ? "PASS" : "FAIL"} ${check.name}`);
}
const failed = checks.filter((check) => !check.pass); // 汇总所有失败项后再退出，便于一次看清全部超标资源
if (failed.length > 0) { // 任一性能门槛失败都返回非零退出码，防止带病发布
  console.error(`BUDGET FAIL: ${failed.length} 项超标`);
  process.exitCode = 1;
} else {
  console.log(`BUDGET PASS: ${checks.length}/${checks.length}`);
}
```

**运行**：

```powershell
node budget-check.ts
```

**预期输出**：

```text
hero: 148.0 KiB / 180 KiB
main-js: 112.0 KiB / 120 KiB
main-css: 38.0 KiB / 60 KiB
PASS LCP 图有 preload
PASS LCP 图优先抓取
PASS 首屏图写宽高
PASS 脚本延迟执行
PASS hero <= 180 KiB
PASS main-js <= 120 KiB
PASS main-css <= 60 KiB
BUDGET PASS: 7/7
```

**真实报错**：删掉预处理图片后把 420 KiB PNG 直接放进首屏，检查器会输出 `FAIL hero <= 180 KiB` 与 `BUDGET FAIL: 1 项超标` 并以退出码 1 阻断流水线。原因是 HTML 里只写 `loading="lazy"` 并不会缩小已下载字节；**修法**：首屏主图改 WebP/AVIF、按断点生成 `srcset`、加 `preload` 与宽高，首屏以下图片才用 `loading="lazy"`。

**Lv2｜进阶升级**

**目录**（把构建、门禁和报告分开，避免“优化一次靠记忆”）：

```text
shop-home-perf/
├── src/hero/
├── scripts/perf-budget.mjs
├── budget.config.json
├── reports/lighthouse-mobile.json
└── docs/perf-playbook.md
```

在 `scripts/perf-budget.mjs` 中改为读取真实产物体积与阈值。下面的增量代码可直接放在 Node 脚本顶部，缺少报告文件时给出可操作提示：

```javascript
import { readFile, stat } from "node:fs/promises";
import path from "node:path";

const config = JSON.parse(await readFile("budget.config.json", "utf8")); // 预算从配置文件读取，调整阈值不必改门禁脚本
const report = JSON.parse(await readFile("reports/lighthouse-mobile.json", "utf8"));
const assetRows = [];

for (const [file, maxKib] of Object.entries(config.files)) {
  const info = await stat(path.join("dist", file));
  const kib = Number((info.size / 1024).toFixed(1));
  assetRows.push({ file, kib, maxKib, pass: kib <= maxKib });
}

const metrics = { // 把实验室报告统一映射为 LCP、CLS、INP 三个稳定字段
  lcpMs: report.audits["largest-contentful-paint"].numericValue,
  cls: report.audits["cumulative-layout-shift"].numericValue,
  inpMs: report.audits["interaction-to-next-paint"]?.numericValue ?? Number.POSITIVE_INFINITY,
};
const vitalPass =
  metrics.lcpMs < 2500 && metrics.cls < 0.1 && metrics.inpMs < 200; // 同时卡住加载、视觉稳定和交互延迟，避免只优化单一分数
const sizePass = assetRows.every((row) => row.pass);

console.table(assetRows);
console.log(JSON.stringify({ metrics, vitalPass, sizePass }));
if (!vitalPass || !sizePass) process.exit(1); // 体验指标或资源体积任一超限都阻断流水线
```

把浏览器 Lighthouse 的移动端 JSON 保存到 `reports/lighthouse-mobile.json`；CI 不猜分数，直接读取 `LCP/CLS/INP` 的三个指标。`budget.config.json` 固定 `hero.webp`、`app.js`、`app.css` 上限，任何新依赖超限必须先说明收益。

**Lv3｜准上线加固**

- 用 `.env.example` 只放公开分析域名与开关，Edge/CDN 密钥走部署平台密文；`.gitignore` 排除真实报告中的 Cookie、用户 URL 查询串和本地证书。
- 每次测量携带 `release_id` 与 `request_id`，性能日志记录地区、网络档位、LCP 元素选择器、资源耗时；日志脱敏 URL 参数，用 `/healthz` 检查静态站可用性。
- 请求设连接与资源超时，PWA 预缓存采用带版本号的 cache name；更新 Service Worker 时不缓存 `POST`，失败时回到上一条完整发布，避免新旧资源混用。
- 首屏只加载必要 JS，第三方脚本延迟并在 CSP 中限制来源；不把用户输入拼进内联事件，面包屑和筛选参数做长度校验与转义，缓存响应禁止包含个性化隐私数据。
- CI 强制执行预算脚本与移动端 Lighthouse 3 次取样，固定 Node、Lighthouse 与浏览器版本；记录基准提交和预算阈值，超阈即失败，静态资源按内容哈希发布并支持一键回滚。
- **验收 1**：移动端 3 次模拟 4G 测量中位数达到 `LCP < 2.5s`、`CLS < 0.1`、`INP < 200ms`，报告与预算脚本结论一致。**验收 2**：人为把首屏图增至 420 KiB 或引入一个阻塞脚本后 CI 必失败；修复后预算重新变绿且首屏图片尺寸不跳动。
- **简历**：为电商首页建立 Core Web Vitals 预算门禁与移动端回归流程，将 LCP 从 4.1s 降到 2.2s、CLS 从 0.18 降到 0.04，并把超预算资源拦截左移到合并请求阶段。

### 附录：速查表与自查清单（合并）

#### 附录 A：性能预算与优化优先级矩阵

| 层 | 关键问题 | 先看证据 | 常见首选动作 | 护栏 |
| --- | --- | --- | --- | --- |
| 网络/边缘 | TTFB、连接、压缩、缓存命中 | 瀑布图、RUM 分页 | CDN、缓存、数据聚合 | 私有数据不串缓存 |
| 关键资源 | LCP 图/字体/CSS 发现晚 | LCP 元素与请求链 | preload、srcset、关键 CSS | 不抢带宽、不懒加载主图 |
| 主线程 | 长任务与输入排队 | Performance、Interactions | 分片、Worker、缩小渲染范围 | 可取消、进度、失败恢复 |
| 渲染 | 重排、绘制、图层过量 | Layout/Paint/Composite | 尺寸占位、合成属性、降图层 | 可访问性与焦点稳定 |
| 请求调度 | 交互后串行瀑布 | Network、组件轨迹 | 合理并行、去重、取消 | 缓存键与权限边界 |
| 离线缓存 | 旧壳配新资源、离线失败 | SW 生命周期与缓存版本 | 版本化策略与安全更新 | 可回滚、不无限刷新 |

#### 附录 B：常见性能故障排查表

| 症状 | 高发根因 | 排查手段 | 修复方案 |
| :--- | :--- | :--- | :--- |
| LCP 迟迟不出现 | 首屏主图加了 `loading="lazy"` 或由 JS 晚请求 | Network 瀑布图发起时间 | 移除 `lazy`，静态直出并加 `fetchpriority="high"` |
| 页面滚动/加载时内容跳动 | 图片缺宽高、顶部异步插入 banner、字体 swap | Performance Layout Shifts 轨 | 锁定 `aspect-ratio`、预留占位、配 `size-adjust` |
| 点击按钮延迟超 300ms | 长任务阻塞主线程或整页重排 | Performance 录制找红色 Long Task | 拆片/Worker 卸载，缩小 DOM 与状态影响面 |
| 发版后部分用户白屏报错 404 | 旧 HTML 引用已被清理的旧 chunk 或 SW 错配 | Console 404 路径与 SW 状态 | HTML `no-cache`，SW 提示刷新不强接管 |
| 切换账号看到上一用户数据 | API 响应误设 `public` 被共享缓存命中 | 检查响应头 `Cache-Control` | 改为 `private, no-store`，缓存键加用户维度 |

### 附录 C：14 道折叠自测

<details>
<summary>1. Lighthouse 高分能否证明线上达标？</summary>
不能，它只是固定实验室证据；真实体验须看 RUM 按页面、设备划分的 p75 分布。
</details>
<details>
<summary>2. LCP 总是最早出现的大图吗？</summary>
不一定，是加载过程中最终成为候选的最大内容元素；候选变化和发现时机都要核查。
</details>
<details>
<summary>3. INP 包含下一帧渲染延迟吗？</summary>
包含输入排队、事件处理与下一帧呈现延迟三段总和，不只是 handler 耗时。
</details>
<details>
<summary>4. CLS 如何减少字体跳动？</summary>
匹配 fallback 度量、配置 `size-adjust`、限制首屏字重并优化字体发现与加载策略。
</details>
<details>
<summary>5. TTFB 和 FCP 主要差在哪？</summary>
TTFB 止于响应首字节，FCP 止于首次可见像素（还涵盖阻塞资源与首次绘制）。
</details>
<details>
<summary>6. 为什么不能预加载所有资源？</summary>
过度 preload 会争抢带宽、稀释关键资源优先级并浪费传输与解码成本。
</details>
<details>
<summary>7. 首屏图片能设 `loading="lazy"` 吗？</summary>
通常不应；它会延迟请求发现并直接恶化 LCP。
</details>
<details>
<summary>8. `no-cache` 等于不缓存吗？</summary>
不等于；可存储但每次复用前须向服务端验证。`no-store` 才是禁止存储。
</details>
<details>
<summary>9. 带 hash 的静态资源适合长缓存吗？</summary>
适合 `public, max-age=31536000, immutable`；内容变化会换 URL，HTML 入口另行协商验证。
</details>
<details>
<summary>10. Service Worker 更新为什么可能白屏？</summary>
旧 HTML 与新 chunk/缓存版本不一致，或导航回退到缺失资源。
</details>
<details>
<summary>11. 虚拟列表只减少 DOM 就够了吗？</summary>
不够，还须处理动态高度缓存、滚动锚点、键盘焦点与读屏总数量提示。
</details>
<details>
<summary>12. 为什么 `memo` 有时反而变慢？</summary>
浅比较自身有开销；频繁变化的不稳定引用会导致缓存不断失效。
</details>
<details>
<summary>13. SourceMap 应部署到公网吗？</summary>
通常不应；通过 CI 私有上传监控平台并从公网产物删除，防泄露源码与内部结构。
</details>
<details>
<summary>14. 优化结束后最关键的动作是什么？</summary>
同条件验证指标、业务护栏、错误率与长尾分布，并保留可回滚方案。
</details>

#### R3 定向补强 · frontend-perf-core-web-vitals

##### 反适用边界：什么时候不要用
- Lighthouse 一次实验室分数不能证明真实用户已经变快；高并发接口慢、服务端 TTFB 抖动或支付页必须等待的确认，不应靠把加载动画藏掉来“优化”，应改用可观测的服务端瓶颈定位。 少于有意义样本的字段数据应标为不足，不能用一个最快用户代表总体。
- 只有单页交互的原型改用普通缓存即可，不要为 Service Worker 离线承担更新协调复杂度；虚拟列表适合上万行的视口子集，不适合只有几十行且需要浏览器查找的表格。 谨慎预加载首屏之外的资源，它可能挤占关键请求；压缩到肉眼模糊、禁用缩放或冻结动画都不是性能收益。

##### 官方工具清单与证据层级
- **web-vitals（官方库）** 采集字段 LCP、INP、CLS；按设备、网络与版本聚合，不只上报平均值。
- **Chrome DevTools Performance、Lighthouse** 做可重复实验室诊断；固定构建、网络与缓存条件，保留 Trace。
- **PageSpeed Insights / Chrome UX Report** 查看真实用户分布，核对样本量与页面是否匹配。
- **WebPageTest** 对照首访与回访、不同地区链路；官方文档说明各指标测量条件。
- **构建产物分析器与服务器访问日志** 验证包体、长缓存与服务端分段耗时。

##### 最小实践闭环：只追一个最弱指标
- 选课程演示页，先写出 P75 基线，标清字段来源或“仅实验室”。 若 LCP 最弱，按 TTFB、资源发现、下载、渲染四段找主因；若 INP 最弱，只处理一个已复现的长任务或过大列表。 一次只改一处，先取得本地与真实条件的前后值，再检查其他指标有没有被拖坏。
- 完成证据包括设备与网络、百分位、至少五轮原始值、预算、回滚开关和未改善假设；没有足够字段样本时就保留“实验后待线上观察”，不伪造达标截图。

## 实战要点与随身工具箱

### 一、核心实战 3 条要点
1. 先定位“哪个页面类型的哪项指标被哪条链拖慢”，再打开瀑布与火焰图；全局平均分会掩盖长尾低端机问题。
2. 每次只改一条主链（服务端、关键资源、主线程或缓存）并保留前后数据与可回滚提交，避免多改混在一起无法归因。
3. 首屏带宽只让给关键路径资源；预加载、动画、第三方脚本与字体都要记入统一预算账本。

### 二、常见问题与排查顺序
- **现象**：桌面高分但移动端真实 LCP 慢、图片加载跳动、筛选卡顿、SW 更新引发白屏。
- **排查顺序**：① 固定页面/版本/设备取 RUM 与复现证据；② 查 TTFB 与请求瀑布；③ 录 Performance 拆长任务与 Layout Shift；④ 查 HTTP 缓存头与 SW 激活版本；⑤ 小步修复、灰度观察与回滚备选。

### 三、随身工具箱与排查口诀
- 工具：DevTools Network/Performance/Coverage/Memory、`PerformanceObserver`、Lighthouse CI、Bundle Analyzer、SW 调试面板。
- 口诀：先分页看长尾，再拆等待看主链；首屏少抢带宽，交互先让主线程；缓存带身份版本，发布留回滚证据。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`LCP`** | Largest Contentful Paint | 最大内容绘制时间：衡量网页核心内容加载快慢 |
| **`TTFB`** | Time To First Byte | 首字节时间：请求发出后多久收到第一个字节 |
| **`CLS`** | Cumulative Layout Shift | 累积布局偏移：加载时元素乱跳的程度（越接近 0 越好） |
| **`INP`** | Interaction to Next Paint | 点击交互到视觉反馈的时间（衡量卡不卡手） |
| **`CDN`** | Content Delivery Network | 内容分发网络：把静态资源缓存到离用户最近的节点加速 |
| **`DOM`** | Document Object Model | 浏览器把网页 HTML 变成的节点树，JS 靠改它更新页面 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`HTTP`** | HyperText Transfer Protocol | 网页明文传输协议，浏览器和服务器沟通的基础规则 |
| **`PWA`** | Progressive Web App | 可装到桌面并支持离线缓存的网页应用 |
| **`SSR`** | Server-Side Rendering | 服务端渲染：服务器先拼好 HTML 再下发，首屏快利 SEO |
| **`GC`** | Garbage Collection | 垃圾回收：自动清理无用内存，太频繁会卡顿 |
| **`CSP`** | Content Security Policy | 网页安全响应头，限制页面只能加载可信来源资源 |
| **`WebGL`** | Web Graphics Library | 浏览器调显卡画 3D 的标准接口 |
| **`SRI`** | Subresource Integrity | 给外部 JS/CSS 加指纹校验防被篡改 |


### 精通级毕业验收项目与交付标准（前端性能优化、Core Web Vitals 与 PWA 实战（30 课 + 2 附录））

- **综合实战任务**：完成一次工程化构建优化：含类型校验、打包分析、首屏指标与自动化回归脚本。核心检验术语：`LCP`、`TTFB`、`CLS`、`INP`。
- **安全与边界红线**：锁死依赖版本并核验生产产物不含源码映射敏感信息。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 产出优化前后对比数据（包体积/LCP/INP 或用例通过率） | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 盲目装一堆插件却说不清哪项改动真正降低了体积或耗时 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
