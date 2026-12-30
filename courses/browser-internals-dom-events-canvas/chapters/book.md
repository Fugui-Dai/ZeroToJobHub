# 浏览器原理、DOM 事件与 Canvas 2D 全链路精通

> 官方文档直链（离线正文仅作参考，不加载外部资源）：[MDN Web API 文档](https://developer.mozilla.org/zh-CN/docs/Web/API) · [HTML 标准](https://html.spec.whatwg.org/) · [Chrome DevTools Performance](https://developer.chrome.com/docs/devtools/performance/)
>
> 版本基线：`WHATWG HTML · Web Animations · Canvas 2D · OffscreenCanvas`（具体 API 支持边界与性能策略以 MDN / WHATWG 官方最新文档及目标浏览器实测为准）。前置建议：已掌握 HTML/CSS 与现代 JavaScript 基础。

**大白话定义（工厂装配线类比）**：浏览器不是一次性“把 HTML 翻译成网页”的打印机，而是一条**多车间装配流水线**：网络车间拉回原料（字节流），解析车间搭起骨架（DOM + CSSOM），排版车间量尺寸（Layout），油漆车间刷像素（Paint），GPU 车间拼装图层上屏（Composite），与此同时 JS 单线程主厨与事件调度队列共用同一张工作台。看懂这条线，才能定位“为什么卡、为什么糊、为什么内存暴涨、为什么被拦截”。

### 主流开发工具 / IDE 与浏览器总览

| 工具 | 用途 | 规范建议 |
| :--- | :--- | :--- |
| **VS Code（ESLint / Prettier / TypeScript 扩展）**或 **WebStorm** | 编写调试脚本、类型提示与格式化 | 勿用系统记事本编写代码 |
| **Chrome DevTools（Elements / Network / Performance / Memory / Application）** | 录制主线程火焰图、抓强制回流、查堆快照与存储 | 所有“优化”先录基线再对比复测 |
| **Node.js LTS + pnpm + Vite** | 本地开发服务器与 Worker 模块打包测试 | 避免双击 `file://` 测试 Worker/Module/CORS |

```text
地址栏输入 URL ──► DNS/TCP/TLS ──► HTTP 响应字节流 ──► UTF-8 解码 + 分词
                                                          │
   ┌──────────────────────────────────────────────────────┘
   ▼
DOM 树 + CSSOM 树 ──► Render Tree ──► Layout (几何位置) ──► Paint (绘制指令) ──► Composite (GPU 合成上屏)
        ▲                                                                                  ▲
        └─────────────── JS 主线程 (Event Loop：栈 → 微任务 → rAF → 宏任务) ───────────────┘
```

## 阶段一：零基础 · 页面如何来到屏幕（第 1–6 课）

### 第 1 课：输入 URL 到像素上屏：先建立全链路地图`【零基础必修】`

页面加载至少包含 4 个独立里程碑：**TTFB**（首字节到达）→ **FCP**（首个文字/背景绘制）→ **LCP**（最大首屏内容出现）→ **INP**（用户点击到下一帧视觉响应的交互延迟）。

**实操验收**：打开 `Network` + `Performance` 录制一张静态 HTML + CSS 背景图页面，标出 TTFB、DOMContentLoaded、load 与 FCP 时间点。
<details>
<summary>参考要点</summary>
分“导航与网络 → 解析与样式 → 布局绘制合成”三段；每一段都可能成为首屏慢或交互卡顿的独立瓶颈。
</details>

> 图解占位 `P-192`：DOM→CSSOM→Layout→Paint→Composite 五阶段渲染管线图。目标文件 `assets/illustrations/browser-internals-dom-events-canvas/01-browser-rendering-pipeline.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

<!-- WIDGET:browser_loop_lab -->

### 第 2 课：浏览器多进程架构与渲染线程`【零基础必修】`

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

### 第 3 课：HTML 字节流、预加载扫描器与 DOM 构建`【零基础必修】`

解析器遇到普通 `<script>` 暂停建树并等待执行；`defer` 与 `type="module"` 并行下载并在 HTML 解析完后按顺序执行；`async` 下载完毕立即执行（不保顺序）。**预加载扫描器（Preload Scanner）** 会提前扫字节流并行拉取图片/CSS/JS，但JS 运行后动态 `document.createElement("img")` 插入的资源无法享受提前扫描。

**实操验收**：用 `Network` 瀑布图对比普通、`defer`、`async` 三种脚本与 `DOMContentLoaded`、`load` 竖线（蓝线/红线）的相对位置。
<details>
<summary>参考要点</summary>
DOM 是浏览器解析后生成的活对象树，不等同源码文本；常规业务脚本一律加 `defer` 或 `type="module"`。
</details>

### 第 4 课：CSSOM、层叠与计算样式`【零基础必修】`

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

### 第 5 课：渲染树、布局与像素不是一回事`【核心必学】`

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

### 第 6 课：回流、重绘与合成的排查顺序`【核心必学】`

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

## 阶段二：入门 · DOM 与浏览器交互（第 7–13 课）

### 第 7 课：DOM 查询、遍历与选择器成本`【核心必学】`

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

### 第 8 课：批量 DOM 更新与 DocumentFragment`【核心必学】`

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

### 第 9 课：事件传播：捕获、目标与冒泡`【核心必学】`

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

> 图解占位 `P-194`：事件捕获向下、目标触发与冒泡向上及事件委托示意。目标文件 `assets/illustrations/browser-internals-dom-events-canvas/03-event-capturing-bubbling-delegation.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

### 第 10 课：事件委托与动态列表`【核心必学】`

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

### 第 11 课：滚动性能、passive 与防抖节流`【核心必学】`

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

### 第 12 课：BOM、Location 与 History 单页路由`【核心必学】`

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

### 第 13 课：观察者、表单、剪贴板与文件 API`【核心必学】`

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

**实操验收**：实现观察元素进入视口加载图片并调用 `io.unobserve(el)`；测试拒绝剪贴板权限时的 UI 降级提示。
<details>
<summary>参考要点</summary>
观察器在组件卸载或不再需要时必须 `disconnect()`，避免游离 DOM 泄漏。
</details>

## 阶段三：进阶 · 事件循环、网络与存储（第 14–20 课）

### 第 14 课：调用栈、宏任务与微任务队列`【核心必学】`

```text
┌───────────────────────────────────────────────────────────┐
│ 1. 执行一个宏任务（Script / setTimeout / 点击 / IO 回调）   │
│ 2. 清空全部微任务（Promise.then / queueMicrotask / Mutation）│
│ 3. 若到帧机会：rAF 回调 → Style → Layout → Paint → Composite│
│ 4. 取下一个宏任务，循环往复                                 │
└───────────────────────────────────────────────────────────┘
```

```js
console.log("1: sync");
setTimeout(() => console.log("5: macro setTimeout"), 0);
Promise.resolve().then(() => console.log("3: micro Promise"));
queueMicrotask(() => console.log("4: micro queueMicrotask"));
console.log("2: sync end");
// 输出顺序：1 → 2 → 3 → 4 → 5
```

**实操验收**：在 DevTools Console 运行上方代码并再叠加一层 `.then(() => Promise.resolve().then(...))` 验证全部微任务清空前不会跑 `setTimeout`。
<details>
<summary>参考要点</summary>
微任务队列是“全部清空”，期间新入队的微任务会继续插队在渲染与宏任务之前。
</details>

> 图解占位 `P-193`：调用栈→微任务队列→rAF 渲染→宏任务循环示意。目标文件 `assets/illustrations/browser-internals-dom-events-canvas/02-event-loop-macro-micro-raf.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

### 第 15 课：Promise 调度与 `queueMicrotask` 的边界`【核心必学】`

递归调用 `queueMicrotask` 或无限链式 `Promise.resolve().then(loop)` 会**永久霸占步骤 2**，导致页面画面完全冻结、点击无响应，哪怕没有 `while (true)`。重计算拆分必须让出到新宏任务（如 `setTimeout` / `scheduler.yield()`，以兼容性为准）或迁移至 Web Worker。

**实操验收**：观察 50 万次短循环直接微任务递归 vs 按 1 万次分批 `setTimeout(0)` 对动画帧率的影响。
<details>
<summary>参考要点</summary>
微任务不是“异步不卡顿”，它仍在同一帧渲染之前强制执行完毕。
</details>

### 第 16 课：requestAnimationFrame 与 requestIdleCallback`【核心必学】`

`rAF` 与显示器刷新节奏对齐（60Hz ≈ 16.67ms，120Hz ≈ 8.33ms），且在后台隐藏标签页自动降频/暂停省电。`requestIdleCallback` 仅适合可丢弃的低优先级任务（日志批量上报、非关键预计算），且不同浏览器实现差异大，必须带 `{ timeout }` 或兜底。

**实操验收**：切换浏览器标签页到后台 5 秒再切回，记录 `rAF` 回调时间戳差值（可能高达 5,000ms）。
<details>
<summary>参考要点</summary>
不可把 `rAF` 当作精密后台定时器；动画运动必须基于真实时间差 `dt`。
</details>

### 第 17 课：`fetch`、`AbortController` 与超时竞态`【核心必学】`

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

### 第 18 课：流式响应、SSE 与 ReadableStream`【核心必学】`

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

### 第 19 课：CORS、预检 OPTIONS 与凭据铁律`【核心必学】`

**同源判定三要素**：协议 + 主机名 + 端口完全一致。CORS 是**服务端授权浏览器放宽 JS 跨源读取**的响应头协议，**不是用户认证机制**（`curl` 等非浏览器工具直接绕过 CORS）。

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

### 第 20 课：浏览器存储全景与同源安全边界`【核心必学】`

| 存储方案 | 典型容量 | 同步/异步 | 随请求自动发送 | 安全边界 |
| :--- | :--- | :--- | :--- | :--- |
| **Cookie** | 约 4 KB | 同步 API（`HttpOnly` 下 JS 不可读） | 是 | 设 `HttpOnly` + `Secure` + `SameSite=Lax` 存会话令牌 |
| **`localStorage`** | 约 5 MB | **同步（阻塞主线程）** | 否 | **任何同源 XSS 都能窃取，禁存秘密/密码/长期令牌** |
| **`sessionStorage`** | 约 5 MB | 同步 | 否 | 仅当前标签页有效，XSS 同样可读 |
| **IndexedDB** | 大（受配额约束） | 异步 + 事务 | 否 | 结构化离线缓存、草稿与大数据表 |
| **Cache Storage** | 大（受配额约束） | 异步 | 否 | Service Worker 缓存 `Request`/`Response`（需版本清理） |
| **OPFS** | 大 | 异步（Worker 内可同步句柄） | 否 | 大型离线文件、音视频/SQLite-Wasm |

**实操验收**：检查 DevTools `Application` 面板各存储项，把错放在 `localStorage` 的敏感凭证迁回 `HttpOnly Cookie` 设计。
<details>
<summary>参考要点</summary>
所有客户端存储皆可视为用户可控不可信输入，读写时需做结构与类型校验。
</details>

## 阶段四：深入 · Canvas、动画与 Worker（第 21–27 课）

### 第 21 课：Canvas 2D 上下文、路径与状态栈`【核心必学】`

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

### 第 22 课：HiDPI 画布与 devicePixelRatio`【核心必学】`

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

### 第 23 课：零 GC 动画循环与 `dt` 时间步长`【核心必学】`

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

### 第 24 课：Web Animations API 与 CSS 动画协作`【核心必学】`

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

### 第 25 课：`transform`、`opacity` 与图层合成`【核心必学】`

仅对**即将动画的少数节点**临时挂载 `will-change: transform`，动画结束立即移回 `auto`。全站给几百张卡片常驻 `will-change: transform` 会创建大量 GPU 纹理图层，暴增显存甚至在低端手机崩溃。

**实操验收**：打开 DevTools `Layers` 面板对比滥用常驻 `will-change` 与按需开启的显存与图层数差异。
<details>
<summary>参考要点</summary>
位移一律用 `transform: translate3d(x, y, 0)` 而非 `top`/`left`；`filter: blur(...)` 大面积动画极耗 GPU 填充率。
</details>

### 第 26 课：Web Worker、消息协议与 Transferable`【核心必学】`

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

### 第 27 课：`OffscreenCanvas`、缩放裁剪与 Blob 图像`【核心必学】`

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

## 阶段五：精通 · 诊断、组件与安全工程（第 28–32 课）

### 第 28 课：DevTools Performance：定位长任务与交互延迟`【核心必学】`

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

### 第 29 课：Memory：游离 DOM、监听器与闭包泄漏`【核心必学】`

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

### 第 30 课：Shadow DOM、槽与 Web Components 生命周期`【核心必学】`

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

### 第 31 课：CSP、iframe sandbox 与第三方脚本隔离`【核心必学】`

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

### 第 32 课：与 Vue、React 和 H5 框架的衔接`【核心必学】`

无论 React Fiber 还是 Vue 响应式，最终都落回同一套浏览器原语：微任务批量刷新、DOM 补丁、事件委托与合成器渲染。
- 虚拟 DOM diff 降低手写 DOM 复杂度，但**不消除真实布局重排与大列表渲染成本**。
- 框架组件卸载钩子（`useEffect` 清理、`onUnmounted`）必须接管第 29 课清理清单中的全部资源。

**实操验收**：在任意框架组件中同时治理一个长列表（虚拟滚动或分页）、一个 Canvas 组件与一个 `ResizeObserver`，验证卸载后零残留。
<details>
<summary>参考要点</summary>
框架层优化（`memo`/`computed`）是否生效，最终由 DevTools `Performance` 主线程轨道裁决。
</details>

### 附录 A：渲染阶段与存储对比速查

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
| 高清屏 Canvas 文字/线条模糊 | 仅设 CSS 尺寸未按 `devicePixelRatio` 扩缓冲 | Elements 比较 `canvas.width` 与渲染尺寸 | 按第 22 课 `fitCanvasHiDPI` 重设缓冲 |
| 搜索框偶现旧结果覆盖新结果 | 网络竞态无取消机制 | `Network` 看慢请求晚于快请求完成 | 接入 `AbortController` + 清理定时器 |
| 跨域请求报 `CORS policy` | 服务端缺头或 `*` 与凭据混用 | `Network` 查 `OPTIONS` 与 `Access-Control-*` | 服务端配精确来源头；开发期配代理 |
| 单页应用刷新后返回 404 | 服务端未配置 History SPA Fallback | `Network` 看文档请求状态码 | Nginx `try_files $uri /index.html` |
| 页面长时间使用内存持续上涨 | 未销毁定时器/监听器/观察器/Worker/ObjectURL | `Memory` 三次堆快照筛 `Detached` | 对照第 29 课清理清单补全 `abort`/`disconnect` |

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. **先录轨道再改代码**：卡顿排查固定节流条件录制 `Performance`，用前后数据说话，不靠主观猜测乱改框架。
2. **批量读写 + 清理表归属**：DOM 读阶段与写阶段分离，动画优先合成层；每新增一个监听、定时器、观察器、Worker 或 Blob URL 立即同步写好销毁路径。
3. **存储与隔离按安全等级分层**：会话令牌放 `HttpOnly` Cookie，大对象放 IndexedDB，响应缓存进 Cache Storage，`postMessage` 必验 `origin`、`source` 与数据结构。

### 二、常见问题与排查顺序
高频失误：循环读 `offsetWidth` 写 `style.width`；递归微任务饿死渲染；Canvas 忽略 DPR；`fetch` 不判 `res.ok` 与竞态；路由切换漏解绑监听/观察器/Worker。

排查顺序：**① 复现并保存 `Performance` 录制 → ② 查 `Console` / `Network` 排除 404、CORS、CSP 与异常 → ③ 看火焰图区分 JS / Style / Layout / Paint / Composite → ④ 切 `Memory` 三次快照抓 `Detached` 与引用链 → ⑤ 单变量修复后同条件复测**。

### 三、随身工具箱与组合口诀
- **工具**：Chrome DevTools（Elements / Network / Performance / Memory / Layers / Application）、`PerformanceObserver`、`web-vitals`（真实用户采集）、Lighthouse。
- **组合口诀**：先证据后属性，先批量后分帧，先清理后优化，先隔离后信任。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`DOM`** | Document Object Model | 浏览器把网页 HTML 变成的节点树，JS 靠改它更新页面 |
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


### 精通级毕业验收项目与交付标准（浏览器原理、DOM 事件与 Canvas 2D 全链路精通（32 课 + 3 附录））

- **综合实战任务**：独立交付一个包含表单校验、加载/空/报错态与移动端适配的小型静态/前端页面。核心检验术语：`DOM`、`CORS`、`XSS`、`API`。
- **安全与边界红线**：上线前校验资源相对路径大小写与第三方脚本依赖。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 浏览器零控制台报错，桌面与手机均无横向溢出，键盘可基本操作 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 只画了“有数据”的理想图，一断网或输入空值就白屏 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
