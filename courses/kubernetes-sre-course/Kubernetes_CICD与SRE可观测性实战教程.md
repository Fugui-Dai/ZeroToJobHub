# Kubernetes、CI/CD 与 SRE 可观测性实战（24 课 + 2 附录）

> **官方下载与权威文档直链**（适配基线：`Kubernetes 1.3x · Helm · GitHub Actions · OpenTelemetry` · 核验 `2026-12`）：[Kubernetes 官方文档](https://kubernetes.io/docs/) · [kind 本地集群](https://kind.sigs.k8s.io/) · [Helm 官网](https://helm.sh/) · [Prometheus 官网](https://prometheus.io/) · [Grafana 官网](https://grafana.com/) · [OpenTelemetry 官网](https://opentelemetry.io/)
> *安全提示：本地学习优先使用 `kind` 或 `minikube` 在自己电脑隔离实验；**绝不在公网裸露未鉴权的 Kubernetes API Server（6443）或 Dashboard！***

> **前置知识与本课定位**：请先完成 [《Docker 与云原生运维》](../docker-devops-course/零基础到云原生运维与Docker全能实战教程.html) 与 [《Linux 基础》](../linux-ubuntu-course/Linux_Ubuntu_零基础到求职完整教程.html)。如果说 Docker 是“单个集装箱”，**Kubernetes (K8s)** 就是“全自动调度的超级港口”，**SRE 可观测性** 则是港口 24 小时不眠的雷达监控与应急指挥中心。

## 阶段一：K8s 全景与本地实验集群（第 1–4 课）
### 第 1 课 `【进阶精通】` 什么时候真需要 K8s？什么时候别硬上！
只有 1–2 台云服务器跑个小站，用 `Docker Compose + Nginx` 简单十倍！真正需要 K8s 的是：**多服务弹性伸缩、滚动零停机发布、节点挂了自动迁移自愈、多团队标准化交付**。
### 第 2 课 `【核心必学】` K8s 架构速懂（控制平面 vs 工作节点）
控制平面：`API Server`（唯一大门）、`etcd`（集群账本，务必加密备份！）、`Scheduler`（选哪台机器放）、`Controller Manager`（维持期望副本数）；工作节点：`kubelet`、`kube-proxy`、容器运行时（`containerd`）。
### 第 3 课 `【核心必学】` 用 `kind` 在笔记本搭零成本集群（Win/macOS/Linux）
装好 Docker 与 `kubectl` 后，一条 `kind create cluster --name lab` 即可在 1 分钟内起一个真 K8s 实验集群！
### 第 4 课 `【核心必学】` `kubectl` 高频三件套与 Namespace 隔离
先学 4 条：`kubectl get pods -A`、`kubectl describe pod <name>`、`kubectl logs -f <name>`、`kubectl exec -it <name> -- sh`。所有项目按环境/业务切进独立 Namespace（`dev` / `staging` / `prod`）。

## 阶段二：核心编排对象（第 5–9 课）
### 第 5 课 `【核心必学】` `Pod`、`Deployment` 与声明式 YAML
别直接裸建 Pod（挂了没人管！）；一律用 **`Deployment`** 声明“我要 3 个副本”，支持一键滚动更新与 `kubectl rollout undo` 秒级回滚！
### 第 6 课 `【核心必学】` `Service`、`Ingress` 与网关路由
Pod IP 会随时变！`Service` 提供稳定内部域名与负载均衡；`Ingress` / `Gateway API` 对外暴露 HTTP/HTTPS（配 TLS 自动证书）。
### 第 7 课 `【核心必学】` `ConfigMap` 与 `Secret`（别明文提交 Git！）
普通配置放 `ConfigMap`，密码/API Key 放 `Secret`——**注意 K8s 默认 Secret 只是 Base64 编码，并不是加密！** 生产须配加密落盘或外部密钥管理（Vault / 云 KMS）。
### 第 8 课 `【核心必学】` 健康探针（`startup` / `readiness` / `liveness`）
- `readinessProbe` 没过：不往它导流量（保发布零 502！）；
- `livenessProbe` 失败：重启容器；
- **新手坑**：千万别把慢启动服务的 `livenessProbe` 设太短，否则会在启动一半时被无限重启杀成 `CrashLoopBackOff`！
### 第 9 课 `【核心必学】` `requests`、`limits` 与 HPA 自动扩缩容
`requests` 决定调度器给你留多少床位，`limits` 决定内存超限何时触发 **`OOMKilled`（137）**；配合 HPA 根据 CPU/QPS 自动加减副本。

## 阶段三：状态存储、Helm 与故障速查（第 10–14 课）
### 第 10 课 `【进阶精通】` `StatefulSet` 与 `PV / PVC` 持久化存储
数据库/消息队列需要固定域名与独立磁盘，用 `StatefulSet`；无状态 Web 服务才优先用 `Deployment`。
### 第 11 课 `【核心必学】` `Helm` 包管理器与模板复用
把十几份重复 YAML 打包成可配置版本的 `Chart`（`helm upgrade --install my-app ./chart -f values-prod.yaml`）。
### 第 12 课 `【核心必学】` 在线故障状态秒查器
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `k8s_pod_triage`。
### 第 13 课 `【进阶精通】` RBAC 最小权限与 `NetworkPolicy`
绝不把 `cluster-admin` 随便发给业务 Pod！默认按最小权限开 ServiceAccount，并用 `NetworkPolicy` 限制谁能连数据库。
### 第 14 课 `【进阶精通】` Pod 安全上下文（非 root 运行）
容器镜像尽量用非 root 用户（`runAsNonRoot: true`）、只读根文件系统、丢弃多余 Linux Capabilities。

<details>
<summary>自测：K8s 里 Secret 默认安全吗？为什么绝不能直接把 Secret YAML 推上公开 Git 仓库？</summary>
K8s 原生 Secret 只是 Base64 编码，任何人一秒就能解码还原明文！真实密钥应走外部密钥管理系统、Sealed Secrets 或加密流水线注入。
</details>

## 阶段四：CI/CD、GitOps 与 Terraform IaC（第 15–19 课）
### 第 15 课 `【核心必学】` GitHub Actions 自动化流水线
每次 Push 自动跑：`代码风格检查 → 单元测试 → 安全扫描 → 构建打镜像 → 推镜像仓库`。
### 第 16 课 `【进阶精通】` GitOps 理念（Argo CD）
把集群期望状态全存进 Git 仓库，Argo CD 自动比对同步——谁改了什么、什么时候改的、怎么回滚，全有审计记录！
### 第 17 课 `【进阶精通】` 基础设施即代码（Terraform / OpenTofu）
告别在云控制台手点 50 个按钮建 VPC、数据库和防火墙——全部写成可评审、可复现的声明式代码。
### 第 18 课 `【核心必学】` 蓝绿发布与金丝雀灰度发布
先放 5% 真实流量进新版本盯报错率和延迟，稳了再推 25% → 100%；不对劲 10 秒切回旧版！
### 第 19 课 `【进阶精通】` 镜像供应链签名与漏洞扫描（Trivy）
流水线集成 Trivy 扫高危 CVE 漏洞，优先用精简 `slim` / `distroless` 基础镜像缩小攻击面。

## 阶段五：SRE 可观测性三大支柱与应急复盘（第 20–24 课）
### 第 20 课 `【核心必学】` Metrics / Logs / Traces 与 OpenTelemetry
- **Metrics（Prometheus + Grafana）**：大盘趋势与告警（**四个黄金信号**：延迟、流量、错误率、饱和度！）；
- **Logs（Loki/ELK）**：结构化 JSON 日志带 `trace_id`；
- **Traces（Jaeger/Tempo）**：一次慢请求到底卡在网关、后端还是 SQL？一眼穿到底！
### 第 21 课 `【核心必学】` SLI / SLO / Error Budget 错误预算
别追求脱离成本的“100% 永不宕机”！定好如 `99.9%` 可用性目标（每月允许约 43 分钟预算），既保护用户又允许团队合理迭代上线。
### 第 22 课 `【核心必学】` 高质量告警原则：告别“狼来了”告警风暴
只有 **需要人半夜立刻起床动作** 的异常才发紧急报警；能等明天处理的发日报/工单！
### 第 23 课 `【核心必学】` 线上故障应急与无指责复盘（Postmortem）
止血永远优先于找根因（先回滚/限流/降级保业务！）；事后写复盘：时间线、影响面、根因、**防再犯系统行动项**。
### 第 24 课 `【通关实战】` 在 `kind` 上跑通“Web + Metrics + 滚动回滚”闭环
部署 2 副本演示服务 → 暴露 `/metrics` → 验证 `readinessProbe` 零丢包滚动升级 → 故意配错镜像 tag 触发失败 → 1 条命令 `rollout undo` 回滚恢复！

<details>
<summary>自测：线上刚发完新版本 5xx 报错突然飙升，SRE 第一优先级动作是什么？</summary>
先止血（立即回滚到上一个稳定版本或切走流量），恢复用户服务之后再保留日志与现场慢慢排查根因。
</details>

## 附录
### 附录 A K8s 核心概念大白话速查表
| 对象 | 大白话 |
| --- | --- |
| `Pod` | 最小调度单元（通常装 1 个主容器） |
| `Deployment` | 无状态服务副本与滚动发布管家 |
| `Service` | 给会变 IP 的一组 Pod 提供固定访问入口 |
| `Ingress` | 七层域名/路径路由与 HTTPS 入口 |
| `ConfigMap / Secret` | 环境变量配置文件 / 敏感配置对象 |
| `HPA` | 按负载自动增减 Pod 数量的弹性开关 |

### 附录 B 5 大高频运维踩坑清单
1. 忘了写 `resources.requests/limits`，一个失控服务拖垮整台节点。
2. `readinessProbe` 和 `livenessProbe` 设成一个，导致数据库抖动引发全集群雪崩重启。
3. 直接用 `:latest` 镜像标签部署生产，永远搞不清线上跑的是哪次提交。
4. 只看平均值延迟，没看 **P95 / P99** 尾部延迟。
5. 没演练过 `etcd` 和数据库备份恢复，“以为有备份”真出事打不开！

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
