# 移动端 H5 页面与微信 H5 开发实战教程（20 课 + 2 附录）

> **官方下载、环境安装与权威文档直链**（适配基线：`HTML5 / CSS env() / dvh / 微信 JS-SDK` · 核验 `2026-12`）：[MDN CSS 视口单位](https://developer.mozilla.org/en-US/docs/Web/CSS/length) · [MDN env() 安全区](https://developer.mozilla.org/en-US/docs/Web/CSS/env) · [微信 JS-SDK 官方文档](https://developers.weixin.qq.com/doc/offiaccount/OA_Web_Apps/JS-SDK.html) · [VS Code 官网](https://code.visualstudio.com/download)  
> *安全提示：一律从上方 `https://` 官方文档核对接口与参数；涉及微信授权/支付/签名私钥必须放后端，绝不写死在前端 JS。*

> **课程分工**：通用 HTML5 语义、Flex/Grid 与 ES6+ 语法已在 [HTML/CSS/JS 前端底座](../html-css-js-foundation/HTML_CSS_JS_零基础到实战教程.html) 讲透；本课只专注 **“手机端真机打开的 H5 活动页、微信内嵌页、混合 WebView 页面”** 的适配、交互、踩坑与性能上线实战！

## 阶段一：搞懂 H5 概念与屏幕适配底层（第 1–5 课）

### 第 1 课 `【零基础必修】` 中文职场里的“H5”到底指什么？

**大白话区分**：
- 技术标准上的 **HTML5**：网页最新语言规范；
- 互联网工作里的 **“做个 H5”**：特指 **跑在手机浏览器、微信、App 内嵌 WebView 里的轻量网页**（如活动落地页、报名表、年终账单翻页、商品详情页、邀请海报页）。

**H5 vs 小程序 vs 原生 App 怎么选**：
- **H5**：免安装、点开即看、跨平台发一条链接就能传播、随时热更新，但调用底层硬件能力弱；
- **小程序**：在微信/支付宝内体验更接近原生、留存入口强，但需审核发布；
- **原生 App**：性能与硬件权限最强，但开发成本与拉新门槛最高。

<details>
<summary>自测：老板让你明天做一个“双十一抽奖活动页，发朋友圈和微信群里转发”，最适合先用什么做？</summary>
移动端 **H5 页面**！传播链路最短、不用等应用商店审核、发现文案错字改完部署立刻全网生效。
</details>

### 第 2 课 `【零基础必修】` 灵魂第一行：`viewport` 与 `viewport-fit=cover`

不写 viewport Meta 的网页在手机上会被浏览器当成 980px 电脑网页缩成蚂蚁字！

```html
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
<meta name="format-detection" content="telephone=no" />
```
- `width=device-width, initial-scale=1.0`：按手机逻辑宽度渲染，不乱缩放；
- `viewport-fit=cover`：让页面铺满刘海屏/灵动岛区域，配合后续 `env(safe-area-inset-*)` 避让；
- `format-detection="telephone=no"`：防止 iOS 把订单号/日期误识别成可拨打电话的蓝色链接。

### 第 3 课 `【核心必学】` 物理像素、CSS 逻辑像素与 DPR（为什么图片发糊？）

- **逻辑像素（CSS px）**：如 iPhone 常见 `390px` 宽；
- **物理像素**：屏幕上真正的发光点（如 `1170px`）；
- **DPR（设备像素比）= 物理像素 ÷ 逻辑像素**（常见 `2x`、`3x`）。

**铁律**：给 `100×100` CSS 区域放图，至少准备 **`200×200`（2x）或 `300×300`（3x）** 的清晰图（优先 WebP/AVIF 压体积），否则在高分屏手机上像打了马赛克。

### 第 4 课 `【核心必学】` 响应式 vs 等比适配：`px` / `vw` / `rem` / `clamp()` + 换算器

<!-- WIDGET:h5_rem_vw_calc -->

**现代 H5 推荐搭配策略**：
- **局部全屏海报/视觉稿元素**：用 **`vw`** 或 `postcss-px-to-viewport` 精准还原设计稿比例；
- **正文阅读/卡片/工具型 H5**：优先 **Flex/Grid 流式布局 + `clamp()` 弹性字号 + `max-width: 640px`**，绝不要在 iPad 上把文字等比放大成老人机！

### 第 5 课 `【核心必学】` 搞定高清屏“1px 细边框发粗”

在 DPR=2/3 的手机上，`border: 1px solid #ddd` 会占 2–3 个物理像素，看起来又粗又笨。常用解法：**伪元素 `::after` 画 `1px` 线再用 `transform: scaleY(0.5)` 缩小一半**（或用 `0.5px` 在现代 iOS/新浏览器测试兼容性）。

## 阶段二：全面屏、视口高度与真机“大坑”急救（第 6–10 课）

### 第 6 课 `【核心必学】` 刘海屏与底部横条避让：`env(safe-area-inset-*)`

吸底按钮直接写 `bottom: 0`，在全面屏 iPhone 上会被底部的 Home Indicator 白条死死挡住！

```css
.fixed-bar {
  position: fixed;
  left: 0; right: 0; bottom: 0;
  padding-bottom: calc(12px + env(safe-area-inset-bottom));
}
```
> 必须同时在 HTML `<meta name="viewport">` 中加上 `viewport-fit=cover`，`env()` 才会生效！

### 第 7 课 `【核心必学】` 告别 `100vh` 裁切坑：改用 `100dvh` 渐进增强

手机浏览器上下地址栏会随滚动收起/展开，老写法 `height: 100vh` 会导致页面底部按钮被浏览器工具栏遮挡。**标准写法**：
```css
.fullscreen {
  height: 100vh;   /* 老浏览器兜底 */
  height: 100dvh;  /* 动态视口高度：完美避开工具栏 */
}
```

### 第 8 课 `【核心必学】` iOS 输入框自动放大、软键盘遮挡与 `click` 体验

- **输入框聚焦整个网页突然放大？** → iOS Safari/微信在 `<input>` 字号 **`< 16px`** 时会强行放大！给移动端输入框设为 `font-size: 16px` 立刻治好！
- **点击按钮有灰色方块闪烁？** → 全局加 `-webkit-tap-highlight-color: transparent;`；
- **按钮连点反应慢或双击放大？** → 加 `touch-action: manipulation;`；
- **软键盘弹起挡住输入框**：尽量让提交按钮放表单流内而非死贴 `fixed bottom`，聚焦时调用 `el.scrollIntoView({ block: 'center', behavior: 'smooth' })`。

<details>
<summary>自测：为什么在手机上点输入框后，整个页面莫名其妙放大且要手动双指缩回去？</summary>
iOS WebKit 认为字号小于 `16px` 的表单控件看不清，会自动触发页面缩放；把移动端 `<input>/<textarea>/<select>` 的 `font-size` 设成 `16px` 即可彻底解决。
</details>

### 第 9 课 `【核心必学】` 滚动穿透、弹性回弹与横向滑动条

- 弹窗出现时背景跟着乱滚（**滚动穿透**）→ 弹窗开启时给 `body` 加 `overflow: hidden` 或在遮罩上使用 `overscroll-behavior: contain`；
- 分类标签横向滑动 → `display: flex; flex-wrap: nowrap; overflow-x: auto; -webkit-overflow-scrolling: touch;` 并隐藏丑陋滚动条；
- 页面莫名出现左右白边晃动 → 用 DevTools 查超出宽度的元素，并给容器设 `overflow-x: clip`（优于 `hidden`，不破坏 `position: sticky`！）。

### 第 10 课 `【核心必学】` 音视频自动播放与弱网兜底

现代手机浏览器与微信**禁止未经用户点击就直接有声自动播放视频/BGM**！正确姿势：默认 `muted playsinline`（iOS 必加 `playsinline` 防止强制全屏弹黑框），或在用户点击“开启体验”按钮后触发 `.play()`。

## 阶段三：触摸交互、海报生成与动效（第 11–14 课）

### 第 11 课 `【核心必学】` 触摸事件基础（`pointer` / `touch`）与手势防冲突

现代推荐优先用 **`Pointer Events`**（统一鼠标与触控），做横向滑卡/轮播时注意 `touch-action: pan-y`（允许浏览器纵向正常滚动页面，左右滑动留给你的轮播！）。

### 第 12 课 `【进阶精通】` 活动页灵魂：丝滑滚动视差与翻页动效

- **只动画 `transform` 和 `opacity`**（走 GPU 合成层，60fps 不掉帧！）；别动画 `width`/`height`/`top`/`left`；
- 善用 `IntersectionObserver` 监听元素滚入视野后再触发入场动画；
- 尊重无障碍设置 `@media (prefers-reduced-motion: reduce)`。

### 第 13 课 `【进阶精通】` 用 Canvas 生成高清“可长按保存”分享海报

朋友圈传播神器！步骤：① 创建离屏 `<canvas>` 并把宽高乘以 **`2` 或 `3`（防糊！）**；② 注意图片跨域需设 `crossOrigin = "anonymous"` 且服务端配 CORS；③ 画背景、文案与二维码后转 `canvas.toDataURL("image/png")` 渲染到真正的 **`<img>`** 标签上，手机用户才能**长按保存相册**！

### 第 14 课 `【核心必学】` 移动端表单、短信倒计时与防重复提交

点击“获取验证码 / 提交”立刻禁用按钮（Loading 态），前端做基础格式校验 + **后端必须再做严格校验与幂等防刷！**

## 阶段四：微信 H5、混合 App 与安全合规（第 15–17 课）

### 第 15 课 `【核心必学】` 微信内置浏览器 H5：JS-SDK 与自定义分享卡片

按 [微信 JS-SDK 官方文档](https://developers.weixin.qq.com/doc/offiaccount/OA_Web_Apps/JS-SDK.html) 流程：
1. **后端**拿 `AppID + AppSecret` 换 `access_token` → `jsapi_ticket` → 结合**当前完整 URL（不含 `#` 后部分）**生成 `signature`（私钥严禁放前端！）；
2. **前端**调用 `wx.config(...)` → 在 `wx.ready(...)` 里配置 `updateAppMessageShareData` / `updateTimelineShareData`；
3. 提醒：微信近年对分享/诱导转发规范极严，**严禁搞“强制转发 3 个群才能领奖”等违规诱导逻辑**（极易被封域名！）。

### 第 16 课 `【进阶精通】` H5 与原生 App 混合开发（WebView JSBridge）

知道原理就能轻松跟 Android/iOS 同事联调：App 往 WebView 注入桥接对象（或拦截自定义协议），H5 通过 Promise 封装调用原生扫码、定位、支付与返回关闭，并做好**普通浏览器环境下的降级提示**。

### 第 17 课 `【核心必学】` H5 安全与隐私合规红线

- 活动页接口防刷（验证码/频率限制/后端计算抽奖概率，**绝不能在前端 JS 里算中奖！**）；
- 收集手机号/姓名必须给出清晰隐私说明并勾选同意；
- 严防 URL 参数 XSS（渲染 `?name=...` 一律用 `textContent` 而非 `innerHTML`！）。

## 阶段五：性能优化、真机调试与毕业实战（第 18–20 课）

### 第 18 课 `【核心必学】` 让弱网手机“1 秒首屏秒开”的 5 个狠招

1. **图片瘦身**：转 WebP/AVIF、按需尺寸裁剪、非首屏图加 `loading="lazy"`；
2. **拆包与缓存**：静态资源带内容哈希强缓存（`Cache-Control`），HTML 协商缓存；
3. **关键 CSS 内联/精简**，别为一个活动弹窗引 3 个巨型 UI 框架；
4. **减少首屏阻塞 JS**，脚本加 `defer`；
5. **用 `vConsole` / Chrome Remote Debugging / Safari 检查器**真机测弱网加载速度，而不是只在电脑千兆光纤上自嗨！

### 第 19 课 `【核心必学】` 手机真机调试全流程（Windows / macOS）

- **快速局域网预览**：本机启动静态服务后，手机连同一 Wi-Fi 打开 `http://<电脑局域网IP>:端口` 实测触摸和软键盘（测试完记得关停）；
- **Android Chrome**：USB 连电脑 → 电脑打开 `chrome://inspect` 直接用 F12 调试手机页面！
- **iOS Safari**（需 macOS）：手机开启“网页检查器” → Mac Safari “开发”菜单直连真机调试！

### 第 20 课 `【求职考证】` 毕业实战：做一个满分移动端活动/个人名片 H5

完成一个同时通过 5 项真机体检的 H5 页面：① `viewport-fit=cover` + `100dvh` + 全面屏安全区；② `375px` 竖屏与 `768px` 平板无横向滚动条、无 16px 以下缩放框；③ 1 个流畅卡片切换/Canvas 分享图生成；④ 空态/弱网错误提示完整；⑤ 放进 GitHub Pages 或静态托管，扫码在微信/Safari/Chrome 均丝滑打开！

## 附录

### 附录 A 移动端 H5 上线前 10 大坑真机必检清单

| 序号 | 检查项 | 通过标准 |
| :--- | :--- | :--- |
| 1 | `viewport-fit=cover` + `safe-area` | 刘海屏/底部白条不遮挡吸顶吸底按钮 |
| 2 | `100dvh` 兜底 | 手机浏览器展开地址栏时不截断底栏 |
| 3 | 输入框 `font-size ≥ 16px` | iOS 聚焦输入框不强行放大页面 |
| 4 | 无横向溢出 | `320px / 375px / 430px` 均不左右晃动 |
| 5 | 图片 `2x/3x` + WebP | 高分屏不发糊、弱网加载快 |
| 6 | 视频 `muted playsinline` | 点击能正常播放，不强制黑屏全屏 |
| 7 | 弹窗防滚动穿透 | 打开遮罩后背后页面不乱滚 |
| 8 | 抽奖/鉴权/签名在后端 | 前端零私钥、零可篡改中奖逻辑 |
| 9 | URL 参数 XSS 防护 | `?msg=<script>` 不触发弹窗执行 |
| 10 | 微信合规与真实分享 | 无诱导转发违规话术，链接正常预览 |

### 附录 B 移动端 H5 常用 CSS 代码片段速查

```css
/* 1. 移动端全局舒适触控 */
html { -webkit-text-size-adjust: 100%; -webkit-tap-highlight-color: transparent; }
button, a { touch-action: manipulation; }

/* 2. 全面屏安全区吸底 */
.safe-bottom { padding-bottom: calc(12px + env(safe-area-inset-bottom)); }

/* 3. 动态视口高度 */
.full-h { height: 100vh; height: 100dvh; }

/* 4. 移动端横向滑动标签栏（无滚动条） */
.h-tabs { display: flex; flex-wrap: nowrap; overflow-x: auto; scrollbar-width: none; }
.h-tabs::-webkit-scrollbar { display: none; }

/* 5. 高清 1px 底线 */
.hairline-b { position: relative; }
.hairline-b::after {
  content: ""; position: absolute; left: 0; right: 0; bottom: 0;
  height: 1px; background: rgba(0,0,0,.12);
  transform: scaleY(0.5); transform-origin: 0 100%;
}
```

### 附录 C：可运行阶梯实验与验收指南（含失败路径）

#### C1 诚实证据边界声明

- 本附录给一个**纯离线单文件 `mobile_h5_lab.html`**（无 CDN/无外链/无框架）可直接双击 Chrome/Edge 打开，也可投到手机。
- **未打开浏览器、没有真机/微信 WebView 实测**：`100dvh`/软键盘/`safe-area-inset`/XWeb 行为随 iOS/Android 微信版本会变，**以 Apple/微信官方文档和真机复测为准**。本课 `prereq_level=需先修`。**零原始 LaTeX**。
- 真机验证时才用微信开发者工具/真机；没验证就不要把“我改好了”当最终结论。

#### C2 阶梯实验（4 个递进：viewport/safe-area → 16px/100dvh → 微信 WebView → 调试/预算）

**实验 1：viewport + `safe-area-inset-bottom`（刘海/全面屏底部栏避让）**

```html
<!-- mobile_h5_lab.html 的核心头部（可复制整段保存） -->
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<style>
  .bottom-bar {
    position: fixed; left: 0; right: 0; bottom: 0;
    padding-bottom: calc(12px + env(safe-area-inset-bottom, 0px)); /* 避让 iPhone 底部横条 */
    padding-top: 12px; background: #fff;
  }
  /* 老 iOS 之前写 constant(safe-area-inset-bottom)；现在 env() 为主 */
</style>
```
**没有 `viewport-fit=cover` 时 `env(...)` 是 0**，刘海/底部横条会盖住按钮；不加 `safe-area` 底部固定按钮被 home 条挡住一半。检查：DevTools device toolbar 选 iPhone带有刘海→看 `padding-bottom` 是否算上 34px。**失败路径**：漏 `viewport-fit=cover`→safe-area=0白写；写 `--safe-bottom` 但 calc 没用。

**实验 2：iOS `16px` 输入框防自动放大 + `100dvh` 软键盘遮挡对照**

```html
<input id="search" style="font-size:16px">  <!-- <16px iOS 聚焦会自动放大页面！ -->
<style>
  .hero { min-height: 100vh; min-height: 100dvh; } /* 旧回退 + 动态视口：地址栏收放不顶出滚动条 */
  .overlay { overscroll-behavior: contain; }          /* 阻止滚动穿透 */
</style>
<script>
  // 软键盘弹起 iOS 的 100dvh 不一定缩：用 visualViewport 取真实可视高度
  const vv = window.visualViewport;
  function fit(){ document.documentElement.style.setProperty('--vvh', vv ? vv.height + 'px' : '100dvh'); }
  vv && vv.addEventListener('resize', fit); window.addEventListener('resize', fit); fit();
</script>
```
**预期**：`font-size:16px`（或以上）输入框聚焦不触发 iOS 缩放；`100dvh` 高是动态视口。**失败路径**：`font-size:14px` 必自动放大→用户界面被撑；只 `100vh` 软键盘弹后底部按钮被挡→用 `100dvh` + `visualViewport.height` / `scrollIntoView`；取消 `user-scalable=no` 对无障碍不友好（尽量不）。

**实验 3：微信 WebView / `XWeb` 踩坑清单（逐项背）**
- **视频内联**：`<video src="..." playsinline webkit-playsinline x5-video-player-type="h5-page" controls preload="metadata"></video>`——漏 `playsinline` iOS 会全屏；旧 X5 要 `x5-video-player-type="h5-page"`（新 XWeb 支持原生）。
- **点击 300ms 延迟**：加 `touch-action: manipulation`（现代浏览器/微信已修；旧 WebView 可加 fastclick）；别全靠 hover（移动无 hover，`:hover` 粘住）。
- **滚动穿透**：弹层打开时背景还能滚 → body `overflow:hidden` + `.overlay{overscroll-behavior:contain}` + 弹出层自身滚动；用 `position:fixed` 记 scrollY。
- **缓存版本**：`<script src="app.js?v=20261227"></script>` 改 `?v=` 或 contenthash；微信强缓存/离线包要清，别人还在旧版先查缓存。
- **其他**：`position:fixed` 键盘弹起后错位、`localStorage` 被清、`prompt` 被 XWeb 限、刘海 `safe-area`、字体缩放 `text-size-adjust:100%`。

**实验 4：真机调试与性能预算（无浏览器/无真机 → 诚实写明）**
- **真机调试**：微信开发者工具「真机调试」/vConsole（web 端 `vconsole`）/ `chrome://inspect` 仅 Android；iOS Safari Web Inspector（需 Mac）。**未在本机执行**。
- **性能预算**：首屏 LCP ≤2.5s、CLS ≤0.1、INP ≤200ms（以 Web Vitals 官方为准）；首屏 JS≤170KB、图片用 WebP/AVIF+懒加载 `loading=lazy`；`requestAnimationFrame` 不阻塞；布局动画只用 transform/opacity。
- **自检**：DevTools Lighthouse/Performance 录屏；**没有真机数据就写“待真机复测”，不编 FPS**。失败路径：只看开发桌面 Chrome→真机微信一片糊/卡。

#### C3 常见翻车排查表

| 症状 | 根因 | 排查方法 | 正确修复 |
|---|---|---|---|
| iphone 聚焦输入框自动放大 | font-size<16px | DevTools 看 input computed | `font-size:16px`；不随意禁缩放 |
| 底部按钮被 home 条挡 | 没 safe-area | 看 env() 是否0 | `viewport-fit=cover` + padding-bottom env(...) |
| 手机底部一截滚不到/多滚 | 100vh 按旧视口 | 看地址栏 | `100dvh`；visualViewport.height |
| iOS 视频一播放就全屏 | 缺 playsinline | 看 video 属性 | `playsinline webkit-playsinline x5-video-player-type="h5-page"` |
| 弹层后面还能滚 | 滚动穿透 | 看 body/overlay CSS | overscroll-behavior:contain+overflow hidden |
| 别人还在旧版 JS | 缓存 | 看 URL `?v=` | 文件名 contenthash/`?v=` 改版号 |

#### C4 验收自测题（4 题，先答再看）

<details>
<summary>1. `viewport-fit=cover` 和 safe-area 什么关系？</summary>
要 `viewport-fit=cover` 后 `env(safe-area-inset-bottom)` 才会给真实值（否则0）。底部固定条 `padding-bottom:calc(12px + env(safe-area-inset-bottom,0px))`；老 iOS 加 `constant()`。漏了会被 home 条盖住。
</details>

<details>
<summary>2. 为什么 iOS 输入框要 font-size 16px？100dvh 解决什么？</summary>
iOS Safari <16px 聚焦自动 zoom 页面 → 设 16px 起。`100dvh` 是动态视口高度，地址栏收放变化就跟着变（100vh会多滚动）。软键盘不一定会改 dvh → 用 `visualViewport.height` + resize。失败：14px 放大；只100vh被挡。
</details>

<details>
<summary>3. 微信 WebView 四个坑及对策？</summary>
① video 缺 `playsinline`/`x5-video-player-type="h5-page"`→全屏；② 点击 300ms→touch-action:manipulation；③ 滚动穿透→overscroll-behavior:contain + overflow hidden；④ 旧缓存→`?v=`/contenthash。其它：fixed 键盘错位/localStorage 被清。
</details>

<details>
<summary>4. 性能预算有哪些指标？没真机怎么做才诚实？</summary>
Core Web Vitals：LCP≤2.5s、CLS≤0.1、INP≤200ms；首屏 JS≤170KB、图片 WebP+loading=lazy。用 Lighthouse/DevTools/微信开发者工具真机调试；没有真机数据就写“待真机复测，未测不编 FPS”。
</details>


## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 移动端 H5 三大经典真机噩梦：**① `100vh` 在 iOS Safari 会被底部栏挡住** → 改用 **`100dvh`**；**② `<input>` 字号 `<16px` 触发 iOS 自动强行放大页面** → 输入框强制 `≥16px`；**③ 全面屏底部小黑条遮挡按钮** → 必加 `env(safe-area-inset-bottom)`！
2. 微信内置浏览器调试别猜！务必用**真机扫测试二维码**核验长按存图、音频自动播放（必须由用户点击手势触发！）、软键盘顶起布局与返回刷新。
3. 首屏加载速度决定 50% 跳出率：图片一律 WebP + 懒加载 + 明确写宽高防 CLS 页面抖动。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：iOS 输入框字号 `<16px` 点击页面自动放大回不去、`100vh` 在手机浏览器被地址栏挡住底部按钮、微信里 `history` 路由分享签名失效。救火顺序：① 输入框字号拉到 `>=16px`；② `100vh` 改 `100dvh` + `env(safe-area-inset-bottom)`；③ 微信 JSSDK 签名按 iOS 首次进场 URL / Android 当前 URL 区分。

### 三、随身工具箱与老手组合口诀
- vConsole / Eruda（手机浏览器里直接调出控制台看报错与请求）
- whistle / Charles（真机 HTTPS 抓包调试微信 H5 接口与 Header）
- Lighthouse Mobile（量化 LCP/CLS/INP 性能瓶颈）

> **组合用法口诀**：Viewport 开 `viewport-fit=cover` → 真机连线远程调试（iOS Safari / Android Chrome DevTools）→ 一律真机验证软键盘弹起与刘海区遮挡。

### 四、「一招验真」带徒弟自检
- **通关动作**：用手机真机或模拟器打开你做的 H5 表单页，检查底部悬浮按钮是否避开 Home 指示条、点输入框页面是否不放大、弹软键盘后提交键是否仍可点到。
