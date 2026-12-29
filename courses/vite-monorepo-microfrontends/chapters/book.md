# Vite、现代前端工具链、Monorepo 与微前端实战

> 官方文档直链（100% 离线正文只把链接作为参考，不加载外部资源）：[Vite 官方文档](https://vite.dev/guide/) · [pnpm Workspace](https://pnpm.io/workspaces) · [Turborepo 文档](https://turbo.build/repo/docs)
>
> 版本基线：`Vite · pnpm Workspace · Turborepo · Module Federation 思路`；前置建议：需先掌握现代 JavaScript、模块化与基础构建概念，建议有 Webpack 或 Vite 使用经验。

前端工具链决定代码如何被解析、转换、缓存、组合和发布。本课从原生 ESM 与 Vite 双管线起步，进入 pnpm Workspace、Turborepo、代码质量门禁，最后讨论微前端究竟解决什么问题、何时不该引入。

**离线学习约定**：每课先完成最小闭环，再做边界与失败分支，最后保存可复测证据。正文中的代码、命令和结论均不依赖 CDN、在线字体或远程脚本。

## 阶段一：零基础 · ESM 与 Vite 基础（第 1–5 课）

### 第 1 课：原生 ES Modules 如何改变前端构建史`【零基础必修】`
ESM 用静态 import/export 建立浏览器和工具都能分析的依赖图，模块在模块作用域执行且默认 strict；动态 import 可延迟加载。早期浏览器对模块解析、裸模块名、TypeScript/JSX 与 HMR 支持不足，bundler 负责转换和兼容。理解 ESM 的静态可分析性，才能理解 tree shaking、预构建和插件。

**自测与复盘**：浏览器的三模块 import 图手算执行顺序，并标出一个只能用动态 import 的交互后加载点。
<details>
<summary>参考要点</summary>
静态 import 形成可分析依赖图，动态 import 返回 Promise 并拆出异步边界；循环依赖会带来初始化时序问题。
</details>

<!-- WIDGET:build_monorepo_lab -->


> **主流开发工具 / IDE**：推荐使用 **WebStorm** 或 **VS Code（ESLint / Prettier / TypeScript 扩展）**，**勿用系统记事本编写代码**。

### 第 2 课：为什么传统打包器要全量打包`【零基础必修】`
Webpack 类工具会把入口依赖图转换、合并成浏览器可加载 chunk，再启动开发服务；大型项目冷启动可能要处理全图，修改一个模块还涉及缓存与重编译优化。全量图并非错误，它带来成熟兼容、代码分割和资源管线；问题是每个启动都承担全量预处理成本。

**自测与复盘**：描述传统开发服务器从入口到可访问页面的阶段，并指出冷启动最贵的两个工作。
<details>
<summary>参考要点</summary>
传统管线先解析依赖图再构建可服务产物；缓存、增量编译和并行转换决定冷启动，不能只盯服务器启动进程。
</details>

### 第 3 课：Vite 开发服务器：esbuild 预构建与按需 ESM`【零基础必修】`
Vite 开发时先发现裸依赖并用快速工具预构建成 ESM，再让浏览器按需请求源码模块；修改源码只转换受影响模块并通过 HMR 推送。依赖预构建把 CommonJS/多文件依赖变成稳定缓存，避免浏览器瀑布式请求。预构建不是生产产物，首次依赖发现与缓存失效仍可能触发重优化，需要看调试日志。

**自测与复盘**：打开依赖预构建与优化调试信息，说明一次新装依赖后为何首次启动慢、之后为何快。
<details>
<summary>参考要点</summary>
开发服务器依赖预构建缓存与浏览器原生 ESM；缓存键受配置、锁文件与依赖变化影响，问题要看 optimize 日志。
</details>

> 图解占位 `P-200`：先全量打包再启动 vs 按需 ESM 即开即热开发服务对比。目标文件 `assets/illustrations/vite-monorepo-microfrontends/01-webpack-vs-vite-dev-server.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

### 第 4 课：Vite 生产构建：Rollup/Rolldown 思路`【零基础必修】`
开发与生产是两条适合不同目标的管线：开发追求按需服务，生产追求分析、优化、chunk、CSS/资源指纹和压缩。传统 Vite 生产基于 Rollup，现代版本逐步引入 Rolldown 等统一思路，具体版本能力以官方文档为准。你不能拿开发时未打包的请求规模判断生产 bundle，也不能把生产 chunk 策略硬套到每个开发请求。

**自测与复盘**：列出开发与生产在入口、模块格式、依赖预处理、压缩、资源指纹和评估指标上的五项差异。
<details>
<summary>参考要点</summary>
开发优化的是启动、按需与 HMR，生产优化的是传输、缓存、正确性与部署；用各自产物和指标验证，不混用结论。
</details>

### 第 5 课：Vite 配置、脚本与最小工程骨架`【核心必学】`
vite.config 负责插件、resolve、server、build 等阶段配置，package.json 明确 dev/build/preview/typecheck 等脚本和依赖版本；锁文件保证解析可复现。环境相关值通过模式文件或运行时配置传入，不在配置里藏秘密。先建立可重复安装、可类型检查、可构建、可预览的最小骨架，再逐步加插件。

**自测与复盘**：为 Vue/React 项目列出 dev、build、preview、typecheck 与测试脚本，说明每个脚本读哪些配置和输入。
<details>
<summary>参考要点</summary>
配置与依赖锁定是构建输入；脚本对应用户可执行的验证动作，不能只留 dev 和 build 两条且跳过类型检查。
</details>

## 阶段二：入门 · 插件、资产、环境与缓存（第 6–11 课）

### 第 6 课：Vite/Unplugin 插件钩子：开发与构建双阶段`【核心必学】`
插件要声明作用阶段、调用钩子与顺序，并能产生模块、转换源码、处理加载、解析路径或监听文件。开发服务器与生产构建的钩子集合不同，插件若只在 build 生效，HMR 表现会与产物不同。写插件先确定输入输出、缓存键与幂等性，避免每次重新计算全项目，也不要偷改全局 AST 或吞掉错误。

**自测与复盘**：写一个只在 markdown 变换时注入版本标记的最小插件，分别验证 dev、build、watch 与错误传播。
<details>
<summary>参考要点</summary>
插件是构建管线节点，必须声明执行环境与结果；缓存依赖文件内容和配置，错误让构建失败而不是输出坏产物。
</details>

### 第 7 课：静态资源：public、import、URL 与内联阈值`【核心必学】`
public 下资源按原路径复制，适合无需处理且路径稳定的文件；源码 import 的图片可得到带 hash URL，小资源可能被内联以减少请求，大资源生成独立文件。字体、Worker、CSS url 与跨域资源都有不同处理；base 路径影响部署子目录。不要把 dynamic import 的 URL 用字符串拼到分析器看不见。

**自测与复盘**：判断 favicon、组件图片、中文大图和 Worker 文件应放 public 还是源码 import，并说明 URL 与缓存差异。
<details>
<summary>参考要点</summary>
public 保持路径不参与哈希优化，import 资源参与依赖图；生产长期缓存优先内容指纹，稳定外部路径才放 public。
</details>

### 第 8 课：Vite 环境变量与客户端泄露红线`【核心必学】`
Vite 会把匹配前缀的客户端环境变量替换进产物，常见前缀 VITE_，因此其中任何值都等于公开给用户。数据库密码、云 Secret、私钥与内部服务地址只能留在服务端/边缘运行时；构建时公开配置若可被攻击者利用也要重新评估。模式文件、shell 变量与优先级要明确，并向客户端提供白名单 schema。

**自测与复盘**：审计一组变量：VITE_API_URL、VITE_MAP_KEY、DATABASE_URL，决定哪个可 expose、哪个必须走后端代理并说明风险。
<details>
<summary>参考要点</summary>
决定安全的是是否进入客户端，不是变量名听起来是否敏感；公开 key 即使设计可公开也要限域、限额和可轮换。
</details>

### 第 9 课：HMR 模块图、缓存与状态边界`【核心必学】`
HMR 根据模块图找接受更新的边界，React Fast Refresh/Vue HMR 借助框架插件尽量保留组件状态；但 store、全局监听、定时器和在模块初始化时建立的外连不会自动清理导致重复。模块热替换后检查 cleanup，必要时 full reload 比偷偷累积状态更诚实；HMR 只用于开发，不用于生产升级。

**自测与复盘**：给一个带 setInterval 与全局事件的模块加 import.meta.hot.dispose 清理，验证多次修改不重复。
<details>
<summary>参考要点</summary>
HMR 更新模块并沿接受边界传播；副作用生命周期不清会造成重复，生产更新仍靠构建与缓存版本。
</details>

### 第 10 课：别名、TS Paths 与依赖预构建失效`【核心必学】`
resolve.alias 与 tsconfig paths 要指向同一真实源目录，避免类型解析和运行解析分叉；monorepo 中本地包源码 alias 可能绕过 package exports，开发便利但生产构建行为不同。新增/升级依赖、锁文件或 commonjs 入口变化会触发预构建失效。调优前先看 optimizeDeps 日志与缓存目录。

**自测与复盘**：为 @ui/* 本地包设计 alias、tsconfig 与 package exports 一致方案，并验证 build 不引用错误 dist。
<details>
<summary>参考要点</summary>
开发与生产解析必须尽量一致；alias 是路径映射不是包 API，优先用 workspace 包入口，调试缓存要先确认输入变化。
</details>

### 第 11 课：构建目标、Legacy 与 polyfill 边界`【核心必学】`
build.target 决定语法转换，Polyfill 解决运行环境缺失的 API；现代浏览器 baseline 与旧设备支持面要按产品数据确定，不能默认所有客户都升级。转换过多会增加体积与调试难度，按需引入 polyfill 需防重复和全局污染；CSS 兼容与布局也要在真实目标环境测试。

**自测与复盘**：根据用户浏览器数据选择 target 与两个必要 polyfill，并说明为何不无脑兼容十年前设备。
<details>
<summary>参考要点</summary>
语法转译与 API Polyfill 是两件事；目标由用户与合同决定，polyfill 要按实际缺口、加载范围与性能验证。
</details>

## 阶段三：进阶 · 性能工具链、pnpm 与 Monorepo（第 12–17 课）

### 第 12 课：Rspack、SWC、Oxc 与 Biome 的工具链演进`【核心必学】`
JavaScript 工具正从不同语言实现转向 Rust/Go 等原生可执行程序，并行、共享 AST 和统一转换器提升冷启动与 CI 吞吐。Rspack 偏向兼容 Webpack 生态配置，SWC/Oxc 提供转换与压缩/分析基础，Biome 提供格式化与 lint 组合。选型要看插件生态、行为兼容、团队调试能力与迁移成本，不是跑分越高越适合。

**自测与复盘**：为现有 Webpack 大项目和新建 Vite 小项目分别选转换器/打包器，列出兼容验证与退出策略。
<details>
<summary>参考要点</summary>
工具迁移先验证规则等价与产物行为，再比速度；生态兼容、调试、缓存和回滚成本与基准跑分同样重要。
</details>

### 第 13 课：pnpm 内容寻址存储与硬链接机制`【核心必学】`
pnpm 把包内容放全局内容寻址存储，再在 node_modules 用硬链接或重链接建立实例，节省重复磁盘并保持完整性；其严格依赖布局避免未声明依赖偶然解析。不同文件系统、压缩文件系统与容器层会影响链接行为，部署镜像要保留可用结构。不要把节省磁盘误解为依赖共享运行实例。

**自测与复盘**：画出一个包被两个 workspace 引用时的 store 与 node_modules 链接关系，并说明生产镜像复制什么。
<details>
<summary>参考要点</summary>
内容寻址减少重复内容，node_modules 链接表达依赖；构建/运行依赖必须显式声明，部署不能假设开发机链接自动存在。
</details>

### 第 14 课：workspace:*、协议与本地包版本边界`【核心必学】`
workspace 协议把内部依赖解析到当前仓库包，发布时由工具替换或处理版本策略；内部包也要有稳定 name、exports、types 和构建顺序。直接引用另一个包的 src 会绕过公开 API 与产物边界，短期省构建、长期制造耦合。依赖版本与 peerDependencies 表示宿主合同，不能把框架复制进多个共享包。

**自测与复盘**：为 @repo/ui 设计 package.json：name、exports、types、peerDependencies 被 app 消费，并决定是否 workspace:*。
<details>
<summary>参考要点</summary>
内部依赖仍要有包合同；workspace 解析不等于无边界源码共享，公开发布要考虑版本替换和 peer 合同。
</details>

### 第 15 课：Monorepo 任务图、包边界与增量影响`【核心必学】`
Monorepo 把相关包放在一个仓库便于原子修改，但每个包仍需清晰输入、输出与依赖方向；应用不应反向依赖另一个应用，公共包不能导入私有领域。变更集/影响图可按 git diff 和 package graph 决定测试任务，先求正确再增量。模块边界靠 exports、lint 规则与依赖检查落地，不靠目录名约定。

**自测与复盘**：画 apps、packages/ui、packages/utils、packages/auth 的允许依赖图，标出两个错误反向依赖。
<details>
<summary>参考要点</summary>
允许依赖必须无环且表达领域所有权；增量任务基于真实输入，公共包变更影响所有消费者，不能只看当前目录。
</details>

### 第 16 课：Turborepo 任务管道与哈希输入`【核心必学】`
Turborepo 用任务管道描述依赖任务，如 build 依赖上游 ^build，test 依赖本包 build；缓存键来自包文件、环境、配置与命令输入。任务并行度受依赖图约束，日志和输出目录必须声明，否则缓存命中会缺产物。动态环境变量、生成文件和未声明输入会造成“命中缓存却结果错误”，比慢更危险。

**自测与复盘**：为 ui、utils、web 三包写 build/test 任务依赖与输出，列出会影响缓存键的五个输入。
<details>
<summary>参考要点</summary>
任务图决定顺序，缓存键决定能否复用；所有可影响结果的输入与输出都要声明，环境秘密不进入可共享缓存日志。
</details>

### 第 17 课：远程缓存与 CI 产物治理`【核心必学】`
远程缓存能在不同机器和 CI 复用任务结果，收益大也要处理认证、隔离、保留期与供应链安全；缓存上传工具有权限边界，公开 repo 与 fork PR 不应误读私有缓存。缓存命中日志和统计用于发现低命中与巨大产物，构建输出要保留可追溯版本。缓存是加速器，丢失时必须能完整重建。

**自测与复盘**：设计缓存读写权限：本地开发者可读团队缓存，可信主分支可写，fork PR 只读或隔离，并说明日志脱敏。
<details>
<summary>参考要点</summary>
远程缓存必须可丢弃、权限最小、跨分支隔离；它不能作为唯一产物来源，秘密和用户数据不得进入共享输出。
</details>

## 阶段四：深入 · 质量门禁与微前端架构（第 18–23 课）

### 第 18 课：ESLint Flat Config 与规则分层`【核心必学】`
Flat Config 用显式数组组合文件匹配、插件与规则，替代隐式 extends 继承魔法的理解成本；规则应按语言、框架、测试、Node/浏览器环境分层，生成文件单独忽略。错误规则阻断正确性问题，警告规则处理风格或迁移；规则升级要有 codemod/清理计划，不能把数百 warning 永久挂着。

**自测与复盘**：为 TS + Vue/React + Node 脚本配置四层 Flat Config，并给旧规则迁移设 warn 到 error 的阶段。
<details>
<summary>参考要点</summary>
配置层表达运行环境与文件范围；自动修复优先，阻断规则要稳定高价值，警告需有清零或降级策略。
</details>

### 第 19 课：Prettier、Biome 与格式化边界`【核心必学】`
格式化器负责稳定排版，lint 负责代码质量；两者同类规则不要同时抢修形成循环。Prettier 插件生态广，Biome 可组合 lint/format 且原生速度快，选择时评估语言/框架支持、编辑器一致性与 CI 版本。格式化提交最好与语义提交分离，生成文件忽略列表明确，不因格式化制造巨大不可审 diff。

**自测与复盘**：给项目写格式化范围、忽略项与 lint 分工，说明为什么不应在同一个业务 PR 全库格式化。
<details>
<summary>参考要点</summary>
格式规则交给单一权威工具并锁定版本；质量规则和排版尽量不重复，生成物/外部代码明确忽略。
</details>

### 第 20 课：Husky、lint-staged 与提交门禁`【核心必学】`
本地钩子用于快速反馈而 CI 是最终权威，lint-staged 只处理暂存文件但可能漏跨文件类型或未运行完整 typecheck；pre-commit 保持秒级，pre-push/CI 再跑重任务。钩子安装失败要可诊断，不能绕过所有人却宣称门禁存在。提交信息规范服务于变更日志与自动化，不应成为空洞形式。

**自测与复盘**：设计 pre-commit 格式化/lint、pre-push 单测/类型、CI 完整构建的职责分层，并说明紧急绕过的审计办法。
<details>
<summary>参考要点</summary>
本地钩子优化反馈速度，CI 保障完整可复验；暂存文件检查不是全仓正确性，绕过要有权限和记录。
</details>

### 第 21 课：微前端的核心问题：JS 沙箱与运行时隔离`【核心必学】`
微前端把可独立开发部署的子应用组合成用户感知的统一产品，首要问题是运行时隔离：全局变量、样式、事件、路由、错误与定时器可能互相污染。qiankun 类框架用代理/快照做 JS 沙箱，但 Proxy 与 eval 类方案有兼容、源码来源和性能边界，现代浏览器更关注 ES Module 作用域与 iframe。沙箱不能替代权限与供应链安全。

**自测与复盘**：列出一个全局 window.store、polyfill 修改与未清理 setInterval 对主应用的影响，并选出隔离手段。
<details>
<summary>参考要点</summary>
沙箱目标是限制共享全局副作用，不是完全安全隔离；第三方不受信代码应进跨域 iframe，普通团队模块优先显式 API。
</details>

### 第 22 课：CSS 隔离、路由与跨应用通信`【核心必学】`
CSS 命名、Shadow DOM、scoped 样式和 iframe 提供不同隔离强度；前缀不能防恶意覆盖，Shadow DOM 不隔离全局字体继承与所有 CSS 变量。路由要明确主应用拥有浏览器 URL 还是子应用接管，基路径/历史模式/刷新回退统一。通信优先事件契约与版本化消息，避免直接共享可变 store；全局事件总线需要命名、schema、取消订阅与错误边界。

**自测与复盘**：设计主从通信协议：命令、事件、查询三类消息带 version、source、payload，说明谁可发和失败如何返回。
<details>
<summary>参考要点</summary>
跨应用通信用最小公开合同并避免共享内部对象；路由所有权唯一，CSS 隔离按信任与成本选择，订阅必须可释放。
</details>

### 第 23 课：iframe、qiankun 与 Module Federation 的取舍`【核心必学】`
iframe 提供最强浏览器级隔离但尺寸、通信、路由、弹层与性能成本高；qiankun 便于把现有子应用挂载到 DOM，需处理沙箱与生命周期；Module Federation/ESM 远程模块更轻但共享依赖版本、加载失败、运行时作用域与安全校验复杂。评估先问隔离需求、独立部署收益、团队规模与回退能力，再选方案。

**自测与复盘**：针对“两个内部团队共享设计系统但独立发布”的需求比较 iframe、qiankun、Module Federation 与普通 workspace 分包。
<details>
<summary>参考要点</summary>
隔离越强通常集成体验成本越高；远程代码加载需版本与完整性控制，内部页面模块多数可先共享包和路由而非微前端。
</details>

## 阶段五：精通 · 微前端落地、桌面与综合案例（第 24–28 课）

### 第 24 课：何时不该上微前端`【核心必学】`
微前端会增加运行时边界、版本兼容、监控、跨应用调试、重复依赖和用户体验一致性成本。只有独立发布节奏、清晰团队所有权、不同技术栈或故障隔离收益足以覆盖成本时才值得；短期团队小、共享状态多、页面强耦合时，普通 Monorepo 包与模块化路由更可靠。先评估组织问题能否靠约定和 CI 解决。

**自测与复盘**：为三个场景判断是否上微前端，并写出不采用时的替代方案与未来触发条件。
<details>
<summary>参考要点</summary>
技术边界应服务组织边界；若发布权和契约尚不清晰，微前端会放大混乱；先用模块边界、包和工作流建立所有权。
</details>

### 第 25 课：Module Federation 与运行时共享依赖`【核心必学】`
Module Federation 让构建产物在运行时暴露/消费模块，shared 配置可控制单例与版本范围，但不同 React、设计系统或状态库版本会带来 hooks/context/样式不一致。远程入口是生产供应链，必须锁定 URL/完整性、超时、降级与版本协商；构建时图不等于运行时图，失败不能拖垮主页面。

**自测与复盘**：设计主应用对远程 Dashboard 的加载：版本范围、加载超时、错误边界、共享 React 单例与缓存策略。
<details>
<summary>参考要点</summary>
共享依赖优先框架单例和明确公开库，业务状态不共享；远程加载要有版本、超时、失败隔离与可观测，任何远程故障都可降级。
</details>

### 第 26 课：Monorepo + 微前端的发布与可观测性`【核心必学】`
Monorepo 可以保存主壳、子应用与共享契约，但发布仍按所有权独立进行；契约包版本、兼容测试、灰度顺序和回滚必须贯通。监控需带应用/版本/路由/远程模块维度，追踪加载失败、性能与消息异常；构建缓存与远程缓存不应混淆运行版本。不要让“同仓库”误以为可以随时原子部署全部线上实例。

**自测与复盘**：画一次共享设计系统升级的发布波次：先共享包、再子应用灰度、最后主壳启用新版本，并写每步回滚。
<details>
<summary>参考要点</summary>
仓库原子性不等于线上原子性；先在兼容窗口内升级生产与消费，使用契约测试、灰度、版本指标和独立回滚。
</details>

> 图解占位 `P-201`：Monorepo 共享基础包依赖图与微前端主/子应用隔离壳示意。目标文件 `assets/illustrations/vite-monorepo-microfrontends/02-monorepo-pnpm-microfrontend.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

### 第 27 课：Electron 与 Tauri 桌面打包入门`【核心必学】`
Electron 把 Chromium 与 Node.js 一起打包，前端生态复用高、体积和内存较大，需要隔离 renderer、限制 Node 暴露、CSP 与安全更新；Tauri 用系统 WebView 与原生后端通信，包小但 WebView 行为随系统变化，需要评估能力、插件和平台支持。两者都涉及签名、安装更新、文件权限与 IPC 输入校验，网页安全不能丢。

**自测与复盘**：为内部工具比较 Electron 与 Tauri 的体积、系统 WebView、原生能力、签名更新和安全边界，选一个并写理由。
<details>
<summary>参考要点</summary>
Electron 一致性与控制力高但成本大，Tauri 更轻但依赖系统 WebView；桌面安全重点是 renderer 隔离、IPC 校验、最小权限、签名与自动更新。
</details>

### 第 28 课：毕业实战：把多包后台收敛为可维护工具链`【核心必学】`
场景：三个团队共用一个后台，共享 UI、鉴权、图表和工具包，发布冲突频繁。先画依赖与所有权，选 pnpm workspace + Turborepo 管共享包构建缓存，Vite 管应用与库开发，ESLint/Biome 分工，契约测试防版本破坏；只有独立发布收益明确的模块才做远程加载。最终给出任务图、CI 分层、环境变量清单、缓存安全、灰度与回滚方案，并用产物与任务耗时证明收益。

**自测与复盘**：提交一份架构一页纸：包图、任务图、构建与质量门禁、环境秘密边界、发布/回滚和三项量化验收指标。
<details>
<summary>参考要点</summary>
方案先解决依赖和发布根因，只引入能对应明确收益的工具；用构建时间、缓存命中、失败率、独立发布周期与回滚演练验收。
</details>

### 附录 A：工具链选型对照表

| 工具/方案 | 强项 | 主要边界 | 适合验证 |
| --- | --- | --- | --- |
| Vite | 开发按需 ESM、HMR、现代插件与生产 Rollup/Rolldown 管线 | 依赖预构建缓存、生产仍需分析 | 启动、HMR、chunk、部署产物 |
| Webpack | 成熟生态、复杂资源与兼容配置 | 大图冷启动/配置复杂度需治理 | 兼容插件、资源规则、迁移等价 |
| Rspack | 高性能且生态兼容思路 | 插件/行为兼容与迁移验证 | 大项目构建耗时与产物一致 |
| esbuild/SWC/Oxc | 原生速度、转换/压缩基础 | 类型检查/生态不是全包办 | 单任务吞吐与语法兼容 |
| pnpm Workspace | 内容寻址、严格依赖、内部包 | 链接/部署与包边界要理解 | 磁盘、依赖声明、任务图 |
| Turborepo | 任务图、哈希缓存、远程缓存 | 动态输入/输出/秘密治理 | 命中率、CI 总时长、可重建 |
| iframe 微前端 | 浏览器级隔离 | 路由/弹层/通信/性能成本 | 不受信第三方、强隔离 |
| qiankun/运行时挂载 | 现有子应用集成 | JS 沙箱与 CSS/路由边界 | 多团队独立发布、生命周期 |
| Module Federation | 运行时远程模块与共享 | 版本/失败/供应链复杂 | 独立部署、共享框架、降级 |

### 附录 B：12 道折叠自测

<details>
<summary>1. Vite 开发为什么能按需请求模块？</summary>
预构建裸依赖后利用浏览器原生 ESM，按模块图请求与转换，不必每次先产完整 bundle。
</details>
<details>
<summary>2. Vite 开发快是否等于生产包小？</summary>
不等于，生产优化、chunk、压缩、资源和真实运行成本仍需单独分析。
</details>
<details>
<summary>3. VITE_ 环境变量为什么不能放密钥？</summary>
匹配前缀的变量会进入客户端产物，等于公开，服务端秘密绝不能写。
</details>
<details>
<summary>4. plugin 为什么必须声明 apply/环境？</summary>
同一插件在 dev/build 钩子不同，错误作用域会造成行为分叉和缓存错误。
</details>
<details>
<summary>5. pnpm 硬链接是运行实例共享吗？</summary>
主要是磁盘内容复用与依赖布局，不是让两个项目共用可变运行对象。
</details>
<details>
<summary>6. workspace:* 能取消包边界吗？</summary>
不能，它只是解析内部版本；公开 exports、类型与依赖方向仍需维护。
</details>
<details>
<summary>7. Turborepo 缓存命中最怕什么？</summary>
未声明输入（文件、环境、配置）或输出，导致结果与输入不一致。
</details>
<details>
<summary>8. 远程缓存为何要做分支隔离？</summary>
防不可信代码读取私有产物或把污染产物提供给其他分支；秘密也不能进共享缓存。
</details>
<details>
<summary>9. ESLint 与格式化器为何要分工？</summary>
质量规则与排版规则若重叠会互相抢修；单一权威减少循环和噪声 diff。
</details>
<details>
<summary>10. 微前端沙箱是安全边界吗？</summary>
通常不是；它隔离共享全局副作用，不受信代码仍需 iframe/域名与服务端隔离。
</details>
<details>
<summary>11. Module Federation 远程加载失败怎么办？</summary>
隔离入口、超时、错误提示与降级，共享框架版本协商，监控版本和失败率。
</details>
<details>
<summary>12. 什么时候普通分包比微前端好？</summary>
团队/发布边界未独立、页面强耦合或共享状态多时，包边界与路由模块化成本更低。
</details>

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 先确认构建输入：源码、lockfile、环境、配置、插件版本和文件系统缓存；输入没锁住，再快的工具也只能制造更快的不确定性。
2. Monorepo 先画依赖方向和无环图，再开任务缓存；应用反向依赖或被公共包导入进私有领域，会让“共享”迅速变成全局耦合。
3. 微前端先问谁独立发布、谁承担线上失败；没有边界和契约，iframe 或 Federation 只会把单体问题复制成分布式问题。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
翻车现场：开发用 alias 直接读另一包 src，生产 exports 缺文件；Turborepo 命中缓存却缺环境变量；VITE_API_SECRET 打进 bundle；远程子应用升级 React 导致 hooks 崩；多个子应用共享可变 store 互相覆盖。救火顺序：① 固化版本/锁文件与复现命令；② 看解析路径、依赖图和产物；③ 核对缓存输入输出与环境；④ 验证微前端版本、隔离和失败边界；⑤ 回滚并补契约测试。

### 三、随身工具箱与老手组合口诀
工具：Vite debug/plugin analyzer、Bundle Analyzer、pnpm why/list、Turborepo dry run/task graph、Source Map/Network、Module Federation manifest、浏览器隔离审计。口诀：开发按需、生产有账；包有出口、图无反向；任务锁输入、缓存可重建；边界先组织、远程可降级。
