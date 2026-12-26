# Kubernetes、CI/CD 与 SRE 可观测性实战（24 课 + 2 附录）

> **官方下载与权威文档直链**（适配基线：`Kubernetes 1.3x · Helm · GitHub Actions · OpenTelemetry` · 核验 `2026-12`）：[Kubernetes 官方文档](https://kubernetes.io/docs/) · [kind 本地集群](https://kind.sigs.k8s.io/) · [Helm 官网](https://helm.sh/) · [Prometheus 官网](https://prometheus.io/) · [Grafana 官网](https://grafana.com/) · [OpenTelemetry 官网](https://opentelemetry.io/)
> *安全提示：本地学习优先使用 `kind` 或 `minikube` 在自己电脑隔离实验；**绝不在公网裸露未鉴权的 Kubernetes API Server（6443）或 Dashboard！***

> **前置知识与本课定位**：请先完成 [《Docker 与云原生运维》](../docker-devops-course/零基础到云原生运维与Docker全能实战教程.html) 与 [《Linux 基础》](../linux-ubuntu-course/Linux_Ubuntu_零基础到求职完整教程.html)。如果说 Docker 是“单个集装箱”，**Kubernetes (K8s)** 就是“全自动调度的超级港口”，**SRE 可观测性** 则是港口 24 小时不眠的雷达监控与应急指挥中心。

## 阶段一：K8s 全景与本地实验集群（第 1–4 课）

### 第 1 课 `【进阶精通】` 什么时候真需要 K8s？什么时候千万别硬上！
> **老师傅去泡沫第一课**：别被大厂简历焦虑带偏！如果你只有 1–2 台云服务器跑个人项目或中小官网，用 **`Docker Compose + Nginx`** 维护简单十倍、省一半内存且出事 3 分钟修好！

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
2. `kubectl describe pod <name>`：看最底部 **`Events` 事发经过**（拉镜像失败/内存不足/探针失败全写在这！）；
3. `kubectl logs -f <name>`（加 `--previous` 看**上一个刚崩死容器的临终遗言**！）；
4. `kubectl exec -it <name> -- sh`：钻进容器终端排查（生产尽量少改文件，以读查为主）；
5. **Namespace 命名空间隔离**：绝不把所有业务全扔进默认 `default`！按业务/环境切开（`dev / staging / prod-order`），并用 `kubens` 工具防操作错命名空间酿大祸！

## 阶段二：核心编排对象（第 5–9 课）

### 第 5 课 `【核心必学】` `Pod`、`Deployment` 与声明式 YAML 思维
> **大白话类比**：**Pod** 是最小调度豌豆荚（通常装 1 个主应用容器，共享同一 IP 与本地存储）；但**永远别直接裸建 Pod**，因为裸 Pod 所在服务器断电后它就彻底死了没人管！

一律用 **`Deployment`** 写声明式 YAML 告诉 K8s 你的**期望状态**（“我要 `order-api:1.4.2` 始终跑 3 个副本，升级时先起新副本就绪后再逐个优雅摘旧副本”）。上线翻车 3 秒一键时空倒流：`kubectl rollout undo deployment/order-api`！

### 第 6 课 `【核心必学】` `Service`、`Ingress` 与网关路由（Pod IP 随时变怎么连？）
每次重启或发版，Pod 的内部 IP 都会重新分配！
- **`Service`（服务发现与四层负载均衡）**：给同一组带相同标签（如 `app: order-api`）的 Pod 提供一个**永不变化的内部固定域名**（如 `http://order-api.prod.svc.cluster.local`），内部微服务全连 Service 名，底层 Pod 怎么重建扩容都无感！
- **`Ingress` / `Gateway API`（七层对外大门）**：把公网域名与路径（如 `https://api.example.com/orders`）路由给对应内部 Service，并搭配 `cert-manager` 全自动签发与续期 HTTPS 证书！

### 第 7 课 `【核心必学】` `ConfigMap` 与 `Secret`（别明文提交 Git！）
- 非敏感配置（日志级别、下游域名、功能开关）放 **`ConfigMap`**，同一套 Docker 镜像跑通开发/测试/生产三套环境！
- 数据库密码、API Key 放 **`Secret`**，但必须牢记一条血泪常识：**K8s 原生 Secret 只是 Base64 编码，并不是加密！** 任何能看 YAML 的人 1 秒 `base64 -d` 还原明文——**严禁把明文 Secret YAML 推上 Git**！生产需配合 `External Secrets Operator` 对接云 KMS/Vault 或使用 `Sealed Secrets` 加密托管。

### 第 8 课 `【核心必学】` 三大健康探针（`startup / readiness / liveness`）防雪崩精讲
无数生产 502 与全集群雪崩，都是把这 3 个探针搞混了：
- **`startupProbe`（启动探针）**：专门保护慢启动应用（如 Java Spring Boot 需要 40 秒才起来），在它通过前，另外两个探针先别急着动手杀进程！
- **`readinessProbe`（就绪探针）**：失败时 **只把该 Pod 从 Service 流量摘除，绝不杀重启容器**！发版新容器还没准备好、或外部依赖暂时连不上时，靠它保住零 502！
- **`livenessProbe`（存活探针）**：失败时 **直接强杀并重启容器**！只应检测进程本身是否死锁假死，**绝对禁止在 `livenessProbe` 里去连数据库或 Redis**——否则数据库抖动 3 秒，K8s 会把全站所有健康后端进程一次性全杀光引发毁灭性雪崩！

### 第 9 课 `【核心必学】` `requests`、`limits` 与 HPA 自动扩缩容
- **`requests`（保底床位）**：告诉调度器“没这么多空闲 CPU/内存的节点别把我排过去”。
- **`limits`（最高封顶）**：CPU 超了只会被限流变慢（Throttling）；**内存一超 `limits.memory`，Linux 内核立刻一刀秒杀触发 `OOMKilled`（退出码 `137`）！**
- 配好 `requests` 后再挂 **`HPA`（水平自动扩缩器）**，当 CPU 利用率或 QPS 超过 70% 时自动从 2 副本弹到 10 副本扛高峰，半夜流量跌下来再自动缩回 2 副本省钱！

## 阶段三：状态存储、Helm 与故障速查（第 10–14 课）

### 第 10 课 `【进阶精通】` `StatefulSet` 与 `PV / PVC` 持久化存储
容器默认是“阅后即焚”的，重启后容器里写的文件全消失！需要长期保存数据（数据库、Kafka、ES）时：
- 通过 **`PVC`（存储申领单）** 向云盘/存储类申请独立持久卷 **`PV`**，容器重建后依然挂回同一块硬盘数据不丢；
- 用 **`StatefulSet`** 替代 `Deployment`，保证每个节点拥有固定序号域名（`db-0 / db-1`）、固定专属磁盘与有序启停。*(实战忠告：中小团队的 MySQL/PG/Redis 仍强烈优先买云托管 RDS，别轻易自己在 K8s 里硬扛有状态数据库运维！)*

### 第 11 课 `【核心必学】` `Helm` 包管理器与多环境模板复用
一个微服务动辄 6 份 YAML（Deployment/Service/Ingress/ConfigMap/HPA/PDB），开发/预发/生产复制 3 份极易改漏！用 **`Helm`** 把公共模板做成 `Chart`，不同环境只需维护 1 份极简 `values-prod.yaml` 参数覆盖文件，一行升级、一行回滚：
```bash
helm upgrade --install order-api ./chart -f values-prod.yaml --atomic
helm rollback order-api 1
```

### 第 12 课 `【核心必学】` 互动工具——K8s Pod 异常状态秒查与救火路径器
遇到 `Pending`、`CrashLoopBackOff`、`ImagePullBackOff`、`OOMKilled` 别慌，直接点下方状态立刻看排查顺序：

> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `k8s_pod_triage`。

### 第 13 课 `【进阶精通】` RBAC 最小权限与 `NetworkPolicy` 微隔离
- 给每个业务分配专属低权 `ServiceAccount` 并关闭不必要的自动挂载 Token（`automountServiceAccountToken: false`），绝不给业务 Pod 绑 `cluster-admin`！
- 生产集群默认一切 Pod 互通风险极大：用 **`NetworkPolicy`** 画好网络白名单（例如：只有带 `app=order-api` 标签的 Pod 才允许连 `5432` 数据库端口，前端静态 Pod 绝对禁止直连数据库！）。

### 第 14 课 `【进阶精通】` Pod 安全上下文（非 root 运行与只读根文件系统）
容器里默认用 `root` 跑进程一旦被应用漏洞突破危害极大！在 `securityContext` 养成 3 条加固习惯：`runAsNonRoot: true`、`allowPrivilegeEscalation: false`、`capabilities: { drop: ["ALL"] }`，配合 `readOnlyRootFilesystem: true`（仅给 `/tmp` 挂 `emptyDir`），让恶意写入木马无处落脚！

<details>
<summary>自测：K8s 里 Secret 默认安全吗？为什么绝不能直接把 Secret YAML 推上公开 Git 仓库？</summary>
K8s 原生 Secret 只是 Base64 编码，任何人一秒就能解码还原明文！真实密钥应走外部密钥管理系统（External Secrets + KMS/Vault）、Sealed Secrets 或 CI 加密流水线注入，绝不以明文或 Base64 形式提交到 Git。
</details>

## 阶段四：CI/CD、GitOps 与 Terraform IaC（第 15–19 课）

### 第 15 课 `【核心必学】` GitHub Actions 自动化 CI/CD 流水线闭环
把“人肉敲命令打包上传”彻底扔进历史：每次提 PR 或合并 `main`，流水线全自动跑完 **5 道门禁**：① 代码规范与静态检查 → ② 单元测试 → ③ `gitleaks` 密钥扫 + `Trivy` 依赖/镜像漏洞扫描 → ④ 构建不可变版本号镜像（严禁用 `:latest`，推荐打 Git Commit SHA 或 `v1.4.2`！）→ ⑤ 推镜像仓触发发布！

### 第 16 课 `【进阶精通】` GitOps 理念（Argo CD）：Git 是线上唯一真相！
以前运维手工 `kubectl edit` 改完线上配置忘了记笔记，下周发布一覆盖全炸！**GitOps** 的铁律是：**禁止人工直接敲命令改生产集群，所有变更必须提 PR 改 Git 仓库里的 YAML**，集群里的 **Argo CD** 实时比对 Git 与线上状态自动同步，既能审计每一行变更谁审批的，回滚也只是 Git 里一个 `revert`！

### 第 17 课 `【进阶精通】` 基础设施即代码（Terraform / OpenTofu）
在云控制台手点 50 个按钮建 VPC、子网、安全组、负载均衡和数据库，换个测试环境重来一遍肯定点错！用 **Terraform** 声明式代码定义云资源，每次变更前跑 **`terraform plan`** 像看 `git diff` 一样清清楚楚预演“将新增 2 项、修改 1 项、销毁 0 项”，确认零误删后再 `apply`！

### 第 18 课 `【核心必学】` 蓝绿发布与金丝雀灰度发布（把发版风险锁在 5%！）
- **蓝绿发布**：同时跑一套旧版（蓝）和一套新版（绿），验证绿版完全就绪后网关 1 秒切流，出事 1 秒切回蓝版（缺点：短暂需要双倍机器）。
- **金丝雀灰度发布（Canary）**：先切 **5% 真实流量**进新版盯住 5xx 错误率、P99 延迟和业务下单指标，稳跑 15 分钟再自动推 25% → 50% → 100%，不对劲自动熔断退回！

### 第 19 课 `【进阶精通】` 镜像瘦身与供应链安全（多阶段构建 + Trivy）
用 Docker 多阶段构建（编译阶段用完整 SDK，运行阶段只拷贝编译产物进极简 `distroless` 或 `alpine/slim` 镜像），把镜像体积从 1.2GB 压到 30MB，不仅启动快 5 倍，还把多余的 `curl/bash/gcc` 攻击工具清得干干净净，再在 CI 用 `Trivy` 拦截高危 CVE！

## 阶段五：SRE 可观测性三大支柱与应急复盘（第 20–24 课）

### 第 20 课 `【核心必学】` 可观测性三大支柱与四个黄金信号（OpenTelemetry）
系统出故障时不再靠盲猜，靠 **Metrics + Logs + Traces** 铁三角 3 分钟精准定位：
- **Metrics（指标 · Prometheus + Grafana）**：盯紧谷歌 SRE **四个黄金信号**：① **延迟（Latency，必看 P95/P99 别只看均值！）**、② **流量（Traffic）**、③ **错误率（Errors）**、④ **饱和度（Saturation：CPU/内存/连接池/磁盘满没满）**。
- **Logs（结构化日志 · Loki / ELK）**：统一打 JSON 日志并必带 **`trace_id`**。
- **Traces（分布式链路追踪 · OpenTelemetry + Tempo/Jaeger）**：拿一条慢请求的 `trace_id` 一查，瀑布图瞬间显形“网关 2ms → 订单服务 5ms → 某条没走索引的 SQL 卡了 2,800ms”！

### 第 21 课 `【核心必学】` SLI / SLO / Error Budget 错误预算（告别盲目追求 100%！）
追求 100% 永不宕机成本是无穷大的，且意味着永远不敢发布新功能！SRE 用数学定规矩：
- **SLI（指标）**：真实测得的成功请求占比（如 `99.94%`）；
- **SLO（目标）**：业务承诺线（如 `99.9%` 可用性，意味着每月允许约 **43 分钟**的异常误差预算）；
- **错误预算机制**：预算充足时放心快速发版创新；一旦本月重大故障把 43 分钟预算快烧光，立刻冻结新功能迭代，全员转入稳定性加固！

### 第 22 课 `【核心必学】` 高质量告警设计：终结“狼来了”告警疲劳
如果运维群每天响 300 条“CPU 短暂超过 70%”的假警报，真出 P0 宕机时大家早把群静音了！铁律：**只有“已经或即将在 30 分钟内严重伤害真实用户、且需要人立刻行动”的症状才发电话/短信强告警**（如 P99 超标、5xx 飙升、磁盘 2 小时后将写满）；其余信息归入次日工单或大盘日报！

### 第 23 课 `【核心必学】` 线上 P0 应急指挥与无指责复盘（Blameless Postmortem）
- **止血永远第一，找根因排第二！** 刚发版 5xx 飙升，**先 10 秒 `rollout undo` 回滚恢复用户业务**，千万别让几十万用户挂在页面上等你慢慢翻源码查原因！
- **无指责复盘**：把问题归因到“系统缺少自动校验/缺少回滚护栏/文档过时”，而不是批斗“小王太粗心”（惩罚人只会让大家下次不敢报事故！），每份复盘必须产出带截止日期和责任人的防再犯工程改造项！

### 第 24 课 `【通关实战】` 在 `kind` 上跑通“Web + 探针 + 零丢包滚动回滚”闭环
套用附录 C 的生产级 YAML 模板，在本地 `kind` 集群完成 4 步实操：① `kubectl apply` 部署 2 副本服务与 PDB；② 验证 `readinessProbe` 就绪后流转正常；③ 故意把镜像 Tag 改成一个不存在的错误版本号模拟发布失败，观察旧副本依然稳稳提供服务零宕机；④ 用 `kubectl describe pod` 定位 `ImagePullBackOff` 并用一条 `kubectl rollout undo` 秒级回滚恢复健康！

<details>
<summary>自测：线上刚发完新版本 5xx 报错突然飙升，SRE 第一优先级动作是什么？</summary>
先止血（立即 `kubectl rollout undo` 回滚到上一个稳定版本或网关切走流量），第一时间恢复用户服务之后，再保留崩溃 Pod 日志与指标快照从容排查根因。
</details>

## 附录
### 附录 A K8s 核心概念大白话速查表
| 对象 | 大白话 |
| --- | --- |
| `Pod` | 最小调度单元（通常装 1 个主容器，共享 IP） |
| `Deployment` | 无状态服务副本与零停机滚动发布管家 |
| `Service` | 给随时换 IP 的一组 Pod 提供永久固定内部域名与负载均衡 |
| `Ingress` | 七层域名/路径路由与 HTTPS 对外大门 |
| `ConfigMap / Secret` | 非敏感配置文件 / 敏感凭据对象（默认仅 Base64，禁明文入 Git） |
| `HPA / PDB` | 自动弹性扩缩容开关 / 滚动升级保底存活副本护栏 |

### 附录 B 5 大高频运维踩坑清单
1. 忘了写 `resources.requests/limits`，一个内存泄漏 Pod 拖垮整台物理节点。
2. 把外部数据库检测塞进 `livenessProbe`，DB 抖动 3 秒导致全集群健康后端被杀光雪崩。
3. 生产用 `:latest` 镜像标签，出故障永远搞不清线上到底跑的是哪次提交。
4. 只盯平均延迟，完全忽略卡死 1% 核心买单用户的 **P95 / P99** 长尾延迟。
5. 从未演练过 `etcd` 和数据库冷备恢复，“以为开了自动备份”真出事恢复不了！

### 附录 C：生产可用 Deployment + 探针 + 资源限制 + PDB 最小 YAML 模板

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

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. Pod 无限重启？固定三板斧：**`kubectl describe pod`**（看 Events：拉镜像失败/调度不足/OOM？）→ **`kubectl logs --previous`**（看上一个崩掉容器死前遗言！）→ 查 `limits.memory`！
2. 别让 Pod `livenessProbe`（存活探针）去查上游数据库！否则 DB 抖动 3 秒会把所有健康后端全杀重启造成全站雪崩！DB 依赖放 **`readinessProbe`**（摘流量不杀进程！）。
3. 绝不部署 `:latest` 镜像、绝不忘记配 `resources.requests/limits` 与 `PodDisruptionBudget`，发版前先 `kubectl diff`！

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：Pod 没配 `requests/limits` 和 `readinessProbe`，上线发版时流量全打进未启动容器报 502 或一节点 OOM 拖垮整机。救火顺序：① `kubectl describe pod` 看 `Events` 定位 Pending/CrashLoop/OOMKilled；② `kubectl logs --previous` 抓上一次崩溃栈；③ 回滚用 `kubectl rollout undo` 先止血再查。

### 三、随身工具箱与老手组合口诀
- k9s（终端交互式 K8s 管理神器，比敲长 kubectl 快 10 倍）
- kubectx / kubens（秒切集群与命名空间，防误删错集群！）
- Helm + ArgoCD（标准化打包与 GitOps 声明式回滚）

> **组合用法口诀**：查障固定口诀：`get pod → describe → logs --previous → exec/netshoot` → YAML 必过 Helm/Kustomize 模板与 dry-run → 配齐探针与 PDB。

### 四、「一招验真」带徒弟自检
- **通关动作**：模拟一个镜像名写错的 Deployment 与一个内存限太小的 Pod，在 3 分钟内仅用命令行精确说出它分别卡在哪种状态和具体事件原因。
