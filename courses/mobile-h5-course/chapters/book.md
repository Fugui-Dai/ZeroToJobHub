# 移动端 H5 页面与微信 H5 开发实战教程（20 课 + 3 附录）

> **一分钟学习坐标**
> - **现行基线**：以现代 iOS Safari、Android Chrome 与微信内置浏览器为准：设置标准 viewport 与 viewport-fit=cover，布局使用响应式 CSS、rem/clamp/vw 的组合，满屏优先 100dvh，并读取 env(safe-area-inset-*)。旧教程只写固定 750px rem 脚本或 100vh 的方案必须说明局限，并以真机、软键盘和横竖屏验收。
> - **主线范围**：物理像素到 CSS 逻辑像素 → Viewport 三层关系 → rem 与 vw 适配取舍
> - **完成证据**：动画无明显长任务和布局抖动，按钮目标充足，减少动态效果模式可用。
> - **边界提醒**：定位、相机、麦克风、剪贴板等能力必须按需申请并说明目的，拒绝后保留降级；不得绕过系统权限、注入宿主页面或窃取用户数据。H5 页面、图标、字体与第三方 SDK 须核验来源、许可证与隐私政策，令牌按最小权限保管。

> **课程分工**：通用 HTML5 语义、Flex/Grid 与 ES6+ 语法已在 [HTML/CSS/JS 前端底座](../html-css-js-foundation/HTML_CSS_JS_零基础到实战教程.html) 说明；本课聚焦 **手机浏览器、微信内置 WebView、原生 App 内嵌 WebView** 的视口适配、真机兼容性、交互安全与弱网性能优化。
> **版本基线提示**：iOS Safari、Android WebView、微信 XWeb 内核与 JS-SDK 行为会随版本调整，涉及具体参数与审核规范以官方最新文档与真机复测为准。

## 阶段一：H5 概念、开发环境与屏幕适配底层（第 1–5 课）

### 第 1 课 `【零基础必修】` 中文职场里的“H5”到底指什么？

**大白话与类比**：
- **HTML5**：W3C 制定的网页语言标准规范；
- **职场语境里的“H5”**：指运行在 **手机浏览器、微信内置浏览器、App 内嵌 WebView** 中的轻量移动端网页（如活动落地页、表单报名、年终总结、商品详情、邀请海报）。可以把 H5 类比为“即拿即走的宣传单页”——打开链接即可浏览、改完服务端文件即更新，不需要去应用商店下载安装包。

**H5 vs 小程序 vs 原生 App 选型对照表**：

| 对比维度 | 移动端 H5 | 小程序（微信/支付宝/抖音） | 原生 App（Android/iOS） |
| :--- | :--- | :--- | :--- |
| 分发方式 | URL / 二维码点开即用 | 平台内搜索或扫码 | 应用商店下载安装 |
| 更新机制 | 部署静态资源立即生效 | 需提交平台审核发布 | 发版 + 用户升级 |
| 硬件与系统能力 | 受浏览器权限限制 | 可调扫码/定位/蓝牙等平台 API | 完整硬件与后台常驻能力 |
| 跨平台成本 | 一套代码覆盖多浏览器 | 跨平台需借助 uni-app / Taro | 双端分别维护或用 Flutter |
| 典型场景 | 营销活动、分享页、轻量工具 | 高频留存业务、点餐商城 | 重交互、离线计算、音视频 |

#### 移动端 H5 渲染架构与多端容器分工

```text
H5 网页 (HTML / CSS / JS)
   │
   ▼
运行容器 (iOS WKWebView / Android System WebView / 微信 XWeb)
   ├── 视口与布局适配 (viewport / rem / vw / clamp / safe-area-inset)
   ├── 渲染与交互管线 (Pointer 事件 / GPU 合成层 / Canvas 离屏海报)
   └── 原生能力桥接   (JSBridge 白名单 / 微信 JS-SDK 后端签名)
```

**主流开发工具 / IDE 与真机调试栈**：

| 工具 | 核心用途 | 推荐理由 |
| :--- | :--- | :--- |
| VS Code / WebStorm | 编写 HTML/CSS/TS 与工程配置 | 搭配 ESLint、Prettier、TypeScript 插件；勿用系统记事本 |
| Node.js LTS + pnpm | 本地构建与依赖管理 | 锁定 `pnpm-lock.yaml`，减少幽灵依赖与供应链风险 |
| Chrome DevTools | 桌面模拟器与 Android 真机远程调试 | 支持 `chrome://inspect`、Network 弱网限速、Performance 录制 |
| Safari Web Inspector | iOS 真机调试（需 macOS） | 唯一能查看 iOS Safari / WKWebView 实时 DOM（网页文档结构树） 与报错的工具 |
| vConsole / Eruda | 手机网页内嵌调试面板 | 仅在开发/测试环境按开关动态加载，生产环境严禁默认开启 |
| whistle / Charles | 真机 HTTPS 抓包 | 检查微信 H5 请求头、响应缓存与接口签名 |

**常见误区与正路**：

| 错误认知 | 实际问题 | 正确做法 |
| :--- | :--- | :--- |
| 在桌面 Chrome 缩放 375px 就算测完移动端 | 桌面内核无法复现 iOS 软键盘顶起、安全区与微信 XWeb 限制 | 桌面初调后必须用真机核验关键路径 |
| 一个静态活动页引入整套后台 UI 组件库 | 首屏 JS 暴涨至数 MB，弱网长时间白屏 | 按需引入或用原生 CSS + 轻量工具函数 |

### 第 2 课 `【零基础必修】` 灵魂第一行：`viewport` 与 `viewport-fit=cover`

手机浏览器在缺少 `viewport` Meta 时，会默认按桌面约 `980px` 宽排版后再等比缩小，文字小到无法阅读。标准头部配置如下：

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
  <meta name="format-detection" content="telephone=no, email=no, address=no" />
  <title>移动端 H5 页面示例</title>
</head>
<body>
  <main class="page">页面内容</main>
</body>
</html>
```

| 属性片段 | 作用说明 | 漏写后果 |
| :--- | :--- | :--- |
| `width=device-width` | 布局视口宽度对齐设备 CSS 逻辑宽度 | 页面按约 980px 渲染并缩小 |
| `initial-scale=1.0` | 初始缩放比例设为 1 | 部分机型横竖屏切换出现异常缩放 |
| `viewport-fit=cover` | 允许页面延展至刘海屏/灵动岛区域 | `env(safe-area-inset-*)` 返回 `0px`，全面屏留白边 |
| `format-detection="telephone=no"` | 禁止 iOS 自动将数字串识别为电话链接 | 订单号/时间戳被染成蓝字并误触拨号 |

**错误写法 vs 正确写法（无障碍缩放）**：

```html
<!-- 错误：禁止用户双指缩放，违反 WCAG 2.2 可访问性原则，且现代 iOS Safari 可能忽略 -->
<meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=no, maximum-scale=1.0" />

<!-- 正确：保留缩放能力，靠输入框字号 >= 16px 避免 iOS 聚焦误放大 -->
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
```

### 第 3 课 `【核心必学】` 物理像素、CSS 逻辑像素与 DPR（图片发糊根因）

**核心概念**：
- **逻辑像素（CSS px）**：开发者写 CSS 用的抽象单位（如某全面屏机型宽度 `390px`）；
- **物理像素（dp / px）**：屏幕面板上真实的发光点数量（如宽度 `1170px`）；
- **DPR（设备像素比）**：`DPR = 物理像素 ÷ CSS 逻辑像素`。在 `DPR=3` 的屏幕上，1 个 CSS 像素由 3×3 个物理像素点亮。

| 屏幕规格 | 常见逻辑宽度 | 常见物理宽度 | DPR | `100×100` CSS 区域所需原图 |
| :--- | :--- | :--- | :--- | :--- |
| 旧款普通屏 | 375px | 375px | 1x | `100×100` |
| 常规高清屏 | 375px | 750px | 2x | `200×200` |
| 高端全面屏 | 390px | 1170px | 3x | `300×300` |

**工程实践**：
- 给 `img` 使用 `srcset` 与 `sizes` 让浏览器按 DPR 自动挑选合适倍率，避免低倍图发糊、高倍图浪费带宽：

```html
<img
  src="/img/banner-2x.webp"
  srcset="/img/banner-1x.webp 1x, /img/banner-2x.webp 2x, /img/banner-3x.webp 3x"
  width="350"
  height="180"
  alt="活动主视觉"
  decoding="async"
/>
```

- 图标优先使用内联 SVG 或 SVG 雪碧图，任意 DPR 下均保持锐利；照片优先 WebP / AVIF，同时在 `<picture>` 中提供 JPEG 兜底兼容老旧内核。

### 第 4 课 `【核心必学】` 响应式 vs 等比适配：`px` / `vw` / `rem` / `clamp()` + 换算器

<!-- WIDGET:h5_rem_vw_calc -->

**四种单位适用场景对比**：

| 单位 | 计算基准 | 优势 | 局限 | 推荐用途 |
| :--- | :--- | :--- | :--- | :--- |
| `px` | 逻辑像素 | 直观精确 | 固定宽度不随屏宽缩放 | 边框、固定尺寸小图标 |
| `vw` | 视口宽度 1% | 纯 CSS 无 JS 依赖 | 平板/宽屏易等比放得过大 | 局部视觉海报、等比头图 |
| `rem` | 根元素 `font-size` | 全局可控，可限上限 | 传统方案依赖 JS 改根字号 | 兼容老 WebView 的等比工程 |
| `clamp()` | `(最小, 首选, 最大)` | 同时兼顾流动与上下限 | 极老内核不支持需写兜底 | 正文、标题、卡片间距 |

**PostCSS 自动转换配置示例（`postcss.config.js`）**：

```javascript
// 设计稿 375px 宽：书写 px，构建期自动转为 vw（注意排除 border 等需固定像素场景）
module.exports = {
  plugins: {
    autoprefixer: {},
    'postcss-px-to-viewport-8-plugin': {
      viewportWidth: 375,
      unitPrecision: 5,
      viewportUnit: 'vw',
      selectorBlackList: ['.ignore-vw', '.hairline'],
      minPixelValue: 1,
      mediaQuery: false,
      exclude: [/node_modules/],
    },
  },
};
```

**平板与桌面端防失真策略**：正文阅读与工具类 H5 采用流式 Flex/Grid + `clamp()` + 居中最大宽度容器，避免在 iPad 或桌面窗口里把文字等比放大：

```css
.h5-shell {
  width: 100%;
  max-width: 480px;
  margin-inline: auto;
}
.h5-title {
  font-size: 18px;                       /* 旧内核兜底 */
  font-size: clamp(18px, 4.8vw, 22px);   /* 在 375px–458px 区间平滑缩放并封顶 */
}
```

### 第 5 课 `【核心必学】` 高清屏“1px 细边框发粗”的 3 种工程方案

在 `DPR=2` 或 `DPR=3` 的屏幕上，CSS `border: 1px solid #e5e7eb` 会占据 2–3 个物理像素，视觉偏粗。

| 方案 | 兼容性 | 圆角支持 | 缺点 |
| :--- | :--- | :--- | :--- |
| 伪元素 `::after` + `transform: scale(0.5)` | 极高 | 完整支持（需扩大 200% 再缩 0.5） | 占用了 `::after` 伪元素 |
| `box-shadow` 半像素模拟 | 较好 | 支持圆角 | 部分低端安卓渲染发虚 |
| `border-width: 0.5px` | 新版 iOS/现代内核 | 完整支持 | 老安卓可能直接吞掉线宽变成 0px |

**四边圆角 1px 细边框标准写法**：

```css
.hairline-box {
  position: relative;
  border-radius: 8px;
}
.hairline-box::after {
  content: "";
  position: absolute;
  left: 0;
  top: 0;
  width: 200%;
  height: 200%;
  border: 1px solid #d1d5db;
  border-radius: 16px;          /* 圆角同步放大 2 倍 */
  transform: scale(0.5);
  transform-origin: 0 0;
  pointer-events: none;         /* 避免遮挡内部按钮点击 */
  box-sizing: border-box;
}
```

**错误写法 vs 正确写法**：漏写 `pointer-events: none` 会导致伪元素盖在按钮与输入框上方，用户点不动页面。

---

## 阶段二：全面屏、视口高度与真机兼容排障（第 6–10 课）

### 第 6 课 `【核心必学】` 刘海屏与底部横条避让：`env(safe-area-inset-*)`

全面屏 iPhone 与部分安卓手势机型顶部存在刘海/灵动岛、底部存在 Home Indicator 横条。固定底栏写死 `bottom: 0` 会被横条遮挡。

```css
/* 顶栏避让状态栏/灵动岛 */
.safe-top {
  padding-top: constant(safe-area-inset-top);      /* iOS 11.0-11.2 历史兼容 */
  padding-top: env(safe-area-inset-top, 0px);      /* 现代标准 */
}

/* 吸底操作栏避让 Home Indicator */
.fixed-bottom-bar {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  padding: 12px 16px;
  padding-bottom: calc(12px + constant(safe-area-inset-bottom));
  padding-bottom: calc(12px + env(safe-area-inset-bottom, 0px));
  background: #ffffff;
}
```

**前提与易错点**：
- HTML `<meta name="viewport">` 必须包含 `viewport-fit=cover`，否则四个 `safe-area-inset-*` 变量始终为 `0px`；
- 吸底栏内部增高后，主滚动内容区底部需要预留等高 `padding-bottom`，防止最后一条数据被吸底栏遮住。

### 第 7 课 `【核心必学】` 动态视口高度：`100vh` / `100svh` / `100dvh` 渐进增强

移动浏览器地址栏与底部工具栏会随滚动收起或展开。传统 `height: 100vh` 按“工具栏收起后的最大高度”计算，导致首屏进入时底部按钮被工具栏裁切。

```css
/* 推荐渐进增强顺序 */
.fullscreen-page {
  min-height: 100vh;   /* 老旧 WebView 兜底 */
  min-height: 100dvh;  /* 动态视口高度：随浏览器地址栏实时变化 */
}
```

| 单位 | 含义 | 适用场景 |
| :--- | :--- | :--- |
| `100svh` | 工具栏全部展开时的最小可视高度 | 首屏登录页/封面图，避免滚动时高度抖动 |
| `100lvh` | 工具栏全部收起时的最大可视高度 | 沉浸式全屏背景层 |
| `100dvh` | 随工具栏展开/收起动态调整的高度 | 带吸底操作区的全屏应用壳 |

**iOS 软键盘高度兜底**：部分 iOS 版本在软键盘弹起时不会缩小 `100dvh`，可通过 `window.visualViewport` 实时更新 CSS 变量：

```javascript
function syncVisualViewportHeight() {
  const vv = window.visualViewport;
  const height = vv ? vv.height : window.innerHeight;
  document.documentElement.style.setProperty('--vvh', `${Math.round(height)}px`);
}
if (window.visualViewport) {
  window.visualViewport.addEventListener('resize', syncVisualViewportHeight);
  window.visualViewport.addEventListener('scroll', syncVisualViewportHeight);
}
window.addEventListener('resize', syncVisualViewportHeight);
syncVisualViewportHeight();
```

### 第 8 课 `【核心必学】` iOS 输入框自动放大、软键盘遮挡与触控反馈

| 真机现象 | 根因 | 标准修复方案 |
| :--- | :--- | :--- |
| iOS 聚焦输入框时整页自动放大 | `<input>` / `<textarea>` / `<select>` 计算字号 `< 16px` | 设置 `font-size: 16px`；若视觉需更小，先设 16px 再微调容器布局 |
| 点击可交互元素出现灰/蓝闪烁方块 | 系统默认点击高亮色 | 全局加 `-webkit-tap-highlight-color: transparent;` |
| 双击页面放大或老内核点击延迟 | 浏览器等待双击手势判定 | 按钮与链接加 `touch-action: manipulation;` |
| 软键盘弹起后底部 `fixed` 按钮悬浮在屏幕中间或挡住输入框 | iOS 视口滚动与 `position: fixed` 重绘策略冲突 | 提交按钮优先放在文档流底部；聚焦时延迟调用 `scrollIntoView` |

```javascript
// 输入框聚焦后温和滚动至可视区中心（兼容 Android 与 iOS 键盘动画耗时）
document.querySelectorAll('input, textarea').forEach((el) => {
  el.addEventListener('focus', () => {
    window.setTimeout(() => {
      el.scrollIntoView({ block: 'center', behavior: 'smooth' });
    }, 300);
  });
});
```

### 第 9 课 `【核心必学】` 滚动穿透、横向溢晃与粘性定位保护

1. **弹窗滚动穿透**：遮罩层打开后在弹窗上继续上下滑，背景列表跟着移动。
   - **推荐方案**：弹窗自身滚动容器加 `overscroll-behavior: contain`；开启弹窗时记录 `window.scrollY` 并固定 `body`（`position: fixed; top: -${scrollY}px; width: 100%`），关闭时还原并 `window.scrollTo(0, scrollY)`。
2. **页面左右出现白边晃动**：某个子元素宽度或 `transform` 超出视口。
   - **排查**：在 DevTools Console 找出右边缘超过 `document.documentElement.clientWidth` 的元素：
   ```javascript
   // 在控制台执行，定位引发横向滚动条的越界节点
   const maxRight = document.documentElement.clientWidth;
   document.querySelectorAll('*').forEach((el) => {
     if (el.getBoundingClientRect().right > maxRight + 1) console.warn('溢出节点:', el);
   });
   ```
   - **容器兜底**：优先用 `overflow-x: clip;` 而非 `overflow-x: hidden;`，因为 `clip` 不会创建新的滚动容器，能避免破坏内部 `position: sticky` 吸顶效果。
3. **横向分类标签栏**：

```css
.h-tabs {
  display: flex;
  flex-wrap: nowrap;
  overflow-x: auto;
  overscroll-behavior-x: contain;
  scrollbar-width: none;
}
.h-tabs::-webkit-scrollbar {
  display: none;
}
.h-tabs > .tab-item {
  flex: 0 0 auto;
}
```

### 第 10 课 `【核心必学】` 音视频自动播放策略与弱网兜底

现代手机浏览器与微信内核均禁止在没有用户手势的情况下直接播放带声音的音视频，这是防骚扰规范。

```html
<!-- 静音自动播放背景视频：必须同时具备 muted 与 playsinline -->
<video
  id="bgVideo"
  src="/media/promo.mp4"
  poster="/img/promo-cover.webp"
  muted
  playsinline
  webkit-playsinline
  x5-video-player-type="h5-page"
  preload="metadata"
></video>
<button id="playBtn" type="button">开启声音播放</button>
```

```javascript
const video = document.getElementById('bgVideo');
const playBtn = document.getElementById('playBtn');
playBtn.addEventListener('click', async () => {
  video.muted = false;
  try {
    await video.play();
  } catch (err) {
    // 弱网或内核策略拦截时提示用户手动重试，不抛出未捕获 Promise 异常
    playBtn.textContent = '播放失败，点击重试';
  }
});
```

- 微信内部分场景（旧 X5/新 XWeb 行为有差异）需真机核验同层播放与全屏按钮表现；无视频播放需求的活动页避免首屏加载大体积 MP4。

---

## 阶段三：触摸交互、海报生成与业务表单（第 11–14 课）

### 第 11 课 `【核心必学】` 触摸事件（`Pointer Events` / `Touch`）与手势防冲突

`Pointer Events` 将鼠标、触控笔、手指触控统一为一套 API（`pointerdown` / `pointermove` / `pointerup` / `pointercancel`），避免分别维护 `mouse*` 与 `touch*` 两套监听。

```css
/* 横向滑卡/轮播容器：纵向交给页面正常滚动，横向交给自定义 JS 手势 */
.swipe-card {
  touch-action: pan-y;
  user-select: none;
}
```

```javascript
const track = document.querySelector('.swipe-card');
let startX = 0;
let deltaX = 0;
let dragging = false;

track.addEventListener('pointerdown', (e) => {
  startX = e.clientX;
  deltaX = 0;
  dragging = true;
  track.setPointerCapture(e.pointerId);
});

track.addEventListener('pointermove', (e) => {
  if (!dragging) return;
  deltaX = e.clientX - startX;
  track.style.transform = `translate3d(${deltaX}px, 0, 0)`;
});

function finishDrag() {
  if (!dragging) return;
  dragging = false;
  track.style.transform = '';
  if (Math.abs(deltaX) > 60) {
    console.log(deltaX < 0 ? '切换下一张' : '切换上一张');
  }
}
track.addEventListener('pointerup', finishDrag);
track.addEventListener('pointercancel', finishDrag);
```

**错误写法 vs 正确写法**：漏听 `pointercancel`（如突然来电、系统手势切回桌面）会导致 `dragging` 状态永远卡在 `true`，元素锁死。

### 第 12 课 `【进阶精通】` 丝滑滚动与动效：合成层与无障碍降级

浏览器每帧渲染经历 **JS → Style → Layout → Paint → Composite**。动画只改动 `transform` 和 `opacity` 时可跳过 Layout 与 Paint，直接交给 GPU 合成层处理。

| 动画属性 | 触发阶段 | 帧率风险 |
| :--- | :--- | :--- |
| `width` / `height` / `top` / `left` / `margin` | Layout → Paint → Composite | 易掉帧卡顿 |
| `background-color` / `box-shadow` / `border-radius` | Paint → Composite | 中等，大图层慎用 |
| `transform` / `opacity` | Composite | 优先推荐 |

```css
.reveal-card {
  opacity: 0;
  transform: translate3d(0, 16px, 0);
  transition: opacity 0.35s ease, transform 0.35s ease;
}
.reveal-card.is-visible {
  opacity: 1;
  transform: translate3d(0, 0, 0);
}
/* 尊重系统“减弱动态效果”设置 */
@media (prefers-reduced-motion: reduce) {
  .reveal-card {
    opacity: 1;
    transform: none;
    transition: none;
  }
}
```

```javascript
const observer = new IntersectionObserver((entries) => {
  entries.forEach((entry) => {
    if (entry.isIntersecting) {
      entry.target.classList.add('is-visible');
      observer.unobserve(entry.target); // 入场一次后立即解除观察，节省内存
    }
  });
}, { threshold: 0.15 });

document.querySelectorAll('.reveal-card').forEach((el) => observer.observe(el));
```

### 第 13 课 `【进阶精通】` Canvas 生成高清“可长按保存”分享海报

手机浏览器与微信长按 `<canvas>` 无法弹出“保存图片”菜单，必须导出为 `<img>` 才支持长按保存。

```javascript
function loadImage(src) {
  return new Promise((resolve, reject) => {
    const img = new Image();
    // 跨域图片必须设置 anonymous，且图床响应头需返回 Access-Control-Allow-Origin
    img.crossOrigin = 'anonymous';
    img.onload = () => resolve(img);
    img.onerror = () => reject(new Error(`图片加载失败: ${src}`));
    img.src = src;
  });
}

async function generatePoster({ bgUrl, qrUrl, nickname }) {
  const width = 375;
  const height = 600;
  const dpr = Math.min(window.devicePixelRatio || 2, 3); // 封顶 3x，防止超大图内存溢出
  const canvas = document.createElement('canvas');
  canvas.width = width * dpr;
  canvas.height = height * dpr;

  const ctx = canvas.getContext('2d');
  ctx.scale(dpr, dpr);

  const [bg, qr] = await Promise.all([loadImage(bgUrl), loadImage(qrUrl)]);
  ctx.drawImage(bg, 0, 0, width, height);

  ctx.fillStyle = '#111827';
  ctx.font = 'bold 20px system-ui, sans-serif';
  // 禁止把未过滤的用户昵称拼接成 HTML，Canvas fillText 只绘纯文本
  ctx.fillText(String(nickname).slice(0, 12), 24, 480);
  ctx.drawImage(qr, width - 120, height - 120, 96, 96);

  // 转成 dataURL 赋给真实 <img>，支持长按保存
  return canvas.toDataURL('image/png');
}
```

**常见失败原因**：跨域图片未配置 CORS 头导致 `toDataURL()` 抛出 `SecurityError: Tainted canvases may not be exported`；iOS Safari 对超大 Canvas 面积有限制，因此需将倍率封顶至 `3`。

### 第 14 课 `【核心必学】` 移动端表单、短信倒计时与幂等防重提交

移动端输入易误触且弱网重发常见。表单交互必须做到 **前端基础校验 + 提交态锁定 + 后端严格校验与幂等键**：

```javascript
const submitBtn = document.getElementById('submitBtn');
let submitting = false;

async function handleSubmit(payload) {
  if (submitting) return;
  const phone = String(payload.phone || '').trim();
  if (!/^1\d{10}$/.test(phone)) {
    showTip('请输入正确的 11 位手机号');
    return;
  }
  submitting = true;
  submitBtn.disabled = true;
  submitBtn.textContent = '提交中...';
  const idempotencyKey = crypto.randomUUID ? crypto.randomUUID() : `${Date.now()}-${Math.random()}`;
  try {
    const res = await fetch('/api/signup', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Idempotency-Key': idempotencyKey,
      },
      body: JSON.stringify({ phone }),
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    showTip('提交成功');
  } catch (err) {
    showTip('网络异常，请稍后重试');
  } finally {
    submitting = false;
    submitBtn.disabled = false;
    submitBtn.textContent = '立即报名';
  }
}
```

- 短信验证码倒计时切忌只靠递增次数判断，应记录目标结束时间戳 `endAt = Date.now() + 60000`，避免切后台休眠后定时器暂停造成时间漂移。
- 手机键盘类型优化：手机号用 `inputmode="tel"`、验证码用 `inputmode="numeric" autocomplete="one-time-code"`。

---

## 阶段四：微信 H5、JSBridge 混合架构与安全合规（第 15–17 课）

### 第 15 课 `【核心必学】` 微信内置浏览器 H5：JS-SDK 与自定义分享卡片

按 [微信 JS-SDK 官方文档](https://developers.weixin.qq.com/doc/offiaccount/OA_Web_Apps/JS-SDK.html) 流程，前端与后端分工如下：

```text
[浏览器/微信] ──1. 发送当前页 URL (不含 # hash)──► [自家后端服务]
│ 2. 读取环境变量 AppID/AppSecret
│ 3. 缓存 access_token -> jsapi_ticket
│ 4. SHA-1 签名 (jsapi_ticket/noncestr/timestamp/url)
[浏览器/微信] ◄─5. 返回 appId/timestamp/nonceStr/sig ───┘
     │
▼ 6. wx.config(...) -> wx.ready(...) -> updateAppMessageShareData /
  updateTimelineShareData
```

**服务端签名核心逻辑（Node.js 示例，私钥严禁下发前端）**：

```javascript
const crypto = require('node:crypto');

function signJsSdk({ jsapiTicket, nonceStr, timestamp, urlWithoutHash }) {
  // 按微信官方要求严格字典序拼接字段
  const raw = `jsapi_ticket=${jsapiTicket}&noncestr=${nonceStr}&timestamp=${timestamp}&url=${urlWithoutHash}`;
  return crypto.createHash('sha1').update(raw, 'utf8').digest('hex');
}
```

**iOS vs Android 签名 URL 差异（高频排障点）**：
- **Android 微信（History 路由）**：每次切换路由，签名的 `url` 需取当前页 `location.href.split('#')[0]`；
- **iOS 微信（History 路由）**：部分版本以 **首次进入 SPA 时的落地页 URL** 作为签名基准，路由跳转后仍应以入口 URL 签名或整页刷新跳转。以真机实测与官方最新文档为准。

**微信生态合规红线**：
- 严禁设置“转发至 N 个群/朋友圈即可解锁奖励/抽奖”等诱导分享逻辑（易触发域名封禁）；
- 微信公众号后台须正确配置“JS 接口安全域名”，且生产使用 HTTPS。

### 第 16 课 `【进阶精通】` H5 与原生 App 混合开发（WebView JSBridge 白名单）

原生 App 可向 WebView 注入桥接对象（如 `window.NativeBridge`）或拦截自定义 URL Scheme。H5 侧必须做三层保护：**环境降级、方法白名单校验、超时释放**。

```javascript
const ALLOWED_METHODS = new Set(['scanQRCode', 'getLocation', 'closeWebView', 'shareCard']);

function callNative(method, params = {}, timeoutMs = 8000) {
  if (!ALLOWED_METHODS.has(method)) {
    return Promise.reject(new Error(`未授权的 JSBridge 方法: ${method}`));
  }
  const bridge = window.NativeBridge;
  if (!bridge || typeof bridge.invoke !== 'function') {
    return Promise.reject(new Error('当前不在 App WebView 环境，已走降级逻辑'));
  }

  return new Promise((resolve, reject) => {
    const callbackId = `cb_${Date.now()}_${Math.random().toString(36).slice(2, 8)}`;
    const timer = window.setTimeout(() => {
      delete window[callbackId];
      reject(new Error(`JSBridge 调用超时: ${method}`));
    }, timeoutMs);

    window[callbackId] = (rawResp) => {
      window.clearTimeout(timer);
      delete window[callbackId];
      try {
        const resp = typeof rawResp === 'string' ? JSON.parse(rawResp) : rawResp;
        resp && resp.code === 0 ? resolve(resp.data) : reject(new Error(resp?.message || '原生返回异常'));
      } catch (err) {
        reject(err);
      }
    };

    bridge.invoke(method, JSON.stringify({ ...params, callbackId }));
  });
}
```

**JSBridge 安全红线（前后端与客户端共同遵守）**：
- 原生端必须校验当前 WebView 加载页面的 **HTTPS 来源域名白名单**，严禁对任意第三方外链页面暴露支付、读取本地文件、获取 Token 等高危桥方法；
- 禁止暴露 `eval` / `execShell` 等通用执行桥接口。

### 第 17 课 `【核心必学】` H5 安全与隐私合规红线（XSS / CSRF / 隐私授权）

**常见漏洞对照表**：

| 风险类型 | 错误写法 | 正确写法 |
| :--- | :--- | :--- |
| URL 参数反射型 XSS | `el.innerHTML = '你好，' + params.get('name')` | `el.textContent = '你好，' + (params.get('name') \|\| '访客')` |
| 跳转链接开放重定向 | `location.href = params.get('next')` | 解析 `new URL()` 并仅允许同源或白名单 HTTPS 域名 |
| CSRF 跨站请求伪造 | 依赖默认 Cookie 无来源校验的写操作 | 后端校验 `Origin` / `Referer` + CSRF Token，Cookie 配 `SameSite=Lax; Secure; HttpOnly` |
| 抽奖/发券前端作弊 | 前端 JS `Math.random() < 0.1` 判定中奖 | 概率计算、库存扣减与发奖 100% 由后端事务与风控完成 |
| 违规隐私采集 | 打开页面即静默读取剪贴板/位置或默认勾选协议 | 展示清晰《隐私政策》，用户主动点击同意后再按最小必要原则申请权限 |
| 敏感参数泄露 | 把 `AppSecret`、API Key 写进前端或提交 Git | 敏感密钥只保存在服务端环境变量与 CI Secrets 中 |

---

## 阶段五：弱网性能优化、真机调试与毕业实战（第 18–20 课）

### 第 18 课 `【核心必学】` 弱网手机首屏加速与缓存策略

1. **图片瘦身与尺寸锁定**：统一转 WebP/AVIF，按显示尺寸 2x/3x 裁剪，非首屏图加 `loading="lazy"`，所有 `<img>` 写明 `width` / `height` 或 `aspect-ratio` 防止 CLS 抖动。
2. **关键 CSS 与脚本加载**：首屏 JS 添加 `defer`；非首屏弹窗、图表库采用动态 `import()` 按需拆分。
3. **HTTP 缓存配合（Nginx 示例）**：

```nginx
# 入口 HTML：协商缓存，确保发版后用户立即拿到最新资源清单
location = /index.html {
    add_header Cache-Control "no-cache";
}

# 带内容指纹哈希的静态资源：强缓存一年
location ~* \.(js|css|webp|avif|png|woff2)$ {
    add_header Cache-Control "public, max-age=31536000, immutable";
}
```

4. **预连接与降级**：对核心接口域名或图片 CDN 适当加 `<link rel="preconnect" href="https://cdn.example.com" />`（数量控制在 2–3 个以内），并准备接口超时骨架屏与“点击重试”按钮。
5. **弱网验证**：在 Chrome DevTools Network 选择 `Slow 4G` / `Fast 3G` 测试 LCP、资源瀑布与交互响应，而不是只看千兆光纤环境。

### 第 19 课 `【核心必学】` 手机真机调试全流程（Windows / macOS）

| 调试方式 | 适用系统与设备 | 操作步骤 |
| :--- | :--- | :--- |
| 局域网预览 | Win/Mac + 任意手机 | 启动本地静态服务（仅局域网测试用，勿暴露公网）→ 手机连同一 Wi-Fi 访问 `http://<局域网IP>:<端口>` → 测完立即停服务 |
| Android 远程调试 | Win/Mac + Android 手机 | 手机开启“开发者选项 → USB 调试” → 数据线连电脑 → 桌面 Chrome 打开 `chrome://inspect/#devices` 审查 WebView |
| iOS 远程调试 | macOS + iPhone | iPhone 设置 → Safari → 高级 → 开启“网页检查器” → 数据线连 Mac → Mac Safari “开发”菜单选择对应页面 |
| 微信开发者工具 | Win/Mac | 切换至“公众号网页调试”模式测试 OAuth（第三方授权登录框架） 授权与 JS-SDK 报错码，最终再扫真机二维码确认 |
| whistle 抓包代理 | Win/Mac + 任意手机 | 手机 Wi-Fi 配置电脑代理并按官方指引信任测试证书，抓包完毕关闭代理并移除临时证书 |

**安全提示**：本地测试服务默认仅在可信局域网短时开启，绝不将含测试账号或内部接口的页面暴露至公网。

### 第 20 课 `【求职考证】` 毕业实战：移动端活动 / 个人名片 H5 验收清单

交付一个同时通过以下 7 项检查的单页 H5 作品：
1. `viewport-fit=cover` + `env(safe-area-inset-*)` + `100dvh` 渐进增强，刘海屏与底部横条无遮挡；
2. `320px`、`375px`、`430px` 竖屏及 `768px` 平板均无横向滚动条，输入框计算字号 `≥ 16px`；
3. 至少实现 1 个 GPU 合成层入场动画（含 `prefers-reduced-motion`）与 1 个高清 DPR Canvas 分享图导出为 `<img>`；
4. 表单具备手机号校验、防重提交锁定、`Idempotency-Key` 与弱网错误重试态；
5. 若接入微信 JS-SDK 或 JSBridge，具备非微信/非 App 浏览器环境优雅降级与方法白名单；
6. 严防 XSS：使用 URL 参数 `?name=<img src=x onerror=alert(1)>` 实测不执行任何脚本；
7. 部署至 HTTPS 静态托管并在 iOS/Android 实机或远程调试环境复核，记录未实测项为“待真机复测”。

---

> **配套实战工程**：[taskhub-fullstack](../../projects/taskhub-fullstack/README.md) 可直接运行。建议动手：用手机访问离线 H5，检查触控、输入和静态缓存。

#### Lv1｜零基础最小版（10 分钟跑通）

**做什么**：复制一个离线单页活动 H5，手机安全区不遮内容，姓名只按纯文本显示，提交按钮在请求期间锁定。

最低版本：任意现代浏览器；本地可用 `Python 3.12+` 启静态服务。建目录并创建文件：

```bash
mkdir h5-invite && cd h5-invite
```

完整代码 `index.html`：

```html
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
  <title>周五分享会</title>
  <style>
    * { box-sizing: border-box; }
    body { margin: 0; min-height: 100dvh; font: 16px/1.6 system-ui; background: #f4f7fb; }
    main {
      max-width: 42rem; margin: auto; padding: 24px 16px;
      padding-bottom: calc(24px + env(safe-area-inset-bottom));
    }
    .card { background: #fff; border-radius: 16px; padding: 20px; }
    input, button { width: 100%; min-height: 48px; font: inherit; }
    button:disabled { opacity: .55; }
  </style>
</head>
<body>
  <main>
    <section class="card" aria-labelledby="title">
      <h1 id="title">周五分享会</h1>
      <p id="hello">欢迎参加</p>
      <form id="joinForm">
        <label for="name">怎么称呼你</label>
        <input id="name" name="name" autocomplete="name" maxlength="20" required>
        <button type="submit">确认报名</button>
      </form>
      <p id="status" role="status"></p>
    </section>
  </main>
  <script>
    const params = new URLSearchParams(location.search);
    const name = params.get("name") || "朋友";
    // textContent 把尖括号当普通文字，URL 注入不会变成可执行标签
    document.querySelector("#hello").textContent = `欢迎 ${name}`;
    const form = document.querySelector("#joinForm");
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      const button = form.querySelector("button");
      button.disabled = true;
      document.querySelector("#status").textContent = "提交中";
      const body = new URLSearchParams({ name: form.elements.name.value.trim() });
      // 锁定按钮并带幂等键，弱网双击不会制造两条报名
      const response = await fetch("/api/join", {
        method: "POST",
        headers: { "Idempotency-Key": crypto.randomUUID() },
        body,
      });
      document.querySelector("#status").textContent = response.ok ? "报名成功" : "请稍后重试";
      button.disabled = false;
    });
  </script>
</body>
</html>
```

运行命令：`python -m http.server 8080`，访问 `http://127.0.0.1:8080/?name=小林`。预期输出：页面显示“欢迎 小林”、表单可键盘操作，提交时读取网络面板中的 `Idempotency-Key`。

**故意改错**：把欢迎语的 `textContent` 改成 `innerHTML`，再访问 `?name=<img src=x onerror=alert(1)>` 会触发脚本；原因是未编码的用户输入进入 HTML 解析器；修法：恢复 `textContent`，服务端也不回显未转义 HTML。

#### Lv2｜进阶升级（正规大厂目录结构）

```text
h5-campaign/
├── src/features/activity/{ui,state,api,types}/
├── src/shared/{http,safe-text,viewport}/
├── public/{robots.txt,manifest.webmanifest}
├── tests/e2e/                 # 真机或 Playwright 场景，不直接发布
├── scripts/check-size.mjs
└── .github/workflows/h5.yml
```

| 层 | 职责 | 风险边界 |
|---|---|---|
| UI | 首屏、表单、状态提示 | 不拼接 URL 到 HTML |
| State/API | 提交锁、取消旧请求、幂等键 | 不把令牌写 localStorage |
| Shared | 文本转义、错误映射、视口策略 | 不依赖宿主环境私有对象 |

关键增量 `src/features/activity/api/join.mjs`：可取消请求与稳定错误语义。

```js
export function createJoinClient({ endpoint, fetchImpl = fetch }) {
  let active = null;
  return async function join(payload) {
    active?.abort();
    active = new AbortController();
    const idempotencyKey = crypto.randomUUID();
    // 新提交取消旧请求，避免慢响应回来覆盖用户刚填的结果
    const response = await fetchImpl(endpoint, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Idempotency-Key": idempotencyKey,
      },
      body: JSON.stringify({ name: String(payload.name || "").trim() }),
      // 组合“新提交取消旧请求”和单次 8 秒超时，慢接口不能永久锁住表单
      signal: AbortSignal.any([active.signal, AbortSignal.timeout(8000)]),
    });
    const data = await response.json();
    // HTTP 成功不等于业务成功，必须再检查稳定错误码
    if (!response.ok || data.code !== "OK") {
      throw new Error(data.code || `HTTP_${response.status}`);
    }
    return data;
  };
}
```

#### Lv3｜准上线加固门禁（5 项）

- **视口与触控**：`viewport-fit=cover`、`100dvh`、安全区和 16px 输入字号齐全；在 320px、375px、430px 与平板宽度无横向滚动，横竖屏切换不丢表单内容。
- **会话与密钥**：接口令牌只在 HTTPS 同站 Cookie 中由服务端管理，源码无 AppSecret；外部链接加 `noopener noreferrer`，页面配置严格 CSP，禁止内联脚本的正式版改用 nonce。
- **稳定性**：提交使用幂等键、超时与 AbortController，按钮锁覆盖请求全程；弱网失败保留输入，重试不重复报名，离线首页壳与接口错误分别展示。
- **兼容与可访问**：语义标题、标签关联、焦点可见、状态区 `role=status` 完整；微信/App Bridge 不存在时自动降级，不能调用未声明的宿主 API。
- **发布与回滚**：CI 检查 HTML 解析、JS 语法、静态资源体积与敏感字段；产物按内容哈希缓存，发布保留上一版 `index.html` 与资源清单，异常时先回滚入口。
- **可测验收**：① 恶意 `name` 参数只显示文字且控制台零执行；② 4 个目标宽度均 `scrollWidth == clientWidth`，连续点击提交只产生一个服务端业务单。
- 简历量化句：交付移动 H5 活动页，覆盖 4 种视口、首屏资源压缩至 68 KB，防重复提交与 XSS 回归 0 缺陷，弱网提交成功率达到 98%。

## 附录

### 附录 A 移动端 H5 上线前 12 项必检清单

| 序号 | 检查项 | 通过标准 |
| :--- | :--- | :--- |
| 1 | `viewport-fit=cover` + `safe-area` | 刘海屏与底部 Home 横条不遮挡吸顶/吸底控件 |
| 2 | `100dvh` + `visualViewport` | 浏览器地址栏收放及键盘弹起不截断操作区 |
| 3 | 输入框 `font-size ≥ 16px` | iOS 聚焦输入框不强行缩放页面 |
| 4 | 无横向溢出 | `320px / 375px / 430px` 均不左右晃动 |
| 5 | 图片 `2x/3x` + WebP + 宽高 | 高分屏清晰、弱网加载快、无 CLS 抖动 |
| 6 | 视频 `muted playsinline` | 用户点击可播，不强制黑屏全屏 |
| 7 | 弹窗防滚动穿透 | 遮罩打开后背景列表不跟随滚动 |
| 8 | 抽奖/鉴权/签名在后端 | 前端零私钥、零可篡改中奖逻辑 |
| 9 | URL 参数 XSS 防护 | `?msg=<script>` 不触发脚本执行 |
| 10 | JSBridge 白名单与来源校验 | 仅受信任 HTTPS 域名可调允许列表桥方法 |
| 11 | 微信合规与真实分享 | 无诱导转发违规话术，HTTPS 安全域名已配 |
| 12 | 缓存策略与监控兜底 | HTML `no-cache`，哈希静态资源长缓存，生产关闭调试面板 |

### 附录 B 移动端 H5 常用 CSS 代码片段速查

```css
/* 1. 移动端基础触控与防闪烁 */
html { -webkit-text-size-adjust: 100%; -webkit-tap-highlight-color: transparent; }
button, a { touch-action: manipulation; }

/* 2. 全面屏安全区吸底 */
.safe-bottom {
  padding-bottom: calc(12px + constant(safe-area-inset-bottom));
  padding-bottom: calc(12px + env(safe-area-inset-bottom, 0px));
}

/* 3. 动态视口高度 */
.full-h { height: 100vh; height: 100dvh; }

/* 4. 横向滑动标签栏（无滚动条） */
.h-tabs { display: flex; flex-wrap: nowrap; overflow-x: auto; scrollbar-width: none; }
.h-tabs::-webkit-scrollbar { display: none; }

/* 5. 高清 1px 底线 */
.hairline-b { position: relative; }
.hairline-b::after {
  content: ""; position: absolute; left: 0; right: 0; bottom: 0;
  height: 1px; background: rgba(0, 0, 0, 0.12);
  transform: scaleY(0.5); transform-origin: 0 100%;
  pointer-events: none;
}

/* 6. 防止长英文/URL 撑破容器 */
.break-safe { overflow-wrap: anywhere; word-break: break-word; }
```

### 附录 C：可运行阶梯实验与验收指南（含失败路径）

#### C1 诚实证据边界声明

- 本附录提供纯离线单文件 `mobile_h5_lab.html`（无 CDN/无外链/无框架），可双击在桌面 Chrome/Edge 打开，也可经局域网投递至手机。
- **未在本机执行浏览器与真机/微信 WebView 实测**：`100dvh`、软键盘、`safe-area-inset` 与 XWeb 行为随 iOS/Android 微信版本而变化，**以 Apple/微信官方文档和真机复测为准**。没有真机实测数据前标注“待真机复测”，不编造帧率数字。

#### C2 阶梯实验（4 个递进）

**实验 1：viewport + `safe-area-inset-bottom`**

```html
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<style>
  .bottom-bar {
    position: fixed; left: 0; right: 0; bottom: 0;
    padding-top: 12px;
    padding-bottom: calc(12px + env(safe-area-inset-bottom, 0px));
    background: #ffffff;
  }
</style>
```

**检查方法**：DevTools 设备工具栏切换为带底部横条的全面屏机型，查看计算样式。**失败路径**：漏写 `viewport-fit=cover` 导致 `env(...)` 恒为 `0px`，按钮被底部横条遮挡。

**实验 2：iOS `16px` 输入框防放大 + `100dvh` + `visualViewport`**

```html
<input id="search" type="search" style="font-size: 16px;" placeholder="搜索内容" />
<style>
  .hero { min-height: 100vh; min-height: 100dvh; }
  .overlay { overscroll-behavior: contain; }
</style>
<script>
  const vv = window.visualViewport;
  function fit() {
    document.documentElement.style.setProperty('--vvh', vv ? `${vv.height}px` : '100dvh');
  }
  if (vv) vv.addEventListener('resize', fit);
  window.addEventListener('resize', fit);
  fit();
</script>
```

**失败路径**：输入框字号设为 `14px` 在 iOS 聚焦后触发页面自动放大；仅写 `100vh` 在地址栏展开或软键盘弹起时底部按钮被裁切。

**实验 3：微信 WebView / `XWeb` 常见差异对照**
- **视频内联**：`<video src="..." playsinline webkit-playsinline x5-video-player-type="h5-page" controls preload="metadata"></video>`；漏 `playsinline` 在 iOS 会强制全屏。
- **点击响应**：添加 `touch-action: manipulation`；避免依赖 `:hover` 表达核心交互（移动端触控后 `:hover` 易粘滞）。
- **滚动穿透**：弹层开启时给 `body` 锁定滚动并给弹层自身加 `overscroll-behavior: contain`。
- **强缓存更新**：静态脚本与样式文件名带 contenthash 或查询版本号 `?v=20261229`，避免用户长期命中旧包。
- **其他边界**：关注 `position: fixed` 在键盘弹起时的重绘位置、`localStorage` 在隐私模式/被系统清理时的容错、`text-size-adjust: 100%`。

**实验 4：性能预算与调试路径**
- Core Web Vitals 目标参考：`LCP ≤ 2.5s`、`CLS ≤ 0.1`、`INP ≤ 200ms`（以 web.dev 官方定义为准）；首屏压缩后 JS 尽量控制在 `170KB` 以内。
- 调试路径：微信开发者工具「真机调试」/ 测试环境 `vConsole` / Android `chrome://inspect` / macOS Safari 网页检查器。未在真机测过时标注“待真机复测”。

#### C3 常见翻车排查表

| 症状 | 根因 | 排查方法 | 正确修复 |
| :--- | :--- | :--- | :--- |
| iPhone 聚焦输入框自动放大 | 输入框 `font-size < 16px` | DevTools 检查 input computed style | `font-size: 16px` |
| 底部按钮被 Home 横条遮挡 | 缺 `viewport-fit=cover` 或 `safe-area` | 检查 `env()` 计算值是否为 0 | 补 `viewport-fit=cover` + `padding-bottom: env(...)` |
| 页面底部截断或多出滚动 | `100vh` 按最大视口计算 | 对比地址栏展开/收起高度 | 改用 `100dvh` 配合 `visualViewport` |
| iOS 视频点击即全屏 | 缺 `playsinline` | 检查 `<video>` 属性 | 加 `playsinline webkit-playsinline` |
| 弹层滑动带动背后列表 | 滚动穿透 | 检查 body 与弹层 CSS | `overscroll-behavior: contain` + 锁定 body 滚动 |
| 发版后用户仍看到旧 JS | HTML 被强缓存或静态资源无指纹 | 检查 Network 响应头 `Cache-Control` | HTML `no-cache`，静态资源带 contenthash |
| Canvas 导出海报报 `SecurityError` | 跨域图片未设 CORS | 检查 Console 与响应头 | `img.crossOrigin='anonymous'` + 图床配 CORS |
| JS-SDK `invalid signature` | URL 含 `#hash` 或 iOS SPA 落地 URL 不一致 | 打印实际参与签名的 URL 对账 | 去掉 `#` 后部分；核对 iOS 入口 URL |

#### C4 验收问题（4 题，先思考再展开）

<details>
<summary>1. `viewport-fit=cover` 与 `env(safe-area-inset-bottom)` 是什么关系？</summary>
必须同时在 viewport Meta 中设置 `viewport-fit=cover`，`env(safe-area-inset-bottom)` 才会返回刘海屏底部横条的真实安全距离（否则返回 `0px`）。
</details>

<details>
<summary>2. 为什么 iOS 输入框需要 `font-size ≥ 16px`？`100dvh` 解决什么问题？</summary>
iOS Safari 在输入框字号小于 16px 时会在聚焦时强制缩放页面；`100dvh` 随移动浏览器地址栏收放动态变化，避免 `100vh` 裁切底部操作栏；软键盘不触发 `dvh` 缩小时需配合 `visualViewport.height`。
</details>

<details>
<summary>3. 微信 WebView 四个高频坑与对策是什么？</summary>
① 视频缺 `playsinline` 强制全屏；② 点击延迟或 hover 粘滞用 `touch-action: manipulation`；③ 弹层滚动穿透用 `overscroll-behavior: contain`；④ 静态强缓存用 contenthash 与 HTML `no-cache`。
</details>

<details>
<summary>4. JSBridge 为什么必须做来源校验与方法白名单？</summary>
若 WebView 加载了不受信任的第三方页面且桥接无校验，攻击页面即可越权调用扫码、定位、读取信息或支付等原生能力；须同时限定 HTTPS 域名白名单与允许方法集合。
</details>

#### R3 定向补强 · mobile-h5-course

##### 反适用边界：什么时候不要用
不要把 `user-scalable=no` 当固定设计稿的保险，它会阻断低视力用户缩放；应通过响应式布局容纳 200% 文字。整站简单图文能靠流式布局完成时，不必用 `rem` 加启动脚本动态改根字号；只有明确的设计比例才用 `vw`/`clamp()`，并保留字号下限。刘海屏安全区只影响贴边且覆盖到屏幕的设备区域，普通正文容器不必到处加 padding。分享、选取图片等微信能力必须用已配置的 JS-SDK 和签名域，普通浏览器 H5 不应假定接口存在；支付页在浏览器中应改用服务端跳转或受支持渠道。Canvas 海报需要处理跨域图片与设备像素比，不能用 DOM 截图接口假装所有浏览器一致。

## 实战要点与随身工具箱

### 一、核心实战 3 条要点
1. 移动端 H5 三个高频真机问题：`100vh` 改 `100dvh`（并兜底 `visualViewport`）、输入框字号 `≥ 16px`、吸底控件加 `env(safe-area-inset-bottom)`。
2. 微信内置浏览器与 iOS/Android WebView 的差异无法靠桌面模拟器替代；涉及分享、音视频、长按存图与软键盘时必须在真机核验。
3. 性能与安全并重：图片转 WebP + 固定尺寸防 CLS，URL 参数一律 `textContent` 防 XSS，签名与抽奖逻辑全部置于服务端。

### 二、常见问题与排查顺序
- **现象**：iOS 聚焦输入框放大、底栏被横条或地址栏遮挡、微信 History 路由 JS-SDK 签名失败。
- **排查顺序**：① 核查 `viewport-fit=cover` 与输入框 `font-size`；② 将 `100vh` 替换为 `100dvh` 并补安全区 padding；③ 对比 Android 当前 URL 与 iOS 首次进场 URL 的签名入参；④ 检查 Network 响应头与 XSS/CORS 报错。

### 三、随身工具箱与排查口诀
- 工具：`vConsole` / `Eruda`（测试环境按需开启）、`whistle` / `Charles`（真机抓包）、Chrome `chrome://inspect`、macOS Safari Web Inspector、Lighthouse Mobile。
- 口诀：配齐 `viewport-fit=cover` → 输入框守住 `16px` → 高分图走 WebP + `srcset` → 桥接与签名守白名单 → 最终真机核验软键盘、滚动与缓存。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`SDK`** | Software Development Kit | 软件开发工具包：打包好可直接调用的代码库与文档 |
| **`HTTPS`** | HTTP Secure | 加了 TLS 锁的加密网页协议，防窃听防篡改 |
| **`XSS`** | Cross-Site Scripting | 跨站脚本攻击：往网页塞恶意 JS 偷凭证或冒充操作 |
| **`WebP`** | Web Picture Format | 体积小加载快的现代网页图片格式 |
| **`CORS`** | Cross-Origin Resource Sharing | 浏览器同源安全放行规则，前后端不同域名常报它 |
| **`CLS`** | Cumulative Layout Shift | 累积布局偏移：加载时元素乱跳的程度（越接近 0 越好） |
| **`CSRF`** | Cross-Site Request Forgery | 跨站请求伪造：坏网站借已登录浏览器偷发请求 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`SVG`** | Scalable Vector Graphics | 矢量图格式：无限放大不模糊，适合图标 Logo |
| **`SPA`** | Single Page Application | 单页应用：点菜单不整页刷新，只换局部内容 |
| **`LCP`** | Largest Contentful Paint | 最大内容绘制时间：衡量网页核心内容加载快慢 |
| **`CDN`** | Content Delivery Network | 内容分发网络：把静态资源缓存到离用户最近的节点加速 |
| **`OAuth`** | Open Authorization | 第三方授权协议（如微信/GitHub 登录而不交出密码） |
| **`LTS`** | Long-Term Support | 长期支持稳定版，生产项目优先选它 |


### 精通级毕业验收项目与交付标准（移动端 H5 页面与微信 H5 开发实战教程）

- **综合实战任务**：完成一次工程化构建优化：含类型校验、打包分析、首屏指标与自动化回归脚本。核心检验术语：`SDK`、`HTTPS`、`XSS`、`WebP`。
- **安全与边界红线**：锁死依赖版本并核验生产产物不含源码映射敏感信息。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 产出优化前后对比数据（包体积/LCP/INP 或用例通过率） | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 盲目装一堆插件却说不清哪项改动真正降低了体积或耗时 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |

## 专题精修：移动端 H5的关键判据与可复现验收

### 现行基线

- 以现代 iOS Safari、Android Chrome 与微信内置浏览器为准：设置标准 viewport 与 viewport-fit=cover，布局使用响应式 CSS、rem/clamp/vw 的组合，满屏优先 100dvh，并读取 env(safe-area-inset-*)。旧教程只写固定 750px rem 脚本或 100vh 的方案必须说明局限，并以真机、软键盘和横竖屏验收。

### 版本与高风险纠偏

- 物理像素是设备实际发光单元，CSS 逻辑像素是布局单位；DPR=3 时 1 个 CSS 像素可对应 3×3 个物理像素，不能把截图分辨率直接当 CSS 宽度。
- rem 基于根字号，vw 基于视口宽度；只锁定一个固定 vw/rem 方案容易在横屏、平板、字体缩放和可访问性设置下失真。
- 100vh 在移动浏览器过去不等于软键盘后的可见高度；满屏容器用 100dvh，并提供 100vh 回退，关键按钮不得被地址栏或 Home 条盖住。
- 安全区必须在 viewport 中声明 viewport-fit=cover 后，再用 env(safe-area-inset-bottom) 等变量加 padding；只加固定 44px 不是通用方案。
- transform: translate/scale 是 2D 视觉变换，常可进入合成层减少重排；不要为了动画随意堆 will-change，也不能假设任何 transform 都自动合成。

### 易混概念对照

| 易混概念 A | 易混概念 B | 核心区别 | 实战取舍 |
| :--- | :--- | :--- | :--- |
| 物理像素 | CSS 逻辑像素 | 物理像素描述硬件采样网格 | CSS 像素是布局和点击尺寸单位，二者由 DPR 关联，截图验收必须说明设备倍率。 |
| rem | vw | rem 随根字号并可尊重用户设置 | vw 直接跟视口宽度走。常把 clamp、rem 与少量 vw 组合，而不是全页只用一种单位。 |
| 100vh | 100dvh | vh 是初始视口高度的静态单位 | dvh 随动态工具栏伸缩。移动端满屏布局优先 dvh 并提供 vh 回退。 |
| safe-area padding | 固定底部像素 | 安全区按设备实际内边距变量计算 | 固定像素不能覆盖刘海、横屏圆角与 Home 条的差异。 |
| transform 动画 | 改变 left/top | transform/opacity 通常更容易由合成器处理 | 改 left/top/width 可能触发布局与绘制，必须先看 Performance。 |

### 术语核对

| 术语 | 英文全称 | 工程含义 |
| :--- | :--- | :--- |
| DPR | Device Pixel Ratio | 物理像素与 CSS 逻辑像素的数量比 |
| Viewport | Visual Viewport | 浏览器可视区域与布局视口的桌面/移动协作模型 |
| rem | Root em | 相对根元素 font-size 的长度单位 |
| vw | Viewport Width | 相对布局视口宽度的 1% 的长度单位 |
| dvh | Dynamic Viewport Height | 随地址栏、软键盘等动态工具栏变化的视口高度单位 |
| Safe Area | Safe Area Insets | 刘海、圆角、Home 指示条等需要避让的系统区域 |

### 最小验证命令

```bash
python -m http.server 8000
# 预期：本地 HTTP 服务启动，真机通过同一局域网地址访问
DevTools → Toggle device toolbar
# 预期：模拟宽度、DPR、触摸和旋转，但真机仍需单独验收
window.visualViewport?.height
# 预期：在 Console 观察软键盘/缩放时可视高度变化
getComputedStyle(document.documentElement).fontSize
# 预期：确认浏览器实际计算出的根字号
```

### 操作顺序与通过证据

1. **建立 viewport 与安全区**：在 head 写入 width=device-width、initial-scale=1、viewport-fit=cover；底部固定栏同时写 padding-bottom: max(12px, env(safe-area-inset-bottom))。 通过证据：竖屏、横屏和 Home 条机型上按钮都可点击，内容未被安全区盖住。
2. **核对像素与 DPR**：在 DevTools 设置 iPhone 宽度与 DPR，读取 screen.width、内层宽度与 devicePixelRatio，记录 CSS 宽度而不只记录截图。 通过证据：布局按逻辑宽度变化，1px 线不因 DPR 变成视觉粗线，截图标明倍率。
3. **验收 rem/vw 与动态高度**：给标题使用 rem/clamp，给少量容器使用 vw；把根字号放大到 200%，再打开软键盘观察 visualViewport 与 dvh 容器。 通过证据：文本不截断、按钮可滚动到、满屏容器不超出动态视口。
4. **验证动画与触控**：在 hover 不存在的设备上用 pointerdown/click，给卡片只动画 transform/opacity；打开 Performance 录制一次交互。 通过证据：动画无明显长任务和布局抖动，按钮目标充足，减少动态效果模式可用。

### 工具链选择

| 工具链 | 验证动作 | 通过证据 |
| :--- | :--- | :--- |
| Chrome Android DevTools | USB 调试或 DevTools 设备模拟 | 逻辑尺寸、DPR、触摸与网络节流可观察 |
| Safari Web Inspector | 在受支持 Mac/设备组合检查视觉视口 | 软键盘、安全区与 iOS 特定兼容通过 |
| 微信开发者工具 H5 预览 | 核对内置浏览器与 JS-SDK 域名配置 | 分享/授权链路按正式配置降级 |
| 真机局域网服务 | `python -m http.server 8000 --bind 0.0.0.0` | 仅测试网络可访问，记录手机型号/系统/浏览器 |

### 结构、内存与执行链图解

#### 物理像素到 CSS 逻辑像素

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 物理像素到 CSS 逻辑像素                                                        │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 设备物理分辨率与 DPR                                                    │
│                                       ▼                                        │
│ [处理] 浏览器用 CSS px 布局                                                    │
│                                       ▼                                        │
│ [处理] 1 CSS px 映射为 DPR×DPR 物理像素                                        │
│                                       ▼                                        │
│ [输出] 截图与真机均记录设备/DPR                                                │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### Viewport 三层关系

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Viewport 三层关系                                                              │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 布局视口决定 CSS 布局宽度                                               │
│                                       ▼                                        │
│ [处理] 视觉视口受缩放/地址栏影响                                               │
│                                       ▼                                        │
│ [处理] 理想视口由 meta viewport 设置                                           │
│                                       ▼                                        │
│ [输出] visualViewport 反馈键盘与缩放变化                                       │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### rem 与 vw 适配取舍

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ rem 与 vw 适配取舍                                                             │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] rem 跟随根字号并尊重用户缩放                                            │
│                                       ▼                                        │
│ [处理] vw 随视口宽度线性变化                                                   │
│                                       ▼                                        │
│ [处理] clamp 给流体尺寸上下界                                                  │
│                                       ▼                                        │
│ [输出] 横竖屏/平板/长文本重新验收                                              │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 100dvh 与安全区布局

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 100dvh 与安全区布局                                                            │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] vh 作为兼容回退                                                         │
│                                       ▼                                        │
│ [处理] dvh 跟随动态工具栏计算高度                                              │
│                                       ▼                                        │
│ [处理] padding 读取 env(safe-area-inset-*)                                     │
│                                       ▼                                        │
│ [输出] 底部操作条保持可点击且不被遮挡                                          │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 触摸命中与 44px 目标

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 触摸命中与 44px 目标                                                           │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 先识别 pointer/touch 能力                                               │
│                                       ▼                                        │
│ [处理] 点击目标留足逻辑像素尺寸与间距                                          │
│                                       ▼                                        │
│ [处理] 按钮在缩放下仍可见                                                      │
│                                       ▼                                        │
│ [输出] 键盘与读屏保留相同操作路径                                              │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 2D transform 合成层动画

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 2D transform 合成层动画                                                        │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 改变 transform/opacity                                                  │
│                                       ▼                                        │
│ [处理] 浏览器可把独立层交给合成器                                              │
│                                       ▼                                        │
│ [处理] 主线程只处理状态与事件                                                  │
│                                       ▼                                        │
│ [输出] Performance 面板确认无布局抖动                                          │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 响应式图片与懒加载

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 响应式图片与懒加载                                                             │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 按布局选择 srcset/sizes                                                 │
│                                       ▼                                        │
│ [处理] 首屏关键图 eager/high priority                                          │
│                                       ▼                                        │
│ [处理] 折叠下方图片 lazy 解码                                                  │
│                                       ▼                                        │
│ [输出] 固定宽高或 aspect-ratio 防 CLS                                          │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 微信 H5 JS-SDK 分享链路

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 微信 H5 JS-SDK 分享链路                                                        │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 业务页面完成加载                                                        │
│                                       ▼                                        │
│ [处理] 后端安全签名而非前端存 AppSecret                                        │
│                                       ▼                                        │
│ [处理] wx.config 校验域名与权限                                                │
│                                       ▼                                        │
│ [输出] 分享回调记录可观测结果并降级普通分享                                    │
└────────────────────────────────────────────────────────────────────────────────┘
```

### 可运行案例：安全区底部操作条与 2D 变换

```html
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<style>
  .panel {
    min-height: 100vh;
    min-height: 100dvh;
    padding: 1rem 1rem calc(5rem + env(safe-area-inset-bottom));
  }
  .action {
    position: fixed;
    inset: auto 0 0;
    padding: .875rem 1rem calc(.875rem + env(safe-area-inset-bottom));
  }
  .card { transition: transform .18s ease; }
  .card:active { transform: scale(.98); }
  @media (prefers-reduced-motion: reduce) { .card { transition: none; } }
</style>
<main class="panel"><article class="card">移动端内容</article></main>
<button class="action">下一步</button>
```

**预期结果**：竖屏与横屏下内容可滚动到末尾；Home 指示条不遮按钮；无 hover 的手机点击卡片有轻量反馈；减少动态效果开启后动画停用；DevTools 显示按钮实际命中尺寸充足。

### 真实报错与修复

- **页面在手机上按 980px 缩小**：缺少或写错 meta viewport；检查 Device Toolbar 的 Icons 与页面宽度，使用 width=device-width。
- **底部按钮被 Home 条遮住**：未使用 safe-area 或固定定位未考虑动态视口；检查 viewport-fit、env() 与底栏 padding，旋转后复验。
- **软键盘弹起后弹层错位**：只监听了 window.resize 或使用旧 vh 计算；改看 visualViewport.height/resize，并保留可滚动区域和 focus 管理。
- **hover 按钮点击无效**：只绑定 mouseover/click 且适配不完整；检查元素遮挡、pointer-events、touch-action 与真实触摸事件。

### 老工程师的边界提醒

- 设计稿 750 宽只是设计坐标，最终尺寸要映射到 CSS 逻辑宽度与设备 DPR；不能把 750 直接当所有手机的布局宽度。
- 软键盘高度不应写死；表单聚焦后只确保输入与主操作可滚动到，并在关闭键盘时恢复布局。
- 合成层不是免费：过度提升会吃内存并降低栅格质量，最终以目标机 Performance/Memory 记录为准。
- 微信 H5 JS-SDK 的签名必须由服务端生成，前端只拿到短期配置；分享成功/失败都要有降级路径和日志指标。

> [!WARNING]
> **安全与合规边界**：定位、相机、麦克风、剪贴板等能力必须按需申请并说明目的，拒绝后保留降级；不得绕过系统权限、注入宿主页面或窃取用户数据。H5 页面、图标、字体与第三方 SDK 须核验来源、许可证与隐私政策，令牌按最小权限保管。
