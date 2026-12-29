# 前端测试、Playwright/Vitest、A11y 与国际化实战

> 官方文档直链（100% 离线正文只把链接作为参考，不加载外部资源）：[Playwright 官方文档](https://playwright.dev/docs/intro) · [Vitest 官方文档](https://vitest.dev/guide/) · [Testing Library 文档](https://testing-library.com/docs/)
>
> 版本基线：`Vitest · Playwright · WCAG 2.2 · ECMAScript Intl`；前置建议：需先掌握 JavaScript/TypeScript 与一种组件框架，具备基本 HTML/CSS 可访问性概念。

测试的目标不是证明代码“没错”，而是用可维护的证据保护用户任务；无障碍和国际化也不是发布前补丁，而是组件合同的一部分。本课用测试奖杯组织 Vitest、组件集成与 Playwright，再把 WCAG、Intl、RTL 与技术 SEO 接到同一条质量门禁。

**离线学习约定**：每课先完成最小闭环，再做边界与失败分支，最后保存可复测证据。正文中的代码、命令和结论均不依赖 CDN、在线字体或远程脚本。

## 阶段一：零基础 · 测试策略与 Vitest（第 1–5 课）

### 第 1 课：测试奖杯、金字塔与风险分层`【零基础必修】`
静态类型与 lint 快速排除低级错误，单元测试保护纯逻辑，组件集成测试保护用户交互，E2E 保护跨页关键路径；测试金字塔强调层级数量，测试奖杯更重视集成价值。选择层级看故障概率、反馈速度、定位成本与业务损失，不为覆盖率数字把所有行为塞进慢 E2E。

**自测与复盘**：为一个登录流程分配类型、组件测、集成测与 E2E 用例，说明各自保护的具体故障。
<details>
<summary>参考要点</summary>
最低成本且能捕获风险的层级优先；关键业务跨页流程用少量 E2E，纯规则与边界用单元，复杂组件协作多用集成。
</details>

> 图解占位 `P-202`：静态检查→单元测试→集成测试→E2E 端到端测试层级比例图。目标文件 `assets/illustrations/frontend-testing-playwright-vitest/01-frontend-testing-trophy.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

<!-- WIDGET:a11y_i18n_lab -->


> **主流开发工具 / IDE**：推荐使用 **WebStorm** 或 **VS Code（ESLint / Prettier / TypeScript 扩展）**，**勿用系统记事本编写代码**。

### 第 2 课：AAA、测试替身与隔离原则`【零基础必修】`
Arrange 准备输入与环境，Act 执行用户动作，Assert 验证可观察结果；测试替身分 stub、spy、mock、fake 等，目标是隔离外部不稳定依赖而不是替代被测核心。每个测试有独立状态、固定时钟、随机数与网络，不依赖执行顺序；失败信息要直接说明期望和实际。

**自测与复盘**：把一个依赖时间与随机值的优惠计算改为可注入时钟/随机源，再写边界与正常用例。
<details>
<summary>参考要点</summary>
测试替身只替换真正的边界；时间、随机和网络必须可控，断言中心是行为结果，不是调用次数堆砌。
</details>

### 第 3 课：Vitest 配置、环境与运行模型`【零基础必修】`
Vitest 复用 Vite 的转换与解析能力，可通过配置选择测试文件、环境、globals、setup、覆盖率和别名；node、jsdom、happy-dom 对 DOM 能力与性能不同。测试文件按项目与路径分段，setupFiles 只放共享生命周期和断言扩展。不要复制生产 alias 而忘记测试配置，导致“开发能跑、测试解析另一个包”。

**自测与复盘**：为纯逻辑与 DOM 组件配置两个 project，分别设置环境、setup 和匹配路径，并确认 alias 与生产一致。
<details>
<summary>参考要点</summary>
测试环境按其真实需要选择，配置项目隔离性能与模拟能力；setup 保持幂等，路径解析与构建保持一致。
</details>

### 第 4 课：断言、Mock、模块替身与恢复`【零基础必修】`
断言要检查输出、状态与副作用合同；vi.mock 会提升并替换模块，vi.spyOn 监控真实对象并可保留实现，mockResolvedValue 等帮助异步边界，但恢复与清理要完整。ESM 静态导入和单例会跨测试泄漏，使用 clear/reset/restore 策略与独立 setup；不要 mock 被测组件自己来制造永远通过的测试。

**自测与复盘**：为一个 API 模块写成功、401、超时三种替身，并验证每个测试后调用与状态恢复。
<details>
<summary>参考要点</summary>
替身放在 I/O 与平台边界，保留被测逻辑真实执行；重置 mock、恢复 spy、清理 DOM 与全局对象，防用例顺序污染。
</details>

### 第 5 课：假定时器、异步断言与竞态`【核心必学】`
vi.useFakeTimers 可控制 setTimeout、Date 与定时调度，但 Promise 微任务仍需等待；vi.advanceTimersByTimeAsync/runAllTimersAsync 等按版本能力推进。异步测试要等待用户可见结果出现，不能只等待内部实现或任意时间；防未处理 Promise 与挂起句柄，测试结束后恢复真实定时器。

**自测与复盘**：测试 2 秒后提示组件，用假时钟推进并断言出现，同时验证卸载后不会更新。
<details>
<summary>参考要点</summary>
假时钟只控制定时源，异步微任务仍需 flush；等待可观察状态、处理卸载取消，测试末尾恢复真实时钟并清理。
</details>

## 阶段二：入门 · Testing Library、组件集成与网络（第 6–11 课）

### 第 6 课：Testing Library：按用户视角写测试`【核心必学】`
组件测试渲染到真实 DOM/可访问树，通过角色、标签、文本和用户事件查询，而不是组件内部 state 或 class。用户看不到的实现可自由重构，用户能感知的名称、状态、焦点和反馈必须稳定。测试中避免断言私有方法调用，尽量让屏幕阅读器与键盘路径同时成为查询约束。

**自测与复盘**：把“找 .btn-primary 并触发 click”改为按角色与名称获取按钮，再加一条键盘提交用例。
<details>
<summary>参考要点</summary>
查询先表达用户如何找到控件；断言可见状态、名称、焦点与结果。角色和名称查不到时，先检查产品语义，不要急着加 testid。
</details>

### 第 7 课：查询优先级与可访问名称`【核心必学】`
getByRole 表达语义与名称，getByLabelText 保护表单关联，getByText 适合稳定用户文案；getByTestId 只在无语义或视觉测试需要时兜底。query 用于期望不存在，find 用于异步出现，get 用于同步必须存在。可访问名称可能来自 aria-label、aria-labelledby、label 或内容，测试应验证最终名称而不是猜测属性。

**自测与复盘**：为搜索框、图标按钮、复选框分别选择查询方式，并判断哪一个应补充 `role` 或 `label`。
<details>
<summary>参考要点</summary>
优先角色+名称、标签和用户文本；testid 是最后手段，selector 查不到优先补语义，而不是拉长 CSS 层级。
</details>

### 第 8 课：userEvent、用户事件与组件集成`【核心必学】`
userEvent 比直接 fireEvent 更接近真实键盘、指针、焦点与 input 序列，应按场景使用 await；复杂组件集成一次渲染真实子组件，只替换网络/时钟/浏览器边界，覆盖状态组合、异步、错误与键盘。不要把每个点击都拆成孤立单元，否则集成协议错误会从空档穿过。

**自测与复盘**：为带校验、异步提交和成功提示的表单写用户路径测试，覆盖错误后修正、重复提交和焦点去向。
<details>
<summary>参考要点</summary>
用户事件产生完整交互序列，集成测试保护组件协作；Mock 外部服务而非子组件逻辑，断言最终可访问反馈。
</details>

### 第 9 课：MSW：在网络边界拦截请求`【核心必学】`
MSW 通过 Service Worker 或 Node interception 在网络边界返回响应，组件和请求库仍走真实 fetch/XHR 语义，比到处 mock 模块更接近合同。Handler 要覆盖成功、错误、延迟、取消与字段变化，请求匹配 method/url/body；每个测试重置 handler，避免默认“全通过”掩盖未声明请求。

**自测与复盘**：为列表接口配置成功、空数组、500 与慢响应 handler，写一个含加载、重试和空态的测试。
<details>
<summary>参考要点</summary>
Mock 网络协议而非业务模块；用 server.use 覆盖单用例并 resetHandlers，未匹配请求应暴露，不要默默放行。
</details>

### 第 10 课：状态、表单、路由与持久化测试`【核心必学】`
测试初始状态、外部 store、URL 路由、localStorage/sessionStorage 与表单恢复时，要给每个测试干净环境并验证持久化合同。受控状态要经过用户动作与回调，路由要使用真实路由组件或内存历史，避免断言的只是某个 mock 被调用。刷新恢复需覆盖 schema 版本、损坏数据与清理。

**自测与复盘**：为“筛选条件写入 URL、刷新恢复、清除按钮”写集成测试，并加入损坏存储数据回退。
<details>
<summary>参考要点</summary>
状态测试验证用户可观察的 URL、表单和存储恢复；每个入口都要清理隔离，兼容旧版本与损坏值，不只测正常 JSON。
</details>

### 第 11 课：快照、视觉回归与覆盖盲区`【核心必学】`
大快照容易因无关 DOM/样式变化频繁失败，评审者也很难看出关键差异；小型纯数据快照可接受，视觉回归更适合稳定组件矩阵、主题、字体和断点截图。截图要固定浏览器、系统字体、时区、动画与数据，并让 diff 阈值有理由；视觉相同不代表可访问、键盘可用或数据正确。

**自测与复盘**：为一个对话按钮设计视觉回归矩阵：明暗、长文案、禁用、错误与窄屏，并另写键盘测试。
<details>
<summary>参考要点</summary>
快照只锁稳定结构或像素差异，不作为行为唯一证据；固定环境、控制矩阵与差异阈值，语义和键盘测试单独覆盖。
</details>

## 阶段三：进阶 · Playwright 与稳定 E2E（第 12–17 课）

### 第 12 课：Playwright 工程、Projects 与配置`【核心必学】`
Playwright 通过 browser context 隔离 cookie、存储与权限，projects 可定义浏览器、设备、baseURL 与 dependency；webServer 负责启动应用，trace/screenshot/video 设置失败采集。Chromium、Firefox、WebKit 的内核差异可用于高风险路径，不能宣称完全等价真实所有设备。CI 固定 Playwright 与浏览器版本，配置重试只为诊断而非掩盖 flake。

**自测与复盘**：配置 desktop-chromium 与 mobile 两个 project，定义 baseURL、失败 trace、视频关闭与 webServer 启动命令。
<details>
<summary>参考要点</summary>
Context 是隔离边界，project 是环境矩阵；固定浏览器/应用版本，失败资料自动保存，重试不能替代根因修复。
</details>

### 第 13 课：Playwright 稳定定位器与 getByRole`【核心必学】`
locator 是惰性描述，每次动作会重新解析；getByRole、getByLabel、getByText 跟随语义，比 CSS nth-child 更抗布局重构。定位器要唯一且指向用户意图，必要时用 exact、层级 scope 或 testid；正则与模糊文本可能随翻译/文案变化，测试要明确语言或 locale。不要在动作前手工 `waitForTimeout`，让自动等待检查可操作性。

**自测与复盘**：把一个 `.card:nth-child(2) .save` 定位器改成表格行内按角色和名称定位，并验证两个同名按钮作用域正确。
<details>
<summary>参考要点</summary>
角色+名称优先，scope 限定重复控件；locator 延迟解析，避免保存 DOM 元素和固定 sleep，测试文案受 locale 控制时显式管理。
</details>

### 第 14 课：自动等待、Web First 断言与失败诊断`【核心必学】`
Playwright 动作会等待元素 attached、visible、stable、enabled 与可接收事件，expect 的 web-first 断言会重试到超时；普通读取 textContent 后同步比较不会自动重试，容易偶发失败。等待网络响应与 UI 状态要有目的，不能把所有失败都加 sleep；超时报告要看实际页面、trace、console 与 network，区分产品慢、定位错与环境失败。

**自测与复盘**：把一个立即读取断言改为 expect(locator).toBeVisible/textContent 自动重试，并解释为何仍应避免无限 timeout。
<details>
<summary>参考要点</summary>
自动等待只覆盖可操作和受支持断言；等待可观察合同，超时要结合 trace 诊断，不能用延长超时掩盖竞态。
</details>

### 第 15 课：Fixtures、认证状态与测试数据`【核心必学】`
Fixture 管理浏览器、页面、API client、用户与清理，可扩展并依赖；storageState 保存登录 cookie/IndexedDB 以减少重复登录，但会掩盖登录路径本身且有过期。关键登录仍需独立测试，普通 E2E 用最小权限测试账号与 API 创建数据，teardown 删除或使用唯一命名空间。秘密从 CI secret 注入，不写入仓库和 trace。

**自测与复盘**：设计 authenticatedPage fixture：通过 API 创建隔离用户、保存 storageState、给页面注入测试租户、结束后清理并脱敏。
<details>
<summary>参考要点</summary>
复用认证加速非认证路径测试，登录本身保留专门用例；数据按测试隔离可并行，清理失败可追溯，秘密不进产物与 trace。
</details>

### 第 16 课：网络 Mock、下载、上传与外部依赖`【核心必学】`
page.route 可拦截浏览器请求模拟慢、失败和边界，但过度 mock 会让 E2E 只剩前端演示；只在第三方、不可控费用或特定故障时替换，并保留核心接口真实集成。下载用 expect_download 保存并验证内容；上传 setInputFiles 控制权限/类型/大小。跨域、弹窗、OAuth 与邮件需要测试环境专用适配，不能在生产开后门。

**自测与复盘**：为导出 CSV 写真实点击、下载文件名/表头/行数断言，并加入服务端 500 的 UI 恢复测试。
<details>
<summary>参考要点</summary>
Mock 是受控边界，核心合同保留真实；下载断言内容而非只出现按钮，上传覆盖拒绝路径，测试设施不成为生产安全漏洞。
</details>

### 第 17 课：Trace Viewer、视频与失败资料`【核心必学】`
trace 保存 DOM 快照、网络、console、动作、时间与源码定位，是复现 flake 的主要证据；视频体积大且难精确检查，通常保留失败 trace 与必要截图。日志要脱敏 token/password/个人数据，CI artifact 有保留期和访问限制。test.step 给业务阶段命名，让 trace 更易读；修复后附 trace 说明根因而非只写“重跑通过”。

**自测与复盘**：在一个慢提交用例中加 test.step、保留 failure trace，并写出从动作、网络、DOM 到 error 的定位记录。
<details>
<summary>参考要点</summary>
Trace 是证据包，不是垃圾仓库；按步骤命名、失败才采集、敏感数据脱敏、保留受控，诊断要追到根因并加入防回归。
</details>

## 阶段四：深入 · CI 门禁与 WCAG 2.2（第 18–23 课）

### 第 18 课：CI 分片、缓存与分层的执行策略`【核心必学】`
CI 分成快速静态/单测、组件集成、核心 E2E 与夜间全矩阵；Playwright 可按 shard 并行、缓存浏览器与依赖，但要平衡分片成本、数据库与 flake。每层输出 JUnit/HTML/trace，失败可追踪到提交与环境。合并门禁只阻断高价值稳定集，长尾与视觉回归可定时运行，所有绕过留下记录与补跑。

**自测与复盘**：设计 PR、主分支、夜间三层 CI：各跑什么、超时、分片、产物和阻断条件，并说明为何不全量每提交都跑。
<details>
<summary>参考要点</summary>
按反馈延迟与风险分层，PR 快速稳定、主分支更全、夜间探索长尾；并行基于独立数据，缓存固定版本，失败产物可访问且保留受控。
</details>

### 第 19 课：Flaky 测试诊断、隔离与恢复`【核心必学】`
Flaky 来自共享状态、任意等待、时钟/时区、网络真实依赖、动画、并发数据、端口或资源泄漏；先保存重复运行与 trace，统计率和影响路径，再找根因。临时 quarantined 测试必须有 owner、期限和替代监控，不能永久跳过；重试只提高通过率不修复产品竞态。生产偶发且测试复现，可能是用户体验真实问题。

**自测与复盘**：给一个偶发失败的搜索测试列证据：重复运行、trace、console/network、执行顺序、数据冲突和三项修复候选。
<details>
<summary>参考要点</summary>
先复现并归类，再修状态/时序/隔离或被掩盖的产品缺陷；隔离是临时止损，有所有者期限与替代覆盖，不能习惯性重试。
</details>

### 第 20 课：E2E 数据合同、测试环境与清理`【核心必学】`
E2E 数据由 API/数据库种子创建，字段合同应与后端 schema/契约同步，避免前端 fixture 漂移；每个 worker 使用唯一租户/前缀防止并行冲突。测试清理按 id/前缀精准删除，不共享管理员清库；外部邮件、支付、地图使用明确 sandbox。环境配置与生产隔离，应用健康检查与迁移版本在开跑前确认。

**自测与复盘**：为一个并行订单 E2E 设计 testRunId、创建/清理 API、schema 版本检查与失败残留标记。
<details>
<summary>参考要点</summary>
测试数据本身有 schema 与生命周期；并行隔离、精准清理、外部依赖 sandbox、迁移/健康检查前置，失败可追踪残留但不破坏共享环境。
</details>

### 第 21 课：WCAG 2.2 核心：语义、键盘、焦点与对比度`【核心必学】`
先使用原生语义元素，ARIA 只在需要时补角色与状态；所有功能必须可键盘操作，焦点顺序符合视觉/逻辑，focus-visible 清晰不被遮住，Dialog 要管理进出与归还。对比度、触控目标、标签、错误识别和避免只靠颜色是基础；WCAG 2.2 还关注焦点不被遮挡、拖拽替代与认证认知等边界，具体条款以官方为准。

**自测与复盘**：选一个弹窗和自定义下拉，逐项验收语义、Tab/方向键、Escape、焦点归还、对比、错误文本与读屏名称。
<details>
<summary>参考要点</summary>
原生优先、键盘可达、焦点可见、状态可读、错误可恢复；自动扫描只能发现一部分，必须人工走真实流程与屏幕阅读器。
</details>

> 图解占位 `P-203`：键盘焦点导航秩序、高对比与多语言 RTL 镜像排版示意。目标文件 `assets/illustrations/frontend-testing-playwright-vitest/02-a11y-keyboard-focus-i18n.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

### 第 22 课：ARIA 模式、名称计算与 Live Region`【核心必学】`
role 与 aria-* 要符合父子和状态关系，名称可通过内容、label、aria-label/labelledby 计算，错误/提示/描述用 describedby；不是给 div 加 role=button 就完成，还要键盘语义与状态。Live region 要谨慎：错误摘要适合 assertive/alert 视场景，频繁状态用 polite 并避免内容爆炸；空节点先存在再更新，重复通知要控制。

**自测与复盘**：为保存失败设计屏幕阅读器通知：摘要可聚焦、字段错误关联、aria-invalid 与 live 消息不重复轰炸。
<details>
<summary>参考要点</summary>
ARIA 表达不可由 HTML 原生得到的语义和状态；名称/描述关系准确，键盘行为完整。Live 通知按紧急度与频率控制，错误要有持久可见文本。
</details>

### 第 23 课：减少动态、表单错误与辅助技术测试`【核心必学】`
prefers-reduced-motion 要避免大幅位移/自动播放并保留状态反馈；字体放大到 200% 不应丢内容或操作，表单必填/格式/服务端错误要与字段关联并在提交摘要中可定位。自动检查工具查颜色/标签/部分 ARIA，键盘和真实读屏（NVDA/VoiceOver/TalkBack 依环境）能发现顺序与上下文问题；测试里可用可访问树断言，但不能宣称替代人工。

**自测与复盘**：为错误摘要实现跳到首个错误、逐字段关联、无红色依赖，并在 reduced-motion 下验证动画与焦点不丢。
<details>
<summary>参考要点</summary>
表单错误是结构、焦点、文本和状态组合；减少动态保留反馈不是全部删除。自动与人工证据互补，真实辅助技术路径必须纳入高风险流程。
</details>

## 阶段五：精通 · 国际化、SEO 与质量毕业项目（第 24–28 课）

### 第 24 课：i18n 架构：文案抽取、键、fallback 与上下文`【核心必学】`
文案从代码抽取到资源文件，键使用稳定语义而不是英文原文，占位参数用命名变量并校验；缺键 fallback 要可观测，不能静默展示 key。翻译上下文包含角色、长度、复数、性别/敬语与截图；语言切换要处理日期/数字、路由 URL、HTML lang/dir 与持久化。动态拼接句子会破坏语法，应使用 ICU/框架消息格式。

**自测与复盘**：为删除确认、未读数量和语法复数设计键与参数，列出翻译上下文、缺键回退和切换语言时的页面状态。
<details>
<summary>参考要点</summary>
键稳定、语义可读，参数和复数由格式引擎处理；缺键可发现并可回退，翻译上下文和长度约束进入交付合同。
</details>

### 第 25 课：Intl：日期、数字、货币、复数与排序`【核心必学】`
Intl.DateTimeFormat、NumberFormat、PluralRules、Collator 使用宿主 locale 数据，避免手拼分隔符、时区缩写和复数；货币必须同时给 currency，时区显式设置并说明业务时区。Locale 协商处理用户偏好、应用支持与 fallback；不同浏览器/ICU 版本输出可能细微不同， SSR 与客户端 hydration 要固定 locale/timeZone 防止不匹配。

**自测与复盘**：把 1234567.89 美金额度和日期按 zh-CN、en-US、ar-EG 格式化，并比较时区与货币显示。
<details>
<summary>参考要点</summary>
按业务 locale 与明确 timeZone/currency 调用 Intl；服务端客户端配置一致防 hydration 差异，排序用 Collator 而非固定码点比较。
</details>

### 第 26 课：RTL 镜像、文本扩展与视觉布局`【核心必学】`
阿拉伯语/希伯来语 RTL 不只是 flex-direction 反向：逻辑属性 margin-inline/start-end、边框、图标方向、滚动条、数字/URL、混合双向文本与键盘方向都要处理。布局为译文长度预留 30% 以上扩展，避免固定高度按钮与截断关键信息；伪本地化可提前发现硬编码和溢出。direction 与 lang 属性要随语言设置。

**自测与复盘**：用逻辑属性重构一条 RTL 卡片与表单，并加入德语长词、阿拉伯语文本、图标镜像和非镜像货币符号检查。
<details>
<summary>参考要点</summary>
镜像遵循逻辑方向，图标按语义决定是否反转；文本扩展与换行优先于截断，lang/dir 和双向隔离保证读屏与混合内容正确。
</details>

### 第 27 课：技术 SEO：元数据、Open Graph、结构化数据与抓取`【核心必学】`
每页有唯一标题、描述、canonical、hreflang、Open Graph/Twitter 元数据与合理标题层级；结构化数据使用 JSON-LD 且与页面可见内容一致，不制造虚假评分。Sitemap/robots 与状态码反映抓取策略，SSR/静态渲染保证非 JS 抓取能读主内容；JS 渲染与客户端路由要避免重复/空 title。SEO 是长期技术卫生，不保证排名。

**自测与复盘**：为一个多语言商品页写 title/description/canonical/hreflang/OG/JSON-LD 和 sitemap 条目，并标注哪些必须与可见内容一致。
<details>
<summary>参考要点</summary>
元数据真实唯一，canonical/hreflang 互相对应，结构化数据与可见事实一致，抓取入口/状态码/sitemap 可读；技术 SEO 提升可理解性而非承诺排名。
</details>

### 第 28 课：毕业实战：把质量门禁接到真实发布链路`【核心必学】`
场景：一个多语言电商后台需要稳定发布。先按风险分层：类型/lint 与纯逻辑秒级，组件测覆盖表单/权限/错误，MSW 模拟网络合同，核心购买与权限流 Playwright 跨页；CI 分层分片，失败保存脱敏 trace。无障碍用组件语义+键盘/错误测试+人工读屏清单，i18n 用 pseudo locale/长文案/RTL/Intl 固定时区，SEO 验证关键页面结构与 sitemap。每次事故补最小回归，不堆无穷快照。

**自测与复盘**：提交一份发布门禁表：层级、触发条件、工具、超时、数据、产物、阻断规则、人工验收和 flake 治理 owner。
<details>
<summary>参考要点</summary>
门禁覆盖最高损失路径并给出快速反馈；自动测试保护行为，人工验收补辅助技术/视觉/语言质量；每类失败可定位、可重试但不靠重试掩盖，事故回归长期维护。
</details>

### 附录 A：测试金字塔 / 奖杯与 WCAG 清单

| 层级 | 主要保护 | 典型工具 | 成本/稳定性 | 避免 |
| --- | --- | --- | --- | --- |
| 静态与纯逻辑 | 类型、规则、边界 | TS、ESLint、Vitest | 低、稳定 | 只测实现细节 |
| 组件/集成 | 交互、状态、网络合同 | Testing Library、MSR/MSW、Vitest | 中 | 到处 mock 子组件 |
| 关键 E2E | 跨页用户任务 | Playwright | 高 | 固定 sleep、共享数据 |
| 人工无障碍 | 键盘、读屏、认知 | 浏览器/辅助技术 | 中 | 扫描器零违规即结束 |
| 视觉回归 | 稳定外观矩阵 | 截图/视觉工具 | 中 | 大而脆的全页快照 |

WCAG 快速清单：语义结构；键盘全路径；焦点清晰且不被遮挡；名称/角色/状态可由辅助技术获取；错误文本与字段关联；对比与不靠颜色；文本缩放与重排；动画可减少；超时/认证/拖拽等 2.2 场景有替代。

### 附录 B：12 道折叠自测

<details>
<summary>1. getByRole 为什么优于 CSS 选择器？</summary>
它按用户与辅助技术理解的语义和名称找控件，布局/类名重构不轻易破坏测试，并暴露缺失语义。
</details>
<details>
<summary>2. query 与 find 有什么区别？</summary>
query 同步可空结果，常用于断言不存在；find 等待异步出现，get 同步必须存在。
</details>
<details>
<summary>3. 为什么到处 mock 模块会削弱测试？</summary>
被测协作与网络语义可能被替掉，只剩实现自证；应只替外部边界并保留真实核心逻辑。
</details>
<details>
<summary>4. 假定时器还需等待 Promise 吗？</summary>
需要，假定时器通常不自动清空微任务/异步链，使用异步推进并等待可观察结果。
</details>
<details>
<summary>5. MSW 的边界是什么？</summary>
网络协议层；覆盖成功/错误/慢响应/取消，测试后重置 handler，未匹配请求不要静默放过。
</details>
<details>
<summary>6. 为什么不能到处 waitForTimeout？</summary>
它假设时间而非状态，慢设备偶发失败、快环境浪费；用自动等待和可观察条件。
</details>
<details>
<summary>7. storageState 有什么风险？</summary>
复用登录产物可过期、带敏感信息、掩盖登录缺陷；关键登录要单测，普通路径用隔离最小权限账号并脱敏。
</details>
<details>
<summary>8. Trace 里最值得看什么？</summary>
每步动作前后 DOM、网络、console、时序与源码；按业务步骤命名并对照失败断言。
</details>
<details>
<summary>9. Flaky 测试能靠重试修吗？</summary>
不能，重试只掩盖概率失败；要保留证据、分类修根因，临时隔离需 owner/期限/替代覆盖。
</details>
<details>
<summary>10. 自动无障碍扫描器能替代人工吗？</summary>
不能，它覆盖部分规则，无法完整判断键盘流程、读屏上下文、认知与动态反馈质量。
</details>
<details>
<summary>11. 为什么 Intl 要固定 timeZone？</summary>
同一数据因环境时区会显示不同，SSR/客户端 hydration 也可能不一致；业务时区要明确。
</details>
<details>
<summary>12. canonical 与 hreflang 各自是什么？</summary>
canonical 指向规范页面，hreflang 声明语言/地区替代；它们要与实际 URL、重定向和页面内容一致。
</details>

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 测试先保护“用户会损失什么”：登录、支付、权限和不可逆操作值得跨层证据；纯样式偏好不要堆贵用例。
2. 定位器先写角色和可访问名称，查不到先看产品语义是否缺失；为了让测试好写就加一堆 testid，会错过真实无障碍缺陷。
3. 失败先留 Trace、seed、版本、时区和数据 id；没有证据的“重跑一下”只是把概率 bug 留到上线，隔离必须带 owner 与期限。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
翻车现场：测试共享账号并行互相删数据；sleep 在 CI 偶尔失败；mock 得太真只剩前端自演；无障碍扫描通过但 Tab 进不了弹窗；翻译后按钮文字溢出；RTL 只反转了布局却让图标和读屏方向错。救火顺序：① 最小层级复现并确认失败是业务还是环境；② 查数据/时钟/网络/顺序与 Trace；③ 修状态隔离、语义、时序或翻译架构；④ 加最小回归和人工验收；⑤ 再谈并行、分片和缓存。

### 三、随身工具箱与老手组合口诀
工具：Vitest、Testing Library、MSW、Playwright Trace、浏览器无障碍树/axe、屏幕阅读器、Intl/伪本地化 RTL、CI 测试报告。口诀：语义先于选择器，合同先于快照；边界才用替身，失败先留证据；键盘读屏同走，多语内容同测。
