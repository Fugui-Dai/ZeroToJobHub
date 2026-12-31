# GitOps 与 Kubernetes 声明式交付：Helm、Kustomize、Argo CD 和密钥安全


> 本课只在自己的测试仓库、集群和密钥系统中操作。GitOps 的价值是让期望状态可审阅、可回滚、可审计，不是把全部生产秘密放进 Git，也不是让机器人无条件自动删除资源。

## 阶段一：零基础 GitOps 原则与 Helm 基础（第 1–6 课）

### 第 1 课 `【零基础必修】` GitOps 四原则：Pull、声明式、版本化与持续协调
- GitOps 把 Git 中经过评审的期望状态作为系统真相，由集群内控制器持续观察实际状态并协调差异。 四个核心是声明式描述、版本化保存、自动拉取变更、持续比较与修复。 它适合 Kubernetes 这类有 reconcile 循环的系统；传统脚本同步到多台主机也能借鉴流程，但不能直接宣称拥有同样的漂移修复能力。

- Pull 模式让集群主动拉取，不在每个生产集群长期保存 CI 私钥或开放 SSH；CI 只构建不可变制品并修改配置仓库，控制器按权限读取并同步。 Push 模式仍可存在于受控网络，但更容易出现“CI 成功、集群失败、状态不可知”。
- 无论哪种方式，Git 中应是部署所需的最小声明，不要把集群全部实时运行状态、日志和 Secret 反向灌回仓库。

> 红线：只有经过评审和门禁的提交才能进入生产路径；紧急修复也要留下可追溯变更与回滚。任何自动同步都必须尊重命名空间、项目与资源白名单，不允许无人审批的任意集群级删除。

*(配图占位 `P-256`：代码仓 CI 推镜像→配置仓变更→Argo CD 拉取比对并同步集群闭环图，见页面底部占位卡)*

### 第 2 课 `【零基础必修】` Helm Chart 目录：模板、值与元数据如何分工
**一句话：Helm Chart 目录：模板、值与元数据如何分工。**

- Helm 将一组 Kubernetes 资源打包为 Chart，`Chart.yaml` 描述名称、版本、依赖与元数据，`templates/` 保存模板，`values.yaml` 提供默认可配置值，`charts/` 可携带打包依赖。
- 模板是带函数和条件逻辑的文本渲染器，输出才是真正给 API Server 的 YAML；因此审阅必须看渲染结果，不能只看模板源码。

- 默认值要安全、可预测并尽量小而完整；应用版本与 Chart 版本分开表达。 Chart 版本用于包变更，appVersion 或不存在的 appVersion 只能展示应用版本，真正部署的镜像应以 digest 或明确受控标签固定。 子 Chart 的依赖范围和条件要清楚，避免多份同名资源互相覆盖或其他组件意外启用。

验收时将 Chart 在本地仓库外渲染为纯 YAML，逐个检查资源 apiVersion、命名空间、标签、选择器与所有权。不要把生产私钥、租户凭据或巨大二进制放进 values；也不要为了省事把所有配置都塞进一个模板变量对象而失去可读性。
### 第 3 课 `【核心必学】` Helm 模板与 values：函数、转义与渲染审阅
**一句话：Helm 模板与 values：函数、转义与渲染审阅。**

- Helm 模板以 Go template 表达访问路径、默认值、缩进、循环、条件与函数，常见 `quote`、`toYaml`、`nindent`、`required`、`default`。 默认值和 `set` 的覆盖顺序会影响最终结果，复杂嵌套值可能被意料之外地合并；不要把“命令行能覆盖”当成配置治理。
- 容器参数和脚本要防止字符串注入与错误转义，values 中保留可读结构，模板中保持稳定缩进。

```yaml
image:
  repository: registry.example/orders
  digest: sha256:REPLACE_WITH_REAL_DIGEST
resources:
  requests: {cpu: "100m", memory: "128Mi"}
```

- 示例只展示结构，部署时要使用真实 digest。 模板中对空值、数组长度和类型要有校验，不用无边界 `toYaml` 把外部输入原样拼接。 `helm template` 的结果可交给 kubectl server-side diff、策略引擎与人工评审；敏感值通过引用 Secret 或短期注入，不在渲染日志输出秘密。

验收至少覆盖默认值、最小覆盖、错误类型和缺失必填项四种输入，确保错误明确而不是渲染出空 namespace、空镜像或错误 labels。渲染结果稳定可复现，同一 commit、同一 values 得到同一清单；随机函数、时间戳和外部查询必须被移除或显式固定。
### 第 4 课 `【核心必学】` values 分层与环境差异：不要把生产配置藏在默认值里
环境差异通常来自副本数、资源、入口、域名、特性开关与依赖地址。建议把安全基线放 Chart 默认，把环境差异放独立环境文件或 overlay，把秘密留到运行时引用；每一层只覆盖必要字段。不要让 dev 的 values 像完整生产副本一样不断分叉，也不要在多个文件里用同一字段互相覆盖而没有评审。

- 环境文件要显式、可读、可校验，非敏感值仍要有 schema 或类型约束；数组合并与对象合并语义不同，修改列表时确认不会意外删掉必要项。 域名、证书与代码版本要在每个环境可追溯，staging 与 prod 尽量使用同一镜像 digest，差异仅限声明的环境参数。
- 提升流程是把已验证制品引用从低环境提交到高环境，而不是重新构建同名镜像。

验收时生成 dev/staging/prod 三份渲染清单，做结构化 diff，解释每个差异属于资源、入口还是依赖；任何未解释差异都视为配置漂移风险。对敏感字段设置扫描与渲染脱敏，任何人不应因为查看 diff 就得到生产密码。

### 第 5 课 `【核心必学】` Helm Hook 与生命周期：升级前数据库迁移不能盲跑
**一句话：Helm Hook 与生命周期：升级前数据库迁移不能盲跑。**

- Hook 通过注解把某些资源放入 install/upgrade/delete 等生命周期阶段，例如迁移 Job、证书初始化或烟雾测试。 Hook 不是普通工作负载，生命周期、删除策略、失败处理和重试行为按 Helm 版本与配置决定；升级失败不会自动回滚数据库，删除 Hook 资源也可能影响审计或排障。
- 因此数据库迁移必须遵循向后兼容的 Expand-Contract，而不是把不可逆 DDL 塞进 pre-upgrade Job。

迁移 Job 要幂等、可重入、带超时和锁，失败时停止后续流量并保留日志；回滚首先考虑应用兼容旧新 schema，必要时执行独立恢复流程，不能假设 `helm rollback` 会反转数据。Hook 创建的资源需要命名与所有权清楚，发布并发时避免两个迁移同时执行；临时数据库凭据通过受控身份引用并限权。

验收在测试环境分别制造 Hook 失败、超时与重复执行，核对发布是否停止、旧应用是否仍可服务、数据是否保持一致。只有应用可以回退且数据迁移向前兼容时，才允许自动继续；否则必须人工审批并安排维护窗口。
### 第 6 课 `【核心必学】` helm lint、template 与 diff：先审渲染结果再进集群
**一句话：helm lint、template 与 diff：先审渲染结果再进集群。**

- Helm 命令的层次是结构化检查、模板渲染、集群 dry-run/差异与真正升级。 `lint` 能发现部分语法和惯例问题，不代表集群语义正确；`template` 生成确定性清单，便于策略检查与审阅；server-side dry-run 或 diff 会结合集群默认值与准入策略，更适合确认变更影响。
- 工具版本和集群版本差异需要记录，不能用一个旧版本输出判断新 API 完全兼容。

```bash
helm lint ./chart
helm template orders ./chart -f environments/staging/values.yaml > rendered.yaml
helm upgrade --install orders ./chart -f environments/staging/values.yaml --dry-run=server
```

这些命令在授权测试环境执行，真实发布仍受 GitOps 审批。渲染输出进入制品或审计归档，检查是否包含 Secret 明文；diff 中特别关注删除、替换、命名空间变化和不可变字段。失败时不要把 `--force` 当常规修复，它可能重建资源并造成数据或连接中断。

验收保存“输入版本、Chart 版本、values、渲染清单、校验和、审核人、集群上下文”证据。排查事故时先比较期望与实际，再决定回滚、禁用自动同步或暂停控制器；只有确认安全后才清理最终器或强制同步。
## 阶段二：入门 Kustomize 与多环境配置（第 7–13 课）

### 第 7 课 `【核心必学】` Kustomize base + overlay：无模板的环境补丁
**一句话：Kustomize base + overlay：无模板的环境补丁。**

- Kustomize 直接读取原生 YAML，通过 base 提供公共资源，再由 overlay 引用 base 并追加补丁、命名空间、名称前缀、标签和注解。 它不执行任意模板语言，适合让基础清单保持合法可读、环境差异集中在 overlay。
- 资源 ID、generator 输出名与引用关系会在渲染时重写，修改 Service、ConfigMap、镜像和标签时要检查关联字段是否同步。

base 应是能独立渲染的稳定基线，不包含具体环境秘密；overlay 按固定环境命名，补齐副本、资源、入口和镜像 digest。多个 base 组合时明确依赖与名称冲突，不要为了复用把所有资源揉成巨型公共层。overlay 不应偷偷复制整份 Deployment 再覆盖，否则基础变更无法传播。

- 验收渲染每个 overlay，并用结构化 diff 检查相对 base 只出现声明过的差异。 检查 namespace、namePrefix、commonLabels 与 selector 是否匹配，避免改标签导致 Service 找不到 Pod。
- Kustomize 没有 Helm 式天然 Hook，迁移、依赖顺序与健康需由 Argo CD sync wave 和策略处理。
### 第 8 课 `【核心必学】` strategic merge、JSON patch 与生成器：补丁精确但不任性
**一句话：补丁精确但不任性。**

- 补丁可表达字段覆盖、删除、数组替换和生成器。 strategic merge 按 Kubernetes 对象结构合并，但数组与 CRD 的合并语义可能不同；JSON patch 精确但易因字段路径变化失效；replace 可能连用户无关修改都覆盖。 补丁越具体越难随上游升级，过于宽松又可能误伤其他对象。
- 优先少量、可解释、与业务差异直接相关的补丁。

- ConfigMap/Secret generator 的 hash、名称引用与触发更新行为要验证；不建议把 Secret 明文放进 overlay，generator 只读取受控来源并输出到集群。 修改镜像用名和 digest 的双重固定，给生成资源加统一标签便于追踪。 补丁删除字段后确认默认值不会让旧配置继续生效。

验收对每个补丁做“作用对象、字段、理由、升级影响”记录，并在新版本上游清单上重跑。若 patch 不再匹配，应失败并阻止发布，而不是静默忽略。策略门禁可检查镜像 digest、资源限制、标签、非 root 与网络安全字段，发现偏离时给出清晰错误和修复入口。
### 第 9 课 `【核心必学】` Helm 与 Kustomize 选型：组合也可以，边界必须清楚
**一句话：Helm 与 Kustomize 选型：组合也可以，边界必须清楚。**

- Helm 强项是发行包、版本依赖、参数与生命周期 Hook；Kustomize 强项是对原生 YAML 做无模板的环境定制与组合。 已有第三方 Chart 时常用 Helm values 打包，再在平台层用 Kustomize 叠加站点标签、策略或附加资源；纯内部多环境 YAML 小组可优先 Kustomize。
- 选型应看团队熟悉度、升级方式、渲染可读性和审计需求，不必为了“更现代”强行二选一。

- 组合时不要让两套机制覆盖同一字段，Helm 输出的模板与最终 Kustomize 补丁要分层记录。 将 Helm 渲染结果通过 inflate/插件接入 Kustomize 会引入额外工具与版本，必须可复现并纳入供应链审查。
- Argo CD 支持原生 Helm 或 Kustomize，选择后要固定渲染路径、值和版本，不要把命令行动态参数藏进控制器。

验收让新成员仅凭仓库 README 渲染清单，并在不接触集群的情况下定位某字段来自哪个层。若必须运行多个脚本或点旧面板才能知道最终值，设计不合格。工具选择也要考虑离岗维护：最少机制、最少隐藏逻辑、最容易回滚，通常比“功能最全”更重要。

*(配图占位 `P-257`：基础模板叠加多环境配置并从密钥保险箱动态注入 Secret 示意图，见页面底部占位卡)*
### 第 10 课 `【核心必学】` 多环境 Git 仓库结构：制品与配置分仓还是同仓
**一句话：常见结构包括应用代码与部署清单同仓、应用仓与平台配置仓分仓、或每环境独立分支。**

- 推荐让主线保持单一可追溯真相，环境目录或 overlay 表达差异，生产通过明确提升提交进入，而不是长期维护自动合并的三个分支。 分支越多，合并冲突、漂移和 cherry-pick 越难审计；紧急回滚应能明确引用上一个已验证提交。


- 应用仓负责源代码、测试、镜像构建和 SBOM/签名；部署仓负责不可变镜像 digest、Helm/Kustomize 配置、Argo Application 和环境策略。 CI 可以构建并提交到测试环境配置仓，但不能直接持有生产集群 kubeconfig；生产同步由 Argo 拉取并经过审批。
- 若规模小，允许同仓但目录和环境权限仍要清晰。

验收模拟两个并行发布：检查提交历史、环境合并与镜像 digest 是否会被旧流水线覆盖。保护分支、必需评审、CODEOWNERS 和合并队列按风险设置，生产配置变更必须有可回滚后向提交。仓库 README 写清目录、所有者、提升步骤、密钥引用与紧急停同步方法。
### 第 11 课 `【核心必学】` 配置提升与不可变制品：同一镜像从 dev 走到 prod
**一句话：配置提升与不可变制品：同一镜像从 dev 走到 prod。**

- 正确提升流程是 CI 构建一次并生成不可变 digest，测试通过后在配置仓把 digest 提升到 staging，再经审批提升到 prod；不要在 prod 重新打同名 tag，也不要允许 CI 直接覆盖生产 values 中的其他字段。
- SBOM、签名和漏洞扫描结果绑定该 digest，提升时继续验证策略，不只是复制字符串。

环境差异用单独文件/overlay 管理，提升 PR 只改镜像引用和经批准的运行参数，diff 应小而可读。数据库迁移与配置开关按兼容顺序发布，先让旧应用能用新 schema，再切换应用，最后在确认后清理旧字段；配置默认值变化也要有灰度。变更窗口内暂停同应用自动提升，避免两条流水线交错。

验收从构建到 prod 保存完整链路：commit、workflow、镜像 digest、SBOM、签名、扫描、测试证据、配置提交、审批和同步结果。任何一环只有“成功”截屏而没有机器可读制品标识，都不足以证明部署的是同一版本。
### 第 12 课 `【核心必学】` Kubernetes Secret 与 Base64：编码不是加密
**一句话：Kubernetes Secret 与 Base64：编码不是加密。**

- Kubernetes Secret 的 YAML `data` 只是 Base64 编码，能够直接解码；`stringData` 会在提交时转换，同样不是秘密保护。
- Secret 存储在 etcd 时是否加密取决于集群 encryption at rest 与 KMS 配置，RBAC（基于角色的权限控制） 控制谁能读取，节点与 Pod 权限决定运行时暴露。 把 Secret YAML 放入 Git 会让任何有仓库/历史/镜像/备份权限的人获得凭据。

- 有限场景可用 Sealed Secrets 或 SOPS 对密文加密后再提交，但要管理解密私钥、集群范围、轮换与提交历史风险；更理想是 External Secrets 从 Vault/KMS/云 Secrets Manager 拉取到集群 Secret，Git 只保存引用与策略。
- 无论哪种方案，应用只读挂载或环境变量仍可能被进程、调试或日志泄露，优先短期凭据与最小权限。

验收扫描整个 Git 历史、当前分支、制品、CI 日志与 Kubernetes Event，确认没有可解码 Secret；测试无权限服务账号不能读取、调试端点不打印秘密。发现泄露时先撤销/轮换凭据和审计使用记录，再清理历史；只删当前文件不代表秘密已安全。
### 第 13 课 `【核心必学】` External Secrets、Vault 与 KMS：引用而非拷贝
**一句话：External Secrets、Vault 与 KMS：引用而非拷贝。**

- External Secrets 类控制器把外部密钥系统中的值同步为 Kubernetes Secret，Git 保存 SecretStore/ExternalSecret 引用、目标键名与刷新策略。
- 它降低明文入 Git 的风险，但 Controller 拥有跨系统读取权限，必须按命名空间与密钥路径最小化，防止一个应用声明读取所有租户秘密。 同步失败时旧值可能继续存在或被删除，需定义行为并监控。

- Vault/KMS 或云 Secrets Manager 负责真源、访问控制、审计与轮换，Kubernetes 只是运行时副本。 使用工作负载身份、短期令牌或云角色，避免把长期主密钥放进集群。
- Git 中的 ExternalSecret 是配置，仍可被恶意 PR 修改；策略引擎要限制允许的路径、目标名和租户范围，并防止把密钥投射到管理员命名空间。

验收模拟权限拒绝、密钥轮换、真源不可用和同步恢复，确认应用不拿到越权值、告警及时、旧 Secret 清理有记录、Pod 更新方式合理。日志只输出引用和错误类别，不打印密钥值；任何调试导出必须脱敏并受限。Sealed/SOPS 可作为离线或小集群替代，但同样需要私钥分离、轮换和恢复演练。
## 阶段三：进阶 Argo CD、同步与漂移治理（第 14–19 课）

### 第 14 课 `【核心必学】` Argo CD 架构：Application、Project 与集群连接
**一句话：Argo CD 架构：Application、Project 与集群连接。**

- Argo CD 用 Application 描述来源仓库/路径/修订、目标集群/命名空间和同步策略，控制器拉取清单、比较 live 与 desired state、展示健康与同步状态，再按策略同步。
- Repo Server 渲染 Helm/Kustomize/Plain YAML，Application Controller 协调，API/UI 提供查询与操作。 它把“部署了什么”变成可审计的声明，但不会自动保证源码安全、密钥安全或团队权限正确。

- 仓库凭据与集群凭据是高价值资产，应使用最小只读/目标命名空间权限、短期或受管身份，并按环境隔离。 Argo Project 限制可使用的仓库、集群、命名空间和资源类型；不要让所有开发者共用一个拥有 cluster-admin 的 Application。
- 目标集群上下文必须命名清楚，防止错误同步到生产；UI 的删除与 prune 操作需要权限与确认。

验收追踪一个提交从 Git 到 Application、渲染 revision、sync result 与 Kubernetes 资源的链路。记录 Argo 自身高可用、备份、升级和不可用时的恢复方案；控制器失联不应阻塞现有业务，但会让新变更无法发布，监控必须能发现。
### 第 15 课 `【核心必学】` Application 同步：自动、手动与 pruning 边界
**一句话：Application 同步：自动、手动与 pruning 边界。**

- 同步把期望清单应用到集群，可自动或手动，并可启用 prune/self-heal。 自动同步适合低风险和明确治理的环境，生产常采用自动检测、人工批准或受策略约束的自动同步。
- Prune 会删除不再存在于 Git 且仍被 Application 管理的资源，若所有权标签/注解不正确，可能不删或误删；保留策略与 Finalizer 要先审查。

- 同步选项中的 Replace、Server-Side Apply、CreateNamespace、PruneLast 等会改变行为，必须结合 Kubernetes API 与版本测试。 删除命名空间可能级联删除数据卷、PVC、负载均衡和审计资源，不能因为 Git diff 显示少了一个文件就自动 prune。
- 受保护资源可加注解与策略门禁，关键有状态资源需要单独变更与备份确认。

- 验收在测试集群删除一个 ConfigMap、一个 Deployment 与一个 PVC，观察 prune 行为、OwnerReference、Finalizer 和业务影响；确认只删该删资源。 紧急情况下先暂停自动同步、保留 live 状态和日志，再回滚提交或禁 prune，不能用强制同步清理掩盖根因。
### 第 16 课 `【核心必学】` Sync Wave、健康检查与资源依赖
  - Sync Wave 为资源定义相对顺序，注释中的 wave 数值越小越先处理；它只影响同步阶段，不等于完整的事务或启动顺序。 数据库迁移、CRD、Namespace、Secret 引用和应用部署要按依赖分层，但真正健康由健康检查、重试与就绪探针保证。 所有资源放同一 wave 或随意跳跃会让部署偶发失败。

- Argo 的健康状态可来自内置检查或自定义 Lua/策略；对 Job、Rollout、CRD、外部 Secret 需要验证其“健康”不代表服务真的可用。 Wave 卡住时保留事件与资源状态，区分 Pending、Progressing、Degraded 和 Suspended。
- 超时与重试只应有上限，不能无限重跑带来重复迁移。

验收用自定义资源与 Job 构造多波次发布，故意让第二波失败，确认后续停止、已建资源状态清楚、回滚步骤可执行。同步成功不是发布成功的唯一证据，还要有端到端烟雾测试与指标；数据库迁移要独立保证可重入和兼容。

### 第 17 课 `【核心必学】` 漂移检测、自动修复与生产人工审批
**一句话：漂移检测、自动修复与生产人工审批。**

- 漂移是 live state 与 Git desired state 不一致，可能来自人手 kubectl、控制器默认化、其他 operator 写入或被攻击篡改。
- Argo 对比会显示 OutOfSync，但有些差异是 API 默认值或合法控制器行为；应通过 ignoreDifferences 或合理字段归一化处理，而不是把所有差异都自动覆盖。 每次忽略字段都要说明原因和范围。

生产自动修复能快速回归期望，也可能与紧急人工修复、维护任务或 operator 发生冲突。建议按环境与资源类型选择：无状态基础资源可自动，数据库/PVC/关键命名空间人工审批，紧急期间可暂停并记录。任何人工 kubectl 修复都应尽快回写 Git，禁止长期形成“Git 是假真相”。

验收模拟外部改副本数、改标签、改 Secret 引用和改 CRD 字段，观察 diff、修复策略和审批。告警要能指出哪类资源发生未授权漂移，审计记录保留操作者/时间/上下文。自愈失败时不得无限循环，需暴露错误并通知 owner。
### 第 18 课 `【进阶精通】` App-of-Apps：用应用管理应用，但别制造递归黑洞
**一句话：App-of-Apps：用应用管理应用，但别制造递归黑洞。**

- App-of-Apps 让一个 Argo Application 管理一组子 Application，实现按目录编排多个服务与环境。 它适合平台初始化、集群级 addon 和分环境应用集合；风险是根应用权限过大、子应用循环引用、错误 prune 整个团队、删除父对象级联影响子对象。
- 层级应有限且所有权清晰，父应用只管理 Application 声明，不直接管理业务资源。

- 子 Application 的目标项目、仓库、命名空间和同步策略都要显式；为生产创建单独根应用与审批，不让测试变更顺带覆盖 prod。 删除父应用前检查子对象是否带 OwnerReference 和 finalizer，必要时先暂停并逐一解除所有权。 监控根应用与子应用同步状态，防止根应用显示健康但子应用大面积失败。

验收在一个边界清楚的测试集群上新增、更新和删除一个子应用，确认资源、所有权与审计符合预期。排查时从业务资源反查 Application、父应用、Git commit，确保链路唯一；若出现多个控制器同时管理同一资源，先解决所有权冲突再发布。
### 第 19 课 `【进阶精通】` ApplicationSet：多集群与多租户生成器治理
**一句话：ApplicationSet：多集群与多租户生成器治理。**

- ApplicationSet 用生成器从集群、Git 目录、Pull Request 或其他数据源批量生成 Application。 它显著减少重复 YAML，但每个生成器的输入就是影响面：一个错误列表或标签可能创建/删除大量应用。
- 模板中的 cluster、path、namespace、project 与 values 必须受控，禁止把外部自由文本直接拼成目标上下文或文件路径。

- 多集群推广按环境分组并限制生成器范围，生产集群标签和凭证要有审批；PR Generator 适合预览环境，但要清理过期 Preview 并防止 fork PR 获得集群/仓库凭据。 ApplicationSet 的删除策略与保留 finalizer 要验证，防止生成器重算后误删仍在使用资源。
- 生成结果应可 dry-run 与审阅，不只根据 UI 数量相信。

验收增加一个假租户和错误路径，确认策略拒绝越界命名空间；模拟生成器数据源短时不可用，观察是否保留现有 Application 而非误删。模板变更是高影响配置，需文档、回滚和分阶段发布，生产生成器最好由平台团队拥有，租户只改自己的受限参数。
## 阶段四：深入渐进发布、供应链与团队边界（第 20–26 课）

### 第 20 课 `【进阶精通】` Argo Rollouts 金丝雀：按真实指标逐步放大
**一句话：Argo Rollouts 金丝雀：按真实指标逐步放大。**

- 金丝雀把少量流量导向新版本，观察错误率和延迟后逐步扩大。 Argo Rollouts 用 Rollout 资源替代 Deployment，定义 steps、pause、setWeight 和 analysis；需要流量管理器或兼容 Service/Ingress 才能精确分流。
- 即使副本比例可设，流量分布仍受 Service、连接复用和入口缓存影响，必须实测而不是假设 10% Pod 等于 10% 用户。

发布前设基线、观察窗口、成功指标和自动回滚条件，setCanaryScale 等字段与 replicas 相互影响。数据库兼容、缓存格式、消息协议变化要有跨版本兼容期，否则“只切 5%”也可能造成不可逆数据问题。暂停点既允许自动分析，也可人工审批；生产权限和审批记录要清楚。

验收构造错误率高、延迟高、指标缺失和全部正常四种情形，确认自动回滚、暂停、继续与恢复行为。指标缺失不能默认成功；发布控制器故障时保留旧版本服务并告警，不自动把风险扩大。
### 第 21 课 `【进阶精通】` 蓝绿发布：两套环境与瞬间切换的代价
蓝绿同时保留旧版和新版，完整验证后把流量从蓝切到绿，故障时可快速切回。它适合需要整体验证、数据库兼容或会话可重建的服务，但需要双倍容量、镜像/配置/证书一致与环境数据隔离。切换不是零成本：长连接、缓存、定时任务、队列消费者与外部回调可能同时运行两版本，必须处理重复处理和兼容性。

蓝绿环境通过标签、Service selector、Ingress 或网关路由控制；切换规则必须原子并验证端点，不要让一半流量落在无 ready 的新环境。旧环境保留期间不能持续消费新队列导致重复副作用，定时任务要么只在一个版本启用，要么有分布式锁。回切前确认旧版本仍兼容新写入数据。

验收在测试环境做完整切换与回切，记录用户错误、长连接断开、缓存命中、队列重试与数据库兼容。演练一个坏版本和单环境容量不足的故障，验证暂停切换不会影响旧版本；清理旧环境前等待观察窗并保留回滚所需制品。

### 第 22 课 `【进阶精通】` Analysis 自动分析：指标、日志与人工判断的统一
AnalysisTemplate 定义查询、成功条件、频率、失败限制与参数，Argo Rollouts 在发布步骤中运行分析。指标要来自稳定后端并明确成功/失败/无数据语义，查询窗口至少覆盖采集延迟；不能在每次样本抖动时立刻推进或回滚。日志证据可补充错误族，但先脱敏并避免高成本大范围扫描。

人工审批用于需要业务验证或低样本量的场景，要写检查项、准入人和超时行为。自动分析适合有稳定 SLI 的服务，但不应把“仪表返回 0”当成健康；无数据、查询失败和权限错误都应失败或暂停。发布与分析配置进入 Git 和审计，参数变化不能偷偷放宽阈值。

验收回放正常、持续错误、短时毛刺和查询缺失四类时间序列，核对分析样本数、失败限制与实际动作。发布后如果发现阈值不合适，先暂停并评审，不直接在 UI 上调数字逃避门禁。分析结果要记录到可查询存储，便于复盘自动回滚原因。

### 第 23 课 `【核心必学】` 不可变镜像与 Digest：Tag 是标签，不是身份
- 镜像 tag 可被覆盖，同一 `v1.2.3` 在不同时间可能指向不同内容；digest 由内容计算，才能固定身份。 CI 应构建一次、推送、记录 digest，配置仓用 digest 或受信任准入策略把 tag 解析并固定。
- 不要在生产运行时再次拉取 `latest` 或依赖可写 tag，也不要让两个流水线并行构建后互相覆盖。

镜像仓库要限制写入角色、启用不可变标签（若环境支持）、保留策略和复制，删除前检查所有环境引用。节点拉取需最小凭据或短期身份，镜像内容签名/SBOM 与 digest 绑定。GitOps diff 显示 digest 变化时，审阅者要能查看来源 commit 与安全证据。

验收停止镜像仓库访问，确认已预拉取/缓存策略和回滚镜像仍可用；用同一 tag 推送不同 digest 的测试证明系统会拒绝或告警。任何“只改了 tag”的生产提升都不算可复现发布。

### 第 24 课 `【进阶精通】` SBOM、Trivy 与签名：供应链门禁不是扫描一次
SBOM 描述制品包含的组件与依赖，漏洞扫描基于 SBOM/镜像层给出风险，签名与证明把制品 digest 与来源、构建环境、策略绑定。门禁应在构建后与准入前都验证：新漏洞公开后旧镜像可能变得不合格，需要重新评估并可阻止新部署。扫描结果要有严重度策略、豁免到期、负责人和修复路径。

供应链工具本身也会引入依赖、缓存投毒和权限风险。固定动作/工具版本和来源，最小化 CI Token，保护签名私钥，构建环境隔离；不要用 `curl | sh` 将远程脚本直接执行到生产凭据环境。签名通过只证明谁签过，不证明代码无漏洞；SBOM 也不自动等于安全，仍需结合运行时和网络最小权限。

验收拒绝一个未签名、digest 不匹配或含阻断漏洞的测试镜像，并证明干净镜像能按同一路径发布。豁免要记录理由和到期，过期自动恢复阻断；漏洞数据源不可用时采用明确 fail-closed 或经审批的临时例外，不静默跳过。

### 第 25 课 `【进阶精通】` CI 与 GitOps 的安全边界：构建与部署分离
- CI 的职责是测试、构建、生成 SBOM/签名、扫描并把不可变结果写入受控仓库或配置 PR；GitOps 控制器负责在集群内拉取并协调。 生产集群不应信任任意 CI 工作流的 `kubectl apply`，也不应把生产 kubeconfig 长期放进 CI。 CI 与控制器各自使用最小身份，跨系统通过短期令牌或角色信任。

代码仓到部署仓的提交要带可追溯元数据，但不要自动把不受信任 PR 的任意内容提升到 prod。PR 触发的工作流权限要最小，防止 fork 或 issue 内容注入命令。配置仓的 CODEOWNERS、必需检查、合并队列与生产审批按环境分层；紧急通道有明确记录并在事后补正常评审。

验收从恶意测试 PR 尝试注入环境变量、改 images 路径、读取生产 Secret，确认权限和策略阻止。构建日志不得输出 Token/私钥；失败构建不能留下可被误提升的半成品。每个生产部署保留构建任务、制品 digest、策略判定与同步审计。

### 第 26 课 `【进阶精通】` Argo RBAC、Project 与审计：谁能改哪里
**一句话：Argo RBAC、Project 与审计：谁能改哪里。**

- Argo Project 限制允许的源仓库、目标集群、Destination namespace 和资源种类，结合 SSO/角色组控制谁可查看、同步、删除、创建 Application。 不要把“读过一次密码”当成全局授权；UI、API、CLI 与自动化令牌都要走同一身份和审计。
- 生产项目与测试项目分开，跨项目引用需明确审批。

- 仓库凭据只读且尽量限制单仓库，集群凭据绑定目标命名空间角色，避免所有控制器一台密钥通吃。 审计记录谁在何时同步哪个 revision、操作了哪个资源、是否绕过自动策略；Argo 自身管理员账号与配置备份也要保护。 RBAC 变更先用负向测试确认越权被拒，防止默认角色悄悄授予 cluster-admin。

验收让测试用户尝试读取其他项目应用、同步到禁止 namespace、删除 PVC 和创建 cluster-scoped 资源，确认全部拒绝并留下审计事件。权限太大时先收回再修复，不依靠 UI 隐藏按钮当安全边界。
## 阶段五：精通多集群交付与事故回滚（第 27–28 课）

### 第 27 课 `【进阶精通】` 多集群与灾备：GitOps 能重建什么，不能重建什么
GitOps 可以快速重建集群内声明资源，但外部账户、DNS、证书、云网络、数据库数据与密钥不自动包含在内。灾备必须把基础设施代码、集群配置、应用清单、外部依赖、数据备份和恢复演练统一切分。备用集群若只同步同一份 Git，仍需验证镜像可拉取、密钥可读取、存储可挂载和容量足够。

- 多集群应用管理通过 ApplicationSet 按集群生成，但生产发布要防一次性在所有区域同时变更。 采用批次与波浪，先低风险区域，再按指标推进；集群备份本身要能恢复 Argo Application 与命名空间。
- 若主 Git 或控制器不可用，预先准备本地只读缓存/受控应急路径，但任何绕过 Git 的修复都要回写并审计。

验收在隔离测试集群从空环境恢复一个应用栈，记录从备份/仓库到可服务的每一步、时长与缺失配置。还要模拟控制器崩溃、Git 不可达和错误 prune，确保业务不被控制器故障直接打垮，恢复后 drift 能收敛。

### 第 28 课 `【求职考证】` 毕业演练：从提交到可逆生产发布
**一句话：毕业演练：从提交到可逆生产发布。**

- 用一个自建示例服务完成完整链路：代码仓 CI 构建并输出 digest、SBOM 与扫描结果；部署仓提供 base/环境 overlay 或 Chart/values，密钥由 External Secrets 引用外部真源；Argo Project 限制权限，Application 同步到自有测试集群，Rollouts 做金丝雀分析与回滚；所有日志和 Event 脱敏，RBAC 做正负向验证。

演练三个故障：错误镜像被策略阻止、配置错误导致健康检查失败、指标缺失使发布暂停。每个故障都保存 Git commit、渲染清单、diff、同步事件、分析结果、停止或回滚路径与恢复证据。再模拟人工修改集群产生 drift，确认控制器按策略修复并把正规定义回写 Git，而不是长期失控。

- 验收从空命名空间重复一次发布，使用同一组镜像 digest 依次进入隔离的 dev、staging 与 prod，每次环境提升只更新配置引用而不重新构建不同内容。
- 记录提交、渲染清单、Argo CD 同步修订、资源健康、用户指标与审批者，并故意制造一次配置漂移和一次坏镜像；能否重建、解释差异并安全回退，比页面曾打开成功更有证明力。

- 最终自检覆盖五阶：原则、Helm/Kustomize、密钥、Argo 同步、Rollout、供应链、权限和灾备。 面试回答围绕一个可验证发布闭环：如何保证同一制品、如何阻止秘密入 Git、如何发现漂移、如何限制爆炸半径、如何回滚数据与应用。 能坦诚说明未演练项和外部依赖的人，比宣称“全自动零风险”的人更可信。
#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：在本地 kind 集群交付一个可校验、可差异预览、坏版本能自动回滚的 Helm + Argo CD 发布。

**Lv1｜零基础最小版（10 分钟跑通）**

最低版本：`Helm 3.14+`、`kubectl 1.30+`、`kind 0.23+`（Windows 建议 WSL2 Ubuntu 24.04）。

建目录（exact 命令）：

```bash
mkdir -p gitops-lab && cd gitops-lab
```

完整代码 `helm_min.sh`：生成最小 Chart、执行 lint 并渲染清单。

```bash
#!/usr/bin/env bash
set -euo pipefail

chart="web"
mkdir -p "$chart/templates"

# Helm 通过 Chart.yaml 识别包名与版本，避免发布物无版本
cat > "$chart/Chart.yaml" <<'YAML'
apiVersion: v2
name: web
version: 0.1.0
appVersion: "1.0.0"
type: application
YAML

# 镜像 tag 只作为可替换参数，生产应传不可变 tag 或 digest
cat > "$chart/values.yaml" <<'YAML'
replicaCount: 2
image:
  repository: nginxinc/nginx-unprivileged
  tag: "1.27"
containerPort: 8080
YAML

cat > "$chart/templates/deployment.yaml" <<'YAML'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ .Release.Name }}
spec:
  replicas: {{ .Values.replicaCount }}
  selector:
    matchLabels:
      app: {{ .Release.Name }}
  template:
    metadata:
      labels:
        app: {{ .Release.Name }}
    spec:
      containers:
        - name: web
          image: "{{ .Values.image.repository }}:{{ .Values.image.tag }}"
          ports:
            - containerPort: {{ .Values.containerPort }}
YAML

# lint 先拦住模板与 values 拼写错误，template 输出最终清单
helm lint "$chart"
helm template demo "$chart" --set image.tag=1.0.0
```

运行命令与预期输出：

```bash
chmod +x helm_min.sh && bash helm_min.sh
```

```text
==> Linting web
1 chart(s) linted, 0 chart(s) failed
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: demo
spec:
  replicas: 2
```

真实报错：把 `values.yaml` 的 `image` 误写成 `images` 后出现 `Error: template: web/templates/deployment.yaml: executing "web/templates/deployment.yaml" at <.Values.image.tag>: nil pointer evaluating interface {}.tag`（行号随模板变化）。修法：把 values 键名恢复为 `image`，并确保模板路径 `.Values.image.tag` 与它一致。

**Lv2｜进阶升级（正规大厂目录结构）**

Lv2 需额外安装 `kubeconform` 与 Argo CD CLI，并连接本地 kind 集群。

```text
gitops-platform/
├── charts/web/                # Chart.yaml、values.yaml、templates/
├── env/{dev,staging,prod}.yaml # 环境参数，禁止提交密钥
├── argocd/apps/web.yaml       # Application 固定 Git 修订与目标集群
├── argocd/projects/           # AppProject 与最小权限边界
├── .github/workflows/ci.yml   # 渲染、策略校验与镜像摘要门禁
└── docs/runbook.md            # 发布、回滚与事故演练记录
```

关键增量 `deploy_gate.sh`：渲染、严格校验、生产差异确认、带超时的同步与回滚。

```bash
#!/usr/bin/env bash
set -euo pipefail

app="${1:?用法: ./deploy_gate.sh web staging}"
env="${2:-staging}"
: "${IMG_REPO:?请设置镜像仓库}"
: "${IMG_TAG:?请设置不可变 tag 或 digest}"

# 1) 先在本地渲染，任何模板错误都不能进入集群
helm lint charts/web
helm template "$app" charts/web -f "env/${env}.yaml" \
  --set "image.repository=${IMG_REPO}" \
  --set "image.tag=${IMG_TAG}" > rendered.yaml
kubeconform -strict -summary rendered.yaml
echo "PLAN ${app} ${env} rendered=ok"

# 2) 生产发布先看实时差异；不启用自动 prune，避免误删资源
if [[ "$env" == "prod" ]]; then
  argocd app diff "$app" --refresh
  argocd app sync "$app" --prune=false --timeout 180
  argocd app wait "$app" --sync --health --timeout 180
fi
```

预期输出：

```text
1 chart(s) linted, 0 chart(s) failed
PLAN web staging rendered=ok
```

**Lv3｜准上线加固（Production Readiness Gate）**

- **密钥隔离**：Git 只放 Sealed Secrets、External Secrets 引用或 `REPLACE_WITH_*` 示例；`.env`、TLS 私钥、拉镜像凭据加入 `.gitignore`，运行权限由集群 Secret 注入。
- **可观测与健康**：Deployment 配 readiness/liveness/startupProbe；容器日志输出 JSON，统一 `app`、`env`、`revision`、`trace_id` 字段，令牌与 Cookie 脱敏。
- **稳定性与停机**：镜像用不可变 digest；配置 `terminationGracePeriodSeconds`、`preStop`、滚动 `maxUnavailable=0`；Argo sync 带超时并保持幂等，AnalysisRun 失败自动回滚。
- **安全边界**：AppProject 限制仓库、集群与 namespace，RBAC 禁止长期 `cluster-admin`；Pod 使用 Restricted 基线、默认拒绝 NetworkPolicy、只读根文件系统。
- **CI 与回滚**：流水线执行 `helm lint`、`helm template`、`kubeconform`、镜像签名与 SBOM 检查；生产人工 sync，回滚用 Git 回退修订并保留旧 digest。
- **验收**：①连续 3 次渲染同一提交输出摘要一致，且非法 YAML 在 CI 被拦截；②模拟坏镜像后 2 分钟内 OutOfSync 归零并回滚到上一健康 digest。
- **简历**：示例写法（按演练日志替换数值）：用 Helm + Argo CD 管理 12 个 K8s 资源，3 套环境漂移归零，坏版本平均 2 分钟内自动回滚。

## 附录 A：Helm / Kustomize / Argo CD 命令速查

| 任务 | 命令 | 重要检查 |
| --- | --- | --- |
| Chart 检查 | `helm lint ./chart` | 只做静态检查 |
| 本地渲染 | `helm template rel ./chart -f values.yaml` | 审阅输出与秘密 |
| 服务端演练 | `helm upgrade --install ... --dry-run=server` | 版本、权限、集群上下文 |
| Kustomize 渲染 | `kubectl kustomize overlays/prod` | diff、namespace、selector |
| 应用查询 | `argocd app get APP` | source、revision、health |
| 差异查看 | `argocd app diff APP` | 未知字段、prune |
| 暂停同步 | 修改 Application/Hook 或 UI 受控操作 | 记录原因与回滚 |
| Rollout 状态 | `kubectl argo rollouts get rollout NAME -n NS` | step、analysis、pause |

- 官方入口：Helm <https://helm.sh/docs/>，Kustomize <https://kubectl.docs.kubernetes.io/guides/introduction/kustomize/>，Argo CD <https://argo-cd.readthedocs.io/>，Argo Rollouts <https://argo-rollouts.readthedocs.io/>，External Secrets <https://external-secrets.io/latest/>。

### 附录：速查表与自查清单（合并）

#### 附录 B：14 道离线自测

<details>
<summary>1. GitOps 的 Pull 模式为什么减少 CI 持有生产凭据？</summary>
集群内控制器主动拉取并同步，CI 只写受控制品与配置，不必长期持有生产 kubeconfig。
</details>
<details>
<summary>2. Chart 版本和镜像 tag 是一回事吗？</summary>
不是，Chart 版本描述包；镜像 tag 可变，生产应固定 digest。
</details>
<details>
<summary>3. values 和 Set 覆盖为什么要检查最终渲染？</summary>
合并顺序与默认值可能改变结果，最终清单才是部署契约。
</details>
<details>
<summary>4. Helm rollback 能回滚数据库迁移吗？</summary>
不能，数据库必须另做备份恢复与 Expand-Contract 兼容设计。
</details>
<details>
<summary>5. Kustomize overlay 应保存生产明文 Secret 吗？</summary>
不应保存，overlay 只存引用或受控密文，真源由密钥系统管理。
</details>
<details>
<summary>6. 为什么 base 不应重复完整 Deployment？</summary>
会让上游变更无法传播，环境差异应集中为精确补丁。
</details>
<details>
<summary>7. Helm 与 Kustomize 组合最大的风险是什么？</summary>
同一字段被两套机制覆盖，最终值难追溯，必须明确渲染边界。
</details>
<details>
<summary>8. 为什么不要长期维护 dev/staging/prod 三个漂移分支？</summary>
合并与回滚难以审计，容易用旧流水线覆盖新环境。
</details>
<details>
<summary>9. Secret 的 Base64 是加密吗？</summary>
不是，只是编码，能直接解码。
</details>
<details>
<summary>10. ApplicationSet 为什么必须限制生成器输入？</summary>
错误数据可能批量创建应用，甚至覆盖/删除多个集群资源。
</details>
<details>
<summary>11. Sync Wave 能保证服务启动成功吗？</summary>
不能，它只控制同步顺序，仍需要探针、重试和端到端验证。
</details>
<details>
<summary>12. Auto-sync + prune 最危险的是什么？</summary>
可能删除 Git 中消失但仍被管理的资源，尤其是 PVC/命名空间；需权限与保护策略。
</details>
<details>
<summary>13. 金丝雀为什么不能只看副本比例？</summary>
真实流量受 Service、连接复用和缓存影响，要按请求指标验证。
</details>
<details>
<summary>14. GitOps 能恢复数据库数据吗？</summary>
不能，Git 保存声明状态，数据恢复依赖备份、复制与演练。
</details>

#### 附录 C：28 个交付演练与核对题

1. **Pull 与 Push 对照**：画出 CI 构建、配置仓和集群控制器的权限边界，说明为何生产不必把 kubeconfig 交给 CI。模拟控制器失联和 CI 失联分别对发布、现有业务与漂移修复的影响，设计独立告警和恢复步骤。
2. **Chart 审阅**：逐项检查 Chart.yaml、templates、values 与依赖输出，确认 apiVersion、镜像引用、命名空间和标签无隐藏默认值。把渲染清单交给未见源码者复述每个对象用途，不能解释的配置先删除或补说明。
3. **模板边界输入**：用空值、错误类型、超长字符串和嵌套数组测试 values，要求渲染明确失败或得到安全结果。确认日志不打印秘密，随机值和外部查询被移除，同一 commit 可得到稳定清单。
4. **三环境差异单**：渲染 dev、staging、prod，列出每个字段差异并标明原因、负责人和审批。发现同一字段被多个 values 重复覆盖时收敛成唯一来源，生产域名、资源与副本不得藏在默认值里。
5. **Hook 失败演练**：让迁移 Job 在测试环境失败或超时，核对应用是否停止升级、旧版本是否仍能服务、重复执行是否幂等。明确 Helm rollback 不撤销数据库，回滚必须走兼容或独立恢复。
6. **渲染证据包**：保存 Helm lint、template、server dry-run/diff 的版本与输出，校验输出不含密码。比较集群默认化与真实字段差异，对 `--force` 场景单独审批，拒绝把强制重建作为常规修复。
7. **Kustomize 组合**：构建 base 与两个 overlay，检查 namespace、namePrefix、labels、selector 和 ConfigMap 引用是否同步。删掉环境中重复的整份 Deployment，只保留精确补丁，并验证上游变更能够自然传播。
8. **精确补丁回归**：分别用 strategic merge 与 JSON patch 修改列表、删除字段和替换镜像，核对 CRD 与内置资源的差异。上游升级后故意移除一个字段，确认补丁失败会阻止发布而不是静默失效。
9. **工具边界说明**：为 Helm 与 Kustomize 组合画渲染流水线，标出每层负责字段，禁止同一字段双重覆盖。把渲染所需工具、版本和值写进 README，验证离线与 CI 环境生成同一结果。
10. **仓库结构审计**：检查分支保护、CODEOWNERS、环境目录和制品提升路径，模拟并行流水线试图覆盖 prod digest。确认权限按环境分离，任何旧提交都不能悄悄回写新配置。
11. **提升证据链**：从一个镜像 digest 追踪到代码提交、构建日志、SBOM、扫描、测试、配置 PR、审批与同步结果。故意制造 prod 重建同名 tag，验证策略阻止或告警，证明提升的是同一不可变制品。
12. **Secret 历史扫描**：扫描当前分支、全部历史、制品、CI 日志和 Kubernetes Event，确认没有可解码凭据。放入一个假 Token 验证扫描能拦截，随后按泄露流程撤销、轮换和清理，不只删除最新文件。
13. **External Secrets 负向测试**：让测试应用申请越界密钥路径、错误租户和不存在键，确认权限拒绝、错误不泄露值、同步失败可观测。模拟真源不可用与恢复，明确旧 Secret 保留还是删除及对应用的影响。
14. **Application 权限**：用一个限定 Project 的 Application 尝试同步到未授权 namespace、创建集群资源或删除 PVC，确认策略阻止并留下审计。核对仓库与集群凭据最小权限，不能所有项目共用 cluster-admin。
15. **prune 安全演练**：在隔离集群删除 ConfigMap、Deployment 与 PVC 声明，观察实际 prune、Finalizer 与依赖级联。关键资源启用保留或人工审批，紧急时先暂停同步与自动修复，再回滚提交或恢复备份。
16. **Wave 依赖**：让迁移 Job 在第二波失败，确认后续应用不继续、旧服务可用、重复重试受控。为 Job 与 CRD 健康补充端到端检查，Sync Wave 只是顺序，不代替幂等和就绪探针。
17. **漂移归因**：手动修改副本、标签、Secret 引用与 CRD，比较 Argo diff 和修复动作。逐个判断是恶意/误操作、API 默认化还是合法 operator，只对明确字段设置 ignore，保留原因与范围。
18. **App-of-Apps 所有权**：新增、更新、删除一个测试子应用，确认父应用只管理 Application、没有循环引用和多重控制。删除父对象前备份必要声明，防止错误 prune 整个团队资源。
19. **ApplicationSet 越界**：输入伪造集群名、路径穿越字符、未授权 namespace 与错误租户标签，确认模板校验和策略拒绝。模拟生成器数据源不可用，确认不会误删现有应用，生产生成器变更按高风险管理。
20. **金丝雀分流**：用真实入口负载测试 5%、25%、50% 步骤，记录实际流量分布而非只看 Pod 比例。注入错误、延迟、指标缺失和正常四种情形，确认缺失不默认成功且坏版本自动回滚。
21. **蓝绿数据兼容**：切换两套环境时同时运行队列消费者、定时任务和长连接，检查重复副作用与连接中断。确认旧版本能容忍新 schema 后再回切，清理旧环境前等待观察窗并保留镜像。
22. **Analysis 回放**：为 AnalysisTemplate 准备正常、短毛刺、持续错误与查询失败四段数据，核对样本数、失败限制、暂停和回滚。查询失败必须显式处理，不能把零结果当健康；审批项写明检查内容和超时。
23. **Digest 固定**：用测试镜像仓库推送两个不同 digest 却同 tag 的镜像，确认准入或流水线检测并阻止。检查已有环境、滚动升级与回滚都引用 digest，节点凭据与仓库删除策略不会误删仍在使用的制品。
24. **供应链门禁**：构造未签名、digest 不匹配、含阻断漏洞和干净镜像四条路径，记录策略判定。为漏洞豁免设置负责人与到期，模拟漏洞源不可用时采用明确审批而不是静默放行。
25. **CI 越权测试**：在测试 PR 尝试读取生产 Secret、改写镜像仓库、注入命令和直接访问集群，确认最小权限阻止。构建失败不得留下可被提升的模糊产物，生产部署能追溯到具体工作流与证据。
26. **RBAC 负向测试**：分别用只读、开发、发布和管理员账号查询其他项目、同步禁用 namespace、删除 PVC 和读取 Secret。所有越权都应拒绝并产生审计事件，不依赖 UI 隐藏按钮。
27. **从空集群恢复**：在隔离环境用 Git、备份与密钥真源重建一个应用栈，记录缺失的云资源、证书、DNS、数据与容量。演练 Git/控制器不可用时业务继续与恢复后收敛，任何应急手工修复必须回写 Git。
28. **毕业回滚答辩**：依次注入坏镜像、配置错误、指标缺失与人工漂移，展示策略拒绝、发布暂停、自动回滚和审计证据。由同伴只读 Git、事件和 Runbook 复述当前真相、下一步和回滚边界，补上无法复现的环节。

#### 附录 D：发布前检查、故障决策树与交接模板

#### R3 定向补强 · gitops-argocd-helm-k8s-delivery

##### 反适用边界：什么时候不要用
- 集群只跑一个手工管理的小服务改用受版本控制的部署脚本更简单；GitOps 不会让 YAML 自动安全。 生产环境不能因自动同步就接受任意分支，改用受保护主干、PR 审查和环境规则。 秘密文件不直接提交明文 Git，改为外部秘密引用与受控密钥系统；配置仓库也不是数据库备份。
- Helm 模板无法替代 Kubernetes 策略验证，`helm template` 成功只表示渲染。 自动修复漂移也可能把一次人工应急变更覆盖掉，应设冻结窗口和可追踪例外。

##### 官方工具清单
- **Argo CD 官方 CLI/UI/`app diff`**：观察期望与实时对象、同步波次和健康；只读账号用于排查。
- **Helm 官方 lint/template/package**：检查渲染结果与依赖锁，Chart 版本可追溯；不要把未审查输出直接 apply。
- **Kustomize 官方文档**：用 overlay 管环境差异，避免复制整份基础 YAML。
- **Kubeconform/kubeval 维护版本与 OPA/Gatekeeper 官方策略**：校验 schema 和团队规则；工具维护状态按各自官方说明确认。

##### 结构图解：提交到收敛
```text
┌──────────────────────────┐
│ 配置 PR → 校验/人审/合入 │
│          │               │
│          ▼               │
│ Argo 比较期望与实时状态   │
│          │               │
│          ▼               │
│ 波次同步 → 健康评估       │
│          │               │
│          ▼               │
│ 失败停同步→回滚/告警      │
└──────────────────────────┘
```

##### 最小实践闭环：只有一个服务的晋级
- 在本地 kind 集群用一个 Chart 部署到 dev 与 staging，镜像必须用摘要。 先提交错误 readiness 使同步后不健康，修正 PR 再晋级到下一环境；故意手改副本数展示漂移。
- 完成证据包括期望 vs 实际 diff、同步波次、健康失败自动状态、冻结/例外、回滚旧版本后的摘要一致和秘密未出现在 Git/Argo 日志；若集群不可用，只提交可审渲染清单和演练计划，清楚标注未运行。

### 1. 发布前十分钟检查

- 先确认目标集群、namespace、Application/Project 与 Git revision，不能用终端当前上下文代替人工确认。
- 读取渲染后的清单，重点看镜像 digest、资源请求限制、探针、Service selector、Ingress/Gateway 主机名、Secret 引用、存储声明、RBAC 和命名空间。

再比较 live diff，任何删除、替换、 prune 与 cluster-scoped 资源都单独标记，说明原因、数据影响和恢复方式。若 diff 中出现无法解释的字段或秘密值，立即停止发布。

- 确认变更窗口、审批人、发布 owner、观察指标、停止阈值和回滚命令。 回滚必须包括应用、配置、流量与数据四部分：应用回滚到上一 digest，配置回滚到兼容值，流量按入口逐步切回，数据库只有在兼容或恢复预案下处理。 检查旧镜像仍可拉取、证书有效、容量足够、备份可恢复、密钥未过期。
- 发布前不要靠临时提高权限或关闭策略来“先上线”，那会把可逆问题变成安全事故。

### 2. 同步不成功时先分哪一层

- 看到 OutOfSync 或 Degraded，先区分是 Git 中没有变更、渲染失败、控制器不能读取仓库、目标集群认证失败、准入策略拒绝，还是资源已经创建但健康检查未过。
- 查看 Application 的 source revision 与 render error，再查看 sync result 和 Kubernetes Event；不要一上来点强制同步。

渲染失败多是 values、模板或 Kustomize patch 问题；认证失败查项目绑定与短期令牌；准入拒绝保留策略原因并修复清单，禁止绕过策略验证后宣称发布成功。

- 资源已存在但不同步时检查属主引用、标签、API 默认化与其他控制器写入。 健康失败则沿 Pod/Job/Service/外部 Secret 依赖查探针、镜像、权限和网络，不能用 Sync Wave 或“同步成功”代替业务可用性。
- 若确认是坏版本，优先暂停自动同步、回滚到上一条已验证提交或受控切流；保留当前的 Git、事件和 live 状态供复盘。

### 3. Prune 与删除操作的安全顺序

- 删除前先反查资源被哪些 Application、父应用、Operator 和 namespace 管理，确认是否带 OwnerReference、Finalizer 与持久化卷。 对数据库、对象存储、证书、DNS、负载均衡和日志保留策略做独立影响评估；Kubernetes 对象删除不代表云资源或数据自动消失。
- 把 Git 声明删除、同步 prune、云资源生命周期和备份保留视为不同动作，逐项审批。

- 无法确认时先暂停自动同步并移除危险的 prune，不回滚业务前不要清空证据。 需要恢复配置时使用 Git 后向提交或已备份清单，避免直接编辑 live 造成下一次同步又删除。
- 若必须删除 namespace，先确保备份完成、无其他租户共享资源、知道级联范围和恢复时间；删除完成后验证没有孤儿云盘、IP、密钥或监控目标继续计费与暴露。

### 4. 密钥事件处置

- 发现 Secret 进入 Git、日志或制品时，先确认凭据类型、有效范围、谁可能读取与是否已被使用；立即按组织流程暂停使用、撤销或轮换，而不是只删除文件。 保留必要审计证据但避免继续扩散明文，检查 Git 历史、分支、PR、CI 缓存、构建日志、镜像层、Argo 事件与备份副本。
- 清理历史会重写仓库，必须按授权流程协调并通知克隆者重新同步。

- 随后修正根因：把真源移到 Vault/KMS/云 Secrets 服务，Git 只保存 ExternalSecret，设置命名空间与路径限制、轮换、失败告警和演练。 审计应用与操作者日志，判断是否有异常访问；修复后验证新凭据可用、旧凭据失效、监控和日志不再输出值。
- 复盘要问为什么扫描/策略未在提交前阻止，以及为什么权限能让它到达生产。

### 5. 控制器和 Git 不可用时的运行手册

- Git 或 Argo 不可用不意味着现有 Pod 会停止，但新发布、漂移修复和审计会受影响。 先保留现有集群状态，确认业务 SLO 与控制器故障范围；不要因为 UI 不可用就手工批量改 YAML，也不要删除 Application 尝试“重连”。
- 按预案启用只读缓存、备用控制器或受控紧急提交路径，并记录每个手工动作、时间、操作者和回写 Git 的负责人。

- 恢复后先核对 Application 来源 revision、仓库凭证、集群连接和 live diff，再决定是否同步。 若故障期间有人工修改，先生成清晰 diff，逐项判断是应急修复还是异常漂移，再把正确部分通过后向提交进入 Git。 对紧急期间跳过的门禁补做安全检查，但不得覆盖真实业务配置。
- 最后复盘备份、高可用、告警和权限是否覆盖控制器自身故障。

### 6. 交接时必须写清的五件事

- 第一是当前期望状态：Git commit、digest、环境 overlay/values 与 Application；第二是实际状态：同步、健康、漂移、暂停和告警；第三是风险：未完成迁移、密钥轮换、容量、证书与漏洞例外；第四是操作边界：谁可以同步、删除、改 Project、访问密钥真源；第五是下一步与截止时间。
- 每一项都指向可查询链接或命令，不用“应该没问题”代替证据。

- 交接者与接班者共同做一次只读查询和一次负向权限测试，确认视图与权限真实有效。 若存在暗中的手工 kubectl、长期暂停同步或即将过期的策略例外，必须显式交接并设置负责人。 好的 GitOps 交接不是展示多少面板，而是让任何人能判断当前发布是否安全、下一步是否能回滚、哪里是唯一真相。
- 只有这些信息可验证，团队才敢把生产交付交给自动化。

- 每次事故处理结束后，把新增的保护写成可在下一次演练中观察的行为：例如错误 digest 被拒绝、prune 前出现人工暂停、密钥同步失败触发过期真源告警、控制器失联不影响现有服务。 不要只写“加强培训”，应写明具体策略、告警、权限或 Runbook 的修改位置与验证人。
- 只有保护措施能被执行和检验，复盘才算真正改变了系统。

发布评审还应明确“谁有权停止自动同步”和“停止后现有业务是否仍正常”，并在隔离环境验证该动作。若必须删除 Application 或关闭控制器才能停下，说明操作边界设计不足，应先提供可审计暂停和恢复手段。

这些动作本身也要有 Runbook 与审计，不能依赖某个管理员的浏览器权限。

暂停与恢复都必须可测试并保留原因、时间和执行人，下一次演练必须复验并记录结果。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. 先看 `helm template` 或 overlay 渲染结果，再看 live diff；模板正确不等于集群语义正确。
2. 生产提升只改不可变 digest 和受审计参数，绝不重新构建同名 tag，也不让 CI 直接持有生产 kubeconfig。
3. 密钥只存引用；Base64、UI 隐藏、日志遮盖都不是加密，发现入 Git 先轮换凭据再清历史。

### 二、新人最常「交学费」常见问题与排查顺序
> 常见问题：自动化同步打开了 prune，一次目录误删把测试命名空间连同 PVC 删除；同时 Argo 日志打印了 Secret 引用错误，值班者以为是密钥泄露。排查顺序：① 先暂停同步/自动修复并确认受影响资源与备份；② 保留 Git revision、sync event 与 live 状态，按范围恢复数据和应用；③ 移除危险 prune，补资源保留、权限与渲染/日志脱敏测试，再恢复小流量发布。

### 三、随身工具箱与老手组合口诀
- Helm + Kustomize：包版本与环境差异分层，不做隐藏双重覆盖。
- Argo CD + ApplicationSet：拉取同步、漂移审计、多集群受控推广。
- Argo Rollouts + External Secrets：渐进发布与外部密钥引用。

> 组合用法口诀：Git 存期望、制品定身份、控制器做协调、密钥留在真源；渲染先审、diff 先看、先暂停再修复、回滚必须含数据与应用两侧。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`Kubernetes`** | Kubernetes (K8s) | 大规模容器集群调度、自愈与滚动升级平台 |
| **`GitOps`** | GitOps | 把线上 K8s 配置全放进 Git，改仓库自动同步部署 |
| **`SBOM`** | Software Bill of Materials | 软件物料清单：列出程序用到的全部第三方依赖和版本 |
| **`PR`** | Pull Request | 合并请求：提交代码前请队友审查改动再合入主分支 |
| **`YAML`** | YAML Ain't Markup Language | 靠缩进表示层级的配置文件格式（Docker/K8s/CI 常用） |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`RBAC`** | Role-Based Access Control | 基于角色的权限控制：权限挂角色，人进角色 |
| **`KMS`** | Key Management Service | 密钥管理服务：集中保管、轮换和审计加密主密钥 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`DNS`** | Domain Name System | 域名系统（互联网电话本）：把网址翻译成 IP 地址 |
| **`SSO`** | Single Sign-On | 单点登录：公司内登一次，全部内部系统免重复输密码 |
| **`SSH`** | Secure Shell | 加密远程登录协议，运维安全连进 Linux 服务器敲命令 |
| **`SLO`** | Service Level Objective | 团队内部的稳定性目标（比 SLA 留缓冲） |
| **`SLI`** | Service Level Indicator | 衡量稳定性的具体指标（成功率、P99 延迟） |


### 精通级毕业验收项目与交付标准（GitOps 与 Kubernetes 声明式交付：Helm、Kustomize、Argo CD 和密钥安全（28 课 + 2 附录））

- **综合实战任务**：交付一套声明式部署包（Dockerfile / Compose / CI 或 K8s 清单）与告警/回滚剧本。核心检验术语：`Kubernetes`、`GitOps`、`SBOM`、`PR`。
- **安全与边界红线**：云资源启用最小权限与预算告警（FinOps 防账单爆表）。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 提交代码可自动构建验证，新版本健康检查失败时可秒级回滚 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 用 `latest` 标签裸奔上线，不设资源限制和探针导致雪崩 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
