# 浏览器原理、DOM 事件与 Canvas 2D 全链路精通

> 官方文档直链（100% 离线正文只把链接作为参考，不加载外部资源）：[MDN Web API 文档](https://developer.mozilla.org/zh-CN/docs/Web/API) · [HTML 标准](https://html.spec.whatwg.org/) · [Chrome DevTools Performance](https://developer.chrome.com/docs/devtools/performance/)
>
> 版本基线：`WHATWG HTML · Web Animations · Canvas 2D`；前置建议：需先掌握 HTML/CSS 与现代 JavaScript 基础，适合作为前端进阶第一门浏览器系统课。

浏览器不是“把 HTML 翻译成页面”的黑盒。输入地址后，导航、网络、解析、样式、布局、绘制、合成、脚本调度与用户输入共同组成一条可观测流水线。本课把这条链路拆开，落到 DOM、事件、存储、网络策略与 Canvas 2D，帮助你解释“为什么慢、为什么错、该在哪一层修”。

**离线学习约定**：每课先完成最小闭环，再做边界与失败分支，最后保存可复测证据。正文中的代码、命令和结论均不依赖 CDN、在线字体或远程脚本。

## 阶段一：零基础 · 页面如何来到屏幕（第 1–6 课）

### 第 1 课：输入 URL 到像素上屏：先建立全链路地图`【零基础必修】`
从地址栏解析、DNS/TCP/TLS、HTTP 响应，到 HTML 字节流解码、预加载扫描、DOM/CSSOM 构建、布局、绘制与合成。页面的首个字节、首屏出现和可交互不是同一个时间点；后续每一课都在这张地图上定位。

**自测与复盘**：画出一段静态 HTML 加一张 CSS 背景图从请求到上屏的八步流程，并标出至少三个可等待的时机。
<details>
<summary>参考要点</summary>
可分导航与资源获取、解析与样式、布局绘制合成三段；每段都可能有网络或主线程等待。
</details>

> 图解占位 `P-192`：DOM→CSSOM→Layout→Paint→Composite 五阶段渲染管线图。目标文件 `assets/illustrations/browser-internals-dom-events-canvas/01-browser-rendering-pipeline.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

<!-- WIDGET:browser_loop_lab -->


> **主流开发工具 / IDE**：推荐使用 **WebStorm** 或 **VS Code（ESLint / Prettier / TypeScript 扩展）**，**勿用系统记事本编写代码**。

### 第 2 课：浏览器多进程架构与渲染线程`【零基础必修】`
现代浏览器通常把浏览器进程、网络服务、GPU 进程和站点隔离的渲染进程分开；脚本、样式计算和布局大多竞争同一渲染主线程。DevTools 的 Process/Thread 标签用于确认实际进程，不能用未验证的固定数量当作所有浏览器实现。

**自测与复盘**：打开任一页面记录主线程长任务与进程列表，说明为什么一个同步大循环会阻塞点击而不是只让图片慢一点。
<details>
<summary>参考要点</summary>
同一文档的主线程既要执行脚本又要布局绘制，长任务会推迟输入处理和帧提交。
</details>

### 第 3 课：HTML 字节流、预加载扫描器与 DOM 构建`【零基础必修】`
HTML 解析会边下载边建树，遇到同步脚本可能暂停解析，defer 与 async 的差别来自执行时机和顺序保证。预加载扫描器能提前发现后续资源，但动态写入的节点不一定被提前发现；DOM 是浏览器生成的对象树，不是源码字符串。

**自测与复盘**：用 Network 面板比较普通、defer、async 脚本与 DOMContentLoaded、load 的先后关系。
<details>
<summary>参考要点</summary>
普通同步脚本阻塞解析；defer 按文档顺序在解析后执行；async 下载完成即可执行，顺序不确定。
</details>

### 第 4 课：CSSOM、层叠与计算样式`【零基础必修】`
CSS 解析为规则后，要结合来源、重要性、层叠层、选择器优先级与文档顺序得到声明值，再经过继承、初始值和计算得到每个元素的最终样式。选择器从右向左匹配，过深且复杂的后代选择器会增加样式计算成本；未使用 CSS 不会拖慢动画，但样式规则变脏会扩大后续重算范围。

**自测与复盘**：写三组冲突规则，预测最终颜色，再用 Computed 面板核对来源与优先级。
<details>
<summary>参考要点</summary>
先比较来源与 important、再比较层叠层和优先级，同权重时后出现者胜出。
</details>

### 第 5 课：渲染树、布局与像素不是一回事`【核心必学】`
只有可见元素进入渲染对象树，display:none 元素不生成盒子；布局根据包含块、尺寸约束与盒模型算出几何位置，绘制生成显示列表，合成把图层栅格化后交给 GPU 拼装。元素几何变化通常进入布局，颜色变化通常只重绘，transform/opacity 的动画更可能只在合成阶段完成。

**自测与复盘**：分别修改 width、color、transform，在 Performance 面板记录 Layout、Paint、Composite 的变化并解释差异。
<details>
<summary>参考要点</summary>
几何属性常触发布局，视觉属性可能只重绘，适合合成的属性能绕开主线程布局重排。
</details>

### 第 6 课：回流、重绘与合成的排查顺序`【核心必学】`
回流是再次计算布局，重绘是重新生成像素，合成是把已有图层重新组合。三者不是越靠后越“高级”，而是影响范围不同：一次写入后集中读取可避免布局抖动，动画应优先检查是否触发布局和整层栅格化，will-change 与 contain 只能按证据使用。

**自测与复盘**：录制一个每帧交错读 offsetWidth、写 style.width 的动画，指出 forced reflow 并将读写分批验证。
<details>
<summary>参考要点</summary>
循环中读几何后再写样式会强制同步布局；先批量读、再批量写，并用火焰图验证。
</details>

## 阶段二：入门 · DOM 与浏览器交互（第 7–13 课）

### 第 7 课：DOM 查询、遍历与选择器成本`【核心必学】`
querySelector 与 getElementById 解决不同目标，前者按 CSS 选择器匹配，后者按 id 取节点。频繁在大树中做复杂选择器会消耗时间，但真正的瓶颈常是反复查询和意外遍历；节点集合可能保持 live 语义，迭代时插入移除要注意集合内容变化。

**自测与复盘**：把循环内多次查询移到循环外，并用 Performance 对比同一操作的前后成本。
<details>
<summary>参考要点</summary>
稳定引用可减少重复匹配；但若节点会被替换，缓存引用前要明确生命周期。
</details>

### 第 8 课：批量 DOM 更新与 DocumentFragment`【核心必学】`
逐条 append 触发多次插入、样式失效与可能的布局机会，先在 DocumentFragment 中组装再一次性挂载可减少公开树变动。批量更新仍要关注最终节点总数和单次任务时长；超长批次可切帧，但不能破坏操作原子性的业务边界。

**自测与复盘**：把逐条 append 1000 个列表项改为文档片段，记录主线程任务数量并检查最终 DOM 一致。
<details>
<summary>参考要点</summary>
片段可减少中间插入，若批次本身很长仍要考虑分帧和进度反馈。
</details>

### 第 9 课：事件传播：捕获、目标与冒泡`【核心必学】`
事件先沿祖先链捕获，到达目标后触发目标监听，再向上冒泡；捕获监听在捕获阶段调用，冒泡监听默认在冒泡阶段调用。stopPropagation 阻止后续传播但不阻止同节点其他监听，stopImmediatePropagation 才阻止同节点剩余监听；preventDefault 只取消可取消的默认行为。

**自测与复盘**：在祖父、父、子三层分别记录 capture 与 bubble 日志，预测并验证顺序。
<details>
<summary>参考要点</summary>
顺序是捕获下行、目标、冒泡上行；preventDefault 与停止传播是两套机制。
</details>

> 图解占位 `P-194`：事件捕获向下、目标触发与冒泡向上及事件委托示意。目标文件 `assets/illustrations/browser-internals-dom-events-canvas/03-event-capturing-bubbling-delegation.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

### 第 10 课：事件委托与动态列表`【核心必学】`
把监听挂在稳定容器，通过 event.target 向最近的匹配项回溯，适合大量动态列表和频繁重建的内容。委托依赖真实 DOM 层级、冒泡路径与匹配边界，元素被移除但事件已排队时需再次校验节点仍属当前列表；不冒泡事件要在目标监听或选择捕获。

**自测与复盘**：为一千个可删除操作项实现一个容器监听，并验证点击内部图标与删除后节点不会误操作。
<details>
<summary>参考要点</summary>
用 closest 限定操作项并检查容器包含关系，移除后重新确认目标是当前列表成员。
</details>

### 第 11 课：滚动性能、passive 与防抖节流`【核心必学】`
滚动监听里调用 preventDefault 会要求浏览器先等脚本，passive:true 明确承诺不取消默认滚动，使滚动更可预测。debounce 在一串输入停下后执行一次，throttle 把执行压到固定节奏；二者只是调度策略，不减少昂贵回调本身，仍应把测量与渲染移到 requestAnimationFrame 或 Worker。

**自测与复盘**：为搜索输入写 250ms debounce，为滚动进度写 rAF 节流，并测试快速连续触发。
<details>
<summary>参考要点</summary>
防抖看“安静多久”，节流看“最多多久一次”；过期请求还要用 AbortController 取消。
</details>

### 第 12 课：BOM、Location 与 History 单页路由`【核心必学】`
Location 保存当前地址并触发导航，History API 可推送状态而不整页刷新，popstate 处理历史前进后退；pushState 本身不自动调用路由逻辑，服务端还要把深层路径回退到入口 HTML。hash 路由无需服务端重写但地址带片段，history 路由更自然却必须配置回退。

**自测与复盘**：实现最小 history 路由，处理普通链接点击、popstate、404 路径与首次刷新。
<details>
<summary>参考要点</summary>
pushState 后主动渲染，popstate 驱动前进后退；服务端历史回退配置是 history 路由前提。
</details>

### 第 13 课：观察者、表单、剪贴板与文件 API`【核心必学】`
IntersectionObserver 异步报告相交变化，ResizeObserver 观察盒子尺寸，MutationObserver 批量报告 DOM 变更；它们比高频轮询更适合布局无关观察。表单校验要同时使用约束与业务校验并在服务端复验，Clipboard 与 File 访问依赖用户手势、权限与安全上下文，失败必须给可执行反馈。

**自测与复盘**：用 IntersectionObserver 做图片懒加载，用 ResizeObserver 调图表，并处理权限拒绝与空文件。
<details>
<summary>参考要点</summary>
观察器回调是异步批量；权限与文件读取失败不能静默吞掉，应恢复 UI 与释放对象 URL。
</details>

## 阶段三：进阶 · 事件循环、网络与存储（第 14–20 课）

### 第 14 课：调用栈、宏任务与微任务队列`【核心必学】`
JavaScript 在单线程调用栈执行，当前任务结束后会清空整条微任务队列，再让浏览器决定渲染，随后取下一个任务。Promise.then、queueMicrotask 与 MutationObserver 回调进入微任务队列；定时器、消息事件和网络回调通常是后续任务。无限排入微任务会饿死渲染与输入。

**自测与复盘**：手写脚本输出同步日志、Promise、queueMicrotask、setTimeout 顺序，并用浏览器验证。
<details>
<summary>参考要点</summary>
同步代码先完成，随后清空全部微任务，再进入下一个宏任务；rAF 处于浏览器帧机会。
</details>

> 图解占位 `P-193`：调用栈→微任务队列→rAF 渲染→宏任务循环示意。目标文件 `assets/illustrations/browser-internals-dom-events-canvas/02-event-loop-macro-micro-raf.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

### 第 15 课：Promise 调度与 queueMicrotask 的边界`【核心必学】`
resolve 后 then 回调不会立即执行，而是排入微任务；在 then 中继续递归排微任务会形成长微任务链，可能出现页面不刷新但 Promise 仍运行的现象。queueMicrotask 适合极小的一致性收尾，不应用来切分长任务；大计算应显式让出任务或移到 Worker。

**自测与复盘**：构造一个连续排入 queueMicrotask 的实验，在 DevTools 中观察主线程与绘制是否被拖延。
<details>
<summary>参考要点</summary>
微任务队列必须清空才可能进入渲染；递归微任务不等于让出主线程。
</details>

### 第 16 课：requestAnimationFrame 与 requestIdleCallback`【核心必学】`
requestAnimationFrame 在浏览器帧更新机会执行，回调时间戳来自同一时间基准，适合视觉更新；它不是精确时钟，后台页会暂停。requestIdleCallback 只在浏览器判断有闲置时间时回调并可带 deadline，支持和调度保证因环境而异，关键业务不能完全依赖它，低优先级任务需有兜底。

**自测与复盘**：用 rAF 动画盒子和空闲回调统计任务，后台切页后记录暂停行为并加可见性处理。
<details>
<summary>参考要点</summary>
rAF 面向随帧视觉工作；空闲回调只适合可延后的低优先级任务，必须提供超时兜底。
</details>

### 第 17 课：fetch、AbortController 与超时竞态`【核心必学】`
fetch 只有网络错误才 reject，404/500 仍 resolve，需要检查 response.ok；AbortController 可同时用于超时、路由切换与输入竞态。超时定时器必须在请求结束、成功或失败后清理，取消后还要避免旧响应覆盖新状态；请求标识和最后一次请求序号能防止乱序写回。

**自测与复盘**：实现带超时、手动取消与旧请求忽略的搜索函数，连续输入时只允许最后结果更新。
<details>
<summary>参考要点</summary>
检查响应状态、释放定时器、区分主动取消与错误，并用请求序号阻止过期写回。
</details>

### 第 18 课：流式响应、SSE 与 ReadableStream`【核心必学】`
EventSource 适合服务端到客户端单向文本流并内置重连，自定义请求头和认证方式有限；fetch 配合 ReadableStream 可以读取分块响应，但网络块不等于消息边界，文本解码器要多字节安全处理，SSE/ndjson 需要跨块缓冲与解析。取消流后要释放 reader 与服务端连接。

**自测与复盘**：实现能处理任意分块边界的 ndjson 解析器，并用取消按钮关闭 ReadableStream。
<details>
<summary>参考要点</summary>
块边界不是记录边界，必须缓冲到分隔符再解析；取消后调用 reader.cancel 并清理解码器。
</details>

### 第 19 课：CORS、预检 OPTIONS 与凭据铁律`【核心必学】`
同源策略限制脚本读取跨源响应；CORS 是服务器授权浏览器放宽读取的机制，不是用户认证。非简单请求先发 OPTIONS 预检，Access-Control-Allow-Origin 只有精确来源或 *，使用 cookie 凭据时不允许通配来源且 Allow-Credentials 必须为 true；携带凭据还受 SameSite、Secure 与第三方 cookie 策略约束。

**自测与复盘**：列出跨域 JSON POST 的预检请求头和响应头，并判断哪些错误只能由服务端修复。
<details>
<summary>参考要点</summary>
带凭据要求具体 Allow-Origin、Allow-Credentials 与明文 https；通配 * 不能与凭据组合。
</details>

### 第 20 课：浏览器存储全景与同源安全边界`【核心必学】`
Cookie 会自动随匹配请求发送，受大小、SameSite、HttpOnly、Secure、Domain/Path 限制，不适合大块缓存；localStorage/sessionStorage 是同步字符串存储并按源隔离，任何 XSS 都能读取；IndexedDB 异步、适合结构化数据与事务；Cache Storage 存请求响应；OPFS 适合更大文件。敏感令牌优先 HttpOnly Cookie，所有客户端存储都不可信输入。

**自测与复盘**：按容量、同步性、是否随请求发送、是否需要结构化查询，为会话令牌、主题偏好、离线和草稿选存储并写清理策略。
<details>
<summary>参考要点</summary>
令牌放 HttpOnly Cookie；主题可 localStorage；结构化离线数据用 IndexedDB；Cache Storage 仅存响应且要版本清理。
</details>

## 阶段四：深入 · Canvas、动画与 Worker（第 21–27 课）

### 第 21 课：Canvas 2D 上下文、路径与状态栈`【核心必学】`
getContext('2d') 返回位图画布上下文，绘制命令立即作用到当前位图而不保留 DOM 节点。路径由 beginPath 开始，moveTo/lineTo/arc 构建，fill/stroke 消费；save 与 restore 必须成对，转移坐标、裁切和样式后要恢复。画布本身文字不是 DOM，交互命中需要自行做几何检测或维护可访问替代内容。

**自测与复盘**：画一个带渐变背景、裁切卡片与文本的 2D 场景，确保每次 save 都有 restore 并恢复后样式不变。
<details>
<summary>参考要点</summary>
路径与样式状态分开管理，裁切和变换进入状态栈；画布内元素需要额外命中与无障碍设计。
</details>

### 第 22 课：HiDPI 画布与 devicePixelRatio`【核心必学】`
CSS 宽高决定显示尺寸，canvas.width/height 决定位图缓冲像素；只用 CSS 放大低分辨率缓冲会模糊。按 devicePixelRatio 设置缓冲尺寸后，用 CSS 固定布局尺寸并 ctx.setTransform 缩放到逻辑坐标。DPR 可能在窗口跨屏、缩放与浏览器缩放时变化，缓存旧比例会造成模糊或绘制越界。

**自测与复盘**：实现能随 DPR 和 ResizeObserver 重建缓冲的画布，比较缩放前后的线条清晰度。
<details>
<summary>参考要点</summary>
分离逻辑尺寸、CSS 像素与缓冲像素；重建后恢复 transform 并处理 DPR 变化。
</details>

### 第 23 课：零 GC 动画循环与 dt 时间步长`【核心必学】`
动画循环用 requestAnimationFrame 时间戳计算 dt，再以速度乘 dt 更新位置，不能假设每次固定 16.67ms。50fps 和 120Hz 屏幕应得到相同运动速度，过大 dt 要钳制或拆分物理步，切后台回来避免瞬移。循环内复用对象、路径与临时数组，避免每帧创建大量短命对象，但先测量再谈优化。

**自测与复盘**：实现帧率无关移动与暂停恢复，模拟 30fps、60fps、120fps 得到相同到位时间。
<details>
<summary>参考要点</summary>
位置按 dt 累计，不按帧数累计；钳制异常 dt 并在后台暂停后从最新时间戳继续。
</details>

### 第 24 课：Web Animations API 与 CSS 动画协作`【核心必学】`
Element.animate 返回 Animation，可暂停、反向、读取 currentTime、等待 finished，适合需要脚本控制但不频繁逐帧计算的动画。CSS 动画声明式且能由合成器在合适属性上运行；WAAPI 与 CSS 都能使用 easing、delay、fill。动画结束后要处理 cancel 与 finished 拒绝，尊重 prefers-reduced-motion。

**自测与复盘**：用 WAAPI 做一个可暂停进度条，并在减少动态偏好下切换为立即完成。
<details>
<summary>参考要点</summary>
播放状态交给 Animation 对象，结束时清理引用；若用户要求减少动态则取消非必要动画。
</details>

### 第 25 课：transform、opacity 与图层合成`【核心必学】`
transform 的平移旋转缩放与 opacity 通常可由合成器处理，但过大的图层、复杂遮罩、filter 和 will-change:transform 常驻可能增加显存与栅格化成本。will-change 应在动画临近时临时添加并在结束后撤销；contain 要按布局、绘制、尺寸边界选择，不能盲写 paint 掩盖布局依赖。

**自测与复盘**：对比 top/left 与 transform 动画的 Layout/Paint/Composite 轨道，并记录内存与图层数量变化。
<details>
<summary>参考要点</summary>
先看轨道再决定提升图层；动画结束撤销提示，避免大量长期合成层。
</details>

### 第 26 课：Web Worker、消息协议与 Transferable`【核心必学】`
Worker 没有 DOM，适合纯计算、解析、压缩与图像字节处理；postMessage 会结构化克隆数据，大数组复制会阻塞发送端。ArrayBuffer 可作为 Transferable 转移所有权，转移后原线程里的缓冲变为不可用；长任务要有任务 id、进度、取消与异常协议，组件销毁时 terminate 或释放资源。

**自测与复盘**：把长 JSON 解析或像素循环移入 Worker，实现进度、取消，并比较主线程输入延迟。
<details>
<summary>参考要点</summary>
消息约定包含 id、类型、进度与错误；转移后不再访问原缓冲，销毁时清理 Worker。
</details>

### 第 27 课：OffscreenCanvas、缩放裁剪与 Blob 图像`【核心必学】`
OffscreenCanvas 可在 Worker 中绘制并把 ImageBitmap 传回主线程，减少图像解码与像素处理占主线程的时间；跨线程序列化仍要注意所有权、内存与兼容性。位图缩放应明确源矩形、目标矩形、平滑质量与像素对齐，裁剪后再编码为 Blob 可控制体积，但要撤销不必要的资源引用。

**自测与复盘**：在 Worker 中把图片裁成方形并生成缩略 ImageBitmap，比较传输图片与传输 ImageBitmap 的差别。
<details>
<summary>参考要点</summary>
解码与像素处理可离开主线程；ImageBitmap 要 close，Blob URL 要 revoke，源矩形不能越界。
</details>

## 阶段五：精通 · 诊断、组件与安全工程（第 28–32 课）

### 第 28 课：DevTools Performance：定位长任务与交互延迟`【核心必学】`
录制前先固定场景、CPU/网络节流与用户标记，再查看 Interactions、Main Thread、Layout、Paint 与 Composite。长任务会阻塞输入，但总脚本时间不是唯一指标；自耗时、调用树、强制布局、样式重算与渲染阻塞要分开。用 performance.mark/measure 给业务阶段命名，优化前后使用同一设备和条件复测。

**自测与复盘**：录制一次筛选卡顿，列出最慢三个函数、布局次数与输入到下一帧的延迟，提出单一根因修复。
<details>
<summary>参考要点</summary>
先找能解释现象的轨道，再设计修复；阈值改善要在同等条件下复测。
</details>

### 第 29 课：Memory：游离 DOM、监听器与闭包泄漏`【核心必学】`
堆快照可比较基线后多次打开关闭页面的对象增长，Detached 节点说明 DOM 已离树但仍被脚本引用；Event Listener 增长可能来自未解绑委托或匿名回调，闭包会连同捕获的上下文一起存活。WeakMap 不保证业务缓存自动释放，定时器、观察器、请求订阅和第三方实例都需要显式销毁。

**自测与复盘**：反复进入退出一个含定时器、ResizeObserver 和全局事件的组件，用堆快照证明修复后对象回落。
<details>
<summary>参考要点</summary>
清理表应覆盖 interval/timeout、事件、观察器、订阅、请求与图形实例；快照确认 root 引用路径。
</details>

### 第 30 课：Shadow DOM、槽与 Web Components 生命周期`【核心必学】`
Shadow DOM 提供样式与 DOM 封装，但事件仍可跨边界组合，样式继承与 CSS 自定义属性也能穿透；open 模式可外部访问，closed 不是安全边界。自定义元素经历构造、连接、断开与属性变化，构造器内不能假设子节点或属性已就绪；表单关联、焦点管理与无障碍语义需通过 ElementInternals 等机制补齐。

**自测与复盘**：实现一个带命名 slot、属性反射与 disconnectedCallback 清理的卡片组件，并讨论表单参与。
<details>
<summary>参考要点</summary>
封装不是安全沙箱；生命周期清理必须在断连时完成，交互和表单语义需显式实现。
</details>

### 第 31 课：CSP、iframe sandbox 与第三方脚本隔离`【核心必学】`
内容安全策略通过响应头限制脚本、样式、连接与嵌入来源，nonce/hash 比 wide open 更细，但允许 unsafe-inline 会明显削弱脚本防线；CSP 不能阻止所有 XSS 数据泄露，还需输出编码与信任边界。iframe sandbox 通过能力白名单限制脚本、表单、同源与顶层导航，不能把不受信内容直接放进同源页面，跨域隔离要配合 COOP/COEP 与消息校验。

**自测与复盘**：为嵌入第三方 widget 写 sandbox 最小权限与 postMessage 来源/结构校验方案，并说明不能放宽哪些能力。
<details>
<summary>参考要点</summary>
最小权限从 without any capability 开始；iframe 消息同时校验 origin、source 与 schema，不用 '*' 接收敏感消息。
</details>

### 第 32 课：与 Vue、React 和 H5 框架的衔接`【核心必学】`
框架运行时最终仍操作 DOM、事件与调度队列：虚拟 DOM diff 只是减少手工更新，不代表没有布局；响应式更新可能在同一微任务批次合并，但大列表 render 会阻塞主线程。动画优先交给 CSS/WAAPI 或直接管理 transform，组件卸载要清理观察器、Worker、Canvas/WebGL 与请求。用浏览器轨道验证框架层优化是否真正减少工作。

**自测与复盘**：把一个框架页面中的大列表、Canvas 与全局监听分别治理，并记录卸载前后节点、内存和长任务。
<details>
<summary>参考要点</summary>
框架负责状态到视图的组织，浏览器负责调度与像素；优化必须看实际轨道和资源生命周期。
</details>

### 附录 A：渲染阶段与存储对比速查

| 现象/能力 | 常见触发或关键点 | 首选诊断 |
| --- | --- | --- |
| 几何变化 | width/height/top/left/font/内容尺寸 | Performance 的 Layout 轨道 |
| 视觉变化 | color/background/shadow/border | Paint 与元素重绘区域 |
| 合成友好 | transform/opacity（有前提） | Composite 与图层数量 |
| Cookie | 自动随请求、小容量、HttpOnly/SameSite | Network 请求头、Application |
| localStorage | 同步、按源、字符串、全页可读 | Application、XSS 审计 |
| IndexedDB | 异步、事务、结构化与索引 | Application 数据库与对象仓库 |
| Cache Storage | 缓存 Request/Response | Service Worker 缓存版本 |

> 记忆句：先看谁变脏，再看哪条线程买单；存储先问敏感度、容量和同步性。

### 附录 B：15 道折叠自测

<details>
<summary>1. 为什么 DOMContentLoaded 早于 load？</summary>
DOM 解析完成即可触发；load 还要等待样式、图片、子框架等依赖资源完成。
</details>
<details>
<summary>2. 微任务队列何时清空？</summary>
每个任务结束、浏览器获得渲染机会之前，会持续清空到没有新微任务。
</details>
<details>
<summary>3. 为什么 scroll 监听要 passive？</summary>
浏览器可不等脚本立即滚动；监听承诺不调用 preventDefault 才能避免等待。
</details>
<details>
<summary>4. 事件委托是否适合所有事件？</summary>
不适合不冒泡、需要目标阶段处理或传播被提前打断的事件。
</details>
<details>
<summary>5. async 与 defer 谁保证顺序？</summary>
defer 保持文档顺序；普通 async 脚本完成即执行，顺序不保证。
</details>
<details>
<summary>6. stopPropagation 会阻止 preventDefault 吗？</summary>
不会，一个控制传播，一个控制默认可取消行为。
</details>
<details>
<summary>7. fetch 何时会 reject？</summary>
常见于网络失败、无效 URL、被中止等；HTTP 404/500 默认仍 resolved。
</details>
<details>
<summary>8. CORS 通配来源能带 cookie 吗？</summary>
不能；凭据模式要求精确来源并允许 credentials。
</details>
<details>
<summary>9. localStorage 能存密码吗？</summary>
不能作为安全秘密存储；同源脚本可读，XSS 即可窃取。
</details>
<details>
<summary>10. DPR 绘制尺寸怎样换算？</summary>
缓冲像素 = CSS 像素乘 DPR，再用 transform 将逻辑坐标映射到缓冲。
</details>
<details>
<summary>11. 为什么按帧数更新速度会漂移？</summary>
不同刷新率每帧时长不同；应按真实时间差累计。
</details>
<details>
<summary>12. will-change 为什么不常驻？</summary>
它可能提升并保留图层，增加显存、栅格化与合成成本。
</details>
<details>
<summary>13. Worker 转移 ArrayBuffer 后还能读吗？</summary>
不能，所有权已转移；发送线程中的原缓冲被分离。
</details>
<details>
<summary>14. Shadow DOM 是安全边界吗？</summary>
不是；它主要隔离 DOM/CSS，安全依赖 CSP、隔离与正确编码。
</details>
<details>
<summary>15. 内存快照为什么要反复进入退出？</summary>
多次循环会让未释放对象形成稳定增长趋势，便于比较基线与引用路径。
</details>

### 附录 C：60fps 排查清单

1. 先固定设备、刷新率、CPU 与网络条件，标记“点击到下一帧”和业务阶段。
2. 看 Main Thread 是否长任务；微任务递归与同步解析都要让出任务或进 Worker。
3. 看 Layout 是否被动画或循环读写触发；几何读取前先批量写入或延后测量。
4. 看 Paint 是否重绘整屏；检查阴影、滤镜、大面积透明层与频繁文本变化。
5. 看 Composite 图层是否过量；确认 will-change、transform、contain 的作用域和撤销策略。
6. 看事件是否等待脚本；滚动使用 passive，输入使用 requestAnimationFrame 合并。
7. 看背压与资源：Worker 队列、Canvas 像素缓冲、ImageBitmap、Blob URL 是否释放。
8. 优化只改一个变量，复测前后 P95 输入延迟、长任务数、布局次数与内存回落；不把实验室分数当真实用户结果。

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 卡顿先录 Performance，不先猜框架；没有同一场景的前后轨道，优化就只是换代码风格。
2. DOM 写入集中、读取集中、动画看合成；每引入一个观察器、定时器或 Worker，都在清理表写一行归属。
3. 存储按敏感度分层：会话秘密放 HttpOnly Cookie，大对象放 IndexedDB，响应缓存进 Cache Storage，主题偏好才用 localStorage。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
翻车现场：循环里读 offsetHeight 再改 width 导致强制回流；Promise 递归微任务让页面看似死机；Canvas 只设 CSS 尺寸导致高清屏发糊；Canvas/Worker/观察器切换路由后仍占内存。救火顺序：① 保存现象与录制文件；② 查 Network/Console 排除资源与异常；③ 看 Performance 主轨道区分脚本、样式、布局、绘制、合成；④ 看 Memory 和清理表；⑤ 一次只修根因并复测。

### 三、随身工具箱与老手组合口诀
工具：DevTools Elements/Network/Performance/Memory、Canvas 面板、Application、PerformanceObserver、web-vitals（用于真实用户采样）、Lighthouse（仅作实验室起点）。口诀：先证据后属性，先批量后分帧，先释放后优化，先真实用户后漂亮分数。
