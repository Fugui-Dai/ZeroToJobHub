# 移动端离线优先同步、厂商推送与唤端深链安全实战


- 以 Local-First 为起点，把本地库、事务 Outbox、幂等、游标、冲突、墓碑、安全存储和生物识别讲成可恢复的数据系统；再进入 APNs、FCM、国内厂商通道聚合、通知合规与后台调度，最后落到 Universal Links、App Links、URL Scheme 风险、口令归因和登录回跳安全。


<!-- WIDGET:mobile_push_sync_lab -->

## 阶段一｜零基础（第 1–2 课）

### 第 1 课 离线优先与普通离线缓存的区别 等 2 个连续主题
#### 1. 离线优先与普通离线缓存的区别

**一句话：离线优先与普通离线缓存的区别。**

##### 场景与目标
- 理解 Local-First 把本地数据视为首要工作副本：读操作立即可用，写操作先可靠落盘，再由同步层与云端收敛。 本课的目标不是罗列 API，而是能独立判断方案是否适配、识别关键依赖、构造可复现实验，并把结果沉淀为团队可复用的验收规则。 第一次接触这一主题时，不要急着背按钮或抄配置。
- 先把用户动作、系统边界、数据流向和失败后的可见结果连成一条主线，再用一个最小样例验证自己是否真正理解。 能用自己的话解释名词、指出输入与输出，并能复述一次失败的恢复路径，才算完成任务。

##### 原理与判断框架
普通离线缓存通常在网络成功后保存副本，断网只能读旧数据；离线优先允许用户在断网时创建、编辑、删除并恢复。它要处理事务、队列、冲突、幂等和身份切换，不能只靠内存里的待发送数组。

##### 操作路径
为“新建待办并勾选完成”画出本地事务、界面更新、Outbox 入队、联网发送、服务端确认和冲突合并的完整状态。

##### 红线与常见误区
只缓存列表却不保存本地写操作、网络恢复后才提示失败、退出重进丢失草稿，都不属于真正的离线优先。

##### 验收与迁移
飞行模式下核心读写能完成，杀进程后未同步操作仍在，恢复联网能安全收敛且用户能理解同步状态。

> 图解占位 `P-317`：本地库直显、断网写队列暂存、联网幂等上报与增量拉取冲突合并流程。目标文件 `assets/illustrations/mobile-offline-sync-push-deeplink/01-offline-outbox-delta-sync.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

#### 2. 单一事实源、实体与本地状态模型

##### 场景与目标
为本地数据库、界面和服务端设计同一套实体身份、版本、更新时间、删除墓碑和同步状态，避免多份副本互相矛盾。

##### 原理与判断框架
界面应订阅本地数据库这一事实源，网络响应进入数据库后再驱动界面。每条记录至少需要稳定业务 ID、服务端版本/修订号、updatedAt、deletedAt、syncState 与 lastError；时间戳不能代替版本，因为设备时钟会漂移。

##### 操作路径
设计一个订单或笔记表，列出本地字段、服务端字段、冲突元数据、索引和旧 schema 迁移方式，标出哪些字段可重算。

##### 红线与常见误区
同时把网络响应、内存列表和数据库当事实源，或用本地生成时间判断新旧，会导致界面回跳、删除复活和冲突错误。

##### 验收与迁移
界面只观察一个本地源，每项写入有稳定身份和同步元数据，重启后状态可恢复且删除不会静默丢失。

### 第 2 课 本地数据库选型与事务基础 等 3 个连续主题
#### 1. 本地数据库选型与事务基础

##### 场景与目标
比较 SQLite、Room、SQLDelight、Core Data 与平台文件方案，并掌握原子事务和持久化边界。

##### 原理与判断框架
结构化关系、查询与迁移通常优先本地数据库；简单偏好项可用轻量存储，但不能承载业务 Outbox。一个用户动作若同时改业务表和队列表，必须在同一事务提交，否则进程中断会产生“界面变了却没发”或“发了却没变”的分裂。

##### 操作路径
把“新增记录 + 写 Outbox + 更新同步计数”放进同一事务，再模拟提交前后杀进程，验证重启后的状态只有完整成功或完整未发生。

##### 红线与常见误区
为省事用多个独立文件保存业务与队列、在主线程批量写大事务、没有数据库版本迁移，会导致状态分裂、卡顿和升级崩溃。

##### 验收与迁移
业务修改与队列写入原子一致，数据库有 schema 版本与迁移测试，大查询和写入不会阻塞 UI 线程。

#### 2. 本地写入路径、乐观界面与恢复

##### 场景与目标
让用户操作立即反映到本地，同时保留服务器确认前的临时状态、错误和可回滚快照。

##### 原理与判断框架
乐观更新不是假成功，而是把本地意图先持久化，再异步收敛。界面应能显示待同步、同步中、失败和已确认；失败时可重试、编辑或撤销，但不得覆盖后续新编辑。并行修改需要按实体串行协调。

##### 操作路径
实现“点赞→取消→再点赞”快速操作，将每次意图持久化并排序，确认旧请求响应不能覆盖当前本地意图，最后以服务端版本重新校准。

##### 红线与常见误区
网络响应无条件替换本地新编辑、失败就删除用户输入、用单全局 loading 锁住所有页面，会造成丢稿和体验阻塞。

##### 验收与迁移
快速连续操作后最终状态符合最后用户意图和服务器规则，待同步状态可见，失败可恢复且重启不丢。

#### 3. 账号隔离、退出清理与本地迁移

##### 场景与目标
把本地数据、缓存、Outbox、文件和密钥按账号隔离，登出、切换账号与版本升级都能安全处理。

##### 原理与判断框架
缓存键和数据库命名必须包含稳定账号/租户标识，或使用独立加密数据库；登出要撤销令牌、停止同步、清理敏感缓存并保留必要审计。迁移要先备份关键草稿、原子升级 schema，并验证旧版本升级与失败回滚。

##### 操作路径
模拟账号 A 离线创建草稿→登出→账号 B 登录→再切回 A，验证 B 看不到 A 内容，A 的未同步数据按政策保留或明确清除。

##### 红线与常见误区
所有账号共享同一表且不筛 owner、登出只删 UI 不删密钥、迁移失败直接清库，会造成越权展示和数据永久丢失。

##### 验收与迁移
账号间查询严格隔离，登出后敏感数据与任务停止，迁移有真实旧库样例、原子性和失败恢复方案。

## 阶段二｜入门（第 3–4 课）

### 第 3 课 事务性 Outbox：把意图可靠写入队列 等 3 个连续主题
#### 1. 事务性 Outbox：把意图可靠写入队列

- **一句话：事务性 Outbox：把意图可靠写入队列。**

##### 场景与目标
- 设计可持久化、可恢复、可排序的 Outbox 表，记录操作类型、实体、负载、幂等键、重试元数据和状态。 进入工程实践后，重点从“知道是什么”转为“知道何时使用、怎样验证”。 先固定环境、版本、样本和观测值，再逐个改变变量；每项结论都要同时绑定操作步骤、原始证据、预期断言和清理结果，避免把偶发现象当成稳定结论。

##### 原理与判断框架
Outbox 的业务意义是“本地状态与待发送意图原子产生”。队列项不应只保存整份大对象或接口 URL，而应保存可重放的最小命令与版本；状态至少区分待发送、发送中、等待重试、已完成和死信，进程中断后“发送中”可被安全回收。

##### 操作路径
写出 Outbox 字段与状态机，模拟发送中杀进程、重复调度器、两项操作依赖同一实体时如何租约、排序与恢复。

##### 红线与常见误区
把队列放内存、每项无唯一 ID、并发 worker 抢同一条、完成后立即永久删除且无法审计，会丢操作或重复执行。

##### 验收与迁移
队列写入与业务状态同事务，崩溃可恢复，并发只会有一个有效租约，失败有次数、下次时间和最终状态。

#### 2. 幂等键、请求指纹与防重复副作用

##### 场景与目标
为每个不可重复的写操作生成稳定幂等键，确保超时、重试、崩溃恢复和并发 worker 都不会重复扣款或重复创建。

##### 原理与判断框架
幂等键必须在第一次创建意图时生成并持久化，不能每次重试重新生成；服务端在作用域内保存结果映射，遇到同键同请求返回原结果，同键不同请求拒绝。客户端还要区分可安全重试的读与写，以及可合并操作与必须独立保留的操作。

##### 操作路径
为创建订单、转账、点赞和更新标题分别选择幂等策略，写出客户端键生命周期、服务端保存期限、重复响应和冲突错误。

##### 红线与常见误区
用时间戳或随机数每次重试都换键、只靠按钮禁用防重复、幂等缓存过期后仍接收旧重试，会造成重复副作用。

##### 验收与迁移
同一意图无论重试多少次只有一次业务效果，服务端能区分同键同体与同键异体，客户端能安全解释重放结果。

#### 3. 指数退避、抖动、网络感知与并发控制

##### 场景与目标
让失败重试在正确条件下发生：可重试错误、有限次数、指数退避加随机抖动、网络/电量条件与单实体并发上限。

##### 原理与判断框架
所有客户端同时按固定间隔重试会形成惊群。指数退避限制压力，抖动打散时刻；4xx 业务拒绝通常不应原样重试，401 需要认证刷新，超时和服务不可用才考虑幂等重试。网络恢复事件只是触发器，不是服务可用的证明。

##### 操作路径
为 Outbox 调度器写出错误分类、最大次数、基础/上限时间、抖动、前后台限制和每实体串行规则，并模拟 200 台设备同时恢复网络。

##### 红线与常见误区
断网即无限循环、固定 1 秒重试、把权限拒绝和校验失败也重试、完全依赖系统在线状态，会耗尽电量并压垮网关。

##### 验收与迁移
重试只在安全错误上发生且有上限与退避，网络恢复带抖动扩，同一实体顺序正确，死信能被诊断和人工恢复。

### 第 4 课 同步游标、增量拉取与分页 等 3 个连续主题
#### 1. 同步游标、增量拉取与分页

##### 场景与目标
用服务端签发的不透明游标或稳定版本序列拉取增量，处理分页、乱序、重复、断层和长时间离线。

##### 原理与判断框架
用设备时间或自增 ID 猜增量容易漏数据；服务端应提供基于统一变更序列的游标，客户端保存 lastCursor，只有整页事务提交后才推进。若游标过期或变更日志被清理，必须触发受控全量重建，而不是悄悄跳过。

##### 操作路径
为订单列表设计首轮全量、后续增量、分页继续、重复事件、游标过期和删除事件，明确本地事务提交点与断点恢复。

##### 红线与常见误区
按本地时钟拉“大于上次时间”、每页更新游标但事务失败、服务端重排导致漏项、无限保留墓碑，会造成缺数据或存储膨胀。

##### 验收与迁移
任意中断重启都能从最后已提交游标继续，重复事件幂等，游标过期有修复路径，删除和墓碑清理有边界。

#### 2. 冲突检测：版本、字段与操作意图

##### 场景与目标
先检测冲突再选择策略：区分同字段修改、不同字段修改、删除对更新、重复创建和服务端规则变化。

##### 原理与判断框架
简单 updatedAt 比较在时钟漂移和同毫秒更新下不可靠，应使用服务端修订号、版本向量或实体 ETag。不同字段可安全合并，同字段需业务决定；删除对编辑可能恢复为墓碑/创建新版本，或按政策拒绝，不能一律让最后到达者获胜。

##### 操作路径
构造 A 离线改标题、B 改正文、B 删除、服务器改价格四个样例，记录基线版本、变更字段或操作差异，并选择冲突结果。

##### 红线与常见误区
只比较本地时间、整对象覆盖即使字段没冲突、删除后同一 ID 被复活、界面无提示丢失他人修改，都会造成静默数据损失。

##### 验收与迁移
冲突能定位到字段与基线，非重叠修改可合并，删除和权限规则有明确策略，重要冲突向用户或审计系统可见。

#### 3. 冲突合并：LWW、版本合并与服务端裁决

##### 场景与目标
根据数据语义选择 Last-Write-Wins、字段级合并、操作转换或服务端裁决，并定义可逆与审计。

##### 原理与判断框架
LWW 实现简单但依赖可靠排序并会覆盖并发修改，适合低价值偏好；版本合并保留非冲突字段；服务端裁决适合库存、价格、支付和权限等强规则。客户端必须拿到最终版本、冲突说明和重新提交要求，不能悄悄决定敏感数据。

##### 操作路径
为草稿正文、收藏、库存扣减、地址和审批状态分别选策略，写出服务端比较条件、客户端重放/重基线、用户提示和审计日志。

##### 红线与常见误区
所有表统一 LWW、由客户端裁决库存或价格、冲突时整条丢弃、重放后不更新本地基线，会导致超卖、信息丢失和无限冲突。

##### 验收与迁移
每个实体有明确冲突策略和理由，强约束只在可信服务端裁决，客户端能恢复到已确认基线并展示必要冲突。

## 阶段三｜进阶（第 5–6 课）

### 第 5 课 删除墓碑、保留期限与垃圾回收 等 3 个连续主题
#### 1. 删除墓碑、保留期限与垃圾回收

- **一句话：删除墓碑、保留期限与垃圾回收。**

##### 场景与目标
让离线删除在多端传播而不被旧写入复活，同时控制墓碑和历史数据的存储增长。
进阶学习需要同时考虑正确性、性能和可维护性。面对新方案，先写出约束与不变量，再讨论 API 和工具；如果方案不能说明失败边界、回滚方式、迁移代价和观测指标，就还停留在演示阶段。实现时应优先让问题可定位，而不是只让快乐路径跑通。

##### 原理与判断框架
物理删除后其他离线端不知道发生过删除，之后同步旧记录会把它复活。墓碑需要稳定 ID、删除版本和时间、来源和保留期限；只有确认所有活跃游标都越过该版本或达到业务保留政策后才能清理。隐私删除与同步墓碑不能混为永久明文。

##### 操作路径
设计删除→离线端旧编辑→增量拉取墓碑→本地隐藏→ tombstone 过期的流程，并列出隐私删除如何保留最小不可逆标记。

##### 红线与常见误区
删除立刻清掉所有痕迹、墓碑永不清理、按本地时间过早 GC、把用户隐私全文放进墓碑，会造成复活或合规风险。

##### 验收与迁移
离线端能可靠收敛删除，墓碑保留期限有依据，游标断层有全量修复，隐私删除与墓碑元数据最小化。

#### 2. 本地 schema 迁移与同步协议版本

##### 场景与目标
同时版本化本地数据库、Outbox 负载和同步协议，让新旧客户端并存、迁移中断和回滚都可控。

##### 原理与判断框架
服务端字段增加、枚举变化和协议升级要与尚未更新的客户端兼容。本地迁移应分步、事务化并备份关键草稿；Outbox 项目保留 payload 版本，处理器能升级旧格式。破坏性协议变更需要客户端能力协商、灰度与最低版本门槛。

##### 操作路径
设计从 v1 到 v2 增加必填字段的迁移：旧客户端读取、v1 队列项升级、v2 写入、降级打开和中断恢复分别验收。

##### 红线与常见误区
升级直接清库、服务端删除旧字段、客户端假设所有队列项同版本、没有最低版本拒绝，会让旧用户永久卡死或损坏数据。

##### 验收与迁移
真实旧库样本能升级并保留关键数据，旧协议被安全拒绝或适配，迁移失败可恢复且不会产生重复操作。

#### 3. Keychain 与 Android Keystore：敏感数据落盘

##### 场景与目标
用平台安全存储保护令牌、刷新凭证和小型密钥，理解硬件保护、可访问级别、备份与失效边界。

##### 原理与判断框架
普通偏好存储和明文数据库可被备份、调试或迁移读取。iOS Keychain 可按可访问级别和同步策略保护条目；Android Keystore 生成或保护密钥，但设备锁屏、刷机、备份与云同步行为需明确。安全存储适合小秘密，大业务数据应使用由密钥加密的本地库。

##### 操作路径
列出访问令牌、刷新令牌、数据库密钥、生物识别开关和离线草稿的分类，规定存储位置、访问条件、备份策略、轮换和注销删除。

##### 红线与常见误区
把 Token 写入 SharedPreferences/UserDefaults、导出可迁移的硬件密钥、在日志或崩溃附件带凭证、把所有内容塞进 Keychain，都会降低安全性或失控。

##### 验收与迁移
敏感密钥只进入平台安全区或受其保护的加密数据，访问级别和备份策略明确，注销/失效能安全清理并恢复。

### 第 6 课 生物识别绑定与降级策略 等 2 个连续主题
#### 1. 生物识别绑定与降级策略

##### 场景与目标
把生物识别作为本地解锁授权，而不是远程身份本身；处理新增指纹/面容、锁屏变化、取消和不可用。

##### 原理与判断框架
生物识别证明本机当前的人，不能单独替代服务端会话；敏感操作通常配合设备密钥、短时令牌和服务端再验证。系统在生物特征变更后可能使受保护密钥失效，应用应回退到密码/重新登录，不能无限弹窗或清空未同步数据。

##### 操作路径
实现“打开应用需生物识别解锁数据库密钥”流程，验证取消、失败次数、系统锁定、新增指纹、后台恢复和回退登录。

##### 红线与常见误区
把 Face ID/Touch ID 结果当服务端登录态、失败即删数据库、在不可用设备无路可走、截图或日志暴露提示，会造成锁死与安全误判。

##### 验收与迁移
生物识别失败可安全回退，密钥失效能重新认证且保护未同步数据，敏感操作有服务端校验和可审计记录。

#### 2. 注册令牌、设备身份与注销生命周期

##### 场景与目标
管理 APNs/FCM/厂商推送令牌的生成、上报、轮换、失效、登出解绑与重装，区分设备令牌和用户路由。

##### 原理与判断框架
推送令牌由系统签发并可能变化，服务端需要把设备安装标识、平台、令牌、应用版本、账号路由和同意状态分开存储。用户登出时解除当前账号路由；旧令牌收到其他账号通知应立即丢弃或刷新，避免跨账号泄露。

##### 操作路径
画出安装→系统令牌→认证上报→用户登录绑定→令牌轮换→登出解绑→卸载失效的生命周期，定义服务端唯一键和旧令牌处理。

##### 红线与常见误区
把推送令牌当用户 ID、登录后不更新归属、登出只清本地不通知服务端、同设备多账号共用 token 路由，会把通知发给错误用户。

##### 验收与迁移
令牌与账号路由分离，轮换/注销能更新和清理服务端映射，跨账号通知不会展示，失效响应会触发重新注册。

## 阶段四｜深入（第 7–8 课）

### 第 7 课 APNs HTTP/2：令牌认证、Topic 与发送结果 等 3 个连续主题
#### 1. APNs HTTP/2：令牌认证、Topic 与发送结果

- **一句话：APNs HTTP/2：令牌认证、Topic 与发送结果。**

##### 场景与目标
- 理解 iOS 远程通知从应用授权、设备注册到服务端经 APNs 发送，以及令牌 key、Topic、环境、过期和响应处理。 深入阶段必须把系统放回真实约束中：线程与调度、内存与缓存、进程生命周期、网络波动、后台策略、签名和发布渠道都会改变结果。
- 分析时区分事实、推断和假设，先缩小影响面，再做最小实验；不要只凭某张截图、单次耗时或一段孤立日志下结论。

##### 原理与判断框架
APNs 使用基于私钥的提供者令牌或证书向特定环境发送；设备 token、bundle/topic、apns-topic、payload 和优先级共同决定路由。服务端需复用 HTTP/2 连接、处理 410 失效 token、限流与重试，不能在本地判定通知一定展示。

##### 操作路径
为一条业务通知写出 APNs 请求的关键字段、payload 最小内容、环境、优先级、过期、响应码处理和送达诊断指标。

##### 红线与常见误区
开发/生产环境混用、私钥泄露、payload 超限或塞用户敏感内容、忽略 410 和限流、把 HTTP 200 当用户已看到，都会误判。

##### 验收与迁移
请求字段、凭证保管和错误处理可审计，失效 token 自动停用，通知内容与锁屏隐私策略一致。

#### 2. FCM 与 Android 系统通知通道

##### 场景与目标
理解 FCM 注册、消息类型、通知通道、优先级、折叠键、ttl 与数据消息限制，并尊重 Android 后台策略。

##### 原理与判断框架
FCM 接受消息并代发只代表平台层接受，不等于用户看到。Android 通知通道的重要性、用户关闭状态、免打扰和系统省电决定展示；数据消息在高优先级配额和后台限制下不保证及时。需要通知内容时优先使用系统可展示形态，并让数据通过同步拉取收敛。

##### 操作路径
为即时订单状态和营销活动分别选择消息类型、通道重要性、collapseKey、TTL、优先级与免打扰策略，记录送达和点击字段。

##### 红线与常见误区
滥用高优先级唤醒、把数据消息当可靠队列、营销与交易共用通道被用户一并关闭、payload 无去重，会耗电且触达效果差。

##### 验收与迁移
交易与营销通道分离，用户可独立控制，高频消息可折叠，数据最终靠同步，诊断能区分 FCM 接受、系统抑制、用户关闭与点击。

#### 3. 华为、小米、OPPO、vivo、荣耀等厂商通道聚合

##### 场景与目标
理解国内 Android 无统一 GMS 生态下的多厂商通道差异，用统一推送网关管理能力、凭证、分类和回执。

##### 原理与判断框架
各厂商在消息分类、额度、通知样式、点击路由、回执码、令牌与审核规则上不同。应用不应为厂商逻辑散落业务代码；网关应抽象设备路由、平台适配器、模板、限额、回执归一和降级策略，同时保留每个通道原始回执用于诊断。

##### 操作路径
画出来自业务事件→推送网关→FCM/APNs/各厂商适配器→设备→回执的架构，定义统一成功状态、限流、审批和凭证轮换。

##### 红线与常见误区
硬编码厂商密钥、把所有消息标为高优先级、忽略各平台分类规则、一个厂商失败就全部重发，会造成封禁、重复触达和无法排障。

##### 验收与迁移
业务只提交语义事件和受众，网关按设备平台路由；限额/分类/回执归一可观测，单通道失败不造成重复副作用。

> 图解占位 `P-318`：业务后端推送网关统一分发至 APNs、FCM 与国产厂商系统通道架构。目标文件 `assets/illustrations/mobile-offline-sync-push-deeplink/02-push-apns-fcm-vendor-hub.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

### 第 8 课 通知内容、权限、免打扰与退订合规 等 3 个连续主题
#### 1. 通知内容、权限、免打扰与退订合规

##### 场景与目标
在恰当业务时机请求通知权限，区分交易与营销，支持通道级控制和全局退订，并遵守锁屏隐私与免打扰。

##### 原理与判断框架
通知权限应解释用户价值后请求，拒绝后提供设置入口而非反复弹系统框。营销同意、交易必要通知和系统通道要分开存储；退订要在服务端生效并可审计。锁屏内容默认最小化，敏感内容通过认证后应用内查看。

##### 操作路径
写出首次询问时机、拒绝恢复、交易/营销说明、免打扰时段、锁屏隐藏、退订入口和服务端生效时限，逐项验证。

##### 红线与常见误区
启动即索权、用通知骚扰逼用户授权、退订只隐藏本地、把营销伪装成必要交易、在锁屏显示验证码/余额/聊天，会引发投诉和下架。

##### 验收与迁移
授权前无采集或发送，拒绝仍可用核心业务，退订/免打扰/锁屏策略真实生效且可追踪，内容和受众同意一致。

#### 2. 推送网关与送达率排查向导

##### 场景与目标
把推送链路拆成事件生成、受众过滤、同意检查、平台受理、厂商限流、系统展示、点击和业务处理，逐层定位缺口。

##### 原理与判断框架
推送丢失常见原因包括无有效 token、应用版本/环境错误、权限关闭、通道被禁、厂商分类或额度限制、折叠覆盖、ttl 过期、免打扰与网络延迟。网关应记录关联 ID、聚合计数与脱敏回执，但不能把回执等同于阅读。

##### 操作路径
为“推送未收到”编写排查树：先确认业务事件与目标设备，再查 token 注册、同意、平台受理、厂商回执、系统通道设置和点击日志。

##### 红线与常见误区
看到平台 200 就关闭工单、回执无限保存包含敏感设备号、重发前不检查受众和幂等、把用户关闭权限误判系统故障，会浪费排查与骚扰用户。

##### 验收与迁移
每条通知可从业务事件追踪到平台受理与可获得的回执，排查结论区分权限、通道、系统抑制、延迟和用户未打开。

#### 3. 后台刷新、任务调度与离线收敛

##### 场景与目标
用系统允许的后台刷新、任务调度和推送触发争分夺秒地处理同步，同时保证短时、可取消、可恢复和电量友好。

##### 原理与判断框架
后台执行窗口由系统决定且可能不运行，任务必须幂等、从持久游标和 Outbox 恢复，不依赖连续保活。收到后台机会时先做高价值、小体积同步，设置预算和取消；不可完成的任务留待下次，并在回到前台时立即补齐。

##### 操作路径
把 Outbox 发送和增量拉取设计成可分段任务，记录入口、预算、网络、原子提交和退出点，在系统主动终止时验证恢复。

##### 红线与常见误区
后台启动常驻服务、超时仍强跑、未处理过期令牌、以保活绕过系统策略，会耗电、被系统终止或审核拒绝。

##### 验收与迁移
后台任务短小、幂等、可取消，终止后不损坏游标与队列，前台恢复能继续收敛，系统限制下核心体验仍可理解。

## 阶段五｜精通（第 9–11 课）

### 第 9 课 URL Scheme 劫持风险与安全边界 等 2 个连续主题
#### 1. URL Scheme 劫持风险与安全边界

- **一句话：URL Scheme 劫持风险与安全边界。**

##### 场景与目标
- 认识自定义 scheme 可被其他应用注册、参数不可信和冷启动上下文缺失，明确它只适合受控辅助入口。 精通不是掌握更多术语，而是能在冲突目标之间做可解释的取舍。 要能定义质量标准、拆分责任边界、设计观测与止损机制，并把方案交给别人复现。 最终产物应包含决策记录、自动化门禁、发布策略和复盘证据，而不是只留下个人经验。

##### 原理与判断框架
URL Scheme 不证明域名所有权，同一 scheme 可能被抢占或由用户选择；链接参数也可能被伪造。它不应承载敏感登录令牌、支付跳转或高价值操作。若必须保留，只能解析白名单路径和参数，跳转前重新鉴权，不信任来源并避免开放重定向。

##### 操作路径
审查一条 `myapp://reset?token=...` 链接：列出劫持、日志泄漏、重复使用、未登录和失效处理，改写为网页安全入口或带服务端一次性校验的流程。

##### 红线与常见误区
用 URL Scheme 传长效 token、根据 `returnUrl` 任意跳转、未校验参数和来源、在登录前执行敏感动作，会造成账号接管和钓鱼。

##### 验收与迁移
敏感流程不依赖 scheme 作为信任证明，路径/参数白名单明确，所有动作服务端鉴权且链接不具备长效秘密。

#### 2. iOS Universal Links 与 associated domains

##### 场景与目标
掌握 HTTPS 域名、associated domains 权限、apple-app-site-association 文件、路径规则、CDN/MIME 与系统缓存。

##### 原理与判断框架
Universal Links 用域名所有权和系统验证把网页链接安全交给 App。验证文件必须从目标 HTTPS 域名的约定路径无重定向可取、证书有效、内容类型正确，并包含 Team ID/Bundle ID 与路径组件；系统缓存和用户选择会影响是否打开 App，因此网页必须保留可用回退。

##### 操作路径
列出域名、AASA 路径、签名、服务器响应头、App entitlement、路径包含排除、测试安装和网页回退检查，并用未安装场景验证。

##### 红线与常见误区
只声明 entitlement 不上线文件、测试域名和链接域名不同、路径 `*` 过度匹配、依赖直接跳转而网页无法打开，会让链接失效或被系统拒绝。

##### 验收与迁移
系统验证文件可从真实环境直接获取且内容正确，已安装直达、未安装落网页、冷启动和登录恢复均可用。

> 图解占位 `P-319`：网页链接经系统域名 JSON 校验文件安全直跳 App 内页并防止劫持。目标文件 `assets/illustrations/mobile-offline-sync-push-deeplink/03-universal-applinks-verify.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

### 第 10 课 Android App Links、assetlinks 与 autoVerify 等 3 个连续主题
#### 1. Android App Links、assetlinks 与 autoVerify

- **一句话：Android App Links、assetlinks 与。**

##### 场景与目标
用 HTTPS intent filter 与 assetlinks.json 绑定包名和签名证书指纹，理解验证状态、路径与多环境差异。

##### 原理与判断框架
- Android App Links 需要 intent-filter 声明 `autoVerify`、目标 HTTPS 域名和 `assetlinks.json`，其中包名与签名证书 SHA-256 必须匹配安装包。
- 调试/发布签名、多个环境、路径正则与子域会影响验证；`adb` 可查看域名验证状态，但用户和系统仍可能把链接交给浏览器。

##### 操作路径
核对域名文件 HTTP 可达、JSON 内容类型、package_name、证书指纹、manifest 路径和是否含歧义过滤；测试已装/未装、多浏览器与冷启动。

##### 红线与常见误区
使用调试证书指纹上线、通配所有路径、保留其他 App 可处理的 scheme、域名文件跳转或鉴权失败不落网页，会导致劫持/误路由。

##### 验收与迁移
系统能验证目标域名，链接路径与 App 页面白名单一致，未安装/验证失败有网页回退，所有内页重新做鉴权。

#### 2. 深链路由、鉴权与冷启动恢复

##### 场景与目标
把外部链接解析成受信任的内部路由，处理未登录、账号不匹配、资源删除、冷启动、后台恢复和返回栈。

##### 原理与判断框架
系统唤端只提供入口，不代表用户已登录或有权访问资源。解析层应验证域名、路径模板和参数，保存待处理意图；登录完成且账号确认后再进入，映射到现有导航树并在失败时恢复首页/网页，避免制造重复页面栈。

##### 操作路径
为商品详情、邀请、订单和重置密码四条链接画出冷/热启动流程，标出参数校验、登录拦截、账号切换、404 与返回行为。

##### 红线与常见误区
直接传入任意页面名或 URL、未登录时丢弃意图、登录后无条件打开他人资源、重复点链接堆叠页面，会造成越权、白屏和导航混乱。

##### 验收与迁移
链接先验证后路由，登录后能继续原意图，无权限/不存在有明确结果，返回栈与普通应用内导航一致。

#### 3. 剪贴板口令归因、隐私提示与防滥用

##### 场景与目标
谨慎处理分享口令、邀请码和剪贴板读取，做到用户触发、最小读取、明确提示、一次消费和服务端校验。

##### 原理与判断框架
剪贴板可能包含密码、验证码和个人内容，后台静默读取会触发系统隐私提示、商店审查和信任问题。归因口令应短时有效、签名或服务端可验证、绑定业务用途并可撤销；用户主动粘贴时只读取必要文本并在本地解析，不上传其他内容。

##### 操作路径
为邀请口令设计 UI 入口、读取时机、格式前缀、长度限制、一次性/时效、归属冲突和失败提示，确认读取动作由用户明确触发。

##### 红线与常见误区
启动即读剪贴板、上传完整剪贴板、把口令当身份令牌、邀请关系只由客户端决定、无限有效期，会侵犯隐私和激励滥用。

##### 验收与迁移
读取由用户主动触发且仅处理匹配格式，归因由服务端校验和去重，系统提示与隐私说明一致，无匹配文本不留存。

### 第 11 课 ：登录回跳、开放重定向与令牌保护 `【进阶精通】`

- **一句话：登录回跳、开放重定向与令牌保护。**

#### 场景与目标
设计 OAuth/OIDC 或自有登录的深链回跳，使用 PKCE/一次性 code、校验 redirect URI 与 state，避免把 token 暴露给劫持目标。

#### 原理与判断框架
登录回跳是高风险入口，必须把目标 URI 约束到应用自有、已注册的 HTTPS 或验证链接，服务端短时一次性授权码换 token；state/nonce 绑定会话，PKCE（防授权码拦截校验机制） 防拦截。App 收到后只在安全存储保存令牌并按账号隔离，不使用开放 `returnUrl` 任意跳转。

#### 操作路径
为登录流程列出开始 URL、state、PKCE verifier、服务端回调、App 回跳、code 交换、账号绑定和失败重试，标记哪些值绝不进入日志。

#### 红线与常见误区
把 access token 直接放在深链、允许任意 redirect、复用一次性 code、state 不校验、成功回跳没验证账号，会造成令牌泄露和登录 CSRF（跨站请求伪造）。

#### 验收与迁移
授权码短时一次性并绑定客户端，回跳 URI 白名单严格，令牌只进安全存储和认证头，失败可回到可恢复登录页。
#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：用本地 SQLite Outbox 把离线订单恰好同步一次，再校验带签名、过期时间与防重放 nonce 的唤端深链。

**Lv1｜零基础最小版（Node 24 LTS / TypeScript 原生类型擦除；本机可实跑）**

1. **建目录与最低版本**：准备 Node 24 LTS（内置 `node:sqlite`，支持直接运行 `.ts`）。执行：
   - Windows PowerShell：`New-Item -ItemType Directory -Force mobile-sync; Set-Location mobile-sync`
   - macOS/Linux：`mkdir -p mobile-sync && cd mobile-sync`
2. **写入完整代码**：保存为 `sync.mts`，以下 62 行模拟“服务端已收单、客户端未 ack 就崩溃”的断点续传：

```typescript
import { DatabaseSync } from 'node:sqlite';
import { randomUUID } from 'node:crypto';
import { rmSync } from 'node:fs';
import assert from 'node:assert/strict';

type Order = { orderId: string; amount: number };
rmSync('outbox.db', { force: true });

function openLocalDb(): DatabaseSync {
  const db = new DatabaseSync('outbox.db');
  db.exec(`CREATE TABLE IF NOT EXISTS outbox (
    id TEXT PRIMARY KEY,
    order_id TEXT UNIQUE NOT NULL,
    payload TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending'
  )`);
  return db;
}

function enqueue(db: DatabaseSync, order: Order): void {
  // order_id 唯一约束让重复点击只落一条本地意图。
  db.prepare('INSERT OR IGNORE INTO outbox VALUES (?, ?, ?, ?)')
    .run(randomUUID(), order.orderId, JSON.stringify(order), 'pending');
}

const serverDb = new DatabaseSync(':memory:');
serverDb.exec('CREATE TABLE orders (order_id TEXT PRIMARY KEY, payload TEXT)');
let duplicateRequests = 0;

function serverReceive(orderId: string, payload: string): void {
  JSON.parse(payload);
  const result = serverDb.prepare('INSERT OR IGNORE INTO orders VALUES (?, ?)')
    .run(orderId, payload);
  if (Number(result.changes) === 0) duplicateRequests++;
}

let db = openLocalDb();
enqueue(db, { orderId: 'o-1', amount: 1990 });
enqueue(db, { orderId: 'o-1', amount: 1990 });
const first = db.prepare("SELECT id, order_id, payload FROM outbox WHERE status='pending'").get() as
  { id: string; order_id: string; payload: string };
serverReceive(first.order_id, first.payload);
db.close();

// 模拟进程重启：上一进程在服务端成功后、写 ack 前死亡。
db = openLocalDb();
for (let round = 0; round < 2; round++) {
  const row = db.prepare("SELECT id, order_id, payload FROM outbox WHERE status='pending'")
    .get() as { id: string; order_id: string; payload: string } | undefined;
  if (!row) break;
  serverReceive(row.order_id, row.payload);
  db.prepare("UPDATE outbox SET status='acked' WHERE id=?").run(row.id);
}
const local = Number(db.prepare('SELECT COUNT(*) AS n FROM outbox').get()!.n);
const acked = Number(db.prepare("SELECT COUNT(*) AS n FROM outbox WHERE status='acked'").get()!.n);
const pending = Number(db.prepare("SELECT COUNT(*) AS n FROM outbox WHERE status='pending'").get()!.n);
const serverRows = Number(serverDb.prepare('SELECT COUNT(*) AS n FROM orders').get()!.n);
console.log(`local=${local} serverRows=${serverRows} acked=${acked} rejectedDup=${duplicateRequests} pending=${pending}`);
assert.deepEqual({ local, serverRows, acked, pending }, { local: 1, serverRows: 1, acked: 1, pending: 0 });
db.close();
serverDb.close();
rmSync('outbox.db', { force: true });
```

3. **运行命令与预期输出**：在同一目录执行 `node sync.mts`。预期输出：
`local=1 serverRows=1 acked=1 rejectedDup=1 pending=0`
4. **真实报错与修法**：若在 Node 20 报 `Error [ERR_UNKNOWN_FILE_EXTENSION]: Unknown file extension ".mts"`，原因是旧运行时不能直接载入 TypeScript；修法是一行升级到 Node 24 LTS 后重跑 `node sync.mts`。

**Lv2｜进阶升级（签名深链 + 过期/nonce 防重放 + 标准目录）**

目录树（≤72 列）：
```text
mobile-sync/
├── src/outbox/{db,worker,retry}.ts
├── src/deeplink/{sign,verify,nonce}.ts
├── src/push/{router,permission}.ts
├── src/app/bootstrap.ts
├── migrations/001_outbox.sql
├── server/healthz.ts
└── evidence/sync-metrics.json
```

新增 `deeplink.mts`，用环境变量密钥验签，并把已用 nonce 原子写入本地 SQLite，重启后仍能拦截重放：
```typescript
import { createHmac, timingSafeEqual, randomUUID } from 'node:crypto';
import { DatabaseSync } from 'node:sqlite';

type Payload = { orderId: string; exp: number; nonce: string };
const secret = process.env.DEEPLINK_SECRET;
if (!secret || Buffer.byteLength(secret, 'utf8') < 32) throw new Error('DEEPLINK_SECRET must be at least 32 bytes');
const key: string = secret;
const nonceDb = new DatabaseSync('nonce.db');
nonceDb.exec('CREATE TABLE IF NOT EXISTS nonces (nonce TEXT PRIMARY KEY, exp INTEGER NOT NULL)');
nonceDb.prepare('DELETE FROM nonces WHERE exp <= ?').run(Date.now());

function sign(payload: Payload): string {
  const body = Buffer.from(JSON.stringify(payload), 'utf8').toString('base64url');
  const mac = createHmac('sha256', key).update(body).digest('base64url');
  return `${body}.${mac}`;
}

function verify(token: string, now = Date.now()): Payload {
  const parts = token.split('.');
  const body = parts[0];
  const sig = parts[1];
  if (!body || !sig || parts.length !== 2) throw new Error('E_FORMAT');
  const expected = createHmac('sha256', key).update(body).digest();
  const actual = Buffer.from(sig, 'base64url');
  // 必须使用常量时间比较，避免按响应耗时逐字节猜出合法 MAC。
  if (actual.length !== expected.length || !timingSafeEqual(actual, expected)) throw new Error('E_SIGNATURE');
  const payload = JSON.parse(Buffer.from(body, 'base64url').toString('utf8')) as Payload;
  if (!Number.isFinite(payload.exp) || payload.exp <= now) throw new Error('E_EXPIRED');
  if (!payload.nonce) throw new Error('E_REPLAY');
  // 主键唯一约束负责原子消费；进程重启或同机多进程共享同一库时也不会重复接受。
  const saved = nonceDb.prepare('INSERT OR IGNORE INTO nonces(nonce, exp) VALUES (?, ?)').run(payload.nonce, payload.exp);
  if (Number(saved.changes) !== 1) throw new Error('E_REPLAY');
  return payload;
}

function rejected(run: () => unknown): boolean {
  try { run(); return false; } catch { return true; }
}

const token = sign({ orderId: 'order-1', exp: Date.now() + 60_000, nonce: randomUUID() });
const ok = verify(token);
const tampered = token.split('.')[0] + '.AAAA';
const expired = sign({ orderId: 'order-3', exp: Date.now() - 1, nonce: randomUUID() });
console.log(`verified=${ok.orderId} tampered=${rejected(() => verify(tampered))} replay=${rejected(() => verify(token))} expired=${rejected(() => verify(expired))}`);
nonceDb.close();
```

3. **运行与预期输出**：用 Node 生成一次性本地密钥并运行：
`$env:DEEPLINK_SECRET = node -e "console.log(require('node:crypto').randomBytes(32).toString('hex'))"`
`node deeplink.mts`
预期输出：`verified=order-1 tampered=true replay=true expired=true`。

**Lv3｜准上线加固**
- **密钥与配置**：`DEEPLINK_SECRET` 只从环境变量注入，仓库提供 `.env.example` 与 `.gitignore`，密钥长度不足 32 字节直接拒绝启动，日志永不打印原文。
- **日志、追踪与健康**：同步队列输出结构化 `traceId/orderId/attempt/latencyMs`，手机号与地址脱敏；中继服务暴露 `/healthz` 检查队列积压和数据库延迟。
- **稳定性**：指数退避加抖动的重试、Outbox 唯一约束、服务端幂等键、事务 ack 后再删行；请求设 3 秒超时并支持 `SIGTERM` 停止拉取后优雅停机。
- **权限与安全**：通知权限按需申请且拒绝不阻塞收单；深链校验 HMAC、过期与 nonce，横向扩展时把本地 nonce 表换成 Redis 等共享原子存储并设 TTL；所有接口走 HTTPS/TLS，推送负载不含余额与证件号。
- **CI 与回滚**：CI 跑 TypeScript 类型检查、迁移干跑和签名用例；数据库迁移只做向后兼容增列，发布保留上一版并演练回滚 Outbox schema。
- **可测验收**：离线 100 次写回后每单恰好 1 次、杀进程续传不丢；篡改签名、过期、重放链接 100% 拒绝。
- **简历句**：实现 Offline-First 同步，100 次离线操作零重复，断点续传成功率 100%，非法深链拦截 100%。

### 附录 A：APNs、FCM、国内厂商推送与深链机制对照表

平台“接受发送”与用户“实际看到”之间还有权限、通道、限额、系统调度和内容策略多层边界。

| 通道/机制 | 平台与流程 | 关键注册/验证 | 服务端要点 | 常见失败与边界 |
| :--- | :--- | :--- | :--- | :--- |
| APNs | iOS 经 Apple 推送；提供者令牌/证书 | 设备 token、Bundle/Topic、开发/生产环境 | HTTP/2、私钥保护、410、限流、最小 payload | 环境错、token 失效、权限/专注模式、平台受理不等于展示 |
| FCM | Android/跨平台 FCM | 注册 token、项目配置、通知/数据消息 | 通道、优先级、ttl、collapse、回执与配额 | 厂商后台限制、通道被关、数据消息不保证及时 |
| 华为/荣耀 | 系统推送通道 | 应用凭证、设备 token、消息分类 | 分类、额度、模板、点击与回执归一 | 分类错误、额度限制、审核规则差异 |
| 小米/OPPO/vivo | 各自系统通道 | SDK/服务端凭证、设备 token | 通道适配器、限流、回执码融合 | 用户关闭通知、后台策略、频控与样式差异 |
| 统一推送网关 | 业务事件到多通道 | 安装 ID、账号路由、同意与能力 | 受众过滤、幂等、降级、脱敏回执 | 重复发送、跨通道重试、日志泄露 |
| 深链 | Universal Links / App Links / Scheme | 域名文件、证书/包指纹、路径、HTTPS | 页面回退、一次性口令、服务端鉴权 | 劫持、越权直达、路径过宽、冷启动丢失意图 |

官方资料入口：

- [Android 离线优先应用指南](https://developer.android.com/topic/architecture/data-layer/offline-first)
- [Android App Links 验证](https://developer.android.com/training/app-links/verify-android-applinks)
- [Android Keystore 官方文档](https://developer.android.com/privacy-and-security/keystore)
- [Apple Associated Domains 文档](https://developer.apple.com/documentation/xcode/supporting-associated-domains)
- [Apple 通知官方文档](https://developer.apple.com/documentation/usernotifications)
- [Firebase Cloud Messaging 文档](https://firebase.google.com/docs/cloud-messaging)

### 附录 B：14 道折叠自测

<details>
<summary>1. Local-First 与普通离线缓存最核心的差别是什么？</summary>
Local-First 允许离线写入并先落本地事务，再由持久 Outbox 与服务端收敛；普通缓存通常只保留可读副本，离线写和冲突恢复能力有限。

</details>

<details>
<summary>2. 为什么业务表与 Outbox 要放在同一本地事务？</summary>
否则进程中断可能出现界面状态已变但队列没写入，或队列发送了但本地记录没变；同事务保证意图与状态原子产生。

</details>

<details>
<summary>3. 幂等键为什么不能每次重试重新生成？</summary>
每个新键都会被服务端视为新请求，超时后的重试就可能创建重复订单或扣款；键必须随首次意图持久化并可跨进程恢复。

</details>

<details>
<summary>4. 哪些错误适合自动重试？</summary>
网络断开、超时、服务暂不可用和可恢复限流可在幂等前提下退避重试；校验失败、权限拒绝和大多数业务 4xx 不应原样重试。

</details>

<details>
<summary>5. 增量同步为什么不能按设备时间拉取？</summary>
设备时钟漂移、乱序和同秒写入会漏事件；应由服务端提供统一变更序列的游标，并以服务端版本比较冲突。

</details>

<details>
<summary>6. LWW 冲突策略最适合什么场景？</summary>
低价值、可覆盖的个人偏好或非关键字段；它实现简单但会丢弃并发修改，不适合库存、价格、支付和权限等强约束数据。

</details>

<details>
<summary>7. 删除墓碑为什么不能立刻物理清理？</summary>
离线客户端可能尚未知道删除，之后同步旧写入会复活记录；需保留到相关游标越过删除版本并满足保留政策。

</details>

<details>
<summary>8. Token 为什么不能放普通 SharedPreferences 或 UserDefaults？</summary>
普通偏好存储更容易进入备份、调试或明文迁移；应使用 Keychain、Android Keystore 或由其密钥加密的受限存储，并设置正确访问级别。

</details>

<details>
<summary>9. 生物识别能替代服务端登录态吗？</summary>
不能。它只证明本机当前用户的授权行为，敏感操作仍需设备密钥、短时会话或服务端再验证，并处理生物特征变化造成的密钥失效。

</details>

<details>
<summary>10. APNs 返回成功是否代表用户看到通知？</summary>
不代表。它通常只表示平台受理或推进，权限、专注模式、网络、系统展示策略和用户设置都影响最终展示。

</details>

<details>
<summary>11. Android 为什么要把交易通知与营销通知分通道？</summary>
用户可分别控制重要性和免打扰；混在一起会导致用户关闭营销时连订单通知也收不到，也增加骚扰和审核风险。

</details>

<details>
<summary>12. 国内厂商推送为什么要统一网关？</summary>
各厂商凭证、分类、额度、回执和模板不同；网关统一设备路由、限流与回执，可避免业务代码散落适配器并减少重复重试。

</details>

<details>
<summary>13. Universal Links 或 App Links 配置后为什么仍可能打开浏览器？</summary>
系统验证文件/签名/包名/路径必须匹配，用户选择、缓存、未安装或验证失败也会影响；网页必须始终有可用的回退体验。

</details>

<details>
<summary>14. 剪贴板口令归因为什么必须由用户主动触发？</summary>
剪贴板可能含密码和验证码，后台静默读取会暴露隐私并触发系统提示；用户主动粘贴后也只能解析匹配业务格式并在服务端验证时效、去重和归属。

</details>

#### R3 定向补强 · mobile-offline-sync-push-deeplink

##### 官方工具清单
- **Android Room 官方文档**：定义本地表、迁移与可观察查询；不要用内存 List 冒充重启后仍存在的待办。
- **WorkManager 官方文档**：约束联网、重试与唯一任务；指纹或服务端幂等键负责最终去重。
- **FCM 官方消息文档**：通知用于提醒，数据消息要说明优先级；推送丢失后由打开页面时的增量同步补齐。
- **Android App Links / iOS Universal Links 官方指南**：集中验证域名、路径和参数白名单，不解析任意 URL 自动跳转。
- **网络检查与数据库 Inspector**：核对真实请求、唯一约束与同步游标，不以“发出请求”当“已经确认”。

平台行为以官方最新文档为准。

##### 结构图解：同步状态与失败出口
```text
┌──────────────────────────┐
│ 本地修改：记录+操作 ID   │
│          │               │
│          ▼               │
│ 待上传：受网络约束重试   │
│          │               │
│          ▼               │
│ 服务端：事务+幂等接收    │
│          │               │
│          ▼               │
│ 回执：更新版本并清待办   │
└──────────────────────────┘
```
若收到 409，先拉取冲突版本并保留用户可见差异；收到 401 停止循环等待重新认证。深链只允许已校验域名与已知路由，进入前检查会话和资源权限。

##### 最小实践闭环：草稿笔记同步
实现新建、修改、删除三种离线操作，断网各做一次，杀掉进程再联网。服务端以 `操作 ID` 唯一约束在事务中去重，再返回新版本；客户端只在回执提交后清待办。完成证据包括同步前数据库行、重放同一操作的响应、后台被系统停止后的恢复、两份设备修改同一笔记的冲突处理，以及一条恶意深链被拒绝的记录。

## 附录

### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`HTTPS`** | HTTP Secure | 加了 TLS 锁的加密网页协议，防窃听防篡改 |
| **`PKCE`** | Proof Key for Code Exchange | 给手机端/前端 OAuth（第三方授权登录框架） 登录加的一次一密防拦截保护 |
| **`URI`** | Uniform Resource Identifier | 统一资源标识符（URL 是最常见的一种） |
| **`HTTP/2`** | HTTP version 2 | 支持多路复用的升级版网页协议，同连接可并行传多个资源 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`HTTP`** | HyperText Transfer Protocol | 网页明文传输协议，浏览器和服务器沟通的基础规则 |
| **`TTL`** | Time To Live | 生存时间：网络包最多跳多少次，或缓存多久自动过期 |
| **`SHA-256`** | Secure Hash Algorithm 256-bit | 安全哈希指纹算法，核对安装包是否被篡改 |
| **`SDK`** | Software Development Kit | 软件开发工具包：打包好可直接调用的代码库与文档 |
| **`OIDC`** | OpenID Connect | 在 OAuth 2.0 之上提供身份认证的现代登录协议 |
| **`OAuth`** | Open Authorization | 第三方授权协议（如微信/GitHub 登录而不交出密码） |
| **`GC`** | Garbage Collection | 垃圾回收：自动清理无用内存，太频繁会卡顿 |
| **`CSRF`** | Cross-Site Request Forgery | 跨站请求伪造：坏网站借已登录浏览器偷发请求 |
