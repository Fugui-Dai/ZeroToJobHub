# Kubernetes、CI/CD 与 SRE 可观测性实战

> **前置知识与本课定位**：请先完成 [《Docker 与云原生运维》](../docker-devops-course/零基础到云原生运维与Docker全能实战教程.html) 与 [《Linux 基础》](../linux-ubuntu-course/Linux_Ubuntu_零基础到求职完整教程.html)。如果说 Docker 是“单个集装箱”，**Kubernetes (K8s)** 就是“全自动调度的超级港口”，**SRE 可观测性** 则是港口 24 小时不眠的雷达监控与应急指挥中心。


## 第一部分：K8s 全景与本地实验集群

### 第 1 课 什么时候真需要 K8s？什么时候千万别硬上

零基础导读：Kubernetes 编排容器，按声明状态调度副本，并用探针、配额、自动扩缩、网络策略和权限维持服务；SRE 用可靠性目标管理风险。它像自动排班的大剧院，演员是新副本，座位是资源，探针看谁还能上场；停电或拥挤时还有疏散顺序，但不能保证每段剧本都正确。

上线前设请求与上限、就绪探针和中断预算，网络政策限制互访；演练节点失效时观察重排、告警和容量，配置与应用问题分开定位。自愈不是任何故障都能修，自动扩缩也不能替代容量与依赖分析；探针写错会反复杀健康实例，RBAC 和网络默认全开则放大攻击面。

#### 1. Kubernetes（第 1 课）：概念来路与适用边界

##### 1.1 Kubernetes（第 1 课）：版本与演进

**Kubernetes** 2014 年由 Google 开源、2015 年发布 1.0，并交给 CNCF 托管。

它用声明式 YAML 描述期望状态，控制循环不断把实际状态拉回期望；Pod 是最小调度单元，Deployment 管无状态副本，StatefulSet 管有状态身份，

##### 1.2 Kubernetes（第 1 课）：运行机制与判断

Service 提供稳定访问入口。

| 时间 | 版本 | 变化 |
| :--- | :--- | :--- |
| 2014–2015 | Kubernetes 开源与 1.0 | 容器编排成为事实标准 |
| 2022 | 1.24 移除 dockershim | 容器运行时接口（CRI）成为必选项 |
| 2023–2025 | 1.28+ | Gateway API、Sidecar 与安全默认持续演进 |

##### 1.3 Kubernetes（第 1 课）：对比与取舍

与虚拟机相比，K8s 提高部署密度与弹性，但网络、存储与权限复杂度更高；与直接跑 Docker Compose 相比，它能跨节点调度与自愈，但小项目未必需要先上集群。

#### 2. 一个可观察的 Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata: { name: api }
spec:
  replicas: 2
  selector: { matchLabels: { app: api } }
  template:
    metadata: { labels: { app: api } }
    spec:
      containers:
        - name: api
          image: registry.example.com/api:1.4.2
          ports: [{ containerPort: 8080 }]
          readinessProbe:
            httpGet: { path: /healthz, port: 8080 }
```

镜像用不可变 Tag（版本或 Git SHA），不要用 `latest`；就绪探针通过后才接流量，存活探针只负责重启，不要把两者写成同一个重逻辑。

#### 3. 常见集群故障

- **CrashLoopBackOff**：看 `kubectl logs --previous` 与 `describe pod` 的退出码；区分配置缺失、依赖不可达与 OOMKilled，不要只加副本数。
- **Pending 调度不出去**：查资源 requests、节点污点/亲和性与 PVC 绑定；`describe pod` 的 Events 通常直接给出原因。
- **RBAC 权限过大**：避免给应用 `cluster-admin` 或默认 ServiceAccount 授权；按命名空间最小权限，并限制 `NetworkPolicy` 的东西向流量。

#### 4. K8s 适用场景与托管集群选型

> **实战去泡沫第一课**：别被一线团队简历焦虑带偏！如果你只有 1–2 台云服务器跑个人项目或中小官网，用 **`Docker Compose + Nginx`** 维护简单十倍、省一半内存且出事 3 分钟修好。

真正值得上 K8s（且优先选托管云 K8s 如 EKS/ACK/GKE 而非手撸裸机）的场景是：

- **数十个微服务需要统一标准化发布与滚动零停机升级； 节点宕机后需要 快速内自动把容器迁移到健康节点自愈； 面临大促潮汐流量需要自动弹性扩缩容； 多团队共用集群需要严格的资源配额与权限隔离！**

#### 5. K8s 架构速懂：总控室（控制平面）vs 码头工人（工作节点）

> **大白话类比**：把 K8s 想象成一个自动化货运港口：
>   - **`kube-apiserver`**：唯一总前台大厅，一切 `kubectl` 命令和内部通信全通过它鉴权登记；
>   - **`etcd`**：港口唯一总账本数据库（集群全部状态存这里，**生产必做定时加密异地快照备份！**）；
>   - **`kube-scheduler`**：智能排班调度员，看哪台工作机器还有富余 CPU/内存就把新集装箱派过去；
>   - **`kube-controller-manager`**：24 小时巡逻保安，你声明“订单服务要一直保持 3 个副本”，一旦挂了 1 个，它立刻自动拉起第 3 个补齐！
> - **工作节点（Worker Node · 干活机器）**：**`kubelet`**（本机工头，听总控命令干活）、**`containerd`**（真正运行容器的引擎）、**`kube-proxy`**（管网络转发）。

#### 6. 用 `kind` 在笔记本搭零成本真集群（Win / macOS / Linux）

不用花几百块买 3 台云服务器！

装好 Docker 和 `kubectl` 后，下载官方单文件 **`kind`（Kubernetes IN Docker）**，一条命令 60 秒在本机起一套标准 K8s 集群：

```bash
kind create cluster --name lab
kubectl cluster-info
kubectl get nodes
# Kubernetes、CI/CD 与 SRE 可观测性实战
```

#### 7. kubectl 救命 5 件套与 Namespace 环境隔离

刚入门先背熟这 5 条每天敲 100 遍的只读与排障命令：

1. `kubectl get pods -A -o wide`：看全集群 Pod 状态、重启次数与落在哪台节点；
2. `kubectl describe pod <name>`：看最底部 **`Events` 事发经过**（拉镜像失败/内存不足/探针失败全写在这。）；
3. `kubectl logs -f <name>`（加 `--previous` 看**上一个刚崩死容器的临终遗言**。）；
4. `kubectl exec -it <name> -- sh`：钻进容器终端排查（生产尽量少改文件，以读查为主）；
5. **Namespace 命名空间隔离**：绝不把所有业务全扔进默认 `default`！按业务/环境切开（`dev / staging / prod-order`），并用 `kubens` 工具防操作错命名空间酿大祸。



### 第 2 课 Pod、Deployment 与声明式 YAML 思维

#### 1. Pod：核心要点与使用条件

> **大白话类比**：**Pod** 是最小调度豌豆荚（通常装 1 个主应用容器，共享同一 IP 与本地存储）；但**永远别直接裸建 Pod**，因为裸 Pod 所在服务器断电后它就彻底死了没人管！

一律用 **`Deployment`** 写声明式 YAML 告诉 K8s 你的**期望状态**（“我要

`order-api:1.4.2`

始终跑

3

个副本，升级时先起新副本就绪后再逐个优雅摘旧副本”）。

升级时先起新副本就绪后再逐个优雅摘旧副本”）。上线翻车 3 秒一键时空倒流：

`kubectl rollout undo deployment/order-api`。

#### 2. Service、Ingress 与网关路由（Pod IP 随时变怎么连？）

每次重启或发版，Pod 的内部 IP 都会重新分配。

- **`Service`（服务发现与四层负载均衡）**：给同一组带相同标签（如 `app: order-api`）的 Pod 提供一个**永不变化的内部固定域名**（如 `http://order-api.prod.svc.cluster.local`），内部微服务全连 Service 名，底层 Pod 怎么重建扩容都无感。
- **`Ingress`**： 把公网域名与路径（如 `https://api.example.com/orders`）路由给对应内部 Service，并搭配 `cert-manager` 全自动签发与续期 HTTPS 证书。
- **`Gateway API`（七层对外大门）**： 把公网域名与路径（如 `https://api.example.com/orders`）路由给对应内部 Service，并搭配 `cert-manager` 全自动签发与续期 HTTPS 证书。

#### 3. ConfigMap 与 Secret（别明文提交 Git。）

- 非敏感配置（日志级别、下游域名、功能开关）放 **`ConfigMap`**，同一套 Docker 镜像跑通开发/测试/生产三套环境。
- 数据库密码、API Key 放 **`Secret`**，但必须牢记一条血泪常识：**K8s 原生 Secret 只是 Base64 编码，并不是加密！** 任何能看 YAML 的人 1 秒 `base64 -d` 还原明文，**严禁把明文 Secret YAML 推上 Git**！生产需配合 `External Secrets Operator` 对接云 KMS/Vault 或使用 `Sealed Secrets` 加密托管。

#### 4. 三大健康探针（`startup / readiness / liveness`）防雪崩精讲

无数生产 502 与全集群雪崩，都是把这 3 个探针搞混了：

- **`startupProbe`（启动探针）**：专门保护慢启动应用（如 Java Spring Boot 需要 40 秒才起来），在它通过前，另外两个探针先别急着动手杀进程。
- **`readinessProbe`（就绪探针）**：失败时 **只把该 Pod 从 Service 流量摘除，绝不杀重启容器**！发版新容器还没准备好、或外部依赖暂时连不上时，靠它保住零 502。
- **`livenessProbe`（存活探针）**：失败时 **直接强杀并重启容器**！只应检测进程本身是否死锁假死，**绝对禁止在 `livenessProbe` 里去连数据库或 Redis**，否则数据库抖动 3 秒，K8s 会把全站所有健康后端进程一次性全杀光引发毁灭性雪崩。

#### 5. requests、limits 与 HPA 自动扩缩容

- **`requests`（保底床位）**：告诉调度器“没这么多空闲 CPU/内存的节点别把我排过去”。
- **`limits`（最高封顶）**：CPU 超了只会被限流变慢（Throttling）；**内存一超 `limits.memory`，Linux 内核立刻一刀秒杀触发 `OOMKilled`（退出码 `137`）！**
- 配好 `requests` 后再挂 **`HPA`（水平自动扩缩器）**，当 CPU 利用率或 QPS 超过 70% 时自动从 2 副本弹到 10 副本扛高峰，半夜流量跌下来再自动缩回 2 副本省钱。



### 第 3 课 StatefulSet 与 PV / PVC 持久化存储

#### 1. StatefulSet：核心要点与使用条件

容器默认是“阅后即焚”的，重启后容器里写的文件全消失！需要长期保存数据（数据库、Kafka、ES）时：

- 通过 **`PVC`（存储申领单）** 向云盘/存储类申请独立持久卷 **`PV`**，容器重建后依然挂回同一块硬盘数据不丢；
- 用 **`StatefulSet`** 替代 `Deployment`，保证每个节点拥有固定序号域名（`db-0 / db-1`）、固定专属磁盘与有序启停。*(实战忠告：中小团队的 MySQL/PG/Redis 仍强烈优先买云托管 RDS，别轻易自己在 K8s 里硬扛有状态数据库运维。)*

#### 2. Helm 包管理器与多环境模板复用

- 一个微服务动辄 6 份 YAML（Deployment/Service/Ingress/ConfigMap/HPA/PDB），开发/预发/生产复制 3 份极易改漏！ 用 **`Helm`** 把公共模板做成 `Chart`，不同环境只需维护 1 份极简 `values-prod.yaml` 参数覆盖文件，一行升级、一行回滚：
```bash
helm upgrade --install order-api ./chart -f values-prod.yaml --atomic
helm rollback order-api 1
```

#### 3. 互动工具，K8s Pod 异常状态秒查与救火路径器

**一句话：互动工具，K8s Pod 异常状态秒查与救火路径器。**

遇到 `Pending`、`CrashLoopBackOff`、`ImagePullBackOff`、`OOMKilled` 先稳住，直接点下方状态立刻看排查顺序：

<!-- WIDGET:k8s_pod_triage -->

- **Pod 异常排查按状态先分层**：`Pending` 看调度事件、资源配额、污点容忍和 PVC 绑定；`ImagePullBackOff` 看镜像名、仓库凭证、网络和标签是否存在；`CrashLoopBackOff` 看上次容器日志、退出码、启动探针和依赖；`Running` 但不可用看 readiness、Service selector、端口和 NetworkPolicy；`Terminating` 卡住看 finalizer、preStop 和节点状态。
- 常用命令是 `kubectl get pod -o wide`、`kubectl describe pod`、`kubectl logs --previous`、`kubectl get events --sort-by=.lastTimestamp`，先拿事件和日志再猜。

- **工具化排障要保留证据和时间线**：记录 namespace、Pod UID、节点、镜像 digest、重启次数、最近事件和日志片段；如果问题只在某个节点，检查节点条件、磁盘压力、内核日志和 kubelet；如果只有某个服务，检查 ConfigMap/Secret、ServiceAccount 权限和网络策略。
- 处理 CrashLoop 不要直接调大重启次数或删除 Pod 掩盖，先确认退出码 137 是否 OOM、1 是否应用异常、探针是否过早；恢复后再验证就绪、流量和指标。 验收产出是一张“状态 → 关键命令 → 判断 → 修复 → 复验”记录。

#### 4. RBAC（基于角色的权限控制） 最小权限与 `NetworkPolicy` 微隔离

#### 5. RBAC（基于角色的权限控制） 最小权限与 `NetworkPolicy` 微隔离（续1）

- 给每个业务分配专属低权 `ServiceAccount` 并关闭不必要的自动挂载 Token（`automountServiceAccountToken: false`），绝不给业务 Pod 绑 `cluster-admin`。
- 生产集群默认一切 Pod 互通风险极大：用 **`NetworkPolicy`** 画好网络白名单（例如：只有带 `app=order-api` 标签的 Pod 才允许连 `5432` 数据库端口，前端静态 Pod 绝对禁止直连数据库！）。

#### 6. Pod 安全上下文（非 root 运行与只读根文件系统）

**一句话：容器里默认用 root 跑进程一旦被应用漏洞突破危害极大。**

- 在 `securityContext` 养成 3 条加固习惯：`runAsNonRoot: true`、`allowPrivilegeEscalation: false`、`capabilities: { drop: ["ALL"] }`，配合 `readOnlyRootFilesystem: true`（仅给 `/tmp` 挂 `emptyDir`），让恶意写入木马无处落脚。



### 第 4 课 GitHub Actions 自动化 CI/CD 流水线闭环

#### 1. Kubernetes（第 4 课）：概念来路与适用边界

**一句话：GitHub Actions 自动化 CI/CD 流水线闭环。**

- 把“人肉敲命令打包上传”彻底扔进历史：每次提 PR 或合并 `main`，流水线全自动跑完 **5 道门禁**： 代码规范与静态检查 →  单元测试 →  `gitleaks` 密钥扫 + `Trivy` 依赖/镜像漏洞扫描 →  构建不可变版本号镜像（严禁用 `:latest`，推荐打 Git Commit SHA 或 `v1.4.2`。）→  推镜像仓触发发布。

- GitHub Actions 做 CI/CD 要把构建、测试、镜像和部署拆成可审计阶段。 工作流由 PR、标签或手动触发；checkout 后固定依赖缓存键，跑 lint、单测、集成测试和安全扫描，构建镜像并打不可变 digest，推送到受控仓库，再按环境用最小权限部署。
- 凭据用 OIDC 短期令牌或环境密钥，禁止把 Kubeconfig、云密钥和长期 Token 写进仓库或日志；部署环境设置审批和环境级保护，生产发布不让任意分支触发。

- 流水线失败要可定位、可重跑、可回滚：每个阶段输出日志和制品版本，部署后跑 smoke test、检查 rollout 状态和指标，失败自动停止而不是继续扩量。 缓存和矩阵能加速，但锁文件、测试数据和迁移必须可靠；`continue-on-error` 只用于明确不阻断的信息项。
- 验收时记录一次从提交到部署的完整 trace：提交哈希、镜像 digest、测试结果、审批人、部署时间和回滚命令，证明生产运行的正是经过验证的制品。

#### 2. GitOps 理念（Argo CD）：Git 是线上唯一真相

**一句话：GitOps 理念（Argo CD）：Git 是线上唯一真相。**

- 以前运维手工 `kubectl edit` 改完线上配置忘了记笔记，下周发布一覆盖全炸！
- **GitOps** 的铁律是：**禁止人工直接敲命令改生产集群，所有变更必须提 PR 改 Git 仓库里的 YAML**，集群里的 **Argo CD** 实时比对 Git 与线上状态自动同步，既能审计每一行变更谁审批的，回滚也只是 Git 里一个 `revert`。

- GitOps 的核心是 Git 中的期望状态由控制器持续同步到集群，Argo CD 负责比较和修正漂移。 把应用 manifest、Kustomize/Helm 环境差异、镜像 digest 和策略放进受保护仓库，按环境拆目录；CI 只构建镜像和更新版本引用，集群侧的控制器负责拉取并部署。
- 不要把集群里手工改的 Deployment 当作真相，否则下一次同步会覆盖；紧急修改也要回到 Git 并通过评审。 同步状态、健康状态、漂移和失败原因要在仪表盘可见。

- **落地时要设计环境边界和回滚**：生产目录与预发分离，凭据和集群权限最小化，Argo CD 自身高可用并审计谁改了仓库；自动同步可设暂停窗口，关键发布要求人工批准。 应用健康不能只看 Pod Running，要读 readiness、指标和烟雾测试；同步失败时保留旧版本并告警，不要级联删除数据库或 PVC。
- 验收产出是一张 GitOps 流图：作者提交 → CI 构建 → 更新版本 → 控制器同步 → 健康检查 → 回滚。 错误做法是 CI 直接持有生产集群管理员权限并绕过 Git 记录。

#### 3. 基础设施即代码（Terraform / OpenTofu）

#### 4. 基础设施即代码（Terraform / OpenTofu）（续1）

**一句话：基础设施即代码（Terraform / OpenTofu）。**

- 在云控制台手点 50 个按钮建 VPC、子网、安全组、负载均衡和数据库，换个测试环境重来一遍肯定点错！ 用 **Terraform** 声明式代码定义云资源，每次变更前跑 **`terraform plan`** 像看 `git diff` 一样清清楚楚预演“将新增 2 项、修改 1 项、销毁 0 项”，确认零误删后再 `apply`。

- Terraform/OpenTofu 用声明式配置管理云资源，关键是状态文件、计划评审和最小权限。 先按环境拆 state 和 backend，启用远端锁定与加密，敏感输出不写进日志；写模块时把变量、默认值、校验和输出定义清楚，网络、数据库、Kubernetes 集群等资源分模块管理。
- 每次变更先 `plan` 并人工审查“将创建/修改/销毁什么”，特别是替换、强制重建和删除数据卷；不要在没看计划时直接 `apply`。 把 plan 产物和审批记录保存到变更单。

- **状态漂移和事故处理要有流程**：发现手工改了云资源，先导入或同步并解释差异；多人操作使用锁，CI 用最小权限角色和远端 backend；删除前确认备份、依赖和保留策略。 对密钥使用 Secret Manager 引用而不是明文变量，对生产资源加 `prevent_destroy` 和标签。
- 模块升级先在测试环境验证，再逐步切换；如果 apply 失败，不要直接删 state，先看锁、权限、API 限流和已创建资源。 验收产出是模块/环境目录、plan/app 记录、状态备份和回滚方案，保证别人能从 Git 复现基础设施。

#### 5. 蓝绿发布与金丝雀灰度发布（把发版风险锁在 5%。）

**一句话：蓝绿和金丝雀发布都是为了缩小风险，但机制不同。**

- **蓝绿发布**：同时跑一套旧版（蓝）和一套新版（绿），验证绿版完全就绪后网关 1 秒切流，出事 1 秒切回蓝版（缺点：短暂需要双倍机器）。
- **金丝雀灰度发布（Canary）**：先切 **5% 真实流量**进新版盯住 5xx 错误率、P99 延迟和业务下单指标，稳跑 15 分钟再自动推 25% → 50% → 100%，不对劲自动熔断退回。

- 蓝绿和金丝雀发布都是为了缩小风险，但机制不同。 蓝绿保留两套完整环境，验证绿版后一次性切换流量，回滚是切回蓝版；金丝雀先让 1%～5% 流量进入新版本，按错误率、延迟、业务成功率和少量关键用户观察，再逐级扩大。 发布前要准备：版本标签/镜像 digest、兼容的数据库迁移方案、特性开关、健康检查、回滚命令和停止阈值。
- 数据库迁移优先采用向后兼容的“扩展—迁移—收缩”，不要让新旧版本同时读写不兼容 schema。

- 验证金丝雀不能只看 Pod Running：要比较新旧版本在相同时间窗的 HTTP 5xx、p95/p99、业务失败、日志异常和资源使用，确认样本量和流量切分正确。 若错误率上升或关键指标恶化，立即停止扩量、回滚流量并保留日志/指标；如果新版本需要写新字段，先验证旧版本能忽略。
- **验收时做一次演练**：正常发布、模拟错误、回滚到旧版本、确认用户会话和数据不丢。 错误做法是一次性 100% 替换或只按请求数分流却不检查版本健康。

#### 6. 镜像瘦身与供应链安全（多阶段构建 + Trivy）

**一句话：镜像瘦身与供应链安全（多阶段构建 + Trivy）。**

- 用 Docker 多阶段构建（编译阶段用完整 SDK，运行阶段只拷贝编译产物进极简 `distroless` 或 `alpine/slim` 镜像），把镜像体积从 1.2GB 压到 30MB，不仅启动快 5 倍，还把多余的 `curl/bash/gcc` 攻击工具清得干干净净，再在 CI 用 `Trivy` 拦截高危 CVE。

- 镜像瘦身和供应链安全要在构建阶段解决。 用多阶段构建把编译工具链留在 builder 阶段，运行镜像只带最小运行时和必要证书；选受支持的 base 镜像并固定 digest，定期重建基础镜像补安全补丁；不要以 root 运行，设置只读根文件系统、必要 capabilities 和非 root 用户。
- 清理缓存、测试代码、包管理器和构建密钥，使用 `.dockerignore` 防止把 `.env` 和 `.git` 打进镜像；镜像标签不可变并附 SBOM/来源信息。

- 安全扫描要在 CI 中覆盖基础镜像、依赖、许可证和镜像签名。 Trivy 等工具先输出严重度与可利用性，再决定阻断还是排期；不能把所有 CVE 一刀切到 0，也不能长期忽略高可利用漏洞。 上线前验证扫描结果对应的实际运行组件，基础镜像更新后重跑测试；生产禁止从最新标签随意拉取未验证镜像。
- **验收产出是一份镜像清单**：digest、基础镜像、漏洞、许可证、签名、修复计划和运行用户，证明发布制品可追溯、可重建、权限最小。

## 第二部分：SRE 可观测性、生产深挖与综合实战

### 第 5 课 可观测性三大支柱与四个黄金信号（OpenTelemetry）

#### 1. OpenTelemetry：常见误判与修正办法

系统出故障时不再靠盲猜，靠 **Metrics + Logs + Traces** 铁三角 3 分钟精准定位：

- **Metrics（指标 · Prometheus + Grafana）**：盯紧谷歌 SRE **四个黄金信号**： **延迟（Latency，必看 P95/P99 别只看均值。）**、 **流量（Traffic）**、 **错误率（Errors）**、 **饱和度（Saturation：CPU/内存/连接池/磁盘满没满）**。
- **Logs（结构化日志 · Loki / ELK）**：统一打 JSON 日志并必带 **`trace_id`**。
- **Traces（分布式链路追踪 · OpenTelemetry + Tempo/Jaeger）**：拿一条慢请求的 `trace_id` 一查，瀑布图瞬间显形“网关 2ms → 订单服务 5ms → 某条没走索引的 SQL 卡了 2,800ms”！

#### 2. SLI / SLO / Error Budget 错误预算（告别盲目追求 100%。）

追求 100% 永不宕机成本是无穷大的，且意味着永远不敢发布新功能！SRE 用数学定规矩：

- **SLI（指标）**：真实测得的成功请求占比（如 `99.94%`）；
- **SLO（目标）**：业务承诺线（如 `99.9%` 可用性，意味着每月允许约 **43 分钟**的异常误差预算）；
- **错误预算机制**：预算充足时放心快速发版创新；一旦本月重大故障把 43 分钟预算快烧光，立刻冻结新功能迭代，全员转入稳定性加固。

- SLI 是用户实际看到的服务质量指标，SLO 是目标值，Error Budget 是允许的失败额度。 对 API 定义成功率（非 5xx 或业务成功）、延迟（p95 小于阈值）、可用性和数据新鲜度；SLO 用“28 天 99.9% 成功”这样的窗口表达。
- 错误预算 = 1 - SLO，例如 99.9% 在 28 天内约允许 40 分钟不可用或 0.1% 失败。 预算不是数学装饰，而是用于决定发布速度：预算充足可做实验，消耗过快就冻结高风险变更、先修可靠性。

- 指标口径要在上线前定好，避免只看请求总数而忽略有效业务。 成功请求按什么状态码、重试如何计、客户端取消算不算失败、延迟从哪一端计时都要写清；监控要按版本和服务拆分，有足够样本和告警。 每周复盘预算消耗来源：新版本回归、依赖故障、容量不足还是测试数据污染。
- 验收产出是一页 SLI/SLO 表：定义、数据源、窗口、目标、当前预算、告警和冻结规则，确保团队对“可靠性够不够”有共同语言。 低流量服务要按更长窗口或合成探测衡量，避免样本不足造成误判。

#### 3. 高质量告警设计：终结“狼来了”告警疲劳

#### 4. 高质量告警设计：终结“狼来了”告警疲劳（续1）

**一句话：高质量告警设计：终结“狼来了”告警疲劳。**

如果运维群每天响 300 条“CPU 短暂超过 70%”的假警报，真出 P0 宕机时大家早把群静音了！

铁律：**只有“已经或即将在 30 分钟内严重伤害真实用户、且需要人立刻行动”的症状才发电话/短信强告警**（如 P99 超标、5xx 飙升、磁盘 2 小时后将写满）；其余信息归入次日工单或大盘日报！

- 高质量告警要少而可信。 先区分症状告警和原因告警：用户侧成功率下降、延迟升高、队列积压和错误预算消耗是症状，CPU 高、磁盘满、依赖重试是原因；值班首先看症状，原因指标放在面板用于排查。
- 告警条件要有持续时间和多窗口，例如 5 分钟内错误率超过 5% 且有一定请求量，避免单次瞬时抖动；每页告警写明影响、服务、环境、版本、仪表盘、排障手册和责任人。 不要因为任何指标超过固定阈值就半夜打电话。

- **治理告警疲劳要定期统计**：每周多少页、多少是无效/重复/可自愈，按服务调整阈值或改成工单。 对已知维护、批处理和容量变化设置静默窗口，但要有到期时间；对低频致命问题可设工单而不是立即呼叫。 验证告警要做故障注入：让测试服务返回错误，确认告警按时触发、恢复后自动关闭、通知不重复；告警内容不能带密钥和用户隐私。
- 验收产出是一份告警清单和一次演练记录，确保真正影响用户的故障能叫醒人，噪声不会淹没信号。 每一条静默都必须记录到期时间和撤销负责人。

#### 5. 线上 P0 应急指挥与无指责复盘（Blameless Postmortem）

**一句话：线上 P0 应急指挥与无指责复盘（Blameless Postmortem）。**

- **止血永远第一，找根因排第二！** 刚发版 5xx 飙升，**先 10 秒 `rollout undo` 回滚恢复用户业务**，千万别让几十万用户挂在页面上等你慢慢翻源码查原因。
- **无指责复盘**：把问题归因到“系统缺少自动校验/缺少回滚护栏/文档过时”，而不是批斗“小王太粗心”（惩罚个人会导致后续隐瞒故障风险），每份复盘必须产出带截止日期和责任人的防再犯工程改造项！

- **P0 应急先稳现场再查根因**：谁在指挥、谁负责止损、谁记录时间线、谁对外沟通要明确；第一动作是确认影响范围、停止扩量和回滚最近变更，必要时限流或切流量，不要一上来改数据库和重启一切。 每 15 分钟同步一次事实：当前影响、已采取动作、下一步和需要谁决策，避免群里几十人同时操作造成二次事故。
- 涉及数据删除、密钥轮换和支付错误必须先确认权限和审批，保留日志、指标快照和配置。

- 复盘采用无指责（Blameless）方式，但要对系统改进行动负责。 时间线记录发现渠道、告警、决策、恢复和各系统版本；根因分析区分触发事件、潜在条件、检测缺口、响应延迟和恢复为何慢。 行动项要具体到负责人、截止时间和验证：补自动化回滚、加数据库保护、改告警、补演练；不要只写“加强沟通/提高意识”。
- 复盘文档对团队可见，敏感信息脱敏，P0 的修复项要进入跟踪看板。 验收产出是一次演练或真实事故的复盘包：时间线、影响、根因、行动项和验证证据。 没有验证的行动项不能算关闭。

#### 6. 在 `kind` 上跑通“Web + 探针 + 零丢包滚动回滚”闭环

#### 7. 在 `kind` 上跑通“Web + 探针 + 零丢包滚动回滚”闭环（续1）

**一句话：在 kind 上跑通“Web + 探针 + 零丢包滚动回滚”闭环。**

- 套用附录 C 的生产级 YAML 模板，在本地 `kind` 集群完成 4 步实操： `kubectl apply` 部署 2 副本服务与 PDB； 验证 `readinessProbe` 就绪后流转正常； 故意把镜像 Tag 改成一个不存在的错误版本号模拟发布失败，观察旧副本依然稳稳提供服务零宕机； 用 `kubectl describe pod` 定位 `ImagePullBackOff` 并用一条 `kubectl rollout undo` 秒级回滚恢复健康。

#### 8. Pod 生命周期：从调度、容器启动到终止的全过程

**一句话：Pod 生命周期：从调度、容器启动到终止的全过程。**

- Pod 被 API Server 创建后先等待调度器分配节点，再拉取镜像、创建沙箱和容器；启动后容器可能 Running，但只有存活探针通过、readiness 通过并进入 Service Endpoint 才会接流量。
- 删除时 Pod 进入 Terminating，节点发送终止信号、执行 preStop、等待优雅期，再 SIGKILL；强删只会移除 API 对象，节点上的容器和存储可能仍未清理。

理解阶段必须同时看 status、conditions、events 与容器状态，不能只看 `STATUS=Running`。

- Pod 内共享网络命名空间与卷，但容器进程、文件系统和资源限制各自独立；initContainer 适合初始化依赖，sidecar 可处理代理或采集。 初始化失败会阻塞主容器，sidecar 退出可能影响整个 Pod（具体受版本和重启策略影响）。
- 应用要处理 SIGTERM、停止接收新请求、完成在途工作并设置合理 terminationGracePeriodSeconds，配合 preStop 与 Service 摘流；否则滚动更新会丢连接或重复执行任务。

- 验收在测试集群做启动依赖失败、容器退出、优雅终止和强制删除，记录事件、退出码、Endpoint 变化与客户端错误。 Pod 的生命周期不是 Deployment 的生命周期，ReplicaSet  recreate 也不代表有状态数据安全。
- 不要在不知情时给关键 Pod 加 finalizer 或强制删除，导致资源孤儿与调试黑洞。

#### 9. startup/liveness/readiness 三大探针：误配如何引发雪崩

**一句话：误配如何引发雪崩。**

- readiness 决定是否把流量送给该容器，失败只摘流、不必杀进程；liveness 判断进程是否卡死无法自愈，失败会重启容器；startup 保护启动慢的应用，在它成功前暂停 liveness/readiness 判断，避免启动期被误杀。
- 三个探针目标不同，不能都指向同一个包含数据库查询的 `/health`；外部依赖抖动会让所有副本同时被摘流或重启，把局部问题放大为全站雪崩。

- HTTP/TCP/exec/gRPC 探针要根据协议选择，timeout、period、failureThreshold、initialDelay/startup 配置要覆盖真实启动与依赖波动。
- liveness 应尽量只检查本进程死锁/不可恢复状态，readiness 可以检查必要本地依赖与就绪条件，但不能做昂贵业务查询；探针失败必须有指标、日志和事件，不能因为成功码掩盖依赖故障。 探针端口与启动命令、权限和非 root 运行要匹配。

验收模拟启动 60 秒、临时依赖超时、进程死锁和滚动升级，确认 startup 生效、只有未就绪 Pod 被摘流、死锁能被替换、健康副本保持服务。

不要用“探针永远返回 200”提高可用性数字；这会让流量进入坏实例。

为探针本身加告警，防止所有 Pod 因配置错误一起重启或同时摘流。

*(配图占位 `P-262`：Pod 启

动/就绪/存活探针与 requests/limits 驱逐分级图，见页面底部占位卡。)*

### 第 6 课 亲和性、反亲和与拓扑分散：高可用不能只靠副本数

#### 1. 亲和性、反亲和与拓扑分散：常见误判与修正办法

**一句话：亲和性、反亲和与拓扑分散：高可用不能只靠副本数。**

- nodeSelector 选择节点标签，affinity 可表达必须/偏好匹配与反亲和，topologySpreadConstraints 控制 Pod 在节点、可用区或其他域的分布。 `preferred` 只是软约束，`required` 是硬约束；集群容量不足或标签变化会让 Pod Pending。
- 反亲和防止同一服务副本挤在一个节点/失败域，但需要足够候选节点、正确标签与调度预算，否则多副本看似存在却同时受一个故障影响。

- 拓扑键选择错误、标签缺失和无 topologyKey 的反亲和会导致调度不可预测；有状态服务与本地盘亲和还可能与高可用冲突。 Pod 拓扑分散的 maxSkew、whenUnsatisfiable 和 minDomains 要考虑滚动升级的额外 Pod、节点维护与小集群。
- priorityClass 可保护系统/关键服务，但滥用高优先级可能饿死其他工作负载；preemption 只解决调度，不解决应用依赖。

验收在一个可用区不可调度、节点标签错配、扩容需求超过节点数时观察 Pending 与事件，修正拓扑与容量。

设计评审用实际节点/域表证明 3 副本能承受单节点或单 AZ 故障，而不是只看 replicas=3；记录调度约束、资源 requests、维护窗口和回退，避免高可用配置反而阻断恢复。

#### 2. Ingress 与 Gateway API：入口抽象的能力和权限边界

#### 3. 核心内容

**一句话：Ingress 与 Gateway API：入口抽象的能力和权限边界。**

- Ingress 以 HTTP/HTTPS 主机/路径规则表达入口，具体路由、TLS、重写和负载均衡由 Ingress Controller 实现，不同控制器对注解、超时、WAF、HTTPRoute 支持差异大。 它适合基础路径分流，但跨 namespace、团队权限、TCP/UDP、流量拆分和扩展字段标准化较弱。

Gateway API 以 GatewayClass、Gateway、HTTPRoute 等角色分工，网关平台团队管理入口与监听，应用团队管理自己的 Route，更适合多租户与扩展，但需要集群 CRD/控制器与兼容版本支持。

- **两者都不是安全边界本身**：TLS 终止、客户端证书、认证、限流、WAF、真实源 IP 与 Header 清洗要明确由谁处理，后端 Service 与 NetworkPolicy 仍要限制可达。
- Host/SNI 不匹配、证书自动管理与 HTTP→HTTPS 重定向、WebSocket/gRPC 超时、路径重写与 CORS（跨域资源共享） 要测试；入口 Controller 资源与配置错误可能影响整个集群。 迁移时并行运行会带来 DNS/证书/规则冲突，要有所有权和回滚。

- 验收为同一服务设计 TLS 终止、路径路由、灰度权重和访问日志，比较 Ingress 与 Gateway API 的角色、可移植性、变更权限与故障定位。 不要把一个带宽泛注解的 Ingress 当万能防火墙，也不要让任意 namespace 自建 Gateway 监听生产入口；资源配额、准入与审计必须同时定义。

*(配图占位 `P-263`：外部流量→

Gateway API→Service→Pod 与 NetworkPolicy 隔离示意图，见页面底部占位卡。)*

#### 4. 2026 Kubernetes 1.3x 与 Gateway API 迁移趋势

- Kubernetes 按固定节奏发布 1.3x 系列，每个版本会带来 API 弃用、默认特性变化与版本偏差窗口；具体当前稳定版、客户端/服务端 skew 与升级路径以 **kubernetes.io** 的 release notes 和 `kubectl version` 为准，不要把本课写成某个补丁号的硬化清单。
- 升级前先用 `kubeadm upgrade plan`（或集群对应发行版工具）检查控制平面、节点、CNI、CSI、Ingress 与策略引擎的兼容性，再按控制平面、工作节点、附加组件顺序灰度，保留 etcd 备份和回滚窗口。

- 入口流量方面，**Gateway API** 正在成为比传统 Ingress 更清晰的 L7 流量治理接口：它用 GatewayClass、Gateway、HTTPRoute 等角色拆分基础设施提供者与路由规则，支持按团队授权、流量切分和更多协议能力；但它通常需要安装对应 CRD 与控制器，不是把 YAML 的 `kind: Ingress` 改个名字就完成迁移。
- **Ingress-NGINX 已进入维护/退役路线，具体时间表与替代控制器以 Kubernetes SIG Network 和项目官方公告为准**，存量 Ingress 不会在某天自动失效，但 2026 新项目应优先评估 Gateway API 或受支持的入口实现。

| 步骤 | 要做的事 | 验证 |
| :--- | :--- | :--- |
| **盘点** | 列出现有 Ingress、注解、TLS、重写、限流与灰度规则 | 注解在 Gateway API 中是否有等价能力 |
| **并行部署** | 新旧入口同时存在，只切一条低风险路由 | 请求头、超时、证书、日志与指标一致 |
| **灰度** | 按 Host、Path、Header 或权重切流 | 错误率、P99、源 IP/超时行为可对照 |
| **退役** | 停止旧控制器前保留回滚路由 | 连续观察并记录切换与回滚流程 |

Gateway API 不是“更高级就一定要上”：如果集群只有一个简单域名和单团队，维护额外 CRD 与控制器也有成本；但只要涉及多团队、多协议或复杂流量治理，就应把职责边界和升级责任写进平台设计。

集群升级与入口迁移要分开做变更实验，避免一次操作同时改变控制平面和流量路径。

#### 5. StorageClass、PVC 与 StatefulSet：有状态应用的持久性不等于高可用

#### 6. StorageClass、PVC 与 StatefulSet：有状态应用的持久性不等于高可用（续1）

**一句话：有状态应用的持久性不等于高可用。**

- StorageClass 描述动态供给卷的 provisioner、参数、回收策略、拓扑和绑定模式；PVC 是请求/绑定，PV 是集群卷对象。
- Delete/Retain 回收策略、WaitForFirstConsumer、访问模式（RWO/ROX/RWX/RWOP）与实际存储能力必须核对，很多云盘只在单节点可挂载，Pod 跨节点重建会卡在多挂载或附加失败。 加密、快照、扩容和跨区复制是存储层能力，不随 StatefulSet 自动获得。

- StatefulSet 提供稳定身份、序号与 PVC 模板，不保证数据库主从、备份或复制正确；PodManagementPolicy、updateStrategy、partition 与 headless Service DNS 影响启动、升级和发现。
- 有状态滚动更新要确认数据兼容和 quorum，不能同时重启多数节点。 PVC 删除和 namespace 删除可能触发云盘/数据清理；Finalizer 与备份流程需验证。

- 验收在测试集群模拟 Pod 漂移、节点故障、PVC 扩容、快照恢复和删除回收，记录挂载事件、数据一致性、恢复时间与费用。 明确哪些状态在数据库/对象存储，哪些在本地卷；应用需有备份、校验、迁移和恢复演练。 不要把 StatefulSet 当“数据库高可用按钮”，也不要在不了解卷拓扑时做跨 AZ 强调度。

#### 7. NetworkPolicy：从默认互通到最小东西向隔离

**一句话：NetworkPolicy：从默认互通到最小东西向隔离。**

- Kubernetes 默认常允许 Pod 之间互通，NetworkPolicy 通过 pod/namespace/ipBlock 选择和 ingress/egress 规则限制流量，但依赖 CNI 支持与执行；策略未生效时会出现“YAML 看着拒绝、流量仍通”。
- **策略是允许列表叠加**：某个 Pod 被任一策略选中后，默认变为拒绝未允许方向，多个策略的允许取并集，而不是按顺序覆盖。 DNS、健康检查、监控采集、网关和数据库都要显式允许。

- namespace 标签、Pod 标签、端口与协议要准确，Ingress Controller/Service NAT（内网多设备共用公网 IP 转换） 与 sidecar 可能改变源 IP，不能只按客户端 Pod IP 写死。
- Egress 限制能降低数据外传，但域名需要 DNS 解析与 IP 变化策略；默认拒绝应先在观察/审计环境梳理流量，再分批上线，确保管理面、日志和备份不被切断。 网络策略不能替代认证，也不能保护非 Pod 的外部数据库连接。

- 验收在隔离测试命名空间验证允许服务、拒绝未授权 namespace、DNS、监控和出口路径，抓取策略命中/CNI 日志与连接结果。 策略变更进入 Git，带 Rollback；关键服务不要同时在多 namespace 添加矛盾规则。
- 真实事故先确认是否策略导致，再临时最小放行并审计，不删除全部 NetworkPolicy 后忘记恢复。

### 第 7 课 RBAC 最小权限：ServiceAccount、Role 与 ClusterRole 的边界

#### 1. RBAC 最小权限：对比项与选择依据

**一句话：ServiceAccount、Role 与 ClusterRole 的边界。**

- RBAC 区分用户/组/ServiceAccount、Role/ClusterRole 与 RoleBinding/ClusterRoleBinding，权限是动作 + 资源 + API group + namespace 的组合，默认无权限，但聚合/默认角色可能很宽。
- 应用 ServiceAccount 只应读取自己的 ConfigMap/Secret（如需）和必要资源，不能默认暴露 `list/get secrets`；CI 发布身份不能拥有创建 ClusterRoleBinding、读取所有 namespace Secret 或删除节点的能力。

- `create` Pod 权限在能挂载任意 ServiceAccount/卷的集群里可能间接提升到高权限，`escalate`、`bind`、`impersonate`、`*` 资源/动作尤其危险。
- Role 只作用 namespace，ClusterRole 可被绑定为 namespace 权限或集群权限，先理解绑定范围；内置 ClusterRole 如 cluster-admin 不随意绑定普通用户。

审计 RBAC 时结合 `kubectl auth can-i --as`（仅在授权测试集群）与 API 审计，不用只读 YAML 猜效果。

验收创建只读、部署、应用运行、数据库访问与平台管理员测试身份，做允许和拒绝用例。

ServiceAccount Token 要限制自动挂载、有效期/受众，集群升级也要检查短令牌与投影卷兼容。

离职/过期绑定清理有负责人；不要把宽泛 kubeconfig 存进 Git 或共享浏览器。

#### 2. Pod Security Standards 与容器运行时：非 root、只读与能力收缩

**一句话：非 root、只读与能力收缩。**

- Kubernetes Pod Security Standards 以 Privileged/Baseline/Restricted 分级约束特权、hostPath、hostNetwork、能力、非 root、seccomp/AppArmor/SELinux 等；通过 namespace label/准入使用时要确认集群版本和支持控制方式。

Restricted 不是完美安全，而是基线：应用仍需镜像信任、漏洞修复、运行时检测和 NetworkPolicy。

不要把 securityContext 当作装饰，它会影响文件权限、端口、日志卷与数据库启动。

- 非 root `runAsNonRoot` 要求镜像文件和运行用户匹配，`allowPrivilegeEscalation=false`、drop ALL capabilities、readOnlyRootFilesystem 与 tmp 卷可以降低攻击面，但某些应用需要特定 UID、端口或本地缓存，不能一刀切造成大量 CrashLoop。

hostNetwork/hostPID/privileged 只在明确系统组件、最小节点与审批下使用；seccomp 默认配置可减少系统调用风险，但需要验证兼容性。

- 验收在测试 namespace 应用 Baseline/Restricted，确认违规 Pod 准入被拒、合法非 root 服务可用、日志卷和探针路径正常。 检查镜像以 root 运行、特权容器、hostPath 与可疑能力清单位。
- /etc/passwd、CA、临时目录挂载要按最小权限；修复后再做渗透/越权验证，不能为通过门禁而关闭安全策略或改为 privileged。

### 第 8 课 四大故障手册：CrashLoop、OOM、ImagePull 与 Pending

#### 1. 四大故障手册：概念来路与适用边界

**一句话：CrashLoop、OOM、ImagePull 与 Pending。**

- CrashLoopBackOff 看 `kubectl describe pod` 的 Last State/ExitCode/Events，再看 `kubectl logs --previous`，区分配置错误、依赖不可用、启动命令/权限与探针误杀；退出码 137 常是 OOM 或强制杀，但需看 reason/cgroup 与事件，不能只凭数字。

OOMKilled 核对 memory limit、requests、运行时堆、缓存与并发，先降流/回滚，再修限额或泄漏。

ImagePullBackOff 查镜像名/digest、仓库地址、imagePullSecrets、节点网络/DNS、架构与仓库配额；不要把凭据打进日志。

不要把凭据打进日志。

- Pending 先看 scheduler Events：requests 是否超过节点余量、污点/容忍、nodeSelector/亲和、PVC 是否绑定、拓扑/资源配额；有时是节点不可用或 StorageClass 无 provisioner。
- 排查从只读 `get/describe/events/logs` 开始，诊断容器网络用受控临时 Pod 并限制权限与命名空间。 不要在不知原因时 delete node、清空所有 Evicted Pod 或强制调度有状态工作负载。

验收对四类故障各构造一个可控最小复现，记录第一命令、关键字段、止血和根因修复。

恢复后验证 Endpoint、滚动状态、PDB、日志、指标与用户路径；保留失败 Pod 日志/事件直到复盘。任何 OOM/配置错误都不应通过提高 limits 或重启全部 Pod 简单掩盖。

#### 2. 综合实战：从 P99 尖刺到安全回滚与复盘

**一句话：综合实战：从 P99 尖刺到安全回滚与复盘。**

- 在自有测试集群部署一个三副本 Web 服务，配 readiness/liveness/startup、合理 requests/limits、HPA 与 PDB、NetworkPolicy、最小 RBAC 和非 root Pod；入口选择 Ingress 或 Gateway API，有状态依赖单独使用 PVC/外部数据库并配置备份。
- 正常流量下建立 SLO、CPU 节流、内存、请求、错误和延迟基线。

- **依次注入五种故障**：坏镜像、探针误配、CPU limit 导致节流、PVC 不可绑定、非授权 Pod 网络访问。 对每个故障记录现象、事件、日志、指标、止血动作、回滚与恢复证据，证明坏版本不会接流量、PDB 不被破坏、跨 namespace 访问被拒绝。
- **最后模拟一次发布事故**：先回滚，再沿探针/QoS/存储/网络/RBAC 证据定位根因，输出无指责复盘与行动项。

- **最终自检回答**：为什么 liveness 不能依赖数据库？ 为什么 CPU 超 limit 表现为变慢而非必杀？ requests 与 QoS/调度/驱逐有何关系？ Gateway API 和 Ingress 的角色差异是什么？ PVC 删除和 StatefulSet 高可用边界是什么？
- NetworkPolicy 与 RBAC 分别控制什么？ 只有能用测试输出和事故 Runbook 回答，而不是只说术语，才算达到可上岗与交接程度。

- 最后把演练整理成可交接的岗位证据，而不是只留下几张命令截图：列出集群版本与节点条件、每个 Deployment 的镜像 digest、探针参数、requests/limits、QoS、PDB、HPA 目标、入口类型、存储拓扑和 NetworkPolicy 选择器，说明每项为什么与业务风险匹配。
- 对每类故障写清第一个只读命令、需要保存的 Events 与日志、止血阈值、回滚命令以及恢复后的验证项；把无权限操作、依赖团队和高风险步骤标为升级点，避免交接者临场猜测。

- **复盘中还要检查监控盲区**：探针失败是否能在用户报错前告警，CPU 节流和内存工作集是否带 workload 与 namespace 维度，Gateway 日志能否定位真实客户端，NetworkPolicy 拒绝是否可观测，PVC 与证书容量是否有提前量。
- 每一项行动都指定 owner、截止时间与复验命令，未完成项不得用“以后注意”含糊结案。 只有下一次值班者能按 Runbook 独立复现并证明安全回滚，综合实战才算达到生产交接要求。

#### 3. Lv1｜零基础最小版（Kubernetes YAML）

**做什么**：部署一个非 root、带就绪/存活探针、资源限额与 DisruptionBudget 的订单 API，先让发布可观测、可滚动、可在节点维护时保住容量。

Kubernetes 版本以集群官方受支持版本为准。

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

- 执行 `kubectl apply --dry-run=server -f orders-api.yaml` 与 `kubectl get deploy,rs,pod -l app=orders-api`。

预期输出：3 个 Pod 全部 `Running` 且 `Ready 1/1`，滚动期间可用实例不少于 2。

**故意改错看坑**：把 `readinessProbe` 路径误写成不存在的 `/ready`，Deployment 会一直 `Available=False`，即使容器进程还活着。

原因是存活不等于可接流量；即使容器进程还活着。原因是存活不等于可接流量；修法：

核对服务真正暴露的 `/readyz` 及其依赖状态，再观察 `kubectl describe pod` 事件。

#### 4. Lv2｜进阶升级（正规一线团队分层结构）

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
| :--- | :--- | :--- |
| `base/` | 统一 Deployment、探针、PDB 与默认拒绝网络策略 | 缺资源限额或未配非 root 不得上 prod |
| `overlays/` | 区分 staging 与 prod 的副本、摘要和配额 | 禁止绕过 overlay 评审直接改 prod |
| `scripts/rollback_gate.py` | 按错误率与 P99 自动判定继续或回滚 | 指标越界自动回滚，禁止带病继续放量 |

`scripts/rollback_gate.py` 把发布指标转成明确动作：

只有错误率与延迟同时健康才继续，否则自动回滚而不是继续等：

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

#### 5. Lv3｜准上线加固清单（Production Readiness Gate）

- [ ] **配置隔离**：数据库口令、API Token 用 Secret/外部密钥系统注入，不写进 ConfigMap 或镜像；`.env.example` 不存真实值。
- [ ] **可观测**：Pod 日志输出结构化 JSON，带 `request_id`/`trace_id` 并脱敏；暴露延迟、错误、饱和度和业务指标，监控 `CrashLoop`、OOM、探针失败。
- [ ] **稳定性**：设置 requests/limits、PDB、优雅终止 `terminationGracePeriodSeconds`；应用响应 `SIGTERM`；HPA 与节点扩容阈值要匹配。
- [ ] **安全底线**：非 root、只读根文件系统、默认拒绝网络策略、最小 RBAC；镜像按 digest 固定并扫描，禁止 `privileged: true`。
- [ ] **发布与回滚**：滚动 `maxUnavailable=0`，金丝雀样本与错误率/延迟门禁共同决定推进；保留上一 ReplicaSet/镜像摘要可秒级回退。
- [ ] **常规演练**：定期演练节点驱逐、Pod OOM 与数据库超时；演练报告必须包含触发时间、止损动作和恢复验证。

**可测验收**： 节点维护时可用副本始终不少于 2；金丝雀错误率达到 3.2% 时 快速内触发回滚，样本不足时保持暂停而不误发布。

简历量化表述：配置 3 副本、PDB、探针与金丝雀门禁，在节点驱逐下维持 2 个可用实例，并将错误率超线发布自动回滚响应压到 快速内。
