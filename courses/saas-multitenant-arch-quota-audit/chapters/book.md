# SaaS 多租户架构、配额计费与审计合规：数据隔离、B2B SSO/SCIM 与全链路越权防护


本课从租户、用户和成员关系建模起步，比较独立库、独立 Schema 与共享表 RLS，并把隔离推进到缓存、对象存储、MQ、搜索、向量库和噪声邻居。随后实现租户级 RBAC/ABAC/ReBAC、SAML/OIDC/SCIM、白标域名、套餐权益、软硬配额、按量计量、审计导出、注销与区域驻留。

> 图解占位标记：P-228 `01-multitenant-isolation-models.webp`：独立库、独立 Schema 与共享表行级隔离对比

> 图解占位标记：P-229 `02-tenant-quota-audit-pipeline.webp`：租户上下文到隔离存储、用量计量与审计归档管线

<!-- WIDGET:tenant_isolation_lab -->

## 阶段一：零基础建立租户上下文与三种隔离模型（第 1–5 课）

多租户的本质不是每张表多一列，而是让请求从入口到数据库、缓存和后台任务都带着不可伪造的租户边界。

### 第 1 课 `【零基础必修】` 租户、用户与工作区：先把 SaaS 数据归属模型说清楚

一个自然人可能属于多个企业，每个企业又拥有成员、角色和资源，因此 tenant、user、membership 与 resource 不能混在同一张 user 表。租户通常是数据隔离边界，用户是身份主体，成员关系决定他在租户里的角色。

#### 把机制讲透

1. 把身份全局化、成员关系租户化：一个 user 可加入多个 tenant，同一 email 在不同组织可有不同角色与状态。

2. 资源表必须能明确归属 tenant_id；跨租户共享模板或个人资源单独建模，禁止用可空值含糊表示。

3. 套餐、计费账户、组织和数据区域可能不是同一个边界，进入系统前写成映射关系并决定主边界。

4. 邀请、转移所有权、成员离职和账号注销都会改变成员关系，不能简单删除 user 导致审计链断裂。

#### 工程推演：把它放进真实系统

咨询公司 Alice 先后加入客户 A 与 B 两个工作区。她的 user_id 相同，但在 A 只读、在 B 可管理账单；页面选择工作区后后端签发带 tenant_id 的短期上下文。订单、文件和审计都写各自 tenant_id，离开 B 后只撤掉 membership，不删除她创建的审计记录。

#### 红线与反例

把 email 当租户唯一用户、把 role 直接存在 user 表，会导致同一人跨组织权限串线；租户管理员删除用户时物理删身份，历史操作者失去引用。

#### 可验证交付

1. 画清 user、tenant、membership、role、resource 的主键与一对多关系。

2. 验证同一用户加入两个租户时角色、套餐和资源互不覆盖。

3. 成员移除后立即撤销租户会话，但保留必要审计与业务归属。

官方资料：[NIST 零信任](https://csrc.nist.gov/pubs/sp/800/207/final)；[OWASP](https://owasp.org/)。


#### SaaS 多租户核心表与配置清单

- **核心表结构**：`tenants`（租户/套餐状态）、`tenant_users`（成员与 RBAC 角色）、`quotas`（配额与用量账本）、`audit_logs`（只增不改操作审计）；所有业务表强带 `tenant_id` 并配合 RLS 或查询拦截器防越权。


> **主流开发工具 / IDE**：推荐使用 **VS Code（Remote-SSH / YAML / Docker / Git 扩展）** 或 **JetBrains 系列 IDE**，**勿用系统记事本编写代码与配置**。

### 第 2 课 `【核心必学】` Silo、Bridge、Pool：独立库、独立 Schema 与共享表怎么选

Silo 为每个租户独立数据库，Bridge 为每个租户独立 Schema，Pool 在共享表中放 tenant_id。隔离强度、单位成本、运维复杂度和升级速度形成取舍，不存在所有客户都适用的一种模式。

#### 把机制讲透

1. Silo 隔离和恢复最直接、适合强合规与大客户，但连接、迁移、备份和资源池会随租户数线性增长。

2. Bridge 共享实例而隔离 Schema，成本和隔离居中；要管理搜索路径、迁移批次与跨租户连接，不应把它误当物理隔离。

3. Pool 成本最低、适合大量中小租户，必须靠 tenant_id、RLS、复合唯一键和自动审计防漏查。

4. 同一产品可以分层：高合规客户 Silo，普通客户 Pool；但领域代码、迁移与账单需要统一抽象，不能维护三套分叉逻辑。

#### 工程推演：把它放进真实系统

企业版医疗客户要求独立备份与数据区域，使用 Silo 独立库；十万试用团队使用 Pool 共享表。服务层拿到 tenant_context 后由数据访问层选择连接或设置 RLS。各模式的备份、迁移、配额和计费统一编排，但隔离策略明确写入客户合同与产品。

#### 红线与反例

只为大客户做独立库却在代码里复制业务分支，半年后修 bug 漏一套；Pool 误以为“应用都写了 where tenant_id”就安全，测试脚本或后台报表常漏条件。

#### 可验证交付

1. 按客户规模、合规、恢复、区域、成本与运维能力做模式矩阵。

2. 所有模式共享领域服务接口，把连接/ Schema/RLS 差异封装在数据层。

3. 为每种模式定义迁移、备份恢复、配额、监控和退出路径。

官方资料：[PostgreSQL RLS](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)；[Kubernetes Multi-tenancy](https://kubernetes.io/docs/concepts/security/multi-tenancy/)。

### 第 3 课 `【核心必学】` 请求租户上下文：从登录、路由到异步任务全程不可伪造

tenants 安全依赖上下文可信。客户端可以发送 tenant slug 方便路由，但真正的 tenant_id 必须由后端根据已验证用户和 membership 得出，并贯穿 HTTP、队列、定时任务、缓存与日志。

#### 把机制讲透

1. 入口用租户域名或路径定位候选 tenant，再验证当前 user 是有效成员；不得直接相信 x-tenant-id 头。

2. 通过中间件建立不可变 tenant_context，包含 tenant_id、user_id、membership、request_id 与数据区域，并绑定到数据库会话。

3. 异步消息保存 tenant_id 与原始主体，消费者重新校验成员或服务授权；后台任务不得回退到“无租户”全局连接。

4. 系统管理任务使用专门身份、审批和审计，不模拟普通租户上下文绕过边界；跨租户查询只允许受控分析出口。

#### 工程推演：把它放进真实系统

请求访问 acme.example.com/orders。入口把 host 映射为 tenant acme，但后端仍检查 Alice 的 membership。创建订单时领域事件带 tenant_id；worker 消费时在连接池取连接后执行 set local app.tenant_id，再通过 RLS 查询。日志只记录租户伪匿名 ID，便于调查又减少敏感信息扩散。

#### 红线与反例

客户端改 Header 就读取别家数据；定时任务从全局表扫描后逐个“猜”租户；连接池未清理上一个请求的 session 变量导致租户上下文泄漏。

#### 可验证交付

1. 证明 tenant_id 来自受信 membership，而不是任意客户端参数。

2. 同步和异步链路都携带并校验上下文，连接释放前清理会话状态。

3. 跨租户管理只走独立授权路径，所有访问有审计与审批。

官方资料：[OWASP Authorization](https://owasp.org/)；[OpenTelemetry](https://opentelemetry.io/docs/)。

### 第 4 课 `【核心必学】` PostgreSQL RLS 行级安全：让“漏写 WHERE tenant_id”不再直接泄密

应用层统一数据访问器能减少漏查，但人总会写新 SQL。RLS 在数据库表上按会话身份过滤和限制写入，是纵深防御；它依赖正确设置会话变量、收紧表权限与 FORCE RLS，不能在有超级用户或表拥有者绕过时假装安全。

#### 把机制讲透

1. 策略以 current_setting 中的 tenant_id 等受控值匹配表列，SELECT/INSERT/UPDATE/DELETE 分别验证行归属与新值。

2. 表拥有者和 BYPASSRLS 角色可能绕过策略，应用账号不能使用这些角色；迁移账号与运行账号分离。

3. 连接池在事务开始设置本地上下文并用 set local，事务结束自动清理；连接复用前不能只 set 全局变量。

4. RLS 不替代复合唯一键、外键与业务授权；写关联表时还要防把资源挂到其他租户 ID。

#### 工程推演：把它放进真实系统

orders 表启用 RLS，USING 与 WITH CHECK 都要求 tenant_id = current_setting('app.tenant_id')。应用角色只有 SELECT/INSERT/UPDATE 权限，没有超级用户；每事务 set local。即使新接口忘写 where，也只能看到本租户。若更新把 tenant_id 改成其他值，WITH CHECK 拒绝。

#### 红线与反例

只在应用层拼条件却保留直接 SQL 控制台；设置了全局 session 变量导致连接池串租户；策略只写 USING 不写 WITH CHECK，能把行更新成别家 tenant_id。

#### 可验证交付

1. 用无超级权限应用角色验证 SELECT、INSERT、UPDATE、DELETE 的跨租户访问全部失败。

2. 测试连接归还、事务回滚和异常路径不会残留租户会话变量。

3. 审计所有 BYPASSRLS/表拥有者与迁移路径，生产运行账号严格隔离。

官方资料：[PostgreSQL Row Security](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)；[PostgreSQL 安全](https://www.postgresql.org/docs/current/user-manag.html)。

### 第 5 课 `【核心必学】` tenant_id 的数据模型铁律：复合键、外键和漏查自动检测

单纯给每张表加 tenant_id 还不够。若主键仍是全局 ID、外键只引用 id，就可能把租户 A 的订单关联到租户 B 的商品。复合唯一键与外键把隔离写进关系模型，让错误在数据库层失败。

#### 把机制讲透

1. 租户内资源使用 (tenant_id, id) 唯一或复合外键，子表同时保存 tenant_id，关联条件包含两列。

2. 全局 ID 可继续作为外部标识，但不能成为跨租户关系唯一依据；数据库约束仍应校验同租户。

3. 所有仓储查询默认从 tenant_context 注入条件，原始 SQL 必须走审查入口；CI 扫描字符串查询漏 tenant 条件。

4. ORM 的旁路查询、批量更新、GraphQL（按需点菜查询的接口语言） resolver 与报表导出要单独纳入隔离测试，不能只测详情接口。

#### 工程推演：把它放进真实系统

项目表 project(tenant_id, id) 与任务表 task(tenant_id, project_id)。任务外键引用 project(tenant_id,id)，并检查 task.tenant_id 等于 project.tenant_id。即使用户猜中别家的 project_id，插入也因复合外键失败；查询任务时仓储自动带 tenant_id。

#### 红线与反例

每张表都有 tenant_id 但外键只指 id，攻击者可把任务挂到别家项目读取名称；全局 ORM 查询 `findById` 忘记 tenant，详情页正常、列表正常，导出却泄露。

#### 可验证交付

1. 给所有租户内关联建立复合外键或等价约束，阻断裂户引用。

2. 盘点 ORM findById、批量更新、聚合、导出与 GraphQL 查询的上下文注入。

3. 自动化测试用两个租户做 CRUD、关联、搜索与导出交叉访问。

官方资料：[PostgreSQL Constraints](https://www.postgresql.org/docs/current/ddl-constraints.html)；[OWASP](https://owasp.org/)。

## 阶段二：入门隔离缓存、对象存储、消息、搜索与嘈杂邻居（第 6–11 课）

数据库不是唯一泄露点。缓存键、对象路径、消息、索引和共享资源配额任何一条漏租户，都会绕过数据库防线。

### 第 6 课 `【核心必学】` 缓存 Key 的租户隔离：同名“设置”为什么可能串到别家公司

缓存往往比数据库更早泄露，因为 Key 没带 tenant_id 或缓存值包含用户/租户数据。即使加密传输，错 Key 也会把 A 的设置返回给 B；缓存清理和失效也要避免跨租户误删。

#### 把机制讲透

1. 所有租户私有缓存 Key 前缀包含环境、tenant_id、资源类型与版本；用户私有再加 user_id 或权限围栏。

2. 共享模板只能存不含租户私有的规范数据，个性化结果不得写全局 Key；序列化内容带 schema 版本。

3. 缓存命中后仍执行敏感字段裁剪和授权，尤其管理员视图；不能因命中就跳过 membership 校验。

4. 按租户清空使用扫描或命名空间而非宽泛通配；高基数用户 Key 要设 TTL 和容量上限。

#### 工程推演：把它放进真实系统

租户设置缓存 Key 为 saas:prod:t:{tenant_id}:settings:v3，订单列表 Key 还带用户/角色/筛选摘要。租户管理员改设置后只删除本租户设置与相关页面缓存，不扫描全局。若 Redis 被多个集群共享，Key 还带集群和区域，防止环境串数据。

#### 红线与反例

Key 只有 settings:{id}，两家公司同一配置 ID 冲突；退出登录只清浏览器 Cookie，但服务器缓存仍按旧权限生成的结果；通配删除误把其他租户缓存清空。

#### 可验证交付

1. 审查所有 Key 构造器并证明私有数据包含 tenant_id 与必要主体。

2. 验证同名资源、权限变化、租户切换和序列化升级不会复用错值。

3. 缓存清理按精确命名空间，Redis 故障和容量淘汰有降级策略。

官方资料：[Redis Security](https://redis.io/docs/latest/operate/oss_and_stack/management/security/)；[OWASP](https://owasp.org/)。

### 第 7 课 `【核心必学】` 对象存储路径与签名 URL：文件隔离不只是加一层目录

租户上传的合同、图片和导出文件常放对象存储。若路径只用文件名、下载接口只传 object key，就会发生 IDOR（越权访问他人数据漏洞）；私有桶、租户前缀、短时签名与授权审计必须共同作用。

#### 把机制讲透

1. 桶默认私有，对象 Key 包含 tenant_id/资源类型/资源 ID/随机文件名，不把用户可猜路径当授权。

2. 下载先验证用户 membership 和资源权限，再生成短时签名 URL；签名范围最小权限与单个对象，不暴露长期 AK/SK。

3. 上传使用预签名或服务端代理，限制大小、MIME、扩展名与病毒扫描；客户端声明的 tenant 路径由后端决定。

4. 删除、复制、归档与生命周期规则按租户和合规策略执行，日志记录对象 Key、主体与操作结果。

#### 工程推演：把它放进真实系统

租户 A 上传发票，Key 由后端生成 t/{tenant_id}/invoice/{invoice_id}/{random}.pdf。用户点击下载时，API 验证发票属于该租户且有权限，再返回 60 秒签名 URL。对象桶禁止公开列目录，跨租户复制需管理任务和审批；删除时进入保留期以满足审计。

#### 红线与反例

上传 API 直接接受客户端给的 path，攻击者把对象写到别家前缀；下载 URL 永久有效并公开，链接转发后无法撤销。

#### 可验证交付

1. 验证私有桶、不可列目录、精确前缀和前后端都检查归属。

2. 预签名 URL 时长短、单对象、权限最小，下载与删除均有审计。

3. 上传校验内容类型、大小、病毒和配额，路径不能由客户端控制 tenant。

官方资料：[AWS S3 Security](https://docs.aws.amazon.com/AmazonS3/latest/userguide/security.html)；[OWASP](https://owasp.org/)。

### 第 8 课 `【核心必学】` MQ 消息与消费者隔离：tenant_id 不能只放在 payload 里

异步消息常被当作内部可信通道，于是消费者拿全表查 ID。重试、延迟、死信和运维重放都可能把别租户消息送进来；消息与消费者必须以租户为边界校验并保持可追溯。

#### 把机制讲透

1. 消息信封包含 tenant_id、event_id、schema_version、主体与 trace，业务 payload 也带资源 ID；生产端从可信上下文取值。

2. 消费时先验证允许的 topic/schema 与租户存在，再绑定数据库上下文；不能仅凭 payload 中 tenant_id 就无限制访问。

3. 后台重放、DLQ 处理和批量迁移要按租户授权，消息返回原租户上下文；隔离队列或分区用于高合规租户。

4. 幂等键包含 tenant_id 与 event_id，日志、指标和死信页面避免不同租户数据混在一屏。

#### 工程推演：把它放进真实系统

发票生成消息从 tenant_context 签发，信封有 tenant_id。消费者用 envelope tenant 设置数据库上下文，按 event_id 去重，再读取本租户发票。DLQ 管理页只能由平台支持人员审批后单条重放，并记录原租户；普通租户管理员无法重放别家任务。

#### 红线与反例

只把 tenant_id 放 payload 且消费者用无租户数据库账号，伪造或重放消息可读别家；DLQ 页面直接显示所有租户发票正文。

#### 可验证交付

1. 定义消息信封、允许 topic、schema 版本和签名来源。

2. 消费、重试、DLQ 和人工重放都绑定租户并保留原上下文与幂等键。

3. 验证跨租户消息、伪造 envelope、旧 schema 和重复投递都被安全处理。

官方资料：[Kafka Security](https://kafka.apache.org/documentation/#security)；[OpenTelemetry](https://opentelemetry.io/docs/)。

### 第 9 课 `【核心必学】` 搜索索引与向量库：文档 ID、过滤器和分片都要带租户

全文搜索和向量检索容易把租户过滤当作可选 filter。一次漏传就会召回别家内容，模型上下文也可能把隐私送进生成结果。隔离必须在索引设计、查询模板和向量命名空间多层实现。

#### 把机制讲透

1. 索引文档包含 tenant_id 与 ACL 字段，ID 使用 tenant 加资源复合标识；更新和删除也验证租户。

2. 查询模板强制构造租户过滤，最好使用应用服务端生成的不可绕过查询，不允许前端直接发送原始 DSL。

3. 高合规租户可用独立索引/索引前缀；共享索引要进行容量、快照恢复和删除测试，向量嵌入避免把敏感原文写日志。

4. RAG/检索结果在返回前再做资源授权与租户检查，索引延迟删除不能成为越权窗口。

#### 工程推演：把它放进真实系统

团队把知识库文档写入 OpenSearch，文档 ID 为 tenant:doc，tenant_id 是 keyword。查询服务只接受自然语言/结构化 search request，在服务端强制 term tenant_id 与用户 ACL 过滤，返回前再检查资源状态。删除文档先改业务状态再异步删索引，读取时仍拦截已删资源。

#### 红线与反例

向量查询只按相似度 topK 然后前端过滤，模型已看到别家内容；索引重建脚本丢 tenant_id；前端可传任意 bool query 关闭 filter。

#### 可验证交付

1. 审查索引映射、更新/删除脚本与重建流程，所有文档带不可缺 tenant。

2. 查询模板固化租户与 ACL，禁止客户端原始 DSL 或 filter 可关闭。

3. 用两家相似文本测试召回、向量 RAG、搜索建议和删除延迟不泄露。

官方资料：[OpenSearch Security](https://docs.opensearch.org/latest/security/)；[OWASP](https://owasp.org/)。

### 第 10 课 `【核心必学】` 嘈杂邻居隔离：一个租户打满 API、队列、数据库或 AI Token

共享 Pool 的成本优势会带来 noisy neighbor。某个大客户导出、批处理或 AI 调用占满连接池，其他租户即使没超配额也超时。隔离要覆盖请求速率、并发、队列份额、数据库连接与背景任务。

#### 把机制讲透

1. 每租户设置速率、并发、队列长度、后台任务并发和重任务队列，区分交互请求与批处理优先级。

2. 数据库连接池可按租户保留/借用上限或用独立池承接大客户；SQL 超时、行数上限和慢查询治理仍要存在。

3. 队列使用租户分区/加权公平调度，限制单租户未完成任务，避免重试与延迟任务挤占交互通道。

4. AI Token、存储、带宽等可变成本单独计量并设置软硬封顶；超限返回清晰状态，不静默丢失用户任务。

#### 工程推演：把它放进真实系统

一个租户发起 1000 个 PDF 导出和 100 个 AI 批处理。系统把导出放低优先级异步队列，每租户并发 2；API 网关给该租户 200 RPS 与 20 并发，数据库连接最多借 10%。其他租户的登录、保存和实时查询保留通道，队列满时返回可重试状态并显示进度。

#### 红线与反例

只做全局限流，大租户合法用量仍占满全部容量；每个请求都排重任务，结果交互超时；租户超配额后无限堆积任务。

#### 可验证交付

1. 为交互 API、数据库、队列、对象存储和 AI 分别定义租户级并发与配额。

2. 验证单租户突发、批量、重试时其他租户 SLO 不下降。

3. 软硬封顶、排队与 429/503 响应透明，监控每租户公平性和队列账龄。

官方资料：[Kubernetes Multi-tenancy](https://kubernetes.io/docs/concepts/security/multi-tenancy/)；[OpenTelemetry](https://opentelemetry.io/docs/)。

### 第 11 课 `【核心必学】` 共享资源配额与成本归因：别等月底账单才发现某租户亏损

SaaS 毛利取决于可变成本。API 调用、存储、带宽、数据库时间和 AI Token 如果不按租户归因，定价与容量治理只能凭感觉；归因数据要和账单和配额同源。

#### 把机制讲透

1. 在受信上下文记录 usage_event，包含 tenant、account、metric、quantity、单位成本或计费单位、时间和幂等 ID。

2. 计量区分可计费使用、内部重试、缓存命中与失败请求，规则公开并版本化；不要重复计费或把平台错误算客户。

3. 成本标签用低基数、可聚合维度，避免在指标 Label 中放 user_id；明细事件写分析库或计费系统。

4. 按客户套餐设置预算与毛利告警，容量决策基于 cohort、峰值和单位成本而非总账单。

#### 工程推演：把它放进真实系统

对象存储每张生成图片记一条 usage_event，tenant 来自上下文、请求 ID 保证幂等。缓存命中的重复下载按合同可能不计次，平台错误自动挂起不扣额度。月底按套餐、地区、模型和存储天数汇总，发现某客户 AI 平均成本高于收入后调整硬封顶与价格。

#### 红线与反例

只在 API 网关记调用次数，后台异步 AI 成本完全漏记；失败请求与自动重试重复计费引发投诉；成本标签放原始 Key 导致分析爆炸。

#### 可验证交付

1. 定义用量事件 schema、计费规则、幂等键、失败/重试豁免与版本。

2. 用量事件与配额扣减、客户账单和成本报表对账一致。

3. 监控租户级单位成本、预算和异常突增，更新套餐前有证据。

官方资料：[OpenTelemetry](https://opentelemetry.io/docs/)；[FinOps Foundation](https://www.finops.org/)。

## 阶段三：进阶租户权限、企业 SSO、SCIM 与白标域名（第 12–17 课）

多租户 B2B 权限不止 RBAC，还涉及属性、关系、企业身份联邦、成员同步和自定义域名证书。

### 第 12 课 `【核心必学】` 租户级 RBAC、ABAC 与 ReBAC：角色之外还要看资源和关系

RBAC 把 owner/admin/member 映射为动作集合，容易理解但难以表达“项目 A 的管理员只能管理 A”。ABAC 按环境属性判断，ReBAC 按用户与资源关系判断；大型 SaaS 通常组合使用。

#### 把机制讲透

1. 权限点由动作和资源类型定义，如 project:read、billing:manage；角色是权限点集合，随租户可定制但受平台上限约束。

2. ABAC 引入租户套餐、区域、资源标签与时间等属性，每个策略要有拒绝优先、版本和解释。

3. ReBAC 把成员、团队、项目、文件夹关系存成图，授权沿关系传播；要防环、深度爆炸和撤销缓存延迟。

4. 最终每个请求生成可审计 decision，包含主体、租户、动作、资源、命中策略与结果，避免“管理员就是全权限”。

#### 工程推演：把它放进真实系统

一家咨询公司在租户 A 下有三个项目，Alice 是项目 X 的 editor、项目 Y 的 viewer。RBAC 提供项目角色权限点，ReBAC 判断 Alice 与 X 的成员关系，ABAC 再限制已归档项目不可编辑。删除成员时撤销关系并使权限缓存失效。

#### 红线与反例

在全局角色里存 admin 就允许跨租户，无法表达项目级；把整个策略图塞进每个请求导致延迟，缓存撤销慢造成前成员仍可访问。

#### 可验证交付

1. 列出动作/资源权限点、默认策略、角色上限与决策解释。

2. 用同用户跨项目、跨角色、归档资源和撤销成员测试授权。

3. 缓存只加速决定、不能绕过快照版本；撤销有主动失效和短 TTL。

官方资料：[OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)；[NIST](https://csrc.nist.gov/pubs/sp/800/162/upd2/final)。

### 第 13 课 `【核心必学】` SAML 2.0 企业单点登录：断言验签、时钟与身份映射

SAML 通过企业 IdP 与 SP 交换签名断言，适合大型企业已有身份体系。安全关键在于验证签名、Issuer、Audience、Destination、时间、InResponseTo 与一次性重放，而不是只看 NameID。

#### 把机制讲透

1. 每个企业 IdP 配置独立 entity ID、证书、SSO URL 与租户映射；SP 元数据或 ACS URL 包含租户定位但不能由客户端改。

2. XML 签名验证要使用成熟库并防 XML Signature Wrapping、实体扩展和算法降级；证书轮换保留受控多证书窗口。

3. 校验 Conditions、NotBefore/NotOnOrAfter、受众、Recipient、InResponseTo 与单次请求关联，断言 ID 做防重放。

4. NameID/email 只用于匹配成员，角色和租户权限由 SP 规则决定；JIT provisioning 默认最小角色并要求域名验证。

#### 工程推演：把它放进真实系统

企业把 acme 的 SAML 请求发到租户专属 endpoint，SP 生成并保存 request ID。IdP 返回签名断言后，SP 验证证书与 Conditions，确认 InResponseTo 匹配、未过期且断言 ID 未用过，再按已验证外部 ID/email 绑定成员。未邀请用户若域名验证策略允许才创建最小角色。

#### 红线与反例

解析 XML 不验签、只看 email 自称、关闭时间校验或接受 IdP 自报 admin 角色；ACS 全局共享租户映射可能把登录送错组织。

#### 可验证交付

1. 使用成熟 SAML 库防御签名包装、XXE 和算法降级。

2. 验证过期、受众错、重放、证书轮换和错误租户全部拒绝。

3. 身份映射以稳定外部 ID 优先，邮箱域名验证后才允许自动创建成员。

官方资料：[SAML 2.0 Overview](https://docs.oasis-open.org/security/saml/Post2.0/sstc-saml-tech-overview-2.0.html)；[OWASP SAML](https://cheatsheetseries.owasp.org/cheatsheets/SAML_Security_Cheat_Sheet.html)。

### 第 14 课 `【核心必学】` OIDC 企业登录：PKCE、nonce、issuer/audience 与多 IdP 路由

OIDC 在 OAuth（第三方授权登录框架） 2.0 上增加身份层，适合现代 SaaS。多企业 IdP 的关键是从租户域名/邮箱域可靠路由、验证 id_token 签名与 nonce，并区分登录请求与授权权限。

#### 把机制讲透

1. 每个连接有 issuer、client_id、client secret/证书、回调地址、scopes 和 claim 映射；discovery 文档缓存并校验来源。

2. Web 与移动端使用 Authorization Code + PKCE，state 防 CSRF（跨站请求伪造）、nonce 防 id_token 重放；浏览器只收短时/安全 Cookie。

3. 验证签名、issuer、audience、azp、exp/iat、nonce 与允许算法；email_verified 不等于账号所有权，稳定 sub 才是外部主键。

4. 租户路由在授权前确定并保存，回调只接受同一连接/租户，防 IdP 混淆攻击与开放重定向。

#### 工程推演：把它放进真实系统

员工从 acme 登录页进入，系统按已配置租户生成 state、nonce 和 PKCE challenge，保存到加密短期会话。回调到固定租户 endpoint 后换 token、验签和 nonce，再凭 sub 找到 membership。若同一员工属于两家企业，必须明确选择租户，不能按邮箱自动混用。

#### 红线与反例

只把 id_token 给前端解码而不验签、允许任意 redirect、按 email 自动合并账号、复用 state/nonce 或算法白名单缺失，都是典型 OIDC 漏洞。

#### 可验证交付

1. 验证错误 issuer/audience、nonce、PKCE、回调错租户和过期 token 被拒绝。

2. 外部身份主键使用 sub 与连接，email 只作为需验证的声明。

3. 多租户登录明确选择与路由，跨组织身份不得静默合并。

官方资料：[OpenID Connect](https://openid.net/developers/how-connect-works/)；[OAuth 2.0 Security BCP](https://www.rfc-editor.org/rfc/rfc9700)。

### 第 15 课 `【核心必学】` SCIM 2.0 成员与组同步：删除、停用与重试怎样落到权限

SCIM 让企业 IdP 自动创建、更新、停用成员和组。它不是“自动多一层权限”就完事：外部 ID 映射、分页、Patch、冲突、速率限制和停用后的会话撤销都要可靠。

#### 把机制讲透

1. 每个租户有独立 SCIM endpoint 与 Bearer token，资源以 externalId 或 IdP 稳定 ID 映射，email 变化不创建重复用户。

2. 支持 Users/Groups 的创建、更新、Patch、删除和分页；操作幂等，冲突返回标准状态，批量与速率限制有说明。

3. 停用用户时撤销活跃会话、API token 与邀请，保留审计和资源归属；重新启用按策略恢复，不自动获得更高角色。

4. 组映射到租户角色/项目关系，组变化最终一致期间要有日志、重试与手动同步入口，不能泄露跨租户组。

#### 工程推演：把它放进真实系统

IdP 将 Alice 的 active 从 true 改成 false。SCIM PATCH 先验证 token 与租户，按 externalId 找到成员，在同一事务停用 membership、撤销会话并写审计；后台发撤销事件到缓存与 WebSocket。若通知失败，SCIM 响应仍保存状态并由重试/补偿任务收敛。

#### 红线与反例

直接按 email upsert 遇到改名就产生两份账号；删除成员物理清理导致历史资源孤儿；SCIM token 全平台共享，别家租户可写。

#### 可验证交付

1. 为租户发独立、可轮换和撤销的 SCIM 凭证，验证跨租户拒绝。

2. 用 externalId 稳定映射，覆盖改名、重复创建、分页与 Patch。

3. 停用立即撤销会话/Token，成员、组、缓存和 WebSocket 权限最终一致有审计。

官方资料：[SCIM Core Protocol](https://www.rfc-editor.org/rfc/rfc7644)；[SCIM 安全](https://www.rfc-editor.org/rfc/rfc7644)。

### 第 16 课 `【进阶精通】` 自定义白标域名与证书自动签发：租户域名不能成为越权入口

企业客户希望 app.customer.com 托管 SaaS 页面。系统要证明域名所有权、自动签发/续期证书、按 Host 找租户、防止域名接管和缓存串租户，同时保护平台主域 Cookie。

#### 把机制讲透

1. 租户先添加域名并完成 DNS TXT/CNAME 验证；验证失败和旧租户释放后设置冷却/挑战，防他人接管悬空 CNAME。

2. 按 Host 白名单找租户，未知 Host 默认拒绝；证书由自动化 CA 签发与续期，私钥存储和部署最小权限。

3. 主域与白标域 Cookie 使用最窄 Domain、Secure、HttpOnly、SameSite；跨域 OAuth 回调精确登记，禁止泛化通配。

4. CDN/网关缓存 Key 包含 Host 与租户版本，HTML/API 私有内容不共享缓存；域名停用保留重定向策略与审计。

#### 工程推演：把它放进真实系统

客户提交 help.example.com，平台生成唯一 TXT 挑战，验证成功后签发证书并只允许该 Host 映射 tenant。DNS 未完全切换前展示待验证；移除域名后进入冷却并撤销证书，旧 Host 返回平台安全页。Cookie 只作用在该自定义域，不携带到主域。

#### 红线与反例

只让用户加 CNAME 就绑定，攻击者能把未认领域名指向平台并读别家；泛域名 Cookie 让子域应用互窃会话；证书续期失败直到过期未告警。

#### 可验证交付

1. 实现所有权验证、释放冷却、Host 默认拒绝和证书到期告警。

2. 验证未知/旧 Host、悬挂 DNS、通配 Cookie 和跨租户缓存不泄露。

3. 证书私钥最小权限、轮换与自动续期有监控和人工回退。

官方资料：[Let's Encrypt](https://letsencrypt.org/docs/)；[OWASP](https://owasp.org/)。

### 第 17 课 `【进阶精通】` 租户配置、密钥与功能开关隔离：大客户定制不要复制代码

企业客户会要求自定义 Logo、密码策略、Webhook、数据区域和功能开关。配置隔离不是一张可随意写 JSON 的表，而要有 Schema、版本、默认值、权限与回滚，密钥只能存引用。

#### 把机制讲透

1. 租户配置按命名空间和版本存结构化值，平台定义可覆盖项、类型、边界与默认；未知字段拒绝或明确保留。

2. 敏感配置如 SMTP、Webhook secret、SSO 证书加密存储并只给必要服务读取；日志与导出显示掩码。

3. 功能开关同时受套餐 entitlement、租户 override 和灰度实验控制，优先级明确、变更有审计和回滚。

4. 配置变化发布事件，各服务用版本号读一致快照；缓存旧值要标 max age，避免同一请求不同服务看到不同权限。

#### 工程推演：把它放进真实系统

企业要求 Webhook 签名密钥与自定义登录页。平台把密钥放密钥管理服务并只在租户配置保存引用；功能开关计算顺序为安全硬限制、套餐、租户 override、平台灰度、默认。每次变更记录主体、前后值、审批和传播状态，订阅服务确认版本后生效。

#### 红线与反例

把整个租户 Object 存 JSON 导致拼错字段静默生效；配置密钥写日志；开关没有优先级，销售 override 绕过安全硬限制。

#### 可验证交付

1. 为租户配置建 Schema、默认、权限、版本、审计与回滚。

2. 敏感值用密钥引用和最小读取权限，日志导出掩码。

3. 开关优先级和安全硬限制不可被普通租户配置覆盖，传播有版本。

官方资料：[Kubernetes Secrets](https://kubernetes.io/docs/concepts/configuration/secret/)；[OWASP](https://owasp.org/)。

## 阶段四：深入套餐配额、计量计费、审计与审计导出（第 18–23 课）

SaaS 的商业控制要落在技术约束：entitlement 决定能用什么，配额决定能用多少，用量与审计决定可信账单和合规交付。

### 第 18 课 `【核心必学】` 订阅套餐与权益 Entitlement：售卖的 Feature 和运行时开关分离

套餐页面上的“专业版支持 SSO”不是一个字符串。商业目录、订阅合同、权益和运行时功能需要分层：订购决定买什么，权益决定何时到期/数量，功能层只问当前是否有权使用。

#### 把机制讲透

1. plan、price、subscription、entitlement 与 feature flag 分离；支持试用、年付、渠道购买、合同补充和客服补发。

2. 权益带 feature、数量、起止时间、来源与状态；查询按当前时间、租户和主体计算，缓存带版本。

3. 升级降级按合同与渠道 proration 生成新权益区间，取消通常停止续费而非立即回收已付周期。

4. 运行时统一调用 entitlement 服务，不在每个页面硬编码套餐名称；SSO、审计导出、API 配额等高风险能力有服务端检查。

#### 工程推演：把它放进真实系统

租户购买 Pro 年付并加购 100 个 SSO 席位，权益账本分别记录 pro features 与 sso_seat quantity。客户取消自动续费后周期内仍可用，到期转免费；客服给 7 天补偿必须记来源和到期，不与渠道订单混淆。

#### 红线与反例

前端隐藏按钮但 API 不检查权益；套餐改名导致所有硬编码失效；取消立即关 SSO 却未按合同退款；渠道购买和合同补偿互相覆盖。

#### 可验证交付

1. 把商业目录、订阅、权益和运行时 feature 建模清楚并带生效区间。

2. 所有高价值能力在服务端查询统一权益，不在客户端自行判断。

3. 覆盖试用、升级、降级、取消、到期、渠道购买和人工补偿。

官方资料：[Stripe Subscriptions](https://docs.stripe.com/subscriptions)；[ISO 4217](https://www.iso.org/iso-4217-currency-codes.html)。

### 第 19 课 `【核心必学】` 席位、API 次数、存储与 AI Token 配额：软硬封顶怎样设计

配额不是一个统一 counter。席位是当前资源数，API 是周期计数，存储是持续水位，AI Token 是消耗型计量；软封顶提前提醒，硬封顶拒绝或排队，安全底线必须明确。

#### 把机制讲透

1. 每类指标定义聚合方式、重置周期、单位、取整、回补与迟到事件处理；原子扣减与最终账单要能解释。

2. 软阈值用于通知和购买提示，硬阈值执行于受信服务；预留少量安全缓冲防并发穿透，不靠客户端预检。

3. 席位按 active membership 计算并处理邀请、停用、批量导入；存储按采样的实际字节而非用户上传声明。

4. 平台故障、重试和免费额度有豁免规则；超限不静默删除数据，提供只读、延迟处理或排队等优雅模式。

#### 工程推演：把它放进真实系统

AI 套餐含 100 万 Token/月与 80% 软提醒。网关在调用前按预估上限预留 Token，完成后按实际 usage 结算并释放差额；并发请求不会一起穿透。超硬上限时交互请求返回可购买提示，后台任务暂停而非无限重试，账单明细展示成功调用与不含平台失败。

#### 红线与反例

只在月底求和判断超限，客户可以一天消耗一年的量；并发检查后扣减不原子，多个请求同时穿过；客户端删缓存就重置计数。

#### 可验证交付

1. 按指标类型定义周期、预留/结算、并发原子和迟到修正。

2. 软硬阈值、失败豁免、只读/排队降级和用户通知全链路验证。

3. 用量明细可汇总到配额与账单，差异能归因到幂等事件。

官方资料：[OpenTelemetry](https://opentelemetry.io/docs/)；[FinOps](https://www.finops.org/)。

### 第 20 课 `【核心必学】` 按量计量管线：usage_event、聚合、迟到事件与账单闭环

按量计费要处理海量事件、乱序和迟到。正确系统把原始 usage_event 视为不可变事实，幂等写入、按窗口聚合、生成账单行，再与客户付款和贷项通知单连接，不能从指标系统近似值直接扣钱。

#### 把机制讲透

1. 事件包含 tenant、metric、quantity、发生时间、收到时间、来源资源、幂等 ID 和计费规则版本。

2. 采集先持久化再聚合，流处理可重放；聚合迟到事件到开放窗口，已封账周期用调整项而非改历史账单。

3. 价格、免费额度、阶梯、最小单位舍入与税由规则版本计算；账单行引用用量窗口和规则，可冲正和贷项。

4. 计量失败、重复、平台故障和客户争议有对账工单；用量系统与支付系统通过账单而非直接互相改状态。

#### 工程推演：把它放进真实系统

对象存储用量每小时采样活跃字节，事件按 tenant 与资源去重。日聚合生成窗口，月末先开放 48 小时接收迟到再封账；封账后有补报只生成下一期调整项。价格规则版本在计费时固化，账单行能下钻到原始事件和存储对象数量。

#### 红线与反例

直接用 Prometheus 当前值生成账单，抓取失败就少收；重试重复计费；封账后改历史金额导致发票与审计不一致。

#### 可验证交付

1. 定义不可变事件、幂等、窗口、迟到与封账调整策略。

2. 聚合、规则版本、舍入、账单行、贷项和支付对账可逐层追溯。

3. 监控采集缺口、重复率、迟到量和争议，提供客户可解释明细。

官方资料：[Kafka](https://kafka.apache.org/documentation/)；[OpenTelemetry](https://opentelemetry.io/docs/)。

### 第 21 课 `【核心必学】` 审计日志模型：谁在何时对哪个租户做了什么，结果如何

审计日志不是调试日志。它必须回答安全与合规问题：主体、受信身份、租户、动作、资源、前后状态摘要、时间、请求来源、结果和策略版本，并且普通业务管理员无法篡改。

#### 把机制讲透

1. 事件 schema 使用稳定动作码和资源类型，记录成功/拒绝/失败、原因、主体与 impersonation 来源；敏感字段脱敏。

2. 审计写与业务操作采用 outbox 或可靠事务，避免操作成功但无日志；高敏动作要求日志写入成功才对外返回。

3. 存储追加、租户隔离、保留与完整性保护；平台支持人员访问需审批和访问自身也留审计。

4. 查询按租户、主体、动作、资源和时间；告警异常导出、权限变更、SSO 配置与批量删除。

#### 工程推演：把它放进真实系统

管理员修改 SSO 证书时，业务事务写配置版本与 outbox，审计记录 user_id、tenant_id、旧证书摘要、新证书指纹、来源 IP、request_id 与结果。租户管理员能查本租户日志，平台运维查看需工单批准，日志本身不能被该管理员删除。

#### 红线与反例

只记录“update success”没有前后摘要；日志和业务分库最终不一致，失败操作也没记录；把密码、Token、完整个人数据写审计导致二次泄露。

#### 可验证交付

1. 定义稳定审计 schema、动作分类、保留、脱敏和不可篡改存储。

2. 高敏操作与审计原子/可靠落库，失败拒绝或可补偿。

3. 租户查询隔离、平台访问审批、异常告警与导出脱敏全部验证。

官方资料：[NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final)；[OWASP Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)。

### 第 22 课 `【核心必学】` 租户数据导出与可携权：异步包怎样做到完整又不越权

客户行使数据访问/可携权时，系统要在约定时间导出完整、机器可读且可验证的数据。导出请求本身是高风险操作：必须验证租户管理员权限、范围、身份和防重复，跨租户资源与密钥不能混入。

#### 把机制讲透

1. 导出任务记录请求者、租户、范围、格式、法律依据、状态和到期时间；敏感操作可二次认证并通知管理员。

2. 后台只读副本或一致性快照读取，按表/资源遍历时带 tenant_id；包内含 manifest、Schema 版本、文件哈希和生成时间。

3. 对象加密存储、短时签名下载、下载审计与自动过期；大数据分片与断点下载，防止临时 URL 永不过期。

4. 导出不包含平台内部安全日志、其他租户数据、未到期密钥明文和不应提供的第三人隐私；排除规则需文档化。

#### 工程推演：把它放进真实系统

租户 owner 请求导出，系统确认其权限并生成任务。worker 从只读快照按 tenant 查询资源，生成 JSON/CSV 文件与 manifest。结果放私有桶、AES 加密、48 小时过期；下载链接只给请求者并记录 IP。若发现某关联资源属于别租户，任务失败告警而不是强行包含。

#### 红线与反例

用 SQL dump 全库再让用户过滤，跨租户泄露；把密码哈希、API secret 或员工个人数据都打包；导出链接可猜或永久公开。

#### 可验证交付

1. 验证请求授权、二次认证、范围配置和任务审计。

2. 导出快照后逐文件检查 tenant 条件、排除敏感项并生成 manifest/哈希。

3. 下载链接短时、单对象、加密且过期删除，支持中断恢复和大包状态展示。

官方资料：[GDPR Data Portability](https://commission.europa.eu/law/law-topic/data-protection_en)；[CNIL](https://www.cnil.fr/en)。

### 第 23 课 `【进阶精通】` 审计归档与证据查询：保留、WORM、索引和访问如何平衡

合规审计常要求保留数月甚至数年，但不能让海量日志拖慢在线库。归档要把热查询与冷存储分开，同时保持不可篡改、可检索、可验证和按租户隔离。

#### 把机制讲透

1. 在线审计保留近期可查窗口，冷归档按日期/租户加密存储到对象锁或 WORM 介质，带索引与完整性哈希。

2. 归档不可在保留期内修改删除；超过法定保留后按各租户地区策略分批销毁，销毁有审批与证据。

3. 查询先走索引定位文件，再按角色解密；高敏载荷脱敏，元数据和原始值权限分开。

4. 导出给审计方或客户时生成截断范围证明、文件哈希与访问日志；平台管理员查询也要受控。

#### 工程推演：把它放进真实系统

在线库保留 90 天审计，之后按日分片加租户哈希索引入冷存储。法务需要两年前某租户的权限变更加IP记录，批准后只解密相关分片并导出带哈希包。保留到期后自动删除任务先出清单、双人审批，再删除索引和对象并保存销毁证明。

#### 红线与反例

把日志压缩后放任意管理员可删桶，无法证明完整；为查询方便把审计字段塞进指标标签；租户导出误包含平台内部安全事件。

#### 可验证交付

1. 制定热/冷保留、地区差异、WORM、加密、索引和销毁流程。

2. 任何租户与审计员查询都有最小权限、范围、解密和访问审计。

3. 验证完整性、恢复查询、过期销毁和合法保留暂停删除。

官方资料：[NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final)；[GDPR](https://commission.europa.eu/law/law-topic/data-protection_en)。

## 阶段五：精通注销、迁租、备份恢复与多租户实战收官（第 24–28 课）

租户生命周期包括创建、迁移、恢复、注销和退出。最后把地区、合规、毛利和平台工程组成可操作的多租户平台。

### 第 24 课 `【核心必学】` 彻底注销与 GDPR/个保法删除：删除请求不能只改一个 deleted_at

注销要覆盖主库、缓存、对象存储、搜索、向量库、备份保留、第三方处理器与审计例外。法律并不总要求立刻物理删全部，但要区分停用、删除、匿名化、法定保留和可延迟销毁，并给用户明确状态。

#### 把机制讲透

1. 先撤销会话、API token、Webhook 与第三方连接，停止计费和新处理；进入等待/恢复窗口需明确告知。

2. 建立数据地图，按资源遍历删除或匿名化，保留法定财务/安全记录但限制访问；备份按过期周期销毁无法按行改时需说明。

3. 传播到缓存、搜索、对象存储、MQ、日志与 Processor，通过 deletion receipt 和周期校验防遗漏。

4. 多租户删除任务严格带 tenant_id，支持 dry-run、人工审批、部分失败续跑且不误删平台共享资源。

#### 工程推演：把它放进真实系统

租户 owner 发起删除。系统先二次确认并进入 14 天冷静期，可取消；到期后撤会话并删除业务数据、缓存、对象与搜索文档，财务发票按法定期限匿名保留。每个子系统返回删除凭证，遗漏的重试；备份按 30 天轮转自然过期并在报告说明。

#### 红线与反例

只给 Tenant 表写 deleted_at，API 仍返回旧缓存和搜索文档；批量脚本漏 tenant 条件误删共享模板；承诺“立即彻底删除”却还有备份和第三方日志未处理。

#### 可验证交付

1. 建立租户数据资产与第三方处理器清单，映射删除/匿名/保留规则。

2. 删除任务按子系统幂等，dry-run 与真实记录可核对且不跨越 tenant。

3. 验证会话/Token 撤销、缓存/搜索/对象清理、备份策略和用户回执。

官方资料：[GDPR](https://commission.europa.eu/law/law-topic/data-protection_en)；[EDPB](https://www.edpb.europa.eu/)。

### 第 25 课 `【进阶精通】` 租户迁移：独立库升 Schema 或区域搬迁怎样零丢失

客户从 Pool 升到 Silo、从 Schema 搬到独立库或迁到另一个数据区域，都是高风险项目。迁移要冻结写入、做一致性快照、校验计数与哈希、处理异步任务和对象存储，并保留回滚而不产生双写冲突。

#### 把机制讲透

1. 先绘制租户所有数据、对象、搜索、队列、密钥和外部集成的依赖图，确定主切换点和预计只读窗口。

2. 采用全量快照加增量日志/变更流追平，源侧写围栏或切主，目标侧校验每表行数、金额汇总、哈希与对象清单。

3. 迁移期间暂停该租户后台任务与新外部副作用，或带迁移代次防止旧 worker 继续写源；连接路由原子切换。

4. 保留源只读回滚窗口，新写入差异可反向恢复；失败恢复原路由并撤销目标，成功后再安全清理旧副本。

#### 工程推演：把它放进真实系统

大客户从共享表迁到独立库。平台先全量复制并追 CDC，选维护窗口将该租户 API 置只读，等增量追平后核对订单金额、文件数与搜索文档，再原子切换连接路由并恢复写入。旧 worker 带 generation=1 被拒绝；观察 72 小时后清理旧数据。

#### 红线与反例

全量复制完就切，期间新订单丢失；DTO 序列化漏字段；对象存储仍引用旧区域；旧消费者继续写源导致双写分叉。

#### 可验证交付

1. 依赖图与校验清单覆盖数据库、对象、搜索、队列、密钥与第三方。

2. 有写围栏、追平校验、原子路由、generation 防旧任务和可执行回滚。

3. 演练读窗口、失败恢复、数据核验与清理审批，不以“看起来有数据”结案。

官方资料：[PostgreSQL Logical Replication](https://www.postgresql.org/docs/current/logical-replication.html)；[Debezium](https://debezium.io/documentation/)。

### 第 26 课 `【进阶精通】` 备份、恢复与租户级还原：全库回滚会波及所有客户

共享 Pool 的最大恢复难题是只想恢复一个租户，却不能把全库回到昨天。租户级恢复需要逻辑导出、时间点增量、依赖排序、隔离恢复区和冲突处理，并在合同中说明真实 RPO/RTO。

#### 把机制讲透

1. 区分全库灾难恢复与租户误删/误操作恢复；前者恢复基础设施，后者把指定租户恢复到隔离环境再选择性合并。

2. 备份包含数据库、对象、搜索索引、密钥引用与配置版本；加密和访问权限独立，恢复演练定期验证完整性。

3. 租户恢复按依赖图从外键、对象与事件重建，避免覆盖租户现有新数据；采用新资源 ID 或补偿合并并让 owner 确认。

4. 监控备份成功不代表可恢复，需验证 PITR、跨区域拿取、解密、应用版本兼容与恢复后权限。

#### 工程推演：把它放进真实系统

客服误删一个项目，业务要求恢复到 2 小时前。平台从 PITR 把该租户数据恢复到隔离库，在新 namespace 重放对象与搜索文档，检查项目与文件，再由租户管理员选择合并或导出。全库未回滚，其他租户不受影响；报告记录 RPO（故障时最多容忍丢多久的数据） 与人工确认。

#### 红线与反例

看到主库备份存在就写 5 分钟 RTO（故障后多久必须恢复），实际恢复耗一天；为了单租户回滚恢复整个集群，丢掉所有客户两小时新数据；备份缺密钥或应用版本不兼容。

#### 可验证交付

1. 分别定义全库 DR 与单租户恢复流程、目标、负责人和客户沟通。

2. 定期恢复实际租户到隔离区，验证数据库、对象、搜索、权限和版本兼容。

3. 租户合并不覆盖现网新数据，有审计、确认、回滚与全量验证。

官方资料：[PostgreSQL Backup](https://www.postgresql.org/docs/current/backup.html)；[AWS Backup](https://docs.aws.amazon.com/aws-backup/latest/devguide/whatisbackup.html)。

### 第 27 课 `【核心必学】` 数据驻留、子处理器与区域化租户：合规需求怎样进入架构

客户或法规可能要求数据留在特定地区、限制跨境访问、列出子处理器并支持审计。数据驻留不是把主库放当地就完，还要覆盖备份、日志、搜索、备份、AI 推理、客服访问与密钥。

#### 把机制讲透

1. 给租户标记 data_region 与允许访问地区，路由、数据库、对象、日志、备份和第三方处理都遵循同一策略。

2. 维护子处理器清单、用途、数据类别、区域与变更通知；新增 AI/监控供应商前做隐私与合同评审。

3. 跨区支持访问使用短期、审批、最小字段和审计，默认禁止平台员工任意跨区取原始数据。

4. 区域故障与退出方案要包含租户迁移、备份取回和合同终止，不留下无法删除的跨区副本。

#### 工程推演：把它放进真实系统

欧盟租户的数据和对象在 EU 区，日志与备份也在 EU；全球身份服务只存最小伪匿名映射。美国工程师排障需用户授权、短时权限和脱敏样本，跨区访问留审计。接入新的 AI 子处理器前评估数据是否会离开 EU，不能只在页面改隐私清单。

#### 红线与反例

主库在 EU 却日志和备份到美国；客服全局后台能看到所有区完整客户数据；引入向量服务后把原文档跨境发送但未更新 DPA 与告知。

#### 可验证交付

1. 建立数据类别、租户区域、存储/处理位置、子处理器和合同矩阵。

2. 路由、日志、备份、分析、AI 与人工访问都执行区域策略并有审计。

3. 验证区域故障/退出迁移、数据取回、销毁与子处理器变更通知。

官方资料：[EDPB](https://www.edpb.europa.eu/)；[GDPR](https://commission.europa.eu/law/law-topic/data-protection_en)。

### 第 28 课 `【求职考证】` 多租户架构综合评审：数据、权限、配额、SSO 与审计一张闭环图

收官要把所有能力放回一条真实请求：租户解析、身份验证、授权、RLS、缓存/对象/队列隔离、配额预留、用量事件、审计和账单。能用失败场景解释设计，才说明掌握而不是背概念。

#### 把机制讲透

1. 数据面：tenant/user/membership/resource 模型、三模式选型、复合外键、RLS、缓存/对象/消息/搜索隔离。

2. 权限面：租户 RBAC 加 ABAC/ReBAC、SAML/OIDC、SCIM、白标域名与安全撤销；所有高风险动作服务端检查。

3. 商业面：套餐权益、软硬配额、用量事件、账单与成本归因、软降级与客户明细；用量与配额/账单可对平。

4. 运营与合规面：审计不可篡改、导出/删除、租户迁移、备份恢复、区域驻留、Noisy Neighbor 与 SLO 压测。

#### 工程推演：把它放进真实系统

评审者让候选人处理一次攻击：用户猜中别家 project_id 并伪造 tenant header。入口忽略 header 并从受信 membership 得 tenant，RLS 阻止查询，复合外键阻止关联，缓存 Key 不可复用，搜索/对象再次检查；审计记录拒绝与 IP。随后模拟单租户突发 AI 任务，配额预留与隔离保证其他客户 SLO。

#### 红线与反例

交出一堆单点组件却说不出请求如何贯穿；只谈 happy path，不回答跨租户、并发、删除、恢复和漏事件；把安全完全留给前端或网关。

#### 可验证交付

1. 沿一条请求画出上下文、权限、数据、缓存/队列、配额、审计、用量和账单。

2. 逐项验证跨租户、IDOR、伪造 header、Noisy Neighbor、删除、迁移和恢复。

3. 提交责任矩阵、SLO、数据地图、测试证据与不引入复杂组件的取舍。

官方资料：[OWASP](https://owasp.org/)；[Kubernetes Multi-tenancy](https://kubernetes.io/docs/concepts/security/multi-tenancy/)。

#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：用 SQLite 模拟一个多租户开票服务，验证应用层租户校验、按租户配额桶和审计事实，再把关键安全边界落到 PostgreSQL 行级安全策略上。

**Lv1｜零基础最小版**

**要求**：Python 3.11+，标准库 `sqlite3`。先建目录：

```powershell
mkdir tenant-isolation-lab
cd tenant-isolation-lab
```

保存为 `tenant_demo.py`。租户只从已认证会话传入，不信任请求路径里的 `tenant_id`：

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.row_factory = sqlite3.Row
db.executescript("""
CREATE TABLE tenants(
  tenant_id TEXT PRIMARY KEY,
  monthly_quota INTEGER NOT NULL CHECK(monthly_quota > 0)
);
CREATE TABLE usage(
  tenant_id TEXT PRIMARY KEY REFERENCES tenants(tenant_id),
  used INTEGER NOT NULL DEFAULT 0 CHECK(used >= 0)
);
CREATE TABLE invoices(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  tenant_id TEXT NOT NULL,
  amount_cents INTEGER NOT NULL CHECK(amount_cents > 0)
);
CREATE TABLE audit(
  actor TEXT NOT NULL,
  tenant_id TEXT NOT NULL,
  action TEXT NOT NULL,
  result TEXT NOT NULL
);
""")
db.executemany("INSERT INTO tenants VALUES (?, ?)", [("t-alpha", 2), ("t-beta", 1)])
db.executemany("INSERT INTO usage VALUES (?, 0)", [("t-alpha",), ("t-beta",)])

def create_invoice(actor: str, session_tenant: str, requested_tenant: str, amount: int) -> int | None:
    if session_tenant != requested_tenant:  # 会话租户与请求租户不一致时立即拒绝，不能只信前端参数
        with db:
            db.execute("INSERT INTO audit VALUES (?, ?, ?, ?)",
                       (actor, session_tenant, "invoice.create", "deny_cross_tenant"))
        raise PermissionError("tenant_mismatch")
    with db:
        limit = db.execute("SELECT monthly_quota FROM tenants WHERE tenant_id = ?",
                           (session_tenant,)).fetchone()[0]
        changed = db.execute(
            "UPDATE usage SET used = used + 1 WHERE tenant_id = ? AND used + 1 <= ?",
            (session_tenant, limit),  # 配额把条件写进单条 UPDATE，并发创建也不会透支
        ).rowcount
        if changed == 0:  # 更新 0 行表示额度耗尽，后续写发票必须停止并留审计
            db.execute("INSERT INTO audit VALUES (?, ?, ?, ?)",
                       (actor, session_tenant, "invoice.create", "deny_quota"))  # 拒绝原因与 actor、tenant 绑定落审计，便于事后追责
            return None
        cursor = db.execute("INSERT INTO invoices(tenant_id, amount_cents) VALUES (?, ?)",
                            (session_tenant, amount))
        db.execute("INSERT INTO audit VALUES (?, ?, ?, ?)",
                   (actor, session_tenant, "invoice.create", "allow"))
        return int(cursor.lastrowid)

try:
    create_invoice("u-1", "t-alpha", "t-beta", 100)
except PermissionError as error:
    print("cross_tenant=" + str(error))
first = create_invoice("u-1", "t-alpha", "t-alpha", 100)
second = create_invoice("u-1", "t-alpha", "t-alpha", 200)
third = create_invoice("u-1", "t-alpha", "t-alpha", 300)
print("ids=", first, second, "quota_blocked=", third is None)
print("visible_alpha=", db.execute("SELECT COUNT(*) FROM invoices WHERE tenant_id='t-alpha'").fetchone()[0])
print("audit_denials=", db.execute("SELECT COUNT(*) FROM audit WHERE result LIKE 'deny_%'").fetchone()[0])
```

**运行**：

```powershell
python tenant_demo.py
```

**预期输出**：

```text
cross_tenant=tenant_mismatch
ids= 1 2 quota_blocked= True
visible_alpha= 2
audit_denials= 2
```

**真实报错**：直接调用仓储时会抛 `PermissionError: tenant_mismatch`；若后端改用 `request.params.tenantId` 拼查询而没这层检查，任何登录用户把路径改成 `t-beta` 都会直接看到别的租户账单。**修法**：认证会话解析出 `session_tenant`，仓储方法强制带该值；跨租户请求在进入数据库前拒绝，数据库再用 RLS 兜底，形成双层隔离。

**Lv2｜进阶升级**

**目录**（请求上下文、仓储、配额与审计分离，RLS 配置随迁移版本管理）：

```text
tenant-isolation-lab/
├── migrations/001_rls.sql
├── src/identity/session.ts
├── src/repo/invoice-repo.ts
├── src/quota/token-bucket.ts
├── src/audit/redact.ts
└── tests/rls-cases.sql
```

把关键防线落到 PostgreSQL：表开启并强制 RLS，策略只认事务里设置的租户变量，连接池每次借出连接都重置上下文：

```sql
CREATE ROLE app_runtime LOGIN;
CREATE TABLE IF NOT EXISTS audit(
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  tenant_id text NOT NULL,
  action text NOT NULL
);
ALTER TABLE invoices ENABLE ROW LEVEL SECURITY;  -- 先启用行级安全，所有应用查询都会经过租户谓词
ALTER TABLE invoices FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON invoices  -- 策略同时约束读取与写入，空租户上下文默认不可见
USING (
  tenant_id = current_setting('app.tenant_id', true)
  AND current_setting('app.tenant_id', true) <> ''
)
WITH CHECK (
  tenant_id = current_setting('app.tenant_id', true)
  AND current_setting('app.tenant_id', true) <> ''
);

GRANT SELECT, INSERT ON invoices TO app_runtime;
REVOKE ALL ON audit FROM app_runtime;  -- 运行时账号无权改审计表，降低攻击者抹痕风险

-- 每次事务先 SET LOCAL，提交或回滚后自动失效，避免连接池串租户
BEGIN;
SET LOCAL app.tenant_id = 't-alpha';  -- SET LOCAL 只影响当前事务，连接归还池后不会串租户
SELECT id, tenant_id, amount_cents FROM invoices ORDER BY id;
COMMIT;
```

配额层用 `tenant_id` 复合主键和条件更新扣减，不允许先查后改；审计写入单独追加表，权限与业务账号隔离。

**Lv3｜准上线加固**

- `.env.example` 只列出数据库与签名配置名，数据库口令、审计导出密钥由密钥中心注入并加入 `.gitignore`；日志不打印发票全文和付款人信息。
- 每次请求附 `request_id` 与 `tenant_id`，JSON 审计记录操作者、动作、资源、策略版本与结果；`/healthz` 检查服务，readiness 检查数据库与配额服务。
- 配额扣减与账单写入同一事务，网络错误按业务幂等键重试；租户超限返回 `429` 与重置时间但不影响其他租户，`SIGTERM` 等当前事务结束后停机。
- 所有查询参数化并带 `tenant_id` 条件，数据库启用 `FORCE ROW LEVEL SECURITY`，每连接事务重置 `SET LOCAL`；入参校验金额与分页，后台导出最小权限且限制列。
- CI 以两个租户跑读写、聚合、导出和连接复用测试，门禁任何跨租户行；固定迁移和依赖版本，RLS 变更先在影子库验证，发布保留上一版连接配置可回滚。
- **验收 1**：租户 A 用租户 B 的会话或资源 ID 读写全部拒绝，审计中只出现 `deny_cross_tenant`，不泄露目标是否存在。**验收 2**：在连接池复用连接后执行 `SET LOCAL app.tenant_id`，查询永远不会看到上一事务的租户数据。
- **简历**：示例目标：覆盖 2 个租户与 3 条配额规则，跨租户查询拦截率 100%，RLS 与审计脱敏覆盖均达 100%。

## 附录 A：三种租户隔离模型对比矩阵

| 维度 | Silo 独立库 | Bridge 独立 Schema | Pool 共享表 + RLS |
| :--- | :--- | :--- | :--- |
| 隔离强度 | 最强，连接与备份天然分开 | 中高，实例与部分资源仍共享 | 依赖 tenant_id、RLS 与代码约束 |
| 单位成本 | 最高 | 中 | 最低，适合大量租户 |
| 迁移升级 | 多库批次复杂 | Schema 批次复杂 | 统一迁移最快但影响面大 |
| 备份恢复 | 可单租户恢复 | 可逻辑按 Schema 恢复 | 单租户恢复需隔离抽取与合并 |
| 噪声邻居 | 物理资源易隔离但成本高 | 共享实例仍可能互相影响 | 必须做配额、连接池和队列隔离 |
| 关键红线 | 连接与迁移规模管理 | search_path、Schema 权限与批次 | 复合键、RLS、全链路上下文、漏查审计 |

### 附录：速查表与自查清单（合并）

#### 附录 B：14 道自测

<details>
<summary>1. tenant、user 和 membership 为什么要分开？</summary>

用户是全局身份，租户是数据边界，membership 表示用户在特定租户的角色与状态；同一用户可加入多个租户。

</details>

<details>
<summary>2. 客户端传来的 tenant_id 可以直接信任吗？</summary>

不能只信任。后端应从受信 host/session 定位候选租户，再根据已验证用户和有效 membership 得到上下文。

</details>

<details>
<summary>3. 开启 RLS 后为什么还要复合外键？</summary>

RLS 过滤行，但错误的跨租户关联仍可能引用别家资源；复合外键从关系模型阻止跨租户挂载。

</details>

<details>
<summary>4. 连接池使用 set global tenant 有什么风险？</summary>

归还连接后变量可能残留到下一租户请求；应使用事务级 set local 并在事务结束清理。

</details>

<details>
<summary>5. 缓存 Key 只有资源 ID 会怎样？</summary>

两个租户相同资源 ID 会碰撞，可能把 A 的设置或权限结果返回给 B；私有 Key 必须含 tenant 与版本。

</details>

<details>
<summary>6. 对象存储只加 tenant 目录够不够？</summary>

不够。桶需私有、下载要授权并短时签名、上传路径由后端决定、对象与删除有审计。

</details>

<details>
<summary>7. 消息里带 tenant_id 就能安全消费吗？</summary>

还要验证受信生产源、允许 topic/schema、租户存在和数据库上下文；DLQ 与重放也不能绕过。

</details>

<details>
<summary>8. 搜索为什么不能先召回再由前端过滤租户？</summary>

召回内容已进入服务或模型上下文，可能泄露别家数据；tenant 和 ACL 过滤必须在查询与返回前执行。

</details>

<details>
<summary>9. 软硬配额有什么区别？</summary>

软阈值用于通知与购买提示，硬阈值由服务端拒绝/排队/降级，确保不会超过合同或成本上限。

</details>

<details>
<summary>10. 按量账单可以从指标当前值近似计算吗？</summary>

不建议。指标会抓取失败和聚合丢失；计费应有不可变、幂等 usage_event、窗口、规则版本与调整机制。

</details>

<details>
<summary>11. SAML 只验邮箱是否属于企业够不够？</summary>

不够。必须验证 XML 签名、Issuer、Audience、时间、InResponseTo、防重放和证书，且按稳定身份映射成员。

</details>

<details>
<summary>12. SCIM 删除成员为什么不是只删一行？</summary>

需撤销活跃会话/Token/API Key，处理资源归属、组映射、缓存和 Webhook 权限，同时保留审计。

</details>

<details>
<summary>13. 审计日志和调试日志最大差异是什么？</summary>

审计记录主体、动作、资源、前后摘要、结果与策略，要求可靠、不可篡改、可追溯；调试日志面向运行排障。

</details>

<details>
<summary>14. 租户注销只写 deleted_at 可以吗？</summary>

不可以。还需撤销访问、清理主库/缓存/对象/搜索/消息，处理备份保留、法定例外与第三方处理器并返回证据。

</details>

#### R3 定向补强 · saas-multitenant-arch-quota-audit

##### 反适用边界：什么时候不要用
只有一家内部客户、所有数据天然同属一个机构时改用单租户部署更易备份与排障，不必为了未来可能增长先造租户系统。多租户也不一定按客户拆数据库：小客户共享库并以不可绕过的租户列隔离，大客户才可能需要独立库；三种模型要有迁移与成本计划。不要把租户 ID 只信请求头，也不能让所有查询依赖开发者记得加条件；从会话确定租户并在仓储/数据库策略层强制。配额不能只算页面点击，应覆盖 API、后台任务、存储与导出；限流拒绝不是删除超额数据。

##### 官方工具清单
- **PostgreSQL 官方文档（行级安全、约束、分区）**：核对隔离策略是否能测试，且连接上下文的租户设置不会被复用污染。
- **OpenTelemetry 官方规范**：指标卡、追踪和日志带租户维度但不在标签写敏感内容。
- **Redis/消息系统官方文档**：原子令牌桶、消息积压与幂等；版本及持有限制以官方最新说明为准。
- **云厂商官方账单与标签文档**：把请求、存储与后台成本映射到套餐，不能只看数据库行数。

##### 结构图解：每次请求都要经过的边界
```text
┌───────────────────────────┐
│ 会话 → 可信租户与角色     │
│          │                │
│          ▼                │
│ 配额/限流 → 是否允许     │
│          │                │
│          ▼                │
│ 租户约束查询 → 业务事务  │
│          │                │
│          ▼                │
│ 审计与用量 → 可对账       │
└───────────────────────────┘
```

##### 最小实践闭环：双租户隔离演练
复制一个小账单列表页面，为 A、B 建同资源 UUID 不冲突的数据，并故意用 A 的会话请求 B 的 ID、导出任务和后台重试。完成限流套餐 100 次后第 101 次的可见结果，再用两个并发请求验证计数不超卖。完成证据包括租户上下文来源、所有入口的拒绝结果、队列任务仍带原租户的证明、审计记录与一次库存回归；不能用“界面看不到”代替隔离。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点

1. tenant_id 必须由入口根据已验证 membership 生成并贯穿同步、异步、缓存、对象、搜索和后台任务；客户端 header 只是路由线索，不能当授权。

2. 隔离做多层纵深：复合外键、RLS、私有对象桶、租户缓存前缀、消息上下文与搜索过滤缺一不可；任何单层都可能在新增查询、导出或重放时漏掉。

3. 商业控制也必须是服务端事实：套餐权益、软硬配额、幂等 usage_event、账单和审计使用同一 tenant 与规则版本，不能前端隐藏按钮或月底拍脑袋。

### 二、新人最常「交学费」常见问题与排查顺序

常见问题：客户端 x-tenant-id 被直接信任、连接池残留租户会话、对象 Key 由前端指定、搜索与向量只过滤前端、MQ/DLQ 无租户重放、SCIM 按 email upsert 串号、白标域名未验证被接管、配额预检不原子、审计随手可删。排查顺序：立即封禁可疑租户上下文与导出/字段接口，保全访问日志；按 tenant/user/request 追踪泄露面并撤销会话；修复 RLS/复合键/缓存/索引/对象；重置泄漏凭证；执行完整跨租户回归、审计通知与合规评估。

### 三、随身工具箱与老手组合口诀

- PostgreSQL RLS、复合外键与事务级会话变量：数据库层阻断裂户查询和跨租户关联。

- OpenSearch/Redis/对象存储命名空间：在搜索、缓存与文件层重复执行租户边界。

- OpenID Connect、SAML、SCIM 与 OpenTelemetry：统一企业身份、成员生命周期和租户维度观测。

> 组合用法口诀：可信租户上下文 → 复合键与 RLS → 缓存/对象/消息/搜索重复隔离 → 权限与 SSO/SCIM → 权益与原子配额 → 用量审计对账 → 注销迁移演练。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`SSO`** | Single Sign-On | 单点登录：公司内登一次，全部内部系统免重复输密码 |
| **`OWASP`** | Open Worldwide App. Security Project | 权威 Web 安全组织，每年发布常见漏洞清单 Top 10 |
| **`SAML`** | Security Assertion Markup Language | 老牌企业单点登录协议（XML 格式） |
| **`SaaS`** | Software as a Service | 软件即服务：按月/年订阅的云端软件 |
| **`RBAC`** | Role-Based Access Control | 基于角色的权限控制：权限挂角色，人进角色 |
| **`ABAC`** | Attribute-Based Access Control | 按部门/时间/资源归属等属性细粒度判权限 |
| **`OIDC`** | OpenID Connect | 在 OAuth 2.0 之上提供身份认证的现代登录协议 |
| **`GDPR`** | General Data Protection Regulation | 欧盟通用数据保护条例，出海欧洲必守隐私法 |
| **`XML`** | eXtensible Markup Language | 尖括号成对标签的结构化数据格式（Android 布局常用） |
| **`SLO`** | Service Level Objective | 团队内部的稳定性目标（比 SLA 留缓冲） |
| **`PKCE`** | Proof Key for Code Exchange | 给手机端/前端 OAuth 登录加的一次一密防拦截保护 |
| **`Kubernetes`** | Kubernetes (K8s) | 大规模容器集群调度、自愈与滚动升级平台 |
| **`ORM`** | Object-Relational Mapping | 对象关系映射：用代码对象操作数据库少手写 SQL |


### 精通级毕业验收项目与交付标准（SaaS 多租户架构、配额计费与审计合规：数据隔离、B2B SSO/SCIM 与全链路越权防护（28 课 + 2 附录））

- **综合实战任务**：针对本课核心场景设计完整契约与状态机（含幂等、权限归属、对账或限流方案）。核心检验术语：`API`、`SSO`、`OWASP`、`SAML`。
- **安全与边界红线**：涉及资金与身份严格保留可追溯审计流水。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 任何重试、越权参数或部分失败都不会造成重复扣费或越权泄密 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 只靠前端隐藏按钮防越权，或未做唯一幂等键防并发重放 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
