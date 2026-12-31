# Kotlin Multiplatform 与 Compose Multiplatform 实战：渐进共享到原生交付


围绕“渐进式共享、保留原生体验”展开：先理解 KMP 工程与平台源码集，再掌握网络、序列化、数据库、协程和依赖注入，随后深入 Swift 互操作、Kotlin/Native、Compose Multiplatform、多目标差异、增量迁移与发布治理。案例始终要求说明共享收益、平台代价与回退路径。


<!-- WIDGET:kmp_share_lab -->

## 阶段一｜零基础（第 1–5 课）

### 第 1 课：Kotlin Multiplatform 的渐进式共享哲学 `【零基础必修】`
**一句话：Kotlin Multiplatform 的渐进式共享哲学。**

#### 场景与目标
- 理解 KMP 不是要求所有平台共用一套界面，而是按收益逐步共享业务逻辑、数据层和工具能力，同时保留原生体验。 本课的目标不是罗列 API，而是能独立判断方案是否适配、识别关键依赖、构造可复现实验，并把结果沉淀为团队可复用的验收规则。 第一次接触这一主题时，不要急着背按钮或抄配置。
- 先把用户动作、系统边界、数据流向和失败后的可见结果连成一条主线，再用一个最小样例验证自己是否真正理解。 能用自己的话解释名词、指出输入与输出，并能复述一次失败的恢复路径，才算完成任务。

#### 原理与判断框架
KMP 把 Kotlin 编译到 JVM、Native 和 JavaScript 等目标，通过公共源码与平台源码协作。选择共享边界时要同时看变更频率、平台差异、复用收益和互操作成本；稳定且规则密集的领域逻辑最适合先共享。

#### 操作路径
列出登录校验、订单计价、网络协议、数据库、页面布局和相机调用六类能力，分别标注共享收益、平台差异与失败代价。

#### 红线与常见误区
把 KMP 理解成“一统双端 UI”或“把所有代码搬进 commonMain”，会为了形式共享牺牲平台体验并制造大量 expect/actual 分支。

#### 验收与迁移
能用变化频率和平台差异解释共享边界，提出先共享核心逻辑、保留原生界面的最小落地方案。

> 图解占位 `P-311`：共享 Kotlin 业务、网络与数据库层，上方分别接入 Jetpack Compose 与 SwiftUI。目标文件 `assets/illustrations/kotlin-multiplatform-kmp-compose/01-kmp-shared-logic-native-ui.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

#### KMP 与 Compose Multiplatform 分层架构

```text
shared/commonMain (Kotlin 业务逻辑 / 网络 / DB / Compose UI)
   ├──► androidMain (Android 实现 · expect/actual)
   ├──► iosMain     (iOS Framework · Swift 调用)
   └──► desktopMain / wasmJsMain
```

> **主流开发工具 / IDE**：推荐使用 **Android Studio / IntelliJ IDEA**（官方推荐 Kotlin 开发环境），**勿用系统记事本编写代码**。
### 第 2 课：跨平台 Kotlin 必会：类型、集合与协程基础 `【零基础必修】`

#### 场景与目标
掌握共同源码可用的 Kotlin 语法、空安全、数据类、密封类型、集合操作和协程基础，并知道平台专属 API 不能直接进入公共层。

#### 原理与判断框架
Kotlin 的强类型和空安全有助于把协议边界写清，但公共源码只能依赖共同标准库和已支持的多平台库。JVM 类、Android 类、Foundation 类型或线程 API 会破坏编译，应通过接口隔离，再由各平台实现。

#### 操作路径
用 data class、sealed interface 和 suspend 函数建模“加载中/成功/失败”结果，并检查代码只使用 commonMain 可解析的依赖。

#### 红线与常见误区
把 Java 时间、java.io、平台线程或 Android Context 偷渡进 commonMain，会让 iOS 编译失败或迫使项目堆满条件分支。

#### 验收与迁移
公共模型能表达成功、失败与取消，模块编译目标清晰，平台对象仅出现在对应源代码集中。

### 第 3 课：Gradle 多平台工程与 commonMain/androidMain/iosMain `【零基础必修】`
- **一句话：Gradle 多平台工程与 commonMain/androidMain。**

#### 场景与目标
看懂 Kotlin Multiplatform 的 target、source set、依赖配置和共享模块产物，能解释代码为什么只在某些目标中参与编译。

#### 原理与判断框架
source set 表示一组共享源码及依赖关系，目标平台通过 dependsOn 继承公共层；Gradle 负责每个 target 的编译、链接、测试和产物发布。依赖必须配置到正确层级，否则会出现 Android 可用、iOS 找不到符号。

#### 操作路径
画出一个 shared 模块的 commonMain、androidMain、iosMain、commonTest 与各 target 关系，并标注 Ktor、序列化、测试和平台实现的依赖位置。

#### 红线与常见误区
把平台依赖放在 commonMain、忽略 Gradle 与 Kotlin 插件兼容、在本地机器假设 iOS framework 自动出现，都会导致 CI 不可重复。

#### 验收与迁移
能从 source set 图追踪任一符号的来源与编译目标，新增依赖时知道应放公共层还是平台层。
### 第 4 课：expect/actual：声明共同契约与平台实现 `【零基础必修】`

#### 场景与目标
用 expect 声明平台必须满足的接口，用 actual 提供各目标实现，同时控制其数量和稳定性，避免把公共 API 变成平台拼盘。

#### 原理与判断框架
expect/actual 适合少量确实需要编译期平台替换的能力，如时间源、文件路径或系统信息；每个 actual 必须保持签名、异常与线程语义一致。能通过普通接口与依赖注入解决的差异，通常比 expect/actual 更容易测试和替换。

#### 操作路径
为“当前时间、随机 UUID、应用数据目录”写出 expect 声明，分别在 androidMain 与 iosMain 实现，并明确线程安全、错误和测试替身。

#### 红线与常见误区
为每个小差异添加 expect/actual、不同平台返回语义不一致、遗漏新 target 实现，会快速扩大维护矩阵。

#### 验收与迁移
每个 expect 都有清晰存在理由、完整 target 实现和共同测试契约，能用接口注入的地方没有滥用平台声明。

> 图解占位 `P-312`：统一 expect 接口向 Android、iOS 与 Desktop 各自 actual 平台实现分叉。目标文件 `assets/illustrations/kotlin-multiplatform-kmp-compose/02-kmp-expect-actual-targets.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

### 第 5 课：共享模块边界、API 设计与版本管理 `【零基础必修】`

#### 场景与目标
把共享模块当成长期维护的库来设计：公开 API 小、领域模型稳定、平台细节隐藏，并能被不同宿主应用独立升级。

#### 原理与判断框架
共享模块一旦进入 Android、iOS 和桌面多个消费端，破坏性修改会同步放大。公开接口应围绕业务用例和稳定 DTO，内部实现可替换；版本、原生二进制兼容和生产依赖要能追溯，避免消费端都依赖某个内部提交。

#### 操作路径
为一个 shared-core 模块写出公开接口、内部包、错误模型、版本策略和发布产物，列出哪些变更需要主版本升级。

#### 红线与常见误区
把内部数据库实体、NSObject 类型或界面状态直接暴露给宿主、依赖浮动版本、每个应用各自打一个私有分支，会造成升级地狱。

#### 验收与迁移
宿主只依赖稳定公开 API，版本记录能关联源码与产物，破坏性变化有迁移说明和并行过渡期。

## 阶段二｜入门（第 6–11 课）

### 第 6 课：Ktor Client：共享网络栈与平台引擎 `【核心必学】`

#### 场景与目标
- 用 Ktor 建立公共请求、序列化、认证、超时、日志和错误映射，同时理解不同平台引擎、证书和网络能力的差异。 进入工程实践后，重点从“知道是什么”转为“知道何时使用、怎样验证”。 先固定环境、版本、样本和观测值，再逐个改变变量；每项结论都要同时绑定操作步骤、原始证据、预期断言和清理结果，避免把偶发现象当成稳定结论。

#### 原理与判断框架
公共层定义请求与响应契约，平台提供 OkHttp、Darwin 等引擎。超时可能发生在连接、请求或整体阶段，重试还要判断幂等性；认证刷新需要串行协调，避免多个并发请求同时刷新令牌。

#### 操作路径
设计一个带访问令牌、401 刷新、幂等键、连接超时和错误分类的客户端，并画出刷新期间的并发请求如何等待与取消。

#### 红线与常见误区
把所有异常吞成字符串、跨平台硬套某个引擎配置、401 无限刷新或在日志打印令牌，会造成死循环与敏感信息泄露。

#### 验收与迁移
网络层能区分业务错误、认证失败、超时、离线和取消，重试次数与退避有上限，令牌不会进入普通日志。

### 第 7 课：kotlinx.serialization 与跨平台协议模型 `【核心必学】`

#### 场景与目标
用可序列化类型、默认值、未知字段策略和显式 DTO 处理服务端演进，不把网络协议直接扩散到业务和界面。

#### 原理与判断框架
序列化库在编译期生成编解码器，能在 Kotlin/Native 与 JVM 共享。服务端新增字段通常可忽略，但字段改名、类型变化和枚举新增需要兼容策略；DTO 到领域模型的映射还能隔离脏值与缺省规则。

#### 操作路径
为旧客户端、缺失字段、未知枚举、数字变大和日期格式变化设计样例，决定哪些字段可默认、哪些必须报错、哪些进入领域模型前要验证。

#### 红线与常见误区
直接把网络 DTO 传遍 UI、把未知枚举硬映射到默认成功、忽略金额和时间精度，会把协议变化变成业务错误。

#### 验收与迁移
协议演进样例都有预期结果，业务模型验证不变量，序列化异常不会被当作空数据成功展示。

### 第 8 课：SQLDelight 与 Room KMP：共享本地数据层 `【核心必学】`

#### 场景与目标
比较 SQLDelight 的 SQL 生成和 Room KMP 的抽象能力，建立迁移、事务、DAO、缓存键与平台数据库文件边界。

#### 原理与判断框架
共享数据库层能统一 schema、查询和事务语义，但 Android、iOS 的驱动、线程调度、加密和备份策略不同。迁移必须版本化并保留真实旧库样本，写入要使用事务，缓存键要包含账号和查询条件。

#### 操作路径
为离线订单设计表、索引、事务、迁移和清理策略，分别说明 SQLDelight 与 Room KMP 的 driver、测试方式和发布差异。

#### 红线与常见误区
直接改表不写迁移、在事务里做网络、数据库文件存明文敏感数据、把不同账号 token 写进同一缓存键，会造成数据损坏和越权展示。

#### 验收与迁移
旧版本数据库可升级且不丢关键数据，写入事务原子提交，敏感字段有加密与保留期限，跨账号查询隔离。

### 第 9 课：Coroutines 与 Flow：共享并发和背压 `【核心必学】`

#### 场景与目标
在 commonMain 使用结构化并发、状态流、通道与取消，理解线程调度不等于协程语义，并能处理背压与异常传播。

#### 原理与判断框架
协程让异步代码可取消且按作用域管理，Flow 提供冷流与操作符，SharedFlow/StateFlow 适合不同事件语义。Default、Main、IO 等调度器由平台实现；阻塞 API 必须放入合适调度器，流收集要避免在错误作用域泄漏。

#### 操作路径
为“搜索输入→防抖→取消旧请求→展示结果”构建 Flow 流水线，检查取消传播、空查询、快速切换和异常恢复。

#### 红线与常见误区
全局作用域启动任务、在取消后继续写缓存、把 StateFlow 错用于一次性事件、在 UI 线程执行阻塞 IO，会造成泄漏、重复动作和卡顿。

#### 验收与迁移
所有任务受作用域管理，快速切换结果不覆盖较新请求，阻塞工作有正确调度，异常不会取消无关流程。

### 第 10 课：Koin 共享依赖注入与平台装配 `【核心必学】`

#### 场景与目标
用共享模块声明依赖图，由 Android、iOS 与桌面宿主装配平台实现，同时保持构造器清晰、可替换和可测试。

#### 原理与判断框架
依赖注入的价值是显式装配和测试替换，而不是隐藏全局单例。共享模块应声明接口与生命周期，平台模块提供数据库驱动、网络引擎、时钟和安全存储实现；作用域必须与账号和页面生命周期匹配。

#### 操作路径
为 network、database、clock、secure storage 与 repository 写出接口和装配关系，标注 singleton、factory、scoped 及销毁条件。

#### 红线与常见误区
用全局 service locator 在业务内部随手取依赖、切换账号不重建作用域、把平台 Context 塞进长期单例，会带来泄漏和测试困难。

#### 验收与迁移
依赖图可静态阅读，所有平台对象由宿主创建，测试能替换时间、网络和存储，账号退出会释放对应作用域。

### 第 11 课：共享 Repository、离线缓存与测试 `【核心必学】`

#### 场景与目标
把网络、数据库、缓存失效与领域规则组合在共享 Repository 中，并用 commonTest 验证纯逻辑、迁移和并发。

#### 原理与判断框架
Repository 应对外提供稳定业务结果，内部决定先展示缓存还是等待网络、何时刷新以及如何合并错误。测试在 commonTest 中以假时钟、内存驱动和受控 dispatcher 复现竞态，平台集成测试再验证真实驱动。

#### 操作路径
为“先显示本地数据，再后台刷新并合并冲突”写状态、取消、失败和重启测试，并列出 commonTest 与平台测试各自边界。

#### 红线与常见误区
只测快乐路径、用真实时间 sleep、测试依赖网络、把平台 UI 测试塞进共享模块，会让共享测试慢且不稳定。

#### 验收与迁移
领域规则在多个目标运行相同断言，时间和调度可控，真实平台驱动另有独立集成测试。

## 阶段三｜进阶（第 12–17 课）

### 第 12 课：Swift 互操作总览：Kotlin 类型如何进入 iOS `【核心必学】`
- **一句话：Swift 互操作总览：Kotlin 类型如何进入 iOS。**

#### 场景与目标
- 理解 Kotlin/Native framework 暴露给 Swift 的命名、类型映射、包结构与线程规则，先识别不对齐再谈包装层。 进阶学习需要同时考虑正确性、性能和可维护性。 面对新方案，先写出约束与不变量，再讨论 API 和工具；如果方案不能说明失败边界、回滚方式、迁移代价和观测指标，就还停留在演示阶段。
- 实现时应优先让问题可定位，而不是只让快乐路径跑通。

#### 原理与判断框架
Kotlin/Native 生成 Objective-C 头并由 Swift 导入，许多 Kotlin 类型会改变形状：默认参数、重载、泛型、协程和 Flow 未必拥有 Swift 的惯用表达。互操作层应把共享 API 译为 Swift 友好的稳定门面。

#### 操作路径
选一个包含 suspend、Flow、sealed 结果和集合的共享 API，写出原始 Swift 形态与理想 Swift async/await 门面的差异。

#### 红线与常见误区
让 Swift 界面直接消费复杂生成的 Kotlin 类型、忽略线程要求、依赖生成类名，会让升级和重构随时破坏宿主。

#### 验收与迁移
共享模块有稳定公开面，Swift 宿主只面对小而惯用的接口，线程与生命周期要求有文档和测试。
### 第 13 课：泛型、集合、重载与默认参数的桥接陷阱 `【核心必学】`

#### 场景与目标
识别 Objective-C 头无法完整表达的 Kotlin 特性，学会以简单接口、显式类型和适配函数降低 Swift 使用摩擦。

#### 原理与判断框架
Kotlin 泛型和扩展函数在桥接后可能变成带辅助参数的类或函数，默认参数不会自动成为 Swift 默认值，方法重载可能改名。集合元素也会在 Swift 与 Kotlin 表示之间转换，过大集合会引入复制成本。

#### 操作路径
把一个泛型 Result<T>、带默认参数的分页函数和重载构造器改写为 Swift 易用的具体接口，并验证可选值、错误与集合转换。

#### 红线与常见误区
大量泛型边界、平台类型混合、依赖自动生成名称，会让 Swift 调用冗长且升级脆弱，还容易误判空值。

#### 验收与迁移
公开 API 在 Swift 中使用简单明确，默认行为和空值语义可见，热路径避免无意的大集合复制。

### 第 14 课：挂起函数到 Swift async/await 的取消语义 `【核心必学】`

#### 场景与目标
把 Kotlin suspend 的取消、异常和线程约束映射到 Swift 任务生命周期，确保页面离开展开时不会留下后台副作用。

#### 原理与判断框架
桥接层可把 suspend 暴露为异步调用，但 Swift Task 取消不一定自动传回所有 Kotlin 工作；必须确认 cancellation handler、错误类型、主线程回调和完成后状态。Kotlin 异常在 Swift 侧通常表现为错误，需映射为稳定错误码。

#### 操作路径
实现一个可取消的共享加载函数，让 Swift 取消任务时触发 Kotlin 协程取消，并验证网络取消、数据库写入和 UI 状态不会继续。

#### 红线与常见误区
假设 Swift 取消会自动停止 Kotlin、在后台线程直接更新 UI、把异常字符串当协议，会造成假取消和不可预测状态。

#### 验收与迁移
Swift 取消能传播到共享任务，错误可枚举处理，回调线程符合宿主约定，完成后不重复更新已销毁页面。

> 图解占位 `P-313`：Kotlin 挂起函数与 Flow 经桥接适配为 Swift async/await 并安全取消。目标文件 `assets/illustrations/kotlin-multiplatform-kmp-compose/03-kmp-swift-coroutines-bridge.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

### 第 15 课：Flow、回调与 Swift AsyncSequence 适配 `【核心必学】`

#### 场景与目标
为持续数据流设计安全的 Swift 消费方式，明确订阅生命周期、背压、错误结束、主线程分发与取消清理。

#### 原理与判断框架
Kotlin Flow 是冷流，SharedFlow 是共享热流；桥接到 Swift 时需要区分一次性结果和持续观察，并提供取消句柄。若 Swift 界面重复创建订阅而没有取消，会出现重复刷新、保留循环和后台工作。

#### 操作路径
把状态 Flow 包装成可取消的 Swift 接口，在视图出现时订阅、消失时取消，并定义初始值、错误和结束行为。

#### 红线与常见误区
把每个 Flow 当普通回调、在主线程做繁重映射、忽略订阅取消、对空共享流永不结束却等待首值，都会导致卡死或泄漏。

#### 验收与迁移
订阅只有一个明确所有者，取消后上游停止，主线程更新可控，错误与完成状态在 Swift 侧可区分。

### 第 16 课：密封类、枚举与错误模型的 Swift 表达 `【核心必学】`

#### 场景与目标
把 Kotlin sealed class/interface 的结果映射成 Swift 易穷举的类型，避免字符串错误码与无意义默认分支。

#### 原理与判断框架
Kotlin 密封层级经 Objective-C 导入后可能变成类层级，Swift 不能完全获得 enum 式穷举体验。稳定边界应通过小型桥接方法或显式结果枚举转换为 Swift 可读形式，同时保留原始错误用于诊断。

#### 操作路径
设计 Loading、Success、BusinessError、NetworkError、Cancelled 五态结果，在共享层保留完整信息，在 Swift 门面转换为枚举。

#### 红线与常见误区
直接暴露许多未封闭子类、用裸字符串沟通错误、把取消当错误弹窗，会让 Swift 实现遗漏分支并误报用户。

#### 验收与迁移
所有业务结果可被 Swift 稳定区分，取消不触发错误提示，未知情况保留可观测信息且不会伪装成功。

### 第 17 课：SKIE 改善 Swift API 的原理与边界 `【核心必学】`

#### 场景与目标
了解 SKIE 如何通过编译器插件生成更符合 Swift 习惯的 suspend、Flow、枚举和密封类型接口，并评估引入成本。

#### 原理与判断框架
SKIE 通过补充 Objective-C/Swift 声明改善 Kotlin 类型在 Swift 中的形状，减少手写包装；它仍受 Kotlin/Native 线程、取消、二进制兼容和工具链版本约束。引入前要验证 Gradle、Xcode、发布产物和调试体验。

#### 操作路径
对同一个共享 API 比较原生桥接与 SKIE 生成的 Swift 调用，评估可读性、二进制体积、构建复杂度、取消语义和回退方案。

#### 红线与常见误区
把 SKIE 当万能胶水、未锁定插件版本、以为它能改变业务层的线程约定或替换错误设计，会在升级时放大问题。

#### 验收与迁移
采用与否由实际 API 复杂度和团队维护能力决定，构建可重复，Swift 使用改善且取消、错误和线程语义可验证。

## 阶段四｜深入（第 18–23 课）

### 第 18 课：Kotlin/Native 内存、对象与线程模型 `【进阶精通】`
- **一句话：Kotlin/Native 内存、对象与线程模型。**

#### 场景与目标
- 理解 Kotlin/Native 对象生命周期、冻结历史变化、对象共享、主线程约束和异常跨边界规则，避免把 JVM 经验直接照搬。 深入阶段必须把系统放回真实约束中：线程与调度、内存与缓存、进程生命周期、网络波动、后台策略、签名和发布渠道都会改变结果。
- 分析时区分事实、推断和假设，先缩小影响面，再做最小实验；不要只凭某张截图、单次耗时或一段孤立日志下结论。

#### 原理与判断框架
现代 Kotlin/Native 内存管理已大幅放宽早期冻结限制，但对象仍受线程、引用循环和跨语言所有权影响。Swift 持有 Kotlin 对象、Kotlin 持有回调、原生线程回调 UI 都必须有明确释放路径和线程归属。

#### 操作路径
检查一个“Kotlin 监听网络并回调 Swift”的流程：对象由谁创建、在哪个线程、谁持有、取消后释放什么、日志是否保留敏感内容。

#### 红线与常见误区
循环持有闭包、在错误线程访问对象、进程退出不取消任务、用全局集合无限积累监听器，会造成泄漏和随机崩溃。

#### 验收与迁移
对象所有权图清晰，取消会断开引用，跨线程切换只经过安全入口，内存可随页面反复进出保持稳定。
### 第 19 课：Kotlin/Native 构建、Framework 与二进制兼容 `【进阶精通】`

#### 场景与目标
理解静态/动态 framework、架构切片、导出头、链接方式和发布产物的差异，为 Xcode 与 CI 提供可重现的共享库。

#### 原理与判断框架
iOS 最终消费的是链接后的二进制与头文件，源码正确不等于宿主可链接。Debug/Release、模拟器/真机架构、静态/动态 framework、依赖导出和符号裁剪都会影响体积与兼容；变更公开 API 需要消费端重新编译。

#### 操作路径
列出目标架构、模拟器与真机产物、Xcode 搜索路径、嵌入方式、依赖导出和版本号，验证从干净 checkout 到宿主构建的完整链路。

#### 红线与常见误区
混用不兼容二进制、Debug 产物误上架、公开头暴露内部依赖、构建脚本只在本机路径可用，都会导致 CI 或归档失败。

#### 验收与迁移
同一提交在多架构和 CI 上稳定产出，宿主无需个人配置，发布二进制可追溯并与源码版本一致。

### 第 20 课：Compose Multiplatform 架构与适用边界 `【进阶精通】`

#### 场景与目标
理解 Compose 的声明式 UI、重组、状态与多平台渲染目标，以及共享 UI 在 iOS 上需要额外处理的平台体验。

#### 原理与判断框架
Compose Multiplatform 可把 Composable UI、状态和部分资源共享到多个目标，但平台窗口、输入法、无障碍、生命周期和视觉规范仍有差异。共享 UI 适合设计系统和交互高度一致的场景，系统深度强或品牌原生要求高时需要混合方案。

#### 操作路径
为同一详情页列出可共享组件、平台专属容器、手势、文本选择和系统组件，评估全共享、核心共享 UI 与仅共享逻辑三种方案。

#### 红线与常见误区
为了提升复用率复制 Android 手感到 iOS、忽略语义树与键盘、把平台入口硬塞 commonMain，会降低体验并增加条件代码。

#### 验收与迁移
共享层级与设计系统边界清楚，iOS/Android 关键体验经过真机验证，平台专属入口不污染公共 UI。

### 第 21 课：Android、iOS、Desktop 与 Wasm 目标差异 `【进阶精通】`

#### 场景与目标
按目标平台重新评估输入、窗口、文件系统、权限、字体、性能、包体和浏览器沙箱，不把“可编译”当作“可交付”。

#### 原理与判断框架
JVM、Native、Desktop 和 Wasm 的运行时与系统 API 差异很大：桌面有多窗口与文件路径，移动有生命周期和权限，Wasm 受浏览器沙箱与网络线程限制。共享业务契约时，应给每个平台保留独立入口与验收条件。

#### 操作路径
为订单应用写出手机、桌面和 Wasm 三份能力矩阵，标注输入方式、存储、通知、后台任务、字体和无障碍差异。

#### 红线与常见误区
只因为 target 能编译就宣布支持、忽略 Wasm 的浏览器限制和桌面签名、在移动端照搬桌面快捷键，会造成发布后功能残缺。

#### 验收与迁移
每个声明支持的平台都有独立能力矩阵、交互验收和构建发布路径，不支持的平台要明确排除而非静默降级。

### 第 22 课：共享资源、图片、字体与自适应布局 `【进阶精通】`

#### 场景与目标
把字符串、图片、字体、尺寸和设计 token 纳入跨平台资源策略，同时处理平台格式、密度、本地化和无障碍。

#### 原理与判断框架
共享资源减少重复，但不同平台在 @2x/@3x、矢量、字体加载、排版和本地化复数规则上存在差异。资源命名与缺省语言要可验证，图片按显示尺寸解码，不把巨大原图直接交给所有目标。

#### 操作路径
为一个卡片列表建立字符串、深色主题、图标、图片尺寸和字体 token，列出 Android、iOS、Desktop 各自的加载与回退规则。

#### 红线与常见误区
硬编码中文、共享一张超大位图、缺字体回退、深色模式只换背景不换文字，会造成截断、模糊和低对比度。

#### 验收与迁移
资源在目标平台正确解析和缩放，缺失资源有显式回退，深色、高对比和大字体下仍可读。

### 第 23 课：增量迁移老 App：从一个小模块开始 `【进阶精通】`

#### 场景与目标
设计共存、渐进替换、双写与回退策略，让已有 Android/iOS 应用按业务价值引入 KMP，而不是一次性重写。

#### 原理与判断框架
迁移的核心是明确边界和可逆性：先选低平台耦合、高规则密度、可量化收益的模块，以稳定接口接入原生页面；新旧实现通过开关分流并比较结果，确认无回归后再扩大共享范围。

#### 操作路径
选择计价或同步模块，写出旧实现、新共享实现、适配层、灰度和回退路径，定义等价性与错误率比对指标。

#### 红线与常见误区
从登录或支付核心链路一次性重写、共享层直接依赖页面对象、没有双跑对照和回退开关，会把架构迁移变成高风险发布。

#### 验收与迁移
新旧实现输出可比较，灰度可按账号/版本回退，迁移不改变用户协议和平台体验，团队能独立发布共享模块。

## 阶段五｜精通（第 24–28 课）

### 第 24 课：共享模块测试矩阵与多目标 CI `【进阶精通】`
- **一句话：共享模块测试矩阵与多目标 CI。**

#### 场景与目标
- 在 commonTest、Android、iOS 和桌面任务间分配测试，并用缓存、矩阵与产物签名保证每次提交都能被验证。 精通不是掌握更多术语，而是能在冲突目标之间做可解释的取舍。 要能定义质量标准、拆分责任边界、设计观测与止损机制，并把方案交给别人复现。
- 最终产物应包含决策记录、自动化门禁、发布策略和复盘证据，而不是只留下个人经验。

#### 原理与判断框架
公共逻辑测试应在多个 target 共享断言，平台测试只覆盖差异驱动和宿主集成。CI 要固定 Gradle/Kotlin/Xcode/JDK 版本，缓存可安全复用，并把 framework 编译、测试、源码包与符号信息作为可追踪产物。

#### 操作路径
设计 PR 快速任务、合并后全目标任务和发布任务：单测、静态检查、framework 构建、宿主烟测、版本标签与制品归档。

#### 红线与常见误区
只在 JVM 跑测试却声明 iOS 支持、缓存覆盖生成源码、发布依赖本机路径、测试失败仍上传二进制，会让多目标质量失真。

#### 验收与迁移
每次提交都能从干净环境复现关键目标，测试结果和二进制绑定提交，发布制品有版本与校验信息。
### 第 25 课：共享模块性能：启动、体积与跨边界成本 `【进阶精通】`

#### 场景与目标
量化共享代码给宿主带来的启动、二进制体积、对象转换和跨语言调用成本，避免共享收益被隐性开销吃掉。

#### 原理与判断框架
Kotlin/Native 运行时、依赖和导出头会影响包体与启动；频繁把大集合在 Swift/Kotlin 间转换、每次新建协程作用域或反射式配置会放大延迟。优化要分启动、稳态吞吐、内存峰值和二进制增量观测。

#### 操作路径
对同功能原生实现与共享实现分别测冷启动增量、包体、列表数据转换和内存峰值，并把测量条件写入报告。

#### 红线与常见误区
只看代码行数节省、忽略运行时与依赖体积、在热路径反复跨语言转换，会得到“开发省事但产品更慢”的结果。

#### 验收与迁移
性能对比固定版本和设备，收益与代价均可见，热路径避免全量复制，超出预算时有缩小共享边界或缓存方案。

### 第 26 课：安全与隐私：共享层的加密、令牌与日志 `【进阶精通】`

#### 场景与目标
在公共业务层定义数据分级、密钥接口、脱敏日志和网络证书策略，平台安全存储通过适配器接入。

#### 原理与判断框架
共享层不应直接实现平台 Keystore/Keychain，也不能把明文令牌写入公共数据库。应通过安全存储接口保存小秘密，业务库只保留加密后的必要字段；日志采用结构化字段和白名单，崩溃上报在离开设备前脱敏。

#### 操作路径
列出令牌、刷新凭证、个人资料、支付结果和诊断日志的数据级别、存储介质、保留期限与访问者，设计安全存储接口。

#### 红线与常见误区
在 commonMain 自带明文密钥、日志打印请求头、崩溃参数包含手机号、数据库备份未加密，会跨双端一起泄露。

#### 验收与迁移
敏感数据默认不进入普通库和日志，密钥由平台安全区管理，脱敏规则有测试，账号退出会清除会话数据。

### 第 27 课：发布、版本与团队协作治理 `【进阶精通】`

#### 场景与目标
为共享库建立版本语义、变更记录、责任人、兼容门禁和消费方升级节奏，让 Android/iOS 团队不被隐性破坏。

#### 原理与判断框架
共享模块是多产品依赖点，API 变化需要影响分析而不是等宿主编译失败。兼容新增、弃用过渡、主版本破坏和紧急安全修复要有不同流程；产物、源码和文档必须由同一流水线发布。

#### 操作路径
制定一次包含新增接口、弃用旧方法和数据库迁移的发布计划，列出双版本共存、宿主升级顺序、回退和沟通节点。

#### 红线与常见误区
共享团队直接追主分支、无变更记录、破坏 API 只发群消息、安全修复不保留旧版本补丁，会让平台团队失去升级信心。

#### 验收与迁移
版本和变更可追溯，破坏性修改有迁移窗口，所有支持的消费版本都能获得必要安全补丁。

### 第 28 课：结课实战：原生 UI + 共享核心的完整 KMP 应用 `【求职考证】`

#### 场景与目标
把共享网络、序列化、数据库、协程、依赖注入、平台实现、Compose Multiplatform 与 Swift 互操作组合成可验收方案。

#### 原理与判断框架
最终方案必须证明为什么共享、共享了哪些契约、平台差异如何保留、何时全共享 UI、如何取消与测试、怎样增量和回退。架构图只有同时说明线程、数据流向、发布产物和失败恢复，才具备工程价值。

#### 操作路径
完成一个含列表、详情、离线缓存、搜索取消、安全存储、Android Compose 与 iOS SwiftUI 的示例；再为第二目标增加 Compose Multiplatform 共享详情 UI 作为对照。

#### 红线与常见误区
只展示能编译的 commonMain、未测 Swift 取消、数据库无迁移、没有性能与包体数据或把平台 UI 全部重写，不能算结课。

#### 验收与迁移
评审者能验证共享边界、取消与错误、迁移、测试矩阵、构建产物和性能代价，并能从开关回退到纯原生实现。

#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：用可跨端复用的 Kotlin 数据层保存 100 条收藏，同一 id 重复写入不新增记录，并按更新时间倒序输出；Lv1 用内存仓储验证契约，Lv2 在同一接口上增加 StateFlow 状态流与 Mutex 串行化。SQLDelight 适配器属于后续上线接入，不在本样例中冒充已实现。

**Lv1｜零基础最小版（Kotlin 2.0+ / JDK 21；本机无 kotlinc/Gradle，未实机编译）**

1. **建目录与最低版本**：安装 JDK 21 与 Kotlin 2.0+ 命令行编译器，确认 `java -version` 与 `kotlinc -version`。执行：
   - Windows PowerShell：`New-Item -ItemType Directory -Force kmp-favorites\src\commonMain\kotlin\com\example\fav`
   - macOS/Linux：`mkdir -p kmp-favorites/src/commonMain/kotlin/com/example/fav`
2. **写入完整代码**：创建 `kmp-favorites/src/commonMain/kotlin/com/example/fav/Catalog.kt`，以下 42 行只用 Kotlin 公共标准库，可直接成为 KMP `commonMain` 模型：

```kotlin
package com.example.fav

data class Favorite(
    val id: String,
    val title: String,
    val updatedAt: Long,
)

class FavoriteStore {
    // LinkedHashMap 保持插入顺序，同 id 覆盖实现幂等 upsert。
    private val rows = linkedMapOf<String, Favorite>()

    fun upsert(item: Favorite): Boolean {
        val existed = rows.containsKey(item.id)
        rows[item.id] = item
        return !existed
    }

    fun latest(limit: Int): List<Favorite> {
        val safeLimit = limit.coerceIn(1, 200)
        return rows.values
            .sortedByDescending { it.updatedAt }
            .take(safeLimit)
    }
}

fun main() {
    val store = FavoriteStore()
    var inserted = 0
    repeat(100) { index ->
        val item = Favorite("id-$index", "收藏 $index", index.toLong())
        if (store.upsert(item)) inserted++
    }

    // 模拟网络重试：同一 id 再次写入只更新时间，不增加行数。
    store.upsert(Favorite("id-0", "收藏 0-重试", 9_999))
    val latest = store.latest(100)
    check(inserted == 100)
    check(latest.size == 100)
    check(latest.first().id == "id-0")
    println("inserted=$inserted latest=${latest.size} top=${latest.first().title}")
}
```

3. **运行命令与预期输出**：在 `kmp-favorites` 目录执行 `kotlinc src/commonMain/kotlin/com/example/fav/Catalog.kt -include-runtime -d catalog.jar`，再执行 `java -jar catalog.jar`。预期输出：
`inserted=100 latest=100 top=收藏 0-重试`
放入 KMP 工程后，以 Gradle 桌面目标运行 `./gradlew :composeApp:run`；本机未安装 Kotlin/Gradle，不宣称已编译。
4. **真实报错与修法**：把持久化代码放进 `commonMain` 使用 `java.io.File` 时会报 `Unresolved reference 'File'`，因为 JVM API 不在公共源集；修法是一行把文件读写移到 `androidMain`/`iosMain`，公共层只依赖 `expect/actual` 或 `FavoriteRepository` 接口。

**Lv2｜进阶升级（StateFlow 状态流 + Mutex 幂等提交 + 大厂分层目录）**

目录树（≤72 列）：
```text
kmp-favorites/
├── shared/src/
│   ├── commonMain/kotlin/com/example/fav/
│   │   ├── domain/Favorite.kt
│   │   ├── data/FavoriteRepository.kt
│   │   └── state/CatalogStore.kt
│   ├── androidMain/kotlin/com/example/fav/Platform.android.kt
│   ├── iosMain/kotlin/com/example/fav/Platform.ios.kt
│   └── commonTest/kotlin/com/example/fav/ContractTest.kt
├── composeApp/src/commonMain/kotlin/ui/CatalogScreen.kt
└── iosApp/iosApp/
```

在 `CatalogStore.kt` 声明仓库端口并增加 43 行，串行化保存并把加载/错误状态暴露给 Compose：
```kotlin
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock

interface FavoriteRepository {
    suspend fun upsert(item: Favorite): Boolean
    suspend fun latest(limit: Int): List<Favorite>
}

data class CatalogUiState(
    val loading: Boolean = false,
    val items: List<Favorite> = emptyList(),
    val error: String? = null,
)

class CatalogStore(private val repo: FavoriteRepository) {
    private val state = MutableStateFlow(CatalogUiState())
    val uiState: StateFlow<CatalogUiState> = state.asStateFlow()
    // Mutex 保证刷新和保存顺序执行，避免旧响应覆盖新状态。
    private val gate = Mutex()

    suspend fun refresh() = gate.withLock {
        state.value = state.value.copy(loading = true, error = null)
        try {
            val rows = repo.latest(100)
            state.value = CatalogUiState(items = rows)
        } catch (e: Exception) {
            state.value = state.value.copy(loading = false, error = e.message)
        }
    }

    suspend fun save(item: Favorite) = gate.withLock {
        // 先按业务 id 幂等落库，再重新读取以确认 UI 与存储一致。
        repo.upsert(item)
        state.value = CatalogUiState(items = repo.latest(100))
    }
}
```
增量边界：两个界面同时点保存时，Mutex 保证顺序写入，`7/7` 契约夹具是 Android/iOS 的验收目标，不是当前运行结果。本文尚未提供 SQLDelight driver 或数据库迁移；接入时让适配器实现 `FavoriteRepository`，并在 `androidMain`/`iosMain` 用平台驱动验证重开存储恢复 100 条后再把该项写成已完成。因缺 Kotlin/Android/iOS 工具链，以上未实机编译。

**Lv3｜准上线加固**
- **配置与密钥**：API 基址、环境写入 `local.properties` 或构建参量，仓库只放 `.env.example`；第三方密钥不进入 `commonMain` 与日志。
- **日志与健康**：KMP 公共日志接口记录 `traceId/action/durationMs`，标题与用户号脱敏；启动时检查 SQLDelight schema 版本与磁盘余量并输出健康状态。
- **稳定性**：SQLDelight 使用主键 upsert，Repository 请求设 3 秒超时与 2 次退避重试；`CatalogStore` 用 Mutex 防并发覆盖，页面销毁自动取消收集协程。
- **安全与设备边界**：只走 HTTPS/TLS，ABI 和签名校验随发布门禁；只在自有 Android/iOS 设备验证，不默认申请定位、通讯录等无关权限。
- **CI 与回滚**：CI 跑 `./gradlew check`、SQLDelight 校验、Android 打包与 iOS framework 链接；数据库迁移写版本号并保留降级脚本，发布失败回滚上一版产物。
- **可测验收**：当前内存样例验证幂等 upsert 与 `StateFlow` 串行状态；上线前还必须补 SQLDelight 适配器实测，目标为双端夹具 7/7、断网恢复 100 条、连续重试 2 次无重复。
- **简历句**：示例目标：完成 KMP 收藏目录契约与状态流，2 个界面并发保存无旧值覆盖；接入 SQLDelight 并以 7/7 夹具、100 条离线恢复验收后再写进简历。

### 附录 A：KMP 共享层边界与常见多平台库对照表

共享不是越多越好：先按稳定性和平台差异划分责任，再看库生态是否能维持一致契约与独立测试。

| 层级/能力 | 建议共享 | 典型库或机制 | 平台责任 | 主要风险 |
| :--- | :--- | :--- | :--- | :--- |
| 领域模型与校验 | 优先共享 | commonMain Kotlin 类型、密封结果 | 保留稳定模型边界 | 把平台对象泄进公共层 |
| 网络协议与客户端 | 优先共享 | Ktor Client、kotlinx.serialization | 平台引擎、证书、代理策略 | 超时、刷新和日志泄漏 |
| 本地数据库 | 高收益共享 | SQLDelight 或 Room KMP | 驱动、文件、加密与备份 | 迁移缺失、线程和敏感数据 |
| 并发与数据流 | 共享语义 | Coroutines、Flow | 平台调度与 UI 生命周期 | 取消不传播、热流泄漏 |
| 依赖注入 | 可共享装配 | Koin 或手写容器 | 宿主创建平台依赖 | Context/对象进入长生命周期 |
| 界面 | 按一致性决定 | Jetpack Compose、SwiftUI、Compose Multiplatform | 输入法、无障碍、导航与系统感 | 为共享牺牲平台体验 |
| 安全存储 | 只共享接口 | Keychain、Android Keystore 适配 | 平台硬件与访问控制 | 明文令牌进入公共库 |

官方资料入口：

- [Kotlin Multiplatform 官方文档](https://kotlinlang.org/docs/multiplatform.html)
- [JetBrains KMP 开发文档](https://www.jetbrains.com/help/kotlin-multiplatform-dev/get-started.html)
- [Compose Multiplatform 官方文档](https://www.jetbrains.com/compose-multiplatform/)
- [Ktor 官方文档](https://ktor.io/docs/welcome.html)
- [SQLDelight 官方文档](https://sqldelight.github.io/sqldelight/)

### 附录 B：14 道折叠自测

<details>
<summary>1. KMP 与 Compose Multiplatform 是一回事吗？</summary>
不是。KMP 是 Kotlin 多平台编译与代码共享机制，可用于共享逻辑、数据甚至 UI；Compose Multiplatform 是构建跨平台界面的框架，属于 KMP 生态中的一种 UI 选择。

</details>

<details>
<summary>2. 什么代码最适合先放进 commonMain？</summary>
变化相对稳定、规则密集、平台无关且复用收益高的领域模型、校验、网络契约和数据逻辑；平台权限、生命周期、文件与界面入口留在对应源集。

</details>

<details>
<summary>3. expect/actual 与普通接口加依赖注入如何选？</summary>
接口注入更易测试、替换和扩展，适合大多数平台适配；expect/actual 适合少量必须编译期绑定的能力，且必须覆盖全部目标并保持语义一致。

</details>

<details>
<summary>4. Ktor 的超时为什么不能只看一个总时间？</summary>
连接、请求、整体与读取阶段失败含义不同；取消、重试和用户提示也不同。失败分类后再决定是否幂等重试，可避免超时但服务端已成功造成重复副作用。

</details>

<details>
<summary>5. 序列化模型遇到未知枚举应如何处理？</summary>
应保留原始值或进入明确的未知分支，不能默认映射为成功或最有价值选项；业务模型还要校验空值、范围和跨字段不变量。

</details>

<details>
<summary>6. SQLDelight 与 Room KMP 选型先看什么？</summary>
看团队 SQL 掌控力、现有 Android Room 资产、iOS 驱动体验、迁移工具、加密需求和公共查询测试方式；两者都要把平台驱动、备份与迁移纳入验收。

</details>

<details>
<summary>7. Flow 的 StateFlow 和 SharedFlow 关键差别是什么？</summary>
StateFlow 始终有当前值并合并相等更新，适合状态；SharedFlow 可配置重放与缓冲，适合事件广播。一次性导航弹窗往往不适合当状态重放。

</details>

<details>
<summary>8. Kotlin suspend 暴露到 Swift 后，取消会自动传播吗？</summary>
不能想当然。需要桥接层明确连接 Swift Task 取消与 Kotlin Job，确认网络和数据库任务停止，并把 Cancelled 与失败区分。

</details>

<details>
<summary>9. Swift 为什么常需要薄包装层？</summary>
Kotlin/Native 的类型、泛型、重载、默认参数、Flow 和密封层级经 Objective-C 导入后不一定符合 Swift 习惯；薄门面可提供稳定、可测试的 async/await 与枚举 API。

</details>

<details>
<summary>10. SKIE 能解决业务线程问题吗？</summary>
不能。SKIE 主要改善生成的 Swift 使用体验，仍受 Kotlin/Native 线程、对象生命周期、取消和错误模型约束。

</details>

<details>
<summary>11. Kotlin/Native framework 为什么要在 CI 构建？</summary>
模拟器/真机、架构、Debug/Release、Xcode 与 Gradle 版本都会影响二进制链接；固定 CI 环境才能保证宿主拿到可重现、可追溯的产物。

</details>

<details>
<summary>12. Compose Multiplatform 在 iOS 上最该验证什么？</summary>
手势竞争、文本输入与选择、软键盘、安全区、字体缩放、无障碍、导航返回、滚动惯性和性能帧时间，不能只验证界面能显示。

</details>

<details>
<summary>13. 增量迁移为何要先做双跑比对？</summary>
共享实现与旧实现同时处理同一输入可发现精度、顺序、错误和边界差异；开关与回退路径确保新实现异常时仍能保护用户。

</details>

<details>
<summary>14. 共享模块给包体带来哪些成本？</summary>
Kotlin/Native 运行时、依赖库、导出符号、framework 链接方式和多架构切片都会影响包体；还应测冷启动与高频跨语言转换成本。

</details>

#### R3 定向补强 · kotlin-multiplatform-kmp-compose

##### 最小实践闭环：共享规则，不共享整个应用
- 做一个“停车时长与费用预估”小交付：共享模块只保留时间区间计算、计价规则和输入校验，不依赖 Android Context、iOS UIKit 或网络框架。 Android 用 Compose、iOS 用对应界面分别显示同一组输入错误；平台分别注入当前时区和费用单位。
- 先为跨午夜、免费前 15 分钟、超过封顶价三个边界写共享测试，再让两端只映射界面事件。

- 完成证据包括共享模块的公开 API、两个端的失败截图或文字记录、一个平台特有能力的适配器说明、关闭一端后另一端仍可构建的记录。 若 Apple 目标的构建只能在 macOS 上完成，就如实标为未验证，不能用 Android 成功替代。
- 不要把每个页面都塞进 Compose Multiplatform；只统一确实稳定的规则和展示模型，原生导航、相机与系统授权留在各自平台。

### 实战要点与随身工具箱

下面把三条现场绝招、常见失误复盘与随身工具箱收口成可直接执行的手册；遇到线上故障先固定证据，再按边界止损。

#### 实战要点一：KMP 常见问题：能编译但 Swift 一调就卡

先别怀疑 Swift 语法，先查四件事：阻塞调用是不是放在主线程、Swift 取消有没有传到 Kotlin Job、Flow 是否有多个订阅未释放、回调闭包是否强引用页面。用最小宿主工程记录调用线程、对象地址、开始/取消/完成时间，问题通常会在三分钟内现形。

桥接层只做三件事：稳定类型转换、线程切换和生命周期取消。不要把业务判断塞进 Swift 包装，也不要为了“看起来纯 Kotlin”把平台特定代码堆进 commonMain。修复后要重复进入退出页面、快速切换并模拟后台，观察任务与内存是否真正停止。

#### 实战要点二：expect/actual 膨胀的止血办法

当 commonMain 出现几十个 expect、每个新功能都加三份 actual，说明边界选错了。先把平台能力收敛为少量端口接口：时钟、存储、网络引擎、权限、安全区和图像处理；领域层只依赖接口，通过 Koin 或构造器注入，平台实现留在各自模块。

只有编译器或 Kotlin/Native 运行机制确实要求平台替换时才保留 expect/actual。每个声明都写共同契约测试，包括错误、取消和线程；若无法为三个目标形成一致语义，就把它上移到平台 UI 或独立平台模块，不要用默认值掩盖差异。

#### 实战要点三：Swift 互操作发布核验单

发布前至少核对：framework 的架构与 Debug/Release、公开头是否只暴露稳定面、Swift 错误映射、取消传播、Flow 订阅清理、主线程回调和二进制版本号。用没有本地缓存的 CI 产物接入示例宿主，执行真实登录、列表、详情、离线与取消路径。

符号文件、Kotlin 与 Xcode 版本、依赖锁和最终 framework 校验值要一起归档。出现随机崩溃时，保留 Swift 堆栈、Kotlin/Native 符号、设备与操作时序，先隔离是对象生命周期、线程还是 Git/构建产物混用；不要通过全局 try/catch 吞异常或关闭崩溃采集。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`JVM`** | Java Virtual Machine | Java 虚拟机：把字节码翻译给不同系统运行 |
| **`Wasm`** | WebAssembly | 浏览器里接近原生速度运行的二进制代码格式 |
| **`UUID`** | Universally Unique Identifier | 随机生成的全局唯一编号，多机生成也不易撞车 |
| **`PR`** | Pull Request | 合并请求：提交代码前请队友审查改动再合入主分支 |
| **`JDK`** | Java Development Kit | Java 开发工具包（含编译器和运行时） |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
| **`SQL`** | Structured Query Language | 结构化查询语言：跟关系型数据库查数改数的通用语言 |
| **`Git`** | Git | 分布式版本控制工具：记录代码历史、支持分支协作和回滚 |


### 精通级毕业验收项目与交付标准（Kotlin Multiplatform + Compose Multiplatform 实战（28 课 + 2 附录 + 3 节老师傅压箱底））

- **综合实战任务**：交付一个含列表/详情/离线缓存/权限降级与错误重试的最小可用移动端功能模块。核心检验术语：`API`、`JVM`、`Wasm`、`UUID`。
- **安全与边界红线**：遵循各平台商店审核、隐私弹窗与敏感数据加密要求。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 在真机或模拟器验证前后台切换、旋转/弱网、权限被拒不崩溃 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 只在模拟器 Wi-Fi 下测一遍，真机弱网或拒绝权限就闪退 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
