# Kubernetes、CI/CD 与 SRE 可观测性实战（24 课 + 2 附录）


> **前置知识与本课定位**：请先完成 [《Docker 与云原生运维》](../docker-devops-course/零基础到云原生运维与Docker全能实战教程.html) 与 [《Linux 基础》](../linux-ubuntu-course/Linux_Ubuntu_零基础到求职完整教程.html)。如果说 Docker 是“单个集装箱”，**Kubernetes (K8s)** 就是“全自动调度的超级港口”，**SRE 可观测性** 则是港口 24 小时不眠的雷达监控与应急指挥中心。

## 阶段一：零基础 · K8s 全景与本地实验集群（第 1–4 课）

### 第 1 课 `【进阶精通】` 什么时候真需要 K8s？什么时候千万别硬上。
> **实战去泡沫第一课**：别被大厂简历焦虑带偏！如果你只有 1–2 台云服务器跑个人项目或中小官网，用 **`Docker Compose + Nginx`** 维护简单十倍、省一半内存且出事 3 分钟修好。

真正值得上 K8s（且优先选托管云 K8s 如 EKS/ACK/GKE 而非手撸裸机）的场景是：**① 数十个微服务需要统一标准化发布与滚动零停机升级；② 节点宕机后需要 30 秒内自动把容器迁移到健康节点自愈；③ 面临大促潮汐流量需要自动弹性扩缩容；④ 多团队共用集群需要严格的资源配额与权限隔离！**

### 第 2 课 `【核心必学】` K8s 架构速懂：总控室（控制平面）vs 码头工人（工作节点）
> **大白话类比**：把 K8s 想象成一个自动化货运港口：
> - **控制平面（Control Plane · 总控室）**：
>   - **`kube-apiserver`**：唯一总前台大厅，一切 `kubectl` 命令和内部通信全通过它鉴权登记；
>   - **`etcd`**：港口唯一总账本数据库（集群全部状态存这里，**生产必做定时加密异地快照备份！**）；
>   - **`kube-scheduler`**：智能排班调度员，看哪台工作机器还有富余 CPU/内存就把新集装箱派过去；
>   - **`kube-controller-manager`**：24 小时巡逻保安——你声明“订单服务要一直保持 3 个副本”，一旦挂了 1 个，它立刻自动拉起第 3 个补齐！
> - **工作节点（Worker Node · 干活机器）**：**`kubelet`**（本机工头，听总控命令干活）、**`containerd`**（真正运行容器的引擎）、**`kube-proxy`**（管网络转发）。

### 第 3 课 `【核心必学】` 用 `kind` 在笔记本搭零成本真集群（Win / macOS / Linux）
不用花几百块买 3 台云服务器！装好 Docker 和 `kubectl` 后，下载官方单文件 **`kind`（Kubernetes IN Docker）**，一条命令 60 秒在本机起一套标准 K8s 集群：
```bash
kind create cluster --name lab
kubectl cluster-info
kubectl get nodes
# 玩完一键清理零残留：kind delete cluster --name lab
```

### 第 4 课 `【核心必学】` `kubectl` 救命 5 件套与 Namespace 环境隔离
刚入门先背熟这 5 条每天敲 100 遍的只读与排障命令：
1. `kubectl get pods -A -o wide`：看全集群 Pod 状态、重启次数与落在哪台节点；
2. `kubectl describe pod <name>`：看最底部 **`Events` 事发经过**（拉镜像失败/内存不足/探针失败全写在这。）；
3. `kubectl logs -f <name>`（加 `--previous` 看**上一个刚崩死容器的临终遗言**。）；
4. `kubectl exec -it <name> -- sh`：钻进容器终端排查（生产尽量少改文件，以读查为主）；
5. **Namespace 命名空间隔离**：绝不把所有业务全扔进默认 `default`！按业务/环境切开（`dev / staging / prod-order`），并用 `kubens` 工具防操作错命名空间酿大祸。

## 阶段二：入门 · 核心编排对象（第 5–9 课）

### 第 5 课 `【核心必学】` `Pod`、`Deployment` 与声明式 YAML 思维
> **大白话类比**：**Pod** 是最小调度豌豆荚（通常装 1 个主应用容器，共享同一 IP 与本地存储）；但**永远别直接裸建 Pod**，因为裸 Pod 所在服务器断电后它就彻底死了没人管！

一律用 **`Deployment`** 写声明式 YAML 告诉 K8s 你的**期望状态**（“我要 `order-api:1.4.2` 始终跑 3 个副本，升级时先起新副本就绪后再逐个优雅摘旧副本”）。上线翻车 3 秒一键时空倒流：`kubectl rollout undo deployment/order-api`。

### 第 6 课 `【核心必学】` `Service`、`Ingress` 与网关路由（Pod IP 随时变怎么连？）
每次重启或发版，Pod 的内部 IP 都会重新分配。
- **`Service`（服务发现与四层负载均衡）**：给同一组带相同标签（如 `app: order-api`）的 Pod 提供一个**永不变化的内部固定域名**（如 `http://order-api.prod.svc.cluster.local`），内部微服务全连 Service 名，底层 Pod 怎么重建扩容都无感。
- **`Ingress` / `Gateway API`（七层对外大门）**：把公网域名与路径（如 `https://api.example.com/orders`）路由给对应内部 Service，并搭配 `cert-manager` 全自动签发与续期 HTTPS 证书。

### 第 7 课 `【核心必学】` `ConfigMap` 与 `Secret`（别明文提交 Git。）
- 非敏感配置（日志级别、下游域名、功能开关）放 **`ConfigMap`**，同一套 Docker 镜像跑通开发/测试/生产三套环境。
- 数据库密码、API Key 放 **`Secret`**，但必须牢记一条血泪常识：**K8s 原生 Secret 只是 Base64 编码，并不是加密！** 任何能看 YAML 的人 1 秒 `base64 -d` 还原明文——**严禁把明文 Secret YAML 推上 Git**！生产需配合 `External Secrets Operator` 对接云 KMS/Vault 或使用 `Sealed Secrets` 加密托管。

### 第 8 课 `【核心必学】` 三大健康探针（`startup / readiness / liveness`）防雪崩精讲
无数生产 502 与全集群雪崩，都是把这 3 个探针搞混了：
- **`startupProbe`（启动探针）**：专门保护慢启动应用（如 Java Spring Boot 需要 40 秒才起来），在它通过前，另外两个探针先别急着动手杀进程。
- **`readinessProbe`（就绪探针）**：失败时 **只把该 Pod 从 Service 流量摘除，绝不杀重启容器**！发版新容器还没准备好、或外部依赖暂时连不上时，靠它保住零 502。
- **`livenessProbe`（存活探针）**：失败时 **直接强杀并重启容器**！只应检测进程本身是否死锁假死，**绝对禁止在 `livenessProbe` 里去连数据库或 Redis**——否则数据库抖动 3 秒，K8s 会把全站所有健康后端进程一次性全杀光引发毁灭性雪崩。

### 第 9 课 `【核心必学】` `requests`、`limits` 与 HPA 自动扩缩容
- **`requests`（保底床位）**：告诉调度器“没这么多空闲 CPU/内存的节点别把我排过去”。
- **`limits`（最高封顶）**：CPU 超了只会被限流变慢（Throttling）；**内存一超 `limits.memory`，Linux 内核立刻一刀秒杀触发 `OOMKilled`（退出码 `137`）！**
- 配好 `requests` 后再挂 **`HPA`（水平自动扩缩器）**，当 CPU 利用率或 QPS 超过 70% 时自动从 2 副本弹到 10 副本扛高峰，半夜流量跌下来再自动缩回 2 副本省钱。

## 阶段三：进阶 · 状态存储、Helm 与故障速查（第 10–14 课）

### 第 10 课 `【进阶精通】` `StatefulSet` 与 `PV / PVC` 持久化存储
容器默认是“阅后即焚”的，重启后容器里写的文件全消失！需要长期保存数据（数据库、Kafka、ES）时：
- 通过 **`PVC`（存储申领单）** 向云盘/存储类申请独立持久卷 **`PV`**，容器重建后依然挂回同一块硬盘数据不丢；
- 用 **`StatefulSet`** 替代 `Deployment`，保证每个节点拥有固定序号域名（`db-0 / db-1`）、固定专属磁盘与有序启停。*(实战忠告：中小团队的 MySQL/PG/Redis 仍强烈优先买云托管 RDS，别轻易自己在 K8s 里硬扛有状态数据库运维。)*

### 第 11 课 `【核心必学】` `Helm` 包管理器与多环境模板复用
- 一个微服务动辄 6 份 YAML（Deployment/Service/Ingress/ConfigMap/HPA/PDB），开发/预发/生产复制 3 份极易改漏！ 用 **`Helm`** 把公共模板做成 `Chart`，不同环境只需维护 1 份极简 `values-prod.yaml` 参数覆盖文件，一行升级、一行回滚：
```bash
helm upgrade --install order-api ./chart -f values-prod.yaml --atomic
helm rollback order-api 1
```


### 第 12 课 `【核心必学】` 互动工具——K8s Pod 异常状态秒查与救火路径器
**一句话：互动工具——K8s Pod 异常状态秒查与救火路径器。**

遇到 `Pending`、`CrashLoopBackOff`、`ImagePullBackOff`、`OOMKilled` 别慌，直接点下方状态立刻看排查顺序：

<!-- WIDGET:k8s_pod_triage -->

- Pod 异常排查按状态先分层：`Pending` 看调度事件、资源配额、污点容忍和 PVC 绑定；`ImagePullBackOff` 看镜像名、仓库凭证、网络和标签是否存在；`CrashLoopBackOff` 看上次容器日志、退出码、启动探针和依赖；`Running` 但不可用看 readiness、Service selector、端口和 NetworkPolicy；`Terminating` 卡住看 finalizer、preStop 和节点状态。
- 常用命令是 `kubectl get pod -o wide`、`kubectl describe pod`、`kubectl logs --previous`、`kubectl get events --sort-by=.lastTimestamp`，先拿事件和日志再猜。

- 工具化排障要保留证据和时间线：记录 namespace、Pod UID、节点、镜像 digest、重启次数、最近事件和日志片段；如果问题只在某个节点，检查节点条件、磁盘压力、内核日志和 kubelet；如果只有某个服务，检查 ConfigMap/Secret、ServiceAccount 权限和网络策略。
- 处理 CrashLoop 不要直接调大重启次数或删除 Pod 掩盖，先确认退出码 137 是否 OOM、1 是否应用异常、探针是否过早；恢复后再验证就绪、流量和指标。 验收产出是一张“状态 → 关键命令 → 判断 → 修复 → 复验”记录。
### 第 13 课 `【进阶精通】` RBAC（基于角色的权限控制） 最小权限与 `NetworkPolicy` 微隔离
- 给每个业务分配专属低权 `ServiceAccount` 并关闭不必要的自动挂载 Token（`automountServiceAccountToken: false`），绝不给业务 Pod 绑 `cluster-admin`。
- 生产集群默认一切 Pod 互通风险极大：用 **`NetworkPolicy`** 画好网络白名单（例如：只有带 `app=order-api` 标签的 Pod 才允许连 `5432` 数据库端口，前端静态 Pod 绝对禁止直连数据库！）。

### 第 14 课 `【进阶精通】` Pod 安全上下文（非 root 运行与只读根文件系统）
**一句话：容器里默认用 root 跑进程一旦被应用漏洞突破危害极大。**

- 在 `securityContext` 养成 3 条加固习惯：`runAsNonRoot: true`、`allowPrivilegeEscalation: false`、`capabilities: { drop: ["ALL"] }`，配合 `readOnlyRootFilesystem: true`（仅给 `/tmp` 挂 `emptyDir`），让恶意写入木马无处落脚。
## 阶段四：深入 · CI/CD、GitOps 与 Terraform IaC（第 15–19 课）

### 第 15 课 `【核心必学】` GitHub Actions 自动化 CI/CD 流水线闭环
**一句话：GitHub Actions 自动化 CI/CD 流水线闭环。**

- 把“人肉敲命令打包上传”彻底扔进历史：每次提 PR 或合并 `main`，流水线全自动跑完 **5 道门禁**：① 代码规范与静态检查 → ② 单元测试 → ③ `gitleaks` 密钥扫 + `Trivy` 依赖/镜像漏洞扫描 → ④ 构建不可变版本号镜像（严禁用 `:latest`，推荐打 Git Commit SHA 或 `v1.4.2`。）→ ⑤ 推镜像仓触发发布。

- GitHub Actions 做 CI/CD 要把构建、测试、镜像和部署拆成可审计阶段。 工作流由 PR、标签或手动触发；checkout 后固定依赖缓存键，跑 lint、单测、集成测试和安全扫描，构建镜像并打不可变 digest，推送到受控仓库，再按环境用最小权限部署。
- 凭据用 OIDC 短期令牌或环境密钥，禁止把 Kubeconfig、云密钥和长期 Token 写进仓库或日志；部署环境设置审批和环境级保护，生产发布不让任意分支触发。

- 流水线失败要可定位、可重跑、可回滚：每个阶段输出日志和制品版本，部署后跑 smoke test、检查 rollout 状态和指标，失败自动停止而不是继续扩量。 缓存和矩阵能加速，但锁文件、测试数据和迁移必须可靠；`continue-on-error` 只用于明确不阻断的信息项。
- 验收时记录一次从提交到部署的完整 trace：提交哈希、镜像 digest、测试结果、审批人、部署时间和回滚命令，证明生产运行的正是经过验证的制品。
### 第 16 课 `【进阶精通】` GitOps 理念（Argo CD）：Git 是线上唯一真相。
**一句话：GitOps 理念（Argo CD）：Git 是线上唯一真相。**

- 以前运维手工 `kubectl edit` 改完线上配置忘了记笔记，下周发布一覆盖全炸！
- **GitOps** 的铁律是：**禁止人工直接敲命令改生产集群，所有变更必须提 PR 改 Git 仓库里的 YAML**，集群里的 **Argo CD** 实时比对 Git 与线上状态自动同步，既能审计每一行变更谁审批的，回滚也只是 Git 里一个 `revert`。

- GitOps 的核心是 Git 中的期望状态由控制器持续同步到集群，Argo CD 负责比较和修正漂移。 把应用 manifest、Kustomize/Helm 环境差异、镜像 digest 和策略放进受保护仓库，按环境拆目录；CI 只构建镜像和更新版本引用，集群侧的控制器负责拉取并部署。
- 不要把集群里手工改的 Deployment 当作真相，否则下一次同步会覆盖；紧急修改也要回到 Git 并通过评审。 同步状态、健康状态、漂移和失败原因要在仪表盘可见。

- 落地时要设计环境边界和回滚：生产目录与预发分离，凭据和集群权限最小化，Argo CD 自身高可用并审计谁改了仓库；自动同步可设暂停窗口，关键发布要求人工批准。 应用健康不能只看 Pod Running，要读 readiness、指标和烟雾测试；同步失败时保留旧版本并告警，不要级联删除数据库或 PVC。
- 验收产出是一张 GitOps 流图：作者提交 → CI 构建 → 更新版本 → 控制器同步 → 健康检查 → 回滚。 错误做法是 CI 直接持有生产集群管理员权限并绕过 Git 记录。
### 第 17 课 `【进阶精通】` 基础设施即代码（Terraform / OpenTofu）
**一句话：基础设施即代码（Terraform / OpenTofu）。**

- 在云控制台手点 50 个按钮建 VPC、子网、安全组、负载均衡和数据库，换个测试环境重来一遍肯定点错！ 用 **Terraform** 声明式代码定义云资源，每次变更前跑 **`terraform plan`** 像看 `git diff` 一样清清楚楚预演“将新增 2 项、修改 1 项、销毁 0 项”，确认零误删后再 `apply`。

- Terraform/OpenTofu 用声明式配置管理云资源，关键是状态文件、计划评审和最小权限。 先按环境拆 state 和 backend，启用远端锁定与加密，敏感输出不写进日志；写模块时把变量、默认值、校验和输出定义清楚，网络、数据库、Kubernetes 集群等资源分模块管理。
- 每次变更先 `plan` 并人工审查“将创建/修改/销毁什么”，特别是替换、强制重建和删除数据卷；不要在没看计划时直接 `apply`。 把 plan 产物和审批记录保存到变更单。

- 状态漂移和事故处理要有流程：发现手工改了云资源，先导入或同步并解释差异；多人操作使用锁，CI 用最小权限角色和远端 backend；删除前确认备份、依赖和保留策略。 对密钥使用 Secret Manager 引用而不是明文变量，对生产资源加 `prevent_destroy` 和标签。
- 模块升级先在测试环境验证，再逐步切换；如果 apply 失败，不要直接删 state，先看锁、权限、API 限流和已创建资源。 验收产出是模块/环境目录、plan/app 记录、状态备份和回滚方案，保证别人能从 Git 复现基础设施。
### 第 18 课 `【核心必学】` 蓝绿发布与金丝雀灰度发布（把发版风险锁在 5%。）
**一句话：蓝绿和金丝雀发布都是为了缩小风险，但机制不同。**

- **蓝绿发布**：同时跑一套旧版（蓝）和一套新版（绿），验证绿版完全就绪后网关 1 秒切流，出事 1 秒切回蓝版（缺点：短暂需要双倍机器）。
- **金丝雀灰度发布（Canary）**：先切 **5% 真实流量**进新版盯住 5xx 错误率、P99 延迟和业务下单指标，稳跑 15 分钟再自动推 25% → 50% → 100%，不对劲自动熔断退回。

- 蓝绿和金丝雀发布都是为了缩小风险，但机制不同。 蓝绿保留两套完整环境，验证绿版后一次性切换流量，回滚是切回蓝版；金丝雀先让 1%～5% 流量进入新版本，按错误率、延迟、业务成功率和少量关键用户观察，再逐级扩大。 发布前要准备：版本标签/镜像 digest、兼容的数据库迁移方案、特性开关、健康检查、回滚命令和停止阈值。
- 数据库迁移优先采用向后兼容的“扩展—迁移—收缩”，不要让新旧版本同时读写不兼容 schema。

- 验证金丝雀不能只看 Pod Running：要比较新旧版本在相同时间窗的 HTTP 5xx、p95/p99、业务失败、日志异常和资源使用，确认样本量和流量切分正确。 若错误率上升或关键指标恶化，立即停止扩量、回滚流量并保留日志/指标；如果新版本需要写新字段，先验证旧版本能忽略。
- 验收时做一次演练：正常发布、模拟错误、回滚到旧版本、确认用户会话和数据不丢。 错误做法是一次性 100% 替换或只按请求数分流却不检查版本健康。
### 第 19 课 `【进阶精通】` 镜像瘦身与供应链安全（多阶段构建 + Trivy）
**一句话：镜像瘦身与供应链安全（多阶段构建 + Trivy）。**

- 用 Docker 多阶段构建（编译阶段用完整 SDK，运行阶段只拷贝编译产物进极简 `distroless` 或 `alpine/slim` 镜像），把镜像体积从 1.2GB 压到 30MB，不仅启动快 5 倍，还把多余的 `curl/bash/gcc` 攻击工具清得干干净净，再在 CI 用 `Trivy` 拦截高危 CVE。

- 镜像瘦身和供应链安全要在构建阶段解决。 用多阶段构建把编译工具链留在 builder 阶段，运行镜像只带最小运行时和必要证书；选受支持的 base 镜像并固定 digest，定期重建基础镜像补安全补丁；不要以 root 运行，设置只读根文件系统、必要 capabilities 和非 root 用户。
- 清理缓存、测试代码、包管理器和构建密钥，使用 `.dockerignore` 防止把 `.env` 和 `.git` 打进镜像；镜像标签不可变并附 SBOM/来源信息。

- 安全扫描要在 CI 中覆盖基础镜像、依赖、许可证和镜像签名。 Trivy 等工具先输出严重度与可利用性，再决定阻断还是排期；不能把所有 CVE 一刀切到 0，也不能长期忽略高可利用漏洞。 上线前验证扫描结果对应的实际运行组件，基础镜像更新后重跑测试；生产禁止从最新标签随意拉取未验证镜像。
- 验收产出是一份镜像清单：digest、基础镜像、漏洞、许可证、签名、修复计划和运行用户，证明发布制品可追溯、可重建、权限最小。
## 阶段五：精通 · SRE 可观测性、生产深挖与综合实战（第 20–36 课）

### 第 20 课 `【核心必学】` 可观测性三大支柱与四个黄金信号（OpenTelemetry）
系统出故障时不再靠盲猜，靠 **Metrics + Logs + Traces** 铁三角 3 分钟精准定位：
- **Metrics（指标 · Prometheus + Grafana）**：盯紧谷歌 SRE **四个黄金信号**：① **延迟（Latency，必看 P95/P99 别只看均值。）**、② **流量（Traffic）**、③ **错误率（Errors）**、④ **饱和度（Saturation：CPU/内存/连接池/磁盘满没满）**。
- **Logs（结构化日志 · Loki / ELK）**：统一打 JSON 日志并必带 **`trace_id`**。
- **Traces（分布式链路追踪 · OpenTelemetry + Tempo/Jaeger）**：拿一条慢请求的 `trace_id` 一查，瀑布图瞬间显形“网关 2ms → 订单服务 5ms → 某条没走索引的 SQL 卡了 2,800ms”！

### 第 21 课 `【核心必学】` SLI / SLO / Error Budget 错误预算（告别盲目追求 100%。）
追求 100% 永不宕机成本是无穷大的，且意味着永远不敢发布新功能！SRE 用数学定规矩：
- **SLI（指标）**：真实测得的成功请求占比（如 `99.94%`）；
- **SLO（目标）**：业务承诺线（如 `99.9%` 可用性，意味着每月允许约 **43 分钟**的异常误差预算）；
- **错误预算机制**：预算充足时放心快速发版创新；一旦本月重大故障把 43 分钟预算快烧光，立刻冻结新功能迭代，全员转入稳定性加固。

- SLI 是用户实际看到的服务质量指标，SLO 是目标值，Error Budget 是允许的失败额度。 对 API 定义成功率（非 5xx 或业务成功）、延迟（p95 小于阈值）、可用性和数据新鲜度；SLO 用“28 天 99.9% 成功”这样的窗口表达。
- 错误预算 = 1 - SLO，例如 99.9% 在 28 天内约允许 40 分钟不可用或 0.1% 失败。 预算不是数学装饰，而是用于决定发布速度：预算充足可做实验，消耗过快就冻结高风险变更、先修可靠性。

- 指标口径要在上线前定好，避免只看请求总数而忽略有效业务。 成功请求按什么状态码、重试如何计、客户端取消算不算失败、延迟从哪一端计时都要写清；监控要按版本和服务拆分，有足够样本和告警。 每周复盘预算消耗来源：新版本回归、依赖故障、容量不足还是测试数据污染。
- 验收产出是一页 SLI/SLO 表：定义、数据源、窗口、目标、当前预算、告警和冻结规则，确保团队对“可靠性够不够”有共同语言。 低流量服务要按更长窗口或合成探测衡量，避免样本不足造成误判。
### 第 22 课 `【核心必学】` 高质量告警设计：终结“狼来了”告警疲劳
**一句话：高质量告警设计：终结“狼来了”告警疲劳。**

如果运维群每天响 300 条“CPU 短暂超过 70%”的假警报，真出 P0 宕机时大家早把群静音了！铁律：**只有“已经或即将在 30 分钟内严重伤害真实用户、且需要人立刻行动”的症状才发电话/短信强告警**（如 P99 超标、5xx 飙升、磁盘 2 小时后将写满）；其余信息归入次日工单或大盘日报！

- 高质量告警要少而可信。 先区分症状告警和原因告警：用户侧成功率下降、延迟升高、队列积压和错误预算消耗是症状，CPU 高、磁盘满、依赖重试是原因；值班首先看症状，原因指标放在面板用于排查。
- 告警条件要有持续时间和多窗口，例如 5 分钟内错误率超过 5% 且有一定请求量，避免单次瞬时抖动；每页告警写明影响、服务、环境、版本、仪表盘、排障手册和责任人。 不要因为任何指标超过固定阈值就半夜打电话。

- 治理告警疲劳要定期统计：每周多少页、多少是无效/重复/可自愈，按服务调整阈值或改成工单。 对已知维护、批处理和容量变化设置静默窗口，但要有到期时间；对低频致命问题可设工单而不是立即呼叫。 验证告警要做故障注入：让测试服务返回错误，确认告警按时触发、恢复后自动关闭、通知不重复；告警内容不能带密钥和用户隐私。
- 验收产出是一份告警清单和一次演练记录，确保真正影响用户的故障能叫醒人，噪声不会淹没信号。 每一条静默都必须记录到期时间和撤销负责人。
### 第 23 课 `【核心必学】` 线上 P0 应急指挥与无指责复盘（Blameless Postmortem）
**一句话：线上 P0 应急指挥与无指责复盘（Blameless Postmortem）。**

- **止血永远第一，找根因排第二！** 刚发版 5xx 飙升，**先 10 秒 `rollout undo` 回滚恢复用户业务**，千万别让几十万用户挂在页面上等你慢慢翻源码查原因。
- **无指责复盘**：把问题归因到“系统缺少自动校验/缺少回滚护栏/文档过时”，而不是批斗“小王太粗心”（惩罚个人会导致后续隐瞒故障风险），每份复盘必须产出带截止日期和责任人的防再犯工程改造项！

- P0 应急先稳现场再查根因：谁在指挥、谁负责止损、谁记录时间线、谁对外沟通要明确；第一动作是确认影响范围、停止扩量和回滚最近变更，必要时限流或切流量，不要一上来改数据库和重启一切。 每 15 分钟同步一次事实：当前影响、已采取动作、下一步和需要谁决策，避免群里几十人同时操作造成二次事故。
- 涉及数据删除、密钥轮换和支付错误必须先确认权限和审批，保留日志、指标快照和配置。

- 复盘采用无指责（Blameless）方式，但要对系统改进行动负责。 时间线记录发现渠道、告警、决策、恢复和各系统版本；根因分析区分触发事件、潜在条件、检测缺口、响应延迟和恢复为何慢。 行动项要具体到负责人、截止时间和验证：补自动化回滚、加数据库保护、改告警、补演练；不要只写“加强沟通/提高意识”。
- 复盘文档对团队可见，敏感信息脱敏，P0 的修复项要进入跟踪看板。 验收产出是一次演练或真实事故的复盘包：时间线、影响、根因、行动项和验证证据。 没有验证的行动项不能算关闭。
### 第 24 课 `【求职考证】` 在 `kind` 上跑通“Web + 探针 + 零丢包滚动回滚”闭环
**一句话：在 kind 上跑通“Web + 探针 + 零丢包滚动回滚”闭环。**

- 套用附录 C 的生产级 YAML 模板，在本地 `kind` 集群完成 4 步实操：① `kubectl apply` 部署 2 副本服务与 PDB；② 验证 `readinessProbe` 就绪后流转正常；③ 故意把镜像 Tag 改成一个不存在的错误版本号模拟发布失败，观察旧副本依然稳稳提供服务零宕机；④ 用 `kubectl describe pod` 定位 `ImagePullBackOff` 并用一条 `kubectl rollout undo` 秒级回滚恢复健康。
### 第 25 课 `【核心必学】` Pod 生命周期：从调度、容器启动到终止的全过程
**一句话：Pod 生命周期：从调度、容器启动到终止的全过程。**

- Pod 被 API Server 创建后先等待调度器分配节点，再拉取镜像、创建沙箱和容器；启动后容器可能 Running，但只有存活探针通过、readiness 通过并进入 Service Endpoint 才会接流量。
- 删除时 Pod 进入 Terminating，节点发送终止信号、执行 preStop、等待优雅期，再 SIGKILL；强删只会移除 API 对象，节点上的容器和存储可能仍未清理。

理解阶段必须同时看 status、conditions、events 与容器状态，不能只看 `STATUS=Running`。

- Pod 内共享网络命名空间与卷，但容器进程、文件系统和资源限制各自独立；initContainer 适合初始化依赖，sidecar 可处理代理或采集。 初始化失败会阻塞主容器，sidecar 退出可能影响整个 Pod（具体受版本和重启策略影响）。
- 应用要处理 SIGTERM、停止接收新请求、完成在途工作并设置合理 terminationGracePeriodSeconds，配合 preStop 与 Service 摘流；否则滚动更新会丢连接或重复执行任务。

- 验收在测试集群做启动依赖失败、容器退出、优雅终止和强制删除，记录事件、退出码、Endpoint 变化与客户端错误。 Pod 的生命周期不是 Deployment 的生命周期，ReplicaSet  recreate 也不代表有状态数据安全。
- 不要在不知情时给关键 Pod 加 finalizer 或强制删除，导致资源孤儿与调试黑洞。
### 第 26 课 `【核心必学】` startup/liveness/readiness 三大探针：误配如何引发雪崩
**一句话：误配如何引发雪崩。**

- readiness 决定是否把流量送给该容器，失败只摘流、不必杀进程；liveness 判断进程是否卡死无法自愈，失败会重启容器；startup 保护启动慢的应用，在它成功前暂停 liveness/readiness 判断，避免启动期被误杀。
- 三个探针目标不同，不能都指向同一个包含数据库查询的 `/health`；外部依赖抖动会让所有副本同时被摘流或重启，把局部问题放大为全站雪崩。

- HTTP/TCP/exec/gRPC 探针要根据协议选择，timeout、period、failureThreshold、initialDelay/startup 配置要覆盖真实启动与依赖波动。
- liveness 应尽量只检查本进程死锁/不可恢复状态，readiness 可以检查必要本地依赖与就绪条件，但不能做昂贵业务查询；探针失败必须有指标、日志和事件，不能因为成功码掩盖依赖故障。 探针端口与启动命令、权限和非 root 运行要匹配。

验收模拟启动 60 秒、临时依赖超时、进程死锁和滚动升级，确认 startup 生效、只有未就绪 Pod 被摘流、死锁能被替换、健康副本保持服务。不要用“探针永远返回 200”提高可用性数字；这会让流量进入坏实例。为探针本身加告警，防止所有 Pod 因配置错误一起重启或同时摘流。

*(配图占位 `P-262`：Pod 启动/就绪/存活探针与 requests/limits 驱逐分级图，见页面底部占位卡。)*
### 第 27 课 `【核心必学】` requests、limits 与 QoS：CPU 节流为什么比没限额更慢
**一句话：requests、limits 与 QoS：CPU 节流为什么比没限额更慢。**

- requests 是调度器为 Pod 预留的资源承诺，CPU 通常按可压缩资源控制权重，memory 是不可压缩资源，超限可能被 OOMKilled。 limits 约束容器上限；CPU 超 limit 会被内核节流，而不是立即杀死，因此 limit 设得过低、应用并发高时，Pod 看似 Running 却响应很慢。

memory limit 过低会 OOM，过高可能让节点压力大；requests 过小会过度超卖，导致节点 CPU/内存竞争。

- QoS 分 Guaranteed、Burstable、BestEffort：requests 与 limits 全相等通常 Guaranteed，至少一个设置但不全相等为 Burstable，全未设置为 BestEffort。
- 节点内存压力时驱逐有优先级，但这不是 SLA（服务可用性承诺） 保证；Guaranteed 也可能因节点故障或系统保留被影响。

CPU limit 是否设置要结合运行时线程/GC/延迟测试，避免低 limit 造成不必要节流；运行时堆上限要小于容器 memory limit，并给非堆、栈、缓存和 page cache 留空间。

- 验收构造 CPU 密集型服务，比较不同 limit 下 throttling、P50/P99、吞吐与错误：有时放宽或调整 requests 比盲目加副本更有效。 记录指标 `container_cpu_cfs_throttled_periods`、内存工作集、OOM 事件和调度余量。
- 不要只看“实际 CPU 没到 limit”就否认节流，短窗口峰值仍可能触发；所有建议以压测和容量证据为准。
### 第 28 课 `【核心必学】` HPA 与 PDB：自动扩缩和自愿中断保护不能互相打架
**一句话：HPA 与 PDB：自动扩缩和自愿中断保护不能互相打架。**

- HPA 按 CPU、内存或自定义指标调整副本，需要工作负载控制器、metrics 来源、合理目标与冷却。 CPU 指标相对 requests 计算，requests 设错会让 HPA 误判；扩容瞬间有镜像拉取、初始化与探针延迟，不能替代容量基线。
- 缩容太快会中断长连接、批处理或内存缓存；minReplicas、maxReplicas、behavior.stabilizationWindow、scaleDown/up 政策要基于业务。 数据库连接增长要与扩容联动保护。

- PDB 限制自愿中断期间可不可用的 Pod 数量，保护节点排空/升级/驱逐，但不阻止节点崩溃或强制删除；`minAvailable` 与 `maxUnavailable` 的百分数/整数语义、selector 和实际副本要对上。
- 单副本 PDB 设为 minAvailable=1 可能让节点永远无法排空，必须安排安全窗口、额外容量或临时调整并审计。 PDB 不是备份，不能保护有状态数据一致性。

验收模拟负载增长、缩容、节点 drain 与单 Pod 故障，确认 HPA 扩缩不振荡、PDB 阻止过度自愿中断、服务保持 SLO，并记录扩容延迟与容量余量。不要把 HPA 当数据库扩缩器，也不要把 PDB 设置成一个永远阻塞升级的数字；定期评估副本和故障域、滚动策略与容量预算。
### 第 29 课 `【核心必学】` 亲和性、反亲和与拓扑分散：高可用不能只靠副本数
**一句话：亲和性、反亲和与拓扑分散：高可用不能只靠副本数。**

- nodeSelector 选择节点标签，affinity 可表达必须/偏好匹配与反亲和，topologySpreadConstraints 控制 Pod 在节点、可用区或其他域的分布。 `preferred` 只是软约束，`required` 是硬约束；集群容量不足或标签变化会让 Pod Pending。
- 反亲和防止同一服务副本挤在一个节点/失败域，但需要足够候选节点、正确标签与调度预算，否则多副本看似存在却同时受一个故障影响。

- 拓扑键选择错误、标签缺失和无 topologyKey 的反亲和会导致调度不可预测；有状态服务与本地盘亲和还可能与高可用冲突。 Pod 拓扑分散的 maxSkew、whenUnsatisfiable 和 minDomains 要考虑滚动升级的额外 Pod、节点维护与小集群。
- priorityClass 可保护系统/关键服务，但滥用高优先级可能饿死其他工作负载；preemption 只解决调度，不解决应用依赖。

验收在一个可用区不可调度、节点标签错配、扩容需求超过节点数时观察 Pending 与事件，修正拓扑与容量。设计评审用实际节点/域表证明 3 副本能承受单节点或单 AZ 故障，而不是只看 replicas=3；记录调度约束、资源 requests、维护窗口和回退，避免高可用配置反而阻断恢复。
### 第 30 课 `【核心必学】` Ingress 与 Gateway API：入口抽象的能力和权限边界
#### 核心内容

**一句话：Ingress 与 Gateway API：入口抽象的能力和权限边界。**

- Ingress 以 HTTP/HTTPS 主机/路径规则表达入口，具体路由、TLS、重写和负载均衡由 Ingress Controller 实现，不同控制器对注解、超时、WAF、HTTPRoute 支持差异大。 它适合基础路径分流，但跨 namespace、团队权限、TCP/UDP、流量拆分和扩展字段标准化较弱。

Gateway API 以 GatewayClass、Gateway、HTTPRoute 等角色分工，网关平台团队管理入口与监听，应用团队管理自己的 Route，更适合多租户与扩展，但需要集群 CRD/控制器与兼容版本支持。

- 两者都不是安全边界本身：TLS 终止、客户端证书、认证、限流、WAF、真实源 IP 与 Header 清洗要明确由谁处理，后端 Service 与 NetworkPolicy 仍要限制可达。
- Host/SNI 不匹配、证书自动管理与 HTTP→HTTPS 重定向、WebSocket/gRPC 超时、路径重写与 CORS（跨域资源共享） 要测试；入口 Controller 资源与配置错误可能影响整个集群。 迁移时并行运行会带来 DNS/证书/规则冲突，要有所有权和回滚。

- 验收为同一服务设计 TLS 终止、路径路由、灰度权重和访问日志，比较 Ingress 与 Gateway API 的角色、可移植性、变更权限与故障定位。 不要把一个带宽泛注解的 Ingress 当万能防火墙，也不要让任意 namespace 自建 Gateway 监听生产入口；资源配额、准入与审计必须同时定义。

*(配图占位 `P-263`：外部流量→Gateway API→Service→Pod 与 NetworkPolicy 隔离示意图，见页面底部占位卡。)*

#### 2026 Kubernetes 1.3x 与 Gateway API 迁移趋势

- Kubernetes 按固定节奏发布 1.3x 系列，每个版本会带来 API 弃用、默认特性变化与版本偏差窗口；具体当前稳定版、客户端/服务端 skew 与升级路径以 **kubernetes.io** 的 release notes 和 `kubectl version` 为准，不要把本课写成某个补丁号的硬化清单。
- 升级前先用 `kubeadm upgrade plan`（或集群对应发行版工具）检查控制平面、节点、CNI、CSI、Ingress 与策略引擎的兼容性，再按控制平面、工作节点、附加组件顺序灰度，保留 etcd 备份和回滚窗口。

- 入口流量方面，**Gateway API** 正在成为比传统 Ingress 更清晰的 L7 流量治理接口：它用 GatewayClass、Gateway、HTTPRoute 等角色拆分基础设施提供者与路由规则，支持按团队授权、流量切分和更多协议能力；但它通常需要安装对应 CRD 与控制器，不是把 YAML 的 `kind: Ingress` 改个名字就完成迁移。
- **Ingress-NGINX 已进入维护/退役路线，具体时间表与替代控制器以 Kubernetes SIG Network 和项目官方公告为准**，存量 Ingress 不会在某天自动失效，但 2026 新项目应优先评估 Gateway API 或受支持的入口实现。

| 步骤 | 要做的事 | 验证 |
|---|---|---|
| 盘点 | 列出现有 Ingress、注解、TLS、重写、限流与灰度规则 | 注解在 Gateway API 中是否有等价能力 |
| 并行部署 | 新旧入口同时存在，只切一条低风险路由 | 请求头、超时、证书、日志与指标一致 |
| 灰度 | 按 Host、Path、Header 或权重切流 | 错误率、P99、源 IP/超时行为可对照 |
| 退役 | 停止旧控制器前保留回滚路由 | 连续观察并记录切换与回滚流程 |

Gateway API 不是“更高级就一定要上”：如果集群只有一个简单域名和单团队，维护额外 CRD 与控制器也有成本；但只要涉及多团队、多协议或复杂流量治理，就应把职责边界和升级责任写进平台设计。集群升级与入口迁移要分开做变更实验，避免一次操作同时改变控制平面和流量路径。
### 第 31 课 `【核心必学】` StorageClass、PVC 与 StatefulSet：有状态应用的持久性不等于高可用
**一句话：有状态应用的持久性不等于高可用。**

- StorageClass 描述动态供给卷的 provisioner、参数、回收策略、拓扑和绑定模式；PVC 是请求/绑定，PV 是集群卷对象。
- Delete/Retain 回收策略、WaitForFirstConsumer、访问模式（RWO/ROX/RWX/RWOP）与实际存储能力必须核对，很多云盘只在单节点可挂载，Pod 跨节点重建会卡在多挂载或附加失败。 加密、快照、扩容和跨区复制是存储层能力，不随 StatefulSet 自动获得。

- StatefulSet 提供稳定身份、序号与 PVC 模板，不保证数据库主从、备份或复制正确；PodManagementPolicy、updateStrategy、partition 与 headless Service DNS 影响启动、升级和发现。
- 有状态滚动更新要确认数据兼容和 quorum，不能同时重启多数节点。 PVC 删除和 namespace 删除可能触发云盘/数据清理；Finalizer 与备份流程需验证。

- 验收在测试集群模拟 Pod 漂移、节点故障、PVC 扩容、快照恢复和删除回收，记录挂载事件、数据一致性、恢复时间与费用。 明确哪些状态在数据库/对象存储，哪些在本地卷；应用需有备份、校验、迁移和恢复演练。 不要把 StatefulSet 当“数据库高可用按钮”，也不要在不了解卷拓扑时做跨 AZ 强调度。
### 第 32 课 `【核心必学】` NetworkPolicy：从默认互通到最小东西向隔离
**一句话：NetworkPolicy：从默认互通到最小东西向隔离。**

- Kubernetes 默认常允许 Pod 之间互通，NetworkPolicy 通过 pod/namespace/ipBlock 选择和 ingress/egress 规则限制流量，但依赖 CNI 支持与执行；策略未生效时会出现“YAML 看着拒绝、流量仍通”。
- 策略是允许列表叠加：某个 Pod 被任一策略选中后，默认变为拒绝未允许方向，多个策略的允许取并集，而不是按顺序覆盖。 DNS、健康检查、监控采集、网关和数据库都要显式允许。

- namespace 标签、Pod 标签、端口与协议要准确，Ingress Controller/Service NAT（内网多设备共用公网 IP 转换） 与 sidecar 可能改变源 IP，不能只按客户端 Pod IP 写死。
- Egress 限制能降低数据外传，但域名需要 DNS 解析与 IP 变化策略；默认拒绝应先在观察/审计环境梳理流量，再分批上线，确保管理面、日志和备份不被切断。 网络策略不能替代认证，也不能保护非 Pod 的外部数据库连接。

- 验收在隔离测试命名空间验证允许服务、拒绝未授权 namespace、DNS、监控和出口路径，抓取策略命中/CNI 日志与连接结果。 策略变更进入 Git，带 Rollback；关键服务不要同时在多 namespace 添加矛盾规则。
- 真实事故先确认是否策略导致，再临时最小放行并审计，不删除全部 NetworkPolicy 后忘记恢复。
### 第 33 课 `【核心必学】` RBAC 最小权限：ServiceAccount、Role 与 ClusterRole 的边界
**一句话：ServiceAccount、Role 与 ClusterRole 的边界。**

- RBAC 区分用户/组/ServiceAccount、Role/ClusterRole 与 RoleBinding/ClusterRoleBinding，权限是动作 + 资源 + API group + namespace 的组合，默认无权限，但聚合/默认角色可能很宽。
- 应用 ServiceAccount 只应读取自己的 ConfigMap/Secret（如需）和必要资源，不能默认暴露 `list/get secrets`；CI 发布身份不能拥有创建 ClusterRoleBinding、读取所有 namespace Secret 或删除节点的能力。

- `create` Pod 权限在能挂载任意 ServiceAccount/卷的集群里可能间接提升到高权限，`escalate`、`bind`、`impersonate`、`*` 资源/动作尤其危险。
- Role 只作用 namespace，ClusterRole 可被绑定为 namespace 权限或集群权限，先理解绑定范围；内置 ClusterRole 如 cluster-admin 不随意绑定普通用户。

审计 RBAC 时结合 `kubectl auth can-i --as`（仅在授权测试集群）与 API 审计，不用只读 YAML 猜效果。

验收创建只读、部署、应用运行、数据库访问与平台管理员测试身份，做允许和拒绝用例。ServiceAccount Token 要限制自动挂载、有效期/受众，集群升级也要检查短令牌与投影卷兼容。离职/过期绑定清理有负责人；不要把宽泛 kubeconfig 存进 Git 或共享浏览器。
### 第 34 课 `【核心必学】` Pod Security Standards 与容器运行时：非 root、只读与能力收缩
**一句话：非 root、只读与能力收缩。**

- Kubernetes Pod Security Standards 以 Privileged/Baseline/Restricted 分级约束特权、hostPath、hostNetwork、能力、非 root、seccomp/AppArmor/SELinux 等；通过 namespace label/准入使用时要确认集群版本和支持控制方式。

Restricted 不是完美安全，而是基线：应用仍需镜像信任、漏洞修复、运行时检测和 NetworkPolicy。不要把 securityContext 当作装饰，它会影响文件权限、端口、日志卷与数据库启动。

- 非 root `runAsNonRoot` 要求镜像文件和运行用户匹配，`allowPrivilegeEscalation=false`、drop ALL capabilities、readOnlyRootFilesystem 与 tmp 卷可以降低攻击面，但某些应用需要特定 UID、端口或本地缓存，不能一刀切造成大量 CrashLoop。

hostNetwork/hostPID/privileged 只在明确系统组件、最小节点与审批下使用；seccomp 默认配置可减少系统调用风险，但需要验证兼容性。

- 验收在测试 namespace 应用 Baseline/Restricted，确认违规 Pod 准入被拒、合法非 root 服务可用、日志卷和探针路径正常。 检查镜像以 root 运行、特权容器、hostPath 与可疑能力清单位。
- /etc/passwd、CA、临时目录挂载要按最小权限；修复后再做渗透/越权验证，不能为通过门禁而关闭安全策略或改为 privileged。
### 第 35 课 `【核心必学】` 四大故障手册：CrashLoop、OOM、ImagePull 与 Pending
**一句话：CrashLoop、OOM、ImagePull 与 Pending。**

- CrashLoopBackOff 看 `kubectl describe pod` 的 Last State/ExitCode/Events，再看 `kubectl logs --previous`，区分配置错误、依赖不可用、启动命令/权限与探针误杀；退出码 137 常是 OOM 或强制杀，但需看 reason/cgroup 与事件，不能只凭数字。

OOMKilled 核对 memory limit、requests、运行时堆、缓存与并发，先降流/回滚，再修限额或泄漏。ImagePullBackOff 查镜像名/digest、仓库地址、imagePullSecrets、节点网络/DNS、架构与仓库配额；不要把凭据打进日志。

- Pending 先看 scheduler Events：requests 是否超过节点余量、污点/容忍、nodeSelector/亲和、PVC 是否绑定、拓扑/资源配额；有时是节点不可用或 StorageClass 无 provisioner。
- 排查从只读 `get/describe/events/logs` 开始，诊断容器网络用受控临时 Pod 并限制权限与命名空间。 不要在不知原因时 delete node、清空所有 Evicted Pod 或强制调度有状态工作负载。

验收对四类故障各构造一个可控最小复现，记录第一命令、关键字段、止血和根因修复。恢复后验证 Endpoint、滚动状态、PDB、日志、指标与用户路径；保留失败 Pod 日志/事件直到复盘。任何 OOM/配置错误都不应通过提高 limits 或重启全部 Pod 简单掩盖。
### 第 36 课 `【求职考证】` 综合实战：从 P99 尖刺到安全回滚与复盘
**一句话：综合实战：从 P99 尖刺到安全回滚与复盘。**

- 在自有测试集群部署一个三副本 Web 服务，配 readiness/liveness/startup、合理 requests/limits、HPA 与 PDB、NetworkPolicy、最小 RBAC 和非 root Pod；入口选择 Ingress 或 Gateway API，有状态依赖单独使用 PVC/外部数据库并配置备份。
- 正常流量下建立 SLO、CPU 节流、内存、请求、错误和延迟基线。

- 依次注入五种故障：坏镜像、探针误配、CPU limit 导致节流、PVC 不可绑定、非授权 Pod 网络访问。 对每个故障记录现象、事件、日志、指标、止血动作、回滚与恢复证据，证明坏版本不会接流量、PDB 不被破坏、跨 namespace 访问被拒绝。
- 最后模拟一次发布事故：先回滚，再沿探针/QoS/存储/网络/RBAC 证据定位根因，输出无指责复盘与行动项。

- 最终自检回答：为什么 liveness 不能依赖数据库？ 为什么 CPU 超 limit 表现为变慢而非必杀？ requests 与 QoS/调度/驱逐有何关系？ Gateway API 和 Ingress 的角色差异是什么？ PVC 删除和 StatefulSet 高可用边界是什么？
- NetworkPolicy 与 RBAC 分别控制什么？ 只有能用测试输出和事故 Runbook 回答，而不是只说术语，才算达到可上岗与交接程度。

- 最后把演练整理成可交接的岗位证据，而不是只留下几张命令截图：列出集群版本与节点条件、每个 Deployment 的镜像 digest、探针参数、requests/limits、QoS、PDB、HPA 目标、入口类型、存储拓扑和 NetworkPolicy 选择器，说明每项为什么与业务风险匹配。
- 对每类故障写清第一个只读命令、需要保存的 Events 与日志、止血阈值、回滚命令以及恢复后的验证项；把无权限操作、依赖团队和高风险步骤标为升级点，避免交接者临场猜测。

- 复盘中还要检查监控盲区：探针失败是否能在用户报错前告警，CPU 节流和内存工作集是否带 workload 与 namespace 维度，Gateway 日志能否定位真实客户端，NetworkPolicy 拒绝是否可观测，PVC 与证书容量是否有提前量。
- 每一项行动都指定 owner、截止时间与复验命令，未完成项不得用“以后注意”含糊结案。 只有下一次值班者能按 Runbook 独立复现并证明安全回滚，综合实战才算达到生产交接要求。

#### Lv1｜零基础最小版（Kubernetes YAML）

**做什么**：部署一个非 root、带就绪/存活探针、资源限额与 DisruptionBudget 的订单 API，先让发布可观测、可滚动、可在节点维护时保住容量。Kubernetes 版本以集群官方受支持版本为准。

```bash
mkdir -p k8s-sre && cd k8s-sre
kubectl version --client
cat > orders-api.yaml <<'YAML'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: orders-api
spec:
  replicas: 3
  strategy:
    rollingUpdate:
      maxUnavailable: 0
      maxSurge: 1
  selector:
    matchLabels: {app: orders-api}
  template:
    metadata:
      labels: {app: orders-api}
    spec:
      # 非 root 运行，减少容器逃逸后的主机权限面
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
      containers:
        - name: api
          image: ghcr.io/example/orders@sha256:REPLACE_WITH_DIGEST
          ports: [{containerPort: 8080}]
          # 两类探针职责不同：ready 决定接流量，live 只决定是否重启
          readinessProbe:
            httpGet: {path: /readyz, port: 8080}
            periodSeconds: 5
          livenessProbe:
            httpGet: {path: /healthz, port: 8080}
            periodSeconds: 10
          resources:
            requests: {cpu: 100m, memory: 128Mi}
            limits: {cpu: 500m, memory: 256Mi}
---
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: orders-api-pdb
spec:
  minAvailable: 2
  selector:
    matchLabels: {app: orders-api}
YAML
```

执行 `kubectl apply --dry-run=server -f orders-api.yaml` 与 `kubectl get deploy,rs,pod -l app=orders-api`。预期输出：3 个 Pod 全部 `Running` 且 `Ready 1/1`，滚动期间可用实例不少于 2。

**故意改错看坑**：把 `readinessProbe` 路径误写成不存在的 `/ready`，Deployment 会一直 `Available=False`，即使容器进程还活着。原因是存活不等于可接流量；修法：核对服务真正暴露的 `/readyz` 及其依赖状态，再观察 `kubectl describe pod` 事件。

#### Lv2｜进阶升级（正规大厂分层结构）

```text
k8s-sre/
├── base/
│   ├── deployment.yaml      # 副本、探针、资源与非 root
│   ├── service.yaml         # 稳定服务发现
│   ├── pdb.yaml             # 节点维护最低可用数
│   └── network-policy.yaml  # 默认拒绝、显式放行
├── overlays/
│   ├── staging/             # 1 副本、低成本、隔离账号
│   └── prod/                # 3 副本、摘要固定、严格配额
├── policies/
│   ├── resource-quota.yaml  # 命名空间资源边界
│   └── pod-security.yaml    # 受限安全基线
├── scripts/rollback_gate.py # 依据错误率决定继续/回滚
└── runbooks/                # P99、CrashLoop、OOM 与回滚
```

| 分层 | 职责 | 失败边界 |
| --- | --- | --- |
| `base/` | 统一 Deployment、探针、PDB 与默认拒绝网络策略 | 缺资源限额或未配非 root 不得上 prod |
| `overlays/` | 区分 staging 与 prod 的副本、摘要和配额 | 禁止绕过 overlay 评审直接改 prod |
| `scripts/rollback_gate.py` | 按错误率与 P99 自动判定继续或回滚 | 指标越界自动回滚，禁止带病继续放量 |

`scripts/rollback_gate.py` 把发布指标转成明确动作：只有错误率与延迟同时健康才继续，否则自动回滚而不是继续等：

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class CanaryMetrics:
    stage: str
    requests: int
    errors: int
    p99_ms: int
    baseline_p99_ms: int

def decide(metrics: CanaryMetrics, min_requests: int = 200) -> tuple[str, str]:
    # 样本不足时保持暂停，不能拿几十个请求的偶然结果宣布发布成功
    if metrics.requests < min_requests:
        return "HOLD", "insufficient_samples"
    error_rate = metrics.errors / metrics.requests
    # 任一红线命中都回滚，避免只看平均延迟而忽略错误洪峰
    if error_rate > 0.01:
        return "ROLLBACK", f"error_rate={error_rate:.3%}"
    if metrics.p99_ms > metrics.baseline_p99_ms * 1.25:
        return "ROLLBACK", f"p99={metrics.p99_ms}ms"
    return "PROMOTE", "healthy"

cases = [
    CanaryMetrics("10pct", 250, 1, 120, 110),
    CanaryMetrics("10pct", 250, 8, 180, 110),
    CanaryMetrics("10pct", 50, 0, 100, 110),
]
for item in cases:
    action, reason = decide(item)
    print(f"{item.stage}: {action} {reason}")
assert [decide(item)[0] for item in cases] == ["PROMOTE", "ROLLBACK", "HOLD"]
```

预期输出：

```text
10pct: PROMOTE healthy
10pct: ROLLBACK error_rate=3.200%
10pct: HOLD insufficient_samples
```

#### Lv3｜准上线加固清单（Production Readiness Gate）

- [ ] **配置隔离**：数据库口令、API Token 用 Secret/外部密钥系统注入，不写进 ConfigMap 或镜像；`.env.example` 不存真实值。
- [ ] **可观测**：Pod 日志输出结构化 JSON，带 `request_id`/`trace_id` 并脱敏；暴露延迟、错误、饱和度和业务指标，监控 `CrashLoop`、OOM、探针失败。
- [ ] **稳定性**：设置 requests/limits、PDB、优雅终止 `terminationGracePeriodSeconds`；应用响应 `SIGTERM`；HPA 与节点扩容阈值要匹配。
- [ ] **安全底线**：非 root、只读根文件系统、默认拒绝网络策略、最小 RBAC；镜像按 digest 固定并扫描，禁止 `privileged: true`。
- [ ] **发布与回滚**：滚动 `maxUnavailable=0`，金丝雀样本与错误率/延迟门禁共同决定推进；保留上一 ReplicaSet/镜像摘要可秒级回退。
- [ ] **常规演练**：定期演练节点驱逐、Pod OOM 与数据库超时；演练报告必须包含触发时间、止损动作和恢复验证。

**可测验收**：① 节点维护时可用副本始终不少于 2；② 金丝雀错误率达到 3.2% 时 30 秒内触发回滚，样本不足时保持暂停而不误发布。

简历量化表述：配置 3 副本、PDB、探针与金丝雀门禁，在节点驱逐下维持 2 个可用实例，并将错误率超线发布自动回滚响应压到 30 秒内。

## 附录 A–C：核心速查与生产模板
### A. K8s 核心概念大白话速查表
| 对象 | 大白话 |
| --- | --- |
| `Pod` | 最小调度单元（通常装 1 个主容器，共享 IP） |
| `Deployment` | 无状态服务副本与零停机滚动发布管家 |
| `Service` | 给随时换 IP 的一组 Pod 提供永久固定内部域名与负载均衡 |
| `Ingress` | 七层域名/路径路由与 HTTPS 对外大门 |
| `ConfigMap / Secret` | 非敏感配置文件 / 敏感凭据对象（默认仅 Base64，禁明文入 Git） |
| `HPA / PDB` | 自动弹性扩缩容开关 / 滚动升级保底存活副本护栏 |

### B. 5 大高频运维踩坑清单
1. 忘了写 `resources.requests/limits`，一个内存泄漏 Pod 拖垮整台物理节点。
2. 把外部数据库检测塞进 `livenessProbe`，DB 抖动 3 秒导致全集群健康后端被杀光雪崩。
3. 生产用 `:latest` 镜像标签，出故障永远搞不清线上到底跑的是哪次提交。
4. 只盯平均延迟，完全忽略卡死 1% 核心买单用户的 **P95 / P99** 长尾延迟。
5. 从未演练过 `etcd` 和数据库冷备恢复，“以为开了自动备份”真出事恢复不了！

### C. 生产可用 Deployment + 探针 + 资源限制 + PDB 最小 YAML 模板

把下面模板保存为 `api-deploy.yaml`，用 `kubectl apply --dry-run=client -f api-deploy.yaml` 先验证语法再部署：

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: order-api
  labels:
    app: order-api
spec:
  replicas: 2
  revisionHistoryLimit: 5
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 0
      maxSurge: 1
  selector:
    matchLabels:
      app: order-api
  template:
    metadata:
      labels:
        app: order-api
    spec:
      terminationGracePeriodSeconds: 30
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
      containers:
        - name: app
          image: registry.example.com/order-api:1.4.2 # 严禁 latest
          ports:
            - containerPort: 8080
          resources:
            requests:
              cpu: "200m"
              memory: "256Mi"
            limits:
              cpu: "1000m"
              memory: "512Mi"
          readinessProbe:
            httpGet:
              path: /health/ready
              port: 8080
            initialDelaySeconds: 5
            periodSeconds: 5
          livenessProbe:
            httpGet:
              path: /health/live
              port: 8080
            initialDelaySeconds: 15
            periodSeconds: 10
          lifecycle:
            preStop:
              exec:
                command: ["sh", "-c", "sleep 5"]
---
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: order-api-pdb
spec:
  minAvailable: 1
  selector:
    matchLabels:
      app: order-api
```


**常用救火命令速查（只读排查优先）**：

```bash
kubectl get pods -l app=order-api -o wide
kubectl describe pod <pod-name> | tail -n 30
kubectl logs <pod-name> --previous --tail=100
kubectl rollout undo deployment/order-api
```


### 附录：速查表与自查清单（合并）

#### 附录 D：12 个生产级验证工单（K8s 深挖）

#### R3 定向补强 · kubernetes-sre-course

##### 反适用边界：什么时候不要用
- 一个单机后台服务改用进程管理与备份更易维护，不必为了“云原生”搭集群。 Pod 随时重建，不能用 `kubectl exec` 进入改文件作为修复；改用配置化修复，否则重启即丢。 存活探针不能依赖所有下游，否则数据库一慢会把全部 Pod 杀掉；就绪探针表示能否接流量，启动探针保护慢启动。
- 最大资源上限不等于实际所需，过低会 OOM，过高会扰乱调度；PDB 也无助于容量不足。 集群不是备份，etcd 快照只保护集群对象，不保护 PVC 内数据。

##### 官方工具清单
- **`kubectl` 官方命令与 Events/describe/logs**：先看调度、探针、挂载和退出码，不在故障时疯狂重启。
- **Metrics Server 与 kube-state-metrics**：区分节点资源、对象状态与业务指标，HPA 需要指标可用。
- **Prometheus 官方文档与告警规则工具**：按请求成功率和尾延迟设 SLO burn rate，不以 Pod Running 当用户体验。
- **kind/minikube 或云托管官方文档**：隔离演练；版本与功能支持以 Kubernetes 官方最新文档为准。

##### 结构图解：可服务性检查链
```text
┌──────────────────────────┐
│ 调度：资源请求满足?      │
│          │               │
│          ▼               │
│ 启动探针 → 就绪才接流    │
│          │               │
│          ▼               │
│ 流量与依赖；延迟/错误    │
│          │               │
│          ▼               │
│ SLO → 告警→受控回滚      │
└──────────────────────────┘
```

##### 最小实践闭环：一个不可调度故障
- 在本地单节点集群部署带配置、数据库依赖和持久卷的小应用，给合理请求与上限。 先制造镜像拉取失败、错误 Secret 引用和 PVC 未绑定三种故障，逐个用 Events 与 describe 定位；再让 readiness 失败，确认 Service 不送流量，最后触发滚动升级并观察新 Pod 过程。
- 完成证据包括资源公式、探针语义、失败/恢复事件、重启前后配置仍一致、滚动中成功率和回滚命令；不能只用 `kubectl get pods` 显示 Running 宣布恢复。

### D1. Pod 生命周期与优雅终止工单
- 在隔离 namespace 部署一个能记录请求开始/结束并支持 SIGTERM 的服务，设置 3 副本、readiness、preStop 与合理的 terminationGracePeriodSeconds。
- 用持续负载观察滚动更新，要求新 Pod 就绪前不接流量，旧 Pod 进入 Terminating 后停止接新请求并完成在途请求，客户端无 5xx、无中断。

取证包包含 Pod conditions、container status、Events、Endpoint 变化、应用日志、请求 tracing 和客户端错误统计。

- 再注入 initContainer 失败、readiness 永久失败和应用忽略 SIGTERM 三种异常。 前者确认主容器不启动且事件明确，中间确认流量不进入坏 Pod 而不反复重启，后者在超时后被终止但会丢在途请求，记录为何需要修应用而不是延长所有优雅期。
- 检查 finalizer 与悬挂资源，确认普通删除不会留下孤儿卷或网络。

工单必须写清验收阈值、观察窗和失败时回滚方法；不能用 `kubectl delete --force` 制造表面成功。最后将探针、生命周期和客户端结果写入 Runbook，并让下一位值班者据此复现。

### D2. 探针误配与雪崩防护工单
- 构造一个依赖外部数据库的测试服务：初始配置把数据库检查放入 liveness，并让数据库短时超时。 预期所有健康 Pod 被同时重启，形成雪崩。
- 随后把 liveness 改成只判断本地事件循环/死锁，readiness 才表达是否可接流量，并加 startup 保护慢启动；重新注入依赖故障后，应只摘除未就绪副本，进程不必全部重启。 确认 Kubernetes 不会把依赖恢复自动等同于应用就绪，需由 readiness 和重试正确过渡。

- 记录探针请求的耗时、频率、失败阈值、超时与日志，证明探针不会打爆业务或数据库，也评估它自身故障时的影响。 对零副本、全部未就绪、探针端口错误、证书或非 root 权限错误分别演练；检查 Service Endpoint 与错误率。 工单验收要求同时有正常启动、依赖抖动、恢复、进程死锁与滚动升级证据。
- 修复后增加探针失败率/重启循环告警与 Runbook，不能为了通过演练把 liveness 改成永远返回 200，也不能删掉 readiness 让坏 Pod 接流量。

### D3. QoS、CPU 节流与内存 OOM 工单
- 用 CPU 密集型测试服务分别设置低 CPU limit、合理 limit 和不设 limit，在相同负载下记录吞吐、P50/P99、container_cpu_cfs_throttled_periods、节点 CPU 和错误。
- 解释为什么 CPU 超限会被节流而 memory 超限会 OOMKilled；检查 requests 如何影响调度与 HPA 百分比。

故意让运行时堆接近或超过容器 memory limit，确认 OOM 退出码、Last State、Events 与日志，再把堆、非堆和缓存预算调到安全余量。

- 建立四种测试 Pod：requests=limits 的 Guaranteed、部分设置的 Burstable、无设置的 BestEffort 及内存超限 Pod。 在隔离节点施加压力并观察调度/驱逐，但不要把测试等同于真实 SLA；记录哪些行为依赖 kubelet、内核、运行时和版本。
- 工单目标是证明“调大 limits”不是万能修复：CPU 需判断并发/节流，内存需判断泄漏/堆配置，同时保证数据库连接不被扩容打满。 验收包含指标、事件、应用日志与用户延迟，不只看 Pod 是否 Running。

### D4. HPA 与 PDB 调节工单
- 部署可压测的无状态服务并配置 HPA；先设置错误的 requests 使利用率基线失真，证明 HPA 不能替代资源校准。 修正后生成持续负载，观察扩容触发、镜像/启动延迟、达到目标吞吐所需时间与 maxReplicas 余量；再减载观察 scaleDown 窗口，确保不会因短时波动来回振荡或断开长连接。
- 为应用连接池设置最大值，证明扩容不会把数据库连接打满；记录不可仅靠 CPU 的延迟场景并设计自定义指标。

- 在同一服务配置 PDB，模拟节点 drain 和滚动升级。 `minAvailable` 过严会阻塞排空，过松会丢容量；验证正常时维护受保护，单节点故障时仍需靠多副本和跨域调度保证可用。 执行一次计划维护，证明管理员知道如何在审批下临时调整 PDB，并在结束后恢复。
- 验收包含 HPA 事件、副本曲线、PDB 状态、Endpoints、客户端错误和容量预算，最后写清何时改副本、何时改资源、何时扩依赖以及何时人工接管。

### D5. 高可用拓扑与反亲和工单
- 准备至少三个带明确 zone/node 标签的测试节点（或用同理可验证的实验集群模拟），部署三副本服务并设置 topologySpreadConstraints 或 podAntiAffinity。
- 用 `kubectl get pods -o wide` 与节点标签证明副本分散到不同失败域；故意把节点或域标记为不可调度，确认仍有容量并记录调度事件。

再设置 required 反亲和但只提供两个可用节点，观察第三个 Pod Pending，说明硬约束如何降低可用性。

- 评估 preferred 软约束在资源不足时的退化、maxSkew 与滚动升级临时多出一个 Pod 的影响、PDB 与 drain 的配合。 对有状态本地盘服务演练拓扑限制与卷绑定失败，证明不能简单照搬无状态反亲和。
- 最终工单要列出节点/域清单、资源 requests、调度策略、单域容量、维护步骤和放弃条件；验收不是“没有 Pending”这一瞬间，而是故障域丢失时 SLO 仍保持，并能解释重建时 Pod 去哪里以及数据是否可用。

### D6. Ingress 迁移 Gateway API 工单
- 选择一个测试入口，记录现网 Ingress 的主机、路径、TLS 证书、重定向、超时、重写、WebSocket/gRPC 与真实源 IP 行为。 搭建兼容版本的 Gateway API 控制器与 Gateway/HTTPRoute，按最小权限划分 Gateway 管理者与 Route 拥有者。
- 并行期间使用不同测试 Host 或端口，避免 DNS/证书/规则冲突；逐项对比路由结果、状态码、Header、证书、日志与后端 Endpoint。

- 测试 Host/SNI 不匹配、证书错误、路径重写、跨 namespace 引用、无权限团队创建 Route 与删除 Gateway 的影响。
- 确认 Gateway listener 的 allowedRoutes、TLS secret 引用和 namespace 权限不会形成越权，HTTP→HTTPS 不循环，客户端真实 IP 只信任已知代理。

迁移按健康检查、内部流量、少量公网、全量推进，每一步有回退 Host/网关的明确方法。工单验收必须列 Ingress 控制器注解差异和 Gateway API 版本/CRD 要求；不要只比较 YAML 行数，也不要删除旧入口后才首次验证证书与长连接。

### D7. 有状态存储恢复工单
- 以隔离集群中的测试数据库/队列为对象，使用 StorageClass 动态供给 PVC 与 StatefulSet，记录卷访问模式、拓扑、回收策略、加密、快照与备份实现。
- 检查 StorageClass 参数与云盘实际能力，特别是 RWO 卷跨节点重建、WaitForFirstConsumer、扩容、快照恢复和删除命名空间的行为。

故意让 Pod 漂移到不同节点，观察 Multi-Attach/Volume attach 失败，明确单可用区卷与高可用的差异。

- 生成一致备份后，在另一个 namespace/集群恢复数据，启动应用并核对记录数、校验和与事务。 测试 PVC 删除、StatefulSet 缩容再扩容、滚动更新和 quorum 恢复，确认不会因 partition/updateStrategy 同时重启多数节点。
- 记录 RPO/RTO、快照与备份费用、访问权限和加密密钥依赖。

工单结论要明确哪些资源受 GitOps 管理、哪些数据不在 Git 中、恢复时谁审批密钥与网络入口，不能把 StatefulSet 或 StorageClass 误称为自动数据库高可用。

### D8. NetworkPolicy 隔离与 DNS 工单
- 在测试 namespace 部署前端、后端、数据库、监控采集器和 DNS，先应用默认拒绝策略，再按团队最小允许逐项打开流量。 验证前端只能访问后端端口，后端只能访问数据库与必要 DNS，未授权 namespace 被拒，监控仍能抓取、健康探针可用。
- 记录 CNI/策略命中或日志与连接结果，说明 NetworkPolicy 的默认行为与多策略并集语义，确保不是只写 YAML 就宣称生效。

- 演练 DNS 被意外阻断、Ingress 源 IP 与 Pod IP 不一致、sidecar/Service NAT、出口访问外部 API、节点到 Pod 的管理流量。 对 egress 使用 DNS 名称与动态 IP 时，要有可维护方案与日志，不要把所有出口永久开放。
- 验收包含允许/拒绝矩阵、抓包或连接证据、故障时最小放行和回滚。

确认网络策略只影响支持的网络层，应用认证、数据库授权和 TLS 仍必须独立存在；删除策略会被审计且不会长期停用整个集群隔离。

### D9. RBAC 正负向授权工单
- 创建应用 ServiceAccount、只读开发者、namespace 发布者、平台管理员与 CI 角色，为每个角色写预期矩阵。
- 用授权环境中的 `kubectl auth can-i` 和实际 API 请求测试：应用不能读其他 Secret、开发者不能改 RoleBinding、发布者不能读所有 namespace Secret、CI 不能创建 ClusterRoleBinding 或进入特权 Pod。

特别检查 create Pod、attach/exec、port-forward、impersonate、escalate/bind 等容易被低估的权限，确认不会形成提权链。

- 检查默认 ServiceAccount token 自动挂载、云端工作负载身份、Secret 与 ConfigMap 的访问，测试过期身份和离职账号是否撤销。 审计所有 ClusterRoleBinding、通配符与高权限组，按最小权限修复；修复期间用测试证明业务仍能运行。
- 验收记录身份、namespace、动作、资源和允许/拒绝结果，并抽查 API 审计日志能否追溯。

不要把 kubeconfig 放入仓库、日志或聊天，也不要以“UI 看不到按钮”当权限控制；RBAC 与入口/WAF/NetworkPolicy 各自边界必须说清。

### D10. Pod Security Standards 工单
- 在测试 namespace 从 Baseline 到 Restricted 逐步收紧准入，准备故意违规的 root、privileged、hostNetwork、hostPath、额外 capabilities 与未限制 seccomp Pod，确认被拒绝并保留清晰策略原因。
- 再部署合法非 root 服务，设置 runAsNonRoot、allowPrivilegeEscalation=false、capabilities drop ALL、readOnlyRootFilesystem、seccomp 与必要 tmp/日志卷，验证探针、证书、文件权限和运行时正常。
- 不要用强制 privileged 或关闭策略解决镜像缺陷。

- 记录从镜像构建到运行时的 uid/gid、端口、文件系统写路径、初始化脚本与卷权限，区分应用设计和安全策略的真实需求。 检查 hostNetwork/privileged 是否只用于必要系统组件、来源是否可信、节点范围是否最小。 验收包含违规拒绝、合法服务稳定、日志可读、升级不破坏旧工作负载和审计告警。
- 提示：Restricted 与各版本支持细节变化，部署前查当前集群官方文档；安全策略不能替代镜像漏洞修复、NetworkPolicy、RBAC 与运行时检测。

### D11. 四大故障的可重复演练工单
- 分别创建 CrashLoopBackOff、OOMKilled、ImagePullBackOff 与 Pending 四个测试 Pod，要求每个故障都有独立原因：错误启动命令、低于运行时的 memory limit、错误私有镜像凭据/架构、requests 超节点余量或未绑定 PVC。
- 值班者只能按 `get→describe→events→logs --previous→检查对象/Scheduler/PVC` 的只读路线定位，记录第一条证据、误判点和最安全的止血动作；不得一开始就删除节点或强制调度。

- 恢复后验证 Deployment 滚动、Endpoints、PDB、探针、日志、指标与资源事件都正常，并保留失败对象日志直到复盘完成。
- 对 OOM 讨论内存 limit、JVM/运行时非堆和并发泄漏；对 ImagePull 讨论 digest、imagePullSecrets、仓库配额、节点 DNS/网络与架构；对 Pending 讨论 requests、污点/容忍、亲和、配额、PVC 与拓扑。

验收由未见答案者仅凭事件输出根因和下一步，不能只看 STATUS 名称。最后把命令、判断树、误区和回滚写进 Runbook。

### D12. 综合发布事故毕业工单
- 在隔离集群搭建完整服务栈：入口 Ingress/Gateway、Deployment/Rollout、三副本跨域、探针、requests/limits、HPA、PDB、PVC 状态服务、NetworkPolicy、最小 RBAC、Pod Security 与 Metrics/Logs/Traces。
- 建立正常基线后，连续注入坏镜像、探针误杀、CPU limit 节流、数据库连接/迁移异常与未授权网络访问。

每个事件都要保留 Git revision、YAML 渲染、集群事件、指标曲线、日志、Trace、Endpoint、回滚和恢复时间。

- 第一原则是先止血，再沿生命周期与控制面证据定位根因；坏版本不应接流量，Health 不以单点绿色代替 SLO，扩缩和 Store 资源不能把数据库打满，策略不能被为通过门禁而关闭。 结束后输出无指责复盘，涵盖检测、响应、恢复、容量、安全与文档五类行动项，每个有 owner、期限和验证方式。
- 最后由同伴依据 Runbook 重现一次故障并检查证据，才算达到 36 课加厚后的生产级交接标准。

#### 附录 E：生产 YAML 审阅模板

### E1. 工作负载与滚动策略
- 先确认对象类型：无状态用 Deployment，持续身份与存储用 StatefulSet，短任务用 Job/CronJob，需要复杂发布用 Rollout；不要为了“高级”把无状态服务改成有状态。
- 检查 replicas、selector、labels、template、image digest、command/args、port、serviceAccountName、restartPolicy 与 terminationGracePeriodSeconds。

selector 一旦创建通常不可变，标签必须与 Pod template 匹配，image 禁止只用可漂移 tag。

- 滚动策略要明确 maxUnavailable/maxSurge、minReadySeconds、progressDeadlineSeconds 与回滚命令，评估升级时额外占用的 CPU、内存、数据库连接和 PDB。
- Deployment 不管理数据迁移，坏 schema 可能让“回滚镜像”也失败；迁移遵循兼容顺序并单独备份。

检查 CronJob 并发策略、错过调度、超时与重试，避免多个实例重复副作用。审阅结果以渲染后的最终 YAML 为准，附上资源 owner、变更窗口、监控查询和回退步骤；任何没有清楚退出路径的对象都不得进入生产。

### E2. 生命周期与健康检查
- 启动慢的服务必须考虑 startupProbe，防止 liveness 在预热阶段不断杀容器；readiness 决定 Pod 是否进入 Service/Endpoint，可检查本地依赖与启动完成标志，但不要执行昂贵、会改变状态或依赖所有下游的业务操作；liveness 只检查本进程是否进入不可恢复死锁/崩溃，不应因数据库短暂抖动杀全部副本。
- 探针端口、路径、Host、TLS、认证、超时、周期、失败阈值和初始延迟要与真实代码版本匹配。

- 确认应用能优雅处理 SIGTERM、停止接受新连接、完成在途请求，preStop 与应用摘流配合，terminationGracePeriodSeconds 覆盖最坏正常退出时间而不是无限延长。 探针请求应可被低权限使用且不写敏感数据，频繁失败要有事件与告警。
- 验收包含启动、慢启动、依赖失败、恢复、滚动更新、强制终止和探针误配案例；不能通过永远返回 200、删除 readiness 或把外部依赖检查放进 liveness 来“避免报警”，那会把坏实例留在流量路径中。

### E3. requests、limits 与运行时
- 每个长期 Pod 应定义 CPU/内存 requests，limits 的取舍依据压测与 SLO：CPU 超 limit 会被节流而不一定重启，过低会让延迟和吞吐恶化；内存超 limit 会 OOM，堆与非堆、线程栈、缓存和 page cache 要放在容器预算内。
- 核对 QoS 类别、节点可分配资源、系统保留与超卖程度，确认调度后不会因多个大 Pod 同时启动把节点压垮。 数据库连接池、线程数与副本扩缩联动，HPA 目标利用率不能建立在错误 requests 上。

- 读取容器级 CPU throttling、working set、缺页、OOM、重启和请求延迟，而不是只看生产利用率均值。 JVM/Go/Node/Python/数据库有各自内存与 GC/线程模型，优化以运行时指标为依据；不要盲目照抄“80% requests”或固定 limit。
- 验收包含资源压力、单 Pod 峰值、滚动更新瞬时双份资源、HPA 扩容和节点维护。

修改限额后观察长窗口再宣布完成，并保存前后结果；若扩容只是把数据库连接或存储 IO 打满，应先解决容量链路而不是继续加副本。

### E4. 调度、拓扑与中断
- 列出节点标签、污点/容忍、可用区、节点池与容量，对照 nodeSelector/affinity/anti-affinity/topologySpreadConstraints，确认约束在正常、扩容、节点维护和单域故障时都能满足。
- preferred 允许降级，required 硬约束可能让 Pod Pending；反亲和要确保足够候选节点并评估滚动升级额外 Pod。 priorityClass 只留给有明确业务价值的系统/关键组件，避免抢占饿死其他租户。

- PDB 保护自愿中断，但要与副本数、minAvailable/maxUnavailable、HPA 和节点 drain 联合验证；PDB 不能阻止节点宕机，也不能替代数据备份。 节点维护先检查容量、守护 Pod、DaemonSet、有状态卷与网络，控制并发 drain，确保应用仍有 SLO。
- 验收记录每个副本实际节点/域分布、单域丢失后的容量、扩缩延迟、Pending 事件与人工接管点。 若高可用只在纸面上，副本再多也可能同时在一个节点或一个卷拓扑里，审阅必须用实际调度输出证明。

### E5. Service、Ingress 与 Gateway
- Service 的 selector、targetPort、port、protocol、type、sessionAffinity 与 EndpointSlice 必须匹配；headless Service 与 ClusterIP 语义不同，StatefulSet 稳定 DNS 要验证。
- Ingress 或 Gateway API 的 Host/SNI、路径、TLS secret、重定向、超时、重写、WebSocket/gRPC、请求体限制和真实客户端 IP 要与证书与后端协议一致。 入口资源由平台团队还是应用团队管理、跨 namespace 引用与允许路由、资源配额和准入要明确。

- 安全上不能在入口处泄露管理路径、允许任意 Host 路由或信任客户端伪造的 Forwarded 头；TLS 终止位置、后端重加密、WAF/限流和日志归属写进架构。 迁移 Ingress 到 Gateway API 先影子验证路由/证书/长连接，按流量分批切换并可回退，不同控制器注解不可假设兼容。
- 验收包含未授权 namespace、错误证书、路径冲突、后端未就绪、超时和访问日志。

Service 和入口只是流量规则，NetworkPolicy、认证与后端 RBAC 仍要独立提供纵深，不能用单一网关宣称全部安全。

### E6. 存储、数据与回收
- 逐项确认卷类型、StorageClass、访问模式、绑定模式、拓扑、容量与扩容、回收策略、加密密钥、快照/备份、复制和恢复点。 RWO 本地/云盘通常不能在多节点同时挂，Pod 漂移会等待挂载或数据不可达；StatefulSet 稳定身份不等于数据库高可用，主从、quorum、复制延迟和脑裂必须由应用/数据系统设计。
- PVC 模板、namespace 删除、finalizer、云盘生命周期和备份保留要一起评审。

- 初始化容器/启动脚本不可在高可用副本上重复破坏数据，迁移需幂等、锁与兼容 schema。 检查临时目录、日志卷、只读根文件系统、fsGroup/权限、磁盘空间/inode 和容量告警；数据恢复要在另一个 namespace 或集群实测并核对校验和。
- 回收策略为 Delete 的核心数据必须有独立备份与 prevent_destroy/删除保护，但保护也可能阻碍合法清理，需要有审批和演练流程。

验收输出恢复 RPO/RTO、备份加密/权限、失败时影响范围及 owner，禁止在未验证卷拓扑和恢复的情况下承诺高可用。

### E7. NetworkPolicy、RBAC 与 Pod Security
- 先画 Pod 之间的允许矩阵：入口、应用、数据库、缓存、DNS、监控、日志、备份与外部 API，再为 ingress/egress 写最小策略。
- 确认 CNI 支持 NetworkPolicy、实际源 IP/NAT/sidecar 语义与多策略并集，测试未授权 namespace 被拒绝、DNS 与探针可用；策略不能替代应用认证、TLS 或数据库授权。

RBAC 按身份和 namespace 最小授权，特别审计 create Pod、exec、port-forward、Secrets、impersonate、escalate/bind 等高影响动作及 ClusterRoleBinding。

- Pod Security Standards 与非 root、禁止提权、capabilities drop、只读根文件系统、seccomp/AppArmor/SELinux 配套，但不要为通过策略而使用 privileged。
- 检查镜像来源、漏洞、运行时检测、ServiceAccount token 自动挂载与云工作负载身份；敏感 Secret 不进入 Git/日志/环境快照。

验收用正负向测试证明合法服务可运行、越权被拒、策略不是只存在 YAML 而未生效，记录错误原因、审计与最小应急放行。任何长期白名单、豁免或 cluster-admin 绑定都需负责人和到期时间。

### E8. 可观测性与回滚闭环
- 为每个工作负载定义用户 RED、资源 USE、业务成功/失败、Pod 重启、OOM/节流、探针、Deployment/Rollout、PDB、存储容量、NetworkPolicy 拒绝与入口状态指标；日志含 service/env/version/trace_id 且脱敏，Trace 属性不含秘密，Sample/Exemplar 配置可信。

告警要基于 SLO 与可行动条件，附 Runbook、owner、分组和抑制；无数据、抓取失败和全部未就绪不能显示为健康。

- 发布流保留渲染 YAML、镜像 digest、Git commit、审批、事件、同步与 rollout 状态；回滚先暂停扩大、切流或撤流量，再恢复上一兼容制品，数据库按备份/兼容方案处理。 回滚后验证 Endpoint、探针、指标、日志、业务成功、队列与数据一致性，不能只看到 Pod Running。
- 每次演练记录最早信号、检测/恢复时间、误报、缺失数据和行动项；由不同角色按 Runbook 重建现场并核对证据。

审阅通过的标志是团队能在故障前预测影响、故障中安全止血、故障后证明修复，而不是 YAML 字段看起来“齐全”。

#### 附录 F：加厚课程交付记录模板

- 每次完成 K8s 生产深挖或演练，都提交一页可复核记录。 第一部分写范围与版本：集群版本、运行时、CNI、入口控制器、指标后端、实验 namespace 和镜像 digest；明确指出只覆盖测试集群还是已验证生产节选。
- 第二部分写测试矩阵：探针、QoS、调度、HPA/PDB、Gateway、存储、网络策略、RBAC 与 Pod Security 哪些做了正负向，哪些只做静态审阅，哪些尚未验证。

第三部分贴事实证据：关键事件、状态码、Endpoint、CPU 节流、内存/OOM、恢复时间、数据校验与越权拒绝，不粘贴 Token 或完整敏感日志。

- 第四部分写结论与残余风险：哪些问题已修复，哪些依赖集群版本、CNI 或云盘能力，哪些只能在生产维护窗口验证；禁止把“本地 kind 通过”夸大成生产全链路证明。 第五部分写行动项：负责人、截止时间、下一次验证方法和回退方式。
- 最后由非执行者按清单抽查一条正向与一条负向场景，确认结果可复现，并将新增经验回写 Runbook、告警与发布策略。 这样的记录既是课程加厚的验收凭据，也是团队从会使用 kubectl 走向能承担 K8s 生产责任的证据。

- 交付记录还要附一条“未验证清单”：例如尚未在目标版本验证的 Gateway API CRD、不同 CNI 的 egress 行为、特定云盘的拓扑附加、旧内核下的 Pod Security 特性。 未验证不是失败，但不能写成“应该可以”；每项标明需要的环境、风险和计划日期。
- 评审者据此决定是否允许有限生产试点，试点必须有观察窗口、停止阈值、回滚和清晰权限。 只有知识与证据边界同时被记录，团队才能避免把实验结论泛化到所有集群，并让课程内容随着版本演进而持续校准。

加厚后的课程还应保留一条最小生产演练线，每月选一项风险从提交到恢复完整走通，并把结果与上次比较。只有重复验证能证明知识没有因版本升级、人员更替和配置漂移而失效，也才能让值班团队在真正事故中少靠猜测、多靠证据。

每次复验后更新版本适用说明和命令输出示例，删除失效路径；不能把旧截图长期当作当前集群证据。将新增的失败场景加入下一位演练者的必答题，确保改进真正进入日常判断，而不是只封存在文档末尾。

最终验收由技术负责人抽查至少两条正负向记录，核对命令确实可复现、数据未泄露、回滚可用，并把超出范围的能力缺口列入下一次升级计划。

验收通过后也要保留未验证边界、下次复核日期和版本变化触发条件，避免一次通过被误认为永久有效。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. Pod 无限重启？固定三板斧：**`kubectl describe pod`**（看 Events：拉镜像失败/调度不足/OOM？）→ **`kubectl logs --previous`**（看上一个崩掉容器死前遗言。）→ 查 `limits.memory`。
2. 别让 Pod `livenessProbe`（存活探针）去查上游数据库！否则 DB 抖动 3 秒会把所有健康后端全杀重启造成全站雪崩！DB 依赖放 **`readinessProbe`**（摘流量不杀进程。）。
3. 绝不部署 `:latest` 镜像、绝不忘记配 `resources.requests/limits` 与 `PodDisruptionBudget`，发版前先 `kubectl diff`。

### 二、新人最常「交学费」常见问题与排查顺序
> ⚠️ 常见问题：Pod 没配 `requests/limits` 和 `readinessProbe`，上线发版时流量全打进未启动容器报 502 或一节点 OOM 拖垮整机。排查顺序：① `kubectl describe pod` 看 `Events` 定位 Pending/CrashLoop/OOMKilled；② `kubectl logs --previous` 抓上一次崩溃栈；③ 回滚用 `kubectl rollout undo` 先止血再查。

### 三、随身工具箱与老手组合口诀
- k9s（终端交互式 K8s 管理工具，比敲长 kubectl 快 10 倍）
- kubectx / kubens（秒切集群与命名空间，防误删错集群。）
- Helm + ArgoCD（标准化打包与 GitOps 声明式回滚）

> **组合用法口诀**：查障固定口诀：`get pod → describe → logs --previous → exec/netshoot` → YAML 必过 Helm/Kustomize 模板与 dry-run → 配齐探针与 PDB。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`YAML`** | YAML Ain't Markup Language | 靠缩进表示层级的配置文件格式（Docker/K8s/CI 常用） |
| **`K8s`** | Kubernetes | 容器编排系统：自动管大规模容器扩缩容与自愈 |
| **`DNS`** | Domain Name System | 域名系统（互联网电话本）：把网址翻译成 IP 地址 |
| **`RBAC`** | Role-Based Access Control | 基于角色的权限控制：权限挂角色，人进角色 |
| **`OOM`** | Out Of Memory | 内存溢出：程序吃光内存被系统强杀 |
| **`TLS`** | Transport Layer Security | 传输层安全加密协议，给网络连接上锁（SSL 的现代版） |
| **`SLO`** | Service Level Objective | 团队内部的稳定性目标（比 SLA 留缓冲） |
| **`P99`** | 99th Percentile Latency | 99% 的请求都比它快，专门抓最慢 1% 长尾延迟 |
| **`Kubernetes`** | Kubernetes (K8s) | 大规模容器集群调度、自愈与滚动升级平台 |
| **`HTTPS`** | HTTP Secure | 加了 TLS 锁的加密网页协议，防窃听防篡改 |
| **`GitOps`** | GitOps | 把线上 K8s 配置全放进 Git，改仓库自动同步部署 |
| **`gRPC`** | gRPC（高性能内部服务远程调用协议） Remote Procedure Call | 高性能服务间调用框架，微服务内部常用 |
| **`WAF`** | Web Application Firewall | 网站应用防火墙，拦截 SQL 注入、XSS（跨站脚本攻击） 等恶意请求 |


### 精通级毕业验收项目与交付标准（Kubernetes、CI/CD 与 SRE 可观测性实战（36 课 + 6 附录））

- **综合实战任务**：交付一套声明式部署包（Dockerfile / Compose / CI 或 K8s 清单）与告警/回滚剧本。核心检验术语：`API`、`YAML`、`K8s`、`DNS`。
- **安全与边界红线**：云资源启用最小权限与预算告警（FinOps 防账单爆表）。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 提交代码可自动构建验证，新版本健康检查失败时可秒级回滚 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 用 `latest` 标签裸奔上线，不设资源限制和探针导致雪崩 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
