# 云架构、网络基础设施与容灾实战：DNS / CDN / LB / VPC / Terraform / 灾备 / FinOps

> **官方权威文档直链**（适配基线：`AWS / 阿里云 / Cloudflare · Terraform / OpenTofu · Well-Architected` · 核验 `2026-12`）：[AWS 架构完善框架](https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html) · [Terraform 官方文档](https://developer.hashicorp.com/terraform/docs) · [OpenTofu 开源替代](https://opentofu.org/docs/) · [Cloudflare Learning CDN/DNS](https://www.cloudflare.com/learning/) · [FinOps 基金会框架](https://www.finops.org/framework/)
> *安全提示：云账号**第 1 天务必开启根账号 MFA 与账单预算告警**！严禁把拥有 `AdministratorAccess` 的 AK/SK 写进代码或发给前端/AI 聊天框！*

> **前置知识与本课定位**：请先掌握 [《Linux 基础》](../linux-ubuntu-course/Linux_Ubuntu_零基础到求职完整教程.html) 与 [《Docker 容器与云原生》](../docker-devops-course/零基础到云原生运维与Docker全能实战教程.html)。很多后端会写容器却说不清 **VPC 私有子网、NAT 网关、CDN 回源、L4/L7 负载均衡、Terraform、RPO/RTO**——本课把云上生产底座一次性补齐！

## 阶段一：公有云网络与 IAM 安全基石（第 1–6 课）

### 第 1 课 `【核心必学】` Region（地域）、AZ（可用区）与高可用底线
一个 Region 是城市（如上海/新加坡）；**AZ（可用区）**是同城内独立电力/制冷/光纤机房。**单 AZ 挂掉很常见**，生产数据库与核心集群至少跨 **2 个可用区（Multi-AZ）**部署！

### 第 2 课 `【核心必学】` VPC、公有/私有子网、路由表与 NAT 网关
- **公有子网**：只放负载均衡（ALB/NLB）与堡垒机；
- **私有子网**：放**业务后端、数据库、Redis、内部中间件**（无公网 IP，极难被公网扫描打穿！）；
- **NAT 网关**：让私有子网里的后端能**单向主动**访问外网（调微信/GitHub/拉镜像），但外网连不进来！

### 第 3 课 `【核心必学】` 安全组（Security Group）与最小权限铁律
**永远禁止 `0.0.0.0/0` 放行 `22 / 3306 / 5432 / 6379 / 27017`！** 数据库安全组只允许**来自后端服务安全组 ID** 的入站流量。

### 第 4 课 `【核心必学】` IAM 最小权限、Role 临时凭证与 AK/SK 泄漏止血
不要给云主机配永久 Access Key！给 EC2/ECS/Pod 绑定 **IAM Role / IRSA**（自动轮换短期 STS 凭证）。万一 AK/SK 误提交 GitHub：**立刻在控制台禁用/删除 Key**（删除 Git 历史没用，爬虫 10 秒内已盗走挖矿！）。

### 第 5 课 `【核心必学】` 云上常见账单爆炸点预警（第 1 天必设预算告警！）
① 公网出向流量费（Egress，尤其是对象存储被刷盗链！）；② NAT 网关按流量计费；③ 忘了删的测试 GPU 实例 / RDS / 闲置公网 IP；④ 日志采集无限保留。

### 第 6 课 `【核心必学】` 托管服务（RDS / ElastiCache）vs 自建：小团队怎么选？
**核心法则**：10 人以内初创团队，**数据库尽量直接买托管 RDS/Cloud SQL**（自动备份、主从故障切换、补丁升级省下一个全职 DBA 工资！）；只有高流量算清楚账再部分迁移自建。

## 阶段二：DNS、CDN 与四层/七层负载均衡（第 7–11 课）

### 第 7 课 `【核心必学】` DNS 记录实战（`A / AAAA / CNAME / TXT / MX`）与 TTL 切换坑
要做机房/云切换前 **24 小时** 先把 DNS **`TTL` 从 3600s 降到 60s**，否则切完 IP 老用户浏览器缓存 1 小时仍连旧死机！

### 第 8 课 `【核心必学】` CDN 加速与回源雪崩防护
静态资源（JS/CSS/图/视频）靠边缘节点缓存命中（看响应头 `X-Cache: HIT`），极大省带宽并降源站压力。
- **防回源风暴**：用**内容哈希文件名**（`app.8f9c2.js`）实现永久强缓存 `max-age=31536000, immutable`；避免恶意随机 `?r=123` 参数绕过 CDN 击穿源站！

### 第 9 课 `【核心必学】` 四层（L4）vs 七层（L7）负载均衡分工
- **L4（TCP/UDP，如 LVS / AWS NLB）**：只看 IP+端口转发，吞吐极高、超低延迟、保留真实源 IP；
- **L7（HTTP/HTTPS，如 Nginx / HAProxy / Envoy / ALB）**：懂域名、路径、Header、TLS 卸载、灰度权重与 WAF 防护。
常见大厂架构：`DNS/CDN → L4 NLB → L7 ALB/Envoy → K8s/业务后端`。

### 第 10 课 `【核心必学】` WAF、DDoS 防护与真实客户端 IP 获取
经过 CDN/SLB 后，后端看到的 `remote_addr` 是网关 IP！必须从可信代理传递的 `X-Forwarded-For` / `CF-Connecting-IP` 提取真实 IP，并配置 **可信代理 CIDR** 防止用户伪造 Header 绕过限流！

### 第 11 课 `【核心必学】` 互动估算器：SLA 可用性（几个 9）与 RPO/RTO 容灾等级
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `ha_rpo_calc_lab`。

## 阶段三：基础设施即代码（Terraform / OpenTofu）（第 12–16 课）

### 第 12 课 `【核心必学】` 为什么告别“点控制台点出生产环境”？
手点 3 个月后没人记得哪个安全组为什么开了 `8088`，也无法 10 分钟复制一套一模一样的压测/灾备环境！**IaC（Infrastructure as Code）** 让网络、DB、K8s、DNS 像代码一样可 Review、可追溯、可复用！

### 第 13 课 `【核心必学】` Terraform 核心四步：`init → plan → apply → destroy`
```hcl
resource "aws_s3_bucket" "assets" {
  bucket = "my-app-assets-prod-2026"
  tags   = { Env = "prod", Owner = "backend" }
}
```
养成铁律：**先看 `terraform plan` 的 diff（尤其警惕红色 `-/+ destroy and recreate` 替换数据库！）再执行 `apply`！**

### 第 14 课 `【核心必学】` 远程 State 文件、状态锁与防泄漏
`terraform.tfstate` 可能包含明文密钥属性！**绝不能提交 Git，也不能放个人笔记本**——放加密私有 S3/OSS + 锁定机制（防止两人同时 `apply` 写坏状态）。

### 第 15 课 `【核心必学】` Module 复用、多环境隔离（dev / staging / prod）
按环境拆目录/独立 State，共享一套标准 VPC/RDS Module，把变更先跑过 `dev → staging` 再进 `prod`。

### 第 16 课 `【核心必学】` Drift 检测（配置漂移）与 GitOps 流程
有人半夜急急忙忙手改了控制台？定期 `plan` 检测 Drift 并收敛回代码仓库，杜绝“代码一套、线上另一套”。

<details>
<summary>自测：执行 terraform plan 时发现生产数据库行显示 “-/+ must be replaced”，为什么必须立刻停手？</summary>
"-/+" 代表销毁旧实例并新建一个新实例！如果直接执行 apply，生产数据库及全部未备份数据会被瞬间删除重建！应排查引发重建的不可变参数改动，并先做好快照与无停机迁移方案。
</details>

## 阶段四：备份、高可用与异地容灾（第 17–20 课）

### 第 17 课 `【核心必学】` 黄金备份铁律：**3-2-1 原则** + **没演练过的备份 = 假备份！**
**3** 份数据副本、**2** 种不同介质、**1** 份异地/离线不可变（防勒索与误删）。每季度至少做一次真实**从备份恢复到新测试库并校验行数**的演练！

### 第 18 课 `【核心必学】` RPO（最多丢多久数据）与 RTO（多久恢复业务）
- **冷备（成本最低）**：RPO 小时级，RTO 数小时；
- **温备/主从跨区**：RPO 秒级，RTO 分钟级；
- **双活/多活（最贵最复杂）**：RPO ≈ 0，RTO 秒级。**用业务真实损失算 ROI，别给内部管理后台硬上异地多活！**

### 第 19 课 `【核心必学】` 灰度发布、蓝绿部署与金丝雀回滚
- **蓝绿**：两套环境瞬间切流量，回滚最快但双倍资源；
- **金丝雀**：1% → 5% → 25% → 100% 结合错误率自动回滚（Argo Rollouts / 网关权重）。

### 第 20 课 `【核心必学】` 密钥管理与合规基线（KMS / Vault / 审计）
用云 KMS / HashiCorp Vault 集中托管密钥并开启自动轮换，配合 CloudTrail / 操作审计记录每一次敏感资源变更。

## 阶段五：FinOps 云成本优化与多云理性观（第 21–24 课）

### 第 21 课 `【核心必学】` FinOps 四步降本（常常立省 30%–50%！）
1. **看清账单**：按 `Env / Team / Service` 打全 Tag 标签；
2. **砍掉浪费**：关掉下班测试机、清理僵尸盘/快照/未挂载 EIP、调低低峰副本数；
3. **承诺折扣**：稳定底座买 Reserved / Savings Plan，无状态容错批处理上 Spot 抢占实例；
4. **架构省钱**：静态大流量切 Cloudflare R2/免出向费 CDN、用 ARM 实例（性价比常高 20%–40%）。

### 第 22 课 `【核心必学】` 多云战略的真相：别为伪需求买单
对于中小团队，“同时兼容 AWS + 阿里云 + GCP 所有底层服务”只会让你只用到三家的最低公约数并承担三倍复杂度！**用开源标准协议（K8s/PG/Redis/S3 API/OTel）保持可迁移性**，远比强上多云双活明智。

### 第 23 课 `【核心必学】` 合规与数据驻留基础（跨境 / 隐私 / 等保入门）
出海欧洲注意 GDPR 与数据驻留地；国内业务注意备案、等保三级基本要求（访问控制/日志留存 6 个月/传输加密/备份）。

### 第 24 课 `【核心必学】` 云上生产架构评审总清单（20 条上线必过）
包含：根账号 MFA、账单预算告警、私有子网隔离 DB、安全组最小放行、Multi-AZ、托管自动备份 + 恢复演练、CDN 哈希缓存、可信代理真实 IP、Terraform 远程锁定 State、零AK硬编码、Tag 成本归属与 RPO/RTO 明确定义。

<details>
<summary>自测：为什么很多后端工程师把业务服务器放在“私有子网”，但又想让它能调用外部支付 API，该加什么组件？</summary>
在公有子网部署 NAT 网关（并在私有子网路由表将 0.0.0.0/0 指向该 NAT）。这样内网服务器可以主动向外发起出站请求，而公网黑客无法直接主动连入私有子网服务器。
</details>

## 附录 A：常见云上概念对照表（AWS ↔ 阿里云 ↔ 腾讯云）
| 概念 | AWS | 阿里云 | 腾讯云 |
| :--- | :--- | :--- | :--- |
| **云服务器** | EC2 | ECS | CVM |
| **对象存储** | S3 | OSS | COS |
| **托管关系库** | RDS | RDS | CDB |
| **托管 K8s** | EKS | ACK | TKE |
| **负载均衡** | ALB / NLB | SLB / ALB | CLB |

## 附录 B：配套阅读
- 上游基础：[《Linux 运维》](../linux-ubuntu-course/Linux_Ubuntu_零基础到求职完整教程.html) · [《Docker 容器》](../docker-devops-course/零基础到云原生运维与Docker全能实战教程.html) · [《Kubernetes 与 SRE》](../kubernetes-sre-course/Kubernetes_CICD与SRE可观测性实战教程.html)

## 附录 D：五级阶梯通关实验（可跑 · 可验）

正文讲完 24 课概念，这一页给你 4 个能拿给面试官看的小产物。**按阶梯一档一档做，做不出就停在当前级。**

### 阶梯 1（零基础 → 入门）：用 20 行 Python 算清 SLA 与错误预算

```python
# sla_budget.py — 只用标准库，直接 python sla_budget.py
def error_budget(nines: str) -> str:
    pct = float(nines)
    seconds = 365 * 24 * 3600 * (1 - pct / 100)
    return f"{nines}% → 一年允许停 {seconds:.1f} 秒 ≈ {seconds/60:.1f} 分钟 / {seconds/3600:.2f} 小时"

for n in ("99", "99.9", "99.99", "99.999"):
    print(error_budget(n))
```

预期输出（前两行）：`99% → 一年允许停 315360.0 秒 ≈ 5256.0 分钟 / 87.60 小时`；`99.9% → 一年允许停 31536.0 秒 ≈ 525.6 分钟 / 8.76 小时`。
**验收**：合上笔记说出「99.9% 一年能停 8.76 小时」；把 99.99 再跑一遍。

### 阶梯 2（入门 → 进阶）：用 `ipaddress` 做一张 VPC 子网表

```python
import ipaddress
net = ipaddress.ip_network("10.20.0.0/16")
subnets = list(net.subnets(new_prefix=24))
print(len(subnets), subnets[0], subnets[-1])          # 256 10.20.0.0/24 10.20.255.0/24
h = list(ipaddress.ip_network("10.20.1.0/24").hosts())
print(h[0], h[-1], len(h))                              # 10.20.1.1 10.20.1.254 254
```

**验收**：在一张表里写出 1 个 VPC `/16`、3 个私有子网、2 个公有子网与可用主机数；说清为什么不是 256 个可用（网络地址/广播地址）。

### 阶梯 3（进阶 → 深入）：写一份能开评审会的 VPC 上云设计单

照下面 6 栏填自己的小项目（能说清每栏的取舍才算过）：
1. 地域 + 可用区（为什么选它）；2. VPC CIDR 与子网划分（公有/私有/数据库层）；3. 路由表：Internet Gateway、NAT、VPC Peering 走哪条；4. 安全组：入站只开 443，SSH 只放管理 IP，数据库只信私网安全组；5. 出网与成本：NAT 按量 vs 自建 NAT；6. 失败时：一个 AZ 挂了流量怎么过去。
**验收**：写出来源/假设/日期，任何一条「0.0.0.0/0 放 22 端口」直接判不通过。

### 阶梯 4（深入 → 精通）：做一次「一个可用区挂了」的演练复盘

| 项 | 要写什么 |
|---|---|
| 故障假设 | 单 AZ 部署的服务不可用；受影响范围 |
| 预案 | 多 AZ、健康检查、DNS 切换、数据副本的恢复时间 |
| 观测证据 | 切换前后 `curl -w "%{http_code}"` 的日志、RTO 实测秒数 |
| 复盘 | 哪一步失败、改哪条配置、谁的责任边界、哪些还没有证据 |

**验收**：一页 500 字以内 + 至少 1 份命令输出。做不到就说「当前最高：进阶」，别自称精通。

---

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 云账号建好第 1 小时立刻干三件事：**① 根账号开 MFA；② 配每月账单预算告警（防被刷盗链或忘关 GPU 破产！）；③ 安全组禁 `0.0.0.0/0` 放行 22/3306/5432/6379！**
2. 做 DNS 切流前 **24 小时** 先把 TTL 从 `3600` 降到 `60`；跑 `terraform plan` 见到红色 **`-/+ must be replaced`** 作用于生产数据库时立刻停手！
3. 没真实做过**从备份恢复并核对数据行数**的备份 = 假备份！云上 10 人小团队数据库优先用托管 RDS（省下一个全职 DBA 工资）。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：控制台手动点点点改了安全组忘了记录，下周重建环境全挂；只做了“同机备份”被勒索病毒一锅端；测试 GPU 忘关月底账单惊爆。救火顺序：① 立刻给核心云资源挂预算告警与标签归属；② 核查安全组删掉 `0.0.0.0/0` 对 `22/3306/6379` 的放行；③ 真正做一次异地备份恢复演练。

### 三、随身工具箱与老手组合口诀
- Terraform / OpenTofu（远程锁定 State 管理全部 VPC/RDS/IAM）
- Infracost（在 PR 里直接算出本次改云配置每月多花多少钱！）
- aws-vault / 云 IAM Role（淘汰长期明文 AK/SK）

> **组合用法口诀**：基础设施全走 Terraform（`plan` 评审后再 `apply`）→ 备份严守 **3-2-1 原则**且每月演练恢复 → FinOps 按周清理孤立盘、未绑 EIP 与闲置机。

### 四、「一招验真」带徒弟自检
- **通关动作**：写出一段禁止对公网开放 3306/6379 且启用预算告警的最小安全检查清单，并在本地用 `terraform fmt/validate` 验通一份最小模板。
